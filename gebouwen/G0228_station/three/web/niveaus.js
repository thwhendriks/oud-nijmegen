// Detailniveaus per blok in de browser: kiest per beeld welke blokjes getekend worden (zie gereedschap/niveaus.mjs).
//
// Een blokje komt in beeld als de afwijking van zijn eigen groep op het scherm kleiner is dan `foutPx` en die van
// zijn ouder groter: zo ligt er op elke plek precies één niveau. Wat buiten beeld valt of met de rug naar de
// camera staat, wordt overgeslagen. Alle gekozen stukken gaan in één tekenopdracht naar de videokaart
// (WEBGL_multi_draw). three.js kent die opdracht alleen voor een BatchedMesh; de meshes doen zich daarom zo voor,
// en de shaders zetten het bijbehorende stuk code uit (zonderBundel).
import * as THREE from 'three';

export const zonderBundel = (shader) => { shader.vertexShader = '#undef USE_BATCHING\n' + shader.vertexShader; };

export function leesNiveaus(buf) {
  const n = new DataView(buf).getUint32(0, true), basis = 4 + n;
  const uit = new Map();
  for (const k of JSON.parse(new TextDecoder().decode(new Uint8Array(buf, 4, n)))) {
    const B = k.blokjes;
    uit.set(k.naam, {
      fijnst: k.fijnst, B, G: k.groepen,
      bol: new Float32Array(buf, basis + k.bol, B * 4), kegel: new Int16Array(buf, basis + k.kegel, B * 4),
      tel: new Uint16Array(buf, basis + k.tel, B), zelf: new Uint32Array(buf, basis + k.zelf, B),
      ouder: new Int32Array(buf, basis + k.ouder, B), groep: new Float32Array(buf, basis + k.groep, k.groepen * 5),
    });
  }
  return uit;
}

const vlakken = new Float64Array(24);
const M = new THREE.Matrix4();
function zetVlakken(camera) {
  const e = M.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse).elements;
  for (let i = 0; i < 6; i++) {
    const r = i >> 1, s = i & 1 ? -1 : 1;
    const a = e[3] + s * e[r], b = e[7] + s * e[4 + r], c = e[11] + s * e[8 + r], d = e[15] + s * e[12 + r];
    const l = Math.hypot(a, b, c);
    vlakken[i * 4] = a / l; vlakken[i * 4 + 1] = b / l; vlakken[i * 4 + 2] = c / l; vlakken[i * 4 + 3] = d / l;
  }
}

// inst: { foutPx, hoogtePx, schaduwFout, aan, grover: { zone: factor } }, gedeeld door alle meshes en elk beeld bijgewerkt door de kijker.
// Met aan = false tekent hij altijd alles op het fijnste niveau, om te vergelijken.
export function maakBlokken(mesh, d, inst, zone) {
  const bytes = mesh.geometry.index.array.BYTES_PER_ELEMENT;
  const start = new Uint32Array(d.B);
  for (let i = 0, s = 0; i < d.B; i++) { start[i] = s; s += d.tel[i] * 3; }
  const goed = new Uint8Array(d.G);
  mesh.isBatchedMesh = true;
  mesh._colorsTexture = null; mesh._matricesTexture = null; mesh._indirectTexture = null;
  mesh._multiDrawStarts = new Int32Array(d.B);
  mesh._multiDrawCounts = new Int32Array(d.B);
  mesh._multiDrawCount = 0;
  const diepte = new THREE.MeshDepthMaterial();
  diepte.onBeforeCompile = zonderBundel;
  mesh.customDepthMaterial = diepte;

  function kies(camera, schaduw) {
    const { bol, kegel, tel, zelf, ouder, groep, B, G } = d;
    zetVlakken(camera);
    const p = camera.matrixWorld.elements, cx = p[12], cy = p[13], cz = p[14];
    // welke groepen zijn fijn genoeg?
    goed[0] = 1;
    if (!inst.aan) goed.fill(0, 1);
    else if (schaduw) for (let g = 1; g < G; g++) goed[g] = groep[g * 5 + 4] <= inst.schaduwFout ? 1 : 0;
    else {
      const perMeter = inst.hoogtePx * 0.5 * camera.projectionMatrix.elements[5] / (inst.foutPx * (inst.grover[zone] || 1));
      for (let g = 1, o = 5; g < G; g++, o += 5) {
        const x = groep[o] - cx, y = groep[o + 1] - cy, z = groep[o + 2] - cz;
        const afstand = Math.max(0.1, Math.sqrt(x * x + y * y + z * z) - groep[o + 3]);
        goed[g] = groep[o + 4] * perMeter <= afstand ? 1 : 0;
      }
    }
    const S = mesh._multiDrawStarts, C = mesh._multiDrawCounts;
    let n = 0, eind = -1;
    keus: for (let i = 0, o = 0; i < B; i++, o += 4) {
      if (!goed[zelf[i]] || (ouder[i] >= 0 && goed[ouder[i]])) continue;
      const x = bol[o], y = bol[o + 1], z = bol[o + 2], r = bol[o + 3];
      if (inst.aan) for (let v = 0; v < 24; v += 4) if (vlakken[v] * x + vlakken[v + 1] * y + vlakken[v + 2] * z + vlakken[v + 3] < -r) continue keus;
      if (inst.aan && !schaduw && kegel[o + 3] < 32767) {
        const dx = x - cx, dy = y - cy, dz = z - cz;
        if ((dx * kegel[o] + dy * kegel[o + 1] + dz * kegel[o + 2]) / 32767 >= (kegel[o + 3] / 32767) * Math.sqrt(dx * dx + dy * dy + dz * dz) + r) continue;
      }
      const s = start[i], t = tel[i] * 3;
      if (s === eind) C[n - 1] += t;                 // sluit aan op het vorige stuk: één opdracht
      else { S[n] = s * bytes; C[n] = t; n++; }
      eind = s + t;
    }
    mesh._multiDrawCount = n;
  }
  mesh.onBeforeRender = (r, s, camera) => kies(camera, false);
  mesh.onBeforeShadow = (r, o, camera, schaduwCamera) => kies(schaduwCamera, true);
}
