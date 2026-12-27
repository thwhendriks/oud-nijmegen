// De geluidsmotor: maakt alles wat je hoort, zet het om je hoofd en laat het nagalmen. In de browser draait hij op een eigen draad (AudioWorklet,
// onderaan), zodat een traag beeld geen gekraak geeft. Er zitten geen opnames in: elk geluid wordt hier gemaakt.
//
// Hij weet niets van het station. Wat hij moet weten komt van geluid.js: waar je oren zijn, welke bronnen er zijn, en van ruimte.js per bron de weg naar je
// oor en hoe de ruimte om je heen klinkt. Dit bestand haalt niets op en gebruikt niets anders, zodat het ook in Node draait, voor de toetsen.
//
// Maten: geluidsdruk in pascal (1 Pa is 94 dB), plekken in meters met de assen van de kijker (x langs de gevel, y omhoog, z naar het plein).
const BLOK = 128;                          // zoveel monsters gaan er tegelijk doorheen
const KNIP = [354, 2828];                  // Hz: de grenzen tussen laag, midden en hoog; de middens van de octaven ernaast, zie [banden] in geluid.toml
const OCTAVEN = [125, 250, 500, 1000, 2000, 4000, 8000], GROEP = [[0, 2], [2, 5], [5, 7]];      // Hz: welke octaven bij laag, midden en hoog horen
const HOOFD = 0.0875, SNELHEID = 340.4;    // m: straal van een hoofd; m/s: geluid
const DICHTST = 0.6;                       // m: dichterbij wordt een bron niet luider
const TRAAG = 0.09, HARDST = 36;           // s en dB per s: zo snel mag een sterkte veranderen. Dat blijft onder 3 dB per 50 ms, dus er springt niets
const LUID = 4;                            // van pascal naar het bereik van de luidspreker: 60 dB komt dan op -22 dB onder het hoogste uit
// Een luidspreker kan niet van een zucht wind tot een klap in je handen: het verschil tussen zacht en hard is hier kleiner dan in het echt. Het volume volgt
// het bed, dat is alles wat aanhoudend klinkt, zoals de stad en de bladeren. Is dat 10 dB zachter, dan gaat het volume 5,5 dB omhoog. Wat ver boven het bed
// uitsteekt wordt getemperd: vanaf BOVEN dB blijft daar nog maar een deel van over. Je eigen stappen meer dan een vogel: die hoor je zelf ook nauwelijks
const BED = { nul: 57.5, deel: 0.55, meest: 20 }, BOVEN = [6, 0.4], EIGEN = [0, 0.3];
const temper = (x, [vanaf, deel]) => (x > vanaf ? (vanaf - x) * (1 - deel) : 0);          // dB erbij

const klem = (x, a, b) => (x < a ? a : x > b ? b : x);
export const pascal = (db) => 2e-5 * 10 ** (db / 20);
/** Toeval dat je kunt herhalen: van 0 tot 1. */
function toeval(zaad) { let s = zaad | 0 || 1; return () => { s = (Math.imul(s, 1664525) + 1013904223) | 0; return (s >>> 0) / 4294967296; }; }
/** Zo ver ligt een eenvoudig filter (een pool) per monster op weg naar zijn doel. */
const pool = (hz, fs) => 1 - Math.exp((-2 * Math.PI * hz) / fs);

// ---------------------------------------------------------------- de wind
/** De vlagen waar de bomen in beeld op buigen: zoveel keer de gewone wind op tijd s. Dezelfde som als vlaag in planten.js; toets_klank.mjs wind vergelijkt ze. */
export function vlaag(s0) { const s = s0 + 1.6 * Math.sin(s0 * 0.13); return klem(1 + 0.4 * Math.sin(s * 0.7) + 0.3 * Math.sin(s * 1.7 + 2) + 0.15 * Math.sin(s * 4.1 + 5), 0.35, 1.6); }
/** De wind waait in vlagen over het plein. Een vlaag trekt met de wind mee: eerst ruist de ene boom, dan de volgende. */
class Wind {
  constructor(kans) { this.t = 0; this.klok = null; this.mis = 0; this.kracht = this.naar = 3; this.tabel = Float32Array.from({ length: 1024 }, () => kans()); this.waarheen = [0.86, 0.51]; }        // m/s; uit het zuidwesten
  /** klok: de tijd waarop de bomen in beeld buigen, of null als ze stilstaan: dan komen de vlagen uit een tabel met toeval. Kleine verschillen lopen vanzelf bij. */
  zet(kracht, klok = null) { this.naar = kracht; if (klok === null || this.klok === null || Math.abs(klok - this.klok) > 1) { this.klok = klok; this.mis = 0; } else this.mis = klok - this.klok; }
  stap(dt) { this.t += dt; this.kracht += (this.naar - this.kracht) * dt; if (this.klok !== null) { const d = this.mis * Math.min(1, 2 * dt); this.klok += dt + d; this.mis -= d; } }
  ruis(x) { const i = Math.floor(x), f = x - i, g = f * f * (3 - 2 * f), a = this.tabel[i & 1023], b = this.tabel[(i + 1) & 1023]; return a + (b - a) * g; }
  /** Hoe hard het nu op een plek waait (m/s). Gemiddeld is dat `kracht`, in een vlaag de helft meer. */
  op(x, z) {
    const ver = (x * this.waarheen[0] + z * this.waarheen[1]) / 4.5; if (this.klok !== null) return this.kracht * vlaag(this.klok - ver);
    const s = this.t - ver + 5000, v = 0.5 * this.ruis(s / 9) + 0.32 * this.ruis(s / 3.7 + 300) + 0.18 * this.ruis(s / 1.3 + 700);
    return this.kracht * klem(1 + 2.2 * (v - 0.5), 0.35, 1.6);
  }
}

// ---------------------------------------------------------------- de regen
/** Zoveel mm per uur valt er. Regen begint en stopt nooit opeens, en van een afdak druipt het nog een minuut na. */
class Bui {
  constructor() { this.mm = this.naar = this.druip = 0; this.sterk = [0, 0]; }          // druip: 0 tot 1; sterk: Pa, 4 mm per uur op een leeg plein, en vlak onder een golfplaten dak
  stap(dt) { this.mm += (this.naar - this.mm) * Math.min(1, dt); if (this.mm < 0.01 && !this.naar) this.mm = 0; const vol = Math.min(1, this.mm / 2); this.druip += (vol - this.druip) * dt * (vol > this.druip ? 0.25 : 0.03); if (this.druip < 0.01 && !vol) this.druip = 0; }
}
/** Zoveel keer meer energie geeft mm regen per uur dan 4 mm: bij tien keer zo veel 17 dB. De bron staat in geluid.toml, bij [geluid.regen]. */
const REGENT = (mm) => (mm / 4) ** 1.7;
/** Hoe hard een dikke druppel neerkomt: de meeste zacht, een enkele hard. */
const tik = (kans) => Math.min(8, (-Math.log(1 - kans())) ** 1.5);
/** De druppels die je los hoort: alleen de dikste, van 2,5 mm en meer. Dat is een op de zestig, maar samen geven ze ruim een derde van het geluid. Bij 4 mm per uur vallen
 *  er zo'n tien per m2 per s (naar Marshall en Palmer 1948); hier zijn het er minder en zijn ze harder, dat scheelt rekentijd. Regent het harder, dan vallen er vooral
 *  meer. Soorten zoals ruimte.js ze nummert. vaak: per s en per m2 (rand: per m) bij 4 mm per uur; hard: op 1 m, tegenover alle regen samen op een leeg plein (dak: tegenover vlak onder een
 *  golfplaten dak); ruis: [van, tot (Hz), s] van de klap; toon: [van, tot (Hz), s, deel van het geluid] van wat er meetrilt; dicht: hoogstens zo dichtbij (m). */
const DRUPPELS = [
  { vaak: 4, hard: 0.057, ruis: [1800, 9000, 0.0022], toon: [2200, 5200, 0.006, 0.25], dicht: 0.6 },          // op steen
  { vaak: 4, hard: 0.026, ruis: [350, 2600, 0.005], toon: [300, 700, 0.008, 0.2], dicht: 0.6 },               // op gras of grind
  { vaak: 4, hard: 0.064, ruis: [1500, 6000, 0.002], toon: [1400, 4200, 0.014, 0.8], dicht: 0.6 },            // in water: de druppel neemt een belletje lucht mee, en dat geeft een toon
  { vaak: 130, hard: 0.015, ruis: [130, 850, 0.007], toon: [140, 320, 0.01, 0.2], dicht: 0.15 },                // op je hoed en je schouders
  { vaak: 0.5, hard: 0.3, ruis: [900, 6500, 0.004], toon: [1200, 3400, 0.012, 0.5], dicht: 0.6 },               // van de rand van een afdak: minder, maar veel dikker
  { vaak: 0.5, hard: 0.36, ruis: [600, 3600, 0.009], toon: [900, 3000, 0.012, 0.08], dicht: 0.6, dak: 1 },      // op een dun dak boven je. De plaat trilt in honderden tonen tegelijk: een kort ruisje
];
const VARIANT = 12;                        // van elke soort zoveel verschillende
/** Losse druppels dicht bij je. Elke druppel valt op een plek die ruimte.js heeft gevonden, en klinkt daar ook: midden op het plein overal om je heen, onder een
 *  afdak alleen voor je. Ze worden een keer gemaakt en daarna alleen nog afgespeeld, dus honderden per seconde kosten bijna niets. */
class Spetters {
  constructor(fs, kans) {
    Object.assign(this, { fs, kans, plek: null, klank: DRUPPELS.map(() => []), regen: { som: 0, tot: [], wie: [] }, rand: { som: 0, tot: [], wie: [] }, klinkt: false });
    this.stem = Array.from({ length: 48 }, () => ({ x: null, i: 0, g: [0, 0], d: [0, 0], k: [1, 1], y: [0, 0], w: 0 }));
  }
  /** plek: telkens vijf getallen, zie regen in ruimte.js. */
  zet(plek) {
    this.plek = plek; for (const l of [this.regen, this.rand]) { l.som = 0; l.tot.length = l.wie.length = 0; }
    for (let i = 0; i < plek.length; i += 5) { const l = plek[i + 4] === 4 ? this.rand : this.regen; l.tot.push((l.som += plek[i + 3] * DRUPPELS[plek[i + 4]].vaak)); l.wie.push(i); }
  }
  /** Maakt een druppel, met energie 1. */
  maak(soort) {
    const { fs, kans } = this, { ruis: [van, tot, s0], toon: [laag, hoog, t0, deel] } = DRUPPELS[soort], s = s0 * (0.6 + 0.8 * kans()), r = t0 * (0.6 + 0.8 * kans()), n = Math.round(Math.max(6 * s, 4 * r) * fs), a = new Float32Array(n), b = new Float32Array(n);
    const kv = pool(van, fs), kt = pool(tot, fs), hz = laag * (hoog / laag) ** kans(), na = deel > 0.4 ? 0.002 + 0.006 * kans() : 0; let v = 0, w = 0, fase = 0, e = 0, f = 0;
    for (let i = 0; i < n; i++) {
      const u = i / fs - na, uit = Math.min(1, (n - i) / 40); w += kt * (kans() * 2 - 1 - w); v += kv * (w - v); a[i] = (w - v) * Math.exp(-i / fs / s) * uit; e += a[i] ** 2;
      if (u > 0) { fase += (hz * (1 + 0.12 * Math.min(1, u / r))) / fs; b[i] = Math.sin(6.283185307 * fase) * Math.exp(-u / r) * Math.min(1, u * 3000) * uit; f += b[i] ** 2; }
    }
    const x = Math.sqrt(((1 - deel) * fs) / e), y = Math.sqrt((deel * fs) / f); this.klank[soort].push(a.map((q, i) => x * q + y * b[i]));
  }
  /** Laat er gemiddeld m vallen in de komende n monsters. sterk: zoveel keer de sterkte bij 4 mm per uur. */
  val(K, lijst, m, sterk, n) {
    const { kans, plek, fs } = this, { oor, H } = K;
    for (let na = -Math.log(1 - kans()); na < m; na -= Math.log(1 - kans())) {
      const s = this.stem.find((q) => !q.x), wie = kans() * lijst.som; if (!s) return;
      let a = 0, b = lijst.tot.length - 1; while (a < b) { const q = (a + b) >> 1; if (lijst.tot[q] < wie) a = q + 1; else b = q; }
      const i = lijst.wie[a], soort = plek[i + 4], D = DRUPPELS[soort], keus = this.klank[soort]; if (!keus.length) continue;
      const ruim = soort < 3 || D.dak ? Math.min(3, Math.sqrt(plek[i + 3])) : 0.2, x = plek[i] - oor[0] + ruim * (kans() - 0.5), y = plek[i + 1] - oor[1], z = plek[i + 2] - oor[2] + ruim * (kans() - 0.5), l = Math.hypot(x, y, z), d = Math.max(D.dicht, l), c = (x * H[0] + z * H[2]) / l;
      const h = K.bui.sterk[D.dak || 0] * D.hard * sterk * 0.45 * tik(kans);
      s.x = keus[Math.floor(kans() * keus.length)]; s.i = -Math.floor((na / m) * n); s.w = h * Math.sqrt(K.som?.[1] || 0);
      for (let q = 0; q < 2; q++) { const e = q ? c : -c; s.g[q] = (h / d) * (1 + 0.45 * e); s.d[q] = Math.round(((HOOFD * (1 - e)) / SNELHEID) * fs); s.k[q] = e < 0 ? pool(12000 * 8 ** e, fs) : 1; s.y[q] = 0; }
    }
  }
  /** Telt de druppels bij beide oren op, en bij wat er nagalmt. */
  vul(K, L, R, n) {
    const { bui } = K, dt = n / this.fs; if (!bui.druip && !this.klinkt) return;
    const s = this.klank.findIndex((q) => q.length < VARIANT); if (s >= 0) this.maak(s);                   // telkens een, dan hapert er niets
    if (this.plek && bui.druip) {
      const m = bui.mm / 4; this.val(K, this.rand, this.rand.som * bui.druip * dt, 1, n);
      if (m) this.val(K, this.regen, Math.min(900, this.regen.som * m ** 1.2) * dt, m ** 0.25, n);          // meer dan 900 per s hoor je niet meer los
    }
    this.klinkt = false;
    for (const q of this.stem) if (q.x) {
      const { x, i: van } = q, m = x.length; this.klinkt = true;
      for (let o = 0; o < 2; o++) { const uit = o ? R : L, g = q.g[o], k = q.k[o], j = van - q.d[o], tot = Math.min(n, m - j); let y = q.y[o]; for (let i = Math.max(0, -j); i < tot; i++) { y += k * (x[j + i] - y); uit[i] += g * y; } q.y[o] = y; }
      if (q.w) for (let i = Math.max(0, -van), tot = Math.min(n, m - van), a = K.n + KRAP + 32; i < tot; i++) K.in[(a + i) & RM] += q.w * x[van + i];
      if ((q.i += n) > m + 100) q.x = null;
    }
  }
}

// ---------------------------------------------------------------- geluiden maken
/** Een toon die glijdt, met boventonen: het bouwsteentje van alle vogels. */
class Toon {
  constructor(fs, kans) { this.fs = fs; this.kans = kans; this.nog = 0; this.wacht = 0; }
  /** na: s wachten; duur: s; f: [begin, midden, eind] in Hz, of een rij [waar (0 tot 1), Hz]; top: waar het midden ligt; harm: sterkte per boventoon; op en af: s
   *  aanzwellen en wegsterven; tril: [Hz, deel] op en neer in toonhoogte; rol: [Hz, diepte] in sterkte; ruw: hoe onregelmatig de toon is; hees: hoe schor; sterk: Pa. */
  begin({ na = 0, duur, f, top = 0.5, harm = [1], op = 0.01, af = 0.02, tril = null, rol = null, ruw = 0, hees = 0, sterk = 1 }) {
    Object.assign(this, { wacht: Math.round(na * this.fs), duur: Math.round(duur * this.fs), rij: f[0].length ? f.map(([t, hz]) => [t, Math.log(hz)]) : null, f: f[0].length ? null : f.map(Math.log), top, harm, op, af, tril, rol, ruw, hees, sterk, i: 0, fase: this.kans(), stoor: 0, h: 0, s1: 0 });
    this.nog = this.wacht + this.duur;
  }
  /** Hoe hoog is de toon op t (0 tot 1)? De logaritme van Hz. */
  hoog(t) {
    const { rij, f, top } = this;
    if (!rij) return t < top ? f[0] + (f[1] - f[0]) * Math.sin((t / top) * 1.5708) : f[1] + (f[2] - f[1]) * (1 - Math.cos(((t - top) / (1 - top)) * 1.5708));
    let i = 1; while (i < rij.length - 1 && t > rij[i][0]) i++;
    const [a, x] = rij[i - 1], [b, y] = rij[i], u = klem((t - a) / (b - a), 0, 1); return x + (y - x) * u * u * (3 - 2 * u);
  }
  vul(x, n) {
    let k = 0;
    if (this.wacht) { k = Math.min(n, this.wacht); this.wacht -= k; this.nog -= k; }
    const { fs, duur, harm, tril, rol, hees } = this, H = harm.length;
    while (k < n && this.i < duur) {
      const m = Math.min(16, n - k, duur - this.i), t = this.i / duur, s = this.i / fs, rest = (duur - this.i) / fs;
      const l = this.hoog(t);
      this.stoor += (this.kans() - 0.5 - this.stoor) * 0.4;
      let hz = Math.exp(l) * (1 + this.ruw * this.stoor); if (tril) hz *= 1 + tril[1] * Math.sin(6.2832 * tril[0] * s);
      let h = this.sterk * Math.min(1, s / this.op) * Math.min(1, rest / this.af); h *= h < this.sterk ? h / this.sterk : 1;
      if (rol) h *= 1 - rol[1] * (0.5 + 0.5 * Math.cos(6.2832 * rol[0] * s));
      const dh = (h - this.h) / m, df = hz / fs;
      for (let q = 0; q < m; q++) {
        this.fase += df; this.h += dh;
        let y = 0; const p = 6.283185307 * this.fase;
        for (let b = 0; b < H; b++) if (hz * (b + 1) < fs * 0.45) y += harm[b] * Math.sin(p * (b + 1));
        if (hees) { this.s1 += 0.07 * (this.kans() * 2 - 1 - this.s1); y *= 1 + hees * 9 * this.s1; }          // een schorre stem: de sterkte trilt snel en ongelijk
        x[k + q] += y * this.h;
      }
      this.fase -= Math.floor(this.fase); k += m; this.i += m; this.nog -= m;
    }
  }
}

/** Een vogel, of een paar bij elkaar. Elk type geeft de tonen van een roep, en hoe lang het na het begin daarvan stil is (s). De getallen staan met hun bron in
 *  geluid.toml. */
const VOGELS = {
  // een mus tjilpt: twee noten die snel stijgen en dan vallen, telkens net iets anders, en vaak met een paar tegelijk in dezelfde struik
  mus({ kans, eigen }) {
    eigen.nog ??= 0; if (eigen.nog-- <= 0) { eigen.nog = 5 + Math.floor(kans() * 14); eigen.f = [4236, 4872, 5317][Math.floor(kans() * 3)] * (0.96 + 0.08 * kans()); eigen.tempo = 0.5 + 0.45 * kans(); eigen.deel = 0.38 + 0.2 * kans(); }
    const f = eigen.f * (0.97 + 0.06 * kans()), duur = 0.12 + 0.03 * (kans() + kans() - 1), een = duur * eigen.deel, sterk = 0.7 + 0.4 * kans(), harm = [1, 0.2, 0.05];
    const tonen = [{ duur: een, f: [0.62 * f, 0.94 * f, 0.72 * f], top: 0.45, harm, op: 0.004, af: 0.012, ruw: 0.03, sterk: 0.8 * sterk }, { na: een * 0.92, duur: duur - een, f: [0.7 * f, 1.04 * f, 0.55 * f], top: 0.3, harm, op: 0.004, af: 0.022, ruw: 0.04, sterk }];
    return [tonen, eigen.nog ? eigen.tempo * (0.8 + 0.4 * kans()) : 3 + 11 * kans()];
  },
  // een merel fluit een strofe van vijf tot negen klanken die bijna aan elkaar vastzitten, met zacht en hoog gekwetter erachteraan, en wacht dan. Hij heeft een
  // vast rijtje strofen. Geen enkele toon staat stil: hij zwiept erin, buigt, en zwiept er weer uit
  merel({ kans, eigen }) {
    eigen.strofen ??= Array.from({ length: 14 }, () => {
      const heel = 1.75 * (0.75 + 0.5 * kans()), uit = []; let na = 0, f = 1750 + 600 * kans();
      const om = (a, b) => (kans() < 0.5 ? 1 + a + b * kans() : 1 / (1 + a + b * kans()));                 // zoveel erboven of eronder
      while (na < heel) {
        f = klem(f * om(0.06, 0.3), 1550, 2850); const soort = kans(), zwiep = f * om(0.15, 0.3), uitzwiep = f * om(0.08, 0.35), harm = [1, 0.05 + 0.05 * kans(), 0.02]; let duur, k;
        if (soort < 0.2) { duur = 0.12 + 0.16 * kans(); k = { f: [[0, zwiep], [0.02 / duur, f * om(0, 0.03)], [0.5, f * om(0.01, 0.05)], [1 - 0.035 / duur, f * om(0, 0.05)], [1, uitzwiep]] }; }          // een volle fluittoon
        else if (soort < 0.52) { duur = 0.09 + 0.12 * kans(); k = { f: [f * om(0.12, 0.2), f, f * om(0.15, 0.3)], top: 0.25 + 0.5 * kans() }; }                                                        // een boog
        else if (soort < 0.78) { duur = 0.05 + 0.05 * kans(); k = { f: [f, f * om(0.1, 0.2), f * om(0.3, 0.4)], top: 0.4 }; }                                                                      // een korte haal
        else if (soort < 0.94) { duur = 0.16 + 0.16 * kans(); k = { f: [f * om(0, 0.1), f, f * om(0, 0.15)], tril: [17 + 14 * kans(), 0.06 + 0.07 * kans()] }; }                                    // een triller
        else { duur = 0.07 + 0.07 * kans(); k = { f: [f, f * 1.05, f * 0.95], rol: [90 + 60 * kans(), 0.8], hees: 0.3 }; }                                                                         // een schorre
        uit.push({ na, duur, harm, op: 0.012 + 0.012 * kans(), af: 0.02 + 0.02 * kans(), ruw: 0.02, hees: 0.08, ...k, sterk: 10 ** (0.0375 * Math.min(0, (f - 2500) / 50)) * (0.6 + 0.4 * kans()) });
        na += duur + (kans() < 0.2 ? 0.07 + 0.08 * kans() : 0.008 + 0.035 * kans());
      }
      const kwet = na + 0.02, eind = kwet + 0.64 * (0.6 + 0.8 * kans());
      for (na = kwet; na < eind; ) { const g = 3950 * (0.75 + 0.6 * kans()), duur = 0.03 + 0.06 * kans(); uit.push({ na, duur, f: [g, g * (0.75 + 0.6 * kans()), g * (0.7 + 0.5 * kans())], top: 0.3 + 0.4 * kans(), harm: [1, 0.12], op: 0.006, af: 0.014, ruw: 0.07, sterk: 0.16 + 0.14 * kans() }); na += duur + 0.006 + 0.03 * kans(); }
      return uit;
    });
    const s = eigen.strofen[Math.floor(kans() * 14)], w = 0.99 + 0.02 * kans();
    return [s.map((t) => ({ ...t, f: t.f.map((f) => (f.length ? [f[0], f[1] * w] : f * w)) })), s.at(-1).na + 2.4 + 6.3 * kans() ** 1.9];
  },
  // een kauw roept een paar keer kort en rauw, en dan is het lang stil
  kauw({ kans, eigen }) {
    eigen.nog ??= 0; if (eigen.nog-- <= 0) { eigen.nog = 1 + Math.floor(kans() * 3); eigen.f = 0.88 + 0.24 * kans(); eigen.duur = 0.15 + 0.09 * kans(); }
    const f = eigen.f * (0.97 + 0.06 * kans());
    return [[{ duur: eigen.duur * (0.92 + 0.16 * kans()), f: [700 * f, 880 * f, 540 * f], top: 0.22, harm: [0.4, 1, 0.6, 0.45, 0.32, 0.22, 0.15, 0.1, 0.07, 0.05], op: 0.008, af: 0.06, ruw: 0.2, hees: 0.5, rol: [68, 0.5], sterk: 0.75 + 0.35 * kans() }], eigen.nog ? 0.5 + 1.5 * kans() : 8 + 30 * kans()];
  },
  // een stadsduif koert: laag en rollend, een paar keer achter elkaar
  duif({ kans, eigen }) {
    eigen.nog ??= 0; if (eigen.nog-- <= 0) { eigen.nog = 2 + Math.floor(kans() * 3); eigen.f = 0.92 + 0.16 * kans(); }
    const f = eigen.f * (0.98 + 0.04 * kans()), harm = [1, 0.1], duur = 1.3 + 0.3 * kans();
    return [[{ duur: duur * 0.2, f: [230 * f, 280 * f, 270 * f], harm, op: 0.04, af: 0.05, rol: [22, 0.7], sterk: 0.6 }, { na: duur * 0.24, duur: duur * 0.4, f: [280 * f, 400 * f, 340 * f], top: 0.35, harm, op: 0.05, af: 0.08, rol: [24, 0.7], sterk: 1 }, { na: duur * 0.68, duur: duur * 0.32, f: [310 * f, 320 * f, 250 * f], harm, op: 0.04, af: 0.1, rol: [22, 0.5], sterk: 0.7 }], eigen.nog ? duur + 0.25 + 0.3 * kans() : 9 + 26 * kans()];
  },
};
const ROEP = { mus: 2.32, merel: 1.6, kauw: 1.4, duif: 3.51 };          // brengt elke roep op hetzelfde niveau; zie KLANKEN
/** Deeltonen van een kerkklok, als veelvoud van de slagtoon: [toon, sterkte, nagalm in s]. De eerste vijf heten bromtoon, slagtoon, kleine terts, kwint en octaaf. */
const DEELTONEN = [[0.5, 0.4, 26], [1, 0.5, 16], [1.189, 0.65, 13], [1.4985, 0.25, 8], [2, 1, 10], [2.52, 0.9, 5.5], [2.66, 0.8, 5], [3.0, 1.4, 6], [4.1, 1.5, 4.5], [5.35, 1.4, 3.5], [6.7, 1.1, 2.9], [8.2, 0.42, 2.4], [9.8, 0.3, 2], [11.4, 0.22, 1.7], [13.1, 0.16, 1.4]];

/** Hoe een vloer klinkt onder een schoen met een leren zool en een hak. tikken: [Hz, sterkte, nagalm in s] van wat er meetrilt, waar raakt() er telkens een bosje van
 *  maakt, want een enkele toon klinkt als een trommel; ruis: [van Hz, tot Hz, sterkte, s] van het
 *  tikken zelf; gruis: hetzelfde voor zand en steentjes onder de zool; korrels: [aantal, van Hz, tot Hz, sterkte] losse steentjes; zacht: hoe veel doffer de teen is.
 *  sterk brengt elke stap op hetzelfde niveau; zie KLANKEN. Tegel, steen en hout volgen per octaaf een meting, zie [meting.voet] in geluid.toml; straat is steen
 *  met meer zand. De andere vloeren zijn geschat. */
const VLOEREN = {
  tegel: { sterk: 32.8, tikken: [[260, 0.065, 0.026], [500, 0.434, 0.02], [1000, 0.75, 0.014], [2000, 0.484, 0.0085], [4000, 0.046, 0.005]], ruis: [1800, 9000, 0.0134, 0.0035], gruis: [3000, 9000, 0.0161, 0.048] },
  steen: { sterk: 29.8, tikken: [[125, 0.093, 0.025], [250, 0.119, 0.021], [500, 0.66, 0.017], [1000, 0.658, 0.011], [2000, 0.75, 0.007], [4000, 0.228, 0.0045]], ruis: [1400, 7500, 0.0241, 0.004], gruis: [2500, 8500, 0.0707, 0.064] },
  straat: { sterk: 29.8, tikken: [[125, 0.093, 0.025], [250, 0.119, 0.021], [500, 0.66, 0.017], [1000, 0.658, 0.011], [2000, 0.75, 0.007], [4000, 0.228, 0.0045]], ruis: [1000, 6500, 0.0241, 0.005], gruis: [2200, 8000, 0.0948, 0.07] },
  hout: { sterk: 20.7, tikken: [[260, 0.277, 0.05], [500, 0.542, 0.038], [1000, 0.676, 0.025], [2000, 0.75, 0.014], [4000, 0.519, 0.008]], ruis: [900, 5000, 0.0356, 0.004], gruis: [2000, 7000, 0.059, 0.05] },
  metaal: { sterk: 17.1, tikken: [[210, 0.4, 0.06], [460, 0.4, 0.07], [900, 0.45, 0.09], [1700, 0.4, 0.09], [2900, 0.4, 0.07], [4300, 0.4, 0.05]], ruis: [1800, 9000, 0.04, 0.003], gruis: [3000, 9000, 0.042, 0.05] },
  grind: { sterk: 20, tikken: [[105, 0.5, 0.035], [240, 0.25, 0.02]], ruis: [900, 5000, 0.08, 0.02], gruis: [1200, 7000, 0.12, 0.09], korrels: [75, 1100, 5600, 0.34], zacht: 1 },
  gras: { sterk: 63.9, tikken: [[78, 0.4, 0.045], [150, 0.3, 0.025]], ruis: [300, 1400, 0.1, 0.02], gruis: [1500, 6500, 0.09, 0.1], zacht: 1 },
};

/** Alles wat kort klinkt en dan wegsterft: getik, gebonk, steentjes en ruis. Voor voetstappen en de stationsklok. */
class Tikker {
  constructor(fs, kans) { this.fs = fs; this.kans = kans; this.tonen = []; this.ruisjes = []; }
  toon(na, hz, sterk, nagalm) { this.tonen.push({ na: Math.round(na * this.fs), c: 2 * Math.cos((6.2832 * hz) / this.fs) * 10 ** (-3 / (nagalm * this.fs)), r: 10 ** (-6 / (nagalm * this.fs)), a: 0, b: Math.sin((6.2832 * hz) / this.fs) * sterk, nog: Math.round(nagalm * 1.3 * this.fs) }); }
  ruis(na, van, tot, sterk, duur, op = 0) { this.ruisjes.push({ na: Math.round(na * this.fs), kv: pool(van, this.fs), kt: pool(tot, this.fs), v: 0, t: 0, h: sterk, rem: Math.exp(-1 / (duur * this.fs)), op: Math.round(op * this.fs), i: 0, nog: Math.round((op + duur * 7) * this.fs) }); }
  /** Vult x aan. Geeft false als er niets meer klinkt. */
  vul(x, n) {
    for (const t of this.tonen) {
      let i = Math.min(n, t.na); t.na -= i;
      for (const eind = Math.min(n, i + t.nog), begin = i; i < eind || ((t.nog -= i - begin), false); i++) { const y = t.b; x[i] += y; t.b = t.c * y - t.r * t.a; t.a = y; }
    }
    for (const r of this.ruisjes) {
      let i = Math.min(n, r.na); r.na -= i;
      for (; i < n && r.nog > 0; i++, r.nog--) {
        const w = this.kans() * 2 - 1; r.t += r.kt * (w - r.t); r.v += r.kv * (r.t - r.v);
        const h = r.i < r.op ? r.i++ / r.op : (r.h2 = (r.h2 ?? 1) * r.rem);
        x[i] += (r.t - r.v) * h * r.h;
      }
    }
    if (this.tonen.length) this.tonen = this.tonen.filter((t) => t.nog > 0);
    if (this.ruisjes.length) this.ruisjes = this.ruisjes.filter((r) => r.nog > 0);
    return this.tonen.length + this.ruisjes.length > 0;
  }
}

/** Regen op een heel vlak. Veel druppels samen ruisen, maar je hoort er korrels in: elke dikke druppel is een kort ruisje, met elke toonhoogte even los van de andere.
 *  knip: de grenzen van de toonhoogtes (Hz); deel: hoe sterk elke is; na: zo lang klinkt een druppel erin na (s); vaak: dikke druppels per s bij 4 mm per uur;
 *  korrel: hoeveel je er van hoort tegenover het gelijkmatige ruisen; dof: hierboven (Hz) wordt alles zachter. */
const REGENKLANK = {
  grond: { knip: [450, 1000, 2100, 4300, 8600], deel: [1.9, 4, 3.1, 2.1, 1.05], na: [0.02, 0.012, 0.007, 0.005, 0.003], vaak: 90, korrel: 0.6 },
  dak: { knip: [260, 620, 1500, 3000, 6000], deel: [0.9, 1.9, 3.5, 4.2, 0.2], na: [0.03, 0.025, 0.018, 0.012, 0.006], vaak: 60, korrel: 1.2, dof: 2400 },          // de tonen volgen de meting aan golfplaat in het stuk dat geluid.toml noemt (figuur 7)
};
function neerslag(K, { knip, deel, na, vaak, korrel, dof }) {
  const { fs, kans, bui } = K, D = dof ? pool(dof, fs) : 1, F = knip.map((f) => pool(f, fs)), W = na.map((s) => Math.exp(-1 / (s * fs))), l = new Float64Array(5), e = new Float64Array(5), g = na.map((s) => korrel / Math.sqrt((3 * vaak * s))); let h = 0, t = kans() * 500, d = 0, d2 = 0;
  return { weer: (v, mm) => REGENT(mm), vul(x, n) {
    t += n / fs; const doel = Math.sqrt(REGENT(bui.mm)) * (0.85 + 0.3 * K.wind.ruis(t / 9 + 50)), dh = (doel - h) / n, raak = vaak / fs; if (h + doel < 1e-4) return false;
    for (let i = 0; i < n; i++) {
      d += D * (kans() * 2 - 1 - d); let q = (d2 += D * (d - d2)), y = 0; h += dh;
      for (let k = 4; k >= 0; k--) { if (kans() < raak) e[k] += g[k] * tik(kans); e[k] *= W[k]; l[k] += F[k] * (q - l[k]); const laag = l[k]; if (k < 4) y += deel[k + 1] * (q - laag) * (1 + e[k + 1]); q = laag; }
      x[i] = h * (y + deel[0] * q * (1 + e[0]));
    }
    return true;
  } };
}

/** De soorten geluid. Elk krijgt de motor en zijn instellingen, en geeft { vul(x, n, bron) } dat x (leeg, n monsters) vult en zegt of er iets te horen is; slag() geeft een
 *  teken om te klinken. De sterkte is zo gekozen dat 1 hoort bij het niveau dat geluid.toml noemt, op 1 m. los: klinkt maar af en toe, en hoort dus niet bij het bed.
 *  weer(v, mm): zoveel keer meer energie geeft het bij v m/s wind en mm regen per uur dan bij 3 m/s en 4 mm. */
export const KLANKEN = {
  /** Alles ver weg bij elkaar: de stad, en de wind om de gebouwen. De wind rommelt laag en huilt: langs een draad of een dakrand klinkt hij hol, met een toon die in een vlaag
   *  iets omhoog gaat. stad: hoe luid tegenover de wind bij 3 m/s. */
  verte(K, { stad = 1, wind = 0.5 }) {
    const { fs, kans } = K, a = pool(140, fs), b = pool(800, fs), c = pool(60, fs), w = pool(90, fs), zacht = pool(0.5, fs / BLOK), hz = [540, 740].map((f) => f * (0.92 + 0.16 * kans()));
    let l1 = 0, l2 = 0, l3 = 0, l4 = 0, l5 = 0, w1 = 0, w2 = 0, w3 = 0, p1 = 0, q1 = 0, p2 = 0, q2 = 0, s1 = stad, h = 0, u = stad, t = kans() * 500;
    const hard = (v) => (wind * v * v * (9 + 13 * v)) / 22, E = (v) => 1.38 * hard(v) ** 2;                    // hoeveel de wind erbij geeft, in dB(A) gerekend
    return { weer: (v) => (stad ** 2 + E(v / 3)) / (stad ** 2 + E(1)), vul(x, n, bron) {
      t += n / fs; const v = (K.wind.op(bron.p[0] * 0.2, bron.p[2] * 0.2) / 3) * 2 ** (K.wind.ruis(t * 2.3) - 0.5), zwel = 0.75 + 0.5 * K.wind.ruis(t / 6 + 90), hoog = (Math.max(v, 0.1) / 2.7) ** 0.2, [f1, f2] = hz.map((f) => 2 * Math.sin((Math.PI * f * hoog) / fs));
      s1 += (stad * zwel - s1) * zacht; const dh = (hard(v) / Math.sqrt(hoog) - h) / n, du = (s1 - u) / n;
      for (let i = 0; i < n; i++) {
        const q = kans() * 2 - 1, r = kans() * 2 - 1; h += dh; u += du;
        l1 += a * (q - l1); l5 += b * (q - l5); l2 += b * (l5 - l2); l3 += c * (l1 - l3); l4 += c * (l2 - l4);          // de stad: laag gerommel met wat helderder ruis erbij, zonder het allerlaagste
        w1 += w * (r - w1); w2 += w * (w1 - w2); w3 += c * (w2 - w3); p1 += f1 * q1; q1 += f1 * (r - p1 - 0.3 * q1); p2 += f2 * q2; q2 += f2 * (r - p2 - 0.4 * q2);          // gerommel, en twee holle tonen
        x[i] = u * ((l1 - l3) * 20.5 + (l2 - l4) * 6.6) + h * ((w2 - w3) * 14 + q1 * 2.7 + q2 * 1.35);
      }
      return true;
    } };
  },
  /** Bladeren in de wind. De klank volgt een meting aan een esp ([meting.blad] in geluid.toml): het sterkst rond 4 kHz, met het zachte ruisen van de takken eronder. Hoe ze fladderen is
   *  gekozen: zeventien keer per seconde, en laag, midden en hoog bijna helemaal elk op hun eigen manier, zodat je losse takken hoort. Bij twee keer zo veel wind 10 dB luider. */
  blad(K) {
    const { fs, kans } = K, top = 2 * Math.sin((Math.PI * 4430) / fs), [f0, f1, f2, f3] = [90, 623, 1700, 3800].map((f) => pool(f, fs)), DEEL = [2.2, 1.92, 1.14, 0.91], g = new Float64Array(4), dg = new Float64Array(4);
    let t = kans() * 1000, y = 0, s = 0, l0 = 0, l1 = 0, l2 = 0, l3 = 0;
    return { weer: (v) => (v / 3) ** 3.4, vul(x, n, bron) {
      const v = K.wind.op(bron.p[0], bron.p[2]) / 4, doel = v ** 1.7, los = (q) => K.wind.ruis(q) - 0.5; t += (17 * n) / fs;
      for (let k = 0; k < 4; k++) dg[k] = (doel * DEEL[k] * 10 ** (((k ? 24 : 5) * (0.1 * los(t) + 0.9 * los(t + 211 * (k + 1))) + 10 * los(t / 6)) / 20) - g[k]) / n;
      for (let i = 0; i < n; i++) {
        y += top * s; s += top * (kans() * 2 - 1 - y - 0.617 * s); l1 += f1 * (y - l1); l0 += f0 * (l1 - l0); let r = y - l1; l2 += f2 * (r - l2); r -= l2; l3 += f3 * (r - l3);          // boven 6 kHz valt het snel weg
        for (let k = 0; k < 4; k++) g[k] += dg[k];
        x[i] = (l1 + 1.1 * l0) * g[0] + l2 * g[1] + l3 * g[2] + (r - l3) * g[3];
      }
      return doel > 1e-3;
    } };
  },
  /** Regen op de grond, alles bij elkaar tot ver weg. */
  regen(K) { return neerslag(K, REGENKLANK.grond); },
  /** Regen op een dun dak, van onderen: getrommel. */
  regendak(K) { return neerslag(K, REGENKLANK.dak); },
  vogel(K, { soort, rust = 1 }) {
    const { fs, kans } = K, tonen = [], eigen = {}, V = { kans, eigen };
    let wacht = kans() * 12 * rust;
    return { los: true, vul(x, n) {
      wacht -= n / fs / (1 + 2 * K.bui.mm);                       // in de regen houden vogels zich stil
      if (wacht <= 0) {
        const [nieuw, daarna] = VOGELS[soort](V);
        for (const b of nieuw) { let t = tonen.find((y) => y.nog <= 0); if (!t) { if (tonen.length > 23) break; tonen.push(t = new Toon(fs, kans)); } t.begin({ ...b, sterk: b.sterk * ROEP[soort] }); }
        wacht += daarna > 1.9 ? daarna * rust : daarna;
      }
      let klinkt = false;
      for (const t of tonen) if (t.nog > 0) { t.vul(x, n); klinkt = true; }
      return klinkt;
    }, slag() { wacht = 0; } };
  },
  /** Een kerkklok die het uur slaat. */
  luiklok(K, { toon = 262, echo = 8 }) {
    // een klok is nooit helemaal rond: elke deeltoon bestaat uit twee die net niet gelijk zijn. Daardoor zweeft hij
    const { fs, kans } = K, D = DEELTONEN.flatMap(([m, a, nagalm]) => [0, (0.4 + 1.3 * kans()) / toon].map((los, k) => { const hz = m * toon + los * toon; return { c: 2 * Math.cos((6.2832 * hz) / fs) * 10 ** (-3 / (nagalm * fs)), r: 10 ** (-6 / (nagalm * fs)), s: Math.sin((6.2832 * hz) / fs) * a * (k ? 0.45 : 0.8), a: 0, b: 0 }; })), T = new Tikker(fs, kans);
    let slagen = 0, wacht = 0, nog = 0, na = [];
    return { los: true, slag(keer = 1) { slagen = keer; wacht = 0; }, vul(x, n) {
      // het geluid komt ook langs de huizen onderweg: elke slag heeft een sliert echo's
      if (slagen > 0 && (wacht -= n / fs) <= 0) { slagen--; wacht = 2.6; nog = 24 * fs; const h = 0.92 + 0.16 * kans(); na.push([0, h]); for (let k = 0; k < echo; k++) na.push([0.03 + 0.5 * kans() ** 2, h * 0.32 * (kans() - 0.5) * 2]); T.ruis(0, 700, 5000, 0.74, 0.012); T.toon(0, 380, 0.58, 0.06); }
      for (const q of na) if ((q[0] -= n / fs) <= 0) for (const d of D) d.b += d.s * q[1] * (q[1] > 0.8 ? 1 : 0.4 + 1.2 * kans());
      if (na.length) na = na.filter((q) => q[0] > 0);
      if (nog <= 0) return false;
      nog -= n;
      for (const d of D) { let { a, b } = d; for (let i = 0; i < n; i++) { const y = b; x[i] += y * 0.52; b = d.c * y - d.r * a; a = y; } d.a = a; d.b = b; }
      T.vul(x, n);
      return true;
    } };
  },
  /** De stationsklok: een elektromagneet trekt aan, de wijzer valt in zijn volgende stand. */
  tik(K) {
    const T = new Tikker(K.fs, K.kans);
    return { los: true, slag() {
      const { kans } = K, w = () => 0.96 + 0.08 * kans();
      for (const [na, h] of [[0, 13.8], [0.11 + 0.02 * kans(), 7]]) { for (const [hz, a, s] of [[420, 0.3, 0.03], [830, 0.6, 0.022], [1300, 0.5, 0.016], [2100, 0.35, 0.011], [3300, 0.2, 0.007]]) T.toon(na, hz * w(), a * h, s); T.ruis(na, 1200, 7000, 1.6 * h, 0.0025); }
    }, vul: (x, n) => T.vul(x, n) };
  },
  /** Je eigen voetstappen. */
  voet(K) {
    const { fs, kans } = K, T = new Tikker(fs, kans); let nat = 0, plas = false;
    /** Een voet die neerkomt. sterk: hoe hard; dof: 0 is een harde hak, 1 een zachte teen. */
    const raakt = (V, na, sterk, dof) => {
      const z = V.zacht ? 0 : dof;
      if (nat) { T.ruis(na + 0.001, 1300, 7500, 0.17 * nat * sterk * (0.7 + 0.6 * kans()), 0.016 * (0.7 + 0.6 * kans()), 0.003); T.ruis(na + 0.2 + 0.06 * kans(), 1800, 7000, 0.06 * nat * sterk * kans(), 0.03, 0.012); }          // een natte zool smakt, en laat plakkend los
      if (plas) {                                                  // in een plas: opspattend water neemt belletjes lucht mee, en die geven elk een toontje. De klap van de hak wordt gesmoord
        const s = sterk * (0.6 + 0.8 * kans()); sterk *= 0.6; T.ruis(na, 400, 3000, 0.13 * s, 0.07, 0.025);
        for (let k = 26; k--; ) { const hz = 420 * 9 ** kans(); T.toon(na + 0.004 + 0.2 * kans() ** 1.6, hz, 0.15 * s * kans() ** 2, 0.01 + 16 / hz); }
      }
      for (const [hz, a, s] of V.tikken) for (let k = 0; k < 8; k++) { const f = hz * 2 ** (1.1 * (kans() - 0.5)); T.toon(na + 0.01 * kans() ** 2, f, ((kans() < 0.5 ? -0.354 : 0.354) * a * sterk * (0.4 + 1.2 * kans())) / (1 + ((z * f) / 700) ** 1.5) / (1 + (f / 1500) ** 2), s * (0.45 + 0.6 * kans())); }
      const [v, t, a, s] = V.ruis; T.ruis(na, v, t * (1 - 0.5 * z), a * sterk * (1 - 0.55 * z), s * (1 + z));
      const [gv, gt, ga, gs] = V.gruis; T.ruis(na + 0.004, gv, gt, ga * sterk * (1 - 0.6 * nat) * (0.6 + 0.8 * kans()), gs * (0.7 + 0.6 * kans()), V.zacht ? gs * 0.7 : 0.02);
      if (V.korrels) { const [m, hv, ht, h] = V.korrels; for (let k = Math.round(m * Math.min(1.6, 0.4 + (0.6 * sterk) / V.sterk)); k--; ) T.toon(na + 0.15 * kans() ** 1.4, hv * (ht / hv) ** kans(), h * sterk * kans() ** 2.5, 0.0025 + 0.006 * kans()); }
    };
    return {
      /** wat: 'stap', 'af' (je springt op) of 'land'. hard: 0,3 sluipen, 1 lopen, 1,7 rennen. db: hoeveel luider deze vloer is dan geluid.toml bij voet zegt.
       *  n en p: hoe nat de vloer is en hoe vol de plassen staan, van 0 tot 1. */
      stap({ vloer, hard = 1, wat = 'stap', db = 0, nat: n = 0, plas: p = 0 }) {
        nat = n; plas = p > 0 && kans() < 0.7 * p; const V = VLOEREN[vloer] || VLOEREN.steen, s = V.sterk * 10 ** (db / 20) * hard * (0.85 + 0.3 * kans());
        if (wat === 'land') { raakt(V, 0, s * 1.5, 0.35); raakt(V, 0.018 + 0.02 * kans(), s * 1.25, 0.3); raakt(V, 0.09 + 0.03 * kans(), s * 0.4, 0.8); } else if (wat === 'af') { raakt(V, 0, s * 0.7, 0.75); } else if (hard > 1.3) {
          // rennen: je landt vlakker, hiel en teen komen bijna samen neer, en dan zet je je zacht af
          const r = s * (V.zacht ? 0.9 : 1.27); raakt(V, 0, r, 0.4); raakt(V, 0.045 * (0.85 + 0.3 * kans()), r * (0.6 + 0.25 * kans()), 0.5); raakt(V, 0.16 + 0.03 * kans(), r * 0.25, 0.8);
        } else { raakt(V, 0, s, hard < 0.6 ? 0.6 : 0.05); raakt(V, 0.12 * (0.85 + 0.3 * kans()), s * (0.5 + 0.25 * kans()), 0.5); }          // hiel en dan teen
      },
      vul: (x, n) => T.vul(x, n),
    };
  },
  /** Je kleren. Ze ritselen de hele stap door, en het hardst halverwege, als je armen en benen langs elkaar gaan. Zonder dat is het tussen je stappen volkomen
   *  stil, en dan klinkt lopen in een lege gang als een trommel. duur: van de ene stap tot de volgende (s). */
  kleren({ fs, kans }) {
    const T = new Tikker(fs, kans);
    return { stap: ({ hard = 1, duur = 0.5 }) => T.ruis(0, 700, 4500, 6.9 * hard * (0.7 + 0.6 * kans()), 0.35 * duur, 0.5 * duur), vul: (x, n) => T.vul(x, n) };
  },
  /** Een klap in je handen: zo hoor je meteen hoe een plek nagalmt. */
  klap(K) {
    const T = new Tikker(K.fs, K.kans);
    return { slag(h = 1) { const w = 0.9 + 0.2 * K.kans(); T.ruis(0, 900 * w, 4200 * w, 24 * h, 0.004); T.ruis(0.0015, 500 * w, 2300 * w, 19.5 * h, 0.0075); T.toon(0, 1050 * w, 5.1 * h, 0.022); T.toon(0.001, 1750 * w, 3.3 * h, 0.015); }, vul: (x, n) => T.vul(x, n) };
  },
  /** Voor de toetsen: een knal (slag), of zolang hij aan staat ruis of een toon. herhaal: na zoveel monsters begint de ruis opnieuw. */
  proef(K, { ruis = 0, toon = 0, herhaal = 0 }) {
    let knal = 0, fase = 0, j = 0; const vast = Float32Array.from({ length: herhaal }, () => (K.kans() * 2 - 1) * ruis);
    return { slag(h = 1) { knal = h; }, vul(x, n) { x[0] = knal; const k = knal; knal = 0; if (herhaal) for (let i = 0; i < n; i++, j = (j + 1) % herhaal) x[i] += vast[j]; else if (ruis) for (let i = 0; i < n; i++) x[i] += (K.kans() * 2 - 1) * ruis; if (toon) for (let i = 0; i < n; i++) { fase += toon / K.fs; x[i] += Math.sin(6.283185307 * fase); } return k !== 0 || ruis > 0 || toon > 0; } };
  },
};

// ---------------------------------------------------------------- een bron om je hoofd
const RING = 16384, RM = RING - 1;         // monsters: zo lang blijft een geluid bewaard, 340 ms
const BEGIN = 2048, KRAP = 64;             // monsters: zo ver ligt een geluid in het begin klaar. Loop je er 14 m naartoe, dan is dat op en begint het opnieuw
const OVER = 0.16;                         // s: overvloeien van de ene weg naar de andere
const DRAAI = 4;                           // rad per s: zo snel mag geluid uit de verte van een andere kant gaan komen, bijvoorbeeld als je door een deur loopt
const ERBIJ = 0.6;                         // s: zo lang doet een geluid dat er onderweg bij komt, of weggaat, over opkomen en wegsterven
const HAP = 0.6;                           // de hap van de oorschelp: 9 dB (het kwadraat hiervan)
const X = new Float32Array(BLOK), DROOG = new Float32Array(BLOK), A = { x: 0, y: 0, z: 0, l: 0 };
/** Schuift een sterkte g (amplitude) naar doel, zonder sprong. */
function glijd(g, doel, a, hoogstens) {
  if (doel < 1e-6) { if (g < 1e-5) return 0; doel = 1e-6; }
  if (g < doel * 0.03) g = doel * 0.03;                 // zo zacht valt het begin niet op
  return g * Math.exp(klem(Math.log(doel / g) * a, -hoogstens, hoogstens));
}

/** Een weg naar je oren: van de bron zelf, of van een hoek waar het geluid omheen buigt. */
class Weg {
  constructor(w) { this.w = w; this.punt = [...(w.ver || w.punt)]; this.rest = w.rest; this.nul = null; this.d = [0, 0]; this.x1 = [0, 0]; this.y1 = [0, 0]; }
}

class Bron {
  constructor(K, { nr, klank, p = [0, 0, 0], db = 60, eigen = false, breed = 0, zaad = 1, ...rest }) {
    this.nr = nr; this.p = [...p]; this.naar = [...p]; this.sterk = pascal(db); this.eigen = eigen; this.breed = breed;
    this.geluid = KLANKEN[klank]({ fs: K.fs, wind: K.wind, bui: K.bui, kans: toeval(zaad * 7919 + nr * 104729) }, rest);
    this.ring = new Float32Array(RING); this.t = 0; this.stil = 1e9; this.vers = true;      // stil: zoveel monsters geleden klonk er voor het laatst iets
    this.lo = this.mi = this.sy = this.dof = this.sch = 0; this.g = new Float32Array(3); this.r = new Float32Array(3);        // g, r: sterkte rechtstreeks en naar de galm, per toonhoogte
    this.hap = new Float64Array(4); this.sterkte = this.galm = null; this.hier = 0; this.meng = this.mengNaar = 1;       // hier: hoe luid hij bij je oor is; meng: zie BED
    this.weg = eigen ? new Weg({ punt: p, rest: 0, soort: 2 }) : null; this.vorig = this.straks = null; this.over = 1;
    this.op = K.sprong || eigen ? 1 : 0; this.opNaar = 1;                                    // 0 is stil, 1 klinkt. Bij 0 op weg naar 0 mag hij weg
  }
  /** Een nieuwe weg naar je oor, van ruimte.js: { soort, punt, rest, ver, sterkte, galm }. */
  zetWeg(w, meteen) {
    if (meteen) { this.vorig = this.straks = null; this.over = 1; this.vers = true; this.ring.fill(0); }
    this.sterkte = w.sterkte; this.galm = w.galm;
    const o = this.weg?.w;
    if (!o || meteen) { this.weg = new Weg(w); return; }
    if (w.soort === 0) return;                             // alleen nog galm: het rechtstreekse geluid sterft weg waar het was
    const anders = !!o.ver !== !!w.ver || (o.soort === 3) !== (w.soort === 3) || (w.soort === 3 && Math.hypot(...w.punt.map((x, k) => x - o.punt[k])) > 0.75) || Math.abs(o.rest - w.rest) > 2;
    if (!anders) this.weg.w = w; else if (this.over < 1) this.straks = w; else this.wissel(w);
  }
  /** Net om de hoek komt een geluid opeens ergens anders vandaan: de oude weg sterft uit terwijl de nieuwe opkomt. */
  wissel(w) { this.vorig = this.weg; this.weg = new Weg(w); this.over = 0; }
}

/** De ruimte om je heen: een stuk vroege weerkaatsingen op vaste tijden, en daarna een netwerk van lijnen dat steeds zachter rondgaat. Twee groepen van
 *  zestien lijnen, zodat het eerst snel en daarna langzaam kan wegsterven, zoals onder de kap. Met acht korte lijnen bleef er een toon hangen, als van een
 *  pauk; zie galm in toets_klank.mjs. */
const VAKKEN = [0.0015, 0.01, 0.02, 0.035, 0.05, 0.08, 0.12], AANTAL = [4, 6, 9, 9, 13, 13];       // s: grenzen van het vroege deel, en het aantal weerkaatsingen per stuk en per oor
const PER = 16, LIJNEN = [0.2, 0.7].flatMap((x) => Array.from({ length: PER }, (_, i) => 36 * (84 / 36) ** ((i + x) / PER))), MAAT = 4096, SMEER = [1.13, 2.41, 4.07, 6.31];             // ms
class Galm {
  constructor(fs, kans) {
    this.fs = fs; const N = (this.N = 2 ** Math.ceil(Math.log2(0.16 * fs))); this.M = N - 1; this.w = 0;
    this.vroeg = AANTAL.map(() => new Float32Array(N)); this.laat = [0, 1].map(() => new Float32Array(N));
    this.kL = pool(KNIP[0], fs); this.kM = pool(KNIP[1], fs); this.s = new Float64Array(4);
    this.smeer = SMEER.map((ms) => ({ b: new Float32Array(Math.round((ms / 1000) * fs)), i: 0 })); const midden = SMEER.reduce((a, b) => a + b, 0) / 1000;
    const maak = (n, k) => Array.from({ length: n }, (_, i) => ({ d: Math.round((VAKKEN[k] + ((i + 0.15 + 0.7 * kans()) / n) * (VAKKEN[k + 1] - VAKKEN[k]) - (k > 1 ? midden : 0)) * fs), t: kans() < 0.5 ? -1 : 1 }));
    // lage tonen van een paar weerkaatsingen versterken elkaar, of doven elkaar uit. Kies uit een aantal worpen die waarbij elke toon even sterk blijft
    const scheef = (T) => { let e = 0; for (const [van, tot] of [[88, 177], [177, 354], [354, 707], [707, 1414]]) { let s = 0; for (let q = 0; q < 7; q++) { const w = (6.2832 * van * (tot / van) ** ((q + 0.5) / 7)) / fs; let a = 0, b = 0; for (const { d, t } of T) { a += t * Math.cos(w * d); b += t * Math.sin(w * d); } s += (a * a + b * b) / T.length / 7; } e += Math.log(s) ** 2; } return e; };
    this.tikken = AANTAL.map((n, k) => [0, 1].map(() => { let best = null, m = Infinity; for (let keer = 0; keer < 60; keer++) { const T = maak(n, k), e = scheef(T); if (e < m) { m = e; best = T; } } return best; }));
    const priem = (n) => { for (;; n++) { let k = 2; while (k * k <= n && n % k) k++; if (k * k > n) return n; } };
    this.lijn = LIJNEN.map((ms, j) => ({ m: priem(Math.round((ms / 1000) * fs)), b: new Float32Array(MAAT * Math.ceil(fs / 48000)), lo: 0, mi: 0, g: new Float32Array(3).fill(0.5), uit: new Float32Array(BLOK), na: Math.max(1, Math.round((0.12 - midden - (ms / 1000) * (1 - (((j * 5) % PER) + kans()) / PER)) * fs)), teken: kans() < 0.5 ? -1 : 1, golf: j % 2 ? 0.31 + 0.23 * kans() : 0, fase: kans() }));
    this.lw = 0; const groep = (h) => this.lijn.slice(h * PER, h * PER + PER); this.som = [0, 1].map((h) => groep(h).reduce((a, l) => a + l.m, 0)); this.midden = midden * fs;          // midden: zo veel later komt het zwaartepunt van een wolkje
    this.na = [0, 1].map((h) => this.midden + groep(h).reduce((a, l) => a + l.na / PER, 0));                                 // zo laat gaat het geluid gemiddeld de lijnen in
    this.kort = new Float32Array(18); this.in = new Float32Array(6); this.doel = null; this.balans = new Float32Array(2).fill(1); this.nieuw = true;
  }
  /** vorm: uit vormVan in ruimte.js. kort: energie per vroeg stuk en toonhoogte; D en T: per groep en toonhoogte de energie per seconde en de nagalmtijd (s). */
  zet(vorm, meteen) {
    const { fs } = this, H = [], weg = (s, t) => 10 ** ((-3 * s) / (fs * klem(t, 0.12, 14)));          // zo veel zachter is het na s monsters bij nagalmtijd t
    if (meteen) { this.nieuw = true; this.leeg(); }
    for (let h = 0; h < 2; h++) for (let b = 0; b < 3; b++) H.push(Math.sqrt((Math.max(0, vorm.D[h * 3 + b]) * this.som[h]) / (PER * PER * fs)) * weg(this.na[h], vorm.T[h * 3 + b]));
    this.doel = { kort: Float32Array.from(vorm.kort, (e, i) => Math.sqrt(Math.max(0, e) / AANTAL[Math.floor(i / 3)])), in: H, T: vorm.T };
    // de dempers in de lijnen: zo dat de octaven van elke toonhoogte samen in de gevraagde tijd wegsterven
    const reactie = OCTAVEN.map((f) => [this.kL, this.kM].map((k) => { const c = Math.cos((6.2832 * f) / fs), s = Math.sin((6.2832 * f) / fs), re = 1 - (1 - k) * c, im = (1 - k) * s, d = re * re + im * im; return [(k * re) / d, (-k * im) / d]; }));
    this.lijn.forEach((l, j) => {
      const h = j < PER ? 0 : 1, doel = [0, 1, 2].map((b) => weg(l.m, vorm.T[h * 3 + b])), g = [...doel];
      for (let keer = 0; keer < 10; keer++) for (let b = 0; b < 3; b++) {
        const [van, tot] = GROEP[b], macht = Math.max(1, (0.25 * vorm.T[h * 3 + b] * fs) / l.m); let e = 0;          // na zo veel rondjes, 15 dB zachter, moet het kloppen
        for (let o = van; o < tot; o++) { const [[ar, ai], [mr, mi]] = reactie[o], re = g[0] * ar + g[1] * (mr - ar) + g[2] * (1 - mr), im = g[0] * ai + g[1] * (mi - ai) - g[2] * mi; e += (re * re + im * im) ** macht / (tot - van); }
        g[b] = klem((g[b] * doel[b]) / e ** (0.5 / macht), 0, 1);
      }
      l.naar = g; l.eerder = weg(l.na + this.midden - this.na[h], vorm.T[h * 3 + 1]);
    });
  }
  /** Alles eruit, voor als je ergens anders bent neergezet. */
  leeg() { for (const a of [...this.vroeg, ...this.laat, ...this.smeer.map((s) => s.b), ...this.lijn.map((l) => l.b)]) a.fill(0); this.s.fill(0); for (const l of this.lijn) l.lo = l.mi = 0; }

  /** W: wat de ruimte in gaat. Telt de galm bij L en R op. */
  vul(W, L, R, n, stap) {
    if (!this.doel) return;
    const { M, w, vroeg, laat, s, kL, kM, doel, kort, balans } = this, a = this.nieuw ? 1 : stap.a, h = this.nieuw ? 1e9 : stap.h, zacht = this.nieuw ? 1 : 1 - Math.exp(-n / (this.fs * 0.12));
    this.nieuw = false;
    for (let i = 0; i < 18; i++) kort[i] = glijd(kort[i], doel.kort[i], a, h);
    const u = this.in; for (let i = 0; i < 6; i++) u[i] = glijd(u[i], doel.in[i], a, h);
    // smeren: elke tik wordt een wolkje, anders ratelt het
    const Y = X; Y.set(W.subarray(0, n));
    for (const f of this.smeer) { const { b } = f, m = b.length; let { i: q } = f; for (let i = 0; i < n; i++) { const v = b[q], y = v - 0.62 * Y[i]; b[q] = Y[i] + 0.62 * y; Y[i] = y; if (++q === m) q = 0; } f.i = q; }
    {
      const [v0, v1, v2, v3, v4, v5] = vroeg, [c0, c1] = laat, [a0, a1, a2, b0, b1, b2, d0, d1, d2, e0, e1, e2, f0, f1, f2, g0, g1, g2] = kort;          // per stuk meteen op sterkte, dan hoeft dat niet bij elke weerkaatsing
      let [l, m, p, q] = s;
      for (let i = 0; i < n; i++) {
        const k = (w + i) & M, x = W[i] + 1e-18, y = Y[i]; l += kL * (x - l); m += kM * (x - m); const n1 = m - l, n2 = x - m; v0[k] = a0 * l + a1 * n1 + a2 * n2; v1[k] = b0 * l + b1 * n1 + b2 * n2;
        p += kL * (y - p); q += kM * (y - q); const r = q - p, t = y - q; v2[k] = d0 * p + d1 * r + d2 * t; v3[k] = e0 * p + e1 * r + e2 * t; v4[k] = f0 * p + f1 * r + f2 * t; v5[k] = g0 * p + g1 * r + g2 * t;
        c0[k] = u[0] * p + u[1] * r + u[2] * t; c1[k] = u[3] * p + u[4] * r + u[5] * t;
      }
      s[0] = l; s[1] = m; s[2] = p; s[3] = q;
    }
    // het vroege deel, met de weerkaatsingen in tweetallen: dat rekent sneller
    for (let k = 0; k < 6; k++) for (let oor = 0; oor < 2; oor++) {
      const uit = oor ? R : L, r = vroeg[k], T = this.tikken[k][oor], g = balans[oor], nu = w + this.N; let j = 0;
      for (; j + 1 < T.length; j += 2) { const x = T[j].t * g, y = T[j + 1].t * g, a = nu - T[j].d, b = nu - T[j + 1].d; for (let i = 0; i < n; i++) uit[i] += x * r[(a + i) & M] + y * r[(b + i) & M]; }
      if (j < T.length) { const x = T[j].t * g, a = nu - T[j].d; for (let i = 0; i < n; i++) uit[i] += x * r[(a + i) & M]; }
    }
    // het late deel: lezen en dempen, mengen, en terugschrijven met wat er nieuw bij komt
    const B = this.lijn[0].b.length - 1, lw = this.lw;
    for (const l of this.lijn) {
      const { b, m, uit, g } = l; let { lo, mi } = l;
      for (let k = 0; k < 3; k++) g[k] += (l.naar[k] - g[k]) * zacht;
      const g2 = g[2], g1 = g[1] - g2, g0 = g[0] - g[1];           // laag, midden en hoog zijn verschillen van lo, mi en x: zo hoeft dat niet per monster
      if (l.golf) {                                       // de helft van de lijnen wordt heel langzaam langer en korter, anders gaat het fluiten
        l.fase += (l.golf * n) / this.fs; l.fase -= Math.floor(l.fase); const nu = 12 * Math.sin(6.2832 * l.fase); let d = m + (l.was ?? nu); const dd = (nu - (l.was ?? nu)) / n; l.was = nu;
        for (let i = 0; i < n; i++) { d += dd; const q = lw + i - d + b.length, j = Math.floor(q), f = q - j, x0 = b[(j - 1) & B], x1 = b[j & B], x2 = b[(j + 1) & B], x3 = b[(j + 2) & B], x = x1 + 0.5 * f * (x2 - x0 + f * (2 * x0 - 5 * x1 + 4 * x2 - x3 + f * (3 * (x1 - x2) + x3 - x0))); lo += kL * (x - lo); mi += kM * (x - mi); uit[i] = g0 * lo + g1 * mi + g2 * x; }
      } else for (let i = 0; i < n; i++) { const x = b[(lw + i - m + b.length) & B]; lo += kL * (x - lo); mi += kM * (x - mi); uit[i] = g0 * lo + g1 * mi + g2 * x; }
      l.lo = Math.abs(lo) < 1e-20 ? 0 : lo; l.mi = Math.abs(mi) < 1e-20 ? 0 : mi;
    }
    for (let k = 0; k < 2 * PER; k++) { const { uit } = this.lijn[k], l = k & 1 ? -balans[0] : balans[0], r = k & 2 ? -balans[1] : balans[1]; for (let i = 0; i < n; i++) { L[i] += l * uit[i]; R[i] += r * uit[i]; } }
    for (let h2 = 0; h2 < 2 * PER; h2 += PER) for (let d = 1; d < PER; d *= 2) for (let j = 0; j < PER; j++) if (!(j & d)) { const p = this.lijn[h2 + j].uit, q = this.lijn[h2 + j + d].uit; for (let i = 0; i < n; i++) { const x = p[i], y = q[i]; p[i] = x + y; q[i] = x - y; } }
    for (let j = 0; j < 2 * PER; j++) { const l = this.lijn[j], { b, uit } = l, c = laat[j < PER ? 0 : 1], t = l.teken * l.eerder, van = w - l.na + this.N; for (let i = 0; i < n; i++) b[(lw + i) & B] = uit[i] / 4 + t * c[(van + i) & M]; }
    this.lw = (lw + n) & B; this.w = (w + n) & M;
  }
}

// ---------------------------------------------------------------- de motor
export class Klank {
  constructor(fs, zaad = 1) {
    this.fs = fs; this.kans = toeval(zaad); this.wind = new Wind(this.kans); this.bui = new Bui(); this.spetters = new Spetters(fs, this.kans); this.bronnen = new Map();
    this.oor = [0, 0, 0]; this.naar = [0, 0, 0]; this.yaw = this.pitch = this.yawNaar = this.pitchNaar = 0; this.H = new Float64Array(9);
    this.galm = new Galm(fs, toeval(4711)); this.in = new Float32Array(RING); this.n = 0; this.W = new Float32Array(BLOK); this.som = this.kant = null; this.vlakken = [];
    this.spiegels = Array.from({ length: 6 }, () => ({ h: [0, 0], d: [0, 0] })); this.ruw = new Float32Array(RING); this.kL = pool(KNIP[0], fs); this.kM = pool(KNIP[1], fs); this.kZ = pool(420, fs);
    this.tl = new Float32Array(BLOK); this.tr = new Float32Array(BLOK); this.zij = 0; this.mid = 0;
    this.volume = this.volumeNaar = 1; this.volumeIn = 0.15; this.open = 0; this.openNaar = 0; this.sprong = true; this.straks = null;          // open: 0 is stil, 1 klinkt
    this.bed = 45; this.gehoor = 0; this.rem = 1; this.top = Infinity; this.gemengd = [3, 0];        // bed en gehoor: dB; top: zie speel; gemengd: bij deze wind en regen
  }

  /** Wat geluid.js stuurt. */
  bericht(m) {
    if (m.oor) { this.naar = m.oor; this.yawNaar = m.yaw; this.pitchNaar = m.pitch; }
    if (m.sprong) { this.sprong = true; this.openNaar = 0; }                       // ergens anders neergezet: even dicht, en weer open zodra de nieuwe ruimte er is
    if (m.leeg) this.bronnen.clear();
    if (m.bron) this.bronnen.set(m.bron.nr, new Bron(this, m.bron));
    if (m.weg !== undefined) { const b = this.bronnen.get(m.weg); if (b) b.opNaar = 0; }
    if (m.plek) for (const [nr, p] of m.plek) { const b = this.bronnen.get(nr); if (b) b.naar = p; }
    if (m.slag) { const b = this.bronnen.get(m.slag[0]); b?.geluid.slag?.(b.eigen ? (m.slag[1] ?? 1) * 10 ** (this.eigen(b) / 20) : m.slag[1]); }
    if (m.stap) { const { db = 0, hard = 1, wat } = m.stap, kracht = 20 * Math.log10(hard * (wat === 'land' ? 1.5 : 1)); for (const b of this.bronnen.values()) if (b.eigen) b.geluid.stap?.({ ...m.stap, db: db + this.eigen(b, db + kracht) }); }
    if (m.wind !== undefined) this.wind.zet(m.wind, m.klok);
    if (m.regen) { this.bui.naar = m.regen.mm; this.bui.sterk = m.regen.db.map(pascal); }
    if (m.volume !== undefined) { this.volumeNaar = m.volume; this.volumeIn = m.in || 0.15; this.volume = m.van ?? this.volume; }        // in: s, zo langzaam; van: begin daar
    if (m.ruimte && (!this.sprong || m.ruimte.sprong)) this.zetRuimte(m.ruimte);
  }
  zetRuimte(r) {
    const meteen = this.sprong;
    if (meteen && this.open > 0) { this.straks = r; return; }
    this.galm.zet(r.vorm, meteen); this.som = r.som; this.kant = r.kant; this.vlakken = r.vlakken.filter((v) => v.richting[1] > -0.9);       // de vloer zit al in het geluid van een stap
    if (meteen) {
      this.sprong = false; this.openNaar = 1; this.oor = [...this.naar]; this.yaw = this.yawNaar; this.pitch = this.pitchNaar; this.in.fill(0);
      for (const b of this.bronnen.values()) { b.p = [...b.naar]; b.vers = true; b.ring.fill(0); } this.ruw.fill(0);
    }
    for (const [nr, w] of r.wegen) this.bronnen.get(nr)?.zetWeg(w, meteen);
    if (r.druppels) this.spetters.zet(r.druppels);
    this.mengen(meteen);
  }
  /** Hoe luid is het bed hier, en wat steekt erboven uit? Alles gaat mee met de wind en de regen, maar niet met elke vlaag: die moet je juist horen. */
  mengen(meteen) {
    let bed = 100; const [v, mm] = (this.gemengd = [this.wind.kracht, this.bui.mm]);
    for (const b of this.bronnen.values()) if (b.sterkte && !b.eigen) { const { w } = b.weg, ver = w.ver ? 1 : 1 / Math.max(DICHTST, Math.hypot(...w.punt.map((x, k) => x - this.naar[k])) + w.rest) ** 2; b.hier = (b.sterk ** 2 / 4e-10) * (b.sterkte[1] * ver + b.galm[1]) * (b.geluid.weer?.(v, mm) ?? 1); if (!b.geluid.los) bed += b.hier; }
    this.bed = 10 * Math.log10(bed);
    for (const b of this.bronnen.values()) if (!b.eigen) { b.mengNaar = 10 ** (temper(10 * Math.log10(b.hier + 1e-9) - this.bed, BOVEN) / 20); if (meteen) b.meng = b.mengNaar; }
    if (meteen) this.gehoor = this.volumeVoor();
  }
  volumeVoor() { return klem((BED.nul - this.bed) * BED.deel, -BED.meest, BED.meest); }
  /** Hoeveel dB zachter een geluid dat je zelf maakt klinkt dan in het echt. */
  eigen(b, db = 0) { return temper(10 * Math.log10((b.sterk ** 2 / 4e-10) * (1 / 1.5 ** 2 + (this.som?.[1] || 0))) + db - this.bed, EIGEN); }

  /** Maakt n monsters (hoogstens 128) in L en R. */
  vul(L, R, n = L.length) {
    if (!this.volume && !this.volumeNaar) { L.fill(0); R.fill(0); return; }              // uit, of de film speelt nog
    const { fs, W, oor, naar, H, galm, kant } = this, dt = n / fs, volg = 1 - Math.exp(-dt / 0.03), stap = { a: 1 - Math.exp(-dt / TRAAG), h: (HARDST * dt * Math.LN10) / 20, volg: 1 - Math.exp(-dt / 0.08), draai: DRAAI * dt };
    if (this.straks && this.open <= 0) { const r = this.straks; this.straks = null; this.zetRuimte(r); }
    L.fill(0); R.fill(0); this.wind.stap(dt); this.bui.stap(dt);
    if (Math.abs(this.wind.kracht - this.gemengd[0]) > 0.03 * this.gemengd[0] + 0.03 || Math.abs(this.bui.mm - this.gemengd[1]) > 0.05 * this.gemengd[1] + 0.01) this.mengen(false);
    for (let k = 0; k < 3; k++) oor[k] += (naar[k] - oor[k]) * volg;
    let dy = this.yawNaar - this.yaw; dy -= 6.283185307 * Math.round(dy / 6.283185307); this.yaw += dy * volg; this.pitch += (this.pitchNaar - this.pitch) * volg;
    const cy = Math.cos(this.yaw), sy = Math.sin(this.yaw), cp = Math.cos(this.pitch), sp = Math.sin(this.pitch);
    H[0] = cy; H[1] = 0; H[2] = -sy; H[3] = -sy * cp; H[4] = sp; H[5] = -cy * cp; H[6] = sy * sp; H[7] = cp; H[8] = cy * sp;          // rechts, vooruit en boven, vanuit je hoofd
    for (let i = 0; i < n; i++) this.ruw[(this.n + i) & RM] = 0;
    for (const b of this.bronnen.values()) this.speel(b, L, R, n, stap);
    this.spetters.vul(this, L, R, n);
    this.kaats(L, R, n, stap);
    // de galm klinkt uit de richting waar hij vandaan komt een beetje sterker
    if (kant) { const r = 0.7 * (kant[0] * H[0] + kant[2] * H[2]), v = galm.balans; v[0] += (Math.sqrt(1 - r) - v[0]) * stap.volg; v[1] += (Math.sqrt(1 + r) - v[1]) * stap.volg; }
    for (let i = 0, q = this.n; i < n; i++, q = (q + 1) & RM) { W[i] = this.in[q]; this.in[q] = 0; }
    this.n = (this.n + n) & RM;
    const { tl, tr, kZ } = this; tl.fill(0); tr.fill(0); galm.vul(W, tl, tr, n, stap);
    // lage tonen van de galm komen in beide oren bijna gelijk aan, hoge los van elkaar
    let { zij, mid } = this;
    for (let i = 0; i < n; i++) { const m = (tl[i] + tr[i]) * 0.5, s = (tl[i] - tr[i]) * 0.5; zij += kZ * (s - zij); mid += kZ * (m - mid); L[i] += m + 0.4142 * mid + s - zij; R[i] += m + 0.4142 * mid - s + zij; }
    this.zij = Math.abs(zij) < 1e-20 ? 0 : zij; this.mid = Math.abs(mid) < 1e-20 ? 0 : mid;
    this.eind(L, R, n, dt);
  }

  /** Waar komt geluid langs weg k vandaan? In A: de richting, en hoe ver het ging. */
  waar(b, k, stap, vers) {
    if (b.eigen) { A.x = A.z = 0; A.y = -1; A.l = 1.5; return; }
    const { w, punt } = k, { oor } = this, a = vers ? 1 : stap.volg;
    if (w.ver) {                                           // met een boog om je heen, ook als het ineens van de andere kant komt
      const [x, y, z] = punt, [vx, vy, vz] = w.ver, mis = Math.hypot(vx - x, vy - y, vz - z), q = vers ? 1 : Math.min(a * 0.4, stap.draai / (mis + 1e-9)), om = !vers && mis > 1.9 ? stap.draai : 0;
      punt[0] = x + (vx - x) * q - z * om; punt[1] = y + (vy - y) * q; punt[2] = z + (vz - z) * q + x * om;
      const l = Math.hypot(...punt) || 1; A.x = punt[0] /= l; A.y = punt[1] /= l; A.z = punt[2] /= l; A.l = 0; return;
    }
    if (w.soort === 3) for (let i = 0; i < 3; i++) punt[i] += (w.punt[i] - punt[i]) * a; else { punt[0] = b.p[0]; punt[1] = b.p[1]; punt[2] = b.p[2]; }
    k.rest += (w.rest - k.rest) * a;
    const x = punt[0] - oor[0], y = punt[1] - oor[1], z = punt[2] - oor[2], l = Math.hypot(x, y, z) || 1e-3;
    A.x = x / l; A.y = y / l; A.z = z / l; A.l = l + k.rest;
  }

  speel(b, L, R, n, stap) {
    const { fs, H } = this;
    X.fill(0);
    if (b.geluid.vul(X, n, b)) b.stil = 0; else b.stil += n;
    for (let k = 0; k < 3; k++) b.p[k] += (b.naar[k] - b.p[k]) * stap.volg;
    // de harde randjes van je eigen stappen gaan eraf. Anders duwt elke stap even alles weg wat er verder klinkt
    if (b.eigen && b.stil === 0) { const top = this.top / b.sterk; for (let i = 0; i < n; i++) { const a = Math.abs(X[i]); if (a > top) X[i] *= (top / a) * (2 - top / a); } }
    if (!b.weg || b.stil > RING || (!b.op && !b.opNaar)) { b.vers = true; if (!b.opNaar) this.bronnen.delete(b.nr); return; }
    if (b.op !== b.opNaar) { const a = b.op, h = ((b.op = klem(a + (b.opNaar > a ? 1 : -1) * (n / fs / ERBIJ), 0, 1)) - a) / n; for (let i = 0; i < n; i++) X[i] *= a + h * i; }
    const { ring, eigen, sterk, g, r } = b, vers = b.vers; b.vers = false;
    // na een stilte begint hij meteen op de goede afstand, ook als je intussen verder liep. Anders klinkt hij eerst te hoog of te laag
    if (vers) { if (b.straks) b.weg = new Weg(b.straks); b.straks = b.vorig = null; b.over = 1; b.weg.nul = null; } else if (b.over >= 1 && b.straks) { const w = b.straks; b.straks = null; b.wissel(w); }
    this.waar(b, b.weg, stap, vers);
    const ax = A.x, ay = A.y, az = A.z, al = A.l, verte = b.weg.w.ver ? 1 : 1 / Math.max(DICHTST, al), E = eigen ? this.som : b.galm;

    // in drie toonhoogtes, elk met zijn eigen sterkte: rechtstreeks (DROOG) en naar de galm (in). De galm ligt net zo ver klaar als het geluid zelf
    let [g0, g1, g2] = g, [r0, r1, r2] = r, s = sterk * b.meng; b.meng = vers ? b.mengNaar : glijd(b.meng, b.mengNaar, stap.a * 0.25, stap.h * 0.25); if (vers) s = sterk * b.meng; const ds = (sterk * b.meng - s) / n;
    for (let k = 0; k < 3; k++) {
      const d = verte * (eigen ? 1 : Math.sqrt(b.sterkte[k])), e = E ? Math.sqrt(E[k]) : 0;
      g[k] = vers ? d : glijd(g[k], d, stap.a, stap.h); r[k] = vers ? e : glijd(r[k], e, stap.a, stap.h);
    }
    if (vers) { [g0, g1, g2] = g; [r0, r1, r2] = r; }
    const d0 = (g[0] - g0) / n, d1 = (g[1] - g1) / n, d2 = (g[2] - g2) / n, e0 = (r[0] - r0) / n, e1 = (r[1] - r1) / n, e2 = (r[2] - r2) / n, { kL, kM } = this, naarGalm = this.in, na = this.n + (eigen ? KRAP + 32 : BEGIN);
    let { lo, mi } = b;
    for (let i = 0; i < n; i++) {
      const x = X[i] * (s += ds); lo += kL * (x - lo); mi += kM * (x - mi); const m = mi - lo, h = x - mi;
      g0 += d0; g1 += d1; g2 += d2; r0 += e0; r1 += e1; r2 += e2;
      DROOG[i] = g0 * lo + g1 * m + g2 * h; naarGalm[(na + i) & RM] += r0 * lo + r1 * m + r2 * h;
    }
    b.lo = Math.abs(lo) < 1e-20 ? 0 : lo; b.mi = Math.abs(mi) < 1e-20 ? 0 : mi;

    // je oorschelp: van achteren klinkt het doffer, en uit het hoge geluid valt een hap weg. Hoe hoger de bron, hoe hoger de hap (naar Hebrank en Wright 1974)
    const voor = ax * H[3] + ay * H[4] + az * H[5], op = ax * H[6] + ay * H[7] + az * H[8], dof = klem(-voor, 0, 1) * 0.42, hap = Math.min(7000 + 3200 * op, 0.45 * fs);
    b.dof = vers ? dof : b.dof + (dof - b.dof) * stap.volg; b.sch = vers ? hap : b.sch + (hap - b.sch) * stap.volg;
    {
      const w = (6.283185307 * b.sch) / fs, al2 = Math.sin(w) / 4, c = -2 * Math.cos(w), a0 = 1 + al2 / HAP, p0 = (1 + al2 * HAP) / a0, p1 = c / a0, p2 = (1 - al2 * HAP) / a0, q2 = (1 - al2 / HAP) / a0, { t, dof: D } = b;
      let { sy } = b, [x1, x2, y1, y2] = b.hap;
      for (let i = 0; i < n; i++) { const x = DROOG[i], y = p0 * x + p1 * (x1 - y1) + p2 * x2 - q2 * y2; x2 = x1; x1 = x; y2 = y1; y1 = y; sy += kM * (y - sy); ring[(t + i) & RM] = y + D * (sy - y); }
      const H4 = b.hap; H4[0] = x1; H4[1] = x2; H4[2] = Math.abs(y1) < 1e-20 ? 0 : y1; H4[3] = Math.abs(y2) < 1e-20 ? 0 : y2; b.sy = Math.abs(sy) < 1e-20 ? 0 : sy;
    }

    // per oor: hoeveel later, en hoeveel doffer door de schaduw van je hoofd
    if (b.over < 1) {
      const f0 = b.over, f1 = (b.over = Math.min(1, b.over + n / fs / OVER));
      this.oren(b, b.weg, ax, ay, az, al, L, R, n, Math.sin(1.5707963 * f0), Math.sin(1.5707963 * f1));
      this.waar(b, b.vorig, stap, false); this.oren(b, b.vorig, A.x, A.y, A.z, A.l, L, R, n, Math.cos(1.5707963 * f0), Math.cos(1.5707963 * f1));
      if (f1 >= 1) b.vorig = null;
    } else {
      this.oren(b, b.weg, ax, ay, az, al, L, R, n, 1, 1);
      if (b.weg.krap) { b.weg.krap = false; b.wissel(b.weg.w); }                    // bijna op: verder met een nieuwe die weer ver genoeg klaarligt
    }
    if (b.breed) { const deel = 0.7 * Math.min(0.7, (0.5 * b.breed) / Math.max(1, al)); for (let i = 0; i < n; i++) { const x = deel * ring[(b.t + i - 5200 + RING) & RM]; L[i] += x; R[i] -= x; } }      // van dichtbij is een boom geen punt: links en rechts ruist het los van elkaar
    if (eigen) for (let i = 0; i < n; i++) this.ruw[(this.n + i) & RM] += X[i] * sterk;
    b.t = (b.t + n) & RM;
  }

  /** Telt een geluid bij beide oren op (het hoofd als bol, naar Brown en Duda 1998). l: hoe ver het ging. m0 en m1: sterkte aan het begin en het eind. */
  oren(b, k, x, y, z, l, L, R, n, m0, m1) {
    const { fs, H } = this, { ring, t } = b, rechts = klem(x * H[0] + z * H[2], -1, 1), hoofd = (HOOFD / SNELHEID) * fs, beta = (2 * SNELHEID) / HOOFD, K2 = 2 * fs, ver = (l / SNELHEID) * fs, eerst = k.nul === null, dm = (m1 - m0) / n;
    if (eerst) k.nul = ver - (b.eigen ? KRAP : BEGIN);
    const af = ver - k.nul, meest = 0.08 * n;
    if ((af < KRAP && !b.eigen) || af > RING - 1024) k.krap = true;
    for (let oor = 0; oor < 2; oor++) {
      const c = oor ? rechts : -rechts, hoek = Math.acos(c), later = c > 0 ? 1 - c : 1 + hoek - 1.5707963, doel = klem(af, 4, RING - 512) + hoofd * later, alfa = 1.05 + 0.95 * Math.cos(hoek * 1.2), b0 = (alfa * K2 + beta) / (K2 + beta), b1 = (beta - alfa * K2) / (K2 + beta), a1 = (beta - K2) / (K2 + beta), uit = oor ? R : L;
      let d = eerst ? doel : k.d[oor], x1 = k.x1[oor], y1 = k.y1[oor], m = m0; const dd = klem(doel - d, -meest, meest) / n;           // hoogstens 8% hoger of lager van toon
      for (let i = 0; i < n; i++) {
        d += dd; m += dm; const q = t + i - d + RING, j = Math.floor(q), f = q - j, p0 = ring[(j - 1) & RM], p1 = ring[j & RM], p2 = ring[(j + 1) & RM], p3 = ring[(j + 2) & RM];
        const v = p1 + 0.5 * f * (p2 - p0 + f * (2 * p0 - 5 * p1 + 4 * p2 - p3 + f * (3 * (p1 - p2) + p3 - p0))), u = b0 * v + b1 * x1 - a1 * y1; x1 = v; y1 = u; uit[i] += u * m;
      }
      k.d[oor] = d; k.x1[oor] = x1; k.y1[oor] = Math.abs(y1) < 1e-20 ? 0 : y1;
    }
  }
  /** De eerste weerkaatsing van je eigen geluiden tegen de muren om je heen. Alles wat je zelf maakt ligt samen in ruw. */
  kaats(L, R, n, stap) {
    const { fs, H, ruw, n: t } = this;
    for (let k = 0; k < 6; k++) {
      const s = this.spiegels[k], v = this.vlakken[k], ver = v ? 2 * Math.min(v.afstand, 28) : 0, c = v ? v.richting[0] * H[0] + v.richting[2] * H[2] : 0;
      for (let oor = 0; oor < 2; oor++) {
        const o = oor ? c : -c, doel = v ? (Math.sqrt(v.terug[1]) / Math.max(1, ver)) * (0.72 + 0.28 * o) : 0, d = KRAP + Math.round(((ver + HOOFD * (1 - o)) / SNELHEID) * fs);
        // verschuift het vlak, dan eerst zacht en dan pas op de nieuwe plek
        const zelfde = Math.abs(d - s.d[oor]) < 2, h0 = s.h[oor], h1 = h0 + ((zelfde ? doel : 0) - h0) * stap.a; s.h[oor] = h1 < 1e-6 ? 0 : h1; if (!zelfde && h1 < doel * 0.05 + 1e-6) s.d[oor] = d;
        if (h0 < 1e-6 && h1 < 1e-6) continue;
        const uit = oor ? R : L, dh = (h1 - h0) / n, van = t - s.d[oor] + RING; let h = h0; for (let i = 0; i < n; i++) { h += dh; uit[i] += h * ruw[(van + i) & RM]; }
      }
    }
  }
  /** Van pascal naar wat er uit je telefoon komt. Kom je van het plein in de stille hal, dan went je gehoor daar in een paar tellen aan. Daarna een zachte
   *  grens. */
  eind(L, R, n, dt) {
    const doel = this.volumeVoor(), g0 = this.gehoor; this.gehoor += (doel - g0) * (1 - Math.exp(-dt / (doel > g0 ? 2.5 : 1)));
    const v0 = this.volume * this.open; this.volume += (this.volumeNaar - this.volume) * (1 - Math.exp(-dt / this.volumeIn)); if (!this.volumeNaar && this.volume < 1e-4) this.volume = 0; this.open = klem(this.open + (this.openNaar > this.open ? dt / 0.35 : -dt / 0.05), 0, 1);
    const dv = (this.volume * this.open - v0) / n, g = LUID * 10 ** (this.gehoor / 20); let v = v0, { rem } = this;
    for (let i = 0; i < n; i++) {
      v += dv; const l = L[i] * g * v, r = R[i] * g * v, top = Math.max(Math.abs(l), Math.abs(r)) * rem;
      if (!(top < 1e4)) throw new Error('ongeldig geluid');                          // een getal dat geen getal is blijft in de filters hangen. De browser zet de motor nu uit, en bij de volgende tik komt er een nieuwe
      if (top > 0.7) rem *= 0.7 / top; else rem += (1 - rem) * 1e-4;
      L[i] = l * rem; R[i] = r * rem;
    }
    this.rem = rem; this.top = 0.35 / (0.55 * LUID * 10 ** (this.gehoor / 20));          // twee keer dit is de grens hierboven; 0.55: zo veel komt er van je voeten bij je oor aan
  }
}

// ---------------------------------------------------------------- in de browser
if (typeof registerProcessor === 'function') {
  registerProcessor('klank', class extends AudioWorkletProcessor {
    constructor() { super(); this.k = new Klank(sampleRate, (Math.random() * 1e9) | 0); this.port.onmessage = ({ data }) => { for (const m of Array.isArray(data) ? data : [data]) this.k.bericht(m); }; }
    process(_, [uit]) {
      const [L, R = new Float32Array(L.length)] = uit;
      for (let i = 0; i < L.length; i += BLOK) this.k.vul(L.subarray(i, i + BLOK), R.subarray(i, i + BLOK), Math.min(BLOK, L.length - i));
      return true;
    }
  });
}
