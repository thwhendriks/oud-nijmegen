"""Windvang, plaatsbewijzen en wachtkamer. Sierprofielen zijn invulling C."""
from math import cos, sin, pi
from .geo import Stelsel
from math import acos
from mathutils import Vector
from .interieur_detail import buis as sierbuis
from .interieur_bureau import windvang, loketten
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
    """Wachtkamer derde klasse naar 959-3203 en F33162. De pleinwand en de zuidwand staan niet op de foto."""
    B.kies("buffet")
    k, w = p.data["wachtkamer"], p.data["buffet"]
    l, r, v, a, z = p.wl, p.wr, p.wv, p.wa, p.wz
    top, lam, deur = k["hoogte_m"], w["lambrisering"], w["deuren"]
    for i in range(1, int((r-l)/k["vloerdeel_m"])+1):          # voegen tussen de vloerdelen, naar het perron toe
        x = l+i*k["vloerdeel_m"]
        B.vlak("inkt", [(x-.002, v, z+.0024), (x+.002, v, z+.0024), (x+.002, a, z+.0024), (x-.002, a, z+.0024)])
    for x in k["zuilen_x_m"]:
        for y in k["zuilen_y_m"]:
            wachtzuil(B, l+x, v+y, z, w["zuil"])
    wachtplafond(B, p, z)

    # perrongevel
    st = Stelsel((l, a, 0), (0, -1, 0))
    b, c, boven = deur["dagmaat_m"], deur["stijl_m"], deur["kader_m"][1]
    rand = [0]+[x+s*b for x in deur["assen_m"] for s in (-1, 1)]+[r-l]
    for u0, u1 in zip(rand[::2], rand[1::2]):
        B.vlak("kalk", [st.p(u0, z), st.p(u1, z), st.p(u1, z+boven), st.p(u0, z+boven)])
    B.vlak("kalk", [st.p(0, z+boven), st.p(r-l, z+boven), st.p(r-l, z+top), st.p(0, z+top)])
    for x in deur["assen_m"]:
        deurkader(B, st, x, z, deur)
        perrondeur(B, st, x, z, deur)
    pijler = lam["muurpijler_m"][0]/2+.03
    stukken = [0]
    for x in deur["assen_m"]:
        stukken += [x-c, x+c]
    stukken.append(r-l)
    for u0, u1 in zip(stukken[::2], stukken[1::2]):
        delen = [u0, *(x+s*pijler for x in k["zuilen_x_m"] if u0 < x < u1 for s in (-1, 1)), u1]
        for q0, q1 in zip(delen[::2], delen[1::2]):
            lambris(B, st, q0, q1, z, lam)
    for x in k["zuilen_x_m"]:
        muurpijler(B, st, x, z, w, lam)
    leiding = w["leiding"]
    q0, q1 = (x+s*lam["muurpijler_m"][0]/2 for x, s in zip(k["zuilen_x_m"], (1, -1)))
    B.staaf("voet", st.p(q0, z+leiding["h_m"][0], .02), st.p(q1, z+leiding["h_m"][1], .02), .011, 6)
    q0, h1, h0 = leiding["tak_m"]
    B.staaf("voet", st.p(q0, z+h0, .02), st.p(q0, z+h1, .02), .011, 6)

    st = Stelsel((r, a, 0), (-1, 0, 0))
    noordwand(B, p, st, z, top)
    wachtbank(B, st, a-v, z, w["bank"])
    toonbank(B, p, z)

    # pleinwand en zuidwand: de lambrisering loopt door tot onder de vensters (C)
    # de maten van de vensters staan per bouwlaag onder "vensters" zodra A7.5 is samengevoegd
    raam = p.w.get("vensters", {}).get("beneden") or {k: p.w["raam_"+k] for k in ("breedte_m", "dorpel_m")}
    half, dorpel = raam["breedte_m"]/2, raam["dorpel_m"]-z
    st = Stelsel((r, v, 0), (0, 1, 0))
    ramen = [(r-x-half, r-x+half, dorpel) for x in p.w["assen_voor_m"]]
    delen = [0, *sorted(r-l-x+s*pijler for x in k["zuilen_x_m"] for s in (-1, 1)), r-l]
    for u0, u1 in zip(delen[::2], delen[1::2]):
        lambris(B, st, u0, u1, z, lam, 0, ramen)
    for x in k["zuilen_x_m"]:
        muurpijler(B, st, r-l-x, z, w, lam)
    st = Stelsel((l, v, 0), (1, 0, 0))
    y0 = p.w["y_voorgevel_m"]-v
    lambris(B, st, 0, a-v, z, lam, 0, [(y0+y-half, y0+y+half, dorpel) for y in p.w["assen_zij_diepte_m"]])


class Ronding:
    """Als Stelsel, maar op een cilinder: u langs de omtrek, d naar buiten. u=0 wijst naar -x."""
    def __init__(self, x, y, r):
        self.x, self.y, self.r = x, y, r

    def p(self, u, z, d=0):
        a = u/self.r
        return Vector((self.x-(self.r+d)*cos(a), self.y-(self.r+d)*sin(a), z))


def parel(B, mat, p, r):
    """Kleine kraal; in de kijker een achtvlak."""
    p = Vector(p)
    n, ringen = (4, ((0, 1),)) if B.detail == 1 else (10, ((-.81, .59), (-.31, .95), (.31, .95), (.81, .59)))
    rij = [[p+Vector((r*b*cos(k*2*pi/n), r*b*sin(k*2*pi/n), r*h)) for k in range(n)] for h, b in ringen]
    for k in range(n):
        B.vlak(mat, [p-Vector((0, 0, r)), rij[0][k], rij[0][k-1]])
        B.vlak(mat, [p+Vector((0, 0, r)), rij[-1][k-1], rij[-1][k]])
        for o, q in zip(rij, rij[1:]):
            B.vlak(mat, [o[k-1], o[k], q[k], q[k-1]])


def reliefblad(B, mat, punt, rijen, nerf=0):
    """Blad in laag reliëf. punt(e, h, r) = plaats; per rij hoogte, halve breedte en straal (of diepte).
    De rand valt terug, de lobben komen op. nerf = aantal ribben, bij een schelp."""
    if nerf and B.detail > 1:
        kolom = [(-1, -.014), *((-.86+1.72*k/(2*nerf), -.007 if k % 2 else .004) for k in range(2*nerf+1)), (1, -.014)]
    elif B.detail > 1:
        kolom = ((-1, -.014), (-.55, .006), (0, -.004), (.55, .006), (1, -.014))
    else:
        kolom = ((-1, -.014), (0, .004), (1, -.014))
    if B.detail > 1:                  # vloeiende omtrek door de gemeten punten
        fijner = []
        for i in range(len(rijen)-1):
            a, b, c, e = (rijen[max(0, min(len(rijen)-1, i+j))] for j in (-1, 0, 1, 2))
            for f in (0, .25, .5, .75):
                fijner.append([(2*q+(r-p)*f+(2*p-5*q+4*r-s)*f*f+(3*q-p-3*r+s)*f**3)/2 for p, q, r, s in zip(a, b, c, e)])
        rijen = [(h, max(b, .002), r) for h, b, r in fijner+[rijen[-1]]]
    rij = [[punt(k*b, h, r+d) for k, d in kolom] for h, b, r in rijen]
    for o, q in zip(rij, rij[1:]):
        for j in range(len(kolom)-1):
            B.vlak(mat, [o[j], o[j+1], q[j+1], q[j]])


def wachtzuil(B, x, y, z, w):
    """Gietijzeren zuil van F33162. De vier grote bladen staan op de diagonalen.
    Kapiteel, liggers en balken zijn bijna zwart op de foto; "inkt" is hier de donkere verf."""
    fijn = B.detail > 1
    n, b = (32 if fijn else 12), w["blad"]

    def om(a):                        # plaats rond de zuil, e langs de omtrek vanaf hoek a
        return lambda e, h, r: Vector((x+r*cos(a+e/r), y+r*sin(a+e/r), z+h))

    for deel, mat in (("sokkel", "steen"), ("band", "voet"), ("kraal", "room"), ("kraag", "room"),
                      ("ringvoet", "room"), ("ring", "room"), ("ringkop", "room"), ("krans", "inkt")):
        rij = w[deel]
        if not fijn and len(rij) > 6:
            rij = rij[:-1:2]+rij[-1:]
        draai(B, x, y, z, [(h, r, mat) for h, r in rij], n)
    for onder, boven in (("kraag", "ringvoet"), ("ringkop", "krans")):
        draai(B, x, y, z, [(*w[onder][-1], "room"), (w[boven][0][0]+.02, w[boven][0][1], "room")], n)

    # bolle voet met 32 ribben
    stap = ((0, -.032), (.14, -.011), (.32, -.002), (.5, 0), (.68, -.002), (.86, -.011)) if fijn else ((0, -.026), (.5, 0))
    bol = w["bol"] if fijn else w["bol"][1::2]
    ringen = [[(x+(r+d*(r > .19))*cos((j+f)*pi/16), y+(r+d*(r > .19))*sin((j+f)*pi/16), z+h) for j in range(32) for f, d in stap] for h, r in bol]
    for o, q in zip(ringen, ringen[1:]):
        for j in range(len(o)):
            B.vlak("room", [o[j-1], o[j], q[j], q[j-1]])

    for k in range(4):
        a = pi/4+k*pi/2
        punt, zij = om(a), om(a+pi/4)
        reliefblad(B, "room", punt, b["voet"] if fijn else b["voet"][1::2])
        for h, r, q in b["kraal"]:
            parel(B, "room", punt(0, h, q), r)
        for s in (-1, 1):
            if fijn:
                sierbuis(B, "room", [punt(s*e, h, r) for h, e, r in b["krul"]], b["krul_dikte"], 6)
                sierbuis(B, "room", [punt(s*e, h, r) for h, e, r in b["krul_binnen"]], [.010, .016, .015, .006], 6)
                sierbuis(B, "room", [punt(s*e, h, r) for h, e, r in b["krul_onder"]], [.008, .012, .011, .006], 6)
            else:
                reliefblad(B, "room", om(a+s*.25), [(.81, .014, .27), (.90, .046, .336), (1.0, .03, .312)])
        for naam in ("ringblad_onder", "ringblad_boven"):
            reliefblad(B, "room", punt, b[naam] if fijn else b[naam][::4])
        reliefblad(B, "inkt", punt, b["hoekblad"] if fijn else b["hoekblad"][::2]+b["hoekblad"][-1:])
        reliefblad(B, "inkt", zij, b["zijblad"] if fijn else b["zijblad"][::2]+b["zijblad"][-1:])
    hh, hb, hz = b["hanger_m"]
    r = w["krans"][0][1]+.001
    m = 12 if fijn else 6
    for k in range(8):
        a = pi/8+k*pi/4
        punt, naast = om(a), om(a+pi/8)
        reliefblad(B, "room", punt, b["schelp"] if fijn else b["schelp"][::2], 4)
        reliefblad(B, "inkt", naast, b["kransblad"] if fijn else b["kransblad"][::2])
        reliefblad(B, "inkt", punt, b["stengel"] if fijn else b["stengel"][::3])
        if fijn:
            sierbuis(B, "room", [punt(e, h, q) for h, e, q in b["schelp_rand"]], [.006, .010, .011, .010, .006], 6)
            for s in (-1, 1):         # kralen boven de rol en krullen in het blad
                parel(B, "inkt", om(a+s*.17)(0, 4.047, .182), .015)
                sierbuis(B, "inkt", [naast(s*e, h, q) for e, h, q in ((.020, 4.30, .262), (.052, 4.23, .254), (.056, 4.13, .254), (.030, 4.075, .256), (.018, 4.12, .256))],
                     [.006, .012, .014, .012, .008], 6)

        def lus(f, uit, i):           # hangende lus tegen de schacht
            t = i*2*pi/m
            return punt(f*hb*cos(t), hh+f*hz*sin(t), r+uit)
        for i in range(m):
            B.vlak("inkt", [lus(1, .014, i), lus(1, .014, i+1), lus(.55, .014, i+1), lus(.55, .014, i)])
            if fijn:
                B.vlak("inkt", [lus(1, -.004, i), lus(1, -.004, i+1), lus(1, .014, i+1), lus(1, .014, i)])

    # vierkant blok, dekplaten en het sleutelstuk onder de ligger
    vier = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for (h, s), (h1, s1) in zip(w["blok"], w["blok"][1:]):
        for (i, j), (k, l) in zip(vier[-1:]+vier, vier):
            B.vlak("inkt", [(x+i*s, y+j*s, z+h), (x+k*s, y+l*s, z+h), (x+k*s1, y+l*s1, z+h1), (x+i*s1, y+j*s1, z+h1)])
    h, s = w["blok"][0]
    B.vlak("inkt", [(x+i*s, y+j*s, z+h) for i, j in vier[::-1]])
    for h, h1, s, t in w["dekplaat"]:
        B.doos("inkt", x-s, y-t, z+h, x+s, y+t, z+h1)
    c = w["sleutelstuk_breed_m"]/2
    for h, y0, h1, y1 in w["sleutelstuk"]:
        B.hex("inkt", [(x-c, y-y0, z+h), (x+c, y-y0, z+h), (x+c, y+y0, z+h), (x-c, y+y0, z+h)],
              [(x-c, y-y1, z+h1), (x+c, y-y1, z+h1), (x+c, y+y1, z+h1), (x-c, y+y1, z+h1)])
    m = 10 if fijn else 6
    for s in (-1, 1):                 # krullen onder de sprongen
        for h, q, r in ((5.07, .395, .043), (5.205, .53, .046), (5.315, .645, .04)):
            B.staaf("inkt", (x-c-.014, y+s*q, z+h), (x+c+.014, y+s*q, z+h), r, m)
            for i in (-1, 1):
                B.vlak("inkt", [(x+i*(c+.014), y+s*q+r*cos(k*2*pi/m), z+h+r*sin(k*2*pi/m)) for k in range(m)][::i])
        if fijn:                      # rank op de wangen
            for i in (-1, 1):
                sierbuis(B, "inkt", [(x+i*c, y+s*q, z+h) for q, h in ((.03, 4.87), (.17, 5.0), (.30, 5.12), (.44, 5.22), (.52, 5.31), (.44, 5.325), (.40, 5.27))],
                     [.012, .018, .02, .02, .018, .014, .008], 6)
                sierbuis(B, "inkt", [(x+i*c, y+s*q, z+h) for q, h in ((.05, 4.93), (.09, 5.08), (.19, 5.22), (.29, 5.28), (.31, 5.21), (.25, 5.18))],
                     [.008, .015, .018, .016, .012, .007], 6)


def wachtplafond(B, p, z):
    """Troggewelfjes op ijzeren balken, twee geklonken liggers op de zuilen."""
    w = p.data["buffet"]["plafond"]
    l, r, v, a = p.wl, p.wr, p.wv, p.wa
    stap = (a-v)/w["vakken"]
    breed, onder, aanzet = w["balk_m"]
    kruin = p.data["wachtkamer"]["hoogte_m"]-.01
    fijn = B.detail > 1
    m = 6 if fijn else 4
    for i in range(w["vakken"]):
        y0, y1 = v+i*stap+(breed*.3 if i else 0), v+(i+1)*stap-(breed*.3 if i < w["vakken"]-1 else 0)
        boog = [(y0+(y1-y0)*k/m, z+aanzet+(kruin-aanzet)*(1-(2*k/m-1)**2)) for k in range(m+1)]
        for (ya, za), (yb, zb) in zip(boog, boog[1:]):
            B.vlak("kalk", [(l, ya, za), (l, yb, zb), (r, yb, zb), (r, ya, za)])
        if i:
            y = v+i*stap
            B.doos("inkt", l, y-breed/2, z+onder, r, y+breed/2, z+aanzet+.012)
    breed, onder, boven = w["ligger_m"]
    n = int((a-v)/w["nagel_m"])
    for u in p.data["wachtkamer"]["zuilen_x_m"]:
        x = l+u
        for h0, h1, b in ((0, .016, .5), (.016, .10, .485), (.10, boven-onder-.07, .43), (boven-onder-.07, boven-onder, .485)):
            B.doos("inkt", x-b*breed, v, z+onder+h0, x+b*breed, a, z+onder+h1)
        if not fijn:
            continue
        for i in range(1, int((a-v)/w["naad_m"])+1):
            y = v+i*w["naad_m"]
            B.doos("inkt", x-.47*breed, y-.05, z+onder+.10, x+.47*breed, y+.05, z+boven-.07)
        for i in range(n):
            y = v+(i+.5)*(a-v)/n
            for s in (-1, 1):
                q, t = x+s*breed*.40, .013
                punt = (q, y, z+onder-.011)
                rand = [(q-t, y-t, z+onder), (q+t, y-t, z+onder), (q+t, y+t, z+onder), (q-t, y+t, z+onder)]
                for k in range(4):
                    B.vlak("inkt", [rand[k-1], punt, rand[k]])
                q, h = x+s*breed*.485, z+onder+.058
                punt = (q+s*.011, y, h)
                rand = [(q, y-t, h-t), (q, y+t, h-t), (q, y+t, h+t), (q, y-t, h+t)][::s]
                for k in range(4):
                    B.vlak("inkt", [rand[k-1], rand[k], punt])


def lambris(B, st, u0, u1, z, w, d=0, ramen=()):
    """Schroten, lijst en tegelfries. ramen = (links, rechts, dorpel): daar loopt het hout maar tot de dorpel."""
    onder, lijst, top = w["hoogten_m"]
    rond, fijn = isinstance(st, Ronding), B.detail > 1

    def doos(mat, a, b, h0, h1, e0, e1):
        n = max(1, round((b-a)/w["schroot_m"]/(1 if fijn else 2))) if rond else 1
        for i in range(n):
            q, r = a+(b-a)*i/n, a+(b-a)*(i+1)/n
            if rond:                  # alleen voorkant, boven- en onderkant
                B.vlak(mat, [st.p(q, z+h0, d+e1), st.p(r, z+h0, d+e1), st.p(r, z+h1, d+e1), st.p(q, z+h1, d+e1)])
                B.vlak(mat, [st.p(q, z+h1, d+e1), st.p(r, z+h1, d+e1), st.p(r, z+h1, d+e0), st.p(q, z+h1, d+e0)])
                B.vlak(mat, [st.p(q, z+h0, d+e0), st.p(r, z+h0, d+e0), st.p(r, z+h0, d+e1), st.p(q, z+h0, d+e1)])
            else:
                B.sdoos(st, mat, q, r, z+h0, z+h1, d+e0, d+e1)

    def strook(mat, a, b, h0, h1, e):
        B.vlak(mat, [st.p(a, z+h0, d+e), st.p(b, z+h0, d+e), st.p(b, z+h1, d+e), st.p(a, z+h1, d+e)])

    grenzen = sorted({u0, u1, *(g for r in ramen for g in r[:2] if u0 < g < u1)})
    for a, b in zip(grenzen, grenzen[1:]):
        dorpel = [r[2] for r in ramen if r[0] < (a+b)/2 < r[1]]
        hoog = min(onder, dorpel[0]-.05) if dorpel else onder
        doos("steen", a, b, 0, hoog, 0, .03)
        doos("steen", a, b, 0, .13, .03, .042)
        n = max(1, round((b-a)/w["schroot_m"]))
        for i in range(1, n):
            u = a+(b-a)*i/n
            strook("voet", u-.0035, u+.0035, .13, hoog, .0306)
        if dorpel:
            doos("steen", a, b, hoog, hoog+.05, 0, .06)
            continue
        doos("steen", a, b, onder, lijst, 0, .045)
        doos("steen", a, b, lijst, top, 0, .006)
        if fijn:
            for h in (onder+.008, lijst-.020):
                doos("voet", a, b, h, h+.012, .045, .0465)
            doos("voet", a, b, top-.006, top, .006, .010)
        n = max(1, round((b-a)/w["motief_m"]))
        for i in range(n):
            u = a+(b-a)*(i+.5)/n
            h, f = w["klaver_m"], w["lelie_m"]
            if not fijn:
                B.vlak("lijst", [st.p(u+q, z+h+k, d+.007) for q, k in ((-.036, 0), (0, -.036), (.036, 0), (0, .036))])
                B.vlak("lijst", [st.p(u+q, z+f+k, d+.007) for q, k in ((-.011, -.011), (.011, -.011), (.024, .06), (-.024, .06))])
                continue
            doos("steen", u-.016, u+.016, (onder+lijst)/2-.010, (onder+lijst)/2+.010, .045, .053)
            for e, g in ((0, .024), (0, -.024), (.024, 0), (-.024, 0)):      # klaver
                B.vlak("lijst", [st.p(u+e+q, z+h+g+k, d+.0068) for q, k in ((-.018, 0), (0, -.018), (.018, 0), (0, .018))])
            strook("lijst", u-.011, u+.011, f-.011, f+.011, .0068)             # lelie
            for e in (-1, 0, 1):
                t = .058+.012*(e == 0)
                B.vlak("voet", [st.p(u+q, z+f+k, d+.0068) for q, k in ((e*.005-.008, .011), (e*.005+.008, .011), (e*.030+.008, t), (e*.030-.008, t))])
            strook("voet", u+w["motief_m"]/2-.005, u+w["motief_m"]/2+.005, f-.005, f+.005, .0068)


def taps(B, mat, st, u, z, onder, boven):
    """Blok tegen een wand dat naar boven breder of smaller wordt. onder en boven: hoogte, halve breedte, diepte."""
    a, b = ([st.p(u-q, z+h, d), st.p(u+q, z+h, d), st.p(u+q, z+h, 0), st.p(u-q, z+h, 0)] for h, q, d in (onder, boven))
    B.hex(mat, a, b, False)


def pinakel(B, st, u, z, h0, h1, b):
    """Bekroning op een deurstijl: hals, bol en dekplaat (F33162)."""
    f = (h1-h0)/.35
    rij = [(0, .72), (.05, .46), (.08, .46), (.13, .92), (.20, .98), (.25, .62), (.28, .62), (.285, 1.05), (.35, 1.05)]
    if B.detail == 1:
        rij = [rij[i] for i in (1, 3, 4, 5, 7, 8)]
    for (a, p), (c, q) in zip(rij, rij[1:]):
        taps(B, "steen", st, u, z, (h0+a*f, p*b, .04+p*b*.5), (h0+c*f, q*b, .04+q*b*.5))


def deurkader(B, st, u, z, w):
    """Stijlen met pinakel en de lijst boven een perrondeur."""
    b, c = w["dagmaat_m"], w["stijl_m"]
    lijst, boven, top = w["kader_m"]
    fijn = B.detail > 1

    def rond(m, h, r, d, mat):
        k = 12 if fijn else 6
        B.vlak(mat, [st.p(m+r*cos(i*2*pi/k), z+h+r*sin(i*2*pi/k), d) for i in range(k)])

    for s in (-1, 1):
        m = u+s*(b+c)/2
        h = (c-b)/2
        B.sdoos(st, "steen", m-h, m+h, z, z+lijst, 0, .05)
        B.sdoos(st, "steen", m-h-.01, m+h+.01, z, z+.20, 0, .066)
        for h0, h1 in ((.24, 1.17), (1.40, 1.72), (1.95, 2.88), (3.60, lijst-.08)):      # gegroefde velden
            if fijn:
                for e, q in ((-.050, .009), (0, .013), (.050, .009)):
                    B.sdoos(st, "steen", m+e-q, m+e+q, z+h0, z+h1, .05, .063)
            for e in (-.027, .027):
                B.vlak("voet", [st.p(m+e-.008, z+h0, .0506), st.p(m+e+.008, z+h0, .0506), st.p(m+e+.008, z+h1, .0506), st.p(m+e-.008, z+h1, .0506)])
        for h0, h1 in ((1.18, 1.36), (1.73, 1.91)):
            B.sdoos(st, "steen", m-h+.012, m+h-.012, z+h0, z+h1, .05, .068)
            rond(m, (h0+h1)/2, .02, .0686, "voet")
        B.sdoos(st, "steen", m-h, m+h, z+2.94, z+3.13, .05, .08)                         # blokje met rozet
        for r, mat, d in ((.07, "voet", .0806), (.054, "steen", .0826), (.022, "voet", .0846)):
            rond(m, 3.035, r, d, mat)
        B.sdoos(st, "steen", m-h+.02, m+h-.02, z+3.21, z+3.27, .05, .075)
        rond(m, 3.42, .088, .085, "steen")                                               # krul erboven
        if fijn:
            for k in range(12):
                q, r = k*pi/6, (k+1)*pi/6
                B.vlak("steen", [st.p(m+.088*cos(q), z+3.42+.088*sin(q), .05), st.p(m+.088*cos(r), z+3.42+.088*sin(r), .05),
                                 st.p(m+.088*cos(r), z+3.42+.088*sin(r), .085), st.p(m+.088*cos(q), z+3.42+.088*sin(q), .085)])
        for r, mat, d in ((.066, "voet", .0856), (.050, "steen", .0872), (.026, "voet", .0888)):
            rond(m, 3.42, r, d, mat)
        B.sdoos(st, "steen", m-h-.012, m+h+.012, z+lijst, z+boven, 0, .10)
        pinakel(B, st, m, z, boven, top, .10)
    B.sdoos(st, "steen", u-b, u+b, z+lijst-.02, z+boven-.03, -.10, .055)
    B.sdoos(st, "steen", u-b, u+b, z+boven-.03, z+boven, -.10, .09)


def perrondeur(B, st, u, z, w):
    """Dubbele glasdeur met driedelig bovenlicht, in de gevel zelf. Helder glas: op de foto kijk je door de ruiten."""
    b, v = w["dagmaat_m"], w["vleugel_m"]
    k0, k1, k2 = w["kalf_m"]
    hart, half, glas = w["bovenlicht_m"]
    lijst = w["kader_m"][0]
    laag = w["ruiten_h_m"][0][0]-.05
    B.vlak("uurglas", [st.p(u-v, z+laag, -.06), st.p(u+v, z+laag, -.06), st.p(u+v, z+glas+.05, -.06), st.p(u-v, z+glas+.05, -.06)])
    B.sdoos(st, "voet", u-v, u+v, z, z+.02, -.10, .012)
    for s in (-1, 1):
        B.sdoos(st, "steen", u+s*v, u+s*b, z, z+lijst, -.10, .012)
        if B.detail > 1:
            B.sdoos(st, "steen", u+s*(v+.045), u+s*(v+.065), z, z+k0, .012, .022)
    B.sdoos(st, "steen", u-b, u+b, z+k0, z+k1, -.10, .03)
    B.sdoos(st, "steen", u-b, u+b, z+k0+.045, z+k0+.085, .03, .06)
    B.sdoos(st, "steen", u-v, u+v, z+k1, z+k2, -.09, -.015)
    B.sdoos(st, "steen", u-v, u+v, z+glas, z+lijst, -.09, -.015)
    rand = [-v, -hart-half, -hart+half, -half, half, hart-half, hart+half, v]
    for q, r in zip(rand[::2], rand[1::2]):
        B.sdoos(st, "steen", u+q, u+r, z+k2, z+glas, -.09, -.015)
    for q in (-hart/2, hart/2):
        B.sdoos(st, "steen", u+q-.03, u+q+.03, z+k1, z+glas, -.015, .012)
    for s in (-1, 1):
        def blok(a, c, h0, h1, d0=-.07, d1=-.02):
            B.sdoos(st, "steen", u+s*a, u+s*c, z+h0, z+h1, d0, d1)
        (r0, r1), (r2, r3) = w["ruiten_u_m"]
        for a, c in ((.008, r0), (r1, r2), (r3, v)):
            blok(a, c, .02, k0)
        p0, p1 = w["paneel_h_m"]
        rij = [(.02, p0), (p1, w["ruiten_h_m"][0][0])]
        rij += [(q[1], r[0]) for q, r in zip(w["ruiten_h_m"], w["ruiten_h_m"][1:])]+[(w["ruiten_h_m"][-1][1], k0)]
        for a, c in ((r0, r1), (r2, r3)):
            for h0, h1 in rij:
                blok(a, c, h0, h1)
            blok(a, c, p0, p1, -.07, -.045)
            if B.detail > 1:
                blok(a+.03, c-.03, p0+.04, p1-.04, -.045, -.032)
    B.sdoos(st, "voet", u-.008, u+.008, z+.02, z+k0, -.07, -.045)
    B.sdoos(st, "steen", u-.035, u-.01, z+.02, z+k0, -.02, -.005)
    h = z+w["kruk_m"]
    B.sdoos(st, "brons", u+.035, u+.075, h-.09, h+.05, -.02, -.012)
    B.staaf("brons", st.p(u+.055, h, -.02), st.p(u+.055, h, .035), .009, 6)
    B.staaf("brons", st.p(u+.055, h, .035), st.p(u+.165, h, .035), .009, 6)


def muurpijler(B, st, u, z, w, lam):
    """Pijler onder het eind van een ligger, met kapiteel."""
    breed, diep, onder, boven = lam["muurpijler_m"]
    b, fries = breed/2, lam["hoogten_m"][2]
    B.sdoos(st, "steen", u-b, u+b, z, z+onder, 0, diep)
    for s in (-1, 1):
        B.vlak("voet", [st.p(u+s*(b-.024)+q, z+h, diep+.0008) for q, h in ((-.006, fries+.2), (.006, fries+.2), (.006, onder), (-.006, onder))])

    taps(B, "steen", st, u, z, (fries, b+.03, diep+.006), (fries+.17, b+.001, diep+.0005))       # de voet loopt vloeiend uit
    for h0, h1, q0, q1 in ((onder, onder+.05, .20, .20), (onder+.05, 5.17, .19, .20), (5.17, boven, .20, .235), (boven, boven+.05, .235, .235)):
        taps(B, "inkt", st, u, z, (h0, q0, q0-.07), (h1, q1, q1-.07))
    if B.detail > 1:
        for s in (-1, 0, 1):          # drie opstaande bladen op het kapiteel
            reliefblad(B, "inkt", lambda e, h, q, s=s: st.p(u+s*.128+e, z+onder+h, q),
                 [(.06, .022, .146), (.09, .046, .150), (.20, .058, .150), (.33, .056, .154), (.42, .044, .166), (.47, .020, .186)])
    taps(B, "inkt", st, u, z, (boven+.05, .20, .15), (5.43, .20, .32))
    # de lambrisering loopt om de pijler heen
    lambris(B, st, u-b-.03, u+b+.03, z, lam, diep)
    for s in (-1, 1):
        for h0, h1, mat in ((0, lam["hoogten_m"][0], "steen"), (lam["hoogten_m"][0], lam["hoogten_m"][1], "voet"), (lam["hoogten_m"][1], fries, "steen")):
            B.sdoos(st, mat, u+s*b, u+s*(b+.03), z+h0, z+h1, 0, diep+.001)


def noordwand(B, p, st, z, top):
    """Deur naar de gang, opening naar de buffetten met de boog erboven, ronde wand van de wenteltrap."""
    w, lam = p.data["buffet"]["noordwand"], p.data["buffet"]["lambrisering"]
    diepte, fijn = p.wa-p.wv, B.detail > 1

    def u(y):
        return diepte-y

    def vlak(mat, a, b, h0, h1, d=0):
        if h1-h0 > .0005 and b-a > .0005:
            B.vlak(mat, [st.p(a, z+h0, d), st.p(b, z+h0, d), st.p(b, z+h1, d), st.p(a, z+h1, d)])

    d1, d0 = (u(y) for y in w["deur_y_m"])
    o1, o0 = (u(y) for y in w["opening_y_m"])
    e1, e0 = (u(y) for y in w["veld_y_m"])
    dh, dk, dt = w["deur_h_m"]
    stijl, onder, latei, kader, dik = w["opening_kader_m"]
    hart, bz, br, veld = w["boog"]
    hart = u(hart)
    vlak("kalk", 0, d0, 0, top)
    vlak("kalk", d0, d1, dh, top)
    vlak("kalk", d1, e0, 0, top)
    vlak("kalk", e1, diepte, 0, top)
    vlak("kalk", e0, o0, 0, kader)
    vlak("kalk", o1, e1, 0, kader)

    # veld onder de boog, met het venstertje
    vm, vb, v0, v1, v2, vd = w["venster_m"]
    vm = u(vm)
    vr = (vb*vb+(v2-v1)**2)/2/(v2-v1)
    n = 18 if fijn else 10
    punten = sorted({*(e0+(e1-e0)*i/n for i in range(n+1)), *(vm+vb*q for q in ((-1, -.6, -.2, .2, .6, 1) if fijn else (-1, -.4, .4, 1)))})
    punten = [q for q in punten if abs(abs(q-vm)-vb) < 1e-6 or min(abs(q-vm-vb), abs(q-vm+vb)) > .02]

    def boog(q):
        return bz+(br*br-(q-hart)**2)**.5

    def raam(q):
        return v2-vr+(vr*vr-(q-vm)**2)**.5

    B.vlak("kalk", [st.p(e0, z+kader, 0), st.p(e1, z+kader, 0), st.p(e1, z+kader, -veld), st.p(e0, z+kader, -veld)])
    for a, b in zip(punten, punten[1:]):
        B.vlak("kalk", [st.p(a, z+boog(a)), st.p(b, z+boog(b)), st.p(b, z+top), st.p(a, z+top)])
        B.vlak("kalk", [st.p(a, z+boog(a), -veld), st.p(b, z+boog(b), -veld), st.p(b, z+boog(b)), st.p(a, z+boog(a))])
        if vm-vb-.001 < a and b < vm+vb+.001:
            vlak("kalk", a, b, kader, v0, -veld)
            B.vlak("kalk", [st.p(a, z+raam(a), -veld), st.p(b, z+raam(b), -veld), st.p(b, z+boog(b), -veld), st.p(a, z+boog(a), -veld)])
            B.vlak("kalk", [st.p(a, z+raam(a), -vd), st.p(b, z+raam(b), -vd), st.p(b, z+raam(b), -veld), st.p(a, z+raam(a), -veld)])
            B.vlak("ruit", [st.p(a, z+v0+.05, -vd), st.p(b, z+v0+.05, -vd), st.p(b, z+raam(b), -vd), st.p(a, z+raam(a), -vd)])
        else:
            B.vlak("kalk", [st.p(a, z+kader, -veld), st.p(b, z+kader, -veld), st.p(b, z+boog(b), -veld), st.p(a, z+boog(a), -veld)])
    for q, s in ((e0, 1), (e1, -1)):
        f = [st.p(q, z+kader, 0), st.p(q, z+kader, -veld), st.p(q, z+boog(q), -veld), st.p(q, z+boog(q), 0)]
        B.vlak("kalk", f[::s])
    for s in (-1, 1):
        f = [st.p(vm+s*vb, z+v0, -veld), st.p(vm+s*vb, z+v0+.05, -vd), st.p(vm+s*vb, z+raam(vm+s*vb), -vd), st.p(vm+s*vb, z+raam(vm+s*vb), -veld)]
        B.vlak("kalk", f[::-s])
    B.hex("steen", [st.p(vm-vb-.02, z+v0-.04, -veld), st.p(vm+vb+.02, z+v0-.04, -veld), st.p(vm+vb, z+v0, -vd), st.p(vm-vb, z+v0, -vd)],
          [st.p(vm-vb-.02, z+v0, -veld+.012), st.p(vm+vb+.02, z+v0, -veld+.012), st.p(vm+vb, z+v0+.05, -vd), st.p(vm-vb, z+v0+.05, -vd)])

    # kader van de opening: dunne stijlen, consoles en latei
    rug = -.06
    for q, s in ((o0, 1), (o1, -1)):
        B.sdoos(st, "steen", q, q+s*stijl, z, z+onder, rug, dik, True)
        for h0, h1 in ((.22, 1.15), (1.36, 2.50)):
            B.sdoos(st, "steen", q+s*.06, q+s*(stijl-.06), z+h0, z+h1, dik, dik+.012)
        B.sdoos(st, "voet", q, q+s*(stijl+.02), z+onder, z+onder+.035, rug, dik+.03, True)
        B.sdoos(st, "steen", q, q+s*stijl, z+onder+.035, z+kader-.01, rug, dik, True)
        m = 12 if fijn else 6
        r = [st.p(q+s*.115+.066*cos(k*2*pi/m), z+2.76+.066*sin(k*2*pi/m), dik+.03) for k in range(m)]
        B.vlak("steen", r)
        for k in range(m):
            a, b = r[k-1], r[k]
            B.vlak("steen", [a-st.n*.03, b-st.n*.03, b, a])
        for a, b, h in ((stijl, stijl+.05, 2.80), (stijl+.05, stijl+.16, 2.92), (stijl+.16, stijl+.29, 2.965)):      # geschulpte console
            B.sdoos(st, "steen", q+s*a, q+s*b, z+h, z+latei, rug, dik-.005, True)
            B.staaf("steen", st.p(q+s*(b-.02), z+h+.012, rug), st.p(q+s*(b-.02), z+h+.012, dik+.005), .022, 7)
    B.sdoos(st, "steen", o0+stijl, o1-stijl, z+latei, z+kader-.01, rug, dik, True)
    B.sdoos(st, "steen", o0, o1, z+kader-.06, z+kader, 0, dik*2)
    B.sdoos(st, "voet", o0+.02, o1-.02, z+3.085, z+3.225, dik, dik+.004)
    n = 9
    for i in range(n):
        q = o0+.03+(o1-o0-.06)*(i+.5)/n
        for r, d, mat in ((.05, .008, "steen"), (.022, .011, "voet"))[:2 if fijn else 1]:
            B.vlak(mat, [st.p(q+r*cos(k*pi/4), z+3.155+r*sin(k*pi/4), dik+d) for k in range(8)])
    buffetkast(B, p, st, z, o0+.02, o1-.02)

    # deur naar de gang aan de perronzijde
    s0, s1 = d0-.22, d1+.22
    for a, b in ((s0, d0), (d1, s1)):
        B.sdoos(st, "steen", a, b, z, z+dk, 0, .05)
        B.sdoos(st, "steen", a-.01, b+.01, z, z+.2, 0, .064)
        for e in (.06, .11, .16):
            B.vlak("voet", [st.p(a+e-.008, z+.25, .0506), st.p(a+e+.008, z+.25, .0506), st.p(a+e+.008, z+dh-.05, .0506), st.p(a+e-.008, z+dh-.05, .0506)])
        pinakel(B, st, (a+b)/2, z, dk, dt, .11)
    B.sdoos(st, "steen", d0, d1, z+dh, z+dk, -.08, .045)
    B.sdoos(st, "steen", d0-.02, d1+.02, z+dh+.07, z+dh+.12, .045, .075)
    B.sdoos(st, "steen", d0, d1, z+dk-.03, z+dk, .045, .07)
    B.sdoos(st, "steen", d0, d1, z, z+dh, -.07, -.03)
    for q in (d0, d1-.17):
        B.sdoos(st, "steen", q, q+.17, z, z+dh, -.03, -.012)
    for h0, h1 in ((0, .24), (.86, 1.02), (dh-.17, dh)):
        B.sdoos(st, "steen", d0+.17, d1-.17, z+h0, z+h1, -.03, -.012)
    for h0, h1 in ((.29, .81), (1.07, dh-.22)):
        B.sdoos(st, "steen", d0+.22, d1-.22, z+h0, z+h1, -.03, -.018)
    B.staaf("brons", st.p(d1-.08, z+1.05, -.012), st.p(d1-.08, z+1.05, .04), .01, 6)
    B.staaf("brons", st.p(d1-.08, z+1.05, .04), st.p(d1-.19, z+1.05, .04), .01, 6)

    # ronde wand om de wenteltrap
    achter, ry, r = w["rond_m"]
    rond = Ronding(p.wr+achter, p.wv+ry, r)
    half, vo, va, vk = w["rond_venster"]
    hoek = acos(achter/r)
    e = half*pi/180*r
    vr = (e*e+(vk-va)**2)/2/(vk-va)
    n = 24 if fijn else 14
    vast = [e*i/3 for i in range(-3, 4)] if fijn else [-e, -.4*e, .4*e, e]
    rij = sorted({*(q for q in (-hoek*r+2*hoek*r*i/n for i in range(n+1)) if abs(q) > e+.03), *vast})

    def kruin(q):
        return vk-vr+(vr*vr-q*q)**.5

    # van buiten naar binnen: dagkant, kozijn, glas
    lijn = ((1, 0, 0, 0), (.90, -.10, .04, .012), (.76, -.112, .16, .035))
    for a, b in zip(rij, rij[1:]):
        def deel(mat, h0, h1, h2, h3, q0=1, q1=1, e0=0, e1=0):
            B.vlak(mat, [rond.p(a*q0, z+h0, e0), rond.p(b*q0, z+h1, e0), rond.p(b*q1, z+h2, e1), rond.p(a*q1, z+h3, e1)])
        if -e-.001 < a and b < e+.001:
            deel("kalk", 0, 0, vo, vo)
            deel("kalk", kruin(a), kruin(b), top, top)
            for (q0, t0, on0, bo0), (q1, t1, on1, bo1), mat in zip(lijn, lijn[1:], ("kalk", "steen")):
                deel(mat, vo+on0, vo+on0, vo+on1, vo+on1, q0, q1, t0, t1)
                deel(mat, kruin(a)-bo1, kruin(b)-bo1, kruin(b)-bo0, kruin(a)-bo0, q1, q0, t1, t0)
            q, t, on, bo = lijn[-1]
            deel("ruit", vo+on, vo+on, kruin(b)-bo, kruin(a)-bo, q, q, t, t)
        else:
            deel("kalk", 0, 0, top, top)
    for (q0, t0, on0, bo0), (q1, t1, on1, bo1), mat in zip(lijn, lijn[1:], ("kalk", "steen")):
        for s in (-1, 1):
            g = [rond.p(s*e*q0, z+vo+on0, t0), rond.p(s*e*q1, z+vo+on1, t1), rond.p(s*e*q1, z+kruin(e)-bo1, t1), rond.p(s*e*q0, z+kruin(e)-bo0, t0)]
            B.vlak(mat, g[::-s])

    # lambrisering langs de drie delen van de wand
    koorde = (r*r-achter*achter)**.5
    lambris(B, st, d1+.22, o0, z, lam)
    lambris(B, st, o1, u(ry+koorde)+.03, z, lam)
    lambris(B, st, u(ry-koorde)-.03, diepte, z, lam)
    lambris(B, rond, -hoek*r, hoek*r, z, lam)


def buffetkast(B, p, st, z, o0, o1):
    """Kast achter de opening. De planken en ruiten staan op de foto op de wand gemeten; hier zijn ze
    vanuit het standpunt van F33162 op het vlak achter de muur geschoven, 0,43 m dieper."""
    oog = p.data["wachtkamer"]["camera_f33162"]
    latei = p.data["buffet"]["noordwand"]["opening_kader_m"][2]
    diepte = p.wa-p.wv
    d = -p.data["buffet"]["noordwand"]["muur_m"]-.045
    f = (p.wr-d-p.wl-oog["x_m"])/(p.wr-p.wl-oog["x_m"])

    def u(y):
        return min(o1, max(o0, diepte-(oog["y_m"]+(y-1.02-oog["y_m"])*f)))

    def h(t):
        return z+oog["oog_m"]+(t-oog["oog_m"])*f

    def ruit(mat, y0, y1, h0, h1, e=.004, boog=0):
        a, b, g0, g1 = u(y0), u(y1), h(h0), h(h1)
        hoek = [(b, g1-.05), (b-.09, g1), (a+.09, g1), (a, g1-.05)] if boog else [(b, g1), (a, g1)]
        B.vlak(mat, [st.p(a, g0, d+e), st.p(b, g0, d+e), *(st.p(q, t, d+e) for q, t in hoek)])

    def plank(mat, y0, y1, h0, h1, uit):
        B.sdoos(st, mat, u(y0), u(y1), h(h0), h(h1), d, d+uit)

    # bekleding van de nis
    t0, t1 = z+.002, z+latei+.06
    B.vlak("eiken", [st.p(o0, t0, d), st.p(o1, t0, d), st.p(o1, t1, d), st.p(o0, t1, d)])
    B.vlak("planken", [st.p(o0, t0, 0), st.p(o1, t0, 0), st.p(o1, t0, d), st.p(o0, t0, d)])
    B.vlak("eiken", [st.p(o0, t1, d), st.p(o1, t1, d), st.p(o1, t1, -.06), st.p(o0, t1, -.06)])
    B.vlak("eiken", [st.p(o0, t0, -.06), st.p(o0, t0, d), st.p(o0, t1, d), st.p(o0, t1, -.06)])
    B.vlak("eiken", [st.p(o1, t0, d), st.p(o1, t0, -.06), st.p(o1, t1, -.06), st.p(o1, t1, d)])
    for y0, y1 in ((9.43, 8.95), (8.41, 8.0)):          # lichte ruiten achter de planken, met een flauwe boog
        for h0, h1 in ((2.31, 2.52), (1.985, 2.18), (1.655, 1.855)):
            ruit("uurglas", y0, y1, h0, h1, boog=1)
    ruit("uurglas", 9.10, 8.95, 1.33, 1.52)
    ruit("uurglas", 8.41, 8.32, 1.35, 1.52)
    for h0, h1 in ((2.20, 2.29), (1.87, 1.97), (1.56, 1.64)):
        plank("kap", 9.76, 7.98, h0, h1, .17)
    plank("lijst", 9.76, 7.98, 1.275, 1.31, .20)
    plank("eiken", 9.76, 7.98, .02, 1.275, .16)
    plank("kap", 8.72, 8.66, 1.31, 2.55, .12)           # hoekstijl waar de twee armen van de kast samenkomen
    plank("kap", 7.90, 6.30, 2.20, 2.26, .15)
    for y in (7.71, 7.54, 7.41, 7.29, 7.16):
        plank("lijst", y+.01, y-.01, 2.26, 2.52, .05)
    plank("kap", 9.80, 6.30, 2.55, 2.66, .14)
    for y0, y1 in ((7.80, 7.62), (6.98, 6.80)):          # deur in de achterwand
        plank("lijst", y0, y1, .02, 1.89, .06)
    plank("lijst", 7.80, 6.80, 1.89, 2.03, .06)
    ruit("inkt", 7.62, 6.98, .02, 1.89)


def toonbank(B, p, z):
    """Vrijstaand. Voorkant met consoles, tandlijst en een geschulpte rand; schuine hoek aan de pleinzijde."""
    w, fijn = p.data["buffet"]["toonbank"], B.detail > 1
    (x0, x1), (y0, y1), h = w["x_m"], w["y_m"], w["hoogte_m"]
    x0, x1, y0, y1 = p.wl+x0, p.wl+x1, p.wv+y0, p.wv+y1
    sx, sy = w["schuin_m"]

    def omtrek(i, r=.09):
        q = r*.3
        return [(x0+i, y0+i+r), (x0+i+q, y0+i+q), (x0+i+r, y0+i), (x1-sx-i*.4, y0+i), (x1-i, y0+sy+i*.4),
                (x1-i, y1-i-r), (x1-i-q, y1-i-q), (x1-i-r, y1-i), (x0+i+r, y1-i), (x0+i+q, y1-i-q), (x0+i, y1-i-r)]

    def plaat(mat, i, h0, h1, dek=True, bodem=False):
        rand = omtrek(i)
        for a, b in zip(rand[-1:]+rand, rand):
            B.vlak(mat, [(*a, z+h0), (*b, z+h0), (*b, z+h1), (*a, z+h1)])
        if dek:
            B.vlak(mat, [(*q, z+h1) for q in rand])
        if bodem:
            B.vlak(mat, [(*q, z+h0) for q in rand[::-1]])

    plaat("room", .07, 0, h-.05, False)
    plaat("steen", .062, 0, .16)
    plaat("steen", .068, h-.105, h-.05, False)
    plaat("marmer", 0, h-.042, h, True, True)
    plaat("room", .035, h-.058, h-.042, False, True)
    st = Stelsel((x0+.07, y1, 0), (-1, 0, 0))           # voorkant, u vanaf de perronzijde
    lang = y1-y0
    eerste, stap, aantal = w["console_m"]
    if fijn:                                            # tandlijst
        n = round(lang/.057)
        for i in range(2, n-1):
            q = lang*(i+.5)/n
            B.sdoos(st, "room", q-.016, q+.016, z+h-.10, z+h-.058, 0, .03)
    B.sdoos(st, "room", .1, lang-.1, z+h-.125, z+h-.105, 0, .034)
    consoles = [p.wv+eerste-stap*i for i in range(aantal)]
    for y in consoles:
        q = y1-y
        B.sdoos(st, "room", q-.03, q+.03, z+.13, z+.70, 0, .035)
        B.sdoos(st, "room", q-.045, q+.045, z, z+.13, 0, .055)
        taps(B, "room", st, q, z, (.70, .03, .035), (.86, .04, .075))
        B.sdoos(st, "room", q-.045, q+.045, z+.86, z+h-.045, 0, .07)
        if fijn:
            B.staaf("room", st.p(q-.045, z+.70, .042), st.p(q+.045, z+.70, .042), .026, 8)
            B.staaf("room", st.p(q-.045, z+.875, .075), st.p(q+.045, z+.875, .075), .022, 8)
            for s in (-1, 1):
                for t, r, d in ((.70, .026, .042), (.875, .022, .075)):
                    B.vlak("room", [st.p(q+s*.045, z+t+r*sin(k*pi/4), d+r*cos(k*pi/4)) for k in range(8)][::-s])
    for a, b in zip(consoles, consoles[1:]):            # geschulpte rand: zes punten met een knop per vak
        for i in range(6):
            q = y1-a+.05+(stap-.10)*(i+.5)/6
            rij = ((.762, .014, .016), (.80, .034, .021), (.845, .0455, .024))[::1 if fijn else 2]
            for onder, boven in zip(rij, rij[1:]):
                taps(B, "room", st, q, z, onder, boven)
            if fijn:
                B.sdoos(st, "room", q-.049, q+.049, z+.845, z+h-.125, 0, .024)
                parel(B, "room", st.p(q, z+.745, .012), .021)


def wachtbank(B, st, diepte, z, w):
    """Losse bank zonder rug tegen de noordwand, op gedraaide poten."""
    a, b = (diepte-y for y in w["y_m"][::-1])
    regel, zit, dek = w["hoogte_m"]
    diep = w["diep_m"]
    B.sdoos(st, "lijst", a, b, z+zit, z+dek, .035, diep, True)
    for d in (.07, diep-.05):
        B.sdoos(st, "eiken", a+.06, b-.06, z+regel, z+zit, d-.012, d+.012, True)
        for y in w["poten_y_m"]:
            q = st.p(diepte-y, 0, d)
            draai(B, q.x, q.y, z, [(0, .018, "lijst"), (.05, .024, "lijst"), (.09, .016, "lijst"), (.20, .027, "lijst"), (.27, .018, "lijst"),
                                   (.30, .028, "lijst"), (zit, .028, "lijst")], 8 if B.detail > 1 else 5)


def wijzerplaat(B, st, u, z, r, d):
    """Doorschijnende wijzerplaat in het ronde venster (F33161): natuurstenen rand in de wand,
    twee ijzeren ringen met de uren ertussen en een ster in het midden. Met twaalf medaillons."""
    from math import cos, sin, pi

    def ring(mat, r0, r1, diep, n=48):
        for k in range(n):
            a, b = 2*pi*k/n, 2*pi*(k+1)/n
            B.vlak(mat, [st.p(u+r0*cos(a), z+r0*sin(a), diep), st.p(u+r1*cos(a), z+r1*sin(a), diep),
                         st.p(u+r1*cos(b), z+r1*sin(b), diep), st.p(u+r0*cos(b), z+r0*sin(b), diep)])

    ring("steen", r, r+.2, .012)
    ring("snijwerk", r+.2, r+.27, .03)
    # De buitenzijde is leesbaar vanaf het plein. In F33161 staat I links van XII.
    g = d+.022
    ring("ijzer", r*.968, r, g)
    ring("ijzer", r*.514, r*.535, g)
    ring("ijzer", r*.067, r*.111, g)
    uren = ("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")
    for h, tekst in enumerate(uren):
        a = pi/2+pi*h/6
        def punt(t, v):
            return st.p(u+r*(v*cos(a)-t*sin(a)), z+r*(v*sin(a)+t*cos(a)), g+.003)
        for j in range(24):
            b, c = pi*j/12, pi*(j+1)/12
            B.vlak("ijzer", [punt(w*cos(t), .744+w*sin(t)) for w, t in
                             ((.141, b), (.16, b), (.16, c), (.141, c))])
        B.staaf("ijzer", punt(.137, .51), punt(.258, .961), .009*r, 6)
        for j, letter in enumerate(tekst):
            x = (j-(len(tekst)-1)/2)*.054
            benen = {"I": [(0, 0)], "X": [(-.022, .022), (.022, -.022)],
                     "V": [(-.022, 0), (.022, 0)]}[letter]
            for boven, onder in benen:
                B.staaf("ijzer", punt(x+boven, .83), punt(x+onder, .657), .009*r, 6)
        w = .051 if h%2 == 0 else .024
        B.vlak("ijzer", [punt(-w, .081), punt(0, .508), punt(w, .081)])


def wandwerk(B, p, st, lengte, gaten, naam):
    """Alle stijlen, boogjes en wandstroken afzetten op de werkelijke neggen."""
    from .interieur_bogen import boog
    z = p.z if naam == "hal" else p.wz
    B.kies("betimmering" if naam == "hal" else "buffet")
    laag = []
    for l, r, rand, d in gaten:
        hart = (l+r)/2
        voet = min(z for x, z in rand)
        top = max(z for x, z in rand)
        aanzet = max(z for x, z in rand if x == l)
        deur = voet <= z+.001
        if voet < z+2:
            laag.append((l, r, voet, top))
        if len(rand) > 20:
            # ronde opening: de doorschijnende wijzerplaat van F33161
            wijzerplaat(B, st, hart, (voet+top)/2, (r-l)/2, d)
            continue
        if deur:
            perron = st.n.y < -.9
            h = p.perron["deur_hoogte_m"] if perron else p.m["deur_hoogte_m"]
            deurhoogte = min(aanzet-voet, h)
            glasdeur(B, st, hart, r-l, z, deurhoogte+voet-z, True)
            if aanzet > voet+deurhoogte+.15:
                tweelicht(B, st, l, r, voet+deurhoogte, aanzet, top, d)
        else:
            B.sdoos(st, "steen", l-.1, r+.1, voet-.124, voet, d+.01, .11, rug=True)
            # Bij de kopgevels eindigt het vleugeldak in de negge.
            # Schuif het hele binnenkozijn daar tot op het pleistervlak.
            zij = naam == "hal" and abs(st.n.x) > .99
            bovenlicht = naam == "hal" and z+2 < voet < z+4.5
            tweelicht(B, st, l, r, voet, aanzet, top, max(d, -.031) if zij else d,
                      aantal=3 if bovenlicht else 1 if zij else 2)
        begin = B.merk()
        if top-aanzet > .01:
            boog(B, st, hart, aanzet, (r-l)/2, top-aanzet, .135, .065, n=12)
        else:
            B.sdoos(st, "steen", l-.08, r+.08, top, top+.115, -.01, .088)
        if naam == "hal" and abs(st.n.x) > .99:
            # De vleugeldaken eindigen ín deze muur. Beperk de achterzijde
            # van het sierprofiel tot het pleistervlak, buiten de negge.
            B.knip(begin, st.o, -st.n)

    if naam == "wachtkamer":
        return
    if not laag and gaten:
        # Enkel hoog zijraam in de wang van het tochtportaal.
        for mat, a, b in (("voet", 0, .18), ("ruitjes", .18, 1.25), ("steen", 1.25, 1.34)):
            B.sdoos(st, mat, 0, lengte, z+a, z+b, -.01, .05)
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
        # De blinde bogen op de kopwand lopen door boven de lijst (F65730).
        for i in range(n):
            u = (i+.5)*stap
            boog(B, st, u, p.top-1.67, stap*.441, 1.09, .187, .123, p.top-.23, 16)
            if i:
                zuil(B, *st.p(i*stap, z+5.77, .135)[:2], z+5.77, p.top-1.67-z-5.77, .132)
            hek(B, st, u, stap/2, z+5.77, .136, p.data["gaanderij"]["hek_m"])
        B.sdoos(st, "steen", 0, lengte, z+5.61, z+5.78, -.03, .29, True)
    else:
        # De galerij ligt onder de hoge vensters. De bovenlichten boven de deuren (F33161) liggen eronder.
        boven = min((min(z for x, z in rand) for l, r, rand, d in gaten
                     if min(z for x, z in rand) > z+4.5), default=p.top)
        lijst = boven-.14
        galerij = p.data["gaanderij"]
        diepte = galerij["voor_m" if st.n.y > 0 else "achter_m"]
        B.sdoos(st, "steen", 0, lengte, lijst-.205, lijst, -.01, diepte, rug=True)
        B.sdoos(st, "snijwerk", 0, lengte, lijst-.04, lijst+.05, diepte-.052, diepte+.04)
        B.sdoos(st, "steen", 0, lengte, lijst-.15, lijst-.112, diepte-.05, diepte+.032)
        for i in range(int(lengte/.094)):
            x = i*.094
            B.sdoos(st, "snijwerk", x, x+.053, lijst-.117, lijst-.038, diepte-.004, diepte+.022)
        ramen = sorted((l+r)/2 for l, r, rand, d in gaten if min(q[1] for q in rand) > z+4.5 and len(rand) <= 20)
        midden = any(len(rand) > 20 for _, _, rand, _ in gaten)
        randst = Stelsel(st.p(0, 0, diepte-.157), st.n)
        for i, u in enumerate(ramen):
            hoog = midden or (st.n.y < 0 and p.assen[0] < st.p(u, 0).x < p.assen[1])
            dek = (p.midtop if hoog else p.top)-.138
            geboorte = dek-(1.62 if hoog else 1.28)
            links = 0 if i == 0 else (u+ramen[i-1])/2
            rechts = lengte if i == len(ramen)-1 else (u+ramen[i+1])/2
            hek(B, st, u, min(u-links, rechts-u), lijst, diepte-.071, galerij["hek_m"])
            if geboorte-lijst > 1.27:
                boog(B, randst, (links+rechts)/2, geboorte, (rechts-links)/2-.142,
                     dek-geboorte-.211, .173, .157, dek, n=18)
                for x in ([links, rechts] if i == len(ramen)-1 else [links]):
                    x = max(.141, min(lengte-.141, x))
                    q = randst.p(x, lijst)
                    zuil(B, q.x, q.y, lijst, geboorte-lijst, galerij["stijl_m"]/2)
                    B.sdoos(randst, "steen", x-.155, x+.155, geboorte, dek, -.144, .144, True)
        B.sdoos(st, "steen", 0, lengte, lijst-.32, lijst-.2, -.01, .213, True)
        assen = sorted((l+r)/2 for l, r, voet, _ in laag)
        for i, u in enumerate(assen):
            b = min(u-.23, lengte-u-.23, (assen[1]-assen[0])/2)
            boog(B, st, u, lijst-1.42, b*.93, .997, .26, .138, lijst-.19, n=16)
            posities = [(u+assen[i-1])/2] if i else [u-b]
            if i == len(assen)-1:
                posities.append(u+b)
            for x in posities:
                B.sdoos(st, "steen", x-.14, x+.14, z, lijst-1.14, 0, .12)
                B.sdoos(st, "kalk", x-.176, x+.176, lijst-1.39, lijst-.19, -.01, .119)
                B.sdoos(st, "steen", x-.158, x+.158, lijst-1.39, lijst-1.12, 0, .183)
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
