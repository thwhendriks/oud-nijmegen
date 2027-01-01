// Een andere verdeling van de spiegelvlakken, als proef achter een eigen schakelaar. Zonder schakelaar doet deze module niets.
//
// Versie 7 laat ruiten die vlak achter elkaar liggen altijd één opname delen, binnen een vaste marge in meters. Een smal voorwerp kan dan uit
// de spiegeling vallen: de opname is gemaakt vanaf een ander spiegelpunt, en de shader zoekt het niet ver genoeg opzij. Hier schat de kijker
// vooraf hoeveel beeldpunten zo'n voorwerp verschuift, en weegt dat af tegen wat een andere ruit verliest als die zijn plek moet afstaan.
// Het aantal vlakken blijft gelijk, en ruiten delen nooit ruimer dan in versie 7.
import { weegGlas } from './rondkijk.js';
import { glad, inprod, omgekeerd } from './wiskunde.js';

export const VOORWERP = 3;                 // m voor de ruit: daar staat het voorwerp waar de schatting van uitgaat. Dichterbij schuift meer, verder weg minder
export const ZICHTBAAR = [4, 14];          // beeldpunten: tot hier valt de verschuiving niet op, en vanaf hier is een smal voorwerp weg (zie REFLECTIES.md)
export const MEEST = 0.6;                  // zoveel verliest een ruit die leent hoogstens, tegen 1 voor een ruit zonder opname: lenen is altijd beter dan niets
const HOUDT = 1.3;                         // wat al een opname heeft moet duidelijk verliezen voordat het plaatsmaakt
const NET = 0.03;                          // m: ruiten in hetzelfde vlak, met de afronding van glasVoor
const PUNTEN = [-0.8, 0, 0.8].flatMap((u) => [-0.8, 0, 0.8].map((v) => [u, v]));

/** Negen kijkstralen door het zichtbare deel van een ruit: per straal de afstand tot het glas en de sinus van de hoek met de normaal. */
export function stralen(f, oog, terug) {
  const [l, r, o, h] = f.rand, ver = Math.abs(inprod(f.vlak, oog) - f.vlak[3]);
  return PUNTEN.map(([u, v]) => {
    const x = (l + r) / 2 + (u * (r - l)) / 2, y = (o + h) / 2 + (v * (h - o)) / 2, d = [0, 1, 2].map((i) => terug[i] * x + terug[4 + i] * y + terug[12 + i]);
    const cos = Math.min(1, Math.max(0.02, Math.abs(inprod(f.vlak, d)) / Math.hypot(...d)));
    return { ver: ver / cos, sin: Math.sqrt(1 - cos * cos) };
  });
}
/** Zoveel beeldpunten verschuift een voorwerp in deze straal, als de ruit een opname leent van een vlak dat diep meter verder of dichterbij ligt. Het gespiegelde
 *  oog staat dan twee keer zo ver van zijn plek, en alleen het deel dwars op de straal is te zien. */
export const verschuiving = ({ ver, sin }, diep, perRad, voorwerp = VOORWERP) => (2 * diep * sin * perRad) / (ver + voorwerp);
/** Hoeveel verliest een ruit door te lenen? 0: niets, tot MEEST als de verschuiving overal opvalt. */
export const fout = (rij, diep, perRad) => (MEEST * rij.reduce((s, q) => s + glad(verschuiving(q, diep, perRad), ...ZICHTBAAR), 0)) / rij.length;

/** Kiest hoogstens `aantal` vlakken zo dat er samen zo weinig mogelijk verloren gaat. Een ruit zonder opname verliest alles, een ruit die leent verliest het deel
 *  waar de verschuiving opvalt. Telkens komt het vlak erbij dat het meeste goedmaakt. */
export function verdeelGlas(lijst, oog, aantal, vp, perRad, beelden = []) {
  const kop = weegGlas(lijst, oog, aantal), terug = omgekeerd(vp), wil = [], verlies = lijst.map((f) => f.belang), wie = [], heeft = new Set(beelden.filter((b) => b.nu && !b.gaat).map((b) => b.sleutel)), ruim = new Map(lijst.map((f) => [f, f.marge]));
  const straal = lijst.map((f) => stralen(f, oog, terug));
  const kosten = (i, b) => {
    const f = lijst[i];
    if (f === b) return 0;
    if (f.kop || b.kop || inprod(b.vlak, f.vlak) <= 0.99999) return f.belang;
    const diep = Math.abs(b.vlak[3] - f.vlak[3]);
    if (diep <= NET) return 0;
    // Had deze ruit al een eigen opname, dan houdt hij die tot de fout ruim onder de grens zit: zo schakelt langzaam lopen niet heen en weer.
    return diep > ruim.get(b) ? f.belang : f.belang * fout(straal[i], diep * (heeft.has(f.sleutel) ? HOUDT : 1), perRad);
  };
  const neem = (b) => { wil.push(b); lijst.forEach((f, i) => { const k = kosten(i, b); if (k < verlies[i] || f === b) { verlies[i] = k; wie[i] = b; } }); };
  if (kop) neem(kop);
  while (wil.length < aantal) {
    let beste = null, meest = 1e-9;
    for (const b of lijst) {
      if (wil.includes(b)) continue;
      const wint = lijst.reduce((s, _, i) => s + Math.max(0, verlies[i] - kosten(i, b)), 0) * (heeft.has(b.sleutel) ? HOUDT : 1);
      if (wint > meest) { meest = wint; beste = b; }
    }
    if (!beste) break;
    neem(beste);
  }
  // De uitsnede moet alle ruiten bevatten die lenen, en de marge reikt precies tot de verste daarvan.
  for (const b of wil) b.marge = b.kop ? 0 : NET;
  lijst.forEach((f, i) => {
    const b = wie[i];
    if (!b || b === f) return;
    b.marge = Math.max(b.marge, Math.abs(b.vlak[3] - f.vlak[3]) + 0.02); b.diepte = Math.min(b.diepte, f.diepte);
    for (let k = 0; k < 4; k += 2) { b.rand[k] = Math.min(b.rand[k], f.rand[k]); b.rand[k + 1] = Math.max(b.rand[k + 1], f.rand[k + 1]); }
  });
  return wil;
}

/** De marge van een opname die blijft. Groter mag meteen. Kleiner pas als een ruit die zijn eigen opname krijgt die ook helemaal heeft: anders staat hij er even zonder. */
export function volgMarge(b, doel, beelden, dt) {
  const nu = b.marge ?? doel;
  if (doel >= nu) return Math.min(doel, nu + 6 * dt);
  const wacht = beelden.some((x) => x !== b && !x.gaat && !(x.nu && x.deel >= 1 && x.sterk > 0.95) && inprod(x.vlak, b.vlak) > 0.99999 && Math.abs(x.vlak[3] - b.vlak[3]) <= nu);
  return wacht ? nu : Math.max(doel, nu - 2.4 * dt);
}
/** Wat de planner nodig heeft om zo te verdelen: motor.glasregel = VERSCHUIVING, of null voor versie 7. samen: zo dicht bij elkaar mogen twee rijen elkaars opname overnemen (m). */
export const VERSCHUIVING = { naam: 'nieuw, op verschuiving (proef)', kort: 'nieuw (proef)', kies: verdeelGlas, marge: volgMarge, samen: 0.05 };
