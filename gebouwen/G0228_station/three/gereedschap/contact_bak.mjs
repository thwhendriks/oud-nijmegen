// De vaste voetafdruk van een wand, zuil of hekje uit het fijnste niveau van de webvorm.
// Werkt op de al geknipte site. Er is geen Blenderbestand, camera of zonrichting nodig.
import { createHash } from 'node:crypto';
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { inflateRawSync, deflateRawSync } from 'node:zlib';
import { leesBlokjes } from './blokjes.mjs';
import { MeshoptDecoder } from 'meshoptimizer';
import { VAK, DICHTHEID, BREED, DIEP, LINKS, VOOR } from '../web/volledig/contactkaart.js';

await MeshoptDecoder.ready;
const P = DICHTHEID, B = BREED * VAK, H = DIEP * VAK, REIK = 14;  // 22 cm, de realtime laag gaat verder

// Doorsneden in de assen van de tekening (x, -z). Halvloer uit het model, andere hoogten
// uit de doorsneden van hoofd- en middenperron in gebouw.toml, peil 55 cm onder straat.
// Alleen de vloer dicht bij dit profiel ontvangt de kaart. De tunnel ligt er ruim onder.
const banen = [
  [-12, -4, .095, .095], [-4, 15, .64, .64], [15, 28.42, .60, .60],
  [28.42, 37, .60, .345], [49.5, 51.2, .335, .38], [51.2, 53, .38, .413],
  [53, 54.5, .413, .434], [54.5, 56, .434, .446], [56, 59, .446, .446],
  [59, 60.5, .446, .434], [60.5, 62, .434, .413], [62, 63.8, .413, .38], [63.8, 65.5, .38, .335],
];
const peil = ([van, tot, a, b], d) => a + (b - a) * (d - van) / (tot - van);
const hoogten = [.016, .039, .083, .16];

// Dezelfde stromen als in werker.js. Standaard alleen vaste geometrie nabij de vloer.
export function leesVorm(data, inhoud, verwerk, alles = false, kies = null) {
  const { kop, paginas, groepen } = inhoud.vorm;
  const buf = inflateRawSync(leesBlokjes(data, kop));
  const veld = (n, T) => { const [, o, l] = kop.velden[n]; return new T(buf.buffer, buf.byteOffset + o, l); };
  const bol = veld('bol', Float32Array), o = veld('o', Float32Array), zelf = veld('zelf', Uint32Array);
  const groep = veld('groep', Uint16Array), punt = veld('punt', Uint16Array), hoek = veld('hoek', Uint16Array), nd = veld('nd', Uint8Array);
  const vast = groepen.map(({ naam }) => {
    const g = inhoud.groepen[naam];
    return g.soort !== 'glas' && !g.wijzer && !/vitrage|doek|gras|water|draad/.test(naam);
  });
  const nodig = (i) => {
    const p = i * 4, r = bol[p + 3];
    return !zelf[i] && vast[groep[i]] &&
      (!kies || kies(groep[i], bol[p], -bol[p+2], bol[p+1], r)) && (alles || (o[3 * i + 1] <= .81 && bol[p + 1] + r >= .10 &&
      bol[p] + r >= LINKS && bol[p] - r < LINKS + B / P && -bol[p + 2] + r >= VOOR && -bol[p + 2] - r < VOOR + H / P));
  };
  const pos = new Float64Array(256 * 3);
  let open = -1, bestand, aantal = 0;
  for (const rij of paginas) {
    const [nr, van, bytes, begin, n] = rij, eind = begin + n;
    let i = begin;
    while (i < eind && !nodig(i)) i++;
    if (i === eind) continue;
    if (nr !== open) { bestand = readFileSync(join(data, 'vorm_' + nr + '.bin')); open = nr; }
    const bron = inflateRawSync(bestand.subarray(van, van + bytes));
    const punten = new Uint16Array(2 * (rij[6] * 2 + rij[7] * 3 + rij[8] * 4));
    let plek = 0, einde = 0;
    for (let k = 0; k < 3; k++) {
      const tel = rij[6 + k], lengte = rij[9 + k], stap = (k + 2) * 4;
      if (tel) MeshoptDecoder.decodeVertexBuffer(new Uint8Array(punten.buffer, einde, tel * stap), tel, stap, bron.subarray(plek, plek + lengte));
      plek += lengte; einde += tel * stap;
    }
    for (; i < eind; i++) {
      if (!nodig(i)) continue;
      const { woorden, stap } = groepen[groep[i]];
      let h = plek + hoek[i] * 4 - einde, top = 0;
      const lees = () => {
        const j = (top - bron[h++]) & 255, a = j * 3;
        if (j === top) {
          top++;
          const p = 2 * (punt[i] + j * woorden);
          pos[a] = o[3 * i] + punten[p] * stap[0];
          pos[a + 1] = -o[3 * i + 2] - punten[p + 2] * stap[2];
          pos[a + 2] = o[3 * i + 1] + punten[p + 1] * stap[1];
        }
        return a;
      };
      for (let j = 0; j <= nd[i]; j++) verwerk(pos, lees(), lees(), lees(), groep[i]);
      aantal += nd[i] + 1;
    }
  }
  return aantal;
}

// Raster de snijlijnen, ook wanneer een dunne stijl tussen twee beeldpunten valt.
// Elk bit geeft aan of de vorm op die hoogte de straal kan onderscheppen.
function doorsnede(masker) {
  function lijn(x, d, x1, d1, bit, van, tot) {
    const dx = x1 - x, dd = d1 - d, m = Math.max(1, Math.ceil(P * 1.6 * Math.max(Math.abs(dx), Math.abs(dd))));
    for (let j = 0; j <= m; j++) {
      const y = d + dd * (j / m);
      if (y < van || y >= tot) continue;
      const u = Math.floor((x + dx * (j / m) - LINKS) * P), v = Math.floor((y - VOOR) * P);
      if (u >= REIK && u < B - REIK && v >= REIK && v < H - REIK) masker[v * B + u] |= bit;
    }
  }
  return (p, a, b, c) => {
    const laag = Math.min(p[a+2], p[b+2], p[c+2]), hoog = Math.max(p[a+2], p[b+2], p[c+2]);
    if (laag > .81 || hoog < .10 || hoog - laag < .0001) return;
    const min = Math.min(p[a+1], p[b+1], p[c+1]), max = Math.max(p[a+1], p[b+1], p[c+1]);
    for (const baan of banen) {
      if (max < baan[0] || min >= baan[1]) continue;
      const A = p[a+2] - peil(baan,p[a+1]), B = p[b+2] - peil(baan,p[b+1]), C = p[c+2] - peil(baan,p[c+1]);
      for (let k = 0; k < hoogten.length; k++) {
        const y = hoogten[k];
        if ((A < y) === (B < y) && (A < y) === (C < y)) continue;
        // I ligt als enige boven of onder het snijvlak.
        const i = (B < y) === (C < y) ? a : (A < y) === (C < y) ? b : c;
        const j = i === a ? b : a, l = i === c ? b : c;
        const h = i === a ? A : i === b ? B : C;
        const s = (y-h)/((j === a ? A : B)-h), t = (y-h)/((l === b ? B : C)-h);
        lijn(p[i]+s*(p[j]-p[i]), p[i+1]+s*(p[j+1]-p[i+1]), p[i]+t*(p[l]-p[i]), p[i+1]+t*(p[l+1]-p[i+1]), 1 << k, baan[0], baan[1]);
      }
    }
  };
}

// Voor elke richting telt alleen de sterkste afscherming. Een hoge, zwevende rand
// telt veel lichter dan dezelfde rand onderaan. Afstand in de echte wereld.
function horizon(masker) {
  const richtingen = 32, stap = new Int32Array(richtingen * REIK), gewicht = new Float32Array(REIK * 16);
  for (let k = 0; k < richtingen; k++) {
    const a = (k + .5) * 2 * Math.PI / richtingen;
    for (let j = 1; j <= REIK; j++) stap[k * REIK + j - 1] = Math.round(j * Math.cos(a)) + B * Math.round(j * Math.sin(a));
  }
  for (let j = 0; j < REIK; j++) {
    const d = (j + .65) / P;
    for (let m = 1; m < 16; m++) {
      let som = 0;
      for (let k = 0; k < 4; k++) {
        if (!(m & (1 << k))) continue;
        const a = [0,.027,.059,.12][k], b = [.027,.059,.12,.215][k];
        // Integraal van het diffuse licht over de hoogtehoek van dit stukje.
        som += (b*b/(d*d+b*b) - a*a/(d*d+a*a)) / (1 + 44 * (d*d + hoogten[k] ** 2));
      }
      gewicht[j*16+m] = som * Math.max(0, 1 - (d/.22) ** 2);
    }
  }
  return (p) => {
    let som = 0;
    for (let k = 0; k < stap.length; k += REIK) {
      let sterkst = 0;
      for (let j = 0; j < REIK; j++) {
        const m = masker[p + stap[k + j]];
        if (m) sterkst = Math.max(sterkst, gewicht[j*16+m]);
      }
      som += sterkst;
    }
    return Math.min(.60, .94 * som / richtingen);
  };
}

export function bakContact(data, inhoud) {
  const masker = new Uint8Array(B * H);
  const aantal = leesVorm(data, inhoud, doorsnede(masker)), meet = horizon(masker);
  // Reken alleen rond de snijlijnen. Rand van één punt uit het buurvak voor bilineaire filtering.
  const buurt = new Uint8Array(B * H);
  for (let p = 0; p < masker.length; p++) if (masker[p]) {
    for (let i = p - REIK * B; i <= p + REIK * B; i += B) buurt.fill(1, i - REIK, i + REIK + 1);
  }
  const vakken = new Uint16Array(BREED * DIEP * 4), lijst = [], zijde = VAK + 2;
  for (let v = 0; v < DIEP; v++) {
    const d = VOOR + v * VAK / P, baan = banen.find(([a,b]) => d + .5 * VAK / P >= a && d + .5 * VAK / P < b);
    if (!baan) continue;
    for (let u = 0; u < BREED; u++) {
      const begin = (v * B + u) * VAK, vak = new Uint8Array(zijde * zijde);
      let top = 0;
      for (let j = -1; j <= VAK; j++) {
        const rij = begin + B * j;
        for (let i = -1; i <= VAK; i++) {
          const p = rij + i;
          if (!buurt[p] || i + u * VAK < 0 || i + u * VAK >= B) continue;
          const waarde = Math.round(128 * meet(p));
          vak[(j+1)*zijde+i+1] = waarde * 2;
          top = Math.max(top, waarde);
        }
      }
      if (!top) continue;
      const kop = 4 * (v * BREED + u);
      vakken[kop] = 1 + (lijst.length % 60) * zijde;
      vakken[kop+1] = 1 + Math.floor(lijst.length / 60) * zijde;
      vakken[kop+2] = Math.round(1000 * peil(baan,d));
      vakken[kop+3] = Math.round(1000 * peil(baan,d + VAK / P));
      lijst.push(vak);
    }
  }
  const w = 60 * zijde, h = Math.ceil(lijst.length / 60) * zijde;
  if (!h || h > 8192) throw Error('Onverwachte omvang van de contactschaduw ' + w + ' × ' + h);
  const beeld = new Uint8Array(w * h);
  lijst.forEach((vak, n) => {
    const start = (Math.floor(n/60) * w + n%60) * zijde;
    for (let j = 0; j < zijde; j++) beeld.set(vak.subarray(j*zijde, (j+1)*zijde), start + j*w);
  });
  const bestand = deflateRawSync(Buffer.concat([Buffer.from(vakken.buffer), beeld]), { level: 9 });
  const merk = createHash('sha1').update(bestand).digest('hex').slice(0, 10);
  writeFileSync(join(data, 'contact.bin'), bestand);
  console.log('contactschaduw', { aantal, vakken: lijst.length, w, h, bytes: bestand.length, merk });
  return { w, h, bytes: bestand.length, merk };
}
