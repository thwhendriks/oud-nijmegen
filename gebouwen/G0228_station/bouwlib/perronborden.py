"""De borden haaks op de perrongevel, boven de deuren van het eerste perron (A9.2).

Een witte plaat in een open ijzeren raam, met aan twee kanten het opschrift. Naar HUA-beeldbank 154648 (1918-1923). Alle maten staan in
gebouw.toml onder perronborden.

Een bord ligt in het vlak dwars op de gevel: a naar het spoor, b omhoog, c langs de gevel (naar het noorden). Het raam is symmetrisch om het
hart van de plaat; daarom staan de maten van de zijkanten er één keer.
"""
import math

from mathutils import Matrix

from .geo import fijn
from .perron.staal import Kader, _normalen, zet

IJZER, WIT, ZWART = "gietijzer", "paal_wit", "roet"

# Smalle kapitalen als gebroken lijnen in een vak van 1 bij 1, naar GEEN TOEGANG op GN11218 (1935): bijna rechte hoeken, een spitse A en een korte
# middenbalk in de E. S en Q zijn de hoogte en de breedte van de kleine schuine hoek, in de
# webversie 0. Schuine streken (A, M, N, W) zijn losse lijnen, anders worden ze in de scherpe hoek te dun. Een lijn die eindigt waar hij begint is gesloten.
def _letters(S, Q):
    """De lijnen per letter, met schuine hoeken van S hoog en Q breed."""
    _C = [(1, 1 - S), (1 - Q, 1), (Q, 1), (0, 1 - S), (0, S), (Q, 0), (1 - Q, 0), (1, S)]
    _KOP = [(0, 0.47), (0, 1), (1 - Q, 1), (1, 1 - S), (1, 0.47 + S), (1 - Q, 0.47), (0, 0.47)]
    taille = [(1, 0.52 + S), (0.8, 0.52), (1, 0.52 - S)] if S else []
    letters = {
        "1": [[(0, 0.8), (0.6, 1), (0.6, 0)]],
        "2": [[(0, 0.8), (0, 1 - S), (Q, 1), (1 - Q, 1), (1, 1 - S), (1, 0.62), (0, 0), (1, 0)]],
        "A": [[(0, 0), (0.5, 1)], [(0.5, 1), (1, 0)], [(0.15, 0.2), (0.85, 0.2)]],
        "B": [[(0, 0), (0, 1), (1 - Q, 1), (1, 1 - S), *taille, (1, S), (1 - Q, 0), (0, 0)], [(0, 0.52), (0.8 if S else 1, 0.52)]],
        "C": [_C],
        "D": [[(0, 0), (0, 1), (1 - Q, 1), (1, 1 - S), (1, S), (1 - Q, 0), (0, 0)]],
        "E": [[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, 0.5), (0.6, 0.5)]],
        "F": [[(1, 1), (0, 1), (0, 0)], [(0, 0.5), (0.6, 0.5)]],
        "G": [[*_C, (1, 0.52), (0.5, 0.52)]],
        "H": [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, 0.5), (1, 0.5)]],
        "I": [[(0, 0), (0, 1)]],
        "K": [[(0, 0), (0, 1)], [(1, 1), (0, 0.42)], [(0.32, 0.61), (1, 0)]],
        "L": [[(0, 1), (0, 0), (1, 0)]],
        "M": [[(0, 0), (0, 1)], [(0, 1), (0.5, 0.4)], [(0.5, 0.4), (1, 1)], [(1, 1), (1, 0)]],
        "N": [[(0, 0), (0, 1)], [(0, 1), (1, 0)], [(1, 0), (1, 1)]],
        "O": [[*_C[::-1], _C[-1]]],
        "R": [[(0, 0), (0, 0.47)], _KOP, [(0.5, 0.47), (1, 0)]],
        "S": [[(1, 0.8), (1, 1 - S), (1 - Q, 1), (Q, 1), (0, 1 - S), (0, 0.52 + S), (Q, 0.52), (1 - Q, 0.52), (1, 0.52 - S), (1, S), (1 - Q, 0), (Q, 0), (0, S), (0, 0.2)]],
        "T": [[(0, 1), (1, 1)], [(0.5, 1), (0.5, 0)]],
        "U": [[(0, 1), (0, S), (Q, 0), (1 - Q, 0), (1, S), (1, 1)]],
        "W": [[(0, 1), (0.2, 0)], [(0.2, 0), (0.5, 0.65)], [(0.5, 0.65), (0.8, 0)], [(0.8, 0), (1, 1)]],
    }
    return {t: [[p for i, p in enumerate(lijn) if i == 0 or p != lijn[i - 1]] for lijn in lijnen] for t, lijnen in letters.items()}


LETTERS, LETTERS_WEB = _letters(0.05, 0.16), _letters(0.0, 0.0)


def _opschrift(tekst, m, letters):
    """De vlakken van een opschrift om het hart van de plaat. Een tekst is een regel, een lijst zijn twee regels onder elkaar. Een lege tekst laat de plaat leeg."""
    if not tekst:
        return []
    if isinstance(tekst, str):
        return _tekst(tekst, m, letters, m["hoogte_m"], 0.0)
    (h1, h2), wit = m["twee_regels_m"], m["regelwit_m"]
    boven = (h1 + wit + h2) / 2
    return _tekst(tekst[0], m, letters, h1, boven - h1 / 2) + _tekst(tekst[1], m, letters, h2, h2 / 2 - boven)


def _tussen_lijnen(vlak, onder, boven):
    """Snijd een vlak af op de onder- en bovenlijn van de regel: de punten van A, N en W zijn vlak."""
    for grens, s in ((onder, 1), (boven, -1)):
        uit = []
        for p, q in zip(vlak, (*vlak[1:], vlak[0])):
            a, b = s * (p[1] - grens), s * (q[1] - grens)
            if a >= -1e-9:
                uit.append(p)
            if (a > 1e-9 and b < -1e-9) or (a < -1e-9 and b > 1e-9):
                f = a / (a - b)
                uit.append((p[0] + (q[0] - p[0]) * f, grens))
        vlak = uit
    return vlak


def _tekst(tekst, m, letters, h, hart):
    """De vlakken van een regel, met het midden op hoogte hart: [(u, v) x 4, ...], u naar rechts. Een spatie telt als een smalle letter."""
    ruimte = m["tussenruimte"]
    n = sum(m["spatie"] if t == " " else t != "I" for t in tekst)
    smal = tekst.count("I")
    d = h * m["streek"]         # de streek volgt de hoogte, dus alle opschriften zijn even zwaar
    # breedte van een letter: n letters (een spatie telt mee als deel), de I als enkele streek, en de tussenruimten, samen hoogstens max_m
    b = min(m["breedte"] * h, (m["max_m"] - smal * d) / (n + (len(tekst) - 1) * ruimte))
    totaal = n * b + smal * d + (len(tekst) - 1) * b * ruimte
    uit, u = [], -totaal / 2
    for t in tekst:
        breed = d if t == "I" else b * m["spatie"] if t == " " else b
        for lijn in letters.get(t, ()):
            dicht = lijn[0] == lijn[-1]
            punten = [(u + d / 2 + x * (breed - d), hart - h / 2 + d / 2 + y * (h - d)) for x, y in (lijn[:-1] if dicht else lijn)]
            if not dicht:           # de einden lopen door tot de rand van het lettervak
                for i, j in ((0, 1), (-1, -2)):
                    p, q = punten[i], punten[j]
                    e = d / 2 / math.dist(p, q)
                    punten[i] = (p[0] + (p[0] - q[0]) * e, p[1] + (p[1] - q[1]) * e)
            rand = [((p[0] + a * d / 2, p[1] + c * d / 2), (p[0] - a * d / 2, p[1] - c * d / 2)) for p, (a, c) in zip(punten, _normalen(punten, dicht))]
            paren = list(zip(rand, rand[1:])) + ([(rand[-1], rand[0])] if dicht else [])
            uit += [_tussen_lijnen((r1, q1, q0, r0), hart - h / 2, hart + h / 2) for (r0, r1), (q0, q1) in paren]
        u += breed + b * ruimte
    return uit


def _ladder(k, a0, a1, b0, b1, gaten, half):
    """Liggende strook met rechthoekige openingen: alleen de dammen tussen de gaten."""
    grens = [a0, *(q for g in gaten for q in g), a1]
    for p, q in zip(grens[::2], grens[1::2]):
        if q - p > 1e-4:
            k.plaat([(p, b0), (q, b0), (q, b1), (p, b1)], -half, half, rand=lambda r, s: abs(r[0] - s[0]) < 1e-9)


def _gaatjes(k, a0, a1, b0, b1, hart, harten, r, half):
    """Staande strook met ronde gaten."""
    grens = [b0, *((p + q) / 2 for p, q in zip(harten, harten[1:])), b1]
    n = 12
    for z, o, t in zip(harten, grens, grens[1:]):
        cirkel = [(hart + r * math.cos(2 * math.pi * i / n), z + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        buiten = []
        for a, b in cirkel:         # het punt op de rand van het vak in dezelfde richting
            x, y = a - hart, b - z
            f = min(((a1 if x > 0 else a0) - hart) / x if abs(x) > 1e-9 else 1e9, ((t if y > 0 else o) - z) / y if abs(y) > 1e-9 else 1e9)
            buiten.append((hart + x * f, z + y * f))
        for i in range(n):
            j = (i + 1) % n
            om = [cirkel[i], buiten[i]]
            hoek = [(p, q) for p in (a0, a1) for q in (o, t) if _tussen(buiten[i], (p, q), buiten[j], (hart, z))]
            om += [*hoek, buiten[j], cirkel[j]]
            for c, keer in ((half, 1), (-half, -1)):
                k.vlak([(*p, c) for p in om][::keer])
            k.vlak([(*cirkel[i], half), (*cirkel[j], half), (*cirkel[j], -half), (*cirkel[i], -half)])


def _tussen(p, h, q, m):
    """Ligt hoek h tussen de richtingen naar p en q, gezien vanuit m?"""
    def kruis(a, b):
        return (a[0] - m[0]) * (b[1] - m[1]) - (a[1] - m[1]) * (b[0] - m[0])
    return kruis(p, h) > 1e-9 and kruis(h, q) > 1e-9


def _stijl(k, m, a, zijde):
    """Vierkante stijl met knoppen en een punt boven en onder; a is het hart. zijde 0: alleen de halve stijl tegen de muur."""
    w, (b0, b1), kn = m["stijl_m"] / 2, m["stijl_hoogte_m"], m["knop_m"]
    if zijde == 0:
        k.plaat([(0.0, b0), (a + w, b0), (a + w, b1), (0.0, b1)], -w, w, rand=lambda p, q: p[0] + q[0] > 1e-9)      # niets tegen de muur
        return
    k.doos(a - w, a + w, b0, b1, -w, w, dicht=False)            # de einden zitten onder de punten
    for s, b, punt in ((-1, b0, m["punt_m"][0]), (1, b1, m["punt_m"][1])):
        voet = [(a - w, -w), (a + w, -w), (a + w, w), (a - w, w)]
        for (p, c), (q, e) in zip(voet, voet[1:] + voet[:1]):
            k.vlak([(p, b, c), (q, b, e), (a, punt, 0.0)][::-s])
        z = b - s * kn[1]
        if fijn(k.B):
            e = kn[0] / 2
            k.doos(a - e, a + e, z - kn[2] / 2, z + kn[2] / 2, -e, e)


def _raam(k, m):
    vol, half = fijn(k.B), m["raam_dik_m"] / 2
    (p0, p1), (z0, z1) = m["plaat_m"]
    hart, r0 = (p0 + p1) / 2, m["raam_van_m"]
    r1, buiten = 2 * hart - r0, m["uitsteek_m"] - m["stijl_m"] / 2
    muur = 2 * hart - buiten                                    # hart van de stijl tegen de muur, valt samen met de voorkant van de liseen
    _stijl(k, m, buiten, 1)
    _stijl(k, m, muur, 0)
    # onder- en bovenregel: twee staven met een rij openingen ertussen; de staven lopen door tot de stijlen
    a0, a1 = muur + m["stijl_m"] / 2, buiten - m["stijl_m"] / 2
    n, steek, breed = m["gaten"]
    gaten = [(hart + (i - (n - 1) / 2) * steek - breed / 2, hart + (i - (n - 1) / 2) * steek + breed / 2) for i in range(n)]
    kolom, r = m["kolom_m"], m["gaatjes"][2] / 2
    if vol:                                                     # een smalle opening boven en onder elke kolom gaatjes
        gaten = [(kolom - breed / 3, kolom + breed / 3), *gaten, (2 * hart - kolom - breed / 3, 2 * hart - kolom + breed / 3)]
    for b0, g0, g1, b1 in m["regels_m"]:
        for q0, q1 in ((b0, g0), (g1, b1)):                     # de koppen zitten tegen de stijlen
            k.plaat([(a0, q0), (a1, q0), (a1, q1), (a0, q1)], -half, half, rand=lambda p, q: abs(p[1] - q[1]) < 1e-9)
        _ladder(k, r0, r1, g0, g1, gaten, half)
    # de staande stroken naast de plaat, met de kolom gaatjes
    aantal, steek = m["gaatjes"][:2]
    harten = [(z0 + z1) / 2 + (i - (aantal - 1) / 2) * steek for i in range(aantal)]
    for q0, q1, mid in ((r0, p0, kolom), (2 * hart - p0, 2 * hart - r0, 2 * hart - kolom)):
        if vol:
            smal = min(mid - q0, q1 - mid)
            _gaatjes(k, mid - smal, mid + smal, z0, z1, mid, harten, r, half)
            for a, b in ((q0, mid - smal), (mid + smal, q1)):
                if b - a > 1e-4:
                    k.doos(a, b, z0, z1, -half, half, dicht=False)
        else:
            k.doos(q0, q1, z0, z1, -half, half, dicht=False)    # webversie: zonder gaatjes
    if vol:                                                     # nopjes onder de onderregel
        a, breed, hoog = m["nopje_m"]
        onder = m["regels_m"][0][0]
        for q in (a, 2 * hart - a):
            k.plaat([(q - breed / 2, onder), (q, onder - hoog), (q + breed / 2, onder)], -half / 2, half / 2)


def _bord(B, ya, m, tekst):
    k = Kader(B, (0, ya, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0), IJZER)
    _raam(k, m)
    (p0, p1), (z0, z1) = m["plaat_m"]
    half = m["plaat_dik_m"] / 2
    k.plaat([(p0, z0), (p1, z0), (p1, z1), (p0, z1)], -half, half, WIT, rand=False)
    hart, mid = (p0 + p1) / 2, (z0 + z1) / 2
    voor = half + 0.002
    for vlak in _opschrift(tekst, m["letter"], LETTERS if fijn(B) else LETTERS_WEB):
        k.vlak([(hart + u, mid + v, voor) for u, v in vlak], ZWART)         # van het noorden af gezien loopt de tekst van de gevel af
        k.vlak([(hart - u, mid + v, -voor) for u, v in vlak], ZWART)        # en van het zuiden af naar de gevel toe


def bouw(B, D):
    """Zet de borden op hun lisenen. Laat het gekozen bouwdeel staan zoals het was."""
    p = D["perronzijde"]
    if not B.detail:
        return
    m = p["perronborden"]
    for i, q in enumerate(m["borden"]):
        B.vorm(f"perronbord_{i + 1}")
        _bord(B, p["y_gevel_m"], m, q["tekst"])
    B.kies("perronzijde")
    for i, q in enumerate(m["borden"]):
        zet(B, f"perronzijde.bord_{i + 1:02d}", f"perronbord_{i + 1}", Matrix.Translation((q["x_m"], 0, 0)))
