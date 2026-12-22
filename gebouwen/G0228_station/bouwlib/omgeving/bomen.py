"""Bomen en struiken uit modellen van derden (modellen/, CC BY 4.0), alleen in de renderscène.

De stam en de takken komen uit het model. De bladkaarten van het model zijn vlakke platen met een tros blad
erop, en dat is van dichtbij te zien. Ze wijzen hier alleen nog aan waar blad hangt: daar komen twijgen met
losse bladeren op ware grootte, in de vorm en de kleur van een blad uit de textuur van het model.
Per soort worden enkele vormen gemaakt, elk met een eigen kromming, kroonvorm en bladverdeling. Elke boom is
een instantie van zo'n vorm, met een eigen draaiing, stand, breedte en tint. Hoogte en kroonstraal komen uit
gebouw.toml. De GLB en het webmodel houden de lichte beplanting uit plantsoenen.py.

Een struik volgt dezelfde weg, maar krijgt zijn omtrek uit een profiel (OMTREKVORM) in plaats van uit het model:
een kegel, een koepel of een lage, brede schotel. Naaldhout krijgt twijgjes in plaats van losse naalden.
"""
import math
import os
import random
import time

import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

MAP = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "modellen")


def _pad(naam):
    return next((p for p in (os.path.join(MAP, m, naam + ".glb") for m in ("bomen", "struiken")) if os.path.exists(p)), None)


# Eén vrijliggend blad per textuur, in beeldpunten vanaf linksboven: de voet, de top en de
# omtrek aan beide zijden van de nerf, van voet naar top.
OMTREK = {
    "elm-tree": ((382, 192), (435, 163.5), ((383, 174), (402, 159)), ((395, 201), (418, 195))),
    "lime-tree": ((263, 98.5), (311, 82), ((262, 82), (280, 73)), ((271, 112), (288, 115))),
    "lombardy-poplar": ((205.5, 282), (212, 226), ((181, 272), (182, 259)), ((232, 274), (230, 259))),
    "ash-tree": ((284, 48), (292, 3), ((280, 38), (283, 17)), ((292, 39), (296, 17))),
    "plane-tree": ((262, 348), (304, 303), ((239, 321), (260, 324), (257, 292), (275, 320)),
                   ((291, 363), (287, 345), (318, 343), (288, 333))),
    "berry-bush": ((147, 63), (105, 31), ((148, 52), (128, 31)), ((130, 67), (110, 52))),
    "tall-privet-hedge": ((213, 42), (243, 38), ((221, 33), (235, 32)), ((222, 48), (236, 47))),
    # Naaldhout: een heel twijgje in een rechthoek, uitgesneden met de doorzichtigheid van de textuur
    "yew-tree": ((262, 240), (188, 92), ((292, 225), (218, 77)), ((232, 255), (158, 107))),
    "juniper": ((205, 385), (205, 200), ((267, 385), (267, 200)), ((143, 385), (143, 200))),
}
NAALD = ("yew-tree", "juniper")
# De insnijdingen van het plataanblad zijn in het model veel dieper dan bij een echt blad: ondieper gemaakt.
INSNIJDING = {"plane-tree": 1.45}


class Bron:
    """Eén GLB, gelezen als losse gegevens: het hout als driehoeken, het blad als kaarten."""

    def __init__(self, naam, boom=True):
        voor = {k: set(getattr(bpy.data, k)) for k in ("objects", "meshes", "materials")}
        bpy.ops.import_scene.gltf(filepath=_pad(naam))
        nieuw = [o for o in bpy.data.objects if o not in voor["objects"]]
        for o in nieuw:
            if o.type == "MESH" and not o.name.startswith("Berries"):
                deel = "blad" if o.name.startswith(("Leaves", "Shoots")) else "hout"
                setattr(self, deel, self._lees(o))
                setattr(self, deel + "_beeld", self._beeld(o.data.materials[0]))
        for o in nieuw:
            bpy.data.objects.remove(o)
        for soort in ("meshes", "materials"):
            for d in [d for d in getattr(bpy.data, soort) if d not in voor[soort]]:
                getattr(bpy.data, soort).remove(d)
        self._kaarten()
        if boom:
            self._harten()
        self._los_blad(naam)

    @staticmethod
    def _lees(o):
        me = o.data
        me.calc_loop_triangles()
        co = np.empty(len(me.vertices) * 3, np.float64)
        me.vertices.foreach_get("co", co)
        mw = np.array(o.matrix_world)
        co = co.reshape(-1, 3) @ mw[:3, :3].T + mw[:3, 3]
        n = len(me.loop_triangles)
        hoek, lus, mat = np.empty(n * 3, np.int32), np.empty(n * 3, np.int32), np.empty(n, np.int32)
        me.loop_triangles.foreach_get("vertices", hoek)
        me.loop_triangles.foreach_get("loops", lus)
        me.loop_triangles.foreach_get("material_index", mat)
        uv = np.empty(len(me.loops) * 2, np.float64)
        me.uv_layers[0].data.foreach_get("uv", uv)
        eerste = mat == 0            # de zaadbollen van de plataan hebben een eigen materiaal en vallen weg
        return co, hoek.reshape(-1, 3)[eerste], uv.reshape(-1, 2)[lus].reshape(-1, 3, 2)[eerste]

    @staticmethod
    def _beeld(m):
        knoop = next(k for k in m.node_tree.nodes if k.bl_idname == "ShaderNodeBsdfPrincipled").inputs["Base Color"]
        while not (knoop.is_linked and knoop.links[0].from_node.bl_idname == "ShaderNodeTexImage"):
            knoop = next(i for i in knoop.links[0].from_node.inputs if i.is_linked)
        return knoop.links[0].from_node.image

    def _kaarten(self):
        """Per bladkaart de voet (waar het twijgje begint), de breedte- en de lengterichting."""
        co, hoek, uv = self.blad
        voet, breed, lang = [], [], []
        for a, b in zip(range(0, len(hoek), 2), range(1, len(hoek), 2)):
            p = {}
            for h, t in zip((*hoek[a], *hoek[b]), (*uv[a], *uv[b])):
                p[(round(t[0]), round(t[1]))] = co[h]
            assert len(p) == 4, "bladkaart is geen vierhoek"
            voet.append((p[0, 0] + p[1, 0]) / 2)
            breed.append(p[1, 0] - p[0, 0])
            lang.append(p[0, 1] - p[0, 0])
        self.voet, self.breed, self.lang = map(np.array, (voet, breed, lang))
        self.top = co[:, 2].max()
        self.kroon = co[:, 2].min()

    def _harten(self):
        """Per punt van het hout het hart van de tak: zo kan een jonge boom een dunne stam krijgen zonder dat
        de kroon meekrimpt. Het hart ligt halverwege naar de overkant van dezelfde tak."""
        co, hoek, _ = self.hout
        groep = np.arange(len(co))
        while True:                                       # welke driehoeken horen bij dezelfde tak
            laagste = groep[hoek].min(1)
            nieuw = groep.copy()
            np.minimum.at(nieuw, hoek.ravel(), np.repeat(laagste, 3))
            if (nieuw == groep).all():
                break
            groep = nieuw
        vlak = np.cross(co[hoek[:, 1]] - co[hoek[:, 0]], co[hoek[:, 2]] - co[hoek[:, 0]])
        normaal = np.zeros_like(co)
        for k in range(3):
            np.add.at(normaal, hoek[:, k], vlak)
        normaal = _eenheid(normaal)
        dik = np.zeros(len(co))
        for g in np.unique(groep):
            punten, eigen = np.flatnonzero(groep == g), hoek[groep[hoek[:, 0]] == g]
            plaats = {q: n for n, q in enumerate(punten)}
            boom = BVHTree.FromPolygons([Vector(co[q]) for q in punten], [[plaats[q] for q in d] for d in eigen]) if len(eigen) else None
            for i in punten:
                raak = boom and boom.ray_cast(Vector(co[i] - 1e-4 * normaal[i]), Vector(-normaal[i]), 1.2)[3]
                dik[i] = raak / 2 if raak else 0.0
        self.hart = co - normaal * dik[:, None]
        voet = co[:, 2] < 0.06 * self.top                 # wortelaanloop: het hart is de as van de stam
        self.hart[voet, :2] = 0.0
        self.hart[voet, 2] = co[voet, 2]
        ring = (co[:, 2] > 0.06 * self.top) & (co[:, 2] < 0.14 * self.top)
        self.stam = np.median(np.linalg.norm(co[ring, :2], axis=1))

    def _los_blad(self, naam):
        """Omtrek van één blad: voet in de oorsprong, top op (1, 0), met de uv van dezelfde punten."""
        voet, top, een, ander = OMTREK[naam]
        px = np.array([voet, top, *een, *ander], float)
        self.naald = naam in NAALD
        beeld = self.blad_beeld.size[0]
        self.blad_uv = np.column_stack([px[:, 0], beeld - px[:, 1]]) / beeld
        as_ = px[1] - px[0]
        lengte = np.linalg.norm(as_)
        e = as_ / lengte
        q = (px - px[0]) @ np.array([[e[0], e[1]], [e[1], -e[0]]])
        self.blad_vorm = q / lengte
        self.zijpunten = n = len(een)
        if naam in INSNIJDING:
            for i in (3, 5, 3 + n, 5 + n):
                self.blad_vorm[i] = (0.45, 0) + (self.blad_vorm[i] - (0.45, 0)) * INSNIJDING[naam]
        rond = self.blad_vorm[[0, *range(2, 2 + n), 1, *range(1 + 2 * n, 1 + n, -1)]]
        x, y = rond.T
        self.blad_opp = abs(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))) / 2


def _eenheid(a):
    return a / np.maximum(1e-9, np.linalg.norm(a, axis=-1, keepdims=True))


def _zacht(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


class Vorm:
    """Vervorming van bronmaten naar de maten van deze boom: hout en blad gaan door dezelfde functie."""

    def __init__(self, bron, s, hoogte, straal, r):
        self.b, self.s, self.h, self.schaal = bron, s, hoogte, 1.0
        self.buig = [r.uniform(0, 2 * math.pi) for _ in range(2)]
        self.uitslag = s["kromming"] * r.uniform(0.6, 1.2) * hoogte
        self.golf = r.uniform(0, 2 * math.pi)
        self.bult = [(k, r.uniform(0.4, 1.0) * a, r.uniform(0, 2 * math.pi)) for k, a in ((1, 0.13), (2, 0.09), (3, 0.05))]
        # De kroonstraal is gemeten: schaal zo dat de buitenste twijgen daarop uitkomen.
        midden = bron.voet + 0.5 * bron.lang
        af = self(midden)[:, :2] - self.as_(self._t(midden[:, 2]))
        self.schaal = (straal - 0.5 * s["twijg_m"]) / np.percentile(np.linalg.norm(af, axis=1), 96)

    def _t(self, z):
        """Hoogte als deel van de boom. De kroon begint op de gemeten plaats in plaats van die van het model."""
        t, a, n = z / self.b.top, self.b.kroon / self.b.top, self.s["kroonaanzet"]
        return np.where(t < a, t * n / a, n + (t - a) * (1 - n) / (1 - a))

    def as_(self, t):
        t = np.clip(t, 0, 1)
        d1, d2 = ((math.cos(a), math.sin(a)) for a in self.buig)
        u, v = self.uitslag * t ** 1.6, 0.4 * self.uitslag * np.sin(2 * math.pi * 1.2 * t + self.golf) * _zacht(t / 0.3)
        return np.stack([u * d1[0] + v * d2[0], u * d1[1] + v * d2[1]], -1)

    def hout(self):
        """Het hart van elke tak volgt de vervorming; de dikte volgt uit de stamdikte in meters."""
        co = self.b.hout[0]
        af = co - self.b.hart
        r = np.linalg.norm(af, axis=1)
        voet, kern = co[:, 2] < 0.06 * self.b.top, 1.15 * self.b.stam
        f = np.where(voet & (r > kern), (kern + (r - kern) * self.s["wortel"]) / np.maximum(r, 1e-6), 1.0)
        return self(self.b.hart) + af * (f * self.s["stam_m"] / (2 * self.b.stam))[:, None]

    def __call__(self, p):
        t, xy = self._t(p[:, 2]), p[:, :2].copy()
        u = np.clip((t - self.s["kroonaanzet"]) / (1 - self.s["kroonaanzet"]), 0, 1)
        hoek = np.arctan2(xy[:, 1], xy[:, 0])
        breed = 1 + self.s["spits"] * (0.45 - u)
        bult = 1 + sum(a * np.sin(k * hoek + 2.1 * u * k + f) for k, a, f in self.bult)
        xy *= (self.schaal * breed * bult)[:, None]
        return np.column_stack([xy + self.as_(t), t * self.h])


# Straal als deel van de grootste straal, van de voet (0) tot de top (1)
OMTREKVORM = {
    "kegel": lambda t: np.minimum(1, 0.80 + t / 0.4) * (1 - t) ** 0.78,
    "ei": lambda t: np.minimum(1, 0.82 + t / 0.7) * (1 - t) ** 0.50,
    "koepel": lambda t: (0.84 + 0.16 * np.minimum(1, t / 0.3)) * np.maximum(0, 1 - t ** 2.6) ** 0.55,
    "schotel": lambda t: (0.45 + 0.55 * np.minimum(1, t / 0.45)) * np.maximum(0, 1 - t ** 3) ** 0.8,
}


class StruikVorm:
    """Brengt de struik van het model op maat: op elke hoogte wordt de straal van het model die van het profiel."""

    def __init__(self, bron, s, hoogte, straal, r):
        self.b, self.h, self.r, self.zak, self.profiel = bron, hoogte, straal, s["zak"], OMTREKVORM[s["vorm"]]
        self.bult = [(k, r.uniform(0.5, 1.0) * a * s["bobbel"], r.uniform(0, 2 * math.pi), r.uniform(-3, 3))
                     for k, a in ((1, 0.12), (2, 0.12), (3, 0.09), (5, 0.06))]
        self.top = [(r.uniform(0.5, 1.0) * s["bobbel"] * 0.11, r.uniform(0, 2 * math.pi), f / straal) for f in (2.0, 3.1, 4.7)]
        midden = np.concatenate([bron.voet, bron.voet + 0.5 * bron.lang, bron.voet + bron.lang])
        t, straal_ = midden[:, 2] / bron.top, np.linalg.norm(midden[:, :2], axis=1)
        self.laag = np.linspace(0, 1, 13)
        self.breed = np.array([np.percentile(straal_[np.abs(t - a) < 0.10], 88) if (np.abs(t - a) < 0.10).any() else 0.0 for a in self.laag])
        self.breed = np.maximum(self.breed, 0.18 * self.breed.max())

    def as_(self, t):
        return np.zeros((len(np.atleast_1d(t)), 2))

    def hout(self):
        return self(self.b.hout[0], 1.1 * self.r / self.breed.max())      # anders wordt de stamvoet te breed uitgerekt

    def __call__(self, p, hoogstens=np.inf):
        t = np.clip(p[:, 2] / self.b.top, 0, 1)
        laag = t ** self.zak                              # trekt de onderste takken naar de grond
        hoek = np.arctan2(p[:, 1], p[:, 0])
        f = self.r * self.profiel(np.clip(laag, 0, 0.97)) / np.interp(t, self.laag, self.breed)
        f = np.minimum(f, hoogstens)
        f = f * (1 + sum(a * np.sin(k * hoek + w + d * t) for k, a, w, d in self.bult))
        xy = p[:, :2] * f[:, None]
        golf = sum(a * np.sin(q * (xy[:, 0] * math.cos(w) + xy[:, 1] * math.sin(w)) + 7 * w) for a, w, q in self.top)
        return np.column_stack([xy, self.h * laag * (1 + golf)])


def _vorm_mesh(naam, stam, blad, s, hoogte, straal, zaad):
    r, g = random.Random(zaad), np.random.default_rng(zaad)
    struik = "vorm" in s
    v = (StruikVorm if struik else Vorm)(stam, s, hoogte, straal, r)
    _, hhoek, huv = stam.hout
    hout = v.hout()

    # Kaarten van het model, met samenhangende gaten in de kroon
    fijn = 9.0 / stam.top if struik else 1.0
    golf = sum(np.sin(stam.voet @ (g.normal(0, 1, 3) * f * fijn) + g.uniform(0, 2 * math.pi)) for f in (0.7, 0.9, 1.2, 1.6, 2.2))
    houd = golf > np.quantile(golf, s["open"])
    voet, breed, lang = stam.voet[houd], stam.breed[houd], stam.lang[houd]
    p0 = v(voet)
    rechts, omhoog = v(voet + breed / 2) - v(voet - breed / 2), v(voet + lang) - p0
    opp = np.linalg.norm(np.cross(rechts, omhoog), axis=1)
    dun = 1 - 0.55 * _zacht((golf[houd] - np.quantile(golf, s["open"])) / -1.2 + 1)      # ijler naar de rand van een gat
    # Het aantal bladeren volgt uit de bladindex: m² blad per m² grond onder de kroon
    per = s["blad_per_twijg"]
    m = max(1, round(s["bladindex"] * math.pi * straal ** 2 / (blad.blad_opp * s["blad_m"] ** 2 * per)))
    i = g.choice(len(opp), m, p=opp * dun / (opp * dun).sum())
    a, c = g.uniform(-0.44, 0.44, m), g.uniform(0.02, 0.86, m)
    normaal = _eenheid(np.cross(rechts, omhoog))[i]
    plek = p0[i] + rechts[i] * a[:, None] + omhoog[i] * c[:, None]
    grof = np.linalg.norm(rechts, axis=1)[i]
    plek += normaal * (g.normal(0, 0.16, m) * grof)[:, None] + g.normal(0, 0.06, (m, 3)) * grof[:, None]
    # Enkele scheuten steken buiten de kroon uit
    schiet = np.where(g.random(m) < 0.16, g.uniform(0, 0.16, m), 0.0) * straal
    plek += _eenheid(plek - np.column_stack([v.as_(np.full(m, 0.5)), np.full(m, 0.55 * hoogte)])) * schiet[:, None]
    # Twijgen wijzen van de as af en iets omhoog, elk met een eigen afwijking; hun blad keert zich naar het licht
    uit = plek - np.column_stack([v.as_(plek[:, 2] / hoogte), np.full(m, 0.0)])
    uit[:, 2] = 0.0
    uit = _eenheid(uit)
    op = _eenheid(_eenheid(omhoog[i]) * 0.7 + _eenheid(rechts[i]) * (1.2 * a)[:, None] + uit * 0.45
                  + np.array([0, 0, s["opgaand"]]) + g.normal(0, 0.42, (m, 3)))
    licht = _eenheid(np.array([0, 0, 0.9]) + 0.6 * uit + g.normal(0, 0.45, (m, 3)))
    zij = _eenheid(np.cross(op, licht))
    vlak = np.cross(zij, op)

    bco, vier, buv, w = _bladeren(blad, s, plek, op, zij, vlak, g)

    # Zo hoog als gemeten: de hoogste twijg bepaalt de top
    f = hoogte / np.percentile(bco[:, 2], 99.9)
    for co in (hout, bco):
        co[:, 2] = np.maximum(co[:, 2] * f, 0.01 if struik and co is bco else -0.05)
    # Tint per twijg en per blad: buiten in het licht iets geler dan binnen in de kroon
    diep = np.linalg.norm(plek[:, :2] - v.as_(plek[:, 2] / hoogte), axis=1) / max(straal, 1e-6)
    tint = np.clip((0.5 + 0.35 * (diep - 0.6) + g.normal(0, 0.12, m))[w] + g.normal(0, 0.12, len(w)), 0, 1)
    return _zet_mesh(naam, hout, hhoek, huv, bco, vier, buv, tint)


def _bladeren(blad, s, plek, op, zij, vlak, g):
    """Bladeren om en om langs elke twijg, in een vlakke waaier; bij een samengesteld blad in paren."""
    m, per = len(plek), s["blad_per_twijg"]
    nr = np.tile(np.arange(per), m)
    w = np.repeat(np.arange(m), per)
    n = m * per
    langs = (nr // 2 * 2 + 0.5) / per if s["paren"] else (nr + 0.5) / per
    kant = np.where(nr % 2, 1.0, -1.0)
    los = 0.10 if s["paren"] else 0.32                    # spreiding in de stand van een blad
    begin = plek[w] + op[w] * (s["twijg_m"] * (langs + g.normal(0, 0.03, n)) * np.repeat(g.uniform(0.75, 1.15, m), per))[:, None]
    schuin = np.radians(s["bladhoek"] * (1.15 - 0.6 * langs)) + g.normal(0, 0.5 * los, n)
    as_ = _eenheid(op[w] * np.cos(schuin)[:, None] + zij[w] * (kant * np.sin(schuin))[:, None]
                   + np.array([0, 0, -s["hangend"]]) + g.normal(0, 0.5 * los, (n, 3)))
    nn = vlak[w] + g.normal(0, los, (n, 3))
    dwars = _eenheid(np.cross(nn, as_))
    nn = np.cross(as_, dwars)
    maat = s["blad_m"] * g.uniform(0.72, 1.15, n)
    vorm = blad.blad_vorm
    vouw = 0.22 * np.abs(vorm[:, 1]) - 0.10 * vorm[:, 0] ** 2          # over de nerf gevouwen, de top hangt iets
    bco = (begin + as_ * (s["steel"] * maat)[:, None])[:, None] + maat[:, None, None] * (
        as_[:, None] * vorm[None, :, :1] + dwars[:, None] * vorm[None, :, 1:] + nn[:, None] * vouw[None, :, None])
    bco = bco.reshape(-1, 3)
    z = blad.zijpunten
    helft = np.array([[0, 1, *range(1 + z, 1, -1)], [0, *range(2 + z, 2 + 2 * z), 1]])
    vier = ((np.arange(n)[:, None, None] * len(vorm)) + helft).reshape(-1, z + 2)
    return bco, vier, np.tile(blad.blad_uv[helft].reshape(-1, 2), (n, 1)), w


def _zet_mesh(naam, hout, hhoek, huv, bco, vier, buv, tint):
    """Eén mesh met het hout (materiaal 0, driehoeken) en het blad (materiaal 1, twee vlakken per blad)."""
    hoek = np.concatenate([hhoek.ravel(), vier.ravel() + len(hout)])
    co = np.concatenate([hout, bco])
    me = bpy.data.meshes.new(naam)
    me.vertices.add(len(co))
    me.vertices.foreach_set("co", co.astype(np.float32).ravel())
    me.loops.add(len(hoek))
    me.loops.foreach_set("vertex_index", hoek.astype(np.int32))
    nh, nb = len(hhoek), len(vier)
    me.polygons.add(nh + nb)
    me.polygons.foreach_set("loop_start", np.concatenate([np.arange(nh) * 3, nh * 3 + np.arange(nb) * vier.shape[1]]).astype(np.int32))
    me.polygons.foreach_set("material_index", np.concatenate([np.zeros(nh), np.ones(nb)]).astype(np.int32))
    me.polygons.foreach_set("use_smooth", np.concatenate([np.ones(nh), np.zeros(nb)]).astype(bool))
    laag = me.uv_layers.new(name="UVMap")
    laag.data.foreach_set("uv", np.concatenate([huv.reshape(-1, 2), buv]).astype(np.float32).ravel())
    me.attributes.new("tint", "FLOAT", "FACE").data.foreach_set("value", np.concatenate([np.full(nh, 0.5), np.repeat(tint, 2)]).astype(np.float32))
    me.update(calc_edges=True)
    me.validate()
    return me


def _slingers(blad, s, lijnen):
    """Klimrozen langs draden, in één mesh: een dunne draad met takjes er rondom, dichter bij de voet."""
    g = np.random.default_rng(711)
    a, b = (np.array([l[i] for l in lijnen], float) for i in (0, 1))
    lengte = np.linalg.norm(b - a, axis=1)
    i = g.choice(len(a), round(s["twijgen_per_m"] * lengte.sum()), p=lengte / lengte.sum())
    m, t = len(i), g.random(len(i)) ** 1.25
    langs = _eenheid(b - a)[i]
    straal = s["slinger_m"] * (1.25 - 0.6 * t) * (0.65 + 0.5 * np.sin(9.0 * t + 2.4 * i) ** 2)
    op = _eenheid(g.normal(0, 1, (m, 3)) + 0.5 * langs + np.array([0, 0, 0.35]))
    plek = a[i] + (b - a)[i] * t[:, None] + _eenheid(g.normal(0, 1, (m, 3))) * (straal * g.random(m))[:, None]
    zij = _eenheid(np.cross(op, _eenheid(np.array([0, 0, 0.9]) + g.normal(0, 0.45, (m, 3)))))
    bco, vier, buv, w = _bladeren(blad, s, plek, op, zij, np.cross(zij, op), g)
    dwars = _eenheid(np.cross(b - a, [0.3, 0.2, 1.0]))
    ander = _eenheid(np.cross(b - a, dwars))
    ring = [0.006 * (math.cos(q) * dwars + math.sin(q) * ander) for q in (0, 2.1, 4.2)]
    hout = np.stack([a + r for r in ring] + [b + r for r in ring], 1).reshape(-1, 3)
    vlak = np.array([[k, (k + 1) % 3, 3 + (k + 1) % 3, k, 3 + (k + 1) % 3, 3 + k] for k in range(3)]).reshape(-1, 3)
    hoek = (np.arange(len(a))[:, None, None] * 6 + vlak).reshape(-1, 3)
    tint = np.clip(0.5 + g.normal(0, 0.16, len(w)), 0, 1)
    return _zet_mesh("rozenslingers", hout, hoek, np.zeros((len(hoek), 3, 2)), bco, vier, buv, tint)


def _pluim(blad, s, hoogte, straal, zaad):
    """Pol met lange, overhangende sprieten. Hiervoor is geen model gebruikt: elke spriet is een smal, gebogen lint."""
    g, n, stap = np.random.default_rng(zaad), s["sprieten"], 7
    a, plat, t = g.uniform(0, 2 * math.pi, n), g.uniform(0.05, 1.0, n) ** 0.6, np.linspace(0, 1, stap)
    uit = np.column_stack([np.cos(a), np.sin(a), 0 * a])
    dwars = np.column_stack([-np.sin(a), np.cos(a), 0 * a])
    ver, hoog = straal * plat * g.uniform(0.8, 1.05, n), hoogte * (1.05 - 0.45 * plat ** 2) * g.uniform(0.8, 1.0, n)
    boog = np.stack([t ** 1.15, np.sin(0.62 * math.pi * t) / math.sin(0.5 * math.pi)], 1)      # de top hangt over
    hart = (uit[:, None] * (0.10 * straal * g.random(n)[:, None, None] + ver[:, None, None] * boog[None, :, :1]) + dwars[:, None] * (g.normal(0, 0.05, n)[:, None] * t)[:, :, None]
            + np.array([0, 0, 1.0]) * (hoog[:, None] * boog[:, 1])[:, :, None])
    half = 0.5 * s["blad_m"] * (1 - t ** 3)[None, :, None] * dwars[:, None]
    co = np.stack([hart - half, hart + half], 2).reshape(-1, 3)
    k = (np.arange(n)[:, None] * stap + np.arange(stap - 1)).ravel() * 2
    vier = np.stack([k, k + 1, k + 3, k + 2], 1)
    uv = np.tile(blad.blad_uv[:2].mean(0), (vier.size, 1))
    tint = np.repeat(g.uniform(0.2, 0.9, n), (stap - 1) // 2)
    return _zet_mesh("pluim", np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros((0, 3, 2)), co, vier, uv, tint)


def _materiaal(naam):
    m = bpy.data.materials.new(naam)
    m.use_nodes = True
    nt = m.node_tree
    nt.nodes.clear()

    def k(soort, **eig):
        n = nt.nodes.new(soort)
        for e, w in eig.items():
            setattr(n, e, w)
        return n

    def lijn(van, naar):
        nt.links.new(van, naar)
    return m, k, lijn


def _tint(k, lijn, beeld, s, per_boom, per_twijg):
    """Kleur uit de textuur, gedempt, met een verschil per boom en per twijg. Alle foto's zijn zwart-wit."""
    kleur = k("ShaderNodeHueSaturation")
    lijn(beeld.outputs["Color"], kleur.inputs["Color"])
    boom = k("ShaderNodeObjectInfo").outputs["Random"]
    twijg = k("ShaderNodeAttribute", attribute_name="tint").outputs["Fac"]
    for ingang, midden, mate_boom, mate_twijg in (("Hue", s["tint"], 0.022 * per_boom, -0.030 * per_twijg),
                                                  ("Saturation", s["verzadiging"], -0.16 * per_boom, 0.0),
                                                  ("Value", s["helderheid"], 0.20 * per_boom * s["helderheid"], 0.55 * per_twijg * s["helderheid"])):
        a, b = k("ShaderNodeMath", operation="MULTIPLY_ADD"), k("ShaderNodeMath", operation="MULTIPLY_ADD")
        lijn(boom, a.inputs[0])
        a.inputs[1].default_value, a.inputs[2].default_value = mate_boom, midden - mate_boom / 2 - mate_twijg / 2
        lijn(twijg, b.inputs[0])
        b.inputs[1].default_value = mate_twijg
        lijn(a.outputs[0], b.inputs[2])
        lijn(b.outputs[0], kleur.inputs[ingang])
    return kleur.outputs["Color"]


def _blad(naam, beeld, s, naald=False):
    m, k, lijn = _materiaal(naam)
    tex = k("ShaderNodeTexImage", image=beeld)
    kleur = _tint(k, lijn, tex, s, 1.0, 1.0)
    bsdf = k("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.62
    bsdf.inputs["Specular IOR Level"].default_value = 0.30
    lijn(kleur, bsdf.inputs["Base Color"])
    door = k("ShaderNodeBsdfTranslucent")          # zon door het blad
    geler = k("ShaderNodeHueSaturation")
    geler.inputs["Hue"].default_value, geler.inputs["Value"].default_value = 0.485, 1.25
    lijn(kleur, geler.inputs["Color"])
    lijn(geler.outputs["Color"], door.inputs["Color"])
    meng = k("ShaderNodeMixShader")
    meng.inputs[0].default_value = 0.34
    lijn(bsdf.outputs[0], meng.inputs[1])
    lijn(door.outputs[0], meng.inputs[2])
    if naald:                                      # de ruimte tussen de naalden is doorzichtig
        grens, open_ = k("ShaderNodeMath", operation="GREATER_THAN"), k("ShaderNodeMixShader")
        lijn(tex.outputs["Alpha"], grens.inputs[0])
        lijn(grens.outputs[0], open_.inputs[0])
        lijn(k("ShaderNodeBsdfTransparent").outputs[0], open_.inputs[1])
        lijn(meng.outputs[0], open_.inputs[2])
        meng = open_
    lijn(meng.outputs[0], k("ShaderNodeOutputMaterial").inputs["Surface"])
    m.diffuse_color = (0.05, 0.09, 0.03, 1)
    return m


def _schors(naam, beeld, s):
    m, k, lijn = _materiaal(naam)
    tex = k("ShaderNodeTexImage", image=beeld)
    bsdf = k("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.9
    bsdf.inputs["Specular IOR Level"].default_value = 0.2
    lijn(_tint(k, lijn, tex, {"tint": 0.5, "verzadiging": 0.75, "helderheid": s["schors_helderheid"]}, 0.7, 0.0), bsdf.inputs["Base Color"])
    bult = k("ShaderNodeBump")
    bult.inputs["Strength"].default_value, bult.inputs["Distance"].default_value = 0.6, 0.02
    lijn(tex.outputs["Color"], bult.inputs["Height"])
    lijn(bult.outputs["Normal"], bsdf.inputs["Normal"])
    lijn(bsdf.outputs[0], k("ShaderNodeOutputMaterial").inputs["Surface"])
    m.diffuse_color = (0.10, 0.08, 0.06, 1)
    return m


STANDAARD = {"kroonaanzet": 0.35, "spits": 0.0, "kromming": 0.03, "stam_m": 0.3, "wortel": 0.35, "open": 0.10, "opgaand": 0.25,
             "blad_m": 0.08, "bladindex": 3.0, "blad_per_twijg": 9, "twijg_m": 0.28, "bladhoek": 55.0, "steel": 0.12, "hangend": 0.15, "paren": False,
             "varianten": 3, "tint": 0.5, "verzadiging": 0.68, "helderheid": 0.5, "schors_helderheid": 0.7, "bobbel": 1.0, "zak": 1.0}


def maak(B, G):
    """Zet op elke plantplek een instantie. Geeft de nieuwe objecten terug, of niets als er een model ontbreekt."""
    t0 = time.time()
    bomen, struiken = G["omgeving"]["boomsoorten"], G["omgeving"]["struiksoorten"]
    plekken, slingers = getattr(B, "plantplekken", []), getattr(B, "slingers", [])
    gebruikt = {p[0] for p in plekken} | ({"slinger"} if slingers else set())
    nodig = {}
    for naam in gebruikt:
        for w in ("stam", "blad"):
            m = (bomen.get(naam) or struiken[naam]).get(w)
            if m:
                nodig[m] = nodig.get(m, False) or (naam in bomen and w == "stam")
    mist = sorted(n for n in nodig if not _pad(n))
    if mist or not plekken:
        print(f"BOMEN: {'model ontbreekt: ' + ', '.join(mist) if mist else 'geen plekken'}; de lichte beplanting blijft staan", flush=True)
        return []
    bron = {n: Bron(n, nodig[n]) for n in sorted(nodig)}
    col = bpy.data.collections.new("beplanting")
    bpy.context.scene.collection.children.link(col)
    bpy.context.scene.cycles.transparent_max_bounces = 32       # anders wordt dicht naaldhout zwart
    obs, telling = [], {}
    for soorten, wat in ((bomen, "boom"), (struiken, "struik")):
        vormen, uniek, getoond, aantal = {}, 0, 0, 0
        for naam in sorted(gebruikt & set(soorten)):
            s = {**STANDAARD, **soorten[naam]}
            stam, blad = bron.get(s.get("stam")), bron[s["blad"]]
            mat = [_schors("schors_" + naam, stam.hout_beeld, s) if stam else bpy.data.materials["stam"], _blad("blad_" + naam, blad.blad_beeld, s, blad.naald)]
            if naam == "slinger":
                me = _slingers(blad, s, slingers)
                for m in mat:
                    me.materials.append(m)
                o = bpy.data.objects.new("rozenslingers", me)
                col.objects.link(o)
                obs.append(o)
                vormen[naam], n = me, _driehoeken(me)
                uniek, getoond, aantal = uniek + n, getoond + n, aantal + 1
                continue
            groep = sorted((p for p in plekken if p[0] == naam), key=lambda p: (p[4], p[1], p[2]))
            # Planten van ongeveer dezelfde grootte delen hun vormen. Een vorm wordt gemaakt op de eerste maat die hem gebruikt.
            # Struiken lopen meer uiteen dan bomen: per maatklasse eigen vormen, anders verschilt de bladmaat zichtbaar.
            r = random.Random("boom" + naam)
            eerste = 1000 * (sorted(soorten).index(naam) + 1) + (100000 if wat == "struik" else 0)
            for i, (_, x, y, z, h, straal) in enumerate(groep):
                sleutel = (naam, i % s["varianten"], round(math.log(straal) / 0.35) if wat == "struik" else 0)
                if sleutel not in vormen:
                    if "sprieten" in s:
                        me = _pluim(blad, s, h, straal, eerste + i)
                    else:
                        me = _vorm_mesh(f"{wat}_{naam}_{i}", stam, blad, s, h, straal, eerste + i)
                    for m in mat:
                        me.materials.append(m)
                    vormen[sleutel] = (me, h, straal)
                    uniek += _driehoeken(me)
                me, h0, s0 = vormen[sleutel]
                getoond += _driehoeken(me)
                aantal += 1
                o = bpy.data.objects.new(f"{wat}_{naam}_{i:02d}", me)
                hoogte, breed = h / h0 * r.uniform(0.94, 1.06), straal / s0 * r.uniform(0.92, 1.08)
                scheef = math.radians(s.get("scheef_graden", 1.5)) * r.uniform(0.2, 1.0)
                o.matrix_world = (Matrix.Translation((x, y, z)) @ Matrix.Rotation(r.uniform(0, 2 * math.pi), 4, "Z") @ Matrix.Rotation(scheef, 4, "X")
                                  @ Matrix.Rotation(r.uniform(0, 2 * math.pi), 4, "Z") @ Matrix.Diagonal((breed, breed * r.uniform(0.94, 1.06), hoogte, 1)))
                col.objects.link(o)
                obs.append(o)
        telling[wat] = f"{aantal} {'bomen' if wat == 'boom' else 'struiken en planten'} van {len(vormen)} vormen, {uniek} driehoeken uniek, {getoond} in beeld"
    print(f"BOMEN: {'; '.join(telling.values())}; {time.time() - t0:.1f} s", flush=True)
    return obs


def _driehoeken(me):
    return len(me.loops) - 2 * len(me.polygons)


def wissel(modellen, lichte, ja=True):
    """ja: de modellen in beeld en de lichte beplanting verborgen; nee: andersom."""
    for o in modellen:
        o.hide_render = o.hide_viewport = not ja
    if lichte is not None and modellen:
        lichte.hide_render = lichte.hide_viewport = ja
