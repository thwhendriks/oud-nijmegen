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
// Alleen blokken waar het model komt staan op de videokaart: BR blokken naast elkaar, elk met een rand van een vak zodat de videokaart zelf kan mengen.
// Kleur en helderheid (alfa, bij de zon van de bak) staan in acht bits op een logaritmische schaal. tBlok zegt per blok waar het staat.
const BR = 32, rand = R && R.blok.map((x) => x + 1), atlas = R && [BR * rand[0], rand[1] * 6, Math.ceil(R.blokken.length / BR) * rand[2]], grof = R && R.maat.map((x, k) => Math.ceil(x / R.blok[k]));
const RASTER = R && /* wgsl */`
@group(0) @binding(12) var tRaster: texture_3d<f32>;
@group(0) @binding(13) var tBlok: texture_3d<f32>;
fn rasterLicht(plek: vec3f, n: vec3f, oud: vec3f) -> vec3f {
  let q = clamp((plek - ${v3(R.laag)}) / ${R.cel.toFixed(2)} - 0.5, vec3f(0.0), ${v3(R.maat.map((x) => x - 1.001))}); let blok = vec3i(q / ${v3(R.blok)});
  let h = textureLoad(tBlok, blok, 0).xy; let nr = i32(h.x * 255.0 + 0.5) + 256 * i32(h.y * 255.0 + 0.5);
  if (nr == 65535) { return oud * b.zonVlak.rgb / vec3f(ZONBAK); }
  let o = q - vec3f(blok) * ${v3(R.blok)} + 0.5 + vec3f(f32(nr % ${BR}) * ${rand[0]}.0, 0.0, f32(nr / ${BR}) * ${rand[2]}.0); let w = n * n;
  var s = vec4f(0.0);
  for (var k = 0; k < 3; k++) { let r = f32(k * 2) + select(0.0, 1.0, n[k] < 0.0); s += w[k] * exp2(textureSampleLevel(tRaster, klem, vec3f(o.x, o.y + r * ${rand[1]}.0, o.z) / ${v3(atlas)}, 0.0) * ${R.stops}.0 + ${R.onder}.0); }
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
    ["tex(11, 'cube')] });", "tex(11, 'cube'), tex(12, '3d'), tex(13, '3d')] }); this.raster = device.createTexture({ size: [" + atlas + "], dimension: '3d', format: 'rgba8unorm', usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST }); this.rasterBlok = device.createTexture({ size: [" + grof + "], dimension: '3d', format: 'rg8unorm', usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST });"],
    ["resource: this.scherp.createView({ dimension: 'cube' }) }] });", "resource: this.scherp.createView({ dimension: 'cube' }) }, { binding: 12, resource: this.raster.createView() }, { binding: 13, resource: this.rasterBlok.createView() }] });"],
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
    for (const [van, naar] of PLEISTERS[pad]) { if (t.split(van).length !== 2) console.error(`pleister past niet in ${pad}: ${van}`); t = t.replace(van, () => naar.replaceAll('ZONBAK', zonBak)); }
    r.writeHead(200, kop); return r.end(t);
  }
  r.writeHead(200, { ...kop, 'content-length': statSync(f).size }); createReadStream(f).pipe(r);
}).listen(+POORT, '127.0.0.1', () => console.log(`http://localhost:${POORT}/`));
