import { glasEerder } from './spreiding.js';
import { bijRuit } from './plaatselijk.js';
// Eén gedeeld spiegelbeeld per zichtbaar glasvlak, ook bij zijgevels en open deuren.
// Kies op schermoppervlak. Werk hoogstens één beeld tegelijk bij en geef ieder beeld
// zijn eigen diepte en camera mee. Zo kan de blik ertussenin blijven bewegen.
import { lichtstand, lichtverschil } from './reflecties.js';
import { DWARS, KOPGEVEL, PEIL, VLAK, SPIEGELS } from './shaders.js';
import { een, inprod, keer, kijk, omgekeerd, perspectief, glad, vlakkenVan, bedekt } from './wiskunde.js';

// Per kant: waar hij heen kijkt, en wat er in het beeld naar rechts en naar boven ligt. Zelfde volgorde als KANT in shaders.js
export const KANTEN = [[[1, 0, 0], [0, 0, -1], [0, 1, 0]], [[-1, 0, 0], [0, 0, 1], [0, 1, 0]], [[0, 1, 0], [1, 0, 0], [0, 0, -1]], [[0, -1, 0], [1, 0, 0], [0, 0, 1]], [[0, 0, 1], [1, 0, 0], [0, 1, 0]], [[0, 0, -1], [-1, 0, 0], [0, 1, 0]]];
/** De camera voor een kant. Een kubus wordt van binnenuit bekeken, dus in spiegelbeeld. De camera tekent gewoon, en KLAAR draait links en rechts om. */
export const camera = ([voor, rechts, op], p) => { const r = rechts.map((v) => -v); return Float64Array.of(r[0], op[0], -voor[0], 0, r[1], op[1], -voor[1], 0, r[2], op[2], -voor[2], 0, -inprod(r, p), -inprod(op, p), inprod(voor, p), 1); };

/** Lees bij het uitpakken alleen de glasblokjes. Bewaar per driehoek alleen de
 *  losse hoekpunten, het midden en het vlak. Vlakken binnen enkele cm delen
 *  één beeld. Kleine kopse kanten en melkglas hoeven geen scherpe spiegel. */
export function glasBlok(m, i, data) {
  const { stap, woorden } = m.groepen[m.groep[i]], w = new Uint32Array(data), h = new Uint8Array(data, m.hoek[i] * 4);
  const punten = [], uit = [];
  for (let j = 0; j <= m.np[i]; j++) {
    const k = m.punt[i] + j * woorden;
    punten.push([m.o[i * 3] + (w[k] & 65535) * stap[0], m.o[i * 3 + 1] + (w[k] >>> 16) * stap[1], m.o[i * 3 + 2] + (w[k + 1] & 65535) * stap[2]]);
  }
  for (let j = 0; j <= m.nd[i] * 3; j += 3) {
    const a = punten[h[j]], b = punten[h[j + 1]], c = punten[h[j + 2]];
    const x = (b[1] - a[1]) * (c[2] - a[2]) - (c[1] - a[1]) * (b[2] - a[2]);
    const y = (b[2] - a[2]) * (c[0] - a[0]) - (c[2] - a[2]) * (b[0] - a[0]);
    const z = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1]);
    // Neem ook de schuine dakramen en liggende ruiten mee. Alleen
    // driehoeken zonder oppervlakte hebben geen spiegelrichting.
    const lengte = Math.hypot(x, y, z);
    if (lengte < 1e-10) continue;
    const p = a.map((v, k) => (v + b[k] + c[k]) / 3);
    const hoek = x || z ? Math.round(Math.atan2(x, z) * 1000 / Math.PI) : 0;
    const nx = x / lengte, ny = y / lengte, nz = z / lengte;
    uit.push({ p, punten: [a, b, c], nx, ny, nz, hoek, opp: lengte / 2, d: nx * p[0] + ny * p[1] + nz * p[2] });
  }
  return uit;
}

// Het dieptebeeld kan een paar frames oud zijn. Projecteer daarom met zijn
// eigen camera en laat de vier buren meetellen tegen dunne roeden en lijsten.
function verscholen({ vp: m, diep, nabij }, x, y, z) {
  const w = m[3] * x + m[7] * y + m[11] * z + m[15];
  if (w < 0.3) return false;
  const [b, h] = PEIL;
  const u = Math.floor((0.5 + 0.5 * (m[0] * x + m[4] * y + m[8] * z + m[12]) / w) * b - 0.5);
  const v = Math.floor((0.5 - 0.5 * (m[1] * x + m[5] * y + m[9] * z + m[13]) / w) * h - 0.5);
  if (u < 0 || u >= b - 1 || v < 0 || v >= h - 1) return false;
  const k = v * b + u;
  return Math.min(diep[k], diep[k + 1], diep[k + b], diep[k + b + 1]) * (w * 0.95 - 0.2) > nabij;
}

// Knip de driehoek in homogene schermcoördinaten tegen de nabije grens
// en de vier beeldranden. Ook vlak voor een ruit kan het midden van alle
// driehoeken buiten beeld staan. Hergebruik het werkgeheugen per driehoek.
const werk = [new Float64Array(3 * 10), new Float64Array(3 * 10)];
function oppervlakte(punten, m, rand) {
  let [a, b] = werk, n = 9;
  for (let i = 0; i < 3; i++) {
    const [x, y, z] = punten[i];
    a[i * 3] = m[0] * x + m[4] * y + m[8] * z + m[12];
    a[i * 3 + 1] = m[1] * x + m[5] * y + m[9] * z + m[13];
    a[i * 3 + 2] = m[3] * x + m[7] * y + m[11] * z + m[15];
  }
  for (let kant = -1; kant < 4; kant++) {
    let k = 0, j = n - 3;
    const as = kant >> 1, teken = kant & 1 ? 1 : -1;
    let v = a[j + 2] + (kant < 0 ? -0.08 : teken * a[j + as]);
    for (let i = 0; i < n; i += 3) {
      const u = a[i + 2] + (kant < 0 ? -0.08 : teken * a[i + as]);
      if ((v >= 0) !== (u >= 0)) {
        const t = v / (v - u);
        for (let l = 0; l < 3; l++) b[k++] = a[j + l] + t * (a[i + l] - a[j + l]);
      }
      if (u >= 0) { b[k++] = a[i]; b[k++] = a[i + 1]; b[k++] = a[i + 2]; }
      v = u; j = i;
    }
    if (k < 9) return 0;
    const oud = a; a = b; b = oud; n = k;
  }
  // w is de diepte langs de kijkas. Neem alleen het stuk in beeld.
  rand[4] = Infinity;
  let som = 0;
  for (let i = 0, j = n - 3; i < n; j = i, i += 3) {
    const u = a[i] / a[i + 2], v = a[i + 1] / a[i + 2];
    rand[4] = Math.min(rand[4], a[i + 2]);
    rand[0] = Math.min(rand[0], u); rand[1] = Math.max(rand[1], u);
    rand[2] = Math.min(rand[2], v); rand[3] = Math.max(rand[3], v);
    som += (a[j] * a[i + 1] - a[i] * a[j + 1]) / (a[i + 2] * a[j + 2]);
  }
  return Math.abs(som) * 0.5;
}

const ZIJBEREIK = 19;  // m tot een ruit die bij draaien het beeld kan vullen
const PORTAAL = 0.64;  // m grootste dieptesprong die dichtbij nog gedeeld kan worden

/** Van de blokjes in het gewone beeld naar de grootste vlakken, gewogen naar de
 *  kijkhoek. Een ruit aan de rand komt en gaat geleidelijk. */
export function glasVoor(motor, oog, vp, perRad, peiling = motor.peiling, inBeeld = null, straks = false) {
  const rand = [1, -1, 1, -1, Infinity];
  const verzet = peiling?.oog ? afstand(peiling.oog, oog) : 0;
  const { keus: k, glasBlokken, stof } = motor, vlakken = new Map(), px = perRad * perRad /
    (Math.hypot(vp[0], vp[4], vp[8]) * Math.hypot(vp[1], vp[5], vp[9]));
  function meet(g, blok) {
    for (const t of glasBlokken.get(blok)) {
      const [x, y, z] = t.p, voor = t.nx * oog[0] + t.ny * oog[1] + t.nz * oog[2] - t.d;
      if (Math.abs(voor) < 0.08 || (stof[g].dikte && (t.opp < 0.001 || (voor < 0 && Math.abs(t.ny) < 0.98)))) continue;
      if (straks === 'dicht' && (voor < 0 || Math.abs(t.ny) > 0.1 ||
          (x - oog[0]) ** 2 + (y - oog[1]) ** 2 + (z - oog[2]) ** 2 > ZIJBEREIK ** 2)) continue;
      rand[0] = rand[2] = 1; rand[1] = rand[3] = -1;
      let pixels = oppervlakte(t.punten, vp, rand) * px;
      if (!pixels) continue;
      if (peiling && verscholen(peiling, x, y, z)) {
        // Eén roede of een stukje muur mag niet de hele ruit uitschakelen.
        let vrij = 0;
        if (pixels >= 256) {
          for (const q of t.punten) if (!verscholen(peiling, (x + q[0]) / 2, (y + q[1]) / 2, (z + q[2]) / 2)) vrij++;
        }
        // Ook tijdens een snelle rit kan het vorige dieptebeeld een
        // gevel achter een muur herkennen. Bij een grote stap verlaagt
        // die meting de voorrang zonder een nieuw zichtgat af te sluiten.
        pixels *= verzet < 0.65 ? vrij / 4 : Math.max(0.025, vrij / 4);
      }
      // Kleine afrondingsverschillen tussen de detailniveaus van één
      // ruit mogen die niet over twee opnamen verdelen.
      const s = Math.sign(voor), d = Math.round(Math.round(t.d * s * 1000) / 40) / 25, richting = Math.abs(t.ny) > 0.99999 ? 0 : (t.hoek + (s > 0 ? 2000 : 3000)) % 2000;
      const helling = Math.round(s * t.ny * 1000), sleutel = richting + '/' + d + (helling ? '/' + helling : '');
      // Onderscheid een tijdelijk afgedekte ruit van een ruit die
      // helemaal buiten beeld is gedraaid. Dezelfde uitsnede volstaat.
      if (!pixels) { inBeeld?.add(sleutel); continue; }
      let f = vlakken.get(sleutel);
      if (!f) {
        inBeeld?.add(sleutel);
        // De drielichten delen per uiteinde één vlak, ook aan de
        // andere kant van de hal. Kijk alleen vanaf het perron.
        const kop = Math.abs(t.nx) > 0.99999 && x * t.nx * s < 0 && z > KOPGEVEL.spoor && z < KOPGEVEL.hal &&
          Math.abs(x - (x < 0 ? KOPGEVEL.links : KOPGEVEL.rechts)) < 0.025;
        f = { sleutel, kop, vlak: [s * t.nx, s * t.ny, s * t.nz, t.d * s], pixels: 0, rand: rand.slice(0, 4), diepte: rand[4] };
        vlakken.set(sleutel, f);
      } else {
        f.diepte = Math.min(f.diepte, rand[4]);
        f.rand[0] = Math.min(f.rand[0], rand[0]); f.rand[1] = Math.max(f.rand[1], rand[1]);
        f.rand[2] = Math.min(f.rand[2], rand[2]); f.rand[3] = Math.max(f.rand[3], rand[3]);
      }
      if (voor > 0) f.voorkant = true;
      if (!straks && pixels > (f.grootste || 0)) { f.punt = t.p; f.grootste = pixels; }
      f.pixels += pixels;
      // Afstand van het dichtstbijzijnde zichtbare deel tot de kijkas.
      // Tussen twee verre ruiten kan ook een blinde muur liggen.
      const u = Math.max(0, rand[0], -rand[1]), v = Math.max(0, rand[2], -rand[3]);
      f.uitMidden = Math.min(f.uitMidden ?? 2, u * u + v * v);
    }
  }
  if (straks) {
    // De gewone tekenlijst stopt aan de beeldrand. Zoek alleen in al
    // uitgepakt glas en sla hele blokken buiten de volgende blik over.
    const { bol, zelf, groep, verborgen } = motor.model, v = vlakkenVan(vp);
    blok: for (const i of glasBlokken.keys()) {
      if (zelf[i] || verborgen[groep[i]]) continue;
      const o = 4 * i, x = bol[o], y = bol[o + 1], z = bol[o + 2], r = bol[o + 3];
      if (straks === 'dicht' && (x - oog[0]) ** 2 + (y - oog[1]) ** 2 + (z - oog[2]) ** 2 > (ZIJBEREIK + r) ** 2) continue;
      for (let j = 0; j < v.length; j += 4) {
        if (v[j] * x + v[j + 1] * y + v[j + 2] * z + v[j + 3] < -r) continue blok;
      }
      if (!bedekt(motor.dek, x, y, z, r)) meet(groep[i], i);
    }
  } else {
    for (let j = 0; j < k.trek.length; j += 3) {
      const g = k.trek[j];
      if (!stof[g].scherp) continue;
      for (let i = k.plekB[g] - k.telB[g]; i < k.plekB[g]; i++) meet(g, k.lijst[i * 2]);
    }
  }
  return [...vlakken.values()];
}

// Ruiten in een gevel liggen soms iets naar voren of naar achteren.
// Ver weg past die verschuiving in de diepteprojectie. Van dichtbij
// krijgt ieder vlak weer zijn eigen snede. Een dwarsraam deelt nooit
// dezelfde opname, ook niet als de twee ruiten elkaar raken.
export function pastBij(b, f, grens = Infinity) {
  if (f.sleutel && b.sleutel === f.sleutel) return true;
  return !b.kop && !f.kop && b.marge >= 0 && inprod(b.vlak, f.vlak) > 0.99999 &&
    Math.abs(b.vlak[3] - f.vlak[3]) <= Math.min(grens, f.vlak[3] > b.vlak[3] ? b.uit ?? b.marge : b.marge);        // uit: voor een ruit die uitsteekt (glasverdeling.js)
}

/** Hoe zwaar weegt elk vlak? Zet belang en marge, sorteert op belang, en geeft het vlak terug dat hoe dan ook een plek krijgt. */
export function weegGlas(lijst, oog, aantal) {
  // Geef de ruiten waar je recht naar kijkt voorrang boven een grote
  // gevel verderop aan de rand. De voorkeur loopt geleidelijk terug.
  const grootste = lijst.reduce((a, f) => Math.max(a, f.pixels), 0);
  let gericht, voorkeur = 0;
  for (const f of lijst) {
    const d = inprod(f.vlak, oog) - f.vlak[3];
    const recht = Math.min(1, d / f.diepte);
    const midden = 1 / (1 + 20 * f.uitMidden);
    const aandacht = 0.3 * grootste * midden * recht * f.pixels / (f.pixels + 60);
    f.belang = (f.pixels + aandacht) * midden * (0.25 + 0.75 * recht) / (8 + f.diepte);
    // Wie door de lengte van een kap kijkt, ziet ook alle gevels
    // ernaast. Laat bij twee opnamen de ruit op de kijkas voorgaan.
    // Slechts één rij krijgt die voorrang, ook bij meerdere doorkijken.
    const centraal = midden ** 4 * recht * f.pixels / ((f.pixels + 20) * (8 + f.diepte));
    if (centraal > voorkeur) { voorkeur = centraal; gericht = f; }
    // Een ondiep portaal en de evenwijdige ruiten ernaast passen in
    // dezelfde diepteprojectie. Op armlengte krijgt elk zijn eigen snede.
    f.marge = f.kop ? 0 : Math.min(3, Math.max(PORTAAL * glad(d, 1.2, 2.45), (d - 2) * 0.075));
    if (f.voorkant) f.belang += 0.28 * (1 - glad(f.diepte, 10, ZIJBEREIK)) * f.pixels / (8 + f.diepte);
  }
  if (gericht && aantal < 3) gericht.belang += 1.5 * grootste * voorkeur;
  lijst.sort((a, b) => b.belang - a.belang);
  // Reserveer de kopgevel alleen vanuit de hal zelf. Vanaf het plein
  // of het middenperron staat er vaak een gebouw voor die ruiten.
  // Is er maar één plek, dan valt er niets te reserveren.
  return aantal > 1 && oog[2] > KOPGEVEL.spoor - 8 && oog[2] < KOPGEVEL.hal + 1.5 && lijst.find((f) => f.kop);
}

export function kiesGlas(lijst, oog, aantal) {
  const kop = weegGlas(lijst, oog, aantal);
  const wil = kop ? [kop] : [];
  for (const f of lijst) {
    if (f === kop) continue;
    const samen = wil.find((b) => pastBij(b, f));
    if (samen) {
      // De uitsnede moet ook de verste rand van de andere ramen bevatten.
      samen.diepte = Math.min(samen.diepte, f.diepte);
      for (let i = 0; i < 4; i += 2) {
        samen.rand[i] = Math.min(samen.rand[i], f.rand[i]);
        samen.rand[i + 1] = Math.max(samen.rand[i + 1], f.rand[i + 1]);
      }
    } else if (wil.length < aantal) wil.push(f);
  }
  return wil;
}

// Knip de projectie om het zichtbare deel van de gevel. De spiegelcamera
// staat nog op precies dezelfde plek. Houd ruimte voor draaien en zijstappen.
export function glasBlik(z, rand, diepte, beweging = 0) {
  const [l, r, o, h] = rand;
  const deel = Math.min(1, 0.20 + beweging + 0.68 * Math.max(r - l, h - o) + 1.8 / Math.max(1, diepte));
  if (deel === 1) return z;
  const midden = (a, b) => Math.min(1 - deel, Math.max(deel - 1, (a + b) / 2));
  const [x, y] = z.schuif || [0, 0];
  return { ...z, fov: 360 / Math.PI * Math.atan(deel * Math.tan(z.fov * Math.PI / 360)),
    schuif: [(x + midden(l, r) / 2) / deel, (y - midden(o, h) / 2) / deel] };
}

// Ver weg past de hele rij ruiten in een klein deel van het scherm.
// Richt de bestaande spiegelcamera op die rij. Een verschoven projectie
// houdt het oog op de echte spiegelpositie, ook bij een schuine blik.
// De uitsnede blijft bij draaien op dezelfde plaats in de wereld staan.
export function kopBlik(z, vlak, verhouding) {
  const d = inprod(vlak, z.oog) - vlak[3];
  const midden = (KOPGEVEL.spoor + KOPGEVEL.hal) / 2;
  // Houd bij een schuine blik van buiten de hal langer de ruime uitsnede.
  const buiten = Math.max(0, Math.abs(z.oog[2] - midden) - 6, Math.abs(z.oog[1] - 3.7) - 4);
  const deel = glad(d - buiten, 9, 24);
  if (!deel) return z;
  const kant = Math.sign(vlak[0]), half = Math.max(4.5, 8 / verhouding) + (buiten + 3 / verhouding) * (1 - deel);
  const [sx, sy] = z.schuif || [0, 0];
  const dx = kant * (z.oog[2] - midden) / (2 * half * verhouding);
  const dy = (3.7 - z.oog[1]) / (2 * half);
  const meng = (a, b) => a + (b - a) * deel;
  return { ...z, yaw: z.yaw + draaiing(kant * Math.PI / 2, z.yaw) * deel,
    pitch: z.pitch * (1 - deel), rol: (z.rol || 0) * (1 - deel),
    fov: 360 / Math.PI * Math.atan(meng(Math.tan(z.fov * Math.PI / 360), half / d)), schuif: [meng(sx, dx), meng(sy, dy)] };
}

const MARGE = 1.18;
/** Vlak in de vorm n·p = d, n wijst naar de kijker. Spiegel de camera en
 *  keer de horizontale as terug voor dezelfde volgorde van de hoekpunten.
 *  Vanaf de snede telt de diepte. De marge houdt de eigen ruit uit beeld. */
export function glasCamera(z, vlak, verhouding, schudX = 0, schudY = 0, ruim = MARGE) {
  const [x, y, t, d] = vlak, ver = inprod(vlak, z.oog) - d, snij = [x, y, t, d + 0.045];
  const oog = z.oog.map((v, i) => v - 2 * vlak[i] * ver);
  const spiegel = een();
  for (let i = 0; i < 3; i++) for (let j = 0; j < 3; j++) spiegel[4 * i + j] -= 2 * vlak[i] * vlak[j];
  const as = keer(kijk([0, 0, 0], z.yaw, z.pitch, z.rol), spiegel);
  for (let i = 0; i < 12; i += 4) as[i] *= -1;
  const [sx, sy] = z.schuif || [0, 0], fov = 2 * Math.atan(ruim * Math.tan(z.fov * Math.PI / 360)) * 180 / Math.PI;
  const P = perspectief(fov, verhouding, 0.05, [-sx / ruim, sy / ruim]), draai = keer(P, as);
  const vp = draai.slice();
  for (let i = 0; i < 4; i++) vp[12 + i] -= vp[i] * oog[0] + vp[4 + i] * oog[1] + vp[8 + i] * oog[2];
  const J = een(); J[12] = schudX; J[13] = schudY;
  const schud = keer(J, vp), terug = omgekeerd(keer(J, draai));
  // n·straal = a*u + b*v + c bij een afstand 1 langs de kijkas.
  const [a, b, c] = [0, 4, 12].map((j) => x * terug[j] + y * terug[j + 1] + t * terug[j + 2]);
  const k = 0.95 / Math.max(0.1, c + Math.abs(a) + Math.abs(b));
  for (let j = 0; j < 4; j++) schud[4 * j + 2] = schud[4 * j + 3] - k * (j === 3 ? -snij[3] : snij[j]);
  return { oog, vp, schud, terug, vlak: snij, f: P[5], diepte: [a, b, c, 1 / k, 1 / (ver + 0.045)] };
}

// Bewaar de kleur in lineair licht en 1 / afstand langs de kijkas in alfa.
// Dezelfde inverse afstand is ook tussen de hoekpunten van een vlak lineair.
const KLAAR = VLAK + /* wgsl */`
struct Kant { straal: vec4f, maat: vec4f, licht: vec4f, toen: mat4x4f };
@group(0) @binding(0) var<uniform> k: Kant;
@group(0) @binding(1) var kleur: texture_2d<f32>;
@group(0) @binding(2) var diepte: texture_depth_2d;
@group(0) @binding(3) var oud: texture_2d<f32>;
@group(0) @binding(4) var lin: sampler;
@fragment fn fs(@builtin(position) p: vec4f) -> @location(0) vec4f {
  let s = k.maat; let uv = p.xy / s.yz; let pos = uv * k.licht.xy;
  let i = vec2i(pos); let d = textureLoad(diepte, i, 0);
  let r = vec3f((vec2f(i) + 0.5) / k.licht.xy * vec2f(2.0, -2.0) + vec2f(-1.0, 1.0), 1.0);
  let inv = select(0.0, max(0.0, dot(k.straal.xyz, r) - (1.0 - d) * k.straal.w) * s.x, d > 0.0);
  let maat = vec2f(textureDimensions(kleur)); var som = vec3f(0.0);
  for (var j = 0u; j < 4u; j++) {
    let q = pos + (vec2f(f32(j & 1u), f32(j >> 1u)) - 0.5) * 0.8;
    som += min(textureSampleLevel(kleur, lin, clamp(q, vec2f(0.5), k.licht.xy - 0.5) / maat, 0.0).rgb, vec3f(60.0));
  }
  let nu = vec4f(min(som * (0.25 * s.w), vec3f(60000.0)), inv);
  // Alleen bij draaien om hetzelfde oog wijst een wereldstraal naar
  // dezelfde plek in beide opnamen. Neem binnen de overlap de opgebouwde
  // kleur mee. Gebruik aan de randen en bij een dieptesprong de verse kleur.
  if (k.licht.w > 0.0) {
    let v = k.toen * vec4f(uv * vec2f(2.0, -2.0) + vec2f(-1.0, 1.0), 0.0, 1.0);
    if (v.w <= 0.01) { return nu; }
    let q = v.xy / v.w;
    let binnen = 1.0 - smoothstep(0.82, 0.99, max(abs(q.x), abs(q.y)));
    let was = textureSampleLevel(oud, lin, q * vec2f(0.5, -0.5) + 0.5, 0.0);
    let fout = abs(was.a * v.w - inv) / max(inv, 0.025);
    let mee = 0.72 * binnen * (1.0 - smoothstep(0.04, 0.32, fout));
    return vec4f(mix(nu.rgb, was.rgb, mee), inv);
  }
  if (k.licht.z == 0.0) { return nu; }
  return mix(nu, textureLoad(oud, vec2i(p.xy), 0), k.licht.z);
}
`;

// Alleen de laag die net is opgenomen krijgt kleinere kleurenbeelden.
// Het lineaire filter leest vier punten tegelijk. Ook oneven maten
// blijven gecentreerd. De diepte uit de kleinere beelden wordt nooit gebruikt.
const HALVEER = VLAK + /* wgsl */`
@group(0) @binding(0) var groot: texture_2d<f32>;
@group(0) @binding(1) var lin: sampler;
@fragment fn fs(@builtin(position) p: vec4f) -> @location(0) vec4f {
  let maat = max(vec2u(1u), textureDimensions(groot) / 2u);
  return textureSampleLevel(groot, lin, p.xy / vec2f(maat), 0.0);
}
`;

const BEREIK = 2.2;                  // m vanaf het oog van de spiegelopname
const VRIJ = 0.12;                   // s voor het vrijmaken van de laatste plek tijdens een draai
const OVER = 0.26, RONDEN = 8;       // s om een vlak in te laten vloeien, aantal monsters bij stilstand
// Ook bij een lange beeldtijd minstens één tussenstand. Een lopende overgang
// moet klaar zijn voordat de oude laag opnieuw mag worden beschreven.
const voortgang = (b, nu, nr) => b.duur ? Math.min((nu - b.op) / b.duur, (nr - b.begin) / 2) : 1;
const aandeel = (b, nu, nr) => glad(voortgang(b, nu, nr), 0, 1);

// Een stap langs een zuil kan in het laatste bewegende beeld een heel
// andere achtergrond vrijgeven. Laat de resterende overgang rustiger
// verlopen bij het stoppen. Hervat vanaf exact het al getoonde aandeel.
// Een vrijgegeven laag mag nooit opnieuw in de overgang terechtkomen.
export function remOvergang(b, nu, nr) {
  const t = voortgang(b, nu, nr);
  if (!(t >= 0 && t < 1) || b.duur >= 110) return;
  b.duur = 110;
  b.op = nu - t * b.duur;
}
const afstand = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
const draaiing = (a, b) => Math.atan2(Math.sin(a - b), Math.cos(a - b));

// Het midden van de overgang ligt enkele beelden in de toekomst. Zet de
// spiegelcamera een stukje vooruit langs de beweging, zodat de twee opnamen
// het huidige oog omsluiten. De straal in de ruit blijft die van het echte oog.
export function vooruit(z, vorig, vlak, tijd, dt) {
  if (!vorig || z.stil || z.meteen || dt <= 0 || dt > 0.09) return z;
  const stap = afstand(z.oog, vorig.oog);
  // Een snelle rit recht op de ruit af blijft bij grote stappen
  // voorspelbaar. Houd een kleinere marge voor zijstappen.
  const nadert = inprod(vlak, vorig.oog) - inprod(vlak, z.oog);
  const langs = Math.abs(nadert) > 0.96 * stap;
  const d = inprod(vlak, z.oog) - vlak[3];
  if (stap > (langs ? 1 : Math.max(0.45, Math.min(0.75, d * 0.14)))) return z;
  const f = Math.min(4, tijd / dt);
  // Voorspel nooit dwars door het glas heen, ook bij het rennen.
  const ruimte = Math.max(0.32, Math.min(langs ? 3 : 1.04, d * 0.18));
  // Dichtbij levert vooruitlopen langs een ruit parallaxfouten op bij
  // het remmen. Laat alleen de uitsnede en de rit recht op het glas
  // volledig vooruitkijken. Gebruik dichtbij zijwaarts het werkelijke oog.
  const vooraf = langs ? f : f * glad(d, 3, 10);
  const t = Math.min(vooraf, ruimte / Math.max(1e-6, stap), nadert > 0 ? Math.max(0, (d - 0.08) / nadert) : Infinity);
  const oog = z.oog.map((v, i) => v + (v - vorig.oog[i]) * t);
  // Bij draaien zonder verplaatsing is de spiegelpositie exact.
  // Laat de uitsnede verder vooruit lopen binnen de extra rand.
  const ruimteHoek = stap < 0.012 ? Math.min(0.19, z.fov * 0.0035) : 0.09;
  const verder = (v, was) => v + Math.max(-ruimteHoek, Math.min(ruimteHoek, draaiing(v, was) * f));
  return { ...z, oog, yaw: verder(z.yaw, vorig.yaw), pitch: verder(z.pitch, vorig.pitch) };
}

// Bij draaien op één plek blijft dezelfde wereldstraal door dezelfde ruit
// gaan. Spiegel de vier hoeken van het zichtbare stuk in de oude camera.
// Binnen de marge kan zelfs de fijn opgebouwde opname blijven staan.
export function gedekt(b, rand, terug, grens = 0.91) {
  const m = b.nu, [nx, ny, nz] = b.vlak;
  for (let i = 0; i < 4; i++) {
    const u = rand[i & 1], v = rand[2 + (i >> 1)];
    const x = terug[0] * u + terug[4] * v + terug[12], y = terug[1] * u + terug[5] * v + terug[13], z = terug[2] * u + terug[6] * v + terug[14];
    const d = 2 * (nx * x + ny * y + nz * z), a = x - d * nx, h = y - d * ny, c = z - d * nz;
    const w = (m[3] * a + m[7] * h + m[11] * c) * grens;
    if (Math.abs(m[0] * a + m[4] * h + m[8] * c) > w || Math.abs(m[1] * a + m[5] * h + m[9] * c) > w) return false;
  }
  return true;
}

// Een verouderde opname verliest haar eigen gewicht, ook tijdens de overgang.
// Vooral vlak bij de ruit kan een grote zijstap een kolom uitrekken.
export function mengOpnamen(b, oog, t, stap = 0) {
  // Bij het passeren van een kopruit kom je soms dicht bij haar
  // verlengde terwijl het glas meters verder ligt. Beide maten zijn een
  // ondergrens voor de afstand tot de zichtbare ruit.
  const afstandVlak = inprod(b.vlak, oog) - b.vlak[3];
  const nabij = Math.max(0.35, Math.min(1, Math.max(afstandVlak, b.diepte || 0) * 0.42));
  // Laat de bijdrage over de resterende afstand gelijkmatig afnemen.
  // Twee gladde overgangen na elkaar maakten het laatste stuk te steil.
  const uitloop = Math.max(1.16, Math.min(1.7, stap * 4.7));
  // In de richting van de normaal verandert de kijkhoek veel minder
  // dan bij een zijstap. Vlak bij de ruit blijven beide marges klein.
  const langs = Math.max(1, Math.min(14, afstandVlak * 0.42));
  const dwars = Math.max(1, Math.min(b.kop ? 3 : 6, afstandVlak / (b.kop ? 14 : 8)));
  const geldig = (p) => {
    const x = p[0] - oog[0], y = p[1] - oog[1], z = p[2] - oog[2];
    const d = x * b.vlak[0] + y * b.vlak[1] + z * b.vlak[2];
    const zij = Math.max(0, x * x + y * y + z * z - d * d);
    const verschil = Math.sqrt(d * d / (langs * langs) + zij / (dwars * dwars));
    return Math.min(1, Math.max(0, (BEREIK - verschil / nabij) / uitloop));
  };
  const oud = geldig(b.vorigOog || b.oog), nieuw = geldig(b.oog);
  // Als de oude opname al terugloopt, gebruik dan meteen een deel van
  // de betere projectie. Zo komt er geen dip tussen de twee opnamen.
  t += (1 - t) * 0.5 * Math.max(0, nieuw - oud);
  const a = (1 - t) * oud, c = t * nieuw;
  // Laat beide opnamen elkaar tijdens de overlap aanvullen. De kleur
  // blijft een gewogen gemiddelde en een verlopen opname telt nooit mee.
  const dekking = Math.min(1, a * (1 + t) + c * (2 - t));
  return [glad(b.deel, 0, 1) * dekking, a > 0 ? c / (a + c) : 1];
}

// Hoeveel van de ruit de scherpe opname mag vullen. Een ongeldige
// opname valt direct weg. Bij terugkeer mag de dekking niet in één beeld
// van bijna nul naar vol springen. De grens geldt per seconde.
export function volgSterkte(b, sterk, dt) {
  const maxStap = Math.min(0.19, 5.8 * dt);
  b.sterk = Math.min(sterk, (b.sterk ?? sterk) + maxStap);
  return b.sterk;
}

// Kijk gedurende een draai iets verder langs dezelfde boog. Het oog
// blijft op zijn plaats. Alleen de uitsnede van de spiegelcamera draait.
export function volgendeBlik(z, vorig, dt, stap = 0) {
  if (!vorig || z.meteen || z.stil || dt <= 0 || dt > 0.08) return null;
  const x = draaiing(z.yaw, vorig.yaw), y = z.pitch - vorig.pitch;
  const hoek = Math.hypot(x, y);
  if (hoek < 0.23 * dt || hoek > 0.22) return null;
  // Reken ook de tijd mee waarin de vorige opname nog uitvloeit.
  // Een snelle camerarit beperkt daarna de bruikbare afstand.
  const stappen = VRIJ / dt + BEREIK / Math.max(0.001, stap);
  const t = Math.min(stappen, 0.60 / dt, 1.04 / hoek, z.fov * Math.PI / (150 * hoek));
  return { yaw: z.yaw + x * t, pitch: Math.max(-1.55, Math.min(1.55, z.pitch + y * t)) };
}

// Vier vlakken delen de zes lagen. Een oude laag is alleen bezet
// zolang de kijker beide opnamen mengt. Bij een volle bezetting wacht
// de nieuwe opname tot een overgang klaar is, zonder een sprong.
const GLASLAGEN = 6;
export function vrijeLaag(beelden, nu, nr) {
  let bezet = 0;
  for (const b of beelden) if (b.nu) {
    bezet |= 1 << b.laag;
    if (aandeel(b, nu, nr) < 1) bezet |= 1 << b.vorigeLaag;
  }
  for (let i = 0; i < GLASLAGEN; i++) if (!(bezet & (1 << i))) return i;
  return -1;
}

export class Rondkijk {
  static async maak(motor, N) {
    const x = new Rondkijk(), { device } = motor, module = device.createShaderModule({ code: KLAAR });
    x.p = await device.createRenderPipelineAsync({ layout: 'auto', vertex: { module, entryPoint: 'vs' }, fragment: { module, entryPoint: 'fs', targets: [{ format: 'rgba16float' }] } });
    const filter = device.createShaderModule({ code: HALVEER });
    x.halveer = await device.createRenderPipelineAsync({ layout: 'auto', vertex: { module: filter, entryPoint: 'vs' },
      fragment: { module: filter, entryPoint: 'fs', targets: [{ format: 'rgba16float' }] } });
    x.u = device.createBuffer({ size: 112, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
    Object.assign(x, { motor, N, vorige: performance.now(), nr: 0, wanneer: 0, gegevens: new Float32Array(SPIEGELS * 40) });
    return x;
  }
  maat() {
    const { motor: m, N } = this, [B, H] = m.groot;
    // Maximaal een derde extra voor gefilterde kleur. Geen extra
    // lagen voor vorige beelden en geen extra geometrie-opnamen.
    const budget = m.weerlicht ? N : 352;
    const deel = Math.min(0.64, budget / Math.sqrt(B * H)), w = Math.max(1, Math.floor(B * deel)), h = Math.max(1, Math.floor(H * deel));
    if (this.w === w && this.h === h) return;
    this.w = w; this.h = h;
    const mipLevelCount = Math.min(4, 1 + Math.floor(Math.log2(Math.max(w, h))));
    this.bytes = 0;
    for (let i = 0; i < mipLevelCount; i++) this.bytes += Math.max(1, w >> i) * Math.max(1, h >> i) * GLASLAGEN * 8;
    this.tex?.destroy();
    this.tex = m.device.createTexture({ size: [w, h, GLASLAGEN], mipLevelCount, format: 'rgba16float', usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.RENDER_ATTACHMENT });
    const beeld = (i, j) => this.tex.createView({ dimension: '2d', baseArrayLayer: i, arrayLayerCount: 1, baseMipLevel: j, mipLevelCount: 1 });
    this.lagen = Array.from({ length: GLASLAGEN }, (_, i) => beeld(i, 0));
    this.kleiner = this.lagen.map((_, i) => Array.from({ length: mipLevelCount - 1 }, (_, j) => ({
      doel: beeld(i, j + 1), groep: m.device.createBindGroup({ layout: this.halveer.getBindGroupLayout(0), entries: [
        { binding: 0, resource: beeld(i, j) }, { binding: 1, resource: m.lin }] }),
    })));
    this.beelden = [];
    m.nieuweGroepen();
  }
  /** De keuze van de vlakken. Een andere verdeelregel meldt zich met motor.glasregel (glasverdeling.js). */
  kies(lijst, oog, aantal, vp, perRad) { const r = this.motor.glasregel; return r ? r.kies(lijst, oog, aantal, vp, perRad, this.beelden) : kiesGlas(lijst, oog, aantal); }

  // Bij een hoekgebouw kunnen twee aangrenzende ruiten in een paar
  // beelden langs de rand komen. Zoek al bij stilstand aan beide kanten.
  zijruiten(z, perRad, peiling, lijst, wil, blik, aantal = SPIEGELS) {
    const m = this.motor, eerder = this.zij;
    if (wil[0]?.kop || !wil.length) return;
    // Na terugdraaien kan de vorige kijkas aan de verkeerde kant
    // van de beeldrand liggen. Centreer de zoekhoek opnieuw in rust.
    const grens = z.stil && wil[0].diepte >= 12 ? 0.15 : 1.32;
    const verhouding = m.uit[0] / m.uit[1];
    if (!eerder || Math.abs(draaiing(z.yaw, eerder.yaw)) > grens || Math.abs(z.pitch - eerder.pitch) > 0.3 ||
        verhouding !== eerder.verhouding ||
        afstand(z.oog, eerder.oog) > 0.35 || z.fov !== eerder.fov ||
        (!blik && m.nr - eerder.nr > 24 && m.glasBlokken.size !== eerder.blokken)) {
      this.zij = null;
      if (wil[0].diepte < 12) return;
      const naast = [], pitch = z.pitch, fov = Math.max(70, z.fov);
      const projectie = perspectief(fov, verhouding, 0.08, z.schuif);
      for (const kant of [-1, 1]) {
        const yaw = z.yaw + kant * 1.10;
        const p = keer(projectie, kijk(z.oog, yaw, pitch, z.rol));
        const dicht = glasVoor(m, z.oog, p, perRad, peiling, null, 'dicht');
        for (const f of this.kies(dicht, z.oog, SPIEGELS * 2, p, perRad)) {
          if (f.kop || f.diepte > ZIJBEREIK || f.pixels < perRad * perRad * 0.002) continue;
          // Een vrijwel van opzij geziene ruit achter een hoekstijl
          // verdringt anders het eerste venster dat echt te zien is.
          const recht = (inprod(f.vlak, z.oog) - f.vlak[3]) / f.diepte;
          if (recht < 0.09 && f.pixels < perRad * perRad * 0.01) continue;
          const rand = kant > 0 ? f.rand[1] : -f.rand[0];
          const nu = lijst.find(v => v.sleutel === f.sleutel);
          const randVoor = nu ? 1 + nu.pixels / (nu.pixels + 1000) : rand;
          naast.push({ ...f, vooruit: { yaw, pitch, fov }, kant, randVoor });
        }
      }
      // Eerst wat de beeldrand bereikt. Bij de tweede keuze weegt
      // een groot hoekraam zwaarder dan een tweede evenwijdige ruit.
      const eerste = naast.reduce((a, b) => !a || b.randVoor > a.randVoor ? b : a, null);
      if (eerste) {
        naast.splice(naast.indexOf(eerste), 1);
        const belang = f => f.pixels * (1 - 0.84 * inprod(eerste.vlak, f.vlak) ** 2);
        naast.sort((a, b) => belang(b) - belang(a));
        naast.unshift(eerste);
      }
      this.zij = { nr: m.nr, blokken: m.glasBlokken.size, oog: [...z.oog], yaw: z.yaw, pitch: z.pitch, fov: z.fov, verhouding, naast };
    }
    const naast = this.zij.naast;
    if (!naast.length) return;
    const gedraaid = draaiing(z.yaw, this.zij.yaw);
    const dichtbij = wil[0].diepte < 16;
    const keuze = [wil[0]];
    function voegToe(f) {
      if (keuze.length < aantal && !keuze.some((v) => pastBij(v, f))) keuze.push(f);
    }
    // Na het loslaten van de toets kan nog maar een smal stukje
    // van het zijraam in beeld staan. Laat dat voorgaan op de reserve.
    if (!blik && !dichtbij) {
      for (const f of lijst) {
        if (naast.some(v => v.sleutel === f.sleutel)) voegToe(f);
        if (keuze.length === aantal) break;
      }
    }
    let meer = 0;
    for (const f of naast) {
      if (gedraaid * f.kant < -0.15 || (blik && (blik.yaw - z.yaw) * f.kant < 0)) continue;
      const huidig = lijst.find(v => v.sleutel === f.sleutel);
      if (dichtbij && !huidig && !this.beelden.some(b => b.sleutel === f.sleutel)) continue;
      voegToe(huidig || f);
      if (++meer === 2) break;
    }
    if (!meer) return;
    if (blik) {
      // Wanneer de zijruit het overneemt kan de verre gevel alvast
      // uitvloeien, zodat het volgende raam op tijd aan de beurt komt.
      const opzij = Math.abs(gedraaid) > 0.30 && keuze.some(w => w.diepte < ZIJBEREIK && !w.vooruit);
      for (const f of this.straks.lijst) {
        if (!f.voorkant || f.diepte >= ZIJBEREIK || keuze.some(w => pastBij(w, f))) continue;
        if (!dichtbij) {
          if (!opzij || f.pixels < 0.035 * perRad * perRad) continue;
          if (keuze.length === aantal && keuze[0] === wil[0]) keuze.shift();
        }
        voegToe(lijst.find(v => v.sleutel === f.sleutel) || { ...f, vooruit: this.straks.blik });
        if (dichtbij || keuze[0] !== wil[0]) break;
      }
    }
    for (const f of wil) voegToe(f);
    wil.splice(0, wil.length, ...keuze);
  }

  // Laat de gewone camera, de blik vooruit en de zijramen één
  // keuze maken voordat een van de bestaande opnamen plaatsmaakt.
  verdeel(wil, blik, lijst) {
    const B = this.beelden, straks = blik && this.straks?.lijst[0];
    const samen = this.motor?.glasregel?.samen ?? PORTAAL, past = (f, v) => pastBij(f, v, samen);
    // De belangrijkste gevel van de volgende blik kan al klaarstaan.
    // Verlies hem niet vlak voor aankomst aan een kort passerende ruit.
    if (straks && wil.length && !wil.some(w => past(w, straks))) {
      const klaar = B.find(b => b.nu && b.vooruit && past(b, straks));
      if (klaar) {
        const f = lijst.find(v => v.sleutel === straks.sleutel);
        wil[wil.length - 1] = f || { ...straks, vooruit: this.straks.blik };
      }
    }
    // Als twee rijen van dezelfde gevel van volgorde wisselen, kan de
    // andere de groep gaan vertegenwoordigen. Houd de echte optische
    // snede vast. Gebruik een laag nooit voor twee verschillende groepen.
    for (let i = 0; i < wil.length; i++) {
      const f = wil[i];
      if (f.kop || B.some(b => b.sleutel === f.sleutel)) continue;
      const b = B.find(b => b.nu && past(b, f) && past(f, b) &&
        !wil.some(v => v.sleutel === b.sleutel));
      if (!b) continue;
      wil[i] = { ...f, sleutel: b.sleutel };
      if (this.inBeeld.has(f.sleutel)) {
        this.inBeeld.add(b.sleutel);
        b.buiten = 0; b.gemist = 0;
      }
    }
  }

  // Reserveer bij een kleiner budget hoogstens de laatste plek voor de gevel waar je naartoe
  // draait. Meet maar eens per drie beelden, behalve bij omkeren.
  bereidVoor(z, blik, perRad, peiling, aantal, lijst, wil) {
    const m = this.motor, x = blik.yaw - z.yaw, y = blik.pitch - z.pitch;
    const was = this.straks;
    if (!was || m.nr - was.nr >= 3 || x * was.x + y * was.y <= 0 || was.aantal !== aantal) {
      const p = keer(perspectief(z.fov, m.uit[0] / m.uit[1], 0.08, z.schuif), kijk(z.oog, blik.yaw, blik.pitch, z.rol));
      const kandidaten = glasVoor(m, z.oog, p, perRad, peiling, null, true);
      this.straks = { nr: m.nr, x, y, blik, aantal, lijst: this.kies(kandidaten, z.oog, aantal, p, perRad) };
    }
    const straks = this.straks;
    // Vergelijk de echte vlakken. Twee evenwijdige rijen kunnen een
    // opname delen zolang beide in de uitsnede passen. De volgende
    // rij kan juist nog buiten de huidige uitsnede liggen.
    // Bij draaien zonder lopen blijven twee plaatsen voor het
    // huidige beeld. Geef de overige aan vlakken die de draai ingaan.
    // Een ruit die beide blikken delen telt daarbij maar één keer.
    if (aantal === SPIEGELS && straks.lijst.length > 1) {
      const keuze = wil.slice(0, 2);
      for (const f of straks.lijst) {
        if (keuze.length >= aantal) break;
        // Een opname die ver uit het midden nog bruikbaar is voor
        // twee rijen kan de nieuwe kijkas missen. Houd vooruit alleen
        // de kleine onderlinge afstand van een portaal aan.
        if (keuze.some(w => pastBij(w, f, PORTAAL))) continue;
        keuze.push(lijst.find(w => w.sleutel === f.sleutel) || { ...f, vooruit: straks.blik });
      }
      for (const f of wil) {
        if (keuze.length >= aantal) break;
        if (!keuze.some(w => pastBij(w, f))) keuze.push(f);
      }
      wil.splice(0, wil.length, ...keuze);
      return;
    }
    const f = straks.lijst.find((f) =>
      !wil.some((w, i) => i < aantal - 1 && pastBij(w, f, PORTAAL)));
    if (!f || wil.some((w) => w.sleutel === f.sleutel)) return;
    if (wil.length === aantal) wil.pop();
    const huidig = lijst.find((v) => v.sleutel === f.sleutel);
    // Wanneer maar één plek vrijkomt, laat een kort passerende
    // zijruit de komende hoofdgevel niet steeds voorbijgaan.
    const plek = f === straks.lijst[0] ? 1 : wil.length;
    wil.splice(plek, 0, huidig || { ...f, vooruit: straks.blik });
  }

  /** Eerst de kandidaten van de gewone camera, dan ten hoogste één opname.
   *  De rest leest door uit zijn vorige opname. Bij wisselen van vlak dooft
   *  het oude eerst uit, zodat nooit een andere gevel in één keer verschijnt. */
  stap(z, vp, perRad, waterBewaard = false) {
    const m = this.motor, nu = performance.now(), dt = Math.min(0.1, (nu - this.vorige) / 1000);
    this.vorige = nu; this.bezig = false;
    if (z.meteen || this.levend !== !!m.weerlicht) {
      this.beelden.length = 0;
      this.zij = null;
    }
    this.levend = !!m.weerlicht;
    const vorig = this.stand;
    this.stand = z.meteen ? null : { oog: [...z.oog], yaw: z.yaw, pitch: z.pitch };
    const B = this.beelden, L = z.licht;
    const stand = lichtstand(L);
    const licht = Math.log2(Math.max(1e-6, L.hemelVlak[1] * L.hemelDeel[1] + L.zonKleur[1] * L.zonDeel));
    // Schat de snelheid in meters per seconde. Een afzonderlijk traag
    // beeld mag de schermreflectie niet steeds aan- en uitzetten.
    const stap = vorig ? afstand(vorig.oog, z.oog) : 0;
    const rem = stap < 0.0001 && vorig && this.pas > 0.003;
    if (rem) {
      for (const b of B) if (b.nu && b.diepte < 10) remOvergang(b, nu - dt * 1000, m.nr - 1);
    }
    const vaart = Math.min(30, stap / Math.max(0.005, dt));
    const gedempt = this.vaart || 0;
    this.vaart = z.meteen ? 0 : gedempt + (vaart - gedempt) * (1 - Math.exp(-dt / 0.09));
    this.snel = glad(this.vaart, 3.5, 10);
    // De afgelegde afstand per beeld bepaalt of de opnamen op tijd
    // ververst kunnen worden. Eén lang beeld mag die grens niet verleggen.
    const pas = this.pas || 0;
    this.pas = z.meteen ? 0 : pas + (Math.min(0.65, stap) - pas) * (1 - Math.exp(-dt / 0.11));
    if (this.druk && this.pas > 0.19) this.krapTot = nu + 350;
    const peiling = m.peiling;
    const vers = !z.meteen && peiling && (!peiling.oog || afstand(peiling.oog, z.oog) < 5);
    const was = this.inBeeld;
    const inBeeld = this.inBeeld = this.reserve || new Set();
    this.reserve = was;
    inBeeld.clear();
    const lijst = glasVoor(m, z.oog, vp, perRad, vers ? peiling : null, inBeeld);
    this.plaats = z.oog[2] > 3 && m.ruimten ? bijRuit(lijst, z.oog, perRad, this.plaats) : null;
    // Alleen bij dwars glas in beeld is het nodig de tekenstap voor het
    // glas te splitsen. Houd die keuze vast als een roede net voorlangs komt.
    if (lijst.some((f) => Math.abs(f.vlak[1]) < 0.02 && Math.abs(f.vlak[2]) < DWARS && inprod(f.vlak, z.oog) - f.vlak[3] < 5)) this.dwarsTot = nu + 250;
    this.dwars = nu < this.dwarsTot;
    // Een kort gemiste meting of een andere volgorde van twee even grote
    // ruiten is geen reden om de opname meteen weg te gooien.
    for (const b of B) {
      const f = lijst.find((v) => v.sleutel === b.sleutel);
      b.buiten = inBeeld.has(b.sleutel) ? 0 : (b.buiten || 0) + 1;
      if (f) {
        b.diepte = f.diepte;
        b.gemist = 0;
        b.pixels += (f.pixels - b.pixels) * (1 - Math.exp(-dt / 0.085));
        f.pixels = b.pixels * 1.55;
      } else {
        b.gemist += dt;
        b.diepte = Math.max(0, (b.diepte || 0) - stap);
      }
    }
    // De oppervlakte bepaalt de volgorde, zonder een ondergrens die
    // een hele gevel bij het uitzoomen uit het spiegelbeeld laat vallen.
    const ruimteOver = (this.kosten || Infinity) < 12 && !this.druk && this.pas < 0.12;
    const gewoon = this.N <= 512 || (stap > 0.012 && !ruimteOver) ? 3 : SPIEGELS;
    // Een vaste grens uit het menu (glasgrens.js) gaat voor de eigen keuze.
    const aantal = m.glasgrens ?? (this.pas > 0.12 && nu < this.krapTot ? 2 : gewoon);
    const wil = this.kies(lijst, z.oog, aantal, vp, perRad);
    this.doel = aantal; this.lijst = lijst;
    const blik = m.model && volgendeBlik(z, vorig, dt, stap);
    if (blik && aantal > 1) this.bereidVoor(z, blik, perRad, vers ? peiling : null, aantal, lijst, wil);
    else this.straks = null;
    if (m.model && !z.meteen && stap < 0.012 && aantal >= 3 && (this.zij || wil[0]?.diepte >= 12)) {
      this.zijruiten(z, perRad, vers ? peiling : null, lijst, wil, blik, aantal);
    }
    this.verdeel(wil, blik, lijst);
    const hoekstap = blik ? Math.abs(draaiing(z.yaw, vorig.yaw)) : 0;
    // Bij een snelle draai moet de oude ruit plaats kunnen maken
    // voordat de volgende door het midden van het beeld gaat.
    const uitloop = Math.max(0.08, Math.min(VRIJ, 0.34 * dt / Math.max(0.0001, hoekstap)));
    const wacht = wil.find((f) => !B.some((b) => b.sleutel === f.sleutel));
    for (let i = B.length - 1; i >= 0; i--) {
      const b = B[i], f = wil.find((v) => b.sleutel === v.sleutel);
      // gaat: maakt plaats en telt alleen nog mee zolang het uitvloeit
      b.gaat = !f && (!!wacht || !!b.buiten || B.length > aantal);
      if (f) continue;
      // Geef bij het terugdraaien de plaats van een verdwenen ruit
      // vrij zodra een andere gevel hem nodig heeft. Een opname die te
      // ver weg ligt telt ook bij een volle overgang niet meer mee.
      const vrij = wacht && B.length >= SPIEGELS && b.buiten >= (blik ? 1 : 2);
      if (vrij || (b.nu && afstand(b.oog, z.oog) >= BEREIK && aandeel(b, nu, m.nr) === 1)) {
        B.splice(i, 1);
        continue;
      }
      if (b.nu && (!b.gaat || (b.gemist > 0 && b.gemist < 0.12))) continue;
      if ((b.deel = Math.max(0, b.deel - dt / (blik && wacht ? uitloop : OVER))) === 0) B.splice(i, 1);
    }
    for (const f of wil) {
      if (B.length >= SPIEGELS || B.some((b) => b.sleutel === f.sleutel)) continue;
      let i = 0; while (B.some((b) => b.i === i)) i++;
      B.push({ ...f, i, gemist: 0, laag: 0, deel: 0, aantal: 0 });
    }
    // Als je alleen draait, klopt de bestaande projectie tot aan de marge.
    // Lopen geeft voorrang aan de grootste ruiten en aan wat het langst wacht.
    // Laat één dure tekening niet meteen het detailniveau van alle
    // spiegelbeelden veranderen. Gebruik aparte grenzen voor op- en afschalen.
    // Het oude GPU-getal laat juist de frames met reflecties weg.
    // Maak de planning gevoelig voor pieken inclusief deze opnamen.
    const venster = m.meting.venster;
    if (venster > 0 && venster < 1000) {
      this.kosten ||= venster;
      this.kosten += (Math.min(32, venster) - this.kosten) * (1 - Math.exp(-dt / 0.32));
    }
    const ms = Math.max(m.meting.gpu, (this.kosten || 0) - 2);
    this.belasting ||= ms;
    this.belasting += (ms - this.belasting) * (1 - Math.exp(-dt / 0.25));
    const druk = this.druk = this.druk ? this.belasting > 10 || z.schaal < 0.71 : this.belasting > 12 || z.schaal < 0.65;
    const loopt = stap > 0.012;
    const ruimte = this.belasting + (m.meting.delen?.rond || 0) < 14;
    const interval = loopt && ruimte && !druk && this.N > 512 ? 2 : druk ? 4 : 3;
    const grootst = wil.reduce((a, f) => Math.max(a, f.pixels), 0);
    // Vraag bij een snelle draai al voor de rand van de opname
    // ruimte aan. De andere vlakken hebben ook een beurt nodig.
    const grens = 0.91 - Math.min(0.12, 3 * hoekstap);
    let beste, terug, score = 0;
    for (const b of B) {
      const zichtbaar = wil.find((f) => b.sleutel === f.sleutel);
      if (!zichtbaar) continue;
      b.vooruit = zichtbaar.vooruit;
      b.kant = zichtbaar.kant;
      if (m.glasregel) m.glasregel.volg(b, zichtbaar, B, dt); else b.marge = zichtbaar.marge;
      b.rand = zichtbaar.rand;
      b.diepte = zichtbaar.diepte;
      if (b.nu) b.deel = Math.min(1, b.deel + dt / OVER);
      // Een voorbereid vlak achter een kolom of net buiten beeld
      // hoeft geen zichtbare overgang op te bouwen.
      if (b.vooruit && !inBeeld.has(b.sleutel)) b.deel = 1;
      // De bomen komen na de gebouwen binnen. Vervang een vroege
      // opname van de lege lucht al buiten beeld, ook als het oog
      // en het licht gelijk blijven. Daarna kan de opname weer mee.
      const verschil = b.nu ? Math.max(Math.abs(licht - b.licht), lichtverschil(stand, b.lichtstand)) : 0;
      const veranderd = b.nu && (b.beplant !== !!m.planten || verschil > 0.4);
      if (b.vooruit && b.nu && !veranderd && (!b.kant || (afstand(b.oog, z.oog) < 0.35 && verschil < 0.12))) continue;
      // Laat de gewone tussenpoos ook gelden voor de kort passerende
      // zijruiten. Alleen het hoofdbeeld en de volgende gevel mogen voor.
      if (blik && !b.nu && !b.vooruit && m.nr < this.wanneer && zichtbaar !== wil[0] &&
          zichtbaar.sleutel !== this.straks?.lijst[0]?.sleutel) continue;
      const ver = b.nu ? afstand(b.oog, z.oog) : Infinity;
      const draai = b.nu ? Math.max(Math.abs(z.pitch - b.pitch), Math.abs(draaiing(z.yaw, b.yaw)), Math.abs(z.fov - b.fov) / 60, Math.abs((z.rol || 0) - b.rol)) : Infinity;
      const leeftijd = (nu - b.op) / 1000;
      // Na het laden van een extra rij ruiten kan ook een stilstaande
      // camera buiten de vorige uitsnede kijken. Controleer de hele groep.
      // Houd de ruimere opname van opzij zolang de ruit erin past.
      // Een nieuwe, smallere uitsnede zou de draai niet bijhouden.
      const zelfdeOog = ver < 0.0001 && (Math.abs(z.fov - b.fov) < 0.001 || (!z.stil && b.fov > z.fov)) &&
        b.schuif.every((v, i) => v === (z.schuif?.[i] || 0));
      const groter = zelfdeOog && b.krap && !gedekt(b, zichtbaar.rand, terug ||= omgekeerd(vp), grens);
      const vast = zelfdeOog && !groter && (b.krap || draai < 0.0001 || gedekt(b, zichtbaar.rand, terug ||= omgekeerd(vp), grens));
      const zelfde = vast && verschil < 0.08;
      // Meet de stap vanaf de vorige werkelijke positie. Op het
      // voorspelde punt moet de volgende opname juist alweer beginnen.
      const verplaatsing = b.kop ? 0.018 : Math.max(0.018, Math.min(0.22, b.diepte * 0.003));
      // Vervang een passende, scherpe opname tijdens het draaien
      // niet enkel om het weer bij te werken. Bij een ander licht,
      // een stap of het loslaten volgt weer de gewone verversing.
      const weer = this.levend && leeftijd > 1 && !(blik && vast);
      const nodig = !b.nu || veranderd || groter || afstand(b.van || b.oog, z.oog) > verplaatsing || (!vast && draai > 0.085) || verschil > 0.08 || weer || (z.stil && (!zelfde || b.aantal < RONDEN));
      // Bij stilstand is de vorige opname al in dezelfde projectie
      // meegemiddeld. Laat bij vertrek diezelfde details niet nog 110 ms
      // een laag bezet houden. Twee verschillende blikken vloeien wel uit.
      if (loopt && b.aantal > 1) b.duur = 0;
      if (!nodig || aandeel(b, nu, m.nr) < 1) continue;
      // Geef tijdens een snelle passage een groot raam voorrang boven
      // achterliggend glas dat slechts een klein stukje van het beeld vult.
      const haast = loopt && ver > 0.48 && (b.kop || b.pixels > 0.35 * grootst);
      const gewicht = Math.max(b.pixels, (b.kop ? 0.50 : 0.10) * grootst);
      const randNabij = zelfdeOog && !vast && !b.kop && !loopt;
      // Een kleine zijstap kan dichtbij achter een kolom kijken. Een
      // achterliggende ruit kan langer met diepteprojectie toe.
      const nabij = loopt ? 1 + 4 * (1 - glad(b.diepte, 3, 8)) : 1;
      const waarde = nabij * (haast ? 1.8 : randNabij ? 1.6 : 1) * (b.nu ? leeftijd * (1 + Math.min(4, ver * 10 + draai * 10 + verschil)) : 2) * Math.sqrt(Math.min(1e6, gewicht));
      if (waarde > score) { beste = b; score = waarde; b.vast = vast; b.mee = !veranderd && zelfde && z.stil ? Math.min(0.8, b.aantal / (b.aantal + 1)) : 0; }
    }
    const eerder = glasEerder(z, waterBewaard, interval, m.nr, this.wanneer);
    if (!z.meteen && beste && (eerder || m.nr >= this.wanneer || !beste.nu) && (z.schaduwKaart < 0 || !beste.nu || m.nr > this.wanneer + 2)) {
      // Alleen als de ruit hiervoor helemaal buiten beeld lag, mag
      // het eerste zichtbare stukje meteen de volledige opname gebruiken.
      if (!beste.nu && was && !was.has(beste.sleutel) && (blik || beste.vooruit || loopt)) beste.deel = 1;
      const tijd = Math.min(0.115, dt * interval * (1 + (B.length > 1 ? 0.6 * this.snel : 0)));
      const opname = beste.vooruit ? { ...z, ...beste.vooruit } :
        beste.vast ? { ...z, yaw: beste.yaw, pitch: beste.pitch, rol: beste.rol } : vooruit(z, vorig, beste.vlak, tijd, dt);
      const afstandGlas = Math.max(1, beste.diepte, inprod(beste.vlak, z.oog) - beste.vlak[3]);
      const hoek = vorig ? Math.max(Math.abs(draaiing(z.yaw, vorig.yaw)), Math.abs(z.pitch - vorig.pitch)) : 0;
      // Na omkeren groeit het zichtbare stuk glas. Reserveer binnen
      // dezelfde textuur ruimte voor enkele stappen terug en voor de
      // draaiing tot dit vlak weer aan de beurt is. In rust vervalt die.
      const achteruit = 3.6 * this.pas / afstandGlas - 0.045;
      const draaien = Math.min(loopt ? 0.18 : 0.35, (4 + 2 * B.length) * hoek - 0.02);
      const marge = z.stil ? 0 : Math.min(0.4, Math.max(0, achteruit, draaien));
      const laag = vrijeLaag(B, nu, m.nr);
      if (laag >= 0) {
        this.teken(opname, beste, nu, licht, druk, rem && beste.diepte < 10 ? 110 : Math.max(28, Math.min(105, dt * interval * 900)), MARGE + marge, laag);
        beste.lichtstand = stand;
        beste.beplant = !!m.planten;
        beste.van = [...z.oog];
        this.wanneer = m.nr + interval;
      }
    }
    this.gegevens.fill(0);
    for (const b of B) if (b.nu) {
      const [sterk, over] = mengOpnamen(b, z.oog, aandeel(b, nu, m.nr), this.pas);
      const gewicht = volgSterkte(b, sterk, dt);
      // Drie bits per laag, samen in het bestaande veld stand.x. Bit 6: zie glasbeeld in shaders.js.
      const lagen = b.laag | ((b.vorigeLaag ?? b.laag) << 3) | (m.glasregel?.ruim ? 64 : 0);
      const marge = m.glasregel?.ruim ? Math.round(b.marge * 100) + Math.min(0.99, Math.max(0, b.uit ?? b.marge) / 10) : b.marge;
      this.gegevens.set([...b.vlak, lagen, gewicht, over, marge, ...b.nu, ...b.oud], b.i * 40);
    }
  }

  teken(z, b, nu, licht, druk, duur, ruim, laag) {
    // De stilstaande monsters mogen alleen bij dezelfde uitsnede optellen.
    if (b.ruim !== ruim) b.mee = 0;
    b.ruim = ruim;
    this.bezig = true; this.nr++;
    const { motor: m, w, h } = this, { device } = m;
    const verhouding = m.uit[0] / m.uit[1];
    // Als alleen de kijkrichting wijzigt, kan de vorige uitsnede nog
    // precies passen. Middel dan uitsluitend in diezelfde projectie.
    const blik = b.vast && b.blik ? b.blik : b.kop ? kopBlik(z, b.vlak, verhouding) :
      glasBlik(z, b.rand, b.diepte, (ruim - MARGE) / Math.tan(z.fov * Math.PI / 360));
    b.krap = !b.kop && blik.fov < z.fov;
    if (blik !== b.blik) b.blik = { oog: [...blik.oog], yaw: blik.yaw, pitch: blik.pitch, rol: blik.rol, fov: blik.fov, schuif: blik.schuif };
    // Schaal met de beeldhoek van de uitsnede. Bij inzoomen vanaf
    // dezelfde plek krijgen de ruiten zo ook meer detail.
    const uitsnede = Math.tan(blik.fov * Math.PI / 360) / Math.tan(z.fov * Math.PI / 360);
    // Een lange, dunne rij ruiten bestrijkt soms de hele breedte.
    // Laat het glasoppervlak dan de tekenkosten begrenzen.
    const vulling = Math.min(1, 0.32 + Math.sqrt(b.pixels / (w * h)) * 2.6);
    const deel = b.kop ? Math.max(0.26, Math.min(1, 2.75 * uitsnede)) : Math.min(vulling, 1.12 * uitsnede);
    const schaal = Math.min(m.groot[0] / w, m.groot[1] / h, z.stil ? 1.6 : druk ? 0.85 : 1.2) * deel;
    const breed = Math.max(1, Math.floor(w * schaal)), hoog = Math.max(1, Math.floor(h * schaal));
    const schud = (f, n) => b.mee ? ((b.aantal * f % 1) - 0.5) * 2 / n : 0;
    const cam = glasCamera(blik, b.vlak, verhouding, schud(0.618, breed), schud(0.755, hoog), ruim);
    const enc = device.createCommandEncoder();
    m.tekenRond(enc, z, { ...cam, maat: breed, hoog, perRad: h * deel * cam.f / 2, belichting: z.belichting, binnen: z.licht.weer?.[11] > 0.5, draden: b.mee > 0 });
    const draaien = b.nu && lichtverschil(lichtstand(z.licht), b.lichtstand) < 0.08 && b.beplant === !!m.planten && !b.mee && afstand(b.oog, z.oog) < 0.0001 && Math.abs(licht - b.licht) < 0.08 && Math.abs(z.fov - b.fov) < 0.001;
    const k = new Float32Array(28);
    k.set([...cam.diepte, w, h, 1 / z.belichting, breed, hoog, b.mee, draaien ? 1 : 0]);
    if (draaien) k.set(keer(b.nu, omgekeerd(cam.vp)), 12);
    device.queue.writeBuffer(this.u, 0, k);
    const e = enc.beginRenderPass({ colorAttachments: [{ view: this.lagen[laag], loadOp: 'clear', storeOp: 'store' }] });
    e.setPipeline(this.p);
    e.setBindGroup(0, device.createBindGroup({ layout: this.p.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: this.u } }, { binding: 1, resource: m.kleur.createView() }, { binding: 2, resource: m.diepte.createView() }, { binding: 3, resource: this.lagen[b.nu ? b.laag : (laag ^ 1)] }, { binding: 4, resource: m.lin }] }));
    e.draw(3); e.end();
    for (const { doel, groep } of this.kleiner[laag]) {
      const pas = enc.beginRenderPass({ colorAttachments: [{ view: doel, loadOp: 'clear', storeOp: 'store' }] });
      pas.setPipeline(this.halveer); pas.setBindGroup(0, groep); pas.draw(3); pas.end();
    }
    device.queue.submit([enc.finish()]);
    // Een ruit die nog buiten beeld is, hoeft de lege lucht niet
    // mee te mengen. Op zichtbaar glas blijft de overgang behouden.
    const wissel = !!b.nu && (b.beplant === !!m.planten || this.inBeeld.has(b.sleutel));
    Object.assign(b, { laag, vorigeLaag: b.laag, oud: wissel ? b.nu : cam.vp, nu: cam.vp, op: nu, begin: m.nr, vorigOog: b.oog, duur: wissel ? (z.stil ? 110 : duur) : 0,
      oog: [...z.oog], yaw: z.yaw, pitch: z.pitch, fov: z.fov, rol: z.rol || 0, schuif: [...(z.schuif || [0, 0])], licht, aantal: b.mee ? b.aantal + 1 : 1 });
  }
}
