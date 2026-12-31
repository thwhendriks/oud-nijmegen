import { KUBUS_DRIE, VLAK } from './shaders.js?v=mybj6n21';

// De verdeling van de GGX-monsters hangt alleen van de maat en de ruwheid
// af. Bewaar de richting in het lokale assenstelsel en de bijbehorende
// filterbreedte. De kleur komt bij elke opname uit de actuele kubus.
export function glansKern(breed, ruw, n) {
  const a2 = ruw ** 4, punten = [];
  let gewicht = 0;
  for (let i = 0; i < n; i++) {
    const x = (i + 0.5) / n, ct2 = (1 - x) / (1 + (a2 - 1) * x), z = 2 * ct2 - 1;
    if (z <= 0) break;
    let y = 0;
    for (let b = i, f = 0.5; b; b >>>= 1, f *= 0.5) if (b & 1) y += f;
    const phi = 2 * Math.PI * y, r = Math.sqrt(1 - z * z);
    const d = ct2 * (a2 - 1) + 1, pdf = a2 / (4 * Math.PI * d * d);
    const lod = 0.5 * Math.log2(6 * breed * breed / (4 * Math.PI * n * pdf)) + 0.5;
    punten.push(r * Math.cos(phi), r * Math.sin(phi), z, Math.max(lod, 0));
    gewicht += z;
  }
  return { punten: Float32Array.from(punten), gewicht };
}
export const MONSTERS = [0, 128, 128, 192, 256, 384];
export const KUBUS_MAAT = 256;
const CAPACITEIT = 256;
export function filterTabel(mip) {
  const { punten, gewicht } = glansKern(KUBUS_MAAT, 1 - Math.sqrt(1 - mip / (MONSTERS.length - 1)), MONSTERS[mip]);
  if (!gewicht || punten.length > CAPACITEIT * 4) throw Error('Onjuiste lengte van het kubusfilter');
  const data = new Float32Array(4 + 4 * CAPACITEIT);
  data.set([punten.length / 4, gewicht]); data.set(punten, 4);
  return data;
}

export const RUW = /* wgsl */`
struct Kern { maat: vec4f, punten: array<vec4f, ${CAPACITEIT}> };
@group(0) @binding(4) var<uniform> kern: Kern;
struct VlakAs { t: vec3f, b: vec3f, n: vec3f };
fn basis(p: vec4f, kant: u32) -> VlakAs {
  let N = normalize(richtingVan(p.xy / u.maat, kant));
  let op = select(vec3f(0.0, 0.0, 1.0), vec3f(1.0, 0.0, 0.0), abs(N.z) > 0.9);
  let T = normalize(cross(op, N));
  return VlakAs(T, cross(N, T), N);
}
fn monster(assen: VlakAs, v: vec4f) -> vec3f {
  let L = assen.t * v.x + assen.b * v.y + assen.n * v.z;
  return textureSampleLevel(grof, lin, L, v.w).rgb * v.z;
}
@fragment fn kernDrie(@builtin(position) p: vec4f) -> Drie {
  let x = basis(p, u.kant); let y = basis(p, u.kant + 1u); let z = basis(p, u.kant + 2u);
  var a = vec3f(0.0); var b = vec3f(0.0); var c = vec3f(0.0);
  for(var i = 0u; i < u32(kern.maat.x); i++) {
    let v = kern.punten[i];
    a += monster(x, v); b += monster(y, v); c += monster(z, v);
  }
  return Drie(vec4f(a / kern.maat.y, 1.0), vec4f(b / kern.maat.y, 1.0), vec4f(c / kern.maat.y, 1.0));
}
`;

// Eén stel programma’s en richtingen per weerlaag. De twee bronkubussen
// (lucht en ruimten) hebben hun eigen bindgroepen en tussenbeelden.
export class KubusFilter {
  static async maak({ device, formaat, luchtKlem }) {
    const module = device.createShaderModule({ code: KUBUS_DRIE + RUW });
    const bouw = (entryPoint) => device.createRenderPipelineAsync({
      layout: 'auto', vertex: { module, entryPoint: 'vs' },
      fragment: { module, entryPoint, targets: Array.from({ length: 3 }, () => ({ format: formaat })) },
    });
    const [klein, ruw] = await Promise.all([bouw('kleinDrie'), bouw('kernDrie')]);
    const los = [];
    const gegevens = (data) => {
      const buffer = device.createBuffer({ size: data.byteLength, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
      device.queue.writeBuffer(buffer, 0, data);
      los.push(buffer);
      return { buffer };
    };
    const niveaus = Math.log2(KUBUS_MAAT);
    const stand = Array.from({ length: niveaus }, (_, i) => [0, 3].map((k) => {
      const d = Float32Array.of(0, 0, KUBUS_MAAT >> (i + 1), 0);
      new Uint32Array(d.buffer)[0] = k;
      return gegevens(d);
    }));
    const tabel = MONSTERS.map((_, i) => i ? gegevens(filterTabel(i)) : null);
    return Object.assign(new KubusFilter(), { device, luchtKlem, klein, ruw, stand, tabel, los, bytes: los.reduce((s, b) => s + b.size, 0) });
  }

  voor(bron) {
    const { device, klein, ruw, stand, tabel, luchtKlem } = this;
    const groep = (p, mip, resource, kern) => stand[mip - 1].map((u) => device.createBindGroup({
      layout: p.getBindGroupLayout(0), entries: [
        { binding: 0, resource: u }, { binding: 2, resource: luchtKlem }, { binding: 3, resource },
        ...(kern ? [{ binding: 4, resource: kern }] : []),
      ],
    }));
    // De drie doelen delen nooit een zijde met elkaar of een mip met de bron.
    const taken = (p, groepen, t, laag, mip) => groepen.map((g, i) => ({
      p, g, doelen: [0, 1, 2].map((j) => t.createView({ dimension: '2d', baseArrayLayer: laag * 6 + 3 * i + j, arrayLayerCount: 1, baseMipLevel: mip, mipLevelCount: 1 })),
    }));
    const glad = bron.createView({ dimension: 'cube' });
    const perMaat = tabel.map((kern, mip) => kern && groep(ruw, mip, glad, kern));
    return {
      halveer: stand.map((_, i) => taken(klein, groep(klein, i + 1, bron.createView({ dimension: 'cube', baseMipLevel: i, mipLevelCount: 1 })), bron, 0, i + 1)),
      ruwer: (t, laag, mip) => taken(ruw, perMaat[mip], t, laag, mip),
    };
  }
  weg() { for (const b of this.los) b.destroy(); }
}

// Bij de overgang naar een andere hemel krijgt elk vlak van de hal hetzelfde
// menggewicht. De oude kleuren blijven in de doelen tot het laatste beeld.
const INVLOEI = VLAK + /* wgsl */`
@group(0) @binding(0) var nieuw: texture_2d_array<f32>;
struct Drie { @location(0) a: vec4f, @location(1) b: vec4f, @location(2) c: vec4f };
@fragment fn fs(@builtin(position) p: vec4f) -> Drie {
  let xy = vec2i(p.xy);
  return Drie(textureLoad(nieuw, xy, 0, 0), textureLoad(nieuw, xy, 1, 0), textureLoad(nieuw, xy, 2, 0));
}
`;
export async function halOvergang({ device, formaat }) {
  const module = device.createShaderModule({ code: INVLOEI });
  const meng = { srcFactor: 'constant', dstFactor: 'one-minus-constant' };
  const targets = Array.from({ length: 3 }, () => ({ format: formaat, blend: { color: meng, alpha: meng } }));
  const p = await device.createRenderPipelineAsync({
    layout: 'auto', vertex: { module, entryPoint: 'vs' }, fragment: { module, entryPoint: 'fs', targets },
  });
  return (zaal, rondom, laag) => {
    const taken = MONSTERS.flatMap((_, mip) => [0, 3].map((k) => {
      const maat = { baseMipLevel: mip, mipLevelCount: 1 };
      const resource = zaal.createView({ ...maat, dimension: '2d-array', baseArrayLayer: k, arrayLayerCount: 3 });
      const g = device.createBindGroup({ layout: p.getBindGroupLayout(0), entries: [{ binding: 0, resource }] });
      const colorAttachments = [0, 1, 2].map((i) => ({
        view: rondom.createView({ ...maat, dimension: '2d', baseArrayLayer: laag * 6 + k + i, arrayLayerCount: 1 }),
        loadOp: 'load', storeOp: 'store',
      }));
      return { g, colorAttachments };
    }));
    return (enc, deel) => {
      const kleur = [deel, deel, deel, deel];
      for (const { g, colorAttachments } of taken) {
        const r = enc.beginRenderPass({ colorAttachments });
        r.setPipeline(p); r.setBlendConstant(kleur); r.setBindGroup(0, g); r.draw(3); r.end();
      }
    };
  };
}
