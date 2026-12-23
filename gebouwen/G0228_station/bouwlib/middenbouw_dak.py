"""Het dak van de middenbouw: twee kappen met een zakgoot ertussen, dwarsdak, dakkapellen, kam en makelaars.

Naar het kapplan (959-3204), doorsnede GH (959-3209), de voorgevel (959-3205) en de perrongevel (959-3206).
De luchtfoto HUA 809779 en F33189 laten dezelfde vorm zien.

De voorkap en de achterkap lopen evenwijdig aan de gevel. Ertussen ligt een zinken bak. Die loopt vanaf het
dwarsdak vlak, daalt dan achter het zijschild en watert door een opening bij de dakvoet af op de goot.
Het dwarsdak van het risaliet kruist beide kappen van topgevel tot topgevel.

Hoogten heten hier h en gelden boven de goot van de middenbouw, zoals op de tekening gemeten.
De maten staan in gebouw.toml. Wat hier als getal staat is profilering (dikte van stijlen, krullen, loodstroken).
"""
import math
from mathutils import Vector

from .geo import Stelsel, Z, boogpunten, gevel
from .penanten import STEEN, fijn
from .topgevel import afdek, schijf

HOUT = "luifelrand"      # de licht geverfde vensterstijlen van de dakkapellen (GN8177, HUA 809779)
IJZER = "gietijzer"
NOK = "gietijzer"        # nokstrook, kam en makelaars zijn op GN8177 samen het donkerste deel van het dak
LICHT = 0.03             # zink en lood liggen net boven de leien


def _tussen(rijen, k, h):
    """Waarde uit kolom k op hoogte h, recht tussen de rijen."""
    for a, b in zip(rijen, rijen[1:]):
        if h <= b[0] + 1e-9:
            return a[k] + (b[k] - a[k]) * (h - a[0]) / (b[0] - a[0])
    return rijen[-1][k]


def _normaal(a, b, c, omhoog=True):
    n = (Vector(b) - Vector(a)).cross(Vector(c) - Vector(a)).normalized()
    return -n if omhoog and n.z < 0 else n


class Dak:
    """De dakvlakken als functie van de hoogte h boven de goot."""

    def __init__(self, m, r):
        if m.get("dak_zoals_gebouwd"):
            m = m | {k: m[k] | v if isinstance(v, dict) else v for k, v in m["dak_gebouwd"].items()}
        self.m, self.r = m, r
        self.g, self.n = m["hoogte_goot_m"], m["hoogte_nok_m"] - m["hoogte_goot_m"]
        self.dp = m["diepte_m"]
        self.xm = (r["x_links_m"] + r["x_rechts_m"]) / 2
        self.half = (m["x_rechts_m"] - m["x_links_m"]) / 2
        self.nok = m["kapnok_y_m"]
        self.xnok = m["kapnok_x_m"]
        voet = m["dakvoet_m"]
        self.voor_ = [(h, v) for h, v, _ in voet] + [(self.n, self.nok[0])]
        self.achter_ = [(h, v) for h, v, _ in voet] + [(self.n, self.dp - self.nok[1])]
        self.zij_ = [(h, z) for h, _, z in voet] + [(self.n, self.half - self.xnok)]
        self.binnen = [math.tan(math.radians(a)) for a in m["binnenschild_graden"]]
        self.bak = m["zakgoot_m"]
        # dwarsdak: hoogte boven de goot van de middenbouw, halve breedte
        self.zw = r["dwarsdak_goot_m"] - self.g
        xk, zk = r["dwarsdak_knik_m"]
        self.dwars_ = [(self.zw, r["dwarsdak_half_m"]), (zk - self.g, xk), (r["hoogte_dwarsnok_m"] - self.g, 0.0)]
        self.wand = (r["x_rechts_m"] - r["x_links_m"]) / 2

    # -- y en x op hoogte h
    def voor(self, h):
        return _tussen(self.voor_, 1, h)

    def achter(self, h):
        return self.dp - _tussen(self.achter_, 1, h)

    def x(self, h):
        """Afstand van de as tot het zijschild."""
        return self.half - _tussen(self.zij_, 1, h)

    def in_voor(self, h):
        """Binnenschild van de voorkap."""
        return self.nok[0] + (self.n - h) / self.binnen[0]

    def in_achter(self, h):
        return self.nok[1] - (self.n - h) / self.binnen[1]

    def dwars(self, h, onder=False):
        """Halve breedte van het dwarsdak. Onder zijn goot staat de zijwand van het risaliet."""
        if h < self.zw - 1e-6 or (onder and h < self.zw + 1e-6):
            return self.wand
        return _tussen(self.dwars_, 1, h)

    def h_bak(self, x):
        """Hoogte van de zakgoot op afstand x van de as."""
        return _tussen(self.bak, 1, x)

    # -- hoogte op een plek: voor de pasproef van het interieur
    def steil(self):
        """Voor- en achterschild boven de dakvoet als (hoogte op het gevelvlak, helling): het strengste vlak."""
        uit = []
        for rijen in (self.voor_, self.achter_):
            (h0, d0), (h1, d1) = rijen[-2:]
            t = (h1 - h0) / (d1 - d0)
            uit.append((self.g + h0 - d0 * t, t))
        return uit

    def hoogte(self, x, y):
        """Hoogte van het hoofddak boven (x, y), zonder dwarsdak."""
        def h_van(rijen, d):
            if d <= rijen[0][1]:
                return 0.0
            return _tussen([(b, a) for a, b in rijen], 1, d) if d < rijen[-1][1] else self.n
        a = abs(x - self.xm)
        h = min(h_van(self.zij_, self.half - a), h_van(self.voor_, y), h_van(self.achter_, self.dp - y))
        if self.nok[0] < y < self.nok[1]:
            v = max(self.n - (y - self.nok[0]) * self.binnen[0], self.n - (self.nok[1] - y) * self.binnen[1])
            h = min(h, max(v, self.h_bak(a)))
        return self.g + h

    def p(self, s, a, y, h):
        """Punt op afstand a van de as aan kant s (-1 links, 1 rechts)."""
        return Vector((self.xm + s * a, y, self.g + h))


def _dakvlak(B, mat, pts, buiten=None):
    """Vlak met de normaal omhoog, of naar buiten als het rechtop staat."""
    n = Vector((0, 0, 0))
    for a, b in zip(pts, pts[1:] + pts[:1]):
        n += a.cross(b)
    B.vlak(mat, pts if n.dot(buiten or Z) > 0 else pts[::-1])


def _strook(B, mat, p, q, n, t, b, op=LICHT):
    """Strook zink of lood op een dakvlak: van de lijn p-q over breedte b in richting t."""
    a = [p + n * op, q + n * op, q + n * op + t * b, p + n * op + t * b]
    B.vlak(mat, a if (a[1] - a[0]).cross(a[2] - a[1]).dot(n) > 0 else a[::-1])


def _kil(B, p, q, n1, n2, b=0.1, mat="zink"):
    """Zinken kilgoot op de lijn waar twee dakvlakken in een holle hoek samenkomen."""
    r = (q - p).normalized()
    for n, m in ((n1, n2), (n2, n1)):
        t = n.cross(r).normalized()
        _strook(B, mat, p, q, n, t if t.dot(m) > 0 else -t, b)


def _draai(B, mat, x, y, z, rijen, seg, a0=0.0):
    """Omwentelingsvorm: rijen van (straal, hoogte)."""
    for (r0, h0), (r1, h1) in zip(rijen, rijen[1:]):
        if r0 < 1e-6:
            continue
        B.ring(mat, x, y, r0, z + h0, r1, z + h1, seg, a0, a0 + 2 * math.pi)


def _krul(B, o, e, maat, r=0.014, plat=False):
    """Smeedijzeren krul in het vlak van e en Z. o ligt op de schacht, maat is de hoogte van de krul."""
    pad = ((0.0, 0.0), (0.18, 0.2), (0.42, 0.55), (0.46, 0.82), (0.3, 1.0), (0.12, 0.88), (0.2, 0.7))
    if plat:
        pad = pad[::2]
    pts = [o + e * (a * maat) + Z * (h * maat) for a, h in pad]
    for a, b in zip(pts, pts[1:]):
        B.staaf(IJZER, a, b, r, seg=3)


# ---------------------------------------------------------------- kappen en zakgoot

def kappen(B, dak):
    """Voor- en achterkap, zijschilden, binnenschilden en de zinken bak ertussen."""
    m, n = dak.m, dak.n
    voet = [rij[0] for rij in m["dakvoet_m"]]
    rand = m["zakgoot_rand_m"]
    breuk = [h for h, _ in dak.dwars_[:-1]]
    hart, (ha, ba), (hb, bb) = (m["zakgoot_afvoer"][k] for k in ("hart_y_m", "onder_m", "boven_m"))
    for s in (-1, 1):
        for buiten, binnen, kant in ((dak.voor, dak.in_voor, 1), (dak.achter, dak.in_achter, -1)):
            # het lange schild, tegen het dwarsdak aan
            for h0, h1 in zip(voet, voet[1:] + [n]):
                hs = [h0] + [h for h in breuk if h0 + 1e-6 < h < h1 - 1e-6] + [h1]
                pts = [dak.p(s, dak.x(h0), buiten(h0), h0)]
                pts += [dak.p(s, dak.dwars(h, onder=(h == h1)), buiten(h), h) for h in hs]
                pts.append(dak.p(s, dak.x(h1), buiten(h1), h1))
                _dakvlak(B, "lei", pts)
            # het binnenschild tot op de bak
            xs = sorted({dak.xnok} | {x for x, _ in dak.bak if x > dak.dwars(dak.bak[0][1])} | {dak.x(h) for h in voet if h > ha})
            xs = [x for x in xs if x <= dak.bak[-1][0]]
            def top(x):
                return n if x <= dak.xnok + 1e-6 else _tussen(sorted((dak.x(h), h) for h in voet + [n]), 1, x)
            x0 = xs[0]
            h0 = dak.h_bak(x0)
            pts = [dak.p(s, x0, binnen(h0), h0), dak.p(s, dak.dwars(h0), binnen(h0), h0),
                   dak.p(s, dak.dwars(n), binnen(n), n), dak.p(s, x0, binnen(n), n)]
            _dakvlak(B, "lei", pts)
            for x0, x1 in zip(xs, xs[1:]):
                a, b, c, d = dak.h_bak(x0), dak.h_bak(x1), top(x1), top(x0)
                pts = [dak.p(s, x, binnen(h), h) for x, h in ((x1, b), (x0, a), (x0, d), (x1, c))]
                _dakvlak(B, "lei", pts)
            # het zijschild boven de rand van de zakgoot
            pts = [dak.p(s, dak.x(rand), buiten(rand), rand), dak.p(s, dak.x(rand), binnen(rand), rand), dak.p(s, dak.xnok, buiten(n), n)]
            _dakvlak(B, "lei", pts)
        # het zijschild onder de rand, met de afvoer bij de dakvoet
        hs = voet + [rand]
        for h0, h1 in zip(hs, hs[1:]):
            x0, x1 = dak.x(h0), dak.x(h1)
            stukken = [((dak.achter(h0), dak.voor(h0)), (dak.achter(h1), dak.voor(h1)))]
            if ha - 1e-6 <= h0 and h1 <= hb + 1e-6:
                stukken = [((dak.achter(h0), hart + ba / 2), (dak.achter(h1), hart + bb / 2)),
                           ((hart - ba / 2, dak.voor(h0)), (hart - bb / 2, dak.voor(h1)))]
            for (ya, yb), (yc, yd) in stukken:
                _dakvlak(B, "lei", [dak.p(s, x0, ya, h0), dak.p(s, x0, yb, h0), dak.p(s, x1, yd, h1), dak.p(s, x1, yc, h1)])
        # de bodem van de bak
        bak = [(dak.dwars(dak.bak[0][1]), dak.bak[0][1])] + [tuple(q) for q in dak.bak if q[0] > dak.dwars(dak.bak[0][1])]
        for (x0, h0), (x1, h1) in zip(bak, bak[1:]):
            _dakvlak(B, "zink", [dak.p(s, x1, dak.in_voor(h1), h1), dak.p(s, x0, dak.in_voor(h0), h0),
                                  dak.p(s, x0, dak.in_achter(h0), h0), dak.p(s, x1, dak.in_achter(h1), h1)])
        if B.detail >= 1:
            _zinkwerk(B, dak, s, bak)
    # de bodem van de goot tussen de kroonlijst en de dakvoet
    v = voet[0]
    for y0, y1 in ((0, dak.voor(v)), (dak.achter(v), dak.dp)):
        for s in (-1, 1):
            _dakvlak(B, "zink", [dak.p(s, dak.half, y0, -.01), dak.p(s, dak.wand, y0, -.01), dak.p(s, dak.wand, y1, -.01), dak.p(s, dak.half, y1, -.01)])


def _zinkwerk(B, dak, s, bak):
    """Kilgoten, de randen van de zakgoot en van de afvoer, en de roeven op de bak."""
    m, n, p = dak.m, dak.n, dak.p
    rand = m["zakgoot_rand_m"]
    voet = [rij[0] for rij in m["dakvoet_m"]]
    nd = [_normaal(p(s, dak.dwars(a), 0, a), p(s, dak.dwars(a), 1, a), p(s, dak.dwars(b), 0, b))
          for a, b in ((dak.dwars_[0][0], dak.dwars_[1][0]), (dak.dwars_[1][0], n))]
    for buiten, binnen in ((dak.voor, dak.in_voor), (dak.achter, dak.in_achter)):
        # kil tussen de kap en het dwarsdak, buiten en binnen
        hs = sorted({dak.zw, dak.dwars_[1][0], n} | {h for h in voet if h > dak.zw})
        for a, b in zip(hs, hs[1:]):
            nk = _normaal(p(s, 9, buiten(a), a), p(s, 8, buiten(a), a), p(s, 9, buiten(b), b))
            _kil(B, p(s, dak.dwars(a), buiten(a), a), p(s, dak.dwars(b), buiten(b), b), nk, nd[0 if b <= dak.dwars_[1][0] + 1e-6 else 1])
        hz = dak.bak[0][1]
        ni = _normaal(p(s, 9, binnen(hz), hz), p(s, 8, binnen(hz), hz), p(s, 9, binnen(n), n))
        _kil(B, p(s, dak.dwars(hz), binnen(hz), hz), p(s, dak.dwars(n), binnen(n), n), ni, nd[1])
        # opstand van de bak tegen het binnenschild
        for (x0, h0), (x1, h1) in zip(bak, bak[1:]):
            a, b = p(s, x0, binnen(h0), h0), p(s, x1, binnen(h1), h1)
            t = ni.cross((b - a).normalized())
            _strook(B, "zink", a, b, ni, t if t.z > 0 else -t, 0.12)
    hz = dak.bak[0][1]
    a, b = p(s, dak.dwars(hz), dak.in_voor(hz), hz), p(s, dak.dwars(hz), dak.in_achter(hz), hz)
    _strook(B, "zink", a, b, nd[1], Vector((-s * nd[1].z, 0, abs(nd[1].x))), 0.15)
    # de brede zinken rand boven op het zijschild (op HUA 809779 en F33189 de lichtste lijn van het dak)
    hs = voet + [rand]
    nz = _normaal(p(s, dak.x(hs[-2]), 0, hs[-2]), p(s, dak.x(hs[-2]), 1, hs[-2]), p(s, dak.x(rand), 0, rand))
    a, b = p(s, dak.x(rand), dak.in_voor(rand), rand), p(s, dak.x(rand), dak.in_achter(rand), rand)
    neer = Vector((s * nz.z, 0, -abs(nz.x)))
    _strook(B, "zink", a, b, nz, neer, 0.16, 0.04)
    B.vlak("zink", [a + nz * 0.04, b + nz * 0.04, b - Vector((s * 0.14, 0, 0)), a - Vector((s * 0.14, 0, 0))][::-s])
    B.vlak("zink", [a - Vector((s * 0.14, 0, 0)), b - Vector((s * 0.14, 0, 0)), b - Vector((s * 0.1, 0, 0.5)), a - Vector((s * 0.1, 0, 0.5))][::-s])
    # de afvoer: zink langs de bovenkant en de schuine zijden
    f = m["zakgoot_afvoer"]
    (ha, ba), (hb, bb), y = f["onder_m"], f["boven_m"], f["hart_y_m"]
    nv = _normaal(p(s, dak.x(ha), 0, ha), p(s, dak.x(ha), 1, ha), p(s, dak.x(hb), 0, hb))
    op = Vector((-s * nv.z, 0, abs(nv.x)))
    _strook(B, "zink", p(s, dak.x(hb), y - bb / 2 - 0.08, hb), p(s, dak.x(hb), y + bb / 2 + 0.08, hb), nv, op, 0.1, 0.04)
    for k in (-1, 1):
        _strook(B, "zink", p(s, dak.x(ha), y + k * ba / 2, ha), p(s, dak.x(hb), y + k * bb / 2, hb), nv, Vector((0, k, 0)), 0.08, 0.04)
    if B.detail < 2:
        return
    for q in m["zakgoot_roef_y_m"]:
        for (x0, h0), (x1, h1) in zip(bak, bak[1:]):
            q0, q1 = ([min(dak.in_achter(h) - 0.05, max(dak.in_voor(h) + 0.05, q)) for h in (h0, h1)])
            a, b, w = p(s, x0, q0, h0), p(s, x1, q1, h1), Vector((0, 0.025, 0))
            for u, v in ((a - w, b - w), (a + w, b + w)):
                B.vlak("zink", [u, v, v + Z * 0.06, u + Z * 0.06])
            B.vlak("zink", [a - w + Z * 0.06, b - w + Z * 0.06, b + w + Z * 0.06, a + w + Z * 0.06][::s])


def dwarsdak(B, dak, yv, ya, ug):
    """Het dak van topgevel tot topgevel, met de stukken zijwand boven de goot. Alles tot aan de kappen."""
    n, voet = dak.n, [rij[0] for rij in dak.m["dakvoet_m"]]
    (h0, _), (h1, _), (h2, _) = dak.dwars_
    hz = dak.bak[0][1]

    def boog(f, a, b):
        return [(f(h), h) for h in [a] + [h for h in voet if a + 1e-6 < h < b - 1e-6] + [b]]
    for s in (-1, 1):
        def vlak(mat, yh, x=None):
            _dakvlak(B, mat, [dak.p(s, dak.dwars(h) if x is None else x, y, h) for y, h in yh], x and Vector((s, 0, 0)))
        # flauwe voet
        vlak("lei", [(yv, h0)] + boog(dak.voor, h0, h1) + [(yv, h1)])
        vlak("lei", [(ya, h0)] + boog(dak.achter, h0, h1) + [(ya, h1)])
        # steil, tot de hoogte van de noklijn van de kappen
        vlak("lei", [(yv, n), (dak.nok[0], n), (dak.voor(h1), h1), (yv, h1)])
        vlak("lei", [(dak.nok[1], n), (ya, n), (ya, h1), (dak.achter(h1), h1)])
        vlak("lei", [(dak.nok[0], n), (dak.nok[1], n), (dak.in_achter(hz), hz), (dak.in_voor(hz), hz)])
        # erboven vrij van voor tot achter
        vlak("lei", [(yv, h2), (ya, h2), (ya, n), (yv, n)])
        # zijwand tussen de goot van de middenbouw en die van het dwarsdak
        h = _tussen([(d, q) for q, d in dak.voor_], 1, ug)
        vlak("baksteen", boog(dak.voor, h, h0) + [(ug, h0)], dak.wand)
        vlak("baksteen", [(ya, 0)] + boog(dak.achter, 0, h0) + [(ya, h0)], dak.wand)


# ---------------------------------------------------------------- kam en makelaars

def nokstrook(B, p, q, n1, n2, b=0.27):
    """Loden nok over de bovenste leien, met de opstaande rand waar de kam op staat."""
    if B.detail < 1:
        return
    r = (q - p).normalized()
    top = Z * 0.06
    for nn, mm in ((n1, n2), (n2, n1)):
        t = nn.cross(r).normalized()
        t = -t if t.z > 0 else t
        a = [p + top, q + top, q + nn * LICHT + t * b, p + nn * LICHT + t * b]
        B.vlak(NOK, a if (a[1] - a[0]).cross(a[2] - a[1]).dot(nn) > 0 else a[::-1])


def kam(B, p, q, hoog, stap):
    """Gietijzeren kam: op een lage lijst om en om een groot en een klein klaverblad."""
    if B.detail < 2:
        return
    p, q = Vector(p), Vector(q)
    e = (q - p).normalized()
    L = (q - p).length
    k = max(1, round(L / stap))
    B.vlak(IJZER, [p, q, q + Z * 0.06, p + Z * 0.06])
    zes = 6 if fijn(B) else 4
    for i in range(k):
        o = p + e * (L * (i + 0.5) / k)
        f = hoog if i % 2 == 0 else hoog * 0.83
        def v(a, h):
            return o + e * (a * f) + Z * (h * f)
        B.vlak(IJZER, [v(-0.2, 0.1), v(0.2, 0.1), v(0.05, 0.5), v(-0.05, 0.5)])
        for a, h, r in ((-0.17, 0.6, 0.13), (0.17, 0.6, 0.13), (0, 0.85, 0.15)):
            B.vlak(IJZER, [v(a + r * math.cos(2 * math.pi * j / zes), h + r * math.sin(2 * math.pi * j / zes)) for j in range(zes)])


def makelaar(B, x, y, z, hoog):
    """Loden obelisk op een nokeind, met vier krullen en een rij knoppen."""
    if B.detail < 1:
        return
    f = hoog / 1.76
    v = math.pi / 4
    _draai(B, NOK, x, y, z, [(0.22 * f, -0.12 * f), (0.2 * f, 0), (0.085 * f, 0.93 * f)], 4, v)
    if B.detail < 2:
        B.ring(NOK, x, y, 0.085 * f, z + 0.93 * f, 0, z + hoog, 4, v, v + 2 * math.pi)
        return
    rijen = [(0.06, 0.93), (0.115, 1.0), (0.05, 1.07), (0.105, 1.15), (0.045, 1.21), (0.105, 1.29), (0.045, 1.36), (0.08, 1.45), (0.09, 1.56), (0.07, 1.68), (0, 1.76)]
    if not fijn(B):
        rijen = [(0.06, 0.93), (0.11, 1.05), (0.045, 1.2), (0.1, 1.3), (0.045, 1.42), (0.09, 1.58), (0, 1.76)]
    _draai(B, NOK, x, y, z, [(r * f, h * f) for r, h in rijen], 6)
    o = Vector((x, y, z))
    for e in (Vector((1, 0, 0)), Vector((0, 1, 0)), Vector((-1, 0, 0)), Vector((0, -1, 0))):
        _krul(B, o + e * (0.09 * f) + Z * (0.3 * f), e, 0.6 * f, 0.02, plat=not fijn(B))


def nokwerk(B, dak, yv, ya):
    """Lood, kam en makelaars op de twee kappen en het dwarsdak."""
    n, p = dak.n, dak.p
    for s in (-1, 1):
        for buiten, binnen, y in ((dak.voor, dak.in_voor, dak.nok[0]), (dak.achter, dak.in_achter, dak.nok[1])):
            a, b = p(s, dak.dwars(n), y, n), p(s, dak.xnok, y, n)
            n1 = _normaal(a, b, p(s, dak.xnok, buiten(n - 1), n - 1))
            n2 = _normaal(a, b, p(s, dak.xnok, binnen(n - 1), n - 1))
            nokstrook(B, a, b, n1, n2)
            kam(B, a + Z * 0.05, p(s, dak.xnok - 0.3, y, n + 0.05), *dak.m["kam_m"])
            t = p(s, dak.xnok - 0.12, y, n + 0.05)
            makelaar(B, t.x, t.y, t.z, dak.m["makelaar_m"])
    h2, h1 = dak.dwars_[2][0], dak.dwars_[1][0]
    a, b = p(1, 0, yv, h2), p(1, 0, ya, h2)
    n1, n2 = (_normaal(a, b, p(s, dak.dwars(h1), yv, h1)) for s in (-1, 1))
    nokstrook(B, a, b, n1, n2, 0.12)
    # op het dwarsdak staat de kam op een rand met panelen
    k = dak.r["dwarskam"]
    if B.detail < 1:
        return
    h, d = k["paneel_m"], 0.04
    x, z = dak.xm, dak.g + h2 + 0.05
    B.doos(NOK, x - d, yv, z, x + d, ya, z + h)
    if B.detail >= 2:
        vakken = round((ya - yv) / k["vak_m"])
        for i in range(vakken + 1):
            y = yv + (ya - yv) * i / vakken
            B.doos(NOK, x - d - 0.03, y - 0.03, z, x + d + 0.03, y + 0.03, z + h)
        for za, zb in ((0, 0.035), (h - 0.035, h)):
            B.doos(NOK, x - d - 0.04, yv, z + za, x + d + 0.04, ya, z + zb)
    kam(B, a + Z * (0.05 + h), b + Z * (0.05 + h), k["hoog_m"], k["vak_m"] / 2)


# ---------------------------------------------------------------- dakkapellen

def _dakkapel_licht(B, st, z0, zv, b, rb, rh, spits, f, da, terug):
    """Dezelfde dakkapel met alleen de vlakken die op afstand te zien zijn."""
    for s in (-1, 1):
        w = [st.p(s * b, z0, terug(z0)), st.p(s * b, z0, 0), st.p(s * b, zv, 0), st.p(s * b, zv, terug(zv))]
        B.vlak("lei", w[::-1] if s < 0 else w)
    zr = z0 + 0.11 + (zv - z0 - 0.2 - rh) / 2
    g0, g1 = -rb / 2, rb / 2
    for q in ((-b, g0, z0, zv), (g1, b, z0, zv), (g0, g1, z0, zr), (g0, g1, zr + rh, zv)):
        B.vlak(HOUT, [st.p(q[0], q[2], 0), st.p(q[1], q[2], 0), st.p(q[1], q[3], 0), st.p(q[0], q[3], 0)])
    B.vlak("glas", [st.p(g0, zr, -0.01), st.p(g1, zr, -0.01), st.p(g1, zr + rh, -0.01), st.p(g0, zr + rh, -0.01)])
    c = b + 0.05
    B.vlak(HOUT, [st.p(-c, z0 - 0.02, 0.06), st.p(c, z0 - 0.02, 0.06), st.p(c, z0 + 0.09, 0.06), st.p(-c, z0 + 0.09, 0.06)])
    B.vlak(HOUT, [st.p(-c, z0 + 0.09, 0.06), st.p(c, z0 + 0.09, 0.06), st.p(c, z0 + 0.09, 0), st.p(-c, z0 + 0.09, 0)])
    lagen = []
    for h, w in (spits[0], spits[2], spits[-1]):
        z, w = zv + h * f, w * f
        boog = [st.p(-w * math.cos(a), z, da + w * math.sin(a)) for a in (0, math.pi / 3, 2 * math.pi / 3, math.pi)]
        lagen.append([st.p(-w, z, terug(z))] + boog + [st.p(w, z, terug(z))])
    rand = [q - Z * 0.08 for q in lagen[0]]
    for mat, onder, boven in (("lood", rand, lagen[0]), ("lei", lagen[0], lagen[1]), ("lei", lagen[1], lagen[2])):
        for i in range(5):
            B.vlak(mat, [onder[i], onder[i + 1], boven[i + 1], boven[i]])
    B.vlak("lood", rand[::-1])
    B.vlak("zink", lagen[-1])
    m, zt = st.p(0, 0, da), lagen[-1][0].z
    B.ring(IJZER, m.x, m.y, w, zt, 0.035 * f, zt + 1.0 * f, 3)
    B.ring(IJZER, m.x, m.y, 0.035 * f, zt + 1.0 * f, 0, zt + 1.53 * f, 3)
    B.vlak(IJZER, [st.p(a * f, zt + h * f, da) for a, h in ((0, 0.62), (0.22, 0.86), (0, 0.78), (-0.22, 0.86))])


def dakkapelletje(B, o, n, helling, maat, spits):
    """F2. Smalle houten dakkapel met een ingezwenkt leien spits, een makelaar met krullen en een vlakke nok.

    o: midden van de onderkant van het voorvlak, op het dakvlak. n: kijkrichting. helling: tangens van het schild.
    maat: hoog (tot de dakvoet), lijf en dakje (breedten), raam [breedte, hoogte], ruitjes, as (hoe ver het spits
    achter het voorvlak staat), voor (hoe ver de dakkapel onderaan uit het dak steekt; daaronder een borstwering van
    leien). Met licht = true krijgt het webmodel een uitvoering van 70 driehoeken.
    spits: het holle profiel uit doorsnede GH als [hoogte, halve breedte], voor een dakje van 1,05 m breed.
    """
    if B.detail < 1:
        return
    st = Stelsel((o[0], o[1], 0), n)
    z0, hv = o[2], maat["hoog_m"]
    b, w0 = maat["lijf_m"] / 2, maat["dakje_m"] / 2
    rb, rh = maat["raam_m"]
    f = w0 / spits[0][1]
    zv = z0 + hv
    fijn_ = fijn(B)

    voor = maat.get("voor_m", 0.0)
    n = Vector(n)
    st = Stelsel((o[0] + n.x * voor, o[1] + n.y * voor, 0), n)

    def terug(z):
        return -voor - (z - z0) / helling

    if voor:
        zo = z0 - voor * helling
        B.vlak("lei", [st.p(-b, zo, 0), st.p(b, zo, 0), st.p(b, z0, 0), st.p(-b, z0, 0)])
        for s in (-1, 1):
            w = [st.p(s * b, zo, 0), st.p(s * b, z0, 0), st.p(s * b, z0, -voor)]
            B.vlak("lei", w[::-1] if s < 0 else w)
    da = -maat["as_m"]
    if maat.get("licht") and not fijn_:
        return _dakkapel_licht(B, st, z0, zv, b, rb, rh, spits, f, da, terug)

    # wangen van leien (GN8177, GN8178)
    for s in (-1, 1):
        w = [st.p(s * (b - 0.012), z, d) for z, d in ((z0, terug(z0) - 0.02), (z0, -0.02), (zv, -0.02), (zv, terug(zv)))]
        B.vlak("lei", w if s < 0 else w[::-1])
    # voorvlak: licht geverfde stijlen en dorpel, daartussen een donker raam (GN8177, HUA 809779)
    k = 0.085
    zd = z0 + 0.09
    zr = zd + (hv - 0.2 - rh) / 2
    zs = zv - 0.06        # onderkant van de donkere rand
    B.sdoos(st, HOUT, -b, -b + k, zd, zs, -0.1, 0)
    B.sdoos(st, HOUT, b - k, b, zd, zs, -0.1, 0)
    B.sdoos(st, HOUT, -b - 0.05, b + 0.05, z0 - 0.02, zd, -0.12, 0.06)
    B.sdoos(st, HOUT, -b + k, b - k, zv - 0.11, zs, -0.1, -0.01)
    g0, g1 = -rb / 2, rb / 2
    for q in ((-b + k, g0, zd, zv - 0.11), (g1, b - k, zd, zv - 0.11), (g0, g1, zd, zr), (g0, g1, zr + rh, zv - 0.11)):
        B.sdoos(st, "kozijn", *q, -0.1, -0.035)
    for m_, d in (("glas", -0.07), ("roet", -0.16)):
        B.vlak(m_, [st.p(g0, zr, d), st.p(g1, zr, d), st.p(g1, zr + rh, d), st.p(g0, zr + rh, d)])
    if maat.get("ruitjes") and B.detail >= 2:
        B.sdoos(st, "kozijn", -0.013, 0.013, zr, zr + rh, -0.07, -0.045)
        B.sdoos(st, "kozijn", g0, g1, zr + rh / 2 - 0.013, zr + rh / 2 + 0.013, -0.07, -0.045)

    # het spits: van voren rond (GN8177), van opzij twee holle vlakken tot in het schild
    rijen = spits if fijn_ else spits[::2] + ([spits[-1]] if len(spits) % 2 == 0 else [])
    seg = 6 if fijn_ else 4
    lagen = []
    for h, w in rijen:
        z, w = zv + h * f, w * f
        boog = [st.p(-w * math.cos(a), z, da + w * math.sin(a)) for a in (math.pi * i / seg for i in range(seg + 1))]
        lagen.append([st.p(-w, z, terug(z))] + boog + [st.p(w, z, terug(z))])
    nd = (st.n + Z / helling).normalized()
    r_ = seg + 2
    for onder, boven in zip(lagen, lagen[1:]):
        for i in range(r_):
            B.vlak("lei", [onder[i], onder[i + 1], boven[i + 1], boven[i]])
        if B.detail >= 2:
            for i, s in ((0, -1), (r_, 1)):
                nw = (onder[i] - onder[i - 1 if i else 1]).cross(boven[i] - onder[i]).normalized()
                nw = nw if nw.dot(st.u) * s > 0 else -nw
                t = nd.cross((boven[i] - onder[i]).normalized())
                _strook(B, "zink", onder[i], boven[i], nd, t if t.dot(nw) > 0 else -t, 0.12 * max(f, 0.8))
    # donkere rand met overstek onder de leien
    voet = lagen[0]
    rand = [q - Z * 0.06 for q in voet]
    for i in range(r_):
        B.vlak("lood", [rand[i], rand[i + 1], voet[i + 1], voet[i]])
    B.vlak("lood", rand[::-1])
    # vlakke loden nok, op HUA 809779 een lichte streep
    top, w = lagen[-1], rijen[-1][1] * f
    zt = top[0].z
    B.sdoos(st, "zink", -w, w, zt - 0.01, zt + 0.035, terug(zt + 0.03), da + w)
    # makelaar: loden kegel, ijzeren schacht, krullen, knop
    m = st.p(0, 0, da)
    ha, hb = 0.42 * f, 1.28 * f
    _draai(B, "lood", m.x, m.y, zt, [(w * 1.08, 0), (0.075 * f, ha)], 8 if fijn_ else 4, math.pi / 8 if fijn_ else math.pi / 4)
    # GH tekent de schacht overal dik; op GN8177 is hij boven de bovenste krullen een dunne pen met een klein knopje
    rij = [(0.075, 0.42), (0.05, 0.98), (0.022, 1.03), (0.02, 1.38), (0.045, 1.41), (0.045, 1.45), (0, 1.53)]
    if not fijn_:
        rij = [(0.07, 0.42), (0.045, 1.0), (0.022, 1.03), (0, 1.53)]
    _draai(B, IJZER, m.x, m.y, zt, [(r * f, h * f) for r, h in rij], 6 if fijn_ else 4)
    if B.detail >= 2:
        for h, g in ((0.42, 0.3), (0.84, 0.26)):
            for e in (st.u, -st.u) + ((st.n,) if fijn_ else ()):
                _krul(B, Vector((m.x, m.y, zt + h * f)) + e * (0.05 * f), e, g * f, 0.013, plat=not fijn_)


def _sieranker(B, st, u, z, h):
    """Gesmeed muuranker: een ovaal met vier krullen op een staaf (doorsnede GH). h = hele hoogte."""
    if not fijn(B):
        if B.detail >= 2:
            B.sdoos(st, IJZER, u - 0.02, u + 0.02, z - h / 2, z + h / 2, 0.03, 0.06)
        return
    d = 0.07
    B.staaf(IJZER, st.p(u, z - h / 2, d), st.p(u, z + h / 2, d), 0.014)
    ring = [(u + 0.17 * h * math.sin(a), z + 0.22 * h * math.cos(a)) for a in (k * math.pi / 4 for k in range(8))]
    for p, q in zip(ring, ring[1:] + ring[:1]):
        B.staaf(IJZER, st.p(*p, d), st.p(*q, d), 0.012, seg=3)
    for a in (-1, 1):
        for b in (-1, 1):
            pad = [(0, 0), (0.09 * a, 0.05 * b), (0.1 * a, 0.14 * b), (0.02 * a, 0.12 * b)]
            for p, q in zip(pad, pad[1:]):
                B.staaf(IJZER, st.p(u + p[0] * h, z + p[1] * h, d), st.p(u + q[0] * h, z + q[1] * h, d), 0.01, seg=3)
        for b in (-1, 1):
            B.staaf(IJZER, st.p(u, z + 0.28 * b * h, d), st.p(u + 0.12 * a * h, z + 0.36 * b * h, d), 0.01, seg=3)


def stenen_dakkapel(B, dak, y, s):
    """Dakkapel op het zijschild: een stenen front op de gevelmuur met daarachter een zadeldakje in het schild."""
    if B.detail < 1:
        return
    a = dak.m["stenen_dakkapel"]
    g = dak.g + a["ophoging_m"]
    st = Stelsel((dak.xm + s * a["voorvlak_x_m"], y, 0), (s, 0, 0))
    dik = a["dikte_m"]
    onder, lijf, boven = (q / 2 for q in (a["onderstuk_m"], a["lijf_m"], a["bovenstuk_m"]))
    hk0, hk1 = a["kraag_m"]
    hl, hs, ht = a["lijf_top_m"], a["schouder_m"], a["krul_m"]
    schacht = a["schacht_m"] / 2
    kruin = a["boog_kruin_m"]
    banden = [(g + t - 0.2, 0.2, 0.025, STEEN) for t in a["banden_m"]]
    rb, r0, rk, r1 = a["raam_breedte_m"] / 2, g + a["raam_onder_m"], g + a["raam_kalf_m"], g + a["raam_boven_m"]
    nb = 10 if fijn(B) else 6
    raam = dict(u=0, b=2 * rb, z0=r0, z1=r1, boog=g + kruin - r1, soort="blind", vulling="glas", diepte=0.16,
                blokhoogte=0.2, blokbreedte=0.16, ring=0.17, dorpel=True)
    # het front, met het bredere onder- en bovenstuk als koppen aan weerszijden
    gevel(B, st, "baksteen", -lijf, lijf, dak.g - 0.05, g + hs, [raam], banden, n_boog=nb)
    # kozijn: twee ruiten naast elkaar onder en boven het kalf, een dicht boogveld erboven (GH)
    s_ = 0.06
    for q in ((-rb, -rb + s_, r0, r1), (rb - s_, rb, r0, r1), (-rb + s_, rb - s_, r0, r0 + s_), (-rb + s_, rb - s_, rk - 0.05, rk + 0.05),
              (-0.03, 0.03, r0 + s_, rk - 0.05), (-0.03, 0.03, rk + 0.05, r1)):
        B.sdoos(st, "kozijn", *q, -0.155, -0.1)
    B.vlak("kozijn", [st.p(u, z, -0.1) for u, z in boogpunten(0, 2 * rb, r1, g + kruin - r1, nb)[0]])
    if B.detail >= 2:
        # de gesloten boogrand; gevel() legt om en om een steen
        bp, (cu, cz, R) = boogpunten(0, 2 * rb, r1, g + kruin - r1, nb)
        ver = [(cu + (u - cu) * (R + 0.17) / R, cz + (z - cz) * (R + 0.17) / R) for u, z in bp]
        for i in range(1, nb - 1, 2):
            if i not in (nb // 2 - 1, nb // 2):
                B.hex(STEEN, [st.p(*bp[i + 1]), st.p(*bp[i]), st.p(*ver[i]), st.p(*ver[i + 1])],
                      [st.p(*q, 0.04) for q in (bp[i + 1], bp[i], ver[i], ver[i + 1])], rug=False)
    B.vlak("baksteen", [st.p(lijf, dak.g, -dik), st.p(-lijf, dak.g, -dik), st.p(-lijf, g + hs, -dik), st.p(lijf, g + hs, -dik)])
    for k in (-1, 1):
        B.sdoos(st, "baksteen", k * lijf, k * onder, dak.g - 0.05, g + hk0, -dik, 0)
        # versnijding: natuurstenen kraagsteen met schuine bovenkant
        v = [(k * lijf, hk0), (k * onder, hk0), (k * onder, hk0 + 0.12), (k * (lijf + 0.03), hk1), (k * lijf, hk1)]
        v = v if k > 0 else v[::-1]
        B.hex(STEEN, [st.p(u, g + h, -dik) for u, h in v], [st.p(u, g + h, 0.03) for u, h in v], rug=True)
        B.sdoos(st, "baksteen", k * lijf, k * boven, g + hl, g + hs, -dik, 0)
        B.sdoos(st, STEEN, k * (lijf - 0.02), k * (boven + 0.02), g + hl - 0.14, g + hl + 0.05, -dik, 0.03)
        B.vlak("baksteen", [st.p(k * lijf, g, 0), st.p(k * lijf, g, -dik), st.p(k * lijf, g + hs, -dik), st.p(k * lijf, g + hs, 0)][::k])
        # schoudersteen onder aan de deklijst
        B.sdoos(st, STEEN, k * (boven - 0.32), k * (boven + 0.09), g + hs - 0.02, g + hs + 0.05, -dik - 0.04, 0.09, rug=True)
        B.sdoos(st, STEEN, k * (boven - 0.28), k * (boven + 0.04), g + hs + 0.05, g + hs + 0.2, -dik, 0.05, rug=True)
    # het driehoekige veld met de schuine deklijsten en de krullen
    veld = [(-boven, hs), (boven, hs), (schacht, ht), (-schacht, ht)]
    B.hex("baksteen", [st.p(u, g + h, -dik) for u, h in veld], [st.p(u, g + h, 0) for u, h in veld], rug=True)
    for h in a["banden_top_m"]:
        w = boven + (schacht - boven) * (h - hs) / (ht - hs) - 0.05
        B.sdoos(st, STEEN, -w, w, g + h - 0.17, g + h, 0, 0.03)
    dl = a["deklijst_m"]
    for k in (-1, 1):
        for dikte, inzet in (((dl * 0.55, 0.0), (dl * 0.8, 0.035), (dl, 0.075)) if fijn(B) else ((dl, 0.0),)):
            afdek(B, st, (k * (boven - 0.17), g + hs + 0.05), (k * (schacht + 0.02), g + ht), dikte=dikte, d0=-dik - 0.05 + inzet, d1=0.09 - inzet)
        if B.detail >= 2:
            seg, uk, r = (10 if fijn(B) else 6), k * (schacht + 0.02), 0.11
            for i in range(seg):
                a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
                p, q = ((uk + r * math.cos(t), g + ht - 0.02 + r * math.sin(t)) for t in (a0, a1))
                B.vlak(STEEN, [st.p(*p, -dik), st.p(*q, -dik), st.p(*q, 0.11), st.p(*p, 0.11)])
            schijf(B, st, STEEN, uk, g + ht - 0.02, r, 0.11, seg=seg)
    # pinakel: schacht en een dekplaat met een afgeschuinde kop
    hp, hd = a["schacht_top_m"], a["dekplaat_m"]
    B.sdoos(st, "baksteen", -schacht, schacht, g + ht - 0.1, g + hp, -dik, 0.02, rug=True)
    plaat = schacht + 0.075
    B.sdoos(st, STEEN, -plaat, plaat, g + hp, g + hp + 0.06, -dik - 0.075, 0.095, rug=True)
    A = [(-plaat + 0.02, 0.075), (plaat - 0.02, 0.075), (plaat - 0.02, -dik - 0.055), (-plaat + 0.02, -dik - 0.055)]
    C = [(-schacht + 0.01, 0.01), (schacht - 0.01, 0.01), (schacht - 0.01, -dik + 0.01), (-schacht + 0.01, -dik + 0.01)]
    p0, p1 = ([st.p(u, g + h, d) for u, d in R] for R, h in ((A, hp + 0.06), (C, hd)))
    for i in range(4):
        B.vlak(STEEN, [p0[i], p0[(i + 1) % 4], p1[(i + 1) % 4], p1[i]])
    B.vlak(STEEN, p1)
    for u, h, hoog in a["sierankers_m"]:
        for k in ((-1, 1) if u else (1,)):
            _sieranker(B, st, k * u, g + h, hoog)

    # het zadeldakje erachter tot in het zijschild, met wangen van lei
    nok, voet, w = a["dakje_nok_m"], a["dakje_voet_m"], a["dakje_half_m"]
    ver = -3.0
    (h0, d0), (h1, d1) = dak.zij_[-2:]
    schild = Vector((s * (h1 - h0), 0, d1 - d0)).normalized()
    punt = dak.p(s, dak.x(h1), 0, h1)
    i0 = B.merk()
    for k in (-1, 1):
        vl = [st.p(k * w, g + voet, -dik), st.p(k * w, g + voet, ver), st.p(0, g + nok, ver), st.p(0, g + nok, -dik)]
        B.vlak("lei", vl[::k])
        B.vlak("lood", [st.p(k * lijf, g, -dik), st.p(k * lijf, g, ver), st.p(k * lijf, g + voet + 0.05, ver), st.p(k * lijf, g + voet + 0.05, -dik)][::k])
    B.knip(i0, punt, -schild)
    # kilgoten langs het dakje en een loden nokje
    def op_schild(u, h):
        return st.p(u, g + h, -(a["voorvlak_x_m"] - dak.x(g + h - dak.g)))
    top = op_schild(0, nok)
    for k in (-1, 1):
        nk = (st.u * (k * (nok - voet)) + Z * w).normalized()
        _kil(B, op_schild(k * w, voet), top, nk, schild, 0.09)
        t = st.u * (k * w) - Z * (nok - voet)
        _strook(B, "zink", st.p(0, g + nok, -dik), top, nk, t.normalized(), 0.12)


# ---------------------------------------------------------------- geheel

def hoofddak(B, dak):
    """Kappen, dakkapellen en stenen dakkapellen; hoort bij het bouwdeel middenbouw."""
    m = dak.m
    kappen(B, dak)
    if B.detail < 1:
        return
    a, spits = m["dakkapel"], m["dakkapel_spits_m"]
    h = a["onder_m"]
    (_, tv), (_, ta) = dak.steil()
    for xs, y, n, t in ((m["dakkapellen_x_m"], dak.voor(h), (0, -1, 0), tv), (m["dakkapellen_achter_x_m"], dak.achter(h), (0, 1, 0), ta)):
        for x in xs:
            dakkapelletje(B, (x, y, dak.g + h), n, t, a, spits)
    for y in m["zijdakkapellen_y_m"]:
        for s in (-1, 1):
            stenen_dakkapel(B, dak, y, s)


def dwarskap(B, dak, yv, ya, ug, kam_voor, kam_achter):
    """Dwarsdak met zijn dakkapellen en al het nokwerk; hoort bij het bouwdeel middenrisaliet."""
    dwarsdak(B, dak, yv, ya, ug)
    nokwerk(B, dak, kam_voor, kam_achter)
    (h1, x1), (h2, _) = dak.dwars_[1:]
    for a in dak.r["dwarsdakkapellen"]:
        for y in a["y_m"]:
            for s in (-1, 1):
                p = dak.p(s, dak.dwars(a["onder_m"]), y, a["onder_m"])
                dakkapelletje(B, p, (s, 0, 0), (h2 - h1) / x1, a, dak.m["dakkapel_spits_m"])
