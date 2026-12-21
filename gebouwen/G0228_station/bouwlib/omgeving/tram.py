"""E4. Tramsporen, bovenleiding en wagens."""
import math
from mathutils import Vector
from ..geo import Stelsel, Z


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


def bouw_tram(B, o):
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
