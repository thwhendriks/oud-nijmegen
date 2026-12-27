// Laat de videokaart geluid door een model volgen (klank.swift en klank.metal). Gebruikt door galm.mjs, dat de galm van de kijker maakt, en door de toetsen.
//
// Alles wat hier wordt gemaakt komt in een werkmap: het model zoals de videokaart het wil hebben (een paar honderd MB) en het gecompileerde programma.
// Die map kan daarna weg.
import { execFileSync, spawnSync } from 'node:child_process';
import { createHash } from 'node:crypto';
import { closeSync, copyFileSync, existsSync, mkdirSync, openSync, readFileSync, renameSync, statSync, writeFileSync, writeSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';

const HIER = dirname(fileURLToPath(import.meta.url));
export const B = 7, SECTOREN = 9;                    // toonhoogtes en windrichtingen, ook zo in klank.metal
/** Welk deel van het geluid gaat door deze stof heen, van alles wat niet wordt opgenomen? Bij de toonhoogte waar dat het meest is. 1: een gordijn, daar gaat alles doorheen. */
const vanzelf = (s) => s.hangt_los ? 1 : Math.max(...s.houdt_tegen_db.map((d, b) => { const door = 10 ** (-d / 10); return door / (door + 1 - s.neemt_op[b]); }));

/** Compileert klank.swift als dat nog niet gebeurd is. Geeft het pad van het programma. */
function programma(werk) {
  const prog = join(werk, 'klankprog'), bron = join(HIER, 'klank.swift');
  copyFileSync(join(HIER, 'klank.metal'), join(werk, 'klank.metal'));
  if (existsSync(prog) && statSync(prog).mtimeMs > statSync(bron).mtimeMs) return prog;
  const bouw = (extra) => spawnSync('swiftc', ['-O', ...extra, '-o', prog, bron, '-framework', 'Metal'], { encoding: 'utf8' });
  let r = bouw([]);
  if (r.status) {                                    // een fout in de Command Line Tools van Apple: een module staat er dubbel in (net als in volledig.sh)
    const map = '/Library/Developer/CommandLineTools/usr/include/swift', overlay = join(werk, 'overlay.yaml');
    writeFileSync(join(werk, 'leeg.modulemap'), '');
    writeFileSync(overlay, JSON.stringify({ version: 0, 'case-sensitive': 'false', roots: [{ type: 'directory', name: map, contents: [{ type: 'file', name: 'module.modulemap', 'external-contents': join(werk, 'leeg.modulemap') }] }] }));
    r = bouw(['-vfsoverlay', overlay, '-Xcc', '-ivfsoverlay', '-Xcc', overlay]);
  }
  if (r.status) throw new Error(`klank.swift is niet te compileren:\n${r.stderr}`);
  return prog;
}

/** instellingen: uit geluid.toml. groepen: geeft telkens opnieuw alle groepen { pos, idx, stof, op }. */
export function videokaart(werk, instellingen, groepen, { naam = 'vorm', stil = false } = {}) {
  mkdirSync(werk, { recursive: true });
  const { stof, lucht, banden } = instellingen, prog = programma(werk), vorm = join(werk, `${naam}.bin`);
  if (!existsSync(vorm)) {
    let punten = 0, driehoeken = 0;
    for (const g of groepen()) { punten += g.pos.length / 3; driehoeken += g.idx.length / 3; }
    const kop = Buffer.from(JSON.stringify({ punten, driehoeken })), n = Buffer.alloc(4), f = openSync(`${vorm}.half`, 'w');
    n.writeUInt32LE(kop.length + (-kop.length & 3)); writeSync(f, n); writeSync(f, Buffer.concat([kop, Buffer.alloc(-kop.length & 3, 32)]));
    const schrijf = (a) => { const b = Buffer.from(a.buffer, a.byteOffset, a.byteLength); for (let k = 0; k < b.length; k += 1 << 28) writeSync(f, b, k, Math.min(1 << 28, b.length - k)); };
    for (const { pos, op } of groepen()) { const p = new Float32Array(pos.length); for (let i = 0; i < pos.length; i++) p[i] = pos[i] + op[i % 3]; schrijf(p); }
    let van = 0;
    for (const { pos, idx } of groepen()) { const q = new Uint32Array(idx.length); for (let i = 0; i < idx.length; i++) q[i] = idx[i] + van; schrijf(q); van += pos.length / 3; }
    for (const { idx, stof: s } of groepen()) schrijf(new Uint8Array(idx.length / 3).fill(s));
    closeSync(f); renameSync(`${vorm}.half`, vorm);
  }
  const demping = lucht.demping_db_per_km.map((x) => (x / 1000) * Math.LN10 * 0.1);        // energie, per meter
  const stoffen = Object.values(stof).map((s) => ({ op: s.neemt_op, door: s.houdt_tegen_db ? s.houdt_tegen_db.map((d) => 10 ** (-d / 10)) : new Array(B).fill(0), strooi: s.strooit, laat: s.houdt_tegen_db ? vanzelf(s) : 0 }));
  const spullen = Object.values(instellingen.inrichting || {}).flatMap((d) => { const k = Object.keys(stof).indexOf(d.stof); if (k < 0) throw new Error(`inrichting van "${d.stof}": die stof staat niet in geluid.toml`); return d.dozen.flatMap(([van, tot]) => [...van, d.m2_per_m3, ...tot, k]); });
  const draai = (taken) => {
    writeFileSync(join(werk, 'opdracht.json'), JSON.stringify({ taken, stoffen }));
    execFileSync(prog, [vorm, join(werk, 'opdracht.json'), werk], { stdio: ['ignore', 'ignore', stil ? 'pipe' : 'inherit'] });
  };
  return {
    demping,
    /** Wat raken losse stralen het eerst? stralen: Float32Array met per straal x, y, z, hoe ver, dx, dy, dz, 0. Geeft { t, stof, achter, n } per straal. */
    raak(stralen) {
      const los = 'los';
      writeFileSync(join(werk, `${los}_in.bin`), Buffer.from(stralen.buffer, stralen.byteOffset, stralen.byteLength));
      draai([{ soort: 'raak', naam: los, stralen: join(werk, `${los}_in.bin`) }]);
      const r = readFileSync(join(werk, `${los}.bin`)), f = new Float32Array(r.buffer, r.byteOffset, r.length / 4), u = new Uint32Array(f.buffer, f.byteOffset, f.length);
      return { aantal: f.length / 5, t: (i) => f[i * 5], stof: (i) => u[i * 5 + 1] & 255, achter: (i) => u[i * 5 + 1] >= 256, n: (i) => [f[i * 5 + 2], f[i * 5 + 3], f[i * 5 + 4]] };
    },
    /** De inhoud (m3) van de bol om elke plek, voor zover je hem vanaf het midden ziet. */
    ruimte(plekken) {
      const n = 384, S = new Float32Array(plekken.length * n * 8);
      if (!plekken.some((q) => q.bol)) return [];
      plekken.forEach(({ p, bol = 1 }, i) => { for (let k = 0; k < n; k++) { const h = 1 - (2 * k + 1) / n, r = Math.sqrt(1 - h * h), f = k * 2.39996323; S.set([...p, bol, r * Math.cos(f), h, r * Math.sin(f), 0], (i * n + k) * 8); } });
      const r = this.raak(S);
      return plekken.map(({ bol = 0 }, i) => { let s = 0; for (let k = 0; k < n; k++) { const t = r.t(i * n + k); s += (t < 0 ? bol : t) ** 3 / n; } return 4.18879 * s; });
    },
    /** Hoe klinkt het op deze plekken? plekken: [{ p, zone, bron, bol }]; bol: zie klank.metal. kaart: { zones (Uint8Array), N, van, cel, inhoud (m3 per zone) }. Een som die al eens
     *  gemaakt is komt van de schijf. */
    plekken(plekken, kaart, { stralen = 16384, rondes = 1, tijd = 6, vakV = 24, bakV = 0.005, bakL = 0.02, tot = vakV * bakV, bolstraal = 1, zaad = 1, grond = 0, grondstof = 0, schoon = 0, golf = true, genoeg = 0.02 } = {}) {
      const d = new DataView(new ArrayBuffer(plekken.length * 40)), ruim = this.ruimte(plekken), vakL = Math.round(tijd / bakL), Z = kaart.inhoud.length;
      plekken.forEach(({ p, zone, bron = p }, i) => { p.forEach((x, k) => d.setFloat32(i * 40 + k * 4, x, true)); d.setUint32(i * 40 + 12, zone, true); bron.forEach((x, k) => d.setFloat32(i * 40 + 16 + k * 4, x, true)); d.setFloat32(i * 40 + 28, plekken[i].bol || 0, true); d.setFloat32(i * 40 + 32, ruim[i] ? 1 / ruim[i] : 0, true); });
      const taak = { soort: 'plekken', spullen, inhoud: kaart.inhoud.map((v) => 1 / Math.max(v, 1e-3)),
        vast: { snelheid: lucht.snelheid_m_s, bakV, bakL, tot, verst: tijd * lucht.snelheid_m_s, bolstraal, doorgaan: 0.12, dun: 0.8, cel: kaart.cel, grond, vakV, vakL, zones: Z, stralen, rondes, zaad: zaad * 100000, grondstof, N: kaart.N, schoon, van: kaart.van, genoeg,
          lucht: demping, golf: banden.hz.map((hz) => (golf ? lucht.snelheid_m_s / hz / 2 : 0)) } };
      const merk = createHash('sha1').update(readFileSync(join(HIER, 'klank.metal'))).update(JSON.stringify([taak, stoffen, statSync(vorm).size])).update(Buffer.from(d.buffer)).update(kaart.zones).digest('hex').slice(0, 12), los = `plek_${merk}`, pad = join(werk, `${los}.bin`);
      if (!existsSync(pad)) {
        writeFileSync(join(werk, 'plekken.bin'), Buffer.from(d.buffer)); writeFileSync(join(werk, 'zones.bin'), kaart.zones);
        draai([{ ...taak, naam: 'half', plekken: join(werk, 'plekken.bin'), zones: join(werk, 'zones.bin') }]);
        renameSync(join(werk, 'half.bin'), pad);
      }
      return leesPlekken(pad, { aantal: plekken.length, rondes, vakV, vakL, bakV, bakL, tot, Z });
    },
  };
}

/** Leest wat het programma per luisterplek schreef; zie klank.metal voor wat er waar staat. */
export function leesPlekken(pad, { aantal, rondes, vakV, vakL, bakV, bakL, tot, Z }) {
  const r = readFileSync(pad), f = new Float32Array(r.buffer, r.byteOffset, r.length / 4), oL = 3 * B * vakV, oZ = oL + B * vakL, oF = oZ + B * Z, oK = oF + SECTOREN * (B + 3), lengte = oK + 7;
  const ruw = (i, ronde) => f.subarray((i * rondes + ronde) * lengte, (i * rondes + ronde + 1) * lengte);
  const deel = (u) => ({
    strooi: (b, v) => u[b * vakV + v], spiegel: (b, v) => u[(B + b) * vakV + v], eerst: (b, v) => u[(2 * B + b) * vakV + v], laat: (b, v) => u[oL + b * vakL + v], zone: (z, b) => u[oZ + z * B + b], ver: (s, b) => u[oF + s * (B + 3) + b],
    verKant: (s) => [0, 1, 2].map((k) => u[oF + s * (B + 3) + B + k]), kant: [0, 1, 2].map((k) => u[oK + k] / Math.max(u[oK + 3], 1e-20)), weg: u[oK + 4], kaatsen: u[oK + 5], meters: u[oK + 6],
    /** Het wegsterven op deze plek, in vakken van bakL: tot tijdstip tot (s) precies op de plek zelf, daarna gemiddeld in de bol of de zone eromheen. eerst: tel
     *  mee wat na een kaats aankomt. */
    rij: (b, eerst = true) => {
      const n = Math.round(bakL / bakV), uit = new Float64Array(vakL), k0 = Math.round(tot / bakL);
      for (let v = 0; v < vakL; v++) { if (v >= k0) uit[v] = u[oL + b * vakL + v]; else for (let k = 0; k < n; k++) { const q = v * n + k; if (q < vakV) uit[v] += u[b * vakV + q] + u[(B + b) * vakV + q] + (eerst ? u[(2 * B + b) * vakV + q] : 0); } }
      return uit;
    },
  });
  /** Het gemiddelde van alle rondes op plek i, met eventueel nog meer rondes uit een andere som. */
  const plek = (i, meer = []) => {
    const alle = [...Array.from({ length: rondes }, (_, q) => ruw(i, q)), ...meer];
    if (alle.length === 1) return deel(alle[0]);
    const som = new Float64Array(lengte);
    for (const u of alle) for (let k = 0; k < lengte; k++) som[k] += u[k] / alle.length;
    return deel(som);
  };
  return { pad, aantal, rondes, vakV, vakL, bakV, bakL, ruw, plek, ronde: (i, q) => deel(ruw(i, q)) };
}
