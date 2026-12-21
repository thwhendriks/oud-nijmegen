"""Aanzichten van een gebouwmodel op schaal, om naast de bouwtekeningen te leggen.

Maakt orthografische Workbench-renders (grijs, met contouren) op een vast aantal pixels per meter.
De aanzichten staan in een TOML-bestand in de gebouwmap. Een render duurt seconden.

Gebruik:
    scripts/blender.sh --background MODEL.blend --python scripts/aanzichten.py -- gebouwen/<map>/aanzichten.toml UITMAP

Een aanzicht in aanzichten.toml:
    [[aanzicht]]
    naam = "voorgevel"
    camera = [-1, -300, 15]      # plaats van de camera in modelcoördinaten (m)
    kijkt = "+y"                 # +x, -x, +y, -y of -z (van boven)
    maat_m = [118, 30]           # breedte en hoogte van het beeld in meters
    px_per_m = 25
    verberg = ["plein"]          # objecten die niet meedoen
    knip = 0.1                   # alles dichter bij de camera dan dit valt weg; klein = snede op de camera
    toelichting = "vergelijk HUA 959-3205 (1:100)"

Schrijft per aanzicht een PNG en een aanzichten.json met pixels per meter en toelichting.
"""
import json
import math
import os
import sys
import tomllib

import bpy

# camerarotatie (graden) per kijkrichting; een Blender-camera kijkt langs zijn eigen -z
RICHTING = {"+x": (90, 0, -90), "-x": (90, 0, 90), "+y": (90, 0, 0), "-y": (90, 0, 180), "-z": (0, 0, 0)}


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    with open(argv[0], "rb") as f:
        cfg = tomllib.load(f)
    uit = os.path.abspath(argv[1])
    os.makedirs(uit, exist_ok=True)

    sc = bpy.context.scene
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.view_settings.view_transform = "Standard"      # wit blijft wit
    sh = sc.display.shading
    sh.light = "STUDIO"
    sh.color_type = "SINGLE"
    sh.single_color = (0.92, 0.92, 0.92)
    sh.show_cavity = True
    sh.cavity_type = "BOTH"
    sh.show_object_outline = True
    sh.object_outline_color = (0, 0, 0)
    sh.show_shadows = False
    sc.display.render_aa = "8"
    if sc.world is None:
        sc.world = bpy.data.worlds.new("aanzicht")
    sc.world.color = (1, 1, 1)
    sc.render.film_transparent = False
    sc.render.resolution_percentage = 100
    sc.render.image_settings.file_format = "PNG"

    cam_d = bpy.data.cameras.new("aanzicht")
    cam_d.type = "ORTHO"
    cam = bpy.data.objects.new("aanzicht", cam_d)
    sc.collection.objects.link(cam)
    sc.camera = cam
    meshes = [o for o in sc.objects if o.type == "MESH"]

    meta = {}
    for a in cfg["aanzicht"]:
        breed, hoog = a["maat_m"]
        ppm = a["px_per_m"]
        verberg = set(a.get("verberg", []))
        for o in meshes:
            o.hide_render = o.name in verberg or o.name.split(".")[0] in verberg
        cam.location = a["camera"]
        cam.rotation_euler = [math.radians(g) for g in RICHTING[a["kijkt"]]]
        cam_d.ortho_scale = max(breed, hoog)
        cam_d.clip_start = a.get("knip", 0.1)
        cam_d.clip_end = 2000
        sc.render.resolution_x = round(breed * ppm)
        sc.render.resolution_y = round(hoog * ppm)
        sc.render.filepath = os.path.join(uit, a["naam"] + ".png")
        bpy.ops.render.render(write_still=True)
        meta[a["naam"]] = {"px_per_m": ppm, "maat_m": [breed, hoog], "camera": a["camera"],
                           "kijkt": a["kijkt"], "toelichting": a.get("toelichting", "")}
        print(f"AANZICHT {a['naam']}: {sc.render.resolution_x} x {sc.render.resolution_y} px, {ppm} px/m")
    with open(os.path.join(uit, "aanzichten.json"), "w") as f:
        json.dump(meta, f, indent=1, ensure_ascii=False)


main()
