"""Achterkanten voor de three.js-kijker.

De bakker van Blender en de renders zien elk vlak van twee kanten; de browser tekent alleen de voorkant. Een vlak dat
met zijn rug naar de hal staat is daar een gat waar je de lucht door ziet. Deze stap kijkt vanuit een raster van
punten in de hal welke vlakken je van achteren ziet:
- alleen van achteren: het vlak wordt omgedraaid;
- van beide kanten (of een vlak van de buitengevel, dat van buiten zijn voorkant al nodig heeft): het krijgt een
  tweede vlak, een paar millimeter ervoor, dat bij de hal hoort en dus ook het licht van de hal krijgt.
Er komt geen vorm bij: het gaat alleen om de kant waar een bestaand vlak naartoe kijkt."""
import math
import bmesh
import bpy
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree


def ogen(p, cfg):
    k = cfg["raster_m"]
    uit = []
    for z in cfg["ooghoogten_m"]:
        nx = max(2, round((p.h - p.l - 2 * cfg["rand_m"]) / k) + 1)
        ny = max(2, round((p.achter - p.v - 2 * cfg["rand_m"]) / k) + 1)
        for i in range(nx):
            for j in range(ny):
                uit.append(Vector((p.l + cfg["rand_m"] + i * (p.h - p.l - 2 * cfg["rand_m"]) / (nx - 1),
                                   p.v + cfg["rand_m"] + j * (p.achter - p.v - 2 * cfg["rand_m"]) / (ny - 1), z)))
    return uit


def richt(buiten, binnen, p, cfg, glas):
    """Draait of verdubbelt de vlakken die je vanuit de hal van achteren ziet. cfg = [achterkant] uit de instellingen."""
    if not cfg:
        return
    wil = {"binnen": set(cfg.get("binnen", [])), "buiten": set(cfg.get("buiten", []))}
    V, F, W = [], [], []
    for zone, obs in (("buiten", buiten), ("binnen", binnen)):
        for naam, ob in obs.items():
            mats = [m.name if m else "-" for m in ob.data.materials]
            k = len(V)
            V += [ob.matrix_world @ v.co for v in ob.data.vertices]
            for q in ob.data.polygons:
                m = mats[q.material_index] if mats else "-"
                if m in glas:
                    continue
                F.append([k + i for i in q.vertices])
                W.append((zone, naam, q.index, m))
    boom = BVHTree.FromPolygons(V, F)
    kijk = ogen(p, cfg)
    ver = cfg["afstand_m"]
    # Eerst grof: vanuit elk punt stralen naar alle kanten. Wat dan met zijn rug naar het punt staat, is verdacht.
    normaal = {}

    def kant(nr):
        if nr not in normaal:
            n = Vector((0.0, 0.0, 0.0))
            q = [V[i] for i in F[nr]]
            for e, f in zip(q, q[1:] + q[:1]):
                n += e.cross(f)
            normaal[nr] = n.normalized()
        return normaal[nr]

    N = int(cfg["stralen"])
    bol = []
    for i in range(N):
        z = 1 - 2 * (i + 0.5) / N
        r = math.sqrt(1 - z * z)
        bol.append(Vector((r * math.cos(i * 2.399963), r * math.sin(i * 2.399963), z)))
    van_achter, van_voor = set(), set()
    for nr_oog, o in enumerate(kijk):
        draai = Matrix.Rotation(nr_oog * 0.7, 3, "Z")       # elk punt net andere richtingen
        for d in bol:
            d = draai @ d
            nr = boom.ray_cast(o, d, 60.0)[2]
            if nr is None or W[nr][3] not in wil[W[nr][0]]:
                continue
            s = kant(nr).dot(d)
            if s > 0.02:
                van_achter.add(nr)
            elif s < -0.02:
                van_voor.add(nr)

    def ook_van_voor(nr):
        """Fijn: is de voorkant ergens vandaan te zien? Dan mag het vlak niet gewoon omgedraaid worden."""
        q = [V[i] for i in F[nr]]
        m = sum(q, Vector((0.0, 0.0, 0.0))) / len(q)
        n = kant(nr)
        for t in [m] + [m.lerp(v, 0.85) for v in q[:6]]:
            for o in kijk:
                d = t - o
                lengte = d.length
                if n.dot(d) < -0.02 * lengte and boom.ray_cast(o, d / lengte, lengte + 0.01)[2] == nr:
                    return True
        return False

    beurt = {}
    for nr in sorted(van_achter):
        zone, naam, idx, m = W[nr]
        beurt.setdefault((zone, naam), []).append((idx, zone == "buiten" or nr in van_voor or ook_van_voor(nr)))
    telling = {}
    for (zone, naam), lijst in beurt.items():
        ob = (buiten if zone == "buiten" else binnen)[naam]
        if ob.data.users > 1:
            ob.data = ob.data.copy()
        mats = [m.name if m else "-" for m in ob.data.materials]
        mw = ob.matrix_world
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        bm.transform(mw)
        bm.normal_update()
        bm.faces.ensure_lookup_table()
        om, dubbel = [], []
        for idx, beide in lijst:
            (dubbel if beide else om).append(bm.faces[idx])
        if dubbel:
            b2 = bm.copy()
            b2.faces.ensure_lookup_table()
            b2.faces.index_update()
            houd = {f.index for f in dubbel}
            bmesh.ops.delete(b2, geom=[f for f in b2.faces if f.index not in houd], context="FACES")
            # los van elkaar, zodat elk vlak recht naar achteren schuift
            bmesh.ops.split_edges(b2, edges=b2.edges[:])
            for f in b2.faces:
                schuif = f.normal * -ver
                for v in f.verts:
                    v.co += schuif
            bmesh.ops.reverse_faces(b2, faces=b2.faces[:])
            me = bpy.data.meshes.new(f"achterkant_{zone}_{naam}")
            b2.to_mesh(me)
            b2.free()
            for m in ob.data.materials:
                me.materials.append(m)
            o2 = bpy.data.objects.new(me.name, me)
            o2["betrouwbaarheid"] = ob.get("betrouwbaarheid", "omgeving")
            bpy.context.scene.collection.objects.link(o2)
            binnen[me.name] = o2
        for f in dubbel:
            t = telling.setdefault((zone, mats[f.material_index]), [0, 0])
            t[1] += 1
        for f in om:
            t = telling.setdefault((zone, mats[f.material_index]), [0, 0])
            t[0] += 1
        if om:
            bmesh.ops.reverse_faces(bm, faces=om)
            bm.transform(mw.inverted())
            bm.to_mesh(ob.data)
            ob.data.update()
        bm.free()
    bpy.context.view_layer.update()
    for (zone, m), (a, b) in sorted(telling.items()):
        print(f"THREE: achterkanten {zone} {m}: {a} omgedraaid, {b} verdubbeld", flush=True)
