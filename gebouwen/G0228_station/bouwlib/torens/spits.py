"""Torenspits (F7): de leien spits, de bekroning erop en de dakkapelletjes.

Dossier: boom/F_terugkerend/F7_torenspits.md. Gedeeld door de drie torens in deze map.
"""
import math
from ..geo import dakkapel


def spits(B, cx, cy, r_voet, z_goot, z_spits, seg=16, dak="lei"):
    """Rechte kegel van de dakvoet (straal r_voet op z_goot) naar de punt op z_spits."""
    B.ring(dak, cx, cy, r_voet, z_goot, 0.0, z_spits, seg)


def bekroning(B, cx, cy, z_spits, z_top):
    """Pinakel met windvaan: paal, twee loden kegeltjes en een vaantje."""
    B.paal("gietijzer", cx, cy, z_spits - 0.3, z_top, 0.035, 5)
    B.ring("lood", cx, cy, 0.16, z_spits + 0.25, 0.0, z_spits + 0.6, 6)
    B.ring("lood", cx, cy, 0.0, z_spits - 0.05, 0.16, z_spits + 0.25, 6)
    zt = z_top - 0.45
    B.vlak("gietijzer", [(cx, cy, zt), (cx + 0.45, cy, zt + 0.02), (cx + 0.45, cy, zt + 0.28), (cx, cy, zt + 0.3)])


def dakkapelletjes(B, cx, cy, r_voet, z_goot, z_spits):
    """Vier kleine dakkapellen op de spits, op 22 procent van de spitshoogte."""
    hs = z_spits - z_goot
    for ang in (-math.pi / 2, math.pi / 2, 0, math.pi):
        zz = z_goot + hs * 0.22
        rr = r_voet * (1 - 0.22)
        dakkapel(B, cx + rr * math.cos(ang), cy + rr * math.sin(ang), zz, (math.cos(ang), math.sin(ang), 0), b=0.4, h=0.5, diep=0.5)
