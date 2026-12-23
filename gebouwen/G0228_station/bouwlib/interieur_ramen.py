"""Tweelichten, afgeleid van de gebouwde dagmaten."""
from .interieur_detail import buis


def tweelicht(B, st, l, r, voet, aanzet, top, d, aantal=2):
    stijlen = [l+(r-l)*i/aantal for i in range(aantal+1)]
    diep = d+.046
    hoogte = aanzet-voet
    vlucht = min((top-aanzet)*.44, .092*(r-l))
    for x in stijlen:
        b = .048 if x not in (l, r) else .076
        B.sdoos(st, "snijwerk", x-b, x+b, voet, aanzet, d+.009, .048)
        B.sdoos(st, "steen", x-b*.73, x+b*.73, voet, aanzet, .048, .068)
    for i, (links, rechts) in enumerate(zip(stijlen, stijlen[1:])):
        a = links+(.073 if links == l else .046)
        b = rechts-(.073 if rechts == r else .046)
        extra = (top-aanzet)*.466 if aantal == 3 and i == 1 else 0
        for x in (a, b):
            B.sdoos(st, "ijzer", x-.018, x+.018, voet, aanzet+extra, d+.012, diep)
            B.staaf("staal", st.p(x, voet, diep), st.p(x, aanzet+extra, diep), .009, 10)
        n = max(2, round(hoogte/.46))
        for i in range(2*n):
            h = voet+hoogte*i/(2*n)
            if i%2:
                B.staaf("ijzer", st.p(a, h, diep), st.p(b, h, diep), .005, 6)
            else:
                B.sdoos(st, "ijzer", a, b, h-.011, h+.011, d+.008, diep+.008)
                for x in (a, b):
                    B.sdoos(st, "staal", x-.023, x+.023, h-.021, h+.021, diep, diep+.018)
        # Twee flauwe segmentbogen onder de doorgaande ontlastingsboog.
        pad = []
        for j in range(17):
            t = j/16
            u, h = a+t*(b-a), aanzet+extra+4*t*(1-t)*vlucht
            pad.append(st.p(u, h, diep))
            if j and vlucht:
                x, z = vorig
                B.vlak("snijwerk", [st.p(x, z, diep), st.p(u, h, diep),
                                     st.p(u, top, diep), st.p(x, top, diep)])
                B.vlak("steen", [st.p(x, z, diep), st.p(u, h, diep),
                                 st.p(u, h, .04), st.p(x, z, .04)])
            vorig = u, h
        buis(B, "ijzer", pad, .019, 10)
        buis(B, "snijwerk", [q+st.n*(.036-diep) for q in pad], .033, 10)
    if vlucht:
        for x in stijlen:
            w = .076 if x in (l, r) else .048
            B.sdoos(st, "snijwerk", x-w, x+w, aanzet, top, d+.015, diep+.003)

