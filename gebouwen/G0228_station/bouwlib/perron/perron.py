"""Het hoofdperron: verharding, afschot en perronrand (C2).

Voorlopig één vlakke doos onder de hoge kap, zoals het was vóór C2. Zie boom/C_perron/C2_hoofdperron/README.md.
"""
from .ligging import Ligging


def bouw(B, D):
    lig = Ligging(D)
    y0, y1 = lig.kap["y_m"]
    B.doos("perron", lig.x0 - 2.0, y0, 0, lig.x1 + 2.0, y1 + 1.5, lig.p["perron_hoogte_m"])
