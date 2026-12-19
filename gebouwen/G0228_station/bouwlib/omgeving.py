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


def mast(B, x, y, h=8.8):
    """Vakwerkmast van de bovenleiding (GN8177, links op het eiland): vier hoekstijlen met kruisen."""
    b0, b1 = 0.28, 0.12
    n = 9
    for k in range(n):
        z0, z1 = h * k / n, h * (k + 1) / n
        s0, s1 = b0 + (b1 - b0) * k / n, b0 + (b1 - b0) * (k + 1) / n
        h0 = [(x - s0, y - s0, z0), (x + s0, y - s0, z0), (x + s0, y + s0, z0), (x - s0, y + s0, z0)]
        h1 = [(x - s1, y - s1, z1), (x + s1, y - s1, z1), (x + s1, y + s1, z1), (x - s1, y + s1, z1)]
        for i in range(4):
            B.staaf("mast", h0[i], h1[i], 0.025, 3)
            B.staaf("mast", h0[i], h1[(i + 1) % 4], 0.014, 3)
            B.staaf("mast", h1[i], h1[(i + 1) % 4], 0.014, 3)
    B.doos("mast", x - 0.35, y - 0.35, 0, x + 0.35, y + 0.35, 0.25)


def lantaarn(B, x, y, h=13.2, h_lamp=10.9, armen=3):
    """Hoge lichte lichtmast met drie gebogen armen en bollen, zoals op GN8177 op het eiland."""
    B.paal("gietijzer", x, y, 0, 2.2, 0.32, 10, r1=0.24)
    B.paal("gietijzer", x, y, 2.2, 2.6, 0.24, 10, r1=0.13)
    B.paal("paal_wit", x, y, 2.6, h, 0.13, 8, r1=0.07)
    B.ring("gietijzer", x, y, 0.16, h, 0.16, h + 0.2, 8)
    B.ring("gietijzer", x, y, 0.16, h + 0.2, 0.0, h + 0.38, 8)
    for k in range(armen):
        a = 2 * math.pi * k / armen + 0.25
        c, s = math.cos(a), math.sin(a)
        # gebogen arm: vanaf de mast omhoog en naar buiten, de lamp hangt aan het eind
        pts = [(0.0, h_lamp - 1.6), (0.5, h_lamp - 0.6), (0.8, h_lamp + 0.55), (1.1, h_lamp + 0.75), (1.35, h_lamp + 0.55)]
        for (r0, z0), (r1, z1) in zip(pts[:-1], pts[1:]):
            B.staaf("gietijzer", (x + r0 * c, y + r0 * s, z0), (x + r1 * c, y + r1 * s, z1), 0.028)
        B.staaf("gietijzer", (x, y, h_lamp + 1.5), (x + 0.8 * c, y + 0.8 * s, h_lamp + 0.55), 0.018)
        ex, ey = x + 1.35 * c, y + 1.35 * s
        B.staaf("gietijzer", (ex, ey, h_lamp + 0.55), (ex, ey, h_lamp + 0.25), 0.02)
        B.ring("gietijzer", ex, ey, 0.05, h_lamp + 0.25, 0.2, h_lamp + 0.12, 8)
        B.ring("lamp", ex, ey, 0.2, h_lamp + 0.12, 0.17, h_lamp - 0.12, 8)
        B.ring("lamp", ex, ey, 0.17, h_lamp - 0.12, 0.0, h_lamp - 0.3, 8)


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
    if d >= b:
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
    for p_ in (na, nb):
        B.paal("lood", p_[0], p_[1], ztop - 0.1, ztop + 0.7, 0.06, 6)
    for (x, y) in ((x0 - o + 0.15, y0 - o + 0.15), (x1 + o - 0.15, y0 - o + 0.15), (x1 + o - 0.15, y1 + o - 0.15), (x0 - o + 0.15, y1 + o - 0.15),
                   (x1 + o - 0.15, cy), (x0 - o + 0.15, cy)):
        B.paal("houtwerk", x, y, 0, zr - 0.1, 0.07, 6)


def kiosk(B, cx, cy, b=2.0, h=3.1):
    """Kleine kiosk met klok in een gebogen bekroning, naast het tramhuisje (GN8177, F93148)."""
    s = b / 2
    for (o, n) in (((cx - s, cy - s, 0), (0, -1, 0)), ((cx + s, cy - s, 0), (1, 0, 0)), ((cx + s, cy + s, 0), (0, 1, 0)), ((cx - s, cy + s, 0), (-1, 0, 0))):
        st = Stelsel(o, n)
        ops = [dict(u=b / 2, b=b - 0.5, z0=1.0, z1=h - 0.6, glas="glas", delen=2, sier=False, kozijn="houtwerk", diepte=0.06, kalf=[h - 1.1])]
        gevel(B, st, "houtwerk", 0, b, 0, h, ops, [], diepte=0.06)
    B.doos("houtwerk", cx - s - 0.15, cy - s - 0.15, h, cx + s + 0.15, cy + s + 0.15, h + 0.12)
    # gebogen bekroning met klok, naar de straat gekeerd
    st = Stelsel((cx, cy - s - 0.05, 0), (0, -1, 0))
    seg = 12
    boogp = [st.p(0.75 * math.cos(math.pi * k / seg), h + 0.12 + 0.85 * math.sin(math.pi * k / seg), 0.0) for k in range(seg + 1)]
    B.vlak("houtwerk", boogp)
    B.vlak("houtwerk", [p + Vector((0, 0.5, 0)) for p in boogp[::-1]])
    for i in range(seg):
        B.vlak("zink", [boogp[i], boogp[i + 1], boogp[i + 1] + Vector((0, 0.5, 0)), boogp[i] + Vector((0, 0.5, 0))][::-1])
    B.vlak("wijzerplaat_wit", [st.p(0.3 * math.cos(2 * math.pi * k / 16), h + 0.5 + 0.3 * math.sin(2 * math.pi * k / 16), 0.02) for k in range(16)])
    B.vlak("gietijzer", [st.p(-0.012, h + 0.5, 0.03), st.p(0.012, h + 0.5, 0.03), st.p(0.012, h + 0.74, 0.03), st.p(-0.012, h + 0.74, 0.03)])
    B.vlak("gietijzer", [st.p(0, h + 0.488, 0.03), st.p(0.17, h + 0.56, 0.03), st.p(0.17, h + 0.584, 0.03), st.p(0, h + 0.512, 0.03)])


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
    tramhuisje(B, th["x_m"], th["y_m"], th["breedte_m"], th["diepte_m"], th["hoogte_goot_m"], th["hoogte_top_m"], th.get("overstek_m", 1.5))
    if "kiosk" in o:
        kiosk(B, o["kiosk"]["x_m"], o["kiosk"]["y_m"], o["kiosk"]["breedte_m"], o["kiosk"]["hoogte_m"])
    for l in o["lantaarns"]:
        lantaarn(B, *l)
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
    # bovenleiding: rijdraad boven elk spoor, masten met spandraden naar het dichtstbijzijnde punt van de draad
    hd = o["rijdraad_hoogte_m"]
    draadpunten = []
    for lijn in sporen:
        for i in range(len(lijn) - 1):
            p, q = Vector((*lijn[i], hd)), Vector((*lijn[i + 1], hd))
            B.staaf("draad", p, q, 0.012, 3)
            n = max(1, int((q - p).length / 4))
            draadpunten += [p + (q - p) * k / n for k in range(n + 1)]
    for (x, y, h) in o.get("masten", []):
        mast(B, x, y, h)
        top = Vector((x, y, h - 0.4))
        doel = min(draadpunten, key=lambda d: (d.x - x) ** 2 + (d.y - y) ** 2)
        B.staaf("draad", top, doel + Z * 0.3, 0.008, 3)
    # spandraden naar de lichtmast, zoals op GN8177
    for l in o["lantaarns"]:
        top = Vector((l[0], l[1], l[3] - 2.0))
        for doel in sorted(draadpunten, key=lambda d: (d.x - l[0]) ** 2 + (d.y - l[1]) ** 2)[:1]:
            B.staaf("draad", top, doel + Z * 0.3, 0.008, 3)
    for (x, y, hoek) in o.get("trams", []):
        tram(B, x, y, hoek)
    for (x, y) in o.get("bomen", []):
        boom(B, x, y)
