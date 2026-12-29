// Wat ruiten spiegelen: een rondom-beeld vanaf de plek waar je nu bent, getekend met het model zelf en met de lucht, het licht en de lampen van nu. De beelden
// uit Blender (RONDOM in shaders.js) zijn op één plek en één ochtend gemaakt, en dat van het plein is leeg: geen tramhuisje, geen bomen, geen lantaarns.
// Een ruit laat zien wat je oog aan de andere kant van het glas zou zien, even ver erachter als het er nu voor zit. Daar wordt het beeld gemaakt, zonder alles wat achter
// het glas ligt. De richting klopt dan vanzelf. Elke kant krijgt ook de afstand mee: daarmee zoeken ruiten in een ander vlak op wat zij zien (omzicht in shaders.js).
// Er zijn er twee: het ene is te zien, het andere wordt kant voor kant bijgewerkt en vloeit dan in.
import { VLAK } from './shaders.js?v=my808ae6';
import { een, keer, omgekeerd, perspectief } from './wiskunde.js?v=my808ae6';

const DICHTBIJ = 0.05, K = 0.9;
const OVER = 0.35;                  // s: zo lang vloeit het nieuwe beeld in
const OPNIEUW = { ver: 1.5, licht: 0.1, na: 3 };       // na zoveel meter lopen, zoveel stops ander licht, of zoveel seconden (de wolken drijven)
const VER_WEG = 150;                // m: verder weg is van een ruit niets meer te zien
const TE_VER = 12;                  // m: verder weg klopt er te weinig van, en geldt het beeld uit Blender
/** De vlakken waar de ruiten in liggen: z (m), welke kant ze op kijken, en van en tot welke x. Gemeten in het model, op 1 cm. Liggen er
 *  een paar vlak achter elkaar, dan telt het voorste. */
const VLAKKEN = {
  buiten: [[1.97, 1, -5.3, 5.3], [-0.78, 1, -15, 15], [-2.26, 1, -100, 100], [-15.13, -1, -100, 100], [-15.14, 1, -57.5, -49], [-28.58, 1, -100, 100]],
  hal: [[-0.95, -1, -15, 15], [-9.62, 1, -7, 7], [-15.08, 1, -15, 15]],
};
/** Waar de open deuren staan: van en tot x, van en tot z (m). Hun ruiten staan dwars op die vlakken: die zoeken op wat ze spiegelen in het beeld zelf (inBeeld in shaders.js). */
const DEUREN = [[-14.4, 14.4, -1.4, 2.6], [-14.4, 14.4, -16, -15.2], [-57.6, -49, -16, -15.2]], DEUR_VER = 40;
export const bijDeur = ([x, y, z]) => DEUREN.some(([a, b, c, d]) => Math.hypot(Math.max(a - x, x - b, 0), y - 2, Math.max(c - z, z - d, 0)) < DEUR_VER);
// m: zo ver voor het glas wordt alles weggesneden. Een venster heeft soms twee ruiten, tot 2 cm uit elkaar. Bleef er een staan, dan zag een ruit zichzelf van achteren
const SNIJ = 0.04;
// Sta je stil, dan komen er kort na elkaar acht beelden, elk een fractie verschoven, en telt het gemiddelde: zo worden randen glad en tramdraden dunne lijnen. Daarna blijft het
// vorige beeld voor dit deel meetellen. Eén los beeld maakt van een draad die dunner is dan een beeldpunt een rij streepjes: dan blijven de draden eruit.
const RONDEN = 8, MEE = 0.7, STIL = 0.25;       // STIL: s
// Per kant: waar hij heen kijkt, en wat er in het beeld naar rechts en naar boven ligt. Zelfde volgorde als KANT in shaders.js
export const KANTEN = [[[1, 0, 0], [0, 0, -1], [0, 1, 0]], [[-1, 0, 0], [0, 0, 1], [0, 1, 0]], [[0, 1, 0], [1, 0, 0], [0, 0, -1]], [[0, -1, 0], [1, 0, 0], [0, 0, 1]], [[0, 0, 1], [1, 0, 0], [0, 1, 0]], [[0, 0, -1], [-1, 0, 0], [0, 1, 0]]];
const inp = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], verte = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
/** De camera voor een kant. Een kubus wordt van binnenuit bekeken, dus in spiegelbeeld. De camera tekent gewoon, en KLAAR draait links en rechts om. */
export const camera = ([voor, rechts, op], p) => { const r = rechts.map((v) => -v); return Float64Array.of(r[0], op[0], -voor[0], 0, r[1], op[1], -voor[1], 0, r[2], op[2], -voor[2], 0, -inp(r, p), -inp(op, p), inp(voor, p), 1); };

/** Voor welk vlak met ruiten wordt het beeld gemaakt? Kijken er ruiten twee kanten op, zoals de loketten en de voorwand in de hal, dan telt de kant die het breedst in beeld is.
 *  Daarvan het voorste vlak: wat uitsteekt, zoals het portaal, staat anders in de weg. Geeft [z, kant], of null als je nergens een ruit voor je hebt: dan geldt de plek van je oog
 *  zelf. half: halve kijkhoek opzij. nu: het vlak van dit moment, dat iets langer blijft gelden. */
function vlakVoor([x, , z], yaw, half, binnen, nu) {
  const per = { 1: { breed: 0, dichtst: VER_WEG }, [-1]: { breed: 0, dichtst: VER_WEG } };
  for (const [plek, kant, van, tot] of VLAKKEN[binnen ? 'hal' : 'buiten']) {
    const voor = (z - plek) * kant, rand = half + (nu?.[0] === plek ? 0.1 : 0), a = yaw - (kant > 0 ? 0 : Math.PI), hier = a - 2 * Math.PI * Math.round(a / (2 * Math.PI));
    const [p, q] = [van, tot].map((v) => Math.atan2((x - v) * kant, voor)).sort((v, w) => v - w);
    const breed = Math.min(q, hier + rand) - Math.max(p, hier - rand), k = per[kant];
    if (voor < 0.3 || voor > VER_WEG || breed <= 0) continue;
    k.breed = Math.max(k.breed, breed * (nu?.[1] === kant ? 1.3 : 1));
    if (voor < k.dichtst) { k.dichtst = voor; k.vlak = [plek, kant]; }
  }
  return (per[1].breed > per[-1].breed ? per[1] : per[-1]).vlak || null;
}

/** Verkleint het getekende beeld, zet het in acht bits (de wortel van x / (1 + x), zodat een lamp en de nachtlucht er allebei in passen) en de afstand in alfa. */
const KLAAR = VLAK + /* wgsl */`
struct Kant { maat: vec4f, vlak: vec4f };       // maat: beeldpunten van het getekende beeld en van deze kant, dichtbij (m) of hoe ver achter het glas, deel van het vorige beeld. vlak: zie motor.tekenRond
@group(0) @binding(0) var<uniform> k: Kant;
@group(0) @binding(1) var kleur: texture_2d<f32>;
@group(0) @binding(2) var diepte: texture_depth_2d;
@group(0) @binding(3) var oud: texture_2d<f32>;
@group(0) @binding(4) var lin: sampler;
@fragment fn fs(@builtin(position) p: vec4f) -> @location(0) vec4f {
  let u = k.maat; let keer = u.x / u.y; var som = vec4f(0.0);
  for (var i = 0u; i < 4u; i++) {
    let w = clamp((vec2f(u.y - p.x, p.y) + vec2f(f32(i & 1u), f32(i >> 1u)) * 0.5 - 0.25) * keer, vec2f(0.5), vec2f(u.x - 0.5)); let q = vec2i(w);
    let d = textureLoad(diepte, q, 0); let c = min(textureSampleLevel(kleur, lin, w / vec2f(textureDimensions(kleur)), 0.0).rgb, vec3f(60.0));
    let r = vec3f((vec2f(q) + 0.5) / u.x * vec2f(2.0, -2.0) + vec2f(-1.0, 1.0), 1.0);
    let onder = select(d, dot(k.vlak.xyz, r) - (1.0 - d) / max(k.vlak.w, 1e-3), k.vlak.w > 0.0);        // de diepte telt vanaf het glas, zoals in spiegel.js vanaf de vloer
    var ver = select(1e5, min(u.z / max(onder, 1e-7) * length(r), 1e5), d > 0.0);
    if (k.vlak.w > 0.0 && dot(k.vlak.xyz, r) <= 0.0) { ver = 0.0; }        // van het glas af: onbekend
    som += vec4f(sqrt(c / (1.0 + c)), 1.0 / sqrt(1.0 + ver * 0.25));
  }
  return mix(som * 0.25, textureLoad(oud, vec2i(p.xy), 0), u.w);
}
`;

export class Rondkijk {
  /** N: beeldpunten langs een kant. */
  static async maak(motor, N) {
    const x = new Rondkijk(), { device } = motor, F = GPUTextureUsage, B = GPUBufferUsage, module = device.createShaderModule({ code: KLAAR });
    x.p = await device.createRenderPipelineAsync({ layout: 'auto', vertex: { module, entryPoint: 'vs' }, fragment: { module, entryPoint: 'fs', targets: [{ format: 'rgba8unorm' }] }, primitive: { topology: 'triangle-list' } });
    x.tex = device.createTexture({ size: [N, N, 12], format: 'rgba8unorm', usage: F.TEXTURE_BINDING | F.RENDER_ATTACHMENT });
    x.kant = Array.from({ length: 12 }, (_, i) => x.tex.createView({ dimension: '2d', baseArrayLayer: i, arrayLayerCount: 1 }));
    x.u = device.createBuffer({ size: 32, usage: B.UNIFORM | B.COPY_DST });
    // laag: welk van de twee te zien is. hart: waar elk is gemaakt. kanten: welke kant de ruiten op kijken waar elk voor is (1, -1, of 0: geen). licht: hoe fel elk is opgeslagen. sterk: hoeveel het telt tegen het beeld uit Blender
    Object.assign(x, { motor, N, bytes: N * N * 48, laag: 0, hart: [[0, 0, 0], [0, 0, 0]], kanten: [0, 0], licht: [1, 1], binnen: false, heeft: false, sterk: 0, over: 1, ronde: null, vlak: null, aantal: 0, plek: [0, 0, 0], sinds: 0, op: 0, tel: 0, nr: 0, vorige: performance.now() });
    return x;
  }
  /** Voor Beeld in shaders.js. */
  get gegevens() { const { laag, hart, licht } = this, oud = 1 - laag, g = (t) => t * t * (3 - 2 * t); return [...hart[laag], g(this.sterk), ...hart[oud], g(this.over), laag, 1 / licht[laag], 1 / licht[oud], this.binnen ? 1 : 0, this.kanten[laag], this.kanten[oud], 0, 0]; }

  /** Voor elk beeld, voordat de motor aan het beeld zelf begint: hij gebruikt even diens lijsten en tekenvlak. */
  stap(z) {
    const nu = performance.now(), dt = Math.min(0.1, (nu - this.vorige) / 1000), binnen = z.licht.weer[11] > 0.5, { laag } = this;
    this.vorige = nu; this.bezig = false;
    // Na een sprong in plaats, tijd of weer klopt er niets meer van
    if (z.meteen) { this.heeft = false; this.sterk = 0; this.over = 1; this.ronde = null; return; }
    const [B, H] = this.motor.uit, vlak = vlakVoor(z.oog, z.yaw, Math.atan((Math.tan((z.fov * Math.PI) / 360) * B) / H), binnen, this.vlak), hart = vlak ? [z.oog[0], z.oog[1], 2 * vlak[0] - z.oog[2]] : z.oog, ander = vlak?.[0] !== this.vlak?.[0] || vlak?.[1] !== this.vlak?.[1];
    const ver = ander ? 0 : verte(hart, this.hart[laag]), klopt = this.heeft && this.binnen === binnen && ver < TE_VER;
    this.sterk = Math.min(1, Math.max(0, this.sterk + (klopt ? dt : -dt) / 0.2));
    if (verte(z.oog, this.plek) > 1e-3) { this.plek = [...z.oog]; this.sinds = nu; }
    if (this.over < 1) { this.over = Math.min(1, this.over + dt / OVER); return; }
    let r = this.ronde;
    if (r && (r.binnen !== binnen || (r.vlak?.[0] === vlak?.[0] && verte(hart, r.hart) > TE_VER / 2))) r = this.ronde = null;
    if (!r) {
      const L = z.licht, helder = [...L.hemelDeel, ...L.zonKleur.map((v) => v * L.zonDeel)], anders = !this.helder || helder.some((v, k) => Math.abs(Math.log2((v + 1e-3) / (this.helder[k] + 1e-3))) > OPNIEUW.licht);
      // Loop je niet, dan blijft het hart waar het is: dan kan het vorige beeld meetellen
      const zelfde = klopt && !ander && ver < 0.02, bijwerken = nu - this.sinds > STIL * 1000 && (!zelfde || this.aantal < RONDEN);
      if ((klopt && !ander && ver < OPNIEUW.ver && !anders && !bijwerken && nu - this.op < OPNIEUW.na * 1000) || !this.motor.glasInBeeld) return;
      r = this.ronde = { hart: zelfde ? this.hart[laag] : [...hart], vlak, binnen, helder, belichting: zelfde && !anders ? this.licht[laag] : z.belichting, mee: zelfde && !anders ? Math.min(this.aantal / (this.aantal + 1), MEE) : 0, haast: !klopt, k: 0 };
      this.nr++;
    }
    // De kant die van het glas af kijkt, het gebouw in, is onbekend: afstand nul
    if (r.vlak && r.k === (r.vlak[1] > 0 ? 5 : 4)) this.leeg(r.k++);
    if (r.k < 6 && (r.haast || this.tel++ % 3 === 0)) this.teken(z, r);
    if (r.k < 6) return;
    this.laag = 1 - laag; this.hart[this.laag] = r.hart; this.kanten[this.laag] = r.vlak ? r.vlak[1] : 0; this.licht[this.laag] = r.belichting; this.binnen = r.binnen; this.vlak = r.vlak; this.aantal = r.mee ? this.aantal + 1 : 1; this.helder = r.helder;
    this.over = klopt ? 0 : 1; this.heeft = true; this.ronde = null; this.op = nu;
  }
  teken(z, r) {
    this.bezig = true;
    const { motor: m, N } = this, { device } = m, k = r.k++, M = Math.min(2 * N, ...m.groot), P = perspectief(90, 1, DICHTBIJ), J = een();
    J[12] = ((((this.nr * 0.618) % 1) - 0.5) * 2) / M; J[13] = ((((this.nr * 0.755) % 1) - 0.5) * 2) / M;
    const as = camera(KANTEN[k], r.hart), vp = keer(P, as), schud = keer(J, vp), terug = omgekeerd(keer(J, keer(P, camera(KANTEN[k], [0, 0, 0]))));
    // Achter het glas staat de muur ervoor. Daarom telt de diepte vanaf het glasvlak: wat erachter ligt valt weg. K: zo groot dat ook de steilste hoek van een kant past
    let deel = [0, 0, 0, 0], voor = DICHTBIJ;
    const snij = r.vlak && [r.vlak[0] + r.vlak[1] * SNIJ, r.vlak[1]];
    if (snij) { const [plek, kant] = snij; voor = Math.abs(r.hart[2] - plek); for (let i = 0; i < 4; i++) schud[i * 4 + 2] = schud[i * 4 + 3] - (i === 2 ? K * kant : i === 3 ? -K * kant * plek : 0); deel = [as[8] * kant, as[9] * kant, -as[10] * kant, K]; }
    const enc = device.createCommandEncoder();
    m.tekenRond(enc, z, { vlak: snij, vp, schud, terug, oog: r.hart, maat: M, perRad: N / 2, belichting: r.belichting, binnen: r.binnen, draden: r.mee > 0 });
    device.queue.writeBuffer(this.u, 0, Float32Array.of(M, N, voor, r.mee, ...deel));
    const e = enc.beginRenderPass({ colorAttachments: [{ view: this.kant[(1 - this.laag) * 6 + k], loadOp: 'clear', storeOp: 'store' }] });
    e.setPipeline(this.p);
    e.setBindGroup(0, device.createBindGroup({ layout: this.p.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: this.u } }, { binding: 1, resource: m.kleur.createView() }, { binding: 2, resource: m.diepte.createView() }, { binding: 3, resource: this.kant[this.laag * 6 + k] }, { binding: 4, resource: m.lin }] }));
    e.draw(3); e.end();
    device.queue.submit([enc.finish()]);
  }
  leeg(k) {
    const { device } = this.motor, enc = device.createCommandEncoder();
    enc.beginRenderPass({ colorAttachments: [{ view: this.kant[(1 - this.laag) * 6 + k], loadOp: 'clear', clearValue: [0, 0, 0, 1], storeOp: 'store' }] }).end();
    device.queue.submit([enc.finish()]);
  }
  weg() { this.tex.destroy(); this.u.destroy(); }
}
