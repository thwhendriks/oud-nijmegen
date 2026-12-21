"""E1. Voorplein, trottoirs en rijbanen van het Stationsplein."""
import math

import bpy
from mathutils import Matrix, Vector

from ..materialen import bestrating, effen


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


def _band(B, buiten, breedte, h, opstap=True):
    """Leg de band links van de buitenlijn en geef de rand van het tegelwerk terug."""
    normalen = [_links((b - a).normalized()) for a, b in zip(buiten, buiten[1:])]
    binnen = [buiten[0] + breedte * normalen[0]]
    for p, a, b in zip(buiten[1:], normalen, normalen[1:]):
        # Versteksnede op de deellijn, ook in de binnenbochten.
        binnen.append(p + (a + b) * (breedte / (1 + a.dot(b))))
    binnen.append(buiten[-1] + breedte * normalen[-1])
    for i, (p, q) in enumerate(zip(buiten, buiten[1:])):
        _dek(B, "trottoirband", [p, q, binnen[i + 1], binnen[i]], h)
        if opstap:
            _opstand(B, p, q, h)
    return binnen


def bouw_plein(B, G):
    B.kies("plein")
    o = G["omgeving"]
    stoep, plein, klinkers = o["stoepen"], o["plein_voorplein"], o["plein_klinkers"]
    h, b = plein["hoogte_m"], stoep["bandbreedte_m"]
    x0, x1 = o["plein_x_links_m"], o["plein_x_rechts_m"]
    y0, y1 = o["plein_y_voor_m"], o["plein_y_achter_m"]

    # De buitenlijn is gedeeld door rijbaan en stoep. Bij de bordessen
    # splitst hij in de vlakke band uit 1892 en de latere voorrand.
    douane = _lijn(stoep["douane_m"])
    zuid = _lijn([stoep["douane_m"][-1], *stoep["zuid_m"]])
    noord = _lijn([*stoep["noord_m"], (stoep["noord_m"][-1][0], y1, 0)])
    bordessen = _lijn([stoep["zuid_m"][-1], *stoep["bordessen_m"], stoep["noord_m"][0]])
    voor = _lijn([stoep["zuid_m"][-1], *plein["hoeken_m"], stoep["noord_m"][0]])
    kop = Vector((douane[0].x, y1))

    # Twee aansluitende rijbaanvlakken op straatpeil, zonder keien onder
    # de tegels of losse stenen in het webmodel.
    if "bandvoet" not in bpy.data.materials:
        effen("bandvoet", (0.105, 0.10, 0.09, 1), ruw=0.6, vuil=0.55)
    if "klinker" not in bpy.data.materials:
        bestrating("klinker", *klinkers["steen_m"], (0.16, 0.076, 0.046, 1),
                   (0.25, 0.115, 0.065, 1), (0.04, 0.03, 0.024, 1), bolling=0.35)
    straatrand, grens = klinkers["x_links_m"], klinkers["y_voor_m"]
    rijbaan = [(straatrand, douane[0].y), (straatrand, grens), (douane[-1].x, grens)]
    _dek(B, "klinker", rijbaan + douane[::-1], 0)
    buiten = [kop, douane[0], *rijbaan, *zuid[:-1], *voor[:-1], *noord]
    _dek(B, "kassei", [(x0, y0), (x1, y0), (x1, y1), *reversed(buiten), (x0, y1)], 0)
    _dek(B, "perron", [(x0, y1), (x1, y1), (x1, y1 + 60), (x0, y1 + 60)], 0)

    # De twee tegelvelden delen de lijn rond de bordessen op dezelfde hoogte.
    zuidrand = _band(B, [kop, *douane, *zuid[1:]], b, h)
    midden = _band(B, bordessen, b, h, opstap=False)
    noordrand = _band(B, noord, b, h)
    voorrand = _band(B, voor, b, h)
    _dek(B, "trottoir", voorrand + list(reversed(bordessen[1:-1])), h)

    delen = {d["naam"]: d for d in G["bouwdeel"]}
    links = delen["linkerpaviljoen"]["x_links_m"]
    rechts = delen["rechterpaviljoen"]["x_rechts_m"]
    gevel = delen["linkervleugel"]["y_voorgevel_m"]
    achter = [(rechts, y1), (rechts, gevel), (links, gevel), (links, y1)]
    _dek(B, "trottoir", zuidrand + midden[1:-1] + noordrand + achter, h)
    _dek(B, "kassei", achter[::-1], 0)
    # Sluit de twee kopse kanten bij de overgang naar het perron.
    _opstand(B, achter[-1], kop, h)
    _opstand(B, noord[-1], achter[0], h)
