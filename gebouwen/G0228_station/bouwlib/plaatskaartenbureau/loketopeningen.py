"""B1.7.4 Glaswerk en loketopeningen: de ruiten, en per loket een toog met open mond voor het doorgeven."""
from math import cos, sin, pi
from ..interieur_detail import buis
from .kast import ACHTER, GLAS, HOUT, KOP, REGEL, TUSSEN, VOOR, balk, indeling, stappen


def bouw(B, h):
    st, z, blad = h.st, h.z, h.blad
    for _, _, _, lichten in indeling(h):
        # Zijruiten en bovenlichten, in de sponning achter de stijlen van de kast.
        for i, (l, r) in enumerate(lichten):
            balk(B, "ruit", st, stappen(h, l-.03, r+.03, B.detail != 1), z+(TUSSEN[1] if i == 1 else REGEL), z+KOP+.027,
                 GLAS-.003, GLAS+.003, False)
        # Voorlopige toog, passend tussen de stijlen (taak B1.7.4).
        l, r = lichten[1]
        u, geboorte, straal = (l+r)/2, z+1.325, .130
        boog = [(u-straal*cos(pi*j/16), geboorte+straal*sin(pi*j/16)) for j in range(17)]
        rand = [(l, geboorte)]+boog+[(r, geboorte)]
        for (a, p), (b, q) in zip(rand, rand[1:]):
            B.vlak(HOUT, [st.p(a, p, VOOR-.007), st.p(b, q, VOOR-.007), st.p(b, z+TUSSEN[0], VOOR-.007), st.p(a, z+TUSSEN[0], VOOR-.007)])
        for a, b in ((l, u-straal), (u+straal, r)):
            B.sdoos(st, HOUT, a, b, blad, geboorte, ACHTER, VOOR-.007, True)
        buis(B, HOUT, [st.p(a, q, VOOR-.004) for a, q in [(u-straal, blad)]+boog+[(u+straal, blad)]], .014, 8)
        B.sdoos(st, "inkt", l, r, blad, z+TUSSEN[0], -.37, -.362, True)
        B.sdoos(st, "messing", l+.01, r-.01, blad, blad+.012, ACHTER, h.uit-.045, True)
