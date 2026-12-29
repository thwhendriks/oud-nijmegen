"""Toets en exporteer de vier kapitelen uit Ramshoorns.blend, zonder het bestand te overschrijven.
Uitvoeren in Blender na hulp/proef_ram.py --versies main,proef,gelijk,licht --save.
"""
import json
from pathlib import Path
import struct
import sys
import bpy
import bmesh
import numpy as np
from mathutils.bvhtree import BVHTree

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT))
from bouwlib.beelden import zuilkapiteel as z


def meet(me):
    """Topologie, buitenmaten van enkele herkenbare delen en hun projectie op F65730."""
    bm = bmesh.new()
    bm.from_mesh(me)
    r = dict(punten=len(me.vertices), driehoeken=len(me.loop_triangles),
             randfouten=sum(not e.is_manifold or not e.is_contiguous for e in bm.edges),
             losse_punten=sum(not v.link_faces for v in bm.verts),
             inhoud_liter=round(1000*bm.calc_volume(signed=True),2))
    bm.free()
    p = np.empty((len(me.vertices),3),dtype='f')
    me.vertices.foreach_get('co',p.reshape(-1))
    assert np.isfinite(p).all()
    # Naar het lokale stelsel in meters, g richting de middenboog.
    a,g,h = p.T*[ [1],[-1],[1] ]
    hoorn = (g>.338)&(h<-.212)&(h>-.338)
    kin = (abs(a)<.028)&(g>.294)&(h<-.449)&(h>-.505)
    neus = (abs(a)<.031)&(h<-.346)&(h>-.375)
    r['hoornbreedte_mm'] = round(np.ptp(a[hoorn])*1000,1)
    r['neus_uit_as_mm'] = round(g[neus].max()*1000,1)
    r['kin_onder_dekplaat_mm'] = round(-h[kin].min()*1000,1)
    # Omtrekpunten, meetbaar zonder de huid of de belichting op kleur te drempelen.
    x,y = z.FOTO.plek(np.column_stack([a,g,h]))
    u,v = z.FOTO.hart[0]+x*z.FOTO.maat, z.FOTO.hart[1]-y*z.FOTO.maat
    r['F65730_px'] = dict(neus_links=round(u[neus].min(),1),kin_onder=round(v[kin].max(),1),
                          hoorn_links=round(u[hoorn].min(),1),hoorn_rechts=round(u[hoorn].max(),1))
    return r


def afstand(punten,doel):
    """Afstand van vertices op het proefdier tot het dichtstbijzijnde driehoekje, in mm."""
    boom = BVHTree.FromPolygons([v.co for v in doel.vertices],
                                 [t.vertices[:] for t in doel.loop_triangles], all_triangles=True)
    d = [boom.find_nearest(v.co)[3]*1000 for v in punten.vertices
         if abs(v.co.x)<.33 and v.co.y<-.265 and -.5<v.co.z<-.123]
    return dict(aantal=len(d), mediaan=round(float(np.median(d)),3),
                p95=round(float(np.percentile(d,95)),3), grootste=round(max(d),3))


def schrijf(ob,pad,steen):
    for o in bpy.context.scene.objects:
        o.select_set(False)
    # Export zonder de keuzetoetsen op de tijdlijn, alleen in deze tijdelijke scène.
    ob.animation_data_clear()
    ob.hide_viewport=False
    ob.hide_render=False
    bpy.context.view_layer.update()
    ob.select_set(True)
    bpy.context.view_layer.objects.active=ob
    ob.data.materials[0]=steen
    bpy.ops.export_scene.gltf(filepath=str(pad),export_format='GLB',use_selection=True,
                              export_texcoords=False,export_normals=True,export_yup=True,
                              export_materials='EXPORT',export_animations=False)
    with pad.open('rb') as f:
        kop = f.read(20)
        assert kop[:4]==b'glTF'
        doc = json.loads(f.read(struct.unpack_from('<I',kop,12)[0]))
    assert len(doc['meshes'])==1
    aantal = sum(doc['accessors'][p['indices']]['count'] for p in doc['meshes'][0]['primitives'])
    assert aantal==3*len(ob.data.loop_triangles)
    return pad.stat().st_size, aantal//3


def toets():
    uit = Path(bpy.data.filepath).parent
    namen = ('main','proef','gelijk','licht')
    modellen = {k:bpy.data.objects['B • '+k] for k in namen}
    steen = bpy.data.materials.new('Matte kalksteen')
    steen.diffuse_color=(.443,.374,.279,1.)
    steen.roughness=.79
    rapport = {}
    for k,ob in modellen.items():
        r = meet(ob.data)
        if k in ('gelijk','licht'):
            r['afstand_van_proef_mm'] = afstand(modellen['proef'].data,ob.data)
        r['bytes'],r['driehoeken_glb'] = schrijf(ob,uit/(k+'.glb'),steen)
        print(k,r,flush=True)
        rapport[k] = r
    kolom = next(o for o in bpy.context.scene.objects if o.name.startswith('Schacht,'))
    schrijf(kolom,uit/'zuil.glb',steen)
    (uit.parent/'metingen'/'model.json').write_text(json.dumps(rapport,indent=2,ensure_ascii=False)+'\n')
    assert abs(rapport['gelijk']['driehoeken']/rapport['main']['driehoeken']-1)<.001
    for k in ('proef','gelijk','licht'):
        r=rapport[k]
        assert r['randfouten']==0 and r['losse_punten']==0 and r['inhoud_liter']>0
        assert 600<r['hoornbreedte_mm']<660 and 400<r['neus_uit_as_mm']<435
        assert 475<r['kin_onder_dekplaat_mm']<504


def inbouw():
    """Controleer de echte bouwfunctie met en zonder proef en met de twee lichte instellingen."""
    from bouw import lees_gebouw
    from bouwlib import interieur, interieur_detail, render
    from mathutils import Vector
    p = interieur.Plan(lees_gebouw())
    moet = Vector((p.assen[1],p.na,p.kapiteel))
    assert p.data['zuilkapiteel']['ramshoorn_middenboog']
    from bouwlib import three_uitvoer
    for mode in ('vol','uit','kijker','licht','web','web_uit'):
        render.leeg_scene()
        bpy.data.materials.new('klei')
        binnen = {}
        aan = mode not in ('uit','web_uit')
        p.data['zuilkapiteel']['ramshoorn_middenboog'] = aan
        interieur_detail.beeldhouwwerk(binnen,p,True,licht=mode.startswith('web'),rijk=mode!='licht')
        kapitelen = [o for k,o in binnen.items() if k.startswith('kapiteel_')]
        assert len(kapitelen)==8
        op_plek = [o for o in kapitelen if (o.location-moet).length<.000001]
        assert len(op_plek)==1
        ob = op_plek[0]
        if aan:
            assert ob.name=='kapiteel_blad_ram'
            assert sum(o.data==ob.data for o in kapitelen)==1
            r = meet(ob.data)
            assert r['randfouten']==0
            assert abs(r['driehoeken']-dict(vol=244542,kijker=244542,licht=26292,web=26292)[mode])<20
            if mode in ('kijker','licht'):
                # Toets ook de tweede bewerking in de echte webexport, na de wereldtransformatie.
                bpy.context.view_layer.update()
                cfg = three_uitvoer.lees_instellingen(str(ROOT))
                groepen = three_uitvoer.verdeel({}, {ob.name:ob}, cfg, {})
                gr, = groepen.values()
                assert gr['ornament']=='ramshoorn' and gr['soort']=='vc'
                assert gr['standpunt']['naam']=='Ramshoorns'
                if mode=='licht':
                    deel, _, _ = three_uitvoer.inklap_licht([gr], cfg['licht_versie'])
                    assert gr['naam'] not in deel
                me = gr['ob'].data
                assert len(me.loop_triangles)==r['driehoeken']
                bm = bmesh.new()
                bm.from_mesh(me)
                assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
                bm.free()
        elif mode=='uit':
            assert ob.name=='kapiteel_blad'
        else:
            assert sum(o.data==ob.data for o in kapitelen)==4
        print(mode,len(kapitelen),'kapitelen, op doelpositie',ob.name,r['driehoeken'] if aan else len(ob.data.loop_triangles),flush=True)


if __name__=='__main__':
    if '--inbouw' in sys.argv:
        inbouw()
    else:
        toets()
