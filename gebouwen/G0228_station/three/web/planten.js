// Bomen, struiken en gras in de browser: de modellen van de renderscène (bouwlib/three_planten.py).
//
// De bladeren staan als pakketjes van 16 bytes in een textuur; er zijn geen hoekpunten. De videokaart maakt van elk
// pakketje een blad: van dichtbij met de omtrek van de soort, verderop als vlieger van twee driehoeken. Van ver tekent
// hij van elk blok alleen het begin van de rij, met grotere bladeren, zodat een kroon even vol blijft. Dat verloopt
// zonder sprong: het laatste deel van de rij groeit aan. Grassprieten gaan net zo, in tegels van een meter, alleen rond de
// kijker; daarachter blijft de grastextuur over. Hoeveel er in beeld komt heeft een grens (stand vol of licht).
//
// Licht: de zon live met schaduw, ook door het blad heen; de hemel uit het deel dat een blad ervan ziet (vooraf berekend
// in de kroon, en per plant voor de gebouwen); gras neemt het gebakken licht van de grond eronder over. Alles volgt de
// schuif van het weer.
//
// Modellen: vinish.dev, CC BY 4.0 (zie de pagina).
import * as THREE from 'three';

const BREED = 2048;                       // breedte van de gegevenstexturen
const VER = 24;                           // plaats van de vlieger in de omtrektabel: na hoogstens 8 driehoeken
const SOORT = { Uint8Array, Int8Array, Uint16Array, Int16Array, Uint32Array, Float32Array };

export function leesPlanten(buf) {
  const n = new DataView(buf).getUint32(0, true), basis = 4 + n;
  const kop = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n)));
  const lees = (o) => {
    if (Array.isArray(o)) return o.map(lees);
    if (o && typeof o === 'object') {
      if ('plaats' in o && 'soort' in o && 'aantal' in o && SOORT[o.soort]) return new SOORT[o.soort](buf, basis + o.plaats, o.aantal);
      return Object.fromEntries(Object.entries(o).map(([k, v]) => [k, lees(v)]));
    }
    return o;
  };
  return lees(kop);
}

function tabel(data, kanalen = 4, breed = BREED) {
  // getallen als textuur, vier per punt; aangevuld tot hele rijen
  const heel = data instanceof Uint32Array, punten = data.length / kanalen;
  const b = Math.min(breed, Math.max(1, punten)), h = Math.max(1, Math.ceil(punten / b));
  let d = data;
  if (d.length !== b * h * 4) { d = new data.constructor(b * h * 4); d.set(data); }
  const t = new THREE.DataTexture(d, b, h, heel ? THREE.RGBAIntegerFormat : THREE.RGBAFormat, heel ? THREE.UnsignedIntType : THREE.FloatType);
  if (heel) t.internalFormat = 'RGBA32UI';
  t.minFilter = t.magFilter = THREE.NearestFilter;
  t.generateMipmaps = false;
  t.unpackAlignment = 4;
  t.needsUpdate = true;
  return t;
}

// ---------------------------------------------------------------- shaders
const DEEL = `
  #ifndef HAS_NORMAL
    #define HAS_NORMAL
  #endif
  precision highp usampler2D;
  #ifndef GL_ANGLE_multi_draw
    #define gl_DrawID _gl_DrawID
    uniform int _gl_DrawID;
  #endif
  uniform highp sampler2D uLijst;
  vec4 punt(highp sampler2D t, int i) { int b = textureSize(t, 0).x; return texelFetch(t, ivec2(i % b, i / b), 0); }
  uvec4 pak(highp usampler2D t, int i) { int b = textureSize(t, 0).x; return texelFetch(t, ivec2(i % b, i / b), 0); }
  vec3 uitOct(vec2 e) {
    vec3 v = vec3(e, 1.0 - abs(e.x) - abs(e.y));
    if (v.z < 0.0) v.xy = (1.0 - abs(v.yx)) * vec2(v.x >= 0.0 ? 1.0 : -1.0, v.y >= 0.0 ? 1.0 : -1.0);
    return normalize(v);
  }
  vec3 omhoog(vec3 v) { return vec3(v.x, v.z, -v.y); }       // Blender (z omhoog) naar three.js
  vec3 pPlaats, pNormaal;
`;
const PLANT = `
  uniform highp sampler2D uVorm, uPlant;
  mat4x3 plantStand(int i, out vec4 eigen) {
    vec4 a = punt(uPlant, i * 4), b = punt(uPlant, i * 4 + 1), c = punt(uPlant, i * 4 + 2);
    eigen = punt(uPlant, i * 4 + 3);
    return mat4x3(a.x, b.x, c.x, a.y, b.y, c.y, a.z, b.z, c.z, a.w, b.w, c.w);
  }
`;
const HSV = `
  // zoals de knoop Hue/Saturation/Value van Blender: tint 0,5 is ongewijzigd
  vec3 verschuif(vec3 c, float tint, float vol, float helder) {
    float v = max(c.r, max(c.g, c.b)), d = v - min(c.r, min(c.g, c.b));
    float h = d <= 0.0 ? 0.0 : v == c.r ? (c.g - c.b) / d : v == c.g ? 2.0 + (c.b - c.r) / d : 4.0 + (c.r - c.g) / d;
    h = fract(h / 6.0 + tint - 0.5) * 6.0;
    float s = clamp(v > 0.0 ? d / v * vol : 0.0, 0.0, 1.0);
    v *= helder;
    return v * mix(vec3(1.0), clamp(vec3(abs(h - 3.0) - 1.0, 2.0 - abs(h - 2.0), 2.0 - abs(h - 4.0)), 0.0, 1.0), s);
  }
`;
const BLAD = `
  uniform highp usampler2D uBlad;
  uniform highp sampler2D uSoort, uOmtrek;
  varying vec2 vBladUv;
  #ifdef KLEUR
    varying vec3 vKleur;
    varying vec3 vHemel;       // deel van de hemel, deel van de grond, vergroting
  #endif
  void maak() {
    int nr = gl_VertexID / HOEKEN, hoek = gl_VertexID - nr * HOEKEN;
    vec4 l0 = punt(uLijst, gl_DrawID * 2), l1 = punt(uLijst, gl_DrawID * 2 + 1);
    vec4 eigen;
    mat4x3 M = plantStand(int(l0.x), eigen);
    vec4 v0 = punt(uVorm, int(l0.y) * 2), v1 = punt(uVorm, int(l0.y) * 2 + 1);
    vec4 s0 = punt(uSoort, int(v1.y) * 2), s1 = punt(uSoort, int(v1.y) * 2 + 1);
    uvec4 b = pak(uBlad, nr);
    int rij = int(s1.w) * BREED_OMTREK;
    vec4 o = punt(uOmtrek, rij + BEGIN + hoek), oo = punt(uOmtrek, rij + BREED_OMTREK - 1);
    float maat = float((b.y >> 16) & 255u) / 255.0 * v1.x * l1.x;
    maat *= 1.0 - smoothstep(0.8, 1.0, (float(nr) - l0.z + 0.5) / l0.w) * l1.y;        // het eind van de rij groeit aan
    vec3 langs = uitOct(vec2(float(b.z & 4095u), float((b.z >> 12) & 4095u)) / 2047.5 - 1.0);
    vec3 t = normalize(cross(langs, abs(langs.z) < 0.9 ? vec3(0.0, 0.0, 1.0) : vec3(1.0, 0.0, 0.0)));
    float rol = float(b.z >> 24) * 0.02454369;
    vec3 dwars = cos(rol) * t + sin(rol) * cross(langs, t), n = cross(langs, dwars);
    vec3 p = vec3(float(b.x & 65535u), float(b.x >> 16), float(b.y & 65535u)) / 65535.0 * v0.w + v0.xyz;
    p += maat * (langs * o.x + dwars * o.y + n * (0.22 * abs(o.y) - 0.10 * o.x * o.x));
    pPlaats = M * vec4(omhoog(p), 1.0);
    vBladUv = vec2(o.z, 1.0 - o.w);       // een KTX2 begint bovenaan, Blender telt van onderen
    #ifdef KLEUR
      float kant = hoek * 2 < HOEKEN ? oo.x : -oo.x;
      #if BEGIN == ${VER}
        kant = hoek * 2 < HOEKEN ? -1.0 : 1.0;
      #endif
      n = normalize(cross(langs - 0.10 * n, dwars + 0.22 * kant * n));
      vec3 bol = uitOct(vec2(float(b.w & 255u), float((b.w >> 8) & 255u)) / 127.5 - 1.0);
      // grotere bladeren staan voor een groepje: hun stand gaat naar die van de kroon, anders flikkert het van ver
      if (dot(n, bol) < 0.0) n = -n;
      n = mix(n, bol, 0.6 * clamp((l1.x - 1.0) / 3.0, 0.0, 1.0));
      pNormaal = normalize(mat3(M) * omhoog(n));
      float tw = float(b.y >> 24) / 255.0 - 0.5, bo = eigen.y - 0.5;
      vKleur = verschuif(s0.rgb, s1.x + 0.022 * bo - 0.030 * tw, s1.y - 0.16 * bo, s1.z * (1.0 + 0.20 * bo + 0.55 * tw));
      #if BEGIN != ${VER}
        vKleur /= s0.rgb;         // dichtbij komt de kleur uit de textuur; van ver zouden daarin de bladsoorten door elkaar lopen
      #endif
      vHemel = vec3(float((b.w >> 16) & 255u) / 255.0 * eigen.z, float(b.w >> 24) / 255.0, l1.x);
    #endif
  }
`;
const HOUT = `
  attribute vec4 kleur, plaats, richting;
  varying vec2 vBladUv;
  uniform float uUvMaat;
  #ifdef KLEUR
    varying vec3 vKleur;
    varying vec3 vHemel;
  #endif
  void maak() {
    vec4 l0 = punt(uLijst, gl_DrawID * 2), eigen;
    mat4x3 M = plantStand(int(l0.x), eigen);
    vec4 v0 = punt(uVorm, int(l0.y) * 2);
    pPlaats = M * vec4(omhoog(plaats.xyz * v0.w + v0.xyz), 1.0);
    #ifdef KLEUR
      vBladUv = vec2(uv.x, -uv.y) * uUvMaat;
      pNormaal = normalize(mat3(M) * omhoog(richting.xyz));
      vKleur = kleur.rgb * kleur.rgb * (1.0 + 0.14 * (eigen.y - 0.5));
      vHemel = vec3(plaats.w * eigen.z, richting.w, 1.0);
    #endif
  }
`;
const GRAS = `
  uniform highp usampler2D uSpriet, uMasker;
  uniform highp sampler2D uTegel;
  uniform vec3 uGrasKleur[3];
  uniform sampler2D uLm, uLmZon;
  uniform vec2 uLmSchaal;
  varying vec2 vBladUv;
  varying vec3 vKleur, vHemel, vLicht, vZon;
  void maak() {
    int nr = gl_VertexID / HOEKEN, hoek = gl_VertexID - nr * HOEKEN;
    vec4 l0 = punt(uLijst, gl_DrawID * 2), l1 = punt(uLijst, gl_DrawID * 2 + 1);
    int i = int(l0.x);
    vec4 t0 = punt(uTegel, i * 3), t1 = punt(uTegel, i * 3 + 1), t2 = punt(uTegel, i * 3 + 2);
    uvec4 b = pak(uSpriet, nr);
    float maat = t1.z, kwart = t1.w;
    vec2 p = (vec2(float(b.x & 65535u), float(b.x >> 16)) / 65535.0 - 0.5) * maat, q = p;
    if (kwart == 1.0) q = vec2(-p.y, p.x); else if (kwart == 2.0) q = -p; else if (kwart == 3.0) q = vec2(p.y, -p.x);
    float lengte = float(b.y >> 24) / 255.0 * 0.1;
    if (kwart >= 0.0) {                                       // staat hier gras? (een perk, pad of paal niet)
      ivec2 c = clamp(ivec2(floor((q + maat * 0.5) / CEL)), ivec2(0), ivec2(15));
      int bit = c.y * 16 + c.x;
      uvec4 m = pak(uMasker, i * 2 + (bit >> 7));
      int w = (bit >> 5) & 3;
      uint woord = w == 0 ? m.x : w == 1 ? m.y : w == 2 ? m.z : m.w;
      if (((woord >> uint(bit & 31)) & 1u) == 0u) lengte = 0.0;
    }
    lengte *= l1.y * (1.0 - smoothstep(0.8, 1.0, (float(nr) - l0.z + 0.5) / l0.w) * l1.z);
    #if HOEKEN == 12
      const ivec2 rond[12] = ivec2[12](ivec2(0,-1), ivec2(0,1), ivec2(1,1), ivec2(0,-1), ivec2(1,1), ivec2(1,-1), ivec2(1,-1), ivec2(1,1), ivec2(2,1), ivec2(1,-1), ivec2(2,1), ivec2(2,-1));
    #else
      const ivec2 rond[3] = ivec2[3](ivec2(0,-1), ivec2(0,1), ivec2(2,0));
    #endif
    ivec2 h = rond[hoek];
    float t = h.x == 0 ? 0.0 : h.x == 1 ? 0.55 : 1.0, br = h.x == 0 ? 0.9 : h.x == 1 ? 1.0 : 0.35;
    float ver = float((b.y >> 8) & 255u) / 255.0, ri = float(b.y & 255u) * 0.02454369, dr = float((b.y >> 16) & 255u) * 0.02454369;
    float op = sqrt(1.0 - ver * ver);
    vec2 uit = vec2(cos(ri), sin(ri)) * ver;
    vec3 hart = vec3(uit * lengte * pow(t, 1.7), lengte * (t - (1.0 - op) * t * t) - 0.05 * float((b.z >> 16) & 255u) / 255.0);
    vec3 dwars = vec3(cos(dr), sin(dr), 0.0), langs = normalize(vec3(uit * 1.7 * pow(max(t, 0.1), 0.7), 1.0 - 2.0 * (1.0 - op) * t));
    float breed = float(b.z & 255u) / 255.0 * 0.008 * l1.x * (lengte > 0.0 ? 1.0 : 0.0);
    vec3 v = vec3(p, 0.0) + hart + dwars * (float(h.y) * 0.5 * breed * br);
    float a = t0.w + max(kwart, 0.0) * 1.57079633, ca = cos(a), sa = sin(a);
    v.xy = vec2(ca * v.x - sa * v.y, sa * v.x + ca * v.y);
    pPlaats = t0.xyz + omhoog(v);
    vec3 n = cross(dwars, langs);
    if (n.z < 0.0) n = -n;
    n.xy = vec2(ca * n.x - sa * n.y, sa * n.x + ca * n.y);
    pNormaal = normalize(mix(normalize(omhoog(n)), vec3(0.0, 1.0, 0.0), 0.35 + 0.35 * l1.w));
    float tint = float((b.z >> 8) & 255u) / 255.0;
    vKleur = tint < 0.86 ? mix(uGrasKleur[0], uGrasKleur[1], tint / 0.86) : mix(uGrasKleur[1], uGrasKleur[2], min(1.0, (tint - 0.86) / 0.11));
    float schemer = mix(mix(0.15, 0.75, sqrt(t)), 0.95, l1.w);       // tussen de sprieten schemert het; van ver telt het gemiddelde
    vKleur *= schemer;
    vec2 uvl = t1.xy + v.x * t2.xy - v.y * t2.zw;
    vLicht = textureLod(uLm, uvl, 0.0).rgb * uLmSchaal.x;
    vZon = textureLod(uLmZon, uvl, 0.0).rgb * uLmSchaal.y;
    vHemel = vec3(0.7 * schemer, 0.0, 1.0);
    vBladUv = vec2(0.0);
  }
`;

const LICHT_PARS = `
  varying vec3 vKleur, vHemel;
  varying vec2 vBladUv;
  #ifdef GRAS
    varying vec3 vLicht, vZon;
  #endif
  uniform vec3 uHemelVlak, uZonVlak, uHemelDeel;
  uniform float uZonDeel, uBetr, uKlasse;
  uniform vec3 uBetrKleur[4];
  #ifdef MET_TEXTUUR
    uniform sampler2D uTextuur;
  #endif
  // Een blad kaatst twee derde van het licht terug en laat een derde door, iets geler (zoals het materiaal in Blender)
  const float KAATST = VLIES > 0.0 ? 1.0 - VLIES : 1.0;
  // Glans van een ruw oppervlak: weinig, en meer waar je er langs kijkt. Alleen het deel dat terugkaatst glanst.
  float glansDeel(float nk) { float l = 1.0 - nk, l2 = l * l; return GLANS * KAATST * (1.0 + 4.0 * l2 * l2 * l); }
  void RE_Direct_Blad(const in IncidentLight zon, const in vec3 plaats, const in vec3 n, const in vec3 kijk, const in vec3 cc, const in LambertMaterial m, inout ReflectedLight uit) {
    float nl = dot(n, zon.direction);
    uit.directDiffuse += zon.color * RECIPROCAL_PI * m.diffuseColor * (saturate(nl) * KAATST + saturate(-nl) * VLIES * GEEL);
    float glans = pow(saturate(dot(n, normalize(zon.direction + kijk))), 10.0) * 2.25 * glansDeel(saturate(dot(n, kijk)));
    uit.directDiffuse += zon.color * saturate(nl) * RECIPROCAL_PI * glans;
  }
`;

const NORMAAL = `
  vec3 normal = normalize(vNormal);
  if (dot(normal, vViewPosition) < 0.0) normal = -normal;      // een blad heeft twee kanten
  vec3 nonPerturbedNormal = normal;
`;
const HEMEL = `
  vec3 nw = inverseTransformDirection(normal, viewMatrix);
  #ifdef GRAS
    vec3 hemel = vLicht * uHemelDeel + vZon * uZonDeel, grond = 0.08 * (hemel + uZonVlak * uZonDeel);
  #else
    vec3 hemel = uHemelVlak * uHemelDeel * vHemel.x;
    vec3 grond = 0.10 * vHemel.y * (uHemelVlak * uHemelDeel + uZonVlak * uZonDeel);
  #endif
  vec3 boven = mix(grond, hemel, 0.5 + 0.5 * nw.y), onder = mix(grond, hemel, 0.5 - 0.5 * nw.y);
  irradiance += boven * KAATST + onder * VLIES * GEEL;
  float spiegelt = 0.5 + 0.5 * reflect(-inverseTransformDirection(geometryViewDir, viewMatrix), nw).y;
  reflectedLight.indirectDiffuse += RECIPROCAL_PI * glansDeel(saturate(dot(normal, geometryViewDir))) * mix(grond, hemel, spiegelt)
  #ifdef GRAS
    * vHemel.x
  #endif
  ;
`;
const SCHADUWPLEK = THREE.ShaderChunk.shadowmap_vertex.replace(/vec3 shadowWorldNormal = transformNormalByInverseViewMatrix\([^;]*;/, 'vec3 shadowWorldNormal = uZonRicht * 1.5;');
if (!SCHADUWPLEK.includes('uZonRicht')) console.warn('shadowmap_vertex in three.js is veranderd: bladeren liggen in hun eigen schaduw');
const BETROUWBAAR = `{
    vec3 bc = uKlasse < 0.5 ? uBetrKleur[0] : uKlasse < 1.5 ? uBetrKleur[1] : uKlasse < 2.5 ? uBetrKleur[2] : uBetrKleur[3];
    outgoingLight = mix(outgoingLight, bc * (0.45 + 0.55 * abs(dot(normal, normalize(vViewPosition)))) * 0.9 / toneMappingExposure, uBetr);
  }
  #include <opaque_fragment>`;

function maakMateriaal(vorm, uniforms, { defines = {}, diep = false, textuur = false, vlies = 0.34, glans = 0.024, gat = false }) {
  const mat = diep ? new THREE.MeshDepthMaterial() : new THREE.MeshLambertMaterial();
  mat.side = THREE.DoubleSide;
  mat.shadowSide = THREE.DoubleSide;
  const kop = Object.entries({ ...defines, ...(diep ? {} : { KLEUR: 1 }) }).map(([k, v]) => `#define ${k} ${v}`).join('\n') + '\n';
  const getal = (x) => x.toFixed(4);
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, uniforms);
    const code = kop + DEEL + (vorm === GRAS ? '' : PLANT) + HSV + vorm;
    sh.vertexShader = '#undef USE_BATCHING\n#undef FLAT_SHADED\n' + sh.vertexShader.replace('#include <common>', '#include <common>\n' + code);
    if (diep) {
      sh.vertexShader = sh.vertexShader.replace('#include <begin_vertex>', 'maak();\nvec3 transformed = pPlaats;');
      if (gat) {
        sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nvarying vec2 vBladUv; uniform sampler2D uTextuur;')
          .replace('#include <map_fragment>', 'if (texture2D(uTextuur, vBladUv).a < 0.5) discard;');
      }
      return;
    }
    sh.vertexShader = sh.vertexShader.replace('#include <beginnormal_vertex>', 'maak();\nvec3 objectNormal = pNormaal;').replace('#include <begin_vertex>', 'vec3 transformed = pPlaats;');
    // Een blad heeft twee kanten: schuif de plek voor de schaduwtoets naar de zon toe en niet langs de normaal, anders ligt
    // een blad dat van de zon af staat in zijn eigen schaduw en schijnt er niets doorheen.
    if (vlies > 0) {
      sh.vertexShader = sh.vertexShader.replace('#include <common>', 'uniform vec3 uZonRicht;\n#include <common>')
        .replace('#include <shadowmap_vertex>', SCHADUWPLEK);
    }
    sh.fragmentShader = kop + `#undef FLAT_SHADED\n#ifndef HAS_NORMAL\n#define HAS_NORMAL\n#endif\n#define VLIES ${getal(vlies)}\n#define GLANS ${getal(glans)}\n#define GEEL ${vorm === GRAS ? 'vec3(1.0)' : 'vec3(1.32, 1.25, 0.95)'}\n${textuur ? '#define MET_TEXTUUR\n' : ''}` + sh.fragmentShader
      .replace('#include <lights_lambert_pars_fragment>', '#include <lights_lambert_pars_fragment>\n' + LICHT_PARS + '\n#undef RE_Direct\n#define RE_Direct RE_Direct_Blad')
      .replace('#include <map_fragment>', `vec4 t = ${textuur ? `texture2D(uTextuur, vBladUv${gat ? ', -1.5' : ''})` : 'vec4(1.0)'};
        ${gat ? 'if (t.a < 0.5) discard;' : ''}
        diffuseColor.rgb = min(t.rgb * vKleur, vec3(0.9));`)
      .replace('#include <normal_fragment_begin>', NORMAAL)
      .replace('#include <normal_fragment_maps>', '')
      .replace('#include <lights_fragment_maps>', HEMEL)
      .replace('#include <opaque_fragment>', BETROUWBAAR);
  };
  const sleutel = `pl-${diep}-${textuur}-${gat}-${vlies}-${glans}-${vorm.length}-${kop}`;
  mat.customProgramCacheKey = () => sleutel;
  return mat;
}

// Een mesh die een lijst opdrachten in één keer tekent; de lijst is er twee keer: voor het beeld en voor de schaduw.
class Lijst {
  constructor(max) { this.S = new Int32Array(max); this.C = new Int32Array(max); this.n = 0; this.t = tabel(new Float32Array(max * 8), 4, 1024); this.d = this.t.image.data; }
  begin() { this.n = 0; }
  voeg(start, tel, a, b, c, d, e = 1, f = 0, g = 0, h = 0) {
    const n = this.n;
    if (n >= this.S.length) return;
    this.S[n] = start; this.C[n] = tel;
    const o = n * 8, D = this.d;
    D[o] = a; D[o + 1] = b; D[o + 2] = c; D[o + 3] = d; D[o + 4] = e; D[o + 5] = f; D[o + 6] = g; D[o + 7] = h;
    this.n = n + 1;
  }
  klaar() { if (this.n) this.t.needsUpdate = true; }
}
function maakMesh(naam, geo, vorm, uniforms, opties, max, schaduw = true) {
  const beeld = new Lijst(max), diep = schaduw ? new Lijst(max) : null;
  const mesh = new THREE.Mesh(geo, maakMateriaal(vorm, { ...uniforms, uLijst: { value: beeld.t } }, opties));
  mesh.name = naam;
  mesh.isBatchedMesh = true;
  mesh._colorsTexture = null; mesh._matricesTexture = null; mesh._indirectTexture = null;
  mesh.frustumCulled = false;
  mesh.matrixAutoUpdate = false;
  mesh.receiveShadow = true;
  const kies = (l) => { mesh._multiDrawStarts = l.S; mesh._multiDrawCounts = l.C; mesh._multiDrawCount = l.n; };
  kies(beeld);
  mesh.onBeforeRender = () => kies(beeld);
  if (schaduw) {
    mesh.castShadow = true;
    mesh.customDepthMaterial = maakMateriaal(vorm, { ...uniforms, uLijst: { value: diep.t } }, { ...opties, diep: true });
  }
  return { mesh, beeld, diep, kies };
}
function leeg(hoeken) {
  const g = new THREE.BufferGeometry();       // geen hoekpunten: de shader maakt ze uit gl_VertexID
  g.setDrawRange(0, hoeken);
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5);
  return g;
}

const vlak = new Float64Array(24), M4 = new THREE.Matrix4();
function zetVlakken(camera) {
  const e = M4.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse).elements;
  for (let i = 0; i < 6; i++) {
    const r = i >> 1, s = i & 1 ? -1 : 1;
    const a = e[3] + s * e[r], b = e[7] + s * e[4 + r], c = e[11] + s * e[8 + r], d = e[15] + s * e[12 + r], l = Math.hypot(a, b, c);
    vlak[i * 4] = a / l; vlak[i * 4 + 1] = b / l; vlak[i * 4 + 2] = c / l; vlak[i * 4 + 3] = d / l;
  }
}
const inBeeld = (x, y, z, r) => {
  for (let v = 0; v < 24; v += 4) if (vlak[v] * x + vlak[v + 1] * y + vlak[v + 2] * z + vlak[v + 3] < -r) return false;
  return true;
};

// Instellingen per stand. bladPx: zo groot (in beeldpunten) is een blad van ver minstens; driehoeken: grens per beeld.
// Vanaf omtrekPx krijgt een blad zijn eigen omtrek; een naaldtwijg heeft de gaten tussen de naalden al eerder nodig.
const STAND = {
  vol: { bladPx: 3.2, omtrekPx: 15, naaldPx: 5, driehoeken: 1.1e6, schaduwPx: 4.5, gras: { ver: 26, dichtbij: 3.2, px: 1.15, dun: 5, omtrekM: 4.5, driehoeken: 5e5 } },
  licht: { bladPx: 5.5, omtrekPx: 28, naaldPx: 8, driehoeken: 1.6e5, schaduwPx: 5, gras: { ver: 9, dichtbij: 1.6, px: 1.8, dun: 2.2, omtrekM: 0, driehoeken: 5e4 } },
};

/** d: leesPlanten(); textuur(naam): KTX2; U: gedeelde uniforms van de kijker; grond: de meshes met gras (voor het gebakken licht). */
export async function maakPlanten({ d, licht, textuur, U, manifest, grond }) {
  const st = STAND[licht ? 'licht' : 'vol'], groep = new THREE.Group();
  const z = manifest.zon, sin = new THREE.Vector3().fromArray(z.richting).normalize().y;
  const [bladTex, ...schorsTex] = await Promise.all([textuur('planten_blad'), ...d.hout.map((h) => (h.schors ? textuur(`planten_schors_${h.schors}`) : null))]);
  for (const t of [bladTex, ...schorsTex]) if (t) t.colorSpace = THREE.SRGBColorSpace;
  for (const t of schorsTex) if (t) { t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; }

  // tabellen
  const namen = Object.keys(d.bladen).sort((a, b) => d.bladen[a].rij - d.bladen[b].rij), rijBreed = VER + 7;
  const omtrek = new Float32Array(namen.length * rijBreed * 4);
  namen.forEach((naam, r) => {
    const b = d.bladen[naam], o = r * rijBreed * 4;
    b.nabij.forEach((p, i) => omtrek.set(p, o + i * 4));
    b.ver.forEach((p, i) => omtrek.set(p, o + (VER + i) * 4));
    const half = b.nabij.slice(0, b.nabij.length / 2);
    omtrek[o + (rijBreed - 1) * 4] = Math.sign(half.reduce((s, p) => s + p[1], 0));
  });
  const soort = new Float32Array(d.soorten.length * 8);
  d.soorten.forEach((s, i) => { const b = d.bladen[s.blad]; soort.set([...b.gemiddeld, 0, s.tint, s.verzadiging, s.helderheid, b.rij], i * 8); });
  const vorm = new Float32Array(d.vormen.length * 8);
  d.vormen.forEach((v, i) => vorm.set([...v.oorsprong, v.maat, v.blad_m, v.soort, 0, 0], i * 8));
  const P = d.planten, nP = P.length / 16;
  const plant = new Float32Array(P.length);
  for (let i = 0; i < nP; i++) { plant.set(P.subarray(i * 16, i * 16 + 12), i * 16); plant.set([P[i * 16 + 12], P[i * 16 + 13], P[i * 16 + 14], 0], i * 16 + 12); }
  const gedeeld = {
    ...U, uHemelVlak: { value: new THREE.Vector3().fromArray(manifest.hemel_vlak || [1.09, 1.49, 2.22]) },
    uZonRicht: { value: new THREE.Vector3().fromArray(z.richting).normalize() },
    uZonVlak: { value: new THREE.Vector3().fromArray(z.kleur).multiplyScalar(z.sterkte * sin) }, uKlasse: { value: 'ABC'.indexOf(d.betrouwbaarheid) },
  };
  const uPlant = { ...gedeeld, uVorm: { value: tabel(vorm) }, uPlant: { value: tabel(plant) } };
  const uBlad = { ...uPlant, uBlad: { value: tabel(d.blad) }, uSoort: { value: tabel(soort) }, uOmtrek: { value: tabel(omtrek) }, uTextuur: { value: bladTex } };

  // blokken bladeren per plant, met hun plaats in de wereld
  const BM = d.blokMaat, nB = d.blokken.length / BM, perVorm = d.vormen.map(() => []);
  for (let i = 0; i < nB; i++) perVorm[d.blokken[i * BM]].push(i);
  const items = [];
  for (let i = 0; i < nP; i++) {
    const m = P.subarray(i * 16, i * 16 + 12), v = P[i * 16 + 12], s = Math.max(Math.hypot(m[0], m[4], m[8]), Math.hypot(m[1], m[5], m[9]), Math.hypot(m[2], m[6], m[10]));
    const b = d.bladen[d.soorten[d.vormen[v].soort].blad];
    for (const k of perVorm[v]) {
      const [, eerste, er, vol, x, y, zz, r, maat] = d.blokken.subarray(k * BM, k * BM + BM);
      items.push([m[0] * x + m[1] * y + m[2] * zz + m[3], m[4] * x + m[5] * y + m[6] * zz + m[7], m[8] * x + m[9] * y + m[10] * zz + m[11], r * s, maat * s, eerste, er, vol, i, v, b.naald ? 2 : b.driehoeken === 8 ? 1 : 0]);
    }
  }
  const nI = items.length, I = new Float32Array(nI * 11);
  items.forEach((r, i) => I.set(r, i * 11));
  const defs = (hoeken, begin) => ({ HOEKEN: hoeken, BEGIN: begin, BREED_OMTREK: rijBreed });
  const bladOpt = { textuur: true };
  const ver = maakMesh('blad_ver', leeg(6), BLAD, uBlad, { defines: defs(6, VER) }, nI);
  const dichtbij = [
    maakMesh('blad_vier', leeg(12), BLAD, uBlad, { ...bladOpt, defines: defs(12, 0) }, nI),
    maakMesh('blad_acht', leeg(24), BLAD, uBlad, { ...bladOpt, defines: defs(24, 0) }, nI),
    maakMesh('naald', leeg(12), BLAD, uBlad, { ...bladOpt, defines: defs(12, 0), gat: true }, nI),
  ];
  const HOEK = [12, 24, 12];

  // hout: per schors een gaas met niveaus
  const houten = d.hout.map((h, k) => {
    const g = new THREE.BufferGeometry();
    g.setAttribute('plaats', new THREE.BufferAttribute(h.plaats, 4, true));
    g.setAttribute('richting', new THREE.BufferAttribute(h.normaal, 4, true));
    g.setAttribute('uv', new THREE.BufferAttribute(h.uv, 2, true));
    g.setAttribute('kleur', new THREE.BufferAttribute(h.kleur, 4, true));
    g.setIndex(new THREE.BufferAttribute(h.hoek, 1));
    g.boundingSphere = new THREE.Sphere(new THREE.Vector3(), 1e5);
    const per = new Map(h.vormen.map((v) => [v.vorm, v.niveaus])), lijst = [];
    for (let i = 0; i < nP; i++) {
      const n = per.get(P[i * 16 + 12]);
      if (!n) continue;
      const m = P.subarray(i * 16, i * 16 + 12), v = d.vormen[P[i * 16 + 12]], a = v.maat / 2, o = v.oorsprong;
      const x = o[0] + a, y = v.hoogte / 2, zz = -(o[1] + a);
      lijst.push({ i, v: P[i * 16 + 12], n, x: m[0] * x + m[1] * y + m[2] * zz + m[3], y: m[4] * x + m[5] * y + m[6] * zz + m[7], z: m[8] * x + m[9] * y + m[10] * zz + m[11], r: v.maat * 0.95 });
    }
    const uni = { ...uPlant, uUvMaat: { value: h.uvMax }, uTextuur: { value: schorsTex[k] } };
    const q = maakMesh(`hout_${h.schors || 'effen'}`, g, HOUT, uni, { textuur: !!h.schors, vlies: 0, glans: 0.01 }, lijst.length);
    return { ...q, lijst };
  });

  const gras = maakGras(d.gras, st.gras, gedeeld, grond);
  const alle = [ver, ...dichtbij, ...houten];
  for (const q of [...alle, ...gras.meshes]) groep.add(q.mesh);
  groep.matrixAutoUpdate = false;

  const meting = { blad: 0, hout: 0, gras: 0, opdrachten: 0, px: 0 };
  function kies(camera, hoogtePx, schaduw) {
    const lijst = schaduw ? 'diep' : 'beeld', bx = camera.matrixWorld.elements;
    zetVlakken(camera);
    // beeldpunten per meter: op 1 m afstand (perspectief) of overal gelijk (de schaduwkaart)
    const perM = hoogtePx * 0.5 * camera.projectionMatrix.elements[5], X = bx[12], Y = bx[13], Z = bx[14];
    let px = schaduw ? st.schaduwPx : st.bladPx, som = 0;
    const zicht = [];
    for (let i = 0; i < nI; i++) {
      const o = i * 11, x = I[o], y = I[o + 1], zz = I[o + 2], r = I[o + 3];
      if (!inBeeld(x, y, zz, r)) continue;
      const a = schaduw ? 1 : Math.max(0.4, Math.hypot(x - X, y - Y, zz - Z) - r);
      zicht.push(i, (I[o + 4] * perM) / a);
    }
    const deel = (o, blad, p) => {          // hoeveel bladeren, en hoeveel keer zo groot
      const max = Math.max(1, (0.7 * I[o + 3]) / I[o + 4]);
      const s = Math.min(max, Math.max(1, p / blad));
      return Math.max(1, Math.min(I[o + 6], I[o + 7] / (s * s)));
    };
    for (let ronde = 0; ronde < 4; ronde++) {
      som = 0;
      for (let k = 0; k < zicht.length; k += 2) {
        const o = zicht[k] * 11, n = deel(o, zicht[k + 1], px), s = Math.sqrt(I[o + 7] / n);
        som += n * (!schaduw && zicht[k + 1] * s > (I[o + 10] === 2 ? st.naaldPx : st.omtrekPx) ? HOEK[I[o + 10]] / 3 : 2);
      }
      if (som <= st.driehoeken * 1.05) break;
      px *= Math.max(1.03, Math.sqrt(som / st.driehoeken));
    }
    for (const q of [ver, ...dichtbij]) q[lijst].begin();
    for (let k = 0; k < zicht.length; k += 2) {
      const o = zicht[k] * 11, blad = zicht[k + 1], n = Math.ceil(deel(o, blad, px)), s = Math.sqrt(I[o + 7] / n);
      const nabij = !schaduw && blad * s > (I[o + 10] === 2 ? st.naaldPx : st.omtrekPx), q = nabij ? dichtbij[I[o + 10]] : ver, h = nabij ? HOEK[I[o + 10]] : 6;
      // het laatste stuk van de rij groeit aan, behalve als alles er al is
      q[lijst].voeg(I[o + 5] * h, n * h, I[o + 8], I[o + 9], I[o + 5], n, n < I[o + 6] ? s * 1.05 : s, n < I[o + 6] ? 1 : 0);
    }
    for (const q of [ver, ...dichtbij]) q[lijst].klaar();
    let hout = 0;
    for (const q of houten) {
      q[lijst].begin();
      for (const t of q.lijst) {
        if (!inBeeld(t.x, t.y, t.z, t.r)) continue;
        const a = schaduw ? 1 : Math.max(0.5, Math.hypot(t.x - X, t.z - Z) - 0.35 * t.r), grens = ((schaduw ? 1 : licht ? 3 : 1.5) * a) / perM;
        let k = 0;
        while (k + 1 < t.n.length && t.n[k + 1][2] <= grens) k++;
        const [start, tel] = t.n[k];
        q[lijst].voeg(start * 4, tel, t.i, t.v, 0, 0);
        hout += tel / 3;
      }
      q[lijst].klaar();
    }
    if (!schaduw) { meting.blad = Math.round(som); meting.hout = hout; meting.px = px; meting.opdrachten = alle.reduce((s, q) => s + q.beeld.n, 0); }
  }

  let schaduwVers = false;
  for (const q of alle) {
    q.mesh.onBeforeShadow = (r, o, camera, schaduwCamera) => {
      if (!schaduwVers) { schaduwVers = true; kies(schaduwCamera, r.getRenderTarget()?.height || 2048, true); }
      q.kies(q.diep);
    };
  }
  return {
    groep, meting, verberg: new Set(d.verberg),
    stamplekken: Array.from({ length: nP }, (_, i) => [P[i * 16 + 3], P[i * 16 + 11], d.vormen[P[i * 16 + 12]].hoogte]).filter((p) => p[2] > 2),
    /** Voor elk beeld: kiest wat er getekend wordt. */
    beeld(camera, hoogtePx) {
      camera.updateMatrixWorld();
      schaduwVers = false;
      kies(camera, hoogtePx, false);
      meting.gras = gras.kies(camera, hoogtePx);
    },
  };
}

// ---------------------------------------------------------------- gras
function totLijn(x, z, ax, az, bx, bz) {
  const dx = bx - ax, dz = bz - az, f = Math.min(1, Math.max(0, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1)));
  return Math.hypot(x - ax - f * dx, z - az - f * dz);
}

function maakGras(g, st, gedeeld, grond) {
  // Per tegel: waar ligt hij in de lichtkaart van het gras eronder? De lichtkaart loopt over een vlak gelijkmatig door,
  // dus een beginpunt en twee hellingen zijn genoeg.
  const T = g.tegels, nT = T.length / 8, stel = grond.map(() => []), rij = new Float32Array(nT * 12);
  const vak = new Map(), a = new THREE.Vector3(), CEL = 4;
  grond.forEach((mesh, q) => {
    const p = mesh.geometry.attributes.position, u = mesh.geometry.attributes.uv1, idx = mesh.geometry.index;
    for (let i = 0; i < idx.count; i += 3) {
      const d = [];
      for (let k = 0; k < 3; k++) { const j = idx.getX(i + k); a.fromBufferAttribute(p, j).applyMatrix4(mesh.matrixWorld); d.push(a.x, a.z, u.getX(j), u.getY(j), a.y); }
      const [x0, z0, u0, v0, y0, x1, z1, u1, v1, y1, x2, z2, u2, v2, y2] = d, det = (x1 - x0) * (z2 - z0) - (x2 - x0) * (z1 - z0);
      if (Math.abs(det) < 1e-6 || Math.max(y0, y1, y2) - Math.min(y0, y1, y2) > 0.02) continue;
      const dr = { q, y: y0, x0, z0, u0, v0, x1, z1, x2, z2, det,
        ux: ((u1 - u0) * (z2 - z0) - (u2 - u0) * (z1 - z0)) / det, uz: ((u2 - u0) * (x1 - x0) - (u1 - u0) * (x2 - x0)) / det,
        vx: ((v1 - v0) * (z2 - z0) - (v2 - v0) * (z1 - z0)) / det, vz: ((v2 - v0) * (x1 - x0) - (v1 - v0) * (x2 - x0)) / det };
      const X0 = Math.floor(Math.min(x0, x1, x2) / CEL), X1 = Math.floor(Math.max(x0, x1, x2) / CEL), Z0 = Math.floor(Math.min(z0, z1, z2) / CEL), Z1 = Math.floor(Math.max(z0, z1, z2) / CEL);
      for (let x = X0; x <= X1; x++) for (let z = Z0; z <= Z1; z++) { const s = x * 100003 + z; (vak.get(s) || vak.set(s, []).get(s)).push(dr); }
    }
  });
  let zonder = 0;
  for (let i = 0; i < nT; i++) {
    const [x, y, z, hoek, kwart, soort, variant] = T.subarray(i * 8, i * 8 + 8);
    let best = null, af = Infinity;
    for (const d of vak.get(Math.floor(x / CEL) * 100003 + Math.floor(z / CEL)) || []) {
      const s = ((x - d.x0) * (d.z2 - d.z0) - (d.x2 - d.x0) * (z - d.z0)) / d.det, t = ((d.x1 - d.x0) * (z - d.z0) - (x - d.x0) * (d.z1 - d.z0)) / d.det;
      // buiten de driehoek: de afstand in meters tot de dichtstbijzijnde rand
      const rand = s >= 0 && t >= 0 && s + t <= 1 ? 0 : Math.min(totLijn(x, z, d.x0, d.z0, d.x1, d.z1), totLijn(x, z, d.x1, d.z1, d.x2, d.z2), totLijn(x, z, d.x2, d.z2, d.x0, d.z0));
      const buiten = rand + 5 * Math.abs(d.y - y);
      if (buiten < af) { af = buiten; best = d; }
    }
    if (!best || af > 1.5) { zonder++; continue; }
    const zode = g.zoden.findIndex((q) => q.soort === soort && q.variant === variant);
    rij.set([x, y, z, hoek, best.u0 + best.ux * (x - best.x0) + best.uz * (z - best.z0), best.v0 + best.vx * (x - best.x0) + best.vz * (z - best.z0), g.zoden[zode].maat, soort === 2 ? -1 : kwart, best.ux, best.vx, best.uz, best.vz], i * 12);
    stel[best.q].push(i, zode);
  }
  if (zonder) console.warn(`gras: ${zonder} tegels zonder grond in de lichtkaart`);
  const tegel = tabel(rij), masker = tabel(g.maskers), spriet = tabel(g.spriet);
  const kleuren = g.kleur.map((c) => new THREE.Vector3(...c));
  const meshes = [], delen = [];
  grond.forEach((mesh, q) => {
    if (!stel[q].length) return;
    const m = mesh.material, uni = { ...gedeeld, uTegel: { value: tegel }, uMasker: { value: masker }, uSpriet: { value: spriet }, uGrasKleur: { value: kleuren },
      uLm: { value: m.lightMap }, uLmZon: { value: m.userData.zonKaart || m.lightMap }, uLmSchaal: { value: new THREE.Vector2(m.lightMapIntensity, m.userData.zonKaart ? m.userData.zonSchaal : 0) } };
    const n = stel[q].length / 2, opt = (hoeken) => ({ defines: { GRAS: 1, HOEKEN: hoeken, CEL: g.cel.toFixed(5) }, vlies: 0.35, glans: 0.016 });
    const nabij = maakMesh(`gras_nabij_${q}`, leeg(12), GRAS, uni, opt(12), n, false), ver = maakMesh(`gras_ver_${q}`, leeg(3), GRAS, uni, opt(3), n, false);
    meshes.push(nabij, ver);
    delen.push({ nabij, ver, lijst: stel[q] });
  });
  return {
    meshes,
    kies(camera, hoogtePx) {
      zetVlakken(camera);
      const e = camera.matrixWorld.elements, X = e[12], Y = e[13], Z = e[14], perM = hoogtePx * 0.5 * camera.projectionMatrix.elements[5];
      let dun = 1, som = 0;
      for (let ronde = 0; ronde < 3; ronde++) {
        som = 0;
        for (const { nabij, ver, lijst } of delen) {
          nabij.beeld.begin(); ver.beeld.begin();
          for (let k = 0; k < lijst.length; k += 2) {
            const i = lijst[k], o = i * 12, x = rij[o], y = rij[o + 1], z = rij[o + 2], maat = rij[o + 6], kant = rij[o + 7] < 0;
            const a = Math.hypot(x - X, y - Y, z - Z);
            if (a > (kant ? st.ver * 0.4 : st.ver) + maat || !inBeeld(x, y, z, maat * 0.75)) continue;
            const zode = g.zoden[lijst[k + 1]], d = Math.max(0.5, a - maat * 0.5);
            // breder naarmate hij verder weg staat (minstens een beeldpunt), en dan evenveel minder; verderop ook ijler
            const s = Math.max(1, (st.px * d) / (g.breedte_m * perM)), ijl = Math.min(1, st.dun / d);
            const n = Math.ceil(Math.min(zode.er, (zode.aantal / s) * ijl / dun));
            const breed = Math.max(s, Math.min(4, (zode.aantal / n) * ijl)), hoog = 1 - THREE.MathUtils.smoothstep(d, st.ver * 0.55, st.ver);
            if (n < 1 || hoog < 0.02) continue;
            const bij = d < st.omtrekM, q = bij ? nabij : ver, h = bij ? 12 : 3;
            q.beeld.voeg(zode.eerste * h, n * h, i, 0, zode.eerste, n, breed, hoog, n < zode.er ? 1 : 0, Math.min(1, Math.max(0, (d - 2) / 8)));
            som += (n * h) / 3;
          }
        }
        if (som < st.driehoeken * 1.1) break;
        dun *= som / st.driehoeken;
      }
      for (const { nabij, ver } of delen) { nabij.beeld.klaar(); ver.beeld.klaar(); }
      return Math.round(som);
    },
  };
}
