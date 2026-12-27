"""De leeuw onder de consoles van de hoge kap: manen, kop, poten en het blad op de krul (C1.2).

Geboetseerd naar een foto van het oorspronkelijke beeld door Willem Nabuurs (2011, Wikimedia Commons, CC BY-SA 3.0). De camera
daarvan is teruggerekend op de maten van HUA 959-3221 FF; de lokken zijn een voor een overgetrokken (leeuw_lokken.py). De foto's
RAN F65728 (1894) en F45949 (1895) tonen dezelfde vorm. Een foto van FakirNL (2020) toont een andere leeuw uit de reeks, van voren.

Assen: a langs de gevel met 0 in het hart, g uit de gevel naar het spoor, h boven peil. Kop, poten en blad zijn gespiegeld om
a = 0; de manen en het borsthaar niet, want daar verschillen links en rechts.
"""
import math

import numpy as np

from .beeldhouw import Klei
from .leeuw_lokken import GROEVEN, LOKKEN


class Zuil:
    """Rond lijf met per hoogte een halve breedte, een diepte en de macht van de superellips (2 = ellips, hoger = hoekiger):
    tabel = [(h, breedte, diepte, macht)], van laag naar hoog."""

    def __init__(self, tabel, achter=None):
        self.h, self.w, self.d, self.m = np.array(tabel, float).T
        self.achter = np.array(achter, float).T if achter else None

    def maat(self, h):
        return np.interp(h, self.h, self.w), np.interp(h, self.h, self.d), np.interp(h, self.h, self.m)

    def afstand(self, P):
        w, d, m = self.maat(P[..., 2])
        a, g = np.abs(P[..., 0]), np.maximum(P[..., 1], 0)
        q = ((a / w) ** m + (g / d) ** m) ** (1 / m)
        s = (q - 1) * np.where(q > 1e-6, np.hypot(a, g) / np.maximum(q, 1e-6), w)
        s = np.maximum(s, np.maximum(P[..., 2] - self.h[-1], self.h[0] - P[..., 2]))
        if self.achter is not None:                                                # schuin afgesneden aan de achterkant
            s = np.maximum(s, 0.8 * (np.interp(P[..., 2], *self.achter) - P[..., 1]))
        return s

    def in_klei(self, k, meng=0.01):
        w, d = self.w.max() + 0.02, self.d.max() + 0.02
        k.vorm((0, -0.03, self.h[0] - 0.02), (w, d, self.h[-1] + 0.02), self.afstand, meng)

    def punt(self, u, h, uit=0.0):
        """Punt op het oppervlak, u meter langs de omtrek vanaf het midden van de voorkant; uit = zo ver naar buiten."""
        w, d, m = self.maat(h)
        t = np.linspace(0, math.pi / 2, 90)
        a, g = w * np.sin(t) ** (2 / m), d * np.cos(t) ** (2 / m)
        weg = np.concatenate([[0], np.cumsum(np.hypot(np.diff(a), np.diff(g)))])
        x, y = np.interp(abs(u), weg, a), np.interp(abs(u), weg, g)
        if abs(u) > weg[-1]:
            y -= abs(u) - weg[-1]
        n = np.array([(x / w) ** (m - 1) / w, (max(y, 0) / d) ** (m - 1) / d])
        n /= max(np.linalg.norm(n), 1e-9)
        return np.array([math.copysign(x + uit * n[0], u) if u else x + uit * n[0], y + uit * n[1], h])


# lijf onder de manen en het kleed, naar de omtrek op de foto; achterlangs loopt de rug schuin omhoog
LIJF = Zuil([(5.215, 0.171, 0.424, 3.5), (5.262, 0.173, 0.426, 3.5), (5.300, 0.180, 0.438, 3.6), (5.360, 0.184, 0.448, 3.7), (5.420, 0.184, 0.452, 3.9),
             (5.460, 0.180, 0.456, 4.0), (5.500, 0.173, 0.458, 4.1), (5.550, 0.164, 0.464, 4.2), (5.620, 0.156, 0.478, 4.6), (5.680, 0.152, 0.502, 5.5),
             (5.720, 0.155, 0.530, 6.5), (5.770, 0.154, 0.543, 7.0), (5.810, 0.152, 0.543, 7.0)],
            [(5.215, -0.10), (5.42, -0.02), (5.52, 0.035), (5.62, 0.10), (5.695, 0.19), (5.75, 0.31), (5.785, 0.42)])


def vloeiend(punten, stap):
    """Vloeiende lijn door de punten (Catmull-Rom), met om de stap een punt."""
    P = np.array(punten, float)
    P = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    uit = []
    for p0, p1, p2, p3 in zip(P, P[1:], P[2:], P[3:]):
        n = max(1, int(np.ceil(np.hypot(*(p2 - p1)[:2]) / stap)))
        for t in np.arange(n) / n:
            uit.append(0.5 * (2 * p1 + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t ** 2 + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    return np.array(uit + [P[-2]])


def beide_flanken(lijnen, grens=-0.165):
    """De lijnen zelf, en voor de flank die niet op de foto staat het spiegelbeeld van de andere."""
    return list(lijnen) + [[(-u, h, *r) for u, h, *r in lijn] for lijn in lijnen if np.mean([q[0] for q in lijn]) < grens]


def manen(k):
    k.vorm((-0.22, -0.03, 5.262), (0.22, 0.56, 5.81), lambda P: LIJF.afstand(P) + 0.009)
    lokken = []
    for lijn in beide_flanken(LOKKEN):
        L = vloeiend(lijn, 0.007)
        r = np.maximum(1.35 * L[:, 2], 0.0060)
        op = np.minimum(0.0030 + 0.40 * r, 0.0110)                                 # zo ver komt de lok uit het lijf
        bol = (r ** 2 + op ** 2) / (2 * op)
        k.worst([LIJF.punt(u, h, z) for (u, h, _), z in zip(L, op - bol)], bol, 0.0015)
        lokken.append((L, r, op, bol))
    for L, r, op, bol in lokken:                                                   # fijne groeven, zodat een lok uit strengen bestaat
        if r.max() < 0.0110:
            continue
        loop = np.gradient(L[:, :2], axis=0)
        dwars = np.stack([-loop[:, 1], loop[:, 0]], axis=1) / np.maximum(np.hypot(*loop.T), 1e-9)[:, None]
        for x in (-0.52, 0.02, 0.50) if r.max() > 0.0190 else (-0.36, 0.34):
            lijn = [LIJF.punt(u + x * q * du, h + x * q * dh, z - b + math.sqrt(b * b - (x * q) ** 2) + 0.0030)
                    for (u, h, _), q, z, b, (du, dh) in zip(L[1:-1], r[1:-1], op[1:-1], bol[1:-1], dwars[1:-1])]
            k.worst(lijn, np.full(len(lijn), 0.0052), 0.0015, weg=True)
    for lijn in beide_flanken(GROEVEN):
        L = vloeiend(lijn, 0.007)
        r = np.minimum(np.maximum(0.85 * L[:, 2], 0.0036), 0.0120)
        for uit, dik in ((0.0000, 1.0), (0.0060, 1.1), (0.0125, 1.35)):
            k.worst([LIJF.punt(u, h, uit) for u, h, _ in L], dik * r, 0.004, weg=True)
    k.bol((0, 0.530, 5.550), (0.076, 0.080, 0.090), 0.006, weg=True)               # plaats voor het gezicht
    k.bol((0, 0.500, 5.490), (0.060, 0.090, 0.036), 0.006, weg=True)               # en voor de bek
    gezicht = Klei((0, 0.380, 5.262 + k.stap * round(0.138 / k.stap)), (0.115, 0.590, 5.700), k.stap)
    gezicht.o[1] = k.o[1] + k.stap * round((0.380 - k.o[1]) / k.stap)
    kop(gezicht)
    k.voeg(gezicht, 0.010)


def kop(k):
    aangezicht(k)
    bek(k)


def aangezicht(k):
    """Schedel, wenkbrauwen, ogen, neus en snuit. Ook gebruikt voor de sluitsteen met de brullende leeuw in de hal (beelden/sluitsteen.py)."""
    k.bol((0, 0.418, 5.585), (0.094, 0.077, 0.085), 0.02)                          # schedel
    k.bol((0, 0.412, 5.500), (0.098, 0.078, 0.080), 0.03)                          # wangen en hals
    k.bol((0, 0.461, 5.650), (0.094, 0.068, 0.050), 0.02)                          # voorhoofd
    # kern onder de huid: zonder deze drie kijk je tussen snuit, wang en wenkbrauw door de kop heen
    k.worst([(0.004, 0.4960, 5.6050), (0.010, 0.5030, 5.5700), (0.012, 0.5060, 5.5460)], [0.0240, 0.0230, 0.0200], 0.012)      # neusbeen
    k.bol((0.0320, 0.4820, 5.5970), (0.0310, 0.0250, 0.0230), 0.010)               # oogkas
    k.bol((0, 0.4900, 5.5420), (0.0580, 0.0340, 0.0180), 0.010)                    # bovenkaak
    # neus: kort en breed, met rimpels boven de punt
    k.worst([(0, 0.508, 5.622), (0, 0.524, 5.592), (0, 0.533, 5.566)], [0.0150, 0.0175, 0.0205], 0.010)
    k.bol((0, 0.546, 5.5545), (0.0245, 0.0125, 0.0120), 0.004)
    k.bol((0.0185, 0.541, 5.5515), (0.0110, 0.0140, 0.0100), 0.003)
    k.bol((0.0140, 0.5545, 5.5430), (0.0074, 0.0110, 0.0048), 0.0015, weg=True)    # neusgat
    for h, g in ((5.581, 0.5470), (5.593, 0.5430)):
        k.worst([(0, g, h), (0.0145, g - 0.005, h - 0.004)], [0.0036, 0.0026], 0.003, weg=True)
    # wenkbrauwen: zwaar, met een knobbel naast de neus en een boog naar buiten
    k.worst([(0.0325, 0.5245, 5.588), (0.0360, 0.5240, 5.606), (0.0480, 0.5150, 5.6270), (0.0660, 0.5000, 5.6330), (0.0810, 0.4800, 5.6230), (0.0900, 0.4600, 5.6060)],
            [0.0160, 0.0180, 0.0185, 0.0160, 0.0125, 0.0070], 0.010)
    k.worst([(0.0135, 0.532, 5.662), (0.0150, 0.541, 5.632), (0.0145, 0.543, 5.602)], [0.0024, 0.0040, 0.0036], 0.002, weg=True)     # frons
    # ogen, diep onder de wenkbrauw, bijna dichtgeknepen
    k.bol((0.0500, 0.5060, 5.5950), (0.0060, 0.0080, 0.0070), 0.006, weg=True)     # binnenhoek
    k.bol((0.0640, 0.4760, 5.5945), (0.0190, 0.0200, 0.0125), 0.003)             # oogbol
    k.worst([(0.0480, 0.4960, 5.5970), (0.0560, 0.4955, 5.6065), (0.0670, 0.4870, 5.6105), (0.0790, 0.4690, 5.6080)], [0.0040, 0.0050, 0.0050, 0.0036], 0.003)     # bovenste ooglid
    k.worst([(0.0500, 0.4930, 5.5830), (0.0620, 0.4870, 5.5805), (0.0770, 0.4700, 5.5860)], [0.0046, 0.0056, 0.0040], 0.005)              # wal onder het oog
    k.bol((0.0430, 0.4720, 5.5580), (0.0360, 0.0370, 0.0270), 0.018)               # wang naast de neus
    k.bol((0.0720, 0.4590, 5.5640), (0.0250, 0.0250, 0.0170), 0.010)               # jukbeen
    k.worst([(0.0270, 0.5170, 5.5680), (0.0420, 0.5020, 5.5790)], [0.0100, 0.0080], 0.012)            # huid tussen neus en ooghoek
    # snuit: twee kussens die naar achteren en omlaag lopen, met een kloof onder de neus en een plooi erboven
    k.worst([(0.0165, 0.5320, 5.5310), (0.0330, 0.5190, 5.5285), (0.0510, 0.4980, 5.5270)], [0.0210, 0.0165, 0.0090], 0.007)
    k.worst([(0, 0.5530, 5.5430), (0, 0.5510, 5.5250), (0, 0.5510, 5.5120)], [0.0060, 0.0056, 0.0044], 0.003, weg=True)
    k.worst([(0.0270, 0.5400, 5.5700), (0.0400, 0.5210, 5.5560), (0.0560, 0.4990, 5.5400)], [0.0030, 0.0036, 0.0024], 0.004, weg=True)


def bek(k):
    # de onderkaak ligt 7 cm terug, de lip loopt met een ring om de mondhoek
    k.bol((0, 0.4900, 5.4920), (0.0580, 0.0660, 0.0300), 0.003, weg=True)
    lip = [(0.0040, 0.5430, 5.5170), (0.0200, 0.5430, 5.5160), (0.0380, 0.5290, 5.5210), (0.0540, 0.5080, 5.5230), (0.0630, 0.4920, 5.5130), (0.0660, 0.4830, 5.4950),
           (0.0600, 0.4760, 5.4780), (0.0470, 0.4710, 5.4690)]
    k.worst(lip, [0.0050, 0.0056, 0.0056, 0.0058, 0.0062, 0.0068, 0.0070, 0.0050], 0.005)
    k.worst([(0.0500, 0.4960, 5.5330), (0.0660, 0.4760, 5.5260), (0.0720, 0.4640, 5.5000), (0.0660, 0.4600, 5.4760)], [0.0080, 0.0110, 0.0110, 0.0090], 0.006)      # vlees achter de mondhoek
    k.worst([(0.0800, 0.4710, 5.5320), (0.0860, 0.4600, 5.5060), (0.0840, 0.4550, 5.4800), (0.0720, 0.4560, 5.4590)], [0.0030, 0.0058, 0.0058, 0.0030], 0.012)     # plooi
    # onderkaak: een blok met een vlakke voorkant en tanden, daaronder de kin
    def kaak(P):
        a, g, h = np.abs(P[..., 0]), P[..., 1], P[..., 2]
        voorkant = np.interp(h, [5.452, 5.462, 5.474, 5.489, 5.496, 5.515], [0.474, 0.486, 0.491, 0.487, 0.497, 0.494])
        breed = np.interp(h, [5.452, 5.462, 5.475, 5.489, 5.497, 5.515], [0.0180, 0.0250, 0.0280, 0.0275, 0.0315, 0.0320])
        q = [a - breed, g - voorkant + 2.2 * np.maximum(a - 0.012, 0) ** 1.5, 5.456 - h, h - 5.508]
        return np.sqrt(sum(np.maximum(x + 0.008, 0) ** 2 for x in q)) - 0.008 + np.minimum(np.maximum.reduce(q) + 0.008, 0)

    k.vorm((0, 0.380, 5.430), (0.048, 0.515, 5.530), kaak, 0.003)
    for a, g, r in ((0.0066, 0.4880, 0.0068), (0.0195, 0.4850, 0.0066)):
        k.worst([(a, g, 5.500), (a, g + 0.001, 5.5115)], [r, r * 0.80], 0.0015)
    k.worst([(0.0330, 0.5140, 5.5200), (0.0300, 0.4920, 5.5040)], [0.0092, 0.0070], 0.002)      # hoektand, tot op de onderkaak


POTEN = Zuil([(4.700, 0.112, 0.196, 2.5), (4.745, 0.110, 0.200, 2.5), (4.775, 0.101, 0.192, 2.5), (4.83, 0.103, 0.212, 2.5), (4.90, 0.113, 0.250, 2.5), (4.98, 0.126, 0.290, 2.5),
              (5.05, 0.139, 0.322, 2.5), (5.12, 0.147, 0.340, 2.5), (5.17, 0.147, 0.340, 2.5)])


def poten(k):
    POTEN.in_klei(k)
    voor = lambda h: float(POTEN.maat(h)[1])
    # voeg tussen de twee voorpoten, naar beneden toe dieper
    k.worst([(0, voor(h) + uit, h) for h, uit in ((5.02, 0.012), (4.95, 0.007), (4.87, 0.001), (4.79, -0.004), (4.73, -0.004))], [0.008, 0.017, 0.024, 0.028, 0.028], 0.030, weg=True)
    # achterpoten: opgetrokken, met de knie boven en de voet onder het lijf
    k.bol((0.155, 0.160, 4.895), (0.047, 0.112, 0.124), 0.006, draai=-12)
    k.bol((0.152, 0.140, 4.820), (0.044, 0.108, 0.085), 0.035)
    k.worst([(0.152, 0.165, 4.790), (0.148, 0.150, 4.740)], [0.043, 0.041], 0.025)
    # kreukel tussen de franje en de knie
    k.worst([(0.130, 0.170, 5.085), (0.150, 0.130, 5.062), (0.150, 0.085, 5.042), (0.156, 0.050, 5.000)], [0.012, 0.013, 0.012, 0.007], 0.008)


def borsthaar(k):
    """Plukken haar op de voeg tussen de voorpoten, om en om naar links en rechts, van onder de franje tot de poten."""
    voor = lambda h: float(POTEN.maat(h)[1])
    # hoogte, grootte, kant, uitslag
    plukken = [(4.792, 0.55, 1, 0.8), (4.812, 0.60, -1, 1.1), (4.838, 0.62, 1, 1.3), (4.866, 0.70, 1, 0.6), (4.884, 0.74, -1, 1.2), (4.912, 0.80, 1, 1.1),
               (4.944, 0.86, -1, 0.7), (4.962, 0.94, 1, 1.3), (4.992, 1.00, -1, 1.2), (5.024, 1.10, 1, 0.8), (5.044, 1.10, -1, 1.0)]
    for i, (h, gr, s, op) in enumerate(plukken):                                   # van onder naar boven, zodat elke pluk over de volgende valt
        z = -0.010 + 0.0012 * i
        q = lambda a, dh, uit: (a * gr, voor(h + dh * gr) + z + uit * gr, h + dh * gr)
        for a0, r in ((-0.0075, 0.0056), (0.0, 0.0066), (0.0075, 0.0056)):         # drie strengen die naar één punt lopen
            streng(k, [q(a0 * 0.8, 0.034, -0.002), q(s * 0.006 * op + a0, 0.012, 0.006), q(s * 0.015 * op + a0 * 0.9, -0.010, 0.009),
                       q(s * 0.013 * op + a0 * 0.5, -0.030, 0.006), q(s * 0.002, -0.050, 0.000)], [r * 0.6 * gr, r * gr, r * gr, r * 0.8 * gr, 0.0026])
        streng(k, [q(-s * 0.004, 0.016, 0.000), q(-s * 0.018 * op, 0.004, 0.004), q(-s * 0.028 * op, -0.014, 0.001)], [0.0050 * gr, 0.0058 * gr, 0.0026])     # vlokje de andere kant op


def streng(k, punten, stralen):
    """Vloeiende streng haar door de punten."""
    L = vloeiend([(a, h, g, r) for (a, g, h), r in zip(punten, stralen)], 0.004)
    k.worst([(a, g, h) for a, h, g, _ in L], L[:, 3], 0.003)


def blad(k, hart, straal):
    """Acanthusblad over de voorkant van de krul: dubbele nerf, drie lobben per kant als schubben over elkaar, en een punt die bovenaan terugvalt."""
    g0, h0 = hart

    def stap(q, breed):
        """1 binnen de rand (q < 1), 0 erbuiten, vloeiend over de breedte van de rand."""
        x = np.clip((1 - q) / breed + 0.5, 0, 1)
        return x * x * (3 - 2 * x)

    def dikte(a, hoek):
        """Hoogte van het blad boven de rol; hoek in graden, 0 is recht naar voren en 90 omhoog."""
        rand = np.interp(hoek, [-100, -75, -35, 0, 25, 45], [0.112, 0.122, 0.126, 0.122, 0.112, 0.104])
        top = np.interp(hoek, [-100, -60, -10, 5, 15, 25, 33, 42, 60], [0.012, 0.018, 0.019, 0.0185, 0.0215, 0.0295, 0.0400, 0.0540, 0.0650])
        z = (0.005 + top * np.clip(1 - (a / rand) ** 2, 0, 1) ** 0.5) * stap(a / rand, 0.10)
        for boven, hart_a, br, la, hoog in ((17, 0.079, 0.047, 34, 0.0105), (-15, 0.082, 0.048, 36, 0.0125), (-52, 0.081, 0.047, 38, 0.0140)):
            for schaal, extra, zak in ((1.0, 0.0, 0), (0.66, 0.0052 if boven == -52 else 0.0016, 9), (0.34, 0.0036 if boven == -52 else 0.0010, 15)):
                q = np.sqrt(((a - hart_a - 0.006 * (1 - schaal)) / (br * schaal)) ** 2 + ((hoek - (boven - zak - la * schaal)) / (la * schaal)) ** 2)
                bol = np.clip(1 - 0.75 * q ** 3, 0.25, 1) ** 0.5
                s = stap(q, 0.13 / schaal)
                z = z * (1 - s) + s * (0.002 + top * 0.62 + hoog * bol) if schaal == 1.0 else z + extra * bol * s
                bovenrand = np.clip((hoek - (boven - zak - la * schaal)) / (0.5 * la * schaal), 0, 1)
                z = z - (0.0060 if schaal == 1.0 else 0.0026 if boven == -52 else 0.0) * bovenrand * np.exp(-((q - 1.03) / (0.055 / schaal)) ** 2)
        # nerf: boven spits, naar beneden toe breder, tussen twee groeven
        half = np.interp(hoek, [-100, -60, -10, 26], [0.0135, 0.0115, 0.0065, 0.0008])
        op = stap((hoek + 40) / 68, 0.14)
        z = z - 0.0075 * op * np.exp(-((a - half - 0.0025) / 0.0034) ** 2)
        # punt die bovenaan over de krul terugvalt: een lob in het midden en een krulletje aan elke kant
        for ha, hh, br, la, hoog in ((0.0, 39, 0.031, 22, 0.0085), (0.036, 37, 0.0150, 11, 0.0100)):
            q = np.sqrt(((a - ha) / br) ** 2 + ((hoek - hh) / la) ** 2)
            s = stap(q, 0.0065 / br)
            z = z * (1 - s) + s * (0.005 + top * np.clip(1 - (a / rand) ** 2, 0, 1) ** 0.5 + hoog * np.clip(1 - 0.75 * q ** 3, 0.25, 1) ** 0.5)
            z = z - 0.0040 * np.exp(-((q - 1.08) / (0.0045 / br)) ** 2) * (hoek < hh)
        return z

    def rol(P):
        r = np.hypot(P[..., 1] - g0, P[..., 2] - h0)
        hoek = np.degrees(np.arctan2(P[..., 2] - h0, P[..., 1] - g0))
        a = np.abs(P[..., 0])
        top = 5.966 - 0.046 * np.clip(a / 0.088, 0, 1.6) ** 2                         # bovenrand: een boog, vlak onder de dekplaat
        rand = np.maximum(a - 0.150, np.where((P[..., 1] > g0 + 0.06) & (r > straal + 0.004), P[..., 2] - top, -1))
        return 0.6 * np.maximum(r - straal - dikte(a, hoek), rand)

    k.vorm((0, g0 - 0.13, h0 - 0.14), (0.16, g0 + 0.18, h0 + 0.14), rol, 0)
    for hoek, a, r in ((-9.5, 0.037, 0.120), (-39, 0.044, 0.122)):                 # geboorde gaatjes tussen de lobben
        w = math.radians(hoek)
        k.bol((a, g0 + r * math.cos(w), h0 + r * math.sin(w)), (0.0048, 0.0140, 0.0062), 0.001, weg=True, draai=hoek)
