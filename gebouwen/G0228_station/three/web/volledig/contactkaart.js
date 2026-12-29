// Eén vak is een halve meter. De kaart loopt van x = -64 tot +64 m, van 12 m voor tot 68 m achter de gevel.
export const VAK = 32, DICHTHEID = 64, BREED = 256, DIEP = 160, LINKS = -64, VOOR = -12;

// Eén verwijzing met twee vloerhoogten per vak, plus de grijswaarden van alleen de bezette vakken.
// De nulkaart laat oude modellen zonder dit bestand dezelfde shader gebruiken.
export function contactkaart(device, kop, bytes) {
  const kopBytes = BREED * DIEP * 8;
  if (bytes && (!Number.isInteger(kop?.w) || !Number.isInteger(kop?.h) || kop.w <= 0 || kop.h <= 0 ||
      Math.max(kop.w, kop.h) > device.limits.maxTextureDimension2D || bytes.byteLength !== kopBytes + kop.w * kop.h)) {
    throw Error('Onjuiste maat van de vaste contactschaduw');
  }
  function maak(w, h, format, van, stap) {
    const size = bytes ? [w, h] : [1, 1];
    const texture = device.createTexture({ size, format, usage: GPUTextureUsage.TEXTURE_BINDING | GPUTextureUsage.COPY_DST });
    if (bytes) device.queue.writeTexture({ texture }, bytes, { offset: van, bytesPerRow: w * stap }, size);
    return texture;
  }
  return { vakken: maak(BREED, DIEP, 'rgba16uint', 0, 8), beeld: maak(kop?.w, kop?.h, 'r8unorm', kopBytes, 1), bytes: bytes?.byteLength || 0 };
}

// Kleine roosters per deel van het model. De assen zijn x, -z, y zoals in leesVorm.
// Het fijnste omspant de hal, de middelste het station met kappen en tunnel,
// de rest van het model valt in het grofste rooster. De maten zijn in meters.
export const GEBIEDEN = [
  [-16, -5, -1, 32, 22, 18, 32],
  [-64, -8, -6, 128, 80, 40, 16],
  [-224, -192, -12, 480, 280, 60, 8],
];

function aantal(x) {
  x -= (x >>> 1) & 0x55555555;
  x = (x & 0x33333333) + ((x >>> 2) & 0x33333333);
  return (((x + (x >>> 4)) & 0x0f0f0f0f) * 0x01010101) >>> 24;
}

// Indexeer de maskers eenmalig na het uitpakken. De eerste woorden verwijzen naar de
// drie roosters. Per niet-leeg knooppunt volgen een 64-bits masker en het adres van
// het eerste kind. Adressen zijn woordnummers, alleen de laatste stap telt bytes.
export function contactveld(koppen, delen, grens, fijn = null, automatisch = null) {
  const fout = () => { throw Error('Onjuiste maat van de ruimtelijke contactschaduw'); };
  const beginTabel = GEBIEDEN.length;
  if (koppen.length !== beginTabel || delen.length !== koppen.length) fout();
  // Een verwijzing per 4 m in het hele model. Alleen op bezette plaatsen
  // volgen 8³ verwijzingen naar de uitsneden, met een stap van 50 cm.
  const [X,Y,Z,B,D,H] = GEBIEDEN.at(-1), gebieden = GEBIEDEN.slice();
  const adressen = new Map(), wijken = new Map();
  let lengte = beginTabel;
  if (fijn || automatisch) lengte += B*D*H/64;
  delen = delen.slice();
  koppen = koppen.slice();
  function voegToe(kaart, soort) {
    if (!kaart) return;
    const extra = kaart.kop.delen;
    if (!Array.isArray(extra) || !extra.length || extra.length > (soort === 1 ? 128 : 320)) fout();
    let p = 0;
    for (const kop of extra) {
      const { gebied, lengte:n } = kop;
      if (gebied?.length !== 7 || !gebied.every(Number.isFinite) || !Number.isInteger(n) ||
          n <= 0 || p + n > kaart.bron.byteLength) fout();
      const [x,y,z,b,d,h,s] = gebied;
      if (soort === 1) {
        if (s !== 256 || ![b,d,h].every(a => a > 0 && a <= 2 && Number.isInteger(a*16)) ||
            ![x,y,z].every(a => Number.isInteger(a*16))) fout();
      } else if (![64,128,256].includes(s) || b !== 1 || d !== 1 || h !== 1 ||
                 ![x,y,z].every(a => Number.isInteger(a*2))) fout();
      if (x < X || x+b > X+B || y < Y || y+d > Y+D || z < Z || z+h > Z+H) fout();
      const marge = soort === 1 ? 24/s : 0;
      const start = lengte;
      lengte += 9;
      adressen.set(gebieden.length,{start,soort});
      for (let k = Math.floor((z-Z+marge)*2); k < (z+h-Z-marge)*2; k++)
        for (let j = Math.floor((y-Y+marge)*2); j < (y+d-Y-marge)*2; j++)
          for (let i = Math.floor((x-X+marge)*2); i < (x+b-X-marge)*2; i++) {
            const id = (i>>3) + B/4*((j>>3) + D/4*(k>>3));
            if (!wijken.has(id)) {
              wijken.set(id,{begin:lengte,tabel:new Uint32Array(512)});
              lengte += 512;
            }
            const { tabel } = wijken.get(id);
            const t = (i&7) + 8*(j&7) + 64*(k&7);
            if (tabel[t]) fout();
            tabel[t] = start;
          }
      gebieden.push(gebied);
      koppen.push(kop);
      delen.push(new Uint8Array(kaart.bron,p,n));
      p += n;
    }
    if (p !== kaart.bron.byteLength) fout();
  }
  voegToe(fijn,1);
  voegToe(automatisch,2);
  const indeling = koppen.map(({ groepen, bladen }, k) => {
    const [,,, b, d, h, s] = gebieden[k], n = b * d * h * (s / 16) ** 3;
    const breedte = k < beginTabel ? 1 : 2;
    const punten = (delen[k].byteLength - n - 8 * (groepen + bladen)) / breedte;
    if (!Number.isInteger(groepen) || groepen < 0 || groepen > n || !Number.isInteger(bladen) ||
        !Number.isInteger(punten) || bladen < groepen || bladen > groepen * 64 || punten < bladen || punten > bladen * 64) fout();
    const begin = lengte;
    lengte += n + 3 * (groepen + bladen) + Math.ceil(punten * breedte / 4);
    return { begin, n, groepen, bladen, punten, breedte };
  });
  if (lengte * 4 > grens) fout();
  const uit = new Uint32Array(lengte), bytes = new Uint8Array(uit.buffer);
  for (const [id,{begin,tabel}] of wijken) {
    uit[beginTabel+id] = begin;
    uit.set(tabel,begin);
  }
  indeling.forEach(({ begin, n, groepen, bladen, punten, breedte }, k) => {
    const bron = delen[k] instanceof Uint8Array ? delen[k] : new Uint8Array(delen[k]);
    const lezer = new DataView(bron.buffer, bron.byteOffset, bron.byteLength);
    if (k < beginTabel) {
      uit[k] = begin;
    } else {
      const [x,y,z,b,d,h,s] = gebieden[k], {start,soort} = adressen.get(k);
      uit.set([begin,x*s,y*s,z*s,b*s,d*s,h*s,s,soort],start);
    }
    let adres = begin + n;
    for (let i = 0; i < n; i++) {
      if (!bron[i]) continue;
      uit[begin + i] = adres;
      adres += 3;
    }
    const tak = begin + n, blad = tak + 3 * groepen, licht = blad + 3 * bladen;
    if (adres !== blad) fout();
    let p = n;
    function lijst(van, tot, start, stap) {
      let kind = start;
      for (let i = van; i < tot; i += 3, p += 8) {
        const a = lezer.getUint32(p, true), b = lezer.getUint32(p + 4, true);
        uit[i] = a; uit[i+1] = b; uit[i+2] = kind;
        kind += stap * (aantal(a) + aantal(b));
      }
      return kind;
    }
    if (lijst(tak, blad, blad, 3) !== licht || lijst(blad, licht, licht * 4, breedte) !== licht * 4 + punten * breedte) fout();
    bytes.set(bron.subarray(p), licht * 4);
  });
  return uit;
}
