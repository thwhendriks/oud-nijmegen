"""Lampen in de hal onder de hoge kap (C1.7).

Maten: [bouwdeel.kappen.lamp] in gebouw.toml, teruggerekend uit HUA 154648 (1918-1923) en RAN F65728 (1894) met de geijkte
camera's. Op de tekeningen staat geen verlichting. Een lamp is een draaivorm: een huis, een schijf en een bol van melkglas,
aan een draad uit het spant. Met soort = "kap" komt er de vlakke geëmailleerde kap van RAN GN166 (februari 1944) aan een stang.
"""
import math

from mathutils import Matrix, Vector

from .ligging import Ligging
from .staal import zet


def bouw(B, D):
    lig = Ligging(D)
    m = lig.kap.get("lamp")
    if B.detail < 1 or not m:
        return
    sp, web = lig.kap["spant"], getattr(B, "web", False)
    soort = m[m["soort"]]
    n = 8 if web else (32 if B.detail >= 2 else 16)
    B.vorm("lamp")
    for deel in soort["delen"]:
        if not (web and deel.get("klein")):
            _draai(B, deel["mat"], deel["web"] if web and "web" in deel else deel["rz"], n, deel.get("open", False))
    B.kies("perronzijde")
    as_y = lig.y_gevel + lig.kap["as_oost_uit_gevel_m"] + sp["halve_overspanning_m"]
    straal = sp["boog_straal_as_m"] - sp["hoogte_m"] / 2            # onderkant van het spant
    uit = m["naast_spant_m"]
    for i, (x, y, h) in enumerate(m["plaats_m"]):
        zet(B, f"perronzijde.lamp_{i + 1:02d}", "lamp", Matrix.Translation((x + uit, y, lig.z(h))))
        B.kies("perronzijde")
        top = lig.z(sp["boog_middelpunt_z_m"] + math.sqrt(straal ** 2 - (y - as_y) ** 2))
        B.staaf("gietijzer", (x + uit, y, lig.z(h + soort["top_m"])), (x + uit, y, top), soort["draad_m"] / 2, 3 if web else 6)
        if not web:                                                  # haak onder de binnenflens
            B.staaf("gietijzer", (x, y, top - 0.012), (x + uit + 0.01, y, top - 0.012), 0.012, 6)


def _draai(B, mat, rz, n, open_):
    """Draaivorm om de z-as uit punten (r, z) van boven naar beneden. open_: ook de binnenkant tekenen (een kap zonder bodem)."""
    hoek = [2 * math.pi * k / n for k in range(n)]
    ring = lambda r, z: [Vector((r * math.cos(a), r * math.sin(a), z)) for a in hoek]
    for (r0, z0), (r1, z1) in zip(rz, rz[1:]):
        P, Q = ring(r0, z0), ring(r1, z1)
        for i in range(n):
            j = (i + 1) % n
            v = [P[i], Q[i], Q[j], P[j]] if r0 and r1 else ([P[i], Q[i], Q[j]] if r1 else [P[i], Q[i], P[j]])
            B.vlak(mat, v)
            if open_:
                B.vlak(mat, [p - Vector((0, 0, 0.003)) for p in v[::-1]])
