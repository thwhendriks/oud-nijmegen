"""Zoekt de camera bij een referentiefoto uit de ijkpunten in gebouw.toml.

Gebruik:  scripts/blender.sh --background --python gebouwen/G0228_station/hulp/zoek_camera.py -- GN8177 [vast=z,rol]
(Blender is alleen nodig omdat numpy daar al in zit.)

Heeft het standpunt een regel `verschuiving = [x, y]` (deel van de beeldbreedte), dan zoekt het script ook de plaats van
het hoofdpunt. Dat past bij een platencamera waarvan de lens omhoog is geschoven: zet dan helling en rol vast op 0.
Met een regel `vertekening = k` zoekt het ook de tonvormige vertekening van de lens: een punt op afstand r van het hoofdpunt
(in brandpuntsafstanden) komt op r (1 + k r^2). Dat past bij een kleinbeeldfoto met een groothoeklens.
Een regel `hoogteschaal = s` zegt dat het beeld in de hoogte s keer zo ver is uitgerekt als in de breedte, vanuit het midden. Dat komt
voor bij een oude afdruk: papier krimpt in de ene richting meer dan in de andere. Het script zoekt die waarde niet zelf.
De afspraak voor alle scripts en voor gebouw.toml en interieur.toml: de hele foto rekt mee, dus ook de verschuiving. Een punt dat zonder rek op
rij v ligt, komt op h/2 + s (v - h/2), met v = h/2 + w sy - f t (t = hoogte gedeeld door diepte). Zo doet ook Blender het in bouwlib/render.py.
Met `ijklijnen = [[px, py, x, y, h, naam], ...]` tellen ook punten mee op een lijn die evenwijdig aan de voorgevel loopt, zoals een
spoorstaaf of een perronrand: y en h (boven peil) liggen vast, x is ongeveer. Alleen de afstand tot de lijn telt.

Uitvoer: positie, kijkrichting en brandpunt om over te nemen in gebouw.toml, en
per ijkpunt de afwijking in pixels en in meters op de afstand van dat punt.
"""
import math
import os
import sys
import tomllib
import numpy as np

HIER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, HIER)
from bouwlib.ijkpunten import punten  # noqa: E402
from bouwlib.schaal import schaal  # noqa: E402


def projecteer(par, P, w, h):
    cx, cy, cz, yaw, pitch, roll, f = par[:7]
    sx, sy = par[7:9] if len(par) > 7 else (0.0, 0.0)
    k = par[9] if len(par) > 9 else 0.0
    F = np.array([math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch)])
    R = np.array([math.sin(yaw), -math.cos(yaw), 0.0])
    U = np.cross(R, F)
    R2 = R * math.cos(roll) + U * math.sin(roll)
    U2 = U * math.cos(roll) - R * math.sin(roll)
    d = P - np.array([cx, cy, cz])
    diepte = d @ F
    a, b = (d @ R2) / diepte, (d @ U2) / diepte
    s = 1 + k * (a * a + b * b)
    return np.stack([w * (0.5 - sx) + f * a * s, h / 2 + w * sy - f * b * s], axis=1), diepte


def afstand(par, L, px, w, h):
    """Afstand in pixels van elk punt px tot de lijn door L in de x-richting."""
    a, b = (projecteer(par, L + np.array([d, 0, 0]), w, h)[0] for d in (-1.0, 1.0))
    n = np.stack([-(b - a)[:, 1], (b - a)[:, 0]], axis=1)
    return ((px - a) * n).sum(axis=1) / np.linalg.norm(n, axis=1)


def los_op(par0, P, px, w, h, vast=(), lijnen=None):
    par = np.array(par0, float)
    vrij = [i for i in range(len(par)) if i not in vast]
    lam = 1e-2

    def fout(p):
        e = (projecteer(p, P, w, h)[0] - px).ravel()
        return e if lijnen is None else np.concatenate([e, afstand(p, *lijnen, w, h)])

    e = fout(par)
    for _ in range(400):
        J = np.zeros((len(e), len(vrij)))
        for k, i in enumerate(vrij):
            st = (1e-3, 1e-3, 1e-3, 1e-4, 1e-4, 1e-4, 0.5, 1e-4, 1e-4, 1e-4)[i]
            p2 = par.copy()
            p2[i] += st
            J[:, k] = (fout(p2) - e) / st
        A = J.T @ J
        g = J.T @ e
        stap = np.linalg.solve(A + lam * np.diag(np.diag(A) + 1e-9), -g)
        p2 = par.copy()
        p2[vrij] += stap
        e2 = fout(p2)
        if e2 @ e2 < e @ e:
            par, e, lam = p2, e2, lam * 0.5
            if np.abs(stap).max() < 1e-7:
                break
        else:
            lam *= 4
            if lam > 1e12:
                break
    return par


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    naam = argv[0]
    vastnamen = []
    for a in argv[1:]:
        if a.startswith("vast="):
            vastnamen = a[5:].split(",")
    index = {"x": 0, "y": 1, "z": 2, "richting": 3, "helling": 4, "rol": 5, "brandpunt": 6,
             "schuif_x": 7, "schuif_y": 8, "vertekening": 9}
    with open(os.path.join(HIER, "gebouw.toml"), "rb") as fh:
        g = schaal(tomllib.load(fh))
    D = {d["naam"]: d for d in g["bouwdeel"]}
    N = punten(D)
    sp = next(s for s in g["standpunt"] if s["naam"] == naam)
    w, h = sp["beeld_px"]
    namen = [p[2] for p in sp["ijkpunten"]]
    px = np.array([[p[0], p[1]] for p in sp["ijkpunten"]], float)
    P = np.array([N[n] for n in namen], float)
    lijnen, peil = None, D["perronzijde"]["peil_z_m"]
    if "ijklijnen" in sp:
        lijnen = (np.array([[r[2], r[3], r[4] + peil] for r in sp["ijklijnen"]], float), np.array([r[:2] for r in sp["ijklijnen"]], float))
    for q in (px,) if lijnen is None else (px, lijnen[1]):
        q[:, 1] = h / 2 + (q[:, 1] - h / 2) / sp.get("hoogteschaal", 1.0)
    par0 = list(sp["positie_m"]) + [math.radians(a) for a in sp["kijk_graden"]] + [sp["brandpunt_mm"] * w / 36.0]
    par0 += list(sp.get("verschuiving", []))
    if "vertekening" in sp:
        if len(par0) == 7:
            par0 += [0.0, 0.0]
            vastnamen += ["schuif_x", "schuif_y"]
        par0.append(sp["vertekening"])
    par = los_op(par0, P, px, w, h, vast=[index[v] for v in vastnamen], lijnen=lijnen)
    uv, diepte = projecteer(par, P, w, h)
    afw = uv - px
    print(f"\nSTANDPUNT {naam}")
    print(f"positie_m = [{par[0]:.2f}, {par[1]:.2f}, {par[2]:.2f}]")
    print(f"kijk_graden = [{math.degrees(par[3]):.2f}, {math.degrees(par[4]):.2f}, {math.degrees(par[5]):.2f}]")
    print(f"brandpunt_mm = {par[6] * 36.0 / w:.2f}")
    if "verschuiving" in sp:
        print(f"verschuiving = [{par[7]:.4f}, {par[8]:.4f}]")
    if "vertekening" in sp:
        print(f"vertekening = {par[9]:.4f}")
    rms = math.sqrt((afw ** 2).sum(axis=1).mean())
    print(f"# afwijking: gemiddeld (rms) {rms:.1f} px van {w} px breed")
    grootste = 0
    for n, a, dd in zip(namen, afw, diepte):
        m = math.hypot(*a) * dd / par[6]
        grootste = max(grootste, m)
        print(f"#   {n:24s} dx {a[0]:+7.1f} px  dy {a[1]:+7.1f} px  = {m:.2f} m op {dd:.0f} m afstand")
    print(f"# grootste afwijking: {grootste:.2f} m")
    for r, a in zip(sp.get("ijklijnen", []), afstand(par, *lijnen, w, h) if lijnen else ()):
        print(f"#   lijn {r[5]:24s} x ca. {r[2]:6.1f}  {a:+7.1f} px")


if __name__ == "__main__":
    main()
