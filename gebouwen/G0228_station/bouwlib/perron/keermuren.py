"""Keermuren en hekken langs het hoofdperron (C6).

Zuidelijk loopt een muur met treden van het perron naar het plein, met een siersmeedijzeren hek (sierhek.py) en een dwarsmuur met
een poort. Noordelijk volgt een lage muur met een spijlenhek de helling van het perron. Onder de lage kap staat de derde muur, met
steunberen onder de stijlen. Bij het machinegebouw staat een tweede poort met een gebogen muur en een erf (noordpoort.py).
Maten: [bouwdeel.keermuren] in gebouw.toml. Zie boom/C_perron/C6_keermuren_en_hekken/README.md.
"""
import math

from mathutils import Matrix

from .ligging import Ligging
from .noordpoort import Noordpoort
from .sierhek import Poort, Smeedwerk
from .staal import Kader, zet

NAAM = "perronzijde.keermuren"


def bouw(B, D):
    m = D["perronzijde"].get("keermuren")
    if m:
        Keermuren(B, Ligging(D), m).bouw()


def resten(a, b, weg):
    """De stukken van [a, b] die overblijven als de stukken in weg er niet meer staan."""
    uit = [(a, b)]
    for w0, w1 in weg:
        uit = [s for p, q in uit for s in ((p, min(q, w0)), (max(p, w1), q)) if s[1] - s[0] > 1e-6]
    return uit


class Keermuren:
    def __init__(self, B, lig, m):
        self.B, self.lig, self.m, self.web = B, lig, m, getattr(B, "web", False)
        self.n = {}

    def bouw(self):
        B = self.B
        B.vorm("keermuren")
        self.zuid()
        self.dwars()
        self.noord()
        self.kap()
        self.oprit()
        noordpoort = Noordpoort(self)
        noordpoort.vast()
        noordpoort.drempel(self.kader_poort(), *self.m["dwars"]["drempel_h_m"])
        zet(B, NAAM, "keermuren")
        self.sierhek()
        self.poort()
        self.spijlenhek()
        noordpoort.hekken()
        B.kies("perronzijde")

    # --- hulp -----------------------------------------------------------------------------------------------------------

    def maak(self, naam, bouw, hoogte=0.0, helling=0.0):
        """Een losse vorm in eigen assen: a = x, b = z, c = -y. helling: zoveel stijgt a per meter, met de staanders te lood."""
        B, nu = self.B, self.B.v
        B.vorm(naam)
        bouw(Kader(B, (0, 0, hoogte), (1, 0, helling), (0, 0, 1), (0, -1, 0)))
        B.v = nu

    def zet(self, vorm, matrix):
        self.n[vorm] = self.n.get(vorm, 0) + 1
        zet(self.B, f"perronzijde.{vorm}_{self.n[vorm]:02d}", vorm, matrix)

    def treden(self):
        """De treden van de zuidelijke muur, zonder de stukken die er in het peiljaar niet meer stonden: (tred, y0, y1)."""
        weg = self.m["zuid"]["weg_y_m"] if self.m["toestand"] == "peiljaar" else []
        return [(t, *s) for t in self.m["zuid"]["treden"] for s in resten(t[0], t[1], weg)]

    # --- hardsteen en metselwerk van het zuidelijke deel ----------------------------------------------------------------

    def deksteen(self, K, a0, a1, h, kop0=False, kop1=False, voegen=()):
        """Deksteen van a0 tot a1 met de neus aan de voorkant (c+) en, met kop0 of kop1, ook om het einde."""
        z, mat = self.m["zuid"], "hardsteen"
        v, rug, dik = z["voorrand_m"], [(z["rug_m"][0][0], 0.0)] + [tuple(p) for p in z["rug_m"][1:]], z["steen_dik_m"]
        if self.web:
            K.doos(a0, a1, h - dik, h, rug[2][0], v + 0.04, mat)
            return
        neus = [tuple(p) for p in z["neus_m"]]

        def achter(b):                                            # de rug op diepte b onder de bovenkant
            for (n0, b0), (n1, b1) in zip(rug, rug[1:4]):
                if b1 <= b <= b0 and b0 > b1:
                    return n0 + (n1 - n0) * (b0 - b) / (b0 - b1)
            return rug[-1][0]

        rand = [neus[0]]                                          # de neus, met de hoogten van de rug ertussen
        for (u0, b0), (u1, b1) in zip(neus, neus[1:]):
            rand += [(u0 + (u1 - u0) * (b0 - b) / (b0 - b1), b) for _, b in rug if b1 < b < b0] + [(u1, b1)]

        def blok(p, q, kp, kq, e, mat):
            """Eén steen; e < 0: iets kleiner, voor de specie in de voegen."""
            ring = [[(x, h + b + e, c) for x, c in ((p - kp * u, achter(b) - e), (p - kp * u, v + u + e), (q + kq * u, v + u + e), (q + kq * u, achter(b) - e))]
                    for u, b in rand]
            for r0, r1 in zip(ring, ring[1:]):
                for i in (1, 3) if e else range(4):
                    k = (i + 1) % 4
                    if i != 3 or r0[3] != r1[3]:
                        K.vlak([r1[i], r1[k], r0[k], r0[i]], mat)
            K.vlak(ring[0], mat)
            if not e:
                K.vlak(ring[-1][::-1], mat)

        gg = [a0, *[x for x in voegen if a0 + 0.3 < x < a1 - 0.3], a1]
        s = 0.0025
        for i, (p, q) in enumerate(zip(gg, gg[1:])):
            blok(p + (s if i else 0), q - (s if i < len(gg) - 2 else 0), kop0 and i == 0, kop1 and i == len(gg) - 2, 0.0, mat)
        if len(gg) > 2:
            blok(gg[1] - 0.05, gg[-2] + 0.05, False, False, -0.004, "perronvoeg")      # specie, 4 mm terug

    def muur(self, K, a0, a1, top, uit=0.0, kop=True):
        """Metselwerk onder de deksteen; uit: zoveel steekt het aan de voorkant onder +0,35 uit; kop: de voet steekt ook aan het begin uit."""
        z = self.m["zuid"]
        (v, r), voet, h = z["muur_m"], z["voet_m"], z["breed_m"]["h_m"]
        stuk = [(top, 0.0)] + ([(h, uit)] if uit else [])
        if self.web:
            voet, stuk = voet[-1:], stuk[:1]
        for i, (b, x) in enumerate(stuk):
            K.doos(a0, a1, stuk[i + 1][0] if i + 1 < len(stuk) else voet[0][0], b, r, v + x, "baksteen")
        for (b, x), (b1, _) in zip(voet, voet[1:]):
            K.doos(a0 - (x if kop else 0.0), a1, b1, b, r - x, v + x + uit, "baksteen")

    def oprit(self):
        """De straat loopt op naar de poort; elke snede geeft [y, hoogte] op een x. Geen driehoek ligt plat op het plein."""
        q, z = self.m["oprit"], self.lig.peil
        for (xa, *a), (xb, *b) in zip(q["sneden_m"], q["sneden_m"][1:]):
            for a0, a1, b0, b1 in zip(a, a[1:], b, b[1:]):
                p = [(x, y, z + h) for x, (y, h) in ((xa, a0), (xb, b0), (xb, b1), (xa, a1))]
                deling = [[[p[(k + i) % 4] for i in f] for f in ((0, 1, 2), (0, 2, 3))] for k in (0, 1)]
                plat = [sum(all(abs(v[2]) < 1e-6 for v in f) for f in d) for d in deling]
                for f in deling[plat.index(min(plat))]:
                    self.B.vlak(q["mat"], f)

    def kader_zuid(self):
        return Kader(self.B, (self.m["zuid"]["hart_x_m"], 0, self.lig.peil), (0, 1, 0), (0, 0, 1), (1, 0, 0))

    def kader_dwars(self):
        return Kader(self.B, (0, self.m["dwars"]["hart_y_m"], self.lig.peil), (1, 0, 0), (0, 0, 1), (0, -1, 0))

    def kader_poort(self):
        d = self.m["dwars"]
        return Kader(self.B, (d["poort_x_m"], d["hart_y_m"], self.lig.peil), (1, 0, 0), (0, 0, 1), (0, -1, 0))

    def zuid(self):
        z, K, vak, d = self.m["zuid"], self.kader_zuid(), self.m["sierhek"]["vak_m"], self.m["dwars"]
        tt = self.treden()
        # Lage en hoge vakken op dezelfde hoogte horen bij een tred.
        stuk = []
        for (_, _, h, _, _), p, q in tt:
            if stuk and stuk[-1][0] == h and abs(stuk[-1][2] - p) < 1e-6:
                stuk[-1][2] = q
            else:
                stuk.append([h, p, q])
        achter = d["hart_y_m"] - z["rug_m"][0][0]                 # hier sluit de steen van de dwarsmuur aan
        for i, (h, p, q) in enumerate(stuk):
            hoek = abs(p - d["hart_y_m"]) < 1e-6
            volgt = i + 1 < len(stuk) and abs(stuk[i + 1][1] - q) < 1e-6
            einde = z["eind_m"] if not volgt and q < d["hart_y_m"] else 0.0
            a0, a1 = achter if hoek else p - z["sprong_m"], q + (0.03 if volgt else einde + 0.024 if einde else 0.0)
            voegen = [p + (1.5 + 2 * k) * vak for k in range(8)]
            m0, m1, vanaf = d["hart_y_m"] if hoek else p - z["eind_m"], q - z["eind_m"] if volgt else q + einde, z["breed_m"]["vanaf_y_m"]
            if m0 < vanaf < m1:                                   # naast het perron is de muur onderaan dikker (FF)
                self.muur(K, m0, vanaf, h - z["steen_dik_m"], kop=False)
                m0 = vanaf
            self.muur(K, m0, m1, h - z["steen_dik_m"], z["breed_m"]["uit_m"] if m0 >= vanaf else 0.0, kop=m0 != vanaf)
            if p < d["hart_y_m"] - 0.1 < q and not hoek:          # in de toestand van de tekening loopt de muur onder de dwarsmuur door
                y0 = d["hart_y_m"] - z["voorrand_m"]
                self.deksteen(K, a0, y0, h, True, False, voegen)
                self.deksteen(K, achter, a1, h, False, False, voegen)
            else:
                self.deksteen(K, a0, a1, h, not hoek, bool(einde), voegen)

    def dwars(self):
        """Muur van de keermuur naar het douanegebouw, onderbroken door de poort."""
        d, z, K, b = self.m["dwars"], self.m["zuid"], self.kader_dwars(), self.m["poort"]["steen"]["blok_m"]["a_m"][1]
        links, rechts, vak = d["poort_x_m"] - b, d["poort_x_m"] + b, self.m["sierhek"]["vak_m"]
        x0 = z["hart_x_m"] + z["rug_m"][2][0] + 0.002              # net achter de steen van de keermuur
        self.deksteen(K, x0, links, d["h_m"], False, True)
        self.deksteen(K, rechts, d["eind_x_m"], d["h_m"], True, False, [d["poort_x_m"] + self.m["poort"]["stijl_a_m"] + 1.510 + 0.5 * vak])
        self.muur(K, z["hart_x_m"] + z["muur_m"][1] + 0.001, links, d["h_m"] - z["steen_dik_m"])
        self.muur(K, rechts, d["eind_x_m"], d["h_m"] - z["steen_dik_m"])

    # --- het sierhek ----------------------------------------------------------------------------------------------------

    def soorten(self):
        """Het lage en het hoge hek, met hoogten boven de deksteen."""
        s = self.m["sierhek"]
        onder = {k: s["vorm"][k] for k in ("onder_dun_m", "onder_dik_m")}
        return {k: {"spits_m": 0.0, "krulblad_m": 0.0, **s[k], **onder} for k in ("laag", "hoog")}

    def over_sprong(self, K):
        """Stijl op de hogere steen: twee regels lopen door, de andere eindigen op de stijl (3223, 'Overgangen bij H')."""
        m = self.soorten()["laag"]
        S, laag = Smeedwerk(K, self.m["sierhek"], m), m["regel_h_m"]
        lager = [h - 0.18 for h in laag]
        for h in laag:
            S.door(h) if any(abs(h - q) < 1e-6 for q in lager) else S.eindplaat(h, 1)
        for h in lager:
            if not any(abs(h - q) < 1e-6 for q in laag):
                S.eindplaat(h, -1)

    def sierhek(self):
        z, s, soort = self.m["zuid"], self.m["sierhek"], self.soorten()
        vak, w = s["vak_m"], s["stijl_m"][0] / 2
        werk = lambda k: (lambda K: Smeedwerk(K, s, soort[k]))
        laag, hoog = soort["laag"]["regel_h_m"], soort["hoog"]["regel_h_m"]
        p1 = self.m["poort"]
        rand = p1["stijl_a_m"] + p1["vast_m"][0] / 2              # buitenkant van de poortstijl
        zuidrand = self.m["dwars"]["poort_x_m"] - rand - z["hart_x_m"]

        def over_hoog(K):
            S = werk("hoog")(K)
            [S.door(h) for h in hoog]

        def over_laag(K):
            S = werk("laag")(K)
            [S.door(h) for h in laag]

        def over_eind(k, kant):
            def f(K):
                S = werk(k)(K)
                [S.lasstrip(h, kant, soort[k]) for h in soort[k]["regel_h_m"]]
            return f

        def over_wissel(K):
            """Waar het lage hek hoog wordt (D, E, F): drie regels lopen door met een strip aan beide kanten."""
            S, L = werk("hoog")(K), werk("laag")(K)
            for h in hoog:
                S.lasstrip(h, 1, soort["hoog"])
                if h in laag:
                    L.lasstrip(h, -1, soort["laag"], over=False)
            L.eindplaat(laag[-1], -1)

        def dwars_begin(K):
            S = werk("hoog")(K)
            [S.lasstrip(h, 1, soort["hoog"], over=False) for h in hoog]

        def bij_poort(a, kant):
            def f(K):
                S = werk("hoog")(K)
                [S.lasstrip(h, kant, {**soort["hoog"], "eerste_m": 0.1325}, over=False, stijl=a) for h in hoog]
            return f

        def rest(K):
            werk("hoog")(K).rest(zuidrand)
            bij_poort(zuidrand, -1)(K)

        if not self.web:
            for naam, f in (("over_laag", over_laag), ("over_hoog", over_hoog), ("over_sprong", self.over_sprong), ("over_wissel", over_wissel),
                            ("over_laag_begin", over_eind("laag", 1)), ("over_laag_eind", over_eind("laag", -1)),
                            ("over_hoog_begin", over_eind("hoog", 1)), ("over_hoog_eind", over_eind("hoog", -1)), ("dwars_begin", dwars_begin),
                            ("noord_begin", bij_poort(w, 1)),
                            ("punt", lambda K: werk("laag")(K).punt_onder(vak - soort["laag"]["eerste_m"], laag[0] - 0.02)),
                            ("punt_kort", lambda K: werk("laag")(K).punt_onder(vak - soort["laag"]["eerste_m"], laag[0] - 0.02, laag[0] - 0.05 - s["vorm"]["onder_dun_m"][1][1]))):
                self.maak("sierhek_" + naam, f)
        self.maak("sierhek_rest", rest)
        for k in soort:
            self.maak(f"sierhek_{k}_vak", lambda K: werk(k)(K).vak())
            self.maak(f"sierhek_{k}_stijl", lambda K: werk(k)(K).stijl())
        over = (lambda naam, M: None) if self.web else (lambda naam, M: self.zet("sierhek_" + naam, M))

        # Langs de keermuur: a loopt naar het noorden en de kijker staat aan de stationskant.
        draai = Matrix.Rotation(math.pi / 2, 4, "Z")
        op = lambda y, h: Matrix.Translation((z["hart_x_m"], y, self.lig.z(h))) @ draai
        tt = self.treden()
        for i, ((_, _, h, _, k), p, q) in enumerate(tt):
            n = round((q - p) / vak)
            vorige = tt[i - 1] if i and abs(tt[i - 1][2] - p) < 1e-6 else None
            volgende = tt[i + 1] if i + 1 < len(tt) and abs(tt[i + 1][1] - q) < 1e-6 else None
            for j in range(n):
                y = p + j * vak
                self.zet(f"sierhek_{k}_vak", op(y, h))
                self.zet(f"sierhek_{k}_stijl", op(y, h))
                if k == "laag":
                    over("punt_kort" if j == n - 1 and volgende and volgende[0][2] > h else "punt", op(y, h))
                if j:
                    over("over_" + k, op(y, h))
                elif not vorige:
                    over(f"over_{k}_begin", op(y, h))
                else:
                    over("over_sprong" if vorige[0][2] < h else "over_wissel" if vorige[0][4] != k else "over_" + k, op(y, h))
            if not volgende:
                self.zet(f"sierhek_{k}_stijl", op(q, h))
                over(f"over_{k}_eind", op(q, h))

        # Op de dwarsmuur: a loopt naar het douanegebouw en de kijker staat op het plein.
        d = self.m["dwars"]
        op = lambda x: Matrix.Translation((x, d["hart_y_m"], self.lig.z(d["h_m"])))
        self.zet("sierhek_hoog_vak", op(z["hart_x_m"]))
        self.zet("sierhek_rest", op(z["hart_x_m"]))
        over("dwars_begin", op(z["hart_x_m"]))
        x = d["poort_x_m"] + rand - w
        over("noord_begin", op(x))
        for j in range(3):
            self.zet("sierhek_hoog_vak", op(x + j * vak))
            self.zet("sierhek_hoog_stijl", op(x + (j + 1) * vak))
            over("over_hoog" if j < 2 else "over_hoog_eind", op(x + (j + 1) * vak))

    def poort(self):
        p, d = self.m["poort"], self.m["dwars"]
        s = {**self.m["sierhek"]}
        P = lambda K: Poort(K, s, p)
        self.maak("poort_vleugel", lambda K: P(K).vleugel(), 0)
        self.maak("poort_midden", lambda K: P(K).midden())

        def vast(K):
            for kant in (-1, 1):
                P(K).paal(kant)
                P(K).steen(kant)
        self.maak("poort_stijlen", vast)
        op = Matrix.Translation((d["poort_x_m"], d["hart_y_m"], self.lig.peil))
        voor = op @ Matrix.Translation((0, -p["draai_m"][1], 0))
        self.zet("poort_vleugel", voor)
        self.zet("poort_vleugel", voor @ Matrix.Rotation(math.pi, 4, "Z"))
        self.zet("poort_midden", voor)
        self.zet("poort_stijlen", op)

    # --- het noordelijke deel -------------------------------------------------------------------------------------------

    def kader_noord(self):
        n = self.m["noord"]
        w = math.radians(n["hoek_graden"])
        return Kader(self.B, (*n["begin_m"], self.lig.peil), (math.cos(w), math.sin(w), 0), (0, 0, 1), (math.sin(w), -math.cos(w), 0))

    def hoogte(self, s):
        """Bovenkant van de rollaag op s meter van punt Z."""
        for lang, h0, h1 in self.m["noord"]["stukken_m"]:
            if s <= lang + 1e-6:
                return h0 + (h1 - h0) * s / lang
            s -= lang
        return h1

    def stijl_s(self):
        n = self.m["noord"]
        lang = sum(q[0] for q in n["stukken_m"])
        return [n["eerste_kop_m"] + n["stap_m"] * i for i in range(int((lang - n["eerste_kop_m"]) / n["stap_m"] + 1.01))]

    def rollaag(self, K, a0, a1, h0, h1, c0, c1, hoog):
        """Stenen op hun kant tussen c0 en c1 (c1 is de vrije kant), van hoogte h0 naar h1."""
        mat = "baksteen" if self.web else "perron_rollaag"
        K.vlak([(a0, h0, c1), (a1, h1, c1), (a1, h1, c0), (a0, h0, c0)], mat)
        K.vlak([(a0, h0 - hoog, c1), (a1, h1 - hoog, c1), (a1, h1, c1), (a0, h0, c1)], "baksteen")

    def noord(self):
        n, K = self.m["noord"], self.kader_noord()
        (breed, hoog), onder, (vh, vu) = n["rollaag_m"], n["muur_onder_m"], n["voet_m"]
        s = 0.0
        kb, kd, op, dik = n["kop_m"]
        eind = sum(q[0] for q in n["stukken_m"]) + kb / 2 - 0.004
        for i, (lang, h0, h1) in enumerate(n["stukken_m"]):
            t = s + lang if i < len(n["stukken_m"]) - 1 else eind
            self.rollaag(K, s, t, h0, h1, 0.0, breed, hoog)
            K.vlak([(s, onder, breed), (t, onder, breed), (t, h1 - hoog, breed), (s, h0 - hoog, breed)], "baksteen")
            K.vlak([(t, onder, 0), (s, onder, 0), (s, h0, 0), (t, h1, 0)], "baksteen")
            s = t
        K.vlak([(eind, onder, breed), (eind, onder, 0), (eind, h1, 0), (eind, h1, breed)], "baksteen")
        if not self.web:
            K.doos(0, eind + vu, onder, vh, breed - 0.05, breed + vu, "baksteen")
        for q in self.stijl_s():
            h, f = self.hoogte(q) + op, 0.012
            if self.web:
                K.doos(q - kb / 2, q + kb / 2, h - dik, h, -kd / 2, kd / 2 + 0.002, "hardsteen", dicht=True)
                continue
            K.plaat([(q - kb / 2, h - dik), (q + kb / 2, h - dik), (q + kb / 2, h - f), (q + kb / 2 - f, h), (q - kb / 2 + f, h), (q - kb / 2, h - f)],
                    -kd / 2, kd / 2 + 0.002, "hardsteen")
        self.beer(n["blok"]["x_m"], n["blok"]["y_m"], n["blok"], [(n["blok"]["y_m"][0], n["blok"]["y_m"][0] + n["blok"]["hardsteen_m"][0]),
                                                                (n["blok"]["y_m"][1] - n["blok"]["hardsteen_m"][1], n["blok"]["y_m"][1])])

    def beer(self, x, y_m, q, steen, kern=1.00):
        """Blok metselwerk onder een stijl van de kap, met schuine schouders en hardsteen onder de ankers."""
        K = Kader(self.B, (x, 0, self.lig.peil), (1, 0, 0), (0, 0, 1), (0, -1, 0))
        b, (top, laag), (vol, h), onder = q["half_m"], q["h_m"], q["schouder_m"], self.m["noord"]["muur_onder_m"]
        k = h + vol - b                                           # 45 graden
        K.plaat([(-vol, onder), (vol, onder), (vol, h), (b, k), (b, kern), (-b, kern), (-b, k), (-vol, h)], -y_m[1], -y_m[0], "baksteen")
        for y0, y1 in steen:
            K.doos(-b - 0.002, b + 0.002, laag, top, -y1 - 0.002, -y0 + 0.002, "hardsteen")

    def kap(self):
        """De muur onder de stijlen van de lage kap, van het bestelgoederengebouw tot het blok bij Z."""
        q, B = self.m["kap"], self.B
        K = Kader(B, (0, 0, self.lig.peil), (1, 0, 0), (0, 0, 1), (0, -1, 0))
        (x0, x1), (y0, y1), top, hoog = q["x_m"], q["rollaag_m"], q["top_m"], q["hoog_m"]
        self.rollaag(K, x0, x1, top, top, -y1, -y0, hoog)
        K.vlak([(x0, top - hoog, -y1), (x1, top - hoog, -y1), (x1, top - hoog, -y0), (x0, top - hoog, -y0)][::-1], "baksteen")
        muur, (vh, vy), onder = q["muur_y_m"], q["voet_m"], q["onder_m"]
        if self.web:
            K.vlak([(x0, onder, -muur), (x1, onder, -muur), (x1, top - hoog, -muur), (x0, top - hoog, -muur)], "baksteen")
        else:
            for y, h1, h0 in q["sprong_m"]:
                K.doos(x0, x1, h0, h1, -y1, -y, "baksteen")
            K.doos(x0, x1, vh, q["sprong_m"][-1][2], -y1, -muur, "baksteen")
            K.doos(x0, x1, onder, vh, -y1, -vy, "baksteen")
        for x in q["beer_x_m"]:
            self.beer(x, q["beer_y_m"], {"half_m": q["beer_half_m"], "h_m": q["beer_h_m"], "schouder_m": q["beer_schouder_m"]}, q["beer_steen_m"], q["beer_kern_m"])

    # --- het spijlenhek -------------------------------------------------------------------------------------------------

    def spijlvak(self, K, lang, n, eerste):
        """Drie regels van hoekstaal met spijlen, van stijl naar stijl. c+ wijst van het perron af."""
        q = self.m["spijlenhek"]
        for i, (h, staand, liggend, d) in enumerate(q["regel_m"]):
            o = -1 if i < 2 else 1                                # de onderste regel staat andersom
            pr = [(0, 0), (0, liggend), (o * d, liggend), (o * d, d), (o * staand, d), (o * staand, 0)]
            if self.web:
                K.doos(0, lang, h, h + o * staand, 0, liggend, dicht=True)
            else:
                K.veeg([(0, h), (lang, h)], pr)
        b, d = q["spijl_m"]
        h0, h1 = q["regel_m"][2][0], q["regel_m"][1][0]
        stap = (lang - 2 * eerste) / (n - 1)
        for i in range(n):
            a = eerste + i * stap
            K.doos(a - b / 2, a + b / 2, h0 + 0.001, h1 - 0.001, -d, -0.0002)
            if not self.web:
                S = Smeedwerk(K, self.m["sierhek"], self.soorten()["laag"])
                for h in (h0 + 0.017, h1 - 0.017):
                    S.K.vlak([(a - 0.006, h, -d - 0.0002), (a, h + 0.006, -d - 0.004), (a + 0.006, h, -d - 0.0002)])
                    S.K.vlak([(a + 0.006, h, -d - 0.0002), (a, h - 0.006, -d - 0.004), (a - 0.006, h, -d - 0.0002)])

    def spijlstijl(self, K):
        """Stijl op a = 0: een strook voor de regels langs met een brede flens erachter, op een voetplaat."""
        q = self.m["spijlenhek"]
        (b, f, d), c, op = q["stijl_m"], q["regel_m"][0][2], self.m["noord"]["kop_m"][2]
        K.doos(-b / 2, b / 2, op, q["hoog_m"] - 0.001, -0.012, c, dicht=False)
        K.doos(-f / 2, f / 2, op, q["hoog_m"] - 0.001, c, c + d)
        if not self.web:
            v, w, t = q["voet_m"]
            K.doos(-v, v, op, op + t, -w, w + c, dicht=True)
            K.stang((0, op + t, -0.035), (0, op + t + 0.018, -0.035), 0.016, 6, True)

    def spijlenhek(self):
        q, n, N = self.m["spijlenhek"], self.m["noord"], self.kader_noord()
        stap, ss = n["stap_m"], self.stijl_s()
        self.maak("spijlenhek_stijl", self.spijlstijl)
        op = lambda s: Matrix([(N.a.x, -N.c.x, 0, N.p(s, 0).x), (N.a.y, -N.c.y, 0, N.p(s, 0).y), (0, 0, 1, self.lig.z(self.hoogte(s))), (0, 0, 0, 1)])
        for s in ss:
            self.zet("spijlenhek_stijl", op(s))
        # Een vorm per helling: een plaatsing kan draaien en schuiven, maar niet scheeftrekken.
        vormen = {}
        for s, t in zip(ss, ss[1:]):
            helling = round((self.hoogte(t) - self.hoogte(s)) / stap, 5)
            if helling not in vormen:
                vormen[helling] = "spijlenhek_helling_" + "ab"[len(vormen) - (0.0 in vormen)] if helling else "spijlenhek_vak"
                self.maak(vormen[helling], lambda K: self.spijlvak(K, stap, q["spijlen"], q["spijl_eerste_m"]), helling=helling)
            self.zet(vormen[helling], op(s))

        def eind(K):                                              # het laatste stuk gaat schuin naar de eindstijl van de perronkap
            P, Q = N.p(ss[0], self.hoogte(ss[0])), (n["begin_m"][0], q["kap_y_m"])
            r = (P.xy - Matrix.Identity(2) @ P.xy.__class__(Q))
            lang = r.length
            r.normalize()
            L = Kader(self.B, (*Q, P.z), (r.x, r.y, 0), (0, 0, 1), (r.y, -r.x, 0))
            self.spijlvak(L, lang, 6, 0.19)
            K_ = Kader(self.B, N.p(ss[-1], self.hoogte(ss[-1])), N.a, N.b, N.c)
            h, staand, liggend, d = q["regel_m"][0]
            K_.plaat([(0, h - staand), (0, h), (0.115, h), (0.132, h - 0.010), (0.130, h - 0.035), (0.100, h - staand)], 0.0003, d)      # rond einde aan de noordkant
            K_.doos(0, 0.120, h - d, h - 0.0003, 0.0003, liggend)
        self.maak("spijlenhek_eind", eind)
        self.zet("spijlenhek_eind", Matrix())
