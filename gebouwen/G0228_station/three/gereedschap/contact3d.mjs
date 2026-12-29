import { GEBIEDEN } from '../web/volledig/contactkaart.js';
import { leesVorm } from './contact_bak.mjs';
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { deflateRawSync } from 'node:zlib';
import { createHash } from 'node:crypto';

// Coördinaten in tekenvolgorde x, -z, y. Elk vak van 8 bij 8 bij 8 houdt de bezette
// deelcellen bij, ook van onderdelen achter een ander vlak en rondom een vrijstaande balk.
export function raster(x0, y0, z0, b, d, h, s) {
  const B = b*s, D = d*s, H = h*s, rij = B/8, laag = rij*D/8;
  const vakken = new Uint32Array(laag*H/8), blokken = [];
  let aantal = 0, treffers = 0, drie = 0;
  // Nul betekent een lege cel. Anders is de waarde een index in de tabel van normalen.
  function zet(x, y, z, n) {
    if (x < 0 || y < 0 || z < 0 || x >= B || y >= D || z >= H) return;
    const k = (x >> 3) + rij*(y >> 3) + laag*(z >> 3);
    if (!vakken[k]) {
      const t = aantal++ * 512;
      if (!(t % 1048576)) blokken.push(new Uint8Array(1048576));
      vakken[k] = t + 512;
    }
    const p = vakken[k] - 512 + (x & 7) + ((y & 7) << 3) + ((z & 7) << 6);
    const a = blokken[p >>> 20], i = p & 1048575;
    if (!a[i]) { a[i] = richtingen[n & 32767]; treffers++; }
  }
  // Raster een driehoek loodrecht op de hoofdas. In de cellen ligt alleen het oppervlak.
  function driehoek(p, a, b, c) {
    if (Math.max(p[a], p[b], p[c]) < x0 || Math.min(p[a], p[b], p[c]) > x0 + B/s ||
        Math.max(p[a + 1], p[b + 1], p[c + 1]) < y0 || Math.min(p[a + 1], p[b + 1], p[c + 1]) > y0 + D/s ||
        Math.max(p[a + 2], p[b + 2], p[c + 2]) < z0 || Math.min(p[a + 2], p[b + 2], p[c + 2]) > z0 + H/s) return;
    const ax = (p[a]-x0)*s, ay = (p[a + 1]-y0)*s, az = (p[a + 2]-z0)*s;
    const dx = (p[b]-p[a])*s, dy = (p[b + 1]-p[a + 1])*s, dz = (p[b + 2]-p[a + 2])*s;
    const ex = (p[c]-p[a])*s, ey = (p[c + 1]-p[a + 1])*s, ez = (p[c + 2]-p[a + 2])*s;
    const nx = dy*ez - dz*ey, ny = dz*ex - dx*ez, nz = dx*ey - dy*ex;
    const lengte = Math.sqrt(nx*nx + ny*ny + nz*nz);
    if (lengte < 1e-8) return;
    const n = (15 + Math.round(15*nx/lengte)) | ((15 + Math.round(15*ny/lengte)) << 5) | ((15 + Math.round(15*nz/lengte)) << 10);
    const X = Math.abs(nx), Y = Math.abs(ny), Z = Math.abs(nz);
    const k = X > Y && X > Z ? 0 : Y > Z ? 1 : 2;
    const u = k === 0 ? ay : k === 1 ? az : ax, v = k === 0 ? az : k === 1 ? ax : ay, w = k === 0 ? ax : k === 1 ? ay : az;
    const du = k === 0 ? dy : k === 1 ? dz : dx, dv = k === 0 ? dz : k === 1 ? dx : dy, dw = k === 0 ? dx : k === 1 ? dy : dz;
    const eu = k === 0 ? ey : k === 1 ? ez : ex, ev = k === 0 ? ez : k === 1 ? ex : ey, ew = k === 0 ? ex : k === 1 ? ey : ez;
    const q = 1/(du*ev - dv*eu);
    let x1 = Math.ceil(u + Math.min(0, du, eu)-.5), x2 = Math.floor(u + Math.max(0, du, eu)-.5);
    let y1 = Math.ceil(v + Math.min(0, dv, ev)-.5), y2 = Math.floor(v + Math.max(0, dv, ev)-.5);
    // Alleen in de kleine uitsneden de projectie afknippen. In de grote
    // roosters moet de terugval op het zwaartepunt de hele driehoek zien.
    if (s > 32) {
      x1 = Math.max(0,x1); x2 = Math.min((k === 0 ? D : k === 1 ? H : B)-1,x2);
      y1 = Math.max(0,y1); y2 = Math.min((k === 0 ? H : k === 1 ? B : D)-1,y2);
    }
    let geraakt = false;
    for (let j = y1; j <= y2; j++) {
      const y = j + .5 - v;
      for (let i = x1; i <= x2; i++) {
        const x = i + .5 - u, f = (x*ev - y*eu)*q, g = (y*du - x*dv)*q;
        if (f < 0 || g < 0 || f + g > 1) continue;
        const l = Math.floor(w + dw*f + ew*g);
        if (k === 0) zet(l, i, j, n); else if (k === 1) zet(j, l, i, n); else zet(i, j, l, n);
        geraakt = true;
      }
    }
    if (!geraakt) zet(Math.floor(ax + (dx + ex)/3), Math.floor(ay + (dy + ey)/3), Math.floor(az + (dz + ez)/3), n);
    drie++;
  }
  return { x0, y0, z0, B, D, H, s, rij, laag, vakken, blokken, driehoek, stat: () => ({ aantal, treffers, drie, MB: (vakken.byteLength + aantal*512)/1e6 }) };
}
// De 26 hoofdrichtingen houden voor- en achterzijde van een dunne wand uit elkaar.
// De afstand en de richting naar elke buur staan vast. Bereken hun ruimtehoek één keer.
export const normaal = [[0, 0, 0]];
for (let z = -1; z <= 1; z++) for (let y = -1; y <= 1; y++) for (let x = -1; x <= 1; x++) {
  const l = Math.hypot(x, y, z);
  if (l) normaal.push([x/l, y/l, z/l]);
}
const inprod = (a, b) => a[0]*b[0] + a[1]*b[1] + a[2]*b[2];
const richtingen = new Uint8Array(32768);
for (let k = 0; k < 32768; k++) {
  const n = [(k & 31)-15, ((k >> 5) & 31)-15, (k >> 10)-15];
  let sterkst = 0;
  for (let i = 1; i < normaal.length; i++) {
    const v = inprod(n, normaal[i]);
    if (v > sterkst) { sterkst = v; richtingen[k] = i; }
  }
}

// Diffuse afscherming tussen twee kleine vlakken. Kijk alleen in de naar buiten
// gerichte halve bol. Evenwijdige vlakken met dezelfde normaal beschaduwen elkaar
// hier niet. De maat en de afname volgen de werkelijke afstand tot de buur.
function gewichten(s, stap, straal) {
  return normaal.map((n) => {
    const rij = [], tabel = [];
    for (let z = -straal; z <= straal; z++) for (let y = -straal; y <= straal; y++) for (let x = -straal; x <= straal; x++) {
      const r2 = x*x + y*y + z*z;
      if (!r2 || r2 > straal*straal + 1) continue;
      const r = Math.sqrt(r2), v = [x/r, y/r, z/r], cos = inprod(n, v);
      if (cos < -.01) continue;
      rij.push(x + stap*y + stap*stap*z);

      for (let j = 0; j < 32; j++) {
        const m = normaal[j];
        if (!m || !j) { tabel.push(0); continue; }
        // Aangrenzende facetten van een gewelf, of de twee kanten van een dunne
        // plaat in hetzelfde vlak, mogen geen rij donkere stippen veroorzaken.
        const hoek = inprod(n, m);
        if (hoek > .65 || (hoek < -.7 && cos < .30)) { tabel.push(0); continue; }
        // Twee elkaar rakende vlakken lopen door tot in dezelfde cel.
        const u = [x, y, z].map((q, i) => q + .32*(n[i]-m[i])), l2 = inprod(u, u), d2 = l2/(s*s);
        const terug = Math.max(0, -inprod(m, u));
        const w = Math.max(0, inprod(n, u))*Math.max(0, 1 - d2/.065) / (l2*(1 + 44*d2)*(1 + Math.PI*l2));
        tabel.push(terug ? w * terug / Math.max(...m.map(Math.abs)) : 0);
      }
    }
    return { rij: Int32Array.from(rij), tabel: Float32Array.from(tabel) };
  });
}

// Voor het meten past een vak met zijn buren in een aaneengesloten klein rooster.
// De nulrand langs de buitenkant voorkomt dat de laatste cel overslaat op de eerste.
function belicht(r, fijner) {
  const { B, D, H, s, rij, laag, vakken, blokken, x0, y0, z0 } = r;
  const bereik = s === 32 ? 4 : s === 16 ? 3 : 2, straal = bereik + 1, breed = 8 + 2*straal, gew = gewichten(s, breed, bereik);
  // Een stap extra rondom ieder vak voor een filter langs het oppervlak. Houd
  // de richtingen van twee vlakken aan weerszijden van een hoek gescheiden.
  const licht = new Float32Array(breed**3);
  const buren = normaal.map(n => {
    const rij = [], tabel = [];
    for (let z = -1; z <= 1; z++) for (let y = -1; y <= 1; y++) for (let x = -1; x <= 1; x++) {
      const v = [x, y, z], r2 = inprod(v, v);
      if (!r2 || Math.abs(inprod(n, v)) > 1.01) continue;
      rij.push(x + breed*(y + breed*z));
      for (let j = 0; j < 32; j++) {
        const m = normaal[j], c = m ? inprod(n, m) : 0;
        tabel.push(c < .56 ? 0 : c * .63**r2);
      }
    }
    return { rij: Int32Array.from(rij), tabel: Float32Array.from(tabel) };
  });
  // Delen twee loodrechte vlakken één cel, dan wint anders het vlak dat als
  // eerste is ingelezen. Test of beide vlakken de binnenhoek in lopen. Hun
  // bissectrice houdt de afscherming aan beide kanten van de naad vast.
  const stap = new Int32Array(27), samen = new Uint8Array(32*32);
  for (const n of [5, 11, 13, 14, 16, 22]) {
    const [x, y, z] = normaal[n];
    stap[n] = x + breed*(y + breed*z);
    for (const m of [5, 11, 13, 14, 16, 22]) {
      if (inprod(normaal[n], normaal[m]) !== 0) continue;
      const v = normaal[n].map((a, k) => a + normaal[m][k]);
      samen[n*32 + m] = normaal.findIndex(a => inprod(a, v) > 1.4);
    }
  }
  const buurt = new Uint8Array(breed**3), uit = new Uint8Array(512);
  const hist = Array(8).fill(0);
  function vak(X, Y, Z) {
    const index = (X >> 3) + (Y >> 3)*rij + (Z >> 3)*laag;
    if (!vakken[index]) return;
    if (fijner) {
      const [x, y, z, b, d, h] = fijner;
      if (x0 + X/s >= x && y0 + Y/s >= y && z0 + Z/s >= z && x0 + (X + 8)/s <= x + b && y0 + (Y + 8)/s <= y + d && z0 + (Z + 8)/s <= z + h) return;
    }
    buurt.fill(0);
    for (let k = -8; k <= 8; k += 8) for (let j = -8; j <= 8; j += 8) for (let i = -8; i <= 8; i += 8) {
      if (X + i < 0 || Y + j < 0 || Z + k < 0 || X + i >= B || Y + j >= D || Z + k >= H) continue;
      const t = vakken[index + (i >> 3) + (j >> 3)*rij + (k >> 3)*laag] - 512;
      if (t < 0) continue;
      const a = blokken[t >>> 20], v = t & 1048575;
      const x1 = Math.max(0, -straal - i), x2 = Math.min(8, 8 + straal - i);
      for (let z = Math.max(0, -straal - k); z < Math.min(8, 8 + straal - k); z++) for (let y = Math.max(0, -straal - j); y < Math.min(8, 8 + straal - j); y++) {
        const p = straal + i + breed*(straal + j + y + breed*(straal + k + z)), q = v + 8*y + 64*z;
        for (let x = x1; x < x2; x++) buurt[p + x] = a[q + x];
      }
    }
    for (let z = straal - 1; z < straal + 9; z++) for (let y = straal - 1; y < straal + 9; y++) for (let x = straal - 1; x < straal + 9; x++) {
      const p = x + breed*(y + breed*z), n = buurt[p];
      if (!n) continue;
      const { rij, tabel } = gew[n];
      let som = 0;
      for (let i = 0; i < rij.length; i++) som += tabel[i*32 + buurt[p + rij[i]]];
      // De ruimtehoeken kunnen elkaar overlappen. Begrens het aandeel van de vaste laag.
      licht[p] = .54*(1 - Math.exp(-2.35*som));
    }
    uit.fill(0);
    let actief = false;
    for (let j = 0; j < 512; j++) {
      const p = straal + (j & 7) + breed*(straal + ((j >> 3) & 7) + breed*(straal + (j >> 6)));
      const n = buurt[p];
      if (!n) continue;
      const { rij, tabel } = buren[n];
      let som = licht[p], gewicht = 1;
      for (let i = 0; i < rij.length; i++) {
        const a = p + rij[i], w = tabel[i*32 + buurt[a]];
        gewicht += w; som += w*licht[a];
      }
      const m = buurt[p + stap[n]];
      const hoek = samen[n*32 + m] && buurt[p + stap[m]] === n ? samen[n*32 + m] : 0;
      const ao = Math.max(hoek ? .25 : 0, .24*licht[p] + .76*som/gewicht);
      if (ao < .039) continue;
      const q = Math.min(7, Math.max(0, Math.round((ao - .055)/.055)));
      uit[j] = (hoek || n) | (q << 5); hist[q]++; actief = true;
    }
    return actief ? uit : null;
  }
  return { vak, hist };
}

// Twee niveaus van 4³. Een masker van 64 bits vermeldt welke kinderen bestaan.
// Op de schijf staan alleen de maskers en per actief punt één byte (richting en sterkte).
export function pak(r, fijner, meet = belicht) {
  const { vak, hist } = meet(r, fijner), { B, D, H, vakken, rij, laag } = r;
  const pijl = new Uint8Array(B*D*H/4096), groot = [], klein = [], licht = [];
  const fijn = r.s > 32, buf = new Uint16Array(64);
  let t = 0;
  for (let z = 0; z < H; z += 16) for (let y = 0; y < D; y += 16) for (let x = 0; x < B; x += 16, t++) {
    let a = 0, b = 0;
    for (let j = 0; j < 8; j++) {
      const u = x + (j & 1)*8, v = y + (j & 2)*4, w = z + (j & 4)*2;
      if (!vakken[(u >> 3) + rij*(v >> 3) + laag*(w >> 3)]) continue;
      const waarden = vak(u, v, w);
      if (!waarden) continue;
      for (let k = 0; k < 8; k++) {
        const begin = (k & 1)*4 + (k & 2)*16 + (k & 4)*64, stuk = j*8 + k;
        let l = 0, h = 0, n = 0;
        for (let i = 0; i < 64; i++) {
          const waarde = waarden[begin + (i & 3) + ((i & 12) << 1) + ((i & 48) << 2)];
          if (!waarde) continue;
          if (i < 32) l |= 1 << i; else h |= 1 << (i - 32);
          buf[n++] = waarde;
        }
        if (!n) continue;
        if (stuk < 32) a |= 1 << stuk; else b |= 1 << (stuk - 32);
        klein.push(l, h);
        for (let i = 0; i < n; i++) licht.push(buf[i]);
      }
    }
    if (a || b) { groot.push(a, b); pijl[t] = 1; }
  }
  // In de fijne uitsneden krijgen richting en grijswaarde elk één byte.
  const waarden = fijn ? Buffer.from(Uint16Array.from(licht).buffer) : Buffer.from(licht);
  const bytes = Buffer.concat([pijl, Buffer.from(Uint32Array.from(groot).buffer), Buffer.from(Uint32Array.from(klein).buffer), waarden]);
  const gpu = pijl.length*4 + (groot.length + klein.length)*6 + waarden.length;
  if (meet === belicht) console.log('boven, onder, licht, verdeling', groot.length/2, klein.length/2, licht.length, hist);
  return { bytes, gpu, groepen: groot.length/2, bladen: klein.length/2 };
}

export function bakRuimte(data, inhoud) {
  const velden = GEBIEDEN.map(g => raster(...g));
  const aantal = leesVorm(data, inhoud, (p, a, b, c) => {
    for (const v of velden) v.driehoek(p, a, b, c);
  }, true);
  console.log('driehoeken', aantal);
  return velden.map((r, k) => {
    console.log(r.s, r.stat());
    const { bytes, gpu, groepen, bladen } = pak(r, GEBIEDEN[k - 1]);
    const bestand = deflateRawSync(bytes, { level: 6 });
    const merk = createHash('sha1').update(bestand).digest('hex').slice(0, 10);
    console.log('veld', k, merk, bytes.length, gpu, bestand.length);
    writeFileSync(join(data, 'contact3d_' + k + '.bin'), bestand);
    return { merk, groepen, bladen, bytes: bestand.length };
  });
}
