"""Kapiteel van de grote zuilen in de hal (B1.5, 8 keer), naar F65730 (1895), F65731 (1892), F65729 (1895) en F33161.

Onder elke boog hangt een dierenkop voorover: ramshoorns, een dot krulhaar tot over de lijst van de dekplaat, een open bek en een lange
hals met geschulpt blad. Onder het dier hangt een lange slinger van blad. Aan de twee kanten van de muur draagt een console de ronde uitbouw
van de plaat, tussen twee voluten; hij rolt als een tong over de halsring. Van die console zijn er twee ontwerpen, kruislings verdeeld:
schild = een glad schild met een rij schijfjes en een holle hals, blad = een groot overhangend acanthusblad en een hals met een rib van
schulpen. Onder de tong hangt een slinger van klokjes (tros), een kelk met een dennenappel (kelk_en_appel) of een palmet. Tussen de console en
het dier ligt een blad op de kelk. De muurzuilen hebben het blad met de palmet, en aan de muurkant geen dier.

Eerst staat er één dichte massa (kelk, console, kop, hals), en daar wordt de rest uit gehakt. De lichte uitvoering is een eigen vorm met alleen
de grote delen (Grof).

Assen: a = dwars op de bogen (console), g = langs de bogen (dier), h = omhoog met 0 op de bovenkant van de dekplaat. Eén kwart wordt
gekneed en twee keer gespiegeld. De maten komen uit driehoeksmeting tussen F65730, F65731 en F33161. Op de foto's is de schacht onder de
halsring dunner dan in het model (959-3210 en de zuil gaan voor): wat over de ring hangt ligt daarom 2,5 cm verder naar buiten.
"""
import math

import numpy as np

from ..perron.beeldhouw import Klei
from . import snijwerk as sn
from .blok import Blok, beide
from .gezicht import krul
from .hakken import Foto, Vel, gat, glad as vloeiend, ronde_kant, tabel, trap

HOOG = (0.530, 0.475, -0.100)
TROMMEL = (0.275, 0.205)          # hart uit de as en straal van de trommel onder de uitbouw
ONDER = -1.135
# De camera van F65730, gezien vanuit de zuil op x 5,125 / y 10,602: het scherpste zicht, schuin op de hoek tussen het dier en de console. De
# verschuiving is bijgesteld zodat de dekplaat en de halsring van die zuil op hun plaats vallen. De fijne lijnen staan in beeldpunten van die foto.
FOTO = Foto(dict(positie_m=(14.089, 2.3223, 2.228), kijk_graden=(156.656, 0.0, -0.06), brandpunt_mm=41.506, verschuiving=(0.02173, 0.13391), beeld_px=(3307, 2563)),
            plaats=(5.125, 10.602, 5.26), assen=((1, 0, 0), (0, -1, 0), (0, 0, 1)), hart=(2900, 830), maat=335)
# Dezelfde foto, gezien vanuit de voorste zuil (x 5,125 / y 4,986): daar is de kop van opzij te zien.
VOORSTE = Foto(dict(positie_m=(14.089, 2.3223, 2.228), kijk_graden=(156.656, 0.0, -0.06), brandpunt_mm=41.506, verschuiving=(0.03201, 0.13270), beeld_px=(3307, 2563)),
               plaats=(5.125, 4.986, 5.26), assen=((1, 0, 0), (0, -1, 0), (0, 0, 1)), hart=(955, 600), maat=416)
SCHACHT = 0.250
# De scherpe rand tussen de voorkant en de zijkant van de console, van de lip omhoog tot boven op de voluut: hoogte, uit de as, opzij.
RAND = np.array([(-0.424, 0.398, 0.106), (-0.404, 0.403, 0.103), (-0.377, 0.412, 0.102), (-0.350, 0.422, 0.104), (-0.329, 0.4275, 0.108), (-0.302, 0.4295, 0.1155), (-0.280, 0.4255, 0.1205), (-0.262, 0.4180, 0.1260), (-0.245, 0.4095, 0.1330),
                 (-0.231, 0.400, 0.1407), (-0.220, 0.389, 0.1500), (-0.213, 0.378, 0.1594), (-0.2085, 0.367, 0.1688), (-0.2065, 0.355, 0.1786)])
VELD = np.array([(-0.424, 0.402, 0.034), (-0.404, 0.408, 0.035), (-0.331, 0.427, 0.043), (-0.300, 0.436, 0.052), (-0.272, 0.443, 0.066), (-0.250, 0.449, 0.083), (-0.225, 0.455, 0.100), (-0.205, 0.459, 0.112)])        # hoogte, uit de as, halve breedte

# De zijkant van de console is één gedraaid vlak: bij de voluut 40 graden naar voren gekeerd, langs de hals recht opzij. De omtrek is op dat
# vlak getekend (x naar voren, h omhoog; x = 0 op het hart van de voluut) en komt van F65730: deze kant is daar bijna recht van voren te zien.
# Van de voorrand over de voluut, om de schijf heen, het gat ernaast in en uit, en langs de hals naar beneden en weer omhoog.
OOG = (0.0, -0.278)
ZIJKANT = [(0.0130, -0.2065), (-0.0130, -0.2100), (-0.0340, -0.2280), (-0.0450, -0.2520), (-0.0455, -0.2760), (-0.0400, -0.2970), (-0.0270, -0.3130), (-0.0080, -0.3190), (0.0100, -0.3160), (0.0240, -0.3060), (0.0325, -0.2920), (0.0345, -0.2760), (0.0290, -0.2610), (0.0180, -0.2510), (0.0110, -0.2460),
           (0.0200, -0.2470), (0.0340, -0.2590), (0.0480, -0.2820), (0.0580, -0.3080), (0.0635, -0.3260), (0.0625, -0.3290), (0.0450, -0.3315), (0.0220, -0.3360), (0.0000, -0.3440), (-0.0180, -0.3520), (-0.0330, -0.3600), (-0.0430, -0.3680), (-0.0600, -0.3810), (-0.0850, -0.3970),
           (-0.1040, -0.4160), (-0.1220, -0.4460), (-0.1335, -0.4850), (-0.1385, -0.5300), (-0.1370, -0.5620), (-0.1300, -0.6000), (-0.0900, -0.6000), (-0.0940, -0.5830), (-0.1050, -0.5620), (-0.1065, -0.5300), (-0.1015, -0.4850), (-0.0890, -0.4460), (-0.0690, -0.4160),
           (-0.0420, -0.3970), (-0.0150, -0.3910), (0.0100, -0.3930), (0.0270, -0.4020), (0.0410, -0.4160), (0.0510, -0.4235)]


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


class Steen(Klei):
    """Klei voor de volledige uitvoering, met alle fijne sneden."""
    fijn, blok = True, Blok


class GrofBlok(Blok):
    """Reliëf zonder de smalle sneden en boorgaten."""
    def vouw(self, lijn, breed, diep):
        if np.max(breed) >= 0.0085:
            super().vouw(lijn, breed, diep)

    def boor(self, omtrek, tot=None, flank=0.003):
        if min(np.ptp([p[i] for p in omtrek]) for i in (0, 1)) >= 0.030:
            super().boor(omtrek, tot, flank)

    def klaar(self, zacht):
        return super().klaar(max(zacht, 0.0030))


class Grof(Klei):
    """Klei voor de lichte uitvoering: alleen de grote vormen. Wat smaller is dan 2 cm scheurt bij het vereenvoudigen van het gaas."""
    fijn, blok = False, GrofBlok

    def worst(self, lijn, stralen, k=0.01, weg=False):
        if np.max(stralen) >= 0.010:
            super().worst(lijn, stralen, k, weg)

    def bol(self, hart, straal, k=0.01, draai=0.0, weg=False):
        if np.max(straal) >= 0.022:
            super().bol(hart, straal, k, draai, weg)


def _hoek(P):
    return np.degrees(np.arctan2(P[..., 1], P[..., 0]))


# Achterrand van de hals van het dier: hoogte, hoek. Gemiddelde van de twee zuilen op F65730, die hier 1 tot 2 cm verschillen.
ACHTER = ([-0.600, -0.565, -0.550, -0.530, -0.510, -0.480, -0.450, -0.420, -0.395, -0.370, -0.340, -0.330], [35.0, 36.5, 37.8, 39.8, 41.6, 43.0, 43.6, 44.2, 45.0, 46.6, 48.6, 49.5])
# Het blad op de kelk, uitgerold: opzij (0 = 48 graden, 4,2 mm per graad naar de console toe) en hoogte. Een ronde top, en naast het dier drie
# lobben; de inkepingen ertussen liggen op F65730 bij beide zuilen op dezelfde hoogte.
BLAD = [(0.1680, -0.5940), (0.1680, -0.3500), (0.1300, -0.3440), (0.1080, -0.3320), (0.0920, -0.3190), (0.0780, -0.3125), (0.0670, -0.3115), (0.0615, -0.3155), (0.0560, -0.3105), (0.0440, -0.3085), (0.0310, -0.3105), (0.0195, -0.3160),
        (0.0110, -0.3250), (0.0070, -0.3380), (0.0075, -0.3560), (0.0115, -0.3730), (0.0175, -0.3840), (0.0270, -0.3900), (0.0185, -0.3945), (0.0165, -0.4030), (0.0185, -0.4200), (0.0230, -0.4400), (0.0320, -0.4640),
        (0.0460, -0.4775), (0.0380, -0.4830), (0.0355, -0.4950), (0.0390, -0.5150), (0.0460, -0.5400), (0.0560, -0.5650), (0.0640, -0.5940)]


def blad(kl):
    """Het blad op de kelk, tussen de console en het dier: één huid die bovenaan naar voren buigt. De lobben hebben een opstaande rand, en van
    elke inkeping loopt een groef schuin omlaag naar de console."""
    b = kl.blok((-0.012, -0.606), (0.176, -0.290), 0.0008, -0.050)
    in_ = b.binnen(BLAD, 3)
    m = 0.0060
    b.h = 0.0012 * np.exp(-((in_ - 0.0070) / 0.0060) ** 2) - 0.0022 * np.exp(-((in_ - 0.0210) / 0.0100) ** 2) - m * (1 - np.sqrt(1 - (1 - np.clip(in_ / m, 0, 1)) ** 2))
    for lijn, breed, diep in (([(0.0265, -0.3900), (0.0360, -0.3865), (0.0500, -0.3875), (0.0670, -0.3925), (0.0850, -0.4010)], [0.0050, 0.0050, 0.0040, 0.0046, 0.0030], [0.0080, 0.0075, 0.0045, 0.0060, 0.0]),
                              ([(0.0450, -0.4775), (0.0530, -0.4825), (0.0650, -0.4915), (0.0760, -0.5075), (0.0810, -0.5260)], [0.0050, 0.0062, 0.0066, 0.0056, 0.0030], [0.0085, 0.0095, 0.0085, 0.0060, 0.0]),
                              ([(0.0615, -0.3155), (0.0600, -0.3260), (0.0620, -0.3400)], [0.0034, 0.0034, 0.0024], [0.0060, 0.0030, 0.0])):
        b.vouw(vloeiend(lijn), breed, diep)
    b.zacht(0.0008)
    kant = Blok(b.laag, (b.x[-1], b.y[-1]), b.stap, -0.050)
    kant.h = in_

    def huid(P):
        h, q = P[..., 2], _hoek(P)
        r, R = rond(P, *kelkmaat(h))
        w = np.radians(q)
        top = 0.2745 / (np.sin(w) + 0.37 * np.cos(w)) - rond(P, *kelkmaat(-0.311))[1]                # bovenaan staat het blad recht, van de console schuin naar het dier
        u = (48 - q) * 0.0042
        R = R + 0.0085 + (top - 0.0085) * np.clip((h + 0.410) / 0.099, 0, 1.1) ** 1.7 + kant_op(b, u, h)
        return np.maximum.reduce([(r - R) * 0.80, -kant_op(kant, u, h) * 0.9, 9 - q])
    kl.vorm((0, 0, -0.60), (0.36, 0.30, -0.30), huid, k=0.0015)


def kant_op(blok, x, y):
    """Hoogte uit een reliëf; buiten het vlak telt de rand door."""
    return blok.op(np.clip(x, blok.x[0], blok.x[-1]), np.clip(y, blok.y[0], blok.y[-1]))


# Hals en wangen van het dier als straal om de as, per hoogte en hoek (0 = console, 90 = dier).
NEK = sn.veld((36, 45, 55, 65, 75, 85, 90), (-0.600, -0.540, -0.480, -0.420, -0.360, -0.310, -0.270),
              [(0.240, 0.244, 0.249, 0.252, 0.252, 0.252, 0.252), (0.242, 0.247, 0.255, 0.259, 0.260, 0.260, 0.260), (0.246, 0.252, 0.262, 0.268, 0.269, 0.269, 0.269), (0.254, 0.262, 0.269, 0.272, 0.273, 0.274, 0.274),
               (0.262, 0.269, 0.274, 0.277, 0.280, 0.284, 0.286), (0.257, 0.268, 0.275, 0.279, 0.284, 0.292, 0.294), (0.247, 0.262, 0.273, 0.280, 0.288, 0.298, 0.300)], (1.0, 0.004), (3.0, 0.012))


def nek(P):
    """Hals en wang van het dier in één gladde kap. Een diepe kier scheidt hem van het blad; daarlangs lopen de manen, als een band met een
    ronde, geschulpte kant en twee flauwe groeven. Onderaan eindigen ze 3 cm boven de ring, met een donkere kier eronder. Onder de kaak zit
    een holte, daar ligt de krul in."""
    h, q = P[..., 2], _hoek(P)
    r = np.hypot(P[..., 0], P[..., 1])
    R = NEK(q, h)
    va = np.interp(h, *ACHTER) + 0.45 * np.sin(h * 2 * np.pi / 0.071) + 0.40 * np.sin(h * 2 * np.pi / 0.031 + 1) + 0.35 * np.sin(h * 2 * np.pi / 0.0197)
    x = np.clip((q - va) / (np.interp(h, [-0.600, -0.500, -0.400, -0.330], [53, 57, 61, 62]) - va), 0, 1)          # 0 = achterrand, 1 = waar de manen overgaan in de wang
    manen = 0.0030 * np.sin(np.pi * x) ** 0.6
    for deel, golf in ((0.36, 0.0), (0.70, 1.3)):
        manen -= 0.0014 * np.exp(-((x - deel - 0.06 * np.sin(h * 2 * np.pi / 0.105 + golf)) / 0.055) ** 2)
    in_ = np.minimum((q - va - 1.0) * 0.0044, -0.306 - 0.042 * np.clip((60 - q) / 15, 0, 1) ** 1.8 - h)
    s = (65 - q) * 0.0046                                                           # druppel: rond bij de knop, spits naar de console
    d = np.hypot(np.maximum(s, 0) * 0.42 + np.minimum(s, 0), (h + 0.5545) * (1 + 7.0 * np.clip(s, 0, 0.09))) / 0.0330
    holte = 1 - np.clip((d - 0.84) / 0.16, 0, 1)
    R = R + manen * np.clip((-0.310 - h) / 0.05, 0, 1) - 0.022 * np.clip(1 - np.maximum(in_, 0) / 0.026, 0, 1) ** 2.2
    return np.maximum.reduce([(r - R + holte * (R - 0.215)) * 0.8, -in_, -0.594 - h, h + 0.255])


def strook(h):
    """Halve breedte van de console, van de hals tot en met de voluut."""
    return np.interp(h, [-0.562, -0.530, -0.485, -0.446, *RAND[1:, 0]], [0.087, 0.089, 0.093, 0.098, *RAND[1:, 2]])


def boog(a):
    """Onderkant van het schild: de lip, en daarachter een boogje tot aan de hals."""
    return np.interp(a, [0.262, 0.280, 0.300, 0.330, 0.355, 0.372, 0.386, 0.396, 0.404], [-0.430, -0.409, -0.398, -0.391, -0.393, -0.402, -0.416, -0.423, -0.424])


def schild(P):
    """Waaiervormig veld tussen de twee voluutbanden, met een diepe groef ernaast; onderaan een lip die vrij voor de hals hangt. Alleen het
    midden van het veld raakt de trommel, opzij zit een kier."""
    a, g, h = P[..., 0], P[..., 1], P[..., 2]
    A, G = np.interp(h, VELD[:, 0], VELD[:, 1]), np.interp(h, VELD[:, 0], VELD[:, 2])
    ra, rg = np.interp(h, RAND[:, 0], RAND[:, 1]), np.interp(h, RAND[:, 0], RAND[:, 2])
    rg = rg + (strook(h) - rg) * trap((0.36 - a) / 0.08)
    veld = np.maximum(a - A, g - G)
    s = np.clip((g - G - 0.017) / np.maximum(rg - G - 0.017, 0.01), 0, 1)
    voor = A - 0.010 + (ra - A + 0.010) * s + 0.007 * np.sin(np.pi * s) - 0.034 * np.exp(-(np.maximum(g - G - 0.006, 0) / 0.0090) ** 2)
    top = np.where(g < 0.046, -0.195, np.where(g < 0.056, -0.230, -0.2165))
    return np.maximum.reduce([np.minimum(veld, np.maximum((a - voor) * 0.75, g - rg)), (boog(a) - h) * 0.85, h - top])


def glad(g, t, T):
    """Doorsnede van de hals onder het schild: flauw hol tussen de randen, met een ronde rib van 2,5 cm in het midden tussen twee zachte groeven."""
    g = g * 0.090 / T
    return -0.0070 * trap((g - 0.0050) / 0.0140) * trap((0.0820 - g) / 0.0120) - 0.0035 * np.exp(-((g - 0.0135) / 0.0040) ** 2)


def schulpen(g, t, T):
    """Doorsnede van hals en tong onder het blad, in meters voor of achter de rand: een smalle randband, een holle groef met twee lijstjes en
    in het midden een rib van bolle schulpen die als dakpannen over elkaar liggen. g = opzij, t = weg erlangs (omhoog), T = halve breedte."""
    g = g * 0.090 / T
    groef = -0.0200 * np.clip(1 - ((g - 0.0580) / 0.0220) ** 4, 0, 1) + 0.0085 * np.exp(-((g - 0.0600) / 0.0032) ** 2) + 0.0095 * np.exp(-((g - 0.0430) / 0.0036) ** 2)
    p = ((t - 0.011 * np.clip(g / 0.030, 0, 1) ** 2) / 0.036) % 1.0                  # 0 = onderrand van een schulp, 1 = waar hij onder de volgende verdwijnt
    b = 0.0320 * (1 - 0.16 * np.abs(2 * p - 1) ** 3)
    bol = np.sqrt(np.clip(1 - (g / b) ** 2.4, 0, 1)) * (0.0340 * (1 - 0.62 * p ** 0.9) - 0.010 * np.exp(-(p / 0.10) ** 2))
    nerf = 0.0030 * np.exp(-(((g / b) - 0.46) / 0.13) ** 2) * np.clip(1 - p, 0, 1)
    return groef + np.where(g < b, np.maximum(bol, 0.004) - nerf, 0.0)


# Voorkant van hals en tong (uit de as, hoogte), met de halve breedte en de dikte: van het boogje achter de lip langs de kelk omlaag, over de
# halsring heen, en opgerold tegen de schacht.
BAAN = np.array([(0.352, -0.3915, 0.103, 0.10), (0.330, -0.3915, 0.102, 0.10), (0.303, -0.398, 0.100, 0.10), (0.276, -0.416, 0.099, 0.10), (0.256, -0.446, 0.098, 0.10), (0.2435, -0.485, 0.093, 0.10), (0.2385, -0.530, 0.089, 0.10), (0.2400, -0.562, 0.087, 0.07),
                 (0.2510, -0.583, 0.087, 0.035), (0.2720, -0.599, 0.088, 0.020), (0.2900, -0.621, 0.091, 0.0130), (0.3010, -0.649, 0.096, 0.0115), (0.3020, -0.680, 0.103, 0.0110), (0.2920, -0.706, 0.109, 0.0110), (0.2730, -0.722, 0.113, 0.0110),
                 (0.2490, -0.7275, 0.115, 0.0110), (0.2280, -0.7190, 0.117, 0.0110), (0.2160, -0.7010, 0.118, 0.0110), (0.2150, -0.6800, 0.119, 0.0110), (0.2260, -0.6640, 0.120, 0.0110), (0.2430, -0.6600, 0.121, 0.0105), (0.2580, -0.6690, 0.122, 0.0100), (0.2630, -0.6860, 0.123, 0.0095),
                 (0.2550, -0.6980, 0.124, 0.0090), (0.2440, -0.6930, 0.124, 0.0080)])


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
        if not kl.fijn:
            blijft = np.interp(t, [ring - 0.050, ring - 0.020], [1, 0])                       # glad over de halsring heen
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
        kl.worst([(0.262, 0, -0.688), (0.262, 0.086, -0.688)], [0.030, 0.028] if kl.fijn else [0.038, 0.036], 0.002)
        kl.bol((0.2525, 0.106, -0.6815), (0.0085, 0.0200, 0.0085), 0.002)


# Het overhangende acanthusblad. De grond waar het op ligt loopt van de scherpe rand van de console (BLAD_RAND) met een klokvorm naar het
# midden (BLAD_HART): hoogte, uit de as. Het blad zelf is getekend in het vooraanzicht: x opzij, h omhoog.
BLAD_RAND = [(-0.480, 0.386), (-0.424, 0.396), (-0.380, 0.405), (-0.330, 0.418), (-0.280, 0.423), (-0.250, 0.431), (-0.220, 0.444), (-0.180, 0.452)]
BLAD_HART = [(-0.480, 0.396), (-0.440, 0.412), (-0.410, 0.425), (-0.380, 0.440), (-0.362, 0.456), (-0.345, 0.472), (-0.325, 0.480), (-0.290, 0.479), (-0.255, 0.474), (-0.225, 0.474), (-0.205, 0.482), (-0.180, 0.488)]


def acanthus(kl):
    r = kl.blok((-0.012, -0.482), (0.126, -0.170), 0.0006, -0.060)
    r.plaat(beide([(0, -0.1960), (0.0060, -0.1880), (0.0180, -0.1800), (0.0340, -0.1790), (0.0470, -0.1850), (0.0600, -0.1890), (0.0700, -0.2020), (0.0850, -0.2180), (0.0950, -0.2330), (0.1070, -0.2470), (0.1090, -0.2640), (0.1130, -0.2820), (0.1090, -0.3040),
                   (0.1070, -0.3400), (0.1090, -0.3800), (0.1070, -0.4120), (0.1000, -0.4270), (0.0935, -0.4240), (0.0870, -0.4420), (0.0780, -0.4330), (0.0700, -0.4470), (0.0600, -0.4340), (0.0480, -0.4430), (0.0390, -0.4270), (0.0300, -0.3900), (0.0220, -0.3640), (0.0120, -0.3560), (0, -0.3540)]),
            0.010, rond=0.0075)
    # onderste lob: vier lange plooien, die uit de oksel naast het midden komen en naar onderen steeds dieper gescheiden zijn
    for lijn in ([(0.0600, -0.3000), (0.0820, -0.3400), (0.0920, -0.3850), (0.0935, -0.4300)], [(0.0460, -0.3050), (0.0660, -0.3450), (0.0765, -0.3900), (0.0780, -0.4380)], [(0.0350, -0.3120), (0.0500, -0.3500), (0.0590, -0.3920), (0.0600, -0.4380)]):
        r.vouw(lijn, [0.0030, 0.0070, 0.0090, 0.0090], [0.0010, 0.0080, 0.0130, 0.0130])
    r.vouw([(0.0120, -0.3140), (0.0190, -0.3420), (0.0270, -0.3740), (0.0340, -0.4060), (0.0370, -0.4420)], [0.0030, 0.0075, 0.0095, 0.0100, 0.0090], [0.0020, 0.0190, 0.0260, 0.0300, 0.0260])
    # bovenste lob: breed en flauw, met een opstaande rand; tussen de twee lobben een diepe oksel
    for lijn, d in (([(0.0240, -0.2360), (0.0580, -0.2290), (0.0960, -0.2400)], 0.0040), ([(0.0300, -0.2590), (0.0640, -0.2560), (0.1060, -0.2730)], 0.0045)):
        r.vouw(lijn, [0.0030, 0.0080, 0.0070], [0.0005, d, d])
    r.vouw([(0.0340, -0.2700), (0.0450, -0.2850), (0.0680, -0.2930), (0.1080, -0.3150)], [0.0035, 0.0070, 0.0085, 0.0070], [0.0010, 0.0170, 0.0095, 0.0050])
    r.rug([(0.0560, -0.1960), (0.0740, -0.2130), (0.0900, -0.2310), (0.1030, -0.2500), (0.1060, -0.2700)], [0.0045, 0.0050, 0.0050, 0.0055, 0.0040], [0.002, 0.005, 0.005, 0.006, 0.002])
    # midden: een brede platte nerf met fijne groeven, die onderaan omkrult
    r.wal([(0, -0.2380), (0, -0.2800), (0, -0.3200), (0, -0.3520)], [0.0200, 0.0220, 0.0200, 0.0130], [0.0140, 0.0170, 0.0190, 0.0160], k=0.006, voet=0.004)
    for x in (0.0065, 0.0145):
        r.vouw([(x, -0.2400), (x * 1.05, -0.2800), (x * 0.95, -0.3200), (x * 0.7, -0.3480)], [0.0020, 0.0036, 0.0036, 0.0020], [0.0004, 0.0034, 0.0034, 0.0006])
    # kroontje: twee staande ribben met een spitse V ertussen en een boorgat eronder
    r.rug([(0.0170, -0.2340), (0.0240, -0.2120), (0.0290, -0.1860)], [0.0070, 0.0085, 0.0095], [0.004, 0.009, 0.009])
    r.rug([(0.0400, -0.2280), (0.0500, -0.2120), (0.0560, -0.1960)], [0.0060, 0.0070, 0.0070], [0.002, 0.006, 0.006])
    r.vouw([(0, -0.1880), (0, -0.2050), (0, -0.2220), (0, -0.2360)], [0.0060, 0.0080, 0.0090, 0.0040], [0.006, 0.010, 0.026, 0.004])
    # de losse punt in het midden: een spits blaadje met een groef over de lengte
    r.band([(0, -0.3420), (0, -0.3700), (0, -0.4050), (0, -0.4350), (0, -0.4580), (0, -0.4760)], [0.0050, 0.0095, 0.0165, 0.0220, 0.0185, 0.0040], [0.002, 0.004, 0.009, 0.010, 0.009, 0.004], 0.004, naad=0.0, ver=1.3)
    r.vouw([(0, -0.3700), (0, -0.4100), (0, -0.4600)], [0.0050, 0.0070, 0.0050], [0.001, 0.005, 0.002])
    r.klaar(0.0010)

    def blad_(P):
        a, g, h = P[..., 0], np.abs(P[..., 1]), P[..., 2]
        rand, hart = tabel(BLAD_RAND, h), tabel(BLAD_HART, h)
        n = a - rand - (hart - rand) * np.cos(np.pi / 2 * np.clip(g / 0.112, 0, 1)) ** 2
        dik = tabel([(-0.480, 0.012), (-0.430, 0.016), (-0.400, 0.028), (-0.375, 0.060), (-0.215, 0.060), (-0.200, 0.030), (-0.180, 0.016)], h)
        return np.maximum((n - r.op(g, h)) * 0.72, (-dik - n) * 0.8)
    kl.vorm((0.33, 0, -0.482), (0.53, 0.126, -0.172), blad_, k=0.0012)


def kern(P):
    """Achter het blad: het veld tussen de voluutbanden, vlak en terugliggend."""
    a, g, h = P[..., 0], P[..., 1], P[..., 2]
    ra, rg = np.interp(h, RAND[:, 0], RAND[:, 1]), np.interp(h, RAND[:, 0], RAND[:, 2])
    rg = rg + (strook(h) - rg) * trap((0.36 - a) / 0.08)
    diep = np.interp(h, VELD[:, 0], VELD[:, 1]) - 0.045
    s = np.clip((g - rg + 0.030) / 0.030, 0, 1)
    return np.maximum.reduce([(a - diep - (ra - diep) * s * s * (3 - 2 * s)) * 0.75, g - rg, (boog(a) - h) * 0.85, h + 0.2165])


def bladconsole(kl, BAAN=BAAN):
    kl.vorm((0.15, 0, -0.44), (0.485, 0.20, -0.19), kern, k=0.003)
    hals_en_tong(kl, schulpen, 0.38 if BAAN is not KORT else 0.75, BAAN)
    acanthus(kl)


def schildconsole(kl):
    kl.vorm((0.15, 0, -0.44), (0.485, 0.20, -0.19), schild, k=0.003)
    hals_en_tong(kl, glad, 0.0)
    # rij munten met een gaatje, naar onderen kleiner; het bovenste gaatje heeft geen munt
    for h, r in ((-0.304, 0.0195), (-0.3445, 0.0180), (-0.3795, 0.0150)):
        a = np.interp(h, VELD[:, 0], VELD[:, 1])
        kl.vorm((a - 0.02, 0, h - 0.03), (a + 0.02, 0.03, h + 0.03), lambda P: np.maximum(np.hypot(P[..., 1], P[..., 2] - h) - r, P[..., 0] - np.interp(P[..., 2], VELD[:, 0], VELD[:, 1]) - 0.0050 - 0.0025 * np.clip(np.hypot(P[..., 1], P[..., 2] - h) / r, 0, 1) ** 2), k=0.001)
        kl.worst([(a + 0.03, 0, h), (a - 0.014, 0, h)], [0.44 * r, 0.36 * r], 0.001, weg=True)
    kl.worst([(0.480, 0, -0.262), (0.432, 0, -0.262)], [0.0070, 0.0060], 0.001, weg=True)


def _zijhoek(h):
    t = np.clip((h + 0.402) / 0.080, 0, 1)
    return math.radians(40) * t * t * (3 - 2 * t)


def zijvlak(P):
    """Plaats op de zijkant van de console: x langs het vlak naar voren, en n = ervoor."""
    a, g, h = P[..., 0], P[..., 1], P[..., 2]
    c, s = np.cos(_zijhoek(h)), np.sin(_zijhoek(h))
    opzij = strook(h)
    return (a - 0.345) * c - (g - 0.187) * s, (a - np.interp(h, RAND[:, 0], RAND[:, 1])) * s + (g - opzij) * c


def zijkant(kl):
    """De brede zijkant van de console, uit één plaat gehakt: van de hals over de lip omhoog, over de kop, en in anderhalve slag naar het oog van
    de voluut. Naast de voluut een diep driehoekig gat met een spits staartje. Naar achteren loopt de plaat hol over in het blad op de kelk."""
    x, _ = zijvlak(RAND[:, [1, 2, 0]])
    r = Blok((-0.185, -0.610), (0.125, -0.195), 0.0007, 0.0)
    binnen = r.binnen([tuple(q) for q in np.stack([x, RAND[:, 0]], 1)[:-1]] + ZIJKANT, 3)
    r.h[:] = 0
    r.rug([(0.000, -0.2230), (0.040, -0.2310), (0.075, -0.2600), (0.088, -0.3000), (0.083, -0.3360), (0.050, -0.3620), (0.0, -0.3740), (-0.045, -0.3900)], [0.010, 0.017, 0.026, 0.028, 0.030, 0.024, 0.016, 0.010], [-0.0010, -0.0040, -0.0070, -0.0075, -0.0060, -0.0045, -0.0025, -0.0005])
    for lijn, d in (([(-0.0250, -0.2520), (-0.0080, -0.2330), (0.0170, -0.2280), (0.0420, -0.2380), (0.0580, -0.2580)], 0.0026), ([(-0.0120, -0.2430), (0.0100, -0.2370), (0.0300, -0.2450), (0.0450, -0.2620)], 0.0022),
                    ([(0.034, -0.3560), (0.055, -0.3610), (0.074, -0.3730)], 0.0034), ([(0.036, -0.3660), (0.053, -0.3710), (0.068, -0.3840)], 0.0032), ([(0.040, -0.3770), (0.052, -0.3830), (0.062, -0.3950)], 0.0024)):
        r.vouw(lijn, [0.0024, 0.0038, 0.0038, 0.0026], [0.0002, d, d, 0.0004])
    # de slag van de voluut: van het gat over de schijf heen en rond naar het boorgat in het midden
    slag = [(OOG[0] + q * math.cos(math.radians(w)), OOG[1] + q * math.sin(math.radians(w))) for w, q in ((62, .0335), (85, .0350), (110, .0350), (135, .0335), (160, .0310), (185, .0280), (210, .0245), (235, .0215), (260, .0185), (285, .0160), (310, .0138), (335, .0118), (360, .0098), (390, .0072), (420, .0045))]
    r.vouw(slag, [0.0052, 0.0046, 0.0044, 0.0044, 0.0048, 0.0052], [0.0120, 0.0075, 0.0050, 0.0055, 0.0075, 0.0090])
    r.h -= 0.0120 * np.exp(-(np.hypot(r.X - OOG[0], r.Y - OOG[1]) / 0.0056) ** 4)
    m = 0.0045
    r.h -= m * (1 - np.sqrt(1 - (1 - np.clip(binnen / m, 0, 1)) ** 2))
    # achter de strook langs de hals loopt het vlak hol weg naar het blad
    links = tabel([(-0.610, -0.128), (-0.600, -0.130), (-0.562, -0.137), (-0.530, -0.1385), (-0.485, -0.1335), (-0.446, -0.122), (-0.416, -0.104), (-0.397, -0.085), (-0.381, -0.060), (-0.368, -0.043), (-0.352, -0.018), (-0.310, 0.010)], r.Y)
    ver = np.maximum(links + 0.004 - r.X, 0)
    boven = tabel([(-0.055, -0.3130), (-0.035, -0.3165), (-0.015, -0.3260), (0.003, -0.3420), (0.012, -0.3500)], r.X)
    diep_, breed_ = tabel([(-0.420, 0.030), (-0.360, 0.085)], r.Y), tabel([(-0.420, 0.048), (-0.360, 0.085)], r.Y)
    hol = np.where((r.X < links + 0.004) & (r.Y < boven) & (r.X > tabel([(-0.610, -0.190), (-0.420, -0.160), (-0.350, -0.115), (-0.312, -0.095)], r.Y)), -0.0060 - diep_ * trap(ver / breed_), -0.10)
    loop, rand = Blok(r.laag, (r.x[-1], r.y[-1]), r.stap, -0.10), Blok(r.laag, (r.x[-1], r.y[-1]), r.stap, 0.0)
    loop.h, rand.h = hol, np.where(hol > -0.095, np.minimum(0.02, boven - r.Y), -0.10)
    r.h = np.where(binnen > 0, r.h, -0.10)
    r.zacht(0.0006)
    buiten = Blok(r.laag, (r.x[-1], r.y[-1]), r.stap, 0.0)
    buiten.h = binnen

    def lijf(hoogte, omtrek):
        def afstand(P):
            h = P[..., 2]
            u, n = zijvlak(P)
            diep = tabel([(-0.620, 0.060), (-0.440, 0.120), (-0.380, 0.085), (-0.190, 0.085)], h)
            return np.maximum.reduce([-omtrek.op(u, h) * 0.9, (n - hoogte.op(u, h)) * 0.75, -diep - n])
        return afstand
    kl.vorm((0.14, 0.02, -0.615), (0.47, 0.27, -0.195), lijf(loop, rand), k=0.0140)
    kl.vorm((0.14, 0.02, -0.615), (0.47, 0.27, -0.195), lijf(r, buiten), k=0.0010)


# De kop is een smal blok dat voor de hals uitsteekt: hoe ver het naar voren komt (g), per hoogte en afstand uit het midden. Het profiel in het
# midden komt van de zijaanzichten; de breedte van F65730. Daar ligt de verre kant van de snuit in de omtrek, en die loopt als een wig toe:
# bij de ogen is het voorhoofd 12 cm breed, bij de neus nog maar 6. Opzij valt het steil weg.
MASKER = sn.veld((0, 0.015, 0.030, 0.045, 0.055, 0.065, 0.075, 0.085, 0.095, 0.110, 0.140, 0.195), (-0.420, -0.405, -0.390, -0.370, -0.350, -0.330, -0.305, -0.275, -0.245, -0.215),
                 [(0.362, 0.359, 0.348, 0.330, 0.310, 0.284, 0.262, 0.247, 0.237, 0.222, 0.190, 0.120), (0.383, 0.380, 0.370, 0.351, 0.329, 0.300, 0.273, 0.253, 0.240, 0.223, 0.190, 0.120),
                  (0.396, 0.393, 0.384, 0.368, 0.347, 0.315, 0.281, 0.257, 0.243, 0.225, 0.191, 0.120), (0.405, 0.402, 0.393, 0.375, 0.354, 0.325, 0.292, 0.264, 0.247, 0.229, 0.192, 0.121),
                  (0.410, 0.408, 0.399, 0.377, 0.361, 0.342, 0.314, 0.286, 0.264, 0.240, 0.197, 0.122), (0.411, 0.410, 0.405, 0.390, 0.371, 0.357, 0.342, 0.322, 0.299, 0.267, 0.216, 0.130),
                  (0.410, 0.410, 0.408, 0.402, 0.394, 0.385, 0.374, 0.360, 0.343, 0.314, 0.258, 0.150), (0.407, 0.407, 0.406, 0.404, 0.401, 0.398, 0.394, 0.389, 0.382, 0.364, 0.316, 0.185),
                  (0.402, 0.402, 0.401, 0.400, 0.398, 0.396, 0.393, 0.390, 0.386, 0.374, 0.335, 0.205), (0.392, 0.392, 0.391, 0.389, 0.386, 0.382, 0.377, 0.371, 0.362, 0.345, 0.300, 0.210)], 0.003, (0.0042, 0.006))
LIP = ([0, 0.015, 0.030, 0.045, 0.060, 0.078, 0.095, 0.112, 0.132, 0.155], [-0.415, -0.415, -0.407, -0.398, -0.394, -0.392, -0.394, -0.400, -0.420, -0.450])                   # onderrand van de bovenlip en de wang


def masker(P):
    a, g, h = P[..., 0], P[..., 1], P[..., 2]
    return np.maximum.reduce([(g - MASKER(a, h)) * 0.7, np.interp(a, *LIP) - h, h + 0.212, 0.20 - g, (a - 0.19)])


def kaak(P):
    """Onderkaak: een blok van 6 cm hoog, vooraan 6 cm breed en naar achteren breder; de bovenkant loopt naar voren af."""
    a, g, h = P[..., 0], P[..., 1], P[..., 2]
    breed = tabel([(0.20, 0.0440), (0.27, 0.0390), (0.30, 0.0370), (0.325, 0.0335)], g) * tabel([(-0.495, 0.84), (-0.480, 0.96), (-0.465, 1.0), (-0.440, 1.0), (-0.425, 0.95)], h)
    voor = tabel([(-0.495, 0.298), (-0.488, 0.309), (-0.476, 0.3225), (-0.460, 0.3310), (-0.449, 0.3355), (-0.440, 0.3345), (-0.431, 0.322), (-0.420, 0.300)], h) - 0.010 * np.clip(a / 0.032, 0, 1.3) ** 3
    boven = tabel([(0.24, -0.420), (0.290, -0.428), (0.315, -0.431), (0.335, -0.440)], g)
    return ronde_kant(ronde_kant((a - breed) * 0.95, (g - voor) * 0.85, 0.011), np.maximum.reduce([h - boven, 0.20 - g, -0.4905 - h]), 0.007)


def spleet(P):
    """De bek van opzij: vooraan 4 cm open, naar de mondhoek toe steeds smaller. Hij loopt van links naar rechts door, tot in de plooi om de mondhoek."""
    a, g, h = P[..., 0], P[..., 1], P[..., 2]
    boven = np.minimum(tabel([(0.262, -0.4150), (0.272, -0.4090), (0.290, -0.4050), (0.310, -0.4060), (0.330, -0.4080), (0.45, -0.4080)], g), np.interp(a, *LIP) + 0.0005)
    onder = tabel([(0.262, -0.4170), (0.272, -0.4240), (0.293, -0.4315), (0.315, -0.4350), (0.330, -0.4480), (0.45, -0.4600)], g)
    return np.maximum.reduce([h - boven, onder - h, 0.262 - g, a - 0.057])


def oog(kl):
    """Het oog ligt diep onder de wenkbrauw en staat schuin: de buitenhoek hoog. Plaats en stand komen uit twee zuilen op F65730; de leden zijn
    op de foto niet los te zien en zijn dus afgeleid."""
    hart, naar = np.array((0.0560, 0.3550, -0.3290)), np.array((0.622, 0.783, 0.0))
    langs, op = (np.array(q) for q in ((0.600, -0.476, 0.643), (-0.503, 0.400, 0.766)))

    def bol(midden, maat):
        def afstand(P):
            q = P - midden
            q = np.stack([(q * r).sum(-1) / m for r, m in zip((langs, op, naar), maat)], -1)
            ver = np.linalg.norm(q, axis=-1)
            return ver * (ver - 1) / np.maximum(np.linalg.norm(q / np.array(maat), axis=-1), 1e-6)
        return afstand
    plek = lambda rij: [hart + x * langs + y * op + z * naar for x, y, z in rij]
    vak = (hart - 0.040, hart + 0.040)
    if not kl.fijn:
        return kl.vorm(*vak, bol(hart + 0.0140 * naar, (0.0320, 0.0200, 0.0160)), k=0.008, weg=True)
    kl.vorm(*vak, bol(hart - 0.003 * langs + 0.005 * op + 0.0125 * naar, (0.0285, 0.0165, 0.0190)), k=0.006, weg=True)
    kl.vorm(*vak, bol(hart - 0.0065 * naar, (0.0225, 0.0140, 0.0140)), k=0.001)
    kl.worst(sn.kromme(plek([(-0.0240, -0.0020, -0.0050), (-0.0150, 0.0070, 0.0010), (-0.0030, 0.0106, 0.0030), (0.0100, 0.0092, 0.0020), (0.0190, 0.0050, -0.0015), (0.0280, 0.0024, -0.0060)]), 3)[0],
             np.interp(np.linspace(0, 1, 16), [0, 0.2, 0.5, 0.8, 1], [0.0024, 0.0042, 0.0048, 0.0036, 0.0016]), 0.0015)
    kl.worst(sn.kromme(plek([(-0.0240, -0.0020, -0.0050), (-0.0130, -0.0092, 0.0005), (0.0010, -0.0108, 0.0025), (0.0130, -0.0078, 0.0005), (0.0240, 0.0018, -0.0045)]), 4)[0],
             np.interp(np.linspace(0, 1, 17), [0, 0.3, 0.7, 1], [0.0020, 0.0032, 0.0032, 0.0016]), 0.0015)


def kop(kl):
    """Kop van het dier: eerst het blok en de kaak, dan de bek erdoor. Het gezicht wordt als reliëf op die massa getekend, in beeldpunten van
    F65730: de achterste zuil laat oog, neus en mondhoek zien, de voorste (VOORSTE) de plooien naast de neus."""
    kl.vorm((0, 0.19, -0.45), (0.20, 0.43, -0.20), masker, k=0.014)
    kl.vorm((0, 0.19, -0.54), (0.075, 0.345, -0.41), kaak, k=0.006)
    kl.worst([(0.0690, 0.2680, -0.3920), (0.0660, 0.2620, -0.4150), (0.0620, 0.2570, -0.4420)], [0.0150, 0.0150, 0.0140], 0.012)                                      # voorbij de mondhoek loopt de wang vlak in de hals over
    kl.vorm((0, 0.255, -0.462), (0.115, 0.40, -0.40), spleet, k=0.003, weg=True)
    # neus: een brede, stompe punt; daaronder wijkt de lip schuin terug, opzij zit een vol kussen
    kl.worst([(0, 0.3900, -0.3300), (0, 0.3920, -0.3520)], [0.0190, 0.0210], 0.012)
    kl.worst([(0, 0.3920, -0.3530), (0.0150, 0.3880, -0.3550)], [0.0210, 0.0200], 0.010)
    kl.worst([(0, 0.3815, -0.3960), (0.018, 0.3750, -0.3980), (0.036, 0.3590, -0.3910), (0.050, 0.3380, -0.3850)], [0.0125, 0.0125, 0.0110, 0.0085], 0.007)
    kl.bol((0.0400, 0.3600, -0.3730), (0.0240, 0.0230, 0.0215), 0.009)
    # plooien om de mondhoek: een opstaande rand als een C om het eind van de bek, met een diepe groef erachter
    om = sn.kromme(FOTO.prik(kl, [(2856.4, 831.6), (2860.4, 835.6), (2862.6, 842), (2863.2, 850), (2862.6, 858), (2860.6, 865)]), 3)[0]
    kl.worst(om, np.interp(np.linspace(0, 1, len(om)), [0, 0.25, 0.80, 1], [0.0012, 0.0040, 0.0040, 0.0012]), 0.003, weg=True)
    rand = sn.kromme([(0.0520, 0.3180, -0.3920), (0.0530, 0.2990, -0.3950), (0.0510, 0.2860, -0.4050), (0.0470, 0.2790, -0.4200), (0.0440, 0.2770, -0.4400), (0.0420, 0.2790, -0.4600), (0.0390, 0.2890, -0.4760)], 4)[0]
    kl.worst(rand, np.interp(np.linspace(0, 1, len(rand)), [0, 0.2, 0.8, 1], [0.0040, 0.0064, 0.0066, 0.0044]), 0.005)
    kl.worst([(0, 0.3390, -0.4520), (0.020, 0.3365, -0.4520), (0.036, 0.3230, -0.4500)], [0.0032, 0.0032, 0.0022], 0.0015, weg=True)                                  # tussen de onderlip en de kin
    kl.worst([(0, 0.3000, -0.4975), (0.030, 0.2970, -0.4975), (0.075, 0.2680, -0.4940)], [0.0085, 0.0085, 0.0050], 0.003, weg=True)                                  # vouw onder de kaak
    oog(kl)
    if not kl.fijn:
        return
    R = Vel(FOTO, 2800, 780, 2874, 880)
    # plooi onder het oog
    R.snede([(2835.2, 819.6), (2839.4, 820.6), (2844.4, 818.8), (2849.4, 814.6)], [1.4, 2.0, 2.0, 1.4], [.0006, .0032, .0032, .0006])                                # onder het oog
    R.snede([(2807.4, 825.4), (2811, 827.8), (2816.4, 828.8), (2821.6, 828.2)], [1.4, 1.8, 1.8, 1.4], [.0016, .0042, .0044, .0016])                                 # onder de neuspunt
    R.snede([(2822.2, 826.6), (2821.0, 829.0), (2817.6, 830.4)], [1.2, 1.9, 1.3], [.0010, .0050, .0012])                                                            # neusgat
    R.snede([(2824.2, 812), (2822.6, 817), (2823.4, 821.6)], [1.4, 1.9, 1.4], [.0008, .0034, .0008])                                                               # naad tussen neusrug en wang
    R.snede([(2817, 830), (2817.4, 834), (2818, 840)], [1.4, 1.8, 1.4], [.0006, .0026, .0020])                                                                     # gleufje in de bovenlip
    for lijn, d in (([(2829.0, 806), (2834, 799.6), (2841, 793.6)], .0030), ([(2832.6, 806), (2838.2, 799.4), (2845.4, 794.6)], .0026)):                                    # rimpels in de wenkbrauw
        R.snede(lijn, [1.2, 1.8, 1.2], [.0006, d, .0006])
    for x, y in ((2818, 798), (2806.4, 800)):
        R.dal([(x - 0.6, y), (x + 0.6, y + 0.4)], [2.6, 2.6], [.0024, .0024])                                                                                           # deukjes in het voorhoofd
    R.zacht(0.0006)
    R.leg(kl, (0, 0.24, -0.53), (0.13, 0.43, -0.23), ver=0.035)
    N = Vel(VOORSTE, 922, 588, 975, 632)
    N.richel([(945.4, 594.6), (950.2, 597.0), (956.6, 601.4)], [1.6, 2.3, 1.6], [.0006, .0032, .0006])                                                                # plooi onder het oog
    N.richel([(942.6, 602.0), (941.0, 607.6), (938.0, 612.4), (934.6, 616.2)], [1.4, 2.0, 2.0, 1.4], [.0006, .0026, .0026, .0008])                                   # neusvleugel
    for dx, d in ((3.4, .0014), (7.4, .0012)):                                                             # plooien eromheen
        N.snede([(945.0 + dx, 601.4 - 0.2 * dx), (944.6 + dx, 606), (942.4 + dx, 611), (938.8 + dx, 615.8)], [1.5, 2.0, 2.0, 1.5], [.0002, d, d, .0002])
    N.zacht(0.0005)
    N.leg(kl, (0.018, 0.29, -0.420), (0.10, 0.42, -0.330), ver=0.020, recht=(0.15, 0.40))


def hoorn(kl):
    """Ramshoorn: groeit als een brede band uit het voorhoofd, ligt als een zware wenkbrauw boven het oog, die rond overgaat in de slaap, zakt opzij en rolt
    zich op in een ring tegen de onderrand van het blok. Bijna glad; alleen op de ring staan duidelijke ribbels."""
    hart, om, op = np.array((0.2540, 0.3640, -0.2680)), np.array((0.995, -0.10, 0.0)), np.array((0.0, 0.33, 0.944))
    pad = [(0.026, 0.3770, -0.2620, 0.0240), (0.052, 0.3880, -0.2580, 0.0265), (0.090, 0.3900, -0.2530, 0.0265), (0.128, 0.386, -0.2540, 0.0250), (0.166, 0.376, -0.2690, 0.0230), (0.203, 0.362, -0.2935, 0.0210)]
    pad += [(*(hart + r * (math.cos(q) * om + math.sin(q) * op)), d) for q, r, d in zip(np.radians([-88, -48, -8, 32, 72, 112, 152, 192, 228]), [0.0430, 0.0440, 0.0440, 0.0435, 0.0425, 0.0410, 0.0390, 0.0350, 0.0290], [0.0198, 0.0194, 0.0190, 0.0188, 0.0184, 0.0178, 0.0168, 0.0150, 0.0118])]
    L, _ = sn.kromme([q[:3] for q in pad], 5)
    weg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))])
    dikte = np.interp(np.arange(len(L)) / 5, np.arange(len(pad)), [q[3] for q in pad])

    def vorm(t, w, h):
        diep = np.interp(t, [0.05, 0.12, 0.20, 0.27], [0.0, 0.035, 0.060, 0.130])
        return (np.hypot(w, h) - np.interp(t, weg, dikte) * (1 - diep * (0.5 + 0.5 * np.cos(2 * math.pi * t / 0.0120)) ** 2.5)) * 0.9
    kl.langs(L, [(0, 1, 0)] * len(L), vorm, 0.034, 0.010)


def haarvlak(a, h):
    """Grond onder het haar: bovenaan leunt de dot tegen het blok, opzij loopt hij rond naar achteren."""
    opzij = np.interp(np.abs(a), [0, 0.050, 0.075, 0.100, 0.120, 0.140, 0.160, 0.180], [0, 0, 0.004, 0.014, 0.030, 0.054, 0.085, 0.120])
    return tabel([(-0.300, 0.396), (-0.240, 0.392), (-0.215, 0.393), (-0.190, 0.395), (-0.170, 0.390), (-0.150, 0.382), (-0.130, 0.370), (-0.100, 0.345)], h) - opzij


def haar(kl):
    """Dot haar tot over de lijst van de dekplaat: één dichte massa van krullen. Bovenaan drie krullen aan elke kant, de buitenste op de zijkant;
    daaronder een grote krul en een rolletje op de hoorn. Op het voorhoofd zelf twee gespiegelde krullen.
    Alleen in het hart van de krullen, om de grote krul en boven het rolletje is het diep uitgeboord (F65730)."""
    r = kl.blok((-0.012, -0.300), (0.176, -0.096), 0.0007, -0.050)
    r.plaat(beide([(0, -0.268), (0.020, -0.270), (0.040, -0.284), (0.058, -0.284), (0.066, -0.264), (0.084, -0.250), (0.110, -0.240), (0.136, -0.232), (0.150, -0.222), (0.154, -0.205), (0.150, -0.188), (0.149, -0.160),
                   (0.140, -0.130), (0.118, -0.112), (0.082, -0.106), (0.040, -0.106), (0.016, -0.112), (0, -0.118)]), 0.010, rond=0.014)

    def dot(hart, maat, hoog, van, slagen, breed, diep, strengen=(), oog=(0, 0)):
        """Volle krul: een bol met een snede die in een spiraal naar het midden loopt, en fijnere lijnen erlangs."""
        r.berg(hart, maat, hoog, k=0.004, voet=0.0)
        t = np.linspace(0, 1, 25)
        q, m = np.radians(van + 360 * slagen * t), 1 - 0.90 * t ** 0.85
        for uit, b, d in ((1.0, breed, diep), *((u, 0.45 * breed, 0.42 * diep) for u in strengen)):
            n = 25 if uit == 1.0 else 18
            r.vouw([(hart[0] + oog[0] * w + maat[0] * 0.96 * uit * x, hart[1] + oog[1] * w + maat[1] * 0.96 * uit * y) for x, y, w in zip(m[:n] * np.cos(q[:n]), m[:n] * np.sin(q[:n]), t[:n])],
                   b * (1 - 0.35 * t[:n]), d * np.clip(0.35 + 4 * t[:n], 0, 1))
    dot((0.0270, -0.1500), (0.0290, 0.0390), 0.0290, 200, -1.45, 0.0056, 0.0115, (0.72, 0.86, 1.18))
    dot((0.0760, -0.1490), (0.0280, 0.0380), 0.0300, -60, 1.45, 0.0056, 0.0115, (0.72, 0.86, 1.18))
    dot((0.1220, -0.1640), (0.0270, 0.0340), 0.0290, 230, -1.50, 0.0058, 0.0125, (0.72, 0.86, 1.18))
    # diep uitgeboord: naast het bolletje, rond de grote krul, en onder de buitenste krul
    r.boor(vloeiend([(0.036, -0.200), (0.056, -0.184), (0.084, -0.184), (0.108, -0.202), (0.114, -0.226), (0.104, -0.242), (0.076, -0.248), (0.054, -0.246), (0.044, -0.224)]), -0.012, flank=0.006)
    r.boor(vloeiend([(0.088, -0.192), (0.108, -0.184), (0.128, -0.188), (0.148, -0.200), (0.128, -0.206), (0.106, -0.204)]), -0.022, flank=0.005)
    dot((0.0760, -0.2140), (0.0310, 0.0290), 0.0260, 60, -1.45, 0.0054, 0.0110, (0.72, 0.86), oog=(-0.004, -0.006))
    r.boorgat((0.0790, -0.2240), (0.0060, 0.0078), -0.010, 0.003)
    r.boorgat((0.0565, -0.2390), (0.0040, 0.0065), -0.010, 0.0025)
    r.lok(vloeiend([(0.106, -0.219), (0.122, -0.220), (0.142, -0.213)]), [0.0095, 0.0120, 0.0095], [0.0110, 0.0180, 0.0110], strengen=1, naad=0.005, dik=0.012)
    r.vouw([(0.121, -0.208), (0.125, -0.220), (0.123, -0.233)], [0.0036, 0.0052, 0.0036], [0.0030, 0.0085, 0.0030])
    # op het voorhoofd aan elke kant een grote krul, die van het midden naar buiten zwaait en onderaan weer naar binnen rolt; eronder valt een lok
    r.lok(vloeiend([(0.038, -0.236), (0.047, -0.256), (0.0505, -0.274), (0.047, -0.289)]), [0.0085, 0.0095, 0.0085, 0.0045], [0.0230, 0.0205, 0.0145, 0.0060], strengen=2, groef=0.0040, naad=0.004, dik=0.011)
    dot((0.0225, -0.2275), (0.0245, 0.0355), 0.0295, 100, -1.42, 0.0064, 0.0135, (0.80,), oog=(0.001, -0.004))
    r.boorgat((0.0235, -0.2335), (0.0040, 0.0050), 0.0, 0.0025)
    r.zacht(0.0009)
    binnen = vloeiend([(-0.012, -0.262), (0.030, -0.264), (0.041, -0.250), (0.070, -0.237), (0.110, -0.227), (0.140, -0.219), (0.146, -0.200), (0.142, -0.168), (0.134, -0.134), (0.114, -0.118), (0.080, -0.112), (0.040, -0.112), (0.016, -0.118), (-0.012, -0.122)], 2)

    def lokken(P, weg=False):
        n = P[..., 1] - haarvlak(P[..., 0], P[..., 2])
        op = r.op(P[..., 0], P[..., 2])
        if weg:
            return np.maximum((op - n) * 0.55, sn.veelhoek(P[..., 0], P[..., 2], binnen))
        return np.maximum.reduce([(n - op) * 0.55, -0.055 - n, (-0.044 - op) * 0.8])
    kl.vorm((0, 0.30, -0.298), (0.176, 0.445, -0.098), lambda P: lokken(P, True), k=0.0015, weg=True)
    kl.vorm((0, 0.26, -0.298), (0.176, 0.445, -0.098), lokken, k=0.002)


def hals(kl):
    kl.vorm((0, 0.08, -0.60), (0.30, 0.36, -0.25), nek, k=0.002)

    def kier(P):
        r, q, h = np.hypot(P[..., 0], P[..., 1]), _hoek(P), P[..., 2]
        zoom = np.interp(q, [36, 41, 45, 48.5], [-0.5580, -0.5640, -0.5720, -0.5860]) + 0.0028 * np.sin(q * 2 * np.pi / 4.3)
        return np.maximum.reduce([h - zoom, 0.206 - r, (q - 49.0) * 0.0044, (33.0 - q) * 0.0044])
    if kl.fijn:
        kl.vorm((0.10, 0.10, -0.625), (0.26, 0.24, -0.545), kier, k=0.003, weg=True)


def plooien(kl):
    """Wat er na de kop nog in de hals wordt gestoken: een scherpe haak naast de mondhoek, met daaronder een ronde lob die naar de console
    wijst; en onder de kaak een diepe holte met een knop erin."""
    q = lambda graden, r, h: np.array((r * math.cos(math.radians(graden)), r * math.sin(math.radians(graden)), h))
    kl.worst([q(84, 0.256, -0.474), q(76, 0.258, -0.480), q(68, 0.258, -0.487), q(62, 0.256, -0.491)], [0.0180, 0.0190, 0.0180, 0.0140], 0.008)
    omtrek = FOTO.prik(kl, [(2884, 877), (2891, 875.6), (2899, 877), (2908, 879), (2915, 882), (2916, 891), (2912, 899), (2900, 901), (2888, 900), (2881, 896), (2879, 888), (2880, 881)])
    gat(kl, omtrek, q(60, 1.0, 0.0), 0.055, schuin=0.10, k=0.004 if kl.fijn else 0.010, voor=0.03)
    kl.worst(sn.kromme([q(70.5, 0.236, -0.5330), q(70.0, 0.246, -0.5440), q(69.0, 0.246, -0.5600), q(66.0, 0.236, -0.5700)], 4)[0], np.interp(np.linspace(0, 1, 13), [0, 0.3, 0.75, 1], [0.0060, 0.0100, 0.0115, 0.0090]), 0.004)
    if not kl.fijn:
        return
    R = Vel(FOTO, 2855, 795, 2925, 905)
    R.snede([(2876.4, 838), (2872.6, 839.6), (2870.6, 845), (2872.4, 851), (2876, 855), (2881, 856.2), (2888, 856), (2892.4, 859.4), (2891, 862.4), (2888.6, 863.6)], [1.2, 1.8, 1.8, 1.8, 1.8, 1.5, 1.7, 1.9, 1.7, 1.1], [.0050, .0100, .0100, .0095, .0095, .0050, .0070, .0095, .0085, .0020])
    R.snede([(2893.4, 865), (2894.4, 869.4), (2891, 873.4), (2884, 875.6)], [1.1, 1.6, 1.6, 1.1], [.0016, .0050, .0050, .0016])
    R.snede([(2869.6, 883), (2865, 884), (2863, 888), (2864, 891)], [1.4, 2.0, 2.0, 1.2], [.0020, .0060, .0060, .0010])                                            # haakje op de rand van de tong
    for lijn in ([(2876, 806), (2877, 812), (2874, 820)], [(2893, 806), (2893.4, 816), (2890, 825), (2882, 831)], [(2878, 832), (2880, 838)]):                          # flauwe lijnen van de manen op de wang
        R.snede(lijn, [1.2] + [1.8] * (len(lijn) - 2) + [1.2], [.0004] + [.0020] * (len(lijn) - 2) + [.0004])
    R.zacht(0.0006)
    R.leg(kl, (0.0, 0.10, -0.60), (0.24, 0.33, -0.28), ver=0.030)


def om_schacht(kl, r, dier=True, k=0.0015):
    """Legt een tekening om de schacht: s = langs de omtrek (0 op de middellijn), h = omhoog, en de hoogte is de dikte op de schacht.
    dier = onder het dier, anders onder de console."""
    hoek = r.X.max() / SCHACHT
    dwars, voor = (SCHACHT + 0.07) * math.sin(hoek), (SCHACHT - 0.03) * math.cos(hoek)
    laag, hoog = ((0, voor), (dwars, SCHACHT + 0.07)) if dier else ((voor, 0), (SCHACHT + 0.07, dwars))

    def vorm(P):
        u, v = (P[..., 0], P[..., 1]) if dier else (P[..., 1], P[..., 0])
        ver, op = np.hypot(u, v), r.op(SCHACHT * np.arctan2(u, v), P[..., 2])
        return np.maximum.reduce([(ver - SCHACHT - op) * 0.72, (r.bodem + 0.004 - op) * 0.8, SCHACHT - 0.026 - ver])
    kl.vorm((*laag, r.Y.min()), (*hoog, r.Y.max()), vorm, k=k)


def hanger(kl):
    """Onder het dier, van F65730 (twee zuilen): een gladde tong uit de kaak over de ring, die in een lip eindigt en opzij uitloopt in een plat
    blad met drie hoekige lobben, elk hol als een lepel; daaronder een klok met een scherpe middenrib, waarvan de onderrand opzij in een voluut
    omrolt; dan een lensje en een kleine klok met plooien, met opzij weer een blad met twee lobben."""
    r = kl.blok((-0.012, -1.134), (0.166, -0.498), 0.0008, -0.022)
    s, h = np.abs(r.X), r.Y
    # blad opzij: een vlakke plaat met drie lobben
    r.plaat(beide([(0, -0.520), (0.040, -0.520), (0.040, -0.572), (0.044, -0.600), (0.050, -0.628), (0.062, -0.655), (0.079, -0.674), (0.098, -0.682), (0.118, -0.684), (0.134, -0.694), (0.143, -0.712), (0.1455, -0.735),
                   (0.141, -0.7475), (0.126, -0.7510), (0.1120, -0.7550), (0.126, -0.7590), (0.1415, -0.7630), (0.1490, -0.7790), (0.1500, -0.8030), (0.1430, -0.8180), (0.1230, -0.8210), (0.1080, -0.8160), (0.1030, -0.7960), (0.0980, -0.7720),
                   (0.0930, -0.7960), (0.0830, -0.8130), (0.0660, -0.8120), (0.0550, -0.7940), (0.0500, -0.7640), (0.0460, -0.7340), (0.0380, -0.7120), (0.0200, -0.7060), (0, -0.7060)]), 0.0185, rond=0.009, bol=0.003, ver=0.018)
    r.wal([(0.030, -0.655), (0.066, -0.700), (0.094, -0.738), (0.108, -0.768)], [0.034, 0.032, 0.026, 0.016], [0.044, 0.034, 0.028, 0.021], k=0.010, voet=0.010)                # hoofdnerf
    for lijn, b, d in (([(0.090, -0.706), (0.110, -0.714), (0.130, -0.722)], [0.010, 0.0145, 0.0120], [0.002, 0.0090, 0.0070]), ([(0.108, -0.776), (0.122, -0.786), (0.135, -0.796)], [0.009, 0.0150, 0.0125], [0.002, 0.0095, 0.0080]),
                       ([(0.066, -0.752), (0.071, -0.775), (0.075, -0.796)], [0.008, 0.0125, 0.0105], [0.002, 0.0080, 0.0070])):
        r.groef(lijn, b, d)                                                                                    # elke lob is hol als een lepel
    r.vouw([(0.1130, -0.7550), (0.094, -0.746), (0.070, -0.722)], [0.0050, 0.0055, 0.0040], [0.0090, 0.0070, 0.0005])
    r.vouw([(0.0980, -0.7740), (0.088, -0.754), (0.064, -0.722)], [0.0050, 0.0055, 0.0040], [0.0090, 0.0065, 0.0005])
    # tong: begint onder de vouw van de kaak, gaat over de ring en eindigt in een ronde lip
    breed = np.interp(h, [-0.704, -0.690, -0.670, -0.650, -0.628, -0.600, -0.572, -0.530, -0.506], [0.040, 0.050, 0.054, 0.052, 0.048, 0.044, 0.040, 0.038, 0.037])
    dik = np.interp(h, [-0.704, -0.680, -0.655, -0.632, -0.606, -0.580, -0.555, -0.530, -0.506], [0.037, 0.040, 0.046, 0.052, 0.051, 0.045, 0.043, 0.048, 0.055])
    kant = np.sqrt(np.clip(1 - np.clip(1 - np.minimum(h + 0.7050, -0.5035 - h) / 0.0110, 0, 1) ** 2, 0, 1))
    lijf = dik * (0.35 + 0.65 * kant) * np.clip(1 - np.clip(s / breed, 0, 1) ** 2.8, 0, 1) ** (1 / 2.6)
    r.vloei(np.where((h > -0.7050) & (h < -0.5035) & (s < breed), lijf, r.bodem), 0.007)
    r.groef([(0, -0.640), (0, -0.670), (0, -0.690)], [0.008, 0.014, 0.012], [0.0010, 0.0045, 0.0020])                                                                       # flauwe holte boven de lip
    # klok: smal onder de lip, wijd uitlopend, met een scherpe rib in het midden
    W = np.interp(h, [-0.926, -0.914, -0.896, -0.874, -0.850, -0.800, -0.745, -0.700], [0.072, 0.066, 0.046, 0.033, 0.027, 0.020, 0.0145, 0.0150])
    T = np.interp(h, [-0.930, -0.916, -0.894, -0.873, -0.846, -0.821, -0.796, -0.769, -0.734, -0.704], [0.028, 0.040, 0.046, 0.048, 0.044, 0.037, 0.026, 0.017, 0.012, 0.014])
    x = np.clip(s / W, 0, 1)
    klok = T - (T - 0.010) * (0.75 * x + 0.25 * x ** 3) - 0.012 * np.clip((x - 0.86) / 0.14, 0, 1) ** 2
    r.vloei(np.where((h < -0.7060) & (h > -0.9240) & (s < W), klok, r.bodem), 0.002)
    r.wal([(0, -0.9180), (0.030, -0.9140), (0.056, -0.9170), (0.074, -0.9210)], [0.0075, 0.0070, 0.0065, 0.0060], [0.0480, 0.0400, 0.0310, 0.0260], k=0.004)                 # omgerolde onderrand
    r.knop((0, -0.9450), (0.0270, 0.0115), 0.0330, dik=0.018)                                                                                                               # lensje
    r.vouw([(-0.030, -0.9450), (0.030, -0.9450)], [0.0016, 0.0016], [0.0030, 0.0030])
    # kleine klok: een ronde kap met een rand, daaronder twee brede plooien die onderaan in een punt eindigen, en opzij een glad blad met twee lobben
    r.plaat(beide([(0, -0.990), (0.030, -0.992), (0.036, -1.020), (0.040, -1.036), (0.052, -1.045), (0.062, -1.053), (0.0705, -1.064), (0.0730, -1.077), (0.0680, -1.0825), (0.0765, -1.0885), (0.0780, -1.104), (0.0760, -1.119), (0.0680, -1.1245),
                   (0.0360, -1.1225), (0.0300, -1.1260), (0.0220, -1.1310), (0.0140, -1.1240), (0.0070, -1.1160), (0, -1.1150)]), 0.0150, rond=0.008, bol=0.002, ver=0.015)
    r.groef([(0.050, -1.062), (0.062, -1.069)], [0.0090, 0.0090], [0.0045, 0.0045])
    r.groef([(0.050, -1.102), (0.066, -1.104)], [0.0120, 0.0120], [0.0045, 0.0045])
    r.vouw([(0.0700, -1.0825), (0.054, -1.078), (0.042, -1.064)], [0.0050, 0.0050, 0.0035], [0.0080, 0.0050, 0.0005])
    x = s / np.interp(h, [-1.124, -1.050, -1.010, -0.980], [0.0415, 0.0410, 0.0385, 0.0360])
    dal = np.interp(h, [-1.126, -1.085, -1.040, -0.985], [0.0120, 0.0100, 0.0150, 0.0230])                                                                                   # de plooien worden naar onderen dieper
    rib = np.interp(h, [-1.126, -1.100, -1.040, -0.985], [0.0230, 0.0300, 0.0340, 0.0330])
    golf = np.interp(x, [0, 0.12, 0.27, 0.45, 0.61, 0.76, 0.88, 1.0], [1, 0.96, 0.45, 0.0, 0.45, 0.86, 0.72, 0.10])
    onder = np.interp(x, [0, 0.20, 0.50, 0.72, 1.0], [-1.1140, -1.1180, -1.1290, -1.1230, -1.1180])
    r.vloei(np.where((x < 1) & (h < -0.980) & (h > onder), np.minimum(dal + (rib - dal) * golf, 0.004 + 3.0 * (h - onder)), r.bodem), 0.002)
    kap = np.hypot(s / 0.0400, np.maximum(h + 0.9890, 0) / 0.0315)
    r.vloei(np.where((h > -0.9905) & (kap < 1), 0.004 + 0.0370 * np.sqrt(np.clip(1 - kap ** 2.4, 0, 1)), r.bodem), 0.0005)
    r.klaar(0.0008)
    om_schacht(kl, r)
    # voluut: het eind van de rol, opzij gekeerd
    krul(kl, (0.0600, 0.2560, -0.8930), (0.95, 0.31, 0), (0, 0, 1), 0.0315, plat=0.72, slagen=1.55, draai=200, diep=0.165)


def klokje(kl, H, W, T, rand, plooi=lambda x, h: 0.0, hol=0.0, k=0.002):
    """Half klokje tegen de schacht onder de console. Op de hoogten H (van onder naar boven) is het W breed (half) en T dik; rand(x) = de hoogte van
    de onderrand (x = -1..1 over de breedte); plooi = zo diep zijn de groeven; hol = zo ver is het van onderen uitgehold."""
    def maat(P):
        ver, s, h = np.hypot(P[..., 0], P[..., 1]) - SCHACHT, SCHACHT * np.arctan2(P[..., 1], P[..., 0]), P[..., 2]
        x = s / np.interp(h, H, W)
        return ver, x, h, np.interp(h, H, T) * np.sqrt(np.clip(1 - x ** 2, 0, 1)), rand(np.clip(x, -1, 1))

    def lijf(P):
        ver, x, h, dik, onder = maat(P)
        return np.maximum.reduce([(ver - dik + plooi(x, h)) * 0.72, -0.012 - ver, h - H[-1], onder - h])

    def mond(P):
        ver, x, h, dik, onder = maat(P)
        return np.maximum.reduce([(ver - dik + 0.0085) * 0.72, 0.002 - ver, (h - onder - hol * (1 - 0.6 * x ** 2)) * 0.8])
    laag, hoog = (0.215, 0, H[0] - 0.006), (SCHACHT + max(T) + 0.012, max(W) + 0.010, H[-1] + 0.006)
    kl.vorm(laag, hoog, lijf, k=k)
    if hol and kl.fijn:
        kl.vorm(laag, hoog, mond, k=0.001, weg=True)


def gaten(kl, omtrek, van, tot):
    """Gat in de schachtkant van de console: omtrek in (s, h), van en tot = hoe ver uit de schacht."""
    lijn = vloeiend(omtrek + omtrek[:1], 3)[:-1]

    def vorm(P):
        ver, s = np.hypot(P[..., 0], P[..., 1]) - SCHACHT, SCHACHT * np.arctan2(P[..., 1], P[..., 0])
        return np.maximum.reduce([sn.veelhoek(s, P[..., 2], lijn), van - ver, ver - tot])
    x, y = [q[0] for q in omtrek], [q[1] for q in omtrek]
    kl.vorm((0.20, max(0, min(x) - 0.010), min(y) - 0.010), (SCHACHT + tot + 0.01, max(x) + 0.010, max(y) + 0.010), vorm, k=0.001, weg=True)


def tros(kl):
    """Slinger onder het schild, van F65731 (15 graden uit het midden) en F65730: onder de rol een wig tussen twee donkere gaten, dan twee
    klokjes in elkaar, waarvan de lobben opzij lager hangen dan die in het midden, en daaruit een knop."""
    gaten(kl, [(0.0120, -0.7100), (0.0180, -0.6960), (0.0290, -0.6890), (0.0345, -0.6960), (0.0350, -0.7390), (0.0230, -0.7390), (0.0165, -0.7230)], 0.0, 0.075)
    klokje(kl, [-0.7380, -0.7340, -0.7060, -0.6980], [0.0220, 0.0220, 0.0080, 0.0050], [0.0300, 0.0320, 0.0380, 0.0380], lambda x: -0.7365)
    # de lobben opzij hangen lager dan die in het midden
    klokje(kl, [-0.8230, -0.8120, -0.7960, -0.7810, -0.7600, -0.7450, -0.7380], [0.0570, 0.0565, 0.0500, 0.0430, 0.0365, 0.0350, 0.0325], [0.0370, 0.0380, 0.0380, 0.0365, 0.0350, 0.0335, 0.0300],
           lambda x: -0.7790 - 0.0420 * np.abs(x) ** 2.6, lambda x, h: 0.0025 * np.exp(-((np.abs(x) - 0.42) / 0.12) ** 2), hol=0.030)
    klokje(kl, [-0.8740, -0.8450, -0.8250, -0.8080, -0.7960, -0.7840], [0.0490, 0.0480, 0.0430, 0.0345, 0.0255, 0.0195], [0.0450, 0.0440, 0.0385, 0.0285, 0.0195, 0.0150],
           lambda x: -0.8490 - 0.0220 * np.abs(x) ** 2.2 + 0.0040 * (1 - np.abs(np.sin(2 * np.pi * x)) ** 0.7),
           lambda x, h: 0.0035 * np.clip((-0.812 - h) / 0.025, 0, 1) * (np.exp(-(x / 0.085) ** 2) + np.exp(-((np.abs(x) - 0.5) / 0.085) ** 2)), hol=0.030)
    kl.bol((SCHACHT + 0.008, 0, -0.8900), (0.0250, 0.0330, 0.0385), 0.002)
    kl.worst([(SCHACHT + 0.030, 0.0120, -0.8740), (SCHACHT + 0.027, 0.0210, -0.8950), (SCHACHT + 0.021, 0.0175, -0.9160)], [0.0024, 0.0040, 0.0022], 0.0015, weg=True)


def kelk_en_appel(kl):
    """Slinger onder het blad, van F65731 en F65730: een knopje tussen twee gaten, dan een steel met aan elke kant een hol blad dat
    naar buiten omkrult, met een diepe gleuf ertussen, een ring, en daaruit een dennenappel."""
    klokje(kl, [-0.7680, -0.7560, -0.7360, -0.7240], [0.0210, 0.0270, 0.0290, 0.0270], [0.0210, 0.0240, 0.0270, 0.0270], lambda x: -0.7660)
    gaten(kl, [(0.0135, -0.7440), (0.0165, -0.7320), (0.0220, -0.7320), (0.0240, -0.7450), (0.0225, -0.7600), (0.0165, -0.7600)], 0.0, 0.060)
    kl.bol((SCHACHT + 0.018, 0, -0.7470), (0.0140, 0.0105, 0.0120), 0.002)
    klokje(kl, [-0.9040, -0.8940, -0.8840, -0.8780], [0.0360, 0.0390, 0.0375, 0.0320], [0.0340, 0.0390, 0.0375, 0.0290], lambda x: -0.9010 - 0.003 * x ** 2, hol=0.012)
    r = kl.blok((-0.012, -0.892), (0.078, -0.756), 0.0007, -0.022)
    r.plaat([(0.0020, -0.7760), (0.0150, -0.7700), (0.0300, -0.7730), (0.0460, -0.7810), (0.0590, -0.7920), (0.0635, -0.8060), (0.0580, -0.8190), (0.0485, -0.8330), (0.0415, -0.8490), (0.0365, -0.8640), (0.0345, -0.8790), (0.0020, -0.8790)], 0.0230, rond=0.010, bol=0.003, ver=0.02)
    r.groef([(0.024, -0.784), (0.034, -0.804), (0.031, -0.834), (0.026, -0.866)], [0.0080, 0.0110, 0.0090, 0.0065], [0.0020, 0.0090, 0.0080, 0.0030])                          # het blad is hol
    r.wal([(0.034, -0.778), (0.051, -0.787), (0.0595, -0.803), (0.0530, -0.818)], [0.0060, 0.0075, 0.0085, 0.0060], [0.0270, 0.0330, 0.0370, 0.0280], k=0.004, voet=0.010)        # en krult aan de punt om
    r.boor(vloeiend([(0.0050, -0.8060), (0.0100, -0.7970), (0.0150, -0.8060), (0.0158, -0.8400), (0.0168, -0.8680), (0.0110, -0.8745), (0.0056, -0.8680), (0.0048, -0.8400), (0.0050, -0.8060)]), 0.0, flank=0.003)
    r.wal([(0, -0.758), (0, -0.820), (0, -0.880)], [0.0060, 0.0052, 0.0058], [0.0300, 0.0300, 0.0320], k=0.002, voet=0.004)
    r.klaar(0.0007)
    om_schacht(kl, r, dier=False)

    def appel(P):
        ver, s, h = np.hypot(P[..., 0], P[..., 1]) - SCHACHT, SCHACHT * np.arctan2(P[..., 1], P[..., 0]), P[..., 2]
        x = s / np.interp(h, [-0.9880, -0.9800, -0.9650, -0.9450, -0.9250, -0.9050, -0.8850], [0.0030, 0.0110, 0.0215, 0.0305, 0.0345, 0.0330, 0.0280])
        dik = np.interp(h, [-0.9880, -0.9800, -0.9650, -0.9450, -0.9250, -0.9050, -0.8850], [0.0040, 0.0120, 0.0220, 0.0300, 0.0330, 0.0300, 0.0240]) * np.sqrt(np.clip(1 - x ** 2, 0, 1))
        boog = 0.0360 * np.arcsin(np.clip(x, -1, 1))                                                                                       # langs de ronding gemeten
        schub = np.abs(np.cos(np.pi * (boog / 0.0220 + h / 0.0280)) * np.cos(np.pi * (boog / 0.0220 - h / 0.0280)))
        return np.maximum.reduce([(ver - dik + 0.0068 * (1 - schub ** 0.8)) * 0.62, -0.012 - ver, h + 0.885, -0.9880 - h])
    kl.vorm((0.215, 0, -0.994), (SCHACHT + 0.045, 0.046, -0.880), appel, k=0.001)


def palmet(kl):
    """Op andere zuilen hangt onder de tong een palmet, van F65730 (zuil recht van voren): een steel met aan elke kant een omgekrulde lob, die van
    boven hol is en aan het eind uitgeboord, een lob die naar onderen wijst, en een spits die naar voren krult. In de oksels zitten diepe gaten."""
    r = kl.blok((-0.012, -0.858), (0.112, -0.676), 0.0007, -0.022)
    r.plaat(beide([(0, -0.680), (0.022, -0.682), (0.036, -0.694), (0.052, -0.691), (0.074, -0.689), (0.092, -0.698), (0.0995, -0.716), (0.0965, -0.735), (0.0830, -0.748), (0.0670, -0.753), (0.0570, -0.761), (0.0640, -0.772), (0.0660, -0.788),
                   (0.0580, -0.802), (0.0450, -0.809), (0.0370, -0.815), (0.0350, -0.826), (0.0240, -0.838), (0.0100, -0.846), (0, -0.848)]), 0.0170, rond=0.009, bol=0.003, ver=0.018)
    r.wal([(0.012, -0.728), (0.032, -0.724), (0.052, -0.731), (0.072, -0.739), (0.088, -0.733)], [0.0090, 0.0100, 0.0100, 0.0090, 0.0070], [0.0230, 0.0270, 0.0290, 0.0280, 0.0230], k=0.005, voet=0.010)   # onderste rol van de lob
    r.wal([(0.030, -0.699), (0.054, -0.6965), (0.076, -0.6960), (0.090, -0.7060)], [0.0060, 0.0065, 0.0065, 0.0060], [0.0210, 0.0250, 0.0260, 0.0230], k=0.004, voet=0.010)                             # bovenste rol
    r.groef([(0.036, -0.7110), (0.056, -0.7115), (0.076, -0.7150)], [0.0060, 0.0075, 0.0085], [0.0060, 0.0170, 0.0200])
    r.boorgat((0.0775, -0.7205), (0.0085, 0.0078), -0.012, 0.0025)
    r.wal([(0.022, -0.748), (0.028, -0.770), (0.038, -0.790), (0.050, -0.796)], [0.0070, 0.0080, 0.0085, 0.0070], [0.0230, 0.0270, 0.0270, 0.0220], k=0.004, voet=0.010)                                 # onderste lob
    r.boor(vloeiend([(0.0300, -0.7500), (0.0385, -0.7510), (0.0480, -0.7660), (0.0580, -0.7840), (0.0540, -0.7890), (0.0440, -0.7800), (0.0350, -0.7660), (0.0300, -0.7500)]), -0.014, flank=0.003)
    r.boorgat((0.0325, -0.8150), (0.0050, 0.0050), -0.006, 0.0025)
    r.wal([(0, -0.684), (0, -0.740), (0, -0.800), (0, -0.836)], [0.0085, 0.0068, 0.0062, 0.0090], [0.0320, 0.0300, 0.0290, 0.0290], k=0.003, voet=0.008)                                               # steel
    r.vouw([(0.0105, -0.716), (0.0125, -0.760), (0.0145, -0.805), (0.0125, -0.832)], [0.0036, 0.0052, 0.0056, 0.0040], [0.0040, 0.0110, 0.0120, 0.0060])
    r.berg((0, -0.8350), (0.0190, 0.0125), 0.0310, k=0.006, voet=0.010)                                                                                                                               # spits, naar voren gekruld
    r.klaar(0.0007)
    om_schacht(kl, r, dier=False)


ONTWERP = {"schild": (schildconsole, tros), "blad": (bladconsole, kelk_en_appel), "palmet": (lambda kl: bladconsole(kl, KORT), palmet)}


def kwart(stap, dicht, ontwerp, dier=True):
    kl = (Grof if dicht else Steen)((0, 0, ONDER), HOOG, stap)
    kl.vorm((0, 0, -0.67), (0.34, 0.37, -0.19), kelk, k=0)
    blad(kl)
    console, onder = ONTWERP[ontwerp]
    for deel in (hals, console, zijkant, kop, hoorn, haar, plooien, hanger, onder) if dier else (console, zijkant, onder):
        deel(kl)
    kl.strijk(0.42)
    if dicht:
        kl.dicht(dicht)
    return kl


@sn.bewaar
def beeldwerk(stap=0.0025, doel=110000, dicht=0, ontwerp="schild", muur=False):
    kl = kwart(stap, dicht, ontwerp)
    kl.ook_g(kwart(stap, dicht, ontwerp, False) if muur else None)
    return kl.gaas(doel, gelijk=False)


def strak(seg=48):
    """Blok onder de dekplaat en de twee trommels onder de uitbouw."""
    rand = [(-0.300, -0.362), (0.300, -0.362), (0.300, 0.362), (-0.300, 0.362)]
    lagen = [(-0.222, 0.004), (-0.218, 0.0), (-0.118, 0.0)]
    P = [(a - math.copysign(i, a), g - math.copysign(i, g), h) for h, i in lagen for a, g in rand]
    V = [(4 * r + i, 4 * r + (i + 1) % 4, 4 * r + 4 + (i + 1) % 4, 4 * r + 4 + i) for r in (0, 1) for i in range(4)] + [(3, 2, 1, 0), (8, 9, 10, 11)]
    hart, r = TROMMEL
    trommel = sn.draai([(0, -0.205), (r - 0.003, -0.205), (r, -0.202), (r, -0.118), (0, -0.118)], seg)
    return sn.voeg((P, V), *(([(a + s * hart, g, h) for a, g, h in trommel[0]], trommel[1]) for s in (-1, 1)))


def steen(fijnheid=2, ontwerp="schild", muur=False):
    """(punten, vlakken) in het stelsel van de hal: x dwars op de bogen, y erlangs, z omhoog. 2 = volledig, 1 = lichte kijker, 0 = webmodel.
    muur = voor de muurzuilen: tegen de muur (y < 0) zit geen dier (F65731, F65729)."""
    klei = beeldwerk(doel=85000 if muur else 110000, ontwerp=ontwerp, muur=muur) if fijnheid == 2 else beeldwerk(0.0050, 4800 if muur else 6400, 1, ontwerp, muur)
    return sn.voeg(klei, strak(48 if fijnheid == 2 else 24))
