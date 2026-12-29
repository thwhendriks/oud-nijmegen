// Eén gedeeld spiegelbeeld per zichtbaar glasvlak, ook bij zijgevels en open deuren.
// Kies op schermoppervlak. Werk hoogstens één beeld tegelijk bij en geef ieder beeld
// zijn eigen diepte en camera mee. Zo kan de blik ertussenin blijven bewegen.
import { DWARS, PEIL, VLAK, SPIEGELS } from './shaders.js';
import { een, inprod, keer, kijk, omgekeerd, perspectief, glad } from './wiskunde.js';

// Per kant: waar hij heen kijkt, en wat er in het beeld naar rechts en naar boven ligt. Zelfde volgorde als KANT in shaders.js
export const KANTEN = [[[1, 0, 0], [0, 0, -1], [0, 1, 0]], [[-1, 0, 0], [0, 0, 1], [0, 1, 0]], [[0, 1, 0], [1, 0, 0], [0, 0, -1]], [[0, -1, 0], [1, 0, 0], [0, 0, 1]], [[0, 0, 1], [1, 0, 0], [0, 1, 0]], [[0, 0, -1], [-1, 0, 0], [0, 1, 0]]];
/** De camera voor een kant. Een kubus wordt van binnenuit bekeken, dus in spiegelbeeld. De camera tekent gewoon, en KLAAR draait links en rechts om. */
export const camera = ([voor, rechts, op], p) => { const r = rechts.map((v) => -v); return Float64Array.of(r[0], op[0], -voor[0], 0, r[1], op[1], -voor[1], 0, r[2], op[2], -voor[2], 0, -inprod(r, p), -inprod(op, p), inprod(voor, p), 1); };

/** Lees bij het uitpakken alleen de glasblokjes. Bewaar per driehoek het midden,
 *  de oppervlakte en het vlak, niet de pagina. Vlakken binnen enkele cm delen
 *  één beeld. Kleine kopse kanten en melkglas hoeven geen scherpe spiegel. */
export function glasBlok(m, i, data) {
  const { stap, woorden } = m.groepen[m.groep[i]], w = new Uint32Array(data), h = new Uint8Array(data, m.hoek[i] * 4);
  const punten = [], uit = [];
  for (let j = 0; j <= m.np[i]; j++) {
    const k = m.punt[i] + j * woorden;
    punten.push([m.o[i * 3] + (w[k] & 65535) * stap[0], m.o[i * 3 + 1] + (w[k] >>> 16) * stap[1], m.o[i * 3 + 2] + (w[k + 1] & 65535) * stap[2]]);
  }
  for (let j = 0; j <= m.nd[i] * 3; j += 3) {
    const a = punten[h[j]], b = punten[h[j + 1]], c = punten[h[j + 2]];
    const x = (b[1] - a[1]) * (c[2] - a[2]) - (c[1] - a[1]) * (b[2] - a[2]);
    const y = (b[2] - a[2]) * (c[0] - a[0]) - (c[2] - a[2]) * (b[0] - a[0]);
    const z = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]);
    const opp = Math.hypot(x, z) / 2;
    if (opp < 0.001 || Math.abs(y) > opp * 0.04) continue;
    const p = a.map((v, k) => (v + b[k] + c[k]) / 3);
    const hoek = Math.round(Math.atan2(x, z) * 1000 / Math.PI);
    const nx = Math.sin(hoek * Math.PI / 1000), nz = Math.cos(hoek * Math.PI / 1000);
    uit.push({ p, opp, nx, nz, hoek, d: nx * p[0] + nz * p[2] });
  }
  return uit;
}

// Het dieptebeeld kan een paar frames oud zijn. Projecteer daarom met zijn
// eigen camera en laat de vier buren meetellen tegen dunne roeden en lijsten.
function verscholen({ vp: m, diep, nabij }, x, y, z) {
  const w = m[3] * x + m[7] * y + m[11] * z + m[15];
  if (w < 0.3) return false;
  const [b, h] = PEIL;
  const u = Math.floor((0.5 + 0.5 * (m[0] * x + m[4] * y + m[8] * z + m[12]) / w) * b - 0.5);
  const v = Math.floor((0.5 - 0.5 * (m[1] * x + m[5] * y + m[9] * z + m[13]) / w) * h - 0.5);
  if (u < 0 || u >= b - 1 || v < 0 || v >= h - 1) return false;
  const k = v * b + u;
  return Math.min(diep[k], diep[k + 1], diep[k + b], diep[k + b + 1]) * (w * 0.95 - 0.2) > nabij;
}

/** Van de blokjes in het gewone beeld naar de grootste vlakken, gewogen naar de
 *  kijkhoek. Een ruit aan de rand komt en gaat geleidelijk. */
export function glasVoor(motor, oog, vp, perRad, peiling = motor.peiling) {
  const { keus: k, glasBlokken, stof } = motor, vlakken = new Map(), zoom = Math.hypot(vp[1], vp[5], vp[9]);
  for (let j = 0; j < k.trek.length; j += 3) {
    const g = k.trek[j];
    if (!stof[g].scherp) continue;
    for (let i = k.plekB[g] - k.telB[g]; i < k.plekB[g]; i++) {
      for (const t of glasBlokken.get(k.lijst[i * 2])) {
        const [x, y, z] = t.p, voor = t.nx * oog[0] + t.nz * oog[2] - t.d;
        if (Math.abs(voor) < 0.08 || (stof[g].dikte && voor < 0)) continue;
        const w = vp[3] * x + vp[7] * y + vp[11] * z + vp[15];
        if (w < 0.05) continue;
        const u = vp[0] * x + vp[4] * y + vp[8] * z + vp[12], v = vp[1] * x + vp[5] * y + vp[9] * z + vp[13];
        const rand = Math.max(Math.abs(u), Math.abs(v)) / w, straal = Math.min(1.5, Math.sqrt(t.opp) * zoom / w);
        if (rand >= 1.1 + straal) continue;
        if (peiling && verscholen(peiling, x, y, z)) continue;
        const gewicht = (1 - glad(rand, 0.78, 1.1 + straal)) * Math.min(1, t.opp * Math.abs(voor) / (w * w * w));
        const s = Math.sign(voor), d = Math.round(t.d * s * 25) / 25, sleutel = ((t.hoek + (s > 0 ? 2000 : 3000)) % 2000) + '/' + d;
        let f = vlakken.get(sleutel);
        if (!f) { f = { sleutel, vlak: [s * t.nx, 0, s * t.nz, d], pixels: 0 }; vlakken.set(sleutel, f); }
        f.pixels += gewicht * perRad * perRad;
      }
    }
  }
  return [...vlakken.values()].filter((f) => f.pixels > 64);
}

/** Vlak in de vorm n·p = d, n wijst naar de kijker. Spiegel de camera en
 *  keer de horizontale as terug voor dezelfde volgorde van de hoekpunten.
 *  Vanaf de snede telt de diepte. De marge houdt de eigen ruit uit beeld. */
export function glasCamera(z, vlak, verhouding, schudX = 0, schudY = 0) {
  const [x, , t, d] = vlak, ver = inprod(vlak, z.oog) - d, snij = [x, 0, t, d + 0.045];
  const oog = [z.oog[0] - 2 * x * ver, z.oog[1], z.oog[2] - 2 * t * ver];
  const spiegel = een(); spiegel[0] -= 2 * x * x; spiegel[10] -= 2 * t * t; spiegel[2] = spiegel[8] = -2 * x * t;
  const as = keer(kijk([0, 0, 0], z.yaw, z.pitch, z.rol), spiegel);
  for (let i = 0; i < 12; i += 4) as[i] *= -1;
  const [sx, sy] = z.schuif || [0, 0], ruim = 1.18, fov = 2 * Math.atan(ruim * Math.tan(z.fov * Math.PI / 360)) * 180 / Math.PI;
  const P = perspectief(fov, verhouding, 0.05, [-sx / ruim, sy / ruim]), draai = keer(P, as);
  const vp = draai.slice();
  for (let i = 0; i < 4; i++) vp[12 + i] -= vp[i] * oog[0] + vp[4 + i] * oog[1] + vp[8 + i] * oog[2];
  const J = een(); J[12] = schudX; J[13] = schudY;
  const schud = keer(J, vp), terug = omgekeerd(keer(J, draai));
  // n·straal = a*u + b*v + c bij een afstand 1 langs de kijkas.
  const [a, b, c] = [0, 4, 12].map((j) => x * terug[j] + t * terug[j + 2]);
  const k = 0.95 / Math.max(0.1, c + Math.abs(a) + Math.abs(b));
  for (let j = 0; j < 4; j++) schud[4 * j + 2] = schud[4 * j + 3] - k * (j === 3 ? -snij[3] : snij[j]);
  return { oog, vp, schud, terug, vlak: snij, f: P[5], diepte: [a, b, c, 1 / k, 1 / (ver + 0.045)] };
}

// Bewaar de kleur in lineair licht en 1 / afstand langs de kijkas in alfa.
// Dezelfde inverse afstand is ook tussen de hoekpunten van een vlak lineair.
const KLAAR = VLAK + /* wgsl */`
struct Kant { straal: vec4f, maat: vec4f, licht: vec4f };
@group(0) @binding(0) var<uniform> k: Kant;
@group(0) @binding(1) var kleur: texture_2d<f32>;
@group(0) @binding(2) var diepte: texture_depth_2d;
@group(0) @binding(3) var oud: texture_2d<f32>;
@group(0) @binding(4) var lin: sampler;
@fragment fn fs(@builtin(position) p: vec4f) -> @location(0) vec4f {
  let s = k.maat; let uv = p.xy / s.yz; let pos = uv * k.licht.xy;
  let i = vec2i(pos); let d = textureLoad(diepte, i, 0);
  let r = vec3f((vec2f(i) + 0.5) / k.licht.xy * vec2f(2.0, -2.0) + vec2f(-1.0, 1.0), 1.0);
  let inv = select(0.0, max(0.0, dot(k.straal.xyz, r) - (1.0 - d) * k.straal.w) * s.x, d > 0.0);
  let maat = vec2f(textureDimensions(kleur)); var som = vec3f(0.0);
  for (var j = 0u; j < 4u; j++) {
    let q = pos + (vec2f(f32(j & 1u), f32(j >> 1u)) - 0.5) * 0.8;
    som += min(textureSampleLevel(kleur, lin, clamp(q, vec2f(0.5), k.licht.xy - 0.5) / maat, 0.0).rgb, vec3f(60.0));
  }
  let nu = vec4f(min(som * (0.25 * s.w), vec3f(60000.0)), inv);
  if (k.licht.z == 0.0) { return nu; }
  return mix(nu, textureLoad(oud, vec2i(p.xy), 0), k.licht.z);
}
`;

const OVER = 0.22, RONDEN = 8;       // s om een vlak in te laten vloeien, aantal monsters bij stilstand
// Ook als een beeld lang duurt minstens één tussenstand tonen. Bij een
// snelle monitor de oude laag pas weer beschrijven als de overgang af is.
const aandeel = (b, nu, nr) => b.duur ? glad(Math.min((nu - b.op) / b.duur, (nr - b.begin) / 2), 0, 1) : 1;
const afstand = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);

export class Rondkijk {
  static async maak(motor, N) {
    const x = new Rondkijk(), { device } = motor, module = device.createShaderModule({ code: KLAAR });
    x.p = await device.createRenderPipelineAsync({ layout: 'auto', vertex: { module, entryPoint: 'vs' }, fragment: { module, entryPoint: 'fs', targets: [{ format: 'rgba16float' }] } });
    x.u = device.createBuffer({ size: 48, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
    Object.assign(x, { motor, N, vorige: performance.now(), nr: 0, wanneer: 0, gegevens: new Float32Array(SPIEGELS * 40) });
    return x;
  }
  maat() {
    const { motor: m, N } = this, [B, H] = m.groot;
    // Zonder levend weer past dit binnen het vroegere budget van het
    // scherpe perronbeeld (6 MB). Met weer binnen dat van de twee kubussen.
    const budget = m.weerlicht ? N : 352;
    const deel = Math.min(0.64, budget / Math.sqrt(B * H)), w = Math.max(1, Math.floor(B * deel)), h = Math.max(1, Math.floor(H * deel));
    if (this.w === w && this.h === h) return;
    this.w = w; this.h = h; this.bytes = w * h * SPIEGELS * 16;
    this.tex?.destroy();
    this.tex = m.device.createTexture({ size: [w, h, SPIEGELS * 2], format: 'rgba16float', usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.RENDER_ATTACHMENT });
    this.lagen = Array.from({ length: SPIEGELS * 2 }, (_, i) => this.tex.createView({ dimension: '2d', baseArrayLayer: i, arrayLayerCount: 1 }));
    this.beelden = [];
    m.nieuweGroepen();
  }
  /** Eerst de kandidaten van de gewone camera, dan ten hoogste één opname.
   *  De rest leest door uit zijn vorige opname. Bij wisselen van vlak dooft
   *  het oude eerst uit, zodat nooit een andere gevel in één keer verschijnt. */
  stap(z, vp, perRad) {
    const m = this.motor, nu = performance.now(), dt = Math.min(0.1, (nu - this.vorige) / 1000);
    this.vorige = nu; this.bezig = false;
    if (z.meteen || this.levend !== !!m.weerlicht) this.beelden.length = 0;
    this.levend = !!m.weerlicht;
    const B = this.beelden, L = z.licht;
    const licht = Math.log2(Math.max(1e-6, L.hemelVlak[1] * L.hemelDeel[1] + L.zonKleur[1] * L.zonDeel));
    const lijst = glasVoor(m, z.oog, vp, perRad, z.meteen ? null : m.peiling);
    // Alleen bij dwars glas in beeld is het nodig de tekenstap voor het
    // glas te splitsen. Houd die keuze vast als een roede net voorlangs komt.
    if (lijst.some((f) => Math.abs(f.vlak[2]) < DWARS)) this.dwarsTot = nu + 250;
    this.dwars = nu < this.dwarsTot;
    for (const f of lijst) if (B.some((b) => b.sleutel === f.sleutel)) f.pixels *= 1.35;
    // Een achterliggende gevel kan door de ruit heen nog te zien zijn.
    // Kleine vlakken hoeven daarvoor geen extra tekening van het station.
    lijst.sort((a, b) => b.pixels - a.pixels);
    const grens = Math.max(256, Math.min(8000, (lijst[0]?.pixels || 0) * 0.07));
    const wil = lijst.filter((f) => f.pixels > grens).slice(0, SPIEGELS);
    for (let i = B.length - 1; i >= 0; i--) {
      const b = B[i], f = wil.find((v) => b.sleutel === v.sleutel);
      if (f) b.pixels = f.pixels;
      else if ((b.deel = Math.max(0, b.deel - dt / OVER)) === 0) B.splice(i, 1);
    }
    for (const f of wil) {
      if (B.length >= SPIEGELS || B.some((b) => b.sleutel === f.sleutel)) continue;
      let i = 0; while (B.some((b) => b.i === i)) i++;
      B.push({ ...f, i, laag: 2 * i, deel: 0, aantal: 0 });
    }
    // Als je alleen draait, klopt de bestaande projectie tot aan de marge.
    // Lopen geeft voorrang aan de grootste ruiten en aan wat het langst wacht.
    const druk = m.meting.gpu > 12 || z.schaal < 0.65;
    const interval = druk ? 5 : this.N <= 512 ? 4 : 3;
    let beste, score = 0;
    for (const b of B) {
      if (!wil.some((f) => b.sleutel === f.sleutel)) continue;
      if (b.nu) b.deel = Math.min(1, b.deel + dt / OVER);
      const ver = b.nu ? afstand(b.oog, z.oog) : Infinity;
      const draai = b.nu ? Math.max(Math.abs(z.pitch - b.pitch), Math.abs(z.yaw - b.yaw), Math.abs(z.fov - b.fov) / 60, Math.abs((z.rol || 0) - b.rol)) : Infinity;
      const leeftijd = (nu - b.op) / 1000, verschil = Math.abs(licht - b.licht);
      const zelfde = ver < 0.0001 && draai < 0.0001 && verschil < 0.08 && b.schuif.every((v, i) => v === (z.schuif?.[i] || 0));
      const nodig = !b.nu || ver > 0.003 || draai > 0.065 || verschil > 0.08 || (this.levend && leeftijd > 1) || (z.stil && (!zelfde || b.aantal < RONDEN));
      if (!nodig || (aandeel(b, nu, m.nr) < 1 && ver < 0.8 && draai < 0.15)) continue;
      const waarde = (b.nu ? leeftijd * (1 + Math.min(4, ver * 10 + draai * 10 + verschil)) : 100) * Math.sqrt(Math.min(1e6, b.pixels));
      if (waarde > score) { beste = b; score = waarde; b.mee = zelfde ? Math.min(0.8, b.aantal / (b.aantal + 1)) : 0; }
    }
    if (!z.meteen && beste && (m.nr >= this.wanneer || !beste.nu) && (z.schaduwKaart < 0 || !beste.nu || m.nr > this.wanneer + 2)) {
      this.teken(z, beste, nu, licht, druk);
      this.wanneer = m.nr + interval;
    }
    this.gegevens.fill(0);
    for (const b of B) if (b.nu) {
      const over = aandeel(b, nu, m.nr);
      const sterk = glad(b.deel, 0, 1) * (1 - glad(afstand(b.oog, z.oog), 0.8, 3.5));
      this.gegevens.set([...b.vlak, b.laag, sterk, over, 0, ...b.nu, ...b.oud], b.i * 40);
    }
  }

  teken(z, b, nu, licht, druk) {
    this.bezig = true; this.nr++;
    const { motor: m, w, h } = this, { device } = m;
    const schaal = Math.min(m.groot[0] / w, m.groot[1] / h, z.stil ? 1.6 : druk ? 0.85 : 1.2);
    const breed = Math.max(1, Math.floor(w * schaal)), hoog = Math.max(1, Math.floor(h * schaal));
    const schud = (f, n) => b.mee ? ((b.aantal * f % 1) - 0.5) * 2 / n : 0;
    const cam = glasCamera(z, b.vlak, m.uit[0] / m.uit[1], schud(0.618, breed), schud(0.755, hoog));
    const enc = device.createCommandEncoder();
    m.tekenRond(enc, z, { ...cam, maat: breed, hoog, perRad: h * cam.f / 2, belichting: z.belichting, binnen: z.licht.weer?.[11] > 0.5, draden: b.mee > 0 });
    device.queue.writeBuffer(this.u, 0, Float32Array.of(...cam.diepte, w, h, 1 / z.belichting, breed, hoog, b.mee, 0));
    const laag = b.laag ^ 1, e = enc.beginRenderPass({ colorAttachments: [{ view: this.lagen[laag], loadOp: 'clear', storeOp: 'store' }] });
    e.setPipeline(this.p);
    e.setBindGroup(0, device.createBindGroup({ layout: this.p.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: this.u } }, { binding: 1, resource: m.kleur.createView() }, { binding: 2, resource: m.diepte.createView() }, { binding: 3, resource: this.lagen[b.laag] }, { binding: 4, resource: m.lin }] }));
    e.draw(3); e.end(); device.queue.submit([enc.finish()]);
    const wissel = b.nu && afstand(b.oog, z.oog) < 1 && Math.abs(licht - b.licht) < 1;
    Object.assign(b, { laag, oud: wissel ? b.nu : cam.vp, nu: cam.vp, op: nu, begin: m.nr, duur: wissel ? (z.stil ? 120 : 45) : 0,
      oog: [...z.oog], yaw: z.yaw, pitch: z.pitch, fov: z.fov, rol: z.rol || 0, schuif: [...(z.schuif || [0, 0])], licht, aantal: b.mee ? b.aantal + 1 : 1 });
  }
}
