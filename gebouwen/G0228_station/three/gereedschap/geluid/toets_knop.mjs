// Klopt de knop met wat je hoort, komt het geluid altijd terug, en zonder tik? Speelt na wat een bezoeker en zijn telefoon allemaal doen: uitzetten tijdens het
// laden, een ander tabblad, snel uit en aan, een telefoongesprek, een verbinding die stilvalt, een kapot bestand. geluid.js, klank.js en ruimte.js zijn echt, de
// browser is nagemaakt en de tijd loopt alleen als de toets dat zegt. Een echte telefoon kan nog iets anders doen.
//
//   node toets_knop.mjs
//
// THREE_DELEN: map met galm.bin en klank.bin (galm.mjs).
import { readFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { inflateRawSync } from 'node:zlib';

// ---------------------------------------------------------------- de nagemaakte browser
const KWANT = 128 / 48, STIL = 0.01;                      // ms: zo veel geluid maakt de motor per keer; en onder deze sterkte (-40 dB) hoor je een sprong niet
let nu = 1000, klokken = [], nummer = 0, stuk = {}, contexten = [], tikken = [], beeld = 0, geluid = null, gehaald = [], luister = {};
Object.defineProperty(globalThis, 'performance', { value: { now: () => nu }, configurable: true });
globalThis.setTimeout = (f, ms = 0) => (klokken.push({ t: nu + ms, f, id: ++nummer }), nummer);
globalThis.clearTimeout = (id) => { klokken = klokken.filter((k) => k.id !== id); };
globalThis.addEventListener = (soort, f) => (luister[soort] ||= []).push(f);
globalThis.document = { hidden: false, addEventListener: globalThis.addEventListener };
globalThis.DecompressionStream ||= class {};
console.warn = console.error = () => {};                  // de storingen hieronder zijn expres

const uitgepakt = (naam) => { const z = inflateRawSync(readFileSync(join(resolve(process.env.THREE_DELEN), naam))); return z.buffer.slice(z.byteOffset, z.byteOffset + z.byteLength); };
const { Klank } = await import('../../web/volledig/klank.js'), { maakGalm, maakRuimte, rondom } = await import('../../web/volledig/ruimte.js'), { Geluid } = await import('../../web/volledig/geluid.js');
const RUIMTE = maakRuimte(uitgepakt('klank.bin')), GALM = maakGalm(uitgepakt('galm.bin'), RUIMTE), sterkte = (K) => K.volume * K.open;

class Context {
  constructor() {
    Object.assign(this, { sampleRate: 48000, state: stuk.meteen ? 'running' : 'suspended', currentTime: 0, destination: {}, knoop: null, vers: true }); contexten.push(this);
    this.audioWorklet = { addModule: () => (stuk.module === 'hangt' ? new Promise(() => {}) : stuk.module ? Promise.reject(new Error('laadt niet')) : Promise.resolve()) };
  }
  /** De browser doet er even over, en meldt het soms pas later. */
  naar(state, ms, wie = 'pagina') {
    return new Promise((klaar) => setTimeout(() => {
      if (this.state === 'closed' || (state === 'running' && stuk.weigert)) return;
      klaar(); if (this.state === state) return;
      if (state !== 'running') { if (wie === 'pagina' && this.knoop && this.state === 'running' && sterkte(this.knoop.k) > STIL) tikken.push('stilgezet terwijl het nog klonk'); this.vers = true; }
      this.state = state; setTimeout(() => this.onstatechange?.(), stuk.melding ?? 0);
    }, ms));
  }
  resume() { return this.naar('running', stuk.start ?? 20); }
  suspend() { return this.naar('suspended', stuk.stop ?? 20); }
  async close() { this.state = 'closed'; }
}
class Knoop {
  constructor(ctx) { this.k = new Klank(48000, 5); this.post = []; this.port = { postMessage: (m) => this.post.push(...[structuredClone(m)].flat()) }; ctx.knoop = this; }
  connect() {}
}
class Werker {
  constructor() { this.bronnen = new Map(); }
  terminate() { this.weg = true; }
  zeg(data, ms) { setTimeout(() => { if (!this.weg) this.onmessage({ data }); }, ms); }
  postMessage({ klank, bronnen = [], weg = [], oor, sprong }) {
    if (klank && stuk.werker === 'hangt') return;
    if (klank) this.zeg(stuk.bestand ? { fout: 'niet te lezen' } : { klaar: true, geluiden: GALM.kop.geluiden, bomen: GALM.kop.bomen, stoffen: RUIMTE.kop.stoffen.map((s) => s.naam) }, 60);
    for (const [nr, p, stroom] of bronnen) this.bronnen.set(nr, { nr, p, stroom, bij: stroom ? null : GALM.bij(p) }); for (const nr of weg) this.bronnen.delete(nr);
    if (oor) this.zeg({ ruimte: structuredClone(rondom(GALM, oor, [...this.bronnen.values()])), sprong, ms: 3 }, 12);
  }
}
Object.assign(globalThis, { AudioContext: Context, AudioWorkletNode: Knoop, Worker: Werker });

const knop = { dataset: {}, hidden: true, setAttribute() {}, contains: (e) => e === knop, addEventListener: (_, f) => { knop.druk = f; } }, L = new Float32Array(128), R = new Float32Array(128);
const loper = { oog: [-15, 1.7, 40], yaw: 0.4, pitch: 0, vlucht: null, klim: null, lucht: false }, adem = async () => { for (let i = 0; i < 25; i++) await null; };
function speel(c) {
  const { k, post } = c.knoop, was = sterkte(k); c.currentTime += 128 / 48000;
  for (const m of post.splice(0)) { if (m.leeg && sterkte(k) > STIL && k.bronnen.size) tikken.push('alles vervangen terwijl het nog klonk'); k.bericht(m); }
  if (c.dood) return;
  if (stuk.motor) { c.dood = true; c.knoop.onprocessorerror(); return; }
  k.vul(L, R, 128); const g = sterkte(k);
  if (c.vers) { if (g > STIL * 5) tikken.push('begon ineens'); } else if (Math.abs(g - was) > 0.12) tikken.push(`sprong van ${was.toFixed(2)} naar ${g.toFixed(2)}`);
  c.vers = false;
}
/** Laat de tijd lopen: ms. */
async function loop(ms) {
  for (const eind = nu + ms; nu < eind; ) {
    nu += KWANT;
    for (let k; (k = klokken.filter((x) => x.t <= nu).sort((a, b) => a.t - b.t || a.id - b.id)[0]); ) { klokken.splice(klokken.indexOf(k), 1); k.f(); await adem(); }
    for (const c of contexten) if (c.state === 'running' && c.knoop && !stuk.klok) speel(c);
    if ((beeld += KWANT) >= 1000 / 60) { beeld -= 1000 / 60; if (!document.hidden) { geluid.begin(true); geluid.stap(1 / 60, nu, loper); await adem(); } }
  }
}
const gebeurt = async (soort, wat) => { for (const f of luister[soort] || []) f({ target: null, ...wat }); await adem(); }, tik = () => gebeurt('pointerup'), druk = async () => { knop.druk(); await adem(); };
const zicht = async (weg) => { document.hidden = weg; await gebeurt('visibilitychange'); };
/** Een nieuwe bezoeker. haal: ms die het ophalen duurt. */
async function bezoeker({ keuze = null, haal = 100, ...storing } = {}) {
  klokken = []; contexten = []; tikken = []; luister = {}; gehaald = []; stuk = storing; document.hidden = false; delete knop.dataset.stand; knop.hidden = true;
  const bewaard = { 'volledig-geluid': keuze };
  geluid = new Geluid({ knop, onthoud: { lees: (k) => bewaard[k], zet: (k, v) => { bewaard[k] = v; } }, haal: (url, wat) => new Promise((ok, mis) => { gehaald.push(wat); setTimeout(() => (stuk.net ? mis(new Error('404')) : ok(new ArrayBuffer(8))), haal); }) });
  geluid.open(); await loop(50); return bewaard;
}
const hoor = () => { const c = geluid.ctx, k = c?.knoop?.k; return !!k && c.state === 'running' && !c.dood && k.bronnen.size > 5 && sterkte(k) > 0.9; };

// ---------------------------------------------------------------- wat er gebeurt
let fout = 0;
function klopt(wat, aan, meer = true, waarom = '') {
  const { stand } = knop.dataset, goed = hoor() === aan && (stand === 'aan') === aan && meer && !tikken.length; if (!goed) fout++;
  console.log(`${goed ? 'goed  ' : 'TE VER'} ${wat.padEnd(66)} ${aan ? 'geluid' : 'stil  '}  knop: ${String(stand).padEnd(6)}${goed ? '' : `   je hoort ${hoor() ? 'wel' : 'niets'}${meer ? '' : `, ${waarom}`}${tikken.length ? `, ${tikken.length} keer een tik: ${[...new Set(tikken)].slice(0, 3).join('; ')}` : ''}`}`);
  tikken = [];
}
const begin = async (keuze) => { const b = await bezoeker(keuze); await tik(); await loop(5000); return b; };

{ const b = await begin(); klopt('een tik, en het station klinkt', true);
  await druk(); await loop(1000); klopt('uitgezet', false, b['volledig-geluid'] === 'uit' && geluid.ctx.state === 'suspended', 'de keuze is niet bewaard of de motor loopt door');
  await druk(); await loop(2500); klopt('en weer aan', true, b['volledig-geluid'] === 'aan'); }
for (const meteen of [false, true]) {                       // Chrome begint in een tik of toets meteen, Safari pas even later. M komt eerst hier langs, en dan via pagina.js bij wissel()
  const m = async () => { await gebeurt('keydown', { key: 'm' }); geluid.wissel(); await adem(); }, wie = meteen ? 'de browser begint meteen' : 'de browser doet er even over';
  await bezoeker({ meteen }); await m(); await loop(5000); klopt(`M als allereerste toets (${wie})`, true); await m(); await loop(1000); klopt('en nog een keer M', false);
  await bezoeker({ meteen }); await gebeurt('keydown', { key: 'w' }); await loop(5000); klopt('W als allereerste toets', true); await m(); await loop(1000); klopt('en dan M', false);
}
{ await bezoeker({ keuze: 'uit' }); await tik(); await loop(3000); klopt('had het de vorige keer uit staan: er wordt niets opgehaald', false, !gehaald.length && !contexten.length, 'er is iets opgehaald'); }
{ await bezoeker({ haal: 6000 }); await tik(); await loop(1000); await druk(); await loop(9000); klopt('uitgezet tijdens het ophalen', false); await druk(); await loop(4000); klopt('daarna toch aan', true); }
for (const [weg, melding] of [[30, 0], [300, 0], [398, 30], [420, 0], [3000, 0], [3000, 30]]) for (const start of [5, 60, 150]) {
  await begin({ start, melding, stop: 60 }); await zicht(true); await loop(weg); await zicht(false); await loop(3500); klopt(`${weg} ms naar een ander tabblad (de browser doet ${start} ms over beginnen)`, true);
}
for (const pauze of [0, 5, 120, 380, 398, 430, 470, 900]) { await begin({ stop: 60 }); await druk(); if (pauze) await loop(pauze); await druk(); await loop(3500); klopt(`uit, en na ${pauze} ms weer aan`, true); }
for (const daarna of ['running', 'suspended']) {
  await begin(); geluid.ctx.naar('interrupted', 0, 'telefoon'); await loop(4000); const stil = !hoor() && knop.dataset.stand === 'wacht'; geluid.ctx.naar(daarna, 0, 'telefoon'); await loop(3500);
  klopt(`een telefoongesprek, en de browser zegt daarna ${daarna}`, true, stil, 'de knop zei tijdens het gesprek iets anders');
}
{ await begin(); geluid.ctx.naar('interrupted', 0, 'telefoon'); stuk.weigert = true; await loop(2000); await tik(); await loop(2000); klopt('na het gesprek wil de browser niet meer', false); stuk.weigert = false; await tik(); await loop(3500); klopt('de volgende tik maakt een nieuwe motor', true, contexten.length === 2, 'geen nieuwe motor'); }
{ await bezoeker({ module: 'hangt' }); await tik(); await loop(3000); klopt('klank.js blijft hangen', false); await loop(14000); stuk.module = null; await tik(); await loop(4000); klopt('de volgende tik haalt het opnieuw op', true); }
{ await bezoeker({ module: 'hangt' }); await tik(); await loop(3000); await druk(); stuk.module = null; await loop(16000); klopt('uitgezet terwijl klank.js blijft hangen', false, knop.dataset.stand === 'uit'); }
{ await bezoeker({ werker: 'hangt' }); await tik(); await loop(32000); klopt('de werker blijft hangen', false); stuk.werker = null; await tik(); await loop(4000); klopt('de volgende tik begint opnieuw', true); }
{ await bezoeker({ bestand: true }); await tik(); await loop(3000); klopt('een kapot bestand', false); stuk.bestand = false; await tik(); await loop(4000); klopt('de volgende tik haalt het vers op', true, gehaald.at(-1).vers === true, 'het kwam uit de voorraad'); }
{ await begin(); stuk.motor = true; await loop(200); stuk.motor = false; await loop(2000); klopt('de motor stopt ermee', false); await tik(); await loop(4000); klopt('de volgende tik maakt een nieuwe', true); }
{ await begin(); stuk.klok = true; const c = geluid.ctx; await loop(4000); const wacht = knop.dataset.stand === 'wacht'; await tik(); stuk.klok = false; await loop(4000); klopt('het geluid loopt vast zonder dat de browser het zegt, dan een tik', true, wacht && geluid.ctx !== c, 'de knop bleef op aan, of er kwam geen nieuwe motor'); }
{ await begin(); geluid.stop(); await loop(500); klopt('de kijker stopt met een fout', false, knop.hidden && contexten.every((c) => c.state === 'closed'), 'er loopt nog iets'); }
{ // regen: de pagina geeft hem elk beeld door, ook als er nog geen geluid is
  const regent = () => { const k = geluid.ctx.knoop.k, nrs = [...geluid.regie.bronnen.values()].filter((b) => b.klank.startsWith('regen')).map((b) => b.nr); return k.bui.mm > 3.5 && k.bui.sterk[0] > 0 && nrs.length === 6 && nrs.every((n) => k.bronnen.get(n)?.sterkte) && !!k.spetters.plek?.length; };
  await bezoeker(); geluid.regen(4, 1, 1); await loop(500); await tik(); await loop(6000); klopt('het regent al voor de eerste tik', true, regent(), 'geen regen, of hij staat nog niet in galm.bin (galm.mjs geluiden)');
  await druk(); await loop(1000); await druk(); await loop(3500); klopt('in de regen uit en weer aan', true, regent(), 'geen regen, of hij staat nog niet in galm.bin (galm.mjs geluiden)');
  stuk.motor = true; await loop(200); stuk.motor = false; await tik(); await loop(6000); klopt('in de regen een nieuwe motor', true, regent(), 'geen regen, of hij staat nog niet in galm.bin (galm.mjs geluiden)');
  await druk(); await loop(1000); geluid.regen(0, 1, 1); await druk(); await loop(8000); klopt('het werd droog terwijl het geluid uit stond', true, geluid.ctx.knoop.k.bui.mm < 0.01, 'het regent nog'); }
{ globalThis.AudioContext = undefined; await bezoeker(); await tik(); await loop(1000); klopt('een browser zonder Web Audio', false, knop.hidden && !geluid.kan, 'de knop staat in beeld'); }
console.log(fout ? `\n${fout} te ver` : '\nalles binnen de grenzen');
process.exitCode = fout ? 1 : 0;
