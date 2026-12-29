/* Alleen de eigen vondsten. De volgorde is de volgorde van verzamelen. */
(() => {
  'use strict';
  const plekken=window.Fotoplekken;
  const sleutel='station-nijmegen.fotoplekken.v1';
  const los=!!document.getElementById('losAlbum');
  const el=los?document.getElementById('routeboek'):document.createElement('dialog');
  const klein=matchMedia('(max-width:760px), (max-aspect-ratio: 4/5)');
  const weinig=matchMedia('(prefers-reduced-motion:reduce)');
  if(!los){
    el.id='routeboek';
    el.setAttribute('aria-labelledby','boektitel');
    document.body.append(el);
  }
  const q=selector=>el.querySelector(selector);
  const gemak='cubic-bezier(.23,1,.32,1)', vloeiend='cubic-bezier(.77,0,.175,1)';
  const links='';
  const vind=id=>plekken.find(p=>p.id===id);
  function eerder(){
    try{
      const ids=JSON.parse(localStorage.getItem(sleutel));
      if(Array.isArray(ids))return ids.filter(vind);
    }catch{}
    return [];
  }
  // Kleine verwijzingen naar archiefstukken blijven in de bestaande lijst.
  // Een eigen negatief is een PNG, dus bewaren we de bytes in IndexedDB.
  const bladwijzer=sleutel+'.laatste';
  const eigenFotos=[];
  const fotoPad=pad=>pad.startsWith('blob:')?pad:links+pad;
  function onthoud(id){
    try{localStorage.setItem(bladwijzer,id)}catch{}
  }
  function laatst(){
    try{return localStorage.getItem(bladwijzer)}catch{return null}
  }
  function database(){
    return new Promise((ok,fout)=>{
      const db=indexedDB.open('station-nijmegen.album',1);
      db.onupgradeneeded=()=>db.result.createObjectStore('opnamen',{keyPath:'id'});
      db.onsuccess=()=>ok(db.result);
      db.onerror=db.onblocked=()=>fout(db.error);
    });
  }
  async function opslag(data){
    const db=await database();
    try{
      return await new Promise((ok,fout)=>{
        const tx=db.transaction('opnamen',data?'readwrite':'readonly');
        const vak=tx.objectStore('opnamen');
        const verzoek=data?vak.add(data):vak.getAll();
        tx.oncomplete=()=>ok(verzoek.result);
        tx.onabort=()=>fout(tx.error);
      });
    }finally{db.close()}
  }
  function registreer(opname,tijdelijk=false){
    const {id,datum,plek,blob,kleinbeeld}=opname;
    const tijd=new Date(datum);
    const dag=tijd.toLocaleDateString('nl-NL',{day:'numeric',month:'long',year:'numeric'});
    const uur=tijd.toLocaleTimeString('nl-NL',{hour:'2-digit',minute:'2-digit'});
    const foto=URL.createObjectURL(blob);
    const p={id,foto,eigen:true,tijdelijk,datum,dag,uur,jaar:tijd.getFullYear(),
      mini:kleinbeeld?URL.createObjectURL(kleinbeeld):foto,zone:'Eigen foto’s',
      titel:plek,alt:'Eigen foto van '+plek+' op '+dag+' om '+uur,
      bestand:opname.bestand,waarden:[opname.diafragma,opname.brandpunt,opname.afstand,opname.formaat],
      detail:[.5,.5,2.1],bronnen:[]};
    eigenFotos.push(p);
    return p;
  }
  let gelezen=false;
  async function leesFotos(){
    const bekend=new Set(eigenFotos.map(p=>p.id));
    try{
      const data=await opslag();
      for(const d of data)if(!bekend.has(d.id)&&d.blob instanceof Blob)registreer(d);
      eigenFotos.sort((a,b)=>a.datum-b.datum);
    }catch{ /* Bij geblokkeerde opslag blijven afdrukken in dit venster beschikbaar. */ }
    gelezen=true;
  }
  const geladen=leesFotos();
  function meestRecente(){
    const id=laatst();
    return eigenFotos.find(p=>p.id===id)||vind(id)||eigenFotos.at(-1)||vind(eerder().at(-1));
  }
  async function bewaarOpname(opname){
    await geladen;
    const data={...opname,id:'eigen-'+crypto.randomUUID()};
    try{
      const plaat=await createImageBitmap(data.blob);
      const c=document.createElement('canvas'),s=Math.min(1,192/Math.max(plaat.width,plaat.height));
      c.width=Math.max(1,Math.round(plaat.width*s));c.height=Math.max(1,Math.round(plaat.height*s));
      c.getContext('2d').drawImage(plaat,0,0,c.width,c.height);plaat.close();
      data.kleinbeeld=await new Promise(ok=>c.toBlob(ok,'image/jpeg',.9));
    }catch{ /* De originele opname kan ook zelf als miniatuur dienen. */ }
    let tijdelijk=false;
    try{await opslag(data)}catch{tijdelijk=true}
    const p=registreer(data,tijdelijk);
    if(!tijdelijk)onthoud(p.id);
    return p;
  }
  const start='./?route=vrij';
  // Van het leesvlak naar buiten volgen de vellen, het binnenleer, het plat en het buitenleer.
  // De linkerhelft en de draaiende kaft gebruiken precies dezelfde bladranden.
  const kanten=`
    <i class="boekkant onderkant"></i><i class="boekkant bovenkant"></i>
    <i class="boekkant boeksnee"></i><i class="boekkant rugkant"></i>`;
  // De twee buitenhoeken zijn kwartcirkels met dezelfde straal als het leer.
  const hoekenPlat=[-1,1].map(kant=>[1,3,5,7].map(i=>
    `<i class="boekkant platronding${kant<0?'':' onderboog'}" style="--hoek:${kant*i*11.25}deg"></i>`
  ).join('')).join('');
  function ruis(zaad){
    return ()=>((zaad=Math.imul(1664525,zaad)+1013904223>>>0)/4294967296);
  }
  // Kleine lokale texturen, één keer per sessie. De vezels blijven op het
  // papier zitten wanneer het blad wordt opgesplitst om het om te slaan.
  function textuur(naam,breed,hoog,inhoud){
    const svg=`<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${breed} ${hoog}" width="${breed}" height="${hoog}" preserveAspectRatio="none">${inhoud}</svg>`;
    el.style.setProperty(naam,`url("data:image/svg+xml,${encodeURIComponent(svg)}")`);
  }
  function maakPapier(){
    const toeval=ruis(1926);
    let pulp='';
    for(let i=0;i<360;i++){
      const x=Math.floor(toeval()*416),y=Math.floor(toeval()*416);
      const dx=(toeval()*4-2).toFixed(1),dy=(toeval()*3-1.5).toFixed(1);
      pulp+=`M${x} ${y}l${dx} ${dy}`;
    }
    textuur('--pulp',416,416,`<path d="${pulp}" stroke="#885323" stroke-width=".7" stroke-linecap="round" opacity=".32"/>`);
    // Kleine verkleuringen concentreren zich bij de blootliggende snede.
    let sporen='';
    for(let i=0;i<195;i++){
      const rand=Math.round(5+toeval()**3*95);
      const langs=Math.round(toeval()*540);
      const x=i%3===0?540-rand:langs, y=i%3===0?langs:i%3===1?rand:540-rand;
      sporen+=`<circle cx="${x}" cy="${y}" r="${(.2+toeval()**4*1.65).toFixed(2)}" opacity="${(.08+toeval()*.18).toFixed(2)}"/>`;
    }
    textuur('--sporen',540,540,`<g fill="#97551b">${sporen}</g>`);
  }
  maakPapier();
  function snijranden(zaad,aantal){
    // Vaste, kleine snijverschillen. Het papier verandert niet bij het openen.
    const toeval=ruis(zaad);
    // Tel vanaf het leer. De onderste vellen blijven altijd liggen.
    const lagen=Array.from({length:aantal},(_,i)=>{
      const z=1-(i+.55)/aantal;
      const marge=()=> (z*3.6+toeval()*1.1).toFixed(2)+'px';
      const tint=Math.round(73+toeval()*10-z*9);
      const boog=n=>Math.round(n*(1-z));
      const rand=`M0 ${boog(15)} C50 ${boog(-3)} 130 0 170 1 S405 ${boog(7)} 536 ${boog(9)} q4 0 4 3
        L540 ${537-boog(10)} q0 3 -3 3 C410 ${540-boog(7)} 262 ${539-boog(2)} 153 539 Q55 541 0 ${540-boog(15)}Z`;
      return `<svg class="katern" viewBox="0 0 540 540" preserveAspectRatio="none"
        style="--kop:${marge()};--voet:${marge()};--snij:${marge()};--tint:${tint}%">
        <path d="${rand}"/><path d="${rand}" fill="url(#papierschaduw)" stroke="none"/></svg>`;
    });
    return lagen.join('');
  }
  function boekhelft(){
    return `<div class="boekblok" aria-hidden="true">
      <div class="boekplat">${kanten}${hoekenPlat}<div class="binnenleer"><i class="papierval"></i></div></div>
      <div class="papierstapel">${kanten}</div>
    </div>`;
  }
  const voorblok=boekhelft();
  el.innerHTML=`
    <div class="boekwaas" aria-hidden="true"></div>
    <div class="boekbalk">
      <h1 id="boektitel">Mijn album</h1><span class="boekaantal"></span>
      <nav class="boekdelen" aria-label="Hoofdstukken">
        <button type="button" class="deelarchief">Archief <span></span></button>
        <button type="button" class="deeleigen">Eigen foto’s <span></span></button>
      </nav>
      ${los?'<a class="boekterug" href="'+start+'">Naar het station →</a>':'<button class="boekterug" title="Verder lopen (Esc)" aria-label="Album sluiten"><svg viewBox="0 0 24 24"><path d="M6 6 18 18 M6 18 18 6"/></svg></button>'}
    </div>
    <div class="boekpodium">
    <svg aria-hidden="true" style="position:absolute;width:0;height:0"><defs>
      <linearGradient id="papierschaduw">
        <stop stop-color="#331807" stop-opacity=".73"/>
        <stop offset=".07" stop-color="#563711" stop-opacity=".16"/>
        <stop offset=".19" stop-color="#fff5cc" stop-opacity=".14"/>
        <stop offset=".72" stop-color="#fff9dc" stop-opacity=".06"/>
        <stop offset="1" stop-color="#824a22" stop-opacity=".18"/>
      </linearGradient>
    </defs></svg>
    <div class="boekruimte">
    <div class="boekrug" aria-hidden="true"></div>
    <div class="boekhelft rechts" aria-hidden="true">${boekhelft()}</div>
    <div class="boekhelft links" aria-hidden="true">${voorblok}</div>
    <div class="boekbasis"><div class="boekstel">
      <div class="boekopen">
      <section class="boeklinks bladzijde" aria-label="Verzamelde afdruk">
        <div class="boekexlibris" hidden>
          <div class="boeketiket">
            <span>Fotoalbum</span>
            <svg viewBox="0 0 250 76" aria-hidden="true">
              <g fill="none" stroke="currentColor" stroke-width="2">
                <path d="M108 31C71 29 44 14 9 14q10 12 28 16l-13 1q14 11 31 12l-12 3q18 9 34 8l-11 5q16 5 35 1 M101 49Q57 43 31 28M104 39Q77 38 47 26"/>
                <path d="M142 31c37-2 64-17 99-17q-10 12-28 16l13 1q-14 11-31 12l12 3q-18 9-34 8l11 5q-16 5-35 1M149 49q44-6 70-21M146 39q27-1 57-13"/>
                <circle cx="125" cy="43" r="27"/><circle cx="125" cy="43" r="23"/><circle cx="125" cy="43" r="5"/>
                <path d="M125 20v18m0 10v18m-23-23h18m10 0h18m-39-16 12 12m8 8 12 12m-32 0 12-12m8-8 12-12"/>
              </g>
            </svg>
            <b>Station Nijmegen</b><em>Herinneringen aan het spoor</em>
          </div>
        </div>
        <div class="boekmontage">
          <div class="boekhouder">
            <div class="boekpapier">
            <button type="button" class="boekfoto" aria-label="Bekijk detail" aria-pressed="false">
              <img alt="" draggable="false">
              <span class="boekdetail"></span>
            </button>
            <div class="boekvoet"><span></span><i></i></div>
            </div>
            <i class="boekhoek lb"></i><i class="boekhoek rb"></i><i class="boekhoek ro"></i><i class="boekhoek lo"></i>
          </div>
        </div>
        <div class="boekextra" hidden>
          <div class="boekpaar"><button data-beeld="0">Op de trap</button><button data-beeld="1">Op het plein</button></div>
          <div class="boekbron"><a target="_blank" rel="noopener noreferrer"></a><button type="button"></button></div>
          <p aria-live="polite"></p>
        </div>
        <footer class="boekfolio"></footer>
      </section>
      <section class="bladzijde boektekst">
    <div class="boekleeg" hidden>
      <svg viewBox="0 0 100 80" aria-hidden="true"><path d="m22 60-10-44 66-9 2 12M26 18l64 5-4 50-64-5zM29 24l55 4-2 33-56-4z"/>
      <path d="m37 51 18-14 17 17m-11-11 6-4 9 10"/><circle cx="42" cy="36" r="3"/></svg>
      <h2>Je eerste foto</h2>
      <p>Lijn een zwevende archieffoto uit of maak zelf een foto met de camera. Elke afdruk krijgt hier een eigen blad.</p>
      ${los?'<a class="boekloop" href="'+start+'">Begin de wandeling</a>':'<button class="boekloop">Verder wandelen</button>'}
    </div>
        <div class="boekinhoud" hidden><h2>Inhoud</h2><div></div></div>
      <article class="boekrechts" aria-live="polite" tabindex="0">
        <div class="boekregel"><span></span><i></i></div>
        <h2></h2>
        <button class="boekvergelijk" type="button" hidden>
          <svg aria-hidden="true" viewBox="0 0 24 24"><rect x="2" y="5" width="20" height="14" rx="2"/><path d="M12 2v20M8 10l-2 2 2 2m8-4 2 2-2 2"/></svg>Vergelijk met het model
        </button>
        <div class="opnamedata" hidden>
          <p></p>
          <dl><dt>Diafragma</dt><dd></dd><dt>Brandpunt</dt><dd></dd><dt>Scherp op</dt><dd></dd><dt>Beeldformaat</dt><dd></dd></dl>
          <a>Download PNG ↓</a>
          <button type="button" class="boekcamera">Nieuwe foto</button>
          <small></small>
        </div>
        <div class="boekverhaal"></div>
        <details><summary>Archief en bronnen</summary><small></small><div class="boeklinksbron"></div></details>
      </article>
      <button class="boeklees" hidden>Lees verder ↓</button>
      <footer class="boekfolio"></footer>
      </section>
      <div class="boekdraad" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
      </div>
    </div>
    </div>
      <div class="kaftschaduw" hidden><div></div></div>
      <div class="kaft" aria-hidden="true" inert hidden>
        ${voorblok}
        <div class="kaftvoor">
          <div class="kaftlicht"></div>
          <div class="kaftband"><i></i><i></i><i></i><i></i></div>
          <div class="kaftkader">
            <svg class="kaftgevel" viewBox="0 0 360 134">
              <g fill="none" stroke="currentColor" stroke-width="1.45" stroke-linecap="round" stroke-linejoin="round">
                <defs>
                  <path id="boekraam" d="M0 0v-21q6-8 12 0V0M6-23V0M1-17h10"/>
                  <path id="boekpoort" d="M0 0v-14q7-8 14 0V0M1-12h12M7-11V0"/>
                  <g id="boekvleugel">
                    <path d="M20 121V96h43M15 93l12-18h36M29 79h27M36 93V82l5-6 5 6v11M40 89v-6h2v6M20 98h41M24 121v-4h35v4"/>
                    <path d="M28 117v-12q5-6 10 0v12m4 0v-12q5-6 10 0v12M33 105v11m14 0v11"/>
                    <path d="M62 121V54l-2-4 4-9 5-30 5 30 4 9-2 4v67M69 4v11m-2-7h4M64 41h10M61 50h16M62 54h14m-13 9h12m-12 5h12m-12 12h12m-12 12h12m-12 13h12M66 58v3m6-3v3"/>
                    <path d="M76 59h69m-69 4h69M78 56l10-25h68M87 35h66M82 55h60m-40 0V44l5-6 5 6v11m-6-4v-7h2v7M91 31v-6m47 6v-6M80 91h65"/>
                    <use href="#boekraam" x="83" y="90"/><use href="#boekraam" x="102" y="90"/><use href="#boekraam" x="121" y="90"/>
                    <path d="M143 92V49h-3l11-12v-5l7-7v-4l14-10v-4h5l3-6M147 52h18m-18 5h18m-20-10h21l4-5h10M153 34h7V24m3-4h17M166 38V28q3-4 6 0v10m5 0V28q1-2 3-2M147 62v28"/>
                    <use href="#boekraam" x="151" y="90"/>
                    <path d="M166 91V58a14 14 0 0 1 14-14M171 91V68h9m-4 1v21M76 92h98m-97 0-5 9h102m-102 3h108m-99 0v17m4-17v17m31-17v17m4-17v17m24-17v17m4-17v17M90 105v16h20v-16m-10 1v14m24 0v-14h14v14m-7-14v14"/>
                    <use href="#boekpoort" x="153" y="121"/>
                  </g>
                </defs>
                <use href="#boekvleugel"/><use href="#boekvleugel" transform="translate(360 0) scale(-1 1)"/>
                <circle cx="180" cy="57" r="7"/><path d="M180 52v5l4 2"/>
                <circle cx="180" cy="96" r="6"/><path d="M180 93v4h3"/>
                <use href="#boekpoort" x="173" y="121"/>
                <path d="M5 122h350M24 126h312m-230 4h148"/>
              </g>
            </svg>
            <span>Fotoalbum</span>
            <b>Station Nijmegen</b>
            <div class="kaftwiel"></div>
          </div>
        </div>
        <div class="kaftbinnen"></div>
      </div>
    </div>
    </div>
    <nav class="boekbladen" aria-label="Verzamelde foto’s" hidden>
      <button class="boekvorige" aria-label="Vorige bladzijde"><svg viewBox="0 0 24 24"><path d="m15 4-8 8 8 8"/></svg></button>
      <button class="boekbegin" aria-label="Inhoudsopgave" title="Inhoudsopgave"><svg viewBox="0 0 24 24"><path d="M4 5h1 M4 12h1 M4 19h1M9 5h11M9 12h11M9 19h11"/></svg></button>
      <div class="boekrij"></div>
      <button class="boekzijde" hidden></button>
      <button class="boekvolgende" aria-label="Volgende bladzijde"><svg viewBox="0 0 24 24"><path d="m9 4 8 8-8 8"/></svg></button>
    </nav>`;
  const podium=q('.boekpodium'),licht=q('.kaftlicht'),waas=q('.boekwaas'),kop=q('.boekbalk');
  const ruimte=q('.boekruimte'),band=q('.kaft'),binnen=q('.kaftbinnen'),slagschaduw=q('.kaftschaduw');
  const nav=q('.boekbladen'),leeg=q('.boekleeg');
  q('.kaftwiel').append(q('.boeketiket svg').cloneNode(true));
  for(let i=0;i<4;i++){
    const hoek=document.createElement('i');
    hoek.innerHTML='<svg viewBox="0 0 64 64"><path d="M3 63V30q16 0 16-11 11 0 11-16h33M9 35Q8 9 35 9M6 6l12 12M4 13Q1 2 13 4M10 28q22 1 16-8M28 10q1 22-8 16"/><circle cx="13" cy="13" r="3"/></svg>';
    q('.kaftkader').append(hoek);
  }
  let verzameld=[],nu,beeld,hoek,papier,terug;
  const afdruk=q('.boekfoto'), img=q('.boekfoto img'), blad=q('.boekstel');
  const vergroting=q('.boekdetail'), strook=q('.boekrij'), tekst=q('.boekrechts');
  function vergroot(aan){
    const [x,y,z]=beeld.detail;
    img.style.transform=aan?'translate('+(50-x*100)*z+'%,'+(50-y*100)*z+'%) scale('+z+')':'';
    afdruk.setAttribute('aria-pressed',String(aan));
    afdruk.setAttribute('aria-label',aan?'Toon hele foto':'Bekijk detail');
    vergroting.textContent=aan?'− Hele foto':'＋ Detail';
  }
  function kiesBeeld(i,ander=false){
    hoek=i;papier=ander;
    beeld=zetBeeld(openBoek,nu,i,ander);
  }
  function zetBeeld(root,nu,i,papier){
    const q=s=>root.querySelector(s),img=q('.boekfoto img');
    let beeld=i?nu.tweede:nu;
    if(nu.tweede){
      if(papier){
        const id=nu.afdrukken[i];
        beeld={...beeld,id,foto:'archief/'+id+'.jpg'};
      }
      const bron=q('.boekbron a');
      bron.textContent=(papier?'Afdruk':'Glasplaat')+' · '+beeld.id+' ↗';
      bron.href=[...nu.bronnen,...nu.dossier].find(b=>b[0].includes(beeld.id))[1];
      q('.boekbron button').textContent=papier?'Naar glasplaat':'Naar afdruk';
      q('.boekextra p').textContent=nu.notities[i][+papier];
      for(const b of root.querySelectorAll('[data-beeld]'))b.setAttribute('aria-pressed',String(+b.dataset.beeld===i));
    }
    img.src=fotoPad(beeld.foto);
    img.alt=beeld.alt;
    q('.boekvoet span').textContent=nu.eigen?nu.dag:'Nijmegen, '+nu.jaar;
    q('.boekvoet i').textContent=nu.eigen?nu.uur:nu.instelling+' · '+(nu.tweede?beeld.id:nu.nummer);
    img.style.transform='';
    q('.boekfoto').setAttribute('aria-pressed','false');
    q('.boekfoto').setAttribute('aria-label','Bekijk detail');
    q('.boekdetail').textContent='＋ Detail';
    return beeld;
  }
  function vulBlad(root,n){
    const q=s=>root.querySelector(s),paginaL=q('.boeklinks'),paginaR=q('.boektekst');
    const index=klein.matches?Math.ceil(n/2):n;
    const p=verzameld[index-1],titel=!index;
    q('.boekexlibris').hidden=!titel;
    q('.boekinhoud').hidden=!titel||!verzameld.length;
    q('.boekmontage').hidden=q('.boekrechts').hidden=titel;
    paginaL.hidden=klein.matches&&!(n%2);
    paginaR.hidden=klein.matches&&!!(n%2);
    paginaL.classList.toggle('schutblad',titel);
    paginaL.classList.toggle('metpaar',!!p?.tweede);
    paginaL.querySelector('footer').textContent=titel?'':2*index-1;
    paginaR.querySelector('footer').textContent=titel?'':2*index;
    if(titel){
      q('.boekextra').hidden=true;
      q('.boekinhoud').scrollTop=0;
      return;
    }
    q('.boekextra').hidden=!p.tweede;
    if(root===openBoek)kiesBeeld(0);else zetBeeld(root,p,0,false);
    q('.boekregel span').textContent=p.zone;
    q('.boekregel i').textContent='Nº '+String(index).padStart(2,'0');
    q('.boekrechts h2').textContent=p.titel;
    q('.boekvergelijk').hidden=los||!!p.eigen;
    q('details').hidden=!!p.eigen;
    const opname=q('.opnamedata');
    opname.hidden=!p.eigen;
    if(p.eigen){
      opname.querySelector('p').textContent=p.dag+'  ·  '+p.uur;
      opname.querySelectorAll('dd').forEach((vak,i)=>vak.textContent=p.waarden[i]);
      const link=opname.querySelector('a');
      link.href=p.foto;link.download=p.bestand;
      opname.querySelector('button').hidden=los;
      opname.querySelector('small').textContent=p.tijdelijk?'Alleen in dit venster. Download de foto om haar te bewaren.':'Bewaard in deze browser';
    }
    q('.boekverhaal').replaceChildren(...[p.tekst,p.extra,p.vervolg,p.naschrift].filter(Boolean).map(alinea=>{
      const par=document.createElement('p');par.textContent=alinea;return par;
    }));
    q('details').open=false;
    q('details small').textContent=p.eigen?'':p.soort+' · '+p.maker+' · '+p.archief+' · Publiek domein';
    q('.boeklinksbron').replaceChildren(...[...p.bronnen,...p.dossier||[]].map(([naam,url])=>{
      const a=document.createElement('a');a.textContent=naam+' ↗';a.href=url;
      a.target='_blank';a.rel='noopener noreferrer';return a;
    }));
    q('.boekrechts').scrollTop=0;q('.boekextra').scrollTop=0;
  }
  const openBoek=q('.boekopen'), paginaL=q('.boeklinks'), paginaR=q('.boektekst');
  const inhoudKnop=q('.boekbegin');
  const vorige=q('.boekvorige'), volgende=q('.boekvolgende'), zijKnop=q('.boekzijde');
  const lees=q('.boeklees');
  function leesruimte(){
    lees.hidden=tekst.hidden||paginaR.hidden||tekst.scrollHeight-tekst.scrollTop<=tekst.clientHeight+3;
  }
  lees.onclick=()=>tekst.scrollBy({top:tekst.clientHeight*.8,behavior:weinig.matches?'instant':'smooth'});
  tekst.addEventListener('scroll',leesruimte,{passive:true});
  new ResizeObserver(leesruimte).observe(tekst);
  let bladnr=0, kant=0, beweging=null, greep=null, onderdrukKlik=false;
  let laatsteOmslag=-Infinity;
  // 0 is de inhoud. Op een smal scherm krijgen de foto en het verhaal elk een eigen blad.
  const maximum=()=>verzameld.length*(klein.matches?2:1);
  const nummer=(n,z=0)=>klein.matches&&n?2*n-1+z:n;
  // Per afdruk komt er één vel in de band. Op een smal scherm tonen we
  // de foto en de tekst na elkaar, op hetzelfde fysieke vel.
  const balans=n=>klein.matches?Math.ceil(n/2):n;
  const basis=q('.boekbasis');
  const stapels=['.boekhelft.links','.boekhelft.rechts','.kaft'].map((sel,i)=>{
    const blok=q(sel+' .papierstapel'),kant=naam=>blok.querySelector('.'+naam);
    return {blok,schaduw:q(sel+' .papierval'),rechts:i===1,voor:kant('boeksnee'),kop:kant('bovenkant'),voet:kant('onderkant'),
      aantal:0,lagen:[]};
  });
  let dikte=0,breedte=0,gebonden=-1,velmaat=0;
  function meetBoek(){
    const aantal=verzameld.length,blok=stapels[1].blok;
    const maat=getComputedStyle(blok),w=parseFloat(maat.width);
    if(!w)return;
    // Een fotoblad met opgeplakte afdruk is dik. Bij grote albums
    // drukken de vellen elkaar geleidelijk platter onder het leer.
    const max=klein.matches?23:46;
    const papier=max*Math.tanh(aantal*(klein.matches?1.18:2.06)/max);
    const d=papier+1;  // vrije ruimte voor de voering van het scharnier
    if(w===breedte&&d===dikte&&gebonden===aantal)return;
    breedte=w;dikte=d;gebonden=aantal;velmaat=aantal?2*papier/aantal:0;
    podium.style.setProperty('--stapel',d+'px');
    if(stapels[0].lagen.length!==aantal){
      const links=snijranden(1894,aantal),rechts=snijranden(1930,aantal);
      for(const s of stapels){
        for(const vel of s.lagen)vel.remove();
        s.blok.insertAdjacentHTML('beforeend',s.rechts?rechts:links);
        s.lagen=[...s.blok.querySelectorAll('.katern')];s.aantal=0;s.zicht=undefined;
      }
    }
    const inspring=klein.matches?parseFloat(maat.left)*papier/w:0;
    for(const s of stapels)s.lagen.forEach((vel,i)=>{
      const rug=inspring+1+papier*(1-(i+.55)/aantal);
      const rand=d-(i+.55)*velmaat+inspring;
      const helling=(rand-rug)/breedte;
      vel.style.transform='matrix3d(1,0,'+helling+',0,0,1,0,0,0,0,1,0,0,0,'+rug+',1) rotateX(180deg)';
    });
  }
  function telVellen(s,deel){
    const n=Math.max(0,Math.min(s.lagen.length,Math.floor(deel+.2)));
    if(n===s.aantal&&s.zicht!==undefined)return;
    while(s.aantal<n)s.lagen[s.aantal++].style.visibility='visible';
    while(s.aantal>n)s.lagen[--s.aantal].style.visibility='';
    if(n)s.blok.style.setProperty('--velbreedte',100/n+'%');
    if(s.zicht!==(n>0)){
      s.zicht=n>0;
      s.blok.style.visibility=s.zicht?'':'hidden';
      s.schaduw.style.visibility=s.zicht?'':'hidden';
    }
  }
  const helling=k=>'matrix3d(1,0,'+k+',0,0,1,0,0,0,0,1,0,0,0,0,1)';
  const zet=(vak,transform)=>{vak.style.transform=transform};
  function verdeling(links,kaft=false){
    if(!breedte||!dikte)return;
    const aantal=verzameld.length;
    const k=(links-aantal/2)*velmaat/breedte;
    zet(basis,helling(-k));
    if(kaft){
      zet(binnen,helling(-k)+' rotateY(180deg) translateX(-100%)');
      zet(slagschaduw,helling(-k)+' translateZ(.25px)');
    }
    for(const [i,s] of stapels.entries()){
      if(i===2&&!kaft)continue;
      const vellen=s.rechts?aantal-links:links;
      telVellen(s,vellen);
      if(!s.aantal)continue;
      const schaal=(1+vellen*velmaat)/dikte,richting=s.rechts?-1:1;
      const dy=dikte*.115*richting,dx=dikte*.074*richting;
      zet(s.schaduw,'matrix(1,'+(-dy*(schaal-1)/breedte)+',0,1,'+dx*schaal+','+dy*schaal+')');
      zet(s.voor,'translateZ('+dikte+'px) rotateY(90deg) scaleX('+schaal+')');
      if(!kaft)continue;
      const a=1/schaal,p=(a-1)/(breedte+5);
      const snede=y=>'matrix3d('+a+','+y+',0,'+p+',0,1,0,0,0,0,1,0,0,0,0,1)';
      zet(s.kop,'rotateX(90deg) '+snede(dikte*p));
      zet(s.voet,'translateZ('+dikte+'px) rotateX(-90deg) '+snede(0));
    }
  }
  function verdeel(){verdeling(balans(nummer(bladnr,kant)),true)}
  function zetBlad(n,metStapel=true,uitstel=false){
    bladnr=klein.matches?Math.ceil(n/2):n;
    kant=klein.matches&&!(n%2)?1:0;
    if(metStapel)verdeel();
    nu=verzameld[bladnr-1];
    const titel=!bladnr;
    if(!uitstel)vulBlad(openBoek,n);
    inhoudKnop.setAttribute('aria-pressed',String(titel));
    q('.deelarchief').setAttribute('aria-pressed',String(!titel&&!nu.eigen));
    q('.deeleigen').setAttribute('aria-pressed',String(!!nu?.eigen));
    vorige.disabled=n===0;volgende.disabled=n===maximum();
    zijKnop.hidden=!klein.matches||titel;
    zijKnop.textContent=kant?'Foto':nu?.eigen?'Gegevens':'Verhaal';
    for(const knop of strook.children){
      const actief=String(knop.dataset.id===nu?.id);
      if(knop.getAttribute('aria-pressed')!==actief)knop.setAttribute('aria-pressed',actief);
    }
    if(nu&&strook.scrollWidth>strook.clientWidth){
      const vak=strook.getBoundingClientRect(),foto=strook.children[bladnr-1].getBoundingClientRect();
      if(foto.left<vak.left)strook.scrollLeft-=vak.left-foto.left+5;
      if(foto.right>vak.right)strook.scrollLeft+=foto.right-vak.right+5;
    }
    if(!uitstel)leesruimte();
  }
  function kopie(pagina){
    const vel=pagina.cloneNode(true);
    vel.querySelectorAll('[hidden]').forEach(e=>e.remove());
    vel.querySelectorAll('details:not([open]) > :not(summary)').forEach(e=>e.remove());
    vel.querySelectorAll('[aria-live]').forEach(e=>e.removeAttribute('aria-live'));
    vel.setAttribute('aria-hidden','true');vel.inert=true;
    return vel;
  }
  function laag(ouder,klasse){
    const div=document.createElement('div');div.className=klasse;
    ouder.append(div);return div;
  }
  const rolvakken=['.boekrechts','.boekinhoud','.boekextra'];
  const leesstand=()=>rolvakken.map(sel=>q(sel).scrollTop);
  function zetStand(vel,stand){
    stand.forEach((y,i)=>{
      const vak=vel.querySelector(rolvakken[i]);
      if(vak&&y)vak.scrollTop=y;
    });
  }
  function eindig(herstel=false,door=false){
    const b=beweging;
    if(!b)return;
    beweging=null;
    cancelAnimationFrame(b.frame);
    for(const a of b.animaties)a.cancel();
    b.waas?.cancel();b.vlak.remove();
    if(!door){
      openBoek.classList.remove('bladert');
      if(b.tekenVel)velGL?.bergOp();
    }
    if(herstel){
      zetBlad(b.van);
      if(nu?.tweede)kiesBeeld(b.hoek,b.papier);
      tekst.querySelector('details').open=b.bronnen;
      zetStand(openBoek,b.stand);
      if(nu)vergroot(b.zoom);
      leesruimte();
    }else if(!door){
      if(b.tekenVel){vulBlad(openBoek,b.naar);leesruimte()}
      verdeel();
    }
  }
  // Eén gebogen vel. De hoek neemt geleidelijk af van de rug naar de
  // buitenrand. De integraal van die hoek geeft een boog met vaste lengte.
  // Teken vanaf de rug naar de lezer, zodat de vouw zichzelf kan bedekken.
  function maakVel(){
    const doek=document.createElement('canvas');
    const gl=doek.getContext('webgl2',{alpha:true,antialias:true,depth:false,stencil:false});
    if(!gl)return null;
    const programma=gl.createProgram();
    function shader(soort,code){
      const s=gl.createShader(soort);
      gl.shaderSource(s,'#version 300 es\nprecision highp float;\n'+code);
      gl.compileShader(s);gl.attachShader(programma,s);gl.deleteShader(s);
    }
    shader(gl.VERTEX_SHADER,`
      uniform vec4 vorm;  // draaihoek, kromming, richting, enkel blad
      out vec2 uv;
      void main(){
        float u=float(gl_VertexID/2)/96., v=float(gl_VertexID%2);
        float boog=.615*vorm.y*u;
        float hoek=vorm.x+.61*vorm.y-boog;
        float r=u*(abs(boog)<.0001?1.:sin(boog)/boog);
        float x=r*cos(hoek), z=r*sin(hoek);
        float w=1.-z/5.7;
        float px=vorm.z*(x*(1.+vorm.w)-vorm.w*w);
        gl_Position=vec4(px/1.04,(2.*v-1.)/1.26,0.,w);
        uv=vec2(u,1.-v);
      }`);
    shader(gl.FRAGMENT_SHADER,`
      uniform sampler2D voor,achter;
      uniform vec4 vorm;
      uniform vec2 licht;
      in vec2 uv;
      out vec4 kleur;
      void main(){
        bool voorop=gl_FrontFacing;
        if(!voorop&&vorm.w>0.)discard;
        float kant=vorm.z*(voorop?1.:-1.);
        vec2 p=vec2(.5+kant*(uv.x*(1.+vorm.w)-vorm.w)*.5,uv.y);
        vec2 d=dFdx(p)*licht.y;
        vec4 v=voorop ? texture(voor,p)*.5+.25*(texture(voor,p+d)+texture(voor,p-d))
                      : texture(achter,p)*.5+.25*(texture(achter,p+d)+texture(achter,p-d));
        float schaduw=licht.x*(voorop?.38:.31)*(1.-.72*uv.x);
        kleur=vec4(mix(v.rgb,vec3(.22,.11,.05)*v.a,schaduw),v.a);
      }`);
    gl.linkProgram(programma);
    if(!gl.getProgramParameter(programma,gl.LINK_STATUS)){gl.deleteProgram(programma);return null}
    gl.useProgram(programma);
    gl.uniform1i(gl.getUniformLocation(programma,'voor'),0);
    gl.uniform1i(gl.getUniformLocation(programma,'achter'),1);
    const vorm=gl.getUniformLocation(programma,'vorm'),licht=gl.getUniformLocation(programma,'licht');
    gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,true);
    doek.addEventListener('webglcontextlost',()=>{bergOp();velGL=null;stopDruk();eindig()});
    const bladen=new Set(),onder=document.createElement('canvas'),papier=onder.getContext('2d');
    onder.className='boekonder';doek.className='boekboog';
    for(const c of [doek,onder])c.setAttribute('aria-hidden','true');
    const bergOp=()=>{onder.remove();doek.remove()};
    return {
      bergOp,
      druk(c){
        const vel=gl.createTexture();
        bladen.add(vel);
        gl.activeTexture(gl.TEXTURE2);
        gl.bindTexture(gl.TEXTURE_2D,vel);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);
        gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);
        gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,c);
        return vel;
      },
      vergeet(c){
        if(c?.inkt&&bladen.delete(c.inkt))gl.deleteTexture(c.inkt);
      },
      schoon(){
        for(const vel of bladen)gl.deleteTexture(vel);
        bladen.clear();
        bergOp();
        onder.width=onder.height=doek.width=doek.height=1;
      },
      leg(b,voor,achter){
        const w=Math.ceil(voor.width*1.04),h=Math.ceil(voor.height*1.26);
        if(doek.width!==w||doek.height!==h){doek.width=w;doek.height=h;gl.viewport(0,0,w,h)}
        if(!doek.isConnected){
          onder.width=voor.width;onder.height=voor.height;
          openBoek.append(onder,doek);
        }
        // Eén vaste ondergrond. De draad ligt tussen beide doeken.
        const x=onder.width/2,y=onder.height;
        papier.clearRect(0,0,onder.width,y);
        if(b.enkel)papier.drawImage(achter,0,0);
        else{
          papier.drawImage(b.teken>0?voor:achter,0,0,x,y,0,0,x,y);
          papier.drawImage(b.teken>0?achter:voor,x,0,x,y,x,0,x,y);
        }
        gl.frontFace(b.teken>0?gl.CW:gl.CCW);
        gl.activeTexture(gl.TEXTURE0);gl.bindTexture(gl.TEXTURE_2D,voor.inkt);
        gl.activeTexture(gl.TEXTURE1);gl.bindTexture(gl.TEXTURE_2D,achter.inkt);
        return (t,waas)=>{
          const op=Math.sin(t*Math.PI);
          gl.uniform4f(vorm,t*Math.PI*(b.enkel ? .69 : 1),op*(b.snel ? .54 : 1),b.teken,+b.enkel);
          gl.uniform2f(licht,op*op,waas);
          gl.clear(gl.COLOR_BUFFER_BIT);
          gl.drawArrays(gl.TRIANGLE_STRIP,0,194);
        };
      }
    };
  }
  let velGL;
  // Druk de nabije spreads één keer op de maat van het open boek. De echte
  // pagina's blijven selecteerbaar en bedienbaar zodra het vel neerkomt.
  const drukken=new Map();
  let drukker=null,eigen=null,wachtOpLezen,drukFrame,opruimen;
  function leesgegevens(){
    return {hoek,papier,stand:leesstand(),bronnen:tekst.querySelector('details').open,
      zoom:afdruk.getAttribute('aria-pressed')==='true'};
  }
  function leespositie(n,{hoek,papier,stand,bronnen,zoom}){
    if(!(n&&(bronnen||zoom||hoek||papier))&&!stand.some(Boolean))return '';
    return [n,hoek,papier,bronnen,zoom,...stand].join('/');
  }
  // Houd hooguit één extra afdruk bij voor ingezoomde of gescrolde pagina's.
  // Een volgende normale omslag krijgt weer de oorspronkelijke afdruk.
  function naLezen(){
    clearTimeout(wachtOpLezen);
    wachtOpLezen=setTimeout(()=>{
      if(beweging||kaftslag||drukker||!drukken.size||!(los||el.open))return;
      const sleutel=leespositie(nummer(bladnr,kant),leesgegevens());
      if(sleutel&&sleutel!==eigen?.sleutel)drukBoek(sleutel);
    },75);
  }
  for(const s of rolvakken)q(s).addEventListener('scroll',naLezen,{passive:true});
  openBoek.addEventListener('click',naLezen);
  tekst.querySelector('details').addEventListener('toggle',naLezen);
  function stopOpmaak(){
    cancelAnimationFrame(drukFrame);
    clearTimeout(wachtOpLezen);
    if(drukker){
      cancelAnimationFrame(drukker.frame);
      drukker.doek.onpaint=null;
      drukker.doek.remove();
      drukker=null;
    }
  }
  function stopDruk(){
    clearTimeout(opruimen);stopOpmaak();
    eigen=null;drukken.clear();velGL?.schoon();
  }
  // Oudere browsers kunnen dezelfde lokale opmaak in een SVG tekenen.
  // Geen externe stijlen, lettertypen of beelden ophalen. Laat de gewone
  // bladanimatie staan als de browser de afdruk afschermt.
  async function drukSVG(proef,doel,w,h){
    const sheet=[...document.styleSheets].find(s=>s.href && new URL(s.href).pathname.endsWith('/album.css'));
    const stijl=document.createElement('style');
    stijl.textContent=[...sheet.cssRules].map(regel=>regel.cssText).join('\n');
    const vel=proef.cloneNode(true),foto=vel.querySelector('.boekfoto img');
    if(foto.closest('[hidden]'))foto.removeAttribute('src');
    else{
      const img=proef.querySelector('.boekfoto img');
      const c=document.createElement('canvas'),s=Math.min(1,1050/Math.max(img.naturalWidth,img.naturalHeight));
      c.width=Math.round(img.naturalWidth*s);c.height=Math.round(img.naturalHeight*s);
      c.getContext('2d').drawImage(img,0,0,c.width,c.height);
      const blob=await new Promise(ok=>c.toBlob(ok,'image/jpeg',.94));
      foto.src=await new Promise((ok,fout)=>{
        const lezer=new FileReader();
        lezer.onload=()=>ok(lezer.result);lezer.onerror=fout;lezer.readAsDataURL(blob);
      });
    }
    const kop=document.createElement('div');
    kop.id='routeboek';kop.style.cssText=el.style.cssText;
    Object.assign(kop.style,{position:'absolute',display:'block',margin:0,padding:0,color:'#382917'});
    kop.append(stijl,vel);
    const svg='<svg xmlns="http://www.w3.org/2000/svg" width="'+innerWidth+'" height="'+innerHeight+'"><foreignObject width="100%" height="100%">'+new XMLSerializer().serializeToString(kop)+'</foreignObject></svg>';
    const img=new Image();
    img.src='data:image/svg+xml;charset=utf-8,'+encodeURIComponent(svg);
    await img.decode();
    doel.getContext('2d').drawImage(img,0,0,w,h,0,0,doel.width,doel.height);
  }
  function drukBoek(sleutel=''){
    if(!sleutel)stopOpmaak();
    if(weinig.matches||kaftslag||!(los||el.open)||!verzameld.length||location.protocol==='file:')return;
    if(!sleutel&&drukken.size===maximum()+1)return;
    const stijl=getComputedStyle(openBoek),w=parseFloat(stijl.width),h=parseFloat(stijl.height);
    if(!w||!h)return;
    if(velGL===undefined)velGL=maakVel();
    const aantal=maximum()+1;
    const schaal=Math.min(devicePixelRatio,1.5,Math.sqrt(12e6/(aantal*w*h)));
    const breed=Math.round(w*schaal/2)*2,hoog=Math.round(h*schaal);
    const direct=!!window.CanvasRenderingContext2D?.prototype.drawElementImage;
    if(sleutel&&!direct)return;
    const doek=document.createElement(direct?'canvas':'div');
    doek.className='boekdruk';doek.width=breed;doek.height=hoog;
    doek.style.width=w+'px';doek.style.height=h+'px';
    doek.setAttribute('content','drawable');doek.setAttribute('layoutsubtree','');
    doek.setAttribute('aria-hidden','true');doek.inert=true;
    const proef=laag(doek,'boekproef');
    proef.setAttribute('drawable','');
    proef.style.width=w+'px';proef.style.height=h+'px';
    proef.append(paginaL.cloneNode(true),paginaR.cloneNode(true));
    proef.querySelectorAll('[aria-live]').forEach(x=>x.removeAttribute('aria-live'));
    el.append(doek);
    const ctx=direct&&doek.getContext('2d');
    const klus=drukker={doek,frame:0};
    function klaar(){
      doek.onpaint=null;doek.remove();drukker=null;
    }
    function volgendeDruk(){
      if(klus!==drukker)return;
      if(kaftslag||beweging){klus.frame=requestAnimationFrame(volgendeDruk);return}
      const hier=nummer(bladnr,kant);
      let n=hier;
      if(sleutel){
        if(beweging||sleutel!==leespositie(hier,leesgegevens())){klaar();return}
        zetStand(proef,leesstand());
      }else{
        for(let d=0;d<aantal;d++){
          if(hier>=d&&!drukken.has(hier-d)){n=hier-d;break}
          if(hier+d<aantal&&!drukken.has(hier+d)){n=hier+d;break}
        }
        vulBlad(proef,n);
      }
      const foto=proef.querySelector('.boekfoto img');
      const teken=()=>{
        if(klus!==drukker)return;
        if(beweging){klus.frame=requestAnimationFrame(teken);return}
        const artikel=proef.querySelector('.boekrechts');
        if(!sleutel)proef.querySelector('.boeklees').hidden=artikel.hidden||artikel.scrollHeight<=artikel.clientHeight+3;
        const maak=async()=>{
          doek.onpaint=null;
          if(klus!==drukker)return;
          try{
            const afdruk=document.createElement('canvas');
            afdruk.width=breed;afdruk.height=hoog;
            if(direct){
              ctx.drawElementImage(proef,0,0,breed,hoog);
              afdruk.getContext('2d').drawImage(doek,0,0);
              ctx.clearRect(0,0,breed,hoog);
            }else{
              await drukSVG(proef,afdruk,w,h);
              if(klus!==drukker)return;
            }
            if(velGL)afdruk.inkt=velGL.druk(afdruk);
            if(sleutel){
              // Een lopende omslag kan de vorige afdruk nog gebruiken.
              if(beweging){velGL?.vergeet(afdruk);klaar();return}
              velGL?.vergeet(eigen?.vel);eigen={sleutel,vel:afdruk};
            }else drukken.set(n,afdruk);
          }catch{if(klus===drukker)klaar();return}
          if(!sleutel&&drukken.size<aantal)klus.frame=requestAnimationFrame(volgendeDruk);
          else klaar();
        };
        if(direct){doek.onpaint=maak;doek.requestPaint?.()}else maak();
      };
      if(n&&(!foto.complete||!foto.naturalWidth))foto.decode().then(teken,()=>{if(klus===drukker)klaar()});
      else teken();
    }
    klus.frame=requestAnimationFrame(volgendeDruk);
  }
  function snij(doek,x,breed){
    const vel=document.createElement('canvas');
    vel.width=Math.ceil(breed);vel.height=doek.height;
    vel.getContext('2d').drawImage(doek,x,0,breed,doek.height,0,0,vel.width,vel.height);
    return vel;
  }
  // Elke uitsnede kijkt door een smal venster naar een pagina op ware grootte.
  // Ook procentuele witruimte, de scrollstand en de zoom blijven zo gelijk.
  function voorbereiden(naar,snel=false){
    const van=nummer(bladnr,kant), teken=naar>van?1:-1, enkel=klein.matches;
    const bron=enkel?(kant?paginaR:paginaL):(teken>0?paginaR:paginaL);
    const blijft=teken>0?paginaL:paginaR;
    const b={van,naar,teken,enkel,snel,voortgang:0,...leesgegevens(),
      breed:parseFloat(getComputedStyle(bron).width),stroken:[],animaties:[]};
    const sleutel=leespositie(van,b);
    b.aangepast=!!sleutel;
    const druk=sleutel?(eigen?.sleutel===sleutel&&eigen.vel):drukken.get(van);
    const keer=drukken.get(naar);
    const klaar=druk&&(enkel||keer);
    const gebogen=!!(velGL&&druk&&keer);
    const helft=klaar?druk.width/(enkel?1:2):0;
    const voor=klaar?druk:kopie(bron);
    const vast=gebogen||enkel?null:klaar?snij(druk,teken>0?0:helft,helft):kopie(blijft);
    openBoek.classList.add('bladert');
    zetBlad(naar,false,gebogen);
    const achter=enkel?null:klaar?keer:kopie(blijft);
    const vlak=document.createElement('div');
    b.vlak=vlak;vlak.className='boekbeweging';
    vlak.inert=true;vlak.setAttribute('aria-hidden','true');
    if(vast){
      const stil=laag(vlak,'boekvast');
      stil.style.left=teken>0?'0%':'50%';stil.append(vast);
    }
    const val=laag(vlak,'boekval');
    b.schaduw=laag(val,'boekschaduw');
    if(enkel&&teken<0)val.classList.add('vanlinks');
    b.begin=balans(van);b.einde=balans(naar);
    if(gebogen){
      b.tekenVel=velGL.leg(b,druk,keer);
      b.tekenVel(0,0);
      openBoek.append(vlak);
      beweging=b;return b;
    }
    b.lens=laag(vlak,'boeklens');
    const vel=laag(b.lens,'boekvel');
    vel.style.perspective=(b.breed*5.7)+'px';
    vel.style.perspectiveOrigin=enkel?(teken>0?'0% 50%':'100% 50%'):'50% 50%';
    // Kleinere stroken waar je een vel langzaam omkrult. Bij doorbladeren
    // beweegt een bundel minder soepel en volstaan enkele bredere vlakken.
    const aantal=snel?6:klaar?14:10, breedte=b.breed/aantal;
    const rechts=teken===1;
    vel.style.setProperty('--lichtkant',rechts?'90deg':'270deg');
    for(let i=0;i<aantal;i++){
      const strook=laag(vel,'boekstrook');
      const overlap=i===aantal-1?0:1;
      strook.style.cssText='width:'+(breedte+overlap)+'px;'+(rechts?'left:':'right:')+(enkel?0:50)+'%;transform-origin:'+(rechts?'0%':'100%')+' 50%';
      const zijde=(pagina,omgekeerd)=>{
        const mantel=laag(strook,'boekvlak'+(omgekeerd?' keerzijde':''));
        const kant=rechts!==omgekeerd?'left':'right';
        if(klaar){
          const w=(breedte+overlap)*helft/b.breed;
          const x=kant==='left'?(enkel?0:helft)+i*helft/aantal:helft-i*helft/aantal-w;
          mantel.append(snij(pagina,x,w));
        }else{
          const uitsnede=laag(mantel,'boekuitsnede');
          uitsnede.style.cssText='width:'+b.breed+'px;'+kant+':'+(-i*breedte)+'px';
          uitsnede.append(pagina.cloneNode(true));
        }
        // Hetzelfde verloop loopt door tot de vrije rand van het hele vel.
        const licht=laag(mantel,'boekschakering');
        licht.style.backgroundSize=b.breed+'px 100%';
        licht.style.backgroundPosition=kant+' '+(-i*breedte)+'px top 0px';
        return licht;
      };
      b.stroken.push({strook,voor:zijde(voor,false),achter:achter?zijde(achter,true):null});
    }
    openBoek.append(vlak);
    if(vast)zetStand(vast,b.stand);
    if(b.stand.some(Boolean)){
      for(const s of b.stroken)zetStand(s.voor.parentNode,b.stand);
    }
    beweging=b;return b;
  }
  // Een boog met vaste papierlengte. Elk vlak begint op het eindpunt van
  // het vorige, ook aan de boven- en onderrand. Het midden komt naar voren.
  function buiging(b,t){
    const hoek=t*Math.PI*(b.enkel ? .69 : 1), op=Math.sin(t*Math.PI);
    const aantal=b.stroken.length,breed=b.breed/aantal;
    let x=0,z=0;
    return b.stroken.map((_,i)=>{
      const u=(i+.5)/aantal;
      const a=hoek+op*(.61-1.23*u)*(b.snel ? .54 : 1);
      const transform='translate3d('+(b.teken*x)+'px,0,'+z+'px) rotateY('+(-b.teken*a)+'rad)';
      x+=Math.cos(a)*breed;z+=Math.sin(a)*breed;
      return {transform};
    });
  }
  // Projecteer de vrije rand op het papier eronder. Het licht komt
  // schuin van links. De schaduwrand ligt dus rechts van het vel.
  function bladschaduw(b,t){
    const a=t*Math.PI*(b.enkel ? .69 : 1),hoog=Math.sin(a);
    const x=Math.cos(a)+b.teken*.22*hoog;
    const breedte=b.enkel?Math.max(0,x):b.teken*x;
    return {opacity:Math.sin(Math.PI*t)*.78,transform:'scaleX('+breedte+')'};
  }
  function buig(b,t){
    // Laat de waas snel uitdoven wanneer de hand het papier stilhoudt.
    const nu=performance.now(),dt=Math.max(10,nu-(b.tijd??nu-16));
    const v=Math.abs(t-b.voortgang)*b.breed/dt;
    b.tijd=nu;b.voortgang=t;
    b.waas?.cancel();
    if(b.tekenVel)b.tekenVel(t,0);
    else b.waas=b.lens.animate([{filter:'blur('+Math.min(.85,v*.42)+'px)'},{filter:'blur(0px)'}],{duration:100,easing:gemak});
    const vorm=buiging(b,t),licht=Math.sin(Math.PI*t)**2;
    b.stroken.forEach((s,i)=>{
      s.strook.style.transform=vorm[i].transform;
      s.voor.style.opacity=licht*.38;
      if(s.achter)s.achter.style.opacity=licht*.31;
    });
    Object.assign(b.schaduw.style,bladschaduw(b,t));
    verdeling(b.begin+(b.einde-b.begin)*t);
  }
  const bladduur=470;
  function loslaten(b,terugveren=false){
    cancelAnimationFrame(b.frame);
    if(b.doel!=null)b.voortgang=b.doel;
    b.waas?.cancel();
    const van=b.voortgang, tot=terugveren?0:1, afstand=Math.abs(tot-van);
    if(weinig.matches||afstand<.015){
      eindig(terugveren);
      if(!b.sluiten&&b.volgend!=null)ga(b.volgend,true);
      return;
    }
    b.herstel=terugveren;
    const tijd=Math.max(135,Math.round((b.duur||(b.snel?215:bladduur))*afstand));
    // Verdeel bij snel bladeren meer beelden over het passeren van de rug.
    const easing=van?'cubic-bezier(.25,.55,.3,1)':b.snel?
      'cubic-bezier(.27,.26,.56,.94)':'cubic-bezier(.33,.14,.48,1)';
    const speel=(vak,frames)=>{
      const a=vak.animate(frames,{duration:tijd,easing,fill:'both'});
      b.animaties.push(a);return a;
    };
    const stappen=b.snel?12:26;
    const f=Array.from({length:stappen+1},(_,i)=>van+(tot-van)*i/stappen);
    if(!b.tekenVel){
      const vormen=f.map(t=>buiging(b,t));
      const voor=f.map(t=>({opacity:.38*Math.sin(t*Math.PI)**2}));
      const achter=f.map(t=>({opacity:.31*Math.sin(t*Math.PI)**2}));
      for(const [i,s] of b.stroken.entries()){
        speel(s.strook,vormen.map(v=>({transform:v[i].transform})));
        speel(s.voor,voor);
        if(s.achter)speel(s.achter,achter);
      }
      // Alleen het bewegende vel. Geen onscherpte op de vaste tekst, bij
      // stilhouden met je vinger of vlak voor het neerkomen op de stapel.
      if(!b.snel)speel(b.lens,f.map((t,i)=>{
        const vaart=Math.sin(Math.PI*i/stappen)*Math.sin(Math.PI*t)*Math.min(1,afstand*2);
        return {filter:'blur('+(vaart*(b.enkel ? .8 : 1.15))+'px)'};
      }));
    }
    const tijdlijn=speel(b.schaduw,f.map(t=>bladschaduw(b,t)));
    // Eén klok voor het papier, zijn schaduw en de twee snijranden.
    const teken=()=>{
      if(beweging!==b)return;
      const p=tijdlijn.effect.getComputedTiming().progress??0;
      const t=van+(tot-van)*p;
      verdeling(b.begin+(b.einde-b.begin)*t);
      b.tekenVel?.(t,Math.sin(Math.PI*p)*Math.sin(Math.PI*t)*1.25);
      b.frame=requestAnimationFrame(teken);
    };
    teken();
    tijdlijn.onfinish=()=>{
      if(beweging!==b)return;
      const door=b.volgend!=null?b.naar+Math.sign(b.volgend-b.naar):
        vastgehouden?b.naar+vastgehouden.stap:null;
      eindig(b.herstel,!!(b.tekenVel&&!b.aangepast&&!b.sluiten&&!b.herstel&&door!=null&&door!==b.naar&&drukken.has(door)));
      if(b.sluiten)sluit();
      else if(b.volgend!=null)ga(b.volgend,true);
      else if(vastgehouden)volgendVel();
    };
  }
  function ga(n,snel=false,duur=0){
    if(kaftslag?.dicht||n<0||n>maximum())return;
    if(kaftslag){
      kaftslag.naar=n;return;
    }
    if(weinig.matches){
      stopReis();greep=null;eindig();
      if(n!==nummer(bladnr,kant))zetBlad(n);
      return;
    }
    if(beweging){
      // Houd één bestemming bij. Bij terugklikken draait dezelfde omslag
      // vanaf zijn huidige hoek terug, ook als het vel nog in de lucht is.
      const b=beweging;
      if(b.sluiten)return;
      if(!b.animaties.length||b.voortgang){
        b.volgend=n;
        for(const a of b.animaties)a.updatePlaybackRate(2.65);
        return;
      }
      b.herstel=b.teken*(n-b.van)<=0;
      b.volgend=n===(b.herstel?b.van:b.naar)?null:n;
      vorige.disabled=n===0;volgende.disabled=n===maximum();
      for(const a of b.animaties)a.updatePlaybackRate(b.herstel?-2.65:2.65);
      return;
    }
    if(n===nummer(bladnr,kant))return;
    stopReis();greep=null;
    const nu=performance.now();
    snel=snel||(duur?duur<290:nu-laatsteOmslag<520);
    laatsteOmslag=nu;
    // Ook via de inhoud en de miniaturen gaat er steeds één vel over
    // de rug. Naar een verre foto bladeren mag in een hoger tempo.
    const van=nummer(bladnr,kant),ver=Math.abs(n-van)>1;
    const b=voorbereiden(ver?van+Math.sign(n-van):n,snel||ver);
    if(ver)b.volgend=n;
    b.duur=ver?145:duur;
    loslaten(b);
  }
  const bestemming=()=>beweging?.volgend??(beweging?.herstel?beweging.van:nummer(bladnr,kant));
  function blader(stap){
    if(verzameld.length)ga(bestemming()+stap);
  }
  // Eén omslag per keer, onafhankelijk van de toetsherhaling van het systeem.
  // Na loslaten mag alleen het papier dat al beweegt nog neerkomen.
  let vastgehouden=null;
  function stopToets(){
    clearTimeout(vastgehouden?.timer);
    vastgehouden=null;
  }
  function volgendVel(){
    const toets=vastgehouden;
    if(!toets)return;
    const n=(kaftslag?.naar??bestemming())+toets.stap;
    if(n<0||n>maximum()||kaftslag?.dicht||beweging?.sluiten){stopToets();return}
    if(kaftslag){kaftslag.naar=n;return}
    const duur=Math.round(140+(bladduur-140)*.64**toets.aantal++);
    ga(n,false,duur);
    // Zonder beweging is er geen einde van een animatie om op te wachten.
    if(weinig.matches)toets.timer=setTimeout(volgendVel,duur);
  }
  function bladertoets(e){
    if(e.key!=='ArrowLeft'&&e.key!=='ArrowRight')return;
    e.preventDefault();
    if(e.repeat||greep||!verzameld.length)return;
    stopToets();
    vastgehouden={toets:e.key,stap:e.key==='ArrowRight'?1:-1,aantal:0};
    volgendVel();
  }
  window.addEventListener('keyup',e=>{
    if(e.key===vastgehouden?.toets)stopToets();
  },true);
  window.addEventListener('blur',stopToets);
  window.addEventListener('pagehide',stopToets);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)stopToets()});
  el.addEventListener('pointerdown',stopToets,true);
  // Eén tijdlijn voor de boekband, de rol van de rug en de lichtval.
  // Een tweede druk op P keert de lopende beweging op dezelfde hoek om.
  const duurKaft=900,duurDicht=500;
  let kaftslag=null;
  function geefTerug(){
    if(los||!el.open)return;
    // De gebruiker kan meteen doorlopen terwijl het boek wegzakt.
    el.classList.add('afdalen');el.inert=true;el.close();
    const klaar=terug;terug=null;klaar?.();
  }
  function afronden(){
    // Het vrijgeven van de grote tekenvlakken hoort niet bij het
    // laatste beeld van de kaft. Heropening kan dezelfde afdrukken gebruiken.
    stopOpmaak();opruimen=setTimeout(stopDruk,2500);
    if(los){location.assign(q('.boekterug').href);return}
    geefTerug();el.classList.remove('afdalen');el.inert=false;
    const klaar=naSluiten;naSluiten=null;klaar?.();
  }
  function stopKaft(){
    const k=kaftslag;
    if(!k)return;
    kaftslag=null;
    cancelAnimationFrame(k.frame);
    for(const a of k.animaties)a.cancel();
    for(const vlak of [ruimte,band,q('.boekrug'),slagschaduw.firstElementChild])vlak.style.removeProperty('transform');
    slagschaduw.firstElementChild.style.removeProperty('opacity');
    ruimte.classList.remove('klapt');
    binnen.replaceChildren();band.hidden=slagschaduw.hidden=true;
  }
  function vulBinnen(){
    if(klein.matches)return;
    // Alleen de fotobladzijde draait mee. Lees de schuifstand voordat
    // de kopie de browser opnieuw de bladspiegel laat uitrekenen.
    const stand=leesstand();
    const helft=kopie(blad);
    helft.querySelector('.boektekst').remove();
    binnen.replaceChildren(helft);zetStand(helft,stand);
  }
  function keerOm(dicht){
    kaftslag.dicht=dicht;
    if(dicht)stopOpmaak();
    for(const a of kaftslag.animaties){
      a.updatePlaybackRate(dicht?-duurKaft/duurDicht:1);
      if(a.playState==='finished')a.play();
    }
  }
  function beweegKaft(dicht){
    if(weinig.matches){
      if(dicht)afronden();
      else podium.animate([{opacity:.42},{opacity:1}],{duration:150,easing:gemak});
      return;
    }
    if(dicht)stopOpmaak();
    const k={dicht,animaties:[]};kaftslag=k;
    vulBinnen();
    band.hidden=slagschaduw.hidden=false;
    ruimte.classList.add('klapt');
    const animeer=(vak,beelden)=>{
      const a=vak.animate(beelden,{duration:duurKaft,fill:'both'});
      if(dicht){
        a.currentTime=duurKaft;
        a.playbackRate=-duurKaft/duurDicht;
      }
      k.animaties.push(a);return a;
    };
    const smal=klein.matches;
    const houding=(y,z,rol,x,draai,schaal,links)=>
      'translate3d(0,'+y+'%,'+z+'px) rotateZ('+rol+'deg) rotateX('+x+'deg) rotateY('+draai+'deg) scale('+schaal+') translateX('+(smal?0:links)+'%)';
    // Eén klok voor de hele band. Rechtstreeks uit de actuele tijd
    // bepalen we ook bij omkeren de precieze hoek tussen de platten.
    // Tijdens optillen schuift het scharnier al naar zijn leespositie.
    const klok=animeer(ruimte,[]);
    const rol=q('.boekrug'),val=slagschaduw.firstElementChild;
    const optillen=t=>1-(1-t)**3;
    function draai(){
      if(kaftslag!==k)return;
      const ms=klok.currentTime??(dicht?duurKaft:0);
      k.frame=requestAnimationFrame(draai);
      if(k.tijd===ms)return;
      k.tijd=ms;
      const v=Math.max(0,Math.min(1,(ms-240)/(duurKaft-240)));
      const a=v*v*(3-2*v);
      if(ms<240){
        const p=optillen(Math.max(0,ms/240));
        ruimte.style.transform=houding(19-18*p,-225+187*p,smal?-4+3*p:-9+5*p,
          34-(smal?15:6)*p,-23-(smal?-7:6)*p,.91+.03*p,-25);
      }else{
        ruimte.style.transform=a===1?'var(--rust)':stand(a);
      }
      band.style.transform='rotateY('+(-180*a)+'deg)';
      rol.style.transform='translateZ(calc(-1 * var(--dikte))) rotateY('+(-90-90*a)+'deg) scaleX('+Math.cos(a*Math.PI/2)+')';
      val.style.opacity=Math.min(1,Math.max(0,1.3-1.6*a))*.86;
      val.style.transform='scaleX('+Math.max(0,Math.cos(Math.PI*a)+.22*Math.sin(Math.PI*a))+')';
    }
    function stand(open){
      const dicht=1-open,op=Math.sin(open*Math.PI);
      const x=((smal?19:28)*dicht+(smal?5:13)*open)*(1-op)**2+op;
      const draai=-(smal?16:29)*dicht*dicht-(smal?0:.8)*open;
      const rol=(smal?-1:-4)*dicht-(smal?0:.35)*open;
      const y=dicht-(smal ? .32 : 1)*open+op;
      return houding(y,-38*dicht-95*op,rol,x,draai,
        .94*dicht+(smal ? .993 : .989)*open-.035*op,-25*dicht-3*op);
    }
    draai();
    for(const rand of ruimte.querySelectorAll('.papierstapel :is(.bovenkant,.onderkant)')){
      animeer(rand,[{opacity:1},{opacity:1,offset:.34},{opacity:0,offset:.53},{opacity:0}]);
    }
    animeer(licht,[
      {opacity:.05,transform:'translateX(-32%)'},
      {opacity:.68,transform:'translateX(-9%)',offset:.27},
      {opacity:.42,transform:'translateX(19%)',offset:.47},
      {opacity:0,transform:'translateX(35%)',offset:.60}
    ]);
    const zichtbaar=[{opacity:0,easing:gemak},{opacity:1,offset:.2},{opacity:1}];
    animeer(podium,zichtbaar);
    animeer(waas,[{opacity:0},{opacity:1,offset:.2},{opacity:1}]);
    animeer(kop,[{opacity:0},{opacity:1,offset:.20},{opacity:1}]);
    animeer(nav,[{opacity:0},{opacity:0,offset:.7,easing:gemak},{opacity:1,offset:.9},{opacity:1}]);
    klok.onfinish=()=>{
      if(k!==kaftslag)return;
      stopKaft();
      if(k.dicht){afronden();return}
      if(verzameld.length&&drukken.size<maximum()+1&&!drukker){
        // Eerst het vlakke eindbeeld tonen. Een direct gevraagde omslag
        // heeft voorrang op het aanmaken van nog ongelezen bladzijden.
        const voorbereiden=()=>{
          if(kaftslag||(!los&&!el.open))return;
          if(beweging){drukFrame=requestAnimationFrame(voorbereiden);return}
          drukBoek();
        };
        drukFrame=requestAnimationFrame(voorbereiden);
      }
      if(k.naar!=null){
        if(vastgehouden)vastgehouden.aantal=1;
        ga(k.naar,false,bladduur);
      }
      else if(!los&&!verzameld.length)q('.boekloop').focus({preventScroll:true});
    };
  }
  // De selectie onderaan roteert mee. Houd daarvoor kleine beelden klaar
  // zodat een wissel geen nieuwe decodering van twee archieffoto's vraagt.
  const miniaturen=new Map();
  function miniatuur(foto){
    if(miniaturen.has(foto))return miniaturen.get(foto);
    const img=new Image();
    img.alt='';img.decoding='async';
    img.onload=()=>{
      const c=document.createElement('canvas'),s=Math.min(1,192/Math.max(img.naturalWidth,img.naturalHeight));
      c.width=Math.round(img.naturalWidth*s);c.height=Math.round(img.naturalHeight*s);
      c.setAttribute('aria-hidden','true');
      const ctx=c.getContext('2d');
      if(!ctx)return;
      ctx.imageSmoothingQuality='high';
      ctx.drawImage(img,0,0,c.width,c.height);
      miniaturen.set(foto,c);img.replaceWith(c);
    };
    miniaturen.set(foto,img);img.src=fotoPad(foto);
    return img;
  }
  let naSluiten;
  function opdracht(naam){
    if(los||!el.open||beweging||kaftslag?.dicht)return;
    const blad=nu;
    naSluiten=()=>window.fotoalbum.voerUit?.(naam,blad);
    sluit();
  }
  q('.boekvergelijk').onclick=()=>opdracht('vergelijk');
  q('.boekcamera').onclick=()=>opdracht('camera');
  q('.deelarchief').onclick=()=>ga(nummer(1));
  q('.deeleigen').onclick=()=>{
    const nr=verzameld.findIndex(p=>p.eigen);
    if(nr<0)opdracht('camera');else ga(nummer(nr+1));
  };
  function open(ids,sluit,nieuw,beweeg=true,doel){
    if(!gelezen)return geladen.then(()=>open(ids,sluit,nieuw,beweeg,doel));
    naSluiten=null;
    stopToets();
    const heropen=!los&&kaftslag?.dicht&&!nieuw&&!doel;
    el.classList.remove('afdalen');el.inert=false;
    if(heropen){
      terug=sluit;el.showModal();q('.boekterug').focus({preventScroll:true});
      keerOm(false);return;
    }
    eindig();stopReis();stopKaft();greep=null;laatsteOmslag=-Infinity;
    const oud=verzameld;
    const archief=[...new Set(ids)].map(vind).filter(Boolean);
    verzameld=archief.concat(eigenFotos);
    clearTimeout(opruimen);
    if(oud.length!==verzameld.length||oud.some((p,i)=>p!==verzameld[i]))stopDruk();
    terug=sluit;
    const aantal=verzameld.length;
    q('.boekaantal').textContent=aantal===0?'':aantal===1?'1 foto':aantal+' foto’s';
    const arch=q('.deelarchief'),zelf=q('.deeleigen');
    arch.querySelector('span').textContent=archief.length;
    arch.disabled=!archief.length;
    zelf.querySelector('span').textContent=eigenFotos.length||'+';
    zelf.title=eigenFotos.length?'Naar mijn foto’s':'Maak je eerste foto';
    zelf.hidden=los&&!eigenFotos.length;
    q('.boekdelen').hidden=los&&!aantal;
    leeg.hidden=!!aantal;
    nav.hidden=!aantal;
    el.classList.toggle('meerbladen',!!aantal);
    strook.replaceChildren();q('.boekinhoud div').replaceChildren();
    for(const [index,p] of verzameld.entries()){
      const b=document.createElement('button');
      b.dataset.id=p.id;b.type='button';b.title=p.eigen?p.titel+' · '+p.waarden[0]+' · '+p.uur:p.titel;
      b.setAttribute('aria-label','Blad '+(index+1)+' · '+b.title);
      b.classList.toggle('eerstefoto',index>0&&index===archief.length);
      b.append(miniatuur(p.mini||p.foto));strook.append(b);
      b.onclick=()=>ga(nummer(index+1));
      const regel=document.createElement('button');
      if(!index||index===archief.length){
        const groep=document.createElement('h3');
        groep.textContent=p.eigen?'Eigen foto’s':'Archief';
        q('.boekinhoud div').append(groep);
      }
      const titel=document.createElement('span'),nr=document.createElement('span');
      titel.textContent=p.eigen?p.titel+' · '+p.waarden[0]+' · '+p.uur:p.titel;
      nr.textContent=2*index+1;
      regel.append(titel,document.createElement('i'),nr);
      regel.onclick=b.onclick;q('.boekinhoud div').append(regel);
    }
    if(!los){
      const stijl=getComputedStyle(document.getElementById('ontdek'));
      for(const naam of ['--vezels','--snijrand'])el.style.setProperty(naam,stijl.getPropertyValue(naam));
      el.showModal();
      q('.boekterug').focus({preventScroll:true});
    }
    const id=doel||laatst(),index=verzameld.findIndex(p=>p.id===id);
    meetBoek();zetBlad(nummer(index<0?aantal:index+1));
    if(!beweeg){stopDruk();drukBoek()}
    if(nieuw)land(nieuw);
    if(beweeg)beweegKaft(false);
  }
  function sluit(){
    stopToets();
    if(kaftslag)delete kaftslag.naar;
    if((!los&&!el.open)||kaftslag?.dicht)return;
    if(beweging){
      // Rond een omslag versneld af voordat het voorplat neerkomt.
      beweging.sluiten=true;
      if(greep){
        const vast=!greep.herhaal;greep=null;
        if(vast)loslaten(beweging);
      }
      if(beweging){
        for(const a of beweging.animaties)a.updatePlaybackRate(beweging.herstel&&!beweging.voortgang?-2.6:2.6);
        return;
      }
    }
    const hadFoto=!!reis;
    stopReis();greep=null;
    // Herstel de focus voordat de 3D-lagen verschijnen. Zo hoeft de
    // browser bij sluiten de draaiende band niet twee keer op te maken.
    geefTerug();
    if(kaftslag){
      if(hadFoto)vulBinnen();
      keerOm(true);
    }else beweegKaft(true);
  }
  vorige.onclick=()=>blader(-1);
  volgende.onclick=()=>blader(1);
  inhoudKnop.onclick=()=>ga(0);
  zijKnop.onclick=()=>ga(nummer(bladnr,1-kant));
  afdruk.onclick=()=>vergroot(afdruk.getAttribute('aria-pressed')!=='true');
  q('.boekbron button').onclick=()=>kiesBeeld(hoek,!papier);
  el.querySelectorAll('[data-beeld]').forEach(b=>b.onclick=()=>kiesBeeld(+b.dataset.beeld));
  q('details').ontoggle=()=>{
    leesruimte();
    if(q('details').open&&!blad.hidden){
      const ruimte=q('details').getBoundingClientRect().bottom-tekst.getBoundingClientRect().bottom;
      if(ruimte>0)tekst.scrollBy({top:ruimte+24,behavior:weinig.matches?'instant':'smooth'});
    }
  };
  openBoek.addEventListener('pointerdown',e=>{
    onderdrukKlik=false;
    if(!verzameld.length||kaftslag||!e.isPrimary||e.button!==0||e.target.closest('a,summary,button:not(.boekfoto)'))return;
    const r=openBoek.getBoundingClientRect(),x=e.clientX-r.left;
    const rand=x<36?-1:x>r.width-36?1:0;
    if(e.pointerType==='mouse'&&!rand&&!e.target.closest('.boekmontage'))return;
    greep={x:e.clientX,y:e.clientY,id:e.pointerId,rand,van:nummer(bladnr,kant),d:0,herhaal:!!beweging};
  });
  openBoek.addEventListener('pointermove',e=>{
    if(!greep||greep.id!==e.pointerId)return;
    const dx=greep.x-e.clientX,dy=e.clientY-greep.y;
    if(!greep.d){
      if(Math.abs(dy)>9&&Math.abs(dy)>Math.abs(dx)){greep=null;return}
      if(Math.abs(dx)<9)return;
      const d=Math.sign(dx),naar=greep.van+d;
      if(!greep.herhaal&&(naar<0||naar>maximum())){greep=null;return}
      stopReis();greep.d=d;onderdrukKlik=true;
      openBoek.setPointerCapture(e.pointerId);
      if(!greep.herhaal&&!weinig.matches)voorbereiden(naar);
    }
    greep.afstand=dx*greep.d;
    const b=beweging;
    if(b&&!greep.herhaal){
      b.doel=Math.max(0,Math.min(1,greep.afstand/(b.breed*1.25)));
      if(!b.frame)b.frame=requestAnimationFrame(()=>{
        b.frame=0;buig(b,b.doel);b.doel=null;
      });
    }
  });
  function laatLos(e){
    // Bij aanraken krijgt eerst de foto zelf de vinger. Bij het overnemen
    // door het boek bubbelt het loslaten van die foto ook naar deze handler.
    if(e.type==='lostpointercapture'&&e.target!==openBoek)return;
    if(!greep||greep.id!==e.pointerId)return;
    const g=greep;greep=null;
    const af=e.type==='pointerup';
    if(!g.d){if(af&&g.rand)blader(g.rand);return}
    const door=af&&(g.x-e.clientX)*g.d>Math.min(70,openBoek.clientWidth*.14);
    if(beweging&&!g.herhaal)loslaten(beweging,!door);
    else if(door)blader(g.d);
  }
  for(const naam of ['pointerup','pointercancel','lostpointercapture'])openBoek.addEventListener(naam,laatLos);
  openBoek.addEventListener('click',e=>{
    if(onderdrukKlik&&e.detail){onderdrukKlik=false;e.preventDefault();e.stopImmediatePropagation()}
  },true);
  function onderbreek(){
    stopToets();stopReis();eindig();greep=null;
    const dicht=kaftslag?.dicht;
    stopKaft();
    stopDruk();
    if(los||el.open){meetBoek();verdeel();if(!dicht)drukBoek()}
    if(dicht)afronden();
  }
  addEventListener('resize',onderbreek);
  weinig.addEventListener('change',onderbreek);
  klein.addEventListener('change',()=>{
    if(los||el.open)zetBlad(nummer(bladnr));
  });
  // Meet de afdruk voor het sluiten van de kijker. De schuif en de uitsnede
  // horen bij het vergelijken en reizen niet mee naar het boek.
  function neemOver(kader,foto,bijschrift){
    const r=kader.getBoundingClientRect();
    const marge=Math.round(Math.max(8,Math.min(16,r.width*.024)));
    const voet=bijschrift.getBoundingClientRect().height;
    return {x:r.x-marge,y:r.y-marge,w:r.width+2*marge,h:r.height+marge+voet,
      marge,voet,src:foto.src,datum:bijschrift.querySelector('span').textContent};
  }
  let reis=null;
  function stopReis(){
    if(!reis)return;
    const {animatie,vel,houder}=reis;reis=null;
    animatie.cancel();vel.remove();
    if(houder){houder.style.visibility='';ruimte.classList.remove('plakt')}
  }
  function land(van,knop){
    stopReis();
    const houder=knop?null:q('.boekhouder');
    const doel=houder||knop.querySelector('.albumprent,svg');
    const r=doel.getBoundingClientRect();
    if(!r.width||!van.w)return;
    if(weinig.matches){
      (houder||knop).animate([{opacity:.55},{opacity:1}],{duration:150,easing:gemak});
      return;
    }
    // Bouw een kleine afdruk op de maat van haar bestemming op. Zo
    // worden de letters bij het vergroten geen reusachtige pixels.
    let begin=1;
    if(van.mini&&houder){
      const w=houder.offsetWidth,h=houder.offsetHeight;
      if(w<55||h<55)return;
      begin=Math.min(van.w/w,van.h/h);
      van={...van,x:van.x+(van.w-w)/2,y:van.y+(van.h-h)/2,w,h,marge:12,voet:43};
    }
    const vel=laag(knop?document.getElementById('ontdek'):el,'albumreis');
    vel.setAttribute('aria-hidden','true');
    const afdruk=laag(vel,'reispapier');
    Object.assign(vel.style,{left:van.x+'px',top:van.y+'px',width:van.w+'px',height:van.h+'px'});
    if(van.mini)vel.style.fontSize=Math.max(14,Math.min(23,van.w*.047))+'px';
    afdruk.style.padding=van.marge+'px '+van.marge+'px 0';
    afdruk.style.gridTemplateRows='1fr '+van.voet+'px';
    const plaat=new Image();plaat.src=van.src;plaat.alt='';
    const datum=document.createElement('span');datum.textContent=van.datum;
    afdruk.append(plaat,datum);
    if(houder){houder.style.visibility='hidden';ruimte.classList.add('plakt')}
    const dx=r.x+r.width/2-van.x-van.w/2, dy=r.y+r.height/2-van.y-van.h/2;
    const sx=(houder?.offsetWidth||r.width)/van.w, sy=houder?houder.offsetHeight/van.h:sx;
    const boog=Math.min(Math.hypot(dx,dy)*.15,innerHeight*.11);
    const frames=Array.from({length:25},(_,i)=>{
      const t=i/24,f=Math.sin(t*Math.PI);
      // Naar de knop linksboven krimpt het papier eerst en buigt de baan
      // onder de rechte lijn door. Houd ook de gedraaide hoeken in beeld.
      const draai=(knop?-10:-4)*f-1.7*t;
      const krimp=knop?t+.085*f:t;
      const bx=1+(sx-1)*krimp,by=1+(sy-1)*krimp;
      const sin=Math.abs(Math.sin(draai*Math.PI/180)),cos=Math.cos(draai*Math.PI/180);
      const grens=(pos,half,max)=>Math.max(half+4,Math.min(max-half-4,pos));
      const mx=van.x+van.w/2,my=van.y+van.h/2;
      const x=grens(mx+dx*t,(cos*van.w*bx+sin*van.h*by)/2,innerWidth)-mx;
      const y=grens(my+dy*t+(knop?1:-1)*boog*f,(cos*van.h*by+sin*van.w*bx)/2,innerHeight)-my;
      return {transform:'translate('+x+'px,'+y+'px) rotate('+draai+'deg) scale('+bx+','+by+')',
        opacity:knop?Math.min(1,(1-t)*10):1};
    });
    if(houder){
      // Houd de afdruk even bij de onderhoek van de gesloten band. Daarna
      // kan hij op het vrijkomende blad landen zonder de titel af te dekken.
      const boek=podium.getBoundingClientRect();
      const breed=boek.width/(klein.matches?1:2);
      const schaal=Math.min(breed*.31/van.w,boek.height*.27/van.h);
      const randX=4+schaal*(van.w+.14*van.h)/2;
      const randY=4+schaal*(van.h+.14*van.w)/2;
      const x=Math.min(innerWidth-randX,boek.x+boek.width/2+breed*.34)-van.x-van.w/2;
      const y=Math.min(innerHeight-randY,boek.y+boek.height*.80)-van.y-van.h/2;
      const wachtstand='translate('+x+'px,'+y+'px) rotate(8deg) scale('+schaal+','+schaal+')';
      frames.splice(1,frames.length-2,
        {offset:.275,transform:wachtstand},
        {offset:.445,transform:wachtstand,easing:'cubic-bezier(.43,0,.21,1)'});
      if(van.mini)frames[0].transform='rotate(-5deg) scale('+begin+')';
      frames[0].easing='cubic-bezier(.3,0,.32,1)';
    }
    const animatie=vel.animate(frames,{duration:houder?duurKaft:500,easing:houder?'linear':vloeiend,fill:'both'});
    reis={vel,animatie,houder};
    animatie.onfinish=()=>{
      if(reis?.vel!==vel)return;
      stopReis();
      if(van.nieuw&&houder&&!kaftslag?.dicht){
        // Hetzelfde nummer stond zojuist boven de vergelijking.
        q('.boekregel i').animate([{opacity:0,transform:'rotate(8deg) scale(1.34)'},{opacity:1,transform:'rotate(2deg) scale(.96)',offset:.52},{opacity:1,transform:'rotate(3deg)'}],{duration:290,easing:gemak});
      }
      if(knop)knop.animate([{transform:'scale(.96)'},{transform:'scale(1.09)',backgroundColor:'#ae8859'},{transform:'scale(1)'}],{duration:220,easing:gemak});
    };
  }
  if(!los){
    const warm=()=>{
      const ids=eerder();
      for(const id of ids)miniatuur(vind(id).foto);
      const p=meestRecente();
      if(p&&!el.open&&!kaftslag&&!weinig.matches){
        img.src=fotoPad(p.foto);
        img.decode().catch(()=>{});
      }
    };
    geladen.then(()=>{
      if('requestIdleCallback' in window)requestIdleCallback(warm);else setTimeout(warm,150);
    });
  }
  if(los){
    open(eerder());
    window.addEventListener('keydown',e=>{
      if(!e.altKey&&!e.ctrlKey&&!e.metaKey&&!e.isComposing)bladertoets(e);
    });
    window.addEventListener('storage',async e=>{
      if(e.key===bladwijzer)await leesFotos();
      else if(e.key!==sleutel)return;
      open(eerder(),null,null,false);
    });
    for(const link of [q('.boekterug'),q('.boekloop')])link.onclick=e=>{
      if(e.metaKey||e.ctrlKey||e.shiftKey||e.altKey||e.button)return;
      e.preventDefault();sluit();
    };
    window.addEventListener('pageshow',e=>{if(e.persisted)open(eerder())});
  }else{
    q('.boekterug').onclick=q('.boekloop').onclick=sluit;
    el.oncancel=e=>{e.preventDefault();sluit()};
    window.fotoalbum={open,sluit,blader,bladertoets,eerder,sleutel,neemOver,land,stopReis,
      eigenFotos,geladen,bewaarOpname,onthoud,meestRecente};
  }
})();
