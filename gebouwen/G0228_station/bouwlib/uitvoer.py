"""Uitvoer naar GLB: het volledige model en het lichte webmodel met ingebakken licht.

station.glb      alle geometrie, per bouwdeel een object, effen kleuren per materiaal.
station_web.glb  dezelfde geometrie; per bouwdeel één textuur (hoogstens 2048 x 2048)
                 waarin materiaal, licht en schaduw zijn gebakken. Onverlicht materiaal,
                 Draco-compressie, JPEG-texturen. De naam van elk materiaal eindigt op de
                 betrouwbaarheid (web_<bouwdeel>_<A|B|C|omgeving>); index.html gebruikt dat
                 voor de knop met de betrouwbaarheidskleuren.
"""
import math
import os
import time

import bmesh
import bpy
import numpy as np


def _kies(ob):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def _kopie(ob, naam):
    me = ob.data.copy()
    nieuw = bpy.data.objects.new(naam, me)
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


def _exporteer(obs, pad, draco, jpeg=False):
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    for o in obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    kw = dict(filepath=pad, export_format="GLB", use_selection=True, export_apply=True, export_yup=True,
              export_extras=True, export_cameras=False, export_lights=False, export_animations=False,
              export_draco_mesh_compression_enable=draco)
    if draco:
        kw.update(export_draco_mesh_compression_level=6, export_draco_position_quantization=14,
                  export_draco_normal_quantization=10, export_draco_texcoord_quantization=12)
    if jpeg:
        kw.update(export_image_format="JPEG", export_image_quality=82)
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
    _exporteer(kopieen, pad, draco=False)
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


def _verwijder_binnenkant(obs, n_stralen=14, bereik=80.0):
    """Haalt vlakken weg die van buiten nooit te zien zijn: de rugzijde van muren en alles binnen de schil.
    Een vlak telt als binnenkant wanneer geen enkele straal vanaf het vlak de open lucht bereikt.
    Dat scheelt de helft van de textuurruimte."""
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
    weg_totaal = 0
    for ob in obs:
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        weg = []
        for f in bm.faces:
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
            if not vrij:
                weg.append(f)
        weg_totaal += len(weg)
        bmesh.ops.delete(bm, geom=weg, context="FACES")
        bm.to_mesh(ob.data)
        bm.free()
        ob.data.update()
    return weg_totaal


def _uv(ob, hoek=66.0, marge=0.004):
    _kies(ob)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(hoek), island_margin=marge, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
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


def bak_en_schrijf_web(scene, objs, g, pad, samples=None):
    """Bakt per bouwdeel materiaal en licht in één textuur en schrijft station_web.glb."""
    web = g.get("web", {})
    t0 = time.time()
    samples = samples or web.get("bak_samples", 48)
    belichting = web.get("bak_belichting", 1.5)
    groot, klein = web.get("textuur_groot_px", 2048), web.get("textuur_klein_px", 1024)
    grens_opp = web.get("grote_textuur_vanaf_m2", 600.0)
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
    weg = _verwijder_binnenkant(list(werk.values()))
    print(f"WEB: {weg} vlakken aan de binnenkant verwijderd", flush=True)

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
    for naam, k in werk.items():
        tb = time.time()
        opp = sum(p.area for p in k.data.polygons)
        px = groot if opp >= grens_opp else klein
        _uv(k)
        im = bpy.data.images.new("bak_" + naam, px, px, alpha=False, float_buffer=True)
        im.colorspace_settings.name = "Non-Color"
        for m in k.data.materials:
            doelknopen[m.name].image = im
        _kies(k)
        bpy.ops.object.bake(type="COMBINED", pass_filter={"EMIT", "DIRECT", "INDIRECT", "DIFFUSE", "GLOSSY", "TRANSMISSION"}, margin=6, use_clear=True)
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
        print(f"BAK {naam}: {opp:.0f} m2, {px} px, {time.time() - tb:.0f} s", flush=True)

    # onverlicht materiaal per bouwdeel met de gebakken textuur
    for naam, k in werk.items():
        klasse = k.get("betrouwbaarheid", "omgeving")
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
        k.data.polygons.foreach_set("material_index", [0] * len(k.data.polygons))
        k.name = naam + "_web"
    _exporteer(list(werk.values()), pad, draco=True, jpeg=True)

    drie = sum(sum(len(p.vertices) - 2 for p in k.data.polygons) for k in werk.values())
    for k in werk.values():
        me = k.data
        bpy.data.objects.remove(k)
        bpy.data.meshes.remove(me)
    for m_naam, n in doelknopen.items():
        bpy.data.materials[m_naam].node_tree.nodes.remove(n)
    for ob in objs.values():
        ob.hide_render = False
    scene.cycles.samples = oude_samples
    print(f"WEB {os.path.basename(pad)}: {drie} driehoeken, {len(resultaten)} texturen, {os.path.getsize(pad) / 1e6:.1f} MB, baktijd {time.time() - t0:.0f} s")
