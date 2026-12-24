"""A2.2.2 De gevleugelde fabeldieren met schild op de schouders van de topgevel aan het plein.

Geen bron noemt de dieren bij naam. Zeker is wat 959-3205 en de foto's F65727 en F65726 (RAN, 1893-1894) samen
tonen: vier poten, geribde vleugels, twee opstaande oren, een brede geribde oorschelp of kam opzij van de kop, een
stompe snuit met open bek en een schild onder 45 graden op de gevelhoek. Een snavel is nergens te zien; of het een
draak of een griffioen moest zijn, blijft open. De plaats van kop, vleugel, poten en schild is gemeten op F65727:
links en rechts zijn elkaars spiegelbeeld, dus uit elk paar punten volgt ook de diepte (rest 0 tot 5 cm). Wat kleiner
is dan ongeveer 5 cm (ogen, neus, tenen, krullen) is ingevuld: C. Doorsnede GH tekent hier een leeuw; die is niet uitgevoerd.

Stelsel van het rechter beeld: x langs de gevel naar buiten (0 ligt 5,0 m uit de as), y naar het plein vanaf het hart
van de gevel, z vanaf de voetplaat. Het linker beeld is het spiegelbeeld.
"""
import functools
import math
import numpy as np
from .klei import Klei

HOOG = 1.17
# De kop is naar de as gedraaid en diep gebogen: op F65727 kijkt het linker dier de fotograaf recht aan en staat de rechter kop
# driekwart. 959-3205 tekent hem naar buiten gedraaid.
_a, _b = math.radians(-22), math.radians(48)
_K = np.array([math.sin(_a), math.cos(_a), 0.0])
VOOR = math.cos(_b) * _K - math.sin(_b) * np.array([0, 0, 1.0])       # langs de snuit
OP = math.sin(_b) * _K + math.cos(_b) * np.array([0, 0, 1.0])         # haaks op het voorhoofd
OPZIJ = np.array([_K[1], -_K[0], 0.0])                               # naar buiten
KOP = np.array([0.405, 0.27, 0.975])

# Halve omtrek van het schild in zijn eigen vlak: punt onder, breedste deel halverwege, ronde bovenkant.
SCHILD = [(0.0, 0.0), (0.05, 0.033), (0.115, 0.113), (0.162, 0.226), (0.190, 0.35), (0.192, 0.44), (0.172, 0.525), (0.125, 0.58), (0.06, 0.605)]
SCHILD_X, SCHILD_Y = 0.70, 0.345                                      # het hart staat op de hoek van de gevel
W2 = math.sqrt(0.5)


def _kop(voor, zij, op):
    return tuple(KOP + voor * VOOR + zij * OPZIJ + op * OP)


def _bol(z):
    """Het schild is hol: boven en onder komt het naar voren (F65727, linker dier, bijna op zijn kant gezien)."""
    return np.interp(z, [0.0, 0.10, 0.25, 0.40, 0.53, 0.62], [0.035, -0.02, -0.070, -0.060, 0.0, 0.035])


def _schild_y(x, z):
    return SCHILD_Y - (x - SCHILD_X) + _bol(z) / W2


def _op_schild(s, z, uit=0.0):
    """Punt op de voorkant van het schild, s opzij in het vlak en `uit` ervoor."""
    x = SCHILD_X + s * W2
    return x + (uit + 0.034) * W2, float(SCHILD_Y - s * W2 + _bol(z) / W2) + (uit + 0.034) * W2, z


@functools.lru_cache(maxsize=4)      # links en rechts gebruiken hetzelfde net
def fabeldier(stap=0.0075, doel=5000, fijn=True):
    k = Klei((-0.32, -0.30, -0.03), (0.98, 0.64, 1.27), stap)
    # --- achterhand, buik en borst; onder de buik blijft een opening (959-3205, F65727)
    k.streng([(0.05, 0.065, 0.27), (0.18, 0.08, 0.40), (0.35, 0.12, 0.50)], [0.115, 0.125, 0.15], 0.05)
    k.bol((0.375, 0.17, 0.50), (0.125, 0.135, 0.17), 0.05)
    for y, s in ((0.155, 1), (-0.055, -1)):
        k.bol((0.015, y, 0.180), (0.120, 0.085, 0.165), 0.03)                                                 # bil
        k.streng([(0.075, y + s * 0.045, 0.22), (-0.01, y + s * 0.055, 0.10), (0.05, y + s * 0.055, 0.04)], [0.062, 0.045, 0.04], 0.02)
        k.bol((0.065, y + s * 0.055, 0.036), (0.085, 0.05, 0.038), 0.015)                                      # achterpoot
        for j in (-1, 0, 1):
            k.streng([(0.11, y + s * 0.055 + j * 0.031, 0.045), (0.155, y + s * 0.055 + j * 0.034, 0.026), (0.175, y + s * 0.055 + j * 0.034, 0.008)],
                     [0.02, 0.019, 0.007], 0.006)
    # --- voorpoten: de binnenste staat, de buitenste staat achter het schild
    for x, y, dx in ((0.385, 0.285, -0.01), (0.655, 0.225, 0.0)):
        k.streng([(x - 0.01, y - 0.10, 0.50), (x, y - 0.035, 0.34), (x + dx, y, 0.18), (x + dx, y + 0.005, 0.05)], [0.095, 0.070, 0.050, 0.050], 0.03)
        for a in (-38, 0, 38):
            r = np.array([math.sin(math.radians(a)), math.cos(math.radians(a)), 0])
            p = np.array([x + dx, y + 0.005, 0.0])
            k.streng([tuple(p + r * 0.02 + [0, 0, 0.055]), tuple(p + r * 0.075 + [0, 0, 0.045]), tuple(p + r * 0.105 + [0, 0, 0.012])], [0.029, 0.026, 0.009], 0.010)
    k.streng([(0.46, 0.13, 0.52), (0.57, 0.19, 0.55), (0.655, 0.29, 0.585)], [0.075, 0.055, 0.04], 0.02)       # schouder tegen het schild

    # --- hals en gebogen kop met stompe snuit en open bek
    k.streng([(0.375, 0.15, 0.55), (0.385, 0.110, 0.73), (0.40, 0.17, 0.90)], [0.135, 0.112, 0.105], 0.04)
    k.bol(KOP, (0.128, 0.115, 0.115), 0.03)
    k.streng([_kop(0.03, 0, 0.02), _kop(0.12, 0, 0.012), _kop(0.185, 0, 0.0)], [0.098, 0.086, 0.074], 0.03)   # snuit
    k.streng([_kop(0.03, 0, -0.085), _kop(0.10, 0, -0.125), _kop(0.155, 0, -0.142)], [0.070, 0.056, 0.040], 0.02)   # onderkaak
    k.streng([_kop(0.10, -0.045, -0.072), _kop(0.10, 0.045, -0.072)], 0.024, 0.012, weg=True)                 # bek
    k.streng([_kop(0.20, -0.045, -0.080), _kop(0.20, 0.045, -0.080)], 0.034, 0.012, weg=True)
    for s in (-1, 1):
        k.streng([_kop(0.055, s * 0.085, -0.055), _kop(0.12, s * 0.070, -0.066), _kop(0.20, s * 0.045, -0.070)], [0.012, 0.020, 0.026], 0.008, weg=True)
        k.bol(_kop(0.246, s * 0.032, 0.020), (0.016, 0.017, 0.014), 0.008, weg=True)                          # neusgat
        k.bol(_kop(0.222, s * 0.036, 0.050), (0.026, 0.028, 0.022), 0.012)
        k.bol(_kop(0.085, s * 0.070, 0.062), (0.030, 0.030, 0.026), 0.010, weg=True)                          # oogkas
        k.bol(_kop(0.075, s * 0.062, 0.056), (0.021, 0.021, 0.019), 0.005)
        k.streng([_kop(0.115, s * 0.030, 0.075), _kop(0.070, s * 0.072, 0.098), _kop(0.015, s * 0.105, 0.085)], [0.016, 0.024, 0.014], 0.010)   # wenkbrauw
        # opstaande oren, van voren uitgehold
        w = lambda q, y, z: tuple(KOP + q * OPZIJ + np.array([0, y, z]))
        k.streng([w(s * 0.055, 0.0, 0.07), w(s * 0.095, 0.03, 0.125), w(s * 0.118, 0.06, 0.165), w(s * 0.145, 0.09, 0.200)], [0.050, 0.048, 0.030, 0.005], 0.015)
        k.streng([w(s * 0.085, 0.065, 0.105), w(s * 0.108, 0.085, 0.140), w(s * 0.132, 0.095, 0.178)], [0.014, 0.020, 0.005], 0.008, weg=True)
        # brede geribde oorschelp of kam: van de slaap schuin naar achteren langs de hals (F65727 rechts; F65726 als punt in de nek)
        uit = -math.cos(math.radians(22)) * _K + s * math.sin(math.radians(22)) * OPZIJ
        hart = KOP + s * 0.095 * OPZIJ + 0.01 * _K + np.array([0, 0, -0.055])
        rand = [(0.02, 0.135), (0.105, 0.185), (0.200, 0.165), (0.225, 0.055), (0.185, -0.065), (0.090, -0.150)]
        for q, dik in ((0.25, 0.036), (0.50, 0.033), (0.74, 0.030), (0.96, 0.025)):
            k.streng([tuple(hart + q * (a * uit + np.array([0, 0, b]))) for a, b in rand], [dik * 0.7, dik, dik, dik, dik, dik * 0.6], 0.010)

        # de schelp eindigt opzij in twee punten: ter hoogte van de wenkbrauw en van de kaak (F65727, linker dier)
        for (q0, y0, z0), (q1, y1, z1), dik in (((0.09, -0.02, 0.045), (0.225, -0.075, 0.095), 0.036), ((0.095, -0.05, -0.02), (0.205, -0.115, 0.005), 0.032)):
            k.streng([w(s * q0, y0, z0), w(s * (q0 + q1) / 2, (y0 + y1) / 2, (z0 + z1) / 2 - 0.006), w(s * q1, y1, z1)], [dik, dik * 0.8, 0.006], 0.014)

    # --- vleugels: gebogen voorrand die uitloopt in een punt, met ribben evenwijdig aan die rand (F65727; ook zo op 959-3205)
    for y0, s, dx in ((0.225, 1, 0.0), (-0.015, -1, 0.21)):         # de achterste is op geen foto te zien en blijft dus achter het lijf
        vlak = lambda X, Z, y0=y0, s=s: y0 + s * 0.045 * np.clip((0.25 - X) / 0.35, 0, 1)
        voor = [(0.285, 0.655), (0.21, 0.735), (0.11, 0.765), (0.0, 0.735), (-0.115, 0.655)]
        achter = [(-0.075, 0.590), (-0.050, 0.545), (-0.015, 0.500), (0.030, 0.465), (0.10, 0.44)]
        k.plaat([(x + dx, z) for x, z in (voor + achter + [(0.27, 0.45)])[::-1]], vlak, 0.045, 0.02)
        for q, (ex, ez) in enumerate([voor[-1]] + achter[:4]):
            f = 1 - 0.19 * q                                         # elke volgende rib ligt lager en is korter
            lijn = [(0.285 + dx, 0.655 - 0.045 * q), (0.215 * f + 0.05 * (1 - f) + dx, 0.735 - 0.058 * q), (0.10 + dx, 0.765 - 0.064 * q),
                    (0.5 * (0.10 + ex) + dx, 0.5 * (0.765 - 0.064 * q + ez) + 0.022), (ex + dx, ez)]
            dik = 0.027 if q == 0 else 0.021
            k.streng([(x, float(vlak(x, z)) + s * 0.022, z) for x, z in lijn], [dik, dik, dik, dik * 0.9, dik * 0.45], 0.006)

    # --- schild met rand en krullen
    om = [(SCHILD_X + s * W2, z) for s, z in SCHILD] + [(SCHILD_X - s * W2, z) for s, z in SCHILD[:0:-1]]
    k.plaat(om, _schild_y, 0.095, 0.012)
    for s in (-1, 1):
        k.streng([_op_schild(s * q * 0.92, 0.012 + z * 0.965) for q, z in SCHILD], 0.016, 0.006, n=3)
        k.streng([_op_schild(s * 0.12, 0.42), _op_schild(s * 0.155, 0.50, 0.01), _op_schild(s * 0.095, 0.558, 0.02), _op_schild(s * 0.045, 0.52, 0.02), _op_schild(s * 0.075, 0.48, 0.01)],
                 [0.014, 0.024, 0.026, 0.022, 0.012], 0.008)
        k.streng([_op_schild(s * 0.115, 0.375), _op_schild(s * 0.10, 0.24), _op_schild(s * 0.035, 0.115)], 0.012, 0.006, n=3)
    k.streng([_op_schild(-0.11, 0.595), _op_schild(0.0, 0.622, 0.015), _op_schild(0.11, 0.595)], [0.022, 0.034, 0.022], 0.010)

    # --- lokken op hals en borst, in rijen
    if fijn:
        for r, (z, n) in enumerate(((0.74, 7), (0.65, 7), (0.57, 7))):
            for i in range(n):
                h = math.radians(-78 + 156 * (i + 0.5 * (r % 2)) / (n - 0.5))
                x, y, q = (np.interp(z, [0.55, 0.72, 0.90], w) for w in ([0.375, 0.385, 0.40], [0.15, 0.112, 0.17], [0.135, 0.113, 0.105]))
                c = np.array([x, y, z]); d = np.array([math.sin(h), math.cos(h), 0])
                k.streng([tuple(c + d * (q - 0.008)), tuple(c + d * (q + 0.010) - [0, 0, 0.055]), tuple(c + d * (q + 0.004) - [0, 0, 0.11])], [0.022, 0.026, 0.007], 0.008, n=3)
    k.bodem(-0.01)
    return k.net(doel)
