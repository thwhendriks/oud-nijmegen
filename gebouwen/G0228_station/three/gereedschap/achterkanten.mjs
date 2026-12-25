// Geeft een achterkant aan vlakken die een bezoeker van achteren kan zien. De browser tekent alleen de voorkant van een vlak; waar het
// model met zijn rug naar je toe staat (de binnenkant van een lijst, een bord, een dagkant achter glas) keek je er anders doorheen.
//
//   node achterkanten.mjs ogen      waar een bezoeker kan staan en langs vliegt: THREE_LICHT/ogen.json
//   licht kanten THREE_LICHT THREE_LICHT/ogen.json      telt per driehoek hoe vaak je hem van voren en van achteren ziet
//   node achterkanten.mjs maak      THREE_UIT/achterkant.bin en .json; nieuwe groepen komen in scene.json. Daarna licht_vorm.mjs opnieuw
//
// vorm_lezen.mjs plakt achterkant.bin bij de groepen, dus het licht en het inpakken krijgen precies dezelfde vorm. Een achterkant krijgt
// altijd licht per hoekpunt, ook die van een vlak met een lichtkaart.
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const HIER = dirname(fileURLToPath(import.meta.url)), THREE_MAP = join(HIER, '..');
const UIT = resolve(process.env.THREE_UIT || join(THREE_MAP, 'uit')), LICHT = resolve(process.env.THREE_LICHT || join(THREE_MAP, 'licht'));
const lees = (pad) => JSON.parse(readFileSync(pad, 'utf8'));

// Waar je doorheen loopt; de rest houdt je tegen (zelfde lijst als in delen_beeld.mjs).
const { DOORLOOP } = await import('./delen_beeld.mjs');

/** De ogen: te voet overal waar je vanaf de vaste standpunten kunt komen, en onderweg op de vluchten tussen die standpunten. */
async function ogen() {
  const { Vloer, standpunten, OOG } = await import('../web/volledig/lopen.js');
  const manifest = lees(join(UIT, 'scene.json')), vorm = lees(join(LICHT, 'vorm.json')), bin = readFileSync(join(LICHT, 'vorm.bin')), S = 128, vloer = [], muur = [];
  for (const g of vorm.groepen) {
    if (g.soort !== 'lm') continue;
    const deel = (T, van, n) => new T(bin.buffer.slice(bin.byteOffset + van, bin.byteOffset + van + n * 4)), pos = deel(Float32Array, g.pos, g.nv * 3), idx = deel(Uint32Array, g.idx, g.ni), vast = !DOORLOOP.has(g.mat);
    for (let i = 0; i < idx.length; i += 3) {
      const [a, b, c] = [0, 1, 2].map((k) => pos.subarray(idx[i + k] * 3, idx[i + k] * 3 + 3)), u = [0, 1, 2].map((k) => b[k] - a[k]), v = [0, 1, 2].map((k) => c[k] - a[k]);
      const n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...n), hoek = n[1] / l, uit = [...a, ...b, ...c].map((x) => Math.max(-32768, Math.min(32767, Math.round(x * S))));
      if (l < 1e-6) continue;
      if (hoek >= 0.75) vloer.push(...uit); else if (vast && hoek > -0.75 && Math.min(a[1], b[1], c[1]) < 3 && Math.max(a[1], b[1], c[1]) > -1) muur.push(...uit);
    }
  }
  const buf = new ArrayBuffer(12 + (vloer.length + muur.length) * 2);
  new Uint32Array(buf, 0, 3).set([vloer.length / 9, muur.length / 9, S]); new Int16Array(buf, 12).set(vloer); new Int16Array(buf, 12 + vloer.length * 2).set(muur);
  const V = new Vloer(buf, manifest), punten = standpunten(manifest.hal).map((p) => p.oog), gezien = new Set(), rij = [], STAP = 1;
  const bij = (x, z, oog) => {
    const h = V.hoogte(x, z, oog - 0.6), s = `${Math.round(x / STAP)},${Math.round(z / STAP)},${Math.round(h * 2)}`;
    if (h < -1e8 || gezien.has(s) || Math.abs(x) > 130 || z < -75 || z > 125) return;
    gezien.add(s); rij.push([x, h + OOG, z]);
  };
  for (const p of punten) if (p[1] < 10) bij(p[0], p[2], p[1]);
  for (let i = 0; i < rij.length; i++) {
    const [x, y, z] = rij[i];
    for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) if (V.muurAfstand([x, y - OOG + 0.55, z], [dx, 0, dz], STAP + 0.35) === Infinity) bij(x + dx * STAP, z + dz * STAP, y);
  }
  // dicht op elkaar bij het station, verder weg minder
  const uit = [], ver = ([x, , z]) => Math.hypot(Math.max(Math.abs(x) - 62, 0), Math.max(-66 - z, z - 12, 0));
  for (const p of rij) { const r = 2 + 0.2 * ver(p); if (!uit.some((q) => Math.hypot(q[0] - p[0], q[1] - p[1], q[2] - p[2]) < r)) uit.push(p); }
  const teVoet = uit.length;
  uit.push(...punten);
  punten.forEach((a, i) => punten.slice(0, i).forEach((b) => { for (let k = 1; k < 8; k++) uit.push(a.map((x, j) => x + ((b[j] - x) * k) / 8)); }));
  writeFileSync(join(LICHT, 'ogen.json'), JSON.stringify(uit.map((p) => p.map((x) => Math.round(x * 1000) / 1000))));
  console.log(`${rij.length} plekken om te staan, daarvan ${teVoet} ogen; samen met de vluchten ${uit.length}`);
}

const DIK = 0.001;                         // m: zoveel ligt de achterkant achter het vlak
const KLEIN = 0.02;                        // m2: van zo'n klein vlakje krijgt ook de buurman een achterkant; een kijklijn kan het net missen
// Planten tekent de kijker zelf, van twee kanten. De achterkant van de leien is de donkere zolder (soort.rug in motor.js).
const NIET = /^(noord_|loof|heester|naaldgroen|stam$|gras$|lei$|terrein$|vijverwater$)/;

/** Maakt van elke driehoek die van achteren te zien is een tweede die de andere kant op kijkt. */
async function maak() {
  const { leesZone } = await import('./vorm_lezen.mjs');
  const manifest = lees(join(UIT, 'scene.json')), K = lees(join(LICHT, 'kanten.json')), b = readFileSync(join(LICHT, 'kanten.bin')), T = new Uint32Array(b.buffer.slice(b.byteOffset, b.byteOffset + b.length));
  for (const [n, g] of Object.entries(manifest.groepen)) if (g.achterkant) delete manifest.groepen[n];
  for (const [n, m] of Object.entries(manifest.materialen)) if (m.achterkant) delete manifest.materialen[n];
  const plek = new Map(), nieuw = new Map();
  let van = 0;
  for (const g of K.groepen) { plek.set(g.naam, [van, g.drie]); van += g.drie; }
  for (const zone of ['buiten', 'binnen']) for (const g of await leesZone(UIT, zone, manifest, false)) {
    const { naam, info, pos, nor, uv, kleur, betr, idx } = g, [begin, aantal] = plek.get(naam) || [];
    if (info.soort === 'glas' || info.wijzer || NIET.test(info.mat)) continue;
    if (aantal !== idx.length / 3) throw new Error(`${naam}: de telling hoort bij een andere vorm; draai licht_vorm.mjs zonder achterkanten`);
    const uit = new Uint8Array(aantal);
    let tel = 0;
    for (let t = 0; t < aantal; t++) if (T[(begin + t) * 2 + 1]) { uit[t] = 1; tel++; }
    if (!tel) continue;
    // de buren van kleine vlakjes, als ze ongeveer dezelfde kant op kijken
    const vlak = (t) => {
      const [p, q, r] = [idx[t * 3] * 3, idx[t * 3 + 1] * 3, idx[t * 3 + 2] * 3], u = [0, 1, 2].map((k) => pos[q + k] - pos[p + k]), v = [0, 1, 2].map((k) => pos[r + k] - pos[p + k]);
      const n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...n) || 1e-12;
      return [n[0] / l, n[1] / l, n[2] / l, l / 2];
    };
    const bij = new Map(), sleutel = (i) => `${Math.round(pos[i * 3] * 2000)},${Math.round(pos[i * 3 + 1] * 2000)},${Math.round(pos[i * 3 + 2] * 2000)}`;
    for (let t = 0; t < aantal; t++) if (uit[t]) { const v = vlak(t); if (v[3] < KLEIN) for (let k = 0; k < 3; k++) { const s = sleutel(idx[t * 3 + k]); (bij.get(s) || bij.set(s, []).get(s)).push(v); } }
    if (bij.size) for (let t = 0; t < aantal; t++) if (!uit[t]) {
      let v = null;
      for (let k = 0; k < 3 && !uit[t]; k++) for (const w of bij.get(sleutel(idx[t * 3 + k])) || []) { v ||= vlak(t); if (v[3] < KLEIN && v[0] * w[0] + v[1] * w[1] + v[2] * w[2] > 0.5) { uit[t] = 1; tel++; break; } }
    }
    // Een vel met een eigen beeld (papier, schildering) is van achteren effen.
    const m = manifest.materialen[info.mat], eigen = m?.tegel?.coord === 'lm', mat = eigen ? `rug_${info.mat}` : info.mat, doel = `${zone}_${mat}_vc`;
    if (eigen) manifest.materialen[mat] = { metaal: 0, ruw: 0.9, gloed: [0, 0, 0], kleur: m.kleur, effen: true, achterkant: true };
    if (!manifest.groepen[doel]) manifest.groepen[doel] = { zone, mat, soort: 'vc', vc: {}, achterkant: true };
    const d = nieuw.get(doel) || nieuw.set(doel, { zone, pos: [], nor: [], uv: [], kleur: [], betr: [], idx: [] }).get(doel), nr = new Map(), gem = (m?.kleur || [0.5, 0.5, 0.5]).map((x) => (m?.tegel ? x : x * (1 - (m?.metaal ?? 0))));      // zoals in licht_vorm.mjs
    for (let t = 0; t < aantal; t++) if (uit[t]) for (const k of [0, 2, 1]) {
      const i = idx[t * 3 + k];
      let j = nr.get(i);
      if (j === undefined) {
        nr.set(i, (j = d.betr.length));
        for (let q = 0; q < 3; q++) { d.pos.push(pos[i * 3 + q] - nor[i * 3 + q] * DIK); d.nor.push(-nor[i * 3 + q]); d.kleur.push(kleur ? kleur[i * 3 + q] : gem[q]); }
        d.uv.push(uv ? uv[i * 2] : 0, uv ? uv[i * 2 + 1] : 0); d.betr.push(betr[i]);
      }
      d.idx.push(j);
    }
    console.log(`${naam}: ${tel} van ${aantal} driehoeken krijgen een achterkant${doel === naam ? '' : ` (in ${doel})`}`);
  }
  const stukken = [], kop = {};
  let byte = 0, som = 0;
  for (const [naam, d] of nieuw) {
    kop[naam] = { zone: d.zone };
    for (const [k, soort] of [['pos', Float32Array], ['nor', Float32Array], ['uv', Float32Array], ['kleur', Float32Array], ['betr', Float32Array], ['idx', Uint32Array]]) { const a = Buffer.from(soort.from(d[k]).buffer); kop[naam][k] = [byte, d[k].length]; stukken.push(a); byte += a.length; }
    som += d.idx.length / 3;
  }
  writeFileSync(join(UIT, 'achterkant.bin'), Buffer.concat(stukken));
  writeFileSync(join(UIT, 'achterkant.json'), JSON.stringify(kop));
  writeFileSync(join(UIT, 'scene.json'), JSON.stringify(manifest));
  console.log(`${som} achterkanten in ${nieuw.size} groepen, ${(byte / 1e6).toFixed(1)} MB`);
}

if (process.argv[2] === 'ogen') await ogen(); else if (process.argv[2] === 'maak') await maak(); else { console.error('gebruik: node achterkanten.mjs ogen|maak'); process.exit(1); }
