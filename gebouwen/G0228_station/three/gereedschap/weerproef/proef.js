// De proef van ronde 1 (#264): hangt het weer om de ongewijzigde kijker heen. Niet bedoeld om te publiceren.
//   ?tijd=1937-06-21T04:30Z &soort=licht &tempo=600 (zoveel keer zo snel als echt)
import { Lucht } from './lucht.js';
import * as W from './weer.js';

const zoek = new URLSearchParams(location.search), pauze = (ms) => new Promise((r) => setTimeout(r, ms));
while (!window.__station?.klaar) await pauze(100);
const { motor, inhoud, model, onrustig, S, LICHT } = window.__station, { device } = motor;
const lum = (v) => v[0] * 0.2126 + v[1] * 0.7152 + v[2] * 0.0722;
// de sterkte van de zon buiten de dampkring, zo dat hij bij de stand van de bak even fel is als daar
const bak = inhoud.zon, bakStand = W.stand(bak.richting), basis = (await import('./lib/webgpu-sky-atmosphere.module.min.js')).makeEarthAtmosphere();
const sterkte = (bak.sterkte * lum(bak.kleur)) / lum(W.doorDampkring(basis, bakStand.hoogte, 0.03));
const lucht = await Lucht.maak(device, { formaat: motor.formaat, beeldBuf: motor.beeldBuf, sterkte, breed: +zoek.get('koepel') || (window.__station.KEUZE.naam === 'telefoon' ? 1280 : 2048) });
const oud = { teken: motor.teken.bind(motor), richt: motor.richtSchaduw.bind(motor), p: motor.luchtP, g0: motor.luchtG0, g1: motor.luchtG1, donker: model.donker.slice(), witter: LICHT.witter };

// Kandidaat B: mengt het raster naar de zon van nu, op de processor, en alleen de gevulde vakken. In alfa staat hoe licht het bij de zon van de bak was.
const raster = motor.raster && await (async () => {
  const m = await (await fetch('raster.json')).json(), d = await (await fetch('raster.bin')).arrayBuffer(), n = m.vakken, waar = new Uint32Array(d, 0, n);
  const std = m.standen.map((_, i) => new Uint8Array(d, n * 4 + i * n * 3, n * 3)), [X, Y, Z] = m.maat, rand = m.blok.map((x) => x + 1), { width: AB, height: AH, depthOrArrayLayers: AD } = motor.raster;
  // welk vak hoort bij elk punt van het beeld; een leeg vak in een blok krijgt een gevulde buur in dezelfde richting
  const vak = new Int32Array(X * Y * Z * 6).fill(-1); waar.forEach((w, i) => { vak[w] = i; });
  const zoek = (x, y, z, r) => { let beste = -1, dicht = 9; for (let i = -1; i < 2; i++) for (let j = -1; j < 2; j++) for (let k = -1; k < 2; k++) { const a = x + i, b = y + j, c = z + k, e = i * i + j * j + k * k; if (e < dicht && a >= 0 && b >= 0 && c >= 0 && a < X && b < Y && c < Z) { const w = vak[((a * Y + b) * Z + c) * 6 + r]; if (w >= 0) { beste = w; dicht = e; } } } return beste; };
  const punt = [], bron = [], grof = m.maat.map((x, k) => Math.ceil(x / m.blok[k])), tabel = new Uint8Array(grof[0] * grof[1] * grof[2] * 2).fill(255), BR = AB / rand[0];
  m.blokken.forEach(([bx, by, bz], nr) => {
    const t = (bx + grof[0] * (by + grof[1] * bz)) * 2; tabel[t] = nr & 255; tabel[t + 1] = nr >> 8;
    for (let r = 0; r < 6; r++) for (let z = 0; z < rand[2]; z++) for (let y = 0; y < rand[1]; y++) for (let x = 0; x < rand[0]; x++) {
      const w = zoek(bx * m.blok[0] + x, by * m.blok[1] + y, bz * m.blok[2] + z, r); if (w < 0) continue;
      punt.push((nr % BR) * rand[0] + x + AB * (r * rand[1] + y + AH * (Math.floor(nr / BR) * rand[2] + z))); bron.push(w);
    }
  });
  device.queue.writeTexture({ texture: motor.rasterBlok }, tabel, { bytesPerRow: grof[0] * 2, rowsPerImage: grof[1] }, grof);
  const P = Uint32Array.from(punt), Q = Uint32Array.from(bron), beeld = new Uint8Array(AB * AH * AD * 4);
  const los = Float32Array.from({ length: 256 }, (_, i) => 2 ** ((i / 255) * m.stops + m.onder)), log = (x) => Math.max(0, Math.min(255, Math.round(((Math.log2(x) - m.onder) / m.stops) * 255))), nu = std[m.nu], kleur = new Uint8Array(n * 3), wit = new Uint8Array(n);
  for (let i = 0; i < n; i++) wit[i] = log(0.2126 * los[nu[i * 3]] + 0.7152 * los[nu[i * 3 + 1]] + 0.0722 * los[nu[i * 3 + 2]]);
  // mengen van twee bytes op de log-schaal, zoals gewone getallen: de uitkomst hangt alleen van hun verschil af
  let laatst = null; const tijd = [];
  return { tijd, bytes: AB * AH * AD * 4 + grof[0] * grof[1] * grof[2] * 2, werk: d.byteLength + P.byteLength * 2 + beeld.byteLength, reken(zon) {
    if (laatst && zon.reduce((x, y, k) => x + y * laatst[k], 0) > Math.cos((0.25 * Math.PI) / 180)) return;
    laatst = zon; const t0 = performance.now();
    const rij = m.standen.map((x, i) => [Math.acos(Math.min(1, x.richting.reduce((q, y, k) => q + y * zon[k], 0))), i]).sort((x, y) => x[0] - y[0]), [a, b] = rij, t = a[0] / (a[0] + b[0]), A = std[a[1]], B = std[b[1]];
    const erbij = Float32Array.from({ length: 511 }, (_, v) => (Math.log2(1 - t + t * 2 ** (((v - 255) / 255) * m.stops)) / m.stops) * 255 + 0.5);
    for (let i = 0; i < n * 3; i++) kleur[i] = Math.max(0, A[i] + erbij[B[i] - A[i] + 255]);
    for (let i = 0; i < P.length; i++) { const p = P[i] * 4, q = Q[i] * 3; beeld[p] = kleur[q]; beeld[p + 1] = kleur[q + 1]; beeld[p + 2] = kleur[q + 2]; beeld[p + 3] = wit[Q[i]]; }
    device.queue.writeTexture({ texture: motor.raster }, beeld, { bytesPerRow: AB * 4, rowsPerImage: AH }, [AB, AH, AD]);
    tijd.push(performance.now() - t0);
  } };
})();
// eigen klok op de videokaart, los van die van de motor
const klok = motor.kan.has('timestamp-query') && { q: device.createQuerySet({ type: 'timestamp', count: 2 }), b: device.createBuffer({ size: 16, usage: GPUBufferUsage.QUERY_RESOLVE | GPUBufferUsage.COPY_SRC }), lees: [1, 2, 3, 4].map(() => ({ b: device.createBuffer({ size: 16, usage: GPUBufferUsage.MAP_READ | GPUBufferUsage.COPY_DST }), vrij: true })) };
const meting = { reken: [], beeld: [], schaduw: [], cpu: [], teken: [] };
const weer = {
  W, lucht, meting, sterkte, aan: true, raster: !!raster, tijd: new Date(zoek.get('tijd') || '1937-02-06T10:15Z'), doel: { ...W.SOORTEN[zoek.get('soort') || 'helder'] }, tempo: +zoek.get('tempo') || 0, zonVast: null, beelden: 90, door: 1, hemel: null, uitleg: {},
  zet({ tijd, soort, tempo, zon, raster: r, meteen = true }) {
    if (r !== undefined) weer.raster = r;
    if (tijd) { weer.tijd = new Date(tijd); weer.zonVast = null; } if (zon) weer.zonVast = zon;
    if (soort) { weer.doel = { ...W.SOORTEN[soort] }; if (meteen) weer.nu = { ...weer.doel }; }
    if (tempo !== undefined) weer.tempo = tempo;
    if (meteen) { lucht.haast = 3; weer.direct = 4; }
    onrustig(60);
  },
  uit() { weer.aan = false; Object.assign(motor, { luchtP: oud.p, luchtG0: oud.g0, luchtG1: oud.g1 }); model.donker.set(oud.donker); for (const c of motor.kaskades) c.nr = -1; onrustig(60); },
  weerAan() { weer.aan = true; model.donker.fill(0); for (const c of motor.kaskades) c.nr = -1; onrustig(60); },
};
weer.nu = { ...weer.doel };
window.__weer = weer; weer.info = () => ({ lucht: lucht.bytes, raster: raster?.bytes, werkgeheugen: raster?.werk, keren: raster?.tijd.length, ms: raster?.tijd.map((x) => +x.toFixed(2)).slice(0, 12) });

let vorig = performance.now(), schaduwNr = 0, schaduwBeeld = -99, laatst = 0, L = null;
function stap() {
  const nu = performance.now(), dt = Math.min(0.1, (nu - vorig) / 1000); vorig = nu;
  if (weer.tempo) weer.tijd = new Date(+weer.tijd + dt * 1000 * weer.tempo);
  weer.nu = W.stap(weer.nu, weer.doel, dt);
  const hl = weer.zonVast ? { zon: { ...W.stand(weer.zonVast), richting: weer.zonVast } } : W.hemellichamen(weer.tijd), zon = hl.zon.richting;
  lucht.zet(zon, weer.nu, dt * (weer.tempo ? Math.min(weer.tempo, 40) : 1));
  // de zon in de schaduwkaarten draait mee: hoogstens een kaart per beeld opnieuw
  // Loopt de tijd snel, dan is een kaart op de zes beelden genoeg: de zachte rand en het stapelen vangen de stapjes op.
  if (motor.nr - schaduwBeeld >= (weer.direct ? 1 : 6)) for (let i = 0; i < 3; i++) { const c = motor.kaskades[(schaduwNr + i) % 3]; if (c.nr >= 0 && c.zon && c.zon.reduce((s, x, k) => s + x * zon[k], 0) < Math.cos((weer.tempo ? 0.12 : 0.02) * Math.PI / 180)) { c.nr = -1; schaduwBeeld = motor.nr; schaduwNr = (schaduwNr + i + 1) % 3; break; } }
  if (nu - laatst > 250 || weer.direct) { laatst = nu; lucht.meet().then((m) => { if (!m) return; weer.meetNieuw = m; if (weer.direct) { weer.direct--; weer.hemel = m.hemel; weer.door = m.door; } onrustig(8); }); }
  const m = weer.meetNieuw || lucht.licht, t = 1 - Math.exp(-dt * 1.5);
  weer.hemel = (weer.hemel || m.hemel).map((x, k) => x + (m.hemel[k] - x) * t); weer.door += ((m.door ?? 1) - weer.door) * t;
  const h = inhoud.hemel_vlak, sin = Math.max(0, zon[1]), deel = weer.hemel.map((x, k) => x / h[k]), helder = lum(weer.hemel) / lum(h), d = weer.door;
  // laag licht: het beeld mag dan oranje of blauw blijven in plaats van naar wit te trekken
  const laag = 1 - W.glad(hl.zon.hoogte, 3, 19);
  LICHT.witter = oud.witter * (1 - 0.6 * laag);
  L = { zon, zonDeel: lucht.zonKleur[0] * d > 1e-3 ? d : 0, zonKleur: lucht.zonKleur.map((x) => x * d), zacht: 1 + 5 * (1 - d), grijs: 0, glans: helder, hemelDeel: deel, hemelVlak: h, zonVlak: lucht.zonKleur.map((x) => x * sin), lucht: [0, 1, 1, 1] };
  weer.uitleg = { ...W.stand(zon), hemel: weer.hemel, zonKleur: L.zonKleur, door: d, hemelDeel: deel };
}
// Welke blokjes een schaduw werpen verandert nauwelijks als de zon een paar graden draait: kiezen kost bijna 10 ms, dus dat hergebruiken.
const gekozen = [], kiesPassend = motor.kiesPassend.bind(motor), GRENS = Math.cos((4 * Math.PI) / 180);
motor.kiesPassend = (k, keus, grover) => {
  if (keus !== motor.keusS || !weer.aan || !weer.tempo) return kiesPassend(k, keus, grover);
  const nr = motor.kaskades.findIndex((c) => c === bezig), c = motor.kaskades[nr], g = gekozen[nr];
  if (g && g.maat === c.maat && Math.hypot(g.midden[0] - c.midden[0], g.midden[2] - c.midden[2]) < c.maat * 0.06 && g.zon.reduce((s, x, i) => s + x * c.zon[i], 0) > GRENS) { keus.lijst.set(g.lijst, keus.beginB * 2); keus.nB = g.nB; keus.nH = g.nH; keus.trek.length = 0; for (const x of g.trek) keus.trek.push(x); return; }
  kiesPassend(k, keus, grover);
  gekozen[nr] = { midden: [...c.midden], maat: c.maat, zon: c.zon, lijst: keus.lijst.slice(keus.beginB * 2, (keus.beginB + keus.nB) * 2), nB: keus.nB, nH: keus.nH, trek: keus.trek.slice() };
};
let bezig = null;
motor.richtSchaduw = (k, midden, maat, z) => { const zon = weer.aan && L ? L.zon : z; oud.richt(k, midden, maat, zon); motor.kaskades[k].zon = zon; };
motor.teken = (z) => { const c = performance.now(); teken(z); meting.teken.push(performance.now() - c); };
const plantenKies = motor.planten?.kies.bind(motor.planten);
if (plantenKies) motor.planten.kies = (...a) => { const c = performance.now(); plantenKies(...a); if (a[3]) (meting.planten ||= []).push(performance.now() - c); };
function teken(z) {
  if (!weer.aan) return oud.teken({ ...z, licht: { ...z.licht, zonVlak: z.licht.zonVlak } });
  const c0 = performance.now(); stap();
  const enc = device.createCommandEncoder(), T = klok && klok.lees.find((x) => x.vrij);
  lucht.reken(enc, { deel: 1 / weer.beelden, tijd: T ? { timestampWrites: { querySet: klok.q, beginningOfPassWriteIndex: 0, endOfPassWriteIndex: 1 } } : {} });
  if (T) { enc.resolveQuerySet(klok.q, 0, 2, klok.b, 0); enc.copyBufferToBuffer(klok.b, 0, T.b, 0, 16); T.vrij = false; }
  device.queue.submit([enc.finish()]);
  if (T) T.b.mapAsync(GPUMapMode.READ).then(() => { const t = new BigUint64Array(T.b.getMappedRange()); meting.reken.push(Number(t[1] - t[0]) / 1e6); T.b.unmap(); T.vrij = true; });
  Object.assign(motor, { luchtP: lucht.schermP, luchtG0: lucht.schermG0, luchtG1: lucht.schermGroep });
  meting.cpu.push(performance.now() - c0);
  if (raster && weer.raster) raster.reken(L.zon);
  bezig = motor.kaskades[z.schaduwKaart];
  oud.teken({ ...z, licht: L, witter: LICHT.witter, raster: raster && weer.raster ? +weer.raster : 0 });
  if (weer.tempo || !lucht.rustig) onrustig(3);
}

/** Meet de videokaart, om en om zonder weer, met stilstaande en met lopende zon: zo telt wat er verder op de computer gebeurt in alle drie even
 *  zwaar mee. De camera beweegt heel licht, anders valt de kijker stil. per: beelden per blok. */
weer.wissel = async (rondes = 4, per = 90, tempo = 600) => {
  const { loper } = window.__station, yaw = loper.yaw, vast = S.vast, uit = { zonder: [], stil: [], loopt: [] };
  S.vast = +zoek.get('schaal') || 0.75;
  const tik = () => new Promise(requestAnimationFrame), tijd = +weer.tijd;
  for (let r = 0; r < rondes; r++) for (const soort of r % 2 ? ['loopt', 'stil', 'zonder'] : ['zonder', 'stil', 'loopt']) {
    if (soort === 'zonder') weer.uit(); else if (!weer.aan) weer.weerAan();
    weer.tempo = soort === 'loopt' ? tempo : 0; weer.tijd = new Date(tijd);
    let v = 0;
    for (let i = -35; i < per; i++) {
      const r0 = meting.reken.length, d0 = motor.meting.delen, c0 = meting.teken.length;
      loper.yaw = yaw + Math.sin(i / 30) * 0.03; S.stil = 0; S.rust = false; onrustig(2); await tik();
      const nu = performance.now(); if (i >= 0) uit[soort].push({ ms: nu - v, gpu: motor.meting.gpu, reken: meting.reken.length > r0 ? meting.reken.at(-1) : null, schaduw: motor.meting.delen !== d0 ? motor.meting.delen.schaduw : null, teken: meting.teken.length > c0 ? meting.teken.at(-1) : null, beeld: motor.meting.delen.beeld }); v = nu;
    }
  }
  loper.yaw = yaw; S.vast = vast; weer.tempo = 0; if (!weer.aan) weer.weerAan();
  const rij = (a, k) => a.map((x) => x[k]).filter((x) => x !== null).sort((x, y) => x - y), med = (a) => a[a.length >> 1] ?? 0, gem = (a) => a.reduce((x, y) => x + y, 0) / (a.length || 1);
  return { ...Object.fromEntries(Object.entries(uit).map(([k, a]) => { const ms = rij(a, 'ms'), top = ms.slice(-Math.ceil(ms.length / 20)); return [k, { gpu: med(rij(a, 'gpu')), beeld: med(rij(a, 'beeld')), reken: gem(rij(a, 'reken')), schaduw: gem(rij(a, 'schaduw')), kaarten: rij(a, 'schaduw').filter((x) => x).length / rij(a, 'schaduw').length, cpu: med(rij(a, 'teken')), cpu95: rij(a, 'teken')[Math.floor(a.length * 0.95)] ?? 0, fps: 1000 / gem(ms), traag5: 1000 / gem(top) }]; })), planten: gem((meting.planten || []).slice(-60)), cpu: gem(meting.cpu.slice(-300)), uit: motor.uit, inMaat: motor.inMaat, bytes: lucht.bytes, raster: raster?.bytes || 0 };
};
/** Legt de volledig berekende lichtkaarten (waarheid.py) in het model. Daarna geeft zet({ raster: 2 }) de volledige berekening. */
weer.waarheid = async () => {
  const vlag = motor.effen([0, 255, 255, 255]), T = GPUTextureUsage, namen = [];
  for (const [naam, px] of await (await fetch('waar.json')).json()) {
    const i = motor.stof.findIndex((s) => s.naam === naam); if (i < 0) continue;
    const t = device.createTexture({ size: [px, px], format: 'rgba16float', usage: T.TEXTURE_BINDING | T.COPY_DST });
    device.queue.writeTexture({ texture: t }, await (await fetch(`waar_${naam}.bin`)).arrayBuffer(), { bytesPerRow: px * 8 }, [px, px]);
    const s = motor.stof[i], tx = window.__station.texturen, zicht = tx.zicht.bind(tx);
    motor.koppel(i, { zicht: (n) => (n === s.lm ? t.createView() : n === s.lmZon ? vlag : zicht(n)) }); namen.push(naam);
  }
  onrustig(60); return namen;
};
weer.weerAan(); weer.zet({});
weer.klaar = true;
