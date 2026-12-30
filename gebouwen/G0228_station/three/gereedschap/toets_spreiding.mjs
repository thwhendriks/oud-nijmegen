import assert from 'node:assert/strict';
import { zonInterval, glasEerder, wachtMetSchaduw, wachtMetOmgeving } from '../web/volledig/spreiding.js';
import { Ruimten } from '../web/volledig/ruimten.js';
import { RUIMTEN, LAGEN } from '../web/volledig/shaders.js';

const motor = { nr: 77, vloerWas: 0, vloer: { laatste: { nr: 77 } }, rond: { kosten: 15 } };
const zon = { loopt: true }, z = { schaduwKaart: 0, onderhoud: true, vloer: { klein: false } };
assert.equal(zonInterval(zon, motor, false), 5);  // nul meter is ook water
assert.equal(zonInterval(zon, motor, true), 6);
assert.equal(zonInterval({}, motor, false), 6);
assert.equal(zonInterval({ meteen: true }, motor, false), 1);
assert.equal(zonInterval(zon, { ...motor, nr: 78 }, false), 6);
assert.equal(zonInterval(zon, { ...motor, vloerWas: null }, false), 6);
assert.equal(zonInterval(zon, { ...motor, rond: {} }, false), 6);
assert(glasEerder(z, true, 4, 77, 78));
assert(!glasEerder(z, true, 4, 77, 79));
assert(!glasEerder(z, false, 4, 77, 78));
assert(!glasEerder(z, true, 3, 77, 78));
assert(!glasEerder({ ...z, vloer: { klein: true } }, true, 4, 77, 78));
assert(wachtMetSchaduw(z, true, false));
assert(!wachtMetSchaduw(z, true, true));
assert(!wachtMetSchaduw(z, false, false));
for (const reden of [{ meteen: true }, { loopt: true }, { onderhoud: false }]) {
  assert(!wachtMetSchaduw({ ...z, ...reden }, true, false));
}
const ronde = { k: 0, start: 10 };
assert(wachtMetOmgeving(z, ronde, false, 0, 10, 0));
const vrij = { schaduwKaart: -1 };
assert(!wachtMetOmgeving(vrij, ronde, true, 9, 20, 0));
assert(!wachtMetOmgeving(vrij, ronde, false, 16, 20, 0));
assert(wachtMetOmgeving(vrij, ronde, true, 16, 20, 0));
assert(!wachtMetOmgeving(z, ronde, false, 16, 250, 0));
assert(!wachtMetOmgeving(z, ronde, false, 16, 25, .12));
assert(!wachtMetOmgeving({ ...z, meteen: true }, ronde, false, 16, 30, 0));
assert(!wachtMetOmgeving(z, { ...ronde, direct: true }, false, 16, 30, 0));
assert(!wachtMetOmgeving(z, { ...ronde, k: 6 }, false, 16, 30, 0));
assert.equal(ronde.uitstel, 2);

// Onder aanhoudende belasting moet een volledige kubus beschikbaar
// komen. Zes verschillende zijden, dan zes filters, één laagwissel.
const stand = RUIMTEN.map((naam, i) => ({ naam, i, hart: [0, 0, 0], laag: 3 + i, hemel: 1, op: 0 }));
const stappen = [];
const kamers = Object.assign(new Ruimten(), { stand, motor, vrij: LAGEN - 1, vorige: performance.now(), over: 1, laatst: 0,
  teken(z, r) { stappen.push(r.k); }, zetRuwer(k) { stappen.push(k + 6); } });
const bezoek = { ...z, oog: [0, 2, 20], licht: { zon: [0, 1, 0], hemelVlak: [1, 1, 1], hemelDeel: [1, 1, 1], zonKleur: [1, 1, 1], zonDeel: 1 } };
kamers.stap(bezoek, true);
assert.equal(kamers.ronde.uitstel, undefined);
for (let i = 0; i < 16; i++) {
  assert(!kamers.oud);
  kamers.stap(bezoek, false, true);
  assert.equal(kamers.wacht, i < 4);
}
assert.deepEqual(stappen, Array.from({ length: 12 }, (_, i) => i));
assert.equal(kamers.oud.naam, 'perron');
assert.equal(kamers.over, 0);
console.log('Goed bij vervroegen, direct licht, onderhoud, zware regen en alle twaalf kubusstappen.');
