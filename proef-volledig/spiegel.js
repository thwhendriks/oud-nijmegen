// Het spiegelbeeld van het station in de natte straat, vanuit een oog onder het straatpeil.
// De halvloer gebruikt het zachte licht uit de omgevingskaart (vast in shaders.js).
import { lichtverschil } from './reflecties.js?v=mybj6n21';
import { een, keer, kijk, omgekeerd, perspectief } from './wiskunde.js?v=mybj6n21';

export const DEEL = 0.5;            // breedte van het spiegelbeeld tegen die van het scherm
const RUIMER = [1.25, 1.12];        // wijder dan het beeld zelf, opzij en in de hoogte: een golfje of een schuine steen kijkt net naast de rand
const MEE = 1 / 8;                  // zoveel telt een nieuw beeld mee. Een lamp is hier maar een paar beeldpunten groot: zonder verleden flikkert hij als je loopt
export const TRAPPEN = 7;           // van scherp naar wazig, voor ruwe steen

const VOL = '@vertex fn vs(@builtin(vertex_index) i: u32) -> @builtin(position) vec4f { return vec4f(f32((i << 1u) & 2u) * 2.0 - 1.0, f32(i & 2u) * 2.0 - 1.0, 0.0, 1.0); }\n';
/** Het beeld, gemiddeld met de vorige beelden, met in alfa hoe ver weg het is: 1 / (1 + meters vanaf het oog onder de vloer). Zo kan het verkleinen ook de afstand middelen. */
const EERST = VOL + /* wgsl */`
struct Oog { richting: mat4x4f, maat: vec4f, oog: vec4f,      // maat: 1 / breedte, 1 / hoogte, hoe diep het oog zit, k (zie camera)
  nu: mat4x4f, was: mat4x4f, toen: vec4f, marge: vec4f };      // nu, was: zonder schudden, dit beeld en het vorige. toen: het oog van toen, w: zoveel telt het verleden. marge: buiten het scherm, z: belichting tegen toen
@group(0) @binding(0) var<uniform> u: Oog;
@group(0) @binding(1) var kleur: texture_2d<f32>;
@group(0) @binding(2) var diepte: texture_depth_2d;
@group(0) @binding(3) var oud: texture_2d<f32>;
@group(0) @binding(4) var lin: sampler;
fn kijkt(p: vec2f) -> vec3f { return (u.richting * vec4f(p.x * u.maat.x * 2.0 - 1.0, 1.0 - p.y * u.maat.y * 2.0, 0.0, 1.0)).xyz; }
/** Hoe ver weg staat wat hier te zien is (m)? richting is zo lang dat zijn deel langs de kijkas 1 is; de diepte is 1 - k * (hoogte boven de vloer / afstand langs de kijkas). */
fn verte(i: vec2i, q: vec3f) -> f32 {
  let d = textureLoad(diepte, clamp(i, vec2i(0), vec2i(textureDimensions(diepte)) - 1), 0); let helling = q.y - (1.0 - d) / u.maat.w;
  return select(1e4, min(u.maat.z / max(helling, 1e-6) * length(q), 1e4), d > 0.0 && helling > 1e-5);
}
fn plek(m: mat4x4f, p: vec3f) -> vec3f { let v = m * vec4f(p, 1.0); return vec3f(v.xy / v.w * vec2f(0.5, -0.5) + 0.5, v.w); }
@fragment fn fs(@builtin(position) hier: vec4f) -> @location(0) vec4f {
  let i = vec2i(hier.xy); let p = vec2f(i) + 0.5; let q = kijkt(p); let ver = verte(i, q); let uv = p * u.maat.xy;
  var c = textureLoad(kleur, i, 0).rgb;
  // In de strook buiten het scherm dooft een felle lamp uit: anders is zijn gloed op ruwe steen in één klap weg als hij uit het spiegelbeeld valt
  let r = min(uv, 1.0 - uv) / u.marge.xy; let f = clamp(min(r.x, r.y), 0.0, 1.0); c *= min(1.0, exp2(f * 12.0) * select(1.0, 1e6, f >= 1.0) / max(max(c.r, max(c.g, c.b)), 1e-6));
  let nieuw = vec4f(c, 1.0 / (1.0 + ver)); if (u.toen.w <= 0.0) { return nieuw; }
  // Waar stond dit punt in het vorige spiegelbeeld? Stond daar iets anders (het zat achter een zuil), dan telt dat niet mee. Vergeleken met de buren, want
  // door het schudden wisselt een rand elk beeld.
  let P = u.oog.xyz + normalize(q) * ver; let a = plek(u.nu, P); let b = plek(u.was, P); let w = uv + b.xy - a.xy;
  if (b.z <= 0.0 || any(w < vec2f(0.0)) || any(w > vec2f(1.0))) { return nieuw; }
  var dicht = ver; var verst = ver; var buren = array<vec2i, 4>(vec2i(1, 0), vec2i(-1, 0), vec2i(0, 1), vec2i(0, -1));
  for (var k = 0; k < 4; k++) { let n = i + buren[k]; let v = verte(n, kijkt(vec2f(n) + 0.5)); dicht = min(dicht, v); verst = max(verst, v); }
  let h = textureSampleLevel(oud, lin, w, 0.0); let toen = 1.0 / max(h.a, 1e-4) - 1.0; let schoof = distance(P, u.toen.xyz) - ver;
  let past = smoothstep(0.75, 0.9, (toen + 0.1) / (dicht + schoof + 0.1)) * (1.0 - smoothstep(1.1, 1.3, (toen + 0.1) / (verst + schoof + 0.1)));
  return mix(nieuw, vec4f(h.rgb * u.marge.z, h.a), u.toen.w * past);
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
    Object.assign(x, { device, formaat, buf: device.createBuffer({ size: 256, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST }), lin: device.createSampler({ magFilter: 'linear', minFilter: 'linear' }) });
    [x.eerstP, x.kleinP] = await Promise.all([prog(EERST), prog(KLEINER)]);
    return x;
  }
  /** Beelden op maat van het scherm (beeldpunten). */
  maat(breed, hoog) {
    const { device } = this, F = GPUTextureUsage, maat = [(breed * RUIMER[0]) / RUIMER[1], hoog].map((v) => Math.max(64, Math.round(v * DEEL)));
    if (this.w === maat[0] && this.h === maat[1]) return;
    this.weg(); [this.w, this.h] = maat;
    const beeld = (format, mipLevelCount = 1, usage = F.RENDER_ATTACHMENT) => device.createTexture({ size: maat, format, mipLevelCount, usage: usage | F.TEXTURE_BINDING });
    this.kleur = beeld(this.formaat); this.diepte = beeld('depth32float'); this.trappen = beeld('rgba16float', TRAPPEN, F.RENDER_ATTACHMENT | F.COPY_SRC); this.oud = beeld('rgba16float', 1, F.COPY_DST); this.vorig = this.laatste = null; this.zicht = this.trappen.createView();
    this.trap = Array.from({ length: TRAPPEN }, (_, i) => this.trappen.createView({ baseMipLevel: i, mipLevelCount: 1 }));
    this.eerstG = device.createBindGroup({ layout: this.eerstP.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: this.buf } }, { binding: 1, resource: this.kleur.createView() }, { binding: 2, resource: this.diepte.createView() }, { binding: 3, resource: this.oud.createView() }, { binding: 4, resource: this.lin }] });
    this.kleinG = this.trap.slice(1).map((_, i) => device.createBindGroup({ layout: this.kleinP.getBindGroupLayout(0), entries: [{ binding: 0, resource: this.trap[i] }, { binding: 1, resource: this.lin }] }));
    this.bytes = maat[0] * maat[1] * ((this.formaat === 'rgba16float' ? 8 : 4) + 4 + 8 * 2.334);
  }
  weg() { for (const t of [this.kleur, this.diepte, this.trappen, this.oud]) t?.destroy(); }
  // Boven budget één keer hergebruiken. Gebruik in de hoofdshader altijd
  // het actuele oog, met de projectie, oorsprong en belichting van de opname.
  // Een snelle zwaai, sprong, andere lens of zon vraagt meteen vers beeld.
  opname(z, vloer, verhouding, schud, nr, kosten, licht) {
    const oud = this.laatste, tijd = performance.now();
    // Een smalle strook natte straat door een opening kan bij een kleine
    // beweging twee beelden mee. Houd de echte kijkstraal en controleer
    // de totale verplaatsing sinds de laatste opname, ook bij lage fps.
    const klein = z.vloer?.klein && oud?.klein;
    if (oud && (klein || kosten > 11) && nr > oud.nr &&
        nr - oud.nr <= (klein ? 2 : 1) && tijd - oud.tijd < (klein ? 56 : 45) &&
        !z.meteen && !z.stil && oud.vloer === vloer && oud.fov === z.fov &&
        Math.abs(oud.yaw - z.yaw) + Math.abs(oud.pitch - z.pitch) + Math.abs(oud.rol - (z.rol || 0)) < 0.045 &&
        (z.schuif?.[0] || 0) === oud.x && (z.schuif?.[1] || 0) === oud.y &&
        Math.hypot(oud.oog[0] - z.oog[0], 2 * vloer - oud.oog[1] - z.oog[1], oud.oog[2] - z.oog[2])
          < Math.min(0.25, 0.06 * (z.oog[1] - vloer)) && lichtverschil(oud.licht, licht) < 0.08) return oud;
    // Stop ook het middelen van opeenvolgende opnamen bij een andere lucht.
    if (oud && lichtverschil(oud.licht, licht) >= 0.08) this.vorig = null;
    return this.laatste = { ...this.camera(z, vloer, verhouding, schud), nr, tijd, licht, vloer,
      klein: !!z.vloer?.klein, yaw: z.yaw, pitch: z.pitch, rol: z.rol || 0, fov: z.fov, x: z.schuif?.[0] || 0, y: z.schuif?.[1] || 0, belichting: z.belichting };
  }
  /** De camera onder de vloer. z: als in motor.teken; vloer: hoogte (m); schud: verschuiving binnen een beeldpunt. */
  camera(z, vloer, verhouding, [jx, jy]) {
    const oog = [z.oog[0], 2 * vloer - z.oog[1], z.oog[2]], diep = z.oog[1] - vloer, fov = (2 * Math.atan(Math.tan((z.fov * Math.PI) / 360) * RUIMER[1]) * 180) / Math.PI;
    const P = perspectief(fov, (verhouding * RUIMER[0]) / RUIMER[1], 0.05, z.schuif && [z.schuif[0] / RUIMER[0], -z.schuif[1] / RUIMER[1]]), kijkt = [z.yaw, -z.pitch, -(z.rol || 0)];
    const J = een(); J[12] = (2 * jx) / this.w; J[13] = (-2 * jy) / this.h;
    const recht = keer(P, kijk(oog, ...kijkt)), vp = keer(J, recht), terug = omgekeerd(keer(J, keer(P, kijk([0, 0, 0], ...kijkt))));
    // De diepte telt vanaf de vloer in plaats van vanaf het oog: wat eronder zit (fundering, tunnel) valt dan vanzelf buiten beeld. k: zo groot dat ook het steilste
    // stuk van het beeld boven nul blijft, want nul is de lucht. De richting uit terug heeft als deel langs de kijkas 1 / dichtbij.
    const as = kijk([0, 0, 0], ...kijkt), hoek = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([x, y]) => { const q = [0, 1, 2].map((i) => terug[i] * x + terug[4 + i] * y + terug[12 + i]), l = -(as[2] * q[0] + as[6] * q[1] + as[10] * q[2]); return q[1] / l; });
    const k = 0.9 / Math.max(0.1, ...hoek);
    vp[2] = vp[3]; vp[6] = vp[7] - k; vp[10] = vp[11]; vp[14] = vp[15] + k * vloer;
    const q = [0, 1, 2].map((i) => terug[12 + i]), lang = -(as[2] * q[0] + as[6] * q[1] + as[10] * q[2]);
    const v = this.vorig?.vloer === vloer && !z.meteen ? this.vorig : null; this.vorig = { vp: recht, oog, vloer, belichting: z.belichting };
    this.device.queue.writeBuffer(this.buf, 0, Float32Array.of(...terug.map((x) => x / lang), 1 / this.w, 1 / this.h, diep, k, ...oog, 0,
      ...recht, ...(v || this.vorig).vp, ...(v || this.vorig).oog, v ? 1 - MEE : 0, ...RUIMER.map((x) => 0.5 - 0.5 / x), v ? z.belichting / v.belichting : 1, 0));
    return { oog, recht, vp, terug, perRad: this.h / 2 / Math.tan((fov * Math.PI) / 360) };
  }
  /** Na het tekenen: de afstand en het verleden erbij, en steeds halve beelden voor ruwere steen. */
  verklein(enc) {
    const stap = (view, p, g) => { const r = enc.beginRenderPass({ colorAttachments: [{ view, loadOp: 'clear', storeOp: 'store' }] }); r.setPipeline(p); r.setBindGroup(0, g); r.draw(3); r.end(); };
    stap(this.trap[0], this.eerstP, this.eerstG);
    this.kleinG.forEach((g, i) => stap(this.trap[i + 1], this.kleinP, g));
    enc.copyTextureToTexture({ texture: this.trappen }, { texture: this.oud }, [this.w, this.h]);
  }
}
