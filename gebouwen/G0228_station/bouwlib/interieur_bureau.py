"""De driedelige tochtpui op HUA 959-3210, en de aanroep van het plaatskaartenbureau."""
from math import atan2, pi

from mathutils import Vector

from .geo import Stelsel


def windvang(B, p):
    """Tochtportaal: vaste vakken en dubbele deuren met kolonnetten, onder een gekanteelde kroon.

    De stijlen staan op 959-3210, de hoogten komen van F65729, F33161 en F65731.
    Een punt ligt op afstand t langs een lijn, d meter naar de hal toe.
    """
    B.kies("windvang")
    g = p.data["windvang"]
    vloer, midden = p.z, sum(p.assen)/2
    b, zij = g["middenfront_m"]/2, g["asafstand_m"]/2
    y = p.v+g["zijschot_m"]
    neus = y+g["uitbouw_m"]
    breed = min(p.b-p.kop-midden, midden-p.a-p.kop)
    licht, tussen = g["licht_m"], g["roedestijl_m"]
    onder, (glas0, glas1), roede = g["paneel_m"], g["glas_m"], g["roede_m"]
    boven0, boven1 = g["bovenlicht_m"]
    voet, tand, lijst, fries = g["kroon_m"]
    top, (steek, gleuf, diep) = g["hoogte_m"], g["kanteel_m"]

    class Lijn:
        """Gebroken lijn met verstekhoeken. De hal ligt links van de looprichting."""

        def __init__(self, punten):
            self.q = [Vector((midden+x, yy, 0)) for x, yy in punten]
            self.r = [(n-m).normalized() for m, n in zip(self.q, self.q[1:])]
            self.n = [Vector((-r.y, r.x, 0)) for r in self.r]
            self.l = [(n-m).length for m, n in zip(self.q, self.q[1:])]

        def p(self, i, t, h, d):
            for rand, k in ((t <= 0, i), (t >= self.l[i], i+1)):
                if rand:
                    m, n = self.n[max(k-1, 0)], self.n[min(k, len(self.n)-1)]
                    plek = self.q[k]+(m+n)*d/(1+m.dot(n))
                    break
            else:
                plek = self.q[i]+self.r[i]*t+self.n[i]*d
            return (plek.x, plek.y, vloer+h)

        def blok(self, mat, i, t0, t1, h0, h1, d0, d1, rug=True):
            a, v = ([self.p(i, t1, h0, d), self.p(i, t0, h0, d), self.p(i, t0, h1, d), self.p(i, t1, h1, d)]
                    for d in (d0, d1))
            B.hex(mat, a, v, rug)

        def profiel(self, mat, punten):
            for (d0, h0), (d1, h1) in zip(punten, punten[1:]):
                for i, l in enumerate(self.l):
                    B.vlak(mat, [self.p(i, l, h0, d0), self.p(i, 0, h0, d0), self.p(i, 0, h1, d1), self.p(i, l, h1, d1)])

        def hoek(self, k, half, d, h):
            """Hoekstijl om punt k, met de twee kanten evenwijdig aan de vakken."""
            i, j = k-1, k
            li = self.l[i]
            rond = [self.p(i, li-half, 0, d), self.p(i, li, 0, d), self.p(j, half, 0, d),
                    self.p(j, half, 0, -d), self.p(i, li, 0, -d), self.p(i, li-half, 0, -d)]
            for m, n in zip(rond, rond[1:]+rond[:1]):
                B.vlak("eiken", [n, m, (m[0], m[1], vloer+h), (n[0], n[1], vloer+h)])

    def kolonnet(lijn, i, t, h0, h1):
        """Gedraaid zuiltje tegen de stijl: schacht, ringen en een vaasje onder de regel (F65729)."""
        x, yy, _ = lijn.p(i, t, 0, .028)
        a = atan2(lijn.n[i].y, lijn.n[i].x)
        delen = [(h0, .028), (h0+.035, .021), (h1-.31, .021), (h1-.29, .032), (h1-.25, .017),
                 (h1-.17, .031), (h1-.05, .018), (h1, .033)]
        for (ha, ra), (hb, rb) in zip(delen, delen[1:]):
            B.ring("lijst", x, yy, ra, vloer+ha, rb, vloer+hb, 4, a-pi/2, a+pi/2)

    def vak(lijn, i, t0, t1, n=2, hart=None, breedte=licht, sier=True):
        """Vak met n lichten: panelen, glas met een roede, regel met lijst en bovenlichten."""
        hart = (t0+t1)/2 if hart is None else hart
        eerste = hart-(n*breedte+(n-1)*tussen)/2
        ramen = [(eerste+k*(breedte+tussen), eerste+k*(breedte+tussen)+breedte) for k in range(n)]
        randen = [t0]+[t for r in ramen for t in r]+[t1]
        for a, e in zip(randen[::2], randen[1::2]):
            lijn.blok("eiken", i, a, e, 0, glas1, -.036, .030)
            lijn.blok("eiken", i, a, e, boven0, boven1, -.036, .030)
        for a, e in ramen:
            lijn.blok("eiken", i, a, e, onder[0], onder[1], -.012, .008)
            lijn.blok("lijst", i, a+.05, e-.05, onder[0]+.05, onder[1]-.05, .006, .020, False)
            lijn.blok("eiken", i, a, e, 0, onder[0], -.033, .027)
            lijn.blok("eiken", i, a, e, onder[1], glas0, -.033, .027)
            lijn.blok("lijst", i, a, e, roede-.018, roede+.018, -.022, .022)
            for h0, h1 in ((glas0, glas1), (boven0, boven1)):
                lijn.blok("portaalglas", i, a, e, h0, h1, -.006, .004)
        lijn.blok("eiken", i, t0, t1, glas1, boven0, -.039, .033)
        lijn.blok("eiken", i, t0, t1, boven1, voet+.01, -.039, .033)
        if sier:
            regel = g["regellijst_m"]
            lijn.blok("lijst", i, t0, t1, regel[0], regel[0]+.022, .030, .058, False)
            lijn.blok("lijst", i, t0, t1, regel[1]-.03, regel[1], .030, .072, False)
            for t in [ramen[0][0]-tussen/2]+[r[1]+tussen/2 for r in ramen]:
                kolonnet(lijn, i, t, glas0, glas1)
                kolonnet(lijn, i, t, boven0, boven1)

    front = Lijn([(-breed, y), (-zij, y), (-b, neus), (b, neus), (zij, y), (breed, y)])
    half, dikte = (m/2 for m in g["stijl_m"])
    for k in range(1, 5):
        front.hoek(k, half, dikte, voet+.01)
    # Zijvakken: vast vak, dubbele deur, vast vak. x is de afstand tot de middenas.
    s1, s2 = g["zijstijlen_m"]
    deur, einde = (s1+s2)/2, g["zijeinde_m"]
    for i, om in ((0, lambda x: breed-x), (4, lambda x: x-zij)):
        def zijvak(x0, x1, hart):
            vak(front, i, *sorted((om(x0), om(x1))), hart=om(hart))
        for x in (s1, s2):
            front.blok("eiken", i, *sorted((om(x-half), om(x+half))), 0, voet+.01, -dikte, dikte)
        front.blok("eiken", i, *sorted((om(einde-.03), om(breed))), 0, voet+.01, -dikte, dikte)
        zijvak(zij+half, s1-half, (zij+s1)/2+.045)
        zijvak(s1+half, deur-.004, deur-g["bladhart_m"][0])
        zijvak(deur+.004, s2-half, deur+g["bladhart_m"][0])
        zijvak(s2+half, einde-.03, (s2+einde)/2)
    # Schuine kanten met drie lichten en het middenfront met een dubbele deur.
    for i in (1, 3):
        l = front.l[i]
        vak(front, i, half, l-half, 3, breedte=g["licht_schuin_m"])
    for s in (-1, 1):
        vak(front, 2, *sorted((b+s*.004, b+s*(b-half))), hart=b+s*g["bladhart_m"][1])

    # Kroon: lijst, tandlijst, lijst, fries en kantelen met een schuin aflopende gleuf.
    front.profiel("lijst", [(.02, voet), (.100, voet), (.100, voet+.030), (.085, voet+.045), (.085, tand),
                            (.140, tand+.012), (.152, tand+.030), (.152, lijst-.022), (.128, lijst),
                            (.128, fries), (.050, fries+.075), (.050, lijst+.02)])
    for i, l in enumerate(front.l):
        n = max(1, round(l/steek))
        for k in range(n+1):
            t0, t1 = (k-1)*l/n+(l/n+gleuf)/2, k*l/n+(l/n-gleuf)/2
            front.blok("lijst", i, max(0, t0), min(l, t1), fries-.004, top, .132-diep, .132)
        n = max(1, round(l/g["tand_m"]))
        for k in range(n):
            t = (k+.5)*l/n
            front.blok("eiken", i, t-.017, t+.017, voet+.050, tand-.004, .083, .122, False)

    # Zijschotten tussen de drie ingangen: vast licht, enkele klapdeur, vast licht en een dicht stuk.
    for s in (-1, 1):
        schot = Lijn([(s*zij, y-dikte), (s*zij, p.v)])
        q0, q1, q2 = (q-dikte for q in g["schotstijlen_m"])
        for q in (q0, q1, q2):
            schot.blok("eiken", 0, q-half, q+half, 0, voet, -.070, .070)
        vak(schot, 0, 0, q0-half, 1, sier=False)
        vak(schot, 0, q0+half, q1-half, 2, sier=False)
        vak(schot, 0, q1+half, q2-half, 1, sier=False)
        schot.blok("eiken", 0, q2+half, schot.l[0], 0, voet, -.045, .045)

    # Plankendak achter de kantelen (959-3211) en een plafond binnenin.
    voor = [(x-midden, yy) for x, yy, _ in [front.p(0, 0, 0, .051)]+[front.p(i, front.l[i], 0, .051) for i in range(5)]]
    for (x0, y0), (x1, y1) in zip(voor, voor[1:]):
        plafond = [(midden+x0, p.v), (midden+x1, p.v), (midden+x1, y1), (midden+x0, y0)]
        B.vlak("eiken", [(*q, vloer+voet+.004) for q in reversed(plafond)])
    (_, (x1, y1), (x2, y2)), naad = voor[:3], .004
    for a, e in ((p.v, y1), (y1, y2)):
        n = max(1, round((e-a)/g["dakplank_m"]))
        for k in range(n):
            q0, q1 = a+(e-a)*k/n+naad, a+(e-a)*(k+1)/n-naad
            r0, r1 = (breed if q < y1 else -x1+(x1-x2)*(q-y1)/(y2-y1) for q in (q0, q1))
            B.vlak("eiken", [(midden-r0, q0, vloer+lijst+.025), (midden+r0, q0, vloer+lijst+.025),
                             (midden+r1, q1, vloer+lijst+.025), (midden-r1, q1, vloer+lijst+.025)])


def loketten(B, p):
    """Het plaatskaartenbureau (B1.7) staat per onderdeel in de map plaatskaartenbureau/."""
    from . import plaatskaartenbureau
    plaatskaartenbureau.bouw(B, p)
