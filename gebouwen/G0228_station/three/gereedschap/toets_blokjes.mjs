// node three/gereedschap/toets_blokjes.mjs
import assert from 'node:assert/strict';
import { mkdtempSync, readFileSync, rmSync, truncateSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { leesBlokjes, schrijfBlokjes } from './blokjes.mjs';
import { haalBlokjes } from '../web/volledig/model.js';

for (const n of [137, 9_999_999, 10_000_000, 11_346_883, 18_000_001]) {
  const map = mkdtempSync(join(tmpdir(), 'blokproef-'));
  try {
    const bron = Buffer.alloc(n, 'station Nijmegen'), kop = {};
    schrijfBlokjes(kop, bron, (naam, stuk) => {
      assert(stuk.length < 10_000_000);
      writeFileSync(join(map, naam), stuk);
    });
    assert.equal(!!kop.blokdelen, n >= 10_000_000);
    assert.deepEqual(leesBlokjes(map, kop), bron);
    const volgorde = [];
    async function haal(url, { naar } = {}) {
      const deel = readFileSync(join(map, url.slice('data/'.length)));
      if (!naar) return Uint8Array.from(deel).buffer;
      assert.equal(deel.length, naar.length);
      if (url.endsWith('_0.bin')) await new Promise(ok => setImmediate(ok));
      naar.set(deel);
      volgorde.push(url);
      return naar;
    }
    assert.deepEqual(Buffer.from(await haalBlokjes(kop, haal)), bron);
    if (kop.blokdelen) {
      assert.equal(volgorde.at(-1), 'data/blokjes_0.bin');
      truncateSync(join(map, 'blokjes_1.bin'), 1);
      assert.throws(() => leesBlokjes(map, kop), /Blokdeel 1/);
      await assert.rejects(haalBlokjes(kop, haal), assert.AssertionError);
    }
    console.log(n, kop.blokdelen || 'enkel bestand');
  } finally { rmSync(map, { recursive: true }); }
}
