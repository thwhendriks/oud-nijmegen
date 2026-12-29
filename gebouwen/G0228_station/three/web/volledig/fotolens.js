/* Scherptediepte voor de stationskijker. De motor is alleen de bron.
   Gebruik na motor.teken() met een eigen canvas op dezelfde GPU.
   Laat uitsparing weg om het hele beeld door de lens te zien. */
export class Fotolens {
  static async maak(motor, canvas) {
    const {device} = motor;
    const module = device.createShaderModule({label:'Fotolens · diafragma', code:Fotolens.shader});
    const pijplijn = await device.createRenderPipelineAsync({
      label:'Fotolens · scherptediepte', layout:'auto',
      vertex:{module, entryPoint:'vs'},
      fragment:{module, entryPoint:'fs', targets:[{format:'rgba16float'}]}
    });
    return new Fotolens(motor,canvas,pijplijn);
  }

  constructor(motor,canvas,pijplijn) {
    this.motor=motor;
    this.canvas=canvas;
    this.pijplijn=pijplijn;
    this.context=canvas.getContext('webgpu');
    if(!this.context)throw new Error('Geen uitvoer voor de fotolens');
  }

  // Dunne lens. Diameter van de intreepupil = f/N in mm. De straal
  // van de verstrooiingscirkel voor een punt op afstand z is in pixels
  // lensPx * factor * |1 - focusMeter / z|. Op het scherpstelvlak dus nul.
  static factor(brandpuntMm,focusMeter,fGetal) {
    const verschil=1000*focusMeter-brandpuntMm;
    if(!(verschil>0 && fGetal>0 && brandpuntMm>0 && Number.isFinite(verschil+brandpuntMm+fGetal)))
      throw new RangeError('Controleer brandpunt, scherpstelafstand en diafragma.');
    return brandpuntMm / (2*fGetal*verschil);
  }

  // Geen nieuwe kleurconversie. Het bestaande eindprogramma van de kijker
  // zet het opgetelde licht om met dezelfde lokale belichting en AgX-kromme.
  verbind() {
    const m=this.motor, d=m.device, [w,h]=m.uit;
    if(this.bron===m.diepte && this.canvas.width===w && this.canvas.height===h)return;
    this.los();
    this.canvas.width=w;
    this.canvas.height=h;
    this.context.configure({device:d,format:m.schermFormaat,alphaMode:'opaque'});
    this.lens=d.createBuffer({label:'Fotolens · instellingen',size:32,usage:GPUBufferUsage.UNIFORM|GPUBufferUsage.COPY_DST});
    this.hdr=d.createTexture({label:'Fotolens · licht',size:[w,h],format:'rgba16float',
      usage:GPUTextureUsage.RENDER_ATTACHMENT|GPUTextureUsage.TEXTURE_BINDING});
    this.licht=this.hdr.createView();
    const diepte=m.diepte.createView();
    const groep=(programma,bronnen)=>d.createBindGroup({layout:programma.getBindGroupLayout(0),
      entries:bronnen.map((resource,binding)=>({binding,resource}))});
    this.invoer=m.stapel.map(t=>groep(this.pijplijn,[{buffer:m.stapelBuf},{buffer:this.lens},t.createView(),diepte,m.lin]));
    this.uitvoer=groep(m.eindP,[{buffer:m.eindBuf},this.licht,m.gids[2].createView(),m.lin,diepte,m.vakken.createView()]);
    this.bron=m.diepte;
  }

  // uitsparing is [links,boven,rechts,onder] in genormaliseerde beeldcoördinaten.
  teken({brandpuntMm,focusMeter,fGetal,maxMonsters=96,uitsparing=[0,0,0,0]}) {
    const factor=Fotolens.factor(brandpuntMm,focusMeter,fGetal);
    this.verbind();
    const m=this.motor,d=m.device;
    d.queue.writeBuffer(this.lens,0,Float32Array.of(factor,focusMeter,maxMonsters,0,...uitsparing));
    const enc=d.createCommandEncoder({label:'Fotolens'});
    const teken=(view,pijplijn,groep)=>{
      const pass=enc.beginRenderPass({colorAttachments:[{view,loadOp:'clear',storeOp:'store',clearValue:[0,0,0,1]}]});
      pass.setPipeline(pijplijn);pass.setBindGroup(0,groep);pass.draw(3);pass.end();
    };
    teken(this.licht,this.pijplijn,this.invoer[m.tel]);
    teken(this.context.getCurrentTexture().createView(),m.eindP,this.uitvoer);
    d.queue.submit([enc.finish()]);
  }

  los() {
    if(this.hdr)this.context.unconfigure();
    this.lens?.destroy();this.hdr?.destroy();
    this.hdr=this.lens=this.invoer=this.uitvoer=this.bron=this.licht=null;
  }

  static shader=/* wgsl */`
  // Eerste 12 vec4's van de bestaande stapelbuffer. lens.w is het
  // nabijvlak in meters. maatIn en schuif volgen de renderresolutie.
  struct Beeld {
    vorig:mat4x4f, maatIn:vec2f, maatUit:vec2f, schuif:vec2f, texIn:vec2f,
    rest:array<vec4f,5>, lens:vec4f
  };
  struct Lens { factor:f32, focus:f32, monsters:f32, ruimte:f32, gat:vec4f };
  @group(0) @binding(0) var<uniform> b:Beeld;
  @group(0) @binding(1) var<uniform> l:Lens;
  @group(0) @binding(2) var licht:texture_2d<f32>;
  @group(0) @binding(3) var diepte:texture_depth_2d;
  @group(0) @binding(4) var lineair:sampler;

  @vertex fn vs(@builtin(vertex_index) nr:u32) -> @builtin(position) vec4f {
    return vec4f(select(-1.0,3.0,nr==1u),select(-1.0,3.0,nr==2u),0,1);
  }
  fn cirkel(p:vec2f, ver:f32) -> f32 {
    let ij=vec2i(p*b.maatIn/b.maatUit + b.schuif);
    let z=textureLoad(diepte,clamp(ij,vec2i(0),vec2i(b.maatIn)-1),0);
    // De kijker bewaart omgekeerde diepte. Een nul staat voor oneindig.
    return ver*(1.0 - l.focus*z/b.lens.w);
  }
  @fragment fn fs(@builtin(position) pos:vec4f) -> @location(0) vec4f {
    let p=pos.xy;
    let uv=p/b.maatUit;
    let midden=textureLoad(licht,vec2i(p),0);
    if(all(uv>=l.gat.xy) && all(uv<l.gat.zw)){return midden;}
    let ver=l.factor*b.lens.z*b.maatUit.y/b.maatIn.y;
    let hier=cirkel(p,ver);
    let straal=min(abs(hier),min(b.maatUit.x,b.maatUit.y)*0.10);
    if(straal<0.5){return midden;}

    // Gelijkmatig verdeelde punten over een rond diafragma. Meng het
    // lineaire licht vóór de kleurkromme, zodat felle ruiten doorstralen.
    // Een vaste draaiing per pixel voorkomt ringen en flikkering.
    let draai=6.2831853*fract(52.9829189*fract(dot(p,vec2f(0.06711056,0.00583715))));
    var richting=vec2f(cos(draai),sin(draai));
    let stap=mat2x2f(-0.73736888,0.67549029,-0.67549029,-0.73736888);
    let n=clamp(ceil(straal*4.0),12.0,clamp(l.monsters,12.0,96.0));
    var som=midden.rgb;
    var gewicht=1.0;
    for(var i=1.0;i<n;i+=1.0) {
      let r=straal*sqrt((i+0.5)/n);
      let q=p+r*richting;
      let buur=cirkel(q,ver);
      // Alleen een buur waarvan de lichtschijf tot dit punt reikt
      // mag bijdragen. Houd scherpe voorwerpen uit de achtergrond.
      let dekking=smoothstep(r-0.8,r+0.8,abs(buur));
      let w=dekking*min(1.0,(straal*straal+1.0)/(buur*buur+1.0));
      som+=textureSampleLevel(licht,lineair,q/b.maatUit,0.0).rgb*w;
      gewicht+=w;
      richting=stap*richting;
    }
    return vec4f(mix(midden.rgb,som/gewicht,smoothstep(0.5,1.7,straal)),midden.a);
  }`;
}
