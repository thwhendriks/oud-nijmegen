"""Het middenperron met zijn kap en gebouwen (C5).

Voorlopig een segmentboog op palen boven een vlak perron, als massa: ligging en lengte zijn een schatting uit
luchtfoto 809779. Zie boom/C_perron/C5_middenperron/README.md.
"""
import math

from .ligging import Ligging

DELEN = 12


def bouw(B, D):
    lig = Ligging(D)
    kap, hp = lig.kappen["middenperron"], lig.p["perron_hoogte_m"]
    (x0, x1), (y0, y1) = kap["x_m"], kap["y_m"]
    voet, kruin = kap["hoogte_voet_m"], kap["hoogte_kruin_m"]
    b, h = y1 - y0, kruin - voet
    r = (b * b / 4 + h * h) / (2 * h)
    a = math.asin(b / 2 / r)
    hoeken = [a - 2 * a * i / DELEN for i in range(DELEN + 1)]
    lijn = [((y0 + y1) / 2 - r * math.sin(t), kruin - r + r * math.cos(t)) for t in hoeken]
    for (ya, za), (yb, zb) in zip(lijn, lijn[1:]):
        B.vlak("kapdak", [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)])
        B.vlak("kapdak", [(x1, ya, za - 0.06), (x0, ya, za - 0.06), (x0, yb, zb - 0.06), (x1, yb, zb - 0.06)])
    if B.detail >= 1:
        n = max(1, round((x1 - x0) / kap["spantafstand_m"]))
        for j in range(n + 1):
            x = x0 + (x1 - x0) * j / n
            for y in (y0 + 0.3, y1 - 0.3):
                B.paal("gietijzer", x, y, hp, voet, 0.11, 8)
            if B.detail >= 2:
                for (ya, za), (yb, zb) in zip(lijn, lijn[1:]):
                    B.staaf("gietijzer", (x, ya, za - 0.12), (x, yb, zb - 0.12), 0.05)
    B.doos("perron", x0 - 2.0, y0, 0, x1 + 2.0, y1 + 1.5, hp)
