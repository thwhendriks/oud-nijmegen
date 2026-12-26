// Waar zijn de muren van de hal open? Nagemeten in het model zelf: verandert de gevel, dan veranderen de openingen mee. Wat achter zo'n muur
// ligt en niet door een opening te zien is, tekent de kijker niet (dekVan en bedekt in web/volledig/wiskunde.js).
//
// Een muur ([[volledig.detail.muren]] in instellingen.toml) is een plak: haaks op een as van de tekening, met een plek en een halve dikte.
// Wat in die plak ligt en niet doorzichtig is telt als dicht, per vakje van 5 cm.
const VAKJE = 0.05, RUIM = 0.1;            // m: maat van een vakje, en zoveel ruimer telt een opening
const SAMEN = 4, NAAD = 3;                 // vakjes: openingen die dichter bij elkaar liggen zijn er een (roeden, glas in lood), en minder vakjes is een naad

export const doorzichtig = (info) => info.soort === 'glas' || info.mat === 'vitrage';

export class Muren {
  /** vloer: door een muur kijk je nergens onder de vloer van de hal door. Een muur die alleen binnen telt (het gewelf) is overal dicht. */
  constructor(lijst = [], vloer = 0) {
    this.muren = lijst.map((w) => {
      const diep = 'xyz'.indexOf(w.as), [u, v] = [0, 1, 2].filter((k) => k !== diep), [u0, u1, v0, v1] = w.vlak, onder = v === 2 ? Math.max(v0, vloer) : v0;
      const B = Math.round((u1 - u0) / VAKJE), H = Math.round((v1 - onder) / VAKJE);
      return { ...w, diep, u, v, u0, onder, B, H, dicht: w.binnen ? null : new Uint8Array(B * H) };
    });
  }

  /** Een groep erbij, in de maten van de kijker (y omhoog, z naar het plein toe). */
  teken(pos, idx) {
    const p = [[0, 0, 0], [0, 0, 0], [0, 0, 0]];
    for (let t = 0; t < idx.length; t += 3) {
      for (let i = 0; i < 3; i++) { const o = idx[t + i] * 3; p[i][0] = pos[o]; p[i][1] = -pos[o + 2]; p[i][2] = pos[o + 1]; }
      for (const m of this.muren) {
        const d = p.map((q) => q[m.diep]), lo = Math.min(...d), hi = Math.max(...d);
        if (!m.dicht || hi < m.plek - m.half || lo > m.plek + m.half || hi - lo > 2.4 * m.half) continue;       // ernaast, of hij steekt er dwars doorheen
        const [ax, bx, cx] = p.map((q) => (q[m.u] - m.u0) / VAKJE), [ay, by, cy] = p.map((q) => (q[m.v] - m.onder) / VAKJE);
        const opp = (bx - ax) * (cy - ay) - (cx - ax) * (by - ay);
        if (Math.abs(opp) < 1e-3) continue;
        const x0 = Math.max(0, Math.floor(Math.min(ax, bx, cx))), x1 = Math.min(m.B, Math.ceil(Math.max(ax, bx, cx)));
        const y0 = Math.max(0, Math.floor(Math.min(ay, by, cy))), y1 = Math.min(m.H, Math.ceil(Math.max(ay, by, cy)));
        for (let y = y0; y < y1; y++) for (let x = x0; x < x1; x++) {
          const X = x + 0.5, Y = y + 0.5, w0 = ((bx - X) * (cy - Y) - (cx - X) * (by - Y)) / opp, w1 = ((cx - X) * (ay - Y) - (ax - X) * (cy - Y)) / opp;
          if (w0 >= -1e-4 && w1 >= -1e-4 && w0 + w1 <= 1.0001) m.dicht[y * m.B + x] = 1;
        }
      }
    }
  }

  /** De muren met hun openingen: [van, tot, van, tot] in m langs de andere twee assen van de tekening, in de volgorde x, y, z. */
  metOpeningen() {
    return this.muren.map(({ as, plek, half, vlak, binnen = false, u0, onder, B, H, dicht }) => {
      const openingen = [];
      let ruim = dicht ? Uint8Array.from(dicht, (x) => 1 - x) : [];
      for (let n = 0; n < SAMEN && dicht; n++) {
        const r = ruim.slice();
        ruim.forEach((x, i) => { if (!x) return; const k = i % B; if (k) r[i - 1] = 1; if (k < B - 1) r[i + 1] = 1; if (i >= B) r[i - B] = 1; if (i < B * (H - 1)) r[i + B] = 1; });
        ruim = r;
      }
      for (let i = 0; i < ruim.length; i++) {
        if (!ruim[i]) continue;
        const werk = [i], d = [Infinity, -Infinity, Infinity, -Infinity];
        let tel = 0;
        ruim[i] = 0;
        while (werk.length) {
          const q = werk.pop(), x = q % B, y = (q - x) / B;
          if (!dicht[q]) { tel++; d[0] = Math.min(d[0], x); d[1] = Math.max(d[1], x + 1); d[2] = Math.min(d[2], y); d[3] = Math.max(d[3], y + 1); }
          for (const [r, ok] of [[q - 1, x > 0], [q + 1, x < B - 1], [q - B, y > 0], [q + B, y < H - 1]]) if (ok && ruim[r]) { ruim[r] = 0; werk.push(r); }
        }
        if (tel >= NAAD) openingen.push([u0 + d[0] * VAKJE - RUIM, u0 + d[1] * VAKJE + RUIM, onder + d[2] * VAKJE - RUIM, onder + d[3] * VAKJE + RUIM].map((x) => Math.round(x * 100) / 100));
      }
      return { as, plek, half, vlak, binnen, openingen };
    });
  }
}
