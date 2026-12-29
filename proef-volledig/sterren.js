// De sterrenhemel van de levende lucht (lucht.js): de echte sterren, de planeten en de Melkweg, zoals ze op dat tijdstip boven Nijmegen stonden.
//
// De sterren komen uit de catalogus van Hipparcos (sterren_data.js, gemaakt door gereedschap/sterren.mjs). Hoe de hemel gedraaid staat en waar de planeten
// zijn, rekent astronomy-engine uit (MIT, Don Cross). Alles wordt bij de lucht opgeteld, dus in de schemering komen de helderste het eerst tevoorschijn,
// achter een wolk of in de mist verdwijnen ze, en vlak boven de horizon zijn ze zwakker en roder. Wordt pas opgehaald als het donker wordt.
import { BEELD, VLAK } from './shaders.js?v=my808ae6';
import { MELKWEG, STERREN } from './sterren_data.js?v=my808ae6';
import { PLEK, glad } from './weer.js?v=my808ae6';

const RAD = Math.PI / 180;
// zon: tussen deze standen van de zon (graden) verschijnen ze. kracht: zoveel feller dan in het echt tegen de zon van de kijker; de nachtlucht en de lantaarns
// zijn dat ook. trap: verschil per helderheidsklasse, als macht van tien. In het echt 0,4; op een scherm vallen de zwakke sterren dan weg of zijn de
// heldere vlekken. melkweg: hoogste straling tegen die van de nachtlucht, blauwig, want zo ziet je oog zwak licht. Allemaal keuzes op het oog (C).
export const STER = { zon: [-5, -11], kracht: 28, trap: 0.37, melkweg: 1.7, breed: 0.62, wissel: 0.32 };
const PLANETEN = [['Mercury', 0.9], ['Venus', 0.8], ['Mars', 1.5], ['Jupiter', 0.85], ['Saturn', 1]];
const bytes = (t) => Uint8Array.from(atob(t), (c) => c.charCodeAt(0));

/** De kleur van een ster bij zijn B-V, met helderheid 1. De temperatuur volgens Ballesteros (2012), de kleur daarbij uit de wet van Planck op drie golflengten.
 *  Je oog ziet 's nachts weinig kleur: half zo sterk dus. */
export function sterKleur(bv) {
  const T = 4600 * (1 / (0.92 * bv + 1.7) + 1 / (0.92 * bv + 0.62)), planck = (nm, t) => (560 / nm) ** 5 / (Math.exp(14387770 / (nm * t)) - 1) * (Math.exp(14387770 / (560 * t)) - 1);
  const k = [612, 549, 465].map((nm) => planck(nm, T) / planck(nm, 6000)), h = k[0] * 0.2126 + k[1] * 0.7152 + k[2] * 0.0722;
  return k.map((v) => Math.sqrt(v / h));
}
/** Hoe de hemelbol (2000: x naar het lentepunt, z naar de noordpool) nu gedraaid staat: drie kolommen van drie, naar de assen van de kijker. */
export function draaiing(A, tijd, plek = PLEK) {
  const { rot } = A.Rotation_EQJ_HOR(A.MakeTime(tijd), new A.Observer(plek.breedte, plek.lengte, 0)), c = Math.cos(plek.as * RAD), s = Math.sin(plek.as * RAD);
  return rot.map(([noord, west, op]) => [noord * c - west * s, op, -west * c - noord * s]);        // zie richting in weer.js
}
/** De planeten die met het blote oog te zien zijn: [richting op de hemelbol van 2000, helderheid, B-V]. */
export function planeten(A, tijd) {
  const t = A.MakeTime(tijd);
  return PLANETEN.map(([naam, bv]) => { const v = A.GeoVector(naam, t, true), l = Math.hypot(v.x, v.y, v.z); return [[v.x / l, v.y / l, v.z / l], A.Illumination(naam, t).mag, bv]; });
}

const code = (lucht) => BEELD + VLAK + lucht + /* wgsl */`
struct Hemel { draai: mat3x3f, stand: vec4f, melk: vec4f };        // stand: kracht, seconden, breedte van een ster in beeldpunten, hoeveel ze fonkelen. melk: kleur van de Melkweg
struct Ster { plek: vec4f, kleur: vec4f };                         // plek.w: 1 voor een ster, 0 voor een planeet: dat is een schijfje en fonkelt niet. kleur.w: zoveel breder
@group(2) @binding(0) var<uniform> s: Hemel;
@group(2) @binding(1) var<storage, read> sterren: array<Ster>;
@group(2) @binding(2) var melkweg: texture_2d<f32>;
// Wat er van een ster overblijft: 0,16 (rood) tot 0,38 (blauw) helderheidsklasse per dikte van de dampkring, en dan wolken, sluier en mist.
fn overBlijft(d: vec3f) -> vec3f {
  let h = max(d.y, 0.0); let dik = 1.0 / (h + 0.15 * pow(h * 57.3 + 3.885, -1.253));
  return exp(-vec3f(0.147, 0.221, 0.35) * dik) * (wolk(d).b * (1.0 - ijs(d).z) * exp(-l.weer.w * 0.22 / max(d.y + 0.02, 0.02)));
}
struct Punt { @builtin(position) p: vec4f, @location(0) uv: vec2f, @location(1) @interpolate(flat) kleur: vec3f };
@vertex fn vsSter(@builtin(vertex_index) i: u32, @builtin(instance_index) n: u32) -> Punt {
  let ster = sterren[n]; let d = s.draai * ster.plek.xyz; let q = b.vp * vec4f(d, 0.0); var uit: Punt;
  uit.p = vec4f(0.0, 0.0, -1.0, 1.0);                             // buiten beeld
  if (d.y < 0.01 || q.w <= 0.0 || any(abs(q.xy) > vec2f(q.w * 1.02))) { return uit; }
  // Een punt van het beeld kan groter zijn dan je oog scherp ziet (twee boogminuten). Daarover wordt het licht verdeeld: zoom je in, dan blijft een ster een punt.
  let perPunt = length((b.richting * vec4f(0.0, 2.0 / b.scherm.y, 0.0, 0.0)).xyz) / length((b.richting * vec4f(0.0, 0.0, 0.0, 1.0)).xyz);
  let breed = max(s.stand.z, 6e-4 / perPunt) * ster.kleur.w; let hoek = breed * perPunt;
  let laag = 1.0 / max(d.y, 0.12); let f = f32(n) * 2.399; let t = s.stand.y;
  // fonkelen: drie golven door elkaar, laag aan de hemel sterker
  let tril = sin(t * 7.1 + f) * 0.45 + sin(t * 11.7 + f * 1.7) * 0.35 + sin(t * 4.3 + f * 2.3) * 0.3;
  let fonkel = max(0.25, 1.0 + ster.plek.w * s.stand.w * min(0.35 + 0.12 * laag, 1.2) * tril);
  let k = i32(i); let hoekpunt = vec2f(f32(k & 1), f32(k >> 1)) * 2.0 - 1.0; let straal = breed * 3.2;
  uit.uv = hoekpunt * 3.2; uit.p = vec4f(q.xy / q.w + hoekpunt * straal * 2.0 / b.scherm.xy, 0.0, 1.0);
  uit.kleur = ster.kleur.rgb * overBlijft(d) * (s.stand.x * fonkel / (6.2832 * hoek * hoek) * b.oog.w);
  return uit;
}
@fragment fn fsSter(v: Punt) -> @location(0) vec4f { return vec4f(min(v.kleur * exp(-0.5 * dot(v.uv, v.uv)), vec3f(24.0)), 0.0); }
@fragment fn fsMelk(@builtin(position) p: vec4f) -> @location(0) vec4f {
  let q = b.richting * vec4f(p.x / b.scherm.x * 2.0 - 1.0, 1.0 - p.y / b.scherm.y * 2.0, 0.0, 1.0); let d = normalize(q.xyz);
  if (d.y < 0.01) { return vec4f(0.0); }
  let e = d * s.draai;                                            // terug naar de hemelbol
  let uv = vec2f(atan2(e.y, e.x) / (2.0 * PI), asin(clamp(e.z, -1.0, 1.0)) / PI + 0.5);
  // korrelig, want het zijn sterren: twee grove golven uit de ruis van de wolken
  let g = textureSampleLevel(ruis, rond, e * 3.1, 0.0).b * 0.6 + textureSampleLevel(ruis, rond, e * 7.3 + 0.4, 0.0).b * 0.4;
  let m = textureSampleLevel(melkweg, lin, uv, 0.0).r;
  return vec4f(s.melk.rgb * (m * mix(0.7, 1.3, g) * b.oog.w) * overBlijft(d), 0.0);
}
`;

export class Sterren {
  /** kleur: het deel van lucht.js dat de wolken opzoekt. groepLucht(pijplijn, k): dezelfde gegevens als voor de lucht. telefoon: alleen wat zonder verrekijker opvalt. */
  static async maak(device, { formaat, beeldBuf, kleur, groepLucht, sterkte }) {
    await import('./lib/astronomy.browser.min.js?v=my808ae6');
    const x = new Sterren(), F = GPUTextureUsage, B = GPUBufferUsage, A = globalThis.Astronomy, d = bytes(STERREN), v = new DataView(d.buffer);
    if (!A?.Rotation_EQJ_HOR) throw new Error('astronomy-engine geeft geen Rotation_EQJ_HOR');
    Object.assign(x, { device, A, sterkte, vast: d.length / 8, gegevens: new Float32Array(20), draaiOp: NaN, planeetOp: NaN, sterk: 0 });
    x.aantal = x.vast + PLANETEN.length;
    const rij = (x.rij = new Float32Array(x.aantal * 8));
    for (let i = 0; i < x.vast; i++) x.zetSter(i + PLANETEN.length, [0, 2, 4].map((k) => v.getInt16(i * 8 + k, true) / 32767), (d[i * 8 + 6] / 255) * 9 - 2, (d[i * 8 + 7] / 255) * 3 - 0.5, 1);
    x.buf = device.createBuffer({ size: 80, usage: B.UNIFORM | B.COPY_DST }); x.sterBuf = device.createBuffer({ size: rij.byteLength, usage: B.STORAGE | B.COPY_DST });
    device.queue.writeBuffer(x.sterBuf, 0, rij);
    x.melk = device.createTexture({ size: [MELKWEG.breed, MELKWEG.hoog], format: 'r8unorm', usage: F.TEXTURE_BINDING | F.COPY_DST });
    device.queue.writeTexture({ texture: x.melk }, bytes(MELKWEG.data), { bytesPerRow: MELKWEG.breed }, [MELKWEG.breed, MELKWEG.hoog]);
    const module = device.createShaderModule({ code: code(kleur) }), plus = { srcFactor: 'one', dstFactor: 'one', operation: 'add' };
    const teken = (vs, fs, topology) => device.createRenderPipelineAsync({ layout: 'auto', vertex: { module, entryPoint: vs }, fragment: { module, entryPoint: fs, targets: [{ format: formaat, blend: { color: plus, alpha: plus } }] }, primitive: { topology }, depthStencil: { format: 'depth32float', depthWriteEnabled: false, depthCompare: 'equal' } });
    [x.sterP, x.melkP] = await Promise.all([teken('vsSter', 'fsSter', 'triangle-strip'), teken('vs', 'fsMelk', 'triangle-list')]);
    const groep = (p, i, entries) => device.createBindGroup({ layout: p.getBindGroupLayout(i), entries });
    [x.sterG, x.melkG] = [x.sterP, x.melkP].map((p, k) => ({ beeld: groep(p, 0, [{ binding: 0, resource: { buffer: beeldBuf } }]), lucht: [0, 1, 2].map((w) => groepLucht(p, w)), eigen: groep(p, 2, [{ binding: 0, resource: { buffer: x.buf } }, ...(k ? [{ binding: 2, resource: x.melk.createView() }] : [{ binding: 1, resource: { buffer: x.sterBuf } }])]) }));
    return x;
  }
  zetSter(i, plek, mag, bv, ster) {
    // een ster van helderheid 0 geeft 2,54 microlux; de zon buiten de dampkring 128000 lux
    const licht = (2.54e-6 / 128000) * 10 ** (-STER.trap * mag);
    this.rij.set([...plek, ster, ...sterKleur(bv).map((k) => k * licht), 1 + 0.16 * Math.min(2.5, Math.max(0, 2 - mag))], i * 8);        // een felle ster straalt in je oog wat uit, maar ook Venus blijft een punt
  }
  /** tijd: Date. hoogte: van de zon, in graden. weer: zie weer.js. nacht: straling van de nachtlucht. tel: seconden voor het fonkelen, of null als er niets mag bewegen. */
  zet(tijd, hoogte, weer, nacht, tel) {
    this.sterk = weer.dek > 0.985 || weer.mist > 4 ? 0 : 1 - glad(hoogte, STER.zon[1], STER.zon[0]);
    if (!this.sterk) return;
    const { A, device, gegevens: g } = this, t = +tijd;
    if (!(Math.abs(t - this.planeetOp) < 36e5)) { this.planeetOp = t; planeten(A, tijd).forEach(([plek, mag, bv], i) => this.zetSter(i, plek, mag, bv, 0)); device.queue.writeBuffer(this.sterBuf, 0, this.rij, 0, PLANETEN.length * 8); }
    if (!(Math.abs(t - this.draaiOp) < 1000)) { this.draaiOp = t; draaiing(A, tijd).forEach((k, i) => g.set(k, i * 4)); }
    const wit = nacht[0] * 0.2126 + nacht[1] * 0.7152 + nacht[2] * 0.0722;
    g.set([STER.kracht * this.sterkte * this.sterk, tel ?? 0, STER.breed, tel === null ? 0 : STER.wissel, ...[0.8, 0.99, 1.65].map((k) => k * wit * STER.melkweg * this.sterk), 0], 12);
    device.queue.writeBuffer(this.buf, 0, g);
  }
  /** Na de lucht, in dezelfde stap: alleen waar niets voor de lucht staat. k: zie schermGroep in lucht.js. Geeft het aantal opdrachten. */
  teken(p, k) {
    if (!this.sterk) return 0;
    for (const [pijp, g, hoeken, aantal] of [[this.melkP, this.melkG, 3, 1], [this.sterP, this.sterG, 4, this.aantal]]) { p.setPipeline(pijp); p.setBindGroup(0, g.beeld); p.setBindGroup(1, g.lucht[k]); p.setBindGroup(2, g.eigen); p.draw(hoeken, aantal); }
    return 2;
  }
  get bytes() { return this.rij.byteLength + 80 + MELKWEG.breed * MELKWEG.hoog; }
  weg() { this.buf.destroy(); this.sterBuf.destroy(); this.melk.destroy(); }
}
