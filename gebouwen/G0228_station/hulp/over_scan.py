"""Legt losse onderdelen van het model in rood over een gescand detailblad.

Een detailblad (1:5 of 1:1) laat veel meer zien dan een aanzicht van het hele gebouw. Dit script maakt van een of meer
objecten een beeld zonder perspectief, en legt de randen daarvan over het blad. De passing komt uit paspunten: plekken
waarvan het blad zelf de maat geeft. Het script drukt per paspunt de restfout in millimeters af; die zegt hoe krom het
papier ligt en dus hoe goed de vergelijking kan zijn.

Gebruik:
    scripts/blender.sh --background MODEL.blend --python hulp/over_scan.py -- hulp/perron_scans.toml UITMAP [naam,naam]

Een blad in het TOML-bestand:
    [[blad]]
    naam = "voet_west"
    scan = "3_perrons-kappen-tunnels/overkapping-hoofdperron_details_HUA959-3224-1/HUA959-3224-1_scan16.jpg"   # in referenties/tekeningen
    object = ["perronzijde.spant_07"]    # begin van de objectnaam
    los = false                          # true: het object in zijn eigen assen, zonder de plaatsing in het model
    draai = [57.5, -0.4485, 9.0]         # draait het object eerst om een as langs x door (y, z), in graden: voor een doorsnede
                                         # over de straal van een boog (mag weg)
    kijkt = "-x"                         # +x, -x, +y, -y, -z of +z (van onderen)
    nul = [28.42, -0.55]                 # punt (0, 0) van het blad in het beeldvlak van het model (y of x, en z)
    richting = 1                         # -1: de eerste maat loopt in het beeld naar links
    krom = true                          # papier dat bolt: een kwadratische term in de lengte; een getal: een knik op die maat
    punten = [[0, 7.638, 2747.7, 1811.5], ...]    # maat, maat, kolom en rij op de scan
    snede = [4.0, 4.68]                  # alleen wat tussen deze twee maten langs de kijkas ligt (mag weg)
    doorsnede = 3.4                      # in plaats van een aanzicht: de snijlijnen met het vlak op deze maat (mag weg)
    aanzicht = true                      # bij een doorsnede: het aanzicht er ook bij (mag weg)
    ribben = true                        # in plaats van een aanzicht: alle ribben, ook wat ergens achter ligt (mag weg)
    ribben = [37.0, 37.2]                # of: naast het aanzicht of de doorsnede de ribben tussen deze twee maten langs de kijkas
    zonder = ["baksteen"]                # bij ribben: vlakken van deze materialen tellen niet mee (mag weg)
    uitsnede = { heel = [2150, 450, 2100, 5000] } # kolom, rij, breedte, hoogte op de scan

De uitvoer bevat de archieftekening en hoort dus niet op een taakbranch: schrijf naar een map buiten de repository.
"""
import math
import os
import sys
import tomllib

import bpy
import numpy as np
from mathutils import Matrix, Vector

HIER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(HIER, "hulp"))
from beeldwerk import lees, randen, schrijf  # noqa: E402

SCANS = os.path.join(HIER, "referenties", "tekeningen")
KIJK = {"+x": (1, 0, 0), "-x": (-1, 0, 0), "+y": (0, 1, 0), "-y": (0, -1, 0), "-z": (0, 0, -1), "+z": (0, 0, 1)}
ROOD = np.array((255, 60, 30), np.float32)


class Passing:
    """Van maten op het blad naar pixels op de scan, met de kleinste kwadraten uit de paspunten."""

    def __init__(self, punten, krom):
        self.krom = krom
        p = np.array(punten, float)
        a = self._a(p[:, :2])
        self.kx = np.linalg.lstsq(a[:, :3], p[:, 2], rcond=None)[0]
        self.ky = np.linalg.lstsq(a, p[:, 3], rcond=None)[0]
        self.rest = (self(p[:, :2]) - p[:, 2:]) / np.abs([self.kx[0], self.ky[1]]) * 1000

    def _a(self, p):
        k = [p[:, 0], p[:, 1], np.ones(len(p))]
        if self.krom:
            k.append(p[:, 0] ** 2 if self.krom is True else np.maximum(0, p[:, 0] - self.krom))
        return np.stack(k, 1)

    def __call__(self, p):
        a = self._a(np.asarray(p, float))
        return np.stack([a[:, :3] @ self.kx, a @ self.ky], 1)

    def terug(self, q):
        """Pixels naar maten. De passing is bijna recht, dus een paar slagen volstaan."""
        o = self([(0, 0)])[0]
        inv = np.linalg.inv(np.stack([self([(1, 0)])[0] - o, self([(0, 1)])[0] - o]))
        p = (q - o) @ inv
        for _ in range(6):
            p = p + (q - self(p)) @ inv
        return p


def stand(blad, o):
    """De plaatsing van een object in het model, of zijn eigen assen, of gedraaid om een as langs x."""
    m = Matrix.Identity(4) if blad.get("los") else o.matrix_world.copy()
    if "draai" in blad:
        y, z, graden = blad["draai"]
        as_ = Matrix.Translation((0, y, z))
        m = as_ @ Matrix.Rotation(math.radians(graden), 4, "X") @ as_.inverted() @ m
    return m


def modelbeeld(blad, hoeken, ppm, pad):
    """Beeld zonder perspectief van de gekozen objecten. hoeken: (u0, v0, u1, v1) in het beeldvlak."""
    sc = bpy.context.scene
    kies = [o for o in bpy.data.objects if any(o.name.startswith(n) for n in blad["object"])]
    if not kies:
        sys.exit(f"{blad['naam']}: geen object {blad['object']}")
    oud = {o: (o.hide_render, o.matrix_world.copy()) for o in bpy.data.objects}
    for o in bpy.data.objects:
        o.hide_render = o not in kies
        if o in kies:
            o.matrix_world = stand(blad, o)
    f = Vector(KIJK[blad["kijkt"]])
    v = Vector((0, 1, 0)) if blad["kijkt"][1] == "z" else Vector((0, 0, 1))
    r = f.cross(v)
    u0, v0, u1, v1 = hoeken
    plek = r * ((u0 + u1) / 2) + v * ((v0 + v1) / 2) - f * 200
    cam = bpy.data.objects.new("over_scan", bpy.data.cameras.new("over_scan"))
    sc.collection.objects.link(cam)
    cam.data.type, cam.data.ortho_scale = "ORTHO", max(u1 - u0, v1 - v0)
    cam.data.clip_end = 1000
    if "snede" in blad:
        a, b = sorted(sum(f) * q for q in blad["snede"])
        cam.data.clip_start, cam.data.clip_end = 200 + a, 200 + b
    m = Matrix((r, v, -f)).transposed().to_4x4()
    m.translation = plek
    cam.matrix_world = m
    sc.camera = cam
    e = randen(sc, (round((u1 - u0) * ppm), round((v1 - v0) * ppm)), pad)
    bpy.data.objects.remove(cam)
    for o, (hid, mat) in oud.items():
        o.hide_render, o.matrix_world = hid, mat
    return e


def snijlijnen(blad, hoeken, ppm):
    """Als modelbeeld, maar dan een echte doorsnede: de lijnen waar een vlak dwars op de kijkrichting de objecten snijdt."""
    f = Vector(KIJK[blad["kijkt"]])
    v = Vector((0, 1, 0)) if blad["kijkt"][1] == "z" else Vector((0, 0, 1))
    r, u0, v1 = f.cross(v), hoeken[0], hoeken[3]
    beeld = np.zeros((round((hoeken[3] - hoeken[1]) * ppm), round((hoeken[2] - hoeken[0]) * ppm)), np.float32)
    d0 = blad["doorsnede"] * sum(f)
    for o in bpy.data.objects:
        if o.type != "MESH" or not any(o.name.startswith(n) for n in blad["object"]):
            continue
        m = stand(blad, o)
        pts = [m @ q.co for q in o.data.vertices]
        for vlak in o.data.polygons:
            h = [pts[i] for i in vlak.vertices]
            d = [q.dot(f) - d0 for q in h]
            snij = [p + (q - p) * (a / (a - b)) for p, q, a, b in zip(h, h[1:] + h[:1], d, d[1:] + d[:1]) if (a < 0) != (b < 0)]
            for p, q in zip(snij[::2], snij[1::2]):
                n = max(2, int((q - p).length * ppm * 2))
                lijn = [p + (q - p) * i / n for i in range(n + 1)]
                x = np.array([(s.dot(r) - u0) * ppm for s in lijn]).round().astype(int)
                y = np.array([(v1 - s.dot(v)) * ppm for s in lijn]).round().astype(int)
                goed = (x >= 0) & (y >= 0) & (x < beeld.shape[1]) & (y < beeld.shape[0])
                beeld[y[goed], x[goed]] = 1
    return beeld


def ribben(blad, hoeken, ppm, knik=3.0):
    """De ribben van de objecten: vrije randen, en randen tussen vlakken die een hoek maken. Voor een plattegrond op kleine
    schaal, waar een aanzicht de voegen en de flauwe hellingen niet laat zien. Naden in een vlak tellen niet mee."""
    f = Vector(KIJK[blad["kijkt"]])
    v = Vector((0, 1, 0)) if blad["kijkt"][1] == "z" else Vector((0, 0, 1))
    r, u0, v1 = f.cross(v), hoeken[0], hoeken[3]
    beeld = np.zeros((round((hoeken[3] - hoeken[1]) * ppm), round((hoeken[2] - hoeken[0]) * ppm)), np.float32)
    diep = blad["ribben"] if isinstance(blad["ribben"], list) else None
    as_ = [abs(c) for c in f].index(1)
    for o in bpy.data.objects:
        if o.type != "MESH" or not any(o.name.startswith(n) for n in blad["object"]):
            continue
        m = stand(blad, o)
        rand, weg = {}, [i for i, mat in enumerate(o.data.materials) if mat.name in blad.get("zonder", [])]
        for vlak in o.data.polygons:
            if vlak.material_index in weg:
                continue
            h = [m @ o.data.vertices[i].co for i in vlak.vertices]
            for p, q in zip(h, h[1:] + h[:1]):
                a, b = (tuple(round(c, 3) for c in w) for w in (p, q))
                rand.setdefault((min(a, b), max(a, b)), []).append(m.to_3x3() @ vlak.normal)
        for (p, q), normalen in rand.items():
            if len(normalen) == 2 and normalen[0].dot(normalen[1]) > math.cos(math.radians(knik)):
                continue
            if diep and not all(diep[0] <= w[as_] <= diep[1] for w in (p, q)):
                continue
            p, q = Vector(p), Vector(q)
            n = max(2, int((q - p).length * ppm * 2))
            x, y = (np.linspace(a, b, n + 1).round().astype(int) for a, b in
                    (((p.dot(r) - u0) * ppm, (q.dot(r) - u0) * ppm), ((v1 - p.dot(v)) * ppm, (v1 - q.dot(v)) * ppm)))
            goed = (x >= 0) & (y >= 0) & (x < beeld.shape[1]) & (y < beeld.shape[0])
            beeld[y[goed], x[goed]] = 1
    return beeld


def monster(a, x, y):
    h, b = a.shape
    x, y = np.clip(x, 0, b - 1.001), np.clip(y, 0, h - 1.001)
    i, j = x.astype(int), y.astype(int)
    fx, fy = x - i, y - j
    return (a[j, i] * (1 - fx) + a[j, i + 1] * fx) * (1 - fy) + (a[j + 1, i] * (1 - fx) + a[j + 1, i + 1] * fx) * fy


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    with open(argv[0], "rb") as f:
        bladen = tomllib.load(f)["blad"]
    uit = os.path.abspath(argv[1])
    os.makedirs(uit, exist_ok=True)
    alleen = argv[2].split(",") if len(argv) > 2 else None
    for blad in bladen:
        if alleen and blad["naam"] not in alleen:
            continue
        pas = Passing(blad["punten"], blad.get("krom", False))
        rest = np.abs(pas.rest)
        print(f"BLAD {blad['naam']}: {abs(pas.kx[0]):.1f} x {abs(pas.ky[1]):.1f} px/m, restfout gemiddeld {rest.mean():.1f} mm, "
              f"grootste {rest.max():.1f} mm op {len(rest)} paspunten")
        u_nul, v_nul = blad["nul"]
        kant = blad.get("richting", 1)
        # in het beeldvlak loopt u langs de rechterkant van de camera
        teken = {"+x": -1, "-x": 1, "+y": 1, "-y": -1, "-z": 1, "+z": -1}[blad["kijkt"]]
        for deel, crop in blad["uitsnede"].items():
            x, y, b, h = crop
            sch = min(blad.get("vergroot", 3.0), blad.get("max_px", 1900) / max(b, h))
            mt = (round(b * sch), round(h * sch))
            im = lees(os.path.join(SCANS, blad["scan"]), crop, mt)
            yy, xx = np.mgrid[0:mt[1], 0:mt[0]].astype(float)
            q = np.stack([xx.ravel() / sch + x, yy.ravel() / sch + y], 1)
            p = pas.terug(q)
            u, v = teken * (u_nul + kant * p[:, 0]), v_nul + p[:, 1]
            hoek = (u.min() - 0.02, v.min() - 0.02, u.max() + 0.02, v.max() + 0.02)
            ppm = min(1.3 * sch * max(abs(pas.kx[0]), abs(pas.ky[1])), 5000 / max(hoek[2] - hoek[0], hoek[3] - hoek[1]))
            lagen = [snijlijnen(blad, hoek, ppm)] if "doorsnede" in blad else []
            if blad.get("ribben"):
                lagen.append(ribben(blad, hoek, ppm))
            if not lagen or blad.get("aanzicht") or (isinstance(blad.get("ribben"), list) and "doorsnede" not in blad):
                lagen.append(modelbeeld(blad, hoek, ppm, os.path.join(uit, "_rand.png")))
            r = np.maximum.reduce(lagen)
            e = np.zeros(len(u))
            for du in (-0.35, 0.35):              # niet dunner dan een pixel van de uitsnede
                for dv in (-0.35, 0.35):
                    e = np.maximum(e, monster(r, (u - hoek[0]) * ppm + du * 1.3, (hoek[3] - v) * ppm + dv * 1.3))
            e = (e * 0.95).reshape(mt[1], mt[0], 1)
            schrijf(im * (1 - e) + ROOD * e, os.path.join(uit, f"{blad['naam']}_{deel}.jpg"))


main()
