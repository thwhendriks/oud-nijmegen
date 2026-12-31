"""G0228 · F4 · #331 · frieskop vrouw. Hoogte 128 mm plus 2 mm in de dam.
Naar FakirNL, Leeuw, Emil Bourgonjon, Station Nijmegen, 2020, CC BY-SA 4.0.
Bewerking via de frontale reconstructie en Rodin 13. Diepte en herhaling C.
Zie F9_ornamenten voor de foto. Bewerking onder CC BY-SA 4.0.

Tekstmal met aantallen punten en driehoeken, daarna xyz in micrometers en
nulgebaseerde puntnummers per vlak. Alleen de vorm. Geen afbeelding of materiaal.
"""
from pathlib import Path
from hashlib import sha256
import numpy as np


def vorm():
    bron = Path(__file__).with_suffix(".txt").read_bytes()
    if sha256(bron).hexdigest() != "81806f6b6e5e247accd90a64b75485f562d159ad94b9f6294616ae035503b5c2":
        raise ValueError("Controleer de tekstmal van kraag13")
    data = np.fromstring(bron, dtype=np.int32, sep=" ")
    n, m = map(int, data[:2])
    if len(data) != 2 + 3 * (n + m):
        raise ValueError("Onvolledige tekstmal")
    punten = data[2:2+3*n].reshape(n, 3) * .000001
    vlakken = data[2+3*n:].reshape(m, 3)
    if vlakken.min() < 0 or vlakken.max() >= n:
        raise ValueError("Ongeldig puntnummer")
    return punten, vlakken
