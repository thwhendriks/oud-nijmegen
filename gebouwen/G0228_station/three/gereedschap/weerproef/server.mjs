// Proefserver voor het weer (#264, ronde 1): de kijker uit web/volledig met data uit een kant-en-klare site, plus de proef erbovenop.
//   node server.mjs <site/volledig met data/ en lib/> <map met suncalc.js en webgpu-sky-atmosphere> [poort]
// De kijker zelf blijft ongewijzigd: wat de proef in de shaders nodig heeft, vervangt deze server onderweg (PLEISTERS).
import { createReadStream, existsSync, readFileSync, statSync } from 'node:fs';
import { createServer } from 'node:http';
import { dirname, extname, join, normalize } from 'node:path';
import { fileURLToPath } from 'node:url';

const HIER = dirname(fileURLToPath(import.meta.url)), WEB = join(HIER, '../../web/volledig'), [SITE, LIB, POORT = 8264] = process.argv.slice(2);
const SOORT = { '.js': 'text/javascript', '.html': 'text/html', '.css': 'text/css', '.json': 'application/json', '.wasm': 'application/wasm' };
const zonBak = (() => { const { zon: z } = JSON.parse(readFileSync(join(SITE, 'data/inhoud.json'))), l = Math.hypot(...z.richting); return z.kleur.map((k) => (k * z.sterkte * z.richting[1] / l).toFixed(5)).join(', '); })();
const PLEISTERS = {
  'shaders.js': [
    // het weerkaatste zonlicht krijgt een eigen kleur en sterkte, in plaats van alleen het deel van de zon
    ['var gebakken = wen(bak.hemel * b.hemelDeel.rgb + bak.zon * b.zon.w);', 'var gebakken = wen(bak.hemel * b.hemelDeel.rgb + bak.zon * (b.zonVlak.rgb / vec3f(ZONBAK) * b.zon.w));'],
    // en de spiegelbeelden de kleur van de lucht van nu
    ['b.rest.x, plas);', 'b.rest.x, plas) * (b.hemelDeel.rgb / b.rest.x);'],
  ],
  'index.html': [['</body>', '<script type="module" src="proef.js"></script></body>']],
};
createServer((q, r) => {
  const pad = normalize(decodeURIComponent(new URL(q.url, 'http://x').pathname)).replace(/^\/+/, '') || 'index.html';
  const f = [join(HIER, pad), join(WEB, pad), join(LIB, pad.replace(/^lib\//, '')), join(SITE, pad)].find((p) => existsSync(p) && statSync(p).isFile());
  if (!f || pad.includes('..') || pad === 'server.mjs') { r.writeHead(404); return r.end(); }
  const kop = { 'content-type': SOORT[extname(f)] || 'application/octet-stream', 'cache-control': 'no-store' };
  if (PLEISTERS[pad]) {
    let t = readFileSync(f, 'utf8');
    for (const [van, naar] of PLEISTERS[pad]) { if (t.split(van).length !== 2) console.error(`pleister past niet in ${pad}: ${van}`); t = t.replace(van, () => naar.replace('ZONBAK', zonBak)); }
    r.writeHead(200, kop); return r.end(t);
  }
  r.writeHead(200, { ...kop, 'content-length': statSync(f).size }); createReadStream(f).pipe(r);
}).listen(+POORT, '127.0.0.1', () => console.log(`http://localhost:${POORT}/`));
