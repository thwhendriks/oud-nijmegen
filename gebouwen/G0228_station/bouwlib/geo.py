"""Bouwstenen voor de geometrie: vlakken verzamelen per bouwdeel en materiaal.

Assen: X langs de voorgevel (rechts gezien vanaf het plein), Y de diepte in
(het plein ligt bij negatieve Y), Z omhoog. Alle maten in meters.
"""
import math
from mathutils import Vector

Z = Vector((0, 0, 1))


class Stelsel:
    """Een gevelvlak: oorsprong o op maaiveld en normaal n naar buiten.
    u loopt van links naar rechts voor wie van buiten naar de gevel kijkt."""

    def __init__(self, o, n):
        self.o = Vector(o)
        self.n = Vector(n).normalized()
        self.u = Z.cross(self.n).normalized()

    def p(self, u, z, d=0.0):
        return self.o + self.u * u + Z * z + self.n * d


WERELD = Stelsel((0, 0, 0), (0, -1, 0))  # u = x, d = -y


class Bouwer:
    def __init__(self, detail=2):
        self.delen = {}
        self.v = None
        self.detail = detail  # 0 = volume, 1 = gevel, 2 = alles

    def kies(self, naam):
        self.v = self.delen.setdefault(naam, [])
        return self

    def merk(self):
        return len(self.v)

    def vlak(self, mat, pts):
        self.v.append((mat, [Vector(p) for p in pts]))

    def hex(self, mat, a, b, rug=True):
        """a = achtervlak, b = voorvlak; beide tegen de klok in gezien van voren."""
        self.vlak(mat, b)
        if rug:
            self.vlak(mat, [a[3], a[2], a[1], a[0]])
        n = len(a)
        for i in range(n):
            j = (i + 1) % n
            self.vlak(mat, [a[i], a[j], b[j], b[i]])

    def sdoos(self, st, mat, u0, u1, z0, z1, d0, d1, rug=False):
        if u1 < u0:
            u0, u1 = u1, u0
        if d1 < d0:
            d0, d1 = d1, d0
        a = [st.p(u0, z0, d0), st.p(u1, z0, d0), st.p(u1, z1, d0), st.p(u0, z1, d0)]
        b = [st.p(u0, z0, d1), st.p(u1, z0, d1), st.p(u1, z1, d1), st.p(u0, z1, d1)]
        self.hex(mat, a, b, rug)

    def doos(self, mat, x0, y0, z0, x1, y1, z1):
        x0, x1 = sorted((x0, x1))
        y0, y1 = sorted((y0, y1))
        z0, z1 = sorted((z0, z1))
        self.sdoos(WERELD, mat, x0, x1, z0, z1, -y1, -y0, rug=True)

    def knip(self, i0, punt, normaal):
        """Houd van de vlakken vanaf index i0 alleen het deel waar (p-punt).normaal <= 0."""
        punt = Vector(punt)
        n = Vector(normaal)
        nieuw = []
        for mat, pts in self.v[i0:]:
            ds = [(p - punt).dot(n) for p in pts]
            if all(d <= 1e-9 for d in ds):
                nieuw.append((mat, pts))
                continue
            if all(d >= 0 for d in ds):
                continue
            uit = []
            m = len(pts)
            for i in range(m):
                p, q = pts[i], pts[(i + 1) % m]
                dp, dq = ds[i], ds[(i + 1) % m]
                if dp <= 0:
                    uit.append(p)
                if (dp < 0 < dq) or (dq < 0 < dp):
                    uit.append(p + (q - p) * (dp / (dp - dq)))
            if len(uit) >= 3:
                nieuw.append((mat, uit))
        self.v[i0:] = nieuw

    def ring(self, mat, cx, cy, r0, z0, r1, z1, seg=16, a0=0.0, a1=2 * math.pi):
        for k in range(seg):
            b0 = a0 + (a1 - a0) * k / seg
            b1 = a0 + (a1 - a0) * (k + 1) / seg
            pts = [
                (cx + r0 * math.cos(b0), cy + r0 * math.sin(b0), z0),
                (cx + r0 * math.cos(b1), cy + r0 * math.sin(b1), z0),
                (cx + r1 * math.cos(b1), cy + r1 * math.sin(b1), z1),
                (cx + r1 * math.cos(b0), cy + r1 * math.sin(b0), z1),
            ]
            if r1 < 1e-6:
                pts = pts[:3]
            self.vlak(mat, pts)

    def schijf(self, mat, cx, cy, r, z, seg=16):
        self.vlak(mat, [(cx + r * math.cos(2 * math.pi * k / seg), cy + r * math.sin(2 * math.pi * k / seg), z) for k in range(seg)])

    def paal(self, mat, x, y, z0, z1, r, seg=6, r1=None):
        self.ring(mat, x, y, r, z0, r if r1 is None else r1, z1, seg)

    def staaf(self, mat, p, q, r, seg=4):
        """Dunne staaf tussen twee willekeurige punten."""
        p = Vector(p)
        q = Vector(q)
        as_ = (q - p)
        if as_.length < 1e-6:
            return
        a = as_.normalized()
        h = Vector((0, 0, 1)) if abs(a.z) < 0.9 else Vector((1, 0, 0))
        e1 = a.cross(h).normalized()
        e2 = a.cross(e1)
        for k in range(seg):
            b0 = 2 * math.pi * k / seg
            b1 = 2 * math.pi * (k + 1) / seg
            o0 = (e1 * math.cos(b0) + e2 * math.sin(b0)) * r
            o1 = (e1 * math.cos(b1) + e2 * math.sin(b1)) * r
            self.vlak(mat, [p + o0, p + o1, q + o1, q + o0])


# ---------------------------------------------------------------- gevels

def boogpunten(uc, b, z1, h, n=10):
    """Punten van een segmentboog, van de rechter- naar de linkergeboorte."""
    if h <= 1e-6:
        return [(uc + b / 2, z1), (uc - b / 2, z1)], None
    R = (b * b / 4 + h * h) / (2 * h)
    zc = z1 + h - R
    a = math.asin(min(1.0, (b / 2) / R))
    pts = [(uc + R * math.sin(a - 2 * a * i / n), zc + R * math.cos(a - 2 * a * i / n)) for i in range(n + 1)]
    return pts, (uc, zc, R)


def gevel(B, st, mat, u0, u1, z0, z1, openingen=(), banden=(), diepte=0.28, steen="natuursteen", n_boog=10):
    """Een recht gevelvlak met openingen, dagkanten, kozijnen, blokken en speklagen.

    opening: dict(u, b, z0, z1, boog=0, soort='raam'|'deur'|'blind', glas='glas',
                  delen=1, kalf=[hoogtes], blok=True, dorpel=True)
    band: (z, hoogte, uitsteek, materiaal)
    """
    simpel = B.detail == 0
    us = {u0, u1}
    zs = {z0, z1}
    gaten = []
    ops = [] if simpel else [o for o in openingen if o["u"] - o["b"] / 2 >= u0 - 1e-6 and o["u"] + o["b"] / 2 <= u1 + 1e-6]
    for o in ops:
        a = o["u"] - o["b"] / 2
        b_ = o["u"] + o["b"] / 2
        top = o["z1"] + o.get("boog", 0)
        gaten.append((a, b_, o["z0"], top))
        us.update((a, b_))
        zs.update((max(z0, o["z0"]), min(z1, top)))
    us = sorted(us)
    zs = sorted(zs)
    for i in range(len(us) - 1):
        ua, ub = us[i], us[i + 1]
        if ub - ua < 1e-6:
            continue
        # voeg cellen boven elkaar samen als ze vrij zijn
        start = None
        for j in range(len(zs) - 1):
            za, zb = zs[j], zs[j + 1]
            cu, cz = (ua + ub) / 2, (za + zb) / 2
            dicht = not any(a < cu < b_ and g0 < cz < g1 for a, b_, g0, g1 in gaten)
            if dicht and start is None:
                start = za
            if (not dicht or j == len(zs) - 2) and start is not None:
                eind = zb if dicht else za
                if eind - start > 1e-6:
                    B.vlak(mat, [st.p(ua, start), st.p(ub, start), st.p(ub, eind), st.p(ua, eind)])
                start = None
    for o in ops:
        _opening(B, st, mat, o, diepte, steen, n_boog)
    if simpel:
        return
    for zb_, hb, db, mb in banden:
        if zb_ < z0 - 1e-6 or zb_ + hb > z1 + 1e-6:
            continue        # een band hoort alleen bij het vlak waar hij in ligt
        iv = [(u0, u1)]
        for a, b_, g0, g1 in gaten:
            if g1 <= zb_ or g0 >= zb_ + hb:
                continue
            nieuw = []
            for p, q in iv:
                if b_ <= p or a >= q:
                    nieuw.append((p, q))
                else:
                    if a > p:
                        nieuw.append((p, a))
                    if b_ < q:
                        nieuw.append((b_, q))
            iv = nieuw
        for p, q in iv:
            if q - p > 0.03:
                B.sdoos(st, mb, p, q, zb_, zb_ + hb, 0, db)


def _ronde_opening(B, st, mat, o, d, seg=32):
    """Ronde dagopening: de vier hoeken van het vierkant rond de cirkel worden gevuld, glas achterin."""
    uc, r = o["u"], o["b"] / 2
    zc = (o["z0"] + o["z1"]) / 2
    pts = [(uc + r * math.cos(2 * math.pi * k / seg), zc + r * math.sin(2 * math.pi * k / seg)) for k in range(seg + 1)]
    per = seg // 4
    for q, (su, sz) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        hoek = st.p(uc + su * r, zc + sz * r)
        for k in range(q * per, (q + 1) * per):
            B.vlak(mat, [st.p(*pts[k]), hoek, st.p(*pts[k + 1])])
    dag = o.get("dagkant", mat)
    for k in range(seg):
        p, q_ = pts[k], pts[k + 1]
        B.vlak(dag, [st.p(*p), st.p(*q_), st.p(*q_, -d), st.p(*p, -d)])
    B.vlak(o.get("glas", "glas"), [st.p(u, z, -d) for u, z in pts[:-1]])


def _opening(B, st, mat, o, diepte, steen, n):
    uc, b, za, zb = o["u"], o["b"], o["z0"], o["z1"]
    h = o.get("boog", 0)
    d = o.get("diepte", diepte)
    if o.get("rond"):
        _ronde_opening(B, st, mat, o, d)
        return
    uL, uR = uc - b / 2, uc + b / 2
    top = zb + h
    bp, cirkel = boogpunten(uc, b, zb, h, n)
    nb = len(bp) - 1
    if h > 0:
        for i in range(nb):
            (ua, zaa), (ub, zbb) = bp[i + 1], bp[i]
            B.vlak(mat, [st.p(ua, zaa), st.p(ub, zbb), st.p(ub, top), st.p(ua, top)])
    omtrek = [(uL, za), (uR, za)] + bp
    m = len(omtrek)
    soort = o.get("soort", "raam")
    dag = o.get("dagkant", mat)
    for i in range(m):
        p, q = omtrek[i], omtrek[(i + 1) % m]
        B.vlak(dag, [st.p(p[0], p[1]), st.p(q[0], q[1]), st.p(q[0], q[1], -d), st.p(p[0], p[1], -d)])
    if soort == "blind":
        B.vlak(o.get("vulling", mat), [st.p(u, z, -d) for u, z in omtrek])
    else:
        B.vlak(o.get("glas", "glas"), [st.p(u, z, -d) for u, z in omtrek])
        koz = o.get("kozijn", "kozijn")
        kb = o.get("kozijnbreedte", 0.07)
        df = -d + 0.05
        B.sdoos(st, koz, uL, uL + kb, za, zb, -d, df)
        B.sdoos(st, koz, uR - kb, uR, za, zb, -d, df)
        B.sdoos(st, koz, uL, uR, za, za + kb, -d, df)
        delen = o.get("delen", 2 if b > 1.2 else 1)
        zt = top if h == 0 else zb
        for k in range(1, delen):
            um = uL + b * k / delen
            # middenstijl loopt door tot de boog
            ztop = zb if h == 0 else zb + h * (1 - (2 * abs(um - uc) / b) ** 2) * 0.98
            B.sdoos(st, koz, um - kb * 0.6, um + kb * 0.6, za, ztop, -d, df)
        for zk in o.get("kalf", [zb] if h > 0 else []):
            B.sdoos(st, koz, uL, uR, zk - kb / 2, zk + kb / 2, -d, df)
        if h > 0:
            f = 1 - kb / (b / 2)
            for i in range(nb):
                p, q = bp[i + 1], bp[i]
                pi = (uc + (p[0] - uc) * f, zb + (p[1] - zb) * f)
                qi = (uc + (q[0] - uc) * f, zb + (q[1] - zb) * f)
                B.hex(koz, [st.p(*pi, -d), st.p(*qi, -d), st.p(*q, -d), st.p(*p, -d)],
                      [st.p(*pi, df), st.p(*qi, df), st.p(*q, df), st.p(*p, df)], rug=False)
        else:
            B.sdoos(st, koz, uL, uR, zb - kb, zb, -d, df)
        if soort == "deur":
            hd = o.get("deur_h", zb - za)
            B.sdoos(st, o.get("deur", "deur"), uL + kb, uR - kb, za, za + hd, -d, -d + 0.04)
    if B.detail < 2 or not o.get("sier", True):
        return
    # natuursteen: dorpel, blokken langs de dagkant, boogstenen
    if o.get("dorpel", soort == "raam"):
        B.sdoos(st, steen, uL - 0.1, uR + 0.1, za - 0.16, za, 0, 0.09)
    if o.get("blok", True):
        hb = o.get("blokhoogte", 0.28)
        bb = o.get("blokbreedte", 0.24)
        z = zb - hb
        k = 0
        while z >= za - 1e-6:
            if k % 2 == 0:
                B.sdoos(st, steen, uL - bb, uL, z, z + hb, 0, 0.03)
                B.sdoos(st, steen, uR, uR + bb, z, z + hb, 0, 0.03)
            z -= hb
            k += 1
    tr = o.get("ring", 0.3)
    if h > 0:
        cu, cz, R = cirkel
        f = (R + tr) / R
        for i in range(nb):
            midden = i in (nb // 2 - 1, nb // 2) if nb % 2 == 0 else i == nb // 2
            if not (i % 2 == 0 or midden or i == nb - 1):
                continue
            p, q = bp[i + 1], bp[i]
            po = (cu + (p[0] - cu) * f, cz + (p[1] - cz) * f)
            qo = (cu + (q[0] - cu) * f, cz + (q[1] - cz) * f)
            B.hex(steen, [st.p(*p), st.p(*q), st.p(*qo), st.p(*po)],
                  [st.p(*p, 0.04), st.p(*q, 0.04), st.p(*qo, 0.04), st.p(*po, 0.04)], rug=False)
    else:
        B.sdoos(st, steen, uL - 0.15, uR + 0.15, zb, zb + 0.24, 0, 0.04)


def speklagen(z0, z1, stap=0.56, h=0.14, d=0.025, mat="natuursteen"):
    banden = []
    z = z0
    while z + h <= z1 + 1e-6:
        banden.append((z, h, d, mat))
        z += stap
    return banden


def hoekblokken(B, st, u0, u1, z0, z1, hb=0.3, d=0.04, mat="natuursteen", baksteen="baksteen", grond=True):
    """Lisene of hoekpenant met om en om natuursteenblokken."""
    if B.detail == 0:
        return
    if grond:
        B.sdoos(st, baksteen, u0, u1, z0, z1, 0, d * 0.6)
    if B.detail < 2:
        return
    z = z0
    k = 0
    while z + hb <= z1 + 1e-6:
        if k % 2 == 0:
            B.sdoos(st, mat, u0, u1, z, z + hb, 0, d)
        z += hb
        k += 1


def kroonlijst(B, st, u0, u1, z, hoogte=0.8, uitsteek=0.3, steen="natuursteen", goot="zink", tanden=True):
    """Lijst onder de goot: tandfries, band en gootlijst. z = bovenkant."""
    if B.detail == 0:
        return
    B.sdoos(st, goot, u0 - uitsteek * 0.3, u1 + uitsteek * 0.3, z - 0.16, z, 0, uitsteek)
    B.sdoos(st, steen, u0, u1, z - 0.3, z - 0.16, 0, uitsteek * 0.6)
    if B.detail < 2:
        return
    B.sdoos(st, steen, u0, u1, z - hoogte, z - hoogte + 0.1, 0, 0.05)
    if tanden:
        stap = 0.42
        n = max(1, int((u1 - u0) / stap))
        stap = (u1 - u0) / n
        for k in range(n):
            ua = u0 + k * stap + stap * 0.25
            B.sdoos(st, steen, ua, ua + stap * 0.5, z - hoogte + 0.1, z - 0.3, 0, 0.07)


# ---------------------------------------------------------------- daken

def schilddak(B, mat, x0, x1, y0, y1, z0, helling, ztop, mat_top="zink", zijden="VRAL", helling_zij=None):
    """Afgeknot schilddak. zijden: V(oor), R(echts), A(chter), L(inks).
    helling geldt voor voor en achter, helling_zij voor de kopse kanten."""
    t = math.tan(math.radians(helling))
    i = (ztop - z0) / t
    lim = (y1 - y0) / 2
    if i > lim:
        i = lim
        ztop = z0 + i * t
    j = (ztop - z0) / math.tan(math.radians(helling_zij or helling))
    j = min(j, (x1 - x0) / 2)
    a = [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)]
    b = [(x0 + j, y0 + i, ztop), (x1 - j, y0 + i, ztop), (x1 - j, y1 - i, ztop), (x0 + j, y1 - i, ztop)]
    if "V" in zijden:
        B.vlak(mat, [a[0], a[1], b[1], b[0]])
    if "R" in zijden:
        B.vlak(mat, [a[1], a[2], b[2], b[1]])
    if "A" in zijden:
        B.vlak(mat, [a[2], a[3], b[3], b[2]])
    if "L" in zijden:
        B.vlak(mat, [a[3], a[0], b[0], b[3]])
    B.vlak(mat_top, b)
    return (i, j), ztop


def zadeldak_y(B, mat, x0, x1, y0, y1, z0, znok):
    """Zadeldak met de nok in de Y-richting."""
    xm = (x0 + x1) / 2
    B.vlak(mat, [(x0, y1, z0), (x0, y0, z0), (xm, y0, znok), (xm, y1, znok)])
    B.vlak(mat, [(x1, y0, z0), (x1, y1, z0), (xm, y1, znok), (xm, y0, znok)])


def zadeldak_x(B, mat, x0, x1, y0, y1, z0, znok):
    ym = (y0 + y1) / 2
    B.vlak(mat, [(x0, y0, z0), (x1, y0, z0), (x1, ym, znok), (x0, ym, znok)])
    B.vlak(mat, [(x1, y1, z0), (x0, y1, z0), (x0, ym, znok), (x1, ym, znok)])


def nokkam(B, p0, p1, h=0.4, stap=0.4, mat="gietijzer"):
    """IJzeren kam op de nok: een lijst met punten."""
    if B.detail < 2:
        return
    p0 = Vector(p0)
    p1 = Vector(p1)
    L = (p1 - p0).length
    n = max(1, int(L / stap))
    r = (p1 - p0) / n
    B.vlak(mat, [p0, p1, p1 + Z * h * 0.3, p0 + Z * h * 0.3])
    for k in range(n):
        a = p0 + r * k
        B.vlak(mat, [a + r * 0.2 + Z * h * 0.3, a + r * 0.8 + Z * h * 0.3, a + r * 0.5 + Z * h])


def pinakel(B, x, y, z0, b, h, mat="natuursteen", bol=True):
    """Vierkant torentje met spits."""
    s = b / 2
    hs = h * 0.55
    B.doos(mat, x - s, y - s, z0, x + s, y + s, z0 + hs)
    if B.detail >= 1:
        B.doos(mat, x - s * 1.25, y - s * 1.25, z0 + hs, x + s * 1.25, y + s * 1.25, z0 + hs + 0.06)
    top = (x, y, z0 + h)
    c = [(x - s, y - s, z0 + hs), (x + s, y - s, z0 + hs), (x + s, y + s, z0 + hs), (x - s, y + s, z0 + hs)]
    for i in range(4):
        B.vlak(mat, [c[i], c[(i + 1) % 4], top])
    if bol and B.detail >= 2:
        B.doos(mat, x - 0.07, y - 0.07, z0 + h - 0.05, x + 0.07, y + 0.07, z0 + h + 0.12)


def dakkapel(B, x, y, z, n, b=0.85, h=1.0, diep=1.6, mat="lei", wang="lood"):
    """Kleine dakkapel met puntdak; (x, y, z) = midden onderkant voorvlak, n = kijkrichting."""
    st = Stelsel((x, y, 0), n)
    s = b / 2
    B.sdoos(st, wang, -s, s, z, z + h, -diep, 0, rug=False)
    if B.detail >= 1:
        B.vlak("glas", [st.p(-s + 0.12, z + 0.15, 0.01), st.p(s - 0.12, z + 0.15, 0.01), st.p(s - 0.12, z + h - 0.1, 0.01), st.p(-s + 0.12, z + h - 0.1, 0.01)])
    o = 0.12
    top = st.p(0, z + h + b * 0.95, -0.25)
    c = [st.p(-s - o, z + h, o), st.p(s + o, z + h, o), st.p(s + o, z + h, -diep), st.p(-s - o, z + h, -diep)]
    for i in range(4):
        B.vlak(mat, [c[i], c[(i + 1) % 4], top])
    if B.detail >= 2:
        B.staaf("gietijzer", top, top + Z * 0.5, 0.02)


def toren(B, cx, cy, r, z_kraag, z_goot, z_spits, z_top, seg=16, mat="baksteen", steen="natuursteen", dak="lei", r_boven=None, band_stap=0.56, a0=0.0, a1=2 * math.pi):
    """Ronde traptoren met uitkragende bovenbouw en spits."""
    rb = r_boven or r + 0.2
    B.ring(mat, cx, cy, r, 0, r, z_kraag - 0.5, seg, a0, a1)
    B.ring(steen, cx, cy, r, z_kraag - 0.5, rb, z_kraag, seg, a0, a1)
    B.ring(mat, cx, cy, rb, z_kraag, rb, z_goot, seg)
    B.ring(steen, cx, cy, rb, z_goot - 0.25, rb + 0.22, z_goot, seg)
    B.ring(dak, cx, cy, rb + 0.25, z_goot, 0.0, z_spits, seg)
    if B.detail >= 1:
        z = 1.2
        while z < z_kraag - 0.7:
            B.ring(steen, cx, cy, r + 0.025, z, r + 0.025, z + 0.14, seg, a0, a1)
            z += band_stap
        z = z_kraag + 0.25
        while z < z_goot - 0.4:
            B.ring(steen, cx, cy, rb + 0.025, z, rb + 0.025, z + 0.14, seg)
            z += band_stap
    if B.detail >= 2:
        # tandlijst onder de uitkraging
        n = seg * 2
        for k in range(n):
            if k % 2:
                continue
            b0 = 2 * math.pi * k / n
            b1 = 2 * math.pi * (k + 1) / n
            if not (a0 - 1e-6 <= b0 <= a1 + 1e-6):
                continue
            rr = r + 0.1
            pts0 = [(cx + rr * math.cos(b0), cy + rr * math.sin(b0)), (cx + rr * math.cos(b1), cy + rr * math.sin(b1))]
            B.vlak(steen, [(*pts0[0], z_kraag - 1.0), (*pts0[1], z_kraag - 1.0), (*pts0[1], z_kraag - 0.5), (*pts0[0], z_kraag - 0.5)])
        # spleetramen
        for (zv, hv) in ((z_kraag * 0.38, 1.1), (z_kraag * 0.68, 1.1), (z_kraag + (z_goot - z_kraag) * 0.35, 1.0)):
            for ang in (-math.pi / 2 - 0.5, -math.pi / 2 + 0.6):
                rr = (rb if zv > z_kraag else r) + 0.03
                w = 0.14 / rr
                B.vlak("glas", [(cx + rr * math.cos(ang - w), cy + rr * math.sin(ang - w), zv), (cx + rr * math.cos(ang + w), cy + rr * math.sin(ang + w), zv),
                                (cx + rr * math.cos(ang + w), cy + rr * math.sin(ang + w), zv + hv), (cx + rr * math.cos(ang - w), cy + rr * math.sin(ang - w), zv + hv)])
        # pinakel met windvaan
        B.paal("gietijzer", cx, cy, z_spits - 0.3, z_top, 0.035, 5)
        B.ring("lood", cx, cy, 0.16, z_spits + 0.25, 0.0, z_spits + 0.6, 6)
        B.ring("lood", cx, cy, 0.0, z_spits - 0.05, 0.16, z_spits + 0.25, 6)
        zt = z_top - 0.45
        B.vlak("gietijzer", [(cx, cy, zt), (cx + 0.45, cy, zt + 0.02), (cx + 0.45, cy, zt + 0.28), (cx, cy, zt + 0.3)])
        # twee kleine dakkapellen op de spits
        hs = z_spits - z_goot
        for ang in (-math.pi / 2, math.pi / 2, 0, math.pi):
            zz = z_goot + hs * 0.22
            rr = (rb + 0.25) * (1 - 0.22)
            dakkapel(B, cx + rr * math.cos(ang), cy + rr * math.sin(ang), zz, (math.cos(ang), math.sin(ang), 0), b=0.4, h=0.5, diep=0.5)
