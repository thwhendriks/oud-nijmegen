// Een optionele camera voor de volledige WebGPU-kijker. De motor en de loper blijven
// van de wandeling. Alleen tijdens het fotograferen is er een tweede uitvoerdoek.
import { klem, glad, rad, keerPunt } from './wiskunde.js?v=mybj6n21';

const stops = [1.2, 1.4, 1.8, 2, 2.8, 4, 5.6, 8, 11, 13, 16, 19, 22];
const oneindig = 100000;
const camera = '<svg aria-hidden="true" viewBox="0 0 24 24"><path d="M3 6.5h4L9 4h6l2 2.5h4a1.5 1.5 0 0 1 1.5 1.5v10a1.5 1.5 0 0 1-1.5 1.5H3A1.5 1.5 0 0 1 1.5 18V8A1.5 1.5 0 0 1 3 6.5Z"/><circle cx="12" cy="13" r="4.25"/></svg>';
const bediening = `
  <canvas id="livebeeld" width="1" height="1" aria-hidden="true" hidden></canvas>
  <div id="scherpstelpunt" aria-hidden="true" hidden>
    <svg viewBox="0 0 50 50"><path d="M2 14V2h12m22 0h12v12m0 22v12H36m-22 0H2V36"/><circle cx="25" cy="25" r="1"/></svg>
  </div>
  <div id="fotobediening">
    <div id="lensinfo">
      ${camera}<span id="brandpunt" title="Brandpuntsafstand"></span>
      <svg aria-hidden="true" viewBox="0 0 24 24"><path d="M3 9V3h6m6 0h6v6m0 6v6h-6m-6 0H3v-6"/><circle cx="12" cy="12" r="2.5"/></svg>
      <span id="afstand" title="Scherpstelafstand"></span>
    </div>
    <button class="rond" id="sluitFoto" type="button" title="Verder lopen (Esc)" aria-label="Fotomodus sluiten">
      <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 5l14 14M19 5 5 19"/></svg>
    </button>
    <div id="fotobalk">
      <label id="lensring" for="opening">
        <span>Diafragma<output id="fstop" for="opening"></output></span>
        <input type="range" min="0" max="${stops.length-1}" step="1" value="1" id="opening" aria-label="Diafragma">
      </label>
      <button id="ontspan" type="button" title="Foto downloaden (Enter)" aria-label="Foto downloaden als PNG" disabled></button>
    </div>
    <p id="fototip"></p>
  </div>
  <p id="fotostatus" role="status"></p>`;

const stijl = `
  /* De ronde knoppen rechts wisselen met de beschikbaarheid van film en geluid. */
  #fotoknop {top:calc(var(--t) - 3px + var(--filmplek,0px) + var(--geluidplek,0px))}
  html[data-film] #fotoknop {--filmplek:52px}
  #geluid:not([hidden]) ~ #fotoknop {--geluidplek:52px}
  .toneel[data-foto] > :is(.onder,.weerpaneel,.punten,.wenk,.groot,.doel) {visibility:hidden;pointer-events:none}
  #fotomodus {
    --inkt:#fff7e6; --glas:rgba(22,18,14,.68); --goud:#ffda8b;
    --letters:"Avenir Next Condensed","Gill Sans","Arial Narrow",sans-serif;
    --schaduw:0 1px 2px #170e08,0 1px 9px #110c07de;
    --boven:max(16px,env(safe-area-inset-top)); --onder:max(20px,env(safe-area-inset-bottom));
    position:absolute;inset:0;z-index:5;pointer-events:none;user-select:none;-webkit-user-select:none;
    color:var(--inkt);font:400 17px/1.35 var(--letters);font-variant-numeric:tabular-nums;-webkit-font-smoothing:antialiased
  }
  #fotomodus [hidden] {display:none!important}
  #fotomodus button {pointer-events:auto;color:inherit}
  #fotomodus p {margin:0}
  #fotomodus svg {width:20px;height:20px;fill:none;stroke:currentColor;stroke-width:1.55;stroke-linecap:round;stroke-linejoin:round}
  #fotomodus :focus-visible {outline:2px solid currentColor;outline-offset:3px}
  #fotomodus #livebeeld {position:absolute;inset:0;width:100%;height:100%;opacity:1;pointer-events:none;transition:none}
  #lensinfo,#fotomodus #sluitFoto,#fotobalk {
    position:absolute;display:flex;align-items:center;background:var(--glas);border-radius:48px;
    box-shadow:inset 0 0 0 1px #fff2d526,0 3px 14px #150e071b;backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px)
  }
  #lensinfo {top:var(--boven);left:var(--rand);gap:8px;padding:0 12px 0 16px;height:44px;font-size:16px}
  #lensinfo span {min-width:46px}
  #fotomodus #lensinfo svg+span+svg {width:17px;margin-left:4px;color:var(--goud)}
  #fotomodus #sluitFoto {justify-content:center;top:var(--boven);right:var(--rand-r)}
  #fotomodus #sluitFoto:hover {background:#100c09e0}
  #fotobalk {pointer-events:auto;gap:18px;left:50%;bottom:var(--onder);transform:translateX(-50%);padding:9px 10px 9px 25px;max-width:calc(100vw - 24px)}
  #lensring {display:flex;align-items:center;gap:16px;font-size:13px;letter-spacing:.025em;line-height:1.15;cursor:pointer}
  #lensring span {display:block;min-width:58px;color:#fff4dccc}
  #fstop {display:block;font:500 24px/1.1 var(--letters);color:var(--inkt);letter-spacing:0}
  #fotomodus #opening {
    width:clamp(88px,calc(100vw - 220px),212px);height:44px;cursor:ew-resize;touch-action:none;padding:0;border:none;
    background:linear-gradient(to right,var(--goud) var(--open),#fff6db88 var(--open)) center / calc(100% - 16px) 2px no-repeat,
               repeating-linear-gradient(to right,#fff7de9c 0 1px,transparent 1px calc((100% - 1px)/12)) center bottom 7px / calc(100% - 15px) 5px no-repeat
  }
  #opening::-webkit-slider-thumb {width:16px;height:16px;box-shadow:0 1px 5px #1e150b4f;background:var(--goud);border:1px solid #fff3da}
  #opening::-moz-range-thumb {width:14px;height:14px;background:var(--goud);border:1px solid #fff3da}
  #fotomodus #ontspan {width:54px;height:54px;background:none;padding:0;flex-shrink:0;border-radius:50%;border:2px solid currentColor;display:grid;place-items:center}
  #ontspan::before {content:"";height:42px;width:42px;border-radius:50%;background:currentColor;transition:transform 150ms var(--ease-out)}
  #ontspan:hover::before {transform:scale(1.06)}
  #ontspan:active::before {transform:scale(.88)}
  #ontspan:disabled {opacity:.55}
  #fotomodus :is(#fototip,#fotostatus) {position:absolute;left:50%;bottom:calc(var(--onder) + 86px);transform:translateX(-50%);max-width:92vw;width:max-content;text-align:center;padding:8px 17px;font-size:16px;background:#1a110b94;text-shadow:var(--schaduw);border-radius:23px;transition:opacity 360ms ease}
  #fotomodus #fotostatus {bottom:auto;top:calc(var(--boven) + 54px);background:#20170dd9}
  #fotostatus:empty {display:none}
  #fototip {text-wrap:balance}
  #fototip.weg {opacity:0}
  #scherpstelpunt {position:absolute;width:48px;height:48px;transform:translate(-50%,-50%);color:var(--goud);filter:drop-shadow(0 1px 2px #100a04b0);transition:opacity 290ms ease}
  #fotomodus #scherpstelpunt svg {width:100%;height:100%;stroke-width:1.7}
  #scherpstelpunt.weg {opacity:0}
  @media (max-width:560px),(max-height:460px){
    #fotomodus :is(#fototip,#fotostatus) {font-size:14px;padding:7px 14px}
    #fotobalk {padding:6px 6px 6px 19px;gap:12px}
    #lensring {gap:8px}
    #fotomodus #fototip {bottom:calc(var(--onder) + 74px)}
  }
  @media (prefers-reduced-motion:reduce) {
    #fotomodus *, #fotomodus *::before {transition:none!important}
  }
`;

// De knop hoort bij het station. De zoeker ontvangt alleen interacties op de
// bediening zelf, zodat slepen, knijpen, het wiel en de looptoetsen blijven werken.
export function fotomodus({ toneel, motor, loper, geluid, onrustig, meteen }) {
  const beeld = loper.el, minder = matchMedia('(prefers-reduced-motion: reduce)');
  const knop = Object.assign(document.createElement('button'), {
    type: 'button', id: 'fotoknop', className: 'rond groot', title: 'Fotomodus (K)', innerHTML: camera,
  });
  knop.setAttribute('aria-label', 'Fotomodus');
  knop.setAttribute('aria-keyshortcuts', 'K');
  knop.setAttribute('aria-controls', 'fotomodus');
  knop.setAttribute('aria-expanded', 'false');
  const zoeker = Object.assign(document.createElement('section'), { id: 'fotomodus', hidden: true, innerHTML: bediening });
  zoeker.setAttribute('aria-label', 'Fotomodus');
  document.head.append(Object.assign(document.createElement('style'), { textContent: stijl }));
  toneel.append(knop, zoeker);
  toneel.querySelector('#toetsen').insertAdjacentHTML('beforeend', '<dt><kbd>K</kbd></dt><dd>fotomodus openen of sluiten</dd>');
  const deel = id => zoeker.querySelector('#' + id);
  const live = deel('livebeeld'), punt = deel('scherpstelpunt'), schuif = deel('opening'), sluiter = deel('ontspan');
  const tip = deel('fototip'), bericht = deel('fotostatus'), ui = deel('fotobediening');
  const mm = deel('brandpunt'), afstand = deel('afstand');
  const focus = () => beeld.focus({ preventScroll: true });
  let sessie = null, lens, tipTimer, statusTimer, frame;

  // Alleen de uitgave met archiefbeelden heeft een album. Bij een fout blijft
  // de gewone camera werken. Ook de eerste snelle opname kan op de import wachten.
  let boek;
  const album = document.documentElement.hasAttribute('data-album')
    ? import('./verkennen.js?v=mybj6n21').then(({ verkennen }) => {
        boek = verkennen({ open, sluit, status, sessie: () => sessie });
        return boek;
      }).catch(e => console.warn('Album niet beschikbaar', e))
    : null;

  function beweeg(el, stappen, duur) {
    if (!minder.matches) el.animate(stappen, { duration: duur, easing: 'cubic-bezier(.23,1,.32,1)' });
  }
  function status(tekst) {
    clearTimeout(statusTimer);
    bericht.textContent = tekst;
    statusTimer = setTimeout(() => bericht.textContent = '', 2400);
  }
  function diafragma() {
    const tekst = 'ƒ/' + stops[schuif.valueAsNumber];
    deel('fstop').textContent = tekst;
    schuif.setAttribute('aria-valuetext', tekst);
    schuif.style.setProperty('--open', 100 * schuif.valueAsNumber / schuif.max + '%');
    if (sessie) sessie.wijzig = true;
  }
  function beschikbaar() {
    return toneel.matches('.klaar:not(.meet,.kaal,.film-aan,.film-na,.mis)') && !document.querySelector('dialog[open]');
  }
  function stil() {
    loper.laatLos();
    loper.sta();
    loper.bijTik(null);
    loper.buk = loper.ren = 0;
    loper.wakker = true;
    onrustig(6);
  }
  async function open() {
    if (sessie || !beschikbaar()) return;
    const s = sessie = { hoek: loper.fov, focus: 5, naar: 5, meting: 0, stap: 0, laatst: 0, nr: -1 };
    stil();
    loper.vangTik = tik;
    toneel.toggleAttribute('data-foto', true);
    knop.setAttribute('aria-expanded', 'true');
    zoeker.hidden = ui.hidden = false;
    boek?.camera(s);
    sluiter.disabled = true;
    bericht.textContent = '';
    tip.textContent = matchMedia('(pointer: fine)').matches
      ? 'Klik om scherp te stellen  ·  Sleep om te kijken  ·  WASD om te lopen  ·  Scroll om te zoomen'
      : 'Tik om scherp te stellen  ·  Tik dubbel om te lopen  ·  Knijp om te zoomen';
    tip.classList.remove('weg');
    tipTimer = setTimeout(() => tip.classList.add('weg'), 7500);
    focus();
    diafragma();
    try {
      if (!lens) {
        const { Fotolens } = await import('./fotolens.js?v=mybj6n21');
        if (sessie !== s) return;
        const gemaakt = await Fotolens.maak(motor, live);
        if (sessie !== s) return;
        lens = gemaakt;
      }
      frame = requestAnimationFrame(volg);
    } catch (e) { if (sessie === s) fout(e); }
  }
  function sluit() {
    if (!sessie) return;
    cancelAnimationFrame(frame);
    clearTimeout(tipTimer);
    clearTimeout(statusTimer);
    loper.vangTik = null;
    loper.fov = sessie.hoek;
    stil();
    sessie = null;
    boek?.camera(null);
    lens?.los();
    zoeker.hidden = live.hidden = punt.hidden = true;
    toneel.removeAttribute('data-foto');
    knop.setAttribute('aria-expanded', 'false');
    focus();
  }
  function fout(e) {
    sluit();
    console.warn('Fotomodus niet beschikbaar', e);
    const wenk = toneel.querySelector('#wenk'), oud = wenk.textContent;
    wenk.textContent = 'De fotolens kon niet starten. Probeer het opnieuw.';
    wenk.hidden = false;
    setTimeout(() => { wenk.hidden = true; wenk.textContent = oud; }, 4200);
  }

  // De loper herkent korte tikken en filtert sleep- en knijpgebaren. Geef
  // Shift + klik of een dubbele schermtik terug aan het gewone lopen.
  function tik(e) {
    if (e.button !== 0) return true;
    const { clientX: x, clientY: y, timeStamp: t } = e, vorig = sessie.tik;
    const dubbel = e.pointerType === 'touch' && vorig && t - vorig.t < 320 && Math.hypot(x - vorig.x, y - vorig.y) < 24;
    if (dubbel || e.shiftKey) { sessie.tik = null; return false; }
    sessie.tik = { x, y, t };
    const r = beeld.getBoundingClientRect();
    stelScherp((x - r.left) / r.width, (y - r.top) / r.height);
    return true;
  }
  function zetPunt(x, y) {
    punt.style.left = x * 100 + '%';
    punt.style.top = y * 100 + '%';
  }
  async function stelScherp(x, y, markeer = true) {
    if (!motor.vp || x < 0 || y < 0 || x >= 1 || y >= 1) return;
    const s = sessie, nr = ++s.meting;
    try {
      const p = await motor.plekOp(x, y);
      if (s !== sessie || nr !== s.meting) return;
      s.doel = p;
      s.van = s.focus;
      s.naar = p ? s.focus : oneindig;
      s.vanaf = performance.now();
      s.stap = minder.matches ? 0 : 245;
      s.wijzig = true;
      if (!markeer) return;
      s.markering = s.vanaf;
      punt.classList.remove('weg');
      punt.hidden = false;
      zetPunt(x, y);
      beweeg(punt.firstElementChild, [{ scale: 1.55, opacity: .35 }, { scale: 1, opacity: 1 }], 235);
    } catch {
      if (s === sessie && nr === s.meting) status('Scherpstellen lukte niet. Klik opnieuw.');
    }
  }
  function scherpte(s, nu) {
    if (s.doel) {
      // De lens stelt scherp op een vlak loodrecht op de kijkas. De vierde
      // coördinaat is die diepte in meters, ook bij een tik aan de beeldrand.
      const [x, y, , d] = keerPunt(motor.vp, s.doel);
      if (d > .1 && Math.abs(x) <= d && Math.abs(y) <= d) {
        s.naar = klem(d, .15, oneindig);
        if (!punt.hidden) zetPunt(.5 + .5 * x / d, .5 - .5 * y / d);
      } else {
        s.doel = null;
        punt.hidden = true;
      }
    }
    if (!s.stap) return s.naar;
    const t = glad(nu - s.vanaf, 0, s.stap);
    if (t === 1) s.stap = 0;
    return 1 / ((1 - t) / s.van + t / s.naar);
  }
  function volg(nu) {
    if (document.getElementById('routeboek')?.open) {
      frame = requestAnimationFrame(volg);
      return;
    }
    if (!beschikbaar()) { sluit(); return; }
    frame = requestAnimationFrame(volg);
    if (document.hidden || !motor.vp || !motor.diepte) return;
    const s = sessie;
    if (!s.meting) stelScherp(.5, .5, false);
    if (!punt.hidden && nu - s.markering > 1250) punt.classList.add('weg');
    if (!punt.hidden && nu - s.markering > 1600) punt.hidden = true;
    teken(nu);
  }
  function teken(nu, opname = false) {
    const s = sessie, m = motor.vp;
    const nieuw = !s.matrix || (m !== s.matrix && m.some((x, i) => x !== s.matrix[i]));
    if (nieuw || s.wijzig || s.stap) s.gewijzigd = nu;
    const snel = !opname && nu - s.gewijzigd < 150;
    // Geen extra GPU-werk bij stilstand. Als alleen de belichting of de
    // binnenkomende details veranderen, volstaan minder updates.
    if (!opname && !nieuw && !s.wijzig && !s.stap && snel === s.snel && (s.nr === motor.nr || nu - s.laatst < 130)) return;
    s.wijzig = false;
    s.laatst = nu;
    s.nr = motor.nr;
    s.matrix = m;
    s.snel = snel;
    s.focus = scherpte(s, nu);
    const brandpuntMm = 12 / Math.tan(rad(loper.zicht) / 2); // virtuele sensor van 24 mm hoog
    const meters = s.focus >= 999 ? '∞' : s.focus.toFixed(s.focus < 10 ? 2 : 1).replace('.', ',') + ' m';
    const tekst = Math.round(brandpuntMm) + ' mm';
    if (mm.textContent !== tekst) mm.textContent = tekst;
    if (afstand.textContent !== meters) afstand.textContent = meters;
    try {
      lens.teken({ brandpuntMm, focusMeter: s.focus, fGetal: stops[schuif.valueAsNumber], maxMonsters: snel ? 16 : 96 });
      if (live.hidden) {
        live.hidden = false;
        sluiter.disabled = false;
        beweeg(live, [{ opacity: 0 }, { opacity: 1 }], 220);
      }
      return true;
    } catch (e) { fout(e); }
  }
  function maakFoto() {
    const s = sessie;
    if (sluiter.disabled || live.hidden || !teken(performance.now(), true)) return;
    sluiter.disabled = true;
    const datum = Date.now();
    const opname = album && {
      datum, positie: [...loper.pos], diafragma: deel('fstop').textContent, brandpunt: mm.textContent,
      afstand: afstand.textContent, formaat: live.width + ' × ' + live.height, ratio: live.width / live.height,
    };
    s.bezig = true;
    const klaar = async blob => {
      try {
        if (!blob) { if (s === sessie) status('Foto bewaren is niet gelukt.'); return; }
        const link = document.createElement('a');
        link.href = URL.createObjectURL(blob);
        link.download = 'Station-Nijmegen-' + new Date(datum).toISOString().replace(/[:.]/g, '-') + '.png';
        link.click();
        setTimeout(() => URL.revokeObjectURL(link.href), 30000);
        const lezen = album && await album;
        if (lezen) await lezen.bewaar(s, {...opname, bestand: link.download, blob});
        else if (s === sessie) status('Foto gemaakt  ·  PNG');
      } catch {
        if (s === sessie) status('Opslaan in het album is niet gelukt. Controleer je download.');
      } finally {
        s.bezig = false;
        if (s === sessie) {
          sluiter.disabled = false;
          if (s.openAlbum) { s.openAlbum = false; boek?.openOpnamen(); }
        }
      }
    };
    // Nog voor de browser het beeld presenteert. De bediening staat buiten dit canvas.
    try { live.toBlob(klaar, 'image/png'); } catch { klaar(null); return; }
    try { klik(geluid); } catch { /* de foto werkt ook zonder geluid */ }
    beweeg(live, [{ filter: 'brightness(.28)' }, { filter: 'brightness(1)' }], 240);
    focus();
  }

  schuif.addEventListener('input', diafragma);
  schuif.addEventListener('pointerup', focus);
  knop.addEventListener('click', open);
  deel('sluitFoto').addEventListener('click', sluit);
  sluiter.addEventListener('click', maakFoto);
  window.addEventListener('keydown', e => {
    if (e.metaKey || e.ctrlKey || e.altKey || e.isComposing || document.querySelector('dialog[open]')) return;
    const k = e.key.toLowerCase();
    if (!sessie) {
      if (k !== 'k' || !beschikbaar() || e.target.closest?.('input,textarea,select,[contenteditable]')) return;
      e.preventDefault();
      if (!e.repeat) open();
      return;
    }
    // Enter en spatie op een knop houden hun gewone toetsenbordgedrag.
    if (k === 'enter' && e.target.closest?.('button')) return;
    if (!['escape', 'k', 'x', 'enter', 'h', '?'].includes(k)) {
      if (e.target === schuif && /^[wasdqerfc]$/.test(k)) focus();
      return;
    }
    e.preventDefault();
    e.stopImmediatePropagation();
    if (e.repeat) return;
    if (k === 'escape' || k === 'k') sluit();
    else if (k === 'x') stelScherp(.5, .5);
    else if (k === 'enter') maakFoto();
    else { ui.hidden = !ui.hidden; punt.hidden = true; focus(); }
  }, true);
  if (meteen) open();
}

// Korte mechanische tikken via het geluid van de kijker. Respecteer de dempknop.
function klik(geluid) {
  if (!geluid?.gaat || document.hidden) return;
  const c = geluid.ctx, fs = c.sampleRate;
  const clip = c.createBuffer(1, Math.ceil(fs * .26), fs), data = clip.getChannelData(0);
  let seed = 1895;
  for (const [tijd, duur, gain] of [[0, .008, .105], [.011, .013, .055], [.091, .015, .083], [.119, .022, .03]]) {
    const start = Math.floor(tijd * fs);
    let laag = 0;
    for (let i = 0; i < duur * fs * 5; i++) {
      seed = seed * 16807 % 2147483647;
      const r = seed / 1073741824 - 1;
      laag += .38 * (r - laag);
      data[i + start] += (.26 * r + laag) * gain * Math.exp(-i / (duur * fs));
    }
  }
  const bron = c.createBufferSource();
  bron.buffer = clip;
  bron.connect(c.destination);
  bron.start();
}
