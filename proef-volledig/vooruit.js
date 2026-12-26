// Haalt vast op wat je straks nodig hebt, terwijl de film speelt en terwijl je rondkijkt.
//
// Eerst alles rond het punt waar je begint, alle kanten op, dan de andere standpunten in de volgorde van de rij bovenaan. Wat je op dit
// moment nodig hebt gaat altijd voor.
//
// Past het hele model op de videokaart, zoals op een computer, dan gaat alles daar meteen heen, en komt daarna ook de rest. Een telefoon heeft
// daar geen geheugen voor. Die haalt het alleen naar de voorraad van de browser, op de schijf: kom je er, dan hoeft het niet meer van internet.
const pauze = (ms) => new Promise((ok) => setTimeout(ok, ms));

export class Vooruit {
  /** rond(punt) geeft { belang, dichtst } (Model.rondom), scherp(dichtst, punt) de texturen met hun maat (texturenBij in pagina.js). mag(baan) zegt of
   *  zoveel verzoeken tegelijk nu goed is, gehad(url) of de browser dat bestand al heeft. */
  constructor({ model, stroom, texturen, haal, punten, rond, scherp, drempel, mag, gehad }) {
    Object.assign(this, { model, stroom, texturen, haal, punten, rond, scherp, drempel, mag, gehad });
    this.banen = 12; this.klaar = false;
    this.rijen = punten.map(() => null); this.gedaan = new Set();       // per standpunt de bestanden, zodra ze uitgerekend zijn
    this.bij = 0;                    // zoveel standpunten zijn helemaal binnen
  }

  async start() {
    // Is er plek, dan gaan de texturen vanzelf: ze staan dan allemaal op hun lijstje (stap in texturen.js)
    if (this.texturen.past()) this.texturen.alles = true;
    for (const [i, punt] of this.punten.entries()) {
      while (!this.mag(0)) await pauze(60);
      this.rijen[i] = this.bestanden(punt);
      await this.haalOp(this.rijen[i]);
      this.bij = i + 1;
    }
    if (this.stroom.alles) await this.haalOp(this.stroom.deel.map((_, nr) => this.stroom.naam(nr)));
    this.klaar = true;
  }
  /** Wat je op dit punt nodig hebt, het belangrijkste eerst: [naam van het bestand] */
  bestanden(punt) {
    const { paginas } = this.model, { belang, dichtst } = this.rond(punt), uit = new Set();
    const wil = Array.from(belang.keys()).filter((p) => belang[p] > this.drempel && p >= this.stroom.vast).sort((a, b) => belang[b] - belang[a]);
    for (const p of wil) uit.add(this.stroom.naam(paginas[p][0]));
    if (!this.texturen.alles) for (const [naam, [maat, telt]] of [...this.scherp(dichtst, punt)].sort((a, b) => b[1][1] - a[1][1])) {
      const t = this.texturen.t.get(naam);
      if (t && telt) for (let k = t.k0 - 1; k >= Math.max(maat, t.ruim); k--) uit.add(this.texturen.naam(t, k));
    }
    return [...uit];
  }
  async haalOp(namen) {
    const rij = namen.filter((n) => !this.gedaan.has(n));
    await Promise.all(Array.from({ length: this.banen }, async (_, baan) => {
      for (;;) {
        while (rij.length && !this.mag(baan)) await pauze(baan ? 200 : 60);
        const naam = rij.shift();
        if (!naam) return;
        if (this.gedaan.has(naam)) continue;
        this.gedaan.add(naam);
        const nr = this.stroom.alles && /vorm_(\d+)/.exec(naam)?.[1];
        try { if (nr) await this.pagina(+nr); else if (!this.gehad(naam)) await this.haal(naam, { rustig: true, weg: true }); } catch (e) { console.warn('vooruit:', e.message || e); }
      }
    }));
  }
  async pagina(nr) {
    const [a, b] = this.stroom.deel[nr];
    for (let p = a; p <= b; p++) if (this.stroom.plek[p] < 0 && !this.stroom.bezig[p]) return this.stroom.neemOp(nr, null, true);
  }
}
