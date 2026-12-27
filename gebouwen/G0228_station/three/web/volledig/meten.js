// Meten op een echt toestel, met één knop: hoe vloeiend gaat het, hoeveel werk past er nog bij, en wat gebeurt er als het toestel warm wordt?
//   1. een vast rondje langs plein, hal en perron, waarin de regelaar de scherpte kiest
//   2. steeds dezelfde vlucht met vaste scherpte en telkens meer extra werk voor de videokaart, tot het beeld inzakt
//   3. doorvliegen tot tien minuten na het begin, en dan 1 en 2 nog eens
// De uitslag is gewone tekst om te kopiëren. Er gaat niets naar een server. Valt de pagina onderweg weg, dan staat dat in de volgende uitslag.
const RONDJE = [['Van boven', 'Plein', 'Onder de luifel', 'De hal', 'Loketten', 'Voorwand'], ['Naar de tunnel', 'Onder de kap', 'Perron']];
const PROEF = ['Van boven', 'Plein'], STAPPEN = [1, 2, 3, 4, 6, 8, 11, 15], WARM = 600000, SPOOR = 'volledig-meting';
const gem = (a) => a.reduce((x, y) => x + y, 0) / (a.length || 1), getal = (x, d = 0) => x.toLocaleString('nl-NL', { minimumFractionDigits: d, maximumFractionDigits: d });

/** Uit de duur van elk beeld (ms): beelden per seconde, gemiddeld en in de traagste 5%. */
export function vaart(t) {
  const r = [...t].sort((x, y) => x - y);
  return { fps: t.length ? 1000 / gem(t) : 0, traagste5: t.length ? 1000 / gem(r.slice(Math.min(r.length - 1, Math.floor(r.length * 0.95)))) : 0, beelden: t.length };
}
/** Zakt het beeld merkbaar in? 8% minder beelden, of een traagste 5% die een kwart lager ligt dan zonder extra werk. */
export const zaktIn = (nu, zonder) => nu.fps < zonder.fps * 0.92 || nu.traagste5 < zonder.traagste5 * 0.75;

/** De beste vaart uit een rij stappen: daar vergelijk je mee. De eerste stap alleen kan net verstoord zijn, en dan ligt de lat te laag. */
export const beste = (rij) => ({ fps: Math.max(...rij.map((x) => x.fps)), traagste5: Math.max(...rij.map((x) => x.traagste5)) });

/** Extra werk voor de videokaart, in ms. De eenheid wordt op het toestel zelf geijkt, want niet elke browser geeft tijden van de videokaart. */
class Last {
  constructor(device) {
    this.device = device; this.perMs = 0; this.ms = 0;
    const code = `@group(0) @binding(0) var<uniform> n: vec4u; @group(0) @binding(1) var<storage, read_write> uit: array<f32>;
      @compute @workgroup_size(64) fn cs(@builtin(global_invocation_id) g: vec3u) { var x = f32(g.x) * 0.001 + 0.1; for (var i = 0u; i < n.x; i++) { x = fract(sin(x * 12.9898 + f32(i)) * 43758.5453); } uit[g.x] = x; }`;
    this.gang = device.createComputePipeline({ layout: 'auto', compute: { module: device.createShaderModule({ code }), entryPoint: 'cs' } });
    this.maat = device.createBuffer({ size: 16, usage: GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST });
    this.uit = device.createBuffer({ size: 16384 * 4, usage: GPUBufferUsage.STORAGE });
    this.groep = device.createBindGroup({ layout: this.gang.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: this.maat } }, { binding: 1, resource: { buffer: this.uit } }] });
  }
  stuur(n) {
    this.device.queue.writeBuffer(this.maat, 0, Uint32Array.of(n, 0, 0, 0));
    const enc = this.device.createCommandEncoder(), c = enc.beginComputePass();
    c.setPipeline(this.gang); c.setBindGroup(0, this.groep); c.dispatchWorkgroups(256); c.end();
    this.device.queue.submit([enc.finish()]);
  }
  /** Hoeveel is één milliseconde? Het verschil tussen veel en half zoveel werk: zo telt de vaste tijd van opsturen en terugmelden niet mee. */
  async ijk() {
    const duur = async (n) => { let best = Infinity; for (let i = 0; i < 6; i++) { const t = performance.now(); this.stuur(n); await this.device.queue.onSubmittedWorkDone(); best = Math.min(best, performance.now() - t); } return best; };
    let n = 64;
    while (n < 2 ** 22 && await duur(n) < 40) n *= 2;
    const verschil = await duur(n) - await duur(n / 2);
    this.perMs = verschil > 5 ? n / 2 / verschil : 0;
    return this.perMs;
  }
  beeld() { if (this.ms && this.perMs) this.stuur(Math.max(1, Math.round(this.ms * this.perMs))); }
  weg() { this.maat.destroy(); this.uit.destroy(); }
}

/** k: wat de pagina geeft. motor, loper, S en KEUZE zijn die van de kijker; bij(naam) geeft een standpunt, spring en ga brengen je erheen, laadt() zegt
 *  of er nog iets onderweg is, geheugen() telt de bytes op de videokaart, toestel() geeft regels over het toestel, onthoud bewaart in de browser.
 *  weer(tempo) zet het levende weer aan (0: de zon staat stil, 60: hij loopt zestig keer zo snel) of met null uit; er niet als deze site geen weer heeft. */
export class Meting {
  constructor(k) { this.k = k; this.neemt = null; this.wacht = false; this.bezig = false; this.last = null; this.stop = false; }
  /** Wordt voor elk getekend beeld aangeroepen; ms: hoe lang het vorige duurde. */
  beeld(ms) {
    this.last?.beeld();
    const n = this.neemt, { motor } = this.k;
    if (!n || ms >= 1000) return;
    n.t.push(ms); n.maat.push(motor.inMaat[0] / motor.uit[0]); n.drie = Math.max(n.drie, motor.meting.driehoeken);
    if (motor.meting.gpu) n.gpu.push(motor.meting.gpu);
  }
  pauze(ms) { return new Promise((ok, nee) => setTimeout(() => (this.stop ? nee(new Error('gestopt')) : ok()), ms)); }
  /** Tot alles er is wat hier in beeld hoort, maar niet eeuwig: is het geheugen vol, dan blijft er iets ontbreken. */
  async totGeladen(hoogstens = 15000) { const t = performance.now(); let rustig = 0; while (rustig < 4 && performance.now() - t < hoogstens) { rustig = this.k.laadt() ? 0 : rustig + 1; await this.pauze(250); } }
  async vlieg(namen, n) {
    const { k } = this;
    k.spring(k.bij(namen[0]));
    await this.pauze(1500);
    this.neemt = n;
    for (const naam of namen.slice(1)) { k.ga(k.bij(naam)); while (k.loper.vlucht) await this.pauze(60); }
    this.neemt = null;
  }
  static vers() { return { t: [], gpu: [], maat: [], drie: 0 }; }
  uitkomst(n) { return { ...vaart(n.t), gpu: gem(n.gpu), schaal: gem(n.maat), driehoeken: n.drie, geheugen: this.k.geheugen() }; }
  /** Het vaste rondje van een halve minuut. */
  async rondje() {
    const n = Meting.vers();
    try { for (const stuk of RONDJE) await this.vlieg(stuk, n); } finally { this.neemt = null; }
    return this.uitkomst(n);
  }
  /** Dezelfde vlucht met steeds meer werk. Geeft per stap de vaart, en de laatste stap die nog goed ging. */
  async stappen(schaal, meld = () => {}) {
    const { S, KEUZE } = this.k, vast = S.vast, last = (this.last ??= new Last(this.k.motor.device)), rij = [];
    const doe = async (ms) => { const n = Meting.vers(); last.ms = ms; await this.vlieg(PROEF, n); last.ms = 0; return { ms, ...this.uitkomst(n) }; };
    try {
      if (!last.perMs) { this.wacht = true; await this.pauze(300); await last.ijk(); this.wacht = false; }
      if (!last.perMs) return { rij, past: null, waarom: 'het extra werk was hier niet te ijken' };
      S.vast = Math.max(KEUZE.laagst, Math.round(schaal * 20) / 20);
      meld('zonder extra werk');
      const zonder = await doe(0); rij.push(zonder);
      let past = 0, grens = false;
      for (const ms of STAPPEN) {
        meld(`${ms} ms extra per beeld`);
        let r = await doe(ms);
        for (let i = 0; i < 2 && zaktIn(r, beste([...rij, r])); i++) r = await doe(ms);   // een hapering is nog geen grens: pas als het drie keer inzakt
        rij.push(r);
        if (zaktIn(r, beste(rij))) { grens = true; break; }
        past = ms;
      }
      meld('nog eens zonder extra werk');
      const na = await doe(0);
      return { rij, past, grens, schaal: S.vast, na, onrustig: [zonder, na].some((x) => zaktIn(x, beste([...rij, na]))) };
    } finally { last.ms = 0; this.wacht = false; S.vast = vast; }
  }

  /** De hele meting. toon({ fase, tekst, klaar }) werkt de kaart bij. */
  async alles(toon, { warm = WARM } = {}) {
    const { k } = this, u = { begin: new Date(), weg: 0, wegMs: 0 }, t0 = performance.now(), blur = k.S.blur;
    let sinds = 0, slot = null, fase = '';
    const stap = (f) => { fase = f; bewaar(); toon({ fase: f, tekst: tekst(u, k), klaar: false }); }, bewaar = (af = '') => k.onthoud.zet(SPOOR, { fase, af, s: Math.round((performance.now() - t0) / 1000), wanneer: Date.now() });
    const wakker = async () => { try { slot = await navigator.wakeLock?.request('screen'); } catch { /* dan gaat het scherm misschien uit */ } };
    const zicht = () => { if (document.hidden) { sinds = performance.now(); u.weg++; } else { u.wegMs += performance.now() - sinds; wakker(); } }, dicht = () => bewaar('gesloten');
    this.bezig = true; this.stop = false;
    u.vorige = k.onthoud.lees(SPOOR);
    document.addEventListener('visibilitychange', zicht); addEventListener('pagehide', dicht);
    const teller = setInterval(() => bewaar(), 2000);
    try {
      await wakker(); await k.weer?.(null);
      k.S.blur = 0;                                                                   // voor iedereen gelijk
      stap('Alles ophalen'); for (const n of new Set([...RONDJE.flat(), ...PROEF])) { k.spring(k.bij(n)); await this.totGeladen(); }
      stap('Rondje langs plein, hal en perron'); u.koud = await this.rondje();
      if (k.weer) {            // uit, aan, aan met een snelle zon, en weer uit: scheelt de laatste van de eerste, dan ligt het verschil niet aan het weer
        const met = async (tempo, f) => { stap(f); await k.weer(tempo); await this.pauze(1500); return this.rondje(); };
        u.weer = await met(0, 'Rondje met levend weer'); u.weerLoopt = await met(60, 'Rondje met een snelle zon'); u.nogeens = await met(null, 'Nog eens zonder weer');
      }
      stap('Steeds meer werk'); u.ruimte = await this.stappen(u.koud.schaal, (m) => stap(`Steeds meer werk: ${m}`));
      if (k.weer) { await k.weer(0); u.ruimteWeer = await this.stappen(u.koud.schaal, (m) => stap(`Met weer, steeds meer werk: ${m}`)); }
      while (performance.now() - t0 < warm) { stap(`Warm worden: nog ${Math.max(1, Math.ceil((warm - (performance.now() - t0)) / 60000))} min. Je kunt de uitslag al kopiëren`); await this.rondje(); }
      if (k.weer) { stap('Rondje met weer, warm'); u.weerWarm = await this.rondje(); await k.weer(null); }
      stap('Hetzelfde rondje, warm'); u.warm = await this.rondje();
      stap('Steeds meer werk, warm'); u.ruimteWarm = await this.stappen(u.koud.schaal, (m) => stap(`Warm, steeds meer werk: ${m}`));
      if (k.weer) { await k.weer(0); u.ruimteWeerWarm = await this.stappen(u.koud.schaal, (m) => stap(`Warm, met weer: ${m}`)); }
      u.klaar = true;
    } catch (e) { if (!this.stop) u.fout = e.message; } finally {
      clearInterval(teller); document.removeEventListener('visibilitychange', zicht); removeEventListener('pagehide', dicht);
      await k.weer?.().catch(() => {});                                                 // zoals het stond
      k.S.blur = blur; this.neemt = null; this.wacht = false; this.last?.weg(); this.last = null; this.bezig = false;
      u.duur = performance.now() - t0;
      bewaar(u.fout ? '' : 'af'); slot?.release?.().catch(() => {});
      toon({ fase: u.fout ? `Dat ging mis: ${u.fout}` : u.klaar ? 'Klaar' : 'Gestopt', tekst: tekst(u, k), klaar: true });
    }
    return u;
  }
}

/** Klonk er geluid tijdens de meting? Zonder dit zijn twee uitslagen niet eerlijk te vergelijken. */
export function geluidTijdens({ aan, alles }) { const d = alles ? aan / alles : 0; return d > 0.95 ? 'aan' : d < 0.02 ? 'uit' : `${Math.round(d * 100)}% van de tijd aan`; }
/** De uitslag als gewone tekst. */
export function tekst(u, k) {
  const r = [`Oud-Nijmegen, meting van ${u.begin.toLocaleString('nl-NL', { dateStyle: 'long', timeStyle: 'short' })}`];
  const rondje = (naam, x) => x && r.push(`${naam}: ${getal(x.fps)} beelden/s, traagste 5% ${getal(x.traagste5)}, scherpte ${getal(x.schaal * 100)}%, videokaart ${x.gpu ? `${getal(x.gpu, 1)} ms` : 'geeft deze browser niet'}, geheugen ${getal(x.geheugen / 1e6)} MB`);
  const ruimte = (naam, x) => {
    if (!x) return;
    if (x.past === null) return r.push(`${naam}: niet gemeten, ${x.waarom}`);
    r.push(`${naam}: ${x.grens ? `${x.past ? `${x.past} ms past nog, ` : ''}bij ${x.rij.at(-1).ms} ms zakt het beeld in` : `zakte ook bij ${x.past} ms niet in`} (vaste scherpte ${getal(x.schaal * 100)}%${x.onrustig ? '; onrustig: het haperde ook zonder extra werk' : ''})`);
    r.push(`  extra ms: beelden/s, traagste 5%   ${x.rij.map((s) => `${s.ms}: ${getal(s.fps)}, ${getal(s.traagste5)}`).join('   ')}   na afloop: ${getal(x.na.fps)}, ${getal(x.na.traagste5)}`);
  };
  rondje('Rondje', u.koud); rondje('Met weer', u.weer); rondje('Met weer, zon 60 keer zo snel', u.weerLoopt); rondje('Nog eens zonder weer', u.nogeens);
  ruimte('Extra werk', u.ruimte); ruimte('Extra werk, met weer', u.ruimteWeer);
  rondje('Rondje, warm', u.warm); rondje('Met weer, warm', u.weerWarm); ruimte('Extra werk, warm', u.ruimteWarm); ruimte('Extra werk, warm, met weer', u.ruimteWeerWarm);
  const v = u.vorige;
  if (v && !v.af) r.push(`LET OP: de vorige meting brak af na ${v.s} s, tijdens "${v.fase}" (${new Date(v.wanneer).toLocaleString('nl-NL', { dateStyle: 'short', timeStyle: 'short' })})`);
  if (u.weg) r.push(`${u.weg} keer naar iets anders gegaan, samen ${getal(u.wegMs / 1000)} s; de pagina leefde door`);
  if (u.fout) r.push(`Ging mis: ${u.fout}`);
  if (u.duur) r.push(`${u.klaar ? 'Helemaal gemeten' : 'Niet helemaal gemeten'}, ${getal(u.duur / 60000, 1)} min`);
  return [...r, ...k.toestel()].join('\n');
}
