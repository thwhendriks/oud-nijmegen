"""Steenwerk. Profielen in verhouding tot de schacht, vrije invulling C."""
from math import sin, cos, pi, sqrt
from .geo import Stelsel
from .interieur_detail import buis, metsel


def draai(B, x, y, z, profiel, n=16):
    if B.detail == 1:
        n = min(n, 32 if max(w for _, w, _ in profiel) > .3 else 16)
    for (h, r, mat), (h1, r1, _) in zip(profiel, profiel[1:]):
        B.ring(mat, x, y, r, z+h, r1, z+h1, n)


def zuil(B, x, y, z, h, r, wacht=False, hoofd=False):
    steen = "room" if wacht else "steen"
    kap = "brons" if wacht else "snijwerk"
    # Vierkante dekplaat, ronde schacht met echte terugliggende voegen.
    draai(B, x, y, z, [(0, 1.5*r, "voet"), (1.55*r, 1.5*r, "voet"),
                        (1.78*r, 1.29*r, "voet"), (1.83*r, 1.29*r, steen)], 8)
    profiel = [(1.83, 1.175), (1.88, 1.37), (1.93, 1.413), (2.03, 1.435),
               (2.107, 1.41), (2.17, 1.33), (2.2, 1.16), (2.24, 1.16),
               (2.26, 1.09), (2.36, 1.025), (2.49, 1)]
    draai(B, x, y, z, [(a*r, b*r, steen) for a, b in profiel], 64)
    nek = h-2.95*r
    schacht = [(2.49*r, r, steen)]
    if hoofd:
        for i in range(1, 5):
            hh = 2.49*r+(nek-2.49*r)*i/5
            w = r*(1-.016*i)
            schacht.extend([(hh-.007, w, steen), (hh-.003, w-.004, "voeg"),
                            (hh+.003, w-.004, steen), (hh+.007, w, steen)])
    schacht.append((nek, .92*r, steen))
    draai(B, x, y, z, schacht, 64)
    profiel = [(-2.95, .92), (-2.86, .963), (-2.83, 1.073), (-2.788, 1.135),
               (-2.71, 1.15), (-2.64, 1.117), (-2.61, 1.015), (-2.47, 1),
               (-1.9, 1.04), (-1.43, 1.175), (-.94, 1.384), (-.73, 1.44),
               (-.655, 1.53), (-.57, 1.59), (-.47, 1.59), (-.441, 1.49),
               (-.376, 1.49), (-.35, 1.71), (-.285, 1.71), (-.27, 1.64), (0, 1.64)]
    draai(B, x, y, z+h, [(a*r, b*r, kap) for a, b in profiel], 48)
    b = 1.445*r
    B.doos(kap, x-b, y-b, z+h-.28*r, x+b, y+b, z+h)
    B.schijf(kap, x, y, 1.64*r, z+h, 48)
    if not hoofd:
        for i in range(10):
            a = i*pi/5
            pad = [(x+r*d*cos(a), y+r*d*sin(a), z+h+f*r) for d, f in
                   [(1, -3.08), (1.04, -2.54), (1.3, -1.7), (1.65, -1.08),
                    (1.825, -1.21), (1.75, -1.41)]]
            buis(B, kap, pad, [w*r for w in (.045, .139, .244, .24, .16, .075)])
    if wacht:
        for hh in (r*3, h*.56):
            draai(B, x, y, z+hh, [(a*r, b*r, steen) for a, b in
                  [(-.9, .92), (-.76, 1.19), (-.66, 1.2), (-.49, 1.41),
                   (-.2, 1.49), (.16, 1.46), (.25, 1.55), (.34, 1.55),
                   (.36, 1.39), (.57, 1.31), (.72, .93)]], 40)
            for i in range(12):
                a = i*pi/6
                buis(B, steen, [(x+r*d*cos(a), y+r*d*sin(a), z+hh+f*r) for d, f in
                     [(1.05, -.74), (1.389, -.451), (1.45, -.18), (1.41, .18)]],
                     [w*r for w in (.05, .18, .22, .074)])


def boog(B, st, u, z, r, h, breed, diep, top=None, n=40):
    """Elliptische archivolt, sluitstenen en eventueel het vlak tot de lijst."""
    if B.detail == 1:
        n = min(n, 24 if r > 2 else 12)

    def punt(a, t, d):
        return st.p(u+(r+t)*cos(a), z+(h+t)*sin(a), d)

    for i in range(n):
        a, b = i*pi/n, (i+1)*pi/n
        blok = i % 3 == 1 or i in (n//2, n//2-1)
        w = breed*(1.15 if blok else .91)
        d = diep+(.024 if blok else 0)
        B.hex("steen" if blok else "snijwerk",
              [punt(a, 0, -d), punt(a, w, -d), punt(b, w, -d), punt(b, 0, -d)],
              [punt(a, 0, d), punt(a, w, d), punt(b, w, d), punt(b, 0, d)])
        for k in (-1, 1):
            B.staaf("snijwerk", punt(a, .04, k*d), punt(b, .04, k*d), breed*.095)
            if top:
                p, q = punt(a, .02, k*diep*.83), punt(b, .02, k*diep*.83)
                B.vlak("kalk", [q, p, (*p.xy, top), (*q.xy, top)][::k])
    if top:
        B.sdoos(st, "steen", u-r, u+r, top-.12, top, -diep, diep, rug=True)


def gestreept(B, x, y, z, top, r):
    voet = z
    z = min(top, z+1.29*r)
    punten, materialen = [(x, y, voet), (x, y, z)], ["steen"]
    draai(B, x, y, voet, [(h*r, w*r, "snijwerk") for h, w in
          [(0, 1), (.113, 1.116), (.26, 1.116), (.36, 1.04), (.414, 1)]], 32)
    while z < top-.001:
        band = (len(materialen)-1) % 2
        z = min(z+(.233 if band else .402), top)
        punten.append((x, y, z))
        materialen.append("steen" if band else "rib")
    metsel(B, punten, r, materialen, 32)


def arcaden(B, p):
    z, r = p.kapiteel, p.straal
    ys = [p.rijen[0], p.voor, p.na, p.rijen[-1]]
    for x in p.assen:
        st = Stelsel((x, 0, 0), (1, 0, 0))
        for j, y in enumerate(ys):
            B.kies("zuilen")
            zuil(B, x, y, p.z, z-p.z, r if j in (1, 2) else r*.89, hoofd=j in (1, 2))
            B.kies("bogen")
            # Hart van de pijler in lichte natuursteen, drie gekoppelde ribben.
            top = p.midtop-p.data["gewelf"]["inzet_m"]-.12
            if not p.a+.5 < x < p.b-.5:
                top = min(top, p.top-.07)
            B.doos("steen", x-.27, y-.27, z, x+.27, y+.27, top)
            for s in (-1, 1):
                gestreept(B, x+s*.305, y, z, top if x*s < 0 else p.top-1.42, .122)
                for k in (-1, 1):
                    gestreept(B, x+s*.242, y+k*.251, z, p.top-1.4, .078)
        for i, (l, h) in enumerate(zip(ys, ys[1:])):
            u, half = (l+h)/2, (h-l)/2
            sprong = half-.23
            lijst = z+sprong+.73
            boog(B, st, u, z, half-.25, sprong, .38, .32, lijst)
            # F65731 toont boven de grote scheiboog drie kleine doorkijken.
            n = 3 if i == 1 else 2
            stap = (h-l)/n
            plafond = p.top-.21
            geboorte = max(lijst+.74, plafond-stap*.68)
            for j in range(n):
                y = l+(j+.5)*stap
                boog(B, st, y, geboorte, stap*.465, stap*.435, .158, .181,
                     top=p.top-.11, n=18)
                if j:
                    B.sdoos(st, "steen", l+j*stap-.127, l+j*stap+.127,
                            geboorte-.01, p.top-.11, -.192, .192, True)
                    zuil(B, x, l+j*stap, lijst, geboorte-lijst, .119)
            if i == 1:
                gestreept(B, x, u, lijst-.56, p.midtop-1.59, .183)
        B.kies("lampen")
        lamp(B, x, p.hart, z+((p.na-p.voor)/2-.23), r)


def lamp(B, x, y, z, r):
    # Halve ijzeren beugel onder de sluitsteen, katrol en dubbele hijslijn.
    def punt(u, h, d=0):
        return (x+d*r, y+u*r, z+h*r)

    buis(B, "ijzer", [punt(1.72*cos(i*pi/40), -.09-1.72*sin(i*pi/40))
                      for i in range(41)], .071*r, 12)
    for s in (-1, 1):
        B.paal("ijzer", x, y+s*1.72*r, z-.167*r, z+.04*r, .198*r, 20)
        B.staaf("brons", punt(0, -1.85), punt(.13*s, -2.38), .023*r, 10)
    B.staaf("ijzer", punt(0, -2.38, -.12), punt(0, -2.38, .12), .178*r, 28)
    B.staaf("beslag", punt(0, -2.38, -.155), punt(0, -2.38, .155), .061*r, 16)
    g = -8.55
    B.staaf("ijzer", punt(-.153, -2.32), punt(0, g+4.16), .029*r, 10)
    buis(B, "brons", [punt(.16, -2.33), punt(.41, -3.16), punt(.44, g+3.86),
                      punt(.32, g+3.53)], .019*r)
    buis(B, "brons", [punt(-.1, -2.31), punt(-.6, -2.75), punt(-.7, -3.68),
                      punt(-.61, g+3.43), punt(-.34, g+3.19)], .016*r)
    bodem = z+g*r
    def draaiwerk(mat, reeks):
        draai(B, x, y, bodem, [(h*r, w*r, mat) for h, w in reeks], 56)

    draaiwerk("ijzer", [(-1.32, .001), (-1.31, .092), (-1.244, .12), (-1.23, .216),
                        (-1.155, .422), (-1.08, .45), (-1.032, .358)])
    draaiwerk("beslag", [(-1.143, .428), (-1.13, .455), (-1.098, .455), (-1.09, .426)])
    # Opaalglas tussen twee felsranden. De diagonalen liggen op het boloppervlak.
    ts = [-1.17+2.068*i/30 for i in range(31)]
    draaiwerk("opaal", [(1.205*sin(t), cos(t)) for t in ts])
    for j in range(10):
        for s in (-1, 1):
            pad = []
            for t in ts:
                a = j*pi/5+s*(t+1.17)*.61
                w = 1.005*cos(t)
                pad.append(punt(w*sin(a), g+1.205*sin(t), w*cos(a)))
            buis(B, "ijzer", pad, .0065*r, 5)
    for j in range(4):
        buis(B, "ijzer", [punt(1.01*cos(t)*sin(j*pi/2), g+1.205*sin(t),
                               1.01*cos(t)*cos(j*pi/2)) for t in ts], .016*r)
    draaiwerk("ijzer", [(.883, .58), (.923, .724), (.975, .751), (1, .752),
                        (1.012, .94), (1.071, 1.181), (1.123, 1.19), (1.18, 1.129),
                        (1.221, .72), (1.29, .455), (1.39, .475), (1.44, .39)])
    draaiwerk("beslag", [(1.076, 1.182), (1.112, 1.2), (1.136, 1.18)])
    draaiwerk("staal", [(1.395, .405), (1.483, .411), (1.529, .375),
                        (3.681, .375), (3.724, .42), (3.822, .392)])
    for h in (1.488, 3.661, 3.811):
        draaiwerk("beslag", [(h-.046, .378), (h-.029, .432), (h+.018, .432), (h+.042, .389)])
    for i in range(10):
        a = i*pi/5
        B.staaf("ijzer", punt(.377*sin(a), g+1.46, .377*cos(a)),
                punt(.377*sin(a), g+3.68, .377*cos(a)), .016*r, 8)
    draaiwerk("ijzer", [(3.77, .39), (3.862, .41), (3.94, .236), (4.11, .131),
                        (4.157, .139), (4.18, .01)])
