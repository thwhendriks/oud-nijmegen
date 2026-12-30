// Zet het model uit de GLB's om naar platte tabellen, voor het lichtprogramma (licht/licht.swift).
//
//   node licht_vorm.mjs            THREE_UIT (scene.json, *.glb) -> THREE_LICHT/vorm.bin en vorm.json
//
// Per groep: plek en normaal per hoekpunt (3 x f32), de lichtkaart-indeling (2 x f32, alleen soort lm), de driehoeken (u32) en de
// gebakken kleur per texel of per hoekpunt (4 x u8, sRGB; de laatste is 0 waar niets gebakken is).
// In vorm.json per groep: kleur (het matte deel van de kleur van het materiaal, zoals in de tegel), echt (wat er gemiddeld werkelijk gebakken
// is, met vuil en roet: daarmee kaatst het licht verder), glans en ruw (wat het vlak spiegelt).
// hemel.bin: het hemelbeeld van de bak (hemel.hdr), verkleind tot 1024 x 512, 4 x f32 per pixel.
import { existsSync, mkdirSync, openSync, closeSync, readFileSync, writeFileSync, writeSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { inflateRawSync } from 'node:zlib';
import { leesHdr } from './hdr.mjs';
import { leesZone } from './vorm_lezen.mjs';

const HIER = dirname(fileURLToPath(import.meta.url)), THREE_MAP = join(HIER, '..');
const UIT = resolve(process.env.THREE_UIT || join(THREE_MAP, 'uit'));
const NAAR = resolve(process.env.THREE_LICHT || join(THREE_MAP, 'licht'));


/** Leest een npz van numpy: een zip met per tabel een npy-bestand. */
function leesNpz(pad) {
  const b = readFileSync(pad), uit = {};
  let e = b.length - 22; while (b.readUInt32LE(e) !== 0x06054b50) e--;
  for (let n = b.readUInt16LE(e + 10), i = b.readUInt32LE(e + 16); n; n--) {
    const wijze = b.readUInt16LE(i + 10), lang = b.readUInt32LE(i + 20), ln = b.readUInt16LE(i + 28), lx = b.readUInt16LE(i + 30), lc = b.readUInt16LE(i + 32), hoofd = b.readUInt32LE(i + 42);
    const naam = b.toString('latin1', i + 46, i + 46 + ln).replace('.npy', ''), van = hoofd + 30 + b.readUInt16LE(hoofd + 26) + b.readUInt16LE(hoofd + 28);
    const d = wijze ? inflateRawSync(b.subarray(van, van + lang)) : b.subarray(van, van + lang), kop = d[6] > 1 ? 12 : 10, begin = kop + (d[6] > 1 ? d.readUInt32LE(8) : d.readUInt16LE(8)), tekst = d.toString('latin1', kop, begin);
    uit[naam] = { soort: tekst.match(/'descr': '([^']+)'/)[1], vorm: tekst.match(/'shape': \(([^)]*)\)/)[1].split(',').filter((x) => x.trim()).map(Number), d: d.subarray(begin) };
    i += 46 + ln + lx + lc;
  }
  return uit;
}
const vanHalf = (h) => { const m = h & 1023, x = (h >> 10) & 31, w = x ? (1 + m / 1024) * 2 ** (x - 15) : m * 2 ** -24; return h & 32768 ? -w : w; };
const srgb8 = (x) => Math.round(255 * Math.min(1, Math.max(0, x <= 0.0031308 ? 12.92 * x : 1.055 * x ** (1 / 2.4) - 0.055)));
const LIN = Float32Array.from({ length: 256 }, (_, c) => (c / 255 <= 0.04045 ? c / 255 / 12.92 : ((c / 255 + 0.055) / 1.055) ** 2.4));
const TABEL = Uint8Array.from({ length: 65536 }, (_, h) => srgb8(vanHalf(h)));

/** De gebakken kleur, met de bovenste rij eerst. De tabellen van Blender beginnen onderaan. */
function kleurkaart(naam, px) {
  const pad = join(UIT, 'kleur', `${naam}.npz`);
  if (!existsSync(pad)) return null;
  const { masker, kleur } = leesNpz(pad), uit = new Uint8Array(px * px * 4);
  if (kleur.soort !== '<f2' || masker.vorm[0] !== px) throw new Error(`${naam}: onverwachte kleurtabel`);
  const h = new Uint16Array(kleur.d.buffer.slice(kleur.d.byteOffset, kleur.d.byteOffset + kleur.d.byteLength));
  for (let i = 0, k = 0; i < px * px; i++) if (masker.d[i]) {
    const o = ((px - 1 - Math.floor(i / px)) * px + (i % px)) * 4;
    uit[o] = TABEL[h[k * 3]]; uit[o + 1] = TABEL[h[k * 3 + 1]]; uit[o + 2] = TABEL[h[k * 3 + 2]]; uit[o + 3] = 255; k++;
  }
  return uit;
}

mkdirSync(NAAR, { recursive: true });
const manifest = JSON.parse(readFileSync(join(UIT, 'scene.json'), 'utf8'));
const fd = openSync(join(NAAR, 'vorm.bin'), 'w'), groepen = [];
let plek = 0;
const schrijf = (a) => { const van = plek, b = Buffer.from(a.buffer, a.byteOffset, a.byteLength); writeSync(fd, b); plek += b.length; return van; };
for (const zone of ['buiten', 'binnen']) for (const { naam, info, pos, nor, uv1, kleur, idx } of await leesZone(UIT, zone, manifest)) {
  const n = pos.length / 3, mat = manifest.materialen[info.mat];
  // Materialen met een eigen kaart op ware grootte hebben hun kleur daar al; de rest krijgt de grove verschillen (vuil, roet) bij het licht.
  let kl = null;
  if (info.soort === 'lm' && mat?.tegel?.coord !== 'lm') kl = kleurkaart(naam, info.lm.px);
  if (kleur) { kl = new Uint8Array(n * 4).fill(255); for (let i = 0; i < n; i++) for (let k = 0; k < 3; k++) kl[i * 4 + k] = srgb8(kleur[i * 3 + k]); }
  let opp = 0;                              // m2
  const som = [0, 0, 0, 0], tel = (i, w) => { for (let k = 0; k < 3; k++) som[k] += w * LIN[kl[i * 4 + k]]; som[3] += w; };
  if (kl && !kleur) for (let i = 0; i < kl.length / 4; i++) if (kl[i * 4 + 3]) tel(i, 1);
  for (let t = 0; t < idx.length; t += 3) {
    const [a, b, c] = [idx[t] * 3, idx[t + 1] * 3, idx[t + 2] * 3], u = [0, 1, 2].map((k) => pos[b + k] - pos[a + k]), v = [0, 1, 2].map((k) => pos[c + k] - pos[a + k]);
    const deel = Math.hypot(u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]) / 2;
    opp += deel; if (kleur) for (let k = 0; k < 3; k++) tel(idx[t + k], deel);
  }
  // De bak geeft van een metaal alleen het matte deel van de kleur. In een tegel zit dat al zo, in een vaste kleur nog niet.
  const vast = mat?.kleur ?? [0.5, 0.5, 0.5], metaal = mat?.metaal ?? 0, mats = mat?.tegel ? vast : vast.map((x) => x * (1 - metaal)), dof = /gras$/.test(info.mat) ? 1 : mat?.dof ?? 0;
  const echt = som[3] ? som.slice(0, 3).map((x) => x / som[3]) : mats;
  // Bij een vaste kleur en volledig metaal is het matte deel nul. De oorspronkelijke kleur
  // is de grenswaarde van de glans. Terugrekenen uit nul gaf 0/0 bij het glas van de telefooncel.
  const glans = metaal === 1 && !mat?.tegel ? vast : mats.map((x) => 0.04 * (1 - dof) * (1 - metaal) + (x / (1 - metaal)) * metaal);
  if (!glans.every(Number.isFinite)) throw new Error(naam + ': ongeldige glans voor de lichtberekening');
  groepen.push({ naam, zone, opp: Math.round(opp * 100) / 100, mat: info.mat, soort: info.soort, px: info.lm?.px ?? 0, nv: n, ni: idx.length, pos: schrijf(pos), nor: schrijf(nor), uv: uv1 ? schrijf(uv1) : -1, idx: schrijf(idx), kl: kl ? schrijf(kl) : -1, kleur: mats, echt, glans, ruw: mat?.tegel?.ruw_gemiddeld ?? mat?.ruw ?? 0.6, gloed: mat?.gloed ?? [0, 0, 0] });
}
closeSync(fd);

{
  const { w, h, uit } = leesHdr(join(UIT, 'hemel.hdr')), W = 1024, H = 512, sx = w / W, sy = h / H, klein = new Float32Array(W * H * 4);
  for (let y = 0; y < H; y++) for (let x = 0; x < W; x++) {
    for (let j = 0; j < sy; j++) for (let i = 0; i < sx; i++) for (let k = 0; k < 3; k++) klein[(y * W + x) * 4 + k] += uit[((y * sy + j) * w + x * sx + i) * 3 + k] / (sx * sy);
    klein[(y * W + x) * 4 + 3] = 1;
  }
  writeFileSync(join(NAAR, 'hemel.bin'), Buffer.from(klein.buffer));
}
writeFileSync(join(NAAR, 'vorm.json'), JSON.stringify({ zon: manifest.zon, hemel_vlak: manifest.hemel_vlak, groepen }));
console.log(`${groepen.length} groepen, ${(groepen.reduce((s, g) => s + g.ni, 0) / 3e6).toFixed(2)} miljoen driehoeken, ${(plek / 1e6).toFixed(0)} MB`);
