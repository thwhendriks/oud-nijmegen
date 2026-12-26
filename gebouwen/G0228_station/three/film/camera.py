"""Zoekt waar de fotograaf van RAN GN8177 stond, op de gevel en het plein samen, en schrijft camera.json.

Gebruik:  scripts/blender.sh --background --python gebouwen/G0228_station/three/film/camera.py
(Blender is alleen nodig omdat numpy daar al in zit.)

De film eindigt met die foto, en de kijker zet zijn camera er precies achter. De camera in gebouw.toml is alleen op de gevel gepast. Dan
staat hij zes meter te dichtbij: aan de gevel is dat niet te zien, maar de lichtmast en de telefooncel op het plein staan er naast.
Daarom tellen hier ook de lichtmast mee, op de plek uit de luchtfoto's, en de telefooncel. Die laatste mag een stukje verschuiven, want de
luchtfoto's verschillen op het plein tot 1,3 m.

Draai dit opnieuw als de maten van het model in de kijker veranderen, en daarna gegevens.py (of maak.sh).
"""
import json
import math
import os
import sys
import tomllib

import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
GEBOUW = os.path.dirname(os.path.dirname(HIER))
sys.dont_write_bytecode = True
sys.path[:0] = [GEBOUW, os.path.join(GEBOUW, "hulp")]
from bouwlib.ijkpunten import punten  # noqa: E402
from bouwlib.schaal import schaal  # noqa: E402
from zoek_camera import projecteer  # noqa: E402

GROND = 0.09                    # het trottoir bij de mast en de cel
HOOGTE = (1.35, 0.35)           # een fotograaf houdt zijn camera op borst- of ooghoogte: gemiddelde en speling
UITSCHIETER = 12.0              # vanaf zoveel beeldpunten telt een gevelpunt minder zwaar mee
# Aangewezen op GN8177 (3972 x 2688)
MAST_TOP, MAST_VOET = (1482, 437), (1445, 2079)
ARMEN = {210: (1360, 605), 330: (1628, 639), 90: (1446, 696)}       # richting in graden: uiteinde van de arm
ARM_LANG, ARM_HOOG = 1.24, 11.25
CEL = [(-1, -1, 0.0, (2549, 2067)), (-1, 1, 0.0, (2498, 2059)), (1, -1, 0.0, (2643, 2061)), (-1, -1, 1.0, (2547, 1787))]    # hoek, onder of boven


def plein(g, dx, dy):
    """Punten op het plein, hun plek op de foto, en hoe zeker die is (beeldpunten opzij en in de hoogte)."""
    x, y, hoog, _ = g["omgeving"]["lantaarns"][0]
    cel = g["omgeving"]["straatmeubilair"]["telefooncel"]
    half = cel["zijde_m"] / 2
    lijst = [("lichtmast, top", (x, y, hoog), MAST_TOP, (3, 12)), ("lichtmast, voet", (x, y, GROND), MAST_VOET, (2, 8))]
    for hoek, px in ARMEN.items():
        a = math.radians(hoek)
        lijst.append((f"lichtmast, arm {hoek}", (x + ARM_LANG * math.cos(a), y + ARM_LANG * math.sin(a), ARM_HOOG), px, (8, 14)))
    for sx, sy, boven, px in CEL:
        lijst.append(("telefooncel", (cel["x_m"] + dx + sx * half, cel["y_m"] + dy + sy * half, GROND + boven * cel["hoogte_m"]), px, (5, 8)))
    return lijst


def main():
    with open(os.path.join(GEBOUW, "gebouw.toml"), "rb") as bestand:
        g = schaal(tomllib.load(bestand))      # de gebouwde maten, net als bouw.py (#195)
    foto = next(s for s in g["standpunt"] if s["naam"] == "GN8177")
    w, h = foto["beeld_px"]
    plek = punten({d["naam"]: d for d in g["bouwdeel"]})
    namen = [p[2] for p in foto["ijkpunten"]]
    P, px = np.array([plek[n] for n in namen], float), np.array([p[:2] for p in foto["ijkpunten"]], float)

    def afwijking(q):
        gevel = projecteer(q[:7], P, w, h)[0] - px
        op_plein = plein(g, *q[7:])
        return gevel, projecteer(q[:7], np.array([p[1] for p in op_plein]), w, h)[0] - np.array([p[2] for p in op_plein], float), op_plein

    def fout(q):
        gevel, voor, op_plein = afwijking(q)
        r = gevel / (UITSCHIETER / 2)
        m = np.hypot(*r.T)
        r = r * np.where(m > 2, np.sqrt(np.maximum(4 * m - 4, 0)) / np.maximum(m, 1e-9), 1)[:, None]
        return np.concatenate([r.ravel(), (voor / np.array([p[3] for p in op_plein], float)).ravel(), q[7:] / 0.5, [(q[2] - HOOGTE[0]) / HOOGTE[1]]])

    q = np.array([*foto["positie_m"], *np.radians(foto["kijk_graden"]), foto["brandpunt_mm"] * w / 36, 0, 0], float)
    q[1] -= 6
    q[6] *= 1.13
    stap = np.array([1e-4, 1e-4, 1e-4, 1e-6, 1e-6, 1e-6, 1e-2, 1e-4, 1e-4])
    e, lam = fout(q), 1e-3
    for _ in range(500):
        J = np.stack([(fout(q + d) - e) / s for d, s in zip(np.diag(stap), stap)], 1)
        N = J.T @ J
        n = q + np.linalg.solve(N + lam * np.diag(np.diag(N) + 1e-12), -J.T @ e)
        e2 = fout(n)
        if e2 @ e2 < e @ e:
            klaar = e @ e - e2 @ e2 < 1e-10
            q, e, lam = n, e2, lam / 3
            if klaar:
                break
        else:
            lam *= 5
            if lam > 1e15:
                break

    gevel, voor, op_plein = afwijking(q)
    maat = np.hypot(*gevel.T)
    print(f"\ngevel: gemiddeld {np.sqrt((maat ** 2).mean()):.1f} px, grootste {maat.max():.0f} px ({namen[maat.argmax()]}), op {w} px breed")
    for (naam, *_), d in zip(op_plein, voor):
        print(f"  {naam:20s} {d[0]:+5.0f} px opzij  {d[1]:+5.0f} px in de hoogte")
    print(f"  op de foto staat de telefooncel {q[7]:+.2f} m opzij en {q[8]:+.2f} m naar de gevel van waar hij in het model staat")
    uit = {
        "foto": "RAN GN8177",
        "bron": "gebouw.toml: 30 ijkpunten op de voorgevel, de lichtmast en de telefooncel op het plein",
        "methode": "kleinste kwadraten op gevel en plein samen, zie camera.py",
        "betrouwbaarheid": "B",
        "beeld_px": [w, h],
        "positie_m": [round(float(v), 2) for v in q[:3]],
        "kijk_graden": [round(math.degrees(v), 2) for v in q[3:6]],
        "brandpunt_mm": round(float(q[6]) * 36 / w, 2),
    }
    print(uit)
    with open(os.path.join(HIER, "camera.json"), "w", encoding="utf-8") as bestand:
        bestand.write("{\n" + ",\n".join(f"  {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)}" for k, v in uit.items()) + "\n}\n")


if __name__ == "__main__":
    main()
