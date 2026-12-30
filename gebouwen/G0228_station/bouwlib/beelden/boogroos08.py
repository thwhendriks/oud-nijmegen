"""G0228 B1 · #326. Voorkant Rodin 08, F65733.
Groefmeting in het bouwdossier geeft 16 i.p.v. 14 blaadjes. Twee sectoren zijn
herhaald. De nek volgt de dagkant, het rolletje komt uit de bestaande bouw.

Tekstmal met aantallen punten en driehoeken, daarna xyz in micrometers en
nulgebaseerde puntnummers per vlak. Alleen de vorm. Geen afbeelding of materiaal.
"""
from pathlib import Path
from hashlib import sha256
import numpy as np


def vorm():
    bron = Path(__file__).with_suffix(".txt").read_bytes()
    if sha256(bron).hexdigest() != "19f4f1964d3116ac0c6d2bd7bed9c8ccbccad497661fb5311341bb8416860a9d":
        raise ValueError("Controleer de tekstmal van boogroos08")
    data = np.fromstring(bron, dtype=np.int32, sep=" ")
    n, m = map(int, data[:2])
    if len(data) != 2 + 3 * (n + m):
        raise ValueError("Onvolledige tekstmal")
    punten = data[2:2+3*n].reshape(n, 3) * .000001
    vlakken = data[2+3*n:].reshape(m, 3)
    if vlakken.min() < 0 or vlakken.max() >= n:
        raise ValueError("Ongeldig puntnummer")
    return punten, vlakken
