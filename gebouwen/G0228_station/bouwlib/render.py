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


def maak_objecten(B, betrouwbaarheid, klei=False):
    """Zet de verzamelde vlakken om in één object per bouwdeel."""
    objs = {}
    for naam, vlakken in B.delen.items():
        if not vlakken:
            continue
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
        ob = bpy.data.objects.new(naam, me)
        ob["betrouwbaarheid"] = betrouwbaarheid.get(naam, "omgeving")
        bpy.context.scene.collection.objects.link(ob)
        objs[naam] = ob
    return objs


def kleur_betrouwbaarheid(objs):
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
    c.max_bounces = 6
    c.glossy_bounces = 4
    c.diffuse_bounces = 3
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
    for k, v in (("sun_elevation", el), ("sun_rotation", az), ("sun_disc", False), ("air_density", 1.0), ("aerosol_density", 2.5), ("dust_density", 2.5), ("ozone_density", 1.0)):
        try:
            setattr(sky, k, v)
        except Exception:
            pass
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
    noise.inputs["Scale"].default_value = 0.9
    noise.inputs["Detail"].default_value = 7.0
    noise.inputs["Roughness"].default_value = 0.6
    nt.links.new(cmb.outputs[0], noise.inputs["Vector"])
    rng = nt.nodes.new("ShaderNodeMapRange")
    rng.inputs[1].default_value = 0.5 - 0.3 * licht["bewolking"]
    rng.inputs[2].default_value = 0.78 - 0.3 * licht["bewolking"]
    nt.links.new(noise.outputs[0], rng.inputs[0])
    # wolkenkleur: lichtgrijs met donkere buiken
    rng2 = nt.nodes.new("ShaderNodeMapRange")
    rng2.inputs[1].default_value = 0.45
    rng2.inputs[2].default_value = 1.0
    rng2.inputs[3].default_value = 1.0
    rng2.inputs[4].default_value = 0.35
    nt.links.new(noise.outputs[0], rng2.inputs[0])
    wolk = nt.nodes.new("ShaderNodeMix")
    wolk.data_type = "RGBA"
    wolk.blend_type = "MULTIPLY"
    wolk.inputs[0].default_value = 1.0
    k = licht["wolken_helderheid"]
    wolk.inputs[6].default_value = (k, k, k * 1.03, 1)
    nt.links.new(rng2.outputs[0], wolk.inputs[7])
    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    nt.links.new(rng.outputs[0], mix.inputs[0])
    nt.links.new(sky.outputs[0], mix.inputs[6])
    nt.links.new(wolk.outputs[2], mix.inputs[7])
    nt.links.new(mix.outputs[2], bg.inputs[0])
    bg.inputs[1].default_value = licht["lucht_sterkte"]
    # de zon zelf als lamp, groot en zacht door de sluierbewolking
    zon = bpy.data.lights.new("zon", "SUN")
    zon.energy = licht["zon_sterkte"]
    zon.angle = math.radians(licht["zon_zachtheid_graden"])
    zon.color = (1.0, 0.93, 0.82)
    ob = bpy.data.objects.new("zon", zon)
    scene.collection.objects.link(ob)
    naar_zon = Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))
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
    cam.shift_x = sp.get("verschuiving", [0, 0])[0]
    cam.shift_y = sp.get("verschuiving", [0, 0])[1]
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
