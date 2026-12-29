// Gebruik de ingepakte blokjes en dezelfde lezer als de bezoeker.
// node three/gereedschap/toets_ornament.mjs <delen of site/volledig/data> ramshoorn 244542
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { inflateRawSync } from 'node:zlib';
import { Model } from '../web/volledig/model.js';
import { standpunten } from '../web/volledig/lopen.js';

const [map, id, bron] = process.argv.slice(2);
assert(map && id && +bron > 0, 'Geef de datamap, ornamentsleutel en het aantal driehoeken van het bronmodel');
const inhoud = JSON.parse(readFileSync(join(map, 'inhoud.json'), 'utf8'));
const bytes = inflateRawSync(readFileSync(join(map, 'blokjes.bin')));
const m = new Model(inhoud, bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + bytes.length));
const delen = new Set(m.groepen.flatMap(({ naam }, i) => inhoud.groepen[naam].ornament === id ? [i] : []));
assert(delen.size, 'Geen groep in het uitgepakte model voor ' + id);
const vast = standpunten(inhoud.hal), alle = standpunten(inhoud.hal, inhoud.groepen);
assert.deepEqual(alle.slice(0, vast.length), vast, 'Bestaande standpunten zijn veranderd');
const { standpunt } = inhoud.groepen[m.groepen[[...delen][0]].naam];
const keuzes = alle.filter(p => p.naam === standpunt.naam);
assert.equal(keuzes.length, 1, 'Verwacht één knop voor ' + id);
assert.deepEqual(keuzes[0].pos, standpunt.pos);
assert(keuzes[0].detailFov > 0 && keuzes[0].detailFov < 90);
let fijn = 0, grof = 0, stap = 0, afstand = Infinity;
for (let i = 0; i < m.B; i++) {
  if (!delen.has(m.groep[i])) continue;
  const g = m.groepen[m.groep[i]];
  stap = Math.max(stap, ...g.stap);
  if (m.ouder[i] < 0) grof += m.nd[i] + 1;
  if (m.zelf[i] !== 0) continue;
  fijn += m.nd[i] + 1;
  const [x, y, z] = standpunt.doel;
  afstand = Math.min(afstand, Math.hypot(m.bol[i*4] - x, m.bol[i*4+1] - z, m.bol[i*4+2] + y));
}
console.log(id, { fijn, grof, stap_mm: stap * 1000, afstand_doel_m: afstand });
assert(afstand < 0.25, 'Kijkdoel ligt niet op het ornament');
assert(stap <= 1 / 32768, 'Te grof positieraster voor fijn snijwerk');
assert(fijn >= +bron, 'Het fijnste niveau heeft minder driehoeken dan de bronsculptuur');
assert(grof > 0 && grof < fijn, 'Geen lichtere vorm op afstand');
