// Klopt de rekenmethode zelf? Een lege doos met bekende maten en stoffen gaat door hetzelfde programma als het station (klank.metal) en wordt vergeleken met
// drie dingen die er los van staan:
//   - de vrije weg: gemiddeld 4V/S meter tussen twee kaatsen (volgt uit meetkunde alleen);
//   - Eyring: de nagalmtijd in een ruimte waar het geluid overal vandaan komt. Staat hij vol spullen, dan tellen die gewoon mee als wand;
//   - spiegelbronnen: de exacte oplossing voor een doos met vlakke, spiegelende wanden (Allen en Berkley 1979), ook als een wand veel opneemt.
//
//   node toets_doos.mjs <werkmap>
import { rmSync } from 'node:fs';
import { join } from 'node:path';
import { verval } from './verval.mjs';
import { videokaart } from './videokaart.mjs';

const WERK = process.argv[2];
if (!WERK) throw new Error('geef een werkmap op');
const C = 340.4;

/** Alle spiegelbronnen tot een afstand: sterkte per tijdvak, zonder het rechtstreekse geluid. */
function spiegelbronnen([bx, by, bz], bron, oor, alfa, tijd, bak) {
  const ver = tijd * C, uit = new Float64Array(Math.round(tijd / bak)), r = alfa.map((a) => 1 - a), N = [bx, by, bz].map((l) => Math.ceil(ver / (2 * l)) + 1);
  const as = (k, l, lang) => { const d = []; for (let m = -N[k]; m <= N[k]; m++) for (const p of [0, 1]) d.push([(1 - 2 * p) * bron[k] + 2 * m * lang - oor[k], r[2 * k] ** Math.abs(m - p) * r[2 * k + 1] ** Math.abs(m), m === 0 && p === 0]); return d; };
  const X = as(0, 0, bx), Y = as(1, 0, by), Z = as(2, 0, bz);
  for (const [x, a, i] of X) for (const [y, b, j] of Y) { const q = x * x + y * y; if (q > ver * ver) continue; for (const [z, d, k] of Z) { const w = Math.sqrt(q + z * z); if (w >= ver || (i && j && k)) continue; uit[(w / C / bak) | 0] += (a * b * d) / (4 * Math.PI * w * w); } }
  return uit;
}
const eyring = ([x, y, z], alfa, [vol, op] = [0, 0]) => { const A = [y * z, y * z, x * z, x * z, x * y, x * y], S = A.reduce((a, b) => a + b, 0), a = A.reduce((s, q, i) => s + q * alfa[i], 0) / S; return (24 * Math.log(10) * x * y * z) / (C * (vol * op * x * y * z - S * Math.log(1 - a))); };
const pct = (a, b) => `${((a / b - 1) * 100).toFixed(1).padStart(5)}%`;

let fout = 0, nr = 0;
const eis = (naam, ok) => { if (!ok) { fout++; console.log(`      TE VER: ${naam}`); } };
console.log('doos (m)          opname per wand                strooit | vrije weg  4V/S         | nagalm  tegen                       | vroeg (eerste 10 dB)        | sterkte');
// maten in hele meters: de zonekaart heeft blokjes van een halve meter, en zo passen ze precies
// ruit: de wanden laten ook iets door, zoals glas. Dat moet voor binnen niets uitmaken. vol: [m2 spullen per m3, hoeveel die opnemen]
for (const [maat, alfa, strooi, ruit, vol] of [
  [[11, 8, 9], [.1, .1, .1, .1, .1, .1], 1], [[11, 8, 9], [.1, .1, .1, .1, .1, .1], 0.3], [[12, 8, 10], [.03, .03, .03, .03, .03, .03], 0.3], [[21, 3, 4], [.05, .05, .05, .05, .05, .05], 0.5],
  [[11, 8, 9], [.1, .1, .1, .1, .1, .1], 1, true], [[17, 4, 6], [.05, .05, .05, .05, .05, .05], 0, true], [[12, 8, 10], [.03, .03, .03, .03, .03, .03], 0.3, false, [0.5, 0.1]],
  [[11, 8, 9], [.1, .1, .1, .1, .1, .1], 0], [[11, 8, 9], [.05, .05, .4, .05, .05, .05], 0], [[17, 4, 6], [.05, .05, .02, .3, .05, .05], 0], [[29, 14, 15], [.05, .04, .03, .05, .04, .06], 0]]) {
  const [x, y, z] = maat, pos = [], naam = `doos${nr++}`;
  for (const a of [0, x]) for (const b of [0, y]) for (const c of [0, z]) pos.push(a, b, c);
  const vlak = [[0, 1, 3, 2], [4, 6, 7, 5], [0, 4, 5, 1], [2, 3, 7, 6], [0, 2, 6, 4], [1, 5, 7, 3]];
  const groepen = vlak.map((v, i) => ({ pos: Float32Array.from(pos), idx: Uint32Array.from([v[0], v[1], v[2], v[0], v[2], v[3]]), stof: i, op: [0, 0, 0] }));
  const instellingen = { stof: Object.fromEntries(alfa.map((a, i) => [`w${i}`, { neemt_op: new Array(7).fill(a), strooit: strooi, ...(ruit ? { houdt_tegen_db: new Array(7).fill(20) } : {}) }]).concat(vol ? [['spul', { neemt_op: new Array(7).fill(vol[1]), strooit: 0.3 }]] : [])), inrichting: vol ? { spul: { dozen: [[[0, 0, 0], maat]], stof: 'spul', m2_per_m3: vol[0] } } : {}, lucht: { snelheid_m_s: C, demping_db_per_km: new Array(7).fill(0) }, banden: { hz: [125, 250, 500, 1000, 2000, 4000, 8000] } };
  rmSync(join(WERK, `${naam}.bin`), { force: true });
  const kaart = videokaart(WERK, instellingen, () => groepen, { naam, stil: true }), N = maat.map((m) => m * 2);
  const oor = [0.37, 0.41, 0.31].map((f, i) => f * maat[i]), bron = [0.63, 0.24, 0.55].map((f, i) => f * maat[i]), Te = eyring(maat, alfa, vol), tijd = Math.min(6, Math.max(1, Math.round(Te * 40) / 50));
  const r = kaart.plekken([{ p: oor, zone: 0, bron }], { zones: new Uint8Array(N[0] * N[1] * N[2]), N, van: [0, 0, 0], cel: 0.5, inhoud: [x * y * z] }, { stralen: 32768, tijd, schoon: 1, golf: false, bolstraal: 0.8 }).plek(0);
  const v = verval(r.rij(3)), vier = (4 * x * y * z) / (2 * (x * y + x * z + y * z) + (vol ? vol[0] * x * y * z : 0)), weg = r.meters / r.kaatsen;
  let goed = Te, wie = 'Eyring         ', rest = '';
  if (!strooi) {
    const s = verval(spiegelbronnen(maat, bron, oor, alfa, tijd, 0.02)); goed = s.nagalm; wie = 'spiegelbronnen ';
    rest = `${v.vroeg.toFixed(2)} s om ${s.vroeg.toFixed(2)} s ${pct(v.vroeg, s.vroeg)} | ${v.sterkte.toFixed(1)} om ${s.sterkte.toFixed(1)} dB`;
    eis('vroeg', Math.abs(v.vroeg / s.vroeg - 1) < 0.05); eis('sterkte', Math.abs(v.sterkte - s.sterkte) < 0.5);
  }
  console.log(`${maat.join(' x ').padEnd(16)}  ${alfa.map((a) => a.toFixed(2)).join(' ')}  ${strooi.toFixed(1)}     | ${weg.toFixed(2).padStart(5)} m ${vier.toFixed(2).padStart(5)} m ${pct(weg, vier)} | ${v.nagalm.toFixed(2)} s  ${wie}${goed.toFixed(2)} s ${pct(v.nagalm, goed)} | ${rest}${ruit ? ' (laat door)' : r.weg ? ` (${(r.weg * 100).toFixed(3)}% weggelekt)` : ''}`);
  if (strooi) eis('vrije weg', Math.abs(weg / vier - 1) < 0.05);          // tussen gladde wanden blijven op den duur vooral stralen met een lange weg over
  eis('nagalm', Math.abs(v.nagalm / goed - 1) < 0.05); if (!ruit) eis('lek', r.weg < 5e-3);
}
console.log(fout ? `${fout} te ver` : 'alles binnen 5%');
process.exitCode = fout ? 1 : 0;
