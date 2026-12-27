"""Bouwstenen voor ijzerwerk: platen, strippen, geveegde profielen en stangen in een eigen assenkruis.

Een Kader zet (a, b, c) om naar het model: a langs het onderdeel, b omhoog, c dwars erop. Tekeningmaten gaan er zo
rechtstreeks in. Vlakken wijzen altijd naar buiten, ook als het assenkruis gespiegeld is.
"""
import math

import bmesh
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


def vereenvoudigd(lijn, maat):
    """Dezelfde gebroken lijn zonder de punten die minder dan maat van de koorde liggen (Douglas-Peucker)."""
    (x0, y0), (x1, y1) = lijn[0], lijn[-1]
    d = math.hypot(x1 - x0, y1 - y0) or 1e-9
    ver = [abs((x - x0) * (y1 - y0) - (y - y0) * (x1 - x0)) / d for x, y in lijn[1:-1]]
    if not ver or max(ver) < maat:
        return [lijn[0], lijn[-1]]
    i = ver.index(max(ver)) + 1
    return vereenvoudigd(lijn[:i + 1], maat)[:-1] + vereenvoudigd(lijn[i:], maat)


def met_gat(omtrek, hart, r, n=8):
    """Omtrek met een rond gat erin, via een snede van 0,2 mm vanaf het dichtstbijzijnde hoekpunt."""
    i = min(range(len(omtrek)), key=lambda k: math.dist(omtrek[k], hart))
    p = omtrek[i]
    a0 = math.atan2(p[1] - hart[1], p[0] - hart[0])
    om = -1 if oppervlak(omtrek) > 0 else 1          # het gat loopt tegen de omtrek in
    e = 0.0001 / r
    ring = [a0 + om * (e + (2 * math.pi - 2 * e) * k / n) for k in range(n + 1)]
    q = omtrek[(i + 1) % len(omtrek)]
    d = math.dist(p, q)
    p2 = (p[0] + (q[0] - p[0]) / d * 0.0002, p[1] + (q[1] - p[1]) / d * 0.0002)
    return omtrek[:i + 1] + [(hart[0] + r * math.cos(a), hart[1] + r * math.sin(a)) for a in ring] + [p2] + omtrek[i + 1:]


def knip(om, lijnen):
    """Deel van een veelhoek waar voor elke (a, b, c) geldt: a x + b y <= c."""
    for a, b, c in lijnen:
        f = lambda p: a * p[0] + b * p[1] - c
        uit = []
        for p, q in zip(om, om[1:] + om[:1]):
            if f(p) <= 0:
                uit.append(p)
            if f(p) * f(q) < 0:
                t = f(p) / (f(p) - f(q))
                uit.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        om = uit
    return om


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

    def strip(self, p, q, breed, c0, c1, mat=None, koppen=False, verschuif=0.0, enkel=False):
        """Platte staaf van p naar q met breedte breed in het vlak (a, b). enkel: zonder dikte, voor het webmodel."""
        d = math.hypot(q[0] - p[0], q[1] - p[1])
        n = (-(q[1] - p[1]) / d, (q[0] - p[0]) / d)
        lo, hi = verschuif - breed / 2, verschuif + breed / 2
        om = [(p[0] + n[0] * lo, p[1] + n[1] * lo), (q[0] + n[0] * lo, q[1] + n[1] * lo),
              (q[0] + n[0] * hi, q[1] + n[1] * hi), (p[0] + n[0] * hi, p[1] + n[1] * hi)]
        if enkel:
            return self.vel(om, (c0 + c1) / 2, mat)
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

    def vel(self, omtrek, c=0.0, mat=None, keer=False):
        """Plaat zonder dikte, voor het webmodel: dat tekent elk vlak aan twee kanten. keer: de normaal naar -c."""
        if (oppervlak(omtrek) < 0) != keer:
            omtrek = omtrek[::-1]
        self.vlak([(a, b, c) for a, b in omtrek], mat)

    def band(self, lijn, profiel, mat=None):
        """Zoals veeg, met een open profiel zonder dikte (webmodel). Loopt het profiel naar +c, dan wijst de normaal naar +n."""
        ringen = [[(p[0] + n[0] * u, p[1] + n[1] * u, v) for u, v in profiel] for p, n in zip(lijn, _normalen(lijn, False))]
        for r0, r1 in zip(ringen, ringen[1:]):
            for i in range(len(profiel) - 1):
                self.vlak([r0[i], r0[i + 1], r1[i + 1], r1[i]], mat)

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


def beeld(B, mat, naam, maak, scherp=48):
    """Maakt een gebeeldhouwde vorm één keer; daarna komt hij met zet() overal waar hij hoort. scherp: vanaf deze hoek (graden) blijft een
    rand scherp."""
    if naam in B.vormen:
        return
    hier = B.v
    P, V = maak()
    B.vorm(naam)
    for q in V:
        B.vlak(mat, [P[i] for i in q])
    B.v = hier
    B.na_objecten.append(lambda objs: _glad(objs, naam, scherp))


def _glad(objs, naam, scherp):
    """Last de vlakken van een vorm aan elkaar en tekent hem vloeiend, behalve over de scherpe randen."""
    for me in {ob.data for ob in objs.values() if ob.data.name.split(".")[0] == naam}:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.00005)
        bm.to_mesh(me)
        bm.free()
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(scherp))


def zet(B, naam, vorm, matrix=None):
    """Zet een vorm neer. In het webmodel (B.web) gaan de vlakken in het bouwdeel zelf: dat bakt per object."""
    matrix = matrix or Matrix()
    if getattr(B, "web", False):
        deel = B.delen.setdefault(naam.split(".")[0], [])
        deel.extend((mat, [matrix @ p for p in pts]) for mat, pts in B.vormen[vorm])
    else:
        B.plaats(naam, vorm, matrix)
