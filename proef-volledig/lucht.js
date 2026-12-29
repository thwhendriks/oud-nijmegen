// De lucht: dampkring, wolken en het licht dat daaruit komt. Alles volgt uit de stand van de zon en het weer (weer.js).
//
// De dampkring komt uit webgpu-sky-atmosphere (MIT, de methode van Hillaire, 2020): een kleine tabel met de kleur van de lucht per richting. De
// wolken worden met stralen door een laag met echte dikte gerekend. Dat is te zwaar om elk beeld te doen, dus het gebeurt vooraf in een koepelbeeld,
// een paar rijen per beeld. In de koepel staat geen kleur, maar hoeveel zon en hoeveel hemellicht elke plek vangt: zakt de zon, dan kleuren
// de wolken meteen mee, ook als de koepel nog niet opnieuw is gerekend.
import { SkyAtmosphereLutRenderer, makeEarthAtmosphere } from './lib/webgpu-sky-atmosphere.module.min.js?v=my99tw9q';
import { BEELD, KANT, KUBUS, MISTWEG, RASTER_LEES, RONDOM_UV, VERTE, VLAK, halMaten } from './shaders.js?v=my99tw9q';
import { zonderOverrides } from './vast.js?v=my99tw9q';
import { WIND, dampkring, doorDampkring, onderDek, schijf, stand, wind } from './weer.js?v=my99tw9q';

// zon: hoogste waarde in de koepel. voet en dik: onderkant en dikte van gewone wolken (km); midden: op dat deel van hun dikte verschuiven ze.
export const KOEPEL = { zon: 8, voet: 1.3, dik: 1.3, midden: 6 / 13 };
/** Hoe hoog hangen wolken met hun onderkant op `voet` km, en hoe groot zijn ze (maat, 1 = gewoon)? Een lage wolk is ook kleiner, maar niet zoveel als hij
 *  lager hangt: van de grond af lijkt hij dus groter. En een kleine wolk groeit en lost sneller op (klim, zie WIND). Keuzes op het oog (C). */
export function wolkMaat(voet) { const maat = (voet / KOEPEL.voet) ** 0.75; return { voet, maat, klim: WIND.klim / maat ** 2.5, midden: voet + KOEPEL.dik * maat * KOEPEL.midden }; }
const HOOG = 0.1, R0 = 6360, MATEN = 48;                      // de tabel geldt voor wie op HOOG km staat

/** De lucht zonder zon: straling tegen de zon buiten de dampkring. kleur: wat het station verlicht, samen 0,22 lux op de grond. Dat is volle maan; lichter, en de
 *  lantaarns vallen weg. weg: dat deel gaat recht boven je van de zichtbare lucht af, zodat de sterren ertegen afsteken. Aan de horizon blijft hij gelijk: daar kijk je
 *  door meer lucht heen. Onder een gesloten wolkendek gaat er niets af, anders valt het station weg tegen de lucht. Keuze op het oog (C). */
export const NACHT = { kleur: [7.2e-7, 11.4e-7, 21.6e-7], weg: 0.66 };

const GEGEVENS = /* wgsl */`
struct Lucht {
  zon: vec4f,          // richting; w: hoe ver de zonneschijf boven de horizon uitkomt
  zonKleur: vec4f,     // op de grond, zonder wolken; w: welk deel door de wolken komt
  zonWolk: vec4f,      // ter hoogte van de wolken; w: overvloeien tussen de koepels
  hemel: vec4f,        // gemiddelde straling van de hemel, voor de wolken; w: sterkte van de zon buiten de dampkring
  weer: vec4f,         // dek, dikte, sluier, mist
  tijd: vec4f,         // verschuiving door de wind (in wolkenmaat, x en z). Voor de koepel: rij en zaad; voor het scherm: de verschuiving in km
  nacht: vec4f,        // straling van de nachtlucht
  schuif: vec4f,       // zoveel wind (km, x en z) is er bij gekomen sinds elke koepel werd gerekend: eerst de oude, dan de nieuwe
  vorm: vec4f,         // x: zover is de lucht in de wolken gestegen (in wolkenmaat): zo veranderen ze van vorm; onderkant en midden (km); maat, zie wolkMaat
  donker: vec4f,       // zoveel donkerder is de zichtbare nachtlucht recht boven je; alleen voor het scherm
};
const PI = 3.14159265;
fn schil(d: vec3f, h: f32) -> f32 { let b = 6360.0 * d.y; return -b + sqrt(b * b + h * (2.0 * 6360.0 + h)); }        // afstand (km) tot hoogte h
fn hg(c: f32, g: f32) -> f32 { let k = 1.0 + g * g - 2.0 * g * c; return (1.0 - g * g) / (4.0 * PI * k * sqrt(k)); }
`;
// Ruis in drie richtingen die naadloos herhaalt: rood is bolle wolkenvorm, groen is rafel, blauw is een grof veld.
const RUIS3 = /* wgsl */`
@group(0) @binding(0) var uit: texture_storage_3d<rgba16float, write>;
fn lot3(p: vec3i, n: i32) -> vec3f {
  let q = vec3u((p % n + n) % n);
  var h = q * vec3u(1597334677u, 3812015801u, 2798796415u); let k = h.x ^ h.y ^ h.z;
  h = vec3u(k, k * 1664525u + 1013904223u, k * 22695477u + 12345u); h ^= h >> vec3u(15u); h *= 2246822519u; h ^= h >> vec3u(13u);
  return vec3f(h & vec3u(0xffffffu)) / 16777215.0;
}
fn cellen(p: vec3f, n: i32) -> f32 {
  let q = p * f32(n); let i = vec3i(floor(q)); let f = fract(q); var m = 1.0;
  for (var x = -1; x <= 1; x++) { for (var y = -1; y <= 1; y++) { for (var z = -1; z <= 1; z++) { let o = vec3i(x, y, z); let r = vec3f(o) + lot3(i + o, n) - f; m = min(m, dot(r, r)); } } }
  return 1.0 - sqrt(m);
}
fn helling(p: vec3f, n: i32) -> f32 {
  let q = p * f32(n); let i = vec3i(floor(q)); let f = fract(q); let u = f * f * f * (f * (f * 6.0 - 15.0) + 10.0); var som = 0.0;
  for (var k = 0; k < 8; k++) { let o = vec3i(k & 1, (k >> 1) & 1, k >> 2); let w = mix(1.0 - u, u, vec3f(o)); som += w.x * w.y * w.z * dot(normalize(lot3(i + o, n) * 2.0 - 1.0), f - vec3f(o)); }
  return som;
}
@compute @workgroup_size(4, 4, 4) fn cs(@builtin(global_invocation_id) id: vec3u) {
  let p = (vec3f(id) + 0.5) / vec3f(textureDimensions(uit));
  let golf = helling(p, 4) + 0.5 * helling(p, 8) + 0.25 * helling(p, 16);
  let bol = cellen(p, 4) * 0.6 + cellen(p, 8) * 0.28 + cellen(p, 16) * 0.12;
  let vorm = clamp((golf * 0.9 + 0.55) * 0.45 + bol * 0.6, 0.0, 1.0);
  textureStore(uit, id, vec4f(vorm, cellen(p, 8) * 0.6 + cellen(p, 16) * 0.4, clamp(helling(p, 3) * 0.9 + helling(p, 6) * 0.45 + 0.5, 0.0, 1.0), 1.0));
}
`;

const WOLKEN = GEGEVENS + /* wgsl */`
@group(0) @binding(0) var<uniform> l: Lucht;
@group(0) @binding(1) var ruis: texture_3d<f32>;
@group(0) @binding(2) var rond: sampler;
@group(0) @binding(3) var uit: texture_storage_2d<rgba8unorm, write>;
// Alles hier is in wolkenmaat: km gedeeld door l.vorm.w. Zo is een lage, kleine wolk dezelfde som als een gewone, alleen dichterbij.
fn laag(p: vec3f) -> f32 { return (p.y + dot(p.xz, p.xz) * l.vorm.w / ${2 * R0}.0 - l.vorm.y / l.vorm.w) / ${KOEPEL.dik}; }        // 0: onderkant, 1: bovenkant
fn dicht(p0: vec3f, fijn: bool) -> f32 {
  let h = laag(p0);
  if (h <= 0.0 || h >= 1.0) { return 0.0; }
  let p = p0 + vec3f(l.tijd.x, 0.0, l.tijd.y); let dek = l.weer.x;
  let veld = textureSampleLevel(ruis, rond, vec3f(p.x, 7.3 + l.vorm.x, p.z) / 34.0, 0.0).b;
  // hoeveel wolk er boven deze plek is, en hoe hoog die reikt
  let hier = clamp(dek * 1.25 - 0.18 + (veld - 0.5) * 1.5 * (1.0 - dek * dek), 0.0, 1.0);
  if (hier <= 0.0) { return 0.0; }
  let reikt = mix(0.22, 1.0, clamp(hier * (0.45 + 0.75 * l.weer.y), 0.0, 1.0));
  let vorm = smoothstep(0.0, 0.09, h) * (1.0 - smoothstep(reikt * 0.55, reikt, h));
  let s = textureSampleLevel(ruis, rond, (p - vec3f(0.0, l.vorm.x, 0.0)) / vec3f(5.6, 4.2, 5.6), 0.0).r;
  var v = clamp((s * vorm - (1.0 - hier) * 0.78) / max(1.0 - (1.0 - hier) * 0.78, 0.05), 0.0, 1.0);
  v = max(v, smoothstep(0.75, 1.0, hier) * vorm * mix(0.04, 0.6, smoothstep(0.35, 0.8, s)));    // gesloten dek
  if (fijn && v > 0.0) { let r = textureSampleLevel(ruis, rond, (p - vec3f(0.0, l.vorm.x * 1.5, 0.0)) / 1.15 + 0.31, 0.0).g; v = clamp(v - (1.0 - v) * r * 0.62 * mix(0.55, 1.0, h), 0.0, 1.0); }
  return smoothstep(0.0, 0.42, v);
}
@compute @workgroup_size(8, 8) fn cs(@builtin(global_invocation_id) g: vec3u) {
  let maat = vec2f(textureDimensions(uit)); let id = g.xy + vec2u(0u, u32(l.tijd.z));
  if (id.y >= u32(maat.y)) { return; }
  let uv = (vec2f(id) + 0.5) / maat; let a = (uv.x - 0.5) * 2.0 * PI;
  let el = uv.y * uv.y * PI * 0.5;                    // laag boven de horizon staan de rijen dichter op elkaar
  let d = vec3f(sin(a) * cos(el), sin(el), -cos(a) * cos(el));
  let t0 = schil(d, l.vorm.y) / l.vorm.w; let t1 = min(schil(d, l.vorm.y + ${KOEPEL.dik} * l.vorm.w) / l.vorm.w, t0 + 14.0);
  let sigma = mix(8.0, 26.0, l.weer.y); let c = dot(d, l.zon.xyz);
  let stappen = 88; var over = 1.0; var tau = 0.0; var tel = 0; var zon = 0.0; var hem = 0.0;
  // Vier punten naast elkaar beginnen elk op een ander kwart van een stap. Het scherm telt ze bij elkaar op (zacht), en dan is er van de stappen niets
  // te zien. Met ruis per punt stond er van dichtbij een weefpatroon in de wolken.
  let begin = fract((f32((id.x & 1u) * 2u + (id.y & 1u) * 3u - (id.x & id.y & 1u) * 4u) + 0.5) / 4.0 + l.tijd.w);
  if (l.weer.x > 0.01 && t0 * l.vorm.w < 90.0) {
    let ds = (t1 - t0) / f32(stappen);
    for (var i = 0; i < stappen; i++) {
      let p = d * (t0 + (f32(i) + begin) * ds); let v = dicht(p, true);
      if (v <= 0.0) { continue; }
      // hoeveel wolk er tussen hier en de zon zit verandert langzaam: om de andere stap is genoeg
      if (tel % 2 == 0) { tau = 0.0; var van = 0.0; for (var j = 0; j < 5; j++) { let naar = 0.05 * pow(2.1, f32(j)); tau += dicht(p + l.zon.xyz * (van + naar) * 0.5, j < 2) * (naar - van) * sigma; van = naar; } }
      tel++;
      // meervoudige verstrooiing, bij benadering: elke orde zwakker, minder gedempt en minder gericht
      var licht = 0.0; var f = 1.0;
      for (var k = 0; k < 4; k++) { licht += f * exp(-tau * f) * mix(hg(c, 0.78 * f), hg(c, -0.22 * f), 0.32); f *= 0.52; }
      let h = clamp(laag(p), 0.0, 1.0); let weg = 1.0 - exp(-v * sigma * ds);
      zon += over * weg * licht * (1.0 - exp(-(tau + 0.35) * 3.0)); hem += over * weg * mix(0.5, 1.0, h) * mix(1.0, 0.45, clamp(v * l.weer.x, 0.0, 1.0));
      over *= 1.0 - weg;
      if (over < 0.01) { over = 0.0; break; }
    }
  }
  // ver weg lossen wolken op in de lucht ervoor
  let ver = exp(-max(t0 * l.vorm.w - 6.0, 0.0) / 34.0);
  // acht bits per kleur geeft trapjes in een zacht verloop; een beetje ruis van een halve stap maakt ze onzichtbaar
  let korrel = (fract(52.9829189 * fract(dot(vec2f(id) + 5.7, vec2f(0.06711056, 0.00583715))) + l.tijd.w * 7.0) - 0.5) / 255.0;
  textureStore(uit, id, vec4f(sqrt(clamp(zon * ver / ${KOEPEL.zon.toFixed(1)}, 0.0, 1.0)) + korrel, hem * ver + korrel, 1.0 - (1.0 - over) * ver + korrel, 1.0));
}
`;

export const KLEUR = GEGEVENS + /* wgsl */`
@group(1) @binding(0) var<uniform> l: Lucht;
@group(1) @binding(1) var tabel: texture_2d<f32>;
@group(1) @binding(2) var lin: sampler;
@group(1) @binding(3) var koepel0: texture_2d<f32>;
@group(1) @binding(4) var koepel1: texture_2d<f32>;
@group(1) @binding(5) var ruis: texture_3d<f32>;
@group(1) @binding(6) var rond: sampler;
fn dampkring(d: vec3f) -> vec3f {
  let r = ${(R0 + HOOG).toFixed(2)}; let g = acos(sqrt(r * r - ${R0 * R0}.0) / r); let z = PI - g; let maat = vec2f(textureDimensions(tabel));
  let hoek = min(acos(clamp(d.y, -1.0, 1.0)), z - 1e-4);              // nooit onder de horizon: daar ligt het land
  var a = -atan2(d.x, d.z); a = select(a, a + 2.0 * PI, a < 0.0) / (2.0 * PI);
  let u = vec2f(a, 0.5 * (1.0 - sqrt(1.0 - hoek / z)));
  return textureSampleLevel(tabel, lin, (u + 0.5 / maat) * (maat / (maat + 1.0)), 0.0).rgb * l.hemel.w + l.nacht.rgb;
}
fn opKoepel(p: vec3f) -> vec2f { let d = normalize(p); return vec2f(atan2(d.x, -d.z) / (2.0 * PI) + 0.5, sqrt(asin(clamp(d.y, 0.0, 1.0)) / (PI * 0.5))); }
// Een koepel is al even geleden gerekend. Wat daar toen boven een plek hing, is intussen met de wind verder: zoek dus op waar het toen was. Zo drijven de
// wolken elk beeld precies mee, en vloeit alleen het verschil in vorm over van de ene koepel in de andere.
fn wolk(d: vec3f) -> vec4f {
  let p = d * schil(d, l.vorm.z);
  return mix(textureSampleLevel(koepel0, lin, opKoepel(p + vec3f(l.schuif.x, 0.0, l.schuif.y)), 0.0), textureSampleLevel(koepel1, lin, opKoepel(p + vec3f(l.schuif.z, 0.0, l.schuif.w)), 0.0), l.zonWolk.w);
}
// Hoge ijswolken: een dun vlak op 8 km, in slierten. Die drijven op een andere hoogte dan de wolken in de koepel, dus ze worden per beeldpunt gerekend.
// Geeft het deel van de zon, het deel van de hemel, en hoeveel ze tegenhouden.
fn ijs(d: vec3f) -> vec3f {
  if (l.weer.z < 0.01) { return vec3f(0.0); }
  let ver = schil(d, 8.0); let q = d.xz * ver + l.tijd.zw * 1.6; let kr = textureSampleLevel(ruis, rond, vec3f(q.x / 60.0, 0.4, q.y / 23.0), 0.0).b;
  let sl = textureSampleLevel(ruis, rond, vec3f(q.x / 21.0 + kr * 0.5, 0.7, q.y / 5.5 + kr), 0.0);
  let dun = l.weer.z * smoothstep(0.42, 0.95, sl.r * 0.55 + kr * 0.6) * 0.42 * exp(-max(ver - 20.0, 0.0) / 60.0);
  return vec3f(dun * (hg(dot(d, l.zon.xyz), 0.7) * 1.3 + 0.045), dun * 0.7, dun * 0.8);
}
fn hemelKleur(d: vec3f, metZon: bool) -> vec3f {
  let w = wolk(d); let i = ijs(d); let door = w.b * (1.0 - i.z); var k = dampkring(d);
  if (metZon) {
    // de schijf is een halve graad breed; de rand is iets donkerder dan het midden
    let c = dot(d, l.zon.xyz); let rand = clamp((c - 0.9999892) / (1.0 - 0.9999892), 0.0, 1.0);
    k += l.zonKleur.rgb * (smoothstep(0.0, 0.12, rand) * mix(0.6, 1.0, sqrt(rand)) * 11000.0 * door);
  }
  return mist(k * door + l.zonWolk.rgb * (w.r * w.r * ${KOEPEL.zon.toFixed(1)} + w.b * i.x) + l.hemel.rgb * (w.g + w.b * i.y), d);
}
fn mist(k: vec3f, d: vec3f) -> vec3f {
  // mist: de lucht verdwijnt in een egale kleur, het eerst vlak boven de horizon
  let m = 1.0 - exp(-l.weer.w * 0.22 / max(d.y + 0.02, 0.02));
  return mix(k, l.hemel.rgb * 0.95 + l.zonWolk.rgb * 0.012, m);
}
fn alles(d: vec3f, oogHoog: f32, metZon: bool) -> vec3f {
  let vlak = normalize(vec3f(d.x, max(d.y, 0.012), d.z));
  if (d.y > 0.012) { return hemelKleur(vlak, metZon); }
  // De verte is een nevel in de kleur van de lucht erboven, zonder de wolken: die zouden als strepen naar beneden lopen.
  let nevel = mist(mix(dampkring(vlak), l.hemel.rgb * 0.8, l.weer.x * l.weer.x), vlak); let ver = max(oogHoog, 2.0) / max(-d.y, 1e-5);
  // velden en stad kaatsen een deel van het licht terug dat er nu op valt: zakt de zon, dan wordt het land donker en blijft alleen de nevel licht
  let grond = (l.hemel.rgb + l.zonKleur.rgb * (max(l.zon.y, 0.0) * 0.31830989 * l.zonKleur.w)) * vec3f(${VERTE.land.map((x) => (x * 0.4).toFixed(3)).join(', ')});
  let land = mix(l.hemel.rgb * 0.95 + l.zonWolk.rgb * 0.012, mix(nevel, grond, exp(-ver / 3500.0)), exp(-ver * l.weer.w * 0.001));
  return mix(land, hemelKleur(vlak, metZon), smoothstep(-0.006, 0.012, d.y));
}
`;
// Een punt van de koepel is op een computerscherm vier beeldpunten breed. Dit rafelt de randen van de wolken per beeldpunt uit, met dezelfde ruis waar ze uit
// gemaakt zijn. Die ruis hangt in de lucht die met de wind meeschuift, dus de rafels drijven mee. Waar een wolk dicht is of ontbreekt verandert niets: vorm,
// kleur en licht blijven die van de koepel.
// Van dichtbij is een punt van de koepel ook op een telefoon breed. Rechte overgangen tussen de punten gaven zaagtandjes langs de randen; dit is een vloeiende
// kromme door zestien punten (kubische B-spline), met vier keer opzoeken.
const RAFEL = /* wgsl */`
struct Web { a: vec2f, b: vec2f, deel: vec2f };
fn web(uv: vec2f) -> Web {
  let maat = vec2f(textureDimensions(koepel0)); let q = vec2f(uv.x, clamp(uv.y, 2.0 / maat.y, 1.0 - 2.0 / maat.y)) * maat - 0.5; let i = floor(q); let f = q - i; let g = 1.0 - f;
  let w0 = g * g * g / 6.0; let w1 = 2.0 / 3.0 - f * f * (2.0 - f) * 0.5; let w3 = f * f * f / 6.0; let w2 = 1.0 - w0 - w1 - w3;
  return Web((i - 0.5 + w1 / (w0 + w1)) / maat, (i + 1.5 + w3 / (w2 + w3)) / maat, w2 + w3);
}
fn zacht(d: vec3f) -> vec4f {
  let p = d * schil(d, l.vorm.z); let u = web(opKoepel(p + vec3f(l.schuif.x, 0.0, l.schuif.y))); let v = web(opKoepel(p + vec3f(l.schuif.z, 0.0, l.schuif.w)));
  let oud = mix(mix(textureSampleLevel(koepel0, lin, u.a, 0.0), textureSampleLevel(koepel0, lin, vec2f(u.b.x, u.a.y), 0.0), u.deel.x), mix(textureSampleLevel(koepel0, lin, vec2f(u.a.x, u.b.y), 0.0), textureSampleLevel(koepel0, lin, u.b, 0.0), u.deel.x), u.deel.y);
  let nieuw = mix(mix(textureSampleLevel(koepel1, lin, v.a, 0.0), textureSampleLevel(koepel1, lin, vec2f(v.b.x, v.a.y), 0.0), v.deel.x), mix(textureSampleLevel(koepel1, lin, vec2f(v.a.x, v.b.y), 0.0), textureSampleLevel(koepel1, lin, v.b, 0.0), v.deel.x), v.deel.y);
  return mix(oud, nieuw, l.zonWolk.w);
}
var<private> hoek: f32;              // hoeveel van de lucht er in een beeldpunt past (rad)
fn rafel(d: vec3f, w: vec4f) -> vec4f {
  let vol = 1.0 - w.b;
  if (vol < 0.006 || d.y < 0.012) { return w; }
  // Verder weg past er meer wolk in een beeldpunt. Wordt de ruis fijner dan dat, dan gaat hij korrelen, dus daarvoor dooft hij uit. Laag aan de hemel kijk je
  // schuin langs de wolk. Dan wordt de ruis plat gedrukt tot liggende streepjes. Daar komt hij van een bol om je heen: elke keer dat de wolk twee keer zo
  // ver is een bol die twee keer zo groot is, en daartussen vloeien ze over.
  let ver = schil(d, l.vorm.z) / l.vorm.w; let punt = ver * hoek / d.y; let plat = smoothstep(0.3, 0.65, d.y);
  let wind = vec3f(l.tijd.x, -l.vorm.x * 1.5, l.tijd.y); let p = d * ver + wind;
  var r = 0.62 * (textureSampleLevel(ruis, rond, p / 0.83 + 0.31, 0.0).g - 0.5) * (1.0 - smoothstep(0.012, 0.035, punt));
  if (punt < 0.012) { r += 0.38 * (textureSampleLevel(ruis, rond, p / 0.27 + 0.67, 0.0).g - 0.5) * (1.0 - smoothstep(0.004, 0.012, punt)); }
  if (plat < 1.0) {
    let maat = log2(ver); let bol = exp2(floor(maat)); let op = smoothstep(0.0, 1.0, fract(maat)); let smal = ver * hoek; let q = d * bol + wind * 0.7; let q2 = d * bol * 2.0 + wind * 0.7;
    var s = 0.62 * (mix(textureSampleLevel(ruis, rond, q / 0.83 + 0.31, 0.0).g, textureSampleLevel(ruis, rond, q2 / 0.83 + 0.31, 0.0).g, op) - 0.5) * (1.0 - smoothstep(0.012, 0.035, smal));
    if (smal < 0.012) { s += 0.38 * (mix(textureSampleLevel(ruis, rond, q / 0.27 + 0.67, 0.0).g, textureSampleLevel(ruis, rond, q2 / 0.27 + 0.67, 0.0).g, op) - 0.5) * (1.0 - smoothstep(0.004, 0.012, smal)); }
    r = mix(s * 0.6 * smoothstep(0.09, 0.22, d.y), r, plat);        // vlak boven de horizon zijn wolken te ver weg voor rafels
  }
  // een dichte wolk blijft dicht: de zon is zo fel dat je haar anders door de kleinste kier ziet
  let nu = clamp(vol - r * (1.0 - smoothstep(0.9, 0.99, vol)) * 8.0 * vol * (1.0 - vol), 0.0, 1.0); let deel = nu / vol;
  return vec4f(w.r * sqrt(deel) * (1.0 - r * 0.3 * vol), w.g * deel * (1.0 - r * 0.2 * vol), 1.0 - nu, w.a);
}
`;
const SCHERM = BEELD + MISTWEG + KLEUR.replace('let w = wolk(d);', 'let w = rafel(d, zacht(d));').replace('l.nacht.rgb;', 'l.nacht.rgb - l.donker.rgb * (1.0 - exp(-5.0 * max(d.y, 0.0)));').replace('+ l.hemel.rgb * (w.g', '+ max(l.hemel.rgb - l.donker.rgb, l.hemel.rgb * 0.2) * (w.g') + RAFEL + VLAK + /* wgsl */`
@fragment fn fs(@builtin(position) p: vec4f) -> @location(0) vec4f {
  let q = b.richting * vec4f(p.x / b.scherm.x * 2.0 - 1.0, 1.0 - p.y / b.scherm.y * 2.0, 0.0, 1.0);
  let d = normalize(q.xyz); hoek = length(dpdy(d));
  // De mist zit al in de lucht, alsof hij overal evenveel licht vangt. Onder een kap is dat minder.
  let k = max(alles(d, b.oog.y, b.vlak.y < 1.5) - b.mist.rgb * mistTekort(d, vec2f(mistBegin(d), 2e3), mistBegin(d)), vec3f(0.0));
  return vec4f(min(k * b.oog.w, vec3f(6e4)), 1.0);        // in het spiegelbeeld in de vloer staat de zon niet: die glans rekent beschijn uit
}
`;
// De lucht rondom als klein beeld, om er het hemellicht uit op te tellen en de spiegelbeelden mee bij te werken.
const RONDOM = KLEUR + VLAK + /* wgsl */`
@group(0) @binding(0) var<uniform> maat: vec4f;
struct Uit { @location(0) alles: vec4f, @location(1) helder: vec4f };
@fragment fn fs(@builtin(position) p: vec4f) -> Uit {
  let a = (p.x / maat.x - 0.5) * 2.0 * PI; let e = (0.5 - p.y / maat.y) * PI; let d = vec3f(sin(a) * cos(e), sin(e), -cos(a) * cos(e));
  return Uit(vec4f(alles(d, 10.0, false), 1.0), vec4f(dampkring(d), 1.0));
}
`;

const half = (() => { const t = new Float32Array(65536); for (let i = 0; i < 65536; i++) { const e = (i >> 10) & 31, m = i & 1023, s = i & 32768 ? -1 : 1; t[i] = s * (e ? (e === 31 ? 65504 : 2 ** (e - 15) * (1 + m / 1024)) : 2 ** -14 * (m / 1024)); } return t; })();

export class Lucht {
  /** sterkte: hoe sterk de zon is buiten de dampkring, in de eenheden van de kijker. breed: punten rondom in de koepel. */
  static async maak(device, { formaat, beeldBuf, spiegelBuf = beeldBuf, sterkte, breed = 2048, rondom = [256, 128] }) {
    const x = new Lucht(), F = GPUTextureUsage, B = GPUBufferUsage;
    Object.assign(x, { device, sterkte, breed, hoog: breed / 4, basis: makeEarthAtmosphere(), rij: 0, welk: 0, vol: 0, wind: [0, 0], veeg: [0, 0], drift: [0, 0], hang: wolkMaat(KOEPEL.voet), begon: [0, 0], tel: 0, haast: 3, vlot: 0, stof: -1, zonLaatst: null, rondMaat: rondom, gegevens: new Float32Array(40), van: [[0, 0], [0, 0], [0, 0]], vorm: 0, nog: 0 });
    x.tabellen = await SkyAtmosphereLutRenderer.createAsync(zonderOverrides(device), { atmosphere: x.basis, lookUpTables: { transmittanceLut: { size: [256, 64] }, multiScatteringLut: { size: [32, 32] }, skyViewLut: { size: [256, 144], uniformParameterizationConfig: { isYUp: true, isRightHanded: true } }, aerialPerspectiveLut: { size: [4, 4, 4] } } });
    x.buf = device.createBuffer({ size: 160, usage: B.UNIFORM | B.COPY_DST }); x.wolkBuf = device.createBuffer({ size: 160, usage: B.UNIFORM | B.COPY_DST });
    x.klem = device.createSampler({ magFilter: 'linear', minFilter: 'linear', addressModeU: 'repeat', addressModeV: 'clamp-to-edge' });
    const rond = device.createSampler({ magFilter: 'linear', minFilter: 'linear', addressModeU: 'repeat', addressModeV: 'repeat', addressModeW: 'repeat' });
    x.ruis = device.createTexture({ size: [64, 64, 64], dimension: '3d', format: 'rgba16float', usage: F.STORAGE_BINDING | F.TEXTURE_BINDING });
    x.koepels = [0, 1, 2].map(() => device.createTexture({ size: [x.breed, x.hoog], format: 'rgba8unorm', usage: F.STORAGE_BINDING | F.TEXTURE_BINDING | F.COPY_SRC }));
    x.klein = [0, 1].map(() => device.createTexture({ size: rondom, format: 'rgba16float', usage: F.RENDER_ATTACHMENT | F.COPY_SRC }));
    const mod = (code) => device.createShaderModule({ code }), reken = (code) => device.createComputePipelineAsync({ layout: 'auto', compute: { module: mod(code), entryPoint: 'cs' } });
    const teken = (code, formaten, extra) => { const module = mod(code); return device.createRenderPipelineAsync({ layout: 'auto', vertex: { module, entryPoint: 'vs' }, fragment: { module, entryPoint: 'fs', targets: formaten.map((format) => ({ format })) }, primitive: { topology: 'triangle-list' }, ...extra }); };
    const [pRuis, wolkP, schermP, rondP] = await Promise.all([reken(RUIS3), reken(WOLKEN), teken(SCHERM, [formaat], { depthStencil: { format: 'depth32float', depthWriteEnabled: false, depthCompare: 'equal' } }), teken(RONDOM, ['rgba16float', 'rgba16float'])]);
    Object.assign(x, { wolkP, schermP, rondP });
    const enc = device.createCommandEncoder(), c = enc.beginComputePass();
    c.setPipeline(pRuis); c.setBindGroup(0, device.createBindGroup({ layout: pRuis.getBindGroupLayout(0), entries: [{ binding: 0, resource: x.ruis.createView() }] })); c.dispatchWorkgroups(16, 16, 16); c.end();
    device.queue.submit([enc.finish()]);
    x.wolkG = x.koepels.map((t) => device.createBindGroup({ layout: wolkP.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: x.wolkBuf } }, { binding: 1, resource: x.ruis.createView() }, { binding: 2, resource: rond }, { binding: 3, resource: t.createView() }] }));
    // welk = de koepel waaraan gewerkt wordt; de twee ervoor zijn in beeld
    // zonder: wat een pijplijn niet gebruikt, mag er niet bij zitten (sterren.js)
    x.groepVoor = (p, k, zonder = -1) => device.createBindGroup({ layout: p.getBindGroupLayout(1), entries: [{ binding: 0, resource: { buffer: x.buf } }, { binding: 1, resource: x.tabellen.resources.skyViewLut.view }, { binding: 2, resource: x.klem }, { binding: 3, resource: x.koepels[(k + 1) % 3].createView() }, { binding: 4, resource: x.koepels[(k + 2) % 3].createView() }, { binding: 5, resource: x.ruis.createView() }, { binding: 6, resource: rond }].filter((e) => e.binding !== zonder) });
    const groep = (p) => [0, 1, 2].map((k) => x.groepVoor(p, k));
    x.schermG0 = device.createBindGroup({ layout: schermP.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: beeldBuf } }] }); x.schermG = groep(schermP); x.schermS = device.createBindGroup({ layout: schermP.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: spiegelBuf } }] });
    const m = device.createBuffer({ size: 16, usage: B.UNIFORM | B.COPY_DST }); device.queue.writeBuffer(m, 0, Float32Array.of(...rondom, 0, 0));
    x.rondG0 = device.createBindGroup({ layout: rondP.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: m } }] }); x.rondG = groep(rondP);
    x.licht = { hemel: [1, 1, 1], helder: [1, 1, 1], door: 1 };
    return x;
  }

  /** Zon (richting) en weer. Wat er verandert staat in het volgende beeld al goed; alleen de vorm van de wolken loopt even achter. */
  zet(zon, weer, dt = 0) {
    const { hoogte } = stand(zon, 0), q = this.sterkte, v = this.weer;
    if (Math.abs(weer.stof - this.stof) > 0.01 * weer.stof) { this.stof = weer.stof; this.lucht = dampkring(this.basis, weer.stof); this.nieuweLucht = true; }
    if (!this.zonLaatst || zon.reduce((s, x, k) => s + x * this.zonLaatst[k], 0) < Math.cos((0.05 * Math.PI) / 180)) { this.zonLaatst = zon; this.nieuweZon = true; }
    if (!v || Math.abs(v.dek - weer.dek) > 0.15 || Math.abs(v.dikte - weer.dikte) > 0.2) { if (!this.haast) this.vlot = 3; this.weer = weer; }      // ander weer: de volgende koepels volgen elkaar vlot op, zie Weerlaag.stap
    this.nu = weer; const { hoog } = wind(weer);        // de wolken gaan met de wind mee, dus wat er boven een plek hangt komt van de andere kant
    // wind: in km. veeg: in wolkenmaat, want verandert de maat, dan mogen de wolken niet verspringen. drift: in delen van hun hoogte, zo schuift bij het
    // stapelen hun verleden mee (STAPEL in shaders.js)
    const { maat, midden, klim } = (this.hang = wolkMaat(weer.voet));
    for (const k of [0, 1]) { const km = (hoog[k] * dt) / 1000; this.wind[k] -= km; this.veeg[k] -= km / maat; }
    this.drift = this.drift.map((x, k) => x - (hoog[k] * dt) / 1000 / midden);        // een nieuwe rij: de motor bewaart de vorige
    this.vorm += (klim * dt) / 1000 / maat;
    const op = schijf(hoogte), laag = onderDek(weer.dek, hoogte);       // rechtstreekse zon dooft sneller uit dan het licht dat in de wolken blijft hangen
    this.zonKleur = doorDampkring(this.lucht, Math.max(hoogte, 0.05), 0.03).map((x) => x * q * op * laag * laag);
    const wolk = doorDampkring(this.lucht, hoogte, midden).map((x) => x * q * schijf(hoogte + 0.87 * Math.sqrt(midden))), zwaar = weer.dek ** 2, z0 = Math.max(0.02, zon[1]);
    // onder een gesloten dek komt het zonlicht van alle kanten: hoe dikker de wolken, hoe minder
    const vol = this.licht.helder.map((x, k) => x * 0.85 + wolk[k] * z0), wit = vol[0] * 0.2126 + vol[1] * 0.7152 + vol[2] * 0.0722, dof = 0.65 - 0.35 * weer.dikte;
    const h = this.licht.helder.map((x, k) => (x + ((vol[k] * 0.45 + wit * [0.97, 1, 1.05][k] * 0.55) * dof - x) * zwaar) / Math.PI);
    const wolkZon = wolk.map((x) => x * laag);
    this.mistKleur = h.map((x, k) => x * 0.95 + wolkZon[k] * 0.012);
    this.nacht = NACHT.kleur.map((x) => x * q); const donker = this.nacht.map((x) => x * NACHT.weg * (1 - weer.dek ** 2)); this.nachtBoven = this.nacht.map((x, k) => x - donker[k]);
    this.gegevens.set([...zon, op, ...this.zonKleur, this.licht.door, ...wolkZon, 0, ...h, q, weer.dek, weer.dikte, weer.sluier, weer.mist, ...this.veeg, ...this.wind, ...this.nacht, 0, 0, 0, 0, 0, this.vorm, weer.voet, midden, maat, ...donker, 0]);
  }

  /** Het rekenwerk voor dit beeld. deel: zoveel van een koepel erbij, 0 tot 1 (hoeveel dat moet zijn: zie Weerlaag.stap). */
  reken(enc, { deel = 1 / 90, tijd = {} } = {}) {
    const { device, tabellen, gegevens } = this, c = enc.beginComputePass(tijd);
    if (this.nieuweLucht) tabellen.renderConstantLuts(c, this.lucht);
    if (this.nieuweLucht || this.nieuweZon) {
      tabellen.updateUniforms({ camera: { position: [0, HOOG, 0], inverseView: EEN, inverseProjection: EEN }, sun: { direction: [...this.zonLaatst], illuminance: [1, 1, 1] }, screenResolution: [64, 64], rayMarchMinSPP: 20, rayMarchMaxSPP: MATEN });
      tabellen.renderSkyViewLut(c);
    }
    this.nieuweLucht = this.nieuweZon = false;
    if (this.rij === 0) { this.wolkGegevens = gegevens.slice(); this.begon = [...this.wind]; this.wolkGegevens[23] = (this.tel++ * 0.618) % 1; }
    this.nog += this.hoog * (this.haast ? 1 / 6 : deel);
    const w = this.wolkGegevens, rijen = Math.min(this.hoog - this.rij, 8 * Math.floor(this.nog / 8));
    if (rijen) {
      w[22] = this.rij; device.queue.writeBuffer(this.wolkBuf, 0, w);
      c.setPipeline(this.wolkP); c.setBindGroup(0, this.wolkG[this.welk]); c.dispatchWorkgroups(this.breed / 8, Math.ceil(rijen / 8));
    }
    c.end(); this.rij += rijen; this.nog -= rijen;
    if (this.rij >= this.hoog) { this.rij = this.nog = 0; this.van[this.welk] = this.begon; this.welk = (this.welk + 1) % 3; if (this.haast) this.haast--; else if (this.vlot) this.vlot--; }
    // haast is er alleen na een sprong: dan staat de nieuwe koepel er in één keer. Anders vloeit hij altijd in, ook als het weer omslaat
    gegevens[11] = this.haast ? 1 : (this.rij + this.nog) / this.hoog;
    gegevens.set([1, 2].flatMap((k) => this.van[(this.welk + k) % 3].map((x, i) => this.wind[i] - x)), 28);
    device.queue.writeBuffer(this.buf, 0, gegevens);
  }
  weg() { for (const t of [this.ruis, ...this.koepels, ...this.klein, this.buf, this.wolkBuf]) t.destroy(); this.tabellen.resources && Object.values(this.tabellen.resources).forEach((r) => r?.texture?.destroy?.()); }
  get rustig() { return !this.haast; }
  /** Voor de wolkenschaduw (wolkZon in shaders.js): de verschuiving van de twee koepels in beeld, hoever de ene in de andere overgaat, en de hoogte. */
  get schaduw() { return [...this.gegevens.subarray(28, 32), this.gegevens[11], this.hang.midden, 1, 0]; }
  get tweeKoepels() { return [1, 2].map((k) => this.koepels[(this.welk + k) % 3]); }
  get schermGroep() { return this.schermG[this.welk]; }

  /** Leest de lucht rondom terug: { breed, hoog, data (rgb, f32), hemel: licht op een liggend vlak, helder: hetzelfde zonder wolken,
   *  door: welk deel van de zon door de wolken komt }. */
  async meet() {
    if (this.bezig) return null;
    this.bezig = true;
    const { device } = this, [b, h] = this.rondMaat, rij = Math.ceil((b * 8) / 256) * 256, een = rij * h, buf = device.createBuffer({ size: een * 2 + 2048, usage: GPUBufferUsage.COPY_DST | GPUBufferUsage.MAP_READ });
    const enc = device.createCommandEncoder(), p = enc.beginRenderPass({ colorAttachments: this.klein.map((t) => ({ view: t.createView(), loadOp: 'clear', storeOp: 'store' })) });
    p.setPipeline(this.rondP); p.setBindGroup(0, this.rondG0); p.setBindGroup(1, this.rondG[this.welk]); p.draw(3); p.end();
    this.klein.forEach((texture, k) => enc.copyTextureToBuffer({ texture }, { buffer: buf, offset: een * k, bytesPerRow: rij }, [b, h]));
    // een blokje van de nieuwste koepel rond de zon: zoveel zon komt er door de wolken
    const [zx, zy, zz] = this.gegevens, van = this.van[(this.welk + 2) % 3], { midden } = this.hang, b6 = 6360 * zy, ver = -b6 + Math.sqrt(b6 * b6 + midden * (2 * 6360 + midden));
    const px = zx * ver + this.wind[0] - van[0], pz = zz * ver + this.wind[1] - van[1], lang = Math.hypot(px, zy * ver, pz), x = px / lang, y = (zy * ver) / lang, z = pz / lang, kx = Math.floor((Math.atan2(x, -z) / (2 * Math.PI) + 0.5) * this.breed), ky = Math.floor(Math.sqrt(Math.max(0, Math.asin(y)) / (Math.PI / 2)) * this.hoog);
    enc.copyTextureToBuffer({ texture: this.koepels[(this.welk + 2) % 3], origin: [Math.min(this.breed - 8, Math.max(0, kx - 4)), Math.min(this.hoog - 8, Math.max(0, ky - 4))] }, { buffer: buf, offset: een * 2, bytesPerRow: 256 }, [8, 8]);
    device.queue.submit([enc.finish()]);
    await buf.mapAsync(GPUMapMode.READ);
    const r = buf.getMappedRange(), d = new Uint16Array(r, 0, een), wolk = new Uint8Array(r, een * 2), data = new Float32Array(b * h * 3), hemel = [0, 0, 0], helder = [0, 0, 0];
    for (let j = 0; j < h; j++) {
      const e = (0.5 - (j + 0.5) / h) * Math.PI, w = e > 0 ? Math.sin(e) * Math.cos(e) * (Math.PI / h) * ((2 * Math.PI) / b) : 0;
      for (let i = 0; i < b; i++) for (let k = 0; k < 3; k++) { const o = (j * rij) / 2 + i * 4 + k, v = half[d[o]]; data[(j * b + i) * 3 + k] = v; hemel[k] += v * w; helder[k] += half[d[een / 2 + o]] * w; }
    }
    let door = 0; for (let j = 0; j < 8; j++) for (let i = 0; i < 8; i++) door += wolk[j * 256 + i * 4 + 2] / 255 / 64;
    buf.unmap(); buf.destroy(); this.bezig = false;
    door *= Math.exp((-this.nu.mist * 0.22) / Math.max(zy + 0.02, 0.02));
    return (this.licht = { breed: b, hoog: h, data, hemel, helder, door });
  }
  get bytes() { return 64 ** 3 * 8 + this.breed * this.hoog * 12 + (256 * 64 + 32 * 32 + 256 * 144 + 64 + this.rondMaat[0] * this.rondMaat[1] * 2) * 8; }
}
const EEN = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];

// ---------------------------------------------------------------- spiegelbeelden met de lucht van nu
// Een plas en een ruit spiegelen de lucht. In het rondom-beeld uit Blender staat die van de bak: elk punt dat daar precies de kleur van die lucht heeft,
// krijgt de lucht van nu. Gebouwen en grond worden als geheel lichter of donkerder.
const LEVEND = KLEUR + VLAK + RONDOM_UV + /* wgsl */`
struct Vlak { kant: u32, ruw: f32, maat: f32, plafond: f32, deel: vec4f, hemel: vec4f, straal: vec4f, zon: vec4f, hemel0: vec4f, straal0: vec4f, zon0: vec4f };      // deel: grond; daarna het licht van nu en dat van de bak, voor muren
@group(0) @binding(0) var<uniform> u: Vlak;
@group(0) @binding(1) var bron: texture_2d<f32>;
@group(0) @binding(2) var rondLin: sampler;
@group(0) @binding(3) var toen: texture_2d<f32>;
${KANT}
@fragment fn fs(@builtin(position) p: vec4f) -> @location(0) vec4f {
  let d = normalize(richting(p.xy / u.maat)); let uv = rondomUv(d); let k = textureSampleLevel(bron, rondLin, uv, 0.0).rgb;
  if (u.deel.w < 0.5) { return vec4f(min(k, vec3f(u.plafond)), 1.0); }
  let maat = vec2f(textureDimensions(toen)); let oud = textureSampleLevel(toen, rondLin, uv * vec2f(1.0, 0.5 * maat.x / maat.y), 0.0).rgb;
  let v = abs(log2((k + 1e-4) / (oud + 1e-4))); let vrij = (1.0 - smoothstep(0.12, 0.3, max(v.x, max(v.y, v.z)))) * step(0.0, d.y);
  // Een muur die je in deze richting ziet, kijkt naar je toe. Zoveel licht vangt hij nu, tegen toen: zo verdwijnt de oranje avondzon van de bak onder een
  // grijze lucht. De zon telt voor 0,6 mee, want een deel van de muren stond toen in de schaduw.
  let muur = -normalize(vec3f(d.x, 0.0, d.z) + vec3f(1e-5, 0.0, 0.0));
  // Een zijgevel kijkt niet naar je toe en ving soms wel de volle zon: die spiegelde bij regen als een oranje vlek in de straat. Daarom telt ook hoe licht het
  // punt zelf toen was. Alles boven wat steen (weerkaatst 0,3, aanname) onder de lucht alleen kan geven, kwam van de zon. Staat de zon nu weer daar, dan telt hij weer mee.
  let helder = vec3f(0.2126, 0.7152, 0.0722);
  let ving = clamp((dot(k, helder) * 3.14159 / 0.3 - 0.5 * dot(u.hemel0.rgb, helder)) / max(dot(u.straal0.rgb, helder), 1e-4), 0.0, 1.0);
  let zelfde = max(dot(u.zon.xyz, u.zon0.xyz), 0.0); let nogZo = ving * zelfde * zelfde * zelfde * zelfde;
  let nu = u.hemel.rgb * 0.5 + u.straal.rgb * max(0.6 * max(dot(muur, u.zon.xyz), 0.0), nogZo); let bak = u.hemel0.rgb * 0.5 + u.straal0.rgb * max(0.6 * max(dot(muur, u.zon0.xyz), 0.0), ving);
  let deel = mix(u.deel.rgb, nu / max(bak, vec3f(1e-4)), smoothstep(-0.12, -0.02, d.y));
  return vec4f(min(mix(k * deel, alles(d, 10.0, false), vrij), vec3f(u.plafond)), 1.0);
}
`;
// De hal. In zijn rondom-beeld uit Blender schijnt de ochtendzon door de ramen, ook 's nachts. Elk punt krijgt hier het licht van nu:
// - een raam of open deur: de lucht van nu in die richting, zoveel als er toen doorheen kwam;
// - een lampbol: die brandt altijd;
// - muur, vloer en gewelf: hemel, lamplicht en weerkaatste zon uit het raster van de hal, net als het model zelf (weerlicht in shaders.js);
// - een vlek zon op de vloer of het bureau: weg, tot de zon weer zo staat als toen. De vlekken van nu staan niet in dit beeld.
const HAL = { raam: [0.035, 0.08], gewoon: 0.006, steen: 0.4, lampen: [[-0.8843, 0.467, 0], [0.8843, 0.467, 0]] };       // helderheid in het beeld van de bak: gemeten. steen: weerkaatst deel (aanname). lampen: richting, gemeten in het beeld
const LEVEND_HAL = (inhoud) => KLEUR + VLAK + RONDOM_UV + halMaten(inhoud) + 'const HELDER = vec3f(0.2126, 0.7152, 0.0722);\n' + RASTER_LEES + /* wgsl */`
struct Vlak { kant: u32, ruw: f32, maat: f32, plafond: f32, deel: vec4f, hemel: vec4f, straal: vec4f, zon: vec4f, hemel0: vec4f, straal0: vec4f, zon0: vec4f };
@group(0) @binding(0) var<uniform> u: Vlak;
@group(0) @binding(1) var bron: texture_2d<f32>;
@group(0) @binding(2) var klem: sampler;
@group(0) @binding(3) var toen: texture_2d<f32>;
struct Zaal { hoek: vec4f, maat: vec4f, lamp: vec4f };
@group(0) @binding(4) var<uniform> zaal: Zaal;
${KANT}
@fragment fn fs(@builtin(position) p: vec4f) -> @location(0) vec4f {
  let d = normalize(richting(p.xy / u.maat)); let uv = rondomUv(d); let k = min(textureSampleLevel(bron, klem, uv, 0.0).rgb, vec3f(1.0)); let l0 = dot(k, HELDER);
  if (u.deel.w < 0.5 || max(${HAL.lampen.map((v) => `dot(d, vec3f(${v.map((x) => x.toFixed(4)).join(', ')}))`).join(', ')}) > 0.9993) { return vec4f(k, 1.0); }
  // waar deze blik de wand van de hal raakt
  let q = select(d, vec3f(1e-4), abs(d) < vec3f(1e-4)); let t = (select(HAL_VAN, HAL_TOT, q > vec3f(0.0)) - HAL_HART) / q; let ver = min(t.x, min(t.y, t.z));
  let n = -sign(q) * select(vec3f(0.0), vec3f(1.0), t == vec3f(ver)); let plek = HAL_HART + d * ver * 0.94;
  let v = uitRaster(plek, n, zaal.hoek, zaal.maat); let hemelDeel = u.hemel.rgb / max(u.hemel0.rgb, vec3f(1e-5)); let zonDeel = u.straal.rgb / max(u.straal0.rgb, vec3f(1e-5));
  let warm = smoothstep(1.2, 1.6, k.r / max(k.b, 1e-5)); let open = smoothstep(${HAL.raam[0]}, ${HAL.raam[1]}, l0);
  // binnen
  let vlek = select(warm, 1.0, n.y > 0.5) * smoothstep(${(HAL.gewoon * 2).toFixed(3)}, ${(HAL.gewoon * 4).toFixed(3)}, l0) * step(d.z, select(0.0, 2.0, n.y > 0.5));
  let vol = l0 * 3.14159 / ${HAL.steen}; let kaal = max(min(vol, ${HAL.gewoon} * 2.0 * 3.14159 / ${HAL.steen}) - v.zon.w, 0.3 * min(vol, ${HAL.gewoon} * 3.14159 / ${HAL.steen}));
  let deel = select((mix(hemelDeel * kaal, zaal.lamp.rgb * kaal, v.lamp) + v.zon.rgb * zonDeel) / (kaal + v.zon.w), mix(hemelDeel, zaal.lamp.rgb, 0.5), v.leeg);
  let zelfde = max(dot(u.zon.xyz, u.zon0.xyz), 0.0); let nogZo = zelfde * zelfde * zelfde * zelfde * min(dot(zonDeel, HELDER), 1.0);
  let binnen = k * deel * mix(1.0, mix(min(${HAL.gewoon} / max(l0, 1e-5), 1.0), 1.0, nogZo), vlek);
  // buiten
  let maat = vec2f(textureDimensions(toen)); let oud = dot(textureSampleLevel(toen, klem, uv * vec2f(1.0, 0.5 * maat.x / maat.y), 0.0).rgb, HELDER);
  let lucht = alles(d, 10.0, false) * min(l0 / max(oud, 1e-4), 1.0); let buiten = select(vec3f(l0) * u.deel.rgb, lucht, d.y > 0.0);
  return vec4f(min(mix(binnen, buiten, open * (1.0 - vlek)), vec3f(1.0)), 1.0);
}
`;
// Bij een sprong in de tijd klapte de spiegelvlek op de halvloer in één beeld om. Daarom wordt het beeld van de hal apart klaargezet, en vloeit het in OVER ms in.
const OVER = 400, INVLOEI = VLAK + /* wgsl */`
@group(0) @binding(0) var nieuw: texture_2d<f32>;
@fragment fn fs(@builtin(position) p: vec4f) -> @location(0) vec4f { return textureLoad(nieuw, vec2i(p.xy), 0); }
`;
export class Spiegels {
  /** bronnen: [[laag in motor.rondom, beeld uit leesLicht], ...]. hal: { laag, inhoud, weerlicht, lamp }, voor de laag die het licht van de hal krijgt. */
  static async maak(motor, lucht, bronnen, hal) {
    const x = new Spiegels(), { device } = motor, F = GPUTextureUsage, B = GPUBufferUsage, formaat = motor.formaat;
    const programma = (code, entryPoint, blend) => { const module = device.createShaderModule({ code }); return device.createRenderPipelineAsync({ layout: 'auto', vertex: { module, entryPoint: 'vs' }, fragment: { module, entryPoint, targets: [{ format: formaat, ...(blend && { blend }) }] }, primitive: { topology: 'triangle-list' } }); };
    const meng = { srcFactor: 'constant', dstFactor: 'one-minus-constant' }, [levend, levendHal, halveer, ruwer, invloei] = await Promise.all([programma(LEVEND, 'fs'), programma(LEVEND_HAL(hal.inhoud), 'fs'), programma(KUBUS, 'halveer'), programma(KUBUS, 'ruwer'), programma(INVLOEI, 'fs', { color: meng, alpha: meng })]), N = 256, maten = Math.log2(N) + 1;
    Object.assign(x, { motor, device, lucht, stap: 0, klaar: true, deel: device.createBuffer({ size: 256 * 12, usage: B.UNIFORM | B.COPY_DST }), los: [] });
    x.glad = device.createTexture({ size: [N, N, 6], format: formaat, mipLevelCount: maten, usage: F.TEXTURE_BINDING | F.RENDER_ATTACHMENT });
    x.wolk = [0, 1, 2].map((k) => lucht.groepVoor(levend, k)); x.wolkHal = [0, 1, 2].map((k) => lucht.groepVoor(levendHal, k));
    const zaal = device.createBuffer({ size: 48, usage: B.UNIFORM | B.COPY_DST }); device.queue.writeBuffer(zaal, 0, Float32Array.of(...hal.weerlicht.gegevens.subarray(8, 16), ...hal.lamp, 0)); x.los.push(zaal);
    const raster = [{ binding: 4, resource: { buffer: zaal } }, ...['raster', 'tabel', 'lampen'].map((k, i) => ({ binding: 12 + i, resource: hal.weerlicht[k].createView() }))];
    const kant = (t, laag, mip) => t.createView({ dimension: '2d', baseArrayLayer: laag, arrayLayerCount: 1, baseMipLevel: mip, mipLevelCount: 1 });
    const klein = (k, ruw, maat) => { const b = device.createBuffer({ size: 16, usage: B.UNIFORM | B.COPY_DST }), d = new ArrayBuffer(16); new Uint32Array(d)[0] = k; new Float32Array(d).set([ruw, maat, 60000], 1); device.queue.writeBuffer(b, 0, d); x.los.push(b); return { buffer: b }; };
    x.zaal = device.createTexture({ size: [N, N, 6], format: formaat, mipLevelCount: 6, usage: F.TEXTURE_BINDING | F.RENDER_ATTACHMENT }); x.los.push(x.zaal); x.invloei = invloei;
    x.over = Array.from({ length: 36 }, (_, i) => { const k = i % 6, mip = Math.floor(i / 6); return { doel: kant(motor.rondom, hal.laag * 6 + k, mip), g: device.createBindGroup({ layout: invloei.getBindGroupLayout(0), entries: [{ binding: 0, resource: kant(x.zaal, k, mip) }] }) }; });
    x.werk = []; x.bytes = 2 * N * N * 6 * 1.33 * (formaat === 'rgba16float' ? 8 : 4);
    for (const [laag, { breed, hoog, data }] of bronnen) {
      const bron = device.createTexture({ size: [breed, hoog], format: 'rgb9e5ufloat', usage: F.TEXTURE_BINDING | F.COPY_DST });
      device.queue.writeTexture({ texture: bron }, data, { bytesPerRow: breed * 4 }, [breed, hoog]);
      x.los.push(bron); x.bytes += breed * hoog * 4;
      const naar = laag === hal.laag ? x.zaal : motor.rondom, zes = [0, 1, 2, 3, 4, 5], taak = (p, doel, mip, k, bindt, wolken) => ({ p, doel: kant(doel, (doel === motor.rondom ? laag * 6 : 0) + k, mip), g: device.createBindGroup({ layout: p.getBindGroupLayout(0), entries: bindt }), wolken });
      const binnen = laag === hal.laag, lucht6 = (doel) => zes.map((k) => taak(binnen ? levendHal : levend, doel, 0, k, [...(binnen ? raster : []), { binding: 0, resource: { buffer: x.deel, offset: k * 256, size: 128 } }, { binding: 1, resource: bron.createView() }, { binding: 2, resource: motor.luchtKlem }, { binding: 3, resource: motor.luchtTex.createView() }], binnen ? 'wolkHal' : 'wolk'));
      const uit = (mip, n) => ({ binding: 3, resource: x.glad.createView({ dimension: 'cube', ...(n ? { baseMipLevel: mip, mipLevelCount: n } : {}) }) });
      x.werk.push([...lucht6(x.glad), ...lucht6(naar)]);
      for (let mip = 1; mip < maten; mip++) x.werk.push(zes.map((k) => taak(halveer, x.glad, mip, k, [{ binding: 0, resource: klein(k, 0, N >> mip) }, { binding: 2, resource: motor.luchtKlem }, uit(mip - 1, 1)])));
      for (let mip = 1; mip < 6; mip++) for (const k of zes) x.werk.push([taak(ruwer, naar, mip, k, [{ binding: 0, resource: klein(k, 1 - Math.sqrt(1 - mip / 5), N >> mip) }, { binding: 2, resource: motor.luchtKlem }, uit()])]);
    }
    return x;
  }
  /** Opnieuw beginnen: deel is hoeveel lichter de grond nu is, of null voor het beeld van de bak; l: het licht op muren, nu en toen. */
  begin(deel, l) {
    const d = new ArrayBuffer(256 * 6), f = new Float32Array(d), u = new Uint32Array(d);
    for (let k = 0; k < 6; k++) { u[k * 64] = k; f.set([0, 256, 60000, ...(deel || [1, 1, 1]), deel ? 1 : 0, ...(l ? [l.hemel, l.straal, l.zon, l.hemel0, l.straal0, l.zon0].flatMap((v) => [...v, 0]) : [])], k * 64 + 1); }
    this.device.queue.writeBuffer(this.deel, 0, d); this.stap = 0; this.klaar = false; this.sinds = null;
  }
  /** Een paar stukken per beeld: alles in één keer kost een telefoon meerdere beelden tijd. */
  reken(enc, stukken = 1) {
    if (this.klaar) return;
    const nu = performance.now();
    for (; stukken > 0 && this.stap < this.werk.length; stukken--) {
      for (const { p, doel, g, wolken } of this.werk[this.stap]) {
        const r = enc.beginRenderPass({ colorAttachments: [{ view: doel, loadOp: 'clear', storeOp: 'store' }] });
        r.setPipeline(p); r.setBindGroup(0, g); if (wolken) r.setBindGroup(1, this[wolken][this.lucht.welk]); r.draw(3); r.end();
      }
      this.stap++;
    }
    if (this.klaar || this.stap < this.werk.length) return;
    // Telkens zoveel van wat er nog moet dat het gelijkmatig gaat. Het laatste beeld zet precies het nieuwe neer
    const was = this.sinds === null ? 0 : (this.vorig - this.sinds) / OVER; this.sinds ??= nu; this.vorig = nu;
    const af = stukken === Infinity ? 1 : Math.min((nu - this.sinds) / OVER, 1), deel = af >= 1 ? 1 : (af - was) / (1 - was);
    if (deel <= 0) return;
    for (const { doel, g } of this.over) {
      const r = enc.beginRenderPass({ colorAttachments: [{ view: doel, loadOp: 'load', storeOp: 'store' }] });
      r.setPipeline(this.invloei); r.setBlendConstant([deel, deel, deel, deel]); r.setBindGroup(0, g); r.draw(3); r.end();
    }
    this.klaar = af >= 1;
  }
  weg() { this.glad.destroy(); this.deel.destroy(); for (const x of this.los) x.destroy(); }
}
