// Maakt van three/uit/planten.json + planten.raw (bouw.py -- --three-planten) de bestanden voor de kijker:
// data/planten.bin (vol) en data/planten_licht.bin (telefoon). Zie bouwlib/three_planten.py en web/planten.js.
//   - blad en gras gaan over zoals ze zijn; de telefoon krijgt van elk blok alleen het begin van de rij
//   - het hout krijgt per vorm enkele detailniveaus op dezelfde hoekpunten
// Indeling van het bestand: lengte van de kop (uint32), kop in JSON, dan de getallen; plaatsen in bytes na de kop.
import { existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { MeshoptSimplifier } from 'meshoptimizer';

const SOORT = { uint32: Uint32Array, float32: Float32Array };
const NIVEAUS = [1, 0.4, 0.15, 0.05, 0.015];
const LICHT = { blad: 0.3, gras: 0.2, minBlad: 48, houtVanaf: 1 };

export async function planten(uit, site) {
  if (!existsSync(join(uit, 'planten.json'))) { console.log('geen three/uit/planten.json: de kijker houdt de lichte beplanting (draai bouw.py -- --three-planten)'); return; }
  await MeshoptSimplifier.ready;
  mkdirSync(join(site, 'data'), { recursive: true });
  const d = JSON.parse(readFileSync(join(uit, 'planten.json'), 'utf8'));
  const ruw = readFileSync(join(uit, 'planten.raw'));
  const lees = (o) => new SOORT[o.soort](ruw.buffer.slice(ruw.byteOffset + o.plaats, ruw.byteOffset + o.plaats + o.aantal * 4));
  const blokken = lees(d.blokken), blad = lees(d.blad), spriet = lees(d.gras.spriet);
  const hout = maakHout(d, lees);
  for (const licht of [false, true]) {
    const delen = [];
    let plaats = 0;
    const voeg = (a) => {
      const o = { plaats, aantal: a.length, soort: a.constructor.name };
      delen.push(Buffer.from(a.buffer, a.byteOffset, a.byteLength));
      plaats += a.byteLength;
      if (plaats % 4) { const r = 4 - (plaats % 4); delen.push(Buffer.alloc(r)); plaats += r; }
      return o;
    };
    // per blok: vorm, eerste blad, aantal bladeren in dit bestand, aantal in het hele blok, midden, straal, gemiddelde maat
    const n = blokken.length / 8, B = new Float32Array(n * 9), rij = [];
    let eerste = 0;
    for (let i = 0; i < n; i++) {
      const [vorm, van, vol, x, y, z, r, m] = blokken.subarray(i * 8, i * 8 + 8);
      const er = licht ? Math.min(vol, Math.max(LICHT.minBlad, Math.ceil(vol * LICHT.blad))) : vol;
      B.set([vorm, eerste, er, vol, x, y, z, r, m], i * 9);
      rij.push(blad.subarray(van * 4, (van + er) * 4));
      eerste += er;
    }
    const zoden = [], sprieten = [];
    let e2 = 0;
    for (const z of d.gras.zoden) {
      const er = licht ? Math.ceil(z.aantal * LICHT.gras) : z.aantal;
      zoden.push({ ...z, eerste: e2, er });
      sprieten.push(spriet.subarray(z.eerste * 4, (z.eerste + er) * 4));
      e2 += er;
    }
    const kop = {
      bladen: d.bladen, soorten: d.soorten, vormen: d.vormen, verberg: d.verberg, betrouwbaarheid: d.betrouwbaarheid, blokMaat: 9,
      blokken: voeg(B), blad: voeg(plak(rij)), planten: voeg(lees(d.planten)),
      hout: hout.map((h) => schrijfHout(h, licht ? LICHT.houtVanaf : 0, voeg)),
      gras: { ...d.gras, zoden, tegels: voeg(lees(d.gras.tegels)), maskers: voeg(lees(d.gras.maskers)), spriet: voeg(plak(sprieten)) },
    };
    let json = JSON.stringify(kop);
    while ((Buffer.byteLength(json) + 4) % 4) json += ' ';
    const lengte = Buffer.alloc(4);
    lengte.writeUInt32LE(Buffer.byteLength(json));
    const pad = join(site, 'data', licht ? 'planten_licht.bin' : 'planten.bin');
    writeFileSync(pad, Buffer.concat([lengte, Buffer.from(json), ...delen]));
    console.log(`planten${licht ? ' licht' : ''}: ${eerste} bladeren, ${e2} sprieten, ${(statSync(pad).size / 1e6).toFixed(1)} MB`);
  }
}

function plak(rij) {
  const uit = new rij[0].constructor(rij.reduce((s, a) => s + a.length, 0));
  let o = 0;
  for (const a of rij) { uit.set(a, o); o += a.length; }
  return uit;
}

// Per schorstextuur één stel hoekpunten; per vorm een reeks niveaus met de afwijking in meters.
function maakHout(d, lees) {
  const groepen = new Map();
  for (const h of d.hout) {
    const g = groepen.get(h.schors || '') || groepen.set(h.schors || '', []).get(h.schors || '');
    const plaats = lees(h.plaats), hoek = lees(h.hoek), maat = d.vormen[h.vorm].maat;
    const schaal = MeshoptSimplifier.getScale(plaats, 3) * maat, niveaus = [];
    for (const deel of NIVEAUS) {
      const doel = Math.max(24, Math.floor((hoek.length * deel) / 3) * 3);
      const [idx, fout] = deel === 1 ? [hoek, 0] : MeshoptSimplifier.simplify(hoek, plaats, 3, doel, 1, ['Prune']);
      if (niveaus.length && idx.length >= niveaus.at(-1).idx.length * 0.9) continue;
      if (!idx.length) break;
      niveaus.push({ idx, fout: fout * schaal });
    }
    g.push({ ...h, plaats, niveaus, normaal: lees(h.normaal), uv: lees(h.uv), kleur: lees(h.kleur), hemel: lees(h.hemel) });
  }
  return [...groepen].map(([schors, vormen]) => ({ schors, vormen }));
}

function schrijfHout({ schors, vormen }, vanaf, voeg) {
  const punt = [], idx = [], lijst = [];
  let uvMax = 1e-6;
  for (const v of vormen) for (const u of v.uv) uvMax = Math.max(uvMax, Math.abs(u));
  let basis = 0, eerste = 0;
  for (const v of vormen) {
    const niveaus = v.niveaus.length > 1 ? v.niveaus.slice(Math.min(vanaf, v.niveaus.length - 1)) : v.niveaus;
    const nieuw = new Int32Array(v.punten).fill(-1), oud = [];
    const rijen = niveaus.map(({ idx: q, fout }) => {
      const r = new Uint32Array(q.length);
      for (let i = 0; i < q.length; i++) { if (nieuw[q[i]] < 0) { nieuw[q[i]] = oud.length; oud.push(q[i]); } r[i] = basis + nieuw[q[i]]; }
      return { r, fout };
    });
    lijst.push({ vorm: v.vorm, niveaus: rijen.map(({ r, fout }) => { const o = [eerste, r.length, +fout.toFixed(5)]; idx.push(r); eerste += r.length; return o; }) });
    // per hoekpunt 20 bytes: plaats en hemel (4 x 16 bits), normaal en grond, uv, kleur
    const n = oud.length, P = new Uint16Array(n * 4), N = new Int8Array(n * 4), T = new Int16Array(n * 2), K = new Uint8Array(n * 4);
    const deel = (x) => Math.min(1, Math.max(0, x));
    oud.forEach((o, i) => {
      for (let k = 0; k < 3; k++) {
        P[i * 4 + k] = Math.round(deel(v.plaats[o * 3 + k]) * 65535);
        N[i * 4 + k] = Math.round(v.normaal[o * 3 + k] * 127);
        K[i * 4 + k] = Math.round(Math.sqrt(deel(v.kleur[o * 3 + k])) * 255);
      }
      P[i * 4 + 3] = Math.round(deel(v.hemel[o * 2]) * 65535);
      N[i * 4 + 3] = Math.round(deel(v.hemel[o * 2 + 1]) * 127);
      for (let k = 0; k < 2; k++) T[i * 2 + k] = Math.round((v.uv[o * 2 + k] / uvMax) * 32767);
    });
    punt.push([P, N, T, K]);
    basis += n;
  }
  console.log(`  hout ${schors || 'effen'}: ${vormen.length} vormen, ${basis} hoekpunten, ${eerste / 3} driehoeken; eerste vorm ${lijst[0].niveaus.map((n) => `${n[1] / 3} bij ${(n[2] * 1000).toFixed(0)} mm`).join(', ')}`);
  return { schors, uvMax, vormen: lijst, plaats: voeg(plak(punt.map((p) => p[0]))), normaal: voeg(plak(punt.map((p) => p[1]))), uv: voeg(plak(punt.map((p) => p[2]))), kleur: voeg(plak(punt.map((p) => p[3]))), hoek: voeg(plak(idx)) };
}
