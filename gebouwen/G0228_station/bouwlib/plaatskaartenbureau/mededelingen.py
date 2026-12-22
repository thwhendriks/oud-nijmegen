"""B1.7.8 Mededelingen achter het glas: per loket één aankondiging naast de opening."""


def bouw(B, h):
    st, blad = h.st, h.blad
    for _, _, u in h.vakken():
        # Een bord met een rand en een korte kopregel.
        x = u-.494
        for mat, w, hoog, d in (("eiken", .185, .404, .081), ("beslag", .17, .39, .091),
                                ("papier", .158, .378, .097)):
            B.sdoos(st, mat, x-w, x+w, blad+.684-hoog, blad+.684+hoog, d-.015, d, True)
        for i in range(12):
            hh = blad+.381+.048*i
            b = .123 if i < 10 else .069
            B.sdoos(st, "inkt", x-b, x+b-.014*(i%3), hh, hh+(.016 if i == 11 else .006), .097, .099)
