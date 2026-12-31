// Eén verplaatsbare omgevingskaart voor glas en glanzend beslag op het
// plein. Gebruik de zichtbare kant van een grote ruit als opnameplaats.
// Zo kan een nieuw bijgebouw meedoen zonder een lijst met gebouwnamen.
import { inprod, glad } from './wiskunde.js?v=mybj6n21';

export function bijRuit(lijst, oog, perRad, vorig) {
  let keuze, beste = 0;
  for (const f of lijst) {
    if (!f.punt || f.punt[2] < 5 || f.diepte > 14 || Math.abs(f.vlak[1]) > 0.12 ||
        f.pixels < perRad * perRad * 0.0025) continue;
    const d = inprod(f.vlak, oog) - f.vlak[3];
    if (d < 0.16) continue;
    const score = f.pixels * (vorig?.sleutel === f.sleutel ? 1.35 : 1) / ((1 + 6 * f.uitMidden) * (0.25 + f.diepte ** 2));
    if (score <= beste) continue;
    beste = score;
    const hart = f.punt.map((x, i) => x + f.vlak[i] * Math.min(0.35, d * 0.6));
    keuze = { sleutel: f.sleutel, vlak: f.vlak, hart };
  }
  return keuze;
}

// De driehoek met het grootste zichtbare oppervlak kan bij een zijstap
// wisselen. Houd het opnamepunt zolang het nog in hetzelfde vak ligt.
export const zelfdeVak = (a, b) => !!a && !!b && a.sleutel === b.sleutel &&
  Math.hypot(...a.hart.map((v, i) => v - b.hart[i])) < 2.4;

export function lokaalGewicht(vak, oog, verschil, nu) {
  if (!vak.helder || verschil > 0.5) return 0;
  const d = inprod(vak.vlak, oog) - vak.vlak[3];
  const ver = Math.hypot(...vak.hart.map((v, i) => v - oog[i]));
  return glad(d, 0, 0.25) * (1 - glad(ver, 12, 16)) * (1 - glad(verschil, 0.12, 0.5)) *
    glad(nu - vak.op, 0, 260);
}
