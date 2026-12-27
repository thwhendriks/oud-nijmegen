// Hoe sterft een geluid weg? Voor het gereedschap: de kijker krijgt de uitkomst in galm.bin.
/** Uit de geluidssterkte per tijdvak (zonder het geluid zelf): de nagalmtijd over het stuk van -5 tot -25 dB, de vroege nagalm over de eerste
 *  10 dB, en hoe sterk alles bij elkaar is ten opzichte van de bron op 1 m (dB). Wat na het laatste tijdvak komt wordt doorgetrokken. */
export function verval(rij, bak = 0.02) {
  const n = rij.length, S = new Float64Array(n + 1);
  let top = 0;
  for (let i = 1; i < n; i++) if (rij[i] > rij[top]) top = i;
  // de helling van het laatste stuk: een rechte lijn door de sterkte in dB, met de vakken per vijf bij elkaar tegen het toeval
  const groep = [];
  for (let i = Math.max(top, Math.floor(n * 0.35)); i + 5 <= n; i += 5) { let s = 0; for (let k = 0; k < 5; k++) s += rij[i + k]; if (s > 0) groep.push([(i + 2.5) * bak, Math.log(s / 5)]); }
  let k = 0, eind = 0;
  if (groep.length >= 3) { const [h, b] = lijn(groep); k = Math.max(0.3, -h); eind = Math.exp(b - k * n * bak) / k / bak; }
  S[n] = eind;
  for (let i = n - 1; i >= 0; i--) S[i] = S[i + 1] + rij[i];
  if (!(S[0] > 0)) return { nagalm: 0, vroeg: 0, sterkte: -Infinity, laat: -Infinity };
  const db = (i) => 10 * Math.log10((i <= n ? S[i] : eind * Math.exp(-k * (i - n) * bak)) / S[0]);
  const helling = (van, tot) => { const p = []; for (let i = 0; i < 4000; i++) { const d = db(i); if (d < tot || !Number.isFinite(d)) break; if (d <= van) p.push([i * bak, d]); } return p.length > 2 ? -60 / lijn(p)[0] : 0; };
  let i0 = 0; while (i0 < n && !rij[i0]) i0++;
  return { nagalm: helling(-5, -25), vroeg: helling(-0.001, -10), sterkte: 10 * Math.log10(S[0] * 4 * Math.PI), laat: 10 * Math.log10(S[Math.min(n, Math.round(0.08 / bak))] * 4 * Math.PI) };
}
function lijn(p) { let a = 0, b = 0, aa = 0, ab = 0; for (const [x, y] of p) { a += x; b += y; aa += x * x; ab += x * y; } const h = (p.length * ab - a * b) / (p.length * aa - a * a); return [h, (b - h * a) / p.length]; }
