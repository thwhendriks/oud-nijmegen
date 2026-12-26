// Detailniveaus per blok, volgens het idee van Nanite (Unreal Engine 5), voor WebGL 2.
//
// Een gaas wordt verdeeld in blokjes van ongeveer 128 driehoeken. Telkens gaan ongeveer acht blokjes die aan
// elkaar grenzen samen in een groep; de groep wordt tot de helft vereenvoudigd en weer in blokjes verdeeld, tot er
// niets meer te vereenvoudigen valt. De rand van een groep blijft daarbij staan, zodat er geen kieren komen als de
// ene groep fijn en de buurgroep grof wordt getekend. Van elke groep is bekend hoeveel meter hij van het
// origineel afwijkt. De kijker (web/niveaus.js) tekent een blokje als zijn eigen fout kleiner is dan een pixel en
// die van zijn ouder groter: dan ligt er op elke plek precies één niveau.
//
// Vereenvoudigen gebeurt met meshoptimizer. Alle niveaus gebruiken dezelfde hoekpunten, dus het gebakken licht per
// hoekpunt klopt op elk niveau en alleen de lijst met driehoeken wordt langer. Een enkel hoekpunt komt erbij: op een
// bestaande plek, met de normaal en het licht van een buur (zie zonderNaden).
import { MeshoptClusterizer, MeshoptSimplifier } from 'meshoptimizer';

export const klaar = Promise.all([MeshoptClusterizer.ready, MeshoptSimplifier.ready]);

const GROEP = 8;                // blokjes per groep
const VASTGELOPEN = 0.85;       // houdt een groep meer dan dit deel van zijn driehoeken, dan is er niets gewonnen
const NADEN = 0.6;              // blijft er meer dan dit deel over, probeer het dan zonder naden (zie zonderNaden)
const PLAT = 1e-9;              // m2: een driehoek met minder oppervlak dan dit is een streep
const POGINGEN = 3;             // zo vaak mag een vastgelopen blokje het in een andere groep nog eens proberen

// Hoekpunten op dezelfde plek (met een andere normaal of UV) krijgen hetzelfde nummer.
export function zelfdePlek(pos) {
  const n = pos.length / 3, bits = new Int32Array(pos.buffer, pos.byteOffset, pos.length);
  let maat = 1;
  while (maat < n * 2) maat *= 2;
  const tabel = new Int32Array(maat).fill(-1), uit = new Uint32Array(n);
  for (let i = 0; i < n; i++) {
    const a = bits[i * 3], b = bits[i * 3 + 1], c = bits[i * 3 + 2];
    let h = (Math.imul(a, 73856093) ^ Math.imul(b, 19349663) ^ Math.imul(c, 83492791)) >>> 0;
    h = (h ^ (h >>> 15)) & (maat - 1);
    while (tabel[h] >= 0) {
      const j = tabel[h];
      if (bits[j * 3] === a && bits[j * 3 + 1] === b && bits[j * 3 + 2] === c) break;
      h = (h + 1) & (maat - 1);
    }
    if (tabel[h] < 0) tabel[h] = i;
    uit[i] = tabel[h];
  }
  return uit;
}

// De hoekpunten van een stuk gaas apart: meshoptimizer kopieert anders bij elke groep het hele gaas.
// echt(v, k): het hoekpunt in pos (k = 0) en in attr (k = 1), voor lijsten waar er hoekpunten bij kwamen.
function uitsnede(idx, pos, attr, nAttr, los, echt = (v) => v) {
  const kaart = new Map(), lokaal = new Uint32Array(idx.length), terug = [];
  for (let i = 0; i < idx.length; i++) {
    let k = kaart.get(idx[i]);
    if (k === undefined) { k = terug.length; kaart.set(idx[i], k); terug.push(idx[i]); }
    lokaal[i] = k;
  }
  const n = terug.length, p = new Float32Array(n * 3), a = attr ? new Float32Array(n * nAttr) : null;
  const slot = los ? new Uint8Array(n) : null;
  for (let i = 0; i < n; i++) {
    const v = terug[i], q = echt(v, 0), w = echt(v, 1);
    p[i * 3] = pos[q * 3]; p[i * 3 + 1] = pos[q * 3 + 1]; p[i * 3 + 2] = pos[q * 3 + 2];
    if (a) for (let k = 0; k < nAttr; k++) a[i * nAttr + k] = attr[w * nAttr + k];
    if (slot) slot[i] = los(v) ? 1 : 0;
  }
  return { lokaal, terug, p, a, slot };
}

// gewichten: hoeveel meter een verschil van 1 in elk attribuut waard is
function vereenvoudig(u, nAttr, gewichten, doel, fout, opties = ['ErrorAbsolute']) {
  const maat = MeshoptSimplifier.getScale(u.p, 3) || 1;
  const [res, err] = MeshoptSimplifier.simplifyWithAttributes(u.lokaal, u.p, 3, u.a, nAttr, gewichten.map((g) => g / maat), u.slot, doel, fout, opties);
  const uit = new Uint32Array(res.length);
  for (let i = 0; i < res.length; i++) uit[i] = u.terug[res[i]];
  return [uit, err];
}

function plat(idx, t, pos) {
  const [a, b, c] = [idx[t] * 3, idx[t + 1] * 3, idx[t + 2] * 3];
  const ux = pos[b] - pos[a], uy = pos[b + 1] - pos[a + 1], uz = pos[b + 2] - pos[a + 2];
  const vx = pos[c] - pos[a], vy = pos[c + 1] - pos[a + 1], vz = pos[c + 2] - pos[a + 2];
  return Math.hypot(uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx) < PLAT;
}

// De driehoeken per los stuk: alles wat via gedeelde plekken aan elkaar vastzit.
export function losseStukken(idx, plek) {
  const ouder = Int32Array.from({ length: plek.length }, (_, i) => i);
  const top = (i) => { while (ouder[i] !== i) { ouder[i] = ouder[ouder[i]]; i = ouder[i]; } return i; };
  for (let i = 0; i < idx.length; i += 3) {
    const a = top(plek[idx[i]]);
    ouder[top(plek[idx[i + 1]])] = a;
    ouder[top(plek[idx[i + 2]])] = top(a);
  }
  const stukken = new Map();
  for (let i = 0; i < idx.length; i += 3) {
    const k = top(plek[idx[i]]), l = stukken.get(k);
    if (l) l.push(idx[i], idx[i + 1], idx[i + 2]); else stukken.set(k, [idx[i], idx[i + 1], idx[i + 2]]);
  }
  return [...stukken.values()];
}

// Het fijnste niveau, voor elk los stuk apart. meshoptimizer rekent met enkele precisie over de hele omvang van wat het
// krijgt: in een onderdeel van 400 m lang valt een vlakje van een paar centimeter onder de afronding en verdwijnt het half.
// Zo raakten letters op de borden stukken kwijt, en natuursteen, baksteen en gietijzer ook (25-12-2026).
// Platte driehoeken (twee hoeken op één plek, of drie op een lijn) gaan er eerst uit: je ziet ze niet, maar ze verbergen
// waar de rand van een vlak loopt, en dan verdwijnt er alsnog een stuk.
export function fijnsteNiveau(alles, pos, attr, nAttr, gewichten, plek, fout, los = () => false) {
  const idx = alles.filter((_, i) => !plat(alles, i - (i % 3), pos));
  const uit = new Uint32Array(idx.length);
  let n = 0;
  for (const stuk of losseStukken(idx, plek)) {
    const over = stuk.length > 6 ? vereenvoudig(uitsnede(stuk, pos, attr, nAttr, los), nAttr, gewichten, 0, fout)[0] : stuk;
    uit.set(over, n);
    n += over.length;
  }
  return uit.slice(0, n);
}

// Een plek waar drie of meer hoekpunten met een andere normaal of UV samenkomen zet meshoptimizer vast, en het
// snijwerk zit daar vol mee. Daarom hier: de hoekpunten op één plek samen als één punt vereenvoudigen, en daarna
// per hoek het originele hoekpunt terugzoeken waarvan de normaal het best bij de nieuwe driehoek past.
// Soms is er op die plek geen: de voorkant van een blok in een boog vouwt dan tot op het randje in de muur, en daar zitten alleen hoekpunten
// die opzij kijken, zonder licht. Het blok werd dan half zwart (25-12-2026). Daarom leent zo'n hoek de normaal, het licht en de UV van het
// dichtstbijzijnde hoekpunt dat wel dezelfde kant op kijkt. Zijn plek houdt hij: schuift hij mee, dan past de rand niet meer op de buurgroep.
const SCHEEF = 0.5, PAST = 0.8;
function zonderNaden(idx, pos, attr, nAttr, gewichten, plek, los, doel, opties, erbij) {
  const punten = new Map();                                   // plek -> de hoekpunten die hier samenkomen
  for (const v of idx) {
    const l = punten.get(plek[v]);
    if (!l) punten.set(plek[v], [v]); else if (!l.includes(v)) l.push(v);
  }
  const gelast = [], lokaal = new Uint32Array(idx.length), nr = new Map();
  for (const [q, l] of punten) { nr.set(q, gelast.length); gelast.push(l); }
  for (let i = 0; i < idx.length; i++) lokaal[i] = nr.get(plek[idx[i]]);
  const n = gelast.length, p = new Float32Array(n * 3), a = new Float32Array(n * nAttr), slot = new Uint8Array(n);
  gelast.forEach((l, i) => {
    for (let k = 0; k < 3; k++) p[i * 3 + k] = pos[l[0] * 3 + k];
    for (const v of l) for (let k = 0; k < nAttr; k++) a[i * nAttr + k] += attr[v * nAttr + k] / l.length;
    slot[i] = los(l[0]) ? 1 : 0;
  });
  const maat = MeshoptSimplifier.getScale(p, 3) || 1;
  const [res, err] = MeshoptSimplifier.simplifyWithAttributes(lokaal, p, 3, a, nAttr, gewichten.map((g) => g / maat), slot, doel, 1e6, opties);
  const uit = [];
  for (let t = 0; t < res.length; t += 3) {
    const [i, j, k] = [res[t] * 3, res[t + 1] * 3, res[t + 2] * 3];
    const ux = p[j] - p[i], uy = p[j + 1] - p[i + 1], uz = p[j + 2] - p[i + 2];
    const vx = p[k] - p[i], vy = p[k + 1] - p[i + 1], vz = p[k + 2] - p[i + 2];
    const nx = uy * vz - uz * vy, ny = uz * vx - ux * vz, nz = ux * vy - uy * vx;
    for (let h = 0; h < 3; h++) {
      let beste = -1, leen = -1, w = -Infinity;
      for (const v of gelast[res[t + h]]) {
        const d = attr[v * nAttr] * nx + attr[v * nAttr + 1] * ny + attr[v * nAttr + 2] * nz;
        if (d > w) { w = d; beste = v; }
      }
      const lang = Math.hypot(nx, ny, nz);
      if (w < SCHEEF * lang && lang > 0) {
        const q = gelast[res[t + h]][0] * 3;
        let ver = Math.max(0.02, 3 * err) ** 2;
        for (const l of gelast) for (const v of l) {
          if (attr[v * nAttr] * nx + attr[v * nAttr + 1] * ny + attr[v * nAttr + 2] * nz < PAST * lang) continue;
          const d = (pos[v * 3] - pos[q]) ** 2 + (pos[v * 3 + 1] - pos[q + 1]) ** 2 + (pos[v * 3 + 2] - pos[q + 2]) ** 2;
          if (d < ver) { ver = d; leen = v; }
        }
        if (leen >= 0) beste = erbij(beste, leen);
      }
      uit.push(beste);
    }
  }
  return [new Uint32Array(uit), err];
}

// Blokjes van driehoeken die aan elkaar vastzitten. Dat gaat op plek en niet op hoekpunt: langs een naad liggen de
// hoekpunten los van elkaar, en dan worden het snippers met lange randen (en randen staan vast).
function inBlokjes(idx, pos, blok, plek) {
  const n = idx.length / 3, nr = new Map(), lokaal = new Uint32Array(idx.length), terug = [], bron = new Map();
  const sleutel = (a, b, c) => { const m = Math.min(a, b, c); return m === a ? `${a},${b},${c}` : m === b ? `${b},${c},${a}` : `${c},${a},${b}`; };
  for (let i = 0; i < idx.length; i++) {
    const q = plek[idx[i]];
    let k = nr.get(q);
    if (k === undefined) { k = terug.length; nr.set(q, k); terug.push(q); }
    lokaal[i] = k;
  }
  for (let t = 0; t < n; t++) {
    const k = sleutel(lokaal[t * 3], lokaal[t * 3 + 1], lokaal[t * 3 + 2]), l = bron.get(k);
    if (l) l.push(t); else bron.set(k, [t]);
  }
  const p = new Float32Array(terug.length * 3);
  terug.forEach((q, i) => { for (let k = 0; k < 3; k++) p[i * 3 + k] = pos[q * 3 + k]; });
  const b = MeshoptClusterizer.buildMeshlets(lokaal, p, 3, 192, blok, 0);
  const uit = [];
  for (let m = 0; m < b.meshletCount; m++) {
    const [vo, to, , nt] = b.meshlets.subarray(m * 4, m * 4 + 4);
    const d = new Uint32Array(nt * 3);
    for (let i = 0; i < nt; i++) {
      const [x, y, z] = [0, 1, 2].map((h) => b.vertices[vo + b.triangles[to + i * 3 + h]]);
      const t = bron.get(sleutel(x, y, z)).pop();
      for (let h = 0; h < 3; h++) d[i * 3 + h] = idx[t * 3 + h];
    }
    uit.push(d);
  }
  return uit;
}

function omhulling(idx, pos) {
  const u = uitsnede(idx, pos);
  const b = MeshoptClusterizer.computeClusterBounds(u.lokaal, u.p, 3);
  return { bol: [b.centerX, b.centerY, b.centerZ, b.radius], kegel: [b.coneAxisX, b.coneAxisY, b.coneAxisZ, b.coneCutoff] };
}

function samenBol(bollen) {
  let x = 0, y = 0, z = 0, w = 0;
  for (const [a, b, c, r] of bollen) { const g = r + 1e-6; x += a * g; y += b * g; z += c * g; w += g; }
  x /= w; y /= w; z /= w;
  let r = 0;
  for (const [a, b, c, q] of bollen) r = Math.max(r, Math.hypot(a - x, b - y, c - z) + q);
  return [x, y, z, r];
}

// Volgorde langs een Morton-kromme: wat dicht bij elkaar ligt, komt bij elkaar.
function ruimtelijk(blokjes) {
  const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
  for (const b of blokjes) for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], b.bol[k]); hi[k] = Math.max(hi[k], b.bol[k]); }
  const maat = Math.max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2]) || 1;
  const spreid = (v) => { let x = v & 1023; x = (x | (x << 16)) & 0x30000ff; x = (x | (x << 8)) & 0x300f00f; x = (x | (x << 4)) & 0x30c30c3; return (x | (x << 2)) & 0x9249249; };
  const code = blokjes.map((b) => spreid(((b.bol[0] - lo[0]) / maat) * 1023) | (spreid(((b.bol[1] - lo[1]) / maat) * 1023) << 1) | (spreid(((b.bol[2] - lo[2]) / maat) * 1023) << 2));
  return blokjes.map((_, i) => i).sort((a, b) => code[a] - code[b]);
}

// Groepen van blokjes die de meeste hoekpunten delen. Raakt een blokje niets, dan zijn dichtstbijzijnde buur.
function groepeer(blokjes, plek) {
  const bij = new Map();
  blokjes.forEach((b, i) => {
    b.punten = new Set();
    for (const v of b.idx) b.punten.add(plek[v]);
    for (const p of b.punten) { const l = bij.get(p); if (l) l.push(i); else bij.set(p, [i]); }
  });
  const volgorde = ruimtelijk(blokjes), vrij = new Uint8Array(blokjes.length).fill(1), groepen = [];
  for (let s = 0; s < volgorde.length; s++) {
    const zaad = volgorde[s];
    if (!vrij[zaad]) continue;
    const groep = [zaad], band = new Map();
    vrij[zaad] = 0;
    const voegBuren = (i) => { for (const p of blokjes[i].punten) for (const j of bij.get(p)) if (vrij[j]) band.set(j, (band.get(j) || 0) + 1); };
    voegBuren(zaad);
    while (groep.length < GROEP) {
      let beste = -1, w = 0;
      for (const [j, n] of band) if (vrij[j] && n > w) { w = n; beste = j; }
      if (beste < 0) {
        let d = Infinity;
        const m = blokjes[zaad].bol;
        for (let q = s + 1, t = 0; q < volgorde.length && t < 48; q++) {
          const j = volgorde[q];
          if (!vrij[j]) continue;
          t++;
          const b = blokjes[j].bol, e = Math.hypot(b[0] - m[0], b[1] - m[1], b[2] - m[2]);
          if (e < d) { d = e; beste = j; }
        }
        if (beste < 0) break;
      }
      vrij[beste] = 0;
      band.delete(beste);
      groep.push(beste);
      voegBuren(beste);
    }
    groepen.push(groep);
  }
  for (const b of blokjes) b.punten = null;
  return groepen;
}

// Hoe groot iets eruitziet vanuit zes richtingen (m2), zonder te kijken wat ervoor staat. Een bobbelig vlak dat glad wordt houdt van voren
// hetzelfde aanzicht; letters, spijlen en takken die wegvallen niet.
function aanzicht(idx, pos) {
  const uit = new Float64Array(6);
  for (let t = 0; t < idx.length; t += 3) {
    const [a, b, c] = [idx[t] * 3, idx[t + 1] * 3, idx[t + 2] * 3];
    const ux = pos[b] - pos[a], uy = pos[b + 1] - pos[a + 1], uz = pos[b + 2] - pos[a + 2], vx = pos[c] - pos[a], vy = pos[c + 1] - pos[a + 1], vz = pos[c + 2] - pos[a + 2];
    const n = [uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx];
    for (let k = 0; k < 3; k++) uit[k * 2 + (n[k] < 0 ? 1 : 0)] += Math.abs(n[k]) / 2;
  }
  return uit;
}

// Hoe groot het grootste stuk is dat uit een los onderdeel van deze groep wegvalt (m). Een natuurstenen blok van 25 x 25 cm steekt maar 2 cm uit
// de muur. Klapt zijn voorkant dicht, dan is de fout ook 2 cm, en toch kijk je dan in een zwart gat (25-12-2026). Alleen voor eenvoudige
// onderdelen: van een kapiteel vol bladeren telt het aanzicht ook wat achter een ander blad zit.
const EENVOUDIG = 128;          // driehoeken
function gat(voor, na, pos, plek) {
  const nr = new Map(), ouder = [], stukken = new Map();
  const id = (v) => { const p = plek[v]; let k = nr.get(p); if (k === undefined) { k = ouder.length; nr.set(p, k); ouder.push(k); } return k; };
  const top = (i) => { while (ouder[i] !== i) { ouder[i] = ouder[ouder[i]]; i = ouder[i]; } return i; };
  for (let i = 0; i < voor.length; i += 3) { const a = top(id(voor[i])); ouder[top(id(voor[i + 1]))] = a; ouder[top(id(voor[i + 2]))] = a; }
  for (const [idx, w] of [[voor, 0], [na, 1]]) for (let i = 0; i < idx.length; i += 3) {
    const k = top(id(idx[i])); let s = stukken.get(k);
    if (!s) stukken.set(k, s = [[], []]);
    s[w].push(idx[i], idx[i + 1], idx[i + 2]);
  }
  let ergst = 0;
  for (const [a, b] of stukken.values()) {
    if (a.length > EENVOUDIG * 3) continue;
    const heel = aanzicht(a, pos), nu = b.length ? aanzicht(b, pos) : new Float64Array(6);
    if (!heel.some((x, k) => 0.95 * x > nu[k])) continue;
    const lo = [1e9, 1e9, 1e9], hi = [-1e9, -1e9, -1e9];
    for (const v of a) for (let h = 0; h < 3; h++) { lo[h] = Math.min(lo[h], pos[v * 3 + h]); hi[h] = Math.max(hi[h], pos[v * 3 + h]); }
    const lang = Math.max(hi[0] - lo[0], hi[1] - lo[1], hi[2] - lo[2], 1e-6);
    // elke kant telt, niet alleen de grootste: van zo'n blok zit de grootste kant in de muur
    for (let k = 0; k < 6; k++) ergst = Math.max(ergst, Math.min(Math.sqrt(Math.max(0, 0.95 * heel[k] - nu[k])), heel[k] / lang));
  }
  return ergst;
}

/**
 * indices, pos (meters, wereld), attr (nAttr getallen per hoekpunt, de normaal eerst), gewichten (meters per eenheid).
 * fijnsteFout: zoveel meter mag het fijnste niveau al van het origineel afwijken.
 * rand: hoekpunten die moeten blijven staan (1 per hoekpunt), zie maakPerVak.
 * verlies: zoveel keer telt de fout extra mee als alles wat er te zien was wegvalt. Een spijl van een hek is 15 mm dik. Valt hij weg, dan is
 * de fout ook 15 mm, op 20 m minder dan een beeldpunt, en toch wordt een hek een kale leuning (25-12-2026).
 * open: zo zwaar telt een stuk dat uit een los onderdeel wegvalt, als deel van zijn breedte (zie gat).
 * grofst: een niveau dat meer dan zoveel meter afwijkt hoeft er niet te komen.
 * stand: { blokken, groepen }: ga verder met blokjes die al een niveau hebben, in plaats van met indices (zie maakPerVak).
 * Geeft { indices, blokjes: [{ start, tel, bol, kegel, zelf, ouder }], groepen: [[x, y, z, r, fout]], fijnst, erbij }.
 * erbij: de hoekpunten na de laatste van pos, elk [hoekpunt met de plek, hoekpunt met de rest] (zie metErbij).
 */
export function maakNiveaus({ indices, pos, attr, nAttr, gewichten, blok = 128, fijnsteFout = 0, rand = null, verlies = 0, open = 0, grofst = Infinity, stand = null }) {
  let plek = zelfdePlek(pos);
  const n = pos.length / 3, bron = [], paren = new Map();
  const erbij = (p, a) => {
    if (p >= n) p = bron[p - n][0];
    if (a >= n) a = bron[a - n][1];
    if (p === a) return p;
    const s = p * 67108864 + a;
    let i = paren.get(s);
    if (i !== undefined) return i;
    paren.set(s, i = n + bron.length); bron.push([p, a]);
    if (i >= plek.length) {
      const groter = (l, maat) => { const g = new l.constructor(Math.ceil(i * 1.25 + 64) * maat); g.set(l); return g; };
      pos = groter(pos, 3); attr = groter(attr, nAttr); plek = groter(plek, 1);
    }
    for (let k = 0; k < 3; k++) pos[i * 3 + k] = pos[p * 3 + k];
    for (let k = 0; k < nAttr; k++) attr[i * nAttr + k] = attr[a * nAttr + k];
    plek[i] = plek[p];
    return i;
  };
  const vast = new Uint8Array(n);          // plekken van opgegeven blokjes: die rand blijft staan
  if (rand) for (let i = 0; i < rand.length; i++) if (rand[i]) vast[plek[i]] = 1;
  const begin = stand ? [] : fijnsteFout > 0 ? fijnsteNiveau(indices, pos, attr, nAttr, gewichten, plek, fijnsteFout, (v) => vast[plek[v]] === 1) : indices;
  const groepen = stand ? [...stand.groepen] : [[0, 0, 0, 0, 0]];         // groep 0: het fijnste niveau, zonder fout
  // heel: het aanzicht van het origineel op de plek van dit blokje
  const maakBlokje = (idx, zelf, deel = null) => ({ idx, zelf, pogingen: 0, ...omhulling(idx, pos), heel: verlies ? aanzicht(idx, pos).map((x, k) => (deel ? x * deel[k] : x)) : null });
  let wacht = stand ? stand.blokken.map((b) => ({ ...b, pogingen: 0 })) : inBlokjes(begin, pos, blok, plek).map((d) => maakBlokje(d, 0));
  const uit = [];
  const eigenaar = new Int32Array(n);
  while (wacht.length > 1) {
    const stel = groepeer(wacht, plek);
    eigenaar.fill(-1);
    stel.forEach((g, gi) => { for (const i of g) for (const v of wacht[i].idx) { const p = plek[v]; if (eigenaar[p] === -1) eigenaar[p] = gi; else if (eigenaar[p] !== gi) eigenaar[p] = -2; } });
    const nieuw = [];
    let verder = false;
    for (const g of stel) {
      const leden = g.map((i) => wacht[i]);
      const samen = new Uint32Array(leden.reduce((n, b) => n + b.idx.length, 0));
      let o = 0;
      for (const b of leden) { samen.set(b.idx, o); o += b.idx.length; }
      const doel = Math.floor(samen.length / 6) * 3;
      const los = (v) => eigenaar[plek[v]] === -2 || vast[plek[v]] === 1;
      let [res, err] = vereenvoudig(uitsnede(samen, pos, attr, nAttr, los), nAttr, gewichten, doel, 1e6);
      if (res.length > samen.length * NADEN) [res, err] = zonderNaden(samen, pos, attr, nAttr, gewichten, plek, los, doel, ['ErrorAbsolute'], erbij);
      // nog te veel: dan mogen ook losse stukjes verdwijnen (de fout is dan hun afmeting)
      if (res.length > samen.length * NADEN) [res, err] = zonderNaden(samen, pos, attr, nAttr, gewichten, plek, los, doel, ['ErrorAbsolute', 'Prune'], erbij);
      let deel = null;
      if (verlies && res.length) {
        const heel = leden.reduce((s, b) => s.map((x, k) => x + b.heel[k]), new Float64Array(6)), nu = aanzicht(res, pos), k = heel.indexOf(Math.max(...heel));
        err *= 1 + verlies * Math.max(0, 1 - nu[k] / heel[k] - 0.05);
        deel = heel.map((x, i) => (nu[i] > 0 ? x / nu[i] : 1));
      }
      if (open && res.length) err = Math.max(err, open * gat(samen, res, pos, plek));
      if (res.length > samen.length * VASTGELOPEN || !res.length || err > grofst) {
        for (const b of leden) {
          if (++b.pogingen < POGINGEN) nieuw.push(b);
          else { uit.push({ ...b, ouder: -1 }); for (const v of b.idx) vast[plek[v]] = 1; }
        }
        continue;
      }
      verder = true;
      const fout = Math.max(err, ...leden.map((b) => groepen[b.zelf][4]));
      const nr = groepen.length;
      groepen.push([...samenBol(leden.flatMap((b) => (b.zelf ? [b.bol, groepen[b.zelf]] : [b.bol]))), fout]);
      for (const b of leden.sort((a, c) => a.zelf - c.zelf)) uit.push({ ...b, ouder: nr });
      for (const d of inBlokjes(res, pos, blok, plek)) nieuw.push(maakBlokje(d, nr, deel));
    }
    wacht = nieuw;
    if (!verder && wacht.every((b) => b.pogingen >= POGINGEN - 1)) break;
  }
  for (const b of wacht) uit.push({ ...b, ouder: -1 });
  const lijst = new Uint32Array(uit.reduce((n, b) => n + b.idx.length, 0));
  let start = 0;
  const blokjes = uit.map((b) => { lijst.set(b.idx, start); const r = { start, tel: b.idx.length, bol: b.bol, kegel: b.kegel, zelf: b.zelf, ouder: b.ouder, heel: b.heel }; start += b.idx.length; return r; });
  return { indices: lijst, blokjes, groepen, fijnst: begin.length / 3, erbij: bron };
}

/** Een lijst met de hoekpunten erachter die maakNiveaus erbij maakte. plaats: dit is de lijst met plekken. */
export function metErbij(lijst, maat, erbij, plaats = false) {
  if (!lijst || !erbij.length) return lijst;
  const uit = new lijst.constructor(lijst.length + erbij.length * maat);
  uit.set(lijst);
  erbij.forEach((e, i) => { for (let k = 0; k < maat; k++) uit[lijst.length + i * maat + k] = lijst[e[plaats ? 0 : 1] * maat + k]; });
  return uit;
}

/**
 * Als maakNiveaus, maar dan per vak, en op de grens van twee vakken blijft elk punt staan. Een nok van 112 m wordt anders op de grovere niveaus
 * een paar driehoeken over de hele lengte: die moeten dan in één keer opgehaald en getekend worden, ook als je maar een stuk ervan ziet, en ze
 * passen niet in de fijne opslag van de proefkijker (delen.mjs).
 * rondes: per ronde [de maat van een vak, hoeveel een niveau hoogstens mag afwijken] in m. Wat in een ronde overblijft gaat verder in de volgende, met
 * een ruimere grens of een groter vak. Zonder grotere vakken hield elk van de duizenden vakjes zijn eigen laatste blokje, en die moeten altijd
 * klaarstaan: samen was dat meer dan er op een telefoon aan schaduw past.
 * houd: hoekpunten die op elk niveau blijven staan (1 per hoekpunt), omdat er iets op aansluit wat niet meedoet.
 */
export function maakPerVak({ indices, pos, attr, nAttr, rondes, houd = null, ...rest }) {
  const plek = zelfdePlek(pos), n = pos.length / 3, klaar = [], groepen = [[0, 0, 0, 0, 0]], erbij = [], echt = (v, k) => (v < n ? v : erbij[v - n][k]);
  const heel = (l) => { const h = new Uint32Array(l.reduce((s, b) => s + b.length, 0)); let o = 0; for (const b of l) { h.set(b, o); o += b.length; } return h; };
  // blokjes en groepen van een vak terug naar de nummers van het geheel; geeft de blokjes zonder grover niveau
  const neem = (r, terug, basis) => {
    const m = terug.length, eerste = n + erbij.length - m, open = [], nr = (g) => (g < basis.length ? basis[g] : g - basis.length + eersteGroep), eersteGroep = groepen.length;
    for (const g of r.groepen.slice(basis.length)) groepen.push(g);
    for (const [p, a] of r.erbij) erbij.push([echt(terug[p], 0), echt(terug[a], 1)]);
    for (const b of r.blokjes) {
      const q = { ...b, idx: r.indices.slice(b.start, b.start + b.tel).map((i) => (i < m ? terug[i] : i + eerste)), zelf: nr(b.zelf), ouder: b.ouder < 0 ? -1 : nr(b.ouder) };
      (q.ouder < 0 ? open : klaar).push(q);
    }
    return open;
  };
  // de eerste ronde: de driehoeken zelf
  const altijd = new Uint8Array(n);
  if (houd) for (let i = 0; i < n; i++) if (houd[i]) altijd[plek[i]] = 1;
  const van = new Int32Array(n).fill(-1), rand = altijd.slice(), per = new Map();
  for (let t = 0; t < indices.length; t += 3) {
    const h = [indices[t], indices[t + 1], indices[t + 2]], s = [0, 1, 2].map((k) => Math.floor((pos[h[0] * 3 + k] + pos[h[1] * 3 + k] + pos[h[2] * 3 + k]) / 3 / rondes[0][0])).join();
    let v = per.get(s);
    if (!v) per.set(s, v = { nr: per.size, hoeken: [] });
    v.hoeken.push(...h);
    for (const i of h) { const p = plek[i]; if (van[p] === -1) van[p] = v.nr; else if (van[p] !== v.nr) rand[p] = 1; }
  }
  let top = [], fijnst = 0;
  for (const { hoeken } of per.values()) {
    const u = uitsnede(hoeken, pos, attr, nAttr, (v) => rand[plek[v]] === 1), r = maakNiveaus({ indices: u.lokaal, pos: u.p, attr: u.a, nAttr, rand: u.slot, grofst: rondes[0][1], ...rest });
    for (const b of neem(r, u.terug, [0])) top.push(b);
    fijnst += r.fijnst;
  }
  // daarna: wat er overbleef, per groter vak
  for (const [maat, grofst] of rondes.slice(1)) {
    if (top.length < 2) break;
    const U = uitsnede(heel(top.map((b) => b.idx)), pos, attr, nAttr, null, echt), waar = zelfdePlek(U.p), wie = new Int32Array(waar.length).fill(-1), vast = new Uint8Array(waar.length), stel = new Map();
    let o = 0;
    for (const b of top) {
      const s = b.bol.slice(0, 3).map((x) => Math.floor(x / maat)).join(), lokaal = U.lokaal.subarray(o, o += b.idx.length);
      let v = stel.get(s);
      if (!v) stel.set(s, v = { nr: stel.size, blokken: [] });
      v.blokken.push({ ...b, idx: lokaal });
      for (const i of lokaal) { const p = waar[i]; if (wie[p] === -1) wie[p] = v.nr; else if (wie[p] !== v.nr) vast[p] = 1; if (altijd[plek[echt(U.terug[i], 0)]]) vast[p] = 1; }
    }
    top = [];
    for (const { blokken } of stel.values()) {
      const u = uitsnede(heel(blokken.map((b) => b.idx)), U.p, U.a, nAttr, (v) => vast[waar[v]] === 1), basis = [...new Set([0, ...blokken.map((b) => b.zelf)])];
      let q = 0;
      const stand = { groepen: basis.map((g) => groepen[g]), blokken: blokken.map((b) => ({ ...b, idx: u.lokaal.slice(q, q += b.idx.length), zelf: basis.indexOf(b.zelf) })) };
      for (const b of neem(maakNiveaus({ pos: u.p, attr: u.a, nAttr, rand: u.slot, stand, grofst, ...rest }), u.terug.map((i) => U.terug[i]), basis)) top.push(b);
    }
  }
  const alle = [...klaar, ...top];
  let start = 0;
  return { indices: heel(alle.map((b) => b.idx)), blokjes: alle.map((b) => { const r = { start, tel: b.idx.length, bol: b.bol, kegel: b.kegel, zelf: b.zelf, ouder: b.ouder }; start += r.tel; return r; }), groepen, fijnst, erbij };
}

/** Hoeveel driehoeken er getekend worden als overal dezelfde fout (in meters) mag. Voor het log. */
export function bijFout(n, fout) {
  let d = 0;
  for (const b of n.blokjes) if (n.groepen[b.zelf][4] <= fout && (b.ouder < 0 || n.groepen[b.ouder][4] > fout)) d += b.tel / 3;
  return d;
}
