// De texturen: eerst van alles een kleine maat (10 MB samen), daarna wat je van dichtbij ziet in de volle maat. Elke maat is een eigen bestand.
// Een vast budget houdt het geheugen van een telefoon in de hand: is dat vol, dan gaat eerst terug wat het minst telt voor zijn omvang. Past alles
// erin, zoals op een computer, dan komt daarna ook de rest.
import { zichtbaar } from './model.js?v=mybj6n21';

export class Texturen {
  constructor({ motor, inhoud, haal, werkers, budget, grootst = 0, bijNieuw }) {
    Object.assign(this, { motor, haal, werkers, budget, bijNieuw });
    const kan = motor.kan, soort = (nrs, ...f) => nrs.map((n, i) => [n, f[i] || f[0]]);
    // ETC1S past precies in ETC2 (halve byte per punt) en UASTC in ASTC; op een pc BC1 en BC7; anders gewoon rgba
    this.soort = {
      etc1s: kan.has('texture-compression-etc2') ? soort([0, 1], 'etc2-rgb8unorm', 'etc2-rgba8unorm') : kan.has('texture-compression-bc') ? soort([2, 3], 'bc1-rgba-unorm', 'bc3-rgba-unorm') : soort([13, 13], 'rgba8unorm'),
      uastc: kan.has('texture-compression-astc') ? soort([10, 10], 'astc-4x4-unorm') : kan.has('texture-compression-bc') ? soort([7, 7], 'bc7-rgba-unorm') : soort([13, 13], 'rgba8unorm'),
    };
    this.t = new Map(Object.entries(inhoud.texturen).map(([naam, [b, h, u, bytes, begin, plekB, eind, k0, nr, maten]]) => [naam, { naam, b, h, bytes, begin, plekB, eind, k0, nr, maten, nu: -1, wil: k0, belang: 0, bezig: false, gebruikt: 0, ruim: grootst ? Math.max(0, Math.ceil(Math.log2(Math.max(b, h) / grootst))) : 0 }]));
    this.gebruikers = new Map();
    motor.stof.forEach((s, i) => { for (const n of [s.kleur, s.nr, s.lm, s.lmZon, s.zijkaart?.kleur, s.zijkaart?.nr]) if (n) { if (!this.gebruikers.has(n)) this.gebruikers.set(n, []); this.gebruikers.get(n).push(i); } });
    // De twee kaarten van de halvloer zijn samen ruim 18 MB. Bij binnenkomst
    // eerst de volledige tekening op 1024 px (1,3 MB), ook bij vooruitladen.
    const vloer = motor.stof.find((s) => s.soort.halvloer);
    for (const naam of [vloer?.kleur, vloer?.nr]) {
      const t = this.t.get(naam);
      if (t) t.tussen = Math.max(0, Math.ceil(Math.log2(t.b / 1024)));
    }
    this.som = 0; this.onderweg = 0; this.opgehaald = 0;
    this.alles = false;              // haal ook op wat je nu niet ziet (vooruit.js)
    this.tekort = 0; this.nog = 0;   // hoeveel texturen in beeld scherper moeten, en hoeveel bytes dat nog is
  }
  zicht(naam) { return this.t.get(naam)?.zicht; }

  /** De kleine maten van alle texturen, een paar bestanden: de lucht en het licht buiten komen als eerste. */
  async begin(voortgang) {
    const alle = [...this.t.values()], stukken = [];
    for (const t of alle) (stukken[t.begin] ||= []).push(t);
    let klaar = 0;
    await Promise.all(stukken.map(async (s, i) => {
      const b = await this.haal(`data/begin_${i}.bin`);
      this.opgehaald += b.byteLength;
      await Promise.all(s.map(async (t) => {
        t.klein = b.slice(t.plekB, t.plekB + t.eind);
        try { const r = await this.werkers.doe({ taak: 'textuur', stukken: [[0, t.klein]], bytes: t.bytes, van: t.k0, tot: this.aantal(t), soort: this.soort }); await zichtbaar(); this.zet(t, t.k0, r); } catch (e) { console.warn('textuur:', t.naam, e.message); }
        klaar++; voortgang?.(klaar / alle.length);
      }));
    }));
  }
  aantal(t) { return new DataView(t.klein).getUint32(40, true); }

  zet(t, van, r) {
    // een nieuwe textuur met de fijnere maten erbij; de grovere worden op de videokaart overgezet
    const { device } = this.motor, srgb = !/_nr\.png$|^(lm|zon)_/.test(t.naam), formaat = r.formaat + (srgb ? '-srgb' : ''), blok = /astc|etc2|bc/.test(formaat) ? 4 : 1, per = /etc2-rgb8unorm|bc1/.test(formaat) ? 8 : blok === 4 ? 16 : 4;
    const b = Math.max(1, t.b >> van), h = Math.max(1, t.h >> van), n = r.aantal - van;
    const tex = device.createTexture({ size: [b, h], format: formaat, mipLevelCount: n, usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST | GPUTextureUsage.COPY_SRC });
    r.uit.forEach(([mb, mh, d], k) => {
      const bw = Math.ceil(mb / blok), bh = Math.ceil(mh / blok);
      device.queue.writeTexture({ texture: tex, mipLevel: k }, d, { bytesPerRow: bw * per, rowsPerImage: bh }, [bw * blok, bh * blok]);
    });
    if (t.tex && r.uit.length < n) this.neemOver(t, tex, van, blok, van + r.uit.length, r.aantal);
    this.ruil(t, tex, van, formaat, blok, per, r.aantal);
  }
  neemOver(t, tex, van, blok, eerste, tot) {
    const enc = this.motor.device.createCommandEncoder(), rond = (x) => Math.ceil(Math.max(1, x) / blok) * blok;
    for (let k = eerste; k < tot; k++) enc.copyTextureToTexture({ texture: t.tex, mipLevel: k - t.nu }, { texture: tex, mipLevel: k - van }, [rond(t.b >> k), rond(t.h >> k)]);
    this.motor.device.queue.submit([enc.finish()]);
  }
  ruil(t, tex, van, formaat, blok, per, aantal) {
    t.tex?.destroy();
    this.som -= t.groot || 0;
    t.groot = 0;
    for (let k = van; k < aantal; k++) t.groot += Math.ceil(Math.max(1, t.b >> k) / blok) * Math.ceil(Math.max(1, t.h >> k) / blok) * per;
    Object.assign(t, { tex, nu: van, formaat, blok, per, aantalMaten: aantal, zicht: tex.createView() });
    this.som += t.groot;
    this.bijNieuw?.(t);
  }
  naam(t, k) { return `data/beeld_${t.nr}_${k}.bin`; }
  /** Past alles op zijn scherpst in het budget? Na begin(). */
  past() { let s = 0; for (const t of this.t.values()) if (t.nu >= 0) s += this.omvang(t, Math.min(t.k0, t.ruim)); return s < this.budget; }
  /** Bytes op de videokaart vanaf maat k0. */
  omvang(t, k0) {
    if (!t.omvang) { t.omvang = [0]; for (let k = t.aantalMaten - 1; k >= 0; k--) t.omvang.unshift(t.omvang[0] + Math.ceil(Math.max(1, t.b >> k) / t.blok) * Math.ceil(Math.max(1, t.h >> k) / t.blok) * t.per); }
    return t.omvang[k0];
  }

  /** Welke maat is er nu nodig? nodig: Map van naam naar [maat (0 = vol), belang]. Haalt op wat ontbreekt en ruimt op wat te veel is. */
  stap(nodig, tegelijk = 4) {
    this.tekort = this.nog = 0;
    const er = [...this.t.values()].filter((t) => t.nu >= 0), wil = [];
    let som = 0;
    for (const t of er) {
      const n = nodig.get(t.naam);
      t.wil = this.alles ? Math.min(t.k0, t.ruim) : n ? Math.max(t.ruim, Math.min(t.k0, n[0])) : t.k0; t.belang = n ? n[1] : 0; t.af = 0;
      som += this.omvang(t, t.wil);
    }
    // Past het samen niet, dan gaat er telkens een maat af van wat het minst telt voor zijn omvang. Elke maat minder is twee keer zo
    // wazig, en telt dus dubbel. Wat er al staat blijft iets eerder staan: dat scheelt heen en weer halen.
    const kan = som > this.budget ? er.filter((t) => t.wil < t.k0) : [];
    while (som > this.budget) {
      let wie = null, laagst = Infinity;
      for (const t of kan) {
        if (t.wil >= t.k0) continue;
        const w = (t.belang * 2 ** t.af * (t.nu <= t.wil ? 1.3 : 1)) / (this.omvang(t, t.wil) - this.omvang(t, t.wil + 1));
        if (w < laagst) { laagst = w; wie = t; }
      }
      if (!wie) break;
      som -= this.omvang(wie, wie.wil) - this.omvang(wie, ++wie.wil); wie.af++;
    }
    const nu = performance.now();
    for (const t of er) {
      if (t.wil >= t.nu || t.later > nu) continue;
      const maat = nodig.has(t.naam) ? Math.max(t.wil, nodig.get(t.naam)[0]) : t.nu;
      if (maat < t.nu) { this.tekort++; for (let k = maat; k < t.nu; k++) this.nog += t.maten[k][1]; }
      if (!t.bezig) wil.push(t);
    }
    wil.sort((a, b) => b.belang * (b.nu - b.wil) - a.belang * (a.nu - a.wil));
    for (const t of wil) {
      if (this.onderweg >= (t.belang ? tegelijk : Math.min(4, tegelijk - 1))) break;
      let k = t.tussen && t.nu > t.tussen ? Math.max(t.wil, t.tussen) : t.wil;
      let bij = this.omvang(t, k) - t.groot;
      while (k < t.nu && this.som + this.beloofd() + bij > this.budget && !this.ruimOp(bij, t)) { k++; bij = this.omvang(t, k) - t.groot; }
      if (k < t.nu) this.haalOp(t, k, bij);
    }
  }
  beloofd() { let s = 0; for (const t of this.t.values()) s += t.beloofd || 0; return s; }
  ruimOp(bij, voor) {
    // wie heeft er meer dan nodig? Eerst wie het minst van belang is
    const kan = [...this.t.values()].filter((t) => t !== voor && !t.bezig && t.nu >= 0 && t.nu < t.wil).sort((a, b) => a.belang - b.belang);
    for (const t of kan) {
      if (this.som + this.beloofd() + bij <= this.budget) return true;
      const { device } = this.motor, tex = device.createTexture({ size: [t.b >> t.wil, t.h >> t.wil], format: t.formaat, mipLevelCount: t.aantalMaten - t.wil, usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST | GPUTextureUsage.COPY_SRC });
      this.neemOver(t, tex, t.wil, t.blok, t.wil, t.aantalMaten);
      this.ruil(t, tex, t.wil, t.formaat, t.blok, t.per, t.aantalMaten);
    }
    return this.som + this.beloofd() + bij <= this.budget;
  }
  async haalOp(t, k, bij) {
    t.bezig = true; t.beloofd = bij; this.onderweg++;
    try {
      const eind = t.nu, stukken = await Promise.all(t.maten.slice(k, eind).map(async ([plek], i) => [plek, await this.haal(this.naam(t, k + i), { rustig: !t.belang, vers: !!t.mis })]));
      this.opgehaald += stukken.reduce((s, [, d]) => s + d.byteLength, 0);
      const r = await this.werkers.doe({ taak: 'textuur', stukken: [[0, t.klein], ...stukken], bytes: t.bytes, van: k, tot: eind, soort: this.soort }, stukken.map(([, d]) => d));
      await zichtbaar();
      this.zet(t, k, r);
      t.mis = 0;
    } catch (e) { console.warn('textuur:', t.naam, e.message); t.mis = (t.mis || 0) + 1; t.later = performance.now() + 5000 * t.mis; } finally { t.bezig = false; t.beloofd = 0; this.onderweg--; }
  }
}
