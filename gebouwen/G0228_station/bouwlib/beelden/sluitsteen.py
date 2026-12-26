"""Sluitstenen van de vier grote bogen in de hal (B1.5), naar F65731, F65733 en F65729 (1892), ZN36252 en HUA 152535.

De vier stenen hebben hetzelfde kader: een halfronde dekplaat, daaronder een dikke plaat die langs beide kanten omhoog loopt, bovenaan naar
binnen en naar voren oprolt en onderaan als een oor naar buiten slaat. Daartussen zit de vulling: bladwerk (noordelijke rij), een brullende
leeuw (zuidelijke rij, zuidkant) of een kop met krulhaar (zuidelijke rij, noordkant).

Plaatsen zijn met twee foto's gesneden (F65731 en F65733 tonen dezelfde steen van links en van rechts) en daarna op het voorvlak van de
steen uitgerold. De steen hangt sterk voorover: onderaan ligt hij op de kraal van de boog, bovenaan komt hij 0,39 m voor de muur.
Assen: a = langs de muur (gespiegeld om 0), g = uit de muur, h = omhoog, met h = 0 op de bovenkant van de dekplaat (7,85 m boven de vloer).
"""
import math

import numpy as np

from ..perron.beeldhouw import Elders, Klei
from ..perron.leeuw import aangezicht
from . import snijwerk as sn
from .gezicht import gezicht, krul
from .klei import vloeiend

DEK_R, DEK_H = 0.303, 0.040
HELLING_H = (-0.70, -0.65, -0.60, -0.55, -0.47, -0.35, -0.21, -0.13, -0.05, 0.02)
HELLING_G = (0.000, 0.020, 0.040, 0.070, 0.130, 0.205, 0.285, 0.325, 0.350, 0.360)
HALF = 0.335


def voor(a, h):
    """Voorvlak van de steen: halfrond in plattegrond, naar boven toe verder uit de muur."""
    return np.interp(h, HELLING_H, HELLING_G) * np.sqrt(np.clip(1 - (np.abs(a) / HALF) ** 2.2, 0, 1))


def richting(a, h):
    """Richting loodrecht op het voorvlak, naar buiten."""
    e = 0.012
    n = np.array([(voor(a - e, h) - voor(a + e, h)) / (2 * e), 1.0, (voor(a, h - e) - voor(a, h + e)) / (2 * e)])
    return n / np.linalg.norm(n)


def plek(a, h, uit=0.0):
    """Punt op het voorvlak; uit = zoveel ervoor (of erachter)."""
    return np.array([a, float(voor(a, h)), h]) + uit * richting(a, h)


def rank(kl, pad, k=0.003, weg=False, n=5):
    """Ronde stengel over het voorvlak, pad = [(a, h, uit, straal)]."""
    L = np.array(vloeiend(pad, n), float)
    kl.worst([plek(*q[:3]) for q in L], L[:, 3], k, weg)


def loof(kl, pad, breedte, **vorm):
    """Blad over het voorvlak, pad = [(a, h, uit)]."""
    sn.blad(kl, [plek(*q) for q in pad], [richting(*q[:2]) for q in pad], breedte, **vorm)


def gat(kl, a, h, straal, diep, k=0.0015, uit=0.02):
    """Geboord gat, loodrecht op het voorvlak."""
    kl.worst([plek(a, h, uit), plek(a, h, -diep)], [straal * 1.1, straal * 0.85], k, weg=True)


def vinger(kl, pad, breedte, dik=0.012, onder=0.085, hol=0.0025, bol=0.35, k=0.002):
    """Eén vinger van een blad: bol van doorsnee, met een groef over het midden."""
    loof(kl, pad, breedte, dik=dik, onder=onder, bol=bol, nerf=-hol, steek=0.05, lob=0.0, diep=0.0, k=k, wijd=0.16)


# ------------------------------------------------------------------ kader

KRUL = np.array((0.246, 0.194, -0.112))
KRUL_N = np.array((0.79, 0.61, 0.0))              # de krul kijkt schuin naar opzij
BAND = [(0.292, 0.058, -0.385), (0.297, 0.066, -0.340), (0.301, 0.074, -0.260), (0.300, 0.080, -0.180), (0.294, 0.094, -0.118)] + \
    [tuple(KRUL + np.array((KRUL_N[1], -KRUL_N[0], 0.0)) * x + np.array((0, 0, y))) for x, y in sn.spiraal((0, 0), 0.054, 0.011, 38, 1.55, 14, 0.8)]
BAND_N = [(0.20, 0.98, 0.0)] * 3 + [(0.35, 0.94, 0.0), (0.52, 0.85, 0.0)] + [tuple(KRUL_N)] * 15
OOR = [(0.236, 0.030, -0.675), (0.238, 0.045, -0.625), (0.248, 0.056, -0.570), (0.268, 0.062, -0.522), (0.294, 0.062, -0.487), (0.320, 0.058, -0.476), (0.337, 0.052, -0.494), (0.334, 0.048, -0.522),
       (0.316, 0.047, -0.531), (0.307, 0.047, -0.514), (0.316, 0.048, -0.503)]


def rol(P):
    """Opgerolde band onder de dekplaat, van de krul tot bij het midden, op dezelfde halve cirkel als de dekplaat. Aan het eind loopt hij wijd uit."""
    a, g, h = P[..., 0], P[..., 1], P[..., 2]
    R, q = np.hypot(a, g), np.degrees(np.arctan2(a, g))
    straal = np.interp(q, [19, 23, 30, 47], [0.050, 0.043, 0.041, 0.046])
    hart = np.interp(q, [19, 47], [-0.090, -0.108])
    x, y = R - 0.287, h - hart
    d, hoek = np.hypot(x, y), np.degrees(np.arctan2(y, x))
    groef = sum(np.exp(-((hoek - m) / 5.5) ** 2) for m in (-62, -36, -10, 16, 42)) * np.clip((q - 24) / 3, 0, 1)
    buis = d - straal + 0.0035 * groef
    hol = np.interp(q, [19, 26, 27], [0.036, 0.024, -0.02])          # holte aan het binneneinde
    return np.maximum.reduce([buis, hol - d, np.radians(19.5 - q) * R, np.radians(q - 48) * R])


def kader(kl, diep=0.085):
    kern_g = [q - diep for q in HELLING_G]

    def kern(P):                                    # het lijf achter de vulling
        a, g, h = P[..., 0], P[..., 1], P[..., 2]
        f = np.maximum(np.interp(h, HELLING_H, kern_g), 0.012) * np.sqrt(np.clip(1 - (a / 0.262) ** 2.4, 0, 1))
        return np.maximum.reduce([(g - f) * 0.80, (a - 0.292) * 0.95, -0.625 - h, h + 0.018])
    kl.vorm((0, -0.03, -0.72), (0.34, 0.42, 0.0), kern, k=0)

    def flank(P):                                   # vlakke zijkant tegen de muur, achter de band
        a, g, h = P[..., 0], P[..., 1], P[..., 2]
        breed = np.interp(h, [-0.40, -0.38, -0.10, 0.0], [0.285, 0.308, 0.316, 0.303])
        uit = np.interp(h, [-0.40, -0.385, -0.18, -0.10, -0.045], [0.0, 0.035, 0.045, 0.070, 0.115]) - 0.6 * np.maximum(0.292 - a, 0)
        return np.maximum.reduce([a - breed, (g - uit) * 0.85, -0.395 - h, h + 0.018])
    kl.vorm((0.20, -0.03, -0.42), (0.35, 0.16, 0.0), flank, k=0.004)

    kl.vorm((0.05, 0.13, -0.18), (0.30, 0.36, -0.02), rol, k=0.004)
    # krul: eerst het oog uithollen, dan de band eroverheen
    kl.worst([KRUL - KRUL_N * 0.040, KRUL + KRUL_N * 0.050], [0.038, 0.046], k=0.003, weg=True)
    sn.lint(kl, BAND, BAND_N, 0.0085, [0.060, 0.070, 0.075, 0.080, 0.075, 0.066, 0.062, 0.062, 0.062, 0.058])

    # onderste lob: loopt uit in een smalle band over de kraal, met het oor aan de buitenkant
    omtrek = [(0.222, -0.405), (0.246, -0.392), (0.282, -0.396), (0.297, -0.415), (0.299, -0.440), (0.310, -0.462), (0.325, -0.474), (0.331, -0.492), (0.303, -0.496), (0.276, -0.515), (0.254, -0.560),
              (0.246, -0.620), (0.245, -0.682), (0.222, -0.682), (0.218, -0.610), (0.214, -0.540)]

    def lob(P):
        a, g, h = P[..., 0], P[..., 1], P[..., 2]
        f = np.interp(h, [-0.69, -0.62, -0.52, -0.44, -0.39], [0.030, 0.045, 0.064, 0.080, 0.072]) - 0.9 * np.maximum(a - 0.282, 0) ** 1.5
        d = np.maximum(sn.veelhoek(a, h, omtrek), (g - f) * 0.9)
        return np.maximum(d, -0.02 - g)
    kl.vorm((0.17, -0.03, -0.70), (0.375, 0.12, -0.37), lob, k=0.004)
    sn.lint(kl, OOR, [(0.05, 1.0, 0.0)] * len(OOR), 0.0085, [0.05, 0.06, 0.06, 0.06, 0.06, 0.055, 0.05, 0.05])


def onderblad(kl):
    """Uitwaaierend acanthusblad onder de vulling: vijf lobben per kant met een getande rand, de middelste twee hangen over de kraal van de boog."""
    vel = [(0, 0.030), (0.3, 0.062), (0.7, 0.070), (1, 0.030)]
    loof(kl, [(0.070, -0.440, -0.020), (0.110, -0.482, -0.010), (0.150, -0.522, -0.012), (0.178, -0.552, -0.022)], vel, dik=0.010, onder=0.080, bol=0.05, nerf=0.0, steek=0.20, lob=0.0, diep=0.0)      # het vel waar de lobben op liggen
    tand = dict(lob=[(0, 0.0), (0.45, 0.05), (1, 0.30)], steek=0.030, schuin=0.75, diep=0.0030, nerf=0.0022, bol=0.16, onder=0.085, k=0.0035)
    loof(kl, [(0.056, -0.440, -0.010), (0.074, -0.490, 0.006), (0.086, -0.540, 0.012), (0.088, -0.584, 0.004)], [(0, 0.018), (0.35, 0.034), (0.72, 0.046), (0.92, 0.036), (1, 0.014)], dik=0.015, **tand)
    loof(kl, [(0.092, -0.436, -0.012), (0.126, -0.485, 0.003), (0.151, -0.535, 0.007), (0.160, -0.574, -0.003)], [(0, 0.018), (0.4, 0.029), (0.75, 0.034), (0.93, 0.025), (1, 0.008)], dik=0.013, **tand)
    loof(kl, [(0.112, -0.430, -0.013), (0.157, -0.466, 0.000), (0.192, -0.508, 0.004), (0.206, -0.540, -0.006)], [(0, 0.016), (0.4, 0.028), (0.75, 0.032), (0.93, 0.023), (1, 0.007)], dik=0.012, **tand)
    loof(kl, [(0.130, -0.426, -0.014), (0.176, -0.444, -0.003), (0.212, -0.472, 0.001), (0.229, -0.497, -0.008)], [(0, 0.015), (0.4, 0.024), (0.75, 0.027), (0.93, 0.019), (1, 0.006)], dik=0.011, **tand)
    loof(kl, [(0.150, -0.420, -0.018), (0.190, -0.424, -0.009), (0.220, -0.438, -0.006), (0.236, -0.454, -0.012)], [(0, 0.010), (0.4, 0.017), (0.75, 0.019), (0.93, 0.014), (1, 0.005)], dik=0.010, **tand)
    for lijn in ([(0.062, -0.470), (0.070, -0.520), (0.071, -0.565)], [(0.084, -0.478), (0.102, -0.520), (0.108, -0.560)]):       # ribben op de grote lob
        rank(kl, [(a, h, 0.0225, 0.0030) for a, h in lijn], k=0.003, weg=True)
    loof(kl, [(0.0, -0.462, 0.000), (0.0, -0.500, 0.012), (0.0, -0.540, 0.017), (0.0, -0.572, 0.008)], [(0, 0.024), (0.35, 0.037), (0.8, 0.043), (1, 0.030)], dik=0.012, onder=0.070, bol=0.25, nerf=0.0015, steek=0.040, schuin=0.9, lob=0.22, diep=0.004)
    kl.bol(plek(0.021, -0.549, 0.022), (0.0165, 0.0120, 0.0170), k=0.006)
    rank(kl, [(0.0, -0.500, 0.030, 0.0028), (0.0, -0.545, 0.034, 0.0036), (0.0, -0.580, 0.022, 0.0036)], k=0.003, weg=True)
    loof(kl, [(0.0, -0.560, 0.004), (0.0, -0.590, 0.012), (0.0, -0.640, 0.004)], [(0, 0.046), (0.35, 0.062), (0.7, 0.038), (1, 0.003)], dik=0.012, onder=0.060, bol=0.25, nerf=0.003, steek=0.036, schuin=0.8, lob=0.34, diep=0.004)
    gat(kl, 0.066, -0.512, 0.0070, 0.045)
    gat(kl, 0.128, -0.462, 0.0055, 0.030)


def bladwerk(kl):
    onderblad(kl)
    # voluut naast het gat: een blad dat omkrult, met een opgerolde lob en een bolletje erin
    vinger(kl, [(0.078, -0.318, -0.006), (0.112, -0.340, -0.002), (0.150, -0.345, 0.003), (0.192, -0.347, 0.003), (0.222, -0.363, 0.001), (0.231, -0.392, 0.000), (0.218, -0.420, -0.002), (0.190, -0.430, -0.004)],
           [(0, 0.012), (0.3, 0.0165), (0.7, 0.0145), (1, 0.0095)], dik=0.012, hol=0.0035, bol=0.25)
    for x, h, r in ((0.246, -0.372, 0.011), (0.244, -0.402, 0.011), (0.222, -0.345, 0.010)):         # lobjes aan de buitenrand van de krul
        kl.bol(plek(x, h, -0.004), (r, 0.013, r * 1.25), k=0.006)
    kl.bol(plek(0.181, -0.406, -0.004), (0.0185, 0.018, 0.0175), k=0.002)
    krul(kl, plek(0.114, -0.390, -0.008), richting(0.114, -0.390), (0.3, 0.0, 1.0), 0.031, plat=0.62, slagen=1.2, draai=150, diep=0.20)
    vinger(kl, [(0.076, -0.436, -0.016), (0.090, -0.420, -0.004), (0.104, -0.404, 0.000)], [(0, 0.012), (0.5, 0.020), (1, 0.016)], dik=0.012, hol=0.0)
    # S-vormige banden langs het gat, bovenaan naar buiten omgekruld
    vinger(kl, [(0.140, -0.212, -0.002), (0.153, -0.200, 0.003), (0.148, -0.182, 0.008), (0.128, -0.176, 0.012), (0.110, -0.192, 0.011), (0.106, -0.222, 0.010), (0.107, -0.252, 0.011), (0.092, -0.286, 0.012),
                (0.071, -0.312, 0.010), (0.061, -0.345, 0.008), (0.060, -0.400, 0.007), (0.064, -0.446, 0.005), (0.074, -0.490, 0.000)],
           [(0, 0.0110), (0.10, 0.0165), (0.32, 0.0155), (0.50, 0.0165), (0.66, 0.0130), (1, 0.0125)], dik=0.013, hol=0.0035, bol=0.25, k=0.004)
    kl.bol(plek(0.136, -0.203, 0.001), (0.0135, 0.0140, 0.0135), k=0.002)
    # acanthusblad dat van de band naar het kader waaiert: brede lobben die half over elkaar liggen, met een geboord gat ertussen
    loof(kl, [(0.082, -0.318, -0.018), (0.126, -0.300, -0.010), (0.172, -0.288, -0.012), (0.212, -0.280, -0.020)], [(0, 0.024), (0.35, 0.040), (0.75, 0.042), (1, 0.018)], dik=0.010, onder=0.060, bol=0.05, nerf=0.0, steek=0.20, lob=0.0, diep=0.0)
    lob = dict(nerf=0.0026, steek=0.034, schuin=0.8, lob=[(0, 0.0), (0.5, 0.06), (1, 0.24)], diep=0.0028, bol=0.20, onder=0.065, k=0.0035)
    for pad, b in (([(0.114, -0.286, -0.004), (0.140, -0.262, 0.004), (0.164, -0.243, 0.000), (0.182, -0.228, -0.012)], 0.0170),
                   ([(0.120, -0.294, -0.002), (0.160, -0.264, 0.008), (0.198, -0.238, 0.006), (0.230, -0.216, -0.006)], 0.0225),
                   ([(0.122, -0.302, 0.000), (0.168, -0.281, 0.009), (0.212, -0.260, 0.007), (0.250, -0.240, -0.003)], 0.0245),
                   ([(0.120, -0.314, -0.002), (0.168, -0.306, 0.007), (0.214, -0.294, 0.006), (0.254, -0.282, -0.002)], 0.0225),
                   ([(0.140, -0.326, -0.010), (0.182, -0.326, -0.001), (0.222, -0.322, 0.000), (0.254, -0.316, -0.006)], 0.0170)):
        loof(kl, pad, [(0, b * 0.55), (0.35, b * 0.95), (0.70, b), (0.92, b * 0.62), (1, b * 0.18)], dik=0.012, **lob)
    gat(kl, 0.146, -0.324, 0.0105, 0.050)
    for x, h in ((0.158, -0.249), (0.188, -0.260), (0.194, -0.287), (0.190, -0.312)):               # boorgaten in de oksels tussen de lobben
        gat(kl, x, h, 0.0045, 0.030)
    # doek boven het gat, in plooien
    rank(kl, [(0.0, -0.290, 0.012, 0.0195), (0.030, -0.288, 0.010, 0.0190), (0.058, -0.283, 0.006, 0.0175), (0.090, -0.276, 0.002, 0.0150)])
    for a in (0.0, 0.020, 0.040, 0.060):
        rank(kl, [(a * 1.06, -0.267, 0.031 - 0.08 * a, 0.0020), (a, -0.288, 0.0335 - 0.08 * a, 0.0036), (a * 0.92, -0.309, 0.030 - 0.08 * a, 0.0020)], k=0.003, weg=True)
    # ronde knop onder het gat: een blad dat van achter het gat naar voren omkrult, hol van onderen
    kl.bol(plek(0.0, -0.420, 0.000), (0.046, 0.030, 0.034), k=0.006)
    for x, b in ((0.0, 0.019), (0.027, 0.016)):
        vinger(kl, [(x * 0.75, -0.372, -0.030), (x, -0.392, 0.010), (x * 1.08, -0.420, 0.024), (x * 1.0, -0.446, 0.018), (x * 0.9, -0.460, 0.002)], [(0, b * 0.7), (0.4, b), (0.8, b), (1, b * 0.6)], dik=0.012, onder=0.030, k=0.003)
    vinger(kl, [(0.020, -0.486, -0.012), (0.044, -0.462, -0.002), (0.052, -0.430, -0.004)], [(0, 0.010), (0.5, 0.014), (1, 0.006)], dik=0.011)
    gat(kl, 0.0, -0.461, 0.0110, 0.045)
    # blad bovenin: een breed vel met een steel en drie lobben aan elke kant, en de top die naar voren omkrult
    loof(kl, [(0.0, -0.268, -0.002), (0.0, -0.232, 0.010), (0.0, -0.195, 0.010), (0.0, -0.160, 0.000)], [(0, 0.050), (0.3, 0.078), (0.65, 0.076), (1, 0.040)], dik=0.010, onder=0.075, bol=0.10, nerf=0.0, steek=0.20, lob=0.0, diep=0.0)
    vinger(kl, [(0.010, -0.244, 0.014), (0.038, -0.246, 0.012), (0.074, -0.258, -0.002)], [(0, 0.014), (0.5, 0.021), (0.85, 0.018), (1, 0.007)], dik=0.012, k=0.004)
    vinger(kl, [(0.008, -0.236, 0.014), (0.036, -0.219, 0.018), (0.068, -0.213, 0.016), (0.096, -0.222, 0.000)], [(0, 0.016), (0.4, 0.025), (0.8, 0.024), (0.94, 0.016), (1, 0.006)], dik=0.013, k=0.004)
    vinger(kl, [(0.006, -0.225, 0.016), (0.022, -0.188, 0.020), (0.043, -0.162, 0.021), (0.066, -0.150, 0.006)], [(0, 0.016), (0.4, 0.025), (0.8, 0.025), (0.94, 0.018), (1, 0.007)], dik=0.014, k=0.004)
    vinger(kl, [(0.0, -0.268, 0.006), (0.0, -0.220, 0.024), (0.0, -0.170, 0.024), (0.0, -0.118, 0.014)], [(0, 0.012), (0.3, 0.024), (0.7, 0.024), (1, 0.019)], dik=0.014)
    rank(kl, [(0.0, -0.124, 0.018, 0.0110), (0.013, -0.124, 0.015, 0.0110), (0.024, -0.126, 0.004, 0.0100), (0.031, -0.128, -0.010, 0.0085)], k=0.002)
    gat(kl, 0.056, -0.196, 0.0050, 0.020)
    kap(kl)


def kap(kl):
    """Top van het middenblad: een schelp die als een kap naar voren hangt, hol van onderen."""
    kl.worst([(0, 0.315, -0.128), (0, 0.330, -0.098)], [0.020, 0.024], k=0.010)
    kl.bol((0, 0.352, -0.086), (0.062, 0.046, 0.026), k=0.006)
    kl.bol((0, 0.368, -0.112), (0.047, 0.040, 0.022), k=0.004, weg=True)
    for hoek in (0, 26, 50):                              # groeven van de schelp
        q = math.radians(hoek)
        kl.worst([(0.030 * math.sin(q), 0.350 + 0.020 * math.cos(q), -0.0585), (0.060 * math.sin(q) + 0.012 * math.sin(q), 0.352 + 0.050 * math.cos(q), -0.088)], [0.0022, 0.0040], k=0.004, weg=True)


# ------------------------------------------------------------------ brullende leeuw

def lok(kl, pad, breedte, dik=0.016, onder=0.060, strengen=3, k=0.002):
    """Haarlok over het voorvlak: rond van doorsnee, met groeven zodat hij uit strengen bestaat. pad = [(a, h, uit)]."""
    L, _ = sn.kromme([plek(*q) for q in pad], 6)
    N = np.array(vloeiend([richting(*q[:2]) for q in pad], 6), float)
    lang = np.linalg.norm(np.diff(L, axis=0), axis=1).sum()
    ft, fw = np.array(breedte, float).T
    plaats = [0.0] if strengen == 2 else [-0.38, 0.30]

    def vorm(t, w, h):
        b = np.interp(t / lang, ft, fw)
        x = w / np.maximum(b, 1e-4)
        op = np.sqrt(np.clip(1 - np.minimum(np.abs(x), 1) ** 2.4, 0, 1))
        d = np.minimum(dik, 0.9 * b)
        top = d * op - 0.30 * d * sum(np.exp(-((x - m) / 0.13) ** 2) for m in plaats)
        return np.maximum(np.maximum(h - top, -onder - h), np.abs(w) - b) * 0.75
    kl.langs(L, N, vorm, max(fw.max() + dik, onder) + 0.004, k)


def leeuw(kl):
    """Hetzelfde type als de perronleeuw (perron/leeuw.py): zware wenkbrauwen, brede snuit, een blok als onderkaak tussen twee lippen die in
    een U om de kin lopen. Hier staat de muil verder open, en de kop kijkt voorover."""
    # manen, van achter naar voren: buitenste rij, middelste rij, lok langs de slaap, lok langs de kaak
    lok(kl, [(0.176, -0.160, -0.030), (0.214, -0.195, -0.014), (0.236, -0.245, -0.008), (0.232, -0.300, -0.010), (0.220, -0.342, -0.010), (0.232, -0.378, -0.010), (0.250, -0.374, -0.016)],
        [(0, 0.010), (0.25, 0.019), (0.6, 0.023), (0.85, 0.014), (1, 0.004)])
    lok(kl, [(0.122, -0.140, -0.016), (0.160, -0.170, 0.002), (0.178, -0.222, 0.008), (0.166, -0.278, 0.006), (0.158, -0.322, 0.004), (0.174, -0.358, 0.004), (0.198, -0.362, -0.002), (0.204, -0.340, -0.008)],
        [(0, 0.012), (0.2, 0.024), (0.5, 0.027), (0.75, 0.019), (0.9, 0.011), (1, 0.005)], dik=0.020)
    lok(kl, [(0.112, -0.338, -0.020), (0.142, -0.360, 0.000), (0.160, -0.400, 0.008), (0.150, -0.440, 0.006), (0.160, -0.470, 0.004), (0.182, -0.468, -0.004)],
        [(0, 0.012), (0.3, 0.021), (0.6, 0.021), (0.85, 0.012), (1, 0.004)], dik=0.018)
    for pad in ([(0.132, -0.180, -0.026), (0.142, -0.220, -0.010), (0.140, -0.262, -0.004), (0.146, -0.300, -0.008), (0.158, -0.312, -0.014)],
                [(0.196, -0.215, -0.034), (0.206, -0.260, -0.020), (0.196, -0.310, -0.014), (0.190, -0.352, -0.012), (0.202, -0.372, -0.016)],
                [(0.180, -0.372, -0.030), (0.186, -0.402, -0.014), (0.180, -0.430, -0.010), (0.192, -0.446, -0.014)]):
        lok(kl, pad, [(0, 0.008), (0.4, 0.016), (0.75, 0.013), (1, 0.004)], dik=0.014, strengen=2)
    # hoofd
    kl.bol((0, 0.100, -0.360), (0.098, 0.075, 0.150), k=0.010)
    kl.bol((0, 0.205, -0.205), (0.112, 0.055, 0.075), k=0.015)
    kop = Elders(kl, (0, 0.500, 5.575), (0, 0.216, -0.325), 25, 1.06, breed=1.26)      # ogen 0,16 m uit elkaar (HUA 152535)
    aangezicht(kop)
    kop.bol((0.0520, 0.5020, 5.6300), (0.0360, 0.0260, 0.0230), 0.008, draai=20)        # de wenkbrauwen zijn hier zwaarder en de ogen liggen dieper
    kop.worst([(0, 0.5480, 5.6680), (0, 0.5530, 5.6350), (0, 0.5480, 5.6050)], [0.0080, 0.0115, 0.0070], 0.008, weg=True)
    kop.worst([(0.0400, 0.5210, 5.5920), (0.0580, 0.5130, 5.5950), (0.0800, 0.4880, 5.5920)], [0.0110, 0.0160, 0.0110], 0.004, weg=True)
    kop.bol((0.0600, 0.4760, 5.5920), (0.0150, 0.0170, 0.0100), 0.002)
    # muil: holte, lippen in een U, en de onderkaak als een blok ertussen
    kl.worst([(0, 0.215, -0.420), (0, 0.160, -0.440), (0, 0.110, -0.425)], [0.028, 0.034, 0.028], k=0.004, weg=True)
    kl.worst([(0.046, 0.200, -0.412), (0.050, 0.160, -0.436), (0.040, 0.120, -0.425)], [0.018, 0.027, 0.020], k=0.004, weg=True)
    kl.worst([(0.038, 0.185, -0.450), (0.030, 0.165, -0.480)], [0.020, 0.014], k=0.004, weg=True)
    kl.worst([(0.004, 0.2360, -0.3945), (0.026, 0.2345, -0.3950), (0.049, 0.2180, -0.3900), (0.070, 0.1950, -0.3880), (0.081, 0.1750, -0.4020), (0.082, 0.1620, -0.4300), (0.071, 0.1580, -0.4600), (0.055, 0.1600, -0.4870), (0.034, 0.1640, -0.5030)],
             [0.0056, 0.0062, 0.0066, 0.0075, 0.0090, 0.0100, 0.0100, 0.0095, 0.0085], k=0.005)
    kl.worst([(0.066, 0.168, -0.374), (0.089, 0.148, -0.402), (0.091, 0.138, -0.440), (0.075, 0.134, -0.480), (0.046, 0.136, -0.512), (0, 0.138, -0.522)],
             [0.013, 0.0165, 0.0180, 0.0180, 0.0170, 0.0160], k=0.016)                  # wang en kin achter de lip

    def kaak(P):
        x, g, h = np.abs(P[..., 0]), P[..., 1], P[..., 2]
        voorkant = np.interp(h, [-0.525, -0.505, -0.480, -0.450, -0.436, -0.420], [0.158, 0.186, 0.200, 0.200, 0.211, 0.207])
        breed = np.interp(h, [-0.525, -0.505, -0.480, -0.450, -0.434, -0.420], [0.022, 0.030, 0.031, 0.029, 0.034, 0.034])
        q = [x - breed, g - voorkant + 13 * x * x, -0.522 - h, h + 0.426]
        return np.sqrt(sum(np.maximum(v + 0.013, 0) ** 2 for v in q)) - 0.013 + np.minimum(np.maximum.reduce(q) + 0.013, 0)
    kl.vorm((0, 0.060, -0.545), (0.050, 0.235, -0.405), kaak, k=0.003)
    for x, g, r in ((0.0070, 0.200, 0.0072), (0.0205, 0.196, 0.0070)):                 # ondertanden
        kl.worst([(x, g, -0.432), (x, g + 0.001, -0.417)], [r, r * 0.8], k=0.0015)
    kl.worst([(0.0350, 0.2070, -0.3960), (0.0325, 0.1990, -0.4180)], [0.0095, 0.0060], k=0.002)      # hoektand
    # diepe schaduw rond de kaak
    kl.worst([(0.112, 0.160, -0.345), (0.120, 0.140, -0.395), (0.113, 0.125, -0.450), (0.090, 0.112, -0.505), (0.050, 0.108, -0.535)], [0.008, 0.013, 0.015, 0.014, 0.010], k=0.005, weg=True)
    # kroon van grote krullen boven het voorhoofd, en de oren als krullen naast de ogen
    for x, h, uit, r, draai in ((0.0, -0.150, 0.026, 0.037, 90), (0.071, -0.170, 0.024, 0.039, 60), (0.137, -0.196, 0.010, 0.035, 20)):
        krul(kl, plek(x, h, uit), richting(x, h), (0.0, 0.0, 1.0), r, plat=0.62, slagen=1.25, draai=draai, diep=0.19)
    krul(kl, plek(0.150, -0.276, 0.010), richting(0.150, -0.276), (-0.5, 0.0, 1.0), 0.033, plat=0.60, slagen=1.0, draai=200, diep=0.24)
    for x, h, uit, r in ((0.036, -0.186, 0.030, 0.020), (0.102, -0.212, 0.018, 0.021), (0.172, -0.240, -0.004, 0.022)):      # kleine krullen in de tweede rij
        krul(kl, plek(x, h, uit), richting(x, h), (0.3, 0.0, 1.0), r, plat=0.60, slagen=1.1, draai=120, diep=0.20)
    for x, h, r in ((0.040, -0.138, 0.0085), (0.107, -0.170, 0.0085), (0.205, -0.205, 0.0085), (0.136, -0.330, 0.0095), (0.203, -0.300, 0.0085), (0.198, -0.392, 0.0095)):
        gat(kl, x, h, r, 0.055)
    kap(kl)
    kinblad(kl)


def kinblad(kl):
    """Blad onder de kin: links en rechts een omkrullend acanthusblad, in het midden een blad met een omgeslagen punt."""
    loof(kl, [(0.040, -0.520, -0.010), (0.074, -0.552, 0.012), (0.106, -0.580, 0.018), (0.132, -0.598, 0.002)], [(0, 0.020), (0.4, 0.034), (0.75, 0.032), (1, 0.005)],
         dik=0.013, onder=0.070, bol=0.25, nerf=-0.003, steek=0.040, schuin=0.7, lob=0.22, diep=0.005, k=0.003)
    loof(kl, [(0.090, -0.500, -0.012), (0.130, -0.512, 0.008), (0.172, -0.530, 0.012), (0.212, -0.548, -0.002)], [(0, 0.018), (0.4, 0.032), (0.75, 0.028), (1, 0.005)],
         dik=0.013, onder=0.070, bol=0.25, nerf=-0.003, steek=0.040, schuin=0.7, lob=0.22, diep=0.005, k=0.003)
    loof(kl, [(0.112, -0.500, -0.006), (0.142, -0.468, 0.012), (0.176, -0.438, 0.018), (0.210, -0.430, 0.018), (0.229, -0.450, 0.014), (0.222, -0.474, 0.008), (0.204, -0.472, 0.002)],
         [(0, 0.018), (0.3, 0.030), (0.55, 0.028), (0.8, 0.016), (1, 0.008)], dik=0.014, onder=0.070, bol=0.25, nerf=-0.003, steek=0.040, schuin=0.7, lob=0.18, diep=0.004, k=0.003)
    loof(kl, [(0.0, -0.520, -0.004), (0.0, -0.560, 0.022), (0.0, -0.602, 0.036), (0.0, -0.636, 0.026)], [(0, 0.030), (0.4, 0.046), (0.75, 0.040), (1, 0.006)],
         dik=0.014, onder=0.080, bol=0.25, nerf=-0.003, steek=0.044, schuin=0.7, lob=0.22, diep=0.005, k=0.003, tip=0.006)
    for a, h, r in ((0.118, -0.528, 0.0085), (0.052, -0.545, 0.0075), (0.160, -0.488, 0.0075)):
        gat(kl, a, h, r, 0.050)


# ------------------------------------------------------------------ kop met krulhaar

def kop(kl):
    """Menselijk gezicht met een ronde open mond, tussen krullen. Alleen klein te zien op F65731: verhoudingen van de foto, de rest is C."""
    kl.bol((0, 0.110, -0.340), (0.100, 0.080, 0.160), k=0.010)
    hoofd = Elders(kl, (0, 0, 0), (0, 0.212, -0.338), 24, 1.52, breed=1.16)
    gezicht(hoofd, open_=0.030, mond=0.022, wang=1.08, neus=1.1)
    # haar: glad naar voren gekamd, met een rij krulletjes langs het voorhoofd
    hoofd.bol((0, -0.062, 0.060), (0.079, 0.082, 0.064), 0.004)
    for x in (0.0, 0.014, 0.028, 0.042, 0.056):
        hoofd.worst([(x * f, g, h) for f, g, h in ((0.6, 0.000, 0.121), (0.85, 0.017, 0.100), (1.0, 0.0225, 0.078), (1.0, 0.0215, 0.062))], [0.0020, 0.0032, 0.0034, 0.0026], 0.004, weg=True)
    for x, h, r, d in ((0.0, 0.0560, 0.0098, 90), (0.0170, 0.0550, 0.0098, 60), (0.0335, 0.0495, 0.0098, 40), (0.0485, 0.0390, 0.0098, 20), (0.0600, 0.0245, 0.0100, 0), (0.0670, 0.0060, 0.0104, -20)):
        krul(hoofd, (x, 0.0165 - 5.5 * x * x, h), (x * 9, 1, 0.25), (0, 0, 1), r, plat=0.70, draai=d, slagen=1.0, diep=0.26)
    # krullen opzij, in rijen naast het gezicht
    for i, (x, h, r) in enumerate(((0.126, -0.190, 0.0245), (0.170, -0.186, 0.0235), (0.212, -0.200, 0.0210), (0.148, -0.232, 0.0250), (0.194, -0.232, 0.0245), (0.236, -0.244, 0.0200),
                                   (0.140, -0.279, 0.0250), (0.186, -0.280, 0.0250), (0.230, -0.288, 0.0210), (0.138, -0.327, 0.0245), (0.183, -0.328, 0.0245), (0.226, -0.334, 0.0210),
                                   (0.135, -0.373, 0.0240), (0.178, -0.376, 0.0240), (0.218, -0.380, 0.0200), (0.129, -0.418, 0.0235), (0.170, -0.420, 0.0215), (0.118, -0.458, 0.0205))):
        krul(kl, plek(x, h, -0.022 if x > 0.155 else -0.010), richting(x, h), (0, 0, 1), r, draai=(80, 200, 330)[i % 3], slagen=1.35 if i % 2 else -1.35)
    kinblad(kl)


# ------------------------------------------------------------------ samen

VULLING = {"blad": bladwerk, "leeuw": leeuw, "kop": kop}


@sn.bewaar
def beeldwerk(soort, stap=0.0022, doel=36000, dicht=0):
    kl = Klei((0, -0.028, -0.700), (0.375, 0.440, -0.012), stap)
    kader(kl)
    VULLING[soort](kl)
    kl.strijk(0.45)
    kl.strijk(0.30)
    kl.dicht(dicht)
    P, V = kl.gaas(doel, gelijk=False)
    return [(g, a, h) for a, g, h in P], [tuple(reversed(q)) for q in V]


def dekplaat(seg=40):
    """Halfronde dekplaat, tot in de muur."""
    e = 0.004
    ringen = []
    for r, z in ((DEK_R - e, -DEK_H), (DEK_R, -DEK_H + e), (DEK_R, -e), (DEK_R - e, 0.0)):
        ringen.append([(-0.03, -r, z)] + [(r * math.cos(q), r * math.sin(q), z) for q in np.linspace(-math.pi / 2, math.pi / 2, seg + 1)] + [(-0.03, r, z)])
    n = len(ringen[0])
    P = [p for r in ringen for p in r]
    V = [(k * n + i, k * n + i + 1, k * n + n + i + 1, k * n + n + i) for k in range(3) for i in range(n - 1)]
    return P, V + [tuple(range(n))[::-1], tuple(range(3 * n, 4 * n))]


def steen(soort, fijnheid=2):
    """(punten, vlakken): x uit het muurvlak, y langs de muur, z = 0 op de bovenkant van de dekplaat. fijnheid: 2 = volledig, 1 = lichte
    kijker, 0 = webmodel. De lichte uitvoeringen zijn samen niet zwaarder dan de ene steen die er tot december 2026 vier keer hing."""
    stuk = beeldwerk(soort) if fijnheid == 2 else beeldwerk(soort, 0.0040, (1600, 5000)[fijnheid], 2)
    return sn.voeg(stuk, dekplaat((12, 16, 40)[fijnheid]))
