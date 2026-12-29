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


def houtrichting(vlakken):
    """Laat de nerf met het hout meelopen: een liggend stuk krijgt eiken_licht_liggend, een staand stuk houdt eiken_licht."""
    uit = []
    for mat, pts in vlakken:
        if mat == "eiken_licht":
            lengte, breedte, hoogte = (max(q[i] for q in pts)-min(q[i] for q in pts) for i in range(3))
            if hoogte < .002:
                liggend = lengte > breedte          # plat vlak: de nerf van eiken_licht loopt langs y
            else:
                liggend = hoogte < .5 and (lengte**2+breedte**2)**.5 > hoogte
            mat = "eiken_licht_liggend" if liggend else mat
        uit.append((mat, pts))
    return uit


class Bouwer:
    def __init__(self, detail=2):
        self.delen = {}
        self.v = None
        self.detail = detail  # 0 = volume, 1 = gevel, 2 = alles
        self.rijk = True       # False = eenvoudiger beeldhouwwerk, voor de lichte kijker (three_scene._bouwer)
        self.na_objecten = []  # wat er nog moet gebeuren als de objecten er zijn, zoals een UV-laag
        self.vormen = {}       # vormen die vaker voorkomen, zoals een kapspant: één gaas, veel plaatsen
        self.openingen = {}    # per bouwdeel het vlak van een opening waar een deur openstaat: daar zit geen glas, maar het interieur heeft de plek nodig
        self.plaatsen = []     # (naam van het object, vorm, matrix); de naam begint met het bouwdeel en een punt

    def kies(self, naam):
        self.v = self.delen.setdefault(naam, [])
        return self

    def vorm(self, naam):
        """De vlakken hierna horen bij een vorm die met plaats() op zijn plek komt."""
        self.v = self.vormen.setdefault(naam, [])
        return self

    def plaats(self, naam, vorm, matrix):
        """Zet een vorm neer als eigen object met een gedeeld gaas, bijvoorbeeld perronzijde.spant_01."""
        self.plaatsen.append((naam, vorm, matrix))

    def leeg(self):
        """Laat alle vlakken los. Elk punt is hier een los Python-object: bij het volledige model samen gigabytes, die niemand meer nodig
        heeft als de gazen er staan."""
        for w in (self.delen, self.vormen, self.openingen, self.plaatsen, self.na_objecten):
            w.clear()
        self.v = None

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

# F8. Speklagen, boogstenen en blokken liggen op F65726, F65727 en F65728 (1893-1894) vlak in het metselwerk: ze werpen nergens een
# schaduw. Het volle model laat ze een paar millimeter uitsteken, elk met een eigen maat, zodat er geen vlakken samenvallen. Het
# webmodel houdt de grotere maat van de bouwdelen: de kijker onderscheidt op 100 m afstand geen 6 mm.
VLAK = {"band": 0.006, "voeg": 0.009, "steen": 0.011, "blok": 0.014}


def fijn(B):
    """Het volle model, niet het webmodel en niet de lagere detailniveaus."""
    return B.detail == 2 and not getattr(B, "web", False)


def voor(B, uit, soort="band"):
    """Uitsteek van een band of blok voor het metselwerk. Wat meer uitsteekt dan een band of blok (een lijst, een dorpel) blijft."""
    return VLAK[soort] if fijn(B) and uit <= (0.026 if soort == "band" else 0.051) else uit


def boogdeling(a, b, mid, steek):
    """Aantal staande stenen in het stuk boog van hoek a tot b: oneven, zodat het begint en eindigt met een hele steen."""
    n = max(1, round((b - a) * mid / steek))
    return n + (n % 2 == 0) * (1 if n * steek < (b - a) * mid else -1)


def boogstenen(B, st, uc, zc, r, dikte, hoeken, blokken, d=0.0, web=0.03, dag=0.0, steek=0.063, steen="rollaag"):
    """Boog van metselwerk: lichte blokken met daartussen staande bakstenen, om en om een hele steen en twee koppen (F65727).

    De ring loopt om (uc, zc) van straal r tot r + dikte en over de hoeken (van, tot), gerekend vanaf de kruin, rechts positief.
    blokken: [(van, tot), ...] van de lichte stenen, ook als hoek. d: het vlak waar de boog in ligt. dag: zo diep zijn de blokken ook aan
    de onderkant van de boog te zien, net als de staande stenen ertussen. steen: het materiaal van die stenen. Het webmodel krijgt alleen de blokken; de muur erachter is daar al van baksteen.
    """
    vol, r1 = fijn(B), r + dikte

    def p(a, straal, diep):
        return st.p(uc + straal * math.sin(a), zc + straal * math.cos(a), d + diep)

    def stuk(mat, a0, a1, uit, einden, r=r):
        n = max(1, math.ceil((a1 - a0) * r1 / 0.12)) if vol else 1
        hs = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
        for h, k in zip(hs, hs[1:]):
            B.vlak(mat, [p(h, r, uit), p(k, r, uit), p(k, r1, uit), p(h, r1, uit)])
            B.vlak(mat, [p(h, r, 0), p(k, r, 0), p(k, r, uit), p(h, r, uit)])
            B.vlak(mat, [p(k, r1, 0), p(h, r1, 0), p(h, r1, uit), p(k, r1, uit)])
        if einden:
            B.vlak(mat, [p(a0, r1, 0), p(a0, r, 0), p(a0, r, uit), p(a0, r1, uit)])
            B.vlak(mat, [p(a1, r, 0), p(a1, r1, 0), p(a1, r1, uit), p(a1, r, uit)])

    blokken = sorted(blokken)
    for a, b in blokken:
        stuk("natuursteen", a, b, voor(B, web, "blok"), True, r - 0.009 if vol and dag else r)
        n = math.ceil((b - a) * r1 / 0.12) if vol and dag else 0
        for h, k in ((a + (b - a) * i / n, a + (b - a) * (i + 1) / n) for i in range(n)):
            B.vlak("natuursteen", [p(h, r - 0.009, -dag), p(k, r - 0.009, -dag), p(k, r - 0.009, 0), p(h, r - 0.009, 0)])
    if not vol:
        return
    rand = [hoeken[0], *(h for q in blokken for h in q), hoeken[1]]
    mid, uit = r + dikte / 2, VLAK["steen"]
    ri = r - 0.007 if dag else r + 0.004            # met een zichtbare onderkant liggen de stenen net voor de dagkant van de muur
    for a, b in zip(rand[::2], rand[1::2]):
        if (b - a) * mid < 0.03:
            continue
        stuk("voegwerk", a, b, VLAK["voeg"], False, r - 0.005 if dag else r)
        n = boogdeling(a, b, mid, steek)
        breed = (b - a) / n
        for i in range(n):
            h, k = a + i * breed + 0.0045 / mid, a + (i + 1) * breed - 0.0045 / mid
            for q0, q1 in (((ri, r1 - 0.004),) if i % 2 == 0 else ((ri, mid - 0.0045), (mid + 0.0045, r1 - 0.004))):
                B.vlak(steen, [p(h, q0, uit), p(k, q0, uit), p(k, q1, uit), p(h, q1, uit)])
            if dag:
                B.vlak("voegwerk", [p(q, r - 0.005, y) for q, y in ((a + i * breed, -dag), (a + (i + 1) * breed, -dag), (a + (i + 1) * breed, 0), (a + i * breed, 0))])
                y0, stoot = uit, -(0.105 if i % 2 == 0 else 0.05)           # koppen, per steen half verspringend
                while y0 > -dag + 0.01:
                    y1 = max(stoot, -dag)
                    B.vlak(steen, [p(h, ri, y1), p(k, ri, y1), p(k, ri, y0), p(h, ri, y0)])
                    y0, stoot = y1 - 0.009, stoot - 0.11


def omlijsting(B, st, uc, half, zg, pijl, m, web=0.03, dag=0.0):
    """Boog met lichte blokken, aanzetblokken en dorpelblokken om een opening; de maten zijn halve breedten uit het hart (3205, 3206).

    m: ring_m, de dikte van de boog; blokken_m [half, [van, tot]], de sluitsteen en de twee blokken in de flanken, op de binnenrand van
    de boog; aanzet_m [buitenkant, onderkant], het blok onder de aanzet tot aan de boog; dorpel_m [buitenkant, onder, boven].
    Bij een rechte bovenkant is de boog een strek: strek_m [halve breedte boven, bovenkant] en aanzet_m [binnen, buiten, onder, boven].
    """
    uit = voor(B, web, "blok")

    def blok(punten):
        for s in (-1, 1):
            q = [(uc + s * u, z) for u, z in punten][::s]
            B.hex("natuursteen", [st.p(*v) for v in q], [st.p(*v, uit) for v in q], rug=False)

    if pijl > 0:
        r = (half * half + pijl * pijl) / (2 * pijl)
        zc, r1, eind = zg + pijl - r, r + m["ring_m"], math.asin(min(1.0, half / r))
        k0, *flank = m["blokken_m"]
        lichten = [(-k0, k0)] + [q for a, b in flank for q in ((-b, -a), (a, b))]
        boogstenen(B, st, uc, zc, r, m["ring_m"], (-eind, eind), [[math.asin(u / r) for u in q] for q in lichten], web=web, dag=dag)
        if "aanzet_m" in m:
            buiten, z0 = m["aanzet_m"]
            u, z = r1 * math.sin(eind), zc + r1 * math.cos(eind)
            blok([(half, z0), (max(buiten, u), z0), (max(buiten, u), z), *([(u, z)] if buiten > u + 1e-4 else []), (half, zg)])
    else:
        (boven, zt), k0 = m["strek_m"], m["blokken_m"][0]
        f = boven / half
        B.hex("natuursteen", *[[st.p(uc + u, z, q) for u, z in ((-k0, zg), (k0, zg), (k0 * f, zt), (-k0 * f, zt))] for q in (0, uit)], rug=False)
        for s in (-1, 1) if fijn(B) else ():
            B.vlak("voegwerk", [st.p(uc + s * u, z, VLAK["voeg"]) for u, z in ((k0, zg), (half, zg), (boven, zt), (k0 * f, zt))][::s])
            n = max(1, round((half - k0) / 0.063))
            for i in range(n):
                a, b = (k0 + (half - k0) * (i + e) / n for e in (0.08, 0.92))
                B.vlak("rollaag", [st.p(uc + s * u, z, VLAK["steen"]) for u, z in
                                   ((a, zg + .004), (b, zg + .004), (b * f, zt - .004), (a * f, zt - .004))][::s])
        a, b, z0, z1 = m["aanzet_m"]
        blok([(a, z0), (b, z0), (b, z1), (a, z1)])
    if "dorpel_m" in m:
        buiten, z0, z1 = m["dorpel_m"]
        blok([(half, z0), (buiten, z0), (buiten, z1), (half, z1)])


def gedraaid(B, st, u, d, mat, profiel, seg=14):
    """Rond stuk van een zuiltje, met het hart op (u, d). profiel: [(straal, hoogte), ...] van onder naar boven."""
    hart = st.p(u, 0, d)
    for (r0, z0), (r1, z1) in zip(profiel, profiel[1:]):
        B.ring(mat, hart.x, hart.y, r0, z0, r1, z1, seg)


def nisbanden(B, st, nissen, banden):
    """De speklagen lopen door achter in de nissen (F65727, GN8178)."""
    if B.detail < 2:
        return
    for nis in nissen:
        w, d = nis["b"] / 2, nis["diepte"]
        for z, h, _, mat in banden:
            if z >= nis["z0"] and z + h < nis["z1"]:
                B.sdoos(st, mat, nis["u"] - w, nis["u"] + w, z, z + h, -d, -d + 0.01)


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

    opening: dict(u, b, z0, z1, boog=0, soort='raam'|'deur'|'blind'|'gat', glas='glas',
                  delen=1, kalf=[hoogtes], blok=True, dorpel=True)
    band: (z, hoogte, uitsteek, materiaal)
    De bogen en blokken om een opening staan in omlijsting (zie de functie), of anders in blok, ring en sluit.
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
        if o.get("soort") != "gat":         # een gat wordt door de aanroeper gevuld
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
                B.sdoos(st, mb, p, q, zb_, zb_ + hb, 0, voor(B, db))
        for o in ops if fijn(B) else ():        # een band is een laag van het metselwerk en loopt de dagkant in (F65727)
            if o.get("rond") or o.get("soort") == "gat" or "venster" in o or "dagkant" in o or zb_ < o["z0"] or zb_ + hb > o["z1"]:
                continue
            d = o.get("diepte", diepte)
            for s in (-1, 1):
                u = o["u"] + s * (o["b"] / 2 - 0.002)
                if u0 < u < u1:
                    B.vlak(mb, [st.p(u, zb_ + hb * i, -d * j) for i, j in ((0, 0), (1, 0), (1, 1), (0, 1))][::s])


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
    if "venster" in o:              # het terugkerende venster van vleugels en hoekgebouwen (F1)
        from . import vensters
        vensters.teken(B, st, mat, o)
        return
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
        dm, dr = df - 0.002, df - 0.004     # middenstijl en regels iets terug: samenvallende vlakken worden zwarte blokjes
        B.sdoos(st, koz, uL, uL + kb, za, zb, -d, df)
        B.sdoos(st, koz, uR - kb, uR, za, zb, -d, df)
        B.sdoos(st, koz, uL, uR, za, za + kb, -d, dr)
        delen = o.get("delen", 2 if b > 1.2 else 1)
        zt = top if h == 0 else zb
        for k in range(1, delen):
            um = uL + b * k / delen
            # middenstijl loopt door tot de boog
            ztop = zb if h == 0 else zb + h * (1 - (2 * abs(um - uc) / b) ** 2) * 0.98
            B.sdoos(st, koz, um - kb * 0.6, um + kb * 0.6, za, ztop, -d, dm)
        for zk in o.get("kalf", [zb] if h > 0 else []):
            B.sdoos(st, koz, uL, uR, zk - kb / 2, zk + kb / 2, -d, dr)
        if h > 0:
            f = 1 - kb / (b / 2)
            for i in range(nb):
                p, q = bp[i + 1], bp[i]
                pi = (uc + (p[0] - uc) * f, zb + (p[1] - zb) * f)
                qi = (uc + (q[0] - uc) * f, zb + (q[1] - zb) * f)
                B.hex(koz, [st.p(*pi, -d), st.p(*qi, -d), st.p(*q, -d), st.p(*p, -d)],
                      [st.p(*pi, df), st.p(*qi, df), st.p(*q, df), st.p(*p, df)], rug=False)
        else:
            B.sdoos(st, koz, uL, uR, zb - kb, zb, -d, dr)
        if soort == "deur":
            hd = o.get("deur_h", zb - za)
            B.sdoos(st, o.get("deur", "deur"), uL + kb, uR - kb, za, za + hd, -d, -d + 0.04)
    if B.detail < 2 or not o.get("sier", True):
        return
    # natuursteen: dorpel, blokken langs de dagkant, boogstenen
    if o.get("dorpel", soort == "raam"):
        B.sdoos(st, steen, uL - 0.1, uR + 0.1, za - 0.16, za, 0, 0.09)
    if "omlijsting" in o:
        omlijsting(B, st, uc, b / 2, zb, h, o["omlijsting"], dag=d)
        return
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
    if h > 0 and "sluit" in o:      # een kleine boog: staande stenen met één licht blok op de kruin (F65727)
        omlijsting(B, st, uc, b / 2, zb, h, {"ring_m": tr, "blokken_m": [o["sluit"]]}, web=0.04, dag=d)
    elif h > 0:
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


def toren(B, cx, cy, r, z_kraag, z_goot, z_spits, z_top, **kw):
    """Een van de drie torens. De opbouw staat in bouwlib/torens/: één bestand per toren, de spits in spits.py.

    Welke toren het is, volgt uit het gekozen bouwdeel (B.kies): traptoren, linkerpaviljoen (zuidtoren) of
    rechterpaviljoen (noordtoren). Zo blijft de aanroep in station.py gelijk."""
    from .torens import PER_BOUWDEEL
    naam = next((k for k, v in B.delen.items() if v is B.v), None)
    if naam not in PER_BOUWDEEL:
        raise ValueError(f"toren(): geen toren bij bouwdeel {naam!r}; kies eerst een van {sorted(PER_BOUWDEEL)}")
    PER_BOUWDEEL[naam](B, cx, cy, r, z_kraag, z_goot, z_spits, z_top, **kw)
