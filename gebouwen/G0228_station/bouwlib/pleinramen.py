"""De pui en de gekoppelde hoge vensters aan het plein (GN8177, GN11218)."""
import math

from .beelden.klei import zet
from .geo import boogstenen, fijn, gedraaid, omlijsting
from .postingang import loofwerk
from .uurwerk import vlak, rond

STEEN = "natuursteen"
STAAL = "gietijzer"


def halfvenster(u, breedte, dorpel, geboorte, boog, **anders):
    """Opening voor een hoog halvenster aan het plein. Geboorte en boog staan in gebouw.toml als die van één ronde boog tot de kruin;
    gebouwd is het gat onder een segmentboog met dezelfde kruin (3205, F65727)."""
    return dict(u=u, b=breedte, z0=dorpel, z1=geboorte + .54 * boog, boog=.48 * boog, glas="glas_lood", delen=2, kalf=[], sier=False,
                kozijn=STAAL, **anders)


def tweelicht(B, st, o, lagen=()):
    """Metselwerk van een halvenster: een ontlastingsboog, een dagkant die in twee stappen terugspringt en twee lichten onder een eigen
    boogje, met een gemetseld zuiltje ertussen (3205, 3206; van dichtbij op F65727).

    o: de opening voor gevel(), met de segmentboog als bovenkant. lagen: de speklagen, die om dagkant en zuiltje heen lopen.
    o["roos"]: het venster staat onder het ronde venster, dus zonder ontlastingsboog.
    """
    if B.detail == 0:
        return
    x, w, zs, pijl, voet = (o[k] for k in ("u", "b", "z1", "boog", "z0"))
    half, vol = w / 2, fijn(B)
    stap, stijl = .1, .1                            # breedte van een stap en halve breedte van het zuiltje (3206, F65727)
    straal = (half * half + pijl * pijl) / (2 * pijl)
    zc = zs + pijl - straal
    vlakken = (-.07, -.14) if vol else (-.1, -.1)   # diepte van de stappen, op het oog van F65727 (C)
    glas = -.28
    licht = (half - 2 * stap - stijl) / 2           # halve breedte van een licht
    basis, rijs = zs - (.125 if o.get("roos") else .302) * pijl, .49 * pijl
    voetblok = voet + .22
    banden = [(z, h) for z, h, _, _ in lagen if z > voetblok and z + h < basis]

    def lagen_over(z0, z1):
        """Stukken (onder, boven, materiaal) van een stijl: een lichte voet en daarna baksteen met de speklagen."""
        uit, z = [(z0, voetblok, STEEN)], voetblok
        for za, h in sorted(banden):
            uit += [(z, za, "baksteen"), (za, za + h, STEEN)]
            z = za + h
        return uit + [(z, z1, "baksteen")]

    def boven(u, r):
        return zc + (r * r - (u - x) ** 2) ** .5

    k0, k1, k2 = .13 * half, .5 * half, .72 * half
    onder = max([z + h for z, h, _, _ in lagen if z + h < zs], default=zs - .2)
    if not o.get("roos"):
        omlijsting(B, st, x, half, zs, pijl, {"ring_m": .25, "blokken_m": [k0, [k1, k2]], "aanzet_m": [half + .2, onder],
                                                "dorpel_m": [half + .15, *(voet + z for z in o.get("dorpelblok", (-.15, .2)))]}, dag=-vlakken[0])
    r1 = straal - stap                              # de binnenkant van de eerste stap
    # dagkant: twee stappen van metselwerk, de buitenste onder een eigen rollaag met de blokken op dezelfde plaats
    for k, d in enumerate(vlakken if vol else vlakken[:1]):
        breed = stap if vol else 2 * stap
        for s in (-1, 1):
            u0, u1 = sorted((x + s * (half - k * stap), x + s * (half - k * stap - breed)))
            for za, zb, mat in lagen_over(voet, basis if k or not vol else zs):
                B.sdoos(st, mat, u0, u1, za, zb, glas, d)
    if vol:
        eind = math.asin((half - stap) / r1)
        hoeken = [math.asin(q / straal) for q in (k0, k1, k2)]
        boogstenen(B, st, x, zc, r1, stap, (-eind, eind), [(-hoeken[2], -hoeken[1]), (-hoeken[0], hoeken[0]), (hoeken[1], hoeken[2])], d=vlakken[0], dag=stap * .7)
        for s in (-1, 1):                           # het hoekje tussen de stijl en het eind van de rollaag
            hoek = [(x + s * (half - stap), zs), (x + s * half, zs), *((x + s * q * math.sin(eind), zc + q * math.cos(eind)) for q in (straal, r1))]
            B.vlak("baksteen", [st.p(*q, vlakken[0]) for q in hoek[::s]])
        n = 20
        rand = [(x + r1 * math.sin(eind * (2 * i / n - 1)), zc + r1 * math.cos(eind * (2 * i / n - 1))) for i in range(n + 1)]
        for p, q in zip(rand, rand[1:]):
            B.vlak("baksteen", [st.p(*p, vlakken[1]), st.p(*q, vlakken[1]), st.p(*q, vlakken[0]), st.p(*p, vlakken[0])])
    # het veld onder de boog, tot op de boogjes van de lichten
    d, r = vlakken[1], r1 if vol else straal
    buiten = half - stap if vol else half
    ry = (licht * licht + rijs * rijs) / (2 * rijs)
    cy, eind = basis + rijs - ry, math.asin(licht / ry)
    n = 12 if vol else 4
    for s in (-1, 1):
        m = x + s * (stijl + licht)
        boog = [(m + ry * math.sin(eind * (2 * i / n - 1)), cy + ry * math.cos(eind * (2 * i / n - 1))) for i in range(n + 1)]
        zij = sorted(((x + s * (stijl + 2 * licht), basis), (x + s * buiten, basis)))
        for p, q in [*zip(boog, boog[1:]), zij]:
            B.vlak("baksteen", [st.p(*p, d), st.p(*q, d), st.p(q[0], max(q[1], boven(q[0], r)), d), st.p(p[0], max(p[1], boven(p[0], r)), d)])
        for p, q in zip(boog, boog[1:]):            # de onderkant van het boogje
            B.vlak("baksteen", [st.p(*p, glas), st.p(*q, glas), st.p(*q, d), st.p(*p, d)])
        if vol:
            a = min(eind, math.asin(min(1, (licht + stap) / (ry + .15))))       # de boogjes raken elkaar boven het zuiltje
            boogstenen(B, st, m, cy, ry, .15, (-a, a), [(-.075 / ry, .075 / ry)], d=d)
    B.vlak("baksteen", [st.p(x - stijl, basis, d), st.p(x + stijl, basis, d), st.p(x + stijl, boven(x + stijl, r), d), st.p(x - stijl, boven(x - stijl, r), d)])
    # het zuiltje: rond, met de speklagen eromheen, op een lichte voet en met een lichte kop
    for za, zb, mat in lagen_over(voet, basis)[1:]:
        if vol:
            B.staaf(mat, st.p(x, za, d - .08), st.p(x, zb, d - .08), stijl, 14)
        else:
            B.sdoos(st, mat, x - .08, x + .08, za, zb, glas, d)
    B.sdoos(st, STEEN, x - .12, x + .12, voet, voetblok, glas, d + .045)
    if vol:                                         # een ronde kop onder een vierkant dekblok (F65727)
        gedraaid(B, st, x, d - .08, STEEN, [(stijl, basis - .32), (stijl + .025, basis - .3), (stijl + .025, basis - .27), (stijl + .004, basis - .24), (stijl + .025, basis - .06)])
    B.sdoos(st, STEEN, x - .13, x + .13, basis - (.06 if vol else .1), basis + .08, glas, d + .045)
    if vol and o.get("roos"):                       # de knop met bladeren onder het ronde venster (F65727); de vorm van de bladeren is C
        zet(B, st.__class__(st.p(x, basis - .12, d + .04), st.n), STEEN, loofwerk(900), schaal=.6, breed=1.15, diep=2.2, ribbe=50)
    # lekdorpel en ijzeren roeden, vlak tegen het glas
    B.sdoos(st, STEEN, x - half - .16, x + half + .16, voet - .127, voet, -.05, .132)
    if vol:
        B.sdoos(st, "hardsteen", x - half - .14, x + half + .14, voet - .176, voet - .124, -.02, .087)
    n = 19 if vol else 9
    for s in (-1, 1):
        m = x + s * (stijl + licht)
        for j in range(1, n):
            t, dik = voet + (basis - voet) * j / n, .007 if vol and j % 2 else .017
            B.sdoos(st, STAAL, m - licht, m + licht, t - dik, t + dik, glas + .002, glas + .027)
        if vol:
            for u in (m - licht, m + licht - .03):
                B.sdoos(st, STAAL, u, u + .03, voet, basis + .09, glas + .001, glas + .035)
            for k in range(3):
                v = voet + .075 + .061 * k
                B.sdoos(st, STAAL, m - licht, m + licht, v, v + .026, glas + .055, glas + .16)


def portaal(B, st, o, hoogte):
    """Dubbele paneeldeur onder het afgeschuinde hardstenen kalf. GN11218 toont de bladen open."""
    if B.detail == 0:
        return
    x, h, z = o["u"], o["b"]/2, o["z0"]
    top = z+hoogte
    vol = fijn(B)
    for s in (-1, 1):
        u = x+s*h
        B.sdoos(st, "hardsteen", u, u+s*.12, z, top+.06, -.06, .084)
        B.sdoos(st, "kozijn", u, u-s*.077, z, top, -.25, -.047)
        rand = [(u, top-.256), (u, top), (u-s*.206, top)]
        vlak(B, st, STEEN, rand, .08)
        if vol:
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
        if not vol:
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
