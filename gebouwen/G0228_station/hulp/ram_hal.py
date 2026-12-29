"""Lichtproef op ooghoogte in het station, met de echte boog, schacht, gewelven en stationstexturen.
De hal is hier beperkt tot het zichtbare gedeelte rond de arcaden. Het licht is een proefopstelling.
"""
from pathlib import Path
import argparse
import sys
import bpy
from mathutils import Vector

HIER = Path(__file__).resolve().parent
sys.path[:0] = [str(HIER), str(HIER.parent)]
import proef_ram as proef
from bouw import lees_gebouw
from bouwlib import station, interieur, interieur_gaanderij, interieur_bogen, interieur_gewelf, interieur_materialen, interieur_detail, geo, materialen, render


def hal():
    g = lees_gebouw()
    p = interieur.Plan(g)
    materialen.maak_alle(g.get("kleuren"),g.get("schil"),p.luifel,vloer=p.z)
    interieur_materialen.maak(p)
    b = geo.Bouwer()
    schil = geo.Bouwer(detail=1)
    station.bouw_station(schil,g)
    interieur.dozen(b,schil,p)
    del schil
    interieur_gewelf.gewelf(b,p)
    interieur_bogen.arcaden(b,p)
    interieur_gaanderij.gaanderijen(b,p)
    binnen = render.maak_objecten(b,{k:p.data[k]["betrouwbaarheid"] for k in b.delen})
    interieur_detail.werk_af(binnen,b)
    # De lichtproef vergelijkt één kop, onafhankelijk van de uitrol in het station.
    p.data["zuilkapiteel"]["ramshoorn_alle"] = False
    interieur_detail.beeldhouwwerk(binnen,p,False)
    proefstuk = binnen['kapiteel_blad_ram']
    ander = interieur_detail.afdruk('kapiteel_main',proef.model('main'),'B',False)
    ander.matrix_world = proefstuk.matrix_world
    assert p.data["zuilkapiteel"]["ramshoorn_middenboog"]
    assert len(proefstuk.data.loop_triangles)>len(ander.data.loop_triangles)
    assert (proefstuk.location-Vector((p.assen[1],p.na,p.kapiteel))).length<.000001
    return {'proef':proefstuk,'main':ander},proefstuk.location.copy()


def hoofd():
    ap=argparse.ArgumentParser()
    ap.add_argument('--uit',type=Path,required=True)
    ap.add_argument('--maat',type=int,default=1100)
    ap.add_argument('--samples',type=int,default=24)
    ap.add_argument('--metaal',action='store_true')
    ap.add_argument('--snel',action='store_true')
    args=ap.parse_args(sys.argv[sys.argv.index('--')+1:])
    proef.start(args.metaal)
    s = bpy.context.scene
    s.cycles.samples=args.samples
    s.cycles.max_bounces=4
    objecten,offset=hal()
    # Oog 1,67 m boven de vloer van de middenbeuk. 3,35 m voor de zuil en 2,52 m uit de as.
    proef.STAND['hal']=((-2.52,-3.35,-2.95),(-.008,-.15,-.383),1.73)
    oog=proef.camera('hal',args.maat,proef.collectie('Standpunt'))
    oog.location+=offset
    lampen=proef.collectie('Licht')
    # Laat het bestaande glaspatroon mee dimmen met het daglicht in de hal.
    glas=bpy.data.materials['matglas'].node_tree
    ingang=next(n for n in glas.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength']
    dimmer=glas.nodes.new('ShaderNodeMath')
    dimmer.operation='MULTIPLY'
    glas.links.new(ingang.links[0].from_socket,dimmer.inputs[0])
    glas.links.new(dimmer.outputs[0],ingang)
    helderheid=dict(bewolkt=1.,zon=1.38,strijklicht=.86,regen=.47,avond=.025)
    for weer in (['bewolkt'] if args.snel else proef.LICHT):
        dimmer.inputs[1].default_value=helderheid[weer]
        proef.licht(weer,lampen)
        for o in lampen.objects:
            o.location+=offset
        for naam in (['proef'] if args.snel else objecten):
            for k,ob in objecten.items():
                ob.hide_render=naam!=k
            s.render.filepath=str(args.uit/'beelden'/f'hal-{weer}-{naam}.png')
            bpy.ops.render.render(write_still=True)


if __name__=='__main__':
    hoofd()
