import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { F0, WATER_F0, oppervlak, lichtstand, lichtverschil } from '../web/volledig/reflecties.js';
import { Waterpeil } from '../web/volledig/waterpeil.js';
import { Spiegel } from '../web/volledig/spiegel.js';
import { keer, kijk, perspectief } from '../web/volledig/wiskunde.js';
import { vooruit, remOvergang } from '../web/volledig/rondkijk.js';

const glas = (mat, reflectie) => oppervlak({ soort: 'glas', mat }, { ruw: 0.6, reflectie });
assert.ok(Math.abs(F0(1.5) - 0.04) < 1e-8);
assert.ok(Math.abs(WATER_F0 - 0.02037) < 1e-5);
assert.ok(glas('nieuwe_ruit').scherp && glas('glas_lood').lood && glas('matglas').lood);
assert.ok(glas('glas_loket').dikte && glas('portaalglas').dikte);
assert.ok(!glas('kapglas').scherp && !glas('uurglas').scherp);
assert.equal(glas('nieuw', { ior: 1.7 }).f0, F0(1.7));
assert.ok(!glas('nieuw', { ruw: 0.2 }).scherp);
for (const fout of [[], false, { ior: 0.8 }, { ruw: NaN }, { golf: 1 }, { kap: true }, { lood: 1 }, { glans: 1 }]) {
  assert.throws(() => glas('onbekend', fout), /ongeldig/);
}
const steen = { mat: 'test', soort: 'lm', licht: { nat: true } };
assert.ok(oppervlak(steen).plassen && !oppervlak({ ...steen, zone: 'binnen' }).plassen);
assert.ok(!oppervlak(steen, { reflectie: { nat: false } }).plassen);
assert.ok(!oppervlak({ ...steen, licht: {} }).plassen);

const water = oppervlak({ ...steen, mat: 'vijverwater' });
assert.ok(water.water && !water.plassen && water.f0 === WATER_F0);
assert.ok(oppervlak(steen, { reflectie: { water: true } }).water);
const L = { zon: [0, 1, 0], zonKleur: [1, 1, 1], zonDeel: 1, hemelDeel: [1, 1, 1], weer: new Float32Array(40) };
const dag = lichtstand(L), afstand = () => lichtverschil(dag, lichtstand(L));
assert.equal(afstand(), 0);
for (const k of [15, 36, 37, 38]) {
  L.weer[k] = 0.5;
  assert.ok(afstand() > 0.08);
  L.weer[k] = 0;
}
L.hemelDeel[0] = 2;
assert.ok(afstand() > 0.9);
L.hemelDeel[0] = 1;
L.zon = [Math.sin(0.02), Math.cos(0.02), 0];
assert.ok(afstand() > 0.08);

// Schuin verschoven lens, oog op 28 m, recht naar beneden. 0 is lucht.
// De twee laatste waterpunten hebben een muur vóór zich.
const peil = new Waterpeil(), maat = [4, 2];
const vp = keer(perspectief(58, 2, 0.08, [0.2, 0.1]), kijk([1, 28, 1], 0, -Math.PI / 2));
const d = y => 0.08 / (28 - y);
const meting = (nr, a, b) => ({
  nr, vp, maat: [777, 377], diep: [...a.map(d), 0, 0.4, 0.6], water: [...b.map(d), 0, d(1), d(1)],
});
const laag = [0, 0, 0, 1, 1], hoog = [0, 0, 1.32, 1.32, 1.32];
const stap = (nr, a, sprong = false) => peil.stap(meting(nr, a, a), maat, 0.2, sprong);
assert.equal(peil.meet(meting(0, laag, hoog), maat), undefined);
assert.equal(stap(1, laag, true).hoogte, 0);
assert.equal(stap(2, hoog).hoogte, 0);
assert.equal(stap(3, hoog.fill(1.32)), null);
assert.equal(stap(4, hoog).hoogte, 1.32);
assert.equal(peil.stap(meting(5, [], []), maat, 1, true), null);

const z = { oog: [0, 2, 2], yaw: 0, pitch: 0, fov: 50, belichting: 1 };
const p = vooruit(z, { ...z, oog: [-0.06, 2, 2] }, [0, 0, 1, 0], 0.08, 0.016);
assert.equal(p.oog[0], 0);
const net = { duur: 30, op: 100, begin: 11 };
remOvergang(net, 115, 12);
assert.equal(net.duur, 110);
assert.equal((115 - net.op) / net.duur, 0.5);
const klaar = { duur: 30, op: 100, begin: 11 };
remOvergang(klaar, 135, 13);
assert.equal(klaar.duur, 30);
const s = Object.assign(new Spiegel(), { w: 240, h: 160, device: { queue: { writeBuffer() {} } } });
const neem = (nr, oog = z, kosten = 14, licht = dag) => s.opname(oog, 0, 1.5, [0, 0], nr, kosten, licht);
const eerste = neem(1);
assert.deepEqual(eerste.oog, [0, -2, 2]);
assert.equal(neem(2), eerste);
assert.equal(neem(3).nr, 3);
assert.equal(neem(4, { ...z, stil: true }).nr, 4);
assert.equal(neem(5, { ...z, meteen: true }).nr, 5);
assert.equal(neem(6, { ...z, yaw: 0.2 }).nr, 6);
assert.equal(neem(7, z, 5).nr, 7);
assert.equal(neem(8, z, 14, lichtstand(L)).nr, 8);
assert.equal(neem(9, { ...z, fov: 51 }).nr, 9);
console.log('Goed bij nieuwe en bestaande materialen, licht, waterpeil, zicht, draaiing en hergebruik.');

if (process.argv[2]) {
  const inhoud = JSON.parse(readFileSync(process.argv[2]));
  const groepen = Object.values(inhoud.groepen).map(g => oppervlak(g, inhoud.materialen[g.mat]));
  assert.ok(groepen.every(p => Number.isFinite(p.f0)));
  for (const k of ['glas', 'scherp', 'plassen', 'water']) console.log(k, groepen.filter(p => p[k]).length);
  console.log(inhoud.versie, groepen.length, 'groepen gecontroleerd.');
}
