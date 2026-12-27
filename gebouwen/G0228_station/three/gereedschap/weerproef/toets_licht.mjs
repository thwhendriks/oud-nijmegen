// Toetst welke zonnestanden het weerkaatste licht samen vormen (weerlicht.js), los van de videokaart:  node toets_licht.mjs <weer.json> <lib>
import { register } from 'node:module';
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { resolve } from 'node:path';
const [bestand, lib] = process.argv.slice(2);
register('data:text/javascript,' + encodeURIComponent(`const lib = ${JSON.stringify(pathToFileURL(resolve(lib)).href)}; export const resolve = (s, c, n) => (s.startsWith('./lib/') ? { url: lib + s.slice(5), format: 'module', shortCircuit: true } : n(s, c));`));
const { driehoeken, mengsel, opVlak } = await import('../../web/volledig/weerlicht.js'), W = await import('../../web/volledig/weer.js');
const { standen } = JSON.parse(readFileSync(bestand)), P = standen.map((s) => opVlak(s.richting)), D = driehoeken(P);
let fout = 0; const eis = (goed, t) => { console.log(`${goed ? 'goed' : 'FOUT'}  ${t}`); if (!goed) fout++; };
eis(P.every((p, i) => { const m = mengsel(p, P, D); return Math.max(...m.filter(([k]) => k === i).map(([, w]) => w)) > 0.999; }), `op elk van de ${P.length} standen telt alleen die stand (${D.length} driehoeken)`);
// Een sprong blijft even groot als de tijdstap kleiner wordt, een steile overgang (twee standen dicht bij elkaar) niet: dus in stappen van een halve seconde.
let som = 0, sprong = 0, buiten = 0, waar = '', bij = 0, tel = 0; const nodig = new Set();
for (const dag of ['1937-06-21', '1937-05-01', '1937-03-20', '1937-02-06', '1937-12-21']) {
  let vorig = null;
  for (let m = 180; m < 1260; m += 1 / 120) {
    const z = W.hemellichamen(new Date(+new Date(`${dag}T00:00Z`) + m * 6e4)).zon;
    if (z.hoogte < 0) { vorig = null; continue; }
    const q = opVlak(z.richting), rij = mengsel(q, P, D), nu = new Float64Array(P.length); rij.forEach(([i, w]) => { nu[i] += w; nodig.add(i); });
    som = Math.max(som, Math.abs(nu.reduce((a, b) => a + b) - 1)); if (vorig) { const d = Math.max(...nu.map((w, i) => Math.abs(w - vorig[i]))); if (d > sprong) { sprong = d; bij = +new Date(`${dag}T00:00Z`) + m * 6e4; } } vorig = nu; tel++;
    const uit = rij.reduce((a, [i, w]) => [a[0] + P[i][0] * w, a[1] + P[i][1] * w], [0, 0]), l = Math.hypot(...uit), s = l > 1e-9 ? Math.sin(l) / l : 1, terug = [uit[0] * s, Math.cos(l), uit[1] * s];
    const v = (Math.acos(Math.min(1, terug.reduce((a, x, k) => a + x * z.richting[k], 0))) * 180) / Math.PI;
    if (v > buiten) { buiten = v; waar = `${dag}, azimut ${z.azimut.toFixed(0)}, hoogte ${z.hoogte.toFixed(1)}`; }
  }
}
eis(som < 1e-5, `de delen zijn samen altijd 1 (${tel} tijdstippen op vijf dagen)`);
// de grootste verandering, in steeds kleinere stappen: blijft er een sprong over?
const delen = (d) => { const nu = new Float64Array(P.length); mengsel(opVlak(W.hemellichamen(new Date(d)).zon.richting), P, D).forEach(([i, w]) => { nu[i] += w; }); return nu; }, verschil = (a, b) => Math.max(...a.map((w, i) => Math.abs(w - b[i])));
let [a, b] = [bij - 500, bij]; while (b - a > 2) { const m = Math.round((a + b) / 2); if (verschil(delen(a), delen(m)) > verschil(delen(m), delen(b))) b = m; else a = m; }
const rest = verschil(delen(a), delen(b));
eis(rest < sprong / 50, `nergens een sprong: de grootste verandering is ${(sprong * 100).toFixed(2)}% in een halve seconde, en ${(rest * 100).toFixed(4)}% in ${b - a} duizendste`);
eis(buiten < 8, `de zon staat hoogstens ${buiten.toFixed(1)} graad buiten de berekende standen (${waar})`);
console.log(`     gebruikt: ${nodig.size} van de ${P.length} standen`);
process.exit(fout ? 1 : 0);
