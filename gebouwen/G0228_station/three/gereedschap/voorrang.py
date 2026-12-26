"""Legt vast welk stukje van het model bovenop hoort als twee vlakken op dezelfde plek liggen.

    python3 voorrang.py <map van licht_vorm.mjs> <uitvoermap van Blender>     (Python met numpy, zoals die in Blender)

Twee vlakken op precies dezelfde plek flikkeren door elkaar. De kijker tekent er dan een iets dichterbij (voor in shaders.js). Het kleinste
materiaal hoort bovenop: een plint op de muur, een naad op het zink. Dat geldt alleen op die plek: gaat een heel materiaal naar voren, dan
verdwijnt elders wat er een millimeter bovenop ligt, zoals de voegen op de ronde hoeksteen van de perrondeuren (26-12-2026: 72 m2 details).
Wat bovenop een stukje ligt dat naar voren gaat, gaat daarom mee.

In: vorm.bin en vorm.json, en dubbel.bin van het lichtprogramma (alle plekken waar twee vlakken minder dan 5 mm van elkaar liggen).
Uit: <uitvoermap>/licht/voor_<groep>.bin, per driehoek het aantal stappen van 0,5 mm naar voren.
Met KIJK=1 ervoor laat het de paren zien waar de meeste stappen nodig waren."""
import json
import os
import sys

import numpy as np

STAP = 0.5                       # mm: een stap naar voren
ZELFDE = 0.25                    # mm: dichter bij elkaar is hetzelfde vlak; de kleinste bewuste afstand in het model is 0,5
LOS = 1.0                        # mm: zoveel moeten vlakken op dezelfde plek uit elkaar
KIER = 0.5                       # mm: zoveel moet er van een bewuste afstand overblijven
VAK = 2.0                        # m: een stukje is hoogstens zo groot, dan blijft de voorrang op de plek zelf
HOOGST = 8                       # stappen


def lapjes(P, I):
    """Deelt driehoeken op in vlakke stukjes: samenhangend, en binnen een vak van VAK."""
    q = np.round(P * 1e5).astype(np.int64)
    sleutel = (q[:, 0] * 73856093) ^ (q[:, 1] * 19349663 << 7) ^ (q[:, 2] * 83492791 << 14)
    w = np.unique(sleutel, return_inverse=True)[1].reshape(-1)[I]
    T = P[I].astype(np.float64)
    n = np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1), 1e-12)[:, None]
    t = len(I)
    a, b = w[:, [0, 1, 2]].T.reshape(-1), w[:, [1, 2, 0]].T.reshape(-1)
    rand = np.minimum(a, b) * (w.max() + 1) + np.maximum(a, b)
    rij = np.argsort(rand, kind="stable")
    zelfde = rand[rij][1:] == rand[rij][:-1]
    i, j = rij[:-1][zelfde] % t, rij[1:][zelfde] % t
    plat = (n[i] * n[j]).sum(1) > 0.99996                 # een halve graad
    i, j, lap = i[plat], j[plat], np.arange(t)
    while True:
        x, y = lap[i], lap[j]
        m = x != y
        if not m.any():
            break
        baas = np.arange(t)
        np.minimum.at(baas, np.maximum(x, y)[m], np.minimum(x, y)[m])
        while (baas[baas] != baas).any():
            baas = baas[baas]
        lap = baas[lap]
    vak = np.floor(T.mean(1) / VAK).astype(np.int64) + 512
    return np.unique(((lap * 1024 + vak[:, 0]) * 1024 + vak[:, 1]) * 1024 + vak[:, 2], return_inverse=True)[1].reshape(-1)


def voorrang(LICHT):
    """Per groep het aantal stappen naar voren per driehoek, voor de groepen waar dat ergens nodig is."""
    G = sorted(json.load(open(os.path.join(LICHT, "vorm.json")))["groepen"], key=lambda g: g["soort"] == "glas")      # het lichtprogramma zet glas achteraan
    d = np.memmap(os.path.join(LICHT, "vorm.bin"), np.uint8, "r")
    H = np.fromfile(os.path.join(LICHT, "dubbel.bin"), np.dtype([("drie", "<u4"), ("ander", "<u4"), ("d", "<f4"), ("zicht", "<u4"), ("opp", "<f4"), ("p", "<f4", 3)]))
    eerste = np.concatenate([[0], np.cumsum([g["ni"] // 3 for g in G])])
    van, naar = (np.searchsorted(eerste, H[k], side="right") - 1 for k in ("drie", "ander"))
    maat, glas = np.array([g["opp"] for g in G]), np.array([g["soort"] == "glas" for g in G])

    lap, som = np.full(eerste[-1], -1, dtype=np.int64), 0
    for g in np.union1d(van, naar):
        r = G[g]
        P = np.frombuffer(d, "<f4", r["nv"] * 3, r["pos"]).reshape(-1, 3)
        k = lapjes(P, np.frombuffer(d, "<u4", r["ni"], r["idx"]).reshape(-1, 3))
        lap[eerste[g]:eerste[g + 1]] = k + som
        som += k.max() + 1

    # per paar stukjes: welk hoort bovenop, en hoeveel stappen moet het daarvoor minstens meer naar voren dan het andere
    x, y, mm = lap[H["drie"]], lap[H["ander"]], H["d"].astype(np.float64) * 1000          # mm > 0: x ligt boven y
    goed = (x != y) & ((np.abs(mm) >= ZELFDE) | ((van != naar) & ~glas[van] & ~glas[naar] & (H["zicht"] > 0)))
    x, y, mm, opp, van, naar = x[goed], y[goed], mm[goed], H["opp"][goed].astype(np.float64), van[goed], naar[goed]
    om = x > y
    x, y, van, naar, mm = np.where(om, y, x), np.where(om, x, y), np.where(om, naar, van), np.where(om, van, naar), np.where(om, -mm, mm)
    _, een, paar = np.unique(x * som + y, return_index=True, return_inverse=True)
    paar = paar.reshape(-1)
    n, m2 = len(een), np.bincount(paar, opp)
    midden, hoog, laag = np.bincount(paar, opp * mm) / m2, np.full(n, -np.inf), np.full(n, np.inf)
    np.maximum.at(hoog, paar, mm)
    np.minimum.at(laag, paar, mm)
    a, b = van[een], naar[een]
    boven = np.where(np.abs(midden) < ZELFDE / 2, (maat[a] < maat[b]) | ((maat[a] == maat[b]) & (a < b)), midden > 0)
    top, onder = np.where(boven, x[een], y[een]), np.where(boven, y[een], x[een])
    ver = np.where(boven, laag, -hoog)                    # waar het bovenste stukje het laagst ligt
    nodig = np.where(ver < ZELFDE, np.ceil((LOS - ver) / STAP - 1e-3), np.where(ver < KIER, 1, -np.floor((ver - KIER) / STAP + 1e-3)))
    nodig = np.where((ver < ZELFDE) & (hoog - laag > 2 * ZELFDE), -99, nodig).astype(np.int64)       # ze snijden elkaar schuin: dan is het goed zoals het is
    s = np.zeros(som, dtype=np.int64)
    for ronde in range(60):
        oud = s.copy()
        np.maximum.at(s, top, np.minimum(s[onder] + nodig, HOOGST))
        if (s == oud).all():
            break
    mis = s[top] < s[onder] + nodig
    print(f"voorrang: {n} paren stukjes, {m2[(ver < ZELFDE) & (nodig > 0)].sum() / 2:.1f} m2 in hetzelfde vlak; klaar na {ronde + 1} rondes, {m2[mis].sum() / 2:.3f} m2 niet op te lossen")
    if os.environ.get("KIJK"):
        for i in np.argsort(-m2 * (s[top] > 3))[:40]:
            j = np.flatnonzero(paar == i)[0]
            t, o = (a[i], b[i]) if boven[i] else (b[i], a[i])
            print(f"  {G[t]['naam']} ({s[top[i]]}) op {G[o]['naam']} ({s[onder[i]]}): nodig {nodig[i]}, midden {midden[i]:.2f} laagst {ver[i]:.2f} mm, {m2[i] * 1e4 / 2:.0f} cm2, bij {np.round(H['p'][np.flatnonzero(goed)[j]], 2)}{'  MIS' if mis[i] else ''}")
    uit = {}
    for g in np.union1d(van, naar):
        v = s[lap[eerste[g]:eerste[g + 1]]].astype(np.uint8)
        if v.any():
            uit[G[g]["naam"]] = v
    return uit


if __name__ == "__main__":
    LICHT, NAAR = sys.argv[1], os.path.join(sys.argv[2], "licht")
    os.makedirs(NAAR, exist_ok=True)
    for f in os.listdir(NAAR):
        if f.startswith("voor_"):
            os.remove(os.path.join(NAAR, f))
    uit = voorrang(LICHT)
    for naam, v in uit.items():
        v.tofile(os.path.join(NAAR, f"voor_{naam}.bin"))
    tel = [(naam, {int(k): int((v == k).sum()) for k in np.unique(v) if k}) for naam, v in uit.items()]
    print(f"{len(tel)} groepen, {sum(len(t) for _, t in tel)} keer een deel naar voren, samen {sum(sum(t.values()) for _, t in tel)} driehoeken")
    for naam, t in sorted(tel, key=lambda q: -sum(q[1].values()))[:12]:
        print(f"  {naam}: {t}")
