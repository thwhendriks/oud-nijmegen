// Een tabblad in WebKit, de browsermotor van Safari (webkit.jxa), met de opdrachten van Playwright die glasproef.mjs gebruikt. De pagina haalt zijn werk zelf op
// bij de proefserver. Aanraken is hier een klik, en echte toetsen kan dit niet. Het zegt iets over de motor van Safari, en niets over een iPad of telefoon zelf.
import { spawn } from 'node:child_process';
import { existsSync, rmSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const inPagina = `<script>(() => {
  const stuur = (pad, x) => fetch(pad, { method: 'POST', body: JSON.stringify(x ?? null) }), mis = (t) => stuur('/-fout', String(t).slice(0, 400));
  addEventListener('error', (e) => mis(e.message)); addEventListener('unhandledrejection', (e) => mis(e.reason?.message || e.reason)); const echt = console.error; console.error = (...a) => { mis(a.join(' ')); echt.apply(console, a); };
  window.zoekEl = (s) => { const m = /^(.*):has-text\\("(.*)"\\)$/.exec(s); return m ? [...document.querySelectorAll(m[1])].filter((e) => e.textContent.includes(m[2])) : [...document.querySelectorAll(s)]; };
  (async () => { for (;;) { const w = await fetch('/-werk').then((x) => x.json()).catch(() => new Promise((ok) => setTimeout(ok, 500))); if (!w) continue; let u; try { u = { ok: await (0, eval)('(' + w.f + ')')(w.a) }; } catch (e) { u = { fout: String(e?.message || e) }; } await stuur('/-klaar/' + w.nr, u); } })();
})();</script>`;

export function maakWebkit({ breed, hoog, map, fout }) {
  let nr = 0, wacht = null, kind = null; const rij = [], open = new Map(), wens = join(map, 'wens.json'), slaap = (ms) => new Promise((ok) => setTimeout(ok, ms));
  const geef = () => { if (wacht && rij.length) { wacht.end(JSON.stringify(rij.shift())); wacht = null; } }, lijf = (vraag) => new Promise((ok) => { let t = ''; vraag.on('data', (d) => { t += d; }); vraag.on('end', () => ok(JSON.parse(t || 'null'))); });
  const evaluate = (f, a) => new Promise((ok, nee) => { open.set(++nr, { ok, nee }); rij.push({ nr, f: String(f), a }); geef(); }), met = (s, f, a) => evaluate(`({ s, a }) => { const e = zoekEl(s)[0]; if (!e) throw new Error('niet gevonden: ' + s); return (${f})(e, a); }`, { s, a });
  const tab = {
    evaluate, close: async () => { kind?.kill(); kind = null; for (const { nee } of open.values()) nee(new Error('het venster is dicht')); open.clear(); }, isClosed: () => !kind, waitForTimeout: slaap,
    async waitForFunction(f, a, { timeout = 30000 } = {}) { const t = Date.now(); while (!await evaluate(f, a)) { if (Date.now() - t > timeout) throw new Error(`duurt te lang: ${String(f).slice(0, 120)}`); await slaap(400); } },
    tap: (s) => met(s, (e) => { e.click(); }), check: (s) => met(s, (e) => { if (!e.checked) e.click(); }), textContent: (s) => met(s, (e) => e.textContent), inputValue: (s) => met(s, (e) => e.value),
    selectOption: (s, v) => met(s, (e, v) => { e.value = v; for (const n of ['input', 'change']) e.dispatchEvent(new Event(n, { bubbles: true })); }, v),
    locator: (s) => ({ count: () => evaluate((s) => zoekEl(s).length, s), tap: () => tab.tap(s), scrollIntoViewIfNeeded: () => met(s, (e) => { e.scrollIntoView({ block: 'center' }); }) }),
    async screenshot({ path, clip }) { writeFileSync(wens, JSON.stringify({ pad: path, vak: clip && [clip.x, clip.y, clip.width, clip.height] })); for (let i = 0; i < 100 && existsSync(wens); i++) await slaap(50); },
  };
  return {
    tab, inPagina,
    start(url, seconden) { rmSync(wens, { force: true }); kind = spawn('osascript', ['-l', 'JavaScript', join(dirname(fileURLToPath(import.meta.url)), 'webkit.jxa'), url, seconden, breed, hoog, wens].map(String), { stdio: ['ignore', 'inherit', 'inherit'] }); kind.on('exit', () => tab.close()); },
    /** Voor de proefserver: is deze vraag voor ons? */
    haak(vraag, antwoord) {
      const pad = vraag.url.split('?')[0]; if (!pad.startsWith('/-')) return false;
      if (pad === '/-werk') { wacht = antwoord; geef(); setTimeout(() => { if (wacht === antwoord) { antwoord.end('null'); wacht = null; } }, 20000).unref(); } else lijf(vraag).then((x) => { antwoord.end('0'); if (pad === '/-fout') fout(x); else { const nu = +pad.split('/').at(-1), { ok, nee } = open.get(nu) || {}; open.delete(nu); if (x?.fout) nee?.(new Error(x.fout)); else ok?.(x?.ok); } });
      return true;
    },
  };
}
