"""E1. Voorplein, trottoirs en rijbanen."""
import math


def _veelhoek_eiland(cx, cy, rx, ry, n=48, macht=2.6):
    pts = []
    for k in range(n):
        a = 2 * math.pi * k / n
        c, s = math.cos(a), math.sin(a)
        pts.append((cx + rx * math.copysign(abs(c) ** (2 / macht), c), cy + ry * math.copysign(abs(s) ** (2 / macht), s)))
    return pts


def eiland(B, pts, h=0.13, top="trottoir"):
    B.vlak(top, [(x, y, h) for x, y in pts])
    n = len(pts)
    for i in range(n):
        p, q = pts[i], pts[(i + 1) % n]
        B.vlak("trottoirband", [(p[0], p[1], 0), (q[0], q[1], 0), (q[0], q[1], h), (p[0], p[1], h)])


def bouw_plein(B, o):
    B.kies("plein")
    gx0, gx1, gy0, gy1 = o["plein_x_links_m"], o["plein_x_rechts_m"], o["plein_y_voor_m"], o["plein_y_achter_m"]
    B.vlak("kassei", [(gx0, gy0, 0), (gx1, gy0, 0), (gx1, gy1, 0), (gx0, gy1, 0)])
    B.vlak("perron", [(gx0, gy1, 0.0), (gx1, gy1, 0.0), (gx1, gy1 + 60, 0.0), (gx0, gy1 + 60, 0.0)])
    # stoep langs de gevel
    for (x0, x1, y0, y1) in o["stoepen"]:
        eiland(B, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    e = o["eiland"]
    eiland(B, _veelhoek_eiland(e["x_m"], e["y_m"], e["halve_breedte_m"], e["halve_diepte_m"]))
