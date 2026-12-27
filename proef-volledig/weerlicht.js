// Weerkaatst zonlicht als de zon beweegt: een grof raster dat op een paar zonnestanden vooraf is berekend (gereedschap/licht_raster.py), en dat hier
// naar de zon van nu wordt gemengd. De videokaart leest het in weerlicht() in shaders.js.
//
// Per vak staat er hoeveel licht een vlak vangt dat naar x, -x, y, -y, z of -z kijkt. Alleen de standen rond de zon van nu staan in het geheugen. Het
// mengen gaat plak voor plak, een paar per beeld: een heel raster in één keer duurt op een Mac al tot 9 ms, en dan hapert het beeld.
import { RASTER } from './shaders.js?v=my6dydi3';

const { blok: BLOK, naast: NAAST, stops: STOPS, onder: ONDER } = RASTER, RAND = BLOK.map((x) => x + 1);

// ---------------------------------------------------------------- welke standen, en hoeveel van elk
/** De hemel als plat vlak met recht boven in het midden: even ver in graden is even ver op het vlak. */
export function opVlak([x, y, z]) { const l = Math.hypot(x, z), h = Math.acos(Math.min(1, Math.max(-1, y))); return l < 1e-9 ? [0, 0] : [(x / l) * h, (z / l) * h]; }
const kruis = (a, b, c) => (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0]);
/** Driehoeken tussen de punten, zo dat er in de cirkel om een driehoek nooit een ander punt ligt (Delaunay). Het zijn er een paar dozijn. */
export function driehoeken(P) {
  const uit = [];
  for (let a = 0; a < P.length; a++) for (let b = a + 1; b < P.length; b++) for (let c = b + 1; c < P.length; c++) {
    const o = kruis(P[a], P[b], P[c]);
    if (Math.abs(o) < 1e-6) continue;
    const kwadraat = (p) => p[0] ** 2 + p[1] ** 2, [A, B, C] = [P[a], P[b], P[c]], ka = kwadraat(A), kb = kwadraat(B), kc = kwadraat(C);
    const x = (ka * (B[1] - C[1]) + kb * (C[1] - A[1]) + kc * (A[1] - B[1])) / (2 * o), y = (ka * (C[0] - B[0]) + kb * (A[0] - C[0]) + kc * (B[0] - A[0])) / (2 * o), r = Math.hypot(A[0] - x, A[1] - y);
    if (P.every((p, i) => i === a || i === b || i === c || Math.hypot(p[0] - x, p[1] - y) > r - 1e-9)) uit.push([a, b, c]);
  }
  return uit;
}
/** Uit welke standen bestaat het licht bij een zon op plek q, en hoeveel van elk? Buiten de standen: de dichtstbijzijnde plek op de rand. Loopt
 *  de zon door, dan lopen de delen mee zonder sprong. Geeft [[nummer, deel], ...]. */
export function mengsel(q, P, D) {
  for (const [a, b, c] of D) {
    const o = kruis(P[a], P[b], P[c]), w = [kruis(q, P[b], P[c]) / o, kruis(P[a], q, P[c]) / o, kruis(P[a], P[b], q) / o];
    if (w.every((x) => x >= -1e-9)) return [a, b, c].map((i, k) => [i, Math.max(0, w[k])]).filter(([, x]) => x > 1e-6);
  }
  let beste = null, ver = Infinity;
  for (const d of D.length ? D : [P.map((_, i) => i)]) for (let i = 0; i < d.length; i++) {
    const a = d[i], b = d[(i + 1) % d.length], dx = P[b][0] - P[a][0], dy = P[b][1] - P[a][1], l = dx * dx + dy * dy, t = l ? Math.min(1, Math.max(0, ((q[0] - P[a][0]) * dx + (q[1] - P[a][1]) * dy) / l)) : 0, v = Math.hypot(P[a][0] + dx * t - q[0], P[a][1] + dy * t - q[1]);
    if (v < ver - 1e-12) { ver = v; beste = [[a, 1 - t], [b, t]].filter(([, x]) => x > 1e-6); }
  }
  return beste;
}

// ---------------------------------------------------------------- het raster op de videokaart
const LOS = Float32Array.from({ length: 256 }, (_, i) => 2 ** ((i / 255) * STOPS + ONDER));
const log = (x) => Math.max(0, Math.min(255, Math.round(((Math.log2(x) - ONDER) / STOPS) * 255)));

export class Weerlicht {
  /** info: het stuk `weer` uit inhoud.json. haal(naam): een bestand uit data/, uitgepakt. */
  static async maak({ motor, info, haal }) {
    const x = new Weerlicht(), { device } = motor, T = GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST;
    Object.assign(x, { motor, device, info, haal, tijd: [], voorraad: new Map(), punten: info.standen.map((s) => opVlak(s.richting)), doel: null, plak: 0, laatst: null });
    x.driehoeken = driehoeken(x.punten);
    const vast = await haal('weer_vast.bin'), n = info.vakken, waar = new Uint32Array(vast, 0, n), lamp = new Uint8Array(vast, n * 4, n), nu = new Uint8Array(vast, n * 5, n);
    x.n = n;
    const nBlok = info.zones.reduce((s, z) => s + z.blokken.length, 0), atlas = (x.atlas = [NAAST * RAND[0], RAND[1] * 6, Math.ceil(nBlok / NAAST) * RAND[2]]), grof = [1, 1, 0], [AB, AH, AD] = atlas;
    const beeld = (x.beeld = new Uint8Array(AB * AH * AD * 4)), lampen = new Uint8Array(AB * AH * AD), punt = [], bron = [];
    for (const z of info.zones) { z.grof = z.maat.map((m, k) => Math.ceil(m / BLOK[k])); grof[0] = Math.max(grof[0], z.grof[0]); grof[1] = Math.max(grof[1], z.grof[1]); z.diep = grof[2]; grof[2] += z.grof[2]; }
    const tabel = new Uint8Array(grof[0] * grof[1] * grof[2] * 2).fill(255);
    let nr = 0;
    for (const { maat: [X, Y, Z], blokken, van, tot, diep } of info.zones) {
      const vak = new Int32Array(X * Y * Z * 6).fill(-1);
      for (let i = van; i < tot; i++) vak[waar[i]] = i;
      // een leeg vak in een blok krijgt een gevulde buur in dezelfde richting: de videokaart mengt het mee
      const zoek = (a0, b0, c0, r) => {
        let beste = -1, dicht = 9;
        for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (let k = -1; k < 2; k++) {
          const a = a0 + i, b = b0 + j, c = c0 + k, e = i * i + j * j + k * k;
          if (e >= dicht || a < 0 || b < 0 || c < 0 || a >= X || b >= Y || c >= Z) continue;
          const w = vak[((a * Y + b) * Z + c) * 6 + r];
          if (w >= 0) { beste = w; dicht = e; }
        }
        return beste;
      };
      for (const [bx, by, bz] of blokken) {
        const t = (bx + grof[0] * (by + grof[1] * (bz + diep))) * 2;
        tabel[t] = nr & 255; tabel[t + 1] = nr >> 8;
        for (let r = 0; r < 6; r++) for (let k = 0; k < RAND[2]; k++) for (let j = 0; j < RAND[1]; j++) for (let i = 0; i < RAND[0]; i++) {
          const w = zoek(bx * BLOK[0] + i, by * BLOK[1] + j, bz * BLOK[2] + k, r);
          if (w < 0) continue;
          const p = (nr % NAAST) * RAND[0] + i + AB * (r * RAND[1] + j + AH * (Math.floor(nr / NAAST) * RAND[2] + k));
          punt.push(p); bron.push(w); beeld[p * 4 + 3] = nu[w]; lampen[p] = lamp[w];
        }
        nr++;
      }
    }
    // op volgorde van de plakken, dan is elke plak los te mengen
    const volgorde = Uint32Array.from(punt.keys()).sort((a, b) => punt[a] - punt[b]);
    x.P = Uint32Array.from(volgorde, (i) => punt[i]); x.Q = Uint32Array.from(volgorde, (i) => bron[i]);
    x.begin = [0]; for (let k = 1, i = 0; k <= AD; k++) { while (i < x.P.length && x.P[i] < k * AB * AH) i++; x.begin.push(i); }
    const maak = (size, format) => device.createTexture({ size, dimension: '3d', format, usage: T });
    x.raster = maak(atlas, 'rgba8unorm'); x.lampen = maak(atlas, 'r8unorm'); x.tabel = maak(grof, 'rg8unorm');
    device.queue.writeTexture({ texture: x.lampen }, lampen, { bytesPerRow: AB, rowsPerImage: AH }, atlas);
    device.queue.writeTexture({ texture: x.tabel }, tabel, { bytesPerRow: grof[0] * 2, rowsPerImage: grof[1] }, grof);
    x.bytes = AB * AH * AD * 5 + tabel.length;
    const lijst = info.zones.flatMap((z) => [...z.laag, z.cel, ...z.maat, z.diep]);
    x.gegevens = Float32Array.from([...lijst, ...lijst.slice(0, 8)].slice(0, 16));      // zonder aparte hal: twee keer hetzelfde
    return x;
  }

  /** Eén stand uit de voorraad, of hij gaat hem ophalen. */
  stand(i) {
    const v = this.voorraad;
    let s = v.get(i);
    if (!s) { s = { data: null }; v.set(i, s); this.haal(this.info.standen[i].bestand).then((d) => { s.data = new Uint8Array(d); this.bijNieuw?.(); }).catch((e) => { v.delete(i); console.warn('weerlicht:', e.message); }); }
    else { v.delete(i); v.set(i, s); }         // de laatst gebruikte achteraan
    return s.data;
  }
  /** Haalt vast op wat er bij deze zon nodig is. */
  async klaarVoor(zon) { const m = mengsel(opVlak(zon), this.punten, this.driehoeken); for (let i = 0; i < 100 && m.map(([k]) => this.stand(k)).some((d) => !d); i++) await new Promise((ok) => setTimeout(ok, 100)); }
  /** Mengt naar deze zon. plakken: zoveel per beeld; Infinity doet alles meteen. Geeft terug of het raster bij deze zon hoort. */
  reken(zon, plakken = 3) {
    if (!this.doel && (!this.laatst || zon.reduce((s, x, k) => s + x * this.laatst[k], 0) < Math.cos((0.15 * Math.PI) / 180))) {
      const m = mengsel(opVlak(zon), this.punten, this.driehoeken), data = m.map(([i]) => this.stand(i));
      if (data.some((d) => !d)) return false;
      while (this.voorraad.size > 6) { const [oudste, s] = this.voorraad.entries().next().value; if (!s.data) break; this.voorraad.delete(oudste); }
      this.doel = { zon, data, deel: m.map(([, w]) => w) }; this.plak = 0; this.mengsel = m;
    }
    if (!this.doel) return true;
    const t0 = performance.now(), { P, Q, beeld, begin, doel: { data, deel }, atlas: [AB, AH, AD] } = this, van = this.plak, tot = Math.min(AD, van + (this.laatst ? plakken : AD)), [A, B = A, C = A] = data, [a, b = 0, c = 0] = deel;
    for (let i = begin[van]; i < begin[tot]; i++) {
      const p = P[i] * 4, q = Q[i] * 3;
      for (let k = 0; k < 3; k++) { const x = A[q + k], y = B[q + k], z = C[q + k]; beeld[p + k] = x === y && y === z ? x : log(a * LOS[x] + b * LOS[y] + c * LOS[z]); }
    }
    this.device.queue.writeTexture({ texture: this.raster, origin: [0, 0, van] }, beeld, { offset: van * AB * AH * 4, bytesPerRow: AB * 4, rowsPerImage: AH }, [AB, AH, tot - van]);
    this.plak = tot;
    if (tot === AD) { this.laatst = this.doel.zon; this.doel = null; }
    this.tijd.push(performance.now() - t0); if (this.tijd.length > 300) this.tijd.shift();
    return tot === AD;
  }
  get werkgeheugen() { let n = this.beeld.length + this.P.byteLength * 2; for (const s of this.voorraad.values()) n += s.data?.length || 0; return n; }
  weg() { for (const t of [this.raster, this.lampen, this.tabel]) t.destroy(); }
}
