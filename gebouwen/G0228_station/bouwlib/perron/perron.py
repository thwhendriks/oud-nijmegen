"""Het hoofdperron: vloer met afschot, kantsteen, perronmuur en bestrating (C2).

De vloer is een rij dwarssneden langs het perron ([bouwdeel.perron] in gebouw.toml). Tussen twee sneden ligt een vlak; zo
komen het afschot, de tonronde vloer van het zuidelijke deel en de hellingen aan de koppen uit dezelfde bouwsteen.
De maten in de lengte zijn x, dwars y; hoogten zijn tekeningmaten boven peil. Zie boom/C_perron/C2_hoofdperron/README.md.
"""
import math

from mathutils import Vector

from ..materialen import effen, steenwerk
from .ligging import Ligging
from .staal import zet

LAAG = "Steen"          # UV-laag in meters, zoals in omgeving/bestrating.py
NAAM = "perronzijde.perron"


def bouw(B, D):
    lig = Ligging(D)
    d = lig.p["perron"]
    B.vorm("perron")
    _vloer(B, lig, d)
    for r in d["rand"]:
        _rand(B, lig, d, r)
    for r in d["rollaag"]:
        _rollaag(B, lig, d, r)
    for w in d["wand"]:
        _wand(B, lig, d, w)
    zet(B, NAAM, "perron")
    B.kies("perronzijde")
    if not getattr(B, "web", False):
        _stenen(B, d)


# --- vloer --------------------------------------------------------------------------------------------------------------

def _op(lijn, a):
    """Punt van een gebroken lijn op maat a; voorbij de einden loopt hij vlak door."""
    if a <= lijn[0][0]:
        return a, lijn[0][1]
    for (a0, h0), (a1, h1) in zip(lijn, lijn[1:]):
        if a <= a1 + 1e-9:
            return a, h0 + (h1 - h0) * (a - a0) / (a1 - a0)
    return a, lijn[-1][1]


def _deel(snede, t):
    """Punt (y, h) op deel t van een dwarssnede."""
    return _op(snede, snede[0][0] + t * (snede[-1][0] - snede[0][0]))


def _vloer(B, lig, d):
    """Vlakken tussen de sneden van elk vloerdeel, gesneden langs de vakken met een eigen bestrating."""
    web = getattr(B, "web", False)
    for deel in d["vloer"]:
        for (xa, *a), (xb, *b) in zip(deel["sneden_m"], deel["sneden_m"][1:]):
            ts = {(y - s[0][0]) / (s[-1][0] - s[0][0]) for s in (a, b) for y, _ in s}
            xs, recht = {0.0, 1.0}, a[0][0] == b[0][0] and a[-1][0] == b[-1][0]
            vakken = [v for v in d["bestrating"] if recht and not web and v["x_m"][0] < xb and v["x_m"][1] > xa
                      and v["y_m"][0] < a[-1][0] and v["y_m"][1] > a[0][0]]
            for v in vakken:
                xs |= {(x - xa) / (xb - xa) for x in v["x_m"]}
                ts |= {(y - a[0][0]) / (a[-1][0] - a[0][0]) for y in v["y_m"]}
            xs, ts = (_uniek(q) for q in (xs, ts))
            for x0, x1 in zip(xs, xs[1:]):
                for t0, t1 in zip(ts, ts[1:]):
                    p = [_punt(lig, xa, xb, a, b, x, t) for x, t in ((x0, t0), (x1, t0), (x1, t1), (x0, t1))]
                    m = sum(p, Vector()) / 4
                    steen = next((v["steen"] for v in vakken if v["x_m"][0] < m.x < v["x_m"][1]
                                  and v["y_m"][0] < m.y < v["y_m"][1]), d["steen_standaard"])
                    mat = "perron" if web else "perron_" + steen
                    if abs((p[1] - p[0]).cross(p[3] - p[0]).normalized().dot(p[2] - p[0])) < 1e-4:
                        B.vlak(mat, p)
                    else:                           # het vlak is gewrongen
                        B.vlak(mat, p[:3])
                        B.vlak(mat, [p[0], p[2], p[3]])


def _uniek(q):
    uit = []
    for x in sorted(min(1.0, max(0.0, x)) for x in q):
        if not uit or x - uit[-1] > 1e-6:
            uit.append(x)
    return uit


def _punt(lig, xa, xb, a, b, x, t):
    (ya, ha), (yb, hb) = _deel(a, t), _deel(b, t)
    return Vector((xa + x * (xb - xa), ya + x * (yb - ya), lig.z(ha + x * (hb - ha))))


# --- perronrand ---------------------------------------------------------------------------------------------------------

class _Rand:
    """Assen van een stuk perronrand: x langs de rand, t van de voorkant naar binnen, h boven peil.

    Een rand loopt langs het perron (y_m vast) of dwars erop (dwars_x_m vast, x_m is dan het bereik in y). y_m mag ook een
    gebroken lijn zijn, [[x, y], ...], voor een perronkant die niet evenwijdig loopt; knik zijn dan de knikpunten."""

    def __init__(self, lig, r):
        self.lig, self.uit, self.dwars = lig, r["kant"], "dwars_x_m" in r
        vast = r["dwars_x_m"] if self.dwars else r["y_m"]
        self.lijn = vast if isinstance(vast, list) else [[0.0, vast]]
        self.knik = [x for x, _ in self.lijn] if len(self.lijn) > 1 else []
        (self.x0, self.x1), (self.h0, self.h1) = r["x_m"], r["h_m"]

    def h(self, x):
        return self.h0 + (self.h1 - self.h0) * (x - self.x0) / (self.x1 - self.x0)

    def p(self, x, t, onder):
        """onder = maat onder de bovenkant van de kantsteen."""
        return self.vast(x, t, self.h(x) - onder)

    def vast(self, x, t, h):
        dwars = _op(self.lijn, x)[1] - self.uit * t
        return Vector((dwars, x, self.lig.z(h)) if self.dwars else (x, dwars, self.lig.z(h)))

    def vlak(self, B, mat, pts):
        B.vlak(mat, pts if (self.uit > 0) != self.dwars else pts[::-1])


def _neus(k):
    """Voorkant van de kantsteen in (t, maat onder de bovenkant): boven en onder afgerond."""
    r, dik, n = k["neus_m"], k["dik_m"], 2
    boog = [(r - r * math.sin(w), r - r * math.cos(w)) for w in (math.pi / 2 * i / n for i in range(n + 1))]
    return boog + [(t, dik - q) for t, q in boog[::-1]]


def _hoek(x, kant, r, breed, n=3):
    """Voorkant van een steen bij een einde: (x, t, richting naar binnen). Aan een vrije kop loopt hij de hoek om."""
    if not r:
        return [(x, 0.0, 0.0, 1.0)]
    w = [math.pi / 2 * i / n for i in range(n + 1)]
    return [(x, breed, kant, 0.0)] + [(x + kant * r * (1 - math.cos(a)), r * (1 - math.sin(a)), kant * math.cos(a), math.sin(a)) for a in w]


def _rand(B, lig, d, r):
    k, R = d["kantsteen"], _Rand(lig, r)
    neus, breed = _neus(k), r.get("breed_m", k["breed_m"])
    web = getattr(B, "web", False)
    if web:
        voegen = [(x, 0) for x in R.knik if R.x0 + 1e-6 < x < R.x1 - 1e-6]
    else:
        n0 = math.ceil((R.x0 - r["voeg_x_m"]) / r["steen_m"] + 1e-6)
        voegen = [r["voeg_x_m"] + r["steen_m"] * i for i in range(n0, n0 + 400)]
        voegen = [(x, 1 if round((x - r["voeg_x_m"]) / r["steen_m"]) % 2 == 0 else -1) for x in voegen if x < R.x1 - 1e-6]
    einden = [(R.x0, 0), *voegen, (R.x1, 0)]
    tong, halve = k["tong_m"]
    for (xa, ka), (xb, kb) in zip(einden, einden[1:]):
        a, b = xa + (k["voeg_m"] / 2 if ka else 0), xb - (k["voeg_m"] / 2 if kb else 0)
        ra, rb = (rond if x in (R.x0, R.x1) else 0 for x, rond in ((xa, r["rond_m"][0]), (xb, r["rond_m"][1])))
        pad = _hoek(a, 1, ra, breed) + _hoek(b, -1, rb, breed)[::-1]

        def achter(x, kant, rond):
            """De kop van de steen achter de neus, met de tong of groef in de voeg."""
            if not kant:
                return [] if rond else [(x, breed)]
            return [(x, breed / 2 - halve), (x + kant * r["tong"] * tong, breed / 2), (x, breed / 2 + halve), (x, breed)]
        rij = [[R.p(x + q * nx, t + q * nt, diep) for x, t, nx, nt in pad] for q, diep in neus]
        boven = rij[0] + [R.p(x, t, 0) for x, t in achter(b, kb, rb) + achter(a, ka, ra)[::-1]]
        R.vlak(B, "hardsteen", boven[::-1])
        for p, q in zip(rij, rij[1:]):
            for i in range(len(pad) - 1):
                R.vlak(B, "hardsteen", [p[i], p[i + 1], q[i + 1], q[i]])

    def strook(mat, p, q, a=R.x0, b=R.x1):
        xs = [a, *(x for x in R.knik if a + 1e-6 < x < b - 1e-6), b]
        for x0, x1 in zip(xs, xs[1:]):
            R.vlak(B, mat, [p(x0), p(x1), q(x1), q(x0)])
    if voegen and not web:                          # de specie in de voegen, net onder het oppervlak
        diep = k["voeg_diep_m"]
        strook("perronvoeg", lambda x: R.p(x, breed, 0.0005), lambda x: R.p(x, breed, diep))    # dicht aan de vloerkant
        strook("perronvoeg", lambda x: R.p(x, breed, diep), lambda x: R.p(x, diep, diep))
        strook("perronvoeg", lambda x: R.p(x, diep, diep), lambda x: R.p(x, diep, k["dik_m"] - diep))
    # De muur: boven volgt hij de kantsteen, de voet ligt vast.
    m = d["muur"]
    lijn = [(lambda x, t=t, q=q: R.p(x, t, q)) for t, q in [(neus[-1][0], k["dik_m"]), *m["boven_m"]]]
    lijn += [(lambda x, t=t, h=h: R.vast(x, t, h)) for t, h in m["voet_m"]]
    lijn += [(lambda x, t=t, q=q: R.p(x, t, q)) for t, q in m["achter_m"]]
    strook("hardsteen", *lijn[:2])
    grenzen = [R.x0, *(x for gat in r.get("raam_x_m", []) for x in gat), R.x1]          # boven de tunnels zit een raam (C4)
    for a, b in zip(grenzen[::2], grenzen[1::2]):
        for p, q in zip(lijn[1:], lijn[2:]):
            strook("baksteen", p, q, a, b)
        for x, om in ((a, 1), (b, -1)):
            R.vlak(B, "baksteen", [p(x) for p in lijn[1:]][::om])
    for x, om, rond in ((R.x0, 1, r["rond_m"][0]), (R.x1, -1, r["rond_m"][1])):        # de koppen van de steen
        if not rond:
            R.vlak(B, "hardsteen", [R.p(x, t, q) for t, q in [(breed, 0), *neus, (breed, k["dik_m"])]][::om])


def _rollaag(B, lig, d, r):
    """De lage rand buiten de hellingen: een rollaag van baksteen met blokken hardsteen aan de einden. Het blok tegen de
    helling loopt door tot de achterkant van de kantsteen en heeft een ronde buitenhoek. Een deel kan een eigen h_m hebben."""
    voet = d["muur"]["voet_m"][-1][1]
    for deel in r["delen"]:
        R = _Rand(lig, {**r, **deel} if "h_m" in deel else r)
        (a, b), mat, breed = deel["x_m"], deel["mat"], deel.get("breed_m", r["breed_m"])
        ra, rb = deel.get("rond_m", (0, 0))
        voor = [(x, t) for x, t, _, _ in _hoek(a, 1, ra, breed)[1 if ra else 0:] + _hoek(b, -1, rb, breed)[1 if rb else 0:][::-1]]
        lijn = [(a, breed), *voor, (b, breed)]
        steen = "baksteen" if mat == "rollaag" else mat
        R.vlak(B, "perron_rollaag" if mat == "rollaag" and not getattr(B, "web", False) else steen,
               [R.p(x, t, 0) for x, t in lijn[::-1]])
        for (xa, ta), (xb, tb) in zip(lijn, lijn[1:] + lijn[:1]):
            R.vlak(B, steen, [R.p(xa, ta, 0), R.p(xb, tb, 0), R.vast(xb, tb, voet), R.vast(xa, ta, voet)])


def _wand(B, lig, d, w):
    """Staand vlak onder een vrije kant van de vloer, waar geen keermuur staat."""
    pts, voet = w["lijn_m"], d["muur"]["voet_m"][-1][1]
    for (xa, ya, ha), (xb, yb, hb) in zip(pts, pts[1:]):
        B.vlak("baksteen", [(xa, ya, lig.z(voet)), (xb, yb, lig.z(voet)), (xb, yb, lig.z(hb)), (xa, ya, lig.z(ha))])


# --- bestrating ---------------------------------------------------------------------------------------------------------

def _langs(pts):
    """Hoek en nulpunt voor een rollaag die een muur volgt: de stenen liggen dwars op de langste zijde."""
    p, q = max(zip(pts, pts[1:] + pts[:1]), key=lambda z: (z[1] - z[0]).length)
    return math.atan2(q.y - p.y, q.x - p.x) + math.pi / 2, (p.x, p.y)


def _stenen(B, d):
    """Materialen per steensoort, en na het maken van de objecten een UV-laag in meters: u langs de rij, v dwars."""
    hoeken = {}
    effen("perronvoeg", (*d["kantsteen"]["voeg_kleur"], 1), ruw=0.95)
    for naam, s in d["steen"].items():
        s = {**d["steen"][s["als"]], **s} if "als" in s else s
        steenwerk("perron_" + naam, s, LAAG)
        hoeken["perron_" + naam] = (math.radians(s["hoek_graden"]), s.get("nul_m", (0.0, 0.0)))

    def leg(objs):
        for naam in (NAAM, "perronzijde.sporen", "perronzijde.tunnel", "perronzijde.keermuren",       # ook overpaden (C3), helling (C4), rollagen (C6)
                     "perronzijde.midden_vloer", "perronzijde.midden_tunnel"):                       # en het middenperron (C5)
            if naam not in objs:
                continue
            me = objs[naam].data
            if "UVMap" not in me.uv_layers:
                me.uv_layers.new(name="UVMap")          # eerst de laag voor het bakken
            laag = me.uv_layers.get(LAAG) or me.uv_layers.new(name=LAAG, do_init=False)
            soort = {i: hoeken[m.name] for i, m in enumerate(me.materials) if m.name in hoeken}
            for p in me.polygons:
                if p.material_index not in soort:
                    continue
                w, (x0, y0) = soort[p.material_index]
                if naam == "perronzijde.keermuren" and me.materials[p.material_index].name == "perron_rollaag":
                    w, (x0, y0) = _langs([me.vertices[i].co for i in p.vertices])
                c, s = math.cos(w), math.sin(w)
                for k, i in zip(p.loop_indices, p.vertices):
                    x, y = me.vertices[i].co.x - x0, me.vertices[i].co.y - y0
                    laag.data[k].uv = (x * c + y * s, y * c - x * s)
            me.uv_layers["UVMap"].active = True
            me.uv_layers["UVMap"].active_render = True
    B.na_objecten.append(leg)
