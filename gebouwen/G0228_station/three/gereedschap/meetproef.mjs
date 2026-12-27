// Toetst de rekenkant van meten.js zonder videokaart: vindt de meting de grens van een nagespeeld toestel?
//   node gereedschap/meetproef.mjs
import { geluidTijdens, Meting, tekst, vaart, zaktIn } from '../web/volledig/meten.js';
let fout = 0; const eis = (goed, t) => { console.log(`${goed ? 'goed' : 'FOUT'}  ${t}`); if (!goed) fout++; };
const v = vaart([...Array(95).fill(16), ...Array(5).fill(32)]);
eis(Math.abs(v.fps - 1000 / 16.8) < 0.01 && Math.abs(v.traagste5 - 31.25) < 0.01, 'gemiddelde en traagste 5%'); eis(vaart([]).fps === 0, 'geen beelden geeft nul');
eis(!zaktIn({ fps: 58, traagste5: 50 }, { fps: 60, traagste5: 60 }) && zaktIn({ fps: 54, traagste5: 50 }, { fps: 60, traagste5: 60 }), 'wanneer het inzakt');
/** Een toestel met ruimte voor zo veel ms extra. stoor: bij de hoeveelste vlucht er iets tussendoor komt. */
async function toestel(ruimte, stoor = []) {
  const S = { vast: 0 }, m = new Meting({ S, KEUZE: { laagst: 0.5 }, motor: {}, geheugen: () => 4e8 }); let nr = 0;
  m.last = { perMs: 1, ms: 0 }; m.pauze = async () => {};
  m.vlieg = async (_, n) => { const mis = m.last.ms > ruimte || stoor.includes(nr); nr++; for (let i = 0; i < 100; i++) n.t.push(mis && i % 4 === 0 ? 33.3 : 16.7); n.maat.push(0.7); };
  return { ...(await m.stappen(0.68)), S };
}
for (const [ruimte, past] of [[0, 0], [1.5, 1], [3.2, 3], [6.5, 6], [12, 11]]) { const r = await toestel(ruimte); eis(r.past === past && r.grens && !r.onrustig && r.schaal === 0.7 && r.S.vast === 0, `ruimte voor ${ruimte} ms: ${r.past} ms past nog`); }
{ const r = await toestel(99); eis(r.past === 15 && !r.grens, 'geen grens gevonden: dat staat er dan ook'); }
{ const r = await toestel(3.2, [0]); eis(r.past === 3 && r.onrustig, 'een verstoorde eerste stap legt de lat niet lager, en wordt gemeld'); }
{ const r = await toestel(6.5, [2, 5]); eis(r.past === 6 && !r.onrustig, 'een enkele hapering telt niet als grens'); }
{ const u = { begin: new Date(), vorige: { af: '', s: 41, fase: 'Rondje', wanneer: 0 }, ruimte: await toestel(3.2) }, t = tekst(u, { toestel: () => ['toestel'] }); eis(/brak af na 41 s/.test(t) && /3 ms past nog, bij 4 ms zakt het beeld in/.test(t), 'de uitslag noemt een afgebroken meting en de grens'); }
eis([[0, 0], [0, 900], [890, 900], [450, 900]].map(([aan, alles]) => geluidTijdens({ aan, alles })).join() === 'uit,uit,aan,50% van de tijd aan', 'de uitslag zegt of er geluid klonk');
{ // de hele meting met weer: in welke volgorde gaat het aan en uit, en staat alles in de uitslag?
  globalThis.document = { addEventListener() {}, removeEventListener() {}, hidden: false }; globalThis.addEventListener = globalThis.removeEventListener = () => {};
  const rij = [], m = new Meting({ S: { vast: 0, blur: 1 }, KEUZE: { laagst: 0.5 }, motor: {}, geheugen: () => 4e8, laadt: () => false, onthoud: { lees: () => null, zet() {} }, bij: (n) => n, spring() {}, toestel: () => [], weer: async (t) => { rij.push(t); } });
  m.pauze = async () => {}; m.totGeladen = async () => {}; m.vlieg = async (_, n) => { for (let i = 0; i < 100; i++) n.t.push(16.7); n.maat.push(0.7); };
  m.stappen = async () => ({ rij: [{ ms: 0, fps: 60, traagste5: 60 }], past: 15, na: { fps: 60, traagste5: 60 }, schaal: 0.7 });
  let t = ''; const u = await m.alles((x) => { t = x.tekst; }, { warm: 0 });
  eis(u.klaar && rij.map(String).join() === 'null,0,60,null,0,null,0,undefined', 'met weer: uit, aan, snelle zon, uit, en na afloop zoals het stond');
  eis(['Rondje:', 'Met weer:', 'Met weer, zon 60 keer zo snel:', 'Nog eens zonder weer:', 'Extra werk, warm, met weer:'].every((x) => t.includes(`\n${x}`)), 'elk deel staat in de uitslag');
}
eis(!/brak af/.test(tekst({ begin: new Date(), vorige: { af: 'gesloten' } }, { toestel: () => [] })), 'gewoon gesloten is geen afgebroken meting');
console.log(fout ? `${fout} fout` : 'alles goed'); process.exit(fout ? 1 : 0);
