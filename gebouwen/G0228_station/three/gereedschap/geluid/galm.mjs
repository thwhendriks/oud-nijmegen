// Maakt wat de kijker nodig heeft om het station te laten klinken. Dit is de enige opdracht; de rest in deze map hoort erbij.
//
//   node galm.mjs <werkmap>
//   node galm.mjs geluiden       na een wijziging bij [geluid.*] in geluid.toml: zet alleen die opnieuw in galm.bin. Zonder videokaart, in een tel
//
// THREE_UIT: map met de volledige bouw (scene.json, buiten.glb, binnen.glb). THREE_DELEN: map met botsen.bin (de vloeren waar je kunt lopen) en
// planten_l_0.bin (de bomen). Daar komen bij:
//   klank.bin   een grof rooster van het station (klankmodel.mjs), waarmee de kijker live uitzoekt hoe een geluid bij je aankomt
//   galm.bin    hoe het klinkt op ruim duizend plekken, vooraf uitgerekend met het volledige model op de videokaart (klank.metal)
// De werkmap krijgt tussenresultaten, zo'n 450 MB, en mag daarna weg. Blijft hij staan, dan rekent een volgende keer alleen uit wat veranderd is.
//
// Per plek: hoe lang en hoe sterk het nagalmt, uit welke richting, wat er van heel ver komt per windrichting, en hoe luid elk ander deel van het station
// er klinkt. Plekken liggen dicht bij elkaar waar het klein is (2 m in een gang) en ver uiteen waar het open is (10 m op het plein).
import { createHash } from 'node:crypto';
import { existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { inflateRawSync } from 'node:zlib';
import { dunUit, kopKlank, leesGroepen, leesInstellingen, maakPlaten, pakIn, stofVan } from './klankmodel.mjs';
import { videokaart } from './videokaart.mjs';
import { leesPlanten } from '../delen.mjs';
import { leesKlank, maakRuimte, nagalmtijd } from '../../web/volledig/ruimte.js';

const THREE_MAP = join(dirname(fileURLToPath(import.meta.url)), '..', '..');
const GEBIED = { van: [-112, -6, -76], tot: [112, 26, 112] };         // m: hierbinnen komen luisterplekken. Verder weg is er alleen open lucht
const RASTER = 2.5, OOR = 1.62, HOOGST = 1.35;                        // m: hoe dicht er gezocht wordt; oorhoogte; hoger ligt er geen vloer waar je kunt lopen (zie lopen.js)
const KLEINST = 2, GROOTST = 10, KRAPPER = 1.7;                       // m: afstand tussen twee plekken; zoveel keer verder uit elkaar vlak bij een muur
export const bolVan = (ruim) => Math.max(1.5, Math.min(8, 0.8 * ruim));     // m: in zo'n bol om de plek wordt de late galm gemeten
const BOOM = 14, BOOMHOOG = 3;                                        // m: zo ver liggen de bomen van een groep hoogstens uit elkaar; lagere struiken hoor je niet
const VAKER = [[15, 5], [40, 3], [100, 1]];                           // minder dan zoveel kaatsen per straal: doe de som nog zoveel keer
export const REKEN = { stralen: 8192, tijd: 6, vakV: 24, bakV: 0.005 };
export const TIJDEN = [0, 0.01, 0.02, 0.035, 0.05, 0.08, 0.12, 0.2, 0.34, 0.58, 1, 1.7, 3, 6];        // s: in deze stukken gaat het wegsterven mee
const DB = [-70, 0.5], VER = [-60, 1], SCHAAL = 128;                  // hoe sterktes in een byte passen: vanaf zoveel dB, met stappen van zoveel. VER: van elders
const sleutel = (a, b) => a * 65536 + b;

export const uitgepakt = (pad) => { const z = inflateRawSync(readFileSync(pad)); return z.buffer.slice(z.byteOffset, z.byteOffset + z.byteLength); };
const afstand = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
/** n richtingen, gelijk verdeeld over een bol. */
const rondom = (n) => Array.from({ length: n }, (_, i) => { const h = 1 - (2 * i + 1) / n, r = Math.sqrt(1 - h * h), f = i * 2.39996323; return [r * Math.cos(f), h, r * Math.sin(f)]; });

/** Alle plekken in het raster waar een vloer ligt: per plek [x, y (oor), z]. */
export function vloeren(botsen) {
  const [nV, , S] = new Uint32Array(botsen, 0, 3), v = Float32Array.from(new Int16Array(botsen, 12, nV * 9), (x) => x / S), hoogtes = new Map(), stap = RASTER / 2;
  for (let i = 0; i < nV; i++) {
    const o = i * 9, [ax, ay, az, bx, by, bz, cx, cy, cz] = v.subarray(o, o + 9), d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz);
    if (Math.min(ay, by, cy) > HOOGST || Math.abs(d) < 1e-9) continue;
    for (let kx = Math.ceil(Math.max(GEBIED.van[0], Math.min(ax, bx, cx)) / stap); kx * stap <= Math.min(GEBIED.tot[0], Math.max(ax, bx, cx)); kx++) {
      for (let kz = Math.ceil(Math.max(GEBIED.van[2], Math.min(az, bz, cz)) / stap); kz * stap <= Math.min(GEBIED.tot[2], Math.max(az, bz, cz)); kz++) {
        const x = kx * stap, z = kz * stap, l1 = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / d, l2 = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / d, l3 = 1 - l1 - l2;
        if (l1 < -1e-3 || l2 < -1e-3 || l3 < -1e-3) continue;
        const y = l1 * ay + l2 * by + l3 * cy, k = sleutel(kx + 32768, kz + 32768);
        if (y <= HOOGST) (hoogtes.get(k) || hoogtes.set(k, []).get(k)).push(y);
      }
    }
  }
  const uit = [];
  for (const [k, rij] of hoogtes) {
    rij.sort((a, b) => b - a);
    let vorig = Infinity;
    for (const y of rij) { if (vorig - y < 1.9) continue; vorig = y; uit.push([(Math.floor(k / 65536) - 32768) * stap, y + OOR, ((k % 65536) - 32768) * stap]); }
  }
  return uit;
}

/** Zien deze paren plekken elkaar? */
function zichtbaar(kaart, paren) {
  const S = new Float32Array(paren.length * 8);
  paren.forEach(([a, b], i) => { const d = afstand(a, b); S.set([...a, Math.max(0.01, d - 0.01), (b[0] - a[0]) / d, (b[1] - a[1]) / d, (b[2] - a[2]) / d, 0], i * 8); });
  const r = kaart.raak(S);
  return paren.map((_, i) => r.t(i) < 0);
}

/** Kiest de luisterplekken. Geeft per plek { p, ruim }: ruim is de afstand tot de volgende plek. */
function kiesPlekken(kaart, botsen, zeg) {
  const alle = vloeren(botsen), R = rondom(96), S = new Float32Array(alle.length * R.length * 8);
  alle.forEach((p, i) => R.forEach((d, k) => S.set([...p, 60, ...d, 0], (i * R.length + k) * 8)));
  const raak = kaart.raak(S), goed = new Map();
  alle.forEach((p, i) => {
    let achter = 0, som = 0, dicht = 60, muur = 60, dak = 60;
    R.forEach((d, k) => { const j = i * R.length + k, t = raak.t(j), ver = t < 0 ? 60 : t; if (t >= 0 && t < 3 && raak.achter(j)) achter++; som += Math.min(ver, 30); dicht = Math.min(dicht, ver); if (d[1] > 0.9) dak = Math.min(dak, ver * d[1]); if (Math.abs(raak.n(j)[1]) < 0.5) muur = Math.min(muur, ver); });
    if (achter > 0.15 * R.length || dicht < 0.3) return;               // in een muur, of er vlak tegenaan
    // krap waar het klein is, en ook onder een laag dak: daar scheelt de galm van stap tot stap
    const ruim = Math.max(KLEINST, Math.min(GROOTST, (0.4 * som) / R.length, 2 + muur / 2, 1.2 + dak / 2)), vak = `${Math.floor(p[0] / RASTER)} ${Math.floor(p[2] / RASTER)} ${Math.round(p[1] / 2)}`, oud = goed.get(vak), waarde = Math.min(dicht, 1);
    if (!oud || waarde > oud.waarde + 0.05) goed.set(vak, { p, ruim, waarde });         // per vak van het raster de plek die het vrijst ligt
  });
  // eerst de plekken met een meter ruimte om zich heen. Vlak bij een muur klinkt het anders dan een stap verder: zo'n plek komt er alleen bij waar geen andere is
  const L = [...goed.values()].sort((a, b) => (b.waarde >= 1) - (a.waarde >= 1) || a.ruim - b.ruim), paren = [], wie = [];
  L.forEach((a, i) => L.forEach((b, j) => { if (j < i && afstand(a.p, b.p) < a.ruim * (a.waarde >= 1 ? 1 : KRAPPER)) { paren.push([a.p, b.p]); wie.push([i, j]); } }));
  const zie = zichtbaar(kaart, paren), buren = L.map(() => []);
  wie.forEach(([i, j], k) => { if (zie[k]) buren[i].push(j); });
  const mee = L.map(() => false);
  L.forEach((a, i) => { mee[i] = !buren[i].some((j) => mee[j]); });
  const gekozen = mee.filter(Boolean).length; schakels(kaart, L, mee);
  const uit = L.filter((_, i) => mee[i]);
  zeg(`${alle.length} plekken op een vloer, ${L.length} vrij, ${gekozen} gekozen en ${uit.length - gekozen} schakels ertussen`);
  return uit.map(({ p, ruim }) => ({ p, ruim }));
}

/** Kun je van de ene plek naar de andere lopen, dan moeten ook de gekozen plekken aan elkaar vast zitten: hierlangs vindt een geluid zijn weg om de hoek. Zet
 *  mee aan voor de schakels die ontbreken, zoals een plek in een deur of op de trap naar de tunnel. */
function schakels(kaart, L, mee) {
  const paren = [], wie = [], n = L.length, dicht = L.map(() => []);
  for (let i = 0; i < n; i++) for (let j = 0; j < i; j++) { const d = afstand(L[i].p, L[j].p); if (d < 4 || (mee[i] && mee[j] && d < 3 * Math.max(L[i].ruim, L[j].ruim))) { paren.push([L[i].p, L[j].p]); wie.push([i, j, d]); } }
  const zie = zichtbaar(kaart, paren), groep = L.map((_, i) => i), van = (i) => { while (groep[i] !== i) i = groep[i] = groep[groep[i]]; return i; };
  wie.forEach(([i, j, d], k) => { if (!zie[k]) return; if (d < 4) { dicht[i].push([j, d]); dicht[j].push([i, d]); } if (mee[i] && mee[j]) groep[van(i)] = van(j); });
  for (;;) {
    // van elke vrije plek naar de dichtstbijzijnde gekozen plek; waar twee losse stukken elkaar raken ligt de kortste schakel
    const ver = new Float64Array(n).fill(Infinity), terug = new Int32Array(n).fill(-1), rij = [];
    mee.forEach((m, i) => { if (m) { ver[i] = 0; rij.push(i); } });
    for (let k = 0; k < rij.length; k++) for (const [j, d] of dicht[rij[k]]) if (ver[rij[k]] + d < ver[j] - 1e-9) { ver[j] = ver[rij[k]] + d; terug[j] = rij[k]; rij.push(j); }
    const bron = (i) => { while (terug[i] >= 0) i = terug[i]; return i; };
    let best = null;
    for (let i = 0; i < n; i++) if (ver[i] < Infinity) for (const [j, d] of dicht[i]) if (j < i && ver[i] + ver[j] + d < (best?.[2] ?? Infinity) && van(bron(i)) !== van(bron(j))) best = [i, j, ver[i] + ver[j] + d];
    if (!best) return;
    for (let i of best) { if (i !== best[2]) for (; i >= 0; i = terug[i]) { if (terug[i] >= 0) groep[van(i)] = van(terug[i]); mee[i] = true; } }
    groep[van(best[0])] = van(best[1]);
  }
}

/** Welke plekken zien elkaar? Hiermee vindt de kijker de weg van een geluid om een hoek. Geeft per plek de buren. */
function verbind(kaart, L, zeg) {
  const paren = [], wie = [];
  L.forEach((a, i) => L.forEach((b, j) => { const d = afstand(a.p, b.p); if (j < i && d < 3 * Math.max(a.ruim, b.ruim)) { paren.push([a.p, b.p]); wie.push([i, j, d]); } }));
  const zie = zichtbaar(kaart, paren), buren = L.map(() => []);
  wie.forEach(([i, j, d], k) => { if (zie[k]) { buren[i].push([j, d]); buren[j].push([i, d]); } });
  zeg(`${paren.length} paren bekeken, ${zie.filter(Boolean).length} zien elkaar`);
  return buren.map((b) => b.sort((x, y) => x[1] - y[1]));
}

/** Verdeelt de plekken in zones: stukken van het station waar het ongeveer hetzelfde klinkt. Een zone loopt nooit door een muur. */
function maakZones(L, buren) {
  const stappen = 6, ver = new Float64Array(L.length).fill(Infinity), zone = new Int32Array(L.length).fill(-1);
  const vul = (start, z) => {                         // Dijkstra vanaf start; afstanden tellen in stappen van de plaatselijke tussenruimte
    const rij = [[0, start]]; if (ver[start] > 0) { ver[start] = 0; zone[start] = z; }
    while (rij.length) {
      let m = 0; for (let i = 1; i < rij.length; i++) if (rij[i][0] < rij[m][0]) m = i;
      const [d, i] = rij.splice(m, 1)[0];
      if (d > ver[i]) continue;
      for (const [j, l] of buren[i]) { const n = d + l / ((L[i].ruim + L[j].ruim) / 2); if (n < ver[j] - 1e-9) { ver[j] = n; zone[j] = z; rij.push([n, j]); } }
    }
  };
  let z = 0;
  for (;;) { let m = -1; for (let i = 0; i < L.length; i++) if (ver[i] > stappen && (m < 0 || ver[i] > ver[m])) m = i; if (m < 0) break; vul(m, z++); }
  return { zone, aantal: z };
}

/** De zone van elk blokje lucht: die van de plek die er het dichtst bij ligt zonder door een muur te gaan. */
function zoneKaart(L, zone, aantal, klank) {
  const cel = 0.5, N = [0, 1, 2].map((k) => Math.round((GEBIED.tot[k] - GEBIED.van[k]) / cel)), [NX, NY, NZ] = N, K = klank.kop, Z = new Uint8Array(NX * NY * NZ).fill(255);
  const vrij = (x, y, z) => {                         // binnen het klankmodel: staat er iets in dit blokje? Daarbuiten is het open lucht boven de grond
    const a = Math.round((GEBIED.van[0] - K.van[0]) / cel) + x, b = Math.round((GEBIED.van[1] - K.van[1]) / cel) + y, c = Math.round((GEBIED.van[2] - K.van[2]) / cel) + z;
    if (a < 0 || b < 0 || c < 0 || a >= K.N[0] || b >= K.N[1] || c >= K.N[2]) return GEBIED.van[1] + (y + 0.5) * cel > 0.2;
    const o = (b * K.N[2] + c) * K.N[0] + a; return !(klank.bezet[o >>> 5] & (1 << (o & 31)));
  };
  let rij = [];
  L.forEach(({ p }, i) => {
    const c = p.map((v, k) => Math.floor((v - GEBIED.van[k]) / cel));
    for (const [dx, dy, dz] of [[0, 0, 0], [0, -1, 0], [0, 1, 0], [1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1], [0, -2, 0], [1, -1, 0], [-1, -1, 0], [0, -1, 1], [0, -1, -1]]) {
      const x = c[0] + dx, y = c[1] + dy, z = c[2] + dz;
      if (x < 0 || y < 0 || z < 0 || x >= NX || y >= NY || z >= NZ || !vrij(x, y, z)) continue;
      const o = (y * NZ + z) * NX + x; if (Z[o] === 255) { Z[o] = zone[i]; rij.push(o); } return;
    }
  });
  for (let ronde = 0; ronde < 44 && rij.length; ronde++) {           // hoogstens 22 m van een plek af
    const volgende = [];
    for (const o of rij) {
      const x = o % NX, z = ((o / NX) | 0) % NZ, y = (o / NX / NZ) | 0;
      for (const [dx, dy, dz] of [[1, 0, 0], [-1, 0, 0], [0, 1, 0], [0, -1, 0], [0, 0, 1], [0, 0, -1]]) {
        const a = x + dx, b = y + dy, c = z + dz;
        if (a < 0 || b < 0 || c < 0 || a >= NX || b >= NY || c >= NZ) continue;
        const q = (b * NZ + c) * NX + a;
        if (Z[q] === 255 && vrij(a, b, c)) { Z[q] = Z[o]; volgende.push(q); }
      }
    }
    rij = volgende;
  }
  const inhoud = new Array(aantal).fill(0);
  for (const z of Z) if (z !== 255) inhoud[z] += cel ** 3;
  return { zones: Z, N, van: GEBIED.van, cel, inhoud };
}

/** Wat de videokaart per plek telde, in de drie toonhoogtes van de kijker en in bytes. */
export function pakGalm(L, buren, zone, zones, r, live, meer = {}) {
  const n = L.length, B = live.length, T = TIJDEN.length - 1, V = 9, byte = (x) => Math.max(0, Math.min(255, Math.round(x))), db = (x, [van, stap]) => byte((10 * Math.log10(Math.max(x, 1e-30)) - van) / stap);
  const u = { plek: new Int16Array(n * 3), ruim: new Uint8Array(n), zone: Uint8Array.from(zone), burental: new Uint8Array(n), buren: null, verloop: new Uint8Array(T * B * n), kant: new Int8Array(3 * n),
    ver: new Uint8Array(V * B * n), verkant: new Int8Array(V * 3 * n), elders: new Uint8Array(zones * B * n) };
  const vier = 4 * Math.PI, hoek = (s) => (s < 8 ? 0.2588 / 16 : (1 - 0.2588) / 2), richting = (v) => Math.round(v * 15);         // hoek: deel van de bol dat bij een windrichting hoort
  u.buren = Uint16Array.from(buren.flatMap((b, i) => { const l = b.map(([j]) => j).filter((j) => j < i).sort((x, y) => x - y); u.burental[i] = l.length; return l; }));
  for (let i = 0; i < n; i++) {
    const p = r.plek(i), gem = (l, f) => l.reduce((s, b) => s + f(b), 0) / l.length;
    L[i].p.forEach((x, k) => { u.plek[i * 3 + k] = Math.round(x * SCHAAL); }); u.ruim[i] = Math.round(L[i].ruim * 10);
    p.kant.forEach((x, k) => { u.kant[k * n + i] = richting(x); });
    live.forEach((l, b) => {
      staart(stukken(p, l, r)).forEach((e, k) => { u.verloop[(k * B + b) * n + i] = db(e * vier, DB); });
      for (let s = 0; s < V; s++) u.ver[(s * B + b) * n + i] = db(gem(l, (q) => p.ver(s, q)) / hoek(s), VER);
      for (let z = 0; z < zones; z++) u.elders[(z * B + b) * n + i] = db(gem(l, (q) => p.zone(z, q)) * vier, VER);
    });
    for (let s = 0; s < V; s++) { const v = p.verKant(s), e = p.ver(s, 3); for (let k = 0; k < 3; k++) u.verkant[(s * 3 + k) * n + i] = e > 0 ? richting(v[k] / e) : 0; }
  }
  return pakIn({ versie: 1, aantal: n, zones, schaal: SCHAAL, db: DB, dbver: VER, tijden: TIJDEN, ...meer }, u);
}
/** Energie per stuk van TIJDEN, gemiddeld over de octaven in l. Zonder wat na een kaats aankomt: dat rekent de kijker zelf uit, precies voor waar je
 *  staat. */
export function stukken(p, l, r) {
  const uit = new Float64Array(TIJDEN.length - 1), rijen = l.map((b) => p.rij(b, false)), vroeg = r.vakV * r.bakV;
  for (let k = 0; k < uit.length; k++) for (const [i, b] of l.entries()) {
    if (TIJDEN[k + 1] <= vroeg + 1e-6) for (let v = Math.round(TIJDEN[k] / r.bakV); v < Math.round(TIJDEN[k + 1] / r.bakV); v++) uit[k] += (p.strooi(b, v) + p.spiegel(b, v)) / l.length;
    else for (let v = Math.round(TIJDEN[k] / r.bakL); v < Math.min(r.vakL, Math.round(TIJDEN[k + 1] / r.bakL)); v++) uit[k] += rijen[i][v] / l.length;
  }
  return uit;
}

/** Komt er in de laatste stukken bijna geen straal meer aan, dan zegt de som daar niets. Het geluid sterft daar net zo snel verder weg als ervoor. */
function staart(E) {
  const T = nagalmtijd(E, TIJDEN), som = E.reduce((a, b) => a + b, 0), deel = (k) => 10 ** ((-6 * TIJDEN[k]) / T) - 10 ** ((-6 * TIJDEN[k + 1]) / T);
  if (T > 0) for (let k = 4; k < E.length; k++) if (E[k] < 1e-5 * som) E[k] = Math.max(E[k], (E[k - 1] * deel(k)) / Math.max(deel(k - 1), 1e-30));
  return E;
}
/** De bomen in groepen: daar ruist de wind door de bladeren. Per groep [x, y, z, breed, kroon]: het midden van de kronen, hoe breed de groep is (m) en hoe
 *  groot de kronen van opzij samen zijn (m2). */
function boomgroepen(pad) {
  const { vormen, planten: P } = leesPlanten(pad), bomen = [], groepen = [];
  for (let i = 0; i < P.length; i += 16) { const h = vormen[P[i + 12]].hoogte * Math.hypot(P[i + 2], P[i + 6], P[i + 10]); if (h > BOOMHOOG) bomen.push([P[i + 3], P[i + 7] + 0.65 * h, P[i + 11], 0.35 * h * h, h]); }
  for (const b of bomen.sort((a, c) => c[3] - a[3])) { const g = groepen.find((q) => Math.hypot(q[0][0] - b[0], q[0][2] - b[2]) < BOOM / 2); if (g) g.push(b); else groepen.push([b]); }
  return groepen.map((g) => {
    const kroon = g.reduce((s, b) => s + b[3], 0), m = [0, 1, 2].map((k) => g.reduce((s, b) => s + b[k] * b[3], 0) / kroon);
    return [...m, Math.max(...g.map((b) => 2 * Math.hypot(b[0] - m[0], b[2] - m[2]) + 0.6 * b[4])), kroon].map((v) => Math.round(v * 10) / 10);
  });
}

/** De geluiden uit geluid.toml, zoals de kijker ze krijgt. Verandert het model, dan kan een vaste plek ineens in een muur zitten: dan moet iemand kiezen. */
function geluidenVan({ geluid = {} }, R) {
  return Object.fromEntries(Object.entries(geluid).map(([naam, { bron, betrouwbaarheid, ...g }]) => {
    for (const p of g.plekken || []) { const vrij = Math.min(...rondom(200).map((r) => (R.straal(...p, ...r, 1) ? R.raak.t : 1))); if (vrij < 0.12) throw new Error(`geluid "${naam}" op ${p.join(', ')} zit in een muur of dak: kies een andere plek in geluid.toml`); }
    return [naam, g];
  }));
}

/** Staan de bedachte spullen uit geluid.toml binnen, en is het daar nog steeds leeg? Zo niet, dan is het gebouw veranderd en moet iemand kiezen. */
function keurInrichting({ inrichting = {}, rooster }, R) {
  for (const [naam, { dozen }] of Object.entries(inrichting)) for (const [van, tot] of dozen) {
    let buiten = 0, vloer = 0;
    for (let i = 0; i < 200; i++) {
      const p = van.map((v, k) => v + (tot[k] - v) * ((i * [0.754878, 0.569840, 0.4301597][k] + 0.5) % 1)), dicht = [[0, 1, 0], [1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1]].filter((r) => R.straal(...p, ...r, 60)).length;
      if (dicht < 5) buiten++;
      if (R.straal(...p, 0, -1, 0, 12) && p[1] - R.raak.t > rooster.grond_m + 0.45) vloer++;
    }
    if (buiten > 10) throw new Error(`[inrichting.${naam}] in geluid.toml: de doos van ${van} tot ${tot} steekt buiten het gebouw`);
    if (vloer > 60) throw new Error(`[inrichting.${naam}] in geluid.toml: er ligt nu een vloer in de doos van ${van} tot ${tot}. Staat de echte inrichting in het model, haal dit blok dan weg`);
  }
}

/** Welke platen van het klankmodel kan een straal raken? Vanaf alle plekken en vanaf losse punten tot 8 m hoog, alle kanten op. */
export function raakPlaten(R, L, Z, aantal) {
  const raak = new Uint8Array(aantal), D = rondom(3000), [NX, NY, NZ] = Z.N, bij = (p, stap, van) => { for (let k = van; k < D.length; k += stap) { let af = 0; for (let q = 0; q < 6; q++) { if (!R.straal(p[0] + D[k][0] * af, p[1] + D[k][1] * af, p[2] + D[k][2] * af, ...D[k], 300 - af)) break; if (R.raak.plaat >= 0) raak[R.raak.plaat] = 1; if (!R.laatDoor[R.raak.stof]) break; af += R.raak.t + 0.02; } } };
  L.forEach(({ p }) => bij(p, 1, 0));
  for (let o = 0, k = 0; o < Z.zones.length; o++) if (Z.zones[o] !== 255 && (o / NX / NZ) * Z.cel < 14 && k++ % 37 === 0) bij([o % NX, (o / NX / NZ) | 0, ((o / NX) | 0) % NZ].map((v, q) => Z.van[q] + (v + 0.5) * Z.cel), 47, k % 47);
  return raak;
}

/** Alles tot en met de plekken en zones: ook de toetsen gebruiken dit. */
export function bereidVoor(WERK, zeg = () => {}) {
  mkdirSync(WERK, { recursive: true });
  const UIT = resolve(process.env.THREE_UIT || join(THREE_MAP, 'uit')), DELEN = resolve(process.env.THREE_DELEN || join(THREE_MAP, 'delen'));
  const I = leesInstellingen(), manifest = JSON.parse(readFileSync(join(UIT, 'scene.json'), 'utf8')), stof = stofVan(I), kop = kopKlank(I), { gebouwd } = manifest, bij = join(DELEN, 'inhoud.json');
  if (existsSync(bij)) { const van = JSON.parse(readFileSync(bij, 'utf8')).gebouwd; if (van !== gebouwd) throw new Error(`THREE_UIT is de bouw van ${gebouwd}, THREE_DELEN die van ${van}: die horen niet bij elkaar`); }
  const soorten = Object.values(manifest.groepen).map((g) => stof(g.mat));          // eerst alle materialen langs: een onbekend materiaal moet meteen opvallen
  // tussenresultaten krijgen een merk in hun naam: verandert het model of een instelling, dan komt er een nieuwe
  const merk = (...wat) => createHash('sha1').update(JSON.stringify([...['buiten.glb', 'binnen.glb', 'scene.json'].map((f) => { const s = statSync(join(UIT, f)); return [s.size, s.mtimeMs]; }), soorten, ...wat])).digest('hex').slice(0, 10);
  const vol = join(WERK, `klank_${merk(kop, readFileSync(join(THREE_MAP, 'gereedschap', 'geluid', 'klankmodel.mjs'), 'utf8'))}.bin`);
  const groepen = function* () { for (const zone of ['buiten', 'binnen']) yield* leesGroepen(join(UIT, `${zone}.glb`), manifest, stof); };
  if (!existsSync(vol)) writeFileSync(vol, pakIn(kop, maakPlaten(groepen, kop, zeg)).in);
  const klank = uitgepakt(vol), kaart = videokaart(WERK, I, groepen, { naam: `vorm_${merk()}` }), L0 = kiesPlekken(kaart, uitgepakt(join(DELEN, 'botsen.bin')), zeg), buren0 = verbind(kaart, L0, zeg), { zone: zone0, aantal } = maakZones(L0, buren0);
  // plekken van een zone na elkaar: dat pakt beter in, en de videokaart krijgt gelijkmatige porties
  const volgorde = L0.map((_, i) => i).sort((a, b) => zone0[a] - zone0[b]), nieuw = []; volgorde.forEach((o, i) => { nieuw[o] = i; });
  const L = volgorde.map((o) => L0[o]), zone = volgorde.map((o) => zone0[o]), buren = volgorde.map((o) => buren0[o].map(([j, d]) => [nieuw[j], d]));
  if (aantal > 254) throw new Error(`${aantal} zones, dat zijn er te veel`);
  const Z = zoneKaart(L, zone, aantal, leesKlank(klank));
  zeg(`${aantal} zones, van ${Math.round(Math.min(...Z.inhoud))} tot ${Math.round(Math.max(...Z.inhoud))} m3`);
  return { I, kop, kaart, DELEN, klank, L, buren, zone, aantal, Z, gebouwd, grondstof: kop.grond[1] };
}

/** Zet de geluiden uit geluid.toml opnieuw in galm.bin. Hoe het station galmt verandert daar niet van. */
function ververs(DELEN) {
  const pad = join(DELEN, 'galm.bin'), G = leesKlank(uitgepakt(pad)), { velden, geluiden: was, ...kop } = G.kop, geluiden = geluidenVan(leesInstellingen(), maakRuimte(uitgepakt(join(DELEN, 'klank.bin'))));
  writeFileSync(pad, pakIn({ ...kop, geluiden }, Object.fromEntries(Object.keys(velden).map((naam) => [naam, G[naam]]))).in);
  const anders = [...new Set([...Object.keys(was), ...Object.keys(geluiden)])].filter((n) => JSON.stringify(was[n]) !== JSON.stringify(geluiden[n]));
  console.log(anders.length ? `opnieuw in galm.bin: ${anders.join(', ')}` : 'er is niets veranderd');
}

if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  if (process.argv[2] === 'geluiden') { ververs(resolve(process.env.THREE_DELEN || join(THREE_MAP, 'delen'))); process.exit(); }
  const WERK = process.argv[2], t0 = performance.now(), zeg = (s) => console.log(`${((performance.now() - t0) / 1000).toFixed(1).padStart(6)} s  ${s}`);
  if (!WERK) throw new Error('geef een werkmap op');
  const { I, kop, kaart, DELEN, klank, L, buren, zone, aantal, Z, gebouwd, grondstof } = bereidVoor(WERK, zeg), R = maakRuimte(klank), geluiden = geluidenVan(I, R);
  keurInrichting(I, R);
  const taken = L.map((l, i) => ({ p: l.p, zone: zone[i], bol: bolVan(l.ruim) })), r = kaart.plekken(taken, Z, { ...REKEN, grondstof }), meer = L.map(() => []);
  // In een hal kaatst elke straal wel honderd keer en is het toeval klein. Buiten vliegen de meeste meteen weg: daar scheelt het meer, maar kost de som ook
  // minder. Doe hem daar dus vaker
  VAKER.forEach(([tot, rondes], k) => {
    const van = k ? VAKER[k - 1][0] : 0, wie = L.map((_, i) => i).filter((i) => { const q = r.plek(i).kaatsen / REKEN.stralen; return q >= van && q < tot; });
    if (!wie.length) return;
    const e = kaart.plekken(wie.map((i) => taken[i]), Z, { ...REKEN, grondstof, rondes, zaad: 2 + k });
    wie.forEach((i, j) => { for (let q = 0; q < rondes; q++) meer[i].push(e.ruw(j, q)); });
    zeg(`${wie.length} plekken met minder dan ${tot} kaatsen per straal: nog ${rondes} keer`);
  });
  const schrijf = (naam, { ruw, in: klein }) => { writeFileSync(join(DELEN, naam), klein); zeg(`${naam}: ${(klein.length / 1e3).toFixed(0)} kB, uitgepakt ${(ruw.length / 1e6).toFixed(2)} MB`); };
  const bomen = boomgroepen(join(DELEN, 'planten_l_0.bin'));
  zeg(`${bomen.length} groepen bomen, ${Object.keys(geluiden).length} soorten geluid`);
  schrijf('galm.bin', pakGalm(L, buren, zone, aantal, { ...r, plek: (i) => r.plek(i, meer[i]) }, I.banden.live, { gebouwd, bomen, geluiden }));        // gebouwd: zie geluidBij in delen_site.mjs
  const K = leesKlank(klank), dun = dunUit(K, raakPlaten(R, L, Z, K.stof.length / 2));
  zeg(`${dun.stof.length / 2} van de ${K.stof.length / 2} platen kan een straal raken`);
  schrijf('klank.bin', pakIn({ ...kop, gebouwd }, dun));
}
