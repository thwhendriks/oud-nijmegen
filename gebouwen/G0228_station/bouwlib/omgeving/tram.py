"""E4. Tramsporen, bovenleiding en wagens."""
import math
from mathutils import Vector
from ..geo import Stelsel, Z


RAILKOP, GROEF = 0.055, 0.035   # breedte van kop en groef; gangbare groefrail, niet gemeten (dossier E4.1)
SPOORWIJDTE = 1.067             # stadstram; een ander spoor geeft zelf spoorwijdte_m op in gebouw.toml


def spoor(B, lijn, spoorwijdte=SPOORWIJDTE):
    """Tramspoor langs een lijn van punten: twee groefrails, vlak in de bestrating.

    De spoorwijdte is de afstand tussen de binnenkanten van de railkoppen. De groef voor de
    wielflens ligt aan de binnenkant. In een bocht lopen de naden over de deellijn, zodat er
    tussen twee stukken rail geen gat valt."""
    n = len(lijn)
    r = [(Vector(lijn[i + 1]) - Vector(lijn[i])).normalized() for i in range(n - 1)]
    dwars = []
    for i in range(n):
        t = (r[max(i - 1, 0)] + r[min(i, n - 2)]).normalized()
        dwars.append(Vector((-t.y, t.x, 0)))
    half = spoorwijdte / 2
    for s in (-1, 1):
        for (a, b, mat, z) in ((half, half + RAILKOP, "rail", 0.012), (half - GROEF, half, "roet", 0.004)):
            links = [Vector((*q, z)) + d * (a * s) for q, d in zip(lijn, dwars)]
            rechts = [Vector((*q, z)) + d * (b * s) for q, d in zip(lijn, dwars)]
            for i in range(n - 1):
                B.vlak(mat, [links[i], links[i + 1], rechts[i + 1], rechts[i]][:: s])


def boog(p0, hoek0, straal, graden, n=None):
    """Punten op een cirkelboog vanaf p0 in richting hoek0 (graden); positieve graden = linksom.

    Zonder n volgt het aantal stukken uit de straal: de koorde wijkt hoogstens 6 mm van de boog af."""
    if n is None:
        n = max(1, math.ceil(math.radians(abs(graden)) / (2 * math.acos(1 - 0.006 / straal))))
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


def mast(B, x, y, h=8.2, soort="vakwerk"):
    """Mast van de bovenleiding.

    vakwerk: vier hoekstijlen met één zigzag per zijde, een dichte voet en bovenin een buis met
    kragen (GN8177 links, GN5833 rechts, GN5834 bij de poort van het Oranje Hotel).
    buis: slanke stalen paal met een dikkere voet (F58063, langs de Spoorstraat)."""
    if soort == "buis":
        B.paal("mast", x, y, 0, 1.1, 0.13, 8)
        B.paal("mast", x, y, 1.1, h, 0.085, 6, 0.05)
        return
    b0, b1 = 0.28, 0.12
    z0, z1 = 0.25, 0.85 * h
    n = 12
    # vakken worden naar boven toe korter, evenredig met de breedte
    f = [(1 - (b1 / b0) ** (k / n)) / (1 - b1 / b0) for k in range(n + 1)]
    hoek = lambda t, i: Vector((x, y, z0 + (z1 - z0) * t)) + Vector(((-1, -1), (1, -1), (1, 1), (-1, 1))[i % 4] + (0,)) * (b0 + (b1 - b0) * t)
    for i in range(4):
        B.staaf("mast", hoek(0, i), hoek(1, i), 0.03, 3)
        for k in range(n):
            B.staaf("mast", hoek(f[k], i + k), hoek(f[k + 1], i + k + 1), 0.014, 3)
    B.doos("mast", x - 0.34, y - 0.34, 0, x + 0.34, y + 0.34, z0)
    B.doos("mast", x - b1 - 0.03, y - b1 - 0.03, z1 - 0.06, x + b1 + 0.03, y + b1 + 0.03, z1)
    B.paal("mast", x, y, z1, h, 0.06, 6)
    for z in (z1 + 0.35 * (h - z1), h - 0.12):
        B.paal("mast", x, y, z, z + 0.1, 0.1, 6)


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


def spoorlijn(sp):
    """Hartlijn van een spoor uit gebouw.toml: begin, richting en een rij rechte stukken en bogen."""
    lijn = [tuple(sp["begin_m"])]
    hoek = sp["richting_graden"]
    for stuk in sp["stukken"]:
        if stuk[0] == "recht":
            x, y = lijn[-1]
            lijn.append((x + stuk[1] * math.cos(math.radians(hoek)), y + stuk[1] * math.sin(math.radians(hoek))))
        else:
            lijn.extend(boog(lijn[-1], hoek, stuk[1], stuk[2])[1:])
            hoek += stuk[2]
    return lijn


def _voetpunt(p, lijn):
    """Het punt van de lijn dat het dichtst bij p ligt."""
    beste = None
    for a, b in zip(lijn, lijn[1:]):
        a, b = Vector(a), Vector(b)
        t = min(1.0, max(0.0, (p - a).dot(b - a) / (b - a).length_squared))
        q = a + (b - a) * t
        if beste is None or (q - p).length < (beste - p).length:
            beste = q
    return beste


def _kruisingen(p, q, lijn):
    """Punten waar het lijnstuk p-q de lijn kruist."""
    uit = []
    for a, b in zip(lijn, lijn[1:]):
        a, b = Vector(a), Vector(b)
        u, v, w = q - p, b - a, a - p
        n = u.x * v.y - u.y * v.x
        if abs(n) < 1e-9:
            continue
        t, s = (w.x * v.y - w.y * v.x) / n, (w.x * u.y - w.y * u.x) / n
        if 0 < t < 1 and 0 <= s < 1:
            uit.append(p + u * t)
    return uit


def _spandraad(B, van, via, naar=None):
    """Draad van bevestiging naar bevestiging, die onderweg de rijdraden draagt."""
    punten = [van, *via] + ([naar] if naar is not None else [])
    for p, q in zip(punten, punten[1:]):
        B.staaf("draad", p, q, 0.008, 3)


def bouw_tram(B, o):
    hd = o["rijdraad_hoogte_m"]
    draden = []
    for sp in o["sporen"]:
        lijn = spoorlijn(sp)
        spoor(B, lijn, sp.get("spoorwijdte_m", SPOORWIJDTE))
        if not sp.get("rijdraad", True):    # stoom- en dieseltram; de spandraden slaan dit spoor dan ook over
            continue
        draden.append(lijn)
        for p, q in zip(lijn, lijn[1:]):
            B.staaf("draad", Vector((*p, hd)), Vector((*q, hd)), 0.012, 3)
    z = Vector((0, 0, hd + 0.12))
    # masten: eerst de paren die in gebouw.toml staan, daarna elke losse mast naar de rijdraad ernaast
    masten = {}
    for (naam, x, y, h, soort) in o["masten"]:
        mast(B, x, y, h, soort)
        masten[naam] = Vector((x, y, h - 0.4))
    gebruikt = set()
    for van, naar in o["spandraden"]:
        p, q = masten[van], masten[naar]
        via = sorted((k for d in draden for k in _kruisingen(p.xy, q.xy, d)), key=lambda k: (k - p.xy).length)
        _spandraad(B, p, [k.to_3d() + z for k in via], q)
        gebruikt |= {van, naar}
    # ook de lichtmasten dragen de rijdraad (GN8177)
    los = [top for naam, top in masten.items() if naam not in gebruikt]
    los += [Vector((l[0], l[1], l[3] - 2.0)) for l in o["lantaarns"]]
    for top in los:
        via = sorted((_voetpunt(top.xy, d) for d in draden), key=lambda k: (k - top.xy).length)
        via = [k for k in via if (k - top.xy).length < min(30.0, (via[0] - top.xy).length + 4.5)]
        if via:
            _spandraad(B, top, [k.to_3d() + z for k in via])
    for (x, y, hoek) in o.get("trams", []):
        tram(B, x, y, hoek)
