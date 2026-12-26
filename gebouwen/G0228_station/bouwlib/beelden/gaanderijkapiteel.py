"""Kapiteel van de gaanderijzuiltjes (B1.3), naar F65733 (1892).

Boven is het kapiteel zo breed als de muur die erop staat: 0,50 m langs de muur en 0,29 m dwars erop. Op elke korte kant zit een kop met
een open muil. Uit de muil komen twee banden die onder de kin samenlopen en gespreid op de halsring staan. Op de lange kanten een voluut
met bladwerk; die staat op de foto alleen schuin (betrouwbaarheid C).

De plaatsen van neus, ogen, muil, sleuven, krullen en banden zijn van de foto teruggerekend naar meters.
Assen: a = dwars op de muur, g = langs de muur, h = omhoog, met h = 0 op de bovenkant van de dekplaat.
"""
import math

import numpy as np

from ..perron.beeldhouw import Klei
from . import snijwerk as sn

HOOG = 0.380
DEK = (0.254, 0.148, 0.0275)         # halve maat langs de muur, dwars op de muur, en de dikte
HALS = 0.110
KANT = 1


def dekplaat(rand=True):
    g, a, d = DEK
    v = 0.004
    if not rand:
        return ([(x * g, y * a, z) for z in (-d, 0) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                [(3, 2, 1, 0)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)])
    P = [(x * (g - e), y * (a - e), z) for z, e in ((-d, v), (-d + v, 0), (-v / 2, 0), (0, v / 2)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    V = [(3, 2, 1, 0), (12, 13, 14, 15)] + [(4 * r + i, 4 * r + (i + 1) % 4, 4 * r + 4 + (i + 1) % 4, 4 * r + 4 + i) for r in range(3) for i in range(4)]
    return P, V


def halsring(seg=56):
    """Wrong op de schacht, met een richeltje erboven."""
    prof = [(0.117, -0.3815), (0.1230, -0.3800), (0.1300, -0.3775), (0.1345, -0.3715), (0.1350, -0.3655), (0.1320, -0.3605), (0.1265, -0.3585),
            (0.1262, -0.3560), (0.1215, -0.3530), (0.1000, -0.3500)]
    return sn.draai(prof if seg > 10 else [prof[0], prof[3], prof[5], prof[9]], seg)


@sn.bewaar
def beeldwerk(stap=0.0013, doel=28000, dicht=0):
    """De gebeeldhouwde kelk tussen dekplaat en halsring. dicht = gaten dichtsmeren (Klei.dicht), voor een lichte uitvoering."""
    kl = Klei((0, 0, -0.366), (0.156, 0.264, -0.018), stap)
    zz, aa, gg, mm = np.array([(-0.38, .112, .112, 2.0), (-0.33, .108, .108, 2.0), (-0.29, .107, .108, 2.2), (-0.25, .108, .114, 2.8), (-0.20, .110, .126, 3.4),
                               (-0.15, .112, .148, 4.0), (-0.10, .116, .176, 4.6), (-0.06, .121, .204, 5.2), (-0.0275, .128, .226, 6.0), (0.0, .13, .23, 6.0)]).T
    klem = lambda x, a, b: np.clip((x - a) / (b - a), 0, 1)

    def kelk(P):
        a, g, h = P[..., 0], P[..., 1], P[..., 2]
        m, ra, rg = np.interp(h, zz, mm), np.interp(h, zz, aa), np.interp(h, zz, gg)
        q = ((np.abs(a) / ra) ** m + (np.abs(g) / rg) ** m) ** (1 / m)
        return np.maximum((q - 1) * np.minimum(ra, rg) * 0.9, h + 0.022)
    kl.vorm((0, 0, -0.38), (0.16, 0.27, 0), kelk, k=0)

    # --- kop, en daaronder de muil: een gladde schuine holte die aan de onderkant in de hals overgaat
    kl.bol((0, 0.176, -0.088), (0.098, 0.052, 0.058), k=0.025)
    kl.bol((0.066, 0.172, -0.140), (0.036, 0.034, 0.040), k=0.02)
    binnen = lambda a, h: 0.111 + 0.017 * np.minimum(np.abs(a) / 0.07, 1.2) ** 2 + 0.16 * np.maximum(h + 0.248, 0) + 0.08 * np.minimum(h + 0.248, 0)
    muil = lambda a, h: ((np.abs(a) / 0.0750) ** 2.3 + (np.abs(h + 0.224) / np.where(h > -0.224, 0.064, 0.072)) ** 2.3) ** (1 / 2.3)
    kl.vorm((0, 0.06, -0.30), (0.085, 0.264, -0.150), lambda P: np.maximum((muil(P[..., 0], P[..., 2]) - 1) * 0.062, binnen(P[..., 0], P[..., 2]) - P[..., 1]), k=0.003, weg=True)
    kl.vorm((0, 0.05, -0.30), (0.085, 0.20, -0.150), lambda P: np.maximum((muil(P[..., 0], P[..., 2]) - 1.12) * 0.062, (P[..., 1] - binnen(P[..., 0], P[..., 2])) * 0.85), k=0.003)

    # --- wenkbrauw en oor: één groot blad van de neus naar de hoek van de dekplaat, buiten de slaap van onderen uitgehold
    blad = [(0.018, 0.226, -0.106), (0.040, 0.230, -0.094), (0.066, 0.229, -0.081), (0.092, 0.230, -0.067), (0.117, 0.236, -0.050), (0.134, 0.243, -0.038), (0.1455, 0.250, -0.030)]
    n = np.array((0.50, 0.20, -0.84)) / np.linalg.norm((0.50, 0.20, -0.84))
    L, _ = sn.kromme(blad, 5)
    lang = np.linalg.norm(np.diff(L, axis=0), axis=1).sum()
    half = lambda t: np.interp(t / lang, [0, 0.12, 0.35, 0.60, 0.80, 0.93, 1], [0.010, 0.0165, 0.0200, 0.0235, 0.0190, 0.0100, 0.003])
    golf = lambda t: 1 + 0.07 * np.sin(t / lang * 2 * math.pi * 3.2)
    kl.langs(L, [n] * len(L), lambda t, w, h: (np.hypot(w / (half(t) * golf(t)), (h + 0.002) / 0.0195) - 1) * np.minimum(half(t), 0.0195) * 0.8, 0.036, k=0.004)
    kl.langs(L, [n] * len(L), lambda t, w, h: np.maximum((np.hypot((w + 0.001) / (0.70 * half(t)), (h - 0.018) / 0.026) - 1) * 0.7 * np.minimum(half(t), 0.02) * 0.8, 0.47 * lang - t), 0.036, k=0.003, weg=True)
    # het voorhoofd bolt boven het blad op, met een krul erin
    kl.bol((0.056, 0.222, -0.052), (0.040, 0.021, 0.026), k=0.006)
    kl.worst([(0.034, 0.2435, -0.045), (0.043, 0.2445, -0.058), (0.058, 0.2430, -0.062), (0.070, 0.2390, -0.055)], [0.0012, 0.0022, 0.0022, 0.0010], k=0.003, weg=True)
    # plooien die van de neuswortel onder het blad langs waaieren
    for i in range(3):
        a0, h0 = 0.0185 + 0.0045 * i, -0.1130 - 0.0060 * i
        kl.worst([(a0, 0.2340 - 0.0010 * i, h0), (a0 + 0.009, 0.2345 - 0.002 * i, h0 + 0.0065), (a0 + 0.022, 0.2300 - 0.003 * i, h0 + 0.0095), (a0 + 0.034, 0.2230 - 0.003 * i, h0 + 0.0080)], [0.0022, 0.0034, 0.0032, 0.0016], k=0.0022)

    # --- haarlokken op het voorhoofd, met een diepe plooi ertussen
    kl.bol((0, 0.212, -0.054), (0.030, 0.022, 0.024), k=0.006)
    kl.worst([(0.004, 0.226, -0.032), (0.0145, 0.238, -0.036), (0.0225, 0.245, -0.049), (0.0205, 0.246, -0.066), (0.0115, 0.243, -0.080), (0.004, 0.241, -0.088)], [0.0070, 0.0090, 0.0098, 0.0088, 0.0070, 0.0050], k=0.002)
    kl.worst([(0.0005, 0.252, -0.044), (0.0010, 0.254, -0.058), (0.0005, 0.252, -0.076)], [0.0060, 0.0072, 0.0030], k=0.0015, weg=True)
    kl.worst([(0.0165, 0.2545, -0.043), (0.0195, 0.2560, -0.055), (0.0150, 0.2550, -0.069)], [0.0008, 0.0016, 0.0007], k=0.0015, weg=True)
    kl.bol((0.0330, 0.244, -0.064), (0.0050, 0.012, 0.0075), k=0.0015, weg=True)

    # --- ogen: een diepe spleet onder het blad, met een kussen eronder waarover plooien naar de neuswortel lopen
    kl.bol((0.050, 0.230, -0.1185), (0.026, 0.024, 0.0105), k=0.004, weg=True)
    kl.bol((0.046, 0.2090, -0.1190), (0.0115, 0.0120, 0.0090), k=0.0015)
    kl.bol((0.050, 0.2020, -0.1390), (0.0310, 0.0235, 0.0155), k=0.004)
    for i in range(4):
        r = 0.010 + 0.0065 * i
        boog = [(0.021 + 0.9 * u, 0, -0.1215 - r * math.sin(math.pi * min(u / 0.062, 1)) ** 0.8) for u in np.linspace(0.002, 0.056, 8)]
        boog = [(a, 0.2020 + 0.0235 * math.sqrt(max(1 - ((a - 0.050) / 0.031) ** 2 - ((h + 0.139) / 0.0155) ** 2, 0.02)) + 0.0015, h) for a, _, h in boog]
        kl.worst(boog, [0.0010, 0.0018, 0.0022, 0.0024, 0.0024, 0.0022, 0.0018, 0.0010], k=0.0025, weg=True)

    # --- neus en snorkussens
    kl.worst([(0, 0.222, -0.082), (0, 0.230, -0.106), (0, 0.236, -0.130), (0, 0.236, -0.146)], [0.0175, 0.0170, 0.0190, 0.0215], k=0.005)
    kl.bol((0.0185, 0.231, -0.151), (0.0125, 0.0165, 0.0115), k=0.004)
    kl.bol((0.0118, 0.2500, -0.1610), (0.0068, 0.0125, 0.0080), k=0.002, weg=True)
    kl.worst([(0.0300, 0.238, -0.143), (0.0330, 0.231, -0.151), (0.0305, 0.226, -0.160)], [0.0014, 0.0026, 0.0014], k=0.001, weg=True)
    for i in range(4):          # plooien dwars over de neusbrug
        h = -0.090 - 0.0085 * i
        kl.worst([(0.004, 0.2545 + 0.0008 * i, h), (0.011, 0.250 + 0.0008 * i, h - 0.0015), (0.017, 0.240, h - 0.005)], [0.0010, 0.0016, 0.0008], k=0.0015, weg=True)
    kussen = np.array((0.0285, 0.203, -0.1645)), np.array((0.0245, 0.0280, 0.0175))

    def snor(P):
        d = P - kussen[0]
        schuin = d[..., 2] - 0.30 * d[..., 0]                                  # de kussens lopen naar buiten op
        q = np.sqrt((d[..., 0] / kussen[1][0]) ** 2 + (d[..., 1] / kussen[1][1]) ** 2 + (schuin / kussen[1][2]) ** 2)
        lijn = np.cos((schuin - 0.12 * d[..., 0]) / 0.0056 * 2 * math.pi)
        return (q - 1) * 0.0165 - 0.0010 * lijn * np.clip(1.8 - q, 0, 1) * np.clip((d[..., 1] + 0.005) / 0.01, 0, 1)
    kl.vorm(kussen[0] - 0.036, kussen[0] + 0.036, snor, k=0.003)
    kl.worst([(0.0, 0.216, -0.166), (0.0, 0.206, -0.180)], [0.0055, 0.0040], k=0.003)

    # --- lip: een smalle band om de muil, hoog opgetrokken naast de kussens
    lip = [(0.040, 0.209, -0.172), (0.052, 0.205, -0.164), (0.0635, 0.196, -0.163), (0.0730, 0.178, -0.177), (0.0765, 0.159, -0.203), (0.0765, 0.144, -0.228), (0.0725, 0.133, -0.256), (0.0640, 0.126, -0.279), (0.052, 0.121, -0.294)]
    L, T = sn.kromme(lip, 4)
    N = [np.cross(t, np.cross((0.42, 0.90, 0.10), t)) for t in T]
    kl.langs(L, N, lambda t, w, h: np.hypot(np.maximum(np.abs(w) - 0.0052, 0), np.maximum(np.abs(h) - 0.0055, 0)) - 0.0026, 0.016, k=0.003)

    # --- banden: van de halsring gekruist omhoog, een geboord gat, en in de muil twee krullen met een sleuf erboven
    def op(a, h, uit=0.0):
        """Punt op de hals of, hoger, op de binnenkant van de muil."""
        hals = math.sqrt(max(HALS ** 2 - a * a, 0))
        f = min(max((h + 0.300) / 0.030, 0), 1)
        return a, (1 - f) * hals + f * float(binnen(np.array(a), np.array(h))) + uit, h
    naar = lambda a: (0.7 * a / HALS, 1, 0)
    been = [(-0.006, -0.301), (0.008, -0.314), (0.022, -0.328), (0.034, -0.344), (0.0445, -0.364)]
    band = lambda t, w, h: np.maximum(np.abs(w) - 0.0140, np.abs(h - 0.002) - 0.0060 - 0.0015 * (w * KANT > 0.0075)) - 0.001 + 0.0042 * np.exp(-((w * KANT - 0.0072) / 0.0016) ** 2) * (h > 0.001)
    kl.langs([op(a, h, 0.002) for a, h in been], [naar(a) for a, _ in been], band, 0.022, k=0.001)
    kl.vorm((0, 0.08, -0.330), (0.045, 0.15, -0.225), lambda P: np.maximum(np.abs(P[..., 1] - np.sqrt(np.maximum(HALS ** 2 - P[..., 0] ** 2, 0)) - 0.0035 - 0.15 * np.maximum(P[..., 2] + 0.262, 0)) - 0.0075,
                                                                           (np.abs(P[..., 0]) - np.interp(P[..., 2], [-0.330, -0.314, -0.298, -0.277, -0.259, -0.247], [0.007, 0.021, 0.0225, 0.0150, 0.0125, 0.010])) * 0.9), k=0.003)
    gat = np.array(op(0, -0.3070, 0.0095))
    kl.vorm(gat - 0.02, gat + 0.02, lambda P: np.maximum(np.abs(np.hypot(P[..., 0], P[..., 2] - gat[2]) - 0.0100) - 0.0024, np.abs(P[..., 1] - gat[1]) - 0.0045), k=0.002)
    kl.worst([gat - (0, 0.030, 0), gat + (0, 0.02, 0)], [0.0068, 0.0078], k=0.001, weg=True)
    # sleuf met een opstaande rand
    rand = [(0.0205, -0.250), (0.0190, -0.232), (0.0195, -0.213), (0.0235, -0.199), (0.0300, -0.195), (0.0358, -0.200), (0.0385, -0.213), (0.0390, -0.232)]
    kl.worst([op(a, h, 0.0015) for a, h in rand], [0.0042, 0.0042, 0.0040, 0.0038, 0.0036, 0.0036, 0.0034, 0.0022], k=0.002)
    kl.worst([op(0.0292, -0.208, 0.010), op(0.0292, -0.242, 0.010)], [0.0060, 0.0066], k=0.001, weg=True)
    kl.worst([op(0.0292, -0.208, -0.004), op(0.0292, -0.240, -0.004)], [0.0060, 0.0066], k=0.001, weg=True)
    kl.worst([op(0.0292, -0.209, -0.014), op(0.0292, -0.236, -0.014)], [0.0058, 0.0062], k=0.001, weg=True)
    # krul onder de sleuf, en de onderlip
    kl.bol(op(0.0335, -0.2540, 0.008), (0.0115, 0.0135, 0.0115), k=0.001)
    krul = [(0.0165, -0.247), (0.0168, -0.259), (0.0220, -0.2695), (0.0325, -0.2740), (0.0440, -0.2710), (0.0515, -0.2620), (0.0530, -0.2510)]
    kl.worst([op(a, h, 0.007) for a, h in krul], [0.0050, 0.0062, 0.0066, 0.0066, 0.0064, 0.0056, 0.0036], k=0.0015)
    kin = [(0.010, -0.276), (0.022, -0.287), (0.038, -0.2935), (0.054, -0.291), (0.068, -0.280), (0.078, -0.264)]
    kl.worst([op(a, h, 0.0065) for a, h in kin], [0.0050, 0.0070, 0.0082, 0.0080, 0.0070, 0.0050], k=0.0025)

    # --- naast de banden: een gladde rok om de hals, met een driehoekig gat; naar de hoek loopt hij af tot op de halsring
    def rok(P):
        r, hoek = np.hypot(P[..., 0], P[..., 1]), np.degrees(np.arctan2(P[..., 0], P[..., 1]))
        top = np.interp(hoek, [14, 26, 45, 58, 72], [-0.312, -0.290, -0.293, -0.318, -0.352])
        voet = np.clip((-0.335 - P[..., 2]) / 0.025, 0, 1)                    # onderaan uitlopend op de ring
        dikte = np.abs(r - HALS - 0.004 - 0.008 * voet ** 2 - 0.05 * np.maximum(P[..., 2] + 0.325, 0)) - 0.0075
        binnenrand = (np.interp(P[..., 2], [-0.366, -0.344, -0.328, -0.314, -0.30], [24.0, 18.5, 12.5, 6.0, 2.0]) - hoek) * 0.0019
        return np.maximum(np.maximum(dikte, (P[..., 2] - top) * 0.75), binnenrand)
    kl.vorm((0, 0.02, -0.372), (0.145, 0.150, -0.270), rok, k=0.004)
    g = np.array(op(0.0560, -0.3380, 0.008))
    kl.vorm(g - 0.02, g + 0.02, lambda P: np.maximum(np.maximum(np.abs(P[..., 0] - g[0]) * 0.85 + (P[..., 2] - g[2]) * 0.5, -(P[..., 2] - g[2]) * 1.0) - 0.0060, np.abs(P[..., 1] - g[1]) - 0.018), k=0.0015, weg=True)

    # rolletje langs de binnenrand van de gekruiste banden, met een groef ernaast
    def rol(da, uit):
        return [(a, math.sqrt((HALS + uit + d) ** 2 - a * a), h) for a, h, d in ((0.0055 + da, -0.3230, 0.0), (0.0150 + da, -0.3340, 0.001), (0.0245 + da, -0.3465, 0.003), (0.0335 + da, -0.3610, 0.008))]
    kl.worst(rol(0.0085, 0.0145), [0.0016, 0.0022, 0.0022, 0.0016], k=0.0015, weg=True)
    kl.worst(rol(0.0020, 0.0105), [0.0036, 0.0040, 0.0040, 0.0036], k=0.001)

    # --- hoek: gladde bol onder het oor, daaronder een opengewerkte band met druppelvormige gaten en een trosje
    kl.bol((0.106, 0.186, -0.106), (0.033, 0.036, 0.027), k=0.012)
    kl.worst([(0.100, 0.186, -0.135), (0.101, 0.170, -0.170), (0.099, 0.152, -0.205), (0.095, 0.138, -0.240), (0.090, 0.124, -0.275), (0.088, 0.112, -0.300)], [0.018, 0.020, 0.0185, 0.0165, 0.0140, 0.0090], k=0.008)
    u, s = np.array((0.72, 0.69, 0.0)), np.array((-0.05, -0.36, -0.93))
    for hart, lang, breed in (((0.114, 0.182, -0.162), 0.042, 0.0135), ((0.099, 0.158, -0.222), 0.040, 0.0072), ((0.119, 0.146, -0.210), 0.028, 0.0070), ((0.097, 0.144, -0.258), 0.004, 0.0072)):
        h = np.array(hart)
        kl.worst([h + u * 0.006 - s * lang * 0.5, h + u * 0.006 + s * lang * 0.5], [breed * 0.40, breed], k=0.001, weg=True)
        kl.worst([h - u * 0.004 - s * lang * 0.4, h - u * 0.004 + s * lang * 0.5], [breed * 0.35, breed * 0.9], k=0.001, weg=True)
    for hart, r in (((0.094, 0.137, -0.281), 0.0130), ((0.108, 0.120, -0.292), 0.0115), ((0.098, 0.124, -0.306), 0.0095)):
        kl.bol(hart, (r, r, r * 1.15), k=0.0015)

    # --- lange kant: een stengel uit de halsring die in twee voluten uiteengaat, met een palmet ertussen
    zij = lambda g, h, uit=0.0: (float(np.interp(h, zz, aa)) + uit, g, h)
    stam = [(0.005, -0.360), (0.007, -0.310), (0.012, -0.262), (0.026, -0.215), (0.048, -0.178), (0.064, -0.166)]
    kl.worst([zij(g, h, 0.005) for g, h in stam], [0.0105, 0.0105, 0.0110, 0.0115, 0.0115, 0.0115], k=0.003)
    v = sn.spiraal((0.080, -0.112), 0.052, 0.013, -112, 1.55, n=40, macht=0.9)
    kl.worst([zij(g, h, 0.005 + 0.007 * i / 40) for i, (g, h) in enumerate(v)], [0.0115 - 0.0045 * i / 40 for i in range(41)], k=0.002)
    kl.bol(zij(0.080, -0.112, 0.013), (0.0125, 0.0115, 0.0115), k=0.0015)
    for w, lang in ((90, 0.056), (54, 0.050), (20, 0.040)):
        q = math.radians(w)
        lijn = [zij(0.002 + s * math.cos(q), -0.104 + s * math.sin(q), 0.004 + 0.012 * (s / lang) ** 1.5) for s in np.linspace(0.004, lang, 5)]
        sn.blad(kl, lijn, (1, 0, 0), [(0, 0.005), (0.6, 0.0125), (0.9, 0.009), (1, 0.003)], dik=0.005, onder=0.010, bol=0.15, nerf=0.0015, steek=0.03, lob=0.0, diep=0.0, k=0.0015)
    pad = [(0.026, -0.222), (0.045, -0.236), (0.060, -0.262), (0.066, -0.296), (0.060, -0.330)]
    sn.blad(kl, [zij(g, h, 0.007 + 0.007 * math.sin(math.pi * i / 4)) for i, (g, h) in enumerate(pad)], (1, 0.35, 0), [(0, 0.008), (0.3, 0.021), (0.65, 0.019), (1, 0.003)],
            dik=0.0045, onder=0.012, bol=0.12, nerf=0.0022, steek=0.024, schuin=0.6, lob=0.34, diep=0.0026, k=0.0015)
    pad = [(0.052, -0.176), (0.082, -0.184), (0.108, -0.176), (0.130, -0.152), (0.142, -0.118)]
    sn.blad(kl, [zij(g, h, 0.008) for g, h in pad], (1, 0.1, 0), [(0, 0.006), (0.3, 0.015), (0.7, 0.014), (1, 0.003)],
            dik=0.0045, onder=0.012, bol=0.10, nerf=0.002, steek=0.022, schuin=0.6, lob=0.32, diep=0.0025, k=0.0015)

    kl.strijk(0.45)
    kl.ook_g()
    kl.dicht(dicht)
    P, V = kl.gaas(doel, gelijk=dicht > 0)
    return [(g, a, h) for a, g, h in P], [tuple(reversed(q)) for q in V]


def klok(seg=12):
    """Alleen de omtrek, zonder beeldhouwwerk: van de ronde halsring naar de rechthoekige dekplaat."""
    P = []
    for h, a, g, m in ((-0.355, 0.112, 0.112, 2.0), (-0.250, 0.118, 0.135, 2.4), (-0.120, 0.128, 0.215, 3.5), (-DEK[2], 0.138, 0.244, 8.0)):
        for i in range(seg):
            q = 2 * math.pi * (i + 0.5) / seg
            c, s = math.cos(q), math.sin(q)
            P.append((math.copysign(abs(c) ** (2 / m), c) * g, math.copysign(abs(s) ** (2 / m), s) * a, h))
    return P, [(r * seg + i, r * seg + (i + 1) % seg, r * seg + seg + (i + 1) % seg, r * seg + seg + i) for r in range(3) for i in range(seg)]


def kapiteel(fijnheid=2):
    """(punten, vlakken) van het hele kapiteel, x langs de muur, z = 0 op de bovenkant van de dekplaat. fijnheid: 2 = volledig, 1 = lichte
    kijker, 0 = webmodel."""
    stuk = beeldwerk() if fijnheid == 2 else beeldwerk(0.0030, 1800, 3) if fijnheid else klok()
    return sn.voeg(stuk, dekplaat(fijnheid > 0), halsring((7, 16, 56)[fijnheid]))
