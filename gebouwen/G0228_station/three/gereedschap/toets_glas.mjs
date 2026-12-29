// node gereedschap/toets_glas.mjs — alleen meetkunde en keuzes, zonder model of videokaart.
import assert from 'node:assert/strict';
import { glasBlok, glasCamera, glasBlik, kiesGlas, kopBlik, glasVoor, volgendeBlik, vooruit, gedekt, mengOpnamen, volgSterkte, vrijeLaag, Rondkijk } from '../web/volledig/rondkijk.js';
import { Model } from '../web/volledig/model.js';
import { Ruimten } from '../web/volledig/ruimten.js';
import { KOPGEVEL, LAGEN, PEIL, RUIMTEN, SPIEGELS } from '../web/volledig/shaders.js';
import { inprod, keer, keerPunt, kijk, min, omgekeerd, perspectief, plus } from '../web/volledig/wiskunde.js';

function gelijk(a, b) { assert.ok(Math.abs(a - b) < 1e-8, a + ' tegenover ' + b); }
const verhouding = 16 / 9;
for (const yaw of [0, Math.PI, Math.PI / 2, -Math.PI / 2, 0.81]) {
  const n = [Math.sin(yaw), 0, Math.cos(yaw)], d = 3.75, vlak = [...n, d];
  const p = plus([0, 2, 0], n, d), oog = plus(p, n, 4);
  const z = { oog, yaw: yaw + 0.12, pitch: 0.14, rol: 0.04, fov: 63, schuif: [-0.12, 0.05] };
  const echt = keer(perspectief(z.fov, verhouding, 0.08, z.schuif), kijk(oog, z.yaw, z.pitch, z.rol));
  const cam = glasCamera(z, vlak, verhouding, 0.001, -0.003);
  gelijk(inprod(n, cam.oog), d - 4);
  for (const afstand of [0.01, 0.05, 2.5, 65]) {
    const punt = plus(plus(p, [n[2], 0.6, -n[0]], 0.55), n, afstand);
    // Het reële punt in de spiegelcamera valt op het spiegelpunt in het gewone beeld.
    const spiegel = keerPunt(echt, plus(punt, n, -2 * afstand)), beeld = keerPunt(cam.vp, punt);
    gelijk(beeld[0] * -1.18, spiegel[0]); gelijk(beeld[1] * 1.18, spiegel[1]); gelijk(beeld[3], spiegel[3]);
    const [x, y, diepte, w] = keerPunt(cam.schud, punt);
    assert.equal(diepte <= w && diepte > 0, afstand >= 0.045);
    const [a, b, c, k, f] = cam.diepte;
    gelijk((a * x / w + b * y / w + c - (1 - diepte / w) * k) * f, 1 / w);

    // Na een stap opzij wijst de nieuwe straal nog naar dezelfde plek in de oude opname.
    const ruit = plus(p, [n[2], 0, -n[0]], 0.18);
    const start = keerPunt(cam.vp, ruit), straal = keerPunt(cam.vp, min(punt, ruit), 0);
    for (const i of [0, 1]) {
      const ver = straal[i] / straal[3];
      gelijk(ver + (start[i] - ver * start[3]) / w, beeld[i] / w);
    }
  }
}

// Horizontaal portaalglas en schuine dakramen spiegelen ook de hoogte.
// Midden, snijvlak en de terugprojectie moeten aan beide zijden kloppen.
for (const hoek of [-Math.PI / 2, -0.69, 0.69, Math.PI / 2]) {
  const x = Math.cos(hoek), y = Math.sin(hoek);
  const vlak = [x, y, 0, 7], oog = [10 * x, 10 * y, -2];
  const stand = { oog, yaw: Math.PI / 2, pitch: -hoek, fov: 55 };
  const spiegel = glasCamera(stand, vlak, verhouding);
  gelijk(inprod(spiegel.oog, vlak), 4);
  const punt = [7 * x, 7 * y, -2], midden = keerPunt(spiegel.vp, punt);
  gelijk(midden[0], 0); gelijk(midden[1], 0); gelijk(midden[3], 3);
  const beeld = keer(perspectief(55, verhouding, 0.08), kijk(oog, stand.yaw, stand.pitch));
  assert.ok(gedekt({ nu: spiegel.vp, vlak }, [-1, 1, -1, 1], omgekeerd(beeld)));
  for (const afstand of [0.01, 0.12, 4]) {
    const [u, v, diep, w] = keerPunt(spiegel.schud, plus(punt, vlak, afstand));
    assert.equal(diep <= w && diep > 0, afstand >= 0.045);
    const [a, b, c, k, f] = spiegel.diepte;
    gelijk((a * u / w + b * v / w + c - (1 - diep / w) * k) * f, 1 / w);
  }
}

// Twee driehoeken vormen samen één ruit. De indices volgen na de gepakte punten.
const data = new ArrayBuffer(40);
new Uint32Array(data).set([0, 0, 2, 0, 2 + (2 << 16), 0, 2 << 16, 0]);
new Uint8Array(data, 32).set([0, 1, 2, 2, 3, 0]);
const blok = glasBlok({ groepen: [{ stap: [1, 1, 1], woorden: 2 }], groep: [0], hoek: [8], punt: [0], np: [3], nd: [1], o: [-1, -1, 0] }, 0, data);
assert.equal(blok.length, 2);
const motor = { keus: { trek: [0, 0, 6], plekB: [1], telB: [1], lijst: [0] }, glasBlokken: new Map([[0, blok]]), stof: [{ scherp: true }], meting: { gpu: 10 }, nr: 1 };
const oog = [0, 0, 4], kijkVan = (o, y) => keer(perspectief(60, verhouding, 0.08), kijk(o, y, 0)), vp = kijkVan(oog, 0);
const voor = glasVoor(motor, oog, vp, 600);
assert.equal(voor.length, 1); gelijk(voor[0].pixels, 90000);
const achter = [0, 0, -4], terug = kijkVan(achter, Math.PI);
assert.equal(glasVoor(motor, achter, terug, 600)[0].vlak[2], -1);
motor.stof[0].dikte = true;
assert.equal(glasVoor(motor, achter, terug, 600).length, 0);
const diep = new Float32Array(PEIL[0] * PEIL[1]).fill(0.08 / 2);
const inBeeld = new Set();
assert.equal(glasVoor(motor, oog, vp, 600, { vp, diep, nabij: 0.08 }, inBeeld).length, 0);
assert.ok(inBeeld.has(voor[0].sleutel));
inBeeld.clear();
assert.equal(glasVoor(motor, oog, kijkVan(oog, Math.PI), 600, null, inBeeld).length, 0);
assert.equal(inBeeld.size, 0);
assert.equal(glasVoor(motor, oog, vp, 600, { vp, diep: diep.fill(0), nabij: 0.08 }).length, 1);

// Recht voor het glas en dan wegdraaien. Het midden van beide driehoeken
// ligt hier buiten beeld. Zolang een rand zichtbaar is moet de opname blijven.
const vlakbij = [0, 0, 0.12], vlakVoor = kijkVan(vlakbij, 0);
const vol = glasVoor(motor, vlakbij, vlakVoor, 600);
assert.equal(vol.length, 1);
gelijk(vol[0].pixels, 4 * 600 ** 2 / (vlakVoor[0] * vlakVoor[5]));
let vorige = Infinity;
for (let i = 0; i <= 160; i++) {
  const pos = [0.8 + i * 0.005, 0, 0.12];
  const rand = glasVoor(motor, pos, kijkVan(pos, 0), 600)[0]?.pixels ?? 0;
  assert.ok(rand <= vorige + 1e-5);
  vorige = rand;
}
assert.equal(vorige, 0);
for (let i = 0; i <= 180; i++) {
  const u = glasVoor(motor, oog, kijkVan(oog, i * Math.PI / 180), 600);
  assert.equal(!!u.length, i < 60);
}
const recht = { oog: [0, 0, 0.15], yaw: -Math.PI + 0.01, pitch: 0 };
const stap = vooruit(recht, { ...recht, oog: [0, 0, 0.25], yaw: Math.PI - 0.01 }, [0, 0, 1, 0], 0.05, 0.02);
gelijk(stap.oog[2], 0.08); gelijk(stap.yaw - recht.yaw, 0.05);
assert.deepEqual(vooruit({ ...recht, stil: true }, stap, [0, 0, 1, 0], 0.05, 0.02).oog, recht.oog);

// Bij een draai om het oog past dezelfde ruit nog in de oorspronkelijke
// opname, ook al is de kijkhoek meer dan 40 graden veranderd.
const camera = { oog, yaw: 0, pitch: 0, fov: 60 };
const spiegel = { vlak: voor[0].vlak, nu: glasCamera(camera, voor[0].vlak, verhouding).vp };
for (const graden of [-47, -38, -15, 0, 15, 38, 47]) {
  const v = kijkVan(oog, graden * Math.PI / 180), ruit = glasVoor(motor, oog, v, 600)[0];
  assert.ok(gedekt(spiegel, ruit.rand, omgekeerd(v)));
  if (graden) assert.ok(!gedekt(spiegel, [-1, 1, -1, 1], omgekeerd(v)));
}
// Bij het omkeren blijft de middenstraal liggen, de buitenste
// stralen passen in de bredere uitsnede van dezelfde textuur.
const ruimer = glasCamera(camera, spiegel.vlak, verhouding, 0, 0, 1.58);
assert.ok(gedekt({ ...spiegel, nu: ruimer.vp }, [-1.34, 1.34, -1.34, 1.34], omgekeerd(vp)));
assert.ok(!gedekt(spiegel, [-1.34, 1.34, -1.34, 1.34], omgekeerd(vp)));
gelijk(keerPunt(ruimer.vp, [0, 0, 0])[0], 0);
gelijk(keerPunt(ruimer.vp, [0, 0, 0])[1], 0);

// Als alleen de nieuwe opname bruikbaar is, komt er geen pixel van de
// vorige standplaats bij. Een grote stap achteruit werkt ook andersom.
const paar = { vlak: spiegel.vlak, deel: 1, vorigOog: [4, 0, 4], oog };
assert.equal(mengOpnamen(paar, oog, 0.3)[1], 1);
assert.equal(mengOpnamen(paar, paar.vorigOog, 0.3)[1], 0);
assert.deepEqual(mengOpnamen(paar, [40, 0, 4], 0.3), [0, 1]);
assert.deepEqual(mengOpnamen({ ...paar, vorigOog: [0.1, 0, 4] }, oog, 0.3), [1, 0.3]);

// Begin meteen aan de nieuwe opname als de oude aan het verlopen is.
// Als beide opnamen nog volledig geldig zijn blijft het mengritme gelijk.
const recenter = { ...paar, vorigOog: [1.6, 0, 4] };
const [bijdrage, aandeelVers] = mengOpnamen(recenter, oog, 0);
assert.ok(bijdrage > 0.6 && aandeelVers > 0 && aandeelVers < 1);
gelijk(mengOpnamen({ ...paar, vorigOog: [0.2, 0, 4] }, oog, 0)[1], 0);

// Vlak langs de verlengde lijn van een kopruit, op vier meter van
// het glas zelf. Dezelfde stap vlak voor echt dichtbij glas is te groot.
gelijk(voor[0].diepte, 4);
for (const kant of [-1, 1]) {
  const rand = { vlak: [kant, 0, 0, 0], oog: [1.4 * kant, 0, 0], deel: 1 };
  const pos = [0.6 * kant, 0, 0];
  gelijk(mengOpnamen({ ...rand, diepte: 4 }, pos, 1, 0.26)[0], 1);
  gelijk(mengOpnamen({ ...rand, diepte: 0.6 }, pos, 1, 0.26)[0], 0);
  gelijk(mengOpnamen({ ...rand, diepte: 4 }, [0.6 * kant, 0, 3], 1)[0], 0);
}

// Vooruitkijken volgt de korte boog door de grens bij ±π. Bij stilstand,
// sprongen en een lang onderbroken beeld vervalt de oude draairichting.
for (const kant of [-1, 1]) {
  const z = { yaw: kant * (0.01 - Math.PI), pitch: 0, fov: 55 };
  const was = { yaw: -z.yaw, pitch: 0 };
  const blik = volgendeBlik(z, was, 1 / 60);
  assert.ok(kant * (blik.yaw - z.yaw) > 0 && Math.abs(blik.yaw - z.yaw) < 1.1);
  const rit = volgendeBlik(z, was, 1 / 60, 0.53);
  assert.ok(kant * (rit.yaw - z.yaw) > 0 && Math.abs(rit.yaw - z.yaw) < Math.abs(blik.yaw - z.yaw));
  assert.equal(volgendeBlik(z, z, 1 / 60), null);
  assert.equal(volgendeBlik({ ...z, stil: true }, was, 1 / 60), null);
  assert.equal(volgendeBlik({ ...z, meteen: true }, was, 1 / 60), null);
  assert.equal(volgendeBlik(z, was, 0.1), null);
}

// Na een gemiste opname mag de nieuwe geleidelijk terugkomen. Het
// verleden mag een inmiddels ongeldige opname nooit in beeld houden.
for (const fps of [30, 60, 120]) {
  const ruit = { sterk: 1 };
  gelijk(volgSterkte(ruit, 0, 1 / fps), 0);
  for (let i = 0; i < fps; i++) {
    const vorige = ruit.sterk;
    assert.ok(volgSterkte(ruit, 1, 1 / fps) - vorige <= 5.8 / fps + 1e-8);
  }
  gelijk(ruit.sterk, 1);
}
const verweg = { ...recht, oog: [0.26, 0, 10], yaw: 0 };
const vlug = vooruit(verweg, { ...verweg, oog: [0, 0, 10] }, [0, 0, 1, 0], 0.05, 1 / 60);
gelijk(vlug.oog[0], 1.04);

// Tien afzonderlijke vlakken op twee meter van elkaar in beeld. Nooit meer dan één opname per stap en geen
// herhaling bij onveranderde camera en vast licht.
motor.glasBlokken.set(0, Array.from({ length: 10 }, (_, i) => ({ ...blok[0], d: -2 * i, punten: blok[0].punten.map(([x, y]) => [x, y, -2 * i]), p: [0, 0, -2 * i] })));
let opnamen = 0;
const rond = Object.assign(new Rondkijk(), { motor, N: 768, beelden: [], wanneer: 0, vorige: performance.now(), gegevens: new Float32Array(SPIEGELS * 40),
  teken(z, b, nu, licht) {
    opnamen++;
    Object.assign(b, { nu: vp, oud: vp, op: nu, licht, oog: [...z.oog], yaw: 0, pitch: 0, rol: 0, fov: 60, schuif: [0, 0] });
  },
});
const z = { oog, yaw: 0, pitch: 0, fov: 60, schaal: 1, schaduwKaart: -1, licht: { zon: [0, 1, 0], hemelVlak: [1, 1, 1], hemelDeel: [1, 1, 1], zonKleur: [1, 1, 1], zonDeel: 0 } };
for (; motor.nr <= 40; motor.nr++) {
  const was = opnamen;
  rond.stap(z, vp, 600);
  assert.ok(opnamen - was <= 1);
  assert.ok(rond.gegevens.every(Number.isFinite));
}
assert.equal(opnamen, SPIEGELS);
assert.equal(rond.beelden.length, SPIEGELS);
// Zelfs als het tekenen van een beeld langer duurde dan de hele
// overgang, komt er eerst een tussenbeeld.
const b = rond.beelden[0];
Object.assign(b, { duur: 45, begin: motor.nr - 1, op: performance.now() - 150 });
rond.stap(z, vp, 600);
gelijk(rond.gegevens[b.i * 40 + 6], 0.5);
motor.nr++;
rond.stap(z, vp, 600);
gelijk(rond.gegevens[b.i * 40 + 6], 1);

// Twee gemiste peilingen wissen het spiegelbeeld niet.
const oudBlok = motor.glasBlokken.get(0);
motor.glasBlokken.set(0, []);
for (let i = 0; i < 2; i++) {
  motor.nr++; rond.vorige = performance.now() - 30;
  rond.stap(z, vp, 600);
  assert.equal(rond.beelden[0], b);
}
motor.glasBlokken.set(0, oudBlok);
rond.stap(z, vp, 600);
assert.equal(rond.beelden[0], b);

// Onder belasting zakt een snelle rit geleidelijk naar twee vlakken.
// Bij vertragen komen alle vlakken terug, met ten hoogste één opname per beeld.
const rijd = (afstand, schaal) => {
  const pos = [0, 0, 4 + afstand], was = opnamen;
  motor.nr++; rond.vorige = performance.now() - 20;
  rond.stap({ ...z, oog: pos, schaal }, kijkVan(pos, 0), 600);
  assert.ok(opnamen - was <= 1 && rond.gegevens.every(Number.isFinite));
};
for (let i = 1; i <= 42; i++) rijd(0.3 * i, 0.6);
assert.equal(rond.beelden.length, 2);
assert.ok(rond.snel > 0.95);
for (let i = 0; i < 38; i++) rijd(0.3 * 42, 1);
assert.equal(rond.beelden.length, SPIEGELS);
assert.equal(rond.snel, 0);

// Vertrek terwijl de verfijning vanuit stilstand nog loopt. Dezelfde
// projectie zit al in de nieuwste laag en mag de volgende beurt vrijgeven.
// Een werkelijk andere blik moet eerst zijn tussenbeeld laten zien.
for (const aantal of [1, 4]) {
  const pos = [0.26, 0, 4], op = performance.now();
  const enkel = { ...motor, nr: 21, glasBlokken: new Map([[0, blok]]) };
  const laag = { ...voor[0], i: 0, nu: spiegel.nu, oud: spiegel.nu, oog, van: oog, yaw: 0, pitch: 0, rol: 0,
    schuif: [0, 0], fov: 60, licht: 0, begin: 20, op: op - 17, duur: 110, deel: 1, gemist: 0, aantal };
  let gemaakt = 0;
  const vertrek = Object.assign(new Rondkijk(), { motor: enkel, levend: false, N: 768, beelden: [laag], wanneer: 21, vorige: op - 17,
    stand: z, gegevens: new Float32Array(SPIEGELS * 40), teken() { gemaakt++; } });
  vertrek.stap({ ...z, oog: pos }, kijkVan(pos, 0), 600);
  assert.equal(gemaakt, aantal > 1 ? 1 : 0);
  gelijk(vertrek.gegevens[5], 1);
}

// Oude vlakken, waarvan er een al twee beelden buiten beeld ligt.
// Het terugkerende raam hoeft niet op het uitdoven van die laag te wachten.
{
  const lagen = Array.from({ length: SPIEGELS }, (_, i) => ({ ...voor[0], i, pixels: 5000, sleutel: 'oud' + i,
    nu: vp, oud: vp, oog, deel: 1, gemist: 0, buiten: i === 1 ? 1 : 0 }));
  const wissel = Object.assign(new Rondkijk(), { motor: { ...motor, glasBlokken: new Map([[0, blok]]) },
    levend: false, N: 768, beelden: lagen, wanneer: 0, vorige: performance.now() - 17,
    gegevens: new Float32Array(SPIEGELS * 40), teken() {} });
  wissel.stap(z, vp, 600);
  assert.equal(lagen.length, SPIEGELS);
  assert.equal(lagen.find((l) => l.sleutel === voor[0].sleutel)?.i, 1);
}

// De eerste opname van een ruimte en een wisseling tussen twee
// perronvakken mogen hun oude laag pas na de overgang hergebruiken.
const stand = RUIMTEN.map((naam, i) => ({ naam, i, hart: [0, 0, 0], laag: 3 + i, hemel: 1, op: 0 }));
let werk = 0;
const kamers = Object.assign(new Ruimten(), { stand, motor, vrij: LAGEN - 1, vorige: performance.now(), over: 1, laatst: 0,
  teken() { werk++; }, zetRuwer() { werk++; } });
const bezoek = { ...z, oog: [0, 2, -54] };
kamers.stap(bezoek, true);
assert.equal(werk, 0);
for (let i = 0; i < 12; i++) kamers.stap(bezoek, false);
assert.equal(kamers.oud.naam, 'midden');
assert.equal(kamers.gegevens[23], 3);  // voor het eerste beeld staat hier het eerste perron
assert.equal(kamers.gegevens[25], 0);
const bezet = kamers.oud.laag;
kamers.vorige -= 90;
kamers.stap(bezoek, false);
assert.ok(kamers.over > 0 && kamers.over < 1);
assert.equal(werk, 12);
kamers.vorige -= 100;
kamers.stap(bezoek, true);
assert.equal(kamers.vrij, bezet);
assert.equal(kamers.oud, null);
assert.ok(stand.every((s) => s.laag !== kamers.vrij));
// Een oude, gedeeltelijk getekende kubus moet bij herhaald springen
// plaatsmaken voor die van de nieuwe plek, ook als het licht nog bijstelt.
const perron = stand.find((s) => s.naam === 'perron');
kamers.ronde = { s: perron, k: 5, hart: [0, 2.4, -31] };
kamers.sprong = true;
kamers.stap({ ...z, meteen: true, oog: [68, 2, -24] }, true);
assert.equal(kamers.ronde.k, 0);
assert.deepEqual(kamers.ronde.hart, [68, 2.4, -31]);
assert.notEqual(kamers.vrij, perron.laag);
// De belichting van het doek volgt de plooien. Gebruik dezelfde
// detailkeuze voor het beeld, het vooruit laden en het aankomstpunt.
// Twee blokken stellen hetzelfde stuk stof op twee niveaus voor.
function proefdoek(mat, fout, afstand, geladen = true, drempel = 0.9) {
  const groep = { naam: 'proef', zone: 'binnen', fijnst: 2 };
  const velden = { bol: ['Float32Array', 0, 8], dag: ['Float32Array', 32, 14], kegel: ['Int16Array', 88, 8],
    groep: ['Uint8Array', 104, 2], zelf: ['Uint32Array', 108, 2], ouder: ['Int32Array', 116, 2], nd: ['Uint8Array', 124, 2] };
  const vorm = { kop: { B: 2, G: 2, velden }, groepen: [groep], paginas: [[0, 0, 1, 0, 1], [0, 1, 1, 1, 1]] };
  const data = new ArrayBuffer(128);
  new Float32Array(data, 0, 8).set([0, 0, 0, 1, 0, 0, 0, 1]);
  new Float32Array(data, 32, 14).set([0, 0, 0, 1, 1, 0, fout], 7);
  new Uint32Array(data, 108, 2).set([0, 1]);
  new Int32Array(data, 116, 2).set([1, -1]);
  const m = new Model({ vorm, groepen: { proef: { mat } } }, data);
  m.aanwezig.set([+geladen, 1]); m.bijgewerkt();
  const oog = [0, 0, afstand], vp = kijkVan(oog, 0);
  const z = { oog, vp, grover: [1, 3], perRad: 600, drempel, dek: { v: [], m: [] } };
  const uit = { beginB: 0, beginH: 0, MB: 2, maxH: 6, lijst: new Uint32Array(4), trek: [], plekB: [0], plekH: [0] };
  assert.ok(m.kies(z, uit));
  assert.equal(uit.nB, 1);
  const nodig = m.px[1] > z.drempel;
  assert.equal(m.rondom(z).belang[0] > z.drempel, nodig);
  m.px.fill(0);
  assert.equal(m.weeg(vp, z.dek, z)[0] > z.drempel, nodig);
  return uit.lijst[0];
}
for (const d of [5, 15, 30, 50]) assert.equal(proefdoek('vitrage', 0.014, d), 0);
assert.equal(proefdoek('vitrage', 0.014, 100), 1);
assert.equal(proefdoek('vitrage', 0.014, 5, false), 1);
// Ook het laatste niveau draagt licht. Bij een vaste camera horen de
// plooien tijdens het lopen en na stilstand dezelfde te zijn.
for (const drempel of [0.6, 0.8, 0.9, 1.1, 2.25]) {
  for (const [fout, d] of [[0.00078, 0.6], [0.00139, 1.1], [0.001, 15]]) {
    assert.equal(proefdoek('vitrage', fout, d, true, drempel), 0);
    assert.equal(proefdoek('vitrage', fout, d, false, drempel), 1);
  }
  assert.equal(proefdoek('vitrage', 0.001, 130, true, drempel), 1);
}
assert.equal(proefdoek('steen', 0.014, 15), 1);

// Vanaf de andere kant van de kap is een ruit kleiner dan 64 beeldpunten.
// De kopgevel deelt één opname, ook met drie veel grotere vlakken in beeld.
for (const x of [KOPGEVEL.links, KOPGEVEL.rechts]) {
  const kant = -Math.sign(x), yaw = kant * Math.PI / 2, vlak = [kant, 0, 0, x * kant];
  const oog = [x + kant * 100, 2.8, -22], blik = { ...z, oog, yaw }, vp = kijkVan(oog, yaw);
  const glas = (a) => ({ nx: kant, ny: 0, nz: 0, d: a * kant, hoek: kant * 500, opp: 0.6,
    p: [a, 4.5, -22], punten: [[a, 4, -22.3], [a, 6, -22.3], [a, 4, -21.7]] });
  const ruiten = [glas(x), ...[7, 9, 11].map((d) => glas(oog[0] - kant * d))];
  const m = { ...motor, nr: 1, glasBlokken: new Map([[0, ruiten]]) };
  const lijst = glasVoor(m, oog, vp, 600);
  assert.equal(lijst.length, 4);
  assert.ok(lijst[0].kop && lijst[0].pixels < 64);
  assert.ok(lijst.slice(1).every((v) => !v.kop && v.pixels > 256));
  assert.equal(glasVoor(m, oog, kijkVan(oog, -yaw), 600).length, 0);
  assert.equal(glasVoor(m, oog, vp, 600, { vp, diep: diep.fill(0.08 / 2), nabij: 0.08 }).length, 0);
  const r = Object.assign(new Rondkijk(), { motor: m, N: 768, beelden: [], wanneer: 0,
    vorige: performance.now(), gegevens: new Float32Array(SPIEGELS * 40), teken: rond.teken });
  r.stap(blik, vp, 600);
  assert.equal(r.beelden.length, SPIEGELS);
  assert.ok(r.beelden.some((b) => b.kop));
  // Ook bij een schuine blik en een smal scherm passen alle verre ruiten
  // binnen de marge. Het echte spiegelpunt blijft op zijn plaats.
  for (const verhouding of [16 / 9, 9 / 16]) for (const zij of [-30, -22, -15]) {
    const z = { ...blik, oog: [oog[0], oog[1], zij], pitch: 0.1, yaw: yaw + 0.5 };
    const cam = glasCamera(kopBlik(z, vlak, verhouding), vlak, verhouding);
    gelijk(cam.oog[0], x - kant * 100);
    for (const y of [1.4, 6]) for (const t of [KOPGEVEL.spoor, KOPGEVEL.hal]) {
      const [u, v, , w] = keerPunt(cam.vp, [x, y, t]);
      assert.ok(Math.max(Math.abs(u), Math.abs(v)) < 0.91 * w);
    }
  }
  const b = { kop: true, vlak, deel: 1, oog };
  gelijk(mengOpnamen(b, plus(oog, vlak, -6), 1, 0.5)[0], 1);
  gelijk(mengOpnamen(b, plus(oog, [0, 0, 1], 7), 1, 0.5)[0], 0);
  gelijk(mengOpnamen(b, plus(oog, vlak, -50), 1, 0.5)[0], 0);
}

// Bij een onveranderde camera kan een later geladen tweede ruit buiten
// de oude uitsnede vallen. Maak dan één ruimere opname zonder bijmengen.
{
  const m = { ...motor, nr: 21, glasBlokken: new Map([[0, blok]]) };
  const veld = glasVoor(m, oog, vp, 600)[0];
  const blik = glasBlik(z, [0.8, 1, 0, 0.1], 70);
  const laag = { ...veld, i: 0, nu: glasCamera(blik, veld.vlak, verhouding).vp, oud: vp,
    krap: true, oog, yaw: 0, pitch: 0, rol: 0, schuif: [0, 0], fov: 60, deel: 1, licht: 0,
    op: performance.now(), gemist: 0, aantal: 8 };
  let gemaakt = 0;
  const r = Object.assign(new Rondkijk(), { motor: m, N: 768, beelden: [laag], wanneer: 0,
    vorige: performance.now() - 17, levend: false, gegevens: new Float32Array(SPIEGELS * 40),
    teken(z, b) { gemaakt++; assert.equal(b.mee, 0); } });
  r.stap(z, vp, 600);
  assert.equal(gemaakt, 1);
}

// De volgende ruit valt nog buiten de echte tekenlijst. Neem hem alvast
// op, gebruik die opname vanaf het eerste zicht en vergeet de voorspelling
// bij omkeren. Verborgen materiaal mag nooit een opname aanvragen.
for (const verborgen of [false, true]) {
  const m = { ...motor, nr: 1, uit: [1280, 720], keus: { trek: [] }, dek: { v: [], m: [] },
    model: { zelf: [0], bol: [0, 0, 0, 2], groep: [0], verborgen: [verborgen] }, glasBlokken: new Map([[0, blok]]) };
  const r = Object.assign(new Rondkijk(), { motor: m, N: 768, beelden: [], wanneer: 0, levend: false,
    gegevens: new Float32Array(SPIEGELS * 40), teken: rond.teken });
  const draai = (yaw) => {
    m.nr++;
    r.vorige = performance.now() - 17;
    r.stap({ ...z, yaw }, kijkVan(oog, yaw), 600);
  };
  draai(1.20);
  draai(1.17);
  assert.equal(r.inBeeld.size, 0);
  assert.equal(r.beelden.length, verborgen ? 0 : 1);
  if (!verborgen) {
    const b = r.beelden[0];
    assert.ok(b.vooruit);
    m.keus = motor.keus;
    for (let i = 1; i <= 16; i++) draai(1.17 - 0.03 * i);
    assert.ok(r.inBeeld.has(b.sleutel));
    assert.equal(r.beelden[0], b);
    gelijk(r.gegevens[5], 1);
    draai(0.72);
    assert.ok(r.straks.blik.yaw > 0.72);
    draai(0.72);
    assert.equal(r.straks, null);
  }
}

// De eerste plek blijft voor het huidige hoofdbeeld. Slechts één
// kandidaat mag plaatsmaken, ook bij minder ruimte tijdens een rit.
for (const aantal of [2, 3]) {
  const blik = { yaw: 0.3, pitch: 0 };
  const ramen = ['hoofd', 'zij', 'rand', 'volgende'].map((sleutel) => ({ sleutel }));
  const r = Object.assign(new Rondkijk(), { motor: { nr: 21 },
    straks: { nr: 20, x: 0.3, y: 0, blik, aantal, lijst: [ramen[3], ramen[2]] } });
  const wil = ramen.slice(0, aantal);
  r.bereidVoor(z, blik, 600, null, wil.length, ramen.slice(0, aantal), wil);
  assert.equal(wil.length, aantal);
  assert.equal(wil[0], ramen[0]);
  assert.equal(wil[1].sleutel, 'volgende');
  assert.equal(wil[1].vooruit, blik);
  if (aantal === 3) assert.equal(wil[2], ramen[1]);
  // Als de ruit zelf al in beeld is, telt haar echte uitsnede.
  const huidig = ramen.slice(0, aantal);
  r.bereidVoor(z, blik, 600, null, aantal, ramen, huidig);
  assert.equal(huidig[1], ramen[3]);
}

// Voor de camera ligt een verre gevel. Opzij liggen twee ruiten die
// nog niet op de tekenlijst staan. De eerste is smal, de tweede breed.
// Bij stilstand zijn beide opnamen al bruikbaar zonder de gevel kwijt te raken.
for (const kant of [-1, 1]) {
  const ruit = (x, z, breed) => blok.map(t => {
    const punt = ([u, y]) => [x * kant, y, z + u * breed];
    return { ...t, nx: kant, nz: 0, hoek: kant * 500, d: x, p: punt(t.p), punten: t.punten.map(punt) };
  });
  const zij = [...ruit(-6, 0, 0.3), ...ruit(-4, 3.2, 1.6)];
  const m = { ...motor, nr: 1, uit: [1280, 720], dek: { v: [], m: [] },
    model: { zelf: [0], bol: [-5 * kant, 0, 2, 5], groep: [0], verborgen: [false] }, glasBlokken: new Map([[0, zij]]) };
  const r = Object.assign(new Rondkijk(), { motor: m, beelden: [] });
  const ver = { ...voor[0], sleutel: 'gevel', vlak: [0, 0, 1, -22], diepte: 26, marge: 1 };
  const wil = [ver];
  assert.equal(glasVoor(m, oog, vp, 600, null, null, true).length, 0);
  r.zijruiten(z, 600, null, [ver], wil, null);
  assert.equal(wil[0], ver);
  assert.deepEqual(wil.slice(1).map(f => f.vlak[3]), [-6, -4]);
  assert.ok(wil.slice(1).every(f => f.vooruit.yaw * kant > 0));
  // Ook bij het kleinere telefoonbudget blijven beide hoeken
  // beschikbaar. Een vierde vlak mag dan geen plaats opeisen.
  const minder = [ver, { ...ver, sleutel: 'extra', vlak: [0, 0, 1, -32] }];
  r.zijruiten(z, 600, null, [ver], minder, null, 3);
  assert.deepEqual(minder.map(f => f.vlak[3]), [-22, -6, -4]);
  const eerder = r.zij;
  r.zijruiten(z, 600, null, [ver], [ver], null);
  assert.equal(r.zij, eerder);
  // Draaien mag de zoekrichting vasthouden. Bij het terugkijken
  // vanuit rust moet het eerstvolgende raam weer aan de beurt zijn.
  const gericht = { ...z, yaw: -kant * 0.41 };
  r.zijruiten(gericht, 600, null, [ver], [ver], null);
  assert.equal(r.zij, eerder);
  r.zijruiten({ ...gericht, stil: true }, 600, null, [ver], [ver], null);
  assert.equal(r.zij.yaw, gericht.yaw);
  const laatste = r.zij;
  m.uit = [920, 820];
  r.zijruiten(gericht, 600, null, [ver], [ver], null);
  assert.notEqual(r.zij, laatste);
  r.zijruiten(z, 600, null, [ver], [ver], null);
  const rechtuit = r.zij;
  r.zijruiten({ ...z, oog: [0, 0, 5] }, 600, null, [ver], [ver], null);
  assert.notEqual(r.zij, rechtuit);
}

// De extra plek mag nooit een van de zes nog gelezen lagen
// overschrijven, ook niet als de tijd wel maar de beeldteller niet ver is.
{
  const lagen = [4, 1, 0, 3].map((laag, i) => ({ nu: vp, laag, duur: i < 2 ? 80 : 0,
    op: 100, begin: 7 + i, vorigeLaag: i === 0 ? 2 : 5 }));
  assert.equal(vrijeLaag(lagen, 175, 20), -1);
  assert.equal(vrijeLaag(lagen, 210, 8), -1);
  assert.equal(vrijeLaag(lagen, 210, 9), 2);
  lagen[0].laag = 2; lagen[0].vorigeLaag = 4;
  assert.equal(vrijeLaag(lagen, 210, 9), 4);
  assert.equal(vrijeLaag(lagen.slice(0, 3), 140, 8), 3);
}

// Waar de bestaande en de volgende blik een vlak delen, blijven
// beide resterende plekken beschikbaar voor nieuw binnenkomend glas.
{
  const vak = i => ({ sleutel: 'rij' + i, vlak: [0, 0, 1, -3 * i], marge: 0.6 });
  const rijen = [1, 2, 3, 4, 5].map(vak), blik = { yaw: 0.45, pitch: 0 };
  const r = Object.assign(new Rondkijk(), { motor: { nr: 2 },
    straks: { nr: 1, x: 0.4, y: 0, blik, aantal: 4, lijst: [rijen[0], rijen[3], rijen[4]] } });
  const wil = rijen.slice(0, 3);
  r.bereidVoor(z, blik, 600, null, 4, rijen.slice(0, 3), wil);
  assert.deepEqual(wil.map(f => f.sleutel), ['rij1', 'rij2', 'rij4', 'rij5']);
  assert.ok(wil.slice(2).every(f => f.vooruit === blik));
  // Voor een veel verder verspringende rij is een eigen blik nodig,
  // ook als de oude opname een ruime dieptemarge heeft.
  const ver = [{ ...rijen[0], marge: 2, vlak: [0, 0, 1, -4.5], sleutel: 'ver' }, rijen[1]];
  r.bereidVoor(z, blik, 600, null, 4, ver.slice(), ver);
  assert.equal(ver[2].sleutel, 'rij1');
  assert.equal(ver[2].vooruit, blik);
}

// Een voorspelde gevel blijft gereserveerd. De twee nabije rijen
// mogen van volgorde wisselen zonder de opname opnieuw te laden.
{
  const vlak = (d, sleutel) => ({ vlak: [0, 0, 1, d], marge: 0.6, sleutel });
  const a = vlak(-22, 'a'), b = vlak(-22.04, 'b'), c = vlak(-25, 'c');
  const opzij = { ...vlak(-30, 'opzij'), vooruit: { yaw: 1.1 } };
  const r = Object.assign(new Rondkijk(), { beelden: [{ ...a, nu: vp }, { ...opzij, nu: vp }],
    inBeeld: new Set(['b']), straks: { lijst: [opzij], blik: opzij.vooruit } });
  const wil = [b, c, vlak(-41, 'klein')];
  r.verdeel(wil, true, [b, c]);
  assert.deepEqual(wil.map(f => f.sleutel), ['a', 'c', 'opzij']);
  assert.ok(r.inBeeld.has('a'));
  assert.equal(b.sleutel, 'b');
  const apart = [{ ...b, marge: 0 }, c];
  r.verdeel(apart, false, [b, c]);
  assert.equal(apart[0].sleutel, 'b');
}

// Houd het oog stil. De eerste spiegelopname naast de camera is
// gemaakt voordat de bomen er waren. Eén vervanging volstaat.
{
  const m = { ...motor, nr: 1, uit: [1280, 720], keus: { trek: [] }, dek: { v: [], m: [] },
    model: { zelf: [0], bol: [0, 0, 0, 2], groep: [0], verborgen: [false] }, glasBlokken: new Map([[0, blok]]) };
  const r = Object.assign(new Rondkijk(), { motor: m, N: 768, beelden: [], wanneer: 0, levend: false,
    gegevens: new Float32Array(SPIEGELS * 40), teken: rond.teken });
  const begin = opnamen;
  for (; m.nr < 21; m.nr++) {
    const yaw = 1.20 - m.nr * 0.012;
    if (m.nr === 9) m.planten = {};
    r.vorige = performance.now() - 17;
    r.stap({ ...z, yaw }, kijkVan(oog, yaw), 600);
    assert.equal(r.inBeeld.size, 0);
    if (m.nr === 8) assert.equal(opnamen - begin, 1);
  }
  assert.equal(opnamen - begin, 2);
  assert.equal(r.beelden[0].beplant, true);
  assert.equal(r.beelden[0].mee, 0);
}

// Een stilstaand oog verandert de spiegelstraal niet. Wacht bij
// gelijk licht tot na de draai met het verversen van een oudere opname.
{
  const m = { ...motor, nr: 21, uit: [1280, 720], weerlicht: {}, dek: { v: [], m: [] },
    model: { zelf: [0], bol: [0, 0, 0, 2], groep: [0], verborgen: [false] }, glasBlokken: new Map([[0, blok]]) };
  const b = { ...glasVoor(m, oog, vp, 600)[0], i: 0, laag: 0, nu: glasCamera(z, [0, 0, 1, 0], verhouding).vp,
    oud: vp, licht: 0, beplant: false, deel: 1, op: performance.now() - 1500, aantal: 1, gemist: 0,
    oog, yaw: 0, pitch: 0, rol: 0, fov: 60, schuif: [0, 0] };
  const r = Object.assign(new Rondkijk(), { motor: m, N: 768, beelden: [b], wanneer: 0, levend: true, stand: z,
    vorige: performance.now() - 17, gegevens: new Float32Array(SPIEGELS * 40), teken: rond.teken });
  const draai = { ...z, yaw: 0.02 }, zicht = kijkVan(oog, draai.yaw), begin = opnamen;
  r.stap(draai, zicht, 600);
  assert.equal(opnamen, begin);
  m.nr++;
  r.vorige = performance.now() - 17;
  r.stap(draai, zicht, 600);
  assert.equal(opnamen, begin + 1);
}

// Bij een ondiep portaal past de tweede rij vanaf drie meter in de
// diepteprojectie. Van dichtbij gaat elke rij naar een eigen opname.
{
  const rij = d => ({ vlak: [0, 0, 1, d], pixels: 5000, diepte: 3 - d, rand: [-0.5, 0.5, -0.5, 0.5], uitMidden: 0 });
  assert.equal(kiesGlas([rij(0), rij(-0.6)], [0, 0, 3], 3).length, 1);
  assert.equal(kiesGlas([rij(0), rij(-0.6)], [0, 0, 1], 3).length, 2);
}

// Kleine ruiten blijven kandidaat, ook als het grootste raam honderden
// keren meer ruimte inneemt. Twee parallelle rijen op verschillende dieptes
// kunnen een opname delen. Hun uiterste beeldranden moeten er allebei in.
for (const kant of [-1, 1]) {
  const pos = [0, 3, 80 * kant], vp = kijkVan(pos, kant > 0 ? 0 : Math.PI);
  const klein = { ...blok[0], p: [0, 3, 0], punten: [[0, 3, 0], [0.2, 3, 0], [0, 3.2, 0]] };
  const ramen = glasVoor({ ...motor, stof: [{ scherp: true }], glasBlokken: new Map([[0, [klein]]]) }, pos, vp, 600);
  assert.equal(ramen.length, 1);
  assert.ok(ramen[0].pixels > 0 && ramen[0].pixels < 2);
  const vlak = [0, 0, kant, 0];
  const rij = (d, l, r) => ({ vlak: [...vlak.slice(0, 3), d], pixels: 5000, diepte: 80 - d,
    rand: [l, r, -0.3, 0], uitMidden: 0 });
  const a = rij(0, -0.9, -0.45), b = rij(-1, 0.55, 0.94);
  const c = { ...rij(0, -0.1, 0.1), vlak: [kant, 0, 0, -35], pixels: 1 };
  const samen = kiesGlas([a, b, c], pos, 2);
  assert.deepEqual(samen, [a, c]);
  assert.deepEqual(a.rand, [-0.9, 0.94, -0.3, 0]);
  assert.ok(a.marge >= 1);
  assert.equal(kiesGlas([a, b], [0, 3, 4 * kant], 2).length, 2);
  assert.equal(kiesGlas([a, rij(-9, 0, 1)], pos, 2).length, 2);
  const ver = { vlak, deel: 1, oog: pos };
  gelijk(mengOpnamen(ver, plus(pos, vlak, -7), 1, 0.44)[0], 1);
  gelijk(mengOpnamen(ver, plus(pos, [1, 0, 0], 30), 1, 0.44)[0], 0);
}

// Met nog twee beschikbare opnamen blijft ook de kleine ruit recht
// vooruit aan het einde van een lange kap in de selectie.
{
  const recht = { vlak: [1, 0, 0, 34], diepte: 72, pixels: 220, uitMidden: 0, rand: [-0.01, 0.01, -0.02, 0.02] };
  const rij = (d, x, pixels) => ({ vlak: [0, 0, -1, d], diepte: x, pixels, uitMidden: 0.04, rand: [-0.9, -0.2, -0.1, 0.2] });
  const vlakken = [rij(15, 45, 6000), rij(28, 32, 4000), recht];
  const wil = kiesGlas(vlakken, [106, 3, -58], 2);
  assert.equal(wil.length, 2);
  assert.ok(wil.includes(recht));
}

// Een uitsnede verandert de plaats van het gespiegelde oog niet.
// Ook bij zoom, kanteling en een verschoven lens blijven de randen gedekt.
for (const verhouding of [9 / 16, 16 / 9]) for (const fov of [14, 55, 80]) {
  const z = { oog: [0, 3, 70], fov, yaw: 0, pitch: 0.02, rol: 0.04, schuif: [-0.07, 0.03] };
  const vlak = [0, 0, 1, 0];
  const vp = keer(perspectief(z.fov, verhouding, 0.08, z.schuif), kijk(z.oog, z.yaw, z.pitch, z.rol));
  const terug = omgekeerd(vp);
  for (const rand of [[-1, -0.83, 0.6, 1], [0.85, 1, -1, -0.9], [-0.1, 0.25, -0.3, 0.17], [-1, 1, -1, 1]]) {
    const blik = glasBlik(z, rand, 70), cam = glasCamera(blik, vlak, verhouding);
    assert.deepEqual(cam.oog, [0, 3, -70]);
    assert.ok(gedekt({ vlak, nu: cam.vp }, rand, terug));
    if (rand[1] - rand[0] < 0.5) assert.ok(blik.fov < z.fov);
  }
}

console.log('Goed: gedeelde ruiten, uitsnede, kopgevels, vitrage, spiegeling, snijvlak, diepte, beweging, glasblokjes, zicht, vooruitkijken, zijramen, gedeelde lagen, beplanting, opnamebudget en overgangen.');
