// Opent een gebouwde site van de three.js-kijker in een echte browser (zonder venster) en kijkt of hij werkt.
//
//   node proefrit.mjs <site> <map voor beelden> [<vorige site>]
//
// - lichte stand (telefoonmaat) en volle stand: laadt alles, zonder fouten, meldingen of ontbrekende bestanden?
// - volle stand: een beeld vanaf elk standpunt in STANDPUNTEN; een leeg (effen) beeld is een fout. Vanaf het plein en
//   in de hal ook bij bewolkt weer (de schuif helemaal naar rechts)
// - met een vorige site erbij: dezelfde standpunten, en per standpunt één beeld met links voor en rechts na
//
// Drukt één regel JSON af: { fouten: [...], beelden: [{naam, pad}], tijden: {...} }. Geen npm-pakketten nodig:
// de browser wordt bestuurd via het DevTools-protocol. De browser is de headless Chromium van Playwright of
// Google Chrome; zet CHROMIUM=/pad/naar/browser voor een andere.
// Dit is geen test op een telefoon: het geheugen van Safari op een iPhone meet hij niet.
import { spawn } from 'node:child_process';
import { createServer } from 'node:http';
import { existsSync, mkdirSync, mkdtempSync, readFileSync, readdirSync, rmSync, statSync, writeFileSync } from 'node:fs';
import { homedir, tmpdir } from 'node:os';
import { extname, join, normalize, sep } from 'node:path';

const STANDPUNTEN = ['Plein', 'Topgevel', 'De hal', 'Loketten', 'Perron', 'Van boven'];
const BEWOLKT = ['Plein', 'De hal'];
const LAADTIJD_MS = 180_000;
const wacht = (ms) => new Promise((ok) => setTimeout(ok, ms));

function zoekBrowser() {
  if (process.env.CHROMIUM) return process.env.CHROMIUM;
  const pw = join(homedir(), 'Library/Caches/ms-playwright');
  if (existsSync(pw)) {
    const mappen = readdirSync(pw).filter((d) => /^chromium_headless_shell-\d+$/.test(d)).sort((a, b) => b.split('-')[1] - a.split('-')[1]);
    for (const d of mappen) {
      for (const sub of readdirSync(join(pw, d))) {
        const p = join(pw, d, sub, 'chrome-headless-shell');
        if (existsSync(p)) return p;
      }
    }
  }
  const chrome = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
  if (existsSync(chrome)) return chrome;
  throw new Error('geen browser gevonden voor de proefrit (headless Chromium van Playwright of Google Chrome)');
}

const SOORT = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.json': 'application/json', '.wasm': 'application/wasm', '.jpg': 'image/jpeg', '.png': 'image/png' };
function bedien(mappen) {
  // mappen: { voorvoegsel: map }; alleen bereikbaar vanaf deze computer
  const server = createServer((vraag, antwoord) => {
    const [, eerste, ...rest] = decodeURIComponent(new URL(vraag.url, 'http://x').pathname).split('/');
    const map = mappen[eerste];
    const pad = map && normalize(join(map, rest.join('/') || 'index.html'));
    if (!pad || !(pad + sep).startsWith(normalize(map) + sep) || !existsSync(pad) || !statSync(pad).isFile()) {
      antwoord.writeHead(404).end();
      return;
    }
    antwoord.writeHead(200, { 'content-type': SOORT[extname(pad)] || 'application/octet-stream' }).end(readFileSync(pad));
  });
  return new Promise((ok) => server.listen(0, '127.0.0.1', () => ok(server)));
}

class Browser {
  static async start() {
    const b = new Browser();
    b.profiel = mkdtempSync(join(tmpdir(), 'proefrit-'));
    b.proces = spawn(zoekBrowser(), ['--headless', '--remote-debugging-port=0', `--user-data-dir=${b.profiel}`,
      '--use-angle=metal', '--ignore-gpu-blocklist', '--enable-gpu', '--hide-scrollbars', '--mute-audio', '--no-first-run', 'about:blank'],
    { stdio: ['ignore', 'ignore', 'pipe'] });
    const adres = await new Promise((ok, fout) => {
      let tekst = '';
      b.proces.stderr.on('data', (d) => { tekst += d; const m = tekst.match(/DevTools listening on (ws:\S+)/); if (m) ok(m[1]); });
      b.proces.on('error', fout);
      b.proces.on('exit', () => fout(new Error('de browser stopte meteen')));
      setTimeout(() => fout(new Error('de browser start niet')), 30_000).unref();
    });
    b.ws = new WebSocket(adres);
    await new Promise((ok, fout) => { b.ws.onopen = ok; b.ws.onerror = () => fout(new Error('geen verbinding met de browser')); });
    b.nr = 0; b.open = new Map(); b.luister = new Map();
    b.ws.onmessage = (m) => {
      const d = JSON.parse(m.data);
      if (d.id) { const p = b.open.get(d.id); b.open.delete(d.id); d.error ? p.fout(new Error(d.error.message)) : p.ok(d.result); } else b.luister.get(d.sessionId)?.(d.method, d.params);
    };
    b.ws.onclose = () => { for (const p of b.open.values()) p.fout(new Error('de browser is gestopt')); };
    return b;
  }

  stuur(method, params = {}, sessionId) {
    const id = ++this.nr;
    return new Promise((ok, fout) => { this.open.set(id, { ok, fout }); this.ws.send(JSON.stringify({ id, method, params, sessionId })); });
  }

  async pagina({ breed, hoog, schaal = 1, telefoon = false }, opBericht = () => {}) {
    const { targetId } = await this.stuur('Target.createTarget', { url: 'about:blank' });
    const { sessionId } = await this.stuur('Target.attachToTarget', { targetId, flatten: true });
    this.luister.set(sessionId, opBericht);
    const doe = (m, p) => this.stuur(m, p, sessionId);
    for (const d of ['Page', 'Runtime', 'Network', 'Log']) await doe(`${d}.enable`);
    await doe('Emulation.setDeviceMetricsOverride', { width: breed, height: hoog, deviceScaleFactor: schaal, mobile: telefoon });
    return {
      naar: (url) => doe('Page.navigate', { url }),
      async reken(expression) {
        const r = await doe('Runtime.evaluate', { expression, awaitPromise: true, returnByValue: true });
        if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description?.split('\n')[0] || r.exceptionDetails.text);
        return r.result.value;
      },
      foto: async () => Buffer.from((await doe('Page.captureScreenshot', { format: 'png' })).data, 'base64'),
      sluit: () => this.stuur('Target.closeTarget', { targetId }),
    };
  }

  async stop() {
    const klaar = new Promise((ok) => this.proces.once('exit', ok));
    this.stuur('Browser.close').catch(() => {});
    await Promise.race([klaar, wacht(5000)]);
    if (this.proces.exitCode === null) { this.proces.kill('SIGKILL'); await klaar; }
    rmSync(this.profiel, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 });
  }
}

async function laad(browser, basis, stand, maat, naam) {
  // Geeft de pagina terug als alles geladen is, met de fouten die onderweg langskwamen.
  const fouten = new Set();
  const adressen = new Map();
  const kort = (url) => url.replace(/^https?:\/\/[^/]+\/[^/]*\//, '').replace(/\?.*/, '');
  const p = await browser.pagina(maat, (m, d) => {
    if (m === 'Network.requestWillBeSent') adressen.set(d.requestId, d.request.url);
    if (m === 'Network.responseReceived' && d.response.status >= 400 && !d.response.url.endsWith('/favicon.ico')) fouten.add(`${naam}: ${kort(d.response.url)} geeft ${d.response.status}`);
    if (m === 'Network.loadingFailed' && !d.canceled) fouten.add(`${naam}: ${kort(adressen.get(d.requestId) || '?')} laadt niet (${d.errorText})`);
    if (m === 'Runtime.exceptionThrown') fouten.add(`${naam}: ${(d.exceptionDetails.exception?.description || d.exceptionDetails.text).split('\n')[0]}`);
    if (m === 'Runtime.consoleAPICalled' && ['error', 'warning', 'assert'].includes(d.type)) fouten.add(`${naam}: ${d.args.map((a) => a.value ?? a.description ?? '').join(' ').split('\n')[0].slice(0, 200)}`);
  });
  const t0 = Date.now();
  await p.naar(`${basis}/index.html?${stand}`);
  for (;;) {
    await wacht(500);
    const s = await p.reken(`window.__station ? 'klaar' : (document.getElementById('ladentekst')?.textContent || '')`).catch(() => '');
    if (s === 'klaar') break;
    if (s.startsWith('Laden mislukt') || s.startsWith('De videokaart')) { fouten.add(`${naam}: ${s}`); break; }
    if (Date.now() - t0 > LAADTIJD_MS) { fouten.add(`${naam}: na ${LAADTIJD_MS / 1000} s nog niet geladen`); break; }
  }
  return { p, fouten, seconden: (Date.now() - t0) / 1000 };
}

// Spreiding van de helderheid (0-255) van een beeld: een zwart, wit of effen beeld zit rond nul.
const spreiding = (pagina, png) => pagina.reken(`(async () => {
  const b = await createImageBitmap(await (await fetch('data:image/png;base64,${png.toString('base64')}')).blob(), { resizeWidth: 160, resizeHeight: 90 });
  const c = new OffscreenCanvas(160, 90).getContext('2d'); c.drawImage(b, 0, 0);
  const d = c.getImageData(0, 0, 160, 90).data; let s = 0, k = 0; const n = d.length / 4;
  for (let i = 0; i < d.length; i += 4) { const v = 0.2126 * d[i] + 0.7152 * d[i + 1] + 0.0722 * d[i + 2]; s += v; k += v * v; }
  return Math.sqrt(Math.max(0, k / n - (s / n) ** 2));
})()`);

async function standpunten(p) {
  const uit = new Map();
  // alleen het beeld zelf: knoppen en teksten van de pagina eroverheen horen niet in de vergelijking
  await p.reken(`(() => { const s = document.createElement('style'); s.textContent = '#toneel{position:fixed!important;inset:0!important;width:100vw!important;height:100vh!important;z-index:9999} #toneel>*:not(canvas){visibility:hidden!important}'; document.head.append(s); window.dispatchEvent(new Event('resize')); })()`);
  await wacht(500);
  for (const naam of STANDPUNTEN) {
    if (!await p.reken(`__station.standpunten.some((s) => s.naam === ${JSON.stringify(naam)})`)) continue;
    await p.reken(`__station.gaNaar(${JSON.stringify(naam)})`);
    await wacht(3500);                      // de belichting went in een paar tellen aan binnen of buiten
    uit.set(naam, await p.foto());
    if (BEWOLKT.includes(naam) && await p.reken('!!__station.zetWeer')) {
      await p.reken('__station.zetWeer(1)');
      await wacht(1000);
      uit.set(`${naam} bewolkt`, await p.foto());
      await p.reken('__station.zetWeer(0)');
    }
  }
  return uit;
}

async function main() {
  const [site, doel, vorige] = process.argv.slice(2);
  if (!site || !doel) { console.error('Gebruik: node proefrit.mjs <site> <map voor beelden> [<vorige site>]'); process.exit(2); }
  mkdirSync(doel, { recursive: true });
  const server = await bedien({ nieuw: site, ...(vorige ? { oud: vorige } : {}) });
  const basis = `http://127.0.0.1:${server.address().port}`;
  const browser = await Browser.start();
  const fouten = [], beelden = [], tijden = {};
  try {
    const hulp = await browser.pagina({ breed: 1600, hoog: 490 });
    const telefoon = await laad(browser, `${basis}/nieuw`, 'licht', { breed: 390, hoog: 844, schaal: 2, telefoon: true }, 'lichte stand');
    fouten.push(...telefoon.fouten);
    tijden.licht_s = telefoon.seconden;
    await telefoon.p.sluit();

    const scherm = { breed: 1280, hoog: 720 };
    const nieuw = await laad(browser, `${basis}/nieuw`, 'vol', scherm, 'volle stand');
    fouten.push(...nieuw.fouten);
    tijden.vol_s = nieuw.seconden;
    const na = nieuw.fouten.size ? new Map() : await standpunten(nieuw.p);
    fouten.push(...[...nieuw.fouten].filter((f) => !fouten.includes(f)));       // wat bij het rondkijken bijkwam
    await nieuw.p.sluit();
    for (const [naam, png] of na) {
      const s = await spreiding(hulp, png);
      if (s < 6) fouten.push(`standpunt ${naam}: het beeld is leeg of effen`);
    }

    let voor = new Map();
    if (vorige && na.size) {
      // de vorige versie mag haperen: dan alleen geen vergelijking
      try {
        const oud = await laad(browser, `${basis}/oud`, 'vol', scherm, 'vorige versie');
        if (!oud.fouten.size) voor = await standpunten(oud.p);
        await oud.p.sluit();
      } catch (e) { console.error('vorige versie:', e.message); }
    }
    for (const [naam, png] of na) {
      const pad = join(doel, naam.toLowerCase().replace(/[^a-z]+/g, '-') + '.png');
      const oud = voor.get(naam);
      if (oud) {
        const vak = (b, kop) => `<figure><img src="data:image/png;base64,${b.toString('base64')}"><figcaption>${kop}</figcaption></figure>`;
        const html = `<style>body{margin:0;display:flex;gap:8px;background:#fff;font:600 22px system-ui}figure{margin:0;width:796px}img{width:796px;display:block}figcaption{padding:5px 8px;height:32px}</style>${vak(oud, 'Voor')}${vak(png, 'Na')}`;
        await hulp.reken(`(async () => { document.documentElement.innerHTML = ${JSON.stringify(html)}; await Promise.all([...document.images].map((i) => i.decode())); })()`);
        writeFileSync(pad, await hulp.foto());
      } else writeFileSync(pad, png);
      beelden.push({ naam, pad, vergelijking: !!oud });
    }
  } finally {
    await browser.stop();
    server.close();
    server.closeAllConnections();
  }
  console.log(JSON.stringify({ fouten, beelden, tijden }));
}

main().catch((e) => { console.log(JSON.stringify({ fouten: [`proefrit: ${e.message}`], beelden: [], tijden: {} })); process.exitCode = 1; });
