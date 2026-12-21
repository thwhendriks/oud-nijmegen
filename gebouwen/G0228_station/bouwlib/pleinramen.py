"""De pui en de gekoppelde hoge vensters aan het plein (GN8177, GN11218)."""
from .geo import boogpunten
from .uurwerk import vlak, rond

STEEN = "natuursteen"
STAAL = "gietijzer"


def tweelicht(B, st, o):
    """Een gemetselde ontlastingsboog en twee flauwere ijzeren bogen voor de bestaande ruit."""
    if B.detail == 0:
        return
    x, w, z, h, voet = (o[k] for k in ("u", "b", "z1", "boog", "z0"))
    links, rechts = x-w/2, x+w/2
    fijn = B.detail == 2 and not getattr(B, "web", False)
    n = 16 if fijn else 5
    basis = z+h*(.48 if abs(x) < .01 else .395)
    boven, (_, cz, straal) = boogpunten(x, w, z+.54*h, .48*h, 2*n)
    boven.reverse()
    for s in (-1, 1):
        m = x+s*w/4
        punten, (_, cy, r) = boogpunten(m, w/2, basis, .235*h, n)
        punten.reverse()
        for i, (p, q) in enumerate(zip(punten, punten[1:])):
            k = i if s < 0 else i+n
            vlak(B, st, "baksteen", [p, q, boven[k+1], boven[k]], -.033)
            if fijn:
                B.vlak("hardsteen", [st.p(*p, -.033), st.p(*p, -.233),
                                     st.p(*q, -.233), st.p(*q, -.033)])
            for a, b, d, mat in ((-.045, .045, -.017, STAAL), (.05, .091, -.015, "hardsteen")):
                if not fijn and a > 0:
                    continue
                def uit(t, afstand):
                    return t[0], t[1]+afstand*(t[1]-cy)/r
                vlak(B, st, mat, [uit(p, a), uit(q, a), uit(q, b), uit(p, b)], d)
        # Diepe neggen met dagkant, stijlen en een geprofileerde lekdorpel.
        u = x+s*w/2
        B.sdoos(st, "baksteen", u, u+s*.155, voet, z+.54*h, -.07, .054)
        if fijn:
            B.sdoos(st, "hardsteen", u, u+s*.083, voet-.012, voet+.081, -.13, .082)
            for k in range(3):
                v = voet+.075+.061*k
                B.sdoos(st, STAAL, m-w*.219, m+w*.219, v, v+.026, -.225, -.119)
        B.sdoos(st, STAAL, u, u-s*.064, voet, basis, -.242, -.017)
        if fijn:
            B.staaf("hardsteen", st.p(u+s*.041, voet, .059), st.p(u+s*.041, z+.54*h, .059), .033, 10)
            B.sdoos(st, STEEN, u-s*.049, u+s*.164, z+.43*h, z+.57*h, .055, .087)
            B.sdoos(st, STAAL, m-.014, m+.014, voet, basis+.226*h, -.279, -.255)
    # Radiale koppen met smalle voegen, natuursteen op de kruin en de twee schouders.
    def vergroot(p, t):
        k = 1+t/straal
        return x+(p[0]-x)*k, cz+(p[1]-cz)*k
    for i, (p, q) in enumerate(zip(boven, boven[1:])):
        sleutel = i in (0, n-1, n, 2*n-1) or (fijn and i in (1, 2*n-2))
        rand = [p, q, vergroot(q, .225), vergroot(p, .225)]
        if fijn:
            B.hex(STEEN if sleutel else "baksteen",
                  *[[st.p(*v, d) for v in rand] for d in (-.033, .074 if sleutel else .05)], rug=False)
            B.staaf("hardsteen", st.p(*p, .051), st.p(*rand[3], .051), .005)
            B.staaf("hardsteen", st.p(*rand[2], .053), st.p(*rand[3], .053), .023, 6)
        else:
            vlak(B, st, STEEN if sleutel else "baksteen", rand, .051)
    B.sdoos(st, STAAL, x-.058, x+.058, voet, basis+.065, -.254, -.011)
    B.sdoos(st, STEEN, links-.16, rechts+.16, voet-.127, voet, -.05, .132)
    if fijn:
        B.sdoos(st, "hardsteen", links-.14, rechts+.14, voet-.176, voet-.124, -.02, .087)
        B.sdoos(st, STAAL, x-.104, x+.104, basis-.07, basis+.025, -.08, .016)
    # Dunne bindroeden tussen de zwaardere windroeden, vlak tegen het glas.
    for j in range(1, 19 if fijn else 9):
        t = voet+(basis-voet)*j/(19 if fijn else 9)
        dik = .007 if fijn and j%2 else .017
        B.sdoos(st, STAAL, links+.045, rechts-.045, t-dik, t+dik, -.278, -.253)


def portaal(B, st, o, hoogte):
    """Dubbele paneeldeur onder het afgeschuinde hardstenen kalf. GN11218 toont de bladen open."""
    if B.detail == 0:
        return
    x, h, z = o["u"], o["b"]/2, o["z0"]
    top = z+hoogte
    fijn = B.detail == 2 and not getattr(B, "web", False)
    for s in (-1, 1):
        u = x+s*h
        B.sdoos(st, "hardsteen", u, u+s*.12, z, top+.06, -.06, .084)
        B.sdoos(st, "kozijn", u, u-s*.077, z, top, -.25, -.047)
        rand = [(u, top-.256), (u, top), (u-s*.206, top)]
        vlak(B, st, STEEN, rand, .08)
        if fijn:
            B.staaf(STEEN, st.p(*rand[0], .084), st.p(*rand[2], .084), .026, 8)
            B.staaf(STEEN, st.p(u+s*.09, z, .086), st.p(u+s*.09, top, .086), .027, 8)
        m = x+s*h/2
        a, b = m-h/2+.011, m+h/2-.011
        # Twee kleine ruiten boven twee lange. Onder het glas twee geprofileerde panelen.
        for p, q in ((a, a+.086), (b-.086, b), (m-.029, m+.029)):
            B.sdoos(st, "deur", p, q, z, top, -.225, -.108)
        for t, ht in ((z, .172), (z+.607, .075), (z+.87, .154), (top-.483, .067), (top-.115, .112)):
            B.sdoos(st, "deur", a, b, t, t+ht, -.222, -.104)
        B.sdoos(st, "deur", a, b, z+.15, z+.9, -.264, -.17)
        if not fijn:
            continue
        for p, q in ((a+.084, m-.029), (m+.029, b-.084)):
            for v, w in ((z+.171, z+.608), (z+.681, z+.872), (z+1.024, top-.483), (top-.416, top-.115)):
                lus = [(p, v), (q, v), (q, w), (p, w)]
                for va, vb in zip(lus, lus[1:]+lus[:1]):
                    B.staaf("deur", st.p(*va, -.107), st.p(*vb, -.107), .02, 8)
            B.sdoos(st, "deur", p+.032, q-.032, z+.201, z+.58, -.17, -.134)
            B.sdoos(st, "deur", p+.032, q-.032, z+.709, z+.845, -.17, -.134)
        for v in (z+.38, z+1.49, top-.25):
            B.staaf(STAAL, st.p(u-s*.077, v, -.057), st.p(u-s*.077, v+.16, -.057), .022, 10)
        greep = x+s*.072
        B.sdoos(st, "uurkoper", greep-.025, greep+.025, z+.89, z+1.32, -.108, -.091)
        for v in (z+.958, z+1.26):
            rond(B, st, "uurkoper", greep, v, .032, -.088, 12)
            B.staaf("uurkoper", st.p(greep, v, -.097), st.p(greep, v, -.016), .016, 10)
        B.staaf("uurkoper", st.p(greep, z+.949, -.016), st.p(greep, z+1.269, -.016), .019, 12)
        B.sdoos(st, "uurkoper", a+.019, b-.019, z+.036, z+.086, -.104, -.097)
    for v, w, d, mat in ((.0, .07, .09, STEEN), (.07, .257, .078, "hardsteen"),
                         (.257, .315, .12, STEEN), (.315, .367, .156, STEEN)):
        B.sdoos(st, mat, x-h-.12, x+h+.12, top+v, top+w, -.236, d)
