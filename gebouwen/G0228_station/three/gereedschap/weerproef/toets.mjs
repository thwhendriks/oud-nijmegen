// Toetst weer.js zonder videokaart:  node toets.mjs <map met lib/ erin>
// De zon wordt vergeleken met een eigen berekening volgens Meeus (Astronomical Algorithms, hoofdstuk 25: "lage nauwkeurigheid", 0,01 graad),
// dus met een andere bron dan suncalc.
import { cpSync, mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HIER = dirname(fileURLToPath(import.meta.url)), T = mkdtempSync(join(tmpdir(), 'weer-'));
writeFileSync(join(T, 'package.json'), '{"type":"module"}');
cpSync(join(HIER, '../../web/volledig/weer.js'), join(T, 'weer.js')); cpSync(join(process.argv[2], 'suncalc.js'), join(T, 'lib/suncalc.js'));
const W = await import(pathToFileURL(join(T, 'weer.js')));
const RAD = Math.PI / 180, mod = (x, n) => ((x % n) + n) % n;
let mis = 0;
const goed = (naam, ok, tekst = '') => { if (!ok) mis++; console.log(`${ok ? 'goed' : 'FOUT'}  ${naam}  ${tekst}`); };

function meeus(d, lat, lon) {
  const JD = d / 864e5 + 2440587.5 + 71 / 86400, t = (JD - 2451545) / 36525, L0 = 280.46646 + 36000.76983 * t + 0.0003032 * t * t, M = (357.52911 + 35999.05029 * t) * RAD;
  const C = (1.914602 - 0.004817 * t) * Math.sin(M) + (0.019993 - 0.000101 * t) * Math.sin(2 * M) + 0.000289 * Math.sin(3 * M), om = (125.04 - 1934.136 * t) * RAD;
  const lam = (L0 + C - 0.00569 - 0.00478 * Math.sin(om)) * RAD, eps = (23.439291 - 0.0130042 * t + 0.00256 * Math.cos(om)) * RAD;
  const ra = Math.atan2(Math.cos(eps) * Math.sin(lam), Math.cos(lam)), dec = Math.asin(Math.sin(eps) * Math.sin(lam)), JDu = d / 864e5 + 2440587.5;
  const st = 280.46061837 + 360.98564736629 * (JDu - 2451545), H = (st + lon) * RAD - ra, f = lat * RAD;
  const h = Math.asin(Math.sin(f) * Math.sin(dec) + Math.cos(f) * Math.cos(dec) * Math.cos(H)) / RAD, az = mod(Math.atan2(Math.sin(H), Math.cos(H) * Math.sin(f) - Math.tan(dec) * Math.cos(f)) / RAD + 180, 360);
  return { azimut: az, hoogte: h + 1.02 / Math.tan((h + 10.3 / (h + 5.11)) * RAD) / 60 };          // straalbreking volgens Saemundsson
}
for (const t of ['2026-06-21T04:00Z', '2026-06-21T11:38Z', '2026-06-21T19:00Z', '1937-03-21T06:30Z', '1937-09-23T17:00Z', '2026-12-21T09:00Z', '2026-12-21T15:00Z', '1937-02-06T10:15Z']) {
  const d = new Date(t), a = W.hemellichamen(d).zon, b = meeus(d, W.PLEK.breedte, W.PLEK.lengte), r = W.richting(b.azimut, b.hoogte), hoek = Math.acos(Math.min(1, r.reduce((s, x, k) => s + x * a.richting[k], 0))) / RAD;
  goed(`zon ${t}`, hoek < 0.5, `azimut ${a.azimut.toFixed(2)}, hoogte ${a.hoogte.toFixed(2)}; verschil ${hoek.toFixed(3)} graad`);
}
const nu = [-0.7745234966278076, 0.32556816935539246, 0.5423271656036377], s = W.stand(nu), terug = W.richting(s.azimut, s.hoogte);
goed('vaste zon heen en terug', nu.every((x, k) => Math.abs(x - terug[k]) < 1e-5), `azimut ${s.azimut.toFixed(1)}, hoogte ${s.hoogte.toFixed(1)}`);
const namen = Object.keys(W.SOORTEN), binnen = (w) => Object.entries(W.GRENS).every(([k, [a, b]]) => w[k] >= a - 1e-9 && w[k] <= b + 1e-9);
goed('alle soorten binnen de grenzen', namen.every((n) => binnen(W.SOORTEN[n])));
let grootst = 0, geldig = true;
for (const a of namen) for (const b of namen) { let w = { ...W.SOORTEN[a] }; for (let i = 0; i < 3600; i++) { const v = w; w = W.stap(w, W.SOORTEN[b], 1 / 60); geldig &&= binnen(w) && Object.values(w).every(Number.isFinite); grootst = Math.max(grootst, ...Object.keys(W.GRENS).map((k) => Math.abs(w[k] - v[k]) / (W.GRENS[k][1] - W.GRENS[k][0]))); } }
goed('elke overgang geldig en zonder sprong', geldig && grootst < 0.005, `grootste stap ${(grootst * 100).toFixed(3)}% van het bereik per beeld`);
console.log(mis ? `${mis} fout` : 'alles goed'); process.exit(mis ? 1 : 0);
