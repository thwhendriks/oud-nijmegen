// Toetst de glasreflecties in de volledige kijker, in een echte browser zonder venster.
//
//   node gereedschap/glasproef.mjs <site> <uit> <proef> [naam=waarde ...]
//
// site: een gebouwde map met data/ en lib/ (delen.mjs). De scripts en stijlen komen uit web/volledig naast dit bestand, of uit CODE=<map>.
// proef: menu, bediening, staaf, schuin, ruiten, winst, verdeling, vergelijk of gelijk (zie PROEVEN onderaan). Beelden en resultaat.json komen in <uit>/<proef>.
// Extra naam=waarde gaat als zoekwoord naar de pagina, bijvoorbeeld soort=regen of computer=1. Zonder computer=1 geldt het telefoonprofiel.
// motor=webkit draait de proef in de browsermotor van Safari (webkit.mjs) in plaats van in Chromium. Niet voor gelijk, en bij bediening zonder het toetsenbord.
//
// De roze meetstaaf bestaat alleen hier: de proefserver zet er één regel voor in motor.js bij, en alleen de vlakopnamen tekenen hem.
// Playwright en Chromium komen uit PLAYWRIGHT en CHROMIUM, of van de vaste plek op deze Mac. Start een proef op de Mac van Tim via de rekenrij.
import { createReadStream, existsSync, mkdirSync, readFileSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { createRequire } from 'node:module';
import { homedir } from 'node:os';
import { dirname, extname, join, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';
import { maakWebkit } from './webkit.mjs';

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
let nu = code, webkit = null;               // de proef gelijk wisselt hem
const STAAFPLEK = '    if (glas && ruiten.length)';
const server = createServer((vraag, antwoord) => {
  if (webkit?.haak(vraag, antwoord)) return;
  const pad = decodeURIComponent(new URL(vraag.url, 'http://x').pathname).slice(1) || 'index.html';
  const eigen = /^[\w-]+\.(js|css)$/.test(pad) && existsSync(join(nu, pad)), f = eigen ? join(nu, pad) : join(bron, pad);
  if (pad.includes('..') || !statSync(f, { throwIfNoEntry: false })?.isFile()) { antwoord.writeHead(404).end(); return; }
  antwoord.setHeader('content-type', SOORT[extname(f)] || 'application/octet-stream');
  if (pad === 'index.html' || /^film\/.*\.js$/.test(pad) || pad === 'motor.js') {
    let t = readFileSync(f, 'utf8').replace(/\?v=[a-z0-9]+(?=["'])/g, '');          // één versie van elk script, ook naast de gebouwde pagina
    if (webkit && pad === 'index.html') t = t.replace('<head>', `<head>${webkit.inPagina}`);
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
    /** Vanaf nu een klok die per beeld precies 1/60 s verder gaat, en pas een volgend beeld als de videokaart klaar is. */
    klokVast() {
      let t = 1e6; const m = v.motor, k = m.rond, echt = requestAnimationFrame.bind(window), rij = []; let bezig = false; performance.now = () => t;
      m.vragen = null; Object.assign(m.meting, { gpu: 0, venster: 0 }); m.nr = 102400; m.peiling = null; Object.assign(k, { kosten: 0, belasting: 0, druk: false, pas: 0, vaart: 0, wanneer: 0, krapTot: 0, dwarsTot: 0, zij: null });
      const tik = async () => { await v.motor.device.queue.onSubmittedWorkDone(); await new Promise((ok) => setTimeout(ok, 0)); await new Promise((ok) => setTimeout(ok, 0)); t += 1000 / 60; bezig = false; for (const f of rij.splice(0)) f(t); };
      window.requestAnimationFrame = (f) => { rij.push(f); if (!bezig) { bezig = true; echt(tik); } return 0; };
    },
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
    /** Maakt de staaf. Daarna kiest window.staaf = [x, y, z] zijn plek, en null haalt hem weg. window.roze = vlak maakt de hele opname van dat vlak roze. */
    async maakStaaf(maat = [0.14, 0.42, 0.14]) {
      const m = v.motor, d = m.device, G = GPUBufferUsage, plek = d.createBuffer({ size: 32, usage: G.UNIFORM | G.COPY_DST }), code = `
        struct Plek { p: vec4f, maat: vec4f };
        @group(0) @binding(0) var<uniform> vp: mat4x4f; @group(0) @binding(1) var<uniform> s: Plek;
        @vertex fn vs(@builtin(vertex_index) i: u32) -> @builtin(position) vec4f {
          if (s.p.w > 1.5) { return vec4f(f32((i << 1u) & 2u) * 2.0 - 1.0, f32(i & 2u) * 2.0 - 1.0, 0.5, 1.0); }
          let j = array<u32, 36>(0,1,2,1,2,3,4,5,6,5,6,7,0,1,4,1,4,5,2,3,6,3,6,7,0,2,4,2,4,6,1,3,5,3,5,7)[i];
          return vp * vec4f(s.p.xyz + (vec3f(f32(j & 1u), f32((j >> 1u) & 1u), f32((j >> 2u) & 1u)) - 0.5) * s.maat.xyz, 1.0); }
        @fragment fn fs() -> @location(0) vec4f { return vec4f(4.0, 0.0, 4.0, 1.0); }`;
      const module = d.createShaderModule({ code }), maak = (depthCompare) => d.createRenderPipelineAsync({ layout: laag, vertex: { module, entryPoint: 'vs' }, fragment: { module, entryPoint: 'fs', targets: [{ format: m.beeldFormaat }] }, depthStencil: { format: 'depth32float', depthWriteEnabled: true, depthCompare } });
      const groepLaag = d.createBindGroupLayout({ entries: [0, 1].map((binding) => ({ binding, visibility: GPUShaderStage.VERTEX, buffer: { type: 'uniform' } })) }), laag = d.createPipelineLayout({ bindGroupLayouts: [groepLaag] });
      const [echt, vol] = await Promise.all([maak('greater'), maak('always')]), groep = d.createBindGroup({ layout: groepLaag, entries: [{ binding: 0, resource: { buffer: m.rondBuf } }, { binding: 1, resource: { buffer: plek } }] });
      // rondData[269] is 3 in een opname, en alleen een vlakopname heeft een snijvlak: niet in de kubussen van de ruimten
      window.tekenStaaf = (p) => {
        const n = m.rondData.subarray(272, 275); if (m.rondData[269] !== 3 || Math.hypot(...n) < 0.5) return;
        const roos = window.roze && n[0] * window.roze[0] + n[1] * window.roze[1] + n[2] * window.roze[2] > 0.9999 && Math.abs(m.rondData[275] - 0.045 - window.roze[3]) < 0.021;
        if (!roos && !window.staaf) return;
        d.queue.writeBuffer(plek, 0, Float32Array.of(...(window.staaf || [0, 0, 0]), roos ? 2 : 1, ...maat, 0));
        p.setPipeline(roos ? vol : echt); p.setBindGroup(0, groep); p.draw(roos ? 3 : 36);
      };
    },
    /** Waar hoort een staaf te staan om vanaf hier midden op deze plek van de ruit te spiegelen? */
    plekVoor(p, vlak, ver = 3) { const o = v.loper.oog, d = p.map((w, i) => w - o[i]), l = Math.hypot(...d), r = d.map((w) => w / l), q = 2 * r.reduce((s, w, i) => s + w * vlak[i], 0); return p.map((w, i) => w + ver * (r[i] - q * vlak[i])); },
    /** En andersom: waar op het scherm (0..1) is het spiegelbeeld van x in dit vlak te zien? null: achter je of buiten beeld. */
    opScherm(x, vlak) { const a = 2 * (x[0] * vlak[0] + x[1] * vlak[1] + x[2] * vlak[2] - vlak[3]), q = x.map((w, i) => w - a * vlak[i]), m = v.motor.vp, [u, h, w] = [0, 1, 3].map((k) => m[k] * q[0] + m[4 + k] * q[1] + m[8 + k] * q[2] + m[12 + k]); return w > 0 && Math.abs(u) < w && Math.abs(h) < w ? [0.5 + u / w / 2, 0.5 - h / w / 2] : null; },
    /** Laat alle vlakken opnieuw opnemen, ook bij een stilstaande camera: er is iets veranderd aan wat ze spiegelen. */
    opnieuw() { for (const b of v.motor.rond.beelden) b.licht += 9; v.S.gewicht = 0; v.S.stil = 3; v.onrustig(30); },
    /** Begint met lege vlakken en wacht tot elke opname helemaal is opgebouwd: met meer vlakken duurt dat langer. */
    async leeg() { const k = v.motor.rond; k.beelden.length = 0; k.zij = null; H.opnieuw(); await H.beelden(20); for (let i = 0; i < 150 && !k.beelden.every((b) => b.gaat || (b.nu && b.aantal >= 8)); i++) await H.raf(); await H.beelden(24); },
    /** Scherpte en detail vast: de planner neemt minder vaak op als de regelaar het beeld verlaagt, en dat hangt af van wat de videokaart verder te doen heeft. */
    scherpteVast() { v.S.vast = v.S.schaal = 1; v.R.grover = 1; },
    /** Zet het weer stil, zodat twee beelden na elkaar alleen door de proef verschillen. */
    weerStil(aan = true) { if (v.glas) v.glas.proef.vast = aan; else if (v.weer) v.weer.stap = ((f) => function (dt, ...w) { return f.call(this, aan ? 0 : dt, ...w); })(v.weer.stap); },
    /** Leest een stuk van het opgestapelde beeld: wat naar het scherm gaat, in lineair licht maal de belichting. midden in delen van het scherm. */
    async lees(breed, hoog, midden = [0.5, 0.5]) {
      const m = v.motor, d = m.device, [B, Hh] = m.uit, G = GPUBufferUsage, x0 = Math.max(0, Math.min(B - breed, Math.round(B * midden[0] - breed / 2))), y0 = Math.max(0, Math.min(Hh - hoog, Math.round(Hh * midden[1] - hoog / 2)));
      H.leesP ||= await d.createComputePipelineAsync({ layout: 'auto', compute: { module: d.createShaderModule({ code: `@group(0) @binding(0) var t: texture_2d<f32>; @group(0) @binding(1) var<storage, read_write> u: array<vec2u>; @group(0) @binding(2) var<uniform> k: vec4i;
        @compute @workgroup_size(8, 8) fn cs(@builtin(global_invocation_id) i: vec3u) { let g = vec2i(i.xy); if (g.x < k.z && g.y < k.w) { let c = textureLoad(t, g + k.xy, 0); u[i.y * u32(k.z) + i.x] = vec2u(pack2x16float(c.rg), pack2x16float(c.ba)); } }` }), entryPoint: 'cs' } });
      const n = breed * hoog * 8, b = d.createBuffer({ size: n, usage: G.STORAGE | G.COPY_SRC }), l = d.createBuffer({ size: n, usage: G.MAP_READ | G.COPY_DST }), k = d.createBuffer({ size: 16, usage: G.UNIFORM | G.COPY_DST });
      d.queue.writeBuffer(k, 0, Int32Array.of(x0, y0, breed, hoog));
      const e = d.createCommandEncoder(), c = e.beginComputePass(), bel = 2 ** v.S.stops;
      c.setPipeline(H.leesP); c.setBindGroup(0, d.createBindGroup({ layout: H.leesP.getBindGroupLayout(0), entries: [{ binding: 0, resource: m.stapel[m.tel].createView() }, { binding: 1, resource: { buffer: b } }, { binding: 2, resource: { buffer: k } }] })); c.dispatchWorkgroups(Math.ceil(breed / 8), Math.ceil(hoog / 8)); c.end();
      e.copyBufferToBuffer(b, 0, l, 0, n); d.queue.submit([e.finish()]); await l.mapAsync(GPUMapMode.READ);
      const h = new Uint16Array(l.getMappedRange()), uit = new Float32Array(breed * hoog * 3);
      for (let i = 0; i < breed * hoog; i++) for (let q = 0; q < 3; q++) { const w = h[i * 4 + q], x = (w >> 10) & 31; uit[i * 3 + q] = (w >> 15 ? -1 : 1) * (x ? 2 ** (x - 15) * (1 + (w & 1023) / 1024) : 2 ** -14 * ((w & 1023) / 1024)) * bel; }
      l.unmap(); l.destroy(); b.destroy(); k.destroy();
      return uit;
    },
    /** Roze beeldpunten in een vierkant van 32 × 32 rond deze plek in het eindbeeld: rood en blauw allebei duidelijk boven groen. */
    async roos(midden = [0.5, 0.5], zijde = 32) { const u = await H.lees(zijde, zijde, midden); let n = 0; for (let i = 0; i < u.length; i += 3) if (Math.min(u[i], u[i + 2]) - u[i + 1] > 0.05) n++; return n; },
    regel(welke) { v.motor.glasregel = welke ? v.glas.regels[welke] : null; },
    grens(n) { v.motor.glasgrens = n; },
    vlakken: () => v.motor.rond.beelden.filter((b) => b.nu && !b.gaat).map((b) => b.sleutel),
  };
}

// ---------------------------------------------------------------- de proeven
const AFSTANDEN = [1.5, 4, 8, 12, 16, 24, 32], STANDEN = ['null', '0', '1', '2', '3', '4'];
/** [naam, verdeelregel, grens]: versie 7 zoals hij is, met een vierde vlak erbij, en met evenveel vlakken maar anders verdeeld. */
const VARIANTEN = [['versie 7', null, null], ['vier vlakken', null, 4], ['delen hersteld', 'herstel', null], ['op verschuiving', 'verschuiving', null]].filter(([n]) => !opties.variant || opties.variant.split(',').some((q) => n.includes(q)));
/** Plekken om de verdeling te beoordelen: [naam, { oog, yaw, pitch }]. De plekken voor het tramhuisje komen uit H.voor. */
const PLEKKEN = [['perron', { oog: [-24.36, 2.23, -19], yaw: Math.PI, pitch: 0.1 }], ['langs de perrongevel', { oog: [-45, 2.3, -19], yaw: 4.2, pitch: 0.1 }], ['plein', { oog: [-14, 1.8, 21], yaw: 0, pitch: 0.05 }], ['tramhuisje opzij', { oog: [-15.5, 1.8, 25.4], yaw: 1, pitch: 0 }], ['hal', { oog: [5, 2.3, -6], yaw: 2.2, pitch: 0.12 }]];
const RUSTIG = { oog: [30, 1.8, 30], yaw: Math.PI, pitch: 0 };          // in de rijwielstalling: hoogstens één vlak in beeld, en vier als je een kwartslag draait
const begin = (tab) => tab.evaluate(async () => { H.scherpteVast(); H.weerStil(); H.zet({ oog: [-15.5, 1.8, 25.4], yaw: 1 }); await H.rustig(); await H.maakStaaf(); window.doel = H.ruit(); return window.doel; });
const PROEVEN = {
  /** Alleen kijken: het menu op de plek van Scherpte, en de regel bij het lopen. Werkt ook met een oudere versie (CODE), voor een beeld van voor en na. */
  async menu({ tab, foto, r }) {
    await tab.evaluate(async () => { H.zet(H.voor(H.ruit(), 6)); await H.rustig(); document.querySelector('#toneel').classList.remove('kaal'); });
    await foto('dicht'); await tab.tap('#meer > summary'); if (await tab.locator('#glasmeet').count()) await tab.check('#glasmeet');
    await tab.evaluate(() => { const m = document.querySelector('.meer'); m.scrollTop = document.querySelector('#scherpte').closest('label').offsetTop - m.offsetTop - 90; }); await tab.waitForTimeout(900); await foto('open');
    await tab.tap('#meer > summary'); await tab.evaluate(async () => { const d = H.ruit(); for (let i = 0; i < 150; i++) { H.volg(H.voor(d, 6 - i * 0.012, i * 0.008)); await H.raf(); } }); await foto('lopen'); r.goed = true;
  },
  /** Elke stand via de keuzelijst, zonder herladen. Blijven camera, tijd en weer staan? Klopt de teller, en stopt het opnemen bij nul? */
  async bediening({ tab, foto, r }) {
    await tab.evaluate(async () => { window.zelfdePagina = true; const d = H.ruit(); H.zet(H.voor(d, 8)); await H.rustig(); });
    await tab.evaluate(() => { document.querySelector('#toneel').classList.remove('kaal'); });
    await tab.tap('#meer > summary'); await tab.locator('#glasgrens').scrollIntoViewIfNeeded();
    const houding = () => tab.evaluate(() => { const { loper: l, weer: w } = H.v; return JSON.stringify([l.pos, l.yaw, l.pitch, l.fov, w && [+w.tijd || null, w.doel, w.tempo], window.zelfdePagina]); });
    const was = await houding(); r.standen = []; await foto('menu');
    for (const [i, stand] of [...STANDEN, 'null'].entries()) {
      // om en om met de keuzelijst zelf en met het toetsenbord: het cijfer kiest de stand. Pijltjes openen op een Mac eerst de lijst
      if (i % 2 && !webkit) { await tab.focus('#glasgrens'); await tab.keyboard.press(stand); } else await tab.selectOption('#glasgrens', stand);
      const gekozen = await tab.inputValue('#glasgrens');
      const meet = await tab.evaluate(async () => {
        const rij = []; for (let i = 0; i < 80; i++) { await H.raf(); rij.push(H.tel()); }
        const na = rij.slice(40), vol = na.map((x) => x.beelden.filter((b) => b[1] > 0 && !b[2]).length);
        return { grens: H.v.motor.glasgrens ?? null, doel: H.v.motor.rond.doel, meest: Math.max(...vol), nog: Math.max(...na.map((x) => x.beelden.filter((b) => b[2] && b[1] > 0).length)), opnamen: na.at(-1).nr - na[0].nr, regel: document.querySelector('#m-glas').textContent };
      });
      r.standen.push({ stand, gekozen, toets: i % 2 && !webkit ? 'toetsenbord' : 'keuzelijst', ...meet, zelfde: await houding() === was });
      console.log(JSON.stringify(r.standen.at(-1)));
    }
    r.goed = r.standen.every((s) => s.gekozen === s.stand && s.zelfde && s.meest <= s.doel && (s.stand === 'null' || s.doel === +s.stand) && (s.stand !== '0' || (!s.opnamen && !s.meest)));
  },
  /** De roze staaf op alle zeven afstanden voor de etalage van het tramhuisje, geteld in het eindbeeld. */
  async staaf({ tab, foto, r }) {
    r.doel = await begin(tab); r.rijen = [];
    for (const [naam, regel, grens] of [...VARIANTEN, ...(opties.variant ? [] : [['zonder staaf', null, null]])]) for (const a of AFSTANDEN) {
      const m = await tab.evaluate(async ({ regel, grens, a, aan }) => { H.regel(regel); H.grens(grens); window.staaf = aan ? doel.x : null; H.zet(H.voor(doel, a)); const af = await H.rustig(40); return { roze: await H.roos(), vlakken: H.vlakken(), af }; }, { regel, grens, a, aan: naam !== 'zonder staaf' });
      r.rijen.push({ naam, a, ...m }); await foto(`${naam.replaceAll(' ', '-')}-${a}`, { clip: { x: 440, y: 210, width: 400, height: 300 } });
      console.log(naam, a, m.roze, m.vlakken.join(' '));
    }
    const ziet = (naam) => r.rijen.filter((x) => x.naam === naam).map((x) => x.roze > 0);
    r.goed = ziet('zonder staaf').every((x) => !x) && ziet('op verschuiving').every(Boolean);
  },
  /** Schuin langs de etalage lopen, van 6 naar 2,2 m en terug. In elk beeld: is de staaf te zien waar hij hoort? */
  async schuin({ tab, r }) {
    await begin(tab); r.rijen = [];
    for (const [naam, regel, grens] of VARIANTEN) for (const richting of ['naar de ruit', 'van de ruit af']) {
      const m = await tab.evaluate(async ({ regel, grens, terug }) => {
        const { p, vlak, x } = doel, t = [-vlak[2], 0, vlak[0]], plek = (f) => { const g = terug ? 1 - f : f, e = 6 - 3.8 * g, l = -2.5 + 2.28 * g, oog = p.map((w, i) => w + e * vlak[i] + l * t[i]); return { oog, yaw: Math.atan2(oog[0] - p[0], oog[2] - p[2]) }; };
        H.regel(regel); H.grens(grens); window.staaf = x; H.zet(plek(0)); await H.rustig(40);
        const n = 180, lees = []; let wissels = 0, was = '';
        for (let i = 0; i < n; i++) { H.volg(plek(i / (n - 1))); await H.raf(); const s = H.opScherm(x, vlak), nu = H.vlakken().sort().join(' '); if (was && nu !== was) wissels++; was = nu; if (s && i > 2) lees.push(H.roos(s)); }
        const roze = await Promise.all(lees); let gat = 0, langst = 0; for (const q of roze) { gat = q < 8 ? gat + 1 : 0; langst = Math.max(langst, gat); }
        return { beelden: roze.length, weg: roze.filter((q) => q < 8).length, langst, wissels, roze };
      }, { regel, grens, terug: richting !== 'naar de ruit' });
      r.rijen.push({ naam, richting, ...m }); console.log(naam, richting, `${m.weg} van ${m.beelden} beelden zonder staaf, langste gat ${m.langst}, ${m.wissels} wissels`);
    }
    r.goed = r.rijen.filter((x) => x.naam === 'op verschuiving').every((x) => x.langst <= 2);
  },
  /** Elke ruit in beeld krijgt om de beurt een staaf op 3 m: welke ruit verliest zijn spiegelbeeld bij welke verdeling? Elke verdeling begint zonder opnamen, want anders
   *  houdt hij het vlak dat er van de vorige nog stond. "eigen" is het ideaal: alleen deze ruit, met een eigen opname. beeld=1 bewaart van elke ruit een uitsnede. */
  async ruiten({ tab, foto, r }) {
    await begin(tab); r.rijen = [];
    const wijzen = [['eigen', null, 1], ['versie 7', null, null], ['versie 7, vier vlakken', null, 4], ['nieuw', 'verschuiving', null], ['nieuw, vier vlakken', 'verschuiving', 4]];
    const plekken = [...[1.5, 4, 8, 16].map((a) => [`tramhuisje ${a} m`, a]), ...PLEKKEN].filter(([n]) => !opties.plek || opties.plek.split(',').some((q) => n.includes(q)));
    for (const [waar, plek] of plekken) {
      const ruiten = await tab.evaluate(async (plek) => {
        H.regel(null); H.grens(null); window.staaf = null; H.zet(typeof plek === 'number' ? H.voor(doel, plek) : plek); await H.rustig(40);
        const per = new Map(), r = H.v.motor.rond; for (const f of r.lijst) { const b = r.beelden.find((b) => b.sleutel === f.sleutel), pixels = Math.round(b ? b.pixels : f.pixels); if (f.punt && pixels > 400) per.set(f.sleutel, { sleutel: f.sleutel, punt: f.punt, vlak: f.vlak, pixels }); }        // de planner telt een ruit met een eigen opname anderhalf keer zo zwaar
        return [...per.values()].sort((a, b) => b.pixels - a.pixels).slice(0, 5);
      }, plek);
      const rijen = ruiten.map((ruit) => ({ waar, ...ruit, roze: {} })), vlakken = {};
      for (const [naam, regel, grens] of wijzen) for (const [i, ruit] of ruiten.entries()) {
        const m = await tab.evaluate(async ({ naam, regel, grens, i, ruit }) => {
          const alleen = naam === 'eigen', m = H.v.motor; window.staaf = H.plekVoor(ruit.punt, ruit.vlak);
          if (alleen) m.glasregel = { ruim: true, kies: (l) => l.filter((f) => f.sleutel === ruit.sleutel).map((f) => Object.assign(f, { marge: 0.03, uit: 0.03 })), volg: (b, f) => { b.marge = f.marge; b.uit = f.uit; }, samen: 0.03 }; else H.regel(regel);
          H.grens(grens); if (alleen || !i) await H.leeg(); else { H.opnieuw(); await H.beelden(46); }
          const s = H.opScherm(window.staaf, ruit.vlak); return { roze: await H.roos(s || [0.5, 0.5]), vlakken: H.vlakken(), s };
        }, { naam, regel, grens, i, ruit });
        rijen[i].roze[naam] = m.roze; if (naam !== 'eigen') vlakken[naam] = m.vlakken;
        if (opties.beeld && m.s) { const [B, Hh] = r.maat, x = Math.max(0, Math.min(B - 320, m.s[0] * B - 160)), y = Math.max(0, Math.min(Hh - 240, m.s[1] * Hh - 120)); await foto(`${waar}-${ruit.sleutel}-${naam}`.replace(/[^\w.-]+/g, '-'), { clip: { x, y, width: 320, height: 240 } }); }
      }
      console.log(waar, JSON.stringify(vlakken)); for (const x of rijen) console.log('  ', x.sleutel, x.pixels, JSON.stringify(x.roze)); r.rijen.push(...rijen.map((x) => ({ ...x, vlakken })));
    }
    // Alleen ruiten waarin de staaf bij een eigen opname te zien is tellen mee. Een ruit ziet hem als er minstens een kwart van over is.
    const telt = r.rijen.filter((x) => x.roze.eigen > 30), ziet = (k) => telt.filter((x) => x.roze[k] > x.roze.eigen / 4), glas = (l) => l.reduce((s, x) => s + x.pixels, 0);
    r.samen = Object.fromEntries(wijzen.map(([k]) => [k, { ruiten: ziet(k).length, glas: +(glas(ziet(k)) / glas(telt)).toFixed(3) }])); console.log('samen', JSON.stringify(r.samen)); r.goed = r.samen.nieuw.glas >= r.samen['versie 7'].glas;
  },
  /** Hoe ver zit elke verdeling van het ideaal af? Het ideaal: elke ruit in beeld met een eigen opname, één voor één gemaakt. Ruiten die je door elkaar heen ziet hebben er
   *  daarin tegelijk een, want anders klopt er altijd maar één. Telt het verschil in helderheid op alle beeldpunten met glas, en zet het af tegen hetzelfde beeld
   *  zonder vlakopnamen (100%). */
  async winst({ tab, foto, r }) {
    await begin(tab); r.plekken = []; const rijen = [...VARIANTEN, ...(opties.variant ? [] : [['op verschuiving, vier vlakken', 'verschuiving', 4]])];
    const plekken = [...[1.5, 4, 8, 12, 16].map((a) => [`tramhuisje ${a} m`, a]), ...PLEKKEN].filter(([n]) => !opties.plek || opties.plek.split(',').some((q) => n.includes(q)));
    for (const [waar, plek] of plekken) {
      const ruiten = await tab.evaluate(async (plek) => {
        const m = H.v.motor; m.glasregel = null; H.grens(null); window.staaf = window.roze = null; window.ideaal = null; H.zet(typeof plek === 'number' ? H.voor(doel, plek) : plek); await H.rustig(40);
        window.kleinbeeld = async () => { const [B, Hh] = m.uit, u = await H.lees(B, Hh), n = (B >> 1) * (Hh >> 1), y = new Float32Array(n), roos = new Float32Array(n), oog = (c) => (Math.max(0, c) / (1 + Math.max(0, c))) ** (1 / 2.2); for (let q = 0; q < n; q++) { const i = ((q / (B >> 1) | 0) * 2 * B + (q % (B >> 1)) * 2) * 3; y[q] = 0.2126 * oog(u[i]) + 0.7152 * oog(u[i + 1]) + 0.0722 * oog(u[i + 2]); roos[q] = Math.min(u[i], u[i + 2]) - u[i + 1]; } return { y, roos }; };
        const per = new Map(); for (const f of m.rond.lijst) if (f.pixels > 300 && !f.kop) per.set(f.sleutel, { sleutel: f.sleutel, vlak: f.vlak, pixels: f.pixels });
        return [...per.values()].sort((a, b) => b.pixels - a.pixels).slice(0, 6);
      }, plek);
      // Eerst per ruit: welke beeldpunten zijn van haar? Dan het ideaal: die ruit met een eigen opname, en de ruiten die je erdoorheen of ervoor ziet ook.
      await tab.evaluate(async (ruiten) => {
        const m = H.v.motor, alleen = async (wie) => { m.glasregel = { ruim: true, kies: (l) => l.filter((x) => wie.includes(x.sleutel)).map((x) => Object.assign(x, { marge: 0.03, uit: 0.03 })), volg: (b, f) => { b.marge = f.marge; b.uit = f.uit; }, samen: 0.03 }; H.grens(wie.length); await H.leeg(); return kleinbeeld(); }, rij = [];
        for (const f of ruiten) { const eigen = await alleen([f.sleutel]); window.roze = f.vlak; H.opnieuw(); await H.beelden(40); const { roos } = await kleinbeeld(); window.roze = null; rij.push({ f, y: eigen.y, van: eigen.roos.map((x, i) => (roos[i] - x > 0.05 ? 1 : 0)) }); }
        window.ideaal = { y: new Float32Array(rij[0]?.y.length || 0), telt: new Uint8Array(rij[0]?.y.length || 0) };
        for (const a of rij) {
          const samen = rij.filter((b) => b !== a).map((b) => [b.f.sleutel, b.van.reduce((s, x, i) => s + (x && a.van[i] ? 1 : 0), 0)]).filter(([, n]) => n > 40).sort((x, y) => y[1] - x[1]).slice(0, 3).map(([k]) => k);
          const y = samen.length ? (await alleen([a.f.sleutel, ...samen])).y : a.y; for (let i = 0; i < y.length; i++) if (a.van[i]) { ideaal.y[i] = y[i]; ideaal.telt[i] = 1; }
        }
      }, ruiten);
      const rij = {};
      for (const [naam, regel, grens] of [['geen', null, 0], ...rijen]) {
        rij[naam] = await tab.evaluate(async ({ regel, grens }) => { H.regel(regel); H.grens(grens); await H.leeg(); const b = await kleinbeeld(); let s = 0, n = 0; for (let i = 0; i < b.y.length; i++) if (ideaal?.telt[i]) { s += Math.abs(b.y[i] - ideaal.y[i]); n++; } return { s, n, vlakken: H.vlakken(), opnamen: H.v.motor.rond.beelden.map((x) => [x.sleutel, +(H.v.motor.rond.gegevens[x.i * 40 + 5] || 0).toFixed(2), x.aantal, +(x.marge || 0).toFixed(2), +(x.uit ?? x.marge ?? 0).toFixed(2), Math.round(x.pixels || 0), !!x.gaat]) }; }, { regel, grens });
        if (opties.beeld) await foto(`${waar.replaceAll(' ', '-')}-${naam.replaceAll(' ', '-')}`);
      }
      const uit = Object.fromEntries(Object.entries(rij).map(([k, x]) => [k, { som: +x.s.toFixed(1), deel: rij.geen.s ? +(x.s / rij.geen.s).toFixed(3) : null, vlakken: x.vlakken, opnamen: x.opnamen }]));
      r.plekken.push({ waar, ruiten: ruiten.map((f) => [f.sleutel, Math.round(f.pixels)]), glas: rij.geen.n, ...uit }); console.log(waar, `(${ruiten.length} ruiten)`, Object.entries(uit).map(([k, x]) => `${k} ${Math.round(100 * x.deel)}%`).join(' · '));
    }
    const som = (k) => r.plekken.reduce((s, p) => s + p[k].som, 0); r.samen = Object.fromEntries(['geen', ...rijen.map(([n]) => n)].map((k) => [k, +(som(k) / som('geen')).toFixed(3)])); console.log('samen', JSON.stringify(r.samen)); r.goed = !r.samen['op verschuiving'] || r.samen['op verschuiving'] <= (r.samen['versie 7'] ?? 1);
  },
  /** Hoeveel verandert een ruit die een opname leent, tegen de verschuiving die de kijker vooraf schat? Apart voor een vlak ervoor en erachter, en met en zonder ruime
   *  normaal (bit 6 in shaders.js). Hieruit komen de getallen in glasverdeling.js. Van elk paar komt er een beeld per variant. */
  async verdeling({ tab, foto, r }) {
    await begin(tab); r.paren = []; const plekken = [...[2.5, 4, 7, 12, 16, 24].map((a) => [`tramhuisje ${a} m`, a]), ...PLEKKEN].filter(([n]) => !opties.plek || opties.plek.split(',').some((q) => n.includes(q)));
    for (const [waar, plek] of plekken) {
      const paren = await tab.evaluate(async (plek) => {
        const m = H.v.motor; m.glasregel = null; H.grens(null); window.staaf = window.roze = null; H.zet(typeof plek === 'number' ? H.voor(doel, plek) : plek); await H.rustig(40);
        const lijst = m.rond.lijst.filter((f) => f.pixels > 1500 && !f.kop).map((f) => ({ sleutel: f.sleutel, vlak: f.vlak, pixels: f.pixels })).sort((a, b) => b.pixels - a.pixels).slice(0, 8), evenwijdig = (a, b) => a.vlak[0] * b.vlak[0] + a.vlak[1] * b.vlak[1] + a.vlak[2] * b.vlak[2] > 0.99999;
        return lijst.flatMap((f) => lijst.filter((b) => b !== f && evenwijdig(b, f) && Math.abs(b.vlak[3] - f.vlak[3]) > 0.05 && Math.abs(b.vlak[3] - f.vlak[3]) < 3).slice(0, 1).map((b) => [f, b])).slice(0, 2);
      }, plek);
      for (const [i, [f, b]] of paren.entries()) {
        const diep = b.vlak[3] - f.vlak[3], naam = `${waar.replaceAll(' ', '-').replace(',', '.')}-${i}`; let vak = null;
        for (const [soort, sleutel, ruim] of [['roos', f.sleutel, true], ['eigen', f.sleutel, true], ['leent', b.sleutel, false], ['leent-ruim', b.sleutel, true], ['niets', null, true]]) {
          const rand = await tab.evaluate(async ({ soort, sleutel, ruim, diep, vlak }) => {
            const m = H.v.motor, marge = soort.startsWith('leent') ? Math.abs(diep) + 0.02 : 0.03; window.beelden ||= {}; window.roze = soort === 'roos' ? vlak : null;
            m.glasregel = { ruim, kies: (l) => l.filter((x) => x.sleutel === sleutel).map((x) => Object.assign(x, { marge, uit: marge })), volg: (b, f) => { b.marge = f.marge; b.uit = f.uit; }, samen: 0.03 }; H.grens(sleutel ? 1 : 0); H.opnieuw(); await H.beelden(46);
            const [B, Hh] = m.uit; beelden[soort] = await H.lees(B, Hh); if (soort !== 'eigen') return null;
            const q = [B, Hh, 0, 0]; for (let y = 0; y < Hh; y += 2) for (let x = 0; x < B; x += 2) { const i = (y * B + x) * 3; if (Math.min(beelden.roos[i] - beelden.eigen[i], beelden.roos[i + 2] - beelden.eigen[i + 2]) > 0.05) { q[0] = Math.min(q[0], x); q[1] = Math.min(q[1], y); q[2] = Math.max(q[2], x); q[3] = Math.max(q[3], y); } } return q;
          }, { soort, sleutel, ruim, diep, vlak: f.vlak });
          if (rand) { const [x0, y0, x1, y1] = rand; vak = { x: Math.max(0, x0 - 20), y: Math.max(0, y0 - 20), width: Math.min(r.maat[0], x1 + 20) - Math.max(0, x0 - 20), height: Math.min(r.maat[1], y1 + 20) - Math.max(0, y0 - 20) }; }
          if (vak?.width > 20 && vak.height > 20) await foto(`${naam}-${soort}`, { clip: vak });
        }
        const m = await tab.evaluate(async ({ f, diep }) => {
          const { verschuiving } = await import('./glasverdeling.js'), { omgekeerd } = await import('./wiskunde.js'), m = H.v.motor, [B, Hh] = m.uit, oog = (c) => (Math.max(0, c) / (1 + Math.max(0, c))) ** (1 / 2.2), licht = (u, i) => 0.2126 * oog(u[i]) + 0.7152 * oog(u[i + 1]) + 0.0722 * oog(u[i + 2]);
          const terug = omgekeerd(m.vp), o = H.v.loper.oog, ver = Math.abs(f.vlak[0] * o[0] + f.vlak[1] * o[1] + f.vlak[2] * o[2] - f.vlak[3]), { roos, eigen, niets } = beelden, per = { leent: [0, 0], 'leent-ruim': [0, 0] }, bak = Array.from({ length: 30 }, () => [0, 0, 0]); let e2 = 0, n = 0, px = 0;
          for (let y = 0; y < Hh; y += 2) for (let x = 0; x < B; x += 2) {
            const i = (y * B + x) * 3; if (Math.min(roos[i] - eigen[i], roos[i + 2] - eigen[i + 2]) < 0.05) continue;
            const u = (2 * (x + 0.5)) / B - 1, v = 1 - (2 * (y + 0.5)) / Hh, d = [0, 1, 2].map((k) => terug[k] * u + terug[4 + k] * v + terug[12 + k]), cos = Math.min(1, Math.abs(f.vlak[0] * d[0] + f.vlak[1] * d[1] + f.vlak[2] * d[2]) / Math.hypot(...d)), q = verschuiving({ ver: ver / Math.max(0.02, cos), sin: Math.sqrt(1 - cos * cos) }, Math.abs(diep), m.perRad), echt = licht(eigen, i), b = Math.abs(licht(niets, i) - echt), g = bak[Math.min(29, Math.floor(q / 3))];
            for (const s of ['leent', 'leent-ruim']) per[s][0] += Math.abs(licht(beelden[s], i) - echt); g[0] += Math.abs(licht(beelden['leent-ruim'], i) - echt); g[1] += b; g[2]++; e2 += b; n++; px += q;
          }
          return { n, px: n ? +(px / n).toFixed(1) : 0, niets: n ? +(e2 / n).toFixed(4) : 0, zoalsNu: e2 ? +(per.leent[0] / e2).toFixed(2) : 0, ruim: e2 ? +(per['leent-ruim'][0] / e2).toFixed(2) : 0, bak };
        }, { f, diep });
        r.paren.push({ naam, waar, ruit: f.sleutel, leent: b.sleutel, kant: diep > 0 ? 'ervoor' : 'erachter', diep: +Math.abs(diep).toFixed(2), ...m }); const { bak: _, ...kort } = r.paren.at(-1); console.log(JSON.stringify(kort));
      }
    }
    for (const kant of ['ervoor', 'erachter']) { const som = Array.from({ length: 30 }, (_, i) => r.paren.filter((p) => p.kant === kant && p.niets > 0.01).reduce((s, p) => s.map((x, k) => x + p.bak[i][k]), [0, 0, 0])); console.log(kant, som.map(([a, b, n], i) => (n > 60 && b ? `${i * 3}: ${(a / b).toFixed(2)}` : '')).filter(Boolean).join('  ')); }
    r.goed = r.paren.length > 0;
  },
  /** De hele weg door het scherm: meetwaarden aan, A en B kiezen, vergelijken, per rit, kopiëren en sluiten. plek=<naam uit PLEKKEN>, rustig, of een afstand voor het
   *  tramhuisje. route=deur: loop eerst van de luifel door de deur de hal in en kijk terug, en laat dat naspelen. herhaal=1: daarna nog een keer met Herhaal.
   *  meekijken=uit: geen beeld tijdens een rit, voor wie de tijden wil gebruiken. */
  async vergelijk({ tab, ctx, foto, r }) {
    await ctx.grantPermissions(['clipboard-read', 'clipboard-write']).catch(() => {});
    const plek = opties.plek === 'rustig' ? RUSTIG : PLEKKEN.find(([n]) => n === opties.plek)?.[1] ?? (Number(opties.plek) || 3);
    await tab.evaluate(async ({ plek, deur }) => {
      const k = H.v.meting.k, ga = async (naam, s) => { k.loper.ga(k.bij(naam), s); while (k.loper.vlucht) await H.raf(); };
      if (deur) { k.spring(k.bij('Onder de luifel')); await H.rustig(40); await ga('De hal', 7); await ga('Voorwand', 7); } else H.zet(typeof plek === 'number' ? H.voor(H.ruit(), plek) : plek);
      await H.rustig(40); document.querySelector('#toneel').classList.remove('kaal');
    }, { plek, deur: opties.route === 'deur' });
    await tab.tap('#meer > summary'); await tab.check('#glasmeet'); await tab.waitForTimeout(700); if (opties.route) await tab.selectOption('#glasroute', 'spoor'); if (opties.regel) await tab.selectOption('#glasverdeling', opties.regel);
    await tab.selectOption('#glasa', opties.a || '3'); await tab.selectOption('#glasb', opties.b || '4'); await tab.waitForTimeout(700); await foto('1-menu');
    const stand = () => tab.evaluate(() => JSON.stringify([H.v.loper.pos, H.v.loper.yaw, H.v.loper.pitch, H.v.S.vast, H.v.motor.glasgrens ?? null, +H.v.weer.tijd])), voor = await stand();
    /** Volgt de kaart tot er zoveel uitslagen zijn, schrijft elke nieuwe fase op en kijkt onderweg één keer mee in de tweede rit. */
    const klaar = async (n) => {
      let was = '', gezien = n > 1; const t = Date.now();
      for (;;) {
        const s = await tab.evaluate(() => { const { proef: p, uitslagen } = H.v.glas, r = p.ritten?.at(-1); return { fase: document.querySelector('#glaskaart p').textContent, af: !p.bezig && uitslagen.length, rit: r && [r.stand, r.redenen.join(', '), `${Math.round(r.laden)} ms geladen`, H.v.motor.inMaat.join(' × ')] }; }), kort = s.fase.replace(/Meet nog \d+ s/, 'Meet');
        if (kort !== was) console.log(`${((Date.now() - t) / 1000).toFixed(1)} s: ${kort}`, JSON.stringify(s.rit || [])); was = kort;
        if (!gezien && opties.meekijken !== 'uit' && /^Rit 2.*Meet nog/.test(s.fase)) { gezien = true; await foto('2-rit'); }
        if (s.af >= n) return;
        if (Date.now() - t > 200000) { await foto('vastgelopen'); throw new Error(`de vergelijking kwam niet verder dan: ${s.fase}`); }
        await tab.waitForTimeout(500);
      }
    };
    await tab.tap('#glasbegin'); await klaar(1); await tab.waitForTimeout(400); await foto('3-uitslag');
    if (opties.herhaal) { await tab.tap('#glaskaart .knoppen button:has-text("Herhaal")'); await tab.waitForTimeout(500); await klaar(2); await tab.waitForTimeout(400); await foto('3-uitslag-2'); }
    await tab.tap('#glaskaart details summary'); await foto('4-per-rit'); await tab.tap('#glaskaart .knoppen button:has-text("Kopieer")'); await tab.waitForTimeout(200);
    r.uitslagen = await tab.evaluate(() => H.v.glas.uitslagen.map((u) => ({ soort: u.soort, route: u.route, weer: u.weer, na: u.open, extra: u.extra, raster: u.raster, A: u.A, B: u.B, paren: u.paren, drukst: u.drukst, ritten: u.ritten.map((x) => ({ stand: x.stand, geldig: x.geldig, redenen: x.redenen, laden: Math.round(x.laden), actief: x.actief.map(Math.round), opnamen: x.opnamen, beelden: x.ms.length, gpu: x.gpu.length })) })));
    Object.assign(r, { zin: await tab.textContent('#glaskaart p'), hersteld: voor === await stand(), tekst: webkit ? await tab.evaluate(() => document.querySelector('#glaskaart textarea').value) : await tab.evaluate(() => navigator.clipboard.readText()).catch(() => null) });
    const wijs = tab.locator('#glaskaart button:has-text("Kijk daarheen")');
    if (await wijs.count()) { r.wijst = await tab.evaluate(() => [...document.querySelectorAll('#glaskaart p')].map((p) => p.textContent).find((x) => /^Kijk .*in beeld/.test(x))); await wijs.tap(); await tab.evaluate(() => H.rustig(40)); r.daar = await tab.evaluate(() => H.v.motor.rond.lijst.length); } else await tab.tap('#glaskaart .knoppen button:has-text("Sluiten")');
    await tab.tap('#meer > summary'); await tab.waitForTimeout(600); await foto('5-regel');
    console.log(r.zin, r.wijst || '', '\n', r.tekst); r.goed = r.hersteld && r.uitslagen.length === (opties.herhaal ? 2 : 1) && r.uitslagen.every((u) => u.soort !== 'ongeldig') && /P95-beeldtijd/.test(r.tekst || '') && (opties.plek !== 'rustig' || (r.uitslagen[0].soort === 'ongebruikt' && r.daar > 0));
  },
  /** Doet Automatisch hetzelfde als een oudere versie? OUD=<map met web/volledig>. Beide lopen dezelfde weg met een klok die per beeld precies 1/60 s verder gaat, zonder
   *  tijden van de videokaart en pas verder als die klaar is. Dan moet alles gelijk zijn: wat de planner doorgeeft, beeld voor beeld, en het eindbeeld. Met levend weer
   *  staan de wolken per keer anders: dan telt alleen de planner. Voor het eindbeeld: levend=uit. */
  async gelijk({ tab, r, open }) {
    const loop = async (tab, naam) => {
      const rij = await tab.evaluate(async () => {
        H.scherpteVast(); H.weerStil(); const r = H.v.motor.rond, uit = [];
        const weg = [[[-15.5, 1.8, 25.4], 1], [[-16.6, 1.8, 27.2], 0.9], [[-14.5, 1.8, 28], 1.25], [[-13.4, 1.8, 24.6], 0.35], [[-13.2, 1.8, 20], 0.05], [[-9, 1.8, 17.5], -0.4]], plek = (i) => { const t = (i / 260) * (weg.length - 1), k = Math.min(weg.length - 2, Math.floor(t)), f = t - k, g = (a, b) => a + (b - a) * f; return { oog: weg[k][0].map((x, q) => g(x, weg[k + 1][0][q])), yaw: g(weg[k][1], weg[k + 1][1]) }; };
        for (let i = 0; i <= 260; i += 10) { H.volg(plek(i)); await H.beelden(12); await H.rustig(0, 4000); }          // eerst alles laden, en daarna komt er niets meer bij
        H.v.stroom.vraag = H.v.texturen.stap = () => {}; H.klokVast();
        // twee keer naar het begin: de eerste keer komen de schaduwkaarten bij, de tweede keer begint de planner leeg
        for (const n of [150, 60]) { H.zet(plek(0)); for (let i = 0; i < n; i++) await H.raf(); }
        for (let i = 0; i <= 320; i++) { H.volg(plek(Math.min(260, i))); await H.raf(); uit.push({ g: Array.from(r.gegevens), b: r.beelden.map((b) => b.sleutel).join(' '), nr: r.nr }); }
        return uit;
      });
      await tab.screenshot({ path: join(uit, `${naam}.png`) });
      return { rij, paginas: await tab.evaluate(() => H.v.model.aanwezig.reduce((h, x, i) => (x ? Math.imul(h ^ i, 16777619) >>> 0 : h), 1)), beeld: await tab.evaluate(async () => { const [B, Hh] = H.v.motor.uit, u = await H.lees(B, Hh); return Array.from({ length: u.length / 12 }, (_, i) => +u[i * 12 + 1].toFixed(5)); }) };
    };
    const nieuw = await loop(tab, 'nieuw'); await tab.close(); const oud = await loop(await open(resolve(process.env.OUD)), 'oud');
    let grootst = 0, anders = 0, eerste = null; for (const [i, x] of nieuw.rij.entries()) { const y = oud.rij[i], d = Math.max(...x.g.map((v, k) => Math.abs(v - y.g[k]))); grootst = Math.max(grootst, d); if (d > 0 || x.b !== y.b) { anders++; eerste ??= { beeld: i, oud: y.b, nieuw: x.b, plek: x.g.findIndex((v, k) => v !== y.g[k]), verschil: d }; } }
    const dx = nieuw.beeld.map((v, i) => Math.abs(v - oud.beeld[i]));
    Object.assign(r, { beelden: nieuw.rij.length, anders, grootsteVerschil: grootst, eerste, opnamen: [oud, nieuw].map((x) => x.rij.at(-1).nr - x.rij[0].nr), keuzes: new Set(oud.rij.map((x) => x.b)).size, eindbeeld: { punten: dx.length, anders: dx.filter((x) => x > 0).length, grootste: dx.reduce((m, x) => Math.max(m, x), 0) }, paginas: [oud.paginas, nieuw.paginas] });
    console.log(JSON.stringify(r)); r.goed = !anders && (opties.levend !== 'uit' || !r.eindbeeld.anders);
  },
};

// ---------------------------------------------------------------- draaien
if (!PROEVEN[proef] || !existsSync(join(bron, 'data/inhoud.json'))) { console.error(`node glasproef.mjs <site> <uit> <${Object.keys(PROEVEN).join('|')}>`); process.exit(2); }
mkdirSync(uit, { recursive: true });
await new Promise((ok) => server.listen(0, '127.0.0.1', ok));
const r = { proef, datum: new Date(), model: JSON.parse(readFileSync(join(bron, 'data/inhoud.json'))).versie, opties, fouten: [] }, t0 = Date.now();
let browser, tab;
try {
  const { maat = '1280x720', schaal = '1', motor = 'chromium', plek: _p, route: _r, variant: _v, regel: _g, beeld: _b, herhaal: _h, meekijken: _m, a: _a, b: _c, ...zoekwoorden } = opties, [width, height] = maat.split('x').map(Number);
  const adres = () => `http://127.0.0.1:${server.address().port}/?${new URLSearchParams({ film: 'uit', blur: '0', vooruit: 'uit', kaal: '1', tijd: '1937-06-21T15:00Z', soort: 'licht', ...(zoekwoorden.computer ? {} : { telefoon: '1' }), ...zoekwoorden })}`;
  const klaar = (tab) => tab.waitForFunction((weer) => !!((window.__station?.klaar && (!weer || __station.weer) && __station.motor.planten) || document.querySelector('#toneel.mis') || window.__station?.motor?.fouten?.length), zoekwoorden.levend !== 'uit', { timeout: 90000 }).then(() => tab.evaluate(hulp));
  if (motor === 'webkit') webkit = maakWebkit({ breed: width, hoog: height, map: uit, fout: (t) => r.fouten.push(t) }); else browser = await chromium.launch({ executablePath: zoekBrowser(), args: ['--use-angle=metal', '--enable-unsafe-webgpu', '--mute-audio', '--ignore-gpu-blocklist'] });
  const ctx = webkit ? { grantPermissions: async () => {} } : await browser.newContext({ viewport: { width, height }, screen: { width, height }, deviceScaleFactor: +schaal, hasTouch: true });
  const open = async (map) => {
    nu = map; if (webkit) { webkit.start(adres(), 600); await klaar(webkit.tab); return webkit.tab; }
    const tab = await ctx.newPage();
    // de stationsklok loopt op de tijd van nu: voor twee gelijke beelden staat die stil
    if (proef === 'gelijk') await tab.addInitScript(() => { const Echt = Date, vast = 1e12; globalThis.Date = class extends Echt { constructor(...a) { if (a.length) super(...a); else super(vast); } static now() { return vast; } }; });
    tab.on('pageerror', (e) => r.fouten.push(e.message.slice(0, 400)));
    tab.on('console', (m) => { if (m.type() === 'error' || /validation error|device lost/i.test(m.text())) r.fouten.push(m.text().slice(0, 400)); });
    tab.on('response', (x) => { if (x.status() >= 400 && !x.url().includes('favicon')) r.fouten.push(`${x.status()} ${x.url()}`); });
    await tab.goto(adres(), { waitUntil: 'domcontentloaded' }); await klaar(tab); return tab;
  };
  tab = await open(code);
  Object.assign(r, await tab.evaluate(() => ({ kaart: H.v.motor.kaart, profiel: H.v.KEUZE.naam, maat: H.v.motor.uit, spiegel: H.v.motor.rond.N })));
  console.log(`${proef}: ${r.profiel}, ${r.maat.join(' × ')}, model ${r.model}, klaar na ${((Date.now() - t0) / 1000).toFixed(1)} s`);
  await PROEVEN[proef]({ tab, ctx, r, open, foto: (naam, o = {}) => tab.screenshot({ path: join(uit, `${naam}.jpg`), quality: 90, ...o }) });
} catch (e) { r.fouten.push(e.message); } finally {
  if (tab && !tab.isClosed()) r.fouten.push(...await tab.evaluate(() => window.__station?.motor?.fouten.slice(0, 5) || []).catch(() => []));
  await browser?.close(); await webkit?.tab.close(); server.close(); server.closeAllConnections();
  r.goed = !!r.goed && !r.fouten.length; r.seconden = (Date.now() - t0) / 1000;
  writeFileSync(join(uit, 'resultaat.json'), JSON.stringify(r, null, 1));
  console.log(r.goed ? 'GOED' : 'NIET GOED', r.fouten.slice(0, 4).join('\n')); process.exitCode = r.goed ? 0 : 1;
}
