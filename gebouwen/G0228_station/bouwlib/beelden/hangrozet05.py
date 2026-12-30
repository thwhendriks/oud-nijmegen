"""G0228 B1.4 · #323 · hangrozet, oorsprong op de gordel, onderzijde naar −Z.
Dezelfde plaatsen als knoppen(p) volgens 959-3211. Lengte 762 mm volgens de
bestaande doorsnede. F65733, Rodin-studie 05. De krans, twintig ribbundels,
diepte en ingelaten hals tussen schelp en schotel zijn interpretaties (C).

Tekstmal met aantallen punten en driehoeken, daarna xyz in micrometers en
nulgebaseerde puntnummers per vlak. Alleen de vorm. Geen afbeelding of materiaal.
"""
from pathlib import Path
from hashlib import sha256
import numpy as np


def vorm():
    bron = Path(__file__).with_suffix(".txt").read_bytes()
    if sha256(bron).hexdigest() != "a77ae2627a9237c83090690e3c71314dacce35c9ba32a6643a13236ecdc7676e":
        raise ValueError("Controleer de tekstmal van hangrozet05")
    data = np.fromstring(bron, dtype=np.int32, sep=" ")
    n, m = map(int, data[:2])
    if len(data) != 2 + 3 * (n + m):
        raise ValueError("Onvolledige tekstmal")
    punten = data[2:2+3*n].reshape(n, 3) * .000001
    vlakken = data[2+3*n:].reshape(m, 3)
    if vlakken.min() < 0 or vlakken.max() >= n:
        raise ValueError("Ongeldig puntnummer")
    return punten, vlakken
