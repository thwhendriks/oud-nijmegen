// Pakt naast het tekenen uit wat er binnenkomt, zodat het beeld niet hapert: pagina's van het model en texturen (KTX2).
// Gewoon script (geen module), want de twee uitpakkers zijn dat ook. De pagina plakt die ervoor en stuurt de wasm mee: niet elke
// pagina mag vanuit een werker iets ophalen (zie Werkers in model.js).
/* global importScripts, MeshoptDecoder, BASIS */
if (typeof MeshoptDecoder === 'undefined') importScripts('lib/meshopt_decoder.js', 'lib/basis_transcoder.js');

const klaarMetMeshopt = MeshoptDecoder.ready;
let basis = null;
const klaarMetBasis = () => basis;

async function pagina({ data, tel, lengte, nd }) {
  // tel: aantal punten van 2, 3, 4 en 5 woorden; lengte: de bytes van die vier stromen; nd: driehoeken per blokje (min 1)
  await klaarMetMeshopt;
  const in_ = new Uint8Array(await new Response(new Blob([data]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer());
  let hoeken = 0;
  for (const n of nd) hoeken += ((n + 1) * 3 + 3) & ~3;
  const punten = tel.reduce((s, n, i) => s + n * (i + 2) * 4, 0), uit = new Uint8Array(punten + hoeken);
  let van = 0, naar = 0;
  tel.forEach((n, i) => {
    if (n) MeshoptDecoder.decodeVertexBuffer(uit.subarray(naar, naar + n * (i + 2) * 4), n, (i + 2) * 4, in_.subarray(van, van + lengte[i]));
    van += lengte[i]; naar += n * (i + 2) * 4;
  });
  for (const n of nd) {
    const h = (n + 1) * 3;
    let top = 0;
    for (let i = 0; i < h; i++) { const s = (top - in_[van + i]) & 255; uit[naar + i] = s; if (s === top) top++; }
    van += (h + 3) & ~3; naar += (h + 3) & ~3;
  }
  return { uit: uit.buffer };
}

async function textuur({ stukken, bytes, van, tot, soort }) {
  // stukken: [plek in het bestand, inhoud]; de maten die nog niet opgehaald zijn blijven leeg en worden niet gelezen
  const m = await klaarMetBasis(), b = new Uint8Array(bytes);
  for (const [plek, d] of stukken) b.set(new Uint8Array(d), plek);
  const f = new m.KTX2File(b);
  try {
    if (!f.isValid() || !f.startTranscoding()) throw new Error('geen geldige textuur');
    const alfa = f.getHasAlpha(), nr = soort[f.isUASTC() ? 'uastc' : 'etc1s'][alfa ? 1 : 0], maten = [];
    for (let k = van; k < tot; k++) {
      const i = f.getImageLevelInfo(k, 0, 0), d = new Uint8Array(f.getImageTranscodedSizeInBytes(k, 0, 0, nr[0]));
      if (!f.transcodeImage(d, k, 0, 0, nr[0], 0, -1, -1)) throw new Error('uitpakken mislukt');
      maten.push([i.origWidth, i.origHeight, d.buffer]);
    }
    return { uit: maten, formaat: nr[1], aantal: f.getLevels() };
  } finally { f.close(); f.delete(); }
}

onmessage = async ({ data: { id, taak, ...w } }) => {
  try {
    if (taak === 'begin') { basis = BASIS({ wasmBinary: w.wasm }).then((m) => { m.initializeBasis(); return m; }); await basis; postMessage({ id }); return; }
    const r = await (taak === 'pagina' ? pagina(w) : textuur(w));
    postMessage({ id, ...r }, taak === 'pagina' ? [r.uit] : r.uit.map((m) => m[2]));
  } catch (e) { postMessage({ id, fout: String(e?.message || e) }); }
};
