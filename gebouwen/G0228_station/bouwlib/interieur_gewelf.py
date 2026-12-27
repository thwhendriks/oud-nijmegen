"""Netgewelf boven de vestibule, naar blad 11 (HUA 959-3211) en F65733.

Elke beuk heeft één grote welving. De gordels springen van bundel naar bundel en dragen in hun kruin de grote
rozetten. De diagonale ribben lopen van een bundel naar de rozet op de volgende gordel; waar twee diagonalen
elkaar kruisen hangt een kleine knop. Langs de wanden sluiten halfronde muraalbogen elk vak af.
Er loopt geen rib in de lengte door de rozetten. Hoogten in [gewelf] zijn meters boven de vloer.
"""
from math import atan2, cos, hypot, pi, sin, sqrt
from mathutils import Vector
from .interieur_detail import VOEGVRIJ, Steenlaag, verspring

LAAG = .067                                 # hoogte van een laag baksteen met voeg; het voegbeeld telt er acht
KNOP = .39, .47                             # breedte van de sluitring en hangende lengte van gewelfknop() in beelden/rozet.py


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

    def muraal(self, v, y0, y1, om=0):
        """Onderkant van de muraalboog op afstand v van de rij, in het vak van y0 tot y1. Het vak bij de ingang is breder."""
        geboorte, kruin = self.maat("muraal_m", y0)
        diep = y1-y0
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
        return b.muraal(v, y0, y1, b.g["steek_m"][1])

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


def verband(profiel, breed=.64):
    """Plaats van elke strook van het profiel in het voegbeeld, met de staande voegen gelijk verdeeld om het hart."""
    return [(.125+a/breed, .125+b/breed) for (a, _), (b, _) in zip(profiel, profiel[1:])]


def rib(B, pad, dwars, profiel, blokken, diep, stukken, rug=(0, 0, 1), voegen=None):
    """Trek een profiel langs een kromme. Het profiel ligt met de onderkant op de kromme.

    dwars = vaste horizontale richting over de rib, profiel = [(dwars, diepte)] van zij tot zij, of een functie die het
    profiel en de voegen op s meter langs de rib geeft.
    blokken = [(materiaal, lengte)] of [(materiaal, lengte, stukken)].
    diep(t) = tot hoe ver de zijkant in de kap steekt, met t van 0 tot 1 langs de rib.
    rug = de kant waar de kap of de wand ligt.
    voegen = zie verband(); zonder voegen heeft de rib alleen voegen dwars op de lengte (F65733).
    """
    vorm = profiel if callable(profiel) else lambda s: (profiel, voegen)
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
        return [plek+dwars*u+buiten*(d if v is None else v) for u, v in vorm(s)[0]]

    s, vorige = 0, rand(0)
    schaal = langs[-1]/sum(b[1] for b in blokken)
    for mat, lengte, *deel in blokken:
        lengte *= schaal
        n = deel[0] if deel else max(1, round(stukken*lengte/.5)) if mat == "rib" else 1
        rijen = max(1, round(lengte/LAAG))/8    # elk vak begint en eindigt met een hele laag
        naden = vorm(s+lengte/2)[1]
        du, dv = verspring(op(s+lengte/2)[0])
        for i in range(n):
            nu = rand(s+lengte*(i+1)/n)
            v0, v1 = rijen*i/n, rijen*(i+1)/n
            for j in range(len(nu)-1):
                pts = [vorige[j], vorige[j+1], nu[j+1], nu[j]]
                a, b = (q+du for q in (naden[j] if naden else VOEGVRIJ))
                uv = [(a, v0+dv), (b, v0+dv), (b, v1+dv), (a, v1+dv)]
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
    """Gordel van drie staven met smalle groeven ertussen: de middelste voorop, de andere schuin op de hoeken (F65733)."""
    if B.detail == 1:
        half = [(.050, .004), (.0645, .034), (.078, .020), (.1315, .074)]
    else:
        half = [(.035, 0), (.052, .008), (.0645, .034), (.076, .020), (.101, .028), (.122, .049), (.1315, .076), (.127, .082), (.1315, .088)]
    half = [(u*breed/.263, v) for u, v in half]+[(breed/2, None)]
    return [(-u, v) for u, v in half[::-1]]+half


def gordelvorm(B, g, begin, eind):
    """De gordel begint als de pijler en gaat in het stenen blok tussen begin en eind over in drie staven (F65733)."""
    staaf, breed, schuin = driestaaf(B, g["gordel_m"]), g["pijler_m"], g["schuin_m"]
    k = breed/g["gordel_m"]
    # Dezelfde punten op de doorsnede van de pijler; wat bij de staaf op de zijkant ligt, ligt dat hier ook.
    voet = [(u*k, None) if v is None else ((breed/2 if u > 0 else -breed/2), schuin+v-.07) if v > .07 else
            (u*k, max(0, abs(u*k)-breed/2+schuin)) for u, v in staaf]
    # Om de laag een staande voeg in het hart van de middelste staaf; de andere vallen in de groeven.
    los = [q if max(abs(a[0]), abs(b[0])) < breed/4 else (.05, .075) for q, a, b in zip(verband(staaf, .736), staaf, staaf[1:])]
    vast = verband(voet)

    def vorm(s):
        w = trap((s-begin)/(eind-begin))
        return [(a+(c-a)*w, None if b is None else b+(d-b)*w) for (a, b), (c, d) in zip(voet, staaf)], los if w > .5 else vast
    return vorm


def tot(pad, z):
    """Lengte langs het pad tot de hoogte z."""
    s = 0
    for a, b in zip(pad, pad[1:]):
        d = lengte([a, b])
        if b[2] >= z:
            return s+d*(z-a[2])/(b[2]-a[2])
        s += d
    return s


def ribben(B, b):
    g, z = b.g, b.z
    fijn = 2 if B.detail == 1 else 3
    gesneden = B.rijk and B.detail != 1         # dan zijn de rozetten en de knoppen afdrukken, zie knoppen()
    n = 24 if B.detail == 1 else 36
    enkel = kantig(g["rib_m"])
    bakstenen, stenen = g["gordel_laag_m"], g["rib_laag_m"]
    s_gordel, s_rib = g["steek_m"]
    for zij, om in ((0, 1), (1, -1)):
        wand = b.wanden[zij][0]
        breed = abs(b.kruin-wand)
        kop = zij == b.kop
        voor = g["kopbundel_voor_m" if kop else "bundel_voor_m"]
        dik = voor+abs(wand-b.wanden[zij][1])   # de pijler sluit tot de muur
        for y in b.rijen:
            aanzet = b.maat("aanzet_m", y)
            pad = [(wand+om*voor, y, z+aanzet)]
            for i in range(n+1):
                r = (b.half-voor*b.half/breed)*cos(pi/2*i/n)
                h = b.gordel(y, r)
                if h > aanzet+.02:
                    pad.append((b.kruin-om*r*breed/b.half, y, z+h))
            top = b.rozet(y)-b.gordel(y, 0)
            # Onder het aanzetblok is de rib nog de middelste pijler van de bundel, die al met de kromme mee naar voren buigt.
            heel = lengte(pad)
            s0, s1 = (tot(pad, z+h) for h in b.m["aanzetblok_m"])
            half = s0+.55*(s1-s0)               # de groeven beginnen pas boven in het blok
            rib(B, pad, (0, 1, 0), gordelvorm(B, g, half, s1-.01),
                [("rib", s0), ("steen", half-s0), ("steen", s1-half, 3)]+lagen(heel-s1, 0, *bakstenen, g["gordelsteen_m"]),
                lambda t: max(dik*(1-trap((t*heel-s0)/.3)), s_gordel+.05+(top-s_gordel)*trap(t)), fijn)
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
                for pad, voet, eind in ((laag+delen[0]+[hart], .03, voor_knop), ([hart]+delen[1], na_knop, bij_rozet)):
                    dx, dy = pad[-1][0]-pad[0][0], pad[-1][1]-pad[0][1]
                    rib(B, pad, (-dy, dx, 0), enkel, lagen(lengte(pad), voet, *stenen, eind),
                        lambda t: s_rib+.05, fijn)
                aanzetknop(B, eerste[0], eerste[1], z, console)
            # De muraalboog ligt tegen de wand en rust op de zijpijlers van de bundels.
            half = diep/2-g["bundel_opzij_m"]
            m = 12 if B.detail == 1 else 20
            pad = [(wand, (y0+y1)/2-half*cos(pi*i/m), z+b.muraal(diep/2-half*cos(pi*i/m), y0, y1)) for i in range(m+1)]
            rib(B, pad, (1, 0, 0), enkel, lagen(lengte(pad), .12, *g["muraal_laag_m"], .12), lambda t: s_rib+.04, fijn)
            if not gesneden:
                knop_klein(B, b.kruin-om*breed/2, (y0+y1)/2, z+b.diagonaal(.5, y0, y1), g["kleine_sluitsteen_m"])
    for y in () if gesneden else b.rijen:
        if y in (b.rijen[0], b.rijen[-1]):
            # Op 959-3211 een halve rozet tegen de wand; op F33161 is die klein en hangt hij half zo diep.
            knop_klein(B, b.kruin, y, z+b.gordel(y, 0), g["kleine_sluitsteen_m"]*1.15, .64)
        else:
            rozet(B, b.kruin, y, z+b.gordel(y, 0), g["grote_sluitsteen_m"])


def knoppen(p):
    """Plaats en schaal van de gesneden rozetten, en van de kleine knoppen. De vormen staan in beelden/rozet.py."""
    breed, diep = p.data["gewelf"]["eindknop_m"]
    heel, laag = (1, 1, 1), (breed/KNOP[0], breed/KNOP[0], diep/KNOP[1])
    rozetten, klein = [], []
    for b in beuken(p):
        for y in b.rijen:
            plek = b.kruin, y, b.z+b.gordel(y, 0)
            if y in (b.rijen[0], b.rijen[-1]):              # tegen de lange wanden hangt geen rozet maar een lage knop, zie ribben()
                klein.append((plek, laag))
            else:
                rozetten.append((plek, heel))
        for wand, _ in b.wanden:
            for y0, y1 in zip(b.rijen, b.rijen[1:]):
                klein.append((((b.kruin+wand)/2, (y0+y1)/2, b.z+b.diagonaal(.5, y0, y1)), heel))
    return rozetten, klein


def lengte(pad):
    return sum((Vector(b)-Vector(a)).length for a, b in zip(pad, pad[1:]))


def kelk(B, x, y, z, profiel, n, stof="snijwerk"):
    """Omwentelingsvorm met lobben: (hoogte, straal, aantal lobben, diepte van de insnijding)."""
    randen = []
    for h, r, lobben, diep in profiel:
        randen.append([Vector((x+w*cos(a), y+w*sin(a), z+h)) for a, w in
                       ((2*pi*i/n, r*(1-diep*(1-cos(lobben*2*pi*i/n))/2)) for i in range(n))])
    for a, b in zip(randen, randen[1:]):
        for i in range(n):
            B.vlak(stof, [a[i-1], a[i], b[i], b[i-1]])
    B.vlak(stof, randen[0][::-1])


def blad(B, x, y, z, hoek, punten, breed, stof="snijwerk"):
    """Blad dat tegen de kelk ligt, met de nerf hoger dan de randen: (afstand uit het hart, hoogte), halve breedte per punt."""
    rijen = []
    for (r, h), w in zip(punten, breed):
        rijen.append([Vector((x+q*cos(hoek+k*w/r), y+q*sin(hoek+k*w/r), z+h)) for k, q in ((-1, r-.05), (0, r), (1, r-.05))])
    for a, b in zip(rijen, rijen[1:]):
        for i in (0, 1):
            B.vlak(stof, [a[i], a[i+1], b[i+1], b[i]])


def rozet(B, x, y, z, breed):
    """Grote hangende rozet in de kruin van een gordel: een kelk van loofwerk, een geribde schaal en een holle dop, van de steen van de ribben (F65733)."""
    s = breed/.62
    n = 24 if B.detail == 1 else 36
    kelk(B, x, y, z, [(h*s, r*s, k, d) for h, r, k, d in [
        (-.725, .068, 1, 0), (-.745, .085, 1, 0), (-.737, .107, 1, 0), (-.705, .113, 1, 0), (-.68, .097, 1, 0),
        (-.674, .125, 12, .10), (-.654, .19, 12, .16), (-.606, .236, 12, .16), (-.55, .246, 12, .13), (-.50, .204, 12, .12),
        (-.459, .145, 12, .06), (-.435, .135, 1, 0), (-.385, .165, 6, .10), (-.305, .215, 6, .14), (-.24, .235, 6, .10),
        (-.18, .265, 6, .10), (-.08, .32, 6, .12), (0, .345, 12, .08), (.12, .36, 12, .08), (.26, .34, 1, 0)]], n, "steen")
    for i in range(6):
        # Twee kransen blad, dicht tegen de kelk; de punten steken iets uit.
        for draai, punten, breedten in (
                (.5, ((.15, -.425), (.205, -.35), (.255, -.27), (.285, -.20), (.265, -.16)), (.03, .085, .125, .10, .02)),
                (0, ((.235, -.24), (.30, -.16), (.355, -.07), (.39, .01), (.37, .05)), (.05, .13, .17, .14, .03))):
            blad(B, x, y, z, (i+draai)*pi/3, [(q*s, h*s) for q, h in punten], [w*s for w in breedten], "steen")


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
    """Console tussen de middelste pijler en de zijpijler, waar de diagonaal begint: een geribde bol onder een achtkante kraag (F65733)."""
    onder, boven = hoogte
    vlak = 1-cos(pi/8)                          # zoveel ligt het hart van een achtkante zijde terug
    kelk(B, x, y, z+onder, [(t*(boven-onder), r, 8, diep) for t, r, diep in [
        (0, .020, 0), (.04, .042, .10), (.12, .064, .14), (.25, .080, .14), (.33, .077, .12), (.365, .060, vlak), (.40, .066, vlak),
        (.50, .080, vlak), (.58, .091, vlak), (.62, .089, vlak), (.635, .080, vlak), (1, .078, vlak)]], 8 if B.detail == 1 else 16, "steen")


def pijler(B, vlak, om, y, breed, uit, hoogten, schuin, kanten=(1, 1), voet=True):
    """Pijler tegen het vlak x = vlak: een stenen blok, daarna baksteen en natuursteen om en om tussen de hoogten.

    kanten = welke zijden (lage y, hoge y) een schuine kant hebben. voet = het onderste blok loopt van vierkant naar schuin.
    """
    a, b = (max(.003, schuin*k) for k in kanten)
    links = [(-breed/2, None), (-breed/2, a), (-breed/2+a, 0)]
    profiel = links+[(breed/2-b, 0), (breed/2, b), (breed/2, None)]
    if voet:
        def rand(h, f, g):
            return [(vlak+om*d, y+u, h) for u, d in ((-breed/2, 0), (-breed/2, uit-f), (-breed/2+f, uit), (breed/2-g, uit), (breed/2, uit-g), (breed/2, 0))]
        h0, h1 = hoogten[:2]
        randen = [rand(h0, .003, .003), rand(h0+(h1-h0)*.6, .003, .003), rand(h1, a, b)]
        for p, q in zip(randen, randen[1:]):
            for i in range(5):
                B.vlak("steen", [p[i], p[i+1], q[i+1], q[i]][::om])
        hoogten = hoogten[1:]
    blokken = [("rib" if i % 2 != voet else "steen", h-g) for i, (g, h) in enumerate(zip(hoogten, hoogten[1:]))]
    rib(B, [(vlak+om*uit, y, hoogten[0]), (vlak+om*uit, y, hoogten[-1])], (0, 1, 0), profiel, blokken,
        lambda t: uit, 1, (-om, 0, 0), verband(profiel))


def loofwerk(B, hoeken, kant, diep, n):
    """Gesneden vlak: een rozet in het midden met bladen eromheen, als reliëf op een vierhoek (links onder, rechts onder, rechts boven, links boven)."""
    a, b, c, d = (Vector(q) for q in hoeken)
    uit = (b-a).cross(d-a).normalized()
    if uit.dot(Vector(kant)) < 0:
        a, b, c, d, uit = b, a, d, c, -uit

    def hoog(u, v):
        r, w = hypot(u, v), atan2(v, u)
        if r < .45:
            f = .35+.65*sqrt(1-(r/.45)**2)*(.75+.25*cos(6*w))
        else:
            f = .8*abs(cos(4*w))**.7*max(0, sin(pi*min(1, (r-.45)/.95)))
        return diep*f*min(1, 7*(1-max(abs(u), abs(v))))
    net = [[(a.lerp(b, i/n)).lerp(d.lerp(c, i/n), j/n)+uit*hoog(2*i/n-1, 2*j/n-1) for i in range(n+1)] for j in range(n+1)]
    for p, q in zip(net, net[1:]):
        for i in range(n):
            B.vlak("snijwerk", [p[i], p[i+1], q[i+1], q[i]])


def bladconsole(B, vlak, om, y, half, uit, onder, dek):
    """Console onder een zijpijler: een smalle dekplaat op een gesneden blok dat naar onderen terugloopt naar de muur (F65730, F65729, F65731)."""
    plaat = dek-.03
    B.doos("steen", vlak, y-half-.008, plaat, vlak+om*(uit+.014), y+half+.008, dek)
    n = 1 if B.detail == 1 else 14
    b, d, w, e = half-.012, uit-.012, half*.88, uit*.62     # halve breedte en diepte, boven en onder
    laag = [Vector((vlak+om*x, y+u, onder)) for x, u in ((0, -w), (e, -w), (e, w), (0, w))]
    hoog = [Vector((vlak+om*x, y+u, plaat)) for x, u in ((0, -b), (d, -b), (d, b), (0, b))]
    B.vlak("snijwerk", laag[::om])
    for i, kant in enumerate(((0, -1, 0), (om, 0, 0), (0, 1, 0))):
        loofwerk(B, (laag[i], laag[i+1], hoog[i+1], hoog[i]), kant, .036 if i == 1 else .024, n)


def wandbundel(B, p, vlak, y, om):
    """Bundel van drie pijlers voor de kopwand, op het gestreepte zuiltje (F65729, F65730).

    Het kapiteel is een afdruk van het kapiteeltje van de zuilen (interieur_detail). Hier alleen het stuk dat het aan de muur sluit.
    """
    g, z = p.data["gewelf"], p.z
    from .beelden.ribkapiteel import RUG          # pas hier: het gereedschap staat bij het perron, en dat haalt zijn lampen weer uit de hal
    dek, zijkop = g["kopbundel_m"]
    uit = g["muraalrib_m"][1]+g["kopbundel_voor_m"]
    midden, zij = ([z+dek, z+blok, *(z+h for h in g["zij"][naam][2:])]
                   for blok, naam in zip(g["kopblok_m"], ("pijler_lagen_m", "zijpijler_lagen_m")))
    pijler(B, vlak, om, y, g["pijler_m"], uit, midden, g["schuin_m"])
    for k in (-1, 1):
        pijler(B, vlak, om, y+k*g["bundel_opzij_m"], g["zijpijler_m"], uit-g["terug_m"][1], [*zij, z+zijkop], g["schuin_m"], (k < 0, k > 0))
    muur = p.data["kopwanden"]["voor_m"]
    omtrek = [(u, dek+h) for u, h in RUG]
    rand = [(k*u, h) for k, rij in ((1, omtrek), (-1, omtrek[::-1])) for u, h in rij]
    a, b = ([(vlak+om*d, y+u, z+h) for u, h in rand] for d in (muur, muur+.03))
    B.vlak("snijwerk", b[::om])
    for q in range(len(rand)):
        B.vlak("snijwerk", [a[q-1], a[q], b[q], b[q-1]][::om])


def hoekbundel(B, p, vlak, om, y, kant, uit, terug, console, lagen, wand=0, zij=None):
    """Bundel in een hoek: de middelste pijler loopt door tot op de gaanderij, ernaast staat een zijpijler op een console.

    lagen = hoogten van de middelste pijler vanaf de gaanderij en van de zijpijler vanaf de console.
    wand = zoveel ligt het zichtbare wandvlak voor het vlak: daar zit de console tegenaan.
    zij = afstand van de zijpijler tot de middelste en zijn breedte, als die afwijken.
    """
    g, z = p.data["gewelf"], p.z
    schuin, (opzij, smal) = g["schuin_m"], zij or (g["bundel_opzij_m"], g["zijpijler_m"])
    onder, dek, zijkop = console
    pijler(B, vlak, om, y, g["pijler_m"], uit, [z+h for h in (p.data["peilen"]["gaanderij_m"], *lagen[0])], schuin, voet=False)
    naast, d = y+kant*opzij, uit-terug
    pijler(B, vlak, om, naast, smal, d, [z+h for h in (dek, *lagen[1], zijkop)], schuin, (kant < 0, kant > 0))
    bladconsole(B, vlak+om*wand, om, naast, smal/2+.025, d-wand, z+onder, z+dek)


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
            hoekbundel(B, p, vlak, om, y, kant, kop+g["kopbundel_voor_m"], g["terug_m"][1], g["hoekbundel_m"], g["hoekpijler_m"])
    # De hoeken bij de ingang: een pijler onder de schildrib en een op een console (F65729).
    for (rib_x, vlak), om in zip(midden.wanden, (1, -1)):
        hoekbundel(B, p, vlak, om, midden.rijen[0], 1, abs(rib_x-vlak)+g["bundel_voor_m"], g["terug_m"][0],
                   g["ingangsbundel_m"], g["ingangspijler_m"], abs(vlak)-p.wangen[1], g["ingang_zijpijler_m"])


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
