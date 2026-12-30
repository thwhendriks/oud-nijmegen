"""Scène, licht, camera's en renderen met Cycles op Metal."""
import math
import os
import time
import bpy
from mathutils import Vector, Matrix
from .materialen import BETROUWBAARHEID


def leeg_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    return bpy.context.scene


def _gaas(naam, vlakken, klei):
    verts, faces, mats, idx = [], [], [], []
    for mat, pts in vlakken:
        if klei:
            mat = "klei"
        if mat not in mats:
            mats.append(mat)
        i = len(verts)
        verts.extend(pts)
        faces.append(list(range(i, i + len(pts))))
        idx.append(mats.index(mat))
    me = bpy.data.meshes.new(naam)
    me.from_pydata(verts, [], faces)
    for mnaam in mats:
        me.materials.append(bpy.data.materials[mnaam])
    me.polygons.foreach_set("material_index", idx)
    me.update()
    ruit_uv(me, vlakken)
    return me


def maak_objecten(B, betrouwbaarheid, klei=False):
    """Zet de verzamelde vlakken om in één object per bouwdeel. Vormen die vaker voorkomen (Bouwer.plaats) worden
    losse objecten met een gedeeld gaas; het deel van hun naam voor de punt is het bouwdeel."""
    objs = {}
    werk = [(naam, _gaas(naam, vlakken, klei), None) for naam, vlakken in B.delen.items() if vlakken]
    gazen = {naam: _gaas(naam, vlakken, klei) for naam, vlakken in B.vormen.items() if vlakken}
    werk += [(naam, gazen[vorm], matrix) for naam, vorm, matrix in B.plaatsen if vorm in gazen]
    for naam, me, matrix in werk:
        ob = bpy.data.objects.new(naam, me)
        if matrix is not None:
            ob.matrix_world = matrix
        ob["betrouwbaarheid"] = betrouwbaarheid.get(naam.split(".")[0], "omgeving")
        bpy.context.scene.collection.objects.link(ob)
        objs[naam] = ob
    if not klei:
        for doe in B.na_objecten:
            doe(objs)
    return objs


def ruit_uv(me, vlakken):
    """Legt op de ruiten een eigen UV-laag 'Ruit' voor het patroon van het glas.

    Glas-in-lood krijgt per opening dezelfde verdeling als de binnenwand van de hal
    (interieur_detail.bekleed): vijf tegels van het patroon over de breedte, één tegel per 0,9 m hoogte.
    Zo valt het lood buiten precies samen met het lood binnen. De ronde wijzerplaat (meer dan twintig
    hoekpunten) en blank glas krijgen meters, voor de golving van oud getrokken glas."""
    namen = [m.name for m in me.materials]
    if not any(n in ("glas", "glas_lood") for n in namen):
        return
    if "UVMap" not in me.uv_layers:
        me.uv_layers.new(name="UVMap")          # eerst de laag voor het bakken: die blijft de eerste
    if "Ruit" not in me.uv_layers:
        me.uv_layers.new(name="Ruit", do_init=False)
    me.uv_layers["UVMap"].active = True
    me.uv_layers["UVMap"].active_render = True
    laag = me.uv_layers["Ruit"].data
    for p in me.polygons:
        n = namen[p.material_index]
        if n not in ("glas", "glas_lood"):
            continue
        pts = [me.vertices[i].co for i in p.vertices]
        us = [q.x + q.y for q in pts]
        u0, z0 = min(us), min(q.z for q in pts)
        b = max(us) - u0
        if n == "glas_lood" and hasattr(vlakken[p.index][1], "uv"):
            uv = vlakken[p.index][1].uv          # drielichten boven de drie hoofdingangen
        elif n == "glas_lood" and len(pts) <= 20 and b > 1e-6:
            uv = [((a - u0) * 5 / b, (q.z - z0) / 0.9) for a, q in zip(us, pts)]
        else:
            uv = [(a / 1.2, q.z / 1.2) for a, q in zip(us, pts)]
        for li, t in zip(p.loop_indices, uv):
            laag[li].uv = t


def kleur_betrouwbaarheid(objs):
    """Vervangt de materialen door de kleur van de betrouwbaarheid. Geeft terug wat nodig is om te herstellen."""
    oud = {}
    for naam, ob in objs.items():
        idx = [0] * len(ob.data.polygons)
        ob.data.polygons.foreach_get("material_index", idx)
        oud[naam] = (list(ob.data.materials), idx)
    _kleur(objs)
    return oud


def herstel_materialen(objs, oud):
    for naam, ob in objs.items():
        mats, idx = oud[naam]
        ob.data.materials.clear()
        for m in mats:
            ob.data.materials.append(m)
        ob.data.polygons.foreach_set("material_index", idx)


def _kleur(objs):
    for ob in objs.values():
        m = bpy.data.materials["betr_" + ob["betrouwbaarheid"]]
        ob.data.materials.clear()
        ob.data.materials.append(m)
        ob.data.polygons.foreach_set("material_index", [0] * len(ob.data.polygons))


def cycles(scene, breed, hoog, samples):
    scene.render.engine = "CYCLES"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        prefs.compute_device_type = "METAL"
        prefs.get_devices()
        for d in prefs.devices:
            d.use = d.type == "METAL" and "GPU" in d.name
        scene.cycles.device = "GPU"
        print("Cycles op:", [d.name for d in prefs.devices if d.use])
    except Exception as e:  # geen GPU: reken op de processor
        print("Geen Metal, reken op de CPU:", e)
    c = scene.cycles
    c.samples = samples
    c.use_adaptive_sampling = True
    c.adaptive_threshold = 0.02
    c.use_denoising = True
    try:
        c.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    # genoeg weerkaatsingen voor het licht dat van het plein onder de luifel en de perronkap terugkomt
    c.max_bounces = 12
    c.glossy_bounces = 4
    c.diffuse_bounces = 8
    c.sample_clamp_indirect = 10.0
    c.caustics_reflective = False
    c.caustics_refractive = False
    r = scene.render
    r.resolution_x, r.resolution_y, r.resolution_percentage = breed, hoog, 100
    r.image_settings.file_format = "PNG"
    r.image_settings.color_mode = "RGB"
    try:
        scene.view_settings.view_transform = "AgX"
        scene.view_settings.look = "AgX - Medium High Contrast"
    except Exception as e:
        print("Kleurweergave:", e)


def wereld(scene, licht):
    """Zacht Hollands licht na regen: gebroken bewolking, lage waterige zon."""
    w = bpy.data.worlds.new("lucht")
    w.use_nodes = True
    scene.world = w
    nt = w.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    uit = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    nt.links.new(bg.outputs[0], uit.inputs[0])
    sky = nt.nodes.new("ShaderNodeTexSky")
    for soort in ("MULTIPLE_SCATTERING", "NISHITA", "HOSEK_WILKIE"):
        try:
            sky.sky_type = soort
            break
        except Exception:
            continue
    az = math.radians(licht["zon_azimut_graden"])
    el = math.radians(licht["zon_hoogte_graden"])
    naar_zon = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
    # De zon komt uit het hemelmodel zelf: sterkte en kleur volgen dan uit de weg van het licht door de
    # dampkring bij deze zonshoogte, en zon en lucht passen bij elkaar. Zonder die schakelaar een losse lamp.
    uit_hemel = licht.get("zon_uit_hemel", False)
    # Het hemelmodel van Blender legt de zon bij draaiing 0 op +Y; de azimut hier telt vanaf het plein (-Y).
    for k, v in (("sun_elevation", el), ("sun_rotation", math.pi - az), ("sun_disc", uit_hemel), ("air_density", 1.0),
                 ("aerosol_density", licht.get("lucht_aerosol", 2.5)), ("dust_density", licht.get("lucht_stof", 2.5)), ("ozone_density", 1.0)):
        try:
            setattr(sky, k, v)
        except Exception:
            pass
    if uit_hemel:
        sky.sun_size = math.radians(licht["zon_zachtheid_graden"])
        sky.sun_intensity = licht.get("zon_doorlating", 1.0)
    co = nt.nodes.new("ShaderNodeTexCoord")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(co.outputs["Generated"], sep.inputs[0])
    add = nt.nodes.new("ShaderNodeMath")
    add.operation = "ADD"
    add.inputs[1].default_value = 0.22
    nt.links.new(sep.outputs[2], add.inputs[0])
    mx = nt.nodes.new("ShaderNodeMath")
    mx.operation = "MAXIMUM"
    mx.inputs[1].default_value = 0.05
    nt.links.new(add.outputs[0], mx.inputs[0])
    dx = nt.nodes.new("ShaderNodeMath")
    dx.operation = "DIVIDE"
    nt.links.new(sep.outputs[0], dx.inputs[0])
    nt.links.new(mx.outputs[0], dx.inputs[1])
    dy = nt.nodes.new("ShaderNodeMath")
    dy.operation = "DIVIDE"
    nt.links.new(sep.outputs[1], dy.inputs[0])
    nt.links.new(mx.outputs[0], dy.inputs[1])
    cmb = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(dx.outputs[0], cmb.inputs[0])
    nt.links.new(dy.outputs[0], cmb.inputs[1])
    cmb.inputs[2].default_value = licht.get("wolken_zaad", 3.0)
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = licht.get("wolken_schaal", 0.55)
    noise.inputs["Detail"].default_value = 9.0
    noise.inputs["Roughness"].default_value = 0.58
    try:
        noise.inputs["Distortion"].default_value = 0.15
    except Exception:
        pass
    nt.links.new(cmb.outputs[0], noise.inputs["Vector"])
    # dekking: 0 = open lucht, 1 = wolk. De dikke kernen zijn donkerder dan de randen.
    lo = 0.63 - 0.3 * licht["bewolking"]
    rng = nt.nodes.new("ShaderNodeMapRange")
    rng.inputs[1].default_value = lo
    rng.inputs[2].default_value = lo + licht.get("wolken_rand", 0.12)
    nt.links.new(noise.outputs[0], rng.inputs[0])
    rng2 = nt.nodes.new("ShaderNodeMapRange")
    rng2.inputs[1].default_value = lo + 0.08
    rng2.inputs[2].default_value = lo + 0.5
    rng2.inputs[3].default_value = 1.0
    rng2.inputs[4].default_value = licht.get("wolken_buik", 0.5)
    # tweede, fijnere ruis breekt het vlakke grijs van de dikke wolken
    noise2 = nt.nodes.new("ShaderNodeTexNoise")
    noise2.inputs["Scale"].default_value = licht.get("wolken_schaal", 0.55) * 2.3
    noise2.inputs["Detail"].default_value = 8.0
    cmb2 = nt.nodes.new("ShaderNodeCombineXYZ")
    nt.links.new(dx.outputs[0], cmb2.inputs[0])
    nt.links.new(dy.outputs[0], cmb2.inputs[1])
    cmb2.inputs[2].default_value = licht.get("wolken_zaad", 3.0) + 11.0
    nt.links.new(cmb2.outputs[0], noise2.inputs["Vector"])
    som = nt.nodes.new("ShaderNodeMath")
    som.operation = "MULTIPLY_ADD"
    nt.links.new(noise2.outputs[0], som.inputs[0])
    som.inputs[1].default_value = 0.45
    nt.links.new(noise.outputs[0], som.inputs[2])
    sub = nt.nodes.new("ShaderNodeMath")
    sub.operation = "SUBTRACT"
    nt.links.new(som.outputs[0], sub.inputs[0])
    sub.inputs[1].default_value = 0.225
    nt.links.new(sub.outputs[0], rng2.inputs[0])
    wolk = nt.nodes.new("ShaderNodeMix")
    wolk.data_type = "RGBA"
    wolk.blend_type = "MULTIPLY"
    wolk.inputs[0].default_value = 1.0
    k = licht["wolken_helderheid"]
    wolk.inputs[6].default_value = (k, k * 0.99, k * 0.97, 1)
    # wolken aan de kant van de zon zijn lichter dan de bui die aan de andere kant wegtrekt
    richting = nt.nodes.new("ShaderNodeVectorMath")
    richting.operation = "DOT_PRODUCT"
    nt.links.new(co.outputs["Generated"], richting.inputs[0])
    richting.inputs[1].default_value = naar_zon
    if licht.get("wolken_zonzijde", 0.0):
        zz = nt.nodes.new("ShaderNodeMapRange")
        zz.inputs[1].default_value = -0.3
        zz.inputs[2].default_value = 1.0
        zz.inputs[3].default_value = 1.0
        zz.inputs[4].default_value = 1.0 + licht["wolken_zonzijde"]
        nt.links.new(richting.outputs["Value"], zz.inputs[0])
        schaal = nt.nodes.new("ShaderNodeVectorMath")
        schaal.operation = "SCALE"
        schaal.inputs[0].default_value = (k, k * 0.99, k * 0.97)
        nt.links.new(zz.outputs[0], schaal.inputs["Scale"])
        nt.links.new(schaal.outputs[0], wolk.inputs[6])
    nt.links.new(rng2.outputs[0], wolk.inputs[7])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    if uit_hemel:
        # Het wolkendek trekt open rond de zon, anders dekt een wolk de schijf af. De ruis gaat daar omlaag, in plaats van dat er een rondje uit
        # de wolken wordt gesneden: zo volgt de opening de vorm van de wolken.
        binnen, buiten = licht.get("wolken_gat_graden", (4.0, 30.0))
        gat = nt.nodes.new("ShaderNodeMapRange")
        gat.interpolation_type = "SMOOTHSTEP"
        gat.inputs[1].default_value = math.cos(math.radians(buiten))
        gat.inputs[2].default_value = math.cos(math.radians(binnen))
        gat.inputs[3].default_value = 0.0
        gat.inputs[4].default_value = 1.0
        nt.links.new(richting.outputs["Value"], gat.inputs[0])
        dunner = nt.nodes.new("ShaderNodeMath")
        dunner.operation = "MULTIPLY_ADD"
        nt.links.new(gat.outputs[0], dunner.inputs[0])
        dunner.inputs[1].default_value = -licht.get("wolken_gat_diepte", 0.25)
        nt.links.new(noise.outputs[0], dunner.inputs[2])
        nt.links.new(dunner.outputs[0], rng.inputs[0])
    nt.links.new(rng.outputs[0], mix.inputs[0])
    nt.links.new(sky.outputs[0], mix.inputs[6])
    nt.links.new(wolk.outputs[2], mix.inputs[7])
    # nevel aan de horizon: de lucht loopt naar beneden uit in lichtgrijs
    nevel = nt.nodes.new("ShaderNodeMapRange")
    nevel.inputs[1].default_value = 0.0
    nevel.inputs[2].default_value = 0.22
    nevel.inputs[3].default_value = licht.get("nevel", 0.8)
    nevel.inputs[4].default_value = 0.0
    nt.links.new(sep.outputs[2], nevel.inputs[0])
    mix2 = nt.nodes.new("ShaderNodeMix")
    mix2.data_type = "RGBA"
    nt.links.new(nevel.outputs[0], mix2.inputs[0])
    nt.links.new(mix.outputs[2], mix2.inputs[6])
    kn = k * 0.8
    mix2.inputs[7].default_value = (kn, kn * 1.01, kn * 1.03, 1)
    nt.links.new(mix2.outputs[2], bg.inputs[0])
    bg.inputs[1].default_value = licht["lucht_sterkte"]
    # De zon als losse lamp, groot en zacht door de sluierbewolking. Komt de zon uit het hemelmodel, dan
    # staat de lamp er wel maar geeft hij geen licht: de bladen van het interieur (doorsnede,
    # betrouwbaarheid) vervangen de hemel door een effen vel en zetten deze lamp dan zelf aan.
    zon = bpy.data.lights.new("zon", "SUN")
    zon.energy = 0.0 if uit_hemel else licht["zon_sterkte"]
    zon.angle = math.radians(licht["zon_zachtheid_graden"])
    zon.color = tuple(licht.get("zon_kleur", (1.0, 0.9, 0.76)))
    ob = bpy.data.objects.new("zon", zon)
    scene.collection.objects.link(ob)
    ob.rotation_euler = (-naar_zon).to_track_quat("-Z", "Y").to_euler()
    scene.view_settings.exposure = licht.get("belichting", 0.0)


def camera(scene, sp, breedte=None):
    """Zet de camera op een standpunt uit gebouw.toml en past de beeldverhouding aan."""
    cam = bpy.data.cameras.new(sp["naam"])
    ob = bpy.data.objects.new("cam_" + sp["naam"], cam)
    scene.collection.objects.link(ob)
    yaw, pitch, roll = (math.radians(a) for a in sp["kijk_graden"])
    F = Vector((math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch)))
    R = Vector((math.sin(yaw), -math.cos(yaw), 0))
    U = R.cross(F)
    R2 = R * math.cos(roll) + U * math.sin(roll)
    U2 = U * math.cos(roll) - R * math.sin(roll)
    M = Matrix((R2, U2, -F)).transposed()
    ob.matrix_world = Matrix.Translation(Vector(sp["positie_m"])) @ M.to_4x4()
    cam.sensor_fit = "HORIZONTAL"
    cam.sensor_width = 36.0
    cam.lens = sp["brandpunt_mm"]
    cam.shift_x, cam.shift_y = sp.get("verschuiving", [0, 0])
    # Een oude afdruk kan in de hoogte gerekt of gekrompen zijn. Blender rekt de verschuiving mee, zoals de afspraak in hulp/zoek_camera.py.
    rek = sp.get("hoogteschaal", 1)
    scene.render.pixel_aspect_x, scene.render.pixel_aspect_y = max(rek, 1), max(1/rek, 1)
    cam.clip_start = 0.3
    cam.clip_end = 2000
    if sp.get("scherptediepte_m"):
        cam.dof.use_dof = True
        cam.dof.focus_distance = sp["scherptediepte_m"]
        cam.dof.aperture_fstop = sp.get("diafragma", 8.0)
    scene.camera = ob
    bw, bh = sp["beeld_px"]
    if breedte:
        scene.render.resolution_x = breedte
        scene.render.resolution_y = int(round(breedte * bh / bw / 2) * 2)
    return ob


def render(scene, pad):
    scene.render.filepath = pad
    t = time.time()
    bpy.ops.render.render(write_still=True)
    dt = time.time() - t
    print(f"RENDER {os.path.basename(pad)}: {dt:.1f} s")
    return dt


def nabewerk(pad, vignet=0.25, korrel=0.012, zaad=1):
    """Lichte fotografische nabewerking van een opgeslagen render: vignettering en filmkorrel.
    Alleen op de eindrender; de vergelijkingsrenders blijven onbewerkt."""
    import numpy as np
    im = bpy.data.images.load(pad)
    w, h = im.size
    a = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)
    yy, xx = np.mgrid[0:h, 0:w]
    r2 = ((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (w / 2)) ** 2
    a[..., :3] *= (1.0 - vignet * np.clip(r2, 0, 1.3) ** 1.5)[..., None]
    rng = np.random.default_rng(zaad)
    ruis = rng.normal(0.0, korrel, (h, w)).astype(np.float32)
    a[..., :3] = np.clip(a[..., :3] + ruis[..., None] * (0.5 + a[..., :3]), 0, 1)
    im.pixels.foreach_set(a.ravel())
    im.filepath_raw = pad
    im.file_format = "PNG"
    im.save()
    bpy.data.images.remove(im)
