"""E2. Het talud van de bosstrook, van het plein en de Spoorstraat omlaag naar het erf van de gasfabriek.

Het plein ligt in het model als één vlak op 0 tot aan de rand. Waar het talud ligt, wordt dat vlak weggesneden. Een snede die hoger
ligt dan de bovenkant van het talud krijgt een opstand, zodat er geen kier overblijft. Maten: [omgeving.talud] in gebouw.toml. De lijn langs de
muren komt uit [bouwdeel.keermuren.machine], de lijn achter het trottoir uit het bouwblok met `talud = true`.
"""
import math
import random

from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt, intersect_point_line

from ..perron.noordpoort import Baan
from .bestrating import _binnen
from .plein import _lijn

GROND = ("kassei", "perron", "terrein")      # vlakken die voor het talud wijken
RAAK = 2e-3


def _dichtst(p, lijn):
    """Afstand van p tot een open lijn, het stuk en de plaats daarop."""
    beste = None
    for i, (a, b) in enumerate(zip(lijn, lijn[1:])):
        q, t = intersect_point_line(p, a, b)
        t = min(1.0, max(0.0, t))
        d = (p - a.lerp(b, t)).length
        if beste is None or d < beste[0]:
            beste = (d, i, t)
    return beste


def _verdeel(lijn, stap):
    """Dezelfde lijn, met punten hoogstens `stap` uit elkaar."""
    uit = []
    for a, b in zip(lijn, lijn[1:]):
        n = max(1, math.ceil((b - a).length / stap))
        uit += [a.lerp(b, i / n) for i in range(n)]
    return uit + [lijn[-1]]


def _links_om(q):
    return q if (q[1].xy - q[0].xy).cross(q[2].xy - q[0].xy) > 0 else q[::-1]


class Talud:
    def __init__(self, G):
        o = G["omgeving"]
        t = self.t = o["talud"]
        self.webgrens = G["web"]["plein_grens_m"]
        m = next(d["keermuren"]["machine"] for d in G["bouwdeel"] if "machine" in d.get("keermuren", {}))
        blok = next(d for d in o["straten"]["blok"] if d.get("talud"))
        self.z0, self.z1 = t["boven_z_m"], t["voet_z_m"]
        (b0, b1), eind = m["bocht_m"], m["eind_m"]
        muur = Baan(eind, b1, b0, b0).p[::-1]                        # de hartlijn van de gebogen muur, van de poort naar het plein
        boven = [Vector(p) for p in t["spoorkant_m"]]
        begin = len(boven)
        vlak = [*reversed(m["erfmuur"]["punten_m"]), *muur, *t["pleinrand_m"], *_lijn(blok["rooilijn_m"]), t["oost_m"]]
        for p in vlak:
            p = Vector((p[0], p[1], self.z0))
            if (p.xy - boven[-1].xy).length > 1e-3:
                boven.append(p)
        self.boven, self.spoor = boven, begin
        self.lijn = [p.xy for p in boven]
        self.voet = [Vector(p) for p in t["voet_m"]]
        self.rand = self.lijn + [self.voet[-1], self.voet[0]]        # de omtrek van alles wat lager ligt dan het plein
        self.helling = self.lijn + self.voet[::-1]

    def rand_z(self, p):
        """De bovenkant van het talud op het dichtstbijzijnde punt van de bovenlijn."""
        _, i, t = _dichtst(p, self.lijn)
        return self.boven[i].z + (self.boven[i + 1].z - self.boven[i].z) * t

    def hoogte(self, p):
        """De hoogte van de grond op p, of niets als p niet op het talud of het erf ligt."""
        p = Vector(p[:2])
        if _binnen(p, self.helling):
            a, b = _dichtst(p, self.lijn)[0], _dichtst(p, self.voet)[0]
            z = self.rand_z(p)
            return z + (self.z1 - z) * a / (a + b)
        return self.z1 if _binnen(p, self.rand) else None

    # --- de grond ---------------------------------------------------------------------------------------------------------

    def bouw(self, B):
        B.kies("plein")
        stroken = self._snijd_uit(B)
        B.kies("plein")
        for mat, a, b, za, zb in stroken:
            ta, tb = self.rand_z(a), self.rand_z(b)
            if max(abs(za - ta), abs(zb - tb)) > RAAK:
                B.vlak(mat, [(*a, ta), (*b, tb), (*b, zb), (*a, za)])
        voet = _verdeel(self.voet, self.t["raster_m"])
        omtrek = self.lijn + voet[::-1]
        punten = omtrek + self._raster()
        n = len(omtrek)
        co, _, drie, bron, _, _ = delaunay_2d_cdt(punten, [(i, (i + 1) % n) for i in range(n)], [list(range(n))], 1, 1e-4)
        hoog = [p.z for p in self.boven] + [self.z1] * len(voet) + [self.hoogte(p) for p in punten[n:]]
        for f in drie:
            B.vlak(self.t["mat"], _links_om([Vector((*co[i], hoog[bron[i][0]])) for i in f]))
        erf = [Vector((*p, self.z1)) for p in voet]
        B.vlak(self.t["mat"], erf if sum(a.xy.cross(b.xy) for a, b in zip(erf, erf[1:] + erf[:1])) > 0 else erf[::-1])

    def _raster(self):
        """Punten op de helling, op rechte lijnen van de rand naar de voet, zodat het vlak ook in de bochten gelijkmatig verloopt."""
        s, uit = self.t["raster_m"], []
        for van, naar in ((self.lijn, self.voet), (self.voet, self.lijn)):
            for p in _verdeel(van, s):
                _, i, t = _dichtst(p, naar)
                q = naar[i].lerp(naar[i + 1], t)
                for f in (1 / 3, 2 / 3):
                    m = p.lerp(q, f)
                    if _binnen(m, self.helling) and all((m - u).length > s / 4 for u in uit):
                        uit.append(m)
        return uit

    def _snijd_uit(self, B):
        """Haal het talud uit de vlakken van het plein. Geeft de sneden langs de bovenlijn: (materiaal, van, tot, hoogte van, hoogte tot)."""
        x0, x1 = min(p.x for p in self.rand), max(p.x for p in self.rand)
        y0, y1 = min(p.y for p in self.rand), max(p.y for p in self.rand)
        nieuw, stroken = [], []
        for mat, pts in B.delen["plein"]:
            normaal = sum((a.cross(b) for a, b in zip(pts, pts[1:] + pts[:1])), Vector((0, 0, 0)))
            buiten_kader = (max(p.x for p in pts) < x0 or min(p.x for p in pts) > x1 or max(p.y for p in pts) < y0 or min(p.y for p in pts) > y1)
            delen = None
            if mat in GROND and not buiten_kader and abs(normaal.z) > 0.5 * normaal.length:
                delen = self._buiten(pts, normaal)
            if delen is None:
                nieuw.append((mat, pts))
                continue
            for q in delen:
                nieuw.append((mat, q))
                for a, b in zip(q, q[1:] + q[:1]):
                    if all(_dichtst(p, self.lijn)[0] < RAAK for p in (a.xy, b.xy, (a.xy + b.xy) / 2)):
                        stroken.append((self.t["opstand"] if mat == "kassei" else self.t["mat"], a.xy, b.xy, a.z, b.z))
        B.delen["plein"][:] = nieuw
        return stroken

    def _buiten(self, pts, normaal):
        """De driehoeken van een vlak die buiten het talud vallen, of niets als het vlak het talud niet raakt."""
        vlak = [p.xy for p in (pts if normaal.z > 0 else pts[::-1])]
        n, r = len(vlak), len(self.rand)
        randen = [(i, (i + 1) % n) for i in range(n)] + [(n + i, n + (i + 1) % r) for i in range(r)]
        co, _, drie, _, _, van = delaunay_2d_cdt(vlak + self.rand, randen, [list(range(n)), list(range(n, n + r))], 0, 1e-4)
        if not any(0 in v and 1 in v for v in van):
            return None
        z = lambda p: pts[0].z - ((p.x - pts[0].x) * normaal.x + (p.y - pts[0].y) * normaal.y) / normaal.z
        uit = [_links_om([Vector((*co[i], z(co[i]))) for i in f]) for f, v in zip(drie, van) if 0 in v and 1 not in v]
        return [q for q in uit if (q[1].xy - q[0].xy).cross(q[2].xy - q[0].xy) > 1e-7]

    def in_kuil(self, p, ruim=0.3):
        """Ligt p boven het talud of het erf, of binnen `ruim` van de rand?"""
        p = Vector(p[:2])
        return _binnen(p, self.rand) or _dichtst(p, self.rand + self.rand[:1])[0] < ruim

    def webwand(self, B, grens):
        """De webversie knipt het plein af op een rechthoek (plein_grens_m), met vlakke grond eromheen. Waar die snede door de kuil
        loopt, sluit deze wand het gat onder die grond."""
        x0, x1, y0, y1 = (g + s * 0.001 for g, s in zip(grens, (1, -1, 1, -1)))
        hoeken = [Vector(p) for p in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
        for a, b in zip(hoeken, hoeken[1:] + hoeken[:1]):
            n = math.ceil((b - a).length)
            rij = [a.lerp(b, i / n) for i in range(n + 1)]
            z = [self.hoogte(p) for p in rij]
            for p, q, zp, zq in zip(rij, rij[1:], z, z[1:]):
                if zp is not None or zq is not None:
                    zp, zq = ((self.z0 if v is None else v) - 0.1 for v in (zp, zq))      # iets onder de grond, zodat er geen kier is
                    B.vlak(self.t["mat"], [(*q, zq), (*p, zp), (*p, 0.0), (*q, 0.0)])

    # --- hek en begroeiing ------------------------------------------------------------------------------------------------

    def hek(self, B):
        """Staanders met een punt en fijne spijlen ertussen; de bovenlijn hangt door (F33337)."""
        h = self.t["hek"]
        eerste = next(i for i, p in enumerate(self.lijn) if (p - Vector(self.t["pleinrand_m"][0])).length < 1e-3)
        straat = next(i for i, p in enumerate(self.lijn) if (p - Vector(self.t["pleinrand_m"][-1])).length < 1e-3) + 1
        lijn, eind = self.lijn[eerste:], len(self.lijn) - 2         # het laatste stuk ligt voorbij het trottoir
        weg = [0.0]
        for a, b in zip(lijn, lijn[1:]):
            weg.append(weg[-1] + (b - a).length)
        tot = weg[-1]

        def op(s):
            i = max(0, min(len(lijn) - 2, next((k for k, g in enumerate(weg[1:]) if s <= g), len(lijn))))
            stoep = h["stoep_m"] if straat <= eerste + i < eind else 0.0
            return lijn[i].lerp(lijn[i + 1], (s - weg[i]) / (weg[i + 1] - weg[i])), stoep
        n = round(tot / h["vak_m"])
        web = getattr(B, "web", False)
        for i in range(n + 1):
            s = tot * i / n
            p, z = op(s)
            B.staaf("gietijzer", (*p, self.z0), (*p, z + h["hoog_m"]), h["stijl_m"] / 2)
            if i == n:
                break
            q, zq = op(tot * (i + 1) / n)
            for r in h["regel_h_m"]:
                B.staaf("gietijzer", (*p, z + r), (*q, zq + r), h["regel_m"] / 2, 3)
            k = round((q - p).length / h["spijl_afstand_m"] / (3 if web or B.detail < 2 else 1))
            for j in range(1, k):
                f = j / k
                v, zv = p.lerp(q, f), z + (zq - z) * f
                B.staaf("gietijzer", (*v, zv + h["spijl_onder_m"]), (*v, zv + h["hoog_m"] - h["punt_m"] - h["zak_m"] * 4 * f * (1 - f)), h["spijl_m"] / 2, 3)

    def _heel(self, x, y, r, grens):
        """Staat een plant helemaal binnen de rand van het web? Anders snijdt de rand hem open en kijk je erin."""
        x0, x1, y0, y1 = grens or self.webgrens
        return x0 + r < x < x1 - r and y0 + r < y < y1 - r

    def bomen(self, web=False, grens=None):
        """Bomen op de helling: (soort, x, y, hoogte van de top boven het plein, kroonstraal). In het web alleen die van de foto's,
        en alleen als ze heel binnen de rand staan (grens: x0, x1, y0, y1; zonder grens die van station_web.glb)."""
        d = self.t["bomen"]
        uit = [(s, x, y, h, r) for x, y, h, r, s in d["gemeten_m"] + d["geschat_m"]]
        if web:
            return [b for b in uit if self._heel(b[1], b[2], 1.15 * b[4], grens)]
        g, s, i = random.Random("bosbomen"), 0.0, 0
        for a, b in zip(self.lijn, self.lijn[1:]):
            lang = (b - a).length
            dwars = Vector((-(b - a).y, (b - a).x)) / lang
            while s < lang:
                p = a.lerp(b, s / lang)
                s += d["vul_stap_m"]
                if p.y < d["vul_vanaf_y_m"] or (p.x > 120 and p.y < self.t["oost_m"][1]):
                    u = d["vul_uit_rand_m"][i % 2] + g.uniform(-1, 1)
                    q = min((p + dwars * u, p - dwars * u), key=lambda v: not _binnen(v, self.rand))
                    uit.append((("bosstrook", "hoteltuin")[g.random() < 0.5], q.x, q.y, g.uniform(*d["vul_top_m"]), g.uniform(*d["vul_straal_m"])))
                    i += 1
            s -= lang
        return uit

    def struiken(self, web=False, grens=None):
        """Vaste plekken voor het struikgewas op de helling: (soort, x, y, hoogte, straal, z). De foto's tonen een dicht dek, geen losse planten (C)."""
        d = self.t["begroeiing"]
        r = random.Random("bosstrook")
        f = d["web_ruimer"] if web else 1.0                       # in het web minder en bredere struiken
        s, uit = d["afstand_m"] * f, []
        xs, ys = [p.x for p in self.helling], [p.y for p in self.helling]
        for i in range(math.ceil((max(xs) - min(xs)) / s)):
            for k in range(math.ceil((max(ys) - min(ys)) / s)):
                p = Vector((min(xs) + (i + 0.5 * (k % 2) + r.uniform(0.2, 0.8)) * s, min(ys) + (k + r.uniform(0.2, 0.8)) * s))
                hoog, straal = r.uniform(*d["hoogte_m"]), r.uniform(*d["straal_m"]) * f
                if not _binnen(p, self.helling) or _dichtst(p, self.lijn)[0] < straal * d["vrij"] or _dichtst(p, self.lijn)[1] < self.spoor:
                    continue
                if web and not self._heel(p.x, p.y, 1.2 * straal, grens):
                    continue
                uit.append((d["soort"], p.x, p.y, hoog, straal, self.hoogte(p) - d["in_grond_m"]))
        return uit
