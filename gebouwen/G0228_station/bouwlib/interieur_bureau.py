"""De driedelige tochtpui op HUA 959-3210, en de aanroep van het plaatskaartenbureau."""
from math import atan2, cos, pi, sin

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
    onder, (glas0, glas1), (roede0, roede1) = g["paneel_m"], g["glas_m"], g["roede_m"]
    boven0, boven1 = g["bovenlicht_m"]
    kroon, (tand0, tand1), (groef, bodem) = g["kroon_m"], g["tand_m"], g["fries_m"]
    voet, voorkant, dak = kroon[0][1], kroon[-1][0], g["dak_m"]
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

        def blok(self, mat, i, t0, t1, h0, h1, d0, d1, rug=True, schuin=0):
            a, v = ([self.p(i, t1-c, h0, d), self.p(i, t0+c, h0, d), self.p(i, t0+c, h1, d), self.p(i, t1-c, h1, d)]
                    for d, c in ((d0, 0), (d1, schuin)))
            B.hex(mat, a, v, rug)

        def profiel(self, mat, punten):
            for (d0, h0), (d1, h1) in zip(punten, punten[1:]):
                for i, l in enumerate(self.l):
                    B.vlak(mat, [self.p(i, l, h0, d0), self.p(i, 0, h0, d0), self.p(i, 0, h1, d1), self.p(i, l, h1, d1)])

        def hoek(self, k, half, d0, d, h):
            """Hoekstijl om punt k, met de twee kanten evenwijdig aan de vakken."""
            i, j = k-1, k
            li = self.l[i]
            rond = [self.p(i, li-half, 0, d), self.p(i, li, 0, d), self.p(j, half, 0, d),
                    self.p(j, half, 0, d0), self.p(i, li, 0, d0), self.p(i, li-half, 0, d0)]
            for m, n in zip(rond, rond[1:]+rond[:1]):
                B.vlak("eiken", [n, m, (m[0], m[1], vloer+h), (n[0], n[1], vloer+h)])

    def kolonnet(lijn, i, t, h0, h1, kop=True):
        """Gedraaid zuiltje voor de stijl. Met kop: hals, vaasje en ring; daaronder een schacht met een voet.

        De hals begint onder de kop, die uit de plank erboven is gesneden (zie schulp).
        """
        x, yy, _ = lijn.p(i, t, 0, g["kolonnet_d_m"])
        a = atan2(lijn.n[i].y, lijn.n[i].x)
        r = g["schacht_m"]
        boven = g["kolonnet_kop_m"] if kop else g["kolonnet_kort_m"]
        delen = [(h0+m, r+u) for m, u in g["kolonnet_voet_m"]]+[(h1-m, r+u) for m, u in reversed(boven)]
        for (ha, ra), (hb, rb) in zip(delen, delen[1:]):
            B.ring("lijst", x, yy, ra, vloer+ha, rb, vloer+hb, 5, a-1.6, a+1.6)

    def schulp(lijn, i, t0, t1, ramen, assen, laag, hoog):
        """Plank voor het rechte glas langs, met de koppen van de zuiltjes uit hetzelfde hout (F65731).

        Boven elk licht twee schouders en een boogje; de rand daarvan loopt zonder naad door langs de hals.
        """
        half, pijl, schouder = g["schulp_m"]
        d0, d1 = .008, g["plank_d_m"]
        rand = [(t0, laag)]
        for a, e in ramen:
            m = (a+e)/2
            links = [(a+(m-half-a)*k/3, laag+schouder*sin(pi*k/3)) for k in range(4)]
            rand += links+[(m-half*cos(pi*k/5), laag+pijl*sin(pi*k/5)) for k in range(1, 5)]
            rand += [(2*m-q, h) for q, h in reversed(links)]
        rand.append((t1, laag))
        r, schacht = g["contour_m"], g["schacht_m"]
        # Doorsneden van de kop: boven plat in het vlak van de plank, onderaan de ronde hals van het zuiltje.
        lang, hart, kop = g["kop_m"][-1][0], g["kolonnet_d_m"], []
        for m, u in g["kop_m"]:
            w, rond = schacht+u, (1-cos(pi*m/lang))/2
            plat = [(-w, .028), (-w, d1-r), (r-w, d1), (w-r, d1), (w, d1-r), (w, .028)]
            cirkel = [(w*sin(h), hart+w*cos(h)) for h in (-1.6+.64*k for k in range(6))]
            kop.append((laag-m, [(q+(c-q)*rond, d+(e-d)*rond) for (q, d), (c, e) in zip(plat, cirkel)]))
        for t in assen:
            w = kop[0][1][-1][0]
            links = [q for q in rand if q[0] < t-w-1e-4]
            rechts = [q for q in rand if q[0] > t+w+1e-4]
            rand = links+[(t-w, laag), (t+w, laag)]+rechts
            B.vlak("lijst", [lijn.p(i, t+w-r, laag, d1), lijn.p(i, t-w+r, laag, d1), lijn.p(i, t-w, laag+r, d1), lijn.p(i, t+w, laag+r, d1)])
            for z in (-1, 1):                   # hoekje waar de twee schuine randjes elkaar raken
                B.vlak("lijst", [lijn.p(i, t+z*w, laag, d1-r), lijn.p(i, t+z*w, laag+r, d1), lijn.p(i, t+z*(w-r), laag, d1)][::-z])
            for (h0, boven), (h1, onder_) in zip(kop, kop[1:]):
                for k in range(5):
                    (a0, da), (b0, db), (a1, dc), (b1, dd) = boven[k], boven[k+1], onder_[k], onder_[k+1]
                    B.vlak("lijst", [lijn.p(i, t+b1, h1, dd), lijn.p(i, t+a1, h1, dc), lijn.p(i, t+a0, h0, da), lijn.p(i, t+b0, h0, db)])
        # Van achter naar voren: onderkant, een schuin randje dat de contour volgt, en het vlak zelf.
        for (q0, h0), (q1, h1) in zip(rand, rand[1:]):
            if any(abs((q0+q1)/2-t) < 1e-6 for t in assen):
                B.vlak("lijst", [lijn.p(i, q1, h1+r, d1), lijn.p(i, q0, h0+r, d1), lijn.p(i, q0, hoog, d1), lijn.p(i, q1, hoog, d1)])
                continue
            for (da, a), (db, b) in (((d0, 0), (d1-r, 0)), ((d1-r, 0), (d1, r))):
                B.vlak("lijst", [lijn.p(i, q1, h1+a, da), lijn.p(i, q0, h0+a, da), lijn.p(i, q0, h0+b, db), lijn.p(i, q1, h1+b, db)])
            B.vlak("lijst", [lijn.p(i, q1, h1+r, d1), lijn.p(i, q0, h0+r, d1), lijn.p(i, q0, hoog, d1), lijn.p(i, q1, hoog, d1)])

    def vak(lijn, i, t0, t1, n=2, hart=None, breedte=licht, sier=True):
        """Vak met n lichten: panelen, glas met een roede, regel met lijst en bovenlichten."""
        hart = (t0+t1)/2 if hart is None else hart
        eerste = hart-(n*breedte+(n-1)*tussen)/2
        ramen = [(eerste+k*(breedte+tussen), eerste+k*(breedte+tussen)+breedte) for k in range(n)]
        randen = [t0]+[t for r in ramen for t in r]+[t1]
        kop = g["schulp_m"][1]+.006 if sier else 0
        for k, (a, e) in enumerate(zip(randen[::2], randen[1::2])):
            schuin = g["afschuining_m"] if sier and 0 < k < n else 0
            for h0, h1 in ((0, glas1+kop), (boven0, boven1+kop)):
                lijn.blok("eiken", i, a, e, h0, h1, -.036, .030-schuin)
                if schuin:
                    lijn.blok("eiken", i, a, e, h0, h1, .030-schuin, .030, False, schuin)
        for a, e in ramen:
            lijn.blok("eiken", i, a, e, onder[0], onder[1], -.012, .008)
            lijn.blok("lijst", i, a+.05, e-.05, onder[0]+.05, onder[1]-.05, .006, .020, False)
            lijn.blok("eiken", i, a, e, 0, onder[0], -.033, .027)
            lijn.blok("eiken", i, a, e, onder[1], glas0, -.033, .027)
            lijn.blok("lijst", i, a, e, roede0, roede1, -.022, .022)
            for h0, h1 in ((glas0, glas1), (boven0, boven1)):
                lijn.blok("portaalglas", i, a-.006, e+.006, h0-.004, h1+.004, -.003, .001)   # randen in de sponning
                if sier:
                    lijn.blok("eiken", i, a, e, h1, h1+kop, -.036, .008)
        lijn.blok("eiken", i, t0, t1, glas1+kop, boven0, -.039, .033)
        lijn.blok("eiken", i, t0, t1, boven1+kop, voet+.01, -.039, .033)
        if sier:
            onderkant, neus0, neus1 = g["regellijst_m"]
            plank = g["plank_d_m"]
            assen = [ramen[0][0]-tussen/2]+[r[1]+tussen/2 for r in ramen]
            schulp(lijn, i, t0, t1, ramen, assen, glas1, onderkant)
            schulp(lijn, i, t0, t1, ramen, assen, boven1, voet+.004)
            lijn.blok("eiken", i, t0, t1, onderkant, onderkant+.012, .030, plank+.006)
            # Dorpels waar de zuiltjes op staan.
            lijn.blok("lijst", i, t0, t1, neus0, neus1-.004, .030, plank+.030)
            lijn.blok("lijst", i, t0, t1, neus1, boven0, .030, plank+.022)
            lijn.blok("lijst", i, t0, t1, onder[1], glas0, .025, plank+.014)
            for t in assen:
                kolonnet(lijn, i, t, glas0, roede0, False)
                kolonnet(lijn, i, t, roede1, glas1)
                kolonnet(lijn, i, t, boven0, boven1)
                x, yy, _ = lijn.p(i, t, 0, g["kolonnet_d_m"])
                B.ring("lijst", x, yy, .036, vloer+roede0, .036, vloer+roede1, 8)

    front = Lijn([(-breed, y), (-zij, y), (-b, neus), (b, neus), (zij, y), (breed, y)])
    half, dikte = (m/2 for m in g["stijl_m"])
    rug, voor = g["stijl_voor_m"]-2*dikte, g["stijl_voor_m"]
    for k in range(1, 5):
        front.hoek(k, half, rug, voor, voet+.01)
    # Zijvakken: vast vak, dubbele deur, vast vak. x is de afstand tot de middenas.
    s1, s2 = g["zijstijlen_m"]
    deur, einde = (s1+s2)/2, g["zijeinde_m"]
    for i, om in ((0, lambda x: breed-x), (4, lambda x: x-zij)):
        def zijvak(x0, x1, hart):
            vak(front, i, *sorted((om(x0), om(x1))), hart=om(hart))
        for x in (s1, s2):
            front.blok("eiken", i, *sorted((om(x-half), om(x+half))), 0, voet+.01, rug, voor)
        front.blok("eiken", i, *sorted((om(einde-.03), om(breed))), 0, voet+.01, rug, voor)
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

    # Kroon: lijsten, hangende tandjes en een fries. Daarboven dunne kantelen; onder elke opening een schuin vlak.
    front.profiel("lijst", [(.02, voet)]+kroon)
    achter = voorkant-g["friesplank_m"]
    for i, l in enumerate(front.l):
        n = max(1, round(l/steek))
        for k in range(n+1):
            t0, t1 = max(0, (k-1)*l/n+(l/n+gleuf)/2), min(l, k*l/n+(l/n-gleuf)/2)
            front.blok("lijst", i, t0, t1, bodem, groef, achter, voorkant)
            front.blok("lijst", i, t0, t1, groef, groef+.006, achter, voorkant-.005, False)
            front.blok("lijst", i, t0, t1, groef+.006, top, voorkant-diep, voorkant)
            if k < n:                           # de opening rechts van deze kanteel
                e = t1+gleuf
                B.vlak("lijst", [front.p(i, e, bodem, voorkant), front.p(i, t1, bodem, voorkant),
                                 front.p(i, t1, groef+.012, achter), front.p(i, e, groef+.012, achter)])
                front.blok("lijst", i, t1, e, bodem-.05, groef+.012, achter-.012, achter)
        for k in range(2*n):                    # twee tandjes op een kanteel
            t = (k+.5)*l/(2*n)
            front.blok("lijst", i, t-.020, t+.020, tand0, tand1, .085, g["tand_d_m"])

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
    lijn = [(x-midden, yy) for x, yy, _ in [front.p(0, 0, 0, .051)]+[front.p(i, front.l[i], 0, .051) for i in range(5)]]
    for (x0, y0), (x1, y1) in zip(lijn, lijn[1:]):
        plafond = [(midden+x0, p.v), (midden+x1, p.v), (midden+x1, y1), (midden+x0, y0)]
        B.vlak("eiken", [(*q, vloer+voet+.004) for q in reversed(plafond)])
    (_, (x1, y1), (x2, y2)), naad = lijn[:3], .004
    for a, e in ((p.v, y1), (y1, y2)):
        n = max(1, round((e-a)/g["dakplank_m"]))
        for k in range(n):
            q0, q1 = a+(e-a)*k/n+naad, a+(e-a)*(k+1)/n-naad
            r0, r1 = (breed if q < y1 else -x1+(x1-x2)*(q-y1)/(y2-y1) for q in (q0, q1))
            B.vlak("eiken", [(midden-r0, q0, vloer+dak), (midden+r0, q0, vloer+dak),
                             (midden+r1, q1, vloer+dak), (midden-r1, q1, vloer+dak)])


def loketten(B, p):
    """Het plaatskaartenbureau (B1.7) staat per onderdeel in de map plaatskaartenbureau/."""
    from . import plaatskaartenbureau
    plaatskaartenbureau.bouw(B, p)
