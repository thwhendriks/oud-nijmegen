"""G0228 B1.1 en B1.3 · #324 · voluutconsole aan de pleinwand.
Lokale assen dwars, de hal in vanaf het voorvlak, omhoog vanaf de vloer.
W25 op F65729 en F33161. Profiel volgens wandpijlers.plein.console.
De vorm van de wang, de ribben en het verborgen deel zijn reconstructies (C).
De mal past bij 637,8 mm tussen voorvlak en stam. De rug valt in de pijler.

Tekstmal met aantallen punten en driehoeken, daarna xyz in micrometers en
nulgebaseerde puntnummers per vlak. Alleen de vorm. Geen afbeelding of materiaal.
"""
from pathlib import Path
from hashlib import sha256
import numpy as np


def vorm():
    bron = Path(__file__).with_suffix(".txt").read_bytes()
    if sha256(bron).hexdigest() != "336c2f3bd359b11b93df18ce189f12a1d10fb3a74b20ead1642b58f5633182c9":
        raise ValueError("Controleer de tekstmal van wandconsole06")
    data = np.fromstring(bron, dtype=np.int32, sep=" ")
    n, m = map(int, data[:2])
    if len(data) != 2 + 3 * (n + m):
        raise ValueError("Onvolledige tekstmal")
    punten = data[2:2+3*n].reshape(n, 3) * .000001
    vlakken = data[2+3*n:].reshape(m, 3)
    if vlakken.min() < 0 or vlakken.max() >= n:
        raise ValueError("Ongeldig puntnummer")
    return punten, vlakken
