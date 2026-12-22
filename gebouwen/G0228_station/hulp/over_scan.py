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
    kijkt = "-x"                         # +x, -x, +y, -y of -z
    nul = [28.42, -0.55]                 # punt (0, 0) van het blad in het beeldvlak van het model (y of x, en z)
    richting = 1                         # -1: de eerste maat loopt in het beeld naar links
    krom = true                          # papier dat bolt: een kwadratische term in de lengte
    punten = [[0, 7.638, 2747.7, 1811.5], ...]    # maat, maat, kolom en rij op de scan
    uitsnede = { heel = [2150, 450, 2100, 5000] } # kolom, rij, breedte, hoogte op de scan

De uitvoer bevat de archieftekening en hoort dus niet op een taakbranch: schrijf naar een map buiten de repository.
"""
import os
import subprocess
import sys
import tomllib

import bpy
import numpy as np
from mathutils import Matrix, Vector

HIER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCANS = os.path.join(HIER, "referenties", "tekeningen")
KIJK = {"+x": (1, 0, 0), "-x": (-1, 0, 0), "+y": (0, 1, 0), "-y": (0, -1, 0), "-z": (0, 0, -1)}
ROOD = np.array((255, 60, 30), np.float32)


def lees(pad, crop, maat):
    x, y, b, h = crop
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", pad, "-vf",
                        f"crop={b}:{h}:{x}:{y},scale={maat[0]}:{maat[1]}:flags=lanczos", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"],
                       capture_output=True)
    if r.returncode:
        sys.exit(f"{pad}: {r.stderr.decode()[-300:]}")
    return np.frombuffer(r.stdout, np.uint8).reshape(maat[1], maat[0], 3).astype(np.float32)


def schrijf(im, pad):
    h, b = im.shape[:2]
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{b}x{h}", "-i", "-",
                    "-frames:v", "1", "-q:v", "2", pad], input=np.clip(im, 0, 255).astype(np.uint8).tobytes(), check=True)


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
        return np.stack(k + [p[:, 0] ** 2] if self.krom else k, 1)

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


def modelbeeld(blad, hoeken, ppm, pad):
    """Beeld zonder perspectief van de gekozen objecten. hoeken: (u0, v0, u1, v1) in het beeldvlak."""
    sc = bpy.context.scene
    kies = [o for o in bpy.data.objects if any(o.name.startswith(n) for n in blad["object"])]
    if not kies:
        sys.exit(f"{blad['naam']}: geen object {blad['object']}")
    oud = {o: (o.hide_render, o.matrix_world.copy()) for o in bpy.data.objects}
    for o in bpy.data.objects:
        o.hide_render = o not in kies
        if blad.get("los") and o in kies:
            o.matrix_world = Matrix.Identity(4)
    f = Vector(KIJK[blad["kijkt"]])
    v = Vector((0, 1, 0)) if blad["kijkt"] == "-z" else Vector((0, 0, 1))
    r = f.cross(v)
    u0, v0, u1, v1 = hoeken
    plek = r * ((u0 + u1) / 2) + v * ((v0 + v1) / 2) - f * 200
    cam = bpy.data.objects.new("over_scan", bpy.data.cameras.new("over_scan"))
    sc.collection.objects.link(cam)
    cam.data.type, cam.data.ortho_scale = "ORTHO", max(u1 - u0, v1 - v0)
    cam.data.clip_end = 1000
    m = Matrix((r, v, -f)).transposed().to_4x4()
    m.translation = plek
    cam.matrix_world = m
    sc.camera = cam
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x, sc.render.resolution_y = round((u1 - u0) * ppm), round((v1 - v0) * ppm)
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "Standard"
    s = sc.display.shading
    s.light, s.color_type, s.single_color = "STUDIO", "SINGLE", (0.8, 0.8, 0.8)
    s.show_object_outline, s.object_outline_color, s.show_shadows, s.show_cavity = True, (0, 0, 0), False, False
    sc.display.render_aa = "8"
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = pad
    bpy.ops.render.render(write_still=True)
    bpy.data.objects.remove(cam)
    for o, (hid, mat) in oud.items():
        o.hide_render, o.matrix_world = hid, mat
    b, h = sc.render.resolution_x, sc.render.resolution_y
    im = lees(pad, (0, 0, b, h), (b, h)).mean(2)
    os.remove(pad)
    return np.clip((np.abs(np.diff(im, axis=1, prepend=im[:, :1])) + np.abs(np.diff(im, axis=0, prepend=im[:1]))) / 26, 0, 1)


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
        teken = {"+x": -1, "-x": 1, "+y": 1, "-y": -1, "-z": 1}[blad["kijkt"]]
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
            r = modelbeeld(blad, hoek, ppm, os.path.join(uit, "_rand.png"))
            e = np.zeros(len(u))
            for du in (-0.35, 0.35):              # niet dunner dan een pixel van de uitsnede
                for dv in (-0.35, 0.35):
                    e = np.maximum(e, monster(r, (u - hoek[0]) * ppm + du * 1.3, (hoek[3] - v) * ppm + dv * 1.3))
            e = (e * 0.95).reshape(mt[1], mt[0], 1)
            schrijf(im * (1 - e) + ROOD * e, os.path.join(uit, f"{blad['naam']}_{deel}.jpg"))


main()
