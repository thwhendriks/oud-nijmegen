// Rent, springt en bukt duizenden keren door de botsingen van het echte model, zonder videokaart.
//   node gereedschap/springproef.mjs <map met delen> [aantal ritten] [map met een andere lopen.js, om het gewone lopen mee te vergelijken] [deel]
// deel: lopen, toetsen, hoogte, randen, 30, 60 of 120 (beelden per seconde). Zonder deel gaan ze na elkaar; los kun je ze tegelijk draaien.
// Stopt met een fout als iemand door een muur gaat, zonder vloer eindigt of vast komt te zitten, als de sprong niet overal even hoog is, of als het
// gewone lopen anders gaat dan in de andere versie.
import { readFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { inflateRawSync } from 'node:zlib';

const hoort = {}; globalThis.addEventListener = (soort, f) => { hoort[soort] = f; };         // de laatste Loper die er bijkomt
const [DELEN, ritten = '3000', ANDER, DEEL] = process.argv.slice(2), inhoud = JSON.parse(readFileSync(join(DELEN, 'inhoud.json'), 'utf8')), bots = inflateRawSync(readFileSync(join(DELEN, 'botsen.bin')));
const el = { addEventListener() {}, getBoundingClientRect: () => ({ left: 0, top: 0, width: 1, height: 1 }) };
const maak = (m) => { const vloer = new m.Vloer(bots.buffer.slice(bots.byteOffset, bots.byteOffset + bots.length), inhoud); return new m.Loper({ el, vloer, hal: inhoud.hal, plekOp: async () => null }); };
const nieuw = await import('../web/volledig/lopen.js'), { OOG, standpunten } = nieuw, L = maak(nieuw), V = L.vloer;
const doe = (deel) => !DEEL || DEEL === String(deel);
let zaad = 11, fout = 0;
const kans = () => (zaad = (zaad * 1103515245 + 12345) & 0x7fffffff) / 0x7fffffff;
const f = (p) => p.map((x) => x.toFixed(2)).join(' '), eis = (goed, tekst) => { console.log(`${goed ? 'goed' : 'FOUT'}  ${tekst}`); if (!goed) fout++; };
// net als in de kijker telt een kier van 30 cm niet als gat (grond), ook niet aan de rand van de wereld
const vloerOnder = (p) => L.grond(p), staat = (l) => !l.lucht && !l.klim && !l.vlucht && !l.liep;
const zet = (l, p, yaw = 0) => { l.zet({ oog: p, yaw, pitch: 0, fov: 55 }); l.toetsen.clear(); };
const druk = (l) => { l.toetsen.add(' '); l.vroeg = 0.12; };
/** Laat iedereen los en wacht tot hij stilstaat. */
function rust(l, dt, bij = () => {}) { l.toetsen.clear(); let n = 0; do { l.stap(dt); bij(); } while ((!staat(l) || n < 3) && ++n < 6 / dt); return staat(l); }

// waar je lopend komt vanaf de standpunten, stap voor stap van een meter
const plekken = [], geweest = new Set(), vak = ([x, y, z]) => [x, z, y - OOG].map(Math.round).join();
const bij = (x, z, oog) => { const h = V.hoogte(x, z, oog - 0.6), p = [x, h + OOG, z]; if (h < -1e8 || geweest.has(vak(p)) || Math.abs(x) > 130 || z < -75 || z > 125) return; geweest.add(vak(p)); plekken.push(p); };
for (const p of standpunten(inhoud.hal)) if (p.pos[2] < 10) bij(p.oog[0], p.oog[2], p.oog[1]);
const KANT = [[1, 0], [-1, 0], [0, 1], [0, -1]];
for (let i = 0; i < plekken.length; i++) for (const [dx, dz] of KANT) { const [x, y, z] = plekken[i]; if (V.muurAfstand([x, y - OOG + 0.55, z], [dx, 0, dz], 1.35) === Infinity) bij(x + dx, z + dz, y); }
const start = plekken.map((p) => V.vrij(p, p)).filter(Boolean);
console.log(`${start.length} beginplekken`);

// ---- 1. gewoon lopen gaat precies als eerst
if (ANDER && doe('lopen')) {
  const O = maak(await import(resolve(ANDER, 'lopen.js')));
  let verst = 0;
  for (let n = 0; n < 1500; n++) {
    const p = start[Math.floor(kans() * start.length)], yaw = kans() * 6.28;
    zet(L, p, yaw); zet(O, p, yaw);
    for (let k = 0; k < 6; k++) {
      const T = ['w', 'a', 's', 'd', 'q', 'e', 'ArrowUp', 'ArrowLeft'].filter(() => kans() < 0.25), duur = 5 + kans() * 50;
      for (const l of [L, O]) { l.toetsen.clear(); T.forEach((t) => l.toetsen.add(t)); }
      for (let i = 0; i < duur; i++) { L.stap(1 / 60); O.stap(1 / 60); verst = Math.max(verst, Math.hypot(...L.pos.map((x, j) => x - O.pos[j])), Math.abs(L.yaw - O.yaw)); }
    }
  }
  eis(verst === 0, `gewoon lopen als in de andere versie: 1500 wandelingen, grootste verschil ${verst}`);
}

// ---- 1b. de toetsen zelf, en van het ene in het andere: nergens een sprong in beeld
if (doe('toetsen')) {
  const K = maak(nieuw), P = standpunten(inhoud.hal), lijf = {}, knop = { tagName: 'BUTTON' };
  globalThis.document = { activeElement: lijf, body: lijf };
  let tegen = 0; const toets = (soort, code, key, meer = {}) => { tegen = 0; hoort[soort]({ code, key, preventDefault() { tegen++; }, ...meer }); };
  const t = (hz, n, elk = () => {}) => { for (let i = 0; i < n; i++) { K.stap(1 / hz); elk(); } }, sta = (p = P[0].oog) => { zet(K, p); t(60, 30); };
  sta(); toets('keydown', 'KeyW', 'z'); eis(K.toetsen.has('w'), 'de toets op de plek van de W loopt ook op een Frans toetsenbord');
  toets('keydown', 'ShiftLeft', 'Shift'); toets('keyup', 'KeyW', 'Z'); toets('keyup', 'ShiftLeft', 'Shift'); eis(!K.toetsen.size, 'met Shift ingedrukt blijft er geen letter hangen');
  toets('keydown', 'KeyW', 'w'); toets('keyup', 'MetaLeft', 'Meta'); eis(!K.toetsen.size, 'na Cmd blijft er geen toets hangen');
  toets('keydown', 'KeyW', 'w', { ctrlKey: true }); eis(!K.toetsen.size && !tegen, 'Ctrl+W blijft van de browser');
  sta(); document.activeElement = knop; toets('keydown', 'Space', ' '); K.stap(1 / 60); eis(!K.lucht && !tegen, 'spatie op een knop drukt op die knop'); document.activeElement = lijf;
  sta(); toets('keydown', 'ShiftLeft', 'Shift'); eis(!K.stap(1 / 60), 'Shift alleen laat het beeld met rust');
  // kort en lang drukken, en net te vroeg
  const top = (n) => { sta(); const y = K.pos[1]; let h = 0; toets('keydown', 'Space', ' '); t(60, n); toets('keyup', 'Space', ' '); t(60, 60, () => { h = Math.max(h, K.pos[1] - y); }); return h; };
  const kort = top(3), lang = top(40); eis(kort > 0.2 && kort < 0.6, `kort op spatie drukken geeft een lagere sprong: ${kort.toFixed(2)} m`);
  sta(); let af = 0, was = false; toets('keydown', 'Space', ' '); for (let i = 0; i < 90; i++) { if (i === 34) { toets('keyup', 'Space', ' '); toets('keydown', 'Space', ' '); } K.stap(1 / 60); if (K.lucht && !was) af++; was = K.lucht; } eis(af === 2, 'vlak voor het landen op spatie drukken geeft meteen een nieuwe sprong');
  sta(); toets('keydown', 'Space', ' '); t(60, 90); eis(!K.lucht, 'spatie ingedrukt houden springt één keer'); toets('keyup', 'Space', ' ');
  // van alles naar een ander standpunt: het oog en de lens mogen in één beeld niet verspringen
  let oogSprong = 0, zichtSprong = 0;
  for (const [begin, n] of [[['KeyC'], 30], [['Space'], 12], [['ShiftLeft', 'KeyW'], 60], [['ShiftLeft', 'KeyW', 'Space'], 20]]) for (const doel of [P[3], P[6], P[9]]) {
    sta(); for (const c of begin) toets('keydown', c, c === 'Space' ? ' ' : c === 'ShiftLeft' ? 'Shift' : c.slice(3)); t(60, n);
    let o = K.oog, z = K.zicht; K.ga(doel);
    K.laatLos(); K.stap(1 / 60); const v = 6.4 / 60 + 0.09; oogSprong = Math.max(oogSprong, Math.hypot(...K.oog.map((x, k) => x - o[k])) - v); zichtSprong = Math.max(zichtSprong, Math.abs(K.zicht - z));
    t(60, 1500); oogSprong = Math.max(oogSprong, Math.hypot(...K.oog.map((x, k) => x - doel.oog[k])) - 0.01); K.laatLos();
  }
  eis(oogSprong <= 0 && zichtSprong < 1.5, `een cijfer tijdens springen, rennen of bukken: geen sprong in beeld (oog ${oogSprong.toFixed(3)} m te ver, lens hoogstens ${zichtSprong.toFixed(2)} graden per beeld), en je komt precies aan`);
  // spatie tijdens een vlucht en tijdens een wandeling na een tik
  sta(); K.ga(P[9]); t(60, 150); const hoog = K.pos[1]; toets('keydown', 'Space', ' '); toets('keyup', 'Space', ' '); K.stap(1 / 60); const los = !K.vlucht; t(60, 900); eis(los && hoog > 5 && staat(K) && Math.abs(K.pos[1] - OOG - K.grond(K.pos)) < 0.05, `spatie tijdens een vlucht op ${hoog.toFixed(0)} m hoogte: je daalt en staat op de grond`);
  sta(); K.wandel([K.pos[0] + 4, K.pos[1], K.pos[2]]); t(60, 30); toets('keydown', 'Space', ' '); K.stap(1 / 60); eis(!K.vlucht && K.lucht, 'spatie tijdens een wandeling: je springt');
  // minder beweging
  sta(); K.rustig = true; const y0 = K.grond(K.pos) + OOG; let laagst = 9; toets('keydown', 'ShiftLeft', 'Shift'); toets('keydown', 'KeyW', 'w'); t(60, 60); eis(K.zicht === K.fov, 'bij minder beweging wordt het beeld niet wijder'); sta(); K.rustig = true; toets('keydown', 'Space', ' '); t(60, 90, () => { laagst = Math.min(laagst, K.pos[1] - y0); }); eis(laagst > -0.01, `en veert het niet bij het landen (${laagst.toFixed(3)} m)`);
}

// ---- 2. de sprong is bij elk aantal beelden per seconde gelijk, op een vlakke plek op het plein
if (doe('hoogte')) {
const vlak = standpunten(inhoud.hal)[0].oog, sprongen = [30, 60, 120].map((hz) => {
  const uit = {};
  for (const [naam, T] of [['stil', []], ['lopend', ['w']], ['rennend', ['w', 'Shift']]]) {
    zet(L, vlak, 0); rust(L, 1 / hz);
    T.forEach((t) => L.toetsen.add(t)); for (let i = 0; i < hz; i++) L.stap(1 / hz);
    const [, voet, van] = L.pos; let top = 0, t = 0; druk(L);
    do { L.stap(1 / hz); top = Math.max(top, L.pos[1] - voet); t++; } while (L.lucht && t < 5 * hz);
    uit[naam] = [top, t / hz, Math.abs(L.pos[2] - van)];
  }
  console.log(`      ${String(hz).padStart(3)} beelden/s: ${Object.entries(uit).map(([k, [h, t, v]]) => `${k} ${h.toFixed(3)} m hoog, ${t.toFixed(2)} s, ${v.toFixed(2)} m ver`).join('; ')}`);
  return uit;
});
eis(sprongen.every((s) => Object.values(s).every(([h]) => Math.abs(h - 0.8) < 0.02)), 'overal 0,80 m hoog, op 2 cm na');
eis(Object.keys(sprongen[0]).every((k) => { const v = sprongen.map((s) => s[k][2]); return Math.max(...v) - Math.min(...v) < 0.3; }), 'overal even ver, op 30 cm na');
}

// ---- 3. grillig rennen, springen en bukken
/** Kom je hier weg? Lopend over genoeg plekken, of met een sprong over de rand van een klein stukje. Geeft de grootte van het stukje als het niet kan. */
const bekend = new Map();
function vast(p) {
  const k0 = vak(p);
  if (geweest.has(k0)) return 0;
  if (bekend.has(k0)) return bekend.get(k0);
  const rij = [p], al = new Set([k0]);
  for (let i = 0; i < rij.length && rij.length < 300; i++) for (const [dx, dz] of KANT) {
    const [x, y, z] = rij[i], h = V.hoogte(x + dx * 0.5, z + dz * 0.5, y - 0.6), q = [x + dx * 0.5, h + OOG, z + dz * 0.5];
    if (h < -1e8 || al.has(f(q)) || V.muurAfstand([x, y - OOG + 0.55, z], [dx, 0, dz], 0.85) < Infinity) continue;
    if (geweest.has(vak(q))) { bekend.set(k0, 0); return 0; }
    al.add(f(q)); rij.push(q);
  }
  let uit = rij.length >= 300 ? 0 : rij.length;
  for (let i = 0; uit && i < rij.length; i++) for (let g = 0; uit && g < 8; g++) {
    zet(L, V.vrij(rij[i], p) || rij[i], (g * Math.PI) / 4); L.toetsen.add('w');
    for (let s = 0; uit && s < 150; s++) { if (s % 45 === 8) druk(L); L.stap(1 / 60); if (!L.lucht && !L.klim && geweest.has(vak(L.pos))) uit = 0; }
  }
  bekend.set(k0, uit); return uit;
}
for (const hz of [30, 60, 120].filter(doe)) {
  const n = { 'door een muur': 0, 'geen vloer': 0, 'komt niet tot rust': 0, 'zit vast': 0 }, vb = {}, tel = { sprongen: 0, optrekken: 0 }, hoogst = { v: 0 };
  zaad = +(process.env.ZAAD || 11);
  for (let r = 0; r < +ritten; r++) {
    const p = start[Math.floor(kans() * start.length)]; zet(L, p, kans() * 6.28);
    let mis = null, was = [...L.pos];
    const kijk = () => {
      const a = was, b = [...L.pos], d = [b[0] - a[0], 0, b[2] - a[2]], ver = Math.hypot(d[0], d[2]);
      hoogst.v = Math.max(hoogst.v, ver * hz);
      if (ver > 1e-6 && !L.klim && !L.vlucht) { const e = [d[0] / ver, 0, d[2] / ver], voet = Math.max(a[1] - OOG, V.hoogte(a[0], a[2], a[1] - 0.3)); /* een opstapje, zoals een bankje, is geen muur */ const laag = [0.55, 0.75].every((q) => V.muurAfstand([a[0], voet + q, a[2]], e, ver) < ver); if (laag || V.muurAfstand(a, e, ver) < ver) mis ??= `${laag ? 'laag' : 'hoog'}, ${L.lucht ? 'in de lucht' : 'op de grond'}, ${f(a)} -> ${f(b)}`; }
      was = b;
    };
    for (let k = 0; k < 8; k++) {
      L.toetsen.clear(); for (const [t, w] of [['w', 0.8], ['Shift', 0.6], ['a', 0.15], ['d', 0.15], ['q', 0.2], ['e', 0.2], ['c', 0.1], ['s', 0.05]]) if (kans() < w) L.toetsen.add(t);
      const duur = (0.1 + kans() * 0.9) * hz;
      if (kans() < 0.6) druk(L);
      for (let i = 0, l = L.lucht, m = !!L.klim; i < duur; i++) { L.stap(1 / hz); kijk(); if (L.lucht && !l) tel.sprongen++; if (L.klim && !m) tel.optrekken++; l = L.lucht; m = !!L.klim; }
    }
    const stil = rust(L, 1 / hz, kijk), e = [...L.pos], h = vloerOnder(e), waar = `${f(p)} naar ${f(e)}`, zie = (k, t = waar) => { n[k]++; vb[k] ??= t; };
    if (mis) zie('door een muur', mis);
    if (!stil) zie('komt niet tot rust');
    if (!(Math.abs(h + OOG - e[1]) < 0.3)) zie('geen vloer'); else if (vast(e)) zie('zit vast', `${waar}, stukje van ${vast(e)}`);
  }
  eis(Object.values(n).every((x) => !x), `${ritten} grillige ritten bij ${hz} beelden/s (${tel.sprongen} sprongen, ${tel.optrekken} keer optrekken, hoogstens ${hoogst.v.toFixed(1)} m/s): ${Object.entries(n).map(([k, x]) => `${k} ${x}${vb[k] ? ` (${vb[k]})` : ''}`).join(', ')}`);
}

// ---- 4. van elke lage plek naast een rand weer omhoog, vanuit stilstand tegen de rand
if (doe('randen')) {
let randen = 0, gelukt = 0; const niet = [];
for (const [x, y, z] of plekken) for (const [dx, dz] of KANT) for (const s of [0.6, 1]) {
  const a = y - OOG, h = V.hoogte(x + dx * s, z + dz * s, y + 0.6);
  if (h - a < 0.55 || h - a > 2.2) continue;
  const boven = V.vrij([x + dx * (s + 0.4), h + OOG, z + dz * (s + 0.4)], [x + dx * 2, y, z + dz * 2]), onder = V.vrij([x, y, z], [x - dx, y, z - dz]);
  if (!boven || !onder || !geweest.has(vak(boven))) continue;
  // hier kun je eraf als er bovenaan geen hek staat
  if (V.muurTussen(boven, [onder[0], boven[1], onder[2]]) || V.muurTussen([boven[0], h + 0.55, boven[2]], [onder[0], h + 0.55, onder[2]])) continue;
  randen++;
  zet(L, onder, Math.atan2(-dx, -dz)); L.toetsen.add('w'); for (let i = 0; i < 40; i++) L.stap(1 / 60);
  let op = L.pos[1] - OOG > h - 0.2; druk(L);
  for (let i = 0; i < 100 && !op; i++) { L.stap(1 / 60); op = !L.lucht && !L.klim && L.pos[1] - OOG > h - 0.2; }
  if (op) gelukt++; else niet.push([onder, h - a, h]);
  break;
}
// lukt het daar niet, kun je er dan omheen lopen, terug naar een standpunt?
const thuis = new Set(standpunten(inhoud.hal).flatMap((s) => { const h = V.hoogte(s.oog[0], s.oog[2], s.oog[1] - 0.6); return h > -1e8 ? [vak([s.oog[0], h + OOG, s.oog[2]])] : []; }));
const omweg = (p) => {
  const rij = [p], al = new Set([f(p)]);
  for (let i = 0; i < rij.length; i++) for (const [dx, dz] of KANT) {
    const [x, y, z] = rij[i], h = V.hoogte(x + dx * 0.4, z + dz * 0.4, y - 0.6), q = [x + dx * 0.4, h + OOG, z + dz * 0.4];
    if (h < -1e8 || al.has(f(q)) || V.muurAfstand([x, y - OOG + 0.55, z], [dx, 0, dz], 0.75) < Infinity) continue;
    if ([...KANT, [0, 0]].some(([a, b]) => thuis.has(vak([q[0] + a, q[1], q[2] + b])))) return true;
    al.add(f(q)); rij.push(q);
  }
  return false;
};
const groepen = [];
for (const [p, d, h] of niet) { const g = groepen.find((q) => Math.hypot(q.p[0] - p[0], q.p[2] - p[2]) < 6 && Math.abs(q.h - h) < 0.4); if (g) { g.n++; g.d = Math.max(g.d, d); } else groepen.push({ p, d, h, n: 1 }); }
console.log(`      ${randen} plekken onder een rand van 0,55 tot 2,2 m waar je af kunt: ${gelukt} keer kom je er meteen weer op, ${niet.length} keer niet, op ${groepen.length} plaatsen`);
for (const g of groepen.sort((a, b) => b.n - a.n).slice(0, 25)) console.log(`      ${g.n} keer rond ${f(g.p)}, rand van ${g.d.toFixed(2)} m: ${omweg(g.p) ? 'eromheen lopen kan' : 'GEEN WEG TERUG'}`);
}
if (fout) process.exit(1);
