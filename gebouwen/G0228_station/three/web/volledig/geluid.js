// Het geluid in de kijker. Vier delen:
//   ruimte.js   rekent uit hoe een geluid bij je oor aankomt en hoe de ruimte om je heen klinkt, op een eigen draad (een werker), hoogstens vijf keer per tel
//   klank.js    maakt de geluiden en de galm, ook op een eigen draad (AudioWorklet)
//   Regie       hieronder: wat er te horen is. Welke bronnen er zijn, wanneer je voet de grond raakt, wanneer een klok slaat. Weet niets van de browser
//   Geluid      hieronder: de browser. Ophalen, aan- en uitzetten, en alles aan elkaar knopen
//
// Wat er klinkt en waar staat in geluid.toml, en komt mee in galm.bin. Iets nieuws in de wereld, zoals een tram, heeft hier geen eigen code nodig:
//   const tram = geluid.bron({ klank: 'tram', db: 90, p: [x, y, z] });  tram.zet([x, y, z]);  tram.weg();
// Dan klopt vanzelf hoe hij klinkt: om de hoek, door een ruit, met de galm van de plek. Nieuw is alleen hoe zo'n ding klinkt, in KLANKEN in klank.js.
import { klem } from './wiskunde.js';

const VAAK = 200, VER = 0.12;              // ms en m: zo vaak kijkt ruimte.js opnieuw, en alleen als je zoveel verschoven bent
const SNEL = 1.5;                          // de kijker loopt harder dan een mens: zo klinkt lopen als lopen, en rennen als rennen
const HARDSTE = [7, 11];                   // m/s: vanaf hier worden je stappen zachter, en hier zijn ze weg. Zo snel gaat een lange tik-wandeling

// ---------------------------------------------------------------- wat er te horen is
export class Regie {
  constructor() {
    this.nr = 0; this.bronnen = new Map(); this.motor = []; this.ruimte = new Map(); this.weg = [];          // motor, ruimte en weg: wat nog verstuurd moet worden
    this.oor = null; this.stoffen = []; this.vloer = null; this.slaan = []; this.stappen = null; this.waait = { kracht: 3, klok: null, sinds: 0, nieuw: false }; this.bomen = null;
    this.nat = { mm: 0, stenen: 0, plassen: 0, nieuw: false, droog: 0, soorten: [], bronnen: [] };
    this.voet = { fase: 0.6, was: null, lucht: false, val: 0, stil: 1, maat: 1, toeval: 1 };
  }
  /** Wat er in het station klinkt. geluiden: uit geluid.toml. bomen: per groep [x, y, z, breed, m2 kroon]. stoffen: de namen bij de nummers van ruimte.js. */
  vul({ geluiden = {}, bomen = [], stoffen = [] }) {
    this.stoffen = stoffen;
    for (const [naam, { klank, plekken = [], stromen = [], samen = 1, slaat, bomen: b, hoogstens = 4, eigen, db, vloeren, anders, tempo, wisselt = 0, valt, ...rest }] of Object.entries(geluiden)) {
      for (const [x, z, hard] of stromen) this.bron({ klank, db: hard, p: [x * 300, 30, z * 300], stroom: true, ...rest });
      for (const p of plekken) for (let k = 0; k < samen; k++) { const q = this.bron({ klank, db, p: k ? [p[0] + 0.8 * Math.sin(k * 2.4), p[1] + 0.1 * k, p[2] + 0.8 * Math.cos(k * 2.4)] : p, naam, ...rest }); if (slaat) this.slaan.push([slaat, q]); }
      if (b) this.bomen = { groepen: bomen.map(([x, y, z, breed, kroon]) => ({ p: [x, y, z], breed, db: db + 10 * Math.log10(kroon) })), hoogstens, klank, rest, plek: null };
      if (eigen) this.bron({ klank, db, p: [0, 0, 0], eigen: true, ...rest });
      if (vloeren) this.stappen = { db, vloeren, anders, tempo, wisselt };
      if (valt) this.nat.soorten.push({ klank, db, valt, ...rest });
    }
  }
  /** Een geluid erbij. klank: een soort uit klank.js; db: dB(A) op 1 m; p: waar; stroom: p is geen plek maar een richting, of zie rondom in ruimte.js. De rest gaat naar die soort. */
  bron({ stroom = false, naam, ...b }) {
    const nr = ++this.nr, heel = { nr, zaad: nr, ...b };
    this.bronnen.set(nr, heel); this.motor.push({ bron: heel });
    if (!b.eigen) this.ruimte.set(nr, [nr, b.p, stroom]);
    return {
      nr, naam,
      zet: (p) => { if (!this.bronnen.has(nr)) return; heel.p = p; this.motor.push({ plek: [[nr, p]] }); this.ruimte.set(nr, [nr, p, stroom]); },
      slag: (wat) => this.motor.push({ slag: [nr, wat] }),
      weg: () => { if (this.bronnen.delete(nr)) { this.motor.push({ weg: nr }); this.ruimte.delete(nr); this.weg.push(nr); } },
    };
  }
  /** Alles wat een nieuwe motor moet weten. */
  begin() { this.motor = []; this.oor = null; Object.assign(this.waait, { sinds: 0, nieuw: false }); return [{ leeg: true, wind: this.waait.kracht, klok: this.waait.klok, regen: this.bui() }, ...[...this.bronnen.values()].map((bron) => ({ bron }))]; }
  /** kracht: m/s, op 10 m hoogte. klok: de tijd (s) waarop de bomen in beeld buigen, of niets als ze stilstaan. Mag elk beeld: de motor heeft een eigen klok en
   *  krijgt alleen bericht als er iets verandert, en om de 5 s om gelijk te blijven lopen. */
  wind(kracht, klok = null) {
    const W = this.waait, loopt = klok !== null && W.klok !== null;
    if (Math.abs(kracht - W.kracht) < 0.05 && (loopt ? Math.abs(klok - W.klok) < 0.1 && W.sinds < 5 : klok === W.klok)) return;
    Object.assign(W, { kracht, klok, sinds: 0, nieuw: true });
  }
  /** mm: regen per uur. stenen, plassen: hoe nat de straat is en hoe vol de plassen staan, van 0 tot 1. Mag ook elk beeld. */
  regen(mm, stenen = 0, plassen = 0) {
    const N = this.nat, nu = mm < 0.02 ? 0 : mm; N.stenen = stenen; N.plassen = plassen;
    if (nu === N.mm || (nu && N.mm && Math.abs(nu - N.mm) < 0.03 * N.mm)) return;
    N.mm = nu; N.nieuw = true;
  }
  /** Voor de motor: hoe hard het regent, en hoe luid dat is op een leeg plein en onder een dun dak. */
  bui() { const { mm, soorten: s } = this.nat; return s.length ? { mm, db: ['grond', 'dak'].map((w) => s.find((g) => g.valt === w)?.db ?? 0) } : undefined; }
  /** Regen heeft bronnen die er alleen zijn als het regent, en nog twee minuten erna: zo lang druipt het. */
  regent(dt) {
    const N = this.nat;
    if (N.nieuw) {
      N.nieuw = false; N.droog = 0; this.motor.push({ regen: this.bui() });
      if (N.mm && !N.bronnen.length) for (const { valt, ...g } of N.soorten) for (let k = 0; k < (valt === 'grond' ? 4 : 2); k++) N.bronnen.push(this.bron({ ...g, p: [k, 0, 0], stroom: valt, breed: 2 }));
    }
    if (!N.mm && N.bronnen.length && (N.droog += dt) > 120) { for (const b of N.bronnen) b.weg(); N.bronnen = []; }
  }
  /** De stationsklok staat op een nieuwe minuut. m: minuten sinds 12 uur, van 0 tot 719. */
  minuut(m) { for (const [wanneer, q] of this.slaan) if (wanneer === 'minuut') q.slag(); else if (m % 60 === 0) q.slag(m / 60 || 12); }

  /** Elk beeld. oog: waar je bent; loopt: je voeten zijn aan de grond of in een sprong (en je vliegt niet); lucht: je springt. */
  stap(dt, { oog, yaw, pitch, loopt = false, lucht = false }) {
    const o = this.oor, was = o?.oog, W = this.waait;
    if (W.nieuw) { W.nieuw = false; this.motor.push({ wind: W.kracht, klok: W.klok }); }
    W.sinds += dt; if (W.klok !== null) W.klok += dt;
    this.regent(dt);
    if (!o || Math.abs(yaw - o.yaw) + Math.abs(pitch - o.pitch) > 5e-4 || Math.hypot(oog[0] - was[0], oog[1] - was[1], oog[2] - was[2]) > 1e-3) { this.oor = { oog: [...oog], yaw, pitch }; this.motor.push({ oor: this.oor.oog, yaw, pitch }); }
    if (dt > 0) this.lopen(dt, oog, loopt, lucht);
    this.kiesBomen(oog);
  }

  // ---- je voeten
  /** Wat ligt er onder je? [soort vloer in klank.js, dB(A) op 1 m]. Null als je te hoog boven de grond bent. */
  onder(oog) { const v = this.vloer, s = this.stappen; return !s || !v || oog[1] - v.y > 2.3 ? null : s.vloeren[this.stoffen[v.stof]] || s.anders; }
  zetNeer(oog, hard, wat = 'stap', duur) { const v = this.onder(oog), { stenen, plassen } = this.vloer?.open ? this.nat : {}; if (v && hard > 0.05) this.motor.push({ stap: { vloer: v[0], hard, wat, duur, db: v[1] - this.stappen.db, nat: stenen, plas: plassen } }); }
  lopen(dt, oog, loopt, lucht) {
    const V = this.voet, was = V.was; V.was = [...oog];
    if (!was || !loopt || !this.stappen) { V.fase = 0.6; V.stil = 1; V.lucht = false; return; }
    const v = Math.hypot(oog[0] - was[0], oog[2] - was[2]) / dt, T = this.stappen.tempo;
    if (lucht) { if (!V.lucht) this.zetNeer(oog, klem(0.5 + v / 8, 0.5, 1.2), 'af'); V.lucht = true; V.val = Math.max(0.6 * V.val, (was[1] - oog[1]) / dt); return; }
    if (V.lucht) { V.lucht = false; this.zetNeer(oog, klem(0.45 + V.val / 5, 0.5, 1.6), 'land'); V.val = 0; V.fase = 0; V.stil = 0; return; }
    V.stil += dt;
    if (v < 0.3) { if (V.stil < 0.8 && V.stil > 0.25) this.zetNeer(oog, 0.4); V.stil = 1; V.fase = 0.6; return; }          // je andere voet komt erbij
    if (v > 40) return;
    const s = v / SNEL, i = Math.max(1, T.findIndex(([x]) => x >= s)), [a, b] = s >= T.at(-1)[0] ? [T.at(-1), T.at(-1)] : [T[i - 1], T[i]], deel = b[0] > a[0] ? klem((s - a[0]) / (b[0] - a[0]), 0, 1) : 0;
    const tempo = a[1] + (b[1] - a[1]) * deel; V.fase += dt * V.maat * tempo;
    if (V.fase >= 1) {
      const toeval = () => (V.toeval = (V.toeval * 16807) % 2147483647) / 2147483647;
      V.maat = 1 + 2.45 * this.stappen.wisselt * (toeval() + toeval() - 1);          // de ene stap duurt iets langer dan de andere
      V.fase %= 1; V.stil = 0; this.zetNeer(oog, klem(0.2 + 0.25 * v, 0.35, 1.7) * klem((HARDSTE[1] - v) / (HARDSTE[1] - HARDSTE[0]), 0, 1), 'stap', 1 / tempo);
    }
  }

  // ---- de bomen
  /** De bomen die je het luidst hoort. Een boom die al ruist blijft tot een andere duidelijk luider is. */
  kiesBomen(oog) {
    const B = this.bomen;
    if (!B || (B.plek && Math.hypot(oog[0] - B.plek[0], oog[1] - B.plek[1], oog[2] - B.plek[2]) < 3)) return;
    B.plek = [...oog];
    const rij = B.groepen.map((g) => [g.db - 20 * Math.log10(Math.max(2, Math.hypot(...g.p.map((x, k) => x - oog[k])))) + (g.bron ? 2 : 0), g]).sort((a, b) => b[0] - a[0]);
    rij.forEach(([, g], i) => { if (i < B.hoogstens) g.bron ||= this.bron({ klank: B.klank, db: g.db, p: g.p, breed: g.breed, ...B.rest }); else if (g.bron) { g.bron.weg(); g.bron = null; } });
  }
}

// ---------------------------------------------------------------- in de browser
/** Duurt iets te lang (s), dan telt het als mislukt. Valt de verbinding stil, dan zegt een telefoon dat namelijk niet uit zichzelf. */
const opTijd = (werk, s) => { let klok; return Promise.race([werk, new Promise((_, mis) => { klok = setTimeout(() => mis(new Error('duurt te lang')), s * 1000); })]).finally(() => clearTimeout(klok)); };

/** Zet het geluid aan en uit, en houdt het in leven. Een browser laat pas geluid toe na een tik of een toets, en een telefoon kan het elk moment afnemen: een
 *  gesprek, een vergrendeld scherm, een koptelefoon die eraf gaat. Bij elke tik daarna komt het terug, zo nodig met een nieuwe motor. */
export class Geluid {
  /** haal: het ophalen van pagina.js. onthoud: bewaart de keuze. knop: de knop in beeld. zuinig: de bezoeker let op zijn data, dus niet uit zichzelf ophalen. */
  constructor({ haal, onthoud, knop, zuinig = false }) {
    Object.assign(this, { haal, onthoud, knop, kan: false });                         // kan: er is geluid bij dit model, en de browser kan het laten horen
    this.wil = (onthoud.lees('volledig-geluid') ?? (zuinig ? 'uit' : 'aan')) === 'aan';
    this.regie = new Regie(); this.klaar = this.mag = this.loopt = false;            // klaar: de tabellen zijn er. mag: de film is voorbij, het model is in beeld. loopt: zie stap
    this.ctx = this.poort = this.werker = this.belofte = null; this.keer = this.sprongNr = 0; this.mis = this.stopt = false;          // mis: het ophalen ging fout. stopt: de browser is hem net aan het stilzetten
    this.vraag = { t: -1e9, oog: null, bezig: false, sprong: false, dozen: null }; this.hart = { t: 0, was: -1, stil: false, stuk: false, sinds: 0 }; this.meting = { ms: 0, meest: 0, nagalm: null, bronnen: 0 };
  }
  /** Er is geluid bij dit model: zet de knop in beeld. merk: de versie van dat geluid. */
  open(merk) {
    const { knop } = this; this.merk = merk;
    if (!(globalThis.AudioContext && globalThis.AudioWorkletNode && globalThis.Worker && globalThis.DecompressionStream)) return;
    this.kan = true; knop.hidden = false; knop.addEventListener('click', () => this.wissel());
    // Een veeg telt pas bij het loslaten als tik, en ook dan niet altijd: daarom bij elke tik opnieuw, tot het lukt.
    // Niet bij M: die zet het geluid zelf aan of uit, en zou het anders meteen weer uitzetten
    for (const soort of ['pointerup', 'touchend', 'click', 'keydown']) addEventListener(soort, (e) => { if (!knop.contains(e.target) && e.key?.toLowerCase() !== 'm') this.wek(true); }, { capture: true, passive: true });
    document.addEventListener('visibilitychange', () => { if (document.hidden) this.slaap(); else this.wek(); });
    this.toon();
  }
  /** De browser laat geluid toe: je hoort het, of het komt eraan. */
  get gaat() { return this.wil && this.ctx?.state === 'running' && !this.hart.stil; }
  get klinkt() { return this.gaat && this.klaar && !!this.poort; }
  /** Een druk op de knop. Ook tijdens het ophalen kun je het zo uitzetten. */
  wissel() { this.zet(!this.gaat); }
  /** Aan of uit, door de bezoeker. */
  zet(aan) {
    if (!this.kan) return;
    this.wil = aan; this.onthoud.zet('volledig-geluid', aan ? 'aan' : 'uit');
    if (aan) this.wek(true); else this.slaap();
    this.toon();
  }
  /** Eerst zacht weg en dan pas stilzetten, anders hoor je een tik. */
  slaap() {
    this.volume(0.05); clearTimeout(this.slaapt);
    this.slaapt = setTimeout(() => {
      const c = this.ctx; if (!c || (this.wil && !document.hidden)) return;
      this.stopt = true; this.loopt = false;                                          // wil de bezoeker intussen toch weer geluid, dan begint dat pas als dit klaar is
      opTijd(c.suspend(), 1).catch(() => {}).then(() => { if (c === this.ctx) { this.stopt = false; this.wek(); } });
    }, 400);
  }
  /** De kijker is gestopt, of er ging iets mis: geen geluid meer, en geen knop. De keuze van de bezoeker blijft bewaard. */
  stop(e) {
    if (e) console.error('geluid:', e);
    this.kan = this.wil = this.loopt = false; this.keer++; this.knop.hidden = true; this.ctx?.close().catch(() => {}); this.werker?.terminate(); this.ctx = this.poort = null; this.toon();
  }
  /** mag: het model is in beeld, en niet de film. */
  begin(mag) { if (this.mag === mag) return; this.mag = mag; if (mag && this.kan && this.wil) this.laad(); this.volume(mag ? 1.2 : 0.3); }
  volume(traag, meer = {}) { this.poort?.postMessage({ volume: this.wil && this.mag && !document.hidden ? 1 : 0, in: traag, ...meer }); }
  /** De knop: aan, uit, of wacht. Bij wacht wil de bezoeker geluid, maar moet hij van de browser eerst ergens tikken. */
  toon() {
    const stand = !this.wil ? 'uit' : this.klinkt ? 'aan' : 'wacht', { knop } = this;
    knop.title = this.gaat ? 'Geluid uit (M)' : 'Geluid aan (M)';
    if (knop.dataset.stand === stand) return;
    knop.dataset.stand = stand; knop.setAttribute('aria-pressed', String(stand === 'aan'));
  }

  /** De tabellen van het station, en de werker die ermee rekent. */
  laad() {
    return (this.belofte ??= Promise.all(['klank', 'galm'].map((n) => this.haal(`data/${n}.bin`, { rustig: true, vers: this.mis, merk: this.merk }))).then(([klank, galm]) => opTijd(new Promise((ok, mis) => {
      const w = (this.werker = new Worker('ruimte.js', { type: 'module' }));
      w.onerror = (e) => mis(new Error(e.message || 'de werker start niet'));
      w.onmessage = ({ data }) => { if (data.fout) mis(new Error(data.fout)); else if (!data.klaar) this.antwoord(data); else { this.regie.vul(data); this.klaar = true; this.mis = false; this.toon(); ok(); } };
      w.postMessage({ klank, galm }, [klank, galm]);
    }), 30)).catch((e) => { console.warn('geluid:', e.message); this.mis = true; this.werker?.terminate(); this.werker = this.belofte = null; }));
  }
  /** Laat het geluid (weer) lopen. tik: dit gebeurt in een tik of toets, en alleen dan mag er iets beginnen. */
  wek(tik = false) {
    const { ctx: c, hart: H } = this, nu = performance.now(), aan = c?.state === 'running' && !this.stopt;
    if (!this.wil || document.hidden) return;
    if (tik && this.mag) this.laad();
    if (tik && (!c || c.state === 'closed' || H.stil || (!aan && H.sinds && nu - H.sinds > 1500))) { this.maak(); return; }          // anderhalve tel na een tik nog niets: een nieuwe
    if (!c) return;
    if (this.loopt) this.volume(0.3);                                                 // hij was nog niet stil: gewoon weer harder
    if (tik && !aan) H.sinds ||= nu;
    if (!this.stopt) c.resume().catch(() => {});
  }
  /** Een nieuwe motor. */
  async maak() {
    const keer = ++this.keer;
    this.ctx?.close().catch(() => {}); this.poort = null; this.stopt = false; this.hart = { t: 0, was: -1, stil: false, stuk: false, sinds: performance.now() };
    try {
      if (navigator.audioSession) navigator.audioSession.type = 'ambient';            // iPhone: naast je eigen muziek, en stil als het knopje aan de zijkant op stil staat
      let ctx; try { ctx = new AudioContext({ latencyHint: 'balanced', sampleRate: 48000 }); } catch { ctx = new AudioContext(); }
      this.ctx = ctx; ctx.onstatechange = () => {
        if (ctx !== this.ctx) return;
        // onderbroken: straks begint de motor stil, en krijgt hij alles opnieuw (zie koppel). Vroeg niemand daarom, dan gaat het vanzelf weer aan
        if (ctx.state !== 'running') { this.loopt = false; this.volume(0.1, { volume: 0, van: 0 }); if (ctx.state === 'suspended') setTimeout(() => this.wek(), 300); }
        this.toon();
      };
      ctx.resume().catch(() => {});
      await opTijd(ctx.audioWorklet.addModule('klank.js'), 15);
      if (keer !== this.keer) return;
      const knoop = new AudioWorkletNode(ctx, 'klank', { numberOfInputs: 0, outputChannelCount: [2] });
      knoop.onprocessorerror = () => { console.warn('geluid: de motor stopte'); this.hart.stil = this.hart.stuk = true; this.toon(); };
      knoop.connect(ctx.destination); this.poort = knoop.port;
    } catch (e) {                                                                     // bij de volgende tik nog een keer
      console.warn('geluid:', e.message);
      if (keer === this.keer) { this.ctx?.close().catch(() => {}); this.ctx = null; }
    }
    this.toon();
  }
  /** Begin, of begin opnieuw: de motor krijgt alles in een keer, en komt zacht op. De eerste keer rustig, daarna vlot. */
  koppel(nu) {
    this.poort.postMessage(this.regie.begin()); this.volume(this.vraag.oog ? 0.3 : 1.2, { van: 0 }); this.sprong();
    Object.assign(this.hart, { t: nu, was: this.ctx.currentTime, stil: false, sinds: 0 }); this.toon();
  }

  /** Je bent ergens anders neergezet. */
  sprong() { this.sprongNr++; this.vraag.sprong = true; }
  /** Een geluid erbij, dat kan bewegen: zie Regie.bron. */
  bron(b) { return this.regie.bron(b); }
  /** Dozen die geluid tegenhouden en kunnen bewegen, zoals een deur of een wagon: zie zetDozen in ruimte.js. */
  dozen(d) { this.vraag.dozen = d; }
  /** De wind van dit moment, en de klok van de bomen in beeld: zie Regie.wind. */
  wind(kracht, klok) { this.regie.wind(kracht, klok); }
  /** De regen van dit moment, en hoe nat het is: zie Regie.regen. */
  regen(mm, stenen, plassen) { this.regie.regen(mm, stenen, plassen); }
  minuut(m) { this.regie.minuut(m); }

  /** Elk beeld. loper: uit lopen.js. */
  stap(dt, nu, loper) {
    const { regie: R, vraag: V, hart: H, ctx: c, poort } = this, oog = loper.oog, vlucht = loper.vlucht, was = this.loopt;
    this.loopt = this.klaar && !!poort && c.state === 'running' && !this.stopt && !H.stuk;
    if (!this.loopt) { R.motor.length = 0; return; }                               // bewaar niets: na een onderbreking krijgt de motor toch alles opnieuw
    if (!was) this.koppel(nu);
    if (V.sprong) poort.postMessage({ oor: oog, yaw: loper.yaw, pitch: loper.pitch, sprong: true });
    R.stap(V.sprong ? 0 : dt, { oog, yaw: loper.yaw, pitch: loper.pitch, loopt: (!vlucht || vlucht.lopen) && !loper.klim, lucht: loper.lucht });
    if (R.motor.length) { poort.postMessage(R.motor); R.motor = []; }
    const anders = R.ruimte.size || R.weg.length || V.dozen || !V.oog || Math.hypot(oog[0] - V.oog[0], oog[1] - V.oog[1], oog[2] - V.oog[2]) > VER;
    if (V.sprong || (anders && nu - V.t > (V.bezig ? 2000 : VAAK))) {
      this.werker.postMessage({ oor: oog, bronnen: [...R.ruimte.values()], weg: R.weg, dozen: V.dozen, sprong: V.sprong ? this.sprongNr : 0 });
      R.ruimte.clear(); R.weg = []; Object.assign(V, { t: nu, oog, bezig: true, sprong: false, dozen: null });
    }
    // Zegt de browser dat het geluid loopt terwijl zijn klok stilstaat, dan is het vastgelopen. De volgende tik maakt een nieuwe motor
    if (nu - H.t > 1500) { const stil = c.state === 'running' && c.currentTime === H.was; H.t = nu; H.was = c.currentTime; if (stil !== H.stil) { H.stil = stil; this.toon(); } }
  }
  antwoord({ ruimte, sprong, ms }) {
    const M = this.meting;
    this.vraag.bezig = false;
    if (sprong && sprong !== this.sprongNr) return;                // intussen alweer ergens anders neergezet
    this.regie.vloer = ruimte.vloer; this.poort?.postMessage({ ruimte: { ...ruimte, sprong: !!sprong } });
    M.ms = ms; M.meest = Math.max(M.meest, ms); M.nagalm = ruimte.nagalm; M.bronnen = ruimte.wegen.length;
  }
}
