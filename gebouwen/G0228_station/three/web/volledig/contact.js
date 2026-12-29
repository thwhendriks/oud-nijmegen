// Kleine contactschaduwen in de dieptekaart van dit beeld. De lichtkaarten en het
// licht per hoekpunt blijven de schaduw van de grotere omgeving verzorgen.
// De eenheid voor de afstand is de meter, ook bij zoomen en op een kleiner scherm.
export const contact = (stappen) => /* wgsl */`
const STAPPEN = ${stappen};
@group(0) @binding(0) var<uniform> t: Stapel;
@group(0) @binding(1) var diepte: texture_depth_2d;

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
  let dicht = min(0.62, 1.0 - vrij * vrij) * smoothstep(1.5, 5.0, bereik);
  return vec4f(0.0, 0.0, 0.0, dicht * t.contact.x);
}
`;
