"""G0228 · F33162. Bladkrans van de wachtkamerzuil, klasse C.
Profiel uit het voorblad, acht lussen onder de stengels. De vorm van
de druppels en de openingen tussen de bladen blijft onzeker.

Tekstmal met aantallen punten en driehoeken, daarna xyz in micrometers en
nulgebaseerde puntnummers per vlak. Alleen de vorm. Geen afbeelding of materiaal.
"""
from pathlib import Path
from hashlib import sha256
import numpy as np


def vorm():
    bron = Path(__file__).with_suffix(".txt").read_bytes()
    if sha256(bron).hexdigest() != "1b703fdda5f077a6ab642914ae8964bc7a9193c30e596be72d7e35e9b1cfacc1":
        raise ValueError("Controleer de tekstmal van sieraad17")
    data = np.fromstring(bron, dtype=np.int32, sep=" ")
    n, m = map(int, data[:2])
    if len(data) != 2 + 3 * (n + m):
        raise ValueError("Onvolledige tekstmal")
    punten = data[2:2+3*n].reshape(n, 3) * .000001
    vlakken = data[2+3*n:].reshape(m, 3)
    if vlakken.min() < 0 or vlakken.max() >= n:
        raise ValueError("Ongeldig puntnummer")
    return punten, vlakken
