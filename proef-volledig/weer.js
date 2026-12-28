// Zon, maan en weer als getallen: waar de zon staat en hoe de lucht eraan toe is. Zuivere functies, zonder videokaart en zonder pagina,
// dus los te toetsen (gereedschap/weerproef/toets.mjs) en later per plek in de stad op te vragen.
import { getMoonIllumination, getMoonPosition, getPosition } from './lib/suncalc.js?v=my7i0muk';

/** Het station, en de richting van de lengteas (graden vanaf het noorden, met de klok mee; [ligging].lengteas_graden in gebouw.toml).
 *  In de kijker loopt x langs die as en wijst z naar het plein, 90 graden verder. */
export const PLEK = { breedte: 51.8434, lengte: 5.8532, as: 14 };
const RAD = Math.PI / 180, klem = (x, a, b) => Math.min(b, Math.max(a, x)), meng = (a, b, t) => a + (b - a) * t;
export const glad = (x, a, b) => { const t = klem((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };

/** Azimut en hoogte (graden) naar een richting in de assen van de kijker. */
export function richting(azimut, hoogte, as = PLEK.as) {
  const a = (azimut - as) * RAD, h = hoogte * RAD;
  return [Math.cos(a) * Math.cos(h), Math.sin(h), Math.sin(a) * Math.cos(h)];
}
/** En terug: { azimut, hoogte }. */
export function stand([x, y, z], as = PLEK.as) {
  return { azimut: (((Math.atan2(z, x) / RAD + as) % 360) + 360) % 360, hoogte: Math.asin(klem(y, -1, 1)) / RAD };
}
const NU = new Intl.DateTimeFormat('nl-NL', { timeZone: 'Europe/Amsterdam', hour: 'numeric', minute: 'numeric', hourCycle: 'h23' });
/** Hoe laat het dan in Nijmegen is, in minuten na middernacht. Tot mei 1940 gold de Amsterdamse Tijd, 20 minuten voor op UTC (in de zomer nog een uur
 *  meer; die laten we weg). Zelf gerekend, want niet elke browser kent die tijd. */
export function plaatselijk(tijd) {
  if (tijd.getUTCFullYear() < 1940) return (((+tijd / 60000 + 20) % 1440) + 1440) % 1440;
  const d = Object.fromEntries(NU.formatToParts(tijd).map((p) => [p.type, +p.value]));
  return d.hour * 60 + d.minute;
}
/** Zon en maan op een tijdstip (Date, dus UTC: zomertijd en winteruur zijn dan al verwerkt). */
export function hemellichamen(tijd, plek = PLEK) {
  const z = getPosition(tijd, plek.breedte, plek.lengte), m = getMoonPosition(tijd, plek.breedte, plek.lengte);
  return {
    zon: { azimut: z.azimuth, hoogte: z.altitude, richting: richting(z.azimuth, z.altitude, plek.as) },
    maan: { azimut: m.azimuth, hoogte: m.altitude, richting: richting(m.azimuth, m.altitude, plek.as), deel: getMoonIllumination(tijd).fraction },
  };
}

// Elke soort weer is een rij getallen, zodat elke overgang vanzelf een geldig weer is.
//   dek: deel van de lucht met wolken; dikte: hoe dicht en hoog ze zijn; sluier: hoge ijswolken; stof: stof en vocht in de lucht (1 = gewone
//   schone lucht); mist: hoe snel de verte verdwijnt (per km); regen: mm per uur; wind: m/s; voet: hoe hoog de onderkant van de wolken hangt (km).
//   Hoe nat de straat is volgt daaruit (water, hieronder). Lage wolken trekken bij dezelfde wind sneller voorbij: bij opklaring is dat goed te zien.
export const SOORTEN = {
  helder: { dek: 0.0, dikte: 0.3, sluier: 0.25, stof: 1.0, mist: 0.02, regen: 0, wind: 3, voet: 1.3 },
  licht: { dek: 0.42, dikte: 0.5, sluier: 0.35, stof: 1.0, mist: 0.03, regen: 0, wind: 5, voet: 1.3 },
  zwaar: { dek: 1.0, dikte: 0.75, sluier: 0, stof: 1.2, mist: 0.08, regen: 0, wind: 6, voet: 1.3 },
  mist: { dek: 0.75, dikte: 0.35, sluier: 0, stof: 2.5, mist: 6, regen: 0, wind: 1, voet: 1.3 },
  regen: { dek: 1.0, dikte: 1.0, sluier: 0, stof: 1.4, mist: 0.35, regen: 4, wind: 8, voet: 1.3 },
  opklaring: { dek: 0.38, dikte: 0.8, sluier: 0.15, stof: 0.8, mist: 0.03, regen: 0, wind: 7, voet: 0.5 },
};
export const GRENS = { dek: [0, 1], dikte: [0.1, 1], sluier: [0, 1], stof: [0.3, 6], mist: [0.005, 20], regen: [0, 20], wind: [0, 25], voet: [0.3, 2.5] };

/** Halverwege twee soorten weer. Mist en stof gaan als verhouding: van 0,02 naar 6 is halverwege 0,35 en geen 3. */
export function meng2(a, b, t) {
  return Object.fromEntries(Object.entries(GRENS).map(([k, [laag, hoog]]) => [k, klem(k === 'mist' || k === 'stof' ? Math.exp(meng(Math.log(a[k]), Math.log(b[k]), t)) : meng(a[k], b[k], t), laag, hoog)]));
}
/** Laat het weer naar een doel lopen. tel: na hoeveel seconden 63% van het verschil weg is. */
export function stap(nu, doel, dt, tel = 8) {
  return meng2(nu, doel, 1 - Math.exp(-dt / tel));
}

// ---------------------------------------------------------------- water op straat
/** Eén wind voor alles: wolken, hun schaduw, regen, bomen en gras. `wind` in het weer is die op 10 m hoogte (m/s), uit het zuidwesten zoals meestal
 *  in Nederland. Op wolkenhoogte remt de grond niet: daar waait het ruim twee keer zo hard, en 25 graden verder met de klok mee. Vuistregels, geen
 *  metingen (C). klim: zo snel verandert een wolk van vorm, als de snelheid waarmee lucht erin stijgt (m/s). */
export const WIND = { uit: 225, hoog: 2.2, draai: 25, klim: 1 };
export function wind(weer) {
  const g = richting(WIND.uit + 180, 0), h = richting(WIND.uit + 180 + WIND.draai, 0), v = weer.wind;
  return { grond: [g[0] * v, g[2] * v], hoog: [h[0] * v * WIND.hoog, h[2] * v * WIND.hoog] };
}
/** Hoeveel er op straat blijft staan (mm): een laagje op de stenen, en daarna de kuilen. Wat er nog bij komt loopt weg. Een keuze op het oog (C). */
export const WATER = { laag: 0.4, plas: 3, haast: 60 };        // haast: nat worden en drogen gaat zoveel keer sneller dan in het echt, anders ziet niemand het
/** Water op straat (mm), dt seconden later. Regen vult eerst het laagje en dan de plassen; drogen gaat andersom, dus plassen blijven het langst.
 *  zon: de sinus van de zonshoogte, maal het deel dat door de wolken komt. */
export function water({ laag = 0, plas = 0 } = {}, weer, zon, dt) {
  const uur = (dt * WATER.haast) / 3600, komt = weer.regen * uur;
  const droogt = weer.regen > 0.05 ? 0 : (0.04 + 0.35 * klem(zon, 0, 1) + 0.02 * weer.wind) * (weer.mist > 1 ? 0.1 : 1) * uur;
  const vol = laag + komt, over = Math.max(0, vol - WATER.laag), nat = Math.min(vol, WATER.laag);
  // het laagje eerst; wat er dan nog verdampt gaat van de plassen af, die ook zelf al wat verliezen
  const weg = Math.min(nat, droogt), rest = droogt - weg;
  return { laag: nat - weg, plas: klem(plas + over - rest - weg * 0.25, 0, WATER.plas) };
}
/** Voor de shaders: hoe nat de stenen zijn en hoe vol de plassen staan, van 0 tot 1. Mist maakt stenen klam, zonder plassen. */
export function natheid({ laag, plas }, weer) {
  return { stenen: Math.max(glad(laag, 0, WATER.laag), 0.35 * glad(Math.log10(Math.max(weer.mist, 1e-3)), -0.3, 0.8)), plassen: glad(plas, 0, WATER.plas) };
}

// ---------------------------------------------------------------- de dampkring, voor de kleur van de zon
/** Hoeveel licht ozon tegenhoudt (rood, groen, blauw, per km). De bibliotheek rekent voor rood met 680 nm, en daar doet ozon weinig. Het rood van een scherm
 *  ligt rond 610 nm, waar ozon het sterkst is. Met het oude getal bleef er na zonsondergang rood over in de blauwe lucht, en dat geeft paars. Rood en groen
 *  passen zo bij een berekening met 48 golflengten (LOGBOEK_THREE.md, 27 december 2026). */
export const OZON = [0.0025, 0.00185, 0.000085];
/** De lucht zoals webgpu-sky-atmosphere hem wil hebben. Stof schaalt de verstrooiing aan deeltjes. */
export function dampkring(basis, stof) {
  const s = (rij) => rij.map((x) => x * stof);
  return { ...basis, absorption: { ...basis.absorption, extinction: OZON }, mie: { ...basis.mie, scattering: s(basis.mie.scattering), extinction: s(basis.mie.extinction) } };
}
/** Welk deel van het zonlicht door de dampkring komt (rood, groen, blauw), voor wie op `hoog` km staat. Ook net onder de horizon. */
export function doorDampkring(lucht, hoogte, hoog = 0.05) {
  const R = lucht.bottomRadius, top = R + lucht.height, r = R + hoog, mu = Math.sin(hoogte * RAD);
  const grond = r * r * (mu * mu - 1) + R * R;
  if (mu < 0 && grond > 0) return [0, 0, 0];
  const eind = -r * mu + Math.sqrt(Math.max(0, r * r * (mu * mu - 1) + top * top)), n = 64, d = [0, 0, 0], o = lucht.absorption;
  for (let i = 0; i < n; i++) {
    // kleine stappen dichtbij, waar de lucht dik is
    const a = eind * (i / n) ** 2, b = eind * ((i + 1) / n) ** 2, t = (a + b) / 2, h = Math.max(0, Math.sqrt(r * r + t * t + 2 * r * mu * t) - R), l = h < o.layer0.height ? o.layer0 : o.layer1;
    const ray = Math.exp(h * lucht.rayleigh.densityExpScale), mie = Math.exp(h * lucht.mie.densityExpScale), oz = klem(l.linearTerm * h + l.constantTerm, 0, 1);
    for (let k = 0; k < 3; k++) d[k] += (b - a) * (lucht.rayleigh.scattering[k] * ray + lucht.mie.extinction[k] * mie + o.extinction[k] * oz);
  }
  return d.map((x) => Math.exp(-x));
}
/** Hoeveel van een lage zon er onder de wolken komt. Een gesloten dek heeft geen gat aan de horizon waar hij doorheen kan; bij losse wolken en een
 *  opklaring wel. Van 55 tot 90% bewolkt loopt het over, en vanaf 10 graden telt de zon weer vol mee. Keuzes op het oog (C). */
export const onderDek = (dek, hoogte) => 1 - glad(dek, 0.55, 0.9) * (1 - glad(hoogte, 0, 10));
/** Welk deel van de zonneschijf boven de horizon uitkomt. */
export const schijf = (hoogte) => glad(hoogte, -0.27, 0.27);
