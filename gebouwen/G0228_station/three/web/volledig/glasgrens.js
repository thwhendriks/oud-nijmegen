// Hoeveel glasvlakken krijgen tegelijk een eigen spiegelbeeld? De keuze uit het menu, en wat de planner (rondkijk.js) daar op dit
// moment echt van maakt. Hier zit geen scherm en geen videokaart in: los te toetsen met gereedschap/toets_glasgrens.mjs.
import { pastBij } from './rondkijk.js';
import { SPIEGELS } from './shaders.js';

/** De standen in het menu: [waarde, naam]. null is Automatisch, en daar begint elke sessie. */
export const STANDEN = [[null, 'Automatisch'], [0, '0 · geen vlakopnamen'], ...Array.from({ length: SPIEGELS }, (_, i) => [i + 1, String(i + 1)])];
export const vlakken = (n) => `${n} ${n === 1 ? 'vlak' : 'vlakken'}`;

/** Zet de grens. De planner leest hem bij het volgende beeld: er wordt niets opnieuw geladen of aangemaakt. */
export function zetGrens(motor, keuze) { motor.glasgrens = keuze === null ? null : Math.max(0, Math.min(SPIEGELS, keuze)); }

/** Hoeveel verschillende vlakken zijn er in beeld, als ruiten die een opname kunnen delen voor één tellen? minst: kleinere ruiten (beeldpunten) tellen niet mee. */
export function telGroepen(lijst = [], minst = 0) {
  const groepen = [];
  for (const f of lijst) if (!(f.pixels < minst) && !groepen.some((b) => pastBij(b, f))) groepen.push(f);
  return groepen.length;
}

/** De stand van de spiegelvlakken in het laatst getekende beeld.
 *  actief: verschillende opnamen die nu meetellen in glas dat in beeld is. overgang: wat nog uitvloeit voor een vlak dat plaatsmaakte.
 *  klaar: al opgenomen voor een ruit net naast het beeld. nieuw: gekozen, maar nog zonder opname. beschikbaar: vlakken in beeld.
 *  Ruiten die een opname delen en de vorige laag van hetzelfde vlak tellen niet dubbel: er is één regel per vlak. */
export function telGlas(rond) {
  const uit = { actief: 0, overgang: 0, klaar: 0, nieuw: 0, doel: rond?.doel ?? 0, beschikbaar: telGroepen(rond?.lijst), opname: !!rond?.bezig };
  for (const b of rond?.beelden || []) {
    if (!b.nu) uit.nieuw += b.gaat ? 0 : 1;
    else if (!(rond.gegevens[b.i * 40 + 5] > 0)) continue;          // gewicht nul: deze opname doet niet mee
    else if (b.gaat) uit.overgang++;
    else if (rond.lijst.some((f) => f.sleutel === b.sleutel) || (!b.vooruit && b.gemist < 0.12)) uit.actief++;
    else uit.klaar++;
  }
  return uit;
}

/** Waarom zijn er minder vlakken actief dan er mogen? Leeg als de grens gehaald wordt. */
export function waarom(t, keuze = null) {
  if (keuze !== null && t.doel < keuze) return `deze versie heeft plek voor ${vlakken(t.doel)}`;
  if (t.actief >= t.doel) return '';
  const hier = t.beschikbaar ? `hier ${t.beschikbaar === 1 ? 'is' : 'zijn'} ${vlakken(t.beschikbaar)} in beeld` : 'hier is geen spiegelend glas in beeld';
  if (t.beschikbaar <= t.actief) return hier;
  if (t.klaar) return `${hier}, ${t.klaar} ${t.klaar === 1 ? 'plek houdt' : 'plekken houden'} een ruit opzij klaar`;
  return `${hier}, er wordt een opname gemaakt`;
}
