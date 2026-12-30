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
        """De getekende dichte stand. De proef kan ieder onderdeel afzonderlijk plaatsen."""
        self.duimen()
        for k in (-1, 1):
            self.vleugel(k)
        self.grendel()

    def vleugel(self, k):
        self.stijlen(k)
        self.regels(k)
        self.spijlen(k)
        self.schoren(k)
        self.slot(k)
        if self.klein:
            self.haken(k)
            self.zigzag(k)
        if k == 1:
            self.top()
        self.scharnieren(k)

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

    def stijlen(self, k):
        K, e, m = self.K, self.p["eindstijl_m"], self.p["middenstijl_m"]
        (a0, a1), (h0, h1), d, w, r = e["a_m"], e["h_m"], e["dik_m"], e["been_m"] / 2, e["rond_m"]
        K.plaat([(k * a, h) for a, h in ((a0, h0), (a1 - r, h0), (a1, h0 + r), (a1, h1 - r), (a1 - r, h1), (a0, h1))], w - d, w)
        K.doos(k * a0, k * (a0 + d), h0, h1, -w, w - d)
        (h0, h1), d, w = m["h_m"], m["dik_m"], m["been_m"] / 2
        (l0, l1), (r0, r1) = m["a_m"]
        if k == -1:
            K.doos(l0, l1, h0, h1, -w, w)
            K.doos(l1, l1 + 0.043, h0, h1, -w, -w + d)
        else:
            K.doos(r0, r1, h0, h1, w - d, w)
            K.doos(r1 - d, r1, h0, h1, -w, w - d)

    def regels(self, k):
        K, r, slot = self.K, self.p["regel_m"], self.p["slot"]
        (c0, c1), c2, o, u = r["vlak_m"], r["rand_m"], r["hoog_m"] / 2, 0.005
        a0, a1 = self.p["middenstijl_m"]["a_m"][1][1], self.p["eindstijl_m"]["a_m"][0]
        profiel = [(-o, c0), (-o, c2), (-o + u, c2), (-o + u, c1), (o - u, c1), (o - u, c2), (o, c2), (o, c0)]
        for h in self.p["regel_h_m"]:
            bij_slot = slot["h_m"][0] - 0.02 < h < slot["h_m"][1] + 0.02
            b0 = slot["regel_vanaf_m"] if bij_slot else a0
            lijn = [(k * b0, h), (k * a1, h)][::k]
            if self.web:
                K.doos(k * b0, k * a1, h - o, h + o, -c1, c1)
                continue
            K.veeg(lijn, profiel, kop0=bij_slot, kop1=bij_slot)
            K.veeg(lijn, [(n, -c) for n, c in profiel], kop0=bij_slot, kop1=bij_slot)
            K.vlak([(*q, 0) for q in ((k * b0, h - o), (k * a1, h - o), (k * a1, h + o), (k * b0, h + o))][::k])       # tussen de strippen dicht
            for a in ([] if bij_slot else [a0 + 0.02, a0 + 0.05]) + self.p["spijl"]["a_m"] + [a1 - 0.05, a1 - 0.02]:
                self.klink(k * a, h, c1)

    def spijlen(self, k):
        K, s, q = self.K, self.p["spijl"], self.p["kort"]
        top = self.p["regel_h_m"][0] + self.p["regel_m"]["hoog_m"] / 2
        punt = spiegel([tuple(x) for x in self.p["punt_m"]])
        for a in s["a_m"]:
            self.staaf(k * a, s["onder_m"] + 0.005, s["kraag_h_m"][0], s["maat_m"])
            if self.klein:
                self.spits(k * a, s["onder_m"] + 0.005, 0.005, s["maat_m"])
            self.staaf(k * a, *s["kraag_h_m"], s["kraag_m"])
            K.plaat([(k * a + x, top + h) for x, h in punt], -0.004, 0.004)
        for a in q["a_m"] if self.klein else []:
            self.staaf(k * a, q["h_m"][0] + 0.005, q["h_m"][1], q["maat_m"])
            self.spits(k * a, q["h_m"][0] + 0.005, 0.005, q["maat_m"])
            self.knop(k * a, self.p["regel_h_m"][2] + self.p["regel_m"]["hoog_m"] / 2)

    def knop(self, a, h, n=16):
        ringen = [[(a + r * math.cos(w), h + z, r * math.sin(w)) for w in (2 * math.pi * i / n for i in range(n))] for r, z in self.p["knop_m"]]
        for r0, r1 in zip(ringen, ringen[1:]):
            for i in range(n):
                j = (i + 1) % n
                self.K.vlak([r0[i], r1[i], r1[j], r0[j]] if r1 is not ringen[-1] else [r0[i], r1[0], r0[j]])

    def schoren(self, k):
        K, s = self.K, self.p["schoor"]
        w, c = s["dik_m"] / 2, s["diep_m"] / 2
        for lijn in s["lijn_m"]:
            K.veeg([(k * a, h) for a, h in lijn], [(-w, -c), (w, -c), (w, c), (-w, c)])

    def haken(self, k):
        """Tussen de bovenste twee regels: twee gebogen armen aan elke zijkant van een spijl of stijl."""
        s, w = self.p["haak"], self.p["spijl"]["maat_m"] / 2
        dik, c = s["dik_m"] / 2, s["diep_m"] / 2
        zijden = [(self.p["middenstijl_m"]["a_m"][1][1], 1), (self.p["eindstijl_m"]["a_m"][0], -1)]
        zijden += [(a + r * w, r) for a in self.p["spijl"]["a_m"] for r in (-1, 1)]
        for a, r in zijden:
            arm = [(k * (a + r * x), h) for x, h in s["lijn_m"]]
            lijn = [(x, s["hart_m"] - h) for x, h in arm[:0:-1]] + [(x, s["hart_m"] + h) for x, h in arm[1:]]
            self.K.veeg(lijn, [(-dik, -c), (dik, -c), (dik, c), (-dik, c)], kop0=True, kop1=True)

    def zigzag(self, k):
        s, w = self.p["zigzag"], self.p["spijl"]["maat_m"] / 2
        dik, c = s["dik_m"] / 2, s["diep_m"] / 2
        h0, h1, h2, h3 = s["h_m"]
        a = [self.p["middenstijl_m"]["a_m"][1][1], *self.p["spijl"]["a_m"], self.p["eindstijl_m"]["a_m"][0]]
        for i, (p, q) in enumerate(zip(a, a[1:])):                # van hoog aan de stijlen naar laag aan de spijl
            p, q = p + (w if i else 0) + dik, q - (w if i < 3 else 0) - dik
            hoog, laag = (p, q) if i % 2 == 0 else (q, p)
            self.K.veeg([(k * hoog, h0), (k * hoog, h1), (k * laag, h2), (k * laag, h3)], [(-dik, -c), (dik, -c), (dik, c), (-dik, c)])

    def slot(self, k):
        K, s, g = self.K, self.p["slot"], self.p["grendel"]
        c1 = self.p["regel_m"]["vlak_m"][1]
        (a0, a1), (l0, _), (_, r1) = s["a_m"], *self.p["middenstijl_m"]["a_m"]
        b0, b1 = (a0, l0) if k == -1 else (r1, a1)
        K.doos(b0, b1, *s["h_m"], -c1 + 0.001, c1 - 0.001)
        boven, onder = (self.p["regel_h_m"][i] for i in (2, 3))
        rand = a0 if k == -1 else a1
        for z in self.p["slot_klink_h_m"]:
            self.klink(rand - k * 0.010, boven - z, c1 - 0.001)
        for a in (0.049, 0.113):
            for z in (boven, onder):
                self.klink(k * a, z, c1 - 0.001)
        h = g["h_m"]
        # De buitenogen van de twee slotplaten. Vrije boring voor de schuivende grendel.
        b0, b1 = sorted((rand, rand + k * 0.008))
        K.doos(b0, b1, h - g["oog_h_m"], h + g["oog_h_m"], -c1, c1)
        self.beugel(b0, b1, c1)
        if k < 0:
            a = g["geleider_a_m"]
            self.beugel(a - 0.010, a + 0.010, c1 - 0.001)
            return
        a, w, o, f = g["beugel_m"]
        voor, q = 0.025, 0.0205
        for t in (-1, 1):
            K.plaat([(a - w, h + t * q), (a + w, h + t * q), (a + w, h + t * (o - f)), (a + w - f, h + t * o), (a - w + f, h + t * o), (a - w, h + t * (o - f))], voor, voor + 0.007)
            self.klink(a, h + t * (o - 0.020), voor + 0.007, 0.0095)
        self.beugel(a - w, a + w, voor)
        a, h = self.p["sleutelgat_m"]
        K.plaat([(a - 0.0058, h - 0.027), (a + 0.0058, h - 0.027), (a + 0.003, h - 0.004), (a + 0.0055, h + 0.002), (a, h + 0.0062), (a - 0.0055, h + 0.002), (a - 0.003, h - 0.004)], c1 - 0.001, c1 - 0.0005, "kozijn")

    def beugel(self, a, b, achter):
        """Open U in doorsnede. De losse stang kan door de vier geleidingen schuiven."""
        g = self.p["grendel"]
        h, c, r = g["h_m"], g["c_m"], g["dik_m"] / 2 + 0.001
        n = 12 if self.klein else 6

        def boog(straal):
            return [(c + straal * math.sin(i * math.pi / n), h + straal * math.cos(i * math.pi / n))
                    for i in range(n + 1)]
        buiten = 0.0205
        om = [(achter, h + buiten), *boog(buiten), (achter, h - buiten),
              (achter, h - r), *boog(r)[::-1], (achter, h + r)]
        self.K.gedraaid(0).plaat(om, a, b)

    def grendel(self, slag=0.0):
        """Gedeeld door de twee vleugels, na de slag bij de rechtervleugel."""
        K, g = self.K, self.p["grendel"]
        h, c = g["h_m"], g["c_m"]
        K.stang((g["a_m"][0] + slag, h, c), (g["a_m"][1] + slag, h, c), g["dik_m"] / 2, 24 if self.klein else 10, True)
        a, hoog, laag = g["hengsel_m"]
        a += slag
        K.plaat([(a - 0.015, h - 0.010), (a - 0.015, h - hoog + 0.008), (a - 0.0075, h - hoog - 0.004), (a + 0.0075, h - hoog - 0.004), (a + 0.015, h - hoog + 0.008), (a + 0.015, h - 0.010)], c - 0.004, c + 0.004)
        K.doos(a - 0.0075, a + 0.0075, h - laag, h - hoog, 0.020, c + 0.010)
        for x in (0.027, 0.070):
            self.klink(a, h - x, c + 0.004)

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


    def oog(self, a, h0, h1, einde):
        """Gesmeed oog met doorgaand gat en vlakke lip naar de stijl of de sponning."""
        r = self.p["scharnier"]["pen_m"] + 0.0007
        n = 24 if self.klein else 12
        k = 1 if einde > a else -1
        buiten, binnen = [], []
        for i in range(n):
            t = i * 2 * math.pi / n
            u, v = math.cos(t), math.sin(t)
            binnen.append((a + r * u, r * v))
            if k * u > 0.5 + 1e-8:
                buiten.append((einde, 0.0175 * v / math.sin(math.pi / 3 - 2 * math.pi / n)))
            elif k * u > 0.499:
                buiten.append((a + k * 0.016, math.copysign(0.0175, v)))
            else:
                buiten.append((a + 0.0225 * u, 0.0225 * v))
        # De normaal van het (a,c)-vlak wijst omlaag.
        def laag(p, h):
            return [(x, h, z) for x, z in p]
        for p, q in ((laag(buiten, h0), laag(binnen, h0)), (laag(binnen, h0), laag(binnen, h1)),
                     (laag(binnen, h1), laag(buiten, h1)), (laag(buiten, h1), laag(buiten, h0))):
            for i in range(n):
                self.K.vlak([p[i - 1], p[i], q[i], q[i - 1]])

    def duimen(self):
        s = self.p["scharnier"]
        r, o, a = s["pen_m"], s["hoog_m"], s["a_m"]
        n = 24 if self.klein else 12
        for h in s["h_m"]:
            for k in (-1, 1):
                self.oog(k * a, h - o, h - 0.0005, k * 0.62)
                self.K.stang((k * a, h - o - 0.012), (k * a, h + o + 0.003), r, n, True)
                self.K.stang((k * a, h + o + 0.003), (k * a, h + o + 0.016), r + 0.003, n, True)

    def scharnieren(self, k):
        s, e = self.p["scharnier"], self.p["eindstijl_m"]
        for h in s["h_m"]:
            self.oog(k * s["a_m"], h + 0.0005, h + s["hoog_m"], k * (e["a_m"][0] + e["dik_m"]))
            for q in (-0.010, 0.010):
                self.klink(k * (e["a_m"][1] - 0.020), h + 0.020 + q, 0.025, 0.0075)
