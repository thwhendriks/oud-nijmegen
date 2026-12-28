// Toetst in een echte browser of het weer goed aangaat als iemand op het paneel tikt terwijl het model nog laadt. Het bouwen van de programma's voor de
// videokaart wordt vertraagd, want op een telefoon duurt dat lang. Of het mislukt, en dan mag er niets blijven hangen.
//   node toets_start.mjs <map met een gebouwde proef-volledig> [beeld.png]
import { spawn } from 'node:child_process'; import { createReadStream, existsSync, mkdtempSync, readdirSync, statSync, writeFileSync } from 'node:fs';
import { createServer } from 'node:http'; import { homedir, tmpdir } from 'node:os'; import { join, resolve } from 'node:path';
const site = resolve(process.argv[2]), wacht = (ms) => new Promise((ok) => setTimeout(ok, ms)), SOORT = { js: 'text/javascript', html: 'text/html', css: 'text/css', json: 'application/json', wasm: 'application/wasm' };
const srv = createServer((q, r) => { const f = join(site, decodeURIComponent(new URL(q.url, 'http://x').pathname).replace(/\/$/, '/index.html')); if (!f.startsWith(site) || !existsSync(f) || !statSync(f).isFile()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': SOORT[f.split('.').at(-1)] || 'application/octet-stream', 'content-length': statSync(f).size }); createReadStream(f).pipe(r); });
await new Promise((ok) => srv.listen(0, '127.0.0.1', ok));
const pw = join(homedir(), 'Library/Caches/ms-playwright'), kop = join(pw, readdirSync(pw).filter((d) => d.startsWith('chromium_headless_shell-')).sort().at(-1)), chrome = readdirSync(kop).map((d) => join(kop, d, 'chrome-headless-shell')).find(existsSync);
const br = spawn(chrome, ['--headless', '--remote-debugging-port=0', `--user-data-dir=${mkdtempSync(join(tmpdir(), 'weerstart-'))}`, '--incognito', '--no-first-run', '--mute-audio', '--enable-unsafe-webgpu', '--use-angle=metal', 'about:blank'], { stdio: ['ignore', 'ignore', 'pipe'] });
let mis = 0; const goed = (naam, ok, tekst = '') => { if (!ok) mis++; console.log(`${ok ? 'goed' : 'FOUT'}  ${naam}  ${tekst}`); }, af = (c) => { br.kill(); srv.close(); process.exit(c); };
setTimeout(() => { console.log('FOUT  te lang'); af(2); }, 85000);
try {
  const ws = new WebSocket(await new Promise((ok) => { let t = ''; br.stderr.on('data', (d) => { t += d; const m = t.match(/listening on (ws:\S+)/); if (m) ok(m[1]); }); })), open = new Map(); let nr = 0;
  await new Promise((ok) => { ws.onopen = ok; }); ws.onmessage = (m) => { const d = JSON.parse(m.data), p = open.get(d.id); if (p) { open.delete(d.id); d.error ? p[1](new Error(d.error.message)) : p[0](d.result); } };
  const stuur = (method, params = {}, sessionId) => new Promise((ok, nee) => { open.set(++nr, [ok, nee]); ws.send(JSON.stringify({ id: nr, method, params, sessionId })); });
  /** Opent de kijker met een vertraagde start. lukt: false laat het bouwen na de vertraging mislukken. vooraf: draait voor de pagina zelf. */
  async function pagina(vraag, lukt, traag = 6000, vooraf = '') {
    const { targetId } = await stuur('Target.createTarget', { url: 'about:blank' }), { sessionId } = await stuur('Target.attachToTarget', { targetId, flatten: true }), doe = (m, p) => stuur(m, p, sessionId);
    await doe('Page.enable'); await doe('Emulation.setDeviceMetricsOverride', { width: 390, height: 844, deviceScaleFactor: 2, mobile: true });
    await doe('Page.addScriptToEvaluateOnNewDocument', { source: `${vooraf}; const D = GPUDevice.prototype, oud = D.createRenderPipelineAsync, t0 = performance.now(); D.createRenderPipelineAsync = async function (...a) { const nog = ${traag} - (performance.now() - t0); if (nog > 0) await new Promise((ok) => setTimeout(ok, nog)); ${lukt ? '' : "throw new Error('nagespeelde fout');"} return oud.apply(this, a); };` });
    await doe('Page.navigate', { url: `http://127.0.0.1:${srv.address().port}/${vraag}` });
    const reken = async (e) => { const r = await doe('Runtime.evaluate', { expression: e, awaitPromise: true, returnByValue: true, userGesture: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description); return r.result.value; };
    const tot = async (e, max) => { for (let i = 0; i < max * 5; i++) { if (await reken(e).catch(() => false)) return true; await wacht(200); } return false; };
    return { reken, tot, beeld: async (f) => writeFileSync(f, Buffer.from((await doe('Page.captureScreenshot', { format: 'png' })).data, 'base64')), dicht: () => stuur('Target.closeTarget', { targetId }) };
  }
  const regel = "document.querySelector('[data-deel=regel]').textContent", tik = "document.getElementById('weerknop').click(); document.querySelector('[data-soort=regen]').click()", knop = "!document.getElementById('weerknop').hidden && document.querySelectorAll('[data-soort=regen]').length > 0";
  const a = await pagina('?film=uit#soort=licht', true);
  goed('de weerknop is er voor het model klaar is', await a.tot(knop, 20) && !(await a.reken('__station.klaar')));
  await a.reken(tik); await wacht(1000);
  goed('tijdens het laden staat er dat het laadt', (await a.reken(regel)) === 'Het weer laden' && !(await a.reken('__station.klaar')), await a.reken(regel));
  const er = await a.tot("__station.weer && document.querySelector('[data-deel=regel]').textContent.startsWith('Regen')", 40); await wacht(4000);
  goed('daarna staat het gekozen weer er', er && (await a.reken('__station.weer.doel.regen > 0 && __station.weer.nu.regen > 1')) && !(await a.reken('__station.motor.fouten.length')), await a.reken(regel));
  await a.reken("document.getElementById('meer').open = true"); goed('onder Meer staat dat het weer aan is', await a.tot("document.getElementById('m-weer').textContent === 'aan'", 5));
  if (process.argv[3]) await a.beeld(process.argv[3]);
  await a.dicht();
  const b = await pagina('?film=uit', false, 3000);
  await b.tot(knop, 20); await b.reken(tik).catch(() => {});
  goed('mislukt de start, dan houdt het wachten op', await b.tot("!document.getElementById('levend').disabled && !document.getElementById('weerpaneel').hasAttribute('data-bezig')", 15) && !(await b.reken('!!__station.weer')), await b.reken(regel).catch(() => 'andere pagina'));
  await b.dicht();
  // zonder te tikken: vanzelf aan, tenzij het adres anders zegt of een telefoon zuinig is, zoals na een vastloper
  const stand = "document.getElementById('meer').open = true, document.getElementById('m-weer').textContent";
  for (const [naam, adres, vooraf, aan, tekst] of [['het weer gaat vanzelf aan', '?film=uit', '', true, 'aan'], ['met #levend=uit blijft het uit', '?film=uit#levend=uit', '', false, 'uit'],
    ['liep een telefoon net vast, dan eerst zonder weer', '?film=uit#telefoon', "localStorage.setItem('volledig-spoor', JSON.stringify({ laatst: Date.now(), keer: 1 }))", false, 'uit: de pagina liep net vast'],
    ['de rest van die dag blijft het weer uit', '?film=uit#telefoon', "localStorage.setItem('volledig-geheugen', JSON.stringify(Date.now() + 8e7))", false, 'uit: zuinig met geheugen'],
    ['koos iemand zelf ruim, dan gaat het weer aan', '?film=uit#telefoon', "localStorage.setItem('volledig-geheugen', JSON.stringify('ruim'))", true, 'aan']]) {
    const c = await pagina(adres, true, 0, vooraf);
    await c.tot('__station.klaar', 20); await (aan ? c.tot('!!__station.weer', 15) : wacht(3500));
    await c.reken(stand); await wacht(1200);
    goed(naam, (await c.reken('!!__station.weer')) === aan && (await c.reken(stand)) === tekst, await c.reken(stand));
    if (vooraf && !aan) { await c.reken(tik); goed('en met de weerknop kan het dan toch aan', await c.tot('!!__station.weer', 15)); }
    await c.dicht();
  }
} catch (e) { goed('de proef zelf', false, e.message); }
console.log(mis ? `${mis} fout` : 'alles goed'); af(mis ? 1 : 0);
