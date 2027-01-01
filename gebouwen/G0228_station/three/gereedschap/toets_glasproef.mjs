// node gereedschap/toets_glasproef.mjs: de rekenkant van "Vergelijk hier" en van de regel met meetwaarden, zonder videokaart.
//
// Een nagespeelde kijker tekent op een scherm van 60 beelden per seconde, met een klok die hier wordt opgedraaid. Zo duurt een proef van een
// minuut een tel, en is vooraf bekend wat eruit moet komen.
import assert from 'node:assert/strict';
import { DUUR, Spoor, Venster, Vergelijking, boven, kopie, oordeel, opSchermtempo, pastHier, percentiel, rondje, uitslag, vat, zin } from '../web/volledig/glasproef.js';

const bijna = (a, b, ruim = 1e-6) => assert.ok(Math.abs(a - b) <= ruim, `${a} tegenover ${b}`);

// ---------------------------------------------------------------- percentielen en het venster
assert.equal(percentiel([], 0.95), 0); assert.equal(percentiel([5], 0.95), 5);
assert.equal(percentiel(Array.from({ length: 100 }, (_, i) => 100 - i), 0.95), 95); assert.equal(percentiel([1, 2, 3, 4], 0.5), 2);
bijna(boven([13, 21, 16, 17, 17, 18.5, 34], 16.7), 1 / 7); bijna(boven([8, 17, 25, 33], 16.7, 8.33), 2 / 4); bijna(boven([17, 34, 50], 33.3), 1 / 3);          // alleen wie een beurt van het scherm mist komt te laat
{
  const v = new Venster(2000);
  assert.ok(!v.stand.warm && v.stand.fps === 0);
  for (let i = 0; i <= 30; i++) v.bij(1000 + i * 33.4, i % 3 === 0);
  bijna(v.stand.fps, 1000 / 33.4, 0.01); bijna(v.stand.nieuw, 10, 0.3); bijna(v.stand.p95, 33.4, 1e-6);
  assert.ok(v.stand.warm);
  for (let i = 1; i <= 200; i++) v.bij(2002 + i * 16.7, false);
  assert.ok(v.stand.duur <= 2.02 && v.stand.nieuw === 0 && Math.abs(v.stand.p95 - 16.7) < 1e-6, 'oude beelden vallen eruit');
  v.wis(); v.bij(9000, true); assert.equal(v.stand.beelden, 0, 'na een wissel telt de tussenpoos van ervoor niet mee');
}

// ---------------------------------------------------------------- de beweging
{
  const van = { pos: [3, 2, -4], yaw: 0.7, pitch: -0.1, fov: 55 }, vrij = rondje(van), a = vrij.stand(0);
  assert.equal(vrij.maat, 1); assert.deepEqual(a.pos, van.pos); bijna(a.yaw, van.yaw);
  let was = a, hoek = [0, 0];
  for (let s = 0; s <= DUUR; s += 1 / 60) {                            // vloeiend: wandeltempo, en geen schok in de draai
    const p = vrij.stand(s);
    assert.ok(Math.hypot(...p.pos.map((x, k) => x - was.pos[k])) < 1.7 / 60 && Math.abs(p.yaw - was.yaw) < 0.6 / 60);
    assert.equal(p.pos[1], 2); assert.ok(Math.hypot(...p.pos.map((x, k) => x - van.pos[k])) < 1.9);
    hoek = [Math.min(hoek[0], p.yaw - van.yaw), Math.max(hoek[1], p.yaw - van.yaw)]; was = p;
  }
  assert.ok(hoek[0] < -0.59 && hoek[1] > 0.59, 'hij kijkt naar beide kanten');
  assert.deepEqual(vrij.stand(7.3), rondje(van).stand(7.3));           // op de tijd, niet op het aantal beelden
  const krap = rondje(van, (p) => Math.hypot(p[0] - 3, p[2] + 4) < 0.9); assert.ok(krap.maat > 0 && krap.maat < 1);
  const klem = rondje(van, () => false); assert.equal(klem.maat, 0); assert.deepEqual(klem.stand(5).pos, van.pos); assert.match(klem.naam, /draaien/);
  const vloer = { hoogte: (x) => (x > 5 ? -3 : 0), muurTussen: (p, q) => q[2] < -6, dichtst: () => [0.35] }, past = pastHier(vloer, [3, 1.62, -4]);
  assert.ok(past([3.5, 1.62, -4]) && !past([5.5, 1.62, -4]) && !past([3, 1.62, -6.5]), 'niet van een rand af en niet door een muur');
  assert.ok(pastHier({ ...vloer, hoogte: () => -Infinity }, [3, 40, -4])([5.5, 40, -4]), 'wie zweeft heeft geen vloer nodig');
}
{
  const s = new Spoor(); assert.equal(s.route(), null);
  for (let i = 0; i <= 60 * 20; i++) s.bij(1 / 60, { oog: [i * 0.02, 2, 0], yaw: i * 0.001, pitch: 0, fov: 55 });
  bijna(s.lang, DUUR, 0.05);
  const r = s.route(); bijna(r.stand(DUUR).pos[0], 24, 0.01); bijna(r.stand(0).pos[0], 24 - DUUR * 1.2, 0.01); bijna(r.stand(6.5).yaw, 1.2 - 6.5 * 0.06, 0.001);
  for (let i = 0; i < 60; i++) s.bij(1 / 60, { oog: [24, 2, 0], yaw: 1.2 + i * 0.001 - 2 * Math.PI, pitch: 0, fov: 55 });
  const na = s.route(); for (let t = 11; t < DUUR; t += 0.1) assert.ok(Math.abs(na.stand(t).yaw - 1.2) < 0.1, 'een hoek die een hele slag verspringt is geen draai');
  s.bij(1 / 60, { oog: [90, 2, 0], yaw: 0, pitch: 0, fov: 55 }); assert.equal(s.route(), null, 'een sprong breekt het spoor af');
}

// ---------------------------------------------------------------- wat je uit een uitslag mag lezen
const ritVan = (stand, beurt, grens, ms, actief, meer = {}) => ({ stand, beurt, grens, geldig: true, redenen: [], ms, gpu: [], actief: Array.from({ length: 6 }, (_, n) => (n === actief ? ms.reduce((x, y) => x + y, 0) : 0)), overgang: 0, opnamen: 100, maat: [1280, 720], ...meer });
const vloeiend = (p95 = 17, n = 600) => Array.from({ length: n }, (_, i) => (i % 15 ? 16.7 : p95));
const vier = (pa, pb, aB = 4, geldig = true) => uitslag([ritVan('A', 0, 3, vloeiend(pa[0]), 3), ritVan('B', 1, 4, vloeiend(pb[0]), aB, geldig ? {} : { geldig: false, redenen: ['er werd nog geladen'] }), ritVan('B', 2, 4, vloeiend(pb[1]), aB), ritVan('A', 3, 3, vloeiend(pa[1]), 3)], { a: 3, b: 4, raster: 16.7 });
assert.equal(vier([17, 17.1], [17.2, 17]).soort, 'schermlimiet'); assert.equal(vier([17, 17], [17, 17], 3).soort, 'ongebruikt');
assert.equal(vier([30, 30], [34, 35]).soort, 'verschil'); assert.equal(vier([30, 36], [34, 31]).soort, 'wisselt'); assert.equal(vier([30, 30], [34, 35], 4, false).soort, 'ongeldig');
assert.equal(vier([17, 17], [34, 35]).soort, 'verschil', 'zakt alleen B onder het schermtempo, dan is dat een verschil');
{
  const u = vier([30, 31], [34, 36]);
  bijna(u.A.p95, 30); bijna(u.B.p95, 34); bijna(u.verschil, 4);          // over beide ritten samen, dus niet het gemiddelde van twee keer P95
  bijna(u.paren[0], 4); bijna(u.paren[1], 5); bijna(u.extra, 1); bijna(u.A.actief, 3); bijna(u.B.vol, 1);
  assert.deepEqual(u.spreiding.B, [34, 36]); assert.match(zin(u), /B vraagt 4,0 ms meer per beeld dan A \(\+13% op de P95\).*Vlak 4 deed 100% van de tijd mee/);
  assert.match(zin(vier([17, 17.1], [17.2, 17])), /^Gelijk aan de schermlimiet: A en B houden allebei 60 beelden per seconde.*onbekend/); assert.match(zin(vier([17, 17], [17, 17], 3)), /^Het extra vlak was niet actief\. In deze beweging waren hoogstens 3 vlakken/);
  assert.match(zin(vier([30, 36], [34, 31])), /^Geen eenduidig verschil/); assert.match(zin(vier([30, 30], [34, 35], 4, false)), /^Geen geldige vergelijking: er werd nog geladen/);
}
// P95 over alle tussenpozen samen, en haperingen blijven meetellen
bijna(vat([ritVan('A', 0, 3, Array(95).fill(16), 3), ritVan('A', 3, 3, Array(5).fill(900), 3)]).p95, 16); bijna(vat([ritVan('A', 0, 3, [...Array(94).fill(16), ...Array(6).fill(900)], 3)]).p95, 900);
assert.ok(opSchermtempo({ fps: 119, p95: 9 }, 8.33) && !opSchermtempo({ fps: 30, p95: 34 }, 16.7) && opSchermtempo({ fps: 30, p95: 34 }, 33.3) && !opSchermtempo({ fps: 60, p95: 17 }, 0) && !opSchermtempo({ fps: 57, p95: 17 }, 16.7) && opSchermtempo({ fps: 59.8, p95: 22 }, 16.7));
// een verschil dat de klok van Safari niet kan onderscheiden is geen verschil, ook niet als het twee keer dezelfde kant op wijst
{ const u = vier([30, 30.2], [30.4, 30.9]); assert.ok(u.paren.every((x) => x > 0)); assert.equal(u.soort, 'wisselt'); assert.match(zin(u), /B min A was de ene keer \+0,4 ms en de andere keer \+0,7 ms/); }
assert.equal(oordeel({ compleet: false }), 'ongeldig');

// ---------------------------------------------------------------- een hele proef, met een nagespeelde kijker
const echt = { setTimeout: globalThis.setTimeout, now: performance.now.bind(performance) };
/** kost(grens, s, beurt): ms per beeld voor de videokaart. beschikbaar: vlakken in beeld. stoor(rit, kijker): iets wat onderweg gebeurt. */
async function proef({ kost = () => 9, beschikbaar = 4, stoor = () => {}, a = 3, b = 4, na = null, gpu = true, klok = (t) => t } = {}) {
  let tijd = 5000, nr = 0; const taken = [], beelden = [], luister = {};
  performance.now = () => tijd;
  const later = (f, ms, steeds) => { const t = { f, op: tijd + ms, steeds: steeds && ms, id: ++nr }; taken.push(t); return t.id; }, weg = (id) => { const i = taken.findIndex((t) => t.id === id); if (i >= 0) taken.splice(i, 1); };
  Object.assign(globalThis, { setTimeout: (f, ms = 0) => later(f, ms), setInterval: (f, ms) => later(f, ms, true), clearInterval: weg, clearTimeout: weg, requestAnimationFrame: (f) => { beelden.push(f); },
    document: { hidden: false, addEventListener: (n, f) => { (luister[n] ||= new Set()).add(f); }, removeEventListener: (n, f) => luister[n]?.delete(f) } });
  const rond = { lijst: [], beelden: [], gegevens: new Float32Array(160), bezig: false, doel: 3 }, motor = { nr: 0, rond, inMaat: [1024, 576], uit: [1280, 720], fouten: [], glasgrens: null };
  const loper = { pos: [1, 2, 3], yaw: 0.4, pitch: 0.1, fov: 50, rol: 0.02, schuif: [0.1, 0], laatLos() {}, sta() {} }, S = { schaal: 0.73, vast: 0 };
  const kijker = { motor, loper, S, laden: false, klaar: null, tijd: () => tijd, spring: 0, document: globalThis.document, luister };
  const v = new Vergelijking({ motor, loper, S, zet: (n) => { motor.glasgrens = n; }, spring: (s) => { kijker.spring++; Object.assign(loper, { pos: [...s.oog], yaw: s.yaw, pitch: s.pitch, fov: s.fov, rol: s.rol || 0, schuif: s.schuif || [0, 0] }); }, laadt: () => kijker.laden, wacht: (w) => { kijker.stil = w; }, onrustig() {} });
  const meldingen = [], route = rondje({ pos: [...loper.pos], yaw: loper.yaw, pitch: loper.pitch, fov: loper.fov });
  const klaar = v.begin({ a, b, route, meld: (m) => meldingen.push(m.tekst) }).then((u) => { kijker.klaar = { u }; }, (e) => { kijker.klaar = { e }; });
  for (let i = 0, bezet = 0; !kijker.klaar && i < 60 * 400; i++) {
    for (let k = 0; k < 12; k++) await null;
    tijd += 1000 / 60;
    for (const t of [...taken]) if (t.op <= tijd && taken.includes(t)) { if (t.steeds) t.op = tijd + t.steeds; else weg(t.id); t.f(); }
    for (let k = 0; k < 12; k++) await null;
    const lijst = beelden.splice(0), nu = klok(tijd); for (const f of lijst) f(nu);
    if (globalThis.document.hidden || kijker.stil || bezet-- > 0) continue;
    v.rijd(nu);
    stoor(v.rit, kijker, v);
    const grens = motor.glasgrens ?? 3, zicht = typeof beschikbaar === 'function' ? beschikbaar(v.rit?.s ?? 0, loper.yaw) : beschikbaar, n = Math.min(grens, zicht), ms = kost(grens, v.rit?.s ?? 0, v.rit?.beurt);
    motor.nr++; rond.bezig = n > 0 && motor.nr % 3 === 0; rond.doel = grens; rond.lijst = Array.from({ length: zicht }, (_, q) => ({ sleutel: q, vlak: [0, 0, 1, 5 * q], marge: 0 })); rond.beelden = rond.lijst.slice(0, n).map((f, q) => ({ sleutel: f.sleutel, i: q, nu: [], gemist: 0 })); rond.gegevens.fill(1);
    v.beeld(nu); if (gpu) v.gpu(ms, motor.nr);
    bezet = Math.ceil(ms / (1000 / 60)) - 1;                               // wie langer rekent dan een beeld duurt, mist de volgende
  }
  await klaar; na?.(kijker, v);
  Object.assign(globalThis, { setTimeout: echt.setTimeout }); performance.now = echt.now;
  assert.ok(kijker.klaar, 'de proef kwam niet tot een einde'); if (kijker.klaar.e) throw kijker.klaar.e;
  // alles staat weer zoals het stond, ook na stoppen
  assert.deepEqual([loper.pos, loper.yaw, loper.pitch, loper.fov, loper.rol, loper.schuif], [[1, 2, 3], 0.4, 0.1, 50, 0.02, [0.1, 0]]); assert.equal(S.vast, 0); assert.equal(motor.glasgrens, null); assert.ok(!v.bezig && !v.vast && !v.dicht && !v.rit && !v.houding);
  return { u: kijker.klaar.u, meldingen, v, kijker };
}
{
  const dicht = { rit: new Set(), ervoor: new Set() }; let gereden = false;
  const { u, meldingen } = await proef({ stoor: (r, k, v) => { if (r) { gereden = true; dicht.rit.add(v.dicht); } else if (!gereden) dicht.ervoor.add(v.dicht); } });
  assert.deepEqual([...dicht.rit], [true], 'tijdens de ritten wordt er niets bijgeladen'); assert.ok(dicht.ervoor.has(false), 'bij het nalopen van de route juist wel');
  assert.equal(u.soort, 'schermlimiet'); assert.deepEqual(u.ritten.map((r) => r.stand + r.grens), ['A3', 'B4', 'B4', 'A3']); bijna(u.raster, 1000 / 60, 1e-6);
  for (const r of u.ritten) { assert.ok(r.geldig); bijna(vat([r]).duur, 10, 0.06); assert.ok(r.ms.length >= 597 && r.ms.length <= 600, `${r.ms.length} beelden in tien seconden`); assert.ok(Math.abs(r.gpu.length - r.ms.length) <= 1); }
  assert.ok(meldingen.some((m) => /^Voorbereiden/.test(m)) && meldingen.some((m) => /^Rit 3 van 4: stand B, hoogstens 4 vlakken\. Aanloop/.test(m)) && meldingen.some((m) => /Meet nog 5 s/.test(m)));
  const t = kopie([{ ...u, begin: new Date(), open: 130, route: 'rondje op deze plek', plek: 'x 1', weer: 'licht', regel: 'zoals versie 7' }], { toestel: '', browser: 'proef', versie: 'los', profiel: 'telefoon' });
  for (const w of ['geen naam ingevuld', 'Gelijk aan de schermlimiet', 'P95-beeldtijd: A 16,7 ms | B 16,7 ms', 'Rit 4, A (hoogstens 3 vlakken)', 'op de grens', 'Resolutie: A 1024 × 576', '2 min nadat', 'opnamen/s', 'profiel telefoon']) assert.ok(t.includes(w), w);
}
// zo komen de beelden in Safari binnen: op hele milliseconden, en een paar milliseconden vroeger of later
{ const { u } = await proef({ klok: (t) => Math.round(t + 2.4 * Math.sin(t * 1.7)) }); bijna(u.raster, 1000 / 60, 0.2); assert.ok(u.A.p95 > 19, `${u.A.p95}`); assert.equal(u.soort, 'schermlimiet'); assert.deepEqual(u.A.boven, [0, 0]); assert.match(zin(u), /allebei 60 beelden per seconde/); }
{ const { u } = await proef({ kost: (g) => (g === 4 ? 21 : 9) }); assert.equal(u.soort, 'verschil'); bijna(u.verschil, 1000 / 60, 0.01); bijna(u.A.fps, 60, 0.3); bijna(u.B.fps, 30, 0.3); assert.ok(u.B.boven[0] > 0.99 && u.B.boven[1] === 0); bijna(u.B.gpu.mediaan, 21); }
{ let zoekt = null; const { u } = await proef({ beschikbaar: 3, kost: () => 21, stoor: (r, k, v) => { if (!r && v.houding && v.ritten.length === 4) zoekt = v.dicht; } }); assert.equal(zoekt, false, 'bij het zoeken naar een drukkere kant mag er weer geladen worden'); assert.equal(u.soort, 'ongebruikt'); assert.equal(u.extra, 0); assert.equal(u.drukst.aantal, 3); }
// geen extra vlak in deze beweging, maar schuin achter de bezoeker staat wel een volle gevel
{ const { u } = await proef({ a: 2, b: 3, beschikbaar: (s, yaw) => (Math.cos(yaw - 0.4 - 0.75 * Math.PI) > 0.9 ? 3 : 2) }); assert.equal(u.soort, 'ongebruikt'); assert.equal(u.drukst.aantal, 3); bijna(Math.cos(u.drukst.yaw - 0.4), Math.cos(0.75 * Math.PI), 1e-6); }
{ const { u } = await proef({ beschikbaar: (s) => (s > 8 ? 4 : 2) }); bijna(u.extra, 0.5, 0.02); bijna(u.A.actief, 2.5, 0.03); bijna(u.B.actief, 3, 0.03); }
{ const { u } = await proef({ kost: (g, s, beurt) => ([1, 3].includes(beurt) && s % 1 < 0.2 ? 30 : 9) }); assert.equal(u.soort, 'wisselt'); }
{ const { u } = await proef({ gpu: false }); assert.equal(u.A.gpu, null); assert.match(kopie([{ ...u, begin: new Date(), open: 1, route: '', plek: '', weer: '', regel: '' }], {}), /Videokaart, mediaan en P95: A niet beschikbaar \| B niet beschikbaar/); }
// een onderbroken of afwijkende rit telt niet mee en gaat over
{
  let keer = 0; const { u } = await proef({ stoor: (r, k) => { if (r?.beurt === 1 && r.s > 6 && !keer++) { k.document.hidden = true; for (const f of k.luister.visibilitychange) f(); k.document.hidden = false; } } });
  assert.deepEqual(u.ritten.map((r) => `${r.beurt}${r.geldig ? '' : '!'}`), ['0', '1!', '1', '2', '3']); assert.match(u.ritten[1].redenen[0], /niet in beeld/); assert.ok(u.compleet); assert.equal(u.B.ritten, 2);
}
{ let keer = 0; const { u } = await proef({ stoor: (r, k) => { if (r?.beurt === 0 && r.s > 5 && !keer++) k.motor.inMaat = [900, 506]; } }); assert.deepEqual(u.ritten.map((r) => r.geldig), [false, true, true, true, true]); assert.match(u.ritten[0].redenen[0], /scherpte/); }
{ const { u } = await proef({ stoor: (r, k) => { k.laden = r?.beurt === 2; } }); assert.equal(u.soort, 'ongeldig'); assert.equal(u.ritten.filter((r) => !r.geldig).length, 3); assert.match(zin(u), /er werd nog geladen/); assert.equal(u.ritten.length, 5, 'na drie pogingen houdt het op'); }
// stoppen halverwege een rit, en tijdens het voorbereiden
{ const { u } = await proef({ stoor: (r, k, v) => { if (r?.beurt === 1 && r.s > 4) v.breek(); } }); assert.equal(u, null); }
{ let n = 0; const { u } = await proef({ stoor: (r, k, v) => { if (++n === 20) v.breek(); } }); assert.equal(u, null); }
// wie stopt nadat de vier ritten gereden zijn, of terwijl de kijker een drukkere kant zoekt, houdt zijn uitslag
for (const wacht of [0, 60]) {
  let n = 0; const { u, meldingen } = await proef({ beschikbaar: 3, stoor: (r, k, v) => { if (!r && v.houding && v.ritten.filter((x) => x.geldig).length === 4 && n++ === wacht) v.breek(); } });
  assert.equal(u.soort, 'ongebruikt'); assert.equal(u.drukst, null); assert.ok(u.compleet); if (wacht) assert.match(meldingen.at(-1), /^Zoekt een kant/);
}

console.log('Goed: percentielen, meetvenster, rondje en eigen route, oordeel en zinnen, hele proeven met storing, herhaling, stoppen en herstel, en de gekopieerde tekst.');
