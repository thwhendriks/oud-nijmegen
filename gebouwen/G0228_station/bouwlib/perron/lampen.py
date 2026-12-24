"""Lampen onder de hoge kap (C1.7): dezelfde booglamp als in de stationshal.

De lamp zelf komt uit interieur_bogen.lamplichaam, met de maten van [lampen] in interieur.toml. Plaats, hoogte en de kabels staan in
[bouwdeel.kappen.lamp] in gebouw.toml, teruggerekend uit HUA 154648 (1918-1923) met de geijkte camera.
"""
import math

from mathutils import Matrix, Vector

from ..interieur_bogen import draai, lamplichaam, lampmaten, porselein, wiel
from ..interieur_detail import buis, polijst, vloeiend
from .ligging import Ligging
from .staal import zet

WEB = {"opaal": "lamp"}                     # het webmodel kent alleen de gewone stoffen


def bouw(B, D):
    lig = Ligging(D)
    p = lig.kap.get("lamp")
    if B.detail < 1 or not p:
        return
    m, sp, web = lampmaten(), lig.kap["spant"], getattr(B, "web", False)
    blok = m["blok_m"] - m["bol_hart_m"]
    B.vorm("lamp")
    begin = B.merk()
    _licht(B, m) if web else _lamp(B, m, p, blok)
    B.v[begin:] = [(WEB.get(mat, "gietijzer") if web else "lamp_" + mat, pts) for mat, pts in B.v[begin:]]
    B.kies("perronzijde")
    as_y = lig.y_gevel + lig.kap["as_oost_uit_gevel_m"] + sp["halve_overspanning_m"]
    straal = sp["boog_straal_as_m"] - sp["hoogte_m"] / 2            # onderkant van het spant
    uit = p["naast_spant_m"]
    for i, (x, y, h) in enumerate(p["plaats_m"]):
        zet(B, f"perronzijde.lamp_{i + 1:02d}", "lamp", Matrix.Translation((x + uit, y, lig.z(h))))
        B.kies("perronzijde")
        top = lig.z(sp["boog_middelpunt_z_m"] + math.sqrt(straal ** 2 - (y - as_y) ** 2))
        onder = lig.z(h) + (m["bus_m"][1] - m["bol_hart_m"] if web else blok)
        B.staaf("gietijzer", (x + uit, y, onder), (x + uit, y, top), p["draad_m"] / 2, 3 if web else 6)
        if not web:                                                  # haak onder de binnenflens
            B.staaf("gietijzer", (x, y, top - 0.012), (x + uit + 0.01, y, top - 0.012), 0.012, 6)
    if not web:
        B.na_objecten.append(lambda objs: polijst(objs["perronzijde.lamp_01"].data))


def _lamp(B, m, p, blok):
    """De lamp uit de hal om het hart van de bol, met het blok van de hijslijn en de twee kabels."""
    nul = m["bol_hart_m"]

    def punt(dx, dy, h):
        return dx, dy, h - nul

    def draaiwerk(mat, reeks, n, dy=0):
        draai(B, 0, dy, -nul, [(h, r, mat) for h, r in reeks], n)

    def isolator(dy, h, dx=0):
        porselein(B, dx, dy, h - nul)

    lamplichaam(B, m, punt, draaiwerk, isolator)
    wiel(B, "ijzer", (0, 0, blok), 0.045, 0.014)
    for kabel in p["kabels_m"]:
        buis(B, "ijzer", vloeiend([Vector(q) for q in kabel], 3), 0.0045, 4)


def _licht(B, m):
    """Webmodel: bol, rand en bus."""
    r, rand, bus = m["bol_m"] / 2, m["rand_m"] / 2, m["bus_dikte_m"] / 2
    h, top = m["rand_hoogte_m"] - m["bol_hart_m"], m["bus_m"][1] - m["bol_hart_m"]
    bol = [(r * math.sin(t), r * math.cos(t), "opaal") for t in (-1.55, -0.8, 0.0, 0.8, 1.10)]
    draai(B, 0, 0, 0, bol, 8)
    draai(B, 0, 0, 0, [(h - 0.004, 0.09, "ijzer"), (h, rand, "ijzer"), (h + 0.03, bus, "ijzer"), (top, bus, "ijzer"), (top, 0, "ijzer")], 8)
