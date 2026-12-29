// Loopt duizenden wandelingen en vluchten na in de kijker met het volledige model, zonder videokaart. Een wandeling: vanaf een willekeurige plek een tik op
// wat je daar ziet. Een vlucht: van elk standpunt naar elk ander, en van willekeurige plekken naar een standpunt.
//   node gereedschap/loopproef.mjs <map met delen> [aantal wandelingen] [aantal vluchten]
// Stopt met een fout als iemand eindigt zonder vloer onder zijn voeten of ergens anders dan waar de ring stond, en als een vlucht tussen twee standpunten
// door een muur gaat, een sprong maakt of verkeerd uitkomt.
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { inflateRawSync } from 'node:zlib';

globalThis.addEventListener ??= () => {};
const { Vloer, Loper, OOG, standpunten } = await import('../web/volledig/lopen.js');
const [DELEN, aantal = '9000', vluchten = '1500'] = process.argv.slice(2), inhoud = JSON.parse(readFileSync(join(DELEN, 'inhoud.json'), 'utf8')), bots = inflateRawSync(readFileSync(join(DELEN, 'botsen.bin')));
const V = new Vloer(bots.buffer.slice(bots.byteOffset, bots.byteOffset + bots.length), inhoud), CEL = V.cel, sleutel = (x, z) => x * 100003 + z;
let tikt = null, ring = null, zaad = 7;
const kans = () => (zaad = (zaad * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
const L = new Loper({ el: { addEventListener() {}, getBoundingClientRect: () => ({ left: 0, top: 0, width: 1, height: 1 }) }, vloer: V, hal: inhoud.hal, plekOp: async () => tikt, bijTik: (q) => { ring = q || ring; } });

/** Wat zie je in deze richting: vloer (0), muur (1) of iets waar je doorheen loopt (2)? Alleen de voorkant van een vlak telt, net als in de kijker. */
function kijk(o, r, ver) {
  let beste = ver, soort = -1;
  const gezien = new Set(), vlak = Math.max(0.05, Math.hypot(r[0], r[2]));
  for (let t = 0; t < beste + CEL / vlak; t += CEL / 4 / vlak) {
    const k = sleutel(Math.floor((o[0] + r[0] * t) / CEL), Math.floor((o[2] + r[2] * t) / CEL));
    if (gezien.has(k)) continue;
    gezien.add(k);
    [[V.vloer, V.vakV], [V.muur, V.vakM], [V.los, V.vakR]].forEach(([d, vakken], s) => {
      for (const i of vakken.get(k) || []) {
        const a = d.subarray(i * 9, i * 9 + 9), u = [a[3] - a[0], a[4] - a[1], a[5] - a[2]], v = [a[6] - a[0], a[7] - a[1], a[8] - a[2]];
        const p = [r[1] * v[2] - r[2] * v[1], r[2] * v[0] - r[0] * v[2], r[0] * v[1] - r[1] * v[0]], det = u[0] * p[0] + u[1] * p[1] + u[2] * p[2];
        if (det < 1e-9) continue;
        const w = [o[0] - a[0], o[1] - a[1], o[2] - a[2]], l1 = (w[0] * p[0] + w[1] * p[1] + w[2] * p[2]) / det, q = [w[1] * u[2] - w[2] * u[1], w[2] * u[0] - w[0] * u[2], w[0] * u[1] - w[1] * u[0]], l2 = (r[0] * q[0] + r[1] * q[1] + r[2] * q[2]) / det;
        if (l1 < 0 || l2 < 0 || l1 + l2 > 1) continue;
        const t = (v[0] * q[0] + v[1] * q[1] + v[2] * q[2]) / det;
        if (t > 0.08 && t < beste) { beste = t; soort = s; }
      }
    });
  }
  return soort < 0 ? null : [o[0] + r[0] * beste, o[1] + r[1] * beste, o[2] + r[2] * beste];
}
const doorMuur = (a, b, voet) => { const d = [b[0] - a[0], 0, b[2] - a[2]], ver = Math.hypot(d[0], d[2]); return ver > 1e-6 && V.muurAfstand([a[0], voet + 0.55, a[2]], [d[0] / ver, 0, d[2] / ver], ver) < ver; };

// beginplekken: waar je vanaf de standpunten met de toetsen komt, stap voor stap van een meter
const plekken = [], geweest = new Set(), bij = (x, z, oog) => { const h = V.hoogte(x, z, oog - 0.6), s = [x, z, h].map(Math.round).join(); if (h < -1e8 || geweest.has(s) || Math.abs(x) > 130 || z < -75 || z > 125) return; geweest.add(s); plekken.push([x, h + OOG, z]); };
for (const p of standpunten(inhoud.hal, inhoud.groepen)) if (p.pos[2] < 10) bij(p.oog[0], p.oog[2], p.oog[1]);
for (let i = 0; i < plekken.length; i++) for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const [x, y, z] = plekken[i]; if (V.muurAfstand([x, y - OOG + 0.55, z], [dx, 0, dz], 1.35) === Infinity) bij(x + dx, z + dz, y); }
const start = plekken.map((p) => V.vrij(p, p)).filter(Boolean);

const tel = { tikken: 0, 'blijft staan': 0, 'geen vloer aan het eind': 0, 'niet waar de ring stond': 0, 'door een muur': 0, 'dichter dan 11 cm bij een muur, deur of ruit': 0 }, eerste = {};
for (let n = 0; n < +aantal; n++) {
  const p = start[Math.floor(kans() * start.length)], g = kans() * Math.PI * 2, h = -0.75 + kans() * 1.05;
  tikt = kijk(p, [Math.cos(g) * Math.cos(h), Math.sin(h), Math.sin(g) * Math.cos(h)], 60);
  if (!tikt) continue;
  L.pos = [...p]; L.vlucht = null; ring = null; tel.tikken++;
  await L.tik({ clientX: 0, clientY: 0 });
  if (!L.vlucht) { tel['blijft staan']++; continue; }
  let muur = false;
  for (let s = 0; L.vlucht && s < 1200; s++) { const a = L.pos; L.stap(1 / 60); muur ||= doorMuur(a, L.pos, Math.max(L.pos[1] - OOG, V.hoogte(L.pos[0], L.pos[2], L.pos[1] - 0.3))); }
  const e = L.pos, mis = (k) => { tel[k]++; eerste[k] ??= `van ${p.map((x) => x.toFixed(2))} naar ${tikt.map((x) => x.toFixed(2))}, komt uit op ${e.map((x) => x.toFixed(2))}`; };
  if (!(Math.abs(V.hoogte(e[0], e[2], e[1] - 0.6) + OOG - e[1]) < 0.3)) mis('geen vloer aan het eind');
  if (Math.hypot(e[0] - ring[0], e[1] - OOG - ring[1], e[2] - ring[2]) > 0.12) mis('niet waar de ring stond');
  if (muur) mis('door een muur');
  if (V.dichtst(e, 0.35, true)[0] < 0.11) mis('dichter dan 11 cm bij een muur, deur of ruit');
}
console.log(`${start.length} beginplekken`); for (const [k, n] of Object.entries(tel)) console.log(`${String(n).padStart(6)}  ${k}${eerste[k] ? `  (${eerste[k]})` : ''}`);

// De vluchten. Een sprong is een verschil in snelheid van meer dan 1 m/s tussen twee beelden, van 1/60 s. Staat iemand in een ruimte zonder open deur, dan
// is er geen weg, en gaat de vlucht rechtdoor. Vanaf een willekeurige plek mag een bocht krapper zijn, dus daar telt een sprong niet.
let dicht = false; const omweg = V.omweg; V.omweg = function (...a) { const weg = omweg.apply(this, a); dicht ||= !weg; return weg; };
const P = standpunten(inhoud.hal, inhoud.groepen), hoogste = { sprong: 0, draai: 0, reken: 0 };
function vlieg(van, naar) {
  const mis = new Set(); dicht = false; L.zet(van);
  const t = performance.now(); L.ga(naar); hoogste.reken = Math.max(hoogste.reken, performance.now() - t);
  for (let s = 0, was = L.pos, v = [0, 0, 0], yaw = L.yaw; L.vlucht && s < 1200; s++) {
    L.stap(1 / 60);
    const nu = L.pos.map((x, k) => (x - was[k]) * 60), sprong = Math.hypot(...nu.map((x, k) => x - v[k]));
    if (V.muurTussen(was, L.pos)) mis.add('door een muur');
    if (sprong > 1) mis.add('maakt een sprong');
    if (van.naam) { hoogste.sprong = Math.max(hoogste.sprong, sprong); hoogste.draai = Math.max(hoogste.draai, (Math.abs(L.yaw - yaw) * 60 * 180) / Math.PI); }
    was = L.pos; v = nu; yaw = L.yaw;
  }
  if (L.vlucht || Math.hypot(...L.pos.map((x, k) => x - naar.oog[k])) > 0.01) mis.add('komt verkeerd uit');
  return dicht ? ['geen weg'] : [...mis];
}
const soorten = { 'tussen twee standpunten': P.flatMap((a) => P.filter((b) => b !== a).map((b) => [a, b])), 'van een willekeurige plek': Array.from({ length: +vluchten }, () => [{ oog: start[Math.floor(kans() * start.length)], yaw: kans() * 6, pitch: 0, fov: 55 }, P[Math.floor(kans() * P.length)]]) };
let fout = tel['geen vloer aan het eind'] + tel['niet waar de ring stond'];
for (const [soort, ritten] of Object.entries(soorten)) {
  const n = { 'geen weg': 0, 'door een muur': 0, 'maakt een sprong': 0, 'komt verkeerd uit': 0 }, voorbeeld = {};
  for (const [a, b] of ritten) for (const k of vlieg(a, b)) { n[k]++; voorbeeld[k] ??= `${a.naam || a.oog.map((x) => x.toFixed(2))} naar ${b.naam}`; if (a.naam) fout++; }
  console.log(`${String(ritten.length).padStart(6)}  vluchten ${soort}`); for (const [k, q] of Object.entries(n)) console.log(`${String(q).padStart(6)}  ${k}${voorbeeld[k] ? `  (${voorbeeld[k]})` : ''}`);
}
console.log(`tussen de standpunten: sprong hoogstens ${hoogste.sprong.toFixed(2)} m/s per beeld, draaien hoogstens ${hoogste.draai.toFixed(0)} graden per seconde; rekenen bij het vertrek hoogstens ${hoogste.reken.toFixed(0)} ms`);
if (fout) process.exit(1);
