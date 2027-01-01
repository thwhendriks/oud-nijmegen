// node gereedschap/toets_glasgrens.mjs [<map met een oudere web/volledig>]: de grens op het aantal spiegelvlakken, zonder model of videokaart.
//
// Speelt ritten na langs een plein vol gevels en kijkt bij elk beeld naar de planner (rondkijk.js). Met een oudere versie erbij loopt die
// in dezelfde rit mee, met dezelfde klok: op Automatisch moeten beide tot op het laatste cijfer hetzelfde doen.
import assert from 'node:assert/strict';
import { resolve } from 'node:path';
import { pathToFileURL } from 'node:url';
import { Rondkijk, glasCamera } from '../web/volledig/rondkijk.js';
import { STANDEN, telGlas, telGroepen, waarom, zetGrens } from '../web/volledig/glasgrens.js';
import { VERSCHUIVING, zetRegel } from '../web/volledig/glasverdeling.js';
import { SPIEGELS } from '../web/volledig/shaders.js';
import { keer, kijk, perspectief } from '../web/volledig/wiskunde.js';

const verhouding = 16 / 9, echteKlok = performance.now.bind(performance);
let klok = 0;
performance.now = () => klok;

// ---------------------------------------------------------------- een plein met gevels: elke ruit twee driehoeken
function ruit([x, y, z], yaw, breed = 1.6, hoog = 2) {
  const n = [Math.sin(yaw), 0, Math.cos(yaw)], langs = [n[2], 0, -n[0]], op = (u, v) => [x + langs[0] * u, y + v, z + langs[2] * u];
  const hoeken = [op(-breed / 2, -hoog / 2), op(breed / 2, -hoog / 2), op(breed / 2, hoog / 2), op(-breed / 2, hoog / 2)];
  return [[0, 1, 2], [2, 3, 0]].map((d) => {
    const punten = d.map((i) => hoeken[i]), p = [0, 1, 2].map((k) => (punten[0][k] + punten[1][k] + punten[2][k]) / 3);
    return { p, punten, nx: n[0], ny: 0, nz: n[2], hoek: Math.round(Math.atan2(n[0], n[2]) * 1000 / Math.PI), opp: breed * hoog / 2, d: n[0] * p[0] + n[2] * p[2] };
  });
}
function plein() {
  const uit = [];
  for (let i = 0; i < 9; i++) uit.push(...ruit([-16 + i * 4, 2, -12 - (i % 3) * 0.9], 0));                       // drie dieptes in één gevel
  for (let i = 0; i < 5; i++) uit.push(...ruit([-20, 2, -8 + i * 4], Math.PI / 2), ...ruit([20 + (i % 2), 2, -8 + i * 4], -Math.PI / 2));
  for (let i = 0; i < 4; i++) uit.push(...ruit([-9 + i * 6, 2, 18], Math.PI), ...ruit([-9 + i * 6, 2, 17.4], Math.PI, 0.9));     // een portaal 60 cm voor de ruiten
  uit.push(...ruit([6, 2, 5], 2.2), ...ruit([-7, 2, 4], -2.5));
  return uit;
}
/** Een hoekje met precies drie vlakken: een portaal 60 cm voor een ruit, en één ruit dwars erop. Van dichtbij krijgt elk zijn eigen opname, van verder weg delen
 *  de eerste twee er een. De opname die dan over is mag blijven zolang er plek is. */
const hoekje = () => [...ruit([0, 2, 0], 0, 3), ...ruit([2.2, 2, -0.6], 0, 2), ...ruit([-4, 2, -2], Math.PI / 2, 3)];
function* heenEnWeer() {
  yield { oog: [0, 2, 1.5], yaw: 0.2, meteen: true };
  for (let i = 0; i < 300; i++) yield { oog: [0, 2, 5 - 3.6 * Math.cos(i / 40)], yaw: 0.2 + 0.2 * Math.sin(i / 23), weg: i % 47 > 38 };       // weg: de peiling mist het glas even
}
function kijker(Klasse, glas, N) {
  const motor = { nr: 0, uit: [1280, 720], keus: { trek: [0, 0, 6], plekB: [1], telB: [1], lijst: [0] }, glasBlokken: new Map([[0, glas]]), stof: [{ scherp: true }],
    meting: { gpu: 8, venster: 9, delen: {} }, weerlicht: {}, planten: {}, dek: { v: [], m: [] }, model: { zelf: [0], bol: [0, 2, 0, 60], groep: [0], verborgen: [false] },
    perRadBij: (fov) => 360 / Math.tan(fov * Math.PI / 360) };
  const rond = Object.assign(new Klasse(), { motor, N, beelden: [], wanneer: 0, vorige: klok, nr: 0, gegevens: new Float32Array(SPIEGELS * 40),
    // Zonder videokaart: alleen wat teken() over de opname vastlegt.
    teken(z, b, nu, licht, druk, duur, ruim, laag) {
      this.bezig = true; this.nr++;
      const cam = glasCamera(z, b.vlak, verhouding, 0, 0, ruim), wissel = !!b.nu;
      Object.assign(b, { ruim, krap: false, laag, vorigeLaag: b.laag, oud: wissel ? b.nu : cam.vp, nu: cam.vp, op: nu, begin: motor.nr, vorigOog: b.oog, duur: wissel ? (z.stil ? 110 : duur) : 0,
        oog: [...z.oog], yaw: z.yaw, pitch: z.pitch, fov: z.fov, rol: 0, schuif: [0, 0], licht, aantal: b.mee ? b.aantal + 1 : 1 });
    } });
  motor.rond = rond;
  return { motor, rond };
}
const LICHT = { zon: [0.4, 0.8, 0.45], hemelVlak: [1, 1, 1], hemelDeel: [1, 1, 1], zonKleur: [1, 1, 1], zonDeel: 1 };
/** Eén beeld voor een of meer kijkers, met dezelfde klok. */
function beeld(kijkers, { oog, yaw, pitch = 0, stil = false, meteen = false, weg = false, ms = 1000 / 60, gpu = 9 }) {
  klok += ms;
  const z = { oog, yaw, pitch, rol: 0, fov: 58, schaal: 1, schaduwKaart: -1, licht: LICHT, stil, meteen }, vp = keer(perspectief(58, verhouding, 0.08), kijk(oog, yaw, pitch));
  for (const { motor, rond } of kijkers) { motor.nr++; motor.meting.gpu = gpu - 1; motor.meting.venster = gpu; motor.keus.trek = weg ? [] : [0, 0, 6]; rond.stap(z, vp, motor.perRadBij(58)); }
}
/** Ritten die alle takken van de planner raken: staan, draaien, lopen, rennen onder druk, terugdraaien en springen. */
function* rit() {
  const sta = (oog, yaw, n) => Array.from({ length: n }, () => ({ oog, yaw, stil: true }));
  yield { oog: [0, 2, 0], yaw: 0, meteen: true }; yield* sta([0, 2, 0], 0, 40);
  for (let i = 0; i < 150; i++) yield { oog: [0, 2, 0], yaw: i * 0.021 };                                            // eens rond
  yield* sta([0, 2, 0], 3.15, 30);
  for (let i = 0; i < 160; i++) yield { oog: [-9 + i * 0.11, 2, -2 + 2 * Math.sin(i / 25)], yaw: 0.5 * Math.sin(i / 30) };      // lopen langs de gevel
  for (let i = 0; i < 90; i++) yield { oog: [8.5 - i * 0.24, 2, -3], yaw: 1.4 - i * 0.01, gpu: 17, ms: 24 };            // rennen, met een volle videokaart
  for (let i = 0; i < 90; i++) yield { oog: [-13 + i * 0.02, 2, 6], yaw: Math.PI + 0.9 * Math.sin(i / 11), pitch: 0.1 };   // snel heen en weer voor het portaal
  yield { oog: [3, 2, 12], yaw: Math.PI, meteen: true }; yield* sta([3, 2, 12], Math.PI, 40);
  for (let i = 0; i < 70; i++) yield { oog: [3, 2, 12 + i * 0.05], yaw: Math.PI, pitch: -0.03 };                       // recht op de ruit af
}

// ---------------------------------------------------------------- de grens wordt nooit overschreden, en nul betekent nul
// Ook met de verdeling op verschuiving (glasverdeling.js): die kiest andere vlakken, maar nooit meer.
const gezien = {};
for (const regel of [null, VERSCHUIVING]) for (const N of [512, 768]) for (const [keuze] of STANDEN) {
  const k = kijker(Rondkijk, plein(), N); zetGrens(k.motor, keuze); k.motor.glasregel = regel;
  let meest = 0, doelen = new Set();
  for (const z of rit()) {
    const voor = k.rond.nr;
    beeld([k], z);
    const t = telGlas(k.rond), vol = k.rond.beelden.filter((b) => b.nu && k.rond.gegevens[b.i * 40 + 5] > 0 && !b.gaat).length;
    assert.ok(k.rond.nr - voor <= 1, 'hoogstens één opname per beeld');
    assert.equal(t.actief + t.klaar, vol);
    assert.ok(t.actief + t.klaar <= t.doel, `${t.actief} + ${t.klaar} boven ${t.doel}`);
    if (keuze !== null) assert.equal(t.doel, keuze);
    assert.ok(k.rond.beelden.length <= SPIEGELS && k.rond.gegevens.every(Number.isFinite));
    meest = Math.max(meest, t.actief); doelen.add(t.doel);
  }
  if (keuze === 0) { assert.equal(k.rond.nr, 0); assert.ok(k.rond.gegevens.every((x) => x === 0)); } else if (keuze !== null) assert.equal(meest, keuze, 'op dit plein is de grens te halen');
  else assert.deepEqual([...doelen].sort(), N === 512 ? [2, 3] : [2, 3, 4]);
  if (!regel) gezien[`${N} ${keuze}`] = k.rond.nr;
}

// In het hoekje blijft de opname van de ruit achter het portaal staan zolang er plek is, en maakt hij plaats bij een kleinere grens.
for (const regel of [null, VERSCHUIVING]) for (const [keuze, samen] of [[3, 3], [2, 2], [1, 1]]) {
  const k = kijker(Rondkijk, hoekje(), 768); zetGrens(k.motor, keuze); k.motor.glasregel = regel;
  let meest = 0;
  for (const z of heenEnWeer()) { beeld([k], z); const t = telGlas(k.rond); assert.ok(t.actief + t.klaar <= keuze); meest = Math.max(meest, t.actief); }
  assert.equal(meest, samen);
}

// ---------------------------------------------------------------- wisselen tijdens het kijken: meer en minder, en terug naar Automatisch
{
  const k = kijker(Rondkijk, plein(), 512), plek = { oog: [0, 2, 0], yaw: 0.3, stil: true }, n = (x) => { for (let i = 0; i < x; i++) beeld([k], plek); return telGlas(k.rond); };
  beeld([k], { ...plek, meteen: true });
  assert.ok(n(60).actief <= 3);
  zetGrens(k.motor, 4); assert.ok(n(60).doel === 4);
  zetGrens(k.motor, 1); const meteen = n(1);
  assert.ok(meteen.actief + meteen.klaar <= 1 && meteen.overgang >= 1, 'wat te veel is vloeit uit en heet overgang');
  assert.deepEqual([n(40).overgang, k.rond.beelden.length], [0, 1]);
  zetGrens(k.motor, 0); n(40); const stil = k.rond.nr;
  assert.equal(k.rond.beelden.length, 0); n(120); assert.equal(k.rond.nr, stil, 'bij nul komt er geen opname meer bij');
  zetGrens(k.motor, null); assert.equal(n(60).doel, 3); assert.ok(k.rond.beelden.length > 0);
  zetGrens(k.motor, 9); assert.equal(k.motor.glasgrens, SPIEGELS);
}

// ---------------------------------------------------------------- van de nieuwe verdeling terug naar die van nu: daar blijft niets van hangen
for (const [plek, route] of [[plein, rit], [hoekje, heenEnWeer]]) {
  const nu = kijker(Rondkijk, plek(), 768), terug = kijker(Rondkijk, plek(), 768); let anders = 0;
  for (const [i, z] of [...route()].entries()) {
    if (i % 100 === 20) zetRegel(terug.motor, VERSCHUIVING);
    if (i % 100 === 60) { for (const k of [nu, terug]) zetRegel(k.motor, null); terug.rond.wanneer = nu.rond.wanneer; }          // alleen het tempo van de opnamen liep door
    beeld([nu, terug], z);
    if (terug.motor.glasregel) anders += nu.rond.beelden.map((b) => b.sleutel).join() !== terug.rond.beelden.map((b) => b.sleutel).join(); else if (i > 60) assert.deepEqual(terug.rond.gegevens, nu.rond.gegevens);
  }
  assert.ok(anders > 20, 'de nieuwe verdeling koos hier echt iets anders');
}

// ---------------------------------------------------------------- tellen en uitleggen
{
  const vlak = (d, marge = 0.6) => ({ sleutel: `v${d}`, vlak: [0, 0, 1, d], marge });
  assert.equal(telGroepen([vlak(0), vlak(-0.5), vlak(-9)]), 2);           // twee rijen op een halve meter delen een opname
  assert.equal(telGroepen(), 0); assert.equal(telGroepen([{ ...vlak(0), pixels: 900 }, { ...vlak(-9), pixels: 20 }], 500), 1);
  const t = { actief: 2, overgang: 0, klaar: 0, nieuw: 0, doel: 4, beschikbaar: 2 };
  assert.match(waarom(t), /hier zijn 2 vlakken in beeld/); assert.equal(waarom({ ...t, doel: 2 }), '');
  assert.match(waarom({ ...t, beschikbaar: 1, actief: 1 }), /hier is 1 vlak in beeld/); assert.match(waarom({ ...t, beschikbaar: 0, actief: 0 }), /geen spiegelend glas/);
  assert.match(waarom({ ...t, beschikbaar: 7, klaar: 2 }), /2 plekken houden een ruit opzij klaar/); assert.match(waarom(t, 6), /plek voor 4 vlakken/);
  assert.equal(telGlas(undefined).actief, 0);
}

// ---------------------------------------------------------------- Automatisch is gelijk aan de oudere versie
let gelijk = '';
if (process.argv[2]) {
  const oud = await import(pathToFileURL(resolve(process.argv[2], 'rondkijk.js')).href);
  let beelden = 0;
  for (const [plek, route] of [[plein, rit], [hoekje, heenEnWeer]]) for (const N of [512, 768]) {
    const a = kijker(oud.Rondkijk, plek(), N), b = kijker(Rondkijk, plek(), N); zetGrens(b.motor, null);
    for (let ronde = 0; ronde < 3; ronde++) for (const z of route()) {
      beeld([a, b], z); beelden++;
      assert.deepEqual(b.rond.gegevens, a.rond.gegevens);
      assert.deepEqual(b.rond.beelden.map((x) => [x.sleutel, x.i, x.laag, x.deel, x.sterk]), a.rond.beelden.map((x) => [x.sleutel, x.i, x.laag, x.deel, x.sterk]));
      assert.equal(b.rond.nr, a.rond.nr);
    }
    // ook nadat iemand aan de grens heeft gezeten: na een sprong is er niets meer van te merken
    for (const g of [0, 4, 1]) { zetGrens(b.motor, g); for (let i = 0; i < 30; i++) beeld([b], { oog: [0, 2, 0], yaw: 0.02 * i }); }
    zetGrens(b.motor, null);
    const na = [kijker(oud.Rondkijk, plek(), N), b]; na[0].motor.nr = b.motor.nr; for (const w of ['vaart', 'pas', 'kosten', 'belasting', 'druk', 'krapTot', 'dwarsTot', 'wanneer', 'levend']) na[0].rond[w] = b.rond[w];
    for (const z of route()) { beeld(na, z); assert.deepEqual(b.rond.gegevens, na[0].rond.gegevens); }
  }
  gelijk = ` Automatisch gaf ${beelden} beelden lang exact dezelfde gegevens als ${process.argv[2]}.`;
}
performance.now = echteKlok;
console.log(`Goed: grens 0 tot en met ${SPIEGELS} op beide profielen, wisselen, tellen en uitleg. Opnamen per rit: ${Object.entries(gezien).map(([k, n]) => `${k}: ${n}`).join(', ')}.${gelijk}`);
