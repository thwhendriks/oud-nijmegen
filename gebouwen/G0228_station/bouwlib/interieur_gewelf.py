"""Netgewelf boven de vestibule, naar blad 11 (HUA 959-3211) en F65733.

Elke beuk heeft één grote welving. De gordels springen van bundel naar bundel en dragen in hun kruin de grote
rozetten. De diagonale ribben lopen van een bundel naar de rozet op de volgende gordel; waar twee diagonalen
elkaar kruisen hangt een kleine knop. Langs de wanden sluiten halfronde muraalbogen elk vak af.
Er loopt geen rib in de lengte door de rozetten. Hoogten in [gewelf] zijn meters boven de vloer.
"""
from math import cos, hypot, pi, sin, sqrt
from mathutils import Vector
from .interieur_detail import Steenlaag

LAAG = .536                                 # hoogte van het voegbeeld: acht lagen baksteen


def welving(vorm, r, om=0):
    """Hoogte van de onderkant van een rib op afstand r van de kruin: (hart, halve breedte, stijging, macht).

    om = zoveel meter eromheen: de kap ligt overal even ver achter de rib, ook waar die steil staat."""
    hart, half, stijging, macht = vorm
    return hart+(stijging+om)*max(0, 1-(abs(r)/(half+om))**macht)**(1/macht)


def trap(t):
    t = min(1, max(0, t))
    return t*t*(3-2*t)


class Beuk:
    """Een beuk met zijn kruinlijn, twee wandlijnen en de rijen bundels."""

    def __init__(self, p, naam, kruin, wanden, rijen, kop=None):
        g = p.data["gewelf"]
        self.g, self.m, self.z = g, g[naam], p.z
        self.kruin, self.rijen = kruin, rijen
        self.wanden = wanden                # (muraalrib, wandvlak) per kant
        self.kop = kop                      # de kant (0 of 1) van de kopwand
        self.half = self.m["overspanning_m"]
        self.lengte = hypot(self.half, 2.88)

    def maat(self, naam, y):
        """Maat van de rib op rij y; de schildribben aan de einden hebben soms eigen maten."""
        eind = "voor" if y == self.rijen[0] else "achter" if y == self.rijen[-1] else ""
        return self.m.get(eind, {}).get(naam, self.m[naam])

    def zak(self, dx, y):
        """Naar de lange wanden toe loopt het gewelf af: zoveel lager op dx uit de kruinlijn."""
        som = 0
        for eind in (self.rijen[0], self.rijen[-1]):
            som += (self.m["kap_m"]-self.maat("kap_m", eind))*trap(1-hypot(dx, y-eind)/self.g["afloop_m"])
        return som

    def rozet(self, y):
        """Hoogte van de kap bij de rozet."""
        return self.m["kap_m"]-self.zak(0, y)

    def gordel(self, y, r, om=0):
        """Onderkant van de gordel. De schildribben aan de einden hebben hun eigen vorm al."""
        lager = 0 if y in (self.rijen[0], self.rijen[-1]) else self.zak(0, y)*trap(5*(1-r/self.half))
        return welving(self.maat("gordel", y), r, om)-lager

    def gordelkap(self, y, r):
        steek = self.g["steek_m"][0]
        top = self.rozet(y)-self.gordel(y, 0)
        return self.gordel(y, r, steek)+(top-steek)*trap(1-r/self.half)

    def diagonaal(self, q, van, naar, om=0):
        """Onderkant van de diagonaal; q loopt van de bundel op rij van (0) naar de rozet op rij naar (1)."""
        r, vorm = (1-q)*self.lengte, self.m["diagonaal"]
        rozet = welving(vorm, 0, self.g["steek_m"][1])-self.m["kap_m"]
        return welving(vorm, r, om)-rozet*trap(1-r/1.2)-self.zak((1-q)*self.half, van+(naar-van)*q)

    def diagonaalkap(self, q, van, naar):
        return self.diagonaal(q, van, naar, self.g["steek_m"][1])

    def muraal(self, v, diep, om=0):
        """Onderkant van de muraalboog op afstand v van de rij, in een vak van diep meter."""
        geboorte, kruin = self.m["muraal_m"]
        half = diep/2-self.g["bundel_opzij_m"]+om
        t = min(1, abs(diep/2-v)/half)
        return geboorte+(kruin-geboorte+om)*sqrt(1-t*t)

    def opzij(self, q, diep):
        """Plaats van de diagonaal dwars op de gordel. Hij begint naast de middelste pijler."""
        a = self.g["naast_m"]
        return a+(diep/2-a)*2*q if q <= .5 else diep*q


def naar_onder(B, pts):
    """Kapvlak met de zichtbare kant naar de hal."""
    pts = [Vector(q) for q in pts]
    pts = [q for q, r in zip(pts, pts[-1:]+pts[:-1]) if (q-r).length > 1e-4]
    if len(pts) < 3:
        return
    n = sum(((b-a).cross(c-a) for a, b, c in zip(pts, pts[1:], pts[2:])), Vector())
    B.vlak("gewelfkalk", pts if n.z < 0 else pts[::-1])


def vak(B, b, y0, y1, zij):
    """Kapvlakken in een half vak: twee velden langs de gordels, een veld aan de wand en een veld in de kruin."""
    diep, z = y1-y0, b.z
    wand, vlak = b.wanden[zij]
    n = 6 if B.detail == 1 else 10
    qs = [i/(2*n) for i in range(2*n+1)]

    def x(q):
        return wand+(b.kruin-wand)*q

    def muraalkap(v):
        return b.muraal(v, diep, b.g["steek_m"][1])

    for rij, om, doel in ((y0, 1, y1), (y1, -1, y0)):
        # Tussen de gordel en de diagonalen, met regels evenwijdig aan de as van de beuk.
        def rand(q):
            van, naar = (rij, doel) if q <= .5 else (doel, rij)
            v = b.opzij(q, diep) if q <= .5 else diep*(1-q)
            r = abs(b.kruin-x(q))*b.half/abs(b.kruin-wand)
            return Vector((x(q), rij, z+b.gordelkap(rij, r))), Vector((x(q), rij+om*v, z+b.diagonaalkap(q, van, naar)))
        for q, r in zip(qs, qs[1:]):
            (a, c), (d, e) = rand(q), rand(r)
            naar_onder(B, [a, c, (c+e)/2, (a+d)/2])
            naar_onder(B, [(a+d)/2, (c+e)/2, e, d])
        # Van de muraalboog naar de diagonaal, met een strook tot het wandvlak.
        for q, r in zip(qs[:n], qs[1:n+1]):
            pq, pr = b.opzij(q, diep), b.opzij(r, diep)
            a, d = z+muraalkap(pq), z+muraalkap(pr)
            naar_onder(B, [(vlak, rij+om*pq, a), (wand, rij+om*pq, a), (wand, rij+om*pr, d), (vlak, rij+om*pr, d)])
            naar_onder(B, [(wand, rij+om*pq, a), (x(q), rij+om*pq, z+b.diagonaalkap(q, rij, doel)),
                           (x(r), rij+om*pr, z+b.diagonaalkap(r, rij, doel)), (wand, rij+om*pr, d)])

    def kruinveld(q, e):
        """De ruit in de kruin, licht gebold tussen de rozetten. e loopt van de ene diagonaal naar de andere."""
        v = diep*(1-q)+(2*q-1)*diep*e
        h = b.diagonaalkap(q, y1, y0)*(1-e)+b.diagonaalkap(q, y0, y1)*e
        return x(q), y0+v, z+h+b.g["bol_m"]*4*e*(1-e)*(2*q-1)**2

    m = 4 if B.detail == 1 else 6
    for q, r in zip(qs[n:], qs[n+1:]):
        for i in range(m):
            naar_onder(B, [kruinveld(q, i/m), kruinveld(q, (i+1)/m), kruinveld(r, (i+1)/m), kruinveld(r, i/m)])


def lagen(lengte, begin, baksteen, steen, eind):
    """Verdeel een rib in blokken: een natuurstenen aanzet, dan baksteen en natuursteen om en om."""
    vrij = lengte-begin-eind
    n = max(1, round((vrij+steen)/(baksteen+steen)))
    schaal = vrij/(n*(baksteen+steen)-steen)
    uit = [("steen", begin)] if begin else []
    for i in range(n):
        uit += [("rib", baksteen*schaal)]+([("steen", steen*schaal)] if i < n-1 else [])
    return uit+([("steen", eind)] if eind else [])


def rib(B, pad, dwars, profiel, blokken, diep, stukken, rug=(0, 0, 1)):
    """Trek een profiel langs een kromme. Het profiel ligt met de onderkant op de kromme.

    dwars = vaste horizontale richting over de rib, profiel = [(dwars, diepte)] van zij tot zij.
    diep(t) = tot hoe ver de zijkant in de kap steekt, met t van 0 tot 1 langs de rib.
    rug = de kant waar de kap of de wand ligt.
    """
    pad, dwars = [Vector(q) for q in pad], Vector(dwars).normalized()
    langs = [0]
    for a, b in zip(pad, pad[1:]):
        langs.append(langs[-1]+(b-a).length)

    def op(s):
        for i, (a, b) in enumerate(zip(langs, langs[1:])):
            if s <= b or i == len(langs)-2:
                t = (s-a)/(b-a)
                voor = pad[max(0, i-1)]
                na = pad[min(len(pad)-1, i+2)]
                r0, r1 = (pad[i+1]-voor).normalized(), (na-pad[i]).normalized()
                return pad[i].lerp(pad[i+1], t), (r0*(1-t)+r1*t).normalized()

    som = sum((op(langs[-1]*k/8)[1].cross(dwars) for k in range(9)), Vector())
    teken = 1 if som.dot(Vector(rug)) > 0 else -1

    def rand(s):
        plek, richting = op(s)
        buiten = teken*richting.cross(dwars).normalized()
        d = diep(s/langs[-1])
        return [plek+dwars*u+buiten*(d if v is None else v) for u, v in profiel]

    s, vorige = 0, rand(0)
    schaal = langs[-1]/sum(b[1] for b in blokken)
    for mat, lengte in blokken:
        lengte *= schaal
        n = max(1, round(stukken*lengte/.5)) if mat == "rib" else 1
        for i in range(n):
            nu = rand(s+lengte*(i+1)/n)
            v0, v1 = lengte*i/n/LAAG, lengte*(i+1)/n/LAAG
            for j in range(len(profiel)-1):
                pts = [vorige[j], vorige[j+1], nu[j+1], nu[j]]
                # Elke staaf heeft alleen voegen dwars op de rib (F65733).
                uv = [(.05, v0), (.075, v0), (.075, v1), (.05, v1)]
                vlak = Steenlaag(pts[::teken])
                vlak.uv = uv[::teken]
                B.v.append((mat, vlak))
            vorige = nu
        s += lengte


def kantig(breed):
    """Enkele rib met schuine kanten."""
    h, s = breed/2, breed*.24
    return [(-h, None), (-h, s), (-h+s, 0), (h-s, 0), (h, s), (h, None)]


def driestaaf(B, breed):
    """Gordel van drie staven naast elkaar met een groef ertussen; de middelste ligt iets lager (F65733)."""
    r = breed/6
    n = 2 if B.detail == 1 else 3
    uit = [(-breed/2, None)]
    for k, zak in ((-1, .022), (0, 0), (1, .022)):
        for i in range(n+1):
            a = pi*i/n
            uit.append((2*k*r-r*cos(a)*.93, zak+r*(1-sin(a))))
    return uit+[(breed/2, None)]


def ribben(B, b):
    g, z = b.g, b.z
    fijn = 2 if B.detail == 1 else 3
    n = 24 if B.detail == 1 else 36
    staven, enkel = driestaaf(B, g["gordel_m"]), kantig(g["rib_m"])
    bakstenen, stenen = g["gordel_laag_m"], g["rib_laag_m"]
    s_gordel, s_rib = g["steek_m"]
    for zij, om in ((0, 1), (1, -1)):
        wand = b.wanden[zij][0]
        breed = abs(b.kruin-wand)
        kop = zij == b.kop
        voor = g["kopbundel_voor_m" if kop else "bundel_voor_m"]
        for y in b.rijen:
            aanzet = b.maat("aanzet_m", y)
            pad = [(wand+om*voor, y, z+aanzet)]
            for i in range(n+1):
                r = (b.half-voor*b.half/breed)*cos(pi/2*i/n)
                h = b.gordel(y, r)
                if h > aanzet+.02:
                    pad.append((b.kruin-om*r*breed/b.half, y, z+h))
            top = b.rozet(y)-b.gordel(y, 0)
            rib(B, pad, (0, 1, 0), staven, lagen(lengte(pad), g["kopgordelsteen_m"] if kop else .27, *bakstenen, g["gordelsteen_m"]),
                lambda t: s_gordel+.05+(top-s_gordel)*trap(t), fijn)
        for y0, y1 in zip(b.rijen, b.rijen[1:]):
            diep = y1-y0
            for rij, doel, naar in ((y0, y1, 1), (y1, y0, -1)):
                begin = (voor-.06)/breed
                # Voorbij de knop loopt dezelfde rib door naar de rozet.
                console = g["kopknop_m"] if kop else b.m["knop_m"]
                knop = console[1]
                delen = [[], []]
                for i in range(n+1):
                    q = begin+(1-begin)*(1-cos(pi/2*i/n))
                    q = min(q, 1)
                    h = b.diagonaal(q, rij, doel)
                    if h < knop:
                        continue
                    delen[q > .5].append((wand+om*breed*q, rij+naar*b.opzij(q, diep), z+h))
                hart = (wand+om*breed/2, (y0+y1)/2, z+b.diagonaal(.5, rij, doel))
                eerste = delen[0][0]
                laag = [(eerste[0], eerste[1], z+knop)] if eerste[2] > z+knop+.02 else []
                voor_knop, na_knop, bij_rozet = g["ribsteen_m"]
                for pad, voet, eind in ((laag+delen[0]+[hart], .03 if kop else .2, voor_knop), ([hart]+delen[1], na_knop, bij_rozet)):
                    dx, dy = pad[-1][0]-pad[0][0], pad[-1][1]-pad[0][1]
                    rib(B, pad, (-dy, dx, 0), enkel, lagen(lengte(pad), voet, *stenen, eind),
                        lambda t: s_rib+.05, fijn)
                aanzetknop(B, eerste[0], eerste[1], z, console)
            # De muraalboog ligt tegen de wand en rust op de zijpijlers van de bundels.
            half = diep/2-g["bundel_opzij_m"]
            m = 12 if B.detail == 1 else 20
            pad = [(wand, (y0+y1)/2-half*cos(pi*i/m), z+b.muraal(diep/2-half*cos(pi*i/m), diep)) for i in range(m+1)]
            rib(B, pad, (1, 0, 0), enkel, lagen(lengte(pad), .12, *g["muraal_laag_m"], .12), lambda t: s_rib+.04, fijn)
            knop_klein(B, b.kruin-om*breed/2, (y0+y1)/2, z+b.diagonaal(.5, y0, y1), g["kleine_sluitsteen_m"])
    for y in b.rijen:
        if y in (b.rijen[0], b.rijen[-1]):
            # Op 959-3211 een halve rozet tegen de wand; op F33161 is die klein en hangt hij half zo diep.
            knop_klein(B, b.kruin, y, z+b.gordel(y, 0), g["kleine_sluitsteen_m"]*1.15, .64)
        else:
            rozet(B, b.kruin, y, z+b.gordel(y, 0), g["grote_sluitsteen_m"])


def lengte(pad):
    return sum((Vector(b)-Vector(a)).length for a, b in zip(pad, pad[1:]))


def kelk(B, x, y, z, profiel, n):
    """Omwentelingsvorm met lobben: (hoogte, straal, aantal lobben, diepte van de insnijding)."""
    randen = []
    for h, r, lobben, diep in profiel:
        randen.append([Vector((x+w*cos(a), y+w*sin(a), z+h)) for a, w in
                       ((2*pi*i/n, r*(1-diep*(1-cos(lobben*2*pi*i/n))/2)) for i in range(n))])
    for a, b in zip(randen, randen[1:]):
        for i in range(n):
            B.vlak("snijwerk", [a[i-1], a[i], b[i], b[i-1]])
    B.vlak("snijwerk", randen[0][::-1])


def blad(B, x, y, z, hoek, punten, breed):
    """Blad dat tegen de kelk ligt, met de nerf hoger dan de randen: (afstand uit het hart, hoogte), halve breedte per punt."""
    rijen = []
    for (r, h), w in zip(punten, breed):
        rijen.append([Vector((x+q*cos(hoek+k*w/r), y+q*sin(hoek+k*w/r), z+h)) for k, q in ((-1, r-.05), (0, r), (1, r-.05))])
    for a, b in zip(rijen, rijen[1:]):
        for i in (0, 1):
            B.vlak("snijwerk", [a[i], a[i+1], b[i+1], b[i]])


def rozet(B, x, y, z, breed):
    """Grote hangende rozet in de kruin van een gordel: een kelk van loofwerk, een geribde schaal en een holle dop (F65733)."""
    s = breed/.62
    n = 24 if B.detail == 1 else 36
    kelk(B, x, y, z, [(h*s, r*s, k, d) for h, r, k, d in [
        (-.725, .068, 1, 0), (-.745, .085, 1, 0), (-.737, .107, 1, 0), (-.705, .113, 1, 0), (-.68, .097, 1, 0),
        (-.674, .125, 12, .10), (-.654, .19, 12, .16), (-.606, .236, 12, .16), (-.55, .246, 12, .13), (-.50, .204, 12, .12),
        (-.459, .145, 12, .06), (-.435, .135, 1, 0), (-.385, .165, 6, .10), (-.305, .215, 6, .14), (-.24, .235, 6, .10),
        (-.18, .265, 6, .10), (-.08, .32, 6, .12), (0, .345, 12, .08), (.12, .36, 12, .08), (.26, .34, 1, 0)]], n)
    for i in range(6):
        # Twee kransen blad, dicht tegen de kelk; de punten steken iets uit.
        for draai, punten, breedten in (
                (.5, ((.15, -.425), (.205, -.35), (.255, -.27), (.285, -.20), (.265, -.16)), (.03, .085, .125, .10, .02)),
                (0, ((.235, -.24), (.30, -.16), (.355, -.07), (.39, .01), (.37, .05)), (.05, .13, .17, .14, .03))):
            blad(B, x, y, z, (i+draai)*pi/3, [(q*s, h*s) for q, h in punten], [w*s for w in breedten])


def knop_klein(B, x, y, z, breed, diep=1):
    """Kleine knop op de kruising van twee diagonalen: een dichte kelk met loofwerk en een bloem onderaan (F65733, F65729). diep = deel van de hangende lengte."""
    s = breed/.39
    n = 16 if B.detail == 1 else 24
    kelk(B, x, y, z, [(h*s*(diep if h < 0 else 1), r*s, k, d) for h, r, k, d in [
        (-.42, .055, 1, 0), (-.405, .09, 8, .14), (-.365, .115, 8, .16), (-.32, .10, 8, .08),
        (-.295, .14, 8, .14), (-.245, .175, 8, .16), (-.195, .17, 8, .10), (-.135, .16, 8, .06),
        (-.075, .175, 8, .10), (0, .195, 8, .10), (.12, .195, 1, 0)]], n)
    for i in range(4):
        blad(B, x, y, z, (i+.5)*pi/2, [(q*s, h*s*diep) for q, h in ((.15, -.28), (.18, -.21), (.19, -.125), (.20, -.06), (.19, -.03))],
             [w*s for w in (.03, .085, .11, .09, .02)])


def aanzetknop(B, x, y, z, hoogte):
    """Console tussen de middelste pijler en de zijpijler, waar de diagonaal begint: een ronde knop onder een kraag (F65733)."""
    onder, boven = hoogte
    h, n = boven-onder, 6 if B.detail == 1 else 12
    profiel = [(0, .018), (.04, .05), (.2, .076), (.4, .084), (.5, .078), (.52, .098), (.64, .098), (.68, .086), (1, .085)]
    randen = [[Vector((x+r*cos(i*2*pi/n), y+r*sin(i*2*pi/n), z+onder+t*h)) for i in range(n)] for t, r in profiel]
    for a, b in zip(randen, randen[1:]):
        for i in range(n):
            B.vlak("steen", [a[i-1], a[i], b[i], b[i-1]])


def pijler(B, vlak, om, y, breed, uit, onder, top, vak):
    """Pijler van baksteen met lichte blokken tegen het vlak x = vlak; vak = lengte van het eerste blok, baksteen en natuursteen."""
    blokken, h = [("steen", vak[0])], onder+vak[0]
    while h < top-.01:
        d = min(top-h, vak[2 if blokken[-1][0] == "rib" else 1])
        if top-h-d < .15:
            d = top-h                       # geen los reepje onder de rib
        blokken.append(("steen" if blokken[-1][0] == "rib" else "rib", d))
        h += d
    f = breed*.29
    profiel = [(-breed/2, None), (-breed/2, f), (-breed/2+f, 0), (breed/2-f, 0), (breed/2, f), (breed/2, None)]
    rib(B, [(vlak+om*uit, y, onder), (vlak+om*uit, y, top)], (0, 1, 0), profiel, blokken, lambda t: uit, 1, (-om, 0, 0))


def voetblok(B, vlak, om, y, breed, uit, onder, top):
    """Onderste blok van een pijler: beneden vierkant, boven met de schuine kanten van de pijler (F65731)."""
    def rand(h, f):
        return [(vlak+om*d, y+u, h) for u, d in ((-breed/2, 0), (-breed/2, uit-f), (-breed/2+f, uit), (breed/2-f, uit), (breed/2, uit-f), (breed/2, 0))]
    randen = [rand(onder, .003), rand(onder+(top-onder)*.35, .003), rand(top, breed*.29)]
    for a, b in zip(randen, randen[1:]):
        for i in range(5):
            B.vlak("steen", [a[i], a[i+1], b[i+1], b[i]][::om])


def halve_kelk(B, vlak, om, y, z, diep, profiel):
    """Halve omwentelingsvorm tegen het vlak x = vlak: (hoogte, straal), hoogstens diep van de wand af."""
    n = 8
    randen = [[Vector((vlak+om*min(r*1.05, diep)*sin(pi*i/n), y-r*cos(pi*i/n), z+h)) for i in range(n+1)] for h, r in profiel]
    for a, b in zip(randen, randen[1:]):
        for i in range(n):
            B.vlak("snijwerk", [a[i], a[i+1], b[i+1], b[i]][::om])


def wandbundel(B, p, vlak, y, om):
    """Bundel van drie pijlers voor de kopwand, op het gestreepte zuiltje (F65729, F65730).

    Het kapiteel is een afdruk van het kapiteeltje van de zuilen (interieur_detail). Hier alleen het stuk dat het aan de muur sluit.
    """
    g, z = p.data["gewelf"], p.z
    onder, dek, zijkop = g["kopbundel_m"]
    smal, breed = g["kopbundel_breed_m"]
    uit = g["muraalrib_m"][1]+g["kopbundel_voor_m"]
    pijler(B, vlak, om, y, breed, uit, z+dek, z+g["zij"]["aanzet_m"]+.1, g["kopbundel_vak_m"][0])
    for k in (-1, 1):
        pijler(B, vlak, om, y+k*g["bundel_opzij_m"], smal, uit-.105, z+dek, z+zijkop, g["kopbundel_vak_m"][1])
    muur = p.data["kopwanden"]["voor_m"]
    omtrek = [(.11, onder+.03), (.13, onder+.20), (.22, dek-.28), (.32, dek-.23), (.352, dek-.13), (.352, dek)]
    rand = [(k*u, h) for k, rij in ((1, omtrek), (-1, omtrek[::-1])) for u, h in rij]
    a, b = ([(vlak+om*d, y+u, z+h) for u, h in rand] for d in (muur, muur+.03))
    B.vlak("snijwerk", b[::om])
    for q in range(len(rand)):
        B.vlak("snijwerk", [a[q-1], a[q], b[q], b[q-1]][::om])


def hoekbundel(B, p, vlak, om, y, kant, uit, console, top, vakken):
    """Bundel in een hoek: de middelste pijler loopt door tot op de gaanderij, ernaast staat een zijpijler op een console."""
    g, z = p.data["gewelf"], p.z
    smal, breed = g["kopbundel_breed_m"]
    onder, dek, zijkop = console
    voet = p.data["peilen"]["gaanderij_m"]
    if len(vakken) == 3:
        # Onder de eerste steenlaag nog een vak baksteen op een blok (F65730).
        begin, laag = vakken[2]
        pijler(B, vlak, om, y, breed, uit, z+voet, z+laag, (max(.02, begin-voet), 9, 9))
        voet = laag
    pijler(B, vlak, om, y, breed, uit, z+voet, z+top, vakken[0])
    naast = y+kant*g["bundel_opzij_m"]
    if len(vakken) == 3:                    # een vierkant blok met een blad tegen de voorkant, gelijk met de pijler (F65731)
        (blok, *lagen), d, w = vakken[1], uit-.105, smal/2+.015
        voetblok(B, vlak, om, naast, smal, d, z+dek, z+dek+blok)
        pijler(B, vlak, om, naast, smal, d, z+dek+blok-.02, z+zijkop, (.02, *lagen))
        B.doos("snijwerk", vlak, naast-w, z+onder, vlak+om*d, naast+w, z+dek-.025)
        B.doos("snijwerk", vlak, naast-w-.006, z+dek-.025, vlak+om*(d+.012), naast+w+.006, z+dek)
        voor, h = vlak+om*d, dek-.025-onder
        punten = [(u, z+onder+t*h) for u, t in ((0, .06), (.065, .3), (.09, .6), (.05, .86), (0, .92), (-.05, .86), (-.09, .6), (-.065, .3))]
        top_ = (voor+om*.03, naast, z+onder+h*.5)
        for (u, a), (v, b) in zip(punten, punten[1:]+punten[:1]):
            B.vlak("snijwerk", [(voor, naast+u, a), (voor, naast+v, b), top_][::om])
        return
    pijler(B, vlak, om, naast, smal, uit-.105, z+dek, z+zijkop, vakken[1])
    w, d, h = smal/2+.02, uit-.085, dek-onder
    B.doos("snijwerk", vlak, naast-w, z+dek-.06, vlak+om*d, naast+w, z+dek)
    halve_kelk(B, vlak, om, naast, z, d, ((onder, .03), (onder+.12*h, .07), (onder+.3*h, .06), (onder+.7*h, w), (dek-.06, w)))


def beuken(p):
    """De drie beuken met hun kruinlijn en wandlijnen: zuid, midden, noord."""
    g = p.data["gewelf"]
    zuil, kop = g["muraalrib_m"]
    ys = p.rijen
    a, b = p.assen
    arcade = .15                            # halve dikte van de muur boven de zuilen
    muur = p.data["kopwanden"]["vlak_m"]    # het wandvlak van de kopwanden ligt iets voor de schil
    links, rechts = p.l+muur, p.h-muur
    zijrijen = [g["zij_plein_y_m"], *ys[1:]]
    midden = Beuk(p, "midden", (a+b)/2, ((a+zuil, a+arcade), (b-zuil, b-arcade)), [g["ingang_y_m"], *ys])
    west = Beuk(p, "zij", (a+b)/2-g["kruin_x_m"], ((links+kop, links), (a-zuil, a-arcade)), zijrijen, 0)
    oost = Beuk(p, "zij", (a+b)/2+g["kruin_x_m"], ((b+zuil, b+arcade), (rechts-kop, rechts)), zijrijen, 1)
    return west, midden, oost


def kaplijn(p, beuk, y, x):
    """Hoogte van de kap op plaats x boven een van de twee schildribben (rij y)."""
    half = abs(beuk.kruin-beuk.wanden[x > beuk.kruin][0])
    return p.z+beuk.gordelkap(y, min(beuk.half, abs(x-beuk.kruin)*beuk.half/half))


def gewelf(B, p):
    B.kies("gewelf")
    g = p.data["gewelf"]
    kop = g["muraalrib_m"][1]
    ys, z = p.rijen, p.z
    west, midden, oost = beuken(p)
    links, rechts = west.wanden[0][1], oost.wanden[1][1]
    for beuk in (west, midden, oost):
        for y0, y1 in zip(beuk.rijen, beuk.rijen[1:]):
            for zij in (0, 1):
                vak(B, beuk, y0, y1, zij)
        ribben(B, beuk)
        eindveld(B, p, beuk)
    for vlak, om in ((links, 1), (rechts, -1)):
        for y in ys[1:-1]:
            wandbundel(B, p, vlak, y, om)
        for y, kant in ((west.rijen[0], 1), (ys[-1], -1)):
            hoekbundel(B, p, vlak, om, y, kant, kop+g["kopbundel_voor_m"], g["hoekbundel_m"], g["zij"]["aanzet_m"]+.1,
                       ((.20, .59, .20), g["kopbundel_vak_m"][1], g["hoekpijler_m"]))
    # De hoeken bij de ingang: een pijler onder de schildrib en een op een console (F65729).
    for (rib_x, vlak), om in zip(midden.wanden, (1, -1)):
        hoekbundel(B, p, vlak, om, midden.rijen[0], 1, abs(rib_x-vlak)+g["bundel_voor_m"], g["ingangsbundel_m"],
                   midden.m["aanzet_m"]+.1, ((.33, .57, .22), (.12, .67, .22)))


def eindveld(B, p, beuk):
    """Sluit de beuk aan de lange wanden: een muurveld onder de kap en een vlakke zoldering boven de gaanderij."""
    g = p.data["gewelf"]
    n = 10 if B.detail == 1 else 20
    x0, x1 = beuk.wanden[0][1], beuk.wanden[1][1]
    # Aan het perron ligt het wandvlak dieper dan de oude wand (959-3210); de zoldering loopt tot dat vlak.
    perron = p.achter-p.data["wandpijlers"]["perron"]["vlak_m"]
    for y, muur in ((beuk.rijen[0], p.d), (beuk.rijen[-1], perron)):
        # Tussen de zuilenrijen loopt het raam aan het perron hoger door.
        z = p.top if beuk.kop is not None else p.z+p.data["gaanderij"]["midden_perron"]["zoldering_m"]
        def kap(x):
            return kaplijn(p, beuk, y, x)
        xs = [x0+(x1-x0)*i/(2*n) for i in range(2*n+1)]
        if y == g["ingang_y_m"]:
            # Boven de ingang loopt de kap door tot de voorwand met de wijzerplaat.
            for q, r in zip(xs, xs[1:]):
                naar_onder(B, [(q, y, kap(q)), (r, y, kap(r)), (r, p.v, kap(r)), (q, p.v, kap(q))])
            continue
        om = 1 if muur < y else -1          # de kant van het muurveld die naar de beuk kijkt
        for q, r in zip(xs, xs[1:]):
            hq, hr = kap(q), kap(r)
            if max(hq, hr) > z:
                B.vlak("gewelfkalk", [(q, y, z), (q, y, max(z, hq)), (r, y, max(z, hr)), (r, y, z)][::om])
        naar_onder(B, [(x0, y, z), (x1, y, z), (x1, muur, z), (x0, muur, z)])
