"""Het siersmeedijzeren hek op de zuidelijke keermuur (C6.1): lage en hoge vakken, stijlen met een krul, en de poort.

Maten: [bouwdeel.keermuren.sierhek] en [bouwdeel.keermuren.poort] in gebouw.toml, van HUA 959-3223 en 959-3224 (1:5). Een vak
loopt van stijl tot stijl en is een vorm met veel plaatsen. Dunne en dikke spijlen wisselen elkaar af; alle versiering hoort bij
een halve boog, van een dunne spijl naar de dikke spijl of de stijl ernaast. In het kader loopt a langs het hek, b omhoog en
wijst c naar de kijker: vanaf de stationskant, bij de poort vanaf het plein.
"""
import math

from .staal import Kader, _normalen, rondje, vereenvoudigd

FIJN = 0.0010                       # zoveel mag een nagetekende omtrek van de punten uit de scan afwijken


def heel(half):
    """Volle omtrek uit een halve: rechts omhoog, links weer omlaag."""
    return [tuple(p) for p in half] + [(-x, y) for x, y in half[::-1] if abs(x) > 1e-9]


class Smeedwerk:
    """Regels, spijlen en bladen in een kader K. m beschrijft het soort hek: hoogten van de regels, punten en gedraaide stukken."""

    def __init__(self, K, s, m, regel=None):
        self.K, self.s, self.v, self.m = K, s, s["vorm"], m
        self.r = regel or s["regel_m"]
        self.o = self.r["hoog_m"] / 2
        self.web = getattr(K.B, "web", False)
        self.klein = not self.web and K.B.detail >= 2
        self.top = m["regel_h_m"][-1] + self.o
        self.c = s["diep_m"] / 2

    # --- bouwstenen -----------------------------------------------------------------------------------------------------

    def ringen(self, a, rijen, kop0=False, kop1=False):
        """Rechthoekige staaf met wisselende maat: (halve breedte, halve diepte, hoogte). Een punt heeft breedte 0."""
        rr = [[(a + x * w, h, z * d) for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))] for w, d, h in rijen]
        for (w0, _, _), (w1, _, _), r0, r1 in zip(rijen, rijen[1:], rr, rr[1:]):
            for i in range(4):
                j = (i + 1) % 4
                self.K.vlak([r0[i], r0[j], r1[0]] if w1 == 0 else [r0[0], r1[j], r1[i]] if w0 == 0 else [r0[i], r0[j], r1[j], r1[i]])
        if kop0:
            self.K.vlak(rr[0][::-1])
        if kop1:
            self.K.vlak(rr[-1])

    def klink(self, a, h, c=None, r=None):
        """Klinkbout door en door: aan de voorkant een zeszijdige kop, aan de achterkant een vierzijdige."""
        if self.klein:
            c, r, d = c or self.r["vlak_m"][1], r or self.s["klink_m"], self.s["klink_h_m"]
            for n, k in ((6, 1), (4, -1)):
                rand = rondje((a, h), r, n)[::k]
                for p, q in zip(rand, rand[1:] + rand[:1]):
                    self.K.vlak([(*p, k * c), (*q, k * c), (a, h, k * (c + d))])

    def zijklink(self, a, h, kant):
        r, d = self.s["vorm"]["zijklink_m"]
        rand = [(h - r, 0), (h, r), (h + r, 0), (h, -r)][::-kant]
        for p, q in zip(rand, rand[1:] + rand[:1]):
            self.K.vlak([(a, *p), (a, *q), (a + kant * d, h, 0)])

    def regel(self, p, q):
        """Twee U-ijzers met de spijlen ertussen, van p naar q (a, h)."""
        (c0, c1), c2, o, u = self.r["vlak_m"], self.r["rand_m"], self.o, self.r["flens_m"]
        if self.web:
            self.K.strip(p, q, 2 * o, -c1, c1)
            return
        U = [(-o, c0), (-o, c2), (-o + u, c2), (-o + u, c1), (o - u, c1), (o - u, c2), (o, c2), (o, c0)]
        self.K.veeg([p, q], U)
        self.K.veeg([p, q], [(n, -c) for n, c in U])

    def blad(self, punten, a, h, kant, omlaag=False):
        """Uitgesmede strip: omtrek vanaf (a, h), naar kant toe en omhoog of omlaag."""
        self.K.plaat([(a + kant * x, h - y if omlaag else h + y) for x, y in vereenvoudigd([tuple(p) for p in punten], FIJN)], -self.c, self.c)

    # --- spijlen --------------------------------------------------------------------------------------------------------

    def dun(self, a, van=None):
        """Vierkante spijl met een gedraaid stuk van vier wendingen. van: begin zonder punt, voor de spijl bij een sprong."""
        w, c, (g0, g1), t = self.s["spijl_dun_m"] / 2, self.c, self.m["gedraaid_m"], self.top + self.m["top_dun_m"]
        if self.web:
            self.K.doos(a - w, a + w, self.m["onder_dun_m"][-1][1], t + self.v["spies_dun_m"][2], -c, c, dicht=False)
            return
        if van is None:
            self.punt_onder(a)
        self.ringen(a, [(w, c, van if van is not None else self.m["onder_dun_m"][0][1]), (w, c, g0)])
        n = self.s["wendingen"] * self.s["wending_delen"]
        ring = lambda k: [(a + w * (x * math.cos(k) - z * math.sin(k)), w * (x * math.sin(k) + z * math.cos(k)))
                          for x, z in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        vorig = ring(0)
        for k in range(1, n + 1):
            nu, h0, h1 = ring(2 * math.pi * self.s["wendingen"] * k / n), g0 + (g1 - g0) * (k - 1) / n, g0 + (g1 - g0) * k / n
            for i in range(4):                                   # twee driehoeken: het vlak is gedraaid
                j = (i + 1) % 4
                p, q, r, s = [(x, h, z) for (x, z), h in ((vorig[i], h0), (vorig[j], h0), (nu[j], h1), (nu[i], h1))]
                self.K.vlak([p, q, s])
                self.K.vlak([q, r, s])
            vorig = nu
        self.ringen(a, [(w, c, g1), (w, c, t)])
        x, y0, y1 = self.v["spies_dun_m"]
        self.K.plaat([(a + p, t + y) for p, y in heel(self.v["punt_dun_m"])], -c, c, rand=lambda p, q: max(p[1], q[1]) > t + 1e-6)
        self.ringen(a, [(x, x * 0.8, t + y0), (0, 0, t + y1)])

    def punt_onder(self, a, tot=None, verschoven=0.0):
        (w, h0), (e, h1) = self.m["onder_dun_m"]
        d = verschoven
        self.ringen(a, [(e, e, h1 + d), (w, self.c, h0 + d)] + ([(w, self.c, tot)] if tot else []), kop0=True)

    def dik(self, a):
        """Platte spijl met een lelie."""
        w, c, t, onder = self.s["spijl_dik_m"] / 2, self.c, self.top + self.m["top_dik_m"], self.m["onder_dik_m"]
        if self.web:
            self.K.doos(a - w, a + w, onder[-1][1], t + self.v["spies_dik_m"][-1][2], -c, c, dicht=False)
            return
        band, spies = self.v["band_dik_m"], self.v["spies_dik_m"]
        self.ringen(a, [(x, c * min(1.0, x / w), h) for x, h in onder[::-1]] + [(w, c, t + band[0][1])], kop0=True)
        self.ringen(a, [(x, c + (x - w) * 0.9, t + h) for x, h in band], kop1=True)
        self.K.plaat([(a + x, t + h) for x, h in heel(self.v["blad_dik_m"])], -c, c)
        self.ringen(a, [(x, d, t + h + (0 if x else self.m["spits_m"])) for x, d, h in spies])

    # --- versiering, per halve boog -------------------------------------------------------------------------------------

    def schuin(self, a, b, h0, h1):
        """Strip van (a, h0) naar (b, h1), boven en onder een stukje recht."""
        d, k = self.s["strook_m"] / 2, self.s["knik_m"]
        c, k = self.c, math.copysign(k, h1 - h0)
        self.K.veeg([(a, h0), (a, h0 + k), (b, h1 - k), (b, h1)], [(-d, -c), (d, -c), (d, c), (-d, c)])

    def driehoeken(self, a, kant, rand):
        """De schuine strippen in de smalle banen boven en onder, met de krulletjes die eruit doorlopen."""
        if not self.klein:
            return
        v, o, (r1, r2, *_, r4, r5) = self.v, self.o, self.m["regel_h_m"]
        d, w = self.s["strook_m"] / 2, self.s["spijl_dun_m"] / 2
        bij, ver = a + kant * (w + d), rand - kant * d
        self.schuin(ver, bij, r5 - o, r4 + o)
        self.schuin(bij, ver, r2 - o, r1 + o)
        e = self.m["krulblad_m"]
        self.blad([(x, y + (e if y else 0)) for x, y in v["krulblad_m"]], rand, r5 + o, -kant)
        if e:
            self.zijklink(rand - kant * 0.0085, r5 + 0.040, -kant)
        self.blad(v["pootje_m"], rand, r1 - o, -kant, True)
        self.blad(v["haakje_m"], a, r4 - o, kant, True)

    def lelie(self, rand, naar, h, onder=True):
        """De grote bladen op en onder de regel op +2,37, aan een dikke spijl of stijl."""
        if self.klein:
            self.blad(self.v["lelieblad_m"], rand, h + self.o, naar)
            self.zijklink(rand + naar * 0.0085, h + 0.040, naar)
            if onder:
                self.blad(self.v["shaak_m"], rand, h - self.o, naar, True)

    def hart(self, a, kant, h):
        """Het halve hart om een dunne spijl, op de regel met hart h; de maten gelden voor een regel op +0,41."""
        if not self.klein:
            return
        v, e, d = self.v, h - 0.41, self.s["strook_m"] / 2
        self.blad(v["hart_blad_m"], a, e, kant)
        self.blad(v["hart_onder_m"], a, e, kant)
        lijn = vereenvoudigd([tuple(p) for p in v["hart_lus_m"]], 0.0012)
        ns = _normalen(lijn)
        mid = [(a + kant * (x + n[0] * -d), e + y + n[1] * -d) for (x, y), n in zip(lijn, ns)]
        self.K.veeg(mid, [(-d, -self.c), (d, -self.c), (d, self.c), (-d, self.c)], kop0=True, kop1=True)
        for q in (0.065, 0.270):
            self.zijklink(a + kant * 0.0158, h + q, kant)

    def boog(self, a, kant, rand):
        """Alles tussen de dunne spijl op a en de zijkant van zijn buur op rand."""
        rr = self.m["regel_h_m"]
        self.driehoeken(a, kant, rand)
        if len(rr) == 4:
            if self.klein:
                self.blad(self.v["haakje_m"], a, rr[1] + self.o, kant)
        else:
            self.lelie(rand, -kant, rr[2])
            self.hart(a, kant, rr[1])

    # --- vakken ---------------------------------------------------------------------------------------------------------

    def spijl_a(self):
        return [self.m["eerste_m"] + i * self.m["stap_m"] for i in range(self.m["spijlen"])]

    def vak(self):
        """Een vak van stijl tot stijl, met a = 0 op het hart van de linker stijl. De punt van de laatste spijl staat apart."""
        w, d = self.s["stijl_m"][0] / 2, self.s["spijl_dik_m"] / 2
        a0, a1, aa, rr = w, self.s["vak_m"] - w, self.spijl_a(), self.m["regel_h_m"]
        for h in rr:
            self.regel((a0, h), (a1, h))
        laag = len(rr) == 4
        for i, a in enumerate(aa):
            if i % 2:
                self.dik(a)
            else:
                self.dun(a, rr[0] - self.o if laag and i == len(aa) - 1 and not self.web else None)
                self.boog(a, -1, aa[i - 1] + d if i else a0)
                self.boog(a, 1, aa[i + 1] - d if i < len(aa) - 1 else a1)
            for k, h in enumerate(rr):
                if i % 2 or k in ((0, 3) if laag else (0, 2, 4)):
                    self.klink(a, h)

    def rest(self, eind):
        """Het laatste stuk op de dwarsmuur, na een hoog vak: een dikke en een dunne spijl tot de poortstijl op eind."""
        a0, rr = self.s["vak_m"] - self.s["stijl_m"][0] / 2, self.m["regel_h_m"]
        p = self.spijl_a()[-1] + self.m["stap_m"]
        q = p + self.m["stap_m"]
        for h in rr:
            self.regel((a0, h), (eind, h))
            self.klink(p, h)
        self.dik(p)
        self.dun(q)
        self.boog(q, -1, p + self.s["spijl_dik_m"] / 2)
        self.boog(q, 1, eind)
        for h in rr[::2]:
            self.klink(q, h)

    # --- stijlen --------------------------------------------------------------------------------------------------------

    def band(self, lijn, dik, breed, kop0=False, kop1=False, a=0.0):
        """Strip in de doorsnede (c, h) met per punt een halve dikte en een halve breedte."""
        D = self.K.gedraaid(a)
        rr = [[(p[0] + n[0] * u * t, p[1] + n[1] * u * t, z * w) for u, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
              for p, n, t, w in zip(lijn, _normalen(lijn), dik, breed)]
        for r0, r1 in zip(rr, rr[1:]):
            for i in range(4):
                j = (i + 1) % 4
                D.vlak([r0[i], r0[j], r1[j], r1[i]])
        if kop0:
            D.vlak(rr[0][::-1])
        if kop1:
            D.vlak(rr[-1])

    def krul(self, top, schaal, breed, van, half, a=0.0, c=0.0):
        """De krul op een stijl: de staaf wordt een strip die naar voren oprolt en naar het hart toe steeds breder wordt."""
        def op(i):
            (i0, b0), (i1, b1) = next((p, q) for p, q in zip(breed, breed[1:]) if p[0] <= i <= q[0])
            return (b0 + (b1 - b0) * (i - i0) / (i1 - i0)) / 2
        pt = [(c - x * schaal, top + h * schaal, min(d * schaal, half), op(i)) for i, (x, h, d) in enumerate(self.v["krul_m"])]
        pt = [(c, van, half, breed[0][1] / 2)] + [p for p in pt if p[1] > van + 0.003 or p[0] != pt[0][0] and p[1] > van + 0.003]
        self.band([p[:2] for p in pt], [p[2] for p in pt], [p[3] for p in pt], kop1=True, a=a)

    def stijl(self):
        """Hoofdstijl op a = 0: uitgekeept voor de regels, met een voet, een krul en een schoor naar achteren."""
        K, s, (b, d) = self.K, self.s, self.s["stijl_m"]
        w, e, top = b / 2, d / 2, self.top + self.m["krul_h_m"]
        if self.web:
            K.doos(-w, w, 0, top, -e, e)
            p, q = self.m["schoor_m"][0], self.m["schoor_m"][3]
            K.gedraaid(0).strip((-p[0], p[1]), (-q[0], q[1]), 0.015, -0.018, 0.018)
            return
        van = max(self.top, top + self.v["krul_m"][0][1] * self.v["krul_schaal"])
        voet = s["voet_m"]
        om = [(e, voet[-1][2])] + [p for h in self.m["regel_h_m"] for p in ((e, h - self.o), (self.c, h - self.o), (self.c, h + self.o), (e, h + self.o))]
        om = [p for i, p in enumerate(om) if not i or p != om[i - 1]]
        if van > self.top + 1e-6:
            om.append((e, van))
        zij = om + [(-c, h) for c, h in om[::-1]]
        K.gedraaid(0).plaat(zij, -w, w, rand=lambda p, q: p[1] != q[1])
        self.ringen(0, voet)
        self.krul(top, self.v["krul_schaal"], self.v["krul_breed_m"], van, e)
        self.schoor(self.m["schoor_m"], self.m["schoorbout_h_m"], s["schoor"]["strip_m"], s["schoor"]["anker_m"], e)

    def schoor(self, lijn, hb, strip, anker, e, a=0.0):
        """Schoor van plat ijzer achter de stijl (c-): boven een krul, onder een voet met een oog om de ankerbout."""
        q = self.s["schoor"]
        x0 = lijn[0][0] - q["krul_m"][0][0]
        krul = [(-x - x0, hb + h) for x, h in q["krul_m"]][::-1]
        dik = [t * strip[1] / q["krul_dik_m"][0] / 2 for t in q["krul_dik_m"][::-1]]
        lijn = krul + [(-x, h) for x, h in lijn if h < hb - 1e-6]
        self.band(lijn, dik + [strip[1] / 2] * (len(lijn) - len(dik)), [strip[0] / 2] * len(lijn), True, True, a)
        K, (y, r, d) = self.K, q["bout_m"]
        for t in (-y, y):
            K.stang((a, hb + t, e), (a, hb + t, e + d), r, 6, True)
            K.stang((a, hb + t, -e - strip[1] - d), (a, hb + t, -e - strip[1]), r, 6, True)
        x, ro, rm, hm, rd, hd = anker
        z = lijn[-2][1]
        K.stang((a, z - strip[1] / 2, -x), (a, z + strip[1] / 2, -x), ro, 10, True)
        K.stang((a, z + strip[1] / 2, -x), (a, z + strip[1] / 2 + hm, -x), rm, 6, True)
        K.stang((a, z + strip[1] / 2 + hm, -x), (a, z + strip[1] / 2 + hd, -x), rd, 6, True)

    # --- regels over een stijl ------------------------------------------------------------------------------------------

    def door(self, h):
        w = self.s["stijl_m"][0] / 2
        self.regel((-w, h), (w, h))
        self.klink(0, h)

    def lasstrip(self, h, kant, m, over=True, stijl=0.0):
        """Bij een hoek of een einde: een platte strip in de U, met een vulstuk en twee klinkbouten. stijl: zijkant van een andere stijl."""
        s, K, c1 = self.s["strip_m"], self.K, self.r["vlak_m"][1]
        w, o, q = self.s["stijl_m"][0] / 2, self.o, self.o - self.r["flens_m"]
        x = lambda a: stijl + kant * a
        if over:
            for k in (-1, 1):
                K.doos(-kant * s["over_m"], kant * w, h - o, h + o, k * self.c, k * (c1 + s["dik_m"]))
            self.klink(0, h, c1 + s["dik_m"])
        if not self.klein:
            return
        nul = w if stijl else 0.0
        for k in (-1, 1):
            K.doos(x(w - nul), x(s["tot_m"] - nul), h - q, h + q, k * c1, k * (c1 + s["dik_m"]), dicht=False)
        bb = [m["eerste_m"] - i * m["strip_klink_m"] - nul for i in (1, 2)]
        for b in bb:
            self.klink(x(b), h, c1 + s["dik_m"])
        a0, a1 = sorted((x(bb[1] - s["vulling_m"]), x(bb[0] + s["vulling_m"])))
        K.plaat([(a0, h - o), (a1, h - o), (a1, h + o), (a0, h + o)], -self.c, self.c, voor=False, achter=False)

    def eindplaat(self, h, kant):
        """Bij een sprong: de regel eindigt als plaatje met afgeschuinde hoeken en een rozet op de stijl."""
        (b, f, r, d), e, o = self.s["eindplaat_m"], self.s["stijl_m"][1] / 2, self.o
        om = [(kant * self.s["stijl_m"][0] / 2, h - o), (kant * self.s["stijl_m"][0] / 2, h + o), (-kant * (b - f), h + o), (-kant * b, h + o - f),
              (-kant * b, h - o + f), (-kant * (b - f), h - o)]
        for k in (-1, 1):
            c0, c1 = sorted((k * (e + 0.0002), k * (e + self.r["flens_m"])))
            self.K.plaat(om, c0, c1)
        if self.klein:
            for k in (-1, 1):
                c = k * (e + self.r["flens_m"])
                self.K.stang((0, h, c), (0, h, c + k * d), r, 8, True)
                self.K.stang((0, h, c + k * d), (0, h, c + 2 * k * d), r * 0.55, 6, True)


class Poort(Smeedwerk):
    """De dubbele poort. a vanaf het hart, hoogten boven peil, c naar het plein; de vleugels hangen 110 mm voor de vaste stijlen."""

    def __init__(self, K, s, p):
        super().__init__(K, s, p, p["regel_m"])
        self.p = p

    def vleugel(self):
        """Rechter vleugel, met c = 0 in zijn eigen vlak; de linker is dezelfde, een halve slag gedraaid."""
        p, (a0, a1), rr, d = self.p, self.p["vleugel_a_m"], self.p["regel_h_m"], self.s["spijl_dik_m"] / 2
        aa = [a0 + p["eerste_m"] + i * p["stap_m"] for i in range(p["spijlen"])]
        kast = p["slot"]["kast_m"]["a_m"][1]
        for h in rr:
            self.regel((a0, h), (a1, h))
            for a in (a0 + 0.0305, p["slot"]["klink_a_m"][-1] if h == rr[2] else a0 + 0.0715, a1 - 0.0715, a1 - 0.0305):
                self.klink(a, h)
            for a in (-0.0825, -0.0415, 0.0415, 0.0825) if h in rr[:2] else ():
                self.klink((a0 + a1) / 2 + a, h)
        for i, a in enumerate(aa):
            (self.dik if i % 2 else self.dun)(a)
            for h in rr if i % 2 else (rr[0], rr[2], rr[3]):
                self.klink(a, h)
            if i % 2 == 0:
                for k in (-1, 1):
                    j = i + k
                    rand = aa[j] - k * d if 0 <= j < len(aa) else (a0 if k < 0 else a1)
                    self.lelie(rand, -k, rr[2], onder=rand > kast)
                    self.hart(a, k, rr[1])
        self.kruisen(a0, a1)
        if self.klein:                                            # kraag waar de eerste spijl op de regel staat en onder de slotkast begint
            onder = p["slot"]["kast_m"]["h_m"][0]
            for h0, h1 in ((rr[2] + self.o, rr[2] + self.o + 0.007), (onder - 0.009, onder)):
                self.K.doos(aa[0] - 0.011, aa[0] + 0.011, h0, h1, -0.011, 0.011)

    def kruisen(self, a0, a1):
        q = self.p["kruis"]
        (hx, hy), h1 = q["half_m"], self.p["regel_h_m"][1]
        h = h1 - hy
        S = Smeedwerk(self.K, self.s, self.m, q["regel_m"])
        lang, o, g = math.hypot(hx, hy), self.o, q["plaat_m"]
        for x in q["hart_a_m"]:
            hart = a0 + x
            for i in (-1, 1):
                for j in (-1, 1):
                    S.regel(*[(hart + i * hx * t / lang, h + j * hy * t / lang) for t in (q["begin_m"] if self.klein else (0.0, lang))])
            if not self.klein:
                continue
            kwart = [tuple(t) for t in q["hartplaat_m"]]
            half = [(x_, -y) for x_, y in kwart][:-1] + kwart[::-1]
            self.K.plaat([(hart + x_, h + y) for x_, y in heel(half)], -g, g)
            for i in (-1, 1):
                self.klink(hart, h + i * 0.0705, g)
                for j in (-1, 1):
                    for kx, ky in q["klink_m"]:
                        S.klink(hart + i * kx, h + j * ky)
            self.roos(hart, h, g)
        if not self.klein:
            return
        for j in (-1, 1):                                         # hoekplaten en de platen halverwege, boven en onder
            r = h + j * (hy - o)
            for i, a in ((1, a0), (-1, a1)):
                self.K.plaat([(a + i * x, r - j * y) for x, y in q["hoekplaat_m"]], -g, g)
            m = (a0 + a1) / 2
            self.K.plaat([(m + x, h + j * (hy - y)) for x, y in heel(q["middenplaat_m"][::-1])], -g, g)
            for y in (0.0355, 0.070):
                self.klink(m, h + j * (hy - y), g)
            uit = q["hart_a_m"][0] - hx                           # de hartlijnen snijden elkaar in de stijl
            for i, a in ((1, a0 + uit), (-1, m), (1, m), (-1, a1 - uit)):
                for x, y in q["klink_m"]:
                    S.klink(a + i * x, h + j * (hy - y))

    def roos(self, a, h, c):
        r, ri, n = self.p["kruis"]["roos_m"]
        buiten = [(a + r * (1 if k % 2 else 0.80) * math.cos(math.pi * k / n), h + r * (1 if k % 2 else 0.80) * math.sin(math.pi * k / n)) for k in range(2 * n)]
        binnen = [(a + ri * math.cos(math.pi * k / n), h + ri * math.sin(math.pi * k / n)) for k in range(0, 2 * n, 2)]
        for k in (-1, 1):
            for i in range(n):
                p, q, s = buiten[2 * i], buiten[2 * i + 1], buiten[(2 * i + 2) % (2 * n)]
                u, v = binnen[i], binnen[(i + 1) % n]
                for f in ([(*p, c + 0.004), (*q, c + 0.006), (*u, c + 0.010)], [(*u, c + 0.010), (*q, c + 0.006), (*v, c + 0.010)],
                          [(*q, c + 0.006), (*s, c + 0.004), (*v, c + 0.010)], [(*u, c + 0.010), (*v, c + 0.010), (a, h, c + 0.017)]):
                    self.K.vlak([(x, y, k * z) for x, y, z in f][::k])

    def midden(self):
        """Middenstijl van twee hoekstalen met een lelie, de slotkast, de grendel en de espagnolet; c = 0 in het vlak van de vleugels."""
        K, m = self.K, self.p["midden_m"]
        b, d, (h0, h1), (n0, n1, n) = m["breed_m"], m["diep_m"], m["h_m"], m["naad_m"]
        if self.web:
            K.doos(-b, b, h0, h1, -d, d)
            return
        om = [(-b, -d), (b, -d), (b, d), (n1, d), (n1, d - n), (n0, d - n), (n0, d), (-b, d)]
        L = Kader(K.B, K.o, K.a, -K.c, K.b, K.mat)                # plattegrond (a, -c), geveegd langs de hoogte
        L.plaat([(x, -z) for x, z in om], h0, h1)
        self.leliekop(0.0, 0.0)
        self.slot(b)
        self.espagnolet(d)

    def leliekop(self, a, c):
        q, K = self.p["lelie_m"], self.K if not c else Kader(self.K.B, self.K.p(0, 0, c), self.K.a, self.K.b, self.K.c, self.K.mat)
        S = Smeedwerk(K, self.s, self.m, self.r)
        kraag, z = q["kraag_m"], q["diep_m"]
        S.ringen(a, [(x, x * 0.9 if x > 0.02 else z, h) for x, h in kraag], kop0=True, kop1=True)
        blad = [tuple(t) for t in q["blad_m"]]
        K.plaat([(a + x, h) for x, h in heel(blad)], -z, z)
        S.ringen(a, q["spies_m"])

    def slot(self, b):
        K, q, c1 = self.K, self.p["slot"], 0.0135
        k, (g, r, g0, g1) = q["kast_m"], q["grendel_m"]
        (a0, a1), (h0, h1), f = k["a_m"], k["h_m"], k["rond_m"]
        for p0, p1 in ((-b, a0), (b, a1)):
            t = math.copysign(f, p1)
            K.plaat([(p0, h0), (p1 - t, h0), (p1 - t * 0.29, h0 + f * 0.29), (p1, h0 + f), (p1, h1), (p0, h1)], -c1, c1)
        x, onder, boven = q["rand_m"]
        for t in (-1, 1):
            for h in q["klink_h_m"]:
                self.klink(t * x, h, c1)
            for a in q["klink_a_m"]:
                self.klink(t * a, onder, c1)
                self.klink(t * a, boven, c1)
        c = self.p["midden_m"]["diep_m"] + r + 0.004                # de grendel schuift voor de middenstijl langs
        K.stang((g0, g, c), (g1, g, c), r, 10, True)
        for p0, p1, o in q["beugel_m"]:
            K.doos(p0, p1, g - o, g + o, c1, c1 + 0.006)
            K.doos(p0, p1, g - 0.019, g + 0.019, c1 + 0.006, c + r + 0.006)
        K.plaat([tuple(t) for t in q["hengsel_m"]], c - 0.004, c + 0.004)
        for a, h in q["hengsel_klink_m"]:
            self.klink(a, h, c + 0.004)
        a, h = q["sleutelgat_m"]
        K.plaat([(a - 0.004, h - 0.0295), (a + 0.004, h - 0.0295), (a + 0.0025, h - 0.012), (a + 0.0055, h - 0.006), (a, h), (a - 0.0055, h - 0.006), (a - 0.0025, h - 0.012)],
                c1 + 0.0002, c1 + 0.0006, "kozijn", achter=False)

    def espagnolet(self, d):
        K, q = self.K, self.p["espagnolet"]
        r, h0, h1 = q["stang_m"]
        c = d + r + 0.004
        K.stang((0, h0, c), (0, h1, c), r, 8, True)
        S = Smeedwerk(Kader(K.B, K.p(0, 0, c), K.a, K.b, K.c, K.mat), self.s, self.m, self.r)
        S.ringen(0, [(x, x, h) for x, h in q["knop_m"]], kop0=True, kop1=True)
        K.plaat([(x, h) for x, h in heel(q["plaat_m"])], d, d + 0.003)
        K.plaat([(x, h) for x, h in heel(q["oog_m"])], d + 0.0002, d + 0.0006, "kozijn", achter=False)
        self.klink(0, q["moer_h_m"], c + r, 0.0085)
        x, h = q["aanslag_m"]
        K.doos(-x, x, h0, h, -d - 0.012, -d - 0.001)
        g = q["beugel_m"]
        for h in g["h_m"]:
            K.doos(-g["breed_m"], g["breed_m"], h - g["hoog_m"] / 2, h + g["hoog_m"] / 2, d, d + 0.006)
            K.doos(-r - 0.006, r + 0.006, h - g["hoog_m"] / 2, h + g["hoog_m"] / 2, d + 0.006, c + r + 0.005)
            for t in (-1, 1):
                self.klink(t * g["klink_a_m"], h, d + 0.006)
        (o0, o1), b, t = q["ring_m"]["h_m"], q["ring_m"]["breed_m"], q["ring_m"]["dik_m"] / 2
        b, o0, o1, f = b - t, o0 + t, o1 - t, 0.022
        K.veeg([(-b + f, o0), (b - f, o0), (b, o0 + f), (b, o1 - f), (b - f, o1), (-b + f, o1), (-b, o1 - f), (-b, o0 + f)],
               [(-t, c - t), (t, c - t), (t, c + t), (-t, c + t)], dicht=True)

    def paal(self, kant):
        """Vaste stijl met grote krul en schoor, en daarvoor de draaistijl in zijn halsband."""
        K, p = self.K, self.p
        a, (b, d, onder), top = kant * p["stijl_a_m"], p["vast_m"], p["krul_top_m"]
        w, e, (dw, dc) = b / 2, d / 2, (p["draai_m"][0] / 2, p["draai_m"][1])
        if self.web:
            K.doos(a - w, a + w, onder, top, -e, e)
            K.doos(a - dw, a + dw, onder, p["draai_h_m"][1][1], dc - dw, dc + dw)
            return
        van = top + self.v["krul_m"][0][1]
        K.doos(a - w, a + w, onder, van, -e, e, dicht=False)
        self.krul(top, 1.0, p["krul_breed_m"], van, e, a)
        q = p["schoor"]
        self.schoor(q["lijn_m"], q["bout_h_m"], q["strip_m"], q["anker_m"], e, a)
        for h0, h1 in p["draai_h_m"]:
            K.doos(a - dw, a + dw, h0, h1, dc - dw, dc + dw)
        for stuk in (p["hals_m"], p["voethals_m"]):
            self.gedraaid_stuk(a, dc, stuk)
        v, h0, h1 = p["voetplaat_m"]
        for c in (0.0, dc):
            K.doos(a - v, a + v, h0, h1, c - v + 0.0002, c + v - 0.0002)
        self.leliekop(a, dc)
        q = p["halsband_m"]
        (h0, h1), (c0, c1), b = q["h_m"], q["diep_m"], q["breed_m"]
        om = [(-b, -c0), (b, -c0), (b, -c1 + b * 0.8), (b * 0.7, -c1 + b * 0.2), (0, -c1), (-b * 0.7, -c1 + b * 0.2), (-b, -c1 + b * 0.8)]
        Kader(K.B, K.p(a, 0, 0), K.a, -K.c, K.b, K.mat).plaat(om, h0, h1)
        y, r, t = self.s["schoor"]["bout_m"]
        for c in q["bout_c_m"]:
            z = w if c < e else b
            for k in (-1, 1):
                K.stang((a + k * z, sum(q["h_m"]) / 2, c), (a + k * (z + t), sum(q["h_m"]) / 2, c), r, 6, True)

    def gedraaid_stuk(self, a, c, rijen, n=10):
        rr = [[(a + r * math.cos(2 * math.pi * k / n), h, c - r * math.sin(2 * math.pi * k / n)) for k in range(n)] for r, h in rijen]
        for r0, r1 in zip(rr, rr[1:]):
            for i in range(n):
                j = (i + 1) % n
                self.K.vlak([r0[i], r0[j], r1[j], r1[i]])

    def steen(self, kant):
        """Hardsteen bij een poortstijl: de vloerplaat, het stootblok en de ronde schampsteen aan de kant van de doorgang."""
        K, q, mat = self.K, self.p["steen"], "hardsteen"
        b, v, k = q["blok_m"], q["vloer_m"], kant
        (a0, a1), (c0, c1), h, top = b["a_m"], b["c_m"], b["h_m"], b["top_m"]
        onder = q["grond_m"] - 0.10
        # vlak() met een gespiegelde a keert de draairichting om; daarom loopt elk vlak via z().
        z = lambda *pts: K.vlak([(k * a, y, c) for a, y, c in pts][::k], mat)
        (v0, v1), f = v["c_m"], v["rond_m"]
        va, vh = v["a_m"], v["h_m"]
        z((va + f, vh, v1 - f), (a1, vh, v1 - f), (a1, vh, v0), (va + f, vh, v0))
        z((va, vh - f, v1), (a1, vh - f, v1), (a1, vh, v1 - f), (va + f, vh, v1 - f))
        z((va, onder, v1), (a1, onder, v1), (a1, vh - f, v1), (va, vh - f, v1))
        z((va, vh - f, v0), (va, vh - f, v1), (va + f, vh, v1 - f), (va + f, vh, v0))
        z((va, onder, v0), (va, onder, v1), (va, vh - f, v1), (va, vh - f, v0))
        z((a1, onder, v0), (va, onder, v0), (va, vh - f, v0), (va + f, vh, v0), (a1, vh, v0))
        z((a1, onder, v1), (a1, onder, v0), (a1, vh, v0), (a1, vh, v1 - f), (a1, vh - f, v1))
        p, o = ((a0, c1), (a1, c1), (a1, c0), (a0, c0)), ((a0 + a1) / 2, top, (c0 + c1) / 2)
        for (ax, cx), (ay, cy) in zip(p, p[1:] + p[:1]):
            z((ax, onder, cx), (ay, onder, cy), (ay, h, cy), (ax, h, cx))
            z((ax, h, cx), (ay, h, cy), o)
        # De schampsteen heeft een smal middenvlak en twee afgeschuinde kanten, die naar boven toe samenkomen op het blok.
        f0, f1 = q["schamp_vlak_m"]
        ringen = [[(x, hh, -s) for x, s in ((a0, s1), (rand, s1), (mid, f1), (mid, f0), (rand, s0), (a0, s0))] for hh, mid, rand, s0, s1 in q["schamp_m"]]
        z(*(ringen[0][i] for i in (0, 1, 4, 5)))
        for r0, r1 in zip(ringen, ringen[1:]):
            for i in range(5):
                for f in ((r1[i], r1[i + 1], r0[i + 1]), (r1[i], r0[i + 1], r0[i])):
                    if len({tuple(round(w, 5) for w in v) for v in f}) == 3:
                        z(*f)
