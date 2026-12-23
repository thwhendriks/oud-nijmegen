"""Natuurstenen consoles met een leeuwenkop in de perrongevel, waar de spanten van de hoge kap op staan (C1.2).

Maten: [bouwdeel.kappen.console] in gebouw.toml, uit HUA 959-3221 FF en 959-3209 GH (1:50) en 959-3206 (1:100). De diepte en
de hoogte komen uit de tekening, de breedte uit de foto's RAN F45949 en F65728; daar komt ook het beeldhouwwerk vandaan.

Assen: a langs de gevel met 0 in het hart, g uit de gevel naar het spoor, h boven peil. Van boven naar beneden: lijst om de
voet van het spant, dekplaat, blok met een krul, leeuwenkop met manen, kraag, twee voorpoten met de dijen ernaast, de tenen,
een band, een schaal met lobben en een knop.
"""
import math

import bmesh
from mathutils import Matrix

from .beeldhouw import Klei
from .ligging import Ligging
from .staal import zet

MAT = "natuursteen"


def bouw(B, D):
    if B.detail < 1:
        return
    lig = Ligging(D)
    c = Console(B, lig.kap["console"])
    B.vorm("console")
    c.grof() if c.web or B.detail < 2 else c.fijn()
    for i, x in enumerate(lig.spanten):
        zet(B, f"perronzijde.console_{i + 1:02d}", "console", Matrix.Translation((x, lig.y_gevel, lig.peil)))
    B.na_objecten.append(_glad)


def _glad(objs):
    for me in {ob.data for ob in objs.values() if ob.data.name.startswith("console")}:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.00005)
        bm.to_mesh(me)
        bm.free()
        me.shade_smooth()
        me.set_sharp_from_angle(angle=math.radians(40))


class Console:
    def __init__(self, B, m):
        self.B, self.m = B, m
        self.web = getattr(B, "web", False)

    def vlak(self, *pts):
        self.B.vlak(MAT, pts)

    # ------------------------------------------------------------ lijsten: rechthoek in plan, drie kanten in het zicht

    def lijst(self, leden, g0, onder=True, boven=True):
        """leden = [(halve breedte, g, h)] van boven naar beneden; de rug ligt op g0."""
        ring = lambda w, g, h: [(-w, g0, h), (-w, g, h), (w, g, h), (w, g0, h)]
        for p, q in zip(leden, leden[1:]):
            P, Q = ring(*p), ring(*q)
            for i in range(3):
                self.vlak(P[i], Q[i], Q[i + 1], P[i + 1])
        if boven:
            self.vlak(*ring(*leden[0])[::-1])
        if onder:
            self.vlak(*ring(*leden[-1]))

    def bovendeel(self):
        m = self.m
        self.lijst([tuple(p) for p in m["lijst"]], m["pijler_g_m"], onder=False)
        self.lijst([tuple(p) for p in m["dekplaat"]], 0.0)

    # ------------------------------------------------------------ krul

    def krul(self):
        m = self.m
        w, (g0, h0), voor = m["krul_half_m"], m["krul_hart_m"], [tuple(p) for p in m["krul_voor"]]
        rug = [tuple(p) for p in m["krul_rug"]]
        # voorkant met ribben
        kol, ribben, diep = 24, m["krul_ribben"], m["krul_rib_diep_m"]
        rijen = []
        for i, (g, h) in enumerate(voor):
            (ga, ha), (gb, hb) = voor[max(0, i - 1)], voor[min(len(voor) - 1, i + 1)]
            lang = math.hypot(gb - ga, hb - ha)
            n = ((hb - ha) / lang, -(gb - ga) / lang)
            rij = []
            for j in range(kol + 1):
                t = j / kol
                d = diep * abs(math.sin(math.pi * ribben * t)) ** 0.6 - diep
                rij.append((w * (2 * t - 1), g + n[0] * d, h + n[1] * d))
            rijen.append(rij)
        for p, q in zip(rijen, rijen[1:]):
            for j in range(kol):
                self.vlak(p[j], p[j + 1], q[j + 1], q[j])
        dicht = rug[::-1]
        for (ga, ha), (gb, hb) in zip(dicht, dicht[1:]):
            self.vlak((-w, ga, ha), (-w, gb, hb), (w, gb, hb), (w, ga, ha))
        # zijkanten met een spiraal in reliëf
        rand = [(p[0][1], p[0][2]) for p in rijen]
        omtrek = rand + rug[::-1][1:-1]
        for s in (-1, 1):
            pts = [(s * w, g, h) for g, h in omtrek]
            hart = (s * w, g0, h0)
            for i in range(len(pts)):
                p, q = pts[i], pts[(i + 1) % len(pts)]
                self.vlak(*((hart, p, q) if s > 0 else (hart, q, p)))
            r_dik, hoog = m["krul_rug_m"]
            tafel, lijn, n = m["krul_spiraal"], [], 52
            for i in range(n + 1):
                hoek = tafel[0][0] + (tafel[-1][0] - tafel[0][0]) * i / n
                (h0_, r0), (h1_, r1) = next((p, q) for p, q in zip(tafel, tafel[1:]) if hoek <= q[0] + 1e-9)
                r = r0 + (r1 - r0) * (hoek - h0_) / (h1_ - h0_)
                lijn.append((math.cos(math.radians(hoek)), math.sin(math.radians(hoek)), r, r_dik * (1 - 0.45 * i / n)))
            pt = lambda e, r, u: (s * (w + u), g0 + e[0] * r, h0 + e[1] * r)
            for e, f in zip(lijn, lijn[1:]):
                for (ra, ua), (rb, ub) in (((-1, -0.002), (0, hoog)), ((0, hoog), (1, -0.002))):
                    a, b = pt(e, e[2] + ra * e[3] / 2, ua), pt(e, e[2] + rb * e[3] / 2, ub)
                    c, d = pt(f, f[2] + rb * f[3] / 2, ub), pt(f, f[2] + ra * f[3] / 2, ua)
                    self.vlak(*((a, b, c, d) if s > 0 else (a, d, c, b)))
            eind = lijn[-1]
            knop = [pt((math.cos(2 * math.pi * i / 10), math.sin(2 * math.pi * i / 10)), eind[2] + eind[3] / 2, 0) for i in range(10)]
            top = (s * (w + hoog * 1.6), g0, h0)
            for i in range(10):
                self.vlak(*((top, knop[i], knop[(i + 1) % 10]) if s > 0 else (top, knop[(i + 1) % 10], knop[i])))

    def blok(self):
        """Het vlakke deel achter de krul en de manen: een omtrek in g en h, met een plaat boven de kop."""
        w, om = self.m["blok_half_m"], [tuple(p) for p in self.m["blok"]]
        self.vlak(*((w, g, h) for g, h in om))
        self.vlak(*((-w, g, h) for g, h in om[::-1]))
        for p, q in zip(om, om[1:]):
            self.vlak((-w, *p), (-w, *q), (w, *q), (w, *p))

    # ------------------------------------------------------------ rond in plan

    def _plan(self, w, d, macht, n):
        """Halve superellips van +w naar -w, in gelijke stappen langs de omtrek."""
        fijn = []
        for i in range(721):
            t = math.pi * i / 720
            c, s = math.cos(t), max(0.0, math.sin(t))
            fijn.append((math.copysign(abs(c) ** (2 / macht), c) * w, s ** (2 / macht) * d))
        weg = [0.0]
        for p, q in zip(fijn, fijn[1:]):
            weg.append(weg[-1] + math.dist(p, q))
        uit, k = [], 0
        for i in range(n + 1):
            doel = weg[-1] * i / n
            while k < 719 and weg[k + 1] < doel:
                k += 1
            f = min(1.0, (doel - weg[k]) / max(weg[k + 1] - weg[k], 1e-12))
            uit.append(tuple(a + f * (b - a) for a, b in zip(fijn[k], fijn[k + 1])))
        return uit

    def rond(self, leden, macht, n, groef=0, diep=0.0, onder=False, boven=False):
        """leden = [(halve breedte, diepte, h, deel van de groef)] van boven naar beneden."""
        rijen = []
        for w, d, h, deel in leden:
            rij = []
            for i, (a, g) in enumerate(self._plan(w, d, macht, n)):
                f = 1 - deel * diep / max(w, d) * (1 - abs(math.sin(math.pi * groef * i / n)) ** 0.7) if groef else 1
                rij.append((a * f, g * f, h))
            rijen.append(rij)
        for p, q in zip(rijen, rijen[1:]):
            for i in range(n):
                self.vlak(p[i], q[i], q[i + 1], p[i + 1])
        if boven:
            self.vlak(*rijen[0][::-1][::-1])
        if onder:
            self.vlak(*rijen[-1][::-1])

    def kraag(self, n=152):
        m = self.m
        self.rond([tuple(p) for p in m["kraag"]], m["kraag_macht"], n, m["kraag_groeven"], m["kraag_groef_m"], onder=True, boven=True)

    def schaal(self, n=54):
        m = self.m
        self.rond([tuple(p) for p in m["band"]], 2, n, boven=True, onder=True)
        self.rond([tuple(p) for p in m["schaal"]], 2, n, m["schaal_lobben"], m["schaal_lob_m"], onder=True)
        self.rond([tuple(p) for p in m["knop"]], 2, 12, onder=True)

    # ------------------------------------------------------------ leeuw

    def leeuw(self):
        """Manen, kop en poten zijn drie stukken klei die in elkaar steken; de kop heeft een fijner rooster."""
        for maak, laag, hoog, stap, deel in ((self._manen, (0, -0.024, 5.24), (0.24, 0.56, 5.76), 0.0080, 0.28),
                                             (self._kop, (0, 0.26, 5.30), (0.16, 0.56, 5.74), 0.0055, 0.30),
                                             (self._poten, (0, -0.024, 4.62), (0.22, 0.38, 5.16), 0.0085, 0.25)):
            k = Klei(laag, hoog, stap)
            maak(k)
            punten, vlakken = k.gaas(deel)
            for q in vlakken:
                self.vlak(*(punten[i] for i in q))

    def _manen(self, k):
        # romp: laag en breed op de kraag, hoog en smal achter de kop, en een bef onder de kin
        k.bol((0, 0.180, 5.275), (0.164, 0.192, 0.235))
        k.bol((0, 0.130, 5.390), (0.166, 0.150, 0.180), 0.03)
        k.bol((0, 0.246, 5.485), (0.160, 0.166, 0.165), 0.05)
        k.bol((0, 0.300, 5.300), (0.128, 0.080, 0.100), 0.03)
        k.bol((0, 0.275, 5.590), (0.150, 0.120, 0.085), 0.04)
        k.bol((0, 0.345, 5.640), (0.150, 0.095, 0.062), 0.03)                       # kruin, tot aan de krul
        lokken = []
        for rij in range(10):
            h = 5.272 + 0.045 * rij
            hart, n = 0.18 + 0.11 * min(1, rij / 6), 10 if rij < 8 else 7
            for kol in range(n):
                hoek = (kol + (0.5 if rij % 2 else 0.0)) * 176 / n + 2
                u = (math.sin(math.radians(hoek)), math.cos(math.radians(hoek)), 0.25 * max(0, rij - 5) / 4)
                p = k.raak((0, hart, h), u, 0.42)
                if p is None or p[1] < 0.010 or (p[1] > 0.36 and abs(p[0]) < 0.085 and 5.36 < h < 5.66):
                    continue
                lokken.append((p, u, rij, kol))
        for p, u, rij, kol in lokken:
            zij = (u[1], -u[0], 0)                       # langs het oppervlak
            s = 1 if (rij + kol // 2) % 2 else -1
            r = 0.0175 + 0.003 * ((rij * 3 + kol * 5) % 3 - 1)
            weg = lambda x, uit, op: tuple(p[i] + s * x * zij[i] + uit * u[i] + (op if i == 2 else 0) for i in range(3))
            k.worst([weg(0.012, -0.006, 0.026), weg(-0.008, 0.007, 0.012), weg(-0.012, 0.013, -0.008), weg(0.004, 0.015, -0.022),
                     weg(0.018, 0.012, -0.014), weg(0.014, 0.012, -0.002)], [r * 0.7, r, r * 1.05, r * 0.9, r * 0.65, r * 0.4], 0.004)
        k.bol((0, 0.450, 5.440), (0.066, 0.120, 0.034), 0.005, weg=True)            # ruimte voor de open bek

    def _kop(self, k):
        k.bol((0, 0.365, 5.565), (0.096, 0.105, 0.108), 0.02)                       # schedel
        k.bol((0, 0.300, 5.440), (0.100, 0.070, 0.120), 0.03)                       # kaken en hals
        k.worst([(0, 0.440, 5.632), (0, 0.468, 5.590), (0, 0.488, 5.535)], [0.034, 0.030, 0.029], 0.018)   # brede neusrug
        k.bol((0, 0.440, 5.512), (0.070, 0.062, 0.036), 0.015)                      # snuit
        k.bol((0.034, 0.468, 5.497), (0.037, 0.034, 0.028), 0.007)                  # bovenlip, links en rechts van de neus
        k.bol((0, 0.505, 5.530), (0.030, 0.013, 0.014), 0.005)                      # neus
        k.bol((0.017, 0.514, 5.523), (0.007, 0.008, 0.005), 0.002, weg=True)        # neusgat
        k.worst([(0, 0.512, 5.516), (0, 0.506, 5.480)], [0.004, 0.004], 0.003, weg=True)      # naad onder de neus
        k.bol((0.068, 0.405, 5.525), (0.034, 0.054, 0.040), 0.015)                  # jukbeen
        k.bol((0, 0.378, 5.395), (0.054, 0.060, 0.026), 0.012)                      # onderkaak
        k.bol((0, 0.408, 5.376), (0.032, 0.034, 0.026), 0.012)                      # kin
        k.bol((0, 0.440, 5.442), (0.054, 0.090, 0.025), 0.005, weg=True)            # open bek
        k.worst([(0, 0.365, 5.424), (0, 0.410, 5.426), (0, 0.424, 5.418)], [0.022, 0.018, 0.012], 0.006)       # tong
        k.worst([(0.034, 0.470, 5.476), (0.034, 0.468, 5.452)], [0.008, 0.003], 0.003)                         # hoektand
        k.bol((0.050, 0.455, 5.583), (0.024, 0.022, 0.017), 0.006, weg=True)        # oogkas
        k.bol((0.049, 0.440, 5.582), (0.014, 0.013, 0.011), 0.002)                  # oog
        k.worst([(0.022, 0.474, 5.612), (0.052, 0.464, 5.616), (0.084, 0.428, 5.592)], [0.015, 0.016, 0.010], 0.006)       # wenkbrauw
        k.worst([(0.018, 0.462, 5.655), (0.022, 0.480, 5.620)], [0.010, 0.006], 0.008)                         # frons
        # lokken op het voorhoofd en langs de wangen
        for a, g, h, r in ((0.000, 0.462, 5.668, 0.022), (0.036, 0.456, 5.678, 0.021), (0.070, 0.432, 5.668, 0.021), (0.098, 0.398, 5.632, 0.020),
                           (0.112, 0.372, 5.585, 0.019), (0.116, 0.362, 5.535, 0.019), (0.112, 0.362, 5.485, 0.019), (0.102, 0.362, 5.435, 0.019),
                           (0.082, 0.366, 5.385, 0.019), (0.052, 0.380, 5.350, 0.019), (0.018, 0.392, 5.336, 0.019)):
            k.worst([(a, g - 0.02, h + 0.014), (a + 0.008, g + 0.010, h + 0.004), (a + 0.006, g + 0.016, h - 0.014), (max(0, a - 0.010), g + 0.012, h - 0.026)],
                    [r * 0.8, r, r * 0.8, r * 0.4], 0.004)

    def _poten(self, k):
        # romp tussen kraag en band, tegen de gevel
        k.bol((0, 0.060, 4.900), (0.125, 0.120, 0.290))
        k.bol((0, 0.140, 5.110), (0.135, 0.150, 0.090), 0.02)
        k.bol((0, 0.165, 5.040), (0.100, 0.120, 0.120), 0.02)
        # voorpoten: van onder de kraag naar voren, bij de enkel terug, en dan de klauw
        voor = [(0.054, 0.245, 5.140), (0.054, 0.272, 5.040), (0.052, 0.252, 4.940), (0.049, 0.210, 4.860), (0.047, 0.176, 4.790), (0.047, 0.174, 4.730)]
        k.worst(voor, [0.056, 0.058, 0.053, 0.046, 0.041, 0.040], 0.008)
        k.worst([(0.030, 0.300, 5.110), (0.030, 0.314, 5.030), (0.030, 0.290, 4.935), (0.030, 0.240, 4.855), (0.030, 0.204, 4.790)],
                [0.018, 0.020, 0.018, 0.015, 0.012], 0.020)                          # pees
        # dijen van de achterpoten, met de knie naar voren, en de schenen
        k.bol((0.122, 0.140, 4.870), (0.049, 0.114, 0.160), 0.006, draai=-10)
        k.worst([(0.122, 0.180, 4.790), (0.120, 0.160, 4.720)], [0.034, 0.030], 0.012)
        # tenen in een krans op de band
        for i in range(8):
            hoek = math.radians(5 + 11.6 * i)
            a, g = 0.152 * math.sin(hoek), 0.236 * math.cos(hoek)
            k.worst([(a * 0.74, g * 0.74, 4.742), (a * 0.92, g * 0.92, 4.722), (a * 0.98, g * 0.98, 4.685), (a * 0.97, g * 0.97, 4.655)], [0.012, 0.0155, 0.0135, 0.009], 0.004)
        k.bol((0, 0.060, 4.690), (0.135, 0.150, 0.055), 0.01)

    # ------------------------------------------------------------ samen

    def fijn(self):
        self.bovendeel()
        self.krul()
        self.blok()
        self.leeuw()
        self.kraag()
        self.schaal()

    def grof(self):
        """Webmodel: lijst, dekplaat en één omtrek voor krul, kop, poten en schaal."""
        m = self.m
        self.lijst([tuple(p) for p in m["lijst_web"]], m["pijler_g_m"], onder=False)
        self.lijst([tuple(p) for p in m["dekplaat_web"]], 0.0)
        self.rond([(w, d, h, 0) for w, d, h in m["grof"]], 2.6, 4, onder=True)
