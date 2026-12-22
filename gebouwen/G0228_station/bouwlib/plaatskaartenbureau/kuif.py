"""B1.7.5 Kuif: de rij palmetten met spiegelende krullen bovenop de kap."""
from math import cos, sin
from ..interieur_bogen import draai
from ..interieur_detail import buis
from .kap import ribben


def bouw(B, h):
    y, z = (h.achter+h.y)/2, h.lijst+.128+h.g["kap_m"]
    for x in ribben(h):
        draai(B, x, y, z, [(0, .071, "brons"), (.095, .029, "brons"),
                           (.186, .047, "brons"), (.238, .026, "brons"),
                           (.257, .041, "brons"), (.302, .019, "brons"),
                           (.325, 0, "brons")], 12)
        for s in (-1, 1):
            pad = [(x, y, z+.056), (x+.073*s, y, z+.064)]
            for j in range(19):
                hoek, w = j*.3927, .069-.0029*j
                pad.append((x+s*(.088+w*sin(hoek)), y, z+.137-w*cos(hoek)))
            buis(B, "brons", pad, .014, 6)
            buis(B, "brons", [(x, y, z+.177), (x+s*.058, y, z+.218),
                              (x+s*.087, y, z+.256)], [.014, .03, .003], 7)
    B.staaf("brons", (h.links, y, z), (h.rechts, y, z), .052, 6)
