// Hoe de camera beweegt als hij zelf ergens heen gaat: langs welke lijn, hoe snel, en waar hij onderweg naar kijkt. Dat ligt vast voordat hij vertrekt.
// Nergens zit een sprong in de snelheid, ook niet aan het begin: ging de camera al ergens heen, dan loopt die beweging over in de nieuwe.
import { eenheid, inprod, klem, lengte, meng, min, plus, rad } from './wiskunde.js';

const OP = 11, REM = 9, ZIJ = 13;          // m/s²: zo hard mag hij optrekken, remmen en door een bocht gaan
const LANGST = (weg) => 6 + weg / 60;      // s: langer duurt een rit van zoveel meter niet; dan gaat alles naar verhouding sneller
const WEG = 0.9;                           // m: zo ver blijft hij van een paal
const TIK = 1 / 60, tikken = (s) => () => s / 3 / TIK;

export const LENS = [14, 80];              // graden: zo ver kun je in- en uitzoomen
/** De lens als getal waarin gelijke stappen er even groot uitzien. Van 60 naar 50 graden is een kleine stap, van 26 naar 16 een grote. */
export const lens = (fov) => Math.log(Math.tan(rad(fov) / 2)), fovVan = (l) => (Math.atan(Math.exp(l)) * 360) / Math.PI;
/** Dezelfde richting als b, maar dan zo geteld dat het vanaf a de kortste kant om is. */
const kortste = (a, b) => { let d = (b - a) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; return a + d; };
/** Zoveel seconden duurt een rustige draai: een kwartslag ruim twee, een halve slag vier. */
const draaitijd = (hoek) => 0.6 + Math.abs(hoek) / 0.9;
/** Wat er van een snelheid overblijft: de camera schuift nog even door, en komt terug op zijn lijn. */
const uitloop = (t, duur) => (t < duur ? t * (1 - t / duur) ** 3 : 0);
const flank = (x) => x * x * x * (1 - x / 2);
/** Van 0 naar 1: op gang komen in het deel `op`, dan gelijkmatig, en uitlopen in het deel `af`. */
function verloop(t, op = 0.36, af = 0.46) {
  if (t <= 0) return 0;
  if (t >= 1) return 1;
  const v = 1 / (1 - (op + af) / 2);
  if (t < op) return v * op * flank(t / op);
  return t > 1 - af ? 1 - v * af * flank((1 - t) / af) : v * (t - op / 2);
}

/** Leest een rij getallen tussen twee nummers in. */
const lees = (rij, i) => { const a = klem(Math.floor(i), 0, rij.length - 1); return a + 1 < rij.length ? meng(rij[a], rij[a + 1], i - a) : rij[a]; };
/** Maakt van elk getal het gemiddelde van zijn buren, tot straal(i) plekken terug en vooruit, drie keer achter elkaar. Dan is elke knik weg. Begin en eind
 *  blijven precies waar ze zijn, en wat al recht was blijft recht. De straal hoeft geen heel getal te zijn: afronden geeft een bocht vol kleine knikjes. */
function strijk(rij, straal) {
  const n = rij.length, som = new Float64Array(n + 1);
  for (let keer = 0; keer < 3; keer++) {
    for (let i = 0; i < n; i++) som[i + 1] = som[i] + rij[i];
    for (let i = 0; i < n; i++) { const r = Math.min(straal(i), i, n - 1 - i) + 0.5; rij[i] = (lees(som, i + 0.5 + r) - lees(som, i + 0.5 - r)) / (2 * r); }
  }
  return rij;
}

/** Een vloeiende lijn langs punten. ruim: zoveel meter voor een knik mag de bocht al beginnen. vast: de nummers van de punten waar hij recht en precies
 *  doorheen moet, zoals een deur; hoe dichterbij, hoe krapper de bocht. hard(x, y, z): hoeveel m/s het daar hoogstens gaat. dichtst(p, ver): wat er binnen
 *  ver meter staat, als [afstand, x, z]. */
export class Lijn {
  constructor(punten, { ruim = 1, vast = [], hard, dichtst }) {
    const op = [0];
    punten.slice(1).forEach((p, i) => op.push(op[i] + lengte(min(p, punten[i]))));
    const lang = op.at(-1), n = Math.max(9, Math.ceil(lang / Math.max(0.05, lang / 1500)) + 1), stap = lang / (n - 1), as = [0, 1, 2].map(() => new Float64Array(n));
    for (let i = 0, j = 0; i < n; i++) {
      while (j < op.length - 2 && op[j + 1] < i * stap) j++;
      const t = klem((i * stap - op[j]) / (op[j + 1] - op[j] || 1), 0, 1);
      as.forEach((a, k) => { a[i] = meng(punten[j][k], punten[j + 1][k], t); });
    }
    if (stap) for (const a of as) strijk(a, (i) => Math.min(ruim, ...vast.map((j) => Math.abs(op[j] - i * stap))) / (3 * stap));
    const deuren = vast.map((j) => Math.round(op[j] / stap));
    Object.assign(this, { x: as[0], y: as[1], z: as[2], n, stap, deuren });
    if (dichtst && stap) this.wijkUit(dichtst, [0, ...deuren, n - 1]);
    const m = stap && Math.round(0.5 / stap);
    this.hard = this.x.map((x, i) => {
      // hoe scherp de bocht hier is, gemeten over een halve meter terug en vooruit
      const q = this.op(i), krom = m && i >= m && i + m < n ? lengte(min(eenheid(min(this.op(i + m), q)), eenheid(min(q, this.op(i - m))))) / (m * stap) : 0;
      return Math.min(hard(x, this.y[i], this.z[i]), Math.sqrt(ZIJ / Math.max(krom, 1e-3)));
    });
  }
  op(i) { return [lees(this.x, i), lees(this.y, i), lees(this.z, i)]; }
  /** Staat er een paal in de weg, dan gaat de lijn er met een flauwe bocht omheen. Niet vlak bij een deur, of bij het begin of het eind. */
  wijkUit(dichtst, vast) {
    const palen = [];
    for (let i = 0, was = null; i < this.n; i += Math.ceil(0.3 / this.stap)) {
      const vrij = Math.min(...vast.map((v) => Math.abs(v - i))) * this.stap, p = this.op(i), [a, x, z] = vrij > 4 ? dichtst(p, WEG) : [WEG];
      if (a >= WEG) was = null; else if (!was) palen.push(was = { a, i, vrij, opzij: [p[0] - x, p[2] - z] }); else if (a < was.a) Object.assign(was, { a, i, vrij, opzij: [p[0] - x, p[2] - z] });
    }
    for (const { i, vrij, opzij } of palen) {
      const r = this.richting(i), d = opzij[1] * r[0] - opzij[0] * r[2], uit = (d < 0 ? -1 : 1) * WEG - d, lang = Math.min(10, vrij) / this.stap;
      for (let k = Math.ceil(i - lang); k < i + lang; k++) { const deel = (1 - ((k - i) / lang) ** 2) ** 3; this.x[k] -= r[2] * uit * deel; this.z[k] += r[0] * uit * deel; }
    }
  }
  richting(i) { const k = klem(Math.round(i), 1, this.n - 1); return eenheid(min(this.op(k), this.op(Math.max(0, k - 5)))); }
  /** Hoe laat de camera op elke plek is, als hij met v0 begint en stil eindigt. Hij komt zacht op gang, remt op tijd voor een deur of een bocht, en rolt uit.
   *  f: zoveel keer zo snel als normaal. */
  tijden(v0, f) {
    const { n } = this, v = this.hard.map((x) => x * f), tijd = new Float64Array(n), weg = new Float64Array(n);
    for (let i = 1; i < n; i++) weg[i] = Math.hypot(this.x[i] - this.x[i - 1], this.y[i] - this.y[i - 1], this.z[i] - this.z[i - 1]);
    v[0] = Math.min(v0, v[0]); v[n - 1] = 0;
    for (let i = 1; i < n; i++) v[i] = Math.min(v[i], Math.sqrt(v[i - 1] ** 2 + 2 * weg[i] * OP * f * f * Math.min(1, 0.25 + v[i - 1] / (3 * f))));
    for (let i = n - 1; i > 0; i--) v[i - 1] = Math.min(v[i - 1], Math.sqrt(v[i] ** 2 + 2 * weg[i] * REM * f * f * Math.min(1, 0.12 + v[i] / (4 * f))));
    for (let i = 1; i < n; i++) tijd[i] = tijd[i - 1] + (2 * weg[i]) / Math.max(1e-3, v[i] + v[i - 1]);
    return { tijd, duur: tijd[n - 1], v0: v[0] };
  }
}

/** Eén keer ergens heen. van: hoe de camera nu staat. naar: waar je straks naar kijkt, of niets als je onderweg zelf rondkijkt. vaart: hoe snel hij nu beweegt
 *  en draait, per seconde. vooruit: kijk onderweg waar je heen gaat. raakt(p, d): staat er een muur als hij op p zoveel opzij schuift. zakt: zoveel hoger
 *  begint hij dan de lijn. */
export class Rit {
  constructor(lijn, van, naar, vaart, { duur, vooruit = false, raakt = () => false, zakt = 0 } = {}) {
    Object.assign(this, { lijn, van, naar, vaart, zakt, kijk: null });
    const r = lijn.richting(0), mee = Math.max(0, inprod(r, vaart.pos)), draai = naar && !vooruit ? draaitijd(kortste(van.yaw, naar.yaw) - van.yaw) : 0, gewoon = lijn.tijden(mee, 1).duur;
    const f = gewoon / (duur || Math.max(Math.min(gewoon, LANGST(lijn.n * lijn.stap)), draai)) || 1, plan = () => { const p = lijn.tijden(mee, f); this.v0 = p.v0; this.deel(p, draai, 0.5 / Math.max(1, f)); if (vooruit) this.richt(); };
    this.tijdEind = Infinity; plan();
    if (!vooruit) { this.tijdEind = this.duur; if (naar) this.yaw = kortste(van.yaw, naar.yaw); }
    // Eerst draaien, dan pas door de deur. En na de laatste deur blijft er genoeg tijd over om rustig te draaien naar wat er te zien is.
    else for (let keer = 0; keer < 4 && Math.max(this.haast.voor, this.haast.na) > 1.03; keer++) { const { voor, na } = this.haast; lijn.hard = lijn.hard.map((v, i) => v / (i < lijn.deuren[0] ? klem(voor, 1, 3) : i > lijn.deuren.at(-1) ? klem(na, 1, 3) : 1)); plan(); }
    // Gaat de camera al de goede kant op, dan begint hij met die snelheid. Wat overblijft, opzij of te hard, loopt uit, maar niet door een muur heen.
    this.rest = plus(vaart.pos, r, -this.v0);
    this.tijdRest = Math.min(this.duur, klem(0.6 + lengte(this.rest) / 12, 0.6, 2));
    for (let t = 0; t < this.tijdRest && this.tijdRest > 0.05; t += 0.05) if (raakt(this.plaats(t), plus([0, 0, 0], this.rest, uitloop(t, this.tijdRest)))) { this.tijdRest *= 0.7; t = 0; }
  }
  /** Op elke tik de plek op de lijn. Die wordt ook gladgestreken, over zoveel seconden, zodat optrekken en remmen in elkaar overlopen. */
  deel({ tijd, duur }, minst, zacht) {
    this.duur = Math.max(duur, minst, TIK);
    const n = Math.ceil(this.duur / TIK) + 1, plek = this.plek = new Float64Array(n);
    this.tik = this.duur / (n - 1);
    for (let k = 1, i = 1; k < n; k++) { while (i < tijd.length - 1 && tijd[i] < k * this.tik) i++; plek[k] = i - 1 + klem((k * this.tik - tijd[i - 1]) / (tijd[i] - tijd[i - 1] || 1), 0, 1); }
    plek[n - 1] = tijd.length - 1; strijk(plek, tikken(zacht));
  }
  /** Wanneer de blik draait: eerst naar waar je heen gaat, en na de laatste deur naar wat er straks te zien is. Is er dan nog een heel eind te gaan, dan kijkt
   *  de camera daar eerst nog vooruit, behalve als hij daarvoor te veel heen en weer moet draaien. haast: hoeveel te kort de tijd is voor en na de deuren. */
  richt() {
    const { lijn, van, naar, plek, duur, tik } = this, laatste = lijn.deuren.at(-1), bij = (i) => Math.max(0.1, plek.findIndex((k) => k >= i) * tik), rest = duur - Math.max(0, bij(laatste) - 0.4);
    const kies = (tot) => {
      const kijk = this.vooruit(tot);
      let eind = rest, nu, yaw, nodig;
      for (let k = 0; k < 4; k++) { nu = lees(kijk.yaw, (duur - eind) / tik); yaw = kortste(nu, naar.yaw); nodig = draaitijd(yaw - nu); eind = Math.min(rest, nodig); }
      return { kijk, yaw, eind, nodig, hoek: Math.abs(kijk.yaw[0] - van.yaw) + Math.abs(nu - kijk.yaw[0]) + Math.abs(yaw - nu) };
    };
    let k = kies(laatste); const ver = kies(lijn.n - 1);
    if (rest > ver.eind + 1.5 && ver.hoek < 0.8 * duur) k = ver; else k.eind = Math.min(rest, Math.max(k.nodig, 0.8 * rest));
    const tijdDeur = bij(lijn.deuren[0]), heen = draaitijd(Math.max(...[0, tijdDeur / tik].map((i) => Math.abs(lees(k.kijk.yaw, i) - van.yaw))));
    Object.assign(this, { kijk: k.kijk, yaw: k.yaw, tijdEind: k.eind, tijdHeen: Math.min(heen, duur * 0.7), haast: { voor: (0.75 * heen) / tijdDeur, na: (0.85 * k.nodig) / rest } });
  }
  /** Per tik waar je onderweg naar kijkt: naar de deur waar je heen gaat, en is er geen deur meer, naar waar je over een seconde bent. Na `tot` telt de lijn als
   *  rechtdoor. De hoek telt door, zodat een bocht nooit de verkeerde kant om gaat. */
  vooruit(tot) {
    const { lijn, plek } = this, n = plek.length, yaw = new Float64Array(n), pitch = new Float64Array(n), eind = lijn.op(tot), r = lijn.richting(tot), op = (i) => (i < tot ? lijn.op(i) : plus(eind, r, (i - tot) * lijn.stap));
    for (let k = 0, was = this.van.yaw; k < n; k++) {
      const hard = ((plek[Math.min(n - 1, k + 1)] - plek[Math.max(0, k - 1)]) * lijn.stap) / (2 * this.tik), deur = lijn.deuren.find((i) => i >= plek[k]) ?? -Infinity;
      const d = min(op(Math.max(plek[k] + (2.5 + hard) / lijn.stap, deur + 3 / lijn.stap)), op(plek[k]));
      was = yaw[k] = kortste(was, Math.atan2(-d[0], -d[2])); pitch[k] = Math.atan2(d[1], Math.hypot(d[0], d[2]));
    }
    return { yaw: strijk(yaw, tikken(0.6)), pitch: strijk(pitch, tikken(0.6)) };
  }
  /** Waar op zijn lijn de camera na t seconden is. */
  plaats(t) { return this.lijn.op(lees(this.plek, t / this.tik)); }
  /** Hoe de camera staat na t seconden. */
  op(t) {
    const { van, naar, vaart } = this, k = t / this.tik, uit = { pos: plus(this.plaats(t), this.rest, uitloop(t, this.tijdRest)), deel: verloop(t / this.duur) };
    if (this.zakt) uit.pos[1] += this.zakt * (1 - verloop(t / Math.min(0.9 + Math.abs(this.zakt) / 8, this.duur), 0.5, 0.5));
    if (!naar) return uit;
    const eind = verloop((t - this.duur + this.tijdEind) / this.tijdEind), glij = uitloop(t, Math.min(0.9, this.duur));
    const blik = (w, doel) => meng(this.kijk ? meng(van[w], lees(this.kijk[w], k), verloop(t / this.tijdHeen)) : van[w], doel, eind) + vaart[w] * glij;
    uit.yaw = blik('yaw', this.yaw); uit.pitch = blik('pitch', naar.pitch);
    // inzoomen gebeurt pas als je er bijna bent, uitzoomen voordat je vaart maakt: door een sterke lens lijkt elke beweging veel groter
    const a = lens(van.fov), b = lens(naar.fov), z = t / this.duur, l = meng(a, b, verloop(b < a ? (z - 0.25) / 0.75 : z / 0.75)), f = fovVan(l);
    uit.fov = klem(fovVan(l + vaart.lens * glij), Math.min(f, LENS[0]), Math.max(f, LENS[1]));
    return uit;
  }
}
