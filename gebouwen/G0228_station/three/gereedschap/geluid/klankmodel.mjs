// Maakt het klankmodel: een grof rooster van het hele station waarin de kijker met geluidsstralen kan rekenen (web/volledig/ruimte.js).
// galm.mjs roept het aan.
//
// Het rooster heeft blokjes van een halve meter. Een blokje waar iets in zit krijgt een tot vier platen: een vlak met zijn echte helling en
// plek, en een masker van 4 bij 4 hokjes dat zegt waar het dicht is. Een muur blijft zo een vlakke muur en geen trap van blokjes, en een
// deuropening klopt op een decimeter. Een plaat heeft twee kanten, elk met een eigen stof: een muur is binnen gepleisterd en buiten van baksteen.
// Zitten er in een blokje meer stoffen, dan telt de stof met het meeste oppervlak. Ruiten en deuren tellen daarbij zwaarder dan de lijst eromheen:
// geluid dat op de lijst valt, buigt er zo langs.
//
// Wat veel kleiner is dan een geluidsgolf (spanten, hekken, lampen, takken) staat er niet in: zie [weglaten] in geluid.toml.
import { execFileSync } from 'node:child_process';
import { closeSync, openSync, readSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import { deflateRawSync } from 'node:zlib';

const THREE_MAP = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const VAK = 8;                              // hokjes langs een zijde bij het zoeken naar vlakken. In het bestand worden dat er half zo veel
const MEEST = 4;                            // platen in een blokje
const FIJN = 20, PLEK = 32;                 // stappen waarin de richting en de plek van een plaat worden opgeschreven, per 1 en per blokje
const SCHUIN = Math.cos((32 * Math.PI) / 180);        // zo ver mag een vlakje van een plaat afwijken om er nog bij te horen

// ---------------------------------------------------------------- stoffen
/** Leest geluid.toml. Node kan dat niet zelf, Python wel; ook het Python van Blender is goed. */
export function leesInstellingen(pad = join(THREE_MAP, 'geluid.toml')) {
  const code = 'import json, sys, tomllib; print(json.dumps(tomllib.load(open(sys.argv[1], "rb"))))';
  let mis;
  for (const p of ['python3', '/opt/homebrew/bin/python3', '/Applications/Blender.app/Contents/Resources/5.0/python/bin/python3.11']) {
    try { return JSON.parse(execFileSync(p, ['-c', code, pad], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] })); } catch (e) { mis = e; }
  }
  throw new Error(`geluid.toml is niet te lezen, daar is Python 3.11 of nieuwer voor nodig: ${mis.message}`);
}

/** Van materiaal in het model naar nummer van de stof; -1 is weglaten. Een onbekend materiaal is een fout: dan moet iemand kiezen. */
export function stofVan(instellingen) {
  const namen = Object.keys(instellingen.stof), past = (m, p) => (p.endsWith('*') ? m.startsWith(p.slice(0, -1)) : m === p);
  const gehad = new Map();
  return (materiaal) => {
    if (gehad.has(materiaal)) return gehad.get(materiaal);
    const raak = namen.filter((n) => instellingen.stof[n].materialen.some((p) => past(materiaal, p))), weg = instellingen.weglaten.materialen.some((p) => past(materiaal, p));
    if (raak.length + weg !== 1) throw new Error(`materiaal "${materiaal}" hoort bij precies een stof in geluid.toml, nu bij: ${[...raak, ...(weg ? ['weglaten'] : [])].join(', ') || 'geen'}`);
    const k = weg ? -1 : namen.indexOf(raak[0]);
    gehad.set(materiaal, k);
    return k;
  };
}

// ---------------------------------------------------------------- de vorm
/** De groepen uit een GLB van de volledige bouw, een voor een van de schijf: het bestand is een halve gigabyte. Die GLB's zijn niet ingepakt. */
export function* leesGroepen(pad, manifest, stof) {
  const f = openSync(pad, 'r');
  try {
    const lees = (van, n) => { const b = Buffer.allocUnsafeSlow(n); for (let k = 0; k < n; ) { const m = readSync(f, b, k, Math.min(n - k, 1 << 30), van + k); if (!m) throw new Error(`${pad} is te kort`); k += m; } return b; };
    const kop = lees(0, 20), n = kop.readUInt32LE(12), J = JSON.parse(lees(20, n).toString('utf8')), begin = 20 + n + 8;
    if (J.extensionsRequired?.length) throw new Error(`${pad} is ingepakt (${J.extensionsRequired}), dat kan deze lezer niet`);
    const tabel = (nr) => {
      const a = J.accessors[nr], v = J.bufferViews[a.bufferView], T = { 5126: Float32Array, 5125: Uint32Array, 5123: Uint16Array, 5121: Uint8Array }[a.componentType], maat = a.type === 'VEC3' ? 3 : 1;
      if (v.byteStride && v.byteStride !== maat * T.BYTES_PER_ELEMENT) throw new Error('de tabellen liggen door elkaar');
      const b = lees(begin + (v.byteOffset || 0) + (a.byteOffset || 0), a.count * maat * T.BYTES_PER_ELEMENT);
      return new T(b.buffer, b.byteOffset, a.count * maat);
    };
    for (const k of J.nodes) {
      const info = manifest.groepen[k.name];
      if (k.mesh === undefined || !info) continue;
      if (k.matrix || k.rotation || k.scale) throw new Error(`${k.name} is gedraaid`);
      const nr = stof(info.mat);
      if (nr < 0) continue;
      for (const p of J.meshes[k.mesh].primitives) yield { naam: k.name, stof: nr, pos: tabel(p.attributes.POSITION), idx: tabel(p.indices), op: k.translation || [0, 0, 0] };
    }
  } finally { closeSync(f); }
}

// ---------------------------------------------------------------- platen
/** Legt punten over alle driehoeken, ongeveer om de stap (m), en roept bij elk punt doe(blokje, x, y, z, oppervlak) aan, met x, y, z van 0 tot 1
 *  binnen het blokje. begin(n, stof) gaat per driehoek vooraf. Een punt precies op de grens van twee blokjes hoort bij het blokje achter het vlak:
 *  anders valt een muur die daar toevallig ligt in twee halve muren uiteen. */
function bestrooi(groepen, { C, N, van }, stap, begin, doe) {
  const [NX, NY, NZ] = N, tot = van.map((v, k) => v + N[k] * C), n = [0, 0, 0], DUW = 0.002;
  for (const { pos, idx, stof, op } of groepen()) {
    for (let t = 0; t < idx.length; t += 3) {
      let a = idx[t] * 3, b = idx[t + 1] * 3, c = idx[t + 2] * 3;
      const lengte = (p, q) => (pos[p] - pos[q]) ** 2 + (pos[p + 1] - pos[q + 1]) ** 2 + (pos[p + 2] - pos[q + 2]) ** 2, ab = lengte(a, b), bc = lengte(b, c), ca = lengte(c, a);
      if (bc >= ab && bc >= ca) { const h = a; a = b; b = c; c = h; } else if (ca >= ab) { const h = c; c = b; b = a; a = h; }        // de langste zijde van a naar b
      const ax = pos[a] + op[0], ay = pos[a + 1] + op[1], az = pos[a + 2] + op[2], ux = pos[b] + op[0] - ax, uy = pos[b + 1] + op[1] - ay, uz = pos[b + 2] + op[2] - az, vx = pos[c] + op[0] - ax, vy = pos[c + 1] + op[1] - ay, vz = pos[c + 2] + op[2] - az;
      if (Math.max(ax, ax + ux, ax + vx) < van[0] || Math.min(ax, ax + ux, ax + vx) > tot[0] || Math.max(ay, ay + uy, ay + vy) < van[1] || Math.min(ay, ay + uy, ay + vy) > tot[1] || Math.max(az, az + uz, az + vz) < van[2] || Math.min(az, az + uz, az + vz) > tot[2]) continue;
      n[0] = uy * vz - uz * vy; n[1] = uz * vx - ux * vz; n[2] = ux * vy - uy * vx;
      const dubbel = Math.hypot(n[0], n[1], n[2]), L = Math.sqrt(ux * ux + uy * uy + uz * uz);
      if (dubbel < 1e-9) continue;
      n[0] /= dubbel; n[1] /= dubbel; n[2] /= dubbel;
      begin(n, stof);
      const rijen = Math.ceil(dubbel / L / stap), bx = (ax - van[0]) / C - n[0] * DUW, by = (ay - van[1]) / C - n[1] * DUW, bz = (az - van[2]) / C - n[2] * DUW;
      for (let j = 0; j < rijen; j++) {
        const h = rijen === 1 ? 1 / 3 : (j + 0.5) / rijen, over = 1 - h, stuks = Math.max(1, Math.ceil((L * over) / stap)), w = (rijen === 1 ? dubbel / 2 : (dubbel * over) / rijen) / stuks;
        for (let i = 0; i < stuks; i++) {
          const s = ((i + 0.5) / stuks) * over, x = bx + (ux * s + vx * h) / C, y = by + (uy * s + vy * h) / C, z = bz + (uz * s + vz * h) / C;
          if (!(x >= 0 && y >= 0 && z >= 0 && x < NX && y < NY && z < NZ)) continue;
          const X = x | 0, Y = y | 0, Z = z | 0;
          doe((Y * NZ + Z) * NX + X, x - X, y - Y, z - Z, w);
        }
      }
    }
  }
}

const tel1 = (v) => { v -= (v >>> 1) & 0x55555555; v = (v & 0x33333333) + ((v >>> 2) & 0x33333333); return (((v + (v >>> 4)) & 0x0f0f0f0f) * 0x01010101) >>> 24; };
/** De as waar een vlak het meest dwars op staat. Het masker ligt in de andere twee. Ook zo in web/volledig/ruimte.js. */
const hoofdas = (x, y, z) => { const a = Math.abs(x), b = Math.abs(y), c = Math.abs(z); return a >= b && a >= c ? 0 : b >= c ? 1 : 2; };
/** Zoekt in een blokje de vlakken. n punten vanaf van: plek P en richting Q (3 per punt), oppervlak W, stof S. Geeft per plaat { n, achter, voor,
 *  masker, stof: [voor, achter] }. */
function vlakkenIn(P, Q, W, S, van, aantal, weegt, C) {
  const DICHT = 0.1, SAMEN = 0.3, over = new Uint8Array(aantal).fill(1), s = new Float32Array(aantal), c = new Float32Array(aantal), uit = [], CEL = C * C / (VAK * VAK);
  const px = (i) => P[(van + i) * 3] / 256 - 0.5, py = (i) => P[(van + i) * 3 + 1] / 256 - 0.5, pz = (i) => P[(van + i) * 3 + 2] / 256 - 0.5;
  /** Welke hokjes van het masker raken de punten waar ok(i) voor geldt? Een punt vlak bij de rand van een hokje telt ook voor het hokje ernaast. */
  const hokjes = (as, ok, M) => {
    M[0] = M[1] = 0;
    for (let i = 0; i < aantal; i++) {
      if (!ok(i)) continue;
      const x = px(i) + 0.5, y = py(i) + 0.5, z = pz(i) + 0.5, u = (as === 0 ? y : as === 1 ? z : x) * VAK, v = (as === 0 ? z : as === 1 ? x : y) * VAK;
      for (let b = Math.max(0, Math.floor(v - 0.15)); b <= Math.min(VAK - 1, Math.floor(v + 0.15)); b++) for (let a = Math.max(0, Math.floor(u - 0.15)); a <= Math.min(VAK - 1, Math.floor(u + 0.15)); a++) M[(b * VAK + a) >>> 5] |= 1 << ((b * VAK + a) & 31);
    }
    return M;
  };
  const tel = (M) => tel1(M[0]) + tel1(M[1]), M1 = [0, 0], M2 = [0, 0];
  /** De hoogte langs de richting waar het meeste oppervlak ligt, binnen een strook van 2 x DICHT. kant 1: vlakken die met de richting mee kijken. */
  const laag = (kant, mag) => {
    const H = new Float32Array(56), Z = new Float32Array(56);
    for (let i = 0; i < aantal; i++) if (over[i] && c[i] * kant > SAMEN && mag(s[i])) { const k = Math.min(55, Math.max(0, Math.floor((s[i] + 0.88) * 31.8))), w = W[van + i] * Math.abs(c[i]); H[k] += w; Z[k] += w * s[i]; }
    let best = -1, m = 0;
    for (let k = 1; k < 55; k++) { const a = H[k - 1] + H[k] + H[k + 1]; if (a > m) { m = a; best = k; } }
    if (best < 0) return null;
    const w = H[best - 1] + H[best] + H[best + 1];
    return [(Z[best - 1] + Z[best] + Z[best + 1]) / w, w];
  };
  let rest = 0;
  for (let i = 0; i < aantal; i++) rest += W[van + i];
  while (uit.length < MEEST && rest > 0.02 * C * C) {
    // kandidaten: de richtingen met het meeste oppervlak, en het vlak dat het best door alle punten samen gaat (voor golfplaat en ander reliëf)
    const kandidaten = [], assen = new Float32Array(ASSEN.length * 4), T = [0, 0, 0, 0, 0, 0], g = [0, 0, 0];
    let som = 0;
    for (let i = 0; i < aantal; i++) {
      if (!over[i]) continue;
      const w = W[van + i], nx = Q[(van + i) * 3] / 127, ny = Q[(van + i) * 3 + 1] / 127, nz = Q[(van + i) * 3 + 2] / 127;
      let best = 0, m = 0;
      for (let k = 0; k < ASSEN.length; k++) { const a = ASSEN[k], d = a[0] * nx + a[1] * ny + a[2] * nz; if (Math.abs(d) > Math.abs(m)) { m = d; best = k; } }
      const q = best * 4, z = m < 0 ? -w : w; assen[q] += w; assen[q + 1] += z * nx; assen[q + 2] += z * ny; assen[q + 3] += z * nz;
      const x = px(i), y = py(i), zz = pz(i); g[0] += w * x; g[1] += w * y; g[2] += w * zz; som += w;
      T[0] += w * x * x; T[1] += w * x * y; T[2] += w * x * zz; T[3] += w * y * y; T[4] += w * y * zz; T[5] += w * zz * zz;
    }
    const volgorde = [...ASSEN.keys()].filter((k) => assen[k * 4] > 0).sort((a, b) => assen[b * 4] - assen[a * 4]).slice(0, 5);
    for (const k of volgorde) {                        // de richting zelf: gemiddeld over alles binnen 32 graden
      let as = [1, 2, 3].map((q) => assen[k * 4 + q]);
      for (let ronde = 0; ronde < 2; ronde++) {
        const l = Math.hypot(...as) || 1; as = as.map((v) => v / l);
        const nieuw = [0, 0, 0];
        for (let i = 0; i < aantal; i++) { if (!over[i]) continue; const nx = Q[(van + i) * 3] / 127, ny = Q[(van + i) * 3 + 1] / 127, nz = Q[(van + i) * 3 + 2] / 127, d = as[0] * nx + as[1] * ny + as[2] * nz; if (Math.abs(d) > SCHUIN) { const w = d < 0 ? -W[van + i] : W[van + i]; nieuw[0] += w * nx; nieuw[1] += w * ny; nieuw[2] += w * nz; } }
        if (Math.hypot(...nieuw) > 1e-9) as = nieuw;
      }
      const l = Math.hypot(...as); kandidaten.push(as.map((v) => v / l));
    }
    const m = g.map((v) => v / som), vlak = dunsteRichting([T[0] / som - m[0] * m[0], T[1] / som - m[0] * m[1], T[2] / som - m[0] * m[2], T[3] / som - m[1] * m[1], T[4] / som - m[1] * m[2], T[5] / som - m[2] * m[2]]);
    if (vlak) kandidaten.push(vlak);

    let winst = null;
    for (const as of kandidaten) {
      for (let i = 0; i < aantal; i++) { s[i] = as[0] * px(i) + as[1] * py(i) + as[2] * pz(i); c[i] = (as[0] * Q[(van + i) * 3] + as[1] * Q[(van + i) * 3 + 1] + as[2] * Q[(van + i) * 3 + 2]) / 127; }
      const v = laag(1, () => true), a = laag(-1, () => true);
      for (const [l, kant] of [[v, 1], [a, -1]]) {
        if (!l) continue;
        const scoor = tel(hokjes(hoofdas(...as), (i) => over[i] && c[i] * kant > SAMEN && Math.abs(s[i] - l[0]) < DICHT, M1)) / Math.max(...as.map(Math.abs));        // hokjes op het vlak zelf, niet op de as
        if (!winst || scoor > winst.scoor * 1.05) winst = { scoor, as: kant > 0 ? as : as.map((x) => -x), d: kant * l[0] };
      }
    }
    if (!winst || winst.scoor < 3) break;
    const { as, d } = winst, ha = hoofdas(...as);
    for (let i = 0; i < aantal; i++) { s[i] = as[0] * px(i) + as[1] * py(i) + as[2] * pz(i); c[i] = (as[0] * Q[(van + i) * 3] + as[1] * Q[(van + i) * 3 + 1] + as[2] * Q[(van + i) * 3 + 2]) / 127; }
    hokjes(ha, (i) => over[i] && c[i] > SAMEN && Math.abs(s[i] - d) < DICHT, M1);
    // de achterkant van dezelfde wand: de dichtstbijzijnde laag erachter die de andere kant op kijkt, en die ongeveer even groot is
    let achter = null;
    const a = laag(-1, (x) => x < d + 0.04);
    if (a) { hokjes(ha, (i) => over[i] && c[i] < -SAMEN && Math.abs(s[i] - a[0]) < DICHT, M2); const samen = tel1(M1[0] & M2[0]) + tel1(M1[1] & M2[1]); if (samen > 0.5 * Math.min(tel(M1), tel(M2)) && samen > 3) achter = Math.min(d, a[0]); }
    // wat hierbij hoort: per hokje de stof die je aan die kant ziet (wat erachter zit telt niet mee)
    const opp = [new Float32Array(weegt.length), new Float32Array(weegt.length)], top = [new Float32Array(VAK * VAK).fill(-9), new Float32Array(VAK * VAK).fill(-9)], zie = [new Uint8Array(VAK * VAK), new Uint8Array(VAK * VAK)];
    for (let i = 0; i < aantal; i++) {
      if (!over[i]) continue;
      const bij = c[i] > SAMEN && Math.abs(s[i] - d) < DICHT ? 0 : achter !== null && c[i] < -SAMEN && Math.abs(s[i] - achter) < DICHT ? 1 : -1;
      if (bij < 0) continue;
      const w = W[van + i], x = px(i) + 0.5, y = py(i) + 0.5, z = pz(i) + 0.5, h = Math.floor((ha === 0 ? z : ha === 1 ? x : y) * VAK) * VAK + Math.floor((ha === 0 ? y : ha === 1 ? z : x) * VAK), diep = bij ? -s[i] : s[i];
      over[i] = 0; rest -= w;
      if (diep > top[bij][h]) { top[bij][h] = diep; zie[bij][h] = S[van + i]; }
    }
    for (const b of [0, 1]) for (let h = 0; h < VAK * VAK; h++) if (top[b][h] > -9) opp[b][zie[b][h]] += weegt[zie[b][h]];
    uit.push({ as, ha, voor: d, achter: achter ?? d, opp, M: [0, 0] });
  }

  // het masker: alle punten bij alle platen waar ze op liggen. Wat nergens bij past komt op de dichtstbijzijnde plaat die ongeveer evenwijdig is
  for (const p of uit) {
    for (let i = 0; i < aantal; i++) { s[i] = p.as[0] * px(i) + p.as[1] * py(i) + p.as[2] * pz(i); c[i] = (p.as[0] * Q[(van + i) * 3] + p.as[1] * Q[(van + i) * 3 + 1] + p.as[2] * Q[(van + i) * 3 + 2]) / 127; }
    hokjes(p.ha, (i) => Math.abs(c[i]) > SAMEN && (Math.abs(s[i] - p.voor) < DICHT || Math.abs(s[i] - p.achter) < DICHT || (over[i] && Math.abs(c[i]) > 0.7 && Math.abs(s[i] - (c[i] > 0 ? p.voor : p.achter)) < 0.35)), p.M);
  }
  return uit.filter((p) => tel(p.M) >= 3).map((p) => {
    const meest = (o) => { const m = Math.max(...o); return m > 0 ? o.indexOf(m) : -1; }, v = meest(p.opp[0]), a = meest(p.opp[1]);
    return kantel({ n: p.as, achter: p.achter, voor: p.voor, M: maakDicht(p.M), stof: [v < 0 ? a : v, a < 0 ? v : a] });
  });
}
/** Een hokje dat open bleef tussen dichte hokjes is een gemist punt, geen gat. */
function maakDicht(M) {
  const zit = (u, v) => u < 0 || v < 0 || u >= VAK || v >= VAK || (M[(v * VAK + u) >>> 5] >>> ((v * VAK + u) & 31)) & 1, uit = [...M];
  let n = 0;
  for (let v = 0; v < VAK; v++) for (let u = 0; u < VAK; u++) { if (!zit(u, v) && (zit(u - 1, v) && zit(u + 1, v) || zit(u, v - 1) && zit(u, v + 1))) uit[(v * VAK + u) >>> 5] |= 1 << ((v * VAK + u) & 31); }
  n = tel1(uit[0]) + tel1(uit[1]);
  return n >= VAK * VAK - 4 ? [-1, -1] : uit;
}
/** Van 8 bij 8 hokjes naar 4 bij 4: dicht als minstens twee van de vier dicht zijn. */
function halveer(M) {
  const zit = (k) => (M[k >>> 5] >>> (k & 31)) & 1;
  let uit = 0;
  for (let k = 0; k < 16; k++) { const h = (k >> 2) * 16 + (k & 3) * 2; if (zit(h) + zit(h + 1) + zit(h + 8) + zit(h + 9) >= 2) uit |= 1 << k; }
  return uit;
}
/** Rondt de richting af op stappen van een kleine 3 graden en zet hem in de bovenste helft van de bol: dan zijn er maar weinig verschillende, en pakt het
 *  bestand klein in. */
function kantel({ n, achter, voor, M, stof }) {
  let q = n.map((v) => Math.round(v * FIJN));
  const om = q[1] < 0 || (q[1] === 0 && (q[0] < 0 || (q[0] === 0 && q[2] < 0)));
  if (om) { q = q.map((v) => -v || 0); [achter, voor] = [-voor, -achter]; stof = [stof[1], stof[0]]; }
  return { q, achter, voor, M, stof };
}
const ASSEN = [];
for (const x of [0, 1, -1]) for (const y of [0, 1, -1]) for (const z of [0, 1, -1]) { const eerste = x || y || z; if (eerste > 0) ASSEN.push([x, y, z].map((v) => v / Math.hypot(x, y, z))); }
/** Eigenvector bij de kleinste eigenwaarde van een symmetrische 3 x 3-matrix [xx, xy, xz, yy, yz, zz] (Jacobi): de richting dwars op een plat wolkje. */
function dunsteRichting([a, b, c, d, e, f]) {
  const A = [[a, b, c], [b, d, e], [c, e, f]], V = [[1, 0, 0], [0, 1, 0], [0, 0, 1]];
  for (let ronde = 0; ronde < 12; ronde++) for (const [p, q] of [[0, 1], [0, 2], [1, 2]]) {
    if (Math.abs(A[p][q]) < 1e-12) continue;
    const t0 = (A[q][q] - A[p][p]) / (2 * A[p][q]), t = Math.sign(t0 || 1) / (Math.abs(t0) + Math.sqrt(t0 * t0 + 1)), k = 1 / Math.sqrt(t * t + 1), s = t * k;
    for (let i = 0; i < 3; i++) { const x = A[i][p], y = A[i][q]; A[i][p] = k * x - s * y; A[i][q] = s * x + k * y; }
    for (let i = 0; i < 3; i++) { const x = A[p][i], y = A[q][i]; A[p][i] = k * x - s * y; A[q][i] = s * x + k * y; }
    for (let i = 0; i < 3; i++) { const x = V[i][p], y = V[i][q]; V[i][p] = k * x - s * y; V[i][q] = s * x + k * y; }
  }
  const w = [A[0][0], A[1][1], A[2][2]], k = w.indexOf(Math.min(...w)), rij = [V[0][k], V[1][k], V[2][k]], l = Math.hypot(...rij);
  return Number.isFinite(l) && l > 0.5 ? rij.map((v) => v / l) : null;
}

/** groepen: geeft telkens opnieuw alle groepen { pos, idx, stof, op }. rooster: uit kopKlank. Geeft de platen per blokje, klaar om weg te schrijven. */
export function maakPlaten(groepen, rooster, zeg = () => {}) {
  const { C, N, stoffen } = rooster, weegt = stoffen.map((s) => (s.tegen ? 2 : 1)), aantal = N[0] * N[1] * N[2], stap = (C / VAK) * 0.7, tel = new Uint32Array(aantal + 1);
  if (N[0] % 32) throw new Error('het rooster moet langs x uit een veelvoud van 32 blokjes bestaan');
  let punten = 0;
  bestrooi(groepen, rooster, stap, () => {}, (o) => { tel[o + 1]++; punten++; });
  zeg(`${(punten / 1e6).toFixed(1)} miljoen punten op alle vlakken`);

  // de punten per blokje, in een paar stukken zodat het in het geheugen past
  const STUK = 24e6, bezet = new Uint32Array(aantal / 32), hoeveel = [], platen = [];
  for (let van = 0; van < aantal; ) {
    let tot = van, som = 0;
    while (tot < aantal && (som === 0 || som + tel[tot + 1] <= STUK)) { som += tel[tot + 1]; tot++; }
    const waar = new Uint32Array(tot - van + 1), P = new Uint8Array(som * 3), Q = new Int8Array(som * 3), W = new Float32Array(som), S = new Uint8Array(som), n = [0, 0, 0];
    for (let o = van; o < tot; o++) waar[o - van + 1] = waar[o - van] + tel[o + 1];
    const plek = waar.slice();
    let stof = 0;
    bestrooi(groepen, rooster, stap, (m, s) => { n[0] = Math.round(m[0] * 127); n[1] = Math.round(m[1] * 127); n[2] = Math.round(m[2] * 127); stof = s; }, (o, x, y, z, w) => {
      if (o < van || o >= tot) return;
      const i = plek[o - van]++; P[i * 3] = x * 256; P[i * 3 + 1] = y * 256; P[i * 3 + 2] = z * 256; Q.set(n, i * 3); W[i] = w; S[i] = stof;
    });
    for (let o = van; o < tot; o++) {
      const m = waar[o - van + 1] - waar[o - van];
      if (!m) continue;
      const hier = vlakkenIn(P, Q, W, S, waar[o - van], m, weegt, C);
      if (!hier.length) continue;
      bezet[o >>> 5] |= 1 << (o & 31); hoeveel.push(hier.length); platen.push(...hier);
    }
    zeg(`blokjes ${van} tot ${tot}: ${hoeveel.length} bezet, ${platen.length} platen`);
    van = tot;
  }
  const G = platen.length, tabel = new Map(), sleutel = ({ q }) => q.join(' ');
  for (const p of platen) tabel.set(sleutel(p), (tabel.get(sleutel(p)) || 0) + 1);
  const richtingen = [...tabel].sort((a, b) => b[1] - a[1]).map(([s]) => s), nr = new Map(richtingen.map((s, i) => [s, i]));       // de gewoonste eerst
  const uit = { bezet, tel: Uint8Array.from(hoeveel), richtingen: Int8Array.from(richtingen.flatMap((s) => s.split(' ').map(Number))), richting: new Uint16Array(G), plek: new Int8Array(G), dik: new Uint8Array(G), masker: new Uint16Array(G), stof: new Uint8Array(G * 2) };
  platen.forEach((p, i) => {
    uit.richting[i] = nr.get(sleutel(p)); uit.plek[i] = Math.round(p.voor * PLEK); uit.dik[i] = uit.plek[i] - Math.round(p.achter * PLEK);
    uit.masker[i] = halveer(p.M); uit.stof[i] = p.stof[0]; uit.stof[i + G] = p.stof[1];
  });
  zeg(`${hoeveel.length} blokjes met ${G} platen (${(G / hoeveel.length).toFixed(2)} per blokje), ${richtingen.length} richtingen`);
  return uit;
}

/** Laat van een klankmodel alleen de platen over waar raak[i] waar is. */
export function dunUit(K, raak) {
  const G = K.stof.length / 2, blijft = [], bezet = new Uint32Array(K.bezet.length), tel = [];
  for (let i = 0, blok = 0, plaat = 0; i < K.bezet.length; i++) for (let v = K.bezet[i]; v; v &= v - 1) {
    let n = 0;
    for (const eind = plaat + K.tel[blok++]; plaat < eind; plaat++) if (raak[plaat]) { blijft.push(plaat); n++; }
    if (n) { bezet[i] |= v & -v; tel.push(n); }
  }
  const kies = (a) => { const k = a.length / G, u = new a.constructor(blijft.length * k); for (let j = 0; j < k; j++) blijft.forEach((p, i) => { u[i + j * blijft.length] = a[p + j * G]; }); return u; };
  return { bezet, tel: Uint8Array.from(tel), richtingen: K.richtingen, richting: kies(K.richting), plek: kies(K.plek), dik: kies(K.dik), masker: kies(K.masker), stof: kies(K.stof) };
}

// ---------------------------------------------------------------- het bestand
/** Een bestand voor de kijker: kop in JSON met daarachter de tabellen, ingepakt. Lezen gebeurt met leesKlank in web/volledig/ruimte.js. */
export function pakIn(kop, tabellen) {
  const velden = {}, delen = [];
  let plek = 0;
  for (const [naam, a] of Object.entries(tabellen)) { velden[naam] = [a.constructor.name, plek, a.length]; const b = Buffer.from(a.buffer, a.byteOffset, a.byteLength), vul = -b.length & 3; delen.push(b, Buffer.alloc(vul)); plek += b.length + vul; }
  const j = Buffer.from(JSON.stringify({ ...kop, velden })), vul = Buffer.alloc(-j.length & 3, 32), n = Buffer.alloc(4);
  n.writeUInt32LE(j.length + vul.length);
  const ruw = Buffer.concat([n, j, vul, ...delen]);
  return { ruw, in: deflateRawSync(ruw, { level: 9 }) };
}
/** De kop van klank.bin: het rooster, de lucht en de stoffen. */
export function kopKlank({ rooster, stof, banden, lucht }) {
  const C = rooster.blokje_m;
  return { versie: 1, C, plek: PLEK, N: [0, 1, 2].map((k) => Math.round((rooster.tot_m[k] - rooster.van_m[k]) / C)), van: rooster.van_m, grond: [rooster.grond_m, Object.keys(stof).indexOf(rooster.grond_stof)],
    snelheid: lucht.snelheid_m_s, lucht: lucht.demping_db_per_km, banden: banden.hz, live: banden.live, stoffen: Object.entries(stof).map(([naam, s]) => ({ naam, op: s.neemt_op, strooi: s.strooit, tegen: s.houdt_tegen_db || null })) };
}
