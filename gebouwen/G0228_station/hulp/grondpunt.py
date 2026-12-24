"""Rekent een pixel van een referentiefoto om naar een punt op het plein (z = 0) of op een hoogte.

Gebruik:  scripts/blender.sh --background --python gebouwen/G0228_station/hulp/grondpunt.py -- GN8177 px,py[,z] [px,py[,z] ...]
De pixels gelden voor de volle foto (beeld_px in gebouw.toml). Met een derde getal
snijdt de kijklijn het vlak op die hoogte in plaats van de grond.
"""
import math
import os
import sys
import tomllib

HIER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HIER)
from bouwlib.schaal import schaal  # noqa: E402


def straal(sp, px, py):
    yaw, pitch, roll = (math.radians(a) for a in sp["kijk_graden"])
    F = (math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch))
    R = (math.sin(yaw), -math.cos(yaw), 0.0)
    U = (R[1] * F[2] - R[2] * F[1], R[2] * F[0] - R[0] * F[2], R[0] * F[1] - R[1] * F[0])
    R2 = tuple(R[i] * math.cos(roll) + U[i] * math.sin(roll) for i in range(3))
    U2 = tuple(U[i] * math.cos(roll) - R[i] * math.sin(roll) for i in range(3))
    w, h = sp["beeld_px"]
    f = sp["brandpunt_mm"] / 36.0 * w
    a, b = (px - w / 2) / f, (h / 2 - py) / f
    return tuple(F[i] + a * R2[i] + b * U2[i] for i in range(3))


def main():
    args = sys.argv[sys.argv.index("--") + 1:]
    with open(os.path.join(HIER, "gebouw.toml"), "rb") as fh:
        g = schaal(tomllib.load(fh))
    sp = next(s for s in g["standpunt"] if s["naam"] == args[0])
    c = sp["positie_m"]
    for a in args[1:]:
        v = [float(x) for x in a.split(",")]
        z = v[2] if len(v) > 2 else 0.0
        d = straal(sp, v[0], v[1])
        t = (z - c[2]) / d[2]
        print(f"GROND {a}: x = {c[0] + t * d[0]:.2f}  y = {c[1] + t * d[1]:.2f}  z = {z:.2f}  (afstand {t * math.hypot(d[0], d[1]):.1f} m)")


main()
