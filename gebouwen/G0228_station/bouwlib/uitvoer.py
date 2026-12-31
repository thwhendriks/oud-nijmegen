"""Uitvoer naar GLB: het volledige model en het lichte webmodel met ingebakken licht.

station.glb      alle geometrie, per bouwdeel een object, effen kleuren per materiaal.
station_web.glb  dezelfde geometrie; per bouwdeel één textuur (hoogstens 2048 x 2048)
                 waarin materiaal, licht en schaduw zijn gebakken. Draco-compressie, JPEG.
                 Drie soorten materiaal, de naam eindigt steeds op de betrouwbaarheid
                 (<soort>_<bouwdeel>_<A|B|C|omgeving>); index.html gebruikt dat voor de knop:
                   web_*      onverlicht: muren, daken, alles wat mat is;
                   webglas_*  de ruiten: spiegelen de lucht (lucht.jpg) in de kijker;
                   webnat_*   het natte plein: gebakken licht plus een live glans, en in de
                              plassen doorzichtig, zodat het gespiegelde gebouw eronder te zien is.
                 Het spiegelbeeld is hetzelfde gaas nog eens, omgekeerd onder het plein
                 (geen extra bestandsgrootte, wel twee keer zoveel driehoeken op het scherm).
lucht.jpg        rondom-opname van lucht en plein, als omgeving voor de spiegelingen.
"""
import math
import os
import time

import bmesh
import bpy
import numpy as np
from mathutils import Matrix


def _kies(ob):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def _kopie(ob, naam):
    me = ob.data.copy()
    nieuw = bpy.data.objects.new(naam, me)
    nieuw.matrix_world = ob.matrix_world.copy()
    for k in ob.keys():
        nieuw[k] = ob[k]
    bpy.context.scene.collection.objects.link(nieuw)
    return nieuw


def _las(me, afstand=0.0005):
    """Voegt samenvallende hoekpunten samen, zodat vlakken eilanden vormen en het bestand kleiner wordt."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=afstand)
    bm.to_mesh(me)
    bm.free()
    me.update()


def _effen_materiaal(m):
    naam = "glb_" + m.name
    if naam in bpy.data.materials:
        return bpy.data.materials[naam]
    e = bpy.data.materials.new(naam)
    e.use_nodes = True
    b = next(n for n in e.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    bron = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    b.inputs["Base Color"].default_value = tuple(m.diffuse_color)
    if bron:
        r = bron.inputs["Roughness"]
        b.inputs["Roughness"].default_value = r.default_value if not r.is_linked else 0.6
        b.inputs["Metallic"].default_value = bron.inputs["Metallic"].default_value
    return e


def _exporteer(obs, pad, draco, jpeg=False, pas_toe=True):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    kw = dict(filepath=pad, export_format="GLB", use_selection=True, export_apply=pas_toe, export_yup=True,
              export_extras=True, export_cameras=False, export_lights=False, export_animations=False,
              export_draco_mesh_compression_enable=draco)
    if draco:
        kw.update(export_draco_mesh_compression_level=6, export_draco_position_quantization=14,
                  export_draco_normal_quantization=10, export_draco_texcoord_quantization=12)
    if jpeg:
        # AUTO: JPEG blijft JPEG, het masker van het plein (PNG met alfa) blijft PNG
        kw.update(export_image_format="AUTO", export_image_quality=82)
    try:
        bpy.ops.export_scene.gltf(**kw)
    except TypeError:
        for k in ("export_image_quality", "export_draco_texcoord_quantization", "export_draco_normal_quantization", "export_draco_position_quantization"):
            kw.pop(k, None)
        bpy.ops.export_scene.gltf(**kw)


def schrijf_glb(objs, pad):
    """Het volledige model: één object per bouwdeel, effen kleur per materiaal, betrouwbaarheid als eigenschap."""
    t0 = time.time()
    kopieen = []
    for naam, ob in objs.items():
        k = _kopie(ob, "glb_" + naam)
        _las(k.data)
        for i, m in enumerate(list(k.data.materials)):
            k.data.materials[i] = _effen_materiaal(m)
        kopieen.append(k)
    _exporteer(kopieen, pad, draco=True)
    drie = sum(sum(len(p.vertices) - 2 for p in k.data.polygons) for k in kopieen)
    for k in kopieen:
        me = k.data
        bpy.data.objects.remove(k)
        bpy.data.meshes.remove(me)
    for ob in objs.values():
        ob.name = ob.name  # namen blijven van de originelen
    print(f"GLB {os.path.basename(pad)}: {drie} driehoeken, {os.path.getsize(pad) / 1e6:.1f} MB, {time.time() - t0:.0f} s")


def _knip_plein(ob, grens):
    """Beperkt het plein voor het webmodel tot de omgeving van het gebouw."""
    x0, x1, y0, y1 = grens
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for (co, no) in (((x0, 0, 0), (-1, 0, 0)), ((x1, 0, 0), (1, 0, 0)), ((0, y0, 0), (0, -1, 0)), ((0, y1, 0), (0, 1, 0))):
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        bmesh.ops.bisect_plane(bm, geom=geom, plane_co=co, plane_no=no, clear_outer=True, clear_inner=False)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


# Plaatsen waar een bezoeker staat, op ooghoogte: onder en voor de luifel op het plein (de middenbouw loopt van -15 tot 15). Onder de
# perronkap speelt hetzelfde, maar daar kost het zoveel driehoeken dat het een eigen keuze is.
OOGPUNTEN = [(x * 2.5, y, 1.65) for y in (-4.5, -8.0, -15.0) for x in range(-7, 8)]


def _in_beeld(boom, hoeken, mid, n, ogen, ver=15.0):
    """Ziet iemand bij een van de oogpunten een stuk van dit vlak? Meetpunten in het midden, bij de hoeken en langs de randen,
    want een muurvlak kan alleen aan zijn onderrand onder de luifel uitkomen."""
    dichtbij = sorted(((o - mid).length, i) for i, o in enumerate(ogen)
                      if abs(o.x - mid.x) < ver and abs(o.y - mid.y) < ver and (o - mid).dot(n) > 0)[:60]
    if not dichtbij:
        return False
    rand = []
    for a, b in zip(hoeken, hoeken[1:] + hoeken[:1]):
        stap = max(1, min(8, int((b - a).length / 0.12)))
        rand += [a.lerp(b, i / stap) for i in range(stap)]
    for c in (mid, *(mid + (h - mid) * f for f in (0.94, 0.5) for h in rand)):
        c = c + n * 0.004
        for _, i in dichtbij:
            d = ogen[i] - c
            if d.dot(n) > 0.02 * d.length and boom.ray_cast(c, d.normalized(), d.length)[0] is None:
                return True
    return False


def _verwijder_binnenkant(obs, n_stralen=14, bereik=80.0, houd=()):
    """Haalt vlakken weg die van buiten nooit te zien zijn: de rugzijde van muren en alles binnen de schil.
    Een vlak telt als binnenkant wanneer geen enkele straal vanaf het vlak de open lucht bereikt en ook niemand
    op het plein het ziet: onder de luifel komt een straal zelden buiten.
    Dat scheelt de helft van de textuurruimte. houd: objecten die wel schaduw geven maar heel blijven."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    verts, polys = [], []
    for ob in obs:
        basis = len(verts)
        verts.extend(v.co.copy() for v in ob.data.vertices)
        polys.extend([basis + i for i in p.vertices] for p in ob.data.polygons)
    boom = BVHTree.FromPolygons(verts, polys)
    # vaste bundel richtingen op een halve bol rond +Z
    bundel = [Vector((0, 0, 1))]
    for ring, (el, n) in enumerate(((60, 5), (25, 8))):
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * ring) / n
            e = math.radians(el)
            bundel.append(Vector((math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e))))
    bundel = bundel[:n_stralen]
    ogen = [Vector(o) for o in OOGPUNTEN]
    weg_totaal = 0
    for ob in obs:
        if ob in houd:
            continue
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        weg = []
        # Een doorkijk heeft ook de afscherming en inrichting achter het glas nodig.
        bewaar = bm.faces.layers.int.get("web_doorkijk")
        for f in bm.faces:
            if bewaar is not None and f[bewaar]:
                continue
            n = f.normal
            if n.length < 0.5:
                continue
            rot = Vector((0, 0, 1)).rotation_difference(n)
            mid = f.calc_center_median()
            # meer meetpunten op grote vlakken: een dakvlak kan half onder een ander dak liggen
            hoeken = [v.co for v in f.verts]
            punten = [mid] + [mid + (h - mid) * 0.9 for h in hoeken]
            if f.calc_area() > 0.5:
                # raster over het hele vlak, ongeveer elke 0,2 m een punt (waaier van driehoeken vanuit het midden)
                for i in range(len(hoeken)):
                    a, b = hoeken[i], hoeken[(i + 1) % len(hoeken)]
                    n_ = max(2, min(24, int(max((a - mid).length, (b - mid).length, (a - b).length) / 0.2) + 1))
                    for p_ in range(1, n_ + 1):
                        for q_ in range(0, p_ + 1):
                            wa = (p_ - q_) / n_ * 0.97
                            wb = q_ / n_ * 0.97
                            punten.append(mid + (a - mid) * wa + (b - mid) * wb)
            vrij = False
            for c in punten:
                c = c + n * 0.015
                for d in bundel:
                    if boom.ray_cast(c, rot @ d, bereik)[0] is None:
                        vrij = True
                        break
                if vrij:
                    break
            if not vrij and not _in_beeld(boom, hoeken, mid, n, ogen):
                weg.append(f)
        weg_totaal += len(weg)
        bmesh.ops.delete(bm, geom=weg, context="FACES")
        bm.to_mesh(ob.data)
        bm.free()
        ob.data.update()
    return weg_totaal


def _uv(ob, hoek=66.0, marge=0.004, gewicht=None):
    """Legt het bouwdeel uit in de textuur. gewicht: per materiaal een factor op de lengtemaat van zijn
    vlakken in de textuur. Grote effen vlakken (perron, perronkap, zinken plat dak) krijgen zo minder
    pixels per meter, en de gevels, waar licht en schaduw fijn getekend zijn, meer."""
    _kies(ob)
    me = ob.data
    if "UVMap" not in me.uv_layers:
        me.uv_layers.new(name="UVMap")
    me.uv_layers["UVMap"].active = True          # de laag 'Ruit' met het glaspatroon blijft ongemoeid
    me.uv_layers["UVMap"].active_render = True
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(hoek), island_margin=marge, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.object.mode_set(mode="OBJECT")
    namen = [m.name for m in me.materials]
    if not gewicht or not any(n in gewicht for n in namen):
        return
    from bpy_extras import mesh_utils
    n = len(me.loops)
    uv = np.empty(n * 2, dtype=np.float32)
    me.uv_layers.active.data.foreach_get("uv", uv)
    uv = uv.reshape(n, 2)
    for eiland in mesh_utils.mesh_linked_uv_islands(me):
        opp = som = 0.0
        lussen = []
        for pi in eiland:
            pol = me.polygons[pi]
            opp += pol.area
            som += pol.area * gewicht.get(namen[pol.material_index], 1.0)
            lussen.extend(pol.loop_indices)
        w = som / opp if opp > 0 else 1.0
        if abs(w - 1.0) > 1e-3:
            c = uv[lussen].mean(axis=0)
            uv[lussen] = c + (uv[lussen] - c) * w
    me.uv_layers.active.data.foreach_set("uv", uv.ravel())
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    try:
        bpy.ops.uv.pack_islands(rotate=True, rotate_method="AXIS_ALIGNED", scale=True, margin_method="FRACTION", margin=marge, shape_method="AABB")
    except TypeError:
        bpy.ops.uv.pack_islands(margin=marge)
    bpy.ops.object.mode_set(mode="OBJECT")


def _toon(a, belichting):
    """Van lineaire baklichtwaarden naar sRGB-bytes, met een zachte schouder zoals de render."""
    x = np.clip(a[..., :3], 0, None) * belichting
    y = x * (1.0 + x / 9.0) / (1.0 + x)          # Reinhard met wit bij 3
    y = np.clip(y, 0, 1)
    s = np.where(y <= 0.0031308, y * 12.92, 1.055 * np.power(y, 1 / 2.4) - 0.055)
    uit = np.ones(a.shape, dtype=np.float32)
    uit[..., :3] = s
    return uit


def _voor_kijker(s):
    """De kijker (model-viewer, toonomzetting 'neutral') trekt van elke kleur een klein bedrag af
    (hoogstens 0,04 lineair) voordat hij tekent. Hier tellen we datzelfde bedrag er vooraf bij op,
    zodat het beeld in de kijker gelijk is aan het gebakken beeld. s = sRGB-waarden 0..1."""
    lin = np.where(s <= 0.04045, s / 12.92, np.power((s + 0.055) / 1.055, 2.4))
    m = lin.min(axis=-1, keepdims=True)
    x = np.where(m >= 0.04, m + 0.04, np.sqrt(np.clip(m, 0, None) / 6.25))
    lin = np.clip(lin + (x - m), 0, 1)
    return np.where(lin <= 0.0031308, lin * 12.92, 1.055 * np.power(lin, 1 / 2.4) - 0.055).astype(np.float32)


def _toon_weergave(scene, im, pad_tijdelijk, stops, voor_kijker=True):
    """Van lineaire baklichtwaarden naar sRGB met dezelfde kleurweergave als de renders (AgX met de
    look en belichting van de scène): Blender bewaart het bakbeeld zoals het een render bewaart.
    Geeft een rij van px x px x 4 met sRGB-waarden terug."""
    px = im.size[0]
    vs, r = scene.view_settings, scene.render
    oud = (vs.exposure, r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.color_depth)
    vs.exposure = stops
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    r.image_settings.color_depth = "8"
    im.save_render(pad_tijdelijk, scene=scene)
    vs.exposure, r.image_settings.file_format, r.image_settings.color_mode, r.image_settings.color_depth = oud
    tmp = bpy.data.images.load(pad_tijdelijk)
    a = np.empty(px * px * 4, dtype=np.float32)
    tmp.pixels.foreach_get(a)
    bpy.data.images.remove(tmp)
    os.remove(pad_tijdelijk)
    a = a.reshape(px, px, 4)
    if voor_kijker:
        a[..., :3] = _voor_kijker(a[..., :3])
    a[..., 3] = 1.0
    return a


GLAS_BINNEN = ("uurglas", "matglas")      # de ruiten in de binnenwanden van de hal
HAL_DELEN = ("middenbouw", "middenrisaliet", "perronzijde", "deuren")


def maak_ramen_doorlatend():
    """Glas waar daglicht en blik echt doorheen gaan, voor het bakken van de hal en de doorkijk.

    Geen brekend glas: Cycles rekent licht dat door brekend glas op een mat vlak valt niet mee zonder
    caustics, en dan blijft de hal donker. Een dunne ruit breekt de blik ook nauwelijks. Daarom gaat het
    licht recht door (doorzichtig, met de tint van het glas) en spiegelt een klein deel. Het glas-in-lood
    van de binnenwanden houdt zijn loodlijnen: die zijn dicht en werpen schaduw."""
    def ruit(nt, kleur):
        door = nt.nodes.new("ShaderNodeBsdfTransparent")
        if isinstance(kleur, tuple):
            door.inputs["Color"].default_value = kleur
        else:
            nt.links.new(kleur, door.inputs["Color"])
        glans = nt.nodes.new("ShaderNodeBsdfGlossy")
        glans.inputs["Roughness"].default_value = 0.06
        mix = nt.nodes.new("ShaderNodeMixShader")
        mix.inputs[0].default_value = 0.07
        nt.links.new(door.outputs[0], mix.inputs[1])
        nt.links.new(glans.outputs[0], mix.inputs[2])
        return mix.outputs[0]

    for naam, kleur in (("glas", (0.90, 0.93, 0.92, 1)), ("glas_lood", (0.78, 0.82, 0.76, 1)), ("uurglas", (0.90, 0.92, 0.88, 1)), ("matglas", None)):
        m = bpy.data.materials.get(naam)
        if m is None:
            continue
        nt = m.node_tree
        for n in list(nt.nodes):
            nt.nodes.remove(n)
        uit = nt.nodes.new("ShaderNodeOutputMaterial")
        beeld = bpy.data.images.get("Patroon_matglas")
        if kleur is None and beeld is not None:
            # zeskantig glas-in-lood: de donkere lijnen van het patroon zijn lood, de rest is getint glas
            co = nt.nodes.new("ShaderNodeAttribute")
            co.attribute_name = "Patroon"
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = beeld
            nt.links.new(co.outputs["Vector"], tex.inputs["Vector"])
            grijs = nt.nodes.new("ShaderNodeRGBToBW")
            nt.links.new(tex.outputs["Color"], grijs.inputs[0])
            is_lood = nt.nodes.new("ShaderNodeMath")
            is_lood.operation = "LESS_THAN"
            is_lood.inputs[1].default_value = 0.06
            nt.links.new(grijs.outputs[0], is_lood.inputs[0])
            lood = nt.nodes.new("ShaderNodeBsdfDiffuse")
            lood.inputs["Color"].default_value = (0.02, 0.022, 0.025, 1)
            mix = nt.nodes.new("ShaderNodeMixShader")
            nt.links.new(is_lood.outputs[0], mix.inputs[0])
            nt.links.new(ruit(nt, tex.outputs["Color"]), mix.inputs[1])
            nt.links.new(lood.outputs[0], mix.inputs[2])
            nt.links.new(mix.outputs[0], uit.inputs[0])
        else:
            nt.links.new(ruit(nt, kleur or (0.88, 0.91, 0.9, 1)), uit.inputs[0])


def _splits(ob, index, naam):
    """Haalt de vlakken met dit materiaal uit het gaas en geeft ze terug als eigen object."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    weg = [f for f in bm.faces if f.material_index == index]
    if not weg:
        bm.free()
        return None
    deel = bmesh.new()
    deel.from_mesh(ob.data)
    bmesh.ops.delete(deel, geom=[f for f in deel.faces if f.material_index != index], context="FACES")
    me = bpy.data.meshes.new(naam)
    deel.to_mesh(me)
    deel.free()
    for m in ob.data.materials:
        me.materials.append(m)
    bmesh.ops.delete(bm, geom=weg, context="FACES")
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    nieuw = bpy.data.objects.new(naam, me)
    for k in ob.keys():
        nieuw[k] = ob[k]
    nieuw.matrix_world = ob.matrix_world.copy()
    bpy.context.scene.collection.objects.link(nieuw)
    return nieuw


def _bundel(obs, naam):
    """Voegt losse draaibare voorwerpen (deurbladen en borden) samen tot één object, dat in één keer en in één textuur gebakken wordt.
    Elk vlak onthoudt bij welk voorwerp het hoort; _ontbundel haalt ze daarna weer uit elkaar."""
    for i, ob in enumerate(obs):
        ob.data.transform(ob.matrix_world)
        ob.matrix_world.identity()
        ob.data.attributes.new("_los", "INT", "FACE").data.foreach_set("value", [i] * len(ob.data.polygons))
    _kies(obs[0])
    for ob in obs:
        ob.select_set(True)
    bpy.ops.object.join()
    obs[0].name = "web_" + naam
    return obs[0]


def _ontbundel(k, delen):
    """De voorwerpen uit een bundel, elk weer met de oorsprong op zijn eigen draaipunt. delen: [(naam, matrix), ...]."""
    uit = {}
    for i, (naam, matrix) in enumerate(delen):
        ob = _kopie(k, naam)
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        laag = bm.faces.layers.int["_los"]
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if f[laag] != i], context="FACES")
        bm.to_mesh(ob.data)
        bm.free()
        ob.data.attributes.remove(ob.data.attributes["_los"])
        ob.data.transform(matrix.inverted())
        ob.matrix_world = matrix
        uit[naam] = ob
    me = k.data
    bpy.data.objects.remove(k)
    bpy.data.meshes.remove(me)
    return uit


def _halgrens(g):
    """De ruimte van de hal in het model: (x0, x1, y0, y1, z1). Ruiten daarbinnen kijken op de hal uit."""
    delen = {d["naam"]: d for d in g["bouwdeel"]}
    m, r = delen["middenbouw"], delen["middenrisaliet"]
    y0 = m["y_voorgevel_m"]
    return (m["x_links_m"] - 0.3, m["x_rechts_m"] + 0.3, y0 - r["voorsprong_m"] - 0.4, y0 + m["diepte_m"] + r["achter"]["voorsprong_m"] + 0.4, m["hoogte_goot_m"])


def _alleen_grote_delen(me, min_opp):
    """Verwijdert losse stukken met minder oppervlak dan min_opp (m2): snijwerk, roeden, beslag.
    Voor de hal achter de ruiten van het buitenmodel, waar alleen de grote vormen te zien zijn."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.faces.ensure_lookup_table()
    gezien = set()
    weg = []
    for start in bm.faces:
        if start.index in gezien:
            continue
        stapel, deel, opp = [start], [], 0.0
        gezien.add(start.index)
        while stapel:
            f = stapel.pop()
            deel.append(f)
            opp += f.calc_area()
            for e in f.edges:
                for g_ in e.link_faces:
                    if g_.index not in gezien:
                        gezien.add(g_.index)
                        stapel.append(g_)
        if opp < min_opp:
            weg.extend(deel)
    if weg:
        bmesh.ops.delete(bm, geom=weg, context="FACES")
    bm.to_mesh(me)
    bm.free()
    me.update()


def _kleiner(a, keer):
    """Verkleint een beeld (rij x kolom x 4) door blokken van keer x keer te middelen."""
    h, w = a.shape[0] // keer, a.shape[1] // keer
    return a[:h * keer, :w * keer].reshape(h, keer, w, keer, 4).mean(axis=(1, 3))


def _bewerk_glb(pad, functie):
    """Leest het JSON-deel van een GLB, laat functie(json) het aanpassen en schrijft het terug."""
    import json
    import struct
    with open(pad, "rb") as fh:
        data = fh.read()
    n = struct.unpack("<I", data[12:16])[0]
    j = json.loads(data[20:20 + n])
    rest = data[20 + n:]
    functie(j)
    tekst = json.dumps(j, separators=(",", ":")).encode("utf-8")
    tekst += b" " * ((4 - len(tekst) % 4) % 4)
    totaal = 12 + 8 + len(tekst) + len(rest)
    with open(pad, "wb") as fh:
        fh.write(data[:8] + struct.pack("<I", totaal) + struct.pack("<I", len(tekst)) + b"JSON" + tekst + rest)
    return j


def _omgevingsbeeld(scene, zichtbaar, pad, standpunt=(0.0, -12.0, 8.0), breed=2048, schaduw=False, stops=None, hdr=None):
    """Rondom-opname (equirectangulair) van lucht en plein, voor de spiegelingen in de kijker.
    Het midden van het beeld kijkt naar +X, rechts daarvan ligt -Y: zo leest three.js het.
    schaduw: wat niet in 'zichtbaar' staat verdwijnt alleen voor de camera en houdt zijn schaduw.
    stops: eigen belichting voor dit beeld.
    hdr: (stops, hoogste waarde). Het beeld wordt dan met zijn volle lichtsterkte bewaard (Radiance .hdr),
    zodat de zon in een ruit ook echt fel spiegelt. De waarden worden geschaald naar de belichting van
    het gebakken licht en afgekapt op de hoogste waarde: de zonneschijf zelf is tienduizenden keren
    feller dan de lucht en zou anders alles overstralen."""
    cam = bpy.data.cameras.new("rondom")
    cam.type = "PANO"
    try:
        cam.panorama_type = "EQUIRECTANGULAR"
    except Exception:
        cam.cycles.panorama_type = "EQUIRECTANGULAR"
    ob = bpy.data.objects.new("rondom", cam)
    scene.collection.objects.link(ob)
    ob.location = standpunt
    ob.rotation_euler = (math.radians(90), 0, math.radians(-90))
    verborgen = []
    for o in scene.objects:
        if o.type == "MESH" and o not in zichtbaar and not o.hide_render and (not schaduw or o.visible_camera):
            if schaduw:
                o.visible_camera = False
            else:
                o.hide_render = True
            verborgen.append(o)
    r = scene.render
    oude_stops = scene.view_settings.exposure
    if stops is not None:
        scene.view_settings.exposure = stops
    oud = (scene.camera, r.resolution_x, r.resolution_y, r.filepath, r.image_settings.file_format, scene.cycles.samples)
    scene.camera = ob
    r.resolution_x, r.resolution_y = breed, breed // 2
    diepte = r.image_settings.color_depth
    if hdr:
        r.filepath = pad + ".exr"
        r.image_settings.file_format = "OPEN_EXR"
        r.image_settings.color_depth = "32"
    else:
        r.filepath = pad
        r.image_settings.file_format = "JPEG"
        r.image_settings.quality = 88
    scene.cycles.samples = 24
    bpy.ops.render.render(write_still=True)
    if hdr:
        ruw = bpy.data.images.load(pad + ".exr")
        w_, h_ = ruw.size
        a = np.empty(w_ * h_ * 4, dtype=np.float32)
        ruw.pixels.foreach_get(a)
        a = a.reshape(h_, w_, 4)
        a[..., :3] = np.clip(np.nan_to_num(a[..., :3]) * (2.0 ** hdr[0]), 0.0, hdr[1])
        a[..., 3] = 1.0
        vol = bpy.data.images.new("omgeving_hdr", w_, h_, alpha=False, float_buffer=True)
        vol.pixels.foreach_set(a.ravel())
        vol.filepath_raw = pad
        vol.file_format = "HDR"
        vol.save()
        bpy.data.images.remove(vol)
        bpy.data.images.remove(ruw)
        os.remove(pad + ".exr")
    r.image_settings.file_format = oud[4]
    r.image_settings.color_depth = diepte
    scene.camera, r.resolution_x, r.resolution_y, r.filepath, r.image_settings.file_format, scene.cycles.samples = oud
    scene.view_settings.exposure = oude_stops
    for o in verborgen:
        if schaduw:
            o.visible_camera = True
        else:
            o.hide_render = False
    bpy.data.objects.remove(ob)
    bpy.data.cameras.remove(cam)


def _ruitbeelden(map_uit, dekking):
    """De texturen voor het glas in de kijker, uit het patroon van de hal (Patroon_matglas):
    kleur met dekking (lood dicht, ruitjes doorzichtig), ruwheid (lood mat, glas glad, een enkel ruitje dof),
    en een normaalbeeld waarin elk ruitje een fractie anders gekanteld is: zo breekt de spiegeling per
    ruitje, zoals bij echt glas-in-lood. Voor blank glas een normaalbeeld met de golving van getrokken glas."""
    rng = np.random.default_rng(1894)
    bron = bpy.data.images.get("Patroon_matglas")
    if bron is None:
        from . import interieur_materialen
        bron = interieur_materialen.tegelbeeld("matglas")
    w0, h0 = bron.size
    pa = np.empty(w0 * h0 * 4, dtype=np.float32)
    bron.pixels.foreach_get(pa)
    pa = np.kron(pa.reshape(h0, w0, 4), np.ones((2, 2, 1), dtype=np.float32))      # twee keer zo fijn
    h, w = pa.shape[:2]
    grijs = pa[..., :3].mean(axis=2)
    lood = np.clip((0.45 - grijs) / 0.25, 0, 1)
    # elk ruitje een nummer: aaneengesloten glas, de tegel loopt rond
    nummer = np.zeros((h, w), dtype=np.int32)
    glas = lood < 0.5
    aantal = 0
    for y0 in range(h):
        for x0 in range(w):
            if glas[y0, x0] and not nummer[y0, x0]:
                aantal += 1
                nummer[y0, x0] = aantal
                stapel = [(y0, x0)]
                while stapel:
                    y, x = stapel.pop()
                    for yy, xx in (((y + 1) % h, x), ((y - 1) % h, x), (y, (x + 1) % w), (y, (x - 1) % w)):
                        if glas[yy, xx] and not nummer[yy, xx]:
                            nummer[yy, xx] = aantal
                            stapel.append((yy, xx))
    kantel = np.vstack([[0.0, 0.0], rng.normal(0.0, 0.022, (aantal, 2))])            # per richting ongeveer 1,3 graad
    ruw_r = np.concatenate([[0.6], np.where(rng.random(aantal) < 0.07, 0.32, rng.uniform(0.035, 0.09, aantal))])
    nx, ny = kantel[nummer, 0] * (1 - lood), kantel[nummer, 1] * (1 - lood)
    nz = np.sqrt(np.clip(1 - nx * nx - ny * ny, 0, 1))

    def bewaar(naam, a, kleurruimte="sRGB", alfa=False):
        im = bpy.data.images.new(naam, a.shape[1], a.shape[0], alpha=alfa)
        im.colorspace_settings.name = kleurruimte
        if alfa:
            im.alpha_mode = "STRAIGHT"
        im.pixels.foreach_set(np.ascontiguousarray(a, dtype=np.float32).ravel())
        im.filepath_raw = os.path.join(map_uit, naam + ".png")
        im.file_format = "PNG"
        im.save()
        return im

    kleur = np.ones((h, w, 4), dtype=np.float32)
    kleur[..., :3] = np.array([0.10, 0.115, 0.13]) * (1 - lood[..., None]) + np.array([0.11, 0.115, 0.12]) * lood[..., None]
    kleur[..., 3] = dekking + (1 - dekking) * lood
    mr = np.ones((h, w, 4), dtype=np.float32)
    mr[..., 1] = ruw_r[nummer] * (1 - lood) + 0.6 * lood
    mr[..., 2] = 0.0
    normaal = np.ones((h, w, 4), dtype=np.float32)
    normaal[..., 0], normaal[..., 1], normaal[..., 2] = 0.5 + 0.5 * nx, 0.5 + 0.5 * ny, 0.5 + 0.5 * nz
    # golving van blank glas: een som van golven die precies in de tegel passen
    n = 256
    yy, xx = np.mgrid[0:n, 0:n] / n
    hoogte = np.zeros((n, n))
    for _ in range(14):
        kx, ky = rng.integers(-4, 5), rng.integers(1, 5)
        hoogte += rng.uniform(0.3, 1.0) / (abs(kx) + ky) * np.sin(2 * np.pi * (kx * xx + ky * yy) + rng.uniform(0, 6.28))
    gx = (np.roll(hoogte, -1, axis=1) - np.roll(hoogte, 1, axis=1)) * n / 2
    gy = (np.roll(hoogte, -1, axis=0) - np.roll(hoogte, 1, axis=0)) * n / 2
    sterkte = 0.018 / max(1e-6, float(np.sqrt(gx * gx + gy * gy).mean()))           # gemiddeld ongeveer 1 graad
    gx, gy = -gx * sterkte, -gy * sterkte
    golf = np.ones((n, n, 4), dtype=np.float32)
    golf[..., 0], golf[..., 1], golf[..., 2] = 0.5 + 0.5 * gx, 0.5 + 0.5 * gy, 0.5 + 0.5 * np.sqrt(np.clip(1 - gx * gx - gy * gy, 0, 1))
    return dict(kleur=bewaar("ruit_lood_kleur", kleur, alfa=True), mr=bewaar("ruit_lood_ruwheid", mr, "Non-Color"),
                normaal=bewaar("ruit_lood_normaal", normaal, "Non-Color"), golf=bewaar("ruit_golf_normaal", golf, "Non-Color"))


def _doorkijk_stoffering(me, ruiten):
    """Gebruik alleen gemarkeerde ruiten. Na het lassen zijn de oude vlaknummers ongeldig."""
    veld = me.attributes.get("web_doorkijk")
    return [i for i in ruiten if veld.data[i].value] if veld is not None else []


def _glasmateriaal(naam, beelden, lood, doorkijk, dekking):
    """Glas voor de kijker: geen spiegel maar glas. Recht van voren kaatst het weinig, onder een schuine
    hoek veel (dat regelt de kijker zelf voor een niet-metaal). Achter dicht glas is het donker."""
    m, nt, b = _principled(naam)
    b.inputs["Metallic"].default_value = 0.0
    b.inputs["Roughness"].default_value = 0.05
    uv = nt.nodes.new("ShaderNodeUVMap")
    uv.uv_map = "Ruit"

    def beeld(im, kleurruimte=None):
        t = nt.nodes.new("ShaderNodeTexImage")
        t.image = im
        nt.links.new(uv.outputs[0], t.inputs["Vector"])
        return t

    nm = nt.nodes.new("ShaderNodeNormalMap")
    nm.uv_map = "Ruit"
    nt.links.new(beeld(beelden["normaal" if lood else "golf"]).outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs[0], b.inputs["Normal"])
    if lood:
        kl = beeld(beelden["kleur"])
        nt.links.new(kl.outputs["Color"], b.inputs["Base Color"])
        if doorkijk:
            nt.links.new(kl.outputs["Alpha"], b.inputs["Alpha"])
        los = nt.nodes.new("ShaderNodeSeparateColor")
        nt.links.new(beeld(beelden["mr"]).outputs["Color"], los.inputs[0])
        nt.links.new(los.outputs[1], b.inputs["Roughness"])
        nt.links.new(los.outputs[2], b.inputs["Metallic"])
    else:
        b.inputs["Base Color"].default_value = (0.012, 0.014, 0.017, 1)
        if doorkijk:
            b.inputs["Alpha"].default_value = dekking
    if doorkijk:
        _doorschijnend(m)
    return m


def _onverlicht(naam, beeld):
    """Materiaal dat alleen zijn textuur toont. Dit patroon (lichtpad, doorzichtig, emissie) herkent de
    glTF-uitvoer als onverlicht materiaal."""
    m = bpy.data.materials.new(naam)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    uit = nt.nodes.new("ShaderNodeOutputMaterial")
    em = nt.nodes.new("ShaderNodeEmission")
    tex = nt.nodes.new("ShaderNodeTexImage")
    tex.image = beeld
    nt.links.new(tex.outputs["Color"], em.inputs["Color"])
    pad_ = nt.nodes.new("ShaderNodeLightPath")
    mix = nt.nodes.new("ShaderNodeMixShader")
    door = nt.nodes.new("ShaderNodeBsdfTransparent")
    nt.links.new(pad_.outputs["Is Camera Ray"], mix.inputs[0])
    nt.links.new(door.outputs[0], mix.inputs[1])
    nt.links.new(em.outputs[0], mix.inputs[2])
    nt.links.new(mix.outputs[0], uit.inputs[0])
    return m


def _doorschijnend(m):
    for attr, waarde in (("blend_method", "BLEND"), ("surface_render_method", "BLENDED")):
        try:
            setattr(m, attr, waarde)
        except Exception:
            pass


def _principled(naam):
    m = bpy.data.materials.new(naam)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    return m, m.node_tree, b


def _spiegelgaas(ob, talud, planten=False):
    """Het gaas voor het spiegelbeeld. Onder het plein is het alleen door de plassen te zien, maar in de kuil van de bosstrook (#212)
    zou het boven de grond uitkomen. Daar vervallen de vlakken. planten: ook die van een struik die onder de pleinrand doorsteekt; een muur
    met de voet onder straatpeil blijft heel. Raakt niets de kuil, dan blijft het gaas gedeeld."""
    xs, ys = [p.x for p in talud.rand], [p.y for p in talud.rand]
    kader = (min(xs) - 1, max(xs) + 1, min(ys) - 1, max(ys) + 1)
    binnen = []
    for v in ob.data.vertices:
        p = ob.matrix_world @ v.co
        binnen.append(kader[0] < p.x < kader[1] and kader[2] < p.y < kader[3] and (planten and p.z < -0.1 or talud.in_kuil(p)))
    if not any(binnen):
        return ob.data
    me = ob.data.copy()
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if any(binnen[v.index] for v in f.verts)], context="FACES")
    bm.to_mesh(me)
    bm.free()
    return me


def _grondring(g, binnen, buiten):
    """Vlakken rond het uitgesneden plein: op straathoogte, en achter het station op de hoogte van de ballast."""
    (x0, x1, y0, y1), (gx0, gx1, gy0, gy1) = binnen, buiten
    o = g["omgeving"]
    t, straat = o["spoorterrein"], o["plein_y_achter_m"]
    laag = next(d["peil_z_m"] for d in g["bouwdeel"] if "peil_z_m" in d) + t["ballast_op_m"]
    muur, midden, noord = t["zuid_x_m"][1], t["midden_y_m"], t["land_m"][0][1]

    def dek(a, b, c, d, z):
        return [(a, c, z), (b, c, z), (b, d, z), (a, d, z)]
    return [dek(gx0, gx1, gy0, y0, 0), dek(gx0, x0, y0, straat, 0), dek(muur, x0, straat, midden, 0), dek(x1, gx1, y0, noord, 0),
            dek(gx0, muur, straat, y1, laag), dek(muur, x0, midden, y1, laag), dek(x1, gx1, noord, y1, laag), dek(gx0, gx1, y1, gy1, laag),
            [(muur, straat, laag), (gx0, straat, laag), (gx0, straat, 0), (muur, straat, 0)],
            [(muur, midden, laag), (muur, straat, laag), (muur, straat, 0), (muur, midden, 0)],
            [(gx1, noord, laag), (x1, noord, laag), (x1, noord, 0), (gx1, noord, 0)]]


def bak_en_schrijf_web(scene, objs, g, pad, samples=None, schaal=1.0):
    """Bakt per bouwdeel materiaal en licht in één textuur en schrijft station_web.glb.
    schaal < 1 verkleint de texturen voor een snelle proef."""
    web = g.get("web", {})
    t0 = time.time()
    samples = samples or web.get("bak_samples", 48)
    belichting = web.get("bak_belichting", 1.5)
    # "agx": dezelfde kleurweergave als de renders; anders de oude eenvoudige kromme
    agx = web.get("bak_toon", "reinhard") == "agx"
    stops = g.get("licht", {}).get("belichting", 0.0) + web.get("bak_belichting_stops", 0.0)
    groot, klein = int(web.get("textuur_groot_px", 2048) * schaal), int(web.get("textuur_klein_px", 1024) * schaal)
    grens_opp = web.get("grote_textuur_vanaf_m2", 600.0)
    spiegel = web.get("spiegeling", True)
    oude_samples = scene.cycles.samples
    scene.cycles.samples = samples
    scene.render.bake.margin = 6
    scene.render.bake.use_clear = True
    map_uit = os.path.join(os.path.dirname(pad), "_bak")
    os.makedirs(map_uit, exist_ok=True)

    # werk op kopieën; de originelen doen niet mee aan het bakken
    werk = {}
    for naam, ob in objs.items():
        k = _kopie(ob, "web_" + naam)
        if naam in ("plein", "stoffering") and "plein_grens_m" in web:
            _knip_plein(k, web["plein_grens_m"])
        _las(k.data)
        ob.hide_render = True
        werk[naam] = k
    # De bladen van de pleindeuren en hun borden (pleindeuren.py) worden samen gebakken en komen los in het bestand, elk met het
    # draaipunt op de scharnieren. Beide kanten blijven heel: wie een deur opent, ziet ook de binnenkant.
    los = [n for n in werk if ".deurb" in n]
    if los:
        plekken = [(n.split(".")[1], werk[n].matrix_world.copy()) for n in los]
        werk["deuren"] = _bundel([werk.pop(n) for n in los], "deuren")
    weg = _verwijder_binnenkant(list(werk.values()), houd=[werk[n] for n in ("deuren",) if n in werk])
    print(f"WEB: {weg} vlakken aan de binnenkant verwijderd", flush=True)

    # welke vlakken zijn ruiten: die krijgen straks een spiegelend materiaal
    ruiten = {}
    glasnamen = {}       # per bouwdeel: vlaknummer -> "glas" of "glas_lood"
    beelden_glas = None
    for naam, k in werk.items():
        namen = [m.name for m in k.data.materials]
        ruiten[naam] = [p.index for p in k.data.polygons if namen[p.material_index] in ("glas", "glas_lood")]
        glasnamen[naam] = {i: namen[k.data.polygons[i].material_index] for i in ruiten[naam]}
    # Doorkijk: de ruiten van de hal zijn echt doorzichtig en erachter staat de hal zelf, sterk vereenvoudigd
    # (hal_schim.glb, gemaakt bij het bakken van het interieur). Zonder dat bestand blijven ze spiegelen.
    schim_pad = os.path.join(map_uit, "hal_schim.glb")
    doorkijk = spiegel and bool(web.get("ramen_doorzichtig")) and os.path.exists(schim_pad)
    open_ruiten = {}
    if doorkijk:
        hx0, hx1, hy0, hy1, hz1 = _halgrens(g)
        for naam in HAL_DELEN:
            if naam in werk:
                pol = werk[naam].data.polygons
                open_ruiten[naam] = ruiten[naam] if naam == "deuren" else [i for i in ruiten[naam] if hx0 < pol[i].center.x < hx1 and hy0 < pol[i].center.y < hy1 and pol[i].center.z < hz1]
        print(f"WEB: doorkijk op de hal door {sum(len(v) for v in open_ruiten.values())} ruiten", flush=True)
    elif web.get("ramen_doorzichtig"):
        print("WEB: geen hal_schim.glb gevonden; bak eerst het interieur (--interieur --web). De ruiten van de hal spiegelen.", flush=True)
    # Het MBS-wachtlokaal heeft een eigen interieur in het gaas, los van hal_schim.
    if spiegel and web.get("ramen_doorzichtig") and "stoffering" in werk:
        open_ruiten["stoffering"] = _doorkijk_stoffering(werk["stoffering"].data, ruiten["stoffering"])
    open_set = {n_: set(v) for n_, v in open_ruiten.items()}

    # omgeving voor de spiegelingen: lucht en plein, zonder het gebouw
    if spiegel:
        _omgevingsbeeld(scene, [werk["plein"]], os.path.join(os.path.dirname(pad), "lucht.hdr"), breed=int(web.get("omgeving_px", 1024)),
                        hdr=(g.get("licht", {}).get("belichting", 0.0), web.get("omgeving_hoogste_waarde", 300.0)))
    # de hemel zelf, zonder plein of gebouw: de achtergrond in de kijker, uit dezelfde wereld als het licht
    if web.get("hemel_px", 0):
        _omgevingsbeeld(scene, [], os.path.join(os.path.dirname(pad), "hemel.jpg"), breed=int(web["hemel_px"]))

    # in elk materiaal één textuurknoop die als bakdoel dient
    doelknopen = {}
    for m in bpy.data.materials:
        if m.use_nodes and m.node_tree:
            n = m.node_tree.nodes.new("ShaderNodeTexImage")
            n.name = "BAKDOEL"
            for o in m.node_tree.nodes:
                o.select = False
            n.select = True
            m.node_tree.nodes.active = n
            doelknopen[m.name] = n

    resultaten = {}
    masker = None
    for naam, k in werk.items():
        tb = time.time()
        opp = sum(p.area for p in k.data.polygons)
        px = groot if opp >= grens_opp else klein
        _uv(k, gewicht=None if naam in ("plein", "stoffering") else web.get("texeldichtheid"))
        nat = spiegel and naam == "plein"
        # Proeven aan het glas of de kijker: met BAK_HERGEBRUIK=1 worden de gebakken beelden van de vorige
        # keer opnieuw gebruikt (zelfde gaas geeft dezelfde uitleg in de textuur). Niet voor een eindbouw.
        oud_beeld = os.path.join(map_uit, f"{naam}.jpg")
        if os.environ.get("BAK_HERGEBRUIK") and os.path.exists(oud_beeld) and (not nat or os.path.exists(os.path.join(map_uit, "plein_masker.png"))):
            uit = bpy.data.images.load(oud_beeld)
            if uit.size[0] == px:
                resultaten[naam] = uit
                if nat:
                    masker = bpy.data.images.load(os.path.join(map_uit, "plein_masker.png"))
                    masker.colorspace_settings.name = "Non-Color"
                    masker.alpha_mode = "STRAIGHT"
                    a = np.empty(px * px * 4, dtype=np.float32)
                    uit.pixels.foreach_get(a)
                    helder = a.reshape(-1, 4)[:, :3]
                    grondkleur = [float(v) for v in helder[helder.mean(axis=1) > 0.3].mean(axis=0)]
                print(f"BAK {naam}: hergebruikt", flush=True)
                continue
            bpy.data.images.remove(uit)
        im = bpy.data.images.new("bak_" + naam, px, px, alpha=False, float_buffer=True)
        im.colorspace_settings.name = "Linear Rec.709" if agx else "Non-Color"
        for m in k.data.materials:
            doelknopen[m.name].image = im
        _kies(k)
        # het natte plein: de glans komt live in de kijker en wordt daarom niet meegebakken
        passen = {"EMIT", "DIRECT", "INDIRECT", "DIFFUSE"} if nat else {"EMIT", "DIRECT", "INDIRECT", "DIFFUSE", "GLOSSY", "TRANSMISSION"}
        bpy.ops.object.bake(type="COMBINED", pass_filter=passen, margin=6, use_clear=True)
        if agx:
            a = _toon_weergave(scene, im, os.path.join(map_uit, f"_{naam}.png"), stops)
        else:
            a = np.empty(px * px * 4, dtype=np.float32)
            im.pixels.foreach_get(a)
            a = _toon(a.reshape(px, px, 4), belichting)
        uit = bpy.data.images.new("web_" + naam, px, px, alpha=False)
        uit.pixels.foreach_set(a.ravel())
        uit.filepath_raw = os.path.join(map_uit, f"{naam}.jpg")
        uit.file_format = "JPEG"
        scene.render.image_settings.quality = 85
        uit.save()
        bpy.data.images.remove(im)
        resultaten[naam] = uit
        if nat:
            # ruwheid bakken: daaruit volgt waar de plassen liggen
            pm = max(256, px // 2)
            rim = bpy.data.images.new("ruw_" + naam, pm, pm, alpha=False, float_buffer=True)
            rim.colorspace_settings.name = "Non-Color"
            for m in k.data.materials:
                doelknopen[m.name].image = rim
            scene.cycles.samples = 1
            bpy.ops.object.bake(type="ROUGHNESS", margin=6, use_clear=True)
            scene.cycles.samples = samples
            ra = np.empty(pm * pm * 4, dtype=np.float32)
            rim.pixels.foreach_get(ra)
            ruw = ra.reshape(pm, pm, 4)[..., 0]
            plas = np.clip((web.get("plas_ruwheid", 0.2) - ruw) / 0.17, 0, 1)
            plas[ruw <= 1e-5] = 0.0     # buiten de eilanden is niets gebakken
            mk = np.zeros((pm, pm, 4), dtype=np.float32)
            mk[..., 0] = 1.0
            mk[..., 1] = np.round(np.clip(np.where(ruw <= 1e-5, 0.4, ruw), 0.04, 1.0) * 24) / 24   # G = ruwheid
            mk[..., 3] = 1.0 - web.get("plas_doorzicht", 0.6) * plas                               # A = dekking
            masker = bpy.data.images.new("webnat_masker", pm, pm, alpha=True)
            masker.colorspace_settings.name = "Non-Color"
            masker.alpha_mode = "STRAIGHT"
            masker.pixels.foreach_set(mk.ravel())
            masker.filepath_raw = os.path.join(map_uit, "plein_masker.png")
            masker.file_format = "PNG"
            masker.save()
            bpy.data.images.remove(rim)
            helder = a[..., :3].reshape(-1, 3)
            grondkleur = [float(v) for v in helder[helder.mean(axis=1) > 0.3].mean(axis=0)]
        print(f"BAK {naam}: {opp:.0f} m2, {px} px, {time.time() - tb:.0f} s", flush=True)

    # materialen voor de kijker
    for naam, k in werk.items():
        klasse = k.get("betrouwbaarheid", "omgeving")
        if spiegel and naam == "plein":
            # nat plein: gebakken licht als eigen licht, het masker geeft ruwheid en doorzicht
            m, nt, b = _principled(f"webnat_{naam}_{klasse}")
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = resultaten[naam]
            nt.links.new(tex.outputs["Color"], b.inputs["Emission Color"])
            b.inputs["Emission Strength"].default_value = 1.0
            mt = nt.nodes.new("ShaderNodeTexImage")
            mt.image = masker
            nt.links.new(mt.outputs["Color"], b.inputs["Base Color"])
            nt.links.new(mt.outputs["Alpha"], b.inputs["Alpha"])
            for attr, waarde in (("blend_method", "BLEND"), ("surface_render_method", "BLENDED")):
                try:
                    setattr(m, attr, waarde)
                except Exception:
                    pass
        else:
            m = bpy.data.materials.new(f"web_{naam}_{klasse}")
            m.use_nodes = True
            nt = m.node_tree
            for n in list(nt.nodes):
                nt.nodes.remove(n)
            uit = nt.nodes.new("ShaderNodeOutputMaterial")
            em = nt.nodes.new("ShaderNodeEmission")
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = resultaten[naam]
            nt.links.new(tex.outputs["Color"], em.inputs["Color"])
            # dit patroon (lichtpad, doorzichtig, emissie) herkent de glTF-uitvoer als onverlicht materiaal
            pad_ = nt.nodes.new("ShaderNodeLightPath")
            mix = nt.nodes.new("ShaderNodeMixShader")
            door = nt.nodes.new("ShaderNodeBsdfTransparent")
            nt.links.new(pad_.outputs["Is Camera Ray"], mix.inputs[0])
            nt.links.new(door.outputs[0], mix.inputs[1])
            nt.links.new(em.outputs[0], mix.inputs[2])
            nt.links.new(mix.outputs[0], uit.inputs[0])
        k.data.materials.clear()
        k.data.materials.append(m)
        idx = [0] * len(k.data.polygons)
        if spiegel and naam == "plein":
            # De verhoogde delen (eiland, stoepen, banden) krijgen een dekkende versie van hetzelfde
            # materiaal: doorzichtig materiaal schrijft geen diepte en zou het eiland overtekenen.
            hm = m.copy()
            hm.name = f"webnat_pleinhoog_{klasse}"
            hb = next(n for n in hm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            for l in list(hb.inputs["Alpha"].links):
                hm.node_tree.links.remove(l)
            hb.inputs["Alpha"].default_value = 1.0
            for attr, waarde in (("blend_method", "OPAQUE"), ("surface_render_method", "DITHERED")):
                try:
                    setattr(hm, attr, waarde)
                except Exception:
                    pass
            k.data.materials.append(hm)
            vz = [v.co.z for v in k.data.vertices]
            for p in k.data.polygons:
                if max(abs(vz[i]) for i in p.vertices) > 0.01:     # ook het lagere spoorterrein: daar staan geen plassen
                    idx[p.index] = 1
        if spiegel and ruiten[naam]:
            # Ruiten: echt glas in plaats van een spiegel. Vier soorten: blank of glas-in-lood, dicht of met
            # doorkijk op de hal. Glas-in-lood is het patroon van de binnenwanden van de hal.
            if beelden_glas is None:
                beelden_glas = _ruitbeelden(map_uit, web.get("ruit_dekking_buiten", 0.4))
            namen_k = glasnamen[naam]
            pol = k.data.polygons
            soorten = {}
            for i in ruiten[naam]:
                lood = namen_k[i] == "glas_lood" and len(pol[i].vertices) <= 20
                door = i in open_set.get(naam, ())
                sleutel = ("lood_" if lood else "") + ("open_" if door else "")
                if sleutel not in soorten:
                    gm = _glasmateriaal(f"webglas_{sleutel}{naam}_{klasse}", beelden_glas, lood, door, web.get("ruit_dekking_buiten", 0.4))
                    k.data.materials.append(gm)
                    soorten[sleutel] = len(k.data.materials) - 1
                idx[i] = soorten[sleutel]
        k.data.polygons.foreach_set("material_index", idx)
        k.name = naam + "_web"

    if los:
        onder_luifel = next((d["onder_luifel"] for d in g["bouwdeel"] if "onder_luifel" in d), {})
        standen = {f"deurblad_{d['naam']}_{kant}": graden for d in onder_luifel.get("deur", []) for kant, graden in zip(("links", "rechts"), d["stand_graden"])}
        for naam, k in _ontbundel(werk.pop("deuren"), plekken).items():
            k.name = naam + "_web"
            if naam.startswith("deurblad_perron_"):             # dicht staat zo'n blad ongedraaid (perrongevel.haldeurbladen)
                standen[naam] = abs(math.degrees(k.matrix_world.to_euler().z))
            if naam in standen:
                k["stand_graden"] = float(standen[naam])        # zo ver staat het blad in dit bestand open; 0 is dicht
            werk[naam] = k
    uitvoer = list(werk.values())
    if spiegel:
        # het spiegelbeeld: hetzelfde gaas nog eens, omgekeerd onder het plein
        from .omgeving.talud import Talud
        talud = Talud(g)
        for naam, k in werk.items():
            if naam in ("plein", "perronzijde"):     # de perronzijde staat achter het gebouw, met delen onder straathoogte
                continue
            sp = bpy.data.objects.new(naam + "_spiegel", _spiegelgaas(k, talud, naam == "stoffering"))
            sp["betrouwbaarheid"] = k.get("betrouwbaarheid", "omgeving")
            sp.matrix_world = Matrix.Scale(-1, 4, (0, 0, 1)) @ k.matrix_world
            scene.collection.objects.link(sp)
            uitvoer.append(sp)
        # grond rondom het plein, zodat het spiegelbeeld alleen door de plassen te zien is
        x0, x1, y0, y1 = web.get("plein_grens_m", [-160, 160, -160, 76])
        gx0, gx1, gy0, gy1 = web.get("grond_grens_m", [x0 - 90, x1 + 90, y0 - 110, y1 + 80])
        me = bpy.data.meshes.new("grond")
        vlakken = _grondring(g, (x0, x1, y0, y1), (gx0, gx1, gy0, gy1))
        me.from_pydata([p for v in vlakken for p in v], [], [tuple(range(4 * i, 4 * i + 4)) for i in range(len(vlakken))])
        me.update()
        grond = bpy.data.objects.new("grond_web", me)
        grond["betrouwbaarheid"] = "omgeving"
        scene.collection.objects.link(grond)
        gm, gnt, gb = _principled("webnat_grond_omgeving")
        gb.inputs["Base Color"].default_value = (0, 0, 0, 1)
        lin = [((c + 0.055) / 1.055) ** 2.4 if c > 0.04045 else c / 12.92 for c in grondkleur]
        gb.inputs["Emission Color"].default_value = (*lin, 1)
        gb.inputs["Emission Strength"].default_value = 1.0
        gb.inputs["Roughness"].default_value = 0.3
        me.materials.append(gm)
        uitvoer.append(grond)
    schim = []
    if doorkijk:
        voor = set(bpy.data.objects)
        bpy.ops.import_scene.gltf(filepath=schim_pad)
        schim = [o for o in bpy.data.objects if o not in voor]
        uitvoer.extend(o for o in schim if o.type == "MESH")
        print(f"WEB: hal achter de ruiten, {sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in schim if o.type == 'MESH')} driehoeken", flush=True)
    _exporteer(uitvoer, pad, draco=True, jpeg=True, pas_toe=False)

    if spiegel:
        def pas_aan(j):
            for mat in j["materials"]:
                if mat["name"].startswith("webglas_"):
                    # Twee glasvlakken (voor- en achterkant van de ruit) kaatsen samen ongeveer 8% recht van voren.
                    # Bij doorkijk dimt de dekking ook de spiegeling; die wordt daarom evenveel versterkt.
                    pbr = mat.setdefault("pbrMetallicRoughness", {})
                    door = "open_" in mat["name"]
                    dek = web.get("ruit_dekking_buiten", 0.4)
                    sterkte = web.get("glas_weerkaatsing", 2.0) / (dek if door else 1.0)
                    mat.setdefault("extensions", {})["KHR_materials_specular"] = {"specularFactor": 1.0, "specularColorFactor": [sterkte] * 3}
                    if door:
                        mat["alphaMode"] = "BLEND"
                        if "baseColorTexture" not in pbr:
                            kleur = list(pbr.get("baseColorFactor", [0.012, 0.014, 0.017, 1]))
                            kleur[3] = dek
                            pbr["baseColorFactor"] = kleur
                    else:
                        mat.pop("alphaMode", None)
                if not mat["name"].startswith("webnat_"):
                    continue
                pbr = mat.setdefault("pbrMetallicRoughness", {})
                pbr["baseColorFactor"] = [0, 0, 0, 1]
                mat.pop("extensions", None)
                mat["doubleSided"] = False
                if "baseColorTexture" in pbr:
                    # hetzelfde masker dient als ruwheid (G) en metaal (B = 0)
                    pbr["metallicRoughnessTexture"] = dict(pbr["baseColorTexture"])
                    pbr["metallicFactor"] = 1.0
                    pbr["roughnessFactor"] = 1.0
                    if "pleinhoog" in mat["name"]:
                        mat.pop("alphaMode", None)
                    else:
                        mat["alphaMode"] = "BLEND"
                else:
                    pbr["metallicFactor"] = 0.0
            j["extensionsUsed"] = [e for e in j.get("extensionsUsed", []) if e != "KHR_materials_emissive_strength"] or j.get("extensionsUsed", [])
            if "KHR_materials_specular" not in j["extensionsUsed"]:
                j["extensionsUsed"].append("KHR_materials_specular")
        _bewerk_glb(pad, pas_aan)

    drie = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in uitvoer)
    for o in uitvoer:
        if o.name.endswith("_spiegel") or o.name == "grond_web":
            bpy.data.objects.remove(o)
    for o in schim:
        bpy.data.objects.remove(o)
    for k in werk.values():
        me = k.data
        bpy.data.objects.remove(k)
        bpy.data.meshes.remove(me)
    for m_naam, n in doelknopen.items():
        bpy.data.materials[m_naam].node_tree.nodes.remove(n)
    for ob in objs.values():
        ob.hide_render = False
    scene.cycles.samples = oude_samples
    print(f"WEB {os.path.basename(pad)}: {drie} driehoeken op het scherm, {len(resultaten)} texturen, {os.path.getsize(pad) / 1e6:.1f} MB, baktijd {time.time() - t0:.0f} s")


def _keer_naar_de_ruimte(scene, obs):
    """Bakken belicht de kant waar de normaal naar wijst. Een vlak dat met zijn rug naar de ruimte staat
    (bijvoorbeeld een schildmuur boven het gewelf) zou zwart worden. Per vlak wordt daarom gekeken aan
    welke kant de meeste ruimte ligt (gemiddelde vrije afstand over twaalf stralen per kant). Ligt er
    achter het vlak duidelijk meer ruimte dan ervoor, dan wordt het gekeerd."""
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    verts, polys = [], []
    for ob in scene.objects:
        if ob.type != "MESH" or ob.hide_render:
            continue
        basis = len(verts)
        mw = ob.matrix_world
        verts.extend(mw @ v.co for v in ob.data.vertices)
        polys.extend([basis + i for i in p.vertices] for p in ob.data.polygons)
    boom = BVHTree.FromPolygons(verts, polys)
    # bundel van richtingen op een halve bol rond +Z
    bundel = [Vector((0, 0, 1))]
    for ring, (el, aantal) in enumerate(((55, 5), (20, 6))):
        for i in range(aantal):
            a_ = 2 * math.pi * (i + 0.5 * ring) / aantal
            e = math.radians(el)
            bundel.append(Vector((math.cos(a_) * math.cos(e), math.sin(a_) * math.cos(e), math.sin(e))))

    def ruimte(c, n, ver=20.0):
        """Gemiddelde vrije afstand aan deze kant, over twaalf stralen, hoogstens 'ver' meter."""
        rot_ = Vector((0, 0, 1)).rotation_difference(n)
        som = 0.0
        for d in bundel:
            afstand = boom.ray_cast(c + n * 0.02, rot_ @ d, ver)[3]
            som += ver if afstand is None else afstand
        return som / len(bundel)

    totaal = 0
    for ob in obs:
        mw = ob.matrix_world
        rot = mw.to_3x3().inverted_safe().transposed()
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        keer = []
        for f in bm.faces:
            n = (rot @ f.normal).normalized()
            if n.length < 0.5:
                continue
            c = mw @ f.calc_center_median()
            voor = ruimte(c, n)
            if voor > 7.0:
                continue                    # de normaal kijkt al de hal in
            if ruimte(c, -n) > max(1.0, voor * 1.5):
                keer.append(f)
        for f in keer:
            f.normal_flip()
        totaal += len(keer)
        bm.to_mesh(ob.data)
        bm.free()
        ob.data.update()
    return totaal


def bak_interieur_web(scene, binnen, g, pad, samples=None, schaal=1.0, buiten=None):
    """Het interieur voor de kijker: per gaas één textuur met materiaal, licht en schaduw gebakken.

    Het volledige interieur is te zwaar voor een telefoon (ruim 1,5 miljoen driehoeken op het
    scherm, vooral door de leeuwenkoppen die twintig keer terugkomen). De zware gazen worden
    eerst vereenvoudigd tot het totaal onder het doel ligt; daarna wordt er gebakken. Een gaas dat
    vaker voorkomt (leeuwenkop, voluut) wordt één keer gebakken; alle afdrukken delen die textuur.
    """
    web = g.get("web", {})
    t0 = time.time()
    samples = samples or web.get("bak_samples_interieur", 96)
    belichting = web.get("bak_belichting_interieur", 0.85)
    # Echte ramen: de hal krijgt haar licht van zon en hemel door het glas (zie maak_ramen_doorlatend),
    # de kleurweergave is die van de renders (AgX) met een eigen belichting voor binnen.
    echt = bool(web.get("ramen_doorzichtig"))
    stops = web.get("bak_belichting_interieur_stops", 3.0)
    stops_buiten = g.get("licht", {}).get("belichting", 0.0) + web.get("bak_belichting_stops", 0.0)
    doel = web.get("driehoeken_interieur", 185000)
    groot, klein = int(web.get("textuur_groot_px", 2048) * schaal), int(web.get("textuur_klein_px", 1024) * schaal)
    grens_opp = web.get("grote_textuur_interieur_vanaf_m2", 250.0)
    oud = (scene.cycles.samples, scene.cycles.sample_clamp_indirect)
    scene.cycles.samples = samples
    scene.cycles.sample_clamp_indirect = 4.0      # geen losse felle spikkels van lampen in glanzend hout
    map_uit = os.path.join(os.path.dirname(pad), "_bak")
    os.makedirs(map_uit, exist_ok=True)

    def drie(me):
        return sum(len(p.vertices) - 2 for p in me.polygons)

    # de wachtkamer is vanuit de hal niet te zien en doet in de kijker niet mee
    weglaten = set(web.get("interieur_niet_in_kijker", ["wachtkamer", "buffet"]))
    groepen = {}
    for naam, ob in binnen.items():
        if naam.split(".")[0] in weglaten:
            continue
        groepen.setdefault(ob.data.name, (ob.data, []))[1].append((naam, ob))
    telling = {n: (drie(me), len(lijst)) for n, (me, lijst) in groepen.items()}
    totaal = sum(t * k for t, k in telling.values())
    mal_doel = web.get("driehoeken_per_afdruk", {"masker": 1500, "voluut": 700})

    def vereenvoudig(k, n):
        """Beeldhouwwerk (organisch, vaak herhaald) wordt sterk ingeklapt. Strak werk (hout, bogen, zuilen)
        houdt zijn vorm: daar worden alleen vlakke stukken samengevoegd en daarna zo nodig licht ingeklapt."""
        _kies(k)
        basis = n.split(".")[0]
        t0_ = drie(k.data)
        if basis in mal_doel:
            m = k.modifiers.new("licht", "DECIMATE")
            m.ratio = min(1.0, mal_doel[basis] / max(1, t0_))
            bpy.ops.object.modifier_apply(modifier=m.name)
        elif t0_ > 4000:
            m = k.modifiers.new("vlak", "DECIMATE")
            m.decimate_type = "DISSOLVE"
            m.angle_limit = math.radians(web.get("vlak_hoek_graden", 1.0))
            m.delimit = {"MATERIAL"}
            bpy.ops.object.modifier_apply(modifier=m.name)
            m = k.modifiers.new("drie", "TRIANGULATE")
            bpy.ops.object.modifier_apply(modifier=m.name)
        return t0_, drie(k.data)

    # werkkopieën: per gaas één eigen (zo nodig vereenvoudigd) gaas, gedeeld door alle afdrukken
    werk = []         # (gaasnaam, [kopieën])
    for n, (me, lijst) in groepen.items():
        eigen = me.copy()
        _las(eigen, 0.00005)      # eerst lassen: losse vlakken vallen bij het vereenvoudigen uit elkaar
        kopieen = []
        for naam, ob in lijst:
            k = bpy.data.objects.new("web_" + naam, eigen)
            for sleutel in ob.keys():
                k[sleutel] = ob[sleutel]
            k.matrix_world = ob.matrix_world
            scene.collection.objects.link(k)
            ob.hide_render = True
            kopieen.append(k)
            if len(kopieen) == 1:
                voor, na_ = vereenvoudig(k, n)
                eigen = k.data
                print(f"  gaas {n}: {voor} -> {na_} driehoeken x {len(lijst)}", flush=True)
        werk.append((n, kopieen))
    na = sum(drie(k[0].data) * len(k) for _, k in werk)
    # strak werk licht inklappen, per gaas zo ver als het zonder zichtbare schade kan (in de kijker bekeken)
    inklap = web.get("inklap_interieur", {"betimmering": 0.3, "bogen": 0.45, "zuilen": 0.3, "lampen": 0.3, "loketten": 0.5, "gewelf": 0.6})
    for n, k in werk:
        f = inklap.get(n.split(".")[0])
        if f and len(k) == 1 and drie(k[0].data) > 4000:
            t = drie(k[0].data)
            _kies(k[0])
            m = k[0].modifiers.new("licht", "DECIMATE")
            m.ratio = f
            bpy.ops.object.modifier_apply(modifier=m.name)
            print(f"  licht ingeklapt {n}: {t} -> {drie(k[0].data)} (factor {f:.2f})", flush=True)
    na = sum(drie(k[0].data) * len(k) for _, k in werk)
    print(f"WEB interieur: {totaal} -> {na} driehoeken op het scherm, {len(werk)} gazen", flush=True)

    gekeerd = _keer_naar_de_ruimte(scene, [k[0] for _, k in werk])
    print(f"WEB interieur: {gekeerd} vlakken naar de ruimte gekeerd", flush=True)

    # de ruiten worden eigen objecten: ze worden niet gebakken en krijgen in de kijker doorzichtig glas
    losse_ruiten = []
    if echt:
        for n, kopieen in werk:
            if len(kopieen) != 1:
                continue
            for soort in GLAS_BINNEN:
                namen = [m.name for m in kopieen[0].data.materials]
                if soort in namen:
                    ro = _splits(kopieen[0], namen.index(soort), f"interieur_ruit_{soort}")
                    if ro is not None:
                        losse_ruiten.append((soort, ro))
        print(f"WEB interieur: {sum(len(ro.data.polygons) for _, ro in losse_ruiten)} ruiten losgemaakt", flush=True)

    doelknopen = {}
    for m in bpy.data.materials:
        if m.use_nodes and m.node_tree:
            kn = m.node_tree.nodes.new("ShaderNodeTexImage")
            kn.name = "BAKDOEL"
            for o in m.node_tree.nodes:
                o.select = False
            kn.select = True
            m.node_tree.nodes.active = kn
            doelknopen[m.name] = kn

    resultaten = {}
    donker = {}          # hetzelfde bakbeeld met de belichting van buiten, klein: voor de hal achter de ruiten
    alleen = os.environ.get("BAK_ALLEEN")        # voor een proef: bak alleen dit gaas
    if alleen:
        werk = [(n, k) for n, k in werk if n.split(".")[0] in alleen.split(",")]
    for n, kopieen in werk:
        tb = time.time()
        k = kopieen[0]
        s = k.matrix_world.to_scale()
        opp = sum(p.area for p in k.data.polygons) * s.x * s.z
        px = groot if (opp >= grens_opp and len(kopieen) == 1) else klein
        _uv(k)
        im = bpy.data.images.new("bak_" + n, px, px, alpha=False, float_buffer=True)
        im.colorspace_settings.name = "Linear Rec.709" if echt else "Non-Color"
        for m in k.data.materials:
            doelknopen[m.name].image = im
        _kies(k)
        bpy.ops.object.bake(type="COMBINED", pass_filter={"EMIT", "DIRECT", "INDIRECT", "DIFFUSE", "GLOSSY", "TRANSMISSION"}, margin=6, use_clear=True)
        a = np.empty(px * px * 4, dtype=np.float32)
        im.pixels.foreach_get(a)
        a = a.reshape(px, px, 4)
        kapot = int((~np.isfinite(a[..., :3])).any(axis=2).sum())
        if kapot:
            print(f"  let op: {kapot} texels zonder geldige waarde in {n}", flush=True)
            a = np.nan_to_num(a, nan=0.0, posinf=4.0, neginf=0.0)
            if echt:
                im.pixels.foreach_set(a.ravel())
                im.update()
        if echt:
            a = _toon_weergave(scene, im, os.path.join(map_uit, f"_int_{n.split('.')[0]}.png"), stops)
            if web.get("schim_driehoeken", 0) and len(kopieen) == 1:
                keer = 4 if px >= 1024 else 2
                d = _kleiner(_toon_weergave(scene, im, os.path.join(map_uit, f"_schim_{n.split('.')[0]}.png"), stops_buiten + web.get("schim_stops", 1.5)), keer)
                di = bpy.data.images.new("webschim_" + n.split(".")[0], px // keer, px // keer, alpha=False)
                di.pixels.foreach_set(np.ascontiguousarray(d, dtype=np.float32).ravel())
                di.filepath_raw = os.path.join(map_uit, f"schim_{n.split('.')[0]}.jpg")
                di.file_format = "JPEG"
                scene.render.image_settings.quality = 85
                di.save()
                donker[n] = di
        else:
            a = _toon(a, belichting)
        uit = bpy.data.images.new("webint_" + n.split(".")[0], px, px, alpha=False)
        uit.pixels.foreach_set(a.ravel())
        uit.filepath_raw = os.path.join(map_uit, f"interieur_{n.split('.')[0]}.jpg")
        uit.file_format = "JPEG"
        scene.render.image_settings.quality = 85
        uit.save()
        bpy.data.images.remove(im)
        resultaten[n] = uit
        print(f"BAK interieur {n}: {opp:.0f} m2, {px} px, {len(kopieen)} keer, {time.time() - tb:.0f} s", flush=True)

    alle = []
    for n, kopieen in werk:
        klasse = kopieen[0].get("betrouwbaarheid", "omgeving")
        m = bpy.data.materials.new(f"web_{n.split('.')[0]}_{klasse}")
        m.use_nodes = True
        nt = m.node_tree
        for kn in list(nt.nodes):
            nt.nodes.remove(kn)
        uitk = nt.nodes.new("ShaderNodeOutputMaterial")
        em = nt.nodes.new("ShaderNodeEmission")
        tex = nt.nodes.new("ShaderNodeTexImage")
        tex.image = resultaten[n]
        nt.links.new(tex.outputs["Color"], em.inputs["Color"])
        pad_ = nt.nodes.new("ShaderNodeLightPath")
        mix = nt.nodes.new("ShaderNodeMixShader")
        door = nt.nodes.new("ShaderNodeBsdfTransparent")
        nt.links.new(pad_.outputs["Is Camera Ray"], mix.inputs[0])
        nt.links.new(door.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], uitk.inputs[0])
        me = kopieen[0].data
        me.materials.clear()
        me.materials.append(m)
        me.polygons.foreach_set("material_index", [0] * len(me.polygons))
        for i, k in enumerate(kopieen):
            k.name = f"interieur_{n.split('.')[0]}" + (f"_{i + 1}" if len(kopieen) > 1 else "")
        alle.extend(kopieen)

    # doorzichtig glas voor de kijker
    for soort, ro in losse_ruiten:
        klasse = ro.get("betrouwbaarheid", "omgeving")
        m, nt, b = _principled(f"webruit_{soort}_{klasse}")
        b.inputs["Metallic"].default_value = 0.0
        b.inputs["Roughness"].default_value = 0.08
        dekking = web.get("ruit_dekking_binnen", 0.14)
        patroon = bpy.data.images.get("Patroon_matglas")
        me = ro.data
        if soort == "matglas" and patroon is not None and "Patroon" in me.attributes:
            # zeskantig glas-in-lood: het lood dekt, de ruitjes zijn doorzichtig met hun eigen tint
            w, h = patroon.size
            pa = np.empty(w * h * 4, dtype=np.float32)
            patroon.pixels.foreach_get(pa)
            pa = pa.reshape(h, w, 4)
            grijs = pa[..., :3].mean(axis=2)
            pa[..., 3] = dekking + (1.0 - dekking) * np.clip((0.45 - grijs) / 0.25, 0, 1)
            beeld = bpy.data.images.new("Ruit_matglas", w, h, alpha=True)
            beeld.alpha_mode = "STRAIGHT"
            beeld.pixels.foreach_set(pa.ravel())
            beeld.filepath_raw = os.path.join(map_uit, "ruit_matglas.png")
            beeld.file_format = "PNG"
            beeld.save()
            co = np.empty(len(me.loops) * 3, dtype=np.float32)
            me.attributes["Patroon"].data.foreach_get("vector", co)
            while me.uv_layers:
                me.uv_layers.remove(me.uv_layers[0])
            laag = me.uv_layers.new(name="UVMap")
            laag.data.foreach_set("uv", np.ascontiguousarray(co.reshape(-1, 3)[:, :2]).ravel())
            tex = nt.nodes.new("ShaderNodeTexImage")
            tex.image = beeld
            nt.links.new(tex.outputs["Color"], b.inputs["Base Color"])
            nt.links.new(tex.outputs["Alpha"], b.inputs["Alpha"])
        else:
            b.inputs["Base Color"].default_value = (0.80, 0.86, 0.84, 1)
            b.inputs["Alpha"].default_value = dekking
        _doorschijnend(m)
        me.materials.clear()
        me.materials.append(m)
        me.polygons.foreach_set("material_index", [0] * len(me.polygons))
        alle.append(ro)
    _exporteer(alle, pad, draco=True, jpeg=True, pas_toe=False)
    if losse_ruiten:
        def glas_aan(j):
            for mat in j["materials"]:
                if mat["name"].startswith("webruit_"):
                    mat["alphaMode"] = "BLEND"
                    mat["doubleSided"] = True
                    pbr = mat.setdefault("pbrMetallicRoughness", {})
                    if "baseColorTexture" not in pbr:
                        pbr["baseColorFactor"] = [0.80, 0.86, 0.84, web.get("ruit_dekking_binnen", 0.14)]
        _bewerk_glb(pad, glas_aan)

    # het uitzicht: een rondom-beeld van buiten vanuit het midden van de hal, voor achter de ruiten
    if echt and buiten and web.get("uitzicht_px", 0):
        zicht = [buiten[n_] for n_ in web.get("uitzicht_delen", ["plein", "stoffering", "beplanting", "luifel", "douanegebouw", "bestelgoederengebouw", "ketelhuis"]) if n_ in buiten]
        tijdelijk = []
        gevel = buiten.get("perronzijde")
        if gevel is not None:
            # perron en kap horen bij hetzelfde bouwdeel als de perrongevel. Voor dit beeld wordt het gesplitst:
            # kap en perron blijven te zien, de gevel verdwijnt voor de camera maar houdt zijn schaduw.
            behoud = {"perron", "kapdak", "kapglas", "gietijzer"}
            for deel, houd in (("uitzicht_kap", True), ("uitzicht_gevel", False)):
                ko = _kopie(gevel, deel)
                ko.matrix_world = gevel.matrix_world.copy()
                namen = [m_.name for m_ in ko.data.materials]
                bm = bmesh.new()
                bm.from_mesh(ko.data)
                bmesh.ops.delete(bm, geom=[f for f in bm.faces if (namen[f.material_index] in behoud) != houd], context="FACES")
                bm.to_mesh(ko.data)
                bm.free()
                tijdelijk.append(ko)
            zicht.append(tijdelijk[0])
            zicht += [ob_ for n_, ob_ in buiten.items() if n_.startswith("perronzijde.")]      # spanten en gordingen
            gevel.hide_render = True
        _omgevingsbeeld(scene, zicht, os.path.join(os.path.dirname(pad), "uitzicht.jpg"), standpunt=tuple(web.get("uitzicht_standpunt_m", [0.0, 7.6, 3.6])),
                        breed=int(web["uitzicht_px"] * min(1.0, schaal * 2)), schaduw=True, stops=stops + web.get("uitzicht_stops", -1.5))
        if gevel is not None:
            gevel.hide_render = False
        for ko in tijdelijk:
            me_ = ko.data
            bpy.data.objects.remove(ko)
            bpy.data.meshes.remove(me_)
        print("WEB interieur: uitzicht.jpg gemaakt", flush=True)

    # de hal voor achter de ruiten van het buitenmodel: dezelfde gazen, sterk ingeklapt, met het donkere bakbeeld
    budget = web.get("schim_driehoeken", 0)
    if echt and budget and donker:
        delen = set(web.get("schim_delen", ["hal", "tegels", "gewelf", "bogen", "zuilen", "loketten", "betimmering", "lambrisering", "windvang"]))
        kandidaten = [(n, k[0]) for n, k in werk if n in donker and n.split(".")[0] in delen]
        schim = []
        vast_ = set(web.get("schim_vast", ["hal", "tegels", "lambrisering"]))     # wanden met de raamopeningen: niet inklappen
        omhulsel_ = set(web.get("schim_omhulsel", ["loketten"]))
        for n, k in kandidaten:
            so = _kopie(k, "schim_" + n.split(".")[0])
            so.matrix_world = k.matrix_world.copy()
            if n.split(".")[0] not in vast_:
                _las(so.data, 0.002)
                _alleen_grote_delen(so.data, web.get("schim_min_deel_m2", 1.0))
                if len(so.data.polygons):
                    # vlakke stukken samenvoegen (binnen een eiland van de textuur), dan pas inklappen
                    _kies(so)
                    mod = so.modifiers.new("vlak", "DECIMATE")
                    mod.decimate_type = "DISSOLVE"
                    mod.angle_limit = math.radians(web.get("schim_vlak_hoek_graden", 12.0))
                    mod.delimit = {"UV"}
                    bpy.ops.object.modifier_apply(modifier=mod.name)
                    mod = so.modifiers.new("drie", "TRIANGULATE")
                    bpy.ops.object.modifier_apply(modifier=mod.name)
            beeld_ = donker[n]
            if n.split(".")[0] in omhulsel_ and len(so.data.polygons):
                # Een bouwsel van honderden losse stukken hout klapt niet in. Achter de ruiten volstaat zijn
                # omhulsel in de gemiddelde kleur van het gebakken beeld.
                bm = bmesh.new()
                bm.from_mesh(so.data)
                uit_ = bmesh.ops.convex_hull(bm, input=bm.verts)
                bmesh.ops.delete(bm, geom=[v for v in bm.verts if v not in set(g_ for g_ in uit_["geom"] if isinstance(g_, bmesh.types.BMVert))], context="VERTS")
                bmesh.ops.triangulate(bm, faces=bm.faces)
                bm.to_mesh(so.data)
                bm.free()
                so.data.update()
                w_, h_ = beeld_.size
                pa = np.empty(w_ * h_ * 4, dtype=np.float32)
                beeld_.pixels.foreach_get(pa)
                pa = pa.reshape(-1, 4)[:, :3]
                kleur_ = pa[pa.sum(axis=1) > 0.02].mean(axis=0) if (pa.sum(axis=1) > 0.02).any() else np.array([0.1, 0.1, 0.1])
                beeld_ = bpy.data.images.new("webschim_effen_" + n.split(".")[0], 4, 4, alpha=False)
                beeld_.pixels.foreach_set(np.tile(np.array([*kleur_, 1.0], dtype=np.float32), 16))
                beeld_.filepath_raw = os.path.join(map_uit, f"schim_effen_{n.split('.')[0]}.jpg")
                beeld_.file_format = "JPEG"
                beeld_.save()
                if not so.data.uv_layers:
                    so.data.uv_layers.new(name="UVMap")
            sm = _onverlicht(f"web_schim{n.split('.')[0]}_{k.get('betrouwbaarheid', 'omgeving')}", beeld_)
            so.data.materials.clear()
            so.data.materials.append(sm)
            so.data.polygons.foreach_set("material_index", [0] * len(so.data.polygons))
            schim.append(so)
        schim = [so for so in schim if len(so.data.polygons)]
        # inklappen tot het budget: de grote gazen dragen bij naar hun omvang, in hoogstens vier rondes
        f = 1.0
        for ronde in range(4):
            totaal_s = sum(drie(so.data) for so in schim)
            if totaal_s <= budget:
                break
            groot_ = [so for so in schim if drie(so.data) > 600 and so.name.replace("schim_", "") not in vast_ | omhulsel_]
            f = max(0.03, (budget - (totaal_s - sum(drie(so.data) for so in groot_))) / max(1, sum(drie(so.data) for so in groot_)) * 0.97)
            for so in groot_:
                _kies(so)
                mod = so.modifiers.new("schim", "DECIMATE")
                mod.ratio = f
                bpy.ops.object.modifier_apply(modifier=mod.name)
        for so in schim:
            print(f"  hal achter de ruiten, {so.name}: {drie(so.data)} driehoeken", flush=True)
        schim_pad = os.path.join(map_uit, "hal_schim.glb")
        _exporteer(schim, schim_pad, draco=True, jpeg=True, pas_toe=False)
        print(f"WEB hal_schim.glb: {sum(drie(o.data) for o in schim)} driehoeken (inklapfactor {f:.3f}), {len(schim)} texturen, {os.path.getsize(schim_pad) / 1e6:.1f} MB", flush=True)
        for so in schim:
            me_ = so.data
            bpy.data.objects.remove(so)
            bpy.data.meshes.remove(me_)

    gazen = {k.data for k in alle}
    for k in alle:
        bpy.data.objects.remove(k)
    for me in gazen:
        bpy.data.meshes.remove(me)
    for m_naam, kn in doelknopen.items():
        bpy.data.materials[m_naam].node_tree.nodes.remove(kn)
    for ob in binnen.values():
        ob.hide_render = False
    scene.cycles.samples, scene.cycles.sample_clamp_indirect = oud
    print(f"WEB {os.path.basename(pad)}: {na} driehoeken op het scherm, {len(resultaten)} texturen, {os.path.getsize(pad) / 1e6:.1f} MB, baktijd {time.time() - t0:.0f} s")
