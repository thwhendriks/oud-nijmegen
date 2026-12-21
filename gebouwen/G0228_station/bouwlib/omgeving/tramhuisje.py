"""E4.2. Wachthuisje op het voorplein."""
import math
from mathutils import Matrix, Vector

from ..geo import Stelsel, gevel


def tramhuisje(B, cx, cy, b=7.0, d=9.0, zgoot=3.2, ztop=6.0, overstek=1.5):
    """Wachthuisje van de tram op het eiland: houten wanden met glas onder een groot overstekend schilddak."""
    x0, x1, y0, y1 = cx - b / 2, cx + b / 2, cy - d / 2, cy + d / 2
    for (o, n, lengte) in (((x0, y0, 0), (0, -1, 0), b), ((x1, y0, 0), (1, 0, 0), d), ((x1, y1, 0), (0, 1, 0), b), ((x0, y1, 0), (-1, 0, 0), d)):
        st = Stelsel(o, n)
        nvak = max(3, round(lengte / 1.5))
        ops = [dict(u=(k + 0.5) * lengte / nvak, b=lengte / nvak - 0.22, z0=1.05, z1=zgoot - 0.75, glas="glas", delen=2, sier=False, kozijn="houtwerk", diepte=0.08,
                    kalf=[zgoot - 1.35]) for k in range(nvak)]
        gevel(B, st, "houtwerk", 0, lengte, 0, zgoot - 0.3, ops, [], diepte=0.08)
    o = overstek
    zr = zgoot - 0.3
    nok = min(b, d) / 2
    if d >= b:
        na, nb = (cx, y0 + nok, ztop), (cx, y1 - nok, ztop)
    else:
        na, nb = (x0 + nok, cy, ztop), (x1 - nok, cy, ztop)
    c = [(x0 - o, y0 - o, zr), (x1 + o, y0 - o, zr), (x1 + o, y1 + o, zr), (x0 - o, y1 + o, zr)]
    if b == d:
        for i in range(4):
            B.vlak("dakpan", [c[i], c[(i + 1) % 4], na])
    elif d > b:
        B.vlak("dakpan", [c[0], c[1], na])
        B.vlak("dakpan", [c[1], c[2], nb, na])
        B.vlak("dakpan", [c[2], c[3], nb])
        B.vlak("dakpan", [c[3], c[0], na, nb])
    else:
        B.vlak("dakpan", [c[0], c[1], nb, na])
        B.vlak("dakpan", [c[1], c[2], nb])
        B.vlak("dakpan", [c[2], c[3], na, nb])
        B.vlak("dakpan", [c[3], c[0], na])
    B.vlak("houtwerk_licht", [(p[0], p[1], zr - 0.02) for p in c[::-1]])
    for i in range(4):
        p, q = c[i], c[(i + 1) % 4]
        B.vlak("houtwerk", [(p[0], p[1], zr - 0.2), (q[0], q[1], zr - 0.2), (q[0], q[1], zr + 0.03), (p[0], p[1], zr + 0.03)])
    for p_ in ((na,) if b == d else (na, nb)):
        B.paal("lood", p_[0], p_[1], ztop - 0.1, ztop + 0.7, 0.06, 6)
    for (x, y) in ((x0 - o + 0.15, y0 - o + 0.15), (x1 + o - 0.15, y0 - o + 0.15), (x1 + o - 0.15, y1 + o - 0.15), (x0 - o + 0.15, y1 + o - 0.15),
                   (x1 + o - 0.15, cy), (x0 - o + 0.15, cy)):
        B.paal("houtwerk", x, y, 0, zr - 0.1, 0.07, 6)


def plaats_bij_spoor(B, begin, gegevens):
    """Draai alleen de zojuist gebouwde vlakken om hun lokale oorsprong."""
    draai = Matrix.Rotation(math.radians(gegevens.get("richting_graden", 0)), 3, "Z")
    hart = Vector((gegevens["x_m"], gegevens["y_m"], 0))
    for _, punten in B.v[begin:]:
        for punt in punten:
            punt[:] = hart + draai @ punt


def bouw_tramhuisje(B, o):
    th = o["tramhuisje"]
    begin = B.merk()
    tramhuisje(B, 0, 0, th["breedte_m"], th["diepte_m"], th["hoogte_goot_m"], th["hoogte_top_m"], th.get("overstek_m", 1.5))
    plaats_bij_spoor(B, begin, th)
