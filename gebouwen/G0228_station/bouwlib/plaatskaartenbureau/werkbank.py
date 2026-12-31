"""B1-05 · Werkbank achter de zeven loketten, aan de personeelskant.

HUA 959-3210, blad 10, uitsnede (3100,2350)–(4800,3250). De dubbele lijn
achter de bakjes volgt vijf rechte werkplekken, twee schuine en twee korte
zijstukken. Recht 77 à 78 px tot hart glas (118 px/m, dieptefactor 0,975).
Beide kanten gemiddeld, de noordhoek is het best leesbaar. Planvorm B.
Koppel aan de gebouwde pui en de bestaande zijposten, niet aan de gevel.

Het zicht op deze kant ontbreekt in Nijmegen. Hoogte, onderstel, details
en losse inrichting C. HUA 163325 (Amsterdam CS) toont een werkblad lager
dan het doorgeefblad, een zijrek met verticale vakken en een open boek.
Instelling loketten.werkbank_inrichting schakelt de vergelijking uit.
"""
from math import cos, pi, sin
from .kast import HOUT, POSTEN, ACHTER
from .loketopeningen import KOZIJN, ROND, RECHT

DIEP = .640                       # 77,5 / 118 × 0,975
HELFT_RECHT = 3.620               # uiteinden van de rechte rand bij X 3540 en 4395
ZIJ = 4.425                       # X 3448 en 4491
KNIK = 1.460                      # begin van de zijkant, Y circa 2595
DIK = .045                        # C, als het buitenblad
SPRONG = .075                     # C, lager dan de bovenkant van het marmer
BESLAG = "beslag"


def omtrek(h, fijn, insprong=0):
    """Eén doorlopend blad. De binnenrand loopt in verstek en rondt af bij de deur."""
    x0, y0 = h.st.x, h.y
    e = insprong
    einde = POSTEN[1][0]+.040-y0
    buiten = (h.assen[1]-h.assen[0])/2-.113
    n, m = (16, 8) if fijn else (8, 3)
    r = h.st.r+ACHTER-.007
    # Achter de borstwering. De uitsparing om het dwarsschot volgt kast.dwarsschot.
    kant = [(h.st.half+r*sin(t), h.st.r-r*cos(t)) for t in (j*pi/2/n for j in range(n+1))]
    kant.extend([(r+h.st.half, 1.039), (4.289, 1.039), (4.289, 1.221),
                 (4.795, 1.221), (4.895, 1.355), (buiten, 1.355), (buiten, einde-e)])
    # De dubbele lijn eindigt aan de kant van de eerste deurpost in een kleine ronding.
    kant.extend((ZIJ+.072-(.072-e)*sin(t), einde-.072+(.072-e)*cos(t))
                for t in (j*pi/2/m for j in range(m+1)))
    kant.extend([(ZIJ+e, KNIK-.4142*e), (HELFT_RECHT+.4142*e, DIEP-e)])
    return [(x0+x, y0+y) for x, y in kant] + [(x0-x, y0+y) for x, y in reversed(kant)]


def lagen(B, mat, ringen):
    """Gesloten lichaam door doorsneden met dezelfde puntvolgorde, van onder naar boven."""
    B.vlak(mat, ringen[0][::-1])
    for a, b in zip(ringen, ringen[1:]):
        for i in range(len(a)):
            B.vlak(mat, [a[i-1], a[i], b[i], b[i-1]])
    B.vlak(mat, ringen[-1])


def blad(B, h, z, fijn):
    # Afgeplatte kraal aan de greepzijde. Geen tweede bovenblad onder het marmer.
    profiel = [(-DIK, .006), (-.040, .001), (-.036, 0), (-.011, 0),
               (-.007, .001), (-.003, .004), (0, .011)] if fijn else [(-DIK, 0), (-.009, 0), (0, .009)]
    lagen(B, HOUT, [[(x, y, z+dz) for x, y in omtrek(h, fijn, e)] for dz, e in profiel])


def poot(B, x, y, vloer, hoog, fijn):
    """Vierkante voet, gestopte velling, verjongde schacht en kopblok met uitspringend bandje."""
    reeks = [(0, .043, .003), (.075, .043, .003), (.084, .036, .004),
             (.115, .036, .004), (.140, .035, .012), (.715, .041, .012),
             (.740, .041, .002), (.755, .046, .003), (.769, .046, .003),
             (.778, .042, .002), (hoog-vloer, .042, .002)]
    if not fijn:
        reeks = [reeks[i] for i in (0, 1, 4, 5, 6, 10)]
    def ring(dz, r, c):
        q = r-c
        return [(x+a, y+b, vloer+dz) for a, b in
                ((-q,-r), (q,-r), (r,-q), (r,q), (q,r), (-q,r), (-r,q), (-r,-q))]
    lagen(B, HOUT, [ring(*m) for m in reeks])


def lade(B, x, y, z, fijn):
    """Ondiepe lade onder het werkblad. Het blad boven de knieën blijft vrij."""
    # De romp is smaller dan het voorbord. Voorbord met terugliggende lijst.
    B.doos(HOUT, x-.340, y-.425, z-.128, x+.340, y, z)
    B.doos(HOUT, x-.357, y, z-.133, x+.357, y+.018, z-.006)
    if fijn:
        for s in (-1, 1):
            B.doos(HOUT, x+s*.339, y+.018, z-.118, x+s*.332, y+.024, z-.021)
        for t in (-.118, -.028):
            B.doos(HOUT, x-.332, y+.018, z+t, x+.332, y+.024, z+t+.007)
    # Gebogen greep, aan de romp verbonden via twee rozetten.
    for s in (-1, 1):
        a = x+s*.071
        B.staaf(BESLAG, (a,y+.018,z-.070), (a,y+.026,z-.070), .016, 12 if fijn else 5)
    pts = [(x+u, y+v, z-.070) for u, v in
           ((-.071,.024), (-.071,.046), (-.065,.054), (-.056,.057),
            (.056,.057), (.065,.054), (.071,.046), (.071,.024))]
    if not fijn:
        pts = [pts[i] for i in (0, 2, 5, 7)]
    for a, b in zip(pts, pts[1:]):
        B.staaf(BESLAG, a, b, .006, 8 if fijn else 4)


def onderstel(B, h, z, fijn):
    x0, y, onder = h.st.x, h.y, z-DIK
    # Twee stijlen en een bovenregel per penant, vrij van alle zeven plaatsen.
    for u in h.grenzen[1:-1]:
        # Zet de eindjukken 85 mm naar het midden. Zo houden ook de hoekloketten
        # een vrije strook van 60 cm tot onder de bank.
        x = x0+u*(1-.085/h.st.half) if abs(u) == h.st.half else x0+u
        for d in (.097, DIEP-.088):
            poot(B, x, y+d, h.z, onder, fijn)
        B.doos(HOUT, x-.024, y+.139, onder-.112, x+.024, y+DIEP-.130, onder)
    # Aparte dragers bij beide uitbouwen, buiten de schuine werkplekken.
    for s in (-1, 1):
        x = x0+s*(ZIJ+.095)
        for d in (KNIK+.035, POSTEN[1][0]-y-.055):
            poot(B, x, y+d, h.z, onder, fijn)
        B.doos(HOUT, x-.023, y+KNIK+.077, onder-.098, x+.023, POSTEN[1][0]-.097, onder)
    for _, _, u in list(h.vakken())[1:-1]:
        lade(B, x0+u, y+DIEP-.066, onder, fijn)


def baksteunen(B, h, z, fijn):
    """Eiken klossen onder de zeven marmeren bakjes. C voor profiel en materiaal.

    De halve cirkel en verdeling moeten exact aansluiten op loketopeningen.bakjes.
    De bovenste kop van de klos dicht ook de eerder open onderkant van de kom.
    """
    n = 8 if B.detail == 1 else 14
    boven = h.blad-.020
    profiel = [(z,.006), (z+.007,.006), (z+.015,.014), (boven-.012,.014),
               (boven-.005,.005), (boven,0)] if fijn else [(z,.008), (boven,0)]
    for _, _, u in h.vakken():
        x,y,_ = h.st.p(u,0)
        nx,ny,_ = h.st.p(u,0,1)-h.st.p(u,0)
        ringen = []
        for hoogte, e in profiel:
            r = ROND-e
            rand = [(r,KOZIJN)] + [(r*cos(pi*j/n), RECHT-r*sin(pi*j/n)) for j in range(n+1)] + [(-r,KOZIJN)]
            ringen.append([(x-ny*a+nx*d, y+nx*a+ny*d, hoogte) for a,d in rand])
        lagen(B, HOUT, ringen)


def kaartenrek(B, x, y, z, fijn, nr):
    """Kleine vakken loodrecht op het front. Het grijpvlak wijst naar de lokettist.

    De grote Amsterdamse kast zou te veel glas afdekken. Deze korte varianten
    blijven bij de vier middelste penanten. Geen verzonnen bestemmingen.
    """
    rijen, kolommen, stap, maat = 6, 11, .073, .040
    lengte, top = kolommen*maat, z+.032+rijen*stap
    # Rug en de twee eiken stijlen, met een plint en overstekend dek.
    B.doos(HOUT, x-.056, y-.018, z, x-.042, y+lengte+.018, top)
    B.doos("inkt", x-.042, y, z+.032, x+.044, y+lengte, top)
    for a in (y-.018, y+lengte):
        B.doos(HOUT, x-.042, a, z+.032, x+.066, a+.018, top)
    B.doos(HOUT, x-.042, y-.018, z, x+.069, y+lengte+.018, z+.032)
    B.doos(HOUT, x-.063, y-.024, top, x+.072, y+lengte+.024, top+.017)
    if fijn:
        B.doos(HOUT, x-.058, y-.021, top+.017, x+.068, y+lengte+.021, top+.024)
    for i in range(rijen):
        t = z+.032+stap*i
        B.doos(BESLAG, x+.044, y, t, x+.068, y+lengte, t+.006)
        for j in range(kolommen):
            # Een paar lege vakjes laten de donkere rug zien. De ondiepe greep zit onderin.
            k = i*kolommen+j+7*nr
            a = y+(j+.5)*maat
            if fijn:
                B.doos(HOUT, x+.044, a+.018, t+.006, x+.063, a+.021, t+stap)
            if k % 29 == 0:
                continue
            d = x+.059+.001*(k % 4)
            l, b, hoog = .018, t+.007, t+.070
            mat = "papier" if k % 11 in (3, 5) else "loketluik"
            if fijn:
                B.vlak(mat, [(d, a+u, v) for u, v in
                        ((-l,b),(-.009,b),(-.007,b+.007),(0,b+.010),(.007,b+.007),(.009,b),
                         (l,b),(l,hoog),(-l,hoog))])
                # Smalle omgezette klem aan de bovenzijde.
                B.doos(BESLAG, d, a-.005, hoog-.011, d+.001, a+.005, hoog)
            else:
                B.vlak(mat, [(d,a-l,b), (d,a+l,b), (d,a+l,hoog), (d,a-l,hoog)])


def kasboek(B, x, y, z, fijn):
    """Open boek met geknikte rug, oplopende bladzijden en iets uitstekend omslag."""
    B.doos("inkt", x-.236, y-.148, z, x+.236, y+.148, z+.006)
    for s in (-1, 1):
        profiel = [(.002,.021),(.015,.032),(.044,.039),(.12,.040),(.218,.035),(.224,.033)]
        if not fijn:
            profiel = profiel[::2]
        rand = [(s*u, dz) for u,dz in profiel][::s]
        punten = [(rand[0][0],.006), (rand[-1][0],.006)] + rand[::-1]
        lagen_y = [[(x+u, y+d, z+dz) for u,dz in punten] for d in (.138, -.138)]
        lagen(B, "papier", lagen_y)
        if fijn:
            for a, b in zip(rand, rand[1:]):
                for i in range(10):
                    v = y-.108+i*.024
                    B.vlak("loketluik", [(x+u, v+q, z+dz+.0004)
                           for (u,dz),q in ((a,0), (b,0), (b,.001), (a,.001))])


def bouw(B, h):
    fijn = B.detail != 1 and B.rijk
    z = h.blad-SPRONG
    blad(B, h, z, fijn)
    onderstel(B, h, z, fijn)
    baksteunen(B, h, z, fijn)
    if h.g.get("werkbank_inrichting", False):
        for nr,u in enumerate(h.grenzen[2:-2]):
            kaartenrek(B, h.st.x+u, h.y+.103, z, fijn, nr)
        kasboek(B, h.st.x, h.y+.442, z, fijn)
