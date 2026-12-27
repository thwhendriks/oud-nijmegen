// Zet een kopie van de invoer van het lichtprogramma op een andere zonnestand:  node zonnestand.mjs <map> <nieuwe map> <azimut> <hoogte>
// Alleen vorm.json verandert; de grote bestanden zijn verwijzingen. De sterkte blijft die van de bak: de vergelijking gaat over de verdeling.
import { mkdirSync, rmSync, readFileSync, readdirSync, symlinkSync, writeFileSync, existsSync } from 'node:fs';
import { join, resolve } from 'node:path';
// Met 'alleen-lampen' als vijfde woord is de hemel zwart (licht_raster.py lampen). Lamplicht als verschil van twee berekeningen geeft 's nachts te veel ruis:
// een honderdste van de hemel overdag is dan al honderd keer zo fel als de hemel zelf.
const [van, naar, azimut, hoogte, lampen] = process.argv.slice(2), RAD = Math.PI / 180, a = (azimut - 14) * RAD, h = hoogte * RAD;       // as: zie weer.js
mkdirSync(naar, { recursive: true });
const v = JSON.parse(readFileSync(join(van, 'vorm.json')));
v.zon.richting = [Math.cos(a) * Math.cos(h), Math.sin(h), Math.sin(a) * Math.cos(h)];
writeFileSync(join(naar, 'vorm.json'), JSON.stringify(v));
for (const f of readdirSync(van)) if (/^(vorm|hemel|kanten)\./.test(f) && f !== 'vorm.json' && !existsSync(join(naar, f))) symlinkSync(resolve(van, f), join(naar, f));
if (lampen === 'alleen-lampen') { const b = readFileSync(join(van, 'hemel.bin')), f = new Float32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length)).map((x, i) => (i % 4 < 3 ? x * 1e-7 : x)); rmSync(join(naar, 'hemel.bin'), { force: true }); writeFileSync(join(naar, 'hemel.bin'), Buffer.from(f.buffer)); }
console.log(naar, v.zon.richting.map((x) => x.toFixed(3)).join(' '));
