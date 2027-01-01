// Toetst de glasreflecties in de volledige kijker, in een echte browser zonder venster.
//
//   node gereedschap/glasproef.mjs <site> <uit> <proef> [naam=waarde ...]
//
// site: een gebouwde map met data/ en lib/ (delen.mjs). De scripts en stijlen komen uit web/volledig naast dit bestand, of uit CODE=<map>.
// proef: bediening, staaf, schuin, gelijk of vergelijk (zie PROEVEN onderaan). Beelden en resultaat.json komen in <uit>/<proef>.
// Extra naam=waarde gaat als zoekwoord naar de pagina, bijvoorbeeld soort=regen of computer=1. Zonder computer=1 geldt het telefoonprofiel.
//
// De roze meetstaaf bestaat alleen hier: de proefserver zet er één regel voor in motor.js bij, en alleen de vlakopnamen tekenen hem.
// Playwright en Chromium komen uit PLAYWRIGHT en CHROMIUM, of van de vaste plek op deze Mac. Start een proef op de Mac van Tim via de rekenrij.
import { createReadStream, existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { createRequire } from 'node:module';
import { homedir } from 'node:os';
import { dirname, extname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const [site, map, proef, ...rest] = process.argv.slice(2), hier = dirname(fileURLToPath(import.meta.url));
const opties = Object.fromEntries(rest.map((r) => { const [k, ...v] = r.split('='); return [k, v.join('=')]; }));
const code = resolve(process.env.CODE || join(hier, '../web/volledig')), bron = resolve(site || ''), uit = join(resolve(map || ''), proef || '');
const { chromium } = createRequire(import.meta.url)(process.env.PLAYWRIGHT || join(homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node/node_modules/playwright-core'));
function zoekBrowser() {
  if (process.env.CHROMIUM) return process.env.CHROMIUM;
  const pw = join(homedir(), 'Library/Caches/ms-playwright');
  for (const d of readdirSync(pw).filter((n) => /^chromium_headless_shell-\d+$/.test(n)).sort((a, b) => b.split('-')[1] - a.split('-')[1]))
    for (const sub of readdirSync(join(pw, d))) { const p = join(pw, d, sub, 'chrome-headless-shell'); if (existsSync(p)) return p; }
  throw new Error('geen Chromium gevonden: zet CHROMIUM');
}

// ---------------------------------------------------------------- de server: de gegevens van de site met de code van nu
const SOORT = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.wasm': 'application/wasm', '.webp': 'image/webp', '.png': 'image/png', '.svg': 'image/svg+xml' };
const STAAFPLEK = '    if (glas && ruiten.length)';
const server = createServer((vraag, antwoord) => {
  const pad = decodeURIComponent(new URL(vraag.url, 'http://x').pathname).slice(1) || 'index.html';
  const eigen = /^[\w-]+\.(js|css)$/.test(pad) && existsSync(join(code, pad)), f = eigen ? join(code, pad) : join(bron, pad);
  if (pad.includes('..') || !statSync(f, { throwIfNoEntry: false })?.isFile()) { antwoord.writeHead(404).end(); return; }
  antwoord.setHeader('content-type', SOORT[extname(f)] || 'application/octet-stream');
  if (pad === 'index.html' || /^film\/.*\.js$/.test(pad) || pad === 'motor.js') {
    let t = readFileSync(f, 'utf8').replace(/\?v=[a-z0-9]+(?=["'])/g, '');          // één versie van elk script, ook naast de gebouwde pagina
    if (pad === 'motor.js') { if (t.split(STAAFPLEK).length !== 2) throw new Error('geen plek voor de meetstaaf in motor.js'); t = t.replace(STAAFPLEK, `    if (voor === 'R') window.tekenStaaf?.(p);\n${STAAFPLEK}`); }
    antwoord.end(t); return;
  }
  const s = createReadStream(f); antwoord.on('close', () => s.destroy()); s.pipe(antwoord);
});

// ---------------------------------------------------------------- hulp in de pagina
/** Wordt in de pagina gezet. Alles wat meer proeven nodig hebben: wachten, ergens gaan staan, tellen en de meetstaaf. */
function hulp() {
  const v = window.__station, raf = () => new Promise(requestAnimationFrame);
  const H = window.H = { raf, v,
    async beelden(n) { for (let i = 0; i < n; i++) await raf(); },
    zet({ oog, yaw, pitch = 0, fov = 55 }) { v.loper.zet({ oog, yaw, pitch, fov }); v.S.direct = 6; v.S.stil = 0; v.S.gewicht = 0; v.S.gewogen = false; v.motor.lijstNieuw = true; v.onrustig(65); },
    volg({ oog, yaw, pitch = 0 }) { Object.assign(v.loper, { pos: [...oog], yaw, pitch, wakker: true }); },
    laadt: () => v.stroom.onderweg > 0 || v.stroom.binnen.length > 0 || v.texturen.onderweg > 0 || v.planten.nog > 0,
    async rustig(n = 45, hoogstens = 20000) { const t = performance.now(); while ((v.S.direct || v.weer?.meteen || v.S.stil < n || H.laadt()) && performance.now() - t < hoogstens) await raf(); await H.beelden(3); return !H.laadt(); },
    tel() { const r = v.motor.rond; return { nr: r.nr, beelden: r.beelden.filter((b) => b.nu).map((b) => [b.sleutel, +r.gegevens[b.i * 40 + 5].toFixed(3), !!b.gaat]) }; },
    /** De grote ruit van de etalage links van de deur van het tramhuisje, met de plek van de staaf: 3 m ervoor en 65 cm opzij. */
    ruit() {
      const lijst = [];
      for (const [b, drie] of v.motor.glasBlokken) if (!v.model.zelf[b]) for (const t of drie) {
        const { p: [x, y, z], nx, ny, nz, d } = t, s = Math.sign(nx);
        if (x < -16 && x > -23 && z > 19 && z < 27 && y > 1.3 && y < 2.25 && nx * s > 0.83 && nx * s < 0.84 && nz * s > 0.54 && Math.abs(ny) < 0.001 && Math.abs(d * s + 3.2) < 0.05) lijst.push(t);
      }
      const t = lijst.sort((a, b) => b.opp - a.opp)[0];
      if (!t) return null;
      const s = Math.sign(t.nx), vlak = [t.nx * s, t.ny * s, t.nz * s, t.d * s];
      return { p: t.p, vlak, x: t.p.map((w, i) => w + 3 * vlak[i] + 0.65 * [-vlak[2], 0, vlak[0]][i]) };
    },
    /** Kijk vanaf deze loodrechte afstand zo naar de ruit dat de staaf in het midden hoort te spiegelen. langs: zoveel meter opzij langs het glas. */
    voor({ p, vlak, x }, afstand, langs = 0) {
      const n = vlak.slice(0, 3), t = [-n[2], 0, n[0]], in_ = (a, b) => a.reduce((s, w, i) => s + w * b[i], 0), ver = (q) => in_(q, n) - vlak[3];
      const q = p.map((w, i) => w + langs * t[i]), oog = q.map((w, i) => w + afstand * (n[i] - (t[i] * in_(x.map((a, j) => a - q[j]), t)) / ver(x)));
      return { oog, yaw: Math.atan2(oog[0] - q[0], oog[2] - q[2]), pitch: 0 };
    },
    async maakStaaf(x, maat = [0.14, 0.42, 0.14]) {
      const m = v.motor, d = m.device, code = `
        @group(0) @binding(0) var<uniform> vp: mat4x4f;
        @vertex fn vs(@builtin(vertex_index) i: u32) -> @builtin(position) vec4f {
          let j = array<u32, 36>(0,1,2,1,2,3,4,5,6,5,6,7,0,1,4,1,4,5,2,3,6,3,6,7,0,2,4,2,4,6,1,3,5,3,5,7)[i];
          let h = vec3f(f32(j & 1u), f32((j >> 1u) & 1u), f32((j >> 2u) & 1u)) - 0.5;
          return vp * vec4f(vec3f(${x.join(',')}) + h * vec3f(${maat.join(',')}), 1.0); }
        @fragment fn fs() -> @location(0) vec4f { return vec4f(4.0, 0.0, 4.0, 1.0); }`;
      const module = d.createShaderModule({ code });
      const pipe = await d.createRenderPipelineAsync({ layout: 'auto', vertex: { module, entryPoint: 'vs' }, fragment: { module, entryPoint: 'fs', targets: [{ format: m.beeldFormaat }] }, depthStencil: { format: 'depth32float', depthWriteEnabled: true, depthCompare: 'greater' } });
      const groep = d.createBindGroup({ layout: pipe.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: m.rondBuf } }] });
      window.staafAan = true;
      // rondData[269] is 3 in een opname, en alleen een vlakopname heeft een snijvlak: niet in de kubussen van de ruimten
      window.tekenStaaf = (p) => { if (!window.staafAan || m.rondData[269] !== 3 || Math.hypot(...m.rondData.subarray(272, 275)) < 0.5) return; p.setPipeline(pipe); p.setBindGroup(0, groep); p.draw(36); };
    },
    /** Roze beeldpunten in het eindbeeld, geteld in een vierkant rond het midden. Leest het opgestapelde beeld, dus wat naar het scherm gaat. */
    async roze(half = 16, midden = [0.5, 0.5]) {
      const m = v.motor, d = m.device, [B, Hh] = m.uit, n = 2 * half, x0 = Math.round(B * midden[0]) - half, y0 = Math.round(Hh * midden[1]) - half, G = GPUBufferUsage;
      const b = d.createBuffer({ size: n * n * 16, usage: G.STORAGE | G.COPY_SRC }), l = d.createBuffer({ size: n * n * 16, usage: G.MAP_READ | G.COPY_DST });
      H.roosP ||= await d.createComputePipelineAsync({ layout: 'auto', compute: { module: d.createShaderModule({ code: `@group(0) @binding(0) var t: texture_2d<f32>; @group(0) @binding(1) var<storage, read_write> u: array<vec4f>; override n: u32 = 32; override x0: i32 = 0; override y0: i32 = 0;
        @compute @workgroup_size(8, 8) fn cs(@builtin(global_invocation_id) i: vec3u) { if (i.x < n && i.y < n) { u[i.y * n + i.x] = textureLoad(t, vec2i(i.xy) + vec2i(x0, y0), 0); } }` }), entryPoint: 'cs', constants: { n, x0, y0 } } });
      const e = d.createCommandEncoder(), c = e.beginComputePass();
      c.setPipeline(H.roosP); c.setBindGroup(0, d.createBindGroup({ layout: H.roosP.getBindGroupLayout(0), entries: [{ binding: 0, resource: m.stapel[m.tel].createView() }, { binding: 1, resource: { buffer: b } }] })); c.dispatchWorkgroups(Math.ceil(n / 8), Math.ceil(n / 8)); c.end();
      e.copyBufferToBuffer(b, 0, l, 0, n * n * 16); d.queue.submit([e.finish()]); await l.mapAsync(GPUMapMode.READ);
      const u = new Float32Array(l.getMappedRange()), bel = 2 ** v.S.stops; let tel = 0;
      // roze is magenta: rood en blauw allebei duidelijk boven groen, in het licht zoals het op het scherm komt
      for (let i = 0; i < n * n; i++) if (Math.min(u[i * 4], u[i * 4 + 2]) * bel - u[i * 4 + 1] * bel > 0.05) tel++;
      l.unmap(); l.destroy(); b.destroy();
      return tel;
    },
  };
}

// ---------------------------------------------------------------- de proeven
const AFSTANDEN = [1.5, 4, 8, 12, 16, 24, 32], STANDEN = ['null', '0', '1', '2', '3', '4'];
const PROEVEN = {
  /** Elke stand via de keuzelijst, zonder herladen. Blijven camera, tijd en weer staan? Klopt de teller, en stopt het opnemen bij nul? */
  async bediening({ tab, foto, r }) {
    await tab.evaluate(async () => { window.zelfdePagina = true; const d = H.ruit(); H.zet(H.voor(d, 8)); await H.rustig(); });
    await tab.evaluate(() => { document.querySelector('#toneel').classList.remove('kaal'); });
    await tab.tap('#meer > summary'); await tab.locator('#glasgrens').scrollIntoViewIfNeeded();
    const houding = () => tab.evaluate(() => { const { loper: l, weer: w } = H.v; return JSON.stringify([l.pos, l.yaw, l.pitch, l.fov, w && [+w.tijd || null, w.doel, w.tempo], window.zelfdePagina]); });
    const was = await houding(); r.standen = []; await foto('menu');
    for (const [i, stand] of [...STANDEN, 'null'].entries()) {
      // om en om met de keuzelijst zelf en met het toetsenbord: het cijfer kiest de stand. Pijltjes openen op een Mac eerst de lijst
      if (i % 2) { await tab.focus('#glasgrens'); await tab.keyboard.press(stand); } else await tab.selectOption('#glasgrens', stand);
      const gekozen = await tab.inputValue('#glasgrens');
      const meet = await tab.evaluate(async () => {
        const rij = []; for (let i = 0; i < 80; i++) { await H.raf(); rij.push(H.tel()); }
        const na = rij.slice(40), vol = na.map((x) => x.beelden.filter((b) => b[1] > 0 && !b[2]).length);
        return { grens: H.v.motor.glasgrens ?? null, doel: H.v.motor.rond.doel, meest: Math.max(...vol), nog: Math.max(...na.map((x) => x.beelden.filter((b) => b[2] && b[1] > 0).length)), opnamen: na.at(-1).nr - na[0].nr, regel: document.querySelector('#m-glas').textContent };
      });
      r.standen.push({ stand, gekozen, toets: i % 2 ? 'toetsenbord' : 'keuzelijst', ...meet, zelfde: await houding() === was });
      console.log(JSON.stringify(r.standen.at(-1)));
    }
    r.goed = r.standen.every((s) => s.gekozen === s.stand && s.zelfde && s.meest <= s.doel && (s.stand === 'null' || s.doel === +s.stand) && (s.stand !== '0' || (!s.opnamen && !s.meest)));
  },
};

// ---------------------------------------------------------------- draaien
if (!PROEVEN[proef] || !existsSync(join(bron, 'data/inhoud.json'))) { console.error(`node glasproef.mjs <site> <uit> <${Object.keys(PROEVEN).join('|')}>`); process.exit(2); }
mkdirSync(uit, { recursive: true });
await new Promise((ok) => server.listen(0, '127.0.0.1', ok));
const r = { proef, datum: new Date(), model: JSON.parse(readFileSync(join(bron, 'data/inhoud.json'))).versie, opties, fouten: [] }, t0 = Date.now();
let browser;
try {
  browser = await chromium.launch({ executablePath: zoekBrowser(), args: ['--use-angle=metal', '--enable-unsafe-webgpu', '--mute-audio', '--ignore-gpu-blocklist'] });
  const { maat = '1280x720', schaal = '1', ...zoekwoorden } = opties, [width, height] = maat.split('x').map(Number);
  const ctx = await browser.newContext({ viewport: { width, height }, screen: { width, height }, deviceScaleFactor: +schaal, hasTouch: true }), tab = await ctx.newPage();
  tab.on('pageerror', (e) => r.fouten.push(e.message.slice(0, 400)));
  tab.on('console', (m) => { if (m.type() === 'error' || /validation error|device lost/i.test(m.text())) r.fouten.push(m.text().slice(0, 400)); });
  tab.on('response', (x) => { if (x.status() >= 400 && !x.url().includes('favicon')) r.fouten.push(`${x.status()} ${x.url()}`); });
  const zoek = new URLSearchParams({ film: 'uit', blur: '0', vooruit: 'uit', kaal: '1', tijd: '1937-06-21T15:00Z', soort: 'licht', ...(zoekwoorden.computer ? {} : { telefoon: '1' }), ...zoekwoorden });
  await tab.goto(`http://127.0.0.1:${server.address().port}/?${zoek}`, { waitUntil: 'domcontentloaded' });
  await tab.waitForFunction(() => (window.__station?.klaar && __station.weer && __station.motor.planten) || document.querySelector('#toneel.mis') || window.__station?.motor?.fouten?.length, null, { timeout: 90000 });
  await tab.evaluate(hulp);
  Object.assign(r, await tab.evaluate(() => ({ kaart: H.v.motor.kaart, profiel: H.v.KEUZE.naam, maat: H.v.motor.uit, spiegel: H.v.motor.rond.N })));
  console.log(`${proef}: ${r.profiel}, ${r.maat.join(' × ')}, model ${r.model}, klaar na ${((Date.now() - t0) / 1000).toFixed(1)} s`);
  await PROEVEN[proef]({ tab, ctx, r, foto: (naam, o = {}) => tab.screenshot({ path: join(uit, `${naam}.jpg`), quality: 90, ...o }) });
  r.fouten.push(...await tab.evaluate(() => H.v.motor.fouten.slice(0, 5)));
} catch (e) { r.fouten.push(e.message); } finally {
  await browser?.close(); server.close(); server.closeAllConnections();
  r.goed = !!r.goed && !r.fouten.length; r.seconden = (Date.now() - t0) / 1000;
  writeFileSync(join(uit, 'resultaat.json'), JSON.stringify(r, null, 1));
  console.log(r.goed ? 'GOED' : 'NIET GOED', r.fouten.slice(0, 4).join('\n')); process.exitCode = r.goed ? 0 : 1;
}
