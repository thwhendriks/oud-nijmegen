// Pakt het volledige model in delen in, voor de kijker met WebGPU (web/volledig/).
//
//   node delen.mjs alles             maakt alle data: de vier stappen hieronder (volledig.sh doet eerst de bouw en het licht)
//   node delen.mjs vorm buiten       rekent de blokjes en hun niveaus uit; ook voor "vorm binnen" (3 GB werkgeheugen)
//   node delen.mjs pagina            verdeelt ze over pagina's en schrijft vorm_*.bin en blokjes.bin
//   node delen.mjs ktx               zet de beelden om naar KTX2, voor de videokaart; wat niet veranderd is komt uit three/cache/ktx2
//   node delen.mjs texturen          bundelt die beelden, de planten en de rondom-beelden, en schrijft inhoud.json
//   node delen.mjs keur              hoort het geluid (geluid/galm.mjs) bij dit model? Zo niet, dan stopt hij; "site" kijkt er ook naar
//   node delen.mjs site              zet de pagina met die data in THREE_SITE/volledig, geknipt in kleine bestanden (delen_site.mjs)
//
// In:  THREE_UIT (de volledige bouw: scene.json, *.glb, tex/ en licht/ van licht_opslag.py), THREE_LICHT (kanten.bin van het lichtprogramma) en
//      THREE_SITE/data (planten.bin van pak.mjs)
// Uit: THREE_DELEN (standaard three/delen) en THREE_SITE/volledig
//
// De gewone kijker laadt het model in één keer. Hier staat het in pagina's van 128 kB, met daarin blokjes van hoogstens 128
// driehoeken en 256 hoekpunten. De browser haalt alleen op wat hij op deze plek nodig heeft, van grof naar fijn, en gooit weer
// weg wat uit de buurt is. Alles wat bij dezelfde vereenvoudiging hoort (niveaus.mjs) zit in één eenheid en dus in één pagina:
// is die er nog niet, dan blijft het grovere niveau staan en zie je geen gat.
//
// Een hoekpunt kost 12 tot 20 bytes (in de gewone kijker 28 tot 36):
//   woord 0   x en y, 16 bits, in stappen van de groep vanaf de hoek van het blokje
//   woord 1   z 16 bits, normaal 2 x 8 bits (octaëder)
//   woord 2   textuurcoördinaat 2 x 16 bits, alleen met een textuur
//   dan       lichtkaart: 2 x 15 bits; of licht per punt: helderheid als logaritme (9 bits), kleur (2 x 7) en deel zon (7).
//             De bovenste twee bits zijn de betrouwbaarheid
import { oppervlak } from '../web/volledig/reflecties.js';
import { execFileSync } from 'node:child_process';
import { closeSync, existsSync, mkdirSync, openSync, readdirSync, readFileSync, rmSync, writeFileSync, writeSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { deflateRawSync } from 'node:zlib';

const HIER = dirname(fileURLToPath(import.meta.url));
const THREE_MAP = join(HIER, '..');
const UIT = resolve(process.env.THREE_UIT || join(THREE_MAP, 'uit'));
const SITE = resolve(process.env.THREE_SITE || join(THREE_MAP, 'site'));
const DELEN = resolve(process.env.THREE_DELEN || join(THREE_MAP, 'delen'));
const LICHT = resolve(process.env.THREE_LICHT || join(THREE_MAP, 'licht'));      // van het lichtprogramma: kanten.bin, welke driehoeken een bezoeker ziet
const TUSSEN = join(DELEN, 'tussen');           // per groep de blokjes, zodat het verdelen over pagina's los te herhalen is

export const PAGINA = 128 * 1024;               // bytes op de videokaart
const BESTAND = 30e6;                           // geen bestand groter dan dit (de besloten proefpagina staat 32 MB toe)
const STAP = 1 / 4096, STAP_UV = 1 / 2048;      // m: fijnste raster voor plek en textuur
const MAX_PUNTEN = 256, MAX_DRIE = 128;
const LANG = 15.8;                              // m: langere driehoeken en blokjes gaan in stukken, dan past het fijnste raster overal in 16 bits
// De niveaus worden in rondes gemaakt, telkens per vak: [maat van een vak, hoeveel een niveau hoogstens mag afwijken] in m. Een groep is zo slecht
// als zijn slechtste stuk. Zonder grens sleepte een spijl die wegviel de vlakke wand ernaast mee, en dan moest alles fijn blijven. Nu wacht zo'n stuk
// op een latere ronde. Op 5 tot 30 cm scheelt dat de helft tot twee derde van de driehoeken (25-12-2026).
const RONDES = [[12, 0.005], [12, 0.01], [12, 0.02], [12, 0.04], [12, 0.1], [24, 0.3], [48, 0.8], [96, 2]];

const manifestVan = () => JSON.parse(readFileSync(join(UIT, 'scene.json'), 'utf8'));
/** planten.bin: een kop in JSON met daarachter de tabellen (zie bouwlib/three_planten.py). */
export function leesPlanten(pad) {
  const b = readFileSync(pad), n = b.readUInt32LE(0), T = { Uint8Array, Int8Array, Uint16Array, Int16Array, Uint32Array, Float32Array };
  const lees = (o) => {
    if (Array.isArray(o)) return o.map(lees);
    if (o && typeof o === 'object') return 'plaats' in o && T[o.soort] ? new T[o.soort](b.buffer.slice(b.byteOffset + 4 + n + o.plaats, b.byteOffset + 4 + n + o.plaats + o.aantal * T[o.soort].BYTES_PER_ELEMENT)) : Object.fromEntries(Object.entries(o).map(([k, v]) => [k, lees(v)]));
    return o;
  };
  return lees(JSON.parse(b.subarray(4, 4 + n).toString('utf8')));
}
const macht2 = (x) => 2 ** Math.ceil(Math.log2(x));

// ---------------------------------------------------------------- vorm: blokjes en niveaus per groep
/**
 * Geeft hoekpunten die in ander steen verstopt zitten het licht van wat ernaast te zien is. Bij het bakken krijgt zo'n punt meestal "geen licht bekend",
 * en dan vult licht_opslag.py het aan. Tussen de losse bladeren van een kapiteel lukt dat niet: daar telt het als een plek waar bijna geen licht is. Het
 * punt zelf zie je niet, maar de lijst onder de gaanderij van de hal loopt door het kapiteel heen. Op elk grover niveau, met minder punten, werd die lijst
 * daardoor over zijn hele lengte zwart (27-12-2026).
 * Verstopt is een punt aan een driehoek die niemand ooit ziet (kanten.bin van achterkanten.mjs) en die minstens RAND lang is: een kleinere kan bij dat
 * tellen gemist zijn. Van de driehoeken die wel te zien zijn gaat het licht stap voor stap naar binnen, alleen waar het lichter is dan wat er stond.
 * gezien: per driehoek of iemand hem ziet.
 */
const RAND = 0.08;      // m
function verstopt(naam, vc, idx, pos, gezien) {
  const n = vc.length, uit = vc.slice(), dicht = new Uint8Array(n), bron = new Uint8Array(n);
  const ver = (a, b) => Math.hypot(pos[a * 3] - pos[b * 3], pos[a * 3 + 1] - pos[b * 3 + 1], pos[a * 3 + 2] - pos[b * 3 + 2]);
  for (let t = 0; t < idx.length; t += 3) {
    const [a, b, c] = [idx[t], idx[t + 1], idx[t + 2]];
    if (gezien[t / 3]) bron[a] = bron[b] = bron[c] = 1;
    else if (Math.max(ver(a, b), ver(b, c), ver(c, a)) >= RAND) dicht[a] = dicht[b] = dicht[c] = 1;
  }
  // de buren van elk verstopt punt, langs de randen van de driehoeken
  const begin = new Uint32Array(n + 1);
  for (const v of idx) if (dicht[v]) begin[v + 1] += 2;
  for (let i = 0; i < n; i++) { begin[i + 1] += begin[i]; if (dicht[i]) bron[i] = 0; }
  const vol = begin.slice(), lijst = new Uint32Array(begin[n]), buren = (a) => lijst.subarray(begin[a], begin[a + 1]);
  for (let t = 0; t < idx.length; t += 3) for (let h = 0; h < 3; h++) {
    const a = idx[t + h];
    if (dicht[a]) { lijst[vol[a]++] = idx[t + ((h + 1) % 3)]; lijst[vol[a]++] = idx[t + ((h + 2) % 3)]; }
  }
  let punten = 0, rand = [];
  for (let i = 0; i < n; i++) if (dicht[i] && buren(i).some((b) => bron[b])) rand.push(i);
  while (rand.length) {
    // het gemiddelde van de buren die al licht hebben. De helderheid is een logaritme, net als in de kijker
    const nieuw = rand.map((a) => {
      const l = [...buren(a)].filter((b) => bron[b]).map((b) => uit[b]), midden = (schuif, m) => Math.round(l.reduce((som, x) => som + ((x >>> schuif) & m), 0) / l.length) << schuif;
      return midden(0, 511) > (uit[a] & 511) ? (midden(0, 511) | midden(9, 127) | midden(16, 127) | midden(23, 127)) >>> 0 : uit[a];
    });
    const verder = new Set();
    rand.forEach((a, i) => { if (uit[a] !== nieuw[i]) punten++; uit[a] = nieuw[i]; bron[a] = 1; });
    for (const a of rand) for (const b of buren(a)) if (dicht[b] && !bron[b]) verder.add(b);
    rand = [...verder];
  }
  if (punten) console.log(`  ${naam}: ${punten} verstopte punten kregen het licht van wat ernaast te zien is`);
  return uit;
}

async function vorm(zone) {
  const { MeshoptClusterizer } = await import('meshoptimizer');
  const { maakPerVak, metErbij, bijFout, klaar } = await import('./niveaus.mjs'), { leesZone } = await import('./vorm_lezen.mjs');
  await klaar;
  const manifest = manifestVan(), detail = manifest.detail || {}, licht = JSON.parse(readFileSync(join(UIT, 'licht', 'licht.json'), 'utf8'));
  mkdirSync(TUSSEN, { recursive: true });
  const K = JSON.parse(readFileSync(join(LICHT, 'kanten.json'), 'utf8')).groepen, geteld = readFileSync(join(LICHT, 'kanten.bin'));
  const kanten = (naam, aantal) => {      // per driehoek of een bezoeker hem ooit van voren ziet; de achterkanten erachter zijn er juist omdat je ze ziet
    const k = K.findIndex((q) => q.naam === naam), van = K.slice(0, Math.max(k, 0)).reduce((s, q) => s + q.drie, 0), uit = new Uint8Array(aantal).fill(1);
    if (k >= 0) for (let t = 0; t < K[k].drie; t++) uit[t] = geteld.readUInt32LE((van + t) * 8) ? 1 : 0;
    return uit;
  };
  const pl = leesPlanten(join(SITE, 'data', 'planten.bin'));      // de echte bomen en struiken; de lichte beplanting uit het model gaat eruit
  for (const g of await leesZone(UIT, zone, manifest)) {
    const { naam, info, pos, nor, uv1, betr } = g, n = pos.length / 3, doel = join(TUSSEN, `${naam}.json`);
    if (pl.verberg.includes(info.mat)) { rmSync(doel, { force: true }); rmSync(doel.replace('.json', '.bin'), { force: true }); continue; }
    if (existsSync(doel) && !process.argv.includes('--opnieuw')) continue;
    const t0 = Date.now();
    const tegel = info.soort === 'glas' ? oppervlak(info, manifest.materialen[info.mat]).lood : !!manifest.materialen[info.mat]?.tegel;
    const uv = tegel ? g.uv.map((x) => Math.round(x / STAP_UV) * STAP_UV) : null;
    let vc = null;
    if (info.soort === 'vc') {
      const b = readFileSync(join(UIT, 'licht', `vc_${naam}.bin`));
      vc = new Uint32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length));
      if (vc.length !== n) throw new Error(`${naam}: het licht hoort bij een andere vorm`);
      // alleen in de hal: buiten is deze fout niet te zien, en het donkere randje waar een dwarsligger in het grind ligt hoort daar juist
      if (zone === 'binnen') vc = verstopt(naam, vc, g.idx, pos, kanten(naam, g.idx.length / 3));
    }
    // wat op zijn plek bovenop een ander vlak hoort (voorrang.py): in eigen blokjes, zonder niveaus
    const pad = join(UIT, 'licht', `voor_${naam}.bin`), voor = existsSync(pad) ? readFileSync(pad) : null, apart = new Map(), houd = voor && new Uint8Array(n);
    if (voor && voor.length !== g.idx.length / 3) throw new Error(`${naam}: de voorrang hoort bij een andere vorm`);
    if (voor) g.idx.forEach((v, i) => { const k = voor[(i / 3) | 0]; if (k) { houd[v] = 1; if (apart.has(k)) apart.get(k).push(v); else apart.set(k, [v]); } });
    const idx = voor ? g.idx.filter((_, i) => !voor[(i / 3) | 0]) : g.idx;

    // de blokjes: met niveaus voor de grote groepen met licht per punt, anders alleen in stukken
    let blokjes = [], groepen = [[0, 0, 0, 0, 0]], lijst = idx, fijnst = idx.length / 3, erbij = [];
    const inStukken = (l, voor) => {
      const b = MeshoptClusterizer.buildMeshlets(l, pos, 3, 255, MAX_DRIE, 0.25);
      for (let m = 0; m < b.meshletCount; m++) {
        const [vo, to, , nt] = b.meshlets.subarray(m * 4, m * 4 + 4), h = new Uint32Array(nt * 3);
        for (let i = 0; i < nt * 3; i++) h[i] = b.vertices[vo + b.triangles[to + i]];
        blokjes.push({ hoeken: h, zelf: 0, ouder: -1, voor });
      }
    };
    const wijzer = /_wijzer_/.test(naam);
    if (vc && !wijzer && !detail.heel?.includes(info.mat) && idx.length / 3 >= (detail.min_driehoeken ?? 2000)) {
      // een hoekpunt mag weg als het licht er ongeveer hetzelfde is: 4 mm afwijking per stop licht, 1 cm voor alles of niets aan zon
      const attr = new Float32Array(n * 5), stops = licht.groepen[naam].hoog - licht.groepen[naam].laag;
      for (let i = 0; i < n; i++) { for (let k = 0; k < 3; k++) attr[i * 5 + k] = nor[i * 3 + k]; attr[i * 5 + 3] = ((vc[i] & 511) / 511) * stops; attr[i * 5 + 4] = ((vc[i] >>> 23) & 127) / 127; }
      const r = maakPerVak({ indices: idx, pos, attr, nAttr: 5, rondes: RONDES, gewichten: [0.006, 0.006, 0.006, 0.004, 0.01], blok: MAX_DRIE, fijnsteFout: info.ornament ? 0 : (detail.fijnste_fout_mm ?? 0.4) / 1000, verlies: detail.verlies ?? 0, open: detail.open ?? 0, houd });
      groepen = r.groepen; lijst = r.indices; fijnst = r.fijnst; erbij = r.erbij;
      blokjes = r.blokjes.map((b) => ({ hoeken: lijst.subarray(b.start, b.start + b.tel), zelf: b.zelf, ouder: b.ouder, voor: 0 }));
      console.log(`  ${naam}: ${idx.length / 3} driehoeken, fijnst ${r.fijnst}, bij 10/30/100 mm ${[0.01, 0.03, 0.1].map((x) => bijFout(r, x)).join('/')}`);
    } else if (idx.length) inStukken(idx, 0);
    for (const [k, l] of apart) { inStukken(Uint32Array.from(l), k); fijnst += l.length / 3; }
    const met = (l, maat) => metErbij(l, maat, erbij);
    writeFileSync(doel, JSON.stringify(schrijfGroep({ naam, zone, info, tegel, pos: metErbij(pos, 3, erbij, true), nor: met(nor, 3), uv: met(uv, 2), uv1: met(uv1, 2), vc: met(vc, 1), betr: met(betr, 1), blokjes, groepen, fijnst, bounds: (h, p) => MeshoptClusterizer.computeClusterBounds(h, p, 3) })));
    console.log(`${naam}: ${blokjes.length} blokjes, ${((Date.now() - t0) / 1000).toFixed(1)} s`);
  }
}

function octa(x, y, z) {
  const s = Math.abs(x) + Math.abs(y) + Math.abs(z) || 1;
  let a = x / s, b = y / s;
  if (z < 0) { const c = a; a = (1 - Math.abs(b)) * (c < 0 ? -1 : 1); b = (1 - Math.abs(c)) * (b < 0 ? -1 : 1); }
  // de beste van vier afrondingen: scheelt de helft van de hoekfout. 127 is nul, zodat rechte vlakken precies kloppen.
  const l = Math.hypot(x, y, z) || 1;
  let beste = 0, w = -2;
  for (let i = 0; i < 4; i++) {
    const p = Math.min(254, Math.max(0, Math.floor((a + 1) * 127) + (i & 1))), q = Math.min(254, Math.max(0, Math.floor((b + 1) * 127) + (i >> 1)));
    let nx = p / 127 - 1, ny = q / 127 - 1;
    const nz = 1 - Math.abs(nx) - Math.abs(ny);
    if (nz < 0) { const c = nx; nx = (1 - Math.abs(ny)) * (c < 0 ? -1 : 1); ny = (1 - Math.abs(c)) * (ny < 0 ? -1 : 1); }
    const d = (nx * x + ny * y + nz * z) / (Math.hypot(nx, ny, nz) * l);
    if (d > w + 1e-9) { w = d; beste = p | (q << 8); }
  }
  return beste;
}

// Het langste blokje bepaalt het raster van de hele groep. Daarom gaat elke rand die langer is dan LANG door midden (de planken van de
// kap zijn 112 m), en daarna elk blokje dat van alles bevat wat ver uit elkaar ligt, zoals letters over een perron van 370 m. Zo staat
// elk punt op een kwart millimeter: grover, en het natuursteen (een halve centimeter voor de baksteen) viel er hier en daar achter weg.
// Of een rand door midden gaat hangt alleen af van zijn twee eindpunten: buren krijgen hetzelfde nieuwe punt, dus geen kieren.
function kortRanden(blokjes, velden) {
  const pos = velden.pos[0], n = pos.length / 3, nieuw = [], midden = new Map(), extra = [];
  const plek = (i, k) => (i < n ? pos[i * 3 + k] : extra[i - n][k]);
  const lengte = (a, b) => Math.max(Math.abs(plek(a, 0) - plek(b, 0)), Math.abs(plek(a, 1) - plek(b, 1)), Math.abs(plek(a, 2) - plek(b, 2)));
  const tussen = (a, b) => {
    const s = a < b ? `${a},${b}` : `${b},${a}`;
    if (!midden.has(s)) { midden.set(s, n + nieuw.length); nieuw.push([a, b]); extra.push([0, 1, 2].map((k) => Math.fround((plek(a, k) + plek(b, k)) / 2))); }
    return midden.get(s);
  };
  const uit = blokjes.map((b) => {
    const hoeken = [], werk = [];
    for (let t = 0; t < b.hoeken.length; t += 3) {
      werk.push([b.hoeken[t], b.hoeken[t + 1], b.hoeken[t + 2]]);
      while (werk.length) {
        const [x, y, z] = werk.pop(), l = [lengte(x, y), lengte(y, z), lengte(z, x)], m = Math.max(...l);
        if (m <= LANG) { hoeken.push(x, y, z); continue; }
        const [a, c, d] = m === l[0] ? [x, y, z] : m === l[1] ? [y, z, x] : [z, x, y], q = tussen(a, c);
        werk.push([a, q, d], [q, c, d]);
      }
    }
    return { ...b, hoeken };
  });
  if (!nieuw.length) return { blokjes: uit, ...Object.fromEntries(Object.entries(velden).map(([k, v]) => [k, v[0]])) };
  const groter = ([bron, maat]) => {
    if (!bron) return null;
    const a = new Float32Array(bron.length + nieuw.length * maat);
    a.set(bron);
    nieuw.forEach(([p, q], i) => { for (let k = 0; k < maat; k++) a[bron.length + i * maat + k] = (a[p * maat + k] + a[q * maat + k]) / 2; });
    return a;
  };
  return { blokjes: uit, ...Object.fromEntries(Object.entries(velden).map(([k, v]) => [k, groter(v)])) };
}
function kort(b, pos) {
  const klaar = [], werk = [b.hoeken];
  while (werk.length) {
    const h = werk.pop();
    let as = -1, ver = LANG, midden = 0;
    for (let k = 0; k < 3; k++) {
      let lo = Infinity, hi = -Infinity;
      for (const i of h) { const x = pos[i * 3 + k]; if (x < lo) lo = x; if (x > hi) hi = x; }
      if (hi - lo > ver) { ver = hi - lo; midden = (lo + hi) / 2; as = k; }
    }
    const delen = [[], []];
    if (as >= 0) for (let t = 0; t < h.length; t += 3) delen[pos[h[t] * 3 + as] + pos[h[t + 1] * 3 + as] + pos[h[t + 2] * 3 + as] < midden * 3 ? 0 : 1].push(h[t], h[t + 1], h[t + 2]);
    if (delen[0].length && delen[1].length) werk.push(...delen); else klaar.push({ ...b, hoeken: h });
  }
  return klaar;
}

/** Het licht per punt los: helderheid, rood, groen en deel zon. Zo is het midden van een rand ook echt het midden. */
const los = (vc) => { const uit = new Float32Array(vc.length * 4); for (let i = 0; i < vc.length; i++) uit.set([vc[i] & 511, (vc[i] >>> 9) & 127, (vc[i] >>> 16) & 127, (vc[i] >>> 23) & 127], i * 4); return uit; };

// Schrijft de punten en hoeken van een groep in de kleine vorm, en geeft terug wat er per blokje over te weten is.
function schrijfGroep({ naam, zone, info, tegel, groepen, fijnst, bounds, ...in_ }) {
  const { pos, nor, uv, uv1, vc, betr, blokjes: stukken } = kortRanden(in_.blokjes, { pos: [in_.pos, 3], nor: [in_.nor, 3], uv: [in_.uv, 2], uv1: [in_.uv1, 2], vc: [in_.vc && los(in_.vc), 4], betr: [in_.betr, 1] });
  const blokjes = stukken.flatMap((b) => kort(b, pos));
  // het raster: zo fijn als kan, maar het grootste blokje moet in 16 bits passen. Binnen een groep overal hetzelfde: geen kieren.
  const maat = [0, 0, 0], maatUv = [0, 0];
  const grens = (h, bron, k, stap) => { let lo = Infinity, hi = -Infinity; for (const i of h) { const x = bron[i * stap + k]; if (x < lo) lo = x; if (x > hi) hi = x; } return [lo, hi]; };
  for (const b of blokjes) {
    for (let k = 0; k < 3; k++) { const [lo, hi] = grens(b.hoeken, pos, k, 3); maat[k] = Math.max(maat[k], hi - lo); }
    if (uv) for (let k = 0; k < 2; k++) { const [lo, hi] = grens(b.hoeken, uv, k, 2); maatUv[k] = Math.max(maatUv[k], hi - lo); }
  }
  // Kleine ornamenten hebben een eigen groep. Ook op het fijnste niveau blijven hun sneden gescheiden.
  const minimum = info.ornament ? 1 / 65536 : STAP;
  const stap = maat.map((m) => Math.max(minimum, macht2(Math.max(1e-9, m / 65000)))), stapUv = maatUv.map((m) => Math.max(STAP_UV, macht2(Math.max(1e-9, m / 65000))));
  const woorden = 2 + (uv ? 1 : 0) + (uv1 || vc ? 1 : 0);
  const n = pos.length / 3;
  const R = new Int32Array(n * 3), RU = uv ? new Int32Array(n * 2) : null, O = new Uint16Array(n), L = new Uint32Array(n);
  for (let i = 0; i < n; i++) {
    for (let k = 0; k < 3; k++) R[i * 3 + k] = Math.round(pos[i * 3 + k] / stap[k]);
    if (uv) for (let k = 0; k < 2; k++) RU[i * 2 + k] = Math.round(uv[i * 2 + k] / stapUv[k]);
    O[i] = octa(nor[i * 3], nor[i * 3 + 1], nor[i * 3 + 2]);
    const b = Math.max(0, Math.min(3, Math.round(betr[i])));
    if (uv1) L[i] = (Math.max(0, Math.min(32767, Math.round(uv1[i * 2] * 32767))) | (Math.max(0, Math.min(32767, Math.round(uv1[i * 2 + 1] * 32767))) << 15) | (b << 30)) >>> 0;
    if (vc) L[i] = (Math.round(vc[i * 4]) | (Math.round(vc[i * 4 + 1]) << 9) | (Math.round(vc[i * 4 + 2]) << 16) | (Math.round(vc[i * 4 + 3]) << 23) | (b << 30)) >>> 0;
  }
  // punten die in de kleine vorm gelijk zijn, worden één punt
  let ruimte = 1; while (ruimte < n * 2) ruimte *= 2;
  const tabel = new Int32Array(ruimte).fill(-1), een = new Uint32Array(n);
  const gelijk = (a, b) => R[a * 3] === R[b * 3] && R[a * 3 + 1] === R[b * 3 + 1] && R[a * 3 + 2] === R[b * 3 + 2] && O[a] === O[b] && L[a] === L[b] && (!RU || (RU[a * 2] === RU[b * 2] && RU[a * 2 + 1] === RU[b * 2 + 1]));
  for (let i = 0; i < n; i++) {
    let h = Math.imul(R[i * 3], 73856093) ^ Math.imul(R[i * 3 + 1], 19349663) ^ Math.imul(R[i * 3 + 2], 83492791) ^ Math.imul(O[i], 2654435761) ^ Math.imul(L[i], 40503);
    h = (h ^ (h >>> 15)) & (ruimte - 1);
    while (tabel[h] >= 0 && !gelijk(tabel[h], i)) h = (h + 1) & (ruimte - 1);
    if (tabel[h] < 0) tabel[h] = i;
    een[i] = tabel[h];
  }

  const P = [], H = [], uit = [];
  let plekP = 0, plekH = 0;
  const schrijf = (hoeken, zelf, ouder, voor) => {
    const nr = new Map(), punten = [], drie = [];
    for (let t = 0; t < hoeken.length; t += 3) {
      const [a, b, c] = [een[hoeken[t]], een[hoeken[t + 1]], een[hoeken[t + 2]]];
      // op dit raster een streep: niet te zien
      const zelfde = (i, j) => R[i * 3] === R[j * 3] && R[i * 3 + 1] === R[j * 3 + 1] && R[i * 3 + 2] === R[j * 3 + 2];
      if (zelfde(a, b) || zelfde(b, c) || zelfde(a, c)) continue;
      drie.push(a, b, c);
      for (const q of [a, b, c]) if (!nr.has(q)) { nr.set(q, punten.length); punten.push(q); }
    }
    if (!drie.length) return;
    if (punten.length > MAX_PUNTEN) {        // te veel losse randen: in tweeën, met dezelfde plaats in de niveaus
      const half = Math.ceil(drie.length / 6) * 3;
      schrijf(drie.slice(0, half), zelf, ouder, voor); schrijf(drie.slice(half), zelf, ouder, voor);
      return;
    }
    const lo = [Infinity, Infinity, Infinity], loU = [Infinity, Infinity], p = new Float32Array(punten.length * 3);
    punten.forEach((q, i) => {
      for (let k = 0; k < 3; k++) { lo[k] = Math.min(lo[k], R[q * 3 + k]); p[i * 3 + k] = R[q * 3 + k] * stap[k]; }
      if (RU) for (let k = 0; k < 2; k++) loU[k] = Math.min(loU[k], RU[q * 2 + k]);
    });
    const w = new Uint32Array(punten.length * woorden);
    punten.forEach((q, i) => {
      let o = i * woorden;
      w[o++] = ((R[q * 3] - lo[0]) | ((R[q * 3 + 1] - lo[1]) << 16)) >>> 0;
      w[o++] = ((R[q * 3 + 2] - lo[2]) | (O[q] << 16)) >>> 0;
      if (RU) w[o++] = ((RU[q * 2] - loU[0]) | ((RU[q * 2 + 1] - loU[1]) << 16)) >>> 0;
      if (uv1 || vc) w[o++] = L[q];
    });
    const lokaal = new Uint32Array(drie.map((q) => nr.get(q))), bd = bounds(lokaal, p);
    const h = new Uint8Array(Math.ceil(drie.length / 4) * 4);
    h.set(lokaal);
    P.push(Buffer.from(w.buffer)); H.push(Buffer.from(h.buffer));
    uit.push({ p: plekP, np: punten.length, h: plekH, nd: drie.length / 3, zelf, ouder, o: lo.map((x, k) => x * stap[k]), u: RU ? loU.map((x, k) => x * stapUv[k]) : [0, 0], bol: [bd.centerX, bd.centerY, bd.centerZ, bd.radius], kegel: [bd.coneAxisX, bd.coneAxisY, bd.coneAxisZ, bd.coneCutoff], voor });
    plekP += w.byteLength; plekH += h.byteLength;
  };
  for (const b of blokjes) schrijf(b.hoeken, b.zelf, b.ouder, b.voor);
  writeFileSync(join(TUSSEN, `${naam}.bin`), Buffer.concat([...P, ...H]));
  const rond = (x) => Math.round(x * 1e5) / 1e5;
  return {
    naam, zone, woorden, stap, stapUv, uv: !!uv, fijnst, bytesP: plekP, bytesH: plekH, groepen: groepen.map((g) => g.map(rond)),
    blokjes: uit.map((b) => [b.p, b.np, b.h, b.nd, b.zelf, b.ouder, ...b.o, ...b.u, ...b.bol.map(rond), ...b.kegel.map(rond), b.voor]),
  };
}

// ---------------------------------------------------------------- pagina's
const spreid = (v) => { let x = v & 1023; x = (x | (x << 16)) & 0x30000ff; x = (x | (x << 8)) & 0x300f00f; x = (x | (x << 4)) & 0x30c30c3; return (x | (x << 2)) & 0x9249249; };
const morton = (x, y, z) => spreid(Math.max(0, Math.min(1023, (x + 256) * 2))) | (spreid(Math.max(0, Math.min(1023, (y + 16) * 8))) << 1) | (spreid(Math.max(0, Math.min(1023, (z + 256) * 2))) << 2);

/** De doos om alles wat bij een vereenvoudiging hoort, met de dozen van de fijnere niveaus erin. Een doos past veel beter om een lange
 *  gevel dan een bol: daarmee weet de kijker hoe ver je er echt vandaan staat. Elke doos is iets ruimer dan wat erin zit. */
function dozen(g, bytes, basis, doos) {
  for (let i = 1; i < g.groepen.length; i++) doos.push([Infinity, Infinity, Infinity, -Infinity, -Infinity, -Infinity]);
  for (const b of [...g.blokjes].sort((p, q) => p[5] - q[5])) {           // op ouder: van fijn naar grof
    const [p, np, , , zelf, ouder] = b, stap = g.woorden * 4;
    if (ouder < 0) continue;
    const d = doos[ouder + basis], hoogst = [0, 0, 0];
    for (let i = 0; i < np; i++) for (let k = 0; k < 3; k++) hoogst[k] = Math.max(hoogst[k], bytes.readUInt16LE(p + i * stap + k * 2));
    for (let k = 0; k < 3; k++) { d[k] = Math.min(d[k], b[6 + k] - 1e-3); d[k + 3] = Math.max(d[k + 3], b[6 + k] + hoogst[k] * g.stap[k] + 1e-3); }
    if (zelf) { const e = doos[zelf + basis]; for (let k = 0; k < 3; k++) { d[k] = Math.min(d[k], e[k] - 1e-3); d[k + 3] = Math.max(d[k + 3], e[k + 3] + 1e-3); } }
  }
}

async function pagina() {
  const { MeshoptDecoder, MeshoptEncoder } = await import('meshoptimizer');
  await Promise.all([MeshoptEncoder.ready, MeshoptDecoder.ready]);
  const { zonkant } = await import('./zonkant.mjs');
  const manifest = manifestVan();
  const namen = readdirSync(TUSSEN).filter((f) => f.endsWith('.json')).map((f) => f.slice(0, -5));
  // in de volgorde van het manifest: buiten eerst, dan de hal
  const volgorde = Object.keys(manifest.groepen).filter((n) => namen.includes(n));
  const groepen = [], eenheden = [], dag = [0, 0, 0, 0, 0], doos = [[]], data = [];
  volgorde.forEach((naam, gi) => {
    const g = JSON.parse(readFileSync(join(TUSSEN, `${naam}.json`), 'utf8'));
    const basis = dag.length / 5 - 1;                       // groep 0 (het fijnste niveau) delen ze
    for (const q of g.groepen.slice(1)) dag.push(...q);
    data.push(readFileSync(join(TUSSEN, `${naam}.bin`)));
    dozen(g, data.at(-1), basis, doos);
    groepen.push({ naam, zone: g.zone, woorden: g.woorden, stap: g.stap, stapUv: g.stapUv, uv: g.uv, fijnst: g.fijnst, bytesP: g.bytesP });
    const per = new Map();
    for (const b of g.blokjes) {
      const [p, np, h, nd, zelf, ouder] = b;
      const blok = { gi, p, np, h, nd, zelf: zelf ? zelf + basis : 0, ouder: ouder >= 0 ? ouder + basis : -1, o: b.slice(6, 9), u: b.slice(9, 11), bol: b.slice(11, 15), kegel: b.slice(15, 19), voor: b[19], bytes: np * g.woorden * 4 + Math.ceil(nd * 3 / 4) * 4 };
      if (blok.ouder < 0) eenheden.push({ klasse: g.zone === 'buiten' ? -2 : -1, blokken: [blok], bytes: blok.bytes, m: morton(...blok.bol) });
      else { const l = per.get(blok.ouder); if (l) l.push(blok); else per.set(blok.ouder, [blok]); }
    }
    for (const [ouder, l] of per) eenheden.push({ klasse: 100 - Math.round(Math.log2(dag[ouder * 5 + 4] * 1000) * 1), blokken: l, bytes: l.reduce((s, b) => s + b.bytes, 0), m: morton(dag[ouder * 5], dag[ouder * 5 + 1], dag[ouder * 5 + 2]) });
  });
  // wat voor de schaduw van de zon niets uitmaakt, slaat de kijker over in zijn schaduwkaarten
  const blokken = eenheden.flatMap((e) => e.blokken), t0 = Date.now();
  const foto = zonkant({ blokken, data, zon: manifest.zon.richting, fout: Float32Array.from({ length: dag.length / 5 }, (_, g) => dag[g * 5 + 4]), groepen: groepen.map((g) => ({ ...g, dicht: manifest.groepen[g.naam].soort !== 'glas' })) });
  const deel = (l) => Math.round((100 * l.reduce((q, b) => q + (b.donker ? b.nd : 0), 0)) / l.reduce((q, b) => q + b.nd, 0));
  console.log(`zon: ${deel(blokken.filter((b) => !b.zelf))}% van de driehoeken telt niet mee voor de schaduw (${deel(blokken)}% over alle niveaus); foto van ${foto.B} bij ${foto.H} op ${(foto.maat * 100).toFixed(1)} cm, ${((Date.now() - t0) / 1000).toFixed(0)} s`);
  // een eenheid die niet in een pagina past (een paar heel grove, met lange randen in stukken) staat altijd klaar en mag over pagina's heen
  for (const e of eenheden) if (e.bytes > PAGINA) e.klasse = groepen[e.blokken[0].gi].zone === 'buiten' ? -2 : -1;
  // eerst wat er altijd is, dan van grof naar fijn; binnen een klasse wat dicht bij elkaar ligt bij elkaar
  eenheden.sort((a, b) => a.klasse - b.klasse || a.m - b.m);
  const paginas = [];
  let nu = null;
  for (const e of eenheden) {
    const zet = (blokken, bytes) => {
      if (!nu || nu.klasse !== e.klasse || nu.bytes + bytes > PAGINA) { nu = { klasse: e.klasse, bytes: 0, blokken: [] }; paginas.push(nu); }
      nu.bytes += bytes; nu.blokken.push(...blokken);
    };
    if (e.bytes > PAGINA) for (const b of e.blokken) zet([b], b.bytes); else zet(e.blokken, e.bytes);
  }

  for (const f of readdirSync(DELEN)) if (/^vorm_\d+\.bin$/.test(f)) rmSync(join(DELEN, f));
  const B = paginas.reduce((s, p) => s + p.blokken.length, 0);
  const kol = { bol: new Float32Array(B * 4), o: new Float32Array(B * 3), u: new Float32Array(B * 2), zelf: new Uint32Array(B), ouder: new Int32Array(B), kegel: new Int16Array(B * 4), punt: new Uint16Array(B), hoek: new Uint16Array(B), groep: new Uint16Array(B), np: new Uint8Array(B), nd: new Uint8Array(B), donker: new Uint8Array(B), voor: new Uint8Array(B) };
  const lijst = [];
  let nr = 0, bestand = -1, vol = Infinity, fd = 0, gecodeerd = 0, ruw = 0;
  for (const p of paginas) {
    const eerste = nr, stromen = [], hoeken = [];
    let plek = 0;
    for (const w of [2, 3, 4]) {
      const bl = p.blokken.filter((b) => groepen[b.gi].woorden === w), stukken = [];
      if (!bl.length) { stromen.push(null); continue; }
      const begin = plek;
      for (const b of bl) { b.plekP = plek / 4; const s = data[b.gi].subarray(b.p, b.p + b.np * w * 4); stukken.push(s); plek += s.length; }
      stromen.push({ w, n: (plek - begin) / (w * 4), ruw: Buffer.concat(stukken) });
    }
    for (const b of p.blokken) {
      const van = groepen[b.gi].bytesP + b.h, s = data[b.gi].subarray(van, van + Math.ceil(b.nd * 3 / 4) * 4);
      b.plekH = plek / 4; plek += s.length;
      // hoeken als afstand tot het eerstvolgende nieuwe punt: bijna overal een klein getal
      const d = Buffer.alloc(s.length);
      let top = 0;
      for (let i = 0; i < b.nd * 3; i++) { d[i] = (top - s[i]) & 255; if (s[i] === top) top++; }
      hoeken.push(d);
    }
    if (plek > PAGINA) throw new Error('pagina te vol');
    const delen = stromen.map((s) => {
      if (!s) return Buffer.alloc(0);
      // Stand 2, versie 1: 2,6% minder te downloaden dan versie 0. Neem geen stand 3: die wint niets, en de uitpakker van meshoptimizer 0.25 maakte
      // daar fouten in. Zo'n fout zie je pas als er een muur ontbreekt. Daarom gaat elke stroom hier meteen weer open.
      const c = MeshoptEncoder.encodeVertexBufferLevel(s.ruw, s.n, s.w * 4, 2, 1), terug = new Uint8Array(s.ruw.length);
      MeshoptDecoder.decodeVertexBuffer(terug, s.n, s.w * 4, c);
      if (s.ruw.compare(terug)) throw new Error('een pagina komt anders uit het inpakken dan hij erin ging');
      return Buffer.from(c);
    });
    const H = Buffer.concat(hoeken), code = deflateRawSync(Buffer.concat([...delen, H]), { level: 9 });
    ruw += plek; gecodeerd += code.length;
    for (const b of p.blokken) {
      const i = nr++;
      kol.bol.set(b.bol, i * 4); kol.o.set(b.o, i * 3); kol.u.set(b.u, i * 2); kol.zelf[i] = b.zelf; kol.ouder[i] = b.ouder;
      for (let k = 0; k < 3; k++) kol.kegel[i * 4 + k] = Math.round(b.kegel[k] * 32767);
      kol.kegel[i * 4 + 3] = Math.min(32767, Math.ceil((b.kegel[3] + 0.002) * 32767));
      kol.punt[i] = b.plekP; kol.hoek[i] = b.plekH; kol.groep[i] = b.gi; kol.np[i] = b.np - 1; kol.nd[i] = b.nd - 1; kol.donker[i] = b.donker; kol.voor[i] = b.voor;
    }
    if (vol + code.length > BESTAND) { if (fd) closeSync(fd); fd = openSync(join(DELEN, `vorm_${++bestand}.bin`), 'w'); vol = 0; }
    writeSync(fd, code);
    lijst.push([bestand, vol, code.length, eerste, nr - eerste, p.klasse, ...stromen.map((s) => (s ? s.n : 0)), ...delen.map((d) => d.length), H.length]);
    vol += code.length;
  }
  closeSync(fd);
  // per vereenvoudiging: het midden en de halve maat van de doos, en de fout (m)
  const niveau = new Float32Array(doos.length * 7);
  doos.forEach((d, g) => { if (g) { for (let k = 0; k < 3; k++) { niveau[g * 7 + k] = (d[k] + d[k + 3]) / 2; niveau[g * 7 + 3 + k] = (d[k + 3] - d[k]) / 2; } niveau[g * 7 + 6] = dag[g * 5 + 4]; } });
  const kop = { B, G: doos.length, velden: {} }, stukken = [];
  let plaats = 0;
  for (const [k, a] of [...Object.entries(kol), ['dag', niveau]]) { kop.velden[k] = [a.constructor.name, plaats, a.length]; stukken.push(Buffer.from(a.buffer, a.byteOffset, a.byteLength)); const rest = (4 - (a.byteLength % 4)) % 4; if (rest) stukken.push(Buffer.alloc(rest)); plaats += a.byteLength + rest; }
  const blokjesBin = deflateRawSync(Buffer.concat(stukken), { level: 9 });
  writeFileSync(join(DELEN, 'blokjes.bin'), blokjesBin);
  kop.bytes = plaats;
  writeFileSync(join(DELEN, 'vorm.json'), JSON.stringify({ pagina: PAGINA, kop, groepen: groepen.map(({ bytesP, ...g }) => g), paginas: lijst }));
  const wortel = lijst.filter((p) => p[5] < 0);
  console.log(`${B} blokjes, ${kop.G} vereenvoudigingen, ${paginas.length} pagina's (${wortel.length} altijd aanwezig, ${(wortel.reduce((s, p) => s + p[2], 0) / 1e6).toFixed(1)} MB op te halen)`);
  console.log(`vorm: ${(ruw / 1e6).toFixed(1)} MB op de videokaart, ${(gecodeerd / 1e6).toFixed(1)} MB op te halen; pagina's voor ${(100 * ruw / (paginas.length * PAGINA)).toFixed(0)}% gevuld; blokjes.bin ${(blokjesBin.length / 1e6).toFixed(2)} MB`);
  const driehoeken = kol.nd.reduce((s, x) => s + x + 1, 0), punten = kol.np.reduce((s, x) => s + x + 1, 0);
  console.log(`${driehoeken} driehoeken en ${punten} punten over alle niveaus; per blokje ${(driehoeken / B).toFixed(0)} en ${(punten / B).toFixed(0)}`);
}

const [taak, wat] = process.argv.slice(2);
if (process.argv[1] && resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  if (taak === 'vorm') await vorm(wat);
  else if (taak === 'pagina') await pagina();
  else if (taak === 'ktx') await (await import('./delen_ktx2.mjs')).default({ UIT, SITE, CACHE: join(THREE_MAP, 'cache', 'ktx2') });
  else if (taak === 'texturen') await (await import('./delen_beeld.mjs')).default({ UIT, SITE, DELEN, BESTAND, leesPlanten });
  else if (taak === 'site') (await import('./delen_site.mjs')).default({ DELEN, SITE, THREE_MAP, NM: join(HIER, 'node_modules') });
  else if (taak === 'keur') { if (!(await import('./delen_site.mjs')).geluidBij(DELEN)) throw new Error(`er is geen geluid in ${DELEN}: draai geluid/galm.mjs`); }
  // elk in een eigen proces: het rekenen aan de buitenkant vraagt veel werkgeheugen
  else if (taak === 'alles') {
    for (const t of ['vorm binnen --opnieuw', 'vorm buiten --opnieuw', 'pagina', 'ktx', 'texturen']) execFileSync(process.execPath, ['--max-old-space-size=3000', fileURLToPath(import.meta.url), ...t.split(' ')], { stdio: 'inherit' });
    rmSync(TUSSEN, { recursive: true, force: true });   // net zo groot als het resultaat
  }
  else console.log('gebruik: node delen.mjs alles | vorm buiten | vorm binnen | pagina | ktx | texturen | site');
}
