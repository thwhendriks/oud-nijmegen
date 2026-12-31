"""A2.2.1 De bekroning van de topgevel aan het plein: blok met sieranker, twee pinakels, voetstuk en leeuw.

Van voren uit 959-3205, van opzij uit doorsnede GH (959-3209). De diepte d telt vanaf het vlak van de topgevel.
De bladen spreken elkaar boven 24,2 m 0,1 tot 0,2 m tegen; GN8178 geeft GH gelijk (ring 24,38, voet van de leeuw
25,0 m). De knop van de pinakels is op zes foto's spits en 0,2 m lager dan getekend; die is naar de foto.
"""
import math

from ..geo import Z
from ..penanten import fijn
from .klei import Klei, zet
from .leeuw import BREED, DIEP, HOOG, leeuw

STEEN, BAK, IJZER = "natuursteen", "baksteen", "gietijzer"
DONKER = "steen_zwart"   # leeuw en pinakels zijn op alle foto's veel donkerder dan de banden; steensoort onbekend
D_HART = -0.33           # hart van blok, voetstuk en pinakels (GH)


def _veelhoek(B, st, mat, c, pts, z0, z1, onder=False, boven=True):
    """Recht prisma op een plattegrond pts = [(u, d), ...], met de klok mee van boven gezien (u rechts, d naar het plein)."""
    n = len(pts)
    for i in range(n):
        (ua, da), (ub, db) = pts[i], pts[(i + 1) % n]
        B.vlak(mat, [st.p(c + ua, z0, da), st.p(c + ub, z0, db), st.p(c + ub, z1, db), st.p(c + ua, z1, da)])
    if boven:
        B.vlak(mat, [st.p(c + u, z1, d) for u, d in pts])
    if onder:
        B.vlak(mat, [st.p(c + u, z0, d) for u, d in reversed(pts)])


# De rand van de topgevel, overal gelijk (959-3205 en GH): een ronde lijst in het gevelvlak en daarachter een
# ezelsrug met de graat op halve diepte. (afstand vanaf de binnenkant, diepte)
RAND = [(0.0, 0.004), (0.022, 0.034), (0.055, 0.046), (0.088, 0.034), (0.11, 0.004), (0.115, -0.10), (0.27, D_HART), (0.115, 2 * D_HART + 0.10)]


def hoekstuk(B, st, mat, c, s, ub, uv, z0, z1):
    """Staand deel van de rand van z0 tot z1, met de graat op uv; de hoeksteen loopt in het gevelvlak door tot ub."""
    pts = [(ub, 0.012), (uv - 0.27, 0.012)] + [(uv - 0.27 + a, d) for a, d in RAND] + [(ub, RAND[-1][1])]
    pts = [(s * u, d) for u, d in pts]
    _veelhoek(B, st, mat, c, pts if s > 0 else pts[::-1], z0, z1)


def ezelsrug(B, st, c, s, p0, p1, stenen=()):
    """Hellend deel van de rand langs de binnenlijn p0-p1 (x, z). stenen = hoogten (van, tot) van de natuurstenen stukken."""
    (x0, z0), (x1, z1) = p0, p1
    L = math.hypot(x1 - x0, z1 - z0)
    nx, nz = (z1 - z0) / L, (x0 - x1) / L                 # naar buiten en omhoog
    f = 0.177 / 0.27                                      # haaks op de helling is de rand 0,18 m breed
    snee = sorted({z0, z1} | {min(max(z, z0), z1) for q in stenen for z in q})
    for za, zb in zip(snee, snee[1:]):
        m = STEEN if any(a <= (za + zb) / 2 <= b for a, b in stenen) else BAK
        ring = []
        for z in (za, zb):
            x = x0 + (z - z0) * (x1 - x0) / (z1 - z0)
            ring.append([st.p(c + s * (x + nx * a * f), z + nz * a * f, d) for a, d in RAND])
        for i in range(len(RAND) - 1):
            q = [ring[0][i], ring[0][i + 1], ring[1][i + 1], ring[1][i]]
            B.vlak(m, q if s > 0 else q[::-1])


def schouder(B, st, c, s, r):
    """Blok op de schouder met hoekstenen, dekplaat en pinakel."""
    z0, z1, uv = r["schouder_onder_m"], r["schouder_boven_m"], r["schouderblok_x_m"]
    for za, zb, ub in ((z0, z1 - 0.47, uv - 0.33), (z1 - 0.47, z1 - 0.31, uv - 0.43), (z1 - 0.31, z1, uv - 0.33)):   # voegen uit 959-3205
        hoekstuk(B, st, STEEN, c, s, ub, uv, za, zb)
    a, b = sorted((c + s * (r["schouder_binnen_x_m"] - 0.05), c + s * (uv + 0.10)))
    B.sdoos(st, STEEN, a, b, z1 - 0.02, z1 + 0.12, 2 * D_HART, 0.055, rug=True)
    pinakel(B, st, c + s * r["schouderpinakel_x_m"], z1 + 0.12, r["schouderpinakel_top_m"], schouder=True)


def _achtkant(a, b):
    """Langgerekte achthoek met halve breedte a en halve diepte b, linksvoor beginnend."""
    p, q = 0.44 * a, 0.41 * b
    return [(-p, b), (p, b), (a, q), (a, -q), (p, -b), (-p, -b), (-a, -q), (-a, q)]


def _koker(B, st, c, rijen):
    """Achtkante schacht met verloop: rijen = [(z, a, b, materiaal van het vak erboven, idem op de schuine kanten)]."""
    for (z0, a0, b0, m, h), (z1, a1, b1, _, _) in zip(rijen, rijen[1:]):
        P, Q = _achtkant(a0, b0), _achtkant(a1, b1)
        for i in range(8):
            j = (i + 1) % 8
            B.vlak(h if i % 2 else m, [st.p(c + P[i][0], z0, D_HART + P[i][1]), st.p(c + P[j][0], z0, D_HART + P[j][1]),
                                       st.p(c + Q[j][0], z1, D_HART + Q[j][1]), st.p(c + Q[i][0], z1, D_HART + Q[i][1])])
    z, a, b = rijen[-1][:3]
    B.vlak(rijen[-2][3], [st.p(c + u, z, D_HART + d) for u, d in _achtkant(a, b)])


def pinakel_net(doel, schouder=False):
    """Pinakel met vier voluten. Voet en voluten uit GH en 3205, de breedten en de knop uit GN8178:
    op het blok 1,26 m hoog met een spitse knop, op de schouders 1,54 m met een ring en een ronde knop."""
    h, w = (1.5, 1.1) if schouder else (1.0, 1.0)
    k = Klei((-0.42, -0.42, -0.02), (0.42, 0.42, 1.58), 0.009)
    k.kolom((0, 0), [(q * h, half * w) for q, half in (
        (-0.01, 0.30), (0.04, 0.29), (0.10, 0.25), (0.18, 0.212), (0.27, 0.178), (0.38, 0.15), (0.50, 0.128), (0.64, 0.108), (0.78, 0.092))])
    if schouder:
        k.kolom((0, 0), [(1.14, 0.085), (1.17, 0.165), (1.22, 0.17), (1.25, 0.09)], 0.008)
        k.kolom((0, 0), [(1.20, 0.075), (1.37, 0.058)], 0.012)
        k.bol((0, 0, 1.445), (0.092, 0.092, 0.075), 0.012)
        k.bol((0, 0, 1.525), 0.03, 0.012)
    else:
        k.kolom((0, 0), [(0.765, 0.128), (0.815, 0.128)], 0.012)
        k.kolom((0, 0), [(0.78, 0.07), (0.93, 0.058)], 0.02)
        k.streng([(0, 0, 0.92), (0, 0, 1.0), (0, 0, 1.10), (0, 0, 1.262)], [0.055, 0.095, 0.075, 0.012], 0.01)
    for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        def krul(pts, dik, k_=0.006):
            k.streng([(r * w * c, r * w * s, z * h) for r, z in pts], [d * w for d in dik], k_)
        if not schouder:
            krul([(0.05, 0.93), (0.115, 0.965), (0.142, 1.005), (0.115, 1.045)], [0.03, 0.032, 0.03, 0.014], 0.008)
        # voluut: een massieve krul tegen het lijf, die onderaan in het lijf overgaat; kleine krul op de voet
        krul([(0.205, 0.505), (0.187, 0.53), (0.207, 0.56), (0.240, 0.535), (0.236, 0.475), (0.195, 0.452), (0.152, 0.49), (0.148, 0.56),
              (0.18, 0.615), (0.235, 0.62), (0.270, 0.565), (0.266, 0.47), (0.236, 0.385), (0.196, 0.32), (0.16, 0.26)],
             [0.02, 0.022, 0.024, 0.026, 0.027, 0.028, 0.030, 0.034, 0.036, 0.037, 0.038, 0.038, 0.036, 0.032, 0.022])
        krul([(0.285, 0.44), (0.30, 0.405)], [0.026, 0.012])
        krul([(0.255, 0.645), (0.285, 0.672)], [0.024, 0.012])
        krul([(0.20, 0.205), (0.235, 0.155), (0.272, 0.128), (0.282, 0.082), (0.25, 0.072)], [0.02, 0.024, 0.026, 0.026, 0.018])
    k.bodem(-0.01)
    return k.net(doel)


def pinakel(B, st, uc, z0, z1, d=D_HART, schouder=False, cache={}):
    """Zet een pinakel met voluten van z0 tot z1, met het hart op diepte d."""
    mat, hoog = (STEEN, 1.55) if schouder else (DONKER, 1.26)
    if B.detail < 1:
        B.sdoos(st, mat, uc - 0.12, uc + 0.12, z0, z0 + 0.8 * (z1 - z0), d - 0.12, d + 0.12, rug=True)
        return
    doel = 1500 if fijn(B) else 420 if B.detail >= 2 else 160
    if (doel, schouder) not in cache:
        cache[doel, schouder] = pinakel_net(doel, schouder)
    zet(B, st.__class__(st.p(uc, z0, d), st.n), mat, cache[doel, schouder], schaal=(z1 - z0) / hoog, ribbe=38)


def sieranker(B, st, u, z, r=0.27):
    """Gesmeed anker (959-3205): een rozet van krullen in een ring met bollen, op een staaf met harten."""
    if B.detail < 2:
        return
    d, rijk = 0.055, fijn(B)
    seg = 4 if rijk else 3
    def lijn(pts, dik=0.011):
        for p, q in zip(pts, pts[1:]):
            B.staaf(IJZER, st.p(u + p[0], z + p[1], d), st.p(u + q[0], z + q[1], d), dik, seg)
    lijn([(0, -0.90), (0, 0.86)], 0.019)
    n = 24 if rijk else 12
    lijn([(r * math.sin(2 * math.pi * i / n), r * math.cos(2 * math.pi * i / n)) for i in range(n + 1)], 0.014)
    m = 16 if rijk else 8
    for i in range(m):
        a = 2 * math.pi * (i + 0.5) / m
        p = lambda q, w: (q * math.sin(a + w), q * math.cos(a + w))
        lijn([p(r, 0), p(r + 0.06, 0.05), p(r + 0.115, 0)] if rijk else [p(r, 0), p(r + 0.12, 0)], 0.012)
        x, y = p(r + 0.125, 0)
        B.staaf(IJZER, st.p(u + x, z + y, d - 0.024), st.p(u + x, z + y, d + 0.024), 0.026, 6 if rijk else 4)
    for i in range(8):
        a = 2 * math.pi * i / 8
        s = 1 if i % 2 else -1
        p = lambda q, w: (q * math.sin(a + s * w), q * math.cos(a + s * w))
        lijn([p(0.03, 0), p(0.13, 0.10), p(0.215, 0.24), p(0.225, 0.52), p(0.16, 0.62), p(0.125, 0.42)] if rijk else [p(0.03, 0), p(r, 0.3)], 0.012)
    B.staaf(IJZER, st.p(u, z, d - 0.02), st.p(u, z, d + 0.05), 0.045, 8 if rijk else 5)
    for s in (-1, 1):       # boven: kelk en hart; onder: kelk en omgekeerd hart
        lijn([(0, 0.46), (s * 0.12, 0.49), (s * 0.185, 0.56), (s * 0.165, 0.63)])
        lijn([(0, 0.52), (s * 0.075, 0.62), (s * 0.10, 0.74), (s * 0.06, 0.80), (0, 0.74)])
        lijn([(0, -0.62), (s * 0.075, -0.56), (s * 0.165, -0.52), (s * 0.15, -0.44), (s * 0.08, -0.45)])
        lijn([(0, -0.66), (s * 0.09, -0.62), (s * 0.13, -0.70), (s * 0.10, -0.79), (0, -0.89)])


def bekroning(B, st, r, c):
    """Alles boven het metselwerk van de topgevel. st ligt in het vlak van de topgevel, c is de as."""
    zt, zk, zv, zl = r["hoogte_top_m"], r["hoogte_blok_m"], r["hoogte_bekroning_m"], r["hoogte_leeuw_m"]
    bb = r["blok_breedte_m"] / 2
    rug, hart = 2 * D_HART + 0.10, D_HART

    # blok: metselwerk tussen hoekstenen die opzij in een punt uitlopen (GH), met een staande ronde lijst op de hoek
    zh1, zh2 = zk - 0.92, zk - 0.47                       # voegen tussen de hoekstenen (959-3205)
    B.sdoos(st, BAK, c - 0.60, c + 0.60, zt, zk, rug, 0.0, rug=True)
    for z0, z1, ub in ((zt, zh1, 0.48), (zh1, zh2, 0.59), (zh2, zk, 0.48)):
        for s in (-1, 1):
            hoekstuk(B, st, STEEN, c, s, ub, bb, z0, z1)
    for z0, z1 in ((zt - 0.11, zt + 0.10), (zk - 0.18, zk)):
        B.sdoos(st, STEEN, c - 0.48, c + 0.48, z0, z1, 0, 0.012)
    # dekplaat in twee sprongen
    B.sdoos(st, DONKER, c - bb - 0.03, c + bb + 0.03, zk - 0.02, zk + 0.07, rug - 0.05, 0.035, rug=True)
    B.sdoos(st, DONKER, c - bb - 0.09, c + bb + 0.09, zk + 0.07, zk + 0.15, rug - 0.10, 0.06, rug=True)
    sieranker(B, st, c, zk - 0.60)

    z0 = zk + 0.15
    for s in (-1, 1):
        pinakel(B, st, c + s * r["kruisbloem_x_m"], z0, r["kruisbloem_top_m"])

    # achtkante schacht met hoekstenen, ring en uitzwenkend voetstuk
    zr = zv - 0.62
    schacht = (0.375, 0.243)
    _koker(B, st, c, [
        (z0, *schacht, BAK, STEEN), (z0 + 0.23, *schacht, BAK, BAK), (z0 + 0.55, *schacht, BAK, STEEN),
        (zr - 0.15, *schacht, DONKER, DONKER), (zr - 0.10, 0.39, 0.265, DONKER, DONKER), (zr - 0.04, 0.40, 0.28, DONKER, DONKER),
        (zr - 0.02, 0.435, 0.32, DONKER, DONKER), (zr + 0.04, 0.435, 0.32, DONKER, DONKER), (zr + 0.11, 0.385, 0.28, DONKER, DONKER),
        (zr + 0.20, 0.350, 0.25, DONKER, DONKER), (zr + 0.30, 0.330, 0.232, DONKER, DONKER), (zr + 0.38, 0.322, 0.226, DONKER, DONKER),
        (zr + 0.50, 0.322, 0.226, DONKER, DONKER), (zr + 0.55, 0.305, 0.206, DONKER, DONKER), (zv, 0.305, 0.206, DONKER, DONKER)])

    if B.detail >= 2 and B.rijk and not getattr(B, "web", False):
        from mathutils import Matrix
        from . import gevelleeuw19
        from ..perron.staal import beeld, zet as plaats
        beeld(B, DONKER, "gevelleeuw19", gevelleeuw19.vorm)
        groep = next(k for k, laag in B.delen.items() if laag is B.v)
        naam = groep + ".gevelleeuw19"
        stand = Matrix((st.u, -st.n, (0, 0, 1))).transposed().to_4x4()
        stand.translation = st.p(c, zv - 0.012, D_HART - 0.195)
        plaats(B, naam, "gevelleeuw19", stand)

        def duid(objs):
            objs[naam]["betrouwbaarheid"] = "C"

        B.na_objecten.append(duid)
    elif B.detail >= 1:
        doel = 7000 if fijn(B) else 3000 if B.detail >= 2 else 700
        net = leeuw(doel=doel) if B.detail >= 2 else leeuw(stap=0.02, doel=doel, fijn=False)
        zet(B, st.__class__(st.p(c, zv - 0.012, D_HART - 0.195), st.n), DONKER, net, schaal=(zl - zv + 0.012) / HOOG, breed=BREED, diep=DIEP)
    else:
        B.sdoos(st, DONKER, c - 0.24, c + 0.24, zv, zl, hart - 0.2, hart + 0.2, rug=True)
    if B.detail >= 2:       # bliksemafleider achter de leeuw (GN8177, GN8178)
        B.staaf(IJZER, st.p(c - 0.02, z0, rug - 0.03), st.p(c - 0.02, r["bliksemafleider_top_m"], rug - 0.03), 0.013, 5)
