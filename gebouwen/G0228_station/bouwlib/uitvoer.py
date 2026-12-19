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


def _omgevingsbeeld(scene, zichtbaar, pad, standpunt=(0.0, -12.0, 8.0), breed=2048):
    """Rondom-opname (equirectangulair) van lucht en plein, voor de spiegelingen in de kijker.
    Het midden van het beeld kijkt naar +X, rechts daarvan ligt -Y: zo leest three.js het."""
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
        if o.type == "MESH" and o not in zichtbaar and not o.hide_render:
            o.hide_render = True
            verborgen.append(o)
    r = scene.render
    oud = (scene.camera, r.resolution_x, r.resolution_y, r.filepath, r.image_settings.file_format, scene.cycles.samples)
    scene.camera = ob
    r.resolution_x, r.resolution_y = breed, breed // 2
    r.filepath = pad
    r.image_settings.file_format = "JPEG"
    r.image_settings.quality = 88
    scene.cycles.samples = 24
    bpy.ops.render.render(write_still=True)
    scene.camera, r.resolution_x, r.resolution_y, r.filepath, r.image_settings.file_format, scene.cycles.samples = oud
    for o in verborgen:
        o.hide_render = False
    bpy.data.objects.remove(ob)
    bpy.data.cameras.remove(cam)


def _principled(naam):
    m = bpy.data.materials.new(naam)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    return m, m.node_tree, b


def bak_en_schrijf_web(scene, objs, g, pad, samples=None, schaal=1.0):
    """Bakt per bouwdeel materiaal en licht in één textuur en schrijft station_web.glb.
    schaal < 1 verkleint de texturen voor een snelle proef."""
    web = g.get("web", {})
    t0 = time.time()
    samples = samples or web.get("bak_samples", 48)
    belichting = web.get("bak_belichting", 1.5)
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
    weg = _verwijder_binnenkant(list(werk.values()))
    print(f"WEB: {weg} vlakken aan de binnenkant verwijderd", flush=True)

    # welke vlakken zijn ruiten: die krijgen straks een spiegelend materiaal
    ruiten = {}
    for naam, k in werk.items():
        namen = [m.name for m in k.data.materials]
        ruiten[naam] = [p.index for p in k.data.polygons if namen[p.material_index] in ("glas", "glas_lood")]

    # omgeving voor de spiegelingen: lucht en plein, zonder het gebouw
    if spiegel:
        _omgevingsbeeld(scene, [werk["plein"]], os.path.join(os.path.dirname(pad), "lucht.jpg"))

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
        _uv(k)
        im = bpy.data.images.new("bak_" + naam, px, px, alpha=False, float_buffer=True)
        im.colorspace_settings.name = "Non-Color"
        for m in k.data.materials:
            doelknopen[m.name].image = im
        _kies(k)
        nat = spiegel and naam == "plein"
        # het natte plein: de glans komt live in de kijker en wordt daarom niet meegebakken
        passen = {"EMIT", "DIRECT", "INDIRECT", "DIFFUSE"} if nat else {"EMIT", "DIRECT", "INDIRECT", "DIFFUSE", "GLOSSY", "TRANSMISSION"}
        bpy.ops.object.bake(type="COMBINED", pass_filter=passen, margin=6, use_clear=True)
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
                if max(vz[i] for i in p.vertices) > 0.01:
                    idx[p.index] = 1
        if spiegel and ruiten[naam]:
            # ruiten: donker spiegelend glas; de kijker spiegelt er de lucht en het plein in (lucht.jpg)
            gm, gnt, gb = _principled(f"webglas_{naam}_{klasse}")
            gb.inputs["Base Color"].default_value = (*web.get("glas_spiegeling", [0.30, 0.34, 0.38]), 1)
            gb.inputs["Metallic"].default_value = 1.0
            gb.inputs["Roughness"].default_value = web.get("glas_ruwheid", 0.06)
            k.data.materials.append(gm)
            for i in ruiten[naam]:
                idx[i] = 1
        k.data.polygons.foreach_set("material_index", idx)
        k.name = naam + "_web"

    uitvoer = list(werk.values())
    if spiegel:
        # het spiegelbeeld: hetzelfde gaas nog eens, omgekeerd onder het plein
        for naam, k in werk.items():
            if naam == "plein":
                continue
            sp = bpy.data.objects.new(naam + "_spiegel", k.data)
            sp["betrouwbaarheid"] = k.get("betrouwbaarheid", "omgeving")
            sp.scale = (1, 1, -1)
            scene.collection.objects.link(sp)
            uitvoer.append(sp)
        # grond rondom het plein, zodat het spiegelbeeld alleen door de plassen te zien is
        x0, x1, y0, y1 = web.get("plein_grens_m", [-160, 160, -160, 76])
        gx0, gx1, gy0, gy1 = web.get("grond_grens_m", [x0 - 90, x1 + 90, y0 - 110, y1 + 80])
        me = bpy.data.meshes.new("grond")
        me.from_pydata([(gx0, gy0, 0), (gx1, gy0, 0), (gx1, gy1, 0), (gx0, gy1, 0), (x0, y0, 0), (x1, y0, 0), (x1, y1, 0), (x0, y1, 0)], [],
                       [(0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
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
    _exporteer(uitvoer, pad, draco=True, jpeg=True, pas_toe=False)

    if spiegel:
        def pas_aan(j):
            for mat in j["materials"]:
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
        _bewerk_glb(pad, pas_aan)

    drie = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in uitvoer)
    for o in uitvoer:
        if o.name.endswith("_spiegel") or o.name == "grond_web":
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
