"""Legt de zichtbare randen van het model over een referentiefoto, vanuit een geijkt standpunt.

Het script kijkt door de camera van een [[standpunt]] in gebouw.toml, bepaalt de randen die daar te zien zijn (wat
achter iets anders zit, valt weg) en tekent die in rood over de foto. Zo is per onderdeel te zien of vorm, plaats en
aantal kloppen. De camera zelf komt uit hulp/zoek_camera.py.

Gebruik:
    scripts/blender.sh --background MODEL.blend --python hulp/over_foto.py -- STANDPUNT FOTO UIT.jpg \\
        [deel=x,y,b,h] [breed=1900] [alleen=perronzijde,plein] [zonder=perronzijde.dak] [schuif=dx,dy]

deel: uitsnede in pixels van de foto. alleen en zonder: begin van objectnamen. schuif: verschuift het model zoveel fotopixels naar
rechts en omlaag, om de fout van de camera op één plek weg te nemen (meet die aan iets anders dan wat je toetst). Heeft het standpunt een regel `vertekening`
of `hoogteschaal` (zie zoek_camera.py), dan buigt of rekt het script de randen van het model mee met de foto.
De uitvoer bevat de archieffoto en hoort dus niet op een taakbranch: schrijf naar een map buiten de repository.
"""
import os
import sys
import tomllib

import bpy
import numpy as np

HIER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [HIER, os.path.join(HIER, "hulp")]
from beeldwerk import lees, randen, schrijf  # noqa: E402
from bouwlib import render  # noqa: E402

ROOD = np.array((255, 60, 30), np.float32)


def ontvertekend(X, Y, k):
    """Waar een punt van de foto zou liggen zonder vertekening; alles in brandpuntsafstanden uit het hoofdpunt."""
    U, V = X, Y
    for _ in range(12):
        s = 1 + k * (U * U + V * V)
        U, V = X / s, Y / s
    return U, V


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    naam, foto, uit = argv[:3]
    opt = dict(a.split("=", 1) for a in argv[3:])
    with open(os.path.join(HIER, "gebouw.toml"), "rb") as f:
        sp = dict(next(s for s in tomllib.load(f)["standpunt"] if s["naam"] == naam))
    w, h = sp["beeld_px"]
    x, y, b, hh = (int(v) for v in opt.get("deel", f"0,0,{w},{h}").split(","))
    breed = int(opt.get("breed", 1900))
    maat = (breed, round(breed * hh / b))
    # de uitsnede is een kleinere sensor die is verschoven ten opzichte van het hoofdpunt
    sx, sy = sp.get("verschuiving", (0.0, 0.0))
    deel, uitmaat = (x, y, b, hh), maat
    anders = sp.get("vertekening") or sp.get("hoogteschaal", 1.0) != 1.0
    if anders:
        f, hx, hy = sp["brandpunt_mm"] * w / 36, w * (0.5 - sx), h / 2 + w * sy
        X, Y = np.meshgrid(x + (np.arange(maat[0]) + 0.5) * b / maat[0], y + (np.arange(maat[1]) + 0.5) * hh / maat[1])
        Y = h / 2 + (Y - h / 2) / sp.get("hoogteschaal", 1.0)
        U, V = ontvertekend((X - hx) / f, (Y - hy) / f, sp.get("vertekening", 0.0))
        U, V = U * f + hx, V * f + hy
        x, y = int(U.min()) - 2, int(V.min()) - 2
        maat = (round(maat[0] * (U.max() + 2 - x) / b), round(maat[1] * (V.max() + 2 - y) / hh))
        b, hh = b * maat[0] / uitmaat[0], hh * maat[1] / uitmaat[1]
    sp["brandpunt_mm"] = sp["brandpunt_mm"] * w / b
    sp["verschuiving"] = ((x + b / 2 - w * (0.5 - sx)) / b, (h / 2 + w * sy - y - hh / 2) / b)
    sp.pop("hoogteschaal", None)        # de rek gaat hieronder op de randen; render.camera zou hem anders nog eens toepassen
    dx, dy = (float(v) for v in opt.get("schuif", "0,0").split(","))
    sp["verschuiving"] = (sp["verschuiving"][0] - dx / b, sp["verschuiving"][1] + dy / b)
    sp["beeld_px"] = maat
    sc = bpy.context.scene
    alleen, zonder = (tuple(v for v in opt.get(k, "").split(",") if v) for k in ("alleen", "zonder"))
    for o in bpy.data.objects:
        if (alleen and not o.name.startswith(alleen)) or (zonder and o.name.startswith(zonder)):
            o.hide_render = True
    render.camera(sc, sp, maat[0] * 2)
    e = randen(sc, (maat[0] * 2, maat[1] * 2), uit + ".png")
    e = np.maximum.reduce([e[i::2, j::2] for i in (0, 1) for j in (0, 1)])[:, :, None] * 0.95      # een lijn van een pixel
    if anders:
        e = e[np.clip(((V - y) * maat[1] / hh).astype(int), 0, maat[1] - 1), np.clip(((U - x) * maat[0] / b).astype(int), 0, maat[0] - 1)]
    im = lees(foto, deel, uitmaat)
    schrijf(im * (1 - e) + ROOD * e, uit)


main()
