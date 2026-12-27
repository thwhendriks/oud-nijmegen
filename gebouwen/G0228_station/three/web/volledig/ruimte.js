// Hoe klinkt het waar je staat? Twee bestanden uit gereedschap/geluid/:
//   - galm.bin: op ruim duizend plekken vooraf uitgerekend met het volledige model hoe lang en hoe sterk het nagalmt, uit welke richting, wat er van ver
//     binnenkomt en hoe luid elk ander deel van het station er klinkt. Tussen de plekken om je heen wordt gemengd. De eerste kaats zit er niet in:
//     die hangt af van hoe dicht je bij een muur staat, en gaat live;
//   - klank.bin: een grof rooster van het station om stralen doorheen te schieten. Daarmee zoekt de kijker live uit hoe een geluidsbron bij je aankomt:
//     rechtstreeks, door een deur of ruit, of om een hoek. Bronnen mogen bewegen, en er kunnen losse dozen in de weg staan, zoals een wagon.
//
// Dit bestand haalt niets op en gebruikt niets anders, zodat het zowel in een werker draait (onderaan) als in Node, voor de toetsen.
//
// Het rooster: blokjes van een halve meter. In een blokje waar iets in zit liggen een tot vier platen: een vlak (richting en plek) met een voor- en een
// achterkant, en een masker van 4 bij 4 hokjes dat zegt waar het dicht is.
const VAK = 4;
const STAP = 0.1;                // blokjes: zover mogen de vlakken van twee buurblokjes verspringen zonder dat er een kier ontstaat
const DUN = 0.8;                 // m: twee vlakken die dichter bij elkaar liggen zijn de voor- en achterkant van een wand
const OPEN = 1;                  // m: je loopt door dichte deuren en ruiten heen. Vanaf zo ver gaat zo'n deur voor je oren geleidelijk open
const LOS = 0.25;                // m: zo veel mag een bron in een muur zitten zonder dat die hem dempt, zoals een klok aan de wand

const tel1 = (v) => { v -= (v >>> 1) & 0x55555555; v = (v & 0x33333333) + ((v >>> 2) & 0x33333333); return (((v + (v >>> 4)) & 0x0f0f0f0f) * 0x01010101) >>> 24; };

/** Leest het uitgepakte bestand: kop in JSON met daarachter de tabellen. */
export function leesKlank(buf) {
  const n = new Uint32Array(buf, 0, 1)[0], kop = JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n))), T = { Uint8Array, Int8Array, Int16Array, Uint16Array, Uint32Array }, uit = {};
  for (const [naam, [soort, plek, aantal]] of Object.entries(kop.velden)) uit[naam] = new T[soort](buf, 4 + n + plek, aantal);
  return { kop, ...uit };
}

const VERST = 24;                // zo veel dubbele blokjes slaat een straal hoogstens in een keer over
/** Hoe ver is het vanaf elk dubbel blokje (twee bij twee bij twee) tot het dichtstbijzijnde waar iets in zit? In dubbele blokjes; schuin telt als een.
 *  Zo kan een straal lege ruimte overslaan. */
function afstanden(bezet, NX, NY, NZ) {
  const X = NX / 2, Y = NY / 2, Z = NZ / 2, D = new Uint8Array(X * Y * Z).fill(VERST), a = new Uint8Array(Math.max(X, Y, Z));
  for (let i = 0; i < bezet.length; i++) for (let v = bezet[i]; v; v &= v - 1) { const o = i * 32 + 31 - Math.clz32(v & -v), x = o % NX, r = (o - x) / NX, z = r % NZ; D[(((r - z) / NZ >> 1) * Z + (z >> 1)) * X + (x >> 1)] = 0; }
  // de afstand is het grootste van de drie verschillen. Dus as voor as: het kleinste van max(stappen, wat daar al stond)
  const rij = (van, stap, n) => {
    for (let i = 0; i < n; i++) a[i] = D[van + i * stap];
    for (let i = 0; i < n; i++) { let m = a[i]; for (let k = 1; k < m; k++) { const p = i >= k ? a[i - k] : VERST, q = i + k < n ? a[i + k] : VERST, w = p < q ? p : q; if (w < m) m = w > k ? w : k; } D[van + i * stap] = m; }
  };
  for (let k = 0; k < Y * Z; k++) rij(k * X, 1, X);
  for (let y = 0; y < Y; y++) for (let x = 0; x < X; x++) rij(y * X * Z + x, X, Z);
  for (let k = 0; k < X * Z; k++) rij(k, X * Z, Y);
  return D;
}

/** Het rooster, en de stralen erdoorheen. */
export function maakRuimte(buf) {
  const { kop, bezet, tel, richtingen, richting, plek, dik, masker, stof } = leesKlank(buf), { C, N: [NX, NY, NZ], van: [X0, Y0, Z0], live: banden, snelheid } = kop, G = stof.length / 2;
  const RX = new Float32Array(richtingen.length / 3), RY = RX.slice(), RZ = RX.slice(), DX = NX / 2, DZ = NZ / 2;
  for (let i = 0; i < RX.length; i++) { const [x, y, z] = richtingen.subarray(i * 3), l = Math.hypot(x, y, z); RX[i] = x / l; RY[i] = y / l; RZ[i] = z / l; }
  const B = banden.length, PLEK = kop.plek, D = afstanden(bezet, NX, NY, NZ), voor = new Uint32Array((bezet.length >> 2) + 1), begin = new Uint32Array((tel.length >> 3) + 1);
  // hoeveel blokjes er al waren, en hoeveel platen. Alleen om de vier en om de acht: het laatste stukje tellen we er bij een treffer bij. Dat scheelt 1,6 MB
  for (let i = 0, n = 0; i < bezet.length; i++) { if (!(i & 3)) voor[i >> 2] = n; n += tel1(bezet[i]); }
  for (let i = 0, n = 0; i < tel.length; i++) { if (!(i & 7)) begin[i >> 3] = n; n += tel[i]; }
  const gem = (r) => banden.map((b) => b.reduce((s, k) => s + r[k], 0) / b.length), S = kop.stoffen.length;
  const blijft = new Float32Array(S * B), strooit = Float32Array.from(kop.stoffen, (s) => s.strooi), tegen = new Float32Array(S * B), dempt = Float32Array.from(gem(kop.lucht), (x) => (x / 1000) * Math.LN10 * 0.1);      // energie; dempt: per meter lucht
  const laatDoor = new Uint8Array(S);
  kop.stoffen.forEach((s, i) => { blijft.set(gem(s.op).map((a) => 1 - a), i * B); if (s.tegen) { laatDoor[i] = 1; tegen.set(gem(s.tegen).map((d) => 10 ** (-d / 10)), i * B); } });
  const golf = banden.map((b) => snelheid / Math.exp(b.reduce((s, k) => s + Math.log(kop.banden[k]), 0) / b.length));

  // ---------------------------------------------------------------- een straal
  const raak = { t: 0, plaat: -1, stof: 0, rug: 0, nx: 0, ny: 0, nz: 0, doos: -1 };        // wat er geraakt is. nx, ny, nz: het vlak, naar de kant waar de straal vandaan kwam
  let dozen = [];

  /** Welke plaat in dit blokje raakt de straal het eerst, tussen tin en tuit? g: begin van de straal, in blokjes. langs: over welke as hij het
   *  blokje binnenkwam (-1: hij begint hier). */
  function inBlokje(o, x, y, z, gx, gy, gz, dx, dy, dz, tin, tuit, langs) {
    const w = o >>> 5, rx = gx - x - 0.5, ry = gy - y - 0.5, rz = gz - z - 0.5;
    let c = voor[w >> 2] + tel1(bezet[w] & ((1 << (o & 31)) - 1)); for (let i = w & ~3; i < w; i++) c += tel1(bezet[i]);
    let k = begin[c >> 3]; for (let i = c & ~7; i < c; i++) k += tel[i];
    let best = Infinity, wie = -1, kant = 1, zij = false;
    for (const eind = k + tel[c]; k < eind; k++) {
      const r = richting[k], nx = RX[r], ny = RY[r], nz = RZ[r], nd = nx * dx + ny * dy + nz * dz, s0 = nx * rx + ny * ry + nz * rz, v1 = plek[k] / PLEK, v0 = v1 - dik[k] / PLEK, si = s0 + nd * tin;
      let t, richel = false;
      if (langs >= 0 && v1 - v0 > STAP && si < v1 - STAP && si > v0 + STAP) { t = tin; richel = true; }      // hij komt van opzij een dikke muur in
      else if (nd < -1e-3) {                              // van voren
        if (s0 <= v1) continue;
        t = (v1 - s0) / nd;
        if (t > tuit - 0.02 / nd) continue;
        if (t < tin) { if (v1 - si > STAP) continue; t = tin; }
      } else if (nd > 1e-3) {                             // van achteren
        if (s0 >= v0) continue;
        t = (v0 - s0) / nd;
        if (t > tuit + 0.02 / nd) continue;
        if (t < tin) { if (si - v0 > STAP) continue; t = tin; }
      } else continue;
      if (t >= best) continue;
      const a = Math.abs(nx), b = Math.abs(ny), e = Math.abs(nz), as = a >= b && a >= e ? 0 : b >= e ? 1 : 2;
      const hx = gx + dx * t - x, hy = gy + dy * t - y, hz = gz + dz * t - z;
      let u = ((as === 0 ? hy : as === 1 ? hz : hx) * VAK) | 0, v = ((as === 0 ? hz : as === 1 ? hx : hy) * VAK) | 0;
      u = u < 0 ? 0 : u >= VAK ? VAK - 1 : u; v = v < 0 ? 0 : v >= VAK ? VAK - 1 : v;
      if (!(masker[k] & (1 << (v * VAK + u)))) continue;
      best = t; wie = k; kant = nd < 0 ? 1 : -1; zij = richel;
    }
    if (wie < 0) return false;
    raak.t = best * C; raak.plaat = wie; raak.stof = stof[kant > 0 ? wie : wie + G]; raak.rug = stof[kant > 0 ? wie + G : wie]; raak.doos = -1;
    if (zij) { raak.nx = langs === 0 ? -Math.sign(dx) : 0; raak.ny = langs === 1 ? -Math.sign(dy) : 0; raak.nz = langs === 2 ? -Math.sign(dz) : 0; }
    else { const r = richting[wie]; raak.nx = kant * RX[r]; raak.ny = kant * RY[r]; raak.nz = kant * RZ[r]; }
    return true;
  }

  /** Raakt de straal vanaf (px, py, pz) iets binnen ver meter? Wat staat daarna in raak. */
  function straal(px, py, pz, dx, dy, dz, ver) {
    const vast = rooster(px, py, pz, dx, dy, dz, ver), t = vast ? raak.t : ver;
    return dozen.length && tegenDoos(px, py, pz, dx, dy, dz, t) ? true : vast;
  }
  function rooster(px, py, pz, dx, dy, dz, ver) {
    const gx = (px - X0) / C, gy = (py - Y0) / C, gz = (pz - Z0) / C, ix = 1 / Math.abs(dx || 1e-12), iy = 1 / Math.abs(dy || 1e-12), iz = 1 / Math.abs(dz || 1e-12);
    let T = ver / C, t = 0, langs = -1;
    if (gx < 0 || gy < 0 || gz < 0 || gx >= NX || gy >= NY || gz >= NZ) {        // van buiten het rooster: begin op de rand
      const a = dx > 0 ? -gx * ix : (gx - NX) * ix, b = dy > 0 ? -gy * iy : (gy - NY) * iy, c = dz > 0 ? -gz * iz : (gz - NZ) * iz;
      const uit = Math.min((dx > 0 ? NX - gx : gx) * ix, (dy > 0 ? NY - gy : gy) * iy, (dz > 0 ? NZ - gz : gz) * iz);
      t = Math.max(a, b, c, 0) + 1e-4;
      if (t >= uit || t >= T) return grond(py, dy, ver);
      if (grond(py, dy, t * C)) return true;
    }
    let x = Math.min(NX - 1, Math.max(0, Math.floor(gx + dx * t))), y = Math.min(NY - 1, Math.max(0, Math.floor(gy + dy * t))), z = Math.min(NZ - 1, Math.max(0, Math.floor(gz + dz * t)));
    const sx = dx > 0 ? 1 : -1, sy = dy > 0 ? 1 : -1, sz = dz > 0 ? 1 : -1;
    let tx = (dx > 0 ? x + 1 - gx : gx - x) * ix, ty = (dy > 0 ? y + 1 - gy : gy - y) * iy, tz = (dz > 0 ? z + 1 - gz : gz - z) * iz;
    for (;;) {
      const d = D[((y >> 1) * DZ + (z >> 1)) * DX + (x >> 1)];
      if (d === 0) {
        const o = (y * NZ + z) * NX + x;
        if (bezet[o >>> 5] & (1 << (o & 31)) && inBlokje(o, x, y, z, gx, gy, gz, dx, dy, dz, t, Math.min(tx, ty, tz), langs)) return raak.t < ver;
      } else if (d > 1) {                                 // zo veel dubbele blokjes is het leeg, alle kanten op: sla ze over
        const xe = dx > 0 ? ((x >> 1) + d) * 2 : ((x >> 1) - d + 1) * 2, ye = dy > 0 ? ((y >> 1) + d) * 2 : ((y >> 1) - d + 1) * 2, ze = dz > 0 ? ((z >> 1) + d) * 2 : ((z >> 1) - d + 1) * 2;
        const ex = Math.abs(xe - gx) * ix, ey = Math.abs(ye - gy) * iy, ez = Math.abs(ze - gz) * iz;
        t = ex < ey ? (ex < ez ? ex : ez) : ey < ez ? ey : ez; langs = t === ex ? 0 : t === ey ? 1 : 2;
        if (t >= T) return false;
        x = t === ex ? (dx > 0 ? xe : xe - 1) : Math.floor(gx + dx * t); y = t === ey ? (dy > 0 ? ye : ye - 1) : Math.floor(gy + dy * t); z = t === ez ? (dz > 0 ? ze : ze - 1) : Math.floor(gz + dz * t);
        if (x < 0 || y < 0 || z < 0 || x >= NX || y >= NY || z >= NZ) return grond(py, dy, ver);
        tx = (dx > 0 ? x + 1 - gx : gx - x) * ix; ty = (dy > 0 ? y + 1 - gy : gy - y) * iy; tz = (dz > 0 ? z + 1 - gz : gz - z) * iz;
        continue;
      }
      if (tx < ty && tx < tz) { t = tx; tx += ix; x += sx; langs = 0; if (x < 0 || x >= NX) return grond(py, dy, ver); }
      else if (ty < tz) { t = ty; ty += iy; y += sy; langs = 1; if (y < 0 || y >= NY) return grond(py, dy, ver); }
      else { t = tz; tz += iz; z += sz; langs = 2; if (z < 0 || z >= NZ) return grond(py, dy, ver); }
      if (t >= T) return false;
    }
  }
  /** Buiten het rooster ligt alleen een vlakke grond. */
  function grond(py, dy, ver) {
    if (dy > -1e-4 || py <= kop.grond[0]) return false;
    const t = (kop.grond[0] - py) / dy;
    if (t >= ver) return false;
    raak.t = t; raak.plaat = -1; raak.stof = raak.rug = kop.grond[1]; raak.doos = -1; raak.nx = raak.nz = 0; raak.ny = 1;
    return true;
  }
  /** Losse dozen die kunnen bewegen, zoals een wagon. doos: { midden, half, draai (rad, om de hoogte), stof }. */
  function tegenDoos(px, py, pz, dx, dy, dz, ver) {
    let wie = -1, as = 0, best = ver;
    for (let i = 0; i < dozen.length; i++) {
      const d = dozen[i], ax = px - d.m[0], ay = py - d.m[1], az = pz - d.m[2], o = [d.c * ax + d.s * az, ay, -d.s * ax + d.c * az], r = [d.c * dx + d.s * dz, dy, -d.s * dx + d.c * dz];
      let van = 1e-3, tot = best, k = -1;
      for (let q = 0; q < 3 && van < tot; q++) { const i1 = 1 / (r[q] || 1e-12), a = (-Math.sign(i1) * d.h[q] - o[q]) * i1, b = (Math.sign(i1) * d.h[q] - o[q]) * i1; if (a > van) { van = a; k = q; } if (b < tot) tot = b; }
      if (k >= 0 && van < tot) { best = van; wie = i; as = k; raak.nx = r[k] > 0 ? -1 : 1; }
    }
    if (wie < 0) return false;
    const d = dozen[wie], s = raak.nx;
    raak.t = best; raak.plaat = -1; raak.doos = wie; raak.stof = raak.rug = d.stof;
    raak.nx = as === 0 ? s * d.c : as === 2 ? -s * d.s : 0; raak.ny = as === 1 ? s : 0; raak.nz = as === 0 ? s * d.s : as === 2 ? s * d.c : 0;
    return true;
  }

  /** Wat komt er in een rechte lijn van a naar b? Vult door met het deel per toonhoogte dat door ruiten en deuren heen komt. Geeft 2 als de lijn vrij is, 1 als er
   *  iets voor zit waar geluid doorheen gaat, en 0 als het dicht is. Staat a vlak voor zo'n deur of ruit, dan telt die maar half: je loopt er zo doorheen. */
  const door = new Float32Array(B), hier = new Float32Array(B);
  function recht(ax, ay, az, bx, by, bz) {
    const x = bx - ax, y = by - ay, z = bz - az, d = Math.sqrt(x * x + y * y + z * z), dx = x / d, dy = y / d, dz = z / d;
    door.fill(1); hier.fill(1);
    let af = 0, wand = -1e9, uit = 2;
    for (let k = 0; k < 24 && d - af > LOS; k++) {
      if (!straal(ax + dx * af, ay + dy * af, az + dz * af, dx, dy, dz, d - af - LOS)) break;
      const s = raak.stof * B, r = raak.rug * B, ver = af + raak.t, deel = Math.min(1, (ver * Math.abs(raak.nx * dx + raak.ny * dy + raak.nz * dz)) / OPEN);
      if (!laatDoor[raak.stof] || !laatDoor[raak.rug]) { door.fill(0); return 0; }
      // voor- en achterkant van dezelfde wand tellen samen een keer: de zwaarste van de twee. Een ruit met vitrage erachter is in het rooster vaak een
      // plaat, met glas aan de ene en gordijn aan de andere kant: kijk dus altijd ook naar de rug
      if (ver - wand > DUN) { for (let b = 0; b < B; b++) { door[b] *= hier[b]; hier[b] = Math.min(tegen[s + b], tegen[r + b]) ** deel; } } else for (let b = 0; b < B; b++) hier[b] = Math.min(hier[b], Math.min(tegen[s + b], tegen[r + b]) ** deel);
      wand = ver; af = ver + 0.02; uit = 1;
    }
    for (let b = 0; b < B; b++) door[b] *= hier[b];
    return uit;
  }

  return { kop, B, golf, snelheid, dempt, raak, straal, recht, door, blijft, strooit, laatDoor,
    zetDozen(l) { dozen = l.map((d) => ({ m: d.midden, h: d.half, c: Math.cos(d.draai || 0), s: Math.sin(d.draai || 0), stof: kop.stoffen.findIndex((s) => s.naam === d.stof) })); } };
}

// ---------------------------------------------------------------- de galm
const VER = 9;                     // acht windrichtingen laag boven de horizon en de hemel; ook zo in gereedschap/geluid/klank.metal
const TESTEN = 20, MENG = 8;       // zoveel luisterplekken in de buurt worden bekeken, en zoveel tellen er mee
const RUIMTE = 9, VERSTE = 26;     // m: ligt de dichtstbijzijnde luisterplek verder dan zo, dan klinkt het steeds meer als in de open lucht, tot het tweede getal
const VEEL = 4;                    // een geluid gaat hoogstens om zoveel hoeken

/** Hoe lang duurt het tot het geluid 60 dB zachter is (s)? Gemeten waar het van 5 naar 25 dB onder het begin zakt. E: energie per stuk van tijden. */
export function nagalmtijd(E, tijden, van = 5, tot = 25) {
  const n = E.length, s = new Float64Array(n + 1);
  let T = 1;
  for (let keer = 0; keer < 4; keer++) {
    // wat er na het laatste stuk nog komt, volgt uit hoe hard het dan zakt
    const r = 10 ** ((-6 * (tijden[n] - tijden[n - 1])) / T); s[n] = (E[n - 1] * r) / (1 - r);
    for (let k = n; k--; ) s[k] = s[k + 1] + E[k];
    if (!(s[0] > 0)) return 0;
    const op = (d) => { const grens = s[0] * 10 ** (-d / 10); let k = 0; while (k < n - 1 && s[k + 1] >= grens) k++; const a = Math.log(s[k]), b = Math.log(Math.max(s[k + 1], s[k] * 1e-9)); return tijden[k] + ((tijden[k + 1] - tijden[k]) * (a - Math.log(grens))) / Math.max(a - b, 1e-9); };
    T = Math.max(0.02, (60 / (tot - van)) * (op(tot) - op(van)));
  }
  return T;
}

/** galm: galm.bin. R: uit maakRuimte. */
export function maakGalm(buf, R) {
  const { kop, plek, ruim, zone, buren, burental, verloop, kant, ver, verkant, elders } = leesKlank(buf), n = kop.aantal, Z = kop.zones, S = kop.schaal, B = R.B, T = kop.tijden.length - 1;
  const X = Float32Array.from(plek, (v) => v / S), wijd = Float32Array.from(ruim, (v) => v / 10);
  const dakVan = Float32Array.from(R.kop.stoffen, (s) => ({ golfplaat: 1, metaal: 0.63, dak: 0.63, glas: 0.63 })[s.naam] || 0);          // hoe hard een dak trommelt, naar wat erop ligt: [geluid.regendak] in geluid.toml
  const valtOp = R.kop.stoffen.map((s) => ({ gras: 1, grind: 1, water: 2 })[s.naam] || 0);             // de soorten druppels in klank.js
  // wie ziet wie: in het bestand staat elk paar een keer, hier van beide kanten, met de afstand
  const begin = new Uint32Array(n + 1), naar = new Uint16Array(buren.length * 2), lang = new Float32Array(buren.length * 2);
  {
    const vul = new Uint32Array(n), paar = (doe) => { for (let i = 0, k = 0; i < n; i++) for (let e = k + burental[i]; k < e; k++) doe(i, buren[k]); };
    paar((i, j) => { vul[i]++; vul[j]++; });
    for (let i = 0; i < n; i++) { begin[i + 1] = begin[i] + vul[i]; vul[i] = begin[i]; }
    paar((i, j) => { const l = Math.hypot(X[i * 3] - X[j * 3], X[i * 3 + 1] - X[j * 3 + 1], X[i * 3 + 2] - X[j * 3 + 2]); naar[vul[i]] = j; lang[vul[i]++] = l; naar[vul[j]] = i; lang[vul[j]++] = l; });
  }
  const CEL = 8, vakken = new Map(), sleutel = (x, z) => Math.floor(x / CEL) * 65536 + Math.floor(z / CEL);
  for (let i = 0; i < n; i++) { const s = sleutel(X[i * 3], X[i * 3 + 2]); (vakken.get(s) || vakken.set(s, []).get(s)).push(i); }

  /** Hoe goed zie je b vanaf a? 1: vrij. Vlak voor een deur of ruit loopt het op van 0 naar 1. */
  function zicht(ax, ay, az, bx, by, bz) {
    const r = R.recht(ax, ay, az, bx, by, bz);
    return r === 2 ? 1 : r ? Math.max(0, 1 + Math.log10(Math.max(R.door[B >> 1], 1e-9)) / 1.5) : 0;            // 15 dB minder: niet meer te zien
  }
  /** De luisterplekken om p heen die je vanaf daar ziet: wie = [nummer, gewicht (samen 1), afstand]. open: 1 als er geen plek in de buurt is, zoals hoog in
   *  de lucht. */
  function bij([x, y, z]) {
    const lijst = [], wie = [];
    for (let r = 1; r <= 3 && lijst.length < 3; r += 2) {
      lijst.length = 0;
      for (let a = -r; a <= r; a++) for (let b = -r; b <= r; b++) for (const i of vakken.get(sleutel(x + a * CEL, z + b * CEL)) || []) { const d = Math.hypot(X[i * 3] - x, X[i * 3 + 1] - y, X[i * 3 + 2] - z); if (d < VERSTE) lijst.push([d / wijd[i], i, d]); }
    }
    lijst.sort((a, b) => a[0] - b[0]);
    let som = 0, dicht = VERSTE;
    for (let k = 0; k < lijst.length && k < TESTEN && wie.length < MENG; k++) {
      const [f, i, d] = lijst[k];
      if (wie.length && f > 2) break;
      const g = ((d < 0.3 ? 1 : zicht(x, y, z, X[i * 3], X[i * 3 + 1], X[i * 3 + 2])) * (Math.max(0, 1 - f / 2) ** 2 + 1e-4)) / (0.4 + f);
      if (g > 0) { wie.push([i, g, d]); som += g; dicht = Math.min(dicht, d); }
    }
    for (const u of wie) u[1] /= som;
    return { wie, open: Math.max(0, (dicht - RUIMTE) / (VERSTE - RUIMTE)) };
  }

  // in het bestand staan de sterktes in stapjes van een deel van een dB, met 0 voor niets; hier meteen als energie
  const energie = ([van, stap]) => Float32Array.from({ length: 256 }, (_, v) => (v ? 10 ** ((van + stap * v) / 10) : 0)), LUID = energie(kop.db), LUIDVER = energie(kop.dbver);
  /** Hoe het klinkt op een plek: het gemiddelde van de luisterplekken eromheen (van bij). verloop: in dB, per stuk van kop.tijden. ver, per windrichting, en
   *  elders, per zone: energie. */
  function hier({ wie, open }) {
    const u = { verloop: new Float32Array(T * B), kant: new Float32Array(3), ver: new Float32Array(VER * B).fill(open), verkant: new Float32Array(VER * 3), elders: new Float32Array(Z * B), nagalm: new Float32Array(B) }, M = B >> 1;
    let laat = 1e-12; const verte = new Float32Array(VER).fill(1e-12);
    for (const [i, g_] of wie) {
      const g = g_ * (1 - open);
      let e = 0;
      for (let k = 0; k < T * B; k++) { const x = g * LUID[verloop[k * n + i]]; u.verloop[k] += x; if (k % B === M) e += x; }
      for (let k = 0; k < Z * B; k++) u.elders[k] += g * LUIDVER[elders[k * n + i]];
      for (let k = 0; k < VER * B; k++) u.ver[k] += g * LUIDVER[ver[k * n + i]];
      // een richting telt mee naar hoe sterk het geluid daar is
      laat += e; for (let k = 0; k < 3; k++) u.kant[k] += (e * kant[k * n + i]) / 15;
      for (let s = 0; s < VER; s++) { const x = g * LUIDVER[ver[(s * B + M) * n + i]]; verte[s] += x; for (let k = 0; k < 3; k++) u.verkant[s * 3 + k] += (x * verkant[(s * 3 + k) * n + i]) / 15; }
    }
    for (let k = 0; k < 3; k++) u.kant[k] /= laat;
    for (let k = 0; k < VER * 3; k++) u.verkant[k] /= verte[Math.floor(k / 3)];
    for (let b = 0; b < B; b++) u.nagalm[b] = nagalmtijd(Array.from({ length: T }, (_, k) => u.verloop[k * B + b]), kop.tijden);
    for (let k = 0; k < T * B; k++) u.verloop[k] = 10 * Math.log10(u.verloop[k] + 1e-12);
    return u;
  }

  // ---- de kortste weg door het station, vanaf het oor naar alle luisterplekken tegelijk (Dijkstra)
  const weg = new Float32Array(n), vorige = new Int16Array(n), hoop = new Int32Array(n * 4 + 64), hoopD = new Float32Array(n * 4 + 64);
  function wegen({ wie }) {
    weg.fill(Infinity);
    let m = 0;
    const erin = (d, i) => { let k = m++; while (k && hoopD[(k - 1) >> 1] > d) { hoop[k] = hoop[(k - 1) >> 1]; hoopD[k] = hoopD[(k - 1) >> 1]; k = (k - 1) >> 1; } hoop[k] = i; hoopD[k] = d; };
    for (const [i, , d] of wie) if (d < weg[i]) { weg[i] = d; vorige[i] = -1; erin(d, i); }
    while (m) {
      const d = hoopD[0], i = hoop[0], e = hoopD[--m], j = hoop[m];
      let k = 0;
      for (;;) { let c = 2 * k + 1; if (c >= m) break; if (c + 1 < m && hoopD[c + 1] < hoopD[c]) c++; if (hoopD[c] >= e) break; hoop[k] = hoop[c]; hoopD[k] = hoopD[c]; k = c; }
      hoop[k] = j; hoopD[k] = e;
      if (d > weg[i]) continue;
      for (let q = begin[i]; q < begin[i + 1]; q++) { const v = naar[q], l = d + lang[q]; if (l < weg[v] - 1e-4 && m < hoop.length) { weg[v] = l; vorige[v] = i; erin(l, v); } }
    }
  }
  const ziet = (a, b) => R.recht(a[0], a[1], a[2], b[0], b[1], b[2]) === 2 || zicht(a[0], a[1], a[2], b[0], b[1], b[2]) > 0.5;
  const tussen = (a, b, f) => [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f, a[2] + (b[2] - a[2]) * f], lengte = (a, b) => Math.hypot(b[0] - a[0], b[1] - a[1], b[2] - a[2]);
  /** De weg van het oor naar q om een of meer hoeken: de punten waar hij buigt. Eerst van plek naar plek, dan strak getrokken langs de hoeken. */
  function omweg(oor, q, bijQ) {
    let j = -1, kort = Infinity;
    for (const [i, , d] of bijQ.wie) if (weg[i] + d < kort) { kort = weg[i] + d; j = i; }
    if (j < 0) return null;
    const keten = [q];
    for (let i = j; i >= 0 && keten.length < 200; i = vorige[i]) keten.push([X[i * 3], X[i * 3 + 1], X[i * 3 + 2]]);
    keten.push(oor); keten.reverse();
    const punten = [];
    let a = oor, k = 0;
    while (punten.length <= VEEL) {
      let m = k + 1;
      for (let i = keten.length - 1, keer = 0; i > k + 1; i = keer++ < 12 ? i - 1 : k + 1) if (ziet(a, keten[i])) { m = i; break; }
      if (m === keten.length - 1) return punten;
      let vrij = 0, dicht = 1;
      for (let s = 0; s < 6; s++) { const f = (vrij + dicht) / 2; if (ziet(a, tussen(keten[m], keten[m + 1], f))) vrij = f; else dicht = f; }
      a = tussen(keten[m], keten[m + 1], vrij); punten.push(a); k = m;
    }
    return null;
  }

  // ---- een bron
  const E = (x) => 10 ** (x / 10);
  /** De vloer onder p: { y, stof }, of null. */
  const onder = ([x, y, z]) => (R.straal(x, y, z, 0, -1, 0, 12) ? { y: y - R.raak.t, stof: R.raak.stof } : null);
  /** Hoe komt een bron op plek q bij je oor aan? h: uit hier. bijQ: uit bij, voor de plek van de bron. vloer: uit onder, voor het oor. Geeft
   *    soort     2: rechtstreeks, 1: door een ruit of deur, 3: om een hoek, 4: van heel ver, 0: alleen als galm
   *    punt      waar je het vandaan hoort komen: de bron zelf, of de eerste hoek waar het geluid omheen buigt
   *    rest      m: hoe ver het vanaf punt nog is, langs de weg die het geluid aflegt
   *    sterkte   per toonhoogte, als deel van wat je zonder obstakels op die afstand zou horen (energie). Lucht en vloer tellen mee
   *    galm      per toonhoogte: hoe sterk de galm van deze bron hier is, ten opzichte van de bron zelf op 1 m (energie)
   *  stroom: q is geen plek maar een richting. Zo'n geluid komt van overal daar, zoals de stad, en is buiten overal even luid. */
  function bron(oor, q, h, bijQ, vloer = null, stroom = false) {
    const u = { soort: 0, punt: q, rest: 0, sterkte: new Float32Array(B), galm: new Float32Array(B) };
    if (stroom) return vanVer(oor, q.map((v) => v / Math.hypot(...q)), h, u, () => 1);
    const d = Math.max(0.1, lengte(oor, q));
    if (!bijQ.wie.length) return vanVer(oor, q.map((v, k) => (v - oor[k]) / d), h, u, (b) => Math.exp(-R.dempt[b] * d) / d ** 2);
    const r = R.recht(oor[0], oor[1], oor[2], q[0], q[1], q[2]);
    let af = d;
    if (r) { u.soort = r; u.sterkte.set(R.door); }
    if (r < 2) {
      const p = omweg(oor, q, bijQ);
      if (p && p.length) {
        let l = 0, a = oor;
        for (const b of [...p, q]) { l += lengte(a, b); a = b; }
        const om = l - d, dik = lengte(p[0], p[p.length - 1]), s = new Float32Array(B);
        for (let b = 0; b < B; b++) s[b] = E(-buigt(om, R.golf[b], p.length, dik));
        const M = B >> 1;
        // de sterkste van de twee bepaalt de richting en de afstand, de andere telt mee in de sterkte
        if (s[M] / l ** 2 > u.sterkte[M] / d ** 2) { for (let b = 0; b < B; b++) s[b] += u.sterkte[b] * (l / d) ** 2; u.soort = 3; u.punt = p[0]; u.rest = l - lengte(oor, p[0]); u.sterkte = s; af = l; } else for (let b = 0; b < B; b++) u.sterkte[b] += s[b] * (d / l) ** 2;
      }
    }
    // de vloer kaatst het geluid nog een keer naar je toe, zo kort erna dat je het als een geluid hoort
    const h1 = vloer ? oor[1] - vloer.y : 0, h2 = vloer ? Math.max(0, q[1] - vloer.y) : 0, erbij = vloer ? (d * d) / (d * d + 4 * h1 * h2) : 0;
    for (let b = 0; b < B; b++) u.sterkte[b] *= Math.exp(-R.dempt[b] * af) * (1 + (vloer ? erbij * R.blijft[vloer.stof * B + b] : 0));
    for (const [i, g] of bijQ.wie) for (let b = 0; b < B; b++) u.galm[b] += g * h.elders[zone[i] * B + b];
    return u;
  }
  /** Zoveel dB zachter wordt geluid dat om een hoek buigt (ISO 9613-2). om: hoeveel meter langer dan rechtdoor; n: hoeveel hoeken; dik: meter tussen de eerste en de laatste. */
  function buigt(om, golf, hoeken, dik) {
    const c = hoeken < 2 || dik < 0.1 ? 1 : (1 + ((5 * golf) / dik) ** 2) / (1 / 3 + ((5 * golf) / dik) ** 2);
    return Math.min(hoeken < 2 ? 20 : 25, 10 * Math.log10(3 + (20 / golf) * c * Math.max(0, om))) + 5 * Math.max(0, hoeken - 2);
  }
  /** Geluid van ver buiten het station, zoals een kerktoren: alleen de richting r telt. Ook achter het gebouw hoor je het nog, om het dak heen gebogen. buiten:
   *  het deel van zijn sterkte dat er in de open lucht van over is. Hier is sterkte het deel dat bij je oor aankomt, en ver de kant waar het vandaan komt. */
  function vanVer(oor, r, h, u, buiten) {
    const s = r[1] > 0.2588 ? 8 : Math.floor(Math.atan2(r[2], r[0]) / 0.785398163 + 8.5) % 8, vrij = R.recht(oor[0], oor[1], oor[2], oor[0] + r[0] * 300, oor[1] + r[1] * 300, oor[2] + r[2] * 300) === 2;
    u.soort = 4; u.ver = r;
    for (let b = 0; b < B; b++) { const e = h.ver[s * B + b], om = 0.01 * [1, 0.6, 0.3][b] * Math.min(1, h.ver[8 * B + b]), k = buiten(b); u.sterkte[b] = (vrij ? 1 : Math.max(e, om)) * k; u.galm[b] = (vrij ? Math.max(0, e - 1) : 0) * k; }
    if (!vrij) { const k = [0, 1, 2].map((c) => h.verkant[s * 3 + c]), l = Math.hypot(...k); if (l > 0.05) u.ver = k.map((v) => v / l); }
    return u;
  }

  // ---- regen
  // Regen komt niet uit een punt. Hij klinkt overal waar hij neerkomt: op de grond om je heen, en op een dun dak boven je, dat je van onderen hoort trommelen.
  // Tot 23 m kijken we per ring en richting of het er regent, en of je die plek kunt horen. De rest komt per windrichting van ver.
  const RINGEN = [0, 1.4, 2.8, 5.7, 11.3, 22.6], KOMPAS = 24, WIJD = 150;                  // m; aantal richtingen; m: tot zo ver klinkt regen mee
  const DUNDAK = 0.6, VAK = 3;                                                             // m: dikker is een dak niet als je de regen erdoorheen hoort; vakken voor nat
  const OPENVELD = 0.5 * Math.log((WIJD ** 2 + 1.62 ** 2) / 1.62 ** 2);                    // wat er op een leeg veld bij je oor aankomt van 1 per m2
  /** Wat is er boven een plek? 2: alleen lucht, dus het regent er. 1: een dun dak met alleen lucht erboven; R.raak zegt dan hoe hoog (t) en wat erop ligt
   *  (stof). 0: iets anders. Altijd van onderen gekeken: een dak dat je van beneden nergens ziet zit niet in klank.bin. */
  function lucht(x, y, z) {
    if (!R.straal(x, y, z, 0, 1, 0, 60)) return 2;
    const { t } = R.raak; if (R.straal(x, y + t + DUNDAK, z, 0, 1, 0, 60) || !R.straal(x, y + t + DUNDAK, z, 0, -1, 0, DUNDAK + 0.1) || !dakVan[R.raak.stof]) return 0;
    R.raak.t = t; return 1;
  }
  /** Is er boven je alleen lucht? Dan word je nat, en de vloer onder je ook. */
  const open = ([x, y, z]) => !R.straal(x, y, z, 0, 1, 0, 60);
  let nat = null;
  /** Hoeveel m2 er per zone nat regent: op de grond, en op dunne daken erboven. Een keer uitrekenen is genoeg. */
  function natPerZone() {
    if (nat) return nat;
    const grond = new Float32Array(Z), dak = new Float32Array(Z), { van, N: [nx, , nz], C } = R.kop;
    for (let x = van[0] + VAK / 2; x < van[0] + nx * C; x += VAK) for (let z = van[2] + VAK / 2; z < van[2] + nz * C; z += VAK) {
      if (!R.straal(x, 1.7, z, 0, -1, 0, 3)) continue;
      const y = 1.7 - R.raak.t, l = lucht(x, y + 0.3, z), deel = l === 1 ? dakVan[R.raak.stof] : 1;
      if (l) for (const [i, g] of bij([x, y + 1.62, z]).wie) (l === 1 ? dak : grond)[zone[i]] += g * VAK * VAK * deel;
    }
    return (nat = { grond, dak });
  }
  /** De regen om je heen. grond: vier bronnen, een per windstreek, met samen sterkte 1 op een leeg plein. dak: twee, voor de helft links en rechts langs de
   *  gevel; sterkte 1 is wat er vlak onder een golfplaten dak te horen is. dichtbij: plekken waar druppels vallen die je los hoort: [x, y, z, hoeveel, soort]. Soort 0
   *  is een harde vloer, 1 een zachte, 2 water, 3 je eigen hoofd en schouders en 5 een dun dak boven je, met hoeveel in m2. Soort 4 is de druiprand van een
   *  afdak, in m. */
  function regen(oor, h) {
    const [x, y, z] = oor, maak = (n) => Array.from({ length: n }, () => ({ soort: 4, rest: 0, punt: null, ver: [0, 0, 0], sterkte: new Float32Array(B), galm: new Float32Array(B) })), grond = maak(4), dak = maak(2), dichtbij = [], M = B >> 1;
    const erbij = (u, dx, dy, dz, w, door) => { for (let b = 0; b < B; b++) u.sterkte[b] += w * (door ? door[b] : 1); const g = w * (door ? door[M] : 1); u.ver[0] += dx * g; u.ver[1] += dy * g; u.ver[2] += dz * g; };
    for (let i = 0; i < KOMPAS; i++) for (let k = 1, was = 0; k < RINGEN.length; k++) {
      const van = RINGEN[k - 1], tot = RINGEN[k], hoek = ((i + (k % 2) / 2) / KOMPAS) * 6.283185307, r = Math.sqrt((van * van + tot * tot) / 2), c = Math.cos(hoek), s = Math.sin(hoek), px = x + r * c, pz = z + r * s;
      if (!R.straal(px, y, pz, 0, -1, 0, 60)) continue;
      const vloer = y - R.raak.t, stof = R.raak.stof, l = lucht(px, vloer + 0.3, pz), hangt = l === 1 ? R.raak.t : 0, st = R.raak.stof;
      if (tot < 12 && was + l === 3) {                                  // tussen deze ring en de vorige houdt een afdak op: daar druipt het
        let a = r - (tot - van) * 0.75, b = r; for (let q = 0; q < 4; q++) { const m = (a + b) / 2; if (lucht(x + m * c, vloer + 0.3, z + m * s) === l) b = m; else a = m; }
        const m = l === 2 ? b : a, qx = x + m * c, qz = z + m * s; if (R.recht(x, y, z, qx, vloer + 0.3, qz) === 2) dichtbij.push(qx, vloer, qz, (6.283185307 * m) / KOMPAS, 4);
      }
      was = l; if (!l) continue;
      const hoog = l === 2 ? vloer - y : vloer + 0.3 + hangt - y, zie = R.recht(x, y, z, px, l === 2 ? vloer + 0.3 : y + hoog - 0.3, pz); if (!zie) continue;
      const hh = Math.max(0.25, hoog * hoog), w = (0.5 * Math.log((tot * tot + hh) / (van * van + hh))) / KOMPAS, d = Math.hypot(r, hoog), door = zie === 2 ? null : R.door;
      const m2 = ((tot * tot - van * van) * Math.PI) / KOMPAS;
      if (l === 1) { erbij(dak[c < 0 ? 1 : 0], (r * c) / d, hoog / d, (r * s) / d, w * dakVan[st], door); if (zie === 2 && tot < 12) dichtbij.push(px, y + hoog, pz, m2 * dakVan[st], 5); }
      else { erbij(grond[Math.round(hoek / 1.570796327) % 4], (r * c) / d, hoog / d, (r * s) / d, w / OPENVELD, door); if (zie === 2 && tot < 6) dichtbij.push(px, vloer, pz, m2, valtOp[stof]); }
    }
    if (open(oor)) dichtbij.push(x, y + 0.15, z, 0.1, 3);
    const verder = (0.5 * Math.log((WIJD ** 2 + 2.6) / (RINGEN.at(-1) ** 2 + 2.6))) / OPENVELD / 8;
    for (let s = 0; s < 8; s++) {
      const a = s * 0.785398163, v = vanVer(oor, [Math.cos(a) * 0.995, 0.1, Math.sin(a) * 0.995], h, { sterkte: new Float32Array(B), galm: new Float32Array(B) }, () => verder);
      for (const q of s & 1 ? [s >> 1, ((s + 1) >> 1) % 4] : [s >> 1]) erbij(grond[q], ...v.ver, s & 1 ? 0.5 : 1, v.sterkte);
    }
    const { grond: natG, dak: natD } = natPerZone();
    for (const [lijst, m2, deel] of [[grond, natG, OPENVELD], [dak, natD, 1]]) lijst.forEach((u, q) => {
      for (let o = 0; o < Z; o++) for (let b = 0; b < B; b++) u.galm[b] += (h.elders[o * B + b] * m2[o]) / (12.566370614 * deel * lijst.length);
      const l = Math.hypot(...u.ver); u.punt = u.ver = l > 1e-9 ? u.ver.map((v) => v / l) : lijst === dak ? [q ? -0.6 : 0.6, 0.8, 0] : [[1, 0, 0], [0, 0, 1], [-1, 0, 0], [0, 0, -1]][q];
    });
    return { grond, dak, dichtbij: Float32Array.from(dichtbij) };
  }

  // ---- de eerste weerkaatsingen
  const AS = [[1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1], [0, 1, 0], [0, -1, 0], [1, 0, 1], [1, 0, -1], [-1, 0, 1], [-1, 0, -1], [1, 1, 0], [-1, 1, 0], [0, 1, 1], [0, 1, -1]].map((v) => { const l = Math.hypot(...v); return v.map((x) => x / l); });
  /** De vlakken om je heen die geluid dat je zelf maakt recht naar je terugkaatsen. Per vlak de richting erheen, de afstand d, en terug: wat er terugkomt is
   *  terug / (2d)^2 (energie, ten opzichte van 1 m). */
  function vlakken([x, y, z], hoogstens = 6) {
    const uit = [];
    for (const [ax, ay, az] of AS) {
      if (!R.straal(x, y, z, ax, ay, az, 60)) continue;
      const nx = -R.raak.nx, ny = -R.raak.ny, nz = -R.raak.nz, ver = R.raak.t * (ax * nx + ay * ny + az * nz);
      if (uit.some((u) => u.richting[0] * nx + u.richting[1] * ny + u.richting[2] * nz > 0.95 && Math.abs(u.afstand - ver) < 0.3)) continue;
      // ligt er ook echt een vlak recht tegenover je?
      if (!R.straal(x, y, z, nx, ny, nz, ver + 0.5) || Math.abs(R.raak.t - ver) > 0.25 || -(R.raak.nx * nx + R.raak.ny * ny + R.raak.nz * nz) < 0.93) continue;
      // een deel spiegelt, 1/(2d)^2. Een deel strooit het vlak alle kanten op: over het hele vlak bij elkaar geeft dat 1/(2d^2), twee keer zo veel
      const s = R.raak.stof, terug = new Float32Array(B);
      for (let b = 0; b < B; b++) terug[b] = R.blijft[s * B + b] * (1 + R.strooit[s]);
      uit.push({ richting: [nx, ny, nz], afstand: Math.max(ver, 0.3), terug });
    }
    return uit.sort((a, b) => a.afstand - b.afstand).slice(0, hoogstens);
  }

  return { kop, X, zone, wijd, bij, hier, wegen, weg, omweg, onder, open, bron, regen, natPerZone, vlakken };
}

// ---------------------------------------------------------------- voor de geluidsmotor
const VROEG = 6;                   // zoveel stukken van kop.tijden maakt klank.js elk apart na, de eerste 120 ms
const TEMPO = Array.from({ length: 26 }, (_, i) => 0.12 * 1.21 ** i);          // s: nagalmtijden om uit te kiezen, tot 14
/** Het wegsterven zoals klank.js het namaakt: de eerste stukken elk apart, en daarna twee groepen lijnen die elk in hun eigen tempo wegsterven. Zo klopt het
 *  ook onder de kap, waar het eerst snel en dan langzaam gaat. verloop: dB per stuk en toonhoogte, uit hier. Geeft de energie, met alles bij elkaar 1:
 *  kort per stuk; D per seconde, doorgetrokken naar het begin; T in s. som: hoeveel het in het echt is, per toonhoogte. */
export function vormVan(verloop, tijden, B = 3) {
  const n = tijden.length - 1, m = n - VROEG, kort = new Float32Array(VROEG * B), D = new Float32Array(2 * B), T = new Float32Array(2 * B), som = new Float32Array(B), STIL = 1e-5;           // 50 dB onder het geheel hoor je niet meer
  // hoeveel energie valt er in elk stuk bij nagalmtijd t, als het met 1 per seconde begint?
  const val = (t) => Float64Array.from({ length: m }, (_, k) => (t / 13.8155) * (Math.exp((-13.8155 * tijden[VROEG + k]) / t) - Math.exp((-13.8155 * tijden[VROEG + k + 1]) / t)) + 1e-30), A = (vormVan.A ??= TEMPO.map(val));
  for (let b = 0; b < B; b++) {
    const E = Array.from({ length: n }, (_, k) => 10 ** (verloop[k * B + b] / 10)), s = E.reduce((x, y) => x + y, 0), L = E.slice(VROEG).map((e) => Math.max(e / s, STIL)), w = [];
    som[b] = s;
    for (let k = 0; k < VROEG; k++) kort[k * B + b] = E[k] / s;
    for (let k = m, rest = 0; k--; ) { rest += L[k]; w[k] = Math.min(1, Math.max(0.02, 1.6 + Math.log10(rest) / 2.5)); }          // tot 15 dB onder het begin telt een stuk helemaal mee, daarna steeds minder
    const mis = (f) => { let e = 0; for (let k = 0; k < m; k++) e += w[k] * Math.log(Math.max(f(k), STIL) / L[k]) ** 2; return e; }, W = w.reduce((x, y) => x + y, 0);
    // eerst een tempo voor beide groepen
    const een = (a) => { let l = 0; for (let k = 0; k < m; k++) l += w[k] * Math.log(L[k] / a[k]); const d = Math.exp(l / W); return [mis((k) => d * a[k]), d]; };
    let t = 0, best = [Infinity, 0];
    TEMPO.forEach((x, i) => { const r = een(A[i]); if (r[0] < best[0]) { best = r; t = x; } });
    for (let stap = 1.1; stap > 1.005; stap = Math.sqrt(stap)) for (const x of [t / stap, t * stap]) { const r = een(val(x)); if (r[0] < best[0]) { best = r; t = x; } }
    let uit = [best[1] / 2, best[1] / 2, t, t], fout = best[0];
    // klopt dat niet goed genoeg, dan een langzaam en een snel tempo, hoogstens vier keer zo snel en elk met een deel dat je hoort
    if (fout / W > 0.012) for (let i = 1; i < TEMPO.length; i++) for (let j = Math.max(0, i - 7); j < i; j++) {
      let aa = 0, ab = 0, bb = 0, a1 = 0, b1 = 0;
      for (let k = 0; k < m; k++) { const p = A[i][k] / L[k], q = A[j][k] / L[k], g = w[k]; aa += g * p * p; ab += g * p * q; bb += g * q * q; a1 += g * p; b1 += g * q; }
      const det = aa * bb - ab * ab, x = (a1 * bb - b1 * ab) / det, y = (b1 * aa - a1 * ab) / det;
      if (!(det > 1e-12 * aa * bb && x * TEMPO[i] > 0.01 * y * TEMPO[j] && y > 0)) continue;
      const f = mis((k) => x * A[i][k] + y * A[j][k]);
      if (f < fout * 0.9) { fout = f; uit = [x, y, TEMPO[i], TEMPO[j]]; }
    }
    D[b] = uit[0]; D[B + b] = uit[1]; T[b] = uit[2]; T[B + b] = uit[3];
  }
  return { kort, D, T, som };
}

/** Alles wat de geluidsmotor moet weten over een plek. bronnen: per bron { nr, p, bij, stroom }. stroom: true, 'grond' of 'dak' (regen; p[0] is dan welke). */
export function rondom(G, oor, bronnen) {
  const b = G.bij(oor), h = G.hier(b), vloer = G.onder(oor), open = G.open(oor), { som, ...vorm } = vormVan(h.verloop, G.kop.tijden), regen = bronnen.some((q) => typeof q.stroom === 'string') ? G.regen(oor, h) : null;
  if (bronnen.length) G.wegen(b);
  return { vorm, som, kant: h.kant, nagalm: h.nagalm, vloer: vloer && { ...vloer, open }, vlakken: G.vlakken(oor), druppels: regen?.dichtbij, wegen: bronnen.map((q) => [q.nr, typeof q.stroom === 'string' ? regen[q.stroom][q.p[0]] : G.bron(oor, q.p, h, q.bij, vloer, q.stroom)]) };
}

// ---------------------------------------------------------------- in de browser: een eigen draad
// Erin: { klank, galm } (de ingepakte bestanden), daarna { oor, bronnen: [[nr, plek, stroom], ...], weg: [nr, ...], dozen, sprong }. Alleen wat veranderd is
// hoeft mee. Eruit: { klaar, geluiden, bomen, stoffen } of { fout }, daarna telkens { ruimte, sprong, ms }.
if (typeof WorkerGlobalScope === 'function' && self instanceof WorkerGlobalScope) {
  const pakUit = async (b) => new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer(), bronnen = new Map();
  let R, G, vraag = null, bezig = false;
  const reken = () => {
    bezig = false;
    if (!vraag || !G) return;
    const { oor, sprong } = vraag, t = performance.now();
    vraag = null;
    try { postMessage({ ruimte: rondom(G, oor, [...bronnen.values()]), sprong, ms: performance.now() - t }); } catch (e) { vraag ??= { oor, sprong }; console.error('geluid:', e.message); }          // de volgende plek maakt het dan af
  };
  self.onmessage = async ({ data }) => {
    if (data.klank) {
      try { R = maakRuimte(await pakUit(data.klank)); G = maakGalm(await pakUit(data.galm), R); } catch (e) { postMessage({ fout: `het klankmodel is niet te lezen: ${e.message}` }); return; }
      for (const q of bronnen.values()) q.bij = q.stroom ? null : G.bij(q.p);
      postMessage({ klaar: true, geluiden: G.kop.geluiden, bomen: G.kop.bomen, stoffen: R.kop.stoffen.map((s) => s.naam) });
    }
    if (data.dozen && R) R.zetDozen(data.dozen);
    for (const [nr, p, stroom] of data.bronnen || []) bronnen.set(nr, { nr, p, stroom, bij: G && !stroom ? G.bij(p) : null });
    for (const nr of data.weg || []) bronnen.delete(nr);
    if (data.oor) vraag = { oor: data.oor, sprong: data.sprong || vraag?.sprong || 0 };
    if (vraag && G && !bezig) { bezig = true; setTimeout(reken); }          // liggen er meer vragen klaar, dan telt alleen de laatste
  };
}
