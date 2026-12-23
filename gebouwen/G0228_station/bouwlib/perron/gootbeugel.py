"""Lelievormige gootbeugel van gebogen strip: de beugel van de bovenvoorgoot van het hoofdperron en beugel C van het middenperron.

Beide bladen tekenen dezelfde beugel op 1:2 (959-3224-1 scan 07 en 959-3348-1 scan 10): 280 breed, op de bouten 185, de
bouten 85 uit elkaar. De omtrek staat in gebouw.toml bij het middenperron (beugel_c_*). Bij het hoofdperron is het deel boven
de bouten iets hoger en anders van vorm; dat staat bij de goot van de hoge kap.
"""
import math

from mathutils import Matrix

from .staal import Kader, met_gat, oppervlak, zet


def beugel(d, g, u=0.0):
    """Beugel op plek u. d: a = uit het hart van de rij, b = hoogte, c = langs het perron. g: de maten met beugel_c_*."""
    zij = [tuple(p) for p in g["beugel_c_m"]]
    dik = g["beugel_c_dik_m"]
    voor = [tuple(p) for p in g["beugel_c_voor_m"]]
    knik, laag = g["beugel_c_knik_m"]                     # daarboven de drie bladen, daaronder de drie lobben

    def c_op(h):
        for (c0, h0), (c1, h1) in zip(zij, zij[1:]):
            if h1 <= h <= h0:
                return c0 + (c1 - c0) * (h0 - h) / (h0 - h1)
        return zij[0][0] if h > zij[0][1] else zij[-1][0]

    def plat(pts, h0, h1):
        """Plat stuk tussen twee hoogten: de strip loopt daar vrijwel recht."""
        c0, c1 = c_op(h0), c_op(h1)
        f = lambda h: c0 + (c1 - c0) * (h - h0) / (h1 - h0)
        if oppervlak([(h, a) for a, h in pts]) < 0:
            pts = pts[::-1]
        for uit, keer in ((dik / 2, False), (-dik / 2, True)):
            om = [(f(h) + uit, h, u + a) for a, h in pts]
            d.vlak(om[::-1] if keer else om, "zink")

    def moer(a):
        """Zeskante moer met het eind van de bout, haaks op de strip en met een punt omhoog."""
        _, h, vlak, dik_m, r, uit = g["beugel_c_bout_m"]
        c = c_op(h) + dik / 2
        for (r, n, c0, c1) in ((vlak / math.sqrt(3), 6, c, c + dik_m), (r, 8, c + dik_m, c + uit)):
            om = [(h + r * math.cos(2 * math.pi * i / n), a + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
            d.vlak([(c1, *q) for q in om], "zink")
            for p, q in zip(om, om[1:] + om[:1]):
                d.vlak([(c0, *p), (c0, *q), (c1, *q), (c1, *p)], "zink")

    def krul(s):
        """Zijlob: een strip die onderaan naar voren oprolt en daarbij dunner en smaller wordt; s = kant."""
        st = g["beugel_c_krul_m"]
        rails = []
        for i, (c, h, buiten, binnen, t) in enumerate(st):
            (c0, h0), (c1, h1) = st[max(i - 1, 0)][:2], st[min(i + 1, len(st) - 1)][:2]
            m = math.hypot(c1 - c0, h1 - h0) * 2 / t
            n = ((h0 - h1) / m, (c1 - c0) / m)            # van de achterkant naar de voorkant van de strip
            lo, hi = sorted((u + s * buiten, u + s * binnen))
            rails.append([(c + n[0], h + n[1], lo), (c + n[0], h + n[1], hi), (c - n[0], h - n[1], hi), (c - n[0], h - n[1], lo)])
        for p, q in zip(rails, rails[1:]):
            for i in range(4):
                d.vlak([p[i], p[(i + 1) % 4], q[(i + 1) % 4], q[i]], "zink")
        d.vlak(rails[-1], "zink")

    boven = [p for p in voor if p[1] >= knik]
    plat(boven + [(-a, h) for a, h in boven[::-1] if a > 1e-6], knik, voor[0][1])
    # het midden: banden tussen de knikken van de omtrek en die van de strip
    rest = [p for p in voor if p[1] <= knik]
    breedte = lambda h: next(a0 + (a1 - a0) * (h0 - h) / (h0 - h1) if h0 > h1 else a0 for (a0, h0), (a1, h1) in zip(rest, rest[1:]) if h1 <= h <= h0)
    hs = sorted({h for _, h in rest if h >= laag} | {h for _, h in zij if laag < h < knik} | {laag}, reverse=True)
    for h0, h1 in zip(hs, hs[1:]):
        b0, b1 = breedte(h0 - 1e-7), breedte(h1 + 1e-7)
        plat([(b0, h0), (b1, h1), (-b1, h1), (-b0, h0)], h0, h1)
    # drie lobben, met een inkeping ertussen
    mid = [tuple(p) for p in g["beugel_c_midden_m"]]
    keep = mid[0][1]                                      # bovenkant van de inkeping
    band = [(breedte(laag), laag), (g["beugel_c_krul_m"][0][2], keep), (mid[0][0], keep), (mid[0][0], laag)]
    plat(band, laag, keep)
    plat([(-a, h) for a, h in band[::-1]], laag, keep)
    mid = [(mid[0][0], laag)] + mid
    eind = mid[-1][1]
    plat(met_gat(mid + [(-a, h) for a, h in mid[::-1] if a > 1e-6], (0, g["beugel_c_gat_m"][0]), g["beugel_c_gat_m"][1], 12), laag, eind)
    for s in (-1, 1):
        krul(s)
        moer(u + s * g["beugel_c_bout_m"][0])


def _maten(g, m):
    """De maten van beugel C, verschoven naar de goot van het hoofdperron en boven de bouten gerekt."""
    bout, top = g["beugel_c_bout_m"][1], max(h for _, h in g["beugel_c_voor_m"])
    rek = m["boven_bout_m"] / (top - bout)
    H = lambda h: m["bout_z_m"] + (h - bout) * (rek if h > bout else 1.0)
    uit = {k: v for k, v in g.items() if k.startswith("beugel_c")}
    uit["beugel_c_m"] = [[c + m["verschuif_m"], H(h)] for c, h in g["beugel_c_m"]]
    uit["beugel_c_krul_m"] = [[c + m["verschuif_m"], m["bout_z_m"] + h, *rest] for c, h, *rest in m["krul_m"]]
    uit["beugel_c_midden_m"] = [[a, H(h)] for a, h in g["beugel_c_midden_m"]]
    onder = [[a, H(h)] for a, h in g["beugel_c_voor_m"] if h < bout + m["voor_m"][-1][1] - 0.01]
    uit["beugel_c_voor_m"] = [[a, m["bout_z_m"] + h] for a, h in m["voor_m"]] + onder
    uit["beugel_c_knik_m"] = [m["bout_z_m"] + m["knik_m"], H(g["beugel_c_knik_m"][1])]
    uit["beugel_c_gat_m"] = [H(g["beugel_c_gat_m"][0]), g["beugel_c_gat_m"][1]]
    uit["beugel_c_bout_m"] = [g["beugel_c_bout_m"][0], H(bout), *g["beugel_c_bout_m"][2:]]
    return uit


def bovenvoorgoot(B, lig):
    """De 57 beugels langs de goot van de hoge kap aan de spoorkant."""
    m = lig.kap["goot"]["beugel"]
    B.vorm("gootbeugel")
    d = Kader(B, (0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0))
    g = _maten(lig.kappen["middenperron"]["goot"], m)
    beugel(d, g)
    # stoel op de koker: een plaat haaks op de goot met twee hoekstalen achter de strip
    c0, c1 = m["stoel_c_m"]
    onder, boven, aan_koker = m["stoel_z_m"]
    half, dik = m["stoel_half_m"], m["stoel_dik_m"]
    d.plaat([(c0, onder), (c1, onder), (c1, boven), (c0, aan_koker)], -dik / 2, dik / 2, "gietijzer")
    for s in (-1, 1):
        d.doos(c1 - dik, c1, onder, boven, s * dik / 2, s * half, "gietijzer")
    midden = (lig.x0 + lig.x1) / 2
    for i in range(m["aantal"]):
        x = midden + (i - (m["aantal"] - 1) / 2) * m["steek_m"]
        zet(B, f"perronzijde.gootbeugel_{i + 1:02d}", "gootbeugel", Matrix.Translation((x, lig.y_rij1, lig.peil)))
