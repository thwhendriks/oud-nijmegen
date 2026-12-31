"""G0228 B1 · #328 · bladhanger aan de vrije en halve kapitelen.
F65730, Rodin 10. Uiteinde 1,129 m onder de dekplaat. Middenblad over de
halsring op 4 m. Vorm aan de perronzijde en plooien in diepte C.

Tekstmal met aantallen punten en driehoeken, daarna xyz in micrometers en
nulgebaseerde puntnummers per vlak. Alleen de vorm. Geen afbeelding of materiaal.
"""
from pathlib import Path
from hashlib import sha256
import numpy as np


def vorm():
    bron = Path(__file__).with_suffix(".txt").read_bytes()
    if sha256(bron).hexdigest() != "5238bec7c95d0053376f3620db2549349a11d25db900611d5fb066e19aed3e11":
        raise ValueError("Controleer de tekstmal van hanger10")
    data = np.fromstring(bron, dtype=np.int32, sep=" ")
    n, m = map(int, data[:2])
    if len(data) != 2 + 3 * (n + m):
        raise ValueError("Onvolledige tekstmal")
    punten = data[2:2+3*n].reshape(n, 3) * .000001
    vlakken = data[2+3*n:].reshape(m, 3)
    if vlakken.min() < 0 or vlakken.max() >= n:
        raise ValueError("Ongeldig puntnummer")
    return punten, vlakken
