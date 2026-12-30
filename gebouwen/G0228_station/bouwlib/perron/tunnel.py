"""Reizigerstunnel met de toegang in de hal, tot onder de rand van het middenperron (C4).

Maten: [bouwdeel.tunnel] in gebouw.toml, uit HUA 959-3219 en 3220. Een helling van 12 cm per meter daalt langs kolomrij 1 naar
de personentunnel. Halverwege komt een zijtrap uit de hal erop uit, aan het einde een tweede trap langs de landkant. Tussen
de helling en die trap staat een vrije muur. Achter de tussenmuur ligt de bagagetunnel met de lift. Het hek staat in hek.py.

Elke wand is een Kader: a is de maat langs de wand (x of y van het model), b de hoogte boven peil en c de maat uit het vlak.
"""
import math

from mathutils import Matrix, Vector

from ..materialen import steenwerk
from . import hek
from .hekdeur import Hekdeur
from .ligging import Ligging
from .perron import LAAG
from .staal import Kader, oppervlak, zet

NAAM = "perronzijde.tunnel"
EPS = 0.0004


def bouw(B, D):
    lig = Ligging(D)
    d = lig.p["tunnel"]
    if B.detail < 1:
        return
    B.vorm("tunnel")
    t = Tunnel(B, lig, d, hoofd=True)
    t.vloeren()
    for w in d["wand"]:
        t.wand(w)
    t.zijtrap()
    t.trappen()
    t.dekplaten()
    t.plafonds()
    t.tussendeur()
    t.glasraam()
    t.bagagetunnel()
    t.perronmuur()
    t.onder_de_sporen()
    for lijn in d["leuning"]["lijn"]:
        t.leuning(lijn)
    zet(B, NAAM, "tunnel")
    if t.fijn:
        t.nagels()
    hellinghekken(B, lig, d)
    B.kies("perronzijde")
    if not t.web:
        _tegels(B, d["tegel"], lig.peil)


def hellinghekken(B, lig, d):
    """Alleen de twee eerste stijlen bij de afgeschuinde kop van de helling."""
    h = hek.Hek(B, lig.z(d["dekplaat"]["stuk"][0]["lijn_m"][0][1]), d["hek"])
    for i, l in enumerate(d["hek"]["lijn"]):
        if l["begin"] == "schoor":
            x, y = l["punten_m"][0]
            for steen in d["dekplaat"]["stuk"][:2]:
                c0, c1 = steen["dwars_m"]
                if c0 < y < c1 and "a" in _einden(steen["kop"]):
                    rand = steen["lijn_m"][0][0] + d["dekplaat"]["schuin_m"]
                    if 0 < x - rand < d["hek"]["eindstijl"]["schoor_m"][1] + .030:
                        # Halve voet 30 mm, minstens 10 mm vlakke steen ervoor.
                        l = dict(l, kop_schoor_m=math.floor((x - rand - .040) * 100 + 1e-7) / 100)
                    break
        h.lijn(f"{i + 1}", l, d["leuning"])


def _op(lijn, x):
    """Hoogte van een gebroken lijn op x; buiten de einden blijft hij vlak."""
    if x <= lijn[0][0]:
        return lijn[0][1]
    for (xa, ha), (xb, hb) in zip(lijn, lijn[1:]):
        if x <= xb:
            return ha + (hb - ha) * (x - xa) / (xb - xa)
    return lijn[-1][1]


def _einden(waarde):
    """In 959-3219 van begin naar einde. In de bouwbron heet dit [begin, eind]."""
    if isinstance(waarde, str) and waarde in ("", "a", "b", "ab"):
        return waarde
    if isinstance(waarde, (list, tuple)) and len(waarde) == 2 and all(type(v) is bool for v in waarde):
        return "".join(naam for naam, aan in zip("ab", waarde) if aan)
    raise ValueError(f"Ongeldige einden voor hardstenen dekplaat: {waarde!r}")


class Tunnel:
    def __init__(self, B, lig, d, hoofd=False):
        self.hoofd = hoofd
        self.B, self.lig, self.d, self.web = B, lig, d, getattr(B, "web", False)
        self.fijn = B.detail > 1 and not self.web

    def kader(self, langs, op, kant):
        """Verticaal vlak op x = op of y = op, dat naar kant kijkt."""
        if langs == "x":
            return Kader(self.B, (0, op, self.lig.peil), (1, 0, 0), (0, 0, 1), (0, kant, 0), "hardsteen")
        return Kader(self.B, (op, 0, self.lig.peil), (0, 1, 0), (0, 0, 1), (kant, 0, 0), "hardsteen")

    def helling(self, x):
        return _op(self.d["helling_m"], x)

    def tunnel(self, y):
        return _op(self.d["vloer"]["tunnel_m"], y)

    # --- vloeren --------------------------------------------------------------------------------------------------------

    def vloeren(self):
        """De vloer van de helling en die van de twee tunnels. Vanaf de overdekking ligt langs elke wand een hardstenen goot; die
        aan de landkant loopt in een putje, de andere gaat de hoek om de personentunnel in (3219)."""
        d, B, z = self.d, self.B, self.lig.z
        steen = "perron" if self.web else "perron_helling"
        g, einde, hoek = d["goot"], d["x_tussen_m"], d["x_personen_m"]
        x_goot, x_over = d["overdekt_x_m"][0], d["dekplaat"]["stuk"][6]["dwars_m"][1]
        yk, yl, ym, put = d["y_kolom_m"], d["y_land_m"], d["y_midden_m"], g["put_m"]
        begin, dal = d["begin_x_m"], [x for x, _ in d["helling_m"]]
        lijn = [(yk, self.tunnel(yk)), *((y, h) for y, h in d["vloer"]["tunnel_m"] if y > yk)]

        def op_helling(x0, x1, snede):
            xs = [x0, *(x for x in dal if x0 < x < x1), x1]
            for a, b in zip(xs, xs[1:]):
                for (ya, da, mat), (yb, db, _) in zip(snede, snede[1:]):
                    ha, hb = self.helling(a), self.helling(b)
                    B.vlak(mat, [(a, ya, z(ha + da)), (b, ya, z(hb + da)), (b, yb, z(hb + db)), (a, yb, z(ha + db))])

        def in_tunnel(delen, snede):
            for (ya, ha), (yb, hb) in zip(delen, delen[1:]):
                for (xa, da, mat), (xb, db, _) in zip(snede, snede[1:]):
                    B.vlak(mat, [(xa, ya, z(ha + da)), (xb, ya, z(ha + db)), (xb, yb, z(hb + db)), (xa, yb, z(hb + da))])

        if self.web:
            op_helling(begin, x_over, [(yl, 0, steen), (yk, 0, None)])
            op_helling(x_over, einde, [(ym, 0, steen), (yk, 0, None)])
            in_tunnel(lijn, [(hoek, 0, steen), (einde, 0, None)])
        else:
            goot = lambda maten, na, laag=(1, 2): [(m, -g["diep_m"] if k in laag else 0, "hardsteen") for k, m in enumerate(maten[:-1])] + [(maten[-1], 0, na)]
            land, kolom = goot(g["land_m"], steen), goot(g["kolom_m"], None)
            links, rechts = goot(g["links_m"], steen, (2, 3)), goot(g["rechts_m"], None)
            op_helling(begin, x_goot, [(yl, 0, steen), (yk, 0, None)])
            op_helling(x_goot, x_over, [(yl, 0, "hardsteen"), *land, *kolom])
            op_helling(x_over, hoek, [(ym, 0, "hardsteen"), *land, *kolom])
            op_helling(hoek, put[0], [(ym, 0, "hardsteen"), *land, (g["kolom_m"][0], 0, None)])
            op_helling(put[0], links[-1][0], [(ym, 0, steen), (g["kolom_m"][0], 0, None)])
            op_helling(links[-1][0], rechts[0][0], [(ym, 0, steen), (yk, 0, None)])
            voet = d["trap"]["dwars_m"][0][0]                              # de goot begint tegen de onderste trede
            in_tunnel([(voet, lijn[0][1]), *lijn], rechts)
            in_tunnel(lijn, [*links, rechts[0]])
            h = lijn[0][1]                                             # de hoek van de goot
            for (ya, da, mat), (yb, db, _), (xa, _, _), (xb, _, _) in zip(kolom, kolom[1:], links[::-1], links[-2::-1]):
                for pts in ([(hoek, ya, da), (xa, ya, da), (xb, yb, db), (hoek, yb, db)], [(xa, ya, da), (xa, yk, da), (xb, yk, db), (xb, yb, db)]):
                    B.vlak(mat, [(x, y, z(h + dh)) for x, y, dh in dict.fromkeys(pts)])
            h = self.helling(x_goot)                                   # het begin van de goten
            for q in (land, kolom):
                B.vlak("hardsteen", [(x_goot, y, z(h + dh)) for y, dh, _ in q[:4]])
            B.vlak("hardsteen", [(x, voet, z(lijn[0][1] + dh)) for x, dh, _ in rechts[:4]][::-1])
        (tx0, tx1), h = d["zijtrap"]["x_m"], z(d["zijtrap"]["hoogte_m"][1])       # onder aan de zijtrap
        B.vlak("hardsteen", [(tx0, yl - 0.27, h), (tx1, yl - 0.27, h), (tx1, yl, h), (tx0, yl, h)])
        if self.fijn:                                                  # het putje aan het einde van de goot
            K = Kader(B, (0, 0, z(self.helling(0))), (1, 0, 0), (0, 1, 0), (0, 0, 1), "gietijzer")
            K.doos(put[0], put[1], put[2], put[3], -0.05, 0.004)
            for i in range(1, 7):
                x = put[0] + (put[1] - put[0]) * i / 7
                K.doos(x - 0.012, x + 0.012, put[2] + 0.03, put[3] - 0.03, 0.004, 0.012)
        (x0, x1), h, y0 = d["x_bagage_m"], z(d["vloer"]["bagage_h_m"]), d["lift"]["y_m"][0]
        smal, ya, yb = d["plafond"]["spoor"]["bagage_tot_x_m"], d["licht"]["achter_y_m"], lijn[-1][0]      # onder de sporen smaller (3217)
        B.vlak(steen, [(x0, y0, h), (x1, y0, h), (x1, ya, h), (x0, ya, h)])
        B.vlak(steen, [(x0, ya, h), (smal, ya, h), (smal, yb, h), (x0, yb, h)])

    # --- wanden ---------------------------------------------------------------------------------------------------------

    def tegels(self, K, omtrek, boven_rand, zonder=None):
        """Tegelveld: ruiten met langs de liggende en staande zijden een rij rechte tegels. Schuine zijden hebben die niet,
        en ook niet een staande zijde op de maat `zonder` (tegen een hardstenen plaat) of een korte onder aan een schuine."""
        if oppervlak(omtrek) < 0:
            omtrek = omtrek[::-1]
        if self.web:
            K.vlak([(a, b, 0) for a, b in omtrek], "wandtegel")
            return
        liggend, staand = self.d["tegel"]["rand_m"]
        if len(omtrek) == 4 and max(a for a, _ in omtrek) - min(a for a, _ in omtrek) < 2 * staand:
            K.vlak([(a, b, 0) for a, b in omtrek], "wandtegel_rand")      # alleen een staande rij, op een hoek
            return
        zijden = []
        schuin = [min(abs(p[0] - q[0]), abs(p[1] - q[1])) > 1e-6 for p, q in zip(omtrek, omtrek[1:] + omtrek[:1])]
        for i, (p, q) in enumerate(zip(omtrek, omtrek[1:] + omtrek[:1])):
            lengte = math.dist(p, q)
            n = (-(q[1] - p[1]) / lengte, (q[0] - p[0]) / lengte)               # naar binnen
            maat = staand if abs(n[1]) < 0.01 else liggend if n[1] > 0.99 or (n[1] < -0.99 and boven_rand) else 0.0
            if abs(n[1]) < 0.01 and (p[0] == zonder or lengte < 2 * staand and (schuin[i - 1] or schuin[(i + 1) % len(schuin)])):
                maat = 0.0
            zijden.append((n, n[0] * p[0] + n[1] * p[1] + maat, maat))
        binnen = []
        for (n0, d0, _), (n1, d1, _) in zip(zijden[-1:] + zijden[:-1], zijden):
            det = n0[0] * n1[1] - n0[1] * n1[0]
            binnen.append(((d0 * n1[1] - d1 * n0[1]) / det, (n0[0] * d1 - n1[0] * d0) / det))
        m = len(omtrek)
        for i, (_, _, maat) in enumerate(zijden):
            if maat:
                j = (i + 1) % m
                K.vlak([(*omtrek[i], 0), (*omtrek[j], 0), (*binnen[j], 0), (*binnen[i], 0)], "wandtegel_rand")
        K.vlak([(a, b, 0) for a, b in binnen], "wandtegel_ruit")

    def wand(self, w):
        d = self.d
        K = self.kader(w["langs"], w["op_m"], w["kant"])
        vloer = {"helling": self.helling, "tunnel": self.tunnel}.get(w.get("vloer"))
        plint = w.get("plint_m", [])
        platen = w.get("platen_m", [])
        for a0, a1, boven in w.get("velden_m", []):
            onder = []
            for p0, p1, h in plint:
                q0, q1 = max(a0, p0), min(a1, p1)
                if q1 - q0 > 0.05:                                      # een smaller stuk ligt achter de voet van een pilaster
                    if onder and onder[-1][1] == h:                     # twee blokken op dezelfde hoogte
                        onder[-1] = (q1, h)
                    else:
                        onder += [(q0, h), (q1, h)]
            onder[0], onder[-1] = (a0, onder[0][1]), (a1, onder[-1][1])
            self.tegels(K, [*onder, (a1, boven), (a0, boven)], w.get("boven_rand"), platen[-1] if platen else None)
        for om in w.get("omtrek_m", []):
            self.tegels(K, [tuple(p) for p in om], w.get("boven_rand"))
        self.plint(K, plint, vloer)
        if platen:
            v = d["plint"]["voeg_m"] / 2 if self.fijn else 0
            onder_dek = 1.22 - d["dekplaat"]["dik_m"]
            for i, (a0, a1) in enumerate(zip(platen, platen[1:])):
                a1 -= v if i < len(platen) - 2 else 0
                s = 0 if self.web else d["plint"]["schuin_m"]                 # V-groef onder de dekplaat, en een schuine kant naast de tegels
                e, h = a1 - (s if i == len(platen) - 2 else 0), onder_dek - s
                K.plaat([(a0, vloer(a0) - 0.1), (e, vloer(e) - 0.1), (e, h), (a0, h)], 0, 0.03, achter=False, rand=lambda p, q: abs(p[0] - q[0]) < 1e-9 and e == a1)
                if s:
                    K.vlak([(a0, h, 0.03), (e, h, 0.03), (a1, onder_dek, 0.03 - s), (a0, onder_dek, 0.03 - s)])
                if e < a1:
                    lo, cs = vloer(a1) - 0.1, 0.03 - s
                    K.vlak([(e, lo, 0.03), (a1, lo, cs), (a1, onder_dek, cs), (e, h, 0.03)])
                    K.vlak([(a1, lo, cs), (a1, lo, 0), (a1, onder_dek, 0), (a1, onder_dek, cs)])
                if v and i < len(platen) - 2:
                    self.voeg(K, a1, vloer(a1) - 0.1, h, 0.03)
        for om in w.get("strook_m", []):                                 # de schuine plint langs een trap
            self.schuine_plint(K, om)
        for p in w.get("pilaster", []):
            self.pilaster(K, p, vloer, plint)
            if "eind" in p:                                               # tot het eindvlak van de muur
                K.vlak([(p["m"][1], p["voet"], 0), (p["eind"] - 0.063, p["voet"], 0), (p["eind"] - 0.063, p["boven"], 0), (p["m"][1], p["boven"], 0)])

    def voeg(self, K, a, b0, b1, c, diep=0.012):
        """Donkere voeg, achter het oppervlak."""
        K.vlak([(a - 0.008, b0, c - diep), (a + 0.012, b0, c - diep), (a + 0.012, b1, c - diep), (a - 0.008, b1, c - diep)], "perronvoeg")

    def plint(self, K, blokken, vloer):
        """Hardstenen blokken met een afgeschuinde bovenkant; elk blok ligt recht, zodat de plint trapsgewijs daalt."""
        p = self.d["plint"]
        c, s = p["uit_m"], 0 if self.web else p["schuin_m"]
        naast = lambda i, j: 0 <= j < len(blokken) and abs(blokken[max(i, j)][0] - blokken[min(i, j)][1]) < 1e-6
        for i, (a0, a1, h) in enumerate(blokken):                        # de voeg gaat van het laagste blok af, dan sluit het hoge blok aan op de tegels
            v = p["voeg_m"] if self.fijn else 0
            grens = v and naast(i, i + 1)
            b = a1 - (v if grens and blokken[i + 1][2] >= h else 0)
            if v and naast(i, i - 1) and blokken[i - 1][2] > h:
                a0 += v
            o0, o1 = (vloer(a) - p["diep_m"] for a in (a0, a1))
            K.vlak([(a0, o0, c), (b, o1, c), (b, h - s, c), (a0, h - s, c)])
            if s:
                K.vlak([(a0, h - s, c), (b, h - s, c), (b, h, c - s), (a0, h, c - s)])
            K.vlak([(a0, h, c - s), (b, h, c - s), (b, h, 0), (a0, h, 0)])
            kop = [(o0, c), (h - s, c), *([(h, c - s)] if s else []), (h, 0), (o0, 0)]
            K.vlak([(a0, q, r) for q, r in kop])
            kop = [(o1, c), *kop[1:-1], (o1, 0)]
            K.vlak([(b, q, r) for q, r in kop[::-1]])
            if grens:
                self.voeg(K, a1, o1, min(h, blokken[i + 1][2]) - 0.002, c, s + 0.002)

    def schuine_plint(self, K, omtrek):
        c = self.d["plint"]["uit_m"]
        K.plaat([tuple(p) for p in omtrek], 0, c, achter=False)

    def pilaster(self, K, p, vloer, plint):
        """Vlakke pilaster met afgeschuinde hoeken, kapiteel en voet, of een geblokte pilaster onder een kolom."""
        q = self.d["pilaster"]
        (a0, a1), boven, c = p["m"], p["boven"], p.get("uit_m", q["uit_m"])
        onder = p["onder"] if "onder" in p else min(vloer(a0), vloer(a1)) - 0.1
        voet = p.get("voet")
        if voet is None:                                                 # gelijk met de plint ernaast
            voet = next((h for b0, b1, h in plint if b0 <= a0 + 1e-6 < b1), plint[-1][2] if plint else onder)
        u, w = c + q["voet_uit_m"][0] - q["uit_m"], q["voet_uit_m"][1] + 0.0005          # net voorbij de sprong in de plint
        K.plaat([(a0 - w, onder), (a1 + w, onder), (a1 + w, voet - 0.03), (a0 - w, voet - 0.03)], 0, u, achter=False)
        for i, (x0, x1) in enumerate(((a0 - w, a0), (a1 + w, a1))):                  # afgeschuind naar de schacht
            pts = [(x0, voet - 0.03, 0), (x0, voet - 0.03, u), (x1, voet, c), (x1, voet, 0)]
            K.vlak(pts[::-1] if i == 0 else pts)
        K.vlak([(a0 - w, voet - 0.03, u), (a1 + w, voet - 0.03, u), (a1, voet, c), (a0, voet, c)])
        kap = p.get("kap_m")
        top = kap[1] if kap else boven
        s = 0 if self.web else q["schuin_m"][0 if p["soort"] == "blok" else 1]
        stop = q["stop_m"] if s and top - voet > 2.2 * q["stop_m"][-1][0] else []
        lijn = [(voet, 0.0), *((voet + h, s * f) for h, f in stop), *((top - h, s * f) for h, f in stop[::-1]), (top, 0.0)]
        if p["soort"] == "blok" and self.fijn:
            n = max(1, round((boven - voet) / q["laag_m"]))
            laag, v = (boven - voet) / n, q["voeg_m"]
            for i in range(n):
                self.schacht(K, a0, a1, lijn, voet + laag * i + (v if i else 0), voet + laag * (i + 1), c)
            self.schacht(K, a0 + v, a1 - v, lijn, voet, top, c - v, "perronvoeg")
        else:
            self.schacht(K, a0, a1, lijn, voet, top, c)
        if kap:
            self.kapiteel(K, a0, a1, *kap, c, q["kap_uit_m"])

    @staticmethod
    def schacht(K, a0, a1, lijn, h0, h1, c, mat=None):
        """Stuk van een pilaster van h0 tot h1; lijn geeft per hoogte hoe ver de hoeken zijn afgeschuind."""
        deel = [(h0, _op(lijn, h0)), *(p for p in lijn if h0 + 1e-6 < p[0] < h1 - 1e-6), (h1, _op(lijn, h1))]
        K.vlak([(a0 + s, h, c) for h, s in deel[::-1]] + [(a1 - s, h, c) for h, s in deel], mat)
        for a, om in ((a0, 1), (a1, -1)):
            zij = [(a, h0, 0), *((a, h, c - s) for h, s in deel), (a, h1, 0)]
            K.vlak(zij[::om], mat)
            for (h, s), (k, t) in zip(deel, deel[1:]):
                pts = [(a, h, c - s), (a + om * s, h, c), (a + om * t, k, c), (a, k, c - t)]
                pts = [p for i, p in enumerate(pts) if p != pts[i - 1]]
                if len(pts) > 2:
                    K.vlak(pts[::om], mat)

    def kapiteel(self, K, a0, a1, boven, onder, c, uit):
        """Afgeschuind blok met een bol lijstje eronder (3220 MM): het profiel loopt om de pilaster heen, opzij minder ver."""
        H, (voor, opzij) = boven - onder, uit
        if self.web:
            profiel = [(0.0, 0.0), (1.0, H * 0.4), (1.0, H)]
        else:
            profiel = [(0.0, 0.0), (0.38, 0.004), (0.44, 0.022), (0.30, 0.044), (1.0, 0.08), (1.0, H - 0.030), (0.45, H)]
        ringen = [[(a0 - q * opzij, onder + h, 0), (a0 - q * opzij, onder + h, c + q * voor), (a1 + q * opzij, onder + h, c + q * voor), (a1 + q * opzij, onder + h, 0)]
                  for q, h in profiel]
        for r0, r1 in zip(ringen, ringen[1:]):
            for i in range(3):
                K.vlak([r0[i], r0[i + 1], r1[i + 1], r1[i]])
        K.vlak(ringen[-1])

    # --- trappen --------------------------------------------------------------------------------------------------------

    def treden(self, K, treden, onder, c0, c1, mat="hardsteen", begin=None, wang=False, neusprofiel=False):
        """Trap die in de richting van a daalt. treden: [neus, bovenkant]; onder: de vloer waar de laatste op uitkomt."""
        n, terug = self.d["tree"]["neus_m"], self.d["tree"]["terug_m"]
        lijn, vorig = [], begin
        for i, (a, h) in enumerate(treden):
            volgend = treden[i + 1][1] if i + 1 < len(treden) else onder
            lijn.append((vorig, h))
            if self.web and not neusprofiel:
                lijn += [(a, h)]
                vorig = a
            else:
                lijn += [(a - 0.008, h), (a, h - 0.008), (a, h - n), (a - terug, h - n - terug * 0.6)]
                vorig = a - terug
            lijn.append((vorig, volgend))
            lijn.pop() if i + 1 < len(treden) else None
        for p, q in zip(lijn, lijn[1:]):
            if p != q:                                                   # aan de dwarsneus eindigt het bordes op de velling
                K.vlak([(*p, c0), (*p, c1), (*q, c1), (*q, c0)], mat)
        if wang:                                                         # de zijkant van een trap die vrij uitsteekt
            for c, om in ((c0, -1), (c1, 1)):
                K.vlak([(*p, c) for p in [(begin, onder), *lijn[::-1]]][::om], mat)
        return lijn

    def zijtrapvoet(self, K, bovenlijn, x0, x1):
        """3220 F–F, onder de treden. Beide getrapte zolen zijn 77 cm. De volle breedte is een reconstructie."""
        a, b = bovenlijn[0][0], bovenlijn[-1][0]
        # De binnenboog is op de scan nagenoeg raak aan de horizontaal bij de eerste neus.
        hart, straal, top = a + 0.30, 2.12, 0.105
        n = 10 if self.web else 26
        begin, eind = (math.asin((y - hart) / straal) for y in (a + 0.33, a + 2.15))
        boog = [(hart + straal * math.sin(t), top + straal * (math.cos(t) - 1))
                for t in (begin + (eind - begin) * i / n for i in range(n + 1))]
        links = [(a, -0.90), (a - 0.06, -0.90), (a - 0.06, -1.02), (a - 0.11, -1.02),
                 (a - 0.11, -1.14), (a - 0.16, -1.14), (a - 0.16, -1.26), (a - 0.22, -1.26),
                 (a - 0.22, -1.38), (a + 0.55, -1.38), (a + 0.55, -1.26), (a + 0.49, -1.26),
                 (a + 0.49, -1.14), (a + 0.44, -1.14), (a + 0.44, -1.02), (a + 0.38, -1.02),
                 (a + 0.38, -0.90), (a + 0.33, -0.90)]
        rechts = [(b - 0.52, -1.14), (b - 0.56, -1.14), (b - 0.56, -1.38), (b + 0.21, -1.38),
                  (b + 0.21, -1.26), (b + 0.15, -1.26), (b + 0.15, -1.14), (b + 0.10, -1.14),
                  (b + 0.10, -1.02), (b + 0.05, -1.02), (b + 0.05, -0.90), (b, -0.90)]
        # Sluit de bestaande hardstenen huid. Alleen de onderrand krijgt een vlak over de breedte.
        onder = [bovenlijn[0], *links, *boog, *rechts, bovenlijn[-1]]
        K.plaat([*bovenlijn[::-1], *onder[1:-1]], x0, x1, "baksteen", rand=False)
        for p, q in zip(onder, onder[1:]):
            K.vlak([(*p, x0), (*q, x0), (*q, x1), (*p, x1)], "baksteen")

    def zijtrap(self):
        """Trap uit de hal naar het eerste vlakke stuk (3220 FF), met wangen in liggende tegels."""
        z = self.d["zijtrap"]
        (x0, x1), (neus, aan), (boven, onder), n = z["x_m"], z["neus_m"], z["hoogte_m"], z["treden"]
        op = (boven - onder) / n
        K = Kader(self.B, (0, 0, self.lig.peil), (0, 1, 0), (0, 0, 1), (1, 0, 0), "hardsteen")
        voet = z.get("draagwerk", True)
        lijn = self.treden(K, [(neus + aan * i, boven - op * i) for i in range(n)], onder - 0.02,
                           x0, x1, begin=z["begin_m"], neusprofiel=voet)
        if voet:
            self.zijtrapvoet(K, lijn, x0, x1)
        for x, kant in ((x0, 1), (x1, -1)):
            W = self.kader("y", x, kant)
            veld = [tuple(p) for p in z["veld_m"]]
            W.plaat(veld, 0, 0, "wandtegel" if self.web else "wandtegel_steen", rand=False, achter=False)
            self.schuine_plint(W, z["strook_m"])
            self.pilaster(W, z["pilaster"], None, [])

    def trappen(self):
        """De trap langs de landkant (3220 LL), het bordes en de vier treden naar de tunnelvloer (MM)."""
        t = self.d["trap"]
        K = Kader(self.B, (0, 0, self.lig.peil), (1, 0, 0), (0, 0, 1), (0, 1, 0), "hardsteen")
        y0, y1 = self.d["y_achter_m"], self.d["y_trap_m"]
        begin = t["begin_m"]
        (a0, a1), (c0, c1) = t["hoek_m"]                                # de bovenste trede loopt om de kop van de dekplaat tot de vloer
        self.lijn_vlak(K, [(a0, t["boven_m"][2]), (a1, t["boven_m"][2])], c0, c1)
        for neus, aan, boven, onder, n in (t["boven_m"], t["onder_m"]):
            op = (boven - onder) / n
            lijn = self.treden(K, [(neus + aan * i, boven - op * i) for i in range(n)], onder, y0, y1,
                               begin=begin, neusprofiel=True)
            begin = lijn[-1][0]
        x1, h = self.d["x_tussen_m"], t["onder_m"][3]
        # De eerste dwarsneus is het uiteinde van het bordes. De velling komt in plaats van de laatste 8 mm.
        treden = sorted(tuple(q) for q in t["dwars_m"])
        vlak = treden[0][0] - 0.008
        self.draaibordes(K, begin, x1, y0, vlak, h)
        kruis = Kader(self.B, (0, 0, self.lig.peil), (0, 1, 0), (0, 0, 1), (1, 0, 0), "hardsteen")
        dwars = self.treden(kruis, treden, self.tunnel(0), *t["dwars_x_m"], begin=vlak, neusprofiel=True)
        self.lijn_vlak(kruis, [dwars[-1], (treden[-1][0], dwars[-1][1])], *t["dwars_x_m"])
        if t.get("gewelven", True):
            self.bordesvoet(K, kruis, lijn, x1, y0, y1, h, dwars)
        self.muurkop()

    def draaibordes(self, K, x0, x1, y0, y1, h):
        """Verdeling van de hardsteen op L–L en M–M. De voegen liggen vlak met de stenen."""
        def banden(a, b, voegen):
            r = 0.002
            punten = [a, *(u for q in voegen for u in (q - r, q + r)), b]
            return [(v, w, i % 2) for i, (v, w) in enumerate(zip(punten, punten[1:]))]
        for a, b, dwars in banden(x0, x1, (1.10, 2.23, 3.34)):
            for c, e, langs in banden(y0, y1, (19.62, 20.70, 21.91, 22.91)):
                self.lijn_vlak(K, [(a, h), (b, h)], c, e, "perronvoeg" if dwars or langs else "hardsteen")

    def bordesvoet(self, K, kruis, lijn, x1, y0, y1, h, dwars):
        """3220 L–L, twee gewelven van 2,15 m met een tussenpenant van 55 cm. M–M geeft de wand onder de draai."""
        rug, dek = y1 - 0.13, h - 0.17
        r, n = 1.075, 12 if self.web else 30
        om = [(-1.11, dek), (-1.11, -4.02)]
        for a in (-0.56, 2.14):
            om.append((a, -4.02))
            om.extend((a + r * (1 - math.cos(w)), -3.735 + r * math.sin(w))
                      for w in (math.pi * i / n for i in range(n + 1)))
            om.append((a + 2 * r, -4.02))
        om.extend([(x1, -4.02), (x1, dek)])
        K.plaat(om, y0, rug, "baksteen", rand=lambda p, q: not p[1] == q[1] == dek)
        # Aan de aanloopzijde volgen de laatste vier stootborden de boog tot tegen het bordes.
        x0 = lijn[-1][0]
        bovenzijde = [(x, z) for x, z in lijn if x > om[0][0]]
        wang = [om[0], (x0, dek), *bovenzijde[::-1], (om[0][0], bovenzijde[0][1])]
        K.plaat(wang, y0, rug, "baksteen", rand=lambda p, q: p[0] == q[0] == om[0][0])
        # De achterzijde van de plaat ligt op het metselwerk. Geen tweede loopvlak of tweede scheidingsmuur.
        K.plaat([(x0, dek), (x1, dek), (x1, h), (x0, h)], y0, rug, rand=lambda p, q: p[0] == q[0])
        a, b = self.d["trap"]["dwars_x_m"]
        kant = [(rug, dek), (rug, -4.02), (rug - 0.055, -4.02), (rug - 0.055, -4.14),
                (rug - 0.11, -4.14), (rug - 0.11, -4.26), (rug - 0.165, -4.26),
                (rug - 0.165, -4.38), (rug - 0.22, -4.38), (rug - 0.22, -4.50)]
        voet = dwars[-1][0]
        achter = [(rug + voet - y, z) for y, z in kant[:0:-1]]
        # Sluit de treden over de breedte zonder hun bestaande bovenzijde te herhalen.
        rand = [*kant, *achter, dwars[-1]]
        kruis.plaat([*rand, *dwars[-2:1:-1], dwars[0], (rug, h)], a, b, "baksteen", rand=False)
        for p, q in zip(rand[1:], rand[2:]):
            kruis.vlak([(*p, a), (*q, a), (*q, b), (*p, b)], "baksteen")

    def muurkop(self):
        """Einde van de muur tussen helling en trap, met een brede pilaster op de kop (3220 LL). De dekplaat ligt eroverheen."""
        p = self.d["wand"][2]["pilaster"][0]
        x0, x1 = p["m"][1], p["eind"]
        y0, y1, rand = self.d["y_trap_m"], self.d["y_midden_m"], 0.04
        E = self.kader("y", x0, 1)
        E.vlak([(y0, -2.95, 0), (y1, -2.95, 0), (y1, p["boven"], 0), (y0, p["boven"], 0)])
        self.pilaster(E, {"soort": "vlak", "m": [y0 + rand, y1 - rand], "boven": p["boven"], "voet": p["voet"], "onder": -2.95, "uit_m": x1 - x0}, None, [])
        W, yl = self.d["wand"][2], self.d["y_land_m"]                  # bij de overdekking springt deze muur naar voren
        x, top = W["plint_m"][0][0], max(h for _, h in W["omtrek_m"][0])
        voet = self.helling(x) - 0.05
        self.kader("y", x, 1).vlak([(y1, voet, 0), (yl, voet, 0), (yl, top, 0), (y1, top, 0)], "hardsteen")

    def lijn_vlak(self, K, lijn, c0, c1, mat="hardsteen"):
        for p, q in zip(lijn, lijn[1:]):
            K.vlak([(*p, c0), (*p, c1), (*q, c1), (*q, c0)], mat)

    # --- dekplaten ------------------------------------------------------------------------------------------------------

    def dekplaten(self):
        d = self.d["dekplaat"]
        for s in d["stuk"]:
            self.dekplaat(s)
        if self.web:
            return
        y = self.d["dekplaat"]["stuk"][0]["dwars_m"][0]
        b, dik = d["oor"]["breed_m"] / 2, d["dik_m"]
        for x in d["oor"]["x_m"]:                                         # uitbouw onder de kolommen
            K = Kader(self.B, (x, y, self.lig.z(1.22)), (1, 0, 0), (0, -1, 0), (0, 0, 1), "hardsteen")
            u, s = d["oor"]["uit_m"], 0.03
            om = [(-b, -d["schuin_m"] - 0.01), (b, -d["schuin_m"] - 0.01), (b, u), (-b, u)]
            top = [(-b + s, om[0][1]), (b - s, om[1][1]), (b - s, u - s), (-b + s, u - s)]
            K.vlak([(*p, -EPS) for p in top])
            for i in range(1, 4):
                p, q, r, t = om[i], om[(i + 1) % 4], top[(i + 1) % 4], top[i]
                K.vlak([(*p, -s), (*q, -s), (*r, -EPS), (*t, -EPS)])
                K.vlak([(*p, -dik - EPS), (*q, -dik - EPS), (*q, -s), (*p, -s)])
            K.vlak([(*p, -dik - EPS) for p in om[::-1]])
        # de ronde kop om de kolom op x 5
        (x, y), r = d["kop_x5"]["hart_m"], d["kop_x5"]["straal_m"]
        z, n = self.lig.z(1.22), 10
        boog = [(math.cos(w), math.sin(w)) for w in (-math.pi / 2 + math.pi * i / n for i in range(n + 1))]
        ringen = [[(x + u * q, y + v * q, z - h) for u, v in boog] for q, h in ((r - d["schuin_m"], 0), (r, d["schuin_m"]), (r, dik - 0.02), (r - 0.02, dik))]
        self.B.vlak("hardsteen", ringen[0])
        for r0, r1 in zip(ringen, ringen[1:]):
            for i in range(n):
                self.B.vlak("hardsteen", [r1[i], r1[i + 1], r0[i + 1], r0[i]])

    def dekplaat(self, s):
        """Stenen met afgeschuinde bovenranden; in de voegen een tong en een groef, zoals 3219 ze tekent.

        kop: [begin, eind] of letters ("a", "b" of "ab") waar de schuine rand ook over de kop loopt. in: einden die tegen de zijkant van een andere
        plaat komen; daar loopt alleen de bovenkant door over de schuine rand van die plaat, en is het eindvlak weg."""
        d = self.d["dekplaat"]
        c0, c1 = s["dwars_m"]
        langs_x = s["langs"] == "x"
        K = Kader(self.B, (0, 0, self.lig.peil), (1, 0, 0) if langs_x else (0, 1, 0), (0, 0, 1), (0, 1, 0) if langs_x else (1, 0, 0), "hardsteen")
        dik, t, o = s.get("dik_m", d["dik_m"]), d["schuin_m"], d["onder_m"]
        diep, halve = d["tong_m"]
        m = (c0 + c1) / 2
        if self.web:
            # De kop ligt slechts 7 cm boven het perron. Houd de zichtbare 5 cm afschuining
            # ook in de lichte kijker. De voegen en de schuinte onder de plaat vervallen.
            profiel = [(-dik, c0), (-dik, c1), (-t, c1), (0, c1 - t), (0, c0 + t), (-t, c0)]
        else:
            profiel = [(-dik, c0 + o), (-dik, c1 - o), (-dik + o, c1), (-t, c1), (0, c1 - t), (0, m + halve), (0, m), (0, m - halve), (0, c0 + t), (-t, c0), (-dik + o, c0)]
        if oppervlak(profiel) < 0:
            profiel = profiel[::-1]
        lijn = [tuple(p) for p in s["lijn_m"]]
        kop, tegen = _einden(s.get("kop", "")), _einden(s.get("in", ""))
        if set(kop) & set(tegen):
            raise ValueError("Vrije kop ter plaatse van een aansluitende dekplaat")
        voegen = [] if self.web else s.get("voeg_m", [])
        knik = {p[0]: n for p, n in list(zip(lijn, self.normalen(lijn)))[1:-1]}          # een voeg op een knik ligt in verstek en heeft geen tong
        einden = [(lijn[0], None), *((self.op_lijn(lijn, v), 0 if v in knik else 1 if i % 2 == 0 else -1) for i, v in enumerate(voegen)), (lijn[-1], None)]
        v = d["voeg_m"] / 2
        for i, ((p, kp), (q, kq)) in enumerate(zip(einden, einden[1:])):
            deel = [p, *(r for r in lijn if p[0] + 1e-6 < r[0] < q[0] - 1e-6), q]
            ns = [knik.get(r[0], n) if k == 0 else n for r, n, k in zip(deel, self.normalen(deel), [kp, *[1] * (len(deel) - 2), kq])]
            ringen = []
            for j, (r, n) in enumerate(zip(deel, ns)):
                ring = []
                richting = (n[1], -n[0])
                for h, c in profiel:
                    u = 0.0
                    if j == 0 and kp is not None:
                        u = v + kp * diep * max(0.0, 1 - abs(c - m) / halve)
                    if j == len(deel) - 1 and kq is not None:
                        u = -v + kq * diep * max(0.0, 1 - abs(c - m) / halve)
                    if h == 0 and j == 0 and i == 0 and "a" in tegen:
                        u = -t
                    if h == 0 and j == len(deel) - 1 and i == len(einden) - 2 and "b" in tegen:
                        u = t
                    ring.append((r[0] + n[0] * h + richting[0] * u, r[1] + n[1] * h + richting[1] * u, c))
                ringen.append(ring)
            k = len(profiel)
            for eind, om, waar in ((0, 1, "a" in kop and i == 0), (-1, -1, "b" in kop and i == len(einden) - 2)):
                if not waar:
                    continue
                buiten = ringen[eind]                                     # de kop zelf komt tot de onderkant van de schuine rand
                ringen[eind] = [(a + om * t, b, c) for a, b, c in buiten]
                laag = [(a, b + min(0.0, -t - h), c) for (a, b, c), (h, _) in zip(buiten, profiel)]
                for a in range(k):
                    b = (a + 1) % k
                    v4 = [laag[a], laag[b], ringen[eind][b], ringen[eind][a]]
                    v4 = v4 if om > 0 else v4[::-1]
                    ha, hb = profiel[a][0], profiel[b][0]
                    if (ha == 0) == (hb == 0):
                        K.vlak(v4)
                    else:                                                 # de hoekkeper loopt van de lage hoek naar de bovenkant
                        q = laag[b] if ha == 0 else laag[a]
                        j = v4.index(q)
                        v4 = v4[j:] + v4[:j]
                        K.vlak([v4[0], v4[1], v4[2]])
                        K.vlak([v4[0], v4[2], v4[3]])
                (ringen.insert(0, laag) if om > 0 else ringen.append(laag))
            for r0, r1 in zip(ringen[1 if "a" in kop and i == 0 else 0:], ringen[2 if "a" in kop and i == 0 else 1:len(ringen) - (1 if "b" in kop and i == len(einden) - 2 else 0)]):
                for a in range(k):
                    b = (a + 1) % k
                    K.vlak([r0[a], r0[b], r1[b], r1[a]])
            for ring, tong, weg in ((ringen[0][::-1], kp, i == 0 and "a" in tegen), (ringen[-1], kq, i == len(einden) - 2 and "b" in tegen)):
                if weg:
                    continue
                if not tong:
                    K.vlak(ring)
                    continue
                hart = next(j for j, p in enumerate(profiel) if p == (0, m))          # de tong staat voor het vlak van de voeg
                hart = k - 1 - hart if ring is not ringen[-1] else hart
                K.vlak(ring[:hart] + ring[hart + 1:])
                for q0, q1 in ((ring[hart - 1], ring[hart]), (ring[hart], ring[hart + 1])):
                    K.vlak([q0, q1, (q1[0], q1[1] - 0.02, q1[2]), (q0[0], q0[1] - 0.02, q0[2])])
        if voegen:                                                        # specie, net onder het oppervlak
            w = d["voeg_diep_m"]
            kern = [(-dik + o + w * 0.4, c0 + w), (-dik + w, c0 + o + w * 0.4), (-dik + w, c1 - o - w * 0.4), (-dik + o + w * 0.4, c1 - w), (-t - w * 0.4, c1 - w), (-w, c1 - t - w * 0.4), (-w, c0 + t + w * 0.4), (-t - w * 0.4, c0 + w)]
            K.veeg([(lijn[0][0] + 0.05, lijn[0][1]), *lijn[1:-1], self.op_lijn(lijn, lijn[-1][0] - 0.05)], kern, "perronvoeg")

    @staticmethod
    def op_lijn(lijn, a):
        return (a, _op(lijn, a))

    @staticmethod
    def normalen(lijn):
        """Omhoog wijzende normaal per punt; in de knik verlengd zodat de dikte gelijk blijft, aan de einden loodrecht op de voeg."""
        uit = []
        for i, p in enumerate(lijn):
            t = [((b[0] - a[0]), (b[1] - a[1])) for a, b in ((lijn[i - 1], p) if i else (None, None), (p, lijn[i + 1]) if i + 1 < len(lijn) else (None, None)) if a]
            e = [(-y / math.hypot(x, y), x / math.hypot(x, y)) for x, y in t]
            s = (sum(q[0] for q in e), sum(q[1] for q in e))
            f = math.hypot(*s)
            g = (s[0] / f, s[1] / f)
            r = 1 / (g[0] * e[0][0] + g[1] * e[0][1])
            uit.append((g[0] * r, g[1] * r))
        return uit

    # --- plafonds -------------------------------------------------------------------------------------------------------

    def troggen(self, K, a0, a1, p, c0, c1):
        """Plafond van ijzeren balken met gemetselde troggen ertussen, van a0 tot a1."""
        d = self.d["plafond"]
        h, b, f, n = p["onder_m"], p.get("balk_breed_m", d["balk_breed_m"]) / 2, p.get("flens_m", d["flens_m"]), 3 if self.web else 6
        balken = [p["eerste_m"] + p["veld_m"] * i for i in range(p["aantal"])]
        for x in balken:
            for pts in ([(x - b, h), (x + b, h)], [(x + b, h), (x + b, h + f)], [(x - b, h + f), (x - b, h)]):
                K.vlak([(*pts[0], c0), (*pts[1], c0), (*pts[1], c1), (*pts[0], c1)], "gietijzer")
        randen = [a0, *(q for x in balken for q in (x - b, x + b)), a1]
        for x0, x1 in zip(randen[::2], randen[1::2]):
            if x1 - x0 < 0.02:
                continue
            pijl = d["pijl_m"] if x1 - x0 > 0.25 else 0.0                 # smalle stukken naast een kop zijn dicht gemetseld
            boog = []
            for i in range(n + 1):
                t = i / n
                boog.append((x0 + (x1 - x0) * t, h + f + pijl * 4 * t * (1 - t)))
            for q, r in zip(boog, boog[1:]):
                K.vlak([(*q, c0), (*r, c0), (*r, c1), (*q, c1)], "baksteen")
            rand = [(x0, h), (x1, h), *boog[::-1]]                        # de wand onder de boog
            K.vlak([(*q, c0) for q in rand], "baksteen")
            K.vlak([(*q, c1) for q in rand[::-1]], "baksteen")

    def lat(self, K, a0, a1, onder, boven, achter, voor, schuin, van, voegen=(), top=True):
        """Liggende steen met een afgeschuinde onderkant, die van van[0] tot van[1] loopt, en als top een afgeschuinde bovenkant."""
        if self.web:
            K.plaat([(a0, onder), (a1, onder), (a1, boven), (a0, boven)], achter, voor, achter=False)
            return
        s2 = schuin if top else 0.0

        def ring(a, s):
            return [(a, onder, achter), (a, onder, voor - s), (a, onder + s, voor), (a, boven - s2, voor), (a, boven, voor - s2), (a, boven, achter)]
        s0, s1 = max(a0, van[0]), min(a1, van[1])
        maat = lambda a: schuin if s0 + schuin <= a <= s1 - schuin or (a >= s1 and s1 == a1) else 0.0
        g = self.d["plint"]["voeg_m"] / 2 if self.fijn else 0.0
        voegen = [q for q in voegen if a0 < q < a1] if self.fijn else []
        for b0, b1 in zip([a0, *voegen], [*voegen, a1]):
            b0, b1 = b0 + (g if b0 != a0 else 0), b1 - (g if b1 != a1 else 0)
            knik = [q for q in (s0, s0 + schuin, s1 - schuin, s1) if b0 + 1e-6 < q < b1 - 1e-6 and not (q >= s1 - schuin and s1 == a1)]
            ringen = [ring(q, maat(q)) for q in (b0, *knik, b1)]
            for r0, r1 in zip(ringen, ringen[1:]):
                for i in range(5):
                    pts = [r0[i], r1[i], r1[i + 1], r0[i + 1]]
                    pts = [p for j, p in enumerate(pts) if p != pts[j - 1]]
                    if len(pts) > 2:
                        K.vlak(pts)
            K.vlak(ringen[0])
            K.vlak(ringen[-1][::-1])
        for q in voegen:
            self.voeg(K, q, onder + min(schuin, 0.012), boven - s2, voor)
            K.vlak([(q - 0.006, onder + 0.012, achter), (q + 0.010, onder + 0.012, achter), (q + 0.010, onder + 0.012, voor - 0.012), (q - 0.006, onder + 0.012, voor - 0.012)], "perronvoeg")

    def lijst(self, K, p):
        """Hardstenen lijst onder het plafond."""
        q = self.d["plafond"]["lijst_m"]
        self.lat(K, *p["lijst_van_m"], p["onder_m"] - q["hoog_m"], p["onder_m"], 0.0, q["uit_m"], q["schuin_m"], p["schuin_van_m"], p["voegen_m"])

    def plafonds(self):
        d, p = self.d, self.d["plafond"]
        yk, yl = d["y_kolom_m"], d["y_land_m"]
        K = Kader(self.B, (0, 0, self.lig.peil), (1, 0, 0), (0, 0, 1), (0, 1, 0), "hardsteen")
        o = p["overdekking"]
        x0, x1 = o["kop_m"]
        self.troggen(K, x0, x1, o, yl, yk)
        for op, kant in ((yk, -1), (yl, 1)):
            self.lijst(self.kader("x", op, kant), o)
        # het metselwerk onder de hardstenen balken aan de koppen
        h = 1.22 - d["dekplaat"]["stuk"][5]["dik_m"]
        onder = o["onder_m"] - p["lijst_m"]["hoog_m"]
        for x, kant, e in ((x0, -1, o["lijst_van_m"][0]), (x1, 1, o["lijst_van_m"][1])):
            for op, om in ((yk, -1), (yl, 1)):                           # de wand naast de kop, boven de pilaster
                self.kader("x", op, om).vlak([(min(x, e), onder, 0), (max(x, e), onder, 0), (max(x, e), 1.047, 0), (min(x, e), 1.047, 0)])
            self.kader("y", x, kant).vlak([(yl, o["onder_m"], 0), (yk, o["onder_m"], 0), (yk, h, 0), (yl, h, 0)], "baksteen")
        # de personentunnel
        r, L = p["personen"], p["latei"]
        xp, xt = d["x_personen_m"], d["x_tussen_m"]
        D = Kader(self.B, (0, 0, self.lig.peil), (0, 1, 0), (0, 0, 1), (1, 0, 0), "hardsteen")
        self.troggen(D, *r["y_m"], r, xp, xt)
        for x, kant in ((xp, 1), (xt, -1)):
            self.lijst(self.kader("y", x, kant), r)
        # de latei boven de ingang: een hardstenen balk, en daaronder een U-balk, metselwerk en een I-balk
        K = self.kader("x", yk, -1)
        (steen, ijzer), h, onder = L["terug_m"], L["steen_m"], L["onder_m"]
        self.lat(K, xp, xt, h, L["boven_m"], -steen - L["diep_m"], -steen, L["schuin_m"], L["schuin_van_m"], [L["voeg_m"]], top=False)
        K.plaat([(xp, onder), (xt, onder), (xt, h), (xp, h)], -ijzer - 0.08, -ijzer, "gietijzer", achter=False)
        K.plaat([(xp, onder + EPS), (xt, onder + EPS), (xt, h), (xp, h)], yk - r["y_m"][0], -ijzer - 0.08, "baksteen", voor=False, achter=False)

    # --- de tussenmuur --------------------------------------------------------------------------------------------------

    def tussendeur(self):
        """Doorgang naar de bagagetunnel met een ijzeren hekdeur (3198) en vier treden omlaag."""
        d = self.d["deur"]
        K = self.kader("y", self.d["x_tussen_m"], -1)
        (o0, o1), (b0, b1), (g0, g1) = d["opening_m"], d["buiten_m"], d["dag_m"]
        (l1, l0), (aanzet, top) = d["latei_m"], d["boog_m"]
        vloer, u, diep = self.tunnel(0), d["steen_uit_m"], d["steen_diep_m"]
        for a0, a1 in ((b0, o0), (o1, b1)):
            K.plaat([(a0, vloer - 0.05), (a1, vloer - 0.05), (a1, l0), (a0, l0)], -diep, u, achter=True)
            K.plaat([(a0, vloer - 0.05), (a1, vloer - 0.05), (a1, d["voet_m"]), (a0, d["voet_m"])], u, u + 0.03, achter=False)
        n = 2 if self.web else 8                                          # de segmentboog in de latei
        m, half, pijl = (o0 + o1) / 2, (o1 - o0) / 2, top - aanzet
        r = (half * half + pijl * pijl) / (2 * pijl)
        boog = [(m + half * (2 * i / n - 1), top - r + math.sqrt(r * r - (half * (2 * i / n - 1)) ** 2)) for i in range(n + 1)]
        K.plaat([*boog, (o1, l0), (o0, l0)], -diep, u - EPS, achter=True)
        K.plaat([(b0 + 0.02, l0), (b1 - 0.02, l0), (b1, l0 + 0.05), (b1, l1 - 0.03), (b1 - 0.02, l1), (b0 + 0.02, l1), (b0, l1 - 0.03), (b0, l0 + 0.05)],
               -diep, d["latei_uit_m"], achter=True)
        # de dag tussen de omlijsting en de bagagetunnel
        xt, xb = self.d["x_tussen_m"], self.d["x_bagage_m"][0]
        boven, voet = d["dag_boven_m"], self.d["vloer"]["bagage_h_m"]
        for y, kant in ((g0, 1), (g1, -1)):
            W = self.kader("x", y, kant)
            self.tegels(W, [(xt + diep, voet), (xb, voet), (xb, boven), (xt + diep, boven)], False)
        P = Kader(self.B, (0, 0, self.lig.peil), (1, 0, 0), (0, 0, 1), (0, 1, 0), "hardsteen")
        P.vlak([(xt + diep, boven, g0), (xb, boven, g0), (xb, boven, g1), (xt + diep, boven, g1)], "baksteen")
        self.treden(P, [tuple(t) for t in d["treden_m"]], voet, g0, g1, begin=xt, wang=True)
        # gezien vanuit de personentunnel, zoals het aanzicht op 3198: daar is rechts de landkant
        Hekdeur(Kader(self.B, (d["poort_x_m"], (g0 + g1) / 2, self.lig.z(vloer)), (0, -1, 0), (0, 0, 1), (-1, 0, 0)), self.d["poort"]).bouw()

    def glasraam(self):
        """Gegoten ijzeren glasraam in de tussenmuur, met roeden in een zeshoekig patroon (3224-1 scan 04)."""
        r = self.d["raam"]
        K = self.kader("y", self.d["x_tussen_m"], -1)
        (b0, b1, h0, h1), (g0, g1, k0, k1) = r["buiten_m"], r["glas_m"]
        u = self.d["deur"]["steen_uit_m"]
        ring = lambda q: [(g0 - q, k0 - q), (g1 + q, k0 - q), (g1 + q, k1 + q), (g0 - q, k1 + q)]
        buiten = [(b0, h0), (b1, h0), (b1, h1), (b0, h1)]
        from . import tussenraam
        tussenraam.bouw(K, r, buiten, ring, u, self.d["x_tussen_m"] - self.d["x_bagage_m"][0], self.web)

    # --- bagagetunnel, lift en licht ------------------------------------------------------------------------------------

    def bagagetunnel(self):
        """Ruwe wanden en plafond, en het plateau van de lift in de vloer van het perron."""
        d, B = self.d, self.B
        (x0, x1), y0, voet = d["x_bagage_m"], d["lift"]["y_m"][0], d["vloer"]["bagage_h_m"]
        p, licht, L = d["plafond"]["bagage"], d["licht"]["achter_y_m"], d["lift"]
        boven = p["onder_m"] + d["plafond"]["flens_m"]
        # de wand met de doorgang en het raam
        W, e, r = self.kader("y", x0, 1), d["deur"], d["raam"]
        (g0, g1), gb, w = e["dag_m"], e["dag_boven_m"], r["rand_m"]
        a0, a1, h0, h1 = r["glas_m"][0] - w, r["glas_m"][1] + w, r["glas_m"][2] - w, r["glas_m"][3] + w
        for q0, q1, k0, k1 in ((y0, a0, voet, boven), (a0, a1, voet, h0), (a0, a1, h1, boven), (a1, g0, voet, boven), (g0, g1, gb, boven), (g1, licht, voet, boven)):
            W.vlak([(q0, k0, 0), (q1, k0, 0), (q1, k1, 0), (q0, k1, 0)], "baksteen")
        self.kader("y", x1, -1).vlak([(y0, voet, 0), (licht, voet, 0), (licht, boven, 0), (y0, boven, 0)], "baksteen")
        self.kader("x", y0, 1).vlak([(x0, voet, 0), (x1, voet, 0), (x1, boven, 0), (x0, boven, 0)], "baksteen")
        from . import dienstwand
        dienstwand.bouw(self, W, x0, x1, y0, licht, g0, g1)
        K = Kader(B, (0, 0, self.lig.peil), (0, 1, 0), (0, 0, 1), (1, 0, 0), "hardsteen")
        from . import bagagedek
        bagagedek.bouw(self, K, L, p, x0, x1, boven)

    def perronmuur(self):
        """Raam onder de kantsteen boven elke tunnel (3195), met de ligger, de dorpel en de schuine lichtschacht erachter."""
        d, B = self.d, self.B
        L = d["licht"]
        rand = next(r for r in self.lig.p["perron"]["rand"] if r["steen_m"] == 2.5 and r["kant"] == 1)
        muur = rand["y_m"] - self.lig.p["perron"]["muur"]["voet_m"][0][0]
        (r0, r1), yr, ya, onder = L["raam_h_m"], L["raam_y_m"], L["achter_y_m"], L["dorpel_onder_m"]
        ligger, dorpel = ([tuple(p) for p in L[n]] for n in ("ligger_m", "dorpel_m"))
        steen = d["plafond"]["spoor"]["steen_m"][2]
        for i, m in enumerate(d["muurraam"]):
            x0, x1 = m["x_m"]
            tx = (d["x_personen_m"], d["x_tussen_m"]) if i == 0 else d["x_bagage_m"]
            D = Kader(B, (0, 0, self.lig.peil), (0, 1, 0), (0, 0, 1), (1, 0, 0), "hardsteen")
            D.plaat(ligger, x0, x1, "gietijzer", rand=lambda p, q: min(p[1], q[1]) < ligger[0][1] - EPS)
            D.plaat([(muur, onder), dorpel[0], *dorpel[1:-1], (dorpel[-2][0] + 0.088, onder)], x0, x1, rand=lambda p, q: max(p[1], q[1]) > onder + EPS)
            K = self.kader("x", yr, 1)
            K.mat = "gietijzer"
            x = x0
            profiel = self.hoofd and i == 0 and m.get("middennaad", True)
            for helft, breed in enumerate(m["raam_m"]):
                marge = [L["marge_m"][0 if abs(q - e) < 0.01 else 1] for q, e in ((x, x0), (x + breed, x1))]
                kant = (-1, 1)[helft] if profiel else 0
                self.muurraam(K, x, x + breed, marge, L, kant)
                x += breed
            if profiel:
                self.sluitnaad((x0 + x1) / 2, L, m.get("lip", True))
            F = self.kader("x", muur, 1)
            F.vlak([(x0, -0.30, 0), (x1, -0.30, 0), (x1, onder, 0), (x0, onder, 0)], "baksteen")
            # de schuine bodem van de lichtschacht en de achterkant van de muur, boven de tunnel onder de sporen
            (yv, hv), (yo, ho) = dorpel[-2:]
            F.vlak([(tx[0], hv, yv - muur), (tx[0], ho, yo - muur), (tx[1], ho, yo - muur), (tx[1], hv, yv - muur)][::-1], "hardsteen")
            A = self.kader("x", ya, -1)
            A.vlak([(tx[0], steen, 0), (tx[1], steen, 0), (tx[1], ho, 0), (tx[0], ho, 0)], "baksteen")
            # wangen van de lichtschacht; die van de dag aan de spoorkant zijn de koppen van de perronmuur (perron.py)
            boven, (yd, hd) = ligger[0][1], dorpel[2]
            for x, kant in ((tx[0], 1), (tx[1], -1)):
                self.kader("y", x + kant * 0.0005, kant).vlak([(ya, ho, 0), dorpel[-2] + (0,), dorpel[-3] + (0,), (yd, hd, 0), (yd, boven, 0), (ya, boven, 0)], "baksteen")

    def sluitnaad(self, x, L, lip):
        """3195 E–F. Eén buitenhuid voor de twee aansluitende helften, de overlap hoort links."""
        K = Kader(self.B, (x, L["raam_y_m"], self.lig.peil), (1, 0, 0), (0, 1, 0), (0, 0, 1), "gietijzer")
        voet = [(-0.0175, 0)]
        if lip:
            voet.extend([(-0.015, 0), (-0.015, -0.008), (-0.0144, -0.0094), (-0.013, -0.010),
                         (0.013, -0.010), (0.0144, -0.0094), (0.015, -0.008), (0.015, 0)])
        # De verbreding ligt 5 mm vóór het buitenste glasvlak. De bol buiten de arcering blijft open.
        kant = [(0.0175, 0), (0.0175, 0.015), (0.025, 0.015), (0.025, 0.020),
                (0.0215, 0.0235), (0.019, 0.027), (0.0175, 0.030)]
        K.plaat([*voet, *kant, *((-a, b) for a, b in kant[:0:-1])], *L["ruit_h_m"])

    def muurraam(self, K, x0, x1, marge, L, kant=0):
        """Eén raam: een gegoten plaat met een kraal om de ruiten en staande roeden."""
        (h0, h1), (r0, r1) = L["raam_h_m"], L["ruit_h_m"]
        kraal, dun, dik = L["rand_m"]
        a0, a1 = x0 + marge[0], x1 - marge[1]
        ruit = [(a0, r0), (a1, r0), (a1, r1), (a0, r1)]
        K.vlak([(*p, 0.010) for p in ruit], "glas")
        if self.web and not kant:
            return
        if not self.web:
            K.vlak([(*p, 0.006) for p in ruit[::-1]], "glas")
        for a, b in ((h0, r0), (r1, h1)):
            K.doos(x0, x1, a, b, 0.0, dun)
        if kant <= 0:
            K.doos(x0, a0, r0, r1, 0.0, dun)
        if kant >= 0:
            K.doos(a1, x1, r0, r1, 0.0, dun)
        k0, k1 = min(kraal, marge[0]), min(kraal, marge[1])
        K.doos(a0 - k0, a1 + k1, r0 - kraal, r0, dun, dik)
        K.doos(a0 - k0, a1 + k1, r1, r1 + kraal, dun, dik)
        if kant <= 0:
            K.doos(a0 - k0, a0, r0, r1, dun, dik, dicht=False)
        if kant >= 0:
            K.doos(a1, a1 + k1, r0, r1, dun, dik, dicht=False)
        w, grootst = L["roede_m"]
        n = math.ceil((a1 - a0 + w) / (grootst + w) - 1e-6)
        stap = (a1 - a0 + w) / n
        for i in range(1, n):
            K.doos(a0 + stap * i - w, a0 + stap * i, r0, r1, 0.0, dik, dicht=False)
        if self.web:
            return
        pen = L["pen_m"]
        w = pen["breed_m"]
        p0, p1 = (e + k * (pen["marge_m"][0 if m == L["marge_m"][0] else 1] + w / 2) for e, k, m in ((x0, 1, marge[0]), (x1, -1, marge[1])))
        n = round((p1 - p0) / pen["stap_m"] + 0.2)
        for i in range(n + 1):
            x = p0 + (p1 - p0) * i / n
            K.doos(x - w / 2, x + w / 2, h0 - pen["laag_m"], h0, 0.0, dun)

    def onder_de_sporen(self):
        """De tunnels lopen onder de sporen door tot de rand van het middenperron; daar gaat C5 verder."""
        d = self.d
        s, ya = d["plafond"]["spoor"], d["licht"]["achter_y_m"]
        (y0, y1), h, (s0, s1, sh) = s["y_m"], s["onder_m"], s["steen_m"]
        (b0, b1), smal, vloer = d["x_bagage_m"], s["bagage_tot_x_m"], d["vloer"]["bagage_h_m"]
        l = d["plafond"]["ligger"]
        self.kader("x", ya, -1).vlak([(smal, vloer, 0), (b1, vloer, 0), (b1, sh, 0), (smal, sh, 0)], "baksteen")       # hier wordt de bagagetunnel smaller
        for x0, x1, voet in ((d["x_personen_m"], d["x_tussen_m"], self.tunnel(y1)), (b0, smal, vloer)):
            P = Kader(self.B, (0, 0, self.lig.peil), (0, 1, 0), (0, 0, 1), (1, 0, 0), "baksteen")
            P.plaat([(s0, h), (s1, h), (s1, sh), (s0, sh)], x0, x1, "hardsteen", voor=False, achter=False)      # de steen onder de perronmuur
            if self.web:
                P.vlak([(y0, h, x0), (y0, h, x1), (y1, h, x1), (y1, h, x0)][::-1])
            else:
                self.troggen(P, y0, y1, {**l, "onder_m": h}, x0, x1)
            if x0 != d["x_personen_m"]:
                for x, kant in ((x0, 1), (x1, -1)):
                    self.kader("y", x, kant).vlak([(ya, voet, 0), (y1, voet, 0), (y1, h, 0), (ya, h, 0)], "baksteen")

    def nagels(self):
        """De bolle nagelkoppen onder de draagliggers (3348-1 scan 09): een vorm per ligger, met twee rijen over beide tunnels."""
        l, B = self.d["plafond"]["ligger"], self.B
        r, h = l["kop_m"]
        n, ringen = 10, [(r, 0.0), (r * 0.80, -h * 0.62), (r * 0.40, -h * 0.94)]
        B.vorm("tunnel_nagels")
        for van, tot, m in l["nagel_m"]:
            for i in range(m + 1):
                x = l["begin_x_m"] + van + (tot - van) * i / m
                for y in (-l["rij_m"] / 2, l["rij_m"] / 2):
                    lagen = [[(x + q * math.cos(2 * math.pi * k / n), y + q * math.sin(2 * math.pi * k / n), z) for k in range(n)] for q, z in ringen]
                    for a, b in zip(lagen, lagen[1:]):
                        for k in range(n):
                            B.vlak("gietijzer", [a[k - 1], b[k - 1], b[k], a[k]])
                    B.vlak("gietijzer", lagen[-1][::-1])
        z = self.lig.z(self.d["plafond"]["spoor"]["onder_m"])
        for i in range(l["aantal"]):
            zet(B, f"{NAAM}_nagels_{i + 1:02d}", "tunnel_nagels", Matrix.Translation((0, l["eerste_m"] + l["veld_m"] * i, z)))

    # --- leuningen ------------------------------------------------------------------------------------------------------

    def leuning(self, l):
        d, B = self.d["leuning"], self.B
        pts = [(x, y, self.lig.z(h)) for x, y, h in l["punten_m"]]
        zij = l.get("wand_x_m") in self.d["zijtrap"]["x_m"]
        if zij:
            # Laat de bocht raak beginnen aan de rechte regel. Het hek levert het sluitvlak al.
            x, y, h = pts[0]
            pts.insert(1, (x, y - 0.015, h))
        if "eindstijl_m" in l:
            x, y, h = pts[0]
            pts.insert(1, (x - 0.015, y, h))
        hek.rail3d(B, pts, d, self.web, kop0=False)
        if "eindstijl_m" in l:
            # De gevorkte voet staat dwars op de looprichting, beide sloffen achter de velling.
            x, y = l["eindstijl_m"]
            trap = self.d["trap"]["boven_m"]
            x, voet = min(x, trap[0] - 0.030), self.lig.z(trap[2])
            # Centreer de schacht onder het hout. Houd de buitenvoet 3 mm naast de steen.
            y = l["plaat_m"] + self.d["hek"]["eindstijl"]["been_m"] + self.d["hek"]["voetplaat_m"][1] + 0.003
            if self.web:
                K = self.kader("x", y, 1)
                K.doos(x - 0.020, x + 0.020, trap[2], pts[0][2] - self.lig.peil - d["strip_m"][2] + 0.007, -0.02, 0.02, "gietijzer")
            else:
                rek = (pts[0][2] - voet + 0.007) / self.d["hek"]["hoogte_m"]
                m = Matrix.Translation((x, y, voet)) @ Matrix.Diagonal((1, 1, rek, 1))
                zet(B, f"{hek.DEEL}.hek_trapstijl", "hek_trapstijl", m)
        as_ = 1 if "wand_x_m" in l else 0
        dwars = pts[-1][1 - as_]
        lijn = sorted((p[as_], p[2]) for p in pts if abs(p[1 - as_] - dwars) < 0.011)
        r, onder = d["steun_dik_m"], d["strip_m"][2]
        p = lambda q, w, z: (w, q, z) if as_ else (q, w, z)
        for q in l["steunen_m"]:                                          # steun: uit de wand, dan omhoog naar de strip
            h = _op(lijn, q) - onder
            muur = l.get("wand_x_m", l.get("wand_y_m"))
            B.staaf("gietijzer", p(q, muur, h - 0.09), p(q, dwars, h - 0.07), r, 6)
            B.staaf("gietijzer", p(q, dwars, h - 0.075), p(q, dwars, h + 0.004), r, 6)
            if self.web:
                continue
            K = self.kader("y" if as_ else "x", muur, 1 if dwars > muur else -1)
            K.stang((q, h - 0.09 - self.lig.peil, 0.0), (q, h - 0.09 - self.lig.peil, 0.010), d["rozet_m"], 10, True, "gietijzer")
        plaat = self.lig.z(1.22 - self.d["dekplaat"]["dik_m"] / 2)
        for q in l["stijlen_m"]:                                          # stijltjes, met een oog tegen de zijkant van de dekplaat
            B.staaf("gietijzer", p(q, dwars, plaat - 0.03), p(q, dwars, _op(lijn, q) - onder + 0.01), d["stijltje_m"], 6)
            B.staaf("gietijzer", p(q, l["plaat_m"], plaat), p(q, dwars, plaat), d["stijltje_m"], 6)


# --- tegels -------------------------------------------------------------------------------------------------------------

def _tegels(B, t, peil):
    """Materialen van de wandtegels, en de UV-laag in meters: ruiten, een rij langs de rand, en liggende tegels."""
    zijde = t["diagonaal_m"] / math.sqrt(2)
    glad = dict(voeg_m=0.0035, kopvoeg_m=0.0035, hoek_m=0.002, ruwe_kant_m=0.0002, scherp_m=0.0012, bol_m=0.004, relief_m=0.0015, rand_donker=0.12,
                ruw=0.22, golf_m=0.0, scheef_m=0.0, rij_spreiding=0.0, lengte_spreiding=0.0, verband_spreiding=0.0, hoogte_spreiding_m=0.0003,
                kanteling=0.006, korrel_m=0.0, korrel=0.02, toon_spreiding=0.05, donker_deel=0.02, donker_toon=0.88, vlekken=0.05, nat=0.0,
                kleur=t["kleur"], kleur2=t["kleur2"], voeg_kleur=t["voeg_kleur"], zand_kleur=[q * 1.5 for q in t["voeg_kleur"]])
    rij = t["rand_m"][0]
    steenwerk("wandtegel_ruit", {**glad, "lengte_m": zijde, "rij_m": zijde, "verband": "recht"}, LAAG)
    steenwerk("wandtegel_rand", {**glad, "lengte_m": t["rand_lengte_m"], "rij_m": rij, "verband": "recht"}, LAAG)
    steenwerk("wandtegel_steen", {**glad, "lengte_m": t["steen_m"][0], "rij_m": t["steen_m"][1]}, LAAG)
    w = math.sqrt(0.5)

    def leg(objs):
        for naam in (NAAM, "perronzijde.midden_tunnel"):                 # ook de gang onder het middenperron (C5)
            if naam in objs:
                leg_op(objs[naam].data)

    def leg_op(me):
        if "UVMap" not in me.uv_layers:
            me.uv_layers.new(name="UVMap")
        laag = me.uv_layers.get(LAAG) or me.uv_layers.new(name=LAAG, do_init=False)
        soort = {i: m.name for i, m in enumerate(me.materials) if m.name.startswith("wandtegel_")}
        for p in me.polygons:
            naam = soort.get(p.material_index)
            if not naam:
                continue
            co = [me.vertices[i].co for i in p.vertices]
            langs_x = abs(p.normal.y) > abs(p.normal.x)
            na, nb = t["nul_x_m"] if langs_x else t["nul_y_m"]
            ab = [((v.x if langs_x else v.y) - na, v.z - nb - peil) for v in co]
            if naam == "wandtegel_ruit":
                uv = [((a + b) * w, (b - a) * w) for a, b in ab]
            elif naam == "wandtegel_steen":
                uv = [(v.y - t["steen_nul_m"][0], v.z - t["steen_nul_m"][1] - peil) for v in co]
            else:                                                        # een strook: u langs de langste zijde, v dwars, één tegel breed
                n = len(ab)
                i = max(range(n), key=lambda k: math.dist(ab[k], ab[(k + 1) % n]))
                (ax, ay), (bx, by) = ab[i], ab[(i + 1) % n]
                lengte = math.dist((ax, ay), (bx, by))
                r = ((bx - ax) / lengte, (by - ay) / lengte)
                uv = [((a - ax) * r[0] + (b - ay) * r[1], (b - ay) * r[0] - (a - ax) * r[1]) for a, b in ab]
                breed = max(abs(v) for _, v in uv) or 1.0
                uv = [(u, abs(v) * rij / breed) for u, v in uv]
            for k, q in zip(p.loop_indices, uv):
                laag.data[k].uv = q
        me.uv_layers["UVMap"].active = True
        me.uv_layers["UVMap"].active_render = True
    B.na_objecten.append(leg)
