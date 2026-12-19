"""Steenwerk. Profielen in verhouding tot de schacht, vrije invulling C."""
from math import sin, cos, pi, sqrt
from .geo import Stelsel


def draai(B, x, y, z, profiel, n=16):
    for (h, r, mat), (h1, r1, _) in zip(profiel, profiel[1:]):
        B.ring(mat, x, y, r, z+h, r1, z+h1, n)


def zuil(B, x, y, z, h, r, wacht=False):
    steen = "room" if wacht else "steen"
    kap = "brons" if wacht else "snijwerk"
    # Achtkante sokkel, torus, taps toelopende schacht, bladkapiteel.
    draai(B, x, y, z, [(0, 1.5*r, "voet"), (1.7*r, 1.48*r, "voet"),
                        (1.9*r, 1.18*r, steen)], 8)
    draai(B, x, y, z, [(1.9*r, 1.18*r, steen), (2*r, 1.4*r, steen),
                        (2.18*r, 1.39*r, steen), (2.32*r, 1.05*r, steen),
                        (2.48*r, r, steen), (h-2.95*r, .92*r, kap),
                        (h-2.85*r, 1.08*r, kap), (h-2.65*r, r, kap),
                        (h-.65*r, 1.48*r, kap), (h-.47*r, 1.68*r, kap),
                        (h-.28*r, 1.68*r, steen), (h-.22*r, 1.48*r, steen),
                        (h, 1.48*r, steen)])
    for i in range(10):
        a = i*pi/5
        dx, dy = r*cos(a), r*sin(a)
        for f, g, k in [(-2.7, -1.2, 1.55), (-1.9, -.68, 1.68)]:
            B.staaf(kap, (x+dx, y+dy, z+h+f*r), (x+k*dx, y+k*dy, z+h+g*r), .24*r, 5)
            B.staaf(kap, (x+k*dx+.27*dy, y+k*dy-.27*dx, z+h+g*r),
                    (x+k*dx-.27*dy, y+k*dy+.27*dx, z+h+g*r), .29*r, 7)
    if wacht:
        for hh in (r*3, h*.56):
            draai(B, x, y, z+hh, [(-.9*r, r, steen), (-.5*r, 1.5*r, steen),
                                   (0, 1.66*r, steen), (.55*r, 1.5*r, steen),
                                   (.8*r, r, steen)], 12)
    else:
        for i in range(4, 14, 2):
            B.paal("voeg", x, y, z+r*i, z+r*i+.009, r*(1.025-.006*i), 16)


def boog(B, st, u, z, r, h, breed, diep, top=None, n=24):
    """Elliptische archivolt, sluitstenen en eventueel het vlak tot de lijst."""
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
    k = 0
    while z < top-.001:
        eind = min(z+(.24 if k % 2 else .43), top)
        B.paal("steen" if k % 2 else "rib", x, y, z, eind, r, 10)
        z, k = eind, k+1


def arcaden(B, p):
    z, r = p.kapiteel, p.straal
    ys = [p.d+.19, p.voor, p.na, p.achter-.19]
    for x in (p.a, p.b):
        st = Stelsel((x, 0, 0), (1, 0, 0))
        for j, y in enumerate(ys):
            B.kies("zuilen")
            zuil(B, x, y, p.z, z-p.z, r if j in (1, 2) else r*.8)
            B.kies("bogen")
            gestreept(B, x, y, z, p.top-.2, .31)
            for s in (-1, 1):
                gestreept(B, x+s*.37, y, z, p.top-.35, .14)
        for i, (l, h) in enumerate(zip(ys, ys[1:])):
            u, half = (l+h)/2, (h-l)/2
            sprong = half-.23
            lijst = z+sprong+.73
            boog(B, st, u, z, half-.25, sprong, .38, .32, lijst)
            n = 3 if i == 1 else 2
            stap = (h-l)/n
            plafond = p.top+(p.data["gewelf"]["rijzing_m"] if i == 1 else -.15)
            for j in range(n):
                y = l+(j+.5)*stap
                boog(B, st, y, plafond-stap*.53, stap*.46, stap*.44, .17, .18, n=12)
                if j:
                    yy = l+j*stap
                    if i == 1 and j == 1:
                        gestreept(B, x, u, lijst-.56, plafond-.3, .21)
                    zuil(B, x, yy, lijst, plafond-stap*.53-lijst, .13)
        B.kies("lampen")
        lamp(B, x, p.diep/2, z+((p.na-p.voor)/2-.23), r)


def lamp(B, x, y, z, r):
    bodem = z-3.25
    B.paal("brons", x, y, bodem, z, .023)
    for k in range(16):
        a, b = pi*k/8, pi*(k+1)/8
        B.staaf("brons", (x, y+.55*cos(a), z-.5+.55*sin(a)),
                (x, y+.55*cos(b), z-.5+.55*sin(b)), .025)
    draai(B, x, y, bodem, [(-.47, .045, "brons"), (-.39, .14, "opaal"),
                            (-.24, r*.84, "opaal"), (0, r, "opaal"),
                            (.24, r*.84, "opaal"), (.36, r*.54, "brons"),
                            (.4, r*1.35, "brons"), (.47, r*.55, "brons"),
                            (.57, r*.35, "brons"), (.84, r*.29, "brons"),
                            (.94, .025, "brons")])
    for i in range(6):
        a = i*pi/3
        for sign in (-1, 1):
            B.staaf("brons", (x+r*cos(a), y+r*sin(a), bodem),
                    (x+.53*r*cos(a), y+.53*r*sin(a), bodem+.38*sign), .012)


def gewelf(B, p):
    """Vier gebogen gewelfkappen per vak met een gemeenschappelijke diagonaal."""
    B.kies("gewelf")
    g = p.data["gewelf"]
    xs = [p.l, p.a, p.b, p.h]
    ys = [p.d, p.voor, p.na, p.achter]
    for i, (l, h) in enumerate(zip(xs, xs[1:])):
        for j, (v, a) in enumerate(zip(ys, ys[1:])):
            def punt(u, w):
                x = (l+h+u*(h-l))/2
                y = (v+a+w*(a-v))/2
                # Houd ruimte voor kap, dakvensters en schoorstenen.
                afstand = min(x-p.l, p.h-x, y-p.d, p.achter-y)
                extra = min(g["rijzing_m"], max(0, afstand-.9)*.95)
                f = sqrt(max(0, 1-min(abs(u), abs(w))**2))
                return (x, y, p.top-.05+extra-g["inzet_m"]*(1-f))

            n = 12
            ts = [sin(pi*k/(2*n)) for k in range(n+1)]
            for sx in (-1, 1):
                for sy in (-1, 1):
                    for k, t in enumerate(ts[:-1]):
                        b = ts[k+1]
                        for m in range(k, n):
                            c, d = ts[m:m+2]
                            rand = [(c, t), (d, t), (d, b)]
                            if m != k:
                                rand.append((c, b))
                            for deel in (rand, [(w, u) for u, w in reversed(rand)]):
                                B.vlak("kalk", [punt(sx*u, sy*w) for u, w in deel][::-sx*sy])
                        B.staaf("steen" if k%4 == 2 else "rib", punt(sx*t, sy*t),
                                punt(sx*b, sy*b), .105, 7)
            x, y, z = punt(0, 0)
            draai(B, x, y, z, [(-.52, .03, "steen"), (-.4, .18, "steen"),
                               (-.26, .13, "steen"), (-.12, .32, "steen"), (0, .35, "steen")])
            # Sluit de ruimte tussen het gewelf en het vlakke boveneinde van de wand.
            for s in (-1, 1):
                if (i, s) in ((0, -1), (2, 1)) or (j, s) in ((0, -1), (2, 1)):
                    for k in range(-n, n):
                        for vast, aan in ((True, (i, s) in ((0, -1), (2, 1))),
                                          (False, (j, s) in ((0, -1), (2, 1)))):
                            if aan:
                                u, w = k/n, (k+1)/n
                                q, t = (punt(s, u), punt(s, w)) if vast else (punt(u, s), punt(w, s))
                                B.vlak("kalk", [q, t, (*t[:2], p.top), (*q[:2], p.top)])
    # Vrijhouden van de traptoren en de wandverspringing.
    rechts = type(B)().kies("hoek")
    rechts.v.extend(B.v)
    rechts.knip(0, (p.toren, 0, 0), (-1, 0, 0))
    rechts.knip(0, (0, p.hoek, 0), (0, -1, 0))
    B.knip(0, (p.toren, 0, 0), (1, 0, 0))
    B.v.extend(rechts.v)
