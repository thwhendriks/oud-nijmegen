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
// Kandidaat B: het grove raster (vergelijk.py --raster), als map in de omgevingsvariabele RASTER.
const R = process.env.RASTER && JSON.parse(readFileSync(join(process.env.RASTER, 'raster.json'))), v3 = (a) => `vec3f(${a.map((x) => (+x).toFixed(5)).join(', ')})`;
const straal = (() => { const { zon: z } = JSON.parse(readFileSync(join(SITE, 'data/inhoud.json'))); return z.kleur.map((k) => k * z.sterkte); })();
const RASTER = R && /* wgsl */`
@group(0) @binding(12) var tRaster: texture_3d<f32>;
fn rasterLicht(plek: vec3f, n: vec3f, oud: vec3f) -> vec3f {
  let maat = ${v3(R.maat)}; let q = clamp((plek - ${v3(R.laag)}) / ${R.cel.toFixed(2)}, vec3f(0.5), maat - 0.5); let w = n * n;
  var s = vec4f(0.0);
  for (var k = 0; k < 3; k++) { let blok = f32(k * 2) + select(0.0, 1.0, n[k] < 0.0); s += w[k] * textureSampleLevel(tRaster, klem, vec3f(q.x, q.y + blok * maat.y, q.z) / (maat * vec3f(1.0, 6.0, 1.0)), 0.0); }
  let tekening = clamp((dot(oud, vec3f(0.2126, 0.7152, 0.0722)) + 1e-3) / (s.w + 1e-3), 0.25, 4.0);
  return s.rgb * tekening * b.zonKleur.rgb / ${v3(straal)};
}
`;
const PLEISTERS = {
  'shaders.js': [
    // het weerkaatste zonlicht krijgt een eigen kleur en sterkte, in plaats van alleen het deel van de zon
    ['var gebakken = wen(bak.hemel * b.hemelDeel.rgb + bak.zon * b.zon.w);', 'var gebakken = wen(bak.hemel * b.hemelDeel.rgb + bak.zon * (b.zonVlak.rgb / vec3f(ZONBAK) * b.zon.w));' + (R ? ' if (b.rest.w > 0.5) { gebakken = wen(bak.hemel * b.hemelDeel.rgb + rasterLicht(v.plek, Nv, bak.zon)); } ${s.lm ? "if (b.rest.w > 1.5 && textureSampleLevel(tLmZon, klem, v.a.xy, 0.0).b > 0.5) { gebakken = wen(textureSampleLevel(tLm, klem, v.a.xy, 0.0).rgb); }" : ""}' : '')],
    ...(R ? [['/** Een ondoorzichtig materiaal. s:', 'const RASTER = `' + RASTER + '`;\n/** Een ondoorzichtig materiaal. s:'], ["VERVOER(s) + (s.stenen ? STENEN : '') + /* wgsl */`\n@fragment fn fs(v: Naar, @builtin(front_facing) voor: bool)", "VERVOER(s) + (s.stenen ? STENEN : '') + RASTER + /* wgsl */`\n@fragment fn fs(v: Naar, @builtin(front_facing) voor: bool)"]] : []),
    // en de spiegelbeelden de kleur van de lucht van nu
    ['b.rest.x, plas);', 'b.rest.x, plas) * (b.hemelDeel.rgb / b.rest.x);'],
  ],
  ...(R ? { 'motor.js': [
    ["tex(11, 'cube')] });", "tex(11, 'cube'), tex(12, '3d')] }); this.raster = device.createTexture({ size: [" + [R.maat[0], R.maat[1] * 6, R.maat[2]] + "], dimension: '3d', format: 'rgba16float', usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.STORAGE_BINDING });"],
    ["resource: this.scherp.createView({ dimension: 'cube' }) }] });", "resource: this.scherp.createView({ dimension: 'cube' }) }, { binding: 12, resource: this.raster.createView() }] });"],
    ['D.set([L.glans, perRad, z.witter, 0], 156);', 'D.set([L.glans, perRad, z.witter, z.raster || 0], 156);'],
  ] } : {}),
  'index.html': [['</body>', '<script type="module" src="proef.js"></script></body>']],
};
createServer((q, r) => {
  const pad = normalize(decodeURIComponent(new URL(q.url, 'http://x').pathname)).replace(/^\/+/, '') || 'index.html';
  const f = [join(HIER, pad), join(WEB, pad), join(LIB, pad.replace(/^lib\//, '')), join(SITE, pad), join(process.env.RASTER || SITE, pad)].find((p) => existsSync(p) && statSync(p).isFile());
  if (!f || pad.includes('..') || pad === 'server.mjs') { r.writeHead(404); return r.end(); }
  const kop = { 'content-type': SOORT[extname(f)] || 'application/octet-stream', 'cache-control': 'no-store' };
  if (PLEISTERS[pad]) {
    let t = readFileSync(f, 'utf8');
    for (const [van, naar] of PLEISTERS[pad]) { if (t.split(van).length !== 2) console.error(`pleister past niet in ${pad}: ${van}`); t = t.replace(van, () => naar.replace('ZONBAK', zonBak)); }
    r.writeHead(200, kop); return r.end(t);
  }
  r.writeHead(200, { ...kop, 'content-length': statSync(f).size }); createReadStream(f).pipe(r);
}).listen(+POORT, '127.0.0.1', () => console.log(`http://localhost:${POORT}/`));
