// node gereedschap/toets_glasverdeling.mjs: de verdeling op verschuiving (glasverdeling.js), zonder model of videokaart.
import assert from 'node:assert/strict';
import { ERVOOR, fout, stralen, verdeelGlas, verschuiving, volgMarges } from '../web/volledig/glasverdeling.js';
import { kiesGlas, pastBij } from '../web/volledig/rondkijk.js';
import { keer, kijk, omgekeerd, perspectief } from '../web/volledig/wiskunde.js';

const verhouding = 16 / 9, perRad = 360 / Math.tan(55 * Math.PI / 360), bijna = (a, b, ruim = 1e-6) => assert.ok(Math.abs(a - b) <= ruim, `${a} tegenover ${b}`);
const zicht = (oog, yaw) => keer(perspectief(55, verhouding, 0.08), kijk(oog, yaw, 0));
/** Een ruit zoals glasVoor hem geeft: vlak, oppervlakte in beeldpunten, de rand op het scherm en de diepte. */
const ruit = (sleutel, vlak, rand, pixels, diepte, meer = {}) => ({ sleutel, vlak, rand: [...rand], pixels, diepte, uitMidden: Math.max(0, rand[0], -rand[1]) ** 2, voorkant: true, ...meer });
const kies = (lijst, oog, yaw, n, beelden) => verdeelGlas(lijst.map((f) => ({ ...f, rand: [...f.rand] })), oog, n, zicht(oog, yaw), perRad, beelden);
const namen = (wil) => wil.map((f) => f.sleutel).sort().join(' ');

// De 4-meterproef: de etalage ligt 60 cm achter het portaal, de straal valt 12 graden schuin in en de staaf staat 3 m voor de ruit.
{
  const hoek = Math.atan(0.65 / 3), straal = { ver: 4 / Math.cos(hoek), sin: Math.sin(hoek) };
  bijna(verschuiving(straal, 0.6, perRad), (1.2 * Math.sin(hoek) * perRad) / (4 / Math.cos(hoek) + 3), 1e-9);
  assert.ok(verschuiving(straal, 0.6, perRad) > 14, 'meer dan een staaf van 14 cm op die afstand breed is');
  assert.equal(verschuiving({ ver: 4, sin: 0 }, 0.6, perRad), 0); assert.equal(verschuiving(straal, 0, perRad), 0);
  assert.ok(verschuiving(straal, 0.6, perRad, 30) < verschuiving(straal, 0.6, perRad) / 4, 'wat ver weg staat schuift nauwelijks');
}
// De stralen kloppen met de ruit: recht ervoor is de hoek nul, naar de rand toe neemt hij toe.
{
  const oog = [0, 2, 5], rij = stralen({ vlak: [0, 0, 1, 0], rand: [-1, 1, -1, 1] }, oog, omgekeerd(zicht(oog, 0)));
  assert.equal(rij.length, 9); bijna(rij[4].ver, 5); bijna(rij[4].sin, 0, 1e-6); assert.ok(rij[0].sin > 0.5 && rij[0].ver > 6);
  const u = 0.8 * verhouding * Math.tan(55 * Math.PI / 360), v = 0.8 * Math.tan(55 * Math.PI / 360); bijna(rij[8].ver, 5 * Math.hypot(1, u, v), 1e-6);
  assert.equal(fout(rij, 0, perRad), 0); assert.ok(fout(rij, 0.1, perRad) < fout(rij, 0.6, perRad) && fout(rij, 3, perRad) <= 1); assert.ok(fout(rij, -0.1, perRad) > fout(rij, 0.1, perRad), 'van een vlak erachter gaat het eerder mis');
}
const oog = [0, 2, 4], portaal = ruit('portaal', [0, 0, 1, 0.6], [-0.3, 0.1, -0.5, 0.5], 40000, 3.4), etalage = ruit('etalage', [0, 0, 1, 0], [0.1, 0.9, -0.4, 0.5], 60000, 4);
const zij = ruit('zij', [1, 0, 0, -6], [-1, -0.8, -0.3, 0.3], 9000, 7), klein = ruit('klein', [0.7, 0, 0.714, -30], [-0.6, -0.55, 0, 0.05], 300, 30);
// Is er plek, dan krijgt de etalage zijn eigen opname. De kleinste ruit maakt plaats, en het aantal blijft gelijk.
assert.equal(namen(kies([portaal, etalage, zij, klein], oog, 0, 3)), 'etalage portaal zij');
assert.equal(kies([portaal, etalage, zij, klein], oog, 0, 3).find((f) => f.sleutel === 'portaal').marge < 0.1, true, 'het portaal leent niet meer uit');
// Met maar één of twee plekken wint een grote ruit opzij van een tweede opname in dezelfde gevel.
assert.equal(namen(kies([portaal, etalage, ruit('zij', zij.vlak, [-0.9, -0.1, -0.8, 0.8], 150000, 7)], oog, 0, 2)).includes('zij'), true);
{ const [een] = kies([portaal, etalage], oog, 0, 1); assert.ok(een.marge > 0.6 && een.marge < 0.7, 'wie moet delen doet dat ook'); assert.ok(een.rand[0] <= -0.3 && een.rand[1] >= 0.9 && een.diepte === 3.4, 'de uitsnede bevat beide ruiten'); }
// Van ver of recht ervoor is de verschuiving klein: dan blijft één opname genoeg, ook als er plek over is.
assert.equal(kies([{ ...portaal, rand: [-0.03, 0.03, -0.03, 0.03], diepte: 79.4, pixels: 300 }, { ...etalage, rand: [-0.03, 0.03, -0.03, 0.03], diepte: 80, pixels: 400 }], [0, 2, 80], 0, 4).length, 1);
assert.equal(kies([portaal, etalage, zij, klein], oog, 0, 0).length, 0);
// Dichtbij leent het portaal niet van de etalage erachter: dan staat de gevel zelf in de spiegeling. Van ver is de verschuiving zo klein dat het wel kan.
{ const groot = ruit('etalage', [0, 0, 1, 0], [-0.9, 0.9, -0.8, 0.8], 600000, 4), klein2 = ruit('portaal', [0, 0, 1, 0.6], [-0.3, 0.1, -0.5, 0.5], 4000, 3.4), twee = kies([groot, klein2], oog, 0, 2), e = twee.find((f) => f.sleutel === 'etalage');
  assert.equal(twee.length, 2); assert.ok(twee.every((f) => f.uit < 0.1)); assert.ok(!pastBij(e, klein2) && pastBij({ ...e, uit: 0.7 }, klein2));
  const [ver] = kies([{ ...groot, rand: [-0.05, 0.05, -0.05, 0.05], diepte: 40 }, { ...klein2, rand: [-0.02, 0.02, -0.03, 0.03], diepte: 39.4, pixels: 300 }], [0, 2, 40], 0, 1); assert.ok(ver.sleutel === 'etalage' && ver.uit > 0.6 && ver.marge < 0.1); }
// Nooit meer dan gevraagd, geen dubbele, en zonder ruiten die delen dezelfde keuze als versie 7.
for (let n = 0; n <= 4; n++) { const wil = kies([portaal, etalage, zij, klein], oog, 0, n); assert.ok(wil.length <= n && new Set(wil).size === wil.length); }
{ const los = [etalage, zij, klein, ruit('ver', [0, 0, 1, -9], [-0.7, -0.2, -0.2, 0.2], 2500, 13)], k = (f) => los.map((x) => ({ ...x, rand: [...x.rand] })); for (const n of [1, 2, 3, 4]) assert.equal(namen(kies(los, oog, 0, n)), namen(kiesGlas(k(), oog, n))); }
// De kopgevel van de hal houdt zijn plek.
{ const hal = [0, 2, -20], kop = ruit('kop', [1, 0, 0, -58.5], [-0.02, 0.02, 0, 0.1], 60, 58, { kop: true }), wil = kies([kop, ...[1, 2, 3].map((i) => ruit(`r${i}`, [0, 0, 1, -25 - i * 4], [-0.5, 0.5, -0.5, 0.5], 50000, 5 + i * 4))], hal, 0, 3); assert.equal(wil[0].sleutel, 'kop'); assert.equal(wil[0].marge, 0); }

// Langzaam heen en weer rond de grens schakelt niet steeds om: wat een eigen opname heeft houdt hem langer dan wat er een wil.
{
  let heeft = [], wissels = 0, was = null; const grens = [];
  for (let i = 0; i < 1200; i++) {
    const afstand = 12 + 9 * Math.sin(i / 90) + 0.06 * Math.sin(i * 1.7), o = [0, 2, afstand], half = 2.4 / afstand, p = ruit('portaal', [0, 0, 1, 0.6], [-half, half, -half, half], 9e5 / afstand ** 2, afstand - 0.6), e = ruit('etalage', [0, 0, 1, 0], [half, 2.5 * half, -half, half], 9e5 / afstand ** 2, afstand);
    const wil = kies([p, e], o, 0, 3, heeft), nu = wil.length; if (was !== null && nu !== was) { wissels++; grens.push(afstand); }
    was = nu; heeft = wil.map((f) => ({ ...f, nu: [], gaat: false }));
  }
  assert.ok(wissels >= 2 && wissels <= 6, `${wissels} wissels`);
}
// De marge groeit meteen mee, maar krimpt pas als de ruit die zijn eigen opname krijgt die ook echt heeft. Aan de andere kant heeft dat geen invloed.
{
  const na = (b, doel, rij) => { const x = { ...b }; volgMarges(x, doel, [x, ...rij], 1 / 60); return x; }, b = { vlak: [0, 0, 1, 0.6], marge: 0.62, uit: 0.03 }, nieuw = { vlak: [0, 0, 1, 0], deel: 0.3, sterk: 0.2, nu: [] }, doel = { marge: 0.03, uit: 0.03 };
  assert.equal(na(b, doel, [nieuw]).marge, 0.62); assert.equal(na(b, doel, [{ ...nieuw, nu: undefined }]).marge, 0.62); assert.ok(na(b, doel, [{ ...nieuw, vlak: [0, 0, 1, 1.2] }]).marge < 0.62);
  const af = na(b, doel, [{ ...nieuw, deel: 1, sterk: 1 }]).marge; assert.ok(af < 0.62 && af > 0.5); assert.ok(na({ ...b, marge: 0.03 }, { marge: 0.62, uit: 0.03 }, []).marge > 0.1);
  assert.deepEqual(na({ vlak: b.vlak }, { marge: 0.4, uit: 0.2 }, []), { vlak: b.vlak, marge: 0.4, uit: 0.2 });
}
console.log(`Goed: verschuiving, stralen, keuze bij 0 tot 4 plekken, delen waar het kan (tot ${ERVOOR[0]} beeldpunten), kopgevel, marge en rustig schakelen.`);
