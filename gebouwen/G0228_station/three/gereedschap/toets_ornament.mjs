// Gebruik de ingepakte blokjes en dezelfde lezer als de bezoeker.
// node three/gereedschap/toets_ornament.mjs <delen of site/volledig/data> ramshoorn 2460160
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { join } from 'node:path';
import { inflateRawSync } from 'node:zlib';
import { leesBlokjes } from './blokjes.mjs';
import { Model } from '../web/volledig/model.js';
import { standpunten } from '../web/volledig/lopen.js';

const [map, id, bron] = process.argv.slice(2);
assert(map && id && +bron > 0, 'Geef de datamap, ornamentsleutel en het aantal driehoeken van het bronmodel');
const inhoud = JSON.parse(readFileSync(join(map, 'inhoud.json'), 'utf8'));
const bytes = inflateRawSync(leesBlokjes(map, inhoud.vorm.kop));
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


// Elke keuze uit het foto-overzicht opent dezelfde knop, gericht op het bijbehorende dier.
if (id === 'ramshoorn' && (delen.size > 1 || +bron === 2460160)) {
  const posities = new Map([...delen].map(i => [inhoud.groepen[m.groepen[i].naam].ornament_plek, i]));
  assert.equal(posities.size, 8);
  assert.equal(delen.size, 8);
  assert.equal(Object.keys(standpunt.aanzichten).length, 12);
  for (const rij of ['n', 'z']) for (const nr of [1, 2, 3, 4]) {
    const plek = rij + nr, groep = posities.get(plek);
    assert(groep !== undefined, 'Ontbrekend kapiteel ' + plek);
    const x = rij === 'n' ? 5.125 : -5.125, y = [0, 1.9245, 4.986, 10.602, 13.8097][nr];
    for (const s of [-1, 1]) {
      const sleutel = plek + (s < 0 ? '-plein' : '-perron');
      const blind = (nr === 1 && s < 0) || (nr === 4 && s > 0);
      assert.equal(Object.hasOwn(standpunt.aanzichten, sleutel), !blind);
      if (blind) continue;
      const punten = standpunten(inhoud.hal, inhoud.groepen, sleutel);
      const keuze = punten.find(p => p.naam === standpunt.naam);
      assert.deepEqual(keuze.pos, standpunt.aanzichten[sleutel].pos);
      assert(Math.hypot(keuze.doel[0] - x, keuze.doel[1] - y - s * .355, keuze.doel[2] - 4.914) < .02);
      assert((keuze.pos[1] - y) * s > .8, 'Verkeerde kijkrichting bij ' + sleutel);
      let aantal = 0;
      for (let i = 0; i < m.B; i++) {
        if (m.groep[i] !== groep || m.zelf[i] !== 0) continue;
        const [a, h, g] = m.bol.subarray(i * 4, i * 4 + 3);
        if (Math.abs(a-x) < .33 && (-g-y)*s > .265 && h > 4.76 && h < 5.137) aantal += m.nd[i] + 1;
      }
      console.log(sleutel, aantal, 'driehoeken rond de kop');
      assert(aantal > 40000, 'Het detail van de nieuwe kop ontbreekt bij ' + sleutel);
    }
  }
  assert.deepEqual(standpunten(inhoud.hal, inhoud.groepen, 'onbekend'), alle);
}
