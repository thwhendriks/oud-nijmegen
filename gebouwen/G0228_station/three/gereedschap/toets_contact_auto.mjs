// node gereedschap/toets_contact_auto.mjs [pad naar site/volledig/data] [--vorm]
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { inflateRawSync } from 'node:zlib';
import { createHash } from 'node:crypto';
import { analyse, kies, zoek } from './contact_auto.mjs';
import { GEBIEDEN, contactveld } from '../web/volledig/contactkaart.js';

// Dezelfde smalle stroken als vlak en als reliëf, zonder enig materiaallabel.
function stroken(diepte,omgekeerd = false) {
  const meter = analyse();
  for (let i = 0; i < 48; i++) for (let j = 0; j < 48; j++) {
    const x = (i-24)/100, y = (j-24)/100, z = (i%2)*diepte;
    const p = [x,y,z, x+.01,y,diepte-z, x+.01,y+.01,diepte-z, x,y+.01,z];
    meter.driehoek(p,0,3,6); meter.driehoek(p,0,6,9);
    if (omgekeerd) { meter.driehoek(p,0,6,3); meter.driehoek(p,0,9,6); }
  }
  return meter.meet();
}
assert.deepEqual(stroken(0),[]);
assert.deepEqual(stroken(0,true),[]);
const reliëf = stroken(.009);
assert.equal(reliëf.length,1);
assert.ok(reliëf[0].waarde > .05);
const vakken = kies(reliëf);
assert.equal(vakken.length,1);
assert.deepEqual(kies(reliëf,vakken),[]);
assert.deepEqual(kies([...reliëf,...reliëf]),vakken);
const vak = (x,score,fijn) => ({midden:[x,0,0],score,fijn});
assert.deepEqual(kies([vak(0,.5,.75),vak(1,.4,.4),vak(2,.12,.1),vak(3,.05,.8)])
  .map(v => v.gebied[6]),[256,128,64]);
const veel = Array.from({length:400},(_,i)=>vak(i-200,.5,.75));
const keus = kies(veel);
assert.deepEqual([256,128,64].map(s=>keus.filter(v=>v.gebied[6]===s).length),[18,80,200]);
assert.equal(new Set(keus.slice(0,80).map(v=>Math.floor(v.midden[0]/5))).size,80);
console.log('Vlakke wand met 4608 driehoeken, dubbele wand, reliëf van 9 mm en overlap in orde.');
const map = process.argv[2];
if (map) {
  const inhoud = JSON.parse(readFileSync(join(map,'inhoud.json')));
  const {contact3d, contactFijn, contactAuto:kop} = inhoud;
  function laad(naam,kop) {
    if (!kop) return null;
    const bytes = readFileSync(join(map,naam+'.bin'));
    assert.equal(bytes.length,kop.bytes);
    assert.equal(createHash('sha1').update(bytes).digest('hex').slice(0,10),kop.merk);
    return {kop,bron:Uint8Array.from(inflateRawSync(bytes)).buffer};
  }
  if (!kop) {
    console.log('Geen automatische gebieden in dit model.');
  } else {
    const delen = contact3d.map((k,i)=>laad('contact3d_'+i,k).bron);
    const fijn = laad('contact_fijn',contactFijn), auto = laad('contact_auto',kop);
    const grens = 128*1024*1024, pas = (a,b,g=grens)=>contactveld(contact3d,delen,g,a,b);
    const basis = pas(fijn,null), veld = pas(fijn,auto), los = pas(null,auto);
    assert.throws(()=>pas(fijn,auto,basis.byteLength));
    assert.throws(()=>pas(fijn,{kop,bron:auto.bron.slice(0,-1)}));
    const eerste = kop.delen[0];
    const blok = Buffer.from(auto.bron,0,eerste.lengte);
    const dubbel = {kop:{delen:[eerste,eerste]},bron:Uint8Array.from(Buffer.concat([blok,blok])).buffer};
    assert.throws(()=>pas(fijn,dubbel));
    const fout = structuredClone(kop);
    fout.delen[0].gebied[6] = 512;
    assert.throws(()=>pas(fijn,{kop:fout,bron:auto.bron}));
    const [X,Y,Z,B,D] = GEBIEDEN.at(-1), tabel = {};
    let p = 0;
    for (const {gebied,groepen,bladen,lengte} of kop.delen) {
      const [x,y,z,,,,s] = gebied;
      for (const v of [veld,los]) for (let l = 0; l < 8; l++) {
        const i = 2*(x-X)+(l&1), j = 2*(y-Y)+((l>>1)&1), k = 2*(z-Z)+(l>>2);
        const wijk = v[GEBIEDEN.length+(i>>3)+B/4*((j>>3)+D/4*(k>>3))];
        const a = v[wijk+(i&7)+8*(j&7)+64*(k&7)];
        assert.ok(wijk && a && v[a] < v.length && v[a] > a);
        assert.equal(v[a+8],2);
        assert.equal(v[a+7],s);
        assert.deepEqual(Array.from(v.slice(a+1,a+7),n=>(n|0)/s),gebied.slice(0,6));
      }
      const kopBytes = (s/16)**3+8*(groepen+bladen);
      const codes = new Uint8Array(auto.bron,p+kopBytes,lengte-kopBytes);
      assert.ok(codes.length > 0 && !(codes.length&1));
      for (let i = 0; i < codes.length; i += 2) {
        if (codes[i] < 1 || codes[i] > 26 || codes[i+1] < 2 || codes[i+1] > 40) throw Error('Onbekende lichtcode');
      }
      const rij = tabel[s] ??= { kaarten:0, punten:0 };
      rij.kaarten++; rij.punten += codes.length/2;
      p += lengte;
    }
    assert.equal(p,auto.bron.byteLength);
    for (const [s,n] of [[256,18],[128,80],[64,200]]) assert.ok((tabel[s]?.kaarten || 0) <= n);
    console.log(tabel,veld.byteLength,'bytes op GPU',veld.byteLength-basis.byteLength,'extra');
    if (process.argv.includes('--vorm')) {
      const meting = zoek(map,inhoud);
      const verwacht = kies(meting,contactFijn?.delen);
      const plaatsen = new Set(verwacht.map(v=>v.gebied.join()));
      for (const v of kop.delen) assert.ok(plaatsen.has(v.gebied.join()));
      const rang = (contactFijn?.delen || []).map(({gebied:g}) =>
        meting.findIndex(v=>v.doel.every((x,j)=>x>=g[j] && x<g[j]+g[j+3]))+1);
      console.log('Rang van snijwerk vóór reservering',rang);
    }
  }
}
