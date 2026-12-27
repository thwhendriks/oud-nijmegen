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
from .blok import Blok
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

def _rond(q, h, straal=0.303):
    """Punt op dezelfde halve cirkel als de dekplaat; q = graden vanaf het midden."""
    return straal * math.sin(math.radians(q)), straal * math.cos(math.radians(q)), h


# De plaat langs de zijkant is een dikke band, 25 mm breed en tot 45 mm voor de muur. Boven draait hij met de halve cirkel mee en rolt hij zich in
# bijna twee slagen op. Afgelezen van vijf zichten die op die cirkel zijn uitgerold (F65731 en F65729 links en rechts, F65733 rechts).
KRUL = np.array(_rond(51.5, -0.121))
KRUL_N = np.array(_rond(51.5, 0.0, 1.0))
BAND = [(0.2865, 0.045, -0.385), (0.2865, 0.045, -0.300), (0.2865, 0.046, -0.220), (0.2880, 0.054, -0.190)] + \
    [_rond(*q) for q in ((76.5, -0.1640), (73.0, -0.1390), (68.4, -0.1110), (62.4, -0.0850), (55.6, -0.0700), (49.2, -0.0730), (45.2, -0.0900), (43.8, -0.1150), (44.2, -0.1410), (46.5, -0.1620), (50.4, -0.1720),
                         (54.4, -0.1650), (57.2, -0.1440), (57.9, -0.1180), (56.6, -0.0980), (53.9, -0.0950), (52.6, -0.1070))]
BAND_N = [_rond(q, 0.0, 1.0) for q in (11, 11, 12, 18, 30, 46, 56, 58, 55, 49, 46, 44, 44, 46.5, 50, 54, 57, 58, 57, 54, 53)]
BAND_DIK = (0.0125, 0.0125, 0.0125, 0.0125, 0.0125, 0.0125, 0.0120, 0.0115, 0.0110, 0.0105, 0.0100, 0.0100, 0.0100, 0.0098, 0.0095, 0.0092, 0.0090, 0.0088, 0.0088, 0.0088, 0.0088)
OOR = [(0.236, 0.030, -0.675), (0.238, 0.045, -0.625), (0.248, 0.056, -0.570), (0.268, 0.062, -0.522), (0.294, 0.062, -0.487), (0.320, 0.058, -0.476), (0.337, 0.052, -0.494), (0.334, 0.048, -0.522),
       (0.316, 0.047, -0.531), (0.307, 0.047, -0.514), (0.316, 0.048, -0.503)]


def krulband(kl, diep=0.055, r=0.004):
    """De band van het kader: aan de zijkant recht, boven opgerold en naar het oog toe dunner."""
    n = 5
    L, _ = sn.kromme(BAND, n)
    N = np.array(vloeiend(BAND_N, n), float)
    weg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))])
    dikte = np.interp(np.linspace(0, 1, len(L)), np.linspace(0, 1, len(BAND_DIK)), BAND_DIK)

    def vorm(t, w, h):
        x, y = np.abs(w) - np.interp(t, weg, dikte) + r, np.abs(h + diep / 2) - diep / 2 + r
        return np.hypot(np.maximum(x, 0), np.maximum(y, 0)) + np.minimum(np.maximum(x, y), 0) - r
    kl.langs(L, N, vorm, diep + 0.006, 0.002)


def rol(P):
    """Opgerolde band onder de dekplaat, van de krul tot bij het midden, op dezelfde halve cirkel als de dekplaat. Aan het eind loopt hij wijd uit."""
    a, g, h = P[..., 0], P[..., 1], P[..., 2]
    R, q = np.hypot(a, g), np.degrees(np.arctan2(a, g))
    straal = np.interp(q, [19, 23, 30, 43], [0.050, 0.043, 0.041, 0.047])
    hart = np.interp(q, [19, 43], [-0.090, -0.112])
    x, y = R - 0.287, h - hart
    d, hoek = np.hypot(x, y), np.degrees(np.arctan2(y, x))
    groef = sum(np.exp(-((hoek - m) / 5.5) ** 2) for m in (-62, -36, -10, 16, 42)) * np.clip((q - 24) / 3, 0, 1)
    buis = d - straal + 0.0035 * groef
    hol = np.interp(q, [19, 26, 27], [0.036, 0.024, -0.02])          # holte aan het binneneinde
    return np.maximum.reduce([buis, hol - d, np.radians(19.5 - q) * R, np.radians(q - 43) * R])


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
    # krul: eerst uithollen, dan de band eroverheen
    kl.worst([KRUL - KRUL_N * 0.035, KRUL + KRUL_N * 0.060], [0.048, 0.054], k=0.003, weg=True)
    krulband(kl)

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


# ------------------------------------------------------------------ bladwerk

def uitgerold(P):
    """Voor elk punt van P: de plaats (a, h) op het voorvlak er loodrecht onder, en hoe ver het ervoor ligt."""
    a, g, h = P[..., 0], P[..., 1], P[..., 2]
    A, H, e = a, h, 0.010
    for _ in range(3):
        f = voor(A, H)
        fa, fh = (voor(A + e, H) - voor(A - e, H)) / (2 * e), (voor(A, H + e) - voor(A, H - e)) / (2 * e)
        w = np.sqrt(1 + fa * fa + fh * fh)
        d = (g - f - fa * (a - A) - fh * (h - H)) / w
        A, H = a + d * fa / w, h + d * fh / w
    return A, H, d


def bladrelief():
    """De halve vulling als hoogtekaart: x = afstand tot het midden, y = h, hoogte 0 = het voorvlak. Alles is van het uitgerolde voorvlak
    afgelezen (F65731, met F65729 en F65733 als controle). Het blad vult het hele veld; donker is het alleen waar geboord is."""
    r = Blok((0, -0.66), (0.30, -0.10), 0.0008, -0.100)
    # het acanthusblad dat van de band naar het kader waaiert: brede lobben met hun punt omhoog langs het kader
    r.plaat([(0.095, -0.262), (0.120, -0.248), (0.136, -0.233), (0.152, -0.223), (0.163, -0.229), (0.168, -0.241), (0.180, -0.228), (0.194, -0.216), (0.210, -0.206), (0.219, -0.216), (0.217, -0.236), (0.206, -0.254), (0.205, -0.270),
              (0.224, -0.266), (0.234, -0.246), (0.240, -0.220), (0.250, -0.194), (0.266, -0.186), (0.279, -0.200), (0.282, -0.230), (0.275, -0.257), (0.262, -0.276), (0.253, -0.284), (0.264, -0.284), (0.276, -0.278), (0.284, -0.290), (0.279, -0.308),
              (0.262, -0.320), (0.240, -0.323), (0.222, -0.322), (0.205, -0.345), (0.100, -0.350), (0.080, -0.330)], 0.002, bol=0.005, rond=0.007)
    for lijn, b, d in (([(0.124, -0.276), (0.147, -0.256), (0.167, -0.239)], [.005, .007, .007], [0, .006, .014]), ([(0.128, -0.284), (0.170, -0.272), (0.207, -0.262)], [.005, .008, .008], [0, .007, .014]),
                       ([(0.150, -0.294), (0.205, -0.289), (0.256, -0.284)], [.005, .008, .008], [0, .008, .015])):
        r.vouw(lijn, b, d)
    for lijn, b in (([(0.145, -0.268), (0.180, -0.243), (0.209, -0.214)], .0095), ([(0.180, -0.281), (0.228, -0.272), (0.256, -0.244), (0.266, -0.202)], .0095), ([(0.185, -0.303), (0.236, -0.304), (0.275, -0.291)], .0095), ([(0.128, -0.262), (0.143, -0.246), (0.154, -0.230)], .0080)):
        r.rug(lijn, [b * .5, b, b], [0, -.0050, -.0060])
    # het onderste blad, over de hele breedte uit een stuk: een middennerf schuin naar buiten, drie lobben ernaast, de grote lob over de kraal
    r.plaat([(-0.05, -0.484), (0.030, -0.486), (0.056, -0.478), (0.068, -0.455), (0.080, -0.446), (0.120, -0.447), (0.165, -0.447), (0.206, -0.443), (0.222, -0.449), (0.230, -0.464), (0.226, -0.478), (0.214, -0.487), (0.205, -0.494),
              (0.216, -0.497), (0.229, -0.505), (0.232, -0.520), (0.220, -0.533), (0.202, -0.537), (0.186, -0.537), (0.194, -0.541), (0.205, -0.549), (0.202, -0.563), (0.182, -0.570), (0.164, -0.568), (0.152, -0.564), (0.155, -0.576),
              (0.151, -0.592), (0.136, -0.597), (0.125, -0.588), (0.121, -0.573), (0.114, -0.577), (0.098, -0.587), (0.070, -0.590), (0.043, -0.582), (0.030, -0.567), (0.024, -0.574), (0.010, -0.577), (-0.05, -0.577)], 0.002, bol=0.006, rond=0.007)
    for lijn, b, d in (([(0.112, -0.478), (0.160, -0.487), (0.206, -0.494)], [.004, .007, .008], [0, .004, .010]), ([(0.120, -0.511), (0.156, -0.527), (0.190, -0.538)], [.004, .007, .008], [0, .004, .010]),
                       ([(0.124, -0.540), (0.140, -0.554), (0.153, -0.567)], [.004, .006, .007], [0, .006, .012]), ([(0.083, -0.498), (0.102, -0.534), (0.120, -0.576)], [.005, .007, .008], [.002, .009, .015]),
                       ([(0.060, -0.520), (0.046, -0.547), (0.030, -0.570)], [.006, .007, .008], [.004, .009, .015])):
        r.vouw(lijn, b, d)
    r.rug([(0.078, -0.474), (0.098, -0.502), (0.118, -0.537), (0.137, -0.584)], [.011, .011, .010, .010], [.004, .007, .008, .004])
    for lijn, b in (([(0.120, -0.465), (0.170, -0.466), (0.222, -0.463)], .0110), ([(0.128, -0.500), (0.178, -0.513), (0.224, -0.516)], .0120), ([(0.140, -0.542), (0.170, -0.553), (0.198, -0.556)], .0090), ([(0.078, -0.530), (0.074, -0.560), (0.070, -0.586)], .0170)):
        r.rug(lijn, [b * .5, b, b], [0, -.0055, -.0065])
    for lijn in ([(0.074, -0.535), (0.072, -0.560), (0.070, -0.585)], [(0.140, -0.467), (0.180, -0.466), (0.216, -0.463)], [(0.150, -0.507), (0.190, -0.515), (0.220, -0.516)]):       # nerf over het midden van de holte
        r.rug(lijn, [.0030, .0035, .0030], [0, .0035, .0030])
    r.plaat([(-0.05, -0.570), (0.048, -0.572), (0.060, -0.590), (0.060, -0.608), (0.049, -0.620), (0.037, -0.616), (0.030, -0.628), (0.018, -0.644), (0.0, -0.650), (-0.05, -0.650)], -0.002, bol=0.006, rond=0.006, ver=0.02)
    for lijn, b, d in (([(0.012, -0.585), (0.022, -0.605), (0.034, -0.620)], [.004, .006, .006], [0, .006, .010]),):
        r.vouw(lijn, b, d)
    r.knop((0.0215, -0.553), (0.0200, 0.0165), 0.016, dik=0.018)
    # de voluut: een bladsteel die bij de band begint, omkrult en in een knop eindigt. Een opgerold blad vult de holte bijna helemaal.
    r.plaat([(0.072, -0.345), (0.110, -0.335), (0.200, -0.335), (0.228, -0.350), (0.236, -0.385), (0.222, -0.420), (0.190, -0.434), (0.110, -0.438), (0.072, -0.434)], -0.010, rond=0.006)
    r.boor([(0.106, -0.356), (0.124, -0.353), (0.140, -0.360), (0.150, -0.374), (0.176, -0.381), (0.197, -0.382), (0.206, -0.366), (0.216, -0.363), (0.222, -0.382), (0.218, -0.401), (0.205, -0.414), (0.190, -0.398), (0.162, -0.392), (0.147, -0.401),
             (0.142, -0.416), (0.150, -0.430), (0.152, -0.443), (0.078, -0.443), (0.073, -0.426), (0.085, -0.432), (0.122, -0.432), (0.134, -0.416), (0.137, -0.396), (0.135, -0.378), (0.122, -0.368)])
    r.knop((0.1050, -0.3980), (0.0320, 0.0345), 0.005, draai=-15, hol=0.009, kom=(-0.18, 0.05), wijd=0.72)
    r.knop((0.1695, -0.4140), (0.0255, 0.0195), 0.004)
    r.band([(0.205, -0.340), (0.199, -0.358), (0.193, -0.374)], [0.018, 0.0150, 0.0095], [0.003, -0.001, -0.010])
    r.band([(0.086, -0.334), (0.120, -0.344), (0.158, -0.344), (0.194, -0.342), (0.221, -0.351), (0.235, -0.375), (0.233, -0.402), (0.216, -0.422), (0.187, -0.430), (0.160, -0.428), (0.146, -0.417)],
         [0.015, 0.0145, 0.0140, 0.0160, 0.0170, 0.0145, 0.0125, 0.0115, 0.0105, 0.0095, 0.0075], [.006, .006, .007, .010, .012, .011, .009, .007, .005, .002, -.003], hol=[0, .002, .004, .005, .005, .004, .002, 0], naad=[0, .006, .010, .012, .012])
    r.vouw([(0.148, -0.417), (0.165, -0.417), (0.184, -0.411)], [0.0040, 0.0050, 0.0030], [0.006, 0.014, 0.004])
    # doek boven het gat, dat aan elke kant met een punt langs de band afhangt
    r.plaat([(0.045, -0.274), (0.110, -0.262), (0.110, -0.335), (0.060, -0.345)], -0.006, rond=0.005)
    r.band([(-0.010, -0.288), (0.024, -0.287), (0.048, -0.291), (0.060, -0.303), (0.061, -0.318)], [0.0160, 0.0165, 0.0180, 0.0185, 0.0150], [.005, .005, .005, .004, -.002])
    # het middenblad: een steel met aan elke kant twee brede lobben, die onderaan in een geschulpte rand eindigen
    r.plaat([(-0.05, -0.105), (0.037, -0.105), (0.038, -0.128), (0.030, -0.152), (0.021, -0.174), (0.025, -0.182), (0.040, -0.165), (0.056, -0.149), (0.072, -0.140), (0.086, -0.142), (0.093, -0.155), (0.090, -0.180), (0.083, -0.200), (0.094, -0.206), (0.100, -0.220),
              (0.093, -0.236), (0.077, -0.241), (0.069, -0.252), (0.053, -0.259), (0.036, -0.255), (0.024, -0.262), (0.010, -0.266), (-0.05, -0.262)], 0.009, bol=0.005, rond=0.007, ver=0.02)
    for lijn, b, h in (([(0.0, -0.255), (0.0, -0.200), (0.0, -0.150), (0.0, -0.105)], [.010, .011, .016, .022], [.004, .006, .005, .004]), ([(0.020, -0.244), (0.040, -0.208), (0.059, -0.178), (0.074, -0.152)], [.009, .015, .019, .015], [.002, .006, .009, .008]),
                       ([(0.026, -0.252), (0.056, -0.236), (0.094, -0.221)], [.008, .012, .010], [.001, .005, .003])):
        r.rug(lijn, b, h)
    for lijn, b, d in (([(0.022, -0.176), (0.016, -0.206), (0.008, -0.252)], [.006, .007, .005], [.015, .008, .003]), ([(0.090, -0.202), (0.063, -0.206), (0.038, -0.226), (0.014, -0.254)], [.005, .007, .007, .005], [.010, .010, .007, .003])):
        r.vouw(lijn, b, d)
    # de S-vormige band, bovenaan als een dikke haak om een geboord gat gekruld
    S = [(0.127, -0.205), (0.139, -0.202), (0.142, -0.194), (0.130, -0.188), (0.113, -0.190), (0.099, -0.203), (0.099, -0.224), (0.109, -0.250), (0.110, -0.280), (0.101, -0.310), (0.084, -0.337), (0.071, -0.366), (0.067, -0.400), (0.067, -0.440), (0.074, -0.474), (0.086, -0.505)]
    r.band(S, [0.0120, 0.0135, 0.0150, 0.0150, 0.0145, 0.0135, 0.0145, 0.0155, 0.0160, 0.0155, 0.0145, 0.0130, 0.0120, 0.0115, 0.0115, 0.0090],
         [.008, .012, .016, .018, .018, .018, .017, .015, .013, .012, .012, .012, .012, .012, .012, .004], hol=[0, .001, .002, .002, .002, .002, .002, .002, .002, .002, .001, 0], naad=[.02, .02, .02, .016, .014, .012, .010, .008, .003, .004, .008, .012, .014, .014, .008, 0], aan=-1)
    # het gat in het midden, en de knop eronder met de donkere sikkel
    r.boor([(-0.05, -0.306), (0.028, -0.306), (0.038, -0.322), (0.044, -0.342), (0.052, -0.351), (0.054, -0.372), (0.052, -0.396), (0.050, -0.440), (0.056, -0.462), (0.057, -0.476), (0.036, -0.484), (-0.05, -0.482)])
    r.boor([(0.012, -0.266), (0.036, -0.262), (0.058, -0.264), (0.074, -0.253), (0.092, -0.248), (0.093, -0.262), (0.062, -0.273), (0.036, -0.272)], -0.050, 0.002)
    r.knop((0.0, -0.421), (0.0510, 0.0335), 0.012, dik=0.022)
    for a in (0.015, 0.034):
        r.vouw([(a * .8, -0.392), (a, -0.420), (a * 1.1, -0.452)], [0.0050, 0.0060, 0.0060], [.002, .005, .005])
    for hart, maat, tot in (((0.063, -0.205), (0.0070, 0.0045), -0.012), ((0.108, -0.209), (0.0090, 0.0055), -0.040), ((0.146, -0.320), (0.0160, 0.0105), None), ((0.187, -0.320), (0.0085, 0.0070), -0.040),
                            ((0.063, -0.513), (0.0070, 0.0105), -0.050), ((0.217, -0.256), (0.0140, 0.0110), None)):
        r.boorgat(hart, maat, tot)
    return r.klaar(0.0005)


def grofrelief():
    """Alleen de grote vormen, voor de lichte kijker en het webmodel: van de vouwen en de kleine gaten blijft daar niets over dan ruis."""
    r = Blok((0, -0.66), (0.30, -0.10), 0.0012, -0.045)
    r.plaat([(0.095, -0.262), (0.130, -0.236), (0.165, -0.238), (0.200, -0.206), (0.216, -0.254), (0.242, -0.226), (0.260, -0.190), (0.282, -0.215), (0.268, -0.276), (0.284, -0.297), (0.262, -0.322), (0.205, -0.345), (0.100, -0.350), (0.080, -0.330)], 0.004, bol=0.005)
    for lijn in ([(0.120, -0.274), (0.168, -0.238)], [(0.130, -0.284), (0.218, -0.254)], [(0.150, -0.298), (0.268, -0.278)]):
        r.vouw(lijn, [0.008, 0.014], [0.004, 0.018])
    r.plaat([(-0.05, -0.484), (0.056, -0.478), (0.075, -0.448), (0.222, -0.446), (0.226, -0.476), (0.206, -0.494), (0.231, -0.518), (0.194, -0.540), (0.200, -0.565), (0.154, -0.566), (0.142, -0.596), (0.116, -0.574), (0.070, -0.590),
              (0.040, -0.574), (0.050, -0.605), (0.018, -0.640), (-0.05, -0.645)], 0.005, bol=0.006)
    for lijn in ([(0.110, -0.480), (0.206, -0.494)], [(0.115, -0.508), (0.194, -0.540)], [(0.083, -0.498), (0.116, -0.574)]):
        r.vouw(lijn, [0.008, 0.014], [0.002, 0.014])
    r.plaat([(0.072, -0.345), (0.110, -0.335), (0.200, -0.335), (0.228, -0.350), (0.236, -0.385), (0.222, -0.420), (0.190, -0.440), (0.072, -0.440)], 0.0, rond=0.006)
    r.boor([(0.082, -0.360), (0.200, -0.360), (0.219, -0.380), (0.206, -0.410), (0.156, -0.412), (0.148, -0.436), (0.084, -0.436)])
    r.knop((0.110, -0.398), (0.036, 0.034), 0.004)
    r.band([(0.086, -0.334), (0.158, -0.344), (0.221, -0.351), (0.236, -0.386), (0.216, -0.422), (0.165, -0.428)], [0.016, 0.016, 0.018, 0.016, 0.014, 0.012], [.010, .010, .012, .010, .008, .002])
    r.plaat([(0.0, -0.258), (0.110, -0.250), (0.110, -0.335), (0.0, -0.335)], 0.000, rond=0.005)
    r.plaat([(-0.05, -0.105), (0.037, -0.105), (0.036, -0.135), (0.024, -0.172), (0.056, -0.148), (0.088, -0.140), (0.090, -0.190), (0.098, -0.222), (0.060, -0.262), (-0.05, -0.268)], 0.012, bol=0.008, ver=0.02)
    for lijn, d in (([(0.024, -0.176), (0.010, -0.240)], [0.020, 0.004]), ([(0.092, -0.200), (0.040, -0.228)], [0.016, 0.006]), ([(-0.05, -0.272), (0.050, -0.268), (0.094, -0.246)], [0.022, 0.022, 0.022])):
        r.vouw(lijn, [0.010, 0.010], d)
    r.band([(0.127, -0.205), (0.140, -0.194), (0.113, -0.188), (0.099, -0.206), (0.109, -0.250), (0.110, -0.280), (0.084, -0.337), (0.068, -0.380), (0.067, -0.440), (0.086, -0.505)],
         [0.014, 0.016, 0.017, 0.017, 0.018, 0.018, 0.016, 0.014, 0.014, 0.012], [.010, .018, .020, .020, .018, .016, .014, .014, .014, .004], naad=[.012, .012, .012, .010, .006, .004, .006, .010, .008, 0], aan=-1)
    r.boor([(-0.05, -0.300), (0.036, -0.306), (0.052, -0.350), (0.050, -0.440), (0.054, -0.476), (-0.05, -0.482)])
    r.boor([(0.132, -0.312), (0.160, -0.310), (0.162, -0.330), (0.134, -0.332)])
    r.knop((0.0, -0.421), (0.0510, 0.0335), 0.012, dik=0.022)
    return r.klaar(0.0010)


def bladwerk(kl, grof=False):
    r = grofrelief() if grof else bladrelief()

    def vulling(P):
        A, H, d = uitgerold(P)
        return np.maximum.reduce([(d - r.op(A, H)) * 0.60, (P[..., 0] - 0.284) * 0.9, -0.655 - P[..., 2], P[..., 2] + 0.110])
    kl.vorm((0, 0.0, -0.66), (0.30, 0.44, -0.10), vulling, k=0.0015)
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

def lok(kl, pad, breedte, **vorm):
    """Haarlok over het voorvlak, pad = [(a, h, uit)]."""
    sn.lok(kl, [plek(*q) for q in pad], [richting(*q[:2]) for q in pad], breedte, **vorm)


def leeuw(kl, grof=False):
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

def kop(kl, grof=False):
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
def beeldwerk(soort, stap=0.0022, doel=36000, dicht=0, grof=False):
    kl = Klei((0, -0.028, -0.700), (0.375, 0.440, -0.012), stap)
    kader(kl, 0.130 if soort == "blad" and not grof else 0.085)          # achter het bladwerk ligt de kern dieper, voor de geboorde gaten
    VULLING[soort](kl, grof)
    if soort != "blad":
        kl.strijk(0.45)
    kl.strijk(0.30 if soort != "blad" else 0.15)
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
    stuk = beeldwerk(soort) if fijnheid == 2 else beeldwerk(soort, 0.0040, (1600, 5000)[fijnheid], 2, True)
    return sn.voeg(stuk, dekplaat((12, 16, 40)[fijnheid]))
