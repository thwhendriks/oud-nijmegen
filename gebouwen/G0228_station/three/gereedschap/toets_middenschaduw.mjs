import assert from 'node:assert/strict';
import { middenEerder, wisselMetFilter } from '../web/volledig/spreiding.js';
import { Ruimten } from '../web/volledig/ruimten.js';
import { RUIMTEN, LAGEN } from '../web/volledig/shaders.js';
import { lichtstand } from '../web/volledig/reflecties.js';

const vrij = { schaduwKaart: -1, middenVooruit: [1, 6, 3] };
assert(middenEerder(vrij, false, false));
assert(!middenEerder(vrij, true, false));
assert(!middenEerder(vrij, false, true));
for (const reden of [{ stil: true }, { loopt: true }, { meteen: true }, { middenVooruit: null }, ...[0, 1, 2].map(schaduwKaart => ({ schaduwKaart }))]) {
  assert(!middenEerder({ ...vrij, ...reden }, false, false));
}
const z = { schaduwKaart: 1, oog: [0, 2, -22], licht: { zon: [0, 1, 0], hemelVlak: [1, 1, 1], hemelDeel: [1, 1, 1], zonKleur: [1, 1, 1], zonDeel: 1 } };
const helder = lichtstand(z.licht);
const r = { k: 3, start: 25, direct: true, haast: true, s: { helder } };
assert(wisselMetFilter(z, r, 224, .099));
assert(wisselMetFilter({ ...z, schaduwKaart: 2 }, r, 30, 0));
assert(!wisselMetFilter(z, r, 225, 0));
assert(!wisselMetFilter(z, r, 30, .1));
for (const reden of [{ meteen: true }, { loopt: true }, { schaduwKaart: 0 }, { schaduwKaart: -1 }]) {
  assert(!wisselMetFilter({ ...z, ...reden }, r, 30, 0));
}
for (const reden of [{ k: 6 }, { s: {} }, { vak: {} }, { direct: false }, { samen: true }]) {
  assert(!wisselMetFilter(z, { ...r, ...reden }, 30, 0));
}

// De eerste ronde moet zonder omweg worden opgenomen. Bij een al
// ingevulde kaart mag iedere zijde eenmalig wisselen met de laatste filter.
for (const wissel of [-1, 0, 1, 2, 3, 4, 5]) {
  const stand = RUIMTEN.map((naam, i) => ({ naam, i, hart: [0, 2.4, -31], laag: 3 + i, hemel: 1, op: 0, helder: wissel < 0 ? null : helder }));
  const s = stand.find(t => t.naam === 'perron'), oud = s.laag, vrij = LAGEN - 1;
  const stappen = [], begin = performance.now();
  const kamers = Object.assign(new Ruimten(), {
    stand, motor: {}, vrij, vorige: begin, over: 1, laatst: 0, lokaal: {},
    ronde: { ...r, s, k: 0, start: begin, helder, hart: s.hart },
    teken(z, r) { stappen.push(r.k); }, zetRuwer(k) { stappen.push(k + 6); },
  });
  for (let i = 0; i < 12; i++) {
    assert.equal(s.laag, oud);
    if (i === 3) { kamers.stap(z, true); assert(!kamers.wacht); }
    kamers.stap(i < wissel ? { ...z, schaduwKaart: -1 } : z, false);
    assert.equal(kamers.wacht, i === wissel);
    if (i < 11) assert(!kamers.oud);
  }
  assert.deepEqual(stappen, Array.from({ length: 12 }, (_, i) => i));
  assert.equal(s.laag, vrij);
  assert.equal(kamers.oud.laag, oud);
  assert.equal(kamers.ronde, null);
}
console.log('Goed bij vrije beurt, vaste voorrang, alle zes wissels, filters en laagovergang.');
