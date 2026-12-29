"""#319. Eén kapiteel, twee korte kanten en twee uitsneden uit één opname.

Start via ornamenten/maak.py. Lokaal is +X de voorkant, +Y rechts in het
vooraanzicht en de bovenkant van de dekplaat z = 0. De scan blijft buiten Blender.
"""
import argparse
from pathlib import Path
import sys
import time
import tomllib

import bpy
import numpy as np
from mathutils import Matrix, Vector

HIER = Path(__file__).resolve().parent
ROOT = HIER.parent
sys.path[:0] = [str(HIER), str(ROOT)]
import proef_ram as werk
from bouw import lees_gebouw
from bouwlib import geo, interieur, interieur_gaanderij as rij
from bouwlib.beelden import gaanderijkapiteel as kap

KAART = tomllib.loads((ROOT / "ornamenten/gaanderijkapiteel.toml").read_text())
# F65733 toont licht van rechts, met een donkere linkerwang en diepe schaduw
# onder de bovenlip. Minder terugkaatsing van links dan bij de lage ramshoorns.
# Gebruik dezelfde bewolkte opstelling in beide foto-uitsneden en alle paren.
werk.LICHT = {**werk.LICHT, "bewolkt": (.062, (.87, .93, 1.), (-2.45, -1.20, .95), 1.85, 167, 5, 6)}
FOTOS = {"F65733": KAART["bronnen"]["F65733"], "tweede": KAART["tweede"]}
# Oog, doel, breedte in meters. Groot en klein krijgen dezelfde afbeeldingsmaat.
STAND = {
    "schuin": ((1.38, .44, -.72), (.177, 0, -.19), .55),
    "front": ((1.65, 0, -.30), (.19, 0, -.19), .53),
    "spiegel": ((-1.65, 0, -.30), (-.19, 0, -.19), .53),
    "klein": ((1.65, 0, -.30), (.19, 0, -.1275), .53),
    "keerzijde": ((-1.38, -.44, -.72), (-.177, 0, -.19), .55),
    "wang": ((.93, -.34, -.28), (.218, -.056, -.123), .239),
    "profiel": ((.23, -1.60, -.33), (.024, 0, -.19), .68),
}


def model(naam):
    if naam not in ("main", "proef", "gelijk", "licht"):
        raise ValueError(naam)
    return kap.kapiteel(1 if naam == "licht" else 2, nieuw=naam != "main", vergelijk=naam == "gelijk")


def zuil(p, materiaal, klein):
    """Echte zuilvoet en schacht, met het dragende blok boven de plaat."""
    g = p.data["gaanderij"]
    b = geo.Bouwer().kies("zuil")
    if klein:
        v = g["vakken"]
        laag, *voet = v["zuiltje_voet_m"]
        onder, boven = v["kapiteel_m"]
        lijst = p.data["bogen"]["lijst_m"][0]  # KN4 staat op de lage lijst
        rij.zuilvoet(b, "steen", 0, 0, lijst-boven, v["zuiltje_m"], voet, onder+.02-lijst, laag)
        laag, voeg, half = v["aanzet_m"]
        def vlak(x, y, z):
            return [(s*x, t*y, z) for s, t in ((-1,-1), (1,-1), (1,1), (-1,1))]
        b.hex("steen", vlak(.15, half, 0), vlak(v["muur_m"]/2+.004, half+.02, voeg-laag))
    else:
        dek, begin = g["perron"]["boog_m"][:2]
        rij.zuiltje(b, 0, 0, g["rand_m"][0]-dek, 0, g["zuiltje_m"], g["zuiltje_voet_m"], g["kapiteel_hoog_m"])
        x, y = g["blok_half_m"], g["muur_m"]/2
        b.doos("steen", -x, -y, 0, x, y, begin-dek)
    punten, vlakken = [], []
    for _, vlak in b.v:
        vlakken.append(list(range(len(punten), len(punten)+len(vlak))))
        punten.extend(vlak)
    return werk.object_steen("Schacht en aanzet", (punten, vlakken), materiaal, werk.collectie("Onderbouw"), True)


def fotostand(foto, uitsnede):
    """Ontbind de stralen van FOTO zelf, inclusief helling, rol, afdrukrek en verschuiving."""
    x, y, breed, hoog, _ = uitsnede
    midden, dx, dy = foto.kijk[[1, 0, 2]].T  # (a,g,h) naar (X,Y,Z)
    f = 1 / np.linalg.norm(dx)
    rek = np.linalg.norm(dx) / np.linalg.norm(dy)
    rechts, op = dx*f, -dy*f*rek
    assen = np.stack((rechts, op, np.cross(rechts, op)))
    u, v = foto.hart
    sx = (x + breed/2 - u + f * (midden @ rechts)) / breed
    sy = (v - y - hoog/2 + f*rek * (midden @ op)) / (breed*rek)
    return foto.oog[[1, 0, 2]], assen, 36*f/breed, sx, sy, rek


def camera(naam, breed, kolom, plaatsen):
    cam = bpy.data.cameras.new(naam)
    ob = bpy.data.objects.new(naam, cam)
    kolom.objects.link(ob)
    sc = bpy.context.scene
    sc.camera = ob
    cam.sensor_fit, cam.sensor_width, cam.clip_start = "HORIZONTAL", 36, .005
    sc.render.pixel_aspect_x = sc.render.pixel_aspect_y = 1
    if naam in FOTOS:
        kader = FOTOS[naam]["uitsnede"]
        oog, assen, lens, sx, sy, rek = fotostand(kap.FOTO, kader)
        # Beweeg de camera met de inverse plaatsing. De twee opnamen delen het
        # wereldstandpunt van FOTO, ook de correctie van 3,5 mm bij de dekplaat.
        lokaal = plaatsen["pen2" if naam == "F65733" else "pen3"].inverted() @ plaatsen["pen2"]
        ob.location = lokaal @ Vector(oog)
        ob.rotation_euler = (lokaal.to_3x3() @ Matrix(assen.tolist()).transposed()).to_euler()
        cam.lens, cam.shift_x, cam.shift_y = lens, sx, sy
        sc.render.pixel_aspect_x = rek
        hoog = round(breed * kader[3] / kader[2])
    else:
        oog, doel, veld = STAND[naam]
        ob.location = oog
        richting = Vector(doel)-Vector(oog)
        ob.rotation_euler = richting.to_track_quat("-Z", "Y").to_euler()
        cam.lens = 36 * richting.length / veld
        hoog = round(.90 * breed)
    sc.render.resolution_x, sc.render.resolution_y = breed, hoog
    return ob


def licht(weer, lampen, keer=False, offset=(0, 0, 0), beeld=None, spiegel=False):
    """De vijf opstellingen van de ram, gedraaid naar de korte kant. Venster rechts."""
    werk.licht(weer, lampen, stand=beeld)
    teken = -1 if keer else 1
    doel = Vector((teken*.20, 0, -.15))
    for ob in lampen.objects:
        x, y, z = ob.location
        plek = Vector((-teken*y, -x if spiegel else -teken*x, z))
        ob.location = plek + Vector(offset)
        ob.rotation_euler = (doel-plek).to_track_quat("-Z", "Y").to_euler()
        if beeld is not None:
            ob.keyframe_insert("location", frame=beeld)
            ob.keyframe_insert("rotation_euler", frame=beeld)


def tijdlijn(sc, lampen, versies, toon):
    """Het lokale dossier noemt de vier beelden per lichtstand. Bewaar ook die combinaties."""
    sc.frame_start, sc.frame_end = 1, len(werk.LICHT)*len(versies)
    sc.render.fps = 1
    for i, weer in enumerate(werk.LICHT):
        begin = 1+i*len(versies)
        sc.timeline_markers.new(weer, frame=begin)
        for j, k in enumerate(versies):
            licht(weer, lampen, beeld=begin+j)
            toon(k)
            for ob in versies.values():
                ob.keyframe_insert("hide_render", frame=begin+j)
                ob.keyframe_insert("hide_viewport", frame=begin+j)
    sc.frame_set(1+list(versies).index("proef"))


def hoofd():
    ap = argparse.ArgumentParser()
    ap.add_argument("--uit", type=Path, required=True)
    ap.add_argument("--maat", type=int, default=960)
    ap.add_argument("--samples", type=int, default=32)
    ap.add_argument("--stand", default="schuin")
    ap.add_argument("--versies", default="main,proef")
    ap.add_argument("--licht", default="bewolkt")
    ap.add_argument("--metal", action="store_true")
    ap.add_argument("--save", action="store_true")
    args = ap.parse_args(sys.argv[sys.argv.index("--")+1:])
    begin = time.monotonic()
    werk.start(args.metal)
    sc = bpy.context.scene
    sc.cycles.samples = args.samples
    for sub in ("metingen", "modellen", "beelden"):
        (args.uit/sub).mkdir(parents=True, exist_ok=True)
    p = interieur.Plan(lees_gebouw())
    plaatsen = dict(rij.kapiteelplaatsen(p))
    materiaal = werk.steen()
    kolom, lampen = werk.collectie("Standpunten"), werk.collectie("Licht")
    standen = list(filter(None, args.stand.split(",")))
    context = {klein: zuil(p, materiaal, klein) for klein in sorted({s == "klein" for s in standen} | {False})}
    versies = {k: werk.object_steen("Kop "+k, model(k), materiaal, werk.collectie(k), True)
               for k in args.versies.split(",")}
    print("Bouw in seconden", round(time.monotonic()-begin, 2), flush=True)

    def toon(k, klein=False):
        for maat, ob in context.items():
            ob.hide_render = ob.hide_viewport = maat != klein
        for naam, ob in versies.items():
            ob.hide_render = ob.hide_viewport = naam != k
            ob.scale = plaatsen["kn4"].to_scale() if klein else (1, 1, 1)

    for stand in standen:
        camera(stand, args.maat, kolom, plaatsen)
        for weer in args.licht.split(","):
            licht(weer, lampen, stand in ("keerzijde", "tweede", "spiegel"), spiegel=stand == "spiegel")
            for k in versies:
                toon(k, stand == "klein")
                pad = args.uit/"beelden"/f"{stand}-{weer}-{k}.png"
                sc.render.filepath = str(pad)
                t = time.monotonic()
                bpy.ops.render.render(write_still=True)
                print("KLAAR", pad.name, round(time.monotonic()-t, 2), flush=True)
    if args.save:
        tijdlijn(sc, lampen, versies, toon)
        for stand in ("front", "keerzijde", "wang", "profiel", "schuin"):
            camera(stand, args.maat, kolom, plaatsen)
        sc.render.use_persistent_data = False
        sc.render.filepath = "//Gaanderijkapiteel.png"
        sc.cycles.samples = 64
        bpy.context.preferences.filepaths.save_version = 0
        bpy.ops.wm.save_as_mainfile(filepath=str(args.uit/"modellen"/KAART["blend"]), compress=True)


if __name__ == "__main__":
    hoofd()
