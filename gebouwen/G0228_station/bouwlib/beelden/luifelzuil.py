"""Natuurstenen zuiltjes onder de luifel (A3), naar RAN GN11218 (1935) en HUA 152772 en 155204 (ca. 1945).

Twee soorten met hetzelfde kapiteel. "vleugel": gladde schacht op een band met een wrong. "ingang": de vier aan de voorkant van de
ingangspartij hebben onder de schacht een vaasvorm, een schijf en een bol kussen. Onder allebei: een holte met bladpunten en een geribde
halve bol. De maten staan in gebouw.toml, [bouwdeel.zuiltje].
Assen: het hart van de schacht op x = y = 0, z = 0 aan de onderkant. De kanten kijken langs x en y.

roosje() is de bloem die op de houten stijl vlak boven het zuiltje is gesneden (RAN GN11218), korbeel() het S-vormige houten
korbeel daarboven: het profiel en de voluten van doorsnede GH (HUA 959-3209), het blad op de voorkant naar GN11218.
"""
import math

import numpy as np

from ..perron.beeldhouw import Klei
from . import snijwerk as sn


KAPITEEL = 0.188      # hoogte van het kapiteel waarop de vormen hieronder zijn uitgewerkt; met een andere maat gaat alles mee


def bol(r, z1, ribben, fijn=12, rijen=20):
    """Geribde halve bol op een schijfje, tot hoogte z1: brede bolle ribben met een smal koordje ertussen en een geschulpte bovenrand."""
    z0 = 0.016
    prof = [(0.0, 0.0), (0.025, 0.0), (0.0305, 0.003), (0.032, 0.008), (0.029, 0.014), (0.026, z0)]
    a0, a1 = math.radians(-75), math.radians(24)
    h = (z1 - z0) / (math.sin(a1) - math.sin(a0))
    for i in range(1, rijen + 1):
        a = a0 + (a1 - a0) * i / rijen
        prof.append((r * math.cos(a) / math.cos(max(a, 0)) ** 0.6, z0 + (math.sin(a) - math.sin(a0)) * h))
    top = prof[-1]
    prof += [(top[0] - 0.008, z1 + 0.003), (top[0] - 0.020, z1 + 0.002), (0.08, z1 - 0.004)]

    def golf(hoek, z, straal):
        if z < z0 + 0.0005 or straal < 0.03:
            return 0.0
        p = (hoek * ribben / (2 * math.pi)) % 1.0
        x = min(p, 1 - p)                                   # 0 = op het koordje, 0.5 = midden op de rib
        if x < 0.075:
            d = -0.001 + 0.0012 * math.cos(x / 0.075 * math.pi / 2)
        elif x < 0.13:
            d = -0.0045 * math.sin((x - 0.075) / 0.055 * math.pi / 2)
        else:
            d = -0.0045 + 0.0070 * math.sin((x - 0.13) / 0.37 * math.pi / 2) ** 0.8
        return d * min(1.0, (straal - 0.024) / 0.045)
    return sn.draai(prof, ribben * fijn, golf)


@sn.bewaar
def bladpunten(r, z0, z1, aantal, stap=0.0012, doel=500):
    """Bladpunten die van de wrong (z1) over de holte heen op de bol (z0) vallen."""
    hoog = z1 - z0
    kl = Klei((0, r - 0.036, -0.016), (0.036, r + 0.014, hoog + 0.006), stap)
    L = [(0, r - 0.012, hoog + 0.004), (0, r - 0.002, hoog - 0.004), (0, r + 0.0015, hoog * 0.55), (0, r + 0.0005, hoog * 0.15), (0, r + 0.003, -0.012)]
    N = [(0, 0.5, 0.85), (0, 0.9, 0.4), (0, 1, 0.05), (0, 1, 0.0), (0, 1, 0.2)]
    sn.blad(kl, L, N, [(0, 0.031), (0.25, 0.030), (0.55, 0.020), (0.85, 0.010), (1, 0.002)], dik=0.004, onder=0.0045, bol=0.10, nerf=0.0025,
            steek=0.021, schuin=0.7, lob=0.30, diep=0.0022, k=0.001)
    P, V = kl.gaas(doel)
    delen = []
    for i in range(aantal):
        c, s = math.cos(2 * math.pi * (i + 0.5) / aantal), math.sin(2 * math.pi * (i + 0.5) / aantal)
        delen.append(([(x * c - y * s, x * s + y * c, z + z0) for x, y, z in P], V))
    return sn.voeg(*delen)


@sn.bewaar
def kapiteel(H=KAPITEEL, stap=0.0013, doel=20000):
    """Kapiteel zonder dekplaat: vier gelobde hoekbladen die onder de dekplaat omkrullen, een spits blad op elke kant met twee stelen
    die uiteen lopen naar de krullen, en een drielob tegen de dekplaat."""
    c = math.sqrt(0.5)
    kl = Klei((0, 0, -0.010), (0.134, 0.134, H + 0.005), stap)
    zz, rr = np.array([(-0.02, 0.0725), (0.0, 0.071), (0.05, 0.069), (0.10, 0.073), (0.14, 0.083), (0.17, 0.094), (0.20, 0.102)]).T

    def kelk(P):
        x, y, z = P[..., 0], P[..., 1], P[..., 2]
        m = 2 + 2.6 * np.clip((z - 0.08) / 0.09, 0, 1)      # superellips: 2 = rond, 4,6 = bijna vierkant
        d = (np.abs(x) ** m + np.abs(y) ** m) ** (1 / m) - np.interp(z, zz, rr)
        return np.maximum(np.maximum(d, z - H - 0.003), -0.010 - z) * 0.9
    kl.vorm((0, 0, -0.02), (0.15, 0.15, H + 0.02), kelk, k=0)

    hoek = lambda rho, z: (rho * c, rho * c, z)
    # hoekblad: van de ring langs de diagonaal omhoog, onder de hoek van de dekplaat naar buiten en in een krul weer omlaag
    hart = (0.1105, 0.139)
    rug = [(0.0735, 0.0), (0.0745, 0.030), (0.0770, 0.060), (0.0815, 0.090), (0.0870, 0.118), (0.0935, 0.143), (0.1005, 0.164)]
    krul = [(hart[0] + 0.86 * (x - hart[0]), z) for x, z in sn.spiraal(hart, 0.0405, 0.0100, 78, -1.45, n=30, macht=0.85)]
    P = np.array(rug + krul)
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1)[:, None]
    weg = np.linalg.norm(np.diff(P, axis=0), axis=1)
    s1 = weg[:len(rug) - 1].sum() / weg.sum()
    sn.blad(kl, [hoek(r, z) for r, z in P], [(t[1] * c, t[1] * c, -t[0]) for t in T],
            [(0, 0.024), (0.30 * s1, 0.033), (0.62 * s1, 0.042), (0.80 * s1, 0.036), (s1, 0.030), (s1 + 0.10, 0.028), (0.75, 0.026), (1, 0.022)],
            dik=0.0045, onder=[(0, 0.016), (0.7 * s1, 0.016), (s1, 0.006), (s1 + 0.05, 0.0040), (1, 0.0040)], bol=0.10, nerf=0.0035, steek=0.031, schuin=0.85,
            lob=[(0, 0.36), (0.70 * s1, 0.36), (0.90 * s1, 0.0), (1, 0.0)], diep=0.0038, k=0.002, n=1, fase=0.1, tip=0.003)
    dwars = lambda rho, z, u: (rho * c + u * c, rho * c - u * c, z)

    def schijf(P):                                          # de krul is dicht: de windingen liggen als reliëf op de zijkant
        rho, u, z = (P[..., 0] + P[..., 1]) * c - hart[0], np.abs(P[..., 0] - P[..., 1]) * c, P[..., 2] - hart[1]
        return np.maximum((np.hypot(rho / 0.86, z) - 0.036) * 0.8, u - 0.0205 - 0.06 * np.maximum(0.03 - np.hypot(rho, z), 0))
    kl.vorm((0.04, 0.04, 0.09), (0.134, 0.134, 0.186), schijf, k=0.0015)
    for s in (-1, 1):
        kl.bol(dwars(*hart, s * 0.0225), (0.0080, 0.0080, 0.0080), k=0.0015)          # het oog van de krul
        for u in (0.0105, 0.0195):                                                   # ribbels die met het blad meelopen over de krul
            kl.worst([dwars(r + 0.0042 * t[1], z - 0.0042 * t[0], s * u) for (r, z), t in zip(P[len(rug) - 2:len(rug) + 15], T[len(rug) - 2:])], [0.0021] * 17, k=0.0015)
    # spits blad op het midden van elke kant
    sn.blad(kl, [(0, 0.071, 0.0), (0, 0.071, 0.035), (0, 0.0735, 0.070), (0, 0.080, 0.100), (0, 0.090, 0.124)], (0, 1, -0.12),
            [(0, 0.018), (0.25, 0.027), (0.50, 0.031), (0.75, 0.024), (0.92, 0.011), (1, 0.002)], dik=0.0055, onder=0.012, bol=0.05, nerf=0.0038,
            steek=0.026, schuin=1.0, lob=0.22, diep=0.0030, k=0.0015, tip=0.002)
    # stelen: tussen de bladen omhoog en uiteen naar de krullen
    steel = [(0.0285, 0.066, 0.004), (0.0300, 0.068, 0.045), (0.0330, 0.075, 0.085), (0.0420, 0.086, 0.118), (0.0580, 0.096, 0.146), (0.0720, 0.099, 0.166)]
    kl.worst(sn.kromme(steel, 5)[0], np.interp(np.linspace(0, 1, 26), [0, 0.6, 1], [0.0036, 0.0048, 0.0060]), k=0.002)
    # waaier van vijf vingers tegen de dekplaat, op een steel uit het spitse blad
    kl.worst([(0, 0.084, 0.116), (0, 0.092, 0.134), (0, 0.097, 0.148)], [0.0034, 0.0042, 0.0050], k=0.002)
    for w, lang in ((90, 0.031), (55, 0.030), (125, 0.030), (22, 0.024), (158, 0.024)):
        x, z = math.cos(math.radians(w)), math.sin(math.radians(w))
        lijn = [(x * lang * q, 0.0965 + 0.0040 * math.sin(math.pi * q) + 0.004 * q, 0.147 + z * lang * q) for q in np.linspace(0, 1, 7)]
        kl.worst(lijn, np.interp(np.linspace(0, 1, 7), [0, 0.7, 1], [0.0022, 0.0054, 0.0036]), k=0.0010)
    kl.bol((0, 0.1000, 0.147), (0.0062, 0.0062, 0.0062), k=0.001)
    kl.strijk(0.4)
    kl.vierkant()
    return kl.gaas(doel, gelijk=False)


def dekplaat(z0, half, dik):
    """Vierkante plaat met een holle lijst eronder."""
    d = [(half - 0.011, z0), (half - 0.0105, z0 + 0.007), (half - 0.0085, z0 + 0.012), (half - 0.0045, z0 + 0.0165), (half - 0.004, z0 + 0.020),
         (half, z0 + 0.0215), (half, z0 + dik)]
    P = [q for w, z in d for q in ((-w, -w, z), (w, -w, z), (w, w, z), (-w, w, z))]
    V = [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(len(d) - 1) for j in range(4)]
    return P, V + [(3, 2, 1, 0), tuple(range(4 * len(d) - 4, 4 * len(d)))]


def wrong(r, z, b, n=6):
    """Halfronde wrong om hoogte z: straal r aan de buitenkant, halve dikte b."""
    return [(r - b * 0.8 + b * 0.8 * math.sin(math.pi * i / n), z - b * math.cos(math.pi * i / n)) for i in range(n + 1)]


def zuiltje(m, soort, licht=False):
    """(punten, vlakken) van een heel zuiltje. m = [bouwdeel.zuiltje] uit gebouw.toml; licht = met een tiende van de driehoeken."""
    q = KAPITEEL / m["kapiteel_m"]
    maat = lambda x: [maat(y) for y in x] if isinstance(x, list) else x * q
    half, dik = maat(m["dekplaat_m"])
    rb, zb = maat(m["bol_m"])
    rt, zt, bt = maat(m["torus_m"])
    rs, (rr, br) = maat(m["schacht_m"]), maat(m["ring_m"])
    hoog, voet, ringen = (maat(m[soort][k]) for k in ("hoog_m", "voet_m", "ringen_m"))
    ztop = hoog - dik - KAPITEEL                             # onderkant van het kapiteel
    prof = [(0.080, zb - 0.004), (0.084, zb + 0.012), (0.090, zt - bt - 0.006), (rt - 0.014, zt - bt - 0.001)] + wrong(rt, zt, bt) + [tuple(p) for p in voet]
    for z in ringen:
        prof += [(rs + 0.002, z - br - 0.002)] + wrong(rr, z, br)
    prof += [(rs, prof[-1][1] + 0.004), (rs - 0.001, ztop - 2 * br - 0.004)] + wrong(rr, ztop - br, br) + [(rs - 0.002, ztop + 0.002)]
    if licht:
        delen = [bol(rb, zb, m["ribben"], 2, 4), sn.draai(prof[::3] + prof[-1:], 10)]
    else:
        delen = [bol(rb, zb, m["ribben"]), sn.draai(prof, 56), bladpunten(rt - 0.004, zb - 0.002, zt - bt + 0.004, m["bladpunten"])]
    P, V = kapiteel(KAPITEEL, *((0.0025, 800) if licht else ()))
    P, V = sn.voeg(*delen, ([(x, y, z + ztop) for x, y, z in P], V), dekplaat(hoog - dik, half, dik))
    return [(x / q, y / q, z / q) for x, y, z in P], V


@sn.bewaar
def roosje(r, blaadjes=8):
    """Gesneden bloem op een vlak: blaadjes om een hol hartje. Assen: x en z in het vlak, y = 0 op het vlak en de kijker aan de kant van -y."""
    kl = Klei((-1.05 * r, -0.004, -1.05 * r), (1.05 * r, 0.24 * r, 1.05 * r), r * 0.022, spiegel=False)
    for i in range(blaadjes):
        a = 2 * math.pi * i / blaadjes
        x, z = math.cos(a), math.sin(a)
        lijn = [(x * r * q, h * r, z * r * q) for q, h in ((0.36, 0.02), (0.52, 0.055), (0.70, 0.065), (0.86, 0.03))]
        kl.worst(lijn, [0.085 * r, 0.145 * r, 0.19 * r, 0.14 * r], k=0.02 * r)
        kl.worst([(x * r * 0.42, 0.15 * r, z * r * 0.42), (x * r * 0.86, 0.19 * r, z * r * 0.86)], [0.03 * r, 0.06 * r], k=0.03 * r, weg=True)      # hol blaadje
    n = 24
    kl.worst([(0.27 * r * math.cos(2 * math.pi * i / n), 0.10 * r, 0.27 * r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)], [0.085 * r] * (n + 1), k=0.02 * r)
    kl.bol((0, 0.03 * r, 0), (0.13 * r, 0.13 * r, 0.13 * r), k=0.02 * r)
    P, V = kl.gaas(2600, gelijk=False)
    houd = [q for q in V if sum(P[i][1] for i in q) / len(q) > 0.0002]          # de achterkant ligt tegen het hout
    return [(x, -y, z) for x, y, z in P], [q[::-1] for q in houd]


# Profiel van het korbeel op HUA 959-3209, in beeldpunten van 1/117 m: [uit de stijl, onder de onderkant van de trekregel].
KORBEEL = [(17.9, 1.4), (38.6, 7.9), (37.9, 1.7), (33.6, -5.4), (30.8, -3.6), (27.2, -7.1), (27.4, -12.1), (25.4, -17.9), (19.4, -26.0), (12.2, -34.3),
           (7.2, -41.4), (6.5, -45.0), (9.1, -47.4), (6.5, -52.1), (2.5, -58.6), (-4.2, -60.0), (-5.0, -20.0), (0.8, -22.9)]


@sn.bewaar
def korbeel(half, hoogte, licht=False):
    """Assen: x dwars (van -half tot half), y uit de stijl (de kijker aan de kant van -y), z = 0 aan de onderkant van de trekregel.
    hoogte = de factor van tekening naar gebouwd voor de hoogten (schaal.toml)."""
    g, h = 1 / 117, hoogte / 117
    m = lambda punten: [(x * g, z * h) for x, z in punten]
    prof = m(KORBEEL)
    kl = Klei((0, -0.03, -61 * h), (half + 0.012, 39 * g, 9 * h), 0.0060 if licht else 0.0030)
    kl.vorm((0, -0.06, -0.6), (half + 0.02, 0.4, 0.1), lambda P: np.maximum(sn.veelhoek(P[..., 1], P[..., 2], prof), P[..., 0] - half + 0.004), k=0)
    # de band langs de voorkant rolt boven op tot een voluut, en onder tot een kleine
    hart = (18.9 * g, -14.3 * h)
    lijn = m([(4.4, -37.9), (8.4, -28.0), (12.9, -20.7), (14.4, -17.0)]) + sn.spiraal(hart, 0.050, 0.012, 195, -1.6, n=22)
    kl.worst([(half - 0.003, *q) for q in lijn], [0.0045] * len(lijn), k=0.004, weg=True)
    kl.bol((half - 0.006, *hart), (0.011, 0.011, 0.011), k=0.003)
    klein = sn.spiraal((2.6 * g, -52.6 * h), 0.020, 0.007, 90, -1.2, n=12)
    kl.worst([(half - 0.003, *q) for q in klein], [0.0035] * len(klein), k=0.003, weg=True)
    # het blad op de voorkant hangt van de voluut omlaag tot op de lijst onderaan
    voor = [(0, x + 0.001, z) for x, z in m([(26.6, -9.0), (27.2, -13.0), (25.0, -18.5), (19.3, -26.2), (12.3, -34.5), (7.6, -41.0)])]
    sn.blad(kl, voor, [(0, 1, 0.3), (0, 1, 0), (0, 0.85, -0.5), (0, 0.77, -0.64), (0, 0.8, -0.6), (0, 0.9, -0.4)],
            [(0, 0.030), (0.25, half * 0.80), (0.55, half * 0.72), (0.85, half * 0.42), (1, 0.006)], dik=0.011, onder=0.02, bol=0.05, nerf=0.006, steek=0.062,
            schuin=0.9, lob=0.32, diep=0.006, k=0.003, tip=0.004)
    P, V = kl.gaas(700 if licht else 7000, gelijk=licht)
    return [(x, -y, z) for x, y, z in P], [q[::-1] for q in V]
