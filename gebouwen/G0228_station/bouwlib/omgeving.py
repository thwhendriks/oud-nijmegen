"""Het Stationsplein: bestrating, eiland, tramrails, bovenleiding, lantaarns, tramhuisje.

Alles hier is omgeving, geen bouwdeel van het station. De maten staan in
gebouw.toml onder [omgeving] met hun bron en betrouwbaarheid.
"""
import math
from mathutils import Vector
from .geo import Stelsel, Z, gevel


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


def spoor(B, lijn, spoorwijdte=1.067):
    """Tramspoor langs een lijn van punten: twee groefrails, vlak in de bestrating."""
    for s in (-0.5, 0.5):
        for i in range(len(lijn) - 1):
            p, q = Vector((*lijn[i], 0)), Vector((*lijn[i + 1], 0))
            r = (q - p).normalized()
            dw = Vector((-r.y, r.x, 0))
            o = dw * (s * spoorwijdte)
            for (a, b, mat, z) in ((-0.035, 0.035, "rail", 0.012), (0.035, 0.075, "roet", 0.004)):
                sgn = 1 if s > 0 else -1
                B.vlak(mat, [p + o + dw * a * sgn + Z * z, q + o + dw * a * sgn + Z * z, q + o + dw * b * sgn + Z * z, p + o + dw * b * sgn + Z * z][:: sgn])


def boog(p0, hoek0, straal, graden, n=16):
    """Punten op een cirkelboog vanaf p0 in richting hoek0 (graden); positieve graden = linksom."""
    pts = [p0]
    h = math.radians(hoek0)
    d = math.radians(graden) / n
    x, y = p0
    for _ in range(n):
        x += 2 * straal * math.sin(abs(d) / 2) * math.cos(h + d / 2)
        y += 2 * straal * math.sin(abs(d) / 2) * math.sin(h + d / 2)
        h += d
        pts.append((x, y))
    return pts


def mast(B, x, y, h=9.0):
    B.paal("mast", x, y, 0, h, 0.11, 6, r1=0.06)
    B.paal("mast", x, y, 0, 1.6, 0.16, 6)
    B.ring("mast", x, y, 0.07, h, 0.0, h + 0.25, 6)


def lantaarn(B, x, y, h=10.5, armen=3):
    """Hoge witte lichtmast met armen en bollen, zoals op GN8177 midden op het eiland."""
    B.paal("gietijzer", x, y, 0, 2.3, 0.3, 10, r1=0.22)
    B.paal("paal_wit", x, y, 2.3, h, 0.1, 8, r1=0.07)
    for k in range(armen):
        a = 2 * math.pi * k / armen + 0.4
        ex, ey = x + 1.1 * math.cos(a), y + 1.1 * math.sin(a)
        B.staaf("paal_wit", (x, y, h - 1.6), (ex, ey, h - 0.7), 0.03)
        B.staaf("paal_wit", (x, y, h - 0.4), (ex, ey, h - 0.7), 0.02)
        B.ring("lamp", ex, ey, 0.0, h - 1.25, 0.2, h - 1.0, 8)
        B.ring("lamp", ex, ey, 0.2, h - 1.0, 0.12, h - 0.75, 8)
    B.ring("paal_wit", x, y, 0.12, h, 0.0, h + 0.3, 6)


def tramhuisje(B, cx, cy, b=7.0, d=7.0, zgoot=3.0, ztop=6.2, overstek=1.4):
    """Wachthuisje op het eiland: houten wanden met glas, groot overstekend tentdak, klokje op de voorkant."""
    x0, x1, y0, y1 = cx - b / 2, cx + b / 2, cy - d / 2, cy + d / 2
    for (o, n, lengte) in (((x0, y0, 0), (0, -1, 0), b), ((x1, y0, 0), (1, 0, 0), d), ((x1, y1, 0), (0, 1, 0), b), ((x0, y1, 0), (-1, 0, 0), d)):
        st = Stelsel(o, n)
        nvak = 4
        ops = [dict(u=(k + 0.5) * lengte / nvak, b=lengte / nvak - 0.3, z0=1.0, z1=zgoot - 0.35, glas="glas", delen=2, sier=False, kozijn="houtwerk_licht", diepte=0.08) for k in range(nvak)]
        gevel(B, st, "houtwerk", 0, lengte, 0, zgoot, ops, [], diepte=0.08)
    o = overstek
    top = (cx, cy, ztop)
    c = [(x0 - o, y0 - o, zgoot - 0.25), (x1 + o, y0 - o, zgoot - 0.25), (x1 + o, y1 + o, zgoot - 0.25), (x0 - o, y1 + o, zgoot - 0.25)]
    for i in range(4):
        B.vlak("dakpan", [c[i], c[(i + 1) % 4], top])
    B.vlak("houtwerk_licht", c[::-1])
    B.paal("lood", cx, cy, ztop - 0.2, ztop + 0.9, 0.08, 6)
    for (x, y) in ((x0 - o + 0.2, y0 - o + 0.2), (x1 + o - 0.2, y0 - o + 0.2), (x1 + o - 0.2, y1 + o - 0.2), (x0 - o + 0.2, y1 + o - 0.2)):
        B.paal("houtwerk", x, y, 0, zgoot - 0.25, 0.07, 6)
    # klok in een boogkapel op de dakvoet
    st = Stelsel((cx, y0 - o * 0.55, 0), (0, -1, 0))
    B.sdoos(st, "houtwerk", -0.6, 0.6, zgoot - 0.1, zgoot + 1.2, -1.2, 0, rug=True)
    seg = 16
    B.vlak("wijzerplaat_wit", [st.p(0.4 * math.cos(2 * math.pi * k / seg), zgoot + 0.6 + 0.4 * math.sin(2 * math.pi * k / seg), 0.02) for k in range(seg)])


def boom(B, x, y, h=9.0, r=2.6):
    B.paal("stam", x, y, 0, h * 0.5, 0.16, 6, r1=0.1)
    zc = h * 0.68
    lagen = 5
    for i in range(lagen):
        a0 = -math.pi / 2 + math.pi * i / lagen
        a1 = -math.pi / 2 + math.pi * (i + 1) / lagen
        B.ring("blad", x, y, max(0.0, r * math.cos(a0)), zc + h * 0.32 * math.sin(a0), max(0.0, r * math.cos(a1)), zc + h * 0.32 * math.sin(a1), 9)


def tram(B, x, y, hoek=0.0, lengte=8.6, breedte=2.1):
    """Tweeassige motorwagen, sterk vereenvoudigd. Dient als maatstok en stoffering."""
    c, s = math.cos(math.radians(hoek)), math.sin(math.radians(hoek))
    st = Stelsel((x + s * breedte / 2 - c * lengte / 2, y - c * breedte / 2 - s * lengte / 2, 0), (s, -c, 0))
    # st.u loopt langs de wagen
    L, W = lengte, breedte
    B.sdoos(st, "tram_onder", 1.6, L - 1.6, 0.15, 0.6, -W + 0.2, -0.2, rug=True)
    B.sdoos(st, "tram_creme", 0.0, L, 0.55, 1.75, -W, 0, rug=True)
    B.sdoos(st, "tram_dak", -0.1, L + 0.1, 2.75, 2.95, -W - 0.08, 0.08, rug=True)
    B.sdoos(st, "tram_dak", 1.5, L - 1.5, 2.95, 3.2, -W + 0.35, -0.35, rug=True)
    B.sdoos(st, "glas", 0.05, L - 0.05, 1.75, 2.75, -W + 0.04, -0.04, rug=True)
    n = 8
    for k in range(n + 1):
        u = L * k / n
        B.sdoos(st, "tram_creme", max(0, u - 0.06), min(L, u + 0.06), 1.75, 2.75, -W - 0.005, 0.005, rug=True)
    for u in (2.2, L - 2.2):
        for d in (-0.25, -W + 0.25):
            p = st.p(u, 0.42, d)
            for k in range(10):
                a0, a1 = 2 * math.pi * k / 10, 2 * math.pi * (k + 1) / 10
                B.vlak("tram_onder", [p, p + st.u * 0.42 * math.cos(a0) + Z * 0.42 * math.sin(a0), p + st.u * 0.42 * math.cos(a1) + Z * 0.42 * math.sin(a1)])
    mid = st.p(L / 2, 3.2, -W / 2)
    B.staaf("draad", mid, st.p(L / 2 - 2.6, 5.4, -W / 2), 0.025)


def bouw_omgeving(B, G):
    o = G["omgeving"]
    B.kies("plein")
    gx0, gx1, gy0, gy1 = o["plein_x_links_m"], o["plein_x_rechts_m"], o["plein_y_voor_m"], o["plein_y_achter_m"]
    B.vlak("kassei", [(gx0, gy0, 0), (gx1, gy0, 0), (gx1, gy1, 0), (gx0, gy1, 0)])
    B.vlak("perron", [(gx0, gy1, 0.0), (gx1, gy1, 0.0), (gx1, gy1 + 60, 0.0), (gx0, gy1 + 60, 0.0)])
    # stoep langs de gevel
    for (x0, x1, y0, y1) in o["stoepen"]:
        eiland(B, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
    e = o["eiland"]
    eiland(B, _veelhoek_eiland(e["x_m"], e["y_m"], e["halve_breedte_m"], e["halve_diepte_m"]))
    if B.detail == 0:
        return
    B.kies("stoffering")
    th = o["tramhuisje"]
    tramhuisje(B, th["x_m"], th["y_m"], th["breedte_m"], th["diepte_m"], th["hoogte_goot_m"], th["hoogte_top_m"])
    for (x, y) in o["lantaarns"]:
        lantaarn(B, x, y)
    sporen = []
    for sp in o["sporen"]:
        lijn = [tuple(sp["begin_m"])]
        hoek = sp["richting_graden"]
        for stuk in sp["stukken"]:
            if stuk[0] == "recht":
                p = lijn[-1]
                lijn.append((p[0] + stuk[1] * math.cos(math.radians(hoek)), p[1] + stuk[1] * math.sin(math.radians(hoek))))
            else:
                pts = boog(lijn[-1], hoek, stuk[1], stuk[2])
                lijn.extend(pts[1:])
                hoek += stuk[2]
        spoor(B, lijn)
        sporen.append(lijn)
    # bovenleiding: masten naast het eerste spoor, rijdraad erboven
    hd = o["rijdraad_hoogte_m"]
    for lijn in sporen:
        afstand = 0.0
        vorige = None
        for i in range(len(lijn) - 1):
            p, q = Vector((*lijn[i], hd)), Vector((*lijn[i + 1], hd))
            B.staaf("draad", p, q, 0.012, 3)
            afstand += (q - p).length
            if vorige is None or afstand > o["mastafstand_m"]:
                r = (q - p).normalized()
                dw = Vector((-r.y, r.x, 0))
                m1 = p + dw * 4.5
                mast(B, m1.x, m1.y)
                B.staaf("draad", (m1.x, m1.y, hd + 1.4), p - dw * 1.5 + Z * 0.35, 0.01, 3)
                afstand = 0.0
                vorige = p
    for (x, y, hoek) in o.get("trams", []):
        tram(B, x, y, hoek)
    for (x, y) in o.get("bomen", []):
        boom(B, x, y)
