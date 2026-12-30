"""Uitvoer voor de three.js-kijker (map three/): buitenkant en hal in één scène.

Aanpak (zie three/LOGBOEK_THREE.md):
- De zon komt live in de kijker, met echte schaduwen. Gebakken wordt alleen wat de browser niet zelf
  kan uitrekenen: het licht van de hemel en al het weerkaatste licht (ook dat van de zon), per
  materiaal in een lichtkaart (grote vlakken) of per hoekpunt (snijwerk, smeedwerk, kleine vlakken).
  Voor de zones in [licht] lagen staan het licht van de hemel en het weerkaatste zonlicht elk in een eigen
  laag: de kijker mengt ze, van zonnig naar bewolkt.
- Het materiaal zelf komt uit herhalende detailtexturen (kleur, reliëf, ruwheid), op een vlak gebakken
  uit dezelfde procedurele materialen als de renders, en naadloos gemaakt. Grote verschillen (roet,
  aanslag, herstelde plekken) zitten als verhouding in de lichtkaart.
- Alles in meters en met dezelfde materialen als bouw.py: geen maat of vorm wordt hier veranderd.

Uitvoer in <uit>/: buiten.glb, binnen.glb (en *_licht.glb), texturen als PNG, rondom-beelden en
scene.json met alles wat de kijker nodig heeft. three/gereedschap/pak.mjs maakt er de site van.
"""
import fnmatch
import hashlib
import json
import math
import os
import shutil
import tempfile
import time
import tomllib

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

from . import makkum, three_kanten, three_scene
from .materialen import STEEN_M, VERBAND_LAGEN, VERBAND_M, VERBAND_STENEN, steenwerk
from .three_tussen import Tussen

BETR_CODE = {"A": 0.0, "B": 1.0, "C": 2.0, "omgeving": 3.0}


def _log(*a):
    print("THREE:", *a, flush=True)


def lees_instellingen(hier):
    # THREE_INSTELLINGEN=<pad>: een ander instellingenbestand, voor proeven (bijvoorbeeld meer monsters)
    with open(os.environ.get("THREE_INSTELLINGEN") or os.path.join(hier, "three", "instellingen.toml"), "rb") as f:
        cfg = tomllib.load(f)
    # THREE_TELEFOON=1: de aparte bak voor telefoons, met de afwijkende waarden uit [telefoon]
    # THREE_VOLLEDIG=1: het hele model voor de kijker in web/volledig, met de afwijkende waarden uit [volledig]
    for soort in ("telefoon", "volledig"):
        if os.environ.get("THREE_" + soort.upper()):
            for tabel, waarden in cfg[soort].items():
                cfg[tabel].update(waarden)
    return cfg


# ---------------------------------------------------------------- hulp: numpy en beelden

def _vervaag(a, sigma):
    """Gaussische vervaging, scheidbaar, met randen die zichzelf herhalen. a: (h, w, c)."""
    if sigma <= 0:
        return a
    r = max(1, int(math.ceil(sigma * 2.5)))
    x = np.arange(-r, r + 1, dtype=np.float32)
    k = np.exp(-0.5 * (x / sigma) ** 2)
    k /= k.sum()
    uit = a
    for as_ in (0, 1):
        p = np.pad(uit, [(r, r) if i == as_ else (0, 0) for i in range(uit.ndim)], mode="edge")
        som = np.zeros_like(uit)
        for i, w in enumerate(k):
            som += w * (p[i:i + uit.shape[0]] if as_ == 0 else p[:, i:i + uit.shape[1]])
        uit = som
    return uit


def _vervaag_masker(a, m, sigma):
    """Vervaagt alleen binnen het masker (bedekte texels) en vult de texels erbuiten op."""
    mm = m[..., None].astype(np.float32)
    teller = _vervaag(a * mm, sigma)
    noemer = _vervaag(mm, sigma)
    return teller / np.maximum(noemer, 1e-6), noemer[..., 0]


_ONTRUIS = {}


def _ontruis(a, m, tijdelijk, normaal=None):
    """Ruis uit een gebakken lichtkaart halen met de denoiser van Blender (OpenImageDenoise, via de
    compositor van een lege scène). Eerst de lege texels opvullen, zodat de randen van de eilanden niet
    naar zwart trekken. a: (h, w, 3) lineair; m: masker van de bedekte texels."""
    h, w = a.shape[:2]
    a = _vul_op(a, m)
    if not _ONTRUIS:
        sc = bpy.data.scenes.new("three_ontruis")
        sc.render.engine = "BLENDER_WORKBENCH"
        sc.render.image_settings.file_format = "OPEN_EXR"
        sc.render.image_settings.color_depth = "32"
        sc.view_settings.view_transform = "Standard"
        sc.render.use_compositing = True
        ng = bpy.data.node_groups.new("three_ontruis", "CompositorNodeTree")
        sc.compositing_node_group = ng
        n_in = ng.nodes.new("CompositorNodeImage")
        n_nor = ng.nodes.new("CompositorNodeImage")
        n_dn = ng.nodes.new("CompositorNodeDenoise")
        n_dn.inputs["HDR"].default_value = True
        n_uit = ng.nodes.new("NodeGroupOutput")
        ng.interface.new_socket("Image", in_out="OUTPUT", socket_type="NodeSocketColor")
        ng.links.new(n_in.outputs["Image"], n_dn.inputs["Image"])
        ng.links.new(n_dn.outputs["Image"], n_uit.inputs[0])
        _ONTRUIS.update(scene=sc, knoop=n_in, normaal=n_nor, ontruis=n_dn, boom=ng)
    sc = _ONTRUIS["scene"]
    im = bpy.data.images.new("three_ontruis_in", w, h, float_buffer=True, alpha=True)
    im.colorspace_settings.name = "Linear Rec.709"
    v = np.concatenate([a, np.ones((h, w, 1), dtype=np.float32)], axis=2)
    im.pixels.foreach_set(np.ascontiguousarray(v, dtype=np.float32).ravel())
    _ONTRUIS["knoop"].image = im
    # De normaal als hulpkanaal: dan houdt de denoiser knikken scherp en mengt hij eilanden van de
    # atlas die naast elkaar liggen maar anders gericht zijn niet door elkaar.
    ng, n_dn, n_nor = _ONTRUIS["boom"], _ONTRUIS["ontruis"], _ONTRUIS["normaal"]
    for l in list(n_dn.inputs["Normal"].links):
        ng.links.remove(l)
    im_n = None
    if normaal is not None:
        nn = _vul_op(normaal, m)
        im_n = bpy.data.images.new("three_ontruis_normaal", w, h, float_buffer=True, alpha=True)
        im_n.colorspace_settings.name = "Non-Color"
        im_n.pixels.foreach_set(np.ascontiguousarray(np.concatenate([nn, np.ones((h, w, 1), dtype=np.float32)], axis=2), dtype=np.float32).ravel())
        n_nor.image = im_n
        ng.links.new(n_nor.outputs["Image"], n_dn.inputs["Normal"])
    sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
    pad = os.path.join(tijdelijk, "ontruis.exr")
    sc.render.filepath = pad
    with bpy.context.temp_override(scene=sc):
        bpy.ops.render.render(write_still=True, scene=sc.name)
    uit = bpy.data.images.load(pad)
    b = np.empty(w * h * 4, dtype=np.float32)
    uit.pixels.foreach_get(b)
    bpy.data.images.remove(uit)
    bpy.data.images.remove(im)
    if im_n is not None:
        n_nor.image = None
        bpy.data.images.remove(im_n)
    os.remove(pad)
    return np.maximum(b.reshape(h, w, 4)[..., :3], 0.0)


def _klein_deel(me, grens):
    """Per hoekpunt of het bij een los stuk van meer dan grens driehoeken hoort, en welk deel van de driehoeken in kleinere
    stukken zit. Hoekpunten op dezelfde plek (tot 0,2 mm) horen bij elkaar."""
    nv = len(me.vertices)
    co = np.empty(nv * 3, np.float32)
    me.vertices.foreach_get("co", co)
    _, plek = np.unique(np.round(co.reshape(-1, 3) * 5000).astype(np.int64), axis=0, return_inverse=True)
    plek = plek.ravel()
    ouder = list(range(int(plek.max()) + 1))

    def top(i):
        while ouder[i] != i:
            ouder[i] = ouder[ouder[i]]
            i = ouder[i]
        return i

    ed = np.empty(len(me.edges) * 2, np.int32)
    me.edges.foreach_get("vertices", ed)
    for a, b in plek[ed].reshape(-1, 2).tolist():
        ouder[top(a)] = top(b)
    stuk = np.array([top(i) for i in range(len(ouder))])[plek]      # per hoekpunt
    eerste = np.array([p.vertices[0] for p in me.polygons])
    drie = np.array([len(p.vertices) - 2 for p in me.polygons])
    fijn = np.bincount(stuk[eerste], weights=drie, minlength=len(ouder))[stuk] > grens
    return fijn, float(drie[~fijn[eerste]].sum()) / max(float(drie.sum()), 1.0)


def _spaar_kleine_stukken(ob, mod, grens):
    """Losse stukken tot zoveel driehoeken (een stang, een voetje) blijven heel bij het inklappen; alleen de fijne
    stukken doen mee. Zonder dit verdwijnen juist de rechte stangen: die kosten het minst om weg te halen.
    Geeft het deel terug dat van het hele gaas overblijft."""
    fijn, klein = _klein_deel(ob.data, grens)
    groep = ob.vertex_groups.new(name="fijn")
    groep.add(np.flatnonzero(fijn).tolist(), 1.0, "REPLACE")
    mod.vertex_group = groep.name
    ratio = klein + (1 - klein) * mod.ratio
    _log(f"{ob.name}: {klein:.0%} van de driehoeken zit in kleine stukken en blijft heel, deel {ratio:.3f}")
    return ratio


def _effen_hoekpunten(me, waarden, rondes):
    """Ruis in het licht per hoekpunt dempen: een paar keer middelen met de buren langs de randen."""
    if rondes <= 0 or not len(me.edges):
        return waarden
    e = np.empty(len(me.edges) * 2, dtype=np.int64)
    me.edges.foreach_get("vertices", e)
    e = e.reshape(-1, 2)
    v = waarden.astype(np.float32)
    graad = np.bincount(e.ravel(), minlength=len(v)).astype(np.float32)[:, None]
    for _ in range(rondes):
        som = np.zeros_like(v)
        np.add.at(som, e[:, 0], v[e[:, 1]])
        np.add.at(som, e[:, 1], v[e[:, 0]])
        v = (v + som) / (1.0 + graad)
    return v


def _vul_op(a, m, rondes=6):
    """Vult de lege texels rond de eilanden met hun buren, zodat mipmaps geen zwarte randen geven."""
    a = a.copy()
    m = m.astype(np.float32)
    for i in range(rondes):
        s = 1.5 * (2 ** i)
        t, n = _vervaag_masker(a, m > 0.5, s)
        leeg = m < 0.5
        a[leeg] = t[leeg]
        m = np.maximum(m, (n > 0.02).astype(np.float32))
    return a


def _naar_srgb(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def _naar_lineair(x):
    return np.where(x <= 0.04045, x / 12.92, ((x + 0.055) / 1.055) ** 2.4)


def _bewaar(pad, a, formaat="PNG"):
    """a: (h, w, 3 of 4) in 0..1, al gecodeerd: wordt zonder kleuromzetting geschreven. Rij 0 = onder."""
    h, w = a.shape[:2]
    if a.shape[2] == 3:
        a = np.concatenate([a, np.ones((h, w, 1), dtype=np.float32)], axis=2)
    im = bpy.data.images.new(os.path.basename(pad), w, h, alpha=True)
    im.colorspace_settings.name = "Non-Color"
    im.pixels.foreach_set(np.ascontiguousarray(np.clip(a, 0, 1), dtype=np.float32).ravel())
    im.filepath_raw = pad
    im.file_format = formaat
    im.save()
    bpy.data.images.remove(im)


def _effen_klein(a, vol=None):
    """Een beeld waarin niets te zien is (vlakke verf, papier) op 8 x 8 pixels: op ware grootte kost het de telefoon evenveel
    geheugen als een beeld vol reliëf. vol: welke pixels meetellen; de lege hoeken van een vel zijn nooit te zien."""
    b = a.reshape(-1, a.shape[2]) if vol is None else a[vol]
    if not len(b) or (b.max(axis=0) - b.min(axis=0)).max() > 1.01 / 255:
        return a
    return np.broadcast_to(b.mean(axis=0, dtype=np.float64).astype(np.float32), (8, 8, a.shape[2]))


def _pow2(n, lo, hi):
    p = 2 ** int(round(math.log2(max(1, n))))
    return int(min(hi, max(lo, p)))


# ---------------------------------------------------------------- de zon als lamp

def _wereld_sky():
    w = bpy.context.scene.world
    return next((n for n in w.node_tree.nodes if n.type == "TEX_SKY"), None), next(n for n in w.node_tree.nodes if n.type == "BACKGROUND")


def _bak_vlak(scene, normaal, px=8, samples=64, passen=("DIRECT",)):
    """Bakt het licht op een klein vlak hoog boven alles, gericht naar 'normaal'. Geeft het gemiddelde (r, g, b)."""
    me = bpy.data.meshes.new("meetvlak")
    n = Vector(normaal).normalized()
    t = n.orthogonal().normalized()
    b = n.cross(t)
    c = Vector((0, 0, 400))
    me.from_pydata([c - t - b, c + t - b, c + t + b, c - t + b], [], [(0, 1, 2, 3)])
    me.uv_layers.new(name="UVMap")
    ob = bpy.data.objects.new("meetvlak", me)
    scene.collection.objects.link(ob)
    m = bpy.data.materials.new("meetwit")
    m.use_nodes = True
    bsdf = next(x for x in m.node_tree.nodes if x.type == "BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value = (1, 1, 1, 1)
    bsdf.inputs["Roughness"].default_value = 1.0
    im = bpy.data.images.new("meet", px, px, float_buffer=True)
    im.colorspace_settings.name = "Linear Rec.709"
    knoop = m.node_tree.nodes.new("ShaderNodeTexImage")
    knoop.image = im
    m.node_tree.nodes.active = knoop
    me.materials.append(m)
    _kies(ob)
    oud = scene.cycles.samples
    scene.cycles.samples = samples
    bpy.ops.object.bake(type="DIFFUSE", pass_filter=set(passen), margin=0, use_clear=True)
    scene.cycles.samples = oud
    a = np.empty(px * px * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    gem = a.reshape(-1, 4)[:, :3].mean(axis=0)
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    bpy.data.materials.remove(m)
    bpy.data.images.remove(im)
    return gem


def zon_als_lamp(scene, licht):
    """Vervangt de zonneschijf van het hemelmodel door een zonnelamp met dezelfde sterkte en kleur.
    Gemeten: het verschil in direct licht op een vlak naar de zon, met en zonder zonneschijf.
    Daarna kan de zon apart worden gehouden: de kijker tekent haar zelf."""
    az = math.radians(licht["zon_azimut_graden"])
    el = math.radians(licht["zon_hoogte_graden"])
    naar_zon = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    sky, bg = _wereld_sky()
    lamp_ob = bpy.data.objects["zon"]
    lamp = lamp_ob.data
    if sky is not None and getattr(sky, "sun_disc", False):
        lamp.energy = 0.0
        met = _bak_vlak(scene, naar_zon)
        sky.sun_disc = False
        zonder = _bak_vlak(scene, naar_zon)
        verschil = np.maximum(met - zonder, 0)
    else:
        lamp_ob.hide_render = True
        zonder = _bak_vlak(scene, naar_zon)
        lamp_ob.hide_render = False
        met = _bak_vlak(scene, naar_zon)
        verschil = np.maximum(met - zonder, 0)
    # wat geeft een lamp van sterkte 1 (wit) op hetzelfde vlak?
    oud = bg.inputs[1].default_value
    bg.inputs[1].default_value = 0.0
    lamp.energy, lamp.color = 1.0, (1, 1, 1)
    een = float(_bak_vlak(scene, naar_zon)[0])
    bg.inputs[1].default_value = oud
    sterkte = verschil / max(een, 1e-6)          # W/m2 per kanaal
    s = float(sterkte.max())
    lamp.energy = s
    lamp.color = tuple(float(x) for x in sterkte / max(s, 1e-6))
    lamp.angle = math.radians(licht.get("zon_zachtheid_graden", 1.0))
    # het licht van de hemel op een open, liggend vlak: daarmee maakt de kijker een bewolkte lucht
    lamp_ob.hide_render = True
    hemel = _bak_vlak(scene, (0, 0, 1), samples=256)
    lamp_ob.hide_render = False
    _log(f"zon als lamp: {s:.2f} W/m2, kleur {tuple(round(float(x), 3) for x in lamp.color)}, één eenheid = {een:.4f}")
    _log(f"hemel op een liggend vlak: {[round(float(x) / een, 3) for x in hemel]} (in de eenheid van de zon)")
    return {"sterkte": s, "kleur": [float(x) for x in lamp.color], "naar_zon": list(naar_zon), "eenheid": een,
            "hemel_vlak": [float(x) / een for x in hemel]}


class AlleenZon:
    """Zolang dit blok loopt is de zonnelamp de enige lichtbron: de hemel zwart en de gloed van materialen
    (matglas, wijzerplaten, lampenkappen) uit. Voor de laag met het weerkaatste zonlicht."""

    def __enter__(self):
        _, self.bg = _wereld_sky()
        self.sterkte = self.bg.inputs[1].default_value
        self.bg.inputs[1].default_value = 0.0
        self.oud = []
        for mat in bpy.data.materials:
            b = _principled(mat)
            if b is None:
                continue
            inv = b.inputs["Emission Strength"]
            bron = inv.links[0].from_socket if inv.is_linked else None
            if bron is None and inv.default_value == 0:
                continue
            self.oud.append((mat, inv, bron, inv.default_value))
            if bron is not None:
                mat.node_tree.links.remove(inv.links[0])
            inv.default_value = 0.0
        return self

    def __exit__(self, *fout):
        self.bg.inputs[1].default_value = self.sterkte
        for mat, inv, bron, waarde in self.oud:
            inv.default_value = waarde
            if bron is not None:
                mat.node_tree.links.new(bron, inv)


class Verborgen:
    """Zolang dit blok loopt ziet Cycles niets van de scène, alleen wat er in het blok bij komt."""

    def __init__(self, scene):
        self.obs = [o for o in scene.objects if not o.hide_render]

    def __enter__(self):
        for o in self.obs:
            o.hide_render = True

    def __exit__(self, *fout):
        for o in self.obs:
            o.hide_render = False


# ---------------------------------------------------------------- verdelen in groepen

def _kies(ob):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def _knip(me, grens, ver_y=None):
    x0, x1, y0, y1 = grens
    bm = bmesh.new()
    bm.from_mesh(me)
    for (co, no) in (((x0, 0, 0), (-1, 0, 0)), ((x1, 0, 0), (1, 0, 0)), ((0, y0, 0), (0, -1, 0)), ((0, y1, 0), (0, 1, 0))):
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, clear_outer=True, clear_inner=False)
    if ver_y is not None:                       # alleen een naad: daarachter krijgt de lichtkaart minder pixels per meter
        bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(0, ver_y, 0), plane_no=(0, 1, 0))
    bm.to_mesh(me)
    bm.free()


def verdeel(buiten, binnen, cfg, g):
    """Snijdt alle bouwdelen in groepen (zone, materiaal, soort). soort: lm (lichtkaart), vc (licht per
    hoekpunt) of glas. Elke groep wordt één object; de betrouwbaarheid gaat mee als attribuut _betr."""
    lc = cfg["licht"]
    glas = set(cfg["glas"]["materialen"])
    weg = set(cfg["weglaten"]["binnen"])
    stoffen = {"binnen": set(cfg["weglaten"].get("stoffen_binnen", []))}
    stukken = {}       # sleutel -> [objecten]
    bronnen = [("buiten", n, o) for n, o in buiten.items()] + [("binnen", n, o) for n, o in binnen.items() if n.split(".")[0] not in weg]
    vooraf = cfg.get("inklap_vol", {})
    mallen = {}
    # Een materiaal met een eigen beeld ([uniek]) leest dat op de plaatsen van de lichtkaart. Ook zijn smalle vlakken horen dus daarop; zonder die
    # plaatsen kregen de drempels in de hal en de randen van de leien op de luifel een willekeurig stukje van het beeld.
    uniek = {m.name for m in bpy.data.materials if any(fnmatch.fnmatch(m.name, k) for k in cfg.get("uniek", {}))}
    leeg = bpy.data.meshes.new("leeg")
    for zone, naam, ob in bronnen:
        basis = naam.split(".")[0]
        if basis in vooraf:
            # één keer per gedeeld gaas inklappen; alle afdrukken krijgen dezelfde vereenvoudiging
            if ob.data.name not in mallen:
                tmp = bpy.data.objects.new("_mal", ob.data.copy())
                bpy.context.scene.collection.objects.link(tmp)
                _kies(tmp)
                mod = tmp.modifiers.new("vooraf", "DECIMATE")
                mod.ratio = vooraf[basis]
                bpy.ops.object.modifier_apply(modifier=mod.name)
                mallen[ob.data.name] = tmp.data
                bpy.data.objects.remove(tmp)
            me = mallen[ob.data.name].copy()
        else:
            me = ob.data.copy()
        me.transform(ob.matrix_world)
        if naam in ("plein", "stoffering") and "plein" in cfg:
            _knip(me, cfg["plein"]["grens_m"], cfg["plein"]["ver_vanaf_y_m"])
        code = BETR_CODE.get(ob.get("betrouwbaarheid", "omgeving"), 3.0)
        at = me.attributes.new("_betr", "FLOAT", "POINT")
        at.data.foreach_set("value", np.full(len(me.vertices), code, dtype=np.float32))
        if basis == "perronzijde":
            me.attributes.new("_grof", "INT", "FACE").data.foreach_set("value", np.ones(len(me.polygons), dtype=np.int32))
        bm = bmesh.new()
        bm.from_mesh(me)
        namen = [m.name if m else "-" for m in me.materials]
        smal = lc.get("lm_min_breedte_perron_m", lc["lm_min_breedte_m"]) if basis == "perronzijde" else lc["lm_min_breedte_m"]
        # Bewaar fijn snijwerk apart. De punten zijn bij de afdruk al met de juiste afstand gelast.
        ornament = ob.get("ornament")
        plek = ob.get("ornament_plek")
        sleutels = {}
        for f in bm.faces:
            mat = namen[f.material_index]
            if mat in stoffen.get(zone, ()):
                continue
            if mat in glas:
                soort = "glas"
            elif ornament:
                soort = "vc"       # ook de vlakke sneden, zodat het ornament één doorlopend gaas blijft
            else:
                opp = f.calc_area()
                lang = max((e.calc_length() for e in f.edges), default=0.0)
                breed = opp / lang if lang > 0 else 0.0
                smalst = lc.get("lm_min_breedte_per_materiaal_m", {}).get(mat, smal)
                soort = "lm" if (opp >= lc["lm_min_opp_m2"] and breed >= smalst) or (mat in uniek and opp > 0) else "vc"
            sleutels.setdefault((zone, mat, soort, ornament, plek), []).append(f.index)
        for sleutel, idx in sleutels.items():
            houd = set(idx)
            b2 = bm.copy()
            b2.faces.ensure_lookup_table()
            bmesh.ops.delete(b2, geom=[f for f in b2.faces if f.index not in houd], context="FACES")
            m2 = bpy.data.meshes.new(f"{sleutel[0]}_{sleutel[1]}_{sleutel[2]}_{naam}")
            b2.to_mesh(m2)
            b2.free()
            for m in me.materials:
                m2.materials.append(m)
            o2 = bpy.data.objects.new(m2.name, m2)
            bpy.context.scene.collection.objects.link(o2)
            stukken.setdefault(sleutel, []).append(o2)
        bm.free()
        bpy.data.meshes.remove(me)
        gaas, ob.data = ob.data, leeg       # het deel zit nu in de groepen; bleef zijn eigen gaas staan, dan stond het hele gebouw dubbel in het geheugen
        if gaas.users == 0:
            bpy.data.meshes.remove(gaas)
        ob.hide_render = True
        ob.hide_viewport = True
    groepen = {}
    for (zone, mat, soort, ornament, plek), obs in stukken.items():
        for o in bpy.context.view_layer.objects:
            o.select_set(False)
        for o in obs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        if len(obs) > 1:
            bpy.ops.object.join()
        ob = bpy.context.view_layer.objects.active
        deel = f"_{plek}" if plek else ""
        naam = f"{zone}_{mat}_{ornament}{deel}_{soort}" if ornament else f"{zone}_{mat}_{soort}"
        ob.name = naam
        ob.data.name = naam
        # alleen het eigen materiaal houden
        me = ob.data
        m = bpy.data.materials[mat] if mat in bpy.data.materials else None
        me.materials.clear()
        if m is not None:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), dtype=np.int32))
        if not ornament:
            bm = bmesh.new()
            bm.from_mesh(me)
            bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0004)
            bm.to_mesh(me)
            bm.free()
        me.shade_smooth()
        try:
            me.set_sharp_from_angle(angle=math.radians(32))
        except Exception:
            pass
        me.update()
        groepen[naam] = {"naam": naam, "zone": zone, "mat": mat, "soort": soort, "ob": ob}
        if ornament:
            groepen[naam]["ornament"] = ornament
            if plek:
                groepen[naam]["ornament_plek"] = plek
            pad = os.path.join(os.path.dirname(__file__), "..", "ornamenten", ornament + ".toml")
            with open(pad, "rb") as f:
                groepen[naam]["standpunt"] = tomllib.load(f)["station"]
    wijzers_los(groepen, g)
    for gr in sorted(groepen.values(), key=lambda x: x["naam"]):
        me = gr["ob"].data
        _log(f"groep {gr['naam']}: {sum(len(p.vertices) - 2 for p in me.polygons)} driehoeken, {sum(p.area for p in me.polygons):.0f} m2")
    return groepen


# De klok op de pleinluifel (uurwerk.luifelklok, uurwerk.wijzers): de wijzers liggen als vlakke platen voor
# de wijzerplaat, op vaste diepten in het stelsel van de klok (diepte naar het plein toe, vanaf het hart):
# de witte schijf op 0,087 m, de uurwijzer op 0,123 m, de minuutwijzer op 0,140 m, het koperen hart
# van elke wijzer 1 mm daarvoor. Die maten komen uit uurwerk.py; verandert dat, pas ze hier aan.
KLOK_WIT, KLOK_WIJZER, KLOK_STAP, KLOK_KOPER = 0.087, 0.123, 0.017, 0.001


def wijzers_los(groepen, g):
    """Haalt de twee wijzers van de luifelklok uit hun groepen en maakt er elk een eigen object van, met
    de oorsprong in het hart van de klok, zodat de kijker ze kan laten draaien."""
    l = next((d for d in g.get("bouwdeel", []) if d["naam"] == "luifel"), None)
    if not l or "klok_straal_m" not in l:
        return
    r, cz = l["klok_straal_m"], l["klok_hoogte_m"]

    def vlakken(gr):
        bm = bmesh.new()
        bm.from_mesh(gr["ob"].data)
        bm.faces.ensure_lookup_table()
        return bm

    # het hart en het vlak van de klok uit de witte schijf (naar het plein gericht, op klokhoogte)
    xs, ys = [], []
    for gr in [x for x in groepen.values() if x["zone"] == "buiten" and x["mat"] == "wijzerplaat_wit"]:
        bm = vlakken(gr)
        for f in bm.faces:
            c = f.calc_center_median()
            if abs(f.normal.y) > 0.9 and abs(c.z - cz) < r * 1.05 and abs(c.x) < 3.0:
                for v in f.verts:
                    xs.append(v.co.x)
                    ys.append(v.co.y)
        bm.free()
    if not xs:
        _log("klok: geen witte schijf gevonden; de wijzers blijven vast")
        return
    cx = (min(xs) + max(xs)) / 2
    y0 = float(np.median(ys)) + KLOK_WIT         # het hart van het stelsel van de klok
    nieuw = {}
    for gr in [x for x in list(groepen.values()) if x["zone"] == "buiten" and x["mat"] in ("wijzerplaat", "uurkoper")]:
        bm = vlakken(gr)
        rollen = {}
        for f in bm.faces:
            c = f.calc_center_median()
            if abs(f.normal.y) < 0.9 or math.hypot(c.x - cx, c.z - cz) > r * 0.95:
                continue
            diepte = y0 - c.y
            for k, rol in enumerate(("uur", "minuut")):
                h = KLOK_WIJZER + k * KLOK_STAP + (KLOK_KOPER if gr["mat"] == "uurkoper" else 0.0)
                if abs(diepte - h) < 0.0025:
                    rollen.setdefault(rol, set()).add(f.index)
        for rol, idx in rollen.items():
            b2 = bm.copy()
            b2.faces.ensure_lookup_table()
            bmesh.ops.delete(b2, geom=[f for f in b2.faces if f.index not in idx], context="FACES")
            naam = f"buiten_{gr['mat']}_wijzer_{rol}"
            m2 = bpy.data.meshes.new(naam)
            b2.to_mesh(m2)
            b2.free()
            for m in gr["ob"].data.materials:
                m2.materials.append(m)
            draaipunt = Vector((cx, y0 - KLOK_WIJZER, cz))
            m2.transform(Matrix.Translation(-draaipunt))
            o2 = bpy.data.objects.new(naam, m2)
            o2.location = draaipunt
            bpy.context.scene.collection.objects.link(o2)
            stand = l["klok_uren"] + l["klok_minuten"] / 60 if rol == "uur" else l["klok_minuten"] / 5
            nieuw[naam] = {"naam": naam, "zone": "buiten", "mat": gr["mat"], "soort": "vc", "ob": o2,
                           "wijzer": {"rol": rol, "stand_uur": stand, "draaipunt": _naar_three(tuple(draaipunt)),
                                      "as": _naar_three((0.0, -1.0, 0.0))}}
        # uit de oude groep halen
        alle = set().union(*rollen.values()) if rollen else set()
        if alle:
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index in alle], context="FACES")
            bm.to_mesh(gr["ob"].data)
            gr["ob"].data.update()
        bm.free()
    groepen.update(nieuw)
    _log(f"klok: hart x {cx:.3f} m, z {cz:.2f} m; wijzers los: {sorted(nieuw)}")


# ---------------------------------------------------------------- UV's

PLAT = 0.7     # |nz| daarboven: vlak ligt (vloer, dakvlak plat): u = x, v = y


def detail_uv(gr, coord):
    """UV-laag 'Detail' in meters, zoals de procedurele materialen hun patroon leggen: u = x + y, v = z
    (gevels, ook schuine daken), of u = x, v = y (wat plat ligt). Voor 'patroon': het verband om de vorm; voor
    'steen': de laag van de bestrating (omgeving/bestrating.py); voor 'langs': u = x, ook op een boog. Buiten, op
    een vlak dat schuin op de assen staat, loopt u langs het vlak zelf, precies als in materialen._gevelcoord."""
    me = gr["ob"].data
    n = len(me.loops)
    if n == 0:
        return
    laag = me.uv_layers.get("Detail") or me.uv_layers.new(name="Detail")
    if coord == "steen" and "Steen" in me.uv_layers:
        # de bestrating heeft haar eigen laag: meters langs de rij en van rij naar rij, per vak gedraaid
        uv = np.empty(n * 2, dtype=np.float32)
        me.uv_layers["Steen"].data.foreach_get("uv", uv)
        me.uv_layers["Detail"].data.foreach_set("uv", uv)
        return
    if coord == "patroon" and "Patroon" in me.attributes:
        # het verband in meters, precies zoals materialen.baksteen het legt
        co = np.empty(n * 3, dtype=np.float32)
        me.attributes["Patroon"].data.foreach_get("vector", co)
        co = co.reshape(-1, 3)
        laag.data.foreach_set("uv", np.ascontiguousarray(co[:, :2] * VERBAND_M + (STEEN_M[0] / 2, 0.0), dtype=np.float32).ravel())
        if gr["soort"] == "vc":
            # De hoekpunten liggen op de voegen. Voor de kleur per punt schuift het verband een kwart steen en een halve laag
            # op, anders krijgt elk punt de kleur van de voeg en wordt de steen ertussen veel te bleek.
            co[:, :2] += (0.25 / VERBAND_STENEN, 0.5 / VERBAND_LAGEN)
            me.attributes["Patroon"].data.foreach_set("vector", np.ascontiguousarray(co).ravel())
        return
    vi = np.empty(n, dtype=np.int32)
    me.loops.foreach_get("vertex_index", vi)
    pos = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get("co", pos)
    pos = pos.reshape(-1, 3)[vi]
    pn = np.empty(len(me.polygons) * 3, dtype=np.float32)
    me.polygons.foreach_get("normal", pn)
    pn = pn.reshape(-1, 3)
    start = np.empty(len(me.polygons), dtype=np.int32)
    tot = np.empty(len(me.polygons), dtype=np.int32)
    me.polygons.foreach_get("loop_start", start)
    me.polygons.foreach_get("loop_total", tot)
    nz = np.repeat(np.abs(pn[:, 2]), tot)
    plat = nz > PLAT
    uv = np.empty((n, 2), dtype=np.float32)
    nx, ny = np.repeat(pn[:, 0], tot), np.repeat(pn[:, 1], tot)
    schuin = pos[:, 0] * np.abs(ny) - pos[:, 1] * np.abs(nx) * np.sign(nx * ny)
    langs = np.where((np.abs(nx * ny) > 0.05) & (gr["zone"] == "buiten"), schuin, pos[:, 0] + pos[:, 1])
    # 'langs': het patroon hangt alleen aan x, zoals de golven van de perronkap, hoe steil het vlak ook ligt
    uv[:, 0] = pos[:, 0] if coord == "langs" else np.where(plat, pos[:, 0], langs)
    uv[:, 1] = np.where(plat, pos[:, 1], pos[:, 2])
    if gr.get("mat") == "ruitjes" and gr["zone"] == "binnen":
        # Dezelfde aanzet als op de pleinwand in Blender. Verplaats kleur en voeg samen.
        strook = ((np.abs(pos[:, 1] - makkum.STROOK_Y) < makkum.SPELING) &
                  (pos[:, 0] > makkum.STROOK_LINKS) & (pos[:, 0] < makkum.STROOK_RECHTS))
        uv[strook, 0] += makkum.STROOK_DU
        # Vanaf de hal steeds dezelfde leesrichting. Keer alleen verticale
        # tegelvlakken om. De tegelharten en de voegmaat blijven op hun plaats.
        keer = (ny > .5) | (nx < -.5)
        uv[keer, 0] = makkum.KEER_U - uv[keer, 0]
    laag.data.foreach_set("uv", uv.ravel())


def glas_uv(gr):
    """Het patroon van het glas-in-lood: buiten de laag 'Ruit', binnen het attribuut 'Patroon'."""
    me = gr["ob"].data
    if "Ruit" in me.uv_layers:
        uv = np.empty(len(me.loops) * 2, dtype=np.float32)
        me.uv_layers["Ruit"].data.foreach_get("uv", uv)
    elif "Patroon" in me.attributes:
        co = np.empty(len(me.loops) * 3, dtype=np.float32)
        me.attributes["Patroon"].data.foreach_get("vector", co)
        uv = np.ascontiguousarray(co.reshape(-1, 3)[:, :2]).ravel()
    else:
        detail_uv(gr, "gevel")
        return
    laag = me.uv_layers.get("Detail") or me.uv_layers.new(name="Detail")
    laag.data.foreach_set("uv", uv)


def vlak_uv(gr, px):
    """Voor één plat vlak: de lichtkaart-UV recht van boven (de tegelvloer), of recht van voren als het vlak
    staat (de papieren van het plaatskaartenbureau). De hele kaart is gevuld."""
    me = gr["ob"].data
    vi = np.empty(len(me.loops), dtype=np.int32)
    me.loops.foreach_get("vertex_index", vi)
    pos = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get("co", pos)
    pos = pos.reshape(-1, 3)[vi]
    normaal = sum((p.normal * p.area for p in me.polygons), Vector()).normalized()
    if abs(normaal.z) < 0.5:
        opzij = Vector((0, 0, 1)).cross(normaal).normalized()
        pos = np.stack([pos @ np.array(opzij, dtype=np.float32), pos[:, 2]], axis=1)
    lo, hi = pos[:, :2].min(axis=0), pos[:, :2].max(axis=0)
    rand = 4.0 / px
    uv = rand + (pos[:, :2] - lo) / np.maximum(hi - lo, 1e-6) * (1 - 2 * rand)
    laag = me.uv_layers.get("LM") or me.uv_layers.new(name="LM")
    laag.data.foreach_set("uv", np.ascontiguousarray(uv, dtype=np.float32).ravel())
    gr["lm_px"] = px
    return px


def _beeld_past(ob, deel=0.8):
    """Heeft bijna elk vlak een eigen plek op het vel? Een groep krijgt de laag al als één onderdeel hem heeft, zoals de omlijsting van een
    schildering. Dan stond de rest van het hout van de hal (het plafond van het portaal, 116 van de 128 m2) op één punt van de lichtkaart."""
    me = ob.data
    me.calc_loop_triangles()
    lus, opp = np.empty(len(me.loop_triangles) * 3, dtype=np.int32), np.empty(len(me.loop_triangles), dtype=np.float32)
    me.loop_triangles.foreach_get("loops", lus)
    me.loop_triangles.foreach_get("area", opp)
    uv = np.empty(len(me.loops) * 2, dtype=np.float32)
    me.uv_layers["Beeld"].data.foreach_get("uv", uv)
    a, b, c = uv.reshape(-1, 2)[lus.reshape(-1, 3)].transpose(1, 0, 2)
    vak = np.abs((b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])) / 2
    op_vel = (vak > 1e-9) & (np.minimum(np.minimum(a, b), c).min(axis=1) > -0.01) & (np.maximum(np.maximum(a, b), c).max(axis=1) < 1.01)
    return opp[op_vel].sum() >= deel * opp.sum()


def beeld_uv(gr, px):
    """De indeling van het vel (three_beelden) is meteen die van de lichtkaart: elke plek heeft er een eigen vak op."""
    me = gr["ob"].data
    uv = np.empty(len(me.loops) * 2, dtype=np.float32)
    me.uv_layers["Beeld"].data.foreach_get("uv", uv)
    laag = me.uv_layers.get("LM") or me.uv_layers.new(name="LM")
    laag.data.foreach_set("uv", uv)
    gr["lm_px"] = px
    return px


STROOK_M, STROOK_BREED_M = 40.0, 1.5       # stroken die langer zijn dan het eerste en smaller dan het tweede


def _knip_stroken(me):
    """Deelt vlakken die lang en smal zijn elke STROOK_M meter: een gootlijst van het middenperron is 336 m uit één stuk,
    en het langste stuk bepaalt de schaal van de hele lichtkaart. De vorm verandert niet."""
    bm = bmesh.new()
    bm.from_mesh(me)
    geknipt = False
    for as_ in (0, 1):
        waarden = [v.co[as_] for v in bm.verts]
        if max(waarden) - min(waarden) <= STROOK_M:
            continue
        for k in range(math.ceil(min(waarden) / STROOK_M), math.floor(max(waarden) / STROOK_M) + 1):
            geom = set()
            for f in bm.faces:
                c = [v.co[as_] for v in f.verts]
                if min(c) < k * STROOK_M - 0.01 and max(c) > k * STROOK_M + 0.01:
                    lang = max(e.calc_length() for e in f.edges)
                    if lang > STROOK_M and f.calc_area() / lang < STROOK_BREED_M:
                        geom |= {f, *f.edges, *f.verts}
            if geom:
                plek, richting = [0, 0, 0], [0, 0, 0]
                plek[as_], richting[as_] = k * STROOK_M, 1
                bmesh.ops.bisect_plane(bm, geom=list(geom), plane_co=plek, plane_no=richting)
                geknipt = True
    if geknipt:
        bm.to_mesh(me)
        me.update()
    bm.free()


def _deel_eilanden(me):
    """Legt smalle vlakken per vak van STROOK_M meter los van elkaar op de kaart: een keten van stukken van 10 m
    wordt anders één eiland van honderden meters. Alleen de kaart verandert, niet het model."""
    n = len(me.polygons)
    midden, opp = np.empty(n * 3, dtype=np.float32), np.empty(n, dtype=np.float32)
    start, tal = np.empty(n, dtype=np.int64), np.empty(n, dtype=np.int64)
    me.polygons.foreach_get("center", midden)
    me.polygons.foreach_get("area", opp)
    me.polygons.foreach_get("loop_start", start)
    me.polygons.foreach_get("loop_total", tal)
    ry = np.empty(len(me.loops), dtype=np.int64)
    me.loops.foreach_get("edge_index", ry)
    ev = np.empty(len(me.edges) * 2, dtype=np.int64)
    me.edges.foreach_get("vertices", ev)
    pos = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get("co", pos)
    pos, ev = pos.reshape(-1, 3), ev.reshape(-1, 2)
    lengte = np.linalg.norm(pos[ev[:, 0]] - pos[ev[:, 1]], axis=1)[ry]
    smal = opp / np.maximum(np.maximum.reduceat(lengte, start), 1e-6) < STROOK_BREED_M
    vak = np.floor(midden.reshape(-1, 3)[:, :2] / STROOK_M)
    vak = (vak - vak.min(axis=0)) * smal[:, None]
    laag = me.uv_layers["LM"]
    uv = np.empty(len(me.loops) * 2, dtype=np.float32)
    laag.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2) + 2.0 * np.repeat(vak, tal, axis=0).astype(np.float32)
    laag.data.foreach_set("uv", uv.ravel())


def _krimp_ver(me, ver_y, deel):
    """Wat achter ver_y ligt krijgt deel zoveel pixels per meter: eigen eilanden, op schaal, ver van de rest. Dat is de
    verre helft van het plein, waar het licht vlak is."""
    n = len(me.polygons)
    midden, tal = np.empty(n * 3, dtype=np.float32), np.empty(n, dtype=np.int64)
    me.polygons.foreach_get("center", midden)
    me.polygons.foreach_get("loop_total", tal)
    ver = midden.reshape(-1, 3)[:, 1] < ver_y
    if ver.any():
        laag = me.uv_layers["LM"]
        uv = np.empty(len(me.loops) * 2, dtype=np.float32)
        laag.data.foreach_get("uv", uv)
        uv = uv.reshape(-1, 2)
        lus = np.repeat(ver, tal)                 # de lussen van een gaas staan op volgorde van de vlakken
        uv[lus] = uv[lus] * deel + 500.0
        laag.data.foreach_set("uv", uv.ravel())


def lm_uv(gr, px_per_m, lo, hi, deel=True, ver=None, grof=1.0):
    """UV-laag 'LM' voor de lichtkaart; geeft de grootte van de kaart in pixels. deel=False voor vloeren: die blijven heel.
    ver: (y, deel) voor het verre stuk van het plein, zie _krimp_ver. grof verkleint de vlakken van de perronzijde (attribuut
    _grof): die delen hun kaart met de pleingevels, die hun scherpte houden."""
    ob = gr["ob"]
    me = ob.data
    if deel:
        _knip_stroken(me)
    ruw = np.zeros(len(me.polygons), dtype=np.int32)
    if grof < 1.0 and "_grof" in me.attributes:
        me.attributes["_grof"].data.foreach_get("value", ruw)
    opp = sum(p.area * (grof * grof if d else 1.0) * (ver[1] ** 2 if ver and p.center.y < ver[0] else 1.0) for p, d in zip(me.polygons, ruw))
    px = _pow2(math.sqrt(opp / 0.55) * px_per_m, lo, hi)
    laag = me.uv_layers.get("LM") or me.uv_layers.new(name="LM")
    me.uv_layers.active = laag
    _kies(ob)
    marge = min(0.02, 3.0 / px)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    if deel:
        _deel_eilanden(ob.data)
    if ver:
        _krimp_ver(ob.data, *ver)
    if ruw.any():
        tot = np.empty(len(ob.data.polygons), dtype=np.int32)
        ob.data.polygons.foreach_get("loop_total", tot)
        uv = np.empty(len(ob.data.loops) * 2, dtype=np.float32)
        ob.data.uv_layers["LM"].data.foreach_get("uv", uv)
        uv[np.repeat(np.repeat(ruw, tot) > 0, 2)] *= grof
        ob.data.uv_layers["LM"].data.foreach_set("uv", uv)
    heel = np.empty(len(ob.data.loops) * 2, dtype=np.float32)
    ob.data.uv_layers["LM"].data.foreach_get("uv", heel)
    bpy.ops.object.mode_set(mode="EDIT")

    def pak(marge):
        # AABB: elk eiland als rechthoek. CONCAVE zoekt de precieze vorm en deed daar bij kleine kaarten tot een
        # minuut per groep over (messing, 28 driehoeken: 61 s), zonder de kaart merkbaar voller te krijgen.
        bpy.ops.uv.select_all(action="SELECT")
        try:
            bpy.ops.uv.pack_islands(rotate=True, rotate_method="AXIS_ALIGNED", scale=True, margin_method="FRACTION", margin=marge, shape_method="AABB")
        except TypeError:
            bpy.ops.uv.pack_islands(margin=marge)

    pak(marge)
    # Veel kleine eilanden (lijsten, profielen) hebben elk een marge van 3 texels nodig; dan krimpen ze en
    # blijft het grootste deel van de kaart leeg (natuursteen buiten: 2%). Dan de kaart groter en de marge
    # naar verhouding kleiner, tot ongeveer een zesde gevuld is of tot er genoeg texels per meter zijn.
    for _ in range(3):
        bpy.ops.object.mode_set(mode="OBJECT")
        dekking = _uv_dekking(ob.data)
        if dekking >= 0.16 or px >= hi or math.sqrt(dekking / max(opp, 1e-6)) * px >= px_per_m:
            break
        px = min(hi, px * 2)
        marge = min(0.02, 3.0 / px)
        # Opnieuw vanaf de uitgevouwen maten: passen de marges niet op de kaart, dan krimpt Blender alle eilanden tot
        # nul (de kozijnen, 1000 eilanden op 256 px) en vanaf nul maakt een volgende poging ze niet meer groter.
        ob.data.uv_layers["LM"].data.foreach_set("uv", heel)
        bpy.ops.object.mode_set(mode="EDIT")
        pak(marge)
    bpy.ops.object.mode_set(mode="OBJECT")
    gr["lm_px"] = px
    gr["uv_dekking"] = _uv_dekking(ob.data)
    return px


def _uv_dekking(me):
    """Welk deel van de UV-ruimte de eilanden beslaan. (De laag opnieuw opzoeken: na de bewerkmodus is
    een eerder opgehaalde verwijzing niet meer geldig.)"""
    laag = me.uv_layers["LM"]
    uv = np.empty(len(me.loops) * 2, dtype=np.float32)
    laag.data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 2)
    start = np.empty(len(me.polygons), dtype=np.int64)
    tal = np.empty(len(me.polygons), dtype=np.int64)
    me.polygons.foreach_get("loop_start", start)
    me.polygons.foreach_get("loop_total", tal)
    opp = 0.0
    for k in np.unique(tal):
        sel = start[tal == k]
        idx = sel[:, None] + np.arange(k)[None, :]
        p = uv[idx]                                   # (n, k, 2)
        x, y = p[..., 0], p[..., 1]
        opp += float(np.abs(np.sum(x * np.roll(y, -1, axis=1) - np.roll(x, -1, axis=1) * y, axis=1)).sum() / 2)
    return opp


# ---------------------------------------------------------------- bakken

def _pixels(im, px):
    a = np.empty(px * px * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    return np.nan_to_num(a.reshape(px, px, 4), nan=0.0, posinf=0.0, neginf=0.0)


class Bakker:
    """Houdt per materiaal een beeldknoop als bakdoel bij."""

    def __init__(self, scene):
        self.scene = scene
        self.knopen = {}

    def doel(self, mat, im):
        if mat.name not in self.knopen:
            n = mat.node_tree.nodes.new("ShaderNodeTexImage")
            n.name = "THREE_DOEL"
            self.knopen[mat.name] = n
        n = self.knopen[mat.name]
        n.image = im
        for o in mat.node_tree.nodes:
            o.select = False
        n.select = True
        mat.node_tree.nodes.active = n

    @staticmethod
    def _bak(kw, kleuren):
        """Bakt. kleuren() geeft daarna een voor een de gebakken tabellen. Valt de videokaart tijdens het bakken uit, dan staat
        dat alleen in het log van Blender en is alles zonder foutmelding zwart: dan nog eens."""
        for poging in range(3):
            bpy.ops.object.bake(**kw)
            if kw.get("pass_filter") != {"COLOR"} or any(a[..., :3].any() for a in kleuren()):
                return
            _log(f"LET OP: de gebakken kleur is helemaal zwart (poging {poging + 1})")
        raise RuntimeError("de gebakken kleur blijft zwart: is er iets met de videokaart?")

    def beeld(self, ob, soort, passen, px, uv, samples, marge=4, alfa=False, normaal=False, ruimte="TANGENT"):
        im = bpy.data.images.new("three_bak", px, px, alpha=alfa, float_buffer=True)
        im.colorspace_settings.name = "Non-Color" if normaal else "Linear Rec.709"
        if alfa:
            im.pixels.foreach_set(np.zeros(px * px * 4, dtype=np.float32))
        for m in ob.data.materials:
            self.doel(m, im)
        _kies(ob)
        self.scene.cycles.samples = samples
        kw = dict(type=soort, margin=marge, use_clear=not alfa, uv_layer=uv, target="IMAGE_TEXTURES")
        if passen:
            kw["pass_filter"] = set(passen)
        if normaal:
            kw["normal_space"] = ruimte
        self._bak(kw, lambda: [_pixels(im, px)])
        a = _pixels(im, px)
        bpy.data.images.remove(im)
        return a

    @staticmethod
    def laag(me):
        """De kleurlaag voor licht per hoekpunt, gemaakt als hij er nog niet is, en de actieve."""
        at = me.color_attributes.get("THREE_VC") or me.color_attributes.new("THREE_VC", "FLOAT_COLOR", "POINT")
        me.color_attributes.active_color = at
        return at

    def hoekpunten(self, ob, soort, passen, samples):
        me = ob.data
        at = self.laag(me)
        try:
            me.attributes.active_color = at
        except Exception:
            pass
        _kies(ob)
        self.scene.cycles.samples = samples
        kw = dict(type=soort, margin=0, use_clear=True, target="VERTEX_COLORS")
        if passen:
            kw["pass_filter"] = set(passen)

        def lees():
            a = np.empty(len(me.vertices) * 4, dtype=np.float32)
            at.data.foreach_get("color", a)
            return np.nan_to_num(a.reshape(-1, 4), nan=0.0)
        self._bak(kw, lambda: [lees()])
        return lees()

    def beelden(self, ob, delen, soort, passen, samples, marge=2, alfa=False, normaal=False):
        """Als beeld(), maar voor alle groepen van een samengevoegd object in één opdracht: elk materiaal
        heeft zijn eigen kaart. delen: [(naam, materiaal, px)]. Geeft {naam: (px, px, 4)}."""
        ims = {}
        for naam, mat, px in delen:
            im = bpy.data.images.new("three_bak_" + naam, px, px, alpha=alfa, float_buffer=True)
            im.colorspace_settings.name = "Non-Color" if normaal else "Linear Rec.709"
            if alfa:
                im.pixels.foreach_set(np.zeros(px * px * 4, dtype=np.float32))
            self.doel(mat, im)
            ims[naam] = im
        _kies(ob)
        self.scene.cycles.samples = samples
        kw = dict(type=soort, margin=marge, use_clear=not alfa, uv_layer="LM", target="IMAGE_TEXTURES")
        if passen:
            kw["pass_filter"] = set(passen)
        if normaal:
            kw["normal_space"] = "OBJECT"
        self._bak(kw, lambda: (_pixels(ims[naam], px) for naam, mat, px in delen))
        uit = {}
        for naam, mat, px in delen:         # een voor een opgeruimd: samen zijn het gigabytes
            uit[naam] = _pixels(ims[naam], px)
            bpy.data.images.remove(ims[naam])
        return uit

    def opruimen(self):
        for naam, n in self.knopen.items():
            m = bpy.data.materials.get(naam)
            if m:
                m.node_tree.nodes.remove(n)
        self.knopen = {}


# ---------------------------------------------------------------- het licht: samen bakken en bewaren

def _samenvoegen(groepen):
    """Eén object met een kopie van alle groepen, om in één opdracht te bakken: Blender zet de scène dan één
    keer klaar in plaats van bij elke groep (ongeveer een seconde per opdracht). Alle materialen rekenen
    met de plek in de wereld en met benoemde lagen, dus het beeld blijft gelijk. De losse groepen gaan
    zolang uit beeld. Geeft het object en per hoekpunt de groep en het nummer daarin."""
    me0 = bpy.data.meshes.new("three_samen")
    ob = bpy.data.objects.new("three_samen", me0)          # leeg, in de oorsprong: hierin komt alles samen
    bpy.context.scene.collection.objects.link(ob)
    kopie = []
    for i, gr in enumerate(groepen):
        me = gr["ob"].data.copy()
        n = len(me.vertices)
        me.attributes.new("_groep", "INT", "POINT").data.foreach_set("value", np.full(n, i, dtype=np.int32))
        me.attributes.new("_nummer", "INT", "POINT").data.foreach_set("value", np.arange(n, dtype=np.int32))
        o = bpy.data.objects.new("three_deel", me)
        o.matrix_world = gr["ob"].matrix_world.copy()
        bpy.context.scene.collection.objects.link(o)
        kopie.append(o)
        gr["ob"].hide_render = True
    bpy.context.view_layer.update()
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in kopie + [ob]:
        o.select_set(True)
    bpy.context.view_layer.objects.active = ob
    gazen = [o.data for o in kopie]
    bpy.ops.object.join()
    for me in gazen:
        if me.users == 0:
            bpy.data.meshes.remove(me)
    me = ob.data
    if "LM" in me.uv_layers:
        me.uv_layers.active = me.uv_layers["LM"]        # bakken wil een actieve UV-laag
    lees = []
    for naam in ("_groep", "_nummer"):
        a = np.empty(len(me.vertices), dtype=np.int32)
        me.attributes[naam].data.foreach_get("value", a)
        lees.append(a)
    return ob, lees[0], lees[1]


PORTIE = 9_000_000          # hoeken van vlakken (drie miljoen driehoeken) die in één opdracht gebakken worden


def porties(groepen):
    """Verdeelt groepen in porties van hoogstens PORTIE hoeken; een groep die zelf al groter is gaat alleen. Van alles wat in één opdracht
    gebakken wordt staat een kopie in het geheugen (_samenvoegen), en bij het volledige model past het geheel er niet dubbel in."""
    uit, som = [], 0
    for gr in sorted(groepen, key=lambda q: -len(q["ob"].data.loops)):
        n = len(gr["ob"].data.loops)
        if not uit or som + n > PORTIE:
            uit.append([])
            som = 0
        uit[-1].append(gr)
        som += n
    return uit


def bak_licht(scene, bakker, groepen, lc, monsters, lamp, tussen=None, alleen_kleur=False):
    """Bakt kleur en licht van groepen uit één zone en van één soort (lm of vc), elk deel in één opdracht.
    Fase A met de zonnelamp: het weerkaatste licht en de kleur. Fase B zonder: het directe hemellicht.
    Met lichtlagen ([licht] lagen): "zon" is alleen het weerkaatste zonlicht, "hemel" al het licht zonder de
    zon, direct en weerkaatst. Licht telt op, dus samen zijn ze gelijk aan fase A plus fase B.
    Geeft per groep de ruwe bakken; bij lm alleen de bedekte texels (de rest wordt later opgevuld).
    tussen (three_tussen.Tussen): bewaart elke gang meteen, en slaat over wat van een afgebroken bak al klaar is.
    alleen_kleur: niet het licht, alleen de kleur en de ruwheid (voor gereedschap/licht, dat het licht zelf uitrekent)."""
    eerste = groepen[0]
    lm = eerste["soort"] == "lm"
    ob, groep, nummer = _samenvoegen(groepen)
    uit = {gr["naam"]: {} for gr in groepen}
    nat = {gr["naam"] for gr in groepen if gr["mat"] in NAT}
    tijden = []

    def bak(sleutel, soort, passen, samples, **kw):
        tb = time.time()
        oud = tussen and tussen.lees(eerste["soort"], sleutel, list(uit))
        if oud:
            for naam, d in oud.items():
                uit[naam].update(d)
            tijden.append(f"{sleutel} bewaard")
            return
        if lm:
            delen = [(gr["naam"], bpy.data.materials[gr["mat"]], gr["lm_px"]) for gr in groepen]
            for naam, a in bakker.beelden(ob, delen, soort, passen, samples, **kw).items():
                if sleutel == "kleur":
                    uit[naam]["masker"] = a[..., 3] > 0.5
                if sleutel == "ruw" and naam not in nat:
                    continue
                if sleutel == "normaal":
                    a = a * 2 - 1
                uit[naam][sleutel] = a[uit[naam]["masker"]][:, :3].astype(np.float16)
        else:
            a = bakker.hoekpunten(ob, soort, passen, samples)[:, :3].astype(np.float16)
            for i, gr in enumerate(groepen):
                sel = groep == i
                deel = np.empty((len(gr["ob"].data.vertices), 3), dtype=np.float16)
                deel[nummer[sel]] = a[sel]
                uit[gr["naam"]][sleutel] = deel
        tijden.append(f"{sleutel} {time.time() - tb:.0f} s")
        if tussen:
            tussen.schrijf(eerste["soort"], sleutel, list(uit), {n: {k: d[k] for k in (sleutel, *(("masker",) if sleutel == "kleur" else ())) if k in d} for n, d in uit.items()})
            _log(f"bak {eerste['zone']} {eerste['soort']}: {tijden[-1]}, bewaard")

    try:
        lagen = eerste["zone"] in lc.get("lagen", [])
        lamp.hide_render = False
        bak("kleur", "DIFFUSE", ("COLOR",), lc["samples_kleur"], **({"marge": 0, "alfa": True} if lm else {}))
        if alleen_kleur:
            if lm and nat:
                bak("ruw", "ROUGHNESS", None, 1)
            return uit
        if lagen:
            with AlleenZon():
                bak("zon", "DIFFUSE", ("INDIRECT",), monsters(eerste, "indirect"))
        else:
            bak("ind", "DIFFUSE", ("INDIRECT",), monsters(eerste, "indirect"))
        if lm:
            if nat:
                bak("ruw", "ROUGHNESS", None, 1)
            bak("normaal", "NORMAL", None, 1, normaal=True)
        lamp.hide_render = True
        if lagen:
            bak("hemel", "DIFFUSE", ("DIRECT", "INDIRECT"), monsters(eerste, "indirect"))
        else:
            bak("dir", "DIFFUSE", ("DIRECT",), monsters(eerste, "direct"))
    finally:
        lamp.hide_render = False
        me = ob.data
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
        for gr in groepen:
            gr["ob"].hide_render = False
    _log(f"bak {eerste['zone']} {eerste['soort']} ({len(groepen)} groepen samen): {', '.join(tijden)}")
    return uit


def uitpakken(t):
    """De bedekte texels terug in de kaart: {naam: (h, w, 3)} en het masker."""
    m = t["masker"]
    uit = {"masker": m}
    for k, a in t.items():
        if k != "masker":
            b = np.zeros(m.shape + (3,), dtype=np.float32)
            b[m] = a
            uit[k] = b
    return uit


NAT = ("kassei", "trottoir", "perron")      # bestrating met plassen: de ruwheid gaat mee in de lichtkaart
LICHT_VERSIE = 1      # ophogen als bak_licht anders gaat werken: dan is het bewaarde licht oud


def licht_sleutel(zone, groepen, lc, monsters, g, doos=None):
    """Hash van alles wat het gebakken licht van een zone bepaalt: de vorm, de UV's en de materialen van de
    zone, de zon en de hemel, en de monsters. Van de andere zone telt alleen mee wat (deels) in doos ligt:
    ((x0, y0, z0), (x1, y1, z1)). Voor de hal is dat de strook vlak voor en achter de ramen en deuren.
    Bij de hal horen ook de ruimtes die niet naar de kijker gaan maar wel licht terugkaatsen (wachtkamer, buffet)."""
    h = hashlib.sha256(repr((LICHT_VERSIE, zone, json.dumps(g["licht"], sort_keys=True))).encode())
    c = bpy.context.scene.cycles
    h.update(repr((c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces,
                   round(c.sample_clamp_indirect, 3), c.caustics_reflective, c.caustics_refractive, lc["samples_kleur"])).encode())
    h.update(_vingerafdruk(bpy.context.scene.world, ()).encode())
    if zone in lc.get("lagen", []):
        h.update(b"lagen: hemel, zon")          # alleen dan: het licht van de andere zones blijft geldig
    eigen = {gr["ob"].name for gr in groepen.values()}
    mats = set()
    for ob in sorted(bpy.context.scene.objects, key=lambda o: o.name):
        if ob.hide_render or ob.name in eigen:
            continue
        plek = [round(x, 6) for r in ob.matrix_world for x in r]
        if ob.type == "LIGHT":
            # de sterkte van de zon wordt elke bouw gemeten (zon_als_lamp) en volgt uit de hemel en g["licht"]
            sterkte = None if ob.name == "zon" else (round(ob.data.energy, 4), [round(x, 4) for x in ob.data.color])
            h.update(repr((ob.name, ob.data.type, sterkte, round(getattr(ob.data, "angle", 0.0), 6), plek)).encode())
        elif ob.type == "MESH" and zone == "binnen":
            mats.update(m.name for m in ob.data.materials if m)
            h.update(repr((ob.name, plek)).encode())
            h.update(_gaas_hash(ob.data).encode())
    for gr in sorted(groepen.values(), key=lambda x: x["naam"]):
        me = gr["ob"].data
        if gr["zone"] == zone:
            mats.add(gr["mat"])
            aantal = None if gr["soort"] == "glas" else (monsters(gr, "indirect"), monsters(gr, "direct"))
            h.update(repr((gr["naam"], gr.get("lm_px"), aantal, [round(x, 6) for r in gr["ob"].matrix_world for x in r])).encode())
            h.update(_gaas_hash(me).encode())
        elif doos is not None and len(me.polygons):
            stuk = _vlakken_in_doos(me, gr["ob"].matrix_world, doos)
            if len(stuk):
                mats.add(gr["mat"])
                h.update(gr["mat"].encode())
                h.update(stuk.tobytes())
    for m in sorted(mats):
        if m in bpy.data.materials:
            h.update(_materiaal_hash(bpy.data.materials[m]).encode())
    return h.hexdigest()[:20]


def _vlakken_in_doos(me, wereld, doos):
    """De driehoeken (hoekpunten in millimeters) die de doos raken, op volgorde van plek. Met de omhullende
    alleen zou een schuin gespannen tramdraad op het plein ook meetellen; daarom daarna de scheidende assen."""
    me.calc_loop_triangles()
    n = len(me.loop_triangles)
    if not n:
        return np.empty((0, 9), dtype=np.int64)
    pos = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get("co", pos)
    w = np.array(wereld, dtype=np.float64)
    pos = pos.reshape(-1, 3) @ w[:3, :3].T + w[:3, 3]
    vi = np.empty(n * 3, dtype=np.int32)
    me.loop_triangles.foreach_get("vertices", vi)
    d = pos[vi].reshape(-1, 3, 3)
    lo, hi = np.array(doos[0], dtype=np.float64), np.array(doos[1], dtype=np.float64)
    d = d[(d.max(axis=1) >= lo).all(axis=1) & (d.min(axis=1) <= hi).all(axis=1)]
    q, half = d - (lo + hi) / 2, (hi - lo) / 2
    zijden = np.roll(q, -1, axis=1) - q
    assen = [np.cross(zijden[:, 0], zijden[:, 1])] + [np.cross(zijden[:, i], np.eye(3)[k]) for i in range(3) for k in range(3)]
    raak = np.ones(len(q), dtype=bool)
    for as_ in assen:
        s = np.einsum("ijk,ik->ij", q, as_)
        r = np.abs(as_) @ half
        raak &= (s.max(axis=1) >= -r - 1e-9) & (s.min(axis=1) <= r + 1e-9)
    a = np.round(d[raak].reshape(-1, 9) * 1000).astype(np.int64)
    return a[np.lexsort(a.T)]


def licht_uit_cache(cache, zone, sleutel, vormen):
    """Het bewaarde licht van een zone, per groep. vormen: naam van de groep -> hash van het gaas. Een groep met
    een andere vorm dan bij het bakken blijft weg: de telefoon neemt het licht van de hal over van de computer,
    maar zijn deuren hebben buiten minder detail en dus ook een andere achterkant."""
    m = os.path.join(cache, f"{zone}_{sleutel}")
    if os.environ.get("THREE_LICHT_OPNIEUW") or not os.path.exists(os.path.join(m, "klaar.json")):
        return {}
    with open(os.path.join(m, "klaar.json")) as f:
        toen = json.load(f).get("vormen")
    uit = {}
    for naam, vorm in vormen.items():
        if toen is not None and toen.get(naam) != vorm:
            continue
        with np.load(os.path.join(m, naam + ".npz")) as d:
            uit[naam] = {k: d[k] for k in d.files}
    os.utime(m)                 # laatst gebruikt: dan blijft hij bij het opruimen staan
    return uit


def licht_in_cache(cache, zone, sleutel, licht, vormen, bewaar):
    """Schrijft het licht van een zone weg en houdt per zone alleen de laatste paar versies."""
    m = os.path.join(cache, f"{zone}_{sleutel}")
    shutil.rmtree(m, ignore_errors=True)
    os.makedirs(m)
    for naam, t in licht.items():
        np.savez(os.path.join(m, naam + ".npz"), **t)
    with open(os.path.join(m, "klaar.json"), "w") as f:      # als laatste: zonder dit bestand telt de map niet
        json.dump({"zone": zone, "sleutel": sleutel, "gebakken": time.strftime("%Y-%m-%d %H:%M"), "groepen": sorted(licht), "vormen": vormen}, f, indent=1)
    mappen = sorted((d for d in os.listdir(cache) if d.startswith(zone + "_")), key=lambda d: os.path.getmtime(os.path.join(cache, d)))
    for d in mappen[:-bewaar]:
        shutil.rmtree(os.path.join(cache, d))


def _principled(mat):
    return next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None) if mat and mat.node_tree else None


def eigenschappen(mat):
    """Vaste waarden uit het materiaal: metaal, ruwheid, gloed; en of er iets te bakken valt."""
    b = _principled(mat)
    uit = {"metaal": 0.0, "ruw": 0.6, "gloed": [0, 0, 0], "kleur": list(mat.diffuse_color[:3]), "effen": True}
    if b is None:
        return uit
    uit["metaal"] = float(b.inputs["Metallic"].default_value)
    uit["ruw"] = float(b.inputs["Roughness"].default_value)
    s = float(b.inputs["Emission Strength"].default_value)
    if "gloed" in mat:                  # hangt af van de kijkhoek: zie interieur_materialen.melkglas
        uit["gloed"], uit["gloed_rand"] = [float(x) for x in mat["gloed"]], float(mat["gloed_rand"])
    elif s > 0:
        uit["gloed"] = [float(c) * s for c in b.inputs["Emission Color"].default_value[:3]]
    for k in ("dof", "tint"):           # verweerd vernis: zelfde tegel, minder glans en donkerder. Zie interieur_materialen.hout
        if k in mat:
            uit[k] = float(mat[k])
    kleur = b.inputs["Base Color"]
    if not kleur.is_linked:
        uit["kleur"] = [float(c) for c in kleur.default_value[:3]]
    if mat.get("zonder_tegel"):         # het wapenbord: de verwering gaat per hoekpunt mee, zonder eigen textuur
        return uit
    uit["effen"] = not (kleur.is_linked or b.inputs["Roughness"].is_linked or b.inputs["Normal"].is_linked)
    return uit


def _naadloos(a, n_u, n_v, rand=0.3):
    """a: bakbeeld van 2 x 2 tegels (rij 0 = onder). Geeft één naadloze tegel: aan de randen loopt het
    beeld over in de tegel ernaast, die hetzelfde patroon heeft maar andere ruis. rand: over welk deel."""
    h, w = a.shape[:2]
    th, tw = h // 2, w // 2

    def weging(n):
        t = (np.arange(n) + 0.5) / n
        x = np.clip(t / rand, 0, 1)
        return (x * x * (3 - 2 * x)).astype(np.float32)
    wu = weging(tw)[None, :, None]
    wv = weging(th)[:, None, None]
    p00, p10 = a[:th, :tw], a[:th, tw:2 * tw]
    p01, p11 = a[th:2 * th, :tw], a[th:2 * th, tw:2 * tw]
    # T(u) = w(u) P(u) + (1 - w(u)) P(u + W): bij u = 0 is T = P(W), bij u = W ook: naadloos
    rij0 = wu * p00 + (1 - wu) * p10
    rij1 = wu * p01 + (1 - wu) * p11
    return wv * rij0 + (1 - wv) * rij1


TEGEL_VERSIE = 1      # ophogen als bak_tegel of _naadloos anders gaat werken: dan is de hele cache oud
_UI = {"rna_type", "location", "location_absolute", "width", "width_hidden", "height", "dimensions", "select",
       "show_options", "show_preview", "show_texture", "hide", "label", "color", "use_custom_color", "parent",
       "internal_links", "inputs", "outputs", "is_active_output", "warning_propagation", "color_tag", "bl_static_type"}


def _vingerafdruk(mat, extra):
    """Hash van alles wat de tegel bepaalt: de knopen van het materiaal (met hun instellingen, invoerwaarden,
    kleurverlopen, groepen en verbindingen) en de bakinstellingen. Gelijk = de tegel komt uit de cache."""
    h = hashlib.sha256(repr((TEGEL_VERSIE, mat.name, extra)).encode())

    def waarde(v):
        if hasattr(v, "__len__") and not isinstance(v, str):
            try:
                return tuple(round(float(x), 6) if isinstance(x, float) else x for x in v)
            except TypeError:
                return str(v)
        return round(v, 6) if isinstance(v, float) else v

    def boom(nt, gezien):
        if nt is None or nt.name in gezien:
            return
        gezien.add(nt.name)
        h.update(nt.name.encode())
        for n in sorted(nt.nodes, key=lambda n: n.name):
            if n.name.startswith("THREE_DOEL"):
                continue            # het bakdoel van Bakker, geen deel van het materiaal
            h.update(repr((n.bl_idname, n.name)).encode())
            for pr in n.bl_rna.properties:
                if pr.identifier in _UI or pr.identifier.startswith("bl_"):
                    continue
                v = getattr(n, pr.identifier, None)
                if pr.type == "POINTER":
                    if isinstance(v, bpy.types.ID):
                        h.update(repr((pr.identifier, v.name)).encode())
                    continue
                if pr.type == "COLLECTION":
                    continue
                h.update(repr((pr.identifier, waarde(v))).encode())
            for so in n.inputs:
                if hasattr(so, "default_value") and not so.is_linked:
                    h.update(repr((so.identifier, waarde(so.default_value))).encode())
            cr = getattr(n, "color_ramp", None)
            if cr is not None:
                h.update(repr((cr.interpolation, cr.color_mode, [(round(e.position, 6), waarde(e.color)) for e in cr.elements])).encode())
            mp = getattr(n, "mapping", None)
            if mp is not None and hasattr(mp, "curves"):
                h.update(repr([[(waarde(pt.location), pt.handle_type) for pt in c.points] for c in mp.curves]).encode())
            if getattr(n, "node_tree", None) is not None:
                boom(n.node_tree, gezien)
        for l in nt.links:
            h.update(repr((l.from_node.name, l.from_socket.identifier, l.to_node.name, l.to_socket.identifier, l.is_muted)).encode())

    boom(mat.node_tree, set())
    return h.hexdigest()[:20]


def _beelden_van(mat):
    """De beelden in het materiaal (gemaakt in de bouw, zoals het lood en de tegels), ook binnen groepen."""
    uit, gezien = {}, set()

    def loop(nt):
        if nt is None or nt.name in gezien:
            return
        gezien.add(nt.name)
        for n in nt.nodes:
            if n.name.startswith("THREE_DOEL"):
                continue
            im = getattr(n, "image", None)
            if im is not None:
                uit[im.name] = im
            loop(getattr(n, "node_tree", None))
    loop(mat.node_tree)
    return [uit[k] for k in sorted(uit)]


def _materiaal_hash(mat, extra=()):
    """_vingerafdruk plus de inhoud van de beelden in het materiaal."""
    h = hashlib.sha256(_vingerafdruk(mat, extra).encode())
    for im in _beelden_van(mat):
        a = np.empty(len(im.pixels), dtype=np.float32)
        im.pixels.foreach_get(a)
        h.update(repr((im.name, tuple(im.size), im.colorspace_settings.name)).encode())
        h.update(a.tobytes())
    return h.hexdigest()


# Lagen die niets aan het gebakken licht veranderen: selectie, betrouwbaarheid, de detail-UV en eerder licht.
_GEEN_LICHT = ("_betr", "Detail", "THREE_VC", "_zon")
_VELD = {"FLOAT": ("value", 1, np.float32), "INT": ("value", 1, np.int32), "BOOLEAN": ("value", 1, np.bool_),
         "FLOAT_VECTOR": ("vector", 3, np.float32), "FLOAT2": ("vector", 2, np.float32), "INT32_2D": ("value", 2, np.int32),
         "FLOAT_COLOR": ("color", 4, np.float32), "BYTE_COLOR": ("color", 4, np.float32)}


def _gaas_hash(me):
    """Hash van alles in het gaas dat het bakken bepaalt: punten, vlakken, scherpe randen, UV's, patronen."""
    h = hashlib.sha256()
    start = np.empty(len(me.polygons), dtype=np.int32)
    me.polygons.foreach_get("loop_start", start)
    h.update(start.tobytes())
    for at in sorted(me.attributes, key=lambda x: x.name):
        if at.name in _GEEN_LICHT or at.name.startswith((".select", ".uv_select", ".hide")):
            continue
        h.update(repr((at.name, at.domain, at.data_type, len(at.data))).encode())
        if at.data_type in _VELD and len(at.data):
            veld, k, soort = _VELD[at.data_type]
            a = np.empty(len(at.data) * k, dtype=soort)
            at.data.foreach_get(veld, a)
            h.update(a.tobytes())
    return h.hexdigest()


def tegel_uit_cache(mat, sleutel, cache, map_uit):
    """Kopieert een eerder gebakken tegel uit de cache; geeft de gegevens of None."""
    m = os.path.join(cache, f"{mat.name}_{sleutel}")
    meta = os.path.join(m, "tegel.json")
    if os.environ.get("THREE_TEGELS_OPNIEUW") or not os.path.exists(meta):
        return None
    with open(meta) as f:
        d = json.load(f)
    for k in ("kleur", "nr"):
        shutil.copyfile(os.path.join(m, d[k]), os.path.join(map_uit, d[k]))
    return d


def tegel_in_cache(mat, sleutel, cache, map_uit, d):
    m = os.path.join(cache, f"{mat.name}_{sleutel}")
    os.makedirs(m, exist_ok=True)
    for k in ("kleur", "nr"):
        shutil.copyfile(os.path.join(map_uit, d[k]), os.path.join(m, d[k]))
    with open(os.path.join(m, "tegel.json"), "w") as f:
        json.dump(d, f, indent=1)


# Hoe ver het bakvlak van de oorsprong ligt (m). Reliëf is het verschil in hoogte over een tiende pixel (0,15 mm), en ver weg is een
# plek daar te grof voor: op 3.000 m is de kleinste stap 0,24 mm. Dan verdwijnt alles wat overdwars loopt: de nerf van hout, de
# stootvoegen, de golven van het perrondak (#232).
BAKVLAK_M = 20.0


def bak_tegel(scene, bakker, mat, maat, coord, px, samples, plat, map_uit):
    """Bakt kleur, ruwheid en reliëf van één materiaal op een vlak van 2 x 2 tegels in een verder lege scène (Verborgen),
    en maakt er een naadloze tegel van. Geeft bestanden en gemiddelden."""
    W, H = maat
    me = bpy.data.meshes.new("tegelvlak")
    if plat:
        z0, x0, y0 = 3.0, -BAKVLAK_M, -BAKVLAK_M
        v = [(x0, y0, z0), (x0 + 2 * W, y0, z0), (x0 + 2 * W, y0 + 2 * H, z0), (x0, y0 + 2 * H, z0)]
    else:
        y0, z0 = -BAKVLAK_M, 8.0
        x0 = -y0     # u = x + y begint dan bij 0
        v = [(x0, y0, z0), (x0 + 2 * W, y0, z0), (x0 + 2 * W, y0, z0 + 2 * H), (x0, y0, z0 + 2 * H)]
    me.from_pydata(v, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
    if coord == "patroon":
        at = me.attributes.new("Patroon", "FLOAT_VECTOR", "CORNER")
        at.data.foreach_set("vector", [0, 0, 0, 2 * W, 0, 0, 2 * W, 2 * H, 0, 0, 2 * H, 0])
    if coord == "steen":
        steen = me.uv_layers.new(name="Steen")
        steen.data.foreach_set("uv", [0, 0, 2 * W, 0, 2 * W, 2 * H, 0, 2 * H])
        me.uv_layers["UVMap"].active = True
        me.uv_layers["UVMap"].active_render = True
    me.materials.append(mat)
    ob = bpy.data.objects.new("tegelvlak", me)
    scene.collection.objects.link(ob)
    groot = px * 2
    kleur = bakker.beeld(ob, "DIFFUSE", ("COLOR",), groot, "UVMap", samples, marge=0)[..., :3]
    ruw = bakker.beeld(ob, "ROUGHNESS", None, groot, "UVMap", samples, marge=0)[..., :1]
    nor = bakker.beeld(ob, "NORMAL", None, groot, "UVMap", samples, marge=0, normaal=True)[..., :3]
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    # Geen twee keien zijn even lang: in een brede overgang zie je dan twee voegen door elkaar. Houd hem smal.
    rand = 0.07 if coord == "steen" else 0.3
    k = _naadloos(kleur, 2, 2, rand)
    r = _naadloos(ruw, 2, 2, rand)
    n = _naadloos(nor * 2 - 1, 2, 2, rand)
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-6)
    gem = k.reshape(-1, 3).mean(axis=0)
    gem_r = float(r.mean())
    basis = os.path.join(map_uit, f"tegel_{mat.name}")
    _bewaar(basis + "_kleur.png", _naar_srgb(k))
    # reliëf (xy) en ruwheid in één beeld: R, G = normaal, B = ruwheid
    _bewaar(basis + "_nr.png", _effen_klein(np.concatenate([n[..., :2] * 0.5 + 0.5, r], axis=2)))
    return {"kleur": os.path.basename(basis + "_kleur.png"), "nr": os.path.basename(basis + "_nr.png"),
            "gemiddeld": [float(x) for x in gem], "ruw_gemiddeld": gem_r, "maat_m": [W, H], "coord": coord}


# Wat het verband van steenwerk onregelmatig maakt; in de tegel voor de kijker staat dat op nul.
_ONRUST = ("golf_m", "scheef_m", "rij_spreiding", "lengte_spreiding", "verband_spreiding")


def losse_stenen(mat, maat, cfg):
    """Metselwerk en bestrating legt de kijker steen voor steen (kijker.js, LEG_STENEN): elke plek krijgt een
    willekeurige steen uit de tegel. Daarvoor moeten de stenen in de tegel precies in het raster liggen. Geeft een
    materiaal zonder golven, scheve zijden en ongelijke lengtes, en wat de kijker nodig heeft om die zelf toe te
    voegen; of (mat, None) voor een materiaal dat een gewone herhalende tegel houdt."""
    los = cfg["tegel"].get("losse_stenen", {})
    if not any(fnmatch.fnmatch(mat.name, k) for k in los.get("materialen", [])):
        return mat, None
    s = json.loads(mat["steen"]) if "steen" in mat else los[mat.name]
    keper = s.get("verband") == "keper"
    n = [maat[0] / s["lengte_m"], maat[1] / s["rij_m"]]
    if keper:
        n = [maat[0] / s["rij_m"], maat[1] / s["rij_m"]]
    if any(abs(x - round(x)) > 1e-3 for x in n) or round(n[1]) % 2:
        raise ValueError(f"tegel {mat.name}: {maat} m is geen heel aantal stenen en een even aantal rijen ({n})")
    naam = mat.name + "_los"
    recht = bpy.data.materials.get(naam)
    if recht is None:
        if "steen" in mat:
            recht = steenwerk(naam, {**s, **{k: 0.0 for k in _ONRUST}}, "Steen")
        else:
            recht = mat.copy()
            recht.name = naam
            recht.node_tree.nodes["golf"].inputs[1].default_value = 0.0
    return recht, {"lengte_m": s["lengte_m"], "rij_m": s["rij_m"], "stenen": [round(x) for x in n],
                   "even_rijen": bool(s.get("even_rijen")), "keper": round(s["lengte_m"] / s["rij_m"]) if keper else 0,
                   "golf_schaal": s.get("golf_schaal", 0.9), **{k: s.get(k, 0.0) for k in _ONRUST}}


def inklap_licht(groepen, lv):
    """Hoe ver elke groep met licht per hoekpunt inklapt in de lichte versie: ({naam: deel}, factor). Alles samen blijft op
    doel_driehoeken_m. Wat _spaar_kleine_stukken heel laat, telt mee als vast; die geeft het deel van het hele gaas terug."""
    def eigen(tabel, mat, anders):
        return next((v for patroon, v in lv.get(tabel, {}).items() if fnmatch.fnmatch(mat, patroon)), anders)
    tel = {gr["naam"]: sum(len(p.vertices) - 2 for p in gr["ob"].data.polygons) for gr in groepen}
    deel, heel = {}, {}
    for gr in groepen:
        n = len(gr["ob"].data.polygons)
        # Het ornament komt hier al uit zijn afzonderlijk getoetste lichte vorm.
        if gr["soort"] != "vc" or n <= 2000 or gr.get("ornament"):
            continue
        deel[gr["naam"]] = eigen("inklap_vc_per_materiaal", gr["mat"], lv["inklap_vc_groot"] if n > 100000 else lv["inklap_vc"])
        grens = eigen("heel_tot_driehoeken", gr["mat"], 0)
        if grens:
            heel[gr["naam"]] = (grens, _klein_deel(gr["ob"].data, grens)[1])
    vast = sum(k for n, k in tel.items() if n not in deel) + sum(tel[n] * h for n, (_, h) in heel.items())
    los = sum(tel[n] * d * (1 - heel.get(n, (0, 0.0))[1]) for n, d in deel.items())
    factor = min(lv["inklap_factor_max"], max(lv["inklap_factor_min"], (lv["doel_driehoeken_m"] * 1e6 - vast) / max(los, 1.0)))
    return {n: min(1.0, d * factor) for n, d in deel.items()}, {n: g for n, (g, _) in heel.items()}, factor


def lichte_tegelmaten(map_uit, lv):
    """Kleinste maat per tegelbeeld voor de lichte versie: {bestand: px}. Een effen tegel houdt op 64 px alles over, baksteen niet.
    Gemeten: verklein het beeld, vergroot het weer, en vergelijk met het beeld op tegel_px (in stappen van 0 tot 255)."""
    def lees(pad):
        im = bpy.data.images.load(pad, check_existing=False)
        im.colorspace_settings.name = "Non-Color"
        w, h = im.size
        a = np.empty(w * h * im.channels, np.float32)
        im.pixels.foreach_get(a)
        a = a.reshape(h, w, im.channels)[..., :3] * 255
        bpy.data.images.remove(im)
        return a

    def klein(a, n):
        f = a.shape[0] // n
        return a.reshape(n, f, n, f, 3).mean((1, 3))

    def groot(a, n):      # tweezijdig lineair, met herhaling, zoals de kijker leest
        m = a.shape[0]
        x = (np.arange(n) + 0.5) * m / n - 0.5
        i = np.floor(x).astype(int)
        t = (x - i)[:, None, None]
        b = a[i % m] * (1 - t) + a[(i + 1) % m] * t
        t = (x - i)[None, :, None]
        return b[:, i % m] * (1 - t) + b[:, (i + 1) % m] * t

    uit = {}
    top = lv["tegel_px"]
    for naam in sorted(f for f in os.listdir(map_uit) if f.startswith("tegel_") and f.endswith(".png")):
        a = lees(os.path.join(map_uit, naam))
        px = min(a.shape[0], top)
        uit[naam] = px
        if a.shape[0] != a.shape[1] or a.shape[0] & (a.shape[0] - 1):
            continue
        basis = klein(a, px)
        n = px // 2
        while n >= lv["tegel_px_min"]:
            d = np.abs(groot(klein(a, n), px) - basis)
            if math.sqrt(float((d * d).mean())) > lv["tegel_fout"] or float(np.percentile(d, 99)) > lv["tegel_fout"] * 4:
                break
            uit[naam] = n
            n //= 2
    return uit


def bak_uniek(scene, bakker, gr, ppm, map_uit, samples):
    """Kleur, reliëf en ruwheid op het vlak zelf, in de UV van de lichtkaart (voor de tegelvloer)."""
    ob = gr["ob"]
    me = ob.data
    opp = sum(p.area for p in me.polygons)
    px = _pow2(math.sqrt(opp) * ppm, 512, 4096)
    kleur = bakker.beeld(ob, "DIFFUSE", ("COLOR",), px, "LM", samples, marge=8)
    b = _principled(me.materials[0])
    if "Beeld" in me.uv_layers and not (b.inputs["Roughness"].is_linked or b.inputs["Normal"].is_linked):
        ruw = np.full((8, 8, 1), b.inputs["Roughness"].default_value, dtype=np.float32)      # papier en verf zijn vlak: een paar pixels is genoeg
        nor = np.broadcast_to(np.array([0.5, 0.5, 1.0], dtype=np.float32), (8, 8, 3))
    else:
        ruw = bakker.beeld(ob, "ROUGHNESS", None, px, "LM", 1, marge=8)[..., :1]
        nor = bakker.beeld(ob, "NORMAL", None, px, "LM", samples, marge=8, normaal=True)[..., :3]
    basis = os.path.join(map_uit, f"uniek_{gr['naam']}")
    vol = kleur[..., :3].any(axis=2)                                    # zonder de lege hoeken van het vel
    deel = vol if vol.shape == ruw.shape[:2] else np.ones(ruw.shape[:2], dtype=bool)
    _bewaar(basis + "_kleur.png", _naar_srgb(kleur[..., :3]))
    _bewaar(basis + "_nr.png", _effen_klein(np.concatenate([nor[..., :2], ruw], axis=2), deel))
    gem = kleur[..., :3][vol].mean(axis=0)
    return {"kleur": os.path.basename(basis + "_kleur.png"), "nr": os.path.basename(basis + "_nr.png"), "px": px,
            "gemiddeld": [float(x) for x in gem], "ruw_gemiddeld": float(ruw[deel].mean()), "coord": "lm"}


# ---------------------------------------------------------------- rondom-beelden

def rondom(scene, standpunt, pad, breed, zichtbaar=None, samples=64, hdr=True):
    """Equirectangulaire opname vanaf standpunt (Blender-assen). zichtbaar: None = alles; [] = alleen lucht."""
    cam_d = bpy.data.cameras.new("rondom")
    cam_d.type = "PANO"
    try:
        cam_d.panorama_type = "EQUIRECTANGULAR"
    except AttributeError:
        cam_d.cycles.panorama_type = "EQUIRECTANGULAR"
    cam = bpy.data.objects.new("rondom", cam_d)
    scene.collection.objects.link(cam)
    cam.location = standpunt
    # kijkrichting -Y (naar het plein... maakt niet uit), met de horizon horizontaal
    cam.rotation_euler = (math.pi / 2, 0, 0)
    oud_cam = scene.camera
    scene.camera = cam
    verborgen = []
    if zichtbaar is not None:
        for o in scene.objects:
            if o.type == "MESH" and not o.hide_render and o not in zichtbaar:
                o.hide_render = True
                verborgen.append(o)
    r = scene.render
    oud = (r.resolution_x, r.resolution_y, r.resolution_percentage, scene.cycles.samples, r.image_settings.file_format, r.image_settings.color_depth, scene.view_settings.view_transform, scene.view_settings.look, scene.view_settings.exposure)
    r.resolution_x, r.resolution_y, r.resolution_percentage = breed, breed // 2, 100
    scene.cycles.samples = samples
    if hdr:
        r.image_settings.file_format = "HDR"
        scene.view_settings.view_transform = "Standard"
        scene.view_settings.look = "None"
        scene.view_settings.exposure = 0.0
    else:
        r.image_settings.file_format = "PNG"
    r.filepath = pad
    bpy.ops.render.render(write_still=True)
    (r.resolution_x, r.resolution_y, r.resolution_percentage, scene.cycles.samples, r.image_settings.file_format, r.image_settings.color_depth,
     scene.view_settings.view_transform, scene.view_settings.look, scene.view_settings.exposure) = oud
    for o in verborgen:
        o.hide_render = False
    scene.camera = oud_cam
    bpy.data.objects.remove(cam)
    bpy.data.cameras.remove(cam_d)
    if hdr and zichtbaar != []:          # de open lucht heeft geen ruis
        ontruis_rondom(pad)


def ontruis_rondom(pad):
    """Haalt de ruis uit een rondom-beeld (.hdr). In een ruit zie je dat beeld bijna scherp gespiegeld: korrels in een donkere kap
    verschuiven dan met elke stap. Links en rechts sluiten op elkaar aan, dus gaat er aan beide kanten een strook van de overkant mee."""
    im = bpy.data.images.load(pad)
    b, h = im.size
    a = np.empty(b * h * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    bpy.data.images.remove(im)
    a, r = a.reshape(h, b, 4)[..., :3], b // 8
    a = _ontruis(np.concatenate([a[:, -r:], a, a[:, :r]], axis=1), np.ones((h, b + 2 * r), dtype=bool), os.path.dirname(pad))[:, r:r + b]
    uit = bpy.data.images.new("rondom_schoon", b, h, float_buffer=True, alpha=False)
    uit.colorspace_settings.name = "Linear Rec.709"
    uit.pixels.foreach_set(np.concatenate([a, np.ones((h, b, 1), dtype=np.float32)], axis=2).ravel())
    # Image.save() zou de getallen omzetten naar sRGB; zoals een render bewaard blijven ze lineair
    vorm = _ONTRUIS["scene"].render.image_settings
    oud, vorm.file_format = vorm.file_format, "HDR"
    uit.save_render(pad, scene=_ONTRUIS["scene"])
    vorm.file_format = oud
    vorm.color_depth = "32"
    bpy.data.images.remove(uit)


def patroon_png(tex):
    beeld = bpy.data.images.get("Patroon_matglas")
    if beeld is None:
        return
    w, h = beeld.size
    a = np.empty(w * h * 4, dtype=np.float32)
    beeld.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)
    # in het beeld: donker = lood. Opslaan zoals het is (sRGB-waarden), de kijker leest het lood eruit.
    if beeld.colorspace_settings.name != "Non-Color" and not beeld.is_float:
        pass
    _bewaar(os.path.join(tex, "patroon_matglas.png"), a[..., :3] if beeld.is_float is False else _naar_srgb(a[..., :3]))


def hemel_png(pad, tex):
    """De lucht voor de achtergrond als gewoon beeld (sRGB) met een schaal: kleiner dan een HDR-bestand."""
    im = bpy.data.images.load(pad)
    w, h = im.size
    a = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)[..., :3]
    schaal = float(np.percentile(a, 99.95))
    _bewaar(os.path.join(tex, "hemel.png"), _naar_srgb(a / schaal))
    bpy.data.images.remove(im)
    return schaal


# ---------------------------------------------------------------- export

def _exporteer(obs, pad, kleuren, heel=False):
    """heel: zonder inpakken. Draco rondt elk punt af op een 65.536e deel van de groep: 6,5 mm voor de baksteen, die over 428 m
    loopt. Natuursteen steekt maar 3,6 tot 6 mm uit, dus dan vallen de vlakken samen en flikkeren ze."""
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in obs:
        o.hide_viewport = False
        o.hide_render = False
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    kw = dict(filepath=pad, export_format="GLB", use_selection=True, export_apply=False, export_yup=True,
              export_extras=True, export_cameras=False, export_lights=False, export_animations=False,
              export_attributes=True, export_normals=True, export_texcoords=True, export_materials="EXPORT",
              export_image_format="NONE", export_draco_mesh_compression_enable=not heel,
              export_draco_mesh_compression_level=6, export_draco_position_quantization=16,
              export_draco_normal_quantization=10, export_draco_texcoord_quantization=14,
              export_draco_color_quantization=10, export_draco_generic_quantization=10)
    if kleuren:
        kw["export_vertex_color"] = "ACTIVE"
    try:
        bpy.ops.export_scene.gltf(**kw)
    except TypeError as e:
        _log("export: optie niet bekend, opnieuw zonder", e)
        for k in ("export_vertex_color", "export_image_format", "export_draco_color_quantization", "export_draco_generic_quantization"):
            kw.pop(k, None)
        bpy.ops.export_scene.gltf(**kw)


def _voor_export(gr):
    """Alleen de lagen die de kijker gebruikt: Detail (TEXCOORD_0), LM (TEXCOORD_1), kleur bij vc."""
    me = gr["ob"].data
    for laag in [l.name for l in me.uv_layers]:
        if laag not in ("Detail", "LM"):
            me.uv_layers.remove(me.uv_layers[laag])
    if "Detail" not in me.uv_layers:
        me.uv_layers.new(name="Detail")
    # volgorde: Detail eerst
    if me.uv_layers[0].name != "Detail" and "LM" in me.uv_layers:
        lm = np.empty(len(me.loops) * 2, dtype=np.float32)
        me.uv_layers["LM"].data.foreach_get("uv", lm)
        d = np.empty(len(me.loops) * 2, dtype=np.float32)
        me.uv_layers["Detail"].data.foreach_get("uv", d)
        me.uv_layers[0].data.foreach_set("uv", d)
        me.uv_layers[0].name = "_d"
        me.uv_layers[1].data.foreach_set("uv", lm)
        me.uv_layers[1].name = "LM"
        me.uv_layers[0].name = "Detail"
    for naam in [a.name for a in me.attributes]:
        a = me.attributes[naam]
        if naam.startswith(".") or naam in ("position", "sharp_face", "sharp_edge", "material_index", "_betr", "THREE_VC", "_zon") or a.domain == "CORNER" and a.data_type == "FLOAT2":
            continue
        try:
            me.attributes.remove(a)
        except Exception:
            pass
    if gr["soort"] != "vc" and "THREE_VC" in me.color_attributes:
        me.color_attributes.remove(me.color_attributes["THREE_VC"])
    # een eigen, leeg materiaal met de naam van de groep
    m = bpy.data.materials.get("three_" + gr["naam"]) or bpy.data.materials.new("three_" + gr["naam"])
    me.materials.clear()
    me.materials.append(m)


def kap_doos(g):
    """De ruimte onder de hoge perronkap als doos voor de kijker: van de perrongevel tot kolomrij 1."""
    perron = next((d for d in g.get("bouwdeel", []) if d["naam"] == "perronzijde"), None)
    kap = next((k for k in (perron or {}).get("kappen", []) if k["naam"] == "hoofdperron" and "spant" in k), None)
    if not kap:
        return None
    y0 = perron["y_gevel_m"]
    y1 = y0 + kap["as_oost_uit_gevel_m"] + 2 * kap["spant"]["halve_overspanning_m"]
    a, b = _naar_three((kap["x_m"][0], y1, -1.0)), _naar_three((kap["x_m"][1], y0, 9.0))
    return {"min": a, "max": b}


def _naar_three(v):
    """Blender (z omhoog) naar three.js / glTF (y omhoog)."""
    return [float(v[0]), float(v[2]), float(-v[1])]


# ---------------------------------------------------------------- het geheel

def maak(g, a, hier):
    t0 = time.time()
    cfg = lees_instellingen(hier)
    lc = cfg["licht"]
    volledig = bool(os.environ.get("THREE_VOLLEDIG"))        # het licht rekent gereedschap/licht uit, zie gereedschap/volledig.sh
    uit = a.uit if a.uit and not a.uit.endswith("voorbeeld") else os.path.join(hier, "three", "uit_volledig" if volledig else "uit")
    tex = os.path.join(uit, "tex")
    os.makedirs(tex, exist_ok=True)
    tijdelijk = tempfile.mkdtemp(prefix="three_")
    tegelcache = os.path.join(hier, "three", "cache", "tegels")
    os.makedirs(tegelcache, exist_ok=True)
    stap_t = [time.time()]
    ontruis_s = [0.0]
    gem_licht = {}                # (zone, achtervoegsel van de laag) -> [(m2, gemiddelde helderheid)]

    def stap(naam):
        # tijd per stap in het log, om te zien waar de bouwtijd blijft
        nu = time.time()
        _log(f"STAP {naam}: {nu - stap_t[0]:.0f} s")
        stap_t[0] = nu
    alleen = set(filter(None, os.environ.get("THREE_ALLEEN", "").split(",")))
    # THREE_ZONE=binnen: alleen de hal bakken en wegschrijven, met alles buiten er wel omheen. Anders dan bij
    # THREE_ALLEEN is de zone compleet en gaat het licht de cache in. gereedschap/voeg_zone.py voegt hem samen met
    # een eerdere bak van de andere zone.
    een_zone = os.environ.get("THREE_ZONE", "")
    if een_zone:
        alleen = {een_zone + "_"}

    from . import render
    scene, buiten, binnen, p = three_scene.bouw(g, voluit=cfg["perronzijde"]["voluit"], weglaten=cfg["weglaten"]["binnen"], met_kamers=cfg["kamers"]["aan"])
    three_kanten.richt(buiten, binnen, p, cfg.get("achterkant"), set(cfg["glas"]["materialen"]))
    render.cycles(scene, 640, 360, 16)
    render.wereld(scene, g["licht"])
    scene.cycles.use_denoising = False
    # Bij het bakken elke texel even veel monsters: met adaptief bemonsteren stoppen de donkere texels
    # van de hal (bijna alleen weerkaatst licht) te vroeg, en dat geeft vlekken.
    scene.cycles.use_adaptive_sampling = False
    scene.cycles.sample_clamp_indirect = 6.0
    zon = zon_als_lamp(scene, g["licht"])

    groepen = verdeel(buiten, binnen, cfg, g)
    if alleen:
        for n, gr in list(groepen.items()):
            if not (n.startswith(een_zone + "_") if een_zone else any(s in n for s in alleen)):
                gr["ob"].hide_render = False
                gr["weg"] = True
        _log("proef: alleen", sorted(n for n, gr in groepen.items() if not gr.get("weg")))
    actief = [gr for gr in groepen.values() if not gr.get("weg")]

    # UV's
    # met jokerteken: elk papier van het plaatskaartenbureau heeft een eigen materiaal (mededeling_*)
    uniek = {gr["mat"]: v for gr in actief for k, v in cfg.get("uniek", {}).items() if fnmatch.fnmatch(gr["mat"], k)}
    coords = cfg["tegel"].get("coord", {})
    for gr in actief:
        if gr["soort"] == "glas":
            glas_uv(gr)
            continue
        detail_uv(gr, coords.get(gr["mat"], "gevel"))
        rand = gr["ob"].data.attributes.get("Slijtrand")
        if rand and gr["soort"] == "vc":
            # Hoekpunten liggen precies op de rand. Met de slijtage van de rand op elk punt werd de hele plank zo licht als kaal hout.
            rand.data.foreach_set("vector", np.zeros(len(rand.data) * 3, dtype=np.float32))
        if gr["soort"] == "lm":
            vloer = gr["zone"] == "buiten" and gr["mat"] in ("kassei", "trottoir", "perron", "kapdak", "kapglas", "ballast", "ballast_spoor")
            dicht = lc["lm_px_per_m_vloer_buiten"] if vloer else lc["lm_px_per_m_" + gr["zone"]]
            if gr["zone"] == "buiten" and gr["mat"] in ("kassei", "trottoir"):
                dicht = lc.get("lm_px_per_m_plein", dicht)      # fijn genoeg voor de plassen
            dicht = lc.get("lm_px_per_m_per_materiaal", {}).get(gr["mat"], dicht)
            if "Beeld" in gr["ob"].data.uv_layers and _beeld_past(gr["ob"]):       # papieren en schilderingen: het vel is al ingedeeld (three_beelden)
                beeld_uv(gr, 1024)
            elif gr["mat"] in uniek:
                opp = sum(p.area for p in gr["ob"].data.polygons)
                vlak_uv(gr, 1024 if opp > 10 else lc["lm_min_px"])      # een vel papier heeft aan 64 px licht genoeg
            else:
                lm_uv(gr, dicht, lc["lm_min_px"], lc["lm_max_px"], deel=not vloer,
                      ver=(cfg["plein"]["ver_vanaf_y_m"], cfg["plein"]["ver_deel"]) if gr["zone"] == "buiten" and "plein" in cfg else None,
                      grof=min(1.0, lc.get("lm_px_per_m_perron", dicht) / dicht) if gr["zone"] == "buiten" else 1.0)
    for gr in actief:
        if "_grof" in gr["ob"].data.attributes:
            gr["ob"].data.attributes.remove(gr["ob"].data.attributes["_grof"])

    def monsters(gr, soort):
        # binnen komt bijna al het licht via een of meer weerkaatsingen: meer monsters
        # eerst per zone en soort (binnen_lm), dan per zone, dan algemeen
        return lc.get(f"samples_{soort}_{gr['zone']}_{gr['soort']}", lc.get(f"samples_{soort}_{gr['zone']}", lc[f"samples_{soort}"]))

    # De sleutel van het bewaarde licht, per zone. Het licht in de hal hangt nauwelijks af van wat er ver weg
    # op het plein staat; alleen wat vlak voor de voor- en achterwand ligt telt mee (zie LOGBOEK_THREE.md, ronde 4).
    cc = cfg["cache"]
    lichtcache = os.path.join(hier, "three", "cache", "licht")
    os.makedirs(lichtcache, exist_ok=True)
    rand = cc["hal_rand_m"]
    haldoos = ((p.l, p.v - rand, p.z - 0.5), (p.h, p.achter + rand, p.midtop))
    sleutels = {} if volledig or alleen and not een_zone else {
        zone: licht_sleutel(zone, groepen, lc, monsters, g, haldoos if zone == "binnen" else None)
        for zone in ("buiten", "binnen") if een_zone in ("", zone)}
    if os.environ.get("THREE_TELEFOON") and "binnen" in sleutels:
        # de hal is op de telefoon dezelfde als op de computer: neem het licht dat daar het laatst voor gebakken is
        klaar = [d for d in os.listdir(lichtcache) if d.startswith("binnen_") and os.path.exists(os.path.join(lichtcache, d, "klaar.json"))]
        if klaar:
            sleutels["binnen"] = max(klaar, key=lambda d: os.path.getmtime(os.path.join(lichtcache, d)))[len("binnen_"):]
    for zone, s in sleutels.items():
        _log(f"licht {zone}: sleutel {s}, {'bewaard' if os.path.exists(os.path.join(lichtcache, zone + '_' + s, 'klaar.json')) else 'nog niet bewaard'}")

    bakker = Bakker(scene)
    stap("scène, verdelen en UV's")
    if os.environ.get("THREE_ALLEEN_SLEUTELS"):
        return              # alleen kijken wat er opnieuw gebakken zou worden
    # 1. detailtexturen per materiaal
    materialen = {}
    tc = cfg["tegel"]
    for gr in actief:
        mat = bpy.data.materials.get(gr["mat"])
        if mat is None or gr["mat"] in materialen:
            continue
        e = eigenschappen(mat)
        if gr["soort"] == "glas":
            materialen[gr["mat"]] = e
            continue
        if gr["mat"] in uniek:
            materialen[gr["mat"]] = e
            continue
        if gr["mat"] == "ruitjes":
            # De geschilderde wand is al naadloos, opnieuw bemonsteren vervaagt het penseelwerk.
            e["tegel"] = makkum.webtegel(tc["maat_m"]["ruitjes"], tex)
            e["kleur"] = e["tegel"]["gemiddeld"]
        elif not e["effen"]:
            tb = time.time()
            # De torenspitsen (F7) hebben elk een eigen leimateriaal, lei_spits_<toren>, dat de leien rond de
            # as van die toren legt (materialen.leispits met spits=...). Op het bakvlak, ver van die as, worden
            # de leien dan reusachtig. Bak voor de spitsen daarom het gewone lei_spits: dezelfde leien en
            # kleuren, per vlak gelegd zoals op de spitsjes van de dakkapelletjes.
            bakmat = mat
            if gr["mat"].startswith("lei_spits_") and "lei_spits" in bpy.data.materials:
                bakmat = bpy.data.materials["lei_spits"]
            # dezelfde stof op een andere plek deelt de tegel: de ribben in de hal zijn van de steen van de gevel
            zelfde = tc.get("zelfde", {}).get(gr["mat"])
            if zelfde:
                bakmat = bpy.data.materials[zelfde]
            maat = tc["maat_m"].get(bakmat.name, tc["standaard_m"])
            bakmat, stenen = losse_stenen(bakmat, maat, cfg)
            if zelfde and stenen:
                stenen["golf_m"] = 0.0          # om een rib of zuiltje liggen de lagen recht
            plat = gr["mat"] in ("kassei", "trottoir", "trottoirband", "zink", "tegel", "perron", "ballast", "ballast_spoor", "overpad") or gr["mat"].startswith("perron_")
            coord = coords.get(zelfde or gr["mat"], "gevel")
            # Tegels veranderen zelden: bewaard in three/cache/tegels (niet in git), met als sleutel een hash
            # van de knopen van het materiaal en de bakinstellingen. THREE_TEGELS_OPNIEUW=1 bakt alles opnieuw.
            tegel_px = tc.get("px_per_materiaal", {}).get(bakmat.name, tc["px"])
            sleutel = _vingerafdruk(bakmat, (list(maat), coord, tegel_px, tc["samples"], plat, BAKVLAK_M))
            e["tegel"] = tegel_uit_cache(bakmat, sleutel, tegelcache, tex)
            bron = "cache"
            if e["tegel"] is None:
                with Verborgen(scene):
                    e["tegel"] = bak_tegel(scene, bakker, bakmat, maat, coord, tegel_px, tc["samples"], plat, tex)
                tegel_in_cache(bakmat, sleutel, tegelcache, tex, e["tegel"])
                bron = "gebakken"
            if stenen:
                e["tegel"]["stenen"] = stenen
            e["kleur"] = [x * e.get("tint", 1) for x in e["tegel"]["gemiddeld"]]
            _log(f"tegel {gr['mat']} ({bron}): {time.time() - tb:.1f} s, gemiddeld {[round(x, 3) for x in e['kleur']]}")
        materialen[gr["mat"]] = e
    for gr in actief:
        if gr["mat"] in uniek and gr["soort"] == "lm":
            # op het vlak zelf gebakken: de sleutel is het materiaal en de vorm van het vlak
            tb = time.time()
            mat = bpy.data.materials[gr["mat"]]
            sleutel = _materiaal_hash(mat, (gr["naam"], uniek[gr["mat"]], tc["samples"], _gaas_hash(gr["ob"].data)))[:20]
            tegel = tegel_uit_cache(mat, sleutel, tegelcache, tex)
            bron = "cache"
            if tegel is None:
                tegel = bak_uniek(scene, bakker, gr, uniek[gr["mat"]], tex, tc["samples"])
                tegel_in_cache(mat, sleutel, tegelcache, tex, tegel)
                bron = "gebakken"
            materialen[gr["mat"]]["tegel"] = tegel
            materialen[gr["mat"]]["kleur"] = tegel["gemiddeld"]
            _log(f"uniek {gr['naam']} ({bron}): {tegel['px']} px, {time.time() - tb:.1f} s")

    maten = lichte_tegelmaten(tex, cfg["licht_versie"])
    with open(os.path.join(uit, "tegels_licht.json"), "w") as f:
        json.dump(maten, f, indent=1)
    _log(f"lichte versie: {sum(1 for v in maten.values() if v < cfg['licht_versie']['tegel_px'])} van de {len(maten)} tegelbeelden kleiner, samen {sum(v * v for v in maten.values()) * 4 / 3e6:.1f} miljoen texels")
    stap("tegels")
    # 2. licht: per zone uit de cache, of per soort in één keer bakken (bak_licht)
    lamp = bpy.data.objects["zon"]
    if volledig:
        os.makedirs(os.path.join(uit, "kleur"), exist_ok=True)
        for zone, soort in (("binnen", "lm"), ("binnen", "vc"), ("buiten", "lm"), ("buiten", "vc")):
            for stel in porties([gr for gr in actief if (gr["zone"], gr["soort"]) == (zone, soort)]):
                kleuren = bak_licht(scene, bakker, stel, lc, monsters, lamp, alleen_kleur=True)
                for gr in stel:
                    t = kleuren.pop(gr["naam"])
                    if soort == "lm":
                        np.savez_compressed(os.path.join(uit, "kleur", gr["naam"] + ".npz"), **t)
                        gr["lm"] = {"px": gr["lm_px"]}
                        if "ruw" in t:
                            gr["lm_ruw"] = True
                    else:       # met het gaas mee: bij het wegschrijven krijgen punten op een scherpe rand er een nummer bij
                        k = np.concatenate([np.clip(t["kleur"].astype(np.float32), 0, 1), np.ones((len(t["kleur"]), 1), dtype=np.float32)], axis=1)
                        laag = bakker.laag(gr["ob"].data)
                        laag.data.foreach_set("color", np.ascontiguousarray(k, dtype=np.float32).ravel())
                        gr["ob"].data.color_attributes.active_color = laag
                        gr["vc"] = {}
        stap("kleur per plek")
    tussen = {}
    for zone in () if volledig else ("binnen", "buiten"):
        delen = [gr for gr in actief if gr["zone"] == zone and gr["soort"] != "glas"]
        vormen = {gr["naam"]: _gaas_hash(gr["ob"].data) for gr in delen}
        licht = licht_uit_cache(lichtcache, zone, sleutels[zone], vormen) if zone in sleutels else {}
        over = [gr for gr in delen if gr["naam"] not in licht]
        if licht:
            _log(f"licht {zone}: uit de cache ({len(licht)} groepen)" + (f", andere vorm en dus opnieuw: {', '.join(gr['naam'] for gr in over)}" if over else ""))
        tussen_licht = Tussen(lichtcache, zone, sleutels[zone], vormen) if zone in sleutels and over else None
        for soort in ("lm", "vc"):
            stel = [gr for gr in over if gr["soort"] == soort]
            if stel:
                licht.update(bak_licht(scene, bakker, stel, lc, monsters, lamp, tussen_licht))
        if zone in sleutels and delen and len(over) == len(delen):      # nooit een halve zone over een hele heen
            licht_in_cache(lichtcache, zone, sleutels[zone], licht, vormen, cc["licht_versies"])
        if tussen_licht:
            tussen_licht.klaar()
        tussen.update(licht)

    stap("licht bakken")
    # 3. lichtkaarten en hoekpuntkleuren samenstellen
    eenheid = zon["eenheid"]
    for gr in actief:
        if gr["soort"] == "glas" or volledig:
            continue
        t = tussen.pop(gr["naam"])
        t = uitpakken(t) if gr["soort"] == "lm" else {k: a_.astype(np.float32) for k, a_ in t.items()}
        if os.environ.get("THREE_DEBUG"):
            np.savez_compressed(os.path.join(os.environ["THREE_DEBUG"], gr["naam"] + ".npz"), **t)
        gem = np.array(materialen[gr["mat"]].get("kleur", [0.5, 0.5, 0.5]), dtype=np.float32)
        gem = np.maximum(gem, 0.005)
        # de lagen: achtervoegsel -> licht. Zonder lagen staat alles in de eerste.
        lagen = {"": t["hemel"], "_zon": t["zon"]} if "hemel" in t else {"": t["ind"] + t["dir"]}
        if gr["soort"] == "lm":
            masker = t["masker"]
            verh = t["kleur"] / gem
            if gr["mat"] in uniek:
                verh = np.ones_like(verh)                 # de kleur staat al in de eigen textuur
            verh, _ = _vervaag_masker(verh, masker, lc["vervaag_kleur"])
            for achter, licht in lagen.items():
                licht = licht / eenheid                   # in de eenheid van de zon in de kijker
                if lc.get("ontruis", True) and masker.any():
                    to = time.time()
                    licht = _ontruis(licht, masker, tijdelijk, t.get("normaal"))
                    ontruis_s[0] += time.time() - to
                licht, _ = _vervaag_masker(licht, masker, lc.get(f"vervaag_licht_{gr['zone']}", lc["vervaag_licht"]))
                lm = licht * np.clip(verh, 0, 4)
                lm = _vul_op(lm, masker)
                schaal = float(np.percentile(lm[masker], 99.7)) if masker.any() else 1.0
                schaal = max(schaal, 1e-4)
                # opslag: sRGB van lm / schaal, en een tweede kanaal: de vochtigheid van de bestrating
                enc = _naar_srgb(lm / schaal)
                bestand = f"lm_{gr['naam']}{achter}.png"
                if "ruw" in t and not achter:
                    ruw = _vul_op(t["ruw"][..., :1], masker)[..., 0]
                    rg = np.clip(ruw / max(float(np.median(ruw[masker])), 1e-3), 0, 1.5) / 1.5
                    _bewaar(os.path.join(tex, bestand), np.concatenate([enc, rg[..., None]], axis=2))
                    gr["lm_ruw"] = True
                else:
                    _bewaar(os.path.join(tex, bestand), enc)
                if achter:
                    gr["lm"]["zon"] = {"bestand": bestand, "schaal": schaal}
                else:
                    gr["lm"] = {"bestand": bestand, "px": gr["lm_px"], "schaal": schaal}
                # gemiddelde helderheid van deze laag, voor de belichting in de kijker
                gem_licht.setdefault((gr["zone"], achter), []).append(
                    (sum(p_.area for p_ in gr["ob"].data.polygons), float((licht[masker] @ [0.2126, 0.7152, 0.0722]).mean()) if masker.any() else 0.0))
                dekking = float(masker.mean())
                _log(f"lichtkaart {gr['naam']}{achter}: {gr['lm_px']} px, {dekking:.0%} gebruikt (eilanden {gr.get('uv_dekking', 0):.0%} van de UV), schaal {schaal:.3f}")
        else:
            verh = np.clip(t["kleur"] / gem, 0, 4)
            me = gr["ob"].data
            for achter, licht in lagen.items():
                vc = _effen_hoekpunten(me, licht / eenheid, lc.get("effen_hoekpunten", 0)) * verh
                schaal = float(np.percentile(vc, 99.7)) if len(vc) else 1.0
                schaal = max(schaal, 1e-4)
                v = np.clip(vc / schaal, 0, 1)
                if achter:
                    # Als wortel opgeslagen: dan houden de donkere waarden genoeg stappen over bij het inpakken.
                    at = me.attributes.get("_zon") or me.attributes.new("_zon", "FLOAT_VECTOR", "POINT")
                    at.data.foreach_set("vector", np.ascontiguousarray(np.sqrt(v), dtype=np.float32).ravel())
                    gr["vc"]["zon"] = schaal
                    continue
                at = bakker.laag(me)        # gebakken op het samengevoegde object, of uit de cache
                v = np.concatenate([v, np.ones((len(v), 1), dtype=np.float32)], axis=1)
                at.data.foreach_set("color", np.ascontiguousarray(v, dtype=np.float32).ravel())
                me.color_attributes.active_color = at
                gr["vc"] = {"schaal": schaal}
    bakker.opruimen()

    _log(f"ontruisen samen: {ontruis_s[0]:.0f} s")
    stap("lichtkaarten samenstellen (ontruisen, vervagen, opvullen, PNG)")
    # 4. rondom-beelden: lucht (achtergrond), spiegeling buiten, spiegeling binnen
    oc = cfg["omgeving"]
    lucht_obs = []
    rondom(scene, (0, 0, 2), os.path.join(uit, "hemel.hdr"), oc["hemel_px"], zichtbaar=[], samples=32)
    hemel_schaal = hemel_png(os.path.join(uit, "hemel.hdr"), tex)
    plein = [gr["ob"] for gr in actief if gr["zone"] == "buiten" and gr["mat"] in ("kassei", "trottoir", "trottoirband", "rail")]
    rondom(scene, tuple(oc["spiegel_buiten_m"]), os.path.join(uit, "spiegel_buiten.hdr"), oc["spiegel_px"], zichtbaar=plein + lucht_obs, samples=64)
    # de plassen op het plein: alles zichtbaar, vlak boven de grond (zoals het beeld in een plas)
    plein_m = (oc["spiegel_buiten_m"][0], oc["spiegel_buiten_m"][1], 0.3)
    rondom(scene, plein_m, os.path.join(uit, "spiegel_plein.hdr"), oc["spiegel_px"], zichtbaar=None, samples=64)
    halmidden = ((p.a + p.b) / 2, p.hart, p.z + 2.6)
    # een groter beeld krijgt per punt minder stralen: de ruis gaat er daarna uit (zie ontruis_rondom)
    monsters = lambda px: max(48, 256 * 512 // px * 512 // px)
    rondom(scene, halmidden, os.path.join(uit, "spiegel_binnen.hdr"), oc["spiegel_px"], zichtbaar=None, samples=monsters(oc["spiegel_px"]))
    for naam, plek in oc.get("spiegel_extra_m", {}).items():        # plekken met een eigen omgeving: onder de kap, in de tunnel
        px = oc.get("spiegel_px_extra", {}).get(naam, oc["spiegel_px"])
        rondom(scene, tuple(plek), os.path.join(uit, f"spiegel_{naam}.hdr"), px, zichtbaar=None, samples=monsters(px))

    # het zeskantige glas-in-lood (gemaakt in interieur_materialen.tegelbeeld, geen foto)
    patroon_png(tex)

    stap("rondom-beelden")
    # 5. export
    for gr in actief:
        _voor_export(gr)
    for zone in ("buiten", "binnen"):
        obs = [gr["ob"] for gr in actief if gr["zone"] == zone]
        if obs:
            _exporteer(obs, os.path.join(uit, f"{zone}.glb"), kleuren=True, heel=volledig)
            _log(f"{zone}.glb: {os.path.getsize(os.path.join(uit, zone + '.glb')) / 1e6:.1f} MB, {sum(sum(len(p_.vertices) - 2 for p_ in o.data.polygons) for o in obs)} driehoeken")
    # lichte versie: het snijwerk en smeedwerk ingeklapt (de kleuren per hoekpunt gaan mee)
    lv = cfg["licht_versie"]
    deel, heel, schaal = ({}, {}, 0.0) if volledig else inklap_licht(actief, lv)
    _log(f"lichte versie: inklappen met factor {schaal:.2f}")
    for zone in () if volledig else ("buiten", "binnen"):
        obs = []
        for gr in actief:
            if gr["zone"] != zone:
                continue
            ob = gr["ob"]
            if gr["naam"] in deel:
                _kies(ob)
                m = ob.modifiers.new("licht", "DECIMATE")
                m.ratio = deel[gr["naam"]]
                if gr["naam"] in heel:
                    m.ratio = _spaar_kleine_stukken(ob, m, heel[gr["naam"]])
                bpy.ops.object.modifier_apply(modifier=m.name)
            obs.append(ob)
        if obs:
            _exporteer(obs, os.path.join(uit, f"{zone}_licht.glb"), kleuren=True)
            _log(f"{zone}_licht.glb: {os.path.getsize(os.path.join(uit, zone + '_licht.glb')) / 1e6:.1f} MB, {sum(sum(len(p_.vertices) - 2 for p_ in o.data.polygons) for o in obs)} driehoeken")

    stap("export en lichte versie")
    # 6. scene.json
    hal = {"x": [p.l, p.h], "y": [p.v, p.achter], "z": [p.z, p.midtop]}
    standpunten = {s["naam"]: s for s in g.get("standpunt", [])}
    manifest = {
        "gebouwd": time.strftime("%Y-%m-%d %H:%M"),
        "zon": {"richting": _naar_three(zon["naar_zon"]), "kleur": zon["kleur"], "sterkte": zon["sterkte"]},
        "hemel_vlak": zon["hemel_vlak"],            # hemellicht op een open, liggend vlak
        # gemiddelde helderheid per laag en zone (naar oppervlak): zoveel stops donkerder wordt het als de zon weg is
        "licht_lagen": {z: {("zon" if a else "hemel"): sum(o * v for o, v in lijst) / max(sum(o for o, _ in lijst), 1e-6)
                            for (zz, a), lijst in gem_licht.items() if zz == z} for z in lc.get("lagen", [])},
        "detail": cfg.get("detail", {}),
        "belichting": g["licht"].get("belichting", 0.0),
        "eenheid": eenheid,                         # delen door dit getal geeft licht in de eenheid van de zon in de kijker
        # binnen zoals de gebakken hal van de demopagina: [web] bak_belichting_interieur_stops, ten opzichte van buiten
        # met daarbij wat de hal donkerder werd sinds de dichte perronkap ([belichting] in three/instellingen.toml)
        "belichting_binnen": g.get("web", {}).get("bak_belichting_interieur_stops", 4.3) - g["licht"].get("belichting", 0.0) + cfg.get("belichting", {}).get("hal_erbij_stops", 0.0),
        "belichting_kap": cfg.get("belichting", {}).get("kap_stops", 0.0),
        "kap_three": kap_doos(g),
        "hal": hal,
        "hal_three": {"min": _naar_three((p.l, p.achter, p.z - 0.5)), "max": _naar_three((p.h, p.v - 3.2, p.midtop))},
        "halmidden": _naar_three(halmidden),
        "materialen": materialen,
        "groepen": {gr["naam"]: {k: v for k, v in gr.items() if k in ("zone", "mat", "soort", "lm", "vc", "lm_ruw", "wijzer", "ornament", "ornament_plek", "standpunt")} for gr in actief},
        "standpunten_blender": {k: {kk: vv for kk, vv in v.items() if isinstance(vv, (int, float, list, str))} for k, v in standpunten.items()},
        "omgeving": {"hemel": "hemel.png", "hemel_schaal": hemel_schaal, "spiegel_buiten": "spiegel_buiten.hdr", "spiegel_binnen": "spiegel_binnen.hdr", "spiegel_plein": "spiegel_plein.hdr",
                     "spiegel_buiten_m": _naar_three(oc["spiegel_buiten_m"]), "spiegel_binnen_m": _naar_three(halmidden),
                     "spiegel_extra_m": {naam: _naar_three(plek) for naam, plek in oc.get("spiegel_extra_m", {}).items()}},
    }
    if "binnen_ruitjes_lm" in manifest["groepen"]:
        # Kijk naar het raam van F33161. Gebruik de detailknop zonder de tien bestaande plekken te verplaatsen.
        manifest["groepen"]["binnen_ruitjes_lm"].update(ornament="makkum", standpunt={
            "naam": "Tegelwand", "pos": [-6.46, 3.38, 1.98], "doel": [-7.41, 1.09, 1.345], "fov": 39, "binnen": True})
    with open(os.path.join(uit, "scene.json"), "w") as f:
        json.dump(manifest, f, indent=1, ensure_ascii=False)
    _log(f"KLAAR in {time.time() - t0:.0f} s; uitvoer in {uit}")
