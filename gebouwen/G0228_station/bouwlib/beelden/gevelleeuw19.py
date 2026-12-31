"""G0228 · A2.2.1, zittende leeuw. GN8178 en 959-3209, 959-3205.
Schild glad, circa twee op één. De manen en rug zijn een invulling (C).
De oorsprong volgt de bouwcode inclusief de oplegging van twaalf millimeter.

Tekstmal met aantallen punten en driehoeken, daarna xyz in micrometers en
nulgebaseerde puntnummers per vlak. Alleen de vorm. Geen afbeelding of materiaal.
"""
from pathlib import Path
from hashlib import sha256
import numpy as np


def vorm():
    bron = Path(__file__).with_suffix(".txt").read_bytes()
    if sha256(bron).hexdigest() != "c475e49fcce19de8e1fcd276bf6143c69b6dd29139487cf74c88abb845c46238":
        raise ValueError("Controleer de tekstmal van gevelleeuw19")
    data = np.fromstring(bron, dtype=np.int32, sep=" ")
    n, m = map(int, data[:2])
    if len(data) != 2 + 3 * (n + m):
        raise ValueError("Onvolledige tekstmal")
    punten = data[2:2+3*n].reshape(n, 3) * .000001
    vlakken = data[2+3*n:].reshape(m, 3)
    if vlakken.min() < 0 or vlakken.max() >= n:
        raise ValueError("Ongeldig puntnummer")
    return punten, vlakken
