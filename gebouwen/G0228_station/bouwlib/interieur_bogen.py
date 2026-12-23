"""Steenwerk. Profielen in verhouding tot de schacht, vrije invulling C."""
from math import sin, cos, pi, sqrt
from .geo import Stelsel
from .interieur_detail import buis, metsel
from .interieur_detail import vloeiend
from functools import lru_cache
from pathlib import Path
from mathutils import Vector
import tomllib


def draai(B, x, y, z, profiel, n=16):
    if B.detail == 1:
        n = min(n, 32 if max(w for _, w, _ in profiel) > .3 else 16)
    for (h, r, mat), (h1, r1, _) in zip(profiel, profiel[1:]):
        B.ring(mat, x, y, r, z+h, r1, z+h1, n)


def zuil(B, x, y, z, h, r, wacht=False, hoofd=False):
    steen = "room" if wacht else "steen"
    kap = "brons" if wacht else "snijwerk"
    # Vierkante dekplaat, ronde schacht met echte terugliggende voegen.
    draai(B, x, y, z, [(0, 1.5*r, "voet"), (1.55*r, 1.5*r, "voet"),
                        (1.78*r, 1.29*r, "voet"), (1.83*r, 1.29*r, steen)], 8)
    profiel = [(1.83, 1.175), (1.88, 1.37), (1.93, 1.413), (2.03, 1.435),
               (2.107, 1.41), (2.17, 1.33), (2.2, 1.16), (2.24, 1.16),
               (2.26, 1.09), (2.36, 1.025), (2.49, 1)]
    draai(B, x, y, z, [(a*r, b*r, steen) for a, b in profiel], 64)
    nek = h-2.95*r
    schacht = [(2.49*r, r, steen)]
    if hoofd:
        for i in range(1, 5):
            hh = 2.49*r+(nek-2.49*r)*i/5
            w = r*(1-.016*i)
            schacht.extend([(hh-.007, w, steen), (hh-.003, w-.004, "voeg"),
                            (hh+.003, w-.004, steen), (hh+.007, w, steen)])
    schacht.append((nek, .92*r, steen))
    draai(B, x, y, z, schacht, 64)
    profiel = [(-2.95, .92), (-2.86, .963), (-2.83, 1.073), (-2.788, 1.135),
               (-2.71, 1.15), (-2.64, 1.117), (-2.61, 1.015), (-2.47, 1),
               (-1.9, 1.04), (-1.43, 1.175), (-.94, 1.384), (-.73, 1.44),
               (-.655, 1.53), (-.57, 1.59), (-.47, 1.59), (-.441, 1.49),
               (-.376, 1.49), (-.35, 1.71), (-.285, 1.71), (-.27, 1.64), (0, 1.64)]
    draai(B, x, y, z+h, [(a*r, b*r, kap) for a, b in profiel], 48)
    b = 1.445*r
    B.doos(kap, x-b, y-b, z+h-.28*r, x+b, y+b, z+h)
    B.schijf(kap, x, y, 1.64*r, z+h, 48)
    if not hoofd:
        for i in range(10):
            a = i*pi/5
            pad = [(x+r*d*cos(a), y+r*d*sin(a), z+h+f*r) for d, f in
                   [(1, -3.08), (1.04, -2.54), (1.3, -1.7), (1.65, -1.08),
                    (1.825, -1.21), (1.75, -1.41)]]
            buis(B, kap, pad, [w*r for w in (.045, .139, .244, .24, .16, .075)])
    if wacht:
        for hh in (r*3, h*.56):
            draai(B, x, y, z+hh, [(a*r, b*r, steen) for a, b in
                  [(-.9, .92), (-.76, 1.19), (-.66, 1.2), (-.49, 1.41),
                   (-.2, 1.49), (.16, 1.46), (.25, 1.55), (.34, 1.55),
                   (.36, 1.39), (.57, 1.31), (.72, .93)]], 40)
            for i in range(12):
                a = i*pi/6
                buis(B, steen, [(x+r*d*cos(a), y+r*d*sin(a), z+hh+f*r) for d, f in
                     [(1.05, -.74), (1.389, -.451), (1.45, -.18), (1.41, .18)]],
                     [w*r for w in (.05, .18, .22, .074)])


def boog(B, st, u, z, r, h, breed, diep, top=None, n=40):
    """Elliptische archivolt, sluitstenen en eventueel het vlak tot de lijst."""
    if B.detail == 1:
        n = min(n, 24 if r > 2 else 12)

    def punt(a, t, d):
        return st.p(u+(r+t)*cos(a), z+(h+t)*sin(a), d)

    for i in range(n):
        a, b = i*pi/n, (i+1)*pi/n
        blok = i % 3 == 1 or i in (n//2, n//2-1)
        w = breed*(1.15 if blok else .91)
        d = diep+(.024 if blok else 0)
        B.hex("steen" if blok else "snijwerk",
              [punt(a, 0, -d), punt(a, w, -d), punt(b, w, -d), punt(b, 0, -d)],
              [punt(a, 0, d), punt(a, w, d), punt(b, w, d), punt(b, 0, d)])
        for k in (-1, 1):
            B.staaf("snijwerk", punt(a, .04, k*d), punt(b, .04, k*d), breed*.095)
            if top:
                p, q = punt(a, .02, k*diep*.83), punt(b, .02, k*diep*.83)
                B.vlak("kalk", [q, p, (*p.xy, top), (*q.xy, top)][::k])
    if top:
        B.sdoos(st, "steen", u-r, u+r, top-.12, top, -diep, diep, rug=True)


def gestreept(B, x, y, z, top, r):
    voet = z
    z = min(top, z+1.29*r)
    punten, materialen = [(x, y, voet), (x, y, z)], ["steen"]
    draai(B, x, y, voet, [(h*r, w*r, "snijwerk") for h, w in
          [(0, 1), (.113, 1.116), (.26, 1.116), (.36, 1.04), (.414, 1)]], 32)
    while z < top-.001:
        band = (len(materialen)-1) % 2
        z = min(z+(.233 if band else .402), top)
        punten.append((x, y, z))
        materialen.append("steen" if band else "rib")
    metsel(B, punten, r, materialen, 32)


def arcaden(B, p):
    z, r = p.kapiteel, p.straal
    ys = [p.rijen[0], p.voor, p.na, p.rijen[-1]]
    for x in p.assen:
        st = Stelsel((x, 0, 0), (1, 0, 0))
        for j, y in enumerate(ys):
            B.kies("zuilen")
            zuil(B, x, y, p.z, z-p.z, r if j in (1, 2) else r*.89, hoofd=j in (1, 2))
            B.kies("bogen")
            # Hart van de pijler in lichte natuursteen, drie gekoppelde ribben.
            top = p.midtop-p.data["gewelf"]["inzet_m"]-.12
            B.doos("steen", x-.27, y-.27, z, x+.27, y+.27, top)
            for s in (-1, 1):
                gestreept(B, x+s*.305, y, z, top if x*s < 0 else p.top-1.42, .122)
                for k in (-1, 1):
                    gestreept(B, x+s*.242, y+k*.251, z, p.top-1.4, .078)
        for i, (l, h) in enumerate(zip(ys, ys[1:])):
            u, half = (l+h)/2, (h-l)/2
            sprong = half-.23
            lijst = z+sprong+.73
            boog(B, st, u, z, half-.25, sprong, .38, .32, lijst)
            # F65731 toont boven de grote scheiboog drie kleine doorkijken.
            n = 3 if i == 1 else 2
            stap = (h-l)/n
            plafond = p.top-.21
            geboorte = max(lijst+.74, plafond-stap*.68)
            for j in range(n):
                y = l+(j+.5)*stap
                boog(B, st, y, geboorte, stap*.465, stap*.435, .158, .181,
                     top=p.top-.11, n=18)
                if j:
                    B.sdoos(st, "steen", l+j*stap-.127, l+j*stap+.127,
                            geboorte-.01, p.top-.11, -.192, .192, True)
                    zuil(B, x, l+j*stap, lijst, geboorte-lijst, .119)
            if i == 1:
                gestreept(B, x, u, lijst-.56, p.midtop-1.59, .183)
        B.kies("lampen")
        lamp(B, x, p.hart, z+((p.na-p.voor)/2-.23), r)


@lru_cache
def lampmaten():
    with Path(__file__).resolve().parents[1].joinpath("interieur.toml").open("rb") as f:
        return tomllib.load(f)["lampen"]


def wiel(B, mat, m, r, half, n=14):
    """Katrolschijf met de as dwars op de boog."""
    voor, achter = ([(m[0]+s*half, m[1]+r*cos(i*2*pi/n), m[2]+r*sin(i*2*pi/n)) for i in range(n)]
                    for s in (1, -1))
    B.vlak(mat, voor)
    B.vlak(mat, achter[::-1])
    for i in range(n):
        B.vlak(mat, [achter[i-1], achter[i], voor[i], voor[i-1]])


def lamp(B, x, y, z, _r):
    """Booglamp onder de middenboog, met katrol en contragewicht, en de haken in de bogen ernaast.

    z = onderkant van de middenboog. Alle hoogten in [lampen] zijn boven de vloer, bij een kruin op
    kruin_m; zo hangt de lamp altijd aan de boog. _r = schachtstraal, hier niet meer nodig.
    """
    m = lampmaten()

    def punt(dx, dy, h):
        return x+dx, y+dy, z+h-m["kruin_m"]

    def draaiwerk(mat, reeks, n, dy=0):
        draai(B, x, y+dy, z-m["kruin_m"], [(h, w, mat) for h, w in reeks], n)

    def isolator(dy, h, dx=0):
        draai(B, x+dx, y+dy, z+h-m["kruin_m"], [(a, w, "room") for a, w in
              [(-.026, 0), (-.026, .024), (-.009, .022), (0, .013), (.009, .022), (.026, .024), (.026, 0)]], 8)

    def kabel(punten, dikte=.0045):
        buis(B, "ijzer", vloeiend([Vector(punt(*q)) for q in punten], 2), dikte, 4)

    ophanging(B, m, punt, draaiwerk, isolator, kabel)
    booglamp(B, m, punt, draaiwerk, isolator, kabel)
    dx = m["haak_x_m"]*(1 if x > 0 else -1)
    for dy in m["haak_y_m"]:
        # Op F65729 en F65730 hangt alleen aan de noordkant bij het plein een lamp; de andere haken zijn leeg.
        haak = m["haak_m"]
        B.staaf("ijzer", punt(dx, dy, m["kruin_zij_m"]+.03), punt(dx, dy, haak), .003, 3)
        buis(B, "ijzer", [punt(dx, dy+.021*sin(a*pi/6), haak-.021+.021*cos(a*pi/6)) for a in range(11)], .003, 4)
        if x > 0 and dy < 0:
            petroleumlamp(B, m, x+dx, y+dy, z-m["kruin_m"]+m["petroleum_onder_m"])


def ophanging(B, m, punt, draaiwerk, isolator, kabel):
    """Halve beugel onder de roos, katrollen, hijslijn langs de boog en contragewicht."""
    kruin, half, laag = m["kruin_m"], m["beugel_m"]/2, m["beugel_onder_m"]
    top = kruin-m["boogstraal_m"]+(m["boogstraal_m"]**2-half**2)**.5      # de boog buigt hier al iets weg
    for s in (-1, 1):
        draaiwerk("ijzer", [(top-.060, 0), (top-.055, .028), (top-.032, .036), (top-.016, .072), (top+.02, .076)],
                  12, s*half)
    buis(B, "ijzer", [punt(0, half*cos(i*pi/20), top-.03-(top-.03-laag)*sin(i*pi/20)) for i in range(21)], .019, 6)
    # Schuine stang door de beugel: boven de isolator van de toevoer, onder het blok van de hijslijn.
    arm, h_arm = m["arm_m"]
    blok = m["blok_m"]
    B.staaf("ijzer", punt(0, arm, h_arm), punt(0, 0, laag), .012, 6)
    B.staaf("ijzer", punt(0, 0, laag), punt(0, 0, blok), .014, 6)
    draaiwerk("ijzer", [(laag-.035, .012), (laag-.03, .030), (laag+.03, .030), (laag+.035, .012)], 8)
    wiel(B, "ijzer", punt(0, 0, blok), .045, .014)
    B.staaf("beslag", punt(-.022, 0, blok), punt(.022, 0, blok), .012, 6)
    wiel(B, "ijzer", punt(0, arm, h_arm), .030, .016, 10)
    B.staaf("ijzer", punt(0, arm-.02, h_arm+.03), punt(0, arm+.07, h_arm+.045), .010, 5)
    wiel(B, "ijzer", punt(0, .05, blok-.09), .030, .016, 10)
    B.staaf("ijzer", punt(0, 0, blok), punt(0, .05, blok-.09), .008, 4)
    # Toevoer: twee draden van de isolator naar de boog, aan de perronkant.
    for dx, dy in ((-.05, .96), (.05, 1.02)):
        h = kruin-m["boogstraal_m"]+(m["boogstraal_m"]**2-dy**2)**.5-.03
        kabel([(0, arm, h_arm+.02), (dx/2, (arm+dy)/2, (h_arm+h)/2-.03), (dx, dy, h)], .003)
        isolator(dy, h, dx)
    # Hijslijn: over het blok naar de katrol op de boog en langs de boog omlaag.
    ky, kh = m["zijkatrol_m"]
    gy, gh = m["gewicht_m"]
    wiel(B, "ijzer", punt(0, ky, kh), .052, .016)
    hart = kruin-m["boogstraal_m"]
    lengte = (ky**2+(kh-hart)**2)**.5
    n = ky/lengte, (kh-hart)/lengte                                       # haaks op de boog
    voet = [m["boogstraal_m"]*q for q in n]
    for s in (-1, 1):
        B.staaf("ijzer", punt(s*.022, ky, kh), punt(s*.022, voet[0], hart+voet[1]), .010, 4)
    a, b = ([punt(dx, voet[0]-n[0]*d+s*.036*n[1], hart+voet[1]-n[1]*d-s*.036*n[0])
             for dx, s in ((-.032, -1), (.032, -1), (.032, 1), (-.032, 1))] for d in (-.045, .012))     # tot in het casement
    B.hex("ijzer", a, b)
    B.staaf("ijzer", punt(0, .04, blok+.02), punt(0, ky, kh+.052), .0045, 4)
    B.staaf("ijzer", punt(0, ky+.052, kh), punt(0, gy, gh+.15), .0045, 4)
    draaiwerk("ijzer", [(gh, 0), (gh, .046), (gh+.008, .048), (gh+.115, .061), (gh+.125, .062), (gh+.13, .052),
                        (gh+.135, .010), (gh+.17, .010), (gh+.175, 0)], 14, gy)


def booglamp(B, m, punt, draaiwerk, isolator, kabel):
    """Melkglazen bol met net, vlakke rand, glimmende bus en dwarsstang met isolatoren (F65729, F65730)."""
    hart, r = m["bol_hart_m"], m["bol_m"]/2
    rand, h = m["rand_m"]/2, m["rand_hoogte_m"]
    onder, boven, bus = *m["bus_m"], m["bus_dikte_m"]/2
    stang, half = m["stang_m"], m["stang_lengte_m"]/2
    ts = [-1.10+2.20*i/11 for i in range(12)]
    draaiwerk("opaal", [(hart+r*sin(t), r*cos(t)) for t in ts], 24)
    # Het net: acht draden naar elke kant, die elkaar halverwege kruisen.
    for j in range(8):
        for s in (-1, 1):
            draad = [(t, (j+.5)*pi/4+s*(t/1.10)*pi/8) for t in (-1.10+.44*i for i in range(6))]
            buis(B, "ijzer", [punt((r+.004)*cos(t)*cos(a), (r+.004)*cos(t)*sin(a), hart+(r+.004)*sin(t))
                              for t, a in draad], .0018, 3)
    dop = hart-r*sin(1.10)
    draaiwerk("brons", [(dop-.062, 0), (dop-.060, .010), (dop-.042, .014), (dop-.030, .030), (dop-.016, .088),
                        (dop+.004, .096), (dop+.010, .092)], 16)
    kraag = .48*r                                                         # hier raakt de rand het glas
    draaiwerk("brons", [(hart+(r**2-kraag**2)**.5-.004, kraag), (h-.022, kraag+.014), (h-.010, rand-.006),
                        (h-.004, rand), (h+.008, rand), (h+.012, rand-.010), (h+.036, .110), (h+.042, bus+.012),
                        (h+.080, bus+.012), (onder, bus+.002)], 24)
    draaiwerk("staal", [(onder, bus), (boven-.015, bus)], 24)
    draaiwerk("ijzer", [(boven-.015, bus+.004), (boven, bus+.004), (boven+.006, bus-.010), (boven+.012, 0)], 20)
    for s in (-1, 1):
        B.staaf("beslag", punt(0, s*(bus+.010), h+.03), punt(0, s*(bus+.010), onder+.07), .006, 5)
        B.staaf("ijzer", punt(0, s*.014, boven), punt(0, s*.014, stang-.07), .004, 4)
        B.staaf("ijzer", punt(0, s*.012, stang+.06), punt(0, s*.030, m["blok_m"]), .0045, 4)
        isolator(s*half, stang)
    draaiwerk("ijzer", [(stang-.075, 0), (stang-.075, .042), (stang-.060, .034), (stang-.030, .020), (stang+.015, .015),
                        (stang+.025, .021), (stang+.050, .016), (stang+.075, 0)], 10)
    B.staaf("ijzer", punt(0, -half, stang), punt(0, half, stang), .007, 6)
    # Twee kabels met een lus, zodat de lamp kan zakken: van de ophanging langs de dwarsstang naar de rand.
    arm, h_arm = m["arm_m"]
    laag = m["lus_m"]
    kabel([(0, arm, h_arm), (.05, -.12, stang+.45), (.028, -half, stang), (.02, -.30, h),
           (0, -.33, 4.8), (0, -.39, 4.2), (0, -.385, 3.85), (0, -.30, laag+.13), (0, -.15, laag),
           (0, -.03, laag+.05), (0, .015, laag+.2), (0, -.02, laag+.5), (0, .03, 4.35), (.04, -.03, 4.75),
           (.17, -.12, 5.03), (.215, -.155, 5.25), (.175, -.155, h)])
    kabel([(0, .05, m["blok_m"]-.09), (.02, .14, stang+.16), (.028, half, stang), (.02, .29, h), (.02, .27, 4.95),
           (0, .21, 4.45), (0, .17, 3.95), (0, .15, laag+.18), (0, .08, laag), (0, 0, laag+.07),
           (0, -.05, laag+.3), (0, -.03, 4.2), (0, -.02, 4.6), (-.04, -.02, 4.82), (-.11, -.07, 5.0),
           (-.21, -.14, 5.14), (-.23, -.155, 5.30), (-.175, -.155, h)])


def petroleumlamp(B, m, x, y, z):
    """Vaasvormig reservoir, brander met pitknop, lampenglas en vlakke rookschijf (F65729, F65730)."""
    def deel(mat, reeks, n):
        draai(B, x, y, z, [(h, w, mat) for h, w in reeks], n)

    def q(dx, dy, h):
        return x+dx, y+dy, z+h

    schijf = m["petroleum_schijf_m"]/2
    deel("ijzer", [(0, 0), (0, .057), (.010, .062), (.035, .056), (.060, .049), (.070, .050), (.183, .077),
                   (.190, .083), (.212, .084), (.220, .078)], 20)
    deel("staal", [(.215, .078), (.240, .072), (.265, .055), (.282, .036)], 20)
    deel("brons", [(.282, .034), (.292, .038), (.305, .031), (.316, .038), (.345, .037), (.352, .026)], 14)
    deel("portaalglas", [(.345, .027), (.370, .036), (.400, .036), (.430, .026), (.460, .0245), (.600, .0245)], 14)
    deel("staal", [(.553, .040), (.553, schijf), (.559, schijf), (.563, .052), (.585, .050), (.585, .042),
                   (.553, .040)], 28)
    B.staaf("brons", q(0, .02, .290), q(0, .078, .290), .0045, 6)
    B.staaf("brons", q(0, .070, .290), q(0, .079, .290), .011, 8)
    for s in (-1, 1):
        buis(B, "ijzer", [q(s*.083, 0, .205), q(s*.066, 0, .40), q(s*.050, 0, .56), q(s*.020, 0, .76),
                          q(0, 0, .845)], .0042, 4)
