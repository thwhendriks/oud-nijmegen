// Stuurt de proef aan in een echte browser en maakt beelden en metingen.
//   node meet.mjs <site/volledig> <lib> <plan.json> <map voor beelden> [breed hoog schaal telefoon]
// plan.json: [{ naam, plek, zet: {tijd, soort, tempo}, oog: {yaw, pitch, fov}, meet: aantal rondes om en om, uit: true (zonder weer) }]
// De browser draait zonder venster en tekent dan 60 beelden per seconde, los van het scherm.
import { spawn } from 'node:child_process';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, writeFileSync } from 'node:fs';
import { homedir, tmpdir } from 'node:os';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const HIER = dirname(fileURLToPath(import.meta.url)), [site, lib, plan, uit, breed = 1280, hoog = 720, schaal = 1, telefoon = ''] = process.argv.slice(2), poort = 8300 + (process.pid % 500), wacht = (ms) => new Promise((r) => setTimeout(r, ms));
mkdirSync(uit, { recursive: true });
const pw = join(homedir(), 'Library/Caches/ms-playwright'), kop = existsSync(pw) && readdirSync(pw).filter((d) => d.startsWith('chromium_headless_shell-')).sort().at(-1);
const chrome = process.env.CHROMIUM || (kop && readdirSync(join(pw, kop)).map((d) => join(pw, kop, d, 'chrome-headless-shell')).find(existsSync));
if (!chrome) throw new Error('geen browser: zet CHROMIUM of installeer de headless Chromium van Playwright');
const server = spawn(process.execPath, [join(HIER, 'server.mjs'), site, lib, poort], { stdio: ['ignore', 'ignore', 'inherit'] });
const profiel = mkdtempSync(join(tmpdir(), 'weerproef-')), vlag = ['--remote-debugging-port=0', `--user-data-dir=${profiel}`, '--no-first-run', '--no-default-browser-check', '--mute-audio', '--enable-unsafe-webgpu', '--enable-webgpu-developer-features', '--ignore-gpu-blocklist', '--use-angle=metal', '--hide-scrollbars', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows', `--window-size=${+breed + 40},${+hoog + 140}`, 'about:blank'];
const br = spawn(chrome, ['--headless', ...vlag], { stdio: ['ignore', 'ignore', 'pipe'] });
const stop = async (c = 0) => { br.kill(); server.kill(); await wacht(800); rmSync(profiel, { recursive: true, force: true, maxRetries: 5, retryDelay: 300 }); process.exit(c); };
setTimeout(() => { console.error('te lang bezig'); stop(2); }, +(process.env.TIJD || 170) * 1000).unref();
try {
  const adres = await new Promise((ok, mis) => { let t = ''; br.stderr.on('data', (d) => { t += d; const m = t.match(/DevTools listening on (ws:\S+)/); if (m) ok(m[1]); }); setTimeout(() => mis(new Error(`de browser start niet: ${t.slice(0, 400)}`)), 30000).unref(); });
  const ws = new WebSocket(adres), open = new Map(), fouten = []; let nr = 0;
  await new Promise((ok) => { ws.onopen = ok; });
  ws.onmessage = (m) => { const d = JSON.parse(m.data); if (d.id) { const p = open.get(d.id); open.delete(d.id); d.error ? p[1](new Error(d.error.message)) : p[0](d.result); } else if (d.method === 'Runtime.exceptionThrown') fouten.push(d.params.exceptionDetails.exception?.description || d.params.exceptionDetails.text); else if (d.method === 'Runtime.consoleAPICalled' && d.params.type === 'error') fouten.push(d.params.args.map((a) => a.value || a.description).join(' ')); };
  const stuur = (method, params = {}, sessionId) => new Promise((ok, mis) => { open.set(++nr, [ok, mis]); ws.send(JSON.stringify({ id: nr, method, params, sessionId })); });
  const { targetInfos } = await stuur('Target.getTargets'), { sessionId } = await stuur('Target.attachToTarget', { targetId: targetInfos.find((t) => t.type === 'page').targetId, flatten: true }), doe = (m, p) => stuur(m, p, sessionId);
  await doe('Page.enable'); await doe('Runtime.enable');
  await doe('Emulation.setDeviceMetricsOverride', { width: +breed, height: +hoog, deviceScaleFactor: +schaal, mobile: !!telefoon });
  if (telefoon) { await doe('Emulation.setTouchEmulationEnabled', { enabled: true, maxTouchPoints: 5 }); await doe('Emulation.setEmulatedMedia', { features: [{ name: 'pointer', value: 'coarse' }, { name: 'hover', value: 'none' }] }); }
  if (telefoon) await doe('Emulation.setUserAgentOverride', { userAgent: 'Mozilla/5.0 (iPhone; CPU iPhone OS 18_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.0 Mobile/15E148 Safari/604.1' });
  const reken = async (expression) => { const r = await doe('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
  await doe('Page.navigate', { url: `http://localhost:${poort}/${process.env.VRAAG || ''}` });
  for (let i = 0; !(await reken('!!window.__weer?.klaar').catch(() => false)); i++) { if (i > 80) throw new Error(`de proef start niet: ${fouten.slice(0, 5).join(' | ')} ${await reken('document.body.innerText.slice(0,300)')}`); if (i === 60) console.error('stand:', await reken('import("./proef.js").then(() => "ok", (e) => e.stack)').catch((e) => e.message)); await wacht(500); }
  await reken(`document.head.insertAdjacentHTML('beforeend', '<style>body *{visibility:hidden!important}canvas{visibility:visible!important}</style>')`);
  const uitslag = [];
  let plek = '';
  for (const s of JSON.parse(readFileSync(plan))) {
    if (s.plek && s.plek !== plek) { plek = s.plek; await reken(`__station.ga(${JSON.stringify(plek)})`); await wacht(6000); }
    await reken(s.uit ? '__weer.uit()' : `__weer.aan || __weer.weerAan(); __weer.zet(${JSON.stringify(s.zet || {})})`);
    if (s.doe) console.log('doe:', JSON.stringify(await reken(s.doe)));
    if (s.oog) await reken(`Object.assign(__station.loper, ${JSON.stringify(s.oog)}); __station.S.stil = 0; __station.S.rust = false; __station.onrustig(60)`);
    await wacht(s.wacht || 3500);
    const r = { naam: s.naam, ...(await reken('({ stops: __station.S.stops, ...__weer.uitleg })')) };
    if (s.meet) r.meting = await reken(`__weer.wissel(${s.meet})`);
    if (!s.geenBeeld) writeFileSync(join(uit, `${s.naam}.png`), Buffer.from((await doe('Page.captureScreenshot', { format: 'png' })).data, 'base64'));
    uitslag.push(r); console.log(JSON.stringify(r, (k, v) => (typeof v === 'number' ? +v.toFixed(3) : v)));
  }
  writeFileSync(join(uit, 'uitslag.json'), JSON.stringify(uitslag, null, 1));
  if (fouten.length) console.log('FOUTEN', [...new Set(fouten)].slice(0, 8).join('\n').slice(0, 3000));
} catch (e) { console.error(e.message); await stop(1); }
await stop();
