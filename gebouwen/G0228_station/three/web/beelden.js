// De beelden onder de kijker: dezelfde werking als in de eerste versie (gebouwen/G0228_station/voorbeeld/index.html).
// Elk blad heeft een breed beeld en een strook eronder. Tik op een beeld en het groeit vanaf zijn plek tot het
// scherm vult; opzij vegen gaat naar het volgende, omlaag slepen sluit, en het beeld keert terug naar zijn plek.

const rustig = window.matchMedia('(prefers-reduced-motion: reduce)');

// ---- beeldstroken: de teller zegt welk beeld voor staat
for (const strook of document.querySelectorAll('.strook')) {
  const teller = document.getElementById(strook.dataset.teller);
  const beelden = [...strook.children];
  teller.textContent = `1 / ${beelden.length}`;
  // op een breed scherm staan er twee of drie tegelijk in beeld: de teller noemt dan het bereik (1–2 / 10)
  const zichtbaar = new Set();
  const io = new IntersectionObserver((regels) => {
    for (const r of regels) {
      const i = beelden.indexOf(r.target);
      if (r.isIntersecting) zichtbaar.add(i); else zichtbaar.delete(i);
    }
    if (!zichtbaar.size) return;
    const van = Math.min(...zichtbaar) + 1, tot = Math.max(...zichtbaar) + 1;
    teller.textContent = `${van === tot ? van : `${van}–${tot}`} / ${beelden.length}`;
  }, { root: strook, threshold: 0.6 });
  beelden.forEach((b) => io.observe(b));
}

// ---- een beeld in het groot
// Opzij vegen is schuiven van de browser zelf: dat volgt de vinger, houdt zijn vaart en is op elk moment te
// stoppen. Omlaag slepen sluit, en volgt de vinger ook.
const kijk = document.getElementById('kijk');
const kijkBaan = document.getElementById('kijkBaan');
const kijkDoek = document.getElementById('kijkDoek');
const kijkTekst = document.getElementById('kijkTekst');
const kijkTeller = document.getElementById('kijkTeller');
const kijkVorige = document.getElementById('kijkVorige');
const kijkVolgende = document.getElementById('kijkVolgende');
const themakleur = document.querySelector('meta[name="theme-color"]');
const themaLicht = themakleur.content;
let reeks = [], voor = 0, sleep = null;
const grootBeeld = (i) => kijkBaan.children[i] && kijkBaan.children[i].firstElementChild;

// Alleen het beeld dat voor staat en zijn buren zijn geladen: een telefoon heeft weinig geheugen, en de
// kijker erboven gebruikt er al veel.
function zetBeeld(i) {
  voor = i;
  kijkTeller.textContent = `${i + 1} / ${reeks.length}`;
  kijkTekst.textContent = reeks[i].tekst;
  kijkVorige.disabled = i === 0;
  kijkVolgende.disabled = i === reeks.length - 1;
  [...kijkBaan.children].forEach((vak, k) => {
    const beeld = vak.firstElementChild;
    if (Math.abs(k - i) <= 1) { if (!beeld.getAttribute('src')) beeld.src = beeld.dataset.src; }
    else if (Math.abs(k - i) > 2) beeld.removeAttribute('src');
  });
}

function openKijk(beelden, i) {
  reeks = beelden.map((klein) => {
    const bijschrift = klein.closest('figure').querySelector('figcaption');
    return { klein, src: klein.currentSrc || klein.src, alt: klein.alt, tekst: bijschrift ? bijschrift.textContent.trim() : klein.alt };
  });
  kijkBaan.replaceChildren(...reeks.map((b) => {
    const vak = document.createElement('div');
    vak.className = 'kijk-vak';
    const groot = document.createElement('img');
    groot.alt = b.alt;
    groot.dataset.src = b.src;
    groot.width = b.klein.getAttribute('width') || 1920;      // de verhouding is bekend voor het beeld geladen is
    groot.height = b.klein.getAttribute('height') || 1080;
    groot.draggable = false;
    vak.append(groot);
    return vak;
  }));
  document.documentElement.classList.add('vast');
  themakleur.content = '#14171a';        // de balk van de telefoon wordt donker met het venster mee
  kijk.showModal();
  kijkBaan.scrollLeft = i * kijkBaan.clientWidth;
  zetBeeld(i);
  const groot = grootBeeld(i), klein = reeks[i].klein;
  if (!rustig.matches) {
    // groeien vanaf het kleine beeld: begin op zijn plek en maat, en laat dan los
    const a = klein.getBoundingClientRect(), b = groot.getBoundingClientRect();
    groot.style.transformOrigin = '0 0';
    groot.style.transition = 'none';
    groot.style.transform = `translate(${a.left - b.left}px, ${a.top - b.top}px) scale(${a.width / b.width})`;
    klein.style.visibility = 'hidden';
    groot.getBoundingClientRect();
    groot.style.transition = 'transform 340ms var(--ease-blad)';
    groot.style.transform = '';
    const klaar = () => { klein.style.visibility = ''; if (!sleep) { groot.style.transition = ''; groot.style.transformOrigin = ''; } };
    groot.addEventListener('transitionend', klaar, { once: true });
    setTimeout(klaar, 420);
  }
  requestAnimationFrame(() => kijk.setAttribute('data-open', ''));
}

// metBeweging = false: sluiten met het toetsenbord gaat in één keer.
function sluitKijk(metBeweging) {
  if (!kijk.open) return;
  const b = reeks[voor], groot = grootBeeld(voor);
  const van = groot.getBoundingClientRect();              // waar het beeld nu werkelijk staat, ook midden in een beweging
  const dekking = getComputedStyle(kijkDoek).opacity;
  const schim = groot.cloneNode();
  sleep = null;
  kijk.removeAttribute('data-open');
  kijk.close();                                           // de pagina is meteen weer van jou; alleen het beeld vliegt nog terug
  themakleur.content = themaLicht;
  document.documentElement.classList.remove('vast');
  kijkDoek.style.opacity = kijkDoek.style.transition = '';
  kijkBaan.replaceChildren();
  // de strook erachter schuift naar het beeld dat voor stond, zodat het beeld op zijn eigen plek landt
  const strook = b.klein.closest('.strook');
  if (strook) { const fig = b.klein.closest('figure'); strook.scrollLeft += fig.getBoundingClientRect().left - strook.getBoundingClientRect().left - parseFloat(getComputedStyle(strook).paddingLeft || 0); }
  const naar = b.klein.getBoundingClientRect();
  const inBeeld = naar.bottom > 0 && naar.top < innerHeight;
  if (!metBeweging || rustig.matches || !van.width) { b.klein.focus({ preventScroll: true }); return; }
  const sluier = document.createElement('div');
  sluier.className = 'kijk-sluier';
  sluier.style.opacity = dekking;
  schim.className = 'kijk-schim';
  schim.removeAttribute('style');
  Object.assign(schim.style, { left: van.left + 'px', top: van.top + 'px', width: van.width + 'px', height: van.height + 'px' });
  document.body.append(sluier, schim);
  b.klein.style.visibility = 'hidden';
  schim.getBoundingClientRect();
  schim.style.transition = 'transform 260ms var(--ease-out), opacity 200ms ease';
  sluier.style.transition = 'opacity 220ms ease';
  // staat het kleine beeld buiten het scherm, dan vervaagt het grote ter plekke
  if (inBeeld) schim.style.transform = `translate(${naar.left - van.left}px, ${naar.top - van.top}px) scale(${naar.width / van.width})`;
  else schim.style.opacity = '0';
  sluier.style.opacity = '0';
  let weg = false;
  // de aandacht terug naar het kleine beeld zodra het er weer staat (een verborgen beeld kan die niet krijgen)
  const klaar = () => {
    if (weg) return;
    weg = true;
    schim.remove(); sluier.remove();
    b.klein.style.visibility = '';
    if (!kijk.open && (document.activeElement === document.body || !document.activeElement)) b.klein.focus({ preventScroll: true });
  };
  schim.addEventListener('transitionend', klaar, { once: true });
  setTimeout(klaar, 400);
}

function naarBeeld(i, vloeiend) {
  if (i < 0 || i >= reeks.length) return;
  kijkBaan.scrollTo({ left: i * kijkBaan.clientWidth, behavior: vloeiend && !rustig.matches ? 'smooth' : 'auto' });
}

let kijkWacht = false;
kijkBaan.addEventListener('scroll', () => {
  if (kijkWacht) return;
  kijkWacht = true;
  requestAnimationFrame(() => {
    kijkWacht = false;
    const i = Math.round(kijkBaan.scrollLeft / Math.max(1, kijkBaan.clientWidth));
    if (kijk.open && i !== voor && reeks[i]) zetBeeld(i);
  });
}, { passive: true });
window.addEventListener('resize', () => { if (kijk.open) kijkBaan.scrollLeft = voor * kijkBaan.clientWidth; });

// Omlaag slepen om te sluiten. De eerste 10 px beslissen de richting: opzij is voor de browser (schuiven),
// omlaag is voor ons. Het beeld volgt de vinger, de achtergrond wordt lichter naarmate je verder trekt;
// omhoog geeft het mee en veert terug. Loslaten: ver genoeg of snel genoeg sluit, anders terug.
kijkBaan.addEventListener('pointerdown', (e) => {
  if (!e.isPrimary || e.button > 0) { sleep = null; return; }
  sleep = { id: e.pointerId, x: e.clientX, y: e.clientY, richting: null, d: 0, spoor: [], opBeeld: e.target.tagName === 'IMG' };
});
kijkBaan.addEventListener('pointermove', (e) => {
  if (!sleep || e.pointerId !== sleep.id) return;
  if (!sleep.richting) {
    const dx = e.clientX - sleep.x, dy = e.clientY - sleep.y;
    if (Math.hypot(dx, dy) < 10) return;
    sleep.richting = Math.abs(dy) > Math.abs(dx) ? 'y' : 'x';
    if (sleep.richting !== 'y') return;
    try { kijkBaan.setPointerCapture(e.pointerId); } catch (err) { /* de aanwijzer is al weg */ }
    sleep.y = e.clientY;                                  // vanaf hier meten: geen sprong van 10 px
    sleep.beeld = grootBeeld(voor);
    sleep.beeld.style.transition = 'none';
    sleep.beeld.style.transformOrigin = '';
    kijkDoek.style.transition = 'none';
  }
  if (sleep.richting !== 'y') return;
  let d = e.clientY - sleep.y;
  if (d < 0) d = -(-d * 220 * 0.55) / (220 + 0.55 * -d);  // omhoog: steeds meer weerstand
  sleep.d = d;
  sleep.spoor.push([e.timeStamp, e.clientY]);
  if (sleep.spoor.length > 5) sleep.spoor.shift();
  sleep.beeld.style.transform = `translateY(${d}px) scale(${1 - Math.min(Math.abs(d) / 1600, 0.1)})`;
  kijkDoek.style.opacity = String(1 - Math.min(Math.max(d, 0) / 420, 0.8));
});
const laatLos = (e, afgebroken) => {
  if (!sleep || e.pointerId !== sleep.id) return;
  const s = sleep;
  sleep = null;
  if (s.richting !== 'y') {
    if (!s.richting && !afgebroken && !s.opBeeld) sluitKijk(true);     // een tik naast het beeld sluit
    return;
  }
  const eerste = s.spoor[0], laatste = s.spoor[s.spoor.length - 1];
  const vaart = eerste && laatste && laatste[0] > eerste[0] ? (laatste[1] - eerste[1]) / (laatste[0] - eerste[0]) : 0;   // px per ms
  if (!afgebroken && (s.d > 110 || (s.d > 20 && vaart > 0.5))) { sluitKijk(true); return; }
  s.beeld.style.transition = 'transform 260ms var(--ease-out)';
  s.beeld.style.transform = '';
  kijkDoek.style.transition = 'opacity 200ms ease';
  kijkDoek.style.opacity = '';
};
kijkBaan.addEventListener('pointerup', (e) => laatLos(e, false));
kijkBaan.addEventListener('pointercancel', (e) => laatLos(e, true));

document.getElementById('kijkDicht').addEventListener('click', () => sluitKijk(true));
kijkVorige.addEventListener('click', () => naarBeeld(voor - 1, true));
kijkVolgende.addEventListener('click', () => naarBeeld(voor + 1, true));
// Toetsenbord: zonder beweging, in één keer.
kijk.addEventListener('keydown', (e) => {
  if (e.key === 'ArrowLeft') { e.preventDefault(); naarBeeld(voor - 1, false); }
  else if (e.key === 'ArrowRight') { e.preventDefault(); naarBeeld(voor + 1, false); }
});
kijk.addEventListener('cancel', (e) => { e.preventDefault(); sluitKijk(false); });

// Elk blad met beelden is één reeks: het brede beeld bovenaan en de strook eronder.
for (const blad of document.querySelectorAll('main section')) {
  const beelden = [...blad.querySelectorAll('figure img')];
  beelden.forEach((klein, i) => {
    klein.tabIndex = 0;
    klein.setAttribute('role', 'button');
    klein.setAttribute('aria-label', 'Vergroot: ' + klein.alt);
    klein.addEventListener('click', () => openKijk(beelden, i));
    klein.addEventListener('keydown', (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); openKijk(beelden, i); } });
  });
}

// ---- verschijnen bij het scrollen, één keer
const toon = new IntersectionObserver((regels) => {
  for (const r of regels) if (r.isIntersecting) { r.target.classList.add('in'); toon.unobserve(r.target); }
}, { rootMargin: '0px 0px -8% 0px', threshold: 0.05 });
document.querySelectorAll('[data-toon]').forEach((el) => toon.observe(el));
