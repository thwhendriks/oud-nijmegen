// Maakt web/volledig/sterren_data.js: de sterren en de Melkweg voor de nachtlucht van de volledige kijker.
//   npm pack d3-celestial@0.7.35 && tar xzf d3-celestial-0.7.35.tgz && node sterren.mjs package
// Bron: d3-celestial van Olaf Frohn (BSD-3-Clause). De sterren daarin komen uit XHIP (Anderson en Francis, 2012), een bewerking van de
// catalogus van de satelliet Hipparcos; de Melkweg staat erin als vijf omtrekken, van flauw naar helder. Alleen nodig als de bron verandert: het
// pakket is 51 MB, daarom staat de uitkomst (0,1 MB) in git en het pakket niet bij de afhankelijkheden.
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const [pakket] = process.argv.slice(2), WEB = join(dirname(fileURLToPath(import.meta.url)), '../web/volledig'), RAD = Math.PI / 180;
if (!pakket) throw new Error('geef de map van d3-celestial (0.7.35)');
const lees = (n) => JSON.parse(readFileSync(join(pakket, 'data', n), 'utf8')), klem = (x, a, b) => Math.min(b, Math.max(a, x));

// Per ster acht bytes: de richting op de hemelbol van 2000 (x naar het lentepunt, z naar de noordpool; int16), helderheid en kleur (B-V).
// Helderste eerst: een zuinig toestel tekent alleen het begin.
const sterren = lees('stars.6.json').features.map((f) => ({ a: f.geometry.coordinates[0] * RAD, d: f.geometry.coordinates[1] * RAD, mag: +f.properties.mag, bv: Number.isFinite(parseFloat(f.properties.bv)) ? parseFloat(f.properties.bv) : 0.6 }))
  .filter((s) => Number.isFinite(s.mag) && s.d > -39 * RAD).sort((a, b) => a.mag - b.mag);          // wat zuidelijker staat komt in Nijmegen nooit op
const uit = Buffer.alloc(sterren.length * 8);
sterren.forEach((s, i) => {
  [Math.cos(s.d) * Math.cos(s.a), Math.cos(s.d) * Math.sin(s.a), Math.sin(s.d)].forEach((v, k) => uit.writeInt16LE(Math.round(v * 32767), i * 8 + k * 2));
  uit[i * 8 + 6] = Math.round(klem((s.mag + 2) / 9, 0, 1) * 255); uit[i * 8 + 7] = Math.round(klem((s.bv + 0.5) / 3, 0, 1) * 255);
});

// De Melkweg als plaatje: breed is de rechte klimming, hoog de declinatie (onderaan de zuidpool). Per kolom tellen hoe vaak je vanaf de zuidpool een omtrek
// kruist: bij een oneven aantal zit je erin. Zo maakt het niet uit dat de band om de hele hemel loopt.
const B = 256, H = 128, FIJN = 2, b = B * FIJN, h = H * FIJN, buiten = new Float32Array(b * h), binnen = new Float32Array(b * h);
for (const f of lees('mw.json').features) {
  const som = f.id === 'ol1' ? buiten : binnen;
  const kruis = Array.from({ length: b }, () => []);
  for (const vlak of f.geometry.coordinates) for (const ring of vlak) for (let i = 0; i < ring.length; i++) {
    const [x0, y0] = ring[i], [x1r, y1] = ring[(i + 1) % ring.length], dx = (((x1r - x0 + 540) % 360) + 360) % 360 - 180;
    if (!dx) continue;
    const p0 = (x0 / 360) * b - 0.5, p1 = ((x0 + dx) / 360) * b - 0.5, [laag, hoog] = p0 < p1 ? [p0, p1] : [p1, p0];
    for (let k = Math.ceil(laag); k < hoog; k++) kruis[((k % b) + b) % b].push(y0 + ((k - p0) / (p1 - p0)) * (y1 - y0));
  }
  kruis.forEach((lijst, i) => { lijst.sort((p, q) => p - q); for (let j = 0; j < h; j++) { const dec = ((j + 0.5) / h) * 180 - 90; if (lijst.filter((y) => y < dec).length % 2) som[j * b + i]++; } });
}
// De omtrekken zijn trappen. Vervaagd is het een gloed, met de donkere stofbanden er nog in: de buitenste ruim, want die loopt in het echt zonder rand in de
// lucht over, de andere over ruim een graad.
function vervaag(som, graden) {
  const straal = graden / (180 / h), zacht = new Float32Array(b * h);
  for (let j = 0; j < h; j++) {
    const rek = 1 / Math.max(0.05, Math.cos((((j + 0.5) / h) * 180 - 90) * RAD)), rx = Math.min(b / 2 - 1, Math.ceil(2.5 * straal * rek)), ry = Math.ceil(2.5 * straal);
    for (let i = 0; i < b; i++) {
      let s = 0, g = 0;
      for (let y = -ry; y <= ry; y++) { if (j + y < 0 || j + y >= h) continue; for (let x = -rx; x <= rx; x++) { const w = Math.exp((-0.5 * ((x / rek) ** 2 + y * y)) / straal ** 2); s += w * som[(j + y) * b + ((i + x + b) % b)]; g += w; } }
      zacht[j * b + i] = s / g;
    }
  }
  return zacht;
}
const ruim = vervaag(buiten, 4), fijn = vervaag(binnen, 1.3), zacht = ruim.map((v, i) => v + fijn[i]);
const melk = Buffer.alloc(B * H);
for (let j = 0; j < H; j++) for (let i = 0; i < B; i++) { let s = 0; for (let y = 0; y < FIJN; y++) for (let x = 0; x < FIJN; x++) s += zacht[(j * FIJN + y) * b + i * FIJN + x]; melk[j * B + i] = Math.round(klem(s / FIJN ** 2 / 5, 0, 1) * 255); }

const licentie = readFileSync(join(pakket, 'LICENSE'), 'utf8').trim().split('\n').map((r) => `// ${r}`.trimEnd()).join('\n');
writeFileSync(join(WEB, 'sterren_data.js'), `// Gemaakt door gereedschap/sterren.mjs uit d3-celestial 0.7.35; de sterren komen uit XHIP (Anderson en Francis, 2012), naar Hipparcos.
// Niet met de hand wijzigen.
//
${licentie}
/** ${sterren.length} sterren tot helderheid 6, de helderste eerst, acht bytes per ster (zie sterren.mjs). */
export const STERREN = '${uit.toString('base64')}';
/** De Melkweg, ${B} bij ${H}, een byte per punt. */
export const MELKWEG = { breed: ${B}, hoog: ${H}, data: '${melk.toString('base64')}' };
`);
console.log(`${sterren.length} sterren, helderste ${sterren[0].mag}, zwakste ${sterren.at(-1).mag}; Melkweg hoogste ${Math.max(...melk)}, gemiddeld ${(melk.reduce((p, q) => p + q, 0) / melk.length).toFixed(1)}`);
if (process.env.PGM) writeFileSync(process.env.PGM, Buffer.concat([Buffer.from(`P5 ${B} ${H} 255\n`), melk]));
