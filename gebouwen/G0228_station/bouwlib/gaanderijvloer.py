"""Loopstroken van blad 3211. De originele rand, zuiltjes en steenband blijven op hun plaats."""


def vloer(B, st, u0, u1, z, diep, lijst, rijen, steek=.171, aantal=None):
    # De voegsteek volgt het blad. Kleur, diepte en velling blijven proefmaten.
    if aantal is None:
        aantal = round((u1-u0) / steek)
    if aantal < 1 or not 0 <= lijst < diep:
        raise ValueError("Controleer de maat van de gaanderij")
    dx, dy = (u1-u0)/aantal, (diep-lijst)/rijen
    fijn = B.detail > 1 and B.rijk
    breedte = .0016
    def vlak(u, v, a, b, h):
        return [st.p(u,h,-a), st.p(v,h,-a), st.p(v,h,-b), st.p(u,h,-b)]
    if lijst:
        B.vlak("steen", vlak(u0, u1, 0, lijst, z))
    for j in range(rijen):
        a, b = lijst+j*dy, lijst+(j+1)*dy
        la, lb = a+(breedte if j else 0), b-(breedte if j+1<rijen else 0)
        if not fijn and j:
            B.vlak("voeg", vlak(u0, u1, a-breedte, a+breedte, z))
        for i in range(aantal):
            u, v = u0+i*dx, u0+(i+1)*dx
            lu, lv = u+(breedte if i else 0), v-(breedte if i+1<aantal else 0)
            top = vlak(lu, lv, la, lb, z)
            B.vlak("steen", top)
            if not fijn:
                if i:
                    B.vlak("voeg", vlak(u-breedte, u+breedte, la, lb, z))
                continue
            # Elk tegelvlak heeft een velling tot halverwege de naad.
            # De uiterste randen sluiten vlak aan tegen de ongewijzigde lijst.
            rug = vlak(u, v, a, b, z-.0012)
            for k, rand in enumerate((i == 0 or j == 0, i+1 == aantal or j == 0,
                                      i+1 == aantal or j+1 == rijen, i == 0 or j+1 == rijen)):
                if rand:
                    rug[k].z = z
            for k, maak in enumerate((j > 0, i+1 < aantal, j+1 < rijen, i > 0)):
                if maak:
                    B.vlak("voeg", [rug[k], rug[(k+1)%4], top[(k+1)%4], top[k]])


def drempels(B, p, g):
    """Passtukken tussen de drie velden. Bestaande dagkanten op hun plaats laten."""
    from .geo import Stelsel
    laag, hoog = p.z+p.data["zuilen"]["muurstuk_hoog_m"], p.z+g["rand_m"][0]
    voor, achter = g["perron"]["doorgang_m"]
    half = g["vakken"]["muur_m"]/2-.08   # dezelfde opleg als in de twee rand() aanroepen
    if half <= 0 or laag >= hoog:
        raise ValueError("Controleer opleg op muurstuk achter de zuil")
    for x in p.assen:
        # Op 3211 zijn driemaal drie vakken zichtbaar tussen de dagkanten.
        st = Stelsel((x, voor, 0), (0, -1, 0))
        vloer(B, st, -half, half, hoog, achter-voor, 0, 3, aantal=3)
        for y, s in ((voor, 1), (achter, -1)):
            B.vlak("steen", [(x-half,y,laag), (x+half,y,laag), (x+half,y,hoog), (x-half,y,hoog)][::s])
    # De kopwand ligt bij de vloer achter het bovenvlak van de liseen.
    # Vul vanaf het einde van de liseen tot de binnenzijde van de perronwand.
    m = p.data["kopwanden"]
    eind = m["hoekliseen_m"][-1][1]
    wand = p.achter-p.data["wandpijlers"]["perron"]["vlak_m"]
    onder = p.z+g["rand_m"][1]
    for x, s in ((p.h,1), (p.l,-1)):
        b = x-s*m["vlak_m"]
        a = b-s*(m["voor_m"]-.02)
        for z, k in ((hoog,1), (onder,-1)):
            B.vlak("steen", [(a,eind,z), (b,eind,z), (b,wand,z), (a,wand,z)][::s*k])
