// Genereert het glazuur voor Blender en de kijker uit de eigen penseeltekening.
// node three/gereedschap/makkum.mjs   (vanuit de gebouwmap, na npm ci in gereedschap)
// Geen opname, belichting of geschilderde schaduw in de kleurkaart.
import sharp from 'sharp';
import { readFileSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { fileURLToPath } from 'node:url';

sharp.concurrency(1);
const map = fileURLToPath(new URL('../../texturen/makkum/', import.meta.url));
const bron = readFileSync(join(map, 'beschildering.svg'));
const N = 2048, L = N / 8, mm = 1047 / N;  // 8 × 130,875 mm, de hele veldhoogte
const schilderwerk = await sharp(bron).removeAlpha().raw().toBuffer();
if (schilderwerk.length !== 3 * N * N) throw Error('Verwacht acht bij acht tegels op 2048 px');
const kleur = Buffer.alloc(3 * N * N), nr = Buffer.alloc(kleur.length);
const hoogte = new Float32Array(N * N);
const rand = (x) => Math.min(1, Math.max(0, x));
const byte = (x) => Math.round(255 * rand(x));
const glad = (t) => t * t * (3 - 2 * t);
const meng = (x, y, f) => x + (y - x) * f;
const punt = (x, y) => (x & (N - 1)) + (y & (N - 1)) * N;

// Periodieke golving op drie schalen. Iedere scherf heeft ook zijn eigen
// plaatsing, toon en glans. Het is de verf die verloopt, de rand blijft recht.
let zaad = 1894;
const toeval = () => ((zaad = Math.imul(1664525, zaad) + 1013904223 >>> 0) / 2147483648 - 1);
function ruis(n) {
  const d = Float32Array.from({ length: n * n }, toeval);
  const a = (x, y) => d[(x & (n - 1)) + (y & (n - 1)) * n];
  return (x, y) => {
    const u = x * n / N, v = y * n / N, i = Math.floor(u), j = Math.floor(v);
    const f = glad(u - i), g = glad(v - j);
    return meng(meng(a(i,j), a(i+1,j), f), meng(a(i,j+1), a(i+1,j+1), f), g);
  };
}
const breed = ruis(32), fijn = ruis(128), korrel = ruis(512);
const scherven = Array.from({length: 64}, () => Array.from({length: 7}, toeval));
const voeg = [153, 138, 115];
let somRuw = 0;
const som = [0,0,0], lineair = Array.from({length: 256}, (_, i) => i <= 10 ? i / 3294.6 : ((i / 255 + .055) / 1.055) ** 2.4);
for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
  // glTF voert (x+y, 1-z) uit. De eerste halve bloem staat aan de bies,
  // op 0,640 + 0,250 + 0,014 m. Onder het raam van F33161 ligt de as
  // van een medaillon bij u = -7,135 + 1,0288 m.
  const u = (x + .5 + 6106.2 / mm + L) % N, v = (y + .5 - 96 / mm + N) % N;
  const i = Math.floor((u + L / 2) / L), j = Math.floor((v + L / 2) / L);
  const [dx,dy,tint,glans,kant,scheef,draai] = scherven[(i & 7) + 8 * (j & 7)];
  const a = u - i * L, b = v - j * L, k = punt(x,y);
  const wolk = breed(x,y), streek = fijn(x,y), stip = korrel(x,y), stof = toeval();
  const px = u - .5 + 1.9*dx + 1.8*wolk + .95*streek + .43*stip - .005*draai*b;
  const py = v - .5 + 1.9*dy + 1.8*breed(y,x) + .95*fijn(y,x) + .43*korrel(y,x) + .005*draai*a;
  const l = Math.floor(px), m = Math.floor(py);
  const p = 3*punt(l,m), q = 3*punt(l+1,m), r = 3*punt(l,m+1), s = 3*punt(l+1,m+1);
  const d = (L / 2 - Math.max(Math.abs(a), Math.abs(b))) * mm + .13*streek + .07*stip;
  const mortel = 1 - glad(rand((d-.65)/.64)), zoom = 1 - glad(rand((d-.48)/2.4));
  const toon = 1 + .037*tint + .029*wolk + .021*streek + .014*stip + .012*stof - .064*zoom;
  for (let c=0;c<3;c++) {
    const verf = meng(meng(schilderwerk[p+c],schilderwerk[q+c],px-l),meng(schilderwerk[r+c],schilderwerk[s+c],px-l),py-m);
    const waarde = meng(verf*toon,voeg[c]*(1+.07*stip+.065*stof),mortel);
    kleur[3*k+c] = Math.round(Math.max(0, Math.min(255,waarde)));
    som[c] += lineair[kleur[3*k+c]];
  }
  // Hoogte in mm. Een afgeronde rand, een klein verschil tussen de tegels
  // en een dunne, licht golvende glazuurlaag geven een gebroken glimlijn.
  hoogte[k] = (1-mortel) * (.68 + .11*kant + .0013*(a*scheef+b*draai) +
    .065*wolk + .018*streek + .004*stip - .31*zoom);
  nr[k*3+2] = byte(meng(.237 + .039*glans + .022*wolk + .011*streek + .01*stip, .72, mortel));
  somRuw += nr[k*3+2]/255;
}
for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) {
  const dx = (hoogte[punt(x-1,y)] - hoogte[punt(x+1,y)])/(2*mm);
  const dy = (hoogte[punt(x,y+1)] - hoogte[punt(x,y-1)])/(2*mm);
  const f = .5 / Math.hypot(dx,dy,1), k = 3*punt(x,y);
  nr[k] = byte(.5 + dx*f);
  nr[k+1] = byte(.5 + dy*f);
}
for (const [naam, data] of Object.entries({kleur,nr})) {
  await sharp(data,{raw:{width:N,height:N,channels:3}}).png().toFile(join(map, naam+'.png'));
}
const tegel = {maat_m:[1.047,1.047], gemiddeld:som.map(x=>x/N**2), ruw_gemiddeld:somRuw/N**2};
writeFileSync(join(map,'tegel.json'),JSON.stringify(tegel,null,2)+'\n');
console.log(tegel);
