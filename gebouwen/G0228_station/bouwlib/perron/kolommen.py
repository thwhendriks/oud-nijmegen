"""Gietijzeren kolommen onder de kappen (C1.5).

Voorlopig: een gladde kolom onder elk spant van de hoge kap en elk karbeel van de lage kap, zodat de kappen ergens op staan.
De typen A tot en met E van HUA 959-3224-1 (scan 08-12) komen met C1.5: zie boom/C_perron/C1_overkapping_hoofdperron/C1.5_kolommen.md.
"""
from .ligging import Ligging


def bouw(B, D):
    if B.detail < 1:
        return
    lig = Ligging(D)
    top = lig.z(lig.kap["spant"]["west"]["been_onder_m"][1])
    lage = lig.kap["lage_kap"]
    y_land, y_rij2 = lage["goot_y_m"]
    x0, x1 = lage["rij2_x_m"]
    plekken = [(x, lig.y_rij1) for x in lig.spanten]
    plekken += [(x0 + lage["veld_m"] * i, y_rij2) for i in range(round((x1 - x0) / lage["veld_m"]) + 1)]
    plekken += [(x, y_land) for x in lage["eiland_x_m"]]
    for x, y in plekken:
        B.paal("gietijzer", x, y, lig.p["perron_hoogte_m"], top, 0.11, 8)
