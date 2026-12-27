// Doet de geluidsmotor (web/volledig/klank.js) wat ruimte.js uitrekent? Meet het gemaakte geluid zelf na, zonder browser.
//
//   node toets_klank.mjs hoofd      hoeveel later en zachter komt een geluid in het verste oor aan, per richting?
//   node toets_klank.mjs galm       een klap op vaste plekken: klopt de nagalm, het begin ervan en de sterkte, en blijft er geen toon hangen?
//   node toets_klank.mjs lopen      een wandeling met aanhoudende bronnen: springt of klikt er iets, en storen ze elkaar?
//   node toets_klank.mjs grens      lopen, rennen en springen met alles aan: hoe vaak wordt het geluid ingehouden, en hoor je het terugkomen?
//   node toets_klank.mjs wind       van een zucht tot storm: gaat het volume mee, en ruisen de bomen op de vlagen waar ze in beeld op buigen?
//   node toets_klank.mjs regen      klinkt de regen overal zo luid als berekend, gaat het volume mee, en is het onder een dak droog en na de bui stil?
//   node toets_klank.mjs geluiden   elk geluid los, op 1 m: is het zo sterk als geluid.toml zegt, waar zit de meeste energie, en volgen de stappen de meting?
//   node toets_klank.mjs wat        wat hoor je op elk standpunt van de kijker, en hoe luid is het bij je oor?
//   node toets_klank.mjs opname <map>   neemt op elk standpunt op wat je hoort: twee klappen in je handen, een paar stappen, en dan de plek zelf
//   node toets_klank.mjs snel       hoeveel rekentijd en geheugen kost het? Voor het geheugen: node --expose-gc
//
// THREE_DELEN: map met galm.bin en klank.bin (galm.mjs).
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { inflateRawSync } from 'node:zlib';
import { Regie } from '../../web/volledig/geluid.js';
import { KLANKEN, Klank, vlaag } from '../../web/volledig/klank.js';
import { standpunten } from '../../web/volledig/lopen.js';
import { leesKlank, maakGalm, maakRuimte, nagalmtijd, rondom } from '../../web/volledig/ruimte.js';
import { leesInstellingen } from './klankmodel.mjs';

const FS = 48000, N = 128, BEGIN = 2048, [, , WAT = 'alles'] = process.argv, dB = (x) => 10 * Math.log10(Math.max(x, 1e-30)), r1 = (x, n = 1, l = 6) => x.toFixed(n).padStart(l);
let fout = 0;
const eis = (ok, wat) => { if (!ok) { fout++; console.log(`      TE VER: ${wat}`); } };
const uitgepakt = (pad) => { const z = inflateRawSync(readFileSync(pad)); return z.buffer.slice(z.byteOffset, z.byteOffset + z.byteLength); };
export const station = () => { const D = resolve(process.env.THREE_DELEN), R = maakRuimte(uitgepakt(join(D, 'klank.bin'))); return { ...maakGalm(uitgepakt(join(D, 'galm.bin')), R), R }; };
export const VAST = { hal: [0, 2.26, -7], wachtkamer: [-53, 2.26, -7], tunnel: [2, -2, -32.5], kap: [10, 2.2, -22], middenperron: [10, 2.1, -36] };          // zoals in toets_station.mjs
const STIL = { vorm: { kort: new Float32Array(18), D: new Float32Array(6), T: new Float32Array(6).fill(1) }, som: [0, 0, 0], kant: [0, 0, 0], vlakken: [] };

/** Een motor zonder volumeregeling: er komt geluidsdruk uit, in pascal. */
function motor(bronnen, ruimte) {
  const K = new Klank(FS, 5); K.eind = K.mengen = () => {};
  for (const b of bronnen) K.bericht({ bron: { db: 93.9794, ...b } });         // 1 pascal op 1 m
  K.bericht({ oor: [0, 0, 0], yaw: 0, pitch: 0 }); K.bericht({ ruimte: { ...ruimte, sprong: true } });
  return K;
}
function neemOp(K, s, elke) {
  const n = Math.ceil((s * FS) / N), L = new Float32Array(n * N), R = new Float32Array(n * N);
  for (let i = 0; i < n; i++) { elke?.(i, (i * N) / FS); K.vul(L.subarray(i * N, i * N + N), R.subarray(i * N, i * N + N), N); }
  return [L, R];
}
/** Een octaaf eruit gefilterd, met steile kanten: twee hoogaf- en twee laagafsnijders (Butterworth, 24 dB per octaaf). */
export function band(x, hz) {
  let y = x;
  for (const [f, hoog] of [[hz / Math.SQRT2, 1], [hz * Math.SQRT2, 0]]) for (const Q of [0.5412, 1.3066]) {
    const w = (2 * Math.PI * Math.min(f, FS * 0.49)) / FS, c = Math.cos(w), a = Math.sin(w) / 2 / Q, a0 = 1 + a, b0 = (hoog ? 1 + c : 1 - c) / 2 / a0, b1 = (hoog ? -2 : 2) * b0, a1 = (-2 * c) / a0, a2 = (1 - a) / a0, u = new Float32Array(y.length);
    let x1 = 0, x2 = 0, y1 = 0, y2 = 0; for (let i = 0; i < y.length; i++) { const v = b0 * (y[i] + x2) + b1 * x1 - a1 * y1 - a2 * y2; x2 = x1; x1 = y[i]; y2 = y1; y1 = v; u[i] = v; } y = u;
  }
  return y;
}
const OCT = [125, 250, 500, 1000, 2000, 4000, 8000], LIVE = [[0, 1], [2, 3, 4], [5, 6]];
const los = new Float32Array(8192); los[2000] = 1;
/** De energie per stuk van tijden (s), per toonhoogte: gemiddeld over de octaven, elk ten opzichte van een kale klap van 1 pascal. */
function stukken(oren, tijden, van) {
  const n = tijden.length - 1, uit = LIVE.map(() => new Float64Array(n));
  LIVE.forEach((l, b) => { for (const o of l) { const e0 = energie(band(los, OCT[o])); for (const x of oren) { const y = band(x, OCT[o]); for (let k = 0; k < n; k++) uit[b][k] += energie(y, van + Math.round(tijden[k] * FS), Math.min(y.length, van + Math.round(tijden[k + 1] * FS))) / e0 / l.length / oren.length; } } });
  return uit;
}
const energie = (x, van = 0, tot = x.length) => { let e = 0; for (let i = van; i < tot; i++) e += x[i] * x[i]; return e; };
const recht = (x, y, z, sterkte = [1, 1, 1], galm = [0, 0, 0]) => ({ soort: 2, punt: [x, y, z], rest: 0, sterkte, galm });

function hoofd() {
  // Lage tonen buigen om je hoofd: het verschil is 3 a/c sin(hoek). Hoge tonen kruipen erlangs: a/c (hoek + sin(hoek)). Kuhn 1977
  console.log('Een bron op 3 m, van recht voor je (0) via rechts (90) naar achter je (180)\n        later in het linkeroor (ms)           zachter in het linkeroor (dB)');
  console.log('graden  500 Hz  bol   | 4000 Hz  bol          500     1000     4000     8000 Hz');
  for (const g of [0, 15, 30, 45, 60, 75, 90, 120, 150, 180]) {
    const h = (g * Math.PI) / 180, p = [3 * Math.sin(h), 0, -3 * Math.cos(h)], K = motor([{ nr: 1, klank: 'proef', p }], { ...STIL, wegen: [[1, recht(...p)]] });
    const [L, R] = neemOp(K, 0.15, (i) => { if (i === 4) K.bericht({ slag: [1, 1] }); });
    // later: bij welke verschuiving lijken de twee het meest op elkaar? Bij hoge tonen telt de omhullende
    const later = (f, omhul) => { let l = band(L, f), r = band(R, f); if (omhul) [l, r] = [l, r].map((x) => { let y = 0; return x.map((v) => (y += 0.12 * (Math.abs(v) - y))); }); let best = -1, wie = 0; for (let d = -10; d <= 60; d += 0.25) { let s = 0; const j = Math.floor(d), q = d - j; for (let i = 2000; i < 4600; i++) s += r[i] * (l[i + j] * (1 - q) + l[i + j + 1] * q); if (s > best) { best = s; wie = d; } } return (wie / FS) * 1000; };
    const sin = Math.sin(h), ac = (0.0875 / 340.4) * 1000, laag = later(500), hoog = later(4000, true), w0 = 3 * ac * sin, w1 = ac * (g <= 90 ? h + sin : Math.PI - h + sin), weg = [500, 1000, 4000, 8000].map((f) => dB(energie(band(R, f)) / energie(band(L, f))));
    console.log(`${String(g).padStart(5)}  ${r1(laag, 2)} ${r1(w0, 2)}  | ${r1(hoog, 2)} ${r1(w1, 2)}     ${weg.map((x) => r1(x, 1, 8)).join(' ')}`);
    eis(Math.abs(laag - w0) < 0.08 && Math.abs(hoog - w1) < 0.08, 'aankomsttijd');
  }
  for (const d of [1, 2, 4, 8, 16]) { const K = motor([{ nr: 1, klank: 'proef', p: [0, 0, -d] }], { ...STIL, wegen: [[1, recht(0, 0, -d)]] }), [L] = neemOp(K, 0.15, (i) => { if (i === 4) K.bericht({ slag: [1, 1] }); }), v = dB(energie(band(L, 500))); if (d === 1) hoofd.een = v; console.log(`${String(d).padStart(3)} m: ${r1(v - hoofd.een)} dB (hoort ${r1(-20 * Math.log10(d))})`); eis(Math.abs(v - hoofd.een + 20 * Math.log10(d)) < 0.3, 'sterkte per afstand'); }
}

function galm(G = station(), plekken = VAST) {
  const T = G.kop.tijden, fijn = Array.from({ length: 801 }, (_, k) => k * 0.01), pct = (a, b) => (a / b - 1) * 100, hangt = [];
  console.log('Een klap van 1 pascal op 1 m. Gemaakt geluid om uitgerekend, zonder het rechtstreekse geluid\n               nagalm (s) laag | midden | hoog                                 eerste 10 dB (s), midden   sterkte (dB) laag | midden | hoog');
  for (const [naam, oor] of Object.entries(plekken)) {
    const v = rondom(G, oor, []), h = G.hier(G.bij(oor)), K = motor([{ nr: 1, klank: 'proef', p: [0, 0, -1] }], { ...v, vlakken: [], wegen: [[1, recht(0, 0, -1, [0, 0, 0], v.som)]] });
    const oren = neemOp(K, Math.min(8, 1 + 1.1 * Math.max(...v.nagalm)), (i) => { if (i === 4) K.bericht({ slag: [1, 1] }); }), t0 = 4 * N + BEGIN, E = stukken(oren, T, t0), F = stukken(oren, fijn, t0);
    const uit = [0, 1, 2].map((b) => { const doel = Array.from({ length: T.length - 1 }, (_, k) => 10 ** (h.verloop[k * 3 + b] / 10)); return { T: nagalmtijd(E[b], T), wT: h.nagalm[b], V: nagalmtijd(E[b], T, 0.5, 10), wV: nagalmtijd(doel, T, 0.5, 10), F: nagalmtijd(F[b], fijn), S: dB(E[b].reduce((a, c) => a + c, 0)), wS: dB(v.som[b]), per: Array.from(E[b], (e, k) => dB(e / doel[k])) }; });
    console.log(`${naam.padEnd(13)} ${uit.map((u) => `${r1(u.T, 2, 5)} om ${r1(u.wT, 2, 5)} ${r1(pct(u.T, u.wT), 0, 4)}%`).join(' | ')}    ${r1(uit[1].V, 2, 5)} om ${r1(uit[1].wV, 2, 5)} ${r1(pct(uit[1].V, uit[1].wV), 0, 4)}%     ${uit.map((u) => `${r1(u.S, 1, 5)} om ${r1(u.wS, 1, 5)}`).join(' | ')}`);
    if (process.argv[3] === 'per') uit.forEach((u, b) => console.log(`      ${['laag  ', 'midden', 'hoog  '][b]} verschil per stuk (dB): ${u.per.map((x) => r1(x, 1, 5)).join(' ')}   op 10 ms gemeten ${r1(u.F, 2)} s`));
    // de grens van 12% en 1,5 dB geldt voor 500 tot 2000 Hz. Laag en hoog mogen iets ruimer: de berekening springt daar van octaaf naar octaaf, het gemaakte geluid loopt geleidelijk over
    uit.forEach((u, b) => { eis(Math.abs(pct(u.T, u.wT)) <= (b === 1 ? 12 : 15), `nagalm, ${['laag', 'midden', 'hoog'][b]}`); eis(Math.abs(u.S - u.wS) <= (b === 1 ? 1.5 : 2), `sterkte, ${['laag', 'midden', 'hoog'][b]}`); });
    eis(Math.abs(pct(uit[1].V, uit[1].wV)) <= 15, 'eerste 10 dB');
    for (const x of oren) hangt.push(toon(x, t0));
  }
  const h = [0, 1, 2].map((b) => hangt.reduce((s, x) => s + x[b], 0) / hangt.length); console.log(`Blijft er een toon hangen? Samenhang laag | midden | hoog, gemiddeld over de plekken: ${h.map((x) => r1(x, 2, 5)).join(' | ')}. Ruis geeft 0`);
  h.forEach((x, b) => eis(x <= [0.25, 0.15, 0.1][b], `een toon in de galm, ${['laag', 'midden', 'hoog'][b]}`));
}

/** Blijft er een toon hangen? In een echte ruimte ziet het spectrum van de galm er elk moment anders uit, net als bij ruis. Blijft het gelijk, dan hoor je een toon,
 *  als van een pauk. Geeft per toonhoogte de samenhang tussen twee stukken van 0,34 s, die 0,35 s na elkaar beginnen: 0 bij ruis, 1 bij een vaste toon. */
function toon(x, van) {
  const n = 16384, stuk = (a) => Float64Array.from({ length: n }, (_, i) => (x[a + i] || 0) * (0.5 - 0.5 * Math.cos((2 * Math.PI * i) / n))), S = [0.15, 0.5].map((t) => stuk(van + Math.round(t * FS)));
  return [[90, 354], [354, 1414], [1414, 2828]].map(([f0, f1]) => {
    const k0 = Math.ceil((f0 * n) / FS), m = Math.floor((f1 * n) / FS) - k0, D = S.map((s) => {
      const l = Array.from({ length: m }, (_, k) => { const c = 2 * Math.cos((2 * Math.PI * (k0 + k)) / n); let a = 0, b = 0; for (let i = 0; i < n; i++) { const y = s[i] + c * b - a; a = b; b = y; } return dB(a * a + b * b - c * a * b); }), r = Math.max(6, Math.round(m / 12));
      const u = l.map((v, k) => { let e = 0, q = 0; for (let j = Math.max(0, k - r); j <= Math.min(m - 1, k + r); j++, q++) e += 10 ** (l[j] / 10); return Math.max(-25, v - dB(e / q)); }), g = u.reduce((p, q) => p + q, 0) / m; return u.map((v) => v - g);
    });
    const som = (a, b) => a.reduce((s, v, k) => s + v * b[k], 0); return som(D[0], D[1]) / Math.sqrt(som(D[0], D[0]) * som(D[1], D[1]));
  });
}

/** Een wandeling langs luisterplekken, zo kort mogelijk van punt naar punt, ook door dichte deuren. Geeft de plek van het oor na s meter. */
function wandeling(punten, R) {
  const D = resolve(process.env.THREE_DELEN), { kop, plek, buren, burental } = leesKlank(uitgepakt(join(D, 'galm.bin'))), n = kop.aantal, X = Array.from({ length: n }, (_, i) => [0, 1, 2].map((k) => plek[i * 3 + k] / kop.schaal)), af = (a, b) => Math.hypot(...a.map((x, k) => x - b[k])), naast = X.map(() => []);
  for (let i = 0, k = 0; i < n; i++) for (let q = 0; q < burental[i]; q++, k++) { const d = af(X[i], X[buren[k]]); naast[i].push([buren[k], d]); naast[buren[k]].push([i, d]); }
  for (let i = 0; i < n; i++) for (let j = 0; j < i; j++) { const d = af(X[i], X[j]); if (d < 9 && Math.abs(X[i][1] - X[j][1]) < 1.2 && R.recht(...X[i], ...X[j]) === 1) { naast[i].push([j, d * 2]); naast[j].push([i, d * 2]); } }
  const dichtst = (p) => X.reduce((b, x, i) => (af(x, p) < af(X[b], p) ? i : b), 0), route = [punten[0]];
  for (let q = 1; q < punten.length; q++) {
    const van = dichtst(punten[q - 1]), naar = dichtst(punten[q]), d = new Float64Array(n).fill(Infinity), uit = new Int32Array(n).fill(-1), vast = new Uint8Array(n); d[van] = 0;
    for (;;) { let i = -1; for (let k = 0; k < n; k++) if (!vast[k] && d[k] < Infinity && (i < 0 || d[k] < d[i])) i = k; if (i < 0 || i === naar) break; vast[i] = 1; for (const [j, l] of naast[i]) if (d[i] + l < d[j]) { d[j] = d[i] + l; uit[j] = i; } }
    if (!(d[naar] < Infinity)) throw new Error(`geen weg van ${punten[q - 1]} naar ${punten[q]}`);
    const stuk = []; for (let i = naar; i >= 0; i = uit[i]) stuk.push(X[i]); route.push(...stuk.reverse(), punten[q]);
  }
  const lang = [0]; for (let i = 1; i < route.length; i++) lang.push(lang[i - 1] + af(route[i], route[i - 1]));
  return { lengte: lang.at(-1), op: (m) => { let i = 1; while (i < route.length - 1 && lang[i] < m) i++; const f = Math.min(1, Math.max(0, (m - lang[i - 1]) / Math.max(1e-6, lang[i] - lang[i - 1]))); return route[i - 1].map((x, k) => x + (route[i][k] - x) * f); } };
}
/** Loop de route en maak het geluid. bron: { klank: 'proef', ... , p of plek(t) }, of een lijst ervan. Elke 0,2 s komt er een nieuwe ruimte, met de vertraging die een werker
 *  heeft. */
function loop(G, W, snelheid, bron, elke) {
  const duur = Math.min(90, W.lengte / snelheid), K = new Klank(FS, 5), lijst = [bron].flat().map((b) => ({ nr: 1, plek: () => b.p, ...b })), vreemd = lijst.filter((b) => !b.eigen); K.eind = K.mengen = () => {};
  let straks = null, yaw = 0, heen = 0, was = W.op(0);
  for (const { plek, ...b } of lijst) K.bericht({ bron: { db: 93.9794, ...b, p: plek(0) } }); K.bericht({ oor: was, yaw, pitch: 0 });
  const reken = (t, sprong) => ({ ...rondom(G, W.op(t * snelheid), vreemd.map((b) => ({ nr: b.nr, p: b.plek(t), bij: G.bij(b.plek(t)) }))), sprong });
  K.bericht({ ruimte: reken(0, 1) });
  return neemOp(K, duur, (i, t) => {
    if (i % 6 === 0) { const p = W.op(t * snelheid), dx = p[0] - was[0], dz = p[2] - was[2]; if (Math.hypot(dx, dz) > 0.01) heen = Math.atan2(-dx, -dz); was = p; const dy = heen - yaw - 2 * Math.PI * Math.round((heen - yaw) / 2 / Math.PI); yaw += Math.max(-0.05, Math.min(0.05, dy)); /* je hoofd draait hoogstens een halve slag per seconde */ K.bericht({ oor: p, yaw, pitch: 0, plek: lijst.map((b) => [b.nr, b.plek(t)]) }); }
    if (i % 75 === 0) straks = reken(t, 0); if (i % 75 === 8 && straks) K.bericht({ ruimte: straks });
    elke?.(K, t);
  });
}
function lopen(G = station()) {
  const W = wandeling([[-12, 2.3, 40], VAST.hal, VAST.wachtkamer, VAST.hal, VAST.tunnel, VAST.middenperron, VAST.kap], G.R);
  console.log(`Een wandeling van ${W.lengte.toFixed(0)} m: plein, hal, wachtkamer, hal, tunnel, middenperron, kap. Grootste sprong per 50 ms (dB), in ruis; en het hardste gerucht boven 3 kHz van een toon van 440 Hz`);
  const rijdt = (t) => [-80 + 12 * t, 1.5, -31.5];
  for (const [naam, bron] of [['bron op het plein', { p: [-8, 6, 22] }], ['bron in de hal', { p: [3, 5, -5] }], ['bron onder de kap', { p: [-6, 8, -24] }], ['bron in de verte', { p: [420, 30, 560] }], ['een wagen die met 12 m/s voorbijrijdt', { plek: rijdt }], ['eigen stappen (ruis)', { p: [0, 0, 0], eigen: true }]]) for (const v of [3.2, 6.4]) {
    // de ruis herhaalt zich elke 50 ms: dan is elk stukje van zichzelf even sterk, en meet je alleen wat de motor verandert
    const n = 2400, [L, R] = loop(G, W, v, { klank: 'proef', ruis: 1, herhaal: n, ...bron }), h = []; for (let i = 0; i + n <= L.length; i += n) h.push(dB((energie(L, i, i + n) + energie(R, i, i + n)) / 2 / n * 3));
    let top = 0, bij = 0; const erg = []; for (let i = 5; i < h.length; i++) { const d = Math.abs(h[i] - h[i - 1]); if (h[i] < -70 && h[i - 1] < -70) continue; /* zachter dan 24 dB voor een bron van 94 dB: dat valt weg tegen de stad */ if (d > top) { top = d; bij = i; } if (d > 3) erg.push(`${(i * 0.05).toFixed(2)} s bij ${W.op(i * 0.05 * v).map((x) => x.toFixed(1))}: ${h[i - 1].toFixed(1)} naar ${h[i].toFixed(1)}`); }
    const [A] = loop(G, W, v, { klank: 'proef', toon: 440, ...bron }); let klik = -200, waar = 0;
    { let y = A; for (const Q of [0.5412, 1.3066]) { const w = (2 * Math.PI * 3000) / FS, c = Math.cos(w), a = Math.sin(w) / 2 / Q, a0 = 1 + a, b0 = (1 + c) / 2 / a0, a1 = (-2 * c) / a0, a2 = (1 - a) / a0, u = new Float32Array(y.length); let x1 = 0, x2 = 0, y1 = 0, y2 = 0; for (let i = 0; i < y.length; i++) { const q = b0 * (y[i] - 2 * x1 + x2) - a1 * y1 - a2 * y2; x2 = x1; x1 = y[i]; y2 = y1; y1 = q; u[i] = q; } y = u; }
      for (let i = 12000; i + 240 <= y.length; i += 240) { const e = dB(energie(A, i - 2400, i + 240) / 2640), k = dB(energie(y, i, i + 240) / 240); if (e > -80 && k - e > klik) { klik = k - e; waar = i / FS; } } }
    console.log(`${naam.padEnd(40)} ${v} m/s: ${r1(top)} dB op ${(bij * 0.05).toFixed(2)} s, bij ${W.op(bij * 0.05 * v).map((x) => x.toFixed(1)).join(' ')}   gerucht ${r1(klik)} dB op ${waar.toFixed(2)} s${erg.length > 1 ? `   (${erg.length} keer te ver)` : ''}`);
    if (process.argv[3] === 'per') erg.forEach((e) => console.log(`        ${e}`));
    eis(top <= 3, 'sprong'); eis(klik < -40, 'klik');
  }
  // geluiden mogen elkaar niet storen: alles tegelijk is precies de som van elk apart
  {
    const kort = wandeling([VAST.hal, VAST.wachtkamer], G.R), drie = [{ toon: 440, eigen: true }, { ruis: 1, eigen: true }, { toon: 900, p: [3, 5, -5] }].map((b, i) => ({ nr: i + 1, klank: 'proef', p: [0, 0, 0], ...b }));
    const [A] = loop(G, kort, 6.4, drie), los = drie.map((b) => loop(G, kort, 6.4, b)[0]), mis = dB(energie(A.map((x, i) => x - los.reduce((s, l) => s + l[i], 0))) / energie(A));
    console.log(`twee eigen geluiden en een ander tegelijk, tegenover elk apart opgeteld: ${mis.toFixed(0)} dB verschil`); eis(mis < -90, 'geluiden storen elkaar');
  }
  // een vogel die zweeg terwijl jij verder liep, moet meteen op de goede toon beginnen
  for (const [van, naar] of [[6, 22], [22, 6]]) {
    const K = motor([{ nr: 1, klank: 'proef', p: [0, 0, 0] }], { ...STIL, wegen: [[1, recht(0, 0, 0)]] }); let fase = 0, aan = false, eerst = 0, laatst = 0, keer = 0;
    K.bronnen.get(1).geluid = { vul: (x, n) => { if (aan) for (let i = 0; i < n; i++) x[i] = Math.sin((fase += (2 * Math.PI * 1000) / FS)); return aan; } };
    const [L] = neemOp(K, 1.4, (i, t) => { aan = t < 0.2 || t > 1.2; K.bericht({ oor: [0, 0, t < 0.4 ? van : naar], yaw: 0, pitch: 0 }); });
    for (let i = Math.round((1.21 + BEGIN / FS) * FS); i < Math.round((1.27 + BEGIN / FS) * FS); i++) if (L[i - 1] < 0 && L[i] >= 0) { const w = i - L[i] / (L[i] - L[i - 1]); if (!keer++) eerst = w; laatst = w; }
    const hz = ((keer - 1) * FS) / (laatst - eerst); console.log(`een toon van 1000 Hz na een stilte, terwijl je van ${van} naar ${naar} m ging: begint op ${hz.toFixed(0)} Hz`); eis(Math.abs(hz - 1000) < 5, 'toon na een stilte');
  }
}

/** A-weging: zo hoort een oor de lage en hoge tonen minder (IEC 61672), als filter voor 48 kHz. */
export function weegA(x) {
  const b = [0.234301792299513, -0.468603584599026, -0.234301792299513, 0.937207169198055, -0.234301792299515, -0.468603584599025, 0.234301792299513], a = [1, -4.113043408775871, 6.553121752655046, -4.990849294163378, 1.785737302937573, -0.246190595319487, 0.011224250033231], z = new Float64Array(7), uit = new Float32Array(x.length);
  for (let i = 0; i < x.length; i++) { const y = b[0] * x[i] + z[0]; for (let k = 1; k < 7; k++) z[k - 1] = b[k] * x[i] - a[k] * y + (z[k] || 0); uit[i] = y; }
  return uit;
}
/** Een geluid los, zoals de motor het maakt, met sterkte 1. teken(i, t): iets om te laten klinken. */
export function kaal(klank, keuze, duur, teken, wind = 4, mm = 0) {
  let z = 77; const kans = () => { z = (Math.imul(z, 1664525) + 1013904223) | 0; return (z >>> 0) / 4294967296; }, K = new Klank(FS, 5); K.wind.kracht = K.wind.naar = wind; K.bui.mm = K.bui.naar = mm;
  const g = KLANKEN[klank]({ fs: FS, wind: K.wind, bui: K.bui, kans }, keuze), n = Math.ceil((duur * FS) / N), uit = new Float32Array(n * N), bron = { p: [0, 0, 0] };
  for (let i = 0; i < n; i++) { teken?.(g, i, (i * N) / FS); K.wind.t += N / FS; g.vul(uit.subarray(i * N, i * N + N), N, bron); }
  return uit;
}
/** Per geluid uit geluid.toml: [soort, instellingen, duur (s), teken, meet, wind (m/s), los, regen (mm per uur)]. meet: 'gemiddeld' over de hele duur, of 'top', het hardste moment van elke roep of tik. */
export const LOS = {
  mus: ['vogel', { soort: 'mus' }, 60], merel: ['vogel', { soort: 'merel' }, 90, null, 'top', 4, 1e-5], kauw: ['vogel', { soort: 'kauw', rust: 0.3 }, 90], duif: ['vogel', { soort: 'duif', rust: 0.3 }, 90],
  luiklok: ['luiklok', {}, 30, (g, i) => { if (i === 40) g.slag(9); }], tik: ['tik', {}, 20, (g, i) => { if (i % 375 === 40) g.slag(); }], klap: ['klap', {}, 20, (g, i) => { if (i % 375 === 40) g.slag(); }],
  kleren: ['kleren', {}, 60, (g, i) => { if (i % 200 === 0) g.stap({ duur: 0.533 }); }, 'gemiddeld'], verte: ['verte', {}, 60, null, 'gemiddeld', 3], blad: ['blad', {}, 120, null, 'gemiddeld', 4],
  regen: ['regen', {}, 90, null, 'gemiddeld', 3, 0, 4], regendak: ['regendak', {}, 90, null, 'gemiddeld', 3, 0, 4],
  ...Object.fromEntries(['tegel', 'steen', 'straat', 'hout', 'metaal', 'grind', 'gras'].map((v) => [`voet_${v}`, ['voet', {}, 24, (g, i) => { if (i % 200 === 40) g.stap({ vloer: v }); }]])),
};
function geluiden() {
  const { meting } = leesInstellingen(), som = (l) => dB(l.reduce((s, x) => s + 10 ** (x / 10), 0)), WEEG = [-16.1, -8.6, -3.2, 0, 1.2, 1, -1.1], tegenA = (l) => { const a = som(l.map((x, k) => x + WEEG[k])); return l.map((x) => x - a); };          // elk octaaf tegenover het geheel in dB(A)
  console.log('Elk geluid op 1 m met sterkte 1. Ernaast: dB(A) tegenover wat het hoort te zijn, de sterkste tertsen (Hz) en de verdeling over de octaven (dB, het sterkste op 0)\n                                          125  250  500   1k   2k   4k   8k');
  for (const [naam, [klank, keuze, duur, teken, meet = 'top', wind = 4, los = 0.1, mm = 0]] of Object.entries(LOS)) {
    const x = kaal(klank, keuze, duur, teken, wind, mm), y = weegA(x), k = 1 - Math.exp(-1 / (0.125 * FS)); let e = 0, hoog = 0, laag = 0; const toppen = [];
    if (meet === 'gemiddeld') hoog = dB(energie(y) / y.length); else {           // het hardste moment (tijdweging 'fast', 125 ms) van elk geluid, en daarvan het midden
      for (let i = 0; i < y.length; i++) { e += k * (y[i] * y[i] - e); if (hoog) { hoog = Math.max(hoog, e); if (e < hoog * los) { toppen.push(hoog); hoog = 0; laag = e; } } else { laag = Math.min(laag, e); if (e > 1e-7 && e > laag * 8) hoog = e; } }
      toppen.sort((a, b) => a - b); hoog = dB(toppen[Math.floor(toppen.length / 2)] ?? hoog);
    }
    const o = OCT.map((f) => dB(energie(band(x, f)))), m = Math.max(...o), t = []; for (let q = -10; q <= 10; q++) { const f = 1000 * 2 ** (q / 3); t.push([Math.round(f), energie(band(band(x, f * 1.19), f * 0.84))]); } t.sort((a, b) => b[1] - a[1]);
    console.log(`${naam.padEnd(12)} ${r1(hoog)} dB(A) van 0${meet === 'top' ? ` (${String(toppen.length).padStart(3)} keer)` : '           '}  ${o.map((v) => r1(v - m, 0, 4)).join(' ')}   ${t.slice(0, 3).map((v) => v[0]).join(', ')}`);
    eis(Math.abs(hoog) <= 1.5, 'sterkte op 1 m');
    const dak = naam === 'regendak', blad = naam === 'blad', m0 = (dak ? [meting.regendak.golfplaat] : blad ? [meting.blad.esp] : meting.voet[naam.replace('voet_', '')])?.map(tegenA); if (!m0) continue;
    const af = tegenA(o).slice(0, m0[0].length).map((x, k) => x - m0.reduce((s, l) => s + l[k], 0) / m0.length); console.log(`             tegenover de meting   ${af.map((v) => r1(v, 0, 4)).join(' ')}`);          // 125 Hz en alles boven 3000 Hz mag ruimer: dat is bij een stap zacht, en het filter hier is minder steil dan dat van de meting
    af.forEach((x, k) => eis(Math.abs(x) <= (blad ? 1.5 : k > 0 && k < 5 ? 2.5 : dak ? 7 : 5), `${naam} op ${OCT[k]} Hz`));          // echte druppels zijn kleiner dan die van de meting: dat klinkt hoger
  }
}

/** De regie van de kijker, met alles wat er in het station klinkt. */
export function regieVoor(G) { const R = new Regie(); R.vul({ ...G.kop, stoffen: G.R.kop.stoffen.map((s) => s.naam) }); return R; }
// De standpunten van de kijker (zonder inhoud.json erbij: de vloer van de hal ligt op 0,64) en drie plekken binnen. Bij de open deuren loop je er binnen
// langs, met het plein rechts van je
export const PLEKKEN = [...standpunten({ z: [0.64] }), { naam: 'Bij de open deuren', oog: [-14.1, 2.26, -1.7], yaw: -Math.PI / 2, pitch: 0 }, { naam: 'Wachtkamer', oog: VAST.wachtkamer, yaw: 1.2, pitch: 0 }, { naam: 'In de tunnel', oog: [2, -2.26, -32.5], yaw: 0, pitch: 0 }];
/** Hoe luid is alles bij je oor op het moment dat het klinkt? Rechtstreeks en galm samen, in dB(A), voordat het volume zich aanpast. */
function wat(G = station()) {
  const deel = {}, kolom = { verte: 'verte', blad: 'blad', mus: 'mus', merel: 'merel', kauw: 'kauw', duif: 'duif', kerkklok: 'luiklok', stationsklok: 'tik' }, som = (l) => 10 * Math.log10(l.reduce((a, x) => a + 10 ** (x / 10), 1e-9)), wind = 3;
  for (const [naam, los] of [...Object.entries(kolom), ['stap', 'voet_steen']]) { const [klank, keuze, , teken] = LOS[los], x = weegA(kaal(klank, keuze, 30, teken)), e = LIVE.map((l) => l.reduce((a, o) => a + energie(band(x, OCT[o])), 0)), s = e.reduce((a, b) => a + b); deel[naam] = e.map((v) => v / s); }
  console.log(`dB(A) bij je oor, bij wind ${wind} m/s. Van een geluid met meer plekken de luidste; de stad en de bomen zijn alles bij elkaar\n${''.padEnd(19)}${[...Object.keys(kolom), 'eigen stap', 'nagalm (s)'].map((k) => k.padStart(13)).join('')}`);
  for (const s of PLEKKEN) {
    const R = regieVoor(G); R.stap(0, s); const lijst = [...R.ruimte.values()].map(([nr, p, stroom]) => ({ nr, p, stroom, bij: stroom ? null : G.bij(p) })), v = rondom(G, s.oog, lijst), W = new Map(v.wegen), uit = {};
    for (const [naam, g] of Object.entries(G.kop.geluiden)) {
      if (g.eigen) continue;
      const hoort = [...R.bronnen.values()].filter((b) => b.klank === g.klank && (g.soort === undefined || b.soort === g.soort)), l = hoort.map((b) => {
        const w = W.get(b.nr), ver = w.ver ? 1 : 1 / Math.max(0.6, Math.hypot(...w.punt.map((x, k) => x - s.oog[k])) + w.rest) ** 2;
        return b.db + (g.klank === 'blad' ? 30 * Math.log10(wind / 4) : 0) + 10 * Math.log10(deel[naam].reduce((a, d, k) => a + d * (w.sterkte[k] * ver + w.galm[k]), 1e-12));
      });
      uit[naam] = g.stromen || g.bomen ? som(l) : Math.max(...l);
    }
    R.vloer = v.vloer; const vloer = R.onder(s.oog);
    uit.stap = vloer ? vloer[1] + 10 * Math.log10(deel.stap.reduce((a, d, k) => a + d * (1 / 1.5 ** 2 + v.som[k]), 0)) : NaN;
    console.log(`${s.naam.padEnd(19)}${[...Object.keys(kolom), 'stap'].map((k) => (Number.isFinite(uit[k]) && uit[k] > 0 ? uit[k].toFixed(0) : '-').padStart(13)).join('')}${r1(v.nagalm[1], 1, 13)}`);
  }
}

/** Neemt op wat je hoort, met dezelfde regie, berekening en motor als de kijker, en met zijn volumeregeling. waar(t): waar je bent en waar je kijkt, zie
 *  Regie.stap. doe(R, t): iets extra's laten klinken. elke(K, t): meekijken met de motor. Elke 0,2 s rekent ruimte.js opnieuw, net als in de browser. */
export function neemWandeling(G, duur, waar, doe, elke) {
  const R = regieVoor(G), K = new Klank(FS, 5), W = new Map(), dt = (6 * N) / FS; let straks = null, nr = 0;
  const naarMotor = () => { for (const m of R.motor) K.bericht(m); R.motor = []; }, reken = (oog, sprong) => {
    for (const [q, p, stroom] of R.ruimte.values()) W.set(q, { nr: q, p, stroom, bij: stroom ? null : G.bij(p) }); for (const q of R.weg) W.delete(q); R.ruimte.clear(); R.weg = [];
    const r = rondom(G, oog, [...W.values()]); R.vloer = r.vloer; return { ...r, sprong };
  };
  for (const m of R.begin()) K.bericht(m); K.bericht({ volume: 1, in: 0.3, van: 0 });
  return neemOp(K, duur, (i, t) => {
    if (i % 6 === 0) { const s = waar(t); if (doe) doe(R, t, dt); R.stap(i ? dt : 0, s); naarMotor(); if (nr++ % 12 === 0) straks = reken(s.oog, nr === 1); }
    if (straks && (i === 0 || i % 72 === 8)) { K.bericht({ ruimte: straks }); straks = null; }
    elke?.(K, t);
  });
}
export function wav([L, R]) {
  const b = Buffer.alloc(44 + L.length * 4); b.write('RIFF', 0); b.writeUInt32LE(36 + L.length * 4, 4); b.write('WAVEfmt ', 8); b.writeUInt32LE(16, 16); b.writeUInt16LE(1, 20); b.writeUInt16LE(2, 22); b.writeUInt32LE(FS, 24); b.writeUInt32LE(FS * 4, 28); b.writeUInt16LE(4, 32); b.writeUInt16LE(16, 34); b.write('data', 36); b.writeUInt32LE(L.length * 4, 40);
  for (let i = 0; i < L.length; i++) { b.writeInt16LE(Math.round(Math.max(-1, Math.min(1, L[i])) * 32767), 44 + i * 4); b.writeInt16LE(Math.round(Math.max(-1, Math.min(1, R[i])) * 32767), 46 + i * 4); }
  return b;
}
/** Overal hetzelfde: na 1 en 2 tellen een klap, van 4 tot 7 een paar stappen heen, dan stil. Het begin, waarin het gehoor went, valt eraf. */
export function proefOp(G, s, stil = 7, voor = 6) {
  const v = [-Math.sin(s.yaw), 0, -Math.cos(s.yaw)], op = (m, y) => s.oog.map((x, k) => (k === 1 ? y : x + v[k] * m)), grond = (m, y) => rondom(G, op(m, y), []).vloer?.y, hoog = [s.oog[1]];
  for (let i = 0; i < 17; i++) { const y = hoog[i], a = grond(i / 4, y), b = grond((i + 1) / 4, y); hoog.push(Math.abs(b - a) < 0.3 ? y + b - a : y); }          // om de kwart meter. Je oog volgt de vloer: die helt in de tunnel
  const waar = (t) => { const m = 1.35 * Math.max(0, Math.min(3, t - voor - 4)), i = Math.floor(m * 4); return { ...s, oog: op(m, hoog[i] + (hoog[i + 1] - hoog[i]) * (m * 4 - i)), loopt: true }; }; let klap = null, n = 0;          // je klapt zelf
  const [L, R] = neemWandeling(G, voor + 8 + stil, waar, (R, t) => { klap ??= R.bron({ klank: 'klap', db: 84, p: s.oog, eigen: true }); if (t > voor + 1 + n && n < 2) { n++; klap.slag(1); } });
  return [L.subarray(voor * FS), R.subarray(voor * FS)];
}
/** Lopen, rennen en springen met alles aan: hoe vaak moet de grens ingrijpen, hoe diep, en hoe snel komt het geluid daarna terug? Dat laatste mag je niet horen. */
function grens(G = station()) {
  console.log('De grens in de motor: deel van de tijd dat hij meer dan 1 dB inhoudt, het meeste dat hij inhoudt, en hoe snel het geluid daarna terugkomt (dB per 50 ms)');
  const MANIER = { lopen: [3.2, 0], rennen: [6.4, 0], springen: [3.2, 1.6] };
  for (const naam of ['Plein', 'Onder de luifel', 'De hal', 'Wachtkamer', 'Perron', 'In de tunnel']) {
    const s = PLEKKEN.find((p) => p.naam === naam), v = [-Math.sin(s.yaw), 0, -Math.cos(s.yaw)], uit = [];
    for (const [hoe, [snel, elke]] of Object.entries(MANIER)) {
      const rem = [], waar = (t) => {
        const heen = 2 * Math.abs(((t * snel) / 4) % 2 - 1) - 1, sprong = elke ? t % elke : 9, hoog = sprong < 0.62 ? 3.04 * sprong - 4.905 * sprong * sprong : 0;          // 4 m heen en weer; een sprong van een halve meter
        return { ...s, oog: s.oog.map((x, k) => x + v[k] * heen * 2 + (k === 1 ? Math.max(0, hoog) : 0)), loopt: true, lucht: hoog > 0 };
      };
      neemWandeling(G, 20, waar, null, (K, t) => { if (t > 5) rem.push(20 * Math.log10(K.rem)); });
      const n = Math.round(0.05 * FS / N); let terug = 0; for (let i = n; i < rem.length; i++) terug = Math.max(terug, rem[i] - rem[i - n]);
      uit.push(`${hoe} ${((100 * rem.filter((x) => x < -1).length) / rem.length).toFixed(0).padStart(3)}% ${r1(Math.min(...rem))} ${r1(terug)}`); eis(terug <= 3, `${naam}, ${hoe}`);
    }
    console.log(`${naam.padEnd(19)}${uit.join('    ')}`);
  }
}
/** Waait het harder, dan klinkt het luider, maar het volume moet mee omlaag: anders houdt de grens in de motor alles in, en dat hoor je als gepomp. */
function wind(G = station()) {
  const KRACHT = [1, 2, 3, 4, 6, 8, 12, 18, 25], sterk = (x) => { const y = weegA(x); return energie(y) / y.length; };
  console.log(`Hoeveel dB(A) luider dan bij 3 m/s wind: gemeten in het gemaakte geluid, en waar het volume mee rekent (weer in klank.js)\n${'m/s'.padEnd(8)}${KRACHT.map((k) => String(k).padStart(14)).join('')}`);
  for (const naam of ['verte', 'blad']) {
    const nul = sterk(kaal(naam, {}, 60, null, 3)), { weer } = KLANKEN[naam]({ fs: FS, wind: new Klank(FS, 5).wind, kans: Math.random }, {}), af = KRACHT.map((k) => [dB(sterk(kaal(naam, {}, 60, null, k)) / nul), dB(weer(k))]);
    console.log(`${naam.padEnd(8)}${af.map(([a, b]) => `${r1(a)} en ${r1(b, 1, 4)}`.padStart(14)).join('')}`); af.forEach(([a, b], i) => eis(Math.abs(a - b) <= 2, `${naam} bij ${KRACHT[i]} m/s`));
    eis(kaal(naam, {}, 3, null, 0).every(Number.isFinite), `${naam} bij windstil weer`);
  }
  console.log('Hoe vaak houdt de grens in de motor meer dan 1 dB in, en hoeveel hoogstens (dB)? Stilstaan, 20 s\n                         3 m/s          8 m/s         12 m/s');
  for (const naam of ['Plein', 'Onder de luifel', 'De hal', 'Perron']) {
    const s = PLEKKEN.find((p) => p.naam === naam), uit = [3, 8, 12].map((k) => {
      const rem = []; neemWandeling(G, 26, () => s, (R) => R.wind(k), (K, t) => { if (t > 6) rem.push(20 * Math.log10(K.rem)); });
      const vaak = (100 * rem.filter((x) => x < -1).length) / rem.length; eis(vaak <= 2, `${naam} bij ${k} m/s`); return `${vaak.toFixed(0).padStart(4)}% ${r1(Math.min(...rem))}`;
    });
    console.log(`${naam.padEnd(19)}${uit.join('    ')}`);
  }
  // de vlagen in beeld staan in planten.js, als code voor de videokaart: dezelfde som moet er hetzelfde uit laten komen
  const [, schuif, som] = readFileSync(new URL('../../web/volledig/planten.js', import.meta.url), 'utf8').match(/let s0 = [^;]+; let s = ([^;]+);[\s\S]*?v \* (clamp\(.+\))\);/) ?? [];
  if (som) {
    const beeld = new Function('s0', `const { sin } = Math, clamp = (x, a, b) => Math.min(b, Math.max(a, x)), s = ${schuif}; return ${som};`); let af = 0; for (let s = -500; s < 5000; s += 0.37) af = Math.max(af, Math.abs(beeld(s) - vlaag(s)));
    console.log(`de vlagen in beeld en in het geluid: hoogstens ${af.toExponential(1)} verschil`); eis(af < 1e-9, 'de vlagen van planten.js en klank.js zijn niet dezelfde');
  } else console.log('in planten.js buigen de bomen nog niet op vlagen: niets te vergelijken');
  // de motor heeft een eigen klok. Loopt die van het beeld iets anders, of hapert het beeld, dan moet hij bijblijven, en zonder dat het ruisen verspringt
  const R = new Regie(), K = new Klank(FS, 5), q = { oog: [0, 1.6, 0], yaw: 0, pitch: 0 }; let klok = 40, nu = 0, blok = 0, mis = 0, berichten = 0, was = null, sprong = 0;
  for (const m of R.begin()) K.bericht(m);
  for (let i = 0; i < 3600; i++) {
    const dt = i === 1800 ? 0.4 : 1 / 60; klok += Math.min(0.25, dt) * 1.001; nu += dt; R.wind(8, klok); R.stap(dt, q); berichten += R.motor.filter((m) => m.wind !== undefined).length; for (const m of R.motor) K.bericht(m); R.motor = [];
    for (; blok < (nu * FS) / N; blok++) { K.wind.stap(N / FS); const x = K.wind.op(0, 0); if (was !== null && nu > 6) sprong = Math.max(sprong, Math.abs(x / was - 1)); was = x; }
    if (nu > 6 && (i < 1800 || i > 1980)) mis = Math.max(mis, Math.abs(K.wind.klok - klok));
  }
  console.log(`een minuut met de klok van het beeld, met een hapering van 0,4 s: hoogstens ${mis.toFixed(2)} s ernaast, ${berichten} berichten, grootste stap per 2,7 ms ${(100 * sprong).toFixed(1)}%`); eis(mis < 0.1 && berichten < 40 && sprong < 0.03, 'de klok van de wind');
}
/** Regen klinkt overal waar hij valt, dus ruimte.js moet weten waar dat is. Klopt wat je hoort met wat het uitrekent? */
function regen(G = station()) {
  if (!G.kop.geluiden.regen || !G.kop.geluiden.regendak) throw new Error('er zit geen regen in deze galm.bin: draai eerst galm.mjs geluiden');
  const MM = [0.5, 1, 2, 4, 10, 20], sterk = (x) => { const y = weegA(x); return energie(y) / y.length; }, deel = {}, W = { regen: 'grond', regendak: 'dak' };
  console.log(`Hoeveel dB(A) luider dan bij 4 mm regen per uur: gemeten in het gemaakte geluid, en waar het volume mee rekent\n${'mm/uur'.padEnd(10)}${MM.map((k) => String(k).padStart(14)).join('')}`);
  for (const naam of Object.keys(W)) {
    const x = kaal(naam, {}, 60, null, 3, 4), nul = sterk(x), { weer } = KLANKEN[naam](new Klank(FS, 5), {}), af = MM.map((k) => [dB(sterk(kaal(naam, {}, 60, null, 3, k)) / nul), dB(weer(3, k))]), y = weegA(x), e = LIVE.map((l) => l.reduce((a, o) => a + energie(band(y, OCT[o])), 0)), s = e.reduce((a, b) => a + b);
    deel[W[naam]] = e.map((v) => v / s); console.log(`${naam.padEnd(10)}${af.map(([a, b]) => `${r1(a)} en ${r1(b, 1, 5)}`.padStart(14)).join('')}`); af.forEach(([a, b], i) => eis(Math.abs(a - b) <= 1.5, `${naam} bij ${MM[i]} mm`)); eis(Math.abs(af[5][0] - af[2][0] - 17) <= 1.5, `${naam}: tien keer zo veel regen hoort 17 dB luider te zijn`);
  }
  // alleen de regen aan, zonder volumeregeling
  const { regen: g, regendak: d } = G.kop.geluiden, NAT = { ...G, kop: { ...G.kop, geluiden: { regen: g, regendak: d } } }, bij = {};
  const oor = (s, duur, mm = () => 4) => neemWandeling(NAT, duur, () => s, (R, t) => R.regen(mm(t), 1, 0.5), (K) => { K.eind = () => {}; }), db = (o, van, tot) => dB(o.reduce((a, x) => a + sterk(x.subarray(van * FS, tot * FS)), 0) / 2) + 93.9794;
  console.log(`\nBij 4 mm per uur, in dB(A) bij je oor\n${''.padEnd(22)}${['van de grond', 'van het dak', 'samen', 'gemeten', 'druppels per s', 'word je nat?'].map((k) => k.padStart(15)).join('')}`);
  for (const s of [...PLEKKEN, { naam: 'Midden onder de luifel', oog: [0, 1.7, 5], yaw: 0, pitch: 0 }]) {
    const Q = ['grond', 'grond', 'grond', 'grond', 'dak', 'dak'].map((stroom, k) => ({ nr: k, p: [k % 4, 0, 0], stroom })), v = rondom(G, s.oog, Q), som = (stroom, basis) => basis + dB(Q.filter((q) => q.stroom === stroom).reduce((a, q) => { const [, u] = v.wegen[q.nr]; return a + deel[stroom].reduce((c, e, k) => c + e * (u.sterkte[k] + u.galm[k]), 0); }, 0));
    const A = som('grond', g.db), D = som('dak', d.db), samen = dB(10 ** (A / 10) + 10 ** (D / 10)), gemeten = db(oor(s, 12), 4, 12), soort = v.druppels.filter((_, i) => i % 5 === 4), K = new Klank(FS, 5); K.spetters.zet(v.druppels); bij[s.naam] = gemeten;
    const hoofd = soort.includes(3), buiten = !G.R.straal(...s.oog, 0, 1, 0, 60);
    console.log(`${s.naam.padEnd(22)}${[A, D, samen, gemeten].map((x) => (x > 0 ? x.toFixed(1) : '-').padStart(15)).join('')}${(K.spetters.regen.som + K.spetters.rand.som).toFixed(0).padStart(15)}${(hoofd ? 'ja' : 'nee').padStart(15)}`);
    if (s.naam === 'Plein') for (let k = 0; k < 4; k++) { const { ver } = v.wegen[k][1], a = (k * Math.PI) / 2; eis(ver[0] * Math.cos(a) + ver[2] * Math.sin(a) > 0.7, `op het plein komt windstreek ${k} uit de verkeerde hoek`); }
    eis(Math.abs(gemeten - samen) <= 3, `${s.naam}: gemeten en berekend`);          // de losse druppels zitten niet in de berekening; onder de luifel schelen die 2,5 dB
    eis(hoofd === buiten && v.vloer?.open === (v.vloer ? buiten : undefined), `${s.naam}: nat of droog`);
  }
  eis(Math.abs(bij.Plein - g.db) <= 2, 'een open plein'); eis(bij['De hal'] < bij.Plein - 8 && bij.Wachtkamer < bij['De hal'], 'binnen hoort de regen zachter te zijn');
  { const s = PLEKKEN.find((p) => p.naam === 'Bij de open deuren'), [L, R] = oor(s, 10).map((x) => sterk(x.subarray(4 * FS))); console.log(`bij de open deuren, met het plein rechts van je: rechts ${r1(dB(R / L), 1, 0)} dB luider dan links`); eis(dB(R / L) > 2, 'de regen komt van de verkeerde kant'); }
  { const s = PLEKKEN.find((p) => p.naam === 'Plein'), o = oor(s, 24, (t) => (t < 8 ? 4 : 0)), voor = db(o, 4, 8), na = [[8, 9], [10, 12], [16, 18], [21, 24]].map(([a, b]) => db(o, a, b) - voor); console.log(`de bui stopt: na 1, 2 tot 4, 8 tot 10 en 13 tot 16 s ${na.map((x) => r1(x, 0, 0)).join(', ')} dB`); eis(na[2] < -25, 'na de bui moet het stil worden');
    const R = regieVoor(NAT), n = R.bronnen.size; R.regen(4, 1, 1); R.stap(1, s); const m = R.bronnen.size; R.regen(0, 1, 1); for (let i = 0; i < 130; i++) R.stap(1, s); console.log(`bronnen: ${n} droog, ${m} in de regen, ${R.bronnen.size} twee minuten erna`); eis(m === n + 6 && R.bronnen.size === n, 'de bronnen van de regen'); }
  { // stappen: buiten op natte stenen, in de hal op droge
    const stap = (naam) => { const R = regieVoor(G), s = PLEKKEN.find((p) => p.naam === naam); R.vloer = rondom(G, s.oog, []).vloer; R.regen(4, 1, 0.8); R.motor = []; R.zetNeer(s.oog, 1); return R.motor.find((m) => m.stap)?.stap; }, b = stap('Plein'), i = stap('De hal');
    const loop = (nat, plas) => sterk(kaal('voet', {}, 20, (g, k) => { if (k % 200 === 40) g.stap({ vloer: 'straat', nat, plas }); })), droog = loop(0, 0), l = [[0.35, 0], [1, 0], [1, 1]].map(([n, p]) => dB(loop(n, p) / droog));
    console.log(`stappen: op het plein nat ${b?.nat} en plassen ${b?.plas}, in de hal ${i?.nat ?? 'droog'}; klam, nat en met plassen ${l.map((x) => r1(x, 1, 0)).join(', ')} dB tegenover droog`);
    eis(b?.nat === 1 && b?.plas === 0.8 && i && !i.nat && !i.plas, 'waar je stappen nat zijn'); eis(l.every((x) => Math.abs(x) <= 3), 'natte stappen zijn ongeveer even luid als droge'); }
  console.log('\nMet alles aan: hoe vaak houdt de grens in de motor meer dan 1 dB in, en hoeveel hoogstens (dB)? Stilstaan, 20 s\n                         4 mm          10 mm          20 mm');
  for (const naam of ['Plein', 'Onder de luifel', 'De hal', 'Onder de kap']) {
    const s = PLEKKEN.find((p) => p.naam === naam), uit = [4, 10, 20].map((k) => { const rem = []; neemWandeling(G, 26, () => s, (R) => R.regen(k, 1, 1), (K, t) => { if (t > 6) rem.push(20 * Math.log10(K.rem)); }); const vaak = (100 * rem.filter((x) => x < -1).length) / rem.length; eis(vaak <= 2, `${naam} bij ${k} mm`); return `${vaak.toFixed(0).padStart(4)}% ${r1(Math.min(...rem))}`; });
    console.log(`${naam.padEnd(19)}${uit.join('    ')}`);
  }
}
function opname(G = station()) {
  const map = resolve(process.argv[3] || 'opname'); mkdirSync(map, { recursive: true });
  for (const s of PLEKKEN) { const o = proefOp(G, s), pad = join(map, `${s.naam.toLowerCase().replaceAll(' ', '_')}.wav`); writeFileSync(pad, wav(o)); console.log(pad); }
}

function snel() {
  // ruimte.js: een wandeling met 16 bronnen, elke 0,2 s opnieuw
  globalThis.gc?.(); const m0 = process.memoryUsage(), t0 = performance.now(), G = station(), t1 = performance.now(); globalThis.gc?.(); const m1 = process.memoryUsage(), mb = (k) => ((m1[k] - m0[k]) / 1e6).toFixed(1);
  console.log(`inlezen: ${(t1 - t0).toFixed(0)} ms; geheugen erbij ${mb('arrayBuffers')} MB in tabellen en ${mb('heapUsed')} MB ernaast`);
  const W = wandeling([[-12, 2.3, 40], VAST.hal, VAST.tunnel, VAST.middenperron, VAST.kap], G.R), Q = Array.from({ length: 16 }, (_, i) => ({ nr: i + 1, p: [-90 + 12 * i, 2 + (i % 5) * 4, i % 2 ? 20 : -30] })), ms = [];
  for (const q of Q) q.bij = G.bij(q.p);
  for (let keer = 0; keer < 2; keer++) { ms.length = 0; for (let m = 0; m < W.lengte; m += 0.64) { const t = performance.now(); rondom(G, W.op(m), Q); ms.push(performance.now() - t); } }
  ms.sort((a, b) => a - b); console.log(`ruimte.js met 16 bronnen, ${ms.length} plekken langs een wandeling: midden ${ms[ms.length >> 1].toFixed(1)} ms, hoogste ${ms.at(-1).toFixed(1)} ms per keer`);
  for (const m of [1, 8, 16, 24]) {
    const K = motor(Array.from({ length: m }, (_, i) => ({ nr: i + 1, klank: 'proef', ruis: 0.1, p: [Math.sin(i) * 9, 1, Math.cos(i) * 9] })), { vorm: { kort: new Float32Array(18).fill(0.05), D: new Float32Array(6).fill(0.4), T: Float32Array.from([6, 5, 2.4, 3, 2.5, 1.5]) }, som: [0.1, 0.1, 0.1], kant: [0, 0, 0], vlakken: [], wegen: Array.from({ length: m }, (_, i) => [i + 1, recht(Math.sin(i) * 9, 1, Math.cos(i) * 9, [1, 1, 1], [0.1, 0.1, 0.1])]) });
    delete K.eind; delete K.mengen; neemOp(K, 2); const t = performance.now(); neemOp(K, 10); console.log(`${String(m).padStart(2)} bronnen die allemaal klinken: ${((performance.now() - t) / 100).toFixed(2)}% van een rekenkern`);
  }
  // regen: ruimte.js langs dezelfde wandeling, en de motor op het plein
  { const t = performance.now(); G.natPerZone(); const eens = performance.now() - t, N = [...Q, ...['grond', 'grond', 'grond', 'grond', 'dak', 'dak'].map((stroom, k) => ({ nr: 17 + k, p: [k % 4, 0, 0], stroom }))]; ms.length = 0;
    for (let m = 0; m < W.lengte; m += 0.64) { const u = performance.now(); rondom(G, W.op(m), N); ms.push(performance.now() - u); } ms.sort((a, b) => a - b);
    const s = PLEKKEN.find((p) => p.naam === 'Plein'), druk = (mm) => { let van = 0; neemWandeling(G, 14, () => s, (R) => R.regen(mm, 1, 1), (K, u) => { if (!van && u >= 4) van = performance.now(); }); return (performance.now() - van) / 100; }, droog = druk(0);
    console.log(`regen: een keer ${eens.toFixed(0)} ms, daarna ruimte.js midden ${ms[ms.length >> 1].toFixed(1)} ms, hoogste ${ms.at(-1).toFixed(1)} ms per keer; de motor op het plein ${droog.toFixed(1)}% van een kern droog, ${druk(4).toFixed(1)}% bij 4 mm en ${druk(20).toFixed(1)}% bij 20 mm`); }
}

if (process.argv[1] === fileURLToPath(import.meta.url)) {
  const werk = { hoofd, galm, geluiden, wat, lopen, grens, wind, regen, snel };
  if (WAT === 'opname') opname();
  else {
    for (const [naam, doe] of Object.entries(werk)) if (WAT === 'alles' || WAT === naam) { console.log(`\n== ${naam}`); doe(); }
    console.log(fout ? `\n${fout} te ver` : '\nalles binnen de grenzen');
    process.exitCode = fout ? 1 : 0;
  }
}
