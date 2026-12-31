"""Gaanderijen op de lange wanden en de open vakken boven de lijst van de zuilen (B1.3).

Alle maten staan in [gaanderij] van interieur.toml. Plaatsen zijn modelassen, hoogten zijn boven de vloer.
"""
from math import acos, asin, cos, degrees, pi, radians, sin
import bpy
from mathutils import Matrix, Vector
from numpy import interp
from . import geo
from .geo import Stelsel
from .interieur_bogen import bundelvoor, draai
from .beelden import gaanderijkapiteel
from .interieur_detail import afdruk, buis, knop
from .interieur_gewelf import beuken, hoekbundel, kaplijn
from .interieur_voorbogen import bloklijst, gewelfje, muurconsole, naar, schot, voluutconsole, voorboog


def prisma(B, mat, omtrek, z0, z1, dicht=False):
    """Rechtopstaand blok; omtrek (x, y) linksom van boven gezien."""
    for a, b in zip(omtrek, omtrek[1:]+omtrek[:1]):
        B.vlak(mat, [(*a, z0), (*b, z0), (*b, z1), (*a, z1)])
    if dicht:
        B.vlak(mat, [(*q, z1) for q in omtrek])
        B.vlak(mat, [(*q, z0) for q in omtrek[::-1]])


def velden(B, st, mat, lijn, boven, t, rug=True, voor=True):
    """Voor- en achterkant van de muur tussen een lijn (van links naar rechts) en de hoogte erboven."""
    for (u, a), (v, b) in zip(lijn, lijn[1:]):
        p, q = boven(u), boven(v)
        if v-u < .0001 or (p-a < .0001 and q-b < .0001):
            continue
        if voor:
            B.vlak(mat, [st.p(u, a, t), st.p(v, b, t), st.p(v, q, t), st.p(u, p, t)])
        if rug:
            B.vlak(mat, [st.p(u, p, -t), st.p(v, q, -t), st.p(v, b, -t), st.p(u, a, -t)])


def dagkant(B, st, mat, lijn, d0, d1):
    """Onderkant van een boog of zijkant van een opening, langs een lijn van links over de boog naar rechts."""
    for p, q in zip(lijn, lijn[1:]):
        B.vlak(mat, [st.p(*p, d1), st.p(*p, d0), st.p(*q, d0), st.p(*q, d1)])


def boogdeel(hart, z, r, van, tot, n):
    """Punten op een cirkel, graden vanaf de kruin (negatief is links)."""
    return [(hart+r*sin(radians(van+(tot-van)*i/n)), z+r*cos(radians(van+(tot-van)*i/n))) for i in range(n+1)]


# ---------------------------------------------------------------- de gaanderijen

def rand(B, st, u0, u1, z, diep, g, zuiltjes, pijlers):
    """Vloer met een geprofileerde rand en een tandlijst, die om de blokken onder zuiltjes en pijlers heen loopt.

    d = 0 is de voorkant van de rand, de vloer loopt tot diep erachter. pijlers = (u0, u1) van de gemetselde pijlers.
    """
    top, onder = (z+h for h in g["rand_m"])
    trap, uit = g["blok_m"], g["blok_uit_m"]
    prof = [(-.05, onder), (-.05, onder+.018), (-.03, onder+.03), (-.03, top-.045), (0, top-.035), (0, top)]
    B.vlak("steen", [st.p(u0, onder, -.05), st.p(u1, onder, -.05), st.p(u1, onder, -diep), st.p(u0, onder, -diep)])
    if st.n.y > 0 and g.get("pleinvoegen", True):
        from . import gaanderijvloer
        naam = "midden" if st.o.y < 0 else "plein"
        gaanderijvloer.vloer(B, st, u0, u1, top, diep, abs(st.o.y-g[naam]["hart_m"]), 4)
    elif st.n.y < 0 and g.get("perronvoegen", True):
        from . import gaanderijvloer
        gaanderijvloer.vloer(B, st, u0, u1, top, diep, abs(st.o.y-g["perron"]["hart_m"]), 6, steek=.200)
    else:
        B.vlak("steen", [st.p(u0, top, 0), st.p(u1, top, 0), st.p(u1, top, -diep), st.p(u0, top, -diep)])
    # Waar een blok onder zit, springt de rand naar voren: het verst onder een pijler.
    blokken = [(u-.20, u+.20, uit[0]) for u in zuiltjes]+[(a, b, uit[1]) for a, b in pijlers]
    grenzen = sorted({u0, u1, *(min(max(q, u0), u1) for blok in blokken for q in blok[:2])})
    delen = []
    for l, r in zip(grenzen, grenzen[1:]):
        e = max([0]+[w for a, b, w in blokken if a < (l+r)/2 < b])
        if delen and delen[-1][2] == e:
            delen[-1][1] = r
        elif r-l > .001:
            delen.append([l, r, e])
    stap, breed = g["tand_m"]
    if B.detail == 1:
        stap, breed = stap*4, breed*4
    for (_, u, e), (_, _, f) in zip(delen, delen[1:]):
        s, laag, hoog = -1 if f > e else 1, min(e, f), max(e, f)
        for (a, h), (b, k) in zip(prof, prof[1:]):
            B.vlak("steen", [st.p(u, h, a+hoog), st.p(u, h, a+laag), st.p(u, k, b+laag), st.p(u, k, b+hoog)][::s])
    for l, r, e in delen:
        for (a, h), (b, k) in zip(prof, prof[1:]):
            B.vlak("steen", [st.p(l, h, a+e), st.p(r, h, a+e), st.p(r, k, b+e), st.p(l, k, b+e)])
        if e:
            B.vlak("steen", [st.p(l, top, e), st.p(r, top, e), st.p(r, top, 0), st.p(l, top, 0)])
            B.vlak("steen", [st.p(l, onder, -.05), st.p(r, onder, -.05), st.p(r, onder, e-.05), st.p(l, onder, e-.05)][::-1])
        n = int((r-l)/stap)
        for j in range(n):
            a = l+(r-l)*(j+.5)/n-breed/2
            b, h0, h1 = a+breed, onder+.034, top-.047
            B.vlak("snijwerk", [st.p(a, h0, e-.006), st.p(b, h0, e-.006), st.p(b, h1, e-.006), st.p(a, h1, e-.006)])
            B.vlak("snijwerk", [st.p(a, h0, e-.03), st.p(b, h0, e-.03), st.p(b, h0, e-.006), st.p(a, h0, e-.006)])
            for u, s in ((a, -1), (b, 1)) if B.detail > 1 else ():
                B.vlak("snijwerk", [st.p(u, h0, e-.006), st.p(u, h0, e-.03), st.p(u, h1, e-.03), st.p(u, h1, e-.006)][::s])
    # Treden onder de blokken: twee onder een zuiltje, drie onder een pijler.
    treden = [(u-.17, u+.17, 2, uit[0]) for u in zuiltjes]+[(a+.02, b-.02, 3, uit[1]) for a, b in pijlers]
    for a, b, n, e in treden:
        for i in range(n):
            boven = onder+.002-trap*i if n == 2 else onder+.002-trap*1.5*i
            laag = onder-trap*(i+1) if n == 2 else onder-trap*1.5*(i+1)
            B.sdoos(st, "steen", a+.03*i, b-.03*i, laag, boven, -.20, e-.04-(e-.02)/n*i, rug=True)


def zuilvoet(B, mat, x, y, z, maten, voet, top, onder=0):
    """Vierkant blok, achtkant, dubbele ring en gladde schacht tot top (F65731, F65729 en F65730).

    Het blok heeft een groef en een schuine bovenrand. Op elke hoek loopt een spits met een knopje tegen de schuine kant van het achtkant op.
    """
    r, b, q, a = (w/2 for w in maten)                       # schacht, blok, ring, achtkant
    blok, spits, ring, begin = voet
    lagen = [(onder, blok, b)] if B.detail == 1 else [(onder, blok-.024, b), (blok-.024, blok-.008, b-.010), (blok-.008, blok, b)]
    for h0, h1, w in lagen:
        B.doos(mat, x-w, y-w, z+h0, x+w, y+w, z+h1)
    if B.detail == 1:
        prof = [(blok, a), (ring-.035, a), (ring-.02, q), (ring+.02, q), (begin, r), (top, r)]
        return draai(B, x, y, z, [(h, w, mat) for h, w in prof], 9)
    c, dik, dun = a*.44, q*.165, q*.09                      # hoek van het achtkant; halve dikte van de twee ringen
    hals, schuin = ring-dik-2*dun, blok+.04
    for i in range(4):
        w = i*pi/2
        plek = lambda u, v, h: (x+u*cos(w)-v*sin(w), y+u*sin(w)+v*cos(w), z+h)
        hoek, links, rechts, punt = plek(b, b, blok), plek(a, c, schuin), plek(c, a, schuin), plek((a+c)/2, (a+c)/2, spits)
        boven = [plek(a, -c, hals), plek(a, c, hals), plek(c, a, hals)]
        B.vlak(mat, [plek(b, -b, blok), hoek, links, plek(a, -c, schuin)])
        B.vlak(mat, [plek(a, -c, schuin), links, boven[1], boven[0]])
        for drie in ((hoek, punt, links), (hoek, rechts, punt), (links, punt, boven[1]), (punt, boven[2], boven[1]), (punt, rechts, boven[2])):
            B.vlak(mat, drie)
        if B.rijk:
            knop(B, *plek((a+c)/2+.004, (a+c)/2+.004, spits+.008), .014, n=8)
    n = 6 if B.rijk else 3
    binnen = lambda t, h, k, van, tot: [(h+t*sin(v), q-dik*(1-k)-t*(1-cos(v))) for v in (van+(tot-van)*i/n for i in range(n+1))]
    prof = [(hals, a*.9), *binnen(dun, hals+dun, .35, -pi/2, pi/3), *binnen(dik, ring, 1, -pi/3, pi/2),
            (ring+dik+.006, r+.012), (begin, r), (top, r)]
    draai(B, x, y, z, [(h, w, mat) for h, w in prof], 28 if B.rijk else 18)


def zuiltje(B, x, y, z, dek, maten, voet, kapiteel):
    """Zuiltje op de rand van de gaanderij. Het kapiteel is een afdruk, zie afdrukken()."""
    zuilvoet(B, "steen", x, y, z, maten, voet, dek-kapiteel+.02-z)


def punt(half, m, g):
    """Punt van de schouder in de volledige uitvoering: afstand tot het hart van de boog, en onder- en bovenkant boven de vloer.

    De voet van de boog steekt er met een kwartrond overheen (F65733, F33161).
    """
    hoog, hart = m["boog_m"][2:4]
    onder, boven, over = g["punt_m"]
    r = half-m["schouder_m"]
    return (r*r-(hart-hoog-boven-over)**2)**.5+over, hoog+onder, hoog+boven


def schuin(B, st, lijn, plek, midden, t, vol=True):
    """Dagkant met aan voor- en achterkant een schuine rand, langs een lijn van (rand van de dagkant, rand op het muurvlak, hoe diep die van
    de dagkant terugligt). midden = een punt in de opening; zonder vol alleen de schuine randen."""
    for (a, c, q), (b, d, w) in zip(lijn, lijn[1:]):
        zelfde = a == b                                     # in een hoek blijft de rand van de dagkant op zijn plek
        a, b, c, d = plek(*a), plek(*b), plek(*c), plek(*d)
        hart = st.p(midden, (a[1]+b[1])/2-.3, 0)-st.p((a[0]+b[0])/2, (a[1]+b[1])/2, 0)
        if vol and not zelfde:
            naar(B, "steen", [st.p(*a, q-t), st.p(*a, t-q), st.p(*b, t-w), st.p(*b, w-t)], hart)
        for v in (-1, 1) if q or w else ():                 # waar hij inzet is het een driehoek
            naar(B, "steen", [st.p(*a, v*(t-q)), *([] if zelfde else [st.p(*b, v*(t-w))]), st.p(*d, v*t), *([st.p(*c, v*t)] if q else [])], hart+st.n*v)


def puntstroken(B, st, plek, half, h0, h1, sleuf, r, kant):
    """Rechte kop van de schouder: drie stroken met twee staande sleuven ertussen, die net boven de onderrand ophouden (F65733)."""
    s1, s2, diep = sleuf
    laag = h0+.012
    q = lambda d, h, terug=0: st.p(*plek(-r-terug, h), d)
    naar(B, "steen", [q(-half, h0), q(half, h0), *(q(d, laag) for d in (half, s2, s1, -s1, -s2, -half))], kant)
    for a, b in ((-half, -s2), (-s1, s1), (s2, half)):
        naar(B, "steen", [q(a, laag), q(b, laag), q(b, h1), q(a, h1)], kant)
    for w in (-1, 1):
        a, b = w*s1, w*s2
        naar(B, "steen", [q(a, laag, diep), q(b, laag, diep), q(b, h1, diep), q(a, h1, diep)], kant)
        for d, uit in ((a, w), (b, -w)):
            naar(B, "steen", [q(d, laag), q(d, laag, diep), q(d, h1, diep), q(d, h1)], st.n*uit)
        for h, op in ((laag, 1), (h1, -1)):
            naar(B, "steen", [q(a, h), q(b, h), q(b, h, diep), q(a, h, diep)], Vector((0, 0, op)))


def vak(B, st, z, u0, u1, m, boven, g, fijn):
    """Muur tussen twee zuiltjes: aan elke kant een schouder tot een roos en daarop een ronde boog.

    Waar het muurblok op de dekplaat overgaat in de schouder beginnen aan voor- en achterkant schuine randen, die met de boog meelopen (F65733).
    In de volledige uitvoering eindigt de schouder in een rechte punt met sleuven; de roos daarop is een afdruk, zie afdrukken().
    """
    dek, laag, hoog, hart_h, zone = (z+h for h in m["boog_m"])
    band, uit = g["ring_m"]
    t, kant = g["muur_m"]/2, g["blok_half_m"]
    hart, half = (u0+u1)/2, (u1-u0)/2
    r = half-m["schouder_m"]
    k, n = (10, 36) if fijn else (3, 10)
    rijk = fijn and B.rijk
    e, diep, begin, vol = g["schuin_m"] if fijn else (0, 0, 0, 0)      # schuine rand: langs de muur, in de diepte, en van waar tot waar hij inzet
    kop, eind_h, voet = r, hoog, hoog+.09                              # waar het kwartboogje eindigt en waar de grote boog begint
    if rijk:
        over = g["punt_m"][2]
        kop, eind_h, top = punt(half, m, g)
        eind_h, top = z+eind_h, z+top
        voet = top+over
    wijd, op, begin, vol = half-kant-kop, eind_h-laag, laag+begin, laag+vol
    vast = lambda h: (lambda u: h)
    # Onder het hart loopt de cirkel door tot op de roos: de boog knijpt daar iets in (F33161, F65733).
    krap = 90+degrees(asin((hart_h-voet)/r)) if fijn else 90
    for s in (-1, 1):
        plek = lambda u, h: (hart-s*u, h)                    # u = -half bij het zuiltje, 0 in het hart van het vak
        # Per punt: de rand van de dagkant, de rand op het muurvlak en hoe diep die van de dagkant terugligt.
        schouder = [((-half+kant, h), (-half+kant, h), 0) for h in ((dek, begin) if fijn else (dek,))]
        rond = degrees(acos(e/(wijd+e)))/90 if rijk else 1   # op de punt lopen twee schuine randen in verstek tegen elkaar
        booghoek = [(asin((vol-laag)/op), asin((vol-laag)/(op+e))), *((pi/2*i/k, pi/2*i/k*rond) for i in range(1, k+1))]
        schouder += [((-kop-wijd*cos(v), laag+op*sin(v)), (-kop-(wijd+e)*cos(w), laag+(op+e)*sin(w)), diep) for v, w in booghoek]
        if fijn:
            staart = [((-(r)*sin(radians(w)), hart_h+r*cos(radians(w))), (-(r+e)*sin(radians(w)), hart_h+(r+e)*cos(radians(w))), diep)
                      for w in (krap+(90-krap)*i/4 for i in range(5))]
        else:
            staart = [((-r, h), (-r, h), 0) for h in (hoog, hart_h)]
        if rijk:
            # De punt: drie stroken tussen schuine randen, en daarboven met een kwartrond de voet van de grote boog.
            bovenrand = (-kop, top), (-kop-e, top+e), diep
            schuin(B, st, [((-kop, eind_h), schouder[-1][1], diep), bovenrand], plek, hart, t, False)
            puntstroken(B, st, plek, t-diep, eind_h, top, g["sleuf_m"], kop, st.u*-s)
            kwartrond = [[(-kop+q*sin(pi/10*i), voet-q*cos(pi/10*i)) for q in (over, over-e)] for i in range(5)]
            staart = [bovenrand, *((a, c, diep) for a, c in kwartrond), *staart]
        for lijn in (schouder, staart):
            schuin(B, st, lijn, plek, hart, t)
        # Het muurvlak: naast het blok op de dekplaat, daarna boven de schouder tot de voeg.
        rand = [c for _, c, _ in schouder]
        for (u, a), (v, b) in zip(rand, rand[1:]):
            if a < vol-.0001:
                for w in (-1, 1):
                    naar(B, "steen", [st.p(*plek(*q), w*t) for q in ((-half, a), (u, a), (v, b), (-half, b))], st.n*w)
        boog = [(-half, vol)]+[q for q in rand if q[1] >= vol-.0001]
        eind = [q for q in boog if q[0] <= -r-e+.0001]
        if rijk:                                             # langs het kwartrond, en onder de boog door tot waar de cirkel zijn hart passeert
            rug, ring = (sorted(c for _, c, _ in deel) for deel in (staart[:7], staart[6:]))
            lijn = [(u, interp(u, *zip(*rug))) for u in sorted({round(q[0], 6) for q in rug+ring})]
            voor = [q for q in lijn if q[0] <= ring[0][0]+.0001]
            velden(B, st, "steen", sorted(plek(*q) for q in voor), vast(zone), t)
            velden(B, st, "steen", sorted(plek(*q) for q in lijn[len(voor)-1:]), lambda u: interp(-abs(u-hart), *zip(*ring)), t)
        elif fijn:                                           # tot op de roos, die de aansluiting bedekt
            hoogte = lambda u: laag+(op+e)*sin(acos(min(1, (-u-r)/(wijd+e))))
            eind.append((-r-e, hoogte(-r-e)))
            smal = [(-r-e+(e+.003)*i/3, hoogte(-r-e+(e+.003)*i/3)) if i < 3 else (-r, hoogte(-r)) for i in range(4)]
            onder = lambda u: hart_h-((r+e)**2-min((r+e)**2, (u-hart)**2))**.5
            velden(B, st, "steen", sorted(plek(*q) for q in smal), onder, t)
        velden(B, st, "steen", sorted(plek(*q) for q in eind), vast(zone), t)
        a, b = sorted((hart+s*(r+band), hart+s*(r+e)))
        velden(B, st, "steen", [(a, zone), (b, zone)], vast(hart_h), t)
    # De binnenrand van de ring is schuin afgewerkt; wat er van de dagkant te zien blijft is 0,16 m diep.
    boog = boogdeel(hart, hart_h, r, -90, 90, n)
    vel, af = ((e, diep), (.014, .018)) if fijn else ((.045, .045), None)
    trede = [(0, t-vel[1]), *([(af[0], t-vel[1]+af[1])] if af else []), (vel[0], t+.03)]
    dagkant(B, st, "steen", boog, diep-t, trede[0][1])
    lijnen = [[st.p(*q, d) for q in boogdeel(hart, hart_h, r+w, -90, 90, n)] for w, d in trede]
    achter = boogdeel(hart, hart_h, r+e, -90, 90, n)
    if fijn:
        lijnen_achter = [[st.p(*q, -t) for q in achter], [st.p(*q, diep-t) for q in boog]]
    for reeks in ([lijnen, lijnen_achter] if fijn else [lijnen]):
        for p, q in zip(reeks, reeks[1:]):
            for i in range(n):
                B.vlak("steen", [q[i], p[i], p[i+1], q[i+1]])
    for s in (-1, 1):
        # Waar de ring begint: onder de ring steekt hij voorbij de schuine rand; in de lichte uitvoering blijft er een randje van de muur over.
        if fijn:
            naar(B, "steen", [st.p(hart+s*(r+w), hart_h, d) for w, d in trede]+[st.p(hart+s*(r+e), hart_h, t)], Vector((0, 0, -1)))
        else:
            naar(B, "steen", [st.p(hart+s*(r+w), hart_h, min(d, t)) for w, d in trede]+[st.p(hart+s*r, hart_h, t)], Vector((0, 0, 1)))
    # Natuursteen tot de voeg, daarboven pleister rond de ring.
    ring = boogdeel(hart, hart_h, r+band, -90, 90, n)
    velden(B, st, "kalk", [(u0, zone), (hart-r-band, zone), *ring, (hart+r+band, zone), (u1, zone)], boven, t)
    voorrand = boogdeel(hart, hart_h, r+vel[0], -90, 90, n)
    for (p, q), (v, w), (a, b) in zip(zip(achter, achter[1:]), zip(ring, ring[1:]), zip(voorrand, voorrand[1:])):
        B.vlak("steen", [st.p(*a, t+.03), st.p(*b, t+.03), st.p(*w, t+.03), st.p(*v, t+.03)])
        B.vlak("steen", [st.p(*v, t), st.p(*v, t+.03), st.p(*w, t+.03), st.p(*w, t)])
        B.vlak("steen", [st.p(*q, -t), st.p(*p, -t), st.p(*v, -t), st.p(*w, -t)])
    for a, b in ((hart-r-band, hart-r-vel[0]), (hart+r+vel[0], hart+r+band)):      # onderkant van de uitstekende ring
        B.vlak("steen", [st.p(a, hart_h, t), st.p(b, hart_h, t), st.p(b, hart_h, t+.03), st.p(a, hart_h, t+.03)])
    if fijn:
        # De kraal op de binnenrand van de ring.
        buis(B, "steen", [st.p(*q, t+.03) for q in boogdeel(hart, hart_h, r+vel[0]+.012, -91, 91, n)], .012, 6)
    for graden in sorted({s*q for q in m["blokken"] for s in (-1, 1)}):
        w = 180/pi*.115/(r+band)
        a, b = (boogdeel(hart, hart_h, q, graden-w, graden+w, 1) for q in (r+.07, r+band+uit))
        plat = [a[0], a[1], b[1], b[0]]
        B.hex("steen", [st.p(*q, t) for q in plat], [st.p(*q, t+.05) for q in plat], rug=False)
    for s in () if rijk else (-1, 1):
        # Waar schouder en boog elkaar raken een kraagsteen met een roos op het eind, naar het midden van de boog (F65733, F65730).
        h0, h1 = hoog-.09, hoog+.09
        if not fijn:
            a, b = sorted((hart+s*(r+.02), hart+s*(r-.10)))
            B.sdoos(st, "snijwerk", a, b, h0, h1, -t-.02, t+.03, rug=True)
        else:
            # Een blok dat bovenaan schuin tegen de voet van de boog oploopt, met de roos op de kop.
            blok = [(hart+s*(r-q), h) for q, h in ((-.02, h0), (.06, h0), (.085, h0+.03), (.085, h1-.03), (.05, h1), (-.02, h1+.09))]
            for diep in (-t-.02, t+.03):
                naar(B, "snijwerk", [st.p(*q, diep) for q in blok], st.n*diep)
            for q, w in zip(blok, blok[1:]+blok[:1]):
                midden = st.p((q[0]+w[0])/2-hart-s*(r-.03), (q[1]+w[1])/2-h0-.09, 0)-st.p(0, 0, 0)
                naar(B, "snijwerk", [st.p(*q, -t-.02), st.p(*w, -t-.02), st.p(*w, t+.03), st.p(*q, t+.03)], midden)
            m_ = st.p(hart+s*(r-.10), (h0+h1)/2, .005)
            knop(B, *m_, .055, .105, .098, 14)
            for w in range(6):
                c, d = .058*cos(w*pi/3), .058*sin(w*pi/3)
                knop(B, *(m_-st.u*s*.045+st.n*c+Vector((0, 0, d))), .030, .038, .038, 8)
            knop(B, *(m_-st.u*s*.055), .034, .034, .034, 8)


def dichte_kop(B, st, z, u0, u1, dek, boven, t):
    """Het stukje muur tussen het laatste zuiltje en de muurpijler."""
    if u1-u0 > .001:
        velden(B, st, "kalk", [(u0, dek), (u1, dek)], boven, t)
        B.vlak("steen", [st.p(u0, dek, t), st.p(u0, dek, -t), st.p(u1, dek, -t), st.p(u1, dek, t)])


def muurpijler(B, x0, x1, y0, y1, z0, z1, kant):
    """Vlakke pijler tegen de zuilenmuur of kopwand, met schuine hoeken aan de open kant (kant = +1: aan x1)."""
    x0, x1 = sorted((x0, x1))
    c = min(.05, (y1-y0)*.3)
    om = [(x0, y0), (x1-c, y0), (x1, y0+c), (x1, y1-c), (x1-c, y1), (x0, y1)] if kant > 0 else \
         [(x0+c, y0), (x1, y0), (x1, y1), (x0+c, y1), (x0, y1-c), (x0, y0+c)]
    prisma(B, "kalk", om, z0, z1)


def gaanderijen(B, p):
    """De drie gaanderijen, daarna de vakken boven de zuilenrijen."""
    B.kies("gaanderij")
    g, z, fijn = p.data["gaanderij"], p.z, B.detail != 1
    west, midden, oost = beuken(p)
    kop = p.h-p.data["kopwanden"]["vlak_m"]-p.data["kopwanden"]["voor_m"]
    wand = p.data["wandpijlers"]
    as_, muur = p.assen[1], g["vakken"]["muur_m"]/2
    t = g["muur_m"]/2
    top = z+g["rand_m"][0]
    vloer = p.top

    def reeks(st, xs, maten, boven):
        """Zuiltjes en vakken; xs van links naar rechts gezien vanuit de hal."""
        for i, (u, v) in enumerate(zip(xs, xs[1:])):
            vak(B, st, z, u, v, maten(i), boven, g, fijn)
        for i, u in enumerate(xs):
            q = st.p(u, 0)
            dek = z+maten(min(i, len(xs)-2))["boog_m"][0]
            zuiltje(B, q.x, q.y, top, dek, g["zuiltje_m"], g["zuiltje_voet_m"], g["kapiteel_hoog_m"])

    # voorkant van de gemetselde pijler naast de zuilenmuur, uit de zuilas
    bundel, terug = bundelvoor(p), p.data["gewelf"]["terug_m"][0]
    for naam, n in (("plein", 1), ("perron", -1)):
        m = g[naam]
        rij = west.rijen[0 if n > 0 else -1]
        wand_y = p.d+wand["plein"]["vlak_m"] if n > 0 else p.achter-wand["perron"]["vlak_m"]
        zij, c = m["zuiltjes_m"], m["pijler"]
        dek = z+m["boog_m"][0]
        y0, y1 = sorted((rij-n*.10, m["muurpijler_m"]))
        for s, beuk in ((-1, west), (1, oost)):
            st = Stelsel((0, m["hart_m"], 0), (0, n, 0))
            voor = Stelsel((0, m["rand_m"], 0), (0, n, 0))
            k = st.u.x                      # u loopt aan het plein tegen x in
            boven = lambda u, b=beuk: max(vloer, kaplijn(p, b, rij, u*k))
            xs = sorted(k*s*x for x in zij)
            reeks(st, xs, lambda i: m, boven)
            hoek = kop-p.data["gewelf"]["kopbundel_voor_m"]-p.data["gewelf"]["muraalrib_m"][1]+p.data["kopwanden"]["voor_m"]
            rand(B, voor, *sorted((k*s*(kop+.02), k*s*(as_+muur-.08))), z, abs(wand_y-m["rand_m"]), g, [k*s*x for x in zij],
                 [sorted((k*s*(as_+muur), k*s*(as_+bundel+.04))), sorted((k*s*(kop+.02), k*s*(hoek-.04)))])
            for x in zij[1:-1]:
                penant(B, Stelsel((0, wand_y, 0), (0, n, 0)), k*s*x, *m["penant_m"], top, vloer,
                       [(z+a, z+b) for a, b in wand[naam]["hoge_banden_m"]])
                dwarsmuur(B, s*x, m["hart_m"], wand_y, {**g["dwars"], **m["dwars"]}, wand["bloklijst_m"], z, dek, vloer)
            # Naast het laatste zuiltje loopt de middelste pijler van de bundel door tot op de rand (F65731, F65733).
            hoekbundel(B, p, s*(as_+muur-.01), s, rij, n, bundel-muur+.01, terug, c["console_m"], c["lagen_m"])
            binnen, buiten = as_+bundel-.03, zij[0]+.18
            muurpijler(B, s*(as_+muur-.02), s*binnen, y0, y1, top, vloer, s)
            muurpijler(B, s*(kop+.02), s*buiten, y0, y1, top, vloer, -s)
            for u, v in ((zij[-1], binnen), (buiten, zij[0])):
                dichte_kop(B, st, z, *sorted((k*s*u, k*s*v)), dek, boven, t)

    for naam, n in (("midden", 1), ("midden_perron", -1)):
        m = g[naam]
        y, voorkant = m["hart_m"], m["rand_m"]
        st, voor = Stelsel((0, y, 0), (0, n, 0)), Stelsel((0, voorkant, 0), (0, n, 0))
        buiten, binnen = m["zuiltjes_m"]
        rij = midden.rijen[0 if n > 0 else -1]
        hoogst = p.v if n > 0 else z+m["zoldering_m"]
        boven = lambda u, h=hoogst: max(h, kaplijn(p, midden, rij, u*st.u.x))
        delen = [dict(boog_m=q, blokken=w, schouder_m=e) for q, w, e in zip(m["boog_m"], m["blokken"], m["schouder_m"])]
        reeks(st, [-buiten, -binnen, binnen, buiten], lambda i: delen[i == 1], boven)
        muren = p.wangen[1] if n > 0 else as_-muur       # de zijwand van het risaliet, of de zuilenmuur
        gew = p.data["gewelf"]
        pijler = midden.wanden[1][0]-gew["bundel_voor_m"] if n > 0 else as_-bundel
        y0, y1 = sorted((rij-n*(.06 if n > 0 else .10), m["muurpijler_m"]))
        wand_y = p.v if n > 0 else p.achter-wand["perron"]["vlak_m"]
        rand(B, voor, -muren-.08, muren+.08, z, abs(wand_y-voorkant), {**g, **m}|{"rand_m": g["rand_m"]}, (-buiten, -binnen, binnen, buiten),
             [(-muren, .04-pijler), (pijler-.04, muren)])
        einde = min(p.midtop, z+g["midden_perron"]["zoldering_m"])
        for x in (-binnen, binnen):
            penant(B, Stelsel((0, wand_y, 0), (0, n, 0)), x, *m["penant_m"], top,
                   einde if n < 0 else kaplijn(p, midden, rij, abs(x)-m["penant_m"][0]/2),
                   [(z+a, z+b) for a, b in wand["risaliet" if n > 0 else "perron"]["hoge_banden_m"]])
            dwarsmuur(B, x, y, wand_y, {**g["dwars"], **m["dwars"]}, wand["bloklijst_m"], z, z+m["boog_m"][0][0],
                      einde if n < 0 else kaplijn(p, midden, rij, abs(x)-g["dwars"]["dik_m"]/2))
        for s in (-1, 1):
            if n < 0:
                c = m["pijler"]
                hoekbundel(B, p, s*(as_-muur+.01), -s, rij, n, bundel-muur+.01, terug, c["console_m"], c["lagen_m"])
            muurpijler(B, s*(pijler+.03), s*(muren+.02), y0, y1, top, einde, -s)
            dichte_kop(B, st, z, *sorted((s*buiten, s*(pijler+.03))), z+delen[0]["boog_m"][0], boven, t)
    voorbogen(B, p, g)
    for x in p.assen:
        zuilenmuur(B, p, x, g, fijn)
    if g.get("perronvoegen", True):
        from . import gaanderijvloer
        gaanderijvloer.drempels(B, p, g)
    print(f"gaanderij: {len(B.v)} vlakken")


def penant(B, st, u, breed, diep, onder, top, banden):
    """Ondiepe muurpijler op de lange wand achter een zuiltje, met de steenbanden van de wand eromheen (959-3211)."""
    grenzen = sorted({onder, top, *(h for q in banden for h in q if onder < h < top)})
    l, r = u-breed/2, u+breed/2
    for a, b in zip(grenzen, grenzen[1:]):
        stof = "steen" if any(q[0] < (a+b)/2 < q[1] for q in banden) else "kalk"
        B.vlak(stof, [st.p(l, a, diep), st.p(r, a, diep), st.p(r, b, diep), st.p(l, b, diep)])
        B.vlak(stof, [st.p(l, a, -.02), st.p(l, a, diep), st.p(l, b, diep), st.p(l, b, -.02)])
        B.vlak(stof, [st.p(r, a, diep), st.p(r, a, -.02), st.p(r, b, -.02), st.p(r, b, diep)])


def dwarsmuur(B, x, y0, y1, m, lijst, z, dek, top):
    """Muurtje van een zuiltje naar de buitenwand: natuurstenen latei met een ronde hoek, pleister en een baksteenlijst (F65733).

    y0 = hart van het zuiltje, y1 = de buitenwand.
    """
    half, onder, latei = m["dik_m"]/2, z+m["latei_m"][0], z+m["latei_m"][1]
    s = 1 if y1 > y0 else -1
    st = Stelsel((x, y0, 0), (0, s, 0))          # d loopt van het zuiltje naar de wand
    lang = abs(y1-y0)
    for laag, dak, stof in ((onder, latei, "steen"), (latei, top, "kalk")):
        if dak-laag > .02:
            B.sdoos(st, stof, -half, half, laag, dak, 0, lang, rug=True)
    begin, straal = m["hoek_m"]
    if top-onder > .02:
        # De ronde hoek onder de latei, vanaf de achterkant van de muur op het zuiltje.
        n = 8 if B.detail > 1 else 4
        boog = [(begin+straal*(1-cos(pi/2*i/n)), onder-straal*(1-sin(pi/2*i/n))) for i in range(n+1)]
        for (d, h), (e, k) in zip(boog, boog[1:]):
            naar(B, "steen", [st.p(-half, h, d), st.p(half, h, d), st.p(half, k, e), st.p(-half, k, e)], st.n-Vector((0, 0, .5)))
        for k in (-1, 1):
            for (d, h), (e, l) in zip(boog, boog[1:]):
                naar(B, "steen", [st.p(k*half, h, d), st.p(k*half, l, e), st.p(k*half, onder, e), st.p(k*half, onder, d)][:4 if onder-l > .001 else 3], st.u*k)
    laag, hoog = (z+h for h in m["lijst_m"])
    if top > hoog:
        for k in (-1, 1):
            bloklijst(B, st, k*half, k, m["muur_m"], lang, laag, hoog, lijst)


def voorbogen(B, p, g):
    """Drie bogen op consoles onder de middelste gaanderij aan het plein (F33161, F65729)."""
    w, m, z = p.data["wandpijlers"], g["midden"], p.z
    v, c, lijst = w["plein"]["voorboog"], w["plein"]["console"], w["bloklijst_m"]
    st = Stelsel((0, p.v, 0), (0, 1, 0))
    voor, boven = m["rand_m"]-p.v-m["terug_m"], z+g["rand_m"][1]
    achter, half = voor-v["diep_m"], w["schot_m"]/2
    breed, stam = m["stam_m"]
    pijlertop, voet, kruin = z+v["lijst_m"][1], z+v["voet_m"], z+v["boog_m"][1]
    muurlaag, muurhoog = (z+h for h in v["lijst_muur_m"])
    binnen = m["zuiltjes_m"][1]
    for u in (-binnen, binnen):
        # Beneden staat het tochtportaal; de stam is er pas boven te zien.
        B.sdoos(st, "steen", u-.14, u+.14, z, z+2.9, 0, .12)
        B.sdoos(st, "steen", u-breed/2, u+breed/2, z+2.9, pijlertop, -.01, stam)
        voluutconsole(B, st, u, z, stam, voor, c)
        schot(B, st, u, half, stam, achter, z, v, lijst)
    # De buitenste bogen staan op een console aan de zijmuur van het risaliet, op de hoogte van het kapiteel ernaast.
    muur, been, aan = p.assen[1]-g["vakken"]["muur_m"]/2, v["been_m"], p.kapiteel-.01
    for l, r, k, h, a, b, ha, hb, voeten in (
            (-muur+been, -binnen-been, -muur, -binnen, -muur, -binnen-half+.01, muurhoog, pijlertop, (aan, voet)),
            (-binnen+been, binnen-been, -binnen, binnen, -binnen+half-.01, binnen-half+.01, pijlertop, pijlertop, (voet, voet)),
            (binnen+been, muur-been, binnen, muur, binnen+half-.01, muur, pijlertop, muurhoog, (voet, aan))):
        voorboog(B, st, l, r, (k, h), voeten, z, voor, boven, v)
        gewelfje(B, st, a, b, ha, hb, kruin+.05, achter)
    for s in (-1, 1):
        muurconsole(B, Stelsel((s*muur, 0, 0), (-s, 0, 0)), p.v+voor-v["diep_m"]/2, p.kapiteel, m["muurconsole"])
        bloklijst(B, st, s*muur, -s, 0, achter, muurlaag, muurhoog, lijst, vakjes=False)
        # Boven het kapiteel is de zijmuur open achter de blinde boog (interieur_bogen).
        onder, q = p.kapiteel-.02, p.data["bogen"]
        d = -q["wang_m"]-q["aanzet_m"]-p.v+.01
        B.vlak("kalk", [st.p(s*muur, onder, 0), st.p(s*muur, onder, d), st.p(s*muur, boven, d), st.p(s*muur, boven, 0)][::s])


# ---------------------------------------------------------------- de vakken boven de zuilen

def zuilenmuur(B, p, x, g, fijn):
    """Muur boven de lijst van de zuilen: vier openingen met elk twee boogjes op een zuiltje en een schuine dorpel."""
    v, z, i0 = g["vakken"], p.z, B.merk()
    st = Stelsel((x, 0, 0), (1, 0, 0))       # u is y
    d, (sch, diep) = v["muur_m"]/2, v["schuin_m"]
    top = z+v["top_m"]
    lijsten = [z+p.data["bogen"]["lijst_m"][i in (1, 2)] for i in range(4)]
    openingen = v["openingen_m"]
    hoog = z+g["midden_perron"]["zoldering_m"]
    buiten = -1 if x < 0 else 1
    wang = p.data["schilderingen"]["wang"]
    nis = wang["opening_m"][0]

    # Pijlers tussen de openingen, van lagen pleister en natuursteen.
    for i, (a, b) in enumerate(zip([None]+openingen, openingen+[None])):
        y0 = a[1] if a else None
        y1 = b[0] if b else None
        if y0 is None:
            y0 = nis+.02
            om = [(x-d, y0), (x+d, y0)]
        else:
            om = [(x-d, y0), (x-d+diep, y0-sch), (x+d-diep, y0-sch), (x+d, y0)]
        if y1 is None:
            y1 = g["perron"]["doorgang_m"][0]-.01
            om += [(x+d, y1), (x-d, y1)]
        else:
            om += [(x+d, y1), (x+d-diep, y1+sch), (x-d+diep, y1+sch), (x-d, y1)]
        eind = hoog if i in (0, 4) else top
        # Alleen naast een opening ligt onderaan een blok natuursteen, de rest is pleister (F65729, F65730, F65731).
        # De lijst verspringt in het hart van een pijler; elke helft begint op de lijst van zijn eigen opening.
        def wand(stof, punten, laag, dak):
            for q, r in zip(punten, punten[1:]):
                B.vlak(stof, [(*q, laag), (*r, laag), (*r, dak), (*q, dak)])

        hoogst = z+v["onderblok_m"][bool(a and b)]
        for n, nr, rand in ((1, i-1, y0 if a else None), (-1, i, y1 if b else None)):
            if rand is None:
                continue
            hoge = nr in (1, 2)
            naad, einde = rand+n*v["onderblok_breed_m"][hoge], p.rijen[i] if a and b else y1 if a else y0
            kop = [(x-n*d, rand), (x-n*(d-diep), rand-n*sch), (x+n*(d-diep), rand-n*sch), (x+n*d, rand)]
            van, dak = lijsten[nr]+.06, z+v["onderblok_m"][hoge]
            wand("steen", [(x-n*d, naad), *kop, (x+n*d, naad)], van, dak)
            if a and b:
                wand("kalk", [(x+n*d, naad), (x+n*d, einde)], van, dak)
                wand("kalk", [(x-n*d, einde), (x-n*d, naad)], van, dak)
            else:
                wand("kalk", [(x+n*d, naad), (x+n*d, einde), (x-n*d, einde), (x-n*d, naad)], van, dak)
            if dak < hoogst:                # aan de lage kant loopt de muur met een gewone laag steen door
                onder, boven = (z+h for h in v["banden_m"][0])
                heel = [(x-n*d, einde), *kop, (x+n*d, einde)]
                for stof, laag, top_ in (("kalk", dak, onder), ("steen", onder, boven), ("kalk", boven, hoogst)):
                    wand(stof, heel, laag, top_)
        h = hoogst
        for laag, dak in ((z+q, z+r) for q, r in v["banden_m"] if z+q > hoogst):
            prisma(B, "kalk", om, h, laag)
            prisma(B, "steen", om, laag, dak)
            h = dak
        prisma(B, "kalk", om, h, eind)
        B.vlak("kalk", [(*q, eind) for q in om])
    for i, (l, h) in enumerate(openingen):
        opening(B, st, x, l, h, lijsten[i], z, top, v, d, fijn)

    # Doorgang op het loopvlak aan het perron, en de muur ernaast en erboven.
    vloer, vlak = z+g["rand_m"][0], d-.003
    diep = vlak-wang["diep_m"]-.02           # tot achter de nis in de zijmuur van het risaliet
    # Aan het plein is de muur dicht (959-3211, F65729). Aan de kant van de middenbeuk ligt boven de lijst de nis in de
    # zijmuur van het risaliet ertegenaan (interieur_schilderingen).
    lijst = z+p.data["bogen"]["lijst_m"][0]+.02
    zij = Stelsel(st.o, -st.n*buiten)
    for a, b, laag, dak in ((p.d-.01, nis, vloer, lijst), (nis, nis+.03, vloer, hoog)):
        B.sdoos(zij, "kalk", *sorted((zij.u.y*a, zij.u.y*b)), laag, dak, diep-.01, vlak, rug=True)
    a, b = p.d-.01, nis+.03
    B.vlak("kalk", [st.p(a, vloer, buiten*vlak), st.p(b, vloer, buiten*vlak), st.p(b, hoog, buiten*vlak), st.p(a, hoog, buiten*vlak)][::buiten])
    B.vlak("kalk", [zij.p(zij.u.y*(p.d-.01), h, d1) for h, d1 in ((vloer, -vlak), (vloer, diep), (hoog, diep), (hoog, -vlak))])
    l, r = g["perron"]["doorgang_m"]
    doorgang(B, st, l-.02, l, r, p.achter+.025, vloer, hoog, z, g["doorgang_m"], vlak, fijn)
    # Banden op die muren. De onderste loopt aan het perron langs de boog van de doorgang; de bovenste is aan de kant van de zijbeuk een
    # baksteenlijst met vakjes en ligt aan het perron in de middenbeuk hoger (F65733, F65730).
    langs, wand, plein = Stelsel((x, 0, 0), (0, 1, 0)), p.data["wandpijlers"], p.d+.09
    laagste, *gewoon, bovenste = v["banden_m"]
    einde = p.achter-wand_vlak(p)
    for a, b, s, banden in ((plein, nis+.02, buiten, [laagste, *gewoon]), (nis, nis+.02, -buiten, [laagste, *gewoon, bovenste]),
                            (l-.01, einde, buiten, gewoon), (l-.01, einde, -buiten, [*gewoon, wand["perron"]["hoge_banden_m"][-1]])):
        for h0, h1 in banden:
            B.vlak("steen", [st.p(a, z+h0, s*(vlak+.001)), st.p(b, z+h0, s*(vlak+.001)), st.p(b, z+h1, s*(vlak+.001)), st.p(a, z+h1, s*(vlak+.001))][::s])
        if s == buiten:
            k = s*round(langs.u.x)
            bloklijst(B, langs, k*vlak, k, a, b, *(z+h for h in g["plein" if a == plein else "perron"]["dwars"]["lijst_m"]), wand["bloklijst_m"])

    # Boven het gewelf van de zijbeuk ziet niemand deze muur. Daar mag hij niet door de zijwand van het risaliet naar buiten steken.
    grens, blijft, hoge = p.b-.05, [], []
    for deel in B.v[i0:]:
        punten = deel[1]
        door = max(q.z for q in punten) > p.top and max(q.x*buiten for q in punten) > grens
        (hoge if door else blijft).append(deel)
    B.v[i0:] = blijft+hoge
    B.knip(i0+len(blijft), (0, 0, p.top), (0, 0, 1))
    j0 = B.merk()
    B.v += hoge
    B.knip(j0, (0, 0, p.top), (0, 0, -1))
    B.knip(j0, (buiten*grens, 0, 0), (buiten, 0, 0))


def wand_vlak(p):
    return p.data["wandpijlers"]["perron"]["vlak_m"]


def doorgang(B, st, begin, l, r, eind, vloer, top, z, m, t, fijn):
    """Opening met een segmentboog en een sluitsteen in de muur dwars op de gaanderij (F65733, F65730)."""
    geboorte, kruin, sluit = (z+h for h in m)
    half, pijl = (r-l)/2, kruin-geboorte
    straal = (half*half+pijl*pijl)/2/pijl
    hoek = asin(half/straal)*180/pi
    boog = boogdeel((l+r)/2, kruin-straal, straal, -hoek, hoek, 12 if fijn else 4)
    for a, b in ((begin, l), (r, eind)):
        if b-a > .001:
            velden(B, st, "kalk", [(a, vloer), (b, vloer)], lambda u: top, t)
    velden(B, st, "kalk", boog, lambda u: top, t)
    dagkant(B, st, "kalk", [(l, vloer), *boog, (r, vloer)], -t, t)
    for s in (-1, 1):
        sk = Stelsel(st.o, st.n*s)
        c = sk.u.y*(l+r)/2
        plat = [(c-.065, kruin-.005), (c+.065, kruin-.005), (c+.10, sluit), (c-.10, sluit)]
        B.hex("steen", [sk.p(*q, t) for q in plat], [sk.p(*q, t+.015) for q in plat], rug=False)


def opening(B, st, x, l, h, lijst, z, top, v, d, fijn):
    """Twee boogjes, het zuiltje ertussen en de dorpel."""
    (geboorte, steen, band), (sch, diep) = v["boog_m"], v["schuin_m"]
    geboorte += z
    hart = (l+h)/2
    r = ((h-l)/2-.08)/2
    n = 24 if fijn else 8
    sluit, smal, breed = v["sluitsteen_m"]
    bogen = [hart-steen-r, hart+steen+r]
    voorkant = [(l, geboorte)]
    kern = [(l-sch, geboorte)]
    buitenlijn = [(l, geboorte)]
    for i, c in enumerate(bogen):
        van, tot = (l-c, hart-c) if not i else (hart-c, h-c)
        voor = boogdeel(c, geboorte, r, -90, 90, n)
        voorkant += voor
        kern += boogdeel(c, geboorte, r+sch, -90, 90, n)

        def ring(graden):
            """Buitenkant van de ring, afgeknot waar hij de pijler of de andere boog raakt."""
            e, s = r+band, sin(radians(graden))
            if abs(s) > .01:
                e = min(e, (tot if s > 0 else van)/s)
            return c+e*s, geboorte+e*cos(radians(graden))

        for j in range(n):
            a, b = -90+180*j/n, -90+180*(j+1)/n
            p, q, w, u = voor[j], voor[j+1], ring(b), ring(a)
            pijlerkant = (a+b)/2 < -58 if not i else (a+b)/2 > 58
            stof = "steen" if pijlerkant else "snijwerk"
            B.vlak(stof, [st.p(*k, d) for k in (p, q, w, u)])
            B.vlak(stof, [st.p(*k, -d) for k in (u, w, q, p)])
            if w[0]-u[0] > .0001:
                velden(B, st, "kalk", [u, w], lambda _: top, d)
        # Een donkere sluitsteen, 1 cm voor de muur en ook onder de boog door.
        plat = [(c-smal/2, geboorte+r-.012), (c+smal/2, geboorte+r-.012), (c+breed/2, geboorte+r+sluit), (c-breed/2, geboorte+r+sluit)]
        B.hex("steen", [st.p(*k, -d-.01) for k in plat], [st.p(*k, d+.01) for k in plat])
    # Het smalle strookje pleister naast de ring, tot de pijler.
    for a, b in ((l, bogen[0]-r-band), (bogen[1]+r+band, h)):
        if b-a > .001:
            velden(B, st, "kalk", [(a, geboorte), (b, geboorte)], lambda _: top, d)
    voorkant.append((h, geboorte))
    kern.append((h+sch, geboorte))
    # De schuine kant aan beide zijden en de vlakke onderkant ertussen.
    midden = [(min(max(u, l-sch), h+sch), k) for u, k in kern]
    for s in (1, -1):
        for p, q, w, u in zip(voorkant, voorkant[1:], midden[1:], midden):
            B.vlak("snijwerk", [st.p(*p, s*d), st.p(*u, s*(d-diep)), st.p(*w, s*(d-diep)), st.p(*q, s*d)][::s])
    dagkant(B, st, "snijwerk", midden, -d+diep, d-diep)
    # Aanzetsteen op het kapiteel, onder schuin toelopend.
    laag, voeg, half = v["aanzet_m"]
    laag, voeg = z+laag, z+voeg
    for a, b, k0, k1, d0, d1 in ((laag, voeg, half, half+.02, .15, d+.004), (voeg, geboorte+.06, half+.02, half-.02, d+.004, d+.004)):
        onder = [st.p(hart-k0, a, d0), st.p(hart+k0, a, d0), st.p(hart+k0, a, -d0), st.p(hart-k0, a, -d0)]
        boven = [st.p(hart-k1, b, d1), st.p(hart+k1, b, d1), st.p(hart+k1, b, -d1), st.p(hart-k1, b, -d1)]
        for i in range(4):
            B.vlak("snijwerk", [onder[i], onder[(i+1) % 4], boven[(i+1) % 4], boven[i]])
        if a == laag:
            B.vlak("snijwerk", onder[::-1])
    # Dorpel: van beide kanten schuin omhoog, met een rol erop die voor de pijlers ophoudt.
    begin, hals, kruin, rol = v["dorpel_m"]
    a, b = l-sch, h+sch
    c, e = a+.17, b-.17
    prof = [(lijst+begin, d), (lijst+hals, rol*.62)]
    for s in (1, -1):
        (h0, d0), (h1, d1) = prof
        B.vlak("steen", [st.p(a, h0, s*d0), st.p(b, h0, s*d0), st.p(e, h1, s*d1), st.p(c, h1, s*d1)][::s])
    for u, w, s in ((a, c, 1), (b, e, -1)):
        B.vlak("steen", [st.p(u, lijst+begin, -d), st.p(u, lijst+begin, d), st.p(w, lijst+hals, rol*.62), st.p(w, lijst+hals, -rol*.62)][::s])
    m, w = lijst+(hals+kruin)/2, (kruin-hals)/2
    k = 10 if fijn else 4
    om = [(rol*.62, lijst+hals)]+[(rol*cos(q), m+w*sin(q)) for q in [-pi/4+i*(pi*1.5)/k for i in range(k+1)]]+[(-rol*.62, lijst+hals)]
    for (d0, h0), (d1, h1) in zip(om, om[1:]):
        B.vlak("steen", [st.p(c, h0, d0), st.p(e, h0, d0), st.p(e, h1, d1), st.p(c, h1, d1)])
    B.vlak("steen", [st.p(e, q, k) for k, q in om[::-1]])
    B.vlak("steen", [st.p(c, q, k) for k, q in om])
    # Het zuiltje.
    laag, *voet = v["zuiltje_voet_m"]
    zuilvoet(B, "steen", x, hart, lijst, v["zuiltje_m"], voet, z+v["kapiteel_m"][0]+.02-lijst, laag)


# ---------------------------------------------------------------- afdrukken: hek en kapitelen

def hekpaneel(B, half, hoog, tussen, stijl, regel):
    """Een paneel langs x, z = 0 op de rand, y = 0 in het hart van de zuiltjes. half = hart zuiltje tot midden paneel."""
    licht = B.detail == 1
    w = half-tussen[0]
    n = max(2, round(2*w/tussen[1]))
    e = stijl/2**.5
    for i in range(n+1):
        x = -w+2*w*i/n
        B.staaf("ijzer", (x, 0, -.01), (x, 0, hoog), e, 4)
        if not licht:
            knop(B, x, 0, hoog-.055, stijl*.85, stijl*.85, .012, 8)
    B.staaf("ijzer", (-w-.05, 0, hoog), (w+.05, 0, hoog), regel/2, 4 if licht else 8)
    k = 6 if licht else 26
    z = 4 if licht else 6
    for s in (-1, 1):
        # Regel met een krul omlaag, en een staafje naar het zuiltje.
        x, r = s*(w+.05), .062
        pad = [(x+s*r*(1-.55*i/k)*sin(2*pi*1.15*i/k), 0, hoog-r+r*(1-.55*i/k)*cos(2*pi*1.15*i/k)) for i in range(k+1)]
        buis(B, "ijzer", pad, [regel*.5*(1-.35*i/k) for i in range(k+1)], z)
        B.staaf("ijzer", (x+s*r*.95, 0, hoog-r*1.05), (s*(half-.12), 0, hoog-r*1.45), .009, 4)
        # Schoor van de rand tegen de eindstijl, met een kleine krul erboven.
        B.staaf("ijzer", (s*(w+.105), 0, -.01), (s*(w+.012), 0, hoog*.46), .011, 4)
        r, h = .034, hoog*.56
        q = 4 if licht else 16
        pad = [(s*(w+.012), 0, hoog*.46), (s*(w+.006), 0, h)]
        pad += [(s*(w+.006+r-r*(1-.5*i/q)*cos(2*pi*.95*i/q)), 0, h+r*(1-.5*i/q)*sin(2*pi*.95*i/q)) for i in range(1, q+1)]
        buis(B, "ijzer", pad, .010, 3 if licht else 5)


def kapiteelplaatsen(p):
    """Vaste plekcodes, op elke halve rij van buiten naar binnen. De kleine tellen vanaf het plein."""
    g = p.data["gaanderij"]
    for naam, code in (("plein", "pl"), ("perron", "pe"), ("midden", "mp"), ("midden_perron", "mr")):
        m = g[naam]
        dek = m["boog_m"][0][0] if naam.startswith("midden") else m["boog_m"][0]
        xs = m["zuiltjes_m"]
        for x in sorted(s*u for u in xs for s in (-1, 1)):
            nr = xs.index(abs(x)) + 1
            plek = code + ("n" if x > 0 else "z") + str(nr)
            # F65733 toont de wisseling op pen2 en pen3. Elders is dit een aanname.
            yield plek, Matrix.Translation((x, m["hart_m"], p.z+dek)) @ Matrix.Rotation(pi if nr % 2 else 0, 4, "Z")
    v = g["vakken"]
    breed = v["zuiltje_m"][0]/g["zuiltje_m"][0]
    laag = (v["kapiteel_m"][1]-v["kapiteel_m"][0])/g["kapiteel_hoog_m"]
    for x in p.assen:
        for nr, (l, h) in enumerate(v["openingen_m"], 1):
            plek = ("kn" if x > 0 else "kz") + str(nr)
            yield plek, Matrix.Translation((x, (l+h)/2, p.z+v["kapiteel_m"][1])) @ Matrix.Diagonal((breed, breed, laag, 1))


def zet_kapitelen(binnen, p, klei, fijnheid):
    """Eén gedeeld gaas per uitvoering. De eenvoudigste webvorm blijft ongewijzigd."""
    g = p.data["gaanderij"]
    keuze = g["dierenkop"]
    if keuze not in ("uit", "proef", "alle"):
        raise ValueError(f"Onbekende stand voor gaanderij.dierenkop {keuze!r}")
    mallen = {}
    for plek, matrix in kapiteelplaatsen(p):
        nieuw = fijnheid > 0 and (keuze == "alle" or (keuze == "proef" and plek == "pen2"))
        if nieuw in mallen:
            ob = mallen[nieuw].copy()
            bpy.context.scene.collection.objects.link(ob)
        else:
            vorm = gaanderijkapiteel.kapiteel(fijnheid, nieuw=nieuw)
            ob = mallen[nieuw] = afdruk("gaanderijkapiteel", vorm, g["betrouwbaarheid"], klei)
        ob.matrix_world = matrix
        if nieuw:
            ob["ornament"] = "gaanderijkapiteel"
            ob["ornament_plek"] = plek
        binnen[ob.name] = ob


def afdrukken(binnen, p, klei, licht, rijk=True):
    """Hekken, kapitelen en rozen: een origineel per soort, de rest deelt het gaas."""
    from .beelden import rozet                              # pas hier: het gereedschap staat bij het perron, en dat haalt zijn lampen weer uit de hal
    g, z = p.data["gaanderij"], p.z
    top = z+g["rand_m"][0]

    def zet(naam, ob, plaatsen):
        for i, m in enumerate(plaatsen):
            k = ob if not i else ob.copy()
            if i:
                bpy.context.scene.collection.objects.link(k)
            k.matrix_world = m
            binnen[k.name] = k

    hoog, eind, stap, stijl, regel = g["hek_m"]
    hekken, rozen = {}, []
    for naam in ("plein", "perron", "midden", "midden_perron"):
        m = g[naam]
        xs = [s*x for x in m["zuiltjes_m"] for s in (-1, 1)]
        zijden = [sorted(xs)] if naam.startswith("midden") else [sorted(x for x in xs if x*s > 0) for s in (-1, 1)]
        for reeks in zijden:
            for i, (a, b) in enumerate(zip(reeks, reeks[1:])):
                hekken.setdefault(round((b-a)/2, 2), []).append(Matrix.Translation(((a+b)/2, m["hart_m"], top)))
                deel = {q: m[q][i == 1] for q in ("boog_m", "schouder_m")} if naam.startswith("midden") else m
                kop, onder, _ = punt((b-a)/2, deel, g)
                rozen += [Matrix.Translation(((a+b)/2+s*kop, m["hart_m"], z+onder)) @ Matrix.Rotation(s*pi/2, 4, 'Z') for s in (-1, 1)]
    from . import render
    for i, (half, plaatsen) in enumerate(sorted(hekken.items())):
        B = geo.Bouwer(1 if licht else 2).kies(f"hek{i+1}")
        hekpaneel(B, half, hoog, (eind, stap), stijl, regel)
        ob = render.maak_objecten(B, {f"hek{i+1}": g["betrouwbaarheid"]}, klei)[f"hek{i+1}"]
        zet(ob.name, ob, plaatsen)
    aantal = len(binnen)
    zet_kapitelen(binnen, p, klei, 0 if licht else 2 if rijk else 1)
    aantal = len(binnen)-aantal
    if rijk and not licht:                                  # de lichte uitvoeringen hebben een eenvoudig blok, zie vak()
        from .beelden import boogroos08
        vorm = boogroos08.vorm()
        zet("gaanderijroos", afdruk("gaanderijroos", vorm, "C", klei, "steen", lasafstand=.000001), rozen)
    print(f"gaanderij: {sum(map(len, hekken.values()))} hekken in {len(hekken)} soorten, {aantal} kapitelen")
