"""E3. Noordeiland en bebouwing."""
import math
import random

import bpy
from mathutils import Vector

from ..geo import Stelsel
from ..materialen import _basis, _ruis, effen
from .plein import _eiland, _lijn


def _groen(naam, donker, licht, grof, fijn, relief):
    """Gras, blad of grond in twee tinten met reliëf, gelijk aan de plantsoenen van E2."""
    if naam in bpy.data.materials:
        return
    m, k, b = _basis(naam)
    plek = k.n("ShaderNodeNewGeometry").outputs["Position"]
    f = k.math("ADD", k.math("MULTIPLY", k.ramp(_ruis(k, plek, grof, 3.0), 0.3, 0.7), 0.45),
               k.math("MULTIPLY", k.ramp(_ruis(k, plek, fijn, 4.0, 0.65), 0.35, 0.7), 0.55))
    k.nt.links.new(k.mix(f, donker, licht), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.9
    b.inputs["Specular IOR Level"].default_value = 0.15
    bult = k.n("ShaderNodeBump", ins={"Strength": 1.0, "Distance": relief, "Height": _ruis(k, plek, fijn, 4.0, 0.65)})
    k.nt.links.new(bult.outputs["Normal"], b.inputs["Normal"])
    m.diffuse_color = licht


def _materialen():
    """Kleuren zijn keuzes: alle bronnen zijn zwart-wit."""
    _groen("noord_gras", (0.017, 0.031, 0.009, 1), (0.056, 0.078, 0.025, 1), 0.33, 42.0, 0.008)
    _groen("noord_grond", (0.19, 0.165, 0.125, 1), (0.33, 0.295, 0.23, 1), 0.8, 30.0, 0.01)
    _groen("noord_loof", (0.007, 0.013, 0.005, 1), (0.046, 0.066, 0.022, 1), 0.9, 4.5, 0.35)
    _groen("noord_naald", (0.005, 0.010, 0.006, 1), (0.020, 0.036, 0.018, 1), 1.5, 8.0, 0.12)
    if "venster_wit" not in bpy.data.materials:
        effen("venster_wit", (0.60, 0.59, 0.53, 1), 0.35)
    if "dakleer" not in bpy.data.materials:        # bitumen met een korrel en vage vlekken
        _groen("dakleer", (0.058, 0.055, 0.050, 1), (0.112, 0.105, 0.094, 1), 0.6, 85.0, 0.003)
        bpy.data.materials["dakleer"].diffuse_color = (0.085, 0.080, 0.072, 1)


# ------------------------------------------------------------- beplanting

def _klont(B, materiaal, x, y, z, straal, hoogte, vorm, seg, lagen, ruis):
    """Gesloten vorm uit ringen. Dezelfde plek geeft bij elke bouw dezelfde vorm."""
    r = random.Random(f"{x:.2f} {y:.2f} {z:.2f}")
    ringen = []
    for i in range(lagen + 1):
        t = (1 - math.cos(math.pi * i / lagen)) / 2 if vorm == "bol" else i / lagen
        s = max(0.3 * (i == 0), (4 * t * (1 - t)) ** 0.5) if vorm == "bol" else (1 - t) ** 0.8 * (1.0 if i else 0.75)
        ringen.append([Vector((x + straal * s * (1 + ruis * r.uniform(-1, 1)) * math.cos(a), y + straal * s * (1 + ruis * r.uniform(-1, 1)) * math.sin(a), z + hoogte * t))
                       for a in (2 * math.pi * (k + 0.5 * (i % 2)) / seg for k in range(seg))])
    for i, (a, b) in enumerate(zip(ringen, ringen[1:])):
        for k in range(seg):
            j = (k + 1) % seg
            for vlak in (((a[k], a[j], b[j]), (a[k], b[j], b[k])) if i % 2 else ((a[k], a[j], b[k]), (a[j], b[j], b[k]))):
                if (vlak[1] - vlak[0]).cross(vlak[2] - vlak[0]).length > 1e-6:
                    B.vlak(materiaal, vlak)


def _plant(B, modellen, soort, tekenen, x, y, z, h, r):
    """Tekent een lichte plant. Met de plantmodellen van E2 (bomen.py) komt in de renderscène op deze plek een model;
    de lichte plant staat dan in het bouwdeel "beplanting", dat daar uit beeld gaat. In het webmodel hoort hij bij de stoffering."""
    terug = B.v
    if modellen:
        B.plantplekken = getattr(B, "plantplekken", [])
        B.plantplekken.append((soort, x, y, z, h, r))
        B.kies("stoffering" if getattr(B, "web", False) else "beplanting")
    tekenen(B, x, y, z, h, r)
    B.v = terug


def _conifeer(B, x, y, z, h, r):
    groot = r > 1
    _klont(B, "noord_naald", x, y, z, r, h, "kegel", 12 if groot else 6, 7 if groot else 3, 0.12)


def _struik(B, x, y, z, h, r):
    _klont(B, "noord_loof", x, y, z - 0.2 * h, r, 1.2 * h, "bol", 8, 4, 0.15)


def _boom(B, x, y, z, h, r):
    B.paal("stam", x, y, z, z + 0.45 * h, 0.16, 6)
    _klont(B, "noord_loof", x, y, z + 0.16 * h, 0.85 * r, 0.84 * h, "bol", 11, 7, 0.13)
    for i in range(3):
        a = 0.6 + 2 * math.pi * i / 3
        _klont(B, "noord_loof", x + 0.45 * r * math.cos(a), y + 0.45 * r * math.sin(a), z + (0.10 + 0.05 * i) * h, 0.58 * r, 0.6 * h, "bol", 9, 5, 0.15)


# ------------------------------------------------------------- paviljoen

def _wand(B, p, q, z, top, d, vensters):
    """Houten wand van p naar q (links naar rechts, van buiten gezien) op een stenen plint."""
    p, q = Vector((*p, 0)), Vector((*q, 0))
    st = Stelsel(p, (q - p).cross(Vector((0, 0, 1))))
    lengte = (q - p).length
    B.sdoos(st, "baksteen", 0, lengte, z, d["plint_m"], -0.06, 0.05)
    B.vlak("houtwerk", [st.p(0, z), st.p(lengte, z), st.p(lengte, top), st.p(0, top)])
    if not vensters or B.detail == 0:
        for u0, u1, _ in vensters:
            B.vlak("venster_wit", [st.p(u, h, 0.02) for u, h in ((u0, d["venster_onder_m"]), (u1, d["venster_onder_m"]), (u1, d["venster_boven_m"]), (u0, d["venster_boven_m"]))])
        return

    def ruit(u0, u1, z0, z1):
        B.vlak("venster_wit", [st.p(u0, z0, 0.015), st.p(u1, z0, 0.015), st.p(u1, z1, 0.015), st.p(u0, z1, 0.015)])
        for a, b, c, e in ((u0 - 0.07, u1 + 0.07, z0 - 0.07, z0), (u0 - 0.07, u1 + 0.07, z1, z1 + 0.07), (u0 - 0.07, u0, z0, z1), (u1, u1 + 0.07, z0, z1)):
            B.sdoos(st, "houtwerk", a, b, c, e, 0, 0.05)

    z0, z1 = d["venster_onder_m"], d["venster_boven_m"]
    for u0, u1, soort in vensters:
        if soort == "hoog":
            ruit(u0, u1, z0, z1)
            continue
        ruit(u0, u1, z0, d["etalage_boven_m"])
        ruit(u0, u1, d["ruitjes_onder_m"], z1)
        n = 6
        for k in range(1, n):
            u = u0 + (u1 - u0) * k / n
            B.sdoos(st, "houtwerk", u - 0.045, u + 0.045, d["ruitjes_onder_m"], z1, 0, 0.045)
    # Stijlen op de hoeken en tussen de vensters.
    randen = [0.0, *(u for v in vensters for u in v[:2]), lengte]
    for a, b in zip(randen[::2], randen[1::2]):
        if b - a < 1.0:
            m = (a + b) / 2
            B.sdoos(st, "houtwerk", m - 0.06, m + 0.06, d["plint_m"], top, 0, 0.075)


def _schilddak(B, x0, x1, y0, y1, goot, nok, schild, o):
    """Schilddak met de nok langs Y, een witte goot en een vlakke onderkant."""
    m = (x0 + x1) / 2
    x0, x1, y0, y1 = x0 - o, x1 + o, y0 - o, y1 + o
    a, b = (m, y0 + schild + o, nok), (m, y1 - schild - o, nok)
    c = [(x0, y0, goot), (x1, y0, goot), (x1, y1, goot), (x0, y1, goot)]
    for vlak in ([c[0], c[1], a], [c[1], c[2], b, a], [c[2], c[3], b], [c[3], c[0], a, b]):
        B.vlak("dakpan", vlak)
    B.vlak("houtwerk", [(p[0], p[1], goot - 0.14) for p in c[::-1]])
    for p, q in zip(c, c[1:] + c[:1]):
        B.vlak("paal_wit", [(*p[:2], goot - 0.14), (*q[:2], goot - 0.14), (*q[:2], goot + 0.02), (*p[:2], goot + 0.02)])
    return a, b


def _platdak(B, x0, x1, y0, y1, top, boei, dak, zijkant="paal_wit"):
    """Plat dak met een witte daklijst aan de pleinkant; zijkant is het materiaal van de drie andere kanten."""
    c = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    B.vlak(dak, [(*p, top) for p in c])
    B.vlak("houtwerk_licht", [(*p, top - boei) for p in c[::-1]])
    for i, (p, q) in enumerate(zip(c, c[1:] + c[:1])):
        B.vlak(zijkant if i else "paal_wit", [(*p, top - boei), (*q, top - boei), (*q, top), (*p, top)])


def _paviljoen(B, d, z):
    x0, x1, y0, y1 = d["vleugel_m"]
    goot = d["goot_m"]
    _wand(B, (x0, y1), (x0, y0), z, goot, d, d["vensters_voor"])
    _wand(B, (x0, y0), (x1, y0), z, goot, d, d["vensters_kop"])
    _wand(B, (x1, y0), (x1, y1), z, goot, d, [])
    _wand(B, (x1, y1), (x0, y1), z, goot, d, [])
    for nok in _schilddak(B, x0, x1, y0, y1, goot, d["nok_m"], d["schild_m"], d["overstek_m"]):
        B.paal("paal_wit", nok[0], nok[1], nok[2] - 0.12, nok[2] + 0.12, 0.26, 8, r1=0.09)
        B.paal("paal_wit", nok[0], nok[1], nok[2] + 0.1, nok[2] + d["pijp_hoogte_m"], 0.09, 8)

    ax0, ax1, ay0, ay1 = d["achterbouw_m"]
    dak, (opzij, voor) = d["achterbouw_dak_m"], d["achterbouw_overstek_m"]
    _wand(B, (ax0, ay0), (ax1, ay0), z, dak - 0.1, d, d["vensters_achterbouw"])
    _wand(B, (ax1, ay0), (ax1, ay1), z, dak - 0.1, d, [])
    _wand(B, (ax1, ay1), (ax0, ay1), z, dak - 0.1, d, [])
    # Het platte dak loopt door tot het achterste dakvlak van de vleugel.
    helling = (d["nok_m"] - goot) / ((x1 - x0) / 2 + d["overstek_m"])
    _platdak(B, x1 + d["overstek_m"] - (dak - goot) / helling, ax1 + opzij, ay0 - voor, ay1, dak, d["achterbouw_boei_m"], "dakleer", "houtwerk")

    # Portiek: twee penanten, een donkere nis en een plat dak met naambord. De tekst op het bord is niet te lezen.
    px, sprong = x0, d["portiek_sprong_m"]
    for a, b in d["portiek_y_m"]:
        B.doos("baksteen", px - sprong, a, z, px + 0.02, b, goot)
    a, b = d["portiek_y_m"][1][1], d["portiek_y_m"][0][0]
    B.vlak("roet", [(px - 0.02, b, z), (px - 0.02, a, z), (px - 0.02, a, goot), (px - 0.02, b, goot)])
    qx0, qx1, qy0, qy1, top = d["portiek_dak_m"]
    bord = d["bord_hoogte_m"]
    _platdak(B, qx0, qx1, qy0, qy1, top, bord, "dakleer")
    B.vlak("houtwerk", [(x, y, goot) for x, y in ((qx0, qy1), (qx1, qy1), (qx1, qy0), (qx0, qy0))])
    B.doos("houtwerk", qx0 + 0.1, qy0 + 0.1, goot, qx1 - 0.1, qy1 - 0.1, top - bord)
    if B.detail:
        for h in (0.33, 0.67):
            B.doos("houtwerk", qx0 - 0.01, qy0 + 0.15, top - bord * h - 0.05, qx0 + 0.02, qy1 - 0.15, top - bord * h + 0.05)


def _hokje(B, d, z):
    x0, x1, y0, y1 = d["hokje_m"]
    h, o = d["hokje_hoogte_m"], d["hokje_overstek_m"]
    B.doos("paal_wit", x0, y0, z, x1, y1, h - 0.1)
    _platdak(B, x0 - o, x1 + o, y0 - o, y1 + o, h, 0.14, "paal_wit")
    B.doos("houtwerk", x0 + 0.95, y0 - 0.02, z, x0 + 1.3, y0 + 0.1, h - 0.14)
    B.doos("houtwerk", x0 + 2.2, y0 - 0.02, z, x1 - 0.1, y0 + 0.1, h - 0.14)


def bouw_noordeiland(B, o):
    d = o["noordeiland"]
    _materialen()
    stoep = o["plein_voorplein"]["hoogte_m"]
    gras = stoep + d["gras_boven_stoep_m"]
    _eiland(B, d["band_m"], o["stoepen"]["bandbreedte_m"], stoep)
    for hoeken in d["gazons_m"]:
        a, b = hoeken[-1], hoeken[0]
        naad = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0)
        lijn = _lijn([naad, *hoeken, naad])[:-1]
        B.vlak("noord_gras", [(*p, gras) for p in lijn])
        for p, q in zip(lijn, [*lijn[1:], lijn[0]]):
            B.vlak("noord_gras", [(*p, stoep), (*q, stoep), (*q, gras), (*p, gras)])
    _paviljoen(B, d["paviljoen"], stoep)
    _hokje(B, d["paviljoen"], stoep)
    hoeken = d["grond_m"]
    naad = (*((p + q) / 2 for p, q in zip(hoeken[0][:2], hoeken[-1][:2])), 0)
    B.vlak("noord_grond", [(*p, stoep + 0.01) for p in _lijn([naad, *hoeken, naad])[:-1]])

    x, y, h, r = d["boom_m"]
    B.vlak("noord_grond", [(x + d["boomspiegel_m"] * math.cos(a), y + d["boomspiegel_m"] * math.sin(a), stoep + 0.01) for a in (math.pi * k / 8 for k in range(16))])
    modellen = "struiksoorten" in o
    _plant(B, modellen, "noordeiland", _boom, x, y, stoep, h, r)
    for soort, tekenen, plekken in (("wintergroen", _struik, [d["struik_m"]]), ("conifeer_breed", _conifeer, [d["conifeer_m"]]), ("conifeer_slank", _conifeer, d["coniferen_m"])):
        for x, y, h, r in plekken:
            _plant(B, modellen, soort, tekenen, x, y, gras if soort == "conifeer_breed" else stoep, h, r)
