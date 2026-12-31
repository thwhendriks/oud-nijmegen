"""Vloer, randen en openingen van het middenperron, met de trappen en de gang eronder (C5.1).

Maten: [bouwdeel.middenperron] in gebouw.toml, van HUA 959-3216, 3217, 3218 (ligging) en 3199 (openingen, trappen en hekken). De
rand, de rollagen en de vloer zijn dezelfde bouwstenen als bij het hoofdperron (perron.py), het tegelwerk, de dekplaten en de
trappen die van de tunneltoegang (tunnel.py), en het hek is hek.py. Zie boom/C_perron/C5_middenperron/C5.1_ligging_en_perron.md.
"""
import math

from mathutils import Matrix, Vector

from . import hek, perron
from .ligging import Ligging
from .staal import Kader, zet
from .tunnel import Tunnel, _op

VLOER, TUNNEL = "perronzijde.midden_vloer", "perronzijde.midden_tunnel"
STROOK = (0.345, 0.256)            # bovenkant van de schuine plint boven de neuzen, en boven een vlak bordes (3220 LL)


def bouw(B, D):
    lig = Ligging(D)
    d = {**{k: lig.p["perron"][k] for k in ("kantsteen", "muur")}, **lig.p["middenperron"], "bestrating": []}
    B.vorm("midden_vloer")
    perron._vloer(B, lig, {**d, "vloer": [*d["vloer"], *_raster(d)]})
    mat = "perron" if getattr(B, "web", False) else "perron_" + d["steen_standaard"]
    for v in d["koppen"]["vlak_m"]:
        _plat(B, lig, mat, v)
    for r in d["rand"]:
        perron._rand(B, lig, d, r)
    for r in d["rollaag"]:
        perron._rollaag(B, lig, d, r)
    zet(B, VLOER, "midden_vloer")
    if B.detail > 0:
        Gang(B, lig, d["gang"]).bouw()
    B.kies("perronzijde")


def _plat(B, lig, mat, punten):
    """Vlak met de bovenkant omhoog; een scheef vierkant in twee driehoeken."""
    p = [Vector((x, y, lig.z(h))) for x, y, h in punten]
    if sum(a.x * b.y - b.x * a.y for a, b in zip(p, p[1:] + p[:1])) < 0:
        p = p[::-1]
    if len(p) == 4 and abs((p[1] - p[0]).cross(p[3] - p[0]).normalized().dot(p[2] - p[0])) > 1e-4:
        B.vlak(mat, p[:3])
        B.vlak(mat, [p[0], p[2], p[3]])
    else:
        B.vlak(mat, p)


def _raster(d):
    """Vloerdelen tussen de dwarssneden, met de openingen eruit gelaten."""
    dwars, gaten = d["dwars_m"], d["gat_m"]
    xs = sorted({s[0] for s in dwars} | {x for g in gaten for x in g[:2]})

    def snede(x, y0, y1):
        i = next(i for i in range(1, len(dwars)) if x <= dwars[i][0] + 1e-9)
        (xa, *a), (xb, *b) = dwars[i - 1], dwars[i]
        t = (x - xa) / (xb - xa)
        lijn = [(p[0], p[1] + (q[1] - p[1]) * t) for p, q in zip(a, b)]
        return [x, [y0, _op(lijn, y0)], *([y, h] for y, h in lijn if y0 + 1e-6 < y < y1 - 1e-6), [y1, _op(lijn, y1)]]
    delen = []
    for x0, x1 in zip(xs, xs[1:]):
        y, eind = dwars[0][1][0], dwars[0][-1][0]
        for _, _, ya, yb in sorted((g for g in gaten if g[0] < (x0 + x1) / 2 < g[1]), key=lambda g: g[2]):
            delen.append({"sneden_m": [snede(x0, y, ya), snede(x1, y, ya)]})
            y = yb
        delen.append({"sneden_m": [snede(x0, y, eind), snede(x1, y, eind)]})
    return delen


class _Spiegel:
    """Bouwer die alles spiegelt om een lijn y = as: de landkant van het middenperron heeft dezelfde ramen als het hoofdperron."""

    def __init__(self, B, as_m):
        self.B, self.as_m, self.web, self.detail = B, as_m, getattr(B, "web", False), B.detail

    def vlak(self, mat, pts):
        self.B.vlak(mat, [(p[0], 2 * self.as_m - p[1], p[2]) for p in pts[::-1]])


class Gang(Tunnel):
    def __init__(self, B, lig, g):
        super().__init__(B, lig, {**lig.p["tunnel"], "helling_m": g["helling_m"], "vloer": {**lig.p["tunnel"]["vloer"], "tunnel_m": g["tunnel_m"]}})
        self.g = self.noordkop(g) if g.get("noordkop", True) else g
        self.dek = g["dek_m"] - self.d["dekplaat"]["dik_m"]

    def noordkop(self, g):
        """De oude strook van 3199 ligt in de latere wand van seinhuis P. Laat de hekregels ingemetseld."""
        d = self.lig.p["middenperron"]["gebouwtjes"]
        plint = d["seinhuis"]["x_m"][1] + d["plint_m"][1]
        vakken = list(g["stuk_m"])
        a, b, _, laag = vakken[7]
        voet = d["voet_m"]
        vakken[7] = [a, b, voet, laag]
        platen = list(g["dekplaat"])
        for i in (14, 15):
            lijn = platen[i]["lijn_m"]
            platen[i] = dict(platen[i], lijn_m=[[plint, lijn[0][1]], *lijn[1:]])
        stroken = [s for s in g["strook_m"] if s[1] != a]
        return dict(g, strook_m=stroken, dekplaat=platen, stuk_m=vakken, plint_seinhuis_m=plint)

    def noordbed(self):
        """Sluit de onderrand van beide plaatkransen aan. De lichtopening blijft vrij."""
        g = self.g
        a = g["plint_seinhuis_m"]
        _, b, voet, _ = g["stuk_m"][7]
        for y, kant in zip(g["y_m"], (1, -1)):
            self.kader("x", y, kant).vlak([(a, voet), (b, voet), (b, self.dek), (a, self.dek)])
        self.plaatbed(a, b, rechts=True)
        self.plaatbed(*g["stuk_m"][-1][:2], links=True)

    def bouw(self):
        B, g = self.B, self.g
        B.vorm("midden_tunnel")
        self.vloer()
        self.wanden()
        self.plafond()
        self.tunnelstuk()
        self.bagage()
        for t in g["trap"]:
            self.trap(t)
        for w in g["trapwand"]:
            self.trapwand(w)
        self.muren()
        if g.get("noordkop", True):
            self.noordbed()
        for s in g["dekplaat"]:
            self.dekplaat(s)
        for l in g["leuning"]:
            self.trapleuning(l)
        zet(B, TUNNEL, "midden_tunnel")
        h = hek.Hek(B, self.lig.z(g["dek_m"]), self.d["hek"])
        for i, l in enumerate(g["hek"]):
            h.lijn(f"midden_{i + 1}", l, self.d["leuning"])

    # --- de gang --------------------------------------------------------------------------------------------------------

    def vloer(self):
        """De twee hellingen met hun vlakke stukken, en de personentunnel die er halverwege op uitkomt."""
        B, g, z = self.B, self.g, self.lig.z
        steen = "perron" if self.web else "perron_helling"
        (y0, y1), (x0, x1), (a, b) = g["y_m"], g["x_m"], g["begin_m"]
        xs = [a, *(x for x, _ in g["helling_m"]), b]
        for p, q in zip(xs, xs[1:]):
            hp, hq = z(self.helling(p)), z(self.helling(q))
            B.vlak(steen, [(p, y0, hp), (q, y0, hq), (q, y1, hq), (p, y1, hp)])
        for (ya, ha), (yb, hb) in zip(g["tunnel_m"], g["tunnel_m"][1:]):
            B.vlak(steen, [(x0, ya, z(ha)), (x1, ya, z(ha)), (x1, yb, z(hb)), (x0, yb, z(hb))])

    def blokken(self, a0, a1, vloer, randen=()):
        """Plint in blokken: elk blok ligt recht, een vaste maat boven het hoogste punt van de vloer. Een voeg vlak naast de rand van
        een tegelveld schuift naar die rand, anders blijft er een strookje over dat smaller is dan een tegel."""
        g, n = self.g, max(1, round((a1 - a0) / self.g["plint_stap_m"]))
        q = [a0 + (a1 - a0) * i / n for i in range(n + 1)]
        q = [a0, *(next((x for x in randen if abs(x - v) < 0.3), v) for v in q[1:-1]), a1]
        return [[p, r, round(max(vloer(p), vloer(r)) + g["plint_op_m"], 3)] for p, r in zip(q, q[1:])]

    def wanden(self):
        """De twee lange wanden: tegels boven een plint, en gladde platen waar de helling bijna boven is."""
        g = self.g
        (p0, p1), (x0, x1) = g["platen_m"], g["x_m"]
        for y, kant in zip(g["y_m"], (1, -1)):
            gaten = [(x0, x1)] if kant == 1 else []                       # hier komt de tunnel uit
            delen = [(p0[-1], x0), (x1, p1[0])] if gaten else [(p0[-1], p1[0])]
            velden = []
            for a, b, boven, _ in g["stuk_m"]:
                for q0, q1 in delen:
                    if min(b, q1) - max(a, q0) > 0.01:
                        velden.append([max(a, q0), min(b, q1), boven])
            self.wand({"langs": "x", "op_m": y, "kant": kant, "vloer": "helling", "velden_m": velden, "plint_m": [b for q in delen for b in self.blokken(*q, self.helling, [v[0] for v in velden])]})
            K = self.kader("x", y, kant)
            for platen in (p0, p1):
                self.platen(K, platen)
        y = g["y_m"][0]                                                  # boven de tunnel
        self.kader("x", y, 1).vlak([(x0, g["tunnel"]["onder_m"], 0), (x1, g["tunnel"]["onder_m"], 0), (x1, self.dek, 0), (x0, self.dek, 0)], "hardsteen")

    def platen(self, K, grenzen):
        v = self.d["plint"]["voeg_m"] / 2 if self.fijn else 0
        for i, (a0, a1) in enumerate(zip(grenzen, grenzen[1:])):
            b0, b1 = a0 + (v if i else 0), a1 - (v if i < len(grenzen) - 2 else 0)
            K.plaat([(b0, self.helling(b0) - 0.1), (b1, self.helling(b1) - 0.1), (b1, self.dek), (b0, self.dek)], 0, 0.03, achter=False)
            if v and i:
                self.voeg(K, a0, self.helling(a0) - 0.1, self.dek, 0.03)

    def plaatbed(self, a, b, links=False, rechts=False):
        """Dicht de terugliggende onderrand aan de gangzijde. De lichte plaat is van onder al haaks."""
        if self.web:
            return
        s, h = self.d["dekplaat"]["onder_m"], self.dek
        y0, y1 = self.g["y_m"]
        for y, kant in ((y0, 1), (y1, -1)):
            K = self.kader("x", y, kant)
            x0, x1 = a - s * links, b + s * rechts
            K.vlak([(x0, h, 0), (x1, h, 0), (x1, h, -s), (x0, h, -s)], "perronvoeg")
        for x, kant, dicht in ((a, 1, links), (b, -1, rechts)):
            if dicht:
                K = self.kader("y", x, kant)
                K.vlak([(y0, h, 0), (y1, h, 0), (y1, h, -s), (y0, h, -s)], "perronvoeg")

    def zuidplint(self):
        """Buitenvlak van de bestaande hardstenen plint onder de kopwand van I/II."""
        d = self.lig.p["middenperron"]["gebouwtjes"]
        huis = next(h for h in d["gebouw"] if h["naam"] == "wacht12")
        return huis["x_m"][0] + d["uit_kop_m"] - d["plint_m"][1]

    def dekplaat(self, s):
        # Alleen de twee langsplaten bij de zuidkop. De maatketen en hekankers van 3199 blijven intact.
        if self.g.get("zuidkop", True) and s in self.g["dekplaat"][:2]:
            lijn = s["lijn_m"]
            s = dict(s, lijn_m=[*lijn[:-1], [self.zuidplint(), lijn[-1][1]]])
        super().dekplaat(s)

    def zuidkop(self):
        """Het kopstuk zelf staat al in muren(). Hier alleen de opleggingen langs de open gedeelten."""
        stukken = self.g["stuk_m"]
        self.plaatbed(*stukken[0][:2])
        self.plaatbed(*stukken[2][:2], links=True, rechts=True)

    def plafond(self):
        """Balken met troggen boven de dichte stukken, en de rechte koppen van het dek naast de openingen."""
        if self.g.get("zuidkop", True):
            self.zuidkop()
        g, stukken = self.g, self.g["stuk_m"]
        y0, y1 = g["y_m"]
        K = Kader(self.B, (0, 0, self.lig.peil), (1, 0, 0), (0, 0, 1), (0, 1, 0), "hardsteen")
        lijst = self.d["plafond"]["lijst_m"]["hoog_m"]
        for i, (a, b, boven, onder) in enumerate(stukken):
            if not onder:
                continue
            n = round((b - a) / g["balk_m"])
            veld = (b - a) / n
            self.troggen(K, a, b, {"onder_m": onder, "eerste_m": a + veld / 2, "veld_m": veld, "aantal": n}, y0, y1)
            for y, kant in zip(g["y_m"], (1, -1)):
                rand = [(a, b)] if kant < 0 or not a < g["x_m"][0] < b else [(a, g["x_m"][0])]
                for q0, q1 in rand:
                    self.lijst(self.kader("x", y, kant), {"onder_m": onder, "lijst_van_m": [q0, q1], "schuin_van_m": [q0, q1], "voegen_m": [q0 + 1.85 * k for k in range(1, int((q1 - q0) / 1.85))]})
            for x, kant, naast in ((a, -1, stukken[i - 1]), (b, 1, stukken[i + 1])):
                top = naast[3] or self.dek                               # tot onder de dekplaat, of tot het hogere plafond ernaast
                if g.get("noordkop", True) and x == g["stuk_m"][7][0]:
                    top = g["stuk_m"][7][2]                             # tegen de onderkant van P
                om = [(y0, onder), (y1, onder), (y1, top), (y0, top)]
                if top - onder > 0.5 and not naast[3]:                   # de tussenmuur, gezien vanuit de lichtopening
                    self.tegels(self.kader("y", x, kant), om, False)
                elif top > onder:
                    self.kader("y", x, kant).vlak([(*p, 0) for p in om], "baksteen" if naast[3] else "hardsteen")

    # --- de tunnels onder het perron ------------------------------------------------------------------------------------

    def tunnelstuk(self):
        """De personentunnel van de rand van het perron tot de gang, met de doorgang naar de trappen en het tweede stel ramen."""
        g, t = self.g, self.g["tunnel"]
        (x0, x1), (d0, d1, top), (y0, y1) = g["x_m"], t["deur_m"], t["y_m"]
        begin, spoor = g["tunnel_m"][0][0], self.d["plafond"]["spoor"]
        spiegel = _Spiegel(self.B, (spoor["y_m"][0] + spoor["y_m"][1]) / 2)
        T = Tunnel(spiegel, self.lig, self.d)
        T.perronmuur()
        s0, s1, sh = spoor["steen_m"]
        P = Kader(spiegel, (0, 0, self.lig.peil), (0, 1, 0), (0, 0, 1), (1, 0, 0), "hardsteen")
        for a, b in ((x0, x1), (g["bagage"]["x_m"][0], spoor["bagage_tot_x_m"])):      # de steen onder de perronmuur
            P.plaat([(s0, spoor["onder_m"]), (s1, spoor["onder_m"]), (s1, sh), (s0, sh)], a, b, voor=False, achter=False)
        diep = 2 * spiegel.as_m - self.d["licht"]["achter_y_m"]          # achterkant van de lichtschacht
        boven = t["onder_m"] - self.d["plafond"]["lijst_m"]["hoog_m"]
        self.wand({"langs": "y", "op_m": x0, "kant": 1, "vloer": "tunnel", "boven_rand": True,
                   "plint_m": self.blokken(begin, d0, self.tunnel) + self.blokken(d1, g["y_m"][0], self.tunnel),
                   "velden_m": [[begin, diep, spoor["onder_m"]], [diep, d0, boven], [d1, g["y_m"][0], boven]],
                   "omtrek_m": [[[d0, top], [d1, top], [d1, boven], [d0, boven]]]})
        self.wand({"langs": "y", "op_m": x1, "kant": -1, "vloer": "tunnel", "boven_rand": True, "plint_m": self.blokken(begin, g["y_m"][0], self.tunnel),
                   "velden_m": [[begin, diep, spoor["onder_m"]], [diep, g["y_m"][0], boven]]})
        D = Kader(self.B, (0, 0, self.lig.peil), (0, 1, 0), (0, 0, 1), (1, 0, 0), "hardsteen")
        n = int((y1 - t["eerste_m"]) / t["veld_m"]) + 1
        self.troggen(D, y0, y1, {**t, "aantal": n}, x0, x1)
        for x, kant in ((x0, 1), (x1, -1)):
            self.lijst(self.kader("y", x, kant), {"onder_m": t["onder_m"], "lijst_van_m": [diep, y1], "schuin_van_m": [diep, y1], "voegen_m": [52.1, 54.0]})
        # de muur boven de doorgang
        m, hoog = t["muur_m"], next(w["boven_m"] for w in g["trapwand"] if w["op_m"] == d0)
        D.plaat([(d0, top), (d1, top), (d1, hoog), (d0, hoog)], x0 - m, x0 - 0.0004, "hardsteen", rand=lambda p, q: p[1] == q[1] == top, voor=False)

    def bagage(self):
        """De bagagetunnel tot de lift, met ruwe wanden (zoals C4)."""
        b, d, B = self.g["bagage"], self.d, self.B
        (x0, x1), (y0, y1), m0 = b["x_m"], b["y_m"], b["lift_y_m"][0]
        spoor, p = d["plafond"]["spoor"], d["plafond"]
        voet, onder, smal, begin = d["vloer"]["bagage_h_m"], p["bagage"]["onder_m"], spoor["bagage_tot_x_m"], self.g["tunnel_m"][0][0]
        boven, h, z = onder + p["flens_m"], self.lig.z(voet), self.lig.z
        steen = "perron" if self.web else "perron_helling"
        B.vlak(steen, [(x0, begin, h), (smal, begin, h), (smal, y0, h), (x0, y0, h)])
        B.vlak(steen, [(x0, y0, h), (x1, y0, h), (x1, y1, h), (x0, y1, h)])
        for langs, op, kant, q0, q1, top in (("y", x0, 1, begin, y0, spoor["onder_m"]), ("y", smal, -1, begin, y0, spoor["onder_m"]), ("y", x0, 1, y0, y1, boven),
                                             ("y", x1, -1, y0, y1, boven), ("x", y1, -1, x0, x1, boven), ("x", y0, 1, smal, x1, spoor["steen_m"][2])):
            self.kader(langs, op, kant).vlak([(q0, voet, 0), (q1, voet, 0), (q1, top, 0), (q0, top, 0)], "baksteen")
        D = Kader(B, (0, 0, self.lig.peil), (0, 1, 0), (0, 0, 1), (1, 0, 0), "hardsteen")
        n = int((m0 - b["eerste_m"]) / b["veld_m"]) + 1
        self.troggen(D, self.g["tunnel"]["y_m"][0], m0, {**b, "onder_m": onder, "aantal": n}, x0, x1)
        from . import eilanddek
        eilanddek.bouw(self, b, z(boven))

    # --- trappen --------------------------------------------------------------------------------------------------------

    def trap(self, t):
        om, as_ = (1 if t["langs"][0] == "+" else -1), t["langs"][1]
        a, c = ((om, 0, 0), (0, 1, 0)) if as_ == "x" else ((0, om, 0), (1, 0, 0))
        K = Kader(self.B, (0, 0, self.lig.peil), a, (0, 0, 1), c, "hardsteen")
        self.treden(K, [(om * q, h) for q, h in t["trede_m"]], t["onder_m"], *t["dwars_m"], begin=om * t["begin_m"])

    def trapwand(self, w):
        """Wand naast een trap: een gladde schuine plint langs de treden, daarboven tegels."""
        K = self.kader(w["langs"], w["op_m"], w["kant"])
        lijn, boven = [tuple(p) for p in w["vloer_m"]], w["boven_m"]
        stukken = [(p, q, (q[1] - p[1]) / (q[0] - p[0])) for p, q in zip(lijn, lijn[1:])]

        def langs(op_schuin, op_vlak):
            """De vloerlijn, per stuk recht omhoog geschoven; de knikken liggen op de snijpunten."""
            maat = [op_schuin if abs(m) > 1e-6 else op_vlak for _, _, m in stukken]
            uit = [(lijn[0][0], lijn[0][1] + maat[0])]
            for ((p, _, m), u), ((q, _, n), v) in zip(zip(stukken, maat), zip(stukken[1:], maat[1:])):
                a = ((q[1] + v - n * q[0]) - (p[1] + u - m * p[0])) / (m - n)
                a = min(max(a, uit[-1][0] + 0.001), lijn[-1][0] - 0.001)
                uit.append((a, p[1] + u + m * (a - p[0])))
            return [*uit, (lijn[-1][0], lijn[-1][1] + maat[-1])]
        top, voet = langs(*STROOK), langs(-0.30, -0.12)
        # knip de bovenlijn af op de bovenkant van het tegelwerk
        punten = [top[0]]
        for p, q in zip(top, top[1:]):
            if (p[1] - boven) * (q[1] - boven) < 0:
                punten.append((p[0] + (q[0] - p[0]) * (boven - p[1]) / (q[1] - p[1]), boven))
            punten.append(q)
        punten = [(a, min(h, boven)) for a, h in punten]
        K.plaat(voet + punten[::-1], 0, w.get("plint_uit_m", self.g["plint_uit_m"]), achter=False)
        vak = []
        for p in [*punten, None]:                                        # aaneengesloten stukken waar nog tegels boven passen
            if p and p[1] < boven - 1e-6:
                vak.append(p)
                continue
            if vak:
                eind = [p] if p else []
                begin = [punten[punten.index(vak[0]) - 1]] if vak[0] != punten[0] else []
                om = [*begin, *vak, *eind]
                om += [(a, boven) for a in (om[-1][0], om[0][0]) if (a, boven) not in om]
                if max(h for _, h in om) - min(h for _, h in om) > 0.02:
                    self.tegels(K, om, boven < self.dek)
                vak = []

    def muren(self):
        """Wat er tussen de trappen dicht is: het plafond van de doorgang, de balk onder de dekplaat en de vlakke stukken."""
        g = self.g
        t = g["tunnel"]
        T = {(w["langs"], w["op_m"]): w for w in g["trapwand"]}
        x0, x1 = g["latei_m"][0], g["x_m"][0] - t["muur_m"]
        y0, y1, top = t["deur_m"][0], t["deur_m"][1], T["x", t["deur_m"][0]]["boven_m"]
        K = Kader(self.B, (0, 0, self.lig.peil), (1, 0, 0), (0, 0, 1), (0, 1, 0), "hardsteen")
        n = round((x1 - x0) / g["balk_m"])
        veld = (x1 - x0) / n
        self.troggen(K, x0, x1, {"onder_m": top, "eerste_m": x0 + veld / 2, "veld_m": veld, "aantal": n}, y0, y1)
        a0, a1, c0, c1 = g["latei_m"]
        K.doos(a0, a1, top, self.dek, c0 + 0.0004, c1, dicht=True)        # onder de dekplaat waar de trap onderdoor gaat
        for a0, a1, c0, c1 in g["strook_m"]:                              # het tegelwerk staat iets voor de muur van de gebouwtjes
            if g.get("zuidkop", True) and a0 == g["stuk_m"][0][1]:
                a1 = self.zuidplint()
            K.doos(a0, a1, self.dek, g["dek_m"], c0, c1, dicht=True)
        for a0, a1, c0, c1, h in g["bordes_m"]:
            # 3199, tussen H en C. De vloer reikt tot het stootbord, ook onder de overstekende neus.
            for vlucht in g["trap"]:
                if (vlucht["langs"] == "-y" and vlucht["dwars_m"] == [a0, a1]
                        and abs(vlucht["onder_m"] - h) < 1e-6):
                    neus = vlucht["trede_m"][-1][0]
                    c1 = neus + (0.0 if self.web else self.d["tree"]["terug_m"])
                    break
            K.vlak([(a0, h, c1), (a1, h, c1), (a1, h, c0), (a0, h, c0)])

    # --- leuningen ------------------------------------------------------------------------------------------------------

    def trapleuning(self, l):
        """Houten leuning langs een lijn die om de hoeken van de muren meeloopt, met steunen in de wand en stijltjes aan de dekplaat."""
        B, d, z = self.B, self.d["leuning"], self.lig.z
        pts = [Vector((x, y, z(h))) for x, y, h in l["punten_m"]]
        hek.rail3d(B, pts, d, self.web, kop0=True)
        if self.web:
            return
        r, onder = d["steun_dik_m"], d["strip_m"][2]

        def hoogte(x, y):
            """Onderkant van de leuning op het dichtstbijzijnde punt."""
            m, beste = Vector((x, y, 0)), (9.0, 0.0)
            for p, q in zip(pts, pts[1:]):
                a, b = Vector((p.x, p.y, 0)), Vector((q.x, q.y, 0))
                if (b - a).length < 1e-6:
                    continue
                t = min(1.0, max(0.0, (m - a).dot(b - a) / (b - a).length_squared))
                beste = min(beste, ((a + (b - a) * t - m).length, p.z + (q.z - p.z) * t))
            return beste[1] - onder
        for x, y, wx, wy in l["steun_m"]:                                 # uit de wand, dan omhoog naar de strip, met een rozet
            h, uit = hoogte(x, y), (Vector((x - wx, y - wy, 0))).normalized()
            B.staaf("gietijzer", (wx, wy, h - 0.09), (x, y, h - 0.07), r, 6)
            B.staaf("gietijzer", (x, y, h - 0.075), (x, y, h + 0.004), r, 6)
            W = Kader(B, (wx, wy, h - 0.09), tuple(Vector((0, 0, 1)).cross(uit)), (0, 0, 1), tuple(uit))
            W.stang((0, 0, 0.0), (0, 0, 0.010), d["rozet_m"], 10, True, "gietijzer")
        plaat = z(self.g["dek_m"] - self.d["dekplaat"]["dik_m"] / 2)
        for x, y, wx, wy in l["stijl_m"]:
            B.staaf("gietijzer", (x, y, plaat - 0.03), (x, y, hoogte(x, y) + 0.01), d["stijltje_m"], 6)
            B.staaf("gietijzer", (wx, wy, plaat), (x, y, plaat), d["stijltje_m"], 6)
        if "eindstijl_m" in l:                                            # hij staat op de bovenste trede, iets lager dan de dekplaat
            x, y = l["eindstijl_m"]
            voet = z(self.g["trap"][0]["trede_m"][0][1])
            m = Matrix.Translation((x, y, voet)) @ Matrix.Rotation(math.pi / 2, 4, "Z") @ Matrix.Diagonal((1, 1, (pts[0].z - voet) / self.d["hek"]["hoogte_m"], 1))
            zet(B, f"{hek.DEEL}.hek_trapstijl_midden", "hek_trapstijl", m)
