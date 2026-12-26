// Het beetje rekenwerk dat de kijker nodig heeft: vectoren als [x, y, z] en matrices van 4 x 4, per kolom. Alles met dubbele
// precisie; pas op weg naar de videokaart worden het gewone kommagetallen.
export const klem = (x, a, b) => Math.min(b, Math.max(a, x));
export const meng = (a, b, t) => a + (b - a) * t;
export const glad = (x, a, b) => { const t = klem((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export const rad = (g) => (g * Math.PI) / 180;

export const plus = (a, b, s = 1) => [a[0] + b[0] * s, a[1] + b[1] * s, a[2] + b[2] * s];
export const min = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
export const maal = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
export const inprod = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
export const uitprod = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
export const lengte = (a) => Math.hypot(a[0], a[1], a[2]);
export const eenheid = (a) => maal(a, 1 / (lengte(a) || 1));
export const tussen = (a, b, t) => [meng(a[0], b[0], t), meng(a[1], b[1], t), meng(a[2], b[2], t)];

export function keer(a, b) {
  const r = new Float64Array(16);
  for (let k = 0; k < 4; k++) for (let i = 0; i < 4; i++) r[k * 4 + i] = a[i] * b[k * 4] + a[4 + i] * b[k * 4 + 1] + a[8 + i] * b[k * 4 + 2] + a[12 + i] * b[k * 4 + 3];
  return r;
}
export function keerPunt(m, p, w = 1) {
  return [0, 1, 2, 3].map((i) => m[i] * p[0] + m[4 + i] * p[1] + m[8 + i] * p[2] + m[12 + i] * w);
}
export function omgekeerd(m) {
  const s = new Float64Array(6), c = new Float64Array(6), r = new Float64Array(16);
  s[0] = m[0] * m[5] - m[4] * m[1]; s[1] = m[0] * m[6] - m[4] * m[2]; s[2] = m[0] * m[7] - m[4] * m[3];
  s[3] = m[1] * m[6] - m[5] * m[2]; s[4] = m[1] * m[7] - m[5] * m[3]; s[5] = m[2] * m[7] - m[6] * m[3];
  c[5] = m[10] * m[15] - m[14] * m[11]; c[4] = m[9] * m[15] - m[13] * m[11]; c[3] = m[9] * m[14] - m[13] * m[10];
  c[2] = m[8] * m[15] - m[12] * m[11]; c[1] = m[8] * m[14] - m[12] * m[10]; c[0] = m[8] * m[13] - m[12] * m[9];
  const d = 1 / (s[0] * c[5] - s[1] * c[4] + s[2] * c[3] + s[3] * c[2] - s[4] * c[1] + s[5] * c[0]);
  r[0] = (m[5] * c[5] - m[6] * c[4] + m[7] * c[3]) * d; r[1] = (-m[1] * c[5] + m[2] * c[4] - m[3] * c[3]) * d;
  r[2] = (m[13] * s[5] - m[14] * s[4] + m[15] * s[3]) * d; r[3] = (-m[9] * s[5] + m[10] * s[4] - m[11] * s[3]) * d;
  r[4] = (-m[4] * c[5] + m[6] * c[2] - m[7] * c[1]) * d; r[5] = (m[0] * c[5] - m[2] * c[2] + m[3] * c[1]) * d;
  r[6] = (-m[12] * s[5] + m[14] * s[2] - m[15] * s[1]) * d; r[7] = (m[8] * s[5] - m[10] * s[2] + m[11] * s[1]) * d;
  r[8] = (m[4] * c[4] - m[5] * c[2] + m[7] * c[0]) * d; r[9] = (-m[0] * c[4] + m[1] * c[2] - m[3] * c[0]) * d;
  r[10] = (m[12] * s[4] - m[13] * s[2] + m[15] * s[0]) * d; r[11] = (-m[8] * s[4] + m[9] * s[2] - m[11] * s[0]) * d;
  r[12] = (-m[4] * c[3] + m[5] * c[1] - m[6] * c[0]) * d; r[13] = (m[0] * c[3] - m[1] * c[1] + m[2] * c[0]) * d;
  r[14] = (-m[12] * s[3] + m[13] * s[1] - m[14] * s[0]) * d; r[15] = (m[8] * s[3] - m[9] * s[1] + m[10] * s[0]) * d;
  return r;
}
export const een = () => Float64Array.of(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1);
export const schuif = (x, y, z) => Float64Array.of(1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, x, y, z, 1);
export function draaiOm(as, hoek) {
  const [x, y, z] = eenheid(as), c = Math.cos(hoek), s = Math.sin(hoek), t = 1 - c;
  return Float64Array.of(t * x * x + c, t * x * y + s * z, t * x * z - s * y, 0, t * x * y - s * z, t * y * y + c, t * y * z + s * x, 0, t * x * z + s * y, t * y * z - s * x, t * z * z + c, 0, 0, 0, 0, 1);
}
/** Perspectief zonder verre grens, met omgekeerde diepte: 1 vlakbij, 0 oneindig ver. Zo blijft de diepte ook ver weg nauwkeurig.
 *  schuif: het beeld ligt zoveel naar rechts en omlaag naast het midden, als deel van de breedte en de hoogte. */
export function perspectief(fov, verhouding, dichtbij, [opzij, omlaag] = [0, 0]) {
  const f = 1 / Math.tan(rad(fov) / 2);
  return Float64Array.of(f / verhouding, 0, 0, 0, 0, f, 0, 0, 2 * opzij, -2 * omlaag, 0, -1, 0, 0, dichtbij, 0);
}
/** Van de wereld naar de camera, die eerst om de verticale as draait, dan omhoog of omlaag kijkt en dan opzij kantelt. */
export function kijk(pos, yaw, pitch, rol = 0) {
  const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch), cr = Math.cos(rol), sr = Math.sin(rol);
  const recht = [cy, 0, -sy], op = [sy * sp, cp, cy * sp], z = [sy * cp, -sp, cy * cp];
  const x = recht.map((v, i) => cr * v + sr * op[i]), y = op.map((v, i) => cr * v - sr * recht[i]);
  return Float64Array.of(x[0], y[0], z[0], 0, x[1], y[1], z[1], 0, x[2], y[2], z[2], 0, -inprod(x, pos), -inprod(y, pos), -inprod(z, pos), 1);
}
export const vooruit = (yaw, pitch = 0) => [-Math.sin(yaw) * Math.cos(pitch), Math.sin(pitch), -Math.cos(yaw) * Math.cos(pitch)];

/** De zijvlakken van het beeld uit een matrix wereld -> scherm: links, rechts, onder, boven (en met diep ook dichtbij en ver). */
export function vlakkenVan(m, diep = false) {
  const uit = new Float64Array(diep ? 24 : 16);
  for (let i = 0; i < (diep ? 6 : 4); i++) {
    const r = i >> 1, s = i & 1 ? -1 : 1, d = i >= 4;
    const v = [0, 1, 2, 3].map((k) => (d ? (i === 4 ? m[k * 4 + 2] : m[k * 4 + 3] - m[k * 4 + 2]) : m[k * 4 + 3] + s * m[k * 4 + r]));
    const l = Math.hypot(v[0], v[1], v[2]) || 1;
    for (let k = 0; k < 4; k++) uit[i * 4 + k] = v[k] / l;
  }
  return uit;
}

/** Een muur met openingen, van tekenmaten (zie [volledig.detail] in instellingen.toml) naar de kijker: as 0, 1 of 2 (x, omhoog, naar het plein). */
export function muurVan({ as, plek, half, vlak, openingen = [], binnen = false }) {
  const om = ([a, b, c, d]) => (as === 'y' ? [a, b, c, d] : as === 'x' ? [-b, -a, c, d] : [a, b, -d, -c]);      // de tweede as van de tekening loopt andersom
  return { as: { x: 0, z: 1, y: 2 }[as], plek: as === 'y' ? -plek : plek, half, vlak: om(vlak), gaten: Float64Array.from(openingen.flatMap(om)), binnen };
}
/** Wat gaat schuil voor dit oog? Een dekker is een rechtop vlak midden in een gebouw: [x0, x1, y0, y1, z, halve diepte van het gebouw].
 *  Geeft per dekker vijf vlakken: wat daar helemaal binnen ligt, ziet het oog niet. Het vijfde is de achtergevel: door een raam zie je de wand
 *  van de kamer erachter, dus alles in het gebouw zelf blijft staan. Sta je zelf in het gebouw, dan telt de dekker niet.
 *  Bij een muur met openingen telt wat door zo'n opening te zien is wel mee. */
export function dekVan({ dekkers, muren }, oog) {
  const uit = [], m = [], hal = muren.filter((w) => !w.binnen);
  // in de hal: aan de binnenkant van alle muren die er omheen staan
  const binnen = hal.length && [0, 2].every((as) => { const p = hal.filter((w) => w.as === as).map((w) => w.plek); return oog[as] > Math.min(...p) && oog[as] < Math.max(...p); }) && oog[1] < Math.max(...hal.map((w) => w.vlak[3]));
  for (const { as, plek, half, vlak: [u0, u1, v0, v1], gaten, binnen: alleen } of muren) {
    const h = Math.abs(plek - oog[as]), kant = Math.sign(plek - oog[as]);
    if (h > half + 0.1 && (!alleen || binnen)) m.push({ as, kant, begin: oog[as] * kant, h, tot: h + half, schuin: half / h, eu: oog[as === 0 ? 2 : 0], ev: oog[as === 1 ? 2 : 1], u0, u1, v0, v1, gaten });
  }
  for (const [x0, x1, y0, y1, z, half] of dekkers) {
    if (Math.abs(z - oog[2]) < half && oog[0] > x0 - 1 && oog[0] < x1 + 1 || Math.abs(z - oog[2]) < 0.5) continue;
    const h = [[x0, y0], [x1, y0], [x1, y1], [x0, y1]].map(([x, y]) => [x - oog[0], y - oog[1], z - oog[2]]), midden = [0, 1, 2].map((k) => (h[0][k] + h[2][k]) / 2);
    const vlak = (n) => { const l = Math.hypot(...n) * Math.sign(n[0] * midden[0] + n[1] * midden[1] + n[2] * midden[2]) || 1, e = n.map((v) => v / l); uit.push(...e, -(e[0] * oog[0] + e[1] * oog[1] + e[2] * oog[2])); };
    h.forEach((a, i) => { const b = h[(i + 1) % 4]; vlak([a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]); });
    const kant = Math.sign(z - oog[2]);
    uit.push(0, 0, kant, -kant * z - half);
  }
  return { v: Float64Array.from(uit), m };
}
export const NIETS = { v: [], m: [] };
/** Ligt de bol helemaal achter een van de dekkers, of achter een muur zonder dat er een opening voor zit? */
export function bedekt({ v: d, m }, x, y, z, r) {
  for (let i = 0; i < m.length; i++) {
    const w = m[i], as = w.as, D = (as === 0 ? x : as === 1 ? y : z) * w.kant - w.begin;      // hoe ver voorbij het oog, haaks op de muur
    if (D - r < w.tot) continue;
    // de bol, vanuit het oog op de muur geprojecteerd
    const a = (as === 0 ? z : x) - w.eu, b = (as === 1 ? z : y) - w.ev, q = D * D - r * r, k = w.h / q;
    let s = r * Math.sqrt(a * a + q), van = k * (a * D - s), tot = k * (a * D + s);
    const u0 = w.eu + van - Math.abs(van) * w.schuin, u1 = w.eu + tot + Math.abs(tot) * w.schuin;      // waar in de dikte van de muur het raam zit telt niet
    if (u0 < w.u0 || u1 > w.u1) continue;
    s = r * Math.sqrt(b * b + q);
    van = k * (b * D - s); tot = k * (b * D + s);
    const v0 = w.ev + van - Math.abs(van) * w.schuin, v1 = w.ev + tot + Math.abs(tot) * w.schuin;
    if (v0 < w.v0 || v1 > w.v1) continue;
    const g = w.gaten;
    let o = 0;
    while (o < g.length && (u1 < g[o] || u0 > g[o + 1] || v1 < g[o + 2] || v0 > g[o + 3])) o += 4;
    if (o === g.length) return true;
  }
  for (let q = 0; q < d.length; q += 20) {
    let k = q;
    while (k < q + 20 && d[k] * x + d[k + 1] * y + d[k + 2] * z + d[k + 3] >= r) k += 4;
    if (k === q + 20) return true;
  }
  return false;
}
