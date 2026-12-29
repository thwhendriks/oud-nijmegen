const $=id=>document.getElementById(id);
const naam={main:'Vorige versie',proef:'Volledig detail',gelijk:'Vereenvoudigd',licht:'Lichte versie'};
const weer={bewolkt:['Bewolkt','M6 18a4 4 0 1 1 .8-7.9A5.6 5.6 0 0 1 17.9 11a3.5 3.5 0 1 1 .1 7Z'],
 zon:['Zonlicht','M17 12a5 5 0 1 1-10 0 5 5 0 1 1 10 0 M12 1v3m0 16v3M1 12h3m16 0h3M4 4l2 2m12 12 2 2M4 20l2-2M18 6l2-2'],
 strijklicht:['Strijklicht','M2 19h20M6 16a6 6 0 0 1 12 0 M12 3v3M3 7l2 2m14 0 2-2M1 15h2m18 0h2'],
 regen:['Regenlucht','M5 14a4 4 0 0 1 2-7.7A5.6 5.6 0 0 1 18 8a3.3 3.3 0 1 1 0 6M8 14l-2 5m7-5-3 8m7-5-1 3'],
 avond:['Avondlicht','M20.7 14.5A9 9 0 1 1 9.5 3.3 8 8 0 0 0 20.7 14.5Z']};
const decode=str=>{
  const bron=atob(str), uit=new Uint8Array(bron.length);
  for(let i=0;i<bron.length;i++)uit[i]=bron.charCodeAt(i);
  return uit;
};
const kaart=data.kaart, getal=n=>n.toLocaleString('nl-NL');
const bestand=(s,w,k)=>'beelden/'+[s,w,k].join('-')+'.png';
const aantal=k=>data.r[k].driehoeken_glb??data.r[k].driehoeken;
const zet=(attr,k)=>document.querySelectorAll('['+attr+']').forEach(b=>b.setAttribute('aria-pressed',String(b.getAttribute(attr)===k)));
let huidig='bewolkt', schuiven=matchMedia('(max-width:700px)').matches, kijker, laden, laatst='proef';

function teken(){
 const hoek=$('hoek').value, groep=data.reeks[hoek];
 const mod=$('keuze').value;
 const mogelijk=Object.keys(groep).filter(k=>groep[k][mod]);
 const w=mogelijk.includes(huidig)?huidig:mogelijk[0];
 for(const b of $('weer').children)b.disabled=!mogelijk.includes(b.dataset.licht);
 $('weer').hidden=Object.keys(groep).length===1;
 $('toelichting').textContent=schuiven?'Sleep de scheidslijn om de modellen over elkaar te bekijken.':'Dezelfde camera, steen en belichting. Klik op een beeld om het te vergroten.';
 zet('data-licht',w);
 $('paar').hidden=schuiven;
 $('delen').hidden=!schuiven;
 $('schuifknop').setAttribute('aria-pressed',schuiven);
 const oud=bestand(hoek,w,'main'), nieuw=bestand(hoek,w,mod);
 for(const [a,b] of [['oud',oud],['nieuw',nieuw],['onderlegger',oud],['over',nieuw]]) $(a).src=b;
 $('nieuwtitel').textContent=$('proefnaam').textContent=naam[mod];
 $('oudgetal').textContent=getal(data.r.main.driehoeken)+' driehoeken';
 if(hoek===kaart.opbouw.naam_omgeving)$('oudgetal').textContent=getal(aantal('main'))+' driehoeken';
 $('aantal').textContent=getal(data.r[mod].driehoeken)+' driehoeken';
 $('weernaam').textContent=weer[w][0];
 $('kijk').textContent=kaart.waarnemingen[hoek]||kaart.waarnemingen[w]||kaart.omschrijving;
}
function kiesHoek(){
 const vorige=$('keuze').value, beschikbaar=Object.values(data.reeks[$('hoek').value]);
 $('keuze').replaceChildren();
 for(const k of Object.keys(naam))if(k!=='main' && beschikbaar.some(g=>g[k]))$('keuze').add(new Option(naam[k],k));
 if(beschikbaar.some(g=>g[vorige]))$('keuze').value=vorige;
 $('keuze').hidden=$('keuze').length<2;
 teken();
}
function foto(k){
 zet('data-foto',k);
 const bron=kaart.bronnen[k], [x,y,w,h,beeld]=bron.uitsnede;
 $('origineel').hidden=!data.lokaal;
 $('drie').classList.toggle('zonder',!data.lokaal);
 if(data.lokaal){
   $('bronbeeld').style.aspectRatio=w+'/'+h;
   $('foto').src='bronnen/'+k+'.jpg';
   Object.assign($('foto').style,{width:beeld/w*100+'%',left:-x/w*100+'%',top:-y/h*100+'%'});
 }
 $('brona').src=bestand(k,'bewolkt','main');
 $('bronb').src=bestand(k,'bewolkt','proef');
 $('bronnaam').textContent=bron.archief+' '+k+' · '+w+' × '+h+' px';
 $('bronzin').textContent=bron.tekst;
 $('duiding').textContent=kaart.onzeker;
 $('bronregel').textContent=bron.archief+' '+k+' · '+bron.jaar+' · Uitsnede van '+w+' × '+h+' pixels vanaf ('+x+', '+y+'). '+(data.lokaal?'De oorspronkelijke foto is alleen lokaal te zien.':'Bekijk de oorspronkelijke foto via de archieflink.');
 $('archief').href=bron.link;
}
function schaal(k){
 zet('data-maat',k);
 $('orthofoto').src='metingen/'+k+'.png';
 $('schaal').textContent=getal(data.maten[k].px_per_m)+' px/m';
 $('orthotekst').textContent=data.maten[k].toelichting;
}
async function laadModellen(){
 await new Promise((ok,mis)=>{
   const s=document.createElement('script');
   s.onload=ok;s.onerror=()=>mis(Error('De lokale modellen ontbreken. Open de complete collectie.'));
   s.src='modellen/lokaal.js';
   document.head.append(s);
 });
 for(const k of Object.keys(data.m)){
   data.m[k]=decode(data.m[k]);
   data.ao[k]=decode(data.ao[k]);
 }
 kijker=maakKijker($('ruimte'));
 $('meet').disabled=false;
}
async function blad(){
 const hash=location.hash.slice(1);
 const k=['vorm','bron','metingen','licht'].includes(hash)?hash:'licht';
 zet('data-blad',k);
 document.querySelectorAll('main>section').forEach(s=>s.hidden=s.id!=='tab-'+k);
 if(k==='vorm'){
   try{
     laden??=laadModellen();
     await laden;
     kijker();
   }catch(e){
     $('fout').hidden=false;
     $('fout').textContent=e.message;
     $('toon3').hidden=true;
     $('meet').disabled=true;
   }
 }
}
function knop(houder,attr,k,tekst,actie){
 const b=document.createElement('button');
 b.dataset[attr]=k;
 b.textContent=tekst;
 b.onclick=()=>actie(k);
 $(houder).append(b);
 return b;
}
function start(){
 $('ruimtecode').textContent=kaart.ruimte+'   /   '+kaart.code;
 $('plek').textContent=kaart.plek;
 if(kaart.kijker){$('kijker').hidden=false;$('kijker').href=kaart.kijker}
 if(data.stationbeeld){$('stationbeeld').hidden=false;$('stationfoto').src='station.png'}
 $('nummer').textContent='G0228  /  '+kaart.code+'  /  Uitgangsmodel '+kaart.basis;
 $('basis').textContent=kaart.basis;
 for(const k of ['maat','onzeker','materiaal'])$(k).textContent=kaart[k];
 $('blend').href='modellen/'+kaart.blend;
 for(const [k,titel] of Object.entries(kaart.standpunten))$('hoek').add(new Option(titel,k));
 for(const [k,[titel,pad]] of Object.entries(weer)){
   const b=knop('weer','licht',k,titel,()=>{huidig=k;teken()});
   b.insertAdjacentHTML('afterbegin','<svg viewBox="0 0 24 24" aria-hidden="true"><path d="'+pad+'"/></svg>');
   $('lamp').add(new Option(titel,k));
 }
 for(const [k,r] of Object.entries(data.r)){
   $('model').add(new Option(naam[k],k,false,k==='proef'));
   const tr=$('waarden').insertRow(), a=document.createElement('a');
   a.textContent=naam[k];a.download=k+'.glb';a.href='modellen/'+k+'.glb';tr.insertCell().append(a);
   const p=r.afstand_van_proef_mm?.p95;
   for(const v of [getal(aantal(k)),(r.bytes/1e6).toFixed(2).replace('.',','),p!=null?getal(p)+' mm':'—'])tr.insertCell().textContent=v;
 }
 const punten=data.r.gelijk.afstand_van_proef_mm.aantal;
 $('meetwijze').textContent='De telling geldt voor de GLB zonder context. De laatste kolom toont hoe dicht 95% van '+getal(punten)+' meetpunten op het detailmodel bij de vereenvoudigde vorm blijft. Dit meet het verlies bij vereenvoudiging. De historische nauwkeurigheid hangt af van de bronnen.';
 if(aantal('main')!==data.r.main.driehoeken)$('meetwijze').textContent+=' Vóór export telde de vorige versie '+getal(data.r.main.driehoeken)+' driehoeken.';
 for(const [k,f] of Object.entries(kaart.bronnen))knop('bronnen','foto',k,f.jaar+' · '+k,foto);
 for(const k of Object.keys(data.maten))knop('plank','maat',k,k[0].toUpperCase()+k.slice(1),schaal);
 for(const b of document.querySelectorAll('[data-blad]'))b.onclick=()=>{location.hash=b.dataset.blad};
 window.addEventListener('hashchange',blad);
 $('hoek').onchange=kiesHoek;
 $('keuze').onchange=teken;
 $('schuifknop').onclick=()=>{schuiven=!schuiven;teken()};
 $('schuif').oninput=()=>$('veeg').style.setProperty('--snij',$('schuif').value+'%');
 function veeg(e){const r=$('veeg').getBoundingClientRect();$('schuif').value=(e.clientX-r.left)/r.width*100;$('schuif').oninput()}
 $('veeg').onpointerdown=e=>{$('veeg').setPointerCapture(e.pointerId);veeg(e)};
 $('veeg').onpointermove=e=>{if($('veeg').hasPointerCapture(e.pointerId))veeg(e)};
 const wissel=()=>$('wissel').textContent=$('model').value==='main'?'Terug naar nieuw model':'Vergelijk met vorige versie';
 $('wissel').onclick=()=>{
   if($('model').value==='main')$('model').value=laatst;
   else {laatst=$('model').value;$('model').value='main'}
   wissel();kijker?.();
 };
 $('model').addEventListener('change',wissel);
 const groot=$('groot');
 for(const b of document.querySelectorAll('.klik'))b.onclick=()=>{
   const origineel=b.firstElementChild, kopie=origineel.cloneNode(true);
   kopie.removeAttribute('id');kopie.querySelectorAll('[id]').forEach(v=>v.removeAttribute('id'));
   $('beeldgroot').replaceChildren(kopie);
   if(kopie.tagName==='IMG')kopie.onclick=()=>groot.classList.toggle('zoomen');
   $('beeldnaam').textContent=b.getAttribute('aria-label').replace(/^Vergroot /,'')+(kopie.tagName==='IMG'?'  ·  klik om in te zoomen':'');
   groot.classList.remove('zoomen');groot.showModal();
 };
 $('sluit').onclick=()=>groot.close();groot.onclick=e=>{if(e.target===groot)groot.close()};
 kiesHoek();foto(Object.keys(kaart.bronnen)[0]);schaal(data.maten.voor?'voor':Object.keys(data.maten)[0]);blad();
}
start();
