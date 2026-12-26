"""E6. Aansluitende straten en rooilijnen.

De keien van de rijbaan liggen al in plein.py. Hier komen per bouwblok de band, het trottoir
en de rooilijn. Achter de rooilijn ligt kaal terrein, omdat de bebouwing bij andere gebouwen hoort.
"""
import math

import bpy
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, intersect_point_line, intersect_point_tri_2d

from .plantsoenen import _groen
from .plein import _band, _dek, _eiland, _lijn, _opstand


def _op_modelrand(p, q, o):
    """Ligt deze zijde op de buitenrand van het model? Daar is geen opstand nodig."""
    return (any(abs(p.x - o[k]) < 0.01 and abs(q.x - o[k]) < 0.01 for k in ("plein_x_links_m", "plein_x_rechts_m"))
            or (abs(p.y - o["plein_y_voor_m"]) < 0.01 and abs(q.y - o["plein_y_voor_m"]) < 0.01))


def _afstand(p, lijn):
    """Afstand van p tot een open lijn."""
    uit = []
    for a, b in zip(lijn, lijn[1:]):
        q, t = intersect_point_line(p, a, b)
        uit.append((p - (a if t < 0 else b if t > 1 else q.xy)).length)
    return min(uit)


def _verlaag(buiten, d, h):
    """Zet de vier knikpunten van de verlaagde band op de lijn. Geeft de lijn, de hoogte per punt en de vier plaatsen."""
    lijn, plaats = list(buiten), []
    for x in d["band_x_m"]:
        i = next(i for i, (p, q) in enumerate(zip(lijn, lijn[1:])) if p.x > x > q.x)
        lijn.insert(i + 1, lijn[i].lerp(lijn[i + 1], (lijn[i].x - x) / (lijn[i].x - lijn[i + 1].x)))
        plaats.append(i + 1)
    vol, laag, laag2, vol2 = plaats
    hoogte = [h] * len(lijn)
    hoogte[laag:laag2 + 1] = [d["laag_m"]] * (laag2 + 1 - laag)
    for a, b in ((vol, laag), (vol2, laag2)):              # tussenpunten naar afstand langs de band
        stap = 1 if b > a else -1
        weg = [0.0]
        for i in range(a, b, stap):
            weg.append(weg[-1] + (lijn[i + stap] - lijn[i]).length)
        for i, s in zip(range(a, b, stap), weg):
            hoogte[i] = h + (d["laag_m"] - h) * s / weg[-1]
    return lijn, hoogte, plaats


def _inrit(B, d, binnen, hoogte, plaats, rooilijn, h):
    """Trottoir rond een inrit die van de verlaagde band oploopt naar de poort. De strook langs het hek blijft hoger liggen."""
    vol, _, laag2, vol2 = plaats
    k = next(i for i, p in enumerate(rooilijn) if (p - Vector(d["poort_m"][0])).length < 0.01)
    rechts, links, hoek = rooilijn[k - 1], rooilijn[k], rooilijn[k + 1]       # de twee poortstijlen en de hoek van het hek
    strook = [hoek + Vector((d["strook_m"], 0)), links + (rechts - links).normalized() * d["strook_m"]]
    eind = Vector((binnen[vol2].x, hoek.y))                                   # hier is het trottoir voor de tuin weer op hoogte

    # Op volle hoogte: het trottoir aan beide kanten en de strook langs het hek.
    _dek(B, "trottoir", binnen[:vol + 1] + rooilijn[:k][::-1], h)
    _dek(B, "trottoir", binnen[vol2:] + rooilijn[:k + 1:-1] + [eind], h)
    _dek(B, "trottoir", [hoek, links, strook[1], strook[0]], h)

    # Het lage deel: de hoogte volgt uit de afstand tot de band en tot de poort.
    band, poort = binnen[plaats[1]:laag2 + 1], [links, rechts]
    om = binnen[vol:vol2 + 1] + [eind, hoek, *strook, rechts]
    z = hoogte[vol:vol2 + 1] + [h]
    for p in om[len(z):]:
        a, b = _afstand(p, band), _afstand(p, poort)
        z.append(d["laag_m"] + (h - d["laag_m"]) * a / (a + b))
    _, _, drie, bron, _, _ = delaunay_2d_cdt(om, [], [list(range(len(om)))], 1, 1e-4)
    vlakken = [[Vector((*om[bron[i][0]], z[bron[i][0]])) for i in d3] for d3 in drie]
    for v in vlakken:
        B.vlak("trottoir", v)

    # De opstaande rand van de strook, en onder het hek langs de straat tot het trottoir weer op hoogte is.
    n = vol2 - vol + 1
    for i in range(n + 3, n, -1):
        j = i - 1
        pts = [(*om[i], z[i]), (*om[j], z[j]), (*om[j], h), (*om[i], h)]
        pts = [p for m, p in enumerate(pts) if (Vector(p) - Vector(pts[m - 1])).length > 1e-4]
        B.vlak("bandvoet", pts)
    if B.detail == 2:
        _naad(B, *(Vector(p) for p in d["naad_m"]), d["naad_breedte_m"], vlakken, h)


def _naad(B, p, q, breedte, vlakken, h):
    """Een smalle donkere naad, in korte stukken die de helling van de inrit volgen en daarbuiten vlak liggen."""
    def op(r):
        for a, b, c in vlakken:
            if intersect_point_tri_2d(r, a.xy, b.xy, c.xy):
                m = (b - a).cross(c - a)
                return Vector((*r, a.z - ((r.x - a.x) * m.x + (r.y - a.y) * m.y) / m.z + 0.003))
        return Vector((*r, h + 0.003))
    dwars = Vector((p.y - q.y, q.x - p.x)).normalized() * breedte / 2
    n = math.ceil((q - p).length / 0.25)
    for i in range(n):
        a, b = p.lerp(q, i / n), p.lerp(q, (i + 1) / n)
        B.vlak("putnaad", [op(a - dwars), op(b - dwars), op(b + dwars), op(a + dwars)])


def _blok(B, o, d, breedte, h):
    """Band, trottoir en terrein van één bouwblok. Alle lijnen houden het blok links."""
    buiten = _lijn(d["band_m"])
    rooilijn = _lijn(d["rooilijn_m"]) if d["rooilijn_m"] else []
    if "inrit" in d:
        buiten, hoogte, plaats = _verlaag(buiten, d["inrit"], h)
        binnen = _band(B, buiten, breedte, hoogte)
        _inrit(B, d["inrit"], binnen, hoogte, plaats, rooilijn, h)
    else:
        binnen = _band(B, buiten, breedte, h)
        _dek(B, "trottoir", binnen + rooilijn[::-1], h)
    if rooilijn:
        # Sluit de kopse kanten die niet op de rand van het model liggen.
        for p, q in ((binnen[-1], rooilijn[-1]), (rooilijn[0], binnen[0])):
            if not _op_modelrand(p, q, o):
                _opstand(B, p, q, h)

    if d.get("talud"):
        # Achter het trottoir begint het talud (talud.py): alleen de achterkant van het trottoir sluiten.
        for p, q in zip(rooilijn, rooilijn[1:]):
            _opstand(B, q, p, h)
        _opstand(B, binnen[0], buiten[0], h)
        return

    # De rest van de omtrek, waar geen trottoir langs ligt.
    rest = _lijn(d["terrein_m"]) if d.get("terrein_m") else []
    if rooilijn and rest and (rest[-1] - buiten[0]).length < 0.01:
        rest.append(binnen[0])
    for p, q in zip(rest, rest[1:]):
        if not _op_modelrand(p, q, o):
            _opstand(B, p, q, h)
    _dek(B, "terrein", rooilijn + rest, h)


def bouw_straten(B, o):
    B.kies("plein")
    s = o["straten"]
    breedte, h = o["stoepen"]["bandbreedte_m"], o["plein_voorplein"]["hoogte_m"]
    if "terrein" not in bpy.data.materials:
        # kale grond: lichte en donkere plekken om de kleur uit gebouw.toml heen, met een korrel
        _groen("terrein", *((*(f * c for c in s["terrein_kleur"]), 1) for f in (0.68, 1.32)), 0.3, 30.0, 0.012)
        bpy.data.materials["terrein"].diffuse_color = (*s["terrein_kleur"], 1)
    for d in s["blok"]:
        _blok(B, o, d, breedte, h)
    for d in s["eiland"]:
        _eiland(B, d["hoeken_m"], breedte, h)
