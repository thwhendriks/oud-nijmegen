"""Fabrieksschoorsteen van het ketelhuis (D3.2), naar het aanzicht 1:50 op HUA 959-3215.

Van onder naar boven: een vierkante sokkel in de perronmuur met een afgeschuinde kap en vier hoekpinakels, een
achtkante schacht tot en met de siersband, daarboven een ronde schacht en een ronde kroon op consoles. Wat zich
herhaalt (laag van een hoekpinakel, bolpinakel, console, puntsteen) is één element dat rond wordt gezet.

`toestand` in gebouw.toml kiest de staat: "1894" is precies de tekening, "peiljaar" is de schoorsteen zoals hij in de
jaren dertig op de foto's staat (hoger, zonder siersband, met ijzeren banden en een beroete kroon).
"""
import copy
import math

from ..geo import Stelsel
from . import gevelwerk as gw
from .douanegebouw import RECHTS
from .gevelwerk import BAK, HARD, IJZER, STEEN, Vlak, boogring, gat

ROET = "roet"
BEROET = "beroet"
BAND = "draad"                 # zwart ijzer, zonder verf


def fabrieksschoorsteen(B, s):
    """Bouwt verder in het gekozen bouwdeel (ketelhuis)."""
    x, y = s["hart_m"]
    p = s["peiljaar"] if s["toestand"] == "peiljaar" else None
    if p:
        s = _naar_peiljaar(s, p)
    _sokkel(B, x, y, s["sokkel"])
    _achtkant(B, x, y, s["schacht"], s["siersband"])
    _rond(B, x, y, s["schacht"], s["kroon"], p["roet_vanaf_m"] if p else None)
    if B.detail < 1:
        return
    if p:
        _spanbanden(B, x, y, s, p)
    for k in range(0 if p else 8):
        _bolpinakel(B, x, y, math.pi / 8 + k * math.pi / 4, s["siersband"]["pinakel"])
    if B.detail < 2:
        return
    b = s["siersband"]
    r, z, breed, uit, n = b["puntstenen_m"]
    for k in range(0 if p else 8):
        for i in range(n):                             # de eerste staat op de hoek van het achtkant
            t = r * math.tan(math.pi / 8) * (2 * i / n - 1)
            h = k * math.pi / 4 + (0 if i else -math.pi / 8)
            _puntsteen(B, x, y, h, *((r, t) if i else (r / math.cos(math.pi / 8) - 0.012, 0)), z, breed, uit)
    kr = s["kroon"]
    r, z, breed, uit, n = kr["puntstenen_m"]
    for k in range(n):
        _puntsteen(B, x, y, 2 * math.pi * k / n, r - 0.002, 0, z, breed, uit, kr.get("mat", BAK))
    n = kr["consoles"]
    for k in range(n):
        _console(B, x, y, 2 * math.pi * k / n, kr)
    _bliksemafleider(B, x, y, s["bliksemafleider"])


def _naar_peiljaar(s, p):
    """De maten van de tekening, omgezet naar de staat op de foto's van de jaren dertig."""
    s = copy.deepcopy(s)
    dz = p["hoger_m"]
    s["schacht"]["rond_m"][-1][0] += dz                # de ronde schacht loopt verder door, met dezelfde maat bovenaan
    kr = s["kroon"]
    for deel in ("profiel_m", "console_m", "druppel_m"):
        kr[deel] = [[z + dz, *rest] for z, *rest in kr[deel]]
    kr["puntstenen_m"][1] += dz
    kr["mat"] = BEROET
    s["siersband"]["profiel_m"] = p["rand_m"]
    b = s["bliksemafleider"]
    van, tot = p["afleider_recht_m"]                   # zonder siersband hoeft de stang er niet omheen
    grens = p["roet_vanaf_m"] - dz
    b["lijn_m"] = [[z + dz if z > grens else z, a] for z, a in b["lijn_m"] if not van < z < tot]
    b["beugels_m"] = [[z + dz if z > grens else z, a] for z, a in b["beugels_m"]]
    b["mof_m"][0] += dz
    return s


def _punt(x, y, h, r, t, z):
    """Punt op afstand r van de as in de richting h, t opzij."""
    c, s = math.cos(h), math.sin(h)
    return (x + r * c - t * s, y + r * s + t * c, z)


def _draai(B, mat, x, y, rijen, seg):
    """Omwentelt het profiel [[hoogte, halve breedte], ...] van onder naar boven; 4 of 8 kanten staan recht op de assen."""
    f = 1 / math.cos(math.pi / seg) if seg <= 8 else 1.0
    a = math.pi / seg if seg <= 8 else 0.0
    for (z0, r0), (z1, r1) in zip(rijen, rijen[1:]):
        B.ring(mat, x, y, r0 * f, z0, r1 * f, z1, seg, a, a + 2 * math.pi)


def _op(rijen, z):
    """Halve breedte van een taps deel op hoogte z."""
    (z0, r0), (z1, r1) = rijen
    return r0 + (r1 - r0) * (z - z0) / (z1 - z0)


# ---------------------------------------------------------------- sokkel

def _sokkel(B, x, y, s):
    h, (k0, k1, k2) = s["plint_half_m"], s["plint_kap_m"]
    romp = s["romp_m"]
    if B.detail < 1:
        _draai(B, BAK, x, y, [[0, h], [k0, h], [k2, romp[0][1]], *romp[1:], s["kap_m"][-1], [s["kap_m"][-1][0], 0.9]], 4)
        return
    for k in range(4):                                 # de kant naar het noorden heeft de boogopening
        n = (round(math.cos(k * math.pi / 2)), round(math.sin(k * math.pi / 2)), 0)
        st = Stelsel((x + n[0] * h, y + n[1] * h, 0), n)
        v = Vlak(B, st, -h, h, 0, k0)
        if n == RECHTS:
            o = s["opening"]
            v.opening(gat(0, o["breedte_m"], o["drempel_m"][1] - 0.02, o["geboorte_m"], o["boog_m"], o["diep_m"], BAK))
        v.maak()
        if n == RECHTS:
            boogring(B, st, 0, o["breedte_m"], o["geboorte_m"], o["boog_m"], o["ring_m"], 0, ())
            B.sdoos(st, HARD, -o["breedte_m"] / 2, o["breedte_m"] / 2, *o["drempel_m"], -o["diep_m"], 0.015)
    _draai(B, STEEN, x, y, [[k0, h], [k0, h + 0.006], [k1, h + 0.006], [k2, romp[0][1]]], 4)
    _draai(B, BAK, x, y, romp + s["kap_m"] + [[s["kap_m"][-1][0], 0.75]], 4)
    p = s["hoekpinakel"]
    for sx in (-1, 1):
        for sy in (-1, 1):
            _hoekpinakel(B, x, y, sx, sy, p)


def _hoekpinakel(B, x, y, sx, sy, p):
    """Vierzijdige piramide van gelijke lagen (een recht stukje en een schuin stuk) met een knop."""
    z0, stap, recht, n = p["laag_m"]
    (c0, h0), (c1, h1) = p["voet_m"], p["top_m"]
    seg = 4
    f, a = math.sqrt(2), math.pi / 4

    def ring(mat, za, ca, ha, zb, cb, hb):
        q = [[(x + sx * c + u * h, y + sy * c + w * h, z) for u, w in ((1, 1), (-1, 1), (-1, -1), (1, -1))]
             for z, c, h in ((za, ca, ha), (zb, cb, hb))]
        for i in range(4):
            j = (i + 1) % 4
            B.vlak(mat, [q[0][i], q[0][j], q[1][j], q[1][i]])

    if not gw.fijn(B):                                 # minder, hogere lagen geven hetzelfde silhouet
        n, stap, recht = 1, stap * n, 0.0
    for k in range(n):
        (ca, ha), (cb, hb) = ((c0 + (c1 - c0) * t, h0 + (h1 - h0) * t) for t in (k / n, (k + 1) / n))
        z = z0 + k * stap
        if recht:
            ring(BAK, z, ca, ha, z + recht, ca, ha)
        ring(BAK, z + recht, ca, ha, z + stap, cb, hb)
    px, py = x + sx * c1, y + sy * c1
    zt = p["blok_m"]
    z = z0 + n * stap
    B.ring(BAK, px, py, h1 * f, z, h1 * f, zt, seg, a, a + 2 * math.pi)
    rijen = [[zt, h1 * f]] + p["knop_m"]
    m = 10 if gw.fijn(B) else 5
    B.ring(BAK, px, py, h1 * f, zt, rijen[1][1], rijen[1][0], seg, a, a + 2 * math.pi)
    for (za, ra), (zb, rb) in zip(rijen[1:], rijen[2:]):
        B.ring(STEEN, px, py, ra, za, rb, zb, m)


# ---------------------------------------------------------------- schacht

def _achtkant(B, x, y, s, b):
    o = s["achtkant_m"]
    if B.detail < 1:
        _draai(B, BAK, x, y, o + [b["profiel_m"][0], b["profiel_m"][-1], [b["boog_m"][0], b["profiel_m"][-1][1]]], 8)
        return
    _draai(B, BAK, x, y, o + b["profiel_m"], 8)
    # boven de siersband loopt het achtkant af op de ronde schacht: elk vlak eindigt in een boogje
    z0, a = b["profiel_m"][-1]
    zk, tg = b["boog_m"]
    a1 = a - 0.018 * (zk - z0)
    n = 8 if gw.fijn(B) else 4
    half = math.pi / 8
    r = a1 - 0.004                                     # de cirkel waar de afwatering de ronde schacht raakt
    for k in range(8):
        h = k * math.pi / 4
        hoek = [half * (2 * i / n - 1) for i in range(n + 1)]
        top = [_punt(x, y, h, a1, a1 * math.tan(w), zk - (a1 / math.cos(w) - a1) / tg) for w in hoek]
        B.vlak(BAK, [_punt(x, y, h, a, -a * math.tan(half), z0), _punt(x, y, h, a, a * math.tan(half), z0)] + top[::-1])
        for i in range(n):
            c, d = (_punt(x, y, h + w, r, 0, zk + 0.01) for w in hoek[i:i + 2])
            B.vlak(BAK, [top[i], top[i + 1], d, c])


def _bolpinakel(B, x, y, h, p):
    """Pinakel op een hoek van het achtkant, met een kraag, een ingesnoerde hals en een bol tegen de schacht."""
    breed, vel, diep = p["breed_m"], p["vellingkant_m"], p["diep_m"]
    c, si = math.cos(math.pi / 8), math.sin(math.pi / 8)
    fijn = gw.fijn(B)

    def om(a, uit=0.0):
        """Doorsnede op halve breedte a van het achtkant, van rechts naar links; uit = zoveel groter."""
        R, w = a / c + uit / c, breed + uit
        langs = [(w, diep), (w, vel), (w - vel, 0)] if fijn else [(w, diep), (w, 0)]
        half = [(R - e * c - l * si, l * c - e * si) for l, e in langs]      # (naar buiten, opzij)
        return [(r, -t) for r, t in half] + [(R, 0)] + [(r, t) for r, t in half[::-1]]

    def ring(za, qa, zb, qb):
        for (a, b), (e, f) in zip(zip(qa, qa[1:]), zip(qb, qb[1:])):
            B.vlak(BAK, [_punt(x, y, h, *a, za), _punt(x, y, h, *b, za), _punt(x, y, h, *f, zb), _punt(x, y, h, *e, zb)])

    z0, z1, z2, z3, z4 = p["hoogten_m"]                # voet, kraag van en tot, bovenkant van het blok, hals
    (za, a0), (zb, a1), kr = *p["half_m"], p["kraag_m"]
    a = lambda z: a0 + (a1 - a0) * (z - za) / (zb - za)
    ring(z0, om(a(z0)), z1, om(a(z1)))
    m = (z2 - z1) * 0.3 if fijn else 0.0               # de kraag is boven en onder afgerond
    rij = [(z1, 0.0), (z1, kr * 0.6 if m else kr), (z1 + m, kr), (z2 - m, kr), (z2, kr * 0.6 if m else kr), (z2, 0.0)]
    for (zc, u), (zd, w) in zip(rij, rij[1:]):
        if (zc, u) != (zd, w):
            ring(zc, om(a(zc), u), zd, om(a(zd), w))
    ring(z2, om(a(z2)), z3, om(a(z3)))
    rb, zbol, straal = p["bol_m"]
    voet = om(a(z3))
    n = len(voet)
    kop = [(rb + 0.045 * math.cos(q), 0.045 * math.sin(q)) for q in (math.pi * (2 * i / (n - 1) - 1) * 0.6 for i in range(n))]
    mid = [((u[0] + 3 * v[0]) / 4, (u[1] + 3 * v[1]) / 4) for u, v in zip(voet, kop)]
    zm = z3 + (z4 - z3) * 0.35
    ring(z3, voet, zm, mid)
    ring(zm, mid, z4, kop)
    bx, by, _ = _punt(x, y, h, rb, 0, 0)
    lagen, seg = (8, 14) if fijn else (4, 6)
    for i in range(lagen):
        u, w = (-math.pi / 2 + math.pi * j / lagen for j in (i, i + 1))
        B.ring(BAK, bx, by, max(straal * math.cos(u), 1e-4), zbol + straal * math.sin(u),
               straal * math.cos(w) if i < lagen - 1 else 0.0, zbol + straal * math.sin(w), seg)


def _puntsteen(B, x, y, h, r, t, z, b, uit, mat=BAK):
    """Steen met een piramidevormige kop, hart op (r, t) in de richting h."""
    q = [_punt(x, y, h, r, t + u * b[0] / 2, z + w * b[1] / 2) for u, w in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    top = _punt(x, y, h, r + uit, t, z)
    for i in range(4):
        B.vlak(mat, [q[i], q[(i + 1) % 4], top])


def _spanbanden(B, x, y, s, p):
    """IJzeren banden om de sokkel, het achtkant en de ronde schacht, elk met een slot aan de perronkant."""
    hoog, dik = p["band_m"]
    a, o = p["slot_m"]                                 # halve breedte en uitsteek
    rand = p["rand_m"][-1][0]
    for z in p["banden_m"]:
        if z < s["sokkel"]["romp_m"][-1][0]:
            rijen, seg = s["sokkel"]["romp_m"], 4
        elif z < rand:
            rijen, seg = s["schacht"]["achtkant_m"], 8
        else:
            rijen, seg = s["schacht"]["rond_m"][:2] if z < s["schacht"]["rond_m"][1][0] else s["schacht"]["rond_m"][1:], 40 if gw.fijn(B) else 20
        z0, z1 = z - hoog / 2, z + hoog / 2
        r0, r1 = _op(rijen, z0), _op(rijen, z1)
        _draai(B, BAND, x, y, [[z0, r0 - 0.01], [z0, r0 + dik], [z1, r1 + dik], [z1, r1 - 0.01]], seg)
        if gw.fijn(B):
            st = Stelsel((x, y + r0 + dik, 0), (0, 1, 0))
            for e in (-1, 1):                          # twee omgezette lippen met een bout ertussen
                B.sdoos(st, BAND, e * (a - 0.016), e * a, z0 - 0.01, z1 + 0.01, -0.03, o)
            B.sdoos(st, BAND, -a - 0.03, a + 0.03, z - 0.012, z + 0.012, o / 2 - 0.012, o / 2 + 0.012)


# ---------------------------------------------------------------- kroon

def _rond(B, x, y, s, k, roet_vanaf=None):
    seg = 40 if gw.fijn(B) else (20 if B.detail >= 1 else 12)
    p = k["profiel_m"]
    mat = k.get("mat", BAK)
    schacht, kop = s["rond_m"], p if B.detail >= 1 else [p[2], p[-1]]
    if roet_vanaf:
        grens = [roet_vanaf, _op(schacht[-2:], roet_vanaf)]
        _draai(B, BAK, x, y, schacht[:-1] + [grens], seg)
        _draai(B, mat, x, y, [grens, schacht[-1]] + kop, seg)
    else:
        _draai(B, mat, x, y, schacht + kop, seg)
    z, r, d = p[-1][0], p[-1][1], k["kanaal_m"]
    B.ring(mat, x, y, r, z, d, z, seg)
    B.ring(ROET, x, y, d, z, d, z - 1.2, seg)
    B.schijf(ROET, x, y, d, z - 1.2, seg)


def _console(B, x, y, h, k):
    """Smalle gekrulde console van de kroon, met een druppel onder de lijst."""
    b = k["console_breed_m"] / 2
    mat = k.get("mat", BAK)
    p = k["console_m"] if gw.fijn(B) else k["console_m"][::2] + k["console_m"][-1:]
    ri = k["profiel_m"][-1][1] + 0.05
    for (z0, r0), (z1, r1) in zip(p, p[1:]):
        B.vlak(mat, [_punt(x, y, h, r0, -b, z0), _punt(x, y, h, r0, b, z0), _punt(x, y, h, r1, b, z1), _punt(x, y, h, r1, -b, z1)])
        if z1 - z0 < 1e-6:
            continue
        B.vlak(mat, [_punt(x, y, h, r0, b, z0), _punt(x, y, h, ri, b, z0), _punt(x, y, h, ri, b, z1), _punt(x, y, h, r1, b, z1)])
        B.vlak(mat, [_punt(x, y, h, ri, -b, z0), _punt(x, y, h, r0, -b, z0), _punt(x, y, h, r1, -b, z1), _punt(x, y, h, ri, -b, z1)])
    d = k["druppel_m"]                                 # [hoogte, straal, halve breedte] van boven naar beneden
    if not gw.fijn(B):
        d = [d[0], d[-1]]
    for (z0, r0, b0), (z1, r1, b1) in zip(d[1:], d):
        B.vlak(mat, [_punt(x, y, h, r0, -b0, z0), _punt(x, y, h, r0, b0, z0), _punt(x, y, h, r1, b1, z1), _punt(x, y, h, r1, -b1, z1)][0 if b0 else 1:])
        for e in (1, -1):
            q = [_punt(x, y, h, r0, e * b0, z0), _punt(x, y, h, ri, e * b0, z0), _punt(x, y, h, ri, e * b1, z1), _punt(x, y, h, r1, e * b1, z1)]
            B.vlak(mat, q[::e])


# ---------------------------------------------------------------- bliksemafleider

def _bliksemafleider(B, x, y, b):
    """Stang aan de perronkant, met moffen en beugels aan het metselwerk."""
    fijn = gw.fijn(B)
    r = b["dik_m"] / 2
    lijn = b["lijn_m"]
    h = math.pi / 2
    n = 6 if fijn else 3

    def plek(z):
        for (z0, a0), (z1, a1) in zip(lijn, lijn[1:]):
            if z1 <= z <= z0:
                return a0 + (a1 - a0) * (z - z0) / (z1 - z0)
        return lijn[-1][1]

    for (z0, a0), (z1, a1) in zip(lijn, lijn[1:]):
        B.staaf(IJZER, _punt(x, y, h, a1, 0, z1), _punt(x, y, h, a0, 0, z0), r, n)
    if not fijn:
        return
    B.schijf(IJZER, *_punt(x, y, h, lijn[0][1], 0, 0)[:2], r, lijn[0][0], 6)
    z, stap = b["mof_m"]
    while z > lijn[-1][0]:
        B.staaf(IJZER, _punt(x, y, h, plek(z + 0.02), 0, z + 0.02), _punt(x, y, h, plek(z - 0.02), 0, z - 0.02), r * 1.35, 6)
        z -= stap
    for z, a in b["beugels_m"]:                        # hoogte, straal van het metselwerk daar
        q = plek(z) + 0.05
        for t in (-1, 1):
            B.vlak(IJZER, [_punt(x, y, h, a - 0.05, t * 0.018, z - 0.02), _punt(x, y, h, q, t * 0.018, z - 0.02),
                           _punt(x, y, h, q, t * 0.018, z + 0.02), _punt(x, y, h, a - 0.05, t * 0.018, z + 0.02)][::-t])
            B.vlak(IJZER, [_punt(x, y, h, a - 0.05, -0.018, z + t * 0.02), _punt(x, y, h, q, -0.018, z + t * 0.02),
                           _punt(x, y, h, q, 0.018, z + t * 0.02), _punt(x, y, h, a - 0.05, 0.018, z + t * 0.02)][::-t])
        B.vlak(IJZER, [_punt(x, y, h, q, -0.018, z - 0.02), _punt(x, y, h, q, 0.018, z - 0.02),
                       _punt(x, y, h, q, 0.018, z + 0.02), _punt(x, y, h, q, -0.018, z + 0.02)])
