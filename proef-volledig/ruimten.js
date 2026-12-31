// Wat ijzer, rails, tegels en stenen spiegelen achter het station: een rondom-beeld per ruimte, getekend met het model zelf en met de lucht, het licht en de lampen van nu.
// De beelden uit Blender (RONDOM in shaders.js) zijn op één ochtend gemaakt: 's nachts en in de regen stond er nog een perron in de zon in. Voor het spoor en het middenperron
// was er geen: de rails spiegelden de voorkant van het station, en het ijzer van het middenperron het eerste perron.
// Langs de perrons en het spoor loopt de plek van het beeld met je mee, in de tunnel ligt hij vast. Elk beeld wordt kant voor kant gemaakt, daarna van glad naar ruw gezet
// (KUBUS in shaders.js) en vloeit dan in. De vijf ruimten en één verplaatsbare kaart delen één wissellaag.
import { KUBUS_MAAT, MONSTERS } from './kubusfilter.js?v=mybj6n21';
import { wachtMetOmgeving, wisselMetFilter } from './spreiding.js?v=mybj6n21';
import { lokaalGewicht, zelfdeVak } from './plaatselijk.js?v=mybj6n21';
import { lichtstand, lichtverschil } from './reflecties.js?v=mybj6n21';
import { LAGEN, RUIMTEN, SPOOR, VLAK } from './shaders.js?v=mybj6n21';
import { camera, KANTEN } from './rondkijk.js?v=mybj6n21';
import { keer, omgekeerd, perspectief } from './wiskunde.js?v=mybj6n21';

const N = KUBUS_MAAT, MATEN = MONSTERS.length, DICHTBIJ = 0.05;
const OVER = 0.4;                   // s: zo lang vloeit een nieuw beeld in
const TEMPO = 45;                   // ms tussen twee stukken werk als er geen haast is
const OPNIEUW = { ver: 3, licht: 0.1, na: 8, elders: 0.4 };        // na zoveel meter lopen, zoveel stops ander licht of zoveel seconden (de wolken drijven); elders: stops, voor ruimten waar je niet bent
const HAAST = { ver: 12, licht: 0.5, elders: 2 };        // klopt er zoveel niet, dan elk beeld een stuk
const klem = (x, a, b) => Math.min(b, Math.max(a, x));
/** Waar het beeld van elke ruimte wordt gemaakt (m), bij dit oog. Op deze lijnen staat nergens een kolom, een trap of een muur: gemeten in botsen.bin. */
const PLEK = {
  perron: { hart: ([x]) => [klem(x, -150, 170), 2.4, -31] },
  tunnel: { hart: () => [2, -2, -32.5] },
  helling: { hart: () => [-8, -1.3, -26] },
  spoor: { hart: ([x]) => [klem(x, -150, 170), 0.9, (SPOOR.van + SPOOR.tot) / 2 + 0.45] },
  midden: { hart: ([x, , z]) => [klem(x, -150, 170), 2.4, z < -57.5 ? -62.5 : -52.5] },
};
const GEVEL = -15.1;                // m: hier begint het perron

/** Verkleint het getekende beeld tot een kant van de kubus, bij helderheid 1. Een kubus wordt van binnenuit bekeken: links en rechts draaien om. */
const KLAAR = VLAK + /* wgsl */`
@group(0) @binding(0) var<uniform> u: vec4f;        // beeldpunten van het getekende beeld en van deze kant, belichting
@group(0) @binding(1) var kleur: texture_2d<f32>;
@group(0) @binding(2) var lin: sampler;
@fragment fn fs(@builtin(position) p: vec4f) -> @location(0) vec4f {
  let w = clamp(vec2f(u.y - p.x, p.y) * u.x / u.y, vec2f(1.0), vec2f(u.x - 1.0));
  return vec4f(min(textureSampleLevel(kleur, lin, w / vec2f(textureDimensions(kleur)), 0.0).rgb, vec3f(60.0)) / u.z, 1.0);
}
`;

export class Ruimten {
  static async maak(motor, filter) {
    const x = new Ruimten(), { device, formaat } = motor, F = GPUTextureUsage, B = GPUBufferUsage, module = device.createShaderModule({ code: KLAAR }), maten = Math.log2(N) + 1;
    x.p = await device.createRenderPipelineAsync({ layout: 'auto', vertex: { module, entryPoint: 'vs' }, fragment: { module, entryPoint: 'fs', targets: [{ format: formaat }] }, primitive: { topology: 'triangle-list' } });
    x.glad = device.createTexture({ size: [N, N, 6], format: formaat, mipLevelCount: maten, usage: F.TEXTURE_BINDING | F.RENDER_ATTACHMENT | F.COPY_SRC });
    x.u = device.createBuffer({ size: 16, usage: B.UNIFORM | B.COPY_DST }); x.los = [x.glad, x.u];
    const werk = filter.voor(x.glad);
    x.halveer = werk.halveer.flat();
    x.ruwer = werk.ruwer;
    // per ruimte: waar het beeld is gemaakt, in welke laag het staat, hoeveel hemellicht er toen was, en het licht waarbij het klopte
    x.stand = RUIMTEN.map((naam, i) => ({ naam, i, hart: PLEK[naam].hart([0, 0, 0]), laag: LAGEN - RUIMTEN.length - 2 + i, hemel: 1, helder: null, op: 0 }));
    x.lokaal = { naam: 'lokaal', laag: LAGEN - 2, op: 0 };
    return Object.assign(x, { motor, bytes: N * N * 6 * 1.33 * (formaat === 'rgba16float' ? 8 : 4), vrij: LAGEN - 1, oud: null, over: 1, ronde: null, leeft: false, hemel: 1, vorige: performance.now(), laatst: 0 });
  }
  /** Voor Beeld in shaders.js. Een beeld van zonet telt mee met het hemellicht van nu, tot het nieuwe er is. Hoogstens vier keer zo
   *  licht: na een sprong van nacht naar dag zouden de lampen erin anders fel oplichten. */
  get gegevens() {
    const { stand, oud, over } = this, deel = (s) => Math.min(this.hemel / Math.max(s.hemel, 1e-7), 4), t = over * over * (3 - 2 * over);
    // Een laag wordt pas vrij als het bijbehorende beeld helemaal is
    // overgegaan. Tot de eerste opname zien we hier nog de gebakken versie.
    const was = oud && !oud.helder && oud.naam === 'midden' ? stand[0] : oud;
    const laag = was?.naam === 'spoor' && !was.helder ? 0 : was?.laag;
    return [...stand.flatMap((s) => [...s.hart, s.helder ? s.laag : -1]), ...(was ? [...was.hart, laag] : [0, 0, 0, 0]),
      oud ? oud.i : -1, t, 1, was?.helder ? deel(was) : -1, ...stand.map(deel), oud && !oud.helder ? 1 : 0, 0, 0];
  }
  // Deel de bestaande tussenbeelden met de vijf vaste ruimten. Een
  // onvolledige kubus mag nooit door de materiaalkleur heen verschijnen.
  schrijfPlaats(D) {
    const s = this.lokaal;
    if (!this.gewicht || !s.helder) return;
    D.set(s.vlak, 272);
    D[278] = this.gewicht;
    D[279] = Math.min(4, this.hemel / Math.max(1e-7, s.hemel));
    D.set([...s.hart, s.laag], 284);
  }
  /** In welke volgorde de beelden nodig zijn, en welke daarvan bij deze plek horen. */
  static volgorde([x, y, z]) {
    if (z > GEVEL) return [['perron', 'spoor', 'midden', 'helling', 'tunnel'], 0];
    if (y < 0.3) return [['tunnel', 'helling', 'perron', 'midden', 'spoor'], 4];
    const trap = x > -55 && x < 20;
    return z < (SPOOR.van + SPOOR.tot) / 2 ? [['midden', 'spoor', 'perron', 'helling', 'tunnel'], trap ? 5 : 3] : [['perron', 'spoor', 'midden', 'helling', 'tunnel'], trap ? 5 : 3];
  }
  /** Voor elk beeld, na de ruiten. bezig: die tekenden net al een kant. Geeft of er haast is. */
  stap(z, bezig, water = false) {
    const nu = performance.now(), dt = Math.min(0.1, (nu - this.vorige) / 1000), L = z.licht;
    this.wacht = false;
    this.vorige = nu; this.hemel = L.hemelVlak[1] * L.hemelDeel[1];
    const vak = this.motor.rond?.plaats, lokaal = this.lokaal, licht = lichtstand(L);
    const verschil = lichtverschil(licht, lokaal?.helder, 0.25);
    this.gewicht = lokaal ? lokaalGewicht(lokaal, z.oog, verschil, nu) : 0;
    if (this.motor.herstelt) return false;
    // Een ronde kost twaalf deelstappen. Beoordeel ook tijdens zo'n
    // ronde of de kijker alweer naar een ander perronvak is gesprongen.
    if (this.ronde) {
      const { s, hart } = this.ronde, doel = s === lokaal ? hart : PLEK[s.naam].hart(z.oog);
      if (s === lokaal && (!zelfdeVak(vak, this.ronde.vak) ||
          lichtverschil(licht, this.ronde.helder, 0.25) > 0.5)) this.ronde = null;
      if ((z.meteen && !this.sprong) || Math.hypot(doel[0] - hart[0], doel[2] - hart[2]) > HAAST.ver) this.ronde = null;
    }
    this.sprong = z.meteen;
    if (this.oud) { this.over = Math.min(1, this.over + dt / this.duur); if (this.over < 1) return false; this.vrij = this.oud.laag; this.oud = null; }
    // Geen kubus met een paar dagzijden en een paar nachtzijden na een
    // sprong. Bij doorlopende tijd de ronde afmaken om hongeren te vermijden.
    if (this.ronde && z.meteen && !z.loopt && lichtverschil(licht, this.ronde.helder) > 0.5) this.ronde = null;
    let r = this.ronde;
    if (!r) {
      const [namen, bij] = Ruimten.volgorde(z.oog);
      let beste = null;
      for (const [k, naam] of namen.entries()) {
        const s = this.stand.find((v) => v.naam === naam), hart = PLEK[naam].hart(z.oog), ver = Math.hypot(...hart.map((v, i) => v - s.hart[i])), stops = s.helder ? lichtverschil(licht, s.helder) : Infinity, hier = k < bij;
        const nodig = !this.leeft ? !s.helder || (hier && ver > HAAST.ver) : hier ? ver > OPNIEUW.ver || stops > OPNIEUW.licht || (z.kort && nu - s.op > OPNIEUW.na * 1000) : stops > OPNIEUW.elders;
        if (!nodig) continue;
        const haast = !this.leeft || (hier && ver > HAAST.ver) || stops > (hier ? HAAST.licht : HAAST.elders), punt = (haast ? 1e6 : 0) + (hier ? 1e3 * Math.max(ver / OPNIEUW.ver, stops / OPNIEUW.licht) : 0) + (nu - s.op) / 1000 - k * (haast ? 1e4 : 0);
        if (!beste || punt > beste.punt) beste = { punt, s, hart, haast, direct: hier && haast };
      }
      // Bezoeker bij een ruit op het plein. Laat bij draaien de scherpe
      // vlakken voorgaan. Geen eigen opnamen voor ieder gebouw tegelijk.
      if (vak && !z.meteen && !this.motor.rond.druk && z.oog[2] > 3 &&
          (!zelfdeVak(vak, lokaal) || verschil > 0.12 || (z.kort && nu - lokaal.op > 8000))) {
        if (!zelfdeVak(vak, this.kandidaat)) { this.kandidaat = vak; this.sinds = nu; }
        if (nu - this.sinds > 145) beste = { s: lokaal, hart: vak.hart, vak, haast: true, direct: !lokaal.helder || verschil > 0.5 };
      } else this.kandidaat = null;
      // Blijf bij een stilstaande kijker tekenen tot de wachttijd en
      // het invloeien van de kaart voorbij zijn, ook met stilgezet weer.
      if (!beste) return !!this.kandidaat || (!!lokaal.helder && nu - lokaal.op < 260);
      r = this.ronde = { ...beste, start: nu, helder: licht, hemel: this.hemel, belichting: z.belichting, k: 0 };
    }
    // De aanvullende kaart heeft maar één zichtbare laag. Laat vóór
    // de wissel de gewone omgevingskaart het ontbrekende deel overnemen.
    if (r.s === lokaal) this.gewicht *= Math.min(1, (6 + MATEN - 1 - r.k) / 8);
    if (bezig || (!r.haast && nu - this.laatst < TEMPO)) return r.haast;
    const delta = r.k < 6 ? lichtverschil(licht, r.helder, 0.25) : 0;
    if (r.direct && r.k < 6 && wisselMetFilter(z, r, nu, Math.max(delta, lichtverschil(licht, r.s.helder)))) {
      r.samen = this.wacht = true;
      return true;
    }
    if (r.k < 6 && wachtMetOmgeving(z, r, water, this.motor.rond?.kosten, nu, delta)) {
      this.wacht = true;
      return true;
    }
    this.laatst = nu;
    if (r.k < 6) this.teken(z, r); else this.zetRuwer(r.k - 6);
    // Een geruilde beurt terugwinnen met de laatste twee maten (16 en 8).
    // Alle zes kanten en filters staan in de wachtrij vóór de laagwissel.
    if (r.samen && r.k === 6 + MATEN - 2) {
      r.k++;
      this.zetRuwer(r.k - 6);
    }
    if (++r.k < 6 + MATEN) return r.haast;
    const { s } = r;
    if (s === lokaal) {
      // De huidige laag blijft leesbaar tot alle zes zijden en alle
      // ruwheden in de vrije laag staan. Gebruik de oude laag daarna opnieuw.
      const oud = s.laag;
      Object.assign(s, r.vak, { laag: this.vrij, hemel: r.hemel, helder: r.helder, op: nu });
      this.vrij = oud; this.ronde = null; this.gewicht = 0;
      return true;
    }
    // Ook bij haast blijft de overgang vloeiend, bijvoorbeeld halverwege
    // het middenperron waar het opnamepunt tien meter opschuift.
    this.oud = { ...s }; this.over = 0; this.duur = r.haast ? 0.18 : OVER;
    const laag = this.vrij;
    Object.assign(s, { hart: r.hart, laag, hemel: r.hemel, helder: r.helder, op: nu });
    this.ronde = null; this.leeft ||= this.stand.every((v) => v.helder);
    return r.haast;
  }
  teken(z, { hart, k, s, belichting }) {
    const { motor: m } = this, { device } = m, M = Math.min(2 * N, ...m.groot), P = perspectief(90, 1, DICHTBIJ), vp = keer(P, camera(KANTEN[k], hart)), enc = device.createCommandEncoder();
    m.tekenRond(enc, z, { vp, schud: vp, terug: omgekeerd(keer(P, camera(KANTEN[k], [0, 0, 0]))), oog: hart, maat: M, perRad: N / 2, belichting, binnen: false });
    device.queue.writeBuffer(this.u, 0, Float32Array.of(M, N, belichting, 0));
    this.pas(enc, this.p, [vlak(this.glad, k, 0)], device.createBindGroup({ layout: this.p.getBindGroupLayout(0), entries: [{ binding: 0, resource: { buffer: this.u } }, { binding: 1, resource: m.kleur.createView() }, { binding: 2, resource: m.lin }] }));
    device.queue.submit([enc.finish()]);
  }
  /** Van glad naar ruw, een maat per keer. Bij 0: de kleinere maten van het gladde beeld zelf. */
  zetRuwer(mip) {
    // Ook het filteren van de kubus bezet de beurt voor een vervroegde kaart.
    this.motor.opnameNr = this.motor.nr;
    const { motor: { device, rondom }, vrij } = this, enc = device.createCommandEncoder();
    const taken = mip ? this.ruwer(rondom, vrij, mip) : this.halveer;
    for (const { p, doelen, g } of taken) this.pas(enc, p, doelen, g);
    if (!mip) enc.copyTextureToTexture({ texture: this.glad }, { texture: rondom, origin: [0, 0, vrij * 6] }, [N, N, 6]);
    device.queue.submit([enc.finish()]);
  }
  pas(enc, p, doelen, g) {
    const e = enc.beginRenderPass({ colorAttachments: doelen.map((view) => ({ view, loadOp: 'clear', storeOp: 'store' })) });
    e.setPipeline(p); e.setBindGroup(0, g); e.draw(3); e.end();
  }
  weg() { for (const x of this.los) x.destroy(); }
}
const vlak = (t, laag, mip) => t.createView({ dimension: '2d', baseArrayLayer: laag, arrayLayerCount: 1, baseMipLevel: mip, mipLevelCount: 1 });
