// node gereedschap/toets_glas.mjs — alleen meetkunde en keuzes, zonder model of videokaart.
import assert from 'node:assert/strict';
import { glasBlok, glasCamera, glasVoor, vooruit, gedekt, mengOpnamen, volgSterkte, Rondkijk } from '../web/volledig/rondkijk.js';
import { Ruimten } from '../web/volledig/ruimten.js';
import { LAGEN, PEIL, RUIMTEN, SPIEGELS } from '../web/volledig/shaders.js';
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

// Tien vlakken in beeld. Nooit meer dan één opname per stap en geen
// herhaling bij onveranderde camera en vast licht.
motor.glasBlokken.set(0, Array.from({ length: 10 }, (_, i) => ({ ...blok[0], d: -0.2 * i, punten: blok[0].punten.map(([x, y]) => [x, y, -0.2 * i]), p: [0, 0, -0.2 * i] })));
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
// Bij vertragen komen alle drie terug, met ten hoogste één opname per beeld.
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

// Drie oude vlakken, waarvan er een al twee beelden buiten beeld ligt.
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
console.log('Goed: spiegeling, snijvlak, diepte, beweging, glasblokjes, zicht, opnamebudget en overgangen.');
