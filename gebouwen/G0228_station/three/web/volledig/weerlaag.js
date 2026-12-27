// Het levende weer in de kijker (#264): één toestand (weer.js) stuurt de lucht (lucht.js), het zonlicht en de schaduw, het weerkaatste licht
// (weerlicht.js), de spiegelbeelden en de mist. Deze module wordt pas opgehaald als het weer aangaat. Staat het uit, dan rekent de kijker als altijd.
import { makeEarthAtmosphere } from './lib/webgpu-sky-atmosphere.module.min.js';
import { Lucht, Spiegels } from './lucht.js';
import { leesLicht } from './motor.js';
import { Regen } from './regen.js';
import { SOORTEN, WATER, doorDampkring, glad, hemellichamen, meng2, natheid, stand, stap as stapWeer, water } from './weer.js';
import { Weerlicht } from './weerlicht.js';

const HELDER = [0.2126, 0.7152, 0.0722], lum = (v) => v[0] * HELDER[0] + v[1] * HELDER[1] + v[2] * HELDER[2], inp = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2], graden = (x) => Math.cos((x * Math.PI) / 180);
const LAMP = (() => { const k = [1.62, 0.92, 0.32], l = lum(k); return k.map((x) => x / l); })();        // gloeilicht, zoals in de bak

const DROOG = { laag: 0, plas: WATER.plas / 2 };        // bij aanzetten staan er plassen zoals in het gebakken model; zonder regen drogen die op
const STRAAT = { regen: { laag: WATER.laag, plas: WATER.plas }, opklaring: { laag: WATER.laag * 0.6, plas: WATER.plas }, helder: { laag: 0, plas: 0 } };       // zo ligt de straat erbij als je dit weer kiest

export class Weerlaag {
  /** haal(naam): een bestand uit data/, uitgepakt. telefoon: kleinere koepel. */
  static async maak({ motor, model, inhoud, haal, telefoon, onrustig }) {
    const x = new Weerlaag(), { device } = motor, bak = inhoud.zon, zon0 = bak.richting.map((v) => v / Math.hypot(...bak.richting));
    // zo sterk is de zon buiten de dampkring, zodat hij bij de stand van de bak even fel is als daar
    const sterkte = (bak.sterkte * lum(bak.kleur)) / lum(doorDampkring(makeEarthAtmosphere(), stand(zon0).hoogte, 0.03));
    Object.assign(x, { motor, model, inhoud, onrustig, zon0, straal: bak.kleur.map((k) => k * bak.sterkte), tijd: null, tempo: 0, doel: { ...SOORTEN.licht }, nu: { ...SOORTEN.licht }, door: 1, hemel: null, meteen: 2, sprong: 0, gemeten: -1e9, spiegel: null, delen: inhoud.weer.lampDeel || {}, uitvoer: new Float32Array(76), cpu: 0, water: { ...DROOG }, tel: 0 });
    const beeld = async (n) => leesLicht(new Uint8Array(await haal(`spiegel_${n}.bin`)));
    const [lucht, weerlicht, buiten, plein] = await Promise.all([Lucht.maak(device, { formaat: motor.formaat, beeldBuf: motor.beeldBuf, sterkte, breed: telefoon ? 1280 : 2048 }), Weerlicht.maak({ motor, info: inhoud.weer, haal }), beeld('buiten'), beeld('plein')]);
    Object.assign(x, { lucht, weerlicht, spiegels: await Spiegels.maak(motor, lucht, [[0, buiten], [1, plein]]), donker: model.donker.slice() });
    if (inhoud.weer.dak) x.regen = await Regen.maak(device, { beeldBuf: motor.beeldBuf, formaat: motor.schermFormaat, dak: new Uint8Array(await haal('weer_dak.bin')), info: inhoud.weer.dak });
    x.over = (pas, z) => x.regen?.teken(pas, { ...z, helder: x.hemel.map((v) => { const l = (v / Math.PI) * z.belichting; return l / (l + 0.2); }) });        // een druppel laat de lucht zien, zo licht als die op het scherm is
    weerlicht.bijNieuw = () => onrustig(20);
    return x;
  }
  /** Neemt het licht over. Daarvoor moet het zonlicht van nu er zijn: await weerlicht.klaarVoor(zon). */
  begin() {
    const { model, motor } = this;
    model.donker.fill(0);                       // zonkant.mjs liet weg wat bij de zon van de bak geen schaduw geeft
    motor.weerlicht = this.weerlicht; motor.groep0 = null; motor.nieuweZon();
  }
  /** Zet tijd (Date, of null: de zon van de bak), soort weer of tempo (zoveel keer de echte snelheid; 0 is stil). */
  zet({ tijd, soort, tempo, dek, meteen = true }) {
    if (tijd !== undefined) { this.tijd = tijd && new Date(tijd); if (this.tijd && Number.isNaN(+this.tijd)) this.tijd = null; }
    if (tempo !== undefined) { this.tempo = tempo; if (tempo && !this.tijd) this.tijd = new Date('1937-02-06T10:15Z'); }
    if (SOORTEN[soort]) this.doel = { ...SOORTEN[soort] };
    if (dek !== undefined) this.doel = meng2(SOORTEN.licht, SOORTEN.zwaar, dek);
    if (meteen && STRAAT[soort]) this.water = { ...STRAAT[soort] };
    if (meteen) { this.nu = { ...this.doel }; this.lucht.haast = 3; this.meteen = 2; this.sprong++; }
    this.onrustig(60);
  }
  get zon() { return this.tijd ? hemellichamen(this.tijd).zon.richting : this.zon0; }
  get loopt() { return this.tempo > 0; }
  /** Valt er regen, dan moet er elk beeld getekend worden. Maar het beeld eronder verandert niet, dus het stapelen gaat gewoon door (zie `kort` in STAPEL). */
  get valt() { return this.nu.regen > 0.05; }
  /** Een beeld verder. Geeft het licht voor de motor. */
  stap(dt, binnen = false, oog = null) {
    const c0 = performance.now(), { lucht, motor, inhoud, weerlicht, spiegels } = this, { device } = motor;
    if (this.tempo) this.tijd = new Date(+this.tijd + dt * 1000 * this.tempo);
    this.nu = stapWeer(this.nu, this.doel, dt);
    const zon = this.zon, hoogte = stand(zon).hoogte, h = inhoud.hemel_vlak, weer = this.nu;
    lucht.zet(zon, weer, this.tempo ? dt * Math.min(this.tempo, 40) : 0);
    const m = this.meet || lucht.licht, t = 1 - Math.exp(-dt * 1.5);
    this.hemel = (this.hemel || h).map((v, k) => v + (m.hemel[k] - v) * t); this.door += ((m.door ?? 1) - this.door) * t;
    const sin = Math.max(0, zon[1]), d = this.door, deel = this.hemel.map((v, k) => v / h[k]), zonKleur = lucht.zonKleur.map((v) => v * d);
    // gebouwen in een spiegelbeeld: hoeveel licht er nu op een liggend vlak valt, tegen toen
    const vlak = deel.map((_, k) => (this.hemel[k] + zonKleur[k] * sin) / (h[k] + this.straal[k] * this.zon0[1])), lampHal = this.delen.binnen ?? 0.5;
    const nieuw = [...deel, ...vlak], oud = this.spiegel;
    if (spiegels.klaar && !this.meteen && (!oud || this.spiegelNu || inp(oud.zon, zon) < graden(0.4) || nieuw.some((v, k) => Math.abs(Math.log2((v + 1e-4) / (oud.licht[k] + 1e-4))) > 0.08) || Math.abs(oud.dek - weer.dek) > 0.05)) { this.spiegel = { zon, licht: nieuw, dek: weer.dek }; spiegels.begin(vlak, { hemel: this.hemel, straal: zonKleur, zon, hemel0: h, straal0: this.straal, zon0: this.zon0 }); }
    weerlicht.reken(zon, this.meteen ? Infinity : 3);

    const enc = device.createCommandEncoder();
    lucht.reken(enc, { beelden: 90 });
    spiegels.reken(enc, this.spiegelNu && !this.meteen ? Infinity : 1);
    if (!this.meteen) this.spiegelNu = false;
    device.queue.submit([enc.finish()]);
    if (c0 - this.gemeten > 250 || this.meteen) {
      // Na een sprong in tijd of weer geldt de lucht pas als de hele koepel met de nieuwe zon is gerekend, en dan twee keer: de wolken vangen licht van de vorige meting.
      const { sprong } = this, af = lucht.rustig;
      this.gemeten = c0;
      lucht.meet().then((m) => {
        if (!m || sprong !== this.sprong) return;
        this.meet = m;
        if (this.meteen) { this.hemel = m.hemel; this.door = m.door; if (af && !--this.meteen) this.spiegelNu = true; this.onrustig(20); }
      });
    }

    this.water = water(this.water, weer, sin * d, dt); this.tel = (this.tel + dt) % 600; this.regen?.zet(dt, weer);
    const nat = (this.nat = natheid(this.water, weer)), w = this.natGetekend;
    if (!w || Math.abs(w.stenen - nat.stenen) > 0.01 || Math.abs(w.plassen - nat.plassen) > 0.01) { this.natGetekend = nat; this.onrustig(20); }
    const [bu, bi = bu] = [weerlicht.gegevens.subarray(0, 8), weerlicht.gegevens.subarray(8, 16)], mist = lucht.mistKleur;
    this.uitvoer.set([...zonKleur.map((v, k) => v / this.straal[k]), 1, ...deel, sin / this.zon0[1], ...deel.map((v) => lampHal + (1 - lampHal) * v), binnen ? 1 : 0, ...mist, weer.mist / 1000, ...bu, ...bi, ...LAMP, oog && this.regen?.onderDak(oog) ? 1 : 0, nat.stenen, 2 * nat.plassen, Math.min(1, weer.regen / 5), this.tel]);
    // lampbollen in de natte straat: de acht dichtstbijzijnde. Overdag vallen ze weg tegen de lucht en kosten ze niets
    const { lampen } = inhoud.weer, lucht0 = lum(this.hemel);
    this.uitvoer.fill(0, 40);
    if (lampen && oog && lucht0 < 0.5 && nat.stenen + nat.plassen > 0.05) {
      const dicht = lampen.bollen.map((l) => [Math.hypot(l[0] - oog[0], l[2] - oog[2]), l]).sort((a, b) => a[0] - b[0]).slice(0, 8);
      this.uitvoer.set([...LAMP.map((v) => v * lum(lampen.gloed) * (1 - glad(lucht0, 0.25, 0.5))), dicht.length, ...dicht.flatMap((l) => l[1])], 40);
    }
    this.licht = { zon, zonDeel: lucht.zonKleur[0] * d > 1e-3 ? d : 0, zonKleur, zacht: 1 + 5 * (1 - d), grijs: 0, glans: 1, hemelDeel: deel, hemelVlak: h, zonVlak: lucht.zonKleur.map((v) => v * sin), lucht: [0, 1, 1, 1], weer: this.uitvoer };
    this.witter = 1 - 0.6 * (1 - glad(hoogte, 3, 19));       // bij een lage zon mag het beeld oranje of blauw blijven, in plaats van naar wit te trekken
    if (this.loopt || !lucht.rustig || !spiegels.klaar || weerlicht.doel || Object.keys(this.doel).some((k) => Math.abs(this.doel[k] - weer[k]) > 0.01 * Math.max(1, this.doel[k]))) this.onrustig(3);
    this.cpu += (performance.now() - c0 - this.cpu) * 0.05;
    return this.licht;
  }
  get tekenLucht() { return [this.lucht.schermP, this.lucht.schermG0, this.lucht.schermGroep]; }
  get bytes() { return this.lucht.bytes + this.weerlicht.bytes + this.spiegels.bytes + (this.regen?.bytes || 0); }
  /** Ruimt alles op en zet de kijker terug zoals hij gebakken is. */
  weg() {
    const { motor, spiegels } = this, enc = motor.device.createCommandEncoder();
    spiegels.begin(null); spiegels.reken(enc, Infinity); motor.device.queue.submit([enc.finish()]);
    this.model.donker.set(this.donker); motor.weerlicht = null; motor.groep0 = null; motor.nieuweZon();
    spiegels.weg(); this.regen?.weg(); this.lucht.weg(); this.weerlicht.weg();
    this.onrustig(60);
  }
}
