// node gereedschap/toets_contact_fijn.mjs [pad naar site/volledig/data]
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { inflateRawSync } from 'node:zlib';
import { createHash } from 'node:crypto';
import { raster, pak } from './contact3d.mjs';
import { belichtFijn, uitsneden } from './contact_fijn.mjs';
import { contactveld, GEBIEDEN } from '../web/volledig/contactkaart.js';

// Wand met een rib van 11,7 mm diep. Een tweede wand met omgekeerde normaal
// ligt aan de achterkant, op minder dan één cel van het rooster van de hal.
function proef(diepte) {
  const r = raster(0,0,0,.5,.5,.5,256);
  function vlak(a,b,c,d) {
    const p = [...a,...b,...c,...d].map(x => (x+.5)/256);
    r.driehoek(p,0,3,6); r.driehoek(p,0,6,9);
  }
  vlak([64,4,4],[64,123,4],[64,123,123],[64,4,123]);
  vlak([61,4,4],[61,4,123],[61,123,123],[61,123,4]);
  if (diepte) vlak([64,30,64],[64,98,64],[64+diepte,98,64],[64+diepte,30,64]);
  return r;
}
const met = proef(3), zonder = proef(0);
const { vak } = belichtFijn(met);
function meet(x,y,z) {
  const v = vak(x&~7,y&~7,z&~7);
  const c = v?.[(x&7) + 8*(y&7) + 64*(z&7)] || 0;
  return c ? (c>>8)*.008 : 0;
}
for (const y of [48,55,56,63,64,78]) {
  assert.ok(meet(64,y,62) >= .055, 'Ontbrekende schaduw onder de rib');
  assert.equal(meet(61,y,62),0,'Schaduw op de achterkant');
  assert.equal(meet(64,y,45),0,'Schaduw te ver van de rib');
  assert.equal(meet(64,y,66),0,'Schaduw aan de verkeerde kant van de rib');
}
assert.equal(pak(zonder,null,belichtFijn).bladen,0);
console.log('Rib van 11,7 mm, vakovergangen, achterkant en vrije wand kloppen.');

const map = process.argv[2];
if (map) {
  const inhoud = JSON.parse(readFileSync(join(map,'inhoud.json')));
  const { contact3d, contactFijn: kop } = inhoud;
  const verwacht = uitsneden(map,inhoud);
  if (!verwacht.length) {
    assert.ok(!kop);
    console.log('Geen gemarkeerd snijwerk in dit model.');
  } else {
    assert.deepEqual(kop.delen.map(({naam,gebied}) => ({naam,gebied})), verwacht);
    const b = readFileSync(join(map,'contact_fijn.bin'));
    assert.equal(b.length,kop.bytes);
    assert.equal(createHash('sha1').update(b).digest('hex').slice(0,10),kop.merk);
    const bron = Uint8Array.from(inflateRawSync(b)).buffer;
    const delen = contact3d.map((_,k) => Uint8Array.from(inflateRawSync(readFileSync(join(map,'contact3d_'+k+'.bin')))).buffer);
    const grens = 128*1024*1024, basis = contactveld(contact3d,delen,grens);
    const veld = contactveld(contact3d,delen,grens,{kop,bron});
    assert.throws(() => contactveld(contact3d,delen,grens,{kop,bron:bron.slice(0,-1)}));
    assert.throws(() => contactveld(contact3d,delen,basis.byteLength,{kop,bron}));
    const [x0,y0,z0,B,D] = GEBIEDEN.at(-1), S = 32;
    let begin = 0, totaal = 0;
    for (const {naam,gebied,groepen,bladen,lengte} of kop.delen) {
      const [x,y,z,b,d,h,s] = gebied;
      const i = Math.floor((x+b/2-x0)*S/16), j = Math.floor((y+d/2-y0)*S/16), k = Math.floor((z+h/2-z0)*S/16);
      const wijk = veld[GEBIEDEN.length + (i>>3) + B/4*((j>>3) + D/4*(k>>3))];
      const p = veld[wijk + (i&7) + 8*(j&7) + 64*(k&7)];
      assert.equal(veld[p+8],1);
      assert.ok(p && veld[p] < veld.length && veld[p] > p);
      assert.deepEqual(Array.from(veld.slice(p+1,p+7), v => (v|0)/s),gebied.slice(0,6));
      assert.equal(veld[p+7],256);
      const kopBytes = b*d*h*(s/16)**3 + (groepen+bladen)*8;
      const codes = new Uint8Array(bron,begin+kopBytes,lengte-kopBytes);
      assert.ok(codes.length > 0 && !(codes.length & 1));
      for (let t = 0; t < codes.length; t += 2) {
        if (codes[t] < 1 || codes[t] > 26 || codes[t+1] < 2 || codes[t+1] > 40) throw Error('Onbekende waarde in '+naam);
      }
      console.log(naam,codes.length/2,'punten');
      begin += lengte; totaal += codes.length/2;
    }
    assert.equal(begin,bron.byteLength);
    console.log('Totaal',totaal,'punten',kop.bytes,'bytes op schijf',veld.byteLength-basis.byteLength,'extra bytes in de tabel');
  }
}
