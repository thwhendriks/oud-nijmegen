// Kleine roosters rond afzonderlijke, in de webvorm gemarkeerde stukken snijwerk.
// De afmetingen volgen de ingepakte driehoeken, ook als het ontwerp per zuil afwijkt.
import { createHash } from 'node:crypto';
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { deflateRawSync } from 'node:zlib';
import { leesVorm } from './contact_bak.mjs';
import { raster, pak, normaal } from './contact3d.mjs';

const S = 256, RAND = 24; // 3,90625 mm per cel, 93,75 mm vrije ruimte voor de stralen
export function uitsneden(data, inhoud) {
  const vakken = new Map();
  inhoud.vorm.groepen.forEach(({ naam }, k) => {
    const g = inhoud.groepen[naam];
    if (g.ornament && (g.mat === 'snijwerk' || g.ornament === 'ramshoorn')) {
      vakken.set(k, { naam, van: [Infinity,Infinity,Infinity], tot: [-Infinity,-Infinity,-Infinity] });
    }
  });
  if (!vakken.size) return [];
  leesVorm(data, inhoud, (p, a, b, c, k) => {
    const { van, tot } = vakken.get(k);
    for (let j = 0; j < 3; j++) {
      van[j] = Math.min(van[j], p[a+j], p[b+j], p[c+j]);
      tot[j] = Math.max(tot[j], p[a+j], p[b+j], p[c+j]);
    }
  }, true, k => vakken.has(k));
  const uit = [];
  for (const { naam, van, tot } of vakken.values()) {
    // Dezelfde gegevensindeling als het grote rooster. Ruimte voor de stralen
    // en daarbinnen een kleine overgangsstrook om naden met de hal te vermijden.
    const begin = van.map(a => Math.floor((a*S - RAND - 16)/16)*16);
    const maat = tot.map((a,j) => Math.ceil((a*S + RAND + 16)/16)*16 - begin[j]);
    if (maat.some(n => !Number.isFinite(n) || n <= 0 || n > 512)) continue;
    uit.push({ naam, gebied: [...begin, ...maat].map(n => n/S).concat(S) });
  }
  return uit;
}

// Verdeel de stralen gelijkmatig over de bol. Alleen de voorste halve bol telt
// mee, gewogen met de cosinus. Eén onderschepping per straal voorkomt dat de
// plooien verderop dezelfde richting nogmaals verduisteren.
function stralen(B, laag, bereik) {
  const N = 192;
  const bol = Array.from({ length: N }, (_, k) => {
    const z = (2*k + 1)/N - 1, r = Math.sqrt(1 - z*z), a = k * 2.39996323;
    return [r*Math.cos(a), r*Math.sin(a), z];
  });
  const dot = (a,b) => a[0]*b[0] + a[1]*b[1] + a[2]*b[2];
  return normaal.map(n => {
    const sprong = [], einde = [], gewicht = [], zijde = [], licht = [];
    let totaal = 0;
    for (const v of bol) {
      const w = dot(n,v);
      if (w < .08) continue;
      totaal += w;
      gewicht.push(w);
      // Een vrijwel evenwijdig stukje van het ontvangende vlak overslaan.
      for (let j = 0; j < 32; j++) {
        const m = normaal[j];
        zijde.push(m && dot(m,v) < -.065 && dot(n,m) < .82 ? 1 : 0);
      }
      let vorig = 0;
      for (let t = .85; t <= bereik-1; t += .74) {
        const [x,y,z] = v.map((a,i) => Math.round(.40*n[i] + t*a));
        const p = x + y*B + z*laag;
        if (p === vorig || x*n[0] + y*n[1] + z*n[2] < .45) continue;
        vorig = p;
        sprong.push(p);
        licht.push((1 - (t/bereik)**2)**1.55 / (1 + (t/(.75*bereik))**2));
      }
      einde.push(sprong.length);
    }
    return { sprong: Int32Array.from(sprong), einde: Int32Array.from(einde),
      gewicht: Float32Array.from(gewicht, w => w/totaal), zijde: Uint8Array.from(zijde),
      licht: Float32Array.from(licht) };
  });
}

// Slechts één kapiteel tegelijk in het tijdelijke rooster. Op de schijf komen
// alleen de bezette delen met meetbare schaduw, in hetzelfde formaat als de hal.
const hergebruik = new Map();
export function belichtFijn(r) {
  // Gelijke reikwijdte in meters op elk niveau. Rond naar een heel vak
  // voor de lege buitenrand in het opgeslagen bestand.
  const bereik = RAND*r.s/S, rand = Math.ceil(bereik/8)*8;
  const { B, D, H, vakken, rij, laag, blokken } = r, L = B*D;
  const vlak = new Uint8Array(L*H), dicht = new Uint8Array(L*H);
  const sleutel = [B,L,bereik].join('/');
  if (!hergebruik.has(sleutel)) hergebruik.set(sleutel,stralen(B,L,bereik));
  const punten = new Uint32Array(r.stat().treffers), richtingen = hergebruik.get(sleutel);
  let aantal = 0;
  for (let i = 0; i < vakken.length; i++) {
    if (!vakken[i]) continue;
    const t = vakken[i] - 512, bron = blokken[t >>> 20], van = t & 1048575;
    const u = (i%rij)*8, v = Math.floor(i%laag/rij)*8, w = Math.floor(i/laag)*8;
    for (let k = 0; k < 512; k++) {
      const n = bron[van+k];
      if (!n) continue;
      const x = u+(k&7), y = v+((k>>3)&7), z = w+(k>>6), p = x + B*y + L*z;
      vlak[p] = n;
      if (x >= rand && y >= rand && z >= rand && x < B-rand && y < D-rand && z < H-rand) punten[aantal++] = p;
    }
  }
  for (let j = 0; j < aantal; j++) {
    const p = punten[j], { sprong, einde, zijde, licht, gewicht } = richtingen[vlak[p]];
    let som = 0;
    for (let i = 0; i < einde.length; i++) {
      for (let k = i ? einde[i-1] : 0; k < einde[i]; k++) {
        const m = vlak[p + sprong[k]];
        if (m && zijde[i*32+m]) { som += gewicht[i] * licht[k]; break; }
      }
    }
    dicht[p] = Math.round(som*255);
  }
  // Filter binnen één cel langs vlakken met een vergelijkbare richting.
  const rondom = normaal.map(n => {
    const lijst = [];
    for (let z = -1; z <= 1; z++) for (let y = -1; y <= 1; y++) for (let x = -1; x <= 1; x++) {
      const r2 = x*x + y*y + z*z;
      if (!r2 || Math.abs(n[0]*x + n[1]*y + n[2]*z) > 1.01) continue;
      let masker = 0;
      normaal.forEach((m,k) => { if (m[0]*n[0]+m[1]*n[1]+m[2]*n[2] > .58) masker |= 1<<k; });
      lijst.push([x + B*y + L*z, masker, .54**r2]);
    }
    return lijst;
  });
  const uit = new Uint16Array(512), hist = Array(8).fill(0);
  function vak(X,Y,Z) {
    if (X < rand || Y < rand || Z < rand || X >= B-rand || Y >= D-rand || Z >= H-rand) return null;
    const begin = X + Y*B + Z*L;
    uit.fill(0);
    let actief = false;
    for (let i = 0; i < 512; i++) {
      const p = begin + (i&7) + ((i>>3)&7)*B + (i>>6)*L, n = vlak[p];
      if (!n) continue;
      let som = 1.8*dicht[p], gewicht = 1.8;
      for (const [stap,masker,w] of rondom[n]) {
        if (masker & (1<<vlak[p+stap])) { som += dicht[p+stap]*w; gewicht += w; }
      }
      // Een kleine stap in helderheid houdt ook de zacht belichte steen
      // achter de krullen vrij van duidelijk zichtbare helderheidsbanden.
      const q = Math.min(40, Math.round(.69*som/(255*gewicht*.008)));
      if (q < 2) continue;
      uit[i] = n | (q<<8);
      hist[(q-1)>>3]++; actief = true;
    }
    return actief ? uit : null;
  }
  return { vak, hist };
}

export function bakFijn(data, inhoud) {
  const delen = uitsneden(data, inhoud);
  if (!delen.length) return;
  const velden = delen.map(({ gebied }) => raster(...gebied));
  const raakt = (r,x,y,z,a) => x+a >= r.x0 && x-a <= r.x0+r.B/S &&
    y+a >= r.y0 && y-a <= r.y0+r.D/S && z+a >= r.z0 && z-a <= r.z0+r.H/S;
  leesVorm(data, inhoud, (p,a,b,c) => {
    for (const r of velden) r.driehoek(p,a,b,c);
  }, true, (_,x,y,z,a) => velden.some(r => raakt(r,x,y,z,a)));
  const stukken = [];
  for (const [k,r] of velden.entries()) {
    const { bytes, groepen, bladen } = pak(r, null, belichtFijn);
    Object.assign(delen[k], { groepen, bladen, lengte: bytes.length });
    stukken.push(bytes);
  }
  const bestand = deflateRawSync(Buffer.concat(stukken), { level: 6 });
  const merk = createHash('sha1').update(bestand).digest('hex').slice(0,10);
  writeFileSync(join(data, 'contact_fijn.bin'), bestand);
  console.log('Snijwerk', delen.length, 'kaarten', bestand.length, 'bytes', merk);
  return { merk, bytes: bestand.length, delen };
}
