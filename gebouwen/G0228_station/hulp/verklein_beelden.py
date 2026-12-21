"""Brengt de grote PNG-beelden in voorbeeld/ terug tot een palet van 240 kleuren.

Gebruik:  scripts/blender.sh --background --python gebouwen/G0228_station/hulp/verklein_beelden.py

De vergelijkingsrenders en de betrouwbaarheidskaart zijn als gewone PNG ruim 3 MB per stuk; samen met
de modellen komt voorbeeld/ dan boven de 40 MB. Met een palet blijft er per beeld minder dan 1 MB over
en is het verschil op een scherm nauwelijks te zien. Sinds ronde 18 krijgt ook de eindrender een palet
(255 kleuren, 3,3 naar 1,0 MB): de omgeving met volle lichtsterkte (lucht.hdr) had de ruimte nodig.
De paletfunctie is die van het interieur (bouwlib/interieur_uitvoer.py); hier wordt hij alleen gebruikt.
De fotoreeks (foto_*.png) wordt eerst teruggebracht tot 1600 px breed en krijgt dan een palet van 255 kleuren.
Draai dit na elke volledige bouw, vóór het committen.
"""
import os
import sys
from pathlib import Path

HIER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HIER)
from bouwlib.interieur_uitvoer import palet  # noqa: E402

import bpy  # noqa: E402

FOTO_BREED = 1600      # de fotoreeks (foto_*.png) staat op 1600 px breed in voorbeeld/: elf foto's passen dan onder de 40 MB

for p in sorted(Path(HIER, "voorbeeld").glob("*.png")):
    foto = p.name.startswith("foto_")
    if not (foto or p.name.startswith("vergelijking_") or p.name in ("betrouwbaarheid.png", "eindrender.png")):
        continue
    voor = p.stat().st_size
    if voor < 1_500_000:
        continue        # al verkleind
    if foto:
        im = bpy.data.images.load(str(p))
        w, h = im.size
        if w > FOTO_BREED:
            im.scale(FOTO_BREED, round(h * FOTO_BREED / w))
            im.filepath_raw = str(p)
            im.file_format = "PNG"
            im.save()
        bpy.data.images.remove(im)
    palet(p, 255 if (foto or p.name == "eindrender.png") else 240)
    print(f"PALET {p.name}: {voor / 1e6:.2f} -> {p.stat().st_size / 1e6:.2f} MB")
