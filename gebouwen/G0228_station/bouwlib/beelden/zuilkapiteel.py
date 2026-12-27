"""Kapiteel van de grote zuilen in de hal (B1.5, 8 keer), naar F65730 (1895), F65731 (1892), F65729 (1895) en F33161.

Onder elke boog hangt een dierenkop voorover: ramshoorns, een dot krulhaar tot over de lijst van de dekplaat, een open bek en een lange
hals met geschulpt blad. Onder het dier hangt een lange slinger van blad. Aan de twee kanten van de muur draagt een console de ronde uitbouw
van de plaat, tussen twee voluten; hij rolt als een tong over de halsring. Van die console zijn er twee ontwerpen, kruislings verdeeld:
schild = een glad schild met een rij schijfjes en een holle hals, blad = een groot overhangend acanthusblad en een hals met een rib van
schulpen. Onder de tong hangt een slinger van klokjes (tros) of een palmet. De muurzuilen hebben het blad, en aan de muurkant geen dier.

Assen: a = dwars op de bogen (console), g = langs de bogen (dier), h = omhoog met 0 op de bovenkant van de dekplaat. Eén kwart wordt
gekneed en twee keer gespiegeld. De maten komen uit driehoeksmeting tussen F65730, F65731 en F33161. Op de foto's is de halsring 2,5 cm
dunner dan in het model (959-3210 en de zuil gaan voor): wat over de ring hangt ligt daarom zo veel verder naar buiten.
"""
import math

import numpy as np

from ..perron.beeldhouw import Klei
from . import snijwerk as sn
from .gezicht import krul

HOOG = (0.530, 0.475, -0.100)
TROMMEL = (0.275, 0.205)          # hart uit de as en straal van de trommel onder de uitbouw
ONDER = -1.135
# Voluut naast het schild: oog, richting in het vlak en richting naar je toe (hij staat 40 graden naar voren gedraaid).
OOG = np.array((0.345, 0.187, -0.283))
VU, VN = np.array((0.766, -0.643, 0.0)), np.array((0.643, 0.766, 0.0))
# De scherpe rand tussen de voorkant en de zijkant van de console, van de lip omhoog tot boven op de voluut: hoogte, uit de as, opzij.
RAND = np.array([(-0.424, 0.398, 0.106), (-0.404, 0.403, 0.103), (-0.377, 0.412, 0.102), (-0.347, 0.422, 0.104), (-0.329, 0.4255, 0.108), (-0.307, 0.424, 0.1145), (-0.276, 0.4135, 0.1255), (-0.254, 0.401, 0.139), (-0.237, 0.384, 0.156), (-0.2265, 0.361, 0.178)])
VELD = np.array([(-0.424, 0.402, 0.034), (-0.404, 0.408, 0.035), (-0.331, 0.427, 0.043), (-0.300, 0.436, 0.052), (-0.272, 0.443, 0.066), (-0.250, 0.449, 0.083), (-0.225, 0.455, 0.100)])        # hoogte, uit de as, halve breedte
_u, _w = (RAND[:, [1, 2, 0]] - OOG) @ VU, (RAND[:, [1, 2, 0]] - OOG) @ VN
# De opgerolde band van de voluut als hoek (graden om het oog, tegen de klok in doorgeteld), straal buiten, straal binnen en diepte.
BAND = np.concatenate([[(-108, 0.200, 0.108, -0.150), (-93, 0.195, 0.084, -0.110), (-78, 0.188, 0.075, -0.069), (-67, 0.178, 0.071, -0.043)],
                       np.stack([np.degrees(np.arctan2(RAND[:, 0] - OOG[2], _u)), np.hypot(_u, RAND[:, 0] - OOG[2]), np.interp(np.degrees(np.arctan2(RAND[:, 0] - OOG[2], _u)), [-57, -52, -39, -14, 7, 30, 52, 75], [0.0705, 0.0715, 0.0760, 0.0575, 0.0500, 0.0455, 0.0425, 0.0395]), _w], axis=1),
                       [(114, 0.0555, 0.0345, 0.003), (150, 0.0490, 0.0290, 0.002), (180, 0.0425, 0.0235, 0.001), (225, 0.0420, 0.0225, 0.0), (266, 0.0415, 0.0225, 0.0), (337, 0.0380, 0.0210, 0.001),
                        (400, 0.0345, 0.0185, 0.003), (449, 0.0305, 0.0150, 0.004), (495, 0.0245, 0.0080, 0.005), (540, 0.0175, -0.01, 0.005), (610, 0.0140, -0.01, 0.006)]])


def rond(P, A, G, m):
    """Straal van een doorsnede die tussen rond (m = 2) en vierkant in zit; A en G zijn de halve maten naar de console en naar het dier."""
    q = np.maximum(np.hypot(P[..., 0], P[..., 1]), 1e-6)
    return q, q / np.maximum((P[..., 0] / A) ** m + (P[..., 1] / G) ** m, 1e-9) ** (1 / m)


def kelkmaat(h):
    H = [-0.660, -0.600, -0.460, -0.360, -0.290, -0.250, -0.215]
    return np.interp(h, H, [0.228, 0.231, 0.229, 0.234, 0.246, 0.262, 0.292]), np.interp(h, H, [0.228, 0.232, 0.233, 0.246, 0.276, 0.306, 0.340]), np.interp(h, [-0.600, -0.460, -0.360, -0.215], [2.0, 2.0, 2.1, 3.0])


def kelk(P):
    """Lijf van het kapiteel: rond op de halsring, bovenaan bijna een blok."""
    r, R = rond(P, *kelkmaat(P[..., 2]))
    return np.maximum.reduce([(r - R) * 0.85, P[..., 2] + 0.200, -0.660 - P[..., 2]])


def _hoek(P):
    return np.degrees(np.arctan2(P[..., 1], P[..., 0]))


ACHTER = ([-0.600, -0.550, -0.500, -0.450, -0.400, -0.350, -0.330], [34.0, 35.5, 37.0, 38.5, 41.0, 45.0, 47.0])            # achterrand van de hals van het dier: hoogte, hoek


def blad(P):
    """Vlak blad tussen de console en het dier, met een ronde bovenkant; de rand ligt iets hoger dan het midden."""
    h, q = P[..., 2], _hoek(P)
    r, R = rond(P, *kelkmaat(h))
    in_ = np.minimum((np.interp(h, *ACHTER) - 1.8 - q) * 0.0042, -0.306 - 0.030 * np.abs((q - 33) / 11) ** 2.4 - h)
    return np.maximum.reduce([(r - R - 0.008 - 0.004 * np.clip(np.abs(q - 31) / 9, 0, 1) ** 2 + 0.004 * np.exp(-np.maximum(in_, 0) / 0.003)) * 0.85, -in_, -0.594 - h, 8 - q])


# Hals en wangen van het dier als straal om de as, per hoogte en hoek (0 = console, 90 = dier).
NEK = sn.veld((36, 45, 55, 65, 75, 85, 90), (-0.600, -0.540, -0.480, -0.420, -0.360, -0.310, -0.270),
              [(0.246, 0.249, 0.251, 0.252, 0.252, 0.252, 0.252), (0.252, 0.257, 0.260, 0.261, 0.261, 0.261, 0.261), (0.258, 0.264, 0.269, 0.271, 0.271, 0.271, 0.271), (0.262, 0.268, 0.272, 0.274, 0.276, 0.277, 0.277),
               (0.262, 0.272, 0.283, 0.291, 0.296, 0.299, 0.299), (0.256, 0.272, 0.291, 0.306, 0.314, 0.318, 0.318), (0.245, 0.262, 0.282, 0.298, 0.308, 0.312, 0.312)], (1.0, 0.004), (3.0, 0.012))


def nek(P):
    """Hals en wang van het dier in één gladde kap. Een diepe kier scheidt hem van het blad; daarlangs lopen de manen, als een vlakke band
    met twee ondiepe groeven. Onder de kaak zit een holte, daar ligt de krul in."""
    h, q = P[..., 2], _hoek(P)
    r = np.hypot(P[..., 0], P[..., 1])
    R = NEK(q, h)
    va = np.interp(h, *ACHTER) + 0.70 * np.sin(h * 2 * np.pi / 0.071) + 0.75 * np.sin(h * 2 * np.pi / 0.030 + 1)
    x = np.clip((q - va) / (np.interp(h, [-0.600, -0.500, -0.400, -0.330], [53, 57, 61, 62]) - va), 0, 1)          # 0 = achterrand, 1 = waar de manen overgaan in de wang
    manen = 0.0055 * np.sin(np.pi * x) ** 0.6
    for deel, golf in ((0.36, 0.0), (0.70, 1.3)):
        manen -= 0.0032 * np.exp(-((x - deel - 0.06 * np.sin(h * 2 * np.pi / 0.105 + golf)) / 0.055) ** 2)
    in_ = np.minimum((q - va - 1.0) * 0.0044, -0.306 - 0.042 * np.clip((60 - q) / 15, 0, 1) ** 1.8 - h)
    s = (65 - q) * 0.0046                                                           # druppel: rond bij de knop, spits naar de console
    d = np.hypot(np.maximum(s, 0) * 0.42 + np.minimum(s, 0), (h + 0.5545) * (1 + 7.0 * np.clip(s, 0, 0.09))) / 0.0330
    holte = 1 - np.clip((d - 0.84) / 0.16, 0, 1)
    R = R + manen * np.clip((-0.310 - h) / 0.05, 0, 1) - 0.010 * np.exp(-np.maximum(in_, 0) / 0.005)
    return np.maximum.reduce([(r - R + holte * (R - 0.215)) * 0.8, -in_, -0.594 - h, h + 0.255])


def boog(a):
    """Onderkant van het schild: de lip, en daarachter een boogje tot aan de hals."""
    return np.interp(a, [0.262, 0.280, 0.300, 0.330, 0.355, 0.372, 0.386, 0.396, 0.404], [-0.430, -0.409, -0.398, -0.391, -0.393, -0.402, -0.416, -0.423, -0.424])


def schild(P):
    """Waaiervormig veld tussen de twee voluutbanden, met een diepe groef ernaast; onderaan een lip die vrij voor de hals hangt. Alleen het
    midden van het veld raakt de trommel, opzij zit een kier."""
    a, g, h = P[..., 0], P[..., 1], P[..., 2]
    A, G = np.interp(h, VELD[:, 0], VELD[:, 1]), np.interp(h, VELD[:, 0], VELD[:, 2])
    ra, rg = np.interp(h, RAND[:, 0], RAND[:, 1]), np.interp(h, RAND[:, 0], RAND[:, 2])
    veld = np.maximum(a - A, g - G)
    s = np.clip((g - G - 0.017) / np.maximum(rg - G - 0.017, 0.01), 0, 1)
    voor = A - 0.010 + (ra - A + 0.010) * s + 0.007 * np.sin(np.pi * s) - 0.034 * np.exp(-(np.maximum(g - G - 0.006, 0) / 0.0090) ** 2)
    top = np.where(g < 0.046, -0.205, np.where(g < 0.056, -0.250, -0.2365))
    return np.maximum.reduce([np.minimum(veld, np.maximum((a - voor) * 0.75, g - rg)), (boog(a) - h) * 0.85, h - top])


def naad(x, y, lijn):
    """Afstand in het platte vlak tot een gebroken lijn."""
    ver = np.full(x.shape, np.inf)
    for (x0, y0), (x1, y1) in zip(lijn, lijn[1:]):
        t = np.clip(((x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)) / ((x1 - x0) ** 2 + (y1 - y0) ** 2), 0, 1)
        ver = np.minimum(ver, np.hypot(x - x0 - t * (x1 - x0), y - y0 - t * (y1 - y0)))
    return ver


def glad(g, t, T):
    """Doorsnede van de hals onder het schild: hol tussen de randen, met een smal ribje in het midden en aan elke kant een flauwe graat."""
    g = g * 0.090 / T
    return -0.0110 * np.clip(1 - ((g - 0.0455) / 0.0330) ** 6, 0, 1) + 0.0035 * np.exp(-((g - 0.0460) / 0.0050) ** 2)


def schulpen(g, t, T):
    """Doorsnede van hals en tong onder het blad, in meters voor of achter de rand: een smalle randband, een holle groef met twee lijstjes en
    in het midden een rib van schulpen die als dakpannen over elkaar liggen. g = opzij, t = weg erlangs (omhoog), T = halve breedte."""
    g = g * 0.090 / T
    groef = -0.0165 * np.clip(1 - ((g - 0.0570) / 0.0170) ** 4, 0, 1) - 0.005 * (g < 0.045) + 0.007 * np.exp(-((g - 0.0365) / 0.0032) ** 2)
    p = ((t - 0.010 * np.clip(g / 0.028, 0, 1) ** 2) / 0.036) % 1.0                  # 0 = onderrand van een schulp, 1 = waar hij onder de volgende verdwijnt
    b = 0.0290 * (1 - 0.20 * np.abs(2 * p - 1) ** 3)
    rib = np.where(g < b, 0.026 * np.sqrt(np.clip(1 - (g / b) ** 2, 0, 1)) * (1.0 - 0.50 * p ** 0.8), 0.0)
    return groef + rib


# Voorkant van hals en tong (uit de as, hoogte), met de halve breedte en de dikte: van het boogje achter de lip langs de kelk omlaag, over de
# halsring heen, en opgerold tegen de schacht.
BAAN = np.array([(0.352, -0.3915, 0.109, 0.10), (0.330, -0.3915, 0.108, 0.10), (0.303, -0.398, 0.105, 0.10), (0.276, -0.416, 0.102, 0.10), (0.256, -0.446, 0.098, 0.10), (0.2435, -0.485, 0.093, 0.10), (0.2385, -0.530, 0.089, 0.10), (0.2400, -0.562, 0.087, 0.07),
                 (0.2510, -0.583, 0.087, 0.035), (0.2720, -0.598, 0.088, 0.020), (0.2905, -0.618, 0.091, 0.0140), (0.2995, -0.645, 0.096, 0.0125), (0.2990, -0.676, 0.103, 0.0120), (0.2880, -0.703, 0.109, 0.0115), (0.2670, -0.719, 0.113, 0.0115),
                 (0.2430, -0.716, 0.115, 0.0110), (0.2265, -0.700, 0.117, 0.0110), (0.2245, -0.678, 0.118, 0.0105), (0.2360, -0.661, 0.119, 0.0105), (0.2535, -0.658, 0.120, 0.0100), (0.2660, -0.669, 0.121, 0.0095), (0.2680, -0.686, 0.122, 0.0090), (0.2590, -0.697, 0.123, 0.0085), (0.2495, -0.693, 0.124, 0.0080)])


# Waar onder de ring een palmet hangt loopt alleen de middenstrook van de hals over de ring; hij eindigt daar vlak onder met een stomp eind.
KORT = np.concatenate([BAAN[:8], [(0.2510, -0.583, 0.083, 0.035), (0.2720, -0.598, 0.058, 0.020), (0.2905, -0.618, 0.055, 0.0140), (0.2990, -0.642, 0.055, 0.0125), (0.2985, -0.662, 0.054, 0.0180), (0.2910, -0.682, 0.053, 0.0400)]])


def hals_en_tong(kl, reliëf, over, BAAN=BAAN):
    """over = zo veel van het reliëf loopt door op de tong, over de halsring heen."""
    L, R = sn.kromme([(a, 0.0, h) for a, h, _, _ in BAAN], 4)
    N = np.stack([-R[:, 2], np.zeros(len(L)), R[:, 0]], axis=1)
    weg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))])
    bij = weg[::4]
    ring, eind, rol = bij[7], bij[9], len(BAAN) > len(KORT)

    def maat(t, w):
        T, g = np.interp(t, bij, BAAN[:, 2]), np.abs(w)
        vlak = np.clip((t - ring) / (eind - ring), 0, 1)
        blijft = np.interp(t, [ring, eind, bij[13], bij[15]], [1, over, over, 0]) if rol else np.interp(t, [ring, eind], [1, over])
        return T, g, blijft * reliëf(g, ring - t, T if rol else np.maximum(T, 0.087)) + 0.0045 * vlak * np.exp(-((T - g - 0.005) / 0.0070) ** 2)

    def lucht(t, w, h):
        T, g, voor = maat(t, w)
        return np.maximum.reduce([voor - h, h - 0.034, g - T + 0.0015, t - ring])

    def steen_(t, w, h):
        T, g, voor = maat(t, w)
        return np.maximum.reduce([(h - voor) * 0.75, -np.interp(t, bij, BAAN[:, 3]) - h, g - T])
    kl.langs(L, N, lucht, 0.126, 0.0, weg=True)
    kl.langs(L, N, steen_, 0.128, 0.0015)
    if rol:
        kl.worst([(0.262, 0, -0.688), (0.262, 0.086, -0.688)], [0.030, 0.028], 0.002)
        kl.bol((0.2525, 0.106, -0.6815), (0.0085, 0.0200, 0.0085), 0.002)


# Het overhangende blad is een volle bundel lobben om een as die in de console ligt: hoogte, voorkant, plaats van die as (beide uit de as van
# de zuil) en halve breedte.
BUNDEL = np.array([(-0.470, 0.386, 0.345, 0.034), (-0.455, 0.401, 0.352, 0.045), (-0.440, 0.415, 0.360, 0.056), (-0.420, 0.433, 0.372, 0.066), (-0.395, 0.459, 0.388, 0.077), (-0.365, 0.485, 0.404, 0.088), (-0.335, 0.503, 0.414, 0.099),
                   (-0.305, 0.511, 0.420, 0.108), (-0.275, 0.507, 0.420, 0.113), (-0.245, 0.497, 0.420, 0.108), (-0.220, 0.489, 0.420, 0.092), (-0.195, 0.484, 0.420, 0.070), (-0.160, 0.480, 0.420, 0.050)])
LOBBEN = ((0.0, 21.0, -0.466), (41.0, 20.0, -0.444), (83.0, 22.0, -0.402))           # midden en halve breedte in graden (0 = recht naar voren), onderkant


def acanthus(P):
    """Het blad: bovenaan breed, naar onderen toelopend tot een punt die vrij voor de hals hangt. Per helft een halve middenlob, een grote lob
    en een lob op de flank, met diepe slingerende dalen ertussen, fijne nerven erin en elk een eigen ronde punt. In het midden een diepe
    spleet, daaronder een scherpe vouw."""
    a, g, h = P[..., 0], P[..., 1], P[..., 2]
    A, a0, G = (np.interp(h, BUNDEL[:, 0], BUNDEL[:, i]) for i in (1, 2, 3))
    x, y = (a - a0) / (A - a0), g / G
    r = np.maximum(np.hypot(a - a0, g), 1e-5)
    R = r / np.maximum(np.abs(x) ** 2.6 + np.abs(y) ** 2.6, 1e-9) ** (1 / 2.6)
    q = np.degrees(np.arctan2(y, x))
    q = q + 1.5 * np.sin(h * 2 * np.pi / 0.062) * np.clip((q - 6) / 12, 0, 1)
    laag = np.clip((-0.225 - h) / 0.10, 0, 1)                                       # de dalen worden naar onderen dieper
    eind, golf = np.full(h.shape, -0.30), np.zeros(h.shape)
    for midden, half, onder in LOBBEN:
        s = np.abs(q - midden) / half
        eind = np.where(s <= 1, onder + 0.024 * s ** 2.2 + 0.0035 * (1 - np.cos(2 * np.pi * s / 0.72)), eind)
        golf = np.where(s <= 1, (0.004 + 0.013 * laag) * (0.50 - s ** 2.6) - (0.0016 + 0.0024 * laag) * (np.exp(-((s - 0.36) / 0.085) ** 2) + np.exp(-((s - 0.70) / 0.075) ** 2)), golf)
    R = R + golf - 0.0210 * np.exp(-(g / 0.0066) ** 2) * np.clip((-0.250 - h) / 0.02, 0, 1) * np.clip((h + 0.366) / 0.02, 0, 1) + 0.0110 * np.exp(-np.abs(g) / 0.0065) * np.clip((-0.370 - h) / 0.03, 0, 1)
    dik = np.interp(h, [-0.460, -0.410, -0.375, -0.355], [0.014, 0.020, 0.045, 0.200])
    return np.maximum.reduce([(r - R) * 0.7, (R - dik - r) * 0.7, eind - h, h + 0.180])


def op_bundel(graden, h, diep):
    """Plaats op het blad in de richting graden, zo veel onder het oppervlak."""
    A, a0, G = (np.interp(h, BUNDEL[:, 0], BUNDEL[:, i]) for i in (1, 2, 3))
    c, s = math.cos(math.radians(graden)), math.sin(math.radians(graden))
    R = 1 / (abs(c) ** 2.6 + abs(s) ** 2.6) ** (1 / 2.6)
    p = np.array((c * R * (A - a0), s * R * G, 0))
    return np.array((a0, 0, h)) + p * (1 - diep / np.linalg.norm(p))


def kern(P):
    """Achter het blad: het veld tussen de voluutbanden, vlak en terugliggend."""
    a, g, h = P[..., 0], P[..., 1], P[..., 2]
    ra, rg = np.interp(h, RAND[:, 0], RAND[:, 1]), np.interp(h, RAND[:, 0], RAND[:, 2])
    diep = np.interp(h, VELD[:, 0], VELD[:, 1]) - 0.045
    s = np.clip((g - rg + 0.030) / 0.030, 0, 1)
    return np.maximum.reduce([(a - diep - (ra - diep) * s * s * (3 - 2 * s)) * 0.75, g - rg, (boog(a) - h) * 0.85, h + 0.2365])


def bladconsole(kl, BAAN=BAAN):
    kl.vorm((0.15, 0, -0.44), (0.485, 0.20, -0.19), kern, k=0.003)
    hals_en_tong(kl, schulpen, 0.38 if BAAN is not KORT else 0.75, BAAN)
    kl.worst([(a - 0.002, g - 0.0015, h) for h, a, g in RAND[:-1]], [0.0055] * 6 + [0.0060] * 3, 0.0025)
    kl.vorm((0.33, 0, -0.475), (0.530, 0.130, -0.165), acanthus, k=0.0015)
    # bovenaan, tegen de trommel: een knopje tussen twee grote omgerolde krullen met een donker oog; boorgaten in de oksels van de flank
    krul(kl, np.array((0.470, 0.0430, -0.2010)), np.array((0.966, 0.259, 0)), (0, 0, 1), 0.0390, plat=0.70, slagen=1.30, draai=200, diep=0.26)
    kl.bol((0.482, 0, -0.1850), (0.0150, 0.0130, 0.0220), 0.004)
    for graden, h in ((61, -0.268), (62, -0.322), (103, -0.290)):
        kl.worst([op_bundel(graden, h, -0.010), op_bundel(graden, h, 0.014)], [0.0075, 0.0055], 0.002, weg=True)


def schildconsole(kl):
    kl.vorm((0.15, 0, -0.44), (0.485, 0.20, -0.19), schild, k=0.003)
    hals_en_tong(kl, glad, 0.0)
    kl.worst([(a - 0.002, g - 0.0015, h) for h, a, g in RAND[:-1]], [0.0055] * 6 + [0.0060] * 3, 0.0025)
    # rij munten met een gaatje, naar onderen kleiner; het bovenste gaatje heeft geen munt
    for h, r in ((-0.304, 0.0195), (-0.3445, 0.0180), (-0.3795, 0.0150)):
        a = np.interp(h, VELD[:, 0], VELD[:, 1])
        kl.vorm((a - 0.02, 0, h - 0.03), (a + 0.02, 0.03, h + 0.03), lambda P: np.maximum(np.hypot(P[..., 1], P[..., 2] - h) - r, P[..., 0] - np.interp(P[..., 2], VELD[:, 0], VELD[:, 1]) - 0.0050 - 0.0025 * np.clip(np.hypot(P[..., 1], P[..., 2] - h) / r, 0, 1) ** 2), k=0.001)
        kl.worst([(a + 0.03, 0, h), (a - 0.014, 0, h)], [0.44 * r, 0.36 * r], 0.001, weg=True)
    kl.worst([(0.480, 0, -0.262), (0.432, 0, -0.262)], [0.0070, 0.0060], 0.001, weg=True)


def voluut(kl):
    """De brede zijkant van de console: van de lip van het schild over de kop en verder opgerold tot in het oog, met een zwarte kier ertussen."""
    def ver(P):
        Q = P - OOG
        u, v, w = Q @ VU, Q[..., 2], Q @ VN
        return np.hypot(u, v), (np.degrees(np.arctan2(v, u)) + 108) % 360 - 108, w

    def band(P):
        r, q, w = ver(P)
        uit = np.full(r.shape, 1.0)
        for slag in (0, 360):
            ro, ri, top = (np.interp(q + slag, BAND[:, 0], BAND[:, i]) for i in (1, 2, 3))
            s = np.clip((r - ri) / np.maximum(ro - ri, 0.004), 0, 1)
            hol = 0.12 * np.minimum(ro - ri, 0.05) * (np.exp(-((1 - s) / 0.16) ** 2) - np.sin(np.pi * np.clip(s, 0, 1)) - 0.22 * np.cos(2 * np.pi * 3.5 * s) * np.exp(-(s / 0.42) ** 2) * (ro - ri > 0.03))
            uit = np.minimum(uit, np.maximum.reduce([(r - ro) * 0.85, (ri - r) * 0.85, (w - top - hol) * 0.75]))
        return np.maximum.reduce([uit, -0.19 - w, (boog(P[..., 0]) - P[..., 2]) * 0.85])

    def bed(P):
        r, q, w = ver(P)
        ro, top = np.interp(q, BAND[:, 0], BAND[:, 1]), np.interp(q, BAND[:, 0], BAND[:, 3])
        return np.maximum.reduce([(r - ro + 0.008) * 0.85, (w - top + 0.042) * 0.75, -0.19 - w, (boog(P[..., 0]) + 0.004 - P[..., 2]) * 0.85])
    for vorm in (bed, band):
        kl.vorm((0.14, 0.02, -0.45), (0.485, 0.285, -0.20), vorm, k=0.0015)
    kl.bol(OOG + 0.001 * VN, (0.0125, 0.0125, 0.0125), 0.001)
    kl.worst([OOG + 0.03 * VN, OOG + 0.004 * VN], [0.0045, 0.0040], 0.001, weg=True)


# De kop is een masker dat bijna rechtop onder de dekplaat hangt: hoe ver het naar voren komt (g), per hoogte en afstand uit het midden.
MASKER = sn.veld((0, 0.015, 0.030, 0.045, 0.060, 0.075, 0.090, 0.105, 0.120, 0.140, 0.165, 0.195), (-0.420, -0.405, -0.390, -0.370, -0.350, -0.330, -0.305, -0.275, -0.245, -0.215),
                 [(0.380, 0.379, 0.372, 0.350, 0.318, 0.290, 0.274, 0.260, 0.246, 0.226, 0.200, 0.170), (0.392, 0.391, 0.384, 0.366, 0.334, 0.304, 0.284, 0.270, 0.255, 0.234, 0.206, 0.172),
                  (0.403, 0.402, 0.395, 0.381, 0.356, 0.326, 0.304, 0.286, 0.268, 0.246, 0.214, 0.176), (0.410, 0.409, 0.401, 0.387, 0.370, 0.348, 0.326, 0.306, 0.287, 0.260, 0.224, 0.180),
                  (0.409, 0.408, 0.398, 0.384, 0.371, 0.358, 0.343, 0.326, 0.308, 0.278, 0.238, 0.186), (0.404, 0.403, 0.392, 0.378, 0.369, 0.361, 0.350, 0.336, 0.319, 0.290, 0.248, 0.190),
                  (0.397, 0.396, 0.387, 0.374, 0.365, 0.357, 0.347, 0.334, 0.318, 0.290, 0.248, 0.190), (0.388, 0.387, 0.382, 0.372, 0.362, 0.353, 0.342, 0.329, 0.313, 0.286, 0.246, 0.188),
                  (0.376, 0.375, 0.373, 0.368, 0.361, 0.353, 0.343, 0.331, 0.316, 0.290, 0.250, 0.190), (0.362, 0.362, 0.361, 0.360, 0.356, 0.350, 0.342, 0.332, 0.319, 0.294, 0.254, 0.192)], 0.003, (0.006, 0.008))
LIP = ([0, 0.030, 0.048, 0.062, 0.078, 0.095, 0.112, 0.132, 0.155], [-0.404, -0.403, -0.397, -0.386, -0.378, -0.377, -0.386, -0.412, -0.445])                   # onderrand van de bovenlip en de wang


def masker(P):
    a, g, h = P[..., 0], P[..., 1], P[..., 2]
    return np.maximum.reduce([(g - MASKER(a, h)) * 0.7, np.interp(a, *LIP) - h, h + 0.212, 0.20 - g, (a - 0.19)])


def groef(kl, lijn, stralen, diep, k=0.003, n=4):
    """Groef in het gezicht: lijn = (a, h) recht van voren gezien, diep = zo ver ligt het hart van de groef onder het oppervlak."""
    huid = [kl.raak((a, 0.20, h), (0, 1, 0), 0.26) for a, h in sn.kromme([(a, h, 0) for a, h in lijn], n)[0][:, :2]]
    huid = [p - (0, diep, 0) for p in huid if p is not None]
    kl.worst(huid, np.interp(np.linspace(0, 1, len(huid)), np.linspace(0, 1, len(stralen)), stralen), k, weg=True)


def kop(kl):
    """Kop van het dier. Het profiel is het gemiddelde van de twee scherpste zijaanzichten (F65730 en F65731); wat er dwars op zit komt van
    het schuine zicht op F65730. De bek is smal: de mondhoek ligt 5 cm uit het midden."""
    kl.vorm((0, 0.19, -0.45), (0.20, 0.43, -0.20), masker, k=0.022)
    # oog: een diepe voor langs de neusrug tot onder de hoorn; daarin de bol, schuin naar buiten omhoog, met twee leden
    kl.worst([(0.046, 0.3860, -0.2860), (0.062, 0.3690, -0.3030), (0.092, 0.3570, -0.2960), (0.125, 0.3380, -0.2850)], [0.0190, 0.0265, 0.0240, 0.0140], 0.014, weg=True)
    kl.worst([(0.047, 0.3830, -0.3130), (0.054, 0.3800, -0.3370), (0.066, 0.3760, -0.3560)], [0.0160, 0.0125, 0.0060], 0.008, weg=True)
    kl.worst([(0.0580, 0.3380, -0.3160), (0.0840, 0.3310, -0.3040)], [0.0185, 0.0175], 0.003)
    for lid, dik in (([(0.0370, 0.3520, -0.3220), (0.0480, 0.3590, -0.3090), (0.0640, 0.3580, -0.2960), (0.0830, 0.3480, -0.2895), (0.1030, 0.3310, -0.2910)], 0.0050), ([(0.0370, 0.3520, -0.3220), (0.0500, 0.3585, -0.3310), (0.0670, 0.3565, -0.3320), (0.0870, 0.3470, -0.3200), (0.1030, 0.3310, -0.3010)], 0.0054)):
        L = sn.kromme(lid, 5)[0]
        kl.worst(L, np.interp(np.linspace(0, 1, len(L)), [0, 0.25, 0.75, 1], [0.0022, dik, dik, 0.0024]), 0.005)
    # neus: punt en vleugels, met een plooi eromheen; de neusgaten vlak naast het midden
    kl.bol((0, 0.396, -0.355), (0.0250, 0.0190, 0.0165), 0.010)
    kl.bol((0.0410, 0.3760, -0.3760), (0.0230, 0.0250, 0.0205), 0.004)
    # bovenlip: twee kussens
    kl.worst([(0.012, 0.3920, -0.3930), (0.033, 0.3840, -0.3915), (0.053, 0.3620, -0.3870), (0.069, 0.3340, -0.3800)], [0.0125, 0.0135, 0.0115, 0.0065], 0.005)
    groef(kl, [(0.0110, -0.3390), (0.0200, -0.3480), (0.0220, -0.3620), (0.0200, -0.3760), (0.0290, -0.3860)], [0.0030, 0.0052, 0.0056, 0.0050, 0.0028], 0.0022)
    groef(kl, [(0.0240, -0.3510), (0.0410, -0.3500), (0.0590, -0.3570), (0.0670, -0.3720), (0.0700, -0.3860)], [0.0030, 0.0056, 0.0062, 0.0052, 0.0028], 0.0022)
    groef(kl, [(0.0440, -0.3650), (0.0510, -0.3730), (0.0470, -0.3830), (0.0360, -0.3850)], [0.0022, 0.0032, 0.0032, 0.0020], 0.0008, 0.002)
    kl.worst([(0.0130, 0.4220, -0.3730), (0.0190, 0.3920, -0.3680)], [0.0068, 0.0054], 0.001, weg=True)
    groef(kl, [(0, -0.3780), (0, -0.3900), (0, -0.4020)], [0.0030, 0.0052, 0.0052], 0.0020)
    for a, h in ((0.0250, -0.3935), (0.0390, -0.3960), (0.0520, -0.3910)):
        groef(kl, [(a, h), (a + 0.0004, h)], [0.0030, 0.0030], 0.0010, 0.001, 1)
    # onderkaak: kort en massief, met een lip en een kin; en de huid rond de mondhoek, waar de bek van opzij een gat in is
    kl.bol((0, 0.294, -0.428), (0.0570, 0.0500, 0.0600), 0.014)
    kl.bol((0, 0.290, -0.484), (0.0500, 0.0640, 0.0310), 0.012)
    kl.bol((0, 0.334, -0.476), (0.0340, 0.0300, 0.0220), 0.010)
    kl.worst([(0, 0.3560, -0.4590), (0.022, 0.3500, -0.4595), (0.038, 0.3300, -0.4580), (0.047, 0.3050, -0.4570), (0.050, 0.2900, -0.4560)], [0.0085, 0.0085, 0.0080, 0.0070, 0.0050], 0.005)
    kl.worst([(0.0290, 0.3240, -0.4300), (0.0450, 0.3130, -0.4290), (0.1300, 0.3120, -0.4290)], [0.0180, 0.0255, 0.0290], 0.003, weg=True)
    kl.worst([(0, 0.3460, -0.4310), (0.0300, 0.3380, -0.4310), (0.1300, 0.3440, -0.4310)], [0.0200, 0.0215, 0.0230], 0.004, weg=True)
    # geneste plooien om de mondhoek: een rand langs het gat, een groef, en de rand van de wang
    rand = sn.kromme([(0.0560, 0.3260, -0.3910), (0.0580, 0.3030, -0.3930), (0.0560, 0.2880, -0.4060), (0.0520, 0.2820, -0.4270), (0.0490, 0.2840, -0.4480), (0.0470, 0.2960, -0.4610)], 4)[0]
    kl.worst(rand, np.interp(np.linspace(0, 1, len(rand)), [0, 0.2, 0.8, 1], [0.0035, 0.0062, 0.0062, 0.0040]), 0.003)
    om = sn.kromme([(0.0700, 0.3200, -0.3810), (0.0690, 0.2960, -0.3820), (0.0660, 0.2780, -0.3940), (0.0590, 0.2710, -0.4180), (0.0530, 0.2700, -0.4450), (0.0480, 0.2720, -0.4680), (0.0460, 0.2820, -0.4830)], 4)[0]
    kl.worst(om, np.interp(np.linspace(0, 1, len(om)), [0, 0.2, 0.8, 1], [0.0035, 0.0062, 0.0062, 0.0035]), 0.003, weg=True)


def hoorn(kl):
    """Ramshoorn: ligt als een zware wenkbrauw over het voorhoofd, zakt opzij langs de slaap en rolt zich op in een ring tegen de onderrand
    van het blok. Fijne ribbels dwars erover. Erboven een dot krulhaar tot over de lijst van de dekplaat."""
    hart, om, op = np.array((0.2540, 0.3640, -0.2680)), np.array((0.995, -0.10, 0.0)), np.array((0.0, 0.33, 0.944))
    pad = [(0.022, 0.374, -0.294, 0.0110), (0.038, 0.385, -0.281, 0.0170), (0.058, 0.391, -0.266, 0.0220), (0.090, 0.391, -0.2530, 0.0240), (0.128, 0.386, -0.2540, 0.0235), (0.166, 0.376, -0.2690, 0.0220), (0.203, 0.362, -0.2935, 0.0204)]
    pad += [(*(hart + r * (math.cos(q) * om + math.sin(q) * op)), d) for q, r, d in zip(np.radians([-88, -48, -8, 32, 72, 112, 152, 192, 228]), [0.0430, 0.0440, 0.0440, 0.0435, 0.0425, 0.0410, 0.0390, 0.0350, 0.0290], [0.0194, 0.0190, 0.0188, 0.0186, 0.0182, 0.0176, 0.0166, 0.0150, 0.0118])]
    L, _ = sn.kromme([q[:3] for q in pad], 5)
    weg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))])
    dikte = np.interp(np.arange(len(L)) / 5, np.arange(len(pad)), [q[3] for q in pad])

    def vorm(t, w, h):
        return (np.hypot(w, h) - np.interp(t, weg, dikte) * (1 - 0.19 * (0.5 + 0.5 * np.cos(2 * math.pi * t / 0.0120)) ** 2.5)) * 0.9
    kl.worst([(0.0, 0.362, -0.258), (0.045, 0.366, -0.254), (0.100, 0.360, -0.254), (0.150, 0.342, -0.266)], [0.0270, 0.0270, 0.0250, 0.0190], 0.012)
    kl.langs(L, [(0, 1, 0)] * len(L), vorm, 0.031, 0.002)
    kl.worst([(0.0, 0.362, -0.155), (0.100, 0.358, -0.168), (0.145, 0.356, -0.205)], [0.0280, 0.0260, 0.0180], 0.006)
    for a, g, h, s, d in ((0.152, 0.398, -0.2160, 0.026, 250), (0.124, 0.408, -0.1620, 0.033, 100), (0.0400, 0.420, -0.1440, 0.043, 30), (0.0840, 0.416, -0.2100, 0.037, 320), (0, 0.426, -0.2110, 0.043, 180), (0.0840, 0.420, -0.1660, 0.025, 200)):
        n = np.array((a * 1.2, 0.40, (h + 0.19) * 0.9))
        n /= np.linalg.norm(n)
        voet = np.array((a, g, h)) - 0.50 * s * n
        kl.worst([(a * 0.95, 0.350, h), voet - 0.86 * s * n], [0.62 * s, 0.84 * s], 0.001)
        krul(kl, voet, n, (0, 0, 1), s, plat=0.62, slagen=1.30, draai=d, diep=0.25)


def hals(kl):
    kl.vorm((0, 0.08, -0.60), (0.30, 0.36, -0.25), nek, k=0.002)


def plooien(kl):
    """Wat er na de kop nog in de hals wordt gestoken: een diepe haak naast de mondhoek, met daaronder een ronde lob die naar de console
    wijst; en in de holte onder de kaak een knop."""
    q = lambda graden, r, h: np.array((r * math.cos(math.radians(graden)), r * math.sin(math.radians(graden)), h))
    kl.worst([q(84, 0.256, -0.474), q(76, 0.258, -0.480), q(68, 0.258, -0.487), q(62, 0.256, -0.491)], [0.0200, 0.0215, 0.0200, 0.0160], 0.007)
    haak = [kl.raak((0, 0, h), (math.cos(math.radians(g)), math.sin(math.radians(g)), 0), 0.36) for g, h in ((72.3, -0.402), (72.8, -0.419), (72.2, -0.435), (70.4, -0.448), (67.5, -0.4555), (64.5, -0.462), (61.5, -0.4735))]
    for diep in (0.001, 0.007, 0.013):
        kl.worst(sn.kromme([p * (1 - diep / 0.27 * np.array((1, 1, 0))) for p in haak], 4)[0], np.interp(np.linspace(0, 1, 25), [0, 0.1, 0.45, 0.8, 1], [0.0068, 0.0066, 0.0050, 0.0050, 0.0064]), 0.002, weg=True)
    kl.worst(sn.kromme([q(73, 0.250, -0.5200), q(70.5, 0.252, -0.5330), q(68.0, 0.250, -0.5470), q(67.0, 0.244, -0.5610), q(65.0, 0.238, -0.5660), q(63.6, 0.234, -0.5570)], 4)[0], np.interp(np.linspace(0, 1, 21), [0, 0.3, 0.75, 1], [0.0080, 0.0110, 0.0125, 0.0100]), 0.004)
    kl.worst(sn.kromme([q(33.5, 0.246, -0.486), q(31, 0.246, -0.489), q(28.8, 0.246, -0.503), q(29.5, 0.246, -0.518), q(31.4, 0.246, -0.519)], 4)[0], np.linspace(0.0042, 0.0026, 17), 0.003, weg=True)


def hanger(kl):
    """Onder het dier: een gladde tong uit de kaak over de ring, die in een lepel eindigt en opzij uitloopt in een blad met twee omgekrulde
    lobben; dan een klok met plooien en krullen aan de hoeken, een knop en een kleinere klok met blad."""
    S = lambda a, h, uit: (a, math.sqrt(0.250 ** 2 - a * a) + uit, h)                                        # plek op de schacht
    # Eén vel van de kaak over de ring tot in de twee lobben: s = opzij langs de schacht, dikte vanaf de schacht.
    dik = sn.veld((0, 0.012, 0.024, 0.036, 0.050, 0.065, 0.080, 0.100, 0.125), (-0.830, -0.790, -0.757, -0.725, -0.700, -0.680, -0.660, -0.635, -0.605, -0.570, -0.530, -0.480),
                  [(0.020, 0.020, 0.020, 0.022, 0.024, 0.026, 0.028, 0.030, 0.024), (0.022, 0.022, 0.024, 0.026, 0.029, 0.032, 0.035, 0.038, 0.030), (0.026, 0.026, 0.028, 0.030, 0.032, 0.033, 0.033, 0.031, 0.024),
                   (0.034, 0.034, 0.034, 0.035, 0.037, 0.039, 0.040, 0.040, 0.032), (0.058, 0.054, 0.045, 0.041, 0.041, 0.041, 0.040, 0.036, 0.028), (0.065, 0.063, 0.057, 0.050, 0.045, 0.042, 0.039, 0.034, 0.026),
                   (0.069, 0.067, 0.063, 0.057, 0.050, 0.044, 0.040, 0.034, 0.026), (0.069, 0.067, 0.062, 0.056, 0.049, 0.045, 0.042, 0.038, 0.030), (0.066, 0.064, 0.058, 0.051, 0.046, 0.044, 0.042, 0.038, 0.030),
                   (0.060, 0.058, 0.051, 0.044, 0.042, 0.042, 0.042, 0.038, 0.030), (0.055, 0.052, 0.045, 0.040, 0.038, 0.038, 0.038, 0.036, 0.030), (0.052, 0.048, 0.040, 0.034, 0.032, 0.032, 0.032, 0.030, 0.028)], (0.003, 0.003), (0.008, 0.010))
    omtrek = [(-0.050, -0.470), (0.031, -0.470), (0.035, -0.520), (0.043, -0.570), (0.050, -0.605), (0.056, -0.635), (0.064, -0.658), (0.077, -0.674), (0.097, -0.680), (0.115, -0.690), (0.126, -0.707), (0.128, -0.728), (0.120, -0.744), (0.105, -0.750), (0.093, -0.750),
              (0.107, -0.757), (0.123, -0.765), (0.132, -0.782), (0.132, -0.803), (0.122, -0.821), (0.103, -0.829), (0.084, -0.823), (0.073, -0.806), (0.068, -0.782), (0.056, -0.758), (0.038, -0.742), (0.012, -0.736), (-0.050, -0.736)]
    nerven = [[(0.030, -0.655), (0.056, -0.690), (0.082, -0.708), (0.106, -0.716)], [(0.028, -0.690), (0.050, -0.728), (0.074, -0.765), (0.098, -0.794)]]

    def vel(P):
        r, s, h = np.hypot(P[..., 0], P[..., 1]), 0.250 * np.arctan2(P[..., 0], P[..., 1]), P[..., 2]
        D = sn.veelhoek(s, h, omtrek)
        lob = np.clip((s - 0.050) / 0.030, 0, 1) * np.clip((-0.655 - h) / 0.03, 0, 1)
        H = dik(s, h) * (1 - 0.30 * lob) - 0.010 * np.exp(-np.maximum(-D, 0) / 0.0045)
        H = H + lob * (0.0075 * np.exp(-((D + 0.0085) / 0.0050) ** 2) - 0.0050 * np.exp(-((D + 0.0200) / 0.0050) ** 2))         # omgeslagen rand met een holte erachter
        for lijn in nerven:
            L = sn.kromme([(x, y, 0) for x, y in lijn], 16)[0]
            ver = np.min(np.stack([np.hypot(s - x, h - y) for x, y, _ in L]), axis=0)
            H = H - 0.0050 * np.clip((s - 0.026) / 0.022, 0, 1) * np.exp(-(ver / 0.0046) ** 2)
        return np.maximum.reduce([(r - 0.250 - H) * 0.75, D * 0.9, 0.17 - P[..., 1]])
    kl.vorm((0.0, 0.17, -0.85), (0.16, 0.335, -0.47), vel, k=0.004)
    sn.lok(kl, [S(0.032, -0.735, 0.022), S(0.052, -0.768, 0.024), S(0.054, -0.800, 0.020), S(0.046, -0.830, 0.010)], (0.3, 0.95, 0), [(0, 0.012), (0.45, 0.018), (0.8, 0.015), (1, 0.005)], dik=0.012, onder=0.030, strengen=2)

    # klok: drie plooien, onderaan open met een golvende rand
    def klok(P):
        a, g, h = P[..., 0], P[..., 1], P[..., 2]
        W = np.interp(h, [-0.910, -0.885, -0.840, -0.780, -0.700], [0.066, 0.062, 0.047, 0.034, 0.027])
        x = a / W
        G = np.interp(h, [-0.910, -0.860, -0.780, -0.700], [0.326, 0.318, 0.311, 0.300]) - 0.030 * np.clip(x, 0, 1.2) ** 3 - 0.0085 * np.clip((-0.735 - h) / 0.06, 0, 1) * np.exp(-((x - 0.42) / 0.17) ** 2)
        return np.maximum.reduce([(g - G) * 0.8, (a - W) * 0.9, 0.21 - g, h + 0.695, -0.898 - 0.009 * np.cos(x * 2 * np.pi * 0.85) - h])
    kl.vorm((0, 0.20, -0.92), (0.08, 0.34, -0.69), klok, k=0.003)
    kl.bol((0, 0.294, -0.918), (0.0480, 0.0210, 0.0360), 0.003, weg=True)
    krul(kl, S(0.070, -0.8960, 0.012), (0.45, 0.95, 0), (0, 0, 1), 0.0250, plat=0.75, slagen=1.35, draai=170, diep=0.17)
    kl.bol((0, 0.266, -0.944), (0.0260, 0.0240, 0.0170), 0.002)
    kl.worst([(0, 0.2925, -0.9440), (0.0170, 0.2880, -0.9440), (0.0270, 0.2700, -0.9440)], [0.0024, 0.0024, 0.0024], 0.002, weg=True)

    # kleine klok met twee plooien, en opzij een blad met een ronde punt
    def klein(P):
        a, g, h = P[..., 0], P[..., 1], P[..., 2]
        W = np.interp(h, [-1.120, -1.100, -1.060, -1.010, -0.985, -0.968, -0.960], [0.004, 0.012, 0.022, 0.035, 0.034, 0.022, 0.006])
        G = np.interp(h, [-1.120, -1.060, -1.000, -0.975, -0.960], [0.256, 0.276, 0.290, 0.284, 0.268]) - 0.022 * np.clip(a / W, 0, 1.2) ** 2.5 - 0.0075 * np.exp(-(a / 0.0050) ** 2) * np.clip((-0.975 - h) / 0.01, 0, 1)
        return np.maximum.reduce([(g - G) * 0.8, (a - W) * 0.9, 0.21 - g])
    kl.vorm((0, 0.20, -1.125), (0.06, 0.31, -0.95), klein, k=0.002)
    sn.blad(kl, [S(0.024, -1.000, 0.026), S(0.052, -1.024, 0.024), S(0.070, -1.052, 0.018), S(0.070, -1.090, 0.010)], (0.35, 0.95, 0), [(0, 0.012), (0.5, 0.024), (0.85, 0.020), (1, 0.006)], dik=0.010, onder=0.030, bol=0.35, nerf=-0.003, steek=0.030, lob=0.08, diep=0.002, k=0.002)


def tros(kl):
    """Onder de tong van de console hangt een slinger tegen de schacht: twee kelken in elkaar, van onderen hol, en een knop in een krans van
    bladpunten. Naar F65731 (twee zuilen) en F65730."""
    S = lambda g, h, uit: (math.sqrt(0.250 ** 2 - g * g) + uit, g, h)                                        # plek op de schacht

    def kelkje(boven, onder, breed, dik, plooi, golf):
        """breed en dik: halve breedte en dikte op de schacht, van boven naar onderen."""
        H = np.linspace(onder, boven, len(breed))

        def vorm(P):
            r, g, h = np.hypot(P[..., 0], P[..., 1]), P[..., 1], P[..., 2]
            x = g / np.interp(h, H, breed[::-1])
            D = np.interp(h, H, dik[::-1]) * np.sqrt(np.clip(1 - 0.85 * x ** 2, 0.02, 1))
            D = D - plooi * (np.exp(-(x / 0.13) ** 2) + np.exp(-((x - 0.56) / 0.13) ** 2)) * np.clip((boven - h) / 0.03, 0, 1) + 0.0035 * np.exp(-((h - onder - 0.007) / 0.0055) ** 2)
            return np.maximum.reduce([(r - 0.250 - D) * 0.8, (x - 1) * 0.03, 0.235 - r, h - boven, onder - golf * np.cos(x * 2 * np.pi * 0.9) - h])
        kl.vorm((0.20, 0, onder - 0.012), (0.31, 0.075, boven + 0.005), vorm, k=0.002)
        kl.bol(S(0, onder - 0.003, 0.004), (0.74 * dik[-1], 0.76 * breed[-1], 0.0200), 0.002, weg=True)
    kelkje(-0.684, -0.772, (0.024, 0.031, 0.040, 0.046, 0.049), (0.020, 0.026, 0.032, 0.036, 0.037), 0.0020, 0.0)
    kl.worst([S(0.0200, -0.712, 0.050), S(0.0170, -0.728, 0.020), S(0.0130, -0.744, 0.024)], [0.0085, 0.0075, 0.0030], 0.002, weg=True)          # twee donkere kieren onder de rol
    kelkje(-0.762, -0.846, (0.022, 0.034, 0.045, 0.053, 0.056), (0.018, 0.026, 0.034, 0.039, 0.040), 0.0060, 0.0050)
    # knop: een krans van bladpunten over een geschubde bol
    kl.bol(S(0, -0.890, 0.008), (0.0260, 0.0330, 0.0360), 0.002)
    for g, h, uit, breed, eind in ((0, -0.858, 0.024, 0.0150, -0.918), (0.026, -0.856, 0.017, 0.0140, -0.905)):
        sn.blad(kl, [S(0.6 * g, h + 0.014, uit - 0.010), S(g, h, uit), S(1.05 * g, 0.5 * (h + eind), uit + 0.010), S(0.70 * g, eind, uit - 0.002)], (1, 1.6 * g / 0.026 * 0.4, 0), [(0, 0.006), (0.4, breed), (0.7, 0.85 * breed), (1, 0.003)], dik=0.007, onder=0.022, bol=0.5, nerf=-0.002, k=0.001)
    kl.bol(S(0, -0.926, 0.004), (0.0130, 0.0130, 0.0140), 0.003)


def palmet(kl):
    """Op andere zuilen hangt onder de tong een palmet: een steel met aan elke kant twee omgekrulde lobben met een donker oog, en onderaan een
    spits blad. Naar F65730 (zuil recht van voren) en F65729."""
    S = lambda g, h, uit: np.array((math.sqrt(0.250 ** 2 - g * g) + uit, g, h))
    for g, h, r, draai in ((0.0830, -0.7230, 0.0370, 200), (0.0530, -0.7860, 0.0285, 200)):
        n = np.array((math.sqrt(0.250 ** 2 - g * g), g, 0)) / 0.250
        kl.worst(sn.kromme([S(0.004, h - 1.5 * r, 0.010), S(0.40 * g, h - 0.95 * r, 0.018), S(0.85 * g, h - 0.80 * r, 0.016)], 4)[0], np.linspace(0.0080, 0.0130, 9), 0.004)
        krul(kl, S(g, h, 0.006), n, (0, 0, 1), r, plat=0.70, slagen=1.25, draai=draai, diep=0.30)
    sn.blad(kl, [S(0, -0.790, 0.010), S(0, -0.815, 0.020), S(0, -0.842, 0.020), S(0, -0.866, 0.008)], (1, 0, 0), [(0, 0.016), (0.45, 0.034), (0.80, 0.024), (1, 0.003)], dik=0.010, onder=0.026, bol=0.4, nerf=0.003, steek=0.024, lob=0.10, diep=0.002, k=0.002)
    kl.worst([S(0, -0.690, 0.018), S(0, -0.735, 0.026), S(0, -0.790, 0.027), S(0, -0.850, 0.018)], [0.0090, 0.0095, 0.0080, 0.0040], 0.003)


ONTWERP = {"schild": (schildconsole, tros), "blad": (bladconsole, tros), "palmet": (lambda kl: bladconsole(kl, KORT), palmet)}


def kwart(stap, dicht, ontwerp, dier=True):
    kl = Klei((0, 0, ONDER), HOOG, stap)
    kl.vorm((0, 0, -0.67), (0.34, 0.37, -0.19), kelk, k=0)
    kl.vorm((0, 0, -0.60), (0.32, 0.30, -0.29), blad, k=0.0015)
    console, onder = ONTWERP[ontwerp]
    for deel in (hals, console, voluut, kop, hoorn, plooien, hanger, onder) if dier else (console, voluut, onder):
        deel(kl)
    kl.strijk(0.42)
    if dicht:
        kl.dicht(dicht)
    return kl


@sn.bewaar
def beeldwerk(stap=0.0030, doel=40000, dicht=0, ontwerp="schild", muur=False):
    kl = kwart(stap, dicht, ontwerp)
    kl.ook_g(kwart(stap, dicht, ontwerp, False) if muur else None)
    return kl.gaas(doel, gelijk=False)


def strak(seg=48):
    """Blok onder de dekplaat en de twee trommels onder de uitbouw."""
    rand = [(-0.310, -0.384), (0.310, -0.384), (0.310, 0.384), (-0.310, 0.384)]
    lagen = [(-0.222, 0.004), (-0.218, 0.0), (-0.118, 0.0)]
    P = [(a - math.copysign(i, a), g - math.copysign(i, g), h) for h, i in lagen for a, g in rand]
    V = [(4 * r + i, 4 * r + (i + 1) % 4, 4 * r + 4 + (i + 1) % 4, 4 * r + 4 + i) for r in (0, 1) for i in range(4)] + [(3, 2, 1, 0), (8, 9, 10, 11)]
    hart, r = TROMMEL
    trommel = sn.draai([(0, -0.225), (r - 0.004, -0.225), (r, -0.221), (r, -0.118), (0, -0.118)], seg)
    return sn.voeg((P, V), *(([(a + s * hart, g, h) for a, g, h in trommel[0]], trommel[1]) for s in (-1, 1)))


def steen(fijnheid=2, ontwerp="schild", muur=False):
    """(punten, vlakken) in het stelsel van de hal: x dwars op de bogen, y erlangs, z omhoog. 2 = volledig, 1 = lichte kijker, 0 = webmodel.
    muur = voor de muurzuilen: tegen de muur (y < 0) zit geen dier (F65731, F65729)."""
    klei = beeldwerk(doel=31000 if muur else 40000, ontwerp=ontwerp, muur=muur) if fijnheid == 2 else beeldwerk(0.0050, 4800 if muur else 6400, 1, ontwerp, muur)
    return sn.voeg(klei, strak(48 if fijnheid == 2 else 24))
