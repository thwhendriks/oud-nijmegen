// Maakt de site van de three.js-kijker uit de uitvoer van bouw.py -- --three.
//
//   node gebouwen/G0228_station/three/gereedschap/pak.mjs            (alles)
//   node gebouwen/G0228_station/three/gereedschap/pak.mjs --alleen-web  (alleen pagina en code: snel)
//   node gebouwen/G0228_station/three/gereedschap/pak.mjs --alleen-modellen  (pagina, code en modellen)
//   node gebouwen/G0228_station/three/gereedschap/pak.mjs --alleen-planten   (pagina, code, bomen en gras)
//
// In:  three/uit/ (scene.json, *.glb met Draco, tex/*.png, spiegel_*.hdr)
// Uit: three/site/ = de inhoud van de map three/ op de branch gh-pages.
//   - modellen: Draco eruit, EXT_meshopt_compression erin (sneller uitpakken in de browser), gekwantiseerd
//   - detailniveaus per blok (niveaus.mjs) voor grote groepen: alle niveaus in de lijst met driehoeken van het
//     model, en wat de kijker nodig heeft om te kiezen in <model>.niveaus.bin
//   - texturen: KTX2 met mipmaps (ETC1S voor kleur en licht, UASTC voor reliëf): blijven op de videokaart gecomprimeerd
//     in twee maten: tex/ (vol) en tex_licht/ (half, voor telefoons). De lichtkaart van de zon (lm_*_zon) is
//     weerkaatst licht zonder scherpe randen: die gaat voor telefoons nog eens half zo groot (textuurgeheugen)
//   - three.js 0.188.0 uit node_modules, alleen de bestanden die de kijker gebruikt
//   - de beelden onder de kijker (three/uit/beelden, van gereedschap/beelden.sh) als JPEG in site/beelden
//   - met THREE_FILM=1: de film die speelt tijdens het laden, uit three/uit/film (van film/maak.sh). Zonder die vlag komt er geen
//     film in de site: er zitten archieffoto's in, en of die openbaar online gaan beslist de gebruiker
import { execFileSync } from 'node:child_process';
import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, realpathSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { planten } from './planten.mjs';

const HIER = dirname(fileURLToPath(import.meta.url));
const THREE_MAP = join(HIER, '..');
// THREE_UIT en THREE_SITE: andere mappen, voor een proef naast de gewone site
const UIT = process.env.THREE_UIT ? resolve(process.env.THREE_UIT) : join(THREE_MAP, 'uit');
const SITE = process.env.THREE_SITE ? resolve(process.env.THREE_SITE) : join(THREE_MAP, 'site');
// De eigen bak voor telefoons (THREE_TELEFOON=1), als die er is; anders komt de lichte versie uit dezelfde bak
const TELEFOON = process.env.THREE_UIT_TELEFOON ? resolve(process.env.THREE_UIT_TELEFOON) : join(THREE_MAP, 'uit_telefoon');
const LICHT = existsSync(join(TELEFOON, 'scene.json')) ? TELEFOON : UIT;
const WEB = join(THREE_MAP, 'web');
const NM = join(HIER, 'node_modules');
const alleenWeb = process.argv.includes('--alleen-web');

function kopieerWeb() {
  mkdirSync(SITE, { recursive: true });
  rmSync(join(SITE, 'film'), { recursive: true, force: true });      // een film van een vorige keer blijft niet ongemerkt staan
  // volledig/ is een eigen pagina met eigen data: die zet delen.mjs erbij
  for (const f of readdirSync(WEB)) if (f !== 'volledig') cpSync(join(WEB, f), join(SITE, f), { recursive: true });
  // three.js: vaste versie uit package.json
  const T = join(NM, 'three');
  const L = join(SITE, 'lib', 'three');
  mkdirSync(join(L, 'build'), { recursive: true });
  for (const f of ['three.module.js', 'three.core.js']) cpSync(join(T, 'build', f), join(L, 'build', f));
  // de modules die de kijker gebruikt, plus alles wat die zelf importeren
  const jsm = new Set(['libs/basis/basis_transcoder.js', 'libs/basis/basis_transcoder.wasm']);
  const rij = ['loaders/GLTFLoader.js', 'loaders/KTX2Loader.js', 'loaders/HDRLoader.js', 'libs/meshopt_decoder.module.js'];
  while (rij.length) {
    const f = rij.pop();
    if (jsm.has(f)) continue;
    jsm.add(f);
    const tekst = readFileSync(join(T, 'examples/jsm', f), 'utf8');
    for (const [, pad] of tekst.matchAll(/from\s+'(\.[^']+)'/g)) rij.push(join(dirname(f), pad));
  }
  for (const f of jsm) {
    mkdirSync(dirname(join(L, 'examples/jsm', f)), { recursive: true });
    cpSync(join(T, 'examples/jsm', f), join(L, 'examples/jsm', f));
  }
  cpSync(join(T, 'LICENSE'), join(L, 'LICENSE'));
  const versie = JSON.parse(readFileSync(join(T, 'package.json'), 'utf8')).version;
  writeFileSync(join(L, 'VERSIE'), versie + '\n');
  // een nieuwe versie van de kijker moet niet uit de cache van de browser komen
  const pagina = join(SITE, 'index.html');
  const v = Date.now().toString(36);
  writeFileSync(pagina, readFileSync(pagina, 'utf8').replace('<html ', `<html data-versie="${v}" `)
    .replace('src="./kijker.js"', `src="./kijker.js?v=${v}"`).replace('src="./beelden.js"', `src="./beelden.js?v=${v}"`)
    .replace(/src="(beelden\/[^"?]+)"/g, `src="$1?v=${v}"`)
    .replace('src="./film/speler.js"', `src="./film/speler.js?v=${v}"`).replace('href="./film/speler.css"', `href="./film/speler.css?v=${v}"`)
    .replace('<html ', film() ? '<html data-film ' : '<html '));
  const speler = join(SITE, 'film', 'speler.js');
  writeFileSync(speler, readFileSync(speler, 'utf8').replace("from './gegevens.js'", `from './gegevens.js?v=${v}'`));
  const kijker = join(SITE, 'kijker.js');       // ook de eigen modules; het model en de texturen doet de kijker zelf (VERSIE)
  writeFileSync(kijker, readFileSync(kijker, 'utf8').replace(/from '(\.\/(?:niveaus|planten|film\/speler)\.js)'/g, `from '$1?v=${v}'`));
  writeFileSync(join(SITE, 'versie.txt'), v + '\n');
}

// De film (film/maak.sh zet hem in three/uit/film): video's, foto, letters en gegevens. Geeft terug of hij erbij zit.
function film() {
  if (process.env.THREE_FILM !== '1') return false;
  const bron = process.env.THREE_FILM_UIT ? resolve(process.env.THREE_FILM_UIT) : join(THREE_MAP, 'uit', 'film');
  if (!existsSync(join(bron, 'gegevens.js'))) throw new Error(`THREE_FILM=1, maar er staat geen film in ${bron}: draai eerst film/maak.sh`);
  cpSync(bron, join(SITE, 'film'), { recursive: true });
  return true;
}

async function modellen() {
  const { NodeIO } = await import('@gltf-transform/core');
  const { ALL_EXTENSIONS } = await import('@gltf-transform/extensions');
  const { dedup, prune, quantize, reorder } = await import('@gltf-transform/functions');
  const { EXTMeshoptCompression } = await import('@gltf-transform/extensions');
  const { maakNiveaus, bijFout, klaar, zelfdePlek, losseStukken } = await import('./niveaus.mjs');
  await klaar;
  const draco3d = (await import('draco3dgltf')).default;
  const { MeshoptEncoder } = await import('meshoptimizer');
  await MeshoptEncoder.ready;
  const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({
    'draco3d.decoder': await draco3d.createDecoderModule(),
    'meshopt.encoder': MeshoptEncoder,
  });
  mkdirSync(join(SITE, 'data'), { recursive: true });
  for (const f of readdirSync(UIT).filter((f) => f.endsWith('.glb'))) {
    const map = f.includes('_licht') ? LICHT : UIT;
    const manifest = JSON.parse(readFileSync(join(map, 'scene.json'), 'utf8')), detail = manifest.detail || {};
    const doc = await io.read(join(map, f));
    for (const e of doc.getRoot().listExtensionsUsed()) if (e.extensionName === 'KHR_draco_mesh_compression') e.dispose();
    slank(doc, manifest);
    letters(doc, manifest, { zelfdePlek, losseStukken });
    if (f.startsWith('binnen')) zwarteHoeken(doc, manifest);
    // Zoals meshopt() van gltf-transform, met de blokken ertussen: na het kwantiseren (dan passen ze op de
    // hoekpunten zoals de kijker ze krijgt) en zonder daarna nog te herschikken.
    await doc.transform(dedup(), prune({ keepAttributes: true, keepLeaves: true }), reorder({ encoder: MeshoptEncoder, target: 'size' }),
      quantize({ pattern: /.*/, patternTargets: /.*/, quantizePosition: 16, quantizeTexcoord: 16, quantizeNormal: 10, quantizeColor: 10, quantizeGeneric: 12 }));
    niveaus(doc, f, { maakNiveaus, bijFout, detail });
    doc.createExtension(EXTMeshoptCompression).setRequired(true).setEncoderOptions({ method: EXTMeshoptCompression.EncoderMethod.QUANTIZE });
    await io.write(join(SITE, 'data', f), doc);
    const a = statSync(join(map, f)).size, b = statSync(join(SITE, 'data', f)).size;
    console.log(`model ${f}: ${(a / 1e6).toFixed(2)} -> ${(b / 1e6).toFixed(2)} MB`);
  }
}

// Weg wat de kijker niet gebruikt en niemand ziet: textuurcoördinaten van materialen zonder textuur, en van de
// andere alles wat fijner is dan een halve millimeter (de coördinaten staan in meters; een texel is 1,5 mm).
function slank(doc, manifest) {
  for (const node of doc.getRoot().listNodes()) {
    const info = manifest.groepen[node.getName()];
    if (!info || !node.getMesh() || info.soort === 'glas') continue;
    for (const p of node.getMesh().listPrimitives()) {
      const uv = p.getAttribute('TEXCOORD_0');
      if (!uv) continue;
      if (info.soort === 'vc' && !manifest.materialen[info.mat]?.tegel) p.setAttribute('TEXCOORD_0', null);
      else if (uv.getArray() instanceof Float32Array) uv.setArray(uv.getArray().map((x) => Math.round(x * 2048) / 2048));
    }
  }
}

// De letters op de borden (materiaal roet) liggen maar 2 mm voor hun bord. De modellen ronden plaatsen af op 16 bits: in een
// onderdeel van 370 m lang zijn dat stappen van 5,6 mm, en op de rechterdeuren aan het plein viel de tekst zo achter de plaat
// (25-12-2026). Daarom gaat elk plat los stukje roet 8 mm naar voren.
export function letters(doc, manifest, { zelfdePlek, losseStukken }) {
  for (const node of doc.getRoot().listNodes()) {
    const info = manifest.groepen[node.getName()];
    if (!node.getMesh() || info?.mat !== 'roet' || info.soort !== 'vc') continue;
    for (const p of node.getMesh().listPrimitives()) {
      const P = p.getAttribute('POSITION'), pos = new Float32Array(P.getArray()), norm = p.getAttribute('NORMAL').getArray();
      const langs = (i, j) => norm[i * 3] * norm[j * 3] + norm[i * 3 + 1] * norm[j * 3 + 1] + norm[i * 3 + 2] * norm[j * 3 + 2];
      for (const stuk of losseStukken(p.getIndices().getArray(), zelfdePlek(pos))) {
        if (stuk.some((i) => langs(i, stuk[0]) < 0.999)) continue;
        for (const i of new Set(stuk)) for (let k = 0; k < 3; k++) pos[i * 3 + k] += 0.008 * norm[i * 3 + k];
      }
      P.setArray(pos);
    }
  }
}

// Licht per hoekpunt wordt gebakken op het hoekpunt zelf. Steekt dat in een ander onderdeel, dan is het daar pikdonker, en een vlak
// met alleen zulke hoekpunten wordt in zijn geheel zwart: zo hadden de waterlijsten in de hal, 3 tot 6 m lang met alleen hoekpunten
// in de pijlers, een zwarte onderkant (25-12-2026). Een hoekpunt zonder enig licht krijgt daarom het licht van hetzelfde materiaal
// binnen 2 m, van hoekpunten die ongeveer dezelfde kant op kijken. Bij de volgende bak hoort dit al bij het bakken te gebeuren.
export function zwarteHoeken(doc, manifest) {
  const VER = 2, VAK = 0.5, licht = (a, i) => Math.max(a[i * 4], a[i * 4 + 1], a[i * 4 + 2]);
  for (const node of doc.getRoot().listNodes()) {
    const info = manifest.groepen[node.getName()];
    if (!node.getMesh() || info?.soort !== 'vc') continue;
    for (const p of node.getMesh().listPrimitives()) {
      const P = p.getAttribute('POSITION').getArray(), N = p.getAttribute('NORMAL').getArray(), C = p.getAttribute('COLOR_0'), Z = p.getAttribute('_ZON');
      const kleur = C.getArray(), zon = Z?.getArray(), n = C.getCount(), vakken = new Map(), zwart = [];
      if (C.getElementSize() !== 4) continue;
      const vak = (x, y, z) => `${Math.floor(x / VAK)},${Math.floor(y / VAK)},${Math.floor(z / VAK)}`;
      for (let i = 0; i < n; i++) {
        if (!licht(kleur, i)) { zwart.push(i); continue; }
        const s = vak(P[i * 3], P[i * 3 + 1], P[i * 3 + 2]);
        (vakken.get(s) ?? vakken.set(s, []).get(s)).push(i);
      }
      const nieuw = [], r = Math.ceil(VER / VAK) * VAK;
      for (const i of zwart) {
        const [x, y, z] = P.subarray(i * 3, i * 3 + 3), buur = [];
        for (let a = -r; a <= r; a += VAK) for (let b = -r; b <= r; b += VAK) for (let c = -r; c <= r; c += VAK) {
          for (const j of vakken.get(vak(x + a, y + b, z + c)) ?? []) {
            const d = Math.hypot(P[j * 3] - x, P[j * 3 + 1] - y, P[j * 3 + 2] - z);
            const kant = N[i * 3] * N[j * 3] + N[i * 3 + 1] * N[j * 3 + 1] + N[i * 3 + 2] * N[j * 3 + 2];
            if (d < VER && kant > 0.5) buur.push([j, kant / (d + 0.1)]);
          }
        }
        if (!buur.length) continue;
        // hoekpunten die zelf half in het donker zitten tellen niet mee: alleen wat minstens half zo licht is als het gemiddelde
        const gemiddeld = (lijst, waarde) => lijst.reduce((s, [j, w]) => s + w * waarde(j), 0) / lijst.reduce((s, [, w]) => s + w, 0);
        const midden = gemiddeld(buur, (j) => licht(kleur, j)), goed = buur.filter(([j]) => licht(kleur, j) >= midden / 2);
        nieuw.push([i, [0, 1, 2].map((k) => gemiddeld(goed, (j) => kleur[j * 4 + k])), zon && [0, 1, 2].map((k) => Math.sqrt(gemiddeld(goed, (j) => zon[j * 3 + k] ** 2)))]);
      }
      for (const [i, k, q] of nieuw) { kleur.set(k, i * 4); if (q && !Math.max(zon[i * 3], zon[i * 3 + 1], zon[i * 3 + 2])) zon.set(q, i * 3); }
      C.setArray(kleur);
      if (zon) Z.setArray(zon);
      if (nieuw.length) console.log(`  ${node.getName()}: ${nieuw.length} van de ${zwart.length} hoekpunten zonder licht gevuld (${n} in totaal)`);
    }
  }
}

// Detailniveaus voor de groepen met licht per hoekpunt. Vervangt de driehoeken van het model door die van alle
// niveaus en schrijft <model>.niveaus.bin: een kop in JSON, dan per gaas de blokjes en groepen (web/niveaus.js).
function niveaus(doc, bestand, { maakNiveaus, bijFout, detail }) {
  const min = detail.min_driehoeken ?? 2000, blok = detail.blok ?? 128;
  const fijnsteFout = (bestand.includes('_licht') ? detail.fijnste_fout_licht_mm ?? 3 : detail.fijnste_fout_mm ?? 0.4) / 1000;
  const kop = [], delen = [];
  let plaats = 0;
  const voeg = (arr) => { const o = plaats; delen.push(Buffer.from(arr.buffer, arr.byteOffset, arr.byteLength)); plaats += arr.byteLength; const rest = (4 - (plaats % 4)) % 4; if (rest) { delen.push(Buffer.alloc(rest)); plaats += rest; } return o; };
  for (const node of doc.getRoot().listNodes()) {
    const mesh = node.getMesh();
    if (!mesh) continue;
    const prims = mesh.listPrimitives();
    if (prims.length !== 1 || /_wijzer_/.test(node.getName())) continue;      // de wijzers van de klok draaien
    const [p] = prims;
    const P = p.getAttribute('POSITION'), N = p.getAttribute('NORMAL'), C = p.getAttribute('COLOR_0'), I = p.getIndices();
    if (!C || !N || !I || I.getCount() / 3 < min) continue;
    const n = P.getCount(), W = node.getWorldMatrix(), pos = new Float32Array(n * 3), attr = new Float32Array(n * 6), v = [];
    for (let i = 0; i < n; i++) {
      P.getElement(i, v);
      for (let k = 0; k < 3; k++) pos[i * 3 + k] = W[k] * v[0] + W[4 + k] * v[1] + W[8 + k] * v[2] + W[12 + k];
      N.getElement(i, v);
      for (let k = 0; k < 3; k++) attr[i * 6 + k] = v[k];
      C.getElement(i, v);
      for (let k = 0; k < 3; k++) attr[i * 6 + 3 + k] = v[k];
    }
    const r = maakNiveaus({ indices: new Uint32Array(I.getArray()), pos, attr, nAttr: 6, gewichten: [0.006, 0.006, 0.006, 0.02, 0.02, 0.02], blok, fijnsteFout });
    // de hoekpunten in de volgorde waarin de blokjes ze gebruiken: dat pakt kleiner in, en overtollige vallen weg
    const nieuw = new Int32Array(n).fill(-1), oud = [];
    for (let i = 0; i < r.indices.length; i++) { const q = r.indices[i]; if (nieuw[q] < 0) { nieuw[q] = oud.length; oud.push(q); } r.indices[i] = nieuw[q]; }
    for (const naam of p.listSemantics()) {
      const a = p.getAttribute(naam), e = a.getElementSize(), van = a.getArray(), naar = new van.constructor(oud.length * e);
      for (let i = 0; i < oud.length; i++) for (let k = 0; k < e; k++) naar[i * e + k] = van[oud[i] * e + k];
      p.setAttribute(naam, a.clone().setArray(naar));
      if (!a.listParents().some((x) => x.propertyType === 'Primitive')) a.dispose();
    }
    p.setIndices(I.clone().setArray(oud.length > 65535 ? r.indices : new Uint16Array(r.indices)));
    if (!I.listParents().some((x) => x.propertyType === 'Primitive')) I.dispose();
    p.setExtras({ ...p.getExtras(), fijnst: r.fijnst });
    const B = r.blokjes.length, bol = new Float32Array(B * 4), kegel = new Int16Array(B * 4), tel = new Uint16Array(B), zelf = new Uint32Array(B), ouder = new Int32Array(B);
    r.blokjes.forEach((b, i) => {
      bol.set(b.bol, i * 4);
      // de kegel iets ruimer dan berekend, zodat afronden nooit een zichtbaar blokje weglaat
      for (let k = 0; k < 3; k++) kegel[i * 4 + k] = Math.round(b.kegel[k] * 32767);
      kegel[i * 4 + 3] = Math.min(32767, Math.ceil((b.kegel[3] + 0.002) * 32767));
      tel[i] = b.tel / 3; zelf[i] = b.zelf; ouder[i] = b.ouder;
    });
    kop.push({ naam: node.getName(), blokjes: B, groepen: r.groepen.length, fijnst: r.fijnst, bol: voeg(bol), kegel: voeg(kegel), tel: voeg(tel), zelf: voeg(zelf), ouder: voeg(ouder), groep: voeg(new Float32Array(r.groepen.flat())) });
    console.log(`  ${node.getName()}: ${I.getCount() / 3 | 0} driehoeken, fijnst ${r.fijnst}, bij 3/10/30/100 mm ${[0.003, 0.01, 0.03, 0.1].map((x) => bijFout(r, x)).join('/')}, ${B} blokjes`);
  }
  let json = JSON.stringify(kop);
  while ((Buffer.byteLength(json) + 4) % 4) json += ' ';
  const lengte = Buffer.alloc(4);
  lengte.writeUInt32LE(Buffer.byteLength(json));
  writeFileSync(join(SITE, 'data', bestand.replace(/\.glb$/, '.niveaus.bin')), Buffer.concat([lengte, Buffer.from(json), ...delen]));
}

function ktx2(bron, doel, { lineair = false, maat = 0, uastc = lineair } = {}) {
  // Reliëf en ruwheid (_nr): UASTC, want de kanalen zijn onafhankelijk en ETC1S mengt ze.
  // De lichtkaarten van de hal ook: de zachte verlopen op het gewelf krijgen in ETC1S blokjes van 4 x 4
  // (gemeten: gemiddeld 3,7 tegen 2,8 stappen fout), voor ongeveer 1,5 MB extra.
  // De lucht ook: in ETC1S viel het verloop van blauw naar wolk zichtbaar in blokken uiteen.
  // Kleur en lichtkaarten buiten: ETC1S, vier tot zes keer kleiner, en voor die beelden goed genoeg.
  let inv = bron;
  if (maat) {
    inv = doel.replace(/\.ktx2$/, '.tmp.png');
    execFileSync('sips', ['-Z', String(maat), bron, '--out', inv], { stdio: 'ignore' });
  }
  const args = uastc
    ? [inv, '-uastc', '-quality', '75', '-effort', '3', '-mipmap', '-ktx2', '-output_file', doel]
    : [inv, '-quality', '200', '-mipmap', '-ktx2', '-output_file', doel];
  if (lineair) args.push('-linear');
  execFileSync('basisu', args, { stdio: 'ignore' });
  if (maat) rmSync(inv);
}

function breedte(pad) {
  const t = execFileSync('sips', ['-g', 'pixelWidth', pad], { encoding: 'utf8' });
  return parseInt(t.split(':').pop(), 10);
}

// Telefoon: reliëf op volle lichte maat alleen voor de materialen die je van dichtbij en over grote vlakken ziet.
// De rest (verf, zink, hekwerk, meubels) krijgt een kwart daarvan, en papier en borden zijn vlak. Zo blijft het
// textuurgeheugen onder de grens in instellingen.toml ([controle]), ook nu er meer materialen zijn.
const RELIEF_VOL = ['kassei', 'trottoir', 'baksteen', 'lei', 'natuursteen', 'steen', 'dakpan', 'ruitjes', 'rib', 'kalk', 'eiken_bureau'];
// Bijna effen (verf, lood, koper) of alleen op afstand te zien (loof, tramhuisje en remise): ook de kleur kleiner.
const KLEUR_KLEIN = /^tegel_(bord_|wapen_|mbs_|noord_|paal_wit|lood|uurkoper|doek|naaldgroen|loof|heester|voeg|lijst|houtwerk_licht|luifelrand|marmer|windveer|vloerhout|voet|zink|tramhuis_|perron_(goot|rollaag|tegel|kei))/;
// Affiches en dienstregelingen van de hal, samen op een vel: fijne letters, dus groter en zonder ETC1S.
const PAPIER = /^uniek_binnen_papier_hal_/;
function lichteMaat(f, w) {
  const vol = Math.max(64, Math.min(f.startsWith('uniek_') && !PAPIER.test(f) ? 1024 : 2048, w / 2 / (/^lm_.*_zon\.png$/.test(f) && w > 256 ? 2 : 1)));
  if (f.startsWith('planten_schors_')) return Math.min(vol, 128);
  if (KLEUR_KLEIN.test(f)) return Math.min(vol, 256);
  if (!f.endsWith('_nr.png')) return vol;
  if (/^uniek_.*_mededeling_/.test(f)) return 64;
  const tegel = f.match(/^tegel_(.*)_nr\.png$/);
  return tegel && !RELIEF_VOL.includes(tegel[1].replace(/_los$/, '')) ? Math.min(vol, 256) : vol;
}

function texturen(alleen = '') {
  const vol = join(SITE, 'data', 'tex'), licht = join(SITE, 'data', 'tex_licht');
  mkdirSync(vol, { recursive: true });
  mkdirSync(licht, { recursive: true });
  const beelden = (map) => (existsSync(join(map, 'tex')) ? readdirSync(join(map, 'tex')).filter((f) => f.endsWith('.png') && f.startsWith(alleen)) : []);
  // de planten staan alleen in three/uit
  const computer = new Set(beelden(UIT)), telefoon = new Set([...beelden(LICHT), ...beelden(UIT).filter((f) => f.startsWith('planten_'))]);
  // per tegel de kleinste maat zonder zichtbaar verlies (gemeten door three_uitvoer.lichte_tegelmaten)
  const maten = existsSync(join(LICHT, 'tegels_licht.json')) ? JSON.parse(readFileSync(join(LICHT, 'tegels_licht.json'), 'utf8')) : {};
  for (const f of new Set([...computer, ...telefoon])) {
    const pad = join(UIT, 'tex', f), klein = f.startsWith('planten_') ? pad : join(LICHT, 'tex', f), naam = f.replace(/\.png$/, '.ktx2');
    const lineair = f.endsWith('_nr.png');
    const w = breedte(telefoon.has(f) ? klein : pad), mb = (map) => (existsSync(join(map, naam)) ? (statSync(join(map, naam)).size / 1e6).toFixed(2) : '-');
    // telefoon: alles de helft, hoogstens 1024 voor de tegelvloer van de hal (eigen textuur, 4096 gebakken:
    // 160 px per meter) en 2048 voor de rest
    const uastc = lineair || f.startsWith('lm_binnen_') || PAPIER.test(f) || f === 'hemel.png';
    if (computer.has(f)) ktx2(pad, join(vol, naam), { lineair, uastc });
    // kleine beelden (het loodpatroon, 160 px) blijven zoals ze zijn: halveren levert maten op die geen
    // veelvoud van vier zijn, en dat wil de blokcompressie niet
    // de gemeten maat maakt een tegel alleen kleiner dan lichteMaat, nooit groter: anders gaat het textuurgeheugen over de grens
    if (telefoon.has(f)) ktx2(klein, join(licht, naam), { lineair, uastc, maat: w <= 256 ? maten[f] ?? 0 : Math.min(maten[f] ?? Infinity, lichteMaat(f, w)) });
    console.log(`textuur ${f}: ${w} px, ${mb(vol)} / ${mb(licht)} MB`);
  }
  if (alleen) return;
  for (const f of readdirSync(UIT).filter((f) => f.endsWith('.hdr') && f.startsWith('spiegel'))) cpSync(join(UIT, f), join(SITE, 'data', f));
  cpSync(join(UIT, 'scene.json'), join(SITE, 'data', 'scene.json'));
  cpSync(join(LICHT, 'scene.json'), join(SITE, 'data', 'scene_licht.json'));
}

// De beelden onder de kijker (gereedschap/beelden.sh): PNG uit three/uit/beelden wordt JPEG in site/beelden,
// zoals hulp/publiceer.sh dat voor de eerste versie doet (kwaliteit 82, hoogstens 1920 px breed).
function beelden() {
  const bron = join(UIT, 'beelden');
  if (!existsSync(bron)) { console.log('geen three/uit/beelden: de pagina toont dan lege beelden (draai gereedschap/beelden.sh)'); return; }
  const doel = join(SITE, 'beelden');
  rmSync(doel, { recursive: true, force: true });
  mkdirSync(doel, { recursive: true });
  for (const f of readdirSync(bron).filter((f) => f.endsWith('.png'))) {
    const naar = join(doel, f.replace(/\.png$/, '.jpg'));
    execFileSync('sips', ['-s', 'format', 'jpeg', '-s', 'formatOptions', '82', '-Z', '1920', join(bron, f), '--out', naar], { stdio: 'ignore' });
    console.log(`beeld ${f}: ${(statSync(naar).size / 1e3).toFixed(0)} kB`);
  }
}

function omvang(map) {
  let n = 0;
  for (const f of readdirSync(map)) {
    const p = join(map, f);
    n += statSync(p).isDirectory() ? omvang(p) : statSync(p).size;
  }
  return n;
}

async function alles() {
  kopieerWeb();
  beelden();
  if (alleenWeb) return;
  if (!existsSync(join(UIT, 'scene.json'))) throw new Error('Geen three/uit/scene.json: draai eerst bouw.py -- --three');
  const alleenPlanten = process.argv.includes('--alleen-planten');
  const alleenModellen = process.argv.includes('--alleen-modellen');
  if (!alleenModellen && !alleenPlanten) rmSync(join(SITE, 'data'), { recursive: true, force: true });
  if (!alleenPlanten) await modellen();
  await planten(UIT, SITE);
  if (!alleenModellen) texturen(alleenPlanten ? 'planten_' : '');
}
// delen.mjs gebruikt letters en zwarteHoeken ook: dan niet meteen alles inpakken
if (process.argv[1] && realpathSync(process.argv[1]) === fileURLToPath(import.meta.url)) {
  await alles();
  console.log(`site: ${(omvang(SITE) / 1e6).toFixed(1)} MB in ${SITE}`);
}
