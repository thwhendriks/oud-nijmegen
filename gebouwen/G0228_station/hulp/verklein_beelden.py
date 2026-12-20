"""Brengt de grote PNG-beelden in voorbeeld/ terug tot een palet van 240 kleuren.

Gebruik:  scripts/blender.sh --background --python gebouwen/G0228_station/hulp/verklein_beelden.py

De vergelijkingsrenders en de betrouwbaarheidskaart zijn als gewone PNG ruim 3 MB per stuk; samen met
de modellen komt voorbeeld/ dan boven de 40 MB. Met een palet blijft er per beeld minder dan 1 MB over
en is het verschil op een scherm nauwelijks te zien. De eindrender blijft onbewerkt.
De paletfunctie is die van het interieur (bouwlib/interieur_uitvoer.py); hier wordt hij alleen gebruikt.
Draai dit na elke volledige bouw, vóór het committen.
"""
import os
import sys
from pathlib import Path

HIER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HIER)
from bouwlib.interieur_uitvoer import palet  # noqa: E402

for p in sorted(Path(HIER, "voorbeeld").glob("*.png")):
    if not (p.name.startswith("vergelijking_") or p.name == "betrouwbaarheid.png"):
        continue
    voor = p.stat().st_size
    if voor < 1_500_000:
        continue        # al verkleind
    palet(p, 240)
    print(f"PALET {p.name}: {voor / 1e6:.2f} -> {p.stat().st_size / 1e6:.2f} MB")
