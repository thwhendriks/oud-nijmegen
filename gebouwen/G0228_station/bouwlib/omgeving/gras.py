"""Gras met losse sprieten, alleen in de renderscène. Maten staan onder [omgeving.gras] in gebouw.toml.

Op elk vlak met het materiaal "gras" of "noord_gras" komt een raster van 6,25 cm. Een cel telt mee als er recht boven
het gras niets ligt: geen perk, pad, mast of paal. De vrije cellen worden samengevoegd tot vierkante zoden van
6,25 cm tot 1 m. Per maat zijn er enkele zoden gemaakt; elke plek is een verwijzing daarnaar, met een eigen kwartslag.
Langs de graskant hangen sprieten over de rand. In het gemaaide vak liggen de sprieten per baan de andere kant op. Daardoor ontstaan de lichte en donkere strepen
van GN5834 vanzelf, en wisselen ze van plaats als je van de andere kant kijkt. De GLB en het webmodel houden het vlak.
"""
import math
import time

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from .bomen import _materiaal

CEL = 0.0625
KANT = 0.05                    # breedte van de strook sprieten langs de graskant
GRAS = ("gras", "noord_gras")


# ------------------------------------------------------------- zoden

def _zode(maat, d, g, soort):
    """Eén vierkante zode: sprieten van twee stukjes, gebogen en aan de top afgemaaid.
    Bij "baan" liggen ze langs +X. Bij "kant" is het een strookje langs X dat naar -Y overhangt."""
    kant = soort == "kant"
    n = max(4, round(d["sprieten_per_m2"] * maat * (KANT if kant else maat)))
    x, y = g.uniform(-maat / 2, maat / 2, (2, n))
    if kant:
        y = g.uniform(0.0, KANT, n)
    # Pollen: groepjes sprieten die iets hoger en dichter zijn. De golven sluiten aan op de volgende zode.
    pol = sum(np.sin(2 * math.pi * (a * x + b * y) / maat + g.uniform(0, 7)) for a, b in g.integers(-6, 7, (7, 2))) / 2.6 if maat > 0.3 else g.normal(0, 0.7, n)
    lengte = d["hoogte_m"] * np.clip(g.normal(1.0, 0.20, n) + 0.13 * pol, 0.45, 1.6)
    breed = d["spriet_breedte_m"] * g.uniform(0.65, 1.3, n)
    dor = g.random(n) < d["dor"]
    lengte[dor] *= 0.75
    richting = g.uniform(0, 2 * math.pi, n)
    hel = np.abs(g.normal(0, 0.42, n)) + 0.10 + 0.5 * dor
    uit = np.column_stack([np.cos(richting), np.sin(richting)]) * np.sin(hel)[:, None]
    if kant:
        uit = 0.8 * uit - np.column_stack([np.zeros(n), g.uniform(0.2, 0.9, n) * (1 - y / KANT)])
    elif soort == "baan":
        uit = 0.75 * uit + np.array([math.sin(math.radians(d["maai_helling_graden"])), 0.0])
    ver = np.minimum(np.linalg.norm(uit, axis=1), 0.93)
    uit *= (ver / np.maximum(np.linalg.norm(uit, axis=1), 1e-6))[:, None]
    op = np.sqrt(1 - ver ** 2)
    draai = g.uniform(0, 2 * math.pi, n)                       # het blad staat los van de buigrichting
    dwars = np.column_stack([np.cos(draai), np.sin(draai), g.normal(0, 0.15, n)])
    rijen = []
    for t, b in ((0.0, 0.9), (0.55, 1.0), (1.0, 0.35)):
        hart = np.column_stack([x + lengte * uit[:, 0] * t ** 1.7, y + lengte * uit[:, 1] * t ** 1.7, lengte * (t - (1 - op) * t ** 2)])
        if kant:                                               # de buitenste sprieten beginnen in de graskant zelf
            hart[:, 2] -= 0.6 * d["hoogte_m"] * np.clip(1 - 3 * y / KANT, 0, 1)
        rijen += [hart - dwars * (breed * b / 2)[:, None], hart + dwars * (breed * b / 2)[:, None]]
    co = np.stack(rijen, 1).reshape(-1, 3)
    k = np.arange(n)[:, None] * 6
    vlak = np.stack([k + [0, 1, 3, 2], k + [2, 3, 5, 4]], 1).reshape(-1, 4)
    tint = np.clip(0.5 + 0.16 * g.normal(0, 1, n) + 0.10 * pol, 0, 0.88)
    tint = np.where(dor, 1.0, tint)
    return co, vlak, np.repeat(tint, 2)


def _mesh(naam, co, vlak, tint=None):
    me = bpy.data.meshes.new(naam)
    me.vertices.add(len(co))
    me.vertices.foreach_set("co", np.asarray(co, np.float32).ravel())
    me.loops.add(vlak.size)
    me.loops.foreach_set("vertex_index", vlak.astype(np.int32).ravel())
    me.polygons.add(len(vlak))
    me.polygons.foreach_set("loop_start", np.arange(0, vlak.size, 4, dtype=np.int32))
    if tint is not None:
        me.attributes.new("tint", "FLOAT", "FACE").data.foreach_set("value", tint.astype(np.float32))
    me.update(calc_edges=True)
    return me


def _spriet_materiaal(d):
    """Groen met een verschil per spriet en per plek op het gazon; een deel van de sprieten is dor."""
    m, k, lijn = _materiaal("grasspriet")
    plek, tint = k("ShaderNodeNewGeometry").outputs["Position"], k("ShaderNodeAttribute", attribute_name="tint").outputs["Fac"]
    ramp = k("ShaderNodeValToRGB")
    e = ramp.color_ramp.elements
    e[0].color, e[1].color = (*d["kleur_donker"], 1), (*d["kleur_dor"], 1)
    e[1].position = 0.97
    for p, kleur in ((0.86, d["kleur_licht"]),):
        e.new(p).color = (*kleur, 1)
    lijn(tint, ramp.inputs[0])
    kleur = ramp.outputs[0]
    # Grote vlekken (droger, voller) en kleine: hetzelfde patroon als in het vlak eronder
    for schaal, fel, tint_ in ((0.33, 0.30, 0.016), (2.3, 0.26, 0.010)):
        ruis, h, v, hsv = k("ShaderNodeTexNoise"), k("ShaderNodeMath", operation="MULTIPLY_ADD"), k("ShaderNodeMath", operation="MULTIPLY_ADD"), k("ShaderNodeHueSaturation")
        lijn(plek, ruis.inputs["Vector"])
        ruis.inputs["Scale"].default_value, ruis.inputs["Detail"].default_value = schaal, 3.0
        for knoop, mate, midden in ((h, -2 * tint_, 0.5), (v, 2 * fel, 1.0)):
            lijn(ruis.outputs["Fac"], knoop.inputs[0])
            knoop.inputs[1].default_value, knoop.inputs[2].default_value = mate, midden - mate / 2
        lijn(kleur, hsv.inputs["Color"])
        lijn(h.outputs[0], hsv.inputs["Hue"])
        lijn(v.outputs[0], hsv.inputs["Value"])
        kleur = hsv.outputs[0]
    b, door, meng = k("ShaderNodeBsdfPrincipled"), k("ShaderNodeBsdfTranslucent"), k("ShaderNodeMixShader")
    b.inputs["Roughness"].default_value, b.inputs["Specular IOR Level"].default_value = 0.60, 0.20
    lijn(kleur, b.inputs["Base Color"])
    lijn(kleur, door.inputs["Color"])
    meng.inputs[0].default_value = 0.35
    lijn(b.outputs[0], meng.inputs[1])
    lijn(door.outputs[0], meng.inputs[2])
    lijn(meng.outputs[0], k("ShaderNodeOutputMaterial").inputs["Surface"])
    m.diffuse_color = (*d["kleur_licht"], 1)
    return m


# ------------------------------------------------------------- vrije cellen

def _grasvlakken(objs):
    """Driehoeken van alle liggende grasvlakken, in modelcoördinaten."""
    uit = []
    for o in objs:
        soort = [i for i, s in enumerate(o.material_slots) if s.material and s.material.name in GRAS]
        if not soort:
            continue
        o.data.calc_loop_triangles()
        for t in o.data.loop_triangles:
            if t.material_index in soort and t.normal.z > 0.9:
                uit.append([o.matrix_world @ o.data.vertices[i].co for i in t.vertices])
    return np.array(uit)


def _vrij(driehoeken, boom, as_x, oorsprong, buiten=None):
    """Raster in een stelsel met X langs as_x. Geeft per vrije cel de hoogte van het gras (nan = geen gras)."""
    as_y = np.array([-as_x[1], as_x[0]])
    xy = np.stack([(driehoeken[:, :, :2] - oorsprong) @ as_x, (driehoeken[:, :, :2] - oorsprong) @ as_y], -1)
    laag = np.floor(xy.min((0, 1))) - 1
    nx, ny = (np.ceil((xy.max((0, 1)) - laag)).astype(int) + 1) * round(1 / CEL)
    z = np.full((nx, ny), np.nan, np.float32)
    for h, p in zip(driehoeken, (xy - laag) / CEL - 0.5):
        (i0, j0), (i1, j1) = np.maximum(np.floor(p.min(0)).astype(int), 0), np.ceil(p.max(0)).astype(int) + 1
        i, j = np.mgrid[i0:i1, j0:j1]
        a, b, c = p
        det = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(det) < 1e-9:
            continue
        u = ((i - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (j - a[1])) / det
        v = ((b[0] - a[0]) * (j - a[1]) - (i - a[0]) * (b[1] - a[1])) / det
        in_ = (u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6)
        z[i0:i1, j0:j1][in_] = h[:, 2].max()
    mx, my = laag[0] + (np.arange(nx) + 0.5) * CEL, laag[1] + (np.arange(ny) + 0.5) * CEL
    if buiten is not None:
        z[~buiten(mx[:, None], my[None, :])] = np.nan
    omlaag = Vector((0, 0, -1))
    for i, j in np.argwhere(~np.isnan(z)):
        x, y = oorsprong + mx[i] * as_x + my[j] * as_y
        raak = boom.ray_cast(Vector((x, y, z[i, j] + 0.35)), omlaag, 0.35 - 0.004)
        if raak[0] is not None and raak[0].z > z[i, j] + 0.004:
            z[i, j] = np.nan
    return z, laag, as_y


def _kanten(driehoeken, boom, lengte):
    """Stukjes van de graskant met het gras aan de linkerhand. Geeft (x, y, hoogte, richting) per stukje."""
    los = {}
    for h in driehoeken:
        if np.cross(h[1, :2] - h[0, :2], h[2, :2] - h[0, :2]) < 0:
            h = h[::-1]
        for p, q in zip(h, np.roll(h, -1, 0)):
            a, b = (tuple(np.round(r * 1000).astype(int)) for r in (p, q))
            if los.pop((b, a), None) is None:
                los[a, b] = (p, q)
    for p, q in los.values():
        ver = q - p
        l = math.hypot(ver[0], ver[1])
        if l < 1e-3:
            continue
        n = max(1, round(l / lengte))
        in_ = 0.02 * np.array([-ver[1], ver[0]]) / l
        for t in (np.arange(n) + 0.5) / n:
            m = p + ver * t
            raak = boom.ray_cast(Vector((*(m[:2] + in_), m[2] + 0.35)), Vector((0, 0, -1)), 0.35 - 0.004)
            if raak[0] is None or raak[0].z < m[2] + 0.004:
                yield m[0], m[1], m[2], math.atan2(ver[1], ver[0])


def _zoden(z, grootste):
    """Voegt vrije cellen samen: van groot naar klein, elke cel in precies één zode. Geeft (niveau, i, j, hoogte)."""
    vol = [~np.isnan(z)]
    hoog = [z]
    for _ in range(grootste):
        v, h = vol[-1], hoog[-1]
        a, b = v.shape[0] // 2 * 2, v.shape[1] // 2 * 2
        blok = lambda q: np.stack([q[0:a:2, 0:b:2], q[1:a:2, 0:b:2], q[0:a:2, 1:b:2], q[1:a:2, 1:b:2]])
        hb = blok(h)
        gelijk = np.ptp(np.where(np.isnan(hb), 0.0, hb), axis=0) < 0.005
        vol.append(blok(v).all(0) & gelijk)
        hoog.append(np.where(vol[-1], hb[0], np.nan))
    over = np.zeros_like(vol[-1])
    for n in range(grootste, -1, -1):
        for i, j in np.argwhere(vol[n] & ~over):
            yield n, i, j, hoog[n][i, j]
        if n:
            over = np.repeat(np.repeat(vol[n] | over, 2, 0), 2, 1)
            a, b = vol[n - 1].shape
            over = np.pad(over, ((0, max(0, a - over.shape[0])), (0, max(0, b - over.shape[1]))))[:a, :b]


# ------------------------------------------------------------- plaatsen

def maak(objs, G):
    """Zet sprieten op alle grasvlakken. objs: de bouwdelen zonder de lichte beplanting. Geeft de nieuwe objecten terug."""
    t0 = time.time()
    d = G["omgeving"]["gras"]
    driehoeken = _grasvlakken(objs)
    if not len(driehoeken):
        return []
    punten, vlakken = [], []
    x0, y0 = driehoeken[:, :, :2].min((0, 1)) - 1
    x1, y1 = driehoeken[:, :, :2].max((0, 1)) + 1
    for o in objs:
        begin = len(punten)
        punten += [o.matrix_world @ v.co for v in o.data.vertices]
        for p in o.data.polygons:
            c = o.matrix_world @ p.center
            if x0 - 5 < c.x < x1 + 5 and y0 - 5 < c.y < y1 + 5 and c.z < 3:
                vlakken.append([begin + i for i in p.vertices])
    boom = BVHTree.FromPolygons(punten, vlakken)

    m = G["omgeving"]["plantsoenen"]["midden"]
    hart, a = np.array(m["hart_m"]), math.radians(m["as_graden"])
    as_ = np.array([math.cos(a), math.sin(a)])
    (s0, s1), (u0, u1), baan = d["maaivak_s_m"], d["maaivak_u_m"], d["maaibaan_m"]

    def gemaaid(s, u):
        return (s >= s0) & (s < s1) & (u >= u0) & (u < u1)

    def elders(x, y):
        x, y = x - hart[0], y - hart[1]
        return ~gemaaid(x * as_[0] + y * as_[1], -x * as_[1] + y * as_[0])

    g = np.random.default_rng(35)
    col = bpy.data.collections.new("gras")
    bpy.context.scene.collection.children.link(col)
    mat = _spriet_materiaal(d)
    plekken = {}
    for x, y, h, hoek in _kanten(driehoeken, boom, 2 * CEL):
        plekken.setdefault(("kant", 1, int(g.integers(d["varianten"]))), []).append((x, y, h, hoek, 2 * CEL))
    for soort, as_x, oorsprong, buiten, grootste in (("zode", np.array([1.0, 0.0]), np.zeros(2), elders, 4),
                                                     ("baan", as_, hart, gemaaid, round(math.log2(baan / CEL)))):
        z, laag, as_y = _vrij(driehoeken, boom, as_x, oorsprong, buiten)
        for n, i, j, h in _zoden(z, grootste):
            maat = CEL * 2 ** n
            p = laag + (np.array([i, j]) + 0.5) * maat
            if soort == "baan":
                kwart = 0 if math.floor(p[1] / baan) % 2 else 2       # heen en terug
            else:
                kwart = int(g.integers(4))
            xy = oorsprong + p[0] * as_x + p[1] * as_y
            plekken.setdefault((soort, n, int(g.integers(d["varianten"]))), []).append((*xy, h, math.atan2(as_x[1], as_x[0]) + kwart * math.pi / 2, maat))
    obs, uniek, getoond = [], 0, 0
    for (soort, n, variant), rij in sorted(plekken.items()):
        maat = CEL * 2 ** n
        naam = f"gras_{soort}_{n}_{variant}"
        zode = bpy.data.objects.new(naam, _mesh(naam, *_zode(maat, d, np.random.default_rng([35, len(plekken), n, variant]), soort)))
        zode.data.materials.append(mat)
        # Eén vierkantje per plek; Blender zet op elk vierkantje een zode, met X langs de eerste zijde
        r = np.array(rij)
        c, s = np.cos(r[:, 3]), np.sin(r[:, 3])
        ex, ey = np.column_stack([c, s, 0 * c]) * maat / 4, np.column_stack([-s, c, 0 * c]) * maat / 4
        hoeken = np.stack([r[:, :3] - ex - ey, r[:, :3] + ex - ey, r[:, :3] + ex + ey, r[:, :3] - ex + ey], 1)
        drager = bpy.data.objects.new(naam + "_plekken", _mesh(naam + "_plekken", hoeken.reshape(-1, 3), np.arange(4 * len(r)).reshape(-1, 4)))
        drager.instance_type = "FACES"
        drager.show_instancer_for_render = drager.show_instancer_for_viewport = False
        zode.parent = drager
        for o in (drager, zode):
            col.objects.link(o)
            obs.append(o)
        k = 2 * len(zode.data.polygons)
        uniek, getoond = uniek + k, getoond + k * len(r)
    opp = sum(r[4] ** 2 for sleutel, rij in plekken.items() if sleutel[0] != "kant" for r in rij)
    print(f"GRAS: {opp:.0f} m2, {sum(map(len, plekken.values()))} zoden van {len(plekken)} vormen, {uniek} driehoeken uniek, {getoond / 1e6:.0f} miljoen in beeld, {time.time() - t0:.1f} s", flush=True)
    return obs


def wissel(obs, ja=True):
    for o in obs:
        o.hide_render = o.hide_viewport = not ja
