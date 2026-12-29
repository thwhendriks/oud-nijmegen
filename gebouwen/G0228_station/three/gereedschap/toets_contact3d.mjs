// node gereedschap/toets_contact3d.mjs [pad naar site/volledig/data]
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { inflateRawSync } from 'node:zlib';
import { createHash } from 'node:crypto';
import { raster, pak } from './contact3d.mjs';
import { contactveld, GEBIEDEN } from '../web/volledig/contactkaart.js';

// Zelfde adressering als in contact.js. Tel de voorafgaande enen hier stuk voor stuk.
function cel(veld, k, x, y, z) {
  function kind(p, i, stap) {
    const bit = (j) => veld[p + (j >> 5)] >>> (j & 31) & 1;
    if (!p || !bit(i)) return 0;
    let a = veld[p + 2];
    for (let j = 0; j < i; j++) a += bit(j) * stap;
    return a;
  }
  const [,,, b, d,, s] = GEBIEDEN[k];
  const p = veld[veld[k] + (x >> 4) + b*s/16 * ((y >> 4) + d*s/16 * (z >> 4))];
  const deel = j => ((x >> j) & 1) + 2*((y >> j) & 1) + 4*((z >> j) & 1);
  const a = kind(p, deel(3)*8 + deel(2), 3);
  const i = kind(a, (x & 3) + 4*(y & 3) + 16*(z & 3), 1);
  return i ? (veld[i >> 2] >>> ((i & 3)*8)) & 255 : 0;
}

// Twee haakse vlakken en een lege ruimte aan de achterzijde van de wand.
// Leg de naad tussen blokken om ook de buren van een blok mee te toetsen.
const v = raster(0, 0, 0, 1, 1, 1, 32);
function vlak(a, b, c, d) {
  const vier = [...a, ...b, ...c, ...d].map(x => (x + .5)/32);
  v.driehoek(vier, 0, 3, 6); v.driehoek(vier, 0, 6, 9);
}
vlak([15, 1, 1], [15, 30, 1], [15, 30, 24], [15, 1, 24]); // wand, naar +x
vlak([2, 1, 24], [2, 30, 24], [30, 30, 24], [30, 1, 24]); // plafond, naar -z
const klein = pak(v);
const delen = GEBIEDEN.map(([,,, b, d, h, s], k) => {
  const n = b*d*h*(s/16)**3;
  if (k) return new ArrayBuffer(n);
  const uit = new Uint8Array(n + klein.bytes.length - 8);
  for (let i = 0; i < 8; i++) uit[(i & 1) + b*s/16*(((i >> 1) & 1) + d*s/16*(i >> 2))] = klein.bytes[i];
  uit.set(klein.bytes.subarray(8), n);
  return uit.buffer;
});
const leeg = { groepen: 0, bladen: 0 };
const kop = [klein, leeg, leeg];
const veld = contactveld(kop, delen, 128*1024*1024);
assert.throws(() => contactveld(kop, delen, 100));
assert.throws(() => contactveld(kop, [delen[0].slice(0, -1), ...delen.slice(1)], 128*1024*1024));
for (const y of [6, 15, 16, 20, 25]) {
  const wand = cel(veld, 0, 15, y, 23), plafond = cel(veld, 0, 16, y, 24);
  // Gedeelde hoekcel voor (+x, -z) houdt één richting voor beide zijden.
  const hoek = cel(veld, 0, 15, y, 24);
  assert.equal(hoek & 31, 6); assert.ok(hoek >= 128);
  assert.equal(wand & 31, 14); assert.equal(plafond & 31, 5);
  assert.ok(wand >= 32 && plafond >= 32, 'Contact aan de binnenkant ontbreekt');
  assert.equal(cel(veld, 0, 14, y, 24), 0, 'Schaduw achter de wand');
  assert.equal(cel(veld, 0, 15, y, 16), 0, 'Schaduw te ver van het plafond');
  assert.equal(cel(veld, 0, 16, y, 23), 0, 'Schaduw in de lucht');
}
console.log('Binnenhoek, vrije achterzijde, bereik, richting en blokgrenzen kloppen.');

if (process.argv[2]) {
  const map = process.argv[2];
  const { contact3d } = JSON.parse(readFileSync(join(map, 'inhoud.json')));
  const delen = contact3d.map(({ merk, bytes }, k) => {
    const b = readFileSync(join(map, 'contact3d_' + k + '.bin'));
    assert.equal(b.length, bytes);
    assert.equal(createHash('sha1').update(b).digest('hex').slice(0, 10), merk);
    const r = inflateRawSync(b);
    return r.buffer.slice(r.byteOffset, r.byteOffset + r.length);
  });
  const a = contactveld(contact3d, delen, 128*1024*1024);
  console.log('Uitgepakte kaart in bytes', a.byteLength);
  for (const [k, [,,, b, d, h, s]] of GEBIEDEN.entries()) {
    const begin = b*d*h*(s/16)**3 + 8*(contact3d[k].groepen + contact3d[k].bladen);
    const tel = new Uint32Array(27);
    for (const q of new Uint8Array(delen[k], begin)) {
      const n = q & 31;
      if (!n || n > 26) throw Error('Onbekende normaal');
      tel[n]++;
    }
    const wand = tel[11]+tel[13]+tel[14]+tel[16];
    assert.ok(tel[5] > 0 && wand > 0 && tel[22] > 0);
    console.log(k, 'omlaag', tel[5], 'wand', wand, 'omhoog', tel[22], 'totaal', delen[k].byteLength - begin);
  }
}
