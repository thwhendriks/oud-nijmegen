// Een andere verdeling van de spiegelvlakken, als proef achter een eigen schakelaar. Zonder schakelaar doet deze module niets.
//
// Versie 7 laat ruiten die vlak achter elkaar liggen altijd één opname delen, binnen een vaste marge in meters. Drie dingen gaan daar mis, gemeten
// met gereedschap/glasproef.mjs verdeling:
//   - in een schuine gevel weigert de shader het lenen, want de normaal van een ruit is afgerond. Die ruit heeft dan geen spiegelbeeld (ruim)
//   - van een vlak ervoor lenen gaat goed tot een verschuiving van zo'n 20 beeldpunten, en is vanaf 50 niets meer waard
//   - van een vlak erachter gaat het veel eerder mis: daar staat de gevel zelf in de opname, en dat is slechter dan geen opname
// Daarom schat de kijker hier vooraf hoeveel beeldpunten een gespiegeld voorwerp verschuift, en weegt hij dat af tegen wat een andere ruit
// verliest als die zijn plek moet afstaan. Het aantal vlakken blijft gelijk, en ruiten delen nooit ruimer dan in versie 7.
import { kiesGlas, weegGlas } from './rondkijk.js';
import { glad, inprod, omgekeerd } from './wiskunde.js';

export const VOORWERP = 3;                 // m voor de ruit: daar staat het voorwerp waar de schatting van uitgaat. Dichterbij schuift meer, verder weg minder
export const ERVOOR = [16, 50], ERACHTER = [4, 12];       // beeldpunten: tot hier valt de verschuiving nauwelijks op, en vanaf hier is lenen even slecht als geen opname (zie REFLECTIES.md)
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
/** Hoeveel verliest een ruit door te lenen van een vlak dat diep meter voor haar ligt, of erachter bij een negatief getal? 0: niets, 1: evenveel als zonder opname. */
export const fout = (rij, diep, perRad) => rij.reduce((s, q) => s + glad(verschuiving(q, Math.abs(diep), perRad), ...(diep > 0 ? ERVOOR : ERACHTER)), 0) / rij.length;

/** Kiest hoogstens `aantal` vlakken zo dat er samen zo weinig mogelijk verloren gaat. Een ruit zonder opname verliest alles, een ruit die leent verliest het deel
 *  waar de verschuiving opvalt. Telkens komt het vlak erbij dat het meeste goedmaakt. */
export function verdeelGlas(lijst, oog, aantal, vp, perRad, beelden = []) {
  const kop = weegGlas(lijst, oog, aantal), terug = omgekeerd(vp), wil = [], verlies = lijst.map((f) => f.belang), wie = [], heeft = new Set(beelden.filter((b) => b.nu && !b.gaat).map((b) => b.sleutel)), straal = [];
  // Per vlak: welke ruiten kunnen ervan lenen, en wat verliezen die dan? Alleen evenwijdige, en niet verder dan in versie 7. De meeste paren vallen hier al af.
  const leners = lijst.map((b, j) => {
    const rij = [[j, 0]];
    if (!b.kop) lijst.forEach((f, i) => {
      const diep = b.vlak[3] - f.vlak[3];
      if (i === j || f.kop || Math.abs(diep) > Math.max(NET, b.marge) || inprod(b.vlak, f.vlak) <= 0.99999) return;
      // Had deze ruit al een eigen opname, dan houdt hij die tot de fout ruim onder de grens zit: zo schakelt langzaam lopen niet heen en weer.
      rij.push([i, Math.abs(diep) <= NET ? 0 : f.belang * fout(straal[i] ||= stralen(f, oog, terug), diep * (heeft.has(f.sleutel) ? HOUDT : 1), perRad)]);
    });
    return rij;
  });
  const neem = (j) => { wil.push(lijst[j]); for (const [i, k] of leners[j]) if (i === j || k < verlies[i]) { verlies[i] = k; wie[i] = lijst[j]; } };
  if (kop) neem(lijst.indexOf(kop));
  while (wil.length < aantal) {
    let beste = -1, meest = 1e-9;
    for (const [j, rij] of leners.entries()) {
      if (wil.includes(lijst[j])) continue;
      let wint = 0; for (const [i, k] of rij) wint += Math.max(0, verlies[i] - k);
      if (heeft.has(lijst[j].sleutel)) wint *= HOUDT;
      if (wint > meest * (1 + 1e-6)) { meest = wint; beste = j; }          // bij gelijke stand wint het vlak dat het zwaarst weegt: de lijst staat op volgorde
    }
    if (beste < 0) break;
    neem(beste);
  }
  // De uitsnede moet alle ruiten bevatten die lenen, en de marge reikt aan elke kant precies tot de verste daarvan.
  // Ook een ruit die een ander deel van de planner aandraagt leent alleen uit wat hier is afgesproken.
  for (const f of lijst) f.marge = f.uit = f.kop ? 0 : NET;
  lijst.forEach((f, i) => {
    const b = wie[i];
    if (!b || b === f) return;
    const diep = b.vlak[3] - f.vlak[3], kant = diep > 0 ? 'marge' : 'uit';
    b[kant] = Math.max(b[kant], Math.abs(diep) + 0.02); b.diepte = Math.min(b.diepte, f.diepte);
    for (let k = 0; k < 4; k += 2) { b.rand[k] = Math.min(b.rand[k], f.rand[k]); b.rand[k + 1] = Math.max(b.rand[k + 1], f.rand[k + 1]); }
  });
  return wil;
}

/** De marges van een opname die blijft, naar voren (uit) en naar achteren (marge). Groter mag meteen. Kleiner pas als een ruit die zijn eigen opname krijgt die ook
 *  helemaal heeft: anders staat hij er even zonder. */
export function volgMarges(b, doel, beelden, dt) {
  for (const kant of ['marge', 'uit']) {
    const nu = b[kant] ?? doel[kant], ver = (x) => (kant === 'uit' ? 1 : -1) * (x.vlak[3] - b.vlak[3]);
    if (doel[kant] >= nu) { b[kant] = Math.min(doel[kant], nu + 6 * dt); continue; }
    const wacht = beelden.some((x) => x !== b && !x.gaat && !(x.nu && x.deel >= 1 && x.sterk > 0.95) && inprod(x.vlak, b.vlak) > 0.99999 && ver(x) > 0 && ver(x) <= nu);
    b[kant] = wacht ? nu : Math.max(doel[kant], nu - 2.4 * dt);
  }
}
/** Zet een andere verdeling aan, of met null die van versie 7. De opnamen beginnen opnieuw, net als na een sprong: een opname van de vorige regel mag anders
 *  blijven staan zolang er plek is, en dan is het verschil tussen de twee niet te zien. */
export function zetRegel(motor, regel) { motor.glasregel = regel || null; if (motor.rond) { motor.rond.beelden.length = 0; motor.rond.zij = motor.rond.straks = null; } }
/** Wat de planner nodig heeft om zo te verdelen: motor.glasregel = VERSCHUIVING, of null voor versie 7. samen: zo dicht bij elkaar mogen twee rijen elkaars opname overnemen (m).
 *  ruim: laat ook ruiten in een schuine gevel echt lenen (bit 6 in glasbeeld, shaders.js). */
export const VERSCHUIVING = { naam: 'nieuw, op verschuiving (proef)', kort: 'nieuw (proef)', kies: verdeelGlas, volg: volgMarges, samen: 0.05, ruim: true };
/** De keuze van versie 7, maar dan met delen dat ook bij een schuine gevel werkt. Om die twee dingen uit elkaar te houden. */
export const HERSTEL = { naam: 'zoals versie 7, met hersteld delen', kies: kiesGlas, volg: (b, doel) => { b.marge = doel.marge; }, samen: 0.64, ruim: true };
