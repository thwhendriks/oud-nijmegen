"""Echte leien: elke lei een dun plaatje in de renderscène, op alle leien daken en de torenspitsen.

De dakvlakken zelf houden hun procedurele leien (materialen.leispits): die gaan gebakken naar het webmodel en
blijven zichtbaar in de voegen. Daarboven komen hier de leien als geometrie, alleen voor de renders: ze worden
niet in de GLB gezet en niet mee gebakken (bouw.py verbergt ze daar).

Zo blijft het licht en toch onregelmatig, zoals bij verstrooiing (scattering) in film- en gamepijplijnen:
- een kleine bibliotheek van leivormen (rafelige onderrand, soms een afgebroken hoek), elk één keer in het geheugen;
- per lei alleen een instantie (Geometry Nodes, Instance on Points) met een eigen breedte, dikte, kanteling en
  draaiing; Cycles rekent instanties met een tweelaags BVH, dus honderdduizend leien kosten weinig;
- per lei drie willekeurige getallen en het midden als attribuut op de instantie: daaruit haalt de shader
  (materialen.lei3d) toon, glans, vervangen leien en herstellappen;
- alleen leien die op een graat, nok of rand worden afgesneden, worden echte, eigen geometrie.

Leggen: dubbele dekking. Een lei is 2,7 rijen lang; de onderrand ligt 1,5 cm boven het dakvlak en de kop op
het dakvlak, zodat elke rij op de rij eronder rust en een eigen schaduw werpt. Rijen langs de helling, met
leien van gemengde breedte (0,6-1,4 maal de leibreedte) en verspringende voegen. Op graten en nokken
graatleien. Maten: zie materialen.leispits (C).
"""
import math
import random

import bpy
from mathutils import Matrix, Vector

BREED = 0.20          # leibreedte (m)
RIJ = 0.11            # rijhoogte langs de helling (m)
DEKKING = 2.7         # lengte van een lei in rijen
L_REF = DEKKING * RIJ
DIK = (0.003, 0.0045)
OPTIL = (0.0145, 0.0155)  # onderkant van de onderrand boven het dakvlak (kanteling ca. 3 graden); zie _stapel
GRAAT_B = 0.05        # breedte van een graatlei aan elke kant
GRAAT_TIL = (0.021, 0.023, 0.008)   # graatleien: onderrand en kop boven het dakvlak, net op de leien
DRAAI = 0.006         # willekeurige draaiing van een lei in het vlak (rad)
VARIANTEN = 16

# bronmateriaal van een dakvlak -> materiaal van de leien en de maat
SOORT = {
    "lei": dict(mat="lei3d"),
    "luifeldak": dict(mat="lei3d_luifel", breed=0.24),
    "lei_spits": dict(mat="lei3d_spits"),
}
KLEIN = (2.0, 0.13, 0.07)   # vlakken onder 2 m2 (dakkapellen, spitsjes): kleinere leien, 0,13 bij 0,07 m


def _stapel():
    """Een rij rust op de rij eronder: de onderrand moet boven die lei blijven, ook bij de dikste lei en de
    grootste verschillen in optilling: l_min >= l_max (1 - 1/DEKKING) + dik_max."""
    return OPTIL[1] * (1 - 1 / DEKKING) + DIK[1] <= OPTIL[0] + 1e-9


# ---------------------------------------------------------------------------------------------------------
# leivormen

def _omtrek(rnd, w=BREED, L=L_REF, hoek=None):
    """Omtrek van een lei in eigen maat: x over de breedte (-w/2..w/2), y langs de lei (0 = onderrand).
    hoek: "l" of "r" voor een afgebroken hoek; None = bij ongeveer een op de acht leien, willekeurig."""
    j = lambda: (rnd.random() - 0.5) * 0.004        # rafel van de onderrand
    el, er, yl, yr = 0.18 * w, 0.18 * w, j(), j()
    if hoek is None:
        kans = rnd.random()
        hoek = "l" if kans < 0.06 else "r" if kans < 0.12 else ""
    if hoek == "l":                                  # afgebroken hoek links
        c = rnd.uniform(0.012, 0.035)
        el, yl = c * rnd.uniform(0.8, 1.5), c
    elif hoek == "r":                                # rechts
        c = rnd.uniform(0.012, 0.035)
        er, yr = c * rnd.uniform(0.8, 1.5), c
    return [(-w / 2, yl), (-w / 2 + el, j()), (-0.17 * w, j()), (0.12 * w, j()), (w / 2 - er, j()), (w / 2, yr),
            (w / 2, L), (-w / 2, L)]


def _mesh(naam, ringen, mat, uvs=None, attrs=None):
    """Mesh uit plaatjes: elk plaatje een omtrek boven (lijst punten) en dezelfde omtrek onder; bovenvlak en
    zijkanten. uvs: per plaatje per punt (u, v). attrs: naam -> per plaatje een vector."""
    co, lus, start, uv = [], [], [], []
    plaat = []
    for pi, (boven, onder) in enumerate(ringen):
        n = len(boven)
        b0 = len(co) // 3
        for p in boven:
            co.extend(p)
        for p in onder:
            co.extend(p)
        uvp = uvs[pi] if uvs else [(0.0, 0.0)] * n
        start.append(len(lus))
        lus.extend(b0 + i for i in range(n))
        uv.extend(uvp)
        plaat.append(pi)
        for i in range(n):
            k = (i + 1) % n
            start.append(len(lus))
            lus.extend((b0 + k, b0 + i, b0 + n + i, b0 + n + k))
            uv.extend((uvp[k], uvp[i], uvp[i], uvp[k]))
            plaat.append(pi)
    me = bpy.data.meshes.new(naam)
    me.vertices.add(len(co) // 3)
    me.vertices.foreach_set("co", co)
    me.loops.add(len(lus))
    me.loops.foreach_set("vertex_index", lus)
    me.polygons.add(len(start))
    me.polygons.foreach_set("loop_start", start)
    me.update(calc_edges=True)
    # vlak arceren: een lei is vlak; glad gearceerd middelt Blender de normaal met de dunne zijkanten en
    # wordt elke lei een kussen
    me.polygons.foreach_set("use_smooth", [False] * len(me.polygons))
    laag = me.uv_layers.new(name="Lei")
    laag.data.foreach_set("uv", [c for t in uv for c in t])
    for nm, waarden in (attrs or {}).items():
        a = me.attributes.new(nm, "FLOAT_VECTOR", "FACE")
        a.data.foreach_set("vector", [c for pi in plaat for c in waarden[pi]])
    me.materials.append(bpy.data.materials[mat])
    return me


def _bibliotheek(mat):
    """Collectie met de leivormen voor dit materiaal, niet in de scène: alleen als bron voor de instanties."""
    naam = "leivormen_" + mat
    if naam in bpy.data.collections:
        return bpy.data.collections[naam]
    col = bpy.data.collections.new(naam)
    rnd = random.Random(1894)
    for v in range(VARIANTEN):
        om = _omtrek(rnd, hoek="l" if v == 0 else "r" if v == 1 else "")   # twee van de zestien afgebroken
        boven = [(x, y, 1.0) for x, y in om]       # dikte 1: de instantie schaalt hem naar 4-6,5 mm
        onder = [(x, y, 0.0) for x, y in om]
        uv = [(x + BREED / 2, y) for x, y in om]
        me = _mesh(f"leivorm_{mat}_{v:02d}", [(boven, onder)], mat, [uv])
        ob = bpy.data.objects.new(f"leivorm_{mat}_{v:02d}", me)
        col.objects.link(ob)
    return col


def _knooppunten(mat):
    """Geometry Nodes: zet op elk punt een leivorm, met de draaiing, schaal en vorm uit de attributen."""
    naam = "leien_" + mat
    if naam in bpy.data.node_groups:
        return bpy.data.node_groups[naam]
    ng = bpy.data.node_groups.new(naam, "GeometryNodeTree")
    ng.interface.new_socket("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
    ng.interface.new_socket("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
    N = ng.nodes
    gin, guit = N.new("NodeGroupInput"), N.new("NodeGroupOutput")
    col = N.new("GeometryNodeCollectionInfo")
    col.transform_space = "ORIGINAL"
    col.inputs["Separate Children"].default_value = True
    col.inputs["Reset Children"].default_value = True
    col.inputs["Collection"].default_value = _bibliotheek(mat)

    def attr(nm, soort):
        a = N.new("GeometryNodeInputNamedAttribute")
        a.data_type = soort
        a.inputs["Name"].default_value = nm
        return a.outputs["Attribute"]
    rot = N.new("FunctionNodeEulerToRotation")
    ng.links.new(attr("rot", "FLOAT_VECTOR"), rot.inputs[0])
    inst = N.new("GeometryNodeInstanceOnPoints")
    inst.inputs["Pick Instance"].default_value = True
    ng.links.new(gin.outputs["Geometry"], inst.inputs["Points"])
    ng.links.new(col.outputs["Instances"], inst.inputs["Instance"])
    ng.links.new(attr("vorm", "INT"), inst.inputs["Instance Index"])
    ng.links.new(rot.outputs[0], inst.inputs["Rotation"])
    ng.links.new(attr("schaal", "FLOAT_VECTOR"), inst.inputs["Scale"])
    ng.links.new(inst.outputs["Instances"], guit.inputs["Geometry"])
    return ng


# ---------------------------------------------------------------------------------------------------------
# verzamelen

class Leien:
    """Verzamelt de leien van één bouwdeel per materiaal: instanties en afgesneden leien."""

    def __init__(self, deel, rnd):
        self.deel, self.rnd = deel, rnd
        self.inst = {}      # mat -> lijsten
        self.vrij = {}      # mat -> (ringen, uvs, r, m)

    def lei(self, mat, frame, pos, w, L, dik, vorm=None):
        """Een hele lei als instantie. frame: Matrix 3x3 (x over de lei, y langs de lei, z naar buiten)."""
        d = self.inst.setdefault(mat, dict(pos=[], rot=[], schaal=[], vorm=[], r=[], m=[]))
        d["pos"].append(pos)
        d["rot"].append(tuple(frame.to_euler()))
        d["schaal"].append((w / BREED, L / L_REF, dik))
        d["vorm"].append(self.rnd.randrange(VARIANTEN) if vorm is None else vorm)
        d["r"].append((self.rnd.random(), self.rnd.random(), self.rnd.random()))
        d["m"].append(tuple(pos))

    def plaat(self, mat, boven, onder, uv):
        # bovenvlak met de normaal naar buiten (van onder naar boven), ook als de omtrek gespiegeld is
        nb = Vector((0, 0, 0))
        for a, b in zip(boven, boven[1:] + boven[:1]):
            nb += Vector(a).cross(Vector(b))
        if nb.dot(Vector(boven[0]) - Vector(onder[0])) < 0:
            boven, onder, uv = boven[::-1], onder[::-1], uv[::-1]
        d = self.vrij.setdefault(mat, ([], [], [], []))
        d[0].append((boven, onder))
        d[1].append(uv)
        d[2].append((self.rnd.random(), self.rnd.random(), self.rnd.random()))
        mid = Vector((0, 0, 0))
        for p in boven:
            mid += Vector(p)
        d[3].append(tuple(mid / len(boven)))

    def objecten(self, scene_col):
        obs = []
        for mat, d in self.inst.items():
            me = bpy.data.meshes.new(f"leien_{self.deel}_{mat}")
            me.vertices.add(len(d["pos"]))
            me.vertices.foreach_set("co", [c for p in d["pos"] for c in p])
            me.update()
            for nm, soort, veld in (("rot", "FLOAT_VECTOR", "vector"), ("schaal", "FLOAT_VECTOR", "vector"),
                                    ("lei_r", "FLOAT_VECTOR", "vector"), ("lei_m", "FLOAT_VECTOR", "vector"),
                                    ("vorm", "INT", "value")):
                waarden = d[{"lei_r": "r", "lei_m": "m"}.get(nm, nm)]
                a = me.attributes.new(nm, soort, "POINT")
                a.data.foreach_set(veld, [c for w in waarden for c in w] if soort != "INT" else waarden)
            ob = bpy.data.objects.new(me.name, me)
            mod = ob.modifiers.new("leien", "NODES")
            mod.node_group = _knooppunten(mat)
            scene_col.objects.link(ob)
            obs.append(ob)
        for mat, (ringen, uvs, r, m) in self.vrij.items():
            me = _mesh(f"leien_{self.deel}_{mat}_rand", ringen, mat, uvs, {"lei_r": r, "lei_m": m})
            ob = bpy.data.objects.new(me.name, me)
            scene_col.objects.link(ob)
            obs.append(ob)
        return obs

    def aantal(self):
        return sum(len(d["pos"]) for d in self.inst.values()), sum(len(d[0]) for d in self.vrij.values())


# ---------------------------------------------------------------------------------------------------------
# meetkunde in het vlak

def _opp(poly):
    return 0.5 * sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(poly, poly[1:] + poly[:1]))


def _knip(onderwerp, rand):
    """Sutherland-Hodgman: onderwerp (willekeurige veelhoek) geknipt met een bolle veelhoek tegen de klok in."""
    uit = onderwerp
    for a, b in zip(rand, rand[1:] + rand[:1]):
        if not uit:
            return []
        inn, uit = uit, []
        ex, ey = b[0] - a[0], b[1] - a[1]
        binnen = lambda p: ex * (p[1] - a[1]) - ey * (p[0] - a[0]) >= -1e-9
        for p, q in zip(inn, inn[1:] + inn[:1]):
            pin, qin = binnen(p), binnen(q)
            if pin:
                uit.append(p)
            if pin != qin:
                dx, dy = q[0] - p[0], q[1] - p[1]
                noem = ex * dy - ey * dx
                t = (ey * (p[0] - a[0]) - ex * (p[1] - a[1])) / noem if abs(noem) > 1e-12 else 0.0
                uit.append((p[0] + t * dx, p[1] + t * dy))
    return uit


def _binnen(p, rand):
    return all((b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9
               for a, b in zip(rand, rand[1:] + rand[:1]))


def _bereik(poly, y):
    """x-bereik van een bolle veelhoek op hoogte y, of None."""
    xs = []
    for a, b in zip(poly, poly[1:] + poly[:1]):
        if (a[1] - y) * (b[1] - y) <= 0 and a[1] != b[1]:
            xs.append(a[0] + (y - a[1]) / (b[1] - a[1]) * (b[0] - a[0]))
    return (min(xs), max(xs)) if xs else None


def _rij(rnd, x0, x1, breed):
    """Leien van gemengde breedte over [x0, x1], te beginnen buiten de rand: (midden, breedte)."""
    x = x0 - rnd.random() * breed
    while x < x1:
        w = breed * rnd.uniform(0.6, 1.4)
        yield x + w / 2, w
        x += w + rnd.uniform(0.001, 0.0025)


class Vlak:
    """Een plat dakvlak met een eigen stelsel: x horizontaal langs het vlak, y omhoog langs de helling."""

    def __init__(self, pts):
        n = Vector((0, 0, 0))
        for a, b in zip(pts, pts[1:] + pts[:1]):       # Newell
            n.x += (a.y - b.y) * (a.z + b.z)
            n.y += (a.z - b.z) * (a.x + b.x)
            n.z += (a.x - b.x) * (a.y + b.y)
        self.ok = n.length > 1e-9
        if not self.ok:
            return
        n.normalize()
        if n.z < 0:
            n = -n
        self.n = n
        self.ok = 0.1 < n.z < 0.97
        if not self.ok:
            return
        self.h = Vector((-n.y, n.x, 0)).normalized()
        self.s = n.cross(self.h)
        self.O = pts[0].copy()
        poly = [((p - self.O).dot(self.h), (p - self.O).dot(self.s)) for p in pts]
        if _opp(poly) < 0:
            poly.reverse()
        self.poly = poly
        self.ok = _opp(poly) > 0.01
        self.klein = _opp(poly) < KLEIN[0]

    def p(self, x, y, z=0.0):
        return self.O + self.h * x + self.s * y + self.n * z

    def frame(self, hoek=0.0, kantel=0.0):
        """x over de lei, y langs de lei, z naar buiten; hoek = draaiing in het vlak, kantel = om de x-as."""
        ca, sa = math.cos(hoek), math.sin(hoek)
        X = self.h * ca + self.s * sa
        Y = -self.h * sa + self.s * ca
        ck, sk = math.cos(kantel), math.sin(kantel)
        Y, Z = Y * ck - self.n * sk, self.n * ck + Y * sk
        return Matrix((X, Y, Z)).transposed()


def _plaat_in_vlak(V, om2, yb, L, til, dik, x_links, w):
    """Een afgesneden lei als eigen geometrie: omtrek in vlakmaat, kantelend van til (onderrand) naar 0 (kop)."""
    boven, onder, uv = [], [], []
    for x, y in om2:
        f = min(1.0, max(0.0, (y - yb) / L))
        z = til * (1 - f)
        boven.append(tuple(V.p(x, y, z + dik)))
        onder.append(tuple(V.p(x, y, z)))
        uv.append((x - x_links, y - yb))
    return boven, onder, uv


def _vlak_leien(Ls, V, mat, rij, breed):
    rnd = Ls.rnd
    L = DEKKING * rij
    ys = [q[1] for q in V.poly]
    y0, y1 = min(ys), max(ys)
    k = 0
    while True:
        yb = y0 + k * rij
        if yb > y1 - 0.3 * rij:
            break
        k += 1
        b0, b1 = _bereik(V.poly, yb + 0.02 * rij), _bereik(V.poly, min(y1, yb + 0.98 * rij))
        bs = [b for b in (b0, b1) if b]
        if not bs:
            continue
        x0, x1 = min(b[0] for b in bs), max(b[1] for b in bs)
        for xc, w in _rij(rnd, x0, x1, breed):
            hoek = rnd.uniform(-DRAAI, DRAAI)
            til = rnd.uniform(*OPTIL)
            dik = rnd.uniform(*DIK)
            ybj = yb + rnd.uniform(-0.002, 0.002)
            ca, sa = math.cos(hoek), math.sin(hoek)
            hoeken = [(xc + x * ca - y * sa, ybj + x * sa + y * ca) for x, y in
                      ((-w / 2, 0), (w / 2, 0), (w / 2, L), (-w / 2, L))]
            if all(_binnen(q, V.poly) for q in hoeken):
                fr = V.frame(hoek, math.asin(til / L))
                Ls.lei(mat, fr, V.p(xc, ybj, til), w, L, dik)
                continue
            om = _omtrek(rnd, w, L)
            om2 = [(xc + x * ca - y * sa, ybj + x * sa + y * ca) for x, y in om]
            kn = _knip(om2, V.poly)
            if len(kn) < 3 or _opp(kn) < 0.1 * w * rij:
                continue
            Ls.plaat(mat, *_plaat_in_vlak(V, kn, ybj, L, til, dik, xc - w / 2, w))


def _graat_in_vlak(Ls, V, mat, A, B, rij, binnenwaarts):
    """Graatleien langs de rand A-B van het vlak (A het lage eind), op de leien: een rij smalle leien die
    elkaar langs de graat overlappen, elk iets over de graat heen."""
    rnd = Ls.rnd
    ux, uy = B[0] - A[0], B[1] - A[1]
    lengte = math.hypot(ux, uy)
    if lengte < 0.1:
        return
    ux, uy = ux / lengte, uy / lengte
    mx, my = binnenwaarts
    L = DEKKING * rij
    t = 0.0
    while t < lengte - 0.3 * rij:
        Lt = min(L, lengte - t)
        til, dik = rnd.uniform(*GRAAT_TIL[:2]), rnd.uniform(*DIK)
        om = [(-0.012, 0.0), (GRAAT_B, rnd.uniform(-0.003, 0.003)), (GRAAT_B, Lt), (-0.012, Lt)]
        om2 = [(A[0] + ux * (t + y) + mx * x, A[1] + uy * (t + y) + my * x) for x, y in om]
        boven, onder, uv = [], [], []
        for (x, y), (px, py) in zip(om, om2):
            z = GRAAT_TIL[2] + (til - GRAAT_TIL[2]) * (1 - y / L)
            boven.append(tuple(V.p(px, py, z + dik)))
            onder.append(tuple(V.p(px, py, z)))
            uv.append((x, y))
        Ls.plaat(mat, boven, onder, uv)
        t += rij


def _graten_vlakken(Ls, vlakken, rij_van):
    """Zoek de bolle randen tussen twee leien vlakken (graten en nokken) en leg er graatleien op."""
    randen = {}
    sleutel = lambda p: (round(p.x, 3), round(p.y, 3), round(p.z, 3))
    for vi, (V, mat, pts) in enumerate(vlakken):
        for i in range(len(pts)):
            a, b = pts[i], pts[(i + 1) % len(pts)]
            randen.setdefault(tuple(sorted((sleutel(a), sleutel(b)))), []).append((vi, a, b))
    for lijst in randen.values():
        if len(lijst) != 2:
            continue
        (v1, a1, b1), (v2, _, _) = lijst
        V1, V2 = vlakken[v1][0], vlakken[v2][0]
        c2 = sum((Vector(p) for p in vlakken[v2][2]), Vector()) / len(vlakken[v2][2])
        if (c2 - a1).dot(V1.n) > -0.01:
            continue                       # kil of plat: geen graat
        for vi in (v1, v2):
            V, mat, pts = vlakken[vi]
            A = ((a1 - V.O).dot(V.h), (a1 - V.O).dot(V.s))
            B = ((b1 - V.O).dot(V.h), (b1 - V.O).dot(V.s))
            if A[1] > B[1] or (A[1] == B[1] and A[0] > B[0]):
                A, B = B, A
            cx = sum(q[0] for q in V.poly) / len(V.poly)
            cy = sum(q[1] for q in V.poly) / len(V.poly)
            ex, ey = B[0] - A[0], B[1] - A[1]
            m = (-ey, ex) if (-ey * (cx - A[0]) + ex * (cy - A[1])) > 0 else (ey, -ex)
            lm = math.hypot(*m)
            _graat_in_vlak(Ls, V, SOORT[mat]["mat"], A, B, rij_van(V, mat), (m[0] / lm, m[1] / lm))


# ---------------------------------------------------------------------------------------------------------
# spitsen

def _profiel_tabel(sp):
    """Booglengte langs het profiel: lijsten h, s en de afgeleide r'(h)."""
    r, he = sp["r"], sp["h_eind"]
    n = max(50, int(he / 0.01))
    hs = [he * i / n for i in range(n + 1)]
    ss = [0.0]
    for a, b in zip(hs, hs[1:]):
        ss.append(ss[-1] + math.hypot(b - a, r(b) - r(a)))
    return hs, ss


def _h_van_s(hs, ss, s):
    if s <= 0:
        return 0.0
    if s >= ss[-1]:
        return hs[-1]
    lo, hi = 0, len(ss) - 1
    while hi - lo > 1:
        mid = (lo + hi) // 2
        if ss[mid] <= s:
            lo = mid
        else:
            hi = mid
    t = (s - ss[lo]) / (ss[hi] - ss[lo])
    return hs[lo] + t * (hs[hi] - hs[lo])


def _afgeleide(r, h):
    a, b = max(0.0, h - 0.01), h + 0.01
    return (r(b) - r(a)) / (b - a)


def _spits_leien(Ls, sp, mat):
    rnd = Ls.rnd
    r, cx, cy, z0 = sp["r"], sp["cx"], sp["cy"], sp["z0"]
    hs, ss = _profiel_tabel(sp)
    smax = ss[-1]
    L = L_REF
    boven_facet = 0.006            # de ringen van het dakvlak liggen tot een paar mm buiten het profiel
    k = 0
    while k * RIJ < smax - 0.5 * RIJ:
        sb = k * RIJ
        k += 1
        hb = _h_van_s(hs, ss, sb)
        rb, d = r(hb), _afgeleide(r, hb)
        q = math.hypot(1, d)
        if not sp["achtkant"]:
            # rond: per rij een heel aantal leien rondom, van gemengde breedte
            rm = r(_h_van_s(hs, ss, sb + 0.5 * RIJ))
            N = max(8, round(2 * math.pi * rm / min(BREED, max(0.08, 0.16 * rm))))
            ws = [rnd.uniform(0.6, 1.4) for _ in range(N)]
            som = sum(ws)
            fi = rnd.random() * 2 * math.pi
            for wi in ws:
                dfi = 2 * math.pi * wi / som
                th = fi + dfi / 2
                fi += dfi
                c, s_ = math.cos(th), math.sin(th)
                X = Vector((-s_, c, 0))
                Y = Vector((d * c, d * s_, 1)) / q
                n = Vector((c, s_, -d)) / q
                til, dik = rnd.uniform(*OPTIL), rnd.uniform(*DIK)
                kant = math.asin(til / L)
                hoek = rnd.uniform(-DRAAI, DRAAI)
                Xh, Yh = X * math.cos(hoek) + Y * math.sin(hoek), -X * math.sin(hoek) + Y * math.cos(hoek)
                Yk, Zk = Yh * math.cos(kant) - n * math.sin(kant), n * math.cos(kant) + Yh * math.sin(kant)
                fr = Matrix((Xh, Yk, Zk)).transposed()
                w = max(0.03, 2 * rb * math.sin(dfi / 2) - 0.002)
                pos = Vector((cx + rb * c, cy + rb * s_, z0 + hb)) + n * (til + boven_facet)
                Ls.lei(mat, fr, pos, w, L, dik)
            continue
        # achtkant: per zijde leien over de breedte, afgesneden langs de graten
        t8 = math.tan(math.pi / 8)
        for j in range(8):
            ph = j * math.pi / 4
            e, t = Vector((math.cos(ph), math.sin(ph), 0)), Vector((-math.sin(ph), math.cos(ph), 0))
            Y = (e * d + Vector((0, 0, 1))) / q
            n = (e - Vector((0, 0, d))) / q
            st = min(smax, sb + L)
            hw_b, hw_t = rb * t8, r(_h_van_s(hs, ss, st)) * t8
            rand = [(-hw_b, sb), (hw_b, sb), (hw_t, st), (-hw_t, st)]
            for xc, w in _rij(rnd, -hw_b, hw_b, BREED):
                til, dik = rnd.uniform(*OPTIL), rnd.uniform(*DIK)
                if xc - w / 2 > -hw_t and xc + w / 2 < hw_t and sb + L <= smax:
                    kant = math.asin(til / L)
                    Yk, Zk = Y * math.cos(kant) - n * math.sin(kant), n * math.cos(kant) + Y * math.sin(kant)
                    fr = Matrix((t, Yk, Zk)).transposed()
                    pos = Vector((cx, cy, z0 + hb)) + e * rb + t * xc + n * (til + boven_facet)
                    Ls.lei(mat, fr, pos, w, L, dik)
                    continue
                om = [(xc + x, sb + y) for x, y in _omtrek(rnd, w, L)]
                kn = _knip(om, rand)
                if len(kn) < 3 or _opp(kn) < 0.1 * w * RIJ:
                    continue
                Ls.plaat(mat, *_plaat_op_zijde(sp, hs, ss, e, t, kn, sb, L, til + boven_facet, dik, xc - w / 2))
            # graatleien op de rechtergraat van deze zijde en de linker van de volgende
            for zijde, teken in ((j, 1), ((j + 1) % 8, -1)):
                ph2 = zijde * math.pi / 4
                e2 = Vector((math.cos(ph2), math.sin(ph2), 0))
                t2 = Vector((-math.sin(ph2), math.cos(ph2), 0))
                Lt = min(L, smax - sb)
                if Lt < 0.3 * RIJ:
                    continue
                st2 = sb + Lt
                hb2, ht2 = rb * t8, r(_h_van_s(hs, ss, st2)) * t8
                om = [(teken * (hb2 + 0.012), sb), (teken * (hb2 - GRAAT_B), sb),
                      (teken * (ht2 - GRAAT_B), st2), (teken * (ht2 + 0.012), st2)]
                til = rnd.uniform(*GRAAT_TIL[:2])
                Ls.plaat(mat, *_plaat_op_zijde(sp, hs, ss, e2, t2, om, sb, L, til + boven_facet, rnd.uniform(*DIK),
                                               None, laag=GRAAT_TIL[2] + boven_facet))


def _plaat_op_zijde(sp, hs, ss, e, t, om, sb, L, til, dik, x_links, laag=0.0):
    """Afgesneden lei op een zijde van de achtkante spits, punt voor punt op het profiel gelegd."""
    r, cx, cy, z0 = sp["r"], sp["cx"], sp["cy"], sp["z0"]
    boven, onder, uv = [], [], []
    for x, s in om:
        h = _h_van_s(hs, ss, s)
        d = _afgeleide(r, h)
        q = math.hypot(1, d)
        n = (e - Vector((0, 0, d))) / q
        f = min(1.0, max(0.0, (s - sb) / L))
        z = laag + (til - laag) * (1 - f)
        p = Vector((cx, cy, z0 + h)) + e * r(h) + t * x
        boven.append(tuple(p + n * (z + dik)))
        onder.append(tuple(p + n * z))
        uv.append(((x - x_links) if x_links is not None else abs(x), s - sb))
    return boven, onder, uv


# ---------------------------------------------------------------------------------------------------------

def maak(B, luifel=None):
    """Leien op alle vlakken met een leimateriaal en op de spitsen die torens/spits.py aanmeldde.
    Geeft de nieuwe objecten terug."""
    import time
    t0 = time.time()
    assert _stapel(), "leien steken door de rij erboven: zie OPTIL en DIK"
    col = bpy.data.collections.new("leien")
    bpy.context.scene.collection.children.link(col)
    stap_luifel = ((luifel["hoogte_muur_m"] - luifel["hoogte_rand_m"]) / luifel["leirijen"]) if luifel else None

    def rij_van(V, mat):
        if mat == "luifeldak" and stap_luifel:
            return stap_luifel / math.sqrt(max(1e-6, 1 - V.n.z ** 2))
        return KLEIN[2] if V.klein else RIJ

    obs, n_inst, n_vrij = [], 0, 0
    spitsen = getattr(B, "leispitsen", [])
    for di, (deel, vlakken) in enumerate(B.delen.items()):
        Ls = Leien(deel, random.Random(7919 * (di + 1)))
        vl = []
        for mat, pts in vlakken:
            if mat not in SOORT:
                continue
            V = Vlak(pts)
            if V.ok:
                vl.append((V, mat, pts))
        for V, mat, pts in vl:
            breed = KLEIN[1] if V.klein else SOORT[mat].get("breed", BREED)
            _vlak_leien(Ls, V, SOORT[mat]["mat"], rij_van(V, mat), breed)
        _graten_vlakken(Ls, vl, rij_van)
        for sp in spitsen:
            if sp["deel"] == deel:
                _spits_leien(Ls, sp, "lei3d_spits")
        a, b = Ls.aantal()
        if a or b:
            n_inst, n_vrij = n_inst + a, n_vrij + b
            obs += Ls.objecten(col)
    print(f"LEIEN: {n_inst} instanties, {n_vrij} afgesneden of graatleien, {time.time() - t0:.1f} s", flush=True)
    return obs


def verberg(obs, ja=True):
    for o in obs:
        o.hide_render = ja
        o.hide_viewport = ja
