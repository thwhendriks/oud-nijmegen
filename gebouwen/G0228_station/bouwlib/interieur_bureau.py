"""Het plaatsbureau en de driedelige tochtpui op HUA 959-3210."""
from math import cos, sin, sqrt, pi
from .geo import Stelsel
from .interieur_bogen import draai
from .interieur_detail import buis


def windvang(B, p):
    from .interieur_inrichting import paneel, glasdeur
    B.kies("windvang")
    g = p.data["windvang"]
    z, h = p.z, g["hoogte_m"]
    midden = sum(p.assen)/2
    b = g["middenfront_m"]/2
    zij = g["asafstand_m"]/2
    y = p.v+g["zijschot_m"]
    neus = y+g["uitbouw_m"]
    breed = min(p.b-p.kop-midden, midden-p.a-p.kop)
    rand = [(-breed, y), (-zij, y), (-b, neus), (b, neus), (zij, y), (breed, y)]

    def vak(a, q, doorgang=False, openstaand=False):
        dx, dy = q[0]-a[0], q[1]-a[1]
        l = (dx*dx+dy*dy)**.5
        st = Stelsel((midden+(q[0]+a[0])/2, (q[1]+a[1])/2, 0), (-dy, dx, 0))
        w = min(l*.5-.045, b)
        if doorgang:
            if openstaand:
                for s in (-1, 1):
                    blad = Stelsel(st.p(s*w, 0), st.u*s)
                    glasdeur(B, blad, s*w/2, w, z, h*.81, True)
            else:
                glasdeur(B, st, 0, 2*w, z, h*.81, True)
            delen = [(-l/2, -w), (w, l/2)]
        else:
            delen = [(-l/2, l/2)]
        for links, rechts in delen:
            if rechts-links < .09:
                continue
            n = max(1, round((rechts-links)/.49))
            stap = (rechts-links)/n
            for i in range(n):
                u = links+(i+.5)*stap
                paneel(B, st, u, stap, z, .855)
                B.sdoos(st, "portaalglas", u-stap/2, u+stap/2, z+.85, z+h*.81, -.018, 0)
                B.sdoos(st, "eiken", u-stap/2, u-stap/2+.065, z, z+h*.81, -.065, .065, True)
            for hh in (.83, 1.64):
                B.sdoos(st, "lijst", links, rechts, z+hh, z+hh+.068, -.06, .074, True)
        # Doorgaande stijlen tussen beide zijlichten en de deuren.
        for u in ([-w, w] if doorgang else [])+[-l/2, l/2]:
            B.sdoos(st, "eiken", u-.072, u+.072, z, z+h, -.079, .079, True)
            B.sdoos(st, "lijst", u-.045, u+.045, z+.14, z+h-.2, .07, .099)
            for hh in (.12, .85, h*.81, h-.235):
                B.sdoos(st, "lijst", u-.094, u+.094, z+hh-.046, z+hh+.046, -.106, .106, True)
        for i in range(1, 5):
            u = l*(i/5-.5)
            B.sdoos(st, "lijst", u-.023, u+.023, z+h*.81, z+h, -.05, .05, True)
        B.sdoos(st, "portaalglas", -l/2, l/2, z+h*.81, z+h-.168, -.018, 0)
        for t, dik in ((.81, .124), (.944, .129), (.979, .184), (1, .201)):
            B.sdoos(st, "lijst", -l/2-.022, l/2+.022, z+h*t-.063, z+h*t, -dik, dik, True)
        n = max(1, int(l/.125))
        for i in range(n):
            u = l*((i+.5)/n-.5)
            B.sdoos(st, "eiken", u-.037, u+.037, z+h-.185, z+h-.105, .122, .16)

    for i, (a, q) in enumerate(zip(rand, rand[1:])):
        vak(a, q, i%2 == 0, i == 2)
    for s in (-1, 1):
        vak((s*zij, p.v), (s*zij, y))
    for (x0, y0), (x1, y1) in zip(rand, rand[1:]):
        B.vlak("eiken", [(midden+x0, p.v, z+h), (midden+x1, p.v, z+h),
                         (midden+x1, y1, z+h), (midden+x0, y0, z+h)])


class Front:
    """Afstand langs de pui als lokale u. Het blad en de panelen delen de bocht."""
    def __init__(self, x, y, recht, straal):
        self.x, self.y, self.half, self.r = x, y, recht/2, straal

    def p(self, u, z, d=0):
        s = 1 if u >= 0 else -1
        bocht = max(0, abs(u)-self.half)
        a = min(pi/2, bocht/self.r)
        x = self.x+s*(min(self.half, abs(u))+(self.r+d)*sin(a))
        y = self.y+self.r-(self.r+d)*cos(a)+bocht-self.r*a
        from mathutils import Vector
        return Vector((x, y, z))


def loketten(B, p):
    from .interieur_inrichting import paneel, glasdeur, kroon
    B.kies("loketten")
    g = p.data["loketten"]
    z, y, a = p.z, p.front, p.achter-.025
    blad, lijst = z+g["blad_m"], z+g["lijst_m"]
    st = Front(sum(p.assen)/2, y, g["recht_m"], g["hoekstraal_m"])
    n = g["vakken"]
    bocht = st.r*pi/2
    eind = st.half+bocht
    l, r = st.x-st.half-st.r, st.x+st.half+st.r
    stap = g["stap_m"]
    uit = g["overstek_m"]

    def band(mat, links, rechts, laag, hoog, d0, d1):
        # Ook de onderzijde en het overstek volgen de ronding.
        aantal = max(1, round((rechts-links)/.106))
        for j in range(aantal):
            u = links+(rechts-links)*j/aantal
            v = links+(rechts-links)*(j+1)/aantal
            B.sdoos(st, mat, u, v, laag, hoog, d0, d1, True)

    grenzen = [-eind]+[st.half*(2*k/(n-2)-1) for k in range(n-1)]+[eind]
    for k, (links, rechts) in enumerate(zip(grenzen, grenzen[1:])):
        u = (links+rechts)/2 if k in (0, n-1) else (k-n//2)*stap
        for j in range(4):
            w = (rechts-links)/4
            x = links+(j+.5)*w
            paneel(B, st, x, w, z+.12, blad-z-.205)
            B.sdoos(st, "lijst", x-.08, x+.08, z+.359, blad-.24, .002, .015)
        # Zijruiten en bovenlichten. Toog met open mond voor het doorgeven.
        for x0, x1 in ((links, u-.335), (u+.335, rechts), (u-.335, u+.335)):
            band("ruit", x0, x1, blad+.62 if x0 == u-.335 else blad, lijst, -.116, -.109)
        for x in (links, u-.335, u+.335, rechts):
            B.sdoos(st, "eiken", x-.049, x+.049, blad, lijst, -.13, .046, True)
            B.sdoos(st, "lijst", x-.027, x+.027, blad+.12, lijst-.19, .045, .066)
            for hh in (blad+.076, blad+.6, lijst-.244):
                B.sdoos(st, "lijst", x-.064, x+.064, hh-.034, hh+.034, -.09, .079, True)
        B.sdoos(st, "eiken", u-.335, u+.335, blad+.495, blad+.632, -.11, .049, True)
        for s in (-1, 1):
            x = u+s*.261
            B.sdoos(st, "eiken", x-.07, x+.07, blad, blad+.52, -.11, .052, True)
            B.staaf("messing", st.p(u+.192*s, blad, .057), st.p(u+.192*s, blad+.305, .057), .015, 10)
        pad = [st.p(u+.194*cos(j*pi/24), blad+.303+.194*sin(j*pi/24), .055) for j in range(25)]
        buis(B, "lijst", pad, .034, 10)
        B.sdoos(st, "inkt", u-.224, u+.224, blad, blad+.504, -.37, -.362, True)
        B.sdoos(st, "messing", u-.228, u+.228, blad, blad+.016, .027, uit-.045, True)
        # Aankondiging naast de opening, met een rand en een korte kopregel.
        x = u-.494
        for mat, w, h, d in (("eiken", .185, .404, .081), ("beslag", .17, .39, .091),
                             ("papier", .158, .378, .097)):
            B.sdoos(st, mat, x-w, x+w, blad+.684-h, blad+.684+h, d-.015, d, True)
        for i in range(12):
            hh = blad+.381+.048*i
            b = .123 if i < 10 else .069
            B.sdoos(st, "inkt", x-b, x+b-.014*(i%3), hh, hh+(.016 if i == 11 else .006), .097, .099)
    for hh, h, d, mat in [(z, .123, .077, "eiken"), (blad-.128, .06, .118, "lijst"),
                          (blad-.073, .073, uit, "marmer"), (lijst-.49, .063, .055, "lijst"),
                          (lijst-.163, .145, .102, "eiken"), (lijst-.02, .087, .162, "lijst"),
                          (lijst+.07, .058, .202, "eiken")]:
        band(mat, -eind, eind, hh, hh+h, -.126, d)
    for j in range(92):
        x = eind*((j+.5)/46-1)
        B.sdoos(st, "lijst", x-.039, x+.039, lijst-.094, lijst, .096, .138)
    for s, x in [(-1, l), (1, r)]:
        zij = Stelsel((x, y+st.r, 0), (s, 0, 0))
        breed = a-y-st.r
        for j in range(3):
            glasdeur(B, zij, s*breed*(j+.5)/3, breed/3, z, lijst-z)
        kroon(B, zij, min(0, s*breed), max(0, s*breed), lijst)

    # F65730 en ZN36252 tonen doorlopende wachtrijhekken tot voorbij de beugels.
    for x in grenzen[1:-1]:
        lengte = g["hek_m"]+g["beugel_m"]
        for j in range(4):
            q = st.p(x, z, uit+.03+lengte*j/3)
            draai(B, q.x, q.y, z, [(h, w, mat) for h, w, mat in [
                  (0, .051, "brons"), (.064, .05, "brons"), (.117, .022, "ijzer"),
                  (.81, .019, "beslag"), (.85, .031, "brons"), (.884, .022, "ijzer"),
                  (1.01, .022, "beslag"), (1.05, .038, "beslag"), (1.088, 0, "beslag")]], 10)
        for hh in (.128, .84, 1.018):
            B.staaf("brons", st.p(x, z+hh, uit), st.p(x, z+hh, uit+.03+lengte), .022, 10)

    # Schuin schrijfblad met opstaande rand voor het hoekloket (ZN36252).
    for s in (-1, 1):
        u = s*(st.half+bocht*.50)
        lijn = Stelsel(st.p(u, 0, uit+.54), (s, -1, 0))
        for x in (-.277, .277):
            for d in (-.145, .145):
                B.staaf("brons", lijn.p(x, z, d), lijn.p(x, blad-.026, d), .021, 8)
            B.staaf("brons", lijn.p(x, z+.13, -.15), lijn.p(x, z+.13, .15), .019, 8)
        B.sdoos(lijn, "lijst", -.325, .325, blad-.19, blad-.061, -.18, .18, True)
        for h, mat in ((0, "eiken"), (.034, "marmer")):
            B.hex(mat, *[[lijn.p(x, blad+h-.29*d+k, d) for x, d in
                           ((-.34, -.21), (.34, -.21), (.34, .21), (-.34, .21))]
                          for k in (-.033, 0)])
        B.sdoos(lijn, "eiken", -.34, .34, blad+.045, blad+.21, -.212, -.189, True)

    def kap(x, t, dh=0):
        dx = max(0, abs(x-st.x)-st.half)
        voor = y+st.r-sqrt(max(0, st.r**2-dx**2))
        return (x, (a+voor)/2+(a-voor)*cos(t)/2, lijst+.128+g["kap_m"]*sin(t)+dh)

    xs = [l+(r-l)*k/(n*3) for k in range(n*3+1)]
    for x0, x1 in zip(xs, xs[1:]):
        for j in range(28):
            t, t1 = j*pi/28, (j+1)*pi/28
            B.vlak("kap", [kap(x0, t), kap(x0, t1), kap(x1, t1), kap(x1, t)])
    for x in xs:
        buis(B, "lijst", [kap(x, k*pi/28, .015) for k in range(29)], .027, 8)
    for x in (l, r):
        B.vlak("kap", [kap(x, k*pi/28) for k in range(29)])
    for k in range(n*3+1):
        x, yy, zz = xs[k], (a+y)/2, lijst+.128+g["kap_m"]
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
    B.staaf("brons", (l, yy, zz), (r, yy, zz), .052, 6)
