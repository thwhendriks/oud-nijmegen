// Leest de HDR-beelden van Blender, en maakt daaruit de lucht voor de kijker.
import { readFileSync } from 'node:fs';
import { deflateRawSync } from 'node:zlib';

/** Leest een Radiance-HDR (RGBE, met de gewone inpakking per regel). */
export function leesHdr(pad) {
  const b = readFileSync(pad);
  let i = 0, regel = '';
  const lijn = () => { const e = b.indexOf(10, i), s = b.toString('latin1', i, e); i = e + 1; return s; };
  do regel = lijn(); while (regel !== '');
  const [, h, w] = lijn().match(/-Y (\d+) \+X (\d+)/).map(Number), uit = new Float32Array(w * h * 3), rij = Buffer.alloc(w * 4);
  for (let y = 0; y < h; y++) {
    if (b[i] !== 2 || b[i + 1] !== 2) throw new Error('onbekende HDR-regel');
    i += 4;
    for (let k = 0; k < 4; k++) for (let x = 0; x < w;) {
      const n = b[i++];
      if (n > 128) { const v = b[i++]; for (let j = n - 128; j; j--) rij[x++ * 4 + k] = v; } else for (let j = n; j; j--) rij[x++ * 4 + k] = b[i++];
    }
    for (let x = 0; x < w; x++) { const f = rij[x * 4 + 3] ? 2 ** (rij[x * 4 + 3] - 136) : 0; for (let k = 0; k < 3; k++) uit[(y * w + x) * 3 + k] = rij[x * 4 + k] * f; }
  }
  return { w, h, uit };
}

/**
 * Een beeld met licht als eigen bestand voor de kijker (leesLicht in motor.js). Als gewone textuur werd het zachte verloop van de lucht in
 * blokjes van 4 x 4 punten verdeeld, en die zag je. Hier staat elk punt er zelf in: de logaritme van groen, en rood en blauw als verschil met
 * groen, alle drie als verschil met het punt links ervan. stap: stappen per stop. ruis: een halve stap, tegen strepen in een zacht verloop.
 */
function pak({ w, h, uit }, stap, ruis = () => 0) {
  const n = w * h, l = new Int16Array(n * 3), lg = (x) => Math.log2(Math.max(x, 2 ** -14)) * stap;
  let laag = 0;
  for (let i = 0; i < n; i++) {
    const g = lg(uit[i * 3 + 1]), v = Math.round(g + ruis(i)), r = Math.round(lg(uit[i * 3]) - g), b = Math.round(lg(uit[i * 3 + 2]) - g);
    l[i] = r; l[n + i] = v; l[2 * n + i] = b; laag = Math.min(laag, v, v + r, v + b);
  }
  const b = Buffer.alloc(16 + n * 6);
  new Int32Array(b.buffer, b.byteOffset, 4).set([w, h, stap, laag]);
  for (let k = 0; k < 3; k++) for (let i = k * n; i < (k + 1) * n; i++) {
    const s = i % w ? l[i] - l[i - 1] : l[i] - (k === 1 ? laag : 0), z = s < 0 ? -s * 2 - 1 : s * 2;
    b[16 + i] = z & 255; b[16 + 3 * n + i] = z >> 8;
  }
  return deflateRawSync(b, { level: 9 });
}

/** De lucht: alleen de hemel, met een randje onder de horizon; daaronder is het hemelbeeld van Blender effen. De kijker laat de onderste rij doorlopen. */
export function lucht(pad, breed = 2048, rand = 8) {
  const { w, uit } = leesHdr(pad), f = w / breed, hoog = breed / 2 / 2 + rand, a = new Float32Array(breed * hoog * 3);
  for (let y = 0; y < hoog; y++) for (let x = 0; x < breed; x++) for (let k = 0; k < 3; k++) {
    let som = 0;
    for (let j = 0; j < f; j++) for (let i = 0; i < f; i++) som += uit[((y * f + j) * w + x * f + i) * 3 + k];
    a[(y * breed + x) * 3 + k] = som / (f * f);
  }
  let toeval = 1936;
  // geen ruis in de onderste rij: die loopt door tot onder je voeten, en dan werd elke afwijking een streep van boven naar beneden
  return pak({ w: breed, h: hoog, uit: a }, 128, (i) => { if (i >= breed * (hoog - 1)) return 0; toeval = (Math.imul(toeval, 1664525) + 1013904223) >>> 0; return toeval / 4294967296 - 0.5; });
}

/** Een rondom-beeld voor de spiegeling: stappen van 1/16 stop zie je in een ruit niet. */
export const rondom = (beeld) => pak(typeof beeld === 'string' ? leesHdr(beeld) : beeld, 16);
