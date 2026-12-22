"""B1.7.3 Kast en betimmering: panelen, stijlen, lijsten, zijschotten en het schrijfblad."""
from ..geo import Stelsel

# De banden hieronder zijn getekend vanaf de onderkant van de kroonlijst.
KROON = .128


def bouw(B, h):
    from ..interieur_inrichting import paneel, glasdeur, kroon
    st, z, blad, lijst = h.st, h.z, h.blad, h.lijst-KROON
    for links, rechts, u in h.vakken():
        for j in range(4):
            w = (rechts-links)/4
            x = links+(j+.5)*w
            paneel(B, st, x, w, z+.12, blad-z-.205)
            B.sdoos(st, "lijst", x-.08, x+.08, z+.359, blad-.24, .002, .015)
        for x in (links, u-.335, u+.335, rechts):
            B.sdoos(st, "eiken", x-.049, x+.049, blad, lijst, -.13, .046, True)
            B.sdoos(st, "lijst", x-.027, x+.027, blad+.12, lijst-.19, .045, .066)
            for hh in (blad+.076, blad+.6, lijst-.244):
                B.sdoos(st, "lijst", x-.064, x+.064, hh-.034, hh+.034, -.09, .079, True)
    for hh, hoog, d, mat in [(z, .123, .077, "eiken"), (blad-.128, .06, .118, "lijst"),
                             (lijst-.49, .063, .055, "lijst"), (lijst-.163, .145, .102, "eiken"),
                             (lijst-.02, .087, .162, "lijst"), (lijst+.07, .058, .202, "eiken")]:
        h.band(B, mat, -h.eind, h.eind, hh, hh+hoog, -.126, d)
    for j in range(92):
        x = h.eind*((j+.5)/46-1)
        B.sdoos(st, "lijst", x-.039, x+.039, lijst-.094, lijst, .096, .138)
    # Zijschotten op de zuilas: drie vakken, de deur in het middelste (959-3210, F65731).
    for s, x in zip((-1, 1), h.assen):
        zij = Stelsel((x, h.zij[0], 0), (s, 0, 0))
        breed = h.zij[1]-h.zij[0]
        for j in range(3):
            glasdeur(B, zij, s*breed*(j+.5)/3, breed/3, z, lijst-z)
        kroon(B, zij, min(0, s*breed), max(0, s*breed), lijst)
    dwarsschot(B, h, lijst)
    muurstuk(B, h)
    schrijfblad(B, h)


def muurstuk(B, h):
    """Muur tussen de respond en de perronwand (959-3210, F65731), tot boven de kap.

    Hoort bij de bogen (B1.5). Staat hier zolang die het stuk niet maken: anders kijk je het bureau in.
    """
    for s, x in zip((-1, 1), h.assen):
        muur = Stelsel((x-s*.035, h.zij[1]+h.straal, 0), (s, 0, 0))
        B.sdoos(muur, "kalk", *sorted((0, s*(h.achter+.025-h.zij[1]-h.straal))), h.z,
                h.lijst+h.g["kap_m"]+.25, -.3, .3, True)


def dwarsschot(B, h, lijst):
    """Smal schot haaks op de zuil, waar de ronding van het front tegen eindigt: stijl, licht, stijl."""
    for s, x in zip((-1, 1), h.assen):
        dwars = Stelsel((x, h.zuil-.09, 0), (0, -1, 0))
        rand = [s*(q-h.assen[1]) for q in (4.29, 4.41, 4.55, h.assen[1]-h.straal*.94)]
        for a, b in ((0, 1), (2, 3)):
            B.sdoos(dwars, "eiken", *sorted((rand[a], rand[b])), h.z, lijst, -.18, 0, True)
        u0, u1 = sorted(rand[1:3])
        B.sdoos(dwars, "eiken", u0, u1, h.z, h.blad, -.12, -.06, True)
        B.sdoos(dwars, "ruit", u0, u1, h.blad, lijst, -.093, -.087, True)
        B.sdoos(dwars, "eiken", u0, u1, lijst-.1, lijst, -.15, -.03, True)


def schrijfblad(B, h):
    """Schuin schrijfblad met opstaande rand voor het hoekloket (ZN36252)."""
    z, blad = h.z, h.blad
    for s in (-1, 1):
        u = s*(h.st.half+h.bocht*.50)
        lijn = Stelsel(h.st.p(u, 0, h.uit+.54), (s, -1, 0))
        for x in (-.277, .277):
            for d in (-.145, .145):
                B.staaf("brons", lijn.p(x, z, d), lijn.p(x, blad-.026, d), .021, 8)
            B.staaf("brons", lijn.p(x, z+.13, -.15), lijn.p(x, z+.13, .15), .019, 8)
        B.sdoos(lijn, "lijst", -.325, .325, blad-.19, blad-.061, -.18, .18, True)
        for hoog, mat in ((0, "eiken"), (.034, "marmer")):
            B.hex(mat, *[[lijn.p(x, blad+hoog-.29*d+k, d) for x, d in
                           ((-.34, -.21), (.34, -.21), (.34, .21), (-.34, .21))]
                          for k in (-.033, 0)])
        B.sdoos(lijn, "eiken", -.34, .34, blad+.045, blad+.21, -.212, -.189, True)
