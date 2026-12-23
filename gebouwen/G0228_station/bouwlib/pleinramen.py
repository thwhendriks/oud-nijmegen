"""De ingangen en vensters onder de luifel en de gekoppelde hoge vensters aan het plein (GN8177, GN11218)."""
import math

from .beelden.klei import zet
from .geo import boogstenen, fijn, gedraaid, omlijsting, voor
from .penanten import dagkant, rijen
from .perrongevel import _Boog, _dagkant_recht, _lagen, _rij, lichtveld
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
    o["afzaat"]: hoogte van het schuine metselwerk onder het glas.
    o["roeden"]: de hoogten van de zware roeden.
    o["roos"]: het venster onder het ronde venster (raam_midden in gebouw.toml, met klok = [hoogte, straal]). Daar is geen ontlastingsboog:
    de boogjes sluiten op de ring van de klok aan.
    """
    if B.detail == 0:
        return
    x, w, zs, pijl, voet = (o[k] for k in ("u", "b", "z1", "boog", "z0"))
    half, vol, roos = w / 2, fijn(B), o.get("roos")
    stap, stijl = (roos["stap_m"], roos["stijl_m"]) if roos else (.1, .1)       # breedte van een stap en halve breedte van het zuiltje (3206, F65727)
    straal = (half * half + pijl * pijl) / (2 * pijl)
    zc = zs + pijl - straal
    vlakken = (-.07, -.14) if vol else (-.1, -.1)   # diepte van de stappen, op het oog van F65727 (C)
    glas = -roos["glas_m"] if roos else -.28
    licht = (half - 2 * stap - stijl) / 2           # halve breedte van een licht
    basis, rijs = (roos["kruin_m"] - roos["boog_m"], roos["boog_m"]) if roos else (zs - .302 * pijl, .49 * pijl)
    voetblok = voet + o["afzaat"]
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

    def schuinblok(u0, u1, d, zijden):
        """Licht blok aan de voet van een stijl, dat met de afzaat mee naar voren loopt (3205, F65727)."""
        onder, top = (voet, -.004), (voetblok, d)
        B.vlak(STEEN, [st.p(u0, *onder), st.p(u1, *onder), st.p(u1, *top), st.p(u0, *top)])
        for u in zijden:
            B.vlak(STEEN, [st.p(u, voet, glas), st.p(u, *onder), st.p(u, *top), st.p(u, voetblok, glas)][::1 if u == u0 else -1])

    k0, k1, k2 = .13 * half, .5 * half, .72 * half
    onder = max([z + h for z, h, _, _ in lagen if z + h < zs], default=zs - .2)
    if not roos:
        omlijsting(B, st, x, half, zs, pijl, {"ring_m": .25, "blokken_m": [k0, [k1, k2]], "aanzet_m": [half + .2, onder],
                                                "dorpel_m": [half + .15, *(voet + z for z in o.get("dorpelblok", (-.15, .2)))]}, dag=-vlakken[0])
    r1 = straal - stap                              # de binnenkant van de eerste stap
    # dagkant: twee stappen van metselwerk, de buitenste onder een eigen rollaag met de blokken op dezelfde plaats
    for k, d in enumerate(vlakken if vol else vlakken[:1]):
        breed = stap if vol else 2 * stap
        for s in (-1, 1):
            u0, u1 = sorted((x + s * (half - k * stap), x + s * (half - k * stap - breed)))
            stukken = lagen_over(voet, basis if k or not vol else zs)
            if roos:                                # tot achter de ring, met een licht blok bij de aanzet van de boogjes
                za = stukken.pop()[0]
                za = stukken.pop()[0] if stukken[-1][2] == STEEN else za
                stukken += [(za, roos["aanzet_m"], STEEN), (roos["aanzet_m"], roos["klok"][0], "baksteen")]
            schuinblok(u0, u1, d, (u1 if s < 0 else u0,))
            for za, zb, mat in stukken:
                if za > voet:
                    B.sdoos(st, mat, u0, u1, za, zb, glas, d)
                if roos and not k:                      # de dagkant van het nisvlak tot de eerste stap
                    B.vlak(mat, [st.p(x + s * half, z, q) for z, q in ((za, 0), (za, d), (zb, d), (zb, 0))][::s])
    if vol and not roos:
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
    if roos:
        _onder_de_klok(B, st, x, d, glas, stijl, licht, basis, ry, cy, roos)
    for s in (-1, 1) if not roos else ():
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
    if not roos:
        B.vlak("baksteen", [st.p(x - stijl, basis, d), st.p(x + stijl, basis, d), st.p(x + stijl, boven(x + stijl, r), d), st.p(x - stijl, boven(x - stijl, r), d)])
    # het zuiltje: rond, met de speklagen eromheen, op een lichte voet en met een lichte kop
    dz = glas + .034 if roos else d - .08           # onder de klok steekt het 0,13 m voor het glas uit (959-3211)
    dk = dz + stijl + .025 if vol else d + .045     # voorkant van voet en dekblok
    for za, zb, mat in lagen_over(voet, basis)[1:]:
        if vol:
            B.staaf(mat, st.p(x, za, dz), st.p(x, zb, dz), stijl, 14)
        else:
            B.sdoos(st, mat, x - .08, x + .08, za, zb, glas, d)
    schuinblok(x - .12, x + .12, dk, (x - .12, x + .12))
    B.sdoos(st, STEEN, x - .12, x + .12, voetblok - .002, voetblok, glas, dk)
    if vol:
        gedraaid(B, st, x, dz, STEEN, [(stijl + .02, voetblok), (stijl + .02, voetblok + .03), (stijl + .006, voetblok + .045), (stijl + .016, voetblok + .06), (stijl, voetblok + .09)])
    if vol:                                         # een ronde kop onder een vierkant dekblok (F65727)
        gedraaid(B, st, x, dz, STEEN, [(stijl, basis - .32), (stijl + .025, basis - .3), (stijl + .025, basis - .27), (stijl + .004, basis - .24), (stijl + .025, basis - .06)])
    B.sdoos(st, STEEN, x - .13, x + .13, basis - (.06 if vol else .1), basis + .08, glas, dk)
    if vol and roos:                                # de knop met bladeren onder het ronde venster (F65727); de vorm van de bladeren is C
        zet(B, st.__class__(st.p(x, basis + .02, dk), st.n), STEEN, loofwerk(900), schaal=.9, breed=1.15, diep=2.2, ribbe=50)
    # lekdorpel, met daarboven de afzaat: schuin metselwerk van zes rijen stenen op hun kant (3205, F65727)
    B.sdoos(st, STEEN, x - half - .16, x + half + .16, voet - .127, voet + .004, glas if roos else -.05, .132)     # net boven het metselwerk, anders vallen ze samen
    if vol:
        B.sdoos(st, "hardsteen", x - half - .14, x + half + .14, voet - .176, voet - .124, -.02, .087)
    for s in (-1, 1):
        m = x + s * (stijl + licht)
        rijen(B, st, m - licht, m + licht, (voet, -.006), (voetblok, glas + .004), 6 if vol else 1, .012 if vol else .004)
        for t in (t for t in o["roeden"] if t < basis - .1):
            B.sdoos(st, STAAL, m - licht, m + licht, t - .014, t + .014, glas + .002, glas + .03)
        if vol:
            B.sdoos(st, STAAL, m - licht, m + licht, voetblok, voetblok + .022, glas + .001, glas + .035)
            for u in (m - licht, m + licht - .03):
                B.sdoos(st, STAAL, u, u + .03, voetblok, basis + .09, glas + .001, glas + .035)


def _onder_de_klok(B, st, x, d, glas, stijl, licht, basis, ry, cy, m):
    """Tussen de twee middelste lichten en de ring van de klok: per licht een rollaag met een lichte rand eromheen, in het midden steen tot aan
    de ring en opzij een driehoekje glas (3205, F65727; van binnen F33161)."""
    vol = fijn(B)
    (zk, rk), eind = m["klok"], math.asin(licht / ry)
    ring = rk + m["ring_m"]
    r1, r2 = ry + m["rollaag_m"], ry + m["rollaag_m"] + m["rand_m"]
    kant, tot = stijl + 2 * licht, m["glas_vanaf_m"]
    n = 12 if vol else 4

    def klok(u):
        return zk - math.sqrt(max(0.0, ring * ring - u * u))

    for s in (-1, 1):
        hart = stijl + licht                        # u loopt vanaf het hart van het venster naar buiten

        def rand(u):
            return cy + math.sqrt(r2 * r2 - (u - hart) ** 2)

        def onder(u):
            return cy + math.sqrt(max(0.0, ry * ry - (u - hart) ** 2)) if stijl < u < kant else basis

        def plat(mat, punten, diep=d):
            B.vlak(mat, [st.p(x + s * u, z, diep) for u, z in punten][::s])

        boog = [hart + ry * math.sin(eind * (2 * i / n - 1)) for i in range(n + 1)]
        plat(STEEN, [(0, basis), (stijl, basis), (stijl, rand(stijl)), (0, rand(0))])
        for a, b in zip(boog, boog[1:]):
            plat("baksteen", [(a, onder(a)), (b, onder(b)), (b, rand(b)), (a, rand(a))])
            B.vlak("baksteen", [st.p(x + s * u, onder(u), q) for u, q in ((a, glas), (b, glas), (b, d), (a, d))][::s])
        k = 6 if vol else 2
        us = [tot * i / k for i in range(k + 1)]
        for a, b in zip(us, us[1:]):                # het stenen veld tot achter de ring
            plat(STEEN, [(a, rand(a)), (b, rand(b)), (b, klok(b) + .06), (a, klok(a) + .06)])
        us = [tot + (kant - tot) * i / k for i in range(k + 1)]
        for a, b in zip(us, us[1:]):                # de lichte bovenkant van de rand in de driehoek
            B.vlak(STEEN, [st.p(x + s * u, rand(u), q) for u, q in ((a, d), (b, d), (b, glas), (a, glas))][::s])
        B.vlak(STEEN, [st.p(x + s * tot, z, q) for z, q in ((rand(tot), d), (rand(tot), glas), (klok(tot), glas), (klok(tot), d))][::s])
        B.vlak("glas_lood", [st.p(x + s * u, z, glas) for u, z in ((tot, rand(tot) - .02), (kant, rand(kant) - .02), (kant, klok(kant) + .05), (tot, klok(tot) + .05))][::s])
        # de rollaag en de rand; naar buiten lopen ze door tot over de stap, in het midden raken ze elkaar
        if vol:
            boogstenen(B, st, x + s * hart, cy, ry, m["rollaag_m"], (-eind, eind), [(-.075 / ry, .075 / ry)], d=d)
        q = 16 if vol else 4
        a0, a1 = sorted((-s * math.asin(hart / r2), s * math.asin(min(1, (licht + m["stap_m"]) / r2))))
        for i in range(q):
            a, b = a0 + (a1 - a0) * i / q, a0 + (a1 - a0) * (i + 1) / q
            p = [[x + s * hart + e * math.sin(t), cy + e * math.cos(t)] for e, t in ((r1, a), (r1, b), (r2, b), (r2, a))]
            B.vlak(STEEN, [st.p(*c, d + .02) for c in p])
            B.vlak(STEEN, [st.p(*p[0], d), st.p(*p[1], d), st.p(*p[1], d + .02), st.p(*p[0], d + .02)])
            B.vlak(STEEN, [st.p(*p[2], d), st.p(*p[3], d), st.p(*p[3], d + .02), st.p(*p[2], d + .02)])
    B.vlak("glas_lood", [st.p(x + u, z, glas) for u, z in ((-kant, m["voet_m"]), (kant, m["voet_m"]), (kant, m["kruin_m"] + .03), (-kant, m["kruin_m"] + .03))])
    # de onderkant van de ring boven de lichten
    t = math.asin(min(1, (kant + m["stap_m"]) / ring))
    q = 24 if vol else 8
    rij = [(x + ring * math.sin(t * (2 * i / q - 1)), zk - ring * math.cos(t * (2 * i / q - 1))) for i in range(q + 1)]
    for a, b in zip(rij, rij[1:]):
        B.vlak(STEEN, [st.p(*a, 0), st.p(*b, 0), st.p(*b, glas), st.p(*a, glas)][::-1])


def onderopening(B, st, x, soort, aantal, m, stappen, zg, pijl, lagen, vloer, deur_h):
    """Een ingang of venster onder de luifel (A2.5, A1.3): de getrapte dagkant met de boog erboven, de lichten met elk een eigen boogje, en
    daaronder de deur of het onderste deel van het venster.

    st: het gevelvlak. soort: risaliet, deur of raam. aantal: twee of drie lichten naast elkaar. m: onder_luifel in gebouw.toml.
    stappen, zg en pijl: de dagkant en de geboorte en pijl van de buitenste boog. lagen: de waterslag en daarna de speklagen.
    """
    if B.detail == 0:
        return
    vol, buiten, raam = fijn(B), stappen[0][0], soort == "raam"
    v = m["venster"]
    onder = v["rollaag_m"][-1][0] if raam else vloer
    neut = sum(lagen[0][:2])
    dagkant(B, st, x, onder, zg, pijl, stappen, lagen, neut)
    if B.detail >= 2:
        k0, k1, k2 = .13 * buiten, .5 * buiten, .72 * buiten
        omlijsting(B, st, x, buiten, zg, pijl, {"ring_m": .22, "blokken_m": [k0, [k1, k2]],
                                                "aanzet_m": [buiten + .2, max(z + h for z, h, _, _ in lagen if z + h < zg)]}, dag=.1)
    naad = stappen[-1][0]                           # het vlak van de lichten ligt achter de laatste stap
    sp = st.__class__(st.p(x, 0, -stappen[-1][1]), st.n)
    half, af, (draam, glas) = m["half_m"][soort], m["afschuining_m"], m["raam_m"]
    zl, zv, zr, uit = m["dorpel_m"]
    boog = _Boog.licht(naad, zg, pijl * naad / buiten)

    def licht(u, w, maat):
        kruin, p = m["kruin_m"][maat]
        r = (w * w + p * p) / (2 * p)
        return _Boog(w + af, r + af, kruin - r, u)

    if aantal == 3:
        stijl, f = m["stijl_m"]["drie"], m["licht_verhouding"]
        c = (half - stijl) / (1 + 2 * f)
        lichten = [licht(-half + f * c, f * c, "zij"), licht(0, c, "midden"), licht(half - f * c, f * c, "zij")]
    else:
        w = (half - m["stijl_m"]["twee"] / 2) / 2
        lichten = [licht(w - half, w, "twee"), licht(half - w, w, "twee")]
    g = min(q.geboorte() for q in lichten)
    steen = [[z, z + h] for z, h, _, _ in lagen[1:] if z < g]
    steen[-1][1] = g                                # de kop van de stijl is licht tot de geboorte van de boogjes (GN11218)
    maten = {**m, "vlak_d_m": 0.0, "raam_d_m": draam, "boogsteen": "rollaag"}
    kolommen = lichtveld(B, sp, maten, boog, 0.0, lichten, steen, zv, zl, glas)
    ruit = _Boog.licht(half + .03, g + .02, boog.z(0) - .1 - g - .02)
    B.vlak("glas_lood", [sp.p(u, z, glas) for u, z in ruit.omtrek(0.0, zl - .05, 8)])
    if not raam:
        B.vlak(STEEN, [sp.p(-naad, zr, uit), sp.p(naad, zr, uit), sp.p(naad, zv, 0), sp.p(-naad, zv, 0)])
        B.vlak("hardsteen", [sp.p(-buiten, vloer, stappen[-1][1]), sp.p(buiten, vloer, stappen[-1][1]),
                             sp.p(buiten, vloer, -m["deur_diep_m"]), sp.p(-buiten, vloer, -m["deur_diep_m"])])
        portaal(B, sp, dict(u=0, b=2 * half, z0=vloer), deur_h, naad - half, zr, uit)
        B.vlak("glas", [sp.p(u, z, -.15) for u, z in ((-half, vloer), (half, vloer), (half, vloer + deur_h), (-half, vloer + deur_h))])
        return
    # het onderste deel van het venster: twee rechte lichten onder de lichte dorpel, op een schuine rollaag (3205, GN11218)
    za, zo = v["dorpel_onder_m"], v["onder_m"]
    laag = v["rollaag_m"]
    B.vlak(STEEN, [sp.p(-naad, za, 0), sp.p(naad, za, 0), sp.p(naad, zv, 0), sp.p(-naad, zv, 0)])
    blok, spits = m["voet_m"] if vol else (0, 0)
    z0 = laag[1][0]
    for i, (a, b) in enumerate(kolommen):
        for p, q, mat in _lagen([s for s in steen if s[0] < za], z0 + blok + spits, za):
            B.vlak(mat, [sp.p(a, p, 0), sp.p(b, p, 0), sp.p(b, q, 0), sp.p(a, q, 0)])
        if vol:
            p, q = (a if i == 0 else a - af), (b if i == len(kolommen) - 1 else b + af)
            B.vlak(STEEN, [sp.p(*e, 0) for e in ((p, z0 + blok), (p, z0), (q, z0), (q, z0 + blok), (b, z0 + blok + spits), (a, z0 + blok + spits))])
    for q in lichten:
        w = q.half - af
        for s in (-1, 1):
            _dagkant_recht(B, sp, maten, _lagen([k for k in steen if k[0] < za], z0 + blok + spits, za), q.u + s * q.half, s, draam)
            if vol:
                e = q.u + s * w
                _rij(B, sp, STEEN, [(e, z0, 0), (e, z0, draam)], [(e, z0 + blok, 0), (e, z0 + blok, draam)], s)
                _rij(B, sp, STEEN, [(e, z0 + blok, 0), (e, z0 + blok, -af), (e, z0 + blok, draam)],
                     [(q.u + s * q.half, z0 + blok + spits, 0), (e, z0 + blok + spits, -af), (e, z0 + blok + spits, draam)], s)
        a, b = q.u - w, q.u + w
        B.vlak(STEEN, [sp.p(a - af, za, draam), sp.p(b + af, za, draam), sp.p(b + af, za, 0), sp.p(a - af, za, 0)])
        for u0, u1, p, r in ((a, a + .03, zo, za), (b - .03, b, zo, za), (a + .03, b - .03, za - .03, za), (a + .03, b - .03, zo, zo + .03)):
            B.sdoos(sp, STAAL, u0, u1, p, r, glas, draam)
        if vol:                                     # de ronde lijst onder de dorpel, en de bindroeden
            B.staaf(STEEN, sp.p(a - af, za + .012, .004), sp.p(b + af, za + .012, .004), .026, 8)
            begin, rij = m["roeden_m"]
            for j in range(-10, 0):
                t = begin + j * rij
                if j % 2 == 0 and zo + .1 < t < za - .1:
                    B.sdoos(sp, STAAL, a, b, t - .006, t + .006, glas + .006, glas + .016)
    B.vlak("glas_lood", [sp.p(u, z, glas) for u, z in ((-half, zo), (half, zo), (half, za), (-half, za))])
    for (z1, d1), (z2, d2) in zip(laag, laag[1:]):
        mat = STEEN if d2 <= 0 else "rollaag"
        w = naad if d2 <= 0 else buiten
        B.vlak(mat, [sp.p(-w, z2, d2), sp.p(w, z2, d2), sp.p(w, z1, d1), sp.p(-w, z1, d1)])
    breed, top = v["blok_m"]                        # de lichte blokken waar de rollaag tegen de wangen eindigt
    if B.detail >= 2:
        for s in (-1, 1):
            a, b = sorted((s * buiten, s * (buiten + breed)))
            B.sdoos(sp, STEEN, a, b, onder, top, stappen[-1][1], stappen[-1][1] + voor(B, .03, "blok"))


def portaal(B, st, o, hoogte, post, lijst, uit):
    """Dubbele paneeldeur onder het afgeschuinde kalf van lichte steen. GN11218 toont de bladen open.

    post: breedte van de posten naast de deur. lijst en uit: bovenkant en uitsteek van de lijst onder de dorpel van de lichten."""
    if B.detail == 0:
        return
    x, h, z = o["u"], o["b"]/2, o["z0"]
    top = z+hoogte
    vol = fijn(B)
    for s in (-1, 1):
        u = x+s*h
        B.sdoos(st, "hardsteen", u, u+s*post, z, top+.06, -.045, .05)
        B.sdoos(st, "kozijn", u, u-s*.077, z, top, -.188, -.035)
        rand = [(u, top-.256), (u, top), (u-s*.206, top)]
        vlak(B, st, STEEN, rand[::s], .046)
        if vol:
            B.staaf(STEEN, st.p(*rand[0], .05), st.p(*rand[2], .05), .026, 8)
            B.staaf(STEEN, st.p(u+s*post*.7, z, .05), st.p(u+s*post*.7, top, .05), .022, 8)
        m = x+s*h/2
        a, b = m-h/2+.011, m+h/2-.011
        # Twee kleine ruiten boven twee lange. Onder het glas twee geprofileerde panelen.
        for p, q in ((a, a+.086), (b-.086, b), (m-.029, m+.029)):
            B.sdoos(st, "deur", p, q, z, top, -.17, -.081)
        for t, ht in ((z, .172), (z+.607, .075), (z+.87, .154), (top-.483, .067), (top-.115, .112)):
            B.sdoos(st, "deur", a, b, t, t+ht, -.167, -.078)
        B.sdoos(st, "deur", a, b, z+.15, z+.9, -.198, -.128)
        if not vol:
            continue
        for p, q in ((a+.084, m-.029), (m+.029, b-.084)):
            for v, w in ((z+.171, z+.608), (z+.681, z+.872), (z+1.024, top-.483), (top-.416, top-.115)):
                lus = [(p, v), (q, v), (q, w), (p, w)]
                for va, vb in zip(lus, lus[1:]+lus[:1]):
                    B.staaf("deur", st.p(*va, -.08), st.p(*vb, -.08), .02, 8)
            B.sdoos(st, "deur", p+.032, q-.032, z+.201, z+.58, -.128, -.1)
            B.sdoos(st, "deur", p+.032, q-.032, z+.709, z+.845, -.128, -.1)
        for v in (z+.38, z+1.49, top-.25):
            B.staaf(STAAL, st.p(u-s*.077, v, -.043), st.p(u-s*.077, v+.16, -.043), .022, 10)
        greep = x+s*.072
        B.sdoos(st, "uurkoper", greep-.025, greep+.025, z+.89, z+1.32, -.081, -.066)
        for v in (z+.958, z+1.26):
            rond(B, st, "uurkoper", greep, v, .032, -.063, 12)
            B.staaf("uurkoper", st.p(greep, v, -.072), st.p(greep, v, .008), .016, 10)
        B.staaf("uurkoper", st.p(greep, z+.949, .008), st.p(greep, z+1.269, .008), .019, 12)
        B.sdoos(st, "uurkoper", a+.019, b-.019, z+.036, z+.086, -.078, -.072)
    # Van onder naar boven: een lijst, de vlakke latei en een holle lijst onder de rand van de dorpel (GN11218).
    w, zh = h+post, lijst-.02
    B.sdoos(st, STEEN, x-w, x+w, top, top+.06, -.177, .062)
    B.sdoos(st, STEEN, x-w, x+w, top+.06, zh-.085, -.177, .045)
    hol = [(zh-.085+.085*math.sin(a), .05+(uit-.05)*(1-math.cos(a))) for a in (math.pi/2*i/(5 if vol else 1) for i in range(6 if vol else 2))]
    for (z0, d0), (z1, d1) in zip([(zh-.085, .045), *hol], [*hol, (lijst, uit)]):
        B.vlak(STEEN, [st.p(x-w, z0, d0), st.p(x+w, z0, d0), st.p(x+w, z1, d1), st.p(x-w, z1, d1)])
