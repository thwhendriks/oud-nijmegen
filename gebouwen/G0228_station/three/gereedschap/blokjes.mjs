// Eén ononderbroken deflate-stroom, ook als hij voor de browser in stukken moet.
import { readFileSync } from 'node:fs';
import { join } from 'node:path';

export function schrijfBlokjes(kop, bron, schrijf) {
  if (bron.length < 10_000_000) {
    schrijf('blokjes.bin', bron);
    return;
  }
  const maat = Math.ceil(bron.length / Math.ceil(bron.length / 9_000_000));
  kop.blokdelen = [];
  for (let begin = 0; begin < bron.length; begin += maat) {
    const deel = bron.subarray(begin, begin + maat);
    schrijf(`blokjes_${kop.blokdelen.length}.bin`, deel);
    kop.blokdelen.push(deel.length);
  }
}

export function leesBlokjes(map, kop) {
  if (!kop.blokdelen) return readFileSync(join(map, 'blokjes.bin'));
  return Buffer.concat(kop.blokdelen.map((lengte, i) => {
    const deel = readFileSync(join(map, `blokjes_${i}.bin`));
    if (deel.length !== lengte) throw new Error(`Blokdeel ${i} heeft ${deel.length} in plaats van ${lengte} bytes`);
    return deel;
  }));
}
