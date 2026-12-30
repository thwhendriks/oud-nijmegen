import assert from 'node:assert/strict';
import { KUBUS_MAAT, MONSTERS, filterTabel, KubusFilter, halOvergang } from '../web/volledig/kubusfilter.js';

// Onafhankelijke berekening met de halve vector van de oorspronkelijke shader.
const gelijk = (a, b) => assert(Math.abs(a - b) < 1e-6 * Math.max(1, Math.abs(b)), a + ' tegenover ' + b);
assert.equal(KUBUS_MAAT, 256);
assert.deepEqual(MONSTERS, [0, 128, 128, 192, 256, 384]);
for (let mip = 1; mip <= 5; mip++) {
  const d = filterTabel(mip), n = MONSTERS[mip], r = 1 - Math.sqrt(1 - mip / 5);
  assert.equal(d.byteLength, 4112);
  let som = 0, j = 0;
  for (let i = 0; i < n; i++) {
    const x = (i + 0.5) / n;
    const fase = parseInt(i.toString(2).padStart(32, '0').split('').reverse().join(''), 2) * 2 ** -32 * 2 * Math.PI;
    const c = Math.sqrt((1 - x) / (1 + (r ** 4 - 1) * x)), s = Math.sqrt(1 - c * c);
    const z = 2 * c * c - 1;
    if (z <= 0) continue;
    const pdf = r ** 4 / (4 * Math.PI * (c * c * (r ** 4 - 1) + 1) ** 2);
    const lod = Math.max(0, 0.5 + 0.5 * Math.log2(1 / (n * pdf) / (4 * Math.PI / (6 * 256 ** 2))));
    const k = 4 + 4 * j++;
    gelijk(d[k], 2 * c * s * Math.cos(fase)); gelijk(d[k + 1], 2 * c * s * Math.sin(fase));
    gelijk(d[k + 2], z); gelijk(d[k + 3], lod);
    som += z;
  }
  assert.equal(j, d[0]); gelijk(d[1], som);
  assert(j <= 256 && d.slice(4 + 4 * j).every(v => v === 0));
}

globalThis.GPUBufferUsage = { UNIFORM: 1, COPY_DST: 2 };
const buffers = new Set();
const device = {
  queue: { writeBuffer(b, offset, d) { assert.equal(offset, 0); assert.equal(b.size, d.byteLength); b.data = d; } },
  createShaderModule: x => x,
  createRenderPipelineAsync({ fragment }) {
    assert.equal(fragment.targets.length, 3);
    return { getBindGroupLayout: () => fragment.entryPoint };
  },
  createBindGroup: ({ entries, layout }) => ({ layout, ...Object.fromEntries(entries.map(e => [e.binding, e.resource])) }),
  createBuffer({ size }) {
    const b = { size, destroy() { assert(buffers.delete(this)); } };
    buffers.add(b);
    return b;
  },
};
const motor = { device, formaat: 'rgba16float', luchtKlem: {} };
const filter = await KubusFilter.maak(motor);
assert.equal(filter.bytes, 20816);
const kaart = () => ({ createView(v) { return { kaart: this, ...v }; } });
const uit = kaart();
for (const laag of [0, 2, 9]) {
  const bron = kaart(), werk = filter.voor(bron);
  function toets(taken, mip, ruw) {
    assert.equal(taken.length, 2);
    for (const [j, { g, doelen }] of taken.entries()) {
      assert.equal(g.layout, ruw ? 'kernDrie' : 'kleinDrie');
      assert.equal(g[3].kaart, bron);
      assert.equal(g[3].dimension, 'cube');
      assert.equal(g[0].buffer.data[2], 256 >> mip);
      assert.equal(new Uint32Array(g[0].buffer.data.buffer)[0], j * 3);
      if (ruw) assert.deepEqual(g[4].buffer.data, filterTabel(mip));
      else { assert.equal(g[3].baseMipLevel, mip - 1); assert.equal(g[3].mipLevelCount, 1); }
      assert.equal(doelen.length, 3);
      for (const [k, d] of doelen.entries()) {
        assert.equal(d.kaart, ruw ? uit : bron);
        assert.equal(d.baseMipLevel, mip); assert.equal(d.mipLevelCount, 1);
        assert.equal(d.baseArrayLayer, (ruw ? laag * 6 : 0) + j * 3 + k);
        assert.equal(d.arrayLayerCount, 1);
      }
    }
  }
  assert.equal(werk.halveer.length, 8);
  werk.halveer.forEach((taken, i) => toets(taken, i + 1, false));
  for (let mip = 1; mip <= 5; mip++) toets(werk.ruwer(uit, laag, mip), mip, true);
}
const zaal = kaart(), overgang = (await halOvergang(motor))(zaal, uit, 2);
let aantal = 0;
overgang({ beginRenderPass({ colorAttachments }) {
  const k = aantal++, kant = 3 * (k % 2), mip = Math.floor(k / 2);
  assert.equal(colorAttachments.length, 3);
  for (const [j, { view, loadOp, storeOp }] of colorAttachments.entries()) {
    assert.equal(view.kaart, uit); assert.equal(view.baseArrayLayer, 12 + kant + j);
    assert.equal(view.baseMipLevel, mip); assert.equal(loadOp, 'load'); assert.equal(storeOp, 'store');
  }
  return {
    setPipeline() {}, draw(n) { assert.equal(n, 3); }, end() {},
    setBlendConstant(kleur) { assert.deepEqual(kleur, Array(4).fill(0.25)); },
    setBindGroup(i, g) {
      assert.equal(g[0].kaart, zaal); assert.equal(g[0].baseArrayLayer, kant);
      assert.equal(g[0].arrayLayerCount, 3); assert.equal(g[0].baseMipLevel, mip);
    },
  };
} }, 0.25);
assert.equal(aantal, 12);
filter.weg();
assert.equal(buffers.size, 0);
console.log('Kubusfilter goed op vijf ruwheden, acht verkleiningen, drie doellagen en alle vlakken van de hal.');
