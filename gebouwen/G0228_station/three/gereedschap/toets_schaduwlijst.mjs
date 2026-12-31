import assert from 'node:assert/strict';
import { Model } from '../web/volledig/model.js';
import { een } from '../web/volledig/wiskunde.js';

// Twee wortels met een fijnere laag op pagina 1. De tweede materiaalgrens
// beschermt het golfdak. Ook een onzichtbaar blok telt mee bij de laagkeuze.
function model() {
  const x = Object.create(Model.prototype);
  const groep = [0, 0, 1, 1, 0, 1];
  Object.assign(x, {
    G: 3, groepen: [{}, {}], nr: new Uint32Array(6),
    bol: Float32Array.from(groep.flatMap(() => [0, 0, .5, .25])),
    dag: Float32Array.from([0, .25, .125].flatMap(f => [0, 0, .5, 1, 1, 1, f])),
    strak: Float32Array.of(Infinity, .1), donker: new Uint8Array(6),
    verborgen: new Uint8Array(2), groep: Uint8Array.from(groep), goed: new Uint8Array(3),
    zelf: Uint32Array.of(0, 0, 0, 0, 1, 2), ouder: Int32Array.of(1, 1, 2, 2, -1, -1),
    wortels: Uint32Array.of(4, 5), nd: Uint8Array.of(1, 2, 0, 0, 4, 1),
    eenB: Uint32Array.of(0, 0, 2), eenN: Uint32Array.of(0, 2, 2),
    open: Uint8Array.of(0, 1, 1),
  });
  return x;
}
function lijst(MB, maxH) {
  return { MB, maxH, beginB: 3, beginH: 1, lijst: new Uint32Array(20).fill(777), trek: [],
    plekB: new Uint32Array(2), plekH: new Uint32Array(2) };
}
const m = model();
let aantal = 0;
for (const fout of [.01, .1, .125, .25, .25 / 1.4, .26, .8]) {
  for (const [MB, maxH] of [[6, 90], [4, 21], [3, 21], [2, 6], [0, 1]]) {
    for (let k = 0; k < 64; k++) {
      m.open[1] = k & 1; m.open[2] = (k >> 1) & 1;
      m.verborgen[0] = (k >> 2) & 1; m.donker[4] = (k >> 3) & 1;
      m.bol[0] = k & 16 ? 3 : 0; m.dag[14] = k & 32 ? 3 : 0;
      const a = lijst(MB, maxH), b = lijst(MB, maxH), z = { fout, vp: een() }, ref = { ...z };
      let i = 0;
      for (; i < 60 && !m.kies(ref, a); i++) ref.fout *= 1.4;
      if (i === 60) a.nB = a.nH = a.trek.length = 0;
      assert(m.kiesSchaduw(z, b));
      if (i < 60) assert.equal(z.fout, ref.fout);
      assert.equal(a.nH, b.nH); assert.equal(a.nB, b.nB);
      assert.deepEqual(a.trek, b.trek); assert.deepEqual(a.lijst, b.lijst);
      aantal++;
    }
  }
}
assert.equal(m.schaduwTabel.size, 4);
console.log(aantal, 'gelijke keuzes bij laden, grenswaarden, materiaalplafond, afdekking en volle lijsten.');
