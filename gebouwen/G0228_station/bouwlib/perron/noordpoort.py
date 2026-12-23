"""Muur, poort en hekken bij het machinegebouw (C6.2), naar 959-3218.

Een lage muur met deksteen loopt van de poort in een bocht naar het plein, met het lage sierhek erop. De poort is dezelfde als de
zuidelijke. Achter de poort ligt een erf, met een muurtje met rollaag en een spijlenhek langs de bosstrook. De onderdelen komen uit
keermuren.py en sierhek.py. Maten: [bouwdeel.keermuren.machine] in gebouw.toml.
"""
import math

from mathutils import Matrix, Vector
from mathutils.geometry import delaunay_2d_cdt

from .sierhek import Smeedwerk
from .staal import Kader, _normalen, oppervlak

RECHTOP = (0, 0, 1)


class Baan:
    """Hartlijn van een muur in de plattegrond: recht, een bocht die aan beide rechte stukken raakt, en weer recht.

    s loopt langs de lijn, van het einde aan het plein naar de poort; de normaal wijst naar de kant van de straat (links)."""

    def __init__(self, eind, b1, b0, poort, graden=5.0):
        eind, b1, b0, poort = (Vector(p) for p in (eind, b1, b0, poort))
        t0 = (b1 - eind).normalized()
        knik = Vector((b0.x, b1.y + t0.y * (b0.x - b1.x) / t0.x))               # bij de poort loopt de muur langs y
        a, c = knik - b1, b0 - knik
        w0, w1 = (math.atan2(v.y, v.x) for v in (a, c))
        n = math.ceil(abs(w1 - w0) / math.radians(graden))
        punten = [(eind, w0)]
        for i in range(n + 1):
            w = w0 + (w1 - w0) * i / n
            d = Vector((math.cos(w), math.sin(w)))
            t = a.cross(d) / (a.cross(d) - c.cross(d))
            punten.append(((1 - t) ** 2 * b1 + 2 * t * (1 - t) * knik + t * t * b0, w))
        if (poort - b0).length > 1e-4:
            punten.append((poort, w1))
        self.p = [q for q, _ in punten]
        self.n = [Vector((-math.sin(w), math.cos(w))) for _, w in punten]
        self.s = [0.0]
        for p, q in zip(self.p, self.p[1:]):
            self.s.append(self.s[-1] + (q - p).length)
        self.lang, self.bocht = self.s[-1], (self.s[1], self.s[n + 1])

    def op(self, s):
        """Punt en normaal op s. Tussen twee punten zijn de vlakken recht."""
        i = max(0, min(len(self.s) - 2, next((k for k, g in enumerate(self.s[1:]) if s <= g), len(self.s))))
        t = (s - self.s[i]) / (self.s[i + 1] - self.s[i])
        return self.p[i] + (self.p[i + 1] - self.p[i]) * t, self.n[i] + (self.n[i + 1] - self.n[i]) * max(0.0, min(1.0, t))


class Gebogen(Kader):
    """Een Kader langs een Baan: a volgt de lijn vanaf s0, b is de hoogte, c wijst naar de straat."""

    def __init__(self, B, baan, s0, z, mat="gietijzer"):
        self.baan, self.s0, self.z = baan, s0, z
        p, n = baan.op(s0)
        super().__init__(B, (*p, z), (n.y, -n.x, 0), RECHTOP, (*n, 0), mat)

    def p(self, a, b, c=0.0):
        q, n = self.baan.op(self.s0 + a)
        return Vector((*(q + n * c), self.z + b))

    def gedraaid(self, a, b=0.0):
        _, n = self.baan.op(self.s0 + a)
        n = n.normalized()
        return Kader(self.B, self.p(a, b), (*n, 0), self.b, (n.y, -n.x, 0), self.mat)

    def vlak(self, pts, mat=None):
        """Lange vlakken knikken mee op de punten van de baan; kleine blijven heel."""
        pts = [(*p, 0.0)[:3] for p in pts]
        a0, a1 = min(p[0] for p in pts), max(p[0] for p in pts)
        for g in (s - self.s0 for s in self.baan.s) if a1 - a0 > 0.15 else ():
            if a0 + 1e-5 < g < a1 - 1e-5:
                self._leg(_knip(pts, g, 1), mat)
                pts = _knip(pts, g, -1)
        self._leg(pts, mat)

    def _leg(self, pts, mat):
        q = [self.p(*p) for p in pts]
        n = (q[1] - q[0]).cross(q[-1] - q[0])
        if len(q) == 4 and n.length > 1e-9 and abs(n.normalized().dot(q[2] - q[0])) > 1e-4:      # gewrongen
            super().vlak(pts[:3], mat)
            super().vlak([pts[0], pts[2], pts[3]], mat)
        else:
            super().vlak(pts, mat)


def _knip(pts, g, kant):
    """Het deel van een bol vlak met a <= g (kant 1) of a >= g (kant -1)."""
    uit = []
    for p, q in zip(pts, pts[1:] + pts[:1]):
        fp, fq = kant * (p[0] - g), kant * (q[0] - g)
        if fp <= 1e-9:
            uit.append(p)
        if fp * fq < -1e-18 and abs(fp) > 1e-9 and abs(fq) > 1e-9:
            t = fp / (fp - fq)
            uit.append(tuple(x + t * (y - x) for x, y in zip(p, q)))
    return uit


class Noordpoort:
    def __init__(self, muren):
        self.k, self.B, self.lig, self.web = muren, muren.B, muren.lig, muren.web
        m = self.m = muren.m["machine"]
        self.t = m[muren.m["toestand"]]
        self.x, self.y, self.grond = m["hart_x_m"], self.t["poort_y_m"], self.t["grond_m"]
        self.blok = muren.m["poort"]["steen"]["blok_m"]["a_m"][1]
        eind = self.y - self.blok                                 # hier sluit de muur tegen het stootblok aan
        b0, b1 = m["bocht_m"]
        self.baan = Baan(m["eind_m"], b1, (self.x, min(b0[1], eind)), (self.x, eind))
        self.K = Kader(self.B, (self.x, self.y, self.lig.peil), (0, -1, 0), RECHTOP, (-1, 0, 0))     # a naar het plein, c naar de straat
        self.treden = self._treden()

    def _treden(self):
        """De treden van de deksteen vanaf het plein: (hoogte, [plaats van elke stijl])."""
        b0, b1 = self.baan.bocht
        einde = self.baan.lang - self.m["blok_m"]
        delen = [(0.0, b0, self.t["eind"]), (b0, min(b1, einde), self.t["bocht"]), (b1, einde, self.t["recht"])]
        uit = []
        for s0, s1, tt in delen:
            n, i = sum(k for _, k in tt), 0
            for h, k in tt:
                uit.append((h, [s0 + (s1 - s0) * j / n for j in range(i, i + k + 1)]))
                i += k
        return uit

    # --- wat vast staat: steen, metselwerk en grond (in de vorm "keermuren") -------------------------------------------------

    def vast(self):
        self.gebogen_muur()
        self.muurtje()
        self.drempel(self.K, self.grond, self.grond)
        self.erfmuur()
        self.erf()

    def gebogen_muur(self):
        k, z = self.k, self.k.m["zuid"]
        K, dik = Gebogen(self.B, self.baan, 0.0, self.lig.peil), z["steen_dik_m"]
        for i, (h, ss) in enumerate(self.treden):
            volgt = i + 1 < len(self.treden)
            p, q = ss[0], ss[-1] if volgt else self.baan.lang
            naden = [(a + b) / 2 for a, b in zip(ss, ss[1:])][1::2]
            k.deksteen(K, p - z["sprong_m"], q + (0.03 if volgt else 0.01), h, True, False, naden)
            k.muur(K, p - z["eind_m"], q - z["eind_m"] if volgt else q + 0.01, h - dik)

    def muurtje(self):
        k, m = self.k, self.m
        a0, a1 = self.y - m["gevel_y_m"] - 0.02, self.y - m["muurtje_y_m"]
        k.deksteen(self.K, a0, a1, m["muurtje_h_m"], False, True)
        k.muur(self.K, a0, a1, m["muurtje_h_m"] - k.m["zuid"]["steen_dik_m"])
        if self.t["opvulling"]:                                   # twee poeren onder het hek tussen het muurtje en de poort
            _, dik, op, hoog = k.m["noord"]["kop_m"]
            for a in self.opvul_a():
                self.K.doos(a - 0.14, a + 0.14, self.opvul_h() + op - hoog, self.opvul_h() + op, self.m["opvul_c_m"] - dik / 2, self.m["opvul_c_m"] + dik / 2, "hardsteen")

    def opvul_a(self):
        r = self.m["opvul_rand_m"]
        return self.y - self.m["muurtje_y_m"] + r, -self.blok - r

    def opvul_h(self):
        """Bovenkant van de grond onder het hek, halverwege de gevel en de poort."""
        return (self.grond + self.m["erf_h_m"]) / 2

    def drempel(self, K, h_binnen, h_buiten):
        """Rollaag tussen de vloerstenen, met een blok hardsteen onder de naad van de vleugels."""
        q = self.k.m["poort"]["drempel"]
        (b, a1), (c0, c1), op = q["a_m"], q["c_m"], q["op_m"]
        for x0, x1, mat in ((-a1, -b, "rollaag"), (-b, b, "hardsteen"), (b, a1, "rollaag")):
            mat = ("baksteen" if self.web else "perron_rollaag") if mat == "rollaag" else mat
            K.vlak([(x0, h_buiten + op, c1), (x1, h_buiten + op, c1), (x1, h_binnen + op, c0), (x0, h_binnen + op, c0)], mat)

    # --- de muur langs het erf ----------------------------------------------------------------------------------------------

    def erflijn(self):
        """De knikpunten. Schuift de poort, dan schuift het eerste stuk mee en blijft het tweede in zijn lijn."""
        e = self.m["erfmuur"]
        p = [Vector(q) for q in e["punten_m"]]
        dy = self.y - self.m["tekening"]["poort_y_m"]
        r = p[2] - p[1]
        p[0].y += dy
        p[1] += r * (dy / r.y)
        return p

    def erfstukken(self):
        """Per recht stuk: (Kader, lengte, koppen). a loopt langs de muur, c wijst naar de bosstrook."""
        lijn, uit = self.erflijn(), []
        for i, (p, q, koppen) in enumerate(zip(lijn, lijn[1:], self.m["erfmuur"]["kop_m"])):
            lang = (q - p).length
            r = (q - p) / lang
            koppen = sorted(lang - s for s in koppen) if not i else koppen                      # het eerste stuk telt vanaf de knik
            uit.append((Kader(self.B, (*p, self.lig.peil), (*r, 0), RECHTOP, (r.y, -r.x, 0)), lang, [s for s in koppen if s > self.m["erfmuur"]["vrij_m"]]))
        return uit

    def erfmuur(self):
        k, e = self.k, self.m["erfmuur"]
        kb, kd, op, dik = k.m["noord"]["kop_m"]
        h, half, hoog, onder, hoek = e["h_m"], e["half_m"], k.m["noord"]["rollaag_m"][1], k.m["noord"]["muur_onder_m"], e["hoek_m"]
        stukken, lijn = self.erfstukken(), self.erflijn()
        steen = "baksteen" if self.web else "perron_rollaag"
        for i, (K, lang, koppen) in enumerate(stukken):
            a0, a1 = hoek if i else 0.0, lang - (hoek if i < len(stukken) - 1 else 0.0)
            K.vlak([(a0, h, half), (a1, h, half), (a1, h, -half), (a0, h, -half)], steen)
            K.vlak([(a0, h - hoog, half), (a1, h - hoog, half), (a1, h, half), (a0, h, half)], "baksteen")
            K.vlak([(a1, h - hoog, -half), (a0, h - hoog, -half), (a0, h, -half), (a1, h, -half)], "baksteen")
            if i == len(stukken) - 1:
                K.vlak([(a1, onder, half), (a1, onder, -half), (a1, h, -half), (a1, h, half)], "baksteen")
            for s in koppen:
                if self.web:
                    K.doos(s - kb / 2, s + kb / 2, h - dik, h + op, -kd / 2 - 0.005, kd / 2 + 0.005, "hardsteen")
                    continue
                f = 0.012
                K.plaat([(s - kb / 2, h + op - dik), (s + kb / 2, h + op - dik), (s + kb / 2, h + op - f), (s + kb / 2 - f, h + op), (s - kb / 2 + f, h + op), (s - kb / 2, h + op - f)],
                        -kd / 2 - 0.005, kd / 2 + 0.005, "hardsteen")
        # Het metselwerk onder de rollaag loopt door langs de knikken. _normalen wijst links van de lijn, c rechts.
        buiten = [p - Vector(n) * half for p, n in zip(lijn, _normalen(lijn))]
        for p, q in zip(buiten, buiten[1:]):
            self.B.vlak("baksteen", [(*p, self.lig.z(onder)), (*q, self.lig.z(onder)), (*q, self.lig.z(h - hoog)), (*p, self.lig.z(h - hoog))])
        for i in range(1, len(lijn) - 1):
            self.hoeksteen(lijn[i], stukken[i - 1][0], stukken[i][0], h + op, dik, onder)

    def hoeksteen(self, knik, K0, K1, h, dik, onder):
        """Twee stukken hardsteen met de naad op de deellijn, en aan de buitenkant een verdikking met een pijler eronder."""
        e, B = self.m["erfmuur"], self.B
        half, lang, (d, uit) = e["half_m"] + 0.005, e["hoek_m"], e["verdikking_m"]
        r0, r1, n0, n1 = (v.xy for v in (K0.a, K1.a, K0.c, K1.c))
        deel = (n0 + n1).normalized()
        binnen = knik - deel * (half / deel.dot(n0))
        voor = [knik - r0 * lang - n0 * half, knik - r0 * lang + n0 * half, knik - r0 * d + n0 * half, knik - r0 * (d - 0.02) + n0 * uit]
        na = [knik + r1 * (d - 0.02) + n1 * uit, knik + r1 * d + n1 * half, knik + r1 * lang + n1 * half, knik + r1 * lang - n1 * half]
        midden = (voor[-1] + na[0]) / 2
        z0, z1 = self.lig.z(h - dik), self.lig.z(h)
        naad = (r0 + r1).normalized() * (0.0 if self.web else 0.002)

        def zuil(om, z0, z1, mat, top=True, rand=lambda i: True):
            om = om[::-1] if oppervlak([tuple(p) for p in om]) < 0 else om
            if top:
                B.vlak(mat, [(*p, z1) for p in om])
            for i, (p, q) in enumerate(zip(om, om[1:] + om[:1])):
                if rand(i):
                    B.vlak(mat, [(*p, z0), (*q, z0), (*q, z1), (*p, z1)])
        zuil([binnen - naad, *voor, midden - naad], z0, z1, "hardsteen")
        zuil([midden + naad, *na, binnen + naad], z0, z1, "hardsteen")
        if not self.web:
            r = naad * 2
            zuil([binnen - r, midden - r, midden + r, binnen + r], z0, z1 - 0.005, "perronvoeg")
        zuil([voor[2], voor[3], na[0], na[1]], self.lig.z(onder), z0, "baksteen", top=False)

    # --- de grond -------------------------------------------------------------------------------------------------------------

    def erf(self):
        """Het erf achter de poort. Tegen de muren loopt het door tot in het metselwerk; bij de poort ligt het zo hoog als de straat."""
        e, g, h = self.m["erf"], self.grond, self.m["erf_h_m"]
        c = self.x - self.k.m["poort"]["drempel"]["c_m"][0]
        lijn = self.erflijn()
        p1 = self.k.m["poort"]["steen"]["vloer_m"]["a_m"] + 0.6
        rand = [(c, lijn[0].y, g), *((*p, h) for p in lijn[1:4]), *((x, y, h) for x, y in e["rand_m"]), (c, e["rand_m"][-1][1], h), (c, self.m["gevel_y_m"], h),
                (c, self.t["grond_tot_y_m"], g), (c, self.y - p1 + 0.35, g)]
        self.net(rand, [(c + e["vlak_na_m"], y, h) for y in (lijn[0].y + 0.3, self.y, e["rand_m"][-1][1] - 0.3)], e["mat"])
        self.net([tuple(p) for p in e["talud_m"]], [], e["mat"])
        for x0, x1, y0, y1, hoog in e["vlak_m"]:
            z, z0 = self.lig.z(hoog), self.lig.z(0.5)
            self.B.vlak(e["mat"], [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)])
            for p, q in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1))):                    # de opstand onder de schutting
                self.B.vlak(e["mat"], [(*p, z0), (*q, z0), (*q, z), (*p, z)])

    def net(self, rand, punten, mat):
        """Een vlak met een hoogte per punt, in driehoeken."""
        alle = rand + punten
        n = len(rand)
        co, _, drie, bron, _, _ = delaunay_2d_cdt([Vector(p[:2]) for p in alle], [(i, (i + 1) % n) for i in range(n)], [list(range(n))], 1, 1e-5)
        for f in drie:
            q = [Vector((*co[i], self.lig.z(alle[bron[i][0]][2]))) for i in f]
            self.B.vlak(mat, q if (q[1].xy - q[0].xy).cross(q[2].xy - q[0].xy) > 0 else q[::-1])

    # --- ijzerwerk --------------------------------------------------------------------------------------------------------------

    def hekken(self):
        self.poort()
        k = self.k
        for naam, f in (("sierhek_machine", self.sierhek), ("spijlenhek_machine", self.spijlenhek)):
            k.maak(naam, lambda _, f=f: f())
            k.zet(naam, Matrix())
        for K, plaatsen in self.erfstijlen():
            for s, r in plaatsen:
                k.zet("spijlenhek_stijl", self.staat(K, s, 0.0, self.m["erfmuur"]["h_m"], r))
        if self.t["opvulling"]:
            for a in self.opvul_a():
                k.zet("spijlenhek_stijl", self.staat(self.K, a, self.m["opvul_c_m"], self.opvul_h()))

    @staticmethod
    def staat(K, a, c, h, richting=None):
        """Plaatsing van een losse vorm (a = x, b = z, c = -y) op a, c en hoogte h in een Kader."""
        r = (richting or K.a).normalized()
        p = K.p(a, h, c)
        return Matrix([(r.x, -r.y, 0, p.x), (r.y, r.x, 0, p.y), (0, 0, 1, p.z), (0, 0, 0, 1)])

    def poort(self):
        k, p = self.k, self.k.m["poort"]
        op = Matrix.Translation((self.x, self.y, self.lig.z(self.grond - p["steen"]["grond_m"]))) @ Matrix.Rotation(-math.pi / 2, 4, "Z")
        voor = op @ Matrix.Translation((0, -p["draai_m"][1], 0))
        k.zet("poort_vleugel", voor)
        k.zet("poort_vleugel", voor @ Matrix.Rotation(math.pi, 4, "Z"))
        k.zet("poort_midden", voor)
        k.zet("poort_stijlen", op)

    def sierhek(self):
        """Het lage hek op de gebogen muur. De vakken zijn korter dan die van de zuidelijke muur; de spijlen schikken zich."""
        k, s, m = self.k, self.k.m["sierhek"], self.k.soorten()["laag"]
        regels, eerste = m["regel_h_m"], m["eerste_m"]
        vorige = None
        for i, (h, ss) in enumerate(self.treden):
            op = lambda a: Gebogen(self.B, self.baan, a, self.lig.z(h))
            for j, (p, q) in enumerate(zip(ss, ss[1:])):
                K, lang = op(p), q - p
                n = 2 * round((lang - 2 * eerste) / m["stap_m"] / 2) + 1
                S = Smeedwerk(K, {**s, "vak_m": lang}, {**m, "spijlen": n, "stap_m": (lang - 2 * eerste) / (n - 1)})
                S.vak()
                S.stijl()
                if self.web:
                    continue
                hoger = j == len(ss) - 2 and i + 1 < len(self.treden) and self.treden[i + 1][0] > h
                S.punt_onder(lang - eerste, regels[0] - 0.02, regels[0] - 0.05 - s["vorm"]["onder_dun_m"][1][1] if hoger else 0.0)
                if j or vorige == h:
                    [S.door(r) for r in regels]
                elif vorige is None:
                    [S.lasstrip(r, 1, m) for r in regels]
                else:
                    k.over_sprong(K)
            vorige = h
        self.bij_poort(op(ss[-1]), Smeedwerk(op(ss[-1]), s, m), m)

    def bij_poort(self, K, S, m):
        """De laatste stijl staat naast het stootblok; drie regels lopen erboven door tot de poortstijl."""
        p = self.k.m["poort"]
        tot = self.m["blok_m"] + self.blok - p["stijl_a_m"] - p["vast_m"][0] / 2
        S.stijl()
        w, rr = S.s["stijl_m"][0] / 2, m["regel_h_m"]
        for r in rr[1:]:
            S.regel((-w, r), (tot, r))
        if self.web:
            return
        S.lasstrip(rr[0], -1, m)
        n = round((tot - m["eerste_m"]) / m["stap_m"])
        for i in range(n):
            a = m["eerste_m"] + i * (tot - m["eerste_m"]) / n
            S.dun(a, rr[1] - S.o)
            for r in (rr[1], rr[3]):
                S.klink(a, r)

    def erfstijlen(self):
        """Per recht stuk de plaatsen van de hekstijlen, met op de knikken de richting van de deellijn."""
        stukken, uit = self.erfstukken(), []
        for i, (K, lang, koppen) in enumerate(stukken):
            uit.append((K, [(s, None) for s in koppen]))
            if i < len(stukken) - 1:
                uit[-1][1].append((lang, K.a + stukken[i + 1][0].a))
        return uit

    def spijlenhek(self):
        k, q = self.k, self.k.m["spijlenhek"]
        punten = [K.p(s, self.m["erfmuur"]["h_m"]) for K, plaatsen in self.erfstijlen() for s, _ in plaatsen]
        paren = list(zip(punten, punten[1:]))
        if self.t["opvulling"]:
            a0, a1 = self.opvul_a()
            paren.append(tuple(self.K.p(a, self.opvul_h(), self.m["opvul_c_m"]) for a in (a0, a1)))
        eerste, stap = q["spijl_eerste_m"], (k.m["noord"]["stap_m"] - 2 * q["spijl_eerste_m"]) / (q["spijlen"] - 1)
        for p, r in paren:
            lang = (r - p).length
            a = (r - p) / lang
            k.spijlvak(Kader(self.B, p, a, RECHTOP, (a.y, -a.x, 0)), lang, round((lang - 2 * eerste) / stap) + 1, eerste)
