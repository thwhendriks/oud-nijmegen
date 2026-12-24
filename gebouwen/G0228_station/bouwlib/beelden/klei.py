"""Boetseren uit tekst: bollen, strengen en platen in een afstandsveld, omgezet in één glad, gesloten net.

Elk onderdeel vloeit over een afstand `k` over in wat er al staat, zoals klei. Daarna maakt OpenVDB (zit in
Blender) er een net van en brengt Blender het terug tot het gevraagde aantal driehoeken. Er komt geen
bestand aan te pas: het beeld ontstaat bij elke bouw opnieuw uit de maten in de tekst.
"""
import math
import bpy
import numpy as np


def vloeiend(pts, n=4):
    """Catmull-Rom door de punten: een vloeiende lijn met n stukjes per vak. Werkt ook met een straal erbij."""
    P = [np.asarray(p, float) for p in pts]
    if len(P) < 3:
        return P
    P = [2 * P[0] - P[1]] + P + [2 * P[-1] - P[-2]]
    uit = []
    for i in range(1, len(P) - 2):
        a, b, c, d = P[i - 1:i + 3]
        for j in range(n):
            t = j / n
            uit.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return uit + [P[-2]]


class Klei:
    """Een blok van lo tot hi met rasterstap `stap`. Alle maten in meters, in het eigen stelsel van het beeld."""

    def __init__(self, lo, hi, stap):
        self.lo, self.stap = np.asarray(lo, float), stap
        n = np.ceil((np.asarray(hi, float) - self.lo) / stap).astype(int) + 1
        self.as_ = [self.lo[i] + np.arange(n[i]) * stap for i in range(3)]
        self.f = np.full(n, 0.25)

    def _vak(self, lo, hi, marge):
        """De deelraster rond lo-hi, met de coördinaten erbij."""
        s = []
        for i in range(3):
            a = max(0, int((lo[i] - marge - self.lo[i]) / self.stap))
            b = min(len(self.as_[i]), int((hi[i] + marge - self.lo[i]) / self.stap) + 2)
            s.append(slice(a, max(a, b)))
        x, y, z = (self.as_[i][s[i]] for i in range(3))
        return tuple(s), x[:, None, None], y[None, :, None], z[None, None, :]

    def _meng(self, s, d, k, weg):
        f = self.f[s]
        if weg:
            f, d = -f, d
        h = np.clip(0.5 + 0.5 * (f - d) / k, 0, 1)
        r = f + (d - f) * h - k * h * (1 - h)
        self.f[s] = -r if weg else r

    def bol(self, c, r, k=0.03, weg=False):
        """Ellipsoïde met halve assen r. Met weg=True een holte."""
        r = np.asarray(r if hasattr(r, "__len__") else (r, r, r), float)
        c = np.asarray(c, float)
        s, x, y, z = self._vak(c - r, c + r, 2 * k + 0.02)
        X, Y, Z = (x - c[0]) / r[0], (y - c[1]) / r[1], (z - c[2]) / r[2]
        k0 = np.sqrt(X * X + Y * Y + Z * Z)
        k1 = np.sqrt((X / r[0]) ** 2 + (Y / r[1]) ** 2 + (Z / r[2]) ** 2)
        self._meng(s, k0 * (k0 - 1) / np.maximum(k1, 1e-6), k, weg)

    def streng(self, pts, dik, k=0.012, weg=False, n=4):
        """Een ronde streng door de punten, met per punt een dikte (straal)."""
        dik = dik if hasattr(dik, "__len__") else [dik] * len(pts)
        q = vloeiend([(*p, r) for p, r in zip(pts, dik)], n)
        P = np.array([p[:3] for p in q])
        R = np.maximum([p[3] for p in q], 0.002)
        s, x, y, z = self._vak((P - R[:, None]).min(0), (P + R[:, None]).max(0), 2 * k + 0.02)
        d = None
        for a, b, ra, rb in zip(P[:-1], P[1:], R[:-1], R[1:]):
            v = b - a
            L = float(v @ v) or 1e-9
            t = np.clip(((x - a[0]) * v[0] + (y - a[1]) * v[1] + (z - a[2]) * v[2]) / L, 0, 1)
            e = np.sqrt((x - a[0] - t * v[0]) ** 2 + (y - a[1] - t * v[1]) ** 2 + (z - a[2] - t * v[2]) ** 2) - (ra + (rb - ra) * t)
            d = e if d is None else np.minimum(d, e)
        self._meng(s, d, k, weg)

    def plaat(self, omtrek, diepte, dikte, k=0.008, rond=0.012):
        """Een gebogen plaat: omtrek als (x, z) tegen de klok in, het hart op y = diepte(x, z)."""
        P = np.asarray(omtrek, float)
        s, x, y, z = self._vak((P[:, 0].min(), self.as_[1][0], P[:, 1].min()), (P[:, 0].max(), self.as_[1][-1], P[:, 1].max()), 0.05)
        X, Z = np.broadcast_arrays(x[:, 0, :], z[0, :, :])
        d2, binnen = np.full(X.shape, 1e9), np.zeros(X.shape, bool)
        for (ax, az), (bx, bz) in zip(P, np.roll(P, -1, 0)):
            vx, vz = bx - ax, bz - az
            t = np.clip(((X - ax) * vx + (Z - az) * vz) / (vx * vx + vz * vz), 0, 1)
            d2 = np.minimum(d2, np.hypot(X - ax - t * vx, Z - az - t * vz))
            over = ((az > Z) != (bz > Z)) & (X < vx * (Z - az) / (vz if abs(vz) > 1e-12 else 1e-12) + ax)
            binnen ^= over
        rand = np.where(binnen, -d2, d2)[:, None, :] + rond
        vlak = np.abs(y - diepte(X, Z)[:, None, :]) - dikte / 2 + rond
        d = np.minimum(np.maximum(rand, vlak), 0) + np.hypot(np.maximum(rand, 0), np.maximum(vlak, 0)) - rond
        self._meng(s, d, k, False)

    def kolom(self, c, rijen, k=0.01, rond=0.012):
        """Vierkante kolom om (x, y) = c met per hoogte een halve breedte: rijen = [(z, half), ...]."""
        z_, w_ = np.array(rijen).T
        b = w_.max()
        s, x, y, z = self._vak((c[0] - b, c[1] - b, z_[0]), (c[0] + b, c[1] + b, z_[-1]), 2 * k + 0.02)
        w = np.interp(z, z_, w_) - rond
        X, Y = np.abs(x - c[0]) - w, np.abs(y - c[1]) - w
        d = np.hypot(np.maximum(X, 0), np.maximum(Y, 0)) + np.minimum(np.maximum(X, Y), 0) - rond
        self._meng(s, np.maximum(d, np.maximum(z_[0] - z, z - z_[-1])), k, False)

    def bodem(self, z0):
        """Snijd alles onder hoogte z0 vlak af: het beeld staat op een voetstuk."""
        self.f = np.maximum(self.f, z0 - self.as_[2][None, None, :])

    def net(self, doel):
        """Hoekpunten en driehoeken, teruggebracht tot ongeveer `doel` driehoeken."""
        import openvdb
        g = openvdb.FloatGrid()
        g.copyFromArray(self.f.astype(np.float32))
        punten, vier = g.convertToQuads(isovalue=0.0)
        punten = np.asarray(punten, float) * self.stap + self.lo
        me = bpy.data.meshes.new("klei")
        me.from_pydata(punten.tolist(), [], np.asarray(vier).tolist())
        ob = bpy.data.objects.new("klei", me)
        bpy.context.scene.collection.objects.link(ob)
        drie = ob.modifiers.new("drie", "TRIANGULATE")
        drie.quad_method = "SHORTEST_DIAGONAL"
        m = ob.modifiers.new("minder", "DECIMATE")
        m.ratio = min(1.0, doel / (2 * len(vier)))
        klaar = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
        v = [tuple(p.co) for p in klaar.vertices]
        f = [tuple(p.vertices) for p in klaar.polygons]
        # de windrichting: naar buiten, dus een positieve inhoud
        inhoud = sum(np.dot(v[a], np.cross(v[b], v[c])) for a, b, c in (q[:3] for q in f))
        if inhoud < 0:
            f = [q[::-1] for q in f]
        ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh_clear()
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
        return v, f


def zet(B, st, mat, net, spiegel=False, schaal=1.0, breed=1.0, diep=1.0, ribbe=None):
    """Plaats een net (x = langs de gevel, y = naar voren, z = omhoog) in stelsel st en arceer het glad.
    breed en diep = extra factor langs en haaks op de gevel; ribbe = hoek in graden waarboven een rand scherp blijft."""
    v, f = net
    s = -breed if spiegel else breed
    pts = [st.p(s * x * schaal, z * schaal, diep * y * schaal) for x, y, z in v]
    # (x, y, z) hierboven is linkshandig ten opzichte van (u, z, d): draai de driehoeken om, tenzij gespiegeld
    deel = next(n for n, d in B.delen.items() if d is B.v)
    i0 = len(B.v)
    B.v.extend((mat, [pts[i] for i in (q if spiegel else q[::-1])]) for q in f)
    i1 = len(B.v)
    B.na_objecten.append(lambda objs: _glad(objs.get(deel), i0, i1, ribbe))


def _glad(ob, i0, i1, ribbe=None):
    """Las de driehoeken van het beeld aan elkaar en arceer ze glad; de rest van het bouwdeel blijft zoals het is."""
    if ob is None or len(ob.data.polygons) < i1:
        return
    import bmesh
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bm.faces.ensure_lookup_table()
    vl = bm.faces[i0:i1]
    for q in vl:
        q.smooth = True
    # elk punt één keer, in vaste volgorde: een verzameling geeft elke bouw een andere volgorde van punten
    bmesh.ops.remove_doubles(bm, verts=list(dict.fromkeys(p for q in vl for p in q.verts)), dist=1e-5)
    if ribbe:
        for e in {e for q in vl if q.is_valid for e in q.edges}:
            if len(e.link_faces) == 2 and e.calc_face_angle() > math.radians(ribbe):
                e.smooth = False
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
