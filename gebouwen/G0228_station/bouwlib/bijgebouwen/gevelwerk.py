"""Gevelwerk van de bijgebouwen: wat het douanegebouw (959-3214) en het bestelgoederengebouw (959-3213) delen.

Een gevel is opgebouwd in lagen, zoals op de tekening: een wand met openingen (Vlak), daarin een verdiept
vlak met weer eigen openingen, en ervoor de lisenen, het boogfries en de lijsten. In elk Stelsel ligt d = 0 op
de wand en loopt d naar buiten.

De maten van de onderdelen staan in gebouw.toml. Wat hier als getal staat is profilering (dikte van een lijst,
diepte van een sponning) die op 1:100 niet te meten is: interpretatie, betrouwbaarheid C.
"""
import math

from mathutils import Vector

from ..geo import Stelsel, boogpunten, gevel
from ..topgevel import knip_omtrek

BAK, STEEN, HARD = "baksteen", "natuursteen", "hardsteen"
IJZER, ZINK, LOOD, HOUT, DEUR = "gietijzer", "zink", "lood", "kozijn", "deur"
OPEN = "_open"          # vulling van een opening die een volgende laag dicht maakt
VLAK_BIJ = 0.012        # natuursteen ligt gelijk met de baksteen; dit scheidt de vlakken

# natuursteenblokken in een boogring, als deel van de booglengte (959-3214, zaalvenster x 2805-2940)
BLOKKEN = ((0.0, 0.03), (0.11, 0.17), (0.265, 0.335), (0.455, 0.545), (0.665, 0.735), (0.83, 0.89), (0.97, 1.0))
DRIE = ((0.0, 0.05), (0.42, 0.58), (0.95, 1.0))


def fijn(B):
    """Alle kleine onderdelen: wel in de renders, niet in het webmodel."""
    return B.detail >= 2 and not getattr(B, "web", False)


def rek(B, i0, r):
    """Zet alles vanaf i0 van de lengte op het blad om naar de werkelijke lengte: X = nul_m + factor * (X_blad - nul_blad_m).

    De bladen met de gevels zijn in de lengte iets te kort: de steunpunten van de lage kap staan volgens de maatcijfers
    10,00 m uit elkaar en liggen op het blad dichter bijeen. De maten in gebouw.toml blijven die van het blad."""
    a, nul, f = r["nul_blad_m"], r["nul_m"], r["factor"]
    B.v[i0:] = [(m, [Vector((nul + f * (q.x - a), q.y, q.z)) for q in p]) for m, p in B.v[i0:]]


def op_blad(r, x):
    """De plek op het blad van een werkelijke X."""
    return r["nul_blad_m"] + (x - r["nul_m"]) / r["factor"]


def verdiept(st, d):
    return Stelsel(st.p(0, 0, -d), st.n)


def boogvorm(u, b, z0, z1, h, n=10):
    """Omtrek van een opening met segmentboog, tegen de klok in gezien van voren."""
    return [(u - b / 2, z0), (u + b / 2, z0)] + boogpunten(u, b, z1, h, n)[0]


def gat(u, b, z0, z1, h=0.0, diepte=0.2, vulling=OPEN, dagkant=BAK):
    return dict(u=u, b=b, z0=z0, z1=z1, boog=h, diepte=diepte, vulling=vulling, dagkant=dagkant, soort="blind", sier=False)


def plaat(B, st, mat, u0, u1, z0, z1, d):
    """Eén vlak evenwijdig aan de gevel."""
    B.vlak(mat, [st.p(u0, z0, d), st.p(u1, z0, d), st.p(u1, z1, d), st.p(u0, z1, d)])


class Vlak:
    """Een wand met openingen. Onderdelen melden hun opening aan en wat er daarna in moet komen."""

    def __init__(self, B, st, u0, u1, z0, z1, banden=(), omtrek=None, mat=BAK):
        self.B, self.st, self.maat = B, st, (u0, u1, z0, z1)
        self.banden, self.omtrek, self.mat = banden, omtrek, mat
        self.ops, self.na = [], []

    def opening(self, o, na=None):
        self.ops.append(o)
        if na:
            self.na.append(na)

    def verdiep(self, o, banden=()):
        """Een verdiept veld in dit vlak, zelf weer een Vlak."""
        v = Vlak(self.B, verdiept(self.st, o["diepte"]), o["u"] - o["b"] / 2, o["u"] + o["b"] / 2, o["z0"], o["z1"] + o["boog"],
                 banden, [boogvorm(o["u"], o["b"], o["z0"], o["z1"], o["boog"], bogen(self.B))] if o["boog"] else None, self.mat)
        self.opening(o, v.maak)
        return v

    def maak(self):
        B = self.B
        i0 = B.merk()
        gevel(B, self.st, self.mat, *self.maat, self.ops, [(a, b - a, VLAK_BIJ, STEEN) for a, b in self.banden], n_boog=bogen(B))
        B.v[i0:] = [f for f in B.v[i0:] if f[0] != OPEN]
        if self.omtrek:
            knip_omtrek(B, i0, self.st, self.omtrek)
        if B.detail >= 1:
            for f in self.na:
                f()


def bogen(B):
    return 10 if fijn(B) else 6


# ---------------------------------------------------------------- bogen, dorpels, lisenen

def boogring(B, st, u, b, z, h, dik, d=0.0, blokken=BLOKKEN, oor=None, mat=BAK):
    """Gemetselde boog om een opening, met natuursteenblokken. oor = (breedte, onder, boven) van de aanzetsteen."""
    if B.detail < 1:
        return
    _, (cu, cz, r) = boogpunten(u, b, z, h, 4)
    a = math.asin(min(1.0, b / 2 / r))

    def p(t, s, dd):
        w = a * (2 * t - 1)
        return st.p(cu + s * math.sin(w), cz + s * math.cos(w), dd)

    snede = sorted({0.0, 1.0} | {t for bl in blokken for t in bl})
    per = 16 if fijn(B) else 8
    for t0, t1 in zip(snede, snede[1:]):
        steen = any(x <= (t0 + t1) / 2 <= y for x, y in blokken)
        n = max(1, round((t1 - t0) * per))
        dd = d + VLAK_BIJ + (0.012 if steen else 0)
        for i in range(n):
            q0, q1 = t0 + (t1 - t0) * i / n, t0 + (t1 - t0) * (i + 1) / n
            B.vlak(STEEN if steen else mat, [p(q0, r, dd), p(q1, r, dd), p(q1, r + dik, dd), p(q0, r + dik, dd)])
    if oor:
        for s in (-1, 1):
            e = u + s * b / 2
            plaat(B, st, STEEN, *sorted((e, e + s * oor[0])), oor[1], oor[2], d + VLAK_BIJ + 0.006)


def afzaat(B, st, u0, u1, z0, z1, diep, mat=BAK):
    """Schuin gemetselde vensterbank: onderaan gelijk met de gevel, bovenaan tegen het kozijn."""
    B.vlak(mat, [st.p(u0, z0, 0.004), st.p(u1, z0, 0.004), st.p(u1, z1, -diep), st.p(u0, z1, -diep)])
    if fijn(B):
        for k in range(1, 4):          # de lagen op hun kant
            f = k / 4
            z, d = z0 + (z1 - z0) * f, 0.004 - (diep + 0.004) * f
            B.sdoos(st, mat, u0, u1, z - 0.012, z, d, d + 0.014)


def waterdorpel(B, st, u0, u1, z0, z1, uit=0.07):
    """Natuurstenen lekdorpel met een zware onderrand."""
    m = z0 + (z1 - z0) * 0.45
    B.hex(STEEN, [st.p(u0, m, -0.12), st.p(u1, m, -0.12), st.p(u1, z1, -0.12), st.p(u0, z1, -0.12)],
          [st.p(u0, m, uit), st.p(u1, m, uit), st.p(u1, z1 - 0.05, uit * 0.3), st.p(u0, z1 - 0.05, uit * 0.3)], rug=False)
    B.sdoos(st, STEEN, u0 - 0.03, u1 + 0.03, z0, m, -0.12, uit)


def liseen(B, st, u0, u1, z1, d, banden, plint, groef=None):
    """Liseen met speklagen op een gemetselde voet met afgeschuinde natuurstenen kap.

    plint = (onderkant, bovenkant van de kap, verbreding, uitsteek); groef = (breedte, onder, boven)."""
    if B.detail < 1:
        return
    p0, p1, br, uit = plint
    if groef and fijn(B):
        m, gb, g0, g1 = (u0 + u1) / 2, groef[0] / 2, groef[1], groef[2]
        for a, b, za, zb in ((u0, m - gb, p1, z1), (m + gb, u1, p1, z1), (m - gb, m + gb, p1, g0), (m - gb, m + gb, g1, z1)):
            B.sdoos(st, BAK, a, b, za, zb, 0, d)
        plaat(B, st, BAK, m - gb, m + gb, g0, g1, d - 0.06)
        plaat(B, st, STEEN, m - 0.16, m + 0.16, g0 - 0.02, g0 + 0.18, d + VLAK_BIJ + 0.004) if m - 0.16 > u0 else None
    else:
        B.sdoos(st, BAK, u0, u1, p1, z1, 0, d)
    for a, b in banden:
        if a >= p1 and b <= z1:
            if groef and fijn(B):
                B.sdoos(st, STEEN, u0 - 0.004, m - gb, a, b, 0, d + VLAK_BIJ)
                B.sdoos(st, STEEN, m + gb, u1 + 0.004, a, b, 0, d + VLAK_BIJ)
            else:
                B.sdoos(st, STEEN, u0 - 0.004, u1 + 0.004, a, b, 0, d + VLAK_BIJ)
    B.sdoos(st, BAK, u0 - br, u1 + br, 0, p0, 0, d + uit)
    B.hex(STEEN, [st.p(u0 - br, p0, 0), st.p(u1 + br, p0, 0), st.p(u1, p1, 0), st.p(u0, p1, 0)],
          [st.p(u0 - br, p0, d + uit), st.p(u1 + br, p0, d + uit), st.p(u1, p1, d + 0.004), st.p(u0, p1, d + 0.004)], rug=False)


def plint(B, st, u0, u1, z0, z1, uit=0.05, gaten=(), rooster=(), half=()):
    """Plint van de wand met een geprofileerde natuurstenen kap; gaten = (van, tot) van de deuren,
    half = (van, tot) van vensters waar alleen de schuine bovenkant van de kap onderbroken is."""
    if B.detail < 1:
        return

    def knip(stukken, weg):
        for a, b in weg:
            stukken = [s for p, q in stukken for s in ((p, min(q, a)), (max(p, b), q)) if s[1] - s[0] > 0.02]
        return stukken
    stukken = knip([(u0, u1)], gaten)
    for a, b in stukken:
        B.sdoos(st, BAK, a, b, 0, z0, 0, uit)
        m = (z0 + z1) / 2
        B.sdoos(st, STEEN, a, b, z0, m, 0, uit + 0.02)
        for a, b in knip([(a, b)], half):
            B.hex(STEEN, [st.p(a, m, 0), st.p(b, m, 0), st.p(b, z1, 0), st.p(a, z1, 0)],
                  [st.p(a, m, uit), st.p(b, m, uit), st.p(b, z1, 0.004), st.p(a, z1, 0.004)], rug=False)
    if B.detail < 2:
        return
    for u, b, za, zb, *vorm in rooster:
        kelderrooster(B, st, u, b, za, zb, uit, *vorm)


def kelderrooster(B, st, u, b, z0, z1, d, pijl=0.05, ring=0.11, staven=0):
    """Luchtrooster in de plint: gekruiste roeden (of een aantal staande staven) onder een klein natuurstenen boogje."""
    plaat(B, st, "roet", u - b / 2, u + b / 2, z0, z1, d + 0.004)
    boogring(B, st, u, b, z1 - pijl, pijl, ring, d, ((0.0, 1.0),))
    if not fijn(B):
        return
    for i in range(staven):
        x = u - b / 2 + b * (i + 0.5) / staven
        B.staaf(IJZER, st.p(x, z0, d + 0.014), st.p(x, z1 - pijl * (2 * (x - u) / b) ** 2, d + 0.014), 0.009, 4)
    if staven:
        return
    for k in range(-2, 3):
        for s in (-1, 1):
            a, e = (u - s * b / 2 + k * b / 4, z0), (u + s * b / 2 + k * b / 4, z1)
            p, q = _klem(a, e, u - b / 2, u + b / 2)
            if p:
                B.staaf(IJZER, st.p(*p, d + 0.014), st.p(*q, d + 0.014), 0.008, 3)


def _klem(a, b, u0, u1):
    """Knipt een schuine lijn op u0 en u1."""
    if abs(b[0] - a[0]) < 1e-9:
        return (a, b) if u0 <= a[0] <= u1 else (None, None)
    t = sorted(((u0 - a[0]) / (b[0] - a[0]), (u1 - a[0]) / (b[0] - a[0])))
    t0, t1 = max(0.0, t[0]), min(1.0, t[1])
    if t1 - t0 < 0.05:
        return None, None
    return tuple((a[0] + (b[0] - a[0]) * t_, a[1] + (b[1] - a[1]) * t_) for t_ in (t0, t1))


FRIES = (0.25, 0.165, 0.105, 0.045, 0.05)              # aanzet onder de bovenkant, pijl, kraagsteen, halve penant, ring


def fries(B, st, u0, u1, z, n, d):
    """Fries van n gelijke spitsboogjes op kraagsteentjes tussen twee lisenen, bovenkant op z (959-3214, 11x vergroot).

    Eén boogje is het patroon; het wordt n keer herhaald."""
    if B.detail < 2:
        if B.detail == 1:
            B.sdoos(st, BAK, u0, u1, z - 0.13, z, 0, d)
        return
    onder, pijl, kraag, half, ring = FRIES
    w = (u1 - u0) / n
    r = w / 2 - half
    zs = z - onder
    R = (pijl * pijl + r * r) / (2 * r)                # straal van de twee bogen die in de punt samenkomen
    seg = 4 if fijn(B) else 2
    top = math.acos((R - r) / R)

    def boog(e):
        """De linkerhelft van een boogje, van de aanzet naar de punt; e = zoveel erbuiten."""
        return [(R - r - (R + e) * math.cos(top * i / seg), (R + e) * math.sin(top * i / seg)) for i in range(seg + 1)]

    helft, buiten = boog(0), boog(ring)
    helft[-1] = (0.0, pijl)
    buiten[-1] = (0.0, math.sqrt((R + ring) ** 2 - (R - r) ** 2))
    bg = [(u, zs + v) for u, v in helft] + [(-u, zs + v) for u, v in helft[-2::-1]]
    bb = [(max(min(u, 0), -w / 2), min(z - 0.004, zs + v)) for u, v in buiten]
    bb += [(-u, v) for u, v in bb[-2::-1]]
    for k in range(n):
        uc = u0 + (k + 0.5) * w
        for (a, y), (c, x) in zip(bg, bg[1:]):
            B.vlak(BAK, [st.p(uc + a, y, d), st.p(uc + c, x, d), st.p(uc + c, z, d), st.p(uc + a, z, d)])
            B.vlak(BAK, [st.p(uc + a, y, d), st.p(uc + a, y, 0), st.p(uc + c, x, 0), st.p(uc + c, x, d)])
        if fijn(B):                                    # een lijstje om elk boogje
            for p, q, s, t in zip(bg, bg[1:], bb[1:], bb):
                B.vlak(BAK, [st.p(uc + u, y, d + 0.014) for u, y in (p, q, s, t)])
    for k in range(n + 1):
        uc = u0 + k * w
        a, b = max(u0, uc - half), min(u1, uc + half)
        plaat(B, st, BAK, a, b, zs, z, d)
        if fijn(B):
            B.sdoos(st, STEEN, a, b, zs - kraag, zs, 0, d * 0.95)
            continue
        e, y = d * 0.95, zs - kraag                    # webmodel: een wigvormig kraagsteentje, de helft van de driehoeken
        B.vlak(STEEN, [st.p(a, y, 0), st.p(b, y, 0), st.p(b, zs, e), st.p(a, zs, e)])
        B.vlak(STEEN, [st.p(a, y, 0), st.p(a, zs, e), st.p(a, zs, 0)])
        B.vlak(STEEN, [st.p(b, zs, e), st.p(b, y, 0), st.p(b, zs, 0)])


# ---------------------------------------------------------------- goten en lijsten

def goot(B, st, u0, u1, z, d, hoog=0.32, uit=0.12, kop=(0, 0)):
    """Bakgoot op een geprofileerde natuurstenen lijst; z = bovenkant, d = het vlak eronder."""
    a, b = u0 - kop[0], u1 + kop[1]
    B.sdoos(st, ZINK, a, b, z - hoog, z, d - 0.3, d + uit)
    if B.detail < 1:
        return
    B.sdoos(st, ZINK, a - 0.01, b + 0.01, z - 0.045, z + 0.012, d + uit - 0.03, d + uit + 0.03)
    lijst = ((0.0, 0.07, 0.09), (0.07, 0.12, 0.05), (0.12, 0.17, 0.02))
    for z0, z1, e in lijst if fijn(B) or B.detail < 2 else ((0.0, 0.07, 0.09), (0.07, 0.17, 0.04)):
        B.sdoos(st, STEEN, a, b, z - hoog - z1, z - hoog - z0, 0, d + e)


def tandlijst(B, st, u0, u1, r, d, begin=0.0):
    """De doorlopende lijst aan het perron, onder de goot van de lage kap (profiel: 959-3221 EE).

    r: profiel_m [[uitsteek, hoogte], ...] van onder naar boven, gemeten vanaf de voorkant van de lisenen (d), en
    tanden_m [onder, boven, uitsteek, hart op hart]. begin: zo ver van u0 begint de bovenste laag; de lagen eronder
    beginnen telkens iets later (959-3214)."""
    if B.detail < 1:
        return
    p = [(d + x, z) for x, z in r["profiel_m"]]
    muur, voor = min(x for x, _ in p), max(x for x, _ in p)
    if not fijn(B):                                    # in het webmodel alleen de grote sprongen
        p = [q for q, w in zip(p, [(-9, 0)] + p) if q in (p[0], p[-1]) or abs(q[0] - w[0]) > 0.03 or q[1] - w[1] > 0.1]

    def links(x):
        return u0 + begin + (1.6 * (voor - x) if begin else 0)
    for (xa, za), (xb, zb) in zip(p, p[1:]):
        a, b = links(xa), links(xb)
        B.vlak(STEEN, [st.p(a, za, xa), st.p(u1, za, xa), st.p(u1, zb, xb), st.p(b, zb, xb)])
        if begin and zb > za:
            B.vlak(STEEN, [st.p(a, za, xa), st.p(b, zb, xb), st.p(b, zb, muur), st.p(a, za, muur)])
    B.vlak(STEEN, ([st.p(u1, z, x) for x, z in p] + [st.p(u1, p[-1][1], muur)])[::-1])
    z0, z1, uit, hoh = r["tanden_m"]
    if begin:                                          # het blok op de hoek, gelijk met de liseen
        B.sdoos(st, BAK, u0, links(d), z0, p[-1][1], 0, d)
    if not fijn(B):
        return
    a0, e = links(d + uit) + 0.02, d + uit
    n = round((u1 - a0) / hoh)
    w = (u1 - a0) / n
    for k in range(n):
        a = a0 + (k + 0.25) * w
        plaat(B, st, STEEN, a, a + w / 2, z0, z1, e)
        B.vlak(STEEN, [st.p(a, z0, d - 0.01), st.p(a + w / 2, z0, d - 0.01), st.p(a + w / 2, z0, e), st.p(a, z0, e)])
        for x, y in ((a, 1), (a + w / 2, -1)):
            v = [st.p(x, z0, d - 0.01), st.p(x, z0, e), st.p(x, z1, e), st.p(x, z1, d - 0.01)]
            B.vlak(STEEN, v if y > 0 else v[::-1])


def _uitgetrokken(B, st, mat, u, b, p):
    """Een profiel p [(uitsteek, hoogte), ...] van onder naar boven, uitgetrokken over de breedte b, met de zijkanten."""
    a, e = u - b / 2, u + b / 2
    for (d0, za), (d1, zb) in zip(p, p[1:]):
        B.vlak(mat, [st.p(a, za, d0), st.p(e, za, d0), st.p(e, zb, d1), st.p(a, zb, d1)])
    muur = p[0][0]
    for x, om in ((a, True), (e, False)):
        v = [st.p(x, z, dd) for dd, z in p] + [st.p(x, p[-1][1], muur)]
        B.vlak(mat, v if om else v[::-1])


def wandconsole(B, st, u, r, d):
    """Wandconsole onder een ligger van de lage kap (959-3221 EE; voorkant 959-3213 en 959-3214).

    De liseen loopt door de tandlijst heen en krijgt daar een kapiteel (kapiteel_m); daarop ligt het blok waar de
    ijzeren ligger van de kap in steekt en ervoor hangt de console met de krul (profiel_m). De ligger zelf hoort bij
    de kap (C1.4). Uitsteek vanaf de voorkant van de lisenen (d)."""
    if B.detail < 1:
        return
    grof = 1 if fijn(B) else 2

    def dunner(p):
        return p if grof == 1 else p[:1] + p[2:-1:grof] + p[-1:]
    kap = [(d, r["kapiteel_m"][0][1])] + [(d + x, z) for x, z in dunner(r["kapiteel_m"])] + [(d + r["kapiteel_m"][-1][0], r["boven_m"])]
    _uitgetrokken(B, st, STEEN, u, r["kapiteel_breed_m"], kap)
    con = [(d, r["profiel_m"][0][1])] + [(d + x, z) for x, z in dunner(r["profiel_m"])]
    b = r["breed_m"]
    _uitgetrokken(B, st, STEEN, u, b, con)
    x0, z0, x1 = r["krul_m"][0], r["krul_m"][1], r["profiel_m"][-1][0]
    B.vlak(STEEN, [st.p(u - b / 2, con[-1][1], d + r["kapiteel_m"][-1][0]), st.p(u + b / 2, con[-1][1], d + r["kapiteel_m"][-1][0]),
                   st.p(u + b / 2, con[-1][1], d + x1), st.p(u - b / 2, con[-1][1], d + x1)][::-1])
    if not fijn(B):
        return
    n = 26                                             # de krul: een band die in anderhalve slag naar het oog draait
    for kant in (-1, 1):
        x = u + kant * b / 2
        lus = []
        for k in range(n + 1):
            f = k / n
            ho, ra = math.pi * (0.5 + 3 * f), r["krul_m"][2] * (1 - 0.72 * f)
            lus.append((ra * math.cos(ho), ra * math.sin(ho), 0.016 * (1 - 0.4 * f)))
        for (ax, az, aw), (bx, bz, bw) in zip(lus, lus[1:]):
            la, lb = math.hypot(ax, az), math.hypot(bx, bz)
            q = [(ax, az), (bx, bz), (bx * (1 - bw / lb), bz * (1 - bw / lb)), (ax * (1 - aw / la), az * (1 - aw / la))]
            v = [st.p(x + kant * 0.012, z0 + zz, d + x0 + xx) for xx, zz in q]
            B.vlak(STEEN, v if kant > 0 else v[::-1])
        oog = [st.p(x + kant * 0.016, z0 + 0.02 * math.sin(math.pi * k / 4), d + x0 + 0.02 * math.cos(math.pi * k / 4)) for k in range(8)]
        B.vlak(STEEN, oog if kant > 0 else oog[::-1])


def console(B, st, u, b, z0, z1, d, uit=0.28):
    """Natuurstenen console met een krul, onder een ligger van de kap (959-3221 EE)."""
    if B.detail < 1:
        return
    h = z1 - z0
    prof = [(0, 0), (0.10, 0.02), (0.22, 0.16), (0.34, 0.2), (0.44, 0.36), (0.72, 0.42), (0.95, 0.58), (1.0, 0.74), (0.93, 0.88), (0.8, 0.92), (0.8, 1.0)]
    if not fijn(B):
        prof = prof[::2] + [prof[-1]]
    p = [(d + uit * x, z0 + h * y) for x, y in prof]
    a, e = u - b / 2, u + b / 2
    for (d0, za), (d1, zb) in zip(p, p[1:]):
        B.vlak(STEEN, [st.p(a, za, d0), st.p(e, za, d0), st.p(e, zb, d1), st.p(a, zb, d1)])
    for x, om in ((a, True), (e, False)):
        v = [st.p(x, z, dd) for dd, z in p] + [st.p(x, z1, d)]
        B.vlak(STEEN, v if om else v[::-1])
        if fijn(B):                                   # het oog van de krul
            o = [st.p(x + (-0.012 if om else 0.012), z0 + h * 0.72 + 0.055 * math.sin(math.pi * k / 4), d + uit * 0.72 + 0.055 * math.cos(math.pi * k / 4)) for k in range(8)]
            B.vlak(STEEN, o if om else o[::-1])


# ---------------------------------------------------------------- vensters en deuren

def donker(B, st, u, b, z0, z1, d):
    """Een zwart vlak achter het glas: binnen is nog niets gebouwd."""
    plaat(B, st, "roet", u - b / 2, u + b / 2, z0, z1, d)


def kruisvenster(v, u, r, banden=()):
    """Kruiskozijn onder een segmentboog, met een gemetseld boogveld en een schuine bank.

    r: breedte, geboorte, boog, ring, oor, kozijn [onder, tussendorpel, boven], bank."""
    B, st = v.B, v.st
    b, z, h = r["breedte_m"], r["geboorte_m"], r["boog_m"]
    onder, tussen, boven = r["kozijn_m"]
    bank = r["bank_m"]
    diep = 0.20
    n = v.verdiep(gat(u, b, bank, z, h, diep))
    kb = b - 2 * r["negge_m"]
    n.opening(gat(u, kb, onder, boven, 0, 0.06, "glas", HOUT), lambda: _kruis(B, n.st, u, kb, onder, tussen, boven, *r["hout_m"]))

    def na():
        boogring(B, st, u, b, z, h, r["ring_m"], oor=r["oor_m"])
        afzaat(B, st, u - b / 2, u + b / 2, bank, onder, diep)
        B.sdoos(n.st, STEEN, u - b / 2, u + b / 2, boven, boven + 0.15, 0, 0.03)       # latei onder het boogveld
        if B.detail >= 2:
            for s in (-1, 1):                          # neuten onder de negge
                e = u + s * b / 2
                plaat(B, st, STEEN, *sorted((e, e + s * 0.12)), bank + 0.16, bank + 0.37, VLAK_BIJ + 0.006)
                B.sdoos(st, BAK, e, e - s * r["negge_m"] * 0.5, onder, z, -diep, -0.07)   # de sponning in de negge
    v.na.append(na)


def _kruis(B, st, u, b, onder, tussen, boven, k, raam, half):
    """Kozijn met stijl, tussendorpel en vier ramen. k = kozijnhout, raam = raamhout, half = halve middenstijl."""
    donker(B, st, u, b, onder, boven, -0.3)
    e0, e1 = u - b / 2, u + b / 2
    for a, c, za, zb in ((e0, e0 + k, onder, boven), (e1 - k, e1, onder, boven), (e0 + k, e1 - k, onder, onder + k),
                         (e0 + k, e1 - k, boven - k, boven), (u - half, u + half, onder + k, boven - k)):
        B.sdoos(st, HOUT, a, c, za, zb, -0.06, 0.02)
    B.sdoos(st, HOUT, e0, e1, tussen - 0.05, tussen + 0.05, -0.06, 0.05)
    if not fijn(B):
        return
    for a, c in ((e0 + k, u - half), (u + half, e1 - k)):
        for za, zb in ((onder + k, tussen - 0.05), (tussen + 0.05, boven - k)):
            for x0, x1, y0, y1 in ((a, a + raam, za, zb), (c - raam, c, za, zb), (a + raam, c - raam, za, za + raam), (a + raam, c - raam, zb - raam, zb)):
                B.sdoos(st, HOUT, x0, x1, y0, y1, -0.06, -0.025)


def tralies(B, st, u, b, z0, z1, n, dwars):
    """IJzeren hek voor het glas: getordeerde staven met lelies aan beide einden."""
    if B.detail < 2:
        return
    for k in range(n):
        x = u - b / 2 + b * (k + 0.5) / n
        B.staaf(IJZER, st.p(x, z0 + 0.06, 0), st.p(x, z1 - 0.06, 0), 0.016, 4)
        if not fijn(B):
            continue
        for z, s in ((z0 + 0.02, 1), (z1 - 0.02, -1)):                 # punt en twee bladen
            B.vlak(IJZER, [st.p(x, z, 0.012), st.p(x + 0.035, z + s * 0.05, 0.012), st.p(x, z + s * 0.12, 0.012), st.p(x - 0.035, z + s * 0.05, 0.012)][:: s])
            for t in (-1, 1):
                B.staaf(IJZER, st.p(x, z + s * 0.1, 0.004), st.p(x + t * 0.05, z + s * 0.045, 0.004), 0.009, 3)
        m = max(3, round((z1 - z0) / 0.16))                            # de tordering, als schuine ribben
        for i in range(m):
            z = z0 + 0.14 + (z1 - z0 - 0.28) * (i + 0.5) / m
            B.staaf(IJZER, st.p(x - 0.02, z - 0.035, 0.014), st.p(x + 0.02, z + 0.035, 0.014), 0.008, 3)
    for z in dwars:
        B.sdoos(st, IJZER, u - b / 2, u + b / 2, z - 0.014, z + 0.014, -0.02, 0.006)


def groepslicht(v, u, g, tralie=None):
    """Drie lichten onder één ontlastingsboog, op een gezamenlijke dorpel.

    g: breedte, geboorte, boog, ring, oor, dorpel [onder, boven, breedte], lichten [[midden, breedte, onder, geboorte, boog], ...]"""
    B, st = v.B, v.st
    b, z, h = g["breedte_m"], g["geboorte_m"], g["boog_m"]
    d0, d1, db = g["dorpel_m"]
    n = v.verdiep(gat(u, b, d1, z, h, 0.13))
    lichten = [(u + m, br, za, zb, hb) for m, br, za, zb, hb in g["lichten_m"]]
    for m, br, za, zb, hb in lichten:
        n.opening(gat(m, br, za, zb, hb, 0.14, "glas", STEEN))

    def na():
        if g.get("ring_m"):
            boogring(B, st, u, b, z, h, g["ring_m"], oor=g.get("oor_m"))
        waterdorpel(B, st, u - db / 2, u + db / 2, d0, d1 + 0.02)
        for m, br, za, zb, hb in lichten:
            donker(B, n.st, m, br, za, zb + hb, -0.3)
            boogring(B, n.st, m, br, zb, hb, 0.09, blokken=DRIE)
            if B.detail >= 2:
                afzaat(B, n.st, m - br / 2, m + br / 2, d1, za, 0.12, STEEN)
            if tralie and B.detail >= 2:
                s = verdiept(n.st, 0.05)
                tralies(B, s, m, br, za, zb + hb * 0.5, tralie, [za + 0.22, (za + zb) / 2 + 0.06, zb - 0.08])
        if B.detail < 2:
            return
        # stijlen: natuursteen met neut, tussenblok en aanzet
        for (m0, b0, za, zb0, _), (m1, b1, _, zb1, _) in zip(lichten, lichten[1:]):
            a, c, t = m0 + b0 / 2, m1 - b1 / 2, max(zb0, zb1)
            for y0, y1 in ((d1, za + 0.1), ((za + t) / 2 + 0.05, (za + t) / 2 + 0.25), (min(zb0, zb1) - 0.02, t + 0.12)):
                plaat(B, n.st, STEEN, a, c, y0, y1, VLAK_BIJ + 0.004)
            if fijn(B):                                # kraal midden op de stijl
                B.staaf(STEEN, n.st.p((a + c) / 2, za + 0.1, 0.0), n.st.p((a + c) / 2, min(zb0, zb1), 0.0), (c - a) * 0.2, 6)
    v.na.append(na)
    return n


def _deurvlak(B, st, u, b, z0, z1, h, panelen, mat=DEUR):
    """Een deur als raamwerk: een wand met de panelen als verdiepte velden, op maat van de boog."""
    w = Vlak(B, st, u - b / 2, u + b / 2, z0, z1 + h, (), [boogvorm(u, b, z0, z1, h, bogen(B))] if h else None, mat)
    for a, c, za, zb in panelen:
        w.opening(gat((a + c) / 2, c - a, za, zb, 0, 0.035, mat, mat))
    w.maak()


def deur(v, u, r, soort="dubbel", drempel=None):
    """Deur onder een segmentboog. r: breedte, blad (breedte), geboorte, boog, ring, oor, regels.

    soort: dubbel (twee paneeldeuren), enkel, planken (opgeklampt, met schoren), laad (twee zware laaddeuren met
    kruisende schoren), open (doorgang) of blind."""
    B, st = v.B, v.st
    b, z, h = r["breedte_m"], r["geboorte_m"], r["boog_m"]
    z0 = r["drempel_m"] if drempel is None else drempel
    bl = r["blad_m"]
    diep = 0.02 if soort == "blind" else 0.16
    if soort == "blind":
        v.opening(gat(u, b, z0, z, h, 0.10, BAK))
        v.na.append(lambda: boogring(B, st, u, b, z, h, r["ring_m"], oor=r["oor_m"]))
        return
    n = v.verdiep(gat(u, b, z0, z, h, diep, dagkant=BAK))
    hb = r.get("blad_boog_m", h * bl / b)
    zb = z + (h - hb) * 0.35 if soort != "enkel" else z
    n.opening(gat(u, bl, z0, zb, hb, 0.07, OPEN, HOUT if soort != "open" else BAK))

    def na():
        boogring(B, st, u, b, z, h, r["ring_m"], oor=r["oor_m"])
        if B.detail >= 2:
            for s in (-1, 1):                          # de negge heeft een sprong: een tweede kant
                e = u + s * b / 2
                B.sdoos(st, BAK, e, e - s * (b - bl) / 4, z0, z - 0.02, -diep, -0.07)
        if soort == "open":
            return
        ds = verdiept(st, diep + 0.07)
        B.sdoos(st, HARD, u - bl / 2, u + bl / 2, z0 - 0.12, z0 + 0.03, -diep - 0.1, 0.02)
        if soort == "planken":
            _plankdeur(B, ds, u, bl, z0 + 0.03, zb, hb, r["regels_m"])
        elif soort == "laad":
            _laaddeur(B, ds, u, bl, z0 + 0.03, zb, hb, r)
        else:
            _paneeldeur(B, ds, u, bl, z0 + 0.03, zb, hb, r["regels_m"], soort == "dubbel", *([r["panelen"]] if "panelen" in r else []))
    v.na.append(na)


def _paneeldeur(B, st, u, b, z0, z, h, r, dubbel, kol=((0.19, 0.48), (0.56, 0.86))):
    """r = [paneel onder, idem boven, lichtpaneel onder, tussenroede, top buiten, top binnen];
    kol = de twee kolommen panelen per blad, vanaf het midden als deel van de bladbreedte."""
    p = []
    if dubbel:
        half = b / 2
        for s in (-1, 1):
            for (f0, f1), top in zip(kol, (r[5], r[4])):
                a, c = sorted((u + s * half * f0, u + s * half * f1))
                p += [(a, c, r[0], r[1]), (a, c, r[2], r[3] - 0.012), (a, c, r[3] + 0.012, top)]
    else:                                              # enkele deur: drie panelen naast elkaar, het middelste hoger
        for f0, f1, top in ((-0.74, -0.32, r[4]), (-0.2, 0.2, r[5]), (0.32, 0.74, r[4])):
            a, c = u + b / 2 * f0, u + b / 2 * f1
            p += [(a, c, r[0], r[1]), (a, c, r[2], r[3] - 0.012), (a, c, r[3] + 0.012, top)]
    _deurvlak(B, st, u, b, z0, z, h, p if B.detail >= 2 else ())
    if dubbel:
        B.sdoos(st, DEUR, u - 0.03, u + 0.03, z0, z + h * 0.96, 0, 0.03)
    if fijn(B):
        g = u + (0.055 if dubbel else b * 0.42)
        B.staaf("uurkoper", st.p(g, r[1] + 0.03, 0.045), st.p(g, r[1] + 0.19, 0.045), 0.012, 6)
        for q in p:                                    # een lijst om elk paneel
            a, c, za, zb = q
            for x0, x1, y0, y1 in ((a, a + 0.018, za, zb), (c - 0.018, c, za, zb), (a, c, zb - 0.018, zb)):
                B.sdoos(st, DEUR, x0, x1, y0, y1, -0.03, 0.008)


def _plankdeur(B, st, u, b, z0, z, h, r):
    """Opgeklampte deur: per blad een raam met staande delen, een regel en een schoor.

    r = [onderkant van het onderste veld, regel onder, regel boven]."""
    w = b / 2 - 0.13
    v = Vlak(B, st, u - b / 2, u + b / 2, z0, z + h, (), [boogvorm(u, b, z0, z, h, bogen(B))] if h else None, DEUR)
    velden = [(r[0], r[1], 0.0), (r[2], z - 0.06, h * 0.62)]
    for za, zb, hh in velden:
        v.opening(gat(u, 2 * w, za, zb, hh, 0.035, DEUR, DEUR))
    v.maak()
    B.sdoos(st, DEUR, u - 0.08, u + 0.08, z0, z + h * 0.7, -0.035, 0.001)       # de twee middenstijlen
    B.sdoos(st, DEUR, u - 0.035, u + 0.035, z0, z + h * 0.96, 0, 0.03)
    if B.detail < 2:
        return
    if fijn(B):
        for za, zb, hh in velden:
            for s in (-1, 1):
                for i in range(1, 5):
                    x = u + s * (0.08 + (w - 0.08) * i / 5)
                    B.sdoos(st, "roet", x - 0.006, x + 0.006, za, zb + hh * (1 - ((x - u) / w) ** 2), -0.034, -0.031)
    for s in (-1, 1):                                  # de schoor loopt van onder buiten naar boven binnen
        q0, q1 = (u + s * (w - 0.03), r[0]), (u + s * 0.12, z - 0.02)
        L = math.hypot(q1[0] - q0[0], q1[1] - q0[1])
        nx, nz = (q1[1] - q0[1]) / L * 0.045, -(q1[0] - q0[0]) / L * 0.045
        vier = [(q0[0] - nx, q0[1] - nz), (q0[0] + nx, q0[1] + nz), (q1[0] + nx, q1[1] + nz), (q1[0] - nx, q1[1] - nz)]
        B.hex(DEUR, [st.p(x, y, -0.03) for x, y in vier], [st.p(x, y, 0.006) for x, y in vier], rug=False)


def _knip_veelhoek(p, rand):
    """Deel van de bolle veelhoek p dat binnen de bolle veelhoek rand ligt (beide tegen de klok in)."""
    for (ax, ay), (bx, by) in zip(rand, rand[1:] + rand[:1]):
        def kant(q):
            return (bx - ax) * (q[1] - ay) - (by - ay) * (q[0] - ax)
        uit = []
        for q0, q1 in zip(p, p[1:] + p[:1]):
            k0, k1 = kant(q0), kant(q1)
            if k0 >= 0:
                uit.append(q0)
            if k0 * k1 < 0:
                t = k0 / (k0 - k1)
                uit.append((q0[0] + (q1[0] - q0[0]) * t, q0[1] + (q1[1] - q0[1]) * t))
        p = uit
        if len(p) < 3:
            return []
    return p


def _laaddeur(B, st, u, b, z0, z, h, r):
    """Twee zware deuren van de bestelgoederen: per blad twee kolommen van drie vakken met staande delen. Drie evenwijdige
    schoren per blad lopen door alle vakken heen, van de buitenstijl omhoog naar het midden (959-3213, 8x vergroot).

    r: kolommen [[van, tot], ...] vanaf het midden, rijen [[onder, boven], ...] (de bovenste met twee hoogten: buiten, binnen),
    schoor [hoogte van de onderste op de binnenkant van de buitenste kolom, stijging per meter, onderlinge afstand, breedte]."""
    kol, rij = r["kolommen_m"], r["rijen_m"]
    vakken = []
    for s in (-1, 1):
        for i, (a, c) in enumerate(kol):
            for q in rij:
                top = q[1] if len(q) == 2 else q[1:]
                lo, hi = (top, top) if len(q) == 2 else ((top[0] + (top[1] - top[0]) * (kol[-1][1] - x) / (kol[-1][1] - kol[0][0])) for x in (c, a))
                vakken.append((s, a, c, max(q[0], z0 + 0.05), lo, hi))
    _deurvlak(B, st, u, b, z0, z, h, [(*sorted((u + s * a, u + s * c)), y0, max(lo, hi)) for s, a, c, y0, lo, hi in vakken] if B.detail >= 2 else ())
    B.sdoos(st, DEUR, u - 0.045, u + 0.045, z0, z + h * 0.96, 0, 0.035)
    if B.detail < 2:
        return
    m0, helling, afstand, dik = r["schoor_m"]
    for s, a, c, y0, lo, hi in vakken:
        om = [(u + s * a, y0), (u + s * c, y0), (u + s * c, lo), (u + s * a, hi)]
        om = om if s > 0 else om[::-1]
        if hi - lo > 0.005:                            # de schuine bovenkant van het bovenste vak
            w = [st.p(u + s * c, lo, 0.0), st.p(u + s * c, hi, 0.0), st.p(u + s * a, hi, 0.0)]
            B.vlak(DEUR, w if s > 0 else w[::-1])
        for k in range(-3, 6):
            y = [m0 + k * afstand - helling * (x - kol[-1][1]) for x in (a, c)]
            p = [(u + s * a, y[0] - dik), (u + s * c, y[1] - dik), (u + s * c, y[1] + dik), (u + s * a, y[0] + dik)]
            p = _knip_veelhoek(p if s > 0 else p[::-1], om)
            if not p:
                continue
            B.vlak(DEUR, [st.p(x, q, -0.004) for x, q in p])
            if fijn(B):
                for q0, q1 in zip(p, p[1:] + p[:1]):
                    if abs(q0[0] - q1[0]) > 0.01 and abs(q0[1] - q1[1]) > 0.02:       # alleen de schuine kanten
                        B.vlak(DEUR, [st.p(*q0, -0.004), st.p(*q0, -0.035), st.p(*q1, -0.035), st.p(*q1, -0.004)])
        if fijn(B):
            for i in (1, 2):
                x = a + (c - a) * i / 3
                B.sdoos(st, "roet", u + s * x - 0.006, u + s * x + 0.006, y0, lo + (hi - lo) * (c - x) / (c - a), -0.034, -0.031)


# ---------------------------------------------------------------- ankers en krullen

def lint(B, st, mat, punten, b, d):
    """Plat bandijzer langs een lijn in het gevelvlak."""
    for i, ((ua, za), (ub, zb)) in enumerate(zip(punten, punten[1:])):
        L = math.hypot(ub - ua, zb - za)
        if L < 1e-6:
            continue
        nu, nz = -(zb - za) / L * b / 2, (ub - ua) / L * b / 2
        B.vlak(mat, [st.p(ua - nu, za - nz, d), st.p(ub - nu, zb - nz, d), st.p(ub + nu, zb + nz, d), st.p(ua + nu, za + nz, d)])


def spiraal(u, z, s, om, r, n=8, draai=1.35, begin=0.0):
    """Punten van een krul die vanaf (u, z) naar kant s wegloopt; om = +1 omhoog, -1 omlaag."""
    p = []
    for i in range(n + 1):
        t = i / n
        w = begin + math.pi * draai * t
        q = r * (1 - 0.62 * t)
        p.append((u + s * (r - q * math.cos(w)), z + om * q * math.sin(w)))
    return p


def blad(B, st, u, z, hoek, r, d):
    """Drielobbig blad op het einde van een krul."""
    for k, q in ((-1, 0.85), (0, 1.0), (1, 0.85)):
        w = hoek + k * 0.95
        lint(B, st, IJZER, [(u, z), (u + q * r * math.cos(w), z + q * r * math.sin(w))], 0.034, d)


def sieranker(B, st, u, z, d, s=1.0):
    """Muuranker (959-3214, op alle lisenen en trappen, nagetekend van de 14x vergroting): een staaf met een kop, een boog met
    twee koorden, aan de einden een knop met drie bolletjes en een haak omlaag, een ruit op hoogte z en onderaan een lelie."""
    if B.detail < 2:
        return
    e, net = d + 0.03, fijn(B)

    def p(x, y, dd=0.0):
        return st.p(u + x * s, z + y * s, e + dd)

    def lijn(b, *q):
        lint(B, st, IJZER, [(u + x * s, z + y * s) for x, y in q], b * s, e)

    B.vlak(IJZER, [p(-0.012, 0.33), p(0.012, 0.33), p(0.036, 0.44), p(-0.036, 0.44)])
    lijn(0.026, (0, -0.43), (0, 0.34))
    B.vlak(IJZER, [p(-0.034, 0, .004), p(0, -0.055, .004), p(0.034, 0, .004), p(0, 0.055, .004)])
    if net:
        B.vlak(IJZER, [p(-0.028, -0.325, .004), p(0, -0.36, .004), p(0.028, -0.325, .004), p(0, -0.29, .004)])
    for t in (-1, 1):
        a = (t * 0.145, 0.198)
        lijn(0.026, *([(0, 0.257), (t * 0.05, 0.25), (t * 0.10, 0.23), a] if net else [(0, 0.257), a]))
        lijn(0.018, a, (0, 0.098))
        for x, y in ((0.137, 0.30), (0.228, 0.302), (0.20, 0.226)):           # de knop met drie bolletjes
            lijn(0.022 if net else 0.036, (t * 0.148, 0.205), (t * x, y))
            if net:
                B.vlak(IJZER, [p(t * x + 0.023 * math.cos(math.pi * k / 3), y + 0.023 * math.sin(math.pi * k / 3), .003) for k in range(6)])
        lijn(0.036, (t * 0.14, 0.19), (t * 0.215, 0.112), (t * 0.152, 0.04))   # de haak
        lijn(0.034, (0, -0.15), (t * 0.095, -0.232))                           # de lelie
        if net:
            B.vlak(IJZER, [p(t * 0.085 + 0.034 * math.cos(math.pi * k / 3), -0.232 + 0.028 * math.sin(math.pi * k / 3), .003) for k in range(6)])
            lint(B, st, IJZER, spiraal(u + t * 0.02 * s, z + 0.19 * s, t, 1, 0.03 * s, 5, 1.6), 0.014, e)


def rozet(B, st, u, z, r, d):
    """Muuranker als wiel met acht spaken in de top van de pakketpost: boven een speer, onder een lelie, opzij vier bladen."""
    if B.detail < 2:
        return
    e = d + 0.035
    n = 24 if fijn(B) else 12
    for k in range(n):
        a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        B.vlak(IJZER, [st.p(u + q * math.cos(w), z + q * math.sin(w), e) for q, w in ((r * 0.82, b), (r * 0.82, a), (r, a), (r, b))])
    B.vlak(IJZER, [st.p(u + 0.05 * math.cos(math.pi * k / 4), z + 0.05 * math.sin(math.pi * k / 4), e + .006) for k in range(8)])
    for k in range(8):
        w = math.pi * k / 4
        lint(B, st, IJZER, [(u, z), (u + r * 0.85 * math.cos(w), z + r * 0.85 * math.sin(w))], 0.028, e + .003)
        if fijn(B):                                    # bladen tussen de spaken
            q = w + math.pi / 8
            blad(B, st, u + r * 0.45 * math.cos(q), z + r * 0.45 * math.sin(q), q, r * 0.24, e)
    lint(B, st, IJZER, [(u, z + r), (u, z + r * 1.75)], 0.03, e)
    B.vlak(IJZER, [st.p(u - 0.035, z + r * 1.8, e), st.p(u, z + r * 1.6, e), st.p(u + 0.035, z + r * 1.8, e), st.p(u, z + r * 2.15, e)])
    lint(B, st, IJZER, [(u, z - r), (u, z - r * 2.4)], 0.03, e)
    for t in (-1, 1):
        lint(B, st, IJZER, [(u, z + r * 1.2), (u + t * 0.055, z + r * 1.28), (u + t * 0.095, z + r * 1.42), (u + t * 0.07, z + r * 1.52)], 0.028, e)
        lint(B, st, IJZER, [(u, z - r * 1.45), (u + t * 0.06, z - r * 1.58), (u + t * 0.1, z - r * 1.8), (u + t * 0.05, z - r * 1.95)], 0.03, e)
        for s in (-1, 1):
            w = s * 0.6
            blad(B, st, u + t * r * 1.05 * math.cos(w), z + r * 1.05 * math.sin(w), w if t > 0 else math.pi - w, 0.14, e)


def wielanker(B, st, u, z, r, d, arm=0.37):
    """Muuranker als wiel in de top van het bestelgoederengebouw (959-3213, 12x vergroot): een staaf en een dwarsstang met in
    elk kwart een krul, boven een speer met twee bolletjes, onder twee bladen en een lelie; arm = halve lengte van de dwarsstang."""
    if B.detail < 2:
        return
    e, net = d + 0.035, fijn(B)
    n = 24 if net else 10
    for k in range(n):
        a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        B.vlak(IJZER, [st.p(u + q * math.cos(w), z + q * math.sin(w), e) for q, w in ((r - 0.028, b), (r - 0.028, a), (r, a), (r, b))])

    def lijn(b, *q):
        lint(B, st, IJZER, [(u + x, z + y) for x, y in q], b, e + .003)

    def bol(x, y, s=0.028):
        B.vlak(IJZER, [st.p(u + x + s * math.cos(math.pi * k / 4), z + y + s * math.sin(math.pi * k / 4), e + .005) for k in range(8)])
    lijn(0.034, (0, -0.56), (0, 0.42))
    lijn(0.034, (-max(arm - 0.07, r), 0), (max(arm - 0.07, r), 0))
    B.vlak(IJZER, [st.p(u + x, z + y, e + .004) for x, y in ((0, 0.40), (0.045, 0.485), (0, 0.53), (-0.045, 0.485))])
    for t in (-1, 1):
        lijn(0.028, (0, 0.31), (t * 0.10, 0.35))
        lijn(0.030, (0, -0.38), (t * 0.055, -0.36), (t * 0.09, -0.27))
        lijn(0.034, (0, -0.52), (t * 0.075, -0.585))
        if net:
            bol(t * 0.105, 0.36)
            bol(t * 0.075, -0.585)
            for s in (-1, 1):                          # een krul in elk kwart
                lint(B, st, IJZER, spiraal(u + t * 0.02, z + s * r * 0.45, t, s, r * 0.36, 7, 1.5), 0.02, e + .001)
        if arm > r:
            for s in (-1, 1):
                lijn(0.028, (t * (arm - 0.09), 0), (t * (arm - 0.02), s * 0.03), (t * arm, s * 0.085), (t * (arm - 0.05), s * 0.115))


# ---------------------------------------------------------------- trapgevel

def gestapeld(B, st, mat, u0, u1, d0, d1, rijen):
    """Rechthoekige zuil met een profiel: rijen (uitsteek, hoogte) van onder naar boven."""
    def r(e, z):
        return [st.p(u0 - e, z, d1 + e), st.p(u1 + e, z, d1 + e), st.p(u1 + e, z, d0 - e), st.p(u0 - e, z, d0 - e)]
    for (e0, z0), (e1, z1) in zip(rijen, rijen[1:]):
        a, b = r(e0, z0), r(e1, z1)
        for i in range(4):
            j = (i + 1) % 4
            B.vlak(mat, [a[i], a[j], b[j], b[i]])
    B.vlak(mat, r(*rijen[-1]))


def achtkant(B, st, mat, u0, u1, d0, d1, afk, rijen, deksel=True):
    """Zuil met afgeschuinde hoeken. afk = (langs de gevel, in de diepte); rijen als bij gestapeld."""
    au, ad = afk

    def r(e, z):
        a, b, c, d = u0 - e, u1 + e, d0 - e, d1 + e
        f = 0.41 * e
        p, q = au + f, ad + f
        return [st.p(x, z, y) for x, y in ((a + p, d), (b - p, d), (b, d - q), (b, c + q), (b - p, c), (a + p, c), (a, c + q), (a, d - q))]
    for (e0, z0), (e1, z1) in zip(rijen, rijen[1:]):
        a, b = r(e0, z0), r(e1, z1)
        for i in range(8):
            j = (i + 1) % 8
            B.vlak(mat, [a[i], a[j], b[j], b[i]])
    if deksel:
        B.vlak(mat, r(*rijen[-1]))


def afschuiningsblok(B, st, mat, u0, u1, d0, d1, afk, z0, z1, hoog):
    """Natuurstenen blok waarin een vierkante zuil overgaat in een achtkant: op elke hoek een kleine piramide."""
    au, ad = afk
    m = z1 - hoog
    gestapeld(B, st, mat, u0, u1, d0, d1, [(0, z0), (0, m)])
    achtkant(B, st, mat, u0, u1, d0, d1, afk, [(0, m), (0, z1)], deksel=False)
    for u, d, su, sd in ((u0, d1, 1, -1), (u1, d1, -1, -1), (u1, d0, -1, 1), (u0, d0, 1, 1)):
        a, h, c, top = st.p(u, m, d + sd * ad), st.p(u, m, d), st.p(u + su * au, m, d), st.p(u + su * au / 2, z1, d + sd * ad / 2)
        for w in ((a, h, top), (h, c, top)):
            B.vlak(mat, w if su * sd < 0 else w[::-1])


def pinakel(B, st, u0, u1, z0, kap, top, d0, d1):
    """Gemetseld torentje met een natuurstenen kap: zware onderrand, ingezwenkte hals, dekplaat."""
    gestapeld(B, st, BAK, u0, u1, d0, d1, [(0, z0), (0, kap)])
    h = top - kap
    if fijn(B):
        r = [(0.0, kap), (0.05, kap + h * 0.05), (0.05, kap + h * 0.18), (0.022, kap + h * 0.34), (-0.004, kap + h * 0.6), (-0.004, kap + h * 0.8), (0.03, kap + h * 0.86), (0.03, top)]
    else:
        r = [(0.045, kap), (0.045, kap + h * 0.18), (0.0, kap + h * 0.7), (0.03, top)]
    gestapeld(B, st, STEEN, u0, u1, d0, d1, r)


def deklijst(B, st, p0, p1, dik, d0, d1):
    """Schuine natuurstenen deklijst: p0 onder, p1 boven, op de rand van de gevel."""
    du, dz = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(du, dz)
    s = -1 if du < 0 else 1                            # de lijst ligt binnen de lijn: de lijn is de buitenrand
    nu, nz = s * dz / L * dik, -s * du / L * dik
    v = [p0, p1, (p1[0] + nu, p1[1] + nz), (p0[0] + nu, p0[1] + nz)]
    if (v[1][0] - v[0][0]) * (v[2][1] - v[1][1]) - (v[1][1] - v[0][1]) * (v[2][0] - v[1][0]) < 0:
        v = v[::-1]
    B.hex(STEEN, [st.p(a, z, d0) for a, z in v], [st.p(a, z, d1) for a, z in v], rug=True)


def krulsteen(B, st, u, z, b, h, d0, d1, s):
    """Blok met een krul op het boveneinde van een deklijst. (u, z) = de buitenste bovenhoek, s = kant van de gevel."""
    if B.detail < 1:
        return
    B.sdoos(st, STEEN, u, u - s * b, z - h, z, d0, d1, rug=True)
    if fijn(B):
        lint(B, st, HARD, spiraal(u - s * b * 0.12, z - h * 0.5, -s, 1, b * 0.42, 12, 2.6), 0.018, d1 + 0.004)


def trapgevel(B, st, u, t, nissen, d, banden=()):
    """Trapgevel boven de lijst: rechte schouders met pinakels, schuine deklijsten met krullen en een blok met drie
    pinakels in de top. Alles links en rechts gelijk.

    t: voet, dik, trappen [[buiten, binnen, schouder, kap, top], ...] van buiten naar binnen,
       schuin [[van_du, van_z, tot_du, tot_z], ...] erboven, blok [half, onder, keep],
       zij [binnen, buiten, kap, top], midden [half, kap, top] (weglaten: geen middenpinakel)."""
    v0, dik = t["voet_m"], t["dik_m"]
    tr, sch = t["trappen_m"], t["schuin_m"]
    bh, bz, keep = t["blok_m"]
    st1 = verdiept(st, -d)
    stukken = []
    onder = v0
    for (bui, _, zs, _, _), (a, za, c, zc) in zip(tr, sch):
        stukken.append([(u - bui, onder), (u + bui, onder), (u + bui, zs), (u - bui, zs)])
        if za > zs:                                    # recht stukje onder de voet van de deklijst
            stukken.append([(u - a, zs), (u + a, zs), (u + a, za), (u - a, za)])
        stukken.append([(u - a, za), (u + a, za), (u + c, zc), (u - c, zc)])
        onder = zc
    stukken.append([(u - bh, bz), (u + bh, bz), (u + bh, keep), (u - bh, keep)])
    W = tr[0][0]
    v = Vlak(B, st1, u - W, u + W, v0, keep, banden, stukken)
    for f in nissen:
        f(v)
    v.maak()
    # de achterkant, boven het dak
    rug = Stelsel(st1.p(0, 0, -dik), -st1.n)
    i0 = B.merk()
    gevel(B, rug, BAK, -u - W, -u + W, v0, keep)
    knip_omtrek(B, i0, rug, [[(-a, z) for a, z in reversed(p)] for p in stukken])
    for s in (-1, 1):
        for bui, bin_, zs, kap, top in tr:
            a, c = sorted((u + s * bin_, u + s * bui))
            pinakel(B, st1, a, c, zs, kap, top, -dik, 0)
            e = u + s * bin_
            if B.detail >= 1:                          # schouder met een kleine lijst
                B.sdoos(st1, STEEN, e, e - s * 0.32, zs - 0.03, zs + 0.09, -dik - 0.04, 0.07, rug=True)
        for (bui, _, zs, _, _), (a, za, c, zc) in zip(tr, sch):
            if za > zs:
                w = [st1.p(u + s * a, zs, 0), st1.p(u + s * a, zs, -dik), st1.p(u + s * a, za, -dik), st1.p(u + s * a, za, 0)]
                B.vlak(BAK, w if s > 0 else w[::-1])
            if B.detail >= 1:
                deklijst(B, st1, (u + s * a, za), (u + s * c, zc), t["deklijst_m"], -dik - 0.03, 0.06)
                krulsteen(B, st1, u + s * c, zc, t["deklijst_m"] * 1.55, t["deklijst_m"] * 1.8, -dik - 0.03, 0.075, s)
        a, c = sorted((u + s * t["zij_m"][0], u + s * t["zij_m"][1]))
        pinakel(B, st1, a, c, keep, t["zij_m"][2], t["zij_m"][3], -dik, 0)
    if B.detail >= 1 and "band_blok_m" in t:           # de band onder de pinakels loopt om het hele topblok
        w = t["zij_m"][1]
        B.sdoos(st1, STEEN, u - w, u + w, *t["band_blok_m"], -dik - 0.006, 0.006, rug=True)
    # de zijvlakken van de trappen
    vorige = v0
    for (bui, _, zs, _, _), (_, _, _, zc) in zip(tr, sch):
        for s in (-1, 1):
            w = [st1.p(u + s * bui, vorige, 0), st1.p(u + s * bui, vorige, -dik), st1.p(u + s * bui, zs, -dik), st1.p(u + s * bui, zs, 0)]
            B.vlak(BAK, w if s > 0 else w[::-1])
        vorige = zc
    for s in (-1, 1):
        w = [st1.p(u + s * bh, bz, 0), st1.p(u + s * bh, bz, -dik), st1.p(u + s * bh, keep, -dik), st1.p(u + s * bh, keep, 0)]
        B.vlak(BAK, w if s > 0 else w[::-1])
    B.vlak(STEEN, [st1.p(u - bh, keep, 0), st1.p(u + bh, keep, 0), st1.p(u + bh, keep, -dik), st1.p(u - bh, keep, -dik)])
    if "midden_m" in t:
        half, kap, top = t["midden_m"]
        extra, laag = t.get("midden_rug_m", (0, keep))   # de kroon is dikker dan de gevel, aan de dakzijde
        pinakel(B, st1, u - half, u + half, keep, kap, top, -dik - extra, 0)
        if extra:
            B.sdoos(st1, BAK, u - half, u + half, laag, keep, -dik - extra, -dik, rug=True)
        if "midden_band_m" in t and B.detail >= 1:
            B.sdoos(st1, STEEN, u - half - 0.012, u + half + 0.012, *t["midden_band_m"], -dik - 0.012, 0.012, rug=True)


def oorstenen(nissen, s=1, breed=0.11):
    """Hoe breed de oorsteen naast de aanzet van elke nis is, per kant: {-1: links, 1: rechts}. nissen = [[hart, breedte, kruin], ...]
    van het midden naar buiten, s = kant van de gevel. Tussen twee nissen past hij alleen als er ruimte is."""
    uit = []
    for i, (c, b, _) in enumerate(nissen):
        buiten = nissen[i + 1][0] - nissen[i + 1][1] / 2 - c - b / 2 if i + 1 < len(nissen) else 1
        binnen = c - b / 2 - nissen[i - 1][0] - nissen[i - 1][1] / 2 if i else c - b / 2
        uit.append({k * s: min(breed, r) if r > 0.04 else 0 for k, r in ((1, buiten), (-1, binnen))})
    return uit


def blindnis(u, b, z0, kruin, h, ring=0.10, diepte=0.12, blokken=DRIE, oren=None, oor_z=(-0.11, 0.09)):
    """Blindnis met een boogje, een sprong in de negge en neuten, voor trapgevel().

    oren = breedte van de oorsteen naast de aanzet, per kant (zie oorstenen); oor_z = onder- en bovenkant, vanaf de aanzet."""
    def f(v):
        B, st = v.B, v.st
        zs = kruin - h
        if fijn(B):
            n = v.verdiep(gat(u, b, z0, zs, h, diepte * 0.4))
            n.opening(gat(u, b - 0.10, z0, zs - 0.04, max(0.03, h - 0.05), diepte * 0.6, BAK))
        else:
            v.opening(gat(u, b, z0, zs, h, diepte, BAK))

        def na():
            if B.detail < 2:
                return
            boogring(B, st, u, b, zs, h, ring, blokken=blokken)
            for s in (-1, 1):
                e = u + s * b / 2
                plaat(B, st, STEEN, *sorted((e, e + s * 0.075)), z0, z0 + 0.16, VLAK_BIJ + 0.004)
                if oren and oren[s]:
                    plaat(B, st, STEEN, *sorted((e, e + s * oren[s])), zs + oor_z[0], zs + oor_z[1], VLAK_BIJ + 0.004)
            afzaat(B, st, u - b / 2, u + b / 2, z0, z0 + 0.14, diepte * 0.4 - 0.004, STEEN)
        v.na.append(na)
    return f
