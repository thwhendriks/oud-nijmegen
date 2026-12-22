"""Bouwstenen voor ijzerwerk: platen, strippen, geveegde profielen en stangen in een eigen assenkruis.

Een Kader zet (a, b, c) om naar het model: a langs het onderdeel, b omhoog, c dwars erop. Tekeningmaten gaan er zo
rechtstreeks in. Vlakken wijzen altijd naar buiten, ook als het assenkruis gespiegeld is.
"""
import math

from mathutils import Matrix, Vector


def oppervlak(pts):
    return sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(pts, pts[1:] + pts[:1])) / 2


def _normalen(lijn, dicht=False):
    """Linkernormaal per punt, in de knik verlengd zodat de breedte gelijk blijft."""
    n = len(lijn)
    uit = []
    for i, p in enumerate(lijn):
        voor = lijn[i - 1] if i or dicht else None
        na = lijn[(i + 1) % n] if i < n - 1 or dicht else None
        t = []
        for a, b in ((voor, p), (p, na)):
            if a is not None and b is not None:
                d = math.hypot(b[0] - a[0], b[1] - a[1])
                t.append((-(b[1] - a[1]) / d, (b[0] - a[0]) / d))
        s = (sum(q[0] for q in t), sum(q[1] for q in t))
        lengte = math.hypot(*s)
        e = (s[0] / lengte, s[1] / lengte)
        f = 1 / max(0.3, e[0] * t[0][0] + e[1] * t[0][1])
        uit.append((e[0] * f, e[1] * f))
    return uit


def strook(lijn, dik):
    """Omtrek van een plaat met dikte dik rond een gebroken lijn: voor goten en gezette platen."""
    ns = _normalen(lijn)
    h = dik / 2
    return ([(p[0] + n[0] * h, p[1] + n[1] * h) for p, n in zip(lijn, ns)]
            + [(p[0] - n[0] * h, p[1] - n[1] * h) for p, n in zip(lijn, ns)][::-1])


def rondje(m, r, n):
    return [(m[0] + r * math.cos(2 * math.pi * (k + 0.5) / n), m[1] + r * math.sin(2 * math.pi * (k + 0.5) / n)) for k in range(n)]


def t_profiel(breed, dik, lijf, lijf_dik):
    """T van twee hoekstalen: (n, c) met n = 0 aan de buitenkant van de flens. De flens loopt naar de rand toe dun uit:
    dat scheelt een kwart van de driehoeken en is bij 6 mm dik niet te zien."""
    b, w = breed / 2, lijf_dik / 2
    return [(0, -b), (0, b), (dik, w), (lijf, w), (lijf, -w), (dik, -w)]


class Kader:
    def __init__(self, B, o, a, b, c, mat="gietijzer"):
        self.B, self.mat = B, mat
        self.o, self.a, self.b, self.c = Vector(o), Vector(a), Vector(b), Vector(c)
        self.spiegel = self.a.cross(self.b).dot(self.c) < 0

    def p(self, a, b, c=0.0):
        return self.o + self.a * a + self.b * b + self.c * c

    def gedraaid(self, a, b=0.0):
        """Kader in de doorsnede: a wordt de dwarsrichting, c loopt langs het onderdeel; oorsprong op (a, b)."""
        return Kader(self.B, self.p(a, b), self.c, self.b, self.a, self.mat)

    def vlak(self, pts, mat=None):
        q = [self.p(*t) for t in pts]
        self.B.vlak(mat or self.mat, q[::-1] if self.spiegel else q)

    def plaat(self, omtrek, c0, c1, mat=None, rand=True, voor=True, achter=True):
        """Plaat met een willekeurige omtrek in (a, b), van c0 tot c1. rand: True, False of een functie (p, q) -> bool."""
        if oppervlak(omtrek) < 0:
            omtrek = omtrek[::-1]
        if voor:
            self.vlak([(a, b, c1) for a, b in omtrek], mat)
        if achter:
            self.vlak([(a, b, c0) for a, b in omtrek[::-1]], mat)
        if rand is False:
            return
        for p, q in zip(omtrek, omtrek[1:] + omtrek[:1]):
            if rand is True or rand(p, q):
                self.vlak([(*p, c0), (*q, c0), (*q, c1), (*p, c1)], mat)

    def doos(self, a0, a1, b0, b1, c0, c1, mat=None, dicht=True):
        """Rechte doos; dicht=False laat de onder- en bovenkant weg (die liggen tegen een flens)."""
        a0, a1 = sorted((a0, a1))
        rand = True if dicht else (lambda p, q: abs(p[1] - q[1]) > 1e-9)
        self.plaat([(a0, b0), (a1, b0), (a1, b1), (a0, b1)], min(c0, c1), max(c0, c1), mat, rand)

    def strip(self, p, q, breed, c0, c1, mat=None, koppen=False, verschuif=0.0):
        """Platte staaf van p naar q met breedte breed in het vlak (a, b)."""
        d = math.hypot(q[0] - p[0], q[1] - p[1])
        n = (-(q[1] - p[1]) / d, (q[0] - p[0]) / d)
        lo, hi = verschuif - breed / 2, verschuif + breed / 2
        om = [(p[0] + n[0] * lo, p[1] + n[1] * lo), (q[0] + n[0] * lo, q[1] + n[1] * lo),
              (q[0] + n[0] * hi, q[1] + n[1] * hi), (p[0] + n[0] * hi, p[1] + n[1] * hi)]
        lang = {(0, 1), (2, 3)}
        rand = True if koppen else (lambda r, s: (om.index(r), om.index(s)) in lang)
        self.plaat(om, min(c0, c1), max(c0, c1), mat, rand)

    def hoekstaal(self, p, q, been, dik, c0, kant):
        """Hoekstaal van p naar q: één been plat op c0, het andere langs de bovenrand en van het vlak af (kant = ±1).
        De benen lopen naar de rand toe dun uit, net als bij t_profiel."""
        d = math.hypot(q[0] - p[0], q[1] - p[1])
        n = (-(q[1] - p[1]) / d, (q[0] - p[0]) / d)
        h = been / 2
        pr = [(h, 0), (-h, 0), (h - dik, dik), (h, been)]
        if (oppervlak(pr) > 0) == (kant > 0):
            pr = pr[::-1]
        ringen = [[(r[0] + n[0] * u, r[1] + n[1] * u, c0 + kant * w) for u, w in pr] for r in (p, q)]
        for i in range(4):
            j = (i + 1) % 4
            self.vlak([ringen[0][i], ringen[1][i], ringen[1][j], ringen[0][j]])

    def veeg(self, lijn, profiel, mat=None, dicht=False, kop0=False, kop1=False):
        """Profiel (n, c) langs een lijn (a, b); n wijst links van de looprichting."""
        if oppervlak(profiel) < 0:
            profiel = profiel[::-1]
        ns = _normalen(lijn, dicht)
        ringen = [[(p[0] + n[0] * u, p[1] + n[1] * u, v) for u, v in profiel] for p, n in zip(lijn, ns)]
        paren = list(zip(ringen, ringen[1:])) + ([(ringen[-1], ringen[0])] if dicht else [])
        m = len(profiel)
        for r0, r1 in paren:
            for i in range(m):
                j = (i + 1) % m
                self.vlak([r0[i], r0[j], r1[j], r1[i]], mat)
        if kop0:
            self.vlak(ringen[0][::-1], mat)
        if kop1:
            self.vlak(ringen[-1], mat)

    def stang(self, p, q, r, n=6, koppen=False, mat=None):
        """Ronde of zeskante stang tussen twee punten (a, b[, c])."""
        P, Q = self.p(*p), self.p(*q)
        self.B.staaf(mat or self.mat, P, Q, r, n)
        if koppen:
            as_ = (Q - P).normalized()
            h = Vector((0, 0, 1)) if abs(as_.z) < 0.9 else Vector((1, 0, 0))
            e1 = as_.cross(h).normalized()
            e2 = as_.cross(e1)
            for m, keer in ((P, True), (Q, False)):
                ring = [m + (e1 * math.cos(2 * math.pi * k / n) + e2 * math.sin(2 * math.pi * k / n)) * r for k in range(n)]
                self.B.vlak(mat or self.mat, ring[::-1] if keer else ring)


def zet(B, naam, vorm, matrix=None):
    """Zet een vorm neer. In het webmodel (B.web) gaan de vlakken in het bouwdeel zelf: dat bakt per object."""
    matrix = matrix or Matrix()
    if getattr(B, "web", False):
        deel = B.delen.setdefault(naam.split(".")[0], [])
        deel.extend((mat, [matrix @ p for p in pts]) for mat, pts in B.vormen[vorm])
    else:
        B.plaats(naam, vorm, matrix)
