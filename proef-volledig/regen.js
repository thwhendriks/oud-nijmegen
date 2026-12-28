// Vallende regen over het beeld (#264). Vier gordijnen om je heen, op 1,5 tot 22 m. Elke streep hangt vast in de wereld, dus als je loopt of kijkt schuift hij
// goed mee. Een gordijn valt weg achter wat er staat (de diepte van het beeld) en onder een dak (weer_dak.bin, van licht_raster.py).
// Wordt pas opgehaald met het levende weer, en alleen getekend als het regent.
import { BEELD, VLAK } from './shaders.js?v=my75t28j';

const LAGEN = [[1.8, 0.09, 0.3], [4.5, 0.09, 0.42], [10, 0.11, 0.6], [22, 0.18, 0.9]];        // afstand (m), breedte van een vak (m), hoe goed zichtbaar
const CODE = BEELD + VLAK + /* wgsl */`
struct Regen { kleur: vec4f, val: vec4f, dak: vec4f, dakMaat: vec4f };      // kleur; w: sterkte. val: gevallen (m), schuin (m per m) in x en z, lengte van een streep (m). dak: hoek; w: maat van een vak. dakMaat: stap (m)
@group(1) @binding(0) var<uniform> r: Regen;
@group(1) @binding(1) var diepte: texture_depth_2d;
@group(1) @binding(2) var dak: texture_2d<u32>;
fn lot(p: vec2f) -> vec2f { let q = fract(vec3f(p.xyx) * vec3f(0.1031, 0.1030, 0.0973)); let s = q + dot(q, q.yzx + 33.33); return fract((s.xx + s.yz) * s.zy); }
fn open(p: vec3f) -> bool {
  let i = vec2i(floor((p.xz - r.dak.xz) / r.dak.w));
  if (any(i < vec2i(0)) || any(i >= vec2i(textureDimensions(dak)))) { return true; }
  return p.y > r.dak.y + f32(textureLoad(dak, i, 0).r) * r.dakMaat.x - 0.2;
}
fn gordijn(d: vec3f, plat: f32, ver: f32, vak: f32, z: f32, punt: f32) -> f32 {
  let p = b.oog.xyz + d * (ver / plat); let c = b.vp * vec4f(p, 1.0);
  if (c.w <= 0.0 || c.z / c.w < z || !open(p)) { return 0.0; }
  // over de omtrek een heel aantal vakken; schuin vallen is meeschuiven met de hoogte
  let n = floor(6.2831853 * ver / vak); let naar = vec2f(-d.z, d.x) / plat;
  let u = (atan2(d.z, d.x) / 6.2831853 + 0.5) * n + dot(naar, r.val.yz) * (p.y - b.oog.y) / vak;
  let kol = floor(u); let l1 = lot(vec2f(kol - n * floor(kol / n), ver)); let hoog = 1.1 + l1.x * 0.9;
  let v = (p.y + r.val.x * (0.9 + 0.2 * l1.y)) / hoog + l1.x * 17.0; let rij = floor(v);
  let l2 = lot(vec2f(rij, kol + ver * 7.0));
  if (l2.x > r.kleur.w) { return 0.0; }
  let half = max(0.0016, punt * ver * 0.6);                         // een druppel is smaller dan een beeldpunt: teken hem een punt breed, en zoveel zwakker
  let x = abs(fract(u) - 0.2 - 0.6 * l2.y) * vak; let y = fract(v) * hoog;
  return smoothstep(half, half * 0.3, x) * smoothstep(0.0, r.val.w * 0.3, y) * smoothstep(r.val.w, r.val.w * 0.6, y) * min(1.0, 0.004 / half);
}
@fragment fn fs(@builtin(position) s: vec4f) -> @location(0) vec4f {
  let maat = r.dakMaat.yz; let q = b.richting * vec4f(s.x / maat.x * 2.0 - 1.0, 1.0 - s.y / maat.y * 2.0, 0.0, 1.0); let d = normalize(q.xyz);
  let plat = length(d.xz); if (plat < 0.25) { discard; }
  let z = textureLoad(diepte, vec2i(s.xy / maat * b.scherm.xy), 0); let punt = 1.0 / (b.rest.y * maat.y / b.scherm.y);
  var a = 0.0;
  ${LAGEN.map(([ver, vak, kracht]) => `a += ${kracht.toFixed(2)} * gordijn(d, plat, ${ver.toFixed(1)}, ${vak.toFixed(2)}, z, punt);`).join('\n  ')}
  a *= smoothstep(0.25, 0.6, plat);
  if (a < 0.002) { discard; }
  return vec4f(r.kleur.rgb * min(a, 0.7), min(a, 0.7));
}
`;

export class Regen {
  static async maak(device, { beeldBuf, formaat, dak, info }) {
    const x = new Regen(), module = device.createShaderModule({ code: CODE }), over = { srcFactor: 'one', dstFactor: 'one-minus-src-alpha' };
    x.device = device; x.info = info; x.hoogte = dak; x.t = 0;
    x.p = await device.createRenderPipelineAsync({ layout: 'auto', vertex: { module, entryPoint: 'vs' }, fragment: { module, entryPoint: 'fs', targets: [{ format: formaat, blend: { color: over, alpha: over } }] }, primitive: { topology: 'triangle-list' } });
    x.dak = device.createTexture({ size: info.maat, format: 'r8uint', usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST });
    device.queue.writeTexture({ texture: x.dak }, dak, { bytesPerRow: info.maat[0] }, info.maat);
    x.buf = device.createBuffer({ size: 64, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
    x.g0 = device.createBindGroup({ layout: x.p.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: beeldBuf } }] });
    x.bytes = info.maat[0] * info.maat[1];
    return x;
  }
  /** Ligt er een dak boven deze plek? */
  onderDak([x, y, z]) { const { hoek, cel, stap, maat } = this.info, i = Math.floor((x - hoek[0]) / cel), j = Math.floor((z - hoek[2]) / cel); return i >= 0 && j >= 0 && i < maat[0] && j < maat[1] && hoek[1] + this.hoogte[j * maat[0] + i] * stap > y + 0.5; }
  zet(dt, weer, waait) { this.weer = weer; this.waait = waait; this.t = (this.t + dt) % 600; }
  /** In de laatste stap van het beeld, over alles heen. helder: hoe licht een druppel op het scherm is (0..1). */
  teken(pas, { diepte, breed, hoog, helder }) {
    const { weer, info, device } = this;
    if (!(weer?.regen > 0.05)) return;
    if (this.van !== diepte) { this.van = diepte; this.g1 = device.createBindGroup({ layout: this.p.getBindGroupLayout(1), entries: [{ binding: 0, resource: { buffer: this.buf } }, { binding: 1, resource: diepte.createView() }, { binding: 2, resource: this.dak.createView() }] }); }
    // Een druppel van anderhalve millimeter valt met zo'n 5,5 m/s. Op straat waait het minder dan op 10 m: ongeveer 0,6 daarvan (vuistregels, C)
    const snel = 5.5, scheef = this.waait.map((v) => (v * 0.6) / snel);
    device.queue.writeBuffer(this.buf, 0, Float32Array.of(...helder, Math.min(0.9, 0.12 + 0.11 * weer.regen), this.t * snel, ...scheef, 0.24, ...info.hoek, info.cel, info.stap, breed, hoog, 0));
    pas.setPipeline(this.p); pas.setBindGroup(0, this.g0); pas.setBindGroup(1, this.g1); pas.draw(3);
  }
  weg() { this.dak.destroy(); this.buf.destroy(); }
}
