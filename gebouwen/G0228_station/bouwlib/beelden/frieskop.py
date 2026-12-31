"""Kopjes onder de dammen van het boogjesfries (F4): een dier, een man met een platte baret en een vrouw met een kap.

Naar drie kopjes in rode steen aan het perron, van recht onder gefotografeerd (FakirNL, 2020). De foto is teruggerekend op de banden en
de baksteenlagen van de muur eronder, en daarna is de stand van elk hoofd op zijn herkenbare punten gepast (ogen, neus, mond, kin). Elk
kopje is een blokje van 0,11 m breed en twee baksteenlagen hoog (F65728) dat van de voet van de nis naar voren komt, met het gezicht
schuin omlaag. Aan het plein zijn op HUA 152772 dezelfde soorten te zien, te klein om er een portret van te maken.

Assen: a = opzij (rechts voor wie ervoor staat), g = naar voren, met 0 op het veld achter in de nis en 0,12 op de voorkant van de dam,
h = omhoog vanaf de voet van de nis.
"""
import math

import numpy as np

from ..perron.beeldhouw import Elders, Klei
from . import snijwerk as sn
from .gezicht import gezicht

HALF, HOOG, VOOR = 0.0565, 0.128, 0.120      # iets breder dan de dam (0,11 m), zodat de zijkanten niet samenvallen
KLEI = 0.160                                 # zo hoog is er gekneed, zie _af
STAP = 0.0018


class Hoofd(Elders):
    """Een hoofd in zijn eigen stand, in graden: eerst draai (opzij kijken, naar rechts) en rol (scheef houden, naar rechts), daarna knik
    (het geheel voorover)."""

    def __init__(self, klei, plek, draai, knik, rol=0.0, schaal=1.0):
        super().__init__(klei, (0, 0, 0), plek, 0.0, schaal)
        (cd, sd), (ck, sk), (cr, sr) = ((math.cos(math.radians(x)), math.sin(math.radians(x))) for x in (draai, knik, rol))
        self.R = np.array([[cd, -sd, 0], [sd, cd, 0], [0, 0, 1]]) @ np.array([[cr, 0, -sr], [0, 1, 0], [sr, 0, cr]]) @ np.array([[1, 0, 0], [0, ck, -sk], [0, sk, ck]])

    def bol(self, hart, straal, k=0.01, draai=0.0, weg=False):
        c, r = np.array(hart, float), np.array(straal, float)

        def afstand(P):
            k0, k1 = np.linalg.norm((P - c) / r, axis=-1), np.linalg.norm((P - c) / (r * r), axis=-1)
            return np.where(k1 > 1e-9, k0 * (k0 - 1) / np.maximum(k1, 1e-9), -r.min())
        self.vorm(c - r - k - 0.006, c + r + k + 0.006, afstand, k, weg)

    def zet(self, ander, k=0.01):
        """Een stuk klei dat recht vooruit is gekneed, zoals een gezicht."""
        f, o = ander.heel()
        eind = np.array(f.shape) - 1.001

        def afstand(P):
            I = (P - o) / ander.stap
            J = np.clip(I, 0, eind)
            i = J.astype(int)
            t = J - i
            d = sum(f[i[..., 0] + x, i[..., 1] + y, i[..., 2] + z] * np.abs(1 - x - t[..., 0]) * np.abs(1 - y - t[..., 1]) * np.abs(1 - z - t[..., 2])
                    for x in (0, 1) for y in (0, 1) for z in (0, 1))
            return d + ander.stap * np.linalg.norm(I - J, axis=-1)
        self.vorm(o, o + ander.stap * eind, afstand, k)


def _leeg():
    return Klei((-0.0612, -0.0036, -0.0054), (0.0612, 0.1692, 0.1854), STAP, spiegel=False)


def _gezicht(**vorm):
    k = Klei((0, -0.150, -0.150), (0.105, 0.062, 0.110), 0.0032)
    gezicht(k, **vorm)
    return k


def _doos(P, half, rond):
    """Blok met ronde randen; half = halve maten."""
    q = np.abs(P) - np.array(half) + rond
    return np.linalg.norm(np.maximum(q, 0), axis=-1) + np.minimum(q.max(axis=-1), 0) - rond


def _blok(kl, voor, rond=0.004, k=0.0):
    """Het blok achter de kop, met een voorkant die naar boven toe verder uitkomt: voor = [(h, g)]."""
    h, g = np.array(voor).T

    def afstand(P):
        q = np.stack([np.abs(P[..., 0]) - HALF, (P[..., 1] - np.interp(P[..., 2], h, g)) * 0.85, -P[..., 2]]) + rond
        return np.linalg.norm(np.maximum(q, 0), axis=0) + np.minimum(q.max(axis=0), 0) - rond
    kl.vorm((-0.07, -0.01, -0.01), (0.07, 0.17, 0.19), afstand, k)


def _af(kl, doel):
    """Recht afgezaagd: opzij op de breedte van de steen, boven op de voeg met de baksteen. Het gaas zonder het bovenvlak onder de dam.

    Het kopje is gekneed op 0,16 m hoogte, zoals het van recht onder leek. F65728, van opzij genomen, geeft 0,128 m. Daarom gaat het naar
    die hoogte, en loopt het onderaan verder terug tot in het veld: van onderen ziet dat er hetzelfde uit."""
    kl.vorm((-0.07, -0.01, -0.01), (0.07, 0.18, 0.19), lambda P: np.minimum(KLEI - P[..., 2], 0.0585 - np.abs(P[..., 0])), 0, weg=True)
    kl.strijk(0.30)
    P, V = kl.gaas(doel)
    dicht = lambda p: p[2] > KLEI - 0.0022 and p[1] < VOOR - 0.002
    V = [v for v in V if not all(dicht(P[i]) for i in v)]
    P = [(a, g - 0.111 * (KLEI - h), h * HOOG / KLEI) for a, g, h in P]
    nr = {i: n for n, i in enumerate(sorted({i for v in V for i in v}))}
    return [P[i] for i in nr], [tuple(nr[i] for i in v) for v in V]


@sn.bewaar
def vrouw(doel=2200):
    """Lang, ovaal gezicht dat iets naar links kijkt, met een scheiding in het haar, in een kap die langs beide kanten tot op de voet valt."""
    if doel == 2200:
        from . import kraag13
        return kraag13.vorm()
    kl = _leeg()
    # kap: het hele blok, vol en rond, met een opening waar het hoofd los in staat, een omgeslagen rand en plooien tot op de voet
    _blok(kl, ((0.000, 0.025), (0.030, 0.049), (0.060, 0.076), (0.090, 0.104), (0.120, 0.126), (0.140, 0.131), (0.165, 0.126), (0.200, 0.120)), 0.018)
    kap = Hoofd(kl, (0.0035, 0.086, 0.094), -4, 42)
    voor = kap.punt((0, 1, 0)) - kap.naar
    rand = [kl.raak(kap.punt((0.0485 * math.sin(t), -0.02, 0.0625 * math.cos(t))), voor, 0.09) for t in np.radians(np.arange(-150, 151, 15))]
    vouw = [[kl.raak((x, 0, h), (0, 1, 0), 0.16) - (0, 0.0015, 0) for x, h in lijn] for lijn in
            (((-0.046, 0.072), (-0.041, 0.048), (-0.043, 0.004)), ((-0.027, 0.048), (-0.022, 0.034), (-0.027, 0.012)), ((0.048, 0.076), (0.045, 0.048), (0.047, 0.004)), ((0.033, 0.052), (0.030, 0.036), (0.038, 0.012)))]
    kap.vorm((-0.07, -0.05, -0.08), (0.07, 0.09, 0.08), lambda P: np.maximum((np.hypot(P[..., 0] / 0.0465, P[..., 2] / 0.0600) - 1) * 0.045, -0.018 - P[..., 1]), 0.003, weg=True)
    kl.worst(rand, [0.0030 + 0.0025 * math.cos(math.radians(q / 2)) for q in range(-150, 151, 15)], 0.003)
    for lijn in vouw:
        kl.worst(lijn, [0.0045, 0.0060, 0.0055], 0.006)
    hoofd = Hoofd(kl, (-0.0155, 0.0915, 0.1010), -27, 45, -1, 0.53)
    # haar: een bos achter het gezicht, met lokken vanaf de scheiding
    hoofd.bol((0, -0.070, 0.002), (0.076, 0.070, 0.080), 0.008)
    hoofd.zet(_gezicht(lang=1.06, wang=1.10, neus=1.0, mond=0.018, frons=-0.005), 0.005)
    for s in (-1, 1):
        hoofd.worst([(s * 0.004, 0.006, 0.066), (s * 0.034, 0.000, 0.055), (s * 0.060, -0.018, 0.024), (s * 0.071, -0.030, -0.026), (s * 0.068, -0.030, -0.080), (s * 0.058, -0.030, -0.124)],
                    [0.009, 0.012, 0.0125, 0.0125, 0.012, 0.008], 0.003)
        hoofd.worst([(s * 0.004, -0.016, 0.078), (s * 0.042, -0.022, 0.062), (s * 0.074, -0.042, 0.022), (s * 0.084, -0.052, -0.036), (s * 0.080, -0.050, -0.104)],
                    [0.009, 0.012, 0.0125, 0.013, 0.009], 0.003)
    # hals en borst: laag, zodat de kin vrij blijft
    kl.worst([(-0.004, 0.030, 0.040), (-0.006, 0.052, 0.076)], [0.016, 0.017], 0.006)
    kl.bol((0.006, 0.034, 0.000), (0.025, 0.0300, 0.0170), 0.002, weg=True)
    return _af(kl, doel)


@sn.bewaar
def man(doel=2200):
    """Man die naar rechts kijkt, met een platte baret tot op de wenkbrauwen, golvend haar en een brede kraag."""
    if doel == 2200:
        from . import kraag12
        return kraag12.vorm()
    kl = _leeg()
    hoofd = Hoofd(kl, (0.027, 0.092, 0.106), 32, 39, 5, 0.62)
    hoofd.bol((0, -0.080, 0.005), (0.074, 0.090, 0.075), 0.010)
    hoofd.zet(_gezicht(lang=1.0, wang=0.80, neus=1.35, mond=0.022, frons=0.003), 0.005)
    # haar: vier lokken die samen golven, van onder de baret tot op de kraag
    kl.bol((-0.030, 0.052, 0.094), (0.030, 0.024, 0.034), 0.006)
    for i in range(4):
        a, g = -0.0490 + 0.0125 * i, 0.0035 * i
        kl.worst([(a + 0.004, 0.080 + g, 0.122), (a - 0.002, 0.081 + g, 0.112), (a + 0.004, 0.077 + g, 0.101), (a + 0.004, 0.071 + g, 0.092), (a - 0.003, 0.066 + g, 0.083), (a - 0.002, 0.060 + g, 0.074), (a - 0.009, 0.057 + g, 0.068)],
                 [0.0078, 0.0080, 0.0076, 0.0078, 0.0080, 0.0070, 0.0050], 0.0012)
    kl.vorm((-0.07, -0.01, 0.09), (0.07, 0.17, 0.19), lambda P: 0.122 - P[..., 2], 0, weg=True)
    # baret: een smalle band om het hoofd, met daarop de platte, brede bol met een paar plooien
    band = Hoofd(kl, (0.004, 0.064, 0.117), 0, 0, 5)
    band.vorm((-0.07, -0.08, -0.03), (0.07, 0.08, 0.03), lambda P: _doos(np.stack([P[..., 0], P[..., 1] + 0.012 * (P[..., 0] / 0.05) ** 2, P[..., 2]], axis=-1), (0.049, 0.050, 0.0085), 0.005), 0.001)
    baret = Hoofd(kl, (0.000, 0.066, 0.1425), 0, 0, 5)

    def muts(P):
        x = P[..., 0]
        q = np.stack([x, P[..., 1] + 0.0045 * np.exp(-((x + 0.012) / 0.0045) ** 2) + 0.012 * np.abs(x / 0.055) ** 3, P[..., 2] + 0.0010 * np.cos(x / 0.0085)], axis=-1)
        return _doos(q, (0.0535, 0.0600, 0.0185), 0.0110) * 0.9
    baret.vorm((-0.07, -0.08, -0.03), (0.07, 0.08, 0.03), muts, 0.001)
    # hals, kraag en blok
    kl.worst([(0.008, 0.030, 0.050), (0.012, 0.050, 0.076)], [0.014, 0.017], 0.006)
    _blok(kl, ((0.000, 0.025), (0.040, 0.044), (0.055, 0.044), (0.070, 0.036), (0.120, 0.060), (0.200, 0.070)), 0.004, 0.004)
    kl.worst([(-0.058, 0.034, 0.056), (-0.036, 0.045, 0.053), (-0.010, 0.050, 0.046), (0.014, 0.051, 0.044), (0.038, 0.046, 0.050), (0.058, 0.036, 0.056)], [0.0095, 0.0105, 0.0100, 0.0100, 0.0105, 0.0095], 0.002)
    kl.bol((0.012, 0.036, -0.002), (0.030, 0.0145, 0.0115), 0.002, weg=True)
    return _af(kl, doel)


@sn.bewaar
def dier(doel=2200):
    """Dier met grote oren, bolle wenkbrauwen en een spitse snuit, scheef gehouden. De voorpoten staan aan weerszijden van een holle voet."""
    kl = _leeg()
    _blok(kl, ((0.000, 0.025), (0.030, 0.042), (0.050, 0.042), (0.090, 0.054), (0.130, 0.092), (0.200, 0.108)), 0.004)
    for s in (-1, 1):                                                                                                 # voorpoten
        kl.worst([(s * 0.046, 0.066, 0.104), (s * 0.044, 0.062, 0.078), (s * 0.044, 0.056, 0.050), (s * 0.043, 0.049, 0.036)], [0.018, 0.0165, 0.0135, 0.0115], 0.008)
        kl.bol((s * 0.0425, 0.054, 0.030), (0.0135, 0.0170, 0.0100), 0.004)
        for t in (-0.0045, 0.0045):
            kl.worst([(s * 0.0425 + t, 0.074, 0.034), (s * 0.0425 + t, 0.062, 0.021)], [0.0018, 0.0018], 0.001, weg=True)
    kop = Hoofd(kl, (-0.010, 0.103, 0.118), -23, 43, -11)
    kop.bol((0, -0.018, 0.000), (0.041, 0.036, 0.034), 0.010)                                                         # schedel
    kop.bol((0, 0.002, 0.018), (0.027, 0.018, 0.018), 0.010)                                                          # voorhoofd
    kop.worst([(0, 0.006, -0.002), (-0.001, 0.025, -0.022), (-0.004, 0.036, -0.042)], [0.0200, 0.0130, 0.0085], 0.008)      # snuit
    kop.bol((-0.005, 0.041, -0.048), (0.0080, 0.0070, 0.0065), 0.003)                                                 # neus
    kop.worst([(0, 0.000, -0.030), (-0.003, 0.020, -0.047)], [0.0120, 0.0065], 0.004)                                 # onderkaak
    for s in (-1, 1):
        kop.bol((s * 0.025, -0.004, -0.014), (0.0170, 0.0190, 0.0170), 0.012)                                         # wang
        kop.bol((s * 0.0190, 0.0170, -0.0010), (0.0080, 0.0095, 0.0060), 0.003, weg=True)                             # oogkas
        kop.bol((s * 0.0185, 0.0110, -0.0010), (0.0056, 0.0056, 0.0046), 0.001)
        kop.worst([(s * 0.006, 0.0225, 0.009), (s * 0.020, 0.0195, 0.0125), (s * 0.034, 0.0070, 0.0080)], [0.0055, 0.0070, 0.0045], 0.004)      # wenkbrauw
        kop.worst([(s * 0.006, 0.040, -0.040), (s * 0.014, 0.024, -0.030), (s * 0.022, 0.010, -0.027)], [0.0020, 0.0026, 0.0018], 0.002, weg=True)      # bek
        kop.worst([(s * 0.028, -0.008, 0.020), (s * 0.041, -0.004, 0.030), (s * 0.048, -0.005, 0.038)], [0.013, 0.0145, 0.0090], 0.005)      # oor
        kop.bol((0.0430 if s > 0 else -0.0365, 0.011 + 0.002 * (s < 0), 0.028), (0.0088, 0.0130, 0.0115), 0.002, weg=True)
    kl.bol((0.002, 0.040, 0.004), (0.027, 0.026, 0.030), 0.004, weg=True)
    return _af(kl, doel)


# Welk kopje waar zat, is aan het plein niet te zien en aan het perron maar op drie plekken. Een vaste reeks waarin nooit twee dezelfde
# naast elkaar komen. 1 = het spiegelbeeld: er staan maar drie kopjes goed genoeg op de foto om na te maken.
REEKS = ((dier, 0), (man, 0), (vrouw, 0), (dier, 1), (man, 1), (vrouw, 1), (man, 0), (dier, 0), (vrouw, 1), (man, 1), (dier, 1), (vrouw, 0))


def kopje(nr):
    """Naam en gaas van het zoveelste kopje: (naam, maak). maak() geeft punten met x naar links voor wie ervoor staat, y naar voren en z
    omhoog, met de oorsprong onder het hart van de dam op het veld achter in de nis."""
    soort, spiegel = REEKS[nr % len(REEKS)]

    def maak():
        P, V = soort()
        return ([(a, g, h) for a, g, h in P], V) if spiegel else ([(-a, g, h) for a, g, h in P], [v[::-1] for v in V])
    return f"frieskop_{soort.__name__}" + ("_spiegel" if spiegel else ""), maak
