// Zet de beelden van de volledige bouw om naar KTX2: gecomprimeerd zoals de videokaart ze bewaart, met alle kleinere maten erbij.
// Aangeroepen door delen.mjs (taak "ktx").
//
// In:  THREE_UIT/tex/*.png (de tegels, de planten) en THREE_UIT/licht/*.png (licht_opslag.py)
// Uit: THREE_SITE/data/tex/*.ktx2
//
// Wat al eens is omgezet komt uit three/cache/ktx2, op inhoud van het beeld en opdracht: na een nieuwe lichtberekening hoeven alleen
// de lichtkaarten opnieuw.
import { execFile, execFileSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { copyFileSync, existsSync, mkdirSync, readdirSync, readFileSync, renameSync, rmSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { promisify } from 'node:util';

const draai = promisify(execFile);

/** De opdracht voor een beeld. ETC1S is vier tot zes keer kleiner om op te halen, maar kent per blokje van 4 x 4 punten maar een kleur: in
 *  de kleinere maten van baksteen, waar steen en voeg naast elkaar liggen, zat de kleur er 7 van de 255 naast. UASTC houdt dat onder de 1. */
export function opdracht(naam, info = {}) {
  const etc1s = ['-quality', '200'];
  // Lichtkaarten zijn logaritmen, geen kleuren. Gemiddeld voor de kleinere maten wordt als bij kleur: dat zit dichter bij het gemiddelde licht.
  if (naam.startsWith('lm_')) return ['-uastc', '-quality', '90', '-effort', '4', '-linear', '-mip_srgb', '-mip_clamp'];
  if (naam.startsWith('zon_')) return [...(info.nat ? ['-uastc', '-quality', '75', '-effort', '3'] : etc1s), '-linear', '-mip_clamp'];
  // Reliëf en ruwheid zijn onafhankelijk van elkaar: ETC1S mengt ze. Onder de 100 maakt basisu het bestand kleiner door blokjes te hergebruiken.
  // Op gelakt hout, marmer en tegels zag je die blokjes in de glans liggen: daar niet.
  if (naam.endsWith('_nr.png')) return ['-uastc', ...(info.ruw < 0.35 ? ['-quality', '100', '-effort', '6'] : ['-quality', '97', '-effort', '3']), '-linear'];
  if (naam.endsWith('_kleur.png')) return ['-uastc', '-quality', '88', '-effort', '3'];
  return etc1s;
}
const kloon = (van, naar) => { try { execFileSync('cp', ['-c', van, naar], { stdio: 'ignore' }); } catch { copyFileSync(van, naar); } };
export const sleutel = (pad, wat) => createHash('sha256').update(readFileSync(pad)).update(wat.join(' ')).digest('hex').slice(0, 24);

export default async function ktx({ UIT, SITE, CACHE }) {
  const naar = join(SITE, 'data', 'tex'), licht = JSON.parse(readFileSync(join(UIT, 'licht', 'licht.json'), 'utf8')).groepen;
  const ruw = Object.fromEntries(Object.values(JSON.parse(readFileSync(join(UIT, 'scene.json'), 'utf8')).materialen).filter((m) => m.tegel).map((m) => [m.tegel.nr, { ruw: m.tegel.ruw_gemiddeld }]));
  mkdirSync(naar, { recursive: true }); mkdirSync(CACHE, { recursive: true });
  const werk = ['tex', 'licht'].flatMap((map) => readdirSync(join(UIT, map)).filter((f) => f.endsWith('.png') && f !== 'hemel.png').map((f) => [f, join(UIT, map, f)]));
  const klaar = new Set(werk.map(([f]) => f.replace('.png', '.ktx2')));
  // lichtkaarten van een vorige keer die er nu niet meer zijn; planten en andere beelden van elders blijven staan
  for (const f of readdirSync(naar)) if (/^(lm|zon)_/.test(f) && !klaar.has(f)) rmSync(join(naar, f));
  let nieuw = 0, bytes = 0;
  const t0 = Date.now(), doe = async ([f, pad]) => {
    const wat = opdracht(f, ruw[f] || licht[f.replace(/^(lm|zon)_|\.png$/g, '')]), bewaard = join(CACHE, `${sleutel(pad, wat)}.ktx2`), doel = join(naar, f.replace('.png', '.ktx2'));
    if (!existsSync(bewaard)) {
      const half = `${bewaard}.${f}.half.ktx2`;        // met de naam erbij: hetzelfde beeld kan onder twee namen tegelijk aan de beurt zijn
      await draai('basisu', [pad, ...wat, '-mipmap', '-ktx2', '-output_file', half]);
      renameSync(half, bewaard);
      nieuw++;
    }
    rmSync(doel, { force: true });
    kloon(bewaard, doel);
    bytes += statSync(doel).size;
  };
  // basisu rekent zelf al op alle kernen: twee tegelijk vult de pauzes bij lezen en schrijven
  const rij = [...werk];
  await Promise.all([0, 1].map(async () => { while (rij.length) await doe(rij.shift()); }));
  console.log(`${werk.length} beelden als KTX2, ${(bytes / 1e6).toFixed(1)} MB; ${nieuw} nieuw omgezet in ${((Date.now() - t0) / 1000).toFixed(0)} s`);
}
