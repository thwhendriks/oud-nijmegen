"""De fotoreeks: opnamen zoals een fotograaf ze zou maken, met een echte lens.

Elke foto in gebouw.toml ([[foto]]) heeft een standpunt, een punt waarop de camera richt, een
brandpuntsafstand en een diafragma. Een lange lens met een wijd open diafragma dichtbij een onderwerp
geeft een kleine scherptediepte: het onderwerp scherp, de rest zacht, lichtpunten als schijfjes.
Een groothoek met een klein diafragma houdt alles scherp. De padvolger rekent dat uit zoals een lens
het doet; er wordt niets achteraf vervaagd.

Buitenopnamen worden eerst gemaakt, met de donkere spiegelende ruiten van de renders. Daarna wordt het
glas doorlatend en krijgt de hal haar licht van zon en hemel door de ruiten, zoals in het webmodel:
de binnenopnamen hebben geen hulplampen.

Gebruik:  scripts/blender.sh --background --python gebouwen/G0228_station/bouw.py -- --fotos
          ... -- --fotos plas,kapiteel --breedte 640 --samples 32 --uit /een/proefmap
"""
import math
import os

import bpy
from mathutils import Vector

from . import render


def _camera(scene, f, breed):
    pos, doel = Vector(f["positie_m"]), Vector(f["doel_m"])
    r = doel - pos
    sp = dict(naam="foto_" + f["naam"], positie_m=tuple(pos), brandpunt_mm=f["brandpunt_mm"], beeld_px=f.get("beeld_px", (16, 9)),
              kijk_graden=(math.degrees(math.atan2(r.y, r.x)), math.degrees(math.asin(max(-1.0, min(1.0, r.z / r.length)))), f.get("rol_graden", 0.0)),
              verschuiving=f.get("verschuiving", (0, 0)))
    ob = render.camera(scene, sp, breed)
    cam = ob.data
    cam.clip_start = 0.05
    cam.dof.use_dof = True
    # scherpstellen op het doel, of op een eigen afstand als het onderwerp ervoor of erachter ligt
    cam.dof.focus_distance = f.get("scherp_m", r.length)
    cam.dof.aperture_fstop = f.get("diafragma", 5.6)
    cam.dof.aperture_blades = int(f.get("lamellen", 0))        # 0 = ronde opening
    return ob


def maak(scene, g, opties, voor_binnen=None):
    """Rendert de foto's uit gebouw.toml. voor_binnen: wordt één keer aangeroepen vóór de eerste binnenopname."""
    reeks = g.get("fotoreeks", {})
    fotos = g.get("foto", [])
    keuze = None if opties.fotos in (None, "alle") else set(opties.fotos.split(","))
    fotos = [f for f in fotos if keuze is None or f["naam"] in keuze]
    breed = opties.breedte or reeks.get("breedte_px", 1920)
    c = scene.cycles
    c.samples = opties.samples or reeks.get("samples", 256)
    c.use_adaptive_sampling = True
    c.adaptive_threshold = reeks.get("ruisdrempel", 0.015)
    c.adaptive_min_samples = 32
    c.use_denoising = True
    licht = g.get("licht", {})
    nb = g.get("nabewerking", {})
    binnen_klaar = False
    # eerst buiten (donker glas), dan binnen (doorlatend glas): het glas kan maar één kant op wisselen
    for f in sorted(fotos, key=lambda f_: bool(f_.get("binnen"))):
        if f.get("binnen") and not binnen_klaar:
            if voor_binnen:
                voor_binnen()
            binnen_klaar = True
        ob = _camera(scene, f, breed)
        scene.view_settings.exposure = f.get("belichting", reeks.get("belichting_binnen", 4.0) if f.get("binnen") else licht.get("belichting", 0.0))
        pad = os.path.join(opties.uit, f"foto_{f['naam']}.png")
        render.render(scene, pad)
        render.nabewerk(pad, reeks.get("vignet", nb.get("vignet", 0.25)), reeks.get("korrel", 0.006))
        cam = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.cameras.remove(cam)
    print(f"FOTOS: {len(fotos)} opnamen in {opties.uit}", flush=True)
