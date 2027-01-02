// De pagina rond de motor: laden terwijl de film speelt, licht en weer, de regelaar voor snelheid en scherpte, en het paneel met metingen.
import { zonInterval } from './spreiding.js';
import { film, schrijf } from './film/speler.js';
import { maakGlasmenu } from './glasmenu.js';
import { Geluid } from './geluid.js';
import { Loper, Vloer, b2t, standpunten } from './lopen.js';
import { geluidTijdens, Meting } from './meten.js';
import { Model, Stroom, Werkers, haalBlokjes, pakUit, zichtbaar } from './model.js';
import { PEIL } from './shaders.js';
import { Motor, leesLicht, vraagApparaat } from './motor.js';
import { Planten, leesPlanten } from './planten.js';
import { Texturen } from './texturen.js';
import { Vooruit } from './vooruit.js';
import { draaiOm, eenheid, glad, inprod, keer, keerPunt, klem, meng, plus, rad, schuif, vooruit } from './wiskunde.js';

const $ = (id) => document.getElementById(id), toneel = $('toneel'), canvas = $('beeld'), zoek = new URLSearchParams(location.search);
// Een gedeeld standpunt en een anker zoals #meten moeten tegelijk werken.
for (const [naam, waarde] of new URLSearchParams(location.hash.slice(1))) zoek.set(naam, waarde);
const geheugenOpties = ['licht', 'gewoon', 'vol', 'ruim', 'zuinig'];
function geheugenAdres(stand) {
  const adres = new URL(location.href), anker = new URLSearchParams(adres.hash.slice(1));
  for (const naam of geheugenOpties) {
    adres.searchParams.delete(naam);
    anker.delete(naam);
  }
  adres.hash = anker.toString();
  if (stand) adres.searchParams.set(stand, '1');
  return adres;
}
const herstel = geheugenAdres('zuinig');
herstel.searchParams.set('film', 'uit');
$('spaar').href = herstel.href;
const HELDER = [0.2126, 0.7152, 0.0722], t0 = performance.now();

// ---------------------------------------------------------------- telefoon of computer
const telefoon = zoek.has('telefoon') || (!zoek.has('computer') && (matchMedia('(pointer: coarse)').matches || navigator.maxTouchPoints > 1) && Math.min(screen.width, screen.height) < 900);
// Een computer heeft plek voor het hele model (456 MB) en alle texturen op hun scherpst (342 MB). Een tablet en een computer met weinig geheugen niet.
const RUIM = !(navigator.maxTouchPoints > 1) && (navigator.deviceMemory ?? 8) >= 8;
const KEUZE = telefoon
  ? { naam: 'telefoon', punten: 1.35e6, begin: 0.67, laagst: 0.5, grootst: 1, drempel: 1.1, stilDrempel: 0.8, hoeken: 3e6, hoekenSchaduw: 1.8e6, paginas: 1000, voorraad: 40e6, textuur: 110e6, grootsteTextuur: 2048, anisotropie: 4, stenen: true, schaduw: { zoek: 4, lees: 4 }, werkers: 2, perBeeld: 8, plantenSoort: 'v',
    planten: { bladPx: 4.2, omtrekPx: 22, naaldPx: 7, driehoeken: 3.2e5, schaduwPx: 5, houtPx: 2, gras: { ver: 16, dichtbij: 2.4, px: 1.4, dun: 3, omtrekM: 2.5, driehoeken: 1.3e5 } } }
  : { naam: 'computer', punten: 3.7e6, begin: 0.75, laagst: 0.5, grootst: 1, drempel: 0.9, stilDrempel: 0.6, hoeken: 5.4e6, hoekenSchaduw: 3e6, paginas: RUIM ? 4096 : 2048, voorraad: 64e6, textuur: 420e6, grootsteTextuur: 0, anisotropie: 8, stenen: true, schaduw: { zoek: 5, lees: 6 }, werkers: 4, perBeeld: 12, plantenSoort: 'v',
    planten: { bladPx: 3.2, omtrekPx: 15, naaldPx: 5, driehoeken: 1.1e6, schaduwPx: 4.5, houtPx: 1.5, gras: { ver: 26, dichtbij: 3.2, px: 1.15, dun: 5, omtrekM: 4.5, driehoeken: 5e5 } } };

// Een telefoon sluit een pagina die te veel geheugen vraagt, en opent hem meteen opnieuw. Dan begint hij zuiniger. Daarvoor houdt de
// pagina bij tot wanneer hij nog leefde; wie hem gewoon sluit, wist dat spoor. Vastgelopen is: binnen tien tellen terug, of twee
// keer achter elkaar binnen veertig tellen verdwenen. Dat geldt een dag; in het paneel is het om te zetten.
const onthoud = { lees(k) { try { return JSON.parse(localStorage.getItem(k)); } catch { return null; } }, zet(k, v) { try { if (v) localStorage.setItem(k, JSON.stringify(v)); else localStorage.removeItem(k); return true; } catch { return false; } } };
const zuinigVandaag = () => onthoud.zet('volledig-geheugen', Date.now() + 864e5), bewaard = () => onthoud.lees('volledig-geheugen');
const spoor = telefoon ? onthoud.lees('volledig-spoor') : null, begonnen = Date.now(), vastgelopen = !!spoor && (begonnen - spoor.laatst < 10000 || spoor.keer >= 2);
const alZuinig = bewaard() === 'zuinig' || bewaard() > Date.now();
if (vastgelopen) zuinigVandaag();
// Oude ingangen openen hetzelfde model. Na vastlopen gaat de geheugenbeperking voor.
const lichtGevraagd = zoek.has('zuinig') || zoek.has('licht') || zoek.has('gewoon');
const ZUINIG = vastgelopen || (!zoek.has('ruim') && (lichtGevraagd ||
  (!zoek.has('vol') && (alZuinig || onthoud.lees('volledig-niet') > Date.now()))));
if (ZUINIG) Object.assign(KEUZE, telefoon ? { punten: 0.95e6, paginas: 800, voorraad: 16e6, textuur: 60e6, hoekenSchaduw: 1.2e6, plantenSoort: 'l' } : { punten: 2.2e6, paginas: 1300, textuur: 200e6, grootsteTextuur: 2048, plantenSoort: 'l' });
if (telefoon && !(vastgelopen && alZuinig)) {
  const leeft = () => onthoud.zet('volledig-spoor', document.hidden ? null : { laatst: Date.now(), keer: Date.now() - begonnen > 40000 ? 0 : vastgelopen ? 1 : (spoor?.keer || 0) + 1 });
  leeft(); setInterval(leeft, 2000);
  document.addEventListener('visibilitychange', leeft);
  addEventListener('pagehide', () => onthoud.zet('volledig-spoor', null));
}

// ---------------------------------------------------------------- ophalen
const pauze = (ms) => new Promise((ok) => setTimeout(ok, ms)), STIL = 40000, LADEN = 'Het hele station, in delen';
let opgehaald = 0, versie = '';            // van inhoud.json: komt achter de naam van elk bestand in data/
// Hoe snel komt het binnen? De kijker vraagt niet meer dan een seconde vooruit: ga je ergens anders heen, dan is wat je daar ziet meteen aan de beurt.
// rust: tot dan wil de server niets horen. kalm: tot dan gaat het met weinig tegelijk. nee: hoe vaak dat al nodig was. kreeg: wanneer er voor
// het laatst iets binnenkwam. zonder: er is geen verbinding.
const net = { bytes: 0, bezig: 0, sinds: 0, vaart: 0, lopend: 0, laatst: 0, rust: 0, kalm: 0, nee: 0, kreeg: 0, zonder: false };
const kalm = () => performance.now() < net.kalm;
/** De server weigert. 429: het ging te snel, en dan is alles even stil. 503: er hapert iets aan zijn kant, en dan wacht alleen dit bestand. Daarna gaat
 *  het een tijdje kalm aan, en gebeurt het dan nog eens, twee keer zo lang. Geeft hoe lang dit bestand wacht (ms). */
function geweigerd(status, ms) {
  const nu = performance.now(), teSnel = status === 429;
  if (!kalm()) net.nee++;
  if (teSnel) net.rust = Math.max(net.rust, nu + ms);
  net.kalm = Math.max(net.kalm, nu + ms + (teSnel ? 10000 : 2000) * 2 ** net.nee);
  return ms;
}
function meetNet() {
  const nu = performance.now();
  net.bezig += nu - net.sinds; net.sinds = nu;             // alleen de tijd dat er iets onderweg is telt mee
  if (net.bezig < 250) return;
  const v = (net.bytes / net.bezig) * 1000;
  net.vaart = Math.max(v, net.vaart * 0.85 + v * 0.15);
  net.bytes = net.bezig = 0;
  if (stroom) stroom.ruimte = film.bedekt ? klem(net.vaart * 2, 1e6, 12e6) : klem(net.vaart, 1e6, 8e6);
}
/** Een film die speelt gaat voor: die krijgt eerst een voorsprong, en slinkt die, dan begint er niets nieuws. Hoe trager de verbinding, hoe groter
 *  die voorsprong, want wat loopt is niet meer te stoppen en duurt dan langer. Daarom lopen er ook niet meer verzoeken tegelijk dan er in anderhalve
 *  tel binnen zijn. Houdt een browser niet bij hoeveel film er klaarligt, of haalt hij uit zichzelf niet zo ver vooruit, dan komt er toch steeds een
 *  bestand door: als er vijf tellen niets liep. */
async function beurt() {
  for (;;) {
    const gereed = film.voorraad, nu = performance.now(), [nodig, uiterlijk] = net.laatst ? [klem(3e6 / (net.vaart || 3e6), 4, 12), 5000] : [8, 12000];
    const tegelijk = Math.min(kalm() ? 6 : Infinity, gereed === Infinity ? Infinity : klem(net.vaart / 3e5, 3, 24));
    if (nu > net.rust && net.lopend < tegelijk && (gereed > nodig || (!net.lopend && nu - net.laatst > uiterlijk))) break;
    await pauze(50);
  }
  net.laatst = performance.now();
  if (!net.lopend++) net.sinds = net.laatst;
}
/** Een telefoon is zo even zonder internet. Dan staat dat er, en gaat het laden verder zodra het kan: de film loopt intussen meestal gewoon door. */
function verbinding(er) {
  if (net.zonder === !er) return;
  net.zonder = !er;
  $('ladentekst').textContent = er ? LADEN : 'Geen verbinding, het laden gaat zo verder';
  film.verbinding(er);
}
function ietsBinnen() { net.kreeg = performance.now(); verbinding(true); }
let online = null;
const weerOnline = () => (online ??= new Promise((ok) => { addEventListener('online', () => { online = null; ok(); }, { once: true }); }));
// Is een stuk van de vorm niet uit te pakken, dan is er meestal een nieuwe versie neergezet terwijl deze pagina openstond, en passen de lijst
// en de bestanden niet meer bij elkaar.
let nagekeken = -1e9;
async function andereVersie() {
  if (performance.now() - nagekeken < 60000) return;
  nagekeken = performance.now();
  const nu = JSON.parse(new TextDecoder().decode(await haal('data/inhoud.json'))).versie;
  if (nu && nu !== inhoud.versie) herlaad();
}
const gehad = new Set(), vast = new Map();  // wat de browser al heeft, en wat nu alleen voor later binnenkomt
/** rustig: heeft geen haast. naar: hier komt het bestand in, in plaats van in een eigen stuk geheugen. weg: alleen naar de voorraad van de browser
 *  (vooruit.js). vers: opnieuw van internet, want met wat de browser heeft is iets mis. merk: een eigen versie, los van die van het model. */
async function haal(url, keuze = {}) {
  if (keuze.weg) { const p = ophalen(url, keuze).finally(() => vast.delete(url)); vast.set(url, p); return p; }
  await vast.get(url)?.catch(() => {});      // komt het al binnen voor later, dan heeft de browser het zo
  return ophalen(url, keuze);
}
async function ophalen(url, { rustig, naar, weg, vers, merk, ingepakt }) {
  const lijst = url.endsWith('.json'), data = !lijst && url.startsWith('data/');
  // i: de poging. zonder: hoe vaak achter elkaar de verbinding wegviel, en dat telt niet als poging. nieuw: niet uit de voorraad van de browser
  for (let i = 1, zonder = 0, nieuw = vers, mis; ; ) {
    // valt de verbinding stil, dan geeft een telefoon uit zichzelf geen fout: komt er te lang niets binnen, dan opnieuw vragen
    const stop = new AbortController();
    let klok = 0, n = 0;
    const tik = () => { clearTimeout(klok); klok = setTimeout(() => stop.abort(), STIL); };
    await beurt();
    const begon = performance.now();
    try {
      tik();
      // Een bestand met een versie in zijn naam verandert nooit. De browser hoeft dan ook niet na te vragen of dat zo is. Viel de verbinding weg, dan kan
      // hij verder waar hij was; om de drie keer begint hij toch opnieuw, voor als er in de voorraad iets niet goed staat.
      const r = await fetch(data ? url + (merk ? `?v=${merk}` : versie) : url, { signal: stop.signal, priority: rustig || film.bedekt ? 'low' : 'auto', cache: lijst ? 'no-cache' : nieuw || zonder % 3 === 2 ? 'reload' : data ? 'force-cache' : 'default' });
      if (!r.ok) {
        ietsBinnen();
        const wacht = r.status === 429 || r.status === 503 ? geweigerd(r.status, klem(Number(r.headers.get('retry-after')) || 2 ** i, 1, 60) * 1000) : 0;
        throw Object.assign(new Error(`${url}: ${r.status}`), { wacht });
      }
      // Blijf voor de laadsnelheid de werkelijke netwerkbytes tellen, ook bij het uitpakken.
      const tel = (deel) => { tik(); net.bytes += deel.length; ietsBinnen(); meetNet(); };
      const bron = ingepakt ? r.body.pipeThrough(new TransformStream({
        transform(deel, uit) { tel(deel); uit.enqueue(deel); },
      })).pipeThrough(new DecompressionStream('deflate-raw')) : r.body;
      const stukken = [], lezer = bron.getReader();
      let p = 0;
      for (let s; !(s = await lezer.read()).done; ) {
        if (!ingepakt) tel(s.value);
        if (naar) naar.set(s.value, n); else if (!weg) stukken.push(s.value); n += s.value.length;
        while (naar && stroom?.grof > 3 && !document.hidden) { tik(); await pauze(60); }        // eerst de vorm waar je staat
      }
      clearTimeout(klok);
      if (naar && n !== naar.length) throw new Error(`${url}: ${n} van ${naar.length} bytes`);
      if (!gehad.has(url)) { gehad.add(url); opgehaald += ingepakt ?? n; }
      if (naar || weg) return naar;
      const b = new Uint8Array(n);
      for (const s of stukken) { b.set(s, p); p += s.length; }
      return b.buffer;
    } catch (e) { mis = e; } finally { clearTimeout(klok); meetNet(); net.lopend--; net.laatst = performance.now(); }
    // Halverwege afgebroken, of geen antwoord terwijl er ook niets anders binnenkomt: dan ligt het aan de verbinding en niet aan dit bestand. Dan blijft
    // hij het zeker vijf minuten proberen. Weigert de server daarna, dan heeft dit bestand al zijn kansen nog.
    const stil = net.kreeg < begon;
    if (['TypeError', 'AbortError'].includes(mis.name) && (n || stil)) {
      if (++zonder > 60) throw mis;
      if (stil && zonder > 1) verbinding(false);
      await Promise.race([pauze(Math.min(500 * zonder * zonder, 5000)), weerOnline()]);
      continue;
    }
    if (i >= (mis.wacht ? 8 : 4)) throw mis;
    await pauze(mis.wacht || 500 * i * i);
    i++; zonder = 0; nieuw = true;               // in de voorraad kan nu die weigering staan
  }
}

// ---------------------------------------------------------------- toestand
if (zoek.has('kaal')) toneel.classList.add('kaal');          // alleen het beeld, om te vergelijken
let inhoud, motor, model, stroom, texturen, loper, vloer, vooraf, punten = [], begin, klaar = false;
/** Komt goed zodra het model staat, en gaat mis als de start mislukt. */
const gestart = (() => { let goed, mis; const p = new Promise((ok, nee) => { goed = ok; mis = nee; }); p.catch(() => {}); return Object.assign(p, { goed, mis }); })();
const S = { schaal: KEUZE.begin, vast: 0, drempel: KEUZE.drempel, stil: 0, onrust: 0, schaduwLater: false, stops: -0.5, doel: -0.5, went: false, direct: 4, weer: 0, betr: 0, betrDoel: 0, stapelen: true, contact: zoek.get('contact') === 'uit' ? 0 : 1, vastContact: zoek.get('contact') !== 'scherm', ruimteContact: !ZUINIG && zoek.get('contact') !== 'vloer',
  autoContact: zoek.get('contact') !== 'fijn', fijnContact: zoek.get('contact') !== 'ruimte', schermContact: zoek.get('contact') !== 'vast', gewicht: 0, fijn: 0, rust: false };
const meet = { t: [], fps: 0, gpu: 0, gpuRij: [], laatst: 0 };
const minder = matchMedia('(prefers-reduced-motion: reduce)');        // vraagt iemand op zijn apparaat om minder beweging
const onrustig = (n = 10) => { S.onrust = Math.max(S.onrust, n); S.rust = false; };
// Motion blur, van 0 (uit) tot 10: dan staat de sluiter 1/48 seconde open, zoals bij film. Wie op zijn apparaat om minder beweging vraagt, begint op 0.
const geluid = new Geluid({ haal, onthoud, knop: $('geluid'), zuinig: !!navigator.connection?.saveData });
S.blur = klem(Math.round(Number(zoek.get('blur') ?? onthoud.lees('volledig-blur') ?? (minder.matches ? 0 : 3))) || 0, 0, 10);

// ---------------------------------------------------------------- het weer (zie zetWeer in kijker.js)
let weerNu = 0;
let licht, weer = null;                      // weer: het levende weer (weerlaag.js), als dat aanstaat
function zetWeer(w) {
  if (weer && S.weer !== w) weer.zet({ dek: w, meteen: false });
  S.weer = w; if (!weer) geluid.wind(3 + 3 * w);                  // m/s: onder de wolken waait het wat harder
  const m = inhoud, h = m.hemel_vlak || [1.09, 1.49, 2.22], r = eenheid(m.zon.richting), sin = r[1];
  const hemel = [0.8 + 15.5 * Math.sqrt(sin), 0.3 + 45 * sin, 0.3 + 21 * sin], direct = [Math.exp(-0.21 / sin), Math.exp(-0.8 / sin)];
  const half = hemel[1] / hemel[0], vol = hemel[2] / hemel[0], deel = 1 + (4 * half - vol - 3) * w + (2 * vol + 2 - 4 * half) * w * w;
  const zonDeel = w >= 1 ? 0 : (1 - w) ** (Math.log(direct[1] / direct[0]) / Math.log(0.5)), grijs = glad(w, 0, 1), E0 = inprod(h, HELDER), E = E0 * deel;
  licht = {
    zon: r, zonDeel, zonKleur: m.zon.kleur.map((k) => k * m.zon.sterkte * zonDeel), zacht: 1 + 5 * w, grijs, glans: deel,
    hemelDeel: [0.97, 1, 1.05].map((t, k) => meng(deel, (E * t) / h[k], grijs)), hemelVlak: h, zonVlak: m.zon.kleur.map((k) => k * m.zon.sterkte * sin),
    lucht: [0, deel, (9 * E) / (7 * Math.PI), E0 / Math.PI],
  };
  onrustig(16);
}

// ---------------------------------------------------------------- belichting
// Gemeten in het beeld zelf (MEET in shaders.js), zoals een camera en je oog dat doen: waar je ook staat is er genoeg te zien. Niet
// helemaal: in de hal blijft het iets donkerder dan op het plein. Binnen een beeld krijgt elke plek daarna nog zijn eigen belichting:
// schaduw omhoog en fel licht omlaag, als [deel dat eraf gaat, hoogstens zoveel stops].
// Het licht waar de zon niet komt gaat een eind naar wit (witter: 0 zoals gemeten, 1 helemaal), zie wen in shaders.js.
const OVERDAG = -0.5, LICHT = { witter: 0.7, nul: 0, deel: 0.85, laagst: -1.5, hoogst: 10.5, plaatselijk: [0.45, 2.6, 0.3, 1.6] };
function gemeten(licht, belichting) {
  // De klassekleuren trekken zich niets van de belichting aan en zeggen er dus ook niets over. De lucht en de ruiten krijgen dan die van overdag.
  S.doel = S.betrDoel || S.betr > 0.01 ? OVERDAG : klem(LICHT.nul - LICHT.deel * (licht - Math.log2(belichting)), LICHT.laagst, LICHT.hoogst);
  if (S.direct) { S.direct--; S.stops = S.doel; onrustig(4); } else if (Math.abs(S.doel - S.stops) > 0.08) S.rust = false;
}
function belicht(dt) {
  // Beginnen bij een duidelijk verschil en dan doorgaan tot het klopt. Met een en dezelfde grens blijft hij daar omheen schommelen, want
  // de meting varieert van beeld tot beeld een beetje.
  S.went = Math.abs(S.doel - S.stops) > (S.went ? 0.01 : 0.08);
  if (S.went) S.stops += (S.doel - S.stops) * (1 - Math.exp(-dt * 2.5));
  return S.went;
}

// ---------------------------------------------------------------- de klok op de luifel loopt op de tijd in Nijmegen
const klokTijd = new Intl.DateTimeFormat('nl-NL', { timeZone: 'Europe/Amsterdam', hour: 'numeric', minute: 'numeric', hourCycle: 'h23' });
let klokNu = -1, klokSprong = null, klokGekeken = 0;
function zetWijzers(minuten) {
  motor.wijzerInfo.forEach((w, i) => {
    const uren = w.rol === 'uur' ? minuten / 60 : (minuten % 60) / 5, p = w.draaipunt;
    motor.wijzers[i] = keer(schuif(...p), keer(draaiOm(w.as, (-(uren - w.stand_uur) * Math.PI) / 6), schuif(-p[0], -p[1], -p[2])));
  });
}
function stapKlok(dt, nu) {
  const gekozen = weer?.minuten;               // de tijd van het levende weer: de klok hoort bij het licht
  if (!klokSprong && nu - klokGekeken < (gekozen === undefined ? 500 : 60)) return false;
  klokGekeken = nu;
  const d = Object.fromEntries(klokTijd.formatToParts(new Date()).map((p) => [p.type, +p.value])), m = (gekozen ?? d.hour * 60 + d.minute) % 720;
  // schuift iemand door de dag, dan springt de klok mee: zonder tik en zonder slag
  if (klokNu < 0 || (m !== klokNu && !klokSprong && (m - klokNu + 720) % 720 !== 1)) { klokNu = m; zetWijzers(m); for (const c of motor.kaskades) c.vers = c.maat > 60 && c.vers; return true; }
  if (m !== klokNu && !klokSprong) { klokSprong = { van: m < klokNu ? klokNu - 720 : klokNu, naar: m, t: 0 }; klokNu = m; geluid.minuut(m); }
  if (!klokSprong) return false;
  const t = (klokSprong.t = Math.min(1, klokSprong.t + dt / 0.35)), k = 1 - (1 - t) ** 3 + Math.sin(t * Math.PI) * 0.08 * (1 - t);
  zetWijzers(klokSprong.van + (klokSprong.naar - klokSprong.van) * k);
  if (t >= 1) { zetWijzers(klokSprong.naar); klokSprong = null; for (const c of motor.kaskades) c.vers = c.maat > 60 && c.vers; }
  return true;
}

// ---------------------------------------------------------------- schaduw: drie bewaarde kaarten, hoogstens een per beeld opnieuw
let schaduwLaatst = 0;
let schaduwBeurt = 0, schaduwBeeld = -99;
// Kortste afstand tot de twee rechthoeken van de halvloer, ook aan de buitenkant.
// De bol om een hele rij platen komt meters voorbij de gevel en is hiervoor te ruim.
function afstandHal([x, y, z]) {
  const h = inhoud.hal, breed = Math.abs(x), [zij, deur] = h.deur_z;
  const zaal = Math.hypot(Math.max(0, breed - h.x[1]), Math.max(0, z - zij, -h.y[1] - z));
  const portaal = Math.hypot(Math.max(0, breed - 5.8), Math.max(0, z - deur, zij - z));
  return Math.hypot(Math.min(zaal, portaal), y - h.z[0]);
}
function kiesSchaduw(nu, zon) {
  // Houd bij het passeren van een deur hetzelfde schaduwraster. Alleen het richtpunt
  // schuift geleidelijk verder naar voren als we de hal achter ons laten.
  const ver = glad(afstandHal(loper.oog), 4, 12), kijk = vooruit(loper.yaw), maten = [ver < 0.5 ? 44 : 46, 130, 420];
  let oudst = -1, eerder;
  for (let k = 0; k < maten.length; k++) {
    const maat = maten[k], c = motor.kaskades[k], p = plus(loper.pos, kijk, k ? maat * 0.3 : meng(6, 46 * 0.3, ver));
    const midden = [p[0], k ? 6 : meng(inhoud.hal_three.min[1] + 6, 6, ver), p[2]];
    // Wissel de maat pas wanneer de kaart toch al moet opschuiven.
    const afstand = c.nr < 0 ? Infinity : Math.hypot(midden[0] - c.midden[0], midden[2] - c.midden[2]);
    if (afstand > c.maat * 0.18) { motor.richtSchaduw(k, midden, maat, zon); return { kaart: k }; }
    // Hoogstens 2,6 m eerder. Geen nieuwe projectie vastleggen zolang
    // de motor nog kan kiezen voor glas, water of een kubuszijde.
    if (k === 1 && afstand >= c.maat * 0.16) eerder = midden;
    if (!c.vers && oudst < 0) oudst = k;
  }
  // Beweegt de zon, dan draaien de kaarten een voor een mee. Bij een vrije beurt tussen twee wateropnamen kan de zon één beeld eerder mee.
  if (weer && motor.nr - schaduwBeeld >= zonInterval(weer, motor, S.stil > 2)) for (let i = 0; i < 3; i++) {
    const k = (schaduwBeurt + i) % 3, c = motor.kaskades[k];
    if (inprod(c.zon, zon) < Math.cos((weer.loopt ? 0.12 : 0.02) * Math.PI / 180)) { motor.richtSchaduw(k, c.midden, c.maat, zon); schaduwBeurt = k + 1; schaduwBeeld = motor.nr; return { kaart: k }; }
  }
  if (oudst >= 0 && (motor.schaduwWacht || nu - schaduwLaatst > (stroom.onderweg || stroom.vooruit ? 700 : 60))) {
    return { kaart: oudst, onderhoud: true };
  }
  return eerder ? { eerder } : null;
}

// ---------------------------------------------------------------- welke texturen van dichtbij te zien zijn
let nodigLaatst = 0;
/** Hoeveel grover het mag zijn, [buiten, binnen]: wat aan de andere kant van de gevel staat zie je alleen door een deur of een raam. Sta je daar
 *  vlak voor, dan is het even scherp als wat er aan jouw kant staat. */
function grover([x, y, z] = loper.pos) {
  const [voor, achter] = inhoud.hal.y, binnen = vloer.isBinnen([x, y, z]);        // y in Blender is -z hier
  const f = klem(1 + ((binnen ? Math.min(-voor - z, z + achter) : Math.max(z + voor, -achter - z, Math.abs(x) - 56)) - 3) / 6, 1, 3);
  return binnen ? [f, 1] : [1, f];
}
/** Welke maat van welke textuur hoort daarbij? dichtst: hoe ver het dichtstbijzijnde stuk van elk materiaal is. Geeft per naam [maat, belang]. */
function texturenBij(dichtst, f, perRad, oog = loper.oog) {
  // hoe dichterbij hoe belangrijker, en wat achter de gevel staat komt daarna
  const nodig = new Map(), vraag = (naam, perMeter, d, telt) => {
    const t = texturen.t.get(naam);
    if (!t) return;
    const maat = Math.floor(Math.log2(Math.max(1e-6, (perMeter * d) / perRad)) + 0.15), oud = nodig.get(naam);
    nodig.set(naam, [Math.max(0, Math.min(maat, oud ? oud[0] : 99)), Math.max(telt, oud ? oud[1] : 0)]);
  };
  const hal = afstandHal(oog);
  motor.stof.forEach((s, g) => {
    const steen = s.soort.halvloer, zichtbaar = dichtst[g] !== Infinity;
    if (!zichtbaar && !(steen && hal < 6)) return;
    // Door een deur telt de vloer even zwaar als binnen. Houd vlakbij ook bij omdraaien
    // een tussenmaat klaar, zonder alle fijne kaarten van het interieur op te vragen.
    const factor = steen ? 1 : f[model.binnen[g]];
    const d = steen ? Math.max(0.6, hal - 2) : Math.max(dichtst[g], 0.6) * factor;
    const telt = (steen && hal < 10 ? 3 : 1) / (factor * factor * Math.max(d, 1));
    const t = s.m?.tegel, l = inhoud.dicht[s.naam] || 0;
    if (s.kleur && t) for (const n of [s.kleur, s.nr]) {
      const x = texturen.t.get(n);
      if (!x) continue;
      if (steen && !zichtbaar) nodig.set(n, [x.tussen, 0.5]);
      else {
        // Op telefoonformaat kost de stap van 1024 naar 2048 voor de kleur 3 MiB.
        // Geef het dambord nabij de deur voorrang boven het fijne reliëf, binnen hetzelfde budget.
        const belang = steen && n === s.kleur && x.ruim ? telt * meng(8, 1, glad(hal, 4, 8)) : telt;
        vraag(n, t.coord === 'lm' ? l * x.b : x.b / t.maat_m[0], d, belang);
      }
    }
    // licht telt zwaarder: op een kleine maat loopt het licht van het ene vlak door in het andere
    if (s.lm) for (const n of [s.lm, s.lmZon]) { const x = texturen.t.get(n); if (x) vraag(n, l * x.b, d, telt * 4); }
    if (s.glas && s.kleur) nodig.set(s.kleur, [0, 5]);      // het patroon van het glas in lood is klein en zie je overal
  });
  motor.planten?.texturen?.forEach((n) => nodig.set(n, [0, 1]));
  return nodig;
}
function texturenNodig() {
  // op een vorm met gaten heb je niets aan een scherpe textuur, en een grote textuur laat de overgang van de film haperen
  texturen.stap(texturenBij(motor.keus.dichtst, grover(), motor.perRad), stroom.grof > 3 || overgang() ? 1 : telefoon ? 5 : 8);
}

// ---------------------------------------------------------------- de regelaar: zo scherp als vloeiend gaat
// Omlaag zodra beelden te laat komen, en omhoog zolang er ruimte is: hoe meer de videokaart overhoudt, hoe sneller. Kan het scherm zelf niet sneller (een telefoon in de
// spaarstand geeft 30 beelden per seconde), dan helpt kleiner tekenen niet en gaat de scherpte terug.
const R = { laatst: 0, plafond: 1, plafondTot: 0, plafondDrie: 0, raster: 16.7, voor: 0, voorTijd: 0, grover: 1 };
const middelste = (a) => [...a].sort((x, y) => x - y)[a.length >> 1];
function regel(nu) {
  if (S.vast) { S.schaal = S.vast; return; }
  if (nu - R.laatst < 400 || meet.t.length < 12) return;
  R.laatst = nu;
  const f = middelste(meet.t.slice(-20)), g = meet.gpuRij.length >= 4 ? middelste(meet.gpuRij.slice(-12)) : 0, laat = f > R.raster * 1.17;
  meet.gpuRij.length = 0;
  if (laat || g > 15.5) {
    if (!R.voor) { R.voor = S.schaal; R.voorTijd = f; }
    if (S.schaal > KEUZE.laagst * 1.01) { S.schaal *= g > 13 ? klem(Math.sqrt(12.5 / g), 0.8, 0.95) : 0.92; R.plafond = S.schaal; R.plafondTot = nu + 8000; R.plafondDrie = motor.meting.driehoeken; }
    else if (laat && ((R.voor > KEUZE.laagst * 1.15 && f > R.voorTijd * 0.92) || (g && g < 12) || R.grover >= 2.5)) { R.raster = f; S.schaal = R.voor; R.voor = 0; R.plafondTot = 0; }
    else if (laat) R.grover = Math.min(2.5, R.grover * 1.15);
  } else {
    R.voor = 0;
    if (f < R.raster * 0.8) R.raster = Math.max(16.7, f);
    const zwaar = nu < R.plafondTot && motor.meting.driehoeken > R.plafondDrie * 0.8;         // het plafond geldt zolang het beeld even zwaar is
    if (!g || g < 12.5) S.schaal = Math.min(S.schaal * (g ? klem(Math.sqrt(13.5 / g), 1.04, 1.15) : 1.03), zwaar ? R.plafond : KEUZE.grootst);
    if (S.schaal > KEUZE.begin * 0.9) R.grover = Math.max(1, R.grover * 0.95);
  }
  S.schaal = klem(S.schaal, KEUZE.laagst, KEUZE.grootst);
}

// ---------------------------------------------------------------- het levende weer: zon, lucht en wolken van nu (weerlaag.js)
let levendBezig = null, weerpaneel = null, weerStand = 'uit';        // weerStand: voor onder Meer, met de reden als het niet lukte
/** De knop Weer met zijn paneel (weerpaneel.js), in plaats van de schuif Bewolkt. */
async function maakWeerpaneel() {
  const { maakPaneel } = await import('./weerpaneel.js');
  weerpaneel = maakPaneel({ knop: $('weerknop'), paneel: $('weerpaneel'), onder: document.querySelector('.onder'), weer: () => weer, zetAan: () => zetLevend(true) });
  $('weer').closest('label').hidden = true; $('weerknop').hidden = $('weerpaneel').hidden = $('weerbron').hidden = false;
}
const heeftWeer = () => !!inhoud.weer;
/** Het weer gaat vanzelf aan. Niet met #levend=uit, en niet op een telefoon die zuinig met geheugen is (na een vastloper een dag lang). Liep hij door het weer nog
 *  eens vast, dan kwam hij bij de gewone kijker uit en was hij het hele model kwijt. Met de weerknop kan het alsnog. */
const weerNiet = vastgelopen ? 'uit: de pagina liep net vast' : telefoon && ZUINIG ? 'uit: zuinig met geheugen' : '';
const weerVanzelf = () => heeftWeer() && zoek.get('levend') !== 'uit' && !weerNiet;
/** In het adres: #tijd=1937-06-21T19:15Z&soort=licht&tempo=60 (alle drie mogen weg). */
function zetLevend(aan) {
  return (levendBezig = (levendBezig || Promise.resolve()).then(async () => {
    $('levend').checked = aan;
    if (aan === !!weer) return;
    if (!aan) { weer.weg(); weer = null; weerStand = 'uit'; S.stil = 0; geluid.wind(3 + 3 * S.weer); geluid.regen(0, 0, 0); weerpaneel?.lees(); return; }
    $('levend').disabled = true; weerStand = 'laden';
    let w = null;
    try {
      await gestart;          // de weerknop is er eerder dan de lucht van het model, en daar rekent het weer mee
      const { Weerlaag } = await import('./weerlaag.js');
      w = await Weerlaag.maak({ motor, model, inhoud, telefoon, onrustig, minder, haal: async (n) => pakUit(await haal(`data/${n}`, n.startsWith('weer_') ? { merk: inhoud.weer.merk } : {})) });
      w.zet({ tijd: zoek.get('tijd') || undefined, soort: zoek.get('soort') || undefined, tempo: Number(zoek.get('tempo')) || 0 });
      if (!zoek.has('soort') && S.weer) w.zet({ dek: S.weer });
      await w.weerlicht.klaarVoor(w.zon);
      for (let i = 0; w.meteen && i < 300; i++) { w.stap(1 / 60); await new Promise((ok) => setTimeout(ok, 16)); }          // pas wisselen als het licht klopt
      w.begin(); weer = w; S.direct = 6; S.stil = 0; weerStand = 'aan';
    } catch (e) { console.error('weer:', e); $('levend').checked = false; weerStand = `lukte niet: ${e?.message || e}`; }
    $('levend').disabled = false;
    weerpaneel?.lees();
  }));
}

// ---------------------------------------------------------------- meten op dit toestel (meten.js)
let meting = null;
const gehoord = { aan: 0, alles: 0 };              // in hoeveel beelden van de meting er geluid klonk: ook dat kost rekentijd
/** Voor de meting: het weer aan met dit tempo, uit (null), of zonder tempo terug zoals het voor de meting stond. */
let weerVoor = null;
async function meetWeer(tempo) {
  weerVoor ??= { aan: !!weer, tijd: weer?.tijd, tempo: weer?.tempo };
  const terug = tempo === undefined, aan = terug ? weerVoor.aan : tempo !== null;
  await zetLevend(aan);
  if (aan && !weer) throw new Error('het levende weer ging niet aan');
  if (aan) weer.zet(terug ? weerVoor : { tijd: null, tempo });
  if (terug) weerVoor = null;
}
function maakMeting() {
  const scherm = () => `${screen.width} × ${screen.height}, ${getal(devicePixelRatio, 2)} beeldpunten per punt; tekent ${motor.uit.join(' × ')}`;
  meting = new Meting({
    motor, loper, S, KEUZE, onthoud, spring, bij: (naam) => punten.find((p) => p.naam === naam), ga: (p) => { kiesPunt(p); loper.ga(p); },
    laadt: () => planten.nog > 0 || stroom.onderweg > 0 || texturen.onderweg > 0 || stroom.binnen.length > 0, geheugen: () => { const s = stand(); return s.vorm + s.textuur + s.rest; },
    weer: heeftWeer() && meetWeer,
    toestel: () => [...(glas?.keuze == null ? [] : [`Glasreflecties: met de hand op hoogstens ${glas.keuze} gezet`]), `Geluid: ${geluidTijdens(gehoord)}`, ...(heeftWeer() ? [] : ['Levend weer: niet gemeten']), `Browser: ${navigator.userAgent}`, `Videokaart: ${motor.kaart || 'onbekend'}; scherm ${scherm()}`, `Kijker: ${document.documentElement.dataset.versie || 'los'}, model ${versie.replace('?v=', '')}, stand ${KEUZE.naam}${ZUINIG ? ', zuinig' : ''}${motor.fouten.length ? `; ${motor.fouten.length} fouten van de videokaart, de eerste: ${motor.fouten[0].slice(0, 160)}` : ''}`],
  });
  const kaart = $('meting'), uit = $('uitslag'), begin = $('meet-begin'), kopie = $('meet-kopie');
  const toon = ({ fase, tekst, klaar: af }) => { $('meet-fase').textContent = fase; uit.value = tekst; uit.hidden = kopie.hidden = !/^(Rondje|Ging mis)/m.test(tekst); schrijf(begin, af ? 'Nog eens' : 'Stoppen'); begin.disabled = false; $('meet-dicht').hidden = !af; };
  const open = (o) => { toneel.classList.toggle('meet', o); kaart.hidden = !o; if (o) begin.focus(); };
  $('rondje').addEventListener('click', () => open(true));
  $('meet-dicht').addEventListener('click', () => open(false));
  begin.addEventListener('click', () => { if (meting.bezig) { meting.stop = true; begin.disabled = true; } else { gehoord.aan = gehoord.alles = 0; meting.alles(toon, zoek.get('meten') > 0 ? { warm: zoek.get('meten') * 60000 } : {}); } });       // #meten=3: al na drie minuten warm
  kopie.addEventListener('click', async () => {
    let goed = true;
    try { await navigator.clipboard.writeText(uit.value); } catch { uit.focus(); uit.setSelectionRange(0, uit.value.length); goed = document.execCommand('copy'); }
    kopie.textContent = goed ? 'Gekopieerd' : 'Houd de tekst vast om te kopiëren'; setTimeout(() => { kopie.textContent = 'Kopieer de uitslag'; }, 2500);
  });
  if (heeftWeer()) $('meet-fase').textContent = $('meet-fase').textContent.replace('13 minuten', '16 minuten');
  if (zoek.has('meten')) film.voorbij.then(() => open(true));
}
/** Alleen het vaste rondje, voor het gereedschap. */
async function meetRondje() { if (!meting || meting.bezig) return; meting.stop = false; meting.bezig = true; try { return (meet.rondje = await meting.rondje()); } finally { meting.bezig = false; } }

// ---------------------------------------------------------------- de lus
let vorige = performance.now(), getekend = -1e9;
function lus(nu) {
  requestAnimationFrame(lus);
  const dt = Math.min(0.1, (nu - vorige) / 1000), ms = nu - vorige;
  vorige = nu;
  if (!klaar || document.hidden || meting?.wacht) return;
  if (maatNieuw) { maatNieuw = false; maatAan(); }
  const bedekt = film.bedekt;
  if (bedekt) naarFotograaf(); else fotograaf = '';
  const stilgezet = glas?.rijd(nu);           // tijdens Vergelijk hier volgt de camera zijn baan, en staan het weer en de klok stil
  const beweegt = loper.stap(dt), went = belicht(dt), klok = !stilgezet && stapKlok(dt, nu);
  if (geluid.kan) try { geluid.begin(!bedekt); geluid.stap(dt, nu, loper); } catch (e) { geluid.stop(e); }        // ook als er niets getekend hoeft te worden. Gaat het mis, dan loopt het beeld door
  if (meting?.bezig) { gehoord.alles++; if (geluid.klinkt) gehoord.aan++; }
  if (Math.abs(S.betr - S.betrDoel) > 1e-3) { S.betr += (S.betrDoel - S.betr) * (1 - Math.exp(-dt * 10)); onrustig(4); } else S.betr = S.betrDoel;
  const nieuw = stroom.leeg(KEUZE.perBeeld);
  if (nieuw === 2) { motor.lijstNieuw = true; for (const c of motor.kaskades) c.vers = false; onrustig(8); } else if (nieuw) S.schaduwLater = true;
  if (S.schaduwLater && (beweegt || stroom.aantal === model.paginas.length)) { S.schaduwLater = false; for (const c of motor.kaskades) c.vers = false; }
  if (beweegt) { if (S.stil > 2) meet.t.length = meet.gpuRij.length = 0; S.stil = 0; S.gewicht = 0; S.rust = false; } else S.stil++;
  // Achter de film is het model niet te zien. Dan is een beeld per seconde genoeg: zo staat alles vast op de videokaart, en blijft de film vloeiend.
  // Leeft de lucht, dan is het beeld nooit af. Sta je stil, dan is dertig keer per seconde genoeg: wolken schuiven dan minder dan een beeldpunt per beeld.
  const leeft = !!weer?.leeft, volgt = leeft && S.stil > 60;        // volgt: het beeld telt al kort mee, en loopt vanzelf mee met de belichting en de zon
  if ((went && !volgt) || klok) onrustig(3);
  const traag = leeft && S.stil > 30 && !S.onrust && !weer.loopt && !meting?.bezig;
  // In de hal zie je de lucht alleen door de vensters: daar zijn tien beelden per seconde genoeg, en dat spaart de batterij
  if (traag && nu - getekend < (vloer.isBinnen(loper.pos) ? 95 : 30)) return;
  if ((S.rust && !leeft) || (bedekt && nu - getekend < 1000)) {
    meet.t.length = 0;
    if (nu - nodigLaatst > 160) { nodigLaatst = nu; stroom.vraag(stroom.drempel); texturenNodig(); }
    if (nu - meet.laatst > 500) { meet.laatst = nu; toonMeting(); }
    return;
  }
  getekend = nu;
  if (ms < 200) { meet.t.push(ms); if (meet.t.length > 60) meet.t.shift(); }
  meting?.beeld(ms);

  const stil = S.stil > 2;
  if (!stil) regel(nu);
  const dtWeer = stilgezet ? 0 : Math.min(0.25, (nu - weerNu) / 1000); weerNu = nu;
  const zonlicht = weer ? weer.stap(dtWeer, vloer.isBinnen(loper.pos), loper.oog) : licht; if (weer?.meteen || weer?.vlug) S.direct = 6;        // na een sprong begint de belichting opnieuw, in plaats van te volgen
  // Het geluid krijgt de wind met de klok van de planten, zodat een boom ruist als hij buigt. Bij minder beweging staan de planten stil: dan geen klok mee,
  // en waait het geluid op zijn eigen klok. Elk beeld mag: het geluid laat zelf weg wat niet verandert.
  if (weer) { geluid.wind(weer.nu.wind, weer.leeft ? weer.tel : undefined); geluid.regen(weer.nu.regen, weer.nat.stenen, weer.nat.plassen); }
  const keuze = zonlicht.zonDeel > 0 ? kiesSchaduw(nu, zonlicht.zon) : null;
  const kaart = keuze?.kaart ?? -1;
  if (kaart >= 0 && !volgt) onrustig(6);
  const druk = S.onrust > 0;
  if (druk) { S.onrust--; S.gewicht = Math.min(S.gewicht, 10); }
  const drempel = stil ? Math.min(S.drempel, KEUZE.stilDrempel) : S.drempel * R.grover;
  if (stil !== S.wasStil) { motor.lijstNieuw = true; S.wasStil = stil; }
  const aan = S.stapelen;
  // Fijne golven in de kap komen pas terug als er genoeg beelden gemiddeld zijn, en rustig aan. Loop je weer, dan zijn ze zo weg.
  S.fijn = S.direct > 0 || !aan ? 0 : stil && S.gewicht > 40 ? Math.min(1, S.fijn + dt / 1.5) : Math.max(0, S.fijn - dt / 0.2);
  motor.teken({
    oog: loper.oog, yaw: loper.yaw, pitch: loper.pitch, rol: loper.rol, schuif: loper.schuif, fov: loper.zicht, schaal: stil && aan ? Math.max(S.schaal, S.vast || Math.min(KEUZE.grootst, 0.9)) : aan ? S.schaal : S.vast || 1,
    belichting: 2 ** S.stops, plaatselijk: LICHT.plaatselijk.map((x, i) => (i % 2 ? x : x * (1 - S.betr))), witter: LICHT.witter * (weer?.witter ?? 1), meteen: S.direct > 0, licht: zonlicht, lucht: weer?.tekenLucht, over: weer?.over, vloer: spiegelVloer(dt), wolken: weer?.wolken, drift: weer?.sterren?.sterk && weer.nu.dek < 0.02 ? undefined : weer?.lucht.drift, loopt: weer?.loopt, betr: S.betr, stil, fijn: S.fijn, drempel, grover: grover(), kies: beweegt || bedekt, schaduwKaart: kaart, onderhoud: keuze?.onderhoud, middenVooruit: keuze?.eerder,
    contact: S.contact, vastContact: S.vastContact, ruimteContact: S.ruimteContact, autoContact: S.autoContact, fijnContact: S.fijnContact, schermContact: S.schermContact, hoogstens: !aan ? 0 : stil && !druk ? 400 : 9, grens: !aan ? 0.01 : stil && !druk ? 0 : 1.15, kort: leeft && [weer.valt ? 9 : 0, 32, 60, weer.sterren?.sterk ? 1 : 0], scherpte: stil ? 0.25 : 0.45,
    sluiter: beweegt && !S.direct ? S.blur / 480 / Math.max(dt, 1 / 240) : 0,        // in beelden: zo waait het bij 30 beelden per seconde even ver uit als bij 120
  });
  glas?.beeld(nu);
  if (kaart >= 0 && !motor.schaduwWacht) schaduwLaatst = nu;
  S.gewicht++;
  // sta je stil en is alles binnen, dan is het beeld na een tijdje af: niet meer tekenen spaart de batterij
  if (!glas?.dicht && (bedekt || nu - nodigLaatst > (stroom.tekort && stroom.onderweg < stroom.tegelijk ? 45 : 160))) {
    nodigLaatst = nu;
    // Onderweg telt vooral waar je aankomt: dan staat het daar al als je er bent.
    const v = loper.vlucht, eind = v?.pad.at(-1), straks = v && { ...motor.beeldVan({ oog: eind, yaw: v.yaw, pitch: v.pitch, fov: v.fov }), grover: grover(eind), telt: v.lopen ? 1 : 0.4 };
    model.weeg(motor.vp, motor.dek, straks); stroom.vraag(drempel); texturenNodig();
    S.gewogen = true;
  }
  // Blijft er iets te wensen over (het geheugen is vol), dan is wat er staat het beste wat gaat. Komt er een tijd niets binnen, dan
  // hoeft er ook niet getekend te worden: wat later komt maakt hem weer wakker.
  const komtNog = texturen.onderweg > 0 || (stroom.tekort > 0 && stroom.komt > 0);
  S.rust = stil && !druk && aan && S.fijn >= 1 && S.gewicht > (komtNog ? 400 : 150) && motor.kaskades.every((c) => c.vers || !zonlicht.zonDeel);
  if (nu - meet.laatst > 500) { meet.laatst = nu; toonMeting(); }
}

// ---------------------------------------------------------------- het paneel
const getal = (x, d = 0) => x.toLocaleString('nl-NL', { minimumFractionDigits: d, maximumFractionDigits: d }), mb = (x) => `${getal(x / 1e6)} MB`;
export function stand() {
  const b = motor.bytes, rij = meet.t.slice(-40), gem = rij.reduce((a, x) => a + x, 0) / (rij.length || 1);
  return { fps: gem ? 1000 / gem : 0, gpu: motor.meting.gpu, delen: motor.meting.delen, schaal: motor.inMaat[0] / motor.uit[0], uit: motor.uit, inMaat: motor.inMaat, driehoeken: motor.meting.driehoeken, blokjes: motor.meting.blokjes, opdrachten: motor.meting.opdrachten, drempel: motor.drempelNu, bladWeg: (motor.planten?.L || []).reduce((n, o) => n + (o.weg || 0), 0), paginas: stroom.aantal, plekken: stroom.plekken, tekort: stroom.tekort, vorm: b.vorm, textuur: texturen.som, weer: weer?.bytes || 0, rest: b.lijsten + b.schaduw + b.beeld + b.spiegel + b.rondom + b.lucht + (weer?.bytes || 0) + (motor.planten?.bytes || 0) + stroom.inKast, opgehaald, rust: S.rust };
}
function toonMeting() {
  if (!klaar) return;
  const s = stand();
  const komt = s.tekort > 10 && stroom.onderweg ? ' · wordt nog scherper' : '', spaar = ZUINIG ? ' · zuinig' : '';
  const zet = (id, t) => schrijf($(id), t);
  zet('m-kort', S.rust ? `stil${weer?.leeft ? ', de lucht beweegt' : komt ? '' : ': beeld af'} · ${getal(s.driehoeken / 1e6, 2)} mln driehoeken${komt || spaar}` : `${getal(s.fps)} beelden/s · ${s.gpu && !komt ? `${getal(s.gpu, 1)} ms · ` : ''}${getal(s.driehoeken / 1e6, 2)} mln driehoeken${komt || spaar}`);
  if (!$('meer').open) return;
  zet('m-fps', S.rust ? 'stil: er hoeft niets getekend te worden' : `${getal(s.fps)} per seconde`);
  zet('m-gpu', s.gpu ? `${getal(s.gpu, 1)} van de 16,7 ms die er bij 60 beelden/s zijn` : 'deze browser geeft dat niet');
  zet('m-maat', `${s.inMaat.join(' × ')} → ${s.uit.join(' × ')} (${getal(s.schaal * 100)}%)`);
  zet('m-drie', `${getal(s.driehoeken)} van ${getal(model.driehoeken)}, in ${getal(s.blokjes)} blokjes`);
  zet('m-delen', `${getal(s.paginas)} van ${getal(model.paginas.length)} delen${s.tekort ? `, ${getal(s.tekort)} ${stroom.komt ? 'onderweg' : 'passen er niet bij'}` : ''}`);
  zet('m-geheugen', `${mb(s.vorm + s.textuur + s.rest)} (vorm ${mb(s.vorm)}, texturen ${mb(s.textuur)}, rest ${mb(s.rest)})`);
  const { nagalm } = geluid.meting;
  zet('m-geluid', !geluid.kan ? 'kan niet in deze browser' : !geluid.wil ? 'uit' : !geluid.gaat ? 'tik ergens om het te horen' : geluid.klinkt && nagalm ? `nagalm hier ${getal(nagalm[1], 1)} s` : 'wordt opgehaald');
  zet('m-weer', weerStand);
  zet('m-mb', `${mb(s.opgehaald)}${!vooraf ? '' : vooraf.klaar ? ', alles is binnen' : `, ${vooraf.bij} van de ${punten.length} standpunten helemaal`}`);
}

let glas = null;                            // de keuze en de metingen van de glasreflecties (glasmenu.js)
let maatNieuw = false;
function maatAan() {
  const b = toneel.clientWidth, h = toneel.clientHeight, dpr = Math.min(devicePixelRatio || 1, 3), k = Math.min(dpr, Math.sqrt(KEUZE.punten / Math.max(1, b * h)));
  if (!motor || !b || !h) return;
  // Bij een detail geldt de beeldhoek voor de korte zijde. Zo blijft het ook op een staand scherm in beeld.
  for (const p of punten) if (p.detailFov) {
    const fov = Math.min(80, Math.atan(Math.tan(rad(p.detailFov / 2)) * Math.max(1, h / b)) * 360 / Math.PI);
    if (p.knop?.getAttribute('aria-pressed') === 'true' && !loper.vlucht && loper.fov === p.fov) loper.fov = fov;
    p.fov = fov;
  }
  motor.zetMaat(Math.max(16, Math.round((b * k) / 2) * 2), Math.max(16, Math.round((h * k) / 2) * 2));
  motor.lijstNieuw = true; S.stil = 0; onrustig(8);
}

let doelPlek = null;
function plaatsDoel() {
  requestAnimationFrame(plaatsDoel);
  if (!doelPlek || !motor?.vp) return;
  const p = keerPunt(motor.vp, doelPlek), el = $('doel');
  if (p[3] <= 0) { el.removeAttribute('data-aan'); return; }
  el.style.transform = `translate(${(p[0] / p[3] * 0.5 + 0.5) * toneel.clientWidth}px, ${(0.5 - p[1] / p[3] * 0.5) * toneel.clientHeight}px) scaleY(.45)`;
}

function bediening() {
  const rij = $('punten');
  for (const p of punten) {
    const k = Object.assign(document.createElement('button'), { type: 'button', className: 'punt', textContent: p.naam });
    if (p.binnen) k.append(Object.assign(document.createElement('i'), { className: 'binnen', title: 'binnen' }));
    k.addEventListener('click', () => gaNaar(p));
    p.knop = k; rij.append(k);
  }
  toetsen();
  $('weer').addEventListener('input', (e) => zetWeer(+e.target.value / 100));
  $('betr').addEventListener('click', () => { S.betrDoel = S.betrDoel ? 0 : 1; $('betr').setAttribute('aria-pressed', String(!!S.betrDoel)); $('legenda').toggleAttribute('data-open', !!S.betrDoel); onrustig(20); });
  $('meer').addEventListener('toggle', toonMeting);
  const blur = $('blur'), toonBlur = () => { $('blur-stand').textContent = S.blur || 'uit'; };
  blur.value = S.blur; toonBlur();
  blur.addEventListener('input', () => { S.blur = +blur.value; toonBlur(); onthoud.zet('volledig-blur', String(S.blur)); });
  $('scherpte').addEventListener('change', (e) => { S.vast = +e.target.value; onrustig(10); S.stil = 0; });
  $('fijnheid').addEventListener('change', (e) => { S.drempel = +e.target.value || KEUZE.drempel; KEUZE.stilDrempel = +e.target.value ? S.drempel : telefoon ? 0.8 : 0.6; motor.lijstNieuw = true; onrustig(10); });
  $('levend').closest('label').hidden = $('m-weer').hidden = $('m-weer').previousElementSibling.hidden = !heeftWeer();
  if (heeftWeer()) maakWeerpaneel().catch((e) => console.error('weerpaneel:', e));
  $('levend').addEventListener('change', (e) => zetLevend(e.target.checked));
  maakMeting();
  glas = maakGlasmenu({ toneel, meting, vloer, onrustig, hemel: () => weer, kijker: () => ({ profiel: KEUZE.naam + (ZUINIG ? ', zuinig' : ''), versie: `${document.documentElement.dataset.versie || 'los'}, model ${inhoud.versie || 'onbekend'}` }) });
  $('geheugen').value = ZUINIG ? 'zuinig' : 'ruim';
  $('geheugen').addEventListener('change', (e) => { onthoud.zet('volledig-geheugen', e.target.value); onthoud.zet('volledig-spoor', null); const adres = geheugenAdres(); if (adres.href === location.href) location.reload(); else location.replace(adres.href); });
  $('stapelen').addEventListener('change', (e) => { S.stapelen = e.target.checked; onrustig(4); S.stil = 0; });
  // pas in de lus, vlak voor het tekenen: een andere maat maakt het doek leeg
  new ResizeObserver(() => { maatNieuw = true; }).observe(toneel);
  // Terug van een ander tabblad of een andere app: teken alles opnieuw, ook als het beeld af was. Een iPhone laat werk vallen dat
  // vanuit de achtergrond naar de videokaart gaat.
  document.addEventListener('visibilitychange', () => { if (document.hidden || !klaar) return; motor.lijstNieuw = true; for (const c of motor.kaskades) c.vers = false; onrustig(20); });
}
/** De toetsen die niet bij het lopen horen (die staan in lopen.js): de cijfers voor de standpunten, en H of ? voor de uitleg. */
function toetsen() {
  const knop = $('toetsknop'), uitleg = $('toetsen'), toon = (aan) => { uitleg.toggleAttribute('data-open', aan); knop.setAttribute('aria-pressed', String(aan)); if (aan) $('wenk').hidden = true; };
  const open = () => uitleg.hasAttribute('data-open'), rustig = () => { loper.rustig = minder.matches; };
  rustig(); minder.addEventListener('change', rustig);
  knop.addEventListener('click', () => toon(!open()));
  if (matchMedia('(hover: hover) and (pointer: fine)').matches) $('wenk').textContent = 'WASD lopen · Shift rennen · Spatie springen · H alle toetsen';
  addEventListener('keydown', (e) => {
    if (e.metaKey || e.ctrlKey || e.altKey || e.repeat || film.bedekt || document.querySelector('dialog[open]') || /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName)) return;
    const cijfer = /^(?:Digit|Numpad)(\d)$/.exec(e.code)?.[1], punt = cijfer && punten[(+cijfer + 9) % 10];
    if (e.key === '?' || e.key.toLowerCase() === 'h') toon(!open());
    else if (e.key === 'Escape' && open()) toon(false);
    else if (e.key.toLowerCase() === 'm') geluid.wissel();
    else if (punt) gaNaar(punt);
    else return;
    e.preventDefault();
  });
  // na een klik met de muis is het toetsenbord weer voor het lopen. Wie met Tab naar een knop gaat, houdt hem
  toneel.addEventListener('click', (e) => { if (e.detail && e.target.closest('button, summary')) canvas.focus({ preventScroll: true }); });
}
/** Naar een van de vaste standpunten. */
function gaNaar(p) { kiesPunt(p); p.knop.scrollIntoView({ block: 'nearest', inline: 'nearest' }); if (minder.matches) spring(p); else loper.ga(p); }
// Het zichtbare water bepaalt het spiegelpeil, ook bij droog weer.
function spiegelVloer(dt) {
  const vlak = motor.waterpeil.stap(motor.peiling, PEIL, dt, S.direct > 0);
  if (vlak && vlak.deel < 1) onrustig(3);
  return vlak;
}
/** Ergens anders staan zonder ernaartoe te vliegen. */
function spring(s) { loper.zet(s); geluid.sprong(); S.direct = 4; S.gewogen = false; motor.lijstNieuw = true; onrustig(12); }
function kiesPunt(p) { for (const q of punten) q.knop?.setAttribute('aria-pressed', String(q === p)); }

// ---------------------------------------------------------------- van de film naar het model (film/speler.js)
// De film begint grijs, zoals de laatste foto, en klaart op tot het weer van ervoor. Bij het levende weer is dat weerVoorFilm.
let weerVoorFilm = null;
const voorFilm = {
  doek: canvas,
  weer(w) {                    // zonder getal: hoe het weer nu is
    if (w === undefined) { weerVoorFilm = weer && { van: { ...weer.doel }, duur: weer.duur || 8 }; return S.weer; }
    if (weer && weerVoorFilm) {
      const grijs = w === 1;   // achter het papier: meteen
      weer.zet({ van: weerVoorFilm.van, dek: w, meteen: grijs, duur: w ? 0.5 : weerVoorFilm.duur });
      return;
    }
    $('weer').value = String(Math.round(w * 100));
    zetWeer(w);
  },
  /** De plek van een fotograaf: plaats in de maten van het model (Blender), hoeken in graden, schuif in beeldpunten van het scherm. */
  zet({ pos, yaw, pitch, rol, fov, schuif: [x, y] }) {
    spring({ oog: b2t(pos), yaw: rad(yaw), pitch: rad(pitch), rol: rad(rol), fov, schuif: [x / toneel.clientWidth, y / toneel.clientHeight] }); kiesPunt(null);
  },
  naarBegin(ms) { kiesPunt(begin); loper.ga(begin, ms / 1000); },
};
/** Zolang de film speelt staat het model klaar op de plek van de fotograaf, ook als iemand zijn telefoon draait. */
let fotograaf = '';
function naarFotograaf() {
  const c = film.camera(), nu = JSON.stringify(c);
  loper.laatLos();
  if (c && nu !== fotograaf) { fotograaf = nu; voorFilm.zet(c); }
}
const overgang = () => !film.bedekt && !!film.camera();
/** Wacht tot alles er is wat je op die plek ziet. Is de film al voorbij, dan wacht de bezoeker ook. Dan is het genoeg als er nergens meer een gat zit, en
 *  mag de rest hoogstens een paar tellen duren. */
async function wachtOpBegin() {
  for (let goed = 0, lang = 0, meest = 1; goed < 3; ) {
    await pauze(150);
    const nog = !S.gewogen ? meest : stroom.tekort * 61e3 + texturen.nog + planten.nog, komt = stroom.onderweg || stroom.komt || (texturen.tekort && texturen.onderweg) || planten.nog;
    meest = Math.max(meest, nog);
    film.voortgang(balk.basis + (1 - balk.basis) * (1 - nog / meest));
    goed = S.gewogen && !komt ? goed + 1 : 0;
    if (film.wacht) lang += 150;
    if (S.gewogen && !stroom.grof && lang > (stroom.tekort || texturen.tekort || planten.nog ? 4000 : 600)) return;
  }
}

// ---------------------------------------------------------------- start
// De laadbalk: elk onderdeel telt mee voor zijn aandeel in het ophalen, zodat hij gelijkmatig doorloopt. Tijdens een film is dat de basis, en komt
// daarna nog wat je op de plek van de fotograaf ziet.
const balk = { basis: 0.35, deel: {}, stap(naam, aandeel, f) { this.deel[naam] = aandeel * f; const som = Object.values(this.deel).reduce((a, b) => a + b); $('ladenbalk').style.width = `${Math.round(100 * som)}%`; film.voortgang(this.basis * som); } };
const tijden = [], stip = (naam) => tijden.push([naam, Math.round(performance.now() - t0)]);
async function start() {
  await zichtbaar();
  const apparaat = await vraagApparaat();
  stip('apparaat');
  apparaat.device.lost.then((i) => {
    // Een telefoon neemt de videokaart soms af als de pagina op de achtergrond staat: dan opnieuw laden. Gebeurt het binnen een
    // minuut nog eens, dan met minder geheugen, en daarna houdt het op.
    if (herlaad()) return;
    if (telefoon && !ZUINIG && !zoek.has('ruim') && zuinigVandaag()) location.reload(); else fout(Object.assign(new Error(`De videokaart gaf het op (${i.message || i.reason}).`), { gewoon: true }));
  });
  motor = new Motor(apparaat, canvas, KEUZE);
  motor.bijLicht = gemeten;
  motor.bijGpuTijd = (g) => { meet.gpuRij.push(g); if (meet.gpuRij.length > 30) meet.gpuRij.shift(); };
  $('ladentekst').textContent = LADEN;
  const lijst = haal('data/inhoud.json').then((b) => { inhoud = JSON.parse(new TextDecoder().decode(b)); if (inhoud.versie) versie = `?v=${inhoud.versie}`; });
  let binnen = 0;
  const tel = (deel, belofte) => belofte.then((r) => { binnen += deel; balk.stap('bestanden', 0.35, binnen); return r; });
  const [werkers, blokjes, botsen, lucht, rondom] = await Promise.all([tel(0.1, Werkers.open(KEUZE.werkers, haal)),
    tel(0.45, lijst.then(() => haalBlokjes(inhoud.vorm.kop, haal))),
    ...[['botsen', 0.1], ['lucht', 0.1]].map(([n, deel]) => tel(deel, lijst.then(() => haal(`data/${n}.bin`)))),
    tel(0.25, lijst.then(() => Promise.all(['buiten', 'binnen', 'plein', ...Object.keys(inhoud.omgeving.spiegel_extra_m || {})].map(async (n) => [n, leesLicht(new Uint8Array(await pakUit(await haal(`data/spiegel_${n}.bin`))))]))))]);
  stip('eerste bestanden');
  // Optioneel en onafhankelijk van het eerste beeld. Bij een fout werkt de diepteberekening door.
  if (inhoud.contact && S.contact && S.vastContact) {
    const kop = inhoud.contact;
    haal('data/contact.bin', { merk: kop.merk, rustig: true }).then(pakUit).then((bytes) => {
      motor.zetContact(kop, bytes);
      S.gewicht = 0; onrustig(16);
    }).catch((e) => console.warn('Vaste contactschaduw overgeslagen', e.message));
  }
  if (inhoud.contact3d && S.contact && S.vastContact && S.ruimteContact) {
    // De drie delen na elkaar, met lage prioriteit. De zuinige stand houdt alleen de vloerkaart.
    const leesVeld = async () => {
      const delen = [];
      for (const [k, kop] of inhoud.contact3d.entries()) {
        const bron = await haal('data/contact3d_' + k + '.bin', { merk: kop.merk, rustig: true });
        delen.push(await pakUit(bron));
      }
      motor.zetVeld(inhoud.contact3d, delen);
      S.gewicht = 0; onrustig(16);
      // De hal kan meteen worden getoond. Als een uitsnede ontbreekt of niet
      // bij het model past, blijft de ruime kaart gewoon geldig.
      if (!S.fijnContact) return;
      async function extra(kop, pad) {
        if (!kop) return null;
        const bron = await pakUit(await haal('data/'+pad, { merk: kop.merk, rustig: true }));
        return { kop, bron };
      }
      let fijn = null;
      try {
        fijn = await extra(inhoud.contactFijn,'contact_fijn.bin');
        if (fijn) {
          motor.zetVeld(inhoud.contact3d, delen, fijn);
          S.gewicht = 0; onrustig(16);
        }
      } catch (e) {
        fijn = null;
        console.warn('Fijn snijwerk overgeslagen', e.message);
      }
      if (inhoud.contactAuto && S.autoContact) {
        try {
          const auto = await extra(inhoud.contactAuto,'contact_auto.bin');
          motor.zetVeld(inhoud.contact3d, delen, fijn, auto);
          S.gewicht = 0; onrustig(16);
        } catch (e) { console.warn('Automatische verfijning overgeslagen',e.message); }
      }
    };
    leesVeld().catch((e) => console.warn('Ruimtelijke contactschaduw overgeslagen', e.message));
  }
  if (inhoud.geluid) geluid.open(inhoud.geluid);
  model = new Model(inhoud, await pakUit(blokjes));
  vloer = new Vloer(await pakUit(botsen), inhoud);
  zetWeer(klem(Number(zoek.get('weer')) || 0, 0, 1));
  stip('model gelezen');
  const plekken = await motor.maakRuimte(Math.min(KEUZE.paginas, model.paginas.length), model.paginaBytes);
  // Programma's bouwen, de grove vorm en de kleine texturen: alles tegelijk.
  // De zon staat door de open deuren ook in het spiegelbeeld van de hal, duizenden keren zo fel als de rest: aftoppen.
  const hemel = leesLicht(new Uint8Array(await pakUit(lucht))), bronnen = Object.fromEntries(rondom), koppel = () => { motor.gebouwd = true; motor.stof.forEach((_, g) => motor.koppel(g, texturen)); motor.zetLucht(hemel); stip('programma\'s'); };
  await zichtbaar();
  const bouw = Promise.all([motor.zetModel(model, inhoud, (f) => balk.stap('programma', 0.1, f)), motor.maakKubussen({ ...bronnen, binnen: { ...bronnen.binnen, plafond: 1 } })]);
  stroom = new Stroom({ model, plekken, haal, werkers, zet: (...a) => motor.zetPagina(...a), tegelijk: telefoon ? 10 : 16, voorraad: plekken < model.paginas.length ? KEUZE.voorraad : 0, bijKapot: () => andereVersie().catch(() => {}) });
  texturen = new Texturen({ motor, inhoud, haal, werkers, budget: KEUZE.textuur, grootst: KEUZE.grootsteTextuur, bijNieuw: (t) => { if (!motor.gebouwd) return; for (const g of texturen.gebruikers.get(t.naam) || []) motor.koppel(g, texturen); if (motor.planten?.texturen.includes(t.naam)) motor.planten.koppel(texturen); if (t.belang) onrustig(6); } });
  punten = standpunten(inhoud.hal, inhoud.groepen, zoek.get('aanzicht'));
  loper = new Loper({ el: canvas, vloer, hal: inhoud.hal, plekOp: (x, y) => motor.plekOp(x, y), bijTik: (q) => { doelPlek = q; $('doel').toggleAttribute('data-aan', !!q); if (q) $('wenk').hidden = true; }, bijZelf: () => kiesPunt(null) });
  bediening(); maatAan();
  begin = punten.find((q) => q.naam === zoek.get('plek')) || punten[0];
  loper.zet(begin); kiesPunt(begin);
  if (begin !== punten[0]) begin.knop.scrollIntoView({ block: 'nearest', inline: 'nearest' });
  await Promise.all([bouw.then(zichtbaar).then(koppel), stroom.wortels((f) => balk.stap('vorm', 0.22, f)), texturen.begin((f) => balk.stap('texturen', 0.33, f))]);
  klaar = true; gestart.goed();
  stip('grove vorm en texturen');
  requestAnimationFrame(lus); requestAnimationFrame(plaatsDoel);
  toneel.classList.add('klaar');
  onthoud.zet('volledig-niet', null);
  $('m-tijd').textContent = `eerste beeld na ${getal((performance.now() - t0) / 1000, 1)} s`;
  $('m-kaart').textContent = `${motor.kaart || 'onbekend'} · stand ${KEUZE.naam}${ZUINIG ? ', zuinig met geheugen' : ''}`;
  film.voorbij.then(() => setTimeout(() => { $('wenk').hidden = true; }, 9000));
  // Een losse fotomodus na de film. Een ingebedde kijker kan zelf al een zoeker hebben.
  if (!zoek.has('kaal') && !zoek.has('meten') && zoek.get('fotomodus') !== 'uit' && !$('fotomodus')) {
    film.voorbij.then(() => import('./fotomodus.js'))
      .then(({ fotomodus }) => fotomodus({ toneel, motor, loper, geluid, onrustig, meteen: zoek.get('fotomodus') === 'aan' }))
      .catch(e => console.warn('Fotoknop niet beschikbaar', e));
  }
  const groen = zoek.get('planten') === 'uit' ? null : plantenErbij();
  // Het weer erbij voordat de film overgaat in het model: anders springt de lucht om waar je bij staat. Lukt dat niet op tijd, dan komt het erna.
  if (weerNiet) weerStand = weerNiet;
  const levend = weerVanzelf() && zetLevend(true);
  if (film.bedekt) { await wachtOpBegin(); await Promise.race([levend, pauze(4000)]); }
  stip('begin');
  film.klaar(voorFilm);
  if (geluid.kan && geluid.wil) geluid.laad();
  await levend;
  await groen;
  await laadVooruit();
}
// Bomen, struiken en gras komen als het gebouw er in het klein en in het groot staat: ze zijn samen 35 MB.
const planten = { nog: 0 };                // bytes die nog moeten komen
async function plantenErbij() {
  planten.nog = 1;
  for (let i = 1; !motor.planten && i < 8; i++) await ladePlanten().catch((e) => { console.warn('planten:', e.message); return pauze(15000 * i); });
  planten.nog = 0;
}
async function ladePlanten() {
  const delen = inhoud.planten[KEUZE.plantenSoort], maat = delen.reduce((s, [, n]) => s + n, 0);
  // Ook oudere modellen zonder ingepakte plantendelen blijven leesbaar.
  planten.nog = delen.reduce((s, [, n, z]) => s + (z ?? n), 0);
  for (let i = 0; i < 80 && (i < 4 || stroom.tekort > 40); i++) await pauze(250);
  // meteen op hun plek in één stuk geheugen: een telefoon heeft geen ruimte om dat twee keer vast te houden
  const heel = new Uint8Array(maat);
  let plek = 0;
  const [gras] = await Promise.all([haal('data/gras.bin').then(pakUit), ...delen.map(([f, n, z]) =>
    haal(`data/${f}`, { rustig: true, ingepakt: z, naar: heel.subarray(plek, (plek += n)) })
      .then(() => { planten.nog -= z ?? n; }))]);
  planten.nog = 1;                         // nu nog uitpakken, maar niet midden in de overgang
  do await zichtbaar(); while (overgang() && await pauze(200) === undefined);
  const p = new Planten(motor, inhoud, leesPlanten(heel.buffer), gras, KEUZE.planten);
  await p.maak();
  p.koppel(texturen);
  motor.planten = p; motor.lijstNieuw = true;
  for (const c of motor.kaskades) c.vers = false;
  onrustig(20);
  stip('beplanting');
}
/** De rest van het model, voor als je verder loopt. Niet als iemand op zijn data let: dan komt alleen wat hij ziet. */
async function laadVooruit() {
  const lijn = navigator.connection;
  if (lijn?.saveData || lijn?.type === 'cellular' || zoek.get('vooruit') === 'uit') return;
  const bij = (p) => ({ oog: p.oog, perRad: motor.perRadBij(p.fov), grover: grover(p.oog), drempel: KEUZE.stilDrempel });
  vooraf = new Vooruit({
    model, stroom, texturen, haal, punten: [begin, ...punten.filter((p) => p !== begin)], drempel: KEUZE.stilDrempel, gehad: (url) => gehad.has(url),
    rond: (p) => model.rondom(bij(p)), scherp: (dichtst, p) => texturenBij(dichtst, grover(p.oog), motor.perRadBij(p.fov), p.oog),
    // Wat je nu ziet gaat voor, en de overgang van de film mag niet haperen. Achter de film mag het hard, daarna rustiger.
    mag: (baan) => !glas?.vast && !document.hidden && performance.now() > net.rust && !stroom.onderweg && !(texturen.tekort && texturen.onderweg) && stroom.binnen.length < 24 && !overgang() && baan < (kalm() ? 3 : film.bedekt ? 12 : 4),
  });
  await vooraf.start();
  stip('alles');
}
function fout(e) {
  console.error(e);
  klaar = false; gestart.mis(e);
  onthoud.zet('volledig-spoor', null);
  for (const video of toneel.querySelectorAll('video')) video.pause();
  geluid.stop();
  toneel.classList.remove('klaar'); toneel.classList.add('mis', ...(e.webgpu ? ['geen'] : []));
  $('ladentekst').textContent = e.webgpu ? e.message : `Dat lukte niet: ${e.message}`;
  film.mislukt(e.message);
}
window.__station = { get weer() { return weer; }, zetLevend, get motor() { return motor; }, get model() { return model; }, get stroom() { return stroom; }, get texturen() { return texturen; }, get loper() { return loper; }, get inhoud() { return inhoud; }, get klaar() { return klaar; }, get vooraf() { return vooraf; }, film, voorFilm, geluid, net, gehad, planten, S, R, KEUZE, LICHT, meet, tijden, stand, zetWeer, onrustig, meetRondje, get meting() { return meting; }, get glas() { return glas; }, ga: (n) => spring(punten.find((p) => p.naam === n)) };
// een telefoon die ook in de zuinige stand vastliep, kan dit model niet aan
if (!navigator.gpu) fout(Object.assign(new Error('WebGPU is niet beschikbaar.'), { webgpu: true }));
else if (vastgelopen && alZuinig) fout(new Error('Het station liep ook in de zuinige stand vast.'));
else start().catch(fout);
