"""Windvang, plaatsbewijzen en wachtkamer. Sierprofielen zijn invulling C."""
from math import cos, sin, pi
from .geo import Stelsel
from .interieur_detail import buis
from .interieur_ramen import tweelicht, hek
from .interieur_bogen import zuil, draai


def paneel(B, st, u, b, z, h, d=0, mat="eiken"):
    B.sdoos(st, mat, u-b/2, u+b/2, z, z+h, d-.055, d, rug=True)
    for s in (-1, 1):
        a = u+s*(b/2-.035)
        B.sdoos(st, "lijst", a-.035, a+.035, z, z+h, d, d+.036)
    for zz in (z, z+h-.07):
        B.sdoos(st, "lijst", u-b/2, u+b/2, zz, zz+.07, d, d+.036)


def glasdeur(B, st, u, b, z, h, doorzicht=False):
    for s in (-1, 1):
        a = u+s*b*.25
        paneel(B, st, a, b/2, z, h*.26)
        if not doorzicht:
            B.sdoos(st, "ruit", a-b*.25, a+b*.25, z+h*.26, z+h, -.07, -.05)
        for k in (-1, 0, 1):
            t = a+k*(b*.25-.03)
            B.sdoos(st, "eiken", t-.029, t+.029, z+h*.26, z+h, -.08, .045, rug=True)
        for f in (.26, .63, .75, .99):
            B.sdoos(st, "lijst", a-b*.25, a+b*.25, z+h*f-.04, z+h*f+.04, -.08, .05, rug=True)
        a -= s*b*.175
        B.staaf("messing", st.p(a, z+.96, .08), st.p(a, z+1.23, .08), .02, 6)


def kroon(B, st, l, r, z):
    for h, d, mat in [(-.12, .09, "lijst"), (-.04, .13, "eiken"), (.065, .18, "lijst")]:
        B.sdoos(st, mat, l-d, r+d, z+h, z+h+.085, -.1, d, rug=True)
    n = int((r-l)/.134)
    for i in range(n):
        u = l+(r-l)*(i+.5)/n
        B.sdoos(st, "eiken", u-.035, u+.035, z-.12, z-.04, .08, .135)


def windvang(B, p):
    B.kies("windvang")
    y = p.voor*p.data["windvang"]["aandeel"]
    b = p.b-p.d*2
    h = p.m["deur_hoogte_m"]*1.25
    for st, l, r, n in [(Stelsel((0, y, 0), (0, 1, 0)), -b, b, 5),
                        (Stelsel((b, 0, 0), (1, 0, 0)), p.d, y, 1),
                        (Stelsel((-b, y, 0), (-1, 0, 0)), 0, y-p.d, 1)]:
        stap = (r-l)/n
        for i in range(n):
            if n == 5 and i == n//2:
                for s in (-1, 1):
                    blad = Stelsel((s*stap/2, y, 0), (-s, 0, 0))
                    glasdeur(B, blad, -s*stap/4, stap/2, p.z, h, True)
            else:
                glasdeur(B, st, l+stap*(i+.5), stap, p.z, h, True)
        kroon(B, st, l, r, p.z+h)
    B.doos("eiken", -b, p.v, p.z+h, b, y, p.z+h+.15)


def loketten(B, p):
    B.kies("loketten")
    g = p.data["loketten"]
    z, y, a = p.z, p.na-g["terug_m"], p.achter-.23
    blad, lijst = z+g["blad_m"], z+g["lijst_m"]
    l, r = p.a+g["binnen_as_m"], p.b-g["binnen_as_m"]
    n = g["vakken"]
    stap = (r-l)/n
    st = Stelsel((0, y, 0), (0, -1, 0))
    for k in range(n):
        u = l+(k+.5)*stap
        for s in (-1, 1):
            paneel(B, st, u+s*stap*.25, stap/2, z, blad-z)
        # Donker loket met twee zijlichten, doorgeefopening en bord.
        B.sdoos(st, "ruit", u-stap/2, u+stap/2, blad, lijst, -.14, -.11, rug=True)
        for f in (-.5, -.23, 0, .23, .5):
            x = u+stap*f
            B.sdoos(st, "lijst", x-.036, x+.036, blad, lijst, -.13, .025, rug=True)
        for h in (.18, .63, 1.45):
            B.sdoos(st, "eiken", u-stap/2, u+stap/2, blad+h, blad+h+.06, -.11, .04)
        paneel(B, st, u, stap*.42, blad, .63, .051)
        B.sdoos(st, "inkt", u-.2, u+.2, blad, blad+.28, .055, .061)
        B.vlak("inkt", [st.p(u+.20*cos(i*pi/12), blad+.28+.2*sin(i*pi/12), .062)
                         for i in range(13)])
        x = u-stap*.36
        B.sdoos(st, "messing", x-.222, x+.222, blad+.23, blad+1.06, .04, .09)
        B.sdoos(st, "papier", x-.204, x+.204, blad+.25, blad+1.04, .09, .095)
        for i in range(12):
            h = blad+.35+.047*i
            B.sdoos(st, "inkt", x-.166, x+.13-.025*(i%3), h, h+.009, .095, .097)
        # Hek met gedraaide stijlen en doorlopende leuningen.
        x = u-stap*.5
        for j in range(4):
            yy = y-.34-j*.49
            B.paal("brons", x, yy, z, blad, .023, 6)
            for h in (.06, .84, 1):
                B.paal("messing", x, yy, z+h, z+h+.065, .038, 6)
        for h in (.14, .92, 1.06):
            B.staaf("brons", (x, y-.3, z+h), (x, yy, z+h), .023)
    for h, d, mat in [(blad, .36, "marmer"), (z+.09, .09, "lijst"), (z+.34, .12, "eiken")]:
        B.sdoos(st, mat, l-.1, r+.1, h-.07, h, -.1, d, rug=True)
    kroon(B, st, l, r, lijst)
    for s, x in [(-1, l), (1, r)]:
        zij = Stelsel((x, y, 0), (s, 0, 0))
        breed = a-y
        for j in range(3):
            glasdeur(B, zij, s*breed*(j+.5)/3, breed/3, z, lijst-z)
        kroon(B, zij, min(0, s*breed), max(0, s*breed), lijst)

    def kap(x, t, dh=0):
        return (x, (a+y)/2+(a-y)*cos(t)/2, lijst+.128+g["kap_m"]*sin(t)+dh)

    # Gebogen houten dak met metalen roeden en een kam van palmetten.
    for i in range(18):
        t, t1 = i*pi/18, (i+1)*pi/18
        B.vlak("kap", [kap(l, t), kap(l, t1), kap(r, t1), kap(r, t)])
        for k in range(n*3+1):
            x = l+(r-l)*k/(n*3)
            B.staaf("lijst", kap(x, t, .018), kap(x, t1, .018), .025)
    for x in (l, r):
        B.vlak("kap", [kap(x, k*pi/18) for k in range(19)])
    for k in range(n*3+1):
        x, yy, zz = kap(l+(r-l)*k/(n*3), pi/2)
        draai(B, x, yy, zz, [(0, .071, "brons"), (.095, .029, "brons"),
                             (.186, .047, "brons"), (.238, .026, "brons"),
                             (.257, .041, "brons"), (.302, .019, "brons"),
                             (.325, 0, "brons")], 12)
        for s in (-1, 1):
            pad = [(x, yy, zz+.056), (x+.073*s, yy, zz+.064)]
            for j in range(19):
                hoek, w = j*.3927, .069-.0029*j
                pad.append((x+s*(.088+w*sin(hoek)), yy, zz+.137-w*cos(hoek)))
            buis(B, "brons", pad, .014, 6)
            buis(B, "brons", [(x, yy, zz+.177), (x+s*.058, yy, zz+.218),
                              (x+s*.087, yy, zz+.256)], [.014, .03, .003], 7)
    B.staaf("brons", kap(l, pi/2), kap(r, pi/2), .052, 6)


    # Buig zowel de roeden als de panelen mee om de twee voorhoeken.
    straal = g["hoekstraal_m"]
    for mat, punten in B.v:
        for punt in punten:
            dx = abs(punt.x)-(r-straal)
            dy = y+straal-punt.y
            if dx > 0 and 0 < dy < straal+.39:
                f = max(dx, dy)/(dx*dx+dy*dy)**.5
                punt.x += (1 if punt.x > 0 else -1)*dx*(f-1)
                punt.y += dy*(1-f)


def bank(B, st, u, z, b):
    for j in range(5):
        d = j*.099
        B.sdoos(st, "lijst", u, u+b, z+.42, z+.47, d, d+.09, rug=True)
    for x in (u+.16, u+b-.16):
        for d in (.035, .395):
            B.sdoos(st, "eiken", x-.042, x+.042, z, z+.42, d, d+.07, rug=True)
        for d in (0, .48):
            B.staaf("lijst", st.p(x, z, d), st.p(x, z+.42, .48-d), .04)


def wachtkamer(B, p):
    B.kies("buffet")
    l, r, v, a, z = p.wl, p.wr, p.wv, p.wa-1.1, p.wz
    top = p.wtop-.38
    breed = r-l
    for f in (1/3, 2/3):
        x = l+breed*f
        for k in (.34, .82):
            zuil(B, x, v+(a-v)*k, z, top-z, .194, True)
        B.doos("eiken", x-.21, v, top, x+.21, a, p.wtop)
        B.doos("lijst", x-.24, v, top-.04, x+.24, a, top+.04)
    for i in range(24):
        y = v+(a-v)*(i+.5)/24
        B.doos("lijst", l, y-.045, p.wtop-.11, r, y+.045, p.wtop)
    st = Stelsel((0, a, 0), (0, -1, 0))
    for k in range(3):
        x = l+breed*(k+.5)/3
        b = p.w["raam_breedte_m"]*.64
        glasdeur(B, st, x, 2*b, z, p.w["raam_geboorte_m"]-z, True)
        for s in (-1, 1):
            B.sdoos(st, "kalk", x+s*b, x+s*breed/6, z, p.wtop, -.12, 0, rug=True)
            B.sdoos(st, "lijst", x+s*b-.087, x+s*b+.087, z, top-.79, 0, .119)
        B.sdoos(st, "kalk", x-b, x+b, p.w["raam_geboorte_m"], p.wtop, -.12, 0)
        kroon(B, st, x-b, x+b, p.w["raam_geboorte_m"])
    st = Stelsel((r, a, 0), (-1, 0, 0))
    st2 = Stelsel((l, v, 0), (1, 0, 0))
    for s in (st, st2):
        for i in range(15):
            b = (p.wa-v)/15
            paneel(B, s, b*(i+.5)-(p.wa-a if s == st else 0), b, z, 1.45, .08, "room")
        B.sdoos(s, "lijst", 0, a-v, z+1.43, z+1.51, 0, .16)
    bank(B, st, a-v-2.95, z, 2.85)
    bank(B, st2, 1, z, a-v-2)
    h = p.data["loketten"]["blad_m"]
    for i in range(7):
        paneel(B, st, .35+(i+.5)*.57, .57, z, h, 1.12, "room")
    B.sdoos(st, "marmer", .24, 4.45, z+h, z+h+.065, 0, 1.23, rug=True)
    B.sdoos(st, "ruit", .55, 4.2, z+h, z+2.67, .18, .22)
    for i in range(5):
        B.sdoos(st, "eiken", .5, 4.25, z+h+.38*i, z+h+.06+.38*i, .215, .42, rug=True)
    for u in (.52, 1.6, 2.76, 4.2):
        B.sdoos(st, "lijst", u-.06, u+.06, z+h, z+2.72, .22, .43)
    kroon(B, st, .48, 4.3, z+2.72)
    for u in (2.18, 5.26):
        paneel(B, st, u, .49, z+3.06, 1.14, .04, "inkt")


def wijzerplaat(B, st, u, z, r, d):
    """Doorschijnende wijzerplaat in het ronde venster (F33161): natuurstenen rand in de wand,
    twee ijzeren ringen met de uren ertussen en een ster in het midden. De cijfers zijn streepjes."""
    from math import cos, sin, pi

    def ring(mat, r0, r1, diep, n=48):
        for k in range(n):
            a, b = 2*pi*k/n, 2*pi*(k+1)/n
            B.vlak(mat, [st.p(u+r0*cos(a), z+r0*sin(a), diep), st.p(u+r1*cos(a), z+r1*sin(a), diep),
                         st.p(u+r1*cos(b), z+r1*sin(b), diep), st.p(u+r0*cos(b), z+r0*sin(b), diep)])

    ring("steen", r, r+.2, .012)
    ring("snijwerk", r+.2, r+.27, .03)
    g = d+.02
    ring("ijzer", r*.94, r, g)
    ring("ijzer", r*.66, r*.69, g)
    ring("ijzer", r*.2, r*.23, g)
    uren = [3, 1, 2, 3, 4, 1, 2, 3, 4, 2, 1, 2]     # aantal streepjes per uur, als XII, I, II, ...
    for h, n in enumerate(uren):
        a = pi/2-2*pi*h/12
        for k in range(n):
            t = (k-(n-1)/2)*.055
            c, s_ = cos(a+t), sin(a+t)
            b = .011
            B.vlak("ijzer", [st.p(u+r*.72*c+b*s_, z+r*.72*s_-b*c, g), st.p(u+r*.91*c+b*s_, z+r*.91*s_-b*c, g),
                             st.p(u+r*.91*c-b*s_, z+r*.91*s_+b*c, g), st.p(u+r*.72*c-b*s_, z+r*.72*s_+b*c, g)])
    for k in range(16):
        a = 2*pi*k/16
        lang = r*(.62 if k % 2 == 0 else .42)
        c, s_ = cos(a), sin(a)
        b = .028
        B.vlak("ijzer", [st.p(u+r*.2*c+b*s_, z+r*.2*s_-b*c, g), st.p(u+lang*c, z+lang*s_, g),
                         st.p(u+r*.2*c-b*s_, z+r*.2*s_+b*c, g)])


def wandwerk(B, p, st, lengte, gaten, naam):
    """Alle stijlen, boogjes en wandstroken afzetten op de werkelijke neggen."""
    from .interieur_bogen import boog, gestreept
    z = p.z if naam == "hal" else p.wz
    B.kies("betimmering" if naam == "hal" else "buffet")
    laag = []
    for l, r, rand, d in gaten:
        hart = (l+r)/2
        voet = min(z for x, z in rand)
        top = max(z for x, z in rand)
        aanzet = max(z for x, z in rand if x == l)
        deur = abs(voet-z) < .02
        if voet < z+2:
            laag.append((l, r, voet, top))
        if len(rand) > 20:
            # ronde opening: de doorschijnende wijzerplaat van F33161
            wijzerplaat(B, st, hart, (voet+top)/2, (r-l)/2, d)
            continue
        if deur:
            glasdeur(B, st, hart, r-l, voet, aanzet-voet, True)
        else:
            B.sdoos(st, "steen", l-.1, r+.1, voet-.124, voet, d+.01, .11, rug=True)
            # Bij de kopgevels eindigt het vleugeldak in de negge.
            # Schuif het hele binnenkozijn daar tot op het pleistervlak.
            zij = naam == "hal" and abs(st.n.x) > .99
            tweelicht(B, st, l, r, voet, aanzet, top, max(d, -.031) if zij else d)
        begin = B.merk()
        boog(B, st, hart, aanzet, (r-l)/2, top-aanzet, .135, .065, n=12)
        if naam == "hal" and abs(st.n.x) > .99:
            # De vleugeldaken eindigen ín deze muur. Beperk de achterzijde
            # van het sierprofiel tot het pleistervlak, buiten de negge.
            B.knip(begin, st.o, -st.n)

    if naam == "wachtkamer":
        return
    if not laag:
        # Blinde arcade aan de kopwand. Dienstdeuren naar ZN36252.
        n = 6
        stap = lengte/n
        for i in range(n):
            u = (i+.5)*stap
            boog(B, st, u, z+4.18, stap*.448, stap*.423, .213, .113, n=14)
            if i:
                x = stap*i
                B.sdoos(st, "steen", x-.14, x+.14, z, z+4.18, 0, .13)
                B.sdoos(st, "snijwerk", x-.215, x+.215, z+3.99, z+4.23, .1, .24)
            if i in (2, 3):
                b = p.m["deur_breedte_m"]*.78
                laag.append((u-b/2, u+b/2, z, z+2.55))
                paneel(B, st, u, b, z, 2.26, .119)
                for k in (-1, 1):
                    paneel(B, st, u+k*b/4, b*.46, z+.19, 1.87, .154)
                boog(B, st, u, z+2.26, b/2, .22, .14, .127, n=10)
            else:
                paneel(B, st, u, stap*.61, z+1.52, .99, .079, "papier")
                for k in range(7):
                    B.sdoos(st, "voet", u-.39, u+.38, z+1.73+.08*k,
                            z+1.74+.08*k, .079, .081)
        bank(B, st, .35, z, stap*1.6)
    else:
        # De galerij ligt onder de hoge vensters. De bovenlichten boven de deuren (F33161) liggen eronder.
        boven = min((min(z for x, z in rand) for l, r, rand, d in gaten
                     if min(z for x, z in rand) > z+4.5), default=p.top)
        lijst = boven-.14
        B.sdoos(st, "steen", 0, lengte, lijst-.16, lijst, -.01, .345, rug=True)
        B.sdoos(st, "snijwerk", 0, lengte, lijst-.04, lijst+.05, .32, .385)
        B.sdoos(st, "steen", 0, lengte, lijst-.15, lijst-.112, .33, .372)
        for i in range(int(lengte/.094)):
            x = i*.094
            B.sdoos(st, "snijwerk", x, x+.053, lijst-.117, lijst-.038, .341, .367)
        ramen = sorted((l+r)/2 for l, r, rand, d in gaten if min(q[1] for q in rand) > z+4.5 and len(rand) <= 20)
        for i, u in enumerate(ramen):
            links = 0 if i == 0 else (u+ramen[i-1])/2
            rechts = lengte if i == len(ramen)-1 else (u+ramen[i+1])/2
            hek(B, st, u, min(u-links, rechts-u), lijst)
            if i:
                for h, k, b in [(0, .185, .129), (.185, .795, .094), (.795, .923, .134)]:
                    B.sdoos(st, "steen", links-b, links+b, lijst+h, lijst+k, 0, .358)
                if boven+.9 < p.top:
                    q = st.p(links, boven+.9, .141)
                    gestreept(B, q.x, q.y, q.z-.128, p.top-.07, .117)
        assen = sorted((l+r)/2 for l, r, voet, _ in laag)
        for i, u in enumerate(assen):
            b = min(u-.23, lengte-u-.23, (assen[1]-assen[0])/2)
            boog(B, st, u, lijst-1.42, b*.93, .997, .26, .138, n=16)
            posities = [(u+assen[i-1])/2] if i else [u-b]
            if i == len(assen)-1:
                posities.append(u+b)
            for x in posities:
                B.sdoos(st, "steen", x-.14, x+.14, z, lijst-1.41, 0, .12)
                B.sdoos(st, "snijwerk", x-.21, x+.21, lijst-1.59, lijst-1.37, 0, .2)
    for a, b, mat, uit in [(0, .18, "voet", .085), (.18, 1.25, "ruitjes", .042),
                           (1.25, 1.34, "steen", .075), (2.68, 2.81, "steen", .023),
                           (3.99, 4.12, "steen", .023), (5.66, 5.79, "steen", .024)]:
        start = 0
        for l, r, voet, top in sorted(laag):
            if voet < z+b and top > z+a:
                if l > start:
                    B.sdoos(st, mat, start, l, z+a, z+b, -.01, uit)
                start = r
        if start < lengte:
            B.sdoos(st, mat, start, lengte, z+a, z+b, -.01, uit)
