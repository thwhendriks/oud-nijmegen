// Maakt de site van de three.js-kijker uit de uitvoer van bouw.py -- --three.
//
//   node gebouwen/G0228_station/three/gereedschap/pak.mjs            (alles)
//   node gebouwen/G0228_station/three/gereedschap/pak.mjs --alleen-web  (alleen pagina en code: snel)
//   node gebouwen/G0228_station/three/gereedschap/pak.mjs --alleen-modellen  (pagina, code en modellen)
//
// In:  three/uit/ (scene.json, *.glb met Draco, tex/*.png, spiegel_*.hdr)
// Uit: three/site/ = de inhoud van de map three/ op de branch gh-pages.
//   - modellen: Draco eruit, EXT_meshopt_compression erin (sneller uitpakken in de browser), gekwantiseerd
//   - texturen: KTX2 met mipmaps (ETC1S voor kleur en licht, UASTC voor reliëf): blijven op de videokaart gecomprimeerd
//     in twee maten: tex/ (vol) en tex_licht/ (half, voor telefoons)
//   - three.js 0.188.0 uit node_modules, alleen de bestanden die de kijker gebruikt
//   - de beelden onder de kijker (three/uit/beelden, van gereedschap/beelden.sh) als JPEG in site/beelden
import { execFileSync } from 'node:child_process';
import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const HIER = dirname(fileURLToPath(import.meta.url));
const THREE_MAP = join(HIER, '..');
const UIT = join(THREE_MAP, 'uit');
const SITE = join(THREE_MAP, 'site');
const WEB = join(THREE_MAP, 'web');
const NM = join(HIER, 'node_modules');
const alleenWeb = process.argv.includes('--alleen-web');

function kopieerWeb() {
  mkdirSync(SITE, { recursive: true });
  for (const f of readdirSync(WEB)) cpSync(join(WEB, f), join(SITE, f), { recursive: true });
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
  writeFileSync(pagina, readFileSync(pagina, 'utf8').replace('src="./kijker.js"', `src="./kijker.js?v=${v}"`).replace('src="./beelden.js"', `src="./beelden.js?v=${v}"`));
}

async function modellen() {
  const { NodeIO } = await import('@gltf-transform/core');
  const { ALL_EXTENSIONS } = await import('@gltf-transform/extensions');
  const { dedup, prune, meshopt } = await import('@gltf-transform/functions');
  const draco3d = (await import('draco3dgltf')).default;
  const { MeshoptEncoder } = await import('meshoptimizer');
  await MeshoptEncoder.ready;
  const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({
    'draco3d.decoder': await draco3d.createDecoderModule(),
    'meshopt.encoder': MeshoptEncoder,
  });
  mkdirSync(join(SITE, 'data'), { recursive: true });
  for (const f of readdirSync(UIT).filter((f) => f.endsWith('.glb'))) {
    const doc = await io.read(join(UIT, f));
    for (const e of doc.getRoot().listExtensionsUsed()) if (e.extensionName === 'KHR_draco_mesh_compression') e.dispose();
    await doc.transform(dedup(), prune({ keepAttributes: true, keepLeaves: true }), meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 16, quantizeTexcoord: 16, quantizeNormal: 10, quantizeColor: 10, quantizeGeneric: 12 }));
    await io.write(join(SITE, 'data', f), doc);
    const a = statSync(join(UIT, f)).size, b = statSync(join(SITE, 'data', f)).size;
    console.log(`model ${f}: ${(a / 1e6).toFixed(2)} -> ${(b / 1e6).toFixed(2)} MB`);
  }
}

function ktx2(bron, doel, { lineair = false, maat = 0, uastc = lineair } = {}) {
  // Reliëf en ruwheid (_nr): UASTC, want de kanalen zijn onafhankelijk en ETC1S mengt ze.
  // De lichtkaarten van de hal ook: de zachte verlopen op het gewelf krijgen in ETC1S blokjes van 4 x 4
  // (gemeten: gemiddeld 3,7 tegen 2,8 stappen fout), voor ongeveer 1,5 MB extra.
  // Kleur, lichtkaarten buiten en lucht: ETC1S, vier tot zes keer kleiner, en voor die beelden goed genoeg.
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

function texturen() {
  const bron = join(UIT, 'tex');
  const vol = join(SITE, 'data', 'tex'), licht = join(SITE, 'data', 'tex_licht');
  mkdirSync(vol, { recursive: true });
  mkdirSync(licht, { recursive: true });
  const lijst = readdirSync(bron).filter((f) => f.endsWith('.png'));
  // per tegel de kleinste maat zonder zichtbaar verlies (gemeten door three_uitvoer.lichte_tegelmaten)
  const maten = existsSync(join(UIT, 'tegels_licht.json')) ? JSON.parse(readFileSync(join(UIT, 'tegels_licht.json'), 'utf8')) : {};
  for (const f of lijst) {
    const pad = join(bron, f), naam = f.replace(/\.png$/, '.ktx2');
    const lineair = f.endsWith('_nr.png');
    const w = breedte(pad);
    // de tegelvloer van de hal (eigen textuur, 4096 gebakken) op 2048: 80 px per meter is genoeg;
    // telefoon: alles de helft, hoogstens 1024 voor de vloer en 2048 voor de rest
    const vloer = f.startsWith('uniek_');
    const uastc = lineair || f.startsWith('lm_binnen_');
    ktx2(pad, join(vol, naam), { lineair, uastc, maat: vloer && w > 2048 ? 2048 : 0 });
    // kleine beelden (het loodpatroon, 160 px) blijven zoals ze zijn: halveren levert maten op die geen
    // veelvoud van vier zijn, en dat wil de blokcompressie niet
    ktx2(pad, join(licht, naam), { lineair, uastc, maat: maten[f] ?? (w <= 256 ? 0 : Math.max(64, Math.min(vloer ? 1024 : 2048, w / 2))) });
    console.log(`textuur ${f}: ${w} px, ${(statSync(join(vol, naam)).size / 1e6).toFixed(2)} / ${(statSync(join(licht, naam)).size / 1e6).toFixed(2)} MB`);
  }
  for (const f of readdirSync(UIT).filter((f) => f.endsWith('.hdr') && f.startsWith('spiegel'))) cpSync(join(UIT, f), join(SITE, 'data', f));
  cpSync(join(UIT, 'scene.json'), join(SITE, 'data', 'scene.json'));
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

kopieerWeb();
beelden();
if (!alleenWeb) {
  if (!existsSync(join(UIT, 'scene.json'))) throw new Error('Geen three/uit/scene.json: draai eerst bouw.py -- --three');
  const alleenModellen = process.argv.includes('--alleen-modellen');
  if (!alleenModellen) rmSync(join(SITE, 'data'), { recursive: true, force: true });
  await modellen();
  if (!alleenModellen) texturen();
}
console.log(`site: ${(omvang(SITE) / 1e6).toFixed(1)} MB in ${SITE}`);
