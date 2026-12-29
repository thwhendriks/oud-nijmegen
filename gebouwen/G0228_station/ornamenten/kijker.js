// Kleine WebGL-kijker voor de eigen Blender-export. Coördinaten in meters, Y omhoog.
function maakKijker(canvas){
 const beeld=data.kaart.weergave;
 const basis=beeld.breedte_geheel/1.47;
 const centrum=beeld.geheel.map((x,i)=>x+[0,.10,.07][i]*basis);
 const gl=canvas.getContext('webgl2',{alpha:false, antialias:true});
 if(!gl)throw Error('WebGL 2 is hier niet beschikbaar. De renders en de GLB-bestanden blijven beschikbaar.');
 const vert=`#version 300 es
 layout(location=0) in vec3 plaats;
 layout(location=1) in vec3 normaal;
 layout(location=2) in float occlusie;
 uniform mat3 stand, zon;
 uniform float hoogte, breedte, afstand;
 uniform vec3 midden;
 out vec3 punt, n, schaduw;
 out float ao;
 vec4 lichtPunt(vec3 p){
   vec3 q=((p-vec3(${centrum.map(x=>x.toFixed(7)).join(",")}))/${basis.toFixed(7)})*zon;
   return vec4(q.xy/.89,-q.z/1.72,1.);
 }
 void main(){
   punt=plaats;
   n=normaal;
   ao=occlusie;
   vec3 p=(plaats-midden)*stand;
   float z=afstand-p.z;
   gl_Position=vec4(2.*afstand*p.xy/vec2(breedte,hoogte),1.004*z-.06012,z);
   schaduw=lichtPunt(plaats).xyz*.5+.5;
 }`;
 const frag=`#version 300 es
 precision highp float;
 precision highp sampler2DShadow;
 in vec3 punt,n,schaduw;
 in float ao;
 uniform mat3 zon;
 uniform vec3 oog, hoofd, hemel, terug;
 uniform sampler2DShadow kaart;
 out vec4 kleur;
 float pit(vec3 p){
   p=fract(p*vec3(.1031,.1030,.0973));
   p+=dot(p,p.yxz+33.33);
   return fract((p.x+p.y)*p.z);
 }
 float ruis(vec3 p){
   vec3 i=floor(p),f=fract(p); f=f*f*(3.-2.*f);
   vec2 w=vec2(0,1);
   return mix(mix(mix(pit(i),pit(i+w.yxx),f.x),mix(pit(i+w.xyx),pit(i+w.yyx),f.x),f.y),
              mix(mix(pit(i+w.xxy),pit(i+w.yxy),f.x),mix(pit(i+w.xyy),pit(i+w.yyy),f.x),f.y),f.z);
 }
 float licht(float inval){
   if(min(schaduw.x,schaduw.y)<.003 || max(schaduw.x,schaduw.y)>.997)return 1.;
   float t=0.;
   float a=schaduw.z-.00029-.00077*(1.-inval);
   for(int i=-1;i<=1;i++)for(int j=-1;j<=1;j++)
     t+=texture(kaart,vec3(schaduw.xy+vec2(float(i),float(j))*.00056,a));
   return t/9.;
 }
 void main(){
   vec3 V=normalize(oog-punt);
   vec3 N=normalize(n);
   if(dot(N,V)<0.)N=-N;
   vec3 L=zon[2], R=normalize(vec3(-L.x,.31,-.5));
   float d=max(dot(N,L),0.);
   float l=licht(d);
   float hol=.045+.955*pow(clamp(ao,0.,1.),1.33);
   float g=ruis(punt*410.);
   float korrel=(ruis(punt*21.)-.5)*.11+(g-.50)*.136;
   vec3 grond=vec3(.443,.374,.279)*(1.+korrel);
   vec3 diff=hemel*hol*(.90+.23*N.y)+hoofd*d*(.052+.948*l)*(.29+.71*hol);
   diff+=terug*max(dot(N,R),0.)*hol;
   vec3 uit=grond*diff+hoofd*l*(.017*pow(max(dot(normalize(L+V),N),0.),10.));
   uit=1.-exp(-uit*1.24);
   kleur=vec4(pow(uit,vec3(.4545)),1.);
 }`;
 function shader(soort,bron){
   const s=gl.createShader(soort);
   gl.shaderSource(s,bron); gl.compileShader(s);
   if(!gl.getShaderParameter(s,gl.COMPILE_STATUS))throw Error(gl.getShaderInfoLog(s));
   return s
 }
 function programma(v,f){
   const p=gl.createProgram();
   gl.attachShader(p,shader(gl.VERTEX_SHADER,v)); gl.attachShader(p,shader(gl.FRAGMENT_SHADER,f)); gl.linkProgram(p);
   if(!gl.getProgramParameter(p,gl.LINK_STATUS))throw Error(gl.getProgramInfoLog(p));
   return p
 }
 const stof=programma(vert,frag);
 const diep=programma(vert.slice(0,vert.indexOf('void main()'))+'void main(){gl_Position=lichtPunt(plaats);}', '#version 300 es\nprecision highp float;void main(){}');
 const richting=(h,v)=>[Math.cos(h),0,-Math.sin(h), -Math.sin(h)*Math.sin(v),Math.cos(v),-Math.cos(h)*Math.sin(v), Math.sin(h)*Math.cos(v),Math.sin(v),Math.cos(h)*Math.cos(v)];
 const reeks={
   bewolkt:[-.86,.38,[1.09,1.18,1.32],[.80,.82,.87],[.40,.39,.33]],
   zon:[-.86,.49,[1.98,1.62,1.17],[.57,.60,.69],[.51,.40,.32]],
   strijklicht:[1.46,.17,[1.94,1.75,1.48],[.42,.43,.48],[.35,.33,.32]],
   regen:[-.67,.51,[.54,.70,.97],[.48,.57,.70],[.37,.35,.32]],
   avond:[1.23,-.33,[1.16,.65,.29],[.19,.15,.13],[.20,.26,.34]]
 };
 const kaart=gl.createTexture(), buffer=gl.createFramebuffer();
 const groot=2048;
 gl.bindTexture(gl.TEXTURE_2D,kaart);
 gl.texImage2D(gl.TEXTURE_2D,0,gl.DEPTH_COMPONENT24,groot,groot,0,gl.DEPTH_COMPONENT,gl.UNSIGNED_INT,null);
 for(const [a,b] of [[gl.TEXTURE_COMPARE_MODE,gl.COMPARE_REF_TO_TEXTURE],[gl.TEXTURE_COMPARE_FUNC,gl.LEQUAL],[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE],[gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_2D,a,b);
 gl.bindFramebuffer(gl.FRAMEBUFFER,buffer); gl.framebufferTexture2D(gl.FRAMEBUFFER,gl.DEPTH_ATTACHMENT,gl.TEXTURE_2D,kaart,0);
 gl.drawBuffers([gl.NONE]); gl.readBuffer(gl.NONE);
 if(gl.checkFramebufferStatus(gl.FRAMEBUFFER)!==gl.FRAMEBUFFER_COMPLETE)throw Error('Kan de schaduwkaart niet aanmaken.');
 gl.bindFramebuffer(gl.FRAMEBUFFER,null);
 gl.enable(gl.DEPTH_TEST);
 const vormen={};
 function vorm(k){
   if(vormen[k])return vormen[k];
   const b=data.m[k], dv=new DataView(b.buffer), n=dv.getUint32(12,true);
   const doc=JSON.parse(new TextDecoder().decode(b.subarray(20,20+n)));
   const deel=doc.meshes[0].primitives[0];
   function lees(i){
     const a=doc.accessors[i], v=doc.bufferViews[a.bufferView];
     const off=28+n+(v.byteOffset||0)+(a.byteOffset||0);
     return {bytes:b.subarray(off,off+v.byteLength),type:a.componentType,count:a.count}
   }
   function kopie(soort,bytes){
     gl.bindBuffer(soort,gl.createBuffer()); gl.bufferData(soort,bytes,gl.STATIC_DRAW)
   }
   const vao=gl.createVertexArray(); gl.bindVertexArray(vao);
   for(const [i,a] of [deel.attributes.POSITION,deel.attributes.NORMAL].entries()){
     kopie(gl.ARRAY_BUFFER,lees(a).bytes); gl.enableVertexAttribArray(i);
     gl.vertexAttribPointer(i,3,gl.FLOAT,false,0,0)
   }
   kopie(gl.ARRAY_BUFFER,data.ao[k]);gl.enableVertexAttribArray(2);gl.vertexAttribPointer(2,1,gl.UNSIGNED_BYTE,true,0,0);
   const ix=lees(deel.indices);
   kopie(gl.ELEMENT_ARRAY_BUFFER,ix.bytes);
   gl.bindVertexArray(null);
   return vormen[k]=()=>{gl.bindVertexArray(vao);gl.drawElements(gl.TRIANGLES,ix.count,ix.type,0)}
 }
 let az=beeld.hoek, el=beeld.helling, zoom=1, geheel=false, gestempeld='', bezig=false;
 const loc=(p,k)=>gl.getUniformLocation(p,k);
 function toon(k,weer,hoek=az){
   const stuk=vorm(k), schacht=vorm(data.kaart.context);
   const [u,v,hoofdlucht,hemel,terug]=reeks[weer];
   const zon=richting(u,v);
   if(gestempeld!==k+weer){
     gl.bindTexture(gl.TEXTURE_2D,null);gl.bindFramebuffer(gl.FRAMEBUFFER,buffer);
     gl.viewport(0,0,groot,groot);gl.clear(gl.DEPTH_BUFFER_BIT);
     gl.useProgram(diep);gl.uniformMatrix3fv(loc(diep,'zon'),false,zon);
     stuk(); schacht(); gl.bindFramebuffer(gl.FRAMEBUFFER,null);gl.bindTexture(gl.TEXTURE_2D,kaart);
     gestempeld=k+weer
   }
   const w=canvas.width, h=canvas.height;
   gl.viewport(0,0,w,h); gl.clearColor(.115,.143,.15,1);gl.clear(gl.COLOR_BUFFER_BIT|gl.DEPTH_BUFFER_BIT);
   gl.useProgram(stof);
   const stand=richting(hoek,el), afstand=(geheel?3:2.2)*basis;
   const breed=(geheel?beeld.breedte_geheel*Math.max(1,1.034*w/h):beeld.breedte*Math.max(1,.886*w/h))/zoom;
   const midden=geheel?beeld.geheel:beeld.detail;
   gl.uniformMatrix3fv(loc(stof,'stand'),false,stand);gl.uniformMatrix3fv(loc(stof,'zon'),false,zon);
   gl.uniform1f(loc(stof,'breedte'),breed);gl.uniform1f(loc(stof,'hoogte'),breed*h/w);gl.uniform1f(loc(stof,'afstand'),afstand);
   gl.uniform3fv(loc(stof,'midden'),midden);gl.uniform3fv(loc(stof,'oog'),midden.map((a,j)=>a+stand[6+j]*afstand));
   gl.uniform3fv(loc(stof,'hoofd'),hoofdlucht);gl.uniform3fv(loc(stof,'hemel'),hemel);gl.uniform3fv(loc(stof,'terug'),terug);
   gl.uniform1i(loc(stof,'kaart'),0);
   stuk(); schacht()
 }
 function teken(){
   if(bezig||canvas.clientWidth<1)return;
   const fac=Math.min(devicePixelRatio||1,2);
   const w=Math.round(fac*canvas.clientWidth),h=Math.round(fac*canvas.clientHeight);
   if(canvas.width!==w||canvas.height!==h){canvas.width=w;canvas.height=h}
   toon($('model').value,$('lamp').value);
   $('toon3').textContent=naam[$('model').value]+'  ·  '+getal(aantal($('model').value))+' driehoeken'
 }
 function terug(){az=beeld.hoek;el=beeld.helling;zoom=1;geheel=false;teken()}
 function afstand(f){zoom=Math.max(.56,Math.min(3.5,zoom*f));teken()}
 function draai(dx,dy){az-=dx*.008;el=Math.max(-1.27,Math.min(.92,el+dy*.008));teken()}
 const p=new Map();
 function span(){const [a,b]=[...p.values()];return Math.hypot(a[0]-b[0],a[1]-b[1])}
 canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);p.set(e.pointerId,[e.clientX,e.clientY])};
 canvas.onpointermove=e=>{
   const oud=p.get(e.pointerId);
   if(!oud)return;
   const s=p.size===2?span():0;
   p.set(e.pointerId,[e.clientX,e.clientY]);
   if(s)afstand(span()/s);else draai(e.clientX-oud[0],e.clientY-oud[1])
 };
 canvas.onlostpointercapture=canvas.onpointerup=canvas.onpointercancel=e=>p.delete(e.pointerId);
 canvas.onwheel=e=>{e.preventDefault();afstand(Math.exp(-e.deltaY*.0018))};
 canvas.ondblclick=terug;
 canvas.onkeydown=e=>{
   const mv={ArrowLeft:[-10,0],ArrowRight:[10,0],ArrowUp:[0,-10],ArrowDown:[0,10]}[e.key];
   if(mv){e.preventDefault();draai(...mv)}
 };
 $('reset').onclick=terug;$('heel').onclick=()=>{geheel=true;zoom=1;el=-.28;az=.48;teken()};
 $('plus').onclick=()=>afstand(1.24);$('min').onclick=()=>afstand(1/1.24);
 $('model').addEventListener('change',teken); $('lamp').addEventListener('change',teken);
 new ResizeObserver(teken).observe(canvas);

 const tik=()=>new Promise(r=>requestAnimationFrame(r));
 $('meet').onclick=async()=>{
   if(bezig)return;
   bezig=true; $('meet').disabled=true;
   const vorige=[el,zoom,geheel]; el=-.17;zoom=1;geheel=false;
   const tekst=$('tijden'), versies=['main','proef','gelijk','licht'];
   const t=versies.map(()=>[]), pixel=new Uint8Array(4);
   try {
     canvas.width=960;canvas.height=720;
     const klaar=()=>gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);
     for(const k of versies){toon(k,'bewolkt',.34);klaar()}
     for(let r=0;r<4;r++){
       tekst.textContent='Bezig met meetronde '+(r+1)+' van 4…';
       for(let j=0;j<4;j++){
         const id=(r+j)%4,k=versies[id];
         await tik();
         toon(k,'bewolkt',.33);klaar();
         for(let i=0;i<8;i++){
            const start=performance.now();toon(k,'bewolkt',.33+i*.04);klaar();t[id].push(performance.now()-start)
         }
       }
     }
     if(gl.isContextLost()||gl.getError()!==gl.NO_ERROR)throw Error('WebGL-fout tijdens de test');
     tekst.textContent=versies.map((k,j)=>{
       const q=t[j].sort((a,b)=>a-b);
       return naam[k]+' '+((q[15]+q[16])/2).toLocaleString('nl-NL',{minimumFractionDigits:2,maximumFractionDigits:2})+' ms'
     }).join('   ·   ');
   } catch(e){tekst.textContent=e.message}
   finally{[el,zoom,geheel]=vorige;bezig=false;$('meet').disabled=false;teken()}
 };
 return teken
}
