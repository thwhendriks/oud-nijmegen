// Klopt wat de kijker van het station hoort? Legt web/volledig/ruimte.js, met galm.bin en klank.bin, naast het volledige model.
//
//   node toets_station.mjs <werkmap> galm [zaad]   op vaste en willekeurige plekken: gemengd uit de plekken eromheen, tegen een nieuwe berekening op de plek zelf.
//                                                  De vijf vaste plekken zijn elk het gemiddelde van negen punten, op 1 m van elkaar: onder de kap scheelt de galm
//                                                  van stap tot stap een paar dB, en ook in het echt meet je een ruimte op een aantal punten (ISO 3382)
//   node toets_station.mjs <werkmap> zicht [zaad]  ziet de kijker door dichte muren, of juist niet door open deuren? En komt er door een ruit of deur evenveel
//                                                  geluid als in het volledige model, en heen evenveel als terug?
//   node toets_station.mjs <werkmap> bron [zaad]   hoe sterk is de galm van een bron ergens anders, tegen een berekening met die bron
//   node toets_station.mjs <werkmap> deur          hetzelfde, maar dan in de hal bij de twee open deuren, met bronnen buiten
//
// De werkmap is die van galm.mjs. THREE_UIT en THREE_DELEN zoals daar. De nieuwe berekeningen hangen niet van de kijker af en blijven in de werkmap staan: na een
// verandering in ruimte.js of in galm.mjs kost een toets alleen nog de vergelijking. Een ander zaad geeft andere willekeurige plekken.
import { join } from 'node:path';
import { REKEN, TIJDEN, bereidVoor, stukken, uitgepakt, vloeren } from './galm.mjs';
import { maakGalm, maakRuimte, nagalmtijd } from '../../web/volledig/ruimte.js';

// 1,62 m boven de vloer, net als het oog van de kijker
export const VAST = { hal: [0, 2.26, -7], wachtkamer: [-53, 2.26, -7], tunnel: [2, -2, -32.5], kap: [10, 2.2, -22], middenperron: [10, 2.1, -36] };
const [, , WERK, WAT = 'galm', ZAAD = '7'] = process.argv;
const P = bereidVoor(WERK), { kaart, DELEN, grondstof, I } = P, klank = uitgepakt(join(DELEN, 'klank.bin')), R = maakRuimte(klank), G = maakGalm(uitgepakt(join(DELEN, 'galm.bin')), R), live = I.banden.live;
const LEEG = { zones: new Uint8Array([255]), N: [1, 1, 1], van: [0, 0, 0], cel: 1, inhoud: [1] };       // de toetsen vragen niet naar andere zones
let zaad = +ZAAD;
const kans = () => { zaad = (Math.imul(zaad, 1664525) + 1013904223) >>> 0; return zaad / 4294967296; };
const dB = (x) => 10 * Math.log10(Math.max(x, 1e-12)), rond = (x, n = 0, l = 5) => x.toFixed(n).padStart(l);
const verdeling = (a) => { const s = a.map(Math.abs).sort((x, y) => x - y), q = (f) => s[Math.min(s.length - 1, Math.floor(f * s.length))]; return `midden ${q(0.5).toFixed(1)}, 90% binnen ${q(0.9).toFixed(1)}, hoogste ${q(1).toFixed(1)}, gemiddeld verschil ${(a.reduce((x, y) => x + y, 0) / a.length).toFixed(1)}`; };
/** Willekeurige plekken waar je kunt staan: rondom minstens 40 cm vrij, en niet in een kast of een muur. */
function losse(n) {
  const V = vloeren(uitgepakt(join(DELEN, 'botsen.bin'))), uit = [], mogelijk = [];
  while (mogelijk.length < n * 5) { const p = V[Math.floor(kans() * V.length)]; mogelijk.push([p[0] + (kans() - 0.5) * 1.2, p[1], p[2] + (kans() - 0.5) * 1.2]); }
  // in het volledige model: niets binnen 40 cm, op heuphoogte en op oorhoogte
  const S = new Float32Array(mogelijk.length * 24 * 8);
  mogelijk.forEach(([x, y, z], i) => { for (let k = 0; k < 24; k++) { const h = (k % 12) * 0.5236; S.set([x, y - (k < 12 ? 0 : 0.6), z, 0.4, Math.cos(h), 0, Math.sin(h), 0], (i * 24 + k) * 8); } });
  const r = kaart.raak(S);
  for (let i = 0; i < mogelijk.length && uit.length < n; i++) { let vrij = true; for (let k = 0; k < 24; k++) if (r.t(i * 24 + k) >= 0) vrij = false; if (vrij) uit.push(mogelijk[i]); }
  if (uit.length < n) throw new Error(`maar ${uit.length} van de ${n} plekken gevonden`);
  return uit;
}
const som = (a) => a.reduce((x, y) => x + y, 0), pct = (a, b) => (a / b - 1) * 100;

if (WAT === 'galm') {
  const punten = ([x, y, z]) => [-1, 0, 1].flatMap((a) => [-1, 0, 1].map((b) => [x + a, y, z + b])), RONDES = 6, n = TIJDEN.length - 1;
  const groepen = [...Object.entries(VAST).map(([naam, p]) => [naam, punten(p)]), ...losse(60).map((p, i) => [`los ${i + 1}`, [p]])], alle = groepen.flatMap(([, P]) => P);
  // de late galm gemeten in een bol van 1,5 m om het oor: klein genoeg om over die ene plek te gaan
  const r = kaart.plekken(alle.map((p) => ({ p, zone: 0, bol: 1.5 })), LEEG, { ...REKEN, grondstof, zaad: 9, rondes: RONDES }), V = { nagalm: [], vroeg: [], sterkte: [], ruisT: [], ruisS: [], eerst: [] };
  const T = (E) => nagalmtijd(E, TIJDEN), vroeg = (E) => nagalmtijd(E, TIJDEN, 0, 10), sterk = (E) => dB(som([...E]));
  console.log('kijker om nieuw                  nagalm (s) 125-250 | 500-2000 | 4000-8000 Hz                eerste 10 dB        sterkte (dB)         eerste spiegeling (dB)');
  let k = 0;
  for (const [naam, P] of groepen) {
    // per toonhoogte de energie in elk stuk, gemiddeld over de punten: volgens de kijker, en nieuw uitgerekend in twee losse helften
    const ons = live.map(() => new Float64Array(n)), ref = live.map(() => [new Float64Array(n), new Float64Array(n)]); let e = 0, eigen = 0;
    for (const p of P) {
      const h = G.hier(G.bij(p)), i = k++;
      live.forEach((l, b) => { for (let q = 0; q < n; q++) ons[b][q] += 10 ** (h.verloop[q * 3 + b] / 10) / P.length; for (let q = 0; q < RONDES; q++) stukken(r.ronde(i, q), l, r).forEach((x, j) => { ref[b][q & 1][j] += (x * 4 * Math.PI * 2) / RONDES / P.length; }); });
      for (const o of live[1]) for (let v = 0; v < r.vakV; v++) for (let q = 0; q < RONDES; q++) e += (r.ronde(i, q).eerst(o, v) * 4 * Math.PI) / live[1].length / RONDES / P.length;
      eigen += som(G.vlakken(p, 14).map((v) => v.terug[1] / (2 * v.afstand) ** 2)) / P.length;
    }
    const nieuw = ref.map(([a, b]) => a.map((x, q) => (x + b[q]) / 2)), Tn = T(nieuw[1]), En = vroeg(nieuw[1]), Sn = sterk(nieuw[1]), To = T(ons[1]), Eo = vroeg(ons[1]), So = sterk(ons[1]);
    const hoor = Sn > -9 && En > 0.2;               // galmt het hier? Buiten is er alleen een zwakke echo, dan zegt een nagalmtijd niets
    if (P.length === 1) { if (hoor) { V.nagalm.push(pct(To, Tn)); V.vroeg.push(pct(Eo, En)); V.ruisT.push(pct(T(ref[1][0]), T(ref[1][1]))); } if (Sn > -30) { V.sterkte.push(So - Sn); V.ruisS.push(sterk(ref[1][0]) - sterk(ref[1][1])); } if (dB(e) > -20) V.eerst.push(dB(eigen) - dB(e)); }
    else if (Math.abs(pct(To, Tn)) > 10 || Math.abs(pct(Eo, En)) > 15 || Math.abs(So - Sn) > 1.5) V.mis = [...(V.mis || []), naam];
    const p = P[P.length >> 1];
    console.log(`${naam.padEnd(13)}${p.map((x) => x.toFixed(1).padStart(6)).join('')}  ${live.map((_, b) => `${T(ons[b]).toFixed(2)} om ${T(nieuw[b]).toFixed(2)}`).join(' | ')} ${rond(pct(To, Tn))}%   ${Eo.toFixed(2)} om ${En.toFixed(2)} ${rond(pct(Eo, En))}%   ${rond(So, 1)} om ${rond(Sn, 1)}  ${rond(So - Sn, 1)}   ${rond(dB(eigen), 1)} om ${rond(dB(e), 1)}${hoor ? '' : '  (galmt niet)'}`);
  }
  console.log(`losse plekken. nagalm (%): ${verdeling(V.nagalm)}; twee berekeningen onderling: ${verdeling(V.ruisT)}\neerste 10 dB (%): ${verdeling(V.vroeg)}\nsterkte boven -30 dB (dB): ${verdeling(V.sterkte)}; onderling: ${verdeling(V.ruisS)}\neerste spiegeling (dB): ${verdeling(V.eerst)}\n${V.mis ? `TE VER: ${V.mis.join(', ')}` : 'de vaste plekken zitten binnen de grenzen: 10% nagalm, 15% in de eerste 10 dB, 1,5 dB sterkte'}`);
}

if (WAT === 'zicht') {
  // lijnen tussen twee willekeurige plekken, in het volledige model en in het rooster van de kijker
  const A = losse(700), paren = [];
  for (let k = 0; paren.length < 60000 && k < 3e6; k++) { const a = A[Math.floor(kans() * A.length)], q = A[Math.floor(kans() * A.length)], b = [q[0], q[1] + (kans() - 0.4) * 2.5, q[2]], d = Math.hypot(...a.map((x, i) => b[i] - x)); if (d > 1.5 && d < 35) paren.push([a, b, d]); }
  const af = new Float32Array(paren.length), soort = new Uint8Array(paren.length).fill(2), door = new Float32Array(paren.length).fill(1), wand = new Float32Array(paren.length).fill(-9), doek = new Uint8Array(paren.length), eerst = new Float32Array(paren.length).fill(1e9);
  let bezig = paren.map((_, i) => i);
  const laat = Object.values(I.stof).map((s) => !!s.houdt_tegen_db), hangt = Object.values(I.stof).map((s) => (s.hangt_los ? 1 : 0)), tegen = Object.values(I.stof).map((s) => (s.houdt_tegen_db ? 10 ** (-live[1].reduce((a, b) => a + s.houdt_tegen_db[b], 0) / live[1].length / 10) : 0));
  for (let ronde = 0; ronde < 24 && bezig.length; ronde++) {
    const S = new Float32Array(bezig.length * 8);
    bezig.forEach((i, k) => { const [a, b, d] = paren[i], r = a.map((x, q) => (b[q] - x) / d); S.set([...a.map((x, q) => x + r[q] * af[i]), Math.max(1e-3, d - af[i] - 0.25), ...r, 0], k * 8); });
    const r = kaart.raak(S);
    bezig = bezig.filter((i, k) => { if (r.t(k) < 0) return false; const s = r.stof(k); if (!laat[s]) { soort[i] = 0; return false; }
      // de andere kant van dezelfde ruit of deur telt niet nog eens; een gordijn ervoor wel. Zo gaat het ook in klank.metal
      soort[i] = 1; af[i] += r.t(k) + 1e-3; eerst[i] = Math.min(eerst[i], af[i]); if (af[i] > wand[i] || doek[i] !== hangt[s]) { door[i] *= tegen[s]; wand[i] = af[i] + 0.8; doek[i] = hangt[s]; } return paren[i][2] - af[i] > 0.25; });
  }
  const tel = [[0, 0, 0], [0, 0, 0], [0, 0, 0]], fout = [];
  const ruit = [], om = [], half = R.B >> 1;
  paren.forEach(([a, b, d], i) => {
    const k = R.recht(...a, ...b), heen = R.door[half]; tel[soort[i]][k]++; if (k !== soort[i]) fout.push([soort[i], k, a, b]);
    if (k !== 1 || eerst[i] < 3 || d - af[i] < 3) return;                             // vlak voor je neus gaat een deur of ruit half open: dat hoort zo
    if (soort[i] === 1) ruit.push(dB(heen) - dB(door[i]));
    if (R.recht(...b, ...a) === 1) om.push(dB(heen) - dB(R.door[half]));
  });
  const naam = ['dicht', 'door glas of deur', 'vrij'];
  console.log(`${paren.length} lijnen.  in het echt:           kijker: ${naam.join(' | ')}`);
  tel.forEach((t, i) => console.log(`${naam[i].padStart(35)}  ${t.map((x) => `${String(x).padStart(6)} (${((x / t.reduce((p, q) => p + q, 0)) * 100).toFixed(2)}%)`).join('  ')}`));
  console.log(`door een ruit, deur of gordijn (dB): ${verdeling(ruit)}, over ${ruit.length} lijnen\nheen tegen terug (dB): ${verdeling(om)}, over ${om.length} lijnen`);
  const op90 = (a) => a.map(Math.abs).sort((x, y) => x - y)[Math.floor(0.9 * a.length)];
  if (op90(ruit) > 4 || op90(om) > 1) { console.log('TE VER: door een ruit hoort 90% binnen 4 dB te zitten, en heen tegen terug binnen 1 dB'); process.exitCode = 1; }
  for (const [a, b] of [[0, 2], [2, 0], [0, 1], [1, 0]]) { const l = fout.filter((f) => f[0] === a && f[1] === b); if (l.length) console.log(`${naam[a]} -> ${naam[b]}: ${l.slice(0, 5).map((f) => `${f[2].map((x) => x.toFixed(1))} naar ${f[3].map((x) => x.toFixed(1))}`).join('; ')}`); }
}

if (WAT === 'bron' || WAT === 'deur') {
  const A = losse(400), paren = [];
  // langs de deuren, van 0,8 tot 6 m naar binnen, en buiten op het plein, onder de luifel en hoog in de lucht
  if (WAT === 'deur') for (const [x, z] of [[-13.4, -0.8], [-10.1, -0.8], [-13.4, -1.7], [-12, -1.7], [-10.1, -1.7], [-8, -1.7], [-13.4, -3], [-10.1, -3], [-12, -6], [-8, -6]])
    for (const q of [[-10.1, 1.7, 6], [-13, 1.2, 14], [4, 1.7, 9], [-19, 1.7, 26], [-8.5, 5.9, 40], [-10, 8, 26]]) paren.push([[x, 2.26, z], q, Math.hypot(q[0] - x, q[1] - 2.26, q[2] - z)]);
  else for (let k = 0; paren.length < 160 && k < 1e5; k++) { const a = A[Math.floor(kans() * A.length)], q = A[Math.floor(kans() * A.length)], d = Math.hypot(...a.map((x, i) => q[i] - x)), ver = paren.length % 2 ? 12 : 45; if (d > (paren.length % 2 ? 3 : 12) && d < ver) paren.push([a, q, d]); }
  const b = paren.map(([p]) => G.bij(p)), r = kaart.plekken(paren.map(([p, bron]) => ({ p, bron, zone: 0 })), LEEG, { ...REKEN, stralen: 32768, grondstof, zaad: 11, vakV: 200, bakV: 0.02, tijd: 6, tot: 4 }), V = { dicht: [], om: [] };
  console.log('oor -> bron                                               afstand  hoe        sterkte (dB t.o.v. 1 m, 500-2000 Hz): kijker om nieuw');
  paren.forEach(([p, q, d], i) => {
    const L = b[i], h = G.hier(L); G.wegen(L);
    const u = G.bron(p, q, h, G.bij(q), G.onder(p)), D = r.plek(i);
    let e = 0; for (const k of live[1]) for (let v = 0; v < 200; v++) e += (D.strooi(k, v) + D.spiegel(k, v) + D.eerst(k, v)) / live[1].length;
    // in zicht telt alles bij elkaar: rechtstreeks, via de vloer en als galm. Uit zicht alleen de galm, want om een hoek buigen doet de berekening niet
    const zicht = u.soort === 2, nieuw = dB(e * 4 * Math.PI + (zicht ? 1 / d ** 2 : 0)), ons = dB(u.galm[1] + (zicht ? u.sterkte[1] / d ** 2 : 0));
    if (nieuw > -40) (zicht ? V.dicht : V.om).push(ons - nieuw);
    if (i < 40 || WAT === 'deur') console.log(`${p.map((x) => x.toFixed(1).padStart(6)).join('')} -> ${q.map((x) => x.toFixed(1).padStart(6)).join('')}  ${rond(d, 1)} m  ${['alleen galm', 'door glas', 'vrij', 'om de hoek', 'ver'][u.soort].padEnd(11)} ${rond(ons, 1)} om ${rond(nieuw, 1)}  ${rond(ons - nieuw, 1)}`);
  });
  console.log(`bron in zicht (dB): ${verdeling(V.dicht)}\nbron uit zicht (dB): ${verdeling(V.om)}`);
}
