"""Kapiteel van de gaanderijzuiltjes (B1.3), naar F65733 (1892).

Boven is het kapiteel zo breed als de muur die erop staat: 0,508 m langs de muur en 0,296 m dwars erop. Op elke korte kant zit een kop
met een opengesperde muil: oren als schelpen in de hoeken van de dekplaat, een haarlok, dichtgeknepen ogen, en in de muil twee sleuven
met een rand. Onder de muil staat een plaat met een gat, die in twee benen over de halsring uitloopt. Op de lange kant rollen twee stelen
uit in voluten, met een staand blad ervoor en dikke lokken langs de muil.

Uit één blok gehakt (hakken.py). F65733 toont twee verschillende kapitelen, van dichtbij en verderop. Daaruit komen neus, oorrand, muil,
lip, sleuven en voet in meters. De fijne lijnen staan hier in beeldpunten van F65733: na te meten op de foto, die zelf niet meedoet.
De lange kant is op de foto alleen schuin te zien. Wat daar achter het blad verdwijnt is aangevuld (C).
Assen: a = dwars op de muur, g = langs de muur, h = omhoog, met h = 0 op de bovenkant van de dekplaat.
"""
import math

import numpy as np

from ..perron.beeldhouw import Klei
from . import snijwerk as sn
from .hakken import Foto, Vel, gat, glad, monster, rol, ronde_kant, tabel, trap, uitklappen
from .relief import Relief

HOOG = 0.380
DEK = (0.254, 0.148, 0.0275)         # halve maat langs de muur, dwars op de muur, en de dikte
RING = [(.1000, -.3560), (.1330, -.3558), (.1378, -.3580), (.1398, -.3615), (.1400, -.3645), (.1385, -.3690), (.1348, -.3725), (.1300, -.3745), (.1262, -.3755), (.1262, -.3770), (.1276, -.3790),
        (.1276, -.3820), (.1255, -.3848), (.1200, -.3860)]                                                                             # wrong met een lijstje eronder (straal, h)

# camera_f65733 uit interieur.toml in het gebouwde stelsel, 1 cm bijgesteld zodat beide kapitelen op hun plaats vallen; het voorste staat
# aan het perron op x 11,82
FOTO = Foto(dict(positie_m=(13.998, 14.1746, 8.466), kijk_graden=(211.731, -0.836, -0.324), brandpunt_mm=24.149, verschuiving=(-0.0047, 0.26978), beeld_px=(3156, 2520), hoogteschaal=1.0301),
            plaats=(11.82, 13.7776, 9.7835), assen=((0, 1, 0), (1, 0, 0), (0, 0, 1)), hart=(2400, 800), maat=1200)
NAAR = FOTO.naar
B = lambda *q: [v / FOTO.maat for v in q]                                    # beeldpunten -> meters op het ornament

# Omtrek van de klok op hoogte h: halve maat dwars (RA), langs de muur (RG), en van rond (2) naar rechthoekig (MACHT).
RA = [(-.40, .118), (-.352, .118), (-.344, .104), (-.335, .0985), (-.318, .0985), (-.308, .1015), (-.298, .1085), (-.285, .112), (-.25, .1125), (-.20, .1140), (-.15, .1170), (-.10, .1200), (-.06, .1230), (-.03, .1250), (0, .1255)]
RG = [(-.40, .118), (-.352, .118), (-.344, .104), (-.335, .0990), (-.318, .1010), (-.308, .1080), (-.298, .1240), (-.290, .131), (-.25, .133), (-.21, .136), (-.188, .143), (-.170, .158), (-.150, .174), (-.12, .190), (-.08, .204),
      (-.055, .206), (-.0275, .198), (0, .198)]
MACHT = [(-.40, 2.0), (-.312, 2.0), (-.300, 3.0), (-.285, 4.6), (-.210, 4.6), (-.180, 3.6), (-.150, 2.9), (-.12, 2.8), (-.06, 2.9), (-.03, 5.0), (0, 6.0)]
# Kop: voorkant en halve breedte op hoogte h, en de onderkant van de bovenkaak, die 8 cm over de muil heen steekt.
KOP_G = [(-.200, .224), (-.180, .2245), (-.168, .2325), (-.150, .238), (-.125, .241), (-.10, .241), (-.075, .236), (-.055, .226), (-.040, .213), (-.0275, .198)]
KOP_A = [(-.200, .0840), (-.175, .0840), (-.14, .0790), (-.09, .0770), (-.03, .0740)]
KAAK = -.1835
# Rand van de oorholte, op vier plekken tegelijk gemeten: links en rechts, op het voorste en op het achterste kapiteel.
OOR = [(.1475, .2520, -.0315), (.1264, .2470, -.0387), (.1046, .2465, -.0602), (.0952, .2355, -.0799), (.1060, .2120, -.0765), (.1270, .2065, -.0700), (.1335, .2180, -.0580), (.1417, .2341, -.0443)]
# Onderlip: binnenrand en buitenrand (a, h), voorkant g op hoogte h, de bodem van de muil, en de groef die de lip van de voet scheidt
# (a, h, halve breedte, bodem g).
LIP_IN = [(.0106, -.2655), (.0185, -.2745), (.0274, -.2800), (.0390, -.2842), (.0497, -.2838), (.0570, -.2790), (.0630, -.2710), (.0680, -.2580), (.0708, -.2420), (.0718, -.2200), (.0712, -.1950)]
LIP_UIT = [(.0815, -.1950), (.0800, -.2190), (.0798, -.2440), (.0780, -.2620), (.0745, -.2780), (.0722, -.2940), (.0700, -.3065), (.0620, -.3055), (.0510, -.2985), (.0352, -.2920), (.0222, -.2850), (.0140, -.2760)]
LIP_G = [(-.310, .1210), (-.295, .1210), (-.280, .1235), (-.265, .1285), (-.245, .1340), (-.220, .1385), (-.200, .1455)]
BODEM = [(-.300, .096), (-.285, .100), (-.274, .105), (-.262, .1100), (-.250, .1130), (-.235, .1140), (-.222, .1140), (-.210, .1152), (-.200, .1180), (-.190, .1235), (-.180, .1325), (-.172, .1450), (-.167, .1680)]
GROEF = [[(.0150, -.2790, .0030, .098), (.0190, -.2900, .0070, .090), (.0265, -.2975, .0092, .085), (.0350, -.3020, .0102, .083), (.0440, -.3055, .0102, .083), (.0520, -.3065, .0075, .086), (.0605, -.3092, .0032, .094),
          (.0700, -.3098, .0022, .098), (.0785, -.3082, .0022, .098), (.0850, -.3050, .0014, .100)],
         [(.0777, -.2740, .0031, .108), (.0760, -.2850, .0033, .104), (.0747, -.2960, .0037, .102), (.0745, -.3070, .0045, .100)]]
# Voorhoofd aan de ene kant: omtrek van het blok (a, h) en zijn voorkant g langs a. Voorkant van de haarlok op hoogte h.
BLOK = [(.0230, -.0560), (.0440, -.0500), (.0620, -.0490), (.0750, -.0540), (.0815, -.0620), (.0840, -.0790), (.0835, -.0950), (.0800, -.1010), (.0700, -.1000), (.0600, -.1015), (.0500, -.1045), (.0400, -.1090), (.0300, -.1130),
        (.0215, -.1140), (.0180, -.1000), (.0190, -.0780)]
BLOK_G = [(0, .2590), (.020, .2610), (.040, .2615), (.060, .2580), (.085, .2500)]
HAAR_G = [(-.115, .2520), (-.100, .2560), (-.085, .2540), (-.070, .2500), (-.055, .2450), (-.045, .2415), (-.030, .2355), (-.018, .2300)]


def dekplaat(rand=True):
    g, a, d = DEK
    v = 0.004
    if not rand:
        return ([(x * g, y * a, z) for z in (-d, 0) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                [(3, 2, 1, 0)] + [(i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i) for i in range(4)])
    P = [(x * (g - e), y * (a - e), z) for z, e in ((-d, v), (-d + v, 0), (-v / 2, 0), (0, v / 2)) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    V = [(3, 2, 1, 0), (12, 13, 14, 15)] + [(4 * r + i, 4 * r + (i + 1) % 4, 4 * r + 4 + (i + 1) % 4, 4 * r + 4 + i) for r in range(3) for i in range(4)]
    return P, V


def halsring(seg=64):
    """Wrong op de schacht, met een lijstje eronder."""
    return sn.draai([RING[i] for i in (range(13, -1, -1) if seg > 16 else (13, 11, 9, 7, 4, 2, 0) if seg > 10 else (13, 9, 4, 0))], seg)


def _massa(stap):
    """Het blok waaruit alles gehakt wordt: klok, kop met overhangende bovenkaak, wangen en neus."""
    kl = Klei((0, 0, -0.392), (0.174, 0.302, -0.018), stap)

    def klok_(P):
        a, g, h = P[..., 0], P[..., 1], P[..., 2]
        m, ra, rg = tabel(MACHT, h), tabel(RA, h), tabel(RG, h)
        q = ((np.abs(a) / ra) ** m + (np.abs(g) / rg) ** m) ** (1 / m)
        return np.maximum(np.maximum((q - 1) * np.minimum(ra, rg) * 0.9, h + 0.022), -0.369 - h)
    kl.vorm((0, 0, -0.40), (0.18, 0.31, 0), klok_, k=0)

    def kop(P):
        a, g, h = P[..., 0], P[..., 1], P[..., 2]
        voor = ronde_kant((np.abs(a) - tabel(KOP_A, h)) * 0.95, g - tabel(KOP_G, h), 0.030)
        return np.maximum(ronde_kant(voor, KAAK - h, 0.010), h + 0.022)
    kl.vorm((0, 0.05, -0.20), (0.13, 0.30, 0), kop, k=0.012)
    kl.bol((0, 0.222, -0.079), (0.046, 0.030, 0.038), k=0.010)                                                                        # voorhoofd
    kl.bol((0.0900, 0.140, -0.0790), (0.0420, 0.046, 0.0330), k=0.016)                                                                # slaap
    kl.worst([(0.0840, 0.1700, -0.1140), (0.0990, 0.1480, -0.1130), (0.1120, 0.1230, -0.1070), (0.1170, 0.1000, -0.0980)], [0.0100, 0.0125, 0.0125, 0.0080], k=0.014)       # band onder de slaap door naar het blad
    kl.worst([(0.0660, 0.224, -0.098), (0.0690, 0.226, -0.120), (0.0690, 0.222, -0.138), (0.0680, 0.212, -0.158), (0.0680, 0.205, -0.178)], [0.0170, 0.0190, 0.0185, 0.0165, 0.013], k=0.016)     # wang
    hn, wn, gn = np.array([(-.180, .0270, .262), (-.170, .0305, .277), (-.160, .0300, .280), (-.150, .0275, .278), (-.135, .0230, .271), (-.118, .0195, .264), (-.100, .0175, .258), (-.080, .0165, .250)]).T

    def neus(P):
        """Gladde wig van tussen de wenkbrauwen tot de neusvleugels, met een knik naar de onderkant."""
        a, g, h = np.abs(P[..., 0]), P[..., 1], P[..., 2]
        w, diep = np.interp(h, hn, wn), 0.045
        q = ((a / w) ** 2.8 + (np.maximum(g - np.interp(h, hn, gn) + diep, 0) / diep) ** 2.8) ** (1 / 2.8)
        return ronde_kant((q - 1) * np.minimum(w, diep) * 0.9, (-0.1720 + 0.55 * (g - 0.255) - h) * 0.88, 0.0035)
    kl.vorm((0, 0.18, -0.20), (0.05, 0.30, -0.07), neus, k=0.004)
    return kl


def _oor(kl):
    """Een blad dat tot een schelp is gebogen: de holte kijkt naar buiten, naar voren en omlaag; de voorwand is dik en bol, de achterrand dun.
    Geeft terug waarmee de holte wordt uitgehakt, zodra de wenkbrauw aan de voorwand vastzit."""
    K = sn.kromme(OOR + OOR[:1], 6)[0][:-1]
    C, N = K.mean(axis=0), np.array((0.52, 0.36, -0.775)) / np.linalg.norm((0.52, 0.36, -0.775))
    u = np.array(OOR[0]) - 0.5 * (np.array(OOR[3]) + np.array(OOR[4]))
    u -= (u @ N) * N
    u /= np.linalg.norm(u)
    W = np.cross(u, N)                                                       # naar de voorrand
    V = np.stack([(K - C) @ u, (K - C) @ W], axis=-1)
    macht = lambda x, y: np.stack([np.ones_like(x), x, y, x * x, x * y, y * y], axis=-1)
    krom = np.linalg.lstsq(macht(V[:, 0], V[:, 1]), (K - C) @ N, rcond=None)[0]                                                       # de rand ligt niet precies in één vlak
    (lo, y0), (hi, y1) = V.min(axis=0), V.max(axis=0)
    omtrek = [tuple(p) for p in V.tolist()]

    def in_oor(P):
        """Van de voet (0) naar de punt (1), dwars, uit het vlak van de rand, en de afstand tot de rand."""
        Q = P - C
        x, y = Q @ u, Q @ W
        return (x - lo) / (hi - lo), y, Q @ N - macht(np.clip(x, lo, hi), np.clip(y, y0, y1)) @ krom, sn.veelhoek(x, y, omtrek)

    def schelp(P):
        t, y, n, d = in_oor(P)
        dik = .0035 + (np.interp(t, [0, .35, .7, 1], [.0065, .0100, .0125, .0055]) - .0035) * trap((y + .004) / .010)
        r, c = (np.interp(t, [0, .3, .7, 1], q) for q in ([.0220, .0230, .0170, .0090], [.0320, .0360, .0270, .0110]))
        q = (np.maximum(1 + (d - dik) / r, 0) ** 2.6 + (np.abs(np.minimum(n, 0)) / c) ** 2.6) ** (1 / 2.6)
        return ronde_kant((q - 1) * np.minimum(r, c) * 0.9, n - 0.0015, 0.003)

    def holte(P):
        t, y, n, d = in_oor(P)
        r, c = (np.interp(t, [0, .3, .7, 1], q) for q in ([.0140, .0150, .0100, .0050], [.0170, .0215, .0160, .0060]))
        return (np.hypot(np.maximum(1 + d / r, 0), np.minimum(n, 0) / c) - 1) * np.minimum(r, c) * 0.9
    laag, hoog = K.min(axis=0) - 0.045, K.max(axis=0) + 0.045
    kl.vorm(laag, hoog, schelp, k=0.004)
    return lambda: kl.vorm(laag, hoog, holte, k=0.0012, weg=True)


def _wenkbrauw(kl):
    """Brede band van de neuswortel over het oog, schuin omhoog tot in de voorwand van het oor."""
    rol(kl, [(.0340, .2445, -.1000), (.0500, .2440, -.0900), (.0680, .2405, -.0790), (.0860, .2375, -.0695), (.1030, .2380, -.0605)], [.0160, .0172, .0172, .0150, .0085], k=0.010)


def _ooraanzet(kl):
    """Het dikke binnenblad loopt van het oor over in de band. Hol de schelp pas hierna uit."""
    rol(kl, [(.063, .238, -.084), (.080, .238, -.073), (.093, .237, -.066),
             (.103, .238, -.059), (.116, .242, -.049)],
        [.015, .017, .0155, .012, .007], k=.008)


def _wangprofiel(a, g, h):
    """Reliëf onder de ogen. Gebruik voor de beschaduwde wang hetzelfde verloop (C)."""
    x = np.abs(a)
    zijde = trap((x-.042)/.023) * trap((.106-x)/.024)
    voor = trap((g-.154)/.040) * trap((.285-g)/.022)
    hoog = trap((h+.170)/.013) * trap((-.078-h)/.012)
    # Schuin oplopende ondersnijding, dan een brede kom en een rug naar de mondhoek.
    onder_band = -.0075 * np.exp(-((h+.104-.48*(x-.075))/.010)**2)
    kom = -.004 * np.exp(-((h+.121)/.016)**2)
    rug = .0055 * np.exp(-((h+.144+.50*(x-.075))/.011)**2)
    return zijde * voor * hoog * (onder_band+kom+rug)


def _wang(kl):
    """Verplaats de bestaande huid langs g. Zo blijft de dunne buitenwang heel."""
    wijk, P = kl._deel((-.108, .152, -.172), (.108, .287, -.076))
    P[..., 1] -= _wangprofiel(P[..., 0], P[..., 1], P[..., 2])
    kl.f[wijk] = monster(kl, P)


def _voorhoofd(kl, nieuw=False):
    """Aan één kant is het voorhoofd een vlak blok tot onder de haarlok, met een smalle gleuf naar het oor. Op het achterste kapiteel van
    F65733 zit dat blok aan de andere kant."""
    omtrek, voor = glad(BLOK + BLOK[:1])[:-1], glad(BLOK_G, 8)

    def blok(P):
        a, g, h = P[..., 0], P[..., 1], P[..., 2]
        voorkant = g - tabel(voor, a) - 0.10 * np.minimum(h + 0.085, 0) + 0.12 * np.maximum(h + 0.085, 0)
        return np.maximum(ronde_kant(sn.veelhoek(a, h, omtrek) * 0.95, voorkant, 0.013), 0.19 - g)
    kl.vorm((0.005, 0.18, -0.125), (0.10, 0.275, -0.035), blok, k=0.006)
    if nieuw:
        # Op de blokzijde eindigt de gleuf boven de oorvoet. Geen diepe, rechte
        # spleet door de hele aanzet. Positie op de scan B, diepte C.
        lijn = [(2479, 558), (2476, 569), (2478, 582), (2483, 595), (2489, 601)]
        vel = Vel(FOTO, 2458, 540, 2512, 620)
        vel.dal(lijn, [2, 5, 6, 5, 2], [0, .003, .005, .003, 0])
        vel.snede(lijn, [1, 3, 3, 2, 1], [0, .002, .003, .001, 0])
        vel.zacht(.0007)
        vel.leg(kl, (.060, .207, -.112), (.125, .280, -.030), recht=(.1, .4))
    else:
        gat(kl, FOTO.prik(kl, [(2473, 556), (2479, 552), (2483, 566), (2485, 584), (2488, 602), (2481, 608), (2475, 596), (2473, 577)]), NAAR, 0.014, schuin=0.20, k=0.004)


def _langs(L, breed, bodem, a, h):
    """Afstand in het vooraanzicht tot een lijn min de halve breedte daar, en de bodem op die plek."""
    beste, mee = np.full(a.shape, 1.0), np.zeros(a.shape)
    for i in range(len(L) - 1):
        x, y = L[i + 1] - L[i]
        f = np.clip(((a - L[i][0]) * x + (h - L[i][1]) * y) / (x * x + y * y), 0, 1)
        d = np.hypot(a - L[i][0] - f * x, h - L[i][1] - f * y) - (breed[i] + f * (breed[i + 1] - breed[i]))
        beste, mee = np.where(d < beste, d, beste), np.where(d < beste, bodem[i] + f * (bodem[i + 1] - bodem[i]), mee)
    return beste, mee


def _muil(kl):
    """De holte onder de bovenkaak, die achter de lip omhoog welft, en de lip eromheen: een plaat die met een diepe groef van de voet loskomt."""
    rand = glad([(0, -.1800), (.030, -.1810), (.055, -.1790), (.0670, -.1790), (.0745, -.1870), (.0775, -.1960)]) + glad(LIP_UIT[1:]) + [(0, -.2620)]
    rand += [(-x, y) for x, y in rand[-2:0:-1]]
    kl.vorm((0, 0.05, -0.320), (0.096, 0.300, -0.172), lambda P: np.maximum(sn.veelhoek(P[..., 0], P[..., 2], rand), tabel(BODEM, P[..., 2]) + 0.015 * np.minimum(np.abs(P[..., 0]) / 0.078, 1.2) ** 2.4 - P[..., 1]), k=0.0015, weg=True)
    kl.bol((0, 0.158, -0.2050), (0.0690, 0.0440, 0.0400), k=0.004, weg=True)
    # vanaf de bovenlip een rol langs de mondhoek, die daar tegen het lijf dicht zit
    rol(kl, [(.0650, .2140, -.1690), (.0735, .1950, -.1745), (.0785, .1700, -.1830), (.0785, .1500, -.1975), (.0765, .1355, -.2180), (.0755, .1240, -.2440)], [.0110, .0100, .0088, .0070, .0050, .0025], k=0.005)
    kl.worst([(.0800, .1620, -.1840), (.0818, .1470, -.1880), (.0835, .1340, -.1950), (.0840, .1260, -.2060)], [.0075, .0088, .0088, .0070], k=0.006)
    lip = glad(LIP_IN) + glad(LIP_UIT)
    kl.vorm((0, 0.07, -0.318), (0.10, 0.17, -0.187), lambda P: np.maximum(ronde_kant(sn.veelhoek(np.abs(P[..., 0]), P[..., 2], lip) * 0.95, P[..., 1] - tabel(LIP_G, P[..., 2]), 0.0075), 0.085 - P[..., 1]), k=0.0015)
    for lijn in GROEF:
        L = np.array(glad([q[:2] for q in lijn]))
        breed, bodem = (np.interp(np.linspace(0, len(lijn) - 1, len(L)), range(len(lijn)), [q[i] for q in lijn]) for i in (2, 3))

        def groef(P):
            d, g = _langs(L, breed, bodem, np.abs(P[..., 0]), P[..., 2])
            return np.maximum(d, (g - P[..., 1]) * 0.9)
        kl.vorm((0, 0.05, -0.33), (0.11, 0.20, -0.20), groef, k=0.0015, weg=True)
    kl.worst([(0, 0.103, -0.215), (0, 0.1025, -0.245), (0, 0.1035, -0.270), (0, 0.108, -0.295)], [0.0100, 0.0125, 0.0155, 0.0200], k=0.010)                      # tussen de sleuven door naar de plaat met het gat


def _in_de_muil(kl, licht=False):
    """Twee sleuven met een rand, daaronder een half ingebed bolletje, twee sikkels en de rand van de onderlip."""
    gat(kl, FOTO.prik(kl, [(2436, 833), (2441, 841), (2443, 853), (2441, 867), (2438, 880), (2424, 880), (2425, 862), (2426, 848), (2430, 838)]), (0, 1, 0), 0.032, schuin=0.03, k=0.0008)
    if licht:
        return
    kl.bol(FOTO.prik(kl, [(2437, 892)])[0] + (0.0005, -0.0025, 0), (0.0116, 0.0088, 0.0120), k=0.0035)
    R = Vel(FOTO, 2392, 808, 2500, 976)
    R.richel([(2421, 882), (2420, 862), (2422, 845), (2427, 834), (2434, 828), (2441, 833), (2445, 845)], [3.0, 3.0, 3.0, 3.0, 2.8, 2.4, 1.8], [.0035, .0048, .0048, .0048, .0044, .0028, .0008])
    R.snede([(2417, 884), (2415, 862), (2416, 845), (2420, 832), (2428, 822)], [2.4, 2.8, 2.8, 2.6, 1.6], [.0030, .0040, .0040, .0034, .0010])
    R.snede([(2417, 886), (2418, 898), (2426, 908), (2438, 910), (2448, 904)], [2.6, 3.6, 4.0, 3.6, 1.8], [.0040, .0080, .0085, .0060, .0010])
    R.richel([(2411, 894), (2415, 906), (2424, 914), (2435, 916), (2445, 910), (2449, 901)], [2.0, 3.0, 3.4, 3.4, 3.0, 1.8], [.0015, .0045, .0055, .0055, .0040, .0010])
    R.snede([(2408, 900), (2412, 914), (2424, 922), (2440, 923), (2453, 917), (2462, 907)], [4, 6, 7, 7, 6, 4], [.0050, .0090, .0085, .0070, .0045, .0010])
    R.zacht(0.0006)
    R.leg(kl, (0, 0.08, -0.345), (0.10, 0.22, -0.18))


def _snuit(kl, licht=False):
    """Bovenlip, snorkussens met lijnen erin, neusgaten en een tandje onder de lip. licht = alleen lip en kussens."""
    kl.worst([(0.030, 0.226, -0.1690), (0.052, 0.2225, -0.1670), (0.0680, 0.2110, -0.1710), (0.0760, 0.1850, -0.1760), (0.0800, 0.1520, -0.1810)], [0.0135, 0.0140, 0.0125, 0.0095, 0.0070], k=0.010)
    kl.vorm((0, 0.18, -0.215), (0.065, 0.28, -0.140), lambda P: (np.linalg.norm((P - np.array((0.0250, 0.2340, -0.1765))) / np.array((0.0265, 0.0270, 0.0215)), axis=-1) - 1) * 0.0215, k=0.004)
    kl.bol((0, 0.2230, -0.1760), (0.0140, 0.0240, 0.0160), k=0.006)
    if licht:
        return
    gat(kl, FOTO.prik(kl, [(2377, 710), (2382, 714), (2382, 719), (2378, 725), (2376, 734), (2373, 734), (2370, 724), (2371, 716)]), NAAR, 0.018, schuin=0.1, k=0.001)
    R = Vel(FOTO, 2362, 690, 2432, 766)
    R.snede([(2400, 699), (2402, 707), (2397, 717)], [1.6, 3.0, 1.4], [.0020, .0070, .0015])                                          # plooi naast de neusvleugel
    for lijn in ([(2380, 736), (2391, 727), (2405, 717)], [(2380, 743), (2394, 734), (2411, 724)], [(2384, 750), (2400, 742), (2418, 733)]):
        R.snede(lijn, [2.2, 3.4, 2.0], [.0005, .0014, .0003])
    R.zacht(0.0005)
    R.leg(kl, (0, 0.18, -0.21), (0.07, 0.30, -0.13))
    kl.worst(FOTO.prik(kl, [(2402, 756), (2411, 753), (2420, 748)]) - np.array((0, 0.003, 0.0020)), [0.0040, 0.0052, 0.0028], k=0.0015)


def _ogen(kl):
    """Dicht, bol ooglid met fijne plooien die van de neuswortel schuin omhoog waaieren; alleen naast de neus en in de buitenhoek is het diep."""
    kl.bol((0.0440, 0.2750, -0.1330), (0.0290, 0.0330, 0.0240), k=0.012, weg=True)
    kl.bol((0.0500, 0.2210, -0.1310), (0.0225, 0.0235, 0.0225), k=0.012)
    kl.bol((0.0285, 0.2460, -0.1290), (0.0075, 0.0150, 0.0190), k=0.007, weg=True)
    R = Vel(FOTO, 2376, 612, 2486, 722)
    R.plaat([(2436, 638), (2443, 632), (2453, 631), (2460, 635), (2459, 645), (2453, 655), (2446, 650), (2439, 647)], -.0095, flank=6)                          # buitenhoek
    R.richel([(2409, 652), (2418, 644), (2428, 638), (2438, 636)], [2.0, 3.6, 3.8, 2.2], [.0004, .0026, .0030, .0006])                                          # de bovenste plooi vangt licht
    R.snede([(2390, 664), (2399, 659), (2410, 653), (2422, 648), (2436, 643)], [2.6, 3.8, 3.6, 3.2, 2.0], [.0030, .0070, .0052, .0034, .0008])
    R.snede([(2394, 676), (2402, 671), (2412, 665), (2424, 659), (2436, 653)], [2.8, 4.0, 3.6, 3.0, 2.0], [.0034, .0070, .0044, .0018, .0])
    R.snede([(2399, 688), (2407, 684), (2417, 679), (2428, 674)], [2.8, 3.8, 3.6, 2.6], [.0030, .0050, .0026, .0])
    R.snede([(2389, 651), (2396, 647), (2404, 642), (2412, 636)], [2.4, 3.0, 2.6, 1.6], [.0014, .0030, .0020, .0004])
    R.dal([(2452, 664), (2457, 676), (2461, 690), (2459, 700)], [5, 8, 8, 5], [.0008, .0036, .0040, .0006])                          # tussen het lid en de wang
    R.dal([(2418, 694), (2430, 698), (2441, 699), (2450, 695)], [5, 8, 8, 5], [.0008, .0030, .0028, .0006])                          # onder het lid
    R.zacht(0.0006)
    R.leg(kl, (0, 0.16, -0.19), (0.092, 0.30, -0.080), recht=(0.10, 0.35))


def _voet(kl, licht=False):
    """Onder de muil een plaat met een gat, die in twee benen uitloopt over de rok en de halsring heen. licht = zonder gat en lijnen."""
    rok_r = [(-.392, .050), (-.3725, .110), (-.369, .1250), (-.366, .1368), (-.360, .1385), (-.354, .1372), (-.350, .1375), (-.335, .1345), (-.315, .1305), (-.290, .1285), (-.27, .127)]
    rok_h = [(0, -.285), (10, -.300), (17, -.310), (23, -.311), (30, -.308), (39, -.303), (43, -.314), (46, -.326), (49, -.337), (53, -.3440), (60, -.3480), (75, -.3485), (90, -.3465)]          # bovenrand, in graden vanaf de voorkant
    plaat_r = [(-.388, .1290), (-.380, .1370), (-.374, .1415), (-.364, .1440), (-.352, .1425), (-.338, .1395), (-.316, .1360), (-.302, .1310), (-.288, .1240), (-.275, .1165), (-.262, .1100), (-.250, .1040)]
    omtrek = [(0, -.248), (.0135, -.252), (.0155, -.268), (.0190, -.281), (.0245, -.2925), (.0268, -.304), (.0285, -.320), (.0310, -.335), (.0380, -.350), (.0460, -.361), (.0600, -.3695), (.0640, -.3745), (.0540, -.3780),
              (.0400, -.3800), (.0285, -.3795), (.0240, -.374), (.0200, -.366), (.0125, -.350), (.0080, -.3385), (0, -.3385)]
    omtrek += [(-x, y) for x, y in omtrek[-2:0:-1]]
    tussen = [(-.0075, -.336), (.0075, -.336), (.0125, -.350), (.0200, -.366), (.0300, -.390), (-.0300, -.390), (-.0200, -.366), (-.0125, -.350)]
    straal = lambda P: np.hypot(P[..., 0], P[..., 1])

    def rok(P):
        hoek = np.degrees(np.arctan2(np.abs(P[..., 0]), np.maximum(P[..., 1], 1e-6)))
        return ronde_kant(straal(P) - tabel(rok_r, P[..., 2]), (P[..., 2] - tabel(rok_h, hoek)) * 0.8, 0.004)
    kl.vorm((0, 0, -0.392), (0.15, 0.15, -0.27), rok, k=0.004)
    kl.vorm((0, 0.07, -0.382), (0.03, 0.17, -0.336), lambda P: np.maximum(np.maximum(sn.veelhoek(P[..., 0], P[..., 2], tussen), 0.1195 - straal(P)), P[..., 2] + 0.330), k=0.001, weg=True)     # tussen de benen terug tot op de hals
    kl.vorm((0, 0.07, -0.391), (0.075, 0.17, -0.255), lambda P: ronde_kant(np.maximum(straal(P) - tabel(plaat_r, P[..., 2]), 0.110 - straal(P)), sn.veelhoek(np.abs(P[..., 0]), P[..., 2], omtrek) * 0.95, 0.0050), k=0.0015)
    if licht:
        return
    gat(kl, [(0.0098 * math.cos(q), 0.1365, -0.3160 + 0.0092 * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 17)[:-1]], (0, 1, 0), 0.024, schuin=0.12, n=0)
    R = Vel(FOTO, 2396, 930, 2566, 1060)
    R.snede([(2408, 978), (2413, 996), (2422, 1013), (2432, 1025), (2441, 1037)], [1.6, 2.4, 2.6, 2.6, 2.0], [.0012, .0042, .0046, .0046, .0030])             # dubbele lijn langs de binnenkant
    R.richel([(2404, 988), (2411, 1004), (2420, 1018), (2431, 1034)], [2.0, 2.6, 2.6, 2.4], [.0010, .0018, .0018, .0014])
    R.plaat([(2464, 987), (2456, 992), (2449, 999), (2452, 1007), (2460, 1013), (2470, 1015), (2480, 1009), (2471, 1007), (2466, 1001), (2464, 994)], -.0120, flank=2.5)     # sikkel in de rok
    R.plaat([(2466, 988), (2476, 985), (2486, 989), (2491, 998), (2487, 1008), (2479, 1009), (2471, 1006), (2466, 999)], .0022, flank=4, bol=.0010)
    R.richel([(2434, 964), (2436, 984), (2442, 1002), (2453, 1016), (2468, 1024)], [2.0, 3.2, 3.4, 3.4, 2.0], [.0008, .0022, .0024, .0022, .0008])
    R.zacht(0.0005)
    R.leg(kl, (0, 0.05, -0.390), (0.12, 0.17, -0.27))


def _leg_rond(kl, R, laag, hoog, ver=0.03, sterk=0.92):
    """Legt reliëf om de klok heen: s = weg langs de omtrek op h -0,25, met 0 in het midden van de lange kant en 0,117 op de hoek."""
    w = np.linspace(0, math.pi / 2, 400)
    r = (np.cos(w) ** 4 + np.sin(w) ** 4) ** -0.25
    x, y = 0.1125 * r * np.cos(w), 0.1350 * r * np.sin(w)
    weg = np.concatenate([[0], np.cumsum(np.hypot(np.diff(x), np.diff(y)))])
    wijk, P = kl._deel(np.array(laag, float), np.array(hoog, float))
    h, f = P[..., 2], kl.f[wijk]
    s = np.interp(np.arctan2(np.abs(P[..., 1]) / tabel(RG, h), np.abs(P[..., 0]) / tabel(RA, h)), w, weg)
    kl.f[wijk] = f - R.op(s, h) * sterk * np.clip((ver - np.abs(f)) / (0.3 * ver), 0, 1)


def _zijkant(kl):
    """De lange kant. In het midden een smal staand blad waarvan de punt omkrult; erachter vandaan twee stelen die elkaar in het midden raken
    en naar buiten oprollen, met een geboord oog. Links en rechts hangen twee dikke lokken langs de muil naar beneden."""
    vel = lambda: Relief((-0.004, -0.374), (0.160, -0.02))
    een = lambda lijn, b, h: [(lijn, b, h)]
    # staand blad, net boven de halsring
    R = vel()
    op = lambda q: [(x, -.17 + (h + .17) * .843) for x, h in q]
    lob = lambda voet, a, b, s=1.0, h=(.010, .0140, .0175, .0190): [(op([voet, *a]), [.0046 * s, .0086 * s, .0104 * s, .0080 * s], h), (op([voet, *b]), [.0046 * s, .0084 * s, .0100 * s, .0076 * s], h)]
    R.blad([een(op([(0, -.374), (0, -.330), (0, -.270), (0, -.215), (0, -.170)]), [.0072, .0070, .0066, .0064, .0062], [.0010, .0165, .0200, .0215, .0215]),
            lob((.0070, -.368), [(.0170, -.352), (.0320, -.340), (.0460, -.336)], [(.0165, -.350), (.0290, -.331), (.0400, -.318)], 1.05, [.008, .0115, .0135, .0135]),
            lob((.0066, -.350), [(.0130, -.316), (.0250, -.294), (.0400, -.284)], [(.0125, -.314), (.0215, -.288), (.0300, -.266)], 1.10),
            lob((.0062, -.312), [(.0110, -.272), (.0200, -.249), (.0320, -.238)], [(.0104, -.270), (.0165, -.243), (.0225, -.222)], 1.0),
            lob((.0058, -.268), [(.0090, -.228), (.0155, -.207), (.0245, -.196)], [(.0086, -.226), (.0118, -.201), (.0150, -.182)], .85)], spiegels=(0.0,))
    for lijn in ([(.018, -.350), (.031, -.336), (.046, -.326)], [(.0135, -.313), (.0235, -.291), (.035, -.275)], [(.0112, -.269), (.0185, -.246), (.0270, -.230)], [(.0092, -.225), (.0138, -.204), (.0195, -.189)]):
        R.groef(op(lijn), [.0022, .0036, .0036], [0.0, .0022, .0024])
    for p, r in (((.0365, -.3080), .0036), ((.0280, -.2600), .0034), ((.0200, -.2150), .0030)):
        R.gat(op([p])[0], r, .010)
    # lokken langs de muil, de grote met een opstaande rand
    M = vel()
    M.blad([een([(.1180, -.1560), (.1140, -.1880), (.1082, -.2180), (.1015, -.2480), (.0905, -.2720), (.0740, -.2830), (.0560, -.2835), (.0410, -.2760)], [.0120, .0185, .0200, .0205, .0185, .0150, .0120, .0085], [.001, .0060, .0085, .0100, .0125, .0145, .0155, .0140]),
            een([(.0660, -.1560), (.0625, -.1850), (.0600, -.2150), (.0565, -.2400), (.0500, -.2620)], [.0070, .0120, .0145, .0130, .0085], [.004, .0125, .0150, .0165, .0165])], vloer=(0.5, 0.75, 0.88, 0.75, 0.25), rond=3.6, over=1.0, onder=1.0)
    M.rib([(.1310, -.1780), (.1275, -.2050), (.1230, -.2350), (.1160, -.2640), (.1030, -.2880), (.0850, -.2965), (.0650, -.2945)], [.0030, .0042, .0044, .0044, .0042, .0036, .0024], [.0030, .0080, .0105, .0125, .0150, .0165, .0150])
    M.groef([(.1085, -.2550), (.1040, -.2690), (.0960, -.2825), (.0800, -.2885), (.0620, -.2860), (.0480, -.2790)], [.0020, .0034, .0044, .0046, .0042, .0026], [.0010, .0070, .0130, .0135, .0110, .0020])
    # stelen en voluten, met een bandje eromheen en een knopje ertussen
    V = vel()
    hart = (.0405, -.0680)
    krul = [(hart[0] + r * math.cos(w), hart[1] + r * math.sin(w)) for f in np.linspace(0, 1, 34) for r, w in [(.0285 * (.0078 / .0285) ** f, math.pi * (1 - 3.3 * f))]]
    n = len(krul)
    V.vlak([(hart[0] + .0300 * math.cos(w), hart[1] + .0290 * math.sin(w)) for w in np.linspace(0, 2 * math.pi, 40)[:-1]], .0060)
    steel = [(.0350, -.2500), (.0340, -.2150), (.0290, -.1800), (.0200, -.1450), (.0135, -.1150), (.0118, -.0900)] + krul
    V.rib(steel, [.0062] * 6 + np.linspace(.0062, .0040, n).tolist(), [.012, .015, .017, .018, .019, .019] + np.linspace(.0190, .0165, n).tolist(), rond=3.4)
    V.groef(steel[1:-3], [.0024] * 5 + np.linspace(.0024, .0016, n - 3).tolist(), [0, .0022, .0026, .0026, .0026] + np.linspace(.0026, .0014, n - 3).tolist())
    V.gat(hart, .0046, .016)
    V.rib([(-.003, -.1080), (.0190, -.1080)], [.0060, .0060], [.0225, .0205], rond=3.0)
    V.rib([(.0004, -.090), (.0004, -.066), (.0004, -.050)], [.0030, .0052, .0040], [.013, .0165, .0150], rond=2.4)
    # blad met een punt, dat van onder de slaap over het begin van de lokken hangt
    W = vel()
    W.blad([[([(.0930, -.1080), (.0860, -.1200), (.0770, -.1390), (.0670, -.1660)], [.0060, .0110, .0120, .0040], [.004, .0125, .0150, .0125]),
             ([(.0930, -.1080), (.0820, -.1110), (.0670, -.1110), (.0530, -.1080)], [.0060, .0095, .0080, .0032], [.004, .0135, .0170, .0155])],
            een([(.12, -.05), (.12, -.049)], [.001, .001], [0, 0])], vloer=(1, 1, 1, 1))
    W.groef([(.0890, -.1140), (.0830, -.1260), (.0760, -.1410), (.0695, -.1560)], [.0024, .0036, .0034, .0020], [.0005, .0026, .0028, .0008])
    R.h = np.maximum.reduce([R.h, M.h, V.h, W.h])
    for lijn, b, d in (([(.0480, -.1300), (.0475, -.1600), (.0445, -.2000), (.0400, -.2300)], [.0050, .0060, .0050, .0030], [.004, .013, .012, .004]),        # tussen lok en steel
                       ([(.0000, -.1220), (.0000, -.1450)], [.0060, .0100], [.008, .010])):                                           # tussen de twee stelen
        q, t, _ = R._bij(lijn, b)
        R.h -= np.interp(t, np.linspace(0, 1, len(d)), d) * np.clip(1 - q ** 2, 0, 1)
    R.gat((.0300, -.2660), .0036, .010)
    R.gat((.0385, -.2230), .0024, .007)
    R.zacht(0.0005)
    _leg_rond(kl, R, (0.05, 0, -0.3490), (0.174, 0.160, -0.02))
    _bladpunt(kl)


def _bladpunt(kl):
    """De punt van het staande blad krult naar buiten om en hangt als een schelp voor de steen, met golfjes langs de rand."""
    K, T = sn.kromme([(0.1220, 0.0, -0.2060), (0.1255, 0.0, -0.1880), (0.1285, 0.0, -0.1760), (0.1325, 0.0, -0.1705), (0.1360, 0.0, -0.1735), (0.1362, 0.0, -0.1810)], 5)
    breed = [.0080, .0110, .0130, .0145, .0140, .0115]
    opzij = np.cross(T[0], (1.0, 0, 0))
    N = np.cross(opzij / np.linalg.norm(opzij), T)
    lang, wijd = np.linalg.norm(np.diff(K, axis=0), axis=1).sum(), max(breed)

    def schelp(t, w, h):
        f, w = t / lang, np.abs(w)
        b = np.interp(f, np.linspace(0, 1, len(breed)), breed)
        golf = np.cos(np.pi * 2.5 * np.clip(w / wijd, 0, 1)) ** 2
        eind = lang * (1 - 0.30 * np.clip(w / wijd, 0, 1.2) ** 2) - 0.0024 * (1 - golf)
        dik = np.interp(f, [0, 1], [.0050, .0034]) * np.sqrt(np.clip(1 - np.minimum(w / b, 1) ** 6, 0.02, 1))
        buig = -0.004 * (w / b) ** 2 * np.clip(f * 1.6 - 0.2, 0, 1)
        nerf = 0.0016 * golf * np.clip(f * 2.4 - 0.9, 0, 1)
        return np.maximum(np.maximum(np.abs(h - buig) - dik - np.where(h > buig, nerf, 0), (w - b) * 0.8), t - eind) * 0.8
    kl.langs(K, N / np.linalg.norm(N, axis=1)[:, None], schelp, wijd + 0.014, k=0.003)


def _hoek(kl):
    """Naast de muil: een druppelgat achter het hangende blad, een ondiepe schaal tussen mondrand en lok, en daaronder een lobje in zijn eigen groef."""
    prik = lambda *q: FOTO.prik(kl, q)
    schuin = (0.50, 0.82, -0.28)
    kl.worst([(0.0850, 0.1290, -0.1800), (0.0868, 0.1240, -0.2200), (0.0880, 0.1170, -0.2620)], [0.0100, 0.0095, 0.0080], k=0.008)
    kl.bol((0.0850, 0.1400, -0.2255), (0.0066, 0.0135, 0.0255), k=0.0020, weg=True)
    gat(kl, prik((2513, 704), (2505, 713), (2500, 729), (2503, 745), (2512, 755), (2521, 753), (2527, 742), (2528, 722), (2523, 710)), schuin, 0.026, schuin=0.10)
    gat(kl, prik((2514, 754), (2520, 768), (2530, 784), (2542, 795), (2549, 791), (2538, 783), (2529, 768), (2523, 754)), schuin, 0.009)
    gat(kl, prik((2483, 888), (2490, 877), (2496, 890), (2506, 884), (2511, 887), (2508, 893), (2498, 899), (2491, 905), (2483, 902)), (0.45, 0.85, -0.25), 0.016, schuin=0.20)
    gat(kl, prik((2523, 812), (2532, 810), (2540, 816), (2541, 832), (2540, 846), (2533, 839), (2527, 827)), (0.62, 0.74, -0.25), 0.010, schuin=0.35, k=0.0025)      # driehoekig gat tussen de twee lokken
    kl.worst([(0.0888, 0.1160, -0.2860), (0.0852, 0.1135, -0.2945)], [0.0098, 0.0092], k=0.0015)


def _haar(kl):
    """Haarlok op het voorhoofd: vier strengen op een kussen, met donkere gaten ertussen. Links en rechts verschillen."""
    omtrek = FOTO.vlak((2316, 610), (2328, 592), (2345, 581), (2370, 566), (2396, 562), (2412, 570), (2414, 590), (2404, 612), (2390, 628), (2370, 636), (2348, 640), (2326, 632))

    def kussen(P):
        return np.maximum(ronde_kant(sn.veelhoek(*FOTO.plek(P), omtrek) * 0.9, (P[..., 1] - tabel(HAAR_G, P[..., 2]) + 0.0060) * 0.95, .016), .16 - P[..., 1])
    kl.vorm((-.085, .15, -.125), (.080, .29, -.018), kussen, k=0.012)
    streng = lambda lijn, breed, k=0.0018, uit=0.0: rol(kl, [tuple(p) for p in FOTO.op_profiel(lijn, HAAR_G, uit)], B(*breed), k=k, n=5)
    streng([(2342, 582), (2336, 593), (2336, 604), (2341, 615), (2339, 628), (2336, 636)], [3.5, 8.5, 11, 11.5, 11, 8.5])
    streng([(2388, 548), (2388, 562), (2388, 577), (2383, 591), (2376, 604), (2370, 616), (2367, 629)], [13, 13, 12.5, 11, 10, 9, 7.5])
    streng([(2368, 560), (2371, 571), (2374, 581), (2374, 592), (2371, 603)], [4.0, 5.0, 5.5, 5.0, 3.0], k=0.0010, uit=0.0010)
    streng([(2391, 632), (2392, 621), (2397, 608), (2408, 593), (2423, 580), (2437, 574)], [4, 7, 8.5, 11, 14, 11], k=0.0016, uit=0.0050)
    R = Vel(FOTO, 2292, 540, 2478, 662)
    R.plaat([(2351, 616), (2357, 606), (2361, 622), (2360, 638), (2353, 644), (2346, 638)], -.0100, flank=4.0)
    R.plaat([(2400, 590), (2399, 581), (2403, 573), (2409, 572), (2407, 583)], -.0110, flank=2.5)
    R.plaat([(2391, 604), (2385, 614), (2384, 626), (2386, 636), (2378, 635), (2376, 625), (2382, 612)], -.0080, flank=3.0)
    R.zacht(0.0008)
    R.leg(kl, (-.075, .17, -.125), (.080, .30, -.018), ver=0.05, recht=(0.05, 0.25))


def _spiegel_steen(kl, doel):
    """Dun één korte kant uit, trianguleer en spiegel dan in het midden van de steen.

    De eerste rij van het celnet ligt een halve stap naast g = 0. De vrije rand
    tussen schacht en dekplaat hoort op het spiegelvlak. Deel die punten aan de
    naad en draai de vlakvolgorde om. Zo kiezen beide koppen dezelfde diagonalen.
    """
    import bmesh
    import bpy

    punten, vlakken = kl.gaas(doel // 2, gelijk=False)
    me = bpy.data.meshes.new("Halve kelk")
    me.from_pydata(punten, [], vlakken)
    bm = bmesh.new()
    bm.from_mesh(me)
    bpy.data.meshes.remove(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.00005)
    naad = {v for v in bm.verts if v.is_boundary and v.co.y < .020 and -.385 < v.co.z < -.024}
    # Neem ook de uiteinden binnen de aansluitingen mee.
    for v in naad | {e.other_vert(v) for v in naad for e in v.link_edges if e.is_boundary}:
        v.co.y = 0
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.00005)
    bmesh.ops.triangulate(bm, faces=list(bm.faces))
    # Een driehoek met drie randpunten ligt nu geheel in het spiegelvlak.
    # Bij herhaling zou hij een dubbele binnenwand vormen.
    midden = [f for f in bm.faces if all(v.co.y == 0 for v in f.verts)]
    bmesh.ops.delete(bm, geom=midden, context="FACES")
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context="VERTS")
    bm.verts.index_update()
    P = [(v.co.y, v.co.x, v.co.z) for v in bm.verts]
    V = [tuple(v.index for v in reversed(list(f.verts))) for f in bm.faces]
    bm.free()
    ander = []
    for i, (g, a, h) in enumerate(P[:]):
        ander.append(i if g == 0 else len(P))
        if g != 0:
            P.append((-g, a, h))
    return P, V + [tuple(ander[i] for i in reversed(q)) for q in V]


@sn.bewaar
def beeldwerk(stap=0.0013, doel=48000, licht=False, nieuw=False):
    """De gebeeldhouwde kelk tussen dekplaat en halsring. licht = alleen de grote vormen, met de kieren dicht, voor weinig driehoeken."""
    kl = _massa(stap)
    _zijkant(kl)
    holte = _oor(kl)
    _wenkbrauw(kl)
    if nieuw:
        _ooraanzet(kl)
    holte()
    _muil(kl)
    if not licht or nieuw:
        _in_de_muil(kl, licht)
    # Ook in de nieuwe lichte vorm eerst de volle wangen, oogleden en haarlok.
    # Anders verdwijnt vóór het uitdunnen al een deel van het gezicht.
    grof = licht and not nieuw
    _snuit(kl, grof)
    if not grof:
        _ogen(kl)
    _voet(kl, grof)
    if grof:
        kl.dicht(2)
    else:
        _hoek(kl)
        uitklappen(kl)                                                        # vanaf hier verschillen links en rechts
        _voorhoofd(kl, nieuw)
        if nieuw:
            _wang(kl)
        _haar(kl)
        kl.strijk(0.30)
        if nieuw:
            kl.dicht(2 if licht else 0)
            return _spiegel_steen(kl, doel)
    kl.ook_g()                                                                # de andere korte kant is het spiegelbeeld
    P, V = kl.gaas(doel, gelijk=False)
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


def kapiteel(fijnheid=2, *, nieuw=False, vergelijk=False):
    """(punten, vlakken) van het hele kapiteel, x langs de muur, z = 0 op de bovenkant van de dekplaat. fijnheid: 2 = volledig, 1 = lichte
    kijker, 0 = webmodel."""
    if fijnheid == 2:
        # Na het lassen en de GLB-export heeft de oude steen 49.560 driehoeken.
        # Behalve de kelk komen er nog 1.692 van de halsring en de plaat bij.
        stuk = beeldwerk(doel=47868 if vergelijk else 96000, nieuw=True) if nieuw else beeldwerk()
    elif fijnheid:
        stuk = beeldwerk(.0020, 1780, True, nieuw=True) if nieuw else beeldwerk(.0030, 2080, True)
    else:
        stuk = klok()
    return sn.voeg(stuk, dekplaat(fijnheid > 0), halsring((7, 16, 64)[fijnheid]))
