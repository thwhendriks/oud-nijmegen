"""Het middenperron (C5): de kap, het perron met zijn openingen en trappen, en de gebouwtjes.

Zie boom/C_perron/C5_middenperron/README.md.
"""
from . import middengebouwtjes, middenkap, middenvloer


def bouw(B, D):
    middenkap.bouw(B, D)
    middenvloer.bouw(B, D)
    middengebouwtjes.bouw(B, D)
