"""A6.4 Postingang en A6.5 brievenbus in de rechtervleugel.

Naar 959-3205 (voorgevel, 59 px/m) en 959-3203 (plattegrond, 59 px/m). Hoogten gelden vanaf het trottoir zoals 3205
het bij de ingang tekent (het blad ligt iets gedraaid). De uitgevoerde maten zijn gemeten op
F65726 (1893-1894) en GN8177 (ca. 1930), elk met een eigen camera die op de vensters, speklagen en regenpijpen van deze
vleugel is geijkt (rest 0,02 m). Waar beide foto's hetzelfde geven en de tekening iets anders, volgt het model de foto's.
Alle u-maten zijn halve breedten uit de as van de ingang, d is de diepte ten opzichte van het voorvlak (- = naar binnen).
"""
import functools
import math
import random
from .beelden.klei import Klei, zet
from .geo import Stelsel, gevel
from .penanten import fijn

STEEN = "natuursteen"
LICHT_HOUT = "luifelrand"                              # licht geschilderd kozijn (F65726, GN8177); de kleur is C
GRAUW = "perron"                                       # effen grijs voor de kastjes; de kleur is C
WAPEN = "steen_zwart"                                  # verweerde steen: op GN8177 en GN8178 even donker als de baksteen. C
# Speklagen van dit risaliet: onderkant, hoogte. 3205, F65726 en GN8177 geven dezelfde vijf, op 0,03 m. A.
LAGEN = [(1.96, .21), (2.80, .20), (3.63, .21), (4.56, .21), (5.50, .22)]
# Plint: metselwerk met een lichte band en een schuine afzaat (3205; de lagen baksteen zijn op GN8177 te tellen). B.
PLINT_UIT, PLINT_Z = .12, (1.08, 1.18, 1.32)
VOETBLOK = 1.62                                        # tot hier loopt de voet van de dagkant schuin terug
# Dagkant: vier sprongen, van buiten naar binnen: halve breedte, van diepte, tot diepte. 3205 tekent de buitenste 1,125 en
# 3203 0,96; de foto's geven 1,07 bij de speklagen en 1,03 bij de boog. De diepte volgt uit de verschuiving tussen beide
# foto's: het drielicht ligt 0,2 tot 0,25 m en de deur 0,6 m achter het voorvlak (3203: 0,5 m tot de deur). B.
NIS = [(1.06, 0, .08), (.98, .08, .14), (.905, .14, .19), (.83, .19, .24)]
# De voet staat onder de afzaat naar binnen: 1,0 / 0,885 / 0,81 op 3205. Rechts is hij smaller uitgevoerd: F65726 (van
# rechts gezien) en GN8177 (van links) geven daar voor de drempel allebei 0,65 tot 0,68 en voor de trede ervoor 0,80. B.
VOET = {-1: (1.0, .885, .81), 1: (1.0, .80, .68)}
ACHTER = NIS[-1][2]                                    # vlak met de deurboog en het blinde drielicht
# Grote boog: één middelpunt, een straal per sprong. De kruin is 6,17 m op F65726 en 6,19 m op GN8177, de geboorte 5,84 en
# 5,87 m op 0,96 uit de as. 3205 tekent hem flauwer en hoger (kruin 6,32 m, straal 1,97 m). A.
BOOG_Z, BOOG_R = 4.58, (1.595, 1.55, 1.51, 1.47)
BAND_R, LIJST_R = 1.80, 1.905                          # buitenkant van de boogstenen en van de waterlijst (6,48 m; 3205: 6,61)
DEUR = dict(half=.81, z=3.37, kruin=3.60, band=.20)    # opening in het achtervlak; boogstenen erboven
BLAD = dict(half=.72, z=3.31, kruin=3.50, d=.59)       # de twee deurvleugels samen
DORPEL = .79
LICHTEN = [(-.57, .36, 5.76), (0, .38, 5.94), (.57, .36, 5.76)]        # hart, breedte, kruin (foto's; 3205: 5,86 en 5,985). A
LICHT_Z, LICHT_PIJL, LICHT_DIEP = 4.05, .10, .10
STAP_U, STAP_D = 1.83, .26                             # het risaliet springt in twee stappen naar voren (3203). A
PIJP_U = 2.0                                           # regenpijpen (F65726, GN8177: 1,99 tot 2,04; 3205 tekent ze ook). A
LIJST_Z = 6.73                                         # onderkant van de lijst onder het dakhuis (3205 6,74; foto's 6,72 en 6,74). A


def _straal(half, pijl):
    return (half * half + pijl * pijl) / (2 * pijl)


def _boog(uc, zc, r, a0, a1, n):
    """n+1 punten op een cirkel; de hoek loopt vanaf de kruin, positief naar rechts."""
    return [(uc + r * math.sin(a0 + (a1 - a0) * i / n), zc + r * math.cos(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def _segment(uc, half, zg, kruin, n):
    """Segmentboog van links naar rechts."""
    r = _straal(half, kruin - zg)
    a = math.asin(half / r)
    return _boog(uc, kruin - r, r, -a, a, n)


def _strook(B, st, mat, p, q, dp, dq):
    """Vlakken tussen twee even lange lijnen p (diepte dp) en q (diepte dq), links naar rechts, q boven of voor p."""
    for a, b, c, d in zip(p, p[1:], q[1:], q):
        B.vlak(mat, [st.p(*a, dp), st.p(*b, dp), st.p(*c, dq), st.p(*d, dq)])


def _boogsteen(B, st, mat, uc, zc, r0, r1, a0, a1, d0, d1, n=1):
    """Eén steen (of een reeks bakstenen) in een boogband, van diepte d0 tot d1 naar voren."""
    p, q = _boog(uc, zc, r0, a0, a1, n), _boog(uc, zc, r1, a0, a1, n)
    _strook(B, st, mat, p, q, d1, d1)
    _strook(B, st, mat, p[::-1], p[::-1], d0, d1)
    _strook(B, st, mat, q, q, d1, d0)
    for (a, b) in ((q[0], p[0]), (p[-1], q[-1])):
        B.vlak(mat, [st.p(*a, d0), st.p(*b, d0), st.p(*b, d1), st.p(*a, d1)])


def _boogband(B, st, uc, zc, r0, r1, eind, sluit, licht, d, n):
    """Boogstenen om en om: een sluitsteen, baksteen, een smal licht blok en weer baksteen (3205, F65726)."""
    a, (b, c) = sluit, licht
    for p, q in ((-eind, -c), (-b, -a), (a, b), (c, eind)):
        _boogsteen(B, st, "baksteen", uc, zc, r0, r1, p, q, d, d + .008, n)
    for p, q in ((-c, -b), (b, c)):
        _boogsteen(B, st, STEEN, uc, zc, r0, r1, p, q, d, d + .022)
    _boogsteen(B, st, STEEN, uc, zc, r0, r1, -a, a, d, d + .035)


def _lagen(z0, z1, onder="baksteen"):
    """Stukken (z0, z1, materiaal) van een wang, met de speklagen erin."""
    uit, z = [], z0
    for zb, h in LAGEN:
        if zb >= z and zb + h <= z1:
            uit += [(z, zb, onder), (zb, zb + h, STEEN)]
            z = zb + h
    return uit + [(z, z1, onder)]


def _voet(B, st, uc, half):
    """Plint met lijst en afzaat aan weerszijden, en de voet van de dagkant die naar boven toe wijder wordt."""
    za, zb, zc = PLINT_Z
    # profiel van de dagkant (halve breedte, diepte naar voren), onder en boven even veel punten
    boven = [q for h, d0, d1 in NIS for q in ((h, -d0), (h, -d1))] + [(DEUR["half"], -ACHTER), (DEUR["half"], -BLAD["d"])]
    diepten = (PLINT_UIT,) + tuple(d for _, d in boven[1:])
    f = (zc - zb) / (VOETBLOK - zb)
    for s in (-1, 1):
        a, b, c = VOET[s]
        onder = list(zip((a, a, a, a, b, b, b, b, c, c), diepten))
        mid = [(a + (c - a) * f, b + (d - b) * f) for (a, b), (c, d) in zip(onder, boven)]
        mid[0] = (mid[0][0], 0.0)

        def p(u, z, d):
            return st.p(uc + s * u, z, d)

        def vlak(mat, pts):
            B.vlak(mat, pts if s > 0 else pts[::-1])
        buiten = half + PLINT_UIT
        for z0, z1, uit, mat in ((0, za, 0, "baksteen"), (za, zb, .015, STEEN)):
            B.sdoos(st, mat, uc + s * (1.0 - uit), uc + s * (buiten + uit), z0, z1, -ACHTER, PLINT_UIT + uit)
        # afzaat: voorkant en buitenkant
        vlak(STEEN, [p(1.0, zb, PLINT_UIT), p(buiten, zb, PLINT_UIT), p(half, zc, 0), p(mid[0][0], zc, 0)])
        vlak(STEEN, [p(buiten, zb, PLINT_UIT), p(buiten, zb, -STAP_D), p(half, zc, -STAP_D), p(half, zc, 0)])
        # het blok naast de dagkant
        w = 1.27
        a, b = [(mid[0][0], zc), (w, zc), (w, VOETBLOK), (NIS[0][0], VOETBLOK)], .02
        vlak(STEEN, [p(*q, b) for q in a])
        vlak(STEEN, [p(w, zc, b), p(w, zc, 0), p(w, VOETBLOK, 0), p(w, VOETBLOK, b)])
        vlak(STEEN, [p(w, VOETBLOK, b), p(w, VOETBLOK, 0), p(NIS[0][0], VOETBLOK, 0), p(NIS[0][0], VOETBLOK, b)])
        # de sprongen: eerst recht, dan schuin terug naar het profiel erboven
        for laag, hoger, z0, z1 in ((onder, onder, 0, zb), (onder, mid, zb, zc), (mid, boven, zc, VOETBLOK)):
            for (a, da), (b, db), (c, dc), (e, de) in zip(laag, laag[1:], hoger[1:], hoger):
                if abs(a - b) + abs(da - db) + abs(c - e) + abs(dc - de) < 1e-6 or (z1 == zb and a == b == 1.0):
                    continue            # de eerste wang is onderaan de zijkant van de plint
                for y0, y1, mat in (((0, za, "baksteen"), (za, zb, STEEN)) if z1 == zb else ((z0, z1, STEEN),)):
                    vlak(mat, [p(b, y0, db), p(a, y0, da), p(e, y1, de), p(c, y1, dc)])


def _nis(B, st, uc, n):
    """Wangen en sprongen van de dagkant boven de voet, met de grote boog en de speklagen."""
    for k, (half, d0, d1) in enumerate(NIS):
        r = BOOG_R[k]
        a = math.asin(half / r)
        zg = BOOG_Z + r * math.cos(a)
        b = _boog(uc, BOOG_Z, r, -a, a, n)
        volgend = NIS[k + 1][0] if k + 1 < len(NIS) else None
        for za, zb, mat in _lagen(VOETBLOK, zg):
            for s in (-1, 1):
                u = uc + s * half
                w = [st.p(u, za, -d1), st.p(u, za, -d0), st.p(u, zb, -d0), st.p(u, zb, -d1)]
                B.vlak(mat, w if s > 0 else w[::-1])
        _strook(B, st, "baksteen", b[::-1], b[::-1], -d1, -d0)
        if volgend is None:
            continue
        a2 = math.asin(volgend / BOOG_R[k + 1])
        zg2 = BOOG_Z + BOOG_R[k + 1] * math.cos(a2)
        for za, zb, mat in _lagen(VOETBLOK, zg2):
            for s in (-1, 1):
                u0, u1 = sorted((uc + s * volgend, uc + s * half))
                B.vlak(mat, [st.p(u0, za, -d1), st.p(u1, za, -d1), st.p(u1, zb, -d1), st.p(u0, zb, -d1)])
        c = _boog(uc, BOOG_Z, BOOG_R[k + 1], -a2, a2, n)
        _strook(B, st, "baksteen", c, b, -d1, -d1)
        for s, x, y in ((-1, b[0], c[0]), (1, b[-1], c[-1])):          # de driehoek tussen de twee geboorten
            t = [st.p(*x, -d1), st.p(x[0], zg2, -d1), st.p(*y, -d1)]
            B.vlak("baksteen", t if s < 0 else t[::-1])


def _boven_de_nis(B, st, uc, top, n):
    """Metselwerk tussen de grote boog en de voet van het dakhuis, boogstenen, sluitsteen en waterlijst."""
    half, r = NIS[0][0], BOOG_R[0]
    a = math.asin(half / r)
    b = _boog(uc, BOOG_Z, r, -a, a, n)
    _strook(B, st, "baksteen", b, [(u, top) for u, _ in b], 0, 0)
    # zijvlakken van de geboorte tot de bovenrand zitten in de muurdelen links en rechts
    _boogband(B, st, uc, BOOG_Z, r, BAND_R, a, .142, (.345, .455), 0, 5 if fijn(B) else 2)
    # sluitsteen: 0,30 m op 3205, 0,48 m op F65726 en GN8177. Het beeldhouwwerk is op 3205 een krabbel: loofwerk in reliëf. C.
    if fijn(B):
        zet(B, Stelsel(st.p(uc, BOOG_Z + r + .008, .033), st.n), STEEN, loofwerk(900), schaal=.29, breed=1.5, ribbe=50)
    # waterlijst: schuin van boven, met een dagkant eronder; aan het eind een kort stuk horizontaal
    e = math.asin(1.27 / LIJST_R)
    m = 2 * n if fijn(B) else n
    p, q = _boog(uc, BOOG_Z, BAND_R, -e, e, m), _boog(uc, BOOG_Z, LIJST_R, -e, e, m)
    tus = _boog(uc, BOOG_Z, BAND_R + .05, -e, e, m)
    _strook(B, st, STEEN, p[::-1], p[::-1], 0, .075)
    _strook(B, st, STEEN, p, tus, .075, .085)
    _strook(B, st, STEEN, tus, q, .085, 0)
    zl = q[0][1]
    for s in (-1, 1):
        u0, u1 = sorted((uc + s * 1.13, uc + s * 1.33))
        B.sdoos(st, STEEN, u0, u1, zl - .1, zl, 0, .07)
        u0, u1 = sorted((uc + s * 1.03, uc + s * 1.24))
        B.sdoos(st, STEEN, u0, u1, 5.72, zl - .1, 0, .02)


def _achtervlak(B, st, uc, n):
    """Het vlak achter in de nis: deurboog, dorpel en het blinde drielicht."""
    half, d = NIS[-1][0], -ACHTER
    r = BOOG_R[-1]
    a = math.asin(half / r)

    def boven(u):
        return BOOG_Z + math.sqrt(max(r * r - (u - uc) ** 2, 0))
    # smalle stroken naast de deur, en het vlak boven de deurboog
    dh = DEUR["half"]
    for za, zb, mat in _lagen(VOETBLOK, DEUR["z"]):
        for s in (-1, 1):
            u0, u1 = sorted((uc + s * dh, uc + s * half))
            B.vlak(mat, [st.p(u0, za, d), st.p(u1, za, d), st.p(u1, zb, d), st.p(u0, zb, d)])
    zd = 3.92
    b = _segment(uc, dh, DEUR["z"], DEUR["kruin"], n)
    _strook(B, st, "baksteen", b, [(u, zd) for u, _ in b], d, d)
    for s in (-1, 1):
        u0, u1 = sorted((uc + s * dh, uc + s * half))
        B.vlak("baksteen", [st.p(u0, DEUR["z"], d), st.p(u1, DEUR["z"], d), st.p(u1, zd, d), st.p(u0, zd, d)])
    # dagkant van de deur tot het kozijn: licht op F65726 en GN8177, dus natuursteen
    e = -BLAD["d"] + .05
    for s in (-1, 1):
        w = [st.p(uc + s * dh, VOETBLOK, e), st.p(uc + s * dh, VOETBLOK, d), st.p(uc + s * dh, DEUR["z"], d), st.p(uc + s * dh, DEUR["z"], e)]
        B.vlak(STEEN, w if s > 0 else w[::-1])
    _strook(B, st, "baksteen", b[::-1], b[::-1], e, d)
    rd = _straal(dh, DEUR["kruin"] - DEUR["z"])
    _boogband(B, st, uc, DEUR["kruin"] - rd, rd, rd + DEUR["band"], math.asin(dh / rd), .065, (.25, .37), d, 4 if fijn(B) else 1)
    # dorpel: loopt schuin af en steekt voor het metselwerk uit
    z0, z1 = zd, LICHT_Z
    prof = [(z0, .07), (z1 - .03, .085), (z1, .02)]
    B.vlak(STEEN, [st.p(uc - half, z0, d), st.p(uc + half, z0, d), st.p(uc + half, z0, d + .07), st.p(uc - half, z0, d + .07)])
    for (za, da), (zb, db) in zip(prof, prof[1:] + [(z1, -LICHT_DIEP)]):
        B.vlak(STEEN, [st.p(uc - half, za, d + da), st.p(uc + half, za, d + da), st.p(uc + half, zb, d + db), st.p(uc - half, zb, d + db)])
    _drielicht(B, st, uc, half, boven, d, n)


def _drielicht(B, st, uc, half, boven, d, n):
    """Drie blinde lichten. F65726 toont in 1893-1894 metselwerk en geen glas; 3205 arceert ze als vensters."""
    m = 6 if fijn(B) else 3
    schuin = .045                         # de stijlen zijn aan weerskanten afgeschuind
    rand = -half
    for uw, b, kruin in LICHTEN:
        w = b / 2
        bi = _segment(uc + uw, w, kruin - LICHT_PIJL, kruin, m)
        bu = _segment(uc + uw, w + schuin, kruin - LICHT_PIJL, kruin + schuin, m)
        z0, zg = LICHT_Z, kruin - LICHT_PIJL
        u0 = uc + uw - w - schuin
        # stijl links van dit licht, en de muur boven het licht tot de grote boog
        B.vlak("baksteen", [st.p(uc + rand, z0, d), st.p(u0, z0, d), st.p(u0, zg, d), st.p(uc + rand, zg, d)])
        B.vlak("baksteen", [st.p(uc + rand, zg, d), st.p(u0, zg, d), st.p(u0, boven(u0), d), st.p(uc + rand, boven(uc + rand), d)])
        rand = uw + w + schuin
        _strook(B, st, "baksteen", bu, [(u, boven(u)) for u, _ in bu], d, d)
        # afgeschuinde kant en het blinde vlak
        omtrek_i = [(uc + uw - w, z0)] + bi + [(uc + uw + w, z0)]
        omtrek_u = [(uc + uw - w - schuin, z0)] + bu + [(uc + uw + w + schuin, z0)]
        _strook(B, st, "baksteen", omtrek_i, omtrek_u, d - LICHT_DIEP, d)
        B.vlak("baksteen", [st.p(*q, d - LICHT_DIEP) for q in omtrek_i[::-1]])
    B.vlak("baksteen", [st.p(uc + rand, LICHT_Z, d), st.p(uc + half, LICHT_Z, d), st.p(uc + half, boven(uc + half), d), st.p(uc + rand, boven(uc + rand), d)])
    if B.detail < 2:
        return
    # lichte blokjes: onder aan de stijlen, halverwege en bij de aanzet van de boogjes (F65726; de middelste ook op GN8178)
    for u, w in ((-.32, .075), (.32, .075), (-.85, .03), (.85, .03)):
        kop = min(boven(uc + u + math.copysign(w, u)) - .01, 5.92)
        rij = [(4.05, 4.22), (4.76, 4.96)] + ([(5.65, kop)] if abs(u) < .5 else [])
        for za, zb in rij:
            B.sdoos(st, STEEN, uc + u - w, uc + u + w, za, zb, d, d + .018)


def _deur(B, st, uc):
    """Dubbele paneeldeur zonder glas: twee rijen panelen per vleugel, drie hoog (3205). Beide vleugels staan dicht."""
    h, d = BLAD["half"], -BLAD["d"]
    n = 8 if fijn(B) else 4
    boog = _segment(uc, h, BLAD["z"], BLAD["kruin"], n)
    B.vlak("deur", [st.p(uc - h, DORPEL, d), st.p(uc + h, DORPEL, d)] + [st.p(*q, d) for q in boog[::-1]])
    # licht kozijn tussen de natuurstenen dagkant en de deur
    dh = DEUR["half"]
    buiten = _segment(uc, dh, DEUR["z"], DEUR["kruin"], n)
    e = d + .05
    for s in (-1, 1):
        u0, u1 = sorted((uc + s * h, uc + s * dh))
        B.sdoos(st, LICHT_HOUT, u0, u1, DORPEL, BLAD["z"], d, e)
        t = [st.p(uc + s * h, BLAD["z"], e), st.p(uc + s * dh, BLAD["z"], e), st.p(uc + s * dh, DEUR["z"], e)]
        B.vlak(LICHT_HOUT, t if s > 0 else t[::-1])         # de hoek tussen de stijl en de boog
    _strook(B, st, LICHT_HOUT, boog, buiten, e, e)
    _strook(B, st, LICHT_HOUT, boog[::-1], boog[::-1], d, e)
    if B.detail < 2:
        return
    rb = _straal(h, BLAD["kruin"] - BLAD["z"])

    def top(u):
        return BLAD["kruin"] - rb + math.sqrt(rb * rb - u * u)
    voor = d + .028
    for s in (-1, 1):
        # stijlen, dan de dorpels ertussen; de panelen liggen daardoor verdiept
        for a, b in ((.05, .125), (.37, .41), (.64, h)):
            u0, u1 = sorted((uc + s * a, uc + s * b))
            B.sdoos(st, "deur", u0, u1, DORPEL, top(b) if b < h else BLAD["z"], d, voor)
        for a, b, kop in ((.125, .37, 3.36), (.41, .64, 3.24)):
            u0, u1 = sorted((uc + s * a, uc + s * b))
            for z0, z1 in ((DORPEL, .99), (1.57, 1.63), (2.80, 2.85)):
                B.sdoos(st, "deur", u0, u1, z0, z1, d, voor)
            B.sdoos(st, "deur", u0, u1, kop, top(b) - .002, d, voor)
            if fijn(B):
                for z0, z1 in ((.99, 1.57), (1.63, 2.80), (2.85, kop)):
                    B.sdoos(st, "deur", u0 + .035, u1 - .035, z0 + .035, z1 - .035, d, d + .016)
    B.sdoos(st, "deur", uc - .05, uc + .05, DORPEL, top(.05), d, d + .045)          # de naald


def _treden(B, st, uc):
    """Vier optreden. 3205 tekent de onderste twee 2,44 en 3,01 m breed, 3203 één brede trede van 1,9 m voor de gevel.

    De voorkanten en de rechter einden zijn gemeten door F65726 en GN8177 te kruisen (kruisfout 0 tot 0,03 m): 0,68, 0,77,
    0,92 en 1,02 m rechts van de as en -0,32, -0,01, +0,36 en +0,51 m voor de muur; het model neemt vaste
    aantreden van 0,30 m. Links staat er op F65726 groen voor; daar geldt GN8177. B.
    """
    for u0, u1, z0, z1, d0, d1 in ((-1.08, 1.02, 0, .19, .10, .58), (-.92, .92, .19, .39, -.10, .28),
                                   (-.885, .77, .19, .60, -.40, -.02), (-.81, .68, .39, DORPEL, -.62, -.32)):
        B.sdoos(st, "hardsteen", uc + u0, uc + u1, z0, z1, d0, d1)


# Schild: halve omtrek vanaf de punt onder (GN2935, GN44447: brede ronde onderkant, taille en uitstaande bovenhoeken). C.
SCHILD = [(0, 0), (.24, .025), (.40, .12), (.485, .27), (.465, .39), (.39, .51), (.365, .60), (.385, .72), (.455, .84), (.475, .92),
          (.42, .945), (.28, .905), (.13, .925), (0, .94)]


@functools.lru_cache(maxsize=2)
def schild(doel):
    k = Klei((-.56, -.06, -.04), (.56, .26, 1.18), .011)
    omtrek = SCHILD + [(-x, z) for x, z in SCHILD[-2:0:-1]]

    def bol(x, z):
        return .085 - .22 * x * x - .10 * (z - .45) ** 2
    k.plaat(omtrek, bol, .06, .01, .015)
    rand = omtrek + omtrek[:1]
    k.streng([(x * .955, float(bol(x, z)) + .026, .47 + (z - .47) * .955) for x, z in rand], .022, .006, n=2)
    # De omtrek is van GN2935. Welk wapen het is, blijkt uit geen enkele bron: op de foto's is de voorstelling niet te lezen.
    # Daarom alleen een ongelijk, verweerd vlak zonder figuur: een herkenbaar wapen zou verzonnen zijn. C.
    gok = random.Random(44)
    for rij in range(7):
        for kol in range(6):
            x, z = -.36 + .144 * kol + gok.uniform(-.045, .045), .13 + .115 * rij + gok.uniform(-.035, .035)
            if abs(x) < .33 - (.05 if .42 < z < .7 else 0) and (x / .42) ** 2 + ((z - .5) / .47) ** 2 < 1:
                k.bol((x, float(bol(x, z)) + gok.uniform(-.006, .012), z), (gok.uniform(.05, .09), .034, gok.uniform(.05, .09)), .03)
    # een kroon met beugels; op de foto's alleen als bult boven het schild te zien
    k.streng([(-.17, .09, .955), (0, .125, .945), (.17, .09, .955)], .026, .015)
    for x in (-.15, 0, .15):
        k.streng([(x, .11, .97), (x * 1.15, .125, 1.03), (0, .115, 1.085)], .02, .015)
    k.bol((0, .115, 1.10), .03, .012)
    return k.net(doel)


@functools.lru_cache(maxsize=4)
def loofwerk(doel):
    """Twee krullende bladeren om een knop: het reliëf op de brievenbus en, kleiner, op de sluitsteen. C.

    3205 tekent krullen om een speerpunt. Op F65726 is op dezelfde plek een lichte bult met een donkere vlek eronder te zien.
    """
    k = Klei((-.27, -.03, -.03), (.27, .12, .58), .006)
    for s in (-1, 1):
        # groot blad dat naar binnen krult, met een kort blad eronder en een lob naar buiten
        k.streng([(0, 0, .02), (s * .06, .008, .06), (s * .125, .012, .14), (s * .15, .014, .24), (s * .12, .018, .315), (s * .07, .022, .30), (s * .068, .026, .25)],
                 [.026, .034, .036, .030, .024, .022, .026], .008)
        k.streng([(s * .02, 0, .03), (s * .10, .004, .045), (s * .18, .010, .085), (s * .215, .016, .15)], [.022, .028, .026, .010], .008)
        k.streng([(s * .13, .006, .20), (s * .185, .010, .26), (s * .19, .016, .34)], [.022, .024, .008], .008)
    k.streng([(0, 0, .03), (0, .008, .16), (0, .010, .30)], [.024, .018, .012], .008)
    # de knop loopt naar boven spits toe en steekt uit: de schaduw valt eronder
    k.streng([(0, .02, .345), (0, .036, .385), (0, .022, .45), (0, .008, .495)], [.034, .052, .034, .008], .01)
    return k.net(doel)


def _kastje(B, st, u, z0, z1, breed=.47, diep=.25):
    """Metalen kastje op de pijler (GN8177): lichte voorkant met een wit etiket, donkere onderrand. De functie is niet bekend.
    Het materiaal is het effen grijs van de omgeving: de kleur is van een zwart-witfoto geschat. C.
    """
    B.sdoos(st, GRAUW, u - breed / 2, u + breed / 2, z0, z1, 0, diep)
    B.sdoos(st, GRAUW, u - breed / 2 - .02, u + breed / 2 + .02, z1, z1 + .03, 0, diep + .02)
    B.vlak(GRAUW, [st.p(u - breed / 2, z0, 0), st.p(u + breed / 2, z0, 0), st.p(u + breed / 2, z0, diep), st.p(u - breed / 2, z0, diep)])
    B.sdoos(st, "paal_wit", u - .02, u + .11, z0 + .34, z0 + .68, diep, diep + .008)
    B.sdoos(st, "steen_zwart", u - breed / 2 + .03, u + breed / 2 - .03, z0 - .06, z0, 0, diep - .05)


def _stap(B, st, uc, half, diep):
    """De eerste stap van het risaliet, aan weerszijden, met de speklagen (3203: 0,14 m voor het muurvlak)."""
    top = 6.5
    for s in (-1, 1):
        a, b = uc + s * half, uc + s * STAP_U
        for za, zb, mat in _lagen(0, top):
            uit = -STAP_D + (.025 if mat == STEEN else 0)
            B.vlak(mat, [st.p(min(a, b), za, uit), st.p(max(a, b), za, uit), st.p(max(a, b), zb, uit), st.p(min(a, b), zb, uit)])
            w = [st.p(b, za, -diep), st.p(b, za, uit), st.p(b, zb, uit), st.p(b, zb, -diep)]
            B.vlak(mat, w[::-1] if s > 0 else w)
            if mat == STEEN:
                for z, om in ((za, 1), (zb, -1)):
                    B.vlak(mat, [st.p(min(a, b), z, -STAP_D), st.p(max(a, b), z, -STAP_D), st.p(max(a, b), z, uit), st.p(min(a, b), z, uit)][::om])


def _lijst_dakhuis(B, st, uc, half):
    """Lijst onder het dakhuis met de rij lichte blokken erop. Plaats en maat van F65726 en GN8177 samen, op 0,05 m. A."""
    B.sdoos(st, STEEN, uc - half - .08, uc + half + .08, LIJST_Z, LIJST_Z + .13, 0, .10)
    if B.detail < 2:
        return
    B.sdoos(st, STEEN, uc - half, uc + half, LIJST_Z + .13, LIJST_Z + .17, 0, .05)
    for s in (-1, 1):
        for a, b, top in ((.78, .94, 7.19), (.29, .45, 7.19), (1.27, 1.50, 7.08), (1.50, half, 7.22)):
            u0, u1 = sorted((uc + s * a, uc + s * b))
            B.sdoos(st, STEEN, u0, u1, LIJST_Z + .17, top, 0, .025)


def _anker(B, st, u):
    """Sieranker van het risaliet: punt, dwarsbandje, twee krullen en een knop onderaan (F65726; 3205 tekent ze ook). Vorm B."""
    m, d, r = "gietijzer", .05, .013 if fijn(B) else .02
    seg = 6 if fijn(B) else 4
    B.staaf(m, st.p(u, 5.60, d), st.p(u, 6.58, d), .018, seg)
    B.staaf(m, st.p(u - .09, 6.44, d), st.p(u + .09, 6.44, d), r * 1.3, seg)
    B.staaf(m, st.p(u, 5.62, d), st.p(u, 5.71, d), .036, seg)
    B.staaf(m, st.p(u, 6.13, d), st.p(u, 6.25, d), .036, seg)
    n = 9 if fijn(B) else 5
    for s in (-1, 1):
        for zc, straal, kant in ((6.19, .085, 1), (5.93, .045, -1)):
            pt = [(u + s * (straal + .008 - straal * math.cos(a)), zc + kant * straal * math.sin(a)) for a in (math.radians(-60 + 300 * i / n) for i in range(n + 1))]
            for p, q in zip(pt, pt[1:]):
                B.staaf(m, st.p(*p, d), st.p(*q, d), r * 1.5, seg)


def trechterpijp(B, x, y):
    """Ronde regenpijp van de vleugels, met een trechter op 6,36 m."""
    seg = 10 if fijn(B) else 6
    B.paal("gietijzer", x, y, 0, 5.95, .085, seg)
    B.ring("gietijzer", x, y, .085, 5.95, .145, 6.27, seg)
    B.paal("gietijzer", x, y, 6.27, 6.36, .155, seg)
    if B.detail == 2:
        B.schijf("roet", x, y, .155, 6.36, seg)
        for z in (1.35, 3.2, 5.05):
            B.paal("gietijzer", x, y, z, z + .07, .102, seg)


def _regenpijpen(B, st, uc, diep):
    """Twee regenpijpen naast het risaliet. In 1893-1894 al aanwezig, rond 1930 nog. Maten A."""
    for s in (-1, 1):
        trechterpijp(B, *st.p(uc + s * PIJP_U, 0, -diep + .13)[:2])


def ingang(B, st, uc, breed, top, diep):
    """Het muurvlak van het risaliet op de as van de postingang, van het trottoir tot de voet van het dakhuis."""
    half = breed / 2
    for s in (-1, 1):               # de zijkanten van het risaliet
        w = [st.p(uc + s * half, 0, -diep), st.p(uc + s * half, 0, 0), st.p(uc + s * half, top, 0), st.p(uc + s * half, top, -diep)]
        B.vlak("baksteen", w[::-1] if s > 0 else w)
    if B.detail == 0:
        gevel(B, st, "baksteen", uc - half, uc + half, 0, top)
        return
    n = 14 if fijn(B) else 8 if B.detail == 2 else 6
    banden = [(z, h, .025, STEEN) for z, h in LAGEN]
    gevel(B, st, "baksteen", uc - half, uc - NIS[0][0], PLINT_Z[1], top, [], banden)
    gevel(B, st, "baksteen", uc + NIS[0][0], uc + half, PLINT_Z[1], top, [], banden)
    _voet(B, st, uc, half)
    _nis(B, st, uc, n)
    _boven_de_nis(B, st, uc, top, n)
    _achtervlak(B, st, uc, n)
    _deur(B, st, uc)
    _treden(B, st, uc)
    _stap(B, st, uc, half, diep)
    _lijst_dakhuis(B, st, uc, half)
    _regenpijpen(B, st, uc, diep)
    if B.detail < 2:
        return
    for s in (-1, 1):
        _anker(B, st, uc + s * 1.43)
    # Het schild hing er nog niet in 1893-1894 (F65726) en wel vanaf ongeveer 1910 (GN2935, GN44447, GN8177, GN8178).
    zet(B, Stelsel(st.p(uc, 3.98, -ACHTER + .06), st.n), WAPEN, schild(4200 if fijn(B) else 420), ribbe=40)
    # Wat er omstreeks 1930 bij hing (GN8177): twee kastjes, een wit bord met ronde bovenkant en een plaatje op de deur. B.
    for s in (-1, 1):
        _kastje(B, st, uc + s * 1.39 + .03, .92, 1.75)
    bord = [(uc + 1.16, 2.50), (uc + 1.55, 2.50)] + _segment(uc + 1.355, .195, 2.99, 3.12, 6)[::-1]
    B.hex("paal_wit", [st.p(*q, .025) for q in bord], [st.p(*q, .045) for q in bord])
    B.sdoos(st, "paal_wit", uc - .41, uc - .06, 2.72, 2.83, -BLAD["d"] + .028, -BLAD["d"] + .036)


def brievenbus(B, st, u):
    """A6.5 De natuurstenen brievenbus op de pijler tussen as 6 en 7 (3205, F65726; GN8177 en 809779: rond 1930 nog aanwezig).

    Hoogten van 3205 (59 px/m), breedten van 3205 en F65726: B. Waar de twee verschillen is de foto gevolgd: de voet is
    0,64 m breed (3205: 0,78), de lijst in het midden steekt niet uit en de gleuf is 0,22 m hoog (3205: 0,42; GN8177: 0,17).
    De diepte staat op geen blad: C. Van het beeldhouwwerk is alleen een bult met schaduw eronder te zien: C.
    """
    if B.detail == 0:
        return
    if B.detail == 2:           # een derde kastje, op de pijler tussen as 5 en 6 (GN8177)
        _kastje(B, st, u - 3.24, .92, 1.75)

    def blok(half, z0, z1, d, d0=0):
        B.sdoos(st, STEEN, u - half, u + half, z0, z1, d0, d)

    def schuin(h0, z0, d0, h1, z1, d1):
        B.vlak(STEEN, [st.p(u - h0, z0, d0), st.p(u + h0, z0, d0), st.p(u + h1, z1, d1), st.p(u - h1, z1, d1)])
        B.vlak(STEEN, [st.p(u + h0, z0, d0), st.p(u + h0, z0, 0), st.p(u + h1, z1, 0), st.p(u + h1, z1, d1)])
        B.vlak(STEEN, [st.p(u - h0, z0, 0), st.p(u - h0, z0, d0), st.p(u - h1, z1, d1), st.p(u - h1, z1, 0)])
    v = .33
    blok(.32, 0, .74, .40)
    blok(.33, .74, .82, .415)
    schuin(.33, .82, .415, .285, .87, v)
    blok(.285, .87, 1.49, v)
    blok(.295, 1.49, 1.58, v + .025)
    blok(.285, 1.58, 2.17, v)
    blok(.30, 2.17, 2.27, v + .03)
    schuin(.27, 2.27, v - .01, .235, 2.32, v - .06)
    blok(.235, 2.32, 2.37, v - .06)
    schuin(.235, 2.37, v - .06, .2, 2.42, 0)
    if B.detail < 2:
        return
    # verdiept veld met een staande gleuf; daarboven een spitse nis met een bult
    B.sdoos(st, "roet", u - .026, u + .026, 1.10, 1.32, v, v + .003)
    for s in (-1, 1):
        B.sdoos(st, STEEN, u + s * .026, u + s * .06, 1.06, 1.36, v, v + .02)
        if fijn(B):
            a = .19
            B.staaf(STEEN, st.p(u + s * a, .97, v + .012), st.p(u + s * a, 1.36, v + .012), .026, 8)
            B.sdoos(st, STEEN, u + s * a - .037, u + s * a + .037, .90, .97, v, v + .045)
            B.sdoos(st, STEEN, u + s * a - .037, u + s * a + .037, 1.36, 1.43, v, v + .045)
            # spitse nis: twee cirkelbogen op een rechte aanzet
            nis = [(s * .215, 1.60)] + [(s * (.215 - .43 * (1 - math.cos(a))), 1.72 + .43 * math.sin(a)) for a in (math.pi / 3 * i / 9 for i in range(10))]
            for (a, za), (b, zb) in zip(nis, nis[1:]):
                B.staaf(STEEN, st.p(u + a, za, v + .002), st.p(u + b, zb, v + .002), .02, 6)
    B.sdoos(st, STEEN, u - .026, u + .026, 1.32, 1.36, v, v + .02)
    zet(B, Stelsel(st.p(u, 1.58, v), st.n), STEEN, loofwerk(2400 if fijn(B) else 260), breed=.86, ribbe=50)
    # donker bordje met een witte regel, rechtsboven de bus (GN8177). B.
    B.sdoos(st, "gietijzer", u + .07, u + .57, 2.48, 2.77, 0, .045)
    B.sdoos(st, "paal_wit", u + .11, u + .53, 2.56, 2.67, .045, .051)
