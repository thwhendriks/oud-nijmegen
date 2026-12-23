"""Smeedijzeren hekdeur met twee vleugels, tussen de personentunnel en de bagagetunnel (C4.3).

Maten: [bouwdeel.tunnel.poort] in gebouw.toml, de maatcijfers van HUA 959-3198 (blad 72a): het aanzicht op 1:5 en de details op
ware grootte. In het kader K loopt a van het hart naar rechts, b vanaf de vloer omhoog en wijst c naar de kijker.
"""
import math

from .staal import rondje


def spiegel(half):
    """Volle omtrek uit een halve: rechts omhoog, links weer omlaag."""
    return half + [(-a, h) for a, h in half[::-1]]


class Hekdeur:
    def __init__(self, K, p):
        self.K, self.p = K, p
        self.web = getattr(K.B, "web", False)
        self.klein = not self.web and K.B.detail >= 2

    def bouw(self):
        self.stijlen()
        self.regels()
        self.spijlen()
        self.schoren()
        self.slot()
        if self.klein:
            self.haken()
            self.zigzag()
            self.top()
            self.scharnieren()

    def staaf(self, a, h0, h1, maat):
        w = maat / 2
        self.K.doos(a - w, a + w, h0, h1, -w, w)

    def spits(self, a, h, omlaag, maat):
        """Afgeschuind einde van een vierkante staaf, 5 mm lang."""
        K, w, v, e = self.K, maat / 2, maat * 0.32, h - omlaag
        r0, r1 = ([(a + x * q, b, c * q) for x, c in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, b in ((w, h), (v, e)))
        for i in range(4):
            j = (i + 1) % 4
            K.vlak([r1[i], r0[i], r0[j], r1[j]])
        K.vlak(r1)

    def klink(self, a, h, c, r=None):
        """Kop van een klinkbout aan de voorkant: een lage piramide."""
        if self.klein:
            r = r or self.p["klink_m"]
            rand = rondje((a, h), r, 6)
            for q, s in zip(rand, rand[1:] + rand[:1]):
                self.K.vlak([(*q, c), (*s, c), (a, h, c + r * 0.8)])

    def stijlen(self):
        K, e, m = self.K, self.p["eindstijl_m"], self.p["middenstijl_m"]
        (a0, a1), (h0, h1), d, w, r = e["a_m"], e["h_m"], e["dik_m"], e["been_m"] / 2, e["rond_m"]
        for k in (-1, 1):
            K.plaat([(k * a, h) for a, h in ((a0, h0), (a1 - r, h0), (a1, h0 + r), (a1, h1 - r), (a1 - r, h1), (a0, h1))], w - d, w)
            K.doos(k * a0, k * (a0 + d), h0, h1, -w, w - d)
        (h0, h1), d, w = m["h_m"], m["dik_m"], m["been_m"] / 2
        (l0, l1), (r0, r1) = m["a_m"]
        K.doos(l0, l1, h0, h1, -w, w)                             # links: het hoekstaal staat met zijn been naar voren
        K.doos(l1, l1 + 0.043, h0, h1, -w, -w + d)
        K.doos(r0, r1, h0, h1, w - d, w)                          # rechts: het been ligt plat voor de naad
        K.doos(r1 - d, r1, h0, h1, -w, w - d)

    def regels(self):
        K, r, slot = self.K, self.p["regel_m"], self.p["slot"]
        (c0, c1), c2, o, u = r["vlak_m"], r["rand_m"], r["hoog_m"] / 2, 0.005
        a0, a1 = self.p["middenstijl_m"]["a_m"][1][1], self.p["eindstijl_m"]["a_m"][0]
        profiel = [(-o, c0), (-o, c2), (-o + u, c2), (-o + u, c1), (o - u, c1), (o - u, c2), (o, c2), (o, c0)]
        for h in self.p["regel_h_m"]:
            bij_slot = slot["h_m"][0] - 0.02 < h < slot["h_m"][1] + 0.02
            b0 = slot["regel_vanaf_m"] if bij_slot else a0
            for k in (-1, 1):
                lijn = [(k * b0, h), (k * a1, h)][::k]
                if self.web:
                    K.doos(k * b0, k * a1, h - o, h + o, -c1, c1)
                    continue
                K.veeg(lijn, profiel, kop0=bij_slot, kop1=bij_slot)
                K.veeg(lijn, [(n, -c) for n, c in profiel], kop0=bij_slot, kop1=bij_slot)
                K.vlak([(*q, 0) for q in ((k * b0, h - o), (k * a1, h - o), (k * a1, h + o), (k * b0, h + o))][::k])       # tussen de strippen dicht
                for a in ([] if bij_slot else [a0 + 0.02, a0 + 0.05]) + self.p["spijl"]["a_m"] + [a1 - 0.05, a1 - 0.02]:
                    self.klink(k * a, h, c1)

    def spijlen(self):
        K, s, q = self.K, self.p["spijl"], self.p["kort"]
        top = self.p["regel_h_m"][0] + self.p["regel_m"]["hoog_m"] / 2
        punt = spiegel([tuple(x) for x in self.p["punt_m"]])
        for k in (-1, 1):
            for a in s["a_m"]:
                self.staaf(k * a, s["onder_m"] + 0.005, s["kraag_h_m"][0] if self.klein else top, s["maat_m"])
                if self.klein:
                    self.spits(k * a, s["onder_m"] + 0.005, 0.005, s["maat_m"])
                    self.staaf(k * a, *s["kraag_h_m"], s["kraag_m"])
                    K.plaat([(k * a + x, top + h) for x, h in punt], -0.004, 0.004)
            for a in q["a_m"] if self.klein else []:
                self.staaf(k * a, q["h_m"][0] + 0.005, q["h_m"][1], q["maat_m"])
                self.spits(k * a, q["h_m"][0] + 0.005, 0.005, q["maat_m"])
                self.knop(k * a, self.p["regel_h_m"][2] + self.p["regel_m"]["hoog_m"] / 2)

    def knop(self, a, h, n=6):
        ringen = [[(a + r * math.cos(w), h + z, r * math.sin(w)) for w in (2 * math.pi * i / n for i in range(n))] for r, z in self.p["knop_m"]]
        for r0, r1 in zip(ringen, ringen[1:]):
            for i in range(n):
                j = (i + 1) % n
                self.K.vlak([r0[i], r1[i], r1[j], r0[j]] if r1 is not ringen[-1] else [r0[i], r1[0], r0[j]])

    def schoren(self):
        K, s = self.K, self.p["schoor"]
        w, c = s["dik_m"] / 2, s["diep_m"] / 2
        for lijn in s["lijn_m"]:
            for k in (-1, 1):
                K.veeg([(k * a, h) for a, h in lijn], [(-w, -c), (w, -c), (w, c), (-w, c)])

    def haken(self):
        """Tussen de bovenste twee regels: twee gebogen armen aan elke zijkant van een spijl of stijl."""
        s, w = self.p["haak"], self.p["spijl"]["maat_m"] / 2
        dik, c = s["dik_m"] / 2, s["diep_m"] / 2
        zijden = [(self.p["middenstijl_m"]["a_m"][1][1], 1), (self.p["eindstijl_m"]["a_m"][0], -1)]
        zijden += [(a + r * w, r) for a in self.p["spijl"]["a_m"] for r in (-1, 1)]
        for k in (-1, 1):
            for a, r in zijden:
                arm = [(k * (a + r * x), h) for x, h in s["lijn_m"]]
                lijn = [(x, s["hart_m"] - h) for x, h in arm[:0:-1]] + [(x, s["hart_m"] + h) for x, h in arm[1:]]
                self.K.veeg(lijn, [(-dik, -c), (dik, -c), (dik, c), (-dik, c)], kop0=True, kop1=True)

    def zigzag(self):
        s, w = self.p["zigzag"], self.p["spijl"]["maat_m"] / 2
        dik, c = s["dik_m"] / 2, s["diep_m"] / 2
        h0, h1, h2, h3 = s["h_m"]
        a = [self.p["middenstijl_m"]["a_m"][1][1], *self.p["spijl"]["a_m"], self.p["eindstijl_m"]["a_m"][0]]
        for i, (p, q) in enumerate(zip(a, a[1:])):                # van hoog aan de stijlen naar laag aan de spijl
            p, q = p + (w if i else 0) + dik, q - (w if i < 3 else 0) - dik
            hoog, laag = (p, q) if i % 2 == 0 else (q, p)
            for k in (-1, 1):
                self.K.veeg([(k * hoog, h0), (k * hoog, h1), (k * laag, h2), (k * laag, h3)], [(-dik, -c), (dik, -c), (dik, c), (-dik, c)])

    def slot(self):
        K, s, g = self.K, self.p["slot"], self.p["grendel"]
        c1 = self.p["regel_m"]["vlak_m"][1]
        (a0, a1), (l0, _), (_, r1) = s["a_m"], *self.p["middenstijl_m"]["a_m"]
        for b0, b1 in ((a0, l0), (r1, a1)):
            K.doos(b0, b1, *s["h_m"], -c1 + 0.001, c1 - 0.001)
        if not self.klein:
            return
        boven, onder = (self.p["regel_h_m"][i] for i in (2, 3))
        for rand, naar in ((a0, 1), (a1, -1)):                     # klinkbouten langs de rand en in de regels
            for z in self.p["slot_klink_h_m"]:
                self.klink(rand + naar * 0.010, boven - z, c1)
            for a in (0.049, 0.113):
                for z in (boven, onder):
                    self.klink(-naar * a, z, c1)
        h, c = g["h_m"], g["c_m"]
        K.stang((g["a_m"][0], h, c), (g["a_m"][1], h, c), g["dik_m"] / 2, 10, True)
        a, w, o, f = g["beugel_m"]                                # over de naad: een plaat van 111 mm met afgeschuinde hoeken
        voor, q = 0.025, 0.0205
        for t in (-1, 1):
            K.plaat([(a - w, h + t * q), (a + w, h + t * q), (a + w, h + t * (o - f)), (a + w - f, h + t * o), (a - w + f, h + t * o), (a - w, h + t * (o - f))], voor, voor + 0.007)
            self.klink(a, h + t * (o - 0.020), voor + 0.007, 0.0095)
        K.doos(a - w, a + w, h - q, h + q, voor, c + g["dik_m"] / 2 + 0.007)
        K.doos(g["geleider_a_m"] - 0.010, g["geleider_a_m"] + 0.010, h - q, h + q, c1, c + g["dik_m"] / 2 + 0.006)
        for b0, b1 in ((a0 - 0.008, a0), (a1, a1 + 0.008)):       # de ogen aan de rand van de slotplaten
            K.doos(b0, b1, h - g["oog_h_m"], h + g["oog_h_m"], -c1, c1)
            K.doos(b0, b1, h - q, h + q, c1, c + g["dik_m"] / 2 + 0.008)
        a, hoog, laag = g["hengsel_m"]
        K.plaat([(a - 0.015, h - 0.010), (a - 0.015, h - hoog + 0.008), (a - 0.0075, h - hoog - 0.004), (a + 0.0075, h - hoog - 0.004), (a + 0.015, h - hoog + 0.008), (a + 0.015, h - 0.010)], c - 0.004, c + 0.004)
        K.doos(a - 0.0075, a + 0.0075, h - laag, h - hoog, c1 - 0.001, c + 0.010)
        for x in (0.027, 0.070):
            self.klink(a, h - x, c + 0.004)
        a, h = self.p["sleutelgat_m"]
        K.plaat([(a - 0.0058, h - 0.027), (a + 0.0058, h - 0.027), (a + 0.003, h - 0.004), (a + 0.0055, h + 0.002), (a, h + 0.0062), (a - 0.0055, h + 0.002), (a - 0.003, h - 0.004)], c1 - 0.001, c1 - 0.0005, "kozijn")

    def top(self):
        K, m = self.K, self.p["middenstijl_m"]["a_m"][1]
        top = self.p["regel_h_m"][0] + self.p["regel_m"]["hoog_m"] / 2
        a, c = 0.0, self.p["top_dik_m"] / 2
        h1 = self.p["middenstijl_m"]["h_m"][1]
        K.doos(a - 0.015, a + 0.015, h1, top + 0.040, -0.015, 0.015)
        K.doos(a - 0.025, a + 0.025, top + 0.040, top + 0.055, -0.025, 0.025)
        K.plaat([(a + x, top + h) for x, h in spiegel([tuple(q) for q in self.p["top_m"]])], -c, c)
        for h in (0.025, -0.025):
            self.klink(sum(m) / 2, self.p["regel_h_m"][0] + h, 0.025, 0.0095)

    def scharnieren(self):
        K, s, a1 = self.K, self.p["scharnier"], self.p["eindstijl_m"]["a_m"][1]
        r, o, a = s["pen_m"], s["hoog_m"], s["a_m"]
        for h in s["h_m"]:
            for k in (-1, 1):
                K.stang((k * a, h - o - 0.012), (k * a, h + o + 0.016), r, 6, True)
                K.doos(k * a1, k * (a + r + 0.006), h + 0.0005, h + o, -r - 0.006, r + 0.006)      # het oog aan de deur
                K.doos(k * (a - r - 0.006), k * 0.62, h - o, h - 0.0005, -r - 0.006, r + 0.006)      # de duim in de muur
                for q in (-0.020, 0.020):
                    self.klink(k * (a1 - 0.020), h + 0.020 + q, 0.025, 0.0075)
