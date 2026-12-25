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
/** Perspectief zonder verre grens, met omgekeerde diepte: 1 vlakbij, 0 oneindig ver. Zo blijft de diepte ook ver weg nauwkeurig. */
export function perspectief(fov, verhouding, dichtbij) {
  const f = 1 / Math.tan(rad(fov) / 2);
  return Float64Array.of(f / verhouding, 0, 0, 0, 0, f, 0, 0, 0, 0, 0, -1, 0, 0, dichtbij, 0);
}
/** Van de wereld naar de camera, die eerst om de verticale as draait en dan omhoog of omlaag kijkt. */
export function kijk(pos, yaw, pitch) {
  const cy = Math.cos(yaw), sy = Math.sin(yaw), cp = Math.cos(pitch), sp = Math.sin(pitch);
  const x = [cy, 0, -sy], y = [sy * sp, cp, cy * sp], z = [sy * cp, -sp, cy * cp];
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
