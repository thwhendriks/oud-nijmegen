"""Legt een render over de referentiefoto. De uitvoer bevat de archieffoto en
hoort dus NIET in git of in voorbeeld/: schrijf hem naar referenties/_werk/.

Gebruik: scripts/blender.sh --background --python hulp/overlay.py -- render.png foto.jpg uit.jpg

Uitvoer: links de foto, rechts de render, in het midden de overlay: de randen van
de render als gele lijnen over de foto.
"""
import sys
import bpy
import numpy as np


def laad(pad, w=None, h=None):
    im = bpy.data.images.load(pad)
    if w:
        im.scale(w, h)
    a = np.array(im.pixels[:], dtype=np.float32).reshape(im.size[1], im.size[0], 4)
    return a


def main():
    r_pad, f_pad, uit = sys.argv[sys.argv.index("--") + 1:][:3]
    r = laad(r_pad)
    h, w = r.shape[:2]
    f = laad(f_pad, w, h)
    gr = r[..., :3].mean(axis=2)
    gf = f[..., :3].mean(axis=2)
    gf = (gf - gf.min()) / max(1e-6, gf.max() - gf.min())
    # randen van de render als gele lijnen over de foto
    gx = np.abs(np.diff(gr, axis=1, prepend=gr[:, :1]))
    gy = np.abs(np.diff(gr, axis=0, prepend=gr[:1, :]))
    rand = np.clip((gx + gy) * 9.0, 0, 1)
    rand = np.maximum(rand, np.roll(rand, 1, axis=0))
    rand = np.maximum(rand, np.roll(rand, 1, axis=1))
    basis = gf * 0.85
    mix = np.stack([basis * (1 - rand) + rand, basis * (1 - rand) + rand * 0.9, basis * (1 - rand)], axis=2)
    rij = np.concatenate([np.stack([gf] * 3, axis=2), mix, r[..., :3]], axis=1)
    out = np.ones((h, w * 3, 4), dtype=np.float32)
    out[..., :3] = rij
    im = bpy.data.images.new("uit", w * 3, h)
    im.pixels.foreach_set(out.ravel())
    im.filepath_raw = uit
    im.file_format = "JPEG"
    im.save()
    # los ook alleen de overlay, groter
    o2 = np.ones((h, w, 4), dtype=np.float32)
    o2[..., :3] = mix
    im2 = bpy.data.images.new("mix", w, h)
    im2.pixels.foreach_set(o2.ravel())
    im2.filepath_raw = uit.replace(".jpg", "_mix.jpg")
    im2.file_format = "JPEG"
    im2.save()


main()
