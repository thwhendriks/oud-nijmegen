import { VAK, DICHTHEID, BREED, DIEP, LINKS, VOOR, GEBIEDEN } from './contactkaart.js?v=my99tw9q';

// Kleine contactschaduwen in de dieptekaart van dit beeld. De lichtkaarten en het
// licht per hoekpunt blijven de schaduw van de grotere omgeving verzorgen.
// De eenheid voor de afstand is de meter, ook bij zoomen en op een kleiner scherm.
const [X,Y,Z,B,D] = GEBIEDEN.at(-1);
export const contact = (stappen) => /* wgsl */`
const STAPPEN = ${stappen};
@group(0) @binding(0) var<uniform> t: Stapel;
@group(0) @binding(1) var diepte: texture_depth_2d;
@group(0) @binding(2) var vakken: texture_2d<u32>;
@group(0) @binding(3) var kaart: texture_2d<f32>;
@group(0) @binding(4) var glad: sampler;

@group(0) @binding(5) var<storage, read> veld: array<u32>;

// De kinderen volgen in de volgorde van de enen in het masker. Een kind kost
// drie woorden op de eerste verdieping, één byte op de laatste.
fn zoekKind(adres: u32, k: u32, stap: u32) -> u32 {
  let hoog = k >= 32u;
  let masker = veld[adres + select(0u, 1u, hoog)];
  let bit = 1u << (k & 31u);
  if ((masker & bit) == 0u) { return 0u; }
  let rang = countOneBits(masker & (bit - 1u)) + select(0u, countOneBits(veld[adres]), hoog);
  return veld[adres + 2u] + rang * stap;
}

fn cel(start: u32, maat: vec3i, i: vec3i, normaal: vec3f, fijn: bool) -> vec2f {
  if (any(i < vec3i(0)) || any(i >= maat)) { return vec2f(0.0); }
  let groep = veld[start + u32(i.x / 16 + (maat.x / 16) * (i.y / 16 + (maat.y / 16) * (i.z / 16)))];
  if (groep == 0u) { return vec2f(0.0); }
  let p = vec3u(i);
  let xyz = vec3u(1, 2, 4);
  let k = 8u * dot((p >> vec3u(3)) & vec3u(1), xyz) + dot((p >> vec3u(2)) & vec3u(1), xyz);
  let blad = zoekKind(groep, k, 3u);
  if (blad == 0u) { return vec2f(0.0); }
  let adres = zoekKind(blad, dot(p & vec3u(3), vec3u(1, 4, 16)), select(1u, 2u, fijn));
  if (adres == 0u) { return vec2f(0.0); }
  let waarde = (veld[adres >> 2u] >> ((adres & 3u) * 8u));
  let code = waarde & 31u;
  let j = code - 1u + select(0u, 1u, code >= 14u);
  let m = normalize(vec3f(f32(j % 3u), f32((j / 3u) % 3u), f32(j / 9u)) - 1.0);
  // Achterkanten en aangrenzende vlakken met een andere richting niet meefilteren.
  let past = smoothstep(select(0.52, 0.40, fijn), 0.88, dot(m, normaal));
  if (fijn) { return vec2f(0.008 * f32((waarde >> 8u) & 255u) * past, past); }
  return vec2f(0.055 * f32(1u + ((waarde >> 5u) & 7u)) * past, past);
}

fn roosterLicht(start: u32, maat: vec3i, rooster: vec3f, normaal: vec3f, fijn: bool) -> f32 {
  let basis = vec3i(floor(rooster));
  let fractie = fract(rooster);
  var som = vec2f(0.0);
  for (var k = 0; k < 8; k++) {
    let v = vec3i(k & 1, (k >> 1u) & 1, k >> 2u);
    let w = select(vec3f(1.0) - fractie, fractie, v != vec3i(0));
    som += (w.x * w.y * w.z) * cel(start, maat, basis + v, normaal, fijn);
  }
  // Slechts één laag bezette cellen op een vlak. Normaliseer daar, verzacht langs randen.
  // Breng de ruimtehoek op dezelfde schaal als de horizon uit de dieptekaart.
  let recht = max(max(abs(normaal.x), abs(normaal.y)), abs(normaal.z));
  let a = som.x / max(mix(select(0.54, 0.37, fijn), 0.26, smoothstep(0.975, 1.0, recht)), som.y);
  if (fijn) {
    // De stralen geven een zichtbaar aandeel van de halve bol. Dezelfde
    // kwadratische afname en bovengrens als bij de realtime horizon.
    let vrij = 1.0 - 1.32 * a;
    return min(0.62, 1.0 - vrij*vrij);
  }
  return min(0.52, a * (2.20 - 1.35 * a));
}

fn opVlak(plek: vec3f, n: vec3f) -> vec2f {
  let p = vec4f(plek, 1.0);
  let q = vec3f(dot(t.wereldX, p), -dot(t.wereldZ, p), dot(t.wereldY, p));
  let normaal = vec3f(dot(t.wereldX.xyz, n), -dot(t.wereldZ.xyz, n), dot(t.wereldY.xyz, n));
  var start = 0u;
  var maat = vec3i(0);
  var rooster = vec3f(0.0);
  var schaal = 1.0;
  ${GEBIEDEN.map(([x, y, z, b, d, h, s], k) => `if (all(q >= vec3f(${x}, ${y}, ${z})) && all(q < vec3f(${x+b}, ${y+d}, ${z+h}))) {
    schaal = ${s}.0; start = veld[${k}]; maat = vec3i(${b*s}, ${d*s}, ${h*s});
    rooster = (q - vec3f(${x}, ${y}, ${z})) * ${s}.0 - 0.5;
  }`).join(' else ')}
  if (start == 0u) { return vec2f(0.0); }
  // Alleen dichtbij is de extra tabel nodig. Eén verwijzing per wijk,
  // daarna een lokale tabel met vakken van een halve meter.
  var fijn = 0.0;
  var deel = 0.0;
  let pixel = t.lens.z / max(0.001, plek.z);
  if (t.kaarten.z > 0.0 && pixel > 24.0) {
    let v = vec3u((q - vec3f(${X}, ${Y}, ${Z}))*2.0);
    let wijk = veld[${GEBIEDEN.length}u + dot(v >> vec3u(3), vec3u(1, ${B/4}, ${B*D/16}))];
    if (wijk != 0u) {
      let p = veld[wijk + dot(v & vec3u(7), vec3u(1, 8, 64))];
      if (p != 0u && (veld[p+8u] & u32(t.kaarten.z)) != 0u) {
        let s = f32(veld[p+7u]);
        let begin = vec3i(bitcast<i32>(veld[p+1u]), bitcast<i32>(veld[p+2u]), bitcast<i32>(veld[p+3u]));
        let m = vec3i(i32(veld[p+4u]), i32(veld[p+5u]), i32(veld[p+6u]));
        let plaats = q*s - vec3f(begin);
        let rand = min(plaats, vec3f(m) - plaats);
        let marge = ceil(s * (0.09375 / 8.0))*8.0 + 1.0;
        deel = smoothstep(marge, marge + s*(15.0/256.0), min(rand.x, min(rand.y, rand.z))) * smoothstep(0.375, 1.35, pixel/s);
        if (deel > 0.0) {
          fijn = roosterLicht(veld[p], m, plaats - 0.5, normaal, true);
          if (deel >= 1.0) { return vec2f(fijn, smoothstep(0.0, 0.12, fijn)); }
        }
      }
    }
  }
  let ruim = roosterLicht(start, maat, rooster, normaal, false);
  // Houd de afscherming in het grovere rooster lichter.
  return vec2f(mix(ruim * sqrt(schaal / 32.0), fijn, deel), deel * smoothstep(0.0, 0.12, fijn));
}

// De kaart ligt vast op de vloer, ook als het bijbehorende voorwerp achter de camera staat.
// Toets de richting en hoogte van het vlak zodat de afdruk niet op de tunnel of een tafel komt.
fn opVloer(plek: vec3f, n: vec3f) -> f32 {
  let boven = dot(n, t.wereldY.xyz);
  if (boven < 0.75) { return 0.0; }
  let p = vec4f(plek, 1.0);
  let y = dot(p, t.wereldY);
  if (y < 0.04 || y > 0.70) { return 0.0; }
  let grond = vec2f(dot(p, t.wereldX), -dot(p, t.wereldZ));
  let vak = (grond - vec2f(${LINKS}.0, ${VOOR}.0)) * ${DICHTHEID / VAK}.0;
  if (any(vak < vec2f(0.0)) || any(vak >= vec2f(${BREED}.0, ${DIEP}.0))) { return 0.0; }
  let kop = textureLoad(vakken, vec2i(vak), 0);
  if (kop.x == 0u) { return 0.0; }
  let vloer = mix(f32(kop.z), f32(kop.w), fract(vak.y)) * 0.001;
  let deel = 1.0 - smoothstep(0.012, 0.035, abs(y - vloer));
  let uv = (vec2f(kop.xy) + fract(vak) * ${VAK}.0) / vec2f(textureDimensions(kaart));
  return textureSampleLevel(kaart, glad, uv, 0.0).r * deel * smoothstep(0.75, 0.95, boven);
}

// Op een vlak loopt de omgekeerde diepte lineair. Neem aan weerszijden van
// een rand de helling van de eigen kant, niet die van de sprong naar de achtergrond.
fn helling(i: vec2i, richting: vec2i, z: f32, eind: vec2i) -> f32 {
  let links = i - richting; let rechts = i + richting;
  let a = select(z - textureLoad(diepte, max(links, vec2i(0)), 0), 1.0, any(links < vec2i(0)));
  let b = select(textureLoad(diepte, min(rechts, eind), 0) - z, 1.0, any(rechts > eind));
  return select(a, b, abs(b) < abs(a));
}

@fragment fn fs(@builtin(position) p: vec4f) -> @location(0) vec4f {
  let i = vec2i(p.xy);
  let z = textureLoad(diepte, i, 0);
  let f = t.lens.z;
  let bereik = t.contact.z * f * z / t.lens.w;
  if (bereik < 1.5) { return vec4f(0.0); }

  let eind = vec2i(t.maatIn) - 1;
  let q = p.xy - t.lens.xy;
  let dz = vec2f(helling(i, vec2i(1, 0), z, eind), helling(i, vec2i(0, 1), z, eind));
  // Camera-assen: x naar rechts, y omlaag, z naar voren. Een vlak recht
  // voor de camera krijgt dus de normaal (0, 0, -1).
  let n = normalize(vec3f(-f * dz, dot(q, dz) - z));
  let straal = vec3f(q, f) / z;
  let meter = t.lens.w / f;
  let r = min(bereik, 96.0);

  // Vier richtingen per beeld. De hoek draait tussen de beelden, ook bij
  // stilstaan. STAPEL middelt de uitkomsten met dezelfde beweging als de kleur.
  let draai = fract(52.9829189 * fract(dot(p.xy, vec2f(0.06711056, 0.00583715))) + t.contact.y);
  let hoek = draai * 1.570796327;
  var richting = vec2f(cos(hoek), sin(hoek));
  var som = 0.0;
  for (var k = 0; k < 4; k++) {
    // De hoogste beschutte hoek per richting telt één keer. Kleine stapjes
    // bij het raakvlak en grotere verderop voorkomen een harde buitenrand.
    var horizon = 0.0;
    let fase = fract(0.75487766 * f32(k) + dot(p.xy, vec2f(0.24512, 0.56984)) + t.contact.w);
    for (var j = 0; j < STAPPEN; j++) {
      let u = (f32(j) + 0.15 + 0.85 * fase) / f32(STAPPEN);
      let stap = vec2i(round(richting * (1.0 + u * u * (r - 1.0))));
      let buur = i + stap;
      if (any(buur < vec2i(0)) || any(buur > eind)) { continue; }
      let d = textureLoad(diepte, buur, 0);
      // Verschil van de twee 3D-posities in eenheden van één beeldpunt
      // bij de buur. Een verre achtergrond achter een dunne stijl telt niet.
      let v = vec3f(vec2f(stap), 0.0) + straal * (z - d);
      let lengte2 = max(dot(v, v), 1e-8);
      let afstand2 = lengte2 * (meter * meter) / max(d * d, 1e-12);
      let hoogte = max(dot(n, v) * inverseSqrt(lengte2) - 0.035, 0.0);
      let w = max(1.0 - afstand2 / (t.contact.z * t.contact.z), 0.0) / (1.0 + 42.0 * afstand2);
      horizon = max(horizon, hoogte * w);
    }
    som += horizon;
    richting = vec2f(-richting.y, richting.x);
  }
  // Laat wat weerkaatst licht over in een diepe hoek en bouw het effect
  // geleidelijk af als de hele zoekcirkel maar enkele beeldpunten beslaat.
  let vrij = 1.0 - 0.25 * som;
  // Dezelfde afscherming kan in beide kaarten en op het scherm staan. Alleen het meerdere
  // van de schermberekening komt erbij. Het masker voor indirect licht telt één keer.
  var vast = 0.0;
  if (t.kaarten.y > 0.0) { vast = opVloer(straal * meter, n); }
  var gemeten = 0.0;
  if (t.kaarten.x > 0.0) {
    let vlak = opVlak(straal * meter, n);
    vast = max(vast, vlak.x);
    gemeten = vlak.y;
  }
  // Nabij een fijn gemeten uitsparing is de horizon op het scherm afhankelijk
  // van de uitsnede. Geef daar de vaste meting meer gewicht. Waar ze ontbreekt,
  // blijft het volledige schermresultaat beschikbaar.
  let scherm = t.kaarten.w * min(0.62, 1.0 - vrij * vrij);
  let dicht = mix(max(vast, scherm), vast, 0.55 * gemeten) * smoothstep(1.5, 5.0, bereik);
  return vec4f(0.0, 0.0, 0.0, dicht * t.contact.x);
}
`;
