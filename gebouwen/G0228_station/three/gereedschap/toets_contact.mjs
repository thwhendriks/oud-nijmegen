// node gereedschap/toets_contact.mjs [pad naar site/volledig/data]
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { inflateRawSync } from 'node:zlib';
import { createHash } from 'node:crypto';
import { kijk, perspectief, keerPunt } from '../web/volledig/wiskunde.js';
import { VAK, DICHTHEID, BREED, DIEP, LINKS, VOOR } from '../web/volledig/contactkaart.js';

// Dezelfde tegel terugvinden na draaien en kantelen, ook bij scheve lens en een verschoven deelpixel.
for (const [w, h] of [[1280,720], [624,1350]]) {
  for (const yaw of [-.4, -.1, .2, .5]) {
    const oog = [5.9,1.888,-3.436], V = kijk(oog, yaw, -.66, .05);
    const P = perspectief(37, w/h, .08, [.17,-.05]), f = h * P[5]/2;
    const doel = [5.54,.640625,-4.986], p = keerPunt(P, keerPunt(V, doel));
    const x = (1 + p[0]/p[3])*w/2 + .24, y = (1 - p[1]/p[3])*h/2 - .36;
    const q = [x - ((1-P[8])*w/2 + .24), y - ((1+P[9])*h/2 - .36), f];
    const v = q.map(a => a * .08 * p[3] / (f * p[2]));
    for (let k = 0; k < 3; k++) {
      const terug = V[k*4]*v[0] - V[k*4+1]*v[1] - V[k*4+2]*v[2] + oog[k];
      assert.ok(Math.abs(terug-doel[k]) < 1e-6);
    }
    if (yaw < -.39 && w > h) assert.ok(x < 0, 'De proefplek hoort hier buiten beeld te liggen');
  }
}
console.log('Wereldpositie na draaien en lensverschuiving klopt.');

const map = process.argv[2];
if (map) {
  const { contact } = JSON.parse(readFileSync(join(map, 'inhoud.json')));
  const b = readFileSync(join(map, 'contact.bin'));
  assert.equal(contact.bytes, b.length);
  assert.equal(contact.merk, createHash('sha1').update(b).digest('hex').slice(0, 10));
  const { w, h } = contact, data = inflateRawSync(b), kop = BREED*DIEP*8;
  assert.equal(data.length, kop + w*h);
  const vakken = new Uint16Array(data.buffer, data.byteOffset, kop/2);
  for (let i = 0; i < vakken.length; i += 4) {
    if (!vakken[i]) continue;
    assert.ok(vakken[i]+VAK < w && vakken[i+1] && vakken[i+1]+VAK < h);
  }
  function meet(x, d, y) {
    const u = (x-LINKS)*DICHTHEID, v = (d-VOOR)*DICHTHEID;
    const i = 4 * (Math.floor(u/VAK) + BREED * Math.floor(v/VAK));
    if (!vakken[i]) return 0;
    const vloer = (vakken[i+2] + (vakken[i+3]-vakken[i+2])*(v%VAK)/VAK)/1000;
    if (Math.abs(vloer-y) > .035) return 0;
    const a = u%VAK - .5, b = v%VAK - .5, t = a-Math.floor(a), s = b-Math.floor(b);
    const p = kop + vakken[i] + Math.floor(a) + w*(vakken[i+1]+Math.floor(b));
    return ((1-s)*((1-t)*data[p] + t*data[p+1]) + s*((1-t)*data[p+w] + t*data[p+w+1]))/255;
  }
  // Voet_m = 0,77 m over de vlakke zijden. Meet aan de buitenkant van elke rij.
  // Aan de binnenkant van de achterste zuilen sluit de ronde loketwand aan.
  for (const x of [-5.125,5.125]) for (const d of [4.986,10.602]) {
    const rand = t => x + Math.sign(x) * (.385 + t);
    const curve = [.01,.03,.06,.10,.16,.24].map(t=>meet(rand(t),d,.64));
    console.log('Zuilvoet', x, d, curve.map(v => Math.round(v*100)));
    assert.ok(curve[0] > .20 && curve[0] < .61 && curve[2] > .04 && curve[5] < .01);
    assert.ok(curve.every((a,k)=>!k || a < curve[k-1]+.015));
    assert.equal(meet(rand(.02),d,-3.4),0);
    assert.equal(meet(rand(.02),d,1.3),0);
    // De naad tussen twee vakken (5 m) mag geen sprong geven.
    if (d < 5) assert.ok(Math.abs(meet(rand(.03),5-1e-5,.64)-meet(rand(.03),5+1e-5,.64)) < .001);
  }
  assert.ok(meet(-5.125+.625,10.602,.64) > .05, 'Schaduw bij het loket ontbreekt');
  assert.equal(meet(0,5,.64),0);
  console.log('Kaart, naad, vrije vloer en hoogtefilter in orde.');
}
