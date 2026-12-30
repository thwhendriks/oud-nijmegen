import assert from 'node:assert/strict';
import { Motor } from '../web/volledig/motor.js';
import { vast, PEIL } from '../web/volledig/shaders.js';

// Een voorwaarde rond de schrijfactie in het gewone programma helpt niet.
// De GPU moet de schrijfactie volledig uit de kleurshader kunnen weglaten.
for (const s of [{ water: true, vc: true }, { nat: true, lm: true, tegel: 'lm', stenen: true }, { nat: true, lm: true, tegel: 'uv' }]) {
  const kw = { zoek: 5, lees: 6 }, kleur = vast(s, kw), peil = vast(s, kw, true);
  assert.doesNotMatch(kleur, /atomicMax|var<storage, read_write> waterpeil/);
  assert.match(kleur, /let echt = vloerspiegel/);
  assert.match(peil, /atomicMax\(&waterpeil\[id\]/);
  assert.match(peil, /Nv.y > 0.997 && ruw < 0.56 && max\(nat, plas\) > 0.04/);
  assert.doesNotMatch(peil, /let echt = vloerspiegel/);
  assert.ok(peil.lastIndexOf('dpdy(') < peil.indexOf('let id = meetpunt'));
  assert.ok(peil.includes('return '+(1 + PEIL[0]*PEIL[1])+'u +'));
}
const stof = [{ p:{p:'droog'} }, { p:{p:'water',peil:'meet'} }, { glas:true, p:{p:'ruit'}, groepen:['glas'] }, { p:{p:'mist',peil:'meet'} }];
for (const s of stof.slice(0,3)) s.groep = {};
for (const voor of ['', 'V', 'R']) for (const nodig of [true,false]) {
  let prog;
  const opdrachten = [];
  const pas = {
    setPipeline(p) { prog = p; }, setBindGroup(){}, setIndexBuffer(){}, end(){},
    drawIndexed(n,i,b) { opdrachten.push([prog,n,b]); }
  };
  const n = Motor.prototype.tekenAlles.call({stof,tel:0},pas,[0,0,9,1,9,6,2,15,12,3,27,3],{}, {}, [], voor, null, nodig);
  const verwacht = [['droog',9,0],['water',6,9]];
  if (nodig && !voor) verwacht.push(['meet',6,9]);
  verwacht.push(['ruit',12,15]);
  assert.deepEqual(opdrachten,verwacht);
  assert.equal(n,verwacht.length);
}
console.log('Goed bij natte stenen, vijver, ontbrekende groep, glas, vloer en omgevingskaart.');
