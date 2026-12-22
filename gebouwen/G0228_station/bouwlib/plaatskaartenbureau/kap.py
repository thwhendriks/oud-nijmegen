"""B1.7.2 Kap: een gebogen, geribde band langs voor- en zijkanten met een vlak plankendek erin.

Plattegrond HUA 959-3211, doorsnede F65730 en F65731. De band heeft overal dezelfde doorsnede: planken op
een cirkelboog, met onderaan een glad hol deel dat uitloopt op de kroonlijst. Hij loopt van de perronwand
langs respond en zijschot, met een waaier om de hoek, over het front en aan de andere kant terug.
"""
from math import asin, cos, radians, sin, sqrt
from mathutils import Vector


class Kap:
    """Maten van de kap. w = horizontale afstand tot de lijn waar de boog zijn top heeft."""
    def __init__(self, h):
        g = h.g
        self.h, self.r = h, g["kap_straal_m"]
        self.mz = h.z+g["kap_middelpunt_m"]
        self.y = h.y+g["kap_diep_m"]                # top van de boog langs het front
        self.x = g["kap_zij_m"]                     # en langs de zijkanten
        self.half = g["kap_hoek_m"]                 # hier begint de waaier om de hoek
        self.sprong = self.y+.04                    # hier springt de kap naast de zuil naar buiten (F65730)
        self.eind = h.achter                        # achter de respond langs (F65731)
        self.voet = asin((h.z+g["kap_ribvoet_m"]-self.mz)/self.r)
        self.plank = g["kap_plank_m"]/self.r
        self.kroon = h.z+g["kap_kroon_m"]           # bovenkant van de plank waar de kuif op staat

    def boog(self, t, dr=0):
        return (self.r+dr)*cos(t), self.mz+(self.r+dr)*sin(t)

    def front(self, x):
        return Doorsnede(self, x, self.y, 0, -1)

    def hoek(self, s, graden):
        a = radians(graden)
        return Doorsnede(self, s*self.half, self.y, s*sin(a), -cos(a))

    def rand(self, s, y):
        """Het korte rechte stuk tussen de waaier en de sprong."""
        return Doorsnede(self, s*self.half, y, s, 0)

    def zij(self, s, y):
        return Doorsnede(self, s*self.x, y, s, 0)


class Doorsnede:
    """Verticaal vlak haaks op de kap. p(w, z, a): w naar buiten, a opzij langs de kap."""
    def __init__(self, k, x, y, ex, ey):
        self.o, self.e, self.t = Vector((x, y, 0)), Vector((ex, ey, 0)), Vector((-ey, ex, 0))
        st, uit = k.h.st, k.h.g["kap_lijst_m"]
        if abs(ex) == 1 and abs(x) == k.x:          # zijschot op de zuilas
            self.lijst = k.h.assen[1]+uit-k.x
        elif not ex:
            self.lijst = y-k.h.y+uit
        else:
            m = Vector((st.half if x > 0 else -st.half, k.h.y+st.r, 0))-self.o
            q = m.dot(self.e)
            self.lijst = q+sqrt((st.r+uit)**2-m.length_squared+q*q)

    def p(self, w, z, a=0):
        return self.o+self.e*w+self.t*a+Vector((0, 0, z))


class Buiging(list):
    """Stuk van een gebogen vlak: slijt langs de lange kanten, niet op elke knik."""
    slijt = ((0, -1), (0, -1), (0, 1), (0, 1))


def buig(B, mat, pts):
    B.v.append((mat, Buiging(Vector(q) for q in pts)))


def strook(B, mat, reeks, profiel):
    """Vlakken tussen opeenvolgende doorsneden. profiel(d) geeft punten (w, z) van buiten naar binnen."""
    for d, e in zip(reeks, reeks[1:]):
        for (a, b), (q, r) in zip(zip(profiel(d), profiel(d)[1:]), zip(profiel(e), profiel(e)[1:])):
            buig(B, mat, [d.p(*a), e.p(*q), e.p(*r), d.p(*b)])


def ribben(h):
    """De plaats van de ribben op het front: drie per loketvak. De kuif staat op dezelfde punten."""
    n = 3*(h.n-2)
    return [h.g["kap_hoek_m"]*(2*k/n-1) for k in range(n+1)]


def zijribben(k):
    begin, stap = k.h.g["kap_zijrib_m"], k.h.g["kap_zijrib_stap_m"]
    return [begin+stap*j for j in range(int((k.eind-.05-begin)/stap)+1)]


def kroonlijn(h):
    """Waar de kuif op staat: y langs het front, x langs de zijkanten, hoogte en het einde achteraan."""
    k = Kap(h)
    return k.y+.070, k.x+.02, k.kroon, k.eind


def bouw(B, h):
    k = Kap(h)
    n = 6 if B.detail == 1 else 15
    delen = [[k.zij(-1, k.eind), k.zij(-1, k.sprong)],
             [k.rand(-1, k.sprong)]+[k.hoek(-1, 90-90*j/n) for j in range(n+1)],
             [k.front(-k.half), k.front(k.half)],
             [k.hoek(1, 90*j/n) for j in range(n+1)]+[k.rand(1, k.sprong)],
             [k.zij(1, k.sprong), k.zij(1, k.eind)]]
    schil(B, k, delen)
    for d in ([k.front(x) for x in ribben(h)]
              + [k.zij(s, y) for s in (-1, 1) for y in zijribben(k)]):
        rib(B, k, d, radians(89.6))
    for s in (-1, 1):
        for d in (k.hoek(s, 30), k.hoek(s, 60), k.rand(s, k.sprong-.035)):
            rib(B, k, d, radians(87.5))
        rib(B, k, k.zij(s, k.sprong+.04), radians(89.6))
        einden(B, k, s)
    kroonplank(B, k)
    dek(B, k)


def hol(k, d):
    """Het gladde holle deel tussen kroonlijst en ribvoet, van buiten naar binnen."""
    n = 4 if k.fijn else 3
    w0, z0 = k.boog(k.voet)
    z1 = k.h.lijst+.022
    return [(d.lijst, k.h.lijst), (d.lijst, z1)]+[
        (d.lijst-(d.lijst-w0)*cos(radians(90-90*j/n)), z0-(z0-z1)*sin(radians(90-90*j/n))) for j in range(1, n+1)]


def naden(k):
    """De hoeken op de boog waar de planken aan elkaar sluiten, van de ribvoet tot de top."""
    n = int((radians(88)-k.voet)/k.plank)+1
    return [k.voet+k.plank*j for j in range(n)]+[radians(90)]


def schil(B, k, delen):
    k.fijn = B.detail != 1
    naad, grenzen = .003/k.r, naden(k)
    w0, z0 = k.boog(k.voet)
    for reeks in delen:
        strook(B, "kap", reeks, lambda d: hol(k, d))
        strook(B, "lijst", reeks, lambda d: [(w0, z0-.013), (w0+.013, z0-.011), (w0+.013, z0+.002), (w0-.006, z0+.006)])
        for a, b in zip(grenzen, grenzen[1:]):
            strook(B, "kap", reeks, lambda d: [k.boog(a+naad), k.boog(b-(naad if b < radians(90) else 0))])
        # De naad: een donkere strook net achter de planken.
        for a in grenzen[1:-1]:
            strook(B, "inkt", reeks, lambda d: [k.boog(a-5*naad, -.007), k.boog(a+5*naad, -.007)])


def rib(B, k, d, top):
    """Lat over de planken met twee bolle randen en een groef ertussen (F65730)."""
    if B.detail == 1:
        vorm, n = [(-.034, -.002), (-.027, .029), (.027, .029), (.034, -.002)], 6
    else:
        vorm, n = [(-.035, -.002), (-.035, .016), (-.027, .03), (-.012, .03), (0, .014),
                   (.012, .03), (.027, .03), (.035, .016), (.035, -.002)], 18
    vorig = None
    for j in range(n+1):
        t = k.voet+(top-k.voet)*j/n
        rand = [d.p(*k.boog(t, dr), a) for a, dr in vorm]
        if vorig is None:
            B.vlak("kap", rand)
        else:
            for i in range(len(vorm)-1):
                buig(B, "kap", [vorig[i+1], rand[i+1], rand[i], vorig[i]])
        vorig = rand


def einden(B, k, s):
    """Naast de zuil springt de kap naar buiten, van de waaier naar het zijschot."""
    d, e = k.rand(s, k.sprong), k.zij(s, k.sprong)
    ts = naden(k)
    for a, b in zip(ts, ts[1:]):
        vlak = [d.p(*k.boog(a)), e.p(*k.boog(a)), e.p(*k.boog(b)), d.p(*k.boog(b))]
        buig(B, "kap", vlak[::s])
    for (a, b), (q, r) in zip(zip(hol(k, d), hol(k, d)[1:]), zip(hol(k, e), hol(k, e)[1:])):
        buig(B, "kap", [d.p(*a), e.p(*q), e.p(*r), d.p(*b)][::s])


def kroonplank(B, k):
    """Opstaande plank van 7 cm op de binnenrand, haaks op de hoeken (959-3211), met een bovenlijst voor de kuif."""
    x, y, laag = k.x-.023, k.y-.01, k.mz+k.r-.09
    for over, z0, z1 in ((0, laag, k.kroon-.02), (.014, k.kroon-.022, k.kroon), (.009, k.mz+k.r+.002, k.mz+k.r+.016)):
        B.doos("eiken", -x-.072-over, y-over, z0, x+.072+over, y+.100+over, z1)
        for s in (-1, 1):
            a, b = sorted((s*(x-over), s*(x+.072+over)))
            B.doos("eiken", a, y+.100+over, z0, b, k.eind, z1)


def dek(B, k):
    """Vlak plankendek binnen de kroonplank, met de lichtkappen van 959-3211 (rechts gespiegeld)."""
    g = k.h.g
    z, stap, begin = k.mz+k.r-.07, g["kap_dekplank_m"], k.y+.04
    ly0, ly1 = begin+.08, begin+8*stap
    kappen = sorted([(s*a, s*b)[::s] for a, b in g["kap_lichtkappen_m"] for s in (-1, 1)])
    j = 0
    while begin+j*stap < k.h.achter:
        y0, y1 = begin+j*stap, min(begin+(j+1)*stap, k.h.achter)
        if y0 < ly1-.01:
            randen = [-k.x]+[u for kap in kappen for u in kap]+[k.x]
            stukken = list(zip(randen[::2], randen[1::2]))
        else:
            stukken = [(-k.x, k.x)]
        for a, b in stukken:
            B.vlak("kap", [(a, y0+.003, z), (b, y0+.003, z), (b, y1-.003, z), (a, y1-.003, z)])
            B.vlak("inkt", [(a, y1-.003, z), (b, y1-.003, z), (b, y1+.003, z), (a, y1+.003, z)])
        j += 1
    for a, b in kappen:
        B.vlak("kap", [(a, begin, z), (b, begin, z), (b, ly0, z), (a, ly0, z)])
        n = round((b-a)/.39)
        for x in [a+.02]+[a+(b-a)*i/n for i in range(1, n)]+[b-.02]:
            half = .02 if x in (a+.02, b-.02) else .037
            B.doos("lijst", x-half, ly0, z-.02, x+half, ly1, z+.045)
        for y in (ly0, ly1-.04):
            B.doos("lijst", a, y, z-.02, b, y+.04, z+.05)
        B.vlak("portaalglas", [(a, ly0, z+.02), (b, ly0, z+.02), (b, ly1, z+.02), (a, ly1, z+.02)])
