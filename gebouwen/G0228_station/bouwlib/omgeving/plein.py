"""E1. Voorplein, trottoirs en rijbanen van het Stationsplein."""
import math

import bpy
from mathutils import Matrix, Vector

from ..materialen import effen


def _links(v):
    return Vector((-v.y, v.x))


def _lijn(hoeken):
    """Open lijn met cirkelbogen die raken aan de twee aangrenzende rechten."""
    punten = [Vector((x, y)) for x, y, _ in hoeken]
    lijn = [punten[0]]
    for i in range(1, len(punten) - 1):
        p = punten[i]
        r = hoeken[i][2]
        if not r:
            lijn.append(p)
            continue
        heen = (p - punten[i - 1]).normalized()
        verder = (punten[i + 1] - p).normalized()
        draai = math.atan2(heen.cross(verder), heen.dot(verder))
        raakpunt = p - heen * (r * math.tan(abs(draai) / 2))
        straal = _links(heen) * math.copysign(r, draai)
        hart = raakpunt + straal
        n = math.ceil(abs(draai) / math.radians(7.5))
        lijn.extend(hart - Matrix.Rotation(draai * k / n, 2) @ straal for k in range(n + 1))
    lijn.append(punten[-1])
    return lijn


def _dek(B, materiaal, lijn, z):
    B.vlak(materiaal, [(x, y, z) for x, y in lijn])


def _opstand(B, p, q, h):
    B.vlak("bandvoet", [(*p, 0), (*q, 0), (*q, h), (*p, h)])


def _band(B, buiten, breedte, h):
    """Leg de band links van de buitenlijn en geef de rand van het tegelwerk terug."""
    normalen = [_links((b - a).normalized()) for a, b in zip(buiten, buiten[1:])]
    binnen = [buiten[0] + breedte * normalen[0]]
    for p, a, b in zip(buiten[1:], normalen, normalen[1:]):
        # Versteksnede op de deellijn, ook in de binnenbochten.
        binnen.append(p + (a + b) * (breedte / (1 + a.dot(b))))
    binnen.append(buiten[-1] + breedte * normalen[-1])
    for i, (p, q) in enumerate(zip(buiten, buiten[1:])):
        _dek(B, "trottoirband", [p, q, binnen[i + 1], binnen[i]], h)
        _opstand(B, p, q, h)
    return binnen


def bouw_plein(B, G):
    B.kies("plein")
    o = G["omgeving"]
    stoep, plein = o["stoepen"], o["plein_voorplein"]
    h, breedte = plein["hoogte_m"], stoep["bandbreedte_m"]
    x0, x1 = o["plein_x_links_m"], o["plein_x_rechts_m"]
    y0, y1 = o["plein_y_voor_m"], o["plein_y_achter_m"]

    # Eén opstaande rand langs de gevel, ook voor de drie trappen.
    zuid, noord = stoep["zuid_m"], stoep["noord_m"]
    buiten = _lijn([(zuid[0][0], y1, 0), *zuid, *stoep["bordessen_m"], *noord, (noord[-1][0], y1, 0)])

    # Begin en eindig op het rechte stuk tussen de laatste twee hoeken.
    # Zo sluiten ook de verstekken van de eilandband op elkaar aan.
    hoeken = plein["hoeken_m"]
    a, b = hoeken[-2:]
    naad = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 0)
    eiland = _lijn([naad, hoeken[-1], *hoeken[:-1], naad])

    # Een Blender-vlak kan geen gat bevatten. Deel het wegdek bij de
    # uiterste punten van het eiland. Beide helften delen de bandcontour.
    i = min(range(len(eiland)), key=lambda k: eiland[k].x)
    snede_links, snede_rechts = (x0, eiland[i].y), (x1, eiland[0].y)
    wegdek = o["plein_rijbaan"]["materiaal"]
    _dek(B, wegdek, [snede_links, *reversed(eiland[:i + 1]), snede_rechts, (x1, y1), *reversed(buiten), (x0, y1)], 0)
    _dek(B, wegdek, [(x0, y0), (x1, y0), snede_rechts, *reversed(eiland[i:]), snede_links], 0)
    _dek(B, "perron", [(x0, y1), (x1, y1), (x1, y1 + 60), (x0, y1 + 60)], 0)

    if "bandvoet" not in bpy.data.materials:
        effen("bandvoet", (0.105, 0.10, 0.09, 1), ruw=0.6, vuil=0.55)
    binnen = _band(B, buiten, breedte, h)
    tegelrand = _band(B, eiland, breedte, h)
    _dek(B, "trottoir", tegelrand[:-1], h)

    delen = {d["naam"]: d for d in G["bouwdeel"]}
    links = delen["linkerpaviljoen"]["x_links_m"]
    rechts = delen["rechterpaviljoen"]["x_rechts_m"]
    gevel = delen["linkervleugel"]["y_voorgevel_m"]
    achter = [(rechts, y1), (rechts, gevel), (links, gevel), (links, y1)]
    _dek(B, "trottoir", binnen + achter, h)
    _dek(B, "kassei", achter[::-1], 0)
    # Sluit de twee kopse kanten bij de overgang naar het perron.
    _opstand(B, achter[-1], buiten[0], h)
    _opstand(B, buiten[-1], achter[0], h)
