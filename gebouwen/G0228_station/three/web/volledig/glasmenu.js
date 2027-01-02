// De glasreflecties op het scherm: de keuze in het menu onder de regel met beelden per seconde, de regel met meetwaarden, en de kaart van
// "Vergelijk hier". Deze module maakt en bedient alleen wat je ziet. Kiezen en tellen staan in glasgrens.js, meten en rekenen in
// glasproef.js, en het maken van de spiegelbeelden in rondkijk.js.
import { STANDEN, telGlas, vlakken, waarom, zetGrens } from './glasgrens.js';
import { HERSTEL, VERSCHUIVING, zetRegel } from './glasverdeling.js';
import { DUUR, GRENZEN, Spoor, Venster, Vergelijking, kopie, metTeken, pastHier, percentiel, rondje, zin } from './glasproef.js';

const stijl = `
  .keuzes .glasuitleg { margin: -4px 0 4px; font-size: .8rem; line-height: 1.35; color: var(--grijs); }
  .keuzes .glasab { display: flex; align-items: center; gap: 8px; } .keuzes .glasab label { gap: 6px; min-height: 0; }
  .keuzes select { max-width: 62vw; }
  :is(.glasregel, .glaskaart) :is(p, th, td) { font-kerning: none; }        /* Gill Sans trekt een A anders tegen het woord ervoor aan: "opwarmen.Automatisch" */
  /* de regel in beeld: vijf getallen met hun naam eronder. Slepen om te kijken gaat er gewoon doorheen */
  .glasregel { display: grid; grid-template-columns: repeat(5, auto); justify-content: space-between; gap: 0 8px; padding: 7px 12px 8px; background: rgba(214, 213, 208, .95); border: 1px solid var(--lijn); line-height: 1.2; }
  .glasregel[hidden] { display: none; } .onder > .glasregel { pointer-events: none; }
  .glasregel b { display: block; font-size: 1.05rem; font-weight: 400; white-space: nowrap; } .glasregel b i { font-style: normal; font-size: .78rem; color: var(--grijs); }
  .glasregel span { font-size: .7rem; color: var(--grijs); white-space: nowrap; } .glasregel p { grid-column: 1 / -1; margin: 5px 0 0; font-size: .8rem; line-height: 1.3; }
  .glaskaart { position: fixed; inset: auto var(--r) var(--bo) var(--l); margin: 0; width: auto; max-height: calc(100dvh - var(--t) - var(--bo)); overflow-y: auto; overscroll-behavior: contain; color: inherit; }
  .glaskaart::backdrop { background: none; } .glaskaart [hidden] { display: none !important; }
  .glasbalk { height: 2px; margin: 0 0 12px; background: rgba(44, 51, 56, .2); } .glasbalk i { display: block; width: 0; height: 100%; background: var(--inkt); transition: width 200ms linear; }
  .glaskaart table { width: 100%; margin: 0 0 10px; border-collapse: collapse; font-size: .88rem; } .glaskaart :is(th, td) { padding: 4px 0 4px 8px; text-align: right; vertical-align: top; font-weight: 400; border-top: 1px solid rgba(134, 139, 142, .5); }
  .glaskaart :is(th, td):first-child { padding-left: 0; text-align: left; } .glaskaart thead :is(th, td) { border: 0; color: var(--grijs); font-size: .8rem; } .glaskaart small { display: block; font-size: .72rem; color: var(--grijs); }
  .glaskaart td { white-space: nowrap; } .glaskaart .hoofd td { font-size: 1.15rem; line-height: 1.25; } .glaskaart details { margin: 0 0 10px; } .glaskaart details > div { padding: 0 12px 6px; } .glaskaart details td { font-size: .84rem; } .glaskaart details th:first-child { max-width: 9.5em; }
  .glaskaart .glasnaam { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin: 0 0 10px; font-size: .86rem; } .glasnaam input { min-width: 0; width: 15em; padding: 6px 8px; border: 1px solid var(--lijn); border-radius: 0; background: var(--blad-licht); font-size: 16px; }
  .glaskaart textarea { height: 9em; }
`;
const maak = (naam, eigen = {}, ...kind) => { const e = Object.assign(document.createElement(naam), eigen); e.append(...kind); return e; };
const keuzelijst = (id, rij, eigen = {}) => maak('select', { id, autocomplete: 'off', ...eigen }, ...rij.map(([waarde, naam]) => maak('option', { value: String(waarde), textContent: naam })));
const REGELS = { verschuiving: VERSCHUIVING, herstel: HERSTEL };           // andere verdelingen van de vlakken, als proef. Zonder korte naam staan ze niet in het menu
const getal = (x, d = 0) => x.toLocaleString('nl-NL', { minimumFractionDigits: d, maximumFractionDigits: d });
/** Welk weer staat er stil tijdens een vergelijking? In woorden, voor de gekopieerde uitslag. */
function weerNu(w) {
  if (!w) return 'het licht van het model, zonder levend weer';
  const { dek, mist, regen } = w.doel, m = w.minuten, soort = regen > 0.05 ? 'regen' : mist > 1 ? 'mist' : dek > 0.8 ? 'grijs' : dek > 0.1 ? 'half bewolkt' : 'helder';
  return `${soort}, ${w.tijd ? `${w.tijd.toISOString().slice(0, 10)} om ${Math.floor(m / 60)}.${String(m % 60).padStart(2, '0')} uur` : 'zon van 6 februari 1937 om 10.35 uur'}`;
}

/** k: wat de pagina geeft. meting is "Toestel meten" (meten.js), met de kijker in meting.k. hemel() geeft het levende weer, als dat aanstaat. */
export function maakGlasmenu({ toneel, meting, vloer, onrustig, hemel, kijker }) {
  const $ = (id) => document.getElementById(id), { motor, loper, S, KEUZE, onthoud, spring, laadt } = meting.k, venster = new Venster(), spoor = new Spoor(), uitslagen = [];
  const proef = new Vergelijking({ motor, loper, S, spring, laadt, onrustig, zet: (n) => zetGrens(motor, n), wacht: (aan) => { meting.wacht = aan; } });
  motor.bijVenster = (ms, nr) => proef.gpu(ms, nr);
  document.head.append(maak('style', { textContent: stijl }));

  // ---------------------------------------------------------------- het menu: onder Scherpte, en in de lijst met metingen onder Beeldpunten
  const kies = keuzelijst('glasgrens', STANDEN), stand = maak('dd', { id: 'm-glas' }), toonRegel = maak('input', { type: 'checkbox', id: 'glasmeet', autocomplete: 'off' });
  const vast = STANDEN.filter(([n]) => n !== null).map(([n]) => [n, String(n)]), [A, B] = [['glasa', 3], ['glasb', 4]].map(([id, n]) => { const s = keuzelijst(id, vast); s.value = String(n); s.setAttribute('aria-label', `Stand ${id.at(-1).toUpperCase()}: hoogstens zoveel vlakken`); return s; });
  const weg = keuzelijst('glasroute', [['hier', 'rondje op deze plek'], ['spoor', 'wat je net liep']]), vergelijk = maak('button', { type: 'button', className: 'knop', id: 'glasbegin', textContent: 'Vergelijk hier' }), wenk = maak('span', { id: 'glaswenk' });
  const verdeling = keuzelijst('glasverdeling', [['', 'zoals nu'], ...Object.entries(REGELS).filter(([, x]) => x.kort).map(([n, x]) => [n, x.kort])]);
  kies.setAttribute('aria-describedby', 'glasuitleg'); verdeling.setAttribute('aria-describedby', 'glasuitleg2');
  $('scherpte').closest('label').after(
    maak('label', {}, 'Glasreflecties', kies),
    maak('p', { className: 'glasuitleg', id: 'glasuitleg', textContent: 'Zoveel glasvlakken krijgen tegelijk een eigen spiegelbeeld. Eén vlak kan meerdere ramen bedienen.' }),
    maak('label', {}, 'Verdeling van de vlakken', verdeling),
    maak('p', { className: 'glasuitleg', id: 'glasuitleg2', textContent: 'Nieuw geeft een ruit eerder een eigen spiegelbeeld als er in een gedeeld beeld iets zichtbaar verspringt. Het aantal vlakken blijft gelijk.' }),
    maak('label', {}, 'Toon meetwaarden', toonRegel),
    maak('div', { className: 'glasab' }, maak('span', { textContent: 'Vergelijk twee standen', style: 'flex: 1' }), maak('label', {}, 'A', A), maak('label', {}, 'B', B)),
    maak('label', {}, 'Beweging', weg),
    maak('div', { className: 'rit' }, vergelijk, wenk));
  $('m-maat').after(maak('dt', { textContent: 'Glasvlakken' }), stand);

  let keuze = null;                                     // elke sessie begint op Automatisch: de keuze wordt niet bewaard
  kies.value = 'null';
  kies.addEventListener('change', () => {
    keuze = JSON.parse(kies.value);
    zetGrens(motor, keuze); venster.wis();
    S.stil = 0; onrustig(45);                           // ook wie stilstaat ziet de wissel helemaal uitvloeien
  });

  verdeling.addEventListener('change', () => { zetRegel(motor, REGELS[verdeling.value]); venster.wis(); S.stil = 0; onrustig(45); });

  // ---------------------------------------------------------------- de regel in beeld
  const vak = (naam) => { const b = maak('b'), s = maak('span', { textContent: naam }); return { b, s, e: maak('div', {}, b, s) }; };
  const vakken = [vak('glasvlakken'), vak('vernieuwd/s'), vak('beelden/s'), vak('P95 in ms'), vak('scherpte')], zinnetje = maak('p'), regel = maak('div', { className: 'glasregel', id: 'glasregel', hidden: true }, ...vakken.map((v) => v.e), zinnetje);
  regel.setAttribute('role', 'group'); regel.setAttribute('aria-label', 'Meetwaarden van de glasreflecties');
  $('meer').before(regel);
  toonRegel.addEventListener('change', () => { regel.hidden = !toonRegel.checked; venster.wis(); toon(); });

  /** Wat de kijker nu doet. Bij stilstand tekent hij met opzet minder vaak: dat is geen maat voor de snelheid. */
  function toestand(v) {
    const doet = S.rust ? 'Stilstand, het beeld is af' : S.stil > 30 ? 'Stilstand, de kijker tekent nu rustiger' : 'Bewegen';
    return doet + (laadt() ? ', er wordt nog geladen' : !v.warm && !S.rust ? ', opwarmen' : '');
  }
  function toon() {
    if (!motor.rond || (regel.hidden && !$('meer').open)) return;
    const t = telGlas(motor.rond), uitleg = waarom(t, keuze), v = venster.stand, zet = (e, tekst) => { if (e.textContent !== tekst) e.textContent = tekst; };
    zet(stand, `${t.actief} actief van hoogstens ${vlakken(t.doel)}${keuze === null ? ' (automatisch)' : ''}${t.overgang ? `, ${t.overgang} in overgang` : ''}${uitleg ? `; ${uitleg}` : ''}`);
    const lang = spoor.lang >= DUUR; weg.options[1].disabled = !lang; if (!lang && weg.value === 'spoor') weg.value = 'hier';
    vergelijk.disabled = A.value === B.value;
    zet(wenk, A.value === B.value ? 'Kies voor A en B twee verschillende standen.' : lang ? 'Vier ritten van 13 seconden, om en om.' : 'Vier ritten van 13 seconden, om en om. Loop eerst een stukje om dat na te laten spelen.');
    if (regel.hidden) return;
    const [glas, nieuw, fps, p95, maat] = vakken, telt = v.beelden && !S.rust;
    zet(glas.b, `${t.actief} / ${t.doel}`); if (t.overgang) glas.b.append(maak('i', { textContent: ` +${t.overgang}` }));
    zet(nieuw.b, telt ? getal(v.nieuw) : '–'); zet(fps.b, telt ? getal(v.fps) : '–'); zet(p95.b, telt && v.warm ? getal(v.p95, 1) : '–');
    zet(maat.b, `${getal((100 * motor.inMaat[0]) / motor.uit[0])}%`); zet(maat.s, motor.inMaat.join(' × '));
    zet(zinnetje, `${toestand(v)}. ${keuze === null ? `Automatisch kiest nu ${vlakken(t.doel)}` : `Hoogstens ${vlakken(t.doel)}`}${t.overgang ? `, ${t.overgang} in overgang` : ''}${uitleg ? `; ${uitleg}` : ''}.`);
  }
  $('meer').addEventListener('toggle', toon);
  setInterval(toon, 500);
  document.addEventListener('visibilitychange', () => venster.wis());

  // ---------------------------------------------------------------- de kaart van Vergelijk hier
  const fase = maak('p', { role: 'status' }), balk = maak('i'), strook = maak('div', { className: 'glasbalk' }, balk), blad = maak('div', { hidden: true }), tekstvak = maak('textarea', { readOnly: true, hidden: true });
  const naam = maak('input', { type: 'text', id: 'glasnaam', maxLength: 60, placeholder: 'bijvoorbeeld iPad Air M1', autocomplete: 'off' }), knop = (tekst, doe, eigen = {}) => { const e = maak('button', { type: 'button', className: 'knop', textContent: tekst, ...eigen }); e.addEventListener('click', doe); return e; };
  const stop = knop('Stop proef', () => proef.breek()), nogeens = knop('Herhaal', () => begin(uitslagen.at(-1)?.opdracht)), kopieer = knop('Kopieer uitslag', kopieerUitslag), dicht = knop('Sluiten', () => kaart.close());
  const naamrij = maak('label', { className: 'glasnaam', hidden: true }, 'Naam van dit toestel', naam), kaart = maak('dialog', { className: 'meetkaart glaskaart', id: 'glaskaart' },
    maak('h2', { id: 'glaskop', textContent: 'Glasreflecties vergelijken' }), fase, strook, blad, naamrij, tekstvak, maak('div', { className: 'knoppen' }, stop, nogeens, kopieer, dicht),
    maak('p', { className: 'klein', textContent: 'Er wordt niets verstuurd. De uitslag staat alleen hier, tot je hem kopieert.' }));
  kaart.setAttribute('aria-labelledby', 'glaskop'); tekstvak.setAttribute('aria-label', 'Uitslag om te kopiëren');
  toneel.append(kaart);
  kaart.addEventListener('cancel', (e) => { if (proef.bezig) { e.preventDefault(); proef.breek(); } });
  kaart.addEventListener('close', () => toneel.classList.remove('meet'));
  kaart.addEventListener('keydown', (e) => e.stopPropagation());                       // de toetsen om te lopen zijn nu even niet van de kijker
  naam.value = onthoud.lees('volledig-toestelnaam') || ''; naam.addEventListener('change', () => onthoud.zet('volledig-toestelnaam', naam.value.trim()));
  vergelijk.addEventListener('click', () => {
    const van = { pos: [...loper.oog], yaw: loper.yaw, pitch: loper.pitch, fov: loper.fov };
    begin({ a: +A.value, b: +B.value, route: (weg.value === 'spoor' && spoor.route()) || rondje(van, pastHier(vloer, van)) });
  });

  async function begin(opdracht) {
    if (!opdracht || proef.bezig || meting.bezig) return;
    const wissel = (bezig) => { stop.hidden = strook.hidden = !bezig; blad.hidden = naamrij.hidden = nogeens.hidden = kopieer.hidden = dicht.hidden = bezig; tekstvak.hidden = true; };
    wissel(true); balk.style.width = '0'; fase.textContent = 'Voorbereiden'; toneel.classList.add('meet'); if (!kaart.open) kaart.showModal(); stop.focus();
    const p = opdracht.route.stand(0), g = ((Math.round((-p.yaw * 180) / Math.PI) % 360) + 360) % 360, open = performance.now() / 1000;
    const u = await proef.begin({ ...opdracht, meld: ({ tekst, deel }) => { fase.textContent = tekst; balk.style.width = `${Math.round(100 * deel)}%`; } }).catch((e) => ({ fout: e }));
    wissel(false); venster.wis(); onrustig(20);
    if (!u) { if (uitslagen.length) toonUitslag(uitslagen.at(-1), 'Gestopt. Hieronder staat de vorige uitslag.'); else kaart.close(); return; }
    if (u.fout) { fase.textContent = `Dat ging mis: ${u.fout.message}`; blad.hidden = kopieer.hidden = nogeens.hidden = !uitslagen.length; return; }
    uitslagen.push(Object.assign(u, { opdracht, open, begin: new Date(), route: opdracht.route.naam, plek: `begin x ${p.pos.map((x) => getal(x, 1)).join(', ')}, kijkrichting ${g}°, beeldhoek ${getal(p.fov)}°`, weer: weerNu(hemel()), regel: motor.glasregel?.naam || 'zoals versie 7' }));
    toonUitslag(u); dicht.focus({ preventScroll: true }); kaart.scrollTop = 0;
  }

  function tabel(kop, rijen) { return maak('table', {}, maak('thead', {}, maak('tr', {}, ...kop.map((t, i) => maak(i ? 'th' : 'td', i ? { scope: 'col' } : {}, ...[t].flat())))), maak('tbody', {}, ...rijen.map(([soort, ...cel]) => maak('tr', { className: soort }, ...cel.map((c, i) => maak(i ? 'td' : 'th', i ? {} : { scope: 'row' }, ...[c].flat())))))); }
  const klein = (t) => maak('small', { textContent: t });
  function toonUitslag(u, vooraf = '') {
    const een = (x) => getal(x, 1), pct = (x) => `${getal(100 * x)}%`, { A: a, B: b } = u, deel = [];
    fase.textContent = vooraf ? `${vooraf} ${zin(u)}` : zin(u);
    if (u.soort === 'ongebruikt') deel.push(...wijsAan(u));
    if (a.ritten && b.ritten) {
      const ritten = (s) => klein(u.spreiding[s].map(een).join(' en '));
      deel.push(tabel(['', ['A', klein(`hoogstens ${u.a}`)], ['B', klein(`hoogstens ${u.b}`)], ['Verschil', klein('B min A')]], [
        ['hoofd', ['P95-beeldtijd in ms', klein('95 van de 100 beelden zijn sneller. Klein: per rit')], [een(a.p95), ritten('A')], [een(b.p95), ritten('B')], [metTeken(u.verschil), klein(metTeken((100 * u.verschil) / (a.p95 || 1), 0, '%'))]],
        ['hoofd', ['Actieve vlakken', klein('gemiddeld tijdens de rit')], een(a.actief), een(b.actief), metTeken(b.actief - a.actief)],
        ['', 'Tijd op de grens', pct(a.vol), pct(b.vol), metTeken(100 * (b.vol - a.vol), 0, '%')],
        ['', 'Beelden/s', een(a.fps), een(b.fps), metTeken(b.fps - a.fps)],
        ['', 'Mediaan in ms', een(a.mediaan), een(b.mediaan), metTeken(b.mediaan - a.mediaan)],
        ...GRENZEN.map((g, i) => ['', `Later dan ${een(g)} ms`, pct(a.boven[i]), pct(b.boven[i]), metTeken(100 * (b.boven[i] - a.boven[i]), 0, '%')]),
        ['', 'Vernieuwd/s', een(a.nieuw), een(b.nieuw), metTeken(b.nieuw - a.nieuw)],
        ['', 'Resolutie', a.maten.join(', '), b.maten.join(', '), a.maten.join() === b.maten.join() ? 'gelijk' : 'anders'],
        a.gpu && b.gpu ? ['', ['Videokaart in ms', klein('mediaan. Klein: P95')], [een(a.gpu.mediaan), klein(een(a.gpu.p95))], [een(b.gpu.mediaan), klein(een(b.gpu.p95))], [metTeken(b.gpu.mediaan - a.gpu.mediaan), klein(metTeken(b.gpu.p95 - a.gpu.p95))]] : ['', 'Videokaart', 'niet beschikbaar', 'niet beschikbaar', '–'],
      ]));
    }
    deel.push(maak('details', {}, maak('summary', {}, maak('span', { textContent: 'Per rit' })), maak('div', {}, tabel(['Rit', 'P95 in ms', 'Actief', 'Beelden/s', 'Nieuw/s'], u.ritten.map((r, i) => {
      const som = r.ms.reduce((x, y) => x + y, 0) || 1, mis = r.geldig ? [] : [klein(`telt niet mee: ${r.redenen.join(', ')}`)];
      return ['', [`${i + 1} · ${r.stand}, hoogstens ${r.grens}`, ...mis], een(percentiel(r.ms, 0.95)), getal(r.actief.reduce((x, t, n) => x + n * t, 0) / som, 1), getal((1000 * r.ms.length) / som, 1), getal((1000 * r.opnamen) / som, 1)];
    })))));
    if (uitslagen.length > 1) deel.push(maak('p', { className: 'klein', textContent: `Eerder gemeten: ${uitslagen.filter((x) => x !== u).map((x) => `${x.begin.toLocaleTimeString('nl-NL', { timeStyle: 'short' })} uur, P95 ${getal(x.A.p95, 1)} en ${getal(x.B.p95, 1)} ms`).join('; ')}. Kopiëren neemt ze allemaal mee, elk apart.` }));
    blad.replaceChildren(...deel);
  }
  /** Er deed geen extra vlak mee. Waar op deze plek wel? */
  function wijsAan(u) {
    if (!u.drukst) return [];
    const van = u.opdracht.route.stand(0), beste = u.drukst, meest = Math.max(u.A.meest, u.B.meest), draai = Math.atan2(Math.sin(beste.yaw - van.yaw), Math.cos(beste.yaw - van.yaw)), graden = Math.round(Math.abs(draai) * 18 / Math.PI) * 10;
    if (beste.aantal <= meest) return [maak('p', { textContent: 'Op deze plek is in geen enkele richting een extra vlak te zien. Ga naar het perron, of midden op het plein.' })];
    return [maak('p', { textContent: `Kijk ${graden < 15 ? 'recht vooruit' : `${graden}° naar ${draai > 0 ? 'links' : 'rechts'}`}: daar zijn ${vlakken(beste.aantal)} in beeld.` }),
      maak('p', {}, knop('Kijk daarheen', () => { kaart.close(); spring({ oog: [...van.pos], yaw: beste.yaw, pitch: van.pitch, fov: van.fov }); }))];
  }
  async function kopieerUitslag() {
    const t = kopie(uitslagen, { toestel: naam.value.trim(), browser: navigator.userAgent, profiel: kijker().profiel, versie: kijker().versie });
    let goed = true;
    try { await navigator.clipboard.writeText(t); } catch { tekstvak.hidden = false; tekstvak.value = t; tekstvak.focus(); tekstvak.setSelectionRange(0, t.length); goed = document.execCommand('copy'); }
    kopieer.textContent = goed ? 'Gekopieerd' : 'Houd de tekst vast om te kopiëren'; setTimeout(() => { kopieer.textContent = 'Kopieer uitslag'; }, 2500);
  }

  // ---------------------------------------------------------------- de haakjes in de lus van pagina.js
  let laatst = 0, stilWas = false;
  return {
    get keuze() { return keuze; }, get vast() { return proef.vast; }, get dicht() { return proef.dicht; }, get uitslagen() { return uitslagen; }, proef, venster, begin, regels: REGELS,
    /** Vóór elk beeld. Geeft true zolang het weer en de klok stil moeten staan. */
    rijd: (nu) => proef.rijd(nu),
    /** Na elk getekend beeld. */
    beeld(nu) {
      const stil = S.stil > 30, dt = Math.min(0.1, (nu - laatst) / 1000); laatst = nu;
      if (stil !== stilWas || S.direct) { venster.wis(); stilWas = stil; }
      venster.bij(nu, motor.rond.bezig);
      if (!S.stil && !proef.bezig) spoor.bij(dt, { oog: loper.oog, yaw: loper.yaw, pitch: loper.pitch, fov: loper.fov });
      proef.beeld(nu);
    },
  };
}
