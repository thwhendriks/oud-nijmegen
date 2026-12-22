"""B1.7.4 Glaswerk en loketopeningen: de ruiten, en per loket een toog met open mond voor het doorgeven."""
from math import cos, sin, pi
from ..interieur_detail import buis
from .kast import KROON


def bouw(B, h):
    st, blad, lijst = h.st, h.blad, h.lijst-KROON
    for links, rechts, u in h.vakken():
        # Zijruiten en bovenlichten.
        for x0, x1 in ((links, u-.335), (u+.335, rechts), (u-.335, u+.335)):
            h.band(B, "ruit", x0, x1, blad+.62 if x0 == u-.335 else blad, lijst, -.116, -.109)
        B.sdoos(st, "eiken", u-.335, u+.335, blad+.495, blad+.632, -.11, .049, True)
        for s in (-1, 1):
            x = u+s*.261
            B.sdoos(st, "eiken", x-.07, x+.07, blad, blad+.52, -.11, .052, True)
            B.staaf("messing", st.p(u+.192*s, blad, .057), st.p(u+.192*s, blad+.305, .057), .015, 10)
        pad = [st.p(u+.194*cos(j*pi/24), blad+.303+.194*sin(j*pi/24), .055) for j in range(25)]
        buis(B, "lijst", pad, .034, 10)
        B.sdoos(st, "inkt", u-.224, u+.224, blad, blad+.504, -.37, -.362, True)
        B.sdoos(st, "messing", u-.228, u+.228, blad, blad+.016, .027, h.uit-.045, True)
