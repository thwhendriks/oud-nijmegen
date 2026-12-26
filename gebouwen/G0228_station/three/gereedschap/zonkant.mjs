// Welke blokjes doen er voor de schaduw van de zon toe?
//
// Een schaduwkaart is een foto van het model vanaf de zon. Hij onthoudt per beeldpunt alleen het voorste vlak. Wat daarachter ligt
// (het ijzerwerk onder de kap, het interieur, de achterkant van een gevel) verandert er niets aan, maar vulde wel de lijst. Die liep dan
// over, en de kijker maakte alles grover tot het paste. Op een telefoon week het dak zo tot 27 cm af: het lag onder het echte dak, en de
// zon scheen erdoorheen op de binnenkant. De zon staat in dit model vast, dus dit is vooraf uit te rekenen.
//
// Een blokje telt niet mee als
//   1. de zon er nergens op schijnt: elk punt ligt achter iets anders, met ruimte eromheen, of
//   2. er niets achter ligt waar zijn schaduw op kan vallen: de straat, het ballastbed.
// Binnen blijven grote vlakken achter iets anders (het gewelf, een binnenwand) wel meetellen. Waar dak en gootzink op elkaar aansluiten gaan ze los van
// elkaar over op een grover niveau, en dan ontstaat er een spleetje. Zonder tweede scherm viel daar een vlekje zon door in de hal. Zulke vlakken
// kosten bijna niets. Bij twijfel telt een blokje mee. Een grover niveau telt pas niet mee als alles wat het vervangt niet meetelt, of als het zelf ruim achter iets ligt.

const PX = 0.025;            // m: een beeldpunt van de foto vanaf de zon
const RUIM = 2;              // beeldpunten: zo ver moet een vlak doorlopen naast het punt dat erachter ligt
const DIEP = 0.03;           // m: minder ver erachter telt als hetzelfde vlak
const VLAK = 0.015;          // m2 per driehoek, gezien vanaf de zon: vanaf hier is het een goedkoop tweede scherm
const GROOTST = 120e6;       // hoogstens zoveel beeldpunten

/**
 * blokken: { gi, p, np, h, nd, zelf, ouder, o, bol }, zoals pagina() in delen.mjs ze heeft
 * groepen: per gi { zone, woorden, stap, bytesP, dicht }, data: per gi de bytes. fout: per vereenvoudiging de afwijking (m).
 * Zet blok.donker op 1 (telt niet mee) of 0.
 */
export function zonkant({ blokken, groepen, data, fout, zon }) {
  const l = Math.hypot(zon[2], zon[0]), U = [zon[2] / l, 0, -zon[0] / l], W = [zon[1] * U[2], zon[2] * U[0] - zon[0] * U[2], -zon[1] * U[0]];
  // de omvang
  let a0 = Infinity, a1 = -Infinity, b0 = Infinity, b1 = -Infinity;
  const in_ = (v, x, y, z) => v[0] * x + v[1] * y + v[2] * z;
  for (const b of blokken) { const [x, y, z, r] = b.bol, a = in_(U, x, y, z), c = in_(W, x, y, z); a0 = Math.min(a0, a - r); a1 = Math.max(a1, a + r); b0 = Math.min(b0, c - r); b1 = Math.max(b1, c + r); }
  const maat = Math.max(PX, Math.sqrt(((a1 - a0) * (b1 - b0)) / GROOTST)), B = Math.ceil((a1 - a0) / maat) + 1, H = Math.ceil((b1 - b0) / maat) + 1;
  const voor = new Float32Array(B * H).fill(-Infinity), achter = new Float32Array(B * H).fill(Infinity);

  // een blokje uitpakken: per punt de plek op de foto (in beeldpunten) en hoe dicht bij de zon
  const A = new Float64Array(256), C = new Float64Array(256), T = new Float64Array(256);
  const lees = (b) => {
    const g = groepen[b.gi], d = data[b.gi], s = g.woorden * 4;
    for (let i = 0; i < b.np; i++) {
      const o = b.p + i * s, x = b.o[0] + d.readUInt16LE(o) * g.stap[0], y = b.o[1] + d.readUInt16LE(o + 2) * g.stap[1], z = b.o[2] + d.readUInt16LE(o + 4) * g.stap[2];
      A[i] = (in_(U, x, y, z) - a0) / maat; C[i] = (in_(W, x, y, z) - b0) / maat; T[i] = in_(zon, x, y, z);
    }
    return d.subarray(g.bytesP + b.h, g.bytesP + b.h + b.nd * 3);
  };
  /** Alle beeldpunten met hun midden in de driehoek; doe(plek, diepte) geeft true om te stoppen. */
  const vul = (i, j, k, doe) => {
    const ax = A[i], ay = C[i], bx = A[j], by = C[j], cx = A[k], cy = C[k];
    const opp = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay);
    if (Math.abs(opp) < 1e-9) return false;
    const x0 = Math.max(0, Math.ceil(Math.min(ax, bx, cx) - 0.5)), x1 = Math.min(B - 1, Math.floor(Math.max(ax, bx, cx) - 0.5)), y0 = Math.max(0, Math.ceil(Math.min(ay, by, cy) - 0.5)), y1 = Math.min(H - 1, Math.floor(Math.max(ay, by, cy) - 0.5));
    if (x0 > x1 || y0 > y1) return false;
    const e1x = (by - cy) / opp, e1y = (cx - bx) / opp, e2x = (cy - ay) / opp, e2y = (ax - cx) / opp;         // de wegingen van i en j, per stap opzij en omhoog
    const ti = T[i], tj = T[j], tk = T[k];
    for (let y = y0; y <= y1; y++) {
      let u = e1x * (x0 + 0.5 - cx) + e1y * (y + 0.5 - cy), v = e2x * (x0 + 0.5 - cx) + e2y * (y + 0.5 - cy);
      for (let x = x0; x <= x1; x++, u += e1x, v += e2x) {
        const q = 1 - u - v;
        if (u < -1e-6 || v < -1e-6 || q < -1e-6) continue;
        if (doe(y * B + x, u * ti + v * tj + q * tk)) return true;
      }
    }
    return false;
  };

  // de foto, met alles op zijn fijnst: het voorste en het achterste vlak
  for (const b of blokken) {
    if (b.zelf) continue;
    const h = lees(b), { dicht } = groepen[b.gi];              // glas werpt geen schaduw, maar er valt er wel een op
    for (let t = 0; t < h.length; t += 3) vul(h[t], h[t + 1], h[t + 2], (o, d) => { if (dicht && d > voor[o]) voor[o] = d; if (d < achter[o]) achter[o] = d; return false; });
  }
  // Het voorste vlak telt pas als het rondom doorloopt: dan ontstaat er ook met een iets grover dak geen kier.
  const smal = (bron, n, stap, rijen, sprong) => {
    const uit = new Float32Array(bron.length);
    for (let r = 0; r < rijen; r++) for (let i = 0; i < n; i++) {
      let m = Infinity;
      for (let k = Math.max(0, i - RUIM); k <= Math.min(n - 1, i + RUIM); k++) { const x = bron[r * sprong + k * stap]; if (x < m) m = x; }
      uit[r * sprong + i * stap] = m;
    }
    return uit;
  };
  const dek = smal(smal(voor, B, 1, H, B), H, B, B, 1);

  // van fijn naar grof, zodat van elk grover niveau al bekend is of wat het vervangt meetelt
  const telt = new Uint8Array(fout.length), punten = (b) => {
    const h = lees(b), speling = DIEP + Math.min(1, 4 * fout[b.zelf]);
    // 1. schijnt de zon er ergens op?
    let zicht = false;
    for (let i = 0; i < b.np && !zicht; i++) { const x = Math.floor(A[i]), y = Math.floor(C[i]); zicht = x < 0 || y < 0 || x >= B || y >= H || T[i] >= dek[y * B + x] - speling; }
    for (let t = 0; t < h.length && !zicht; t += 3) zicht = vul(h[t], h[t + 1], h[t + 2], (o, d) => d >= dek[o] - speling);
    if (!zicht) {
      if (groepen[b.gi].zone !== 'binnen') return 0;
      let opp = 0;
      for (let t = 0; t < h.length; t += 3) { const i = h[t], j = h[t + 1], k = h[t + 2]; opp += Math.abs((A[j] - A[i]) * (C[k] - C[i]) - (A[k] - A[i]) * (C[j] - C[i])) / 2; }
      if (opp * maat * maat < VLAK * b.nd) return 0;
    }
    // 2. ligt er iets achter?
    let gezien = 0, iets = false;
    for (let t = 0; t < h.length && !iets; t += 3) { let n = 0; iets = vul(h[t], h[t + 1], h[t + 2], (o, d) => { n++; return d > achter[o] + DIEP; }); if (n) gezien++; }
    return iets || gezien < b.nd * 0.5 ? 1 : 0;
  };
  for (const b of [...blokken].sort((p, q) => p.zelf - q.zelf)) {
    const mee = groepen[b.gi].dicht && (!b.zelf || telt[b.zelf]) ? punten(b) : 0;
    b.donker = mee ? 0 : 1;
    if (mee && b.ouder >= 0) telt[b.ouder] = 1;
  }
  return { maat, B, H };
}
