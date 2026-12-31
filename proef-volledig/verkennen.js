/* De bezoeker kiest zelf voor Verkennen. De normale camera, belichting,
   geluidsknop en loopbediening blijven van de volledige stationskijker. */
import {} from './plekken.js?v=mybj6n21';
import {} from './album.js?v=mybj6n21';
import { Fotolens } from './fotolens.js?v=mybj6n21';

export function verkennen(kijker) {
const $ = id => document.getElementById(id);
const route=window.Fotoplekken, rad=Math.PI/180;
const opties=new URLSearchParams(location.search);
const station=window.__station;
document.body.insertAdjacentHTML('beforeend', `<aside id="ontdek" aria-label="Ontdekkingen" hidden>
  <svg width="0" height="0" style="position:absolute" aria-hidden="true">
    <defs>
      <symbol id="i-bewaard" viewBox="0 0 24 24"><path d="M4 13l5 5L20 6"/></symbol>
      <symbol id="i-camera" viewBox="0 0 24 24"><path d="M3 6.5h4L9 4h6l2 2.5h4a1.5 1.5 0 0 1 1.5 1.5v10a1.5 1.5 0 0 1-1.5 1.5H3A1.5 1.5 0 0 1 1.5 18V8A1.5 1.5 0 0 1 3 6.5Z"/><circle cx="12" cy="13" r="4.25"/></symbol>
      <symbol id="i-album" viewBox="0 0 24 24"><path d="M3 16 1.6 5.2 16.8 3l.3 2M6.5 8.5l16-1-.15 13-16 1Z"/><path d="m7 18 5-6 4 4 2-2 4 3"/></symbol>
      <symbol id="i-dicht" viewBox="0 0 24 24"><path d="m5 5 14 14M19 5 5 19"/></symbol>
      <symbol id="i-keer" viewBox="0 0 24 24"><path d="M7 9V3h10v6m0 7v5H7v-4m-3-7C-2 15 9 17 20 14m-1-5q6 3 1 5l-3-3m3 3-2 4"/></symbol>
    </defs>
  </svg>
  <div id="wandeling" hidden>
    <div id="hoek">
      <div id="fotoknoppen">
        <button id="collectie" class="hand" title="Foto’s en standpunten (P)" aria-label="Foto’s en standpunten"><img class="albumprent" alt="" hidden><svg><use href="#i-album"/></svg><span>Foto’s</span></button>
        <button id="openFoto" class="hand" title="Fotomodus (K)" aria-label="Fotomodus" hidden><svg><use href="#i-camera"/></svg><span>Fotomodus</span></button>
      </div>
      <button id="vrij" class="hand" title="Terug naar de gewone kijker (V)"><svg><path d="M3 6h18M3 12h18M3 18h18"/></svg><span>Station</span></button>
    </div>
    <p id="wenkje"></p>
    <section id="vondsten" aria-label="Manieren om de foto te vinden" hidden>
      <button id="plekkring" class="wereld" aria-label="Stap in de cirkel">
        <svg id="vloerkring" aria-hidden="true">
          <path id="buitenrand"/>
        </svg>
        <svg id="kringsymbool" viewBox="0 0 24 24" aria-hidden="true"><use href="#i-camera"/></svg>
      </button>
      <span id="fotogloed" hidden aria-hidden="true"></span>
      <button id="toonbank" class="wereld" aria-label="Pak de archieffoto">
        <span class="staand">
          <span class="vel afhaal"><img alt="Afdruk van de hal uit 1895" draggable="false">
            <span class="bijschrift"><span>Nijmegen, 1895</span><small>F65730</small></span>
          </span>
          <span class="voet"></span>
        </span>
      </button>
      <div id="nader">
        <button class="hand" id="ontvang"><kbd>F</kbd><span>Pak de foto</span></button>
      </div>
    </section>
  </div>
  <button id="hervat" type="button" aria-keyshortcuts="V" title="Verkennen (V)" class="hand" hidden><svg><use href="#i-camera"/></svg>Verkennen</button>
  <dialog id="moment" aria-label="Archieffoto vergelijken">
    <button class="hand" id="sluit" aria-label="Sluiten" title="Sluiten (Esc)"><svg><use href="#i-dicht"/></svg></button>
    <section id="camera" hidden aria-label="Historische camera">
      <div id="achterlens" aria-hidden="true"><canvas id="lensbeeld" width="1" height="1"></canvas></div>
      <div id="diafragma" hidden>
        <button id="lensknop" type="button" aria-controls="lensklep" aria-expanded="false" title="Diafragma instellen">
          <svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="10"/><path d="M14.4 8 6.6 8M16.6 12 11 2.1M14.4 16 20 6M9.6 16H21M7.4 12 13 21.9M9.6 8 4 18M9.6 8H2.9"/></svg>
          <span>ƒ/1.8</span>
        </button>
        <div id="lensklep" hidden>
          <label for="fgetal">Diafragma</label>
          <input id="fgetal" type="range" min="0" max="12" step="1" value="2">
          <div class="stops"><span>ƒ/1.2</span><span>ƒ/22</span></div>
          <p>41,5 mm · scherp op 45 cm</p>
        </div>
      </div>
      <div id="afdrukvel" hidden>
        <div class="vel" aria-hidden="true"></div>
        <div id="onderschrift"><span>Nijmegen, 1895</span><small>F65730</small></div>
        <article id="notablad" tabindex="0">
          <div class="kop"><span>Station Nijmegen</span><span class="nummer">F65730</span></div>
          <h2 id="notatitel"></h2>
          <p id="notatekst"></p>
          <div id="notabronnen"></div>
        </article>
      </div>
      <div id="kader">
        <div id="fotorand" aria-hidden="true">
          <div class="vel"><span class="bijschrift"><span>Nijmegen, 1895</span><small>F65730</small></span></div>
        </div>
        <img id="oud" alt="Twee mannen bij de kaartverkoop in 1895" draggable="false">
        <div class="hoeken"></div><div class="hoeken"></div>
        <div id="roos"></div><div id="stip"></div>
        <div id="snede"><span>‹ ›</span></div>
        <input type="range" min="0" max="100" step="0.5" value="100" id="vergelijk" aria-label="Aandeel van de archieffoto" hidden>
      </div>
      <p id="plaatinfo">Nijmegen, 1895 <span>RAN F65730</span></p>
      <div id="zoekhulp" hidden><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M2 12h20m-5-5 5 5-5 5"/></svg><span>Sleep om de zuilen uit te lijnen</span></div>
      <div class="acties">
        <button id="richten" class="hand">Help uitlijnen</button>
        <button id="afdrukken" class="hand hoofd" aria-controls="notablad"><kbd>F</kbd><span>Maak foto</span></button>
        <button id="fotoDoor" class="hand" hidden>Inplakken</button>
      </div>
      <div id="sluiter" aria-hidden="true"><i></i><i></i></div>
    </section>
    <span id="bericht" class="sr" role="status"></span>
  </dialog>
</aside>
`);
$('ontspan').insertAdjacentHTML('beforebegin',`<button id="opnamen" type="button" aria-label="Eigen foto’s bekijken" title="Eigen foto’s (P)" hidden><img class="albumprent" alt=""></button>`);
let actief=false, modus='lopen', kadermaat, wenkTimer, oudOog=null;
const weinig = matchMedia('(prefers-reduced-motion: reduce)');
const toets = matchMedia('(pointer: fine)');
const dialoog = $('moment'), kader = $('kader'), camera = $('camera');
const klem = (x, a, b) => Math.min(b, Math.max(a, x));
const maat = () => [document.documentElement.clientWidth, document.documentElement.clientHeight];
function wenk(tekst){
  clearTimeout(wenkTimer);
  $('wenkje').textContent=tekst;
  $('wenkje').classList.add('zicht');
  wenkTimer=setTimeout(()=>$('wenkje').classList.remove('zicht','bewaarhint'),3400);
}
function beweging(el,frames,ms=250){
  if (!weinig.matches && el.animate) el.animate(frames,{duration:ms,easing:'cubic-bezier(.23,1,.32,1)'});
}
function focusWandeling(){
  $('beeld').focus({preventScroll:true});
}
function rust(){
  const l=station.loper;
  l.laatLos();
  l.sta();
  l.bijTik?.(null);
  l.buk=l.ren=0;
}
function leesOog(){
  const l=station.loper;
  return {oog:[...l.pos],yaw:l.yaw,pitch:l.pitch,fov:l.fov,rol:l.rol,schuif:[...l.schuif]};
}
function zetOog(s, direct=true){
  station.loper.zet(s);
  if(direct) {
    station.S.direct=4;
    station.S.gewogen=false;
    station.motor.lijstNieuw=true;
    station.geluid?.sprong();
  }
  station.onrustig(12);
}
function toon(deel){
  window.fotoalbum.stopReis();
  $('wenkje').classList.remove('zicht');
  if (modus==='lopen') rust();
  modus=deel;
  camera.hidden=false;
  if (!dialoog.open) dialoog.showModal();
  $('bericht').textContent='';
}
function dicht(terug=true,naarAlbum=false){
  if(uitBoek&&!naarAlbum&&dialoog.open)return toonFotoalbum();
  const vergelijking=gemaakt&&modus==='camera'&&dialoog.open;
  if(vergelijking)onthoudSchuif();
  const afdruk=vergelijking&&(nieuweAfdruk||naarAlbum)
    ?window.fotoalbum.neemOver(kader,$('oud'),$('onderschrift')):null;
  if(afdruk){
    afdruk.id=routePlek.id;afdruk.nieuw=nieuweAfdruk;
    afdruk.nummer=[...gevondenPlekken].indexOf(routePlek.id)+1;
  }
  nieuweAfdruk=false;uitBoek=false;
  onderbreek();stopAfdruk();eindeInstap();
  if(statief &&  instap===1 && oudOog){
    // Laat de speler bij het sluiten in dezelfde richting verder kijken.
    const oog=[...opname1895.oog];
    oog[1]=station.loper.vloer.hoogte(oog[0],oog[2],1.08)+1.62;
    oudOog={...oudOog,oog,yaw:opname1895.yaw+dx,pitch:(opname1895.pitch||0)+dy};
  }
  statief=false;instap=1;laatsteMatrix=null;
  sleepCamera=null;
  if(terug && oudOog) {
    zetOog(oudOog);
  }
  oudOog=null;
  modus='lopen';
  if (dialoog.open) dialoog.close();
  station.loper.laatLos();
  focusWandeling();
  if(afdruk&&!naarAlbum){
    toonInKnop(afdruk.src);
    window.fotoalbum.land(afdruk,$('collectie'));
    $('wenkje').classList.add('bewaarhint');
    wenk(archiefBewaard?'In je album  ·  Blad '+afdruk.nummer+'  ·  P om te bekijken':'Alleen bewaard in dit venster');
  }
  return afdruk;
}
function wandelen(aan){
  if(dialoog.open) dicht();
  if(aan&&!actief)volgFrame=requestAnimationFrame(volg);
  if(!aan)cancelAnimationFrame(volgFrame);
  actief=aan;
  document.documentElement.classList.toggle('ontdekken',aan);
  $('wandeling').hidden=!aan;
  $('hervat').hidden=aan;
  station.loper.laatLos();
  focusWandeling();
  laatsteMatrix=null;
  if(aan&&!opties.has('route'))wenk('Zoek een zwevende foto  ·  Stap in de cirkel  ·  P voor je album');
}
function projecteer(m,p){
  const element=i=>m[i]*p[0]+m[4+i]*p[1]+m[8+i]*p[2]+m[12+i];
  const d=element(3);
  if (d<.1) return null;
  return [.5+.5*element(0)/d,.5-.5*element(1)/d];
}

let volgFrame;
function volg(nu){
  if(!actief)return;
  volgFrame=requestAnimationFrame(volg);
  if(modus!=='lopen'||document.hidden||!station.klaar||station.film?.bedekt)return;
  volgRoute(nu);
}
const vondsten=$('vondsten'), kring=$('plekkring'), kaartje=$('toonbank');
let binnenBereik=false, laatsteMatrix=null, lopend=false;
function vlak(el,m,p,rechts,omlaag,breedte,hoogte,beeld){
  // p is de bovenhoek. De basisvectoren beslaan de hele rechthoek.
  const [w,h,links,boven]=beeld;
  function kolom([x,y,z],factor,isPunt){
    const maat=i=>m[i]*x+m[4+i]*y+m[8+i]*z+(isPunt?m[12+i]:0);
    const d=maat(3);
    return [((d+maat(0))*w*.5+links*d)/factor,((d-maat(1))*h*.5+boven*d)/factor,0,d/factor];
  }
  const a=kolom(rechts,breedte,false),b=kolom(omlaag,hoogte,false),c=kolom(p,1,true);
  el.style.transform='matrix3d('+[...a,...b,0,0,1,0,...c].join(',')+')';
}
const afstandTotPlaat=()=>Math.hypot(station.loper.pos[0]-opname1895.oog[0],station.loper.pos[2]-opname1895.oog[2]);
const straalRing=.61;
const zichtBereik=22, nabijBereik=6.5;
const isVerzameld=()=>gevondenPlekken.has(routePlek.id);
const binnenRing=()=>afstandTotPlaat()<straalRing && Math.abs(station.loper.oog[1]-opname1895.oog[1])<.9;
// Iedere streep ligt op de tegelvloer. Projecteer de punten van de cirkel
// met dezelfde matrix als het station, ook buiten de randen van het scherm.
let opnieuwGewapend=true;
const soepel=x=>{x=klem(x,0,1);return x*x*(3-2*x)};
function toonSterkte(el,f){
  const aan=f>.08;
  el.inert=!aan;
  el.style.opacity=f.toFixed(3);
  el.style.pointerEvents=aan?'auto':'none';
}
function schermPunt(m,p,[w,h,x,y]){
  const v=projecteer(m,p);
  return v && [v[0]*w+x,v[1]*h+y];
}
const cirkelRand=Array.from({length:128},(_,i)=>[Math.cos(i*Math.PI/64),Math.sin(i*Math.PI/64)]);
function legKring(m,p,straal,beeld){
  const c=schermPunt(m,p,beeld);
  if(!c)return false;
  const punten=cirkelRand.map(([a,b])=>schermPunt(m,[p[0]+a*straal,p[1],p[2]+b*straal],beeld));
  if(punten.includes(null))return false;
  const xx=punten.map(q=>q[0]),yy=punten.map(q=>q[1]);
  const x=Math.min(...xx),y=Math.min(...yy),w=Math.max(...xx)-x,h=Math.max(...yy)-y;
  if(w>innerWidth*3||h>innerHeight*3||w<12||h<5)return false;
  Object.assign(kring.style,{width:w+'px',height:h+'px',transform:'translate3d('+x+'px,'+y+'px,0)'});
  const maat=klem(Math.sqrt(w*h)*.34,18,42);
  Object.assign($('kringsymbool').style,{left:c[0]-x+'px',top:c[1]-y+'px',width:maat+'px',height:maat+'px'});
  const coord=q=>(q[0]-x).toFixed(2)+' '+(q[1]-y).toFixed(2);
  let streep='';
  for(let i=0;i<128;i++){
    if(i%4!==3)streep+=(i%4?'L':'M')+coord(punten[i]);
  }
  $('buitenrand').setAttribute('d',streep);
  $('buitenrand').style.strokeWidth=klem(w*.0125,1.55,3.3);
  return true;
}
function kringInBeeld(m,beeld,alleenVloer=false){
  const [w,h]=maat(),o=station.loper.oog;
  const [x,,z]=opname1895.oog, grond=station.loper.vloer.hoogte(x,z,1.08);
  // Net onder ooghoogte, zodat de afdruk ook bij de laatste stap in beeld blijft.
  const voet=[x,grond,z], plaat=[x,grond+1.47,z];
  const d=Math.hypot(x-o[0],z-o[2]), verzameld=isVerzameld();
  const max=alleenVloer?4.8:verzameld?5.8:zichtBereik;
  const vrij=d<max && !station.loper.vloer.muurTussen(o,plaat);
  const apart=!alleenVloer&&!verzameld;
  const helder=vrij?soepel((max-d)/(!verzameld?5:1.9)):0;
  // De afdruk en de stip verdwijnen op hun eigen plaats, zonder de grens
  // van het beeld te volgen. Een deel van de cirkel mag nog in beeld zijn.
  function zicht(p,ruimte){
    if(!p||!helder)return 0;
    const rand=Math.min(p[0],w-p[0],p[1],h-p[1]);
    return helder*soepel((rand+ruimte)/(ruimte+Math.min(w,h)*.095));
  }
  const midden=schermPunt(m,voet,beeld),blad=schermPunt(m,plaat,beeld);
  let vloer=zicht(midden,Math.min(w*.23,96))*soepel((d-.7)/.8);
  const foto=apart && !binnenBereik?zicht(blad,32)*(opnieuwGewapend?1:soepel((d-straalRing)/.44)):0;
  {
    // Laat in de verte alleen de afdruk met een lichtvlek staan. Op een
    // vlakke kijkhoek zou het camerasymbool de stippellijn afdekken.
    vloer*=soepel((15-d)/5)*(verzameld?.68:1);
    const gloed=$('fotogloed');
    gloed.hidden=!blad || !foto;
    if(!gloed.hidden){
      const grootte=klem(h*.085,46,87);
      gloed.style.cssText='left:'+blad[0]+'px;top:'+blad[1]+'px;width:'+grootte+'px;opacity:'+foto*soepel((d-4)/8);
    }
  }
  kring.hidden=false;
  // Blijf ook tijdens het uitfaden meerekenen. Anders blijft een streep
  // aan de schermrand even hangen als het middelpunt al uit beeld is.
  if((vloer || kring.getAnimations().length) && !legKring(m,voet,straalRing,beeld))vloer=0;
  toonSterkte(kring,vloer);
  if(alleenVloer)return;
  kaartje.hidden=!apart;
  if(apart){
    kaartje.style.setProperty('--warmte',String(.26+.74*soepel((d-.7)/2.3)));
    if(blad && (foto || kaartje.getAnimations().length)){
      // De vaste normaal wijst de hal in. Alleen de animatie op het
      // binnenste vel zorgt voor het subtiele zweven boven het middelpunt.
      const breed=.335,hoogte=breed*440/512;
      const a=routePlek.aanloop*Math.PI/8;
      const kant=(o[0]-x)*Math.sin(a)+(o[2]-z)*Math.cos(a)<0?-1:1;
      const as=[kant*Math.cos(a)*breed,0,-kant*Math.sin(a)*breed];
      vlak(kaartje,m,[x-as[0]/2,plaat[1]+hoogte/2,z-as[2]/2],as,[0,-hoogte,0],512,440,beeld);
    }
    toonSterkte(kaartje,foto);
  }
  const knop=$('ontvang');
  const tekst=verzameld?'Opnieuw vergelijken':binnenBereik?'Nogmaals uitlijnen':'Stap in de cirkel';
  if(knop.lastElementChild.textContent!==tekst)knop.lastElementChild.textContent=tekst;
  const gericht=p=>p&&Math.abs(p[0]-w/2)<w*.36&&p[1]>h*.10&&p[1]<h*.96;
  const uitnodiging=binnenBereik?1:Math.max(gericht(midden)?vloer:0,gericht(blad)?foto:0);
  $('nader').hidden=false;
  $('nader').style.transform='';
  const dichtbij=soepel((nabijBereik-d)/1.6);
  toonSterkte($('nader'),lopend||(verzameld&&binnenBereik&&!opnieuwGewapend)?0:uitnodiging*dichtbij);
}
function komBinnen(){
  const l=station.loper;
  if(afstandTotPlaat()>1.05)opnieuwGewapend=true;
  binnenBereik=binnenRing() && !l.lucht;
  if(!binnenBereik || !opnieuwGewapend || isVerzameld())return false;
  opnieuwGewapend=false;
  lopend=false;
  zoek(false,true);
  return true;
}
function toonCirkel(m,beeld){
  if(komBinnen())return;
  if(herhaalPlek){
    if(binnenBereik){herhaalPlek=lopend=false;zoek(false,true);return}
    if(!lopend)herhaalPlek=false;
  }
  kringInBeeld(m,beeld);
}

function pakVondst(){
  if(!routePlek||lopend||$('nader').hidden)return;
  if(binnenBereik){zoek(false,true);return}
  const l=station.loper;
    // Loop op eigen kijkhoogte naar de afdruk. Verander de blik niet.
    const [x,,z]=opname1895.oog;
    const oog=[x,l.vloer.hoogte(x,z,1.1)+1.62,z];
    if(weinig.matches)zetOog({...leesOog(),oog});
    else {l.wandel(oog);lopend=true}
    herhaalPlek=isVerzameld();
    focusWandeling();laatsteMatrix=null;
}
function toonVondst(){
  const l=station.loper,m=station.motor.vp;
  if(lopend&&!l.vlucht){lopend=false;laatsteMatrix=null}
  if(!routePlek||!m||laatsteMatrix&&(m===laatsteMatrix||!m.some((x,i)=>x!==laatsteMatrix[i])))return;
  laatsteMatrix=m;
  toonCirkel(m,[...maat(),0,0]);
}
kring.onclick=kaartje.onclick=$('ontvang').onclick=pakVondst;
let opname1895=route[0];
const draaihoek=a=>Math.atan2(Math.sin(a),Math.cos(a));
let dx=0,dy=0,scherp=false,gemaakt=false,sleepCamera=null;
// Binnen de cirkel staat het statief vast. De speler bepaalt nog beide
// kijkhoeken. Het verschil met de oude opname wordt in radialen bijgehouden
// zodat de tolerantie op een telefoon even groot is als op een breed scherm.
let statief=false, pasTimer=0, pasFrame=0, instap=1, instapFrame=0;
// Bewaar het laatste zichtbare beeld vóór de wandeling achter het dialoogvenster
// verdwijnt. De projectie van het papier én het wiegen bepalen de vier
// hoeken van de foto binnen de papieren rand (480 x 372 op 512 x 440).
function beginAfdruk(){
  const [w,h]=maat(), r=kaartje.getBoundingClientRect();
  const dekking=Number(getComputedStyle(kaartje).opacity);
  if(kaartje.style.transform && dekking>.05 && r.right>0 && r.left<w && r.bottom>0 && r.top<h &&
     r.width<w*1.6 && r.height<h*1.5){
    const wieg=new DOMMatrix(getComputedStyle(kaartje.querySelector('.staand')).transform);
    const m=new DOMMatrix(kaartje.style.transform).translate(256,220)
      .multiply(wieg).translate(-240,-204).scale(480,372);
    const midden=m.m44+(m.m14+m.m24)*.5;
    if(midden>0){
      // Dezelfde diepteschaal als de vlakke zoeker, ook bij een schuine aanloop.
      const punten=m.toFloat64Array().map(v=>v/midden);
      return {punten,dekking,warmte:Number(kaartje.style.getPropertyValue('--warmte'))};
    }
  }
  // Wie achteruit de cirkel in stapt, tilt de afdruk van onder in beeld op.
  const b=Math.min(.48*w,.40*h);
  const onder=new DOMMatrix().translate(w*.5,h*1.04).rotate(-7).scale(b,b*372/480).translate(-.5,-.5);
  return {punten:onder.toFloat64Array(),dekking:0,warmte:0};
}
function tilNaarZoeker(van,f){
  const {x,y,breed,hoog}=kadermaat;
  const eind=new DOMMatrix().translate(x,y).scale(breed,hoog).toFloat64Array();
  // Eerst het papier oppakken, daarna vlak voor de lens brengen. Het
  // beeld in de afdruk is al de foto waarmee de speler straks uitlijnt.
  const u=klem(f/.90,0,1);
  const groei=.36*(1-(1-u)**3)+.64*soepel((u-.24)/.76);
  const projectie=van.punten.map((v,i)=>v+(eind[i]-v)*groei);
  // Licht de onderrand iets eerder op, zodat ook de datering binnen beeld blijft.
  const boog=hoog*.068*Math.sin(Math.PI*u)**2;
  const m=new DOMMatrix().translate(-x,-y-boog).multiply(new DOMMatrix(projectie)).scale(1/breed,1/hoog);
  kader.style.transform=m.toString();
  kader.style.setProperty('--zicht',String(van.dekking+(1-van.dekking)*soepel(f/.23)));
  kader.style.setProperty('--papier',String(1-soepel((f-.52)/.29)));
  kader.style.setProperty('--gloed',String(van.warmte*(1-soepel(f/.32))));
  kader.style.setProperty('--glas',String(soepel((f-.67)/.29)));
}
function eindeInstap(){
  cancelAnimationFrame(instapFrame);
  camera.classList.remove('optillen');
  camera.style.setProperty('--open','1');
  kader.style.transform='';
  for(const naam of ['--zicht','--papier','--gloed','--glas'])kader.style.removeProperty(naam);
}
function onderbreek(){
  clearTimeout(pasTimer);
  cancelAnimationFrame(pasFrame);
  pasFrame=0;
}
function statiefBeeld(x,y,vast=false){
  dx=draaihoek(x);dy=klem(y,-68*rad,68*rad);
  const {w,h,breed,lens}=kadermaat;
  {
    // Draai langs de kortste boog en schuif tegelijk naar het statief.
    const naar=(a,b)=>a+(b-a)*instap;
    const doel=opname1895.yaw+dx;
    zetOog({oog:opname1895.oog.map((x,i)=>naar(oudOog.oog[i],x)),
      yaw:doel+draaihoek(oudOog.yaw-doel)*(1-instap),pitch:naar(oudOog.pitch,(opname1895.pitch||0)+dy),
      rol:naar(oudOog.rol,opname1895.rol),fov:naar(oudOog.fov,2*Math.atan(h/(2*lens))/rad),
      schuif:[naar(oudOog.schuif[0],opname1895.x*breed/w),naar(oudOog.schuif[1],-opname1895.y*breed/h)]},false);
  }
  if(gemaakt)return;
  scherp=vast;
  const afwijking=Math.hypot(dx,dy)/rad;
  camera.style.setProperty('--dubbel',String(.48-.27*klem((afwijking-5)/38,0,1)));
  camera.classList.toggle('scherp',scherp);
  $('afdrukken').hidden=$('richten').hidden=true;
  const horizontaal=Math.abs(dx)>=Math.abs(dy);
  const richting=horizontaal?(dx<0?'naar rechts':'naar links'):(dy<0?'omhoog':'omlaag');
  const lijnen=opname1895.lijnen||'de zuilen';
  const regel=scherp?'De lijnen vallen samen':afwijking<4.8?'Houd even stil':
    'Sleep '+richting+' tot '+lijnen+' samenvallen';
  const hulp=$('zoekhulp');
  if(hulp.lastElementChild.textContent!==regel){
    hulp.lastElementChild.textContent=regel;
    hulp.firstElementChild.toggleAttribute('hidden',scherp || afwijking<4.8);
    hulp.firstElementChild.style.transform='rotate('+(horizontaal?(dx<0?0:180):(dy<0?-90:90))+'deg)';
  }
}
function valOpPlek(){
  onderbreek();
  if(!statief||instap<1||ontspant||gemaakt||scherp||Math.hypot(dx,dy)>4.8*rad)return;
  // Pas bij het loslaten, of als je even stilhoudt. Niet tijdens het
  // voorbijzwaaien. Eén korte afremming zonder veren of doorschieten.
  pasTimer=setTimeout(()=>{
    const x=dx,y=dy,start=performance.now();
    function stap(t){
      const f=weinig.matches?1:klem((t-start)/340,0,1), rest=(1-f)**3;
      statiefBeeld(x*rest,y*rest,f===1);
      if(f<1)pasFrame=requestAnimationFrame(stap);
      else {
        pasFrame=0;
        $('bericht').textContent='De lijnen vallen samen.';
        opnameTimer=setTimeout(maak,100);
      }
    }
    pasFrame=requestAnimationFrame(stap);
  },sleepCamera?160:60);
}
function draaiStatief(x,y){
  if(gemaakt||scherp||instap<1||ontspant)return;
  onderbreek();
  statiefBeeld(x,y);
  valOpPlek();
}
function zoek(vanafPlek=false,vanuitRing=false){
  onderbreek();stopAfdruk();eindeInstap();statief=vanuitRing;
  const afdruk=statief && !weinig.matches?beginAfdruk():null;
  bereidLensVoor();
  if(statief)opnieuwGewapend=false;
  vel.hidden=$('fotoDoor').hidden=true;
  $('zoekhulp').hidden=!statief;
  $('afdrukken').removeAttribute('aria-expanded');
  $('plaatinfo').textContent=routePlek.naam+' · '+routePlek.jaar;
  instap=statief&&!weinig.matches?0:1;
  camera.classList.toggle('rondkijken',statief);
  if(!oudOog) oudOog=leesOog();
  toon('camera');
  gemaakt=false;scherp=false;sleepCamera=null;dx=dy=0;
  camera.classList.remove('gemaakt','scherp');
  $('vergelijk').hidden=true;$('oud').style.clipPath='none';
  $('richten').textContent='Help uitlijnen';
  $('afdrukken').querySelector('span').textContent='Maak foto';
  pasKader(!vanafPlek);
  if(statief){
    kader.tabIndex=-1;
    kader.focus({preventScroll:true});
    if(!instap){
      const start=performance.now();
      const hoek=Math.abs(draaihoek(oudOog.yaw-opname1895.yaw-dx));
      const duur=800+940*hoek/Math.PI;
      camera.style.setProperty('--open','0');
      if(afdruk){
        camera.classList.add('optillen');
        tilNaarZoeker(afdruk,0);
      }
      function optillen(t){
        const f=klem((t-start)/duur,0,1);
        instap=soepel(f);
        statiefBeeld(dx,dy);
        if(afdruk)tilNaarZoeker(afdruk,f);
        camera.style.setProperty('--open',String(afdruk?soepel((f-.80)/.20):soepel((f-.59)/.41)));
        if(instap<1)instapFrame=requestAnimationFrame(optillen);
        else {eindeInstap();valOpPlek()}
      }
      instapFrame=requestAnimationFrame(optillen);
    }else valOpPlek();
    return;
  }
  if(vanafPlek){maak();return}
  $('richten').focus({preventScroll:true});
}
function pasKader(begin=false){
  const [w,h]=maat(), ratio=opname1895.ratio||3307/2563;
  const marge=h<500?57:Math.max(76,h*.09);
  const breed=Math.min(w*.86,Math.max(100,h-2*marge)*ratio);
  const hoog=breed/ratio, x=(w-breed)/2, y=(h-hoog)/2;
  const lens=breed*opname1895.lens;
  kadermaat={w,h,breed,hoog,x,y,lens};
  Object.assign(kader.style,{width:breed+'px',height:hoog+'px',left:x+'px',top:y+'px'});
  if(statief){
    if(begin){
      // De fotograaf kijkt al naar de loketten. Behoud een goede eigen
      // aanloophoek, anders blijft één kleine veeg voor de bezoeker over.
      const hoek=draaihoek(oudOog.yaw-opname1895.yaw);
      dx=Math.abs(hoek)<.145 && Math.abs(hoek)>4.8*rad?hoek:-.145;
      dy=klem(oudOog.pitch,-.055,.055);
    }
    statiefBeeld(dx,dy,scherp);return;
  }
  if(begin) {dx=-Math.min(96,breed*.118);dy=Math.min(60,hoog*.11)}
  richt(dx,dy,begin);
}
function richt(x,y,sprong=false){
  const {w,h,breed,hoog,lens}=kadermaat;
  dx=klem(x,-breed*.36,breed*.36);dy=klem(y,-hoog*.36,hoog*.36);
  scherp=Math.hypot(dx,dy)<klem(breed*.022,13,22);
  if(scherp) dx=dy=0;
  {
    // Lengtematen uit blad HUA 959-3210 volgen schaal.toml [hal].
    // De y van F65730 wordt 14,97 - (14,91 - 1,938) × 0,975.
    zetOog({oog:opname1895.oog,yaw:opname1895.yaw+Math.atan(dx/lens),pitch:Math.atan(dy/lens),
      rol:opname1895.rol,fov:2*Math.atan(h/(2*lens))/rad,schuif:[opname1895.x*breed/w,-opname1895.y*breed/h]},sprong);
  }
  $('stip').style.transform='translate('+dx+'px,'+dy+'px)';
  camera.classList.toggle('scherp',scherp);
  if(!gemaakt){
    const uitleg=scherp?'De zuilen vallen samen':toets.matches?'Sleep de stip in de cirkel of gebruik de pijltjes':'Sleep de stip in de cirkel';
    if($('plaatinfo').textContent!==uitleg) $('plaatinfo').textContent=uitleg;
    $('richten').hidden=scherp;
    $('afdrukken').hidden=!scherp;
  }
}
// De foto en het archiefkaartje delen één vel. Achter de uitsparing in
// het papier blijft het echte station zichtbaar. Pas de lens en de
// verschuiving aan zodat dezelfde randen ook in deze uitsnede samenvallen.
let metTekst=true, opnameTimer=0, ontspant=false, schuifFrame=0;
const vel=$('afdrukvel'), tekstvak=$('notablad');
const diafragma=$('diafragma'), fgetal=$('fgetal'), lensknop=$('lensknop');
const stops=[1.2,1.4,1.8,2,2.8,4,5.6,8,11,13,16,19,22];
const optiek={brandpuntMm:opname1895.lens*36,focusMeter:.45,fGetal:1.8};
let fotolens=null, laden=null, lensFrame=0, lensTimer=0, lensVersie=0;
function lensklep(open){
  $('lensklep').hidden=!open;
  lensknop.setAttribute('aria-expanded',String(open));
  if(open)fgetal.focus({preventScroll:true});
}
function stopLens(){
  ++lensVersie;
  cancelAnimationFrame(lensFrame);
  clearTimeout(lensTimer);
  camera.classList.remove('metlens');
  diafragma.hidden=true;
  lensklep(false);
  fotolens?.los();
}
function lensFout(fout){
  stopLens();
  console.warn('Fotolens niet beschikbaar, terug naar de lichte weergave.',fout);
}
function bereidLensVoor(){
  if(!station?.motor?.device || typeof Fotolens==='undefined' || laden)return;
  laden=Fotolens.maak(station.motor,$('lensbeeld')).then(lens=>{
    fotolens=lens;
    if(modus==='camera'&&gemaakt)tekenLens(true);
  }).catch(lensFout);
}
function tekenLens(nieuwBeeld=false){
  if(!fotolens || modus!=='camera' || !gemaakt)return;
  if(nieuwBeeld){
    // Geef de kijker eerst tijd om na de nieuwe uitsnede de belichting
    // en de details bij te werken. Daarna is de camera stil.
    clearTimeout(lensTimer);
    lensTimer=setTimeout(()=>tekenLens(),460);
  }
  const versie=++lensVersie;
  cancelAnimationFrame(lensFrame);
  lensFrame=requestAnimationFrame(async()=>{
    const d=station.motor.device;
    try {
      d.pushErrorScope('validation');
      let klaar;
      try {fotolens.teken(optiek)} finally {klaar=d.popErrorScope()}
      const fout=await klaar;
      if(versie!==lensVersie)return;
      if(fout)throw fout;
      camera.classList.add('metlens');
      diafragma.hidden=false;
    }catch(fout){if(versie===lensVersie)lensFout(fout)}
  });
}
function stelDiafragmaIn(){
  optiek.fGetal=stops[fgetal.valueAsNumber];
  const waarde='ƒ/'+optiek.fGetal;
  lensknop.querySelector('span').textContent=waarde;
  lensknop.setAttribute('aria-label','Diafragma '+waarde+' instellen');
  fgetal.setAttribute('aria-valuetext',waarde);
  tekenLens();
}
fgetal.oninput=stelDiafragmaIn;
lensknop.onclick=()=>lensklep($('lensklep').hidden);
camera.addEventListener('pointerdown',e=>{if(!diafragma.contains(e.target))lensklep(false)});
stelDiafragmaIn();
function zetVak(el,x,y,b,h){
  Object.assign(el.style,{left:x+'px',top:y+'px',width:b+'px',height:h+'px'});
}
function maakVel(){
  const [w,h]=maat(), ratio=opname1895.ratio||3307/2563;
  const naast=metTekst && (w>=850 || (w>h*1.14 && w>=570));
  const pad=klem(Math.round(Math.min(w,h)*.024),10,22);
  const tussen=naast?klem(w*.027,22,44):12;
  const kop=h<520?48:Math.max(72,h*.094),voet=h<520?56:Math.max(84,h*.1);
  const ruimte=Math.max(152,h-kop-voet),maxBreed=Math.min(w-pad*2,1420);
  const regel=klem(h*.06,30,51);
  const tekstBreed=naast?klem(w*.28,Math.min(246,w*.40),388):0;
  let breed,hoog,bladB,bladH,links,boven,infoX,infoY,infoB,infoH;
  if(naast||!metTekst){
    breed=Math.min(maxBreed-pad*2-(naast?tekstBreed+tussen:0),(ruimte-2*pad-regel)*ratio);
    hoog=breed/ratio;
    bladB=breed+2*pad+(naast?tekstBreed+tussen:0);
    bladH=naast?Math.min(ruimte,Math.max(hoog+2*pad+regel,Math.min(446,ruimte))):hoog+2*pad+regel;
    links=pad;boven=(bladH-hoog-regel)*.5;
    infoX=links+breed+tussen*.53;infoY=pad*1.24;
    infoB=bladB-infoX-pad*1.1;infoH=bladH-2*infoY;
  }else{
    bladB=Math.min(maxBreed,655);
    bladH=Math.min(ruimte,880);
    breed=Math.min(bladB-2*pad,Math.max(82,bladH*.46)*ratio);
    hoog=breed/ratio;
    links=(bladB-breed)/2;boven=pad;
    infoX=pad*1.34;infoY=boven+hoog+regel+2;
    infoB=bladB-2*infoX;infoH=bladH-infoY-pad;
  }
  const x=(w-bladB)/2,y=kop+(ruimte-bladH)/2;
  zetVak(vel,x,y,bladB,bladH);
  zetVak(kader,x+links,y+boven,breed,hoog);
  // De uitsparing valt een paar pixels binnen de papierrand. Zo blijven
  // de gerafelde randen vrij en het model onder de schuif volledig scherp.
  const rand=pad*.5;
  camera.style.setProperty('--scherp-vlak',
    (x+rand)+'px '+(y+rand)+'px / '+(bladB-2*rand)+'px '+(bladH-2*rand)+'px');
  optiek.uitsparing=[(x+rand)/w,(y+rand)/h,(x+bladB-rand)/w,(y+bladH-rand)/h];
  zetVak($('onderschrift'),links,boven+hoog,breed,regel);
  vel.classList.toggle('naast',naast);
  vel.style.setProperty('--gat',links+'px '+boven+'px / '+breed+'px '+hoog+'px');
  tekstvak.hidden=!metTekst;
  if(metTekst)zetVak(tekstvak,infoX,infoY,infoB,Math.max(38,infoH));
  $('afdrukken').querySelector('span').textContent=metTekst?'Verberg verhaal':'Toon verhaal';
  $('afdrukken').setAttribute('aria-expanded',String(metTekst));
  const cx=x+links+breed/2,cy=y+boven+hoog/2;
  const lens=breed*opname1895.lens;
  {
    zetOog({oog:opname1895.oog,yaw:opname1895.yaw,pitch:opname1895.pitch||0,rol:opname1895.rol,
      fov:2*Math.atan(h/(2*lens))/rad,
      schuif:[(opname1895.x*breed+w/2-cx)/w,(-opname1895.y*breed+h/2-cy)/h]},false);
    tekenLens(true);
  }
}
function wisselVel(){
  metTekst=!metTekst;maakVel();
  beweging(vel,[{opacity:.55},{opacity:1}],160);
}
function schuif(v){
  v=Math.round(v*2)/2;
  $('vergelijk').value=v;
  $('oud').style.clipPath='inset(0 '+(100-v)+'% 0 0)';
  $('snede').style.left=v+'%';
  $('vergelijk').setAttribute('aria-valuetext',v+'% archieffoto');
  $('richten').textContent=v>50?'Toon model':'Toon foto';
}
function sluiterKlik(){
  // Korte mechanische tikken via de al geopende audiocontext van de kijker.
  // Geen nieuw audiokanaal starten als het station op stil staat.
  const g=station?.geluid;
  if(!g?.gaat || !g.ctx || document.hidden)return;
  const c=g.ctx,fs=c.sampleRate;
  const clip=c.createBuffer(1,Math.ceil(fs*.26),fs),data=clip.getChannelData(0);
  let seed=1895;
  for(const [tijd,duur,gain] of [[0,.008,.105],[.011,.013,.055],[.091,.015,.083],[.119,.022,.03]]){
    const offset=Math.floor(tijd*fs);
    let laag=0;
    for(let i=0;i<duur*fs*5;i++){
      seed=seed*16807%2147483647;
      const r=seed/1073741824-1;
      laag+=.38*(r-laag);
      data[i+offset]+=gain*(.26*r+laag)*Math.exp(-i/(duur*fs));
    }
  }
  const geluid=c.createBufferSource();geluid.buffer=clip;
  geluid.connect(c.destination);geluid.start();
}
function ontwikkel(weer=false){
  ontspant=false;
  sleepCamera=null;gemaakt=true;
  const toegevoegd=!isVerzameld();
  nieuweAfdruk=!!toegevoegd;
  if(toegevoegd)bewaarPlek();
  metTekst=true;
  camera.classList.add('gemaakt');
  $('zoekhulp').hidden=true;
  $('vergelijk').hidden=false;
  vel.hidden=false;
  const kaart=routePlek;
  $('notatitel').textContent=kaart.titel;
  $('notatekst').textContent=kaart.tekst;
  bronlinks($('notabronnen'),kaart);
  $('fotoDoor').hidden=false;
  $('plaatinfo').textContent='Sleep over de foto om te vergelijken';
  {
    const status=document.createElement('span');
    status.className='albumstatus';
    const nr=[...gevondenPlekken].indexOf(kaart.id)+1;
    status.textContent=(toegevoegd?'Nieuwe afdruk':'Archief')+'  ·  Blad '+String(nr).padStart(2,'0');
    $('fotoDoor').textContent=uitBoek?'Terug naar je album':toegevoegd?'Inplakken':'Bekijk in album';
    $('fotoDoor').title='Naar blad '+nr+' in je album (P)';
    $('fotoDoor').classList.add('inplakken');
    $('plaatinfo').prepend(status);
    if(toegevoegd)beweging(status,[{opacity:0,transform:'translateY(4px)'},{opacity:1,transform:'none'}],340);
  }
  $('bericht').textContent=(toegevoegd?'Nieuwe afdruk. ':'In je album. ')+kaart.titel+(!archiefBewaard?' Alleen in dit venster.':'');
  $('richten').hidden=$('afdrukken').hidden=false;
  maakVel();
  tekstvak.scrollTop=0;
  $('vergelijk').focus({preventScroll:true});
  const snede=kaart.snede||61;
  if(weer){schuif(standSchuif(kaart.id)??snede);return}
  schuif(weinig.matches?snede:100);
  if(!weinig.matches){
    const start=performance.now()+390;
    function open(t){
      const f=klem((t-start)/630,0,1);
      if(f>0)schuif(100-(100-snede)*soepel(f));
      if(f<1)schuifFrame=requestAnimationFrame(open);
    }
    schuifFrame=requestAnimationFrame(open);
  }
}
function maak(){
  if(gemaakt){wisselVel();return}
  if(!scherp||ontspant)return;
  ontspant=true;
  onderbreek();clearTimeout(opnameTimer);
  $('zoekhulp').hidden=true;
  try {sluiterKlik()} catch { /* de foto werkt ook als geluid niet beschikbaar is */ }
  if(weinig.matches){ontwikkel();return}
  for(const [i,el] of [...$('sluiter').children].entries()){
    const weg='translateY('+(i?101:-101)+'%)';
    el.animate([{transform:weg},{transform:'translateY(0)',offset:.22},
      {transform:'translateY(0)',offset:.47},{transform:weg}],{duration:420,easing:'linear'});
  }
  opnameTimer=setTimeout(ontwikkel,114);
}
function stopAfdruk(){
  afmaken?.();stopLens();
  clearTimeout(opnameTimer);cancelAnimationFrame(schuifFrame);
  for(const a of $('sluiter').getAnimations({subtree:true}))a.cancel();
  ontspant=false;
}
// Laat de echte afdruk uit de vergelijking komen. Het model verdwijnt
// onder de foto, de bewaarde stand van de schuif verandert niet.
let afmaken;
function inplakken(){
  if(afmaken)return;
  cancelAnimationFrame(schuifFrame);
  if(weinig.matches||+$('vergelijk').value>=99){toonFotoalbum();return}
  const opties={duration:185,easing:'cubic-bezier(.33,0,.24,1)',fill:'forwards'};
  const schuiver=$('snede').animate([{left:'100%',opacity:0}],opties);
  const a=$('oud').animate([{clipPath:'inset(0 0% 0 0)'}],opties);
  afmaken=()=>{a.cancel();schuiver.cancel();afmaken=null};
  a.onfinish=()=>{if(dialoog.open&&gemaakt)toonFotoalbum()};
}
$('fotoDoor').onclick=inplakken;
$('vergelijk').addEventListener('pointerdown',()=>cancelAnimationFrame(schuifFrame));
camera.addEventListener('pointerdown',e=>{
  if(gemaakt||e.button!==0||sleepCamera||e.target.closest('button,input'))return;
  if(statief&&(scherp||instap<1||ontspant))return;
  camera.setPointerCapture(e.pointerId);
  if(statief){sleepCamera={id:e.pointerId,x:e.clientX,y:e.clientY};return}
  sleepCamera={id:e.pointerId,x:e.clientX-dx,y:e.clientY-dy};
});
camera.addEventListener('pointermove',e=>{
  if(e.pointerId!==sleepCamera?.id||gemaakt)return;
  if(statief){
    const x=e.clientX-sleepCamera.x,y=e.clientY-sleepCamera.y;
    sleepCamera.x=e.clientX;sleepCamera.y=e.clientY;
    if(!x&&!y)return;
    const factor=(1+1.24*klem(Math.abs(dx)/.6,0,1))/Math.min(kadermaat.lens,innerWidth*.58);
    draaiStatief(dx+x*factor,dy+y/kadermaat.lens);
    return;
  }
  richt(e.clientX-sleepCamera.x,e.clientY-sleepCamera.y);
});
camera.addEventListener('lostpointercapture',()=>{
  sleepCamera=null;
  if(statief&&!pasFrame)valOpPlek();
});
$('richten').onclick=()=>{
  cancelAnimationFrame(schuifFrame);
  if(gemaakt)schuif(+$('vergelijk').value>50?0:100);
  else richt(0,0);
};
$('afdrukken').onclick=maak;
$('vergelijk').oninput=e=>{cancelAnimationFrame(schuifFrame);schuif(+e.target.value)};

// Vezels op het papier en kleine inkepingen op de vier buitenranden. Een vaste
// reeks houdt de rand op beide zijden gelijk, ook bij het omkeren.
function papiervezels(){
  const korrel='<svg xmlns="http://www.w3.org/2000/svg" width="220" height="220"><filter id="f"><feTurbulence type="fractalNoise" baseFrequency=".44 .61" numOctaves="3" stitchTiles="stitch"/><feColorMatrix type="saturate" values="0"/><feComponentTransfer><feFuncR type="linear" slope=".88" intercept=".48"/><feFuncG type="linear" slope=".9" intercept=".45"/><feFuncB type="linear" slope=".94" intercept=".4"/></feComponentTransfer></filter><path fill="#fff" filter="url(#f)" d="M0 0h220v220H0z"/></svg>';
  $('ontdek').style.setProperty('--vezels','url("data:image/svg+xml,'+encodeURIComponent(korrel)+'")');
  let zaad=1895;
  const rij=[];
  for(let k=0;k<4;k++){
    for(let i=0;i<175;i++){
      zaad=zaad*16807%2147483647;
      const x=100*i/175, y=.07+zaad/2147483647*.36;
      const [a,b]=[[x,y],[100-y,x],[100-x,100-y],[y,100-x]][k];
      rij.push(a.toFixed(2)+'% '+b.toFixed(2)+'%');
    }
  }
  $('ontdek').style.setProperty('--snijrand','polygon('+rij.join(',')+')');
}
function bronlinks(el,c){
  el.replaceChildren(...c.bronnen.map(([titel,url])=>{
    const a=document.createElement('a');
    a.textContent=titel;a.href=url;a.target='_blank';a.rel='noopener noreferrer';
    return a;
  }));
}

// Beide manieren om een foto te maken komen in dezelfde band terecht.
let vrij=null;
const {open:vrijFotograferen,sluit:wegMetFoto,status:fotoStatus}=kijker;
function cameraStand(s){
  vrij=s;
  if(modus!=='fotoalbum')modus=s?'fotomodus':'lopen';
  $('wandeling').hidden=!actief||!!s;
  $('wenkje').classList.remove('zicht');
  laatsteMatrix=null;
}
async function bewaar(s,gegevens){
  const {positie,...opname}=gegevens;
  const p=await window.fotoalbum.bewaarOpname({...opname,plek:opnamePlek(positie)});
  telPlekken();toonInKnop(p.mini);
  if(vrij!==s||modus!=='fotomodus')return;
  const w=Math.min(innerWidth*.52,innerHeight*.44*gegevens.ratio,440);
  const h=w/gegevens.ratio;
  const van={src:p.foto,datum:p.dag,marge:9,voet:32,x:(innerWidth-w)/2-9,y:(innerHeight-h)/2-20,w:w+18,h:h+41};
  window.fotoalbum.land(van,$('opnamen'));
  fotoStatus(p.tijdelijk?'Album alleen in dit venster · Bewaar de PNG':'Bewaard in Eigen foto’s  ·  P om te bekijken');
}
$('openFoto').onclick=()=>vrijFotograferen();
$('collectie').onclick=()=>toonFotoalbum();
$('vrij').onclick=()=>wandelen(false);
$('hervat').onclick=()=>wandelen(true);
$('sluit').onclick=()=>dicht();
dialoog.addEventListener('cancel',e=>{ e.preventDefault();dicht() });
window.addEventListener('keydown',e=>{
  if(!station.klaar||station.film?.bedekt||$('toneel').matches('.meet,.mis,.kaal,.film-aan')||$('ontdek').hidden||e.metaKey||e.ctrlKey||e.altKey||e.isComposing)return;
  const k=e.key.toLowerCase();
  const stop=()=>{e.preventDefault();e.stopImmediatePropagation()};
  if(modus==='fotomodus'){
    if(k==='p'){stop();if(!e.repeat)openOpnamen();return}
    return;
  }
  if(modus==='fotoalbum'){
    e.stopImmediatePropagation();
    if(k==='escape'||k==='m'||k==='p'){e.preventDefault();if(!e.repeat)window.fotoalbum.sluit()}
    if(k==='arrowleft'||k==='arrowright')window.fotoalbum.bladertoets(e);
    return;
  }
  if(!dialoog.open){
    if(document.querySelector('dialog[open]') || e.target.closest?.('input,textarea,select'))return;
    if(k==='v'){stop();if(!e.repeat)wandelen(!actief);return}
    if(k==='p'){stop();if(!e.repeat)toonFotoalbum();return}
    if(!actief)return;
    if(k==='f'){stop();if(!e.repeat&&!$('nader').inert)pakVondst()}
    else if(k==='escape'){stop();if(!e.repeat)wandelen(false)}
    return;
  }
  // De bestaande kijker luistert op window. Zolang een foto open is, mogen
  // de looptoetsen het standpunt van de speler niet veranderen.
  e.stopImmediatePropagation();
  if(k==='p'&&modus==='camera'&&gemaakt){e.preventDefault();if(!e.repeat)inplakken();return}
  if(k==='escape'&&!$('lensklep').hidden){
    e.preventDefault();lensklep(false);lensknop.focus({preventScroll:true});return;
  }
  if(k==='escape'){e.preventDefault();if(!e.repeat){dicht()}return}
  if(k==='tab'||(k==='enter'&&e.target.closest?.('a,button'))||(k===' '&&e.target.closest?.('button')))return;
  if(modus==='camera'&&!gemaakt){
    const pijl={arrowleft:[-1,0],a:[-1,0],arrowright:[1,0],d:[1,0],arrowup:[0,-1],w:[0,-1],arrowdown:[0,1],s:[0,1]}[k];
    if(pijl && statief){
      e.preventDefault();
      // Doorlopen met ingedrukte W mag de kijker niet omhoog kantelen.
      if(e.repeat && 'wasd'.includes(k))return;
      const stap=(Math.abs(dx)>.42?9:2.6)*rad;
      draaiStatief(dx-pijl[0]*stap,dy-pijl[1]*2.6*rad);return;
    }
    if(pijl){e.preventDefault();richt(dx+pijl[0]*9,dy+pijl[1]*9);return}
  }
  if(k==='f'||k===' '||k==='enter'){
    e.preventDefault();
    if(e.repeat)return;
    if(modus==='camera'){if(gemaakt||(!statief&&scherp))maak();else if(!statief)richt(0,0)}
  }
},true);
window.addEventListener('resize',()=>{
  if($('ontdek').hidden)return;
  laatsteMatrix=null;
  if(modus==='camera'){if(gemaakt)maakVel();else pasKader()}
});
let routePlek,herhaalPlek=false,nieuweAfdruk=false,uitBoek=false,archiefBewaard=true;
function opnamePlek(positie){
  const [x,y,z]=positie;
  const afstand=p=>Math.hypot(x-p.oog[0],y-p.oog[1],z-p.oog[2]);
  const dichtst=route.reduce((a,b)=>afstand(a)<afstand(b)?a:b);
  return afstand(dichtst)<7?dichtst.zone:'Station Nijmegen';
}
function standSchuif(id){
  try{
    const v=localStorage.getItem('station-nijmegen.schuif.'+id);
    return v===null?null:klem(Number(v),0,100);
  }catch{return null}
}
function onthoudSchuif(){
  try{localStorage.setItem('station-nijmegen.schuif.'+routePlek.id,$('vergelijk').value)}catch{}
}
function toonInKnop(src){
  const img=$('collectie').querySelector('.albumprent');
  img.src=src;img.hidden=false;
  $('collectie').querySelector('svg').setAttribute('hidden','');
}
function openOpnamen(){
  if(!vrij)return;
  if(vrij.bezig){vrij.openAlbum=true;return}
  const p=window.fotoalbum.eigenFotos.at(-1);
  if(!p){fotoStatus('Maak een foto met de ronde knop.');return}
  const r=$('opnamen').querySelector('img').getBoundingClientRect();
  const van=r.width?{src:p.foto,datum:p.dag,mini:true,x:r.x,y:r.y,w:r.width,h:r.height}:null;
  toonFotoalbum(p.id,van);
}
const gevondenPlekken=new Set(window.fotoalbum.eerder());
function telPlekken(){
  const opnamen=window.fotoalbum.eigenFotos;
  const aantal=gevondenPlekken.size+opnamen.length;
  const opname=opnamen.at(-1);
  $('opnamen').hidden=!opname;
  if(opname)$('opnamen').querySelector('img').src=opname.mini;
  $('collectie').querySelector('span').textContent='Album'+(aantal?' · '+aantal:'');
  $('collectie').title='Mijn album (P)';
  $('collectie').setAttribute('aria-label','Mijn album, '+aantal+(aantal===1?' foto':' foto’s'));
}
function toestandPlek(){
  const klaar=isVerzameld();
  kring.toggleAttribute('data-bewaard',klaar);
  kring.querySelector('use').setAttribute('href',klaar?'#i-bewaard':'#i-camera');
  kring.setAttribute('aria-label',klaar?'Opnieuw vergelijken':'Stap in de cirkel');
  laatsteMatrix=null;
}
function bewaarPlek(){
  gevondenPlekken.add(routePlek.id);
  try{
    localStorage.setItem(window.fotoalbum.sleutel,JSON.stringify([...gevondenPlekken]));
    window.fotoalbum.onthoud(routePlek.id);
    archiefBewaard=true;
  }catch{archiefBewaard=false}
  telPlekken();toestandPlek();
}
function stelPlek(p){
  routePlek=opname1895=p;herhaalPlek=false;toestandPlek();
  laatsteMatrix=null;binnenBereik=false;opnieuwGewapend=true;
  optiek.brandpuntMm=p.lens*36;
  document.querySelector('#lensklep p').textContent=optiek.brandpuntMm.toFixed(1).replace('.',',')+' mm · scherp op 45 cm';
  for(const img of [kaartje.querySelector('img'),$('oud')]){
    img.src=p.foto;img.alt=p.alt;
  }
  for(const bij of document.querySelectorAll('#toonbank .bijschrift,#fotorand .bijschrift,#onderschrift')){
    bij.querySelector('span').textContent='Nijmegen, '+p.jaar;
    bij.querySelector('small').textContent=p.nummer;
  }
  document.querySelector('#notablad .kop span').textContent=p.zone;
  document.querySelector('#notablad .nummer').textContent=p.nummer;
  $('fotoDoor').textContent='Mijn album →';
}
function naarRoute(p,afstand=3.9){
  rust();lopend=false;modus='lopen';
  stelPlek(p);
  const a=p.aanloop*Math.PI/8;
  const x=p.oog[0]+Math.sin(a)*afstand,z=p.oog[2]+Math.cos(a)*afstand;
  const y=station.loper.vloer.hoogte(x,z,1.08)+1.62;
  zetOog({oog:[x,y,z],yaw:a,pitch:afstand>10?.035:-.12,fov:52});
  focusWandeling();
}
function toonFotoalbum(doel,van){
  if(vrij?.bezig){vrij.openAlbum=true;return}
  const afdruk=dialoog.open?dicht(true,true):van;
  if(afdruk?.nieuw)toonInKnop(afdruk.src);
  $('wenkje').classList.remove('zicht');
  rust();modus='fotoalbum';lopend=herhaalPlek=false;laatsteMatrix=null;
  window.fotoalbum.open(gevondenPlekken,()=>{
    modus=vrij?'fotomodus':'lopen';focusWandeling();
  },afdruk,true,afdruk?.id||doel);
}
function uitAlbumNaar(actie,p){
  if(actie==='camera'){
    if(!vrij)vrijFotograferen();
    return;
  }
  if(!p||p.eigen)return;
  if(vrij)wegMetFoto();
  // De vergelijking is een tijdelijk camerastandpunt. Na het lezen
  // gaat de speler verder waar die het boek had geopend.
  rust();oudOog=leesOog();stelPlek(p);uitBoek=true;
  onderbreek();stopAfdruk();eindeInstap();bereidLensVoor();
  statief=false;instap=1;dx=dy=0;
  camera.classList.remove('rondkijken','scherp');
  toon('camera');ontwikkel(true);
}
// Houd het laatst getekende station achter het album. Ook tijdens het
// laden hoeft de kijker nu geen geometrie naar de videokaart te sturen.
function rustAchterAlbum(){
  const boek=$('routeboek'),lus=station.meting;
  if(!boek||!lus||typeof lus.wacht!=='boolean')return;
  let gepauzeerd=false;
  function hervat(){
    if(!gepauzeerd)return;
    gepauzeerd=false;
    if(!lus.bezig)lus.wacht=false;
  }
  new MutationObserver(()=>{
    if(boek.open){
      // Laat de ingebouwde snelheidsproef en zijn eigen pauzes met rust.
      if(!lus.bezig&&!lus.wacht)gepauzeerd=lus.wacht=true;
    }else if(!boek.classList.contains('afdalen'))hervat();
  }).observe(boek,{attributes:true,attributeFilter:['open','class']});
  // De bediening van de wandeling is al vrij tijdens het dichtklappen.
  function verder(e){
    if(!gepauzeerd||boek.open)return;
    if(e.type==='keydown'&&!/^(?:[wasdqerfc]|arrow\w+)$/i.test(e.key))return;
    hervat();
  }
  for(const naam of ['keydown','pointerdown','wheel'])window.addEventListener(naam,verder,{capture:true,passive:true});
}
function volgRoute(nu){
  const l=station.loper,m=station.motor.vp;
  if(!m)return;
  if(!lopend && !herhaalPlek && laatsteMatrix===m)return;
  if(!lopend && !herhaalPlek){
    // Selecteer wat werkelijk voor de speler ligt. Een afdruk achter de rug
    // mag een verder gelegen foto in het zicht niet verdringen.
    let beste=Infinity,doel=null;
    const o=l.oog;
    for(const p of route){
      const [x,,z]=p.oog,d=Math.hypot(x-o[0],z-o[2]),klaar=gevondenPlekken.has(p.id);
      if(d>(klaar?5.8:zichtBereik)||Math.abs(o[1]-p.oog[1])>1.55)continue;
      const plaat=[x,l.vloer.hoogte(x,z,1.08)+1.47,z],v=projecteer(m,plaat);
      const inBeeld=v&&v[0]>-.055&&v[0]<1.055&&v[1]>-.09&&v[1]<1.09;
      if(d>1.1&&!inBeeld)continue;
      const score=d+(klaar?24:0)+(p===routePlek?-.65:0);
      if(score>=beste || l.vloer.muurTussen(o,plaat))continue;
      doel=p;beste=score;
    }
    if(doel&&doel!==routePlek)stelPlek(doel);
  }
  toonVondst(nu);
}
function beginRoute(keuze){
  rustAchterAlbum();
  window.fotoalbum.voerUit=uitAlbumNaar;
  $('opnamen').onclick=openOpnamen;
  $('ontspan').title='Foto in album bewaren en PNG downloaden (Enter)';
  $('ontspan').setAttribute('aria-label',$('ontspan').title);
  window.fotoalbum.geladen.then(()=>{
    telPlekken();
    const p=window.fotoalbum.meestRecente();
    if(p)toonInKnop(p.eigen?p.mini:p.foto);
  });
  telPlekken();
  vondsten.dataset.route='';vondsten.setAttribute('aria-label','Fotoplek');
  vondsten.hidden=false;vondsten.dataset.proef=4;
  kring.hidden=kaartje.hidden=true;$('nader').inert=true;

  if(!keuze||keuze==='uit'||opties.get('fotomodus')==='aan')return;
  wandelen(true);
  const gericht=route.find(p=>String(p.nr)===keuze||p.id===keuze);
  if(gericht)naarRoute(gericht);
  else naarRoute(route.find(p=>p.id==='GN11218'),14);
}
const terug=$('hervat');
$('toneel').querySelector('.onder .knoppen').prepend(terug);
terug.className='knop';
terug.hidden=false;
$('toetsen').insertAdjacentHTML('beforeend','<dt><kbd>V</kbd></dt><dd>archieffoto’s ontdekken of terug naar het station</dd><dt><kbd>P</kbd></dt><dd>fotoalbum openen of sluiten</dd>');
papiervezels();
$('ontdek').hidden=false;
$('openFoto').hidden=false;
beginRoute(opties.get('route'));
cameraStand(kijker.sessie());
return {camera:cameraStand,bewaar,openOpnamen};
}
