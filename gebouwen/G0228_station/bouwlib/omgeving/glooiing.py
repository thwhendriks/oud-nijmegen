"""Een glooiing in het vlakke plein: een net van driehoeken met een hoogte per punt, uit [omgeving.glooiing].

Het plein ligt vlak op 0. Bij de noordelijke poort (C6.2) loopt de straat op naar de poort en daalt hij langs de muur. De keien worden
langs het net gesneden en schuiven mee; het terrein ernaast zakt mee waar de straat lager ligt dan het plein.
"""
from mathutils import Vector

from .bestrating import Vak, _midden, _plat, _snijd
from .plein import bandsleutel

STRAAT = ("kassei",)            # volgt de glooiing omhoog en omlaag; de rest van het plein alleen omlaag


class Driehoek(Vak):
    def __init__(self, punten):
        super().__init__([Vector(p[:2]) for p in punten])
        self.z = [p[2] for p in punten]

    def deel(self, p):
        """De gewichten van de drie hoeken op p; binnen de driehoek zijn ze alle drie minstens 0."""
        a, b, c = self.omtrek
        o = (b - a).cross(c - a)
        return [(b - p).cross(c - p) / o, (c - p).cross(a - p) / o, (a - p).cross(b - p) / o]

    def hoogte(self, p):
        return sum(w * z for w, z in zip(self.deel(p), self.z))


def glooi(B, o):
    g = o.get("glooiing")
    if not g or "plein" not in B.delen:
        return
    net = [Driehoek([g["punten_m"][i] for i in d]) for d in g["driehoeken"]]
    vind = lambda p: next((d for d in net if min(d.deel(p)) > -1e-5), None)
    band, nieuw = getattr(B, "band_uv", {}), []
    for mat, pts in B.delen["plein"]:
        plat = _plat(pts)
        for q in _snijd(pts, net) if plat else [pts]:
            vast = vind(_midden(q)) if plat else None
            uit = []
            for p in q:
                d = vast or (None if plat else vind(p.xy))
                z = d.hoogte(p.xy) if d else 0.0
                uit.append(p + Vector((0, 0, z if mat in STRAAT else min(0.0, z))))
            if (sleutel := bandsleutel(q)) in band:
                band.setdefault(bandsleutel(uit), band[sleutel])
            nieuw.append((mat, uit))
    B.delen["plein"][:] = nieuw
