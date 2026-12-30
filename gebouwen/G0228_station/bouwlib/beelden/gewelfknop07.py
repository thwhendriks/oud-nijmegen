"""G0228 B1.4 · #325 · Kleine knop op de vrije kruisingen.
Hals naar +Z, hart van de bloem 470 mm onder het anker. F65733.
Krullen, onderzijde en diepte gereconstrueerd uit studie 07 (C).

Tekstmal met aantallen punten en driehoeken, daarna xyz in micrometers en
nulgebaseerde puntnummers per vlak. Alleen de vorm. Geen afbeelding of materiaal.
"""
from pathlib import Path
from hashlib import sha256
import numpy as np


def vorm():
    bron = Path(__file__).with_suffix(".txt").read_bytes()
    if sha256(bron).hexdigest() != "6ab96f87b8799e2c24973fa9d44af614b306532faa8dedf715ea3ac0f4431b18":
        raise ValueError("Controleer de tekstmal van gewelfknop07")
    data = np.fromstring(bron, dtype=np.int32, sep=" ")
    n, m = map(int, data[:2])
    if len(data) != 2 + 3 * (n + m):
        raise ValueError("Onvolledige tekstmal")
    punten = data[2:2+3*n].reshape(n, 3) * .000001
    vlakken = data[2+3*n:].reshape(m, 3)
    if vlakken.min() < 0 or vlakken.max() >= n:
        raise ValueError("Ongeldig puntnummer")
    return punten, vlakken
