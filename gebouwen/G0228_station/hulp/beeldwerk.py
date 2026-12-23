"""Gedeeld gereedschap van hulp/over_scan.py en hulp/over_foto.py: beelden lezen en schrijven (met ffmpeg) en de
zichtbare randen van het model."""
import os
import subprocess
import sys

import bpy
import numpy as np


def lees(pad, crop, maat):
    """Uitsnede (x, y, breed, hoog) van een beeld, geschaald naar maat (breed, hoog)."""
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


def randen(sc, maat, pad):
    """Randen (0 tot 1) van wat de camera van de scene ziet, in een beeld van maat (breed, hoog). pad: tijdelijk bestand."""
    sc.render.engine = "BLENDER_WORKBENCH"
    sc.render.resolution_x, sc.render.resolution_y = maat
    sc.render.resolution_percentage = 100
    sc.view_settings.view_transform = "Standard"
    s = sc.display.shading
    s.light, s.color_type, s.single_color = "STUDIO", "SINGLE", (0.8, 0.8, 0.8)
    s.show_object_outline, s.object_outline_color, s.show_shadows, s.show_cavity = True, (0, 0, 0), False, False
    sc.display.render_aa = "8"
    sc.render.image_settings.file_format = "PNG"
    sc.render.filepath = pad
    bpy.ops.render.render(write_still=True)
    im = lees(pad, (0, 0, *maat), maat).mean(2)
    os.remove(pad)
    return np.clip((np.abs(np.diff(im, axis=1, prepend=im[:, :1])) + np.abs(np.diff(im, axis=0, prepend=im[:1]))) / 26, 0, 1)
