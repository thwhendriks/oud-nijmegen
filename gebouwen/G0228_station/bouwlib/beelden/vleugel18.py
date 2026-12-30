"""G0228 · A2.2.2. F65727, 959-3205. Rechter dier.
De andere gevelschouder gebruikt de hele vorm gespiegeld. De diersoort,
rug en details van vleugel, muil en onbeschreven schild blijven open (C).

Tekstmal met aantallen punten en driehoeken, daarna xyz in micrometers en
nulgebaseerde puntnummers per vlak. Alleen de vorm. Geen afbeelding of materiaal.
"""
from pathlib import Path
from hashlib import sha256
import numpy as np


def vorm():
    bron = Path(__file__).with_suffix(".txt").read_bytes()
    if sha256(bron).hexdigest() != "0bc043bcc6855e84653a0c2c4e27c478fce52b5605efb904aa9322fb742652bc":
        raise ValueError("Controleer de tekstmal van vleugel18")
    data = np.fromstring(bron, dtype=np.int32, sep=" ")
    n, m = map(int, data[:2])
    if len(data) != 2 + 3 * (n + m):
        raise ValueError("Onvolledige tekstmal")
    punten = data[2:2+3*n].reshape(n, 3) * .000001
    vlakken = data[2+3*n:].reshape(m, 3)
    if vlakken.min() < 0 or vlakken.max() >= n:
        raise ValueError("Ongeldig puntnummer")
    return punten, vlakken
