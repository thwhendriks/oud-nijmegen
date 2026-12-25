// Maakt van three/site/ een kleine uitvoering voor een besloten proefpagina, zoals een privépagina op claude.ai: om iets op een
// echte telefoon te proberen voordat het online gaat.
//
//   THREE_FILM=1 node gebouwen/G0228_station/three/gereedschap/pak.mjs --alleen-web
//   node gebouwen/G0228_station/three/gereedschap/proefpagina.mjs <map>
//
// Anders dan op de website:
//   - alleen de telefoonversie, ook op een computer: 60 MB in plaats van 290
//   - geen ?v=... in de adressen, want daar geeft zo'n pagina niets op terug
//   - de honderden kleine texturen zitten in een paar pakketten, want elk bestand moet apart worden opgegeven
//   - zonder de beelden onder de kijker: met een film is daar niets van te zien
import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const SITE = process.env.THREE_SITE ? resolve(process.env.THREE_SITE) : join(dirname(fileURLToPath(import.meta.url)), '..', 'site');
const PAKKET = 1.6e6;            // een pakket is ongeveer zo groot (bytes)
const TITEL = 'Station Nijmegen: film tijdens het laden (proef)';
const OVER = 'Een film van een halve minuut die speelt terwijl een 3D-model laadt: van station Nijmegen nu, in papieren fotocollages terug in de tijd, naar het oude station van 1894. '
  + 'De laatste foto gaat over in het model, en daarna loop je zelf rond over het plein en door de hal. Proefpagina, lichte versie voor de telefoon.';
if (!process.argv[2]) throw new Error('geef een map op');
const uit = resolve(process.argv[2]);
if (existsSync(uit) && readdirSync(uit).length && !existsSync(join(uit, 'pakketten.json'))) throw new Error(`${uit} is niet leeg`);
if (!existsSync(join(SITE, 'film', 'gegevens.js')) || !/<html [^>]*data-film/.test(readFileSync(join(SITE, 'index.html'), 'utf8'))) throw new Error(`geen film in ${SITE}: draai eerst pak.mjs met THREE_FILM=1`);
rmSync(uit, { recursive: true, force: true });
mkdirSync(join(uit, 'data'), { recursive: true });

const kaal = (tekst) => tekst.replace(/\?v=[0-9a-z]+(?=['"])/g, '');
for (const f of ['kijker.js', 'niveaus.js', 'planten.js', 'beelden.js']) writeFileSync(join(uit, f), kaal(readFileSync(join(SITE, f), 'utf8')));
for (const f of ['film', 'lib']) cpSync(join(SITE, f), join(uit, f), { recursive: true });
writeFileSync(join(uit, 'film', 'speler.js'), kaal(readFileSync(join(SITE, 'film', 'speler.js'), 'utf8')));
for (const f of readdirSync(join(SITE, 'data'))) if (/_licht\.|^spiegel_/.test(f)) cpSync(join(SITE, 'data', f), join(uit, 'data', f));

const eis = (tekst, oud, nieuw) => { if (tekst.split(oud).length !== 2) throw new Error(`staat er niet precies één keer: ${oud}`); return tekst.replace(oud, () => nieuw); };
const kijker = join(uit, 'kijker.js');
writeFileSync(kijker, eis(readFileSync(kijker, 'utf8'), "if (zoek.has('licht')) licht = true;", 'licht = true;      // proefpagina: alleen de telefoonversie is erbij'));

// texturen: op naam gesorteerd, zodat wat bij elkaar hoort in hetzelfde pakket zit
const map = join(SITE, 'data', 'tex_licht'), pakketten = [];
for (const f of readdirSync(map).sort()) {
  const n = statSync(join(map, f)).size;
  let p = pakketten.at(-1);
  if (!p || p.n + n > PAKKET) pakketten.push(p = { n: 0, delen: [], wat: {} });
  p.wat[f] = [p.n, n];
  p.delen.push(readFileSync(join(map, f)));
  p.n += n;
}
const waar = {};
pakketten.forEach((p, i) => { writeFileSync(join(uit, 'data', `tex_${i}.bin`), Buffer.concat(p.delen)); for (const [f, [van, n]] of Object.entries(p.wat)) waar[f] = [i, van, n]; });
writeFileSync(join(uit, 'pakketten.json'), JSON.stringify(waar));

const uitpakken = `<script>
  // Proefpagina: de texturen zitten in pakketten (gereedschap/proefpagina.mjs)
  {
    const echt = window.fetch.bind(window), pak = {};
    const waar = echt('pakketten.json').then((r) => r.json());
    window.fetch = async (wat, hoe) => {
      const f = /^(?:\\.\\/)?data\\/tex_licht\\/([^?]+)$/.exec(String(wat))?.[1];
      if (!f) return echt(wat, hoe);
      const [i, van, n] = (await waar)[f] || [];
      if (n === undefined) return new Response(null, { status: 404 });
      pak[i] ??= echt(\`data/tex_\${i}.bin\`).then((r) => { if (!r.ok) throw new Error(\`tex_\${i}.bin: \${r.status}\`); return r.arrayBuffer(); });
      pak[i].catch(() => { delete pak[i]; });
      return new Response((await pak[i]).slice(van, van + n));
    };
  }
</script>
`;
let html = kaal(readFileSync(join(SITE, 'index.html'), 'utf8')).replace(/ data-versie="[^"]*"/, '');
html = html.replace(/<title>[^<]*<\/title>/, `<title>${TITEL}</title>\n<meta name="claude:search" content="${OVER}">`);
html = html.replace(/\s*\/\/ Kwam deze pagina uit de cache[\s\S]*?\}\)\.catch\(\(\) => \{\}\);/, '');
html = eis(html, '<script type="importmap">', `${uitpakken}<script type="importmap">`);
// rechtsonder staat op claude.ai het knopje voor opmerkingen: daar blijft de knop van de film vandaan
html = eis(html, '</head>', '<style>.film-stand { padding-right: 64px; }</style>\n</head>');
writeFileSync(join(uit, 'index.html'), html);

const lijst = readdirSync(uit, { recursive: true }).filter((f) => statSync(join(uit, f)).isFile()).sort();
console.log(lijst.map((f) => `${String((statSync(join(uit, f)).size / 1e3).toFixed(0)).padStart(7)} kB  ${f}`).join('\n'));
console.log(`${lijst.length} bestanden, ${(lijst.reduce((n, f) => n + statSync(join(uit, f)).size, 0) / 1e6).toFixed(1)} MB in ${uit}`);
