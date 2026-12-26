// Bundelt wat de kijker met WebGPU naast de vorm nodig heeft: texturen, planten, rondom-beelden en de vlakken om op te lopen.
// Aangeroepen door delen.mjs (taak "texturen"), na de taak "pagina".
//
// Een KTX2-bestand bewaart zijn maten van klein naar groot. Daar maakt de kijker gebruik van: beeld_begin.bin heeft van elke
// textuur alleen de maten tot 256 beeldpunten, voor het eerste beeld. De grote maten staan in beeld_*.bin (de hele bestanden
// achter elkaar) en die vraagt de browser er los uit (HTTP Range), alleen voor wat je van dichtbij ziet.
import { createHash } from 'node:crypto';
import { closeSync, existsSync, openSync, readdirSync, readFileSync, rmSync, writeFileSync, writeSync } from 'node:fs';
import { join } from 'node:path';
import { deflateRawSync } from 'node:zlib';
import { lucht, rondom } from './hdr.mjs';
import { doorzichtig, Muren } from './openingen.mjs';
import { leesZone } from './vorm_lezen.mjs';

const DIEP = -1, BODEM = -4.6;             // m: terrein dat lager ligt hoort bij de helling naast het station; onder de tunnel ligt alleen nog de bodem van de bouwkuil
const DOORLOOP = new Set(['deur', 'glas', 'glas_lood', 'matglas', 'portaalglas', 'ruit', 'uurglas', 'doek', 'kozijn', 'lijst', 'eiken']);
// Van wat licht per hoekpunt heeft tellen de grotere stukken mee (GROOT, m2). Alleen steen houdt je tegen en draagt je, en overpad: de planken over
// het spoor en de plateaus van de bagageliften. Andere vlakken van hout niet, anders klim je op banken en balies.
const STEEN = /steen|tegel|wand|kalk|voet|perron|overpad/, GROOT = 0.02;

const GROF = 0.03;           // m: zoveel mag een ding hier afwijken van zijn fijnste vorm

/** Wat is een driehoek voor een bezoeker? vloer, muur, los (een deur, ruit of zuil: je loopt erdoorheen, maar blijft er niet in staan), helling
 *  (het terrein naast het station, daar kom je niet) of niets. kaart: heeft het een lichtkaart; y: de drie hoogtes; hoek: hoe ver hij omhoog kijkt. */
export function loopsoort(mat, kaart, y, hoek, m2) {
  const laag = Math.min(...y), hoog = Math.max(...y);
  if (kaart && mat === 'terrein' && hoek > 0 && laag < DIEP) return 'helling';
  if (hoog < BODEM || (!kaart && m2 < GROOT)) return null;
  if (hoek >= 0.75) return kaart || STEEN.test(mat) ? 'vloer' : null;
  if (hoek <= -0.75 || laag > 3) return null;
  if (kaart ? !DOORLOOP.has(mat) : STEEN.test(mat)) return 'muur';
  return m2 >= GROOT && (hoog > 0.5 || laag < DIEP) ? 'los' : null;           // op lijfhoogte
}

export default async function beeld({ SITE, UIT, DELEN, BESTAND, leesPlanten }) {
  const manifest = JSON.parse(readFileSync(join(UIT, 'scene.json'), 'utf8')), licht = JSON.parse(readFileSync(join(UIT, 'licht', 'licht.json'), 'utf8')), vorm = JSON.parse(readFileSync(join(DELEN, 'vorm.json'), 'utf8'));
  for (const f of readdirSync(DELEN)) if (/^(beeld|planten)_.*\.bin$/.test(f)) rmSync(join(DELEN, f));

  // het licht per groep: het bereik van de opslag, de kleur van het weerkaatste zonlicht en de namen van de lichtkaarten
  for (const [naam, info] of Object.entries(manifest.groepen)) {
    const l = licht.groepen[naam];
    if (!l) continue;
    const { laag, hoog, zonkleur, vuil, nat } = l;
    info.licht = { laag, hoog, zonkleur, vuil, ...(info.soort === 'lm' ? { kaart: `lm_${naam}.png`, zon: `zon_${naam}.png`, ...(nat ? { nat } : {}) } : {}) };
    for (const k of ['lm', 'vc', 'lm_ruw']) delete info[k];
  }

  // Precies dezelfde beelden maar één keer: de nerf van alle soorten eikenhout, het reliëf van alle soorten zandsteen, alles wat effen is.
  const map = join(SITE, 'data', 'tex'), eerste = new Map(), inhoudVan = (f) => { const p = join(map, f.replace('.png', '.ktx2')); return existsSync(p) ? createHash('sha256').update(readFileSync(p)).digest('hex') : f; };
  let dubbel = 0;
  for (const m of Object.values(manifest.materialen)) for (const k of ['kleur', 'nr']) if (m.tegel?.[k]) {
    const h = k + inhoudVan(m.tegel[k]);
    if (!eerste.has(h)) eerste.set(h, m.tegel[k]); else if (eerste.get(h) !== m.tegel[k]) { m.tegel[k] = eerste.get(h); dubbel++; }
  }

  // welke texturen de kijker gebruikt
  const nodig = new Set(['patroon_matglas.png']);
  for (const g of vorm.groepen) {
    const info = manifest.groepen[g.naam], m = manifest.materialen[info.mat];
    if (info.soort !== 'glas' && m?.tegel) { nodig.add(m.tegel.kleur); nodig.add(m.tegel.nr); }
    if (info.licht?.kaart) { nodig.add(info.licht.kaart); nodig.add(info.licht.zon); }
  }
  for (const f of readdirSync(map)) if (f.startsWith('planten_')) nodig.add(f.replace('.ktx2', '.png'));

  // de lichtkaarten van buiten vooraan: die bepalen het eerste beeld; de hal achteraan
  const rang = (n) => (/^(lm|zon)_buiten/.test(n) ? 1 : /^tegel_.*_kleur/.test(n) ? 2 : n.startsWith('tegel') ? 3 : n.startsWith('planten') ? 4 : 5);
  const namen = [...nodig].sort((a, b) => rang(a) - rang(b) || (a < b ? -1 : 1)), texturen = {};
  const begin = openSync(join(DELEN, 'beeld_begin.bin'), 'w');
  let nr = -1, vol = Infinity, fd = 0, plekB = 0, som = 0;
  for (const naam of namen) {
    const pad = join(map, naam.replace('.png', '.ktx2'));
    if (!existsSync(pad)) { console.warn('ontbreekt:', naam); continue; }
    const b = readFileSync(pad), w = b.readUInt32LE(20), h = b.readUInt32LE(24), maten = b.readUInt32LE(40), getal = (o) => Number(b.readBigUInt64LE(o));
    const plek = Array.from({ length: maten }, (_, k) => [getal(80 + k * 24), getal(88 + k * 24)]);
    for (let k = 1; k < maten; k++) if (plek[k][0] + plek[k][1] > plek[k - 1][0]) throw new Error(`${naam}: maten staan niet van klein naar groot`);
    let k0 = 0;
    while (k0 < maten - 1 && Math.max(w, h) >> k0 > 256 && (w >> k0 + 1) % 4 === 0 && (h >> k0 + 1) % 4 === 0) k0++;
    if (vol + b.length > BESTAND) { if (fd) closeSync(fd); fd = openSync(join(DELEN, `beeld_${++nr}.bin`), 'w'); vol = 0; }
    writeSync(fd, b);
    const eind = plek[k0][0] + plek[k0][1];
    writeSync(begin, b.subarray(0, eind));
    // [breedte, hoogte, 1 = UASTC (anders ETC1S), bytes, plek in begin, bytes in begin, kleinste maat die daar ontbreekt, bestand, plek, einde van de kop, [plek, bytes] per maat]
    const kop = Math.max(80 + maten * 24, b.readUInt32LE(48) + b.readUInt32LE(52), b.readUInt32LE(56) + b.readUInt32LE(60), getal(64) + getal(72));
    texturen[naam] = [w, h, b.readUInt32LE(44) === 1 ? 0 : 1, b.length, plekB, eind, k0, nr, vol, kop, plek.slice(0, k0)];
    vol += b.length; som += b.length; plekB += eind;
  }
  closeSync(fd); closeSync(begin);
  console.log(`${namen.length} texturen (${dubbel} keer hetzelfde beeld gedeeld): ${(plekB / 1e6).toFixed(1)} MB voor het eerste beeld, ${(som / 1e6).toFixed(1)} MB in ${nr + 1} bestanden`);

  // planten: hoogstens BESTAND per stuk
  const planten = {};
  for (const [soort, f] of [['l', 'planten_licht.bin'], ['v', 'planten.bin']]) {
    const b = readFileSync(join(SITE, 'data', f)), stuk = Math.floor(BESTAND / 4) * 4;
    planten[soort] = [];
    for (let i = 0; i * stuk < b.length; i++) { const d = b.subarray(i * stuk, (i + 1) * stuk), n = `planten_${soort}_${i}.bin`; writeFileSync(join(DELEN, n), d); planten[soort].push([n, d.length]); }
  }

  // waar je op staat, waar je tegenaan loopt en waar je niet in blijft staan, in stappen van 1/128 m
  const soort = { vloer: [], muur: [], los: [] }, { vloer, muur, los } = soort, kuil = [], S = 128, dicht = {}, grond = [];
  for (const g of vorm.groepen) {
    const info = manifest.groepen[g.naam], kaart = info.soort === 'lm';
    const t = JSON.parse(readFileSync(join(DELEN, 'tussen', `${g.naam}.json`), 'utf8')), d = readFileSync(join(DELEN, 'tussen', `${g.naam}.bin`)), lm = t.woorden - 1;
    const gras = ['gras', 'noord_gras'].includes(info.mat) ? { naam: g.naam, d: [] } : null;
    if (gras) grond.push(gras);
    let som = 0, somUv = 0;
    const fout = (i) => (i < 0 ? Infinity : t.groepen[i][4]);
    for (const [p, , h, nd, zelf, ouder, ox, oy, oz, , , , by, , br] of t.blokjes) {
      if (fout(zelf) > GROF || fout(ouder) <= GROF || (!kaart && (by - br > 3 || by + br < BODEM))) continue;       // een ander niveau, of te hoog of te laag
      const punt = (i) => { const o = p + d[t.bytesP + h + i] * t.woorden * 4; return [ox + d.readUInt16LE(o) * t.stap[0], oy + d.readUInt16LE(o + 2) * t.stap[1], oz + d.readUInt16LE(o + 4) * t.stap[2]]; };
      for (let i = 0; i < nd * 3; i += 3) {
        const a = punt(i), b = punt(i + 1), c = punt(i + 2);
        const u = b.map((x, k) => x - a[k]), v = c.map((x, k) => x - a[k]), n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...n);
        const s = l > 1e-6 && loopsoort(info.mat, kaart, [a[1], b[1], c[1]], n[1] / l, l / 2);
        if (s === 'helling') kuil.push([a, b, c]); else if (s) soort[s].push(...[...a, ...b, ...c].map((x) => Math.round(x * S)));
        if (!kaart) continue;
        const w = [0, 1, 2].map((k) => { const x = d.readUInt32LE(p + (d[t.bytesP + h + i + k] * t.woorden + lm) * 4); return [(x & 32767) / 32767, ((x >>> 15) & 32767) / 32767]; });
        gras?.d.push([a, b, c].flatMap((x, k) => [x[0], x[2], ...w[k], x[1]]));
        som += l; somUv += Math.abs((w[1][0] - w[0][0]) * (w[2][1] - w[0][1]) - (w[2][0] - w[0][0]) * (w[1][1] - w[0][1]));
      }
    }
    if (kaart) dicht[g.naam] = Math.round(Math.sqrt(somUv / Math.max(som, 1e-9)) * 1e5) / 1e5;       // deel van de lichtkaart per meter
  }
  muur.push(...randVan(kuil).map((x) => Math.round(x * S)));
  const bots = Buffer.concat([Buffer.from(new Uint32Array([vloer.length / 9, muur.length / 9, S]).buffer), Buffer.from(new Int16Array([...vloer, ...muur, ...los].map((x) => Math.max(-32768, Math.min(32767, x)))).buffer)]);
  writeFileSync(join(DELEN, 'botsen.bin'), deflateRawSync(bots, { level: 9 }));
  console.log(`botsen: ${vloer.length / 9} vlakken om op te staan, ${muur.length / 9} van muren, ${los.length / 9} van deuren, ruiten en losse dingen; ${kuil.length} van de helling, daar loop je niet`);

  // waar de muren van de hal open zijn, en op welke diepte de deuren aan het plein staan: aan die kant ervan is het buiten
  const hal = new Muren(manifest.detail?.muren, manifest.detail?.vloer), deuren = [new Map(), new Map()];
  for (const zone of ['binnen', 'buiten']) for (const { info, pos, idx } of await leesZone(UIT, zone, manifest, false)) {
    if (!doorzichtig(info)) hal.teken(pos, idx);
    if (zone === 'buiten' && info.mat === 'deur') deurvlak(pos, idx, manifest.hal, deuren);
  }
  const muren = hal.metOpeningen(), deur_z = deuren.map((m) => +[...m].reduce((a, b) => (b[1] > a[1] ? b : a))[0]);
  console.log(`deuren van de hal aan het plein: z ${deur_z[0]} naast het portaal, z ${deur_z[1]} in het portaal`);
  console.log(`openingen in de muren van de hal: ${muren.map((w) => `${w.as} ${w.plek}: ${w.openingen.length}`).join(', ')}`);

  const gras = legGras(leesPlanten(join(SITE, 'data', 'planten.bin')).gras, grond);
  writeFileSync(join(DELEN, 'gras.bin'), deflateRawSync(gras.buf, { level: 9 }));

  for (const n of ['buiten', 'binnen', 'plein', ...Object.keys(manifest.omgeving.spiegel_extra_m || {})]) writeFileSync(join(DELEN, `spiegel_${n}.bin`), rondom(join(UIT, `spiegel_${n}.hdr`)));
  const hemel = lucht(join(UIT, 'hemel.hdr'));
  writeFileSync(join(DELEN, 'lucht.bin'), hemel);
  console.log(`lucht: ${(hemel.length / 1e6).toFixed(2)} MB`);
  // De kijker zet de versie achter elke naam: zo komen nooit oude en nieuwe stukken door elkaar uit de cache van de browser.
  const h = createHash('sha256');
  for (const f of readdirSync(DELEN).sort()) if (f.endsWith('.bin')) h.update(f).update(readFileSync(join(DELEN, f)));
  const versie = h.digest('hex').slice(0, 10), { standpunten_blender, groepen, ...rest } = manifest;
  writeFileSync(join(DELEN, 'inhoud.json'), JSON.stringify({ versie, ...rest, hal: { ...rest.hal, deur_z }, detail: { ...rest.detail, muren }, groepen, vorm, texturen, planten, dicht, gras: gras.kop }));
}

// Telt per diepte (z, op de millimeter) hoeveel deur er naar het plein kijkt: naast het portaal, en in het portaal dat vooruitsteekt.
function deurvlak(pos, idx, hal, uit) {
  const voor = -hal.y[0];
  for (let i = 0; i < idx.length; i += 3) {
    const [a, b, c] = [idx[i] * 3, idx[i + 1] * 3, idx[i + 2] * 3], x = (pos[a] + pos[b] + pos[c]) / 3, z = pos[a + 2];
    if (x < hal.x[0] || x > hal.x[1] || Math.abs(z - voor + 1) > 2 || Math.max(Math.abs(pos[b + 2] - z), Math.abs(pos[c + 2] - z)) > 1e-3) continue;
    const m = ((pos[b] - pos[a]) * (pos[c + 1] - pos[a + 1]) - (pos[b + 1] - pos[a + 1]) * (pos[c] - pos[a])) / 2, k = z.toFixed(3), waar = uit[Math.abs(x) < 6 ? 1 : 0];
    if (m > 0) waar.set(k, (waar.get(k) || 0) + m);
  }
}

// De helling naast het station en het erf onderaan zijn geen vloer: in het echt stond er een hek voor. Dat hek is te fijn om als muur mee te tellen, dus
// komt er een onzichtbare wand op de bovenrand. Die staat er ook waar geen hek is: langs het spoor en in de opening bij de gebogen muur.
function randVan(kuil) {
  const naam = (p) => p.map((x) => Math.round(x * 100)).join(), randen = new Map(), uit = [];
  for (const d of kuil) for (let k = 0; k < 3; k++) {
    const a = d[k], b = d[(k + 1) % 3], s = [naam(a), naam(b)].sort().join('|');
    if (randen.has(s)) randen.set(s, null); else randen.set(s, [a, b]);
  }
  // De driehoeken lopen linksom, van boven gezien. Rechts van een rand is dus buiten: daar komt de bezoeker vandaan, en die kant telt.
  for (const r of randen.values()) if (r && Math.min(r[0][1], r[1][1]) > DIEP) {
    const [[ax, , az], [bx, , bz]] = r, onder = DIEP - 1, boven = 2;
    uit.push(ax, onder, az, bx, onder, bz, bx, boven, bz, ax, onder, az, bx, boven, bz, ax, boven, az);
  }
  return uit;
}

// Gras staat in tegels van een meter. Per tegel: waar ligt hij in de lichtkaart van de grond eronder? De lichtkaart loopt over een
// vlak gelijkmatig door, dus een beginpunt en twee hellingen zijn genoeg.
// Uit: 12 getallen per tegel (plek, hoek, plek in de lichtkaart, maat, kwartslag of -1, hellingen), dan per grondgroep paren (tegel, zode).
function legGras(g, grond) {
  const T = g.tegels, nT = T.length / 8, rij = new Float32Array(nT * 12), stel = grond.map(() => []), vak = new Map(), CEL = 4;
  const totLijn = (x, z, ax, az, bx, bz) => { const dx = bx - ax, dz = bz - az, f = Math.min(1, Math.max(0, ((x - ax) * dx + (z - az) * dz) / (dx * dx + dz * dz || 1))); return Math.hypot(x - ax - f * dx, z - az - f * dz); };
  grond.forEach(({ d: vlakken }, q) => {
    for (const [x0, z0, u0, v0, y0, x1, z1, u1, v1, y1, x2, z2, u2, v2, y2] of vlakken) {
      const det = (x1 - x0) * (z2 - z0) - (x2 - x0) * (z1 - z0);
      if (Math.abs(det) < 1e-6 || Math.max(y0, y1, y2) - Math.min(y0, y1, y2) > 0.02) continue;
      const h = (a0, a1, a2) => [((a1 - a0) * (z2 - z0) - (a2 - a0) * (z1 - z0)) / det, ((a2 - a0) * (x1 - x0) - (a1 - a0) * (x2 - x0)) / det], [ux, uz] = h(u0, u1, u2), [vx, vz] = h(v0, v1, v2);
      const dr = { q, y: y0, x0, z0, u0, v0, x1, z1, x2, z2, det, ux, uz, vx, vz }, deel = (f, a, b, c) => Math.floor(f(a, b, c) / CEL);
      for (let x = deel(Math.min, x0, x1, x2); x <= deel(Math.max, x0, x1, x2); x++) for (let z = deel(Math.min, z0, z1, z2); z <= deel(Math.max, z0, z1, z2); z++) { const s = x * 100003 + z; (vak.get(s) || vak.set(s, []).get(s)).push(dr); }
    }
  });
  let zonder = 0;
  for (let i = 0; i < nT; i++) {
    const [x, y, z, hoek, kwart, soort, variant] = T.subarray(i * 8, i * 8 + 8);
    let best = null, af = Infinity;
    for (const d of vak.get(Math.floor(x / CEL) * 100003 + Math.floor(z / CEL)) || []) {
      const s = ((x - d.x0) * (d.z2 - d.z0) - (d.x2 - d.x0) * (z - d.z0)) / d.det, t = ((d.x1 - d.x0) * (z - d.z0) - (x - d.x0) * (d.z1 - d.z0)) / d.det;
      const rand = s >= 0 && t >= 0 && s + t <= 1 ? 0 : Math.min(totLijn(x, z, d.x0, d.z0, d.x1, d.z1), totLijn(x, z, d.x1, d.z1, d.x2, d.z2), totLijn(x, z, d.x2, d.z2, d.x0, d.z0));
      const buiten = rand + 5 * Math.abs(d.y - y);
      if (buiten < af) { af = buiten; best = d; }
    }
    if (!best || af > 1.5) { zonder++; continue; }
    const zode = g.zoden.findIndex((q) => q.soort === soort && q.variant === variant), dx = x - best.x0, dz = z - best.z0;
    rij.set([x, y, z, hoek, best.u0 + best.ux * dx + best.uz * dz, best.v0 + best.vx * dx + best.vz * dz, g.zoden[zode].maat, soort === 2 ? -1 : kwart, best.ux, best.vx, best.uz, best.vz], i * 12);
    stel[best.q].push(i, zode);
  }
  const delen = [];
  let plek = nT * 48;
  grond.forEach(({ naam }, q) => { if (stel[q].length) { delen.push([naam, plek, stel[q].length / 2]); plek += stel[q].length * 2; } });
  console.log(`gras: ${nT - zonder} tegels op ${delen.length} grondgroepen${zonder ? `, ${zonder} zonder grond` : ''}`);
  return { kop: { tegels: nT, delen }, buf: Buffer.concat([Buffer.from(rij.buffer), ...grond.map((_, q) => Buffer.from(new Uint16Array(stel[q]).buffer))]) };
}
