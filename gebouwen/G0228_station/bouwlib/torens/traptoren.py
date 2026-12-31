"""Traptoren naast de middenbouw (A4): achtkante schacht, galerij en klokverdieping, met de spits uit spits.py.

Naar 959-3203 en 959-3210 (plattegrond), 959-3205 (voorgevel) en 959-3204 (doorsnede op klokhoogte), getoetst op F65727,
F65726, GN8178 en GN8177. Dossier: boom/A_buitenkant/A4_traptoren/. De maten staan in gebouw.toml, [traptoren]; wat hier als
getal staat is profilering.

De acht vlakken heten naar de windroos van de tekening: Z kijkt naar het plein, O naar de rechtervleugel. Straal is overal de
afstand van het hart tot een vlak.
"""
import math

from mathutils import Vector

from ..geo import Stelsel, Z, boogpunten
from ..penanten import fijn
from .spits import _bol, _hoepel, dakkapelletjes, spits

VLAKKEN = ("Z", "ZO", "O", "NO", "N", "NW", "W", "ZW")
T = math.tan(math.pi / 8)          # halve breedte van een vlak bij straal 1
STEEN, MUUR = "natuursteen", "baksteen"


def traptoren(B, cx, cy, r, z_kraag, z_goot, z_spits, z_top, dak="lei_spits", r_boven=None, m=None, kap=None, vleugeldak=None):
    st = {k: Stelsel((cx, cy, 0), (math.sin(i * math.pi / 4), -math.cos(i * math.pi / 4), 0)) for i, k in enumerate(VLAKKEN)}
    schacht(B, st, r, m, vleugeldak)
    galerij(B, st, r, r_boven, z_kraag, m)
    klok(B, st, r_boven, z_kraag, z_goot, m)
    dakje(B, st["NW"], r_boven, m["dakje"], kap)
    profiel = spits(B, "traptoren", cx, cy, r_boven, z_goot, z_spits, dak)
    bekroning(B, cx, cy, profiel, z_goot, z_top, m["bekroning"])
    if B.detail >= 2:
        dakkapelletjes(B, cx, cy, profiel, z_goot)


# ---------------------------------------------------------------- bouwstenen

def _rond(B, st, mat, rijen, vlakken=VLAKKEN):
    """Lijst om de toren: rijen zijn [straal, hoogte] van onder naar boven."""
    for k in vlakken:
        s = st[k]
        for (a, za), (b, zb) in zip(rijen, rijen[1:]):
            B.vlak(mat, [s.p(-a * T, za, a), s.p(a * T, za, a), s.p(b * T, zb, b), s.p(-b * T, zb, b)])


def _band(B, s, mat, a, u0, u1, z0, z1, uit):
    """Speklaag op een vlak met straal a. u0 of u1 None: loopt door tot de hoek van de achtkant."""
    b = a + uit
    l0, l1 = (-a * T, -b * T) if u0 is None else (u0, u0)
    r0, r1 = (a * T, b * T) if u1 is None else (u1, u1)
    B.vlak(mat, [s.p(l1, z0, b), s.p(r1, z0, b), s.p(r1, z1, b), s.p(l1, z1, b)])
    if fijn(B):
        B.vlak(mat, [s.p(l1, z1, b), s.p(r1, z1, b), s.p(r0, z1, a), s.p(l0, z1, a)])
        B.vlak(mat, [s.p(l0, z0, a), s.p(r0, z0, a), s.p(r1, z0, b), s.p(l1, z0, b)])
        if u0 is not None:
            B.vlak(mat, [s.p(l0, z0, a), s.p(l1, z0, b), s.p(l1, z1, b), s.p(l0, z1, a)])
        if u1 is not None:
            B.vlak(mat, [s.p(r1, z0, b), s.p(r0, z0, a), s.p(r0, z1, a), s.p(r1, z1, b)])


def _wand(B, s, a, links, rechts, z0, z1, gaten, toppen, h, uit):
    """Muurvlak op straal a met openingen onder een segmentboog, en de speklagen (toppen) erop.

    gaten: van onder naar boven dict(b, za, zg, pijl); za onderkant, zg geboorte van de boog. links en rechts None: tot de hoek.
    """
    ul, ur = -a * T if links is None else links, a * T if rechts is None else rechts

    def vlak(ua, ub, za, zb):
        if zb - za > 1e-6 and ub - ua > 1e-6:
            B.vlak(MUUR, [s.p(ua, za, a), s.p(ub, za, a), s.p(ub, zb, a), s.p(ua, zb, a)])

    z = z0
    for g in gaten:
        half, kruin = g["b"] / 2, g["zg"] + g["pijl"]
        assert z <= g["za"] + 1e-6 and kruin < z1 and ul < -half and half < ur, f"venster past niet: {g}"
        vlak(ul, ur, z, g["za"])
        vlak(ul, -half, g["za"], kruin)
        vlak(half, ur, g["za"], kruin)
        boog = _boog(B, g)
        for p, q in zip(boog, boog[1:]):
            B.vlak(MUUR, [s.p(*q, a), s.p(*p, a), s.p(p[0], kruin, a), s.p(q[0], kruin, a)])
        z = kruin
    vlak(ul, ur, z, z1)
    if B.detail < 1:
        return
    for top in toppen:
        if top - h < z0 - 1e-6 or top > z1 + 1e-6:
            continue
        in_ = [g for g in gaten if g["za"] < top - 1e-3 and g["zg"] + g["pijl"] > top - h]
        if in_:
            half = in_[0]["b"] / 2
            _band(B, s, STEEN, a, links, -half, top - h, top, uit)
            _band(B, s, STEEN, a, half, rechts, top - h, top, uit)
        else:
            _band(B, s, STEEN, a, links, rechts, top - h, top, uit)


def _boog(B, g):
    """De boog van een opening, van rechts naar links."""
    return boogpunten(0, g["b"], g["zg"], g["pijl"], 8 if fijn(B) else 4)[0]


def _dagkant(B, s, a, g, diep, mat=MUUR):
    """Zijkanten, boog en onderkant van een opening, diep de muur in."""
    half = g["b"] / 2
    rand = [(-half, g["za"]), (half, g["za"]), *_boog(B, g)]
    for p, q in zip(rand, rand[1:] + rand[:1]):
        B.vlak(mat, [s.p(*p, a), s.p(*q, a), s.p(*q, a - diep), s.p(*p, a - diep)])


def _versiering(B, s, a, g, v, onder, rollaag=True):
    """Aanzet-, dorpel- en sluitsteenblokken van natuursteen en de rollaag om de boog. onder: voet van de dorpelblokken."""
    if B.detail < 2:
        return
    half, kruin = g["b"] / 2, g["zg"] + g["pijl"]
    hoog, breed = v["aanzet_m"]
    dhoog, dbreed = v.get("dorpelblok_m", (0, 0))
    for k in (-1, 1):
        for z0, z1, w in ((g["band"], g["band"] + hoog, breed), (onder, onder + dhoog, dbreed)):
            if w:
                _blok(B, s, a, *sorted((k * half, k * (half + w))), z0, z1, 0.03)
    if "sluitsteen_m" not in v:
        return
    # sluitsteen: van onder smaller dan van boven
    shoog, sbreed = v["sluitsteen_m"]
    u0, u1, d = sbreed * 0.38, sbreed / 2, a + 0.035
    p = [(-u0, kruin - 0.012), (u0, kruin - 0.012), (u1, kruin + shoog), (-u1, kruin + shoog)]
    B.vlak(STEEN, [s.p(*q, d) for q in p])
    if not fijn(B):
        return
    for q, w in zip(p, p[1:] + p[:1]):
        B.vlak(STEEN, [s.p(*q, a - 0.02), s.p(*w, a - 0.02), s.p(*w, d), s.p(*q, d)])
    if not rollaag:
        return
    punten, (cu, cz, r) = boogpunten(0, g["b"], g["zg"], g["pijl"], 8)
    f, d = (r + v["rollaag_m"]) / r, a + 0.012
    buiten = [(cu + (u - cu) * f, cz + (w - cz) * f) for u, w in punten]
    for i in range(8):
        # iets smaller dan het vak: de naad is de voeg tussen de stenen op hun kant
        p, q, qq, pp = ((x[0] + (y[0] - x[0]) * t, x[1] + (y[1] - x[1]) * t)
                        for x, y, t in ((punten[i], punten[i + 1], .06), (punten[i], punten[i + 1], .94),
                                        (buiten[i], buiten[i + 1], .94), (buiten[i], buiten[i + 1], .06)))
        B.vlak(MUUR, [s.p(*q, d), s.p(*p, d), s.p(*pp, d), s.p(*qq, d)])
        for x, y in ((qq, pp), (p, q), (pp, p), (q, qq)):
            B.vlak(MUUR, [s.p(*x, d), s.p(*y, d), s.p(*y, a), s.p(*x, a)])


def _blok(B, s, a, u0, u1, z0, z1, d):
    if fijn(B):
        B.sdoos(s, STEEN, u0, u1, z0, z1, a - 0.01, a + d)
    else:
        B.vlak(STEEN, [s.p(u0, z0, a + d), s.p(u1, z0, a + d), s.p(u1, z1, a + d), s.p(u0, z1, a + d)])


def _afzaat(B, s, a, g, z, diep):
    """Schuine dorpel van baksteen onder een venster, van de onderkant van de opening aan de voorkant tot z achterin."""
    half = g["b"] / 2
    B.vlak(MUUR, [s.p(-half, g["za"], a), s.p(half, g["za"], a), s.p(half, z, a - diep), s.p(-half, z, a - diep)])


def _raam(B, s, a, g, z, diep, regel=True, glas=True):
    """Kozijn in een opening, van de dorpel z tot de boog, met een regel halverwege."""
    half, d = g["b"] / 2, a - diep
    boog = _boog(B, g)
    if glas:
        B.vlak("glas", [s.p(u, w, d) for u, w in [(-half, z), (half, z), *boog]])
    if B.detail < 1:
        return
    w, e = 0.045, d + 0.04
    if not fijn(B) and glas:
        return
    for k in (-1, 1):
        B.sdoos(s, "kozijn", *sorted((k * half, k * (half - w))), z, g["zg"], d, e)
    B.sdoos(s, "kozijn", -half, half, z, z + w, d, e + 0.012)
    if regel:
        zm = z + 0.55 * (g["zg"] - z)
        B.sdoos(s, "kozijn", -half + w, half - w, zm - 0.018, zm + 0.018, d, e - 0.008)
    f = 1 - w / half
    zb = g["zg"]
    for p, q in zip(boog, boog[1:]):
        pi, qi = [(u * f, zb + (v - zb) * f) for u, v in (p, q)]
        B.vlak("kozijn", [s.p(*qi, e), s.p(*pi, e), s.p(*p, e), s.p(*q, e)])
        B.vlak("kozijn", [s.p(*pi, d), s.p(*pi, e), s.p(*qi, e), s.p(*qi, d)])


# ---------------------------------------------------------------- schacht

def schacht(B, st, r, m, vleugeldak):
    """De schacht van de grond tot de galerij: plint, speklagen en trapvensters.

    Beneden staat de toren in de hoek van middenbouw en vleugel. Het oostvlak loopt daar recht door tot de vleugelgevel; pas
    boven de goot van de vleugel begint het vlak op het noordoosten. De drie vlakken in de gebouwen beginnen onder het dak.
    """
    p, v, hoek, top = m["plint"], m["trapvenster"], m["muurhoek"], m["galerij"]["voet_m"]
    h = m["speklaag_hoogte_m"]
    onder = {"Z": 0, "ZO": 0, "O": 0, "ZW": 0, "NO": hoek["onder_m"], "N": hoek["onder_m"], "NW": m["dakrand_m"], "W": m["dakrand_m"]}
    for k in VLAKKEN:
        s, z0 = st[k], onder[k]
        gaten = [] if B.detail < 1 else [_gat(band, kruin, v) for kant, band, kruin in m["trapvensters"] if kant == k]
        if k == "O":
            # tot de afdekking een breder vlak, daarboven het gewone vlak van de achtkant
            zh = hoek["onder_m"]
            u1 = hoek["y_m"] - s.o.y
            laag = [g for g in gaten if g["zg"] < zh]
            _wand(B, s, r, None, u1, z0, zh, laag, m["speklagen_m"], h, 0.012)
            _wand(B, s, r, None, None, zh, top, [g for g in gaten if g not in laag], m["speklagen_m"], h, 0.012)
        else:
            _wand(B, s, r, None, None, z0, top, gaten, m["speklagen_m"], h, 0.012)
        for g in gaten:
            _dagkant(B, s, r, g, v["diep_m"])
            _afzaat(B, s, r, g, g["dorpel"], v["diep_m"])
            _raam(B, s, r, g, g["dorpel"], v["diep_m"])
            _versiering(B, s, r, g, v, g["za"])
    if B.detail >= 1:
        _afdekking(B, st["O"], r, hoek, vleugeldak)
        _plint(B, st, r, p, hoek["y_m"] - st["O"].o.y)


def _gat(band, kruin, v):
    """Trapvenster tussen twee speklagen: onderkant op de ene band, kruin even boven de andere."""
    top = kruin + v["kruin_boven_band_m"]
    return dict(b=v["breedte_m"], za=band, zg=top - v["boog_m"], pijl=v["boog_m"], dorpel=band + v["dorpel_boven_band_m"], band=kruin)


def _plint(B, st, r, p, u_oost):
    """Bakstenen plint met een schuine waterslag van natuursteen (959-3205, 3210)."""
    a, z0, z1, z2 = r + p["uitsteek_m"], p["onder_m"], p["hoogte_m"], p["schouder_m"]
    for k in ("ZW", "Z", "ZO", "O"):
        s = st[k]
        for mat, (d0, za), (d1, zb) in ((MUUR, (a, 0), (a, z0)), (STEEN, (a, z0), (a + .01, z0)), (STEEN, (a + .01, z0), (a + .01, z1)),
                                        (STEEN, (a + .01, z1), (r, z2))):
            u0, u1 = (u_oost, u_oost) if k == "O" else (d0 * T, d1 * T)
            B.vlak(mat, [s.p(-d0 * T, za, d0), s.p(u0, za, d0), s.p(u1, zb, d1), s.p(-d1 * T, zb, d1)])


def _afdekking(B, s, r, hoek, dak):
    """Muur en pannendakje in de hoek tussen de toren en het dak van de vleugel (F65726).

    Boven de goot loopt het oostvlak door tot in het dakschild van de vleugel. Het dakje rust daarop en stijgt naar het westen,
    achter de toren langs. dak: [y, z] van de voet en van de knik van het dakschild.
    """
    (y0, z0), (y1, z1) = dak
    ze, zn, o = hoek["onder_m"], hoek["boven_m"], hoek["oversteek_m"]
    x, y = s.o.x + r, s.o.y
    schild = lambda z: y0 + (z - z0) * (y1 - y0) / (z1 - z0) + .02
    V = lambda a, b, z: Vector((a, b, z))
    voor = hoek["y_m"]
    B.vlak(MUUR, [V(x, voor, z0), V(x, schild(z0), z0), V(x, schild(ze), ze), V(x, voor, ze)])
    half, xn = r * T, x - (r - r * T)               # xn: de hoek tussen het noordoost- en het noordvlak
    helling = (zn - ze) / (x - xn)
    zo = ze - o * helling
    pan = [V(x + o, y + half - o, zo), V(x + o, schild(zo), zo), V(xn, schild(zn), zn), V(xn, y + r, zn), V(x, y + half, ze)]
    B.vlak("dakpan", pan)
    B.vlak("dakpan", [pan[0] - Z * .06, pan[1] - Z * .06, pan[1], pan[0]])
    B.vlak("dakpan", [pan[4] - Z * .06, pan[0] - Z * .06, pan[0], pan[4]])
    B.vlak("dakpan", [V(x, y + half, ze - .06), V(x, schild(ze), ze - .06), pan[1] - Z * .06, pan[0] - Z * .06])
    # het stuk achter het noordvlak is nergens te zien: vlak afgedekt
    xw = hoek["x_m"]
    B.vlak("lood", [V(xw, y + r, zn), V(xn, y + r, zn), V(xn, schild(zn), zn), V(xw, schild(zn), zn)])


# ---------------------------------------------------------------- galerij

# Zuiltje van onder naar boven: [hoogte boven de voet, straal] en materiaal, van F65727 (3,9 keer vergroot, 722 px/m): ring, blok
# en ring, een donkere schacht met ringen, een hals en een kapiteel dat voor de boogjes langs uitbolt. GEB is de hoogte waarop
# de boogjes beginnen.
GEB = .74
ZUIL = ((STEEN, ((0, .055), (.02, .072), (.095, .074), (.105, .058), (.125, .058), (.135, .076), (.235, .076), (.245, .056),
                 (.265, .064), (.295, .044))),
        (MUUR, ((.295, .044), (.37, .044), (.38, .051), (.40, .044), (.45, .051), (.47, .044), (.53, .044))),
        (STEEN, ((.53, .058), (.615, .060), (.625, .050), (.645, .064), (.70, .080), (.755, .082), (.84, .055))))
# Dezelfde verdeling voor de achterkant en het web
ZUIL_GROF = ((STEEN, ((0, .070), (.24, .074), (.295, .044))), (MUUR, ((.295, .044), (.53, .044))), (STEEN, ((.53, .055), (.72, .080), (.84, .055))))


def galerij(B, st, r, rb, z_kraag, m):
    """Uitkraging onder de klokverdieping: blinde boogjes op zuiltjes tegen de muur, drie per vlak, met de waterlijst erboven."""
    g = m["galerij"]
    voet, zg, kruin, lijst = g["voet_m"], g["geboorte_m"], g["kruin_m"], g["lijst_m"]
    n, half = g["boogjes"], rb * T
    pas = 2 * half / n
    b = g["boogje_m"]
    fijn_ = fijn(B)
    for i, k in enumerate(VLAKKEN):
        s = st[k]
        if B.detail < 1:
            B.vlak(MUUR, [s.p(-r * T, voet, r), s.p(r * T, voet, r), s.p(half, zg, rb), s.p(-half, zg, rb)])
            B.vlak(MUUR, [s.p(-half, zg, rb), s.p(half, zg, rb), s.p(half, z_kraag, rb), s.p(-half, z_kraag, rb)])
            continue
        B.vlak(MUUR, [s.p(-r * T, voet, r), s.p(r * T, voet, r), s.p(r * T, kruin, r), s.p(-r * T, kruin, r)])
        if not fijn_:
            # zonder boogjes: een doorgaand vlak op de kapitelen, met de onderkant erbij
            B.vlak(MUUR, [s.p(-half, zg, rb), s.p(half, zg, rb), s.p(half, lijst, rb), s.p(-half, lijst, rb)])
            B.vlak(MUUR, [s.p(-r * T, zg, r), s.p(r * T, zg, r), s.p(half, zg, rb), s.p(-half, zg, rb)])
        else:
            _boogjes(B, s, r, rb, n, pas, b, zg, kruin, lijst)
        # een zuiltje op de linkerhoek van elk vlak en een op elke dam
        for j in range(n):
            a = r + g["zuil_voor_m"]
            f = 1 / math.cos(math.pi / 8) if j == 0 else 1
            q = s.p(-a * T, 0, a) if j == 0 else s.p((j * pas - half) * a / rb, 0, a)
            zuil(B, s, q, voet, (zg - voet) / GEB, 1.12 if j == 0 else 1.0, i)
    if B.detail >= 1:
        o = g["lijst_uit_m"]
        rijen = [(rb - .01, lijst), (rb + o, lijst), (rb + o, lijst + .05), (rb, z_kraag)]
        _rond(B, st, STEEN, rijen if fijn_ else rijen[1:])
    if B.detail >= 1:
        for k in VLAKKEN:
            _band(B, st[k], STEEN, r, None, None, voet - m["speklaag_hoogte_m"], voet, .02)


def zuil(B, s, q, voet, fz, f, i):
    """Een zuiltje: voet, gemetselde schacht en kapiteel. In het web een kantig blokje per deel."""
    if fijn(B):
        voor = i in (0, 1, 2, 7)
        for mat, rijen in ZUIL if voor else ZUIL_GROF:
            for (h0, r0), (h1, r1) in zip(rijen, rijen[1:]):
                B.ring(mat, q.x, q.y, r0 * f, voet + h0 * fz, r1 * f, voet + h1 * fz, 10 if voor else 5)
        return
    if B.detail < 1:
        return
    for mat, rijen in ZUIL_GROF:
        w = max(r0 for _, r0 in rijen) * .9 * f
        z0, z1 = voet + rijen[0][0] * fz, voet + rijen[-1][0] * fz
        p = [q - s.u * w - s.n * .05, q - s.u * w * .7 + s.n * w, q + s.u * w * .7 + s.n * w, q + s.u * w - s.n * .05]
        for c, d in zip(p, p[1:]):
            B.vlak(mat, [c + Z * z0, d + Z * z0, d + Z * z1, c + Z * z1])


def _boogjes(B, s, r, rb, n, pas, b, zg, kruin, lijst):
    half, w = rb * T, b / 2
    dam = -half
    for j in range(n + 1):
        c = -half + (j + .5) * pas
        einde = c - w if j < n else half
        # dam tussen twee boogjes, met de onderkant waarop het kapiteel aansluit
        B.vlak(MUUR, [s.p(dam, zg, rb), s.p(einde, zg, rb), s.p(einde, kruin, rb), s.p(dam, kruin, rb)])
        k0, k1 = max(dam, -r * T), min(einde, r * T)
        B.vlak(MUUR, [s.p(k0, zg, r), s.p(k1, zg, r), s.p(einde, zg, rb), s.p(dam, zg, rb)])
        if j == n:
            break
        boog = [(c + w * math.cos(math.pi * i / 6), zg + (kruin - zg) * math.sin(math.pi * i / 6)) for i in range(7)]
        for p, q in zip(boog, boog[1:]):
            B.vlak(MUUR, [s.p(*q, rb), s.p(*p, rb), s.p(p[0], kruin, rb), s.p(q[0], kruin, rb)])
            B.vlak(MUUR, [s.p(*p, rb), s.p(*q, rb), s.p(*q, r), s.p(*p, r)])
        # sluitsteentje
        zs = kruin + .105
        B.hex(STEEN, [s.p(c + u, z, rb - .01) for u, z in ((-.03, kruin - .01), (.03, kruin - .01), (.055, zs), (-.055, zs))],
              [s.p(c + u, z, rb + .02) for u, z in ((-.03, kruin - .01), (.03, kruin - .01), (.055, zs), (-.055, zs))], rug=False)
        dam = c + w
    B.vlak(MUUR, [s.p(-half, kruin, rb), s.p(half, kruin, rb), s.p(half, lijst, rb), s.p(-half, lijst, rb)])


# ---------------------------------------------------------------- klokverdieping

def klok(B, st, a, z0, z_goot, m):
    """Klokverdieping: open rondboogvensters in de vier rechte vlakken, dichte nissen in de schuine (959-3204 en alle foto's)."""
    k_, v = m["klok"], m["trapvenster"]
    h, toppen = m["speklaag_hoogte_m"], k_["speklagen_m"]
    z1 = k_["lijst_m"]
    kruin = k_["kruin_m"]
    g = dict(b=k_["breedte_m"], za=z0, zg=kruin - v["boog_m"], pijl=v["boog_m"], band=toppen[-1])
    dorpel, dik, nis = k_["dorpel_m"], k_["muur_m"], k_["nis_m"]
    schacht = m.get("spiltrap", True) and m.get("bovenbouw", True)
    fijn_ = fijn(B) or schacht
    for i, k in enumerate(VLAKKEN):
        s, recht = st[k], i % 2 == 0
        if B.detail < 1:
            _wand(B, s, a, None, None, z0, z_goot, [], [], h, 0)
            continue
        _wand(B, s, a, None, None, z0, z1, [g], toppen, h, .012)
        _afzaat(B, s, a, g, dorpel, nis if not recht else k_["kozijn_diep_m"] + .04)
        _versiering(B, s, a, g, v, z0, rollaag=k not in ("N", "NW", "W"))
        if not recht:
            _dagkant(B, s, a, g, nis)
            half = g["b"] / 2
            B.vlak(MUUR, [s.p(u, w, a - nis) for u, w in [(-half, dorpel), (half, dorpel), *_boog(B, g)]])
            for top in toppen:
                _band(B, s, STEEN, a - nis, -half, half, top - h, top, .012)
        elif not fijn_:
            _dagkant(B, s, a, g, nis)
            B.vlak("roet", [s.p(u, w, a - nis) for u, w in [(-g["b"] / 2, dorpel), (g["b"] / 2, dorpel), *_boog(B, g)]])
        else:
            open_ = dict(g, za=dorpel)
            _dagkant(B, s, a, dict(g), k_["kozijn_diep_m"])
            _dagkant(B, s, a - k_["kozijn_diep_m"], open_, dik - k_["kozijn_diep_m"])
            _raam(B, s, a, open_, dorpel, k_["kozijn_diep_m"] + .04, regel=False, glas=False)
    if B.detail < 1:
        return
    if fijn_:
        _binnen(B, st, a - dik, z0, z_goot, dict(g, za=dorpel), schacht)
    _kroonlijst(B, st, a, z1, z_goot)


def _binnen(B, st, a, z0, z1, g, schacht=False):
    """Binnenkant van de klokkamer, te zien door de open vensters."""
    for i, k in enumerate(VLAKKEN):
        s = st[k]
        j0 = B.merk()
        _wand(B, s, a, None, None, z0 + .05, z1 - .1, [g] if i % 2 == 0 else [], [], 0, 0)
        if schacht:
            # Laat de rechterhoek exact vallen op de linkerhoek van het volgende veld.
            hoek = s.p(a*T, 0, a).xy
            volgend = st[VLAKKEN[(i+1)%8]]
            for _, vlak in B.v[j0:]:
                for j, q in enumerate(vlak):
                    if (q.xy-hoek).length < .00001:
                        vlak[j] = volgend.p(-a*T, q.z, a)
        B.v[j0:] = [(mat, p[::-1]) for mat, p in B.v[j0:]]
    if not schacht:
        B.vlak("luifelhout", [st[k].p(-a * T, z0 + .05, a) for k in VLAKKEN])
    B.vlak("luifelhout", [st[k].p(-a * T, z1 - .1, a) for k in reversed(VLAKKEN)])


def _kroonlijst(B, st, a, z0, z_goot):
    """Lijst onder de dakvoet: een smalle lijst met tandjes, daarboven een holle bak tot onder de zinken rand van de spits."""
    z2 = z_goot - .10
    zt = z0 + .10
    if not fijn(B):
        _rond(B, st, "zink", [(a, z0), (a + .045, z0 + .08), (a + .05, zt + .05), (a + .12, z2)])
        return
    _rond(B, st, "luifelhout", [(a, z0), (a + .022, z0), (a + .022, z0 + .03)])
    _rond(B, st, "luifelhout", [(a + .012, z0 + .03), (a + .012, zt)])
    _rond(B, st, "luifelhout", [(a + .012, zt), (a + .05, zt), (a + .05, zt + .035), (a + .06, zt + .05), (a + .07, zt + .10),
                                (a + .10, zt + .15), (a + .13, z2)])
    n = 15
    for k in ("ZW", "Z", "ZO", "O", "NO"):
        s, b = st[k], a + .012
        for i in range(n):
            u = (2 * (i + .5) / n - 1) * b * T
            p = [(u - .02, z0 + .035), (u + .02, z0 + .035), (u + .02, zt), (u - .02, zt)]
            q = [s.p(x, z, b + .028) for x, z in p]
            w = [s.p(x, z, b) for x, z in p]
            B.vlak("luifelhout", q)
            for x, y in ((0, 1), (1, 2), (3, 0)):
                B.vlak("luifelhout", [w[x], w[y], q[y], q[x]])


# ---------------------------------------------------------------- dakje naar de middenbouw

def dakje(B, s, a, d, kap):
    """Leien zadeldakje onder 45 graden van het noordwestvlak naar het dak van de middenbouw (959-3204, 3205, F65727).

    Het ligt achter de hoekkeper van het grote dak: die loopt op de tekening en op de foto's ononderbroken door. De voorkant
    sluit daarom aan op de keper, de achterkant op het zijschild. kap: middenbouw_dak.Dak.
    """
    zn, zg, half = d["nok_m"], d["goot_m"], d["half_m"]
    val, w = (zn - zg) / half, a * T
    c, langs, dwars = s.o, s.n, -s.u          # dwars wijst van het plein af

    def punt(u, l, z):
        return Vector((c.x + langs.x * l + dwars.x * u, c.y + langs.y * l + dwars.y * u, z))

    def tot_schild(u, z):
        return punt(u, (kap.x(z - kap.g) - c.x - dwars.x * u) / langs.x, z)

    def keper(z):
        return Vector((kap.x(z - kap.g), kap.y0 + kap.voor(z - kap.g), z))

    def boven(z):
        """Hoe ver de keper op hoogte z boven het voorvlak van het dakje ligt."""
        u = (keper(z) - c).dot(dwars)
        return z - (zn + val * u)
    lo, hi = zg - .5, zn
    for _ in range(30):
        mid = (lo + hi) / 2
        lo, hi = (lo, mid) if boven(mid) > 0 else (mid, hi)
    zp = (lo + hi) / 2
    nok0, nok1 = punt(0, a - .05, zn), tot_schild(0, zn)
    hoek_v, hoek_a = punt(-w, a, zn - val * w), punt(half, a, zg)
    B.vlak("lei", [nok0, nok1, keper(zp), hoek_v])
    # van de hoek van de toren naar de keper, tot in de holle dakvoet
    voet = kap.g + .3
    rand = [keper(zp + (voet - zp) * i / 3) for i in range(4)]
    for p, q in zip(rand, rand[1:]):
        B.vlak("lei", [hoek_v, p, q])
    B.vlak("lei", [hoek_v, punt(-w, a, voet), rand[-1]])
    # achterkant met zijn wang op het zijschild
    B.vlak("lei", [nok1, nok0, hoek_a, tot_schild(half, zg)])
    zs = [zg + (voet - zg) * i / 3 for i in range(4)]
    B.vlak("lei", [hoek_a, punt(half, a, voet)] + [tot_schild(half, z) for z in reversed(zs)])
    if fijn(B):
        B.staaf("lood_donker", nok0, nok1, .04, 6)


# ---------------------------------------------------------------- bekroning

def _knoop(B, mat, cx, cy, z, r, h, seg, a0=0.0):
    """Ring om de makelaar of de loden hals: straal r, hoogte h."""
    rij = [(r * .55, z - h / 2), (r, z - h / 4), (r, z + h / 4), (r * .55, z + h / 2)]
    for (r0, z0), (r1, z1) in zip(rij, rij[1:]):
        B.ring(mat, cx, cy, r0, z0, r1, z1, seg, a0, a0 + 2 * math.pi)


def _lijn(B, mat, pts, dik, seg=4):
    for p, q in zip(pts, pts[1:]):
        B.staaf(mat, p, q, dik, seg)


def bekroning(B, cx, cy, r, z_goot, z_top, k, achtkant=True):
    """Loden hals met ringen op de spits, vier haken, bol, makelaar met krans, windvaan en lelie.

    Vorm van 959-3205 en 3206, hoogten en maten zoals gebouwd van F65727 en GN8177. r: straal van de spits boven z_goot.
    Ook voor de zuidtoren (#58): die is rond en heeft geen windvaan (geen vaan_m in k).
    """
    fijn_ = fijn(B)
    ij, f, a0, seg = ("gietijzer", 1 / math.cos(math.pi / 8), math.pi / 8, 8) if achtkant else ("gietijzer", 1, 0, 16 if fijn_ else 8)
    ze, (zh, rh) = k["einde_lei_m"], k["hals_m"]
    kegel = lambda z: max(r(z - z_goot) + .012, rh)
    zs = [ze] + ([z for z, _ in k["ringen_m"]] if B.detail >= 2 else []) + [zh]
    for z0, z1 in zip(zs, zs[1:]):
        B.ring("lood_donker", cx, cy, kegel(z0) * f, z0, kegel(z1) * f, z1, seg, a0, a0 + 2 * math.pi)
    zb, rb, hb = k["bol_m"]
    if B.detail < 2:
        if B.detail:
            _bol(B, ij, cx, cy, zb, rb, hb / 2, 6)
            B.paal(ij, cx, cy, zh, z_top, .03, 3)
        return

    # loden hals: een rand over de bovenste leien en vier ringen
    _knoop(B, "lood_donker", cx, cy, ze + .01, (kegel(ze) + .015) * f, .05, seg, a0)
    for z, rr in k["ringen_m"]:
        _knoop(B, "lood_donker", cx, cy, z, rr * f, .05, seg, a0)
    _bol(B, ij, cx, cy, zb, rb, hb / 2, 16 if fijn_ else 8)
    zk, rk, hk = k["krans_m"]
    z_lelie, z_boven = k["lelie_m"], zk + hk / 2
    B.paal(ij, cx, cy, zh, zk - hk / 2, .042, 8 if fijn_ else 4)
    B.paal(ij, cx, cy, zk - hk / 2, z_lelie, .022, 6 if fijn_ else 3)
    n = 8 if fijn_ else 5
    for z, rr in [(zh, .075)] + [(z, .062) for z in k["mastringen_m"]] + [(k.get("vaanring_m", (z_boven + z_lelie) / 2), .045), (z_lelie - .16, .045)]:
        _knoop(B, ij, cx, cy, z, rr, .06, n)

    # vier haken onder de hals
    for i in range(4):
        a = i * math.pi / 2
        zz = k.get("haken_m", ze)
        b = kegel(zz)
        pts = [(b - .03, .02), (b + .02, -.05), (b + .06, -.08), (b + .095, -.05), (b + .095, .01), (b + .07, .05), (b + .085, .08)]
        pts = [(cx + d * math.cos(a), cy + d * math.sin(a), zz + z) for d, z in (pts if fijn_ else pts[1:6:2])]
        _lijn(B, ij, pts, .013, 4 if fijn_ else 3)

    # krans: staande hoepels met punten naar buiten
    hoeken = (math.pi / 12, 5 * math.pi / 12, 9 * math.pi / 12) if fijn_ else (0, math.pi / 2)
    for a in hoeken:
        _hoepel(B, ij, cx, cy, zk, rk, hk / 2, a, .020, 16 if fijn_ else 8)
        if not fijn_:
            continue
        ca, sa = math.cos(a), math.sin(a)
        for i in range(12):
            t = 2 * math.pi * (i + .5) / 12
            punt = lambda d: (cx + (rk + d) * math.cos(t) * ca, cy + (rk + d) * math.cos(t) * sa, zk + (hk / 2 + d) * math.sin(t))
            B.staaf(ij, punt(0), punt(.05), .016, 3)
            B.staaf(ij, punt(.05), punt(.075), .030, 3)

    if "vaan_m" in k:
        _vaan(B, ij, cx, cy, k, fijn_)

    # krullen boven op de krans, en de lelie met zijn punt
    if fijn_:
        for i in range(4):
            c, s = math.cos(i * math.pi / 2 + math.pi / 4), math.sin(i * math.pi / 2 + math.pi / 4)
            plek = lambda rij, z: [(cx + d * c, cy + d * s, z + h) for d, h in rij]
            _lijn(B, ij, plek([(.02, .02), (.075, .05), (.085, .11), (.04, .15), (.07, .20), (.105, .20), (.10, .165)], z_boven), .011, 3)
            _lijn(B, ij, plek([(.02, -.10), (.045, -.02), (.075, .035), (.10, .03), (.095, 0), (.07, -.005)], z_lelie), .014, 3)
    else:
        B.ring(ij, cx, cy, .02, z_lelie - .10, .09, z_lelie + .03, 4)
        B.ring(ij, cx, cy, .09, z_lelie + .03, .02, z_lelie + .05, 4)
    n = 6 if fijn_ else 3
    B.ring(ij, cx, cy, .024, z_lelie, .012, z_top - .13, n)
    B.ring(ij, cx, cy, .012, z_top - .13, .030, z_top - .09, n)
    B.ring(ij, cx, cy, .030, z_top - .09, 0, z_top, n)


def _vaan(B, ij, cx, cy, k, fijn_):
    """Vaan en pijl, in de stand van GN8177."""
    a = math.radians(k["vaan_richting_graden"])
    e = Vector((math.cos(a), math.sin(a), 0))
    st = Stelsel((cx, cy, 0), (math.sin(a), -math.cos(a), 0))      # u langs de vaan
    z0, z1, L, P = *k["vaan_m"], k["pijl_m"]
    dik = .014
    for z in (z0, z1):
        B.staaf(ij, st.p(0, z, 0), st.p(L - .03, z, 0), dik, 4 if fijn_ else 3)
    B.staaf(ij, st.p(0, z0, 0), st.p(-P + .10, z0, 0), dik, 4 if fijn_ else 3)
    rand = [(L - .065, z0 - .06), (L, z0 - .06), (L, z1 + .06), (L - .065, z1 + .06)]
    if fijn_:
        tanden = 6
        stap = (z1 - z0 + .12) / tanden
        buiten = []
        for i in range(tanden):
            z = z0 - .06 + i * stap
            buiten += [(L - .025, z), (L, z + .02), (L, z + stap - .02), (L - .025, z + stap)]
        rand = [(L - .065, z0 - .06)] + buiten + [(L - .065, z1 + .06)]
    pijl = [(-P, z0), (-P + .12, z0 - .045), (-P + .09, z0), (-P + .12, z0 + .045)]
    for vorm in (rand, pijl):
        B.vlak(ij, [st.p(u, z, .004) for u, z in vorm])
        B.vlak(ij, [st.p(u, z, -.004) for u, z in vorm[::-1]])
    if fijn_:
        B.staaf(ij, st.p(.09, z0, 0), st.p(.09, z1, 0), .010)
        # het snijwerk in de vaan is op geen enkele bron te lezen: krullen in een open vlak
        m_, h_ = (.09 + L - .065) / 2, (z0 + z1) / 2
        for kant in (1, -1):
            b = [(kant * (.10 - .012 * i) * math.cos(.9 * i), kant * (.12 + (.10 - .012 * i) * math.sin(.9 * i))) for i in range(7)]
            _lijn(B, ij, [st.p(m_, h_, 0)] + [st.p(m_ + u, h_ + z, 0) for u, z in b], .008, 3)
        _hoepel(B, ij, *(Vector((cx, cy, 0)) - e * (P - .36)).xy, z0, .05, .035, a, .009, 8)
        for kant in (1, -1):
            krul = [(.30, 0), (.27, .03), (.23, .055), (.19, .045), (.19, .02), (.22, .015)]
            _lijn(B, ij, [st.p(-P + u, z0 + kant * z, 0) for u, z in krul], .009, 3)
