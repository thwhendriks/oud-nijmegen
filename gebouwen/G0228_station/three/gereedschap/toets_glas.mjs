// node gereedschap/toets_glas.mjs — alleen meetkunde en keuzes, zonder model of videokaart.
import assert from 'node:assert/strict';
import { glasBlok, glasCamera, glasVoor, Rondkijk } from '../web/volledig/rondkijk.js';
import { Ruimten } from '../web/volledig/ruimten.js';
import { LAGEN, PEIL, RUIMTEN, SPIEGELS } from '../web/volledig/shaders.js';
import { inprod, keer, keerPunt, kijk, min, perspectief, plus } from '../web/volledig/wiskunde.js';

function gelijk(a, b) { assert.ok(Math.abs(a - b) < 1e-8, a + ' tegenover ' + b); }
const verhouding = 16 / 9;
for (const yaw of [0, Math.PI, Math.PI / 2, -Math.PI / 2, 0.81]) {
  const n = [Math.sin(yaw), 0, Math.cos(yaw)], d = 3.75, vlak = [...n, d];
  const p = plus([0, 2, 0], n, d), oog = plus(p, n, 4);
  const z = { oog, yaw: yaw + 0.12, pitch: 0.14, rol: 0.04, fov: 63, schuif: [-0.12, 0.05] };
  const echt = keer(perspectief(z.fov, verhouding, 0.08, z.schuif), kijk(oog, z.yaw, z.pitch, z.rol));
  const cam = glasCamera(z, vlak, verhouding, 0.001, -0.003);
  gelijk(inprod(n, cam.oog), d - 4);
  for (const afstand of [0.01, 0.05, 2.5, 65]) {
    const punt = plus(plus(p, [n[2], 0.6, -n[0]], 0.55), n, afstand);
    // Het reële punt in de spiegelcamera valt op het spiegelpunt in het gewone beeld.
    const spiegel = keerPunt(echt, plus(punt, n, -2 * afstand)), beeld = keerPunt(cam.vp, punt);
    gelijk(beeld[0] * -1.18, spiegel[0]); gelijk(beeld[1] * 1.18, spiegel[1]); gelijk(beeld[3], spiegel[3]);
    const [x, y, diepte, w] = keerPunt(cam.schud, punt);
    assert.equal(diepte <= w && diepte > 0, afstand >= 0.045);
    const [a, b, c, k, f] = cam.diepte;
    gelijk((a * x / w + b * y / w + c - (1 - diepte / w) * k) * f, 1 / w);

    // Na een stap opzij wijst de nieuwe straal nog naar dezelfde plek in de oude opname.
    const ruit = plus(p, [n[2], 0, -n[0]], 0.18);
    const start = keerPunt(cam.vp, ruit), straal = keerPunt(cam.vp, min(punt, ruit), 0);
    for (const i of [0, 1]) {
      const ver = straal[i] / straal[3];
      gelijk(ver + (start[i] - ver * start[3]) / w, beeld[i] / w);
    }
  }
}

// Twee driehoeken vormen samen één ruit. De indices volgen na de gepakte punten.
const data = new ArrayBuffer(40);
new Uint32Array(data).set([0, 0, 2, 0, 2 + (2 << 16), 0, 2 << 16, 0]);
new Uint8Array(data, 32).set([0, 1, 2, 2, 3, 0]);
const blok = glasBlok({ groepen: [{ stap: [1, 1, 1], woorden: 2 }], groep: [0], hoek: [8], punt: [0], np: [3], nd: [1], o: [-1, -1, 0] }, 0, data);
assert.equal(blok.length, 2);
const motor = { keus: { trek: [0, 0, 6], plekB: [1], telB: [1], lijst: [0] }, glasBlokken: new Map([[0, blok]]), stof: [{ scherp: true }], meting: { gpu: 10 }, nr: 1 };
const oog = [0, 0, 4], kijkVan = (o, y) => keer(perspectief(60, verhouding, 0.08), kijk(o, y, 0)), vp = kijkVan(oog, 0);
const voor = glasVoor(motor, oog, vp, 600);
assert.equal(voor.length, 1); gelijk(voor[0].pixels, 90000);
const achter = [0, 0, -4], terug = kijkVan(achter, Math.PI);
assert.equal(glasVoor(motor, achter, terug, 600)[0].vlak[2], -1);
motor.stof[0].dikte = true;
assert.equal(glasVoor(motor, achter, terug, 600).length, 0);
const diep = new Float32Array(PEIL[0] * PEIL[1]).fill(0.08 / 2);
assert.equal(glasVoor(motor, oog, vp, 600, { vp, diep, nabij: 0.08 }).length, 0);
assert.equal(glasVoor(motor, oog, vp, 600, { vp, diep: diep.fill(0), nabij: 0.08 }).length, 1);

// Tien vlakken in beeld. Nooit meer dan één opname per stap en geen
// herhaling bij onveranderde camera en vast licht.
motor.glasBlokken.set(0, Array.from({ length: 10 }, (_, i) => ({ ...blok[0], d: -0.2 * i, p: [0, 0, -0.2 * i] })));
let opnamen = 0;
const rond = Object.assign(new Rondkijk(), { motor, N: 768, beelden: [], wanneer: 0, vorige: performance.now(), gegevens: new Float32Array(SPIEGELS * 40),
  teken(z, b, nu, licht) {
    opnamen++;
    Object.assign(b, { nu: vp, oud: vp, op: nu, licht, oog: [...z.oog], yaw: 0, pitch: 0, rol: 0, fov: 60, schuif: [0, 0] });
  },
});
const z = { oog, yaw: 0, pitch: 0, fov: 60, schaal: 1, schaduwKaart: -1, licht: { zon: [0, 1, 0], hemelVlak: [1, 1, 1], hemelDeel: [1, 1, 1], zonKleur: [1, 1, 1], zonDeel: 0 } };
for (; motor.nr <= 40; motor.nr++) {
  const was = opnamen;
  rond.stap(z, vp, 600);
  assert.ok(opnamen - was <= 1);
  assert.ok(rond.gegevens.every(Number.isFinite));
}
assert.equal(opnamen, SPIEGELS);
assert.equal(rond.beelden.length, SPIEGELS);
// Zelfs als het tekenen van een beeld langer duurde dan de hele
// overgang, komt er eerst een tussenbeeld.
const b = rond.beelden[0];
Object.assign(b, { duur: 45, begin: motor.nr - 1, op: performance.now() - 150 });
rond.stap(z, vp, 600);
gelijk(rond.gegevens[b.i * 40 + 6], 0.5);
motor.nr++;
rond.stap(z, vp, 600);
gelijk(rond.gegevens[b.i * 40 + 6], 1);

// De eerste opname van een ruimte en een wisseling tussen twee
// perronvakken mogen hun oude laag pas na de overgang hergebruiken.
const stand = RUIMTEN.map((naam, i) => ({ naam, i, hart: [0, 0, 0], laag: 3 + i, hemel: 1, op: 0 }));
let werk = 0;
const kamers = Object.assign(new Ruimten(), { stand, motor, vrij: LAGEN - 1, vorige: performance.now(), over: 1, laatst: 0,
  teken() { werk++; }, zetRuwer() { werk++; } });
const bezoek = { ...z, oog: [0, 2, -54] };
kamers.stap(bezoek, true);
assert.equal(werk, 0);
for (let i = 0; i < 12; i++) kamers.stap(bezoek, false);
assert.equal(kamers.oud.naam, 'midden');
assert.equal(kamers.gegevens[23], 3);  // voor het eerste beeld staat hier het eerste perron
assert.equal(kamers.gegevens[25], 0);
const bezet = kamers.oud.laag;
kamers.vorige -= 90;
kamers.stap(bezoek, false);
assert.ok(kamers.over > 0 && kamers.over < 1);
assert.equal(werk, 12);
kamers.vorige -= 100;
kamers.stap(bezoek, true);
assert.equal(kamers.vrij, bezet);
assert.equal(kamers.oud, null);
assert.ok(stand.every((s) => s.laag !== kamers.vrij));
console.log('Goed: spiegeling, snijvlak, diepte, beweging, glasblokjes, zicht, opnamebudget en overgangen.');
