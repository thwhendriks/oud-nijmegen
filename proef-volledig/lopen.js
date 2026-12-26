// Rondkijken en lopen: dezelfde bediening, standpunten en botsingen als in de gewone kijker (kijker.js).
import { LENS, Lijn, Rit, fovVan, lens } from './beweging.js?v=my4l66cl';
import { eenheid, inprod, klem, lengte, meng, min, plus, rad, tussen } from './wiskunde.js?v=my4l66cl';

export const OOG = 1.62;
const DEUR_X = 10.25;                      // m: de deuren naast de loketten, gemeten in het model (botsen.bin)
const RUIM = 0.35, KRAP = 0.2;             // m: zo ver blijf je overal vandaan als je stilstaat, en van een muur onder het lopen. Dichterbij snijdt het beeld door de muur of deur heen
const PAS = 0.2;                           // m: om de zoveel kijkt een wandeling hoe hoog de vloer is en of er een muur staat
const LOOP = 3.2, DRAAI = 1.4;              // m/s en rad/s: lopen en draaien met de toetsen
const GLIJ = 0.3;                          // s: zo lang glijdt het beeld door na een veeg
const KIER = 0.3;                          // m: zo ver opzij zoekt hij vloer als er onder je niets ligt
const VAART = 0.14;                        // s: zo snel kom je met de toetsen op gang en tot stilstand
const ZOOM = 0.09;                         // s: zo snel volgt de lens het scrollwiel
const sleutel = (x, z) => x * 100003 + z;

/** Waar je kunt staan en waar je tegenaan loopt. d: botsen.bin (vlakken die omhoog kijken, daarna muren, daarna waar je wel doorheen loopt maar
 *  niet in blijft staan, zoals deuren en ruiten; in 1/S m). */
export class Vloer {
  constructor(buf, manifest) {
    const [nV, nM, S] = new Uint32Array(buf, 0, 3), d = Float32Array.from(new Int16Array(buf, 12), (x) => x / S);
    this.vloer = d.subarray(0, nV * 9); this.muur = d.subarray(nV * 9, (nV + nM) * 9); this.los = d.subarray((nV + nM) * 9);
    this.cel = 2; this.vakV = new Map(); this.vakM = new Map(); this.vakR = new Map(); this.h = manifest.hal_three; this.deurZ = manifest.hal.deur_z;
    const leg = (bron, vakken, hoogstens) => {
      for (let i = 0; i < bron.length / 9; i++) {
        const o = i * 9, deel = (v) => Math.floor(v / this.cel), g = (f, k) => deel(f(bron[o + k], bron[o + 3 + k], bron[o + 6 + k]));
        const x0 = g(Math.min, 0), x1 = g(Math.max, 0), z0 = g(Math.min, 2), z1 = g(Math.max, 2);
        if ((x1 - x0 + 1) * (z1 - z0 + 1) > hoogstens) continue;
        for (let x = x0; x <= x1; x++) for (let z = z0; z <= z1; z++) { const s = sleutel(x, z); (vakken.get(s) || vakken.set(s, []).get(s)).push(i); }
      }
    };
    leg(this.vloer, this.vakV, 40000); leg(this.muur, this.vakM, 1e9); leg(this.los, this.vakR, 1e9);
  }
  hoogte(x, z, tot) {
    const lijst = this.vakV.get(sleutel(Math.floor(x / this.cel), Math.floor(z / this.cel))), t = this.vloer;
    let beste = -Infinity;
    for (const i of lijst || []) {
      const o = i * 9, ax = t[o], ay = t[o + 1], az = t[o + 2], bx = t[o + 3], by = t[o + 4], bz = t[o + 5], cx = t[o + 6], cy = t[o + 7], cz = t[o + 8];
      const d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz);
      if (Math.abs(d) < 1e-9) continue;
      const l1 = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / d, l2 = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / d, l3 = 1 - l1 - l2;
      if (l1 < -2e-3 || l2 < -2e-3 || l3 < -2e-3) continue;
      const y = l1 * ay + l2 * by + l3 * cy;
      if (y <= tot && y > beste) beste = y;
    }
    return beste;
  }
  /** Afstand tot de eerste muur vanaf o in de vlakke richting r. Alleen de voorkant telt: zo raak je nooit vast in een muur. */
  muurAfstand(o, r, ver) {
    const gezien = new Set(), d = this.muur;
    let beste = Infinity;
    for (let t = 0; ; t += 0.25) {
      const s = Math.min(t, ver), k = sleutel(Math.floor((o[0] + r[0] * s) / this.cel), Math.floor((o[2] + r[2] * s) / this.cel));
      if (!gezien.has(k)) {
        gezien.add(k);
        for (const i of this.vakM.get(k) || []) {
          const q = i * 9, ax = d[q], ay = d[q + 1], az = d[q + 2], e1x = d[q + 3] - ax, e1y = d[q + 4] - ay, e1z = d[q + 5] - az, e2x = d[q + 6] - ax, e2y = d[q + 7] - ay, e2z = d[q + 8] - az;
          const px = -r[2] * e2y, py = r[2] * e2x - r[0] * e2z, pz = r[0] * e2y, det = e1x * px + e1y * py + e1z * pz;
          if (det < 1e-9) continue;
          const sx = o[0] - ax, sy = o[1] - ay, sz = o[2] - az, u = (sx * px + sy * py + sz * pz) / det;
          if (u < 0 || u > 1) continue;
          const qx = sy * e1z - sz * e1y, qy = sz * e1x - sx * e1z, qz = sx * e1y - sy * e1x, w = (r[0] * qx + r[2] * qz) / det;
          if (w < 0 || u + w > 1) continue;
          const a = (e2x * qx + e2y * qy + e2z * qz) / det;
          if (a >= 0 && a <= ver && a < beste) beste = a;
        }
      }
      if (t >= ver || beste <= t - this.cel) break;
    }
    return beste;
  }
  /** Wat er op lijfhoogte het dichtst bij een oog staat, gemeten in het platte vlak: [afstand, x, z, richting van het vlak]. Verder dan ver telt niet. */
  dichtst([x, y, z], ver, alles) {
    const laag = y - OOG + 0.5, hoog = y + 0.2, deel = (v) => Math.floor(v / this.cel);
    let beste = [ver, x, z, 0, 0];
    for (const [d, vakken] of alles ? [[this.muur, this.vakM], [this.los, this.vakR]] : [[this.muur, this.vakM]]) {
      for (let vx = deel(x - ver); vx <= deel(x + ver); vx++) for (let vz = deel(z - ver); vz <= deel(z + ver); vz++) for (const i of vakken.get(sleutel(vx, vz)) || []) {
        const q = i * 9, naast = (k, a, b) => Math.min(d[q + k], d[q + k + 3], d[q + k + 6]) > b || Math.max(d[q + k], d[q + k + 3], d[q + k + 6]) < a;
        if (naast(0, x - ver, x + ver) || naast(2, z - ver, z + ver) || naast(1, laag, hoog)) continue;
        const v = knip(knip([0, 3, 6].map((k) => [d[q + k], d[q + k + 1], d[q + k + 2]]), laag, 1), hoog, -1);
        v.forEach(([ax, , az], k) => {
          const [bx, , bz] = v[(k + 1) % v.length], ex = bx - ax, ez = bz - az, t = klem(((x - ax) * ex + (z - az) * ez) / (ex * ex + ez * ez || 1), 0, 1), a = Math.hypot(x - ax - ex * t, z - az - ez * t);
          if (a < beste[0]) beste = [a, ax + ex * t, az + ez * t, (d[q + 4] - d[q + 1]) * (d[q + 8] - d[q + 2]) - (d[q + 5] - d[q + 2]) * (d[q + 7] - d[q + 1]), (d[q + 3] - d[q]) * (d[q + 7] - d[q + 1]) - (d[q + 4] - d[q + 1]) * (d[q + 6] - d[q])];
        });
      }
    }
    return beste;
  }
  /** Schuift een oog weg van wat er te dichtbij staat, naar de kant van het punt `van`. Geeft null waar geen ruimte of geen vloer is. */
  vrij(oog, van, ruim = RUIM, alles = true) {
    let p = oog;
    for (let keer = 0; ; keer++) {
      let [a, x, z, nx, nz] = this.dichtst(p, ruim, alles);
      if (a > ruim - 0.005 || (keer > 11 && a > KRAP - 0.05)) break;
      if (keer > 11) return null;
      let r = [p[0] - x, p[2] - z];
      if (a < 0.06) { r = Math.hypot(nx, nz) > 1e-9 ? [nx, nz] : [van[0] - x, van[2] - z]; if (r[0] * (van[0] - x) + r[1] * (van[2] - z) < 0) r = [-r[0], -r[1]]; }      // erin of ertegenaan
      const l = Math.hypot(...r) || 1;
      p = [x + (r[0] / l) * ruim, p[1], z + (r[1] / l) * ruim];
    }
    if (p === oog) return oog;
    const h = this.hoogte(p[0], p[2], p[1] - 0.6);
    return Math.abs(h + OOG - p[1]) < 0.6 ? [p[0], h + OOG, p[2]] : null;
  }
  /** Staat er een muur tussen twee plekken? Gemeten op de hoogte van a. */
  muurTussen(a, b) { const d = [b[0] - a[0], 0, b[2] - a[2]], ver = lengte(d); return ver > 1e-6 && this.muurAfstand(a, eenheid(d), ver) < Infinity; }
  /** De weg van a naar b om alles heen, als punten: a, de hoeken en b. Een hoek heeft als vierde getal hoeveel ruimte daar is, tot en met 1. Hij zoekt over een
   *  raster van een halve meter, en blijft liever ruim een meter van een muur dan een halve. Vindt hij niets, dan is het null. */
  omweg(a, b) {
    const C = 0.5, ab = min(b, a), plat = ab[0] ** 2 + ab[2] ** 2 || 1, vak = ([x, , z]) => (Math.round(x / C) + 1024) * 2048 + Math.round(z / C) + 1024, duur = new Map();
    // gaat hij omhoog of omlaag, dan loopt de hoogte mee met de weg van a naar b
    const punt = (k) => { const x = ((k >> 11) - 1024) * C, z = ((k & 2047) - 1024) * C; return [x, a[1] + ab[1] * klem(((x - a[0]) * ab[0] + (z - a[2]) * ab[2]) / plat, 0, 1), z]; };
    const kost = (k) => { let v = duur.get(k); if (!v) { const ver = this.dichtst(punt(k), 1.1, false)[0]; duur.set(k, v = ver < RUIM ? Infinity : ver < 0.6 ? 8 : ver < 1.095 ? 2.5 : 1); } return v; };
    // de vakken rond een plek waar geen muur tussen staat
    const rond = (p) => { const uit = []; for (let i = -2; i <= 2; i++) for (let j = -2; j <= 2; j++) { const k = vak(p) + i * 2048 + j; if (kost(k) < Infinity && !this.muurTussen(p, punt(k))) uit.push(k); } return uit; };
    const doel = new Set(rond(b)), tot = new Map(), uit = new Map(), bak = [], klaar = new Set();
    const zet = (k, van, g) => {
      if (g >= (tot.get(k) ?? Infinity)) return;
      const p = punt(k), x = Math.abs(p[0] - b[0]), z = Math.abs(p[2] - b[2]), nog = Math.max(x, z) + 0.414 * Math.min(x, z);
      tot.set(k, g); uit.set(k, van); (bak[Math.floor((g + nog) * 4)] ||= []).push(k);
    };
    for (const k of rond(a)) zet(k, null, Math.hypot(punt(k)[0] - a[0], punt(k)[2] - a[2]));
    for (let f = 0; f < bak.length && duur.size < 9000; f++) while (bak[f]?.length) {
      const k = bak[f].pop();
      if (klaar.has(k)) continue;
      klaar.add(k);
      if (doel.has(k)) return this.hoeken(a, k, b, { uit, punt, prijs: (p) => kost(vak(p)) });
      for (const [i, j] of [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]]) { const q = k + i * 2048 + j, w = kost(q); if (w < Infinity) zet(q, k, tot.get(k) + w * C * Math.hypot(i, j)); }
    }
    return null;
  }
  /** Van een weg van vakje naar vakje blijven alleen de hoeken over: een stuk dat rechtuit niet langer is, gaat rechtuit. */
  hoeken(a, laatste, b, { uit, punt, prijs }) {
    const weg = [b], tot = [0], over = [a];
    for (let k = laatste; k !== null; k = uit.get(k)) weg.unshift(punt(k));
    weg.unshift(a);
    const recht = (p, q, hoogstens = Infinity) => {
      const ver = lengte(min(q, p)), n = Math.ceil(ver / 0.25) || 1; let som = n;
      for (let i = 0; i < n && som * ver <= hoogstens * n; i++) som += prijs(tussen(p, q, (i + 0.5) / n)) - 1;
      return (som / n) * ver;
    };
    for (let i = 1; i < weg.length; i++) { const w = recht(weg[i - 1], weg[i]); tot[i] = tot[i - 1] + (w < Infinity ? w : lengte(min(weg[i], weg[i - 1]))); }
    const kan = (i, j) => { const hoogstens = tot[j] - tot[i] + 0.1; return recht(weg[i], weg[j], hoogstens) <= hoogstens; };
    for (let i = 0, j; i < weg.length - 1; i = j) {
      // het verste punt waar hij rechtuit heen kan, door te halveren
      let ver = weg.length - 1; j = kan(i, ver) ? ver : i + 1;
      while (j < ver - 1) { const m = (j + ver) >> 1; if (kan(i, m)) j = m; else ver = m; }
      over.push(j < weg.length - 1 ? [...weg[j], 1 / prijs(weg[j])] : b);
    }
    return over;
  }
  /** In de hal of het portaal, dus voorbij de deuren aan het plein: die staan in het portaal verder naar voren dan ernaast (halMaten in shaders.js). */
  isBinnen([x, y, z]) { const h = this.h; return x > h.min[0] && x < h.max[0] && y > h.min[1] && y < h.max[1] && z > h.min[2] && z < this.deurZ[Math.abs(x) < 5.8 ? 1 : 0]; }
}

/** Het deel van een veelhoek boven (kant 1) of onder (kant -1) een hoogte. */
function knip(punten, hoogte, kant) {
  return punten.flatMap((a, i) => {
    const b = punten[(i + 1) % punten.length], p = (a[1] - hoogte) * kant, q = (b[1] - hoogte) * kant;
    return [...(p >= 0 ? [a] : []), ...(p * q < 0 ? [tussen(a, b, p / (p - q))] : [])];
  });
}

export const b2t = (v) => [v[0], v[2], -v[1]];          // Blender (z omhoog) naar de browser (y omhoog)
export function kijkNaar(van, naar) { const d = min(naar, van); return { yaw: Math.atan2(-d[0], -d[2]), pitch: Math.atan2(d[1], Math.hypot(d[0], d[2])) }; }
/** Het deel van de weg naar een doel dat je in dt seconden aflegt, als je er in `tau` seconden voor tweederde bent. */
const deel = (dt, tau) => 1 - Math.exp(-dt / tau);

export function standpunten(hal) {
  const zv = hal.z[0];
  return [
    { naam: 'Plein', pos: [-15, -58, 1.7], doel: [0, 0, 8.5], fov: 50 },
    { naam: 'Onder de luifel', pos: [-10.5, -8.2, 1.6], doel: [-2, -3.8, 3.2], fov: 62 },
    { naam: 'Topgevel', pos: [-30.5, -88, 1.7], doel: [0.5, -2.6, 16.1], fov: 16 },
    { naam: 'De hal', pos: [11.5, 2.6, zv + 1.6], doel: [-4, 9.1, 5.2], fov: 62, binnen: true },
    { naam: 'Loketten', pos: [-9.5, 8, zv + 1.35], doel: [4, 9.3, 2.3], fov: 50, binnen: true },
    { naam: 'Voorwand', pos: [0.2, 8.6, zv + 1.65], doel: [0, 0.64, 11], fov: 64, binnen: true },
    { naam: 'Perron', pos: [24, 26, 2.4], doel: [0, 10, 9], fov: 58 },
    { naam: 'Onder de kap', pos: [-50, 25.5, 2.2], doel: [-10, 19, 4.6], fov: 52 },
    { naam: 'Naar de tunnel', pos: [-46.5, 25.6, 2.8], doel: [-22, 26, -0.6], fov: 56 },
    { naam: 'Van boven', pos: [-75, -105, 48], doel: [0, 4, 11], fov: 40 },
  ].map((s) => ({ ...s, oog: b2t(s.pos), ...kijkNaar(b2t(s.pos), b2t(s.doel)) }));
}

/** De bezoeker: plek, kijkrichting en beweging. */
export class Loper {
  constructor({ el, vloer, hal, plekOp, bijTik, bijZelf }) {
    Object.assign(this, { el, vloer, hal, plekOp, bijTik, bijZelf });
    this.pos = [0, 2, 0]; this.yaw = 0; this.pitch = 0; this.fov = 55;
    // alleen voor de overgang van de film naar het model: een foto hangt nooit helemaal recht (rol), en haar midden ligt niet midden op het
    // scherm (schuif, zie perspectief in wiskunde.js). Beweegt de bezoeker zelf, dan lopen ze terug naar nul
    this.rol = 0; this.schuif = [0, 0]; this.zelf = false;
    this.sleep = null; this.toetsen = new Set(); this.wakker = true;
    this.sta();
    this.luister();
  }
  /** Alles staat stil. vlucht: ergens heen gaan; vaart: uitglijden na een veeg; gang, stijg en zwaai: lopen, klimmen en draaien met de toetsen; zoom: waar het
   *  scrollwiel de lens heen stuurt. tempo is hoe snel de camera nu beweegt, voor als er iets anders begint. */
  sta() {
    this.vlucht = this.zoom = this.liep = null; this.vaart = { yaw: 0, pitch: 0 }; this.gang = [0, 0, 0]; this.stijg = this.zwaai = 0;
    this.tempo = { pos: [0, 0, 0], yaw: 0, pitch: 0, lens: 0 };
  }
  zet(s) { this.pos = [...s.oog]; this.yaw = s.yaw; this.pitch = s.pitch; this.fov = s.fov; this.rol = s.rol || 0; this.schuif = s.schuif || [0, 0]; this.zelf = false; this.sta(); this.wakker = true; }
  ga(s, duur) {
    // Van het plein (0) naar de hal (1) of het perron (2), of terug, gaat het door de deuren en niet door de muur. Aan weerszijden van de
    // loketten liggen die van het plein en van het perron op één lijn; naar het midden van de hal gaat het voor de loketten langs.
    const h = this.hal, waar = (p) => (this.vloer.isBinnen(p) && !(Math.abs(p[0]) < 5.8 && -p[2] < 0.7) ? 1 : -p[2] > h.y[1] ? 2 : 0), a = waar(this.pos), b = waar(s.oog), oog = h.z[0] + OOG;
    const x = (a === 1 || (a === 2 && !b) ? this.pos : s.oog)[0] < 0 ? -DEUR_X : DEUR_X, [vV, , vY] = a < b ? this.pos : s.oog, [aV, , aY] = a < b ? s.oog : this.pos;
    // Voor en na een deur gaat het recht vooruit. Sta je er al dichtbij, dan hoeft de camera daar niet eerst voor terug. v: aan de kant van het plein, a: erachter
    const v = Math.abs(vV - x), n = Math.abs(aV - x), voor = h.y[0] + 2.54, achter = h.y[1] + 0.2, van = Math.min(a, b), tot = Math.max(a, b);
    const deur = a === b ? [] : [
      ...(van ? [[v < 4.7 ? klem(-vY, h.y[0] + 9.6, achter - 1 - Math.min(v, 2)) : h.y[0] + 9.6, oog]] : [[klem(-vY, -12, voor - 2 - Math.min(v, 4)), 1.7], [voor, oog, true]]),
      ...(tot === 1 ? [[klem(-aY, voor + 0.4 + Math.min(n, 1), h.y[0] + 4), oog]] : [[achter, oog, true], [klem(-aY, achter + 1 + Math.min(n, 4.4), h.y[1] + 5.6), oog]]),
    ];
    if (a > b) deur.reverse();
    // van de tunneltrap of het spoor gaat de camera eerst omhoog, tot ooghoogte op het perron, en dan pas ergens heen
    const zakt = a === 2 && this.pos[1] < oog - 0.5 ? this.pos[1] - oog : 0, [bx, , bz] = this.pos;
    // m/s: over het plein het hardst, dan het perron, en in de hal en bij de deuren rustig; hoog in de lucht mag het sneller
    const hard = (x, y, z) => Math.min((-z < h.y[0] - 6 ? 25 : -z < h.y[1] + 1.5 ? 9 : 16) * (1 + Math.max(0, y - 3) / 30), zakt ? 0.35 + 3 * Math.max(0, Math.hypot(x - bx, z - bz) - 0.35) : 99);
    this.vlieg([...deur.map(([y, z, vast]) => [...b2t([x, y, z]), vast ? 0 : -1]), s.oog], s, { duur, hard, zakt, ruim: 16 });
  }
  /** Lopen in een rechte lijn. hoog: de hoogte van je ogen onderweg, uit baan(). */
  wandel(naar, hoog = [this.pos[1], naar[1]]) {
    const n = hoog.length - 1, zakt = n > 1 ? hoog[0] - hoog[1] : 0;      // sta je hoger of lager dan ooghoogte, dan loopt dat er rustig uit
    this.vlieg(hoog.slice(1).map((y, i) => (i < n - 1 ? [meng(this.pos[0], naar[0], (i + 1) / n), y, meng(this.pos[2], naar[2], (i + 1) / n)] : naar)), null, { zakt });
  }
  /** Gaat de camera op deze lijn ergens door een muur, of rakelings langs een paal? Bij een deur en bij het begin en het eind mag het krapper. */
  dwars(lijn) {
    const { n, stap } = lijn, m = Math.max(1, Math.round(0.3 / (stap || 1))), vast = [0, ...lijn.deuren, n - 1];
    for (let i = 0; i < n - 1; i += m) {
      const p = lijn.op(i);
      if (this.vloer.muurTussen(p, lijn.op(Math.min(n - 1, i + m))) || (Math.min(...vast.map((v) => Math.abs(v - i))) * stap > 2 && this.vloer.dichtst(p, 0.5, false)[0] < 0.5)) return true;
    }
    return false;
  }
  /** Een lijn langs punten. Staat er iets in de weg, dan gaat hij eromheen, met zulke ruime bochten als er passen. */
  langs(pad, hoe) {
    let l = new Lijn(pad, hoe);
    if (!this.dwars(l)) return l;
    const om = pad.flatMap((p, i) => { const q = pad[i + 1], weg = q && this.dwars(new Lijn([p, q], hoe)) && this.vloer.omweg(p, q); return weg ? [p, ...weg.slice(1, -1)] : [p]; });
    for (const ruim of [hoe.ruim, 6, 3, 1.5]) if (!this.dwars(l = new Lijn(om.map(([x, y, z, r]) => [x, y, z, r > 0 ? Math.max(1, r * ruim) : r]), { ...hoe, ruim }))) break;
    return l;
  }
  /** Langs punten naar het laatste. naar: waar je daar naar kijkt, of niets als je loopt en zelf rondkijkt. De rest: zie Lijn en Rit. */
  vlieg(punten, naar, { zakt = 0, duur, ...hoe } = {}) {
    const v = this.tempo, pad = [[this.pos[0], this.pos[1] - zakt, this.pos[2]], ...punten];
    const raakt = (p, [x, , z]) => { const ver = Math.hypot(x, z); return ver > 0.02 && this.vloer.muurAfstand([p[0], p[1] - OOG + 0.55, p[2]], [x / ver, 0, z / ver], ver + RUIM) < Infinity; };
    // een klein stukje loop je rustig, een lange weg gaat sneller
    hoe.hard ??= () => 2 + 2.1 * Math.sqrt(lengte(min(punten.at(-1), pad[0])));
    const lijn = naar ? this.langs(pad, hoe) : new Lijn(pad, hoe);
    const rit = new Rit(lijn, { yaw: this.yaw, pitch: this.pitch, fov: this.fov }, naar, v, { duur, raakt, zakt });
    // blik en lens: stuurt de vlucht ze nog, of heeft de bezoeker ze overgenomen
    this.vlucht = { rit, pad, t: 0, lopen: !naar, blik: !!naar, lens: !!naar, yaw: rit.yaw ?? this.yaw, pitch: (naar || this).pitch, fov: (naar || this).fov, rol: this.rol, schuif: this.schuif };
    this.vaart = naar ? { yaw: 0, pitch: 0 } : { yaw: v.yaw - this.zwaai, pitch: v.pitch };
    this.gang = [0, 0, 0]; this.stijg = 0; this.liep = null; if (naar) { this.zwaai = 0; this.zoom = null; } this.wakker = true;
  }
  stap(dt) {
    const was = { pos: this.pos, yaw: this.yaw, pitch: this.pitch, lens: lens(this.fov) }, T = this.toetsen, heeft = (...k) => (k.some((x) => T.has(x)) ? 1 : 0);
    const voor = heeft('ArrowUp', 'w') - heeft('ArrowDown', 's'), opzij = heeft('d') - heeft('a'), draai = heeft('ArrowLeft', 'q') - heeft('ArrowRight', 'e'), q = this.vaart;
    let beweegt = false, v = this.vlucht;
    if (T.size) {
      // met de toetsen neem je het over: de snelheid van de vlucht loopt over in die van jezelf, en de blik en de lens lopen uit
      const { pos, yaw, pitch, lens: l } = this.tempo;
      if (v && (voor || opzij)) {
        this.gang = [pos[0], 0, pos[2]]; this.stijg = pos[1];
        if (v.blik) Object.assign(q, { yaw, pitch });
        if (v.lens && Math.abs(l) > 0.01) this.zoom = klem(was.lens + l * ZOOM, ...LENS.map(lens));
        this.vlucht = v = null; this.bijTik?.(null);
      }
      if (draai && (q.yaw || v?.blik)) { this.zwaai = yaw; q.yaw = q.pitch = 0; if (v) v.blik = false; }
      this.bijZelf?.(); this.zelf = beweegt = true;
    }
    if (v) {
      v.t = Math.min(v.rit.duur, v.t + dt);
      const nu = v.rit.op(v.t);
      this.pos = nu.pos; this.rol = v.rol * (1 - nu.deel); this.schuif = v.schuif.map((x) => x * (1 - nu.deel));
      if (v.blik) { this.yaw = nu.yaw; this.pitch = nu.pitch; } else if (!v.lopen) { v.yaw = this.yaw; v.pitch = this.pitch; }
      if (v.lens) this.fov = nu.fov;
      if (v.t >= v.rit.duur) { this.vlucht = null; this.bijTik?.(null); }
      beweegt = true;
    } else if (voor || opzij || this.liep) beweegt = this.loop(voor, opzij, dt) || beweegt;
    if (draai || this.zwaai) {
      this.zwaai += (draai * DRAAI - this.zwaai) * deel(dt, 0.1);
      if (!draai && Math.abs(this.zwaai) < 0.01) this.zwaai = 0;
      this.yaw += this.zwaai * dt; beweegt = true;
    }
    if (!this.sleep && (q.yaw || q.pitch)) {
      const d = GLIJ * deel(dt, GLIJ), rem = Math.exp(-dt / GLIJ);
      this.yaw += q.yaw * d; this.kantel(q.pitch * d);
      q.yaw *= rem; q.pitch *= rem; beweegt = true;
      if (Math.hypot(q.yaw, q.pitch) < 0.01) q.yaw = q.pitch = 0;
    }
    if (this.zoom !== null) {
      const l = meng(was.lens, this.zoom, deel(dt, ZOOM)), klaar = Math.abs(this.zoom - l) < 5e-4;
      this.fov = fovVan(klaar ? this.zoom : l); if (klaar) this.zoom = null; beweegt = true;
    }
    if (this.wakker) { this.wakker = false; beweegt = true; }
    if (this.zelf && !this.vlucht && (this.rol || this.schuif[0] || this.schuif[1])) {
      const rest = Math.max(Math.abs(this.rol), ...this.schuif.map(Math.abs)) < 1e-4 ? 0 : 0.01 ** dt;
      this.rol *= rest; this.schuif = this.schuif.map((x) => x * rest); beweegt = true;
    }
    if (dt > 0) this.tempo = { pos: v ? this.pos.map((x, k) => (x - was.pos[k]) / dt) : [this.gang[0], this.stijg, this.gang[2]], yaw: (this.yaw - was.yaw) / dt, pitch: (this.pitch - was.pitch) / dt, lens: (lens(this.fov) - was.lens) / dt };
    return beweegt;
  }
  /** Een stap met de toetsen. Je komt in een paar tienden van een seconde op gang, en rolt na het loslaten nog een halve meter uit. */
  loop(voor, opzij, dt) {
    const g = this.gang, wil = voor || opzij ? eenheid([-Math.sin(this.yaw) * voor + Math.cos(this.yaw) * opzij, 0, -Math.cos(this.yaw) * voor - Math.sin(this.yaw) * opzij]) : null;
    for (const k of [0, 2]) g[k] += ((wil ? wil[k] * LOOP : 0) - g[k]) * deel(dt, VAART);
    const uit = this.uitrol(g);
    for (const k of [0, 2]) g[k] = (uit[k] - this.pos[k]) / VAART;
    const v = lengte(g), hard = v * Math.min(1, v / 0.2);         // het laatste beetje nog trager: zo sta je in een hoek stil in plaats van te trillen
    const rolt = hard > 0.03;
    this.liep = rolt ? eenheid(g) : this.liep || wil;
    if (rolt) this.pos = plus(this.pos, this.liep, hard * dt);
    const doel = this.grond(this.pos) + OOG;
    // je ogen gaan mee met de vloer, zonder schok bij elke tree, en vanuit de lucht hoogstens 10 m per seconde
    if (doel > -1e8) {
      const w = 12, x = klem(this.pos[1] - doel, -20 / w, 20 / w), c = (this.stijg + w * x) * dt, e = Math.exp(-w * dt), y = this.pos[1] - x;
      this.stijg = (this.stijg - w * c) * e; this.pos[1] = y + (x + c) * e;
      if (wil || rolt || Math.abs(this.pos[1] - doel) > 2e-3) return true;
      this.pos[1] = doel;
    } else if (wil || rolt) return true;                          // boven een gat in de vloer
    // uitgerold. Is dat in een deur, of vlak naast een muur of zuil, dan nog een stap opzij
    const hier = [...this.pos], vrij = doel > -1e8 && this.vloer.vrij(hier, plus(this.pos, this.liep, -1));
    this.liep = null; g[0] = g[2] = this.stijg = 0;
    if (vrij && lengte(min(vrij, hier)) > 0.01) this.wandel(vrij);
    return true;
  }
  /** Waar je met deze snelheid uitrolt als je nu loslaat. Die plek is altijd vrij, en er ligt vloer. Daardoor kom je vlak voor een muur of aan de rand van het
   *  perron vanzelf rustig tot stilstand, en schuif je langs een muur waar je schuin tegenaan loopt. */
  uitrol(g) {
    const r = eenheid(g), ver = lengte(g) * VAART, muur = this.vloer.muurAfstand([this.pos[0], this.pos[1] - OOG + 0.55, this.pos[2]], r, ver);
    for (let v = Math.min(ver, muur - RUIM); v > 0; v -= 0.05) {
      const p = plus(this.pos, r, v), h = this.grond(p), vrij = h > -1e8 && this.vloer.vrij([p[0], h + OOG, p[2]], this.pos, RUIM, false);
      if (vrij && inprod(min(vrij, this.pos), r) > 0) return vrij;
    }
    return this.pos;
  }
  /** De vloer onder een oog. Een kier telt niet, zoals de groef langs een tramrail: daar stap je overheen. */
  grond([x, y, z]) {
    const h = (a, b) => this.vloer.hoogte(x + a, z + b, y - 0.6), hier = h(0, 0);
    return hier > -1e8 ? hier : Math.max(h(KIER, 0), h(-KIER, 0), h(0, KIER), h(0, -KIER));
  }
  /** Omhoog of omlaag kijken. Bij het uiterste gaat het steeds zwaarder, in plaats van dat het ineens stopt. */
  kantel(d) { const ver = klem((Math.abs(this.pitch) - 1.15) / 0.3, 0, 1); this.pitch = klem(this.pitch + (d * this.pitch > 0 ? d * (1 - ver * ver) : d), -1.45, 1.45); }
  /** Draait zo dat wat onder je vinger ligt eronder blijft, ook aan de rand van het beeld en als de lens intussen verandert. a en b: waar de vinger was en
   *  is, in beeldpunten. */
  sleur(a, b, fov = this.fov) {
    const r = this.el.getBoundingClientRect(), straal = ([x, y], f) => { const k = (2 * Math.tan(rad(f) / 2)) / r.height; return [(x - r.left - r.width / 2) * k, (r.top + r.height / 2 - y) * k]; };
    const opzij = ([x, y], p) => Math.atan2(x, Math.max(0.3, Math.cos(p) - y * Math.sin(p))), s = straal(a, this.fov), t = straal(b, fov), p = this.pitch;
    const hoog = ((s[1] * Math.cos(p) + Math.sin(p)) * Math.hypot(...t, 1)) / Math.hypot(...s, 1);
    this.kantel(Math.asin(klem(hoog / Math.hypot(t[1], 1), -1, 1)) - Math.atan(t[1]) - p);
    this.yaw += opzij(t, this.pitch) - opzij(s, p); this.fov = fov; this.zelf = this.wakker = true;
  }

  luister() {
    const { el } = this, vingers = new Map(), midden = () => { const [p, q] = [...vingers.values()]; return { plek: [(p[0] + q[0]) / 2, (p[1] + q[1]) / 2], d: Math.max(20, Math.hypot(p[0] - q[0], p[1] - q[1])) }; };
    let knijp = null;
    el.addEventListener('pointerdown', (e) => {
      try { el.setPointerCapture(e.pointerId); } catch { /* de vinger is al los */ }
      el.focus?.({ preventScroll: true });
      vingers.set(e.pointerId, [e.clientX, e.clientY]); this.vaart = { yaw: 0, pitch: 0 };
      if (vingers.size === 1) this.sleep = { begin: [e.clientX, e.clientY], t: e.timeStamp, plek: null, spoor: [] };
      else if (vingers.size === 2) { knijp = midden(); this.sleep = null; this.zoom = null; }
    });
    el.addEventListener('pointermove', (e) => {
      if (!vingers.has(e.pointerId)) return;
      const plek = [e.clientX, e.clientY];
      vingers.set(e.pointerId, plek);
      if (knijp && vingers.size === 2) {
        const nu = midden(), l = lens(this.fov) + Math.log(knijp.d / nu.d);
        if (this.vlucht) this.vlucht.blik = this.vlucht.lens = false;
        this.sleur(knijp.plek, nu.plek, klem(fovVan(l), ...LENS)); knijp = nu;
        return;
      }
      const s = this.sleep;
      if (!s) return;
      if (!s.plek) {
        // pas na een paar beeldpunten is het slepen en geen tik; vanaf daar volgt het beeld de vinger, zonder die paar in te halen
        if (Math.hypot(plek[0] - s.begin[0], plek[1] - s.begin[1]) <= 6) return;
        this.bijZelf?.(); if (this.vlucht) this.vlucht.blik = false;
      } else this.sleur(s.plek, plek);
      s.plek = plek; s.spoor.push([e.timeStamp, this.yaw, this.pitch]);
      while (s.spoor.length > 2 && s.spoor[0][0] < e.timeStamp - 100) s.spoor.shift();
    });
    const los = (e) => {
      if (!vingers.delete(e.pointerId)) return;
      const s = this.sleep;
      if (vingers.size === 1 && knijp) this.sleep = { begin: [...vingers.values()][0], t: -1e9, plek: [...vingers.values()][0], spoor: [] };        // na het knijpen gaat het met één vinger verder
      if (vingers.size < 2) knijp = null;
      if (s && !s.plek && e.type === 'pointerup' && e.timeStamp - s.t < 600) this.tik(e);
      // het beeld glijdt door met de snelheid van de laatste tiende seconde. Hield je je vinger stil voordat je losliet, dan niet
      const a = s?.spoor[0], b = s?.spoor.at(-1), t = b && (b[0] - a[0]) / 1000;
      if (!vingers.size && t > 0 && e.timeStamp - b[0] < 50) {
        const w = [(b[1] - a[1]) / t, (b[2] - a[2]) / t], hard = Math.hypot(...w);
        if (hard > 0.06) this.vaart = { yaw: w[0] * Math.min(1, 4 / hard), pitch: w[1] * Math.min(1, 4 / hard) };
      }
      if (!vingers.size) this.sleep = null;
    };
    el.addEventListener('pointerup', los); el.addEventListener('pointercancel', los);
    el.addEventListener('wheel', (e) => {
      // met twee vingers knijpen op een trackpad komt binnen als scrollen met Ctrl, in veel kleinere stapjes
      e.preventDefault(); if (this.vlucht) this.vlucht.lens = false;
      this.zoom = klem((this.zoom ?? lens(this.fov)) + e.deltaY * (e.deltaMode ? 33 : 1) * (e.ctrlKey ? 0.01 : 0.0012), ...LENS.map(lens));
    }, { passive: false });
    const KIES = ['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'w', 'a', 's', 'd', 'q', 'e'], naam = (k) => (k.length === 1 ? k.toLowerCase() : k);
    addEventListener('keydown', (e) => { if (e.metaKey || e.ctrlKey || e.altKey || /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName)) return; if (KIES.includes(naam(e.key))) { this.toetsen.add(naam(e.key)); e.preventDefault(); } });
    addEventListener('keyup', (e) => this.toetsen.delete(naam(e.key)));
    addEventListener('blur', () => this.toetsen.clear());
  }

  /** Loopt in gedachten in een rechte lijn naar een plek, tot de eerste muur, en geeft per stap van ver / n meter hoe hoog je ogen zijn: de vloer
   *  volgt, maar niet onder laagst. Zo val je onderweg niet in een trapgat, en is vooraf bekend waar je uitkomt. Over iets laags heen, zoals een
   *  bank of de balie van een loket, blijven je ogen op hun hoogte. */
  baan(naar, laagst) {
    const d = [naar[0] - this.pos[0], 0, naar[2] - this.pos[2]], ver = lengte(d), n = Math.ceil(ver / PAS) || 1, r = eenheid(d), hoog = [this.pos[1]];
    for (let i = 0; i < n; i++) {
      const y = hoog[i], a = this.vloer.muurAfstand([this.pos[0] + d[0] * i / n, y - OOG + 0.55, this.pos[2] + d[2] * i / n], r, ver / n);
      if (a < Infinity) return { hoog, tot: (i / n) * ver + a - 0.6, ver, n };
      const h = this.vloer.hoogte(this.pos[0] + d[0] * (i + 1) / n, this.pos[2] + d[2] * (i + 1) / n, y - 0.6) + OOG;
      hoog.push(h > laagst ? h : y);
      if (h < y - 0.3) for (let k = i; k > 0 && k > i - 20; k--) if (Math.abs(hoog[k - 1] - h) < 0.3) { hoog.fill(h, k, i + 1); break; }
    }
    return { hoog, tot: ver, ver, n };
  }

  /** Vanuit de lucht: recht naar de aangetikte plek, en onderweg de blik omhoog. Is dat een dak of een muur, dan naar de grond ervoor. */
  daal(p, richting) {
    for (let t = 0; t < 60; t += 0.3) {
      const q = plus(p, richting, -t), h = this.vloer.hoogte(q[0], q[2], t ? this.pos[1] : p[1] + 0.25), oog = h > -5 && h < 1.2 && this.vloer.vrij([q[0], h + OOG, q[2]], this.pos);
      if (!oog) continue;
      this.bijTik?.([oog[0], oog[1] - OOG, oog[2]]);
      this.vlieg([oog], { yaw: this.yaw, pitch: Math.max(this.pitch, -0.05), fov: this.fov }); this.bijZelf?.();
      return;
    }
  }

  /** Tikken om ergens heen te lopen: de plek komt uit de diepte van het beeld. */
  async tik(e) {
    const r = this.el.getBoundingClientRect(), p = await this.plekOp((e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height);
    if (!p) return;
    const voet = this.pos[1] - OOG;
    let doel = p, h = this.vloer.hoogte(p[0], p[2], p[1] + 0.25);
    const muur = !(Math.abs(h - p[1]) < 0.3), hoogst = muur ? Infinity : Math.max(voet, h) + OOG + 0.5;
    if (muur) {
      // een muur of zuil: loop tot vlak ervoor
      doel = plus(p, eenheid([this.pos[0] - p[0], 0, this.pos[2] - p[2]]), 1.4);
      h = this.vloer.hoogte(doel[0], doel[2], p[1] < voet - 0.5 ? p[1] + 0.2 : Math.max(p[1] + 0.2, this.pos[1]));
      if (h < -1e8) h = Math.min(voet, p[1]);
    }
    const heen = [doel[0] - this.pos[0], 0, doel[2] - this.pos[2]], richting = eenheid(heen), laagst = Math.min(voet, h) + OOG - 1;
    if (voet - this.vloer.hoogte(this.pos[0], this.pos[2], this.pos[1]) > 1.2) return this.daal(p, richting);
    const { hoog, tot, ver, n } = this.baan(plus(this.pos, richting, Math.min(60, lengte(heen))), laagst);
    // niet in een deur en niet vlak voor een muur of zuil: daar kijk je erdoorheen. Is er geen ruimte of geen vloer, of is het een bank of een balie,
    // dan een eind eerder op de lijn
    const op = (t) => hoog[klem(Math.round((t / ver) * n), 0, hoog.length - 1)];
    let oog = null, weg;
    for (let t = tot; t >= 0.3 && !oog; t -= 0.3) {
      const q = plus(this.pos, richting, t), y = op(t), g = this.vloer.hoogte(q[0], q[2], y - 0.6) + OOG;
      if (Math.abs(g - y) > 0.3 || y > hoogst || y - op(t - 0.6) > 0.45) continue;
      const v = this.vloer.vrij([q[0], g, q[2]], this.pos);
      if (!v) continue;
      weg = this.baan(v, laagst);
      if (weg.tot === weg.ver && Math.abs(weg.hoog.at(-1) - v[1]) < 0.3) { oog = v; weg.hoog[weg.n] = v[1]; }
    }
    if (!oog || lengte(min(oog, this.pos)) < 0.05) return;
    this.bijTik?.([oog[0], oog[1] - OOG, oog[2]]);
    this.wandel(oog, weg.hoog); this.bijZelf?.();
  }
}
