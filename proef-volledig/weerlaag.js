// Het levende weer in de kijker (#264): één toestand (weer.js) stuurt de lucht (lucht.js), het zonlicht en de schaduw, het weerkaatste licht
// (weerlicht.js), de spiegelbeelden en de mist. Deze module wordt pas opgehaald als het weer aangaat. Staat het uit, dan rekent de kijker als altijd.
import { makeEarthAtmosphere } from './lib/webgpu-sky-atmosphere.module.min.js?v=mybj6n21';
import { KLEUR, Lucht, Spiegels } from './lucht.js?v=mybj6n21';
import { leesLicht } from './motor.js?v=mybj6n21';
import { KubusFilter } from './kubusfilter.js?v=mybj6n21';
import { Ruimten } from './ruimten.js?v=mybj6n21';
import { Regen } from './regen.js?v=mybj6n21';
import { LAMP } from './shaders.js?v=mybj6n21';
import { GRENS, SOORTEN, WATER, dampkring, doorDampkring, glad, hemellichamen, meng2, natheid, plaatselijk, stand, stap as stapWeer, water, wind } from './weer.js?v=mybj6n21';
import { Weerlicht } from './weerlicht.js?v=mybj6n21';

const HELDER = [0.2126, 0.7152, 0.0722], lum = (v) => v[0] * HELDER[0] + v[1] * HELDER[1] + v[2] * HELDER[2], inp = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], klem = (x, a, b) => Math.min(b, Math.max(a, x)), graden = (x) => Math.cos((x * Math.PI) / 180);

const DROOG = { laag: 0, plas: WATER.plas / 2 };        // bij aanzetten staan er plassen zoals in het gebakken model; zonder regen drogen die op
const STRAAT = { regen: { laag: WATER.laag, plas: WATER.plas }, opklaring: { laag: WATER.laag * 0.6, plas: WATER.plas }, helder: { laag: 0, plas: 0 } };       // zo ligt de straat erbij als je dit weer kiest

const BAKTIJD = Date.parse('1937-02-06T10:15Z');        // de zon van het gebakken model

export class Weerlaag {
  /** haal(naam): een bestand uit data/, uitgepakt. telefoon: kleinere koepel. */
  static async maak({ motor, model, inhoud, haal, telefoon, onrustig, minder }) {
    const x = new Weerlaag(), { device } = motor, bak = inhoud.zon, zon0 = bak.richting.map((v) => v / Math.hypot(...bak.richting));
    // zo sterk is de zon buiten de dampkring, zodat hij bij de stand van de bak even fel is als daar
    const sterkte = (bak.sterkte * lum(bak.kleur)) / lum(doorDampkring(dampkring(makeEarthAtmosphere(), 1), stand(zon0).hoogte, 0.03));
    Object.assign(x, { motor, model, inhoud, onrustig, minder, zon0, straal: bak.kleur.map((k) => k * bak.sterkte), tijd: null, tempo: 0, doel: { ...SOORTEN.licht }, nu: { ...SOORTEN.licht }, door: 1, hemel: null, meteen: 2, sprong: 0, gemeten: -1e9, spiegel: null, uitvoer: new Float32Array(92), cpu: 0, water: { ...DROOG }, tel: 0, vlugTot: 0 });
    const beeld = async (n) => leesLicht(new Uint8Array(await haal(`spiegel_${n}.bin`)));
    const [lucht, weerlicht, buiten, plein, binnen, filter] = await Promise.all([Lucht.maak(device, { formaat: motor.beeldFormaat, beeldBuf: motor.beeldBuf, spiegelBuf: motor.spiegelBuf, sterkte, breed: telefoon ? 1280 : 2048 }), Weerlicht.maak({ motor, info: inhoud.weer, haal }), beeld('buiten'), beeld('plein'), beeld('binnen'), KubusFilter.maak(motor)]);
    Object.assign(x, { lucht, weerlicht, filter, spiegels: await Spiegels.maak(motor, lucht, [[0, buiten], [1, plein], [2, binnen]], { laag: 2, inhoud, weerlicht, lamp: LAMP }, filter), donker: model.donker.slice() });
    if (inhoud.weer.dak) x.regen = await Regen.maak(device, { beeldBuf: motor.beeldBuf, formaat: motor.schermFormaat, dak: new Uint8Array(await haal('weer_dak.bin')), info: inhoud.weer.dak });
    x.over = (pas, z) => x.leeft && x.regen?.teken(pas, { ...z, helder: x.hemel.map((v) => { const l = (v / Math.PI) * z.belichting; return l / (l + 0.2); }) });        // een druppel laat de lucht zien, zo licht als die op het scherm is
    x.ruimten = await Ruimten.maak(motor, filter); x.beeld = beeld;
    weerlicht.bijNieuw = () => onrustig(20);
    return x;
  }
  /** Neemt het licht over. Daarvoor moet het zonlicht van nu er zijn: await weerlicht.klaarVoor(zon). */
  begin() {
    const { model, motor } = this;
    model.donker.fill(0);                       // zonkant.mjs liet weg wat bij de zon van de bak geen schaduw geeft
    motor.weerlicht = this.weerlicht; motor.nieuweGroepen(); motor.ruimten = this.ruimten; motor.nieuweZon();
  }
  /** Zet tijd (Date, of null: de zon van de bak), soort weer of tempo (zoveel keer de echte snelheid; 0 is stil).
   *  ruw: het weer als getallen, zoals in SOORTEN. dek: van (halfbewolkt, of dit weer) bij 0 tot grijs bij 1. duur: na hoeveel seconden 63% van een verandering er is (zie stap in weer.js). */
  zet({ tijd, soort, ruw, tempo, dek, van = SOORTEN.licht, duur, meteen = true }) {
    if (duur) this.duur = duur;
    const was = +(this.tijd || BAKTIJD);
    if (tijd !== undefined) { this.tijd = tijd && new Date(tijd); if (this.tijd && Number.isNaN(+this.tijd)) this.tijd = null; }
    if (tempo !== undefined) { this.tempo = tempo; if (tempo && !this.tijd) this.tijd = new Date(BAKTIJD); }
    // schuift iemand door de dag, dan houden de lucht, het licht en de belichting de zon kort op de voet: anders wordt het beeld wit of zwart
    if (!meteen && Math.abs(+(this.tijd || BAKTIJD) - was) > 120000) this.vlugTot = performance.now() + 1500;
    if (SOORTEN[soort]) this.doel = { ...SOORTEN[soort] };
    if (ruw) this.doel = Object.fromEntries(Object.entries(GRENS).map(([k, [laag, hoog]]) => [k, klem(ruw[k], laag, hoog)]));
    if (dek !== undefined) this.doel = meng2(van, SOORTEN.zwaar, dek);
    // bij minder beweging ligt de straat er meteen zo bij: anders tekent een stil beeld door tot de laatste plas vol is
    if ((meteen || !this.leeft) && STRAAT[soort]) this.water = { ...STRAAT[soort] };
    if (meteen) { this.nu = { ...this.doel }; this.lucht.haast = 3; this.meteen = 2; this.sprong++; }
    if (meteen || tijd !== undefined || !this.leeft) this.onrustig(60);
  }
  get zon() { return this.tijd ? hemellichamen(this.tijd).zon.richting : this.zon0; }
  /** Hoe laat het in dit weer is, in minuten na middernacht, voor de klok op de luifel. Zonder gekozen tijd niets: dan wijst hij de tijd van nu. */
  get minuten() { return this.tijd ? Math.floor(plaatselijk(this.tijd)) : undefined; }
  get vlug() { return performance.now() < this.vlugTot; }
  get loopt() { return this.tempo > 0; }
  /** Beweegt er iets terwijl de zon stilstaat: wolken, regen, bladeren? Niet als iemand op zijn toestel om minder beweging vraagt. */
  get leeft() { return !this.minder?.matches; }
  get wolken() { const { lucht } = this; if (this.koepel !== lucht.welk || !this.paar) { this.koepel = lucht.welk; this.paar = lucht.tweeKoepels; } return this.paar; }
  /** Vallen er druppels en lopen er kringen door de plassen? Alleen waar iets beweegt telt het verleden kort mee (zie `kort` in STAPEL). */
  get valt() { return this.leeft && this.nu.regen > 0.05; }
  /** Een beeld verder. Geeft het licht voor de motor. */
  stap(dt, binnen = false, oog = null) {
    const c0 = performance.now(), { lucht, motor, inhoud, weerlicht, spiegels } = this, { device } = motor;
    if (this.tempo) this.tijd = new Date(+this.tijd + dt * 1000 * this.tempo);
    this.nu = stapWeer(this.nu, this.doel, dt, this.duur);
    const zon = this.zon, hoogte = stand(zon).hoogte, h = inhoud.hemel_vlak, weer = this.nu;
    // De wolken drijven op ware snelheid, ook als de tijd stilstaat. Loopt de tijd sneller, dan gaan ze mee, tot veertig keer.
    const haast = klem(this.tempo, 1, 40), { vlug } = this, dtLucht = this.leeft || this.tempo ? dt * haast : 0, anders = Object.keys(this.doel).some((k) => Math.abs(this.doel[k] - weer[k]) > 0.01 * Math.max(1, this.doel[k])), waait = wind(weer);
    lucht.zet(zon, weer, dtLucht); this.nachthemel(hoogte);
    const m = this.meet || lucht.licht, t = 1 - Math.exp(-dt * (vlug ? 8 : 1.5));
    this.hemel = (this.hemel || h).map((v, k) => v + (m.hemel[k] - v) * t); this.door += ((m.door ?? 1) - this.door) * t;
    const sin = Math.max(0, zon[1]), d = this.door, deel = this.hemel.map((v, k) => v / h[k]), zonKleur = lucht.zonKleur.map((v) => v * d);
    // gebouwen in een spiegelbeeld: hoeveel licht er nu op een liggend vlak valt, tegen toen
    const vlak = deel.map((_, k) => (this.hemel[k] + zonKleur[k] * sin) / (h[k] + this.straal[k] * this.zon0[1]));
    const nieuw = [...deel, ...vlak], oud = this.spiegel;
    // Na een sprong in tijd of weer moet het nieuwe spiegelbeeld er vlot zijn: anders staat er in een donkere hal nog daglicht in de ruiten
    const ver = !!oud && (inp(oud.zon, zon) < graden(3) || nieuw.some((v, k) => Math.abs(Math.log2((v + 1e-4) / (oud.licht[k] + 1e-4))) > 0.4) || Math.abs(oud.dek - weer.dek) > 0.2);
    if (vlug || anders || ver) this.spiegelHaast = true; else if (spiegels.klaar) this.spiegelHaast = false;
    // opnieuw als er iets verandert, en om de drie tellen, want de wolken drijven ook in een plas
    if (spiegels.klaar && !this.meteen && (!oud || this.spiegelNu || oud.raster !== weerlicht.laatst || inp(oud.zon, zon) < graden(0.4) || nieuw.some((v, k) => Math.abs(Math.log2((v + 1e-4) / (oud.licht[k] + 1e-4))) > 0.08) || Math.abs(oud.dek - weer.dek) > 0.05 || (this.leeft && weer.dek > 0.02 && c0 - oud.op > 3000))) { this.spiegel = { raster: weerlicht.laatst, zon, licht: nieuw, dek: weer.dek, op: c0 }; spiegels.begin(vlak, { hemel: this.hemel, straal: zonKleur, zon, hemel0: h, straal0: this.straal, zon0: this.zon0 }); }
    weerlicht.reken(zon, this.meteen ? Infinity : 3);

    const enc = device.createCommandEncoder();
    // Een nieuwe koepel als de wolken 100 m verder zijn, en lage wolken eerder: bij gewone wind om de 3 tot 8 s. Verandert het weer, of gaat de tijd snel, dan om de 1,5 s. Slaat het weer
    // om, dan om de 0,4 s
    const snel = Math.hypot(...waait.hoog) * haast;
    lucht.reken(enc, { deel: dtLucht || anders || vlug || lucht.vlot ? dt / (vlug || lucht.vlot ? 0.4 : anders ? 1.5 : klem((100 * lucht.hang.maat) / Math.max(snel, 0.1), 1.5, 8)) : 0 });
    // Het tempo hangt aan de klok en niet aan het aantal beelden: wie stilstaat krijgt er maar tien per seconde. Rustig 60 stukken per seconde, na een sprong 300
    spiegels.reken(enc, this.spiegelNu && !this.meteen ? Infinity : klem(Math.round(dt * (this.spiegelHaast ? 300 : 60)), 1, 24));
    if ((this.spiegelHaast && !spiegels.klaar) || motor.ruimteHaast) this.onrustig(3);
    if (!this.meteen) this.spiegelNu = false;
    device.queue.submit([enc.finish()]);
    if (c0 - this.gemeten > (vlug ? 80 : this.tempo || anders ? 250 : 1000) || this.meteen) {
      // Na een sprong in tijd of weer geldt de lucht pas als de hele koepel met de nieuwe zon is gerekend, en dan twee keer: de wolken vangen licht van de vorige meting.
      const { sprong } = this, af = lucht.rustig;
      this.gemeten = c0;
      lucht.meet().then((m) => {
        if (!m || sprong !== this.sprong) return;
        this.meet = m;
        if (this.meteen) { this.hemel = m.hemel; this.door = m.door; if (af && !--this.meteen) this.spiegelNu = true; this.onrustig(20); }
      });
    }

    this.water = water(this.water, weer, sin * d, dt); this.tel = this.leeft ? this.tel + dt : this.tel; this.regen?.zet(this.leeft ? dt : 0, weer, waait.grond);
    const nat = (this.nat = natheid(this.water, weer)), w = this.natGetekend;
    if (!w || Math.abs(w.stenen - nat.stenen) > 0.01 || Math.abs(w.plassen - nat.plassen) > 0.01) { this.natGetekend = nat; if (!this.leeft) this.onrustig(20); }        // leeft de lucht, dan telt het verleden al kort mee en volgt het beeld vanzelf
    const [bu, bi = bu] = [weerlicht.gegevens.subarray(0, 8), weerlicht.gegevens.subarray(8, 16)], mist = lucht.mistKleur;
    this.uitvoer.set([...zonKleur.map((v, k) => v / this.straal[k]), 1, ...deel, sin / this.zon0[1], 1, 1, 1, binnen ? 1 : 0, ...mist, weer.mist / 1000, ...bu, ...bi, ...LAMP, 0, nat.stenen, 2 * nat.plassen, this.leeft ? Math.min(1, weer.regen / 5) : 0, this.tel % 600]);
    // lampbollen in de natte straat: de acht dichtstbijzijnde. Overdag vallen ze weg tegen de lucht en kosten ze niets
    const { lampen } = inhoud.weer, lucht0 = lum(this.hemel);
    this.uitvoer.fill(0, 40);
    if (lampen && oog && lucht0 < 0.5 && nat.stenen + nat.plassen > 0.05) {
      const dicht = lampen.bollen.map((l) => [Math.hypot(l[0] - oog[0], l[2] - oog[2]), l]).sort((a, b) => a[0] - b[0]).slice(0, 8);
      this.uitvoer.set([...LAMP.map((v) => v * lum(lampen.gloed) * (1 - glad(lucht0, 0.25, 0.5))), dicht.length, ...dicht.flatMap((l) => l[1])], 40);
    }
    this.uitvoer.set([...lucht.schaduw, ...(this.leeft ? waait.grond : [0, 0]), this.tel, 0,
      ...this.straal, Math.max(0, inp(zon, this.zon0)) ** 4], 76);
    // Waar de zon precies door de wolken komt, rekent de videokaart per plek uit (wolkZon). Alleen mist geldt overal. d is het gemiddelde rond de zon, voor weerkaatst licht.
    const vrij = Math.exp((-weer.mist * 0.22) / Math.max(zon[1] + 0.02, 0.02)), opZon = lucht.zonKleur.map((v) => v * vrij);
    this.licht = { zon, zonDeel: opZon[0] > 1e-3 && (d > 1e-3 || weer.dek < 0.97) ? Math.max(d, 1e-3) : 0, zonKleur: opZon, zacht: 1 + 5 * (1 - d), grijs: 0, glans: 1, hemelDeel: deel, hemelVlak: h, zonVlak: lucht.zonKleur.map((v) => v * sin), lucht: [0, 1, 1, 1], weer: this.uitvoer };
    this.witter = 1 - 0.6 * (1 - glad(hoogte, 3, 19));       // bij een lage zon mag het beeld oranje of blauw blijven, in plaats van naar wit te trekken
    // Drijven de wolken gewoon, dan is een nieuwe koepel of langzaam ander weer geen reden om het hele beeld opnieuw te stapelen: de lucht telt zelf al kort mee (kort in pagina.js)
    if (this.loopt || this.meteen || weerlicht.doel || (!this.leeft && (!lucht.rustig || anders || !spiegels.klaar))) this.onrustig(3);
    this.cpu += (performance.now() - c0 - this.cpu) * 0.05;
    return this.licht;
  }
  /** De sterren (sterren.js) komen erbij zodra het schemert. Lukt dat niet, dan blijft het een nacht zonder sterren. */
  nachthemel(hoogte) {
    const { lucht, motor, sterren } = this;
    if (hoogte < -2) this.haaltSterren ??= import('./sterren.js?v=mybj6n21').then(({ Sterren }) => Sterren.maak(motor.device, { formaat: motor.beeldFormaat, beeldBuf: motor.beeldBuf, kleur: KLEUR, groepLucht: (p, k) => lucht.groepVoor(p, k, 1), sterkte: lucht.sterkte }))
      .then((s) => { if (!this.voorbij) { this.sterren = s; this.onrustig(20); } else s.weg(); }).catch((e) => console.warn('geen sterren:', e));
    sterren?.zet(this.tijd || new Date(BAKTIJD), hoogte, this.nu, lucht.nachtBoven, this.leeft ? this.tel : null);
  }
  get tekenLucht() { return [this.lucht.schermP, this.lucht.schermG0, this.lucht.schermGroep, this.lucht.schermS, this.sterren && ((p) => this.sterren.teken(p, this.lucht.welk))]; }
  get bytes() { return this.lucht.bytes + this.weerlicht.bytes + this.spiegels.bytes + this.filter.bytes + this.ruimten.bytes + (this.regen?.bytes || 0) + (this.sterren?.bytes || 0); }
  /** Ruimt alles op en zet de kijker terug zoals hij gebakken is. */
  weg() {
    const { motor, spiegels } = this, enc = motor.device.createCommandEncoder();
    spiegels.begin(null); spiegels.reken(enc, Infinity); motor.device.queue.submit([enc.finish()]);
    this.model.donker.set(this.donker); motor.weerlicht = null; motor.nieuweGroepen(); motor.ruimten = null; motor.nieuweZon();
    // de beelden uit Blender terugzetten, in de lagen waar die van nu in stonden
    motor.herstelt = (async () => { const n = ['perron', 'tunnel', 'helling']; await motor.maakKubussen(Object.fromEntries(await Promise.all(n.map(async (v) => [v, await this.beeld(v)]))), n); })().catch((e) => console.warn('de spiegelbeelden uit Blender zijn niet teruggezet', e)).finally(() => { motor.herstelt = null; this.onrustig(60); });
    spiegels.weg(); this.ruimten.weg(); this.filter.weg(); this.regen?.weg(); this.sterren?.weg(); this.voorbij = true; this.lucht.weg(); this.weerlicht.weg();
    this.onrustig(60);
  }
}
