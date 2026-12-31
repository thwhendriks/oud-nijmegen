// Toetst of de mist overal met het goede licht rekent, zonder videokaart:  node toets_mist.mjs <site/volledig>
// Onder een kap is het bijna donker, en buiten is de mist wit. Waar het donker is staat in vakken (KAPRUIMTE en TUNNELRUIMTE in web/volledig/shaders.js).
// Steekt een nis, wand of kap buiten zijn vak, dan hangt daar wit licht. Deze toets loopt daarom alle vlakken na die je vanaf een beloopbare plek ziet:
//   wit:    hoeveel meter van de kijklijn ligt in het donker en toch buiten de vakken
//   donker: hoeveel meter ligt in de open lucht en toch in een donker deel van een vak
// Donker en open volgen uit het model zelf: met stralen naar 48 kanten, hoeveel van de hemel is er te zien? Draai hem na elke nieuwe bouw.
import { cpSync, mkdtempSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import vm from 'node:vm';
import { inflateRawSync } from 'node:zlib';
import { leesBlokjes } from '../blokjes.mjs';

const SITE = process.argv[2], WEB = join(dirname(fileURLToPath(import.meta.url)), '../../web/volledig'), TMP = mkdtempSync(join(tmpdir(), 'mist-'));
writeFileSync(join(TMP, 'package.json'), '{"type":"module"}');
for (const f of ['shaders.js', 'contact.js', 'contactkaart.js', 'reflecties.js', 'wiskunde.js']) cpSync(join(WEB, f), join(TMP, f));
const { KAPRUIMTE, KAPRAND, KAPLICHT, TUNNELRUIMTE, VLEUGELS, SPOOR } = await import(pathToFileURL(join(TMP, 'shaders.js')));

const FIJN = 0.05;                        // m: zo nauwkeurig is de vorm
const DOOS = [-175, -6, -80, 195, 30, -10]; // m: x, y, z van en tot. Aan het plein (z boven -15,1) rekent de mist niet met vakken
const DONKER = 0.15, OPEN = 0.6;          // deel van de hemel
const STAP = 0.15, GROF = 1, OOG = 1.6;   // m
const WIT_MAX = 0.45, DONKER_MAX = 12;    // m van een kijklijn: daarboven telt een plek als fout. Een halve meter wit licht onder de hoge kap was in beeld te zien.
// Hier is het te donker en mag dat: de vakken beginnen en eindigen er gelijk, en aan de uiteinden van de perrons is het dak korter dan het vak (zie KAPRUIMTE). [x, z]
const BEKEND = [[-155, -62], [155, -27]];
const FOUT_MAX = 8;                       // zoveel kijklijnen mogen het zijn, per blok van 20 m: een enkele hoek die niemand ziet

// ---------------------------------------------------------------- de vorm, uit de bestanden van de site
const inh = JSON.parse(readFileSync(join(SITE, 'data/inhoud.json'))), v = inh.vorm, m = {};
const doos = vm.createContext({ WebAssembly, Uint8Array, Int8Array, Uint16Array, Uint32Array, Int32Array, Int16Array, Float32Array, Promise, self: {}, atob, console, setTimeout });
vm.runInContext(`${readFileSync(join(SITE, 'lib/meshopt_decoder.js'), 'utf8')};globalThis.M = MeshoptDecoder`, doos);
const M = doos.M; await M.ready;
const SOORT = { Float32Array, Uint32Array, Int32Array, Int16Array, Uint16Array, Uint8Array }, kaal = inflateRawSync(leesBlokjes(join(SITE, 'data'), v.kop));
const buf = kaal.buffer.slice(kaal.byteOffset, kaal.byteOffset + kaal.length);
for (const [n, [t, plek, aantal]] of Object.entries(v.kop.velden)) m[n] = new SOORT[t](buf, plek, aantal);
const fout = (g) => m.dag[g * 7 + 6], namen = v.groepen.map((g) => g.naam);
const weg = namen.map((n) => /loof|naald|heester|gras|draad/.test(n)), glas = namen.map((n) => (inh.groepen[n].soort === 'glas' ? 1 : 0));

/** Alle driehoeken in de doos, tien getallen per stuk: drie punten en de groep. Zie pagina() in werker.js. */
function driehoeken() {
  const uit = [];
  let oud = -1, b;
  v.paginas.forEach(([nr, plek, n, eerste, aantal, , t2, t3, t4, l2, l3, l4]) => {
    const kies = [];
    for (let i = eerste; i < eerste + aantal; i++) {
      const c = m.bol.subarray(i * 4, i * 4 + 4);
      if (!weg[m.groep[i]] && [0, 1, 2].every((k) => c[k] + c[3] > DOOS[k] && c[k] - c[3] < DOOS[k + 3]) && (!m.zelf[i] || fout(m.zelf[i]) <= FIJN) && (m.ouder[i] < 0 || fout(m.ouder[i]) > FIJN)) kies.push(i);
    }
    if (!kies.length) return;
    if (nr !== oud) { b = readFileSync(join(SITE, `data/vorm_${nr}.bin`)); oud = nr; }
    const in_ = inflateRawSync(b.subarray(plek, plek + n)), tel = [t2, t3, t4], lengte = [l2, l3, l4], punten = new Uint8Array(tel.reduce((s, q, i) => s + q * (i + 2) * 4, 0));
    let van = 0, naar = 0;
    tel.forEach((q, i) => {
      if (q) { const u = new Uint8Array(q * (i + 2) * 4); M.decodeVertexBuffer(u, q, (i + 2) * 4, in_.subarray(van, van + lengte[i])); punten.set(u, naar); }
      van += lengte[i]; naar += q * (i + 2) * 4;
    });
    const w = new Uint32Array(punten.buffer), begin = [];
    for (let i = eerste; i < eerste + aantal; i++) { begin.push(van); van += ((m.nd[i] + 1) * 3 + 3) & ~3; }
    for (const i of kies) {
      const g = m.groep[i], { woorden, stap } = v.groepen[g], P = [];
      for (let k = 0; k <= m.np[i]; k++) { const q = m.punt[i] + k * woorden; P.push([m.o[i * 3] + (w[q] & 65535) * stap[0], m.o[i * 3 + 1] + (w[q] >>> 16) * stap[1], m.o[i * 3 + 2] + (w[q + 1] & 65535) * stap[2]]); }
      let top = 0;
      for (let k = 0; k < (m.nd[i] + 1) * 3; k++) { const s = (top - in_[begin[i - eerste] + k]) & 255; if (s === top) top++; uit.push(...P[s]); if (k % 3 === 2) uit.push(g); }
    }
  });
  return Float32Array.from(uit);
}

/** Een boom van dozen. Geeft straal(plek, richting, hoe ver, ook glas): de afstand tot het eerste vlak, of `ver`. raak: het nummer van die driehoek. */
let raak = -1;
function boom(d) {
  const N = d.length / 10, nr = Uint32Array.from({ length: N }, (_, i) => i), mid = Float32Array.from({ length: N * 3 }, (_, i) => { const t = Math.floor(i / 3) * 10 + (i % 3); return (d[t] + d[t + 3] + d[t + 6]) / 3; }), dozen = [], kind = [];
  const maak = (a, b) => {
    const ik = kind.length / 2, o = [1e9, 1e9, 1e9, -1e9, -1e9, -1e9], c = [...o];
    kind.push(0, 0);
    for (let i = a; i < b; i++) for (let k = 0; k < 3; k++) {
      const x = mid[nr[i] * 3 + k]; c[k] = Math.min(c[k], x); c[k + 3] = Math.max(c[k + 3], x);
      for (let q = 0; q < 3; q++) { const y = d[nr[i] * 10 + q * 3 + k]; if (y < o[k]) o[k] = y; if (y > o[k + 3]) o[k + 3] = y; }
    }
    dozen.push(...o);
    const as = [0, 1, 2].reduce((s, k) => (c[k + 3] - c[k] > c[s + 3] - c[s] ? k : s), 0), half = (c[as] + c[as + 3]) / 2;
    if (b - a <= 6 || c[as + 3] - c[as] < 1e-6) { kind[ik * 2] = -(a + 1); kind[ik * 2 + 1] = b; return ik; }
    let i = a, j = b - 1;
    while (i <= j) { if (mid[nr[i] * 3 + as] < half) i++; else { [nr[i], nr[j]] = [nr[j], nr[i]]; j--; } }
    if (i === a || i === b) i = (a + b) >> 1;
    kind[ik * 2] = maak(a, i); kind[ik * 2 + 1] = maak(i, b);
    return ik;
  };
  maak(0, N);
  const B = Float32Array.from(dozen), K = Int32Array.from(kind), rij = new Int32Array(256);
  return ([ox, oy, oz], [dx, dy, dz], ver, ookGlas = false, eentje = false) => {
    const ix = 1 / (dx || 1e-12), iy = 1 / (dy || 1e-12), iz = 1 / (dz || 1e-12);
    let n = 1, best = ver; rij[0] = 0; raak = -1;
    while (n) {
      const q = rij[--n], o = q * 6, ax = (B[o] - ox) * ix, bx = (B[o + 3] - ox) * ix, ay = (B[o + 1] - oy) * iy, by = (B[o + 4] - oy) * iy, az = (B[o + 2] - oz) * iz, bz = (B[o + 5] - oz) * iz;
      const lo = Math.max(Math.min(ax, bx), Math.min(ay, by), Math.min(az, bz), 0), hi = Math.min(Math.max(ax, bx), Math.max(ay, by), Math.max(az, bz));
      if (hi < lo || lo > best) continue;
      if (K[q * 2] >= 0) { rij[n++] = K[q * 2]; rij[n++] = K[q * 2 + 1]; continue; }
      for (let i = -K[q * 2] - 1; i < K[q * 2 + 1]; i++) {
        const t = nr[i] * 10;
        if (!ookGlas && glas[d[t + 9]]) continue;
        const ex = d[t + 3] - d[t], ey = d[t + 4] - d[t + 1], ez = d[t + 5] - d[t + 2], fx = d[t + 6] - d[t], fy = d[t + 7] - d[t + 1], fz = d[t + 8] - d[t + 2];
        const px = dy * fz - dz * fy, py = dz * fx - dx * fz, pz = dx * fy - dy * fx, det = ex * px + ey * py + ez * pz;
        if (Math.abs(det) < 1e-12) continue;
        const sx = ox - d[t], sy = oy - d[t + 1], sz = oz - d[t + 2], u = (sx * px + sy * py + sz * pz) / det;
        if (u < 0 || u > 1) continue;
        const qx = sy * ez - sz * ey, qy = sz * ex - sx * ez, qz = sx * ey - sy * ex, w = (dx * qx + dy * qy + dz * qz) / det;
        if (w < 0 || u + w > 1) continue;
        const r = (fx * qx + fy * qy + fz * qz) / det;
        if (r > 1e-3 && r < best) { best = r; raak = nr[i]; if (eentje) return best; }
      }
    }
    return best;
  };
}

const t0 = Date.now(), D = driehoeken(), straal = boom(D);
const HEMEL = Array.from({ length: 48 }, (_, j) => { const i = (j * 19 + 7) % 48, y = (i + 0.5) / 48, r = Math.sqrt(1 - y * y), a = i * 2.39996; return [r * Math.cos(a), y, r * Math.sin(a)]; });      // elke kant telt even zwaar
/** Ziet deze plek minder dan dit deel van de hemel? Stopt zodra het vaststaat. */
function minder(p, deel) { let s = 0; for (let i = 0; i < 48; i++) { if (straal(p, HEMEL[i], 300, false, true) >= 300 && ++s >= deel * 48) return false; if (s + 47 - i < deel * 48) return true; } return true; }

// ---------------------------------------------------------------- hetzelfde rekenwerk als mistTekort in shaders.js
const kapLicht = (z) => KAPLICHT.sterk.reduce((s, a, i) => { const u = (KAPLICHT.hart[i] - z) / KAPLICHT.breed[i]; return s + a * (0.5 + 0.5 * u / Math.sqrt(1 + u * u)); }, KAPLICHT.vast);
const TUNNELS = Array.isArray(TUNNELRUIMTE[0][0]) ? TUNNELRUIMTE : [TUNNELRUIMTE];
const KAPPEN = KAPRUIMTE.map(([x0, z0, x1, z1, hoog]) => [[x0, 0, z0], [x1, hoog, z1]]), HAL = [[-inh.hal.x[1] - 0.07, inh.hal.z[0], -15.1], [inh.hal.x[1] + 0.07, inh.hal.z[1], 0.9]];
const inTunnel = (p) => TUNNELS.some(([a, b]) => p.every((x, k) => x > a[k] && x < b[k])) && (p[1] < -1.3 || p[2] < SPOOR.van - 0.15 || p[2] > SPOOR.tot + 0.15);
function stuk(o, d, a, b, ver) {
  let van = 0, tot = ver;
  for (let k = 0; k < 3; k++) { const q = Math.abs(d[k]) < 1e-5 ? 1e-5 : d[k], s = (a[k] - o[k]) / q, t = (b[k] - o[k]) / q; van = Math.max(van, Math.min(s, t)); tot = Math.min(tot, Math.max(s, t)); }
  return tot > van ? [van, tot] : null;
}
/** Langs een kijklijn: [meter wit in het donker, meter donker in de open lucht]. */
function meet(o, d, ver) {
  const p = (t) => [o[0] + d[0] * t, o[1] + d[1] * t, o[2] + d[2] * t], eind = p(ver - 0.02), tunnel = inTunnel(o) || inTunnel(eind), bodem = tunnel ? -0.1 : -1;
  const over = (z, hoog, kant) => { const t = (z - o[2]) / d[2]; return d[2] * kant > 0 && t > 0 && t < ver && o[1] + d[1] * t > hoog; };      // over het dak heen
  const naast = [false, over(KAPRUIMTE[1][3], KAPRAND.midden, -1), over(KAPRUIMTE[2][1], KAPRAND.hoog, 1), over(KAPRUIMTE[3][1], KAPRAND.naast, 1)];
  const kap = KAPPEN.map(([a, b], i) => !naast[i] && stuk(o, d, [a[0], bodem, a[2]], b, ver)).filter(Boolean), van = Math.min(...kap.map((s) => s[0])), tot = Math.max(...kap.map((s) => s[1]));
  const zwart = [HAL, VLEUGELS, ...(tunnel ? TUNNELS : [])].map(([a, b]) => stuk(o, d, a, b, ver)).filter(Boolean);
  const los = (t) => !zwart.some((s) => t >= s[0] && t <= s[1]), vak = (t) => t >= van && t <= tot;
  let wit = 0, donker = 0;
  for (let t = STAP / 2; t < ver - 0.05; t += STAP) if (!vak(t) && los(t) && minder(p(t), DONKER)) wit += STAP;
  for (let t = GROF / 2; t < ver && tot - van > DONKER_MAX; t += GROF) if (vak(t) && los(t) && kapLicht(p(t)[2]) < 0.3 && !minder(p(t), OPEN)) donker += GROF;
  return [wit, donker];
}

// ---------------------------------------------------------------- waar kun je staan? Vanaf de perrons, met stapjes van 0,75 m, niet door muren of ruiten
const ogen = [], gezien = new Set(), wacht = [[0, OOG, -22], [0, OOG, -57], [2, -2.4, -32]];
while (wacht.length) {
  const o = wacht.pop(), k = `${Math.round(o[0] / 0.75)},${Math.round(o[1] / 1.5)},${Math.round(o[2] / 0.75)}`;
  if (gezien.has(k)) continue;
  gezien.add(k);
  const vloer = straal(o, [0, -1, 0], 4);
  if (vloer >= 4 || o[0] < DOOS[0] + 3 || o[0] > DOOS[3] - 3 || o[2] < DOOS[2] + 3 || o[2] > DOOS[5] - 3) continue;
  o[1] += OOG - vloer;
  if (straal([o[0], o[1] - OOG + 0.05, o[2]], [0, 1, 0], OOG + 0.1) < OOG) continue;
  ogen.push(o);
  for (const [a, b] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (straal(o, [a, 0, b], 1, true) >= 1 && straal([o[0], o[1] - 0.9, o[2]], [a, 0, b], 1, true) >= 1) wacht.push([o[0] + a * 0.75, o[1], o[2] + b * 0.75]);
}
const dun = new Map(); for (const o of ogen) { const k = `${Math.floor(o[0] / 5)},${Math.floor(o[1])},${Math.floor(o[2] / 2.5)}`; if (!dun.has(k)) dun.set(k, o); }
const plekken = [...dun.values()];
console.log(`${D.length / 10} driehoeken, ${ogen.length} plekken om te staan, waarvan ${plekken.length} gebruikt`);

// ---------------------------------------------------------------- alle vlakken: een punt per vakje van een halve meter
const punten = new Map();
for (let t = 0; t < D.length; t += 10) {
  if (glas[D[t + 9]]) continue;
  const p = [0, 1, 2].map((k) => (D[t + k] + D[t + 3 + k] + D[t + 6 + k]) / 3);
  if (p[1] < -5 || p[2] > -14.8 || p.some((x, k) => x < DOOS[k] + 2 || x > DOOS[k + 3] - 2)) continue;
  const k = `${Math.floor(p[0] * 2)},${Math.floor(p[1] * 2)},${Math.floor(p[2] * 2)}`;
  if (!punten.has(k)) punten.set(k, [p, D[t + 9]]);
}
const fouten = [], buurt = new Map();
/** De plekken binnen 45 m, de dichtste eerst. Per blok van 4 m, dat scheelt veel sorteren. */
function dichtbij(p) {
  const k = p.map((x) => Math.floor(x / 4)), s = k.join();
  if (!buurt.has(s)) { const c = k.map((x) => x * 4 + 2); buurt.set(s, plekken.map((o) => [Math.hypot(c[0] - o[0], c[1] - o[1], c[2] - o[2]), o]).filter((x) => x[0] < 45).sort((a, b) => a[0] - b[0]).map((x) => x[1])); }
  return buurt.get(s);
}
let bekeken = 0;
for (const [p, g] of punten.values()) {
  const dicht = dichtbij(p);
  let gevonden = 0;
  for (let i = 0; i < dicht.length && gevonden < 3; i += 1 + Math.floor(dicht.length / 40)) {
    const o = dicht[i], ver = Math.hypot(p[0] - o[0], p[1] - o[1], p[2] - o[2]);
    if (ver < 0.6) continue;
    const d = p.map((x, k) => (x - o[k]) / ver);
    if (straal(o, d, ver - 0.03, false, true) < ver - 0.03) continue;
    gevonden++;
    const [wit, donker] = meet(o, d, ver);
    if (wit > WIT_MAX) fouten.push({ soort: 'wit', maat: wit, p, g, o }); else if (donker > DONKER_MAX) fouten.push({ soort: 'donker', maat: donker, p, g, o });
  }
  if (gevonden) bekeken++;
}
// en de lucht: ook daar staat anders een rechte rand in
for (const o of plekken) for (const [x, y, z] of HEMEL) {
  const d = [x, y * 0.6, z], l = Math.hypot(...d), q = d.map((k) => k / l), ver = 60;
  if (straal(o, q, 300, false, true) < 300) continue;
  const [wit, donker] = meet(o, q, ver), p = o.map((k, i) => k + q[i] * 20);
  if (wit > WIT_MAX) fouten.push({ soort: 'wit', maat: wit, p, g: -1, o }); else if (donker > DONKER_MAX) fouten.push({ soort: 'donker', maat: donker, p, g: -1, o });
}

let mis = 0;
for (const soort of ['wit', 'donker']) {
  const groep = new Map(), rij = fouten.filter((f) => f.soort === soort);
  for (const f of rij) { const k = `${Math.floor(f.p[0] / 20)},${Math.floor(f.p[1] / 2)},${Math.floor(f.p[2] / 2)}`, q = groep.get(k); if (!q) groep.set(k, { ...f, n: 1 }); else { q.n++; if (f.maat > q.maat) Object.assign(q, f); } }
  const veel = [...groep.values()].filter((f) => f.n > FOUT_MAX).sort((a, b) => b.n - a.n), mag = (f) => soort === 'donker' && BEKEND.some(([x, z]) => Math.hypot(f.p[0] - x, f.p[2] - z) < 12), erg = veel.filter((f) => !mag(f)), ok = !erg.length;
  if (!ok) mis++;
  console.log(`${ok ? 'goed' : 'FOUT'}  ${soort === 'wit' ? 'nergens wit licht waar het donker is' : 'nergens donker in de open lucht'}  ${rij.length} kijklijnen fout, op ${erg.length} plekken${veel.length > erg.length ? ` en ${veel.length - erg.length} bekende` : ''}; ${bekeken} vlakken bekeken`);
  for (const f of erg.slice(0, +(process.argv[3] || 25))) console.log(`      ${f.n} keer bij x ${f.p[0].toFixed(1)}, y ${f.p[1].toFixed(1)}, z ${f.p[2].toFixed(1)} (${namen[f.g] || 'lucht'}): ${f.maat.toFixed(1)} m, gezien vanaf ${f.o.map((x) => x.toFixed(1)).join(', ')}`);
}
console.log(mis ? `${mis} FOUT` : 'alles goed', `(${((Date.now() - t0) / 1000).toFixed(0)} s)`);
process.exit(mis ? 1 : 0);
