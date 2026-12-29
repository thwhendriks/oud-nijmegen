// Bomen, struiken en gras, met dezelfde modellen, standen en belichting als in de gewone kijker (../planten.js).
//
// Er zijn geen hoekpunten: een blad is een pakketje van 16 bytes, een spriet ook. Per beeld kiest de browser per blok hoeveel
// bladeren nodig zijn; de videokaart schrijft daaruit een lijst en tekent die in een paar opdrachten. Van ver is een blad een
// vlieger van twee driehoeken (vier punten), van dichtbij krijgt het de omtrek en de textuur van de soort.
//
// Modellen: vinish.dev, CC BY 4.0.
import { zichtbaar } from './model.js?v=my99tw9q';
import { BEELD, KLASSEKLEUR, MIST, SCHADUW, halMaten, zonSchaduw } from './shaders.js?v=my99tw9q';
import { glad, vlakkenVan, bedekt, NIETS } from './wiskunde.js?v=my99tw9q';

const VER = 24, RIJ = VER + 5, STUK = 256, VIER = 16384;
const HEEL = 16, RB = 12;            // van ver is een plant één stuk met een zestiende van zijn bladeren; getallen per stuk in I
const SOORT = { Uint8Array, Int8Array, Uint16Array, Int16Array, Uint32Array, Float32Array };

export function leesPlanten(buf) {
  const n = new DataView(buf).getUint32(0, true), basis = 4 + n;
  const lees = (o) => {
    if (Array.isArray(o)) return o.map(lees);
    if (o && typeof o === 'object') return 'plaats' in o && SOORT[o.soort] ? new SOORT[o.soort](buf, basis + o.plaats, o.aantal) : Object.fromEntries(Object.entries(o).map(([k, v]) => [k, lees(v)]));
    return o;
  };
  return lees(JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))));
}

// ---------------------------------------------------------------- programma's
const LIJST = /* wgsl */`
@group(0) @binding(0) var<storage, read> stukken: array<vec4u>;
@group(0) @binding(1) var<storage, read_write> lijst: array<u32>;
@group(0) @binding(2) var<uniform> deel: vec4u;
@compute @workgroup_size(64) fn cs(@builtin(workgroup_id) w: vec3u, @builtin(local_invocation_index) i: u32) {
  let s = stukken[deel.x + w.x];
  for (var k = i; k < s.z; k += 64u) { lijst[s.y + k] = s.x + k; }
}
`;
const NAAR = (gras) => /* wgsl */`
struct Naar {
  @builtin(position) pos: vec4f,
  @location(0) plek: vec3f, @location(1) n: vec3f, @location(2) kleur: vec3f,
  @location(3) hemel: vec3f,            // deel van de hemel, deel van de grond
  @location(4) uv: vec2f,
  ${gras ? '@location(5) licht: vec3f, @location(6) zon: vec3f,' : ''}
};
fn uitOct(e: vec2f) -> vec3f {
  var v = vec3f(e, 1.0 - abs(e.x) - abs(e.y));
  if (v.z < 0.0) { v = vec3f((1.0 - abs(v.yx)) * select(vec2f(-1.0), vec2f(1.0), v.xy >= vec2f(0.0)), v.z); }
  return normalize(v);
}
fn omhoog(v: vec3f) -> vec3f { return vec3f(v.x, v.z, -v.y); }       // Blender (z omhoog) naar de browser
`;
const STAND = /* wgsl */`
struct Stand { a: vec4f, b: vec4f, c: vec4f, eigen: vec4f };
fn standVan(i: u32) -> Stand { return Stand(planten[i * 4u], planten[i * 4u + 1u], planten[i * 4u + 2u], planten[i * 4u + 3u]); }
fn zetNeer(s: Stand, p: vec3f) -> vec3f { let q = vec4f(omhoog(p), 1.0); return vec3f(dot(s.a, q), dot(s.b, q), dot(s.c, q)); }
fn draaiMee(s: Stand, n: vec3f) -> vec3f { let q = omhoog(n); return normalize(vec3f(dot(s.a.xyz, q), dot(s.b.xyz, q), dot(s.c.xyz, q))); }
`;
const WAAI = /* wgsl */`
// De wind buigt een plant: de voet staat stil, en hoe hoger, hoe verder hij meegaat. Een vlaag trekt met de wind over het plein, van boom naar boom.
// Het geluid liet de bladeren tot 27 december 2026 met dezelfde som en klok ruisen (#266); komt dat terug, neem dan deze som weer over. Bladeren en takken buigen met dezelfde som, dus een blad blijft aan zijn tak.
fn vlaag(plek: vec2f) -> vec3f {        // richting, en hoe hard het hier nu waait (m/s)
  let v = length(b.wind.xy); if (v < 0.01) { return vec3f(0.0); }
  let n = b.wind.xy / v; let s0 = b.wind.z - dot(plek, n) / 4.5; let s = s0 + 1.6 * sin(s0 * 0.13);        // de verschuiving maakt de vlagen grillig: anders komt er elke 9 s een gelijke
  return vec3f(n, v * clamp(1.0 + 0.4 * sin(s * 0.7) + 0.3 * sin(s * 1.7 + 2.0) + 0.15 * sin(s * 4.1 + 5.0), 0.35, 1.6));
}
fn waai(plek: vec3f, voet: vec3f) -> vec3f {
  let w = vlaag(voet.xz); if (w.z <= 0.0) { return plek; }
  let h = max(plek.y - voet.y, 0.0); let fase = dot(voet.xz, vec2f(1.7, 2.3));
  let mee = min(2.2e-5 * w.z * w.z * h * h, 0.06 * h) * (1.0 + 0.5 * sin(b.wind.z * 2.2 + fase)); let zij = mee * 0.35 * sin(b.wind.z * 1.6 + fase * 1.3);
  return plek + vec3f(w.x * mee - w.y * zij, 0.0, w.y * mee + w.x * zij);
}
`;
const EIND = (diep) => (diep ? /* wgsl */`
@group(0) @binding(5) var<uniform> kaskade: vec4u;
fn opKaart(p: vec3f) -> vec4f { let q = (b.schaduw[kaskade.x] * vec4f(p, 1.0)).xyz; return vec4f(q.x * 2.0 - 1.0, 1.0 - q.y * 2.0, max(q.z, 0.0), 1.0); }
` : '');
const BLAD = ({ hoeken, begin, soort0, omtrek0, diep }) => BEELD + NAAR(false) + WAAI + EIND(diep) + /* wgsl */`
@group(1) @binding(0) var<storage, read> lijst: array<u32>;
@group(1) @binding(1) var<storage, read> opdracht: array<vec4f>;
@group(1) @binding(2) var<storage, read> blad: array<vec4u>;
@group(1) @binding(3) var<storage, read> planten: array<vec4f>;
@group(1) @binding(4) var<storage, read> tabel: array<vec4f>;
${STAND}
// zoals de knoop Hue/Saturation/Value van Blender: tint 0,5 is ongewijzigd
fn verschuif(c: vec3f, tint: f32, vol: f32, helder: f32) -> vec3f {
  let v = max(c.r, max(c.g, c.b)); let d = v - min(c.r, min(c.g, c.b));
  var h = 0.0;
  if (d > 0.0) { if (v == c.r) { h = (c.g - c.b) / d; } else if (v == c.g) { h = 2.0 + (c.b - c.r) / d; } else { h = 4.0 + (c.r - c.g) / d; } }
  h = fract(h / 6.0 + tint - 0.5) * 6.0;
  let s = clamp(select(0.0, d / max(v, 1e-6) * vol, v > 0.0), 0.0, 1.0);
  return v * helder * mix(vec3f(1.0), clamp(vec3f(abs(h - 3.0) - 1.0, 2.0 - abs(h - 2.0), 2.0 - abs(h - 4.0)), vec3f(0.0), vec3f(1.0)), s);
}
@vertex fn vs(@builtin(vertex_index) vi: u32, @builtin(instance_index) ii: u32) -> ${diep ? '@builtin(position) vec4f' : 'Naar'} {
  let e = lijst[ii + vi / ${hoeken}u]; let hoek = vi % ${hoeken}u; let k = e & 0x3fffu;
  let l0 = opdracht[(e >> 14u) * 2u]; let l1 = opdracht[(e >> 14u) * 2u + 1u];
  let S = standVan(u32(l0.x)); let v0 = tabel[u32(l0.y) * 2u]; let v1 = tabel[u32(l0.y) * 2u + 1u];
  let s0 = tabel[${soort0}u + u32(v1.y) * 2u]; let s1 = tabel[${soort0}u + u32(v1.y) * 2u + 1u];
  let w = blad[u32(l0.z) + k]; let rij = ${omtrek0}u + u32(s1.w) * ${RIJ}u; let o = tabel[rij + ${begin}u + hoek];
  // het eind van de rij groeit aan: zo verloopt het aantal bladeren zonder sprong
  let maat = f32((w.y >> 16u) & 255u) / 255.0 * v1.x * l1.x * (1.0 - smoothstep(0.8, 1.0, (f32(k) + 0.5) / l0.w) * l1.y);
  let langs = uitOct(vec2f(f32(w.z & 4095u), f32((w.z >> 12u) & 4095u)) / 2047.5 - 1.0);
  let t = normalize(cross(langs, select(vec3f(1.0, 0.0, 0.0), vec3f(0.0, 0.0, 1.0), abs(langs.z) < 0.9)));
  let rol = f32(w.z >> 24u) * 0.02454369;
  let dwars = cos(rol) * t + sin(rol) * cross(langs, t); var n = cross(langs, dwars);
  let p = vec3f(f32(w.x & 65535u), f32(w.x >> 16u), f32(w.y & 65535u)) / 65535.0 * v0.w + v0.xyz + maat * (langs * o.x + dwars * o.y + n * (0.22 * abs(o.y) - 0.10 * o.x * o.x));
  var plek = zetNeer(S, p);
  ${diep ? 'return opKaart(plek);' : /* wgsl */`
  var uit: Naar;
  // elk blad trilt ook zelf een beetje, het ene sneller dan het andere
  let voet = vec3f(S.a.w, S.b.w, S.c.w); let eigen = f32(w.y >> 24u) * 0.37; let tril = 0.0012 * length(b.wind.xy) * maat / max(v1.x, 1e-3) * sin(b.wind.z * (5.0 + eigen * 0.04) + eigen);
  plek = waai(plek, voet) + draaiMee(S, n) * tril;
  uit.plek = plek; uit.pos = b.vp * vec4f(plek, 1.0); uit.uv = vec2f(o.z, 1.0 - o.w);
  ${begin === VER ? 'let kant = select(select(0.0, 1.0, hoek == 3u), -1.0, hoek == 1u);' : `let oo = tabel[rij + ${RIJ - 1}u].x; let kant = select(-oo, oo, hoek * 2u < ${hoeken}u);`}
  n = normalize(cross(langs - 0.10 * n, dwars + 0.22 * kant * n));
  // grotere bladeren staan voor een groepje: hun stand gaat naar die van de kroon, anders flikkert het van ver
  let bol = uitOct(vec2f(f32(w.w & 255u), f32((w.w >> 8u) & 255u)) / 127.5 - 1.0);
  if (dot(n, bol) < 0.0) { n = -n; }
  uit.n = draaiMee(S, mix(n, bol, 0.6 * clamp((l1.x - 1.0) / 3.0, 0.0, 1.0)));
  let tw = f32(w.y >> 24u) / 255.0 - 0.5; let bo = S.eigen.y - 0.5;
  uit.kleur = verschuif(s0.rgb, s1.x + 0.022 * bo - 0.030 * tw, s1.y - 0.16 * bo, s1.z * (1.0 + 0.20 * bo + 0.55 * tw))${begin === VER ? '' : ' / s0.rgb'};
  uit.hemel = vec3f(f32((w.w >> 16u) & 255u) / 255.0 * S.eigen.z, f32(w.w >> 24u) / 255.0, 1.0);
  return uit;`}
}
`;
const HOUT = ({ diep }) => BEELD + NAAR(false) + WAAI + EIND(diep) + /* wgsl */`
@group(1) @binding(0) var<storage, read> wie: array<u32>;
@group(1) @binding(1) var<uniform> maatUv: vec4f;
@group(1) @binding(3) var<storage, read> planten: array<vec4f>;
@group(1) @binding(4) var<storage, read> tabel: array<vec4f>;
${STAND}
@vertex fn vs(@builtin(instance_index) ii: u32, @location(0) plaats: vec4f, @location(1) richting: vec4f, @location(2) uv: vec2f, @location(3) kleur: vec4f) -> ${diep ? '@builtin(position) vec4f' : 'Naar'} {
  let S = standVan(wie[ii]); let v0 = tabel[u32(S.eigen.x) * 2u];
  var plek = zetNeer(S, plaats.xyz * v0.w + v0.xyz);
  ${diep ? 'return opKaart(plek);' : /* wgsl */`
  var uit: Naar;
  plek = waai(plek, vec3f(S.a.w, S.b.w, S.c.w));
  uit.plek = plek; uit.pos = b.vp * vec4f(plek, 1.0); uit.uv = vec2f(uv.x, -uv.y) * maatUv.x; uit.n = draaiMee(S, richting.xyz);
  uit.kleur = kleur.rgb * kleur.rgb * (1.0 + 0.14 * (S.eigen.y - 0.5)); uit.hemel = vec3f(plaats.w * S.eigen.z, richting.w, 1.0);
  return uit;`}
}
`;
const GRAS = ({ hoeken, cel, kleur }) => BEELD + NAAR(true) + WAAI + /* wgsl */`
@group(1) @binding(0) var<storage, read> lijst: array<u32>;
@group(1) @binding(1) var<storage, read> opdracht: array<vec4f>;
@group(1) @binding(2) var<storage, read> spriet: array<vec4u>;
@group(1) @binding(3) var<storage, read> tegel: array<vec4f>;
@group(1) @binding(4) var<storage, read> masker: array<vec4u>;
@group(1) @binding(5) var tLm: texture_2d<f32>;
@group(1) @binding(6) var tLmZon: texture_2d<f32>;
@group(1) @binding(7) var lin: sampler;
@group(1) @binding(8) var<uniform> lmSchaal: array<vec4f, 2>;      // donkerste waarde en bereik (stops); kleur van het weerkaatste zonlicht
@vertex fn vs(@builtin(vertex_index) vi: u32, @builtin(instance_index) ii: u32) -> Naar {
  let e = lijst[ii + vi / ${hoeken}u]; let hoek = vi % ${hoeken}u; let k = e & 0x3fffu;
  let l0 = opdracht[(e >> 14u) * 2u]; let l1 = opdracht[(e >> 14u) * 2u + 1u]; let i = u32(l0.x);
  let t0 = tegel[i * 3u]; let t1 = tegel[i * 3u + 1u]; let t2 = tegel[i * 3u + 2u]; let w = spriet[u32(l0.z) + k];
  let maat = t1.z; let kwart = t1.w;
  let p = (vec2f(f32(w.x & 65535u), f32(w.x >> 16u)) / 65535.0 - 0.5) * maat; var q = p;
  if (kwart == 1.0) { q = vec2f(-p.y, p.x); } else if (kwart == 2.0) { q = -p; } else if (kwart == 3.0) { q = vec2f(p.y, -p.x); }
  var lengte = f32(w.y >> 24u) / 255.0 * 0.1;
  if (kwart >= 0.0) {                                       // staat hier gras? (een perk, pad of paal niet)
    let c = clamp(vec2i(floor((q + maat * 0.5) / ${cel.toFixed(5)})), vec2i(0), vec2i(15)); let bit = u32(c.y * 16 + c.x);
    if (((masker[i * 2u + (bit >> 7u)][(bit >> 5u) & 3u] >> (bit & 31u)) & 1u) == 0u) { lengte = 0.0; }
  }
  lengte *= l1.y * (1.0 - smoothstep(0.8, 1.0, (f32(k) + 0.5) / l0.w) * l1.z);
  var rond = array<vec2i, ${hoeken}>(${hoeken === 12 ? 'vec2i(0,-1), vec2i(0,1), vec2i(1,1), vec2i(0,-1), vec2i(1,1), vec2i(1,-1), vec2i(1,-1), vec2i(1,1), vec2i(2,1), vec2i(1,-1), vec2i(2,1), vec2i(2,-1)' : 'vec2i(0,-1), vec2i(0,1), vec2i(2,0)'});
  let h = rond[hoek]; let t = select(select(1.0, 0.55, h.x == 1), 0.0, h.x == 0); let br = select(select(0.35, 1.0, h.x == 1), 0.9, h.x == 0);
  let ver = f32((w.y >> 8u) & 255u) / 255.0; let ri = f32(w.y & 255u) * 0.02454369; let dr = f32((w.y >> 16u) & 255u) * 0.02454369; let op = sqrt(1.0 - ver * ver);
  let opzij = vec2f(cos(ri), sin(ri)) * ver;
  let hart = vec3f(opzij * lengte * pow(t, 1.7), lengte * (t - (1.0 - op) * t * t) - 0.05 * f32((w.z >> 16u) & 255u) / 255.0);
  let dwars = vec3f(cos(dr), sin(dr), 0.0); let langs = normalize(vec3f(opzij * 1.7 * pow(max(t, 0.1), 0.7), 1.0 - 2.0 * (1.0 - op) * t));
  let breed = f32(w.z & 255u) / 255.0 * 0.008 * l1.x * select(0.0, 1.0, lengte > 0.0);
  var v = vec3f(p, 0.0) + hart + dwars * (f32(h.y) * 0.5 * breed * br);
  let a = t0.w + max(kwart, 0.0) * 1.57079633; let ca = cos(a); let sa = sin(a);
  v = vec3f(ca * v.x - sa * v.y, sa * v.x + ca * v.y, v.z);
  var n = cross(dwars, langs);
  if (n.z < 0.0) { n = -n; }
  n = vec3f(ca * n.x - sa * n.y, sa * n.x + ca * n.y, n.z);
  var uit: Naar;
  uit.plek = t0.xyz + omhoog(v);
  let wv = vlaag(uit.plek.xz); if (wv.z > 0.0) { let mee = max(v.z, 0.0) * min(0.05 * wv.z, 0.6) * (1.0 + 0.5 * sin(b.wind.z * 5.0 + dot(uit.plek.xz, vec2f(9.0, 7.0)))); uit.plek += vec3f(wv.x * mee, 0.0, wv.y * mee); }
  uit.pos = b.vp * vec4f(uit.plek, 1.0); uit.uv = vec2f(0.0);
  uit.n = normalize(mix(normalize(omhoog(n)), vec3f(0.0, 1.0, 0.0), 0.35 + 0.35 * l1.w));
  let tint = f32((w.z >> 8u) & 255u) / 255.0; const K = array<vec3f, 3>(${kleur.map((c) => `vec3f(${c.join(', ')})`).join(', ')});
  // tussen de sprieten schemert het; van ver telt het gemiddelde
  let schemer = mix(mix(0.15, 0.75, sqrt(t)), 0.95, l1.w);
  uit.kleur = select(mix(K[1], K[2], min(1.0, (tint - 0.86) / 0.11)), mix(K[0], K[1], tint / 0.86), tint < 0.86) * schemer;
  let uvl = t1.xy + v.x * t2.xy - v.y * t2.zw;
  let bak = exp2(lmSchaal[0].x + textureSampleLevel(tLm, lin, uvl, 0.0).rgb * lmSchaal[0].y);
  uit.zon = lmSchaal[1].rgb * (dot(bak, vec3f(0.2126, 0.7152, 0.0722)) * textureSampleLevel(tLmZon, lin, uvl, 0.0).r); uit.licht = max(bak - uit.zon, vec3f(0.0));
  uit.hemel = vec3f(0.7 * schemer, 0.0, 1.0);
  return uit;
}
`;
// Een blad kaatst twee derde van het licht terug en laat een derde door, iets geler. De glans is die van een ruw oppervlak: weinig, en
// meer waar je er langs kijkt.
const LICHT = ({ gras, textuur, gat, vlies, glans }, kwaliteit) => /* wgsl */`
${zonSchaduw(kwaliteit)}
${KLASSEKLEUR}
${textuur ? '@group(1) @binding(5) var tBlad: texture_2d<f32>;\n@group(0) @binding(8) var herhaal: sampler;' : ''}
const VLIES = ${vlies.toFixed(3)}; const KAATST = ${(1 - vlies).toFixed(3)}; const GEEL = ${gras ? 'vec3f(1.0)' : 'vec3f(1.32, 1.25, 0.95)'};
fn glansDeel(nk: f32) -> f32 { let l = 1.0 - nk; let l2 = l * l; return ${glans} * KAATST * (1.0 + 4.0 * l2 * l2 * l); }
@fragment fn fs(v: Naar) -> @location(0) vec4f {
  ${textuur ? `let t = textureSampleBias(tBlad, herhaal, v.uv, log2(b.scherm.z)${gat ? ' - 1.5' : ''});${gat ? ' if (t.a < 0.5) { discard; }' : ''}\n  let kleur = min(t.rgb * v.kleur, vec3f(0.9));` : 'let kleur = min(v.kleur, vec3f(0.9));'}
  let V = normalize(b.oog.xyz - v.plek); var n = normalize(v.n);
  if (dot(n, V) < 0.0) { n = -n; }
  let L = b.zon.xyz; let nl = dot(n, L); let nk = clamp(dot(n, V), 0.0, 1.0);
  var uit = vec3f(0.0);
  if (b.zon.w > 0.0) {
    let E = b.zonKleur.rgb * (zonZicht(v.plek, n, v.pos.xy, ${vlies > 0 ? '0.0' : '1.0'}) * 0.31830989);
    uit += E * kleur * (clamp(nl, 0.0, 1.0) * KAATST + clamp(-nl, 0.0, 1.0) * VLIES * GEEL);
    uit += E * (clamp(nl, 0.0, 1.0) * pow(clamp(dot(n, normalize(L + V)), 0.0, 1.0), 10.0) * 2.25 * glansDeel(nk));
  }
  ${gras ? 'let hemel = wen(v.licht * b.hemelDeel.rgb + v.zon * select(vec3f(b.zon.w), b.weerZon.rgb * b.weerSpiegel.w, b.weerZon.w > 0.5)); let grond = 0.08 * (hemel + b.zonVlak.rgb * b.zon.w);' : 'let vlak = wen(b.hemelVlak.rgb * b.hemelDeel.rgb); let hemel = vlak * v.hemel.x; let grond = 0.10 * v.hemel.y * (vlak + b.zonVlak.rgb * b.zon.w);'}
  let boven = mix(grond, hemel, 0.5 + 0.5 * n.y); let onder = mix(grond, hemel, 0.5 - 0.5 * n.y);
  uit += (boven * KAATST + onder * VLIES * GEEL) * kleur * 0.31830989;
  uit += mix(grond, hemel, 0.5 + 0.5 * reflect(-V, n).y) * (0.31830989 * glansDeel(nk)${gras ? ' * v.hemel.x' : ''});
  return vec4f(mix(inMist(uit, v.plek, 1.0) * b.oog.w, klasseKleur(KLASSE, n, V), b.hemelVlak.w), 1.0);
}
`;

// ---------------------------------------------------------------- kiezen en tekenen
class Opdrachten {
  // de lijst voor een beeld of een schaduwkaart: opdrachten (8 getallen) en de stukken van hoogstens 256 die de videokaart uitschrijft
  constructor(motor, maxOpdracht, maxLijst) {
    const G = GPUBufferUsage;
    Object.assign(this, { q: motor.device.queue, maxOpdracht, maxLijst, D: new Float32Array(maxOpdracht * 8), S: new Uint32Array((Math.ceil(maxLijst / STUK) + maxOpdracht) * 4) });
    this.opdracht = motor.buffer(this.D.byteLength, G.STORAGE | G.COPY_DST); this.stukken = motor.buffer(this.S.byteLength, G.STORAGE | G.COPY_DST);
    this.lijst = motor.buffer(maxLijst * 4, G.STORAGE); this.deel = motor.buffer(16, G.UNIFORM | G.COPY_DST);
    this.bytes = this.D.byteLength + this.S.byteLength + maxLijst * 4;
  }
  begin() { this.n = 0; this.s = 0; this.plek = 0; this.weg = 0; this.delen = {}; }
  deelBegin(naam) { this.nu = this.delen[naam] = [this.plek, 0]; }
  voeg(a, b, eerste, tel, e, f, g, h) {
    if (this.n >= this.maxOpdracht || this.plek + tel > this.maxLijst) { this.weg += tel; return; }      // hoort nooit voor te komen; stand() telt het
    const { D, S } = this, o = this.n * 8;
    D[o] = a; D[o + 1] = b; D[o + 2] = eerste; D[o + 3] = tel; D[o + 4] = e; D[o + 5] = f; D[o + 6] = g; D[o + 7] = h;
    for (let k = 0; k < tel; k += STUK) { const p = this.s++ * 4, n = Math.min(STUK, tel - k); S[p] = (this.n << 14) | k; S[p + 1] = this.plek; S[p + 2] = n; this.plek += n; }
    this.n++; this.nu[1] += tel;
  }
  klaar() { if (this.n) { this.q.writeBuffer(this.opdracht, 0, this.D, 0, this.n * 8); this.q.writeBuffer(this.stukken, 0, this.S, 0, this.s * 4); } }
}

export class Planten {
  /** d: leesPlanten(); gras: gras.bin uitgepakt; st: de stand (hoeveel er in beeld mag). */
  constructor(motor, inhoud, d, gras, st) {
    Object.assign(this, { motor, inhoud, st });
    const { device } = motor, G = GPUBufferUsage, zet = (a, extra = G.STORAGE, erbij = null) => {
      const b = motor.buffer(a.byteLength + (erbij?.byteLength || 0), extra | G.COPY_DST);
      device.queue.writeBuffer(b, 0, a.buffer, a.byteOffset, Math.ceil(a.byteLength / 4) * 4); if (erbij?.length) device.queue.writeBuffer(b, a.byteLength, erbij);
      this.bytes += b.size; return b;
    };
    this.bytes = 0; this.meting = { driehoeken: 0, blad: 0, hout: 0, gras: 0 };
    this.vier = zet(Uint16Array.from({ length: VIER * 6 }, (_, i) => Math.floor(i / 6) * 4 + [0, 1, 2, 0, 2, 3][i % 6]), G.INDEX);

    // tabel: vormen, soorten en omtrekken achter elkaar
    const namen = Object.keys(d.bladen).sort((a, b) => d.bladen[a].rij - d.bladen[b].rij), nV = d.vormen.length * 2, nS = d.soorten.length * 2, T = new Float32Array((nV + nS + namen.length * RIJ) * 4);
    d.vormen.forEach((v, i) => T.set([...v.oorsprong, v.maat, v.blad_m, v.soort, 0, 0], i * 8));
    d.soorten.forEach((s, i) => { const b = d.bladen[s.blad]; T.set([...b.gemiddeld, 0, s.tint, s.verzadiging, s.helderheid, b.rij], nV * 4 + i * 8); });
    namen.forEach((naam, r) => {
      const b = d.bladen[naam], o = (nV + nS + r * RIJ) * 4;
      b.nabij.forEach((p, i) => T.set(p, o + i * 4));
      [0, 1, 2, 5].forEach((k, i) => T.set(b.ver[k], o + (VER + i) * 4));
      T[o + (RIJ - 1) * 4] = Math.sign(b.nabij.slice(0, b.nabij.length / 2).reduce((s, p) => s + p[1], 0));
    });
    this.plek = { soort0: nV, omtrek0: nV + nS };
    const P = d.planten, nP = P.length / 16, plant = Float32Array.from(P);
    for (let i = 0; i < nP; i++) plant.set([P[i * 16 + 12], P[i * 16 + 13], P[i * 16 + 14], 0], i * 16 + 12);

    // de blokken bladeren per vorm. Heeft een vorm er meer, dan ook één grof stuk voor van ver: om de beurt een blad uit elk blok, zodat elk
    // begin van de rij gelijk over de kroon verdeeld is
    const BM = d.blokMaat, perVorm = d.vormen.map(() => []), items = [];
    for (let i = 0; i < d.blokken.length; i += BM) perVorm[d.blokken[i]].push(d.blokken.subarray(i, i + BM));
    const tel = (b) => Math.min(b[2], Math.ceil(b[3] / HEEL)), grof = new Uint32Array(perVorm.flat().reduce((n, b) => n + tel(b), 0) * 4);
    let nGrof = 0;
    const stukken = perVorm.map((rij, v) => {
      if (rij.length < 2) return rij;
      const begin = nGrof, volg = rij.map((b, i) => [(i * 0.618034) % 1, b]).sort((a, b) => a[0] - b[0]).map(([, b]) => b), som = (f) => rij.reduce((n, b) => n + f(b), 0);
      for (let i = 0, was = -1; was !== nGrof; i++) { was = nGrof; for (const b of volg) if (i < tel(b)) grof.set(d.blad.subarray((b[1] + i) * 4, (b[1] + i) * 4 + 4), nGrof++ * 4); }
      const midden = [4, 5, 6].map((k) => (Math.min(...rij.map((b) => b[k] - b[7])) + Math.max(...rij.map((b) => b[k] + b[7]))) / 2), straal = Math.max(...rij.map((b) => b[7] + Math.hypot(...midden.map((m, k) => b[4 + k] - m))));
      return [[v, d.blad.length / 4 + begin, nGrof - begin, som((b) => b[3]), ...midden, straal, som((b) => b[8]) / rij.length, Math.min(straal, (2 * som((b) => b[7])) / rij.length)], ...rij];
    });
    this.b = { tabel: zet(T), plant: zet(plant), blad: zet(d.blad, G.STORAGE, grof.subarray(0, nGrof * 4)), spriet: zet(d.gras.spriet), masker: zet(d.gras.maskers) };

    // de stukken van elke plant met hun plaats in de wereld: eerst het geheel, dan de blokken
    const naar = (m, x, y, z) => [0, 4, 8].map((r) => m[r] * x + m[r + 1] * y + m[r + 2] * z + m[r + 3]);
    this.wijzer = new Uint32Array(nP + 1);                 // plant i: stuk wijzer[i] tot wijzer[i + 1]
    for (let i = 0; i < nP; i++) {
      const m = P.subarray(i * 16, i * 16 + 12), v = P[i * 16 + 12], s = Math.max(...[0, 1, 2].map((k) => Math.hypot(m[k], m[4 + k], m[8 + k]))), b = d.bladen[d.soorten[d.vormen[v].soort].blad];
      for (const [, eerste, er, vol, x, y, z, r, maat, ruim = r] of stukken[v]) items.push([...naar(m, x, y, z), r * s, maat * s, eerste, er, vol, i, v, b.naald ? 2 : b.driehoeken === 8 ? 1 : 0, Math.max(1, (0.7 * ruim) / maat)]);
      this.wijzer[i + 1] = items.length;
    }
    this.I = Float32Array.from(items.flat()); this.nI = items.length;

    // hout: alle schorsen in dezelfde buffers
    const som = (f) => d.hout.reduce((s, h) => s + f(h), 0), nH = som((h) => h.plaats.length / 4), hoek = new Uint32Array(som((h) => h.hoek.length)), pl = new Uint16Array(nH * 4), no = new Int8Array(nH * 4), uv = new Int16Array(nH * 2), kl = new Uint8Array(nH * 4);
    let pb = 0, hb = 0;
    this.hout = d.hout.map((h) => {
      const r = { schors: h.schors, basis: pb, eerste: hb, uvMax: h.uvMax, stammen: [] }, per = new Map(h.vormen.map((v) => [v.vorm, v.niveaus]));
      pl.set(h.plaats, pb * 4); no.set(h.normaal, pb * 4); uv.set(h.uv, pb * 2); kl.set(h.kleur, pb * 4); hoek.set(h.hoek, hb);
      pb += h.plaats.length / 4; hb += h.hoek.length;
      for (let i = 0; i < nP; i++) {
        const n = per.get(P[i * 16 + 12]);
        if (!n) continue;
        const v = d.vormen[P[i * 16 + 12]], a = v.maat / 2, [x, y, z] = naar(P.subarray(i * 16, i * 16 + 12), v.oorsprong[0] + a, v.hoogte / 2, -(v.oorsprong[1] + a));
        r.stammen.push({ i, n, x, y, z, r: v.maat * 0.95 });
      }
      return r;
    });
    this.houtBuf = [pl, no, uv, kl].map((a) => zet(a, G.VERTEX)); this.houtHoek = zet(hoek, G.INDEX);
    const max = som((h) => h.vormen.length) * 6 + nP * 2;
    this.wie = [0, 1].map(() => motor.buffer(max * 4, G.STORAGE | G.COPY_DST)); this.wieData = new Uint32Array(max); this.houtTrek = [[], []];

    // gras: de tegels per grondgroep
    this.rij = new Float32Array(gras, 0, inhoud.gras.tegels * 12); this.b.tegel = zet(this.rij);
    this.grond = inhoud.gras.delen.map(([naam, plek, n]) => ({ naam, lijst: new Uint16Array(gras, plek, n * 2) }));

    // alles staat nu op de videokaart: het grote bestand niet vasthouden, alleen de paar tabellen die elk beeld nodig zijn
    this.d = { betrouwbaarheid: d.betrouwbaarheid, gras: { cel: d.gras.cel, kleur: d.gras.kleur, zoden: d.gras.zoden, breedte_m: d.gras.breedte_m } };

    const blad = Math.ceil(st.driehoeken * 0.56) + this.nI, tegels = this.grond.reduce((n, g) => n + g.lijst.length / 2, 0);
    this.L = [new Opdrachten(motor, this.nI + tegels, blad + Math.ceil(st.gras.driehoeken * 1.15)), new Opdrachten(motor, this.nI, blad)];
    this.bytes += this.L[0].bytes + this.L[1].bytes;
    this.texturen = ['planten_blad.png', ...this.hout.filter((h) => h.schors).map((h) => `planten_schors_${h.schors}.png`), ...this.grond.flatMap((g) => { const i = inhoud.groepen[g.naam].licht; return [i.kaart, i.zon]; })];
  }

  async maak() {
    const { motor, d, plek } = this, { device } = motor, L = GPUShaderStage, G = GPUBufferUsage, kw = motor.keuze.schaduw;
    const buf = (binding, type, visibility = L.VERTEX) => ({ binding, visibility, buffer: { type } }), lees = (...n) => n.map((b) => buf(b, 'read-only-storage')), beeldje = (binding, visibility = L.FRAGMENT) => ({ binding, visibility, texture: {} });
    const laag = (...entries) => device.createBindGroupLayout({ entries: entries.flat() }), groep = (layout, e) => device.createBindGroup({ layout, entries: Object.entries(e).map(([b, r]) => ({ binding: +b, resource: r instanceof GPUBuffer ? { buffer: r } : r })) });
    const l0 = laag(buf(0, 'uniform', L.VERTEX | L.FRAGMENT), { binding: 5, visibility: L.FRAGMENT, texture: { sampleType: 'depth', viewDimension: '2d-array' } }, { binding: 6, visibility: L.FRAGMENT, sampler: { type: 'comparison' } }, { binding: 8, visibility: L.FRAGMENT, sampler: {} }, beeldje(15), beeldje(16));
    const l0s = laag(buf(0, 'uniform'), buf(5, 'uniform')), l0c = laag(buf(0, 'read-only-storage', L.COMPUTE), buf(1, 'storage', L.COMPUTE), buf(2, 'uniform', L.COMPUTE));
    this.l = { blad: laag(lees(0, 1, 2, 3, 4)), bladT: laag(lees(0, 1, 2, 3, 4), beeldje(5)), hout: laag(lees(0, 3, 4), buf(1, 'uniform')), houtT: laag(lees(0, 3, 4), buf(1, 'uniform'), beeldje(5)), gras: laag(lees(0, 1, 2, 3, 4), beeldje(5, L.VERTEX), beeldje(6, L.VERTEX), { binding: 7, visibility: L.VERTEX, sampler: {} }, buf(8, 'uniform')) };
    this.groep = groep;
    // de koepels met wolken wisselen van plaats, zie motor.teken: dan een nieuwe groep
    this.maakG0 = (buf) => groep(l0, { 0: buf, 5: motor.schaduwTex.createView({ dimension: '2d-array' }), 6: motor.vergelijk, 8: motor.herhaal, 15: motor.wolk(0), 16: motor.wolk(1) });
    this.g0s = motor.kaskadeU.map((u) => groep(l0s, { 0: motor.beeldBuf, 5: u }));
    this.gc = this.L.map((o) => groep(l0c, { 0: o.stukken, 1: o.lijst, 2: o.deel }));
    const klasse = `const KLASSE = ${Math.max(0, ['A', 'B', 'C', 'omgeving'].indexOf(d.betrouwbaarheid)).toFixed(1)};\n`;
    const houtPunten = [['unorm16x4', 8], ['snorm8x4', 4], ['snorm16x2', 4], ['unorm8x4', 4]].map(([format, arrayStride], i) => ({ arrayStride, attributes: [{ shaderLocation: i, offset: 0, format }] }));
    const bouw = (laag1, code, licht, buffers) => {
      const module = device.createShaderModule({ code: licht ? klasse + halMaten(this.inhoud) + code + MIST + LICHT(licht, kw) : code });
      return device.createRenderPipelineAsync({
        layout: device.createPipelineLayout({ bindGroupLayouts: [licht ? l0 : l0s, laag1] }), vertex: { module, entryPoint: 'vs', buffers }, primitive: { topology: 'triangle-list' },
        ...(licht ? { fragment: { module, entryPoint: 'fs', targets: [{ format: motor.beeldFormaat }] }, depthStencil: { format: 'depth32float', depthWriteEnabled: true, depthCompare: 'greater-equal' } } : { depthStencil: { format: 'depth16unorm', depthWriteEnabled: true, depthCompare: 'less-equal' } }),
      });
    };
    const B = { vlies: 0.34, glans: 0.024 }, H = { vlies: 0, glans: 0.01 }, R = { gras: true, vlies: 0.35, glans: 0.016 }, l = this.l, cel = d.gras.cel, kleur = d.gras.kleur;
    const [ver, vier, acht, naald, hout, houtT, grasNabij, grasVer, verS, houtS, lijst] = await Promise.all([
      bouw(l.blad, BLAD({ hoeken: 4, begin: VER, ...plek }), B), bouw(l.bladT, BLAD({ hoeken: 12, begin: 0, ...plek }), { ...B, textuur: true }), bouw(l.bladT, BLAD({ hoeken: 24, begin: 0, ...plek }), { ...B, textuur: true }),
      bouw(l.bladT, BLAD({ hoeken: 12, begin: 0, ...plek }), { ...B, textuur: true, gat: true }), bouw(l.hout, HOUT({}), H, houtPunten), bouw(l.houtT, HOUT({}), { ...H, textuur: true }, houtPunten),
      bouw(l.gras, GRAS({ hoeken: 12, cel, kleur }), R), bouw(l.gras, GRAS({ hoeken: 3, cel, kleur }), R),
      bouw(l.blad, BLAD({ hoeken: 4, begin: VER, diep: true, ...plek })), bouw(l.hout, HOUT({ diep: true }), null, houtPunten),
      device.createComputePipelineAsync({ layout: device.createPipelineLayout({ bindGroupLayouts: [l0c] }), compute: { module: device.createShaderModule({ code: LIJST }), entryPoint: 'cs' } }),
    ]);
    await zichtbaar();
    this.p = { ver, vier, acht, naald, hout, houtT, grasNabij, grasVer, verS, houtS, lijst };
    this.uvBuf = this.hout.map((h) => { const u = motor.buffer(16, G.UNIFORM | G.COPY_DST); device.queue.writeBuffer(u, 0, Float32Array.of(h.uvMax, 0, 0, 0)); return u; });
    this.lmBuf = this.grond.map((g) => { const i = this.inhoud.groepen[g.naam].licht, u = motor.buffer(32, G.UNIFORM | G.COPY_DST); device.queue.writeBuffer(u, 0, Float32Array.of(i.laag, i.hoog - i.laag, 0, 0, ...i.zonkleur, 0)); return u; });
    this.gBlad = this.L.map((o) => groep(l.blad, this.bladBuffers(o)));
    this.gHout = this.wie.map((w) => this.hout.map((_, k) => groep(l.hout, { 0: w, 1: this.uvBuf[k], 3: this.b.plant, 4: this.b.tabel })));
  }
  bladBuffers(o) { return { 0: o.lijst, 1: o.opdracht, 2: this.b.blad, 3: this.b.plant, 4: this.b.tabel }; }
  /** Opnieuw als er een andere maat van een textuur binnenkomt. */
  koppel(T) {
    const { groep, l, motor: m } = this, z = (n, anders) => (n && T.zicht(n)) || anders;
    this.gBladT = groep(l.bladT, { ...this.bladBuffers(this.L[0]), 5: z('planten_blad.png', m.leeg1) });
    this.gHoutT = this.hout.map((h, k) => (h.schors ? groep(l.houtT, { 0: this.wie[0], 1: this.uvBuf[k], 3: this.b.plant, 4: this.b.tabel, 5: z(`planten_schors_${h.schors}.png`, m.leeg1) }) : null));
    this.gGras = this.grond.map((g, k) => { const i = this.inhoud.groepen[g.naam].licht; return groep(l.gras, { 0: this.L[0].lijst, 1: this.L[0].opdracht, 2: this.b.spriet, 3: this.b.tegel, 4: this.b.masker, 5: z(i.kaart, m.leegLm), 6: z(i.zon, m.leegZon), 7: m.lin, 8: this.lmBuf[k] }); });
  }

  // ---------------------------------------------------------------- wat er in beeld komt
  kiesBlad(o, vlak, oog, perM, schaduw, dek = NIETS, grof = false) {
    const { I, st, wijzer } = this, nv = vlak.length, zicht = [], HOEK = [4, 8, 4];
    let px = schaduw ? st.schaduwPx : st.bladPx, som = 0;
    const inBeeld = (x, y, z, r) => { for (let v = 0; v < nv; v += 4) if (vlak[v] * x + vlak[v + 1] * y + vlak[v + 2] * z + vlak[v + 3] < -r) return false; return !bedekt(dek, x, y, z, r); };
    const kijk = (p) => {        // hoe groot een blad van dit stuk in beeld is; 0: het stuk is niet te zien
      if (!inBeeld(I[p], I[p + 1], I[p + 2], I[p + 3])) return 0;
      const a = schaduw ? 1 : Math.max(0.4, Math.hypot(I[p] - oog[0], I[p + 1] - oog[1], I[p + 2] - oog[2]) - I[p + 3]), blad = (I[p + 4] * perM) / a;
      zicht.push(p, blad, a);
      return blad;
    };
    for (let i = 0; i + 1 < wijzer.length; i++) {
      const van = wijzer[i] * RB, tot = wijzer[i + 1] * RB;
      if (van === tot || kijk(van) * Math.sqrt(HEEL) <= px || tot - van === RB) continue;
      zicht.length -= 3;         // van dichtbij: niet het grove geheel, maar de blokken die in beeld zijn
      for (let p = van + RB; p < tot; p += RB) kijk(p);
    }
    // hoeveel bladeren, en hoeveel keer zo groot
    const deel = (p, blad, px) => { const s = Math.min(I[p + 11], Math.max(1, px / blad)); return Math.max(1, Math.min(I[p + 6], I[p + 7] / (s * s))); };
    const nabij = (p, blad, s) => !schaduw && !grof && blad * s > (I[p + 10] === 2 ? st.naaldPx : st.omtrekPx);
    for (let ronde = 0; ronde < 6; ronde++) {
      som = 0;
      for (let k = 0; k < zicht.length; k += 3) { const p = zicht[k], n = deel(p, zicht[k + 1], px); som += n * (nabij(p, zicht[k + 1], Math.sqrt(I[p + 7] / n)) ? HOEK[I[p + 10]] : 2); }
      if (som <= st.driehoeken * 1.05) break;
      px *= Math.max(1.03, Math.sqrt(som / st.driehoeken));
    }
    // vier delen achter elkaar in de lijst: van dichtbij met vier of acht driehoeken of als naaldtwijg, en dan van ver
    const rijen = [[], [], [], []];
    for (let k = 0; k < zicht.length; k += 3) { const p = zicht[k], n = Math.ceil(deel(p, zicht[k + 1], px)), s = Math.sqrt(I[p + 7] / n); rijen[nabij(p, zicht[k + 1], s) ? 1 + I[p + 10] : 0].push([zicht[k + 2], p, n, s]); }
    ['vier', 'acht', 'naald', 'ver'].forEach((naam, r) => {
      o.deelBegin(naam);
      for (const [, p, n, s] of rijen[(r + 1) % 4].sort((a, b) => a[0] - b[0])) o.voeg(I[p + 8], I[p + 9], I[p + 5], n, n < I[p + 6] ? s * 1.05 : s, n < I[p + 6] ? 1 : 0, 0, 0);
    });
    return { som, inBeeld };
  }
  kiesHout(w, inBeeld, oog, perM, schaduw) {
    const { wieData, st } = this, trek = this.houtTrek[w];
    let n = 0, som = 0;
    trek.length = 0;
    this.hout.forEach((h, k) => {
      const per = new Map();
      for (const t of h.stammen) {
        if (!inBeeld(t.x, t.y, t.z, t.r)) continue;
        const a = schaduw ? 1 : Math.max(0.5, Math.hypot(t.x - oog[0], t.z - oog[2]) - 0.35 * t.r), grens = ((schaduw ? 1 : st.houtPx) * a) / perM;
        let q = 0;
        while (q + 1 < t.n.length && t.n[q + 1][2] <= grens) q++;
        const s = t.n[q][0];
        (per.get(s) || per.set(s, { tel: t.n[q][1], wie: [] }).get(s)).wie.push(t.i);
      }
      for (const [start, { tel, wie }] of per) { trek.push([k, h.eerste + start, tel, h.basis, n, wie.length]); wieData.set(wie, n); n += wie.length; som += (tel / 3) * wie.length; }
    });
    if (n) this.motor.device.queue.writeBuffer(this.wie[w], 0, wieData, 0, n);
    return som;
  }
  kiesGras(o, inBeeld, [X, Y, Z], perM) {
    const { rij, st: { gras: st } } = this, { zoden, breedte_m } = this.d.gras;
    let dun = 1, som = 0, keuze;
    for (let ronde = 0; ronde < 3; ronde++) {
      som = 0; keuze = [];
      for (const { lijst } of this.grond) {
        const nabij = [], ver = [];
        for (let k = 0; k < lijst.length; k += 2) {
          const i = lijst[k], p = i * 12, x = rij[p], y = rij[p + 1], z = rij[p + 2], maat = rij[p + 6], a = Math.hypot(x - X, y - Y, z - Z);
          if (a > (rij[p + 7] < 0 ? st.ver * 0.4 : st.ver) + maat || !inBeeld(x, y, z, maat * 0.75)) continue;
          const zode = zoden[lijst[k + 1]], d = Math.max(0.5, a - maat * 0.5);
          // breder naarmate hij verder weg staat (minstens een beeldpunt), en dan evenveel minder; verderop ook ijler
          const s = Math.max(1, (st.px * d) / (breedte_m * perM)), ijl = Math.min(1, st.dun / d), n = Math.ceil(Math.min(zode.er, ((zode.aantal / s) * ijl) / dun));
          const breed = Math.max(s, Math.min(4, (zode.aantal / n) * ijl)), hoog = 1 - glad(d, st.ver * 0.55, st.ver);
          if (n < 1 || hoog < 0.02) continue;
          const bij = d < st.omtrekM;
          (bij ? nabij : ver).push([i, 0, zode.eerste, n, breed, hoog, n < zode.er ? 1 : 0, Math.min(1, Math.max(0, (d - 2) / 8))]);
          som += n * (bij ? 4 : 1);
        }
        keuze.push(nabij, ver);
      }
      if (som < st.driehoeken * 1.1) break;
      dun *= som / st.driehoeken;
    }
    keuze.forEach((l, k) => { o.deelBegin(`gras${k}`); for (const r of l) o.voeg(...r); });
    return som;
  }

  // ---------------------------------------------------------------- aangeroepen door de motor
  kies(z, { vp, perRad, dek, nieuw }, schaduwVp, maat) {
    this.reken_ = [0, 0];
    if (nieuw || this.vers !== true) {
      const o = this.L[0], vlak = vlakkenVan(vp);
      o.begin();
      const { som, inBeeld } = this.kiesBlad(o, vlak, z.oog, perRad, false, dek);
      this.meting.blad = som; this.meting.hout = this.kiesHout(0, inBeeld, z.oog, perRad, false); this.meting.gras = this.kiesGras(o, inBeeld, z.oog, perRad);
      this.meting.driehoeken = som + this.meting.hout + this.meting.gras;
      o.klaar(); this.reken_[0] = o.s; this.vers = true;
    }
    if (schaduwVp) {
      const o = this.L[1], perM = SCHADUW / maat;
      o.begin();
      const { inBeeld } = this.kiesBlad(o, vlakkenVan(schaduwVp, true), null, perM, true);
      this.kiesHout(1, inBeeld, null, perM, true);
      o.klaar(); this.reken_[1] = o.s;
    }
  }
  /** Voor wat de ruiten spiegelen (rondkijk.js): alle bomen als kaarten van ver, geen gras. Leent de lijst van de schaduw. */
  kiesRond(vp, oog, perRad) {
    const o = this.L[1];
    o.begin();
    const { inBeeld } = this.kiesBlad(o, vlakkenVan(vp), oog, perRad, false, NIETS, true);
    this.kiesHout(1, inBeeld, oog, perRad, false);
    o.klaar();
  }
  rekenRond(c) { const { s } = this.L[1]; if (s) { c.setPipeline(this.p.lijst); c.setBindGroup(0, this.gc[1]); c.dispatchWorkgroups(s); } }
  reken(c) {
    this.reken_.forEach((n, k) => { if (n) { c.setPipeline(this.p.lijst); c.setBindGroup(0, this.gc[k]); c.dispatchWorkgroups(n); } });
  }
  tekenVer(p, [begin, n]) {
    p.setIndexBuffer(this.vier, 'uint16');
    for (let k = 0; k < n; k += VIER) p.drawIndexed(Math.min(VIER, n - k) * 6, 1, 0, 0, begin + k);
    return Math.ceil(n / VIER);
  }
  tekenHout(p, w, groepen, kleur = !w) {
    this.houtBuf.forEach((b, i) => p.setVertexBuffer(i, b));
    p.setIndexBuffer(this.houtHoek, 'uint32');
    let was = null;
    for (const [k, start, tel, basis, eerste, n] of this.houtTrek[w]) {
      const T = groepen && groepen[k], prog = !kleur ? this.p.houtS : T ? this.p.houtT : this.p.hout;
      if (prog !== was) { was = prog; p.setPipeline(prog); }
      p.setBindGroup(1, T || this.gHout[w][k]); p.drawIndexed(tel, n, start, basis, eerste);
    }
    return this.houtTrek[w].length;
  }
  tekenSchaduw(s, k) {
    s.setBindGroup(0, this.g0s[k]);
    this.tekenHout(s, 1);
    const d = this.L[1].delen.ver;
    if (d[1]) { s.setPipeline(this.p.verS); s.setBindGroup(1, this.gBlad[1]); this.tekenVer(s, d); }
  }
  /** voor: '' het beeld, 'V' het spiegelbeeld in de vloer, 'R' wat de ruiten spiegelen. In een spiegelbeeld telt gras niet mee, dat staat er te laag voor. */
  teken(p, voor) {
    if (voor === 'R') { p.setBindGroup(0, this.g0R ||= this.maakG0(this.motor.rondBuf)); const d = this.L[1].delen.ver; let n = this.tekenHout(p, 1, null, true); if (d[1]) { p.setPipeline(this.p.ver); p.setBindGroup(1, this.gBlad[1]); n += this.tekenVer(p, d); } return n; }
    const { delen } = this.L[0];
    let n = 0;
    p.setBindGroup(0, voor ? (this.g0V ||= this.maakG0(this.motor.spiegelBuf)) : (this.g0 ||= this.maakG0(this.motor.beeldBuf)));
    n += this.tekenHout(p, 0, this.gHoutT);
    for (const [naam, h] of [['vier', 12], ['acht', 24], ['naald', 12]]) { const [b, a] = delen[naam]; if (a) { p.setPipeline(this.p[naam]); p.setBindGroup(1, this.gBladT); p.draw(a * h, 1, 0, b); n++; } }
    if (delen.ver[1]) { p.setPipeline(this.p.ver); p.setBindGroup(1, this.gBlad[0]); n += this.tekenVer(p, delen.ver); }
    if (!voor) this.grond.forEach((_, k) => [['grasNabij', 12, k * 2], ['grasVer', 3, k * 2 + 1]].forEach(([prog, h, q]) => { const [b, a] = delen[`gras${q}`]; if (a) { p.setPipeline(this.p[prog]); p.setBindGroup(1, this.gGras[k]); p.draw(a * h, 1, 0, b); n++; } }));
    return n;
  }
}
