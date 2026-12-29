// Eén gedeeld spiegelbeeld per zichtbaar glasvlak, ook bij zijgevels en open deuren.
// Kies op schermoppervlak. Werk hoogstens één beeld tegelijk bij en geef ieder beeld
// zijn eigen diepte en camera mee. Zo kan de blik ertussenin blijven bewegen.
import { DWARS, PEIL, VLAK, SPIEGELS } from './shaders.js';
import { een, inprod, keer, kijk, omgekeerd, perspectief, glad } from './wiskunde.js';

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

/** Van de blokjes in het gewone beeld naar de grootste vlakken, gewogen naar de
 *  kijkhoek. Een ruit aan de rand komt en gaat geleidelijk. */
export function glasVoor(motor, oog, vp, perRad, peiling = motor.peiling, inBeeld = null) {
  const rand = [1, -1, 1, -1, Infinity];
  const { keus: k, glasBlokken, stof } = motor, vlakken = new Map(), px = perRad * perRad /
    (Math.hypot(vp[0], vp[4], vp[8]) * Math.hypot(vp[1], vp[5], vp[9]));
  for (let j = 0; j < k.trek.length; j += 3) {
    const g = k.trek[j];
    if (!stof[g].scherp) continue;
    for (let i = k.plekB[g] - k.telB[g]; i < k.plekB[g]; i++) {
      for (const t of glasBlokken.get(k.lijst[i * 2])) {
        const [x, y, z] = t.p, voor = t.nx * oog[0] + t.ny * oog[1] + t.nz * oog[2] - t.d;
        if (Math.abs(voor) < 0.08 || (stof[g].dikte && (t.opp < 0.001 || (voor < 0 && Math.abs(t.ny) < 0.98)))) continue;
        rand[0] = rand[2] = 1; rand[1] = rand[3] = -1;
        let pixels = oppervlakte(t.punten, vp, rand) * px;
        if (!pixels) continue;
        if (peiling && verscholen(peiling, x, y, z)) {
          // Eén roede of een stukje muur mag niet de hele ruit uitschakelen.
          let vrij = 0;
          if (pixels >= 256) {
            for (const q of t.punten) if (!verscholen(peiling, (x + q[0]) / 2, (y + q[1]) / 2, (z + q[2]) / 2)) vrij++;
          }
          pixels *= vrij / 4;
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
          f = { sleutel, vlak: [s * t.nx, s * t.ny, s * t.nz, t.d * s], pixels: 0, rand: rand.slice(0, 4), diepte: rand[4] };
          vlakken.set(sleutel, f);
        } else {
          f.diepte = Math.min(f.diepte, rand[4]);
          f.rand[0] = Math.min(f.rand[0], rand[0]); f.rand[1] = Math.max(f.rand[1], rand[1]);
          f.rand[2] = Math.min(f.rand[2], rand[2]); f.rand[3] = Math.max(f.rand[3], rand[3]);
        }
        f.pixels += pixels;
      }
    }
  }
  return [...vlakken.values()].filter((f) => f.pixels > 64);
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

const BEREIK = 2.2;                  // m vanaf het oog van de spiegelopname
const OVER = 0.26, RONDEN = 8;       // s om een vlak in te laten vloeien, aantal monsters bij stilstand
// Ook bij een lange beeldtijd minstens één tussenstand. Een lopende overgang
// moet klaar zijn voordat de oude laag opnieuw mag worden beschreven.
const aandeel = (b, nu, nr) => b.duur ? glad(Math.min((nu - b.op) / b.duur, (nr - b.begin) / 2), 0, 1) : 1;
const afstand = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
const draaiing = (a, b) => Math.atan2(Math.sin(a - b), Math.cos(a - b));

// Het midden van de overgang ligt enkele beelden in de toekomst. Zet de
// spiegelcamera een stukje vooruit langs de beweging, zodat de twee opnamen
// het huidige oog omsluiten. De straal in de ruit blijft die van het echte oog.
export function vooruit(z, vorig, vlak, tijd, dt) {
  if (!vorig || z.stil || z.meteen || dt <= 0 || dt > 0.09) return z;
  const stap = afstand(z.oog, vorig.oog);
  if (stap > 0.45) return z;
  const f = Math.min(4, tijd / dt);
  // Voorspel nooit dwars door het glas heen, ook bij het rennen.
  const nadert = inprod(vlak, vorig.oog) - inprod(vlak, z.oog);
  // Tijdens een snelle vlucht ligt het volgende beeld verder vooruit.
  // Houd bij de ruit zelf de kleine marge van de loopbeweging.
  const ruimte = Math.max(0.32, Math.min(1.04, (inprod(vlak, z.oog) - vlak[3]) * 0.18));
  const t = Math.min(f, ruimte / Math.max(1e-6, stap), nadert > 0 ? Math.max(0, (inprod(vlak, z.oog) - vlak[3] - 0.08) / nadert) : Infinity);
  const oog = z.oog.map((v, i) => v + (v - vorig.oog[i]) * t);
  const verder = (v, was) => v + Math.max(-0.09, Math.min(0.09, draaiing(v, was) * f));
  return { ...z, oog, yaw: verder(z.yaw, vorig.yaw), pitch: verder(z.pitch, vorig.pitch) };
}

// Bij draaien op één plek blijft dezelfde wereldstraal door dezelfde ruit
// gaan. Spiegel de vier hoeken van het zichtbare stuk in de oude camera.
// Binnen de marge kan zelfs de fijn opgebouwde opname blijven staan.
export function gedekt(b, rand, terug) {
  const m = b.nu, [nx, ny, nz] = b.vlak;
  for (let i = 0; i < 4; i++) {
    const u = rand[i & 1], v = rand[2 + (i >> 1)];
    const x = terug[0] * u + terug[4] * v + terug[12], y = terug[1] * u + terug[5] * v + terug[13], z = terug[2] * u + terug[6] * v + terug[14];
    const d = 2 * (nx * x + ny * y + nz * z), a = x - d * nx, h = y - d * ny, c = z - d * nz;
    const w = (m[3] * a + m[7] * h + m[11] * c) * 0.91;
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
  const geldig = (p) => Math.min(1, Math.max(0, (BEREIK - afstand(p, oog) / nabij) / uitloop));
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

export class Rondkijk {
  static async maak(motor, N) {
    const x = new Rondkijk(), { device } = motor, module = device.createShaderModule({ code: KLAAR });
    x.p = await device.createRenderPipelineAsync({ layout: 'auto', vertex: { module, entryPoint: 'vs' }, fragment: { module, entryPoint: 'fs', targets: [{ format: 'rgba16float' }] } });
    x.u = device.createBuffer({ size: 112, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
    Object.assign(x, { motor, N, vorige: performance.now(), nr: 0, wanneer: 0, gegevens: new Float32Array(SPIEGELS * 40) });
    return x;
  }
  maat() {
    const { motor: m, N } = this, [B, H] = m.groot;
    // Zonder levend weer past dit binnen het vroegere budget van het
    // scherpe perronbeeld (6 MB). Met weer binnen dat van de twee kubussen.
    const budget = m.weerlicht ? N : 352;
    const deel = Math.min(0.64, budget / Math.sqrt(B * H)), w = Math.max(1, Math.floor(B * deel)), h = Math.max(1, Math.floor(H * deel));
    if (this.w === w && this.h === h) return;
    this.w = w; this.h = h; this.bytes = w * h * SPIEGELS * 16;
    this.tex?.destroy();
    this.tex = m.device.createTexture({ size: [w, h, SPIEGELS * 2], format: 'rgba16float', usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.RENDER_ATTACHMENT });
    this.lagen = Array.from({ length: SPIEGELS * 2 }, (_, i) => this.tex.createView({ dimension: '2d', baseArrayLayer: i, arrayLayerCount: 1 }));
    this.beelden = [];
    m.nieuweGroepen();
  }
  /** Eerst de kandidaten van de gewone camera, dan ten hoogste één opname.
   *  De rest leest door uit zijn vorige opname. Bij wisselen van vlak dooft
   *  het oude eerst uit, zodat nooit een andere gevel in één keer verschijnt. */
  stap(z, vp, perRad) {
    const m = this.motor, nu = performance.now(), dt = Math.min(0.1, (nu - this.vorige) / 1000);
    this.vorige = nu; this.bezig = false;
    if (z.meteen || this.levend !== !!m.weerlicht) this.beelden.length = 0;
    this.levend = !!m.weerlicht;
    const vorig = this.stand;
    this.stand = z.meteen ? null : { oog: [...z.oog], yaw: z.yaw, pitch: z.pitch };
    const B = this.beelden, L = z.licht;
    const licht = Math.log2(Math.max(1e-6, L.hemelVlak[1] * L.hemelDeel[1] + L.zonKleur[1] * L.zonDeel));
    // Schat de snelheid in meters per seconde. Een afzonderlijk traag
    // beeld mag de schermreflectie niet steeds aan- en uitzetten.
    const stap = vorig ? afstand(vorig.oog, z.oog) : 0;
    const vaart = Math.min(30, stap / Math.max(0.005, dt));
    const gedempt = this.vaart || 0;
    this.vaart = z.meteen ? 0 : gedempt + (vaart - gedempt) * (1 - Math.exp(-dt / 0.09));
    this.snel = glad(this.vaart, 3.5, 10);
    // De afgelegde afstand per beeld bepaalt of de drie opnamen op tijd
    // ververst kunnen worden. Eén lang beeld mag die grens niet verleggen.
    const pas = this.pas || 0;
    this.pas = z.meteen ? 0 : pas + (Math.min(0.65, stap) - pas) * (1 - Math.exp(-dt / 0.11));
    if (this.druk && this.pas > 0.19) this.krapTot = nu + 350;
    const peiling = m.peiling;
    const vers = !z.meteen && peiling && (!peiling.oog || afstand(peiling.oog, z.oog) < 0.65);
    const inBeeld = this.inBeeld ||= new Set();
    inBeeld.clear();
    const lijst = glasVoor(m, z.oog, vp, perRad, vers ? peiling : null, inBeeld);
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
    // Een achterliggende gevel kan door de ruit heen nog te zien zijn.
    // Kleine vlakken hoeven daarvoor geen extra tekening van het station.
    lijst.sort((a, b) => b.pixels - a.pixels);
    const grens = Math.max(256, Math.min(8000, (lijst[0]?.pixels || 0) * 0.07));
    // Een derde, kleine spiegel die onderweg steeds te laat zou zijn
    // vloeit uit. Zijn omgeving blijft zichtbaar en de vrijgekomen beurt
    // gaat naar de twee grootste ruiten.
    const aantal = this.pas > 0.12 && nu < this.krapTot ? 2 : SPIEGELS;
    const wil = lijst.filter((f) => f.pixels > grens).slice(0, aantal);
    const wacht = wil.find((f) => !B.some((b) => b.sleutel === f.sleutel));
    for (let i = B.length - 1; i >= 0; i--) {
      const b = B[i], f = wil.find((v) => b.sleutel === v.sleutel);
      if (f) continue;
      // Geef bij het terugdraaien de plaats van een verdwenen ruit
      // vrij zodra een andere gevel hem nodig heeft. Een opname die te
      // ver weg ligt telt ook bij een volle overgang niet meer mee.
      const vrij = wacht && B.length >= SPIEGELS && b.buiten >= 2 && wacht.pixels > b.pixels;
      if (vrij || (b.nu && afstand(b.oog, z.oog) >= BEREIK && aandeel(b, nu, m.nr) === 1)) {
        B.splice(i, 1);
        continue;
      }
      if (b.gemist > 0 && b.gemist < 0.12 && b.nu) continue;
      if ((b.deel = Math.max(0, b.deel - dt / OVER)) === 0) B.splice(i, 1);
    }
    for (const f of wil) {
      if (B.length >= SPIEGELS || B.some((b) => b.sleutel === f.sleutel)) continue;
      let i = 0; while (B.some((b) => b.i === i)) i++;
      B.push({ ...f, i, gemist: 0, laag: 2 * i, deel: 0, aantal: 0 });
    }
    // Als je alleen draait, klopt de bestaande projectie tot aan de marge.
    // Lopen geeft voorrang aan de grootste ruiten en aan wat het langst wacht.
    // Laat één dure tekening niet meteen het detailniveau van alle
    // spiegelbeelden veranderen. Gebruik aparte grenzen voor op- en afschalen.
    const ms = m.meting.gpu;
    this.belasting ||= ms;
    this.belasting += (ms - this.belasting) * (1 - Math.exp(-dt / 0.25));
    const druk = this.druk = this.druk ? this.belasting > 10 || z.schaal < 0.71 : this.belasting > 12 || z.schaal < 0.65;
    const loopt = stap > 0.012;
    const ruimte = this.belasting + (m.meting.delen?.rond || 0) < 14;
    const interval = loopt && ruimte && !druk && this.N > 512 ? 2 : druk ? 4 : 3;
    let beste, terug, score = 0;
    for (const b of B) {
      const zichtbaar = wil.find((f) => b.sleutel === f.sleutel);
      if (!zichtbaar) continue;
      if (b.nu) b.deel = Math.min(1, b.deel + dt / OVER);
      const ver = b.nu ? afstand(b.oog, z.oog) : Infinity;
      const draai = b.nu ? Math.max(Math.abs(z.pitch - b.pitch), Math.abs(draaiing(z.yaw, b.yaw)), Math.abs(z.fov - b.fov) / 60, Math.abs((z.rol || 0) - b.rol)) : Infinity;
      const leeftijd = (nu - b.op) / 1000, verschil = Math.abs(licht - b.licht);
      const vast = ver < 0.0001 && Math.abs(z.fov - b.fov) < 0.001 && b.schuif.every((v, i) => v === (z.schuif?.[i] || 0)) &&
        (draai < 0.0001 || gedekt(b, zichtbaar.rand, terug ||= omgekeerd(vp)));
      const zelfde = vast && verschil < 0.08;
      // Meet de stap vanaf de vorige werkelijke positie. Op het
      // voorspelde punt moet de volgende opname juist alweer beginnen.
      const nodig = !b.nu || afstand(b.van || b.oog, z.oog) > 0.018 || (!vast && draai > 0.085) || verschil > 0.08 || (this.levend && leeftijd > 1) || (z.stil && (!zelfde || b.aantal < RONDEN));
      // Bij stilstand is de vorige opname al in dezelfde projectie
      // meegemiddeld. Laat bij vertrek diezelfde details niet nog 110 ms
      // een laag bezet houden. Twee verschillende blikken vloeien wel uit.
      if (loopt && b.aantal > 1) b.duur = 0;
      if (!nodig || aandeel(b, nu, m.nr) < 1) continue;
      // Geef tijdens een snelle passage een groot raam voorrang boven
      // achterliggend glas dat slechts een klein stukje van het beeld vult.
      const haast = loopt && ver > 0.48 && b.pixels > 0.35 * lijst[0].pixels;
      const waarde = (haast ? 1.8 : 1) * (b.nu ? leeftijd * (1 + Math.min(4, ver * 10 + draai * 10 + verschil)) : 2) * Math.sqrt(Math.min(1e6, b.pixels));
      if (waarde > score) { beste = b; score = waarde; b.vast = vast; b.mee = zelfde && z.stil ? Math.min(0.8, b.aantal / (b.aantal + 1)) : 0; }
    }
    if (!z.meteen && beste && (m.nr >= this.wanneer || !beste.nu) && (z.schaduwKaart < 0 || !beste.nu || m.nr > this.wanneer + 2)) {
      const blik = beste.vast ? { ...z, yaw: beste.yaw, pitch: beste.pitch, rol: beste.rol } : vooruit(z, vorig, beste.vlak, Math.min(0.115, dt * interval * (1 + (B.length > 1 ? 0.6 * this.snel : 0))), dt);
      const afstandGlas = Math.max(1, beste.diepte, inprod(beste.vlak, z.oog) - beste.vlak[3]);
      const hoek = vorig ? Math.max(Math.abs(draaiing(z.yaw, vorig.yaw)), Math.abs(z.pitch - vorig.pitch)) : 0;
      // Na omkeren groeit het zichtbare stuk glas. Reserveer binnen
      // dezelfde textuur ruimte voor enkele stappen terug en voor de
      // draaiing tot dit vlak weer aan de beurt is. In rust vervalt die.
      const achteruit = 3.6 * this.pas / afstandGlas - 0.045;
      const draaien = Math.min(0.18, (4 + 2 * B.length) * hoek - 0.02);
      const marge = z.stil ? 0 : Math.min(0.4, Math.max(0, achteruit, draaien));
      this.teken(blik, beste, nu, licht, druk, Math.max(28, Math.min(105, dt * interval * 900)), MARGE + marge);
      beste.van = [...z.oog];
      this.wanneer = m.nr + interval;
    }
    this.gegevens.fill(0);
    for (const b of B) if (b.nu) {
      const [sterk, over] = mengOpnamen(b, z.oog, aandeel(b, nu, m.nr), this.pas);
      const gewicht = volgSterkte(b, sterk, dt);
      this.gegevens.set([...b.vlak, b.laag, gewicht, over, 0, ...b.nu, ...b.oud], b.i * 40);
    }
  }

  teken(z, b, nu, licht, druk, duur, ruim) {
    // De stilstaande monsters mogen alleen bij dezelfde uitsnede optellen.
    if (b.ruim !== ruim) b.mee = 0;
    b.ruim = ruim;
    this.bezig = true; this.nr++;
    const { motor: m, w, h } = this, { device } = m;
    const schaal = Math.min(m.groot[0] / w, m.groot[1] / h, z.stil ? 1.6 : druk ? 0.85 : 1.2);
    const breed = Math.max(1, Math.floor(w * schaal)), hoog = Math.max(1, Math.floor(h * schaal));
    const schud = (f, n) => b.mee ? ((b.aantal * f % 1) - 0.5) * 2 / n : 0;
    const cam = glasCamera(z, b.vlak, m.uit[0] / m.uit[1], schud(0.618, breed), schud(0.755, hoog), ruim);
    const enc = device.createCommandEncoder();
    m.tekenRond(enc, z, { ...cam, maat: breed, hoog, perRad: h * cam.f / 2, belichting: z.belichting, binnen: z.licht.weer?.[11] > 0.5, draden: b.mee > 0 });
    const draaien = b.nu && !b.mee && afstand(b.oog, z.oog) < 0.0001 && Math.abs(licht - b.licht) < 0.08 && Math.abs(z.fov - b.fov) < 0.001;
    const k = new Float32Array(28);
    k.set([...cam.diepte, w, h, 1 / z.belichting, breed, hoog, b.mee, draaien ? 1 : 0]);
    if (draaien) k.set(keer(b.nu, omgekeerd(cam.vp)), 12);
    device.queue.writeBuffer(this.u, 0, k);
    const laag = b.laag ^ 1, e = enc.beginRenderPass({ colorAttachments: [{ view: this.lagen[laag], loadOp: 'clear', storeOp: 'store' }] });
    e.setPipeline(this.p);
    e.setBindGroup(0, device.createBindGroup({ layout: this.p.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: this.u } }, { binding: 1, resource: m.kleur.createView() }, { binding: 2, resource: m.diepte.createView() }, { binding: 3, resource: this.lagen[b.laag] }, { binding: 4, resource: m.lin }] }));
    e.draw(3); e.end(); device.queue.submit([enc.finish()]);
    const wissel = !!b.nu;
    Object.assign(b, { laag, oud: wissel ? b.nu : cam.vp, nu: cam.vp, op: nu, begin: m.nr, vorigOog: b.oog, duur: wissel ? (z.stil ? 110 : duur) : 0,
      oog: [...z.oog], yaw: z.yaw, pitch: z.pitch, fov: z.fov, rol: z.rol || 0, schuif: [...(z.schuif || [0, 0])], licht, aantal: b.mee ? b.aantal + 1 : 1 });
  }
}
