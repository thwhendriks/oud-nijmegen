"""E1.3. Bestrating: steensoort, verband en rijrichting per vak, met maten uit [omgeving.bestrating].

De keien liggen in rijen dwars op de rijrichting. Tussen de rails volgen de rijen de bocht en langs elke rail ligt
een kantrij in de lengte. Daarom wordt elk vlak met keien of tegels gesneden langs de vakken. Elk stuk krijgt een
UV-laag "Steen" in meters: u loopt langs de rij, v van rij naar rij. De materialen (materialen.steenwerk) lezen die laag.
"""
import math

import bpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt

from ..materialen import effen, steenwerk
from .plein import bandsleutel
from .tram import GROEF, RAILKOP, SPOORWIJDTE

SOORT = ("kassei", "trottoir")      # materialen in de bouwcode die hier worden gesneden
BAND = ("trottoirband", "bandvoet")
LAAG = "Steen"


def _hartlijn(sp):
    """Hartlijn van een spoor: rechte stukken en bogen, met een koorde die hoogstens 1 cm afwijkt."""
    x, y = sp["begin_m"]
    h, lijn = math.radians(sp["richting_graden"]), [Vector((x, y))]
    for soort, maat, *graden in sp["stukken"]:
        if soort == "recht":
            lijn.append(lijn[-1] + maat * Vector((math.cos(h), math.sin(h))))
            continue
        draai = math.radians(graden[0])
        n = max(1, math.ceil(abs(draai) / (2 * math.acos(1 - 0.01 / maat))))
        d = draai / n
        for _ in range(n):
            lijn.append(lijn[-1] + 2 * maat * math.sin(abs(d) / 2) * Vector((math.cos(h + d / 2), math.sin(h + d / 2))))
            h += d
    return lijn


def _naast(lijn, t):
    """De lijn, t meter naar links verschoven, met de knikken op de deellijn."""
    r = [(b - a).normalized() for a, b in zip(lijn, lijn[1:])]
    uit = []
    for i, p in enumerate(lijn):
        a, b = r[max(i - 1, 0)], r[min(i, len(r) - 1)]
        n = Vector((-(a + b).y, (a + b).x)).normalized()
        uit.append(p + n * t / max(0.2, n.dot(Vector((-a.y, a.x)))))
    return uit


def _binnen(p, omtrek):
    """Ligt p in de veelhoek?"""
    uit = False
    for a, b in zip(omtrek, omtrek[-1:] + omtrek[:-1]):
        if (a.y > p.y) != (b.y > p.y) and p.x < (b.x - a.x) * (p.y - a.y) / (b.y - a.y) + a.x:
            uit = not uit
    return uit


class Vak:
    """Een stuk bestrating met één rijrichting: een vaste hoek, of haaks op dan wel langs een lijn zoals een spoor."""

    def __init__(self, omtrek, hoek=None, lijn=None, langs=False, soorten=SOORT, raster=0.0):
        self.omtrek, self.lijn, self.langs, self.soorten = omtrek, lijn, langs, soorten
        self.hoek = math.radians(hoek or 0.0)
        xs, ys = [p.x for p in omtrek], [p.y for p in omtrek]
        self.kader = (min(xs), max(xs), min(ys), max(ys)) if omtrek else None
        # In een breed vak dat meebuigt is een raster van punten nodig, anders loopt de maat scheef over grote driehoeken.
        self.raster = [q for i in range(int((max(xs) - min(xs)) / raster)) for k in range(int((max(ys) - min(ys)) / raster))
                       if _binnen(q := Vector((min(xs) + (i + 0.5) * raster, min(ys) + (k + 0.5) * raster)), omtrek)] if raster else []
        if lijn:
            self.weg = [0.0]
            for a, b in zip(lijn, lijn[1:]):
                self.weg.append(self.weg[-1] + (b - a).length)

    def raakt(self, x0, x1, y0, y1):
        a, b, c, d = self.kader
        return a < x1 and b > x0 and c < y1 and d > y0

    def uv(self, p):
        if not self.lijn:
            c, s = math.cos(self.hoek), math.sin(self.hoek)
            return p.x * c + p.y * s, p.y * c - p.x * s
        beste = None
        for a, b, s in zip(self.lijn, self.lijn[1:], self.weg):
            r = b - a
            t = min(1.0, max(0.0, (p - a).dot(r) / r.length_squared))
            q = a + r * t
            d = (p - q).length_squared
            if beste is None or d < beste[0]:
                beste = (d, s + r.length * t, r.normalized().cross(p - q))
        return (beste[1], beste[2]) if self.langs else (beste[2], beste[1])


def _vakken(o):
    """Alle vakken; het eerste vak waar een punt in ligt, telt."""
    d = o["bestrating"]
    kant = d["kantrij_m"]
    sporen = [(sp.get("naam"), _hartlijn(sp), sp.get("spoorwijdte_m", SPOORWIJDTE) / 2) for sp in o.get("sporen", []) if "stukken" in sp]
    uit = []
    strook = lambda lijn, a, b: _naast(lijn, a) + _naast(lijn, b)[::-1]
    for _, lijn, half in sporen:
        binnen, buiten = half - GROEF, half + RAILKOP
        uit.append(Vak(strook(lijn, -binnen + kant, binnen - kant), lijn=lijn, soorten=("kassei",)))
        for s in (-1, 1):
            uit.append(Vak(strook(lijn, s * (binnen - kant), s * buiten), lijn=_naast(lijn, s * (binnen - kant)), langs=True, soorten=("kassei",)))
            uit.append(Vak(strook(lijn, s * buiten, s * (buiten + kant)), lijn=_naast(lijn, s * buiten), langs=True, soorten=("kassei",)))
    lijnen = {naam: lijn for naam, lijn, _ in sporen}
    for a, b in d["dubbelspoor"]:
        if a in lijnen and b in lijnen:
            uit.append(Vak(lijnen[a] + lijnen[b][::-1], lijn=lijnen[a], soorten=("kassei",)))
    for v in d["vak"]:
        omtrek, soorten = [Vector(p) for p in v["omtrek_m"]], tuple(v["geldt_voor"])
        if "rijlijn" in v:
            uit.append(Vak(omtrek, lijn=_hartlijn(v["rijlijn"]), soorten=soorten, raster=1.0))
        else:
            uit.append(Vak(omtrek, hoek=v["hoek_graden"], soorten=soorten))
    return uit, Vak([], hoek=d["hoek_graden"])


def _snijd(pts, vakken):
    """Verdeel een vlak langs de vakken. Geeft driehoeken, of het vlak zelf als er geen grens doorheen loopt."""
    vlak = [p.xy for p in pts]
    xs, ys = [p.x for p in vlak], [p.y for p in vlak]
    raak = [v for v in vakken if v.raakt(min(xs), max(xs), min(ys), max(ys))]
    if not raak:
        return [pts]
    punten, randen, vlakken = [], [], []
    for omtrek in [vlak, *(v.omtrek for v in raak)]:
        i, n = len(punten), len(omtrek)
        punten.extend(omtrek)
        randen.extend((i + k, i + (k + 1) % n) for k in range(n))
        vlakken.append(list(range(i, i + n)))
    for v in raak:
        punten.extend(v.raster)
    co, _, drie, _, _, van = delaunay_2d_cdt(punten, randen, vlakken, 0, 1e-4)
    z = pts[0].z
    boven = sum(a.cross(b) for a, b in zip(vlak, vlak[1:] + vlak[:1])) > 0
    uit = []
    for f, bron in zip(drie, van):
        if 0 in bron:
            q = [Vector((*co[i], z)) for i in f]
            if (q[1].xy - q[0].xy).cross(q[2].xy - q[0].xy) > 1e-7:
                uit.append(q if boven else q[::-1])
    return uit


def _midden(pts):
    return sum((p.xy for p in pts), Vector((0, 0))) / len(pts)


def _punt_in(pts):
    """Een punt dat zeker in het vlak ligt, ook als het vlak hol is."""
    m = _midden(pts)
    if len(pts) == 3 or _binnen(m, [p.xy for p in pts]):
        return m
    for a, b, c in zip(pts, pts[1:], pts[2:]):
        m = _midden((a, b, c))
        if _binnen(m, [p.xy for p in pts]):
            return m
    return m


def _plat(pts):
    return max(p.z for p in pts) - min(p.z for p in pts) < 1e-6


def _kies(p, soort, vakken, rest):
    return next((v for v in vakken if soort in v.soorten and _binnen(p, v.omtrek)), rest)


def _putdeksels(B, d):
    """Geribde gietijzeren deksels, met een open naad rondom. De grote heeft een sleuf om hem op te tillen."""
    if B.detail < 2:
        return
    if "putijzer" not in bpy.data.materials:
        effen("putnaad", (0.010, 0.010, 0.009, 1), ruw=0.9)
        effen("putijzer", (0.10, 0.098, 0.093, 1), ruw=0.5)
    B.kies("plein")
    om, naad, ribbe = d["ribbe_om_m"], d["naad_m"], d["ribbe_m"] / 2
    for x, y, m in d["rond"]:
        for mat, z, straal in (("putnaad", 0.002, m / 2), ("putijzer", 0.004, m / 2 - naad)):
            B.vlak(mat, [(x + straal * math.cos(w), y + straal * math.sin(w), z) for w in (math.radians(15 * i) for i in range(24))])
    for x, y, graden, lang, breed in d["goot"]:
        r = Vector((math.cos(math.radians(graden)), math.sin(math.radians(graden))))
        n = Vector((-r.y, r.x))
        B.vlak("putnaad", [(*(Vector((x, y)) + r * u * lang / 2 + n * v * breed / 2), 0.002) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for x, y, graden, lang, breed in d["plaatsen"]:
        h, s = math.radians(graden), math.radians(d["ribbe_graden"] - graden)
        p, r = Vector((x, y)), Vector((math.cos(h), math.sin(h)))
        n = Vector((-r.y, r.x))
        vlak = lambda mat, z, uv: B.vlak(mat, [(*(p + r * u + n * v), z) for u, v in uv])
        blok = lambda mat, z, a, b: vlak(mat, z, ((-a, -b), (a, -b), (a, b), (-a, b)))
        blok("putnaad", 0.002, lang / 2, breed / 2)
        L, W = lang / 2 - naad, breed / 2 - naad
        blok("putijzer", 0.004, L, W)
        # Groeven onder een hoek met de lange zijde, afgesneden op de rand van het deksel.
        dik, schuin = ribbe / math.sin(s), W / math.tan(s)
        k = om / math.sin(s) * math.ceil(-(L + abs(schuin)) * math.sin(s) / om)
        while k < L + abs(schuin):
            a, b = sorted(max(-L + dik, min(L - dik, k + t * schuin)) for t in (-1, 1))
            va, vb = ((u - k) * math.tan(s) for u in (a, b))
            if b - a > 0.005 and max(abs(va), abs(vb)) < W + 1e-6:
                q = [(a - dik, va), (a + dik, va), (b + dik, vb), (b - dik, vb)]
                vlak("putnaad", 0.005, q if vb > va else q[::-1])
            k += om / math.sin(s)
        if lang > 0.5:
            blok("putnaad", 0.006, *(m / 2 for m in d["sleuf_m"]))


def leg_bestrating(B, o):
    """Snijd de vlakken langs de vakken, en leg na het maken van de objecten de laag "Steen" erop."""
    d = o["bestrating"]
    vakken, rest = _vakken(o)
    for naam, delen in B.delen.items():
        nieuw = []
        for mat, pts in delen:
            if mat not in SOORT or not _plat(pts):
                nieuw.append((mat, pts))
                continue
            nieuw.extend((mat, q) for q in _snijd(pts, [v for v in vakken if mat in v.soorten]))
        delen[:] = nieuw
    _putdeksels(B, d["putdeksel"])
    for naam, s in d["steen"].items():
        steenwerk(naam, s, LAAG)
    B.na_objecten.append(lambda objs: _leg_uv(objs, vakken, rest, d["steen"], getattr(B, "band_uv", {})))


def _leg_uv(objs, vakken, rest, stenen, band):
    """UV in meters op elk stuk steenwerk. De banden kregen hun maat al in plein._band."""
    for ob in objs.values():
        me = ob.data
        soort = {i: m.name for i, m in enumerate(me.materials) if m.name in stenen}
        if not soort:
            continue
        if "UVMap" not in me.uv_layers:
            me.uv_layers.new(name="UVMap")                 # eerst de laag voor het bakken: die blijft de eerste
        laag = me.uv_layers.get(LAAG) or me.uv_layers.new(name=LAAG, do_init=False)
        for p in me.polygons:
            naam = soort.get(p.material_index)
            if naam is None:
                continue
            pts = [me.vertices[i].co for i in p.vertices]
            if naam in BAND:
                uv = band.get(bandsleutel(pts)) or [(q.x + q.y, q.z) for q in pts]
            else:
                vak = _kies(_punt_in(pts), naam, vakken, rest)
                uv = [vak.uv(q.xy) for q in pts]
            for k, w in zip(p.loop_indices, uv):
                laag.data[k].uv = w
        me.uv_layers["UVMap"].active = True
        me.uv_layers["UVMap"].active_render = True
