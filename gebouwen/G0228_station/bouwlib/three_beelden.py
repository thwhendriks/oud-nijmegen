"""De papieren (B1.10) en de schilderingen (B1.2.1) van de hal, voor de three.js-kijker gebundeld.

In het model heeft elk papier en elke schildering een eigen materiaal met een eigen beeld. In de browser zou dat ruim
dertig losse texturen en tekenopdrachten geven. Deze stap legt ze per soort bij elkaar op één vel, op ware grootte: elke
plek in de hal krijgt een eigen vak, ook als hetzelfde beeld vaker hangt, zodat het vel ook als lichtkaart kan dienen.
Plaats, maat en beeld veranderen niet: die komen uit het materiaal zelf (interieur_borden, interieur_materialen)."""
import fnmatch
import math
import bpy
import numpy as np
from mathutils import Vector

LAAG = "Beeld"                   # UV-laag; three_uitvoer neemt hem over als lichtkaart
MARGE_M = 0.03


def _lees(mat):
    """(hoek, rechts, boven, beeld, band) uit het materiaal: de plek van het beeld volgt uit drie hoeken."""
    n = mat.node_tree.nodes
    tex = next(q for q in n if q.type == "TEX_IMAGE")
    uv = tex.inputs[0].links[0].from_node
    langs = [uv.inputs[i].links[0].from_node for i in (0, 1)]
    plek = langs[0].inputs[0].links[0].from_node
    assen = []
    for q in langs:
        a = Vector(q.inputs[1].default_value)        # as gedeeld door zijn lengte in het kwadraat
        assen.append(a / a.length_squared)
    return Vector(plek.inputs[1].default_value), *assen, tex.image, tex.image.colorspace_settings.name == "Non-Color"


def _pixels(im):
    w, h = im.size
    a = np.empty(w * h * 4, dtype=np.float32)
    im.pixels.foreach_get(a)
    return a.reshape(h, w, 4)[..., :3]


def _srgb(c):
    c = np.asarray(c, dtype=np.float32)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.clip(c, 1e-6, None) ** (1 / 2.4) - 0.055)


def _schik(maten):
    """Legt rechthoeken (m) in rijen op een vierkant vel, hoogste eerst. Geeft (plaatsen, zijde)."""
    volgorde = sorted(range(len(maten)), key=lambda i: (-maten[i][1], i))
    opp = sum((b + MARGE_M) * (h + MARGE_M) for b, h in maten)
    zijde = max(math.sqrt(opp), max(b for b, _ in maten) + 2 * MARGE_M)
    while True:
        x = y = MARGE_M
        rij, plaats = 0.0, {}
        for i in volgorde:
            b, h = maten[i]
            if x + b + MARGE_M > zijde:
                x, y, rij = MARGE_M, y + rij + MARGE_M, 0.0
            plaats[i] = (x, y)
            x += b + MARGE_M
            rij = max(rij, h)
        if y + rij + MARGE_M <= zijde:
            return plaats, zijde
        zijde *= 1.01


def bundel(binnen, patroon, naam, px, kleur):
    """Vervangt alle materialen die op patroon lijken door één materiaal met één vel. kleur: inkt en steen van de opschriften."""
    vlakken = []                                      # (object, vlak, materiaal)
    for ob in binnen.values():
        for p in ob.data.polygons:
            m = ob.data.materials[p.material_index] if ob.data.materials else None
            if m and fnmatch.fnmatch(m.name, patroon):
                vlakken.append((ob, p.index, m))
    if not vlakken:
        return None
    mats = sorted({m for _, _, m in vlakken}, key=lambda m: m.name)
    info = {m: _lees(m) for m in mats}
    plaats, zijde = _schik([(info[m][1].length, info[m][2].length) for m in mats])
    vel = np.full((px, px, 3), 0.5, dtype=np.float32)
    bron = {}
    for i, m in enumerate(mats):
        _, u, v, im, band = info[m]
        if im.name not in bron:
            a = _pixels(im)
            if band:                                   # zwart wordt inkt, wit wordt steen
                inkt, steen = (np.array(kleur[k][:3], dtype=np.float32) for k in ("inkt", "steen"))
                a = _srgb(inkt + a * (steen - inkt))
            bron[im.name] = a
        a = bron[im.name]
        x, y = plaats[i]
        s = px / zijde
        rand = MARGE_M / 2                             # het beeld loopt door in de halve marge: geen vreemde kleur bij de randen
        x0, x1 = int((x - rand) * s), min(px, math.ceil((x + u.length + rand) * s))
        y0, y1 = int((y - rand) * s), min(px, math.ceil((y + v.length + rand) * s))
        h, w = a.shape[:2]
        # Bij verkleinen het gemiddelde van een paar monsters per pixel, anders breken de dunne letters.
        n = max(1, math.ceil(max(w / (u.length * s), h / (v.length * s))))
        t = (np.arange(n) + 0.5) / n
        som = 0
        for dy in t:
            fy = np.clip(((np.arange(y0, y1) + dy) / s - y) / v.length * h - 0.5, 0, h - 1)
            j = np.minimum(fy.astype(int), h - 2)
            gy = (fy - j)[:, None, None]
            for dx in t:
                fx = np.clip(((np.arange(x0, x1) + dx) / s - x) / u.length * w - 0.5, 0, w - 1)
                k = np.minimum(fx.astype(int), w - 2)
                gx = (fx - k)[None, :, None]
                som = som + (a[j][:, k] * (1 - gx) + a[j][:, k + 1] * gx) * (1 - gy) + (a[j + 1][:, k] * (1 - gx) + a[j + 1][:, k + 1] * gx) * gy
        vel[y0:y1, x0:x1] = som / n ** 2

    beeld = bpy.data.images.new(naam, px, px)
    beeld.pixels.foreach_set(np.concatenate([np.clip(vel, 0, 1), np.ones((px, px, 1), dtype=np.float32)], axis=2).ravel())
    beeld.update()
    beeld.pack()
    mat = bpy.data.materials.new(naam)
    mat.use_nodes = True
    nt = mat.node_tree
    bs = next(q for q in nt.nodes if q.type == "BSDF_PRINCIPLED")
    tex, uvm = nt.nodes.new("ShaderNodeTexImage"), nt.nodes.new("ShaderNodeUVMap")
    tex.image, uvm.uv_map = beeld, LAAG
    nt.links.new(uvm.outputs[0], tex.inputs[0])
    nt.links.new(tex.outputs[0], bs.inputs["Base Color"])
    oud = next(q for q in mats[0].node_tree.nodes if q.type == "BSDF_PRINCIPLED")
    bs.inputs["Roughness"].default_value = oud.inputs["Roughness"].default_value
    mat.diffuse_color = mats[0].diffuse_color

    nummer = {m: i for i, m in enumerate(mats)}
    per = {}
    for ob, i, m in vlakken:
        per.setdefault(ob.name, (ob, []))[1].append((i, m))
    fout = 0.0
    for ob, lijst in per.values():
        me = ob.data
        laag = me.uv_layers.get(LAAG) or me.uv_layers.new(name=LAAG)
        me.materials.append(mat)
        nieuw = len(me.materials) - 1
        for i, m in lijst:
            p = me.polygons[i]
            hoek, u, v, *_ = info[m]
            x, y = plaats[nummer[m]]
            for l in p.loop_indices:
                q = ob.matrix_world @ me.vertices[me.loops[l].vertex_index].co - hoek
                a, b = q.dot(u) / u.length_squared, q.dot(v) / v.length_squared
                fout = max(fout, -a, a - 1, -b, b - 1)
                laag.data[l].uv = ((x + a * u.length) / zijde, (y + b * v.length) / zijde)
            p.material_index = nieuw
        me.update()
    if fout > 0.01:
        raise SystemExit(f"{naam}: een vlak steekt {fout:.0%} buiten zijn beeld")
    print(f"THREE: {naam}: {len(mats)} plekken, {len(bron)} beelden op een vel van {zijde:.2f} m, {px / zijde:.0f} px per meter", flush=True)
    return mat
