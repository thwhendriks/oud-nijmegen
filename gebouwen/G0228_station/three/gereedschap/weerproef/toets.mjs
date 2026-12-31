// Toetst weer.js zonder videokaart:  node toets.mjs <map met lib/ erin> [<map met weer.json en weer_dak.bin>]
// De zon wordt vergeleken met een eigen berekening volgens Meeus (Astronomical Algorithms, hoofdstuk 25: "lage nauwkeurigheid", 0,01 graad),
// dus met een andere bron dan suncalc.
import { spawnSync } from 'node:child_process';
import { cpSync, mkdtempSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { inflateRawSync } from 'node:zlib';

const HIER = dirname(fileURLToPath(import.meta.url)), T = mkdtempSync(join(tmpdir(), 'weer-'));
writeFileSync(join(T, 'package.json'), '{"type":"module"}');
cpSync(join(HIER, '../../web/volledig/weer.js'), join(T, 'weer.js')); for (const f of ['suncalc.js', 'webgpu-sky-atmosphere.module.min.js']) cpSync(join(process.argv[2], f), join(T, 'lib', f));
const W = await import(pathToFileURL(join(T, 'weer.js')));
const RAD = Math.PI / 180, mod = (x, n) => ((x % n) + n) % n;
let mis = 0;
const goed = (naam, ok, tekst = '') => { if (!ok) mis++; console.log(`${ok ? 'goed' : 'FOUT'}  ${naam}  ${tekst}`); };

// Is elk bestand van de kijker geldige JavaScript? Via stdin en als module: `node --check bestand.js` keurt een kapotte module zonder package.json goed.
const WEB = join(HIER, '../../web/volledig');
for (const f of readdirSync(WEB).filter((n) => n.endsWith('.js'))) {
  const r = spawnSync(process.execPath, ['--input-type=module', '--check', '-'], { input: readFileSync(join(WEB, f)), encoding: 'utf8' });
  if (r.status !== 0) goed(`${f} is geldige JavaScript`, false, r.stderr.split('\n').find((x) => x.includes('Error')) || `node stopt met ${r.status}`);
}
goed('de bestanden van de kijker zijn nagelezen', true, `${readdirSync(WEB).filter((n) => n.endsWith('.js')).length} stuks`);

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
// water op straat
const loop = (w, weer, zon, sec, dt = 1 / 60) => { const rij = [w]; for (let t = 0; t < sec; t += dt) rij.push(W.water(rij.at(-1), weer, zon, dt)); return rij; }, S = W.SOORTEN;
const tot = (w) => w.laag + w.plas, klopt = (rij) => rij.every((w) => w.laag >= 0 && w.laag <= W.WATER.laag + 1e-9 && w.plas >= 0 && w.plas <= W.WATER.plas + 1e-9);
const leeg = { laag: 0, plas: 0 }, bui = loop(leeg, S.regen, 0, 60), nat = bui.at(-1), droog = loop(nat, S.licht, 0.5, 900), nacht = loop(nat, S.licht, 0, 3600);
const tijdTot = (rij, eis) => { const i = rij.findIndex(eis); return i < 0 ? Infinity : i / 60; };
goed('water blijft binnen de grenzen', [bui, droog, nacht].every(klopt), `na een minuut regen ${nat.laag.toFixed(2)} mm op de stenen en ${nat.plas.toFixed(2)} mm in de kuilen`);
goed('er komt niet meer water bij dan er valt', bui.every((w, i) => i === 0 || tot(w) - tot(bui[i - 1]) <= (S.regen.regen * W.WATER.haast) / 3600 / 60 + 1e-9));
goed('zonder regen wordt het nooit natter', droog.every((w, i) => i === 0 || (w.laag <= droog[i - 1].laag && w.plas <= droog[i - 1].plas)));
const tSteen = tijdTot(droog, (w) => w.laag === 0), tPlas = tijdTot(droog, (w) => w.plas === 0), tNacht = tijdTot(nacht, (w) => w.plas === 0);
goed('stenen drogen eerder dan plassen, en in de zon sneller dan bij nacht', tSteen < tPlas && tPlas < tNacht, `stenen ${tSteen.toFixed(0)} s, plassen ${tPlas.toFixed(0)} s, bij nacht ${tNacht.toFixed(0)} s`);
const grof = loop(leeg, S.regen, 0, 60, 0.5).at(-1);
goed('trage beelden geven hetzelfde water', Math.abs(tot(grof) - tot(nat)) < 0.05, `verschil ${Math.abs(tot(grof) - tot(nat)).toFixed(3)} mm`);
let sprong = 0, vorig = null, ok = true, weer = { ...S.helder }, w = { laag: 0, plas: 0 };
for (const n of ['regen', 'opklaring', 'mist', 'regen', 'helder']) for (let i = 0; i < 3600; i++) { weer = W.stap(weer, S[n], 1 / 60); w = W.water(w, weer, 0.4, 1 / 60); const x = W.natheid(w, weer); ok &&= Object.values(x).every((v) => v >= 0 && v <= 1); if (vorig) sprong = Math.max(sprong, Math.abs(x.stenen - vorig.stenen), Math.abs(x.plassen - vorig.plassen)); vorig = x; }
goed('natheid tussen 0 en 1, zonder sprong', ok && sprong < 0.01, `grootste stap ${(sprong * 100).toFixed(2)}% per beeld`);
// één wind: op straat overal uit dezelfde hoek, en op wolkenhoogte harder en met de klok mee gedraaid
const eerste = W.wind(S.licht).grond, hoek = eerste.map((v) => v / Math.hypot(...eerste));
for (const n of namen) {
  const { grond: g, hoog: h } = W.wind(S[n]), vg = Math.hypot(...g), vh = Math.hypot(...h), kruis = (g[0] * h[1] - g[1] * h[0]) / (vg * vh);
  goed(`wind bij ${n}`, Math.abs(vg - S[n].wind) < 1e-9 && Math.hypot(g[0] / vg - hoek[0], g[1] / vg - hoek[1]) < 1e-6 && vh > vg && kruis > 0, `straat ${vg.toFixed(1)} m/s, wolken ${vh.toFixed(1)} m/s, ${(Math.asin(kruis) / RAD).toFixed(0)} graden verder`);
}
// de kleur van de laagstaande zon, tegen een berekening met 48 golflengten (LOGBOEK_THREE.md, 27 december 2026): rood gedeeld door groen
const { makeEarthAtmosphere } = await import(pathToFileURL(join(T, 'lib/webgpu-sky-atmosphere.module.min.js'))), aarde = W.dampkring(makeEarthAtmosphere(), 1);
for (const [hoogte, moet] of [[40, 1.07], [18, 1.15], [6, 1.53], [3, 2.11]]) { const [r, g] = W.doorDampkring(aarde, hoogte); goed(`kleur van de zon op ${hoogte} graden`, Math.abs(r / g / moet - 1) < 0.08, `rood/groen ${(r / g).toFixed(2)}, spectrum ${moet}`); }
// Safari op een iPhone kan niet met override overweg. Alle programma's van de dampkring moeten dus zonder: hier met een nagemaakte videokaart
{
  Object.assign(globalThis, { GPUBufferUsage: {}, GPUTextureUsage: {}, GPUShaderStage: {} });
  const { zonderOverrides } = await import(pathToFileURL(join(WEB, 'vast.js'))), { SkyAtmosphereLutRenderer } = await import(pathToFileURL(join(T, 'lib/webgpu-sky-atmosphere.module.min.js'))), gebouwd = [];
  const ding = (q = {}) => ({ ...q, createView: () => ({}), destroy() {} }), kaart = new Proxy({ features: new Set(), limits: {}, queue: { writeBuffer() {} }, createShaderModule: (q) => q, createComputePipelineAsync: async (q) => { gebouwd.push(q.compute); return {}; } }, { get: (o, k) => (k in o ? o[k] : k === 'then' ? undefined : ding) });
  const bouw = readFileSync(join(WEB, 'lucht.js'), 'utf8').match(/SkyAtmosphereLutRenderer\.createAsync\(zonderOverrides\(device\), \{ atmosphere: x\.basis, (.*) \}\);/)?.[1];
  await SkyAtmosphereLutRenderer.createAsync(zonderOverrides(kaart), { atmosphere: makeEarthAtmosphere(), ...new Function(`return { ${bouw} }`)() }).catch((e) => console.log(e.message));
  const tekst = gebouwd.map((c) => c.module.code).join('\n'), waarde = (n) => tekst.match(new RegExp(`const ${n}: \\w+ = ([^;]+);`))?.[1];
  goed('geen override meer in de programma\'s van de dampkring', gebouwd.length === 4 && !/\boverride\b/.test(tekst) && gebouwd.every((c) => !c.constants), `${gebouwd.length} programma's`);
  goed('de vaste getallen kloppen', waarde('SKY_VIEW_LUT_RES_X') === '256.0' && waarde('IS_Y_UP') === 'true' && waarde('USE_MOON') === 'false' && waarde('SAMPLE_COUNT') === '40' && Math.abs(waarde('HG_DRAINE_G_HG') - Math.exp(-(0.0990567 / (3.4 - 1.67154)))) < 1e-6, `druppel ${waarde('HG_DRAINE_G_HG')}`);
}
goed('een lage zon komt niet onder een gesloten dek', ['regen', 'zwaar'].every((n) => W.onderDek(S[n].dek, 1.4) < 0.2) && ['helder', 'licht', 'opklaring'].every((n) => W.onderDek(S[n].dek, 1.4) === 1) && namen.every((n) => W.onderDek(S[n].dek, 12) === 1), `mist ${W.onderDek(S.mist.dek, 1.4).toFixed(2)}`);
// De sterrenhemel (sterren.js). Zon en maan door dezelfde draaiing moeten uitkomen waar suncalc ze ziet, op de straalbreking na: dat zijn twee losse berekeningen. De Poolster staat
// op de breedtegraad van Nijmegen in het noorden, en op 6 februari 1937 om 21.00 uur (UTC) staat Orion in het zuidwesten.
{
  for (const f of ['reflecties.js', 'contactkaart.js', 'contact.js', 'shaders.js', 'wiskunde.js', 'sterren.js', 'sterren_data.js']) cpSync(join(WEB, f), join(T, f));
  cpSync(join(process.argv[2], 'astronomy.browser.min.js'), join(T, 'lib/astronomy.browser.min.js'));
  await import(pathToFileURL(join(T, 'lib/astronomy.browser.min.js')));
  const A = globalThis.Astronomy, { draaiing, planeten, sterKleur } = await import(pathToFileURL(join(T, 'sterren.js'))), { STERREN, MELKWEG } = await import(pathToFileURL(join(T, 'sterren_data.js')));
  const naar = (R, v) => [0, 1, 2].map((k) => R[0][k] * v[0] + R[1][k] * v[1] + R[2][k] * v[2]), hoekMet = (a, b) => Math.acos(Math.min(1, (a[0] * b[0] + a[1] * b[1] + a[2] * b[2]) / Math.hypot(...a) / Math.hypot(...b))) / RAD, bol = (ra, dec) => [Math.cos(dec * RAD) * Math.cos(ra * RAD), Math.cos(dec * RAD) * Math.sin(ra * RAD), Math.sin(dec * RAD)];
  for (const t of ['1937-02-06T10:15Z', '1937-06-21T03:00Z', '2026-12-28T20:00Z']) for (const [n, wie] of [['Sun', 'zon'], ['Moon', 'maan']]) {
    const d = new Date(t), v = A.GeoVector(n, A.MakeTime(d), true), l = Math.hypot(v.x, v.y, v.z), af = hoekMet(naar(draaiing(A, d), [v.x / l, v.y / l, v.z / l]), W.hemellichamen(d)[wie].richting);
    goed(`hemelbol: ${wie} ${t}`, af < (wie === 'zon' ? 0.6 : 1.1), `verschil met suncalc ${af.toFixed(2)} graad`);        // de maan staat vanaf het middelpunt van de aarde tot een graad anders
  }
  const R = draaiing(A, new Date('1937-02-06T21:00Z')), pool = W.stand(naar(R, bol(37.95, 89.264))), orion = W.stand(naar(R, bol(88.79, 7.407)));
  goed('de Poolster staat in het noorden', Math.abs(pool.hoogte - W.PLEK.breedte) < 1.2 && Math.min(pool.azimut, 360 - pool.azimut) < 2.5, `azimut ${pool.azimut.toFixed(1)}, hoogte ${pool.hoogte.toFixed(1)}`);
  goed('Betelgeuze staat waar hij hoort', orion.azimut > 180 && orion.azimut < 210 && orion.hoogte > 40 && orion.hoogte < 47, `azimut ${orion.azimut.toFixed(1)}, hoogte ${orion.hoogte.toFixed(1)}`);
  const d = Buffer.from(STERREN, 'base64'), aantal = d.length / 8, lang = Array.from({ length: aantal }, (_, i) => Math.hypot(d.readInt16LE(i * 8), d.readInt16LE(i * 8 + 2), d.readInt16LE(i * 8 + 4)) / 32767);
  const sirius = [0, 2, 4].map((k) => d.readInt16LE(k) / 32767);
  goed('de sterren zijn heel', Number.isInteger(aantal) && aantal > 3500 && lang.every((l) => Math.abs(l - 1) < 1e-3) && hoekMet(sirius, bol(101.287, -16.716)) < 0.05, `${aantal} sterren, de helderste is Sirius`);
  goed('de Melkweg is heel', Buffer.from(MELKWEG.data, 'base64').length === MELKWEG.breed * MELKWEG.hoog);
  const venus = planeten(A, new Date('1937-02-06T18:00Z'))[1]; goed('Venus is avondster in februari 1937', venus[1] < -4 && venus[1] > -5, `helderheid ${venus[1].toFixed(1)}`);
  const [rood, blauw] = [sterKleur(1.6), sterKleur(-0.2)]; goed('rode sterren zijn rood en blauwe blauw', rood[0] > rood[2] && blauw[2] > blauw[0] && [...rood, ...blauw].every((k) => k > 0 && k < 3));
}
if (process.argv[3]) {
  // de dakkaart: waar valt regen?
  const { dak, lampen } = JSON.parse(readFileSync(join(process.argv[3], 'weer.json'))), kaart = inflateRawSync(readFileSync(join(process.argv[3], 'weer_dak.bin')));
  const hoogte = (x, z) => dak.hoek[1] + dak.stap * kaart[Math.floor((z - dak.hoek[2]) / dak.cel) * dak.maat[0] + Math.floor((x - dak.hoek[0]) / dak.cel)];
  goed('dakkaart heeft de goede maat', kaart.length === dak.maat[0] * dak.maat[1]);
  for (const [naam, x, z, laagst, hoogst] of [['plein', 0, 30, -1, 0.5], ['luifel', 0, 2.5, 4, 8], ['hal', 0, -8, 15, 30], ['hoge kap', 0, -22, 7, 13]]) goed(`dak boven ${naam}`, hoogte(x, z) >= laagst && hoogte(x, z) <= hoogst, `${hoogte(x, z).toFixed(1)} m`);
  goed('lampbollen hangen op masthoogte', lampen.bollen.length > 0 && lampen.bollen.every(([, y, , r]) => y > 3 && y < 14 && r > 0.05 && r < 0.4), `${lampen.bollen.length} bollen`);
}
console.log(mis ? `${mis} fout` : 'alles goed'); process.exit(mis ? 1 : 0);
