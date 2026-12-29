"""Ooghoogte 1,67 m boven de vloer van de hal. De camera kijkt schuin naar de +X-kop."""
import argparse
from pathlib import Path
import sys
import time

import bpy
from mathutils import Vector

sys.path.insert(0, str(Path(__file__).resolve().parent))
import proef_gaanderijkapiteel as proef
from bouwlib import geo, interieur, interieur_bogen, interieur_detail, interieur_gaanderij
from bouwlib import interieur_gewelf, interieur_materialen, materialen, render, station


def hal():
    g = proef.lees_gebouw()
    p = interieur.Plan(g)
    materialen.maak_alle(g.get("kleuren"), g.get("schil"), p.luifel, vloer=p.z)
    interieur_materialen.maak(p)
    b = geo.Bouwer()
    schil = geo.Bouwer(detail=1)
    station.bouw_station(schil, g)
    interieur.dozen(b, schil, p)
    del schil
    interieur_gewelf.gewelf(b, p)
    interieur_bogen.arcaden(b, p)
    interieur_gaanderij.gaanderijen(b, p)
    binnen = render.maak_objecten(b, {k: p.data[k]["betrouwbaarheid"] for k in b.delen})
    interieur_detail.werk_af(binnen, b)
    # Houd hekken, rozen en alle andere kapitelen vast, ook bij een latere uitrol.
    p.data["gaanderij"]["dierenkop"] = "proef"
    interieur_gaanderij.afdrukken(binnen, p, False, False)
    nieuw, = [o for o in binnen.values() if o.get("ornament_plek") == "pen2"]
    oud = interieur_detail.afdruk("kapiteel_oud", proef.model("main"), "B", False)
    oud.matrix_world = nieuw.matrix_world.copy()
    assert (nieuw.location - Vector((11.82, 13.7776, 9.78))).length < .00001
    return p, {"main": oud, "proef": nieuw}


def hoofd():
    ap = argparse.ArgumentParser()
    ap.add_argument("--uit", type=Path, required=True)
    ap.add_argument("--maat", type=int, default=1100)
    ap.add_argument("--samples", type=int, default=26)
    ap.add_argument("--metaal", action="store_true")
    ap.add_argument("--snel", action="store_true")
    args = ap.parse_args(sys.argv[sys.argv.index("--")+1:])
    begin = time.monotonic()
    proef.werk.start(args.metaal)
    sc = bpy.context.scene
    sc.cycles.samples, sc.cycles.max_bounces = args.samples, 4
    p, versies = hal()
    print("Bouw hal in seconden", round(time.monotonic()-begin, 2), flush=True)
    stand = proef.KAART["station"]["aanzichten"]["pen2-hal"]
    assert abs(stand["pos"][2]-p.z-1.67) < .00001
    proef.STAND["hal"] = (stand["pos"], stand["doel"], 1.65)
    proef.camera("hal", args.maat, proef.werk.collectie("Ooghoogte"), {})
    lampen = proef.werk.collectie("Invallend licht")
    # Het gedessineerde glas dimt mee, identiek aan de ramshoornproef.
    glas = bpy.data.materials["matglas"].node_tree
    ingang = next(n for n in glas.nodes if n.type == "BSDF_PRINCIPLED").inputs["Emission Strength"]
    dimmer = glas.nodes.new("ShaderNodeMath")
    dimmer.operation = "MULTIPLY"
    glas.links.new(ingang.links[0].from_socket, dimmer.inputs[0])
    glas.links.new(dimmer.outputs[0], ingang)
    helder = dict(bewolkt=1., zon=1.38, strijklicht=.86, regen=.47, avond=.025)
    for weer in (["bewolkt"] if args.snel else proef.werk.LICHT):
        dimmer.inputs[1].default_value = helder[weer]
        proef.licht(weer, lampen, offset=versies["proef"].location)
        for naam in versies:
            for k, ob in versies.items():
                ob.hide_render = naam != k
            pad = args.uit/"beelden"/f"hal-{weer}-{naam}.png"
            sc.render.filepath = str(pad)
            t = time.monotonic()
            bpy.ops.render.render(write_still=True)
            print("KLAAR", pad.name, round(time.monotonic()-t, 2), flush=True)


if __name__ == "__main__":
    hoofd()
