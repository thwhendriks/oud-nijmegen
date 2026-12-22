"""B1.7.4 Glaswerk en loketopeningen: de ruiten van het front, en per loket een kozijn met een boog.

Plattegrond HUA 959-3210: een kozijn van 0,34 m, een bakje aan de publiekskant en een half rond blad
binnen. Boog en hoogten F65730 en ZN36252. Bron per maat in het dossier B1.7.4_loketopeningen.md.
"""
from math import cos, pi, sin
from ..geo import Stelsel
from ..interieur_detail import buis
from .kast import BREED, GLAS, HOUT, KOP, LANGS, REGEL, TUSSEN, VOOR, balk, indeling, stappen, strook

BOOG, TOP = .125, 1.455                     # halve breedte en bovenkant van de opening
KOZIJN = -.100                              # achterkant van het kozijn
DREMPEL = .028                              # dikte van bakje en drempel boven het blad
BAK, BAK_DIEP = .125, .235                  # bakje aan de publiekskant
KOM, KOM_DIEP = .080, .170                  # uitholling erin
ROND, RECHT, KOM_BINNEN = .145, -.155, -.185  # half rond blad aan de kant van het kantoor


def bouw(B, h):
    fijn = B.detail != 1
    st, z = h.st, h.z
    for k, (_, _, _, lichten) in enumerate(indeling(h)):
        # Per licht één ruit, in de sponning achter de stijlen van de kast.
        for i, (l, r) in enumerate(lichten):
            balk(B, "glas_loket", st, stappen(h, l-BREED/2+.001, r+BREED/2-.001, fijn), z+(TUSSEN[1] if i == 1 else REGEL)-.01,
                 z+KOP+.027, GLAS-.003, GLAS+.003)
        l, r = lichten[1]
        u = (l+r)/2
        # Het kozijn is recht, ook in de bocht (959-3210).
        lijn = Stelsel(st.p(u, 0), st.p(u, 0, 1)-st.p(u, 0, 0))
        kozijn(B, h, lijn, (r-l)/2, fijn)
        bakjes(B, h, lijn, fijn)
        if k in (0, h.n-1):
            luik(B, h, lijn, fijn)


def kozijn(B, h, lijn, half, fijn):
    """Eiken plaat onder de tussenregel, met een boogvormige opening die 14 cm diep is."""
    laag, hoog, voor = h.blad+DREMPEL, h.z+TUSSEN[0]+.01, VOOR-.007
    geboorte, n = h.z+TOP-BOOG, 24 if fijn else 10
    buiten = half+.02
    glad = ((0, 0),)*4
    boog = [(-BOOG*cos(pi*j/n), geboorte+BOOG*sin(pi*j/n)) for j in range(n+1)]
    rand = [(-BOOG, laag)]+boog+[(BOOG, laag)]
    for d, om in ((voor, 1), (KOZIJN, -1)) if fijn else ((voor, 1),):
        for s in (-1, 1):
            a, b = sorted((s*buiten, s*BOOG))
            strook(B, HOUT, [lijn.p(x, q, d) for x, q in ((a, h.blad), (b, h.blad), (b, geboorte), (a, geboorte))][::om], glad)
            strook(B, HOUT, [lijn.p(x, q, d) for x, q in ((a, geboorte), (b, geboorte), (b, hoog), (a, hoog))][::om], glad)
        for (a, p), (b, q) in zip(boog, boog[1:]):
            strook(B, HOUT, [lijn.p(x, y, d) for x, y in ((a, p), (b, q), (b, hoog), (a, hoog))][::om], glad)
    for (a, p), (b, q) in zip(rand, rand[1:]):
        strook(B, HOUT, [lijn.p(a, p, KOZIJN), lijn.p(b, q, KOZIJN), lijn.p(b, q, voor), lijn.p(a, p, voor)], LANGS)
    # Kraal langs de opening.
    i = len(B.v)
    buis(B, HOUT, [lijn.p(a*1.05, geboorte+(q-geboorte)*(1.05 if q > geboorte else 1), voor+.001) for a, q in rand], .009, 8 if fijn else 4)
    kraal, B.v[i:] = B.v[i:], []
    for mat, pts in kraal:
        strook(B, mat, pts, ((0, 0),)*len(pts))
    B.sdoos(lijn, HOUT, -BOOG-.01, BOOG+.01, h.blad, laag, KOZIJN, VOOR, True)
    if fijn:
        for s in (-1, 1):
            B.sdoos(lijn, HOUT, *sorted((s*buiten, s*(buiten-.012))), h.blad, hoog, KOZIJN, -.012, True)
        B.sdoos(lijn, HOUT, -buiten, buiten, hoog, hoog+.02, KOZIJN, -.012, True)


def bakjes(B, h, lijn, fijn):
    """Marmeren geldbakje op het blad, en binnen een half rond blad met dezelfde uitholling."""
    laag, hoog, bodem = h.blad, h.blad+DREMPEL, h.blad+.005

    def vlak(*pts):
        B.vlak("marmer_legblad", [lijn.p(*q) for q in pts])

    def kom(d0, d1, om):
        """Uitholling die naar het eind schuin oploopt, zoals de donkere band op het blad aangeeft."""
        k, e = KOM-.012, d1-(d1-d0)/abs(d1-d0)*.035
        for pts in ([(-k, bodem, d0), (-k, bodem, e), (k, bodem, e), (k, bodem, d0)],
                    [(-k, bodem, e), (-KOM, hoog, d1), (KOM, hoog, d1), (k, bodem, e)],
                    [(-KOM, hoog, d0), (-KOM, hoog, d1), (-k, bodem, e), (-k, bodem, d0)],
                    [(KOM, hoog, d1), (KOM, hoog, d0), (k, bodem, d0), (k, bodem, e)]):
            vlak(*pts[::om])

    d0, d1, e = VOOR, BAK_DIEP, KOM_DIEP
    vlak((-BAK, hoog, d1), (-KOM, hoog, e), (-KOM, hoog, d0), (-BAK, hoog, d0))
    vlak((KOM, hoog, d0), (KOM, hoog, e), (BAK, hoog, d1), (BAK, hoog, d0))
    vlak((-BAK, hoog, d1), (BAK, hoog, d1), (KOM, hoog, e), (-KOM, hoog, e))
    vlak((-BAK, laag, d1), (BAK, laag, d1), (BAK, hoog, d1), (-BAK, hoog, d1))
    vlak((-BAK, laag, d0), (-BAK, laag, d1), (-BAK, hoog, d1), (-BAK, hoog, d0))
    vlak((BAK, laag, d1), (BAK, laag, d0), (BAK, hoog, d0), (BAK, hoog, d1))
    vlak((-KOM, bodem, d0+.001), (KOM, bodem, d0+.001), (KOM, hoog, d0+.001), (-KOM, hoog, d0+.001))
    kom(d0, e, 1)
    n = 14 if fijn else 8
    rand = [(ROND, KOZIJN)]+[(ROND*cos(pi*j/n), RECHT-ROND*sin(pi*j/n)) for j in range(n+1)]+[(-ROND, KOZIJN)]
    # Bovenvlak in drie delen rond de uitholling, dan de zijkant.
    vlak((ROND, hoog, KOZIJN), (ROND, hoog, RECHT), (KOM, hoog, RECHT), (KOM, hoog, KOZIJN))
    vlak((-KOM, hoog, KOZIJN), (-KOM, hoog, RECHT), (-ROND, hoog, RECHT), (-ROND, hoog, KOZIJN))
    midden = [(-KOM, RECHT), (-KOM, KOM_BINNEN), (KOM, KOM_BINNEN), (KOM, RECHT)]
    vlak(*[(x, hoog, d) for x, d in rand[1:-1]+midden])
    for (a, p), (b, q) in zip(rand, rand[1:]):
        vlak((a, laag-.02, p), (a, hoog, p), (b, hoog, q), (b, laag-.02, q))
    kom(KOZIJN, KOM_BINNEN, -1)


def luik(B, h, lijn, fijn):
    """Gesloten luikje achter het kozijn. Op F65730 is het rechter hoekloket dicht, op ZN36252 het linker."""
    laag, geboorte, n = h.blad+DREMPEL, h.z+TOP-BOOG, 16 if fijn else 10
    d = KOZIJN+.004
    B.vlak("loketluik", [lijn.p(-BOOG, laag, d), lijn.p(BOOG, laag, d)]
           + [lijn.p(BOOG*cos(pi*j/n), geboorte+BOOG*sin(pi*j/n), d) for j in range(n+1)])
    B.sdoos(lijn, HOUT, -BOOG, BOOG, laag, laag+.075, d, d+.014)
