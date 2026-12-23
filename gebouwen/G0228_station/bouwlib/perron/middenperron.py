"""Het middenperron met zijn kap (C5).

Ligging, lengte en hoofdvorm volgens de bladen: boog, lichtbanden, luifels en kolommen op hun plek. Spanten, gordingen,
hellingen en de gebouwtjes op het perron volgen in #35. Zie boom/C_perron/C5_middenperron/README.md.
"""
import math

from .ligging import Ligging

DELEN = 12


def bouw(B, D):
    lig = Ligging(D)
    kap = lig.kappen["middenperron"]
    z, over = lig.z, kap["overstek_m"]
    (k0, k1), (y0, y1) = kap["x_m"], kap["y_m"]
    x0, x1 = k0 - over, k1 + over
    lijn = _boog(kap, y0, y1, z)
    for (ya, za), (yb, zb) in zip(lijn, lijn[1:]):
        _plaat(B, "kapdak", (x0, x1), (ya, za), (yb, zb), kap["bedekking_m"])
    for hart, uit in ((y0, -1), (y1, 1)):           # uit = de kant van het spoor
        _zijde(B, kap, z, (x0, x1), hart, uit)
    vloer = z(kap["perron_op_m"])
    if B.detail >= 1:
        n = round((k1 - k0) / kap["spantafstand_m"])
        for j in range(n + 1):
            _steunpunt(B, kap, z, k0 + (k1 - k0) * j / n, (y0, y1), vloer, lijn)
    (p0, p1), (r0, r1) = kap["perron_x_m"], kap["perron_y_m"]
    B.doos("perron", p0, r0, z(-0.30), p1, r1, vloer)


def _boog(kap, y0, y1, z):
    """Bovenkant van het dak in (y, z), van de ene lichtband naar de andere."""
    in_m, voet = kap["boog_voet_m"]
    r, b = kap["boog_straal_m"], (y1 - y0) / 2 - in_m
    a, hart = math.asin(b / r), z(voet) - math.sqrt(r * r - b * b)
    r += kap["bedekking_m"]
    return [((y0 + y1) / 2 + r * math.sin(t), hart + r * math.cos(t))
            for t in (-a + 2 * a * i / DELEN for i in range(DELEN + 1))]


def _plaat(B, mat, xs, p, q, dik):
    """Dun vlak langs het perron, van boven en van onderen te zien; p en q in (y, z)."""
    (x0, x1), (ya, za), (yb, zb) = xs, *sorted((p, q))
    B.vlak(mat, [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)])
    B.vlak(mat, [(x1, ya, za - dik), (x0, ya, za - dik), (x0, yb, zb - dik), (x1, yb, zb - dik)])


def _zijde(B, kap, z, xs, hart, uit):
    """Lichtband met druiplijst en luifel aan één kant."""
    x0, x1 = xs
    glas, onder, boven = kap["lichtband_m"]
    halve, y = kap["kast_m"][1], hart + uit * glas
    B.doos("gietijzer", x0, y - 0.045, z(onder) - 0.10, x1, y + 0.045, z(onder) + 0.09)
    B.doos("gietijzer", x0, hart - uit * halve, z(boven) - 0.09, x1, hart + uit * kap["druiplijst_m"], z(boven))
    in_m, voet = kap["boog_voet_m"]
    B.doos("gietijzer", x0, hart - uit * in_m, z(boven), x1, hart - uit * (in_m - 0.03), z(voet))
    if not getattr(B, "web", False):                # in het webmodel wordt een ruit bij het bakken een dichte wand
        ruit = [(x0, y, z(onder)), (x1, y, z(onder)), (x1, y, z(boven)), (x0, y, z(boven))]
        B.vlak("kapglas", ruit)
        B.vlak("kapglas", ruit[::-1])
    (d0, h0), (d1, h1) = kap["luifel_m"]
    _plaat(B, "kapdak", xs, (hart + uit * d0, z(h0)), (hart + uit * d1, z(h1)), kap["bedekking_m"])
    B.doos("zink", x0, hart + uit * glas, z(h0) - 0.26, x1, hart + uit * d0, z(h0) - 0.24)      # goot


def _steunpunt(B, kap, z, x, rijen, vloer, lijn):
    """Kolommen met kast, uithouder en (van dichtbij) de boog van het spant."""
    onder, halve = kap["kast_m"]
    (d0, _), (d1, h1) = kap["luifel_m"]
    for hart, uit in zip(rijen, (-1, 1)):
        B.paal("gietijzer", x, hart, vloer, z(onder), 0.11, 8)
        B.doos("gietijzer", x - 0.06, hart - halve, z(onder), x + 0.06, hart + halve, z(kap["boog_voet_m"][1]))
        B.staaf("gietijzer", (x, hart, z(onder) + 0.10), (x, hart + uit * (d1 - 0.35), z(h1) - 0.42), 0.06)
    if B.detail >= 2:
        for (ya, za), (yb, zb) in zip(lijn, lijn[1:]):
            B.staaf("gietijzer", (x, ya, za - 0.23), (x, yb, zb - 0.23), 0.06)
