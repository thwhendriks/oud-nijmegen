"""De driedelige tochtpui op HUA 959-3210, en de aanroep van het plaatskaartenbureau."""
from .geo import Stelsel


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


def loketten(B, p):
    """Het plaatskaartenbureau (B1.7) staat per onderdeel in de map plaatskaartenbureau/."""
    from . import plaatskaartenbureau
    plaatskaartenbureau.bouw(B, p)
