// Zet de pagina met het volledige model klaar voor een gewone webserver, zoals GitHub Pages: alleen losse bestanden, geen programma erachter.
// Aangeroepen door delen.mjs (taak "site").
//
// De bak schrijft een paar grote bestanden. Hier worden die geknipt in stukken die de kijker in één keer nodig heeft: een paar pagina's van de
// vorm die bij elkaar horen, of één maat van een textuur. Drie redenen:
//   - de browser bewaart ze. Safari bewaart niets boven 10 MB, dus grote bestanden kwamen elke keer opnieuw van internet
//   - het werkt overal. Niet elke webserver geeft een stuk uit een groot bestand (HTTP Range)
//   - het blijven er niet te veel: een webserver weigert wie te vaak achter elkaar iets vraagt
//
// Met THREE_FILM=1 komt de film ervoor, uit three/uit/film of THREE_FILM_UIT (van film/maak.sh). Er zitten archieffoto's in: of die openbaar
// online gaan beslist de gebruiker.
import { schrijfBlokjes } from './blokjes.mjs';
import { bakAuto } from './contact_auto.mjs';
import { bakFijn } from './contact_fijn.mjs';
import { bakRuimte } from './contact3d.mjs';
import { bakContact } from './contact_bak.mjs';
import { createHash } from 'node:crypto';
import { copyFileSync, cpSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
import { deflateRawSync, inflateRawSync } from 'node:zlib';

const SAMEN = 8;                 // pagina's per bestand: 16% meer op te halen dan met losse pagina's, en bijna zeven keer minder verzoeken
const EERST = 1e6, KLEIN = 1.2e6, PLANTEN = 4e6;      // bytes: de vorm die er altijd is, de kleine maten van de texturen, de beplanting
const LIB = ['three/examples/jsm/libs/basis/basis_transcoder.js', 'three/examples/jsm/libs/basis/basis_transcoder.wasm', 'meshoptimizer/meshopt_decoder.cjs'];     // .cjs: de vorm die ook als gewoon script werkt (werker.js)
// voor het levende weer: [pakket, bestand, naam in lib/]. De licenties vragen dat hun tekst erbij blijft; bij astronomy-engine staat die in het bestand zelf.
const WEERLIB = [['suncalc', 'index.js', 'suncalc.js'], ['webgpu-sky-atmosphere', 'dist/1.x/webgpu-sky-atmosphere.module.min.js', 'webgpu-sky-atmosphere.module.min.js'], ['astronomy-engine', 'astronomy.browser.min.js', 'astronomy.browser.min.js']];

export default function site({ DELEN, SITE, THREE_MAP, NM }) {
  const naar = join(SITE, 'volledig'), web = join(THREE_MAP, 'web');
  rmSync(naar, { recursive: true, force: true });
  for (const m of ['lib', 'data', 'film']) mkdirSync(join(naar, m), { recursive: true });
  for (const f of LIB) cpSync(join(NM, f), join(naar, 'lib', f.split('/').pop().replace('.cjs', '.js')));        // niet elke webserver geeft .cjs als script
  if (WEERLIB.every(([p]) => existsSync(join(NM, p)))) for (const [p, f, n] of WEERLIB) { cpSync(join(NM, p, f), join(naar, 'lib', n)); if (existsSync(join(NM, p, 'LICENSE'))) cpSync(join(NM, p, 'LICENSE'), join(naar, 'lib', `${n}.LICENSE.txt`)); }
  knip(DELEN, join(naar, 'data'), existsSync(join(naar, 'lib', 'suncalc.js')));
  pagina(web, naar, film(web, naar, THREE_MAP));
  const maten = readdirSync(naar, { recursive: true, withFileTypes: true }).filter((f) => f.isFile()).map((f) => statSync(join(f.parentPath, f.name)).size);
  console.log(`site: ${maten.length} bestanden, ${(maten.reduce((a, b) => a + b, 0) / 1e6).toFixed(1)} MB, het grootste ${(Math.max(...maten) / 1e6).toFixed(1)} MB, in ${naar}`);
}

/** Hoort het geluid bij dit model? Anders klinkt een verbouwde hal nog als de oude. weer: met levend weer regent het soms, en dan moet je dat horen.
 *  Geeft het merk van klank.bin en galm.bin, of niets als er geen geluid is. */
export function geluidBij(DELEN, { gebouwd } = JSON.parse(readFileSync(join(DELEN, 'inhoud.json'), 'utf8')), weer = false) {
  const namen = ['klank.bin', 'galm.bin'], er = namen.filter((f) => existsSync(join(DELEN, f))), merk = createHash('sha1');
  if (!er.length) return undefined;
  if (er.length < 2) throw new Error(`in ${DELEN} staat ${er[0]} zonder de andere helft van het geluid: draai geluid/galm.mjs`);
  for (const f of namen) {
    const d = readFileSync(join(DELEN, f)), z = inflateRawSync(d), kop = JSON.parse(z.subarray(4, 4 + z.readUInt32LE(0)).toString('utf8'));
    if (kop.gebouwd !== gebouwd) throw new Error(`${f} hoort bij de bouw van ${kop.gebouwd || 'onbekend'}, het model is van ${gebouwd}: draai geluid/galm.mjs`);
    if (weer && f === 'galm.bin' && !Object.values(kop.geluiden).some((g) => g.valt)) throw new Error('er is levend weer bij dit model, maar in galm.bin zit geen regen: draai geluid/galm.mjs geluiden (een tel, zonder videokaart)');
    merk.update(d);
  }
  return merk.digest('hex').slice(0, 10);
}

/** Het weerkaatste licht op andere zonnestanden (licht_raster.py). Het raster is grof, dus een kleine verbouwing mag. Of het nog past toetst
 *  `licht_raster.py past`, en die zet het model in weer.json. Staat dit model daar niet bij, dan stopt het hier. */
export function weerBij(DELEN, data, lib, { gebouwd, zon }) {
  const f = join(DELEN, 'weer.json');
  if (!lib || !existsSync(f)) { console.log(`LET OP: geen levend weer bij dit model (${lib ? 'licht_raster.py pak' : 'npm ci in gereedschap/'}); de schakelaar blijft weg`); return undefined; }
  const w = JSON.parse(readFileSync(f, 'utf8')), merk = createHash('sha1').update(readFileSync(f));
  const hulp = `Draai licht_raster.py past, of haal weer.json uit ${DELEN} voor een site zonder levend weer`;
  if (!gebouwd || !w.past_op?.includes(gebouwd)) throw new Error(`weer.json is niet getoetst op dit model (${gebouwd || 'onbekend'}), wel op: ${w.past_op?.join(', ') || 'geen enkel'}. ${hulp}`);
  const maten = (z) => [...z.richting, ...z.kleur, z.sterkte], a = w.zon && maten(w.zon), b = maten(zon);
  if (!a || a.some((x, i) => Math.abs(x - b[i]) > 1e-3 * (1 + Math.abs(b[i])))) throw new Error(`weer.json is gemaakt bij een andere zon dan die van dit model. ${hulp}`);
  for (const n of ['weer_vast.bin', ...(w.dak ? ['weer_dak.bin'] : []), ...w.standen.map((s) => s.bestand)]) { const d = readFileSync(join(DELEN, n)); merk.update(d); writeFileSync(join(data, n), d); }
  return { ...w, merk: merk.digest('hex').slice(0, 10) };
}

function knip(DELEN, data, lib) {
  const inhoud = JSON.parse(readFileSync(join(DELEN, 'inhoud.json'), 'utf8')), schrijf = (naam, d) => writeFileSync(join(data, naam), d);
  let open = '', bytes = null;
  const uit = (naam) => { if (open !== naam) { open = naam; bytes = readFileSync(join(DELEN, naam)); } return bytes; };       // hoogstens één groot bestand tegelijk in het geheugen

  // de vorm: pagina's die in de bak achter elkaar staan horen bij elkaar. In inhoud.json: [bestand, plek daarin, bytes, ...]
  const { paginas } = inhoud.vorm;
  let nr = -1, stuk = null;
  const sluit = () => { if (stuk) schrijf(`vorm_${nr}.bin`, uit(`vorm_${stuk.bron}.bin`).subarray(stuk.van, stuk.tot)); };
  inhoud.vorm.paginas = paginas.map(([bron, plek, maat, eerste, aantal, klasse, ...rest]) => {
    const vast = klasse < 0;
    if (!stuk || stuk.bron !== bron || stuk.vast !== vast || stuk.tot !== plek || (vast ? stuk.klasse !== klasse || plek + maat - stuk.van > EERST : stuk.n === SAMEN)) { sluit(); nr++; stuk = { bron, vast, klasse, van: plek, tot: plek, n: 0 }; }
    stuk.tot = plek + maat; stuk.n++;
    return [nr, plek - stuk.van, maat, eerste, aantal, klasse, ...rest];
  });
  sluit();

  // de texturen: alle kleine maten samen in begin_*.bin, en elke scherpe maat apart. In inhoud.json: [breed, hoog, uastc, bytes, begin, plek
  // daarin, bytes daarin, eerste kleine maat, nummer, [plek in de textuur, bytes] per scherpe maat]
  const rij = Object.entries(inhoud.texturen).sort((a, b) => a[1][4] - b[1][4]), klein = [];
  for (const [, t] of rij) { const l = klein.at(-1), eind = t[4] + t[5]; if (l && eind - l[0] < KLEIN) l[1] = eind; else klein.push([t[4], eind]); t.begin = klein.length - 1; }
  klein.forEach(([van, tot], i) => schrijf(`begin_${i}.bin`, uit('beeld_begin.bin').subarray(van, tot)));
  rij.forEach(([, t], i) => { t.nr = i; });
  for (const [, t] of [...rij].sort((a, b) => a[1][7] - b[1][7])) t[10].forEach(([plek, maat], k) => schrijf(`beeld_${t.nr}_${k}.bin`, uit(`beeld_${t[7]}.bin`).subarray(t[8] + plek, t[8] + plek + maat)));
  inhoud.texturen = Object.fromEntries(Object.entries(inhoud.texturen).map(([naam, t]) => { const [b, h, uastc, heel, plekB, eind, k0, , , , maten] = t; return [naam, [b, h, uastc, heel, t.begin, plekB - klein[t.begin][0], eind, k0, t.nr, maten]]; }));

  for (const [soort, delen] of Object.entries(inhoud.planten)) {
    const d = Buffer.concat(delen.map(([f]) => readFileSync(join(DELEN, f)))), n = Math.ceil(d.length / PLANTEN);
    // Per stuk inpakken, zodat de browser direct in de definitieve buffer kan uitpakken.
    // De derde kolom bevat het aantal bytes op de lijn. De tweede blijft de maat in het geheugen.
    inhoud.planten[soort] = Array.from({ length: n }, (_, i) => {
      const s = d.subarray(i * PLANTEN, (i + 1) * PLANTEN), f = `planten_${soort}_${i}.bin`;
      const z = deflateRawSync(s, { level: 9 });
      schrijf(f, z);
      return [f, s.length, z.length];
    });
  }
  schrijfBlokjes(inhoud.vorm.kop, readFileSync(join(DELEN, 'blokjes.bin')), schrijf);
  for (const f of readdirSync(DELEN)) if (/^(botsen|gras|lucht|klank|galm|spiegel_\w+)\.bin$/.test(f)) copyFileSync(join(DELEN, f), join(data, f));       // altijd het bestand zelf: een snelkoppeling werkt online niet
  // de kijker zet de versie achter elke naam, en de browser haalt een naam die hij al heeft nooit opnieuw op
  inhoud.versie = createHash('sha1').update(JSON.stringify(inhoud)).digest('hex').slice(0, 10);
  // het geluid (geluid/galm.mjs) is er los bij te maken en heeft zijn eigen versie: wie het model al heeft, haalt dan alleen het geluid op
  const weer = weerBij(DELEN, data, lib, inhoud);          // ook los bij te maken, met een eigen versie
  inhoud.geluid = geluidBij(DELEN, inhoud, !!weer);
  if (!inhoud.geluid) console.log('LET OP: er is geen geluid bij dit model (geluid/galm.mjs)');
  inhoud.weer = weer;
  inhoud.contact = bakContact(data, inhoud);
  inhoud.contact3d = bakRuimte(data, inhoud);
  inhoud.contactFijn = bakFijn(data, inhoud);
  inhoud.contactAuto = bakAuto(data, inhoud);
  schrijf('inhoud.json', JSON.stringify(inhoud));
}

/** Zet de speler neer, en de film als die erbij hoort. Zonder film doet de speler niets. */
function film(web, naar, THREE_MAP) {
  const bron = resolve(process.env.THREE_FILM_UIT || join(THREE_MAP, 'uit', 'film')), erbij = process.env.THREE_FILM === '1';
  if (erbij && !existsSync(join(bron, 'gegevens.js'))) throw new Error(`THREE_FILM=1, maar er staat geen film in ${bron}: draai eerst film/maak.sh`);
  cpSync(join(web, 'film'), join(naar, 'film'), { recursive: true });
  if (erbij) cpSync(bron, join(naar, 'film'), { recursive: true });
  return erbij;
}

function pagina(web, naar, metFilm) {
  const v = Date.now().toString(36), bron = join(web, 'volledig'), gewoon = readFileSync(join(web, 'index.html'), 'utf8');
  // een nieuwe versie van de code moet niet uit de cache van de browser komen; de data heeft zijn eigen versie (inhoud.json)
  const vers = (f) => writeFileSync(join(naar, f), readFileSync(join(naar, f), 'utf8').replace(/((?:from |import\()'\.\/[\w/.-]+\.js|(?:src|href)="[\w/]+\.(?:js|css)|'(?:werker|ruimte|klank)\.js)/g, `$1?v=${v}`));
  // doorsturen.html hoort in de gewone kijker: publiceer.sh zet het daar
  for (const f of readdirSync(bron)) if (f !== 'doorsturen.html') { cpSync(join(bron, f), join(naar, f)); vers(f); }
  vers('film/speler.js');
  const metAlbum = !!process.env.THREE_ALBUM;
  if (metAlbum) archiefbeelden(resolve(process.env.THREE_ALBUM), naar);
  // het begin van de film en het blad met de makers staan in de gewone kijker: hier dezelfde
  const neem = (wat, patroon) => { const g = gewoon.match(patroon); if (!g) throw new Error(`${wat} staat niet in web/index.html`); return g[0]; };
  const vast = "'station3-vastgelopen'", script = neem('het begin van de film', /<script>\s*\/\/ Hoort er een film bij[\s\S]*?<\/script>/);
  if (script.split(vast).length !== 2) throw new Error(`${vast} hoort één keer in het begin van de film te staan`);
  // liep deze pagina net vast, dan niet nog eens de hele film: daarvoor houdt pagina.js zijn eigen spoor bij
  const stukken = { 'film: begin': script.replace(vast, "'volledig-spoor'"), 'film: blad': neem('het blad van de film', /<dialog class="film-blad"[\s\S]*?<\/dialog>/) };
  let html = readFileSync(join(naar, 'index.html'), 'utf8');
  for (const [merk, tekst] of Object.entries(stukken)) { if (html.split(`<!-- ${merk} -->`).length !== 2) throw new Error(`<!-- ${merk} --> hoort één keer in volledig/index.html te staan`); html = html.replace(`<!-- ${merk} -->`, () => tekst); }
  if (metAlbum) {
    html = html.replace('<html ', '<html data-album ').replace('</head>',
      `<link rel="stylesheet" href="verkennen.css?v=${v}"><link rel="stylesheet" href="album.css?v=${v}"></head>`);
  }
  writeFileSync(join(naar, 'index.html'), html.replace('<html ', `<html ${metFilm ? 'data-film ' : ''}data-versie="${v}" `));
}

// THREE_ALBUM is de map met de los aangeleverde afdrukken. De originelen blijven
// buiten de bronboom. Kopieer ook bij een volle map nooit privéfoto's of proeven.
function archiefbeelden(bron, naar) {
  const fotos = {
    F33007: '5f5694c5827665a7cb2936900dea7386c2e8fb96cc581fa985c6df639b1da79a',
    F45949: '2b39d374c3e3edb556b1b7e52d9c19099ff88691430f4dfefa1ee4e33e537d97',
    F52464: '4be9bb3f3a47ef9196f86a34ecb2e3589ede71c4ca7a8609366d0857fda762a9',
    F52465: '268c9f8b80645139c653dd7965b999cac0b34483bddf91f9f900d0771b775c35',
    F65728: 'df92b276229d9393fbf2c8128328f293d5b8f4133c48144c4159cfea755232f2',
    F65729: 'cd25ea5acd91c314c09f798ac482edbed2773bcf8c08b72ca3ddd378c842272f',
    F65730: 'fc0e93bcac1c0a605b82a480418cca0fbfd255e54b0b9bdb2160a64124f3dcaf',
    GN11218: 'd72c1600005802f9722fefcb23b9a0af7e7cbb1834f8557fdc251e3eec8cf5df',
    GN11219: 'e178c74d4757e4b1e98e49f96217baf284a45e8bfea4d0d0cae0547899483eca',
    GN8177: 'ef27defbd0aebca12a2f35182f9b2914c37cdcfdd2e2e7ec8ef8e2f7e18c7b36',
    HUA154648: 'fda6144d8a1a5155326d0d247333f576b906c40f32e21f38a095c47cebd297eb',
  };
  const bestemming = join(naar, 'archief');
  mkdirSync(bestemming, {recursive:true});
  for (const [id, sha] of Object.entries(fotos)) {
    const naam = id + '.jpg', bytes = readFileSync(join(bron, naam));
    if (createHash('sha256').update(bytes).digest('hex') !== sha) throw Error('Onverwacht archiefbeeld ' + naam);
    writeFileSync(join(bestemming, naam), bytes);
  }
}
