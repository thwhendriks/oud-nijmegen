"""Het middenperron (C5): de kap, het perron en de gebouwtjes.

De kap staat in middenkap.py. Zie boom/C_perron/C5_middenperron/README.md.
"""
from . import middenkap
from .ligging import Ligging


def bouw(B, D):
    middenkap.bouw(B, D)
    B.kies("perronzijde")
    lig = Ligging(D)
    kap = lig.kappen["middenperron"]
    (p0, p1), (r0, r1) = kap["perron_x_m"], kap["perron_y_m"]
    B.doos("perron", p0, r0, lig.z(kap["perron_op_m"]) - 1.30, p1, r1, lig.z(kap["perron_op_m"]))
