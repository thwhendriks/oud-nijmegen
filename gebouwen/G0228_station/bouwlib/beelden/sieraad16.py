"""G0228 · F33162. Gedraaide schachtring in de wachtkamer.
Achtmaal de voorste schelp, opening en hoogten uit de zuilmaat.
Ribben, druipers en achterzijde zijn reconstructies van klasse C.

Tekstmal met aantallen punten en driehoeken, daarna xyz in micrometers en
nulgebaseerde puntnummers per vlak. Alleen de vorm. Geen afbeelding of materiaal.
"""
from pathlib import Path
from hashlib import sha256
import numpy as np


def vorm():
    bron = Path(__file__).with_suffix(".txt").read_bytes()
    if sha256(bron).hexdigest() != "5a301a712d0e9b44eae2232e8b1c67ee22823edc7cdeadb6bf3be67f2bb5dd8e":
        raise ValueError("Controleer de tekstmal van sieraad16")
    data = np.fromstring(bron, dtype=np.int32, sep=" ")
    n, m = map(int, data[:2])
    if len(data) != 2 + 3 * (n + m):
        raise ValueError("Onvolledige tekstmal")
    punten = data[2:2+3*n].reshape(n, 3) * .000001
    vlakken = data[2+3*n:].reshape(m, 3)
    if vlakken.min() < 0 or vlakken.max() >= n:
        raise ValueError("Ongeldig puntnummer")
    return punten, vlakken
