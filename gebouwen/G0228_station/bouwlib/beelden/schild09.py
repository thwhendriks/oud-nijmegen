"""G0228 · #327 · noordkant Z3, lokale +X, palmet naar de hal.
Eigen vorm uit F65730 en Rodin 09. De rug valt in het schild. Diepte en
aantal lobben C. De schijfjes op N2 blijven zichtbaar.

Tekstmal met aantallen punten en driehoeken, daarna xyz in micrometers en
nulgebaseerde puntnummers per vlak. Alleen de vorm. Geen afbeelding of materiaal.
"""
from pathlib import Path
from hashlib import sha256
import numpy as np


def vorm():
    bron = Path(__file__).with_suffix(".txt").read_bytes()
    if sha256(bron).hexdigest() != "45c102427d77d60f0ab7495218e42d515c71a393f02e62180c8af42c4fbb4c6c":
        raise ValueError("Controleer de tekstmal van schild09")
    data = np.fromstring(bron, dtype=np.int32, sep=" ")
    n, m = map(int, data[:2])
    if len(data) != 2 + 3 * (n + m):
        raise ValueError("Onvolledige tekstmal")
    punten = data[2:2+3*n].reshape(n, 3) * .000001
    vlakken = data[2+3*n:].reshape(m, 3)
    if vlakken.min() < 0 or vlakken.max() >= n:
        raise ValueError("Ongeldig puntnummer")
    return punten, vlakken
