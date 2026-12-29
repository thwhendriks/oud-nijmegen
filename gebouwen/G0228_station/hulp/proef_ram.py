"""Station G0228 • vergelijkingsproef B. Uitvoeren binnen Blender met -- --uit <map>.
De camera's en lichtbronnen worden per paar maar één keer gemaakt.
"""
import argparse
from pathlib import Path
import math
import sys
import tomllib
import time
from types import SimpleNamespace
import bpy
import bmesh
from mathutils import Vector, Matrix
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from bouwlib import interieur_bogen, geo
from bouwlib.beelden import zuilkapiteel as z, ramshoorn as ram

s = bpy.context.scene
d = bpy.data
V = Vector


def steen():
    """Dezelfde matte grijsgele kalksteen voor beide opnamen. Kleur is een schatting."""
    m = d.materials.new('Morley • grijsgeel (proef)')
    if m.node_tree is None:
        m.use_nodes = True
    nt = m.node_tree
    def node(t,x,y):
        a = nt.nodes.new('ShaderNode'+t)
        a.location = (x,y)
        return a
    draad = nt.links.new
    bs = nt.nodes.get('Principled BSDF')
    bs.inputs['Roughness'].default_value=.79
    bs.inputs['IOR'].default_value=1.48
    co = node('TexCoord',-1190,0)
    def ruis(grootte,hoogte,detalleer=3.):
        q = node('TexNoise',-955,hoogte)
        q.inputs['Scale'].default_value=grootte
        q.inputs['Detail'].default_value=detalleer
        q.inputs['Roughness'].default_value=.68
        draad(co.outputs['Object'],q.inputs[0])
        return q.outputs['Fac']
    groot, fijn, put = ruis(14,480),ruis(475,145),ruis(245,-200,2)
    def meng(a,b,knop=0.35):
        q = node('MixRGB',a.node.location[0]+230,a.node.location[1])
        q.inputs[0].default_value=knop
        draad(a,q.inputs[1]); draad(b,q.inputs[2])
        return q.outputs[0]
    ramp = node('ValToRGB',-480,465)
    ramp.color_ramp.elements[0].position=.25
    ramp.color_ramp.elements[0].color=(.289,.224,.151,1.)
    ramp.color_ramp.elements[1].position=.76
    ramp.color_ramp.elements[1].color=(.597,.525,.407,1.)
    draad(meng(groot,fijn,.50),ramp.inputs[0])
    draad(ramp.outputs[0],bs.inputs['Base Color'])
    pit = node('ValToRGB',-715,-200)
    pit.color_ramp.elements[0].position=.246
    pit.color_ramp.elements[1].position=.376
    draad(put,pit.inputs[0])
    bump = node('Bump',-275,-20)
    bump.inputs['Strength'].default_value=.49
    bump.inputs['Distance'].default_value=.00069
    draad(meng(fijn,pit.outputs[0],.37),bump.inputs['Height'])
    draad(bump.outputs[0],bs.inputs['Normal'])
    return m


def object_steen(naam, pv, m, collectie, las=False):
    me = d.meshes.new(naam)
    me.from_pydata(pv[0],[],pv[1])
    me.update()
    if las:
        bm=bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.00005)
        bm.to_mesh(me)
        bm.free()
    me.shade_smooth()
    me.set_sharp_from_angle(angle=math.radians(50))
    ob=d.objects.new(naam,me)
    me.materials.append(m)
    collectie.objects.link(ob)
    return ob


def zuil(m,col):
    b = geo.Bouwer().kies('zuil')
    gegevens = tomllib.loads((ROOT/'interieur.toml').read_text())
    p = SimpleNamespace(z=-gegevens['peilen']['kapiteel_m'],data=gegevens)
    interieur_bogen.hoofdzuil(b,p,0.,0.)
    v, f = [], []
    for _,q in b.v:
        f.append(list(range(len(v),len(v)+len(q))))
        v.extend(q)
    return object_steen('Schacht, halsring en dekplaat • HUA 959-3210',(v,f),m,col,True)


def start(metal):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    global s
    s=bpy.context.scene
    s.render.engine='CYCLES'
    if metal:
        pref = bpy.context.preferences.addons['cycles'].preferences
        pref.compute_device_type='METAL'
        apparaten = pref.get_devices_for_type('METAL')
        for apparaat in apparaten:
            apparaat.use = apparaat.type=='METAL'
        if any(a.use for a in apparaten):
            s.cycles.device='GPU'
            print('Metal aan',flush=True)
    s.cycles.max_bounces=5
    s.cycles.diffuse_bounces=3
    s.cycles.glossy_bounces=2
    s.cycles.use_denoising=True
    s.cycles.use_adaptive_sampling=True
    s.cycles.adaptive_threshold=.016
    s.cycles.seed=256
    s.render.resolution_percentage=100
    s.render.image_settings.file_format='PNG'
    s.render.image_settings.color_mode='RGB'
    s.render.use_persistent_data=True
    s.view_settings.view_transform='AgX'
    s.view_settings.look='AgX - Medium High Contrast'
    s.world=d.worlds.new('Stationshal • invallend licht')
    if s.world.node_tree is None:
        s.world.use_nodes=True
    w=s.world.node_tree
    mix=w.nodes.new('ShaderNodeMixShader')
    ray=w.nodes.new('ShaderNodeLightPath')
    achtergrond=w.nodes.new('ShaderNodeBackground')
    achtergrond.inputs[0].default_value=(.032,.039,.045,1)
    w.links.new(ray.outputs[0],mix.inputs[0])
    w.links.new(w.nodes.get('Background').outputs[0],mix.inputs[1])
    w.links.new(achtergrond.outputs[0],mix.inputs[2])
    w.links.new(mix.outputs[0],w.nodes.get('World Output').inputs[0])


# Invallend licht op de steen, geen weer op de steen zelf. Hemelsterkte, hoofdkleur, hoofdlicht,
# venstermaat, venstervermogen, warm tegenlicht en reflectie van de vloer.
LICHT={
 'bewolkt':(.16,(.87,.93,1.),(-2.2,-1.98,.65),1.93,193,48,13),
 'zon':(.165,(1.,.844,.63),(-2.2,-2.2,1.18),.104,298,80,23),
 'strijklicht':(.125,(1.,.91,.73),(2.42,-.57,.14),.32,227,35,10),
 'regen':(.107,(.63,.795,1.),(-1.3,-2.0,.90),2.9,120,56,11),
 'avond':(.055,(1.,.58,.266),(1.95,-.94,-.95),.39,58,27,4)
}
def licht(naam,col,stand=None):
    z0,kleur,plek,maat,watt,rand,voet=LICHT[naam]
    s.world.node_tree.nodes.get('Background').inputs[0].default_value=(*[v*z0 for v in (.87,.92,1)],1)
    if stand is None:
        for o in list(col.objects):
            d.objects.remove(o,do_unlink=True)
    else:
        s.world.node_tree.nodes.get('Background').inputs[0].keyframe_insert('default_value', frame=stand)
    def bron(titel,plaats,sterkte,kleur,maat,h):
        ob=col.objects.get(titel) if stand is not None else None
        if not ob:
            ob=d.objects.new(titel,d.lights.new(titel,'AREA'))
            col.objects.link(ob)
        lamp=ob.data
        lamp.shape='RECTANGLE'
        lamp.size=maat
        lamp.size_y=h
        lamp.color=kleur
        lamp.energy=sterkte
        ob.location=plaats
        ob.rotation_euler=(V((0,-.34,-.32))-ob.location).to_track_quat('-Z','Y').to_euler()
        if stand is not None:
            for prop in ('location','rotation_euler'):
                ob.keyframe_insert(prop,frame=stand)
            for prop in ('energy','size','size_y','color'):
                lamp.keyframe_insert(prop,frame=stand)
    bron('Hallicht',plek,watt,kleur,maat,maat*1.12)
    teken=-1 if plek[0]>0 else 1
    bron('Zijraam',(1.72*teken,.04,.32),rand,(.63,.78,1.) if naam=='avond' else (.96,.93,.87),.64,1.7)
    bron('Vloerreflectie',(-.34,-1.4,-1.68),voet,(1.,.831,.63),1.85,1.6)


# Belichting per paar vast, de archiefcamera's hebben hun eigen afdrukverschuiving.
FOTOS={
 'F65730':((14.089,2.3223,2.228),156.656,-.06,41.506,.02173,.13391,3307,2563,1.,(2740,686,210,240)),
 'F65731':((15.393,6.157,2.662),172.471,-.596,24.632,-.001-31/3252,.24084,3252,2604,1.0393,(2160,1520,176,200))
}
STAND={
 'front':((.004,-2.38,-.50),(0,-.33,-.329),.723),
 'driekwart':((1.06,-2.12,-.666),(.04,-.30,-.332),.687),
 'profiel':((1.80,-1.09,-.685),(.138,-.294,-.34),.602),
 'onder':((-.74,-1.65,-1.73),(-.035,-.32,-.32),.715),
 'geheel':((1.93,-3.49,-1.55),(0,-.065,-.54),1.36),
 'detail':((.514,-1.24,-.43),(.042,-.365,-.36),.342)
}


def camera(naam,breed,col):
    cam=d.cameras.new(naam)
    cam.sensor_fit='HORIZONTAL'
    cam.sensor_width=36.
    cam.clip_start=.01
    cam.clip_end=150.
    ob=d.objects.new(naam,cam)
    col.objects.link(ob)
    s.camera=ob
    s.render.pixel_aspect_x=1.
    s.render.pixel_aspect_y=1.
    if naam in FOTOS:
        pos,yaw,roll,lens,sx,sy,w,h,rek,(x0,y0,m,n)=FOTOS[naam]
        ob.location=V(pos)-V((5.125,10.602,5.26))
        a,r=map(math.radians,(yaw,roll))
        voor=V((math.cos(a),math.sin(a),0))
        rechts=V((math.sin(a),-math.cos(a),0))
        op=V((0,0,1))
        ob.rotation_euler=Matrix((rechts*math.cos(r)+op*math.sin(r),op*math.cos(r)-rechts*math.sin(r),-voor)).transposed().to_euler()
        cam.lens=lens*w/m
        cam.shift_x=(x0+m/2-w/2+sx*w)/m
        cam.shift_y=(h/2-y0-n/2+sy*w*rek)/(m*rek)
        s.render.pixel_aspect_x=rek
        hoog=round(breed*n/m)
    else:
        pos,midden,veld = STAND[naam]
        ob.location=pos
        ob.rotation_euler=(V(midden)-V(pos)).to_track_quat('-Z','Y').to_euler()
        cam.lens=36*(V(midden)-V(pos)).length/veld
        hoog=round(breed*(1.0 if naam=='geheel' else .846))
    s.render.resolution_x=breed
    s.render.resolution_y=hoog
    return ob


def collectie(naam):
    c=d.collections.new(naam)
    s.collection.children.link(c)
    return c


def model(naam):
    if naam == 'main':
        return z.steen(2,'blad')
    if naam == 'proef':
        return ram.steen()
    if naam == 'gelijk':
        return ram.steen(vergelijk=True)
    if naam == 'licht':
        return ram.steen(1)
    raise ValueError(f'Onbekend kapiteel {naam}')


def standen(versies,lampen):
    """Eén tijdlijn met vaste combinaties, zonder scripts of losstaande stuurprogramma's in het bestand."""
    for ob in list(lampen.objects):
        d.objects.remove(ob,do_unlink=True)
    s.frame_start=1
    s.frame_end=len(LICHT)*len(versies)
    s.render.fps=1
    uitleg=d.texts.new('LEESMIJ')
    uitleg.write('G0228 • Nijmegen • noordelijke zuil aan de perronkant\n\n')
    uitleg.write('Kies het beeldnummer op de tijdlijn. F12 toont de volledige belichting.\n')
    uitleg.write('De volgende kolommen zijn van links naar rechts '+', '.join(versies)+'.\n\n')
    for i,weer in enumerate(LICHT):
        begin=i*len(versies)+1
        s.timeline_markers.new(weer,frame=begin)
        uitleg.write(f'{weer:16s}'+''.join(f'{begin+j:6d}' for j in range(len(versies)))+'\n')
        for j,k in enumerate(versies):
            beeld=begin+j
            licht(weer,lampen,stand=beeld)
            for naam,ob in versies.items():
                ob.hide_render=ob.hide_viewport=(naam!=k)
                ob.keyframe_insert('hide_render',frame=beeld)
                ob.keyframe_insert('hide_viewport',frame=beeld)
    s.frame_set(list(versies).index('proef')+1 if 'proef' in versies else 1)
    uitleg.write('\nSelecteer een van de camera’s bij 01 • Standpunten en maak deze actief met Ctrl + numpad 0.\n')
    uitleg.write('Voor de twee archiefcamera’s hoort de beeldmaat uit hulp/proef_ram.py bij de foto.\n')
    uitleg.write('De vier modellen verschillen alleen in het kapiteel. Schacht en plaat worden gedeeld.\n')


def hoofd():
    ap=argparse.ArgumentParser()
    ap.add_argument('--uit',type=Path,required=True)
    ap.add_argument('--maat',type=int,default=760)
    ap.add_argument('--samples',type=int,default=12)
    ap.add_argument('--stand',default='driekwart,front')
    ap.add_argument('--licht',default='bewolkt')
    ap.add_argument('--versies',default='main,proef')
    ap.add_argument('--metal',action='store_true')
    ap.add_argument('--save',action='store_true')
    ap.add_argument('--sla-over',action='store_true')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    start(args.metal)
    for p in ['beelden','modellen','metingen']:(args.uit/p).mkdir(parents=True,exist_ok=True)
    s.cycles.samples=args.samples
    m=steen()
    context=collectie('00 • Stationshal')
    kol=collectie('01 • Standpunten')
    lampen=collectie('02 • Licht')
    zuil(m,context)
    versies={}
    for naam in args.versies.split(','):
        vorm=model(naam)
        ob=object_steen('B • '+naam,vorm,m,collectie('Kapiteel • '+naam),naam=='main')
        versies[naam]=ob
        print(naam,len(ob.data.loop_triangles),'driehoeken',flush=True)
    def toon(naam):
        for k,ob in versies.items():
            ob.hide_render=ob.hide_viewport=(naam!=k)
    for stand in filter(None,args.stand.split(',')):
        camera(stand,args.maat,kol)
        for weer in args.licht.split(','):
            licht(weer,lampen)
            for naam in versies:
                toon(naam)
                pad=args.uit/'beelden'/f'{stand}-{weer}-{naam}.png'
                if args.sla_over and pad.exists():continue
                s.render.filepath=str(pad)
                t=time.time()
                bpy.ops.render.render(write_still=True)
                print('KLAAR',pad.name,round(time.time()-t,2),flush=True)
    if args.save:
        for stand in (*STAND,*FOTOS):
            if stand not in kol.objects:
                camera(stand,1280,kol)
        s.camera=kol.objects['driekwart']
        s.render.resolution_x,s.render.resolution_y=1280,1083
        s.render.pixel_aspect_x=s.render.pixel_aspect_y=1.
        standen(versies,lampen)
        s.cycles.samples=64
        s.render.use_persistent_data=False
        s.render.filepath='//Proef-B.png'
        s.cycles.device='CPU'
        for scherm in d.screens:
            for a in scherm.areas:
                if a.type=='VIEW_3D':
                    a.spaces.active.region_3d.view_perspective='CAMERA'
                    a.spaces.active.overlay.show_overlays=False
                    a.spaces.active.shading.show_cavity=True
                    a.spaces.active.shading.cavity_type='BOTH'
                    a.spaces.active.shading.show_object_outline=False
        bpy.context.preferences.filepaths.save_version=0
        bpy.ops.wm.save_as_mainfile(filepath=str(args.uit/'modellen'/'Ramshoorns.blend'),compress=True)


if __name__=='__main__':hoofd()
