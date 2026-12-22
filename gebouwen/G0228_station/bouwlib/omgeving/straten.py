"""E6. Aansluitende straten en rooilijnen.

De keien van de rijbaan liggen al in plein.py. Hier komen per bouwblok de band, het trottoir
en de rooilijn. Achter de rooilijn ligt kaal terrein, omdat de bebouwing bij andere gebouwen hoort.
"""
import bpy

from ..materialen import effen
from .plein import _band, _dek, _eiland, _lijn, _opstand


def _op_modelrand(p, q, o):
    """Ligt deze zijde op de buitenrand van het model? Daar is geen opstand nodig."""
    return (any(abs(p.x - o[k]) < 0.01 and abs(q.x - o[k]) < 0.01 for k in ("plein_x_links_m", "plein_x_rechts_m"))
            or (abs(p.y - o["plein_y_voor_m"]) < 0.01 and abs(q.y - o["plein_y_voor_m"]) < 0.01))


def _blok(B, o, d, breedte, h):
    """Band, trottoir en terrein van één bouwblok. Alle lijnen houden het blok links."""
    buiten = _lijn(d["band_m"])
    binnen = _band(B, buiten, breedte, h)
    rooilijn = _lijn(d["rooilijn_m"]) if d["rooilijn_m"] else []
    _dek(B, "trottoir", binnen + rooilijn[::-1], h)
    if rooilijn:
        # Sluit de kopse kanten die niet op de rand van het model liggen.
        for p, q in ((binnen[-1], rooilijn[-1]), (rooilijn[0], binnen[0])):
            if not _op_modelrand(p, q, o):
                _opstand(B, p, q, h)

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
        effen("terrein", (*s["terrein_kleur"], 1), ruw=0.95)
    for d in s["blok"]:
        _blok(B, o, d, breedte, h)
    for d in s["eiland"]:
        _eiland(B, d["hoeken_m"], breedte, h)
