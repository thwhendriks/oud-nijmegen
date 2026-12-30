"""G0228 · #332 · Kelken onder de luifel, GN11218. Rodin 14, klasse C.
De schacht staat in het midden. De penant ligt aan +Y. De basis en het
bovenvlak vallen in de halsring en de dekplaat. De bouwfunctie snijdt de rug.

Tekstmal met aantallen punten en driehoeken, daarna xyz in micrometers en
nulgebaseerde puntnummers per vlak. Alleen de vorm. Geen afbeelding of materiaal.
"""
from pathlib import Path
from hashlib import sha256
import numpy as np


def vorm():
    bron = Path(__file__).with_suffix(".txt").read_bytes()
    if sha256(bron).hexdigest() != "4510968997e83326e45f4d5fb2eaae6097dd67b5142a848b9a5cbb217cc37fbf":
        raise ValueError("Controleer de tekstmal van luifelblad14")
    data = np.fromstring(bron, dtype=np.int32, sep=" ")
    n, m = map(int, data[:2])
    if len(data) != 2 + 3 * (n + m):
        raise ValueError("Onvolledige tekstmal")
    punten = data[2:2+3*n].reshape(n, 3) * .000001
    vlakken = data[2+3*n:].reshape(m, 3)
    if vlakken.min() < 0 or vlakken.max() >= n:
        raise ValueError("Ongeldig puntnummer")
    return punten, vlakken
