// Meet de geometrie in de fijnste webvorm, onafhankelijk van materiaalnamen.
// De beoordeling is lokaal. Een raam met veel vlakke driehoeken verdient op
// zichzelf geen kleinere cellen. Een reeks smalle plooien in die wand wel.
import { createHash } from 'node:crypto';
import { writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { deflateRawSync } from 'node:zlib';
import { raster, pak } from './contact3d.mjs';
import { belichtFijn } from './contact_fijn.mjs';
import { leesVorm } from './contact_bak.mjs';
import { GEBIEDEN } from '../web/volledig/contactkaart.js';

const [X,Y,Z,B,D,H] = GEBIEDEN.at(-1);
export function analyse() {
  // 62,5 mm per buurt. Alleen bezochte buurten krijgen opslag.
  const index = new Map(), blokken = [];
  const velden = 11;
  function driehoek(p,a,b,c) {
    const x = p[a], y = p[a+1], z = p[a+2];
    let u = p[b]-x, v = p[b+1]-y, w = p[b+2]-z;
    let r = p[c]-x, s = p[c+1]-y, t = p[c+2]-z;
    const i = v*t-w*s, j = w*r-u*t, k = u*s-v*r;
    const area2 = Math.sqrt(i*i+j*j+k*k);
    if (area2 < 1e-10) return;
    const l = u*u+v*v+w*w, m = r*r+s*s+t*t, n = (r-u)**2+(s-v)**2+(t-w)**2;
    const lang = Math.sqrt(Math.max(l,m,n)), breed = area2/lang;
    if (breed > .095) return;
    // Verdeel lange stroken over de lengte. Het gewicht is het oppervlak,
    // onafhankelijk van het aantal driehoeken waarmee een vlak is beschreven.
    const aantal = Math.min(64,Math.ceil(lang*24));
    const gewicht = area2/(2*aantal), nx = i/area2, ny = j/area2, nz = k/area2;
    let ax = x, ay = y, az = z;
    if (l > n && l >= m) {
      ax += r; ay += s; az += t;
      u -= r; v -= s; w -= t; r = x-ax; s = y-ay; t = z-az;
    } else if (m > n) {
      ax += u; ay += v; az += w;
      r -= u; s -= v; t -= w; u = x-ax; v = y-ay; w = z-az;
    }
    // De hoogte in de driehoek neemt lineair toe en dan weer af.
    // Verdeel de deeloppervlakken naar die hoogte over de langste zijde.
    const voet = ((u-r)*u+(v-s)*v+(w-t)*w)/(lang*lang);
    for (let h = 0; h < aantal; h++) {
      const f = (h+.5)/aantal;
      const deel = aantal === 1 ? 2/3 : Math.sqrt(f < voet ? f/voet : (1-f)/(1-voet));
      const g = aantal === 1 ? 1/3 : f < voet ? 1-deel+deel*(1-voet)/2 : deel*(1-voet)/2;
      const e = aantal === 1 ? 1/3 : f < voet ? deel*voet/2 : 1-deel+deel*voet/2;
      const px = ax + g*u + e*r, py = ay + g*v + e*s, pz = az + g*w + e*t;
      if (px < X || px >= X+B || py < Y || py >= Y+D || pz < Z || pz >= Z+H) continue;
      const id = Math.floor((px-X)*16) + 16*B*(Math.floor((py-Y)*16) + 16*D*Math.floor((pz-Z)*16));
      let q = index.get(id);
      if (q === undefined) {
        q = index.size;
        if (!(q & 16383)) blokken.push(new Float32Array(16384*velden));
        index.set(id,q);
      }
      const buf = blokken[q >> 14], o = (q & 16383)*velden;
      buf[o] += gewicht;
      if (breed < .028) buf[o+1] += gewicht;
      if (breed < .012) buf[o+2] += gewicht;
      // Tweede moment van de normaal. Ook een dubbelzijdig vlak blijft vlak.
      buf[o+3] += gewicht*nx*nx; buf[o+4] += gewicht*ny*ny;
      buf[o+5] += gewicht*nx*ny; buf[o+6] += gewicht*nx*nz; buf[o+7] += gewicht*ny*nz;
      buf[o+8] += gewicht*px; buf[o+9] += gewicht*py; buf[o+10] += gewicht*pz;
    }
  }
  function meet() {
    const plaatsen = new Map();
    for (const q of index.values()) {
      const buf = blokken[q >> 14], o = (q & 16383)*velden, a = buf[o];
      const xx = buf[o+3]/a, yy = buf[o+4]/a, zz = 1-xx-yy;
      const spreiding = 1-xx**2-yy**2-zz**2-2*(buf[o+5]**2+buf[o+6]**2+buf[o+7]**2)/(a*a);
      if (spreiding < .085 || buf[o+1] < .000015) continue;
      const x = buf[o+8]/a, y = buf[o+9]/a, z = buf[o+10]/a;
      const i = Math.round(x*2), j = Math.round(y*2), k = Math.round(z*2);
      const id = i + 1024*(j + 1024*k);
      if (!plaatsen.has(id)) plaatsen.set(id,{ midden:[i/2,j/2,k/2], waarde:0, klein:0, fijn:0, aantal:0, doel:[0,0,0] });
      const vak = plaatsen.get(id);
      const waarde = Math.min(a, .006)*spreiding*Math.sqrt(buf[o+1]/a);
      vak.waarde += waarde; vak.klein += waarde*buf[o+1]/a; vak.fijn += waarde*buf[o+2]/a;
      vak.aantal++;
      vak.doel[0] += waarde*x; vak.doel[1] += waarde*y; vak.doel[2] += waarde*z;
    }
    const lijst = [];
    for (const v of plaatsen.values()) {
      if (v.aantal < 4 || v.waarde < .001) continue;
      v.doel = v.doel.map(x => x/v.waarde);
      v.klein /= v.waarde; v.fijn /= v.waarde;
      v.score = v.waarde*(1+v.fijn);
      lijst.push(v);
    }
    return lijst.sort((a,b) => b.score-a.score);
  }
  return { driehoek, meet };
}
export function zoek(data,inhoud) {
  const a = analyse();
  const drie = leesVorm(data,inhoud,a.driehoek,true);
  const plaatsen = a.meet();
  console.log('Vormonderzoek',drie,'driehoeken',plaatsen.length,'kandidaten');
  return plaatsen;
}

// In elke richting een meter per uitsnede. De sterkste vormen liggen in de
// centrale halve meter. De rest geeft ruimte aan schaduwstralen en overgang.
// Reserveer de eerder ingepakte uitsneden en verdeel de plaatsen over de bouw.
export function kies(plaatsen, bestaand = []) {
  const bezet = new Set(), gekozen = [], wijken = new Map();
  const tel = new Map([[256,18],[128,80],[64,200]]);
  const sleutel = (i,j,k) => i+1024*(j+1024*k);
  function vakken([x,y,z,b,d,h],marge) {
    const ids = [];
    for (let k = Math.floor((z+marge)*2); k < (z+h-marge)*2; k++)
      for (let j = Math.floor((y+marge)*2); j < (y+d-marge)*2; j++)
        for (let i = Math.floor((x+marge)*2); i < (x+b-marge)*2; i++) ids.push(sleutel(i,j,k));
    return ids;
  }
  for (const { gebied } of bestaand) for (const i of vakken(gebied,24/256)) bezet.add(i);
  for (const v of plaatsen) {
    const [x,y,z] = v.midden;
    if (v.score < .095 || x < X+.5 || x > X+B-.5 || y < Y+.5 || y > Y+D-.5 || z < Z+.5 || z > Z+H-.5) continue;
    // Eerst de beste kandidaat per omgeving, dan een tweede en zo verder.
    const id = sleutel(Math.floor(x/5),Math.floor(y/5),Math.floor(z/5));
    if (!wijken.has(id)) wijken.set(id,[]);
    wijken.get(id).push(v);
  }
  for (let ronde = 0; ronde < 6; ronde++) {
    for (const rij of wijken.values()) {
      while (rij.length) {
        const v = rij.shift(), basis = [...v.midden.map(x => x-.5),1,1,1];
        const ids = vakken(basis,0);
        if (ids.some(i => bezet.has(i))) continue;
        const s = v.score >= .36 && v.fijn >= .45 && tel.get(256) ? 256 :
          v.score >= .15 && v.fijn >= .22 && tel.get(128) ? 128 : 64;
        if (!tel.get(s)) continue;
        tel.set(s,tel.get(s)-1);
        for (const i of ids) bezet.add(i);
        gekozen.push({ gebied:[...basis,s], ...v });
        break;
      }
    }
  }
  return gekozen;
}

// Selecteer met de bollen van de vormblokken. Neem alle vaste buren mee,
// ook grote driehoeken die zelf geen aanleiding tot verfijning waren.
function vul(data,inhoud,velden) {
  const wijken = new Map(), id = (x,y,z) => x+512*(y+512*z);
  for (const r of velden) {
    for (let z = Math.floor(r.z0/2); z <= Math.floor((r.z0+1)/2); z++)
      for (let y = Math.floor(r.y0/2); y <= Math.floor((r.y0+1)/2); y++)
        for (let x = Math.floor(r.x0/2); x <= Math.floor((r.x0+1)/2); x++) {
          const i = id(x,y,z);
          if (!wijken.has(i)) wijken.set(i,[]);
          wijken.get(i).push(r);
        }
  }
  const buurt = [];
  let nummer = 0;
  function kiesBlok(_,x,y,z,a) {
    nummer++; buurt.length = 0;
    function neem(r) {
      if (r.nummer === nummer || x+a < r.x0 || x-a > r.x0+1 ||
          y+a < r.y0 || y-a > r.y0+1 || z+a < r.z0 || z-a > r.z0+1) return;
      r.nummer = nummer;
      buurt.push(r);
    }
    if (a > 3) {
      for (const r of velden) neem(r);
    } else {
      for (let k = Math.floor((z-a)/2); k <= Math.floor((z+a)/2); k++)
        for (let j = Math.floor((y-a)/2); j <= Math.floor((y+a)/2); j++)
          for (let i = Math.floor((x-a)/2); i <= Math.floor((x+a)/2); i++) {
            const rij = wijken.get(id(i,j,k));
            if (rij) for (const r of rij) neem(r);
          }
    }
    return buurt.length > 0;
  }
  leesVorm(data,inhoud,(p,a,b,c) => {
    for (const r of buurt) r.driehoek(p,a,b,c);
  },true,kiesBlok);
}

export function bakAuto(data,inhoud) {
  const lijst = kies(zoek(data,inhoud),inhoud.contactFijn?.delen);
  if (!lijst.length) return;
  const velden = lijst.map(v => raster(...v.gebied));
  vul(data,inhoud,velden);
  // Houd per niveau ruimte over voor de overige schalen. Werkelijke bezetting
  // telt, inclusief de twee lagen maskers. De zoektabel komt er apart bij.
  const over = { 256:7*1024**2, 128:7*1024**2, 64:5*1024**2 };
  const stukken = [], delen = [];
  for (const [k,r] of velden.entries()) {
    if (over[r.s] < 4096) continue;
    const { bytes, groepen, bladen, gpu } = pak(r,null,belichtFijn);
    if (!bladen || gpu > over[r.s]) continue;
    over[r.s] -= gpu;
    delen.push({ gebied:lijst[k].gebied, groepen, bladen, lengte:bytes.length });
    stukken.push(bytes);
  }
  if (!delen.length) return;
  const bestand = deflateRawSync(Buffer.concat(stukken),{level:6});
  const merk = createHash('sha1').update(bestand).digest('hex').slice(0,10);
  writeFileSync(join(data,'contact_auto.bin'),bestand);
  console.log('Automatische verfijning',delen.length,'kaarten',bestand.length,'bytes',merk);
  return { merk, bytes:bestand.length, delen };
}
