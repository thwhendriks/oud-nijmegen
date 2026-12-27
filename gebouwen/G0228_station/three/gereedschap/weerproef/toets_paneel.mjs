// Toetst het rekenwerk van weerpaneel.js, zonder pagina en zonder videokaart:  node toets_paneel.mjs <map met lib/ erin>
import { cpSync, mkdtempSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';

const WEB = join(dirname(fileURLToPath(import.meta.url)), '../../web/volledig'), T = mkdtempSync(join(tmpdir(), 'paneel-'));
writeFileSync(join(T, 'package.json'), '{"type":"module"}');
for (const f of ['weer.js', 'weerpaneel.js']) cpSync(join(WEB, f), join(T, f));
cpSync(join(process.argv[2], 'suncalc.js'), join(T, 'lib/suncalc.js'));
const W = await import(pathToFileURL(join(T, 'weer.js'))), P = await import(pathToFileURL(join(T, 'weerpaneel.js')));
let mis = 0;
const goed = (naam, ok, tekst = '') => { if (!ok) mis++; console.log(`${ok ? 'goed' : 'FOUT'}  ${naam}  ${tekst}`); };

const min = (t) => W.plaatselijk(new Date(t));
goed('1937: Amsterdamse Tijd, 20 minuten voor op UTC', min('1937-02-06T10:15Z') === 635 && min('1937-02-06T23:50Z') === 10);
goed('nu: wintertijd en zomertijd', min('2026-12-27T20:30Z') === 1290 && min('2026-06-21T20:30Z') === 1350);
goed('schuiven blijft op dezelfde dag en komt op de gekozen minuut', [0, 5, 635, 1435, 1439].every((m) => ['1937-02-06T10:15Z', '2026-12-27T20:30:20Z'].every((t) => min(P.opMinuut(new Date(t), m)) === m)));
goed('de klok schrijft uren met een punt', P.klok(635) === '10.35' && P.klok(5) === '0.05');
const dicht = (a, b, d) => Math.abs(a - b) <= d, feb = P.dagloop(new Date('1937-02-06T10:15Z')), jun = P.dagloop(new Date('2026-06-21T10:00Z'));
// de lengte van de dag nog eens met de gewone formule: declinatie 23,44 graden, en de zon 0,83 graden onder de horizon
const R = Math.PI / 180, b = W.PLEK.breedte * R, dec = 23.44 * R, lang = (Math.acos((Math.sin(-0.83 * R) - Math.sin(b) * Math.sin(dec)) / (Math.cos(b) * Math.cos(dec))) / R) * 8;
goed('de langste dag duurt zo lang als berekend', dicht(jun.onder - jun.op, lang, 3), `${P.klok(jun.op)} en ${P.klok(jun.onder)}`);
goed('in februari ligt het midden van de dag op de zuidstand van de zon', dicht((feb.op + feb.onder) / 2, 731, 4), `${P.klok(feb.op)} en ${P.klok(feb.onder)}`);
for (const [n, s] of Object.entries(W.SOORTEN)) goed(`${n} herkent zichzelf`, P.lijktOp(s) === n);
goed('elke soort weer heeft een knop, en andersom', P.KEUS.map((k) => k[0]).sort().join() === Object.keys(W.SOORTEN).sort().join());

const c = (x) => P.weerVan({ interval: 900, cloud_cover: 0, precipitation: 0, visibility: 24000, wind_speed_10m: 3, weather_code: 0, ...x });
const past = (w) => Object.entries(W.GRENS).every(([k, [a, b]]) => w[k] >= a && w[k] <= b);
goed('helder', P.lijktOp(c({})) === 'helder'); goed('half', P.lijktOp(c({ cloud_cover: 45 })) === 'licht'); goed('dicht', P.lijktOp(c({ cloud_cover: 100, weather_code: 3 })) === 'zwaar');
goed('regen: 1 mm in een kwartier is 4 mm per uur', c({ cloud_cover: 100, precipitation: 1, weather_code: 63 }).regen === 4 && P.lijktOp(c({ cloud_cover: 100, precipitation: 1 })) === 'regen');
goed('mist bij 400 m zicht', P.lijktOp(c({ cloud_cover: 80, visibility: 400, weather_code: 45 })) === 'mist'); goed('sneeuw geeft geen regen', c({ precipitation: 1, weather_code: 73 }).regen === 0);
goed('gekke waarnemingen blijven binnen de grenzen', [{ visibility: 0, cloud_cover: 140, precipitation: 90, wind_speed_10m: 60 }, { visibility: null, cloud_cover: null, precipitation: null, wind_speed_10m: null, weather_code: null, interval: null }].every((x) => past(c(x))));
goed('er gaat niets over de bezoeker mee', new URL(P.BRON).searchParams.get('latitude') === '51.84' && [...new URL(P.BRON).searchParams.keys()].join() === 'latitude,longitude,current,wind_speed_unit');
// het paneel zelf, met een nagemaakte pagina: wat gebeurt er als het weer traag aangaat, of een keer mislukt?
globalThis.document ??= { addEventListener() {}, querySelector: () => null, hidden: false }; globalThis.addEventListener ??= () => {}; globalThis.requestAnimationFrame ??= (f) => setTimeout(f, 0);
class El {
  constructor() { Object.assign(this, { dataset: {}, style: { setProperty() {} }, attr: {}, hoort: {}, delen: {}, kinderen: [], textContent: '', inert: true }); }
  querySelector(q) { return (this.delen[q] ||= new El()); } querySelectorAll() { return []; } setAttribute(n, v) { this.attr[n] = v; } toggleAttribute(n, v) { this.attr[n] = v; }
  addEventListener(n, f) { this.hoort[n] = f; } focus() {} get firstElementChild() { return this.querySelector('eerste'); } get children() { return this.kinderen; }
  set innerHTML(t) { this.kinderen = [...t.matchAll(/<button[^>]*data-soort="(\w+)"/g)].map((m) => Object.assign(new El(), { dataset: { soort: m[1] } })); }
}
const even = (ms = 5) => new Promise((ok) => setTimeout(ok, ms));
function proef(zetAan) {
  const x = { weer: null, paneel: new El(), knop: new El(), maakWeer() { x.weer = { leeft: true, doel: { ...W.SOORTEN.licht }, zet(w) { if (w.soort) this.doel = { ...W.SOORTEN[w.soort] }; if (w.tijd) this.tijd = w.tijd; } }; } };
  x.p = P.maakPaneel({ knop: x.knop, paneel: x.paneel, onder: new El(), weer: () => x.weer, zetAan: () => zetAan(x) });
  const deel = (n) => x.paneel.querySelector(`[data-deel="${n}"]`);
  x.kies = (soort) => deel('soorten').hoort.click({ target: { closest: () => ({ dataset: { soort } }) } }); x.regel = () => deel('regel').textContent; x.gekozen = () => deel('soorten').kinderen.filter((b) => b.attr['aria-pressed'] === 'true').map((b) => b.dataset.soort).join();
  return x;
}
{ const x = proef(async (y) => { await even(30); y.maakWeer(); y.p.lees(); });
  x.kies('regen'); await even(); const eerst = x.regel(); x.kies('mist'); await even(60);
  goed('traag laden: het zegt dat het laadt, en de laatste keuze telt', eerst === 'Het weer laden' && P.lijktOp(x.weer.doel) === 'mist' && x.gekozen() === 'mist' && x.regel().startsWith('Mist'), x.regel()); }
{ const x = proef(async () => {}); x.kies('regen'); await even(); const fout = x.regel(); x.maakWeer(); x.p.lees();
  goed('een foutmelding verdwijnt als het weer er alsnog is', fout.includes('lukte niet') && x.regel().startsWith('Halfbewolkt') && x.gekozen() === 'licht', x.regel()); }
console.log(mis ? `${mis} fout` : 'alles goed'); process.exit(mis ? 1 : 0);
