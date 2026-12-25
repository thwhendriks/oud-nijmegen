// Rondkijken en lopen: dezelfde bediening, standpunten en botsingen als in de gewone kijker (kijker.js).
import { eenheid, glad, klem, lengte, meng, min, plus, rad, tussen } from './wiskunde.js';

export const OOG = 1.62;
const DOEL_FPS = 60, sleutel = (x, z) => x * 100003 + z;

/** Waar je kunt staan en waar je tegenaan loopt. d: botsen.bin (vlakken die omhoog kijken, daarna muren, in 1/S m). */
export class Vloer {
  constructor(buf, manifest) {
    const [nV, nM, S] = new Uint32Array(buf, 0, 3), d = Float32Array.from(new Int16Array(buf, 12), (x) => x / S);
    this.vloer = d.subarray(0, nV * 9); this.muur = d.subarray(nV * 9, (nV + nM) * 9);
    this.cel = 2; this.vakV = new Map(); this.vakM = new Map(); this.h = manifest.hal_three; this.k = manifest.kap_three;
    const leg = (bron, vakken, hoogstens) => {
      for (let i = 0; i < bron.length / 9; i++) {
        const o = i * 9, deel = (v) => Math.floor(v / this.cel), g = (f, k) => deel(f(bron[o + k], bron[o + 3 + k], bron[o + 6 + k]));
        const x0 = g(Math.min, 0), x1 = g(Math.max, 0), z0 = g(Math.min, 2), z1 = g(Math.max, 2);
        if ((x1 - x0 + 1) * (z1 - z0 + 1) > hoogstens) continue;
        for (let x = x0; x <= x1; x++) for (let z = z0; z <= z1; z++) { const s = sleutel(x, z); (vakken.get(s) || vakken.set(s, []).get(s)).push(i); }
      }
    };
    leg(this.vloer, this.vakV, 40000); leg(this.muur, this.vakM, 1e9);
  }
  hoogte(x, z, tot) {
    const lijst = this.vakV.get(sleutel(Math.floor(x / this.cel), Math.floor(z / this.cel))), t = this.vloer;
    let beste = -Infinity;
    for (const i of lijst || []) {
      const o = i * 9, ax = t[o], ay = t[o + 1], az = t[o + 2], bx = t[o + 3], by = t[o + 4], bz = t[o + 5], cx = t[o + 6], cy = t[o + 7], cz = t[o + 8];
      const d = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz);
      if (Math.abs(d) < 1e-9) continue;
      const l1 = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / d, l2 = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / d, l3 = 1 - l1 - l2;
      if (l1 < -2e-3 || l2 < -2e-3 || l3 < -2e-3) continue;
      const y = l1 * ay + l2 * by + l3 * cy;
      if (y <= tot && y > beste) beste = y;
    }
    return beste;
  }
  /** Afstand tot de eerste muur vanaf o in de vlakke richting r. Alleen de voorkant telt: zo raak je nooit vast in een muur. */
  muurAfstand(o, r, ver) {
    const gezien = new Set(), d = this.muur;
    let beste = Infinity;
    for (let t = 0; ; t += 0.25) {
      const s = Math.min(t, ver), k = sleutel(Math.floor((o[0] + r[0] * s) / this.cel), Math.floor((o[2] + r[2] * s) / this.cel));
      if (!gezien.has(k)) {
        gezien.add(k);
        for (const i of this.vakM.get(k) || []) {
          const q = i * 9, ax = d[q], ay = d[q + 1], az = d[q + 2], e1x = d[q + 3] - ax, e1y = d[q + 4] - ay, e1z = d[q + 5] - az, e2x = d[q + 6] - ax, e2y = d[q + 7] - ay, e2z = d[q + 8] - az;
          const px = -r[2] * e2y, py = r[2] * e2x - r[0] * e2z, pz = r[0] * e2y, det = e1x * px + e1y * py + e1z * pz;
          if (det < 1e-9) continue;
          const sx = o[0] - ax, sy = o[1] - ay, sz = o[2] - az, u = (sx * px + sy * py + sz * pz) / det;
          if (u < 0 || u > 1) continue;
          const qx = sy * e1z - sz * e1y, qy = sz * e1x - sx * e1z, qz = sx * e1y - sy * e1x, w = (r[0] * qx + r[2] * qz) / det;
          if (w < 0 || u + w > 1) continue;
          const a = (e2x * qx + e2y * qy + e2z * qz) / det;
          if (a >= 0 && a <= ver && a < beste) beste = a;
        }
      }
      if (t >= ver || beste <= t - this.cel) break;
    }
    return beste;
  }
  isBinnen([x, y, z]) { const h = this.h; return x > h.min[0] && x < h.max[0] && y > h.min[1] && y < h.max[1] && z > Math.min(h.min[2], h.max[2]) && z < Math.max(h.min[2], h.max[2]); }
  /** 0 buiten, 1 in de hal: het oog went in een paar tellen aan het donker. */
  binnenheid([x, y, z]) {
    const h = this.h;
    if (!(x > h.min[0] && x < h.max[0] && y < h.max[1])) return 0;
    return glad(Math.min(z - Math.min(h.min[2], h.max[2]), Math.max(h.min[2], h.max[2]) - z), -1.5, 3);
  }
  /** 0 open lucht, 1 onder de perronkap. */
  kapheid([x, y, z]) {
    const k = this.k;
    if (!k || y > k.max[1]) return 0;
    const zacht = (v, a, b, r) => glad(v, a - r, a + r) * (1 - glad(v, b - r, b + r));
    return zacht(x, k.min[0], k.max[0], 4) * zacht(z, k.min[2], k.max[2], 3);
  }
}

export const b2t = (v) => [v[0], v[2], -v[1]];          // Blender (z omhoog) naar de browser (y omhoog)
export function kijkNaar(van, naar) { const d = min(naar, van); return { yaw: Math.atan2(-d[0], -d[2]), pitch: Math.atan2(d[1], Math.hypot(d[0], d[2])) }; }
const kortste = (a, b) => { let d = (b - a) % (Math.PI * 2); if (d > Math.PI) d -= Math.PI * 2; if (d < -Math.PI) d += Math.PI * 2; return a + d; };
const zacht = (t) => (t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2);

export function standpunten(hal) {
  const zv = hal.z[0];
  return [
    { naam: 'Plein', pos: [-15, -58, 1.7], doel: [0, 0, 8.5], fov: 50 },
    { naam: 'Onder de luifel', pos: [-10.5, -8.6, 1.6], doel: [-2, -4.2, 3.3], fov: 62 },
    { naam: 'Topgevel', pos: [-30.5, -88, 1.7], doel: [0.5, -3, 16.8], fov: 16 },
    { naam: 'De hal', pos: [11.5, 2.2, zv + 1.6], doel: [-4, 9, 5.2], fov: 62, binnen: true },
    { naam: 'Loketten', pos: [-9.5, 8, zv + 1.35], doel: [4, 9.3, 2.3], fov: 50, binnen: true },
    { naam: 'Voorwand', pos: [0.2, 8.6, zv + 1.65], doel: [0, 0.64, 11], fov: 64, binnen: true },
    { naam: 'Perron', pos: [24, 26, 2.4], doel: [0, 10, 9], fov: 58 },
    { naam: 'Onder de kap', pos: [-50, 25.5, 2.2], doel: [-10, 19, 4.6], fov: 52 },
    { naam: 'Naar de tunnel', pos: [-46.5, 25.6, 2.8], doel: [-22, 26, -0.6], fov: 56 },
    { naam: 'Van boven', pos: [-75, -105, 48], doel: [0, 4, 4], fov: 40 },
  ].map((s) => ({ ...s, oog: b2t(s.pos), ...kijkNaar(b2t(s.pos), b2t(s.doel)) }));
}

/** De bezoeker: plek, kijkrichting en beweging. */
export class Loper {
  constructor({ el, vloer, hal, plekOp, bijTik, bijZelf }) {
    Object.assign(this, { el, vloer, hal, plekOp, bijTik, bijZelf });
    this.pos = [0, 2, 0]; this.yaw = 0; this.pitch = 0; this.fov = 55;
    this.vlucht = null; this.vaart = { yaw: 0, pitch: 0 }; this.sleep = null; this.toetsen = new Set(); this.wakker = true;
    this.luister();
  }
  zet(s) { this.pos = [...s.oog]; this.yaw = s.yaw; this.pitch = s.pitch; this.fov = s.fov; this.vlucht = null; this.vaart = { yaw: 0, pitch: 0 }; this.wakker = true; }
  ga(s) {
    // van buiten naar binnen (of terug) loopt de beweging door de middelste deur, niet door de muur
    const h = this.hal, deur = [b2t([0, -12, 1.7]), b2t([0, h.y[0] - 3.4, h.z[0] + 1.62]), b2t([0, h.y[0] + 2, h.z[0] + 1.62])], a = this.vloer.isBinnen(this.pos), b = this.vloer.isBinnen(s.oog);
    this.vlieg([...(a === b ? [] : a ? [...deur].reverse() : deur), s.oog], s);
  }
  vlieg(punten, kijk) {
    const pad = [[...this.pos], ...punten], stukken = pad.slice(1).map((p, i) => lengte(min(p, pad[i]))), som = stukken.reduce((a, b) => a + b, 0);
    const start = { yaw: this.yaw, pitch: this.pitch, fov: this.fov };
    this.vlucht = { start, pad, stukken, som, t: 0, duur: klem(som / 6 + 0.6, 0.8, 4.5), lopen: !kijk, yaw: kijk ? kortste(start.yaw, kijk.yaw) : start.yaw, pitch: kijk?.pitch ?? start.pitch, fov: kijk?.fov ?? start.fov };
    this.vaart = { yaw: 0, pitch: 0 }; this.wakker = true;
  }
  stap(dt) {
    let beweegt = false;
    const v = this.vlucht;
    if (v) {
      v.t = Math.min(1, v.t + dt / v.duur);
      const s = zacht(v.t);
      let a = s * v.som, i = 0;
      while (i < v.stukken.length - 1 && a > v.stukken[i]) a -= v.stukken[i++];
      const y = this.pos[1];
      this.pos = tussen(v.pad[i], v.pad[i + 1], v.stukken[i] > 0 ? Math.min(1, a / v.stukken[i]) : 1);
      if (v.lopen) { const h = this.vloer.hoogte(this.pos[0], this.pos[2], y - 0.6); this.pos[1] = h > -1e8 ? meng(y, h + OOG, 1 - 0.65 ** (dt * DOEL_FPS)) : y; }
      else { this.yaw = meng(v.start.yaw, v.yaw, s); this.pitch = meng(v.start.pitch, v.pitch, s); this.fov = meng(v.start.fov, v.fov, s); }
      if (v.t >= 1) { this.vlucht = null; this.bijTik?.(null); }
      beweegt = true;
    }
    const T = this.toetsen;
    if (T.size) {
      const heeft = (...k) => (k.some((x) => T.has(x)) ? 1 : 0), voor = heeft('ArrowUp', 'w') - heeft('ArrowDown', 's'), opzij = heeft('d') - heeft('a');
      this.yaw += (heeft('ArrowLeft', 'q') - heeft('ArrowRight', 'e')) * dt * 1.4;
      if (voor || opzij) {
        const r = eenheid([-Math.sin(this.yaw) * voor + Math.cos(this.yaw) * opzij, 0, -Math.cos(this.yaw) * voor - Math.sin(this.yaw) * opzij]), naar = plus(this.pos, r, dt * 3.2);
        const knie = [this.pos[0], this.pos[1] - OOG + 0.55, this.pos[2]];
        if (this.vloer.muurAfstand(knie, r, dt * 3.2 + 0.35) === Infinity) {
          const h = this.vloer.hoogte(naar[0], naar[2], this.pos[1] - 0.6);
          if (h > -1e8) { naar[1] = meng(this.pos[1], h + OOG, 1 - 0.7 ** (dt * DOEL_FPS)); this.pos = naar; }
        }
      }
      this.bijZelf?.(); beweegt = true;
    }
    const q = this.vaart;
    if (!this.sleep && (Math.abs(q.yaw) > 1e-4 || Math.abs(q.pitch) > 1e-4)) {
      this.yaw += q.yaw * dt * 60; this.pitch = klem(this.pitch + q.pitch * dt * 60, -1.45, 1.45);
      const demp = 0.0025 ** dt;
      q.yaw *= demp; q.pitch *= demp; beweegt = true;
    }
    if (this.wakker) { this.wakker = false; beweegt = true; }
    return beweegt;
  }

  luister() {
    const { el } = this, vingers = new Map();
    let knijp = null;
    el.addEventListener('pointerdown', (e) => {
      try { el.setPointerCapture(e.pointerId); } catch { /* de vinger is al los */ }
      el.focus?.({ preventScroll: true });
      vingers.set(e.pointerId, [e.clientX, e.clientY]);
      if (vingers.size === 1) { this.sleep = { x: e.clientX, y: e.clientY, t: performance.now(), lx: e.clientX, ly: e.clientY, lt: performance.now(), bewogen: false }; this.vaart = { yaw: 0, pitch: 0 }; }
      else if (vingers.size === 2) { const [p, q] = [...vingers.values()]; knijp = { d: Math.hypot(p[0] - q[0], p[1] - q[1]), fov: this.fov }; this.sleep = null; }
    });
    el.addEventListener('pointermove', (e) => {
      if (!vingers.has(e.pointerId)) return;
      vingers.set(e.pointerId, [e.clientX, e.clientY]);
      if (knijp && vingers.size === 2) { const [p, q] = [...vingers.values()]; this.fov = klem((knijp.fov * knijp.d) / Math.max(20, Math.hypot(p[0] - q[0], p[1] - q[1])), 14, 80); this.wakker = true; return; }
      const s = this.sleep;
      if (!s) return;
      if (!s.bewogen && Math.hypot(e.clientX - s.x, e.clientY - s.y) > 6) { s.bewogen = true; this.bijZelf?.(); }
      if (!s.bewogen) return;
      // het beeld volgt de vinger
      const perPx = rad(this.fov) / el.clientHeight, dx = (e.clientX - s.lx) * perPx, dy = (e.clientY - s.ly) * perPx, nu = performance.now(), dt = Math.max(8, nu - s.lt);
      this.yaw += dx; this.pitch = klem(this.pitch + dy, -1.45, 1.45);
      this.vaart = { yaw: (dx / dt) * 16, pitch: (dy / dt) * 16 };
      s.lx = e.clientX; s.ly = e.clientY; s.lt = nu;
      if (this.vlucht && !this.vlucht.lopen) this.vlucht = null;
      this.wakker = true;
    });
    const los = (e) => {
      if (!vingers.delete(e.pointerId)) return;
      if (vingers.size < 2) knijp = null;
      const s = this.sleep;
      if (s && !s.bewogen && e.type === 'pointerup' && performance.now() - s.t < 600) this.tik(e);
      if (s && performance.now() - s.lt > 60) this.vaart = { yaw: 0, pitch: 0 };
      if (!vingers.size) this.sleep = null;
    };
    el.addEventListener('pointerup', los); el.addEventListener('pointercancel', los);
    el.addEventListener('wheel', (e) => { e.preventDefault(); this.fov = klem(this.fov * Math.exp(e.deltaY * 0.0012), 14, 80); this.wakker = true; }, { passive: false });
    const KIES = ['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight', 'w', 'a', 's', 'd', 'q', 'e'], naam = (k) => (k.length === 1 ? k.toLowerCase() : k);
    addEventListener('keydown', (e) => { if (e.metaKey || e.ctrlKey || e.altKey || /^(INPUT|TEXTAREA|SELECT)$/.test(document.activeElement?.tagName)) return; if (KIES.includes(naam(e.key))) { this.toetsen.add(naam(e.key)); e.preventDefault(); } });
    addEventListener('keyup', (e) => this.toetsen.delete(naam(e.key)));
    addEventListener('blur', () => this.toetsen.clear());
  }

  /** Tikken om ergens heen te lopen: de plek komt uit de diepte van het beeld. */
  async tik(e) {
    const r = this.el.getBoundingClientRect(), p = await this.plekOp((e.clientX - r.left) / r.width, (e.clientY - r.top) / r.height);
    if (!p) return;
    let doel = p, h = this.vloer.hoogte(p[0], p[2], p[1] + 0.25);
    if (!(Math.abs(h - p[1]) < 0.3)) {
      // een muur of zuil: loop tot vlak ervoor
      doel = plus(p, eenheid([this.pos[0] - p[0], 0, this.pos[2] - p[2]]), 1.4);
      h = this.vloer.hoogte(doel[0], doel[2], Math.max(p[1] + 0.2, this.pos[1]));
      if (h < -1e8) return;
    }
    let oog = [doel[0], h + OOG, doel[2]];
    const heen = [oog[0] - this.pos[0], 0, oog[2] - this.pos[2]], ver = Math.min(60, lengte(heen)), richting = eenheid(heen);
    const muur = this.vloer.muurAfstand([this.pos[0], this.pos[1] - OOG + 0.55, this.pos[2]], richting, ver), tot = muur < Infinity ? muur - 0.6 : ver;
    if (tot < 0.3) return;
    if (tot < lengte(heen)) { const q = plus(this.pos, richting, tot); oog = [q[0], oog[1], q[2]]; }
    this.bijTik?.([oog[0], oog[1] - OOG, oog[2]]);
    this.vlieg([oog]); this.bijZelf?.();
  }
}
