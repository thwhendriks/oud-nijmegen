"""Draaiwerk, gebogen profielen en in steen gehouwen maskers van de hal."""
from math import cos, sin, pi
import bmesh
import bpy
from mathutils import Vector, Matrix
from . import geo, render


def vloeiend(reeks, n=4):
    """Catmull-Rom door de getekende steunpunten, ook voor de dikte."""
    uit = []
    p = [reeks[0]] + reeks + [reeks[-1]]
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for j in range(n):
            t = j/n
            uit.append(b+((c-a)+((2*a-5*b+4*c-d)+(3*(b-c)+d-a)*t)*t)*t*.5)
    return uit + [reeks[-1]]


def buis(B, mat, pad, r, n=8, breedte=1):
    """Doorlopend profiel met eventueel variabele straal en afgeplatte doorsnede."""
    ps = [Vector(q) for q in pad]
    if B.detail == 1:
        n = min(n, 5)
    elif isinstance(r, list) and len(pad) <= 10:
        ps, r = vloeiend(ps), vloeiend(r)
    vorig = None
    for i, p in enumerate(ps):
        t = (ps[min(i+1, len(ps)-1)]-ps[max(i-1, 0)]).normalized()
        if i == 0:
            a = t.orthogonal().normalized()
        else:
            a = (a-t*a.dot(t)).normalized()
        b = t.cross(a)
        straal = r[i] if isinstance(r, list) else r
        rand = [p+straal*(a*cos(j*2*pi/n)*breedte+b*sin(j*2*pi/n)) for j in range(n)]
        if vorig is None:
            B.vlak(mat, rand[::-1])
        else:
            for j in range(n):
                B.vlak(mat, [vorig[j-1], vorig[j], rand[j], rand[j-1]])
        vorig = rand
    B.vlak(mat, rand)


def polijst(me):
    """Las de losse vlakken. Behoud snijkanten aan plinten en dekplaten."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.00005)
    bm.normal_update()
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = e.is_manifold and e.calc_face_angle(2) < .72
    bm.to_mesh(me)
    bm.free()
    me.update()


def leeuw(B):
    """Een hoek van het kapiteel, in schachtstralen. Snuit naar +Y, dekplaat op z=0."""
    def streng(pad, dikte):
        buis(B, "snijwerk", pad, dikte, 12)

    def bol(x, y, z, rx, ry, rz):
        # Ellipsoïde tussen twee kleine poolcirkels.
        hoeken = [i*pi/12 for i in range(-6, 7)]
        streng_z = [(x, y, z+.999*rz*sin(a)) for a in hoeken]
        begin = B.merk()
        streng(streng_z, [max(.01, rx*cos(a)) for a in hoeken])
        for _, pts in B.v[begin:]:
            for q in pts:
                q.y = y+(q.y-y)*ry/rx

    # Kop, voorhoofd, neusbrug en onderkaak. De geopende bek gaat over in de kuif.
    bol(0, 1.22, -1.32, .51, .41, .553)
    bol(0, 1.55, -1.27, .165, .20, .30)
    bol(0, 1.762, -1.443, .164, .099, .072)
    bol(0, 1.798, -1.491, .05, .06, .064)
    bol(0, 1.48, -1.92, .29, .216, .111)
    for s in (-1, 1):
        def lok(pts, dik):
            streng([(s*x, y, z) for x, y, z in pts], dik)

        bol(.14*s, 1.639, -1.585, .184, .163, .134)
        bol(.242*s, 1.559, -1.283, .085, .06, .068)
        bol(.395*s, 1.42, -1.45, .154, .143, .17)
        lok([(.04, 1.57, -1.22), (.18, 1.646, -1.16), (.32, 1.611, -1.09),
             (.46, 1.484, -1.12), (.48, 1.47, -1.2)], [.078, .083, .089, .068, .034])
        lok([(.14, 1.57, -1.31), (.25, 1.589, -1.356), (.38, 1.55, -1.304),
             (.42, 1.49, -1.26)], [.026, .035, .043, .021])
        lok([(.084, 1.842, -1.481), (.151, 1.837, -1.448),
             (.177, 1.795, -1.523)], [.029, .042, .027])
        # Oor met naar binnen gerolde rand.
        lok([(.29, 1.36, -1.07), (.40, 1.36, -.894), (.554, 1.31, -.865),
             (.616, 1.28, -.982), (.55, 1.32, -1.114), (.47, 1.36, -1.072)],
            [.12, .09, .084, .073, .064, .048])
        lok([(.046, 1.59, -1.13), (.106, 1.595, -1.002), (.084, 1.528, -.881),
             (.208, 1.38, -.821)], [.03, .065, .061, .031])
        # De hoeken van de muil krullen onder de wangen terug.
        lok([(.21, 1.66, -1.6), (.353, 1.59, -1.563), (.414, 1.52, -1.65),
             (.358, 1.493, -1.845), (.22, 1.54, -1.93)], [.08, .08, .073, .082, .079])
        lok([(.215, 1.67, -1.63), (.182, 1.66, -1.776)], [.05, .016])
        # Een tweede lijn langs het jukbeen en een bladkrul onder de kin.
        lok([(.39, 1.462, -1.333), (.518, 1.433, -1.49), (.47, 1.454, -1.72),
             (.494, 1.396, -1.948), (.561, 1.342, -1.903)], [.026, .073, .045, .06, .028])
        lok([(.064, 1.48, -1.94), (.164, 1.384, -2.104), (.132, 1.318, -2.274),
             (.046, 1.379, -2.317), (.044, 1.41, -2.224)], [.091, .105, .078, .052, .021])
        lok([(.363, 1.126, -1.96), (.236, 1.143, -2.301), (.173, 1.164, -2.518),
             (.063, 1.214, -2.587)], [.089, .063, .066, .022])
        # Manen, poten en drie tenen over de halsring.
        for j in range(3):
            y = 1.39-.127*j
            x = .4+.106*j
            lok([(x-.04, y, -1.13), (x+.12, y, -1.38), (x+.09, y, -1.601),
                 (x+.134, y, -1.757), (x+.2, y, -1.7)],
                [.117, .123, .099, .068, .032])
        lok([(.49, 1.08, -1.42), (.515, 1.099, -1.82), (.43, .982, -2.175),
             (.38, 1.036, -2.45), (.388, 1.061, -2.538)], [.17, .18, .148, .11, .143])
        for j in (-1, 0, 1):
            bol((.39+.099*j)*s, 1.157-.029*j, -2.566, .059, .093, .083)
        # Hangende acanthus aan de voet van het masker.
        for j in range(3):
            lok([(.04, 1.041, -2.68), (.081, 1.071, -2.958),
                 (.17+.105*j, 1.044, -3.69+.242*j), (.229+.091*j, 1.103, -3.52+.242*j)],
                [.074, .089, .068, .027])
    streng([(0, .955, -2.66), (0, 1.125, -2.985), (0, 1.116, -3.454),
            (0, 1.191, -3.613), (0, 1.251, -3.52)], [.116, .114, .087, .069, .037])


def voluut(B):
    """Twee spiegelende slakkenhuizen met een middennerf."""
    for s in (-1, 1):
        pad = [(s*.091, 1.03, -2.51), (s*.19, 1.145, -2.08), (s*.26, 1.356, -1.46)]
        for i in range(33):
            a = -pi+.24*i
            r = .332-.008*i
            pad.append((s*.32, 1.593+r*cos(a), -1.186-r*sin(a)))
        buis(B, "snijwerk", pad, [.15, .16, .155]+[.128-.00285*i for i in range(33)], 14)
        buis(B, "snijwerk", [(x+s*.104, y, z) for x, y, z in pad[:19]], .04)
        buis(B, "snijwerk", [(s*.116, 1.083, -2.33), (s*.145, 1.14, -2.72),
                             (s*.24, 1.178, -2.91), (s*.279, 1.22, -2.769)],
             [.08, .094, .066, .029])
    for j in range(6):
        w = .051+.006*j
        buis(B, "snijwerk", [(0, 1.251+.068*j, -2.31+j*.197+h*w)
                             for h in (-1, 0, 1)], [.017, w, .017], 12)
    buis(B, "snijwerk", [(0, 1.043, -2.55), (0, 1.29, -1.719),
                         (0, 1.52, -1.127), (0, 1.383, -.711)], [.113, .175, .194, .123], 16)


def beeldhouwwerk(binnen, p, klei):
    """Snij één origineel per soort. De afdrukken delen hun mesh, ook in de GLB."""
    for naam, vorm in (("masker", leeuw), ("voluut", voluut)):
        mal = geo.Bouwer().kies(naam)
        vorm(mal)
        ob = render.maak_objecten(mal, {naam: p.data[naam]["betrouwbaarheid"]}, klei)[naam]
        me = ob.data
        polijst(me)
        # Verenig de elkaar doorsnijdende lobben tot één vloeiende steenmassa.
        bpy.context.view_layer.objects.active = ob
        me.remesh_voxel_size = .014
        bpy.ops.object.voxel_remesh()
        for soort in ("SMOOTH", "DECIMATE"):
            mod = ob.modifiers.new(soort, soort)
            if soort == "SMOOTH":
                mod.iterations = 4
                mod.factor = .72
            else:
                mod.ratio = .211
            bpy.ops.object.modifier_apply(modifier=mod.name)
        for f in me.polygons:
            f.use_smooth = True
        afdrukken = []
        for x in p.assen:
            for y in (p.voor, p.na):
                for i in range(4):
                    hoek = i*pi/2 + (pi/4 if naam == "masker" else 0)
                    afdrukken.append((x, y, p.kapiteel, hoek, p.straal))
            if naam == "masker":
                for s in (-1, 1):
                    afdrukken.append((x-s*.154, p.hart, p.kapiteel+(p.na-p.voor)/2+.57,
                                      s*pi/2, p.straal*.82))
        for i, (x, y, z, a, r) in enumerate(afdrukken):
            k = ob if not i else ob.copy()
            if i:
                bpy.context.scene.collection.objects.link(k)
            k.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Scale(r, 4)
            binnen[k.name] = k


class Steenlaag(list):
    """Vlak met voegcoördinaten, ook na een ongeknipte kopie in een doorsnede."""


def metsel(B, pad, r, materialen, n):
    """Rol het verband rond een rechte of gebogen pijler, met hele stenen rondom."""
    if B.detail == 1:
        n = min(n, 12)
    ps = [Vector(q) for q in pad]
    a = (ps[-1]-ps[0]).cross(geo.Z).normalized()
    if not a.length:
        a = Vector((1, 0, 0))
    lengte = 0
    omtrek = max(3, round(2*pi*r/.184))/4
    for i, p in enumerate(ps):
        t = (ps[min(i+1, len(ps)-1)]-ps[max(i-1, 0)]).normalized()
        b = t.cross(a)
        rand = [p+r*(a*cos(j*2*pi/n)+b*sin(j*2*pi/n)) for j in range(n)]
        if i == 0:
            B.vlak("steen", rand[::-1])
        if i:
            eind = lengte+(p-ps[i-1]).length
            for j in range(n):
                k = (j+1)%n
                vlak = Steenlaag([vorig[j], vorig[k], rand[k], rand[j]])
                u, v = omtrek*j/n, omtrek*(j+1)/n
                vlak.uv = [(u, lengte/.536), (v, lengte/.536), (v, eind/.536), (u, eind/.536)]
                B.v.append((materialen[i-1], vlak))
            lengte = eind
        vorig = rand
    B.vlak("steen", rand)


def bekleed(me, vlakken):
    """Lokale meters per band of per raam. Koppel vóór het lassen van hoekpunten."""
    hout = ("lijst", "kap", "eiken", "eiken_bureau")
    if any(mat in hout for mat, pts in vlakken):
        slijtrand = me.attributes.new("Slijtrand", 'FLOAT_VECTOR', 'CORNER')
        for f, (mat, pts) in zip(me.polygons, vlakken):
            if mat in hout and hasattr(pts, "slijt"):
                for i, plek in zip(f.loop_indices, pts.slijt):
                    slijtrand.data[i].vector = (*plek, 0)
            elif mat in hout and len(pts) == 4:
                w, h = (pts[1]-pts[0]).length/2, (pts[3]-pts[0]).length/2
                for i, (a, b) in zip(f.loop_indices, [(-w,-h),(w,-h),(w,h),(-w,h)]):
                    slijtrand.data[i].vector = (a/w if w else 0, b/h if h else 0, 0)
    if not any(mat in ("matglas", "rib") for mat, pts in vlakken):
        return
    laag = me.uv_layers.new(name="Verband", do_init=False)
    for f, (mat, pts) in zip(me.polygons, vlakken):
        if mat == "matglas":
            us = [q.x+q.y for q in pts]
            u, z = min(us), min(q.z for q in pts)
            b = max(us)-u
            uv = [((a-u)*5/b, (q.z-z)/.9) for a, q in zip(us, pts)]
        elif mat == "rib" and hasattr(pts, "uv"):
            uv = pts.uv
        else:
            continue
        for i, paar in zip(f.loop_indices, uv):
            laag.data[i].uv = paar
