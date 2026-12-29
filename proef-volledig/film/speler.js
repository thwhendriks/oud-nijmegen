// De film die speelt terwijl het model laadt, en de overgang van de laatste foto naar het model.
//
// De film is een gewone video zonder geluid (hoe hij gemaakt wordt: ../../film/LEESMIJ.md). Een video loopt buiten de
// hoofddraad om, dus hij blijft vloeiend terwijl de kijker modellen uitpakt. Het laatste beeld staat hier nog eens als
// losse lagen: papier, jaartal, foto van de voorgevel, tekst. Precies op dezelfde plek, dus de wissel is niet te zien.
// Daarachter staat het model, gezien vanaf de plek van de fotograaf (RAN GN8177). Zo kan laag na laag verdwijnen:
// foto, dan het model in grijs onder een grijze lucht, dan kleur en zon.
//
// Wie de film al zag, minder beweging wil of data spaart, krijgt alleen het slot ('kort'). Zonder gegevens (de film is
// niet meegepakt, zie gereedschap/pak.mjs) doet deze module niets en laadt de kijker zoals altijd.
import gegevens from './gegevens.js?v=my99tw9q';

const html = document.documentElement, toneel = document.getElementById('toneel');
const VERSIE = new URL(import.meta.url).searchParams.get('v');
const bij = (f) => new URL(VERSIE ? `${f}?v=${VERSIE}` : f, import.meta.url).href;
const rustig = matchMedia('(prefers-reduced-motion: reduce)');
const wacht = (ms) => new Promise((ok) => setTimeout(ok, ms));
const belofte = () => { let los; const p = new Promise((ok) => { los = ok; }); return { p, los }; };
const zacht = (t) => (t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
const maak = (naam, klas, ouder, tekst) => { const e = document.createElement(naam); e.className = klas; if (tekst) e.textContent = tekst; ouder?.append(e); return e; };
const beeld = () => new Promise((ok) => requestAnimationFrame(ok));
// Het model in de grijzen van de foto. Gemeten op dak, gevel, zijvleugel en straat: grijs van de foto = 1,02 x grijs van het model + 0,235.
// In deze volgorde loopt er onderweg niets vol: Safari en Chrome geven dan dezelfde lucht.
const GRIJS = 'grayscale(1) contrast(.685) brightness(1.49)', KLEUR = 'grayscale(0) contrast(1) brightness(1)';

let fase = 'uit';             // film → wacht (het laatste beeld staat stil) → over (naar het model) → uit
let soort = null;             // heel (met de film) of kort (alleen het slot)
let maat = null, vak = null;  // liggend of staand, en hoe het doek op het scherm ligt
let lagen = null;             // de elementen
let zin = null;               // wat er op het doek staat: dat blijft zo als de telefoon draait
let vanaf = 0;                // draait de telefoon, dan gaat de andere film op dit moment verder
let kijker = null;            // wat kijker.js geeft zodra het model in beeld kan
let deel = 0, fout = null, zonder = false, beurt = 0;
const VAST = .12;             // het deel van het laden dat de film zelf is
const laden = belofte(), voorbij = belofte();
let overgang = belofte();

// ---------------------------------------------------------------- de lagen
function bouw() {
  zin = soort === 'kort' ? gegevens.wasregel : gegevens.slotregel;
  const film = maak('div', 'film', null);
  film.setAttribute('role', 'region');
  film.setAttribute('aria-label', 'Film: station Nijmegen nu, terug naar 1894, en vooruit tot vlak voor de oorlog');
  const verteld = maak('p', 'film-verteld', film, gegevens.verteld);
  const grond = maak('div', 'film-grond', film), doek = maak('div', 'film-doek', film);
  const jaar = maak('div', 'film-jaar', doek), foto = maak('img', 'film-foto', doek), regel = maak('p', 'film-regel', doek);
  jaar.setAttribute('aria-hidden', 'true');
  foto.alt = ''; foto.fetchPriority = 'low'; foto.draggable = false; foto.src = bij('voor.webp');
  const stand = maak('div', 'film-stand', film), tekst = maak('p', 'film-tekst', stand), knop = maak('button', 'film-knop', stand);
  knop.type = 'button';
  const lijn = maak('i', '', maak('div', 'film-lijn', film));
  lagen = { film, verteld, grond, doek, jaar, foto, regel, stand, tekst, knop, lijn, video: null, rest: null, start: null };
  knop.addEventListener('click', () => {
    if (fout) location.reload();
    else if (fase === 'film') naarSlot();
    else if (fase === 'wacht' && !kijker) speel();
  });
  document.fonts?.load('800 40px "Lopend"', '1940').catch(() => {});
  document.fonts?.load('600 40px "Lopend"', 'Dit').catch(() => {});
}

// Het doek is ruimer dan wat er te zien moet zijn. Het vult het scherm, en in de lengte of breedte valt er wat af; alleen
// als er anders tekst of jaartal buiten beeld raakt wordt het kleiner en loopt de achtergrond door.
function pas() {
  if (!lagen) return;
  const B = toneel.clientWidth, H = toneel.clientHeight;
  if (!B || !H) return;
  const nieuw = B / H < 1 ? 'staand' : 'liggend';
  if (nieuw !== maat) zetMaat(nieuw);
  const m = gegevens[maat], [x0, y0, x1, y1] = m.veilig;
  // de stand van het laden staat bovenin: staand boven het beeld, liggend in de hoeken ernaast. Onderin loopt de tijdlijn van de film, vrij van
  // de streep onderin een telefoon zonder knop
  const rand = getComputedStyle(lagen.film), kop = maat === 'staand' ? 48 + (parseFloat(rand.paddingTop) || 0) : 0, voet = parseFloat(rand.paddingBottom) || 10;
  const k = Math.min(Math.max(B / m.W, H / m.H), B / (x1 - x0), (H - kop - voet) / (y1 - y0));
  // op een liggende tablet reikt het jaartal tot onder de knop: daar zakt het beeld, zover er ruimte is
  const vrij = maat === 'liggend' && B / H < 1.5 ? Math.max(0, Math.min(48, H - voet - k * (y1 - y0))) : kop;
  const leg = (ruim, vol, a, b) => {                // begin van het zichtbare stuk, in maten van het doek
    const midden = (vol - ruim) / 2;
    return Math.min(a, Math.max(b - ruim, midden));
  };
  vak = { k, x: -k * leg(B / k, m.W, x0, x1), y: -k * leg(H / k, m.H, y0 - vrij / k, y1 + voet / k), B, H };
  lagen.doek.style.transform = `translate(${vak.x}px, ${vak.y}px) scale(${k})`;
  zetRegel();
  if (kijker && fase !== 'uit' && !los) kijker.zet(fotocamera());
}

function zetMaat(nieuw) {
  maat = nieuw;
  const m = gegevens[maat], { doek, foto, regel, video } = lagen;
  doek.style.width = `${m.W}px`; doek.style.height = `${m.H}px`;
  lagen.jaar.replaceChildren(...m.cijfers.map(({ t, x, y }) => {
    const b = document.createElement('b');
    b.textContent = t;
    b.style.transform = `translate(${m.ox + x}px, ${m.oy + y}px) scale(${m.schaal})`;
    return b;
  }));
  foto.style.transform = `translate(${m.ox + m.foto.x}px, ${m.oy + m.foto.y}px) scale(${m.foto.s})`;
  regel.style.width = `${m.b}px`; regel.style.fontSize = `${m.regel.fs}px`;
  zeg(zin);
  zonderRest();                                        // telefoon gedraaid: het laatste beeld van de film past niet meer
  if (video && fase === 'wacht') video.hidden = true;
  if (video && fase === 'film' && video.dataset.maat !== maat) {                   // en onderweg: de andere film, op hetzelfde moment
    vanaf = Math.max(vanaf, video.currentTime);
    zetBron(video);
    video.removeAttribute('poster');                   // liever even alleen de kleur van dit moment dan het beginbeeld
    video.addEventListener('loadedmetadata', () => { video.currentTime = vanaf; }, { once: true });
    start();
  }
}
function zeg(regels) {
  const { regel } = lagen;
  zin = regels;
  regel.replaceChildren();
  if (gegevens[maat].regels > 1) regels.forEach((r, i) => { if (i) regel.append(document.createElement('br')); regel.append(r); });
  else regel.append(regels.join(' '));
}

// de regel staat op de plek van de filmtekst, of daarboven als er na de overgang knoppen staan
function zetRegel() {
  const { regel, film } = lagen, { regel: r, ox, oy } = gegevens[maat];
  const zet = (hoger) => { regel.style.transform = `translate(${ox}px, ${oy + r.y - hoger}px)`; };
  zet(0);
  if (!film.classList.contains('film-los')) return;
  const over = regel.getBoundingClientRect().bottom + 16 - toneel.querySelector('.knoppen').getBoundingClientRect().top;
  if (over > 0) zet(over / vak.k);
}

// de plek van de fotograaf, met het model precies achter de foto, ook als het midden daarvan niet midden op het scherm ligt
function fotocamera() {
  const { lens } = gegevens[maat], f = vak.k * lens.f;
  return { ...gegevens.plek, fov: 2 * Math.atan(vak.H / 2 / f) * 180 / Math.PI, schuif: [vak.B / 2 - (vak.x + vak.k * lens.x), vak.H / 2 - (vak.y + vak.k * lens.y)] };
}

// ---------------------------------------------------------------- kleuren en de stand van het laden
const balk = document.querySelector('meta[name=theme-color]'), balkEerst = balk?.content;
let verfNu = '';
// De randen naast het doek, de tekst en de lijn bovenin, en de balk van de telefoon. In de strook van 1944 ligt er op x een grens: links en
// rechts daarvan een andere [grond, inkt], en elk onderdeel neemt de kleuren van de kant waar het staat.
function kleur(links, rechts = links, x = 0) {
  const verf = `${links} ${rechts} ${x}`;
  if (verf === verfNu) return;
  verfNu = verf;
  const { grond, tekst, knop, lijn } = lagen, B = toneel.clientWidth, bij = (u) => (u < x ? links : rechts);
  grond.style.background = links === rechts ? links[0] : `linear-gradient(90deg, ${links[0]} ${x}px, ${rechts[0]} ${x}px)`;
  for (const [e, u] of [[tekst, 60], [knop, B - 70], [lijn.parentElement, B / 2]]) {
    e.style.setProperty('--film-grond', bij(u)[0]);
    e.style.setProperty('--film-inkt', bij(u)[1]);
  }
  const midden = bij(B / 2)[0];
  if (balk && midden[0] === '#' && balk.content !== midden) { balk.content = midden; html.style.background = midden; }
}
// Hetzelfde verloop als in film/film.js: 'links' is de strook van 1944 naar 1945, en 'over' vloeit in elkaar over.
function kleurOp(t) {
  const m = gegevens[maat], g = m.grond, i = Math.max(0, g.findLastIndex(([van]) => van <= t)), [van, , , duur, hoe] = g[i];
  const p = duur ? Math.min(1, (t - van) / duur) : 1, nieuw = g[i].slice(1, 3);
  if (p === 1) return kleur(nieuw);
  const oud = g[i - 1].slice(1, 3), e = (1 - Math.cos(Math.PI * p)) / 2;
  if (hoe === 'over') return kleur([`color-mix(in srgb, ${oud[0]}, ${nieuw[0]} ${(100 * e).toFixed(1)}%)`, (e < .5 ? oud : nieuw)[1]]);
  kleur(oud, nieuw, +(vak.x + vak.k * (m.W - e * (m.W + 2 * m.buiten) + m.buiten)).toFixed(1));
}
function vooruit(d) { if (d > deel) { deel = Math.min(1, d); toonStand(); } }
/** De tekst op zijn plaats wijzigen, en alleen als het moet. Vervang je hem tussen het indrukken en het loslaten van een knop, dan geeft Safari op een Mac geen klik. */
export function schrijf(el, wat) { if (el.textContent === wat) return; if (el.firstChild) el.firstChild.data = wat; else el.textContent = wat; }
function toonStand() {
  if (!lagen) return;
  const { tekst, knop, lijn } = lagen, klaar = !!kijker;
  lijn.style.transform = `scaleX(${klaar ? 1 : deel})`;
  schrijf(tekst, fout ? 'Het laden is mislukt' : klaar ? '' : zonder ? 'Geen verbinding' : `Laden ${Math.round(deel * 100)}%`);
  schrijf(knop, fout ? 'Probeer opnieuw' : fase === 'film' ? (klaar ? 'Naar het station' : 'Overslaan') : 'Bekijk de film');
  knop.toggleAttribute('data-fout', !!fout);
  knop.toggleAttribute('data-klaar', klaar && fase === 'film');
  knop.hidden = !fout && fase === 'wacht' && klaar;
}

// ---------------------------------------------------------------- de film
function speel() {
  soort = 'heel';
  los = false;
  vanaf = 0;
  fase = 'film';
  const ik = ++beurt;
  toneel.classList.add('film-aan');
  html.dataset.film = 'heel';
  if (!lagen) { bouw(); toneel.append(lagen.film); }
  zonderRest();
  bedien(false);
  const m = gegevens[toneel.clientWidth / toneel.clientHeight < 1 ? 'staand' : 'liggend'];
  kleur(m.grond[0].slice(1, 3));
  const v = toneel.querySelector(':scope > .film-video') || document.createElement('video');      // index.html begon er al mee
  v.className = 'film-video';
  v.muted = v.playsInline = v.disableRemotePlayback = v.disablePictureInPicture = true;
  v.setAttribute('muted', ''); v.setAttribute('playsinline', ''); v.setAttribute('aria-hidden', 'true');
  v.tabIndex = -1;
  v.preload = 'auto';
  lagen.video?.remove();
  lagen.video = v;
  toonLagen(false);                                    // die staan al in de film
  lagen.doek.append(v);
  pas();
  if (v.dataset.maat !== maat) zetBron(v);
  v.addEventListener('ended', () => ik === beurt && naarSlot());
  const stuk = () => { laden.los(); if (ik === beurt) naarSlot(); };
  v.addEventListener('error', stuk);
  // Het model pas ophalen als de film helemaal binnen is. 'canplaythrough' is te vroeg: de browser rekent dan niet op alles wat er
  // daarna tegelijk wordt opgehaald, en op een trage verbinding staat de film stil. Het kost niets: de verbinding is toch al vol.
  const binnen = () => {
    const d = v.duration && v.buffered.length ? v.buffered.end(v.buffered.length - 1) / v.duration : 0;
    if (ik === beurt) vooruit(VAST * d);
    if (d > .98) laden.los();
  };
  v.addEventListener('progress', binnen);
  v.addEventListener('suspend', () => { if (v.readyState > 2) laden.los(); });         // de browser haalt uit zichzelf niet meer op
  binnen();
  setTimeout(laden.los, 30000);
  toonStand();
  start();
  volg(ik);
  bewaak(ik);
  if (v.error) stuk();                                 // mislukt voordat deze code er was
}
function toonLagen(aan) { for (const e of [lagen.jaar, lagen.foto, lagen.regel]) if (e.hidden === aan) e.hidden = !aan; }
function zetBron(v) { v.dataset.maat = maat; v.poster = bij(`begin_${maat}.webp`); v.src = bij(`../../proef/film/${maat}.mp4`); }
async function start() {
  const { video, doek } = lagen;
  try {
    await video.play();
    lagen.start?.remove(); lagen.start = null;
  } catch (e) {
    // een telefoon in de spaarstand speelt niets uit zichzelf af: dan een knop
    if (e.name !== 'NotAllowedError' || lagen?.start || fase !== 'film') return;
    laden.los();
    const k = lagen.start = maak('button', 'film-start', lagen.film);
    k.type = 'button';
    k.setAttribute('aria-label', 'Speel de film');
    k.innerHTML = '<svg viewBox="0 0 24 24"><path d="M6 3.5v17L20 12z"/></svg>';
    k.addEventListener('click', start);
  }
}
// de randen en de tekst bovenin lopen met elk beeld van de film mee
function volg(ik, beeld) {
  if (fase !== 'film' || ik !== beurt) return;
  const { video } = lagen, t = Math.max(vanaf, beeld ? beeld.mediaTime : video.currentTime);
  kleurOp(t + 1 / 120);                                // de ene browser tekent dit bij dit beeld van de film, de andere bij het volgende
  if (t > gegevens[maat].duur - 2.5) toonLagen(true);            // achter de video vast klaarzetten: de wissel mag geen beeld kosten
  if (video.requestVideoFrameCallback) video.requestVideoFrameCallback((_, b) => volg(ik, b)); else requestAnimationFrame(() => volg(ik));
}
// blijft de film steken terwijl het model er al staat, dan niet langer wachten
async function bewaak(ik) {
  let t = -1, stil = 0;
  while (fase === 'film' && ik === beurt) {
    await wacht(1000);
    const v = lagen?.video;
    if (!v || document.hidden || lagen.start) { stil = 0; continue; }
    stil = v.currentTime === t ? stil + 1 : 0;
    t = v.currentTime;
    if (stil > 5 && kijker && ik === beurt) naarSlot();
  }
}
document.addEventListener('visibilitychange', () => { if (!document.hidden && fase === 'film' && lagen.video?.paused && !lagen.start) start(); });

// ---------------------------------------------------------------- het laatste beeld
async function naarSlot() {
  if (fase !== 'film') return;
  fase = 'wacht';
  const { video } = lagen, ik = beurt, uit = video?.ended;
  lagen.start?.remove(); lagen.start = null;
  laden.los();                                         // wie overslaat, wacht nu op het model
  if (!uit) zeg(gegevens.wasregel);                    // overgeslagen: dan eerst wat je ziet
  toonLagen(true);
  toonStand();
  bewaar('station3-film', '3');                        // het nummer van de film, zie index.html
  const klaar = await opVoorraad();
  if (ik !== beurt || !lagen) return;
  kleur(gegevens[maat].grond.at(-1).slice(1, 3));
  if (video) {
    video.pause();
    // Met weinig geheugen kan het uitpakken van de foto blijven hangen. Het laatste beeld van de film is precies gelijk: dat blijft dan staan
    if (uit && !klaar && !video.hidden) lagen.rest = video;
    else {
      if (!video.error) await video.animate([{ opacity: 1 }, { opacity: 0 }], { duration: uit ? 200 : 450, easing: 'ease', fill: 'both' }).finished.catch(() => {});
      geefVrij(video);
    }
    if (lagen?.video === video) lagen.video = null;
  }
  if (ik !== beurt || fase !== 'wacht') return;
  slotTot = performance.now() + (uit ? 0 : 1200);                          // wie overslaat, moet het laatste beeld wel kunnen lezen
  probeerOver();
}
let slotTot = 0;
// staan de foto en de letters klaar? Na twee en een halve tel gaat het zonder verder
const opVoorraad = () => Promise.race([
  Promise.all([lagen.foto.decode().then(() => true, () => false), document.fonts?.load('800 40px "Lopend"', '1940'), document.fonts?.load('600 40px "Lopend"', 'Dit')]).then(([foto]) => foto, () => false),
  wacht(2500),
]);
// het geheugen van de video meteen vrijgeven: het model kan het gebruiken
function geefVrij(video) { video.removeAttribute('src'); video.load(); video.remove(); }
function zonderRest() { if (lagen.rest) geefVrij(lagen.rest); lagen.rest = null; }

function toonKort() {
  soort = 'kort';
  fase = 'wacht';
  bouw();
  bedien(false);
  toneel.append(lagen.film);
  pas();
  kleur(gegevens[maat].grond.at(-1).slice(1, 3));
  toonStand();
  laden.los();
  // eerst de letters en de foto, dan pas in beeld: zo verspringt er niets
  slotTot = performance.now() + 1800;
  const { doek } = lagen;
  doek.style.opacity = 0;
  opVoorraad().then(() => { doek.style.opacity = ''; doek.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 250, easing: 'ease' }); });
}

// ---------------------------------------------------------------- van de foto naar het model
// Alles loopt op één klok. De lagen vervagen buiten de hoofddraad om, dus ook als het model een beeld laat vallen blijft dat
// vloeiend. Tikt iemand onderweg, dan gaat de klok sneller lopen: niemand hoeft hierop te wachten.
let los = false;               // de camera is van de bezoeker
let klok = null, tempo = 1, lopend = [];
function laat(e, beelden, wachten, duur, ease = 'ease-in-out') {
  const a = e.animate(beelden, { delay: wachten, duration: duur, easing: ease, fill: 'both' });
  a.playbackRate = tempo;
  lopend.push(a);
  return a;
}
const weg = (e, wachten, duur) => laat(e, [{ opacity: 1 }, { opacity: 0 }], wachten, duur);
const tijd = () => Number(klok.currentTime) || 0;
async function tot(ms, ik) { while (ik === beurt && tijd() < ms) await beeld(); return ik === beurt; }
function haast() {
  if (fase !== 'over' || los) return;
  tempo = 5;
  for (const a of lopend) if (a.playState === 'running') a.updatePlaybackRate(tempo);
}

async function probeerOver() {
  if (!kijker || fase !== 'wacht' || lagen.video) return;
  fase = 'over';
  los = false;
  overgang = belofte();
  const ik = beurt;
  if (!lagen.rest) await opVoorraad();
  await wacht(slotTot - performance.now());
  if (ik !== beurt) return;
  const { film, grond, jaar, foto, regel, stand, lijn, rest } = lagen, { doek } = kijker, zon = kijker.weer();
  pas();
  kijker.weer(1);
  doek.style.filter = GRIJS;
  kijker.zet(fotocamera());
  for (let i = 0; i < 3; i++) await beeld();                               // het model staat klaar achter het papier
  if (ik !== beurt) return;
  lopend = [];
  tempo = soort === 'kort' ? 1.6 : 1;
  klok = laat(film, [], 0, 12000);
  weg(stand, 0, 250); weg(lijn.parentElement, 0, 250); weg(regel, 0, 300);
  if (rest) weg(grond, 2000, 2200); else weg(grond, 1100, 1300);
  weg(jaar, 1200, 800);
  weg(foto, 2000, 2200);
  if (rest) weg(rest, 2000, 2200);
  const kleurt = laat(doek, [{ filter: GRIJS }, { filter: KLEUR }], 3600, 2200);
  klaart(3200, 3400, zon, ik);
  if (!await tot(3300, ik)) return;
  // de foto gaat open: de camera loopt van de plek van de fotograaf naar het gewone begin van de kijker
  los = true;
  film.style.pointerEvents = 'none';
  if (!rustig.matches) kijker.naarBegin(5200 / tempo);
  if (!await tot(4000, ik)) return;
  // de bediening komt op, met één regel op de plek van de filmtekst, of daarboven als er knoppen staan
  zeg(soort === 'kort' ? gegevens.weerregel : gegevens.losregel);
  film.classList.add('film-los');
  toneel.classList.remove('film-aan');
  toneel.classList.add('film-na');
  zetRegel();
  regel.getAnimations().forEach((a) => a.cancel());
  laat(regel, [{ opacity: 0 }, { opacity: 1 }], 0, 600);
  // wie nu al rondkijkt, hoeft de zin niet uit te zitten
  const kijktRond = new Promise((ok) => doek.addEventListener('pointerdown', ok, { once: true }));
  bedien(true);
  if (balk) balk.content = balkEerst;
  html.style.background = '';
  if (!await tot(6700, ik)) return;
  kleurt.cancel(); doek.style.filter = '';
  zonderRest();
  overgang.los();
  await Promise.race([wacht(2600), kijktRond]);
  if (ik !== beurt) return;
  await weg(regel, 0, 500).finished.catch(() => {});
  if (ik !== beurt) return;
  toneel.classList.remove('film-na');
  film.remove(); lagen = null; maat = null; verfNu = '';
  fase = 'uit';
  voorbij.los();
}
// het klaart op: van bewolkt naar het weer dat de bezoeker had
async function klaart(wachten, duur, zon, ik) {
  for (let t = 0; t < 1;) {
    await beeld();
    if (ik !== beurt) return;
    t = Math.min(1, Math.max(0, (tijd() - wachten) / duur));
    if (t) kijker.weer(1 + (zon - 1) * zacht(t));
  }
}

function bedien(aan) {
  for (const e of toneel.querySelectorAll(':scope > .punten, :scope > .groot, :scope > .paneel')) e.inert = !aan;
}
function bewaar(k, v) { try { localStorage.setItem(k, v); } catch { /* geen opslag: de film speelt dan de volgende keer weer */ } }

// ---------------------------------------------------------------- het blad achter het knopje: nog eens kijken, en van wie de foto's zijn
function vulBlad() {
  const blad = document.getElementById('filmblad'), [sluit, nog] = blad.querySelectorAll('button'), lijst = blad.querySelector('ul');
  document.getElementById('filminfo').addEventListener('click', () => { blad.showModal(); blad.scrollTop = 0; });
  sluit.addEventListener('click', () => blad.close());
  blad.addEventListener('click', (e) => { if (e.target !== blad) return; const r = blad.getBoundingClientRect(); if (e.clientX < r.left || e.clientY < r.top) blad.close(); });      // ernaast getikt
  nog.addEventListener('click', () => { blad.close(); if (fase === 'uit') speel(); });
  const bomen = document.getElementById('bron-bomen');                                            // die tekst staat op de pagina, en die is nu uit
  if (bomen) blad.append(bomen);
  for (const f of gegevens.fotos) {
    const li = maak('li', '', lijst);
    maak('b', '', li, f.jaar);
    const p = maak('span', '', li);
    const koppel = (tekst, url) => { const a = maak('a', '', p, tekst); a.href = url; };
    p.append(`${f.maker}, `); koppel(f.bron, f.link); p.append(', '); koppel(f.licentie, f.licentielink);
    if (f.noot) p.append(`. ${f.noot}`);
  }
}

// ---------------------------------------------------------------- wat de kijkers gebruiken: kijker.js en volledig/pagina.js
export const film = {
  magLaden: laden.p,                                  // het zware laden mag beginnen
  voorbij: voorbij.p,                                 // de bezoeker heeft het model in handen
  get bedekt() { return fase === 'film' || fase === 'wacht'; },
  get wacht() { return fase === 'wacht'; },           // de film is voorbij of overgeslagen: de bezoeker wacht op het model
  /** Zoveel seconden film liggen er nog klaar. Oneindig als er niets speelt, of als de rest helemaal binnen is. Wie er veel bij ophaalt, let hierop. */
  get voorraad() {
    const v = lagen?.video;
    if (fase !== 'film' || !v || v.paused || v.ended || v.error) return Infinity;
    const t = Math.max(vanaf, v.currentTime), b = v.buffered;
    for (let i = 0; i < b.length; i++) if (b.start(i) <= t + .2 && b.end(i) > t) return b.end(i) > v.duration - .5 ? Infinity : b.end(i) - t;
    return 0;
  },
  camera: () => (fase !== 'uit' && vak ? fotocamera() : null),          // de plek van de fotograaf, zoals klaar() hem straks vraagt
  rust: () => (fase === 'over' ? overgang.p : Promise.resolve()),        // tijdens de overgang even niets uitpakken
  voortgang(d) { vooruit(soort === 'heel' ? VAST + (1 - VAST) * d : d); },
  klaar(k) {
    kijker = k;
    if (fase === 'uit') return;
    if (vak) k.zet(fotocamera());
    toonStand();
    probeerOver();
  },
  verbinding(er) { zonder = !er; toonStand(); },          // even geen internet: het laden gaat vanzelf verder
  mislukt(reden) { fout = reden || 'onbekend'; toonStand(); },
};

if (gegevens && toneel && (html.dataset.film === 'heel' || html.dataset.film === 'kort')) {
  if (html.dataset.film === 'heel') speel(); else toonKort();
  new ResizeObserver(pas).observe(toneel);
  toneel.addEventListener('pointerdown', haast, true);
  addEventListener('keydown', (e) => { if (e.key !== 'Escape' || (fase !== 'film' && (fase !== 'over' || los))) return; e.stopImmediatePropagation(); if (fase === 'film') naarSlot(); else haast(); }, true);
  // komt de kijker zelf niet op gang (geen WebGL, een bestand dat ontbreekt), dan niet eeuwig blijven wachten
  addEventListener('error', (e) => { if (!kijker && !deel && /kijker|three|pagina/.test(e.filename || e.target?.src || '')) film.mislukt(e.message); }, true);
} else {
  laden.los();
  voorbij.los();
}
if (gegevens && toneel) vulBlad();
