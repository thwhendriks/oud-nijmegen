// Het spiegelbeeld in een vloer: het model nog eens getekend, vanaf een oog dat even diep onder de vloer zit als het echte oog erboven. Dat klopt op elke plek:
// in een plas staat het station waar het hoort, en in de halvloer de lampen en de ramen. Een rondom-beeld (RONDOM in shaders.js) is op één plek gemaakt, en
// klopt alleen daar. Voor ruiten, muren en ijzer blijft dat rondom-beeld in gebruik.
import { een, keer, kijk, omgekeerd, perspectief } from './wiskunde.js';

export const DEEL = 0.5;            // breedte van het spiegelbeeld tegen die van het scherm
const RUIMER = 1.12;                // iets wijder dan het beeld zelf: een golfje of een schuine steen kijkt net naast de rand
export const TRAPPEN = 7;           // van scherp naar wazig, voor ruwe steen

const VOL = '@vertex fn vs(@builtin(vertex_index) i: u32) -> @builtin(position) vec4f { return vec4f(f32((i << 1u) & 2u) * 2.0 - 1.0, f32(i & 2u) * 2.0 - 1.0, 0.0, 1.0); }\n';
/** Het beeld, met in alfa hoe ver weg het is: 1 / (1 + meters vanaf het oog onder de vloer). Zo kan het verkleinen ook de afstand middelen. */
const EERST = VOL + /* wgsl */`
struct Oog { richting: mat4x4f, maat: vec4f, vp: mat4x4f, oog: vec4f, grens: vec4f, deur: vec4f };      // maat: 1 / breedte, 1 / hoogte, hoe diep het oog zit, k (zie camera)
@group(0) @binding(0) var<uniform> u: Oog;
@group(0) @binding(1) var kleur: texture_2d<f32>;
@group(0) @binding(2) var diepte: texture_depth_2d;
fn kijkt(p: vec2f) -> vec3f { return (u.richting * vec4f(p.x * u.maat.x * 2.0 - 1.0, 1.0 - p.y * u.maat.y * 2.0, 0.0, 1.0)).xyz; }
/** Binnen houdt de vloer op bij de muren. Voorbij een muurvoet kijkt het oog onder de muur door naar buiten, en in een wazige spiegeling lekte dat licht de hal in.
 *  Daar geldt wat er precies aan de voet te zien is. */
fn binnen(p: vec2f) -> vec2f {
  if (u.oog.w < 0.5) { return p; }
  let q = kijkt(p); let c = u.oog.xz + q.xz * (u.maat.z / max(q.y, 1e-4)); let x = clamp(c.x, u.grens.x, u.grens.y);
  let k = vec2f(x, clamp(c.y, u.grens.z, select(u.grens.w, u.deur.x, abs(x) < u.deur.y))); if (all(k == c)) { return p; }
  let v = u.vp * vec4f(k.x, u.oog.y + u.maat.z, k.y, 1.0); if (v.w < 1e-3) { return p; }
  return clamp((v.xy / v.w * vec2f(0.5, -0.5) + 0.5) / u.maat.xy, vec2f(0.5), 1.0 / u.maat.xy - 0.5);
}
@fragment fn fs(@builtin(position) hier: vec4f) -> @location(0) vec4f {
  let p = binnen(hier.xy); let q = kijkt(p); let d = textureLoad(diepte, vec2i(p), 0);
  // richting is zo lang dat zijn deel langs de kijkas 1 is; de diepte is 1 - k * (hoogte boven de vloer / afstand langs de kijkas)
  var ver = 1e4; let helling = q.y - (1.0 - d) / u.maat.w; if (d > 0.0 && helling > 1e-5) { ver = min(u.maat.z / helling * length(q.xyz), 1e4); }
  return vec4f(textureLoad(kleur, vec2i(p), 0).rgb, 1.0 / (1.0 + ver));
}
`;
const KLEINER = VOL + /* wgsl */`
@group(0) @binding(0) var bron: texture_2d<f32>;
@group(0) @binding(1) var lin: sampler;
@fragment fn fs(@builtin(position) p: vec4f) -> @location(0) vec4f {
  // Dertien punten met een zachte rand: met vier punten zie je in een wazige spiegeling de vakjes van het kleine beeld
  let s = 1.0 / vec2f(textureDimensions(bron)); let c = p.xy * 2.0 * s; var som = textureSampleLevel(bron, lin, c, 0.0) * 0.125;
  for (var i = 0u; i < 4u; i++) { let h = vec2f(f32(i & 1u), f32(i >> 1u)) * 2.0 - 1.0; som += textureSampleLevel(bron, lin, c + h * s, 0.0) * 0.125 + textureSampleLevel(bron, lin, c + h * s * 2.0, 0.0) * 0.03125 + textureSampleLevel(bron, lin, c + select(vec2f(0.0, h.y), vec2f(h.y, 0.0), i % 3u == 0u) * s * 2.0, 0.0) * 0.0625; }
  return som;
}
`;

export class Spiegel {
  static async maak(device, formaat) {
    const x = new Spiegel(), prog = (code) => { const module = device.createShaderModule({ code }); return device.createRenderPipelineAsync({ layout: 'auto', vertex: { module, entryPoint: 'vs' }, fragment: { module, entryPoint: 'fs', targets: [{ format: 'rgba16float' }] }, primitive: { topology: 'triangle-list' } }); };
    Object.assign(x, { device, formaat, buf: device.createBuffer({ size: 192, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST }), lin: device.createSampler({ magFilter: 'linear', minFilter: 'linear' }) });
    [x.eerstP, x.kleinP] = await Promise.all([prog(EERST), prog(KLEINER)]);
    return x;
  }
  /** Beelden op maat van het scherm (beeldpunten). */
  maat(breed, hoog) {
    const { device } = this, F = GPUTextureUsage, maat = [breed, hoog].map((v) => Math.max(64, Math.round(v * DEEL)));
    if (this.w === maat[0] && this.h === maat[1]) return;
    this.weg(); [this.w, this.h] = maat;
    const beeld = (format, mipLevelCount = 1) => device.createTexture({ size: maat, format, mipLevelCount, usage: F.RENDER_ATTACHMENT | F.TEXTURE_BINDING });
    this.kleur = beeld(this.formaat); this.diepte = beeld('depth32float'); this.trappen = beeld('rgba16float', TRAPPEN); this.zicht = this.trappen.createView();
    this.trap = Array.from({ length: TRAPPEN }, (_, i) => this.trappen.createView({ baseMipLevel: i, mipLevelCount: 1 }));
    this.eerstG = device.createBindGroup({ layout: this.eerstP.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: this.buf } }, { binding: 1, resource: this.kleur.createView() }, { binding: 2, resource: this.diepte.createView() }] });
    this.kleinG = this.trap.slice(1).map((_, i) => device.createBindGroup({ layout: this.kleinP.getBindGroupLayout(0), entries: [{ binding: 0, resource: this.trap[i] }, { binding: 1, resource: this.lin }] }));
    this.bytes = maat[0] * maat[1] * ((this.formaat === 'rgba16float' ? 8 : 4) + 4 + 8 * 1.334);
  }
  weg() { for (const t of [this.kleur, this.diepte, this.trappen]) t?.destroy(); }
  /** De camera onder de vloer. z: als in motor.teken; vloer: hoogte (m); schud: verschuiving binnen een beeldpunt. */
  camera(z, vloer, verhouding, [jx, jy]) {
    const oog = [z.oog[0], 2 * vloer - z.oog[1], z.oog[2]], diep = z.oog[1] - vloer, fov = (2 * Math.atan(Math.tan((z.fov * Math.PI) / 360) * RUIMER) * 180) / Math.PI;
    const P = perspectief(fov, verhouding, 0.05, z.schuif && [z.schuif[0] / RUIMER, -z.schuif[1] / RUIMER]), kijkt = [z.yaw, -z.pitch, -(z.rol || 0)];
    const J = een(); J[12] = (2 * jx) / this.w; J[13] = (-2 * jy) / this.h;
    const recht = keer(P, kijk(oog, ...kijkt)), vp = keer(J, recht), terug = omgekeerd(keer(J, keer(P, kijk([0, 0, 0], ...kijkt))));
    // De diepte telt vanaf de vloer in plaats van vanaf het oog: wat eronder zit (fundering, tunnel) valt dan vanzelf buiten beeld. k: zo groot dat ook het steilste
    // stuk van het beeld boven nul blijft, want nul is de lucht. De richting uit terug heeft als deel langs de kijkas 1 / dichtbij.
    const as = kijk([0, 0, 0], ...kijkt), hoek = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([x, y]) => { const q = [0, 1, 2].map((i) => terug[i] * x + terug[4 + i] * y + terug[12 + i]), l = -(as[2] * q[0] + as[6] * q[1] + as[10] * q[2]); return q[1] / l; });
    const k = 0.9 / Math.max(0.1, ...hoek);
    const uvVp = Float64Array.from(vp); vp[2] = vp[3]; vp[6] = vp[7] - k; vp[10] = vp[11]; vp[14] = vp[15] + k * vloer;
    const q = [0, 1, 2].map((i) => terug[12 + i]), lang = -(as[2] * q[0] + as[6] * q[1] + as[10] * q[2]);
    this.device.queue.writeBuffer(this.buf, 0, Float32Array.of(...terug.map((v) => v / lang), 1 / this.w, 1 / this.h, diep, k, ...uvVp, ...oog, z.vloer.grens ? 1 : 0, ...(z.vloer.grens || [0, 0, 0, 0, 0, 0]), 0, 0));
    return { oog, recht, vp, uvVp, terug, perRad: this.h / 2 / Math.tan((fov * Math.PI) / 360) };
  }
  /** Na het tekenen: de afstand erbij, en steeds halve beelden voor ruwere steen. */
  verklein(enc) {
    const stap = (view, p, g) => { const r = enc.beginRenderPass({ colorAttachments: [{ view, loadOp: 'clear', storeOp: 'store' }] }); r.setPipeline(p); r.setBindGroup(0, g); r.draw(3); r.end(); };
    stap(this.trap[0], this.eerstP, this.eerstG);
    this.kleinG.forEach((g, i) => stap(this.trap[i + 1], this.kleinP, g));
  }
}
