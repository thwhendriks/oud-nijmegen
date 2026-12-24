"""A2.2.1 De zittende leeuw met schild op de topgevel aan het plein.

Vorm uit twee haakse tekeningen: 959-3209 (doorsnede GH, 1:50) tekent hem van opzij, 959-3205 (1:100) van voren.
GN8177 en GN8178 bevestigen het silhouet. Stelsel: x langs de gevel, y van de rug (0) naar het plein, z vanaf het
voetstuk; 1,5 m hoog. In GH gemeten maten zijn met 2 procent krimp gecorrigeerd.
"""
import math
import numpy as np
from .klei import Klei

HOOG = 1.51
BREED = 0.90        # het beeld is slanker uitgevoerd dan 959-3205 het tekent: schild 0,67 m op GN8178, 0,82 m op het blad
DIEP = 1.10     # doorsnede GH: van rug tot krul van het schild 0,73 m

# Omtrek van de manen per hoogte: halve breedte (959-3205), achterkant en voorkant (GH).
MANEN = np.array([
    # z,    breed, achter, voor
    [0.56, 0.235, 0.030, 0.300],
    [0.66, 0.270, 0.000, 0.330],
    [0.80, 0.285, -0.015, 0.370],
    [0.97, 0.262, -0.030, 0.375],
    [1.12, 0.228, 0.010, 0.345],
    [1.26, 0.190, 0.070, 0.330],
    [1.38, 0.135, 0.150, 0.340],
    [1.46, 0.070, 0.230, 0.360],
])

# Halve omtrek van het schild (959-3205): bovenrand onder de poten, uitstaande hoek, punt.
SCHILD = [(0.0, 0.0), (0.085, 0.05), (0.165, 0.125), (0.265, 0.25), (0.335, 0.355), (0.385, 0.445), (0.41, 0.515),
          (0.35, 0.54), (0.315, 0.66), (0.17, 0.70), (0.135, 0.79), (0.0, 0.80)]


def _huid(z, hoek, uit=0.0):
    """Punt op de buitenkant van de manen; hoek 0 = voor, 90 = rechts (x positief), 180 = achter."""
    b, a, v = (np.interp(z, MANEN[:, 0], MANEN[:, i]) for i in (1, 2, 3))
    c, s = math.cos(math.radians(hoek)), math.sin(math.radians(hoek))
    return ((b + uit) * s, (a + v) / 2 + ((v - a) / 2 + uit) * c, z)


def _schild_y(x, z):
    """Hart van het schild: bovenaan naar voren hellend (GH), opzij naar achteren gebogen."""
    return np.interp(z, [0.0, 0.11, 0.45, 0.70, 0.80], [0.375, 0.395, 0.475, 0.525, 0.56]) - 0.45 * x * x


def leeuw(stap=0.009, doel=8000, fijn=True):
    k = Klei((-0.47, -0.09, -0.03), (0.47, 0.74, 1.56), stap)
    # --- romp en achterhand
    k.bol((0, 0.18, 0.46), (0.20, 0.175, 0.34), 0.05)
    k.bol((0, 0.24, 0.74), (0.21, 0.16, 0.24), 0.06)
    k.bol((0, 0.16, 0.16), (0.24, 0.165, 0.19), 0.06)
    for s in (-1, 1):
        k.bol((s * 0.185, 0.175, 0.215), (0.115, 0.185, 0.205), 0.03)                                # bil
        k.streng([(s * 0.215, 0.27, 0.27), (s * 0.245, 0.345, 0.17), (s * 0.255, 0.35, 0.07)], [0.09, 0.07, 0.055], 0.03)
        k.bol((s * 0.262, 0.385, 0.048), (0.074, 0.085, 0.052), 0.02)                                # achterpoot
        for j in (-1, 0, 1):
            k.streng([(s * 0.262 + j * 0.046, 0.41, 0.06), (s * 0.262 + j * 0.05, 0.462, 0.038), (s * 0.262 + j * 0.05, 0.475, 0.014)],
                     [0.024, 0.024, 0.014], 0.008)
    # staart langs de rechterbil, met een pluim (van achteren niet getekend; aanname)
    k.streng([(0.05, 0.01, 0.10), (0.17, -0.01, 0.07), (0.28, 0.06, 0.09), (0.31, 0.16, 0.20)], [0.03, 0.028, 0.024, 0.03], 0.012)

    # --- manen als massa
    for z, b, a, v in MANEN[1:-1]:
        k.bol((0, (a + v) / 2, z), (b - 0.02, (v - a) / 2 - 0.01, 0.13), 0.06)

    # --- schild met rol en klimmende leeuw
    k.plaat([(x, z) for x, z in SCHILD] + [(-x, z) for x, z in SCHILD[-2:0:-1]], _schild_y, 0.062)
    voor = lambda x, z, u=0.0: (x, float(_schild_y(np.float64(x), np.float64(z))) + 0.031 + u, z)
    half = [p for p in SCHILD[:7]]
    for s in (-1, 1):
        k.streng([voor(s * x * 0.94, z + 0.012, 0.0) for x, z in half], 0.013, 0.006, n=3)           # rand
        k.streng([voor(s * 0.385, 0.515), voor(s * 0.40, 0.53, -0.03), voor(s * 0.385, 0.53, -0.07)], [0.016, 0.022, 0.016], 0.008)
    # de bovenrand krult tussen de poten naar voren om (GH: krul met hart op y 0,59, z 0,81)
    k.streng([(-0.125, 0.592, 0.815), (0.0, 0.60, 0.82), (0.125, 0.592, 0.815)], 0.054, 0.010)
    for s in (-1, 1):
        k.bol((s * 0.185, 0.592, 0.815), (0.016, 0.034, 0.034), 0.005, weg=True)
        k.bol((s * 0.172, 0.592, 0.815), (0.018, 0.016, 0.016), 0.005)
    def relief(pts, dik):
        k.streng([voor(x, z, 0.15 * r) for (x, z), r in zip(pts, dik)], dik, 0.004)
    relief([(-0.055, 0.645), (-0.10, 0.632), (-0.125, 0.62)], [0.046, 0.032, 0.018])                 # kop, naar links
    relief([(-0.04, 0.63), (-0.015, 0.55), (0.03, 0.46), (0.055, 0.385)], [0.045, 0.052, 0.042, 0.046])
    relief([(-0.025, 0.565), (-0.10, 0.555), (-0.16, 0.585)], [0.026, 0.02, 0.022])
    relief([(-0.005, 0.51), (-0.09, 0.475), (-0.155, 0.485)], [0.026, 0.02, 0.022])
    relief([(0.04, 0.40), (-0.045, 0.355), (-0.055, 0.285), (-0.115, 0.275)], [0.036, 0.03, 0.02, 0.022])
    relief([(0.06, 0.375), (0.085, 0.285), (0.03, 0.225), (0.02, 0.15), (-0.025, 0.135)], [0.036, 0.03, 0.021, 0.018, 0.019])
    relief([(0.08, 0.40), (0.15, 0.40), (0.155, 0.48), (0.115, 0.545), (0.155, 0.615), (0.20, 0.60)], [0.018, 0.015, 0.015, 0.016, 0.024, 0.014])

    # --- voorpoten: pakken het schild aan weerszijden van de krul bij de bovenrand (GH: poot op y 0,53-0,60, z 0,67-0,75)
    for s in (-1, 1):
        k.streng([(s * 0.19, 0.19, 0.80), (s * 0.235, 0.30, 0.685), (s * 0.245, 0.42, 0.69), (s * 0.24, 0.51, 0.735)],
                 [0.10, 0.084, 0.064, 0.056], 0.03)
        k.bol((s * 0.24, 0.548, 0.742), (0.07, 0.066, 0.05), 0.02)
        for j in (-1.5, -0.5, 0.5, 1.5):
            x = s * 0.24 + j * 0.036
            k.streng([(x, 0.565, 0.772), (x * 1.01, 0.612, 0.735), (x * 1.01, 0.606, 0.675), (x * 1.01, 0.58, 0.628)],
                     [0.024, 0.023, 0.019, 0.008], 0.006)

    # --- kop
    k.bol((0, 0.29, 1.27), (0.135, 0.145, 0.15), 0.04)
    k.bol((0, 0.36, 1.15), (0.10, 0.09, 0.085), 0.04)
    k.streng([(0, 0.395, 1.33), (0, 0.43, 1.25), (0, 0.462, 1.18)], [0.055, 0.042, 0.036], 0.025)    # voorhoofd en neusrug
    k.bol((0, 0.474, 1.172), (0.04, 0.024, 0.022), 0.01)
    k.bol((0, 0.395, 1.062), (0.055, 0.055, 0.034), 0.015)                                           # onderkaak
    for s in (-1, 1):
        k.bol((s * 0.037, 0.442, 1.125), (0.045, 0.042, 0.037), 0.012)                               # lip
        k.bol((s * 0.092, 0.355, 1.165), (0.052, 0.06, 0.06), 0.025)                                 # wang
        k.bol((s * 0.066, 0.432, 1.236), (0.031, 0.024, 0.022), 0.012, weg=True)                     # oogkas
        k.bol((s * 0.066, 0.405, 1.236), (0.024, 0.021, 0.019), 0.005)
        k.streng([(s * 0.022, 0.442, 1.262), (s * 0.068, 0.436, 1.284), (s * 0.118, 0.385, 1.258)], [0.018, 0.024, 0.016], 0.010)
        k.streng([(s * 0.012, 0.492, 1.168), (s * 0.024, 0.488, 1.158)], 0.007, 0.004, weg=True)     # neusgat
        k.streng([(s * 0.118, 0.30, 1.355), (s * 0.155, 0.27, 1.405), (s * 0.165, 0.235, 1.375)], [0.035, 0.034, 0.018], 0.012)  # oor
    k.streng([(-0.085, 0.385, 1.09), (0, 0.475, 1.098), (0.085, 0.385, 1.09)], 0.009, 0.006, weg=True)

    # --- lokken: krans om het gezicht, kuif, baard, en rijen die over hals en rug vallen
    def lok(p, dik):
        k.streng(p, dik, 0.010, n=3)
    lok([(0, 0.24, 1.40), (0.0, 0.30, 1.462), (0, 0.375, 1.47), (0, 0.43, 1.44), (0, 0.418, 1.40)], [0.05, 0.036, 0.034, 0.031, 0.016])
    for s in (-1, 1):
        lok([(s * 0.03, 0.33, 1.40), (s * 0.085, 0.385, 1.42), (s * 0.115, 0.40, 1.365), (s * 0.10, 0.415, 1.33)], [0.04, 0.034, 0.026, 0.012])
        for (x0, z0), (x1, z1), (x2, z2) in (((0.12, 1.33), (0.18, 1.33), (0.205, 1.25)), ((0.135, 1.25), (0.20, 1.215), (0.215, 1.12)),
                                             ((0.13, 1.15), (0.19, 1.09), (0.185, 0.99)), ((0.10, 1.07), (0.145, 1.0), (0.12, 0.90))):
            lok([(s * x0, 0.33, z0), (s * x1, 0.335, z1), (s * x2, 0.31, z2), (s * (x2 - 0.03), 0.345, z2 - 0.035)], [0.036, 0.038, 0.028, 0.012])
    for x in (-0.055, 0.0, 0.055):
        lok([(x * 0.6, 0.40, 1.045), (x, 0.405, 0.99), (x * 1.5, 0.385, 0.93), (x * 1.0, 0.40, 0.875)], [0.028, 0.032, 0.026, 0.010])
    rijen = [(1.40, 0.13, 6, 0.040), (1.29, 0.17, 9, 0.040), (1.16, 0.19, 11, 0.041), (1.02, 0.20, 12, 0.041), (0.88, 0.21, 12, 0.040), (0.76, 0.21, 10, 0.036)]
    if not fijn:
        rijen = [(z, l, max(5, n - 3), d * 1.25) for z, l, n, d in rijen[:-1]]
    for r, (z0, lang, n, dik) in enumerate(rijen):
        van, tot = (70, 290) if r < 2 else (48, 312) if r < 4 else (62, 298)
        for i in range(n):
            h = van + (tot - van) * (i + 0.5 * (r % 2)) / (n - 0.5)
            z = 5.0 * (1 if (i + r) % 2 else -1)
            lok([_huid(z0, h, -0.012), _huid(z0 - lang * 0.33, h + z, 0.012), _huid(z0 - lang * 0.7, h - z, 0.008), _huid(z0 - lang, h + z * 0.6, 0.0)],
                [dik * 0.8, dik, dik * 0.8, 0.010])
    k.bodem(-0.01)
    return k.net(doel)
