"""Een mensengezicht in klei, voor de koppen in het beeldhouwwerk (sluitsteen in de hal, kopjes in het boogjesfries).

Ware grootte, met de oorsprong tussen de ogen: a = opzij (gespiegeld), g = naar voren, h = omhoog. Van oog tot kin is het 11 cm bij een
dichte mond. Zet het met perron/beeldhouw.Elders op zijn plaats, gedraaid en geschaald. De koppen op de foto's zijn klein: het gezicht
geeft de verhoudingen en de schaduwen, geen portret.
"""
import math

import numpy as np

from . import snijwerk as sn


def gezicht(k, open_=0.0, mond=0.020, lang=1.0, wang=1.0, neus=1.0, frons=0.0):
    """open_ = zo ver hangt de kaak open (m), mond = halve breedte van de mond, lang = lengte van oog tot kin, wang en neus = hoe vol en hoe
    groot, frons = hoe ver de wenkbrauwen in het midden omlaag gaan (m)."""
    z = lambda h: h * lang                                                         # alleen onder de ogen
    kin = z(-0.098) - open_
    k.bol((0, -0.085, 0.030), (0.078, 0.098, 0.100), 0.010)                        # schedel
    k.bol((0, -0.028, 0.045), (0.064, 0.045, 0.045), 0.015)                        # voorhoofd
    k.bol((0, -0.046, z(-0.045) - open_ / 2), (0.064, 0.060, 0.078 * lang + open_ / 2), 0.015)
    k.worst([(0, 0.000, kin), (0.028, -0.010, kin + 0.007), (0.050, -0.038, z(-0.068) - 0.5 * open_), (0.063, -0.060, z(-0.030))], [0.020, 0.018, 0.017, 0.014], 0.016)      # kaaklijn
    k.bol((0, 0.013, kin + 0.001), (0.0175, 0.0150, 0.0135), 0.012)                # kin
    k.bol((0.046, -0.016, z(-0.028)), (0.023, 0.022, 0.017), 0.012)                # jukbeen
    k.bol((0.036, -0.010, z(-0.056)), (0.027 * wang, 0.026 * wang, 0.028), 0.014)  # wang
    # ogen: kas, bol, leden en een geboorde pupil
    k.bol((0.032, 0.021, -0.003), (0.0190, 0.0160, 0.0120), 0.006, weg=True)
    k.worst([(0.007, 0.0190, 0.012 - frons), (0.022, 0.0225, 0.018 - 0.4 * frons), (0.040, 0.0175, 0.0175), (0.057, 0.0000, 0.008)], [0.0062, 0.0074, 0.0066, 0.0040], 0.007)      # wenkbrauw
    k.bol((0.0310, -0.0015, -0.0020), (0.0135, 0.0130, 0.0125), 0.002)
    k.worst([(0.0165, 0.0080, -0.0030), (0.0235, 0.0130, 0.0050), (0.0330, 0.0135, 0.0070), (0.0420, 0.0085, 0.0040), (0.0480, 0.0000, -0.0035)], [0.0022, 0.0030, 0.0032, 0.0029, 0.0020], 0.002)
    k.worst([(0.0175, 0.0075, -0.0045), (0.0260, 0.0105, -0.0105), (0.0360, 0.0100, -0.0112), (0.0460, 0.0020, -0.0055)], [0.0020, 0.0025, 0.0025, 0.0018], 0.003)
    k.worst([(0.0310, 0.0150, -0.0015), (0.0310, 0.0070, -0.0015)], [0.0032, 0.0028], 0.001, weg=True)
    # neus
    n = lambda a, g, h: (a * neus, 0.012 + (g - 0.012) * neus, z(h))
    k.worst([n(0, 0.013, 0.008), n(0, 0.024, -0.018), n(0, 0.034, -0.036)], [0.0068, 0.0084 * neus, 0.0098 * neus], 0.008)
    k.bol(n(0, 0.0365, -0.0400), (0.0100 * neus, 0.0110 * neus, 0.0095 * neus), 0.005)
    k.bol(n(0.0125, 0.0250, -0.0420), (0.0076 * neus, 0.0105 * neus, 0.0074 * neus), 0.005)
    k.worst([n(0.0068, 0.0330, -0.0530), n(0.0072, 0.0290, -0.0440)], [0.0034, 0.0028], 0.001, weg=True)
    k.worst([n(0.0190, 0.0230, -0.0390), (mond + 0.007, 0.0170, z(-0.057)), (mond + 0.010, 0.0080, z(-0.078) - 0.6 * open_)], [0.0022, 0.0032, 0.0022], 0.007, weg=True)      # plooi naast de mond
    # mond: dicht, of een open ring
    h0 = z(-0.067) - open_ / 2
    if open_ > 0.004:
        hoog = open_ / 2 + 0.0035
        k.bol((0, 0.018, h0), (mond * 0.95, 0.040, hoog), 0.003, weg=True)
        q = np.radians(np.linspace(-90, 90, 13))
        k.worst([(mond * math.cos(x), 0.0255 - 14.0 * (mond * math.cos(x)) ** 2 - (0.004 if x < 0 else 0), h0 + (hoog + 0.0030) * math.sin(x)) for x in q],
                [0.0052 if x < -0.8 else 0.0044 for x in q], 0.004)
    else:
        k.worst([(0, 0.0250, h0 + 0.0040), (0.0060, 0.0258, h0 + 0.0050), (0.6 * mond, 0.0215, h0 + 0.0035), (mond, 0.0130, h0)], [0.0040, 0.0044, 0.0040, 0.0020], 0.003)
        k.worst([(0, 0.0245, h0 - 0.0058), (0.5 * mond, 0.0220, h0 - 0.0052), (mond, 0.0125, h0)], [0.0054, 0.0050, 0.0020], 0.003)
        k.worst([(0, 0.0300, h0 - 0.0008), (0.5 * mond, 0.0275, h0), (1.05 * mond, 0.0160, h0)], [0.0014, 0.0014, 0.0010], 0.002, weg=True)


def krul(k, hart, normaal, op, straal, plat=0.50, slagen=1.35, draai=0.0, diep=0.21):
    """Een krul als een slakje: een plat kussen met een spiraal erin. hart = midden van de voet, normaal = naar je toe, op = omhoog in het
    vlak van de krul, straal = zo breed is het kussen, plat = zijn hoogte (deel van de straal)."""
    n = np.array(normaal, float)
    n /= np.linalg.norm(n)
    u = np.array(op, float) - (np.array(op, float) @ n) * n
    u /= np.linalg.norm(u)
    w = np.cross(u, n)
    c = np.array(hart, float)
    R = straal * (1 + plat ** 2) / (2 * plat)                                      # bol waarvan de kap plat x straal hoog is
    k.worst([c + n * (plat * straal - R), c + n * (plat * straal - R - 0.0005)], [R, R * 0.98], straal * 0.10)
    L = sn.spiraal((0, 0), straal * 1.02, straal * 0.20, draai, slagen, 24, 0.9)
    opp = lambda x, y: math.sqrt(max(R * R - x * x - y * y, 0.0)) + plat * straal - R
    k.worst([c + w * x + u * y + n * (opp(x, y) + 0.02 * straal) for x, y in L], [straal * diep * (1.0 - 0.30 * i / 24) for i in range(25)], straal * 0.10, weg=True)
