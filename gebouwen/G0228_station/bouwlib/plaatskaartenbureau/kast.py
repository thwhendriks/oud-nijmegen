"""B1.7.3 Kast en betimmering: penanten, stijlen, panelen, lijsten en zijschotten.

Plattegrond HUA 959-3210, hoogten en profielen F65730, F65731 en ZN36252. Alle hoogten zijn in meters
boven de vloer, d is de afstand vóór het hart van de pui. Bron en betrouwbaarheid per maat staan in het
dossier B1.7.3_kast.md.
"""
from math import cos, pi, sin
from mathutils import Vector
from ..geo import Stelsel

HOUT = "eiken_bureau"

# Plattegrond (959-3210), afstanden vanaf het hart van een penant of loket.
PLAAT, PILASTER = .155, .040                # halve breedte van penant en pilaster
STIJL, BREED = .218, .086                   # hart en breedte van de stijlen naast het loket
EINDSTIJL = .155                            # stijl tegen het dwarsschot
VOOR, ACHTER, NEUS = .045, -.010, .130      # voorkant en achterkant van de pui, voorkant van de pilaster
GLAS = -.035

# Hoogten.
PLINT, ONDERPANEEL, PLANK, PANEEL = .07, (.11, .275), (.375, .405), (.545, .885)
REGEL, TUSSEN, KOP = 1.20, (1.545, 1.595), 2.555
FRIES = 2.68
KROON = FRIES+.219                          # bovenkant van de kroonlijst


def bouw(B, h):
    fijn = B.detail != 1
    kroonlijst(B, h, fijn)
    vakken = list(indeling(h))
    for a, b, stijlen, lichten in vakken:
        pui(B, h, a, b, stijlen, lichten, fijn)
        borstwering(B, h, a, b, stijlen, lichten, fijn)
    for u in h.grenzen[1:-1]:
        penant(B, h, u, fijn)
    doorlopend(B, h, fijn)
    for s in (-1, 1):
        zijschot(B, h, s, fijn)
        dwarsschot(B, h, s)
    muurstuk(B, h)


def indeling(h):
    """Per loketvak de grenzen naast de penanten, het hart van de twee stijlen en de drie lichten."""
    for k, (links, rechts, u) in enumerate(h.vakken()):
        a = links+(EINDSTIJL if k == 0 else PLAAT)
        b = rechts-(EINDSTIJL if k == h.n-1 else PLAAT)
        q = STIJL+BREED/2
        yield a, b, (u-STIJL, u+STIJL), ((a, u-q), (u-STIJL+BREED/2, u+STIJL-BREED/2), (u+q, b))


# ---------------------------------------------------------------- bouwstenen

class Strook(list):
    """Vlak met eigen plaatsen voor de slijtrand, zodat een gebogen lijst geen rand op elke knik krijgt."""


def strook(B, mat, pts, slijt):
    v = Strook(Vector(p) for p in pts)
    v.slijt = slijt
    B.v.append((mat, v))


LANGS = ((0, -1), (0, -1), (0, 1), (0, 1))      # alleen slijtage langs de lange kanten, vlak ligt
OP = ((-1, 0), (1, 0), (1, 0), (-1, 0))         # idem, vlak staat


def stappen(h, a, b, fijn=True):
    """Punten langs het front: alleen in de bocht dicht op elkaar."""
    n = 16 if fijn else 8
    r = [s*(h.st.half+h.bocht*j/n) for s in (-1, 1) for j in range(n+1)]+list(h.grenzen[1:-1])
    return [a]+sorted({round(u, 6) for u in r if a+.012 < u < b-.012})+[b]


def profiel(B, mat, st, us, reeks, kop=True, open_=False):
    """Trek een doorsnede [(d, z), ...] langs us. Volgorde: onderaan voor, omhoog, en achterlangs terug."""
    n = len(reeks)
    for u, v in zip(us, us[1:]):
        for i in range(n-1 if open_ else n):
            (d, z), (e, y) = reeks[i], reeks[(i+1) % n]
            strook(B, mat, [st.p(u, z, d), st.p(v, z, d), st.p(v, y, e), st.p(u, y, e)], LANGS)
    if kop:
        B.vlak(mat, [st.p(us[0], z, d) for d, z in reeks])
        B.vlak(mat, [st.p(us[-1], z, d) for d, z in reeks[::-1]])


def balk(B, mat, st, us, laag, hoog, d0, d1, kop=True):
    profiel(B, mat, st, us, [(d1, laag), (d1, hoog), (d0, hoog), (d0, laag)], kop)


def stijl(B, st, u, breed, d0, d1, reeks, mat=HOUT):
    """Staande stijl met afgeschuinde voorkanten. reeks = [(z, afschuining, inkeping)], van onder naar boven."""
    def rand(z, c, i):
        w = breed/2-i
        return [st.p(u+x, z, d) for x, d in ((-w, d0), (-w, d1-c), (-w+c, d1), (w-c, d1), (w, d1-c), (w, d0))]
    for p, q in zip(reeks, reeks[1:]):
        r, s = rand(*p), rand(*q)
        for i in range(5):
            if i in (1, 3) and not p[1] and not q[1]:
                continue
            hoeken = [r[i], r[i+1], s[i+1], s[i]]
            houd = [j for j in range(4) if i not in (1, 3) or (j != 1 or p[1]) and (j != 3 or q[1])]
            strook(B, mat, [hoeken[j] for j in houd], [OP[j] for j in houd])
        if B.detail != 1:                       # de rug zie je door het glas
            strook(B, mat, [r[5], r[0], s[0], s[5]], OP)


def boogkop(B, st, a, b, laag, hoog, pijl, d0, d1, fijn, mat=HOUT):
    """Bovenregel van een licht: rechte schouders met een flauwe boog ertussen (F65731)."""
    n = 10 if fijn else 5
    w, m = (b-a)*.36, (a+b)/2
    ps = [(a, laag), (m-w, laag)]+[(m-w*cos(pi*j/n), laag+pijl*sin(pi*j/n)) for j in range(n+1)]+[(m+w, laag), (b, laag)]
    if not fijn:
        ps = ps[:1]+ps[2:-2]+ps[-1:]
    for (u, z), (v, y) in zip(ps, ps[1:]):
        if v-u > 1e-5:
            strook(B, mat, [st.p(u, z, d1), st.p(v, y, d1), st.p(v, hoog, d1), st.p(u, hoog, d1)], ((0, -1), (0, -1), (0, 0), (0, 0)))
        strook(B, mat, [st.p(u, z, d0), st.p(v, y, d0), st.p(v, y, d1), st.p(u, z, d1)], LANGS)


def paneel(B, st, us, laag, hoog, d, rand=.028, dik=.014, mat=HOUT):
    """Opgelegd paneel: een vlak veld met schuine kanten rondom."""
    a, b = us[0]+rand, us[-1]-rand
    binnen = [a]+[u for u in us[1:-1] if a+.01 < u < b-.01]+[b]
    buiten = [us[0]]+binnen[1:-1]+[us[-1]]
    e = d+dik
    for u, v, p, q in zip(buiten, buiten[1:], binnen, binnen[1:]):
        strook(B, mat, [st.p(u, laag, d), st.p(v, laag, d), st.p(q, laag+rand, e), st.p(p, laag+rand, e)], LANGS)
        strook(B, mat, [st.p(p, laag+rand, e), st.p(q, laag+rand, e), st.p(q, hoog-rand, e), st.p(p, hoog-rand, e)], LANGS)
        strook(B, mat, [st.p(p, hoog-rand, e), st.p(q, hoog-rand, e), st.p(v, hoog, d), st.p(u, hoog, d)], LANGS)
    for u, p, s in ((us[0], a, 1), (us[-1], b, -1)):
        B.vlak(mat, [st.p(u, laag, d), st.p(p, laag+rand, e), st.p(p, hoog-rand, e), st.p(u, hoog, d)][::s])


# ---------------------------------------------------------------- het front

def stijlreeks(boven, fijn):
    """Afschuiningen van een stijl boven het blad: blokken bij voet, tussenregel en op 2,22 m, met inkepingen."""
    if not fijn:
        return [(1.10, 0, 0), (1.21, 0, 0), (1.25, .016, 0), (1.475, .016, 0), (1.505, 0, 0), (1.665, 0, 0),
                (1.705, .016, 0), (2.135, .016, 0), (2.175, 0, 0), (2.265, 0, 0), (2.395, .024, .004), (2.525, 0, 0), (boven, 0, 0)]
    return [(1.10, 0, 0), (1.20, 0, 0), (1.21, .004, .006), (1.225, .016, .001), (1.47, .016, .001), (1.485, .004, .006),
            (1.495, 0, 0), (1.67, 0, 0), (1.68, .004, .006), (1.695, .016, .001), (2.14, .016, .001), (2.155, .004, .006),
            (2.165, 0, 0), (2.21, 0, 0), (2.22, .002, .008), (2.23, .002, .008), (2.24, 0, 0), (2.265, .003, 0),
            (2.315, .015, .003), (2.395, .024, .005), (2.465, .017, .003), (2.505, .004, 0), (2.52, .002, .008),
            (2.53, .002, .008), (2.54, 0, 0), (boven, 0, 0)]


def pui(B, h, a, b, stijlen, lichten, fijn):
    """Het glas met zijn stijlen en regels, van het blad tot het fries."""
    st, z = h.st, h.z
    for u in stijlen:
        stijl(B, st, u, BREED, ACHTER, VOOR, [(z+q, c, i) for q, c, i in stijlreeks(FRIES+.01, fijn)])
    for l, r in lichten:
        us = stappen(h, l, r, fijn)
        boogkop(B, st, l, r, z+KOP, z+FRIES+.01, .026, ACHTER, VOOR-.007, fijn)
        # Tussenregel met een neus, onderregel met een schuine bovenkant.
        profiel(B, HOUT, st, us, [(VOOR-.004, z+TUSSEN[0]), (VOOR+.012, z+TUSSEN[0]+.012), (VOOR+.012, z+TUSSEN[1]-.012),
                                     (VOOR-.02, z+TUSSEN[1]), (ACHTER, z+TUSSEN[1]), (ACHTER, z+TUSSEN[0])])
        if (l, r) == lichten[1]:
            continue                            # hier zit de loketopening (B1.7.4)
        profiel(B, HOUT, st, us, [(VOOR-.007, h.blad-.02), (VOOR-.007, z+REGEL-.022), (VOOR-.022, z+REGEL),
                                     (ACHTER, z+REGEL), (ACHTER, h.blad-.02)], False)


def penant(B, h, u, fijn):
    """Penant tussen twee loketvakken: een brede plaat met een pilaster ervoor, van de plint tot de kroonlijst."""
    st, z = h.st, h.z
    stijl(B, st, u, 2*PLAAT, ACHTER, VOOR, [(z+q, c, i) for q, c, i in stijlreeks(FRIES+.01, fijn)])
    stijl(B, st, u, 2*PLAAT, ACHTER, VOOR, voetreeks(z, True))
    c = .012
    stijl(B, st, u, 2*PILASTER, VOOR-.005, NEUS, [(z+PLINT, 0, 0), (z+.17, 0, 0), (z+.19, c, 0), (z+.94, c, 0), (z+.96, 0, 0),
                                                 (z+1.16, 0, 0), (z+1.18, c, 0), (z+2.58, c, 0), (z+2.60, 0, 0), (z+FRIES+.075, 0, 0)])
    # Neut van natuursteen onder de pilaster (F65730).
    B.sdoos(st, "steen", u-PILASTER-.012, u+PILASTER+.012, z, z+.11, VOOR, NEUS+.014)


def voetreeks(z, breed=False):
    """Stijl onder het blad: afgeschuind naast de panelen, met een blok boven en onder."""
    laag, hoog = PANEEL
    return [(z+.40, 0, 0), (z+laag, 0, 0), (z+laag+.035, .012, 0), (z+hoog-.035, .012, 0), (z+hoog, 0, 0), (z+1.06, 0, 0)]


def borstwering(B, h, a, b, stijlen, lichten, fijn):
    """Onder het blad: twee paneeltjes per licht met een stijltje ertussen, en onder de plank één laag paneel."""
    st, z = h.st, h.z
    laag, hoog = PANEEL
    for u in stijlen:
        stijl(B, st, u, BREED, ACHTER, VOOR, voetreeks(z))
    for l, r in lichten:
        us, m = stappen(h, l, r, fijn), (l+r)/2
        balk(B, HOUT, st, us, z+hoog, z+1.06, ACHTER, VOOR-.006, False)
        balk(B, HOUT, st, us, z+.40, z+laag, ACHTER, VOOR-.006, False)
        reeks = [(z+laag, 0, 0), (z+laag+.03, 0, 0), (z+laag+.05, .011, .003), (z+hoog-.05, .011, .003), (z+hoog-.03, 0, 0), (z+hoog, 0, 0)]
        stijl(B, st, m, .052, ACHTER, VOOR-.002, reeks)
        for p, q in ((l-.004, m-.022), (m+.022, r+.004)):
            paneel(B, st, stappen(h, p, q, fijn), z+laag, z+hoog, ACHTER+.012)
    # Onder de plank ligt het vlak 4 cm naar voren, met stijlen in het verlengde van die erboven.
    voor = VOOR+.04
    for u, w in [(u, BREED) for u in stijlen]:
        B.sdoos(st, HOUT, u-w/2, u+w/2, z+PLINT, z+PLANK[0]+.01, ACHTER, voor)
    onder, boven = ONDERPANEEL
    for l, r in lichten:
        us = stappen(h, l, r, fijn)
        balk(B, HOUT, st, us, z+boven, z+PLANK[0]+.01, ACHTER, voor-.004, False)
        balk(B, HOUT, st, us, z+PLINT, z+onder, ACHTER, voor-.004, False)
        profiel(B, HOUT, st, us, [(voor-.03, z+onder), (voor-.03, z+boven)], False, True)
        if not fijn:
            continue
        # Lijstje in de sponning rond het paneel.
        for y0, y1 in ((onder, onder+.014), (boven-.014, boven)):
            balk(B, HOUT, st, us, z+y0, z+y1, voor-.03, voor-.012, False)
        for u in (l, r-.014):
            B.sdoos(st, HOUT, u, u+.014, z+onder+.014, z+boven-.014, voor-.03, voor-.012)


def doorlopend(B, h, fijn):
    """Wat over de volle lengte van het front doorloopt: eindstijlen, regel onder het blad, bagageplank en plint."""
    st, z = h.st, h.z
    us = stappen(h, -h.eind, h.eind, fijn)
    for s in (-1, 1):
        u = s*(h.eind-EINDSTIJL/2)
        stijl(B, st, u, EINDSTIJL, ACHTER, VOOR, [(z+q, c, i) for q, c, i in stijlreeks(FRIES+.01, fijn)])
        stijl(B, st, u, EINDSTIJL, ACHTER, VOOR, voetreeks(z))
        B.sdoos(st, HOUT, u-EINDSTIJL/2, u+EINDSTIJL/2, z+PLINT, z+PLANK[0]+.01, ACHTER, VOOR+.04)
    for u in h.grenzen[1:-1]:
        B.sdoos(st, HOUT, u-PLAAT, u+PLAAT, z+PLINT, z+PLANK[0]+.01, ACHTER, VOOR+.04)
    # Regel tegen de onderkant van het blad, met een ronde lat langs de onderrand (F65731, F65730).
    profiel(B, HOUT, st, us, [(.378, z+.982), (.378, z+1.066), (.352, z+1.066), (.352, z+.982)])
    profiel(B, HOUT, st, us, [(.352, z+.962), (.386, z+.962), (.394, z+.972), (.386, z+.984), (.352, z+.984)])
    # Bagageplank met afgeronde neus, en de lat op de naad met de borstwering.
    laag, hoog = z+PLANK[0], z+PLANK[1]
    profiel(B, HOUT, st, us, [(ACHTER, laag), (.372, laag), (.383, laag+.008), (.383, hoog-.008), (.372, hoog), (ACHTER, hoog)])
    for a, b, _, _ in indeling(h):
        profiel(B, HOUT, st, stappen(h, a, b, fijn), [(VOOR, hoog), (VOOR+.034, hoog), (VOOR+.03, hoog+.016), (VOOR+.01, hoog+.045), (VOOR, hoog+.045)])
    if fijn:                                    # achterkant van de borstwering, zichtbaar door het glas
        B.v.extend((HOUT, vlak[::-1]) for vlak in [[st.p(u, z, ACHTER-.004), st.p(v, z, ACHTER-.004), st.p(v, h.blad, ACHTER-.004),
                                                    st.p(u, h.blad, ACHTER-.004)] for u, v in zip(us, us[1:])])
    # Plint van natuursteen.
    balk(B, "steen", st, us, z, z+PLINT, ACHTER, VOOR+.052)


def lijstprofiel(z):
    """Doorsnede van fries, tandlijst en kroonlijst (d, z). De tandblokjes komen er los op."""
    return [(d, z+q) for d, q in (
        (VOOR, FRIES), (.150, FRIES), (.156, FRIES+.006), (.150, FRIES+.014), (.142, FRIES+.017), (.142, FRIES+.056),
        (.150, FRIES+.060), (.156, FRIES+.070), (.166, FRIES+.074), (.166, FRIES+.147), (.236, FRIES+.149),
        (.240, FRIES+.167), (.252, FRIES+.173), (.262, FRIES+.181), (.260, FRIES+.193), (.236, FRIES+.201),
        (.222, FRIES+.211), (.216, KROON))]


def tandblokjes(B, st, z, a, b, straal, fijn):
    """Blokjes van 5 cm breed, hart op hart 8,35 cm (gemeten op F65730)."""
    n = max(1, round((b-a)*straal/.0835))
    w, z = (b-a)/n*.29, z+FRIES
    for j in range(n):
        u = a+(b-a)*(j+.5)/n
        B.sdoos(st, HOUT, u-w, u+w, z+.111 if fijn else z+.080, z+.143, .166, .214)
        if fijn:
            B.sdoos(st, HOUT, u-w, u+w, z+.078, z+.111, .166, .200)


def kroonlijst(B, h, fijn):
    st, z, q = h.st, h.z, h.st.half
    us = stappen(h, -h.eind, h.eind, fijn)
    reeks = lijstprofiel(z)
    profiel(B, HOUT, st, us, reeks, False, True)
    balk(B, HOUT, st, us, z+FRIES, h.lijst, ACHTER, .10)
    tandblokjes(B, st, z, -q, q, 1, fijn)
    for a, b in ((-h.eind, -q), (q, h.eind)):
        tandblokjes(B, st, z, a, b, (h.st.r+.19)/h.st.r, fijn)


# ---------------------------------------------------------------- de zijkanten

# Lijnen langs het zijschot (y): vier posten uit 959-3210, door F65731 binnen 3 cm bevestigd, en per vak de stijlen
# van het raam of de deur. Die zijn gemeten op F65730 en F65731: naast de zuilen smaller dan op het blad.
POSTEN = ((10.79, 10.86), (11.61, 11.72), (12.44, 12.56), (13.25, 13.36))
RAMEN = (((10.86, 10.935), (11.205, 11.255), (11.50, 11.61)), ((11.72, 11.80), (12.05, 12.10), (12.34, 12.44)),
         ((12.56, 12.65), (12.89, 12.94), (13.225, 13.25)))
BOVENLICHT = 2.607                          # rechte bovenkant van de ruit (F65730, F65731)


def zijschot(B, h, s, fijn):
    """Zijschot op de zuilas: vier posten, in elk vak glas boven panelen en een bovenlicht. De deur zit in het midden."""
    zij, z = Stelsel((h.assen[(s+1)//2], h.zuil, 0), (s, 0, 0)), h.z

    def u(y):
        return s*(y-h.zuil)

    def doos(mat, y0, y1, z0, z1, d0, d1):
        B.sdoos(zij, mat, *sorted((u(y0), u(y1))), z+z0, z+z1, d0, d1, True)

    kader, achter = -.015, -.080
    for a, b in POSTEN:
        reeks = [(0, 0, 0), (.16, 0, 0), (.19, .018, 0), (2.55, .018, 0), (2.58, 0, 0), (FRIES+.01, 0, 0)]
        stijl(B, zij, u((a+b)/2), b-a, -.11, .08, [(z+q, c, i) for q, c, i in reeks])
        B.sdoos(zij, HOUT, *sorted((u(a), u(b))), z, z+FRIES, -.112, -.108, True)
    doos(HOUT, h.zuil+.235, POSTEN[0][0], 0, FRIES, -.05, .03)
    for vak, ramen in enumerate(RAMEN):
        l, r = ramen[0][0], ramen[-1][1]
        for a, b in ramen:
            c, i = (.012, .003) if b-a > .03 else (.006, 0)
            reeks = [(0, 0, 0), (1.13, 0, 0), (1.16, c, i), (1.77, c, i), (1.80, 0, 0), (1.90, 0, 0)]
            stijl(B, zij, u((a+b)/2), b-a, achter, kader, [(z+q, c, i) for q, c, i in (reeks if fijn else reeks[::len(reeks)-1])])
            reeks = [(1.99, 0, 0), (2.06, 0, 0), (2.09, c, i), (2.55, c, i), (2.58, 0, 0), (FRIES, 0, 0)]
            stijl(B, zij, u((a+b)/2), b-a, achter, kader, [(z+q, c, i) for q, c, i in (reeks if fijn else reeks[::len(reeks)-1])])
        for (_, a), (b, _) in zip(ramen, ramen[1:]):
            p, q = sorted((u(a), u(b)))
            for z0, z1, neus in ((0, .18, 0), (.665, .79, 0), (.69, .745, .018), (1.04, 1.10, 0), (1.06, 1.085, .018), (1.99, 2.05, 0),
                                 (BOVENLICHT, FRIES, 0)):
                B.sdoos(zij, HOUT, p, q, z+z0, z+z1, achter, kader-.004+neus)
            for z0, z1 in ((.18, .665), (.79, 1.04)):
                paneel(B, zij, [p, q], z+z0, z+z1, -.050, .024, .012)
                B.vlak(HOUT, [zij.p(q, z+z0, -.062), zij.p(p, z+z0, -.062), zij.p(p, z+z1, -.062), zij.p(q, z+z1, -.062)])
            boogkop(B, zij, p, q, z+1.82, z+1.90, .024, achter, kader-.004, fijn)
            for z0, z1 in ((1.10, 1.846), (2.05, BOVENLICHT)):
                B.sdoos(zij, "glas_loket", p, q, z+z0, z+z1, -.052, -.046, True)
        # Regel tussen raam en bovenlicht, geprofileerd en tussen de posten.
        profiel(B, HOUT, zij, sorted((u(l), u(r))), [
            (z_d, z+q) for z_d, q in ((-.02, 1.90), (.012, 1.915), (.020, 1.94), (.046, 1.955), (.046, 1.975), (-.01, 2.0), (achter, 2.0), (achter, 1.90))])
    # Deurkruk aan de slotzijde; de deur draait om de post op y 12,44 (draaicirkel op 959-3210).
    B.staaf("messing", zij.p(u(11.77), z+1.075, kader), zij.p(u(11.77), z+1.075, .035), .010, 8)
    B.staaf("messing", zij.p(u(11.765), z+1.075, .032), zij.p(u(11.87), z+1.075, .032), .009, 8)
    # Stenen dorpel en plint, en dezelfde kroonlijst als aan het front.
    doos("steen", h.zuil+.2, h.zij[1]+.1, 0, .06, -.135, .095)
    eind = sorted((u(h.zuil+.12), u(h.zij[1]+.125)))
    profiel(B, HOUT, zij, eind, lijstprofiel(z)+[(-.10, z+KROON), (-.10, z+FRIES)])
    tandblokjes(B, zij, z, *sorted((u(h.zuil+.15), u(h.zij[1]+.12))), 1, fijn)


def dwarsschot(B, h, s):
    """Smal schot haaks op de zuil, waar de ronding van het front tegen eindigt: stijl, licht, stijl (959-3210)."""
    dwars, z = Stelsel((h.assen[(s+1)//2], h.y+1.04, 0), (0, -1, 0)), h.z

    def doos(mat, a, b, z0, z1, d0, d1):
        B.sdoos(dwars, mat, *sorted((s*(a-h.assen[1]), s*(b-h.assen[1]))), z+z0, z+z1, d0, d1, True)

    for a, b in ((4.29, 4.49), (4.63, 4.87)):
        doos(HOUT, a, b, 0, KROON, -.18, 0)
    doos(HOUT, 4.49, 4.63, 0, REGEL, -.13, -.05)
    doos("glas_loket", 4.49, 4.63, REGEL, KOP, -.093, -.087)
    doos(HOUT, 4.49, 4.63, KOP, KROON, -.15, -.03)


def muurstuk(B, h):
    """Muur tussen de respond en de perronwand (959-3210, F65731), tot boven de kap.

    Hoort bij de bogen (B1.5). Staat hier zolang die het stuk niet maken: anders kijk je het bureau in.
    """
    for s, x in zip((-1, 1), h.assen):
        muur = Stelsel((x-s*.035, h.zij[1]+h.straal, 0), (s, 0, 0))
        B.sdoos(muur, "kalk", *sorted((0, s*(h.achter+.025-h.zij[1]-h.straal))), h.z,
                h.lijst+h.g["kap_m"]+.25, -.3, .3, True)
