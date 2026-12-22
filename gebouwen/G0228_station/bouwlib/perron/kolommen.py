"""Gietijzeren kolommen onder de kappen (C1.5).

Voorlopig: een gladde kolom onder elk spant van de hoge kap, zodat de kap ergens op staat. De typen A tot en met E van
HUA 959-3224-1 (scan 08-12) komen met C1.5: zie boom/C_perron/C1_overkapping_hoofdperron/C1.5_kolommen.md.
"""
from .ligging import Ligging


def bouw(B, D):
    if B.detail < 1:
        return
    lig = Ligging(D)
    top = lig.z(lig.kap["spant"]["west"]["been_onder_m"][1])
    for x in lig.spanten:
        B.paal("gietijzer", x, lig.y_rij1, lig.p["perron_hoogte_m"], top, 0.11, 8)
