"""Uitvoer voor de three.js-kijker (map three/): buitenkant en hal in één scène.

Aanpak (zie three/LOGBOEK_THREE.md):
- De zon komt live in de kijker, met echte schaduwen. Gebakken wordt alleen wat de browser niet zelf
  kan uitrekenen: het licht van de hemel en al het weerkaatste licht (ook dat van de zon), per
  materiaal in een lichtkaart (grote vlakken) of per hoekpunt (snijwerk, smeedwerk, kleine vlakken).
- Het materiaal zelf komt uit herhalende detailtexturen (kleur, reliëf, ruwheid), op een vlak gebakken
  uit dezelfde procedurele materialen als de renders, en naadloos gemaakt. Grote verschillen (roet,
  aanslag, herstelde plekken) zitten als verhouding in de lichtkaart.
- Alles in meters en met dezelfde materialen als bouw.py: geen maat of vorm wordt hier veranderd.

Uitvoer in <uit>/: buiten.glb, binnen.glb (en *_licht.glb), texturen als PNG, rondom-beelden en
scene.json met alles wat de kijker nodig heeft. three/gereedschap/pak.mjs maakt er de site van.
"""
import json
import math
import os
import tempfile
import time
import tomllib

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector

from . import three_scene

BETR_CODE = {"A": 0.0, "B": 1.0, "C": 2.0, "omgeving": 3.0}


def _log(*a):
    print("THREE:", *a, flush=True)


def lees_instellingen(hier):
    # THREE_INSTELLINGEN=<pad>: een ander instellingenbestand, voor proeven (bijvoorbeeld meer monsters)
    with open(os.environ.get("THREE_INSTELLINGEN") or os.path.join(hier, "three", "instellingen.toml"), "rb") as f:
        return tomllib.load(f)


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
    _log(f"zon als lamp: {s:.2f} W/m2, kleur {tuple(round(float(x), 3) for x in lamp.color)}, één eenheid = {een:.4f}")
    return {"sterkte": s, "kleur": [float(x) for x in lamp.color], "naar_zon": list(naar_zon), "eenheid": een}


# ---------------------------------------------------------------- verdelen in groepen

def _kies(ob):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def _knip(me, grens):
    x0, x1, y0, y1 = grens
    bm = bmesh.new()
    bm.from_mesh(me)
    for (co, no) in (((x0, 0, 0), (-1, 0, 0)), ((x1, 0, 0), (1, 0, 0)), ((0, y0, 0), (0, -1, 0)), ((0, y1, 0), (0, 1, 0))):
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, clear_outer=True, clear_inner=False)
    bm.to_mesh(me)
    bm.free()


def verdeel(buiten, binnen, cfg, g):
    """Snijdt alle bouwdelen in groepen (zone, materiaal, soort). soort: lm (lichtkaart), vc (licht per
    hoekpunt) of glas. Elke groep wordt één object; de betrouwbaarheid gaat mee als attribuut _betr."""
    lc = cfg["licht"]
    glas = set(cfg["glas"]["materialen"])
    weg = set(cfg["weglaten"]["binnen"])
    stukken = {}       # sleutel -> [objecten]
    bronnen = [("buiten", n, o) for n, o in buiten.items()] + [("binnen", n, o) for n, o in binnen.items() if n.split(".")[0] not in weg]
    vooraf = cfg.get("inklap_vol", {})
    mallen = {}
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
        if naam in ("plein", "stoffering") and "plein_grens_m" in g.get("web", {}):
            _knip(me, g["web"]["plein_grens_m"])
        code = BETR_CODE.get(ob.get("betrouwbaarheid", "omgeving"), 3.0)
        at = me.attributes.new("_betr", "FLOAT", "POINT")
        at.data.foreach_set("value", np.full(len(me.vertices), code, dtype=np.float32))
        bm = bmesh.new()
        bm.from_mesh(me)
        namen = [m.name if m else "-" for m in me.materials]
        sleutels = {}
        for f in bm.faces:
            mat = namen[f.material_index]
            if mat in glas:
                soort = "glas"
            else:
                opp = f.calc_area()
                lang = max((e.calc_length() for e in f.edges), default=0.0)
                breed = opp / lang if lang > 0 else 0.0
                soort = "lm" if (opp >= lc["lm_min_opp_m2"] and breed >= lc["lm_min_breedte_m"]) else "vc"
            sleutels.setdefault((zone, mat, soort), []).append(f.index)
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
        ob.hide_render = True
        ob.hide_viewport = True
    groepen = {}
    for (zone, mat, soort), obs in stukken.items():
        for o in bpy.context.view_layer.objects:
            o.select_set(False)
        for o in obs:
            o.select_set(True)
        bpy.context.view_layer.objects.active = obs[0]
        if len(obs) > 1:
            bpy.ops.object.join()
        ob = bpy.context.view_layer.objects.active
        naam = f"{zone}_{mat}_{soort}"
        ob.name = naam
        ob.data.name = naam
        # alleen het eigen materiaal houden
        me = ob.data
        m = bpy.data.materials[mat] if mat in bpy.data.materials else None
        me.materials.clear()
        if m is not None:
            me.materials.append(m)
        me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), dtype=np.int32))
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
    (gevels, ook schuine daken), of u = x, v = y (wat plat ligt). Voor 'patroon': het verband zelf."""
    me = gr["ob"].data
    n = len(me.loops)
    if n == 0:
        return
    laag = me.uv_layers.get("Detail") or me.uv_layers.new(name="Detail")
    if coord == "patroon" and "Patroon" in me.attributes:
        co = np.empty(n * 3, dtype=np.float32)
        me.attributes["Patroon"].data.foreach_get("vector", co)
        laag.data.foreach_set("uv", np.ascontiguousarray(co.reshape(-1, 3)[:, :2]).ravel())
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
    uv[:, 0] = np.where(plat, pos[:, 0], pos[:, 0] + pos[:, 1])
    uv[:, 1] = np.where(plat, pos[:, 1], pos[:, 2])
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
    """Voor een vloer die plat ligt (de tegelvloer): de lichtkaart-UV recht van boven, de hele kaart gevuld."""
    me = gr["ob"].data
    vi = np.empty(len(me.loops), dtype=np.int32)
    me.loops.foreach_get("vertex_index", vi)
    pos = np.empty(len(me.vertices) * 3, dtype=np.float32)
    me.vertices.foreach_get("co", pos)
    pos = pos.reshape(-1, 3)[vi]
    lo, hi = pos[:, :2].min(axis=0), pos[:, :2].max(axis=0)
    rand = 4.0 / px
    uv = rand + (pos[:, :2] - lo) / np.maximum(hi - lo, 1e-6) * (1 - 2 * rand)
    laag = me.uv_layers.get("LM") or me.uv_layers.new(name="LM")
    laag.data.foreach_set("uv", np.ascontiguousarray(uv, dtype=np.float32).ravel())
    gr["lm_px"] = px
    return px


def lm_uv(gr, px_per_m, lo, hi):
    """UV-laag 'LM' voor de lichtkaart; geeft de grootte van de kaart in pixels."""
    ob = gr["ob"]
    me = ob.data
    opp = sum(p.area for p in me.polygons)
    px = _pow2(math.sqrt(opp / 0.55) * px_per_m, lo, hi)
    laag = me.uv_layers.get("LM") or me.uv_layers.new(name="LM")
    me.uv_layers.active = laag
    _kies(ob)
    marge = min(0.02, 3.0 / px)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=marge, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)

    def pak(marge):
        bpy.ops.uv.select_all(action="SELECT")
        try:
            bpy.ops.uv.pack_islands(rotate=True, rotate_method="AXIS_ALIGNED", scale=True, margin_method="FRACTION", margin=marge, shape_method="CONCAVE")
        except TypeError:
            bpy.ops.uv.pack_islands(margin=marge)

    pak(marge)
    # Veel kleine eilanden (lijsten, profielen) hebben elk een marge van 3 texels nodig; dan krimpen ze en
    # blijft het grootste deel van de kaart leeg (natuursteen buiten: 2%). Dan de kaart groter en de marge
    # naar verhouding kleiner, tot ongeveer een zesde gevuld is.
    for _ in range(3):
        bpy.ops.object.mode_set(mode="OBJECT")
        dekking = _uv_dekking(ob.data)
        if dekking >= 0.16 or px >= hi:
            break
        px = min(hi, px * 2)
        marge = min(0.02, 3.0 / px)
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
        bpy.ops.object.bake(**kw)
        a = np.empty(px * px * 4, dtype=np.float32)
        im.pixels.foreach_get(a)
        bpy.data.images.remove(im)
        return np.nan_to_num(a.reshape(px, px, 4), nan=0.0, posinf=0.0, neginf=0.0)

    def hoekpunten(self, ob, soort, passen, samples):
        me = ob.data
        at = me.color_attributes.get("THREE_VC") or me.color_attributes.new("THREE_VC", "FLOAT_COLOR", "POINT")
        me.color_attributes.active_color = at
        try:
            me.attributes.active_color = at
        except Exception:
            pass
        _kies(ob)
        self.scene.cycles.samples = samples
        kw = dict(type=soort, margin=0, use_clear=True, target="VERTEX_COLORS")
        if passen:
            kw["pass_filter"] = set(passen)
        bpy.ops.object.bake(**kw)
        a = np.empty(len(me.vertices) * 4, dtype=np.float32)
        at.data.foreach_get("color", a)
        return np.nan_to_num(a.reshape(-1, 4), nan=0.0)

    def opruimen(self):
        for naam, n in self.knopen.items():
            m = bpy.data.materials.get(naam)
            if m:
                m.node_tree.nodes.remove(n)
        self.knopen = {}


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
    if s > 0:
        uit["gloed"] = [float(c) * s for c in b.inputs["Emission Color"].default_value[:3]]
    kleur = b.inputs["Base Color"]
    if not kleur.is_linked:
        uit["kleur"] = [float(c) for c in kleur.default_value[:3]]
    uit["effen"] = not (kleur.is_linked or b.inputs["Roughness"].is_linked or b.inputs["Normal"].is_linked)
    return uit


def _naadloos(a, n_u, n_v):
    """a: bakbeeld van 2 x 2 tegels (rij 0 = onder). Geeft één naadloze tegel: aan de randen loopt het
    beeld over in de tegel ernaast, die hetzelfde patroon heeft maar andere ruis."""
    h, w = a.shape[:2]
    th, tw = h // 2, w // 2

    def weging(n, rand=0.3):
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
    import hashlib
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


def tegel_uit_cache(mat, sleutel, cache, map_uit):
    """Kopieert een eerder gebakken tegel uit de cache; geeft de gegevens of None."""
    import shutil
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
    import shutil
    m = os.path.join(cache, f"{mat.name}_{sleutel}")
    os.makedirs(m, exist_ok=True)
    for k in ("kleur", "nr"):
        shutil.copyfile(os.path.join(map_uit, d[k]), os.path.join(m, d[k]))
    with open(os.path.join(m, "tegel.json"), "w") as f:
        json.dump(d, f, indent=1)


def bak_tegel(scene, bakker, mat, maat, coord, px, samples, plat, map_uit):
    """Bakt kleur, ruwheid en reliëf van één materiaal op een vlak van 2 x 2 tegels, ver weg van alles,
    en maakt er een naadloze tegel van. Geeft bestanden en gemiddelden."""
    W, H = maat
    me = bpy.data.meshes.new("tegelvlak")
    if plat:
        z0, x0, y0 = 3.0, -3000.0, -3000.0
        v = [(x0, y0, z0), (x0 + 2 * W, y0, z0), (x0 + 2 * W, y0 + 2 * H, z0), (x0, y0 + 2 * H, z0)]
    else:
        y0, z0 = -3000.0, 8.0
        x0 = -y0     # u = x + y begint dan bij 0
        v = [(x0, y0, z0), (x0 + 2 * W, y0, z0), (x0 + 2 * W, y0, z0 + 2 * H), (x0, y0, z0 + 2 * H)]
    me.from_pydata(v, [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(name="UVMap")
    uv.data.foreach_set("uv", [0, 0, 1, 0, 1, 1, 0, 1])
    if coord == "patroon":
        at = me.attributes.new("Patroon", "FLOAT_VECTOR", "CORNER")
        at.data.foreach_set("vector", [0, 0, 0, 2 * W, 0, 0, 2 * W, 2 * H, 0, 0, 2 * H, 0])
    me.materials.append(mat)
    ob = bpy.data.objects.new("tegelvlak", me)
    scene.collection.objects.link(ob)
    groot = px * 2
    kleur = bakker.beeld(ob, "DIFFUSE", ("COLOR",), groot, "UVMap", samples, marge=0)[..., :3]
    ruw = bakker.beeld(ob, "ROUGHNESS", None, groot, "UVMap", samples, marge=0)[..., :1]
    nor = bakker.beeld(ob, "NORMAL", None, groot, "UVMap", samples, marge=0, normaal=True)[..., :3]
    bpy.data.objects.remove(ob)
    bpy.data.meshes.remove(me)
    k = _naadloos(kleur, 2, 2)
    r = _naadloos(ruw, 2, 2)
    n = _naadloos(nor * 2 - 1, 2, 2)
    n /= np.maximum(np.linalg.norm(n, axis=2, keepdims=True), 1e-6)
    gem = k.reshape(-1, 3).mean(axis=0)
    gem_r = float(r.mean())
    basis = os.path.join(map_uit, f"tegel_{mat.name}")
    _bewaar(basis + "_kleur.png", _naar_srgb(k))
    # reliëf (xy) en ruwheid in één beeld: R, G = normaal, B = ruwheid
    _bewaar(basis + "_nr.png", np.concatenate([n[..., :2] * 0.5 + 0.5, r], axis=2))
    return {"kleur": os.path.basename(basis + "_kleur.png"), "nr": os.path.basename(basis + "_nr.png"),
            "gemiddeld": [float(x) for x in gem], "ruw_gemiddeld": gem_r, "maat_m": [W, H], "coord": coord}


def bak_uniek(scene, bakker, gr, ppm, map_uit, samples):
    """Kleur, reliëf en ruwheid op het vlak zelf, in de UV van de lichtkaart (voor de tegelvloer)."""
    ob = gr["ob"]
    me = ob.data
    opp = sum(p.area for p in me.polygons)
    px = _pow2(math.sqrt(opp) * ppm, 512, 4096)
    kleur = bakker.beeld(ob, "DIFFUSE", ("COLOR",), px, "LM", samples, marge=8)
    ruw = bakker.beeld(ob, "ROUGHNESS", None, px, "LM", 1, marge=8)[..., :1]
    nor = bakker.beeld(ob, "NORMAL", None, px, "LM", samples, marge=8, normaal=True)[..., :3]
    basis = os.path.join(map_uit, f"uniek_{gr['naam']}")
    n = nor * 2 - 1
    _bewaar(basis + "_kleur.png", _naar_srgb(kleur[..., :3]))
    _bewaar(basis + "_nr.png", np.concatenate([n[..., :2] * 0.5 + 0.5, ruw], axis=2))
    gem = kleur[..., :3].reshape(-1, 3)[kleur[..., 3].ravel() > 0.5].mean(axis=0) if (kleur[..., 3] > 0.5).any() else np.array([0.5, 0.5, 0.5])
    return {"kleur": os.path.basename(basis + "_kleur.png"), "nr": os.path.basename(basis + "_nr.png"), "px": px,
            "gemiddeld": [float(x) for x in gem], "ruw_gemiddeld": float(ruw.mean()), "coord": "lm"}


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

def _exporteer(obs, pad, kleuren):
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
              export_image_format="NONE", export_draco_mesh_compression_enable=True,
              export_draco_mesh_compression_level=6, export_draco_position_quantization=16,
              export_draco_normal_quantization=10, export_draco_texcoord_quantization=14,
              export_draco_color_quantization=10, export_draco_generic_quantization=8)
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
        if naam.startswith(".") or naam in ("position", "sharp_face", "sharp_edge", "material_index", "_betr", "THREE_VC") or a.domain == "CORNER" and a.data_type == "FLOAT2":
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


def _naar_three(v):
    """Blender (z omhoog) naar three.js / glTF (y omhoog)."""
    return [float(v[0]), float(v[2]), float(-v[1])]


# ---------------------------------------------------------------- het geheel

def maak(g, a, hier):
    t0 = time.time()
    cfg = lees_instellingen(hier)
    lc = cfg["licht"]
    uit = a.uit if a.uit and not a.uit.endswith("voorbeeld") else os.path.join(hier, "three", "uit")
    tex = os.path.join(uit, "tex")
    os.makedirs(tex, exist_ok=True)
    tijdelijk = tempfile.mkdtemp(prefix="three_")
    tegelcache = os.path.join(hier, "three", "cache", "tegels")
    os.makedirs(tegelcache, exist_ok=True)
    stap_t = [time.time()]
    ontruis_s = [0.0]

    def stap(naam):
        # tijd per stap in het log, om te zien waar de bouwtijd blijft
        nu = time.time()
        _log(f"STAP {naam}: {nu - stap_t[0]:.0f} s")
        stap_t[0] = nu
    alleen = set(filter(None, os.environ.get("THREE_ALLEEN", "").split(",")))

    from . import render
    scene, buiten, binnen, p, B, Bi = three_scene.bouw(g)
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
            if not any(s in n for s in alleen):
                gr["ob"].hide_render = False
                gr["weg"] = True
        _log("proef: alleen", sorted(n for n, gr in groepen.items() if not gr.get("weg")))
    actief = [gr for gr in groepen.values() if not gr.get("weg")]

    # UV's
    uniek = cfg.get("uniek", {})
    coords = cfg["tegel"].get("coord", {})
    for gr in actief:
        if gr["soort"] == "glas":
            glas_uv(gr)
            continue
        detail_uv(gr, coords.get(gr["mat"], "gevel"))
        if gr["soort"] == "lm":
            vloer = gr["zone"] == "buiten" and gr["mat"] in ("kassei", "trottoir", "perron", "kapdak", "kapglas")
            dicht = lc["lm_px_per_m_vloer_buiten"] if vloer else lc["lm_px_per_m_" + gr["zone"]]
            if gr["zone"] == "buiten" and gr["mat"] in ("kassei", "trottoir"):
                dicht = lc.get("lm_px_per_m_plein", dicht)      # fijn genoeg voor de plassen
            if gr["mat"] in uniek:
                vlak_uv(gr, 1024)
            else:
                lm_uv(gr, dicht, lc["lm_min_px"], lc["lm_max_px"])

    bakker = Bakker(scene)
    stap("scène, verdelen en UV's")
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
        if not e["effen"]:
            tb = time.time()
            # De torenspitsen (F7) hebben elk een eigen leimateriaal, lei_spits_<toren>, dat de leien rond de
            # as van die toren legt (materialen.leispits met spits=...). Op het bakvlak, ver van die as, worden
            # de leien dan reusachtig. Bak voor de spitsen daarom het gewone lei_spits: dezelfde leien en
            # kleuren, per vlak gelegd zoals op de spitsjes van de dakkapelletjes.
            bakmat = mat
            if gr["mat"].startswith("lei_spits_") and "lei_spits" in bpy.data.materials:
                bakmat = bpy.data.materials["lei_spits"]
            maat = tc["maat_m"].get(bakmat.name, tc["standaard_m"])
            plat = gr["mat"] in ("kassei", "trottoir", "zink", "tegel", "perron")
            coord = coords.get(gr["mat"], "gevel")
            # Tegels veranderen zelden: bewaard in three/cache/tegels (niet in git), met als sleutel een hash
            # van de knopen van het materiaal en de bakinstellingen. THREE_TEGELS_OPNIEUW=1 bakt alles opnieuw.
            sleutel = _vingerafdruk(bakmat, (list(maat), coord, tc["px"], tc["samples"], plat))
            e["tegel"] = tegel_uit_cache(bakmat, sleutel, tegelcache, tex)
            bron = "cache"
            if e["tegel"] is None:
                e["tegel"] = bak_tegel(scene, bakker, bakmat, maat, coord, tc["px"], tc["samples"], plat, tex)
                tegel_in_cache(bakmat, sleutel, tegelcache, tex, e["tegel"])
                bron = "gebakken"
            e["kleur"] = e["tegel"]["gemiddeld"]
            _log(f"tegel {gr['mat']} ({bron}): {time.time() - tb:.1f} s, gemiddeld {[round(x, 3) for x in e['kleur']]}")
        materialen[gr["mat"]] = e
    for gr in actief:
        if gr["mat"] in uniek and gr["soort"] == "lm":
            materialen[gr["mat"]]["tegel"] = bak_uniek(scene, bakker, gr, uniek[gr["mat"]], tex, tc["samples"])
            materialen[gr["mat"]]["kleur"] = materialen[gr["mat"]]["tegel"]["gemiddeld"]
            _log(f"uniek {gr['naam']}: {materialen[gr['mat']]['tegel']['px']} px")

    stap("tegels")
    # 2. licht: fase A met de zonnelamp (weerkaatst licht en kleur), fase B zonder (hemel direct)
    lamp = bpy.data.objects["zon"]
    tussen = {}
    def monsters(gr, soort):
        # binnen komt bijna al het licht via een of meer weerkaatsingen: meer monsters
        # eerst per zone en soort (binnen_lm), dan per zone, dan algemeen
        return lc.get(f"samples_{soort}_{gr['zone']}_{gr['soort']}", lc.get(f"samples_{soort}_{gr['zone']}", lc[f"samples_{soort}"]))

    for fase in ("A", "B"):
        lamp.hide_render = fase == "B"
        for gr in actief:
            if gr["soort"] == "glas":
                continue
            tb = time.time()
            ob = gr["ob"]
            t = tussen.setdefault(gr["naam"], {})
            if gr["soort"] == "lm":
                px = gr["lm_px"]
                if fase == "A":
                    t["kleur"] = bakker.beeld(ob, "DIFFUSE", ("COLOR",), px, "LM", lc["samples_kleur"], marge=0, alfa=True)
                    t["ind"] = bakker.beeld(ob, "DIFFUSE", ("INDIRECT",), px, "LM", monsters(gr, "indirect"), marge=2)[..., :3]
                    if gr["mat"] in ("kassei", "trottoir", "perron"):
                        t["ruw"] = bakker.beeld(ob, "ROUGHNESS", None, px, "LM", 1, marge=2)[..., 0]
                    if lc.get("ontruis", True):
                        t["normaal"] = bakker.beeld(ob, "NORMAL", None, px, "LM", 1, marge=2, normaal=True, ruimte="OBJECT")[..., :3] * 2 - 1
                else:
                    t["dir"] = bakker.beeld(ob, "DIFFUSE", ("DIRECT",), px, "LM", monsters(gr, "direct"), marge=2)[..., :3]
            else:
                if fase == "A":
                    t["kleur"] = bakker.hoekpunten(ob, "DIFFUSE", ("COLOR",), lc["samples_kleur"])[:, :3]
                    t["ind"] = bakker.hoekpunten(ob, "DIFFUSE", ("INDIRECT",), monsters(gr, "indirect"))[:, :3]
                else:
                    t["dir"] = bakker.hoekpunten(ob, "DIFFUSE", ("DIRECT",), monsters(gr, "direct"))[:, :3]
            _log(f"bak {fase} {gr['naam']}: {time.time() - tb:.0f} s")
    lamp.hide_render = False

    stap("licht bakken")
    # 3. lichtkaarten en hoekpuntkleuren samenstellen
    eenheid = zon["eenheid"]
    for gr in actief:
        if gr["soort"] == "glas":
            continue
        t = tussen.pop(gr["naam"])
        if os.environ.get("THREE_DEBUG"):
            np.savez_compressed(os.path.join(os.environ["THREE_DEBUG"], gr["naam"] + ".npz"), **t)
        gem = np.array(materialen[gr["mat"]].get("kleur", [0.5, 0.5, 0.5]), dtype=np.float32)
        gem = np.maximum(gem, 0.005)
        if gr["soort"] == "lm":
            masker = t["kleur"][..., 3] > 0.5
            licht = (t["ind"] + t["dir"]) / eenheid       # in de eenheid van de zon in de kijker
            if lc.get("ontruis", True) and masker.any():
                to = time.time()
                licht = _ontruis(licht, masker, tijdelijk, t.get("normaal"))
                ontruis_s[0] += time.time() - to
            licht, _ = _vervaag_masker(licht, masker, lc.get(f"vervaag_licht_{gr['zone']}", lc["vervaag_licht"]))
            verh = t["kleur"][..., :3] / gem
            if gr["mat"] in uniek:
                verh = np.ones_like(verh)                 # de kleur staat al in de eigen textuur
            verh, _ = _vervaag_masker(verh, masker, lc["vervaag_kleur"])
            lm = licht * np.clip(verh, 0, 4)
            lm = _vul_op(lm, masker)
            schaal = float(np.percentile(lm[masker], 99.7)) if masker.any() else 1.0
            schaal = max(schaal, 1e-4)
            # opslag: sRGB van lm / schaal, en een tweede kanaal: de vochtigheid van de bestrating
            enc = _naar_srgb(lm / schaal)
            bestand = f"lm_{gr['naam']}.png"
            if "ruw" in t:
                ruw = _vul_op(t["ruw"][..., None], masker)[..., 0]
                rg = np.clip(ruw / max(float(np.median(ruw[masker])), 1e-3), 0, 1.5) / 1.5
                _bewaar(os.path.join(tex, bestand), np.concatenate([enc, rg[..., None]], axis=2))
                gr["lm_ruw"] = True
            else:
                _bewaar(os.path.join(tex, bestand), enc)
            gr["lm"] = {"bestand": bestand, "px": gr["lm_px"], "schaal": schaal}
            dekking = float(masker.mean())
            _log(f"lichtkaart {gr['naam']}: {gr['lm_px']} px, {dekking:.0%} gebruikt (eilanden {gr.get('uv_dekking', 0):.0%} van de UV), schaal {schaal:.3f}")
        else:
            licht = (t["ind"] + t["dir"]) / eenheid
            licht = _effen_hoekpunten(gr["ob"].data, licht, lc.get("effen_hoekpunten", 0))
            verh = np.clip(t["kleur"] / gem, 0, 4)
            vc = licht * verh
            schaal = float(np.percentile(vc, 99.7)) if len(vc) else 1.0
            schaal = max(schaal, 1e-4)
            me = gr["ob"].data
            at = me.color_attributes["THREE_VC"]
            v = np.concatenate([np.clip(vc / schaal, 0, 1), np.ones((len(vc), 1), dtype=np.float32)], axis=1)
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
    rondom(scene, halmidden, os.path.join(uit, "spiegel_binnen.hdr"), oc["spiegel_px"], zichtbaar=None, samples=256)

    # het zeskantige glas-in-lood (gemaakt in interieur_materialen.tegelbeeld, geen foto)
    patroon_png(tex)

    stap("rondom-beelden")
    # 5. export
    for gr in actief:
        _voor_export(gr)
    for zone in ("buiten", "binnen"):
        obs = [gr["ob"] for gr in actief if gr["zone"] == zone]
        if obs:
            _exporteer(obs, os.path.join(uit, f"{zone}.glb"), kleuren=True)
            _log(f"{zone}.glb: {os.path.getsize(os.path.join(uit, zone + '.glb')) / 1e6:.1f} MB, {sum(sum(len(p_.vertices) - 2 for p_ in o.data.polygons) for o in obs)} driehoeken")
    # lichte versie: het snijwerk en smeedwerk ingeklapt (de kleuren per hoekpunt gaan mee)
    lv = cfg["licht_versie"]
    for zone in ("buiten", "binnen"):
        obs = []
        for gr in actief:
            if gr["zone"] != zone:
                continue
            ob = gr["ob"]
            if gr["soort"] == "vc" and len(ob.data.polygons) > 2000:
                _kies(ob)
                m = ob.modifiers.new("licht", "DECIMATE")
                m.ratio = lv["inklap_vc_groot"] if len(ob.data.polygons) > 100000 else lv["inklap_vc"]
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
        "belichting": g["licht"].get("belichting", 0.0),
        # binnen zoals de gebakken hal van de demopagina: [web] bak_belichting_interieur_stops, ten opzichte van buiten
        "belichting_binnen": g.get("web", {}).get("bak_belichting_interieur_stops", 4.3) - g["licht"].get("belichting", 0.0),
        "hal": hal,
        "hal_three": {"min": _naar_three((p.l, p.achter, p.z - 0.5)), "max": _naar_three((p.h, p.v - 3.2, p.midtop))},
        "halmidden": _naar_three(halmidden),
        "materialen": materialen,
        "groepen": {gr["naam"]: {k: v for k, v in gr.items() if k in ("zone", "mat", "soort", "lm", "vc", "lm_ruw", "wijzer")} for gr in actief},
        "standpunten_blender": {k: {kk: vv for kk, vv in v.items() if isinstance(vv, (int, float, list, str))} for k, v in standpunten.items()},
        "omgeving": {"hemel": "hemel.png", "hemel_schaal": hemel_schaal, "spiegel_buiten": "spiegel_buiten.hdr", "spiegel_binnen": "spiegel_binnen.hdr", "spiegel_plein": "spiegel_plein.hdr",
                     "spiegel_buiten_m": _naar_three(oc["spiegel_buiten_m"]), "spiegel_binnen_m": _naar_three(halmidden)},
    }
    with open(os.path.join(uit, "scene.json"), "w") as f:
        json.dump(manifest, f, indent=1, ensure_ascii=False)
    _log(f"KLAAR in {time.time() - t0:.0f} s; uitvoer in {uit}")
