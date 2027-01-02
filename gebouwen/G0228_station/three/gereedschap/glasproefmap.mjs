// Maakt een kleine proefversie van de volledige kijker: alleen de code van nu, met de gegevens van een versie die al online staat.
//
//   node gereedschap/glasproefmap.mjs <site> <uit> [<map van de gegevens>]
//
// site: de gebouwde map waar de gegevens bij horen (delen.mjs). uit: de nieuwe map, een paar MB. De gegevens komen van ../proef-volledig/, of van de map die je
// noemt: wie die versie al eens opende, hoeft ze niet opnieuw op te halen. De film blijft weg, zodat je meteen in het model staat. Zet de map naast die versie op
// dezelfde server. WebGPU werkt op een iPad alleen via een beveiligd adres (https). Dit programma zet zelf niets online.
import { cpSync, existsSync, mkdirSync, readdirSync, readFileSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { basename, dirname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const [site, naar, gegevens = '../proef-volledig/'] = process.argv.slice(2), web = join(dirname(fileURLToPath(import.meta.url)), '../web/volledig');
if (!site || !naar || !existsSync(join(site, 'data/inhoud.json'))) { console.error('node glasproefmap.mjs <site> <uit> [<map van de gegevens>]'); process.exit(2); }
const uit = resolve(naar), map = basename(uit), v = Date.now().toString(36);
if (existsSync(uit) && !existsSync(join(uit, 'glasproef.js'))) throw new Error(`${uit} bestaat al en is geen proefmap`);
rmSync(uit, { recursive: true, force: true }); mkdirSync(join(uit, 'film'), { recursive: true }); mkdirSync(join(uit, 'lib'));
// dezelfde versie achter elk script, zodat een browser nooit oude en nieuwe code mengt (zoals vers in delen_site.mjs)
const vers = (t) => t.replace(/\?v=[a-z0-9]+(?=["'])/g, '').replace(/((?:from |import\()'\.\/[\w/.-]+\.js)/g, `$1?v=${v}`);
const zet = (f, t) => writeFileSync(join(uit, f), t);
for (const f of readdirSync(web)) if (/\.(js|css)$/.test(f)) zet(f, f.endsWith('.js') ? vers(readFileSync(join(web, f), 'utf8')) : readFileSync(join(web, f)));
for (const f of ['speler.js', 'gegevens.js', 'speler.css']) zet(`film/${f}`, vers(readFileSync(join(site, 'film', f), 'utf8')));
for (const f of readdirSync(join(site, 'lib'))) if (!/basis|meshopt/.test(f)) cpSync(join(site, 'lib', f), join(uit, 'lib', f));       // die twee laadt de werker, bij de gegevens vandaan
// Losse bestanden zoals data/ zoekt de pagina vanaf <base>; de scripts en stijlen wijzen terug naar deze map.
let html = readFileSync(join(site, 'index.html'), 'utf8').replace(/<html[^>]*>/, (t) => t.replace(/ data-film(?=[\s>])/, '').replace(/data-versie="[^"]*"/, `data-versie="glasproef-${v}"`));
html = html.replace(/(src|href)="((?:film\/)?[\w]+\.(?:js|css))(?:\?v=[a-z0-9]+)?"/g, (_, w, f) => `${w}="../${map}/${f}?v=${v}"`)
  .replace('<meta charset="utf-8">', `<meta charset="utf-8">\n<base href="${gegevens}">\n<meta name="robots" content="noindex">`).replace(/<title>[^<]*<\/title>/, '<title>Station Nijmegen, proef met de glasreflecties</title>');
zet('index.html', html);
const maat = readdirSync(uit, { recursive: true, withFileTypes: true }).filter((f) => f.isFile()).reduce((s, f) => s + statSync(join(f.parentPath, f.name)).size, 0);
console.log(`${uit}: ${(maat / 1e6).toFixed(1)} MB, gegevens van ${gegevens}, model ${JSON.parse(readFileSync(join(site, 'data/inhoud.json'))).versie}, versie glasproef-${v}`);
