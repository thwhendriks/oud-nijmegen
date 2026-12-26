"""E2. Plantsoenen, hekken en bomen rond het Stationsplein."""
import math
import random
from functools import lru_cache, wraps

import bpy
from mathutils import Vector

from ..materialen import _basis, _ruis, effen
from .plein import _eiland, _lijn


def _groen(naam, donker, licht, grof, fijn, relief):
    """Gras, blad of aarde: vlekken in twee groentinten, met reliëf zodat de facetten van de vorm wegvallen."""
    m, k, b = _basis(naam)
    plek = k.n("ShaderNodeNewGeometry").outputs["Position"]
    f = k.math("ADD", k.math("MULTIPLY", k.ramp(_ruis(k, plek, grof, 3.0), 0.3, 0.7), 0.45),
               k.math("MULTIPLY", k.ramp(_ruis(k, plek, fijn, 4.0, 0.65), 0.35, 0.7), 0.55))
    k.nt.links.new(k.mix(f, donker, licht), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    b.inputs["Specular IOR Level"].default_value = 0.15
    bult = k.n("ShaderNodeBump", ins={"Strength": 1.0, "Distance": relief, "Height": _ruis(k, plek, fijn, 4.0, 0.65)})
    k.nt.links.new(bult.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = licht


def _materialen():
    """Kleuren zijn keuzes: alle bronnen zijn zwart-wit. Op het gras komen in de renderscène losse sprieten (gras.py)."""
    if "loof" in bpy.data.materials:
        return
    _groen("gras", (0.017, 0.031, 0.009, 1), (0.056, 0.078, 0.025, 1), 0.33, 42.0, 0.008)
    _groen("loof", (0.007, 0.013, 0.005, 1), (0.046, 0.066, 0.022, 1), 0.9, 4.5, 0.35)
    _groen("heester", (0.006, 0.011, 0.005, 1), (0.034, 0.052, 0.020, 1), 1.2, 6.0, 0.22)
    _groen("naaldgroen", (0.005, 0.010, 0.006, 1), (0.020, 0.036, 0.018, 1), 1.5, 8.0, 0.12)
    _groen("grind", (0.185, 0.164, 0.130, 1), (0.355, 0.316, 0.250, 1), 0.7, 62.0, 0.010)
    bpy.data.materials["grind"].diffuse_color = (0.27, 0.24, 0.19, 1)
    _groen("perkaarde", (0.020, 0.014, 0.010, 1), (0.062, 0.046, 0.033, 1), 1.1, 26.0, 0.03)
    effen("vijverwater", (0.008, 0.011, 0.010, 1), 0.08)


# ------------------------------------------------------------- beplanting

PROFIEL = {
    "bol": lambda t: (4 * t * (1 - t)) ** 0.5 if t > 0.02 else 0.3,
    "zuil": lambda t: min(1.0, (t / 0.10) ** 0.5) * (1.0 - max(0.0, (t - 0.45) / 0.55) ** 2.2) ** 0.75,
    "kegel": lambda t: min(1.0, (t / 0.07) ** 0.5) * (1.0 - t) ** 0.8,
    "struik": lambda t: (1.0 - t ** 2.4) ** 0.6,
}


@lru_cache(maxsize=None)
def _klont(soort, seg, lagen, ruis, zaad):
    """Eén vorm met straal 1 en hoogte 1. Elke plant is een kopie met eigen maat en draaiing."""
    r = random.Random(f"{soort}{zaad}")
    ringen = []
    for i in range(lagen + 1):
        # Bij een bol liggen de lagen boven en onder dichter op elkaar: dat geeft een ronde top.
        t = (1 - math.cos(math.pi * i / lagen)) / 2 if soort == "bol" else i / lagen
        s = PROFIEL[soort](t)
        rij = []
        for k in range(seg):
            a = 2 * math.pi * (k + 0.5 * (i % 2)) / seg
            f = s * (1 + ruis * r.uniform(-1, 1))
            rij.append((f * math.cos(a), f * math.sin(a), min(1.0, max(0.0, t + 0.35 * ruis * r.uniform(-1, 1) / lagen * (0 < i < lagen)))))
        ringen.append(rij)
    vlakken = []
    for i in range(lagen):
        a, b = ringen[i], ringen[i + 1]
        for k in range(seg):
            j = (k + 1) % seg
            if i % 2:
                vlakken += [(a[k], a[j], b[j]), (a[k], b[j], b[k])]
            else:
                vlakken += [(a[k], a[j], b[k]), (a[j], b[j], b[k])]
    return [v for v in vlakken if (Vector(v[1]) - Vector(v[0])).cross(Vector(v[2]) - Vector(v[0])).length > 1e-7]


def _plaats(B, materiaal, vorm, x, y, z, straal, hoogte, draai):
    c, s = math.cos(draai), math.sin(draai)
    for vlak in vorm:
        B.vlak(materiaal, [(x + straal * (p * c - q * s), y + straal * (p * s + q * c), z + hoogte * w) for p, q, w in vlak])


def _draai(x, y):
    """Vaste, per plek verschillende draaiing: een nieuwe bouw geeft hetzelfde model."""
    return (x * 12.9898 + y * 78.233) % (2 * math.pi)


def _meld(B, soort, x, y, h, r, z):
    """Meldt een plant aan voor de renderscène: daar komt op deze plek een model (bomen.py)."""
    B.plantplekken = getattr(B, "plantplekken", [])
    B.plantplekken.append((soort, x, y, z, h, r))


def _licht(tekenen):
    """Tekent de lichte beplanting in een eigen bouwdeel, zodat de renderscène die kan verbergen.
    In het webmodel hoort ze bij de stoffering, zodat ze geen eigen textuur kost."""
    @wraps(tekenen)
    def in_eigen_deel(B, *maten, **opties):
        terug = B.v
        if not getattr(B, "web", False):
            B.kies("beplanting")
        tekenen(B, *maten, **opties)
        B.v = terug
    return in_eigen_deel


def _aangemeld(tekenen):
    """Eén plant: aanmelden voor de renderscène en licht tekenen op dezelfde plek."""
    @wraps(tekenen)
    def plantplek(B, soort, x, y, h, r, z=0.0):
        _meld(B, soort, x, y, h, r, z)
        _licht(tekenen)(B, soort, x, y, h, r, z)
    return plantplek


def _klomp(B, soort, x, y, hoogte, straal, z):
    w = _draai(x, y)
    seg, lagen = (9, 4) if straal > 0.75 else (6, 2)
    _plaats(B, "loof" if soort == "pluim" else "heester", _klont("struik", seg, lagen, 0.16, int(w * 10) % 4), x, y, z, straal, hoogte, w)


_heester = _aangemeld(_klomp)


@_aangemeld
def _kegel(B, soort, x, y, hoogte, straal, z):
    w = _draai(x, y)
    _plaats(B, "naaldgroen", _klont("kegel", 8, 5, 0.10, int(w * 10) % 3), x, y, z, straal, hoogte, w)


@_aangemeld
def _populier(B, soort, x, y, hoogte, straal, z):
    w = _draai(x, y)
    B.paal("stam", x, y, z, z + 0.9, 0.17, 6)
    _plaats(B, "loof", _klont("zuil", 10, 9, 0.13, int(w * 10) % 3), x, y, z + 0.4, straal, hoogte - 0.4, w)


@_aangemeld
def boom(B, soort, x, y, h, r, z):
    """Loofboom. Een jonge straatboom heeft één kroon, een grote boom een kroon uit vier delen."""
    w = _draai(x, y)
    onder = h * (0.32 if r < 2.2 else 0.24)
    B.paal("stam", x, y, z, z + onder + 0.18 * h, 0.028 * h + 0.02, 6, r1=0.014 * h)
    zaad = int(w * 10) % 4
    if r < 2.2:
        _plaats(B, "loof", _klont("bol", 10, 6, 0.13, zaad), x, y, z + onder, r, h - onder, w)
        return
    _plaats(B, "loof", _klont("bol", 11, 7, 0.13, zaad), x, y, z + onder + 0.12 * h, 0.80 * r, 0.88 * h - onder, w)
    for i in range(3):
        a = w + 2 * math.pi * i / 3
        d, zo = 0.46 * r, z + onder + (0.0, 0.07, 0.03)[i] * h
        _plaats(B, "loof", _klont("bol", 9, 5, 0.15, (zaad + i) % 4), x + d * math.cos(a), y + d * math.sin(a), zo, 0.62 * r, 0.52 * h, a)


# ----------------------------------------------------------- vlakke delen

def _omtrek(hoeken):
    """Gesloten lijn met afgeronde hoeken, tegen de klok in. Bogen mogen elkaar niet overlappen."""
    a, b = hoeken[-1], hoeken[0]
    naad = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0)
    return _lijn([naad, *hoeken, naad])[:-1]


def _plak(B, materiaal, lijn, z0, z1):
    """Vlak op hoogte z1 met een opstaande rand tot z0."""
    B.vlak(materiaal, [(p[0], p[1], z1) for p in lijn])
    for p, q in zip(lijn, [*lijn[1:], lijn[0]]):
        B.vlak(materiaal, [(p[0], p[1], z0), (q[0], q[1], z0), (q[0], q[1], z1), (p[0], p[1], z1)])


def _langs(lijn, steek):
    """Punten op vaste afstand langs een open lijn, het laatste op het eind."""
    pts = [Vector(p) for p in lijn]
    lengte = sum((b - a).length for a, b in zip(pts, pts[1:]))
    n = max(1, round(lengte / steek))
    uit, i, voor = [], 0, 0.0
    for k in range(n + 1):
        s = lengte * k / n
        while i < len(pts) - 2 and s > voor + (pts[i + 1] - pts[i]).length:
            voor += (pts[i + 1] - pts[i]).length
            i += 1
        d = pts[i + 1] - pts[i]
        uit.append(pts[i] + d * min(1.0, (s - voor) / d.length))
    return uit


def _ovaal(x, y, a, b, graden, n=20):
    c, s = math.cos(math.radians(graden)), math.sin(math.radians(graden))
    return [(x + a * math.cos(t) * c - b * math.sin(t) * s, y + a * math.cos(t) * s + b * math.sin(t) * c)
            for t in (2 * math.pi * k / n for k in range(n))]


def _bloemperk(B, x, y, a, b, graden, z, steek=0.85):
    """Aarde met planten in rijen, zoals op GN5834."""
    _plak(B, "perkaarde", _ovaal(x, y, a, b, graden), z, z + 0.05)
    c, s = math.cos(math.radians(graden)), math.sin(math.radians(graden))
    for i in range(-int(a / steek), int(a / steek) + 1):
        for j in range(-int(b / steek), int(b / steek) + 1):
            u, v = i * steek, (j + 0.5 * (i % 2)) * steek
            if (u / (a - 0.3)) ** 2 + (v / (b - 0.3)) ** 2 < 1:
                _perkplant(B, "perkplant", x + u * c - v * s, y + u * s + v * c, 0.36, 0.24, z + 0.05)


@_aangemeld
def _perkplant(B, soort, x, y, hoogte, straal, z):
    _plaats(B, "heester", _klont("struik", 5, 1, 0.0, 0), x, y, z, straal, hoogte, _draai(x, y))


def _perkvulling(B, p, s0, s1, u0, u1, z, maat):
    """Vult een perk in de renderscène met losse planten in versprongen rijen; maat is hoogte, straal en steek."""
    hoogte, straal, steek = maat
    ns, nu = max(1, round((s1 - s0) / steek)), max(1, round((u1 - u0) / steek))
    for i in range(ns):
        for j in range(nu):
            x, y, _ = p(s0 + (i + 0.5) * (s1 - s0) / ns, u0 + (j + 0.32 + 0.36 * (i % 2)) * (u1 - u0) / nu)
            w = _draai(x, y) / (2 * math.pi)
            v, k = 7 * w % 1, 13 * w % 1
            if k > 0.08:                                  # hier en daar ontbreekt een plant
                _meld(B, "perkplant", x + 0.3 * steek * (w - 0.5), y + 0.3 * steek * (v - 0.5), hoogte * (0.75 + 0.4 * v), straal * (0.8 + 0.35 * k), z)


# ---------------------------------------------------------------- hekken

def _spijlenhek(B, lijn, z, hoogte, spijl):
    """IJzeren hek met twee liggers, palen met een bol en boogjes tussen de spijlen (GN5835)."""
    for p, q in zip(lijn, lijn[1:]):
        p, q = Vector(p), Vector(q)
        d = (q - p).normalized()
        for zr in (0.12, hoogte - 0.12):
            B.staaf("roet", (*p, z + zr), (*q, z + zr), 0.016)
        for m in _langs([p, q], 2.4):
            B.paal("roet", m.x, m.y, z, z + hoogte + 0.12, 0.028, 5)
            B.schijf("roet", m.x, m.y, 0.045, z + hoogte + 0.12, 5)
        if B.detail < 2:
            continue
        spijlen = _langs([p, q], spijl)
        for m in spijlen:
            B.paal("roet", m.x, m.y, z + 0.06, z + hoogte - 0.05, 0.010, 3)
        r = (spijlen[1] - spijlen[0]).length / 2
        for a in spijlen[:-1:2]:
            boog = [[(*(a + d * (r - (r + b) * math.cos(t))), z + hoogte - 0.05 + (r + b) * math.sin(t))
                     for t in (0, math.pi / 3, 2 * math.pi / 3, math.pi)] for b in (-0.008, 0.012)]
            for k in range(3):
                B.vlak("roet", [boog[0][k], boog[1][k], boog[1][k + 1], boog[0][k + 1]])


def _rozen(B, lijn, z, steek, hoogte):
    """Klimrozen aan staken, met draden in driehoeken ertussen (GN5834, GN5835)."""
    voeten = _langs(lijn, steek)
    B.slingers = getattr(B, "slingers", [])
    for p in voeten:
        _heester(B, "roos", p.x, p.y, 0.55, 0.30, z)
    for p, q in zip(voeten, voeten[1:]):
        m = (p + q) / 2
        B.paal("roet", m.x, m.y, z, z + hoogte, 0.014, 3)
        for v in (p, q):
            B.slingers.append(((*v, z + 0.30), (*m, z + hoogte)))
            _slinger(B, *B.slingers[-1])


@_licht
def _slinger(B, voet, top):
    B.staaf("heester", voet, top, 0.045, 3)


def _poort(B, links, rechts, z, hoogte):
    """Toegangsboog. De letters ORANJE HOTEL zijn weggelaten."""
    a, b = Vector(links), Vector(rechts)
    for p in (a, b):
        B.paal("roet", p.x, p.y, z, z + hoogte + 0.25, 0.05, 6)
        B.paal("roet", p.x, p.y, z, z + 0.9, 0.08, 6)
    n = 12
    bogen = [[(*a.lerp(b, k / n), z + hoogte - lager + stijging * math.sin(math.pi * k / n)) for k in range(n + 1)] for lager, stijging in ((0.0, 0.95), (0.55, 0.95))]
    for boog in bogen:
        for u, v in zip(boog, boog[1:]):
            B.staaf("roet", u, v, 0.02)
    for u, v in zip(*bogen):
        B.staaf("roet", u, v, 0.010, 3)


def _laag_hekje(B, lijn, z, hoogte):
    for p in _langs(lijn, 0.95):
        B.paal("paal_wit", p.x, p.y, z, z + hoogte, 0.035, 5)
    for p, q in zip(lijn, lijn[1:]):
        B.staaf("paal_wit", (*p, z + hoogte - 0.06), (*q, z + hoogte - 0.06), 0.02)


# ------------------------------------------------------- de drie plantsoenen

def _beplant(B, d, z):
    for x, y, h, r, soort in d.get("bomen_m", []):
        boom(B, soort, x, y, h, r, z)
    for x, y, h in d.get("populieren_m", []):
        _populier(B, "populier", x, y, h, 0.115 * h + 0.2, z)
    for x, y, h, r in d.get("kegels_m", []):
        _kegel(B, "kegel", x, y, h, r, z)
    for x, y, r, h, soort in d.get("heesters_m", []):
        _heester(B, soort, x, y, h, r, z)


def _zuid(B, d, band, stoep, gras):
    _eiland(B, d["band_m"], band, stoep)
    for g in d["gazons_m"]:
        _plak(B, "gras", _omtrek(g), stoep, gras)
    pad = d["pad_m"]
    if sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(pad, pad[1:] + pad[:1])) < 0:
        pad = pad[::-1]                 # tegen de klok in, zodat het vlak naar boven kijkt (de browser tekent alleen de voorkant)
    B.vlak("grind", [(x, y, stoep + 0.012) for x, y in pad])
    B.vlak("vijverwater", [(*p, gras + 0.01) for p in _omtrek(d["vijver_m"])])
    x, y, r, h = d["pluim_m"]
    _heester(B, "pluim", x, y, h, r, gras)
    _beplant(B, d, gras)
    _laag_hekje(B, d["hekje_m"], stoep, d["hekje_hoogte_m"])


def _midden(B, d, band, stoep, gras):
    as_ = Vector((math.cos(math.radians(d["as_graden"])), math.sin(math.radians(d["as_graden"]))))
    dwars = Vector((-as_.y, as_.x))
    hart = Vector(d["hart_m"])

    def p(s, u, r=0.0):
        q = hart + as_ * s + dwars * u
        return (q.x, q.y, r)

    def strook(s0, s1, u0, u1, r0=0.0, r1=0.0):
        """Rechthoek langs de as, met stralen r0 aan het begin en r1 aan het eind."""
        return _omtrek([p(s0, u0, r0), p(s1, u0, r1), p(s1, u1, r1), p(s0, u1, r0)])

    b, k = d["halve_breedte_band_m"], d["kop_band_m"]
    eind = d["vakken_s_m"][-1][1]
    _eiland(B, [p(-k, -b, k), p(eind, -b), p(eind, b), p(-k, b, k)], band, stoep)
    g = d["halve_breedte_gras_m"]
    for i, (s0, s1) in enumerate(d["vakken_s_m"]):
        _plak(B, "gras", strook(s0 - (0 if i else g), s1, -g, g, 0.0 if i else g - 0.02), stoep, gras)
    u0, u1 = d["stroken_u_m"]
    for kant in (-1, 1):
        a, c = sorted((kant * u0, kant * u1))
        for s0, s1 in d["stroken_s_m"]:
            _plak(B, "gras", strook(s0, s1, a, c, 0.6, 0.6), stoep, gras)
        a, c = sorted((kant * (g - 0.35), kant * (g - 0.35 - d["perk_breedte_m"])))
        for s0, s1 in d["perken_s_m"]:
            _plak(B, "perkaarde", strook(s0, s1, a, c), gras, gras + 0.04)
            for s in range(math.ceil(s0), math.ceil(s1)):
                _licht(_klomp)(B, "perkplant", *p(s + 0.2, (a + c) / 2)[:2], d["perkplant_m"][0], 0.55, gras)
            _perkvulling(B, p, s0, s1, a, c, gras + 0.03, d["perkplant_m"])
        for s in d["kegel_s_m"]:
            _kegel(B, "kegel", *p(s, kant * (g - 0.9))[:2], *d["kegel_maat_m"], gras)
        for s in d["bomen_links_s_m" if kant < 0 else "bomen_rechts_s_m"]:
            boom(B, d["boom_soort"], *p(s, kant * (u0 + u1) / 2)[:2], d["boom_hoogte_m"], d["boom_straal_m"], gras)

    s, r = d["bloemperk_m"]
    _bloemperk(B, *p(s, 0)[:2], r, r, 0.0, gras)
    s0, s1 = d["eindperk_s_m"]
    _plak(B, "perkaarde", strook(s0, s1, -2.5, 2.5), gras, gras + 0.04)
    for u in (-1.8, -0.6, 0.6, 1.8):
        _licht(_klomp)(B, "perkplant", *p((s0 + s1) / 2, u)[:2], d["randplant_m"][0], 0.7, gras)
    _perkvulling(B, p, s0, s1, -2.5, 2.5, gras + 0.03, d["randplant_m"])

    # Tweede vak: vaas op een voet in een rond perk, met een perk langs de vier randen.
    s, r = d["rond_perk_m"]
    x, y, _ = p(s, 0)
    _plak(B, "perkaarde", _ovaal(x, y, r, r, 0), gras, gras + 0.05)
    for i in range(8):
        a = 2 * math.pi * i / 8
        _heester(B, "perkplant", x + 0.72 * r * math.cos(a), y + 0.72 * r * math.sin(a), 0.6, 0.6, gras)
    B.paal("natuursteen", x, y, gras, gras + 0.9, 0.34, 8, r1=0.26)
    B.paal("natuursteen", x, y, gras + 0.9, gras + 1.5, 0.22, 8, r1=0.62)
    _heester(B, "perkplant", x, y, 0.5, 0.6, gras + 1.48)
    s0, s1 = d["vakken_s_m"][1]
    for rand in ((s0 + 0.5, s0 + 1.8, 2.0 - g, g - 2.0), (s1 - 1.8, s1 - 0.5, 2.0 - g, g - 2.0),
                 (s0 + 2.4, s1 - 2.4, 0.4 - g, 1.7 - g), (s0 + 2.4, s1 - 2.4, g - 1.7, g - 0.4)):
        _plak(B, "perkaarde", strook(*rand), gras, gras + 0.04)
        _perkvulling(B, p, *rand, gras + 0.03, d["perkplant_m"])


def _oranje_hotel(B, d, stoep, gras):
    z = stoep + 0.02
    _plak(B, "grind", d["perceel_m"], 0.0, z)
    for g in d["gazons_m"]:
        _plak(B, "gras", _omtrek(g), z, gras + 0.02)
    z = gras + 0.02
    x, y, a, b, graden = d["bloemperk_m"]
    _bloemperk(B, x, y, a, b, graden, z)
    for x, y, a, b, graden in d["kleine_perken_m"]:
        _plak(B, "perkaarde", _ovaal(x, y, a, b, graden, 12), z, z + 0.04)
        c, s = math.cos(math.radians(graden)), math.sin(math.radians(graden))
        for u in (-0.6 * a, 0.0, 0.6 * a):
            _heester(B, "perkplant", x + u * c, y + u * s, 0.35, 0.5, z)
    for lijn in (d["rozen_buiten_m"], d["rozen_binnen_m"]):
        _rozen(B, lijn, z, d["rozen_steek_m"], d["rozen_hoogte_m"])
    x, y = d["kuip_m"]
    B.paal("paal_wit", x, y, z, z + 0.7, 0.36, 8, r1=0.45)
    _heester(B, "heester", x, y, 1.0, 0.75, z + 0.65)
    for lijn in d["hekken_m"]:
        _spijlenhek(B, lijn, stoep, d["hek_hoogte_m"], d["hek_spijl_m"])
    _poort(B, *d["poort_m"], stoep, d["poort_hoogte_m"])
    _beplant(B, d, z)


def bouw_plantsoenen(B, o, talud):
    _materialen()
    d = o["plantsoenen"]
    band, stoep = o["stoepen"]["bandbreedte_m"], o["plein_voorplein"]["hoogte_m"]
    gras = stoep + d["gras_boven_stoep_m"]
    _zuid(B, d["zuid"], band, stoep, gras)
    _midden(B, d["midden"], band, stoep, gras)
    _oranje_hotel(B, d["oranje_hotel"], stoep, gras)
    for x, y, h, r, soort in o.get("bomen", []):
        z = talud.hoogte((x, y)) or 0.0          # op het talud van de bosstrook staat de voet lager; h is de hoogte van de top boven het plein
        boom(B, soort, x, y, h - z, r, z)
        dx, dy, hp = o["boomsoorten"][soort].get("steunpaal_m", (0, 0, 0))
        if hp:
            B.staaf("steunpaal", (x + dx, y + dy, stoep), (x + 0.7 * dx, y + 0.7 * dy, stoep + hp), 0.045)
    web = getattr(B, "web", False)
    for soort, x, y, h, r in talud.bomen(web):
        z = talud.hoogte((x, y))
        if web:                                  # een kroon uit een stuk
            B.paal("stam", x, y, z, h - r, 0.2, 5)
            _plaats(B, "loof", _klont("bol", 10, 6, 0.13, int(_draai(x, y) * 10) % 4), x, y, h - 1.7 * r, r, 1.7 * r, _draai(x, y))
        else:
            boom(B, soort, x, y, h - z, r, z)
    for soort, x, y, h, r, z in talud.struiken(getattr(B, "web", False)):
        _heester(B, soort, x, y, h, r, z)
