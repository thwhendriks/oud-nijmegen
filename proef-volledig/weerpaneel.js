// Het weerpaneel (#264): een soort weer kiezen, de dag langs schuiven, of het weer van nu in Nijmegen. Dit bestand tekent en bedient alleen het
// paneel; het weer zelf zit in weerlaag.js. Wordt pas opgehaald voor wie het weer mag zien (weerProef in pagina.js).
import { PLEK, SOORTEN, hemellichamen, plaatselijk } from './weer.js?v=my72vms1';

const klem = (x, a, b) => Math.min(b, Math.max(a, x)), MINUUT = 60000, DAG = 1440, STAP = 5;
/** Op en onder: de bovenrand van de zon op de horizon. De breking van de lucht zit al in de hoogte van suncalc. */
const RAND = -0.27;
/** De zon van het gebakken model (zie tempo in weerlaag.js): hier begint de schuif. */
export const BEGIN = new Date('1937-02-06T10:15Z');

/** [soort, naam onder het plaatje, naam in de kop, tekening] */
const WOLK = 'M7.2 17.5h9.4a3.6 3.6 0 0 0 .5-7.2 5.2 5.2 0 0 0-10-1.1 4.2 4.2 0 0 0 .1 8.3Z', HOOG = 'M7.2 13.8h9.4a3.6 3.6 0 0 0 .5-7.2 5.2 5.2 0 0 0-10-1.1 4.2 4.2 0 0 0 .1 8.3Z';
export const KEUS = [
  ['helder', 'Helder', 'Helder', '<circle cx="12" cy="12" r="3.9"/><path d="M12 3.2v1.9M12 18.9v1.9M3.2 12h1.9M18.9 12h1.9M5.8 5.8l1.3 1.3M16.9 16.9l1.3 1.3M18.2 5.8l-1.3 1.3M7.1 16.9l-1.3 1.3"/>'],
  ['licht', 'Wolken', 'Halfbewolkt', '<path d="M9 19.2h7.6a3 3 0 0 0 .4-6 4.4 4.4 0 0 0-8.4-.9A3.5 3.5 0 0 0 9 19.2Z"/><path d="M5.7 12.1A4 4 0 1 1 12.4 8M8.9 2.6v1.3M3.4 4.6l1 .9M2 9.8h1.3M14.4 4.6l-1 .9"/>'],
  ['zwaar', 'Grijs', 'Zwaar bewolkt', `<path d="${WOLK}"/>`],
  ['mist', 'Mist', 'Mist', '<path d="M4.5 7.5h11M8 11.2h11.5M4.5 14.9h13M9 18.6h8"/>'],
  ['regen', 'Regen', 'Regen', `<path d="${HOOG}M8.4 16.8l-1 3M12.4 16.8l-1 3M16.4 16.8l-1 3"/>`],
  ['opklaring', 'Opklaring', 'Opklaring na regen', '<path d="M9 16.2h7.6a3 3 0 0 0 .4-6 4.4 4.4 0 0 0-8.4-.9A3.5 3.5 0 0 0 9 16.2ZM5.7 9.1A4 4 0 1 1 12.4 5M2 6.8h1.3M3.4 1.9l1 .9M14.4 1.9l-1 .9M10 19l-.7 2.1M14.6 19l-.7 2.1"/>'],
];
const plaatje = (k) => `<svg viewBox="0 0 24 24" aria-hidden="true">${k[3]}</svg>`;

export const klok = (m) => `${Math.floor(m / 60)}.${String(Math.round(m) % 60).padStart(2, '0')}`;
/** Dezelfde dag, op een andere minuut. */
export const opMinuut = (tijd, m) => new Date(+tijd + (m - plaatselijk(tijd)) * MINUUT);

/** Kleuren van de lucht bij een zonshoogte in graden, voor de balk achter de schuif. */
const LUCHT = [[-14, [31, 38, 52]], [-6, [58, 70, 96]], [-1, [164, 113, 96]], [4, [214, 171, 122]], [12, [190, 198, 198]], [35, [164, 187, 201]]];
function luchtKleur(h) {
  const i = LUCHT.findIndex(([g]) => h < g);
  if (i === 0) return LUCHT[0][1];
  if (i < 0) return LUCHT.at(-1)[1];
  const [a, ka] = LUCHT[i - 1], [b, kb] = LUCHT[i], t = (h - a) / (b - a);
  return ka.map((v, k) => Math.round(v + (kb[k] - v) * t));
}
/** De dag van `tijd`: wanneer de zon op- en ondergaat (minuten), en de balk als CSS-verloop. */
export function dagloop(tijd) {
  const hoog = Array.from({ length: DAG / 10 + 1 }, (_, i) => hemellichamen(opMinuut(tijd, i * 10)).zon.hoogte), stops = hoog.map((h, i) => (i % 3 ? '' : `rgb(${luchtKleur(h)}) ${((i / (hoog.length - 1)) * 100).toFixed(1)}%`)).filter(Boolean);
  const over = (op) => { const i = hoog.findIndex((h, k) => k && (op ? hoog[k - 1] < RAND && h >= RAND : hoog[k - 1] >= RAND && h < RAND)); return i < 0 ? null : Math.round((i - 1 + (RAND - hoog[i - 1]) / (hoog[i] - hoog[i - 1])) * 10); };
  return { op: over(true), onder: over(false), balk: `linear-gradient(90deg, ${stops.join(', ')})` };
}
/** Welke soort het meest op dit weer lijkt. */
export function lijktOp(w) {
  const ver = (s) => 2 * Math.abs(s.dek - w.dek) + Math.abs(s.dikte - w.dikte) + Math.abs(Math.log10(s.mist / w.mist)) + 2 * Math.abs(Math.min(s.regen, 1) - Math.min(w.regen, 1));
  return Object.entries(SOORTEN).sort((a, b) => ver(a[1]) - ver(b[1]))[0][0];
}

/** Het weer van dit moment bij het station. Er gaat niets over de bezoeker mee, alleen de plek van het station. */
export const BRON = `https://api.open-meteo.com/v1/forecast?latitude=${PLEK.breedte.toFixed(2)}&longitude=${PLEK.lengte.toFixed(2)}&current=cloud_cover,precipitation,visibility,wind_speed_10m,weather_code&wind_speed_unit=ms`;
/** Van een waarneming naar de getallen van weer.js. Sneeuw kan de kijker niet laten zien: dan blijft het droog en grijs. */
export function weerVan(c) {
  const getal = (x, anders) => (Number.isFinite(x) ? x : anders), dek = klem(getal(c.cloud_cover, 50) / 100, 0, 1), code = getal(c.weather_code, 0), sneeuw = (code >= 71 && code <= 77) || code === 85 || code === 86;
  const regen = sneeuw ? 0 : klem((getal(c.precipitation, 0) * 3600) / getal(c.interval, 3600), 0, 20), km = getal(c.visibility, 24000) / 1000;
  // zicht en mist: op die afstand is nog 2% van het contrast over (Koschmieder, 3,9 gedeeld door het zicht)
  return { dek, dikte: regen > 0.05 ? 1 : 0.3 + 0.45 * dek, sluier: dek < 0.7 ? 0.3 : 0, stof: 1 + 0.4 * dek, mist: km < 10 ? klem(3.9 / Math.max(km, 0.1), 0.05, 8) : 0.04, regen, wind: klem(getal(c.wind_speed_10m, 4), 0, 25), voet: SOORTEN.licht.voet };
}
async function haalNu() {
  const r = await fetch(BRON, { signal: AbortSignal.timeout(8000), credentials: 'omit', referrerPolicy: 'no-referrer' });
  if (!r.ok) throw new Error(`weer van nu: ${r.status}`);
  const { current } = await r.json();
  if (!current) throw new Error('weer van nu: leeg antwoord');
  return weerVan(current);
}

/** knop en paneel: uit index.html. weer(): de weerlaag, of null als het weer uitstaat. zetAan(): zet het weer aan. onder: wat het paneel afdekt. */
export function maakPaneel({ knop, paneel, onder, weer, zetAan }) {
  const $ = (n) => paneel.querySelector(`[data-deel="${n}"]`), [soorten, licht, schuif, invoer, uur, regel, zonOp, zonOnder, nuKnop, dicht, bron] = ['soorten', 'licht', 'schuif', 'invoer', 'uur', 'regel', 'op', 'onder', 'nu', 'dicht', 'bron'].map($);
  const vorm = (zone) => new Intl.DateTimeFormat('nl-NL', { day: 'numeric', month: 'long', year: 'numeric', timeZone: zone }), oud = vorm('UTC'), nieuw = vorm('Europe/Amsterdam');
  const datum = (t) => (t.getUTCFullYear() < 1940 ? oud.format(+t + 20 * MINUUT) : nieuw.format(t));          // zie plaatselijk in weer.js
  let tijd = BEGIN, soort = null, nu = null, dagKlaar = '', wens = null, beurt = 0, bezig = 0, bericht = '', uitleg = false;      // nu: de wekker die het weer van nu bijhoudt

  soorten.innerHTML = KEUS.map((k) => `<button type="button" data-soort="${k[0]}" aria-pressed="false" aria-label="${k[2]}">${plaatje(k)}<span>${k[1]}</span></button>`).join('');
  // Dezelfde rij nog eens, donker. Alleen het gekozen vak is uitgeknipt: schuift dat, dan kleuren plaatje en letters precies op de rand mee.
  licht.innerHTML = KEUS.map((k) => `<span>${plaatje(k)}<span>${k[1]}</span></span>`).join('');
  knop.querySelector('.plaatjes').innerHTML = KEUS.map((k) => plaatje(k).replace('<svg ', `<svg data-soort="${k[0]}" `)).join('');

  function toon() {
    const m = plaatselijk(tijd), i = KEUS.findIndex((k) => k[0] === soort), dag = datum(tijd), wat = i < 0 ? 'Het licht van het model' : KEUS[i][2];
    if (dag !== dagKlaar) {
      const d = dagloop(tijd);
      dagKlaar = dag; schuif.style.setProperty('--balk', d.balk);
      zonOp.textContent = d.op === null ? '' : `Zon op ${klok(d.op)}`; zonOnder.textContent = d.onder === null ? '' : `Zon onder ${klok(d.onder)}`;
    }
    // vraagt het toestel om minder beweging, dan vallen er geen druppels: zeg dat bij het kiezen van regen, en daarna staat de datum er weer
    uur.textContent = klok(m); regel.textContent = bericht || `${wat} · ${uitleg && soort === 'regen' && weer()?.leeft === false ? 'beweging staat uit op je toestel' : dag}`;
    schuif.firstElementChild.style.transform = `translateX(${(m / (DAG - 1)) * 100}%)`;
    schuif.toggleAttribute('data-nacht', hemellichamen(tijd).zon.hoogte < RAND);
    invoer.value = Math.round(m); invoer.setAttribute('aria-valuetext', `${klok(m)} uur`);
    for (const b of soorten.children) b.setAttribute('aria-pressed', String(b.dataset.soort === soort));
    licht.toggleAttribute('data-geen', i < 0);
    if (i >= 0) for (const [n, v] of [['--i', i], ['--kol', i % 3], ['--rij', Math.floor(i / 3)]]) licht.style.setProperty(n, v);        // zie .soortlicht: drie naast elkaar, op een liggende telefoon zes
    for (const s of knop.querySelectorAll('svg')) s.toggleAttribute('data-aan', s.dataset.soort === (soort || 'helder'));
    nuKnop.setAttribute('aria-pressed', String(nu !== null));
  }
  /** Een bericht staat op de plek van de datum, zodat het paneel nooit van hoogte verandert. echt: het weer komt van Open-Meteo. */
  const zeg = (t = '', echt = false) => { bericht = t; bron.toggleAttribute('data-aan', echt); bron.inert = !echt; toon(); };
  /** Hoe het weer nu staat: ook een link of de meting kan het veranderd hebben. */
  function lees() {
    const w = weer();
    if (wens || bezig) return;
    if (!w) { stopNu(); zeg(); tijd = BEGIN; soort = null; } else { if (nu === null) zeg(); tijd = w.tijd || BEGIN; soort = lijktOp(w.doel); }        // het weer is er: een oude foutmelding gaat weg
  }
  /** Naar het weer toe. Staat het nog uit, dan gaat het eerst aan; wat je intussen nog kiest telt mee. */
  async function pas(v) {
    wens = { ...wens, ...v };
    if (!weer()) {
      if (bezig) return;
      bezig = 1; paneel.toggleAttribute('data-bezig', true); zeg('Het weer laden');
      try { await zetAan(); } finally { bezig = 0; paneel.toggleAttribute('data-bezig', false); }
      if (!weer()) { wens = null; lees(); toon(); zeg('Het weer laden lukte niet. Probeer het nog eens'); return; }
      if (nu === null) zeg();
    }
    const w = wens; wens = null;
    if (w) weer().zet({ ...w, meteen: false, duur: 2.5 });
  }

  function stopNu() { beurt++; clearInterval(nu); nu = null; }
  async function volgNu(vers) {
    const b = beurt;
    tijd = new Date(); pas({ tijd }); toon();
    if (!vers) return;
    try {
      const w = await haalNu();
      if (b !== beurt) return;
      soort = lijktOp(w); pas({ ruw: w }); toon(); zeg(`Nu ${Math.round(w.dek * 100)}% bewolkt, wind ${Math.round(w.wind)} m/s`, true);
    } catch (e) { console.warn(e.message); if (b === beurt) zeg('Het weer van nu ophalen lukte niet, de tijd klopt wel'); }
  }

  soorten.addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    if (nu !== null) stopNu();
    if (!bezig) zeg();
    soort = b.dataset.soort; uitleg = true; toon(); pas({ soort, ruw: undefined });        // ruw gaat voor soort: wat nog klaarstond van het weer van nu vervalt
  });
  nuKnop.addEventListener('click', () => {
    if (nu !== null) { stopNu(); zeg(); toon(); return; }
    stopNu();
    let n = 0;
    nu = setInterval(() => { if (!weer()) { stopNu(); zeg(); toon(); } else if (!document.hidden) volgNu(++n % 15 === 0); }, MINUUT);
    zeg('Het weer van nu ophalen'); volgNu(true);
  });

  // de schuif: waar je ook drukt, de tijd komt onder je vinger. Hoogstens een keer per beeld naar het weer.
  let vinger = null, straks = 0;
  const zetMinuut = (m) => {
    if (nu !== null) { stopNu(); zeg(); }
    uitleg = false; tijd = opMinuut(tijd, klem(Math.round(m / STAP) * STAP, 0, DAG - 1)); toon();
    straks ||= requestAnimationFrame(() => { straks = 0; pas({ tijd }); });
  };
  const volg = (e) => { const r = schuif.getBoundingClientRect(), k = schuif.lastElementChild.offsetWidth; zetMinuut(((e.clientX - r.left - k / 2) / (r.width - k)) * DAG); };
  schuif.addEventListener('pointerdown', (e) => { if (vinger !== null || e.button) return; e.preventDefault(); vinger = e.pointerId; schuif.setPointerCapture(vinger); volg(e); requestAnimationFrame(() => schuif.toggleAttribute('data-sleept', vinger !== null)); });
  schuif.addEventListener('pointermove', (e) => { if (e.pointerId === vinger) volg(e); });
  for (const s of ['pointerup', 'pointercancel', 'lostpointercapture']) schuif.addEventListener(s, (e) => { if (e.pointerId === vinger) { vinger = null; schuif.removeAttribute('data-sleept'); } });
  invoer.addEventListener('input', () => zetMinuut(+invoer.value));

  /** Met het toetsenbord gaat het zonder beweging, en dan gaat de focus mee. */
  function open(aan, toets = false) {
    if (aan === !paneel.inert) return;
    if (aan) { uitleg = false; lees(); toon(); }
    paneel.toggleAttribute('data-direct', toets); paneel.toggleAttribute('data-open', aan); paneel.inert = !aan;
    onder.inert = aan; onder.toggleAttribute('data-weg', aan); knop.setAttribute('aria-expanded', String(aan));
    if (toets) (aan ? soorten.querySelector('[aria-pressed="true"]') || soorten.firstElementChild : knop).focus({ preventScroll: true });
  }
  knop.addEventListener('click', (e) => open(true, !e.detail));
  dicht.addEventListener('click', (e) => open(false, !e.detail));
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && !paneel.inert && !document.querySelector('dialog[open]')) { open(false, true); e.preventDefault(); } });
  lees(); toon();
  return { open, lees() { lees(); toon(); } };
}
