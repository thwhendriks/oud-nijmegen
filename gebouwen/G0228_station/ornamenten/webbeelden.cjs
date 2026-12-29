// Leg de camera's uit één dossier vast in de lokale WebGPU-kijker. Zie README.md.
// node ornamenten/webbeelden.cjs /pad/naar/ramshoorn/dossier.json [/lege/uitvoermap]
const assert = require('node:assert/strict');
const { existsSync, mkdirSync, readdirSync, readFileSync, writeFileSync } = require('node:fs');
const { dirname, join, resolve } = require('node:path');

async function opname(tab, url, id, naam, camera) {
  url.searchParams.set('aanzicht', naam);
  await tab.goto(url.href, { waitUntil: 'domcontentloaded' });
  await tab.waitForFunction(() => window.__station?.klaar || document.querySelector('#toneel.mis'), null, { timeout: 60000 });
  if (!await tab.evaluate(() => window.__station?.klaar)) throw Error(await tab.innerText('#ladentekst'));
  await tab.evaluate(() => {
    for (const [k, waarde] of [['scherpte', '1'], ['fijnheid', '0.4']]) {
      const knop = document.getElementById(k);
      knop.value = waarde;
      knop.dispatchEvent(new Event('change'));
    }
  });
  await tab.waitForFunction(() => {
    const { S, stroom } = window.__station;
    return S.fijn >= 0.99 && S.gewicht >= 90 && stroom.tekort === 0;
  }, null, { timeout: 35000 });
  const toets = await tab.evaluate(({ id, plek }) => {
    const { inhoud, loper, motor, model, stand } = window.__station;
    const groep = model.groepen.findIndex(({ naam }) => {
      const g = inhoud.groepen[naam];
      return g.ornament === id && g.ornament_plek === plek;
    });
    let fijn = 0, geladen = 0;
    for (let i = 0; i < model.B; i++) {
      if (model.groep[i] !== groep || model.zelf[i] !== 0) continue;
      fijn += model.nd[i] + 1;
      if (model.aanwezig[model.paginaVan[i]]) geladen += model.nd[i] + 1;
    }
    return { versie: inhoud.versie, punt: document.querySelector('#punten [aria-pressed=true]')?.textContent,
      oog: [...loper.oog], fijn, geladen, schaal: stand().schaal, fouten: motor.fouten.length };
  }, { id, plek: naam.split('-')[0] });
  const [x, y, z] = camera.pos;
  assert.equal(toets.punt, url.searchParams.get('plek'), naam);
  assert(Math.hypot(toets.oog[0] - x, toets.oog[1] - z, toets.oog[2] + y) < 0.005, 'Ander standpunt bij ' + naam);
  assert.equal(toets.fouten, 0, naam);
  assert(toets.schaal >= 0.99 && toets.fijn > 0, 'Controleer de scherpte en de ornamentgroep bij ' + naam);
  console.log(naam, toets.versie, toets.geladen, 'van', toets.fijn, 'driehoeken van het fijnste niveau geladen');
  return toets;
}

async function maak() {
  assert(process.argv[2], 'Geef het pad naar dossier.json');
  const dossier = resolve(process.argv[2]);
  const { id, kaart } = JSON.parse(readFileSync(dossier, 'utf8'));
  const uit = resolve(process.argv[3] || join(dirname(dossier), 'webbeelden'));
  assert(kaart.kijker, 'Maak de collectie met --station');
  const url = new URL(kaart.kijker);
  assert(['127.0.0.1', 'localhost', '[::1]'].includes(url.hostname) && url.protocol === 'http:', 'Gebruik de lokale stationskijker');
  const lijst = Object.entries(kaart.station.aanzichten || {});
  assert(lijst.length > 0 && lijst.every(([naam]) => /^[a-z0-9_]+-[a-z0-9_]+$/.test(naam)), 'Controleer station.aanzichten');
  assert(!existsSync(uit) || readdirSync(uit).length === 0, 'Kies voor een nieuwe ronde een lege map');
  for (const k of ['film', 'levend', 'vooruit']) url.searchParams.set(k, 'uit');
  url.searchParams.set('kaal', '1');
  const { chromium } = require('playwright-core');
  const browser = await chromium.launch({ executablePath: process.env.CHROMIUM || undefined,
    args: ['--use-angle=metal', '--enable-unsafe-webgpu', '--mute-audio', '--ignore-gpu-blocklist'] });
  const beelden = new Map(), metingen = {}, fouten = [];
  try {
    const context = await browser.newContext({ viewport: { width: 1200, height: 900 }, reducedMotion: 'reduce' });
    context.on('weberror', e => fouten.push(e.error().message));
    context.on('response', r => { if (r.status() >= 400 && !r.url().includes('favicon')) fouten.push(r.url()); });
    for (const [naam, camera] of lijst) {
      const tab = await context.newPage();
      try {
        metingen[naam] = await opname(tab, url, id, naam, camera);
        beelden.set(naam, await tab.screenshot());
        assert.deepEqual(fouten, []);
      } finally { await tab.close(); }
    }
  } finally { await browser.close(); }
  assert.equal(new Set(Object.values(metingen).map(m => m.versie)).size, 1, 'Model tijdens het opnemen veranderd');
  mkdirSync(uit, { recursive: true });
  for (const [naam, png] of beelden) writeFileSync(join(uit, naam + '.png'), png, { flag: 'wx' });
  writeFileSync(join(uit, 'metingen.json'), JSON.stringify(metingen, null, 2) + '\n', { flag: 'wx' });
}

maak().catch(e => { console.error(e); process.exitCode = 1; });
