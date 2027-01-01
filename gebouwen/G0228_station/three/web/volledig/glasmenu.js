// De glasreflecties in het menu onder de regel met beelden per seconde. Deze module maakt en bedient alleen wat je ziet. Kiezen en tellen
// staan in glasgrens.js, het maken van de spiegelbeelden in rondkijk.js.
import { STANDEN, telGlas, vlakken, waarom, zetGrens } from './glasgrens.js';

const stijl = `
  .keuzes .glasuitleg { margin: -4px 0 4px; font-size: .8rem; line-height: 1.35; color: var(--grijs); }
`;
const maak = (naam, eigen = {}, ...kind) => { const e = Object.assign(document.createElement(naam), eigen); e.append(...kind); return e; };
const keuzelijst = (id, rij, eigen = {}) => maak('select', { id, autocomplete: 'off', ...eigen }, ...rij.map(([waarde, naam]) => maak('option', { value: String(waarde), textContent: naam })));

/** k: wat de pagina geeft. motor en S zijn die van de kijker; onrustig(n) laat hem nog n beelden doortekenen. */
export function maakGlasmenu({ motor, S, onrustig }) {
  const $ = (id) => document.getElementById(id);
  document.head.append(maak('style', { textContent: stijl }));
  // onder Scherpte, en in de lijst met metingen onder Beeldpunten
  const kies = keuzelijst('glasgrens', STANDEN), stand = maak('dd', { id: 'm-glas' });
  $('scherpte').closest('label').after(maak('label', {}, 'Glasreflecties', kies),
    maak('p', { className: 'glasuitleg', id: 'glasuitleg', textContent: 'Zoveel glasvlakken krijgen tegelijk een eigen spiegelbeeld. Eén vlak kan meerdere ramen bedienen.' }));
  kies.setAttribute('aria-describedby', 'glasuitleg');
  $('m-maat').after(maak('dt', { textContent: 'Glasvlakken' }), stand);

  let keuze = null;                                     // elke sessie begint op Automatisch: de keuze wordt niet bewaard
  kies.value = 'null';
  kies.addEventListener('change', () => {
    keuze = JSON.parse(kies.value);
    zetGrens(motor, keuze);
    S.stil = 0; onrustig(45);                           // ook wie stilstaat ziet de wissel helemaal uitvloeien
  });

  function toon() {
    if (!motor.rond || !$('meer').open) return;
    const t = telGlas(motor.rond), uitleg = waarom(t, keuze);
    stand.textContent = `${t.actief} actief van hoogstens ${vlakken(t.doel)}${keuze === null ? ' (automatisch)' : ''}${t.overgang ? `, ${t.overgang} in overgang` : ''}${uitleg ? `; ${uitleg}` : ''}`;
  }
  $('meer').addEventListener('toggle', toon);
  setInterval(toon, 500);
  return { get keuze() { return keuze; } };
}
