"""F6. Sierankers: gesmede muurankers op de lisenen, op de plaats van de balklagen.

Twee vormen. Aan het plein en op de eindgevels een staaf met een blad bovenaan, twee hangende krullen, twee grote voluten, een
hart waarvan de benen elkaar kruisen en een blad onderaan (959-3205, 959-3207; F65726). Aan het perron een lier: twee voluten die
onderaan in haken uitlopen, met spaken in het midden, een staaf met een ring aan de voet en een punt die naar voren omkrult
(959-3206; F65728 en F45949).

Alles is plat smeedwerk: een strook die een lijn volgt. De webversie krijgt alleen de voorkant. De lijnen staan in meters, met de
onderkant op 0 en de as op u = 0, voor een anker van de hoogte in GEMETEN; de maten staan in gebouw.toml bij [sieranker].
"""
import math

from .penanten import fijn

IJZER = "gietijzer"         # dezelfde donkere verf als het andere ijzerwerk aan de gevel

# lijn = [(u, z, breedte)]; de rechterhelft, de linkerhelft is het spiegelbeeld
VOLUTE = [(0.0, 0.482, 0.030), (0.065, 0.473, 0.032), (0.13, 0.486, 0.034), (0.182, 0.535, 0.034), (0.198, 0.615, 0.034), (0.180, 0.70, 0.034),
          (0.135, 0.754, 0.032), (0.084, 0.752, 0.030), (0.052, 0.712, 0.028), (0.060, 0.665, 0.026), (0.095, 0.650, 0.024), (0.114, 0.682, 0.024), (0.096, 0.702, 0.026)]
KRUL = [(0.0, 0.888, 0.022), (0.045, 0.930, 0.024), (0.090, 0.934, 0.024), (0.110, 0.904, 0.022), (0.095, 0.878, 0.020), (0.074, 0.892, 0.022)]
HART = [(0.0, 0.385, 0.018), (0.024, 0.424, 0.022), (0.056, 0.426, 0.024), (0.074, 0.385, 0.024), (0.062, 0.330, 0.024), (0.026, 0.278, 0.022),
        (-0.022, 0.225, 0.022), (-0.058, 0.176, 0.026)]
LIER = [(0.142, 0.262, 0.050), (0.172, 0.292, 0.044), (0.160, 0.340, 0.040), (0.118, 0.372, 0.038), (0.104, 0.420, 0.038), (0.128, 0.480, 0.040), (0.166, 0.550, 0.044),
        (0.182, 0.650, 0.044), (0.183, 0.770, 0.044), (0.160, 0.860, 0.042), (0.108, 0.902, 0.038), (0.060, 0.872, 0.034), (0.050, 0.815, 0.032), (0.085, 0.782, 0.030), (0.108, 0.815, 0.030)]
# de krullen tussen de spaken: op de foto's is het hart van de lier bijna dicht, de tekening laat ze weg. Vorm C.
BINNEN = [[(0.0, 0.670, 0.030), (0.046, 0.742, 0.032), (0.106, 0.742, 0.034), (0.140, 0.692, 0.032), (0.116, 0.650, 0.030), (0.088, 0.676, 0.030)],
          [(0.0, 0.452, 0.028), (0.044, 0.436, 0.032), (0.098, 0.458, 0.034), (0.124, 0.520, 0.032), (0.098, 0.568, 0.030), (0.070, 0.540, 0.030)]]
# in de webversie eindigen de krullen in één breed stuk in plaats van in een oog
VOLUTE_WEB = VOLUTE[:8] + [(0.058, 0.702, 0.046), (0.098, 0.658, 0.050)]
LIER_WEB = LIER[1:5] + LIER[6:11] + [(0.066, 0.835, 0.070), (0.092, 0.775, 0.080)]
SPAKEN = [((-0.165, 0.735), (0.150, 0.490)), ((-0.150, 0.490), (0.165, 0.735)), ((-0.180, 0.612), (0.180, 0.612))]
GEMETEN = {"plein": (1.12, 0.43), "perron": (1.16, 0.41)}       # hoogte en breedte waarop de lijnen hierboven getekend zijn


def _vloeiend(lijn, n):
    """Extra punten op een vloeiende kromme door de gegeven punten."""
    if n < 2:
        return lijn
    p = [lijn[0], *lijn, lijn[-1]]
    uit = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for k in range(n):
            t = k / n
            uit.append(tuple(0.5 * (2 * q1 + (q2 - q0) * t + (2 * q0 - 5 * q1 + 4 * q2 - q3) * t * t + (3 * q1 - q0 - 3 * q2 + q3) * t ** 3)
                             for q0, q1, q2, q3 in zip(a, b, c, d)))
    return uit + [lijn[-1]]


class _Smid:
    """Zet stroken in het vlak van een anker: u en z in meters vanaf de as en de onderkant."""

    def __init__(self, B, st, u, z, vorm, m):
        self.B, self.st, self.u, self.rijk = B, st, u, fijn(B)
        h, b = GEMETEN[vorm]
        self.fz, self.fu = m["hoogte_m"] / h, m["breedte_m"] / b
        self.z0, self.d0, self.dik = z - m["hoogte_m"] / 2, m["afstand_m"], m["dik_m"]

    def p(self, u, z, d):
        return self.st.p(self.u + u * self.fu, self.z0 + z * self.fz, self.d0 + d)

    def strook(self, lijn, op=0.0, n=1, s=1):
        """lijn = [(u, z, breedte)]; op = zo ver ligt de voorkant voor die van de andere stroken; s = -1 spiegelt."""
        pts = [(s * u, z, b) for u, z, b in _vloeiend(lijn, n if self.rijk else 1)]
        rand = []
        for i, (u, z, b) in enumerate(pts):
            (u0, z0, _), (u1, z1, _) = pts[max(i - 1, 0)], pts[min(i + 1, len(pts) - 1)]
            g = math.hypot(u1 - u0, z1 - z0)
            nu, nz = -(z1 - z0) / g * b / 2, (u1 - u0) / g * b / 2
            rand.append(((u - nu, z - nz), (u + nu, z + nz)))       # rechts en links van de looprichting
        voor = self.dik + op
        for (r0, l0), (r1, l1) in zip(rand, rand[1:]):
            self.B.vlak(IJZER, [self.p(*q, voor) for q in (r0, r1, l1, l0)])
            if self.rijk:
                self.B.vlak(IJZER, [self.p(*r0, 0), self.p(*r1, 0), self.p(*r1, voor), self.p(*r0, voor)])
                self.B.vlak(IJZER, [self.p(*l1, 0), self.p(*l0, 0), self.p(*l0, voor), self.p(*l1, voor)])
        if self.rijk:
            for (r, l), eind in ((rand[-1], 1), (rand[0], -1)):
                w = [self.p(*r, 0), self.p(*l, 0), self.p(*l, voor), self.p(*r, voor)]
                self.B.vlak(IJZER, w if eind > 0 else w[::-1])

    def paar(self, lijn, op=0.0, n=1):
        for s in (-1, 1):       # het spiegelbeeld ligt een fractie verder naar voren: waar ze kruisen vallen ze niet samen
            self.strook(lijn, op + 0.002 * (s > 0), n, s)

    def knop(self, u, z, r, op, seg=8):
        """Een platte knop: het dikke eind van een krul, of een nagel."""
        ring = [(u + r * math.cos(2 * math.pi * k / seg), z + r * math.sin(2 * math.pi * k / seg)) for k in range(seg)]
        voor = self.dik + op
        self.B.vlak(IJZER, [self.p(*q, voor) for q in ring])
        for a, b in zip(ring, ring[1:] + ring[:1]):
            self.B.vlak(IJZER, [self.p(*a, 0), self.p(*b, 0), self.p(*b, voor), self.p(*a, voor)])


def krulanker(B, st, u, z, m):
    """Anker aan het plein en op de eindgevels. st ligt in het vlak van de liseen, z is het midden van het anker."""
    if B.detail < 2:
        return
    s = _Smid(B, st, u, z, "plein", m)
    s.paar(VOLUTE if s.rijk else VOLUTE_WEB, 0.0, 3)
    s.paar(KRUL if s.rijk else KRUL[::2] + KRUL[-1:], 0.0, 3)
    s.paar(HART if s.rijk else HART[1:], 0.004, 3)
    s.strook([(0, 0.15, 0.030), (0, 0.99, 0.030)], 0.010)
    s.strook([(0, 0.0, 0.004), (0, 0.065, 0.052), (0, 0.13, 0.064), (0, 0.19, 0.026)], 0.007)
    s.strook([(0, 0.96, 0.026), (0, 1.015, 0.066), (0, 1.07, 0.040), (0, 1.12, 0.004)], 0.007)
    if s.rijk:
        for zb, half in ((0.455, 0.030), (0.80, 0.026)):        # klembanden om staaf en krullen
            s.strook([(-half, zb, 0.030), (half, zb, 0.030)], 0.016)
        for k in (-1, 1):
            s.knop(k * 0.092, 0.694, 0.024, 0.006)
            s.knop(k * 0.078, 0.897, 0.019, 0.006)
        s.knop(0, 0.71, 0.022, 0.020)


def lieranker(B, st, u, z, m):
    """Anker aan het perron."""
    if B.detail < 2:
        return
    s = _Smid(B, st, u, z, "perron", m)
    s.paar(LIER if s.rijk else LIER_WEB, 0.0, 3)
    for k, (a, b) in enumerate(SPAKEN):
        s.strook([(*a, 0.034), (*b, 0.034)], 0.004 + 0.003 * k)
    s.strook([(0, 0.13, 0.054), (0, 1.07, 0.054)], 0.012)
    n = 12 if s.rijk else 4
    ring = [(0.046 * math.sin(2 * math.pi * k / n), 0.095 + 0.052 * math.cos(2 * math.pi * k / n)) for k in range(n)]
    s.strook([(*q, 0.032) for q in ring + ring[:1]], 0.008)
    s.paar([(0.0, 0.048, 0.030), (0.045, 0.032, 0.034), (0.088, 0.008, 0.026)], 0.010, 2)
    if s.rijk:
        for k, lijn in enumerate(BINNEN):
            s.paar(lijn, 0.002 + 0.001 * k, 2)
        for k in (-1, 1):
            s.knop(k * 0.080, 0.822, 0.050, 0.006, 10)
            s.knop(k * 0.096, 0.690, 0.032, 0.0055)
            s.knop(k * 0.080, 0.528, 0.036, 0.0085)
            s.knop(k * 0.150, 0.272, 0.028, 0.006)
        s.knop(0, 0.612, 0.044, 0.018)
    # de punt: een blad dat naar voren omkrult
    baan = [(0.018, 1.06, 0.054), (0.028, 1.115, 0.074), (0.056, 1.150, 0.100), (0.092, 1.142, 0.100), (0.112, 1.082, 0.062)]
    baan = _vloeiend(baan, 3) if s.rijk else baan[::2]
    for (d0, z0, b0), (d1, z1, b1) in zip(baan, baan[1:]):
        w = [s.p(-b0 / 2, z0, d0), s.p(b0 / 2, z0, d0), s.p(b1 / 2, z1, d1), s.p(-b1 / 2, z1, d1)]
        B.vlak(IJZER, w)
        B.vlak(IJZER, [q + st.n * -0.004 for q in w[::-1]])


def rij(B, st, us, hoogten, vorm="plein"):
    """Een anker op elke plaats in us en op elke hoogte. st ligt in het vlak van de liseen."""
    for u in us:
        for z in hoogten:
            {"plein": krulanker, "perron": lieranker}[vorm](B, st, u, z, B.ankervorm[vorm])
