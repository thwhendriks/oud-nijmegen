"""G0228 · #258 · bladkrans van de middenstijl. HUA 152772 en F65727.
Z vanaf de boogaanzet, zichtzijde −Y. Bladental, omgeslagen randen,
diepte en herhaling aan het perron zijn een interpretatie van klasse C.

Tekstmal met aantallen punten en driehoeken, daarna xyz in micrometers en
nulgebaseerde puntnummers per vlak. Alleen de vorm. Geen afbeelding of materiaal.
"""
from pathlib import Path
from hashlib import sha256
import numpy as np


def vorm():
    bron = Path(__file__).with_suffix(".txt").read_bytes()
    if sha256(bron).hexdigest() != "d52a8c5f56585b0c1a428f0c7ad5576965e045ba7f14d115fe8ececee6d51af3":
        raise ValueError("Controleer de tekstmal van vensterblad15")
    data = np.fromstring(bron, dtype=np.int32, sep=" ")
    n, m = map(int, data[:2])
    if len(data) != 2 + 3 * (n + m):
        raise ValueError("Onvolledige tekstmal")
    punten = data[2:2+3*n].reshape(n, 3) * .000001
    vlakken = data[2+3*n:].reshape(m, 3)
    if vlakken.min() < 0 or vlakken.max() >= n:
        raise ValueError("Ongeldig puntnummer")
    return punten, vlakken
