"""Penanten met versnijdingen, getrapte dagkanten en bordessen van de middenbouw.

Naar 959-3205 (voorgevel), 959-3209 (doorsnede GH) en de plattegronden 959-3210 en 959-3211.
Een penant is op de plattegrond een kruis: een voorarm op de gevel en, op de hoeken, een zijarm.
Elke arm springt boven een versnijding terug. Een versnijding is een schuin vlak van overlappende rijen stenen,
met een druiprand onderaan (959-3209, F65727).
"""
import math
from .geo import Z, fijn, voor

STEEN = "natuursteen"
RIJ, STEEK = 0.135, 0.061        # hoogte van een rij stenen op een versnijding en breedte van een steen met zijn voeg (F65727). A.


def banden(toppen, h, uit=0.025, mat=STEEN):
    """Speklagen als banden voor gevel(), uit de gemeten bovenkanten."""
    return [(t - h, h, uit, mat) for t in toppen]


def _schuin(B, st, mat, onder, boven, open=False):
    """Afgeknotte piramide zonder achterkant. onder en boven: (u0, u1, z, d) van de voorrand. open: ook zonder voorkant."""
    a0, a1, za, da = onder
    b0, b1, zb, db = boven
    if not open:
        B.vlak(mat, [st.p(a0, za, da), st.p(a1, za, da), st.p(b1, zb, db), st.p(b0, zb, db)])
    B.vlak(mat, [st.p(a1, za, da), st.p(a1, za, 0), st.p(b1, zb, 0), st.p(b1, zb, db)])
    B.vlak(mat, [st.p(a0, za, 0), st.p(a0, za, da), st.p(b0, zb, db), st.p(b0, zb, 0)])


def rijen(B, st, u0, u1, onder, boven, n, over, druip=0.0):
    """Schuin vlak van n rijen stenen op hun kant, die als dakpannen over elkaar liggen (959-3209, F65727).

    onder en boven: (z, d) van het vlak eronder. over: zo ver ligt de onderrand van een rij boven de rij eronder; druip: extra voor de
    onderste rij. Het volle model heeft losse stenen met voegen.
    """
    (z0, d0), (z1, d1) = onder, boven
    lang = math.hypot(z1 - z0, d1 - d0)
    nz, nd = (d0 - d1) / lang, (z1 - z0) / lang     # recht op het schuine vlak, naar buiten
    vol = fijn(B)
    mat = "voegwerk" if vol else "baksteen"
    stenen = max(1, round((u1 - u0) / STEEK)) if vol else 0
    breed = (u1 - u0) / stenen if vol else 0
    for i in range(n):
        a, b = ((z0 + (z1 - z0) * k / n, d0 + (d1 - d0) * k / n) for k in (i, i + 1))
        w = over + (druip if not i else 0)
        e = (a[0] + nz * w, a[1] + nd * w)
        B.vlak(mat, [st.p(u0, *a), st.p(u1, *a), st.p(u1, *e), st.p(u0, *e)])
        B.vlak(mat, [st.p(u0, *e), st.p(u1, *e), st.p(u1, *b), st.p(u0, *b)])
        B.vlak("baksteen", [st.p(u1, *a), st.p(u1, *b), st.p(u1, *e)])
        B.vlak("baksteen", [st.p(u0, *e), st.p(u0, *b), st.p(u0, *a)])
        for j in range(stenen):                     # de kop en de bovenkant van elke steen, 3 mm voor de voeg
            p, q = u0 + j * breed + .004, u0 + (j + 1) * breed - .004
            h = [(z + y * .003, d + x * .003) for (z, d), y, x in ((a, -nd, nz), (e, nz - nd, nd + nz), (b, nz, nd))]
            B.vlak("rollaag", [st.p(p, *h[0]), st.p(q, *h[0]), st.p(q, *h[1]), st.p(p, *h[1])])
            B.vlak("rollaag", [st.p(p, *h[1]), st.p(q, *h[1]), st.p(q, *h[2]), st.p(p, *h[2])])


def arm(B, st, u0, u1, uit, versnijding, top, lagen, plint):
    """Eén arm van een penant op het gevelvlak van st.

    uit: uitsteek per schacht, van onder naar boven. versnijding: [z onder, z boven] ertussen.
    lagen: de speklagen van de gevel, die om de penant heen lopen. plint: van en schouder_van geven het materiaal.
    """
    p, z0, z1 = plint["uitsteek_m"], plint["hoogte_m"], plint["schouder_m"]
    B.sdoos(st, plint.get("van", "hardsteen"), u0 - p, u1 + p, 0, z0, 0, uit[0] + p)
    _schuin(B, st, plint.get("schouder_van", "hardsteen"), (u0 - p, u1 + p, z0, uit[0] + p), (u0, u1, z1, uit[0]))
    schachten = []
    z = z1
    for d, (a, b) in zip(uit, versnijding):
        schachten.append((z, a, d))
        z = b
    schachten.append((z, top, uit[-1]))
    for za, zb, d in schachten:
        B.sdoos(st, "baksteen", u0, u1, za, zb, 0, d)
    for (a, b), d, e in zip(versnijding, uit, uit[1:]):
        _schuin(B, st, "baksteen", (u0, u1, a, d), (u0, u1, b, e), B.detail > 0)
        if B.detail > 0:
            rijen(B, st, u0, u1, (a, d), (b, e), round((b - a) / RIJ), .045, .02)
    if B.detail < 1:
        return
    for zb, h, du, mat in lagen:
        du = voor(B, du)
        for za, ze, d in schachten:
            if za <= zb + .02 and zb + h <= ze + .02:
                B.sdoos(st, mat, u0 - du * .6, u1 + du * .6, max(zb, za), min(zb + h, ze), 0, d + du * .6)


def _boog(uc, half, zg, pijl, n):
    """Punten van links naar rechts over een segmentboog met halve breedte half."""
    if pijl <= 0:
        return [(uc - half, zg), (uc + half, zg)]
    r = (half * half + pijl * pijl) / (2 * pijl)
    a = math.asin(min(1, half / r))
    if pijl > half:
        a = math.pi - a
    return [(uc + r * math.sin(-a + 2 * a * i / n), zg + pijl - r + r * math.cos(-a + 2 * a * i / n))
            for i in range(n + 1)]


def dagkant(B, st, uc, z0, zg, pijl, stappen, lagen, neut):
    """Getrapte dagkant: per sprong een wang de muur in en een smal vlak evenwijdig aan de gevel.

    stappen: [halve breedte, diepte] van buiten naar binnen; de diepte is het eind van die wang.
    lagen: de waterslag van de plint en daarna de speklagen. neut: hoogte van de voet van het colonnet, op de waterslag.
    """
    n = 12 if fijn(B) else 4
    # De wang is van baksteen, met de waterslag en de speklagen erin (F65727).
    delen, z = [], z0
    for zb, h, _, mat in (sorted(lagen) if fijn(B) else lagen[:1]):
        if zb >= z and zb + h <= zg:
            delen += [(z, zb, "baksteen"), (zb, zb + h, mat)]
            z = zb + h
    delen.append((z, zg, "baksteen"))
    diep = 0.0
    for k, (half, tot) in enumerate(stappen):
        volgend = stappen[k + 1][0] if k + 1 < len(stappen) else None
        for s in (-1, 1):
            u = uc + s * half
            for za, zb, mat in delen:
                if zb - za < 1e-4:
                    continue
                B.vlak(mat, [st.p(u, za, -diep), st.p(u, zb, -diep), st.p(u, zb, -tot), st.p(u, za, -tot)][::s])
                if volgend:
                    v = uc + s * volgend
                    B.vlak(mat, [st.p(v, za, -tot), st.p(u, za, -tot), st.p(u, zb, -tot), st.p(v, zb, -tot)][::s])
        buiten = _boog(uc, half, zg, pijl * half / stappen[0][0], n)
        rand = buiten
        if n < 10 and k == 0:           # web: de eerste wang volgt de tien stukken van de gevelopening (geo.gevel), anders blijft er een kier
            rand = _boog(uc, half, zg, pijl, 10)
            buiten = [buiten[0], *((uc + (u - uc) * 1.08, z + .1) for u, z in buiten[1:-1]), buiten[-1]]
        for a, b in zip(rand, rand[1:]):
            B.vlak("baksteen", [st.p(*b, -diep), st.p(*a, -diep), st.p(*a, -tot), st.p(*b, -tot)])
        if volgend:
            binnen = _boog(uc, volgend, zg, pijl * volgend / stappen[0][0], n)
            for a, b, c, d in zip(buiten, buiten[1:], binnen[1:], binnen):
                B.vlak("baksteen", [st.p(*d, -tot), st.p(*c, -tot), st.p(*b, -tot), st.p(*a, -tot)])
        diep = tot
    if fijn(B):
        # Het ronde colonnet in de buitenste hoek, op een voet van hardsteen (3210, GN11218). De speklagen lopen eromheen (F65727).
        half, tot = stappen[0]
        for s in (-1, 1):
            u = uc + s * (half - .052)
            for za, zb, mat in delen:
                if zb > neut + .06:
                    B.staaf(mat, st.p(u, max(za, neut + .06), -tot + .052), st.p(u, zb, -tot + .052), .046, 10)
            B.sdoos(st, "hardsteen", u - .055, u + .055, neut, neut + .09, -tot, -tot + .115)


def _omtrek(x0, x1, y0, y1, r, r_achter=0.0, n=5):
    """Omtrek van een trede van linksachter via de voorrand naar rechtsachter (y1 is voor, dus kleiner)."""
    pad = []

    def hoek(cx, cy, straal, van):
        for i in range(n + 1):
            a = van + math.pi / 2 * i / n
            pad.append((cx + straal * math.cos(a), cy + straal * math.sin(a)))

    if r_achter > 0:
        pad.append((x0 + r_achter, y0))
        hoek(x0 + r_achter, y0 - r_achter, r_achter, math.pi / 2)
    else:
        pad.append((x0, y0))
    if r > 0:
        hoek(x0 + r, y1 + r, r, math.pi)
        hoek(x1 - r, y1 + r, r, 1.5 * math.pi)
    else:
        pad += [(x0, y1), (x1, y1)]
    if r_achter > 0:
        hoek(x1 - r_achter, y0 - r_achter, r_achter, 0)
        pad.append((x1 - r_achter, y0))
    else:
        pad.append((x1, y0))
    return pad


def bordes(B, x0, x1, y_muur, y_voor, vloer, n, aantrede, y_treden=None, opzij=None, stralen=(.13, .17, .2, .2)):
    """Bordes met n optreden en afgeronde hoeken. y_treden: hier sluiten de treden aan (de plint).
    opzij: aantrede aan de zijkanten, als die anders is dan aan de voorkant."""
    opzij = aantrede if opzij is None else opzij
    if y_treden is None:
        y_treden = y_muur
    rond = B.detail >= 2
    for k in range(n):
        a = aantrede * k
        z = vloer * (n - k) / n
        laatste = rond and k == n - 1 and y_treden != y_muur
        pad = _omtrek(x0 - opzij * k, x1 + opzij * k, y_muur if k == 0 else y_treden, y_voor - a,
                      stralen[min(k, len(stralen) - 1)] if rond else 0,
                      stralen[-1] if laatste else 0, 5 if fijn(B) else 2)
        B.vlak("hardsteen", [(x, y, z) for x, y in pad])
        for (xa, ya), (xb, yb) in zip(pad, pad[1:]):
            B.vlak("hardsteen", [(xa, ya, z - vloer / n), (xb, yb, z - vloer / n), (xb, yb, z), (xa, ya, z)])


def kraag(B, st, u, kant, z0, z1, uit, dik, voor):
    """Kraagsteen onder de aanzet van de topgevel, met een krul aan de buitenkant (3205)."""
    n = 6 if fijn(B) else 2
    h = z1 - z0
    prof = [(uit * math.sin(math.pi / 2 * i / n), z0 + h * .55 * (1 - math.cos(math.pi / 2 * i / n))) for i in range(n + 1)]
    prof += [(uit, z1)]
    for d in (voor, -dik):
        B.vlak(STEEN, [st.p(u + kant * a, z, d) for a, z in prof] + [st.p(u, z1, d)])
    for (a, za), (b, zb) in zip(prof, prof[1:]):
        B.vlak(STEEN, [st.p(u + kant * a, za, voor), st.p(u + kant * a, za, -dik),
                       st.p(u + kant * b, zb, -dik), st.p(u + kant * b, zb, voor)])
