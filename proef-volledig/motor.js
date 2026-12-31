// Tekent het station met WebGPU. Geen three.js: bij deze manier van tekenen (alles in een paar grote buffers, de videokaart
// stelt zelf de hoekenlijst samen) zou die alleen in de weg zitten.
//
// Een beeld bestaat uit deze stappen:
//   1. hoekenlijst maken voor de gekozen blokjes (compute)
//   2. hoogstens een schaduwkaart bijwerken; de andere blijven staan zolang je in de buurt bent
//   3. het beeld zelf, kleiner dan het scherm en elke keer een fractie verschoven
//   4. contactschaduw uit de diepte, dan stapelen met de vorige beelden tot een scherp beeld op ware grootte
//   5. kleurkromme van de renders, en naar het scherm
import { wachtMetSchaduw, middenEerder } from './spreiding.js?v=mybj6n21';
import { contactkaart, contactveld } from './contactkaart.js?v=mybj6n21';
import * as S from './shaders.js?v=mybj6n21';
import { zichtbaar } from './model.js?v=mybj6n21';
import { glasBlok, Rondkijk } from './rondkijk.js?v=mybj6n21';
import { oppervlak, lichtstand } from './reflecties.js?v=mybj6n21';
import { Waterpeil } from './waterpeil.js?v=mybj6n21';
import { Spiegel } from './spiegel.js?v=mybj6n21';
import { een, inprod, keer, keerPunt, kijk, omgekeerd, perspectief, uitprod, dekVan, NIETS } from './wiskunde.js?v=mybj6n21';

const halton = (i, g) => { let f = 1, r = 0; while (i > 0) { f /= g; r += f * (i % g); i = Math.floor(i / g); } return r; };
export const DICHTBIJ = 0.08;              // m: wat dichterbij is valt weg

const GEEN_WEER = Float32Array.from({ length: 92 }, (_, i) => ((i > 3 && i < 11) || i === 37 ? 1 : 0));      // vanaf weerZon in Beeld: alles zoals het gebakken is

export async function vraagApparaat() {
  const geen = (tekst) => Object.assign(new Error(tekst), { webgpu: true });
  if (!navigator.gpu) throw geen('Deze browser heeft geen WebGPU.');
  const adapter = await navigator.gpu.requestAdapter({ powerPreference: 'high-performance' });
  if (!adapter) throw geen('WebGPU staat uit of vindt geen videokaart.');
  const wil = ['texture-compression-astc', 'texture-compression-etc2', 'texture-compression-bc', 'timestamp-query', 'rg11b10ufloat-renderable'].filter((f) => adapter.features.has(f));
  const l = adapter.limits, grens = {};
  for (const [k, v] of Object.entries({ maxBufferSize: 512 * 2 ** 20, maxStorageBufferBindingSize: 512 * 2 ** 20 })) grens[k] = Math.min(v, l[k]);
  const device = await adapter.requestDevice({ requiredFeatures: wil, requiredLimits: grens });
  return { adapter, device };
}

export class Motor {
  constructor({ device, adapter }, canvas, keuze) {
    this.device = device; this.canvas = canvas; this.keuze = keuze;
    this.kan = new Set(device.features);
    this.kaart = [adapter.info?.vendor, adapter.info?.architecture, adapter.info?.description].filter(Boolean).join(' ');
    this.context = canvas.getContext('webgpu');
    this.schermFormaat = navigator.gpu.getPreferredCanvasFormat();
    this.context.configure({ device, format: this.schermFormaat, alphaMode: 'opaque' });
    // De omgevingskaarten kunnen compact blijven. Het hoofdbeeld bewaart in
    // alfa eerst het beschermde aandeel licht, daarna de contactschaduw.
    this.beeldFormaat = 'rgba16float';
    this.formaat = this.kan.has('rg11b10ufloat-renderable') ? 'rg11b10ufloat' : 'rgba16float';
    this.fouten = [];
    device.addEventListener?.('uncapturederror', (e) => { if (this.fouten.length < 20) { this.fouten.push(e.error.message); console.error('WebGPU:', e.error.message); } });
    const G = GPUBufferUsage;
    this.beeldData = new Float32Array(S.BEELD_MAAT);
    this.beeldBuf = this.buffer(S.BEELD_MAAT * 4, G.UNIFORM | G.COPY_DST);
    this.spiegelBuf = this.buffer(S.BEELD_MAAT * 4, G.UNIFORM | G.COPY_DST); this.spiegelData = new Float32Array(S.BEELD_MAAT);        // hetzelfde, voor het spiegelbeeld in de vloer
    this.rondBuf = this.buffer(S.BEELD_MAAT * 4, G.UNIFORM | G.COPY_DST); this.rondData = new Float32Array(S.BEELD_MAAT);        // en voor wat de ruiten spiegelen (rondkijk.js)
    this.stapelBuf = this.buffer(272, G.UNIFORM | G.COPY_DST);
    this.eindBuf = this.buffer(112, G.UNIFORM | G.COPY_DST);
    this.meetBuf = this.buffer((1 + 2 * S.PEIL[0] * S.PEIL[1]) * 4, G.STORAGE | G.COPY_SRC | G.COPY_DST);
    this.meetLees = Array.from({ length: 3 }, () => ({ b: this.buffer(this.meetBuf.size, G.MAP_READ | G.COPY_DST), vrij: true }));
    const f = { magFilter: 'linear', minFilter: 'linear', mipmapFilter: 'linear' };
    this.herhaal = device.createSampler({ ...f, addressModeU: 'repeat', addressModeV: 'repeat', maxAnisotropy: keuze.anisotropie });
    this.klem = device.createSampler({ ...f, maxAnisotropy: keuze.anisotropie });
    this.lin = device.createSampler(f);
    this.luchtKlem = device.createSampler({ ...f, addressModeU: 'repeat' });
    this.vergelijk = device.createSampler({ magFilter: 'linear', minFilter: 'linear', compare: 'less-equal' });
    this.nr = 0; this.tel = 0; this.wijzers = [een(), een()];
    this.vorig = null; this.lijstNieuw = true;
    this.kaskades = Array.from({ length: S.KASKADES }, () => ({ maat: 0, m: een(), vers: false, nr: -1 }));
    this.meting = { gpu: 0, delen: {} };
    this.leeg1 = this.effen([255, 255, 255, 255]);
    this.leegLm = this.effen([178, 178, 178, 255]);
    this.wolken = null; this.leegZon = this.effen([0, 255, 0, 255]);          // geen weerkaatst zonlicht, geen plas
    this.leegNr = this.effen([128, 128, 160, 255]);
    this.leegDiepte = device.createTexture({ size: [1, 1], format: 'depth32float', usage: GPUTextureUsage.TEXTURE_BINDING }).createView();
    this.leeg3 = device.createTexture({ size: [1, 1, 1], dimension: '3d', format: 'rgba8unorm', usage: GPUTextureUsage.TEXTURE_BINDING }).createView();
    this.schaduwTex = device.createTexture({ size: [S.SCHADUW, S.SCHADUW, S.KASKADES], format: 'depth16unorm', usage: GPUTextureUsage.RENDER_ATTACHMENT | GPUTextureUsage.TEXTURE_BINDING });
    this.schaduwLagen = this.kaskades.map((_, k) => this.schaduwTex.createView({ dimension: '2d', baseArrayLayer: k, arrayLayerCount: 1 }));
    // de glanstabel
    const d = S.dfgTabel(), half = new Uint16Array(d.length);
    d.forEach((x, i) => { half[i] = naarHalf(x); });
    this.dfg = device.createTexture({ size: [16, 16], format: 'rg16float', usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST });
    device.queue.writeTexture({ texture: this.dfg }, half, { bytesPerRow: 64 }, [16, 16]);
    if (this.kan.has('timestamp-query')) {
      this.vragen = device.createQuerySet({ type: 'timestamp', count: 14 });
      this.tijdBuf = this.buffer(112, G.QUERY_RESOLVE | G.COPY_SRC);
      this.tijdLees = Array.from({ length: 4 }, () => ({ b: this.buffer(112, G.MAP_READ | G.COPY_DST), vrij: true }));
    }
  }

  buffer(size, usage) { return this.device.createBuffer({ size: Math.ceil(size / 16) * 16, usage }); }
  /** Een van de twee koepels met wolken waar de zon doorheen schijnt. Zonder levend weer een wit punt. */
  wolk(i) { return this.wolken ? this.wolken[i].createView() : this.leegLm; }
  effen(rgba) {
    const t = this.device.createTexture({ size: [1, 1], format: 'rgba8unorm', usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST });
    this.device.queue.writeTexture({ texture: t }, new Uint8Array(rgba), { bytesPerRow: 4 }, [1, 1]);
    return t.createView();
  }

  // ---------------------------------------------------------------- opbouw: buffers, materialen en programma's
  /** Maakt ruimte voor de pagina's van het model. Weigert de videokaart zo'n groot stuk geheugen, dan een kleiner. Geeft terug hoeveel erin passen. */
  async maakRuimte(plekken, paginaBytes) {
    const { limits } = this.device;
    for (let n = Math.min(plekken, Math.floor(Math.min(limits.maxStorageBufferBindingSize, limits.maxBufferSize) / paginaBytes)); ; n = Math.floor(n * 0.6)) {
      this.device.pushErrorScope('out-of-memory');
      const b = this.buffer(n * paginaBytes, GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_DST), vol = await this.device.popErrorScope();
      if (!vol) { this.paginaBuf = b; return n; }
      b.destroy();
      if (n < 400) throw new Error('de videokaart heeft te weinig geheugen vrij');
    }
  }
  async zetModel(model, inhoud, voortgang) {
    const { device } = this, G = GPUBufferUsage, L = GPUShaderStage, nG = model.groepen.length;
    this.model = model; this.inhoud = inhoud; this.glasBlokken = new Map(); this.waterpeil = new Waterpeil();
    this.blokBuf = this.buffer(model.B * 32, G.STORAGE | G.COPY_DST);
    const MB = 20000, MS = 16000, MV = 8000;           // hoogstens zoveel blokjes in beeld, per schaduwkaart en in het spiegelbeeld van de vloer
    this.zichtBuf = this.buffer((MB + MS + MV) * 8, G.STORAGE | G.COPY_DST);
    // De wortels (blokjes zonder grover niveau) kunnen alleen wegvallen als ze klein zijn: de lijsten zijn minstens zo lang als die samen.
    const minst = Math.ceil(1.05 * model.wortels.reduce((s, i) => s + (model.nd[i] + 1) * 3, 0)), hoeken = Math.max(this.keuze.hoeken, minst), hoekenS = Math.max(this.keuze.hoekenSchaduw, minst);
    this.lijstBuf = this.buffer(hoeken * 4, G.STORAGE | G.INDEX);
    this.lijstSchaduw = this.buffer(hoekenS * 4, G.STORAGE | G.INDEX);
    const lijst = new Uint32Array((MB + MS + MV) * 2), hoekenV = Math.max(Math.round(hoeken * 0.3), minst); this.lijstVloer = this.buffer(hoekenV * 4, G.STORAGE | G.INDEX);
    this.keus = { beginB: 0, beginH: 0, maxH: hoeken, plekB: new Uint32Array(nG), plekH: new Uint32Array(nG), trek: [], lijst, MB };
    this.keusS = { beginB: MB, beginH: 0, maxH: hoekenS, plekB: new Uint32Array(nG), plekH: new Uint32Array(nG), trek: [], lijst, MB: MS };
    // Wat de ruiten spiegelen leent de lijst van de schaduw: dat wordt getekend voordat het beeld zelf aan de beurt is
    this.keusR = { ...this.keusS, plekB: new Uint32Array(nG), plekH: new Uint32Array(nG), trek: [], px: new Float32Array(model.G), goed: new Uint8Array(model.G) };
    this.keusV = { beginB: MB + MS, beginH: 0, maxH: hoekenV, plekB: new Uint32Array(nG), plekH: new Uint32Array(nG), trek: [], lijst, MB: MV };
    this.deel = [0, MB, MB + MS].map((begin) => { const b = this.buffer(16, G.UNIFORM | G.COPY_DST); device.queue.writeBuffer(b, 0, Uint32Array.of(begin, 0, 0, 0)); return b; });

    // per groep de vorm (raster van de punten) en het materiaal
    const vorm = new ArrayBuffer(nG * 32), vf = new Float32Array(vorm), vu = new Uint32Array(vorm), gd = new Float32Array(nG * 64);
    this.groepBuf = this.buffer(nG * 256, G.UNIFORM | G.COPY_DST);
    let wijzerNr = 0;
    this.wijzerInfo = [];
    this.stof = model.groepen.map((g, i) => {
      const info = inhoud.groepen[g.naam], m = inhoud.materialen[info.mat] || { kleur: [0.5, 0.5, 0.5], ruw: 0.6, metaal: 0 }, isGlas = info.soort === 'glas';
      vf.set(g.stap, i * 8); vu[i * 8 + 3] = g.woorden; vf.set(g.stapUv, i * 8 + 4);
      if (info.wijzer) { vu[i * 8 + 6] = ++wijzerNr; this.wijzerInfo.push(info.wijzer); }
      const o = i * 64, zet = (p, ...w) => gd.set(w, o + p);
      const profiel = oppervlak(info, m);
      const s = { naam: g.naam, info, m, zone: g.zone, glas: isGlas, profiel };
      zet(36, profiel.f0, profiel.nat ? 1 : 0);
      if (isGlas) {
        const { lood, kap, tweede, scherp, dikte, door, strooi, golf, ruw } = profiel;
        s.scherp = scherp;
        s.dikte = dikte;
        zet(12, golf, dikte ? 1 : 0);
        zet(0, ...(kap ? [0.62, 0.68, 0.66] : [0.8, 0.84, 0.82]), ruw);
        zet(4, door, 0, 0, strooi);
        zet(32, 1, 1, kap ? 0.385 : 0, tweede ? 1 : 0);
        s.kleur = g.uv && lood ? 'patroon_matglas.png' : null;
        s.soort = { glas: true, uv: g.uv };
      } else {
        const t = m.tegel, heel = t && m.metaal < 1 ? 1 / (1 - m.metaal) : 1;        // in een tegel zit van een metaal alleen het matte deel van de kleur
        zet(0, ...m.kleur.map((x) => x * heel), t?.ruw_gemiddeld ?? m.ruw ?? 0.6);
        zet(4, ...(m.gloed || [0, 0, 0]), m.metaal ?? 0);
        const l = info.licht;
        zet(32, 1 / (l.vuil ?? 1), heel, 0, { binnen_ijzer_vc: 1, buiten_gietijzer_vc: 2, buiten_wijzerplaat_vc: 2 }[g.naam] ?? 0);      // de wijzerplaten van de rozet, zie PLAAT in shaders.js
        if (l.nat) gd[o + 34] = 1 / inhoud.texturen[l.kaart][0];
        zet(8, l.laag, l.hoog - l.laag); zet(28, ...l.zonkleur, m.tint ?? 1);
        zet(12, ...(t?.maat_m || [1, 1]), ...(t?.stenen?.stenen || [S.GOLVEN[info.mat] || 0, 0]));
        if (t?.stenen) { const q = t.stenen; zet(16, q.lengte_m, q.rij_m, q.even_rijen ? 1 : 0, q.keper); zet(20, 2 * q.golf_m, 2 * q.rij_spreiding, 2 * q.lengte_spreiding, q.verband_spreiding); zet(24, 2 * q.scheef_m, q.golf_schaal, 0, 0); }
        if (!t) gd[o + 20] = { lamp: 1, wijzerplaat_wit: 2 }[info.mat] ?? 0;        // zie gloedNu in shaders.js
        gd[o + 26] = ['gras', 'noord_gras'].includes(info.mat) ? 1 : m.dof ?? 0;
        gd[o + 27] = m.gloed_rand ?? 1;
        if (t) { s.kleur = t.kleur; s.nr = t.nr; }
        if (l.kaart) { s.lm = l.kaart; s.lmZon = l.zon; }
        s.soort = { vc: info.soort === 'vc', lm: info.soort === 'lm', uv: g.uv, tegel: t ? (t.coord === 'lm' ? 'lm' : 'uv') : '', stenen: !!t?.stenen && this.keuze.stenen, nat: profiel.plassen, water: profiel.water, rug: g.naam === 'buiten_lei_lm', wijzer: !!info.wijzer };
        if (g.zone === 'binnen' && ['steen', 'voet', 'kalk', 'tegellijst', 'snijwerk'].includes(info.mat)) s.soort.wand = info.mat;
        if (g.zone === 'binnen' && info.mat === 'ruitjes') s.soort.schildering = true;
        if (s.soort.wand === 'voet') s.zijkaart = inhoud.materialen.ruitjes.tegel;
        if (info.mat === 'tegel' && g.zone === 'binnen' && t?.coord === 'lm') s.soort.halvloer = true;
      }
      // wat op het plein ligt spiegelt het station. Een stoeprand ook: met het beeld van 'buiten' spiegelde hij lucht, en lichtte hij in de regen wit op
      zet(10, S.RONDOM.indexOf(g.zone === 'binnen' ? 'binnen' : !isGlas && ['kassei', 'trottoir', 'trottoirband', 'bandvoet'].includes(info.mat) ? 'plein' : 'buiten'));
      return s;
    });
    this.groepData = gd;
    this.vormBuf = this.buffer(vorm.byteLength, G.STORAGE | G.COPY_DST);
    device.queue.writeBuffer(this.vormBuf, 0, vorm);
    device.queue.writeBuffer(this.groepBuf, 0, gd);

    // indelingen
    const buf = (binding, visibility, type) => ({ binding, visibility, buffer: { type } }), tex = (binding, viewDimension = '2d', sampleType = 'float') => ({ binding, visibility: L.FRAGMENT, texture: { sampleType, viewDimension } });
    const opslag = [1, 2, 3, 4].map((i) => buf(i, L.VERTEX, 'read-only-storage'));
    this.laag0 = device.createBindGroupLayout({ entries: [buf(0, L.VERTEX | L.FRAGMENT, 'uniform'), ...opslag, tex(5, '2d-array', 'depth'), { binding: 6, visibility: L.FRAGMENT, sampler: { type: 'comparison' } }, tex(7), { binding: 8, visibility: L.FRAGMENT, sampler: {} }, { binding: 9, visibility: L.FRAGMENT, sampler: {} }, tex(10, 'cube-array'), tex(11, '2d-array'), tex(12, '3d'), tex(13, '3d'), tex(14, '3d'), tex(15), tex(16), tex(17), buf(18, L.FRAGMENT, 'storage')] });
    this.laag1 = device.createBindGroupLayout({ entries: [buf(0, L.VERTEX | L.FRAGMENT, 'uniform'), tex(1), tex(2), tex(3), tex(4)] });
    this.laagZij = device.createBindGroupLayout({ entries: [buf(0, L.VERTEX | L.FRAGMENT, 'uniform'), tex(1), tex(2), tex(3), tex(4), tex(5), tex(6)] });
    const indelingZij = device.createPipelineLayout({ bindGroupLayouts: [this.laag0, this.laagZij] });
    this.laagG = device.createBindGroupLayout({ entries: [buf(0, L.VERTEX | L.FRAGMENT, 'uniform'), tex(1), tex(2), tex(3, '2d', 'depth')] });        // ruiten: zie inBeeld in shaders.js
    this.laagS = device.createBindGroupLayout({ entries: [buf(0, L.VERTEX, 'uniform'), ...opslag, buf(5, L.VERTEX, 'uniform')] });
    const opslag0 = [this.paginaBuf, this.blokBuf, this.zichtBuf, this.vormBuf].map((buffer, i) => ({ binding: i + 1, resource: { buffer } }));
    this.maakGroep0 = (buffer = this.beeldBuf) => device.createBindGroup({ layout: this.laag0, entries: [{ binding: 0, resource: { buffer } }, ...opslag0, { binding: 5, resource: this.schaduwTex.createView({ dimension: '2d-array' }) }, { binding: 6, resource: this.vergelijk }, { binding: 7, resource: this.dfg.createView() }, { binding: 8, resource: this.herhaal }, { binding: 9, resource: this.klem }, { binding: 10, resource: this.rondom.createView({ dimension: 'cube-array' }) }, { binding: 11, resource: this.rond.tex.createView({ dimension: '2d-array' }) }, ...['raster', 'tabel', 'lampen'].map((k, i) => ({ binding: 12 + i, resource: this.weerlicht ? this.weerlicht[k].createView() : this.leeg3 })), ...[0, 1].map((i) => ({ binding: 15 + i, resource: this.wolk(i) })), { binding: 17, resource: buffer === this.beeldBuf ? this.vloer.zicht : this.leegLm }, { binding: 18, resource: { buffer: this.meetBuf } }] });
    this.kaskadeU = this.kaskades.map((_, k) => { const b = this.buffer(16, G.UNIFORM | G.COPY_DST); device.queue.writeBuffer(b, 0, Uint32Array.of(k, 0, 0, 0)); return b; });
    this.groepS = this.kaskadeU.map((b) => device.createBindGroup({ layout: this.laagS, entries: [{ binding: 0, resource: { buffer: this.beeldBuf } }, ...opslag0, { binding: 5, resource: { buffer: b } }] }));

    // programma's, naast elkaar gebouwd
    const cache = new Map(), taken = [], [indeling, indelingG] = [this.laag1, this.laagG].map((l) => device.createPipelineLayout({ bindGroupLayouts: [this.laag0, l] }));
    const kleurDoel = (blend) => [{ format: this.beeldFormaat, ...(blend ? { blend } : {}) }];
    const DOOR = { color: { srcFactor: 'one', dstFactor: 'one-minus-src-alpha' }, alpha: { srcFactor: 'one', dstFactor: 'one-minus-src-alpha' } };
    let peilProgrammas = 0;
    for (const s of this.stof) {
      const sleutel = JSON.stringify(s.soort);
      if (!cache.has(sleutel)) {
        const p = {};
        cache.set(sleutel, p);
        const bouw = (peil) => {
          const module = device.createShaderModule({ code: S.halMaten(inhoud) + (s.glas ? S.glas : S.vast)(s.soort, this.keuze.schaduw, peil) });
          return device.createRenderPipelineAsync({
            layout: s.glas ? indelingG : s.zijkaart ? indelingZij : indeling, vertex: { module, entryPoint: 'vs' },
            fragment: { module, entryPoint: 'fs', targets: peil ? [{ format: this.beeldFormaat, writeMask: 0 }] : kleurDoel(s.glas && DOOR) },
            primitive: { topology: 'triangle-list', cullMode: s.glas || s.soort.rug ? 'none' : 'back' },
            depthStencil: { format: 'depth32float', depthWriteEnabled: !s.glas && !peil, depthCompare: peil ? 'always' : 'greater-equal' },
          });
        };
        taken.push(bouw(false).then((x) => { p.p = x; }));
        if (s.soort.nat || s.soort.water) {
          peilProgrammas++;
          taken.push(bouw(true).then((x) => { p.peil = x; }));
        }
      }
      s.p = cache.get(sleutel);
    }
    const mH = device.createShaderModule({ code: S.HOEKEN });
    taken.push(device.createComputePipelineAsync({ layout: 'auto', compute: { module: mH, entryPoint: 'cs' } }).then((p) => {
      this.hoekenP = p;
      const maak = (lijst, deel) => device.createBindGroup({ layout: p.getBindGroupLayout(0), entries: [this.paginaBuf, this.blokBuf, this.zichtBuf, lijst, deel].map((buffer, i) => ({ binding: i, resource: { buffer } })) });
      this.hoekenG = [maak(this.lijstBuf, this.deel[0]), maak(this.lijstSchaduw, this.deel[1]), maak(this.lijstVloer, this.deel[2])];
    }));
    taken.push(Rondkijk.maak(this, this.keuze.naam === 'telefoon' ? 512 : 768).then((x) => { this.rond = x; }));
    taken.push(Spiegel.maak(device, this.beeldFormaat).then((x) => { this.vloer = x; if (this.uit) x.maat(...this.uit); }));
    const mS = device.createShaderModule({ code: S.SCHADUW_VORM });
    taken.push(device.createRenderPipelineAsync({ layout: device.createPipelineLayout({ bindGroupLayouts: [this.laagS] }), vertex: { module: mS, entryPoint: 'vs' }, primitive: { topology: 'triangle-list', cullMode: 'none' }, depthStencil: { format: 'depth16unorm', depthWriteEnabled: true, depthCompare: 'less-equal' } }).then((p) => { this.schaduwP = p; }));
    const vol = (code, targets, extra = {}) => { const module = device.createShaderModule({ code }); return device.createRenderPipelineAsync({ layout: 'auto', vertex: { module, entryPoint: 'vs' }, fragment: { module, entryPoint: 'fs', targets }, primitive: { topology: 'triangle-list' }, ...extra }); };
    taken.push(vol(S.LUCHT, kleurDoel(), { depthStencil: { format: 'depth32float', depthWriteEnabled: false, depthCompare: 'equal' } }).then((p) => { this.luchtP = p; [this.luchtG0, this.luchtGS] = [this.beeldBuf, this.spiegelBuf].map((buffer) => device.createBindGroup({ layout: p.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer } }] })); }));
    // Alleen alfa verandert. Nieuwe alfa = afscherming × (1 − beschermde fractie).
    // Zo zijn er geen extra beeldbuffers en hoeft de scène maar één keer getekend.
    const masker = { format: this.beeldFormaat, writeMask: GPUColorWrite.ALPHA,
      blend: { color: {}, alpha: { srcFactor: 'one-minus-dst-alpha', dstFactor: 'zero' } } };
    taken.push(vol(S.contactSchaduw(this.keuze.naam === 'telefoon' ? 3 : 4), [masker]).then((p) => { this.contactP = p; }));
    taken.push(vol(S.STAPEL, [{ format: 'rgba16float' }]).then((p) => { this.stapelP = p; }));
    taken.push(vol(S.EIND, [{ format: this.schermFormaat }]).then((p) => { this.eindP = p; }));
    const mG = device.createShaderModule({ code: S.GIDS });
    this.gidsP = [];
    ['klein', 'volg', 'zacht'].forEach((entryPoint, i) => taken.push(device.createComputePipelineAsync({ layout: 'auto', compute: { module: mG, entryPoint } }).then((p) => { this.gidsP[i] = p; })));
    taken.push(device.createComputePipelineAsync({ layout: 'auto', compute: { module: device.createShaderModule({ code: S.MEET }), entryPoint: 'meet' } }).then((p) => { this.meetP = p; }));
    taken.push(device.createComputePipelineAsync({ layout: 'auto', compute: { module: device.createShaderModule({ code: S.DICHTST }), entryPoint: 'cs' } }).then((p) => { this.dichtstP = p; }));
    this.programmas = cache.size + 12 + peilProgrammas;
    let klaar = 0;
    for (const t of taken) t.then(() => { klaar++; voortgang?.(klaar / taken.length); });
    await Promise.all(taken);
  }

  zetPagina(i, plek, data) {
    const { model: m, device } = this, [, , , eerste, aantal] = m.paginas[i], woord = (plek * m.paginaBytes) / 4;
    device.queue.writeBuffer(this.paginaBuf, plek * m.paginaBytes, data);
    const r = new ArrayBuffer(aantal * 32), f = new Float32Array(r), u = new Uint32Array(r);
    for (let k = 0; k < aantal; k++) {
      const b = eerste + k, o = k * 8;
      if (this.stof[m.groep[b]].scherp && !this.glasBlokken.has(b)) this.glasBlokken.set(b, glasBlok(m, b, data));
      f[o] = m.o[b * 3]; f[o + 1] = m.o[b * 3 + 1]; f[o + 2] = m.o[b * 3 + 2]; u[o + 3] = woord + m.punt[b];
      f[o + 4] = m.u[b * 2]; f[o + 5] = m.u[b * 2 + 1]; u[o + 6] = woord + m.hoek[b]; u[o + 7] = m.nd[b] | (m.voor[b] << 8) | (m.groep[b] << 16);
    }
    device.queue.writeBuffer(this.blokBuf, eerste * 32, r);
  }

  /** Koppelt de texturen van een materiaal; opnieuw als er een andere maat van een textuur binnenkomt. */
  koppel(i, T) {
    const s = this.stof[i], z = (naam, anders) => (naam && T.zicht(naam)) || anders, { device } = this;
    const heeft = s.kleur && T.zicht(s.kleur) && (!s.nr || T.zicht(s.nr)) ? 1 : 0;
    if (this.groepData[i * 64 + 11] !== heeft) { this.groepData[i * 64 + 11] = heeft; device.queue.writeBuffer(this.groepBuf, (i * 64 + 11) * 4, Float32Array.of(heeft)); }
    const eerste = [{ binding: 0, resource: { buffer: this.groepBuf, offset: i * 256, size: 256 } }, { binding: 1, resource: z(s.kleur, this.leeg1) }];
    if (s.glas) { s.metBeeld = (beeld, diepte) => device.createBindGroup({ layout: this.laagG, entries: [...eerste, { binding: 2, resource: beeld }, { binding: 3, resource: diepte }] }); s.groep = s.metBeeld(this.leeg1, this.leegDiepte); s.groepen = []; return; }
    if (s.zijkaart) eerste.push({ binding: 5, resource: z(s.zijkaart.kleur, this.leeg1) }, { binding: 6, resource: z(s.zijkaart.nr, this.leegNr) });
    s.groep = device.createBindGroup({ layout: s.zijkaart ? this.laagZij : this.laag1, entries: [...eerste, { binding: 2, resource: z(s.nr, this.leegNr) }, { binding: 3, resource: z(s.lm, this.leegLm) }, { binding: 4, resource: z(s.lmZon, this.leegZon) }] });
  }
  /** De lucht, als beeld uit leesLicht. Ongecomprimeerd: in het zachte verloop zie je de blokjes van elke compressie. */
  zetLucht({ breed, hoog, data }) {
    nevel(data, breed, hoog, S.VERTE.hoogte);
    const { device } = this, t = device.createTexture({ size: [breed, hoog], format: 'rgb9e5ufloat', usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST });
    device.queue.writeTexture({ texture: t }, data, { bytesPerRow: breed * 4 }, [breed, hoog]);
    this.luchtBytes = breed * hoog * 4; this.luchtTex = t;
    this.luchtG1 = device.createBindGroup({ layout: this.luchtP.getBindGroupLayout(1), entries: [{ binding: 0, resource: t.createView() }, { binding: 1, resource: this.luchtKlem }] });
  }

  /** De zon of wat schaduw geeft is veranderd: alle schaduwkaarten opnieuw. */
  nieuweZon() { for (const c of this.kaskades) { c.nr = -1; c.vers = false; c.gekozen = null; } this.lijstNieuw = true; }

  // ---------------------------------------------------------------- rondom-beelden: van glad naar ruw
  /** namen: welke lagen. Zonder: alle, de eerste keer. De lagen na RONDOM zijn voor ruimten.js. */
  async maakKubussen(bronnen, namen) {
    const { device } = this, F = GPUTextureUsage, module = device.createShaderModule({ code: S.KUBUS }), formaat = this.formaat;
    const p = this.kubusP ||= Object.fromEntries(await Promise.all(['glad', 'halveer', 'ruwer'].map(async (n) => [n, await device.createRenderPipelineAsync({ layout: 'auto', vertex: { module, entryPoint: 'vs' }, fragment: { module, entryPoint: n, targets: [{ format: formaat }] }, primitive: { topology: 'triangle-list' } })])));
    const kubus = (N, maten, lagen = 6) => device.createTexture({ size: [N, N, lagen], format: formaat, mipLevelCount: maten, usage: F.TEXTURE_BINDING | F.RENDER_ATTACHMENT | F.COPY_DST });
    const uit = this.rondom ||= kubus(256, 6, 6 * S.LAGEN);
    await zichtbaar();
    for (const [laag, naam] of S.RONDOM.entries()) {
      if (namen && !namen.includes(naam)) continue;
      const { breed, hoog, data, plafond } = bronnen[naam] || bronnen.buiten, N = breed > 1024 ? 512 : 256;
      const bron = device.createTexture({ size: [breed, hoog], format: 'rgb9e5ufloat', usage: F.TEXTURE_BINDING | F.COPY_DST });
      device.queue.writeTexture({ texture: bron }, data, { bytesPerRow: breed * 4 }, [breed, hoog]);
      const glad = kubus(N, Math.log2(N) + 1), enc = device.createCommandEncoder(), weg = [bron, glad];
      const teken = (prog, doel, mip, ruw, bindt) => {
        for (let kant = 0; kant < 6; kant++) {
          const u = this.buffer(16, GPUBufferUsage.UNIFORM | GPUBufferUsage.COPY_DST), d = new ArrayBuffer(16);
          weg.push(u);
          new Uint32Array(d)[0] = kant; new Float32Array(d).set([ruw, doel.width >> mip, plafond ?? 60000], 1);
          device.queue.writeBuffer(u, 0, d);
          const q = enc.beginRenderPass({ colorAttachments: [{ view: doel.createView({ dimension: '2d', baseArrayLayer: kant + (doel === uit ? laag * 6 : 0), arrayLayerCount: 1, baseMipLevel: mip, mipLevelCount: 1 }), loadOp: 'clear', storeOp: 'store' }] });
          q.setPipeline(p[prog]);
          q.setBindGroup(0, device.createBindGroup({ layout: p[prog].getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: u } }, { binding: 2, resource: this.luchtKlem }, bindt] }));
          q.draw(3); q.end();
        }
      };
      const los = (mip) => ({ binding: 3, resource: glad.createView({ dimension: 'cube', baseMipLevel: mip, mipLevelCount: 1 }) });
      teken('glad', glad, 0, 0, { binding: 1, resource: bron.createView() });
      for (let mip = 1; mip <= Math.log2(N); mip++) teken('halveer', glad, mip, 0, los(mip - 1));
      teken('glad', uit, 0, 0, { binding: 1, resource: bron.createView() });
      for (let mip = 1; mip < 6; mip++) teken('ruwer', uit, mip, 1 - Math.sqrt(1 - mip / 5), { binding: 3, resource: glad.createView({ dimension: 'cube' }) });
      device.queue.submit([enc.finish()]);
      await device.queue.onSubmittedWorkDone();           // een voor een: anders staan er even 50 MB aan tussenbeelden naast elkaar
      weg.forEach((x) => x.destroy());
    }
    this.nieuweGroepen();
  }
  /** Er is een ander beeld gekoppeld: de lucht, het licht of wat de ruiten spiegelen. */
  nieuweGroepen() { this.groep0 = this.groepV = this.groepR = null; if (this.planten) this.planten.g0 = this.planten.g0V = this.planten.g0R = null; }

  // ---------------------------------------------------------------- maten
  zetMaat(b, h) {
    const { device, canvas } = this, F = GPUTextureUsage;
    if (this.uit?.[0] === b && this.uit?.[1] === h) return;
    canvas.width = b; canvas.height = h;
    this.uit = [b, h];
    for (const t of this.doelen || []) t.destroy();
    const groot = [Math.ceil(b * this.keuze.grootst), Math.ceil(h * this.keuze.grootst)];
    this.kleur = device.createTexture({ size: groot, format: this.beeldFormaat, usage: F.RENDER_ATTACHMENT | F.TEXTURE_BINDING });
    this.diepte = device.createTexture({ size: groot, format: 'depth32float', usage: F.RENDER_ATTACHMENT | F.TEXTURE_BINDING });
    this.stapel = [0, 1].map(() => device.createTexture({ size: [b, h], format: 'rgba16float', usage: F.RENDER_ATTACHMENT | F.TEXTURE_BINDING }));
    this.gids = [0, 1, 2].map(() => device.createTexture({ size: [Math.ceil(b / S.GIDS_DEEL), Math.ceil(h / S.GIDS_DEEL)], format: 'rgba16float', usage: F.STORAGE_BINDING | F.TEXTURE_BINDING }));
    this.vakken = device.createTexture({ size: [Math.max(1, Math.round((S.VAKKEN * b) / h)), S.VAKKEN], format: 'r32float', usage: F.STORAGE_BINDING | F.TEXTURE_BINDING });
    this.doelen = [this.kleur, this.diepte, ...this.stapel, ...this.gids, this.vakken];
    this.groot = groot;
    this.stapelG = null; this.eindG = null; this.vorig = null;
    for (const s of this.stof || []) if (s.glas) s.groepen = [];
    if (this.vloer) { this.vloer.maat(b, h); this.groep0 = null; }
    this.doelBytes = groot[0] * groot[1] * 12 + b * h * 16;
  }
  zetContact(kop, bytes) {
    const vorig = this.voet;
    this.voet = contactkaart(this.device, kop, bytes);
    vorig?.vakken.destroy(); vorig?.beeld.destroy();
    this.stapelG = null; this.vorig = null;
  }

  zetVeld(koppen, delen, fijn = null, auto = null) {
    const woorden = koppen && contactveld(koppen, delen, this.device.limits.maxStorageBufferBindingSize, fijn, auto);
    const veld = this.buffer(woorden?.byteLength || 16, GPUBufferUsage.STORAGE | GPUBufferUsage.COPY_DST);
    if (woorden) this.device.queue.writeBuffer(veld, 0, woorden);
    this.veld?.destroy();
    this.heeftAuto = !!auto; this.heeftFijn = !!fijn; this.veld = veld; this.veldBytes = woorden ? veld.size : 0;
    this.stapelG = null; this.vorig = null;
  }

  maakStapel() {
    const { device } = this;
    if (!this.voet) this.zetContact();
    if (!this.veld) this.zetVeld();
    this.contactG = device.createBindGroup({ layout: this.contactP.getBindGroupLayout(0), entries: [
      { binding: 0, resource: { buffer: this.stapelBuf } }, { binding: 1, resource: this.diepte.createView() },
      { binding: 2, resource: this.voet.vakken.createView() }, { binding: 3, resource: this.voet.beeld.createView() },
      { binding: 4, resource: this.lin }, { binding: 5, resource: { buffer: this.veld } },
    ] });
    this.stapelG = [0, 1].map((k) => device.createBindGroup({ layout: this.stapelP.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: this.stapelBuf } }, { binding: 1, resource: this.kleur.createView() }, { binding: 2, resource: this.diepte.createView() }, { binding: 3, resource: this.stapel[1 - k].createView() }, { binding: 4, resource: this.lin }] }));
    this.eindG = [0, 1].map((k) => device.createBindGroup({ layout: this.eindP.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: this.eindBuf } }, { binding: 1, resource: this.stapel[k].createView() }, { binding: 2, resource: this.gids[2].createView() }, { binding: 3, resource: this.lin }, { binding: 4, resource: this.diepte.createView() }, { binding: 5, resource: this.vakken.createView() }] }));
    this.dichtstG = device.createBindGroup({ layout: this.dichtstP.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: this.eindBuf } }, { binding: 1, resource: this.diepte.createView() }, { binding: 2, resource: this.vakken.createView() }] });
    const gids = (i, bron) => device.createBindGroup({ layout: this.gidsP[i].getBindGroupLayout(0), entries: [{ binding: 0, resource: bron.createView() }, { binding: 1, resource: this.lin }, { binding: 2, resource: this.gids[i].createView() }] });
    this.gidsG = [0, 1].map((k) => [gids(0, this.stapel[k]), gids(1, this.gids[0]), gids(2, this.gids[1])]);
    this.meetG = device.createBindGroup({ layout: this.meetP.getBindGroupLayout(0), entries: [{ binding: 0, resource: this.gids[0].createView() }, { binding: 1, resource: { buffer: this.meetBuf } }, { binding: 2, resource: this.diepte.createView() }, { binding: 3, resource: { buffer: this.stapelBuf } }] });
  }

  // ---------------------------------------------------------------- de schaduwkaarten
  /** Zet kaart k over een vierkant van maat bij maat rond een punt, op hele beeldpunten zodat de rand niet zwemt. */
  richtSchaduw(k, midden, maat, zon) {
    const ver = 340, op = [0, 1, 0], U = uitprod(op, zon), l = Math.hypot(...U), u = U.map((x) => x / l), w = uitprod(zon, u), px = maat / S.SCHADUW;
    const x = Math.round(inprod(u, midden) / px) * px, y = Math.round(inprod(w, midden) / px) * px, z = inprod(zon, midden);
    // rijen: naar rechts, omlaag en van de zon af
    this.kaskades[k] = { ...this.kaskades[k], zon, maat, midden, ver, vers: false, m: Float64Array.of(u[0] / maat, -w[0] / maat, -zon[0] / ver, 0, u[1] / maat, -w[1] / maat, -zon[1] / ver, 0, u[2] / maat, -w[2] / maat, -zon[2] / ver, 0, 0.5 - x / maat, 0.5 + y / maat, 0.5 + z / ver, 1) };
  }
  schaduwVp(k) {       // dezelfde kaart als schermmatrix, voor het kiezen van de blokjes
    const m = this.kaskades[k].m, r = Float64Array.from(m);
    for (let i = 0; i < 4; i++) { r[i * 4] = 2 * m[i * 4] - m[i * 4 + 3]; r[i * 4 + 1] = m[i * 4 + 3] - 2 * m[i * 4 + 1]; }
    // wat verder naar de zon staat dan de kaart diep is telt mee: de shader drukt het plat op de kaart
    for (let i = 0; i < 4; i++) r[i * 4 + 2] = m[i * 4 + 3] - (m[i * 4 + 3] - m[i * 4 + 2]) * 0.2;
    return r;
  }

  // ---------------------------------------------------------------- een beeld
  /** Kiest de blokjes. Past de lijst niet, dan telkens een slag grover; lukt het nooit, dan blijft hij leeg in plaats van dat de pagina vastloopt. */
  kiesPassend(k, keus, grover) {
    if (k.fout) return this.model.kiesSchaduw(k, keus);
    for (let i = 0; i < 60; i++) { if (this.model.kies(k, keus)) return; grover(); }
    keus.nB = keus.nH = keus.trek.length = 0;
  }
  /** Beeldpunten per radiaal bij deze kijkhoek (graden). */
  perRadBij(fov) { return this.uit[1] / 2 / Math.tan((fov * Math.PI) / 360); }
  /** Het beeld vanaf een andere plek, om vast op te halen wat daar nodig is (weeg in model.js). */
  beeldVan({ oog, yaw, pitch, fov }) {
    const [B, H] = this.uit;
    return { oog, vp: keer(perspectief(fov, B / H, DICHTBIJ), kijk(oog, yaw, pitch)), perRad: this.perRadBij(fov) };
  }
  /** z: { oog, yaw, pitch, rol, schuif, fov, schaal, belichting, plaatselijk, licht, stil, fijn, hoogstens, grens, kort, scherpte, schaduwKaart, kies } */
  teken(z) {
    const { device, model } = this, q = device.queue, [B, H] = this.uit, D = this.beeldData;
    if (!this.stapelG) this.maakStapel();
    if (this.wolken !== (z.wolken || null)) { this.wolken = z.wolken || null; this.nieuweGroepen(); }        // de koepels met wolken wisselen elke paar seconden van plaats; per stand één bindgroep
    const w = Math.min(this.groot[0], Math.max(64, Math.round(B * z.schaal))), h = Math.min(this.groot[1], Math.max(64, Math.round(H * z.schaal)));
    const P = perspectief(z.fov, B / H, DICHTBIJ, z.schuif), V = kijk(z.oog, z.yaw, z.pitch, z.rol), vp = keer(P, V);
    this.nr++;
    const jx = halton((this.nr % 1024) + 1, 2) - 0.5, jy = halton((this.nr % 1024) + 1, 3) - 0.5;
    const J = een(); J[12] = (2 * jx) / w; J[13] = (-2 * jy) / h;
    const vpJ = keer(J, vp), terug = omgekeerd(keer(J, keer(P, kijk([0, 0, 0], z.yaw, z.pitch, z.rol))));
    this.vp = vp; this.inMaat = [w, h];
    // Ook na twee snelle standpuntwissels mag de oude dieptekaart niet
    // terugkomen als de GPU klaar is. Bij gewoon draaien blijft ze bruikbaar.
    const was = this.vorig?.oog, stap = was ? Math.hypot(was[0] - z.oog[0], was[1] - z.oog[1], was[2] - z.oog[2]) : 0;
    const sprong = stap > 2.5 || (z.meteen && !this.vorig?.meteen);
    if (!this.vorig || sprong) { this.peiling = null; this.vanaf = this.nr; }
    if (stap > 2.5 && !z.meteen) z = { ...z, meteen: true, kies: true };

    // welke blokjes?
    const perRad = (this.perRad = this.perRadBij(z.fov));
    let lijstKlaar = !z.kies && !this.lijstNieuw;
    // Het spiegelbeeld in de vloer kiest eerst: wat model.kies onthoudt over het beeld zelf (weeg) moet van het beeld zelf zijn
    const vloer = z.vloer?.hoogte, spiegelt = vloer !== undefined && z.oog[1] > vloer + 0.2;
    const sp = spiegelt && this.vloer.opname(z, vloer, B / H, [jx, jy], this.nr, this.rond.kosten, lichtstand(z.licht));
    const tekenVloer = spiegelt && sp.nr === this.nr;
    const vloerNieuw = tekenVloer && (!lijstKlaar || this.vloerWas !== vloer || this.vloerAchter);
    this.vloerAchter = spiegelt && !tekenVloer && (!lijstKlaar || this.vloerAchter);
    this.vloerWas = spiegelt ? vloer : null;
    if (!spiegelt && this.vloer) this.vloer.vorig = this.vloer.laatste = null;
    if (vloerNieuw) {
      const k = { vp: sp.recht, oog: sp.oog, perRad: sp.perRad, drempel: z.drempel * 1.5, grover: z.grover, dek: dekVan({ dekkers: model.dekkers, muren: model.muren.filter((m) => m.as !== 1) }, sp.oog) };
      this.kiesPassend(k, this.keusV, () => { k.drempel *= 1.25; });
      if (this.keusV.nB) q.writeBuffer(this.zichtBuf, this.keusV.beginB * 8, this.keusV.lijst, this.keusV.beginB * 2, this.keusV.nB * 2);
    }
    if (!lijstKlaar) {
      this.dek = dekVan(model, z.oog);
      const k = { vp, oog: z.oog, perRad, drempel: z.drempel, grover: z.grover, dek: this.dek };
      this.kiesPassend(k, this.keus, () => { k.drempel *= 1.25; });
      this.drempelNu = k.drempel;
      if (this.keus.nB) q.writeBuffer(this.zichtBuf, 0, this.keus.lijst, 0, this.keus.nB * 2);
      this.lijstNieuw = false;
    }
    // De glasvlakken komen uit de zojuist gekozen blokjes. Ze lenen de
    // schaduwlijst en het grote tekenvlak vóór beide opnieuw gevuld worden.
    this.rond.maat();
    if (this.vorig) {
      this.rond.stap(z, vp, perRad, spiegelt && !tekenVloer);
      this.ruimteHaast = this.ruimten?.stap(z, this.rond.bezig, tekenVloer);
    }
    // De glas- en ruimtekeuze kennen de sprong nu. Stapel geen kleur
    // of bewegingsonscherpte van de vorige standplaats in het nieuwe beeld.
    if (sprong) this.vorig = null;
    this.schaduwWacht = wachtMetSchaduw(z, this.rond.bezig, this.schaduwWacht);
    const L0 = z.licht.zon;
    const eerder = middenEerder(z, this.opnameNr === this.nr, tekenVloer);
    if (eerder) this.richtSchaduw(1, z.middenVooruit, this.kaskades[1].maat, L0);
    const kS = this.schaduwWacht ? -1 : eerder ? 1 : z.schaduwKaart;
    if (kS >= 0) {
      const c = this.kaskades[kS], k = { vp: this.schaduwVp(kS), fout: (c.maat / S.SCHADUW) * (kS ? 0.5 : 0.8) };
      // Loopt de zon, dan verandert nauwelijks welke blokjes schaduw geven: pas na vier graden opnieuw kiezen.
      const g = z.loopt && c.gekozen, zelfde = g && g.maat === c.maat && Math.hypot(g.midden[0] - c.midden[0], g.midden[2] - c.midden[2]) < c.maat * 0.06 && inprod(g.zon, L0) > 0.99756, s = this.keusS;
      if (zelfde) { s.lijst.set(g.lijst, s.beginB * 2); s.nB = g.nB; s.nH = g.nH; s.trek.length = 0; for (const x of g.trek) s.trek.push(x); }
      else { this.kiesPassend(k, s); c.gekozen = z.loopt ? { midden: c.midden, maat: c.maat, zon: L0, lijst: s.lijst.slice(s.beginB * 2, (s.beginB + s.nB) * 2), nB: s.nB, nH: s.nH, trek: s.trek.slice() } : null; }
      if (this.keusS.nB) q.writeBuffer(this.zichtBuf, this.keusS.beginB * 8, this.keusS.lijst, this.keusS.beginB * 2, this.keusS.nB * 2);
      c.vers = true; c.nr = this.nr;
    }
    this.planten?.kies(z, { vp, perRad, dek: this.dek, nieuw: !lijstKlaar }, kS >= 0 && this.schaduwVp(kS), kS >= 0 && this.kaskades[kS].maat);

    // de gegevens van dit beeld
    const L = z.licht;
    D.set(vpJ, 0); D.set(terug, 16); D.set(this.wijzers[0], 32); D.set(this.wijzers[1], 48);
    this.kaskades.forEach((c, k) => { D.set(c.m, 64 + k * 16); D.set([c.nr >= 0 ? c.maat : 0, (c.maat / S.SCHADUW) * 1.4 + 0.004, c.ver || 1, Math.min(0.02, 0.35 / (c.maat || 1))], 112 + k * 4); });
    D.set([...z.oog, z.belichting], 124); D.set([...L.zon, L.zonDeel], 128); D.set([...L.zonKleur, L.zacht], 132); D.set([...L.hemelDeel, L.grijs], 136); D.set([...L.hemelVlak, z.betr], 140);
    D.set([...L.zonVlak, 0], 144); D.set(L.lucht, 148);
    const verh = w / B;
    D.set([w, h, Math.min(1, verh) * (z.stil ? 0.7 : 0.8), this.nr % 4096], 152); D.set([L.glans, perRad, z.witter, z.fijn || 0], 156); D.set(L.weer || GEEN_WEER, 160);
    D.set(spiegelt ? [vloer, z.vloer.deel ?? 1, sp.perRad, z.vloer.ruw] : [0, 0, 0, 0], 268);
    const M = (z.meteen || this.nr % 4 === 0) && this.meetLees.find((x) => x.vrij);
    D.fill(0, 272, 288);
    D[276] = M ? 1 : 0;
    if (this.vorig) D.set(this.rond.gegevens, 344); else D.fill(0, 344);
    this.ruimten?.schrijfPlaats(D);
    if (this.ruimten) D.set(this.ruimten.gegevens, 288); else D.fill(0, 288, 324);
    // Een grote stap kan achter de rand van een zuil kijken. Dan is de
    // kleur uit het vorige scherm onbetrouwbaar voor dwars glas.
    const snel = this.rond.snel || 0;
    const mee = (1 - snel) * Math.min(1, Math.max(0, (0.5 - stap) / 0.25));
    const deur = this.vorig && !z.meteen && !z.zonderDeur && this.rond.dwars && mee > 0;
    D.set(this.vorig?.vp || vp, 324); D.set([deur ? 1 / this.vorig.belichting : 0, DICHTBIJ, mee, snel], 340);
    if (spiegelt) {
      D.set(sp.recht, 252);
      D[277] = !z.stil && this.rond.druk ? 4 : 8;
      D.set([...sp.oog, sp.belichting], 280);
    }
    if (tekenVloer) { const E = this.spiegelData; E.set(D); E.set(sp.vp, 0); E.set(sp.terug, 16); E.set(sp.oog, 124); E.set([this.vloer.w, this.vloer.h, 1], 152); E[157] = sp.perRad; E[159] = -1; E[269] = 2; E[340] = 0; q.writeBuffer(this.spiegelBuf, 0, E); }
    q.writeBuffer(this.beeldBuf, 0, D);

    const enc = device.createCommandEncoder(), T = this.vragen && this.tijdLees.find((t) => t.vrij);
    const tijd = (i) => (T ? { timestampWrites: { querySet: this.vragen, beginningOfPassWriteIndex: i * 2, endOfPassWriteIndex: i * 2 + 1 } } : {});
    if (M) enc.clearBuffer(this.meetBuf);
    // 1. hoekenlijsten
    const c = enc.beginComputePass(tijd(0));
    c.setPipeline(this.hoekenP);
    if (!lijstKlaar && this.keus.nB) { c.setBindGroup(0, this.hoekenG[0]); c.dispatchWorkgroups(this.keus.nB); }
    if (kS >= 0 && this.keusS.nB) { c.setBindGroup(0, this.hoekenG[1]); c.dispatchWorkgroups(this.keusS.nB); }
    if (vloerNieuw && this.keusV.nB) { c.setBindGroup(0, this.hoekenG[2]); c.dispatchWorkgroups(this.keusV.nB); }
    this.planten?.reken(c);
    c.end();
    // 2. schaduw
    if (kS >= 0) {
      const s = enc.beginRenderPass({ colorAttachments: [], depthStencilAttachment: { view: this.schaduwLagen[kS], depthClearValue: 1, depthLoadOp: 'clear', depthStoreOp: 'store' }, ...tijd(1) });
      s.setPipeline(this.schaduwP); s.setBindGroup(0, this.groepS[kS]); s.setIndexBuffer(this.lijstSchaduw, 'uint32');
      const t = this.keusS.trek;
      let van = -1, tel = 0;
      const ga = () => { if (tel) s.drawIndexed(tel, 1, van); tel = 0; };
      for (let i = 0; i < t.length; i += 3) { if (this.stof[t[i]].glas) { ga(); continue; } if (!tel) van = t[i + 1]; tel += t[i + 2]; }
      ga();
      this.planten?.tekenSchaduw(s, kS);
      s.end();
    }
    // 3. het beeld, met eerst het spiegelbeeld in de vloer
    const [lp, l0, l1, lS, na] = z.lucht || [this.luchtP, this.luchtG0, this.luchtG1, this.luchtGS];        // z.lucht: de levende lucht (lucht.js); na: wat daar nog overheen gaat (sterren.js)
    let opdrachten = 0;
    const alles = (p, t, groep0, hoeken, lucht0, voor, glas) => { opdrachten += this.tekenAlles(p, t, groep0, hoeken, [lp, lucht0, l1, voor ? null : na], voor, glas, !!M); };
    const doel = (kleur, diepte, deel, meet = tijd(deel)) => enc.beginRenderPass({ colorAttachments: [{ view: kleur.createView(), loadOp: 'clear', clearValue: [0, 0, 0, 1], storeOp: 'store' }], depthStencilAttachment: { view: diepte.createView(), depthClearValue: 0, depthLoadOp: 'clear', depthStoreOp: 'store' }, ...meet });
    if (tekenVloer) { alles(doel(this.vloer.kleur, this.vloer.diepte, 5), this.keusV.trek, this.groepV ||= this.maakGroep0(this.spiegelBuf), this.lijstVloer, lS, 'V'); this.vloer.verklein(enc); }
    const maat = (p) => { p.setViewport(0, 0, w, h, 0, 1); p.setScissorRect(0, 0, w, h); return p; };
    // Bij dwars glas komen de ruiten in een eigen stap: dan kunnen ze lezen hoe diep alles staat. Dat splitsen kost een telefoon tijd, dus alleen daar
    const T2 = T && deur ? [{ beginningOfPassWriteIndex: 4 }, { endOfPassWriteIndex: 5 }].map((t) => ({ timestampWrites: { querySet: this.vragen, ...t } })) : [tijd(2), {}];
    const p = maat(doel(this.kleur, this.diepte, 2, T2[0]));
    alles(p, this.keus.trek, this.groep0 ||= this.maakGroep0(), this.lijstBuf, l0, '', deur && (() => maat(enc.beginRenderPass({ colorAttachments: [{ view: this.kleur.createView(), loadOp: 'load', storeOp: 'store' }], depthStencilAttachment: { view: this.diepte.createView(), depthReadOnly: true }, ...T2[1] }))));
    // 4. stapelen
    const SD = new Float32Array(68), leeg = !this.vorig, om = omgekeerd(vp);
    SD.set(leeg ? een() : keer(this.vorig.vp, om), 0);
    SD.set([w, h, B, H, jx, jy, ...this.groot, z.hoogstens, z.grens, leeg ? 1 : z.belichting / this.vorig.belichting, leeg ? 1 : 0], 16);
    if (z.kort) SD.set([om[1], om[5], om[9], om[13], om[3], om[7], om[11], om[15], ...z.kort], 28);
    if (z.kort && z.drift && this.vorig?.drift) { const o = this.vorig.vp, [x, y] = z.drift.map((d, k) => d - this.vorig.drift[k]); SD.set([0, 1, 2, 3].map((k) => o[k] * x + o[8 + k] * y), 40); }
    // Zelfde perspectief, lensverschuiving en deel van een pixel als het zojuist getekende beeld.
    const nr = z.hoogstens ? this.nr % 64 : 0, contact = (z.contact ?? 1) * (1 - (z.betr || 0));
    SD.set([(1 - P[8]) * w / 2 + jx, (1 + P[9]) * h / 2 + jy, P[5] * h / 2, DICHTBIJ], 44);
    SD.set([contact, nr * 0.618034, 0.38, nr * 0.414214], 48);
    // De kijkmatrix is orthogonaal. In contact.js wijzen y en z omlaag en vooruit.
    // Zonder kaart blijft de tweede rij nul en slaat de shader het opzoeken over.
    SD[64] = z.vastContact && z.ruimteContact && this.veldBytes ? 1 : 0;
    SD[65] = z.vastContact && this.voet.bytes ? 1 : 0;
    SD[66] = SD[64] && z.fijnContact ? (this.heeftFijn ? 1 : 0) + (this.heeftAuto && z.autoContact ? 2 : 0) : 0;
    SD[67] = z.schermContact === false ? 0 : 1;
    if (SD[64] || SD[65]) {
      for (let k = 0; k < 3; k++) SD.set([V[4*k], -V[4*k+1], -V[4*k+2], z.oog[k]], 52 + 4*k);
    }
    q.writeBuffer(this.stapelBuf, 0, SD);
    if (contact > 0) {
      const schim = maat(enc.beginRenderPass({ colorAttachments: [{ view: this.kleur.createView(), loadOp: 'load', storeOp: 'store' }],
        ...(T && { timestampWrites: { querySet: this.vragen, beginningOfPassWriteIndex: 6 } }) }));
      schim.setPipeline(this.contactP); schim.setBindGroup(0, this.contactG); schim.draw(3); schim.end();
    }
    this.tel = 1 - this.tel;
    const st = enc.beginRenderPass({ colorAttachments: [{ view: this.stapel[this.tel].createView(), loadOp: 'clear', storeOp: 'store' }], ...(T && contact > 0 ? { timestampWrites: { querySet: this.vragen, endOfPassWriteIndex: 7 } } : tijd(3)) });
    st.setPipeline(this.stapelP); st.setBindGroup(0, this.stapelG[this.tel]); st.draw(3); st.end();
    this.vorig = { vp, belichting: z.belichting, drift: z.drift, oog: z.oog, meteen: z.meteen };
    // 5. hoe licht is het waar: voor de plaatselijke belichting, en gemeten voor het hele beeld
    const g = enc.beginComputePass();
    this.gidsP.forEach((p, i) => { g.setPipeline(p); g.setBindGroup(0, this.gidsG[this.tel][i]); g.dispatchWorkgroups(Math.ceil(this.gids[i].width / 8), Math.ceil(this.gids[i].height / 8)); });
    if (M) { g.setPipeline(this.meetP); g.setBindGroup(0, this.meetG); g.dispatchWorkgroups(S.PEIL[0] / 8, S.PEIL[1] / 8); }
    const sluiter = leeg ? 0 : z.sluiter;
    if (sluiter) { g.setPipeline(this.dichtstP); g.setBindGroup(0, this.dichtstG); g.dispatchWorkgroups(Math.ceil(this.vakken.width / 8), Math.ceil(S.VAKKEN / 8)); }
    g.end();
    if (M) { enc.copyBufferToBuffer(this.meetBuf, 0, M.b, 0, this.meetBuf.size); M.vrij = false; }
    // 6. naar het scherm
    q.writeBuffer(this.eindBuf, 0, Float32Array.of(B, H, z.scherpte, this.nr % 64, ...z.plaatselijk, ...SD.subarray(0, 16), w, h, sluiter, (2 * H) / S.VAKKEN));
    const e = enc.beginRenderPass({ colorAttachments: [{ view: this.context.getCurrentTexture().createView(), loadOp: 'clear', storeOp: 'store' }], ...tijd(4) });
    e.setPipeline(this.eindP); e.setBindGroup(0, this.eindG[this.tel]); e.draw(3);
    z.over?.(e, { diepte: this.diepte, breed: B, hoog: H, belichting: z.belichting }); e.end();
    if (T) { enc.resolveQuerySet(this.vragen, 0, 14, this.tijdBuf, 0); enc.copyBufferToBuffer(this.tijdBuf, 0, T.b, 0, 112); T.vrij = false; }
    q.submit([enc.finish()]);
    if (T) this.leesTijd(T, kS >= 0, !lijstKlaar, tekenVloer, this.rondGetekend); this.rondGetekend = false;
    const beeldNr = this.nr;
    if (M) M.b.mapAsync(GPUMapMode.READ).then(() => {
      if (beeldNr < this.vanaf || beeldNr < this.peiling?.nr) { M.b.unmap(); M.vrij = true; return; }
      const data = new Float32Array(M.b.getMappedRange()), v = data[0];
      this.peiling = { nr: beeldNr, oog: z.oog, vp: vpJ, maat: [w, h],
        diep: data.slice(1, 1 + S.PEIL[0] * S.PEIL[1]), water: data.slice(1 + S.PEIL[0] * S.PEIL[1]), nabij: DICHTBIJ };
      M.b.unmap(); M.vrij = true; this.bijLicht?.(v, z.belichting);
    }).catch(() => { M.vrij = true; });
    this.meting.opdrachten = opdrachten;
    this.meting.driehoeken = this.keus.nH / 3 + (this.planten?.meting.driehoeken || 0);
    this.meting.blokjes = this.keus.nB;
  }

  /** Tekent een keuze: alles wat dicht is, de planten, de lucht, en dan de ruiten van ver naar dichtbij. voor: '' het beeld, 'V' de vloer, 'R' de ruiten. glas: begint de eigen stap voor de ruiten. */
  tekenAlles(p, t, groep0, hoeken, [lp, l0, l1, na], voor, glas, peil = false) {
    let opdrachten = 0;
    p.setBindGroup(0, groep0); p.setIndexBuffer(hoeken, 'uint32');
    const ruiten = [];
    let prog = null;
    const doe = (i, meet = false) => {
      const s = this.stof[t[i]], programma = meet ? s.p.peil : s.p.p;
      if (!programma || !s.groep) return;
      if (prog !== programma) { prog = programma; p.setPipeline(prog); }
      p.setBindGroup(1, glas && s.glas ? s.groepen[this.tel] ||= s.metBeeld(this.stapel[this.tel].createView(), this.diepte.createView()) : s.groep);
      p.drawIndexed(t[i + 2], 1, t[i + 1]); opdrachten++;
    };
    for (let i = 0; i < t.length; i += 3) if (this.stof[t[i]].glas) ruiten.push(i); else doe(i);
    if (this.planten) { opdrachten += this.planten.teken(p, voor); prog = null; }
    if (l1) { p.setPipeline(lp); p.setBindGroup(0, l0); p.setBindGroup(1, l1); p.draw(3); opdrachten += na?.(p) || 0; }
    // Alleen in het hoofdbeeld en alleen bij een vrije meetbuffer. Hergebruik het
    // huidige raster, de indexlijst en de camera. Laat kleur en diepte intact.
    if (peil && !voor) {
      p.setBindGroup(0, groep0); p.setIndexBuffer(hoeken, 'uint32'); prog = null;
      for (let i = 0; i < t.length; i += 3) if (this.stof[t[i]].p.peil) doe(i, true);
    }
    if (glas && ruiten.length) { p.end(); p = glas(); }
    p.setBindGroup(0, groep0); p.setIndexBuffer(hoeken, 'uint32'); prog = null;
    for (let i = ruiten.length - 1; i >= 0; i--) doe(ruiten[i]);
    p.end();
    return opdrachten;
  }
  /** Een glasvlak of één kant van een ruimte, in het tekenvlak van het beeld zelf. Met het licht en de schaduw van het vorige beeld: die staan nu op de videokaart. */
  tekenRond(enc, z, { vlak, vp, schud, terug, oog, maat, hoog = maat, perRad, belichting, binnen, draden }) {
    const { device, model, keusR: s } = this, q = device.queue, E = this.rondData, T = this.vragen && this.tijdLees.find((t) => t.vrij);
    const k = { vp, oog, perRad, drempel: 1.5, grover: z.grover, dek: vlak ? NIETS : dekVan(model, oog), voor: vlak && [vlak[0], vlak[1], vlak[2], -vlak[3]] };
    this.kiesPassend(k, s, () => { k.drempel *= 1.25; });
    if (s.nB) q.writeBuffer(this.zichtBuf, s.beginB * 8, s.lijst, s.beginB * 2, s.nB * 2);
    E.set(this.beeldData); E.set(schud, 0); E.set(terug, 16); E.set([...oog, belichting], 124); E.set([maat, hoog, 1], 152); E[157] = perRad; E[159] = -1; E[171] = binnen ? 1 : 0; E.set([0, 3, 0, 0], 268); E.set(vlak || [0, 0, 0, 0], 272); E[340] = 0; E.fill(0, 344);
    q.writeBuffer(this.rondBuf, 0, E);
    this.planten?.kiesRond(vp, oog, perRad);
    const c = enc.beginComputePass();
    c.setPipeline(this.hoekenP); if (s.nB) { c.setBindGroup(0, this.hoekenG[1]); c.dispatchWorkgroups(s.nB); }
    this.planten?.rekenRond(c); c.end();
    const [lp, , l1] = z.lucht || [this.luchtP, null, this.luchtG1];
    if (this.luchtRvan !== lp) { this.luchtRvan = lp; this.luchtR = device.createBindGroup({ layout: lp.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: this.rondBuf } }] }); }
    const p = enc.beginRenderPass({ colorAttachments: [{ view: this.kleur.createView(), loadOp: 'clear', clearValue: [0, 0, 0, 1], storeOp: 'store' }], depthStencilAttachment: { view: this.diepte.createView(), depthClearValue: 0, depthLoadOp: 'clear', depthStoreOp: 'store' }, ...(T ? { timestampWrites: { querySet: this.vragen, beginningOfPassWriteIndex: 12, endOfPassWriteIndex: 13 } } : {}) });
    p.setViewport(0, 0, maat, hoog, 0, 1); p.setScissorRect(0, 0, maat, hoog);
    const trek = draden ? s.trek : s.trek.filter((_, i) => !this.stof[s.trek[i - (i % 3)]].naam.includes('_draad_'));
    this.tekenAlles(p, trek, this.groepR ||= this.maakGroep0(this.rondBuf), this.lijstSchaduw, [lp, this.luchtR, l1], 'R');
    // De planning moet ook werken zonder GPU-tijdvragen of vrije leesbuffer.
    this.opnameNr = this.nr;
    this.rondGetekend = !!T;
  }

  leesTijd(T, metSchaduw, metHoeken, metSpiegel, metRond) {
    T.b.mapAsync(GPUMapMode.READ).then(() => {
      const t = new BigUint64Array(T.b.getMappedRange()), ms = (i) => Number(t[i * 2 + 1] - t[i * 2]) / 1e6;
      // van het begin van de eerste tot het eind van de laatste stap: op een telefoon en een Mac lopen de stappen door elkaar heen
      const d = { hoeken: ms(0), schaduw: metSchaduw ? ms(1) : 0, beeld: ms(2), stapel: ms(3), eind: ms(4), spiegel: metSpiegel ? ms(5) : 0, rond: metRond ? ms(6) : this.meting.delen.rond }, getal = (i) => Number(t[i] - t[4]) / 1e6, heel = Math.max(getal(5), getal(7), getal(9)) - Math.min(0, getal(6), metHoeken ? getal(0) : 0, metSpiegel ? getal(10) : 0);
      if (heel > 0 && heel < 1000) { this.meting.delen = d;
        // Inclusief het deel vanaf de eventuele vlak- of kubusopname.
        // Ook het verkleinen, de straat en de schaduw vallen binnen dit tijdvenster.
        const begin = Math.min(0, metHoeken ? getal(0) : 0, metSpiegel ? getal(10) : 0,
          metSchaduw ? getal(2) : 0, metRond ? getal(12) : 0);
        this.meting.venster = Math.max(getal(5), getal(7), getal(9)) - begin;
        this.meting.metRond = metRond;
        if (!metSchaduw && !metRond) { this.meting.gpu = heel; this.bijGpuTijd?.(heel); } }
      T.b.unmap(); T.vrij = true;
    }).catch(() => { T.vrij = true; });
  }

  /** De plek in de wereld onder een punt van het scherm (0..1, vanaf linksboven), of null in de lucht. */
  async plekOp(x, y) {
    const { device } = this, G = GPUBufferUsage;
    if (!this.plekP) this.plekP = await device.createComputePipelineAsync({ layout: 'auto', compute: { module: device.createShaderModule({ code: '@group(0) @binding(0) var d: texture_depth_2d; @group(0) @binding(1) var<storage, read_write> u: array<f32>; @group(0) @binding(2) var<uniform> p: vec4f; @compute @workgroup_size(1) fn cs() { u[0] = textureLoad(d, vec2i(p.xy), 0); }' }), entryPoint: 'cs' } });
    const uit = this.buffer(16, G.STORAGE | G.COPY_SRC), lees = this.buffer(16, G.MAP_READ | G.COPY_DST), u = this.buffer(16, G.UNIFORM | G.COPY_DST), terug = omgekeerd(this.vp), [w, h] = this.inMaat;
    device.queue.writeBuffer(u, 0, Float32Array.of(Math.floor(x * w), Math.floor(y * h), 0, 0));
    const enc = device.createCommandEncoder(), c = enc.beginComputePass();
    c.setPipeline(this.plekP); c.setBindGroup(0, device.createBindGroup({ layout: this.plekP.getBindGroupLayout(0), entries: [{ binding: 0, resource: this.diepte.createView() }, { binding: 1, resource: { buffer: uit } }, { binding: 2, resource: { buffer: u } }] })); c.dispatchWorkgroups(1); c.end();
    enc.copyBufferToBuffer(uit, 0, lees, 0, 16);
    device.queue.submit([enc.finish()]);
    await lees.mapAsync(GPUMapMode.READ);
    const d = new Float32Array(lees.getMappedRange())[0];
    lees.unmap(); for (const b of [uit, lees, u]) b.destroy();
    if (d <= 0) return null;
    const p = keerPunt(terug, [x * 2 - 1, 1 - y * 2, d]);
    return [p[0] / p[3], p[1] / p[3], p[2] / p[3]];
  }

  /** Bytes op de videokaart die deze motor zelf vasthoudt (zonder texturen van het model). */
  get bytes() {
    return { vorm: this.paginaBuf.size, lijsten: this.blokBuf.size + this.zichtBuf.size + this.lijstBuf.size + this.lijstSchaduw.size, schaduw: S.SCHADUW ** 2 * 2 * S.KASKADES + (this.voet?.bytes || 0) + (this.veldBytes || 0), beeld: this.doelBytes, spiegel: this.vloer?.bytes || 0, lucht: this.luchtBytes || 0, rondom: (this.rond?.bytes || 0) + 6 * S.LAGEN * 256 * 256 * 1.33 * (this.formaat === 'rgba16float' ? 8 : 4) };
  }
}

function naarHalf(x) {
  if (x < 6e-5) return 0;
  const e = Math.floor(Math.log2(x));
  return ((e + 15) << 10) | Math.min(1023, Math.round((x / 2 ** e - 1) * 1024));
}

/** De nevel aan de horizon: de kleur van de lucht vlak erboven, als gemiddelde met twee golven rondom, zodat er geen wolk meer in te zien is.
 *  Komt in de onderste rij van het luchtbeeld. hoogte: de sinus van de hoek boven de horizon waar de kleur vandaan komt. */
function nevel(data, breed, hoog, hoogte) {
  const golven = (x) => { const a = (2 * Math.PI * x) / breed; return [1, Math.cos(a), Math.sin(a), Math.cos(2 * a), Math.sin(2 * a)]; };
  const midden = Math.round(breed / 4 - (Math.asin(hoogte) / Math.PI) * (breed / 2)), rijen = 9, deel = [0, 1, 2].map(() => [0, 0, 0, 0, 0]);
  for (let x = 0; x < breed; x++) for (let y = midden - 4, g = golven(x); y < midden - 4 + rijen; y++) {
    const v = data[y * breed + x], f = 2 ** ((v >>> 27) - 24);
    for (let k = 0; k < 3; k++) for (let j = 0; j < 5; j++) deel[k][j] += (((v >>> (9 * k)) & 511) * f * g[j] * (j ? 2 : 1)) / (breed * rijen);
  }
  for (let x = 0; x < breed; x++) {
    const g = golven(x), kleur = deel.map((d) => Math.max(1e-3, d.reduce((som, w, j) => som + w * g[j], 0))), E = Math.floor(Math.log2(Math.max(...kleur))) + 16;
    const [r, gr, b] = kleur.map((w) => Math.min(511, Math.round(w * 2 ** (24 - E))));
    data[(hoog - 1) * breed + x] = (r | (gr << 9) | (b << 18) | (E << 27)) >>> 0;
  }
}

/** De lucht en de rondom-beelden uit hdr.mjs: de logaritme van groen, met rood en blauw als verschil daarmee, en alles als verschil met het punt
 *  links ervan. Naar het deelexponentformaat van de videokaart. */
export function leesLicht(b) {
  const [breed, hoog, stap, laag] = new Int32Array(b.buffer, b.byteOffset, 4), n = breed * hoog, d = b.subarray(16), uit = new Uint32Array(n), l = [0, 0, 0];
  const M = Float64Array.from({ length: 8192 }, (_, i) => 2 ** ((i + laag) / stap));
  for (let y = 0; y < hoog; y++) for (let x = 0; x < breed; x++) {
    const i = y * breed + x;
    for (let k = 0; k < 3; k++) { const o = k * n + i, z = d[o] | (d[3 * n + o] << 8), s = (z >>> 1) ^ -(z & 1); l[k] = x ? l[k] + s : s; }
    const g = l[1], r = g + l[0], v = g + l[2];
    // de exponent hoort bij de felste kleur, de mantissen (9 bits) schuiven mee
    const E = Math.max(0, Math.min(31, Math.floor((Math.max(r, g, v) + laag) / stap) + 16)), f = 2 ** (24 - E), m = (q) => Math.min(511, Math.round(M[q] * f));
    uit[i] = (m(r) | (m(g) << 9) | (m(v) << 18) | (E << 27)) >>> 0;
  }
  return { breed, hoog, data: uit };
}
