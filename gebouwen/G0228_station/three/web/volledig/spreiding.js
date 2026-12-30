// Plan alleen werk waarvoor al een geldige opname bestaat. Schaal,
// schaduwraster, zonnestand en de maximale leeftijd van water blijven gelijk.

// Bij een grote plas om het andere beeld zouden de zesde schaduwbeurt
// en de vierde glasbeurt telkens op een nieuwe wateropname kunnen vallen.
// Voor de zon weten we alleen of de vorige opname vers was. De gewone
// toets op de zonhoek blijft beslissen of een nieuwe kaart nodig is.
export function zonInterval(weer, motor, stil) {
  if (weer.meteen) return 1;
  return weer.loopt && !stil && motor.vloerWas != null &&
    motor.vloer.laatste?.nr === motor.nr && motor.rond.kosten > 11 ? 5 : 6;
}

// De vloerkeuze is nu bekend. Haal een bestaande beurt alleen naar voren
// als deze tussen twee opnamen past. Een nieuw zichtbaar raam gaat altijd voor.
export function glasEerder(z, bewaard, interval, nr, wanneer) {
  return bewaard && !z.vloer?.klein && !z.stil && interval === 4 && nr + 1 === wanneer;
}

// Het bijwerken van dezelfde projectie na laden mag één beurt wijken.
// Nieuwe dekking, een andere zon en sprongen zijn geen onderhoud.
export function wachtMetSchaduw(z, glas, gewacht) {
  return !!(z.onderhoud && glas && !gewacht && !z.meteen && !z.loopt);
}

// De zes aanzichten van één kubus delen het uitstel. De zes filterstappen
// tekenen de scène niet en lopen gewoon door. Houd de vorige kaart leesbaar.
export function wachtMetOmgeving(z, ronde, water, kosten, nu, verschil) {
  if (ronde.k >= 6 || ronde.direct || z.meteen || verschil >= 0.12 ||
      (ronde.uitstel || 0) >= 4 || nu - ronde.start >= 240) return false;
  const duurWater = water && !z.stil && !z.vloer?.klein && kosten > 13;
  if (!(z.schaduwKaart >= 0 || duurWater)) return false;
  ronde.uitstel = (ronde.uitstel || 0) + 1;
  return true;
}

// Pas na de keuze voor glas, omgeving en water staat vast of er plek is.
export function middenEerder(z, opname, water) {
  return !!(z.middenVooruit && z.schaduwKaart < 0 && !opname && !water && !z.meteen && !z.loopt && !z.stil);
}

// Een stap met twee kleine filters maakt bij gelijk licht één opnamebeurt vrij.
export function wisselMetFilter(z, r, nu, verschil) {
  return !!((z.schaduwKaart === 1 || z.schaduwKaart === 2) && !z.meteen && !z.loopt &&
    r.direct && !r.vak && r.s.helder &&
    !r.samen && r.k < 6 && nu - r.start < 200 && verschil < 0.1);
}
