// Leest de groepen uit de GLB's van de volledige bouw. Het lichtprogramma (licht_vorm.mjs) en het inpakken (delen.mjs) gebruiken
// allebei deze functie: dan horen de berekende waarden per hoekpunt vanzelf bij dezelfde hoekpunten.
import { existsSync, readFileSync } from 'node:fs';
import { join } from 'node:path';

const { NodeIO } = await import('@gltf-transform/core');
const { ALL_EXTENSIONS } = await import('@gltf-transform/extensions');

// Licht per hoekpunt loopt tussen twee hoekpunten recht door. Een plank van 112 m onder de kap met alleen hoekpunten aan de uiteinden
// kreeg zo over zijn hele lengte het licht van buiten. Daarom krijgt elke lange rand punten ertussen: om de meter bij het
// station, verder weg steeds minder. Waar het licht toch gelijkmatig verloopt haalt niveaus.mjs ze er weer uit.
const DOOS = [-64, 64, -72, 32];          // m: het station met de perrons (x van, tot, z van, tot)
const RAND = 1, RAND_BINNEN = 0.25;       // m; in de hal hangt loofwerk vlak voor een zuil, en een schaduw loopt uit tot het volgende punt
const SPOOR = 6, VERDER = 0.2;            // m; voor rails, dwarsliggers en draad; per meter buiten de doos
const LANGS_SPOOR = /rail|dwarsligger|ballast|draad|grind/;

/** Deelt lange randen op. Of en waar een rand wordt gedeeld hangt alleen af van zijn twee eindpunten, dus buren sluiten aan. */
export function verdeel(vorm, naam, rand = /^binnen_(?!vitrage)/.test(naam) ? RAND_BINNEN : RAND) {
  const { pos, idx } = vorm, n0 = pos.length / 3, extra = [], van = [], midden = new Map(), grens = LANGS_SPOOR.test(naam) ? SPOOR : rand;
  const plek = (i, k) => (i < n0 ? pos[i * 3 + k] : extra[i - n0][k]);
  const lengte = (a, b) => {               // boven de 1: te lang
    const x = (plek(a, 0) + plek(b, 0)) / 2, z = (plek(a, 2) + plek(b, 2)) / 2;
    const buiten = Math.hypot(Math.max(DOOS[0] - x, x - DOOS[1], 0), Math.max(DOOS[2] - z, z - DOOS[3], 0));
    return Math.hypot(plek(a, 0) - plek(b, 0), plek(a, 1) - plek(b, 1), plek(a, 2) - plek(b, 2)) / (grens + VERDER * buiten);
  };
  const tussen = (a, b) => {
    const s = a < b ? a * 67108864 + b : b * 67108864 + a;
    let m = midden.get(s);
    if (m === undefined) { m = n0 + extra.length; midden.set(s, m); extra.push([0, 1, 2].map((k) => Math.fround((plek(a, k) + plek(b, k)) / 2))); van.push([a, b]); }
    return m;
  };
  const punten = (a, b, uit) => { if (lengte(a, b) > 1) { const m = tussen(a, b); punten(a, m, uit); uit.push(m); punten(m, b, uit); } return uit; };
  const uit = [];
  for (let t = 0; t < idx.length; t += 3) {
    const werk = [[idx[t], idx[t + 1], idx[t + 2]]];
    while (werk.length) {
      let [a, b, c] = werk.pop();
      const l = [lengte(a, b), lengte(b, c), lengte(c, a)], m = Math.max(...l);
      if (m <= 1) { uit.push(a, b, c); continue; }
      if (m === l[1]) [a, b, c] = [b, c, a]; else if (m === l[2]) [a, b, c] = [c, a, b];
      const r = [0, 1, 2].map((k) => plek(b, k) - plek(a, k)), L = Math.hypot(...r), langs = (i) => ((plek(i, 0) - plek(a, 0)) * r[0] + (plek(i, 1) - plek(a, 1)) * r[1] + (plek(i, 2) - plek(a, 2)) * r[2]) / L;
      const s = langs(c), hoogte = Math.sqrt(Math.max(0, [0, 1, 2].reduce((q, k) => q + (plek(c, k) - plek(a, k)) ** 2, 0) - s * s));
      if (hoogte * m > L) { const q = tussen(a, b); werk.push([a, q, c], [q, b, c]); continue; }       // breed: door midden
      // smal: twee rijen punten, van a naar b en van a over c naar b, met driehoeken ertussen als een ritssluiting
      const P = [a, ...punten(a, b, []), b], Q = [a, ...punten(a, c, []), c, ...punten(c, b, []), b];
      let i = 0, j = 0;
      while (i < P.length - 1 || j < Q.length - 1) {
        const eersteP = j === Q.length - 1 || (i < P.length - 1 && langs(P[i + 1]) <= langs(Q[j + 1]));
        const d = eersteP ? [P[i], P[++i], Q[j]] : [P[i], Q[j + 1], Q[j++]];
        if (d[0] !== d[1] && d[1] !== d[2] && d[0] !== d[2]) uit.push(...d);
      }
    }
  }
  if (!extra.length) return vorm;
  const groter = (bron, maat, normaal) => {
    if (!bron) return bron;
    const a = new Float32Array(bron.length + van.length * maat);
    a.set(bron);
    van.forEach(([p, q], i) => {
      const o = bron.length + i * maat;
      for (let k = 0; k < maat; k++) a[o + k] = (a[p * maat + k] + a[q * maat + k]) / 2;
      if (normaal) { const s = Math.hypot(a[o], a[o + 1], a[o + 2]) || 1; for (let k = 0; k < 3; k++) a[o + k] /= s; }
    });
    return a;
  };
  return { ...vorm, pos: groter(pos, 3), nor: groter(vorm.nor, 3, true), uv: groter(vorm.uv, 2), kleur: groter(vorm.kleur, 3), betr: groter(vorm.betr, 1), idx: Uint32Array.from(uit) };
}

/** De achterkanten uit achterkanten.mjs, per groep. */
function leesAchterkant(map, zone) {
  if (!existsSync(join(map, 'achterkant.json'))) return {};
  const kop = JSON.parse(readFileSync(join(map, 'achterkant.json'), 'utf8')), b = readFileSync(join(map, 'achterkant.bin')), uit = {};
  for (const [naam, d] of Object.entries(kop)) if (d.zone === zone) uit[naam] = Object.fromEntries(['pos', 'nor', 'uv', 'kleur', 'betr', 'idx'].map((k) => { const [van, n] = d[k], T = k === 'idx' ? Uint32Array : Float32Array; return [k, new T(b.buffer.slice(b.byteOffset + van, b.byteOffset + van + n * 4))]; }));
  return uit;
}
const plak = (a, b) => { const r = new a.constructor(a.length + b.length); r.set(a); r.set(b, a.length); return r; };

/** De groepen van een zone: { naam, info, pos, nor, uv, uv1, kleur, betr, idx }, in wereldmaten. */
export async function leesZone(map, zone, manifest, metAchterkant = true) {
  const achter = metAchterkant ? leesAchterkant(map, zone) : {};
  const doc = await new NodeIO().registerExtensions(ALL_EXTENSIONS).read(join(map, `${zone}.glb`)), uit = [], v = [];
  for (const node of doc.getRoot().listNodes()) {
    const naam = node.getName(), info = manifest.groepen[naam], prim = node.getMesh()?.listPrimitives()[0];
    if (!prim) continue;
    if (!info) { console.warn('geen groep voor', naam); continue; }
    const P = prim.getAttribute('POSITION'), n = P.getCount(), W = node.getWorldMatrix(), pos = new Float32Array(n * 3);
    const alle = (s, maat) => { const a = prim.getAttribute(s); if (!a) return null; const r = new Float32Array(n * maat); for (let i = 0; i < n; i++) { a.getElement(i, v); for (let k = 0; k < maat; k++) r[i * maat + k] = v[k]; } return r; };
    for (let i = 0; i < n; i++) { P.getElement(i, v); for (let k = 0; k < 3; k++) pos[i * 3 + k] = W[k] * v[0] + W[4 + k] * v[1] + W[8 + k] * v[2] + W[12 + k]; }
    const nor = alle('NORMAL', 3);
    for (let i = 0; i < n; i++) { const l = Math.hypot(nor[i * 3], nor[i * 3 + 1], nor[i * 3 + 2]) || 1; for (let k = 0; k < 3; k++) nor[i * 3 + k] /= l; }
    const vorm = { naam, zone, info, pos, nor, uv: alle('TEXCOORD_0', 2), uv1: info.soort === 'lm' ? alle('TEXCOORD_1', 2) : null, kleur: info.soort === 'vc' ? alle('COLOR_0', 3) : null, betr: alle('_BETR', 1) || new Float32Array(n), idx: new Uint32Array(prim.getIndices().getArray()) };
    uit.push(info.soort === 'vc' && !info.wijzer ? verdeel(metAchter(vorm, achter[naam]), naam, info.ornament ? 0.06 : undefined) : vorm);
    delete achter[naam];
  }
  for (const [naam, d] of Object.entries(achter)) uit.push(verdeel({ naam, zone, info: manifest.groepen[naam], uv1: null, ...d }, naam));      // groepen met alleen achterkanten
  return uit;
}
function metAchter(vorm, d) {
  if (!d) return vorm;
  const n = vorm.pos.length / 3, uit = { ...vorm, idx: plak(vorm.idx, d.idx.map((i) => i + n)) };
  for (const k of ['pos', 'nor', 'uv', 'kleur', 'betr']) uit[k] = vorm[k] && plak(vorm[k], d[k]);
  return uit;
}
