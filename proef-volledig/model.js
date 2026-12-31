// Het model als ruim 150.000 blokjes: wat staat er in de buurt, op welk niveau, en welke pagina's moeten daarvoor binnen zijn.
//
// Elk blokje hoort bij twee vereenvoudigingen: "zelf" (waaruit het ontstond, met zijn fout) en "ouder" (waarin het opgaat).
// Een blokje is goed genoeg als zijn eigen fout op het scherm kleiner is dan de drempel en die van de ouder niet. Dat geeft
// overal precies een laag, zonder gaten. Een pagina die nog niet binnen is telt als "nog niet mogelijk": dan blijft het
// grovere niveau staan tot de fijne er is.
import { vlakkenVan, bedekt, dekVan, muurVan, NIETS } from './wiskunde.js?v=mybj6n21';

const KLEIN = 0.25;              // van een wortel: is zijn straal minder dan dit deel van de drempel, dan zie je hem niet
const GROF = 24;                 // beeldpunten: zolang iets zover naast zijn plek staat, zie je gaten en scherven
const SOORT = { Float32Array, Uint32Array, Int32Array, Int16Array, Uint16Array, Uint8Array };
/** Wacht tot de pagina in beeld is. Een iPhone laat werk vallen dat vanuit de achtergrond naar de videokaart gaat, zonder dat te melden. */
export const zichtbaar = () => (document.hidden ? new Promise((ok) => { document.addEventListener('visibilitychange', () => ok(zichtbaar()), { once: true }); }) : Promise.resolve());
// De delen komen parallel binnen. Iedere lezer schrijft op zijn eigen plek en
// controleert via 'naar' het aantal bytes, ook als hij opnieuw moet beginnen.
export async function haalBlokjes({ blokdelen }, haal) {
  if (!blokdelen) return haal('data/blokjes.bin');
  const bytes = new Uint8Array(blokdelen.reduce((a, b) => a + b, 0));
  let begin = 0;
  await Promise.all(blokdelen.map((lengte, i) => {
    const naar = bytes.subarray(begin, begin + lengte);
    begin += lengte;
    return haal(`data/blokjes_${i}.bin`, { naar });
  }));
  return bytes.buffer;
}

export async function pakUit(data) { return new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer(); }

/** Staat de doos op plek o van d (midden en halve maat) helemaal buiten een van de vlakken v? */
function buitenBeeld(v, nv, d, o) {
  for (let q = 0; q < nv; q += 4) {
    const a = v[q], b = v[q + 1], c = v[q + 2], reik = (a < 0 ? -a : a) * d[o + 3] + (b < 0 ? -b : b) * d[o + 4] + (c < 0 ? -c : c) * d[o + 5];
    if (a * d[o] + b * d[o + 1] + c * d[o + 2] + v[q + 3] < -reik) return true;
  }
  return false;
}

/** Zo grof mag een materiaal in de schaduw hoogstens zijn (m), hoe weinig er ook in de lijst past. Een gewelf van golfplaat wordt grover van rechte stukken, en die
 *  liggen onder de boog: het echte dak stak er vanaf 0,2 m boven uit, en daar scheen de zon in strepen op de onderkant en op de bogen. Dit kost 0,2% meer schaduw. */
const STRAK = { kapdak: 0.1 };

// Van dichtbij krijgen de fijne sneden voorrang op de omgeving, ook als niet alles in het geheugen past.
// Het extra gewicht loopt tot nul op 3 m. De echte fout blijft gelden voor de schaduwkaart.
// Het licht op vitrage zit in de hoekpunten. Ook de laatste millimeter
// vereenvoudiging verandert de plooien en daarmee hun helderheid.
// Houd alle stappen van het doek bij elkaar tot ver voorbij de ruit,
// ook als de drempel na stilstand omlaag gaat.
const SNIJWERK = 1, VITRAGE = 2;
const beeldFout = (fout, d, detail) => {
  if (detail === VITRAGE) return Math.max(fout, 0.30 + 0.5 * fout);
  return detail === SNIJWERK && d < 3 ? Math.max(fout, (3 - d) * 0.004) : fout;
};

export class Model {
  constructor(inhoud, buf) {
    const { kop, groepen, paginas, pagina } = inhoud.vorm;
    for (const [n, [t, plek, aantal]] of Object.entries(kop.velden)) this[n] = new SOORT[t](buf, plek, aantal);
    Object.assign(this, { B: kop.B, G: kop.G, groepen, paginas, paginaBytes: pagina });
    const { B, G } = this, nG = groepen.length;
    this.binnen = Uint8Array.from(groepen, (g) => (g.zone === 'binnen' ? 1 : 0));
    this.tweekantig = Uint8Array.from(groepen, (g) => (inhoud.groepen[g.naam].soort === 'glas' || g.naam === 'buiten_lei_lm' || inhoud.groepen[g.naam].wijzer ? 1 : 0));
    this.verborgen = new Uint8Array(nG);
    this.strak = Float32Array.from(groepen, (g) => STRAK[inhoud.groepen[g.naam].mat] ?? Infinity);
    this.dekkers = (inhoud.detail?.dekkers || []).map(([x0, x1, y, hoog, half]) => [x0, x1, -5, hoog, -y, half]);      // van tekenmaten naar de kijker: Y omhoog
    this.muren = (inhoud.detail?.muren || []).map(muurVan);
    this.straal = Float32Array.from({ length: G }, (_, g) => Math.hypot(this.dag[g * 7 + 3], this.dag[g * 7 + 4], this.dag[g * 7 + 5]));
    // per vereenvoudiging: de blokjes die erin opgaan (samen een eenheid, achter elkaar in een pagina)
    this.eenB = new Uint32Array(G); this.eenN = new Uint32Array(G); this.eenP = new Uint32Array(G); this.zoneG = new Uint8Array(G);
    this.paginaVan = new Uint32Array(B);
    const wortels = [], boven = Array.from({ length: G }, () => null);
    paginas.forEach(([, , , eerste, aantal], p) => {
      for (let i = eerste; i < eerste + aantal; i++) {
        const o = this.ouder[i], z = this.zelf[i];
        this.paginaVan[i] = p;
        if (o < 0) wortels.push(i);
        else {
          if (!this.eenN[o]) { this.eenB[o] = i; this.eenP[o] = p; this.zoneG[o] = this.binnen[this.groep[i]]; }
          else if (i !== this.eenB[o] + this.eenN[o]) throw new Error('een eenheid ligt niet aaneengesloten');
          this.eenN[o]++;
          if (z) (boven[z] ||= new Set()).add(o);
        }
      }
    });
    this.wortels = Uint32Array.from(wortels);
    this.bovenBegin = new Uint32Array(G + 1);
    const lijst = [];
    for (let g = 0; g < G; g++) { this.bovenBegin[g] = lijst.length; for (const o of boven[g] || []) { if (o <= g) throw new Error('niveaus staan niet van fijn naar grof'); lijst.push(o); } }
    this.bovenBegin[G] = lijst.length;
    this.boven = Uint32Array.from(lijst);

    this.binnenG = this.zoneG;
    this.detailG = Uint8Array.from(this.eenB, (i) => {
      const info = inhoud.groepen[groepen[this.groep[i]].naam];
      return info.mat === 'vitrage' ? VITRAGE : info.ornament ? SNIJWERK : 0;
    });
    this.aanwezig = new Uint8Array(paginas.length);
    this.open = new Uint8Array(G); this.goed = new Uint8Array(G); this.px = new Float32Array(G);
    this.belang = new Float32Array(paginas.length);
    this.nr = new Uint32Array(B);
    this.driehoeken = groepen.reduce((s, g) => s + g.fijnst, 0);
  }

  /** Na het binnenkomen of weggooien van een pagina: welke vereenvoudigingen kunnen worden opengemaakt? */
  bijgewerkt() {
    const { open, eenP, eenN, aanwezig, bovenBegin, boven } = this;
    for (let g = this.G - 1; g > 0; g--) {
      let o = eenN[g] && aanwezig[eenP[g]] ? 1 : 0;
      for (let k = bovenBegin[g]; o && k < bovenBegin[g + 1]; k++) o = open[boven[k]];
      open[g] = o;
    }
  }

  /** Kiest de blokjes voor een beeld (z.oog, z.perRad, z.drempel in beeldpunten, z.grover voor [buiten, binnen], z.dek: wat achter een gebouw
   *  schuilgaat) of voor een schaduwkaart (z.fout in meters). */
  kies(z, uit) {
    const { G, dag, open, zoneG, zelf, bol, groep, nd, kegel, nr, verborgen, tweekantig, donker, strak, eenB, eenN } = this, nG = this.groepen.length;
    const { px = this.px, goed = this.goed } = uit;        // een ander beeld onthoudt het zijne apart: weeg() gaat over het beeld zelf
    const telB = (uit.telB ||= new Uint32Array(nG)), telH = (uit.telH ||= new Uint32Array(nG)), dichtst = (uit.dichtst ||= new Float32Array(nG));
    let v = vlakkenVan(z.vp, !!z.fout); if (z.voor) v = Float64Array.of(...v, ...z.voor);        // voor: alleen wat aan deze kant van een vlak ligt (rondkijk.js)
    const nv = v.length, [X, Y, Z] = z.oog || [0, 0, 0];
    if (z.fout) for (let g = 1; g < G; g++) goed[g] = dag[g * 7 + 6] <= Math.min(z.fout, strak[groep[eenB[g]]]) || !open[g] ? 1 : 0;
    else {
      const kB = z.perRad / z.grover[0], kH = z.perRad / z.grover[1];
      for (let g = 1, o = 7; g < G; g++, o += 7) {
        // de afstand tot de doos: het midden (3), de halve maat (3) en de fout
        let dx = Math.abs(dag[o] - X) - dag[o + 3], dy = Math.abs(dag[o + 1] - Y) - dag[o + 4], dz = Math.abs(dag[o + 2] - Z) - dag[o + 5];
        if (dx < 0) dx = 0; if (dy < 0) dy = 0; if (dz < 0) dz = 0;
        const d = Math.sqrt(dx * dx + dy * dy + dz * dz), p = (beeldFout(dag[o + 6], d, this.detailG[g]) * (zoneG[g] ? kH : kB)) / (d > 0.25 ? d : 0.25);
        px[g] = p;
        goed[g] = p <= z.drempel || !open[g] ? 1 : 0;
      }
    }
    telB.fill(0); telH.fill(0); dichtst.fill(Infinity);
    let n = 0;
    const neem = (i, wortel) => {
      const s = zelf[i], g = groep[i];
      if ((s && !goed[s]) || verborgen[g]) return;
      const o = i * 4, x = bol[o], y = bol[o + 1], zz = bol[o + 2], r = bol[o + 3];
      for (let q = 0; q < nv; q += 4) if (v[q] * x + v[q + 1] * y + v[q + 2] * zz + v[q + 3] < -r) return;
      if (z.oog) {
        const dx = x - X, dy = y - Y, dz = zz - Z, l = Math.sqrt(dx * dx + dy * dy + dz * dz);
        // Een wortel heeft geen grover niveau. Hij valt weg als hij kleiner is dan een beeldpunt: zo past de lijst op den duur altijd.
        if (wortel && r * z.perRad < KLEIN * z.drempel * l) return;
        // van achteren: alle driehoeken van het blokje kijken van je af
        if (!tweekantig[g] && dx * kegel[o] + dy * kegel[o + 1] + dz * kegel[o + 2] >= kegel[o + 3] * l + r * 32767) return;
        if (bedekt(z.dek, x, y, zz, r)) return;
        if (l - r < dichtst[g]) dichtst[g] = l - r;
      } else if (donker[i] || (wortel && r < Math.min(z.fout, strak[g]))) return;       // donker: de zon ziet het niet, of er ligt niets achter (zonkant.mjs)
      nr[n++] = i; telB[g]++; telH[g] += (nd[i] + 1) * 3;
    };
    const { wortels, straal } = this;
    for (let i = 0; i < wortels.length; i++) neem(wortels[i], true);
    for (let g = 1; g < G; g++) {
      const o = g * 7;
      if (goed[g] || buitenBeeld(v, nv, dag, o) || (z.oog && bedekt(z.dek, dag[o], dag[o + 1], dag[o + 2], straal[g]))) continue;
      for (let i = eenB[g], e = i + eenN[g]; i < e; i++) neem(i, false);
    }
    return this.schrijfKeuze(uit, n, z.oog && dichtst);
  }

  /** Eerste poging waarop een niveau mag worden gebruikt en de poging
   * waarop een wortel te klein wordt. Alleen afhankelijk van de geometrie
   * en de beginfout. Dezelfde vermenigvuldiging en grensgevallen als in
   * de oorspronkelijke reeks van zestig pogingen. */
  schaduwGrenzen(fout) {
    const { G, dag, strak, groep, eenB, bol, wortels } = this;
    const grens = new Float64Array(60), N = grens.length;
    grens[0] = fout;
    for (let j = 1; j < N; j++) grens[j] = grens[j - 1] * 1.4;
    const niveau = new Uint8Array(G), klein = new Uint8Array(wortels.length);
    for (let g = 1; g < G; g++) {
      const f = dag[g * 7 + 6];
      let j = 0;
      if (f > strak[groep[eenB[g]]]) j = N;
      else while (j < N && f > grens[j]) j++;
      niveau[g] = j;
    }
    for (let k = 0; k < wortels.length; k++) {
      const i = wortels[k], r = bol[i * 4 + 3];
      let j = N;
      if (r < strak[groep[i]]) { j = 0; while (j < N && r >= grens[j]) j++; }
      klein[k] = j;
    }
    return { grens, niveau, klein };
  }

  /** Zoek de eerste passende schaduwlijst. De stand van de zon, zichtvlakken,
   * geladen pagina’s en verborgen materialen worden elke keer opnieuw getoetst. */
  kiesSchaduw(z, uit) {
    const { G, dag, open, zelf, bol, groep, nd, nr, verborgen, donker, eenB, eenN, wortels, ouder } = this;
    const nG = this.groepen.length, v = vlakkenVan(z.vp, true), nv = v.length;
    const telB = (uit.telB ||= new Uint32Array(nG)), telH = (uit.telH ||= new Uint32Array(nG));
    // Vier beginfouten bij de drie kaarten (twee maten dichtbij).
    const tabel = this.schaduwTabel ||= new Map();
    if (!tabel.has(z.fout)) {
      if (tabel.size >= 4) tabel.delete(tabel.keys().next().value);
      tabel.set(z.fout, this.schaduwGrenzen(z.fout));
    }
    const { grens, niveau, klein } = tabel.get(z.fout), N = grens.length;
    const { vanaf, tot, blokken, hoeken } = this.schaduwWerk ||= {
      vanaf: new Uint8Array(G), tot: new Uint8Array(wortels.length),
      blokken: new Int32Array(N + 1), hoeken: new Int32Array(N + 1),
    };
    // Een nog ontbrekende pagina dwingt meteen de grovere vorm af.
    for (let g = 1; g < G; g++) vanaf[g] = open[g] ? niveau[g] : 0;
    blokken.fill(0); hoeken.fill(0);
    let n = 0;
    // Een blok telt vanaf zijn eigen niveau tot (exclusief) het niveau
    // waarop zijn ouder het vervangt. Tel alleen de twee veranderingen.
    const neem = (i, eind) => {
      const begin = vanaf[zelf[i]];
      if (begin >= eind || verborgen[groep[i]] || donker[i]) return;
      const o = i * 4, x = bol[o], y = bol[o + 1], zz = bol[o + 2], r = bol[o + 3];
      for (let q = 0; q < nv; q += 4) if (v[q] * x + v[q + 1] * y + v[q + 2] * zz + v[q + 3] < -r) return;
      const h = (nd[i] + 1) * 3;
      blokken[begin]++; blokken[eind]--; hoeken[begin] += h; hoeken[eind] -= h;
      nr[n++] = i;
    };
    for (let k = 0; k < wortels.length; k++) {
      tot[n] = klein[k];
      neem(wortels[k], klein[k]);
    }
    const wortelEind = n;
    for (let g = 1; g < G; g++) {
      const eind = vanaf[g];
      if (!eind || buitenBeeld(v, nv, dag, g * 7)) continue;
      for (let i = eenB[g], e = i + eenN[g]; i < e; i++) neem(i, eind);
    }
    // Afdekking en materiaalgrenzen kunnen de aantallen niet-monotoon maken.
    // Neem altijd de eerste passende trede, ook als een latere trede groter is.
    let j = 0, b = 0, h = 0;
    for (; j < N; j++) {
      b += blokken[j]; h += hoeken[j];
      if (b <= uit.MB && uit.beginH + h <= uit.maxH) break;
    }
    telB.fill(0); telH.fill(0);
    let gekozen = 0;
    if (j < N) {
      z.fout = grens[j];
      for (let k = 0; k < n; k++) {
        const i = nr[k];
        if (vanaf[zelf[i]] > j || j >= (k < wortelEind ? tot[k] : vanaf[ouder[i]])) continue;
        const g = groep[i];
        nr[gekozen++] = i; telB[g]++; telH[g] += (nd[i] + 1) * 3;
      }
    }
    return this.schrijfKeuze(uit, gekozen);
  }

  schrijfKeuze(uit, n, dichtst) {
    const { nr, groep, nd } = this, { telB, telH } = uit, nG = this.groepen.length;
    // op volgorde van materiaal: per materiaal een aaneengesloten stuk van de hoekenlijst
    const plekB = uit.plekB, plekH = uit.plekH, trek = uit.trek;
    let b = uit.beginB, h = uit.beginH;
    trek.length = 0;
    uit.volgorde ||= Uint16Array.from({ length: nG }, (_, i) => i);
    if (dichtst) uit.volgorde.sort((p, q) => dichtst[p] - dichtst[q]);        // wat dichtbij is eerst: dat dekt de rest af
    for (const g of uit.volgorde) {
      if (!telB[g]) continue;
      plekB[g] = b; plekH[g] = h;
      trek.push(g, h, telH[g]);
      b += telB[g]; h += telH[g];
    }
    uit.nB = n; uit.nH = h - uit.beginH;
    if (h > uit.maxH || n > uit.MB) return false;                          // past niet: de motor probeert het een slag grover
    const lijst = uit.lijst;
    for (let k = 0; k < n; k++) {
      const i = nr[k], g = groep[i], q = plekB[g]++ * 2;
      lijst[q] = i; lijst[q + 1] = plekH[g];
      plekH[g] += (nd[i] + 1) * 3;
    }
    return true;
  }

  /** Hoe hard is elke pagina nodig? In beeldpunten fout; buiten beeld of achter een gebouw telt een tiende. Na kies() voor het beeld.
   *  straks: ben je onderweg, dan het beeld op de plek waar je aankomt ({ vp, oog, perRad, grover }). Dat gaat voor wat je onderweg ziet. */
  weeg(vp, dek = NIETS, straks = null) {
    const { G, dag, px, eenP, eenN, belang, straal } = this, v = vlakkenVan(vp), nu = straks?.telt ?? 1;
    belang.fill(0);
    for (let g = 1; g < G; g++) {
      if (!eenN[g]) continue;
      let p = px[g] * nu;
      if (p <= belang[eenP[g]]) continue;
      const o = g * 7;
      if (buitenBeeld(v, 16, dag, o) || bedekt(dek, dag[o], dag[o + 1], dag[o + 2], straal[g])) p *= 0.1;
      if (p > belang[eenP[g]]) belang[eenP[g]] = p;
    }
    if (straks) {
      const w = vlakkenVan(straks.vp), k = straks.grover.map((f) => straks.perRad / f);
      for (let g = 1; g < G; g++) {
        if (!eenN[g]) continue;
        const d = Math.max(0.25, this.ver(g, straks.oog));
        let p = (beeldFout(dag[g * 7 + 6], d, this.detailG[g]) * k[this.zoneG[g]]) / d;
        if (p <= belang[eenP[g]]) continue;
        if (buitenBeeld(w, 16, dag, g * 7)) p *= 0.1;
        if (p > belang[eenP[g]]) belang[eenP[g]] = p;
      }
    }
    return belang;
  }
  /** Van een oog tot de doos om vereenvoudiging g, in m. */
  ver(g, [X, Y, Z]) {
    const { dag } = this, o = g * 7;
    return Math.hypot(Math.max(0, Math.abs(dag[o] - X) - dag[o + 3]), Math.max(0, Math.abs(dag[o + 1] - Y) - dag[o + 4]), Math.max(0, Math.abs(dag[o + 2] - Z) - dag[o + 5]));
  }

  /** Wat heb je ergens nodig als je daar alle kanten op kijkt? Voor het vooruit laden (vooruit.js). Geeft per pagina het belang, als in weeg(), en
   *  per materiaal hoe ver het dichtstbijzijnde stuk is, als in kies(). */
  rondom({ oog, perRad, grover, drempel }) {
    const { G, dag, bol, groep, zelf, eenB, eenN, eenP, straal, zoneG } = this, k = grover.map((f) => perRad / f), dek = dekVan(this, oog);
    const belang = new Float32Array(this.paginas.length), dichtst = new Float32Array(this.groepen.length).fill(Infinity), fijn = new Uint8Array(G).fill(1);
    for (let g = 1; g < G; g++) {
      if (!eenN[g]) continue;
      const o = g * 7;
      const d = Math.max(0.25, this.ver(g, oog));
      let p = (beeldFout(dag[o + 6], d, this.detailG[g]) * k[zoneG[g]]) / d;
      fijn[g] = p <= drempel ? 1 : 0;
      if (p <= belang[eenP[g]]) continue;
      if (bedekt(dek, dag[o], dag[o + 1], dag[o + 2], straal[g])) p *= 0.1;
      if (p > belang[eenP[g]]) belang[eenP[g]] = p;
    }
    const neem = (i) => {
      if (!fijn[zelf[i]]) return;
      const o = i * 4, s = groep[i], l = Math.hypot(bol[o] - oog[0], bol[o + 1] - oog[1], bol[o + 2] - oog[2]) - bol[o + 3];
      if (l < dichtst[s] && !bedekt(dek, bol[o], bol[o + 1], bol[o + 2], bol[o + 3])) dichtst[s] = l;
    };
    for (const i of this.wortels) neem(i);
    for (let g = 1; g < G; g++) if (!fijn[g]) for (let i = eenB[g], e = i + eenN[g]; i < e; i++) neem(i);
    return { belang, dichtst };
  }
}

/** Haalt pagina's op naar behoefte, met een vast aantal plekken op de videokaart. */
export class Stroom {
  /** voorraad: bytes voor ingepakte pagina's. */
  constructor({ model, plekken, haal, werkers, zet, tegelijk = 6, voorraad = 0, bijKapot }) {
    Object.assign(this, { model, plekken, haal, werkers, zet, tegelijk, voorraad, bijKapot });
    const n = model.paginas.length;
    this.alles = plekken >= n;       // er is plek voor het hele model
    this.deel = [];                  // per bestand de eerste en de laatste pagina: een paar die bij elkaar horen komen samen binnen (delen_site.mjs)
    model.paginas.forEach(([nr], p) => { (this.deel[nr] ||= [p, p])[1] = p; });
    this.plek = new Int32Array(n).fill(-1);
    this.bezig = new Uint8Array(n);
    this.mis = new Uint8Array(n); this.later = new Float64Array(n);      // zo vaak was hij niet uit te pakken, en tot dan vraagt hij hem niet weer
    this.vrij = Array.from({ length: plekken }, (_, i) => plekken - 1 - i);
    this.binnen = [];               // uitgepakt, wacht op zijn beurt om naar de videokaart te gaan
    this.drempel = 0; this.tekort = 0;
    this.onderweg = 0;               // verzoeken die lopen
    this.vooruit = 0;                // en die voor later (vooruit.js)
    this.bytes = 0;                  // wat de verzoeken voor nu samen nog moeten ophalen
    this.ruimte = Infinity;          // meer dan dit vraagt hij niet tegelijk (meetNet in pagina.js)
    this.grof = 0;                   // pagina's die ontbreken terwijl je dat ziet als gaten of scherven
    this.komt = 0;                   // pagina's die eraan komen: opgehaald, uitgepakt of wachtend in binnen
    this.opgehaald = 0;
    this.gewisseld = 0;
    this.kast = new Map(); this.inKast = 0;
    this.vast = model.paginas.filter((p) => p[5] < 0).length;
  }

  get aantal() { return this.plekken - this.vrij.length; }

  /** De grove vorm, die er altijd is. */
  async wortels(voortgang) {
    const rij = this.deel.flatMap(([a], nr) => (a < this.vast ? [nr] : []));
    let klaar = 0;
    await Promise.all(rij.map(async (nr) => { await this.neemOp(nr); await zichtbaar(); this.leeg(Infinity); voortgang?.(++klaar / rij.length); }));
  }

  naam(nr) { return `data/vorm_${nr}.bin`; }
  /** Haalt een bestand op. wie: de pagina's die nu nodig zijn, zonder dat allemaal. De andere blijven ingepakt bewaard, als daar voorraad voor is.
   *  rustig: voor later. */
  async neemOp(nr, wie = null, rustig = false) {
    const { paginas } = this.model, [eerste, laatste] = this.deel[nr], hier = Array.from({ length: laatste - eerste + 1 }, (_, i) => eerste + i);
    const er = hier.filter((p) => this.plek[p] < 0 && !this.bezig[p] && (!wie || wie.has(p))), maat = hier.reduce((s, p) => s + paginas[p][2], 0);
    for (const p of er) this.begin(p);
    if (rustig) this.vooruit++; else { this.onderweg++; this.bytes += maat; }
    try {
      const b = await this.haal(this.naam(nr), { rustig, vers: er.some((p) => this.mis[p]) });
      this.opgehaald += maat;
      await Promise.all(hier.map((p) => { const [, plek, n] = paginas[p], stuk = b.slice(plek, plek + n); this.bewaar(p, stuk); return er.includes(p) && this.pakUit(p, stuk); }));
    } catch (e) {
      console.warn('pagina:', e.message || e);
      const binnen = new Set(this.binnen.map((x) => x[0]));
      for (const p of er) if (!binnen.has(p)) this.klaar(p);
      if (eerste < this.vast) throw e;                     // zonder de grove vorm kan er niets getekend worden
    } finally { if (rustig) this.vooruit--; else { this.onderweg--; this.bytes -= maat; } }
  }
  begin(i) { if (!this.bezig[i]) { this.bezig[i] = 1; this.komt++; } }
  klaar(i) { if (this.bezig[i]) { this.bezig[i] = 0; this.komt--; } }

  async pakUit(i, stuk) {
    const { paginas, nd } = this.model, q = paginas[i];
    const r = await this.werkers.doe({ taak: 'pagina', data: stuk, tel: q.slice(6, 9), lengte: q.slice(9, 12), nd: nd.slice(q[3], q[3] + q[4]) }, this.voorraad ? [] : [stuk]).catch((e) => {
      this.uitKast(i); this.later[i] = performance.now() + 30000 * 4 ** Math.min(4, this.mis[i]++); this.bijKapot?.();
      throw e;
    });
    this.binnen.push([i, r.uit]);
  }

  /** Is er niet voor alles plek, dan blijft wat kort geleden is opgehaald ingepakt bewaard: terughalen kost dan geen internet. */
  bewaar(i, stuk) {
    if (!this.voorraad || i < this.vast) return;
    this.uitKast(i);
    this.kast.set(i, stuk); this.inKast += stuk.byteLength;
    for (const [q, s] of this.kast) { if (this.inKast <= this.voorraad) break; this.kast.delete(q); this.inKast -= s.byteLength; }
  }
  uitKast(i) { const s = this.kast.get(i); if (s) { this.kast.delete(i); this.inKast -= s.byteLength; } return s; }

  /** Zet wat er uitgepakt klaarligt op de videokaart, hoogstens zoveel per beeld. Geeft terug: 0 niets, 1 alleen vooruit geladen, 2 iets wat nu in beeld hoort. */
  leeg(hoogstens) {
    const { model } = this;
    let n = 0, soort = 0;
    while (this.binnen.length && n < hoogstens) {
      const [i, data] = this.binnen.shift();
      this.klaar(i);
      if (this.plek[i] >= 0) continue;
      let s = this.vrij.pop();
      if (s === undefined) {
        // vol: de pagina die nu het minst nodig is maakt plaats, als die duidelijk minder nodig is dan deze
        let laagst = -1, w = model.belang[i] / 1.2;
        for (let q = this.vast; q < this.plek.length; q++) if (this.plek[q] >= 0 && model.belang[q] < w) { w = model.belang[q]; laagst = q; }
        if (laagst < 0) continue;
        s = this.plek[laagst]; this.plek[laagst] = -1; model.aanwezig[laagst] = 0; this.gewisseld++; soort = 2;      // misschien stond hij nog in beeld
        const oud = this.uitKast(laagst);
        if (oud) this.bewaar(laagst, oud);                 // grote kans dat die zo weer nodig is
      }
      this.plek[i] = s;
      this.zet(i, s, data);
      model.aanwezig[i] = 1;
      soort = Math.max(soort, model.belang[i] > this.drempel ? 2 : 1);
      n++;
    }
    if (n) model.bijgewerkt();
    return soort;
  }

  /** Vraagt de pagina's aan die het hardst nodig zijn. drempel: fout in beeldpunten die goed genoeg is. */
  vraag(drempel) {
    const { model, tegelijk } = this, { belang, paginas } = model;
    this.tekort = 0; this.grof = 0; this.drempel = drempel;
    const wil = [], nu = performance.now();
    for (let p = this.vast; p < paginas.length; p++) if (belang[p] > drempel && this.plek[p] < 0 && this.later[p] <= nu) { this.tekort++; if (belang[p] > GROF) this.grof++; if (!this.bezig[p]) wil.push(p); }
    wil.sort((a, b) => belang[b] - belang[a]);
    // Is alles bezet, dan moet de zoveelste op dit lijstje het winnen van de zoveelste die weg kan. Anders komt hij voor niets.
    const over = this.vrij.length - this.komt;
    if (over < wil.length) {
      const weg = [];
      for (let q = this.vast; q < this.plek.length; q++) if (this.plek[q] >= 0) weg.push(belang[q]);
      weg.sort((a, b) => a - b);
      let n = Math.max(0, over);
      while (n < wil.length && n - over < weg.length && belang[wil[n]] > weg[n - over] * 1.2) n++;
      wil.length = n;
    }
    // wat nog in de voorraad ligt hoeft alleen uitgepakt te worden
    let uit = 0;
    for (const p of wil) {
      if (uit >= 24) break;
      const s = this.uitKast(p);
      if (!s) continue;
      uit++; this.begin(p); this.bewaar(p, s);
      this.pakUit(p, s).catch((e) => { console.warn('pagina:', e.message || e); this.klaar(p); });
    }
    if (uit) for (let k = wil.length - 1; k >= 0; k--) if (this.bezig[wil[k]] || this.kast.has(wil[k])) wil.splice(k, 1);
    const wie = this.alles ? null : new Set(wil);
    for (const p of wil) {
      if (this.onderweg >= tegelijk || this.bytes > this.ruimte) break;
      if (!this.bezig[p]) this.neemOp(paginas[p][0], wie);
    }
  }
}

/** Een paar werkers met een rij. */
export class Werkers {
  static async open(aantal, haal) {
    const [meshopt, basis, eigen, wasm] = await Promise.all(['lib/meshopt_decoder.js', 'lib/basis_transcoder.js', 'werker.js?v=mybj6n21', 'lib/basis_transcoder.wasm'].map((u) => haal(u)));
    const samen = URL.createObjectURL(new Blob([meshopt, '\n', basis, '\n', eigen], { type: 'text/javascript' }));
    for (const pad of [samen, 'werker.js?v=mybj6n21']) {
      try {
        const w = new Werkers(aantal, pad), te_laat = new Promise((_, mis) => { setTimeout(() => mis(new Error('de werkers starten niet')), 10000); });
        await Promise.race([te_laat, ...w.w.map((x) => new Promise((_, mis) => { x.addEventListener('error', () => mis(new Error('de werker start niet'))); })), Promise.all(w.w.map((x) => w.doe({ taak: 'begin', wasm: wasm.slice(0) }, [], x)))]);
        return w;
      } catch (e) { if (pad !== samen) throw e; console.info('werkers:', e.message); }
    }
    return null;
  }
  constructor(aantal, pad) {
    this.wacht = new Map(); this.id = 0;
    this.w = Array.from({ length: aantal }, () => {
      const w = new Worker(pad);
      w.bezig = 0;
      w.onmessage = ({ data }) => { w.bezig--; const p = this.wacht.get(data.id); this.wacht.delete(data.id); if (data.fout) p[1](new Error(data.fout)); else p[0](data); };
      return w;
    });
  }
  doe(bericht, mee = [], wie) {
    return new Promise((ok, mis) => {
      const w = wie || this.w.reduce((a, b) => (b.bezig < a.bezig ? b : a)), id = ++this.id;
      w.bezig++; this.wacht.set(id, [ok, mis]);
      w.postMessage({ ...bericht, id }, mee);
    });
  }
}
