// Kijker voor het station van Nijmegen (G0228): buitenkant en hal als één ruimte, in three.js.
// Gebouwd uit de uitvoer van bouw.py -- --three (zie three/LOGBOEK_THREE.md).
//
// Licht: de zon live met schaduw (DirectionalLight), hemellicht en weerkaatst zonlicht uit Blender, elk in een
// eigen laag (lichtkaart of licht per hoekpunt), glans uit een rondom-beeld per ruimte. Licht telt op, dus de
// schuif van zonnig naar bewolkt mengt die lagen opnieuw (zetWeer).
// Vorm: grote gazen in blokjes met detailniveaus, elk beeld zo grof als het scherm toelaat (niveaus.js).
// Materiaal: herhalende detailtexturen (kleur, reliëf en ruwheid), gebakken uit de procedurele materialen.
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { KTX2Loader } from 'three/addons/loaders/KTX2Loader.js';
import { HDRLoader } from 'three/addons/loaders/HDRLoader.js';
import { MeshoptDecoder } from 'three/addons/libs/meshopt_decoder.module.js';
import { leesNiveaus, maakBlokken, zonderBundel } from './niveaus.js';
import { leesPlanten, maakPlanten } from './planten.js';
import { film } from './film/speler.js';

const $ = (id) => document.getElementById(id);
const toneel = $('toneel');
const zoek = new URLSearchParams(location.search);

// ---------------------------------------------------------------- stand: vol of licht
const aanraak = matchMedia('(pointer: coarse)').matches || navigator.maxTouchPoints > 1;
const klein = Math.min(screen.width, screen.height) < 900;
const weinig = (navigator.deviceMemory || 8) <= 4;
let licht = (aanraak && klein) || weinig;
const onthoud = { lees(k) { try { return localStorage.getItem(k); } catch { return null; } }, zet(k, v) { try { if (v) localStorage.setItem(k, v); else localStorage.removeItem(k); } catch { /* geen opslag */ } } };
if (onthoud.lees('station3-vastgelopen')) licht = true;   // de vorige keer liep de pagina vast
if (zoek.has('licht')) licht = true;
if (zoek.has('vol')) licht = false;
const STAND = licht ? 'licht' : 'vol';
// Het versienummer dat pak.mjs aan dit bestand gaf. Alles wat de kijker ophaalt krijgt het mee: anders toont een browser die
// de pagina al kende tien minuten lang een nieuwe pagina met het oude model erin.
const VERSIE = new URL(import.meta.url).searchParams.get('v');
$('stand').textContent = licht ? 'lichte stand' : 'volle stand';
$('versie').textContent = THREE.REVISION;
const TEX = licht ? 'data/tex_licht/' : 'data/tex/';
const MODEL = (zone) => `data/${zone}${licht ? '_licht' : ''}.glb`;

// ---------------------------------------------------------------- renderer
const renderer = new THREE.WebGLRenderer({ antialias: true, powerPreference: 'high-performance', stencil: false });
const maxRatio = licht ? 1.5 : 2;
renderer.setPixelRatio(Math.min(devicePixelRatio, maxRatio));
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.toneMapping = THREE.AgXToneMapping;
// De renders gebruiken AgX met de look "Medium High Contrast" (bouwlib/render.py). three.js kent alleen AgX zonder look, en
// met een lichtere kromme. Dit is de kromme van Blender 5.3 zelf, gemeten op een grijstrap en benaderd met een veelterm:
// over 3000 kleuren gemiddeld 0,006 verschil met Blender, tegen 0,041 met de kromme van three.js.
{
  const oud = 'color = agxDefaultContrastApprox( color );', stuk = THREE.ShaderChunk.tonemapping_pars_fragment;
  if (!stuk.includes(oud)) console.warn('AgX in three.js is veranderd: het contrast wijkt af van de renders');
  const c = [-483.66, 1951.6, -3170.2, 2647.9, -1211.2, 302.1, -37.382, 1.9144, -0.022679].map((v) => v.toFixed(6));
  const som = c.slice(1).reduce((t, k) => `( ${t} * color + ${k} )`, `vec3( ${c[0]} )`);
  THREE.ShaderChunk.tonemapping_pars_fragment = stuk.replace(oud, `color = clamp( ${som}, 0.0, 1.0 );`);
}
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFShadowMap;      // in r188 al zacht gefilterd (PCFSoft bestaat niet meer)
renderer.shadowMap.autoUpdate = false;
toneel.prepend(renderer.domElement);
renderer.domElement.tabIndex = 0;
renderer.domElement.setAttribute('aria-label', 'Driedimensionaal beeld van het station. Pijltjes of WASD om te lopen.');

const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(55, 1, 0.1, 3000);
camera.rotation.order = 'YXZ';

const ktx2 = new KTX2Loader().setTranscoderPath('./lib/three/examples/jsm/libs/basis/').detectSupport(renderer);
const gltfLader = new GLTFLoader().setMeshoptDecoder(MeshoptDecoder);
const hdrLader = new HDRLoader();
const pmrem = new THREE.PMREMGenerator(renderer);

// meten wat de pagina ophaalt
let opgehaald = 0;
const t0 = performance.now();
const oudFetch = window.fetch;
async function haal(url, pogingen = 4, tussenstand = null) {
  // GitHub Pages geeft soms even een 503 (bijvoorbeeld tijdens het bijwerken): dan opnieuw proberen
  for (let i = 1; ; i++) {
    try {
      const r = await oudFetch(VERSIE ? `${url}?v=${VERSIE}` : url);
      if (!r.ok) throw new Error(`${url}: ${r.status}`);
      const b = tussenstand ? await metTussenstand(r, tussenstand) : await r.arrayBuffer();
      opgehaald += b.byteLength;
      return b;
    } catch (e) {
      if (i >= pogingen) throw e;
      await new Promise((ok) => setTimeout(ok, 600 * i * i));
    }
  }
}
// het grootste bestand duurt het langst: dan is te zien dat er iets gebeurt
async function metTussenstand(r, tussenstand) {
  const groot = r.headers.get('content-encoding') ? 0 : Number(r.headers.get('content-length'));
  if (!groot || !r.body) return r.arrayBuffer();
  const b = new Uint8Array(groot), lezer = r.body.getReader();
  let n = 0;
  for (;;) {
    const { done, value } = await lezer.read();
    if (done) break;
    if (n + value.length > groot) throw new Error('bestand is langer dan opgegeven');
    b.set(value, n);
    n += value.length;
    tussenstand(n / groot);
  }
  if (n !== groot) throw new Error('bestand is niet compleet');
  return b.buffer;
}

// ---------------------------------------------------------------- gedeelde uniforms
const U = {
  uBetr: { value: 0 },
  uBetrKleur: { value: ['#3f8f43', '#c99512', '#b93b2b', '#83837f'].map((c) => new THREE.Color(c)) },
  // het weer: hoeveel van elke lichtlaag, en hoe grijs de spiegelingen
  uHemelDeel: { value: new THREE.Color(1, 1, 1) },
  uZonDeel: { value: 1 },
  uGrijs: { value: 0 },
  uGlans: { value: 1 },
};
const blokken = { foutPx: licht ? 1.5 : 1, hoogtePx: 1000, schaduwFout: 0.01, aan: zoek.get('blokken') !== 'uit', grover: { binnen: 1 } };
const ZWART = new THREE.DataTexture(new Uint8Array(4), 1, 1);
ZWART.needsUpdate = true;

// Metselwerk en bestrating steen voor steen (LEG_STENEN). Een tegel herhaalt zich om de anderhalve meter en dat zie je op
// een lange gevel. Daarom rekent de videokaart per plek uit in welke steen hij zit, en kiest hij daarvoor een willekeurige
// steen uit dezelfde tegel. In de tegel liggen de stenen recht in het raster (three_uitvoer.losse_stenen); golvende rijen,
// scheve zijden en ongelijke lengtes komen er hier bij, met de spreiding uit gebouw.toml.
// Verderop is een steen kleiner dan een pixel en zou los kiezen gaan flikkeren. Daar verschuift de tegel per plek van een
// paar meter een heel aantal stenen, en loopt het ene stuk in het andere over; de voegen blijven op hun plaats.
const stenenAan = zoek.get('stenen') !== 'uit';
const LEG_STENEN = `
  uniform vec4 uSteen;      // lengte, rijhoogte (m), 1 als de even rijen verspringen, stenen per blok van het keperverband
  uniform vec4 uTegelMaat;  // maat van de tegel (m), aantal stenen langs en omhoog
  uniform vec4 uOnrust;     // golf (m), spreiding van rijhoogte, steenlengte en verband (deel van een steen)
  uniform vec2 uScheef;     // scheve zijden (m), fijnheid van de golf (per m)
  vec2 lot(vec2 p) {        // twee toevallige getallen per steen, op elk apparaat dezelfde (pcg2d)
    uvec2 v = uvec2(ivec2(p)) * 1664525u + 1013904223u;
    v.x += v.y * 1664525u; v.y += v.x * 1664525u; v ^= v >> 16u;
    v.x += v.y * 1664525u; v.y += v.x * 1664525u; v ^= v >> 16u;
    return vec2(v >> 8u) / 16777216.0;
  }
  vec2 zacht(vec2 p) {      // vloeiende ruis rond nul, met dezelfde spreiding (0,11) als de ruis van Blender in steenwerk
    vec2 i = floor(p), f = p - i;
    f = f * f * (3.0 - 2.0 * f);
    return (mix(mix(lot(i), lot(i + vec2(1.0, 0.0)), f.x), mix(lot(i + vec2(0.0, 1.0)), lot(i + 1.0), f.x), f.y) - 0.5) * 0.52;
  }
  float half_(float rij) { return 0.5 * abs(mod(rij, 2.0) - uSteen.z); }
  vec2 losseSteen(vec2 m) {
    if (uScheef.x > 0.0) m += zacht(m * 5.0) * 1.6 * uScheef.x;
    float L = uSteen.x, H = uSteen.y;
    if (uSteen.w > 0.0) {   // keperverband: schuiven over hele blokken houdt liggende en staande stenen uit elkaar
      vec2 h = floor(m / H);
      float n2 = 2.0 * uSteen.w, q = mod(h.x - h.y, n2);
      vec2 r = lot(q < uSteen.w - 0.5 ? vec2(h.x - q, h.y) : vec2(h.x + 5000.0, h.y - (n2 - 1.0 - q)));
      float a = floor(r.x * uTegelMaat.w);
      return m + H * vec2(a + n2 * floor(r.y * uTegelMaat.z / n2), a);
    }
    if (uOnrust.x > 0.0) m.y += zacht(m * uScheef.y).x * uOnrust.x;
    if (uOnrust.y > 0.0) m.y += zacht(vec2(m.y * 0.6 / H, 11.0)).x * uOnrust.y * H;
    float rij = floor(m.y / H);
    float u = m.x / L + half_(rij) + (lot(vec2(rij, 7.0)).x - 0.5) * 2.0 * uOnrust.w;
    if (uOnrust.z > 0.0) u += zacht(vec2(u * 0.6, rij * 31.0)).x * uOnrust.z;
    float kol = floor(u);
    vec2 r = floor(lot(vec2(kol, rij)) * uTegelMaat.zw);
    return vec2((r.x + u - kol - half_(r.y)) * L, m.y + (r.y - rij) * H);
  }
  vec2 schuif(float i) {
    vec2 r = lot(vec2(i, 9137.0));
    if (uSteen.w > 0.0) { float a = floor(r.x * uTegelMaat.w); return uSteen.y * vec2(a + 2.0 * uSteen.w * floor(r.y * uTegelMaat.z / (2.0 * uSteen.w)), a); }
    return vec2(floor(r.x * uTegelMaat.z) * uSteen.x, 2.0 * floor(r.y * uTegelMaat.w * 0.5) * uSteen.y);
  }
  vec4 legStenen(out vec4 nr) {
    // vMapUv loopt in tegels, met v omlaag vanaf 1 m (zo schrijft glTF hem); m is weer de laag in meters
    vec2 dx = dFdx(vMapUv), dy = dFdy(vMapUv), maat = uTegelMaat.xy;
    vec2 m = vec2(vMapUv.x * maat.x, 1.0 - vMapUv.y * maat.y);
    vec2 px = max(abs(dx), abs(dy)) * maat / (uSteen.w > 0.0 ? vec2(uSteen.y * 2.0) : uSteen.xy);
    float dichtbij = 1.0 - smoothstep(0.4, 0.9, max(px.x, px.y));
    vec4 kleur = vec4(0.0);
    nr = vec4(0.0);
    if (dichtbij > 0.0) {
      vec2 p = losseSteen(m) / maat;
      p.y = 1.0 - p.y;
      kleur = textureGrad(map, p, dx, dy) * dichtbij;
      nr = textureGrad(normalMap, p, dx, dy) * dichtbij;
    }
    if (dichtbij < 1.0) {
      float plek = (zacht(m / 2.6).x + 0.26) * 15.0, i = floor(plek), over = smoothstep(0.25, 0.75, plek - i);
      vec2 a = (m + schuif(i)) / maat, b = (m + schuif(i + 1.0)) / maat;
      a.y = 1.0 - a.y; b.y = 1.0 - b.y;
      kleur += mix(textureGrad(map, a, dx, dy), textureGrad(map, b, dx, dy), over) * (1.0 - dichtbij);
      nr += textureGrad(normalMap, over < 0.5 ? a : b, dx, dy) * (1.0 - dichtbij);
    }
    return kleur;
  }`;
function stenenUniforms(t) {
  const s = t.stenen;
  return {
    uSteen: { value: new THREE.Vector4(s.lengte_m, s.rij_m, s.even_rijen ? 1 : 0, s.keper) },
    uTegelMaat: { value: new THREE.Vector4(...t.maat_m, ...s.stenen) },
    uOnrust: { value: new THREE.Vector4(2 * s.golf_m, 2 * s.rij_spreiding, 2 * s.lengte_spreiding, s.verband_spreiding) },
    uScheef: { value: new THREE.Vector2(2 * s.scheef_m, s.golf_schaal) },
  };
}

// lagen: het weerkaatste zonlicht staat in een eigen laag (bij licht per hoekpunt als wortel opgeslagen)
function patch(mat, { vc = false, nat = false, lagen = false, glas = false, gras = false, dof = 0, specRef = 1, stenen = null } = {}) {
  const NR = stenen ? 'nrSteen' : 'texture2D(normalMap, vNormalMapUv)';
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, U, {
      uVcSchaal: { value: mat.userData.vcSchaal || 1 }, uSpecRef: { value: specRef },
      uZonSchaal: { value: mat.userData.zonSchaal || 0 }, uZonKaart: { value: mat.userData.zonKaart || ZWART },
    }, stenen ? stenenUniforms(stenen) : {});
    mat.userData.shader = sh;
    zonderBundel(sh);
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', `#include <common>
        attribute float _betr;
        varying float vBetr;
        ${vc ? 'attribute vec4 color; varying vec3 vLicht;' : ''}
        ${vc && lagen ? 'attribute vec3 _zon; varying vec3 vZon;' : ''}`)
      .replace('#include <begin_vertex>', `#include <begin_vertex>
        vBetr = _betr;
        ${vc ? 'vLicht = color.rgb;' : ''}
        ${vc && lagen ? 'vZon = _zon * _zon;' : ''}`);
    let f = sh.fragmentShader
      .replace('#include <common>', `#include <common>
        varying float vBetr;
        uniform float uBetr;
        uniform vec3 uBetrKleur[4];
        uniform float uVcSchaal;
        uniform float uSpecRef;
        uniform vec3 uHemelDeel;
        uniform float uZonDeel;
        uniform float uGrijs;
        uniform float uZonSchaal;
        ${lagen && !vc ? 'uniform sampler2D uZonKaart;' : ''}
        ${vc ? 'varying vec3 vLicht;' : ''}
        ${vc && lagen ? 'varying vec3 vZon;' : ''}`)
      .replace('#include <normalmap_pars_fragment>', `#include <normalmap_pars_fragment>
        ${stenen ? `#if defined( USE_MAP ) && defined( USE_NORMALMAP )${LEG_STENEN}
        #endif` : ''}`)
      .replace('#include <map_fragment>', `${stenen ? `vec4 nrSteen = vec4(0.5, 0.5, 0.5, 1.0);
        #if defined( USE_MAP ) && defined( USE_NORMALMAP )
          diffuseColor *= legStenen(nrSteen);
        #endif` : '#include <map_fragment>'}
        // plassen: in de lichtkaart staat in alfa de ruwheid van de bestrating (laag = water). Nat is
        // de steen donkerder, het water vlak en spiegelend.
        float plas = 0.0;
        ${nat ? `#ifdef USE_LIGHTMAP
          plas = (1.0 - smoothstep(0.2, 0.6, texture2D(lightMap, vLightMapUv).a * 1.5)) * (1.0 - uBetr);
          diffuseColor.rgb *= mix(1.0, 0.35, plas);
        #endif` : ''}`)
      .replace('#include <roughnessmap_fragment>', `float roughnessFactor = roughness;
        #ifdef USE_NORMALMAP
          roughnessFactor *= mix(${NR}.b * 1.6, 1.0, uBetr);
        #endif
        ${dof ? `roughnessFactor = mix(roughnessFactor, 1.0, ${dof.toFixed(3)});` : ''}
        roughnessFactor = mix(roughnessFactor, 0.02, plas);
        roughnessFactor = clamp(roughnessFactor, 0.02, 1.0);`)
      .replace('#include <normal_fragment_maps>', `#ifdef USE_NORMALMAP_TANGENTSPACE
          vec2 nxy = ${NR}.xy * 2.0 - 1.0;
          vec3 mapN = vec3(nxy * normalScale * (1.0 - uBetr) * (1.0 - plas), sqrt(saturate(1.0 - dot(nxy, nxy))));
          normal = normalize(tbn * mapN);
        #endif`)
      .replace('#include <lights_physical_fragment>', `#include <lights_physical_fragment>
        ${gras ? `// Sprieten staan overeind en kaatsen niet als een vlak: geen veeg licht onder een schuine hoek tegen de zon in.
        material.specularColor *= 0.15; material.specularColorBlended *= 0.15; material.specularF90 = 0.02;` : ''}
        ${dof ? `// Verweerd vernis glanst nauwelijks: zoals in web/volledig/shaders.js.
        material.specularColor *= ${(1 - 0.85 * dof).toFixed(3)}; material.specularColorBlended *= ${(1 - 0.85 * dof).toFixed(3)}; material.specularF90 = ${(1 - 0.98 * dof).toFixed(3)};` : ''}`)
      .replace('#include <lights_fragment_maps>', `
        vec3 vanHemel = vec3(0.0), vanZon = vec3(0.0);
        #ifdef USE_LIGHTMAP
          vanHemel = texture2D(lightMap, vLightMapUv).rgb * lightMapIntensity;
          ${lagen && !vc ? 'vanZon = texture2D(uZonKaart, vLightMapUv).rgb * uZonSchaal;' : ''}
        #endif
        ${vc ? 'vanHemel = vLicht * uVcSchaal;' : ''}
        ${vc && lagen ? 'vanZon = vZon * uZonSchaal;' : ''}
        vec3 gebakken = vanHemel * uHemelDeel + vanZon * uZonDeel;
        #if defined( RE_IndirectDiffuse )
          irradiance += gebakken;
        #endif
        #if defined( USE_ENVMAP ) && defined( RE_IndirectSpecular )
          // glans uit het rondom-beeld, gedempt waar weinig hemel komt (hoeken, onder lijsten, binnen)
          const vec3 helder = vec3(0.2126, 0.7152, 0.0722);
          float zonnig = dot(vanHemel + vanZon, helder);
          float afscherming = clamp(zonnig / uSpecRef, 0.0, 1.0);
          afscherming = max(afscherming, plas);      // in een plas is het water licht, niet de natte steen
          // Het rondom-beeld hoort bij zonnig weer. Bij bewolking wordt het grijzer, en zoveel donkerder als het
          // gebakken licht op deze plek donkerder wordt.
          vec3 spiegel = getIBLRadiance( geometryViewDir, geometryNormal, material.roughness );
          spiegel = mix(spiegel, vec3(dot(spiegel, helder)), uGrijs * 0.85);
          radiance += spiegel * afscherming * dot(gebakken, helder) / max(zonnig, 1e-5);
        #endif`);
    // Betrouwbaarheid: de klasse als vlakke kleur, alleen zacht gearceerd naar de kijkhoek, en los van de
    // belichting (binnen staat die ruim vier stops hoger), zodat de kleuren binnen en buiten gelijk zijn.
    f = f.replace('#include <opaque_fragment>', `{
        int bj = int(clamp(vBetr + 0.5, 0.0, 3.0));
        vec3 bc = bj == 0 ? uBetrKleur[0] : bj == 1 ? uBetrKleur[1] : bj == 2 ? uBetrKleur[2] : uBetrKleur[3];
        float arcering = 0.45 + 0.55 * abs(dot(normal, normalize(vViewPosition)));
        outgoingLight = mix(outgoingLight, bc * arcering * 0.9 / toneMappingExposure, uBetr);
      }
      #include <opaque_fragment>`);
    sh.fragmentShader = f;
  };
  mat.customProgramCacheKey = () => `st-${vc}-${nat}-${lagen}-${glas}-${gras}-${!!stenen}-${dof}`;
}

function glasPatch(mat, { lood = false }) {
  // Glas: recht van voren bijna doorzichtig, onder een schuine hoek spiegelend. De spiegeling wordt niet met
  // de doorzichtigheid gedempt (voorvermenigvuldigde alfa).
  mat.transparent = true;
  mat.premultipliedAlpha = true;
  mat.blending = THREE.CustomBlending;
  mat.blendSrc = THREE.OneFactor;
  mat.blendDst = THREE.OneMinusSrcAlphaFactor;
  mat.depthWrite = false;
  mat.onBeforeCompile = (sh) => {
    Object.assign(sh.uniforms, U);
    sh.fragmentShader = 'uniform float uGlans;\n' + sh.fragmentShader
      .replace('#include <map_fragment>', `#ifdef USE_MAP
          vec4 pat = texture2D(map, vMapUv);
          float lood = 1.0 - smoothstep(0.08, 0.2, dot(pat.rgb, vec3(0.333)));
          diffuseColor.rgb *= mix(pat.rgb * 1.1, vec3(0.06), lood);
          diffuseColor.a = mix(diffuseColor.a, 1.0, lood);
        #endif`)
      .replace('#include <opaque_fragment>', `
        float fr = pow(1.0 - saturate(dot(normal, normalize(vViewPosition))), 5.0);
        float a = diffuseColor.a + (1.0 - diffuseColor.a) * fr * 0.0;
        gl_FragColor = vec4(totalDiffuse * a + totalSpecular * uGlans, a);`);
  };
  mat.customProgramCacheKey = () => `glas-${lood}`;
}

// ---------------------------------------------------------------- de lucht
// De rondom-beelden komen uit een panoramacamera in Blender die naar +Y kijkt (in three: -Z); three.js
// verwacht het midden van zo'n beeld in +X. Een kwartslag om de verticale as zet dat recht.
const DRAAI = new THREE.Euler(0, Math.PI / 2, 0);
// De lucht als koepel met een eigen shader: werkt ook met een gecomprimeerde textuur (KTX2).
const koepel = new THREE.Mesh(new THREE.SphereGeometry(1000, 48, 24), new THREE.ShaderMaterial({
  uniforms: { uHemel: { value: null }, uSchaal: { value: 1 }, uGrijs: U.uGrijs, uDeel: { value: 1 }, uTop: { value: 1 }, uGemiddeld: { value: 1 } },
  vertexShader: `varying vec3 vRichting;
    void main() {
      vRichting = position;
      gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0);
      gl_Position.z = gl_Position.w;
    }`,
  fragmentShader: `uniform sampler2D uHemel; uniform float uSchaal, uGrijs, uDeel, uTop, uGemiddeld; varying vec3 vRichting;
    void main() {
      vec3 d = normalize(vRichting);
      vec3 b = vec3(-d.z, d.y, d.x);
      vec2 uv = vec2(atan(b.z, b.x) * 0.15915494 + 0.5, 0.5 - asin(clamp(b.y, -1.0, 1.0)) * 0.31830989);
      vec3 lucht = texture2DLodEXT(uHemel, uv, 0.0).rgb * uSchaal;
      // Bewolkt: de verdeling van een geheel bewolkte hemel (CIE: bovenin drie keer zo helder als aan de
      // horizon), met een zwakke tekening uit de wolken van het hemelbeeld.
      float tekening = clamp(pow(max(dot(lucht, vec3(0.2126, 0.7152, 0.0722)) / uGemiddeld, 1e-4), 0.25), 0.75, 1.2);
      vec3 grijs = vec3(0.97, 1.0, 1.05) * uTop * (1.0 + 2.0 * max(d.y, 0.0)) / 3.0 * tekening;
      gl_FragColor = vec4(mix(lucht * uDeel, grijs, uGrijs), 1.0);
      #include <tonemapping_fragment>
      #include <colorspace_fragment>
    }`,
  side: THREE.BackSide, depthWrite: false, toneMapped: true,
}));
koepel.renderOrder = -1;
koepel.frustumCulled = false;
koepel.onBeforeRender = (r, s, cam) => { koepel.position.copy(cam.position); koepel.updateMatrixWorld(); };

// ---------------------------------------------------------------- laden
let manifest;
const omgeving = {};
const zones = { buiten: new THREE.Group(), binnen: new THREE.Group() };
scene.add(zones.buiten, zones.binnen);
const loopbaar = [];         // meshes met lichtkaart: voor tikken en botsen
const materialenPerGroep = {};
let geladen = 0, teLaden = 1;

function voortgang(tekst) {
  $('ladentekst').textContent = tekst;
  $('ladenbalk').style.width = `${Math.round((geladen / Math.max(1, teLaden)) * 100)}%`;
  $('bezig').textContent = tekst;
}

async function ladeKtx2(bestand) {
  const buf = await haal(TEX + bestand.replace(/\.png$/, '.ktx2'));
  return new Promise((ok, mis) => ktx2.parse(buf, ok, mis));
}

async function ladeHdr(bestand) {
  const buf = await haal('data/' + bestand);
  const t = hdrLader.parse(buf);
  const tex = new THREE.DataTexture(t.data, t.width, t.height, THREE.RGBAFormat, t.type);
  tex.colorSpace = THREE.LinearSRGBColorSpace;
  tex.mapping = THREE.EquirectangularReflectionMapping;
  tex.flipY = true;
  tex.minFilter = THREE.LinearFilter;
  tex.magFilter = THREE.LinearFilter;
  tex.needsUpdate = true;
  return tex;
}

const tegelCache = {};
function tegel(matNaam) {
  const m = manifest.materialen[matNaam];
  if (!m || !m.tegel) return null;
  // materialen met dezelfde tegel (de torenspitsen delen die van lei_spits) laden hem één keer
  const sleutel = [m.tegel.kleur, m.tegel.nr, m.tegel.coord, m.tegel.maat_m].join('|');
  if (!tegelCache[sleutel]) {
    tegelCache[sleutel] = Promise.all([ladeKtx2(m.tegel.kleur), ladeKtx2(m.tegel.nr)]).then(([k, nr]) => {
      for (const t of [k, nr]) {
        t.wrapS = t.wrapT = m.tegel.coord === 'lm' ? THREE.ClampToEdgeWrapping : THREE.RepeatWrapping;
        t.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy());
        if (m.tegel.maat_m) t.repeat.set(1 / m.tegel.maat_m[0], 1 / m.tegel.maat_m[1]);
        if (m.tegel.coord === 'lm') t.channel = 1;
      }
      k.colorSpace = THREE.SRGBColorSpace;
      nr.colorSpace = THREE.NoColorSpace;
      return { k, nr };
    });
  }
  return tegelCache[sleutel];
}

function maakMateriaal(naam, info, zone) {
  const m = manifest.materialen[info.mat] || { kleur: [0.5, 0.5, 0.5], ruw: 0.6, metaal: 0 };
  // de bestrating spiegelt in de plassen het plein met het station; de rest buiten alleen lucht en plein
  const plas = zone === 'buiten' && ['kassei', 'trottoir'].includes(info.mat) && omgeving.plein;
  const env = zone === 'binnen' ? omgeving.binnen : plas ? omgeving.plein : omgeving.buiten;
  if (info.soort === 'glas') {
    const lood = ['glas_lood', 'matglas'].includes(info.mat);
    const kap = info.mat === 'kapglas';
    const mat = new THREE.MeshStandardMaterial({
      color: new THREE.Color(0.8, 0.84, 0.82), roughness: kap ? 0.35 : 0.05, metalness: 0, envMap: env, envMapRotation: DRAAI, opacity: kap ? 0.55 : 0.1, side: THREE.DoubleSide,
    });
    // Helder glas in de hal (loketten, tochtportaal): het stof erop mag niet zo zwaar tellen als buiten, anders wordt
    // de ruit een grijs vlak. De kijker staat binnen ruim vijf stops lichter.
    if (zone === 'binnen' && !lood && info.mat !== 'uurglas') { mat.color.multiplyScalar(0.2); mat.opacity = 0.06; }
    if (info.mat === 'uurglas') { mat.emissive = new THREE.Color(0.93, 0.91, 0.81); mat.emissiveIntensity = 2.1; mat.opacity = 0.9; daglichtGlas.push(mat); }
    glasPatch(mat, { lood });
    if (lood && omgeving.patroon) { mat.map = omgeving.patroon; }
    return mat;
  }
  // Een deur is aan de buitenkant donkerder en doffer dan zijn tegel, aan de kant van de hal niet (zie [kleuren.deur] in gebouw.toml).
  const verweerd = zone === 'buiten' ? { tint: m.tint ?? 1, dof: m.dof ?? 0 } : { tint: 1, dof: 0 };
  const kleur = new THREE.Color().fromArray(m.kleur).multiplyScalar(verweerd.tint / (m.tint ?? 1));      // tot de textuur er is: de gemiddelde kleur
  const mat = new THREE.MeshStandardMaterial({
    color: kleur, roughness: m.ruw ?? 0.6, metalness: m.metaal ?? 0, envMap: env, envMapRotation: DRAAI,
  });
  mat.userData.tint = verweerd.tint;
  if (m.gloed && (m.gloed[0] + m.gloed[1] + m.gloed[2]) > 0) {
    mat.emissive = new THREE.Color().fromArray(m.gloed);
    mat.emissiveIntensity = 1;
  }
  mat.userData.vcSchaal = info.vc ? info.vc.schaal : 1;
  mat.userData.zonSchaal = info.vc ? info.vc.zon : info.lm?.zon?.schaal;
  // spiegelingen dempen naar het gebakken licht: buiten bij hemellicht van een open vlak, binnen veel lager
  const specRef = zone === 'binnen' ? 0.06 : 0.5;
  patch(mat, { vc: info.soort === 'vc', gras: ['gras', 'noord_gras'].includes(info.mat), dof: verweerd.dof, nat: !!info.lm_ruw, lagen: !!mat.userData.zonSchaal, specRef, stenen: stenenAan && m.tegel?.stenen ? m.tegel : null });
  return mat;
}

// De film toont hoe ver het laden is. De delen volgen het aantal bytes: omgeving 8%, dan per zone het model, het licht en de
// materialen (begin en aandeel); de laatste 2% is het klaarzetten.
const DEEL = { buiten: { model: [.08, .46], licht: [.54, .07], tegels: [.61, .08] }, binnen: { model: [.69, .18], licht: [.87, .07], tegels: [.94, .04] } };
const meld = (zone, wat, d) => film.voortgang(DEEL[zone][wat][0] + DEEL[zone][wat][1] * d);

async function ladeZone(zone) {
  const [gltf, niveaus] = await Promise.all([
    haal(MODEL(zone), 4, (d) => meld(zone, 'model', d)).then((b) => new Promise((ok, mis) => gltfLader.parse(b, './', ok, mis))),
    haal(MODEL(zone).replace('.glb', '.niveaus.bin')).then(leesNiveaus),
  ]);
  geladen++;
  const meshes = [];
  gltf.scene.traverse((o) => { if (o.isMesh) meshes.push(o); });
  // lichtkaarten eerst: dan staat het gebouw er al in zijn licht, nog zonder fijne textuur
  const lms = [];
  for (const mesh of meshes) {
    const naam = mesh.name.replace(/_\d+$/, '').replace(/\.\d+$/, '');
    const info = manifest.groepen[naam] || manifest.groepen[mesh.parent?.name] || manifest.groepen[mesh.geometry.name];
    if (!info) { console.warn('geen groep voor', mesh.name); continue; }
    const mat = maakMateriaal(naam, info, zone);
    mesh.material = mat;
    mesh.userData.groep = naam;
    mesh.userData.info = info;
    mesh.matrixAutoUpdate = false;
    mesh.updateMatrix();
    if (info.soort === 'glas') mesh.receiveShadow = zone === 'binnen';     // geen zon op een ruit achter een muur
    if (info.soort !== 'glas') {
      mesh.castShadow = true;
      mesh.receiveShadow = true;
      // Beide zijden in de schaduwkaart: daken en gewelven zijn enkele vlakken, en three.js tekent anders
      // alleen de achterkant. Dan valt de zon door het dak en geeft lichte lijntjes langs ribben en bogen.
      mat.shadowSide = THREE.DoubleSide;
    }
    if (naam === 'buiten_lei_lm') {
      // De binnenkant van het leien dak, donker als een zolder. Zonder die kant zie je door een kier tussen gewelf en
      // muur de lucht in plaats van de kap.
      const rug = new THREE.Mesh(mesh.geometry, new THREE.MeshBasicMaterial({ color: 0x000000, side: THREE.BackSide }));
      rug.matrixAutoUpdate = false;
      rug.matrix.copy(mesh.matrix);
      mesh.parent.add(rug);
    }
    const d = niveaus.get(naam);
    if (d) maakBlokken(mesh, d, blokken, zone);
    if (info.lm) {
      const kaart = (bestand) => ladeKtx2(bestand).catch((e) => { console.warn('lichtkaart niet geladen:', bestand, e.message); return null; });
      lms.push(Promise.all([kaart(info.lm.bestand), info.lm.zon ? kaart(info.lm.zon.bestand) : null]).then(([t, tz]) => {
        if (tz) { tz.colorSpace = THREE.SRGBColorSpace; tz.anisotropy = Math.min(4, renderer.capabilities.getMaxAnisotropy()); mat.userData.zonKaart = tz; }
        if (!t) { mat.lightMapIntensity = 0; return; }
        t.channel = 1;
        t.colorSpace = THREE.SRGBColorSpace;
        // het plein zie je onder een schuine hoek: zonder anisotrope filtering vervagen de plassen
        t.anisotropy = Math.min(info.lm_ruw ? 16 : 4, renderer.capabilities.getMaxAnisotropy());
        mat.lightMap = t;
        mat.lightMapIntensity = info.lm.schaal;
        mat.needsUpdate = true;
      }));
    }
    materialenPerGroep[naam] = mat;
    if (info.wijzer) wijzers.push({ mesh, ...info.wijzer, basis: mesh.matrix.clone() });
    if (info.soort === 'lm') loopbaar.push(mesh);
  }
  teLaden += lms.length;
  let licht1 = 0;
  for (const p of lms) p.then(() => { geladen++; voortgang(zone === 'buiten' ? 'Gevels en licht' : 'De hal'); meld(zone, 'licht', ++licht1 / lms.length); });
  await Promise.all(lms);
  zones[zone].add(gltf.scene);
  gltf.scene.updateMatrixWorld(true);
  bouwVloer(meshes.filter((m) => m.userData.info?.soort === 'lm'));
  vraagBeeld();
  return meshes;
}

async function ladeTegels(meshes, zone) {
  const nodig = new Set(meshes.map((m) => m.userData.info?.mat).filter((m) => manifest.materialen[m]?.tegel));
  teLaden += nodig.size;
  let tegels1 = 0;
  await Promise.all([...nodig].map(async (matNaam) => {
    let t;
    try { t = await tegel(matNaam); } catch (e) { console.warn('textuur niet geladen, gemiddelde kleur blijft:', matNaam, e.message); geladen++; return; }
    geladen++;
    voortgang('Baksteen, steen en hout');
    meld(zone, 'tegels', ++tegels1 / nodig.size);
    for (const mesh of meshes) {
      if (mesh.userData.info?.mat !== matNaam) continue;
      const mat = mesh.material;
      mat.map = t.k;
      mat.normalMap = t.nr;
      mat.normalScale.set(1, -1);
      mat.color.setScalar(mat.userData.tint);
      mat.needsUpdate = true;
    }
    vraagBeeld();
  }));
}

// ---------------------------------------------------------------- bomen, struiken en gras
// Tot de echte planten er zijn (of als het laden mislukt) staat de lichte beplanting er. Daarna gaat die uit beeld;
// voor de botsingen en in het gebakken licht blijft hij meedoen.
let planten = null;
async function ladePlanten(meshes) {
  if (zoek.get('planten') === 'uit') return;
  voortgang('Bomen en gras');
  let d;
  try { d = leesPlanten(await haal(`data/planten${licht ? '_licht' : ''}.bin`)); } catch (e) { console.warn('geen planten, de lichte beplanting blijft:', e.message); return; }
  const grond = meshes.filter((m) => ['gras', 'noord_gras'].includes(m.userData.info?.mat) && m.userData.info.soort === 'lm' && m.material.lightMap);
  const p = await maakPlanten({ d, licht, U, manifest, grond, textuur: (naam) => ladeKtx2(`${naam}.png`) });
  for (const m of meshes) {
    const mat = m.userData.info?.mat;
    if (p.verberg.has(mat)) m.visible = false;
    if (mat === 'stam') zonderStammen(m, p.stamplekken);
  }
  scene.add(p.groep);
  planten = p;
  renderer.shadowMap.needsUpdate = true;
  vraagBeeld();
}
// De stammen van de lichte bomen zitten in één gaas met de palen van het plantsoen: alleen de stammen eruit.
function zonderStammen(mesh, plekken) {
  const p = mesh.geometry.attributes.position, idx = mesh.geometry.index, houd = [], v = new THREE.Vector3();
  for (let i = 0; i < idx.count; i += 3) {
    let stam = false;
    v.set(0, 0, 0);
    for (let k = 0; k < 3; k++) v.add(new THREE.Vector3().fromBufferAttribute(p, idx.getX(i + k)));
    v.multiplyScalar(1 / 3).applyMatrix4(mesh.matrixWorld);
    for (const [x, z, h] of plekken) if (Math.hypot(v.x - x, v.z - z) < 0.028 * h * 1.15 + 0.04) { stam = true; break; }
    if (!stam) houd.push(idx.getX(i), idx.getX(i + 1), idx.getX(i + 2));
  }
  mesh.geometry.setIndex(houd);
}

// ---------------------------------------------------------------- zon en schaduw
const zon = new THREE.DirectionalLight(0xffffff, 1);
zon.castShadow = true;
zon.shadow.mapSize.set(licht ? 2048 : 4096, licht ? 2048 : 4096);
zon.shadow.bias = -0.0004;
zon.shadow.normalBias = 0.04;
scene.add(zon, zon.target);
let schaduwMidden = new THREE.Vector3(1e9, 0, 0);
let schaduwMaat = 0;

function pasSchaduwAan(force = false) {
  // De schaduw volgt de kijker: binnen een vak van 44 m (scherp), buiten 150 m. Alleen opnieuw
  // tekenen als de kijker ver genoeg is verplaatst of het vak van maat verandert.
  const binnen = isBinnen(camera.position);
  const maat = binnen ? 44 : 150;
  const vooruit = new THREE.Vector3(0, 0, -1).applyQuaternion(camera.quaternion).setY(0).normalize();
  const midden = camera.position.clone().addScaledVector(vooruit, binnen ? 6 : maat * 0.3);
  midden.y = binnen ? manifest.hal_three.min[1] + 6 : 6;
  if (!force && maat === schaduwMaat && midden.distanceTo(schaduwMidden) < maat * 0.18) return;
  schaduwMidden.copy(midden);
  schaduwMaat = maat;
  const r = new THREE.Vector3().fromArray(manifest.zon.richting).normalize();
  zon.position.copy(midden).addScaledVector(r, 300);
  zon.target.position.copy(midden);
  zon.target.updateMatrixWorld();
  const c = zon.shadow.camera;
  c.left = -maat / 2; c.right = maat / 2; c.top = maat / 2; c.bottom = -maat / 2;
  c.near = 200; c.far = 420;
  c.updateProjectionMatrix();
  // in de schaduwkaart mag een blokje zoveel afwijken als een texel groot is (buiten iets minder dan de texel)
  blokken.schaduwFout = Math.min(0.025, maat / zon.shadow.mapSize.x);
  // en de grond moet een texel hoger meten, anders valt zijn eigen schaduw er in strepen overheen (telefoon: 7 cm per texel)
  zon.shadow.normalBias = Math.max(0.04, 1.1 * maat / zon.shadow.mapSize.x);
  renderer.shadowMap.needsUpdate = true;
}

// ---------------------------------------------------------------- het weer
// w = 0: de zonnige ochtend van de renders, 1: geheel bewolkt. Hoeveel licht zon en hemel dan geven volgt uit de
// daglichtformules van de IES voor een heldere, half bewolkte en bewolkte lucht, bij de zonshoogte van het model:
// hemel op een liggend vlak = a + b * sin(h)^c klx, zon = 127,5 * exp(-d / sin(h)) klx.
// Benadering: de gebakken hemel is die van een heldere ochtend. Bij bewolking krijgt hij de goede hoeveelheid en
// kleur, maar niet de andere verdeling over de lucht. De zon zelf blijft staan waar hij staat.
const HELDER = new THREE.Vector3(0.2126, 0.7152, 0.0722);
let weer = THREE.MathUtils.clamp(Number(zoek.get('weer')) || 0, 0, 1);
let weerStops = { buiten: 0, binnen: 0 };
function zetWeer(w) {
  weer = w;
  const h = new THREE.Vector3().fromArray(manifest.hemel_vlak || [1.09, 1.49, 2.22]);
  const sin = new THREE.Vector3().fromArray(manifest.zon.richting).normalize().y;
  const hemel = [0.8 + 15.5 * Math.sqrt(sin), 0.3 + 45 * sin, 0.3 + 21 * sin];
  const direct = [Math.exp(-0.21 / sin), Math.exp(-0.8 / sin)];
  // door de drie toestanden: helder (w = 0), half bewolkt (0,5) en bewolkt (1)
  const half = hemel[1] / hemel[0], vol = hemel[2] / hemel[0];
  const deel = 1 + (4 * half - vol - 3) * w + (2 * vol + 2 - 4 * half) * w * w;
  const zonDeel = w >= 1 ? 0 : Math.pow(1 - w, Math.log(direct[1] / direct[0]) / Math.log(0.5));
  const grijs = THREE.MathUtils.smoothstep(w, 0, 1);
  const E0 = h.dot(HELDER), E = E0 * deel;
  const tint = [0.97, 1.0, 1.05].map((t, k) => THREE.MathUtils.lerp(deel, (E * t) / h.getComponent(k), grijs));
  U.uHemelDeel.value.setRGB(...tint);
  U.uZonDeel.value = zonDeel;
  U.uGrijs.value = grijs;
  U.uGlans.value = deel;
  const k = koepel.material.uniforms;
  k.uDeel.value = deel;
  k.uTop.value = (9 * E) / (7 * Math.PI);
  k.uGemiddeld.value = E0 / Math.PI;
  zon.intensity = manifest.zon.sterkte * zonDeel;
  zon.shadow.radius = 1 + 3 * w;                       // door de sluier heen wordt de schaduw zachter
  for (const m of daglichtGlas) m.emissiveIntensity = 2.1 * (deel * E0 + zonDeel) / (E0 + 1);
  // het oog went voor het grootste deel aan het donkerder weer, maar niet helemaal
  const zonVlak = new THREE.Vector3().fromArray(manifest.zon.kleur).dot(HELDER) * manifest.zon.sterkte * sin;
  const WENNEN = 0.7;
  weerStops.buiten = WENNEN * Math.log2((E0 + zonVlak) / (E + zonVlak * zonDeel));
  const l = manifest.licht_lagen?.binnen;
  weerStops.binnen = l ? WENNEN * Math.log2((l.hemel + l.zon) / (l.hemel * deel + l.zon * zonDeel)) : weerStops.buiten;
  vraagBeeld();
}
const daglichtGlas = [];
$('weer').value = String(Math.round(weer * 100));
$('weer').addEventListener('input', (e) => zetWeer(Number(e.target.value) / 100));

// ---------------------------------------------------------------- binnen of buiten
function isBinnen(p) {
  const h = manifest.hal_three;
  return p.x > h.min[0] && p.x < h.max[0] && p.y > h.min[1] && p.y < h.max[1] && p.z > Math.min(h.min[2], h.max[2]) && p.z < Math.max(h.min[2], h.max[2]);
}
// Waar de hal aan de pleinkant begint, per halve meter afgelezen uit de tegelvloer: het middendeel springt bijna drie meter
// naar voren. d: de hoeken van een driehoek van de vloer.
const halVoor = new Map();
function meetHalVoor(d) {
  for (let i = Math.floor(Math.min(d[0], d[3], d[6]) * 2); i <= Math.max(d[0], d[3], d[6]) * 2; i++) {
    for (const [p, q] of [[0, 3], [3, 6], [6, 0]]) {
      const deel = (i / 2 + 0.25 - d[p]) / (d[q] - d[p]);
      if (deel >= 0 && deel <= 1) halVoor.set(i, Math.max(halVoor.get(i) ?? -Infinity, d[p + 2] + deel * (d[q + 2] - d[p + 2])));
    }
  }
}
// hoe ver je binnen bent (0 buiten, 1 midden in de hal), voor de belichting: het oog went in een paar tellen
function binnenheid(p, yaw) {
  const h = manifest.hal_three;
  if (!(p.x > h.min[0] && p.x < h.max[0] && p.y < h.max[1])) return 0;
  const achter = Math.min(h.min[2], h.max[2]), portaal = Math.max(h.min[2], h.max[2]), voor = halVoor.get(Math.floor(p.x * 2)) ?? portaal - 3.2;
  const aan = (z, binnen, buiten) => 1 - THREE.MathUtils.smoothstep(z, binnen, buiten);
  const perron = 1 - aan(p.z, achter - 1.5, achter + 3.0);
  // Door de hoofdingang loopt de overgang door het diepe portaal.
  if (voor > portaal - 3.3) return Math.min(perron, aan(p.z, portaal - 3.0, portaal + 1.5));
  // Bij de zijdeuren pas op de laatste anderhalve meter voor de drempel: die staan open, en met de belichting van de hal is
  // alles buiten wit. Kijk je naar het gebouw, dan begint hij iets eerder, anders is de hal vanuit de deuropening zwart, en
  // komt er onder de luifel al een derde bij: de gevel ligt daar diep in de schaduw. In de hal zelf is het overal licht.
  const naarGevel = Math.max(0, Math.cos(yaw));
  return Math.min(perron, Math.max(aan(p.z, voor - 0.3 + 1.2 * naarGevel, voor + 1.5 + 1.2 * naarGevel), 0.3 * naarGevel * aan(p.z, portaal - 2.0, portaal + 1.5)));
}

// Onder de perronkap is het een paar stops donkerder dan op het plein: een dichte kap met alleen een lichtband.
// Geeft 0 (open lucht) tot 1 (onder de kap), met een zachte overgang naar de open kanten.
function kapheid(p) {
  const k = manifest.kap_three;
  if (!k || p.y > k.max[1]) return 0;
  const zacht = (v, lo, hi, r) => THREE.MathUtils.smoothstep(v, lo - r, lo + r) * (1 - THREE.MathUtils.smoothstep(v, hi - r, hi + r));
  return zacht(p.x, k.min[0], k.max[0], 4) * zacht(p.z, k.min[2], k.max[2], 3);
}

// ---------------------------------------------------------------- de vloer: waar je kunt staan
// Alle vlakken die omhoog kijken, in een raster van 2 m: de hoogte onder een punt is snel te vinden.
const vloer = { cel: 2, vakken: new Map() };
// Ook de muren tot kniehoogte staan in zo'n raster: een stap toetst alleen de vlakken in de buurt en niet alle
// 200.000 driehoeken van het model (dat kostte in de hal 20 tot 35 ms per beeld).
const muren = { cel: 2, hoog: 3, vakken: new Map(), drie: new Float32Array(0) };
function bouwVloer(meshes) {
  const a = new THREE.Vector3(), b = new THREE.Vector3(), c = new THREE.Vector3(), n = new THREE.Vector3();
  const wand = [];
  for (const mesh of meshes) {
    const g = mesh.geometry, pos = g.attributes.position, idx = g.index;
    const vast = !doorloop.has(mesh.userData.info?.mat);
    const tel = idx ? idx.count : pos.count;
    for (let i = 0; i < tel; i += 3) {
      const ia = idx ? idx.getX(i) : i, ib = idx ? idx.getX(i + 1) : i + 1, ic = idx ? idx.getX(i + 2) : i + 2;
      a.fromBufferAttribute(pos, ia).applyMatrix4(mesh.matrixWorld);
      b.fromBufferAttribute(pos, ib).applyMatrix4(mesh.matrixWorld);
      c.fromBufferAttribute(pos, ic).applyMatrix4(mesh.matrixWorld);
      n.subVectors(b, a).cross(c.clone().sub(a));
      const opp = n.length();
      if (opp < 1e-6) continue;
      if (n.y / opp < 0.75) {
        if (vast && n.y / opp > -0.75 && Math.min(a.y, b.y, c.y) < muren.hoog && Math.max(a.y, b.y, c.y) > -1) wand.push(a.x, a.y, a.z, b.x, b.y, b.z, c.x, c.y, c.z);
        continue;
      }
      const tri = [a.x, a.y, a.z, b.x, b.y, b.z, c.x, c.y, c.z];
      if (mesh.userData.info?.mat === 'tegel') meetHalVoor(tri);
      const x0 = Math.floor(Math.min(a.x, b.x, c.x) / vloer.cel), x1 = Math.floor(Math.max(a.x, b.x, c.x) / vloer.cel);
      const z0 = Math.floor(Math.min(a.z, b.z, c.z) / vloer.cel), z1 = Math.floor(Math.max(a.z, b.z, c.z) / vloer.cel);
      if ((x1 - x0 + 1) * (z1 - z0 + 1) > 40000) continue;
      for (let x = x0; x <= x1; x++) for (let z = z0; z <= z1; z++) {
        const k = x * 100003 + z;
        if (!vloer.vakken.has(k)) vloer.vakken.set(k, []);
        vloer.vakken.get(k).push(tri);
      }
    }
  }
  bouwMuren(wand);
}
function bouwMuren(wand) {
  const van = muren.drie.length / 9, drie = new Float32Array(muren.drie.length + wand.length);
  drie.set(muren.drie);
  drie.set(wand, muren.drie.length);
  muren.drie = drie;
  for (let i = van; i < drie.length / 9; i++) {
    const o = i * 9, deel = (v) => Math.floor(v / muren.cel);
    const x0 = deel(Math.min(drie[o], drie[o + 3], drie[o + 6])), x1 = deel(Math.max(drie[o], drie[o + 3], drie[o + 6]));
    const z0 = deel(Math.min(drie[o + 2], drie[o + 5], drie[o + 8])), z1 = deel(Math.max(drie[o + 2], drie[o + 5], drie[o + 8]));
    for (let x = x0; x <= x1; x++) for (let z = z0; z <= z1; z++) {
      const k = x * 100003 + z;
      if (!muren.vakken.has(k)) muren.vakken.set(k, []);
      muren.vakken.get(k).push(i);
    }
  }
}
// Afstand tot de eerste muur vanaf o in de (vlakke) richting r, of Infinity. Alleen de voorkant telt, zodat je
// nooit vast komt te zitten in een muur.
function muurAfstand(o, r, ver) {
  const gezien = new Set(), d = muren.drie;
  let beste = Infinity;
  for (let t = 0; ; t += 0.25) {
    const s = Math.min(t, ver), k = Math.floor((o.x + r.x * s) / muren.cel) * 100003 + Math.floor((o.z + r.z * s) / muren.cel);
    if (!gezien.has(k)) {
      gezien.add(k);
      for (const i of muren.vakken.get(k) || []) {
        // Moller-Trumbore met r.y = 0
        const q = i * 9, ax = d[q], ay = d[q + 1], az = d[q + 2];
        const e1x = d[q + 3] - ax, e1y = d[q + 4] - ay, e1z = d[q + 5] - az, e2x = d[q + 6] - ax, e2y = d[q + 7] - ay, e2z = d[q + 8] - az;
        const px = -r.z * e2y, py = r.z * e2x - r.x * e2z, pz = r.x * e2y;
        const det = e1x * px + e1y * py + e1z * pz;
        if (det < 1e-9) continue;
        const sx = o.x - ax, sy = o.y - ay, sz = o.z - az, u = (sx * px + sy * py + sz * pz) / det;
        if (u < 0 || u > 1) continue;
        const qx = sy * e1z - sz * e1y, qy = sz * e1x - sx * e1z, qz = sx * e1y - sy * e1x, w = (r.x * qx + r.z * qz) / det;
        if (w < 0 || u + w > 1) continue;
        const a = (e2x * qx + e2y * qy + e2z * qz) / det;
        if (a >= 0 && a <= ver && a < beste) beste = a;
      }
    }
    if (t >= ver || beste <= t - muren.cel) break;
  }
  return beste;
}
function hoogteOnder(x, z, tot) {
  const k = Math.floor(x / vloer.cel) * 100003 + Math.floor(z / vloer.cel);
  const lijst = vloer.vakken.get(k);
  let beste = -Infinity;
  if (!lijst) return beste;
  for (const t of lijst) {
    // barycentrisch in het xz-vlak
    const [ax, ay, az, bx, by, bz, cx, cy, cz] = t;
    const d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz);
    if (Math.abs(d) < 1e-9) continue;
    const l1 = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / d;
    const l2 = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / d;
    const l3 = 1 - l1 - l2;
    if (l1 < -1e-4 || l2 < -1e-4 || l3 < -1e-4) continue;
    const y = l1 * ay + l2 * by + l3 * cy;
    if (y <= tot && y > beste) beste = y;
  }
  return beste;
}

// ---------------------------------------------------------------- de camera: kijken en lopen
const OOG = 1.62;
// rol en schuif zijn er alleen voor de overgang van de film naar het model: een foto hangt nooit helemaal recht, en haar midden
// ligt niet midden op het scherm (schuif in beeldpunten). Bij de eerstvolgende beweging lopen ze terug naar nul.
const stand = { pos: new THREE.Vector3(), yaw: 0, pitch: 0, fov: 55, rol: 0, schuif: [0, 0] };
let vlucht = null;           // lopende beweging
let vaart = { yaw: 0, pitch: 0 };

function zetCamera() {
  camera.position.copy(stand.pos);
  camera.rotation.set(stand.pitch, stand.yaw, stand.rol);
  const [sx, sy] = stand.schuif;
  if (sx || sy) camera.setViewOffset(el.clientWidth, el.clientHeight, sx, sy, el.clientWidth, el.clientHeight);
  else if (camera.view?.enabled) camera.clearViewOffset();
  if (camera.fov !== stand.fov) { camera.fov = stand.fov; camera.updateProjectionMatrix(); }
}

function kijkNaar(van, naar) {
  const d = new THREE.Vector3().subVectors(naar, van);
  return { yaw: Math.atan2(-d.x, -d.z), pitch: Math.atan2(d.y, Math.hypot(d.x, d.z)) };
}

const b2t = (v) => new THREE.Vector3(v[0], v[2], -v[1]);
function kortsteHoek(a, b) { let d = (b - a) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; return a + d; }
const zacht = (t) => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;

// Een beweging is een reeks punten (bij binnen naar buiten door de voordeur), met kijkrichting en brandpunt.
function vlieg(punten, doelKijk, fov, duur) {
  const start = { pos: stand.pos.clone(), yaw: stand.yaw, pitch: stand.pitch, fov: stand.fov, rol: stand.rol, schuif: stand.schuif };
  const pad = [start.pos, ...punten];
  let lengte = 0;
  const stukken = [];
  for (let i = 1; i < pad.length; i++) { const l = pad[i].distanceTo(pad[i - 1]); stukken.push(l); lengte += l; }
  vlucht = {
    start, pad, stukken, lengte, t: 0,
    duur: duur ?? THREE.MathUtils.clamp(lengte / 6 + 0.6, 0.8, 4.5),
    yaw: doelKijk ? kortsteHoek(start.yaw, doelKijk.yaw) : start.yaw,
    pitch: doelKijk ? doelKijk.pitch : start.pitch,
    fov: fov ?? start.fov,
    lopen: !doelKijk,
  };
  vaart = { yaw: 0, pitch: 0 };
  vraagBeeld();
}

// ---------------------------------------------------------------- de klok op de luifel
// De wijzers lopen op de tijd in Nijmegen. De minuutwijzer verspringt elke minuut, zoals een stationsklok;
// de uurwijzer schuift mee. In het model staan ze op de stand van de foto (manifest: stand_uur).
const wijzers = [];
const klokTijd = new Intl.DateTimeFormat('nl-NL', { timeZone: 'Europe/Amsterdam', hour: 'numeric', minute: 'numeric', hourCycle: 'h23' });
let klokMinuut = -1;
let klokSprong = null;      // { van, naar, t }: de minuutwijzer verspringt in een fractie van een seconde
function tijdNu() {
  const d = Object.fromEntries(klokTijd.formatToParts(new Date()).map((p) => [p.type, p.value]));
  return { uur: Number(d.hour) % 12, minuut: Number(d.minute) };
}
function zetWijzers(minutenTotaal) {
  // minutenTotaal: minuten sinds 12 uur (0..720), mag een breuk zijn tijdens de sprong
  // Draaien om het hart van de klok (draaipunt uit scene.json). Niet om de oorsprong van het object: bij het
  // inpakken krijgt die een verschuiving en schaal van de kwantisering.
  const p = new THREE.Vector3(), naar = new THREE.Matrix4(), terug = new THREE.Matrix4(), draai = new THREE.Matrix4();
  for (const w of wijzers) {
    const stand = w.rol === 'uur' ? minutenTotaal / 60 : (minutenTotaal % 60) / 5;     // in uren op de wijzerplaat
    const hoek = -(stand - w.stand_uur) * Math.PI / 6;                                   // met de klok mee, gezien van voren
    p.fromArray(w.draaipunt);
    draai.makeRotationAxis(new THREE.Vector3().fromArray(w.as).normalize(), hoek);
    naar.makeTranslation(p.x, p.y, p.z);
    terug.makeTranslation(-p.x, -p.y, -p.z);
    w.mesh.matrix.copy(naar).multiply(draai).multiply(terug).multiply(w.basis);
    w.mesh.matrixWorldNeedsUpdate = true;
  }
}
let klokGekeken = 0;
function stapKlok(dt) {
  if (!wijzers.length) return false;
  if (!klokSprong && klokMinuut >= 0 && performance.now() - klokGekeken < 500) return false;   // twee keer per seconde kijken is genoeg
  klokGekeken = performance.now();
  const { uur, minuut } = tijdNu();
  const nu = uur * 60 + minuut;
  if (klokMinuut < 0) { klokMinuut = nu; zetWijzers(nu); renderer.shadowMap.needsUpdate = true; return true; }
  if (nu !== klokMinuut && !klokSprong) {
    let van = klokMinuut;
    if (nu < van) van -= 720;              // over twaalf uur heen
    klokSprong = { van, naar: nu, t: 0 };
    klokMinuut = nu;
  }
  if (!klokSprong) return false;
  klokSprong.t = Math.min(1, klokSprong.t + dt / 0.35);
  // een korte sprong met een klein naveren, zoals een slaafklok die door een stroomstoot verspringt
  const t = klokSprong.t, k = 1 - Math.pow(1 - t, 3) + Math.sin(t * Math.PI) * 0.08 * (1 - t);
  zetWijzers(klokSprong.van + (klokSprong.naar - klokSprong.van) * k);
  if (t >= 1) { zetWijzers(klokSprong.naar); klokSprong = null; renderer.shadowMap.needsUpdate = true; }
  return true;
}

function stapVlucht(dt) {
  if (!vlucht) return false;
  const v = vlucht;
  v.t = Math.min(1, v.t + dt / v.duur);
  const s = zacht(v.t);
  let afstand = s * v.lengte;
  let i = 0;
  while (i < v.stukken.length - 1 && afstand > v.stukken[i]) { afstand -= v.stukken[i]; i++; }
  const a = v.pad[i], b = v.pad[i + 1];
  stand.pos.lerpVectors(a, b, v.stukken[i] > 0 ? Math.min(1, afstand / v.stukken[i]) : 1);
  stand.rol = v.start.rol * (1 - s);
  stand.schuif = v.start.schuif.map((x) => x * (1 - s));
  if (v.lopen) {
    // lopen: de ogen volgen de vloer (treden, stoep, de vloer van de hal ligt hoger)
    const h = hoogteOnder(stand.pos.x, stand.pos.z, stand.pos.y - 0.6);
    if (h > -1e8) stand.pos.y = THREE.MathUtils.lerp(stand.pos.y, h + OOG, 0.35);
  } else {
    stand.yaw = THREE.MathUtils.lerp(v.start.yaw, v.yaw, s);
    stand.pitch = THREE.MathUtils.lerp(v.start.pitch, v.pitch, s);
    stand.fov = THREE.MathUtils.lerp(v.start.fov, v.fov, s);
  }
  if (v.t >= 1) {
    vlucht = null;
    $('doel').removeAttribute('data-aan');
  }
  return true;
}

// ---------------------------------------------------------------- standpunten
let standpunten = [];
function maakStandpunten() {
  const h = manifest.hal;
  const zv = h.z[0];
  standpunten = [
    { naam: 'Plein', pos: [-15.0, -58.0, 1.7], doel: [0, 0, 8.5], fov: 50 },
    { naam: 'Onder de luifel', pos: [-10.5, -8.6, 1.6], doel: [-2.0, -4.2, 3.3], fov: 62 },
    { naam: 'Topgevel', pos: [-30.5, -88.0, 1.7], doel: [0.5, -3.0, 16.8], fov: 16 },
    { naam: 'De hal', pos: [11.5, 2.2, zv + 1.6], doel: [-4.0, 9.0, 5.2], fov: 62, binnen: true },
    { naam: 'Loketten', pos: [-9.5, 8.0, zv + 1.35], doel: [4.0, 9.3, 2.3], fov: 50, binnen: true },
    { naam: 'Voorwand', pos: [0.2, 8.6, zv + 1.65], doel: [0.0, 0.64, 11.0], fov: 64, binnen: true },
    { naam: 'Perron', pos: [24.0, 26.0, 2.4], doel: [0, 10, 9], fov: 58 },
    // het standpunt van foto RAN F65728 (1894): onder de hoge kap, naar het noorden
    { naam: 'Onder de kap', pos: [-50.0, 25.5, 2.2], doel: [-10.0, 19.0, 4.6], fov: 52 },
    { naam: 'Naar de tunnel', pos: [-46.5, 25.6, 2.8], doel: [-22.0, 26.0, -0.6], fov: 56 },
    { naam: 'Van boven', pos: [-75.0, -105.0, 48.0], doel: [0, 4, 4], fov: 40 },
  ];
  const rij = $('punten');
  for (const sp of standpunten) {
    const k = document.createElement('button');
    k.type = 'button';
    k.className = 'punt';
    k.textContent = sp.naam;
    if (sp.binnen) { const i = document.createElement('i'); i.className = 'binnen'; i.title = 'binnen'; k.append(i); }
    k.addEventListener('click', () => gaNaar(sp));
    sp.knop = k;
    rij.append(k);
  }
}

function deurRoute(van, naar) {
  // Van buiten naar binnen (of terug) loopt de beweging door de middelste deur, niet door de muur.
  const h = manifest.hal;
  const buiten = b2t([0, -12, 1.7]), drempel = b2t([0, h.y[0] - 3.4, h.z[0] + 1.62]), binnenkant = b2t([0, h.y[0] + 2.0, h.z[0] + 1.62]);
  const a = isBinnen(van), b = isBinnen(naar);
  if (a === b) return [naar];
  return a ? [binnenkant, drempel, buiten, naar] : [buiten, drempel, binnenkant, naar];
}

function gaNaar(sp, direct = false, duur) {
  for (const s of standpunten) s.knop.setAttribute('aria-pressed', String(s === sp));
  const pos = b2t(sp.pos), doel = b2t(sp.doel);
  const kijk = kijkNaar(pos, doel);
  if (direct) {
    stand.pos.copy(pos); stand.yaw = kijk.yaw; stand.pitch = kijk.pitch; stand.fov = sp.fov; stand.rol = 0; stand.schuif = [0, 0];
    vraagBeeld();
    return;
  }
  vlieg(deurRoute(stand.pos, pos), kijk, sp.fov, duur);
}

// ---------------------------------------------------------------- bediening
const el = renderer.domElement;
const vingers = new Map();
let sleep = null;
let knijp = null;
const ray = new THREE.Raycaster();

function nietLangerGekozen() { for (const s of standpunten) s.knop.setAttribute('aria-pressed', 'false'); }

el.addEventListener('pointerdown', (e) => {
  el.setPointerCapture?.(e.pointerId);
  vingers.set(e.pointerId, { x: e.clientX, y: e.clientY });
  if (vingers.size === 1) {
    sleep = { x: e.clientX, y: e.clientY, t: performance.now(), bewogen: false, lx: e.clientX, ly: e.clientY, lt: performance.now() };
    vaart = { yaw: 0, pitch: 0 };
  } else if (vingers.size === 2) {
    const [p, q] = [...vingers.values()];
    knijp = { d: Math.hypot(p.x - q.x, p.y - q.y), fov: stand.fov };
    sleep = null;
  }
});
el.addEventListener('pointermove', (e) => {
  if (!vingers.has(e.pointerId)) return;
  vingers.set(e.pointerId, { x: e.clientX, y: e.clientY });
  if (knijp && vingers.size === 2) {
    const [p, q] = [...vingers.values()];
    const d = Math.hypot(p.x - q.x, p.y - q.y);
    stand.fov = THREE.MathUtils.clamp(knijp.fov * knijp.d / Math.max(20, d), 14, 80);
    vraagBeeld();
    return;
  }
  if (!sleep) return;
  const dx = e.clientX - sleep.lx, dy = e.clientY - sleep.ly;
  if (!sleep.bewogen && Math.hypot(e.clientX - sleep.x, e.clientY - sleep.y) > 6) { sleep.bewogen = true; nietLangerGekozen(); }
  if (!sleep.bewogen) return;
  // Het beeld volgt de vinger: een veeg over de breedte draait ongeveer het beeldveld.
  const perPx = THREE.MathUtils.degToRad(stand.fov) / el.clientHeight;
  const magOmhoog = toneel.classList.contains('vol') || e.pointerType === 'mouse';
  stand.yaw += dx * perPx;
  if (magOmhoog) stand.pitch = THREE.MathUtils.clamp(stand.pitch + dy * perPx, -1.45, 1.45);
  const nu = performance.now(), dt = Math.max(8, nu - sleep.lt);
  vaart = { yaw: dx * perPx / dt * 16, pitch: magOmhoog ? dy * perPx / dt * 16 : 0 };
  sleep.lx = e.clientX; sleep.ly = e.clientY; sleep.lt = nu;
  if (vlucht && !vlucht.lopen) vlucht = null;
  vraagBeeld();
});
function los(e) {
  if (!vingers.has(e.pointerId)) return;
  vingers.delete(e.pointerId);
  if (vingers.size < 2) knijp = null;
  if (sleep && !sleep.bewogen && e.type === 'pointerup' && performance.now() - sleep.t < 600) tik(e);
  if (sleep && performance.now() - sleep.lt > 60) vaart = { yaw: 0, pitch: 0 };
  if (vingers.size === 0) sleep = null;
}
el.addEventListener('pointerup', los);
el.addEventListener('pointercancel', los);
el.addEventListener('wheel', (e) => {
  e.preventDefault();
  stand.fov = THREE.MathUtils.clamp(stand.fov * Math.exp(e.deltaY * 0.0012), 14, 80);
  vraagBeeld();
}, { passive: false });

const ingedrukt = new Set();
el.addEventListener('keydown', (e) => {
  if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'w', 'a', 's', 'd'].includes(e.key)) { ingedrukt.add(e.key); e.preventDefault(); vraagBeeld(); }
});
el.addEventListener('keyup', (e) => ingedrukt.delete(e.key));
el.addEventListener('blur', () => ingedrukt.clear());

function stapToetsen(dt) {
  if (!ingedrukt.size) return false;
  const v = (ingedrukt.has('ArrowUp') || ingedrukt.has('w') ? 1 : 0) - (ingedrukt.has('ArrowDown') || ingedrukt.has('s') ? 1 : 0);
  const dr = (ingedrukt.has('ArrowLeft') || ingedrukt.has('a') ? 1 : 0) - (ingedrukt.has('ArrowRight') || ingedrukt.has('d') ? 1 : 0);
  stand.yaw += dr * dt * 1.4;
  if (v) {
    const richting = new THREE.Vector3(-Math.sin(stand.yaw), 0, -Math.cos(stand.yaw));
    const volgende = stand.pos.clone().addScaledVector(richting, v * dt * 3.2);
    if (!geblokkeerd(stand.pos, volgende)) {
      const h = hoogteOnder(volgende.x, volgende.z, stand.pos.y - 0.6);
      if (h > -1e8) { volgende.y = THREE.MathUtils.lerp(stand.pos.y, h + OOG, 0.3); stand.pos.copy(volgende); }
    }
  }
  nietLangerGekozen();
  return true;
}

const doorloop = new Set(['deur', 'glas', 'glas_lood', 'matglas', 'portaalglas', 'ruit', 'uurglas', 'doek', 'kozijn', 'lijst', 'eiken']);
function geblokkeerd(van, naar) {
  // Botsen tegen muren en zuilen, op kniehoogte. Deuren, glas en dunne lijsten laten je door.
  const knie = new THREE.Vector3(van.x, van.y - OOG + 0.55, van.z);
  const r = new THREE.Vector3().subVectors(naar, van).setY(0);
  const l = r.length();
  if (l < 1e-3) return false;
  return muurAfstand(knie, r.normalize(), l + 0.35) < Infinity;
}

function tik(e) {
  const r = el.getBoundingClientRect();
  const p = new THREE.Vector2(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1);
  ray.setFromCamera(p, camera);
  ray.far = 400;
  const raak = ray.intersectObjects(loopbaar, false).find((h) => !['glas', 'glas_lood', 'matglas'].includes(h.object.userData.info.mat));
  if (!raak) return;
  const n = raak.face.normal.clone().transformDirection(raak.object.matrixWorld);
  let doel = raak.point.clone();
  if (n.y < 0.7) {
    // een muur of zuil aangetikt: loop tot vlak ervoor
    const terug = new THREE.Vector3(n.x, 0, n.z).normalize();
    doel.addScaledVector(terug, 1.4);
    const h = hoogteOnder(doel.x, doel.z, raak.point.y + 0.2);
    if (h < -1e8) return;
    doel.y = h;
  }
  // niet verder dan 60 m per tik, en niet door een muur
  const oog = doel.clone(); oog.y += OOG;
  const richting = new THREE.Vector3().subVectors(oog, stand.pos).setY(0);
  if (richting.length() > 60) oog.copy(stand.pos).addScaledVector(richting.normalize(), 60);
  const knie = new THREE.Vector3(stand.pos.x, stand.pos.y - OOG + 0.55, stand.pos.z);
  const heen = new THREE.Vector3().subVectors(oog, stand.pos).setY(0), ver = heen.length();
  const muur = muurAfstand(knie, heen.normalize(), ver);
  if (muur < Infinity) {
    const terug = muur - 0.6;
    if (terug < 0.3) { toonDoel(raak.point, true); return; }
    oog.copy(stand.pos).addScaledVector(new THREE.Vector3().subVectors(oog, stand.pos).setY(0).normalize(), terug);
  }
  toonDoel(new THREE.Vector3(oog.x, oog.y - OOG, oog.z));
  vlieg([oog]);
  nietLangerGekozen();
  wenkWeg();
}

const doelEl = $('doel');
let doelPunt = null;
function toonDoel(p, kort = false) {
  doelPunt = p.clone();
  doelEl.setAttribute('data-aan', '');
  if (kort) setTimeout(() => doelEl.removeAttribute('data-aan'), 250);
  vraagBeeld();
}
function plaatsDoel() {
  if (!doelPunt) return;
  const v = doelPunt.clone().project(camera);
  const zicht = v.z < 1;
  doelEl.style.transform = `translate(${(v.x * 0.5 + 0.5) * el.clientWidth}px, ${(-v.y * 0.5 + 0.5) * el.clientHeight}px) scaleY(.45)`;
  if (!zicht) doelEl.removeAttribute('data-aan');
}
function wenkWeg() { $('wenk').hidden = true; }

// ---------------------------------------------------------------- van de film naar het model (film/speler.js)
const voorFilm = {
  doek: el,
  weer(w) {                    // zonder getal: hoe het weer nu is
    if (w === undefined) return weer;
    $('weer').value = String(Math.round(w * 100));
    zetWeer(w);
  },
  // de plek van een fotograaf: plaats in de maten van het model (Blender), hoeken in graden
  zet({ pos, yaw, pitch, rol, fov, schuif }) {
    const r = THREE.MathUtils.degToRad;
    vlucht = null; vaart = { yaw: 0, pitch: 0 };
    stand.pos.copy(b2t(pos));
    stand.yaw = r(yaw); stand.pitch = r(pitch); stand.rol = r(rol); stand.fov = fov; stand.schuif = schuif;
    nietLangerGekozen();
    vraagBeeld();
  },
  naarBegin(ms) { gaNaar(standpunten[0], false, ms / 1000); },
};

// volledig scherm (als vlak over de pagina: werkt ook op de iPhone)
$('groot').addEventListener('click', () => {
  document.documentElement.classList.toggle('vast', toneel.classList.toggle('vol'));
});
// ook de film kan het scherm vullen: de knop zegt altijd wat hij gaat doen
function volgScherm() { $('groot').setAttribute('aria-label', toneel.classList.contains('vol') ? 'Volledig scherm sluiten' : 'Volledig scherm'); }
new MutationObserver(volgScherm).observe(toneel, { attributeFilter: ['class'] });
volgScherm();
addEventListener('keydown', (e) => { if (e.key === 'Escape' && toneel.classList.contains('vol') && !('film' in document.documentElement.dataset)) $('groot').click(); });      // met een film is de pagina alleen de kijker

// betrouwbaarheid
let betrDoel = 0;
$('betr').addEventListener('click', () => {
  betrDoel = betrDoel ? 0 : 1;
  $('betr').setAttribute('aria-pressed', String(!!betrDoel));
  const l = $('legenda');
  if (betrDoel) l.setAttribute('data-open', ''); else l.removeAttribute('data-open');
  l.setAttribute('aria-hidden', String(!betrDoel));
  vraagBeeld();
});

// ---------------------------------------------------------------- tekenen
let beeldNodig = true;
function vraagBeeld() { beeldNodig = true; }
function maatAan() {
  const w = el.parentElement.clientWidth, h = el.parentElement.clientHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
  vraagBeeld();
}
new ResizeObserver(maatAan).observe(toneel);

let belichting = 0;      // in stops, boven op de belichting van de renders
const meet = { beelden: 0, tijd: 0, fps: 0, laatst: performance.now(), drie: 0, teken: 0 };
let vorige = performance.now();
let zichtbaar = true;
let achterFilm = 0;
// Shaders vertalen houdt de pagina op: op een telefoon staat de film dan een tel stil. Achter de film gebeurt het daarom vooraf en
// buiten de hoofddraad om, en wordt er tot die tijd niets getekend.
let warm = false;
async function warmOp(wat = scene) {
  if (film.bedekt) await renderer.compileAsync(wat, camera, scene);
  warm = true;
  vraagBeeld();
}
new IntersectionObserver(([i]) => { zichtbaar = i.isIntersecting; if (zichtbaar) vraagBeeld(); }).observe(toneel);

function lus(nu) {
  requestAnimationFrame(lus);
  const dt = Math.min(0.1, (nu - vorige) / 1000);
  vorige = nu;
  if (!manifest || !zichtbaar) return;
  // achter de film is het model niet te zien: dan hoogstens één beeld per seconde, zodat de texturen vast op de videokaart staan
  if (film.bedekt) { if (!warm || nu - achterFilm < 1000) return; achterFilm = nu; }
  let bezig = stapVlucht(dt) | stapToetsen(dt) | stapKlok(dt);
  if (!sleep && (Math.abs(vaart.yaw) > 1e-4 || Math.abs(vaart.pitch) > 1e-4)) {
    stand.yaw += vaart.yaw * dt * 60;
    stand.pitch = THREE.MathUtils.clamp(stand.pitch + vaart.pitch * dt * 60, -1.45, 1.45);
    const demp = Math.pow(0.0025, dt);
    vaart.yaw *= demp; vaart.pitch *= demp;
    bezig = true;
  }
  // belichting: in de hal is het vijf stops donkerder en onder de perronkap een paar; het oog went in ongeveer een seconde
  const inHal = binnenheid(stand.pos, stand.yaw), onderKap = kapheid(stand.pos) * (1 - inHal);
  const doelB = inHal * (manifest.belichting_binnen ?? 4.8) + onderKap * (manifest.belichting_kap ?? 0);
  if (Math.abs(doelB - belichting) > 0.005) { belichting += (doelB - belichting) * (1 - Math.exp(-dt * 2.2)); bezig = true; }
  // onder de kap komt het licht net als in de hal vooral van de hemel
  const weerB = THREE.MathUtils.lerp(weerStops.buiten, weerStops.binnen, Math.max(inHal, onderKap));
  renderer.toneMappingExposure = Math.pow(2, manifest.belichting + belichting + weerB);
  // betrouwbaarheid in- en uitfaden
  if (Math.abs(U.uBetr.value - betrDoel) > 1e-3) { U.uBetr.value += (betrDoel - U.uBetr.value) * (1 - Math.exp(-dt * 10)); bezig = true; }
  else U.uBetr.value = betrDoel;
  if (!bezig && !beeldNodig) { meet.laatst = nu; return; }
  beeldNodig = false;
  zetCamera();
  pasSchaduwAan();
  blokken.hoogtePx = renderer.domElement.height;
  blokken.grover.binnen = isBinnen(camera.position) ? 1 : 3;     // van buiten zie je de hal donker en door glas
  plaatsDoel();
  planten?.beeld(camera, blokken.hoogtePx);
  renderer.render(scene, camera);
  // meten
  meet.beelden++;
  meet.drie = renderer.info.render.triangles;
  meet.teken = renderer.info.render.calls;
  if (nu - meet.tijd > 1000) {
    const actief = (nu - meet.tijd);
    meet.fps = Math.round(meet.beelden * 1000 / actief);
    meet.beelden = 0; meet.tijd = nu;
    toonMeting();
  }
}

function toonMeting() {
  $('m-drie').textContent = meet.drie.toLocaleString('nl-NL');
  $('m-teken').textContent = meet.teken.toLocaleString('nl-NL');
  $('m-fps').textContent = meet.fps ? `${meet.fps} (tijdens beweging)` : '—';
  $('m-mb').textContent = `${(opgehaald / 1e6).toFixed(1)} MB`;
  const m = renderer.info.memory;
  const js = performance.memory ? `, JS ${Math.round(performance.memory.usedJSHeapSize / 1e6)} MB` : '';
  $('m-geheugen').textContent = `${m.textures} texturen, ${Math.round(schatGpu() / 1e6)} MB op de videokaart${js}`;
}

function schatGpu() {
  // texturen (gecomprimeerd 1 byte per pixel, met mipmaps) en geometrie
  let n = 0;
  const gezien = new Set();
  scene.traverse((o) => {
    if (!o.isMesh) return;
    for (const a of Object.values(o.geometry.attributes)) if (!gezien.has(a)) { gezien.add(a); n += a.array.byteLength; }
    if (o.geometry.index && !gezien.has(o.geometry.index)) { gezien.add(o.geometry.index); n += o.geometry.index.array.byteLength; }
    for (const k of ['map', 'normalMap', 'lightMap', 'zonKaart']) {
      const t = o.material[k] || o.material.userData?.[k];
      if (t && !gezien.has(t)) { gezien.add(t); const i = t.image || (t.mipmaps && t.mipmaps[0]); if (i?.width) n += i.width * i.height * (t.isCompressedTexture ? 1 : 4) * 1.33; }
    }
  });
  return n;
}

// ---------------------------------------------------------------- vastlopen opvangen
el.addEventListener('webglcontextlost', (e) => {
  e.preventDefault();
  onthoud.zet('station3-vastgelopen', '1');
  $('ladentekst').textContent = 'De videokaart gaf het op. Opnieuw in de lichte stand…';
  toneel.classList.remove('klaar');
  setTimeout(() => location.reload(), 1200);
});

// ---------------------------------------------------------------- start
// Tot de hal er is, kijk je door ramen en deuren in een donkere ruimte, en niet dwars door het gebouw naar de lucht erachter.
function donkereHal() {
  const { min, max } = manifest.hal_three, groep = new THREE.Group();
  const zwart = new THREE.MeshBasicMaterial({ color: 0x0b0a09, side: THREE.BackSide });
  // halve breedte, bovenkant en voorkant (m): de hal tot onder de goot, en het deel achter het portaal, dat hoger is en verder naar voren springt
  for (const [half, top, voor] of [[max[0] - 0.3, max[1] - 2.8, max[2] - 6], [4.6, max[1], max[2] - 3.4]]) {
    const doos = new THREE.Mesh(new THREE.BoxGeometry(2 * half, top - min[1], voor - min[2]), zwart);
    doos.position.set(0, (min[1] + top) / 2, (min[2] + voor) / 2);
    groep.add(doos);
  }
  scene.add(groep);
  return groep;
}

async function ladeHal(donker) {
  voortgang('De hal');
  zones.binnen.visible = !film.bedekt;       // achter de film komt de hal er in één keer bij, als alles er is
  const binnen = await ladeZone('binnen');
  zetWeer(weer);
  renderer.shadowMap.needsUpdate = true;
  if (zones.binnen.visible) scene.remove(donker);
  await film.rust();                         // loopt de overgang al, dan wacht de rest: uitpakken geeft haperingen
  await ladeTegels(binnen, 'binnen');
  await film.rust();
  if (!zones.binnen.visible) { await warmOp(zones.binnen); await film.rust(); zones.binnen.visible = true; renderer.shadowMap.needsUpdate = true; scene.remove(donker); vraagBeeld(); }
}

async function start() {
  requestAnimationFrame(lus);
  voortgang('Laden');
  manifest = JSON.parse(new TextDecoder().decode(await haal(licht ? 'data/scene_licht.json' : 'data/scene.json')));
  if (manifest.gebouwd) $('modelversie').textContent = `Geladen model: gebouwd op ${manifest.gebouwd}.`;
  const z = manifest.zon;
  zon.color.setRGB(z.kleur[0], z.kleur[1], z.kleur[2]);
  if (manifest.detail) blokken.foutPx = licht ? manifest.detail.fout_px_licht : manifest.detail.fout_px;
  zetWeer(weer);
  maakStandpunten();
  gaNaar(standpunten[0], true);
  zetCamera();
  await film.magLaden;             // speelt er een film, dan krijgt die eerst zijn voorraad
  // omgeving: lucht als achtergrond, rondom-beelden voor de spiegelingen
  teLaden = 5;
  let om1 = 0;
  const [hemel, sb, sbi, spl, patroon] = await Promise.all([
    ladeKtx2('hemel.png'),
    ladeHdr(manifest.omgeving.spiegel_buiten),
    ladeHdr(manifest.omgeving.spiegel_binnen),
    manifest.omgeving.spiegel_plein ? ladeHdr(manifest.omgeving.spiegel_plein) : null,
    ladeKtx2('patroon_matglas.png').catch(() => null),
  ].map((p) => { p?.then(() => film.voortgang(0.016 * ++om1), () => {}); return p; }));
  geladen += 5;
  hemel.colorSpace = THREE.SRGBColorSpace;
  hemel.wrapS = THREE.RepeatWrapping;
  koepel.material.uniforms.uHemel.value = hemel;
  koepel.material.uniforms.uSchaal.value = manifest.omgeving.hemel_schaal;
  scene.add(koepel);
  // De zon schijnt live in de kijker. Door de open deuren staat hij ook in het spiegelbeeld van de hal, duizenden keren zo fel als
  // de rest: dan glimmen zuilen, gewelf en hout als metaal. Wat hier feller is dan 1, is altijd zon of buitenlucht.
  const EEN = THREE.DataUtils.toHalfFloat(1), punten = sbi.image.data;
  for (let i = 0; i < punten.length; i++) if (punten[i] > EEN) punten[i] = EEN;
  omgeving.buiten = pmrem.fromEquirectangular(sb).texture;
  omgeving.binnen = pmrem.fromEquirectangular(sbi).texture;
  if (spl) { omgeving.plein = pmrem.fromEquirectangular(spl).texture; spl.dispose(); }
  sb.dispose(); sbi.dispose();
  if (patroon) { patroon.wrapS = patroon.wrapT = THREE.RepeatWrapping; patroon.colorSpace = THREE.SRGBColorSpace; omgeving.patroon = patroon; }
  voortgang('Gevels en licht');
  const buiten = await ladeZone('buiten');
  pasSchaduwAan(true);
  toneel.classList.add('klaar');
  $('bezig').setAttribute('data-aan', '');
  const donker = donkereHal();
  await ladeTegels(buiten, 'buiten');
  await warmOp();
  const hal = ladeHal(donker);
  // De film gaat over in het model als ook de hal er is: die zie je door de ramen. Op een trage verbinding duurt dat te lang; dan
  // is het achter de ramen eerst donker.
  if (film.bedekt) await Promise.race([hal, new Promise((ok) => setTimeout(ok, 12000))]);
  film.klaar(voorFilm);
  await hal;
  await ladePlanten(buiten).catch((e) => console.warn('planten:', e));
  $('bezig').removeAttribute('data-aan');
  $('m-tijd').textContent = `${((performance.now() - t0) / 1000).toFixed(1)} s (eerste beeld na ${(eersteBeeld / 1000).toFixed(1)} s)`;
  toonMeting();
  onthoud.zet('station3-vastgelopen');
  film.voorbij.then(() => setTimeout(() => { if (!$('wenk').hidden) $('wenk').hidden = true; }, 9000));
  window.__station = {
    get planten() { return planten; },
    scene, renderer, camera, stand, manifest, standpunten, U, meet, blokken, zetWeer, zon, vraagBeeld, vloer, muren, muurAfstand, wijzers, zetWijzers,
    gaNaar: (n) => gaNaar(standpunten.find((s) => s.naam === n), true),
    // Om te vergelijken met de eerste versie: een standpunt zoals model-viewer het schrijft
    // (doel in meters, baan = horizontale hoek, hoek vanaf boven, afstand; beeldhoek verticaal).
    zetBaan(doel, theta, phi, r, fov) {
      const t = new THREE.Vector3(...doel), th = THREE.MathUtils.degToRad(theta), ph = THREE.MathUtils.degToRad(phi);
      const p = t.clone().add(new THREE.Vector3(r * Math.sin(ph) * Math.sin(th), r * Math.cos(ph), r * Math.sin(ph) * Math.cos(th)));
      const k = kijkNaar(p, t);
      stand.pos.copy(p); stand.yaw = k.yaw; stand.pitch = k.pitch; stand.fov = fov; vlucht = null;
      vraagBeeld();
    },
  };
}
let eersteBeeld = 0;
new MutationObserver(() => { if (toneel.classList.contains('klaar') && !eersteBeeld) eersteBeeld = performance.now() - t0; }).observe(toneel, { attributes: true });
start().catch((e) => {
  console.error(e);
  $('ladentekst').textContent = 'Laden mislukt: ' + e.message;
  film.mislukt(e.message);
});
