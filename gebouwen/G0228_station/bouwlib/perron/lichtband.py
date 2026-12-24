"""Lichtband boven kolomrij 1: de langsligger tussen de spanten, met glasramen aan de spoorkant (C1.3).

Aan de spoorkant een raamwerk met ruitroeden, aan de halkant een vakwerk van vier V's. Bovenop ligt een open koker, waar
de goot op rust; onderin zit een honingraat van strippen. Maten: [bouwdeel.kappen.lichtband] in gebouw.toml, uit
HUA 959-3224-1 scan 21 en 24 (1:5). Een vak van 10,00 m tussen twee spanten is één vorm die tien keer wordt geplaatst; de
twee kortere eindvakken bij de bijgebouwen zijn eigen vormen.
"""
import math

from mathutils import Matrix

from .ligging import Ligging
from .staal import Kader, strook, zet


def bouw(B, D):
    lig = Ligging(D)
    m = lig.kap["lichtband"]
    y = lig.y_rij1
    vak = lambda richting: Kader(B, (0, y, lig.peil), (richting, 0, 0), (0, 0, 1), (0, 1, 0))
    n = len(lig.spanten) - 1
    lang = lig.spanten[1] - lig.spanten[0]
    if B.detail < 1:
        # alleen de grote vorm: het glas tussen de twee randen
        vak(1).doos(lig.x0, lig.x1, *m["z_m"], -m["rand_uit_hart_m"], m["rand_uit_hart_m"], "kapglas")
        return
    B.vorm("lichtband_vak")
    Vak(vak(1), m, lang).bouw()
    for i in range(n):
        zet(B, f"perronzijde.lichtband_{i + 1:02d}", "lichtband_vak", Matrix.Translation((lig.spanten[i], 0, 0)))
    # de twee eindvakken lopen tot de gevel van het bijgebouw
    B.vorm("lichtband_noord")
    Vak(vak(1), m, lig.x1 - lig.spanten[-1], noord=True).bouw()
    zet(B, "perronzijde.lichtband_noord", "lichtband_noord", Matrix.Translation((lig.spanten[-1], 0, 0)))
    B.vorm("lichtband_zuid")
    Vak(vak(-1), m, lig.spanten[0] - lig.x0).bouw()
    zet(B, "perronzijde.lichtband_zuid", "lichtband_zuid", Matrix.Translation((lig.spanten[0], 0, 0)))


def hoek(wortel, p, q, dik):
    """Doorsnede van een hoekstaal: de hoek en de twee uiteinden. De benen lopen naar de rand toe dun uit (vier vlakken)."""
    e = [((r[0] - wortel[0]), (r[1] - wortel[1])) for r in (p, q)]
    s = [(a / math.hypot(a, b) * dik, b / math.hypot(a, b) * dik) for a, b in e]
    return [wortel, p, (wortel[0] + s[0][0] + s[1][0], wortel[1] + s[0][1] + s[1][1]), q]


class Vak:
    """Eén vak: a = u langs het perron vanaf het spant, b = hoogte boven peil, c = uit het hart van kolomrij 1 (spoorkant +)."""

    def __init__(self, k, m, lang, noord=False):
        self.k, self.m, self.lang = k, m, lang
        # Het webmodel ziet een ruit als dichte wand en haalt weg wat erachter zit. Daar blijft het glas dus weg,
        # met het kleine werk dat van het plein af niet te zien is.
        self.licht = getattr(k.B, "web", False)
        self.d = k.gedraaid(0)                      # doorsnede: a = c, b = hoogte, c = u
        half = m["opening_m"]
        self.midden = m["knoop_boven_m"][-1]
        om = lambda u: 2 * self.midden - u
        alle = half + [[om(b), om(a)] for a, b in half[::-1]]
        boven = m["knoop_boven_m"] + [om(u) for u in m["knoop_boven_m"][-2::-1]]
        onder = m["knoop_onder_m"] + [om(u) for u in m["knoop_onder_m"][::-1]]
        if noord:
            alle[-1], boven[-1] = m["noord_opening_m"], m["noord_knoop_m"]
        self.openingen = [o for o in alle if o[1] < lang]
        self.boven = [u for u in boven if u < lang]
        self.onder = [u for u in onder if u < max(self.boven)]
        self.z0, self.z1 = m["z_m"]

    def bouw(self):
        self.randen()
        self.koker()
        self.stijlen()
        for o in self.openingen:
            self.raam(*o)
        self.vakwerk()
        if not self.licht:
            self.raat()
        self.dorpel()

    def lengte(self, omtrek, u0, u1, mat=None, rand=True):
        self.d.plaat(omtrek, u0, u1, mat, rand, voor=False, achter=False)

    def vlakte(self, u0, u1, z0, z1, c):
        """Rechthoek zonder dikte op c, met de normaal van het hart van de rij af (webmodel)."""
        self.k.vel([(u0, z0), (u1, z0), (u1, z1), (u0, z1)], c, keer=c < 0)

    def randen(self):
        m, c = self.m, self.m["rand_uit_hart_m"]
        u0 = m["eindstijl_hal_m"][0]
        for kant, (been, dik) in ((1, m["rand_spoor_m"]), (-1, m["rand_hal_m"])):
            for z, op in ((self.z0, 1), (self.z1, -1)):
                if self.licht:                                  # alleen het staande been
                    self.vlakte(u0, self.lang - u0, z, z + op * been, kant * (c + dik))
                    continue
                self.lengte(hoek((kant * c, z), (kant * (c + been), z), (kant * c, z + op * been), dik), u0, self.lang - u0)

    def koker(self):
        """Twee lijven met hoekstalen op de bovenrand, met tussenschotten; van boven en van onderen open."""
        m, z1 = self.m, self.m["koker_z_m"]
        been, d = m["koker_hoekstaal_m"]
        u0, u1 = m["koker_begin_m"], self.lang - m["koker_begin_m"]
        spoor, hal, dik = m["koker_lijf_m"]
        for kant, c in ((1, spoor), (-1, hal)):
            w = c + dik
            self.k.vlak([(u0, self.z1, kant * w), (u1, self.z1, kant * w), (u1, z1, kant * w), (u0, z1, kant * w)][::kant])
            if self.licht:
                continue
            self.k.vlak([(u0, self.z1, kant * c), (u1, self.z1, kant * c), (u1, z1, kant * c), (u0, z1, kant * c)][::-kant])
            for z, op in ((self.z1, 1), (z1, -1)):
                self.lengte(hoek((kant * w, z), (kant * (w + been), z), (kant * w, z + op * been), d), u0, u1)
        if self.licht:
            return
        half = m["schot_m"]
        for u in half + [2 * half[-1] - v for v in half[-2::-1]]:
            if u < self.lang:
                e = m["schot_dik_m"] / 2
                # alleen de twee zijden: de rest zit tegen de lijven of onder de goot, en de onderrand is maar 6 mm
                self.k.plaat([(u - e, self.z1), (u + e, self.z1), (u + e, z1), (u - e, z1)], -hal, spoor, voor=False, achter=False,
                             rand=lambda p, q: p[1] != q[1])

    def stijlen(self):
        """Eindstijlen tegen de kast van het spant, en de middenstijlen tussen de glasramen."""
        m = self.m
        z0, z1 = self.z0 + m["rand_spoor_m"][1], self.z1 - m["rand_spoor_m"][1]
        w, been, dik = m["kastbeen_m"]
        u0, u1, c0, c1 = m["eindstijl_spoor_m"]
        h0, h1, d0, d1 = m["eindstijl_hal_m"]
        def paar(a0, a1, b0, b1, keer):
            f = (lambda u: self.lang - u) if keer else (lambda u: u)
            for (p, q, r, s, kant) in ((a0, a1, c0, c1, 1), (b0, b1, d0, d1, -1)):
                if self.licht:
                    self.vlakte(f(p), f(q), z0, z1, kant * s)
                    continue
                self.staand(f(p), f(q), kant * r, kant * s, z0, z1)
                om = hoek((f(w), kant * s), (f(w + been), kant * s), (f(w), kant * (s + been)), dik)
                self.staand_om(om, z0, z1)
        paar(u0, u1, h0, h1, False)
        paar(u0, self.lang - self.openingen[-1][1], h0, self.lang - self.boven[-1], True)
        b, c0, c1 = m["middenstijl_m"]
        for (_, p), (q, _) in zip(self.openingen, self.openingen[1:]):
            if self.licht:
                self.vlakte((p + q - b) / 2, (p + q + b) / 2, z0, z1, c1)
                continue
            self.staand((p + q - b) / 2, (p + q + b) / 2, c0, c1, z0, z1)

    def staand(self, u0, u1, c0, c1, z0, z1, mat=None):
        self.staand_om([(u0, c0), (u1, c0), (u1, c1), (u0, c1)], z0, z1, mat)

    def staand_om(self, om, z0, z1, mat=None):
        """Staand profiel met de omtrek in (u, c), zonder koppen."""
        s = sum(p[0] * q[1] - q[0] * p[1] for p, q in zip(om, om[1:] + om[:1]))
        om = om if s < 0 else om[::-1]             # u, z, c is linksom: een vlak dat naar buiten wijst loopt met de klok mee
        for p, q in zip(om, om[1:] + om[:1]):
            self.k.vlak([(p[0], z0, p[1]), (q[0], z0, q[1]), (q[0], z1, q[1]), (p[0], z1, p[1])], mat)

    def raam(self, u0, u1):
        """Raamwerk van hoekstaal rond een opening, met ruitroeden onder 45 graden en één glasvlak."""
        k, m = self.k, self.m
        z0, z1 = m["opening_z_m"]
        lang, kort, dik = m["raam_hoekstaal_m"]
        b, ds = m["raam_strip_m"]
        c = m["rand_uit_hart_m"] + m["rand_spoor_m"][1] + ds         # rug van het hoekstaal
        if not self.licht:
            for z, op in ((z0, -1), (z1, 1)):
                self.lengte(hoek((c, z), (c + kort, z), (c, z + op * lang), dik), u0, u1)
            for u, op in ((u0, -1), (u1, 1)):
                self.staand_om(hoek((u, c), (u, c + kort), (u + op * lang, c), dik), z0, z1)
            k.vlak([(u0, z0, m["glas_c_m"]), (u1, z0, m["glas_c_m"]), (u1, z1, m["glas_c_m"]), (u0, z1, m["glas_c_m"])], "kapglas")
        # ruitroeden: aan de halkant op volle breedte, naar de spoorkant spits door de stopverf
        breed, diep = m["roede_m"]
        r = m["roede_c_m"]
        profiel = [(-breed / 2, r), (breed / 2, r), (0, r + diep)]
        if "roede_vorm_m" in m and not self.licht:
            half = [(b, r + c) for b, c in m["roede_vorm_m"]]
            profiel = half + [(-b, c) for b, c in half[::-1]]
            self.lijst(u0, u1, z0, z1)
        s = m["ruit_m"]
        nu, nz = round((u1 - u0) / s), round((z1 - z0) / s)
        e = (u1 - u0 - nu * s) / 2                                     # de roeden snijden elkaar in het hart van de raamlijst
        u0, u1, z0, z1 = u0 + e, u1 - e, z0 + e, z1 - e
        w, h = u1 - u0, z1 - z0
        for i in range(1, nu + nz):
            # x + z = i s, en gespiegeld x - z = i s - h
            xa, xb = max(0, i * s - h), min(w, i * s)
            if self.licht:                                              # per roede één plat vlak, breder omdat hij geen diepte heeft
                half = breed * 1.05
                for zz, op in ((z0 + i * s, -1), (z1 - i * s, 1)):
                    k.vel([(u0 + xa - half, zz + op * xa), (u0 + xb - half, zz + op * xb), (u0 + xb + half, zz + op * xb), (u0 + xa + half, zz + op * xa)], r)
                continue
            k.veeg([(u0 + xa, z0 + i * s - xa), (u0 + xb, z0 + i * s - xb)], profiel)
            k.veeg([(u0 + xa, z1 - i * s + xa), (u0 + xb, z1 - i * s + xb)], profiel)

    def lijst(self, u0, u1, z0, z1):
        """Raamlijst tegen de binnenkant van het hoekstaal, met de sponning voor het glas; in de hoeken in verstek."""
        c = self.m["roede_c_m"]
        om = [(c + p, q) for p, q in self.m["raamlijst_m"]]
        punt = lambda i, q: ((u0 + q, z0 + q), (u1 - q, z0 + q), (u1 - q, z1 - q), (u0 + q, z1 - q))[i % 4]
        for i in range(4):
            for (a, p), (b, q) in zip(om, om[1:]):
                self.k.vlak([(*punt(i, q), b), (*punt(i + 1, q), b), (*punt(i + 1, p), a), (*punt(i, p), a)])

    def vakwerk(self):
        """W-vakwerk aan de halkant. De knoopplaten zitten aan de binnenkant tegen de randen."""
        k, m = self.k, self.m
        c = m["rand_uit_hart_m"]
        b, ds, dh = m["staaf_m"]
        been = m["rand_hal_m"][0]
        zb, zo = self.z1 - m["nagel_m"], self.z0 + m["nagel_m"]
        rb, ro = self.z1 - been, self.z0 + been              # rand van de hoekstalen: daar houden de staven op
        knopen = sorted([(u, zb) for u in self.boven] + [(u, zo) for u in self.onder])
        for i, (p, q) in enumerate(zip(knopen, knopen[1:])):
            op = lambda z: p[0] + (q[0] - p[0]) * (z - p[1]) / (q[1] - p[1])
            d = math.dist(p, q)
            w = b / 2 * d / abs(q[1] - p[1])                  # halve breedte, horizontaal gemeten
            u0, u1 = op(ro), op(rb)
            strip = (i if (p[0] + q[0]) / 2 < self.midden else i + 1) % 2 == 0
            dik = ds if strip else dh
            if self.licht:
                k.vel([(u0 - w, ro), (u0 + w, ro), (u1 + w, rb), (u1 - w, rb)], -c - dik, keer=True)
                continue
            k.plaat([(u0 - w, ro), (u0 + w, ro), (u1 + w, rb), (u1 - w, rb)], -c - dik, -c,
                    rand=lambda r, s: abs(r[1] - s[1]) > 1e-6)
            if not strip:
                # het staande been zit langs de bovenrand van de staaf
                kant = 1 if u1 < u0 else -1
                e = dh / b * 2 * w
                om = [(u0 + kant * w, ro), (u1 + kant * w, rb), (u1 + kant * (w - e), rb), (u0 + kant * (w - e), ro)]
                k.plaat(om, -c - b, -c - dh, achter=True, voor=False, rand=lambda r, s: abs(r[1] - s[1]) > 1e-6)
        if self.licht:
            return
        half = m["knoopplaat_m"]
        dk = m["knoopplaat_dik_m"]
        for u, z in knopen:
            op = 1 if z == zo else -1
            rand = ro if z == zo else rb
            hele = half + [(-x, y) for x, y in half[-2::-1]]
            if u == self.boven[0]:
                hele = half[:-1] + [(0, 0.096), (0, 0)]
            elif u == self.boven[-1]:
                hele = [(0, 0), (0, 0.096)] + [(-x, y) for x, y in half[-2::-1]]
            k.plaat([(u + x, rand + op * y) for x, y in hele], -c, -c + dk, rand=False)

    def raat(self):
        """Honingraat tussen de onderranden. De strippen die plat tegen de rand liggen zijn weggelaten."""
        m = self.m
        z0, z1 = m["raat_z_m"]
        e, (plat, tegen), mid = m["raat_dik_m"], m["raat_plat_m"], self.midden
        rand = m["rand_uit_hart_m"] - e / 2
        randen = sorted([mid - u for u in m["raat_rand_m"]] + [mid + u for u in m["raat_rand_m"]])
        harten = sorted({mid - u for u in m["raat_midden_m"]} | {mid + u for u in m["raat_midden_m"]})
        grens = self.lang - m["eindstijl_hal_m"][0]
        for h in harten:
            if h + plat > grens:
                continue
            self.lat((h - plat, 0), (h + plat, 0), 2 * e, z0, z1)
            links, rechts = max(u for u in randen if u < h), min(u for u in randen if u > h)
            for kant in (-1, 1):
                self.lat((links + tegen, kant * rand), (h - plat, kant * e / 2), e, z0, z1)
                if rechts - tegen < grens:
                    self.lat((h + plat, kant * e / 2), (rechts - tegen, kant * rand), e, z0, z1)

    def lat(self, p, q, dik, z0, z1):
        """Staande strip in het platte vlak, zonder bovenkant en koppen: hij is alleen van onderen en opzij te zien."""
        d = math.dist(p, q)
        n = (-(q[1] - p[1]) / d * dik / 2, (q[0] - p[0]) / d * dik / 2)
        a, b, c, e = [(r[0] + s * n[0], r[1] + s * n[1]) for r, s in ((p, 1), (q, 1), (q, -1), (p, -1))]
        v = lambda r, z: (r[0], z, r[1])
        self.k.vlak([v(a, z0), v(b, z0), v(b, z1), v(a, z1)])
        self.k.vlak([v(c, z0), v(e, z0), v(e, z1), v(c, z1)])
        self.k.vlak([v(e, z0), v(c, z0), v(b, z0), v(a, z0)])

    def dorpel(self):
        m = self.m
        a, b, dik = m["dorpel_strip_m"]
        self.lengte([(a, self.z0 - dik), (b, self.z0 - dik), (b, self.z0), (a, self.z0)], 0, self.lang,
                    rand=lambda p, q: not p[1] == q[1] == self.z0)
        self.lengte(strook([tuple(q) for q in m["dorpel_m"]], m["dorpel_dik_m"]), 0, self.lang)
        c, za, zb, dun = m["schort_m"]
        self.lengte([(c - dun / 2, zb), (c + dun / 2, zb), (c + dun / 2, za), (c - dun / 2, za)], 0, self.lang)
