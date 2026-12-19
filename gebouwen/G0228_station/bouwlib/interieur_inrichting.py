"""Windvang, plaatsbewijzen en wachtkamer. Sierprofielen zijn invulling C."""
from math import cos, sin, pi
from .geo import Stelsel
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
        draai(B, x, yy, zz, [(0, .14, "brons"), (.1, .065, "brons"),
                             (.22, .13, "brons"), (.36, 0, "brons")], 5)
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
