"""Natuurstenen consoles met een zittende leeuw in de perrongevel, waar de spanten van de hoge kap op staan (C1.2).

Maten: [bouwdeel.kappen.console] in gebouw.toml. De hoofdmaten komen uit HUA 959-3221 FF en 959-3209 GH (1:50) en 959-3206
(1:100), de breedte en het beeldhouwwerk uit de foto's: RAN F65728 (1894), RAN F45949 (1895) en een foto van 2011 op Wikimedia
Commons. Het beeldhouwwerk staat in leeuw.py.

Assen: a langs de gevel met 0 in het hart, g uit de gevel naar het spoor, h boven peil. Van boven naar beneden: lijst om de
voet van het spant, dekplaat, krul met een acanthusblad, leeuw met een dekkleed (koord en franje), een rand van kralen, een
band, een schaal met lobben en een knop, alles tegen een natuurstenen achterplaat.
"""
import math

import bmesh
import numpy as np
from mathutils import Matrix

from . import leeuw
from .beeldhouw import Klei
from .leeuw_lokken import KLEED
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
        me.set_sharp_from_angle(angle=math.radians(48))


class Console:
    def __init__(self, B, m):
        self.B, self.m = B, m
        self.web = getattr(B, "web", False)
        self._omtrek = {}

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

    def krul(self, n=44):
        """Voluut aan beide kanten: ronde schijven die trapsgewijs naar buiten komen, met een krulgroef in het oog."""
        (g0, h0), schijven = self.m["krul_hart_m"], self.m["krul_schijven"]
        ring = lambda s, a, r, dg, dh: [(s * a, g0 + dg + r * math.cos(2 * math.pi * i / n), h0 + dh + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
        for s in (-1, 1):
            keer = (lambda *p: self.vlak(*p)) if s > 0 else (lambda *p: self.vlak(*p[::-1]))
            for r, van, tot, dg, dh in schijven:
                f = 0.004
                rijen = [ring(s, van, r, dg, dh), ring(s, tot - f, r, dg, dh), ring(s, tot, r - f, dg, dh)]
                for p, q in zip(rijen, rijen[1:]):
                    for i in range(n):
                        keer(p[i], p[(i + 1) % n], q[(i + 1) % n], q[i])
                keer(*rijen[-1])
        for s in (-1, 1):                                       # randje van de spiraal op het oog
            r, _, a, dg, dh = schijven[-1]
            keer = (lambda *p: self.vlak(*p)) if s > 0 else (lambda *p: self.vlak(*p[::-1]))
            lijn = []
            for i in range(27):
                w, straal = math.radians(110 - 17 * i), r * (0.80 - 0.60 * i / 26)
                lijn.append((g0 + dg + straal * math.cos(w), h0 + dh + straal * math.sin(w), math.cos(w), math.sin(w)))
            b = 0.0042
            for (g, h, cg, ch), (g2, h2, cg2, ch2) in zip(lijn, lijn[1:]):
                p = [(s * (a + u), g + v * cg, h + v * ch) for u, v in ((-0.001, -b), (0.005, 0), (-0.001, b))]
                q = [(s * (a + u), g2 + v * cg2, h2 + v * ch2) for u, v in ((-0.001, -b), (0.005, 0), (-0.001, b))]
                keer(p[1], q[1], q[0], p[0])
                keer(p[2], q[2], q[1], p[1])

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

    def rond(self, leden, macht, n, groef=0, diep=0.0, onder=False, boven=False, boog=0.0):
        """leden = [(halve breedte, diepte, h, deel van de groef)] van boven naar beneden; boog = zoveel zakt de bovenrand in de groef."""
        rijen = []
        for w, d, h, deel in leden:
            rij = []
            for i, (a, g) in enumerate(self._plan(w, d, macht, n)):
                dal = 1 - abs(math.sin(math.pi * groef * i / n)) ** 0.6 if groef else 0
                f = 1 - deel * diep / max(w, d) * dal
                rij.append((a * f, g * f, h - boog * dal * max(0.0, 1 - len(rijen) / 3)))
            rijen.append(rij)
        for p, q in zip(rijen, rijen[1:]):
            for i in range(n):
                self.vlak(p[i], q[i], q[i + 1], p[i + 1])
        if boven:
            self.vlak(*rijen[0])
        if onder:
            self.vlak(*rijen[-1][::-1])

    def _langs(self, w, d, macht, u):
        """Punt en richting naar buiten op een half ronde omtrek, u van 0 (rechterkant) tot 1 (linkerkant)."""
        lijst = self._omtrek.setdefault((w, d, macht), self._plan(w, d, macht, 720))
        f = min(max(u, 0.0), 1.0) * 720
        i = min(int(f), 719)
        a, g = (p + (f - i) * (q - p) for p, q in zip(lijst[i], lijst[i + 1]))
        na, ng = abs(a / w) ** (macht - 1) / w, (max(g, 0) / d) ** (macht - 1) / d
        lang = math.hypot(na, ng) or 1
        return a, g, math.copysign(na / lang, a), ng / lang

    def _rooster(self, rijen):
        for p, q in zip(rijen, rijen[1:]):
            for i in range(len(p) - 1):
                self.vlak(p[i], q[i], q[i + 1], p[i + 1])

    def kleed(self, n=72):
        """Dekkleed onder de manen: het lijf zelf, met de rand van een lambrekijn in laag reliëf (lijnen uit leeuw_lokken.py)."""
        onder, boven = self.m["kleed_h_m"]
        rijen = []
        for i in range(8):
            h = boven + (onder - boven) * i / 7
            w, d, macht = (float(x) for x in leeuw.LIJF.maat(h))
            rijen.append([(a, g, h) for a, g in self._plan(w, d, macht, n)])
        self._rooster(rijen)
        breed, op = self.m["kleed_rand_m"]
        for lijn in leeuw.beide_flanken(KLEED):
            L = leeuw.vloeiend([q[:2] for q in lijn], 0.006)
            loop = np.gradient(L, axis=0)
            binnen = np.stack([loop[:, 1], -loop[:, 0]], axis=1) / np.maximum(np.hypot(*loop.T), 1e-9)[:, None]
            if lijn[0][0] < lijn[-1][0]:                                           # gespiegeld: de lijn loopt de andere kant op
                binnen = -binnen
            strook = [[tuple(leeuw.LIJF.punt(u + x * du, h + x * dh, uit)) for x, uit in ((-0.0006, -0.001), (0, op), (0.35 * breed, op * 0.8), (breed, -0.0008))]
                      for (u, h), (du, dh) in zip(L, binnen)]
            for p, q in zip(strook, strook[1:]):
                for i in range(3):
                    self.vlak(p[i], p[i + 1], q[i + 1], q[i])

    def koord(self, n=168, rond=9):
        """Gedraaid koord op de overgang van kleed naar franje."""
        m = self.m
        w, d, h, r, slagen = *m["koord_m"], m["koord_slagen"]
        rijen = []
        for i in range(n + 1):
            a, g, na, ng = self._langs(w, d, m["kleed_macht"], i / n)
            rij = []
            for j in range(rond + 1):
                t = math.radians(-100 + 200 * j / rond)
                dik = r * (0.86 + 0.20 * abs(math.cos(t + math.pi * slagen * i / n)))
                rij.append((a + na * dik * math.cos(t), g + ng * dik * math.cos(t), h - dik * math.sin(t)))
            rijen.append(rij)
        self._rooster([list(r) for r in zip(*rijen)])

    def franje(self):
        """Losse draden naast elkaar, ongelijk van dikte en lengte, en een rand eronder die het lijf afsluit."""
        m = self.m
        macht, n, dik = m["kleed_macht"], m["franje_draden"], m["franje_dik_m"]
        toeval = lambda i, k: (math.sin(i * 12.9898 + k * 78.233) * 43758.5453) % 1.0
        grens = [0.0]
        for i in range(n):
            grens.append(grens[-1] + 0.65 + 0.7 * toeval(i, 1))
        grens = [x / grens[-1] for x in grens]
        top, voet = m["franje_boven_m"], m["franje_onder_m"]
        for i in range(n):
            uit, kort = dik * (0.70 + 0.45 * toeval(i, 2)), 0.010 * toeval(i, 3) ** 2
            scheef = (toeval(i, 4) - 0.5) * 0.35 / n
            rijen = []
            for r in range(5):
                x = r / 4
                w, d, h = (p + (q - p) * x for p, q in zip(top, voet))
                h += kort * x
                golf = scheef * x + 0.12 / n * math.sin(3.1 * x + 6.28 * toeval(i, 5))
                rij = []
                for j in range(5):
                    f = j / 4
                    a, g, na, ng = self._langs(w, d, macht, grens[i] + (grens[i + 1] - grens[i]) * f + golf * math.sin(math.pi * f) + (golf * 0.6 if 0 < i < n - 1 else 0))
                    op = uit * math.sin(math.pi * f) ** 0.6 - dik * 0.4
                    rij.append((a + na * op, g + ng * op, h))
                rijen.append(rij)
            self._rooster(rijen)
            self.vlak(*rijen[-1][::-1])
        w, d, h = voet                                          # onderkant tussen de franje en het lijf
        ring = lambda k, r, hh: [(k * a, max(0.0, k * g - r), hh) for a, g in self._plan(w, d, macht, 40)]
        self._rooster([ring(0.985, 0.0, h + 0.025), ring(0.985, 0.0, h + 0.012), ring(0.72, 0.0, h + 0.020)])

    def kralen(self):
        """Rand van kralen met een spitse kwast, op de schijf waar de poten op staan."""
        m = self.m
        w, d, h = m["kraal_ring_m"]
        n, vorm, rond = m["kralen"], m["kraal"], 9
        for i in range(n):
            a, g, _, _ = self._langs(w, d, m["band_macht"], (i + 0.5) / n)
            keer = 1 + 0.10 * math.sin(i * 2.4)
            rijen = [[(a + r * keer * math.cos(2 * math.pi * j / rond), g - r * keer * math.sin(2 * math.pi * j / rond), h + z) for j in range(rond + 1)] for r, z in vorm]
            self._rooster(rijen)
        self.rond([tuple(p) for p in m["voetschijf"]], m["band_macht"], 40, boven=True, onder=True)

    def schaal(self, n=90):
        m = self.m
        self.rond([tuple(p) for p in m["band"]], m["band_macht"], 48, boven=True, onder=True)
        self.rond([tuple(p) for p in m["schaal"]], m["band_macht"], n, m["schaal_lobben"], m["schaal_lob_m"], onder=True, boog=m["schaal_boog_m"])
        self.rond([tuple(p) for p in m["knop"]], 2, 20, boven=True, onder=True)

    def achterplaat(self):
        """Natuurstenen plaat op de muurpijler, van de dekplaat tot onder de knop."""
        (b, g0, g1), (laag, hoog) = self.m["achterplaat_m"], self.m["achterplaat_h_m"]
        hoek = lambda h: [(-b, g0, h), (-b, g1, h), (b, g1, h), (b, g0, h)]
        P, Q = hoek(hoog), hoek(laag)
        for i in range(3):
            self.vlak(P[i], Q[i], Q[i + 1], P[i + 1])
        self.vlak(*Q)
        self.vlak(*P[::-1])

    # ------------------------------------------------------------ leeuw

    def leeuw(self):
        """Het beeldhouwwerk is klei in vier stukken die in elkaar steken, elk met een eigen rooster."""
        g0, h0 = self.m["krul_hart_m"]
        blad = lambda k: leeuw.blad(k, (g0, h0), self.m["krul_schijven"][0][0])
        s = 0.0029                                                                 # het hart van de console ligt op het rooster
        for maak, laag, hoog, stap, doel, spiegel in ((leeuw.manen, (-78 * s, -0.012, 5.262), (78 * s, 0.590, 5.815), s, 68000, False),
                                                      (leeuw.poten, (0, -0.012, 4.690), (0.215, 0.370, 5.180), 0.0046, 6000, True),
                                                      (leeuw.borsthaar, (-0.060, 0.140, 4.745), (0.060, 0.370, 5.105), 0.0024, 14000, False),
                                                      (blad, (0, g0 - 0.110, h0 - 0.135), (0.160, g0 + 0.165, h0 + 0.135), 0.0025, 13000, True)):
            k = Klei(laag, hoog, stap, spiegel)
            maak(k)
            k.strijk(0.45)
            punten, vlakken = k.gaas(doel)
            for q in vlakken:
                self.vlak(*(punten[i] for i in q))

    # ------------------------------------------------------------ samen

    def fijn(self):
        self.bovendeel()
        self.achterplaat()
        self.krul()
        self.blok()
        self.leeuw()
        self.kleed()
        self.koord()
        self.franje()
        self.kralen()
        self.schaal()

    def grof(self):
        """Webmodel: lijst, dekplaat en één omtrek voor krul, kop, poten en schaal."""
        m = self.m
        self.lijst([tuple(p) for p in m["lijst_web"]], m["pijler_g_m"], onder=False)
        self.lijst([tuple(p) for p in m["dekplaat_web"]], 0.0)
        self.achterplaat()
        self.rond([(w, d, h, 0) for w, d, h in m["grof"]], 2.6, 4, onder=True)
