// De programma's voor de videokaart (WGSL). De kleuring volgt die van de gewone kijker (three.js r188 met de aanpassingen in
// kijker.js), zodat beide hetzelfde station laten zien.
import { WATER_F0 } from './reflecties.js';
import { contact } from './contact.js';
import { keer } from './wiskunde.js';

export const KASKADES = 3;
export const SCHADUW = 2048;               // beeldpunten van elke schaduwkaart
export const SPIEGELS = 4;                 // glasvlakken met een gedeelde voorraad van zes lagen
export const BEELD_MAAT = 344 + SPIEGELS * 40;             // getallen in Beeld
const KLEUR_HOOG = 0.7;                    // zoals in licht_opslag.py

const srgb = (h) => [1, 3, 5].map((i) => { const c = parseInt(h.slice(i, i + 2), 16) / 255; return c <= 0.04045 ? c / 12.92 : ((c + 0.055) / 1.055) ** 2.4; });
const v3 = (a) => `vec3f(${a.map((x) => x.toFixed(6)).join(', ')})`;
const KLASSE = ['#3f8f43', '#c99512', '#b93b2b', '#83837f'].map(srgb);

export const BEELD = /* wgsl */`
struct Glasbeeld {
  vlak: vec4f,                  // normaal naar de kijker en afstand tot de oorsprong
  stand: vec4f,                 // laag, gewicht, aandeel van de nieuwste opname
  nu: mat4x4f, oud: mat4x4f,
};
struct Beeld {
  vp: mat4x4f,                    // wereld naar scherm, met de verschuiving van dit beeld
  richting: mat4x4f,              // scherm naar kijkrichting
  wijzers: array<mat4x4f, 2>,
  schaduw: array<mat4x4f, 3>,     // wereld naar plek in de schaduwkaart (0..1)
  schaduwMaat: array<vec4f, 3>,   // breedte (m), schuif langs de normaal (m), diepte (m), zoekstraal (deel van de kaart)
  oog: vec4f,                     // w: belichting
  zon: vec4f,                     // richting; w: deel van het zonlicht
  zonKleur: vec4f,                // w: hoe zacht de schaduwrand is
  hemelDeel: vec4f,               // w: grijs weer
  hemelVlak: vec4f,               // w: betrouwbaarheid tonen
  zonVlak: vec4f,
  lucht: vec4f,                   // vrij, deel, top, gemiddeld
  scherm: vec4f,                  // breedte, hoogte, scherpte van de texturen, nummer van het beeld
  rest: vec4f,                    // glans, beeldpunten per meter op 1 m, witter; w: 1 als er al zoveel beelden gemiddeld zijn dat fijne golven geen kringen meer trekken, -1 in een spiegelbeeld
  // hieronder: alleen voor het levende weer (weerlaag.js). Staat dat uit, dan is weerZon.w 0, mist.w 0, en is weerSpiegel 1
  weerZon: vec4f,                 // het zonlicht van nu tegen dat van de bak; w: 1 als het weer leeft
  weerSpiegel: vec4f,             // zoveel lichter is een rondom-beeld dat niet meeleeft; w: de zon op een liggend vlak tegen die van de bak
  weerHal: vec4f,                 // w: 1 als je in de hal staat
  mist: vec4f,                    // kleur; w: dichtheid per meter
  rasterBuiten: vec4f,            // hoek van het raster voor buiten (m); w: maat van een vak (m)
  rasterBuitenMaat: vec4f,        // aantal vakken
  rasterHal: vec4f, rasterHalMaat: vec4f,      // en voor de hal; maat.w: waar zijn blokken beginnen in tBlok
  lamp: vec4f,                    // kleur van het lamplicht, bij helderheid 1
  nat: vec4f,                     // hoe nat de stenen zijn, hoe vol de plassen staan (1: zoals gebakken), regen (0..1), seconden
  bolGloed: vec4f,                // hoe fel de lampbollen op straat zijn; w: hoeveel er hieronder staan (0 zolang het licht is of droog)
  bol: array<vec4f, 8>,           // plek; w: straal (m)
  wolkSchuif: vec4f,              // zie Lucht.schaduw in lucht.js: verschuiving van de twee koepels met wolken (km)
  wolk: vec4f,                    // overvloeien tussen die twee, hoogte van de wolken (km), 1 als er wolkenschaduw is
  wind: vec4f,                    // hoe hard het op straat waait langs x en z (m/s); z: seconden. 0: niets beweegt
  bakZon: vec4f,                  // het zonlicht van de bak; w: 1 als de zon nu op dezelfde plek staat als toen
  spiegelVp: mat4x4f,             // wereld naar het spiegelbeeld in de vloer (spiegel.js)
  vlak: vec4f,                    // hoogte van die vloer (m); y: hoeveel het telt, 0 tot 1. 2: dit ís het spiegelbeeld, 3: dit is wat de ruiten spiegelen; z: beeldpunten per radiaal; w: vanaf deze ruwheid telt het niet meer
  snij: vec4f,                   // snijvlak tijdens de glasopname, in het hoofdbeeld het vlak van de plaatselijke kaart
  vrij: array<vec4f, 3>,            // [0].xy: watermeting en monsters, zw: lokaal gewicht en licht. [1]: spiegeloog en belichting. [2]: opnamepunt en laag.
  // wat ijzer, rails, tegels en stenen achter het station spiegelen (ruimten.js), in de volgorde van RUIMTEN
  ruimte: array<vec4f, 5>,        // waar het beeld is gemaakt; w: in welke laag van rondom het staat
  ruimteOud: vec4f,               // hetzelfde voor het beeld dat plaatsmaakt
  ruimteStand: vec4f,             // welke ruimte net een nieuw beeld krijgt (-1: geen), hoeveel dat al telt, 1 als deze beelden er zijn, en hoeveel lichter het oude nu zou zijn (-1 voor gebakken licht)
  ruimteDeel: array<vec4f, 2>,    // zoveel lichter dan toen het werd gemaakt zou elk beeld nu zijn
  vorigVp: mat4x4f,               // wereld naar het vorige beeld: daarin zoekt een ruit in een open deur op wat hij spiegelt (inBeeld)
  deur: vec4f,                    // x: 1 / de belichting van dat beeld, of 0 als er geen open deur dichtbij is; y: nabijgrens (m), z: aandeel bij verplaatsing, w: snelle beweging
  glas: array<Glasbeeld, ${SPIEGELS}>,
};
@group(0) @binding(0) var<uniform> b: Beeld;
// Waar de zon niet komt is het licht blauw van de hemel. Je oog went daaraan, een beeld niet: baksteen en hout onder de perronkap worden
// dan paars. Daarom gaat het licht op elke plek een eind naar wit; hoe licht het is blijft gelijk.
fn wen(E: vec3f) -> vec3f { return mix(E, vec3f(dot(E, vec3f(0.2126, 0.7152, 0.0722))), b.rest.z); }
`;
// Weerkaatst zonlicht en lamplicht uit het grove raster (licht_raster.py, gemengd door weerlicht.js). Alleen blokken waar het model komt staan op de
// videokaart, elk met een rand van een vak zodat de videokaart zelf kan mengen; tBlok zegt waar. Kleur en helderheid (alfa, bij de zon van de bak)
// staan in acht bits op een logaritmische schaal.
export const RASTER = { blok: [4, 2, 4], naast: 32, stops: 14, onder: -9 };
const R_RAND = RASTER.blok.map((x) => x + 1);
export const RASTER_LEES = /* wgsl */`
@group(0) @binding(12) var tRaster: texture_3d<f32>;
@group(0) @binding(13) var tBlok: texture_3d<f32>;
@group(0) @binding(14) var tLamp: texture_3d<f32>;
struct Vak { zon: vec4f, lamp: f32, leeg: bool };       // weerkaatst zonlicht van nu, w: hoe licht dat in de bak was; welk deel van het andere licht van lampen komt
fn uitRaster(plek: vec3f, n: vec3f, hoek: vec4f, maat: vec4f) -> Vak {
  let q = clamp((plek - hoek.xyz) / hoek.w - 0.5, vec3f(0.0), maat.xyz - 1.001); let blok = vec3i(q / vec3f(${RASTER.blok}));
  let h = textureLoad(tBlok, blok + vec3i(0, 0, i32(maat.w)), 0).xy; let nr = i32(h.x * 255.0 + 0.5) + 256 * i32(h.y * 255.0 + 0.5);
  if (nr == 65535) { return Vak(vec4f(0.0), 0.0, true); }
  let o = q - vec3f(blok * vec3i(${RASTER.blok})) + 0.5 + vec3f(f32(nr % ${RASTER.naast}) * ${R_RAND[0]}.0, 0.0, f32(nr / ${RASTER.naast}) * ${R_RAND[2]}.0); let w = n * n; let atlas = vec3f(textureDimensions(tRaster));
  var s = vec4f(0.0); var lamp = 0.0;
  for (var k = 0; k < 3; k++) {
    let r = f32(k * 2) + select(0.0, 1.0, n[k] < 0.0); let p = vec3f(o.x, o.y + r * ${R_RAND[1]}.0, o.z) / atlas;
    s += w[k] * exp2(textureSampleLevel(tRaster, klem, p, 0.0) * ${RASTER.stops}.0 + ${RASTER.onder}.0); let deel = textureSampleLevel(tLamp, klem, p, 0.0).r; lamp += w[k] * deel * deel;
  }
  return Vak(s, lamp, false);
}
`;
const WEERLICHT = RASTER_LEES + /* wgsl */`
fn weerlicht(plek: vec3f, n: vec3f, bak: Bak, hal: bool) -> vec3f {
  let v = uitRaster(plek, n, select(b.rasterBuiten, b.rasterHal, hal), select(b.rasterBuitenMaat, b.rasterHalMaat, hal));
  if (v.leeg) { return bak.hemel * b.hemelDeel.rgb + bak.zon * b.weerZon.rgb * b.weerSpiegel.w; }
  // de fijne tekening (een lijst, een hoek) komt uit de lichtkaart van de bak
  let tekening = clamp((dot(bak.zon, HELDER) + 1e-3) / (v.zon.w + 1e-3), 0.25, 4.0);
  return mix(bak.hemel * b.hemelDeel.rgb, b.lamp.rgb * dot(bak.hemel, HELDER), v.lamp) + v.zon.rgb * tekening * b.weerZon.rgb;
}
`;

const VORM = /* wgsl */`
struct Blok { o: vec3f, punt: u32, u: vec2f, hoek: u32, rest: u32 };
struct Vorm { stap: vec3f, woorden: u32, stapUv: vec2f, wijzer: u32, leeg: u32 };
@group(0) @binding(1) var<storage, read> paginas: array<u32>;
@group(0) @binding(2) var<storage, read> blokken: array<Blok>;
@group(0) @binding(3) var<storage, read> zicht: array<vec2u>;
@group(0) @binding(4) var<storage, read> vormen: array<Vorm>;
fn uitOct(o: u32) -> vec3f {
  let e = vec2f(f32(o & 255u), f32((o >> 8u) & 255u)) / 127.0 - 1.0;
  var v = vec3f(e, 1.0 - abs(e.x) - abs(e.y));
  if (v.z < 0.0) { v = vec3f((1.0 - abs(e.yx)) * select(vec2f(-1.0), vec2f(1.0), e >= vec2f(0.0)), v.z); }
  return normalize(v);
}
fn plekVan(o: vec3f, w0: u32, w1: u32, stap: vec3f) -> vec3f {
  return o + vec3f(f32(w0 & 0xffffu), f32(w0 >> 16u), f32(w1 & 0xffffu)) * stap;
}
`;

// Maakt van de zichtbare blokjes een gewone hoekenlijst. Een hoek is (nummer in de zichtlijst, nummer van het punt), dus
// de videokaart rekent een gedeeld punt maar een keer uit.
export const HOEKEN = /* wgsl */`
struct Blok { o: vec3f, punt: u32, u: vec2f, hoek: u32, rest: u32 };
@group(0) @binding(0) var<storage, read> paginas: array<u32>;
@group(0) @binding(1) var<storage, read> blokken: array<Blok>;
@group(0) @binding(2) var<storage, read> zicht: array<vec2u>;
@group(0) @binding(3) var<storage, read_write> lijst: array<u32>;
@group(0) @binding(4) var<uniform> deel: vec4u;
@compute @workgroup_size(64)
fn cs(@builtin(workgroup_id) w: vec3u, @builtin(local_invocation_index) i: u32) {
  let zi = deel.x + w.x;
  let z = zicht[zi];
  let hoek = blokken[z.x].hoek;
  let n = ((blokken[z.x].rest & 255u) + 1u) * 3u;
  for (var k = i; k < n; k += 64u) {
    lijst[z.y + k] = (zi << 8u) | ((paginas[hoek + (k >> 2u)] >> ((k & 3u) * 8u)) & 255u);
  }
}
`;

export const SCHADUW_VORM = BEELD + VORM + /* wgsl */`
@group(0) @binding(5) var<uniform> kaskade: vec4u;
@vertex fn vs(@builtin(vertex_index) vi: u32) -> @builtin(position) vec4f {
  let k = blokken[zicht[vi >> 8u].x];
  let s = vormen[k.rest >> 16u];
  let p = k.punt + (vi & 255u) * s.woorden;
  var plek = vec4f(plekVan(k.o, paginas[p], paginas[p + 1u], s.stap), 1.0);
  if (s.wijzer > 0u) { plek = b.wijzers[s.wijzer - 1u] * plek; }
  let q = (b.schaduw[kaskade.x] * plek).xyz;
  return vec4f(q.x * 2.0 - 1.0, 1.0 - q.y * 2.0, max(q.z, 0.0), 1.0);
}
`;

export const RUIS = /* wgsl */`
fn ign(p: vec2f) -> f32 { return fract(52.9829189 * fract(dot(p, vec2f(0.06711056, 0.00583715)))); }
`;
/** n punten, gelijk verdeeld over een schijf met straal 1. Ze staan als getal in het programma: per beeldpunt wordt alleen de schijf gedraaid. */
const schijf = (n, draai = 0) => Array.from({ length: n }, (_, i) => { const r = Math.sqrt((i + 0.5) / n), a = i * 2.39996323 + draai * 2 * Math.PI; return [Math.cos(a) * r, Math.sin(a) * r]; });
const v2 = (q) => `vec2f(${q.map((x) => x.toFixed(5)).join(', ')})`;

// De schaduw van de zon. De rand is scherp waar het voorwerp dichtbij is en zachter naarmate het verder weg is, zoals bij de
// echte zon (die een halve graad breed is): eerst zoeken hoe ver weg het voorwerp is, dan over die breedte middelen. De
// leespunten draaien per beeldpunt en per beeld; het opstapelen van beelden maakt daar een gladde rand van.
export const zonSchaduw = ({ zoek, lees }) => {
  // de helft van de punten geeft gemiddeld dezelfde rand als alle punten samen
  const helft = (rest) => { const p = schijf(lees, 0.37).filter((_, i) => i % 2 === rest), f = Math.sqrt((0.5 * p.length) / p.reduce((s, [x, y]) => s + x * x + y * y, 0)); return p.map((q) => q.map((x) => x * f)); };
  const eerst = helft(1), rest = helft(0), middel = (rij) => rij.map((q) => `{ let o = D * ${v2(q)} * straal; licht += textureSampleCompareLevel(schaduwKaart, vergelijk, s.xy + o, k, diep + dot(o, helling)); }`).join('\n  ');
  return RUIS + /* wgsl */`
@group(0) @binding(5) var schaduwKaart: texture_depth_2d_array;
@group(0) @binding(6) var vergelijk: sampler_comparison;
@group(0) @binding(15) var wolken0: texture_2d<f32>;
@group(0) @binding(16) var wolken1: texture_2d<f32>;
fn wolkDoor(t: texture_2d<f32>, p: vec3f, ruis: vec2f) -> f32 {
  let d = normalize(p); let maat = vec2f(textureDimensions(t));
  let uv = vec2f(atan2(d.x, -d.z) * 0.15915494 + 0.5, sqrt(asin(clamp(d.y, 0.0, 1.0)) * 0.63661977)) * maat + ruis - 0.5;
  return textureLoad(t, vec2i(i32(uv.x) % i32(maat.x), clamp(i32(uv.y), 0, i32(maat.y) - 1)), 0).b;
}
/** Wolkenschaduw: hangt er in de richting van de zon een wolk, gezien vanaf deze plek? Gelezen uit hetzelfde beeld als de lucht, dus schaduw en wolk horen
 *  bij elkaar. Een punt van dat beeld is op de grond zo'n 8 m; ruis en het stapelen van beelden maken daar een zachte rand van. */
fn wolkZon(plek: vec3f, draai: f32) -> f32 {
  if (b.wolk.z < 0.5) { return 1.0; }
  let r = 6360.0 * b.zon.y; let ver = -r + sqrt(r * r + b.wolk.y * (12720.0 + b.wolk.y));
  let p = b.zon.xyz * ver + vec3f(plek.x, 0.0, plek.z) * 0.001; let ruis = vec2f(draai, fract(draai * 7.13));
  return mix(wolkDoor(wolken0, p + vec3f(b.wolkSchuif.x, 0.0, b.wolkSchuif.y), ruis), wolkDoor(wolken1, p + vec3f(b.wolkSchuif.z, 0.0, b.wolkSchuif.w), ruis), b.wolk.x);
}
fn zonZicht(plek: vec3f, n: vec3f, scherm: vec2f, schuif: f32) -> f32 {
  let bewolkt = wolkZon(plek, ign(scherm + 5.588238 * (b.scherm.w % 64.0)));
  if (bewolkt < 0.004) { return 0.0; }
  return bewolkt * zonVrij(plek, n, scherm, schuif);
}
fn zonVrij(plek: vec3f, n: vec3f, scherm: vec2f, schuif: f32) -> f32 {
  let draai = ign(scherm + 5.588238 * (b.scherm.w % 64.0));
  let nl = max(dot(n, b.zon.xyz), 0.06);
  var k = 0u; var s = vec3f(0.0); var maat = vec4f(0.0);
  for (; k < ${KASKADES}u; k++) {
    maat = b.schaduwMaat[k];
    if (maat.x <= 0.0) { continue; }
    s = (b.schaduw[k] * vec4f(plek + n * maat.y * schuif + b.zon.xyz * maat.y * (1.0 - schuif), 1.0)).xyz;
    let rand = min(min(s.x, 1.0 - s.x), min(s.y, 1.0 - s.y));
    if (rand >= select(0.004, 0.02 + 0.06 * draai, k + 1u < ${KASKADES}u) && s.z < 1.0) { break; }
  }
  if (k == ${KASKADES}u) { return 1.0; }
  // de helling van het vlak in de schaduwkaart: zo valt een schuin vlak niet in zijn eigen schaduw. Scheert de zon er vrijwel
  // langs, dan telt de helling niet mee: onder een gewelf zou het doorgetrokken vlak buiten het dak uitkomen, in de zon.
  let M = b.schaduw[k];
  let helling = clamp(vec2f(dot(n, vec3f(M[0][0], M[1][0], M[2][0])), dot(n, vec3f(M[0][1], M[1][1], M[2][1]))) * maat.x * maat.x / (nl * maat.z), vec2f(-9.0), vec2f(9.0)) * schuif * smoothstep(0.08, 0.22, nl);
  let diep = s.z - 0.012 / maat.z; let c = cos(draai * 6.2831853); let si = sin(draai * 6.2831853); let D = mat2x2f(c, si, -si, c);
  var som = 0.0; var tel = 0.0;
  // het eerste punt ligt midden in: anders glipt licht langs een vlak dat vlak naast de zonnestraal ligt
  ${schijf(zoek).map((q, i) => `{ let o = ${i ? `D * ${v2(q)} * maat.w` : 'vec2f(0.0)'}; let z = diep + dot(o, helling) - textureLoad(schaduwKaart, vec2i((s.xy + o) * ${SCHADUW}.0), k, 0); if (z > 0.0) { som += z; tel += 1.0; } }`).join('\n  ')}
  if (tel < 0.5) { return 1.0; }
  // Scheert de zon langs een gewelf, zoals onder de perronkap, dan ligt de zonnestraal maar een paar centimeter onder het dak. Een
  // bredere rand leest dan de zon boven het dak: lichte strepen aan de binnenkant. De ruimte is die van een boog met 8 m straal.
  let ruimte = (maat.y + 4.0 * nl * nl) * 0.9 / maat.x;
  let straal = clamp(som / tel * maat.z * 0.0047 * b.zonKleur.w / maat.x, 1.1 / ${SCHADUW}.0, min(maat.w, mix(maat.w, ruimte, schuif)));
  var licht = 0.0;
  ${middel(eerst)}
  if (tel > ${zoek}.0 - 0.5) { return licht / ${eerst.length}.0; }        // rondom dicht: dan ligt hier hooguit een smalle streep licht
  ${middel(rest)}
  return licht / ${lees}.0;
}
`;
};

// de kleur van de betrouwbaarheid: A, B, C of omgeving
export const KLASSEKLEUR = /* wgsl */`
fn klasseKleur(betr: f32, N: vec3f, V: vec3f) -> vec3f {
  let k = i32(clamp(betr + 0.5, 0.0, 3.0));
  let c = select(select(select(${v3(KLASSE[3])}, ${v3(KLASSE[2])}, k == 2), ${v3(KLASSE[1])}, k == 1), ${v3(KLASSE[0])}, k == 0);
  return c * ((0.45 + 0.55 * abs(dot(N, V))) * 0.9);
}
`;

const LICHT = KLASSEKLEUR + /* wgsl */`
const HELDER = vec3f(0.2126, 0.7152, 0.0722);
struct Stof { kleur: vec3f, ruw: f32, metaal: f32, spec: f32, f90: f32 };
struct Licht { diffuus: vec3f, glans: vec3f, omgeving: f32 };
fn schlick(f0: vec3f, f90: f32, vh: f32) -> vec3f { let f = exp2((-5.55473 * vh - 6.98316) * vh); return f0 * (1.0 - f) + f90 * f; }
fn verstrooid(f0: vec3f, f90: f32, dfg: vec2f) -> vec3f {
  let een = f0 * dfg.x + f90 * dfg.y; let rest = 1.0 - dfg.x - dfg.y; let gem = f0 + (1.0 - f0) * 0.047619;
  return een + een * gem / (1.0 - rest * gem) * rest;
}
fn beschijn(s: Stof, N: vec3f, V: vec3f, gebakken: vec3f, spiegel: vec3f, zonlicht: f32, dfg: vec2f) -> Licht {
  let dof = vec3f(s.spec);
  let f0 = mix(dof, s.kleur, s.metaal);
  let mat = s.kleur * (1.0 - s.metaal) * 0.31830989;
  let vd = verstrooid(dof, s.f90, dfg);
  let matLicht = gebakken * mat * (1.0 - vd);
  let glans = spiegel * mix(vd, verstrooid(s.kleur, s.f90, dfg), s.metaal);
  // Het vlak schermt omgevingslicht en doffe glans af. De zon heeft haar
  // eigen schaduwkaart. Spiegels en lampbollen blijven helder.
  var uit = Licht(matLicht, glans, dot(matLicht + glans * smoothstep(0.1, 0.65, s.ruw), HELDER));
  let L = b.zon.xyz; let nl = clamp(dot(N, L), 0.0, 1.0);
  if (nl * zonlicht > 0.0) {
    let H = normalize(L + V); let nh = clamp(dot(N, H), 0.0, 1.0); let vh = clamp(dot(V, H), 0.0, 1.0); let nv = clamp(dot(N, V), 0.0, 1.0);
    let E = b.zonKleur.rgb * (nl * zonlicht);
    let a = s.ruw * s.ruw; let a2 = a * a;
    let zicht_ = 0.5 / max(nl * sqrt(a2 + (1.0 - a2) * nv * nv) + nv * sqrt(a2 + (1.0 - a2) * nl * nl), 1e-6);
    let n1 = nh * nh * (a2 - 1.0) + 1.0;
    uit.glans += E * schlick(f0, s.f90, vh) * (zicht_ * 0.31830989 * a2 / (n1 * n1)) * (1.0 + f0 * (1.0 / (dfg.x + dfg.y) - 1.0));
    uit.diffuus += E * mat * (1.0 - schlick(dof, s.f90, vh));
  }
  return uit;
}
`;

// Overdekte plekken in de kijker (m): x van, z van, x tot, z tot. De hoge kap (tot midden in het gebouw), de lage kap langs het spoor, de kap
// van het middenperron en de tunnel; zie [bouwdeel.kappen], [bouwdeel.middenperron] en [bouwdeel.tunnel] in gebouw.toml.
const OVERDEKT = { hoog: [-58, -35.7, 54.6, -13.9], laag: [-165, -35.7, 185, -28], midden: [-155, -64.5, 185, -50.5], tunnel: [-41.3, -57, 12.3, -18.7] };
// De gevel aan het perron, en waar vandaan de rondom-beelden van het perron en de tunnel zijn gemaakt: zie [omgeving] in instellingen.toml.
const GEVEL = '-15.5', HART = { perron: ['10.0', '2.6', '-22.0'], tunnel: ['2.0', '-2.0', '-32.5'] };
/** De hal en het portaal, uit inhoud.json. Ze lopen tot het vlak van de deuren en de ruiten aan het plein (deur_z, gemeten in het model): de ene
 *  kant daarvan hoort bij de hal, de andere bij buiten. Als vaste getallen gingen ze mis zodra de gevel verschoof (hoofdmaten, #195). */
export function halMaten({ hal, omgeving }) {
  const [naast, portaal] = hal.deur_z.map((z) => z - 0.03), x = hal.x[1] + 0.07, f = (...a) => a.map((v) => v.toFixed(3)).join(', ');
  return `const HAL_VAK = vec4f(${f(-x, -15.1, x, naast)}); const PORTAAL_VAK = vec4f(${f(-5.8, naast - 0.13, 5.8, portaal)});
const HAL_HART = vec3f(${f(...omgeving.spiegel_binnen_m)}); const HAL_VAN = vec3f(${f(-x, hal.z[0], -15.1)}); const HAL_TOT = vec3f(${f(x, hal.z[1], -hal.y[0])});
`;
}
// De muren van de perrons aan weerszijden van het spoor (z), en hoe diep de tunnel daar begint: de rails en het ballastbed liggen erboven.
export const SPOOR = { van: -49.95, tot: -36.95, tunnel: -1.5 };
// Het deel van de tunnel onder het eerste perron, van muur tot muur (m): x, y, z van en tot. Onder het middenperron is het hetzelfde in spiegelbeeld,
// met de muren van de perrons (SPOOR) als spiegel; daartussen ligt het spoor erboven.
const TUNNELVAK = { van: '-0.5, -4.0, -36.95', tot: '4.5, -0.05, -28.0' };
// Het staande glas langs de kap van het middenperron (z), van onder- tot bovenkant (y), en welk deel van de zon erdoor komt: zie kapglas in licht.swift.
const KAPGLAS = { z: ['-51.04', '-63.96'], van: '4.51', tot: '5.91', deel: '0.41' };
const BOOG = { top: '9.93', hart: '(-22.16)', kromming: '0.0537' };
// De rozet boven het middelste venster aan het plein, met de driehoekjes glas onder de ring: vanaf deze hoogte, en zo ver uit het midden (m, in het model gemeten).
const ROZET = { van: '11.77', half: '1.05' };
// De wijzerplaat in de rozet staat er twee keer: aan de gevel en, zeven centimeter erachter, aan de kant van de hal. In het echt was er een (RAN F65727
// en F33161). De kijker tekent die aan de kant waar je staat; anders zie je door het glas een tweede ster, met witte glinsteringen als de zon schijnt.
// Het hart op het glas, en hoe ver het ijzer hoogstens van het hart en van het glas ligt (m, in het model gemeten).
const PLAAT = { hart: '0.0, 12.98', glas: '1.89', straal: '1.1', diep: '0.1' };
// De kleur van hemellicht dat al tegen muren en vloeren kaatste, bij helderheid 1: het gemiddelde uit het lichtprogramma (licht.swift).
const HEMELKLEUR = '0.861, 1.023, 1.177';
const vak4 = (n) => `vec4f(${OVERDEKT[n].map((x) => x.toFixed(2)).join(', ')})`;
// Hoeveel daglicht mist vangt achter het station, tegen 1 in de open lucht: `vast` diep onder de kappen, en daarbij drie vloeiende stappen (hart en breedte in m, langs z): op naar het
// spoor, neer onder het middenperron, en op naar het land erachter. Gemeten in het model: de gemiddelde helderheid rondom op 155 plekken, met de lucht van een mistige dag. De
// kromme wijkt daar gemiddeld 0,01 van af. In de tunnel is het 0,004. Langs het perron is het verloop bijna overal gelijk, dus x telt niet mee.
export const KAPLICHT = { vast: 0.032, sterk: [1.05, -0.91, 1.138], hart: [-38.275, -48.25, -66.649], breed: [3.978, 3.213, 4.146], tunnel: 0.004 };
// Waar dat geldt (x, z van en tot, en de hoogte van de kap): boven het spoor en onder de lage kap; onder het middenperron en vlak erachter; onder de hoge kap, met zijn ruitenwand en de nissen
// in de kopgevels; en in de gebouwen aan weerszijden daarvan, met de doorgang bij x 90 tot 95. Hoger is het open lucht. Neem de vakken liever te ruim dan te krap: wat er net buiten valt telt
// als open lucht, en dan staat daar wit licht. gereedschap/weerproef/toets_mist.mjs loopt alle randen na. Het dak van het middenperron begint pas bij x -155,5. Toch begint zijn vak gelijk
// met dat ernaast: anders staat er aan het eind een rechte rand in de lucht. Aan de zuidkant is het vak van de lage kap 2,7 m te breed, want aan de noordkant is die kap dat ook.
export const KAPRUIMTE = [[-165, -50.5, 185, -25.9, 6.2], [-165, -69, 185, -50.5, 8.7], [-58.5, -29, 55.2, -15.1, 10.1], [-95.2, -29, 95.2, -15.6, 7.6]];
// Hoe hoog de rand van het dak ligt aan de kant van het spoor (m): van het middenperron, van de hoge kap en van de gebouwen ernaast. Komt een kijklijn daar hoger binnen, dan gaat hij over het dak heen
// en niet eronderdoor. Zonder dat stond er een rechte schuine lijn in de mist op de gevel en de torens erachter.
export const KAPRAND = { midden: 6, hoog: 7.45, naast: 6.2 };
const kapRij = (k) => `vec4f(${KAPRUIMTE.map((r) => r[k].toFixed(2)).join(', ')})`;
// De tunnel met zijn trap en hellingen, van onder de vloer tot het perron. Boven de tunnel ligt ook het spoor: wat daar hoger dan `grond` ligt is buiten. Het vak loopt door tot het eind van de hellingen op het
// middenperron. Naast de tunnel van het eerste perron zit daar alleen grond in.
export const TUNNELRUIMTE = [[-54, -6, -64.2], [58, -0.1, -18.7]], GROND = { rails: -1, spoor: -1.3, perron: -0.1 };
// De vleugels van het station, van gevel tot gevel en tot de dakgoot (gemeten in het hoogteraster): net als in de hal hangt daar geen mist, dus ook niet achter hun ruiten.
export const VLEUGELS = [[-57.5, -1, -15.1], [54.2, 7.2, -1.8]];
const getallen = (a) => `vec3f(${a.map((x) => x.toFixed(3)).join(', ')})`;
/** Mist langs een kijklijn. De mist zelf is overal even dicht, maar wat hij aan licht vangt niet: boven het spoor is hij wit, onder een kap bijna donker. */
export const MISTWEG = /* wgsl */`
fn kapLicht(z: f32) -> f32 { let u = (${getallen(KAPLICHT.hart)} - z) / ${getallen(KAPLICHT.breed)}; return ${KAPLICHT.vast} + dot(${getallen(KAPLICHT.sterk)}, 0.5 + 0.5 * u / sqrt(1.0 + u * u)); }
/** Opgeteld langs z: het verschil tussen twee plekken, gedeeld door hun afstand, is het gemiddelde ertussen. Voor vier plekken tegelijk. */
fn kapSom(z: vec4f) -> vec4f {
  var som = ${KAPLICHT.vast} * z;
  ${KAPLICHT.sterk.map((s, k) => `{ let u = (${KAPLICHT.hart[k]} - z) * ${(1 / KAPLICHT.breed[k]).toFixed(5)}; som -= ${(0.5 * s * KAPLICHT.breed[k]).toFixed(5)} * (u + sqrt(1.0 + u * u)); }`).join(' ')}
  return som;
}
/** Het stuk (m, van en tot) van de lijn vanuit het oog in richting d dat in deze doos ligt. Ligt hij ernaast, dan is het einde niet verder dan het begin. */
fn inDoos(d: vec3f, van: vec3f, tot: vec3f, eind: vec2f) -> vec2f {
  let q = select(d, vec3f(1e-5), abs(d) < vec3f(1e-5)); let s = (van - b.oog.xyz) / q; let t = (tot - b.oog.xyz) / q; let voor = min(s, t); let na = max(s, t);
  return vec2f(max(max(voor.x, max(voor.y, voor.z)), eind.x), min(min(na.x, min(na.y, na.z)), eind.y));
}
/** Ligt dit punt in de tunnel? */
fn inTunnel(p: vec3f) -> bool {
  return all(p > ${getallen(TUNNELRUIMTE[0])}) && all(p < ${getallen(TUNNELRUIMTE[1])}) && (p.y < ${GROND.spoor.toFixed(1)} || p.z < ${(SPOOR.van - 0.15).toFixed(2)} || p.z > ${(SPOOR.tot + 0.15).toFixed(2)});
}
/** Alles bij elkaar, tussen deze afstanden van het oog. Sla dit ook bij helder weer of dichtbij niet over: onder een kap is het zo donker dat een duizendste van het licht buiten al een waas geeft. */
fn mistTekort(d: vec3f, eind: vec2f, vrij: f32) -> f32 {
  let ver = b.oog.xyz + d * eind.y; var som = 0.0; var bodem = ${GROND.rails.toFixed(1)};
  if (ver.z > ${KAPRUIMTE[2][3]} && b.oog.z > ${KAPRUIMTE[2][3]}) { return 0.0; }       // aan de pleinkant
  if (inTunnel(b.oog.xyz) || inTunnel(ver)) {
    let t = inDoos(d, ${TUNNELRUIMTE.map(getallen).join(', ')}, eind); bodem = ${GROND.perron.toFixed(1)};
    som = ${(1 - KAPLICHT.tunnel).toFixed(3)} * max(exp(-max(t.x - vrij, 0.0) * b.mist.w) - exp(-max(t.y - vrij, 0.0) * b.mist.w), 0.0);
  }
  // De vier vakken in een keer. Onder een kap door kom je zonder open stuk ertussen bij de volgende, dus het is een lijn van de eerste tot de laatste.
  let q = 1.0 / select(d, vec3f(1e-5), abs(d) < vec3f(1e-5)); let o = b.oog.xyz;
  let x0 = (${kapRij(0)} - o.x) * q.x; let x1 = (${kapRij(2)} - o.x) * q.x; let y0 = vec4f((bodem - o.y) * q.y); let y1 = (${kapRij(4)} - o.y) * q.y; let z0 = (${kapRij(1)} - o.z) * q.z; let z1 = (${kapRij(3)} - o.z) * q.z;
  let voor = max(max(min(x0, x1), min(y0, y1)), max(min(z0, z1), vec4f(eind.x))); var na = min(min(max(x0, x1), max(y0, y1)), min(max(z0, z1), vec4f(eind.y)));
  // over het dak heen: van het spoor af gezien komt de lijn boven de dakrand binnen
  let rand = vec3f(z1.y, z0.zw); let over = (rand > vec3f(eind.x)) & (rand < vec3f(eind.y)) & (o.y + d.y * rand > ${getallen([KAPRAND.midden, KAPRAND.hoog, KAPRAND.naast])}) & (vec3f(-1.0, 1.0, 1.0) * d.z > vec3f(0.0));
  na = select(na, vec4f(-1.0), vec4<bool>(false, over));
  let begin = select(vec4f(1e9), voor, na > voor); let slot = select(vec4f(0.0), na, na > voor); let van = min(min(begin.x, begin.y), min(begin.z, begin.w)); let lang = max(max(slot.x, slot.y), max(slot.z, slot.w)) - van;
  if (lang > 0.0) {
    // in drie stukken: wat dichtbij is telt zwaarder
    let t = van + lang * vec4f(0.0, 0.2, 0.5, 1.0); let z = o.z + d.z * t; let blijft = exp(-max(t - vrij, vec4f(0.0)) * b.mist.w);
    var licht: vec3f;
    if (abs(d.z) * lang > 0.2) { let s = kapSom(z); licht = (s.yzw - s.xyz) / (z.yzw - z.xyz); } else { licht = vec3f(kapLicht(z.y)); }
    som += dot(1.0 - licht, blijft.xyz - blijft.yzw);
  }
  return som;
}
/** Vanaf hier telt de mist (m vanaf het oog). In een spiegelbeeld is dat pas vanaf de vloer of de ruit: de weg daarheen komt er in het gewone beeld bij. */
fn mistBegin(d: vec3f) -> f32 {
  if (b.vlak.y > 1.5 && b.vlak.y < 2.5) { return max((b.vlak.x - b.oog.y) / max(d.y, 1e-4), 0.0); }
  if (b.vlak.y > 2.5 && any(b.snij.xyz != vec3f(0.0))) {
    return max((b.snij.w - dot(b.oog.xyz, b.snij.xyz)) / max(dot(d, b.snij.xyz), 1e-4), 0.0);
  }
  return 0.0;
}
`;
/** Een punt van het model in de mist; heeft halMaten nodig. deel: hoeveel van de verte dit vlak bedekt; een ruit laat het meeste door. In de hal en de vleugels hangt geen mist. */
export const MIST = MISTWEG + /* wgsl */`
fn inMist(k: vec3f, plek: vec3f, deel: f32) -> vec3f {
  if (b.mist.w <= 0.0) { return k; }
  let ver = distance(plek, b.oog.xyz); let d = (plek - b.oog.xyz) / max(ver, 1e-4); let eind = vec2f(min(mistBegin(d), ver), ver);
  var droog = 0.0;
  if (max(plek.z, b.oog.z) > HAL_VAN.z) {
    let hal = inDoos(d, HAL_VAN, HAL_TOT, eind); let vleugel = inDoos(d, ${VLEUGELS.map(getallen).join(', ')}, eind); droog = max(max(hal.y - hal.x, vleugel.y - vleugel.x), 0.0);
  }
  let door = exp(-(ver - eind.x - droog) * b.mist.w);
  return k * door + b.mist.rgb * (deel * max(1.0 - door - mistTekort(d, eind, eind.x + select(0.0, droog, b.oog.z > HAL_VAN.z)), 0.0));
}
`;

/** De kleur van gloeilicht, bij helderheid 1. Dezelfde als in de bak. */
export const LAMP = (() => { const k = [1.62, 0.92, 0.32], l = k[0] * 0.2126 + k[1] * 0.7152 + k[2] * 0.0722; return k.map((x) => x / l); })();
export const RONDOM = ['buiten', 'plein', 'binnen', 'perron', 'tunnel', 'helling'];
// De ruimten achter het station krijgen in het levende weer een beeld van nu (ruimten.js). Inclusief spoor, middenperron, de plaatselijke kaart en één vrije laag.
export const RUIMTEN = ['perron', 'tunnel', 'helling', 'spoor', 'midden'], LAGEN = RONDOM.length + 4;
/** Golfplaat: zoveel golven gaan er in de breedte van een tegel. Bij de kappen twee platen van 0,638 m met elk zeven golven ([bouwdeel.kappen.dek] in gebouw.toml, kapdak in instellingen.toml). */
export const GOLVEN = { kapdak: 14 };
/** Zo schuin staat een golf van 91 mm breed en 32 mm diep gemiddeld: de sinus, in het kwadraat. Dat is 35 graden, en zo is het ook in de textuur gemeten. */
const GOLF = (1 - 1 / Math.sqrt(1 + (Math.PI * 0.032 / 0.0911) ** 2)).toFixed(4);
const GROEP = /* wgsl */`
const WATER_F0 = ${WATER_F0.toFixed(7)};
struct Groep {
  kleur: vec4f,       // w: ruwheid
  gloed: vec4f,       // w: metaal
  schaal: vec4f,      // opslag van het licht: donkerste waarde en bereik (stops); welk rondom-beeld, textuur aanwezig
  maat: vec4f,        // bij glas: golving, dikte gemodelleerd. Anders: tegel (m), aantal stenen langs en omhoog. Zonder stenen: aantal golven langs, van golfplaat (GOLVEN)
  steen: vec4f,       // lengte, rijhoogte (m), even rijen, stenen per blok keperverband
  onrust: vec4f,      // golf (m), spreiding van rijhoogte, steenlengte en verband. Zonder stenen: 1 voor een lampbol buiten, 2 voor een wijzerplaat
  scheef: vec4f,      // scheve zijden (m), fijnheid van de golf (per m), dof (0: glanst als gebakken, 1: kaatst niet als een vlak, zoals gras), gloed aan de rand van een lampbol
  zon: vec4f,         // kleur van het weerkaatste zonlicht, bij helderheid 1; w: zoveel van de kleur van zijn tegel houdt een verweerd vlak over
  extra: vec4f,       // 1 / het deel van de kleur dat vuil en roet gemiddeld overlaten; van matte kleur naar hele kleur (metaal); matglas: deel dat erdoorheen schijnt; bij glas 1: tweede ruit, bij ijzer 1 of 2: hier zit de wijzerplaat van de rozet bij, die van de hal of die van de gevel. z bij bestrating met plassen: de maat van een punt van de lichtkaart
  optiek: vec4f,      // x: F0 van het diëlektricum, y: mag nat worden
};
@group(1) @binding(0) var<uniform> g: Groep;
@group(1) @binding(1) var tKleur: texture_2d<f32>;
@group(1) @binding(2) var tNr: texture_2d<f32>;
@group(1) @binding(3) var tLm: texture_2d<f32>;
@group(1) @binding(4) var tLmZon: texture_2d<f32>;
@group(0) @binding(7) var tDfg: texture_2d<f32>;
@group(0) @binding(8) var herhaal: sampler;
@group(0) @binding(9) var klem: sampler;
@group(0) @binding(10) var rondom: texture_cube_array<f32>;      // in de volgorde van RONDOM
@group(0) @binding(11) var tRuit: texture_2d_array<f32>;          // gedeelde glasvlakken (rondkijk.js)
@group(0) @binding(17) var tVloer: texture_2d<f32>;               // het spiegelbeeld in de vloer (spiegel.js), van scherp naar wazig; alfa: 1 / (1 + afstand)
const HAL = ${RONDOM.indexOf('binnen')}; const PERRON = ${RONDOM.indexOf('perron')}; const TUNNEL = ${RONDOM.indexOf('tunnel')}; const HELLING = ${RONDOM.indexOf('helling')}; const SPOOR = ${RONDOM.length}; const MIDDEN = ${RONDOM.length + 1};
// Het berekende licht is opgeslagen als logaritme: in een donkere hoek is een stap dan even fijn als in de zon. Erbij staat welk deel
// weerkaatst zonlicht is, want dat verdwijnt als het bewolkt raakt. De kleur van dat zonlicht is een gemiddelde per onderdeel. Komt bijna al
// het licht van de zon, dan is wat er na aftrek overblijft vooral de fout in dat gemiddelde: witte muren werden bij bewolkt weer groenblauw.
// Hoe meer zon, hoe meer het hemellicht daarom de kleur krijgt die het gemiddeld heeft. Bij elkaar blijven hemel en zon het berekende licht.
struct Bak { hemel: vec3f, zon: vec3f };
fn splits(totaal: vec3f, deelZon: f32) -> Bak {
  let l = dot(totaal, HELDER); let niet = 1.0 - deelZon; let zeker = niet * niet / (niet * niet + 0.5 * deelZon * deelZon);
  let hemel = min(mix(vec3f(${HEMELKLEUR}) * (l * niet), max(totaal - g.zon.rgb * (l * deelZon), vec3f(0.0)), zeker), totaal);
  return Bak(hemel, totaal - hemel);
}
fn uitKaart(v: vec3f, deelZon: f32) -> Bak { return splits(exp2(g.schaal.x + v * g.schaal.y), deelZon); }
fn uitPunt(v: vec3f, deelZon: f32) -> Bak {      // helderheid, en het deel rood en groen van de kleur
  let k = vec3f(v.yz, max(1.0 - v.y - v.z, 0.0));
  return splits(k * (exp2(g.schaal.x + v.x * g.schaal.y) / max(dot(k, HELDER), 1e-3)), deelZon);
}
/** 1 in het vak (x van, z van, x tot, z tot), 0 erbuiten, met een zachte rand. */
fn vak(p: vec2f, v: vec4f, rand: f32) -> f32 { let d = min(p - v.xy, v.zw - p); return smoothstep(-rand, rand, min(d.x, d.y)); }
/** Welk rondom-beeld hoort hier: dat van het onderdeel zelf, of dat van de hal, een perronkap of de tunnel? Daar spiegelt niet de open hemel van
 *  het plein. Een deur of ruit tussen hal en buiten hoort bij de kant vanwaar je hem ziet: kijk dus een stukje voor het vlak. Aan de rand van
 *  een kap kiest elk beeldpunt met ruis; het opstapelen van beelden maakt daar een verloop van. */
fn omgeving(plek: vec3f, N: vec3f, V: vec3f, ruis: f32) -> i32 {
  let eigen = i32(g.schaal.z); let p = plek.xz; let voor = plek + N * 0.4 + V * 0.3;
  if (eigen == HAL) { return HAL; }
  if (abs(p.x) < 15.7 && p.y > -15.9 && p.y < 3.1) {
    if (voor.y > 0.1 && voor.y < 11.9 && max(vak(voor.xz, HAL_VAK, 0.02), vak(voor.xz, PORTAAL_VAK, 0.02)) > 0.5) { return HAL; }
  }
  if (p.y > ${(OVERDEKT.hoog[3] + 1.5).toFixed(1)}) { return eigen; }       // de hele voorkant
  let dek = select(0.0, ${SPOOR.tunnel.toFixed(1)}, voor.z > ${SPOOR.van} && voor.z < ${SPOOR.tot});
  if (vak(p, ${vak4('tunnel')}, 1.0) * (1.0 - smoothstep(dek - 0.6, dek + 0.6, plek.y)) > ruis) { return select(TUNNEL, HELLING, p.x < 2.0 * ruis - 3.0 && !(voor.z > ${SPOOR.van} && voor.z < ${SPOOR.tot})); }      // de hellingen naar het daglicht liggen links
  let boog = max(${BOOG.top} - ${BOOG.kromming} * (p.y - ${BOOG.hart}) * (p.y - ${BOOG.hart}), 7.4);      // onderkant van de hoge kap: rond, van muur tot spoor
  let laag = max(vak(p, ${vak4('laag')}, 1.5), vak(p, ${vak4('midden')}, 1.5)) * (1.0 - smoothstep(8.0, 9.5, plek.y));
  let kap = max(vak(p, ${vak4('hoog')}, 1.5) * (1.0 - smoothstep(boog + 0.15, boog + 0.6, plek.y)), laag) * (1.0 - smoothstep(0.1, 0.5, N.y) * smoothstep(3.0, 4.0, plek.y));
  if (b.ruimteStand.z < 0.5) { return select(eigen, PERRON, kap > ruis); }
  // hoog aan een dak of een muur is wat er bij de rails te zien is niet meer wat je daar ziet
  return select(select(eigen, SPOOR, plek.y < 8.0 && vanNu(SPOOR)), select(PERRON, MIDDEN, p.y < ${((SPOOR.van + SPOOR.tot) / 2).toFixed(2)} && vanNu(MIDDEN)), kap > ruis);
}
/** De beelden van buiten, van het plein en van de hal leven mee (Spiegels in lucht.js); de andere worden als geheel lichter of donkerder. */
fn weerDeel(waar: i32) -> vec3f { return select(b.weerSpiegel.rgb, vec3f(1.0), waar <= HAL); }
/** Onder de kap staat in het spiegelbeeld een perron in de avondzon. Wat daar warm van kleur is en lichter dan steen onder de lucht alleen kan zijn, ving die
 *  zon: dat deel gaat eraf, en komt terug als de zon weer zo staat. Dezelfde som als LEVEND in lucht.js. De lucht zelf is koel van kleur en telt niet mee. */
fn naarNu(k: vec3f, waar: i32) -> vec3f {
  if (b.weerZon.w < 0.5 || waar < PERRON) { return k * weerDeel(waar); }
  let l = dot(k, HELDER); let warm = smoothstep(0.0, 0.3, (k.r - k.b) / max(l, 1e-5)); let hemel = b.hemelVlak.rgb * 0.5;
  let ving = warm * clamp((l * 3.14159 / 0.3 - dot(hemel, HELDER)) / max(dot(b.bakZon.rgb, HELDER), 1e-4), 0.0, 1.0);
  let nu = k * (hemel * b.weerSpiegel.rgb + b.bakZon.rgb * b.weerZon.rgb * (ving * b.bakZon.w)) / (hemel + b.bakZon.rgb * ving);
  // de lage zon kleurde ook wat zijn licht weer van de stenen kreeg: haal daar de meeste kleur weg (0,8 op het oog, C). Donkere
  // stenen onder de kap houden hun kleur
  let zonNu = b.bakZon.w * min(dot(b.weerZon.rgb, HELDER), 1.0);
  return mix(nu, vec3f(dot(nu, HELDER)), 0.8 * warm * smoothstep(0.1, 0.5, l * 3.14159 / 0.3 / dot(hemel, HELDER)) * (1.0 - zonNu));
}
/** Heeft deze ruimte een beeld van nu? */
fn vanNu(waar: i32) -> bool { return waar >= PERRON && b.ruimteStand.z > 0.5 && b.ruimte[waar - PERRON].w >= 0.0; }
/** Zo'n beeld in richting r. Is er net een nieuw beeld, dan telt het oude nog even mee, in zijn eigen richting (oud): het is ergens anders gemaakt. */
fn uitRuimte(r: vec3f, oud: vec3f, wazig: f32, waar: i32) -> vec3f {
  let i = waar - PERRON; let nu = textureSampleLevel(rondom, klem, r, i32(b.ruimte[i].w), wazig).rgb * b.ruimteDeel[i / 4][i % 4];
  if (i != i32(b.ruimteStand.x)) { return nu; }
  let laag = i32(b.ruimteOud.w);
  let was = textureSampleLevel(rondom, klem, oud, laag, wazig).rgb;
  if (b.ruimteStand.w < 0.0) { return mix(naarNu(was, laag), nu, b.ruimteStand.y); }
  return mix(was * b.ruimteStand.w, nu, b.ruimteStand.y);
}
fn rond(r: vec3f, wazig: f32, waar: i32) -> vec3f { if (vanNu(waar)) { return uitRuimte(r, r, wazig, waar); } return naarNu(textureSampleLevel(rondom, klem, r, waar, wazig).rgb, waar); }
/** Onder het middenperron is de tunnel het spiegelbeeld van het deel onder het eerste perron, waar de beelden van de tunnel en de helling zijn gemaakt. */
fn omgekeerd(plek: vec3f, waar: i32) -> vec3f { return vec3f(1.0, 1.0, select(1.0, -1.0, (waar == TUNNEL || waar == HELLING) && plek.z < ${((SPOOR.van + SPOOR.tot) / 2).toFixed(2)})); }
/** Een rondom-beeld is op één plek gemaakt (hart). Vanaf een andere plek zie je de rand van de kap of de overkant van de hal onder een andere hoek:
 *  volg de straal tot de doos om die ruimte (van, tot), en kijk vanuit het hart naar dat punt. */
fn vanuit(plek: vec3f, r: vec3f, waar: i32) -> vec3f {
  if (waar == TUNNEL) {
    let van = vec3f(${TUNNELVAK.van}); let tot = vec3f(${TUNNELVAK.tot});
    let hier = clamp(vec3f(plek.xy, select(plek.z, ${(SPOOR.van + SPOOR.tot).toFixed(2)} - plek.z, omgekeerd(plek, waar).z < 0.0)), van + 0.05, tot - 0.05);
    let q = select(r, vec3f(1e-4), abs(r) < vec3f(1e-4)); let t = (select(van, tot, q > vec3f(0.0)) - hier) / q;
    return hier + r * max(min(t.x, min(t.y, t.z)), 0.3) - vec3f(${HART.tunnel.join(', ')});
  }
  if (waar != HAL && (waar != PERRON || plek.z < ${vak4('laag')}.y)) { return r; }
  // langs het perron is overal hetzelfde te zien, dus daar telt alleen de afstand tot de gevel, het spoor, de vloer en het dak
  let p = waar == PERRON; let hart = select(HAL_HART, vec3f(plek.x, ${HART.perron.slice(1).join(', ')}), p);
  let van = select(HAL_VAN, vec3f(plek.x - 1e4, 0.0, ${vak4('laag')}.y), p);
  let tot = select(HAL_TOT, vec3f(plek.x + 1e4, 9.0, ${GEVEL}), p);
  let q = select(r, vec3f(1e-4), abs(r) < vec3f(1e-4)); let t = (select(van, tot, q > vec3f(0.0)) - plek) / q;
  return plek + r * max(min(t.x, min(t.y, t.z)), 0.3) - hart;
}
/** Hetzelfde voor een beeld van nu: de doos om het perron, het spoor of het middenperron, en de plek waar het beeld is gemaakt. */
fn vanuitHart(plek: vec3f, r: vec3f, waar: i32, hart: vec3f) -> vec3f {
  if (waar == TUNNEL || waar == HELLING) { return vanuit(plek, r, waar); }
  var van = vec3f(-1e4, 0.6, ${vak4('laag')}.y); var tot = vec3f(1e4, 9.0, ${GEVEL});
  if (waar == MIDDEN) { van.z = ${vak4('midden')}.y; tot = vec3f(1e4, 7.0, ${vak4('midden')}.w); }
  if (waar == SPOOR) { van = vec3f(-1e4, -0.75, ${SPOOR.van}); tot = vec3f(1e4, 1e3, ${SPOOR.tot}); }
  if (plek.z < van.z || plek.z > tot.z) { return r; }        // verder weg klopt die doos niet
  let hier = clamp(plek, van + 0.02, tot - 0.02); let q = select(r, vec3f(1e-4), abs(r) < vec3f(1e-4)); let t = (select(van, tot, q > vec3f(0.0)) - hier) / q;
  // Lange perronkappen herhalen zich langs x. Een opname van ver weg
  // zou vrijwel de hele kap in één streep aan de horizon trekken. Beperk
  // daarom de verschuiving langs het spoor geleidelijk tot zes meter.
  var vanaf = hier - hart;
  vanaf.x *= inverseSqrt(1.0 + vanaf.x * vanaf.x / 36.0);
  return vanaf + r * max(min(t.x, min(t.y, t.z)), 0.3);
}
// Plaatselijke correctie voor de pleinzijde. Laat het beeld aan de rand
// en op de andere zijde van het glas over aan de gewone omgevingskaart.
fn bijGlas(p: vec3f, r: vec3f, N: vec3f, ruw: f32, wazig: f32) -> vec4f {
  let hart = b.vrij[2].xyz;
  let d = p - hart;
  let zijde = dot(p, b.snij.xyz) - b.snij.w;
  let gewicht = b.vrij[0].z * (1.0 - smoothstep(1.3, 3.2, length(d))) *
    smoothstep(-0.15, -0.02, zijde) * smoothstep(0.05, 0.4, dot(N, b.snij.xyz)) *
    smoothstep(0.0, 0.28, dot(r, b.snij.xyz)) * (1.0 - smoothstep(0.25, 0.52, ruw));
  if (gewicht <= 0.0) { return vec4f(0.0); }
  // Buiten staat het gereflecteerde object zelden op een vaste dooswand.
  // Houd de straal hier recht. De gedeelde vlakopname gebruikt wél diepte.
  let k = textureSampleLevel(rondom, klem, r, i32(b.vrij[2].w), wazig).rgb;
  return vec4f(k * b.vrij[0].w, gewicht);
}
fn spiegeling(plek: vec3f, V: vec3f, N: vec3f, ruw: f32, waar: i32) -> vec3f {
  let r = normalize(mix(reflect(-V, N), N, ruw * ruw)) * omgekeerd(plek, waar);
  // Een dof vlak vangt licht uit een brede bundel. Die in zijn geheel verschuiven naar één punt op de rand van de ruimte legt hem te vaak op de
  // open lucht aan de horizon: onder de kappen en tegen het plafond van de tunnel glansde het dan tot acht keer te sterk (gemeten tegen Blender).
  let recht = smoothstep(0.2, 0.5, ruw); let wazig = 5.0 * ruw * (2.0 - ruw);
  if (vanNu(waar)) {
    let nu = normalize(mix(normalize(vanuitHart(plek, r, waar, b.ruimte[waar - PERRON].xyz)), r, recht)); var oud = nu;
    if (waar - PERRON == i32(b.ruimteStand.x)) {
      let vorig = select(waar, PERRON, waar == MIDDEN && b.ruimteDeel[1].y > 0.5);
      var richting = vanuitHart(plek, r, vorig, b.ruimteOud.xyz);
      if (b.ruimteStand.w < 0.0) { richting = vanuit(plek, r, i32(b.ruimteOud.w)); }
      oud = normalize(mix(normalize(richting), r, recht));
    }
    return uitRuimte(nu, oud, wazig, waar);
  }
  let ver = rond(normalize(mix(normalize(vanuit(plek, r, waar)), r, recht)), wazig, waar);
  if (waar < HAL && b.vrij[0].z > 0.0 && b.vlak.y < 1.5 && ruw < 0.52) {
    let vlakbij = bijGlas(plek, r, N, ruw, wazig);
    return mix(ver, vlakbij.rgb, vlakbij.w);
  }
  return ver;
}
/** Hoe fel een lampbol en een wijzerplaat zelf zijn. In de bak is het dag en zijn ze wit. In het donker geeft een bol gloeilicht. Een wijzerplaat heeft dan alleen
 *  een lamp erachter: een paar keer zo licht als een verlicht raam (0,008; aanname). Recht gezien is alles boven 1 wit, maar in een natte straat telt het verschil. */
fn gloedNu() -> vec3f {
  if (b.weerZon.w < 0.5 || g.onrust.x < 0.5) { return g.gloed.rgb; }
  let lamp = vec3f(${LAMP.map((v) => v.toFixed(4)).join(', ')}); let hemel = dot(b.hemelVlak.rgb * b.hemelDeel.rgb, HELDER);
  if (g.onrust.x > 1.5) { return g.gloed.rgb * min(hemel / dot(b.hemelVlak.rgb, HELDER), 1.0) + lamp * 0.008; }
  return mix(lamp * dot(g.gloed.rgb, HELDER), g.gloed.rgb, smoothstep(0.25, 0.5, hemel));
}
/** Wat een liggende steen of een plas spiegelt, uit het echte spiegelbeeld (spiegel.js). w: hoeveel dat telt; de rest komt uit het rondom-beeld. */
fn vloerspiegel(plek: vec3f, V: vec3f, N: vec3f, Nv: vec3f, ruw: f32, water: f32, dob: f32) -> vec4f {
  if (water <= 0.0 || b.vlak.y <= 0.0 || b.vlak.y > 1.5) { return vec4f(0.0); }
  var past = b.vlak.y * smoothstep(0.0, 0.08, water) * smoothstep(0.9, 0.97, Nv.y) * (1.0 - smoothstep(0.25, 0.45, abs(plek.y - b.vlak.x))) * (1.0 - smoothstep(b.vlak.w - 0.18, b.vlak.w, ruw));
  if (past <= 0.0) { return vec4f(0.0); }
  let onder = b.vrij[1].xyz; let heen = distance(plek, onder);
  // Hoe ver staat wat je ziet? Eerst recht gespiegeld, daarna in de richting waarin deze steen of dit golfje kaatst.
  var ver = 1.0;
  for (var i = 0; i < 2; i++) {
    var r = reflect(-V, select(N, Nv, i == 0)); r = normalize(vec3f(r.x, max(r.y, 0.01), r.z));
    let uv = opSpiegel(plek + r * ver).xy;
    ver = max(1.0 / max(textureSampleLevel(tVloer, klem, uv, select(1.0, 2.0, i == 0)).a, 1e-4) - 1.0 - heen, 0.02);
  }
  // Bij een zuilvoet in de hal mengt een verkleinde spiegelkaart de zuil met
  // ramen erachter. Neem daar de echte diepte. Een kleine stap naar het oog
  // houdt de meting voor de snijrand van het spiegelvlak met de voet.
  var raak = vec4f(0.0);
  if (b.vlak.x > 0.5) {
    let vlakbij = textureSampleLevel(tVloer, klem, opSpiegel(plek + vec3f(V.x, 0.0, V.z) * 0.012).xy, 0.0);
    let afstand = max(1.0 / max(vlakbij.a, 1e-4) - 1.0 - heen, 0.0);
    let deel = 1.0 - smoothstep(0.055, 0.17, afstand);
    ver = mix(ver, min(ver, afstand), deel);
    raak = vec4f(vlakbij.rgb, deel);
  }
  // Een ruwe steen kaatst een bundel terug: hoe verder weg iets staat, hoe waziger het wordt. Laag over de straat gekeken is die bundel veel hoger dan breed: dat
  // geeft de lange strepen onder een lamp. In de hoogte daarom acht metingen, verdeeld zoals ruwe steen kaatst (GGX), en in de breedte een waziger beeld.
  let a = ruw * ruw; let punten = 2.0 * ver / (ver + heen) * b.vlak.z; let keer = select(i32(b.vrij[0].y), 1, a * punten < 0.7);
  let T = normalize(V - N * dot(N, V) + vec3f(1e-5, 0.0, 0.0)); var som = vec4f(0.0); var binnen = 0.0;
  for (var i = 0; i < keer; i++) {
    // de verste stralen blijven weg: die raken een felle lamp soms wel en soms niet, en dat geeft korrels
    let u = select(((f32(i) + dob) * (2.0 / f32(keer)) - 1.0) * 0.92, 0.0, keer == 1); let x = a * u / sqrt(1.0 - u * u);
    let H = normalize(N + T * x); let r = reflect(-V, H); let nl = dot(r, Nv); let vh = dot(V, H); if (min(nl, min(vh, r.y)) <= 0.001) { continue; }
    let telt = vh * (WATER_F0 + (1.0 - WATER_F0) * pow(1.0 - vh, 5.0)) * 2.0 * nl / (nl + sqrt(a * a + (1.0 - a * a) * nl * nl));
    let q = opSpiegel(plek + r * ver); let rand = min(q.xy, 1.0 - q.xy); let s = sqrt(a * a + x * x);
    let trap = log2(max(max(1.28 * s * vh, 0.16 * s * s * s / (a * a)) * punten, 1.0));
    som += vec4f(textureSampleLevel(tVloer, klem, q.xy, trap).rgb, 1.0) * telt; binnen += telt * smoothstep(0.0, 0.03, min(rand.x, rand.y)) * q.z;
  }
  let rgb = mix(som.rgb / max(som.w, 1e-6), raak.rgb, raak.a);
  return vec4f(rgb / b.vrij[1].w, past * binnen / max(som.w, 1e-4));
}
/** Waar een punt in het spiegelbeeld staat. z: 1 als het voor de camera ligt. */
fn opSpiegel(p: vec3f) -> vec3f { let q = b.spiegelVp * vec4f(p, 1.0); return vec3f(vec2f(0.5, -0.5) * q.xy / q.w + 0.5, step(0.0, q.w)); }
/** Licht van achter het eigen vlak telt niet mee, ook als het reliëf een kantje daarheen draait. */
fn horizon(V: vec3f, N: vec3f, Nv: vec3f) -> f32 { let h = clamp(1.0 + dot(reflect(-V, N), Nv), 0.0, 1.0); return h * h; }
/** De schaduwkaart kent alleen open of dicht. Glas houdt een deel van de zon tegen: het glas-in-lood van de hal, en de ruiten langs de middenkap. */
fn doorGlas(plek: vec3f, waar: i32) -> f32 {
  var deel = select(1.0, 0.74, waar == HAL);
  for (var i = 0; i < 2; i++) {
    let t = (select(${KAPGLAS.z[0]}, ${KAPGLAS.z[1]}, i == 1) - plek.z) / b.zon.z; let y = plek.y + t * b.zon.y;
    if (t > 0.03 && y > ${KAPGLAS.van} && y < ${KAPGLAS.tot}) { deel *= ${KAPGLAS.deel}; }
  }
  return deel;
}
`;

const VERVOER = (extra) => /* wgsl */`
struct Naar {
  @builtin(position) pos: vec4f,
  @location(0) plek: vec3f,
  @location(1) n: vec3f,
  @location(2) uv: vec2f,
  @location(3) a: vec4f,          // lichtkaart: plek in xy; licht per punt: zie uitPunt; w: betrouwbaarheid
  ${extra.wand === 'voet' ? '@location(6) plintkop: f32, @location(7) plintsteen: f32,' : extra.wand === 'kalk' ? '@location(6) bies: f32,' : extra.wand === 'steen' ? '@location(6) strook: f32,' : ''}
  @location(4) c: f32,            // licht per punt: deel weerkaatst zonlicht
};
@vertex fn vs(@builtin(vertex_index) vi: u32) -> Naar {
  let k = blokken[zicht[vi >> 8u].x];
  let s = vormen[k.rest >> 16u];
  let p = k.punt + (vi & 255u) * s.woorden;
  let w0 = paginas[p]; let w1 = paginas[p + 1u];
  var uit: Naar;
  var plek = vec4f(plekVan(k.o, w0, w1, s.stap), 1.0); var n = uitOct(w1 >> 16u);
  ${extra.wijzer ? 'let M = b.wijzers[s.wijzer - 1u]; plek = M * plek; n = (M * vec4f(n, 0.0)).xyz;' : ''}
  uit.plek = plek.xyz; uit.n = n;
  ${extra.wand === 'voet' ? `
  uit.plintsteen = select(0.0,1.0,abs(abs(plek.y-0.7325)-0.0925)<0.00055);
  uit.plintkop = select(0.0,1.0,abs(abs(plek.y-0.8575)-0.0325)<0.00055);` : extra.wand === 'kalk' ? `
  let zoom0 = abs(plek.y - vec4f(0.897, 1.4345, 1.663, 1.958));
  uit.bies = select(0.0,1.0,any(abs(zoom0 - 0.007) < vec4f(0.00055)));` : extra.wand === 'steen' ? `
  uit.strook = select(0.0,1.0,abs(plek.y-1.965)<0.00055 || abs(plek.y-2.010)<0.00055 || abs(plek.y-2.0)<0.00055);` : ''}
  // Liggen op deze plek twee onderdelen in hetzelfde vlak, dan komt het bovenste iets naar de kijker toe, langs de kijklijn: het blijft op
  // dezelfde plek in beeld, en ze flikkeren niet meer door elkaar. Welk blokje hoeveel stappen van 0,5 mm: zie voorrang.py.
  let voor = f32((k.rest >> 8u) & 255u) * 0.0005;
  if (voor > 0.0) { let r = b.oog.xyz - plek.xyz; let l = length(r); plek += vec4f(r / l * min(voor / max(abs(dot(n, r)) / l, 0.08), l * 0.5), 0.0); }
  uit.pos = b.vp * plek;
  ${extra.glas ? '' : `// alle hoeken op een punt buiten beeld: dan blijft er niets te tekenen over
  if (g.extra.w > 0.5 && (g.extra.w > 1.5) != (b.oog.z > ${PLAAT.glas}) && abs(uit.plek.z - ${PLAAT.glas}) < ${PLAAT.diep} && distance(uit.plek.xy, vec2f(${PLAAT.hart})) < ${PLAAT.straal}) { uit.pos = vec4f(2.0, 2.0, 0.0, 1.0); }`}
  ${extra.uv ? 'let wu = paginas[p + 2u]; uit.uv = k.u + vec2f(f32(wu & 0xffffu), f32(wu >> 16u)) * s.stapUv;' : ''}
  ${extra.lm || extra.vc ? `let wa = paginas[p + ${extra.uv ? 3 : 2}u]; let betr = f32(wa >> 30u);` : ''}
  ${extra.lm ? 'uit.a = vec4f(f32(wa & 0x7fffu) / 32767.0, f32((wa >> 15u) & 0x7fffu) / 32767.0, 0.0, betr);' : ''}
  ${extra.vc ? `uit.a = vec4f(f32(wa & 511u) / 511.0, vec2f(f32((wa >> 9u) & 127u), f32((wa >> 16u) & 127u)) * (${KLEUR_HOOG.toFixed(3)} / 127.0), betr);
  uit.c = f32((wa >> 23u) & 127u) / 127.0;` : ''}
  return uit;
}
`;

// Metselwerk en bestrating steen voor steen: zie LEG_STENEN in kijker.js.
const STENEN = /* wgsl */`
fn modu(x: f32, y: f32) -> f32 { return x - y * floor(x / y); }
fn lot(p: vec2f) -> vec2f {
  var v = vec2u(vec2i(p)) * 1664525u + 1013904223u;
  v.x += v.y * 1664525u; v.y += v.x * 1664525u; v ^= v >> vec2u(16u);
  v.x += v.y * 1664525u; v.y += v.x * 1664525u; v ^= v >> vec2u(16u);
  return vec2f(v >> vec2u(8u)) / 16777216.0;
}
fn zacht(p: vec2f) -> vec2f {
  let i = floor(p); var f = p - i;
  f = f * f * (3.0 - 2.0 * f);
  return (mix(mix(lot(i), lot(i + vec2f(1.0, 0.0)), f.x), mix(lot(i + vec2f(0.0, 1.0)), lot(i + 1.0), f.x), f.y) - 0.5) * 0.52;
}
fn halve(rij: f32) -> f32 { return 0.5 * abs(modu(rij, 2.0) - g.steen.z); }
fn losseSteen(m0: vec2f) -> vec2f {
  var m = m0;
  if (g.scheef.x > 0.0) { m += zacht(m * 5.0) * 1.6 * g.scheef.x; }
  let L = g.steen.x; let H = g.steen.y;
  if (g.steen.w > 0.0) {
    let h = floor(m / H); let n2 = 2.0 * g.steen.w; let q = modu(h.x - h.y, n2);
    let r = lot(select(vec2f(h.x + 5000.0, h.y - (n2 - 1.0 - q)), vec2f(h.x - q, h.y), q < g.steen.w - 0.5));
    let a = floor(r.x * g.maat.w);
    return m + H * vec2f(a + n2 * floor(r.y * g.maat.z / n2), a);
  }
  if (g.onrust.x > 0.0) { m.y += zacht(m * g.scheef.y).x * g.onrust.x; }
  if (g.onrust.y > 0.0) { m.y += zacht(vec2f(m.y * 0.6 / H, 11.0)).x * g.onrust.y * H; }
  let rij = floor(m.y / H);
  var u = m.x / L + halve(rij) + (lot(vec2f(rij, 7.0)).x - 0.5) * 2.0 * g.onrust.w;
  if (g.onrust.z > 0.0) { u += zacht(vec2f(u * 0.6, rij * 31.0)).x * g.onrust.z; }
  let kol = floor(u);
  let r = floor(lot(vec2f(kol, rij)) * g.maat.zw);
  return vec2f((r.x + u - kol - halve(r.y)) * L, m.y + (r.y - rij) * H);
}
fn schuif(i: f32) -> vec2f {
  let r = lot(vec2f(i, 9137.0));
  if (g.steen.w > 0.0) { let a = floor(r.x * g.maat.w); return g.steen.y * vec2f(a + 2.0 * g.steen.w * floor(r.y * g.maat.z / (2.0 * g.steen.w)), a); }
  return vec2f(floor(r.x * g.maat.z) * g.steen.x, 2.0 * floor(r.y * g.maat.w * 0.5) * g.steen.y);
}
struct Steen { kleur: vec3f, nr: vec3f };
fn legStenen(t: vec2f, dx: vec2f, dy: vec2f, mip: f32) -> Steen {
  let maat = g.maat.xy;
  let m = vec2f(t.x * maat.x, 1.0 - t.y * maat.y);
  let px = max(abs(dx), abs(dy)) * maat / select(g.steen.xy, vec2f(g.steen.y * 2.0), g.steen.w > 0.0);
  let dichtbij = 1.0 - smoothstep(0.4, 0.9, max(px.x, px.y));
  var uit = Steen(vec3f(0.0), vec3f(0.0));
  let sx = dx * mip; let sy = dy * mip;
  if (dichtbij > 0.0) {
    var p = losseSteen(m) / maat; p.y = 1.0 - p.y;
    uit.kleur = textureSampleGrad(tKleur, herhaal, p, sx, sy).rgb * dichtbij;
    uit.nr = textureSampleGrad(tNr, herhaal, p, sx, sy).rgb * dichtbij;
  }
  if (dichtbij < 1.0) {
    let plek = (zacht(m / 2.6).x + 0.26) * 15.0; let i = floor(plek); let over = smoothstep(0.25, 0.75, plek - i);
    var p = (m + schuif(i)) / maat; var q = (m + schuif(i + 1.0)) / maat;
    p.y = 1.0 - p.y; q.y = 1.0 - q.y;
    uit.kleur += mix(textureSampleGrad(tKleur, herhaal, p, sx, sy).rgb, textureSampleGrad(tKleur, herhaal, q, sx, sy).rgb, over) * (1.0 - dichtbij);
    uit.nr += textureSampleGrad(tNr, herhaal, select(q, p, over < 0.5), sx, sy).rgb * (1.0 - dichtbij);
  }
  return uit;
}
`;

// Gebruik precies dezelfde pixels als MEET. Alleen voor water en plassenmaterialen.
// Alleen de meetvariant mag schrijven. Een atomische bewerking in de kleurshader
// kan ook op beelden zonder meting de vroege dieptetoets verhinderen.
const WATERMETING = () => /* wgsl */`
@group(0) @binding(18) var<storage, read_write> waterpeil: array<atomic<u32>>;
fn meetpunt(pos: vec4f) -> u32 {
  let maat = vec2f(${PEIL.join(', ')});
  let id = floor(pos.xy * maat / b.scherm.xy);
  if (all(vec2u((id + 0.5) * b.scherm.xy / maat) == vec2u(pos.xy))) {
    return ${1 + PEIL[0]*PEIL[1]}u + u32(id.y) * ${PEIL[0]}u + u32(id.x);
  }
  return 0u;
}
`;
/** Lampbollen in natte stenen. Een bol is geen punt: hij maakt de glans zoveel breder als hij groot lijkt. Of er iets tussen staat weten we hier niet. */
const LAMPGLANS = /* wgsl */`
fn lampglans(plek: vec3f, N: vec3f, V: vec3f, ruw: f32) -> vec3f {
  var som = 0.0; let nv = max(dot(N, V), 1e-3);
  for (var i = 0; i < i32(b.bolGloed.w); i++) {
    let naar = b.bol[i].xyz - plek; let d2 = dot(naar, naar); let L = naar * inverseSqrt(d2); let nl = dot(N, L);
    if (nl <= 0.0) { continue; }
    let r = b.bol[i].w; let H = normalize(L + V); let nh = clamp(dot(N, H), 0.0, 1.0);
    let a = min(ruw * ruw + 0.5 * r * inverseSqrt(d2), 1.0); let q = nh * nh * (a * a - 1.0) + 1.0;
    let F = WATER_F0 + (1.0 - WATER_F0) * pow(1.0 - clamp(dot(V, H), 0.0, 1.0), 5.0);
    som += a * a / (q * q) * r * r / d2 * F * nl * 0.5 / mix(2.0 * nl * nv, nl + nv, a);
  }
  return b.bolGloed.rgb * som;
}
`;
/** Kringen van druppels in een plas, tot 14 m ver: in elk vakje van 0,3 m valt er steeds een op een andere plek. */
/** Toen het licht werd berekend lagen er al plassen, en daar was de steen bijna zwart. Die kleur zit in de lichtkaart, uitgesmeerd door het gladstrijken: het midden van
 *  een plas houdt 1/26 van het licht over. Daardoor bleef er na het opdrogen een donkere veeg achter, en telden de stenen rond een plas niet als open straat: die werden
 *  in de regen niet nat. Hier gaat het eruit: deel door wat de plassenkaart, even wazig, nog overlaat, tot hoogstens het licht op de straat eromheen (4 m). Gemeten
 *  op zes plassen. kaart: uit de lichtkaart, als logaritme. */
const ZONDER_PLAS = /* wgsl */`
fn zonderPlas(kaart: vec3f, uv: vec2f, lod: f32) -> vec3f {
  let s = g.extra.z; var som = 0.0;
  for (var i = 0; i < 9; i++) {
    let h = vec2f(f32(i % 3), f32(i / 3)) - 1.0;
    som += textureSampleLevel(tLmZon, klem, uv + h * 2.5 * s, max(lod, 1.0)).g * (2.0 - abs(h.x)) * (2.0 - abs(h.y));
  }
  let over = clamp((som * 0.09375 - 0.035) / 0.965, 0.0, 1.0);        // 1.5 / 16: in de kaart is 1 anderhalf keer zo ruw als gemiddeld
  if (over > 0.96) { return kaart; }
  var open = 0.0;
  for (var i = 0; i < 8; i++) { let a = f32(i) * 0.7853982; open = max(open, textureSampleLevel(tLm, klem, uv + vec2f(cos(a), sin(a)) * 20.0 * s, max(lod, 2.0)).g); }
  let meer = -log2(mix(vec3f(0.030, 0.037, 0.048), vec3f(1.0), over * over)) / g.schaal.y;
  return max(kaart, kaart + meer - max(kaart.g + meer.g - open, 0.0));
}
`;
const KRINGEN = /* wgsl */`
fn kringen(p: vec3f) -> vec3f {
  let ver = distance(p, b.oog.xyz); if (ver > 14.0) { return vec3f(0.0); }
  var h = vec2f(0.0);
  for (var k = 0; k < 2; k++) {
    let q = p.xz / 0.3 + f32(k) * vec2f(0.37, 0.61); let c = floor(q); let f0 = fract(sin(dot(c, vec2f(12.9898, 78.233)) + f32(k)) * 43758.5453);
    let t = b.nat.w * 1.6 + f0; let beurt = floor(t); let f = fract(sin(dot(c + beurt, vec2f(39.346, 11.135))) * vec2f(24634.633, 61283.11));
    if (f.x > b.nat.z) { continue; }
    let d = fract(q) - (0.3 + 0.4 * f); let l = length(d); let r = fract(t) * 0.3; let golf = sin((l - r) * 60.0) * smoothstep(0.06, 0.0, abs(l - r)) * (1.0 - fract(t));
    h += d / max(l, 1e-3) * golf;
  }
  return vec3f(h.x, 0.0, h.y) * 0.22 * smoothstep(14.0, 7.0, ver);
}
`;
/** Een ondoorzichtig materiaal. s: { vc, lm, uv, tegel: '' | 'uv' | 'lm', stenen, nat, rug, wijzer, halvloer } */
// De drie portalen aan het plein, van bovenaf (m, gemeten in het model): hun wand aan de hal staat op z = wand, en springt in het midden met schuine kanten uit tot
// z = punt. breed: halve breedte van dat uitspringende deel, bij de punt en bij de wand. y: hoogte van het plafond.
const PORTAAL_DAK = { x: 5.2, plein: 1.68, wand: -0.65, punt: -1.4, breed: [1.05, 1.62], y: 3.55 };
/** Een portaal hoort bij de hal, maar zijn plafond zit voor de hoge ramen aan het perron. Zonder dit glansden de balken van dat plafond in de kleur van de lucht.
 *  Geeft hoeveel van een spiegelstraal op dat plafond uitkomt. Alleen binnenin: de andere kant van de wand ziet de hal wel. */
const ONDER_PLAFOND = ((P) => `fn onderPlafond(plek: vec3f, N: vec3f, r: vec3f, ruw: f32) -> f32 {
  let p = plek + N * 0.06; let x = abs(p.x); if (r.y <= 0.0 || p.y < 0.2 || p.y > ${(P.y + 0.1).toFixed(2)} || x > ${P.x} || p.z > ${P.plein} || p.z < ${P.punt}) { return 0.0; }
  let breed = mix(${P.breed[0]}, ${P.breed[1]}, clamp((p.z - ${P.punt}) / ${(P.wand - P.punt).toFixed(2)}, 0.0, 1.0)); if (p.z < ${P.wand} && x > breed) { return 0.0; }
  let eind = select(${P.wand}, ${P.punt}, x < ${P.breed[1]}); let zij = max((${P.x} - p.x * sign(r.x)) / max(abs(r.x), 1e-4), 0.0);
  let ver = min(zij, max(select(p.z - eind, ${P.plein} - p.z, r.z > 0.0) / max(abs(r.z), 1e-4), 0.0));
  let zacht = 0.05 + ruw * ver; return smoothstep(-zacht, zacht, p.y + r.y * ver - ${P.y});
}
`)(PORTAAL_DAK);
// B1.1 • F33161, F65729 en HUA 172199. Maten in meters, absolute hoogten
// boven aanlegpeil. Alleen de onderbouw van de binnenwanden van de vestibule.
// De korrel zit vast aan het materiaal en vervaagt onder de pixelmaat.
const WANDSTOF = /* wgsl */`
// Diep inktblauw (#23293e) bij de donkere contour van kist 9, ook op de dagkanten.
// Lineair licht. De geschilderde kaart zelf verandert niet.
const WAND_BLAUW = vec3f(0.0168074,0.0221739,0.0481718);
fn wandZaad(p: vec2f) -> vec3f {
  let i = bitcast<vec2u>(vec2i(p));
  var a = vec3u(i.x * 1597334677u + i.y * 3812015801u) + vec3u(17u, 4427u, 10369u);
  a = (a ^ (a >> vec3u(16u))) * 2246822519u;
  a = (a ^ (a >> vec3u(13u))) * 3266489917u;
  return vec3f(a >> vec3u(9u)) * (2.0 / 8388608.0) - 1.0;
}
fn wandNerf(p: vec2f) -> vec3f {
  let o = floor(p); let r = fract(p); let u = r*r*(vec2f(3.0)-2.0*r);
  return mix(mix(wandZaad(o), wandZaad(o+vec2f(1,0)), u.x),
             mix(wandZaad(o+vec2f(0,1)), wandZaad(o+vec2f(1,1)), u.x), u.y);
}
// Afstand tot een lip, met afnemend contrast bij verkleining.
fn wandRand(x: f32, breed: f32, px: f32) -> f32 {
  let maat = max(breed, px);
  return (breed / maat) * (1.0 - smoothstep(0.0, maat, abs(x)));
}
`;

const WANDLAAG = (soort) => /* wgsl */`
  let wp = v.plek;
  let wh = wp.y;
  var voetzoom = false;
  let wpx = max(length(dpdx(wp)), length(dpdy(wp)));
  // De losse zuilen, meubelen, houten deuren en de vloer hebben andere materialen.
  let buitenrand = abs(wp.x) > 14.14 || wp.z < -14.05 || wp.z > -1.60 ||
                   (abs(wp.x) > 4.65 && abs(wp.x) < 5.58 && wp.z > -2.02);
  let inHal = abs(wp.x) < 14.929 && wp.z > -15.105 && wp.z < 1.716;
  let invl = (1.0 - smoothstep(2.28, 2.67, wh)) * (1.0 - smoothstep(0.018, 0.045, wpx)) * (1.0 - betr);
  // Alleen de open einden van de betegelde dammen, niet de lichte stenen stijlen.
  ${soort === 'voet' || soort === 'tegellijst' ? `
  let zijSchaal = vec2f(-sign(Nv.x),-1.0)/1.047;
  let zijDx = dpdx(wp.zy)*zijSchaal*mip;
  let zijDy = dpdy(wp.zy)*zijSchaal*mip;
  let wandZij = abs(Nv.x)>0.996 && wh>=0.8904 && wh<2.0101 && (
      (wp.z > -1.1492 && wp.z< -1.0245 && (
          any(abs(vec4f(abs(wp.x))-vec4f(6.295,7.975,9.280,9.285))<vec4f(0.0005)) ||
          any(abs(vec4f(abs(wp.x))-vec4f(11.155,11.19,12.475,14.165))<vec4f(0.0005)))) ||
      (wp.z> -15.0273 && wp.z< -14.9557 && abs(wp.x)<14.31 && (abs(wp.x)<4.26 || abs(wp.x)>6.09)) ||
      (wp.z>1.6296 && wp.z<1.7143 && abs(wp.x)<4.38));` : ''}
  if (buitenrand && inHal && wh >= 0.639 && invl > 0.0) {
    let c0 = kleur; let n0 = N; let r0 = ruw;
    let vlakN = abs(Nv.y) > 0.91;
    let wt = normalize(select(vec3f(-Nv.z, 0.0, Nv.x), vec3f(1,0,0), vlakN));
    let wb = cross(wt, Nv);
    let stang = select(vec2f(dot(wt,wp),wh),wp.xz,vlakN);
    let blok = wandNerf(stang*vec2f(12.0, 23.0));
    let porie = wandNerf(stang*vec2f(107.0, 166.0) + 0.51*blok.yz) * (1.0-smoothstep(0.002,0.008,wpx));
    let fijnW = wandNerf(stang*vec2f(556.0, 673.0) + 1.2*porie.xy) * (1.0-smoothstep(0.00055,0.0026,wpx));
    let kalkpit = smoothstep(0.46,0.93, fijnW.x + 0.16*porie.z);
    let grondtoon = 1.0 + dot(vec3f(blok.x,porie.x,fijnW.x), vec3f(0.038,0.050,0.083));
    let wkorrel = wt * (fijnW.y+0.38*porie.y) + wb * (fijnW.z+0.38*porie.z);
    let plint = wh < 0.8904;
    let venster = abs(Nv.x)<0.05 && ((abs(wp.z+1.0648)<0.044 && wh>1.6211 && wh<1.6769) ||
                   (abs(wp.z+14.987)<0.044 && wh>1.7946 && wh<1.8504));
    let boven = select(1.6765,1.850,wp.z < -14.0);
    let randlaag = wh >= 1.9646 && wh <= 2.0104;
    let opstand = (abs(wp.z+1.0368)<0.002 && wh>1.4411 && wh<1.6219) ||
                  (abs(wp.z+15.015)<0.002 && wh>1.6696 && wh<1.7954);
    // De strip onder de kraal heeft dezelfde voegassen als het schilderwerk.
    // 85 mm is de gemeten aanzet op de smalle dam bij het zuidelijke pleinraam.
    let portaal = abs(wp.x)>4.65 && abs(wp.x)<5.60;
    let onderRaam = abs(wp.z+1.0748)<0.001 || abs(wp.z+14.977)<0.001;
    let zuidDam = abs(wp.z+1.1488)<0.003 || abs(wp.z+1.1848)<0.003;
    let du = select(0.0,0.085,zuidDam && wp.x > -9.34 && wp.x < -7.92);
    // Herleid de vooruitstekende stroken tot het vlak van de beschildering.
    let kort = portaal && abs(Nv.x)>0.9;
    let uitKop = select(0.037,0.042,wp.z < -14.0 || abs(abs(wp.x)-5.01)<0.001 || abs(abs(wp.x)-5.44)<0.001);
    let einde = portaal && abs(Nv.z)>0.9 && (
      abs(wp.z+1.9245)<0.001 || abs(wp.z-0.7177)<0.001 || abs(wp.z+1.0548)<0.001 ||
      abs(wp.z-1.644)<0.001 || abs(wp.z-1.0537)<0.001 || abs(wp.z-1.664)<0.001 ||
      abs(wp.z+1.4998)<0.001 || abs(wp.z+14.15)<0.001 || abs(wp.z+15.07)<0.001);
    let kopUit = select(select(0.038,uitKop,kort),0.046,onderRaam);
    let lijstUit = select(0.002,0.006,kort);
    let terug = select(select(select(lijstUit,0.008,opstand),kopUit,plint),0.0,einde);
    // Laat de naden bij de vensters en op de rechte wanden doorlopen op het bovenvlak.
    var asW = wp.x-wp.z + (Nv.x+Nv.z)*terug + du;
    var platW = false;
    if (plint && Nv.y>0.999 && abs(wh-0.890)<0.0004) {
      let xW = abs(wp.x);
      let laagW = ((xW>6.295 && xW<7.975) || (wp.x>12.475 && wp.x<14.165));
      if (abs(wp.z+1.0498)<0.0252 && laagW) {
        asW = wp.x+1.0288; platW = true;
      } else if (abs(wp.z+1.1598)<0.0252) {
        asW = wp.x+1.1468+select(0.0,0.085,wp.x > -9.34 && wp.x < -7.92); platW = true;
      } else if (abs(wp.z+15.002)<0.0252 && xW>2.35 && xW<4.23) {
        asW = wp.x+15.023; platW = true;
      } else if (abs(wp.z+14.945)<0.0252) {
        asW = wp.x+14.958; platW = true;
      } else if (abs(wp.z-1.619)<0.0252) {
        asW = wp.x-1.632; platW = true;
      } else if (abs(xW-14.805)<0.0252) {
        asW = sign(wp.x)*14.818-wp.z; platW = true;
      }
    }
    let aslijn = (asW + 6.1062) / 0.130875;
    let zijde = (fract(aslijn)-0.5)*0.130875;
    let voegW = wandRand(zijde,0.00185,wpx);
    let vaktoon = wandZaad(vec2f(floor(aslijn+0.5),12)).x;
    let steil = abs(Nv.y)<0.14;
    ${soort === 'tegellijst' ? KRAAL : soort === 'voet' ? VOET : soort === 'kalk' ? KALKRAND : soort === 'steen' ? NATUUR : DAGKANT}
    kleur = mix(c0,kleur,invl);
    N = normalize(mix(n0,N,invl));
    ruw = mix(r0,ruw,invl);
  }
`;

// Boven de plint en onder de lijst liggen korte glazuurstukken.
// Breek de spiegeling op de stootvoegen. Eén verloop per gebakken stuk.
const RANDTEGEL = /* wgsl */`
    let voetR = wh < 0.90;
    let raamR = !voetR && wh < 1.50;
    let onderR = select(select(1.965,1.4415,raamR),0.825,voetR);
    let laagR = kort && wp.z > -2.0 && (abs(wp.x)<5.04 || abs(abs(wp.x)-5.124)<0.001);
    let bovenR = select(select(select(2.010,2.0,laagR),1.4665,raamR),0.890,voetR);
    let lipR = select(0.0,wandRand(wh-bovenR,0.0040,wpx),steil);
    let teenR = wandRand(wh-onderR,0.0038,wpx);
    let randR = wandRand(zijde,0.0034,wpx);
    let glazuurR = 1.0 + 0.076*vaktoon + 0.058*blok.y + 0.028*porie.x + 0.023*fijnW.x;
    // Gedempt blauwzwart van het lijnwerk. De reflectie wordt in de kijker berekend.
    kleur = WAND_BLAUW * glazuurR;
    // De lichte rand boven de plint hoort bij de bies. Geen witte verf op het blauw.
    if (!voetR && !raamR && steil) {
      let lijnR = wandRand(wh-onderR+0.00026*blok.y-0.0047,0.0015,wpx);
      kleur = mix(kleur,vec3f(0.19,0.17,0.14),lijnR);
    }
    kleur = mix(kleur,vec3f(0.165,0.143,0.111),voegW*(1.0+0.07*porie.x));
    kleur *= 1.0 - 0.14*randR - 0.17*teenR - 0.12*lipR;
    if (!voetR && !raamR) { kleur *= 1.0 - 0.30*wandRand(wh-bovenR,0.015,wpx); }
    let bollingR = clamp((wh-onderR)/(bovenR-onderR),0.0,1.0)-0.5;
    ruw = mix(select(0.189,0.247,voetR)+0.011*vaktoon+0.013*blok.y+0.007*porie.z,0.685,voegW);
    // Kleine afronding in het glazuur. De glans volgt de stand van de tegel en het raam.
    let rondingR = select(0.72*lipR,0.53*wandRand(wh-bovenR,0.009,wpx),voetR);
    let hellingR = select(0.0,rondingR - 0.85*teenR + 0.019*blok.z + 0.127*bollingR + 0.011*vaktoon,steil);
    if (voetR) {
      ruw = mix(ruw,select(0.292,0.204,steil)+0.01*vaktoon,(1.0-voegW)*select(1.0,lipR,steil));
    }
    if (raamR) { ruw = mix(0.328+0.012*vaktoon,0.685,voegW); }
    let tekenR = sign(-Nv.z-Nv.x);
    let middenR = (fract(aslijn+0.5)-0.5)*0.130875;
    N = normalize(Nv + wkorrel*0.006 + wt*(blok.y*0.013 + tekenR*(0.58*middenR - sign(zijde)*randR*0.31))
                 + vec3f(0.0,hellingR,0.0));
`;

// Onderrand van de drie vensterbanken aan het plein. De schuinte is een echt vlak.
const BANKNEUS = /* wgsl */`
    if (abs(Nv.y+0.37139)<0.008 && Nv.z < -0.91 && wh>1.581 && wh<1.622 &&
        abs(wp.z+1.0448)<0.009) {
      let teenN = wandRand(wh-1.5815,0.0040,wpx);
      // De velling loopt vanaf de voorrand terug in de steen van de opstand.
      let neusN = smoothstep(1.5815,1.6215,wh);
      kleur = mix(vec3f(0.292,0.270,0.234),vec3f(0.163,0.153,0.140),neusN)*grondtoon;
      N = normalize(Nv + wkorrel*0.021 - vec3f(0.0,0.17*teenN,0.0));
      ruw = 0.49 + 0.039*porie.y;
    }
`;

const KALKRAND = /* wgsl */`
  // Alleen de smalle lichte biezen, herkend aan beide uiteinden van het vlak.
  if (v.bies > 0.9998 && steil) {
    let voetB = wh < 0.91;
    let mid = select(select(select(1.958,1.663,wh<1.69),1.4345,wh<1.5),0.897,voetB);
    let hoogteB = wh-mid;
    let aanzet = wandRand(abs(hoogteB)-0.007,0.0021,wpx);
    if (voetB || (abs(mid-1.4345)<0.0001 && abs(wp.z+1.0288)<0.0015)) {
      // De doorlopende lichte zoom op F33161, boven de donkere rij.
      // Een brede glans volgt de tegel, zonder extra penseelstrepen of korrel in de normaal.
      voetzoom = true;
      let lipB = wandRand(select(-hoogteB,hoogteB,voetB)+0.007,0.005,wpx);
      kleur = select(vec3f(0.492,0.446,0.376),vec3f(0.786,0.742,0.654),voetB) * (1.0+0.012*blok.z+0.006*porie.y);
      kleur *= 1.0-0.145*aanzet-0.09*lipB;
      ruw = 0.35+0.005*blok.y+0.072*aanzet;
      N = normalize(Nv+vec3f(0.0,select(-0.035,0.33,voetB)+0.048*aanzet*sign(hoogteB),0.0));
    } else {
      kleur = vec3f(0.572,0.529,0.436) * (1.0+0.052*blok.z+0.033*porie.y+0.044*fijnW.z);
      kleur *= 1.0-0.29*aanzet-0.19*wandRand(hoogteB-0.007,0.011,wpx);
      // Lichte bies met twee fijne penseelstreken, binnen de bestaande 14 mm.
      let penseel = abs(hoogteB + 0.00021*blok.x);
      let streepB = wandRand(penseel-0.0032,0.00115,wpx);
      kleur = mix(kleur,WAND_BLAUW,0.77*streepB);
      ruw = 0.267+0.035*porie.z+0.15*aanzet;
      N = normalize(Nv + wkorrel*0.014 + vec3f(0.0,0.15*aanzet*sign(hoogteB),0.0));
    }
  } else {
    kleur *= 1.0 + 0.044*porie.z + 0.054*fijnW.x;
    N = normalize(N + wkorrel*0.029);
    ruw = 0.68+0.04*porie.x;
  }
`;

// Beide kaarten zijn dezelfde als op de voorzijde. De lichtkaart blijft die van de nis.
const ZIJSTOF = /* wgsl */`
@group(1) @binding(5) var zijKleur: texture_2d<f32>;
@group(1) @binding(6) var zijRelief: texture_2d<f32>;
`;

// Vouw de bestaande motieven om de buitenhoek, zonder ze op de nisbreedte te rekken.
// Het teken van de normaal bepaalt de leesrichting en de oriëntatie van het reliëf.
const ZIJTEGEL = /* wgsl */`
    let naarZ = select(-1.0,1.0,wp.z < -14.0);
    let frontZ = select(select(-1.1468,1.632,wp.z>0.0),-14.958,wp.z < -14.0);
    let bovenZ = wh>=1.965;
    let diepteZ = naarZ*(frontZ-wp.z)+select(0.0,0.002,bovenZ);
    let hoekZ = wandRand(diepteZ,0.0040,wpx);
    if (wh>=0.904 && wh<1.951) {
      // Gelijk aan de Detail-laag op de hoge velden, inclusief de dam van F33161.
      let duZ = select(0.0,0.085,frontZ< -1.14 && frontZ> -1.15 && wp.x > -9.32 && wp.x < -7.94);
      let uZ = wp.x-frontZ+duZ + sign(Nv.x)*diepteZ;
      let uvZ = vec2f(select(0.3516-uZ,uZ,naarZ>0.0),1.0-wh)/1.047;
      let verfZ = textureSampleGrad(zijKleur,herhaal,uvZ,zijDx,zijDy).rgb;
      let nrZ = textureSampleGrad(zijRelief,herhaal,uvZ,zijDx,zijDy).rgb;
      let klaarZ = textureDimensions(zijKleur).x>1u && textureDimensions(zijRelief).x>1u;
      let richtingZ = vec3f(0.0,0.0,-sign(Nv.x));
      let golfZ = wandNerf(vec2f(dot(wp,richtingZ),wh)*16.0);
      let glansZ = 1.0-smoothstep(0.33,0.60,nrZ.z);
      let hoogteZ = nrZ.xy*2.0-1.0;
      let hellingZ = hoogteZ*mix(1.0,0.84,glansZ) + 0.009*golfZ.yz*glansZ;
      let lipZ = 0.25*(wandRand(wh-1.951,0.003,wpx)-wandRand(wh-0.904,0.003,wpx));
      let snedeZ = vec3f(0.0,lipZ,naarZ*hoekZ*0.41);
      kleur = select(vec3f(0.341,0.316,0.280),verfZ,klaarZ)*(1.0-0.105*hoekZ);
      N = normalize(Nv*sqrt(max(0.01,1.0-dot(hellingZ,hellingZ)))+richtingZ*hellingZ.x+vec3f(0.0,hellingZ.y,0.0)+snedeZ);
      ruw = mix(nrZ.z,clamp(nrZ.z-0.022+0.010*golfZ.x,0.185,0.33),glansZ);
    } else if (bovenZ) {
      let stukZ = wandZaad(vec2f(8.0,round(wp.x*100.0))).x;
      let teenZ = wandRand(wh-1.965,0.0038,wpx);
      let lipZ = wandRand(wh-2.010,0.0040,wpx);
      kleur = WAND_BLAUW * (1.0+0.068*stukZ+0.056*blok.y+0.028*porie.x+0.021*fijnW.x);
      kleur = mix(kleur,vec3f(0.19,0.17,0.14),wandRand(wh-1.9697+0.00026*blok.y,0.0015,wpx));
      kleur *= (1.0-0.30*wandRand(wh-2.010,0.015,wpx))*(1.0-0.17*teenZ-0.12*lipZ-0.09*hoekZ);
      ruw = 0.209+0.012*stukZ+0.014*blok.y+0.009*porie.z;
      N = normalize(Nv+wkorrel*0.006+vec3f(0.0,0.72*lipZ-0.85*teenZ+0.014*blok.z+2.82*(wh-1.9875),
                    naarZ*(0.012*blok.y+0.41*hoekZ+0.56*(0.05-diepteZ))));
    }
    if (wh<0.904 || (wh>=1.951 && wh<1.965)) {
      ${KALKRAND.replace('v.bies > 0.9998 && steil','true')}
    }
`;

const KRAAL = /* wgsl */`
  // De glans komt van de lichtbron en de echte profielnormaal.
  // De meetpunten van het ronde profiel blijven staan. Verzacht de
  // overgangen tussen de profielvlakken in de weerspiegeling.
  if (wh>2.010 && wh<2.0564 && abs(Nv.y)<0.996) {
    let h = clamp((wh-2.010)*20.0,0.0,1.0);
    let helling = (h-0.47)*0.90 + pow(h,6.0)*2.12 - pow(1.0-h,6.0)*2.16;
    let boogN = normalize(vec3f(normalize(Nv.xz).x,helling,normalize(Nv.xz).y));
    N = normalize(mix(N,boogN,0.68));
  }
  kleur = WAND_BLAUW * 0.55 * (1.0 + 0.079*blok.z + 0.038*porie.x + 0.024*fijnW.x);
  ruw = 0.218 + 0.014*blok.x + 0.009*porie.z;
  N = normalize(N + wkorrel * 0.0025 + (wt*blok.y + wb*blok.z) * 0.007);
  kleur *= 1.0 - 0.27*wandRand(wh-2.010,0.005,wpx);
`;

const VOET = /* wgsl */`
  if (plint || venster) {
    // Gezoete steen, iets lichter langs de tastkant. Geen zon of raam in de kleur.
    let kop = wh > 0.8246 && plint;
    let onderlip = select(boven-0.055,select(0.64,0.825,kop),plint);
    let bovenlip = select(boven,select(0.825,0.890,kop),plint);
    let lip = select(0.0,wandRand(wh-bovenlip,0.0040,wpx),steil);
    let teen = select(0.0,wandRand(wh-onderlip,0.0030,wpx),steil);
    let langs = wandNerf(stang*vec2f(3.6,70.0)+0.87*blok.yz);
    let kristal = smoothstep(0.45,0.94,porie.x*0.68+fijnW.x*0.52+langs.y*0.25);
    let insluiting = smoothstep(0.43,0.90,-porie.y*0.75-fijnW.y*0.52);
    kleur = mix(kleur, vec3f(0.137,0.144,0.149),0.64) *
            (grondtoon+0.042*langs.x+0.25*kristal-0.152*insluiting);
    kleur *= 1.0 + select(0.0,0.072,kop) + 0.146*lip - 0.13*teen;
    ruw = select(0.475,0.398,kop||venster) + 0.044*porie.y - 0.074*lip;
    // De naad tussen beide stroken en de aansluiting met de vloer.
    if (!kop && plint) {
      // De onderste 185 mm direct onder de smalle rij. Spaar dorpels, pijlers en deurposten.
      if (v.plintsteen>0.9998 && steil) { kleur *= 0.76; }
      kleur *= 1.0 - 0.33*wandRand(wh-0.825,0.015,wpx);
      kleur *= 1.0 - (0.32+0.06*blok.x)*wandRand(wh-0.642,0.025,wpx);
    }
    N = normalize(mix(Nv,N,0.34) + wkorrel*0.025 + vec3f(0.0,0.39*lip-0.31*teen,0.0));
    if (kop && v.plintkop>0.9998 && (steil || platW)) {
      ${RANDTEGEL}
    }
  } else if (wandZij) {
    ${ZIJTEGEL}
  } else if (wh < 2.0601) {
    // De steen in de zijkant van de nis blijft mat.
    kleur *= vec3f(0.985,1.005,1.04)*grondtoon;
    N = normalize(mix(Nv,N,0.55)+wkorrel*0.035);
    ruw = 0.535 + 0.037*porie.x;
  }
`;

const NATUUR = /* wgsl */`
  let randRaam = opstand && wp.z > -2.0 && wh <= 1.4665;
  if (steil && (randRaam || (randlaag && v.strook > 0.9998))) {
    ${RANDTEGEL}
  } else {
    // Fijne kalksteen met een zwakke gelaagdheid. De diagonale velling
    // krijgt een lokaal vlak, want x+y in de oude gevel-UV kan constant zijn.
    let schuinW = smoothstep(0.12,0.52,min(abs(Nv.x),abs(Nv.z)));
    let laagW = wandNerf(stang*vec2f(6.7,51.0)+0.43*blok.xz);
    let voetW = 1.0-smoothstep(0.958,1.034,wh);
    let korst = smoothstep(0.43,0.92,0.60*porie.x + 0.66*fijnW.z);
    kleur = mix(kleur,g.kleur.rgb,schuinW);
    kleur *= vec3f(1.0,1.015,1.034) * (grondtoon+0.045*laagW.x+0.107*kalkpit-0.12*korst);
    kleur *= 1.0-0.16*voetW-0.23*wandRand(wh-0.641,0.020,wpx);
    ruw = 0.608 - 0.075*voetW + 0.069*porie.x;
    N = normalize(mix(N,Nv,0.43+0.57*schuinW)+wkorrel*0.038+wb*0.019*laagW.z);
    if (opstand && steil) {
      // Aan het plein blijft onder de afschuining 20 mm zachte schaduw,
      // 95 mm vrije steen en een smalle glazuurrand van 25 mm (C).
      let pleinW = wp.z > -2.0;
      let lipW = wandRand(wh-select(1.795,1.5815,pleinW),select(0.032,0.047,pleinW),wpx);
      let beginW = wandRand(wh-select(1.67,1.4665,pleinW),select(0.003,0.006,pleinW),wpx);
      kleur *= (1.0-select(0.37,0.30,pleinW)*lipW-0.20*beginW);
      if (pleinW) {
        let vellingW = wandRand(wh-1.563,0.019,wpx);
        N = normalize(N-vec3f(0.0,0.14*vellingW,0.0));
        ruw = mix(ruw,0.49,vellingW);
      }
      N = normalize(N - vec3f(0.0,0.32*beginW,0.0));
    }
  }
  ${BANKNEUS}
`;

const DAGKANT = /* wgsl */`
  // Alleen de lichte stenen raamstijlen in de lage nissen.
  if ((abs(wp.z+1.00)<0.050 && wh>1.675 && abs(Nv.x)>0.05 && abs(wp.x)>6.26)
       || (abs(wp.z+15.03)<0.06 && wh>1.849 && abs(Nv.x)>0.05 && abs(wp.x)<4.24)) {
    let schuinS = smoothstep(0.15,0.54,min(abs(Nv.x),abs(Nv.z)));
    kleur = mix(kleur,g.kleur.rgb,schuinS) * (grondtoon+0.12*kalkpit);
    N = normalize(mix(N,Nv,schuinS)+wkorrel*0.037);
    ruw = 0.559 + 0.053*porie.x;
  }
`;

// Alleen het verticale schilderwerk. Het tegelreliëf, de verf en de
// ruwheid van het cement komen uit de oorspronkelijke kaarten van kist 9.
const SCHILDERING = /* wgsl */`
  let posV = v.plek;
  let maatV = max(length(dpdx(posV)),length(dpdy(posV)));
  let maxV = select(select(1.951,1.4275,abs(posV.z+1.0288)<0.0015 && abs(Nv.z)>0.99),
                    1.656,abs(posV.z+15.023)<0.0015 && abs(Nv.z)>0.99);
  let vlakV = abs(Nv.y)<0.14 && posV.y>=0.904 && posV.y<=maxV;
  let deelV = select(0.0,(1.0-betr)*(1.0-smoothstep(0.018,0.045,maatV)),vlakV);
  if (deelV>0.0) {
    let vernisV = deelV*(1.0-smoothstep(0.33,0.60,ruw));
    let asV = vec3f(-Nv.z,0.0,Nv.x);
    let golfV = wandNerf(vec2f(dot(posV,asV),posV.y)*16.0);
    N = normalize(mix(N,normalize(Nv*0.16+N*0.84+0.009*(asV*golfV.y+vec3f(0.0,golfV.z,0.0))),vernisV));
    ruw = mix(ruw,clamp(ruw-0.022+0.010*golfV.x,0.185,0.33),vernisV);
  }
`;

export function vast(s, kwaliteit, peil = false) {
  const t = !!s.tegel, golf = t && !s.stenen && !s.halvloer;
  const materiaal = BEELD + MIST + VORM + GROEP + LICHT + zonSchaduw(kwaliteit) + VERVOER(s) + (s.stenen ? STENEN : '') + (s.nat || s.water ? (peil ? WATERMETING() : '') + KRINGEN + (s.nat ? ZONDER_PLAS : '') : '') + LAMPGLANS + WEERLICHT + ONDER_PLAFOND + /* wgsl */`
${s.wand === 'voet' ? ZIJSTOF : ''}
${s.wand || s.schildering ? WANDSTOF : ''}
@fragment fn fs(v: Naar, @builtin(front_facing) voor: bool) -> @location(0) vec4f {
  let V = normalize(b.oog.xyz - v.plek);
  let Nv = normalize(v.n);
  let d1 = abs(dpdx(Nv)); let d2 = abs(dpdy(Nv)); let dn = max(d1, d2);
  let mip = b.scherm.z; let betr = b.hemelVlak.w;
  ${t ? `let tu = ${s.tegel === 'lm' ? 'v.a.xy' : 'v.uv / g.maat.xy'};
  let tx = dpdx(tu); let ty = dpdy(tu);
  let q0 = dpdx(v.plek); let q1 = -dpdy(v.plek);` : ''}
  ${s.lm ? 'let lx = dpdx(v.a.xy) * mip; let ly = dpdy(v.a.xy) * mip;' : ''}
  ${peil ? 'let id = meetpunt(v.pos); if (id == 0u) { return vec4f(0.0); }' : ''}
  ${s.rug ? 'if (!voor) { return vec4f(inMist(vec3f(0.0), v.plek, 1.0) * b.oog.w, 1.0); }' : ''}
  var kleur = g.kleur.rgb; var ruw = g.kleur.w; var N = Nv; var plas = 0.0;
  ${s.lm ? 'let extra = textureSampleGrad(tLmZon, klem, v.a.xy, lx, ly).rg; let bak = uitKaart(' + (s.nat ? 'zonderPlas(' : '(') + 'textureSampleGrad(tLm, klem, v.a.xy, lx, ly).rgb' + (s.nat ? ', v.a.xy, log2(max(length(lx), length(ly)) / g.extra.z)' : '') + '), extra.r);' : 'let bak = uitPunt(v.a.xyz, v.c);'}
  ${s.nat ? 'plas = (1.0 - smoothstep(0.2 * b.nat.y, 0.6 * max(b.nat.y, 0.01), extra.g * 1.5)) * (1.0 - betr) * g.schaal.w * min(b.nat.y * 4.0, 1.0);' : ''}
  // Nat wordt wat naar boven ligt en genoeg open lucht ziet: straat ziet meer dan 0,7 van de hemel, onder de luifel de helft, onder de kap hoogstens een derde.
  var nat = 0.0;
  ${s.halvloer ? '' : 'if (g.optiek.y > 0.0 && b.nat.x > 0.0) { nat = b.nat.x * smoothstep(0.2, 0.7, Nv.y) * smoothstep(0.55, 0.72, dot(bak.hemel, HELDER) / (dot(b.hemelVlak.rgb, HELDER) + 1e-4)) * (1.0 - betr); }'}
  ${t ? `var nr = vec3f(0.5, 0.5, ruw);
  if (g.schaal.w > 0.5) {
    ${s.stenen ? 'let st = legStenen(tu, tx, ty, mip); kleur = st.kleur; nr = st.nr;' : `
    kleur = textureSampleGrad(tKleur, ${s.tegel === 'lm' ? 'klem' : 'herhaal'}, tu, tx * mip, ty * mip).rgb;
    nr = textureSampleGrad(tNr, ${s.tegel === 'lm' ? 'klem' : 'herhaal'}, tu, tx * mip, ty * mip).rgb;`}
  }
  if (g.schaal.w > 0.5) { kleur *= g.extra.y; }
  ruw = mix(nr.b, ruw, betr);
  var nxy = nr.xy * 2.0 - 1.0;
  ${s.halvloer ? `// RAN F65730 en F33161. Vlakke voegen, een brede glans en geen scherp spiegelbeeld.
  // De kaart bewaart de onderlinge verschillen en de loopsporen. Ruwheid is een schatting.
  ruw = max(0.27, 0.20 + 0.38 * ruw);
  nxy *= 0.48;` : ''}
  ${golf ? `// Verderop liggen de golven van golfplaat maar twee of drie beeldpunten uit elkaar, en dan trekken ze kringen (moire). Ze vervagen daarom voordat het zover is.
  // Sta je stil, dan komen ze terug (b.rest.w): over tientallen beelden gemiddeld zijn ze wel zuiver. vlak: zoveel van hun spreiding is eruit.
  var vlak = 0.0;
  if (g.maat.z > 0.0) { let rust = max(b.rest.w, 0.0); let deel = 1.0 - smoothstep(mix(0.22, 0.4, rust), mix(0.42, 0.65, rust), length(vec2f(tx.x, ty.x)) * g.maat.z); nxy *= deel; vlak = 1.0 - deel * deel; }` : ''}
  let q1p = cross(q1, Nv); let q0p = cross(Nv, q0);
  let T = q1p * tx.x - q0p * ty.x; let B = q1p * tx.y - q0p * ty.y;
  let det = max(dot(T, T), dot(B, B));
  let schaal = select(inverseSqrt(det), 0.0, det == 0.0) * (1.0 - betr) * (1.0 - plas);
  N = normalize(T * (nxy.x * schaal) - B * (nxy.y * schaal) + Nv * sqrt(clamp(1.0 - dot(nxy, nxy), 0.0, 1.0)));
  ${golf ? `// Het licht op de schuine kanten blijft meetellen, anders verkleurt het dak waar de golven ophouden. Elk beeldpunt neemt daarvoor
  // een van vier standen van een golf, en elk beeld een andere: STAPEL middelt ze. Per beeldpunt twee kanten uitrekenen geeft hetzelfde, maar kost onder de kap bijna 1 ms.
  // De zon is te fel om zo te middelen: die valt op het gladde vlak, en zon is wat beide kanten samen ervan vangen.
  let glad = N; var zon = 1.0;
  if (vlak > 0.0 && b.rest.w >= 0.0) {
    let opzij = T * inverseSqrt(max(dot(T, T), 1e-30)); let schuin = sqrt(vlak * ${GOLF}); let op = N * sqrt(1.0 - schuin * schuin);
    zon = (max(dot(op + opzij * schuin, b.zon.xyz), 0.0) + max(dot(op - opzij * schuin, b.zon.xyz), 0.0)) * 0.5 / max(dot(N, b.zon.xyz), 0.02);
    let beurt = u32(ign(v.pos.xy + 5.588238 * (b.scherm.w % 64.0)) * 4.0);        // geen vaste volgorde: die loopt gelijk op met de verschuiving van het beeld, en dan blijft er een weefpatroon staan
    let stand = schuin * select(0.541, 1.307, beurt > 1u) * select(-1.0, 1.0, (beurt & 1u) == 1u);        // de cosinus van 67,5 en 22,5 graden, maal wortel 2: zo is het gemiddelde dat van een hele golf
    N = normalize(N * sqrt(1.0 - stand * stand) + opzij * stand);
  }` : ''}` : ''}
  ${s.nat ? 'kleur *= mix(1.0, mix(0.17, 0.35, smoothstep(0.1, 0.6, extra.g * 1.5)), plas); if (plas > 0.01 && b.nat.z > 0.0) { N = normalize(N + kringen(v.plek) * plas); }' : ''}
  ${s.nat || s.water || s.halvloer ? '' : `// In volle regen ligt er op elke tegel en kassei een dun vlies water: dat volgt hierboven uit de plassenkaart, die daar 0,95 is. Een stoeprand heeft
  // die kaart niet, en krijgt het vlies hier: dan is hij even glad en donker als de tegel ernaast.
  plas = nat * smoothstep(0.97, 0.995, Nv.y) * (1.0 - smoothstep(0.2 * b.nat.y, 0.6 * max(b.nat.y, 0.01), 0.95));
  kleur *= mix(1.0, 0.35, plas);`}
  kleur *= mix(1.0, 0.4, nat * (1.0 - plas) * smoothstep(0.15, 0.6, ruw));       // een ruwe steen wordt donker van water, een gladde nauwelijks
  ${s.wand ? WANDLAAG(s.wand) : ''}
  ${s.schildering ? SCHILDERING : ''}
  // Weer en roet: aan de buitenkant is een deur donkerder en doffer dan zijn tegel, aan de kant van de hal niet.
  let waar = omgeving(v.plek, Nv, V, ign(v.pos.xy + 5.588238 * (b.scherm.w % 64.0))); let dof = select(g.scheef.z, 0.0, waar == HAL) * (1.0 - 0.9 * nat);        // een laagje water neemt het doffe weg
  ${t ? 'kleur *= select(g.zon.w, 1.0, waar == HAL);' : ''}
  ruw = clamp(mix(mix(mix(ruw, 1.0, dof), 0.22, nat * 0.95), 0.02, plas), 0.02, 1.0);
  ruw = min(max(ruw, 0.045) + max(max(dn.x, dn.y), dn.z), 1.0);
  // Een vijver blijft ook bij droog weer een spiegel. Bewaar zijn eigen
  // kleur en ruwheid. Regen veroorzaakt dezelfde kringen als in plassen.
  ${s.water ? `if (b.nat.z > 0.0) { N = normalize(N + kringen(v.plek) * (1.0 - betr)); }
  plas = 1.0 - betr;` : ''}
`;
  // Gebruik op de meetpunten dezelfde ruwheid, plassenkaart en materiaalgrenzen.
  // Bewaar de dichtste natte treffer. Waterpeil vergelijkt die met de uiteindelijke
  // diepte, ook als er een muur of grasspriet voor het water staat.
  if (peil) return materiaal + /* wgsl */`
  if (Nv.y > 0.997 && ruw < 0.56 && max(nat, plas) > 0.04) {
    atomicMax(&waterpeil[id], bitcast<u32>(v.pos.z));
  }
  return vec4f(0.0);
}
`;
  return materiaal + /* wgsl */`
  var gebakken = bak.hemel * b.hemelDeel.rgb + bak.zon * b.zon.w;
  if (b.weerZon.w > 0.5) { gebakken = weerlicht(v.plek, Nv, bak, waar == HAL); }
  gebakken = wen(gebakken);
  // Glans uit het rondom-beeld. Dat is op een vaste plek gemaakt; valt er hier minder licht op het vlak dan daar (een hoek, onder een
  // lijst), dan is er ook minder te spiegelen. In het gebakken licht zit ook het vuil; dat maakt de kleur donkerder, niet de spiegeling.
  let om = omgekeerd(v.plek, waar); let recht = rond(Nv * om, 5.0, waar);
  let hier = min(dot(gebakken, HELDER) * g.extra.x / max(dot(recht, HELDER) * 3.14159265, 1e-4), 2.0);
  ${t ? `// Het berekende licht hoort bij het vlak zonder reliëf. Hoeveel meer of minder een schuin kantje van een voeg of golfplaat vangt, volgt
  // uit hetzelfde rondom-beeld: zo is het reliëf ook in de schaduw te zien.
  // De ondergrens is voor een bewolkte nacht: dan staat er in dat beeld zo weinig dat het afronden per kleur meetelt, en werd lamplicht groen.
  gebakken *= clamp((rond(N * om, 5.0, waar) + 3e-5) / (recht + 3e-5), vec3f(0.3), vec3f(3.0));` : ''}
  var spiegel = spiegeling(v.plek, V, N, ruw, waar) * mix(hier * horizon(V, N, Nv), b.rest.x, plas);
  if (waar == HAL) { spiegel = mix(spiegel, gebakken * vec3f(0.18, 0.09, 0.045) * 0.318, onderPlafond(v.plek, Nv, reflect(-V, N), ruw)); }        // eiken (C), in het licht van hier
  spiegel = mix(spiegel, wen(spiegel), ruw);        // een ruit spiegelt de blauwe lucht zelf; dof ijzer kleurt alleen mee met het licht
  spiegel = mix(spiegel, vec3f(dot(spiegel, HELDER)), b.hemelDeel.w * 0.85);
  ${s.halvloer ? `// Dezelfde gefilterde hal, ook vanaf het plein en het perron. Laat de steen
  // schuin in het licht glanzen. Begrens felle ramen naar het licht op de tegel zelf.
  let plaatselijk = gebakken * 0.31830989;
  let fel = dot(spiegel, HELDER) / max(4.0 * dot(plaatselijk, HELDER), 1e-5);
  spiegel = mix(plaatselijk, spiegel * inverseSqrt(1.0 + fel * fel), 0.84);` : `let echt = vloerspiegel(v.plek, V, N, Nv, ruw, max(nat, plas), ign(v.pos.xy + 5.588238 * (b.scherm.w % 64.0))); spiegel = mix(spiegel, mix(echt.rgb, wen(echt.rgb), ruw), echt.w);`}
  ${s.wand === 'tegellijst' ? `
  // De lichte nis kan bij strijklicht de hele donkere lijst overstralen.
  let zijlicht = dot(spiegel, HELDER) / max(0.46 * dot(gebakken, HELDER), 1e-5);
  spiegel *= mix(1.0, inverseSqrt(1.0 + zijlicht*zijlicht), 1.0-smoothstep(0.24,0.64,abs(dot(V,Nv))));` : s.wand === 'voet' ? `
  // De onderste rij vangt het nabije raam. Houd het spiegelbeeld in verhouding
  // tot het plaatselijke licht, ook op het bovenkantje van de plint.
  if (v.plintkop>0.9998 && wh>=0.8246 && wh<=0.8904 && inHal && buitenrand) {
    // Houd de donkere voorzijde rustig. Langs de ronde rand en op de
    // horizontale kop mag de reflectie van de hoge ramen doorlopen.
    let kopglans = smoothstep(0.881,0.889,wh)*(1.0-smoothstep(0.32,0.64,ruw));
    let raamlicht = dot(spiegel, HELDER) / max(mix(0.31,2.4,kopglans) * dot(gebakken, HELDER), 1e-5);
    spiegel *= mix(1.0, inverseSqrt(1.0 + raamlicht*raamlicht), invl);
  }` : s.wand === 'steen' ? `
  // Op de zijwand van het portaal valt de reflectie van de hoge ramen
  // precies in de vlakke strook. Voorkom dat die de voegen wegdrukt.
  if (v.strook>0.9998 && wh>=1.9646 && wh<=2.0104 && abs(Nv.y)<0.14 &&
      abs(wp.x)>4.65 && abs(wp.x)<5.60 && inHal && buitenrand) {
    let portaallicht = dot(spiegel, HELDER) / max(0.65 * dot(gebakken, HELDER), 1e-5);
    spiegel *= mix(1.0, inverseSqrt(1.0 + portaallicht*portaallicht), invl);
  }` : ''}
  ${s.schildering ? `
  // De felle vensters vallen in dezelfde kleine omgevingskaart als de hele wand.
  // Laat de helderheid van de reflectie geleidelijk afvlakken bij overstraling.
  let vensterV = dot(spiegel,HELDER)/max(mix(2.28,1.22,smoothstep(0.17,0.31,ruw))*dot(gebakken,HELDER),1e-5);
  spiegel *= mix(1.0,inverseSqrt(1.0+vensterV*vensterV),deelV);` :
  s.wand === 'voet' || s.wand === 'tegellijst' ? `
  if (wandZij) {
    let nisZ = dot(spiegel,HELDER)/max(mix(0.115,0.82,smoothstep(0.14,0.67,abs(dot(V,Nv)))) * dot(gebakken,HELDER),1e-5);
    spiegel *= mix(1.0,inverseSqrt(1.0+nisZ*nisZ),invl);
  }` : ''}
  ${s.wand ? `
  if (voetzoom) {
    let glansB = dot(spiegel, HELDER) / max(select(0.38,2.1,wh<0.91) * dot(gebakken, HELDER), 1e-5);
    spiegel *= mix(1.0, inverseSqrt(1.0 + glansB*glansB), invl);
  }` : ''}
  var zonlicht = 0.0;
  if (dot(${golf ? 'glad' : 'N'}, b.zon.xyz) > 0.0 && b.zon.w > 0.0) { zonlicht = zonZicht(v.plek, Nv, v.pos.xy, 1.0) * doorGlas(v.plek, waar)${golf ? ' * zon' : ''}; }
  let dfg = textureSampleLevel(tDfg, klem, vec2f(ruw, clamp(dot(N, V), 0.0, 1.0)), 0.0).xy;
  // Bij een volle plas ligt het lucht-wateroppervlak boven het materiaal.
  // Een klamme steen houdt zijn eigen brede glans. Geen tweede lichtbron.
  let f0 = mix(mix(g.optiek.x, 0.006, dof), WATER_F0, plas);
  let l = beschijn(Stof(kleur, ruw, g.gloed.w * (1.0 - plas), f0, mix(1.0, 0.02, dof * (1.0 - plas))), ${golf ? 'glad' : 'N'}, V, gebakken, spiegel, zonlicht, dfg);
  let gloed = ${s.tegel ? 'g.gloed.rgb' : 'gloedNu()'} * (g.scheef.w + 1.5 * (1.0 - g.scheef.w) * clamp(dot(N, V), 0.0, 1.0));      // over de hele bol gemiddeld precies g.gloed
  var bollen = vec3f(0.0); let water = max(nat, plas);
  ${s.halvloer ? '' : 'if (b.bolGloed.w > 0.5 && water > 0.05) { bollen = lampglans(v.plek, N, V, ruw) * water * smoothstep(0.9, 0.98, Nv.y) * (1.0 - echt.w); }'}        // alleen op wat plat ligt: een ronde draad is dunner dan een beeldpunt en gaat fonkelen
  let uit = min(inMist(l.diffuus + l.glans + gloed + bollen, v.plek, 1.0) * b.oog.w, vec3f(6e4));        // de zon in een plas is feller dan het beeld kan bewaren
  // De gebruikelijke menging van glas verhoogt deze alfa vanzelf met de
  // ondoorzichtige fractie van de ruit. Wat de ruit spiegelt blijft zo staan.
  let deel = min(l.omgeving / max(dot(l.diffuus + l.glans + gloed + bollen, HELDER), 1e-8), 1.0);
  return vec4f(mix(uit, klasseKleur(v.a.w, N, V), betr), 1.0 - deel);
}
`;
}

/** Een ruit waarvan de normaal minder dan dit langs z ligt, staat dwars op de gevel. Buiten het gedeelde beeld kan hij in het scherm zelf spiegelen. */
export const DWARS = 0.6;
// Doorsnede van de twee gesloten kopgevels onder de hoge kap (m).
export const KOPGEVEL = { links: -58.469, rechts: 55.025, spoor: -28.0, hal: -16.5 };
// Buiten beide beelden telt waar de straal de gevel raakt: in een open deur ligt de hal of de wachtkamer, ernaast baksteen. Van en tot welke x
// (m, links en rechts gelijk), gemeten in het model. De wachtkamer heeft geen lamp: daar valt alleen licht van buiten in.
const OPEN = { portaal: [[0, 0.86], [2.4, 4.17]], zij: [[9.3, 11.15], [12.55, 14.15]], perron: [[6.3, 8], [9.25, 11.3], [12.55, 14.3]], kamer: [[49.14, 50.86], [52.47, 54.2], [55.78, 57.5]] };
const opening = (naam) => OPEN[naam].map(([a, b]) => `(a > ${a.toFixed(2)} && a < ${b.toFixed(2)})`).join(' || ');
/** Glas. Er gaat licht doorheen, een deel kaatst terug (aan de voorkant en aan de achterkant van de ruit), en aanslag of melkglas licht zelf op. */
export function glas({ uv }, kwaliteit) {
  return BEELD + MIST + VORM + GROEP + LICHT + zonSchaduw(kwaliteit) + VERVOER({ uv, glas: true }) + /* wgsl */`
@group(1) @binding(2) var tVorig: texture_2d<f32>;            // het vorige beeld
@group(1) @binding(3) var tDiepte: texture_depth_2d;          // en hoe diep alles staat, van nu

/** Projecteer de straal van NU in de opname. Een punt op die straal heeft
 *  schermpositie richting + verschil / diepte. Na twee keer lezen volgt ook
 *  de nabije gevel het oog, zonder zoeken in stappen of wisselende ruis. */
fn uitRuit(m: mat4x4f, laag: i32, p: vec3f, r: vec3f, ruw: f32) -> vec4f {
  let a = m * vec4f(p, 1.0); let d = m * vec4f(r, 0.0);
  if (d.w <= 0.01 || a.w <= 0.0) { return vec4f(0.0); }
  let richting = d.xy / d.w; let stap = vec2f(0.5, -0.5);
  let verschil = (a.xy - richting * a.w) * stap; let ver = richting * stap + 0.5;
  let grens = 1.0 / max(a.w, 0.08);
  let u0 = ver + verschil / max(0.5, a.w + 6.0);
  let u1 = ver + verschil * min(textureSampleLevel(tRuit, klem, u0, laag, 0.0).a, grens);
  let k1 = textureSampleLevel(tRuit, klem, u1, laag, 0.0);
  let u2 = ver + verschil * min(k1.a, grens);
  let k2 = textureSampleLevel(tRuit, klem, u2, laag, 0.0);
  // Bij een rand kan de straal heen en weer springen tussen bijvoorbeeld
  // een kolom en de lucht. Bij een vaste diepte komen we weer op u2 uit.
  // Geef bij twijfel beide kanten van de rand gewicht, zonder extra lezing.
  let afwijking = (min(k2.a, grens) - min(k1.a, grens)) * verschil * vec2f(textureDimensions(tRuit));
  let onzeker = 0.5 * smoothstep(0.25, 9.0, dot(afwijking, afwijking));
  // Twee ongeldige treffers kunnen samen een geldig midden lijken.
  // Laat een tot aan de textuurrand uitgerekte kleur niet meetellen.
  let rand = min(min(u1, 1.0 - u1), min(u2, 1.0 - u2));
  let deel = smoothstep(0.0, 0.045, min(rand.x, rand.y));
  // Meet de grootte van de bundel in de eigen uitsnede van deze laag.
  // Trek de lensverschuiving uit de tweede rij. Het beeld van iets vlak
  // tegen de ruit blijft scherp. De twee dieptetoetsen blijven op niveau 0.
  let y = vec3f(m[0].y, m[1].y, m[2].y);
  let kijkas = vec3f(m[0].w, m[1].w, m[2].w);
  let f = 0.5 * f32(textureDimensions(tRuit).y) * length(y - kijkas * dot(y, kijkas)) / max(0.25, d.w);
  let achter = clamp(1.0 - a.w * k2.a, 0.0, 1.0);
  let breed = f * max(0.78 / b.rest.y, 0.68 * ruw * ruw * achter);
  var kleur = mix(k2.rgb, k1.rgb, onzeker);
  if (breed > 1.0) {
    // De kleur mag vervagen. Een sprong in diepte blijft een grens.
    let zacht = textureSampleLevel(tRuit, klem, u2, laag, log2(breed));
    kleur = mix(zacht.rgb, kleur, 2.0 * onzeker);
  }
  return vec4f(kleur, 1.0) * deel;
}
fn inKopgevel(yz: vec2f) -> bool {
  return yz.x > 0.0 && yz.x < ${BOOG.top} && yz.y > ${KOPGEVEL.spoor.toFixed(1)} && yz.y < ${KOPGEVEL.hal};
}
fn uitGlasvlak(nr: i32, p: vec3f, r: vec3f, ruw: f32) -> vec4f {
  let s = b.glas[nr].stand; let lagen = i32(s.x);
  var nieuw = uitRuit(b.glas[nr].nu, lagen & 7, p, r, ruw);
  if (s.z < 1.0) {
    let oud = uitRuit(b.glas[nr].oud, (lagen >> 3u) & 7, p, r, ruw);
    // Bij draaien valt één opname eerder buiten beeld. Gebruik daar de
    // andere, zodat het algemene omgevingsbeeld er niet even doorheen komt.
    // Een nieuwe strook groeit mee met de gewone overgang. De oude
    // strook blijft langer staan waar het nieuwe beeld nog ontbreekt.
    let t = mix(s.z, smoothstep(0.45, 1.0, s.z), (1.0 - nieuw.w) * oud.w);
    // Dezelfde hemel achter een smalle kolom kan tussen twee opnamen
    // opduiken. Een paar procent lineair HDR-licht is dan al bijna wit.
    // Meng in de overlap op wortelhelderheid. De dekking blijft lineair.
    let zacht = mix(sqrt(max(oud.rgb, vec3f(0.0))), sqrt(max(nieuw.rgb, vec3f(0.0))), t);
    nieuw = mix(mix(oud, nieuw, t), vec4f(zacht * zacht, mix(oud.w, nieuw.w, t)), oud.w * nieuw.w);
  }
  return nieuw;
}
fn glasbeeld(p: vec3f, N: vec3f, r: vec3f, ruw: f32) -> vec4f {
  var som = vec4f(0.0); var gewicht = 0.0; var dekking = 0.0;
  for (var i = 0; i < ${SPIEGELS}; i++) {
    let stand = b.glas[i].stand;
    let f = b.glas[i].vlak;
    let hoek = dot(f.xyz, N);
    if (stand.y <= 0.0 || hoek <= 0.998) { continue; }
    // Alleen bijna evenwijdige ruiten kunnen een dieptebeeld delen.
    // Lees vanaf het werkelijke glaspunt, ook voor terugliggende ruiten.
    // De normaal van een hoekpunt is afgerond op twee keer acht bits. Bij een
    // schuine gevel zit hij tot 0,45 graden naast het vlak, en dan blijft er
    // van de marge te weinig over. Met bit 6 telt dat toch als evenwijdig.
    let ruim = (i32(stand.x) & 64) != 0;
    let evenwijdig = select(smoothstep(0.99998, 0.99999, hoek), smoothstep(0.9999, 0.99996, hoek), ruim);
    // Steekt deze ruit uit voor het opgenomen vlak, dan staat de gevel eronder
    // mee in de opname. Daarvoor geldt een eigen, kleinere marge: hele
    // centimeters zijn de gewone marge, de rest maal tien die ervoor (m).
    let uit = dot(p, f.xyz) - f.w;
    let marge = select(stand.w, select(floor(stand.w) * 0.01, fract(stand.w) * 10.0, uit > 0.0), ruim);
    let ruimte = evenwijdig * marge;
    let verschil = abs(uit);
    let past = 1.0 - smoothstep(0.023 + ruimte, 0.05 + 1.4 * ruimte, verschil);
    if (past <= 0.0) { continue; }
    // Bij het naderen gaat een gedeelde opname over in een eigen opname.
    // Meng in de overlap op diepte zodat de volgorde geen sprong geeft.
    let k = uitGlasvlak(i, p, r, ruw);
    let deel = stand.y * past * smoothstep(0.998, 0.9998, hoek);
    let w = deel / (1.0 + 8.0 * verschil);
    som += k * w;
    gewicht += k.w * w;
    dekking = min(1.0, dekking + k.w * deel);
  }
  return som * (dekking / max(gewicht, 1e-6));
}
/** 0: de straal gaat van het gebouw af. 1: de hal in, 2: de wachtkamer in, 3: tegen de muur. */
fn achterDeur(plek: vec3f, r: vec3f) -> i32 {
  let ver = abs(plek.x); let plein = plek.z > -1.0 && plek.z < 2.7 && ver < 14.6 && r.z < 0.0; let perron = plek.z > -16.1 && plek.z < -15.1 && r.z > 0.0;
  if (plek.y > 3.7 || !(plein || perron)) { return 0; }
  let vlak = select(select(-0.85, 1.9, ver < 5.3), -15.15, perron); let x = plek.x + r.x * (vlak - plek.z) / r.z; let a = abs(x);
  if (plein) { return select(3, 1, select(${opening('zij')}, ${opening('portaal')}, ver < 5.3)); }
  if (ver < 15.0) { return select(3, 1, ${opening('perron')}); }
  return select(select(0, 3, plek.x < -48.0 && plek.x > -58.5), 2, x < 0.0 && (${opening('kamer')}));
}
fn opScherm(c: vec4f) -> vec2f { return c.xy / c.w * vec2f(0.5, -0.5) + 0.5; }
fn hoeDiep(c: vec4f) -> f32 { return textureLoad(tDiepte, vec2i(opScherm(c) * b.scherm.xy), 0); }
// Voor dwars glas buiten de opnamen. Lees alleen wat de straal in de
// huidige diepte raakt. De kleur komt uit het bijbehorende vorige beeld.
fn inBeeld(plek: vec3f, r: vec3f) -> vec4f {
  let c0 = b.vp * vec4f(plek, 1.0); let c1 = b.vp * vec4f(r, 0.0); var van = 0.0; var t = 0.045; var raak = -1.0; var ervoor = true;
  for (var i = 0; i < 36; i++) {
    let c = c0 + c1 * t; if (c.w < b.deur.y || any(abs(c.xy) >= vec2f(c.w))) { break; }
    let achter = c.w > b.deur.y / max(hoeDiep(c), 1e-7);
    if (achter && ervoor) {
      // Zoek eerst op waar hij erachter verdwijnt, en kijk daar pas of hij iets raakt of achter een rand langs gaat. Andersom hangt het antwoord af van waar de
      // stappen toevallig vallen. Om die reden ook geen ruis op het begin: dat gaf een weefpatroon op de ruit zolang je loopt.
      var x = van; var y = t;
      for (var k = 0; k < 7; k++) { let m = (x + y) * 0.5; let e = c0 + c1 * m; if (e.w > b.deur.y / max(hoeDiep(e), 1e-7)) { y = m; } else { x = m; } }
      let e = c0 + c1 * y; if (e.w - b.deur.y / max(hoeDiep(e), 1e-7) < 0.04 + 0.012 * y) { raak = y; break; }
    }
    ervoor = !achter; van = t; t = t * 1.2 + 0.03;
  }
  // Niets geraakt: kijkt hij naar een stuk open lucht dat in beeld is, dan is het dat
  var punt = vec4f(plek + r * raak, 1.0);
  if (raak < 0.0) { if (c1.w <= 0.0 || any(abs(c1.xy) >= vec2f(c1.w)) || hoeDiep(c1) > 0.0) { return vec4f(0.0); } punt = vec4f(r, 0.0); }
  let o = b.vorigVp * punt; if (o.w <= 0.0) { return vec4f(0.0); }
  let rand = smoothstep(vec2f(0.0), vec2f(0.08), 1.0 - abs(o.xy / o.w)); let w = rand.x * rand.y * b.deur.z;
  return vec4f(textureSampleLevel(tVorig, klem, opScherm(o), 0.0).rgb * b.deur.x * w, w);
}
@fragment fn fs(v: Naar, @builtin(front_facing) voor: bool) -> @location(0) vec4f {
  let V = normalize(b.oog.xyz - v.plek);
  let Nr = normalize(v.n);
  let dn = max(abs(dpdx(Nr)), abs(dpdy(Nr)));
  let maat = max(length(dpdx(v.plek)), length(dpdy(v.plek)));
  ${uv ? 'let tx = dpdx(v.uv); let ty = dpdy(v.uv);' : ''}
  // De dunne ruiten van het bureau en het portaal zijn als een massief
  // plaatje gebouwd. De tweede grenslaag zit al in de Fresnelterm hieronder.
  // Het vlakke glas boven het bureau heeft maar één kant in het model.
  if (!voor && g.maat.y > 0.5 && abs(Nr.y) < 0.98) { return vec4f(0.0); }
  let Nv = select(-Nr, Nr, dot(Nr, V) >= 0.0);
  if (g.extra.w > 0.5 && (v.plek.x > -40.0 || b.oog.z < -15.1)) { return vec4f(0.0); }

  let p = v.plek;
  let kopX = select(${KOPGEVEL.links}, ${KOPGEVEL.rechts}, p.x > 0.0);
  let voorbij = (p.x - kopX) * sign(p.x);
  let helder = g.gloed.x > 0.9 && i32(g.schaal.z) != HAL;
  // Ruiten schrijven geen diepte. Een kier langs het hulpvlak laat
  // anders de achterkant van een zijruit over de kopgevel heen spiegelen.
  if (!voor && helder && voorbij > 0.05) {
    let afstand = (p.x - b.oog.x) * sign(p.x);
    if (afstand > voorbij && inKopgevel(mix(p.yz, b.oog.yz, voorbij / afstand))) { return vec4f(0.0); }
  }

  // Getrokken glas: lange, zwakke golven in meters op de ruit. Onder de
  // resolutie verdwijnen ze geleidelijk. Geen ruis in schermcoördinaten.
  let golf = sin(vec3f(dot(p, vec3f(17.2, 2.7, 9.3)), dot(p, vec3f(8.6, -4.5, 23.1)), dot(p, vec3f(30.1, 6.8, -15.5))));
  let fijn = 1.0 - smoothstep(0.016, 0.09, maat);
  var helling = vec2f(golf.x + 0.52 * golf.z, 0.45 * golf.y - 0.16 * golf.x) * (g.maat.x * fijn);
  var heel = 1.0; var lood = 0.0; var dof = 0.0;
  ${uv ? `// Dezelfde zeskanten en ruitjes als in interieur_materialen.tegelbeeld.
  // Gebruik de echte pixelmaat voor het lood, ook bij lagere tekenresolutie.
  // Ver weg telt het gemiddelde aandeel lood (13,3%). De rozet is blank glas.
  if (g.schaal.w > 0.5 && !(p.z > 0.0 && p.y > ${ROZET.van} && abs(p.x) < ${ROZET.half})) {
    let uv = v.uv * 4.0;
    let d = abs(uv - round(uv)) * vec2f(1.0, 2.55);
    let lijn = min(abs(0.5 - d.x - d.y) * 0.707, max(d.x, 0.5 - d.y));
    let cel = select(floor(uv) + 0.5, round(uv), d.x + d.y < 0.5);
    let breed = vec2f(4.0, 10.2);
    let px = max(length(tx * breed), length(ty * breed));
    let zacht = max(0.008, 0.6 * px); let ver = smoothstep(0.075, 0.42, px);
    lood = mix(1.0 - smoothstep(0.042 - zacht, 0.042 + zacht, lijn), 0.133, ver);
    let r = dot(textureSampleGrad(tKleur, herhaal, v.uv, tx, ty).rgb, vec3f(0.333333));
    heel = min(r * 1.15, 1.0 - lood);
    let hoek = sin(vec2f(dot(cel, vec2f(7.5, 19.1)), dot(cel, vec2f(21.3, 5.3))));
    helling = 0.55 * helling + hoek * (0.008 * (1.0 - ver) * (1.0 - lood));
    dof = 0.022 + 0.008 * hoek.x * (1.0 - ver);
  }` : ''}
  // Een dakruit heeft ook twee raakrichtingen. De oude as verdween
  // voor horizontaal glas, waardoor de golving daar nul werd.
  let zij = normalize(select(vec3f(-Nr.z, 0.0, Nr.x), vec3f(Nr.y, -Nr.x, 0.0), abs(Nr.y) > 0.999));
  let boog = normalize(Nr + zij * helling.x + cross(zij, Nr) * helling.y);
  let N = select(-boog, boog, dot(Nr, V) >= 0.0);
  let ruw = min(max(g.kleur.w + dof, 0.045) + max(max(dn.x, dn.y), dn.z) + 0.025 * (1.0 - fijn), 1.0);
  let kamer = g.extra.w > 0.5 && p.x < -40.0; let R = reflect(-V, N);
  let dwars = abs(Nr.z) < ${DWARS} && abs(Nr.y) < 0.02;
  // De ruit in een kopgevel staat net buiten de dakrand. Neem aan de
  // kijkzijde een punt voorbij het metselwerk voor de keuze van de ruimte.
  let kop = dwars && helder;
  let nis = kop && p.x * Nv.x < 0.0 && inKopgevel(p.yz) && abs(voorbij) < 0.025;
  let zijde = p + vec3f(select(0.0, Nv.x, kop), 0.0, 0.0);
  var waar = select(omgeving(zijde, Nv, V, 0.5), PERRON, kamer);
  var spiegel = vec3f(0.0); var echt = vec4f(0.0);
  if (ruw < 0.2 && lood < 1.0 && b.vlak.y < 2.5) {
    echt = glasbeeld(p, Nv, R, ruw);
    // Een schermtreffer op een verre kopwand springt bij elke spijl naar
    // een andere diepte. Reserveer deze aanvulling voor glas vlakbij.
    if (dwars && b.deur.x > 0.0 && echt.w < 1.0) {
      let nabij = 1.0 - smoothstep(1.75, 5.0, distance(b.oog.xyz, p));
      if (nabij > 0.0) { echt += inBeeld(p, R) * ((1.0 - echt.w) * nabij); }
    }
  }
  // Geleidelijke overgang naar de ruwe omgevingskaart.
  echt *= 1.0 - smoothstep(0.14, 0.20, ruw);
  let achter = select(0, achterDeur(v.plek, R), dwars); let eigen = waar; if (achter == 1) { waar = HAL; }
  // Elke ruit houdt een plaatselijk spiegelbeeld bij iedere kijkhoek.
  // Ook als meer dan vier richtingen tegelijk in beeld zijn, bepalen
  // glas en pixelgrootte de scherpte in plaats van de loopsnelheid.
  if (echt.w < 1.0) {
    // De opname langs het spoor ziet aan de horizon soms open lucht
    // waar de straal vanaf de ruit onder de kap blijft. Kijk 14 m
    // vooruit en laat de correctie naar de open zijkant toe verdwijnen.
    var binnen = 0.0;
    if (kop && (waar == PERRON || waar == MIDDEN)) {
      let dak = select(${vak4('hoog')}, ${vak4('midden')}, waar == MIDDEN);
      binnen = vak((p + 14.0 * R).xz, dak, 2.0) * smoothstep(0.65, 0.95, abs(R.x));
    }
    let wazig = max(ruw - 0.045, 0.065 * (1.0 - fijn));
    // Een te brede bundel mengt op de kopramen de heldere hemel langs
    // het spoor door het hele spiegelbeeld, ook midden onder de kap.
    // Vlakbij neemt de spiegelcamera het over. Laat ook tijdens een
    // snelle nadering de vervangende glans naar dat lichtniveau toegroeien.
    let veraf = select(0.0, smoothstep(8.0, 29.0, abs(p.x - b.oog.x)), nis);
    let bundel = select(0.10, mix(0.49, 0.30, veraf), nis);
    spiegel = spiegeling(v.plek, V, N, max(wazig, bundel * binnen), waar);
    if (binnen > 0.0) {
      // Zachte bovengrens voor het omgevingsbeeld, evenredig met het
      // daglicht. De echte spiegelopname en direct zonlicht komen erna.
      let grens = max(0.0001, b.hemelVlak.y * b.hemelDeel.y * 0.032);
      let licht = dot(spiegel, HELDER);
      let fel = licht / grens;
      if (nis) {
        // Het omgevingsbeeld is opgenomen naast de hoge kap. Schat
        // aan de hand van de straal waar de open spoorzijde in beeld
        // komt. Onder het dak blijft veel minder daglicht over. Laat
        // de scherpe opname en de zon hun eigen helderheid houden.
        let totRand = p.z + 20.0 * R.z - ${KOPGEVEL.spoor.toFixed(1)};
        let openZijde = 1.0 - smoothstep(-1.0, 7.0, totRand);
        let deel = mix(0.55, mix(0.025, 0.16, openZijde), veraf);
        spiegel = mix(spiegel, vec3f(licht), (1.0 - 0.3 * veraf) * binnen) * mix(1.0, deel / (deel + fel), binnen);
      } else {
        spiegel *= mix(1.0, inverseSqrt(1.0 + fel * fel), binnen);
      }
    }
  }
  if (achter > 1) { spiegel = rond(vec3f(0.0, 0.0, sign(-R.z)), 5.0, eigen) * select(vec3f(0.3, 0.27, 0.22), vec3f(0.21, 0.095, 0.07), achter == 3) * 0.5; }        // half zo licht: het ligt in de schaduw (C)
  spiegel = spiegel * (1.0 - echt.w) + echt.rgb;
  if (waar != HAL) {
    // Bij grijs weer spiegelt een ruit geen blauwe lucht en felle wolken, maar hoogstens een geheel bewolkte hemel (CIE: laag boven de grond een derde
    // van recht boven) of de grond, die 0,3 van het licht terugkaatst.
    let fel = dot(spiegel, HELDER); let r = R.y;
    let grijs = b.lucht.z / b.rest.x * mix(0.245, (1.0 + 2.0 * max(r, 0.0)) / 3.0, smoothstep(-0.05, 0.05, r));
    spiegel = mix(spiegel, mix(spiegel, vec3f(fel), 0.85) * min(1.0, grijs / max(fel, 1e-4)), b.hemelDeel.w);
  }
  // de zon telt op melkglas, en waar een ruit hem weerspiegelt
  var zonlicht = 0.0;
  if (b.zon.w > 0.0 && dot(N, b.zon.xyz) > 0.0 && (g.gloed.w > 0.2 || lood > 0.1 || dot(reflect(-V, N), b.zon.xyz) > 0.93)) { zonlicht = zonZicht(v.plek, N, v.pos.xy, 1.0); }
  let dfg = textureSampleLevel(tDfg, klem, vec2f(ruw, clamp(dot(N, V), 0.0, 1.0)), 0.0).xy;
  // Brekingsindex 1,46 voor het getrokken glas (interieur_materialen.py).
  // Neem de terugkaatsing aan beide grensvlakken samen, ook onder een schuine hoek.
  let f0 = g.optiek.x;
  let l = beschijn(Stof(mix(g.kleur.rgb * g.gloed.w, vec3f(0.15), lood), ruw, 0.0, f0, 1.0), N, V, rond(select(N, vec3f(0.0, 0.0, -1.0), kamer), 5.0, waar) * 3.14159265, spiegel * mix(select(b.rest.x, 1.0, waar == HAL), 1.0, echt.w), zonlicht, dfg);
  let F = clamp(verstrooid(vec3f(f0), 1.0, dfg).x, 0.0, 1.0); let door = g.gloed.x * heel; let tweemaal = 2.0 / (1.0 + F);
  var uitGlas = l.diffuus;
  if (g.extra.z > 0.0) {
    // Matglas in de strook langs een kap: het licht op door wat er aan de andere kant op valt. Van onder de kap gezien is dat de lucht en de zon
    // (deel van het licht op een vrij liggend vlak: gemeten met het lichtprogramma), van buiten gezien het donker onder de kap.
    let hart = select(-57.5, -22.0, v.plek.z > -40.0); let schuin = -dot(N, b.zon.xyz);
    var over = rond(-N, 5.0, PERRON) * 3.14159265;
    if (N.z * (hart - v.plek.z) > 0.0) {
      over = b.hemelVlak.rgb * b.hemelDeel.rgb * 0.55;
      if (schuin > 0.0 && b.zon.w > 0.0) { over += b.zonVlak.rgb * (0.13 * b.zon.w) + b.zonKleur.rgb * (schuin * zonZicht(v.plek, -N, v.pos.xy, 1.0)); }
    }
    uitGlas += wen(over) * g.kleur.rgb * (g.extra.z * 0.31830989);
  }
  var glans = l.glans * tweemaal * (1.0 - lood);
  ${!uv ? `// In helder gevelglas kan een glimp lucht het zicht op de stof
  // achter de ruit heel even overstralen. Rol alleen de pieken boven
  // de middentonen af. Onder een strijkhoek blijft het glas spiegelen.
  if (helder) {
    let piek = max(0.0, dot(glans, HELDER) * b.oog.w - 0.45);
    let demping = 0.6 * (1.0 - smoothstep(0.10, 0.35, F));
    glans *= 1.0 - demping * (piek * piek / (0.72 + piek * piek));
  }` : ''}
  var doorzicht = door * (1.0 - F * tweemaal);
  if (nis) {
    // De kamer ontbreekt. Achter het glas staat een te smal hulpvlak
    // of metselwerk. Benader het diffuse licht in de nis met een deel
    // van het strooilicht onder de kap. Ruit en nis delen één mistweg.
    uitGlas = vec3f(dot(l.diffuus, HELDER) * 0.45 * doorzicht);
    doorzicht = 0.0;
  }
  let s = inMist(uitGlas + glans, v.plek, 1.0 - doorzicht) * b.oog.w;
  return vec4f(s / (1.0 + max(s.r, max(s.g, s.b)) * 0.05), 1.0 - doorzicht);
}
`;
}

export const VLAK = /* wgsl */`
@vertex fn vs(@builtin(vertex_index) i: u32) -> @builtin(position) vec4f { return vec4f(f32((i << 1u) & 2u) * 2.0 - 1.0, f32(i & 2u) * 2.0 - 1.0, 0.0, 1.0); }
`;

// Het rondom-beeld uit Blender kijkt naar +Y (in de browser -Z): de middelste kolom van het beeld ligt in die richting.
export const RONDOM_UV = /* wgsl */`
fn rondomUv(d: vec3f) -> vec2f { return vec2f(atan2(d.x, -d.z) * 0.15915494 + 0.5, 0.5 - asin(clamp(d.y, -1.0, 1.0)) * 0.31830989); }
`;

// Het model houdt ergens op, en van boven kijk je daar overheen. Onder de horizon ligt daar het land in de ochtendnevel: hoe verder weg, hoe meer het
// de kleur krijgt van de lucht vlak boven de horizon. hoogte: de sinus van de hoek waar die kleur vandaan komt (4,5 graad). land: velden en stad,
// naast een nevel van 1. zicht: over zoveel meter blijft een derde van het land over.
export const VERTE = { hoogte: 0.078, land: [0.62, 0.6, 0.52], zicht: 900 };
export const LUCHT = BEELD + VLAK + RONDOM_UV + /* wgsl */`
@group(1) @binding(0) var hemel: texture_2d<f32>;
@group(1) @binding(1) var lin: sampler;
@fragment fn fs(@builtin(position) p: vec4f) -> @location(0) vec4f {
  let q = b.richting * vec4f(p.x / b.scherm.x * 2.0 - 1.0, 1.0 - p.y / b.scherm.y * 2.0, 0.0, 1.0);
  let d = normalize(q.xyz);
  // het beeld bevat alleen de hemel en een randje onder de horizon; in de onderste rij staat de nevel (zetLucht in motor.js)
  let maat = vec2f(textureDimensions(hemel)); let uv = rondomUv(d);
  var lucht = textureSampleLevel(hemel, lin, uv * vec2f(1.0, 0.5 * maat.x / maat.y), 0.0).rgb;
  if (d.y < ${VERTE.hoogte}) {
    let nevel = textureSampleLevel(hemel, lin, vec2f(uv.x, 1.0), 0.0).rgb;
    let ver = max(b.oog.y, 2.0) / max(-d.y, 1e-5);       // zoveel meter verderop raakt deze blik de grond
    let land = nevel * mix(vec3f(1.0), vec3f(${VERTE.land.join(', ')}), exp(-ver / ${VERTE.zicht.toFixed(1)}));
    lucht = select(land, mix(nevel, lucht, smoothstep(0.0, ${VERTE.hoogte}, d.y)), d.y > 0.0);
  }
  // Bewolkt: de verdeling van een geheel bewolkte hemel (CIE), met een zwakke tekening uit de wolken van het hemelbeeld.
  let tekening = clamp(pow(max(dot(lucht, vec3f(0.2126, 0.7152, 0.0722)) / b.lucht.w, 1e-4), 0.25), 0.75, 1.2);
  let grijs = vec3f(0.97, 1.0, 1.05) * b.lucht.z * (1.0 + 2.0 * max(d.y, 0.0)) / 3.0 * tekening;
  return vec4f(mix(lucht * b.lucht.y, grijs, b.hemelDeel.w) * b.oog.w, 1.0);
}
`;

/** De richting van een punt op een kant van een kubus; u.kant zegt welke. */
export const KANT = /* wgsl */`
fn richting(uv: vec2f) -> vec3f { return richtingVan(uv, u.kant); }
fn richtingVan(uv: vec2f, kant: u32) -> vec3f {
  let a = uv.x * 2.0 - 1.0; let c = 1.0 - uv.y * 2.0;
  switch (kant) {
    case 0u: { return vec3f(1.0, c, -a); } case 1u: { return vec3f(-1.0, c, a); }
    case 2u: { return vec3f(a, 1.0, -c); } case 3u: { return vec3f(a, -1.0, c); }
    case 4u: { return vec3f(a, c, 1.0); } default: { return vec3f(-a, c, -1.0); }
  }
}
`;
// Rondom-beeld naar een kubus met zes standen, van spiegelglad naar ruw (GGX, zoals de voorfiltering van three.js).
export const KUBUS = VLAK + RONDOM_UV + /* wgsl */`
struct Vlak { kant: u32, ruw: f32, maat: f32, plafond: f32 };
@group(0) @binding(0) var<uniform> u: Vlak;
@group(0) @binding(1) var bron: texture_2d<f32>;
@group(0) @binding(2) var lin: sampler;
@group(0) @binding(3) var grof: texture_cube<f32>;
${KANT}@fragment fn glad(@builtin(position) p: vec4f) -> @location(0) vec4f {
  let d = normalize(richting(p.xy / u.maat));
  return vec4f(min(textureSampleLevel(bron, lin, rondomUv(d), 0.0).rgb, vec3f(u.plafond)), 1.0);
}
@fragment fn halveer(@builtin(position) p: vec4f) -> @location(0) vec4f { return verklein(p, u.kant); }
fn verklein(p: vec4f, kant: u32) -> vec4f {
  var som = vec3f(0.0);
  for (var i = 0u; i < 4u; i++) { som += textureSampleLevel(grof, lin, normalize(richtingVan((p.xy + vec2f(f32(i & 1u), f32(i >> 1u)) * 0.5 - 0.25) / u.maat, kant)), 0.0).rgb; }
  return vec4f(som * 0.25, 1.0);
}
@fragment fn ruwer(@builtin(position) p: vec4f) -> @location(0) vec4f {
  let N = normalize(richting(p.xy / u.maat));
  let op = select(vec3f(0.0, 0.0, 1.0), vec3f(1.0, 0.0, 0.0), abs(N.z) > 0.9);
  let T = normalize(cross(op, N)); let B = cross(N, T);
  let a = u.ruw * u.ruw; let a2 = a * a;
  var som = vec3f(0.0); var gew = 0.0; let breed = f32(textureDimensions(grof, 0).x);
  const n = 96u;
  for (var i = 0u; i < n; i++) {
    var h = i; h = (h << 16u) | (h >> 16u); h = ((h & 0x55555555u) << 1u) | ((h & 0xaaaaaaaau) >> 1u); h = ((h & 0x33333333u) << 2u) | ((h & 0xccccccccu) >> 2u);
    h = ((h & 0x0f0f0f0fu) << 4u) | ((h & 0xf0f0f0f0u) >> 4u); h = ((h & 0x00ff00ffu) << 8u) | ((h & 0xff00ff00u) >> 8u);
    let x = vec2f((f32(i) + 0.5) / f32(n), f32(h) * 2.3283064365386963e-10);
    let ct = sqrt((1.0 - x.x) / (1.0 + (a2 - 1.0) * x.x)); let st = sqrt(1.0 - ct * ct); let phi = 6.2831853 * x.y;
    let H = T * (st * cos(phi)) + B * (st * sin(phi)) + N * ct;
    let L = 2.0 * ct * H - N; let nl = dot(N, L);
    if (nl <= 0.0) { continue; }
    let d = ct * ct * (a2 - 1.0) + 1.0; let pdf = a2 / (3.14159265 * d * d) * 0.25;
    let lod = 0.5 * log2(1.0 / (f32(n) * pdf) / (12.56637 / (6.0 * breed * breed))) + 0.5;
    som += textureSampleLevel(grof, lin, L, max(lod, 0.0)).rgb * nl; gew += nl;
  }
  return vec4f(som / max(gew, 1e-4), 1.0);
}
`;

// Drie verschillende zijden van één maat. Ook bij acht bytes per
// kleurdoel past dit binnen 32 bytes per beeldpunt.
export const KUBUS_DRIE = KUBUS + /* wgsl */`
struct Drie { @location(0) a: vec4f, @location(1) b: vec4f, @location(2) c: vec4f };
@fragment fn kleinDrie(@builtin(position) p: vec4f) -> Drie {
  return Drie(verklein(p, u.kant), verklein(p, u.kant + 1u), verklein(p, u.kant + 2u));
}
`;

// Beeld opbouwen over een reeks beelden (TAAU). Elk beeld is een stukje kleiner dan het scherm en telkens een fractie van een
// punt verschoven; hier komen ze samen in een groter, scherp beeld. In beweging wordt het vorige beeld meegeschoven en
// begrensd door wat er nu te zien is; sta je stil, dan telt alles gewoon op en wordt het beeld steeds fijner.
const STAPEL_MAAT = /* wgsl */`
struct Stapel { vorige: mat4x4f, maatIn: vec2f, maatUit: vec2f, schuif: vec2f, texIn: vec2f, hoogstens: f32, grens: f32, belicht: f32, leeg: f32,
  hoogte: vec4f, diep: vec4f,      // van een punt op het scherm naar zijn hoogte in de wereld en 1 / afstand: twee rijen van de omgekeerde matrix
  kort: vec4f,                     // x: zoveel beelden telt de straat vlakbij hoogstens mee, want daar lopen kringen door de plassen (0: geen regen).
                                   // y: hetzelfde voor de lucht, want de wolken drijven. z: voor al het andere, want daar trekt wolkenschaduw overheen (0: niets beweegt).
                                   // w: 1 als er sterren staan
  wind: vec4f,                     // zoveel schuift de lucht recht boven je sinds het vorige beeld, op het scherm van toen
  lens: vec4f,                     // optisch midden en brandpuntsafstand in beeldpunten, nabijvlak in meters
  contact: vec4f,                  // sterkte, draaiing, bereik in meters, stapverschuiving
  wereldX: vec4f, wereldY: vec4f, wereldZ: vec4f,  // van camera naar wereld, met het oog in w
  kaarten: vec4f,                  // ruimte, vloer, snijwerk en realtime actief
};
`;
export const contactSchaduw = (stappen) => VLAK + STAPEL_MAAT + contact(stappen);
export const STAPEL = VLAK + STAPEL_MAAT + /* wgsl */`
@group(0) @binding(0) var<uniform> t: Stapel;
@group(0) @binding(1) var nu: texture_2d<f32>;
@group(0) @binding(2) var diepte: texture_depth_2d;
@group(0) @binding(3) var oud: texture_2d<f32>;
@group(0) @binding(4) var lin: sampler;
// felle punten wegen minder: anders flikkert een glimp zon
fn naar(c: vec3f) -> vec3f { let k = c / (1.0 + max(c.r, max(c.g, c.b))); return vec3f(dot(k, vec3f(0.25, 0.5, 0.25)), dot(k, vec3f(0.5, 0.0, -0.5)), dot(k, vec3f(-0.25, 0.5, -0.25))); }
fn terug(y: vec3f) -> vec3f { let k = max(vec3f(y.x + y.y - y.z, y.x + y.z, y.x - y.y - y.z), vec3f(0.0)); return k / max(1.0 - max(k.r, max(k.g, k.b)), 1.0 / 4096.0); }
fn oudBeeld(uv: vec2f) -> vec4f {
  // Catmull-Rom in vijf keer lezen: het oude beeld wordt niet elke keer een beetje waziger
  let maat = t.maatUit; let p = uv * maat; let c = floor(p - 0.5) + 0.5; let f = p - c;
  let w0 = f * (-0.5 + f * (1.0 - 0.5 * f)); let w1 = 1.0 + f * f * (-2.5 + 1.5 * f); let w2 = f * (0.5 + f * (2.0 - 1.5 * f)); let w3 = f * f * (-0.5 + 0.5 * f);
  let w12 = w1 + w2; let p0 = (c - 1.0) / maat; let p3 = (c + 2.0) / maat; let p12 = (c + w2 / w12) / maat;
  let m = textureSampleLevel(oud, lin, p12, 0.0);
  var som = naar(m.rgb * t.belicht) * (w12.x * w12.y); var gew = w12.x * w12.y;
  som += naar(textureSampleLevel(oud, lin, vec2f(p12.x, p0.y), 0.0).rgb * t.belicht) * (w12.x * w0.y); gew += w12.x * w0.y;
  som += naar(textureSampleLevel(oud, lin, vec2f(p0.x, p12.y), 0.0).rgb * t.belicht) * (w0.x * w12.y); gew += w0.x * w12.y;
  som += naar(textureSampleLevel(oud, lin, vec2f(p3.x, p12.y), 0.0).rgb * t.belicht) * (w3.x * w12.y); gew += w3.x * w12.y;
  som += naar(textureSampleLevel(oud, lin, vec2f(p12.x, p3.y), 0.0).rgb * t.belicht) * (w12.x * w3.y); gew += w12.x * w3.y;
  return vec4f(som / gew, textureLoad(oud, clamp(vec2i(p), vec2i(0), vec2i(maat) - 1), 0).a);
}
@fragment fn fs(@builtin(position) p: vec4f) -> @location(0) vec4f {
  let uv = p.xy / t.maatUit; let q = uv * t.maatIn; let i = floor(q + t.schuif); let schaal = t.maatUit / t.maatIn; let eind = vec2i(t.maatIn) - 1;
  var som = vec3f(0.0); var gew = 0.0; var m1 = vec3f(0.0); var m2 = vec3f(0.0); var dichtst = -1.0; var waar = vec2i(0);
  for (var y = -1; y <= 1; y++) { for (var x = -1; x <= 1; x++) {
    let c = clamp(vec2i(i) + vec2i(x, y), vec2i(0), eind);
    let kleur = textureLoad(nu, c, 0);
    let k = naar(kleur.rgb * select(1.0, 1.0 - kleur.a, t.contact.x > 0.0));
    let d = (vec2f(c) + 0.5 - t.schuif - q) * schaal; let w = exp(-1.9 * dot(d, d));
    som += k * w; gew += w; m1 += k; m2 += k * k;
    let z = textureLoad(diepte, c, 0);
    if (z > dichtst) { dichtst = z; waar = c; }
  } }
  let vers = som / max(gew, 1e-6);
  // waar was dit punt in het vorige beeld? De diepte van de voorste buur, zodat randen meebewegen met wat ervoor staat.
  let pu = (vec2f(waar) + 0.5 - t.schuif) / t.maatIn;
  let v = t.vorige * vec4f(pu.x * 2.0 - 1.0, 1.0 - pu.y * 2.0, dichtst, 1.0);
  let was = uv + vec2f(v.x / v.w * 0.5 + 0.5, 0.5 - v.y / v.w * 0.5) - pu;
  if (t.leeg > 0.5 || any(was < vec2f(0.0)) || any(was > vec2f(1.0)) || v.w <= 0.0) { return vec4f(terug(vers), min(gew, 1.0) * 0.5); }
  // Regen beweegt alleen op straat, tot 14 m ver (KRINGEN). Alleen daar telt het verleden kort mee. De rest staat stil en stapelt door, ook al wordt er
  // elk beeld opnieuw getekend: een dunne draad heeft honderden beelden nodig, anders valt hij in stukjes uiteen.
  var hoogstens = t.hoogstens; var grens = t.grens;
  // Bladeren en gras waaien, en smeren uit als ze even lang meetellen als een muur. Ze zijn aan hun groen te herkennen: een eigen laag ervoor kost
  // geheugen. Groen houtwerk telt daardoor ook korter mee; dat is niet te zien.
  if (t.kort.z > 0.0) { hoogstens = min(hoogstens, mix(t.kort.z, 12.0, smoothstep(0.06, 0.15, m1.z / max(m1.x, 1e-4)))); }
  if (t.kort.y > 0.0 && dichtst <= 0.0) { hoogstens = min(hoogstens, t.kort.y); }        // niet bijknippen: een draad dunner dan een beeldpunt telt hier als lucht, en viel dan in stukjes uiteen
  if (t.kort.x > 0.0 && dichtst > 0.0) {
    let c = vec4f(pu.x * 2.0 - 1.0, 1.0 - pu.y * 2.0, dichtst, 1.0); let w = dot(t.diep, c); let ver = smoothstep(8.0, 14.0, 1.0 / max(w, 1e-6));
    if (dot(t.hoogte, c) < 0.3 * w && ver < 1.0) { hoogstens = min(hoogstens, mix(t.kort.x, 400.0, ver)); if (grens == 0.0) { grens = 1.15 + 8.0 * ver; } }
  }
  var h = vec4f(0.0); var mee = 0.0;
  if (dichtst <= 0.0 && any(t.wind != vec4f(0.0))) {
    // De wolken drijven: haal hun verleden waar ze toen hingen, anders vegen hun randen uit. Past dat niet bij wat hier nu te zien is, dan zit er iets voor
    // dat stilstaat (een draad dunner dan een beeldpunt, de zonneschijf), en telt het verleden van deze plek zelf. Dat vloeit over: een wolk die van vorm
    // verandert past nooit precies, en met een harde grens kwamen er scherfjes in zijn rand. En het telt dan
    // korter mee, anders blijft er een vlek van de oude vorm hangen.
    let c = vec4f(pu.x * 2.0 - 1.0, 1.0 - pu.y * 2.0, 0.0, 1.0); let l = v + t.wind * max(dot(t.hoogte, c), 0.0); let toen = uv + vec2f(l.x / l.w * 0.5 + 0.5, 0.5 - l.y / l.w * 0.5) - pu;
    if (l.w > 0.0 && all(toen > vec2f(0.0)) && all(toen < vec2f(1.0))) {
      h = oudBeeld(toen); let gem = m1 / 9.0; let spr = sqrt(max(m2 / 9.0 - gem * gem, vec3f(0.0))) * 1.5 + 0.004; let af = abs(h.rgb - gem) - spr; mee = 1.0 - smoothstep(0.01, 0.05, max(af.x, max(af.y, af.z)));
      // Een ster drijft niet mee met de wolken: met hun verleden zou hij uitvegen tot een streepje. Hij is te herkennen aan een sprong tussen buren die een wolk 's nachts niet heeft.
      if (t.kort.w > 0.0) { mee *= 1.0 - smoothstep(0.015, 0.05, sqrt(max(m2.x / 9.0 - gem.x * gem.x, 0.0)) / max(gem.x, 1e-4)); }
    }
  }
  if (mee < 1.0) { h = mix(oudBeeld(was), h, mee); if (dichtst <= 0.0 && any(t.wind != vec4f(0.0))) { hoogstens = min(hoogstens, mix(10.0, 32.0, mee)); } }
  var k = h.rgb; var tel = min(h.a, hoogstens);
  if (grens > 0.0) {
    let gem = m1 / 9.0; let spr = sqrt(max(m2 / 9.0 - gem * gem, vec3f(0.0))) * grens + 0.0015;
    let af = k - gem; let r = abs(af / spr); let verst = max(r.x, max(r.y, r.z));
    if (verst > 1.0) { k = gem + af / verst; tel *= mix(1.0, 0.55, clamp(verst - 1.0, 0.0, 1.0)); }
  }
  let a = gew / (tel + gew);
  return vec4f(terug(mix(k, vers, a)), tel + gew);
}
`;

// Plaatselijke belichting. Onder de perronkap is het vijftig keer zo donker als ernaast in de zon; één belichting voor het hele beeld laat
// dan of de kap zwart, of het spoor wit. Het oog past zich per plek aan, en dit ook: eerst op een achtste van het beeld hoe licht het ergens
// is, los van de tekening van steen en voeg. Een gidsfilter volgt daarbij de scherpe randen (kap tegen lucht, deur tegen hal), zodat er geen
// kringen om donkere dingen komen. EIND haalt daarmee schaduw op en tempert fel licht. "meet" geeft het gemiddelde voor de belichting als geheel.
const MIDDEN = Math.log2(0.18).toFixed(4);       // middengrijs
export const GIDS_DEEL = 16;
export const GIDS = /* wgsl */`
@group(0) @binding(0) var bron: texture_2d<f32>;
@group(0) @binding(1) var klem: sampler;
@group(0) @binding(2) var uit: texture_storage_2d<rgba16float, write>;
@compute @workgroup_size(8, 8) fn klein(@builtin(global_invocation_id) q: vec3u) {
  let maat = vec2f(textureDimensions(bron)); var s = vec2f(0.0);
  for (var y = 0; y < 4; y++) { for (var x = 0; x < 4; x++) {
    let c = textureSampleLevel(bron, klem, (vec2f(q.xy) + (vec2f(f32(x), f32(y)) + 0.5) / 4.0) * ${GIDS_DEEL}.0 / maat, 0.0).rgb;
    let l = clamp(log2(max(dot(c, vec3f(0.2126, 0.7152, 0.0722)), 1e-6)) - ${MIDDEN}, -9.0, 9.0); s += vec2f(l, l * l);
  } }
  textureStore(uit, q.xy, vec4f(s / 16.0, 0.0, 1.0));
}
fn vaag(p: vec2f) -> vec2f {
  let maat = vec2f(textureDimensions(bron)); let stap = max(1.0, maat.y / 64.0); var s = vec2f(0.0); var g = 0.0;
  for (var y = -3; y <= 3; y++) { for (var x = -3; x <= 3; x++) {
    let d = vec2f(f32(x), f32(y)); let w = exp(-0.16 * dot(d, d)); s += textureSampleLevel(bron, klem, (p + d * stap) / maat, 0.0).rg * w; g += w;
  } }
  return s / g;
}
@compute @workgroup_size(8, 8) fn volg(@builtin(global_invocation_id) q: vec3u) { let m = vaag(vec2f(q.xy) + 0.5); let v = max(m.y - m.x * m.x, 0.0); let a = v / (v + 0.8); textureStore(uit, q.xy, vec4f(a, m.x * (1.0 - a), 0.0, 1.0)); }
@compute @workgroup_size(8, 8) fn zacht(@builtin(global_invocation_id) q: vec3u) { textureStore(uit, q.xy, vec4f(vaag(vec2f(q.xy) + 0.5), 0.0, 1.0)); }
`;
// Neem met de lichtmeting een klein dieptebeeld mee naar de CPU. De
// spiegelcamera's kunnen daarmee glas achter dichte muren overslaan.
export const PEIL = [48, 32];
export const MEET = STAPEL_MAAT + /* wgsl */`
@group(0) @binding(0) var bron: texture_2d<f32>;
@group(0) @binding(1) var<storage, read_write> uit: array<f32>;
@group(0) @binding(2) var diepte: texture_depth_2d;
@group(0) @binding(3) var<uniform> t: Stapel;
@compute @workgroup_size(8, 8) fn meet(@builtin(global_invocation_id) id: vec3u) {
  let uv = (vec2f(id.xy) + 0.5) / vec2f(${PEIL.join(', ')});
  uit[1u + id.y * ${PEIL[0]}u + id.x] = textureLoad(diepte, vec2i(uv * t.maatIn), 0);
  if (any(id.xy != vec2u(0u))) { return; }
  let maat = vec2i(textureDimensions(bron)); var s = 0.0; var g = 0.0;
  for (var y = 1; y < maat.y; y += 3) { for (var x = 1; x < maat.x; x += 3) {
    let d = (vec2f(f32(x), f32(y)) + 0.5) / vec2f(maat) - vec2f(0.5, 0.54); let w = exp(-7.0 * dot(d, d));
    s += clamp(textureLoad(bron, vec2i(x, y), 0).r, -7.0, 4.0) * w; g += w;
  } }
  uit[0] = s / max(g, 1e-6);
}
`;

// AgX zoals in de renders: de kromme van Blender 5.3, gemeten in kijker.js.
const rijen = (r) => Float64Array.of(...r[0], 0, ...r[1], 0, ...r[2], 0, 0, 0, 0, 1);
const m3 = (m) => `mat3x3f(${[0, 1, 2].map((k) => v3([m[k * 4], m[k * 4 + 1], m[k * 4 + 2]])).join(', ')})`;
const HEEN = keer(rijen([[0.856627153315983, 0.137318972929847, 0.11189821299995], [0.0951212405381588, 0.761241990602591, 0.0767994186031903], [0.0482516061458583, 0.101439036467562, 0.811302368396859]]), rijen([[0.6274, 0.0691, 0.0164], [0.3293, 0.9195, 0.088], [0.0433, 0.0113, 0.8956]]));
const WEER = rijen([[1.1271005818144368, -0.1413297634984383, -0.14132976349843826], [-0.11060664309660323, 1.157823702216272, -0.11060664309660294], [-0.016493938717834573, -0.016493938717834257, 1.2519364065950405]]);
const NAAR_SRGB = rijen([[1.6605, -0.1246, -0.0182], [-0.5876, 1.1329, -0.1006], [-0.0728, -0.0083, 1.1187]]);
const KROMME = [-483.66, 1951.6, -3170.2, 2647.9, -1211.2, 302.1, -37.382, 1.9144, -0.022679];
const EIND_GEGEVENS = /* wgsl */`
struct Eind { maat: vec2f, scherpte: f32, nr: f32, schaduw: vec2f, licht: vec2f,         // schaduw en licht: deel dat eraf gaat, en hoogstens zoveel stops
  vorige: mat4x4f, maatIn: vec2f, sluiter: f32, langst: f32 };                           // sluiter: zoveel beelden lang staat hij open. langst: de langste veeg
@group(0) @binding(0) var<uniform> e: Eind;
`;

// Motion blur. Zolang de sluiter van een camera openstaat schuift het beeld door, en dichtbij harder dan ver weg. EIND rekent per beeldpunt uit waar het
// in het vorige beeld stond, en middelt langs dat stuk. Wat vlak voor de camera langs schiet, waait ook uit over wat erachter staat. Om dat te zien
// aankomen staat hier per vak van het scherm hoe dichtbij het dichtste punt is, in dat vak en de acht eromheen. Een vak is half zo hoog als de langste
// veeg lang is, dus verder dan het vak ernaast komt een veeg niet.
export const VAKKEN = 40;                        // over de hoogte van het scherm
export const DICHTST = EIND_GEGEVENS + /* wgsl */`
@group(0) @binding(1) var diepte: texture_depth_2d;
@group(0) @binding(2) var uit: texture_storage_2d<r32float, write>;
@compute @workgroup_size(8, 8) fn cs(@builtin(global_invocation_id) id: vec3u) {
  let n = textureDimensions(uit); if (any(id.xy >= n)) { return; }
  let vak = e.maatIn / vec2f(n); var z = 0.0;
  // 16 x 16 keer lezen, en elke rij verspringt: zo valt een smalle paal er niet tussendoor
  for (var y = 0.5; y < 16.0; y += 1.0) { for (var x = fract(y * 0.618); x < 16.0; x += 1.0) {
    let p = vec2i((vec2f(id.xy) - 1.0 + vec2f(x, y) * 3.0 / 16.0) * vak);
    z = max(z, textureLoad(diepte, clamp(p, vec2i(0), vec2i(e.maatIn) - 1), 0));
  } }
  textureStore(uit, id.xy, vec4f(z));
}
`;

export const EIND = VLAK + EIND_GEGEVENS + /* wgsl */`
@group(0) @binding(1) var beeld: texture_2d<f32>;
@group(0) @binding(2) var gids: texture_2d<f32>;
@group(0) @binding(3) var klem: sampler;
@group(0) @binding(4) var diepte: texture_depth_2d;
@group(0) @binding(5) var dichtst: texture_2d<f32>;
fn agx(c0: vec3f) -> vec3f {
  let x = clamp((log2(max(${m3(HEEN)} * c0, vec3f(1e-10))) + 12.47393) / 16.499999, vec3f(0.0), vec3f(1.0));
  let y = clamp(${KROMME.slice(1).reduce((t, k) => `(${t} * x + ${k})`, `vec3f(${KROMME[0]})`)}, vec3f(0.0), vec3f(1.0));
  return clamp(${m3(NAAR_SRGB)} * pow(max(${m3(WEER)} * y, vec3f(0.0)), vec3f(2.2)), vec3f(0.0), vec3f(1.0));
}
fn lees(p: vec2i) -> vec3f { return textureLoad(beeld, clamp(p, vec2i(0), vec2i(e.maat) - 1), 0).rgb; }
fn klein(c: vec3f) -> vec3f { return c / (1.0 + max(c.r, max(c.g, c.b))); }
fn groot(k: vec3f) -> vec3f { return k / max(1.0 - max(k.r, max(k.g, k.b)), 1.0 / 4096.0); }
fn diep(p: vec2f) -> f32 { return textureLoad(diepte, clamp(vec2i(p / e.maat * e.maatIn), vec2i(0), vec2i(e.maatIn) - 1), 0); }
// Zoveel beeldpunten schuift iets op deze plek en op deze diepte door zolang de sluiter openstaat.
fn weg(p: vec2f, z: f32) -> vec2f {
  let u = p / e.maat; let v = e.vorige * vec4f(u.x * 2.0 - 1.0, 1.0 - u.y * 2.0, z, 1.0);
  if (v.w <= 0.0) { return vec2f(0.0); }
  return (u - vec2f(v.x / v.w * 0.5 + 0.5, 0.5 - v.y / v.w * 0.5)) * e.maat * e.sluiter;
}
// Het punt zelf (diepte z, weg v) en het dichtste punt in de buurt: zoveel verder of een andere kant op gaat dat, per stap in de diepte. Wat ertussenin
// staat, gaat zo goed als recht ertussenin.
struct Punt { z: f32, v: vec2f, per: vec2f };
// Hoe zeker schiet wat op plek s staat voor dit punt langs (x), en hoe lang is zijn veeg (y)?
fn langs(s: vec2f, a: Punt) -> vec2f {
  let d = a.per * max(diep(s) - a.z, 0.0); let l = length(a.v + d);
  return vec2f(smoothstep(0.15, 0.4, length(d) / max(max(l, length(a.v)), 1.0)), min(l, e.langst));
}
fn keren(l: f32) -> f32 { return clamp(ceil(l * 0.5), 3.0, 12.0); }        // om de twee beeldpunten: ertussen middelt het lezen zelf
fn lees2(p: vec2f) -> vec3f { return klein(textureSampleLevel(beeld, klem, p / e.maat, 0.0).rgb); }
@fragment fn fs(@builtin(position) p: vec4f) -> @location(0) vec4f {
  let q = vec2i(p.xy);
  let hierNu = lees(q); var c = hierNu; var licht = hierNu;
  var a: Punt; var l0 = 0.0; var v1 = vec2f(0.0); var l1 = 0.0; var anders = false;        // 0: dit punt, 1: het dichtste in de buurt
  if (e.sluiter > 0.0) {
    let z1 = textureLoad(dichtst, vec2i(p.xy / e.maat * vec2f(textureDimensions(dichtst))), 0).r;
    a.z = diep(p.xy); a.v = weg(p.xy, a.z); v1 = weg(p.xy, z1); a.per = (v1 - a.v) / max(z1 - a.z, 1e-9);
    l0 = min(length(a.v), e.langst); l1 = min(length(v1), e.langst); anders = z1 > a.z && length(v1 - a.v) > 0.2 * max(l0, l1);
  }
  if (e.scherpte > 0.0 && l0 < 3.0) {
    // licht verscherpen, begrensd door de buren: geen randjes
    let m = klein(c); let n = klein(lees(q + vec2i(0, -1))); let z = klein(lees(q + vec2i(0, 1))); let o = klein(lees(q + vec2i(1, 0))); let w = klein(lees(q + vec2i(-1, 0)));
    let laag = min(m, min(min(n, z), min(o, w))); let hoog = max(m, max(max(n, z), max(o, w)));
    let k = clamp(m + (m - (n + z + o + w) * 0.25) * e.scherpte, laag, hoog);
    c = groot(k);
  }
  if (max(l0, l1) > 1.0) {
    let ruis = fract(52.9829189 * fract(dot(p.xy + 5.588238 * e.nr, vec2f(0.06711056, 0.00583715)))) - 0.5;        // alleen bij grote stappen
    if (l0 > 1.0) {
      // langs de eigen weg. Wat daar toevallig voor staat, telt niet mee
      let n = keren(l0); let stap = normalize(a.v) * (l0 / n); var s = p.xy + stap * (0.5 + ruis * clamp(l0 / n - 2.0, 0.0, 1.0) - n * 0.5);
      var som = vec3f(0.0); var gew = 0.0;
      for (var k = 0.0; k < n; k += 1.0) { var w = 1.0; if (anders) { w -= langs(s, a).x; } som += lees2(s) * w; gew += w; s += stap; }
      if (gew > 0.0) { let veeg = groot(som / gew); let deel = smoothstep(1.0, 3.0, l0); c = mix(c, veeg, deel); licht = mix(licht, veeg, deel); }
    }
    if (anders && l1 > 1.0) {
      // en wat er voor langs schiet: dat dekt dit punt een deel van de tijd af
      let n = keren(l1); let stap = normalize(v1) * (l1 / n); let begin = 0.5 + ruis * clamp(l1 / n - 2.0, 0.0, 1.0) - n * 0.5;
      var som = vec3f(0.0); var gew = 0.0;
      for (var k = 0.0; k < n; k += 1.0) {
        let s = stap * (k + begin); let b = langs(p.xy + s, a); let w = b.x * clamp(b.y * 0.5 - length(s) + 1.0, 0.0, 1.0);
        if (w > 0.0) { som += lees2(p.xy + s) * w; gew += w; }
      }
      if (gew > 0.0) { let veeg = som / gew; c = groot(mix(klein(c), veeg, gew / n)); licht = groot(mix(klein(licht), veeg, gew / n)); }
    }
  }
  let ab = textureSampleLevel(gids, klem, p.xy / (vec2f(textureDimensions(gids)) * ${GIDS_DEEL}.0), 0.0).rg;
  let hier = ab.x * clamp(log2(max(dot(licht, vec3f(0.2126, 0.7152, 0.0722)), 1e-6)) - ${MIDDEN}, -9.0, 9.0) + ab.y;
  let bij = select(-e.licht.y * (1.0 - exp(-hier * e.licht.x / e.licht.y)), e.schaduw.y * (1.0 - exp(hier * e.schaduw.x / e.schaduw.y)), hier < 0.0);
  let l = agx(c * exp2(bij));
  let s = select(1.055 * pow(l, vec3f(1.0 / 2.4)) - 0.055, l * 12.92, l <= vec3f(0.0031308));
  let r = fract(52.9829189 * fract(dot(p.xy, vec2f(0.06711056, 0.00583715)))) - 0.5;
  return vec4f(s + r / 255.0, 1.0);
}
`;

/** De tabel voor glans op een ruw vlak (aandeel dat de ondergrond kleurt, en het randdeel): 16 x 16, over ruwheid en kijkhoek. */
export function dfgTabel(n = 16, monsters = 512) {
  const uit = new Float32Array(n * n * 2);
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const nv = Math.max(1e-3, (y + 0.5) / n), r = (x + 0.5) / n, a = Math.max(1e-3, r * r), a2 = a * a, V = [Math.sqrt(1 - nv * nv), 0, nv];
    let A = 0, B = 0;
    for (let i = 0; i < monsters; i++) {
      let h = i, q = 0;
      for (let k = 0.5; h; h >>= 1, k /= 2) if (h & 1) q += k;
      const u = (i + 0.5) / monsters, ct = Math.sqrt((1 - u) / (1 + (a2 - 1) * u)), st = Math.sqrt(1 - ct * ct), phi = 2 * Math.PI * q;
      const H = [st * Math.cos(phi), st * Math.sin(phi), ct], vh = Math.max(0, V[0] * H[0] + V[2] * H[2]), nl = 2 * vh * H[2] - V[2];
      if (nl <= 0) continue;
      const vis = 0.5 / (nl * Math.sqrt(a2 + (1 - a2) * nv * nv) + nv * Math.sqrt(a2 + (1 - a2) * nl * nl)), g = (vis * 4 * nl * vh) / Math.max(1e-6, ct), f = (1 - vh) ** 5;
      A += (1 - f) * g; B += f * g;
    }
    uit[(y * n + x) * 2] = A / monsters; uit[(y * n + x) * 2 + 1] = B / monsters;
  }
  return uit;
}
