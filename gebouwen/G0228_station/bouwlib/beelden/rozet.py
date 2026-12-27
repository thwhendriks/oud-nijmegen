"""Rozetten in de hal: de grote en de kleine knop onder het gewelf en het roosje in de boogjes van de gaanderij.

Alle drie naar F65733 (1892). Assen van de knoppen: a en g opzij, h omhoog, nul op de onderkant van de rib. Bij het roosje loopt a langs
de dikte van de muur en g naar het hart van de boog. De knoppen zijn viertallig gelijk: van de grote wordt een kwart gekneed, bij de
kleine wordt elk onderdeel vier keer rondgezet, omdat zijn bladeren schuin tussen de assen staan.
"""
import numpy as np

from ..perron.beeldhouw import Klei
from .gezicht import krul
from .snijwerk import bewaar, kromme, veelhoek, voeg


def _trap(x, a, b):
    """0 bij a, 1 bij b, vloeiend ertussen."""
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _pool(P):
    """Afstand uit de as, hoek in graden en hoogte."""
    return np.hypot(P[..., 0], P[..., 1]), np.degrees(np.arctan2(P[..., 1], P[..., 0])), P[..., 2]


def _drie(x, steek):
    """Een bundel van drie ribben naast elkaar, op steek van elkaar; 0 tot 1."""
    q = x / steek
    return (0.5 + 0.5 * np.cos(2 * np.pi * q)) * (np.abs(q) < 1.5)


@bewaar
def gewelfrozet(doel=26000):
    """Grote knop onder de kruin van een gordel, van boven naar beneden: een schelp van vier lobben die van onderen hol zijn en een
    omgerolde rand hebben, daaronder een ronde schaal met een holte en een brede lip, en een kommetje met een korrelig hart. Ribben
    in bundels van drie lopen over de schelp en van de hals over de lip van de schaal naar het hart. De omtrek is uit twee
    exemplaren op F65733 teruggerekend en komt op 1 cm overeen."""
    kl = Klei((0, 0, -0.798), (0.364, 0.364, 0.300), 0.0028)           # tussen de gordels ligt het gewelf hoger dan in de kruin
    lob = [(0, -0.40), (0.088, -0.40), (0.080, -0.360), (0.079, -0.325), (0.090, -0.290), (0.118, -0.264), (0.156, -0.262), (0.188, -0.290), (0.203, -0.328),
           (0.207, -0.355), (0.214, -0.371), (0.228, -0.377), (0.240, -0.367), (0.244, -0.348), (0.238, -0.322), (0.234, -0.295), (0.236, -0.245), (0.249, -0.190),
           (0.275, -0.130), (0.303, -0.085), (0.314, -0.050), (0.322, 0.0), (0.330, 0.06), (0.330, 0.31), (0, 0.31)]
    schotel = [(0, -0.36), (0.086, -0.36), (0.087, -0.405), (0.100, -0.430), (0.130, -0.453), (0.166, -0.480), (0.202, -0.510), (0.227, -0.535), (0.238, -0.553),
               (0.231, -0.570), (0.216, -0.580), (0.196, -0.584), (0.178, -0.583), (0.168, -0.577), (0.161, -0.563), (0.151, -0.552), (0.136, -0.549), (0.117, -0.556),
               (0.098, -0.569), (0.081, -0.586), (0.068, -0.608), (0.060, -0.635), (0.058, -0.66), (0, -0.66)]
    kom = [(0, -0.63), (0.058, -0.63), (0.069, -0.656), (0.089, -0.674), (0.103, -0.695), (0.110, -0.715), (0.116, -0.728), (0.112, -0.739), (0.100, -0.739),
           (0.092, -0.728), (0.086, -0.713), (0.077, -0.714), (0.068, -0.732), (0.058, -0.748), (0.036, -0.761), (0, -0.766)]

    def schelp(P):
        r, t, h = _pool(P)
        n = np.minimum(t, 90 - t)                                      # hoek uit het hart van een lob
        c, z = 0.143 * np.cos(np.radians(n)), 0.143 * np.sin(np.radians(n))
        vierpas = (c + np.sqrt(np.maximum(0.097 ** 2 - z * z, 1e-4))) / 0.240
        maat = vierpas + (1 - vierpas) * _trap(h, -0.31, -0.07)        # onderaan een vierpas, bovenaan rond
        uit = r / maat
        buiten = _trap(uit - np.interp(h, [-0.36, -0.30, -0.2], [0.226, 0.212, 0.19]), -0.008, 0.012)
        rand = 0.25 + 0.75 * _trap(h, -0.36, -0.26)                    # over de omgerolde rand lopen de ribben uit
        rug, opzij, waaier = (r * np.radians(q) for q in (n, np.abs(n - 22.5), np.abs(t - 45)))
        ribben = np.maximum(_drie(rug, 0.0145), _drie(opzij, 0.0125 + 0.003 * _trap(h, -0.36, -0.10)))
        d = veelhoek(uit, h, lob) * maat - 0.0050 * ribben * buiten * rand
        # tussen twee lobben een waaier van drie ribben, van de hals tot boven
        voor = np.interp(h, [-0.39, -0.355, -0.30, -0.24, -0.165, -0.118, -0.085, -0.05, 0, 0.06], [0.098, 0.128, 0.153, 0.186, 0.236, 0.275, 0.303, 0.314, 0.322, 0.33])
        steek = 0.0125 + 0.0095 * _trap(h, -0.36, -0.10)
        web = np.maximum(r - voor - 0.0085 * _drie(waaier, steek), waaier - 1.45 * steek)
        k = 0.014
        m = np.maximum(k - np.abs(d - web), 0) / k
        d = np.minimum(d, web) - m * m * k / 4
        a, g = np.maximum(P[..., 0], P[..., 1]), np.minimum(P[..., 0], P[..., 1])
        psi = np.arctan2(g, a - 0.105)                                 # de holte van een lob is van binnen geribd als een schelp
        return (d - 0.0030 * np.cos(11 * psi) * (1 - buiten) * _trap(np.hypot(g, a - 0.105), 0.02, 0.05) * (h < -0.2)) * 0.75

    def schaal(P):
        r, t, h = _pool(P)
        q = (t % 22.5) - 11.25                                         # zestien bundels rondom
        steek = np.minimum(0.0145 / np.maximum(r, 0.02), np.radians(7.5))
        ribben = _drie(np.radians(q), steek) * _trap(r, 0.055, 0.075)
        return (veelhoek(r, h, schotel) - 0.0038 * ribben) * 0.85

    def beker(P):
        r, t, h = _pool(P)
        return (veelhoek(r, h, kom) - 0.0030 * np.cos(np.radians(20 * t)) * _trap(r, 0.085, 0.10)) * 0.9

    kl.vorm((0, 0, -0.41), (0.364, 0.364, 0.300), schelp, 0.004)
    kl.vorm((0, 0, -0.67), (0.26, 0.26, -0.35), schaal, 0.005)
    kl.vorm((0, 0, -0.795), (0.13, 0.13, -0.62), beker, 0.005)
    for straal, hoeken, z in ((0.0, (0,), -0.764), (0.025, (45,), -0.762), (0.047, (15, 45, 75), -0.754)):
        for q in np.radians(hoeken):
            kl.bol((straal * np.cos(q), straal * np.sin(q), z), (0.0085,) * 3, 0.004)
    kl.strijk(0.35)
    kl.vierkant()
    return kl.gaas(doel, gelijk=False)


def _plek(hoek, straal, hoog):
    q = np.radians(hoek)
    return np.array([straal * np.cos(q), straal * np.sin(q), hoog])


def _ei(kl, hoek, straal, hoog, maat, k=0.004, weg=False):
    """Ellipsoïde op hoek en straal uit de as; maat = (naar buiten, opzij, omhoog)."""
    c, maat = _plek(hoek, straal, hoog), np.array(maat, float)
    co, si, m = np.cos(np.radians(hoek)), np.sin(np.radians(hoek)), max(maat) + k + 2 * kl.stap

    def d(P):
        x, y, z = np.moveaxis(P - c, -1, 0)
        q = np.stack([x * co + y * si, y * co - x * si, z], axis=-1) / maat
        a, b = np.linalg.norm(q, axis=-1), np.linalg.norm(q / maat, axis=-1)
        return np.where(b > 1e-9, a * (a - 1) / np.maximum(b, 1e-9), -min(maat))
    kl.vorm(c - m, c + m, d, k, weg)


def _rand(kl, draai, punten, dik, k=0.004, weg=False):
    """Opgerolde bladrand door punten (hoek, straal, hoogte); dik = [(deel van de lengte, halve dikte)]."""
    L = kromme([_plek(q + draai, *w) for q, *w in punten], 5)[0]
    kl.worst(L, np.interp(np.linspace(0, 1, len(L)), *zip(*dik)), k, weg)


@bewaar
def gewelfknop(doel=11000):
    """Kleine knop op de kruising van twee diagonalen: de sluitring, een geribde mof met vier bladeren schuin tussen de assen, daartussen
    een laag krulletje op elke as, en onderaan een knop met boorgaten. In elk blad zitten twee diepe holten met een parel, schuin boven
    elkaar met een S-vormige rand ertussen. Eén blad staat op F65733 scherp genoeg; de andere drie zijn hetzelfde blad, een kwart gedraaid."""
    kl = Klei((-0.215, -0.215, -0.510), (0.215, 0.215, 0.140), 0.0025, spiegel=False)
    kern = [(0, 0.16), (0.186, 0.16), (0.190, 0.100), (0.198, 0.086), (0.200, 0.070), (0.194, 0.056), (0.184, 0.050), (0.186, 0.040), (0.184, 0.024), (0.174, 0.014),
            (0.164, 0.012), (0.163, 0.002), (0.150, -0.004), (0.143, -0.030), (0.139, -0.090), (0.137, -0.140), (0.134, -0.190), (0.130, -0.250), (0.120, -0.310),
            (0.100, -0.355), (0.076, -0.385), (0, -0.395)]
    knop = [(0, -0.36), (0.050, -0.36), (0.066, -0.376), (0.080, -0.396), (0.088, -0.420), (0.089, -0.440), (0.080, -0.454), (0.066, -0.455), (0.050, -0.444), (0.032, -0.436),
            (0.024, -0.446), (0.027, -0.460), (0.025, -0.474), (0.016, -0.485), (0, -0.489)]

    def mof(P):
        r, t, h = _pool(P)
        n = np.abs((t % 90) - 47)                                      # hoek uit het hart van het blad
        ribben = (0.5 + 0.5 * np.cos(np.radians(20 * n))) ** 0.6 * (0.55 + 0.75 * _trap(n, 34, 24))
        return (veelhoek(r, h, kern) - 0.0075 * (ribben - 0.5) * _trap(h, -0.25, -0.17) * _trap(h, 0.0, -0.02)) * 0.8

    def bladeren(P):
        r, t, h = _pool(P)
        n = (t % 90) - np.interp(h, [-0.39, -0.35, -0.27], [62, 57, 46])        # naar onderen draait het blad opzij
        half = np.interp(h, [-0.39, -0.355, -0.30, -0.25], [11, 17, 27, 31])
        op = np.interp(h, [-0.400, -0.380, -0.350, -0.300, -0.240, -0.200, -0.178, -0.165], [0.060, 0.120, 0.146, 0.157, 0.159, 0.154, 0.143, 0.120])
        return np.maximum(r - op * (1 - 0.10 * (n / 32) ** 2), r * np.radians(np.abs(n) - half)) * 0.7

    def bloem(P):
        r, t, h = _pool(P)
        lob = np.abs(np.cos(np.radians(5 * (t - 9))))                  # tien blaadjes, met een puntig dal ertussen
        nerf = 0.0022 * np.cos(np.radians(30 * (t - 9)))
        return (veelhoek(r, h, knop) + 0.0100 * (1 - lob ** 0.7) * _trap(r, 0.035, 0.07) - nerf * _trap(r, 0.05, 0.07)) * 0.75
    alles = (-0.215, -0.215), (0.215, 0.215)
    kl.vorm((*alles[0], -0.42), (*alles[1], 0.14), mof, 0)
    kl.vorm((*alles[0], -0.42), (*alles[1], -0.14), bladeren, 0.006)
    kwart = (0, 90, 180, 270)
    for q in kwart:                                                    # op de assen een steel met een krul
        kl.worst([_plek(q, *w) for w in ((0.136, 0.0), (0.137, -0.100), (0.142, -0.200), (0.137, -0.270), (0.112, -0.325))], [0.009, 0.0100, 0.0130, 0.016, 0.020], 0.012)
        krul(kl, _plek(q + 3, 0.096, -0.350), _plek(q + 3, 1, -0.42), (0, 0, 1), 0.056, plat=0.74, slagen=1.35, draai=150, diep=0.24)
    kl.vorm((-0.1, -0.1, -0.51), (0.1, 0.1, -0.35), bloem, 0.004)
    for q in kwart:
        _ei(kl, q + 38, 0.166, -0.230, (0.050, 0.0270, 0.0270), 0.003, weg=True)      # de twee holten in het blad
        _ei(kl, q + 57, 0.160, -0.303, (0.050, 0.0290, 0.0370), 0.003, weg=True)
        for hoek in (15, 75):                                          # boorgat in de oksel, met kleinere erboven
            _ei(kl, q + hoek, 0.140, -0.167, (0.032, 0.0180, 0.0190), 0.003, weg=True)
            _ei(kl, q + hoek, 0.143, -0.052, (0.016, 0.0070, 0.0200), 0.003, weg=True)
            _ei(kl, q + hoek, 0.141, -0.112, (0.017, 0.0085, 0.0180), 0.003, weg=True)
        for hoek in (27, 63):
            _ei(kl, q + hoek, 0.084, -0.398, (0.026, 0.0125, 0.0140), 0.002, weg=True)
        _rand(kl, q, [(13, 0.147, -0.200), (12, 0.146, -0.260), (17, 0.136, -0.325)], [(0, 0.005), (0.5, 0.007), (1, 0.005)], 0.003, weg=True)      # tussen blad en steel
        _rand(kl, q, [(79, 0.147, -0.200), (80, 0.146, -0.260), (77, 0.136, -0.325)], [(0, 0.005), (0.5, 0.007), (1, 0.005)], 0.003, weg=True)
    for q in kwart:
        _rand(kl, q, [(34, 0.125, -0.362), (24, 0.140, -0.325), (19, 0.151, -0.275), (20, 0.156, -0.225), (30, 0.158, -0.197), (41, 0.159, -0.192), (51, 0.158, -0.205),
                      (55, 0.157, -0.232), (50, 0.156, -0.256), (42, 0.155, -0.264), (36, 0.154, -0.283), (38, 0.149, -0.315), (47, 0.140, -0.350)],
              [(0, 0.0040), (0.15, 0.0080), (0.5, 0.0085), (0.8, 0.0070), (1, 0.0040)])
        _rand(kl, q, [(62, 0.140, -0.165), (68, 0.151, -0.205), (73, 0.153, -0.260), (73, 0.148, -0.315), (69, 0.138, -0.350), (59, 0.130, -0.372)], [(0, 0.0040), (0.3, 0.0080), (0.8, 0.0080), (1, 0.0050)])
        _ei(kl, q + 43, 0.134, -0.230, (0.0100,) * 3, 0.002)
        _ei(kl, q + 50, 0.128, -0.298, (0.0100,) * 3, 0.002)
        for hoek in (15, 75):
            _ei(kl, q + hoek, 0.122, -0.167, (0.0095,) * 3, 0.002)
        for hoek in (27, 63):
            _ei(kl, q + hoek, 0.066, -0.398, (0.0070,) * 3, 0.0015)
    kl.strijk(0.35)
    return kl.gaas(doel)


HANGT, HART = 42, (0.102, 0.067)            # de roos: graden voorover, en het hart van zijn achterkant (uit de dagkant, boven de punt van de schouder)


def _roos(doel):
    kl = Klei((0, -0.035, -0.010), (0.084, 0.195, 0.240), 0.0020)
    co, si = np.cos(np.radians(HANGT)), np.sin(np.radians(HANGT))
    omtrek = [(0, -0.170), (0.034, -0.170), (0.034, -0.066), (0.044, -0.052), (0.060, -0.034), (0.070, -0.013), (0.0735, 0.007), (0.0725, 0.018), (0.065, 0.029), (0.052, 0.038),
              (0.037, 0.041), (0.027, 0.037), (0.021, 0.028), (0, 0.027)]

    def eigen(P):                                                      # opzij, omhoog in het vlak van de roos, naar voren
        g, h = P[..., 1] - HART[0], P[..., 2] - HART[1]
        return P[..., 0], g * si + h * co, g * co - h * si

    def blaadjes(P):
        a, b, w = eigen(P)
        r, t = np.hypot(a, b), np.arctan2(a, b)
        diep = np.interp(r, [0.018, 0.034, 0.056, 0.074], [0.003, 0.0075, 0.0100, 0.0115]) * _trap(w, -0.030, 0.0)
        return (veelhoek(r, w, omtrek) + diep * (1 - np.abs(np.cos(8 * t)) ** 0.75)) * 0.75

    def hart(P):
        a, b, w = eigen(P)
        return (np.sqrt(a * a + b * b + ((w - 0.030) * 0.95) ** 2) - 0.0165) * 0.95
    kl.vorm((0, -0.035, -0.01), (0.084, 0.195, 0.24), blaadjes, 0)
    kl.vorm((0, 0.09, -0.01), (0.03, 0.195, 0.095), hart, 0.0015)
    kl.strijk(0.30)
    return kl.gaas(doel, gelijk=False)


def _rol(doel):
    """Liggend rolletje onder de voet van de boog; de bovenste laag houdt op de voorkant met een randje op."""
    kl = Klei((0, -0.035, 0.105), (0.046, 0.165, 0.290), 0.0020)
    g0, h0 = 0.108, 0.166
    neus = [(g0 + r * np.cos(t), h0 + r * np.sin(t)) for r, van, tot in ((0.044, 105, 0), (0.039, -5, -90)) for t in np.radians(np.linspace(van, tot, 12))]
    omtrek = [(-0.03, 0.29), (0.050, 0.29), (0.051, 0.262), (0.056, 0.240), (0.068, 0.222), (0.082, 0.213)] + neus + [(-0.03, h0 - 0.039)]

    def rol(P):
        a, g, h = np.moveaxis(P, -1, 0)
        return np.maximum(veelhoek(g, h, omtrek) - 0.0015 * _trap(a, 0.022, 0.032), a - 0.034) * 0.8
    kl.vorm((0, -0.035, 0.105), (0.046, 0.165, 0.29), rol, 0)
    kl.strijk(0.35)
    return kl.gaas(doel, gelijk=False)


@bewaar
def gaanderijroos(doel=(3400, 900)):
    """Roos met een rolletje erboven, op de punt van de schouder waar het kwartboogje van de gaanderij in de grote boog overgaat (F65733).
    Zestien bolle blaadjes om een knopje. De roos hangt schuin voorover: het knopje ligt op de foto onder het midden en de blaadjes staan
    bovenaan dichter opeen dan onderaan. Assen: langs de dikte van de muur, naar het hart van de boog, omhoog; nul onder aan de punt."""
    return voeg(_roos(doel[0]), _rol(doel[1]))
