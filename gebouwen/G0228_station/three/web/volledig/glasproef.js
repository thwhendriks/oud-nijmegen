// Meten aan de glasreflecties: het lopende meetvenster voor de regel in beeld, en "Vergelijk hier". Dat speelt dezelfde beweging vier keer
// af, om en om met twee standen (A, B, B, A), en rekent uit wat het verschil in beeldtijd is. Het scherm staat in glasmenu.js, de rekenkant
// is los te toetsen met gereedschap/toets_glasproef.mjs.
//
// Gemeten wordt de tijd tussen twee beelden die echt getekend zijn, met de klok van de browser. De videokaart staat er apart bij.
import { telGlas, telGroepen, vlakken } from './glasgrens.js';
import { OOG } from './lopen.js';
import { meng } from './wiskunde.js';

export const AANLOOP = 3, METEN = 10, DUUR = AANLOOP + METEN, VOLGORDE = ['A', 'B', 'B', 'A'], POGINGEN = 3;       // s, s, s
export const GRENZEN = [16.7, 33.3];       // ms: de tijd per beeld bij 60 en bij 30 beelden per seconde
const KLOK = 1;                            // ms: Safari rondt zijn klok af op hele milliseconden. Wat minder scheelt is niet te meten
const SPOOR = 1.5;                         // m: verder uit elkaar is het geen stap maar een sprong
const getal = (x, d = 0) => x.toLocaleString('nl-NL', { minimumFractionDigits: d, maximumFractionDigits: d });
const som = (a) => a.reduce((x, y) => x + y, 0);

/** De tijd waarbinnen dit deel van de metingen valt. */
export function percentiel(t, deel) { const r = [...t].sort((a, b) => a - b); return r.length ? r[Math.max(0, Math.ceil(deel * r.length) - 1)] : 0; }
/** Het deel dat te laat kwam voor deze grens, met een halve beurt van het scherm speling. Safari roept een beeld soms 4 ms vroeger of later aan zonder er een te
 *  missen. Wat hier telt kwam echt minstens één beurt na de grens. */
export const boven = (t, grens, raster = 1000 / 60) => (t.length ? t.filter((x) => x > grens + raster / 2).length / t.length : 0);

// ---------------------------------------------------------------- het venster voor de regel in beeld
/** De laatste seconden, in één toestand. Na een wissel van stand, en tussen lopen en stilstaan, begint het opnieuw. */
export class Venster {
  constructor(lang = 5000) { this.lang = lang; this.wis(); }
  wis() { this.rij = []; this.laatst = null; }
  /** Een getekend beeld op dit moment (ms), met of er een vlakopname bij zat. */
  bij(nu, opname) {
    if (this.laatst !== null) this.rij.push({ nu, ms: nu - this.laatst, opname });
    this.laatst = nu;
    while (this.rij.length && this.rij[0].nu < nu - this.lang) this.rij.shift();
  }
  get stand() {
    const ms = this.rij.map((x) => x.ms), duur = som(ms) / 1000;
    return { duur, beelden: ms.length, fps: duur ? ms.length / duur : 0, p95: percentiel(ms, 0.95), nieuw: duur ? this.rij.filter((x) => x.opname).length / duur : 0, warm: duur > 1 && ms.length >= 20 };
  }
}

// ---------------------------------------------------------------- de beweging
/** Een rondje op de plek waar je staat: een ovaal met een draai erin, zo groot als er plek is. past(p) zegt of je daar kunt staan. */
export function rondje(van, past = () => true) {
  const { pos, yaw } = van, voor = [-Math.sin(yaw), 0, -Math.cos(yaw)], opzij = [Math.cos(yaw), 0, -Math.sin(yaw)];
  const hoek = (s) => (2 * Math.PI / 6.5) * (s < 1 ? s * s / 2 : s - 0.5);                  // de eerste seconde komt hij op gang
  const plek = (s, maat) => { const h = hoek(s), a = 1.6 * maat * Math.sin(h), b = 0.5 * maat * (Math.cos(h) - 1); return pos.map((x, k) => x + a * opzij[k] + b * voor[k]); };
  const maat = [1, 0.75, 0.5, 0.3, 0.15].find((m) => Array.from({ length: 53 }, (_, i) => plek(i / 4, m)).every(past)) || 0;
  return { naam: maat ? 'rondje op deze plek' : 'draaien op deze plek', maat, stand: (s) => ({ ...van, pos: plek(s, maat), yaw: yaw - 0.6 * Math.sin(hoek(s) / 1.3) }) };
}
/** Kan iemand hier staan, gezien vanaf het begin van het rondje? Geen muur ertussen of vlakbij, en dezelfde vloer. Wie zweeft heeft geen vloer nodig. */
export function pastHier(vloer, van) {
  const grond = (p) => vloer.hoogte(p[0], p[2], p[1] - 0.6), h = grond(van), staat = van[1] - h < OOG + 1;
  return (p) => !vloer.muurTussen([van[0], van[1] - 0.6, van[2]], p) && vloer.dichtst(p, 0.35, true)[0] > 0.3 && (!staat || Math.abs(grond(p) - h) < 0.25);
}
/** Onthoudt de laatste seconden dat je zelf bewoog, zodat die beweging na te spelen is: door een deur heen, of langs een hele gevel. */
export class Spoor {
  constructor() { this.rij = []; this.tijd = 0; }
  bij(dt, { oog, yaw, pitch, fov }) {
    const l = this.rij.at(-1);
    if (l && Math.hypot(...oog.map((x, k) => x - l.pos[k])) > SPOOR) { this.rij = []; this.tijd = 0; }          // een sprong is geen wandeling
    this.tijd += this.rij.length ? dt : 0;
    const draai = l ? yaw - l.yaw : 0;                                      // een hoek die een hele slag verspringt is geen draai
    this.rij.push({ s: this.tijd, pos: [...oog], yaw: l ? l.yaw + Math.atan2(Math.sin(draai), Math.cos(draai)) : yaw, pitch, fov });
    while (this.rij.length > 2 && this.tijd - this.rij[1].s > DUUR) this.rij.shift();
  }
  get lang() { return this.rij.length ? this.tijd - this.rij[0].s : 0; }
  route() {
    if (this.lang < DUUR) return null;
    const rij = [...this.rij], begin = this.tijd - DUUR;
    return { naam: 'wat je net liep', stand(s) {
      const t = begin + s; let i = rij.findIndex((x) => x.s > t); if (i < 0) i = rij.length - 1;
      const a = rij[Math.max(0, i - 1)], b = rij[i], f = Math.min(1, Math.max(0, (t - a.s) / (b.s - a.s || 1)));
      return { pos: a.pos.map((x, k) => meng(x, b.pos[k], f)), yaw: meng(a.yaw, b.yaw, f), pitch: meng(a.pitch, b.pitch, f), fov: meng(a.fov, b.fov, f) };
    } };
  }
}

// ---------------------------------------------------------------- van ritten naar een uitslag
/** De geldige ritten van één stand samen: percentielen over alle tussenpozen bij elkaar, en niet het gemiddelde van twee percentielen. */
export function vat(ritten, raster) {
  const ms = ritten.flatMap((r) => r.ms), gpu = ritten.flatMap((r) => r.gpu), duur = som(ms), deel = (f) => (duur ? som(ritten.map(f)) / duur : 0);
  return { ritten: ritten.length, beelden: ms.length, duur: duur / 1000, mediaan: percentiel(ms, 0.5), p95: percentiel(ms, 0.95), boven: GRENZEN.map((g) => boven(ms, g, raster || undefined)), fps: duur ? (1000 * ms.length) / duur : 0,
    actief: deel((r) => som(r.actief.map((t, n) => n * t))), vol: deel((r) => som(r.actief.slice(r.grens))), overgang: deel((r) => r.overgang), nieuw: duur ? (1000 * som(ritten.map((r) => r.opnamen))) / duur : 0,
    meest: Math.max(0, ...ritten.map((r) => r.actief.findLastIndex((t) => t > 0))), maten: [...new Set(ritten.map((r) => r.maat.join(' × ')))],
    gpu: gpu.length ? { n: gpu.length, mediaan: percentiel(gpu, 0.5), p95: percentiel(gpu, 0.95) } : null };
}
/** ritten: in de volgorde waarin ze gereden zijn, ook de ongeldige. a, b: de twee grenzen. raster: ms tussen twee beelden van het scherm zelf. */
export function uitslag(ritten, { a, b, raster }) {
  const geldig = (s, beurt) => ritten.find((r) => r.geldig && r.stand === s && (beurt === undefined || r.beurt === beurt)), van = (s) => vat(ritten.filter((r) => r.geldig && r.stand === s), raster);
  const u = { a, b, raster, ritten, A: van('A'), B: van('B') }, laag = Math.min(a, b), hoog = ritten.filter((r) => r.geldig && r.grens === Math.max(a, b)), tijd = som(hoog.flatMap((r) => r.ms));
  u.compleet = VOLGORDE.every((s, i) => geldig(s, i));
  // zo lang deed er echt een vlak mee dat de lage stand niet heeft
  u.extra = tijd ? som(hoog.map((r) => som(r.actief.slice(laag + 1)))) / tijd : 0;
  u.verschil = u.B.p95 - u.A.p95;
  u.paren = u.compleet ? [[0, 1], [3, 2]].map(([i, j]) => percentiel(geldig('B', j).ms, 0.95) - percentiel(geldig('A', i).ms, 0.95)) : [];
  u.spreiding = Object.fromEntries(['A', 'B'].map((s) => [s, ritten.filter((r) => r.geldig && r.stand === s).map((r) => percentiel(r.ms, 0.95))]));
  u.soort = oordeel(u);
  return u;
}
/** Houdt deze stand het tempo van het scherm bij? Dan zegt de beeldtijd niets over wat de videokaart nog over heeft. Gemeten aan hoeveel beelden er gemist zijn, en
 *  niet aan losse tussenpozen: die schommelen in Safari ook als alles op tijd is. */
export const opSchermtempo = (s, raster) => raster > 0 && s.fps > 970 / raster && s.p95 < raster * 1.5;
/** Wat je uit de uitslag mag lezen. In deze volgorde: kan het wel, deed er een extra vlak mee, was het scherm de grens, en wijzen beide paren dezelfde kant op, met
 *  meer dan de klok kan onderscheiden? */
export function oordeel(u) {
  if (!u.compleet) return 'ongeldig';
  if (u.extra < 0.01) return 'ongebruikt';
  if (opSchermtempo(u.A, u.raster) && opSchermtempo(u.B, u.raster)) return 'schermlimiet';
  return u.paren[0] * u.paren[1] > 0 && u.paren.every((x) => Math.abs(x) >= KLOK) ? 'verschil' : 'wisselt';
}
export const metTeken = (x, d = 1, eenheid = '') => { const r = Math.round(Math.abs(x) * 10 ** d); return `${!r ? '' : x > 0 ? '+' : '−'}${getal(Math.abs(x), d)}${eenheid}`; };
/** De uitkomst in één of twee zinnen. */
export function zin(u) {
  const hoog = Math.max(u.a, u.b), laag = Math.min(u.a, u.b), mee = `${hoog - laag === 1 ? `Vlak ${hoog}` : `Meer dan ${vlakken(laag)}`} deed ${getal(u.extra * 100)}% van de tijd mee.`;
  const redenen = [...new Set(u.ritten.flatMap((r) => r.redenen))].join(', '), meest = Math.max(u.A.meest, u.B.meest);
  return {
    ongeldig: `Geen geldige vergelijking: ${redenen || 'niet alle vier de ritten zijn gereden'}.`,
    ongebruikt: `Het extra vlak was niet actief. In deze beweging ${meest === 1 ? 'was' : 'waren'} hoogstens ${vlakken(meest)} tegelijk in gebruik, dus over de kosten van een extra spiegelbeeld zegt deze uitslag niets.`,
    schermlimiet: `Gelijk aan de schermlimiet: A en B houden allebei ${getal(1000 / u.raster)} beelden per seconde. Hoeveel ruimte de videokaart nog over heeft is onbekend, dus over de kosten zegt dit niets. ${mee}`,
    wisselt: `Geen eenduidig verschil: B min A was de ene keer ${u.paren.map((x) => metTeken(x, 1, ' ms')).join(' en de andere keer ')}. ${mee}`,
    verschil: `B vraagt ${getal(Math.abs(u.verschil), 1)} ms ${u.verschil > 0 ? 'meer' : 'minder'} per beeld dan A (${metTeken((100 * u.verschil) / (u.A.p95 || 1), 0, '%')} op de P95), beide keren dezelfde kant op. ${mee}`,
  }[u.soort];
}

/** De hele uitslag als gewone tekst. uitslagen: ook eerdere, elk apart. wie: { toestel, browser, profiel, versie, weer } */
export function kopie(uitslagen, wie) {
  const r = ['Oud-Nijmegen, glasreflecties vergeleken'], ms = (x) => `${getal(x, 1)} ms`, deel = (x) => `${getal(x * 100)}%`;
  r.push(`Toestel: ${wie.toestel || 'geen naam ingevuld'}`, `Browser: ${wie.browser}`, `Kijker: ${wie.versie}, profiel ${wie.profiel}`);
  for (const [i, u] of uitslagen.entries()) {
    r.push('', `Uitslag ${i + 1} van ${u.begin.toLocaleString('nl-NL', { dateStyle: 'long', timeStyle: 'short' })}, ${getal(u.open / 60)} min nadat de pagina openging`,
      `Route: ${u.route}; ${u.plek}. Weer en tijd, stil gezet: ${u.weer}. Verdeling van de vlakken: ${u.regel}. Scherm: ${getal(1000 / u.raster)} beelden/s`, zin(u));
    const kolom = (naam, f, verschil) => r.push(`  ${naam}: A ${f(u.A)} | B ${f(u.B)}${verschil ? ` | B − A ${verschil}` : ''}`);
    if (u.A.ritten && u.B.ritten) {
      kolom('P95-beeldtijd', (s) => ms(s.p95), `${metTeken(u.verschil, 1, ' ms')} (${metTeken((100 * u.verschil) / (u.A.p95 || 1), 0, '%')}), per paar ${u.paren.map((x) => metTeken(x, 1)).join(' en ')}`);
      kolom('Actieve vlakken', (s) => `${getal(s.actief, 1)} van hoogstens ${s === u.A ? u.a : u.b}, ${deel(s.vol)} van de tijd op de grens`, metTeken(u.B.actief - u.A.actief));
      kolom('Beelden per seconde', (s) => getal(s.fps, 1), metTeken(u.B.fps - u.A.fps)); kolom('Mediaan', (s) => ms(s.mediaan), metTeken(u.B.mediaan - u.A.mediaan, 1, ' ms'));
      for (const [k, g] of GRENZEN.entries()) kolom(`Later dan ${getal(g, 1)} ms`, (s) => deel(s.boven[k]), metTeken((u.B.boven[k] - u.A.boven[k]) * 100, 0, ' procentpunt'));
      kolom('Vlakopnamen per seconde', (s) => getal(s.nieuw, 1), metTeken(u.B.nieuw - u.A.nieuw)); kolom('Resolutie', (s) => s.maten.join(', '));
      kolom('Videokaart, mediaan en P95', (s) => (s.gpu ? `${ms(s.gpu.mediaan)} en ${ms(s.gpu.p95)} (${s.gpu.n} metingen)` : 'niet beschikbaar'));
    }
    for (const [j, x] of u.ritten.entries()) {
      const s = vat([{ ...x, geldig: true }], u.raster);
      r.push(`  Rit ${j + 1}, ${x.stand} (hoogstens ${vlakken(x.grens)}): ${x.geldig ? '' : `ONGELDIG, ${x.redenen.join(', ')}; `}P95 ${ms(s.p95)}, mediaan ${ms(s.mediaan)}, ${getal(s.fps, 1)} beelden/s over ${getal(s.duur, 1)} s, later dan 16,7 en 33,3 ms: ${s.boven.map(deel).join(' en ')}, actief ${x.actief.map((t, n) => (t ? `${n}: ${deel(t / (som(x.ms) || 1))}` : '')).filter(Boolean).join(' ')} (${deel(s.vol)} op de grens), overgang ${deel(s.overgang)}, ${getal(s.nieuw, 1)} opnamen/s, ${s.maten.join(', ')}, videokaart ${s.gpu ? `${ms(s.gpu.mediaan)} en ${ms(s.gpu.p95)}` : 'niet beschikbaar'}`);
    }
  }
  r.push('', 'Later dan 16,7 of 33,3 ms: het beeld kwam minstens één beurt van het scherm na die grens. De aanloop van 3 s telt niet mee.');
  return r.join('\n');
}

// ---------------------------------------------------------------- de proef zelf
/** k: wat de pagina geeft. motor, loper en S zijn die van de kijker; zet(n) zet de grens, spring(stand) gaat zonder vlucht ergens staan, laadt() zegt of er nog
 *  iets binnenkomt, wacht(aan) zet het tekenen stil, onrustig(n) laat hem doortekenen. */
export class Vergelijking {
  // vast: het weer en de klok staan stil. dicht: er wordt ook niets bijgeladen, zodat alle vier de ritten precies hetzelfde detail hebben
  constructor(k) { this.k = k; this.bezig = this.vast = this.dicht = this.stop = false; this.rit = this.houding = null; }
  /** Vóór elk beeld: zet de camera op zijn plek op de tijdlijn. Geeft true zolang het weer en de klok stil moeten staan. */
  rijd(nu) {
    const r = this.rit, { loper } = this.k;
    if (r) { r.t0 ??= nu; r.s = (nu - r.t0) / 1000; }
    const p = r ? r.route.stand(Math.min(DUUR, r.s)) : this.houding;
    if (p) { loper.laatLos(); loper.sta(); loper.buk = loper.ren = 0; Object.assign(loper, { pos: [...p.pos], yaw: p.yaw, pitch: p.pitch, fov: p.fov, rol: 0, schuif: [0, 0], wakker: !!r || loper.wakker }); }
    return this.vast;
  }
  /** Na elk beeld. */
  beeld(nu) {
    const r = this.rit, { motor } = this.k;
    if (!r) return;
    const maat = motor.inMaat.join(), t = telGlas(motor.rond), ms = nu - r.laatst;
    if (r.was && r.was !== maat) r.mis('de scherpte of de maat van het beeld wisselde');
    if (motor.fouten.length > r.fouten) r.mis('de videokaart gaf een fout');
    r.was = maat;
    // alleen tussenpozen die helemaal binnen de tien seconden vallen
    if (r.s >= AANLOOP && r.s <= DUUR && r.laatst !== null && r.in) {
      r.ms.push(ms); r.actief[t.actief] = (r.actief[t.actief] || 0) + ms; r.opnamen += t.opname ? 1 : 0;
      if (t.overgang) r.overgang += ms;
      if (this.k.laadt()) { r.laden += ms; if (r.laden > 250) r.mis('er werd nog geladen'); }
      r.tot = motor.nr;
    }
    r.in = r.s >= AANLOOP; r.laatst = nu;
    if (r.in) r.vanaf ??= motor.nr + 1;
    if (r.s >= DUUR) { this.rit = null; this.houding = r.route.stand(0); r.klaar(); }
  }
  /** Een tijd van de videokaart, met het nummer van het beeld waar hij bij hoort: die komt een paar beelden later terug. */
  gpu(ms, nr) { const r = this.ritten?.findLast((x) => nr >= x.vanaf && nr <= (x.tot ?? Infinity)); if (r) r.gpu.push(ms); }

  pauze(ms) { return new Promise((ok, nee) => setTimeout(() => (this.stop ? nee(new Error('gestopt')) : ok()), ms)); }
  async totBinnen(hoogstens) { const t = performance.now(); let rustig = 0; while (rustig < 3 && performance.now() - t < hoogstens) { await this.pauze(80); rustig = this.k.laadt() ? 0 : rustig + 1; } }
  /** Hoe vaak ververst het scherm zelf? Gemeten terwijl er niets getekend wordt. */
  async schermtempo(n = 40) {
    this.k.wacht(true);
    try {
      const t = []; let was = 0;
      await new Promise((ok) => { const f = (nu) => { if (was) t.push(nu - was); was = nu; if (t.length < n && !this.stop) requestAnimationFrame(f); else ok(); }; requestAnimationFrame(f); });
      const m = percentiel(t, 0.5); return som(t) / som(t.map((x) => Math.max(1, Math.round(x / m))));          // per beurt: losse tijden zijn in Safari afgerond
    } finally { this.k.wacht(false); }
  }
  async speel(stand, grens, beurt, route) {
    const { motor, spring, zet } = this.k, r = { stand, grens, beurt, route, ms: [], gpu: [], actief: Array(6).fill(0), overgang: 0, opnamen: 0, laden: 0, laatst: null, redenen: [], fouten: motor.fouten.length };
    r.mis = (w) => { if (!r.redenen.includes(w)) r.redenen.push(w); };
    const weg = () => r.mis('de pagina was even niet in beeld');
    document.addEventListener('visibilitychange', weg);
    try {
      const p = route.stand(0);
      zet(grens); this.houding = null; spring({ ...p, oog: p.pos });
      this.ritten.push(r);
      await new Promise((ok, nee) => { r.klaar = ok; this.breekAf = () => nee(new Error('gestopt')); this.rit = r; });
    } finally { document.removeEventListener('visibilitychange', weg); this.rit = null; }
    r.maat = [...motor.inMaat]; if (r.ms.length < 20) r.mis('er werden te weinig beelden getekend');
    r.geldig = !r.redenen.length;
    return r;
  }
  /** Kijkt rond vanaf deze plek, en telt per richting de vlakken die de kijker daar echt ziet. Geeft de drukste: { yaw, aantal }. */
  async zoekDrukte(van, richtingen = 8) {
    const { motor, loper } = this.k, klein = 0.0006 * motor.uit[0] * motor.uit[1]; let beste = { yaw: van.yaw, aantal: 0 };
    for (let i = 0; i < richtingen; i++) {
      const yaw = van.yaw + (i * 2 * Math.PI) / richtingen;
      this.houding = { ...van, yaw }; loper.wakker = true;
      // genoeg beelden voor een verse diepte van het beeld: zonder die telt wat achter een muur staat mee
      for (let tot = motor.nr + 15, n = 0; motor.nr < tot && n < 40; n++) await this.pauze(50);
      const aantal = telGroepen(motor.rond.lijst, klein); if (aantal > beste.aantal) beste = { yaw, aantal };
    }
    return beste;
  }
  /** De hele vergelijking. meld({ tekst, deel }) werkt de kaart bij. Zet na afloop alles terug, ook na stoppen. Geeft de uitslag, of null na stoppen. */
  async begin({ a, b, route, meld = () => {} }) {
    const { k } = this, { S, loper, motor } = k, voor = { stand: { oog: [...loper.pos], yaw: loper.yaw, pitch: loper.pitch, fov: loper.fov, rol: loper.rol, schuif: [...loper.schuif] }, vast: S.vast, grens: motor.glasgrens ?? null };
    let slot = null, raster = 0;
    this.bezig = this.vast = true; this.stop = false; this.ritten = []; this.breekAf = null;
    try {
      slot = await navigator.wakeLock?.request('screen').catch(() => null);
      S.vast = S.schaal;                                                    // de scherpte van nu, voor alle vier de ritten
      for (let s = 0; s <= DUUR; s += 0.65) { meld({ tekst: 'Voorbereiden: de route wordt één keer nagelopen, zodat alles binnen is', deel: (0.1 * s) / DUUR }); this.houding = route.stand(s); loper.wakker = true; await this.totBinnen(5000); }
      raster = await this.schermtempo();
      this.houding = route.stand(0); loper.wakker = true; await this.pauze(900); await this.totBinnen(5000); this.dicht = true;
      for (const [beurt, stand] of VOLGORDE.entries()) {
        const grens = stand === 'A' ? a : b; let r;
        for (let poging = 1; poging <= POGINGEN && !r?.geldig; poging++) {
          const wat = `Rit ${beurt + 1} van ${VOLGORDE.length}: stand ${stand}, hoogstens ${vlakken(grens)}`, nog = poging > 1 ? `. Opnieuw, want ${r.redenen.join(' en ')}` : '';
          const teller = setInterval(() => { const s = this.rit?.s ?? 0; meld({ tekst: `${wat}. ${s < AANLOOP ? 'Aanloop' : `Meet nog ${Math.max(0, Math.ceil(DUUR - s))} s`}${nog}`, deel: 0.1 + 0.9 * ((beurt + Math.min(1, s / DUUR)) / VOLGORDE.length) }); }, 200);
          try { r = await this.speel(stand, grens, beurt, route); } finally { clearInterval(teller); }
        }
        if (!r.geldig) break;
      }
      this.dicht = false; await this.pauze(200).catch(() => {});                                // de laatste tijden van de videokaart zijn nog onderweg. Wie nu stopt heeft zijn vier ritten al
      const u = uitslag(this.ritten, { a, b, raster });
      if (u.soort === 'ongebruikt') {
        meld({ tekst: 'Zoekt een kant waar meer glas te zien is', deel: 1 });
        u.drukst = await this.zoekDrukte(route.stand(0)).catch((e) => { if (this.stop) return null; throw e; });          // stoppen kost hier alleen de aanwijzing, niet de uitslag
      }
      return u;
    } catch (e) { if (this.stop) return null; throw e; } finally {
      this.rit = this.houding = null; this.bezig = this.vast = this.dicht = false; S.vast = voor.vast; k.zet(voor.grens); k.spring(voor.stand); slot?.release?.().catch(() => {});
    }
  }
  breek() { this.stop = true; this.breekAf?.(); }
}
