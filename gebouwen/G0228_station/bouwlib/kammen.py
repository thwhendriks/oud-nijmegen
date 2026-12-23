"""F3. De gietijzeren kam op de nokken van het station, de loden rand eronder en de makelaars op de nokeinden.

Er zijn twee kammen:
- op de kappen van de middenbouw en op het dwarsdak staat een rij lelies op een loden rand met panelen. Doorsnede GH
  (959-3209, schaal 1:50) tekent hem op het dwarsdak; F65727 toont dezelfde kam op de middenbouw;
- op de knik van de vleugels staat een rij klaverbladen op gebogen poten, op een zinken band (959-3205, F65726, F88913).
In beide wisselen een groot en een klein blad elkaar af.

De makelaar staat op GH twee keer van opzij. F65727 toont elk onderdeel ervan terug.

Een blad is een omtrek van punten [plaats langs de kam, hoogte boven de lijst] in meters. De punten staan tegen de klok in.
"""
import math
from mathutils import Vector

from .dakkapel import IJZER, draai
from .geo import Stelsel, Z
from .penanten import fijn

NOK = "lood_donker"     # rand en makelaars; op GN8177 even donker als de kam, en donkerder dan de leien
GAT = "roet"
DIK = 0.009             # halve dikte van het gietijzer. Aanname, C.
PLAT = 0.003            # idem in het webmodel

# Loden rand onder de lelies: [halve breedte, hoogte onder de lijst]. De zijden lopen mee met het dak: op F65727 staan de
# stijltjes onderaan ca. 0,1 m verder naar voren dan bovenaan. De stijltjes en hun voetjes zijn van GH.
RAND_BOVEN, RAND_HELLING = 0.035, 0.57
STIJL, VOETJE = 0.03, (0.065, 0.03)
KRUL_X, KRUL_Z = 0.067, -0.135


def _spiegel(rechts):
    """Volledige omtrek uit de rechterhelft, van onder naar boven."""
    return rechts + [(-a, h) for a, h in reversed(rechts) if a > 1e-9]


def _lelie_voet(c, steel, top):
    """Dichte voet met een ronde uitholling naar de buren, en de steel."""
    return _spiegel([(c, 0), (c, 0.085), (c * 0.72, 0.09), (c * 0.5, 0.112), (steel * 1.35, 0.15), (steel, top)])


def _bol_omtrek(hart, bollen, n):
    """Omtrek van een groep ronde lobben, gezien vanuit het hart."""
    uit = []
    for k in range(n):
        t = 2 * math.pi * k / n - math.pi / 2
        e, r = (math.cos(t), math.sin(t)), 0.0
        for a, h, s in bollen:
            q = (a - hart[0], h - hart[1])
            m = q[0] * e[0] + q[1] * e[1]
            w = s * s - (q[0] ** 2 + q[1] ** 2 - m * m)
            if w > 0:
                r = max(r, m + math.sqrt(w))
        uit.append((hart[0] + r * e[0], hart[1] + r * e[1]))
    return uit


# Bladen van de lelie, omtrek van GH. Het grote blad heeft een ruit boven en twee vleugels opzij, met een spleet ertussen: op GH dubbele
# lijnen, op F65727 een lichte streep in elk blad. Het kleine is even breed als een vleugel, met een lob erboven.
LELIE_RUIT = _spiegel([(0, 0.24), (0.02, 0.262), (0.041, 0.291), (0, 0.336)])
LELIE_VLEUGELS = _spiegel([(0.03, 0.186), (0.07, 0.19), (0.094, 0.221), (0.086, 0.24), (0.056, 0.274), (0.03, 0.245), (0.012, 0.232)])
LELIE_KLEIN = _spiegel([(0.016, 0.19), (0.036, 0.186), (0.06, 0.2), (0.056, 0.221), (0.03, 0.229), (0.036, 0.25), (0.018, 0.268), (0, 0.273)])
# Bladen op de vleugels: drie ronde lobben (F88913), grootte van F65726.
KLAVER_GROOT = _bol_omtrek((0, 0.31), [(0, 0.383, 0.05), (-0.05, 0.293, 0.043), (0.05, 0.293, 0.043), (0, 0.3, 0.04)], 20)
KLAVER_KLEIN = _bol_omtrek((0, 0.25), [(0, 0.302, 0.034), (-0.026, 0.243, 0.028), (0.026, 0.243, 0.028), (0, 0.245, 0.028)], 14)


def _klaver_poot(c, top):
    """Steel tot in het blad (hoogte top) op twee gebogen poten; tussen twee bladen komen de poten samen op een voetje."""
    return _spiegel([(0, 0.15), (0.032, 0.112), (c * 0.56, 0.076), (c - 0.022, 0.052), (c - 0.018, 0), (c, 0), (c, 0.095), (c * 0.68, 0.102),
                     (c * 0.4, 0.125), (0.022, 0.17), (0.016, 0.225), (0.016, top)])


def _plaat(B, st, u, pts, dik, naad=None):
    """Gegoten plaat met zijkanten. Kanten op de lijst en op de naad met een buurplaat (op afstand naad) blijven weg."""
    voor = [st.p(u + a, h, dik) for a, h in pts]
    achter = [st.p(u + a, h, -dik) for a, h in pts]
    B.vlak(IJZER, voor)
    B.vlak(IJZER, achter[::-1])
    for i, (p, q) in enumerate(zip(pts, pts[1:] + pts[:1])):
        j = (i + 1) % len(pts)
        if p[1] == q[1] == 0 or (p[0] == q[0] and abs(p[0]) == naad):
            continue
        B.vlak(IJZER, [achter[i], achter[j], voor[j], voor[i]])


def _twee(B, st, u, pts):
    """Webmodel: een vlak voor en een vlak achter, want de kijker tekent alleen voorkanten. Ze liggen iets uit elkaar:
    samenvallende vlakken worden zwart bij het bakken."""
    for s in (-1, 1):
        B.vlak(IJZER, [st.p(u + a, h, s * PLAT) for a, h in pts][::s])


def _plaatsen(u0, u1, stijl, steek):
    """Harten van de bladen tussen u0 en u1: [(u, groot)]. Onder elk klein blad staat een stijl."""
    h = steek / 2
    k = math.ceil((u0 - stijl) / h + 0.5 - 1e-3)
    uit = []
    while stijl + (k + 0.5) * h <= u1 + 1e-3:
        uit.append((stijl + k * h, k % 2 != 0))
        k += 1
    return uit


def leliekam(B, st, u0, u1, stijl, steek):
    """Kam met lelies langs de u-as van st, met de lijst op hoogte 0."""
    if B.detail < 2:
        return
    c, f = steek / 4, fijn(B)
    rij = _plaatsen(u0, u1, stijl, steek)
    if not rij:
        return
    if not f:
        _twee(B, st, 0, [(u0, 0), (u1, 0), (u1, 0.085), (u0, 0.085)])
        for u, groot in rij:
            if groot:
                _twee(B, st, u, [(0, 0.186), (0.094, 0.225), (0, 0.336), (-0.094, 0.225)])
                _twee(B, st, u, [(-0.035, 0.085), (0.035, 0.085), (0, 0.23)])
            else:
                _twee(B, st, u, [(0, 0.07), (0.058, 0.21), (0, 0.273), (-0.058, 0.21)])
        return
    for u, groot in rij:
        _plaat(B, st, u, _lelie_voet(c, 0.023 if groot else 0.016, 0.242 if groot else 0.19), DIK * 0.8, c)
        if groot:
            _plaat(B, st, u, LELIE_VLEUGELS, DIK * 1.2)
            _plaat(B, st, u, LELIE_RUIT, DIK * 1.5)
        else:
            _plaat(B, st, u, LELIE_KLEIN, DIK * 1.2)
        # het gaatje in de voet onder elk blad (GH)
        for s in (-1, 1):
            r = [st.p(u + 0.011 * math.cos(t), 0.046 + 0.011 * math.sin(t), s * (DIK * 0.8 + 0.001)) for t in (k * math.pi / 3 for k in range(6))]
            B.vlak(GAT, r[::s])
    # de resten voor het eerste en na het laatste blad
    for a, b in ((u0, rij[0][0] - c), (rij[-1][0] + c, u1)):
        if b - a > 0.01:
            _plaat(B, st, 0, [(a, 0), (b, 0), (b, 0.085), (a, 0.085)], DIK * 0.8)


def loden_rand(B, st, u0, u1, hoog, stijl, steek):
    """Loden rand over de nok, met aan beide kanten panelen tussen stijltjes. De bovenkant ligt op hoogte 0 van st."""
    if B.detail < 1:
        return
    f = fijn(B)

    def d(h):
        return RAND_BOVEN - h * RAND_HELLING

    for s in (-1, 1):
        def vlak(mat, pts):
            B.vlak(mat, [st.p(u, h, s * (d(h) + op)) for u, h, op in pts][::s])

        def blok(a, b, h0, h1, op):
            """Opgelegd blokje op de schuine zijde."""
            vlak(NOK, [(a, h0, op), (b, h0, op), (b, h1, op), (a, h1, op)])
            vlak(NOK, [(a, h0, 0), (a, h0, op), (a, h1, op), (a, h1, 0)])
            vlak(NOK, [(b, h0, op), (b, h0, 0), (b, h1, 0), (b, h1, op)])
            vlak(NOK, [(a, h1, op), (b, h1, op), (b, h1, 0), (a, h1, 0)])
            vlak(NOK, [(a, h0, 0), (b, h0, 0), (b, h0, op), (a, h0, op)])

        vlak(NOK, [(u0, -hoog, 0), (u1, -hoog, 0), (u1, 0, 0), (u0, 0, 0)])
        B.vlak(NOK, [st.p(u, h, q) for u, h, q in ((u0, 0, s * d(0)), (u1, 0, s * d(0)), (u1, 0, 0), (u0, 0, 0))][::s])
        if not f:
            continue
        blok(u0, u1, -0.022, 0.0, 0.022)
        blok(u0, u1, -hoog - 0.004, -hoog + 0.012, 0.012)
        k = math.ceil((u0 - stijl) / steek - 1e-3)
        while stijl + k * steek <= u1 + 1e-3:
            u = stijl + k * steek
            a, b = max(u0, u - STIJL / 2), min(u1, u + STIJL / 2)
            blok(a, b, -hoog + VOETJE[1], -0.022, 0.014)
            a, b = max(u0, u - VOETJE[0] / 2), min(u1, u + VOETJE[0] / 2)
            blok(a, b, -hoog - 0.006, -hoog + VOETJE[1], 0.022)
            # twee open krulletjes in het paneel, met een lipje erboven
            for w in (-1, 1):
                m = u + steek / 2 + w * KRUL_X
                if m + 0.04 > u1:
                    continue
                vlak(GAT, [(m + x, KRUL_Z + z, 0.002) for x, z in ((-0.03, -0.004), (0.006, -0.012), (0.03, -0.02), (0.026, 0.004), (0.008, 0.018), (-0.02, 0.016))])
                boog = [(-0.034, -0.002), (-0.022, 0.02), (0.01, 0.024), (0.032, 0.006), (0.036, -0.022)]
                for (x0, z0), (x1, z1) in zip(boog, boog[1:]):
                    vlak(NOK, [(m + x0, KRUL_Z + z0, 0.013), (m + x1, KRUL_Z + z1, 0.013), (m + x1, KRUL_Z + z1, 0.0), (m + x0, KRUL_Z + z0, 0.0)])
            k += 1


def nok(B, p, q, n, hoog, steek, stijl):
    """Loden rand met leliekam tussen p en q, de bovenkant van de rand. stijl = afstand van p tot het hart van een stijltje."""
    p, q = Vector(p), Vector(q)
    st = Stelsel(p, n)
    L = (q - p).dot(st.u)
    if L < 0:
        L, stijl = -L, -L - stijl
        st = Stelsel(q, n)
    loden_rand(B, st, 0, L, hoog, stijl, steek)
    leliekam(B, st, 0, L, stijl, steek)


# ---------------------------------------------------------------- vleugels

def knikkam(B, y, y_achter, stukken, band, steek):
    """Zinken band op de knik van een vleugeldak met een lijst onder en boven, en daarop de kam met klaverbladen.

    y = voorkant van de band, y_achter = waar de afdekking op het flauwe dakvlak komt, band = [onderkant, bovenkant]."""
    if B.detail < 1:
        return
    f = fijn(B)
    st = Stelsel((0, y, 0), (0, -1, 0))
    x0, x1 = stukken[0][0], stukken[-1][1]
    z0, z1 = band
    B.sdoos(st, "zink", x0, x1, z0, z1, -0.05, 0, rug=False)
    # de afdekking tot op het flauwe dakvlak
    B.vlak("zink", [(x0, y, z1 + 0.002), (x1, y, z1 + 0.002), (x1, y_achter, z1 + 0.04), (x0, y_achter, z1 + 0.04)])
    for a, b, uit in ((z0, z0 + 0.05, 0.03), (z1 - 0.06, z1 - 0.005, 0.035)):
        if f:
            B.sdoos(st, IJZER, x0, x1, a, b, 0, uit)
        else:
            B.vlak(IJZER, [st.p(x0, a, 0.012), st.p(x1, a, 0.012), st.p(x1, b, 0.012), st.p(x0, b, 0.012)])
    if B.detail < 2:
        return
    lijst = Stelsel((0, y + 0.015, z1), (0, -1, 0))
    for a, b in stukken:
        n = max(1, round((b - a) / (steek / 2)))
        c = (b - a) / n / 2
        for k in range(n):
            u, groot = a + (2 * k + 1) * c, k % 2 == 0
            if f:
                _plaat(B, lijst, u, _klaver_poot(c, 0.29 if groot else 0.24), DIK * 0.8, c)
                _plaat(B, lijst, u, KLAVER_GROOT if groot else KLAVER_KLEIN, DIK * 1.2)
                continue
            for s in (-1, 1):
                _twee(B, lijst, u, [(0, 0.23), (s * c, 0.03), (s * c, 0.1)][::s])
            _twee(B, lijst, u, [(0, 0.2), (0.1, 0.3), (0, 0.433), (-0.1, 0.3)] if groot else [(0.06, 0.225), (0, 0.345), (-0.06, 0.225)])


# ---------------------------------------------------------------- makelaar

# Alles gemeten op GH, als hoogte onder de top (20,2 m) en afstand tot de as.
SCHACHT = [(1.73, 0.196), (1.5, 0.15), (1.3, 0.13), (1.136, 0.113), (0.907, 0.087), (0.707, 0.07), (0.66, 0.068)]
KRAAG = [(1.81, 0.235), (1.79, 0.255), (1.75, 0.255), (1.73, 0.196)]
VOET = (2.0, 0.17)              # het stuk onder de kraag, tot in het dak
KOP = [(0.665, 0.068), (0.65, 0.088), (0.61, 0.094), (0.58, 0.085), (0.57, 0.068), (0.475, 0.068), (0.465, 0.09), (0.41, 0.107), (0.39, 0.1),
       (0.335, 0.065), (0.28, 0.05), (0.258, 0.09), (0.235, 0.093), (0.215, 0.055), (0.18, 0.028), (0.16, 0.03)]
BOL = (0.086, 0.084)            # [hart onder de top, straal]
GROEF, GROEF_D = (1.3, 0.707, 0.03), 0.014      # [onderkant, bovenkant, halve breedte], diepte
KRULLEN = (
    # de grote S-krul, met een tweede band ertegenaan en een dwarsstuk naar de schacht: [breedte, punten]
    (0.034, [(0.112, 1.16), (0.19, 1.0), (0.24, 0.91), (0.262, 0.84), (0.246, 0.795), (0.2, 0.775), (0.155, 0.79), (0.135, 0.825),
             (0.155, 0.863), (0.194, 0.855), (0.188, 0.818)]),
    (0.022, [(0.1, 1.1), (0.135, 1.01), (0.187, 0.915)]),
    (0.024, [(0.07, 0.825), (0.11, 0.875), (0.165, 0.915), (0.2, 0.94)]),
    # het kleine krulletje onderaan en dat onder de kop
    (0.015, [(0.187, 1.5), (0.15, 1.475), (0.155, 1.415), (0.2, 1.375), (0.198, 1.338), (0.17, 1.328), (0.155, 1.355), (0.172, 1.372)]),
    (0.015, [(0.072, 0.76), (0.135, 0.7), (0.15, 0.665), (0.13, 0.635), (0.1, 0.645), (0.1, 0.675), (0.12, 0.68)]),
)
KRUL_WEB = [(0.1, 1.17), (0.19, 1.0), (0.265, 0.84), (0.2, 0.765), (0.13, 0.82)]


def _lint(B, o, e, pad, breed, dik):
    """Band van breedte breed in het vlak van e en Z, langs een pad van [afstand tot o, hoogte onder o]. Dikte 0: een plat blad."""
    m = e.cross(Z)
    p = [o + e * a - Z * h for a, h in pad]
    ringen = []
    for i, q in enumerate(p):
        langs = (p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]).normalized()
        w, d = m.cross(langs) * (breed / 2), m * (dik / 2)
        ringen.append([q + w + d, q - w + d, q - w - d, q + w - d] if dik else [q + w, q - w])
    for a, b in zip(ringen, ringen[1:]):
        for j in range(len(a)):
            k = (j + 1) % len(a)
            los = Vector() if dik else m * (PLAT if j == 0 else -PLAT)
            B.vlak(IJZER, [q + los for q in (a[j], a[k], b[k], b[j])])


def _half(h):
    """Halve breedte van de schacht op hoogte h onder de top."""
    for (ha, ra), (hb, rb) in zip(SCHACHT, SCHACHT[1:]):
        if hb <= h <= ha:
            return ra + (rb - ra) * (ha - h) / (ha - hb)


def _schachtvlak(B, o, n, onder):
    """Eén zijde van de schacht vanaf onder (hoogte onder de top), met de groef."""
    u = Z.cross(n)
    g0, g1, gb = GROEF

    def p(a, h, d=0.0):
        return o + u * a + n * (_half(h) - d) - Z * h
    hoogten = sorted({h for h, _ in SCHACHT if h < onder} | {g0, g1, onder}, reverse=True)
    for ha, hb in zip(hoogten, hoogten[1:]):
        ra, rb = _half(ha), _half(hb)
        if ha > g0 or hb < g1:
            B.vlak(NOK, [p(-ra, ha), p(ra, ha), p(rb, hb), p(-rb, hb)])
            continue
        B.vlak(NOK, [p(-ra, ha), p(-gb, ha), p(-gb, hb), p(-rb, hb)])
        B.vlak(NOK, [p(gb, ha), p(ra, ha), p(rb, hb), p(gb, hb)])
        B.vlak(NOK, [p(-gb, ha, GROEF_D), p(gb, ha, GROEF_D), p(gb, hb, GROEF_D), p(-gb, hb, GROEF_D)])
        for s in (-1, 1):
            B.vlak(NOK, [p(s * gb, ha), p(s * gb, ha, GROEF_D), p(s * gb, hb, GROEF_D), p(s * gb, hb)][::-s])
    for h, s in ((g0, 1), (g1, -1)):
        B.vlak(NOK, [p(-gb, h), p(gb, h), p(gb, h, GROEF_D), p(-gb, h, GROEF_D)][::s])


def makelaar(B, x, y, top, dak):
    """Loden makelaar op een nokeind. top = hoogte van de bol, dak = hoogte van de leien onder de loden rand. De voet loopt door tot in het dak.

    Ligt het dak hoger dan op GH, dan verdwijnt de kraag erin en staat de schacht op het dak. Zo is het op F65727."""
    if B.detail < 1:
        return
    o = Vector((x, y, top))
    richtingen = [Vector(e) for e in ((1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0))]

    def vierkant(rijen, r=math.sqrt(2)):
        draai(B, NOK, x, y, top, [(b * r, -h) for h, b in rijen], 4, math.pi / 4)
    if B.detail < 2:
        vierkant([(VOET[0], SCHACHT[0][1]), SCHACHT[0], SCHACHT[-1], (0, 0)])
        return
    if not fijn(B):
        vierkant([(VOET[0], SCHACHT[0][1]), SCHACHT[0], SCHACHT[2], SCHACHT[-1]])
        draai(B, NOK, x, y, top, [(0.06, -0.66), (0.1, -0.61), (0.06, -0.5), (0.11, -0.4), (0.04, -0.2), (0.085, -0.1), (0, 0)], 5)
        for e in richtingen:
            _lint(B, o, e, KRUL_WEB, 0.05, 0)
        return
    onder = min(SCHACHT[0][0], top - dak + 0.03)
    if onder == SCHACHT[0][0]:
        vierkant([VOET, (KRAAG[0][0], VOET[1])] + KRAAG)
    for n in richtingen:
        _schachtvlak(B, o, n, onder)
        for breed, pad in KRULLEN:
            _lint(B, o, n, pad, breed, max(0.012, breed * 0.8))
        k = o + n * 0.084 - Z * 0.514       # knopje op het blok onder de klok
        draai(B, NOK, k.x, k.y, k.z, [(0.001, -0.022), (0.022, 0), (0, 0.022)], 4)
    draai(B, NOK, x, y, top, [(r, -h) for h, r in KOP], 8)
    h, r = BOL
    draai(B, NOK, x, y, top - h, [(r * math.cos(t), r * math.sin(t)) for t in (k * math.pi / 8 for k in range(-3, 5))], 8)
