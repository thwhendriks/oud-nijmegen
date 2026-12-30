"""De gebouwtjes op het middenperron (C5.3): twee wachtverblijven, het privaatgebouw, seinhuis P en het hokje Plaatskaarten.

Plattegronden van HUA 959-3217 en 3199, de gevel van het wachtverblijf 3e klasse van een foto uit 1989 (RAN 2112764332), de puien van
seinhuis P van een foto uit 1913 (RAN 2167896695), het hokje Plaatskaarten in hoofdvorm van de kaarten van 1919 en 1946. Maten in [bouwdeel.middenperron.gebouwtjes] van gebouw.toml.
Zie boom/C_perron/C5_middenperron/C5.3_gebouwtjes.md.

Elke gevel is een Kader: a langs de gevel, b = hoogte boven peil, c uit het muurvlak naar buiten.
"""
import math

from .ligging import Ligging
from . import voorruimte, wachthuis
from .staal import Kader, zet

DEEL = "perronzijde.midden_gebouw_"
STEEN, LICHT, HARD, KOZIJN, RAAM, GLAS = "baksteen", "natuursteen", "hardsteen", "kozijn", "houtwerk_licht", "glas"


def bouw(B, D):
    lig = Ligging(D)
    d = lig.p["middenperron"]["gebouwtjes"]
    for g in d["gebouw"]:
        B.vorm("midden_gebouw_" + g["naam"])
        Gebouw(B, lig, d, g).bouw()
        zet(B, DEEL + g["naam"], "midden_gebouw_" + g["naam"])
    for naam, maak in (("seinhuis", _seinhuis), ("plaatskaarten", _plaatskaarten)):
        B.vorm("midden_gebouw_" + naam)
        maak(B, lig, d)
        zet(B, DEEL + naam, "midden_gebouw_" + naam)
    B.kies("perronzijde")


def _gevelkader(B, lig, p, q):
    """Kader van een gevel die van p naar q loopt, met buiten aan de rechterhand (de omtrek tegen de klok in)."""
    n = math.dist(p, q)
    a = ((q[0] - p[0]) / n, (q[1] - p[1]) / n, 0)
    return Kader(B, (*p, lig.peil), a, (0, 0, 1), (a[1], -a[0], 0), STEEN), n


def _muurvlak(K, a0, a1, h0, h1, gaten, diep, n):
    """Muur met openingen (hart, breed, onder, boven of geboorte, boogstraal) en hun dagkanten."""
    a = a0
    for hart, breed, onder, boven, r in sorted(gaten):
        l, m = hart - breed / 2, hart + breed / 2
        K.vlak([(a, h0), (l, h0), (l, h1), (a, h1)])
        if onder > h0:
            K.vlak([(l, h0), (m, h0), (m, onder), (l, onder)])
        rand = _boog(hart, boven, r, n) if r else [(m, boven), (l, boven)]       # van rechts naar links
        for (a2, b2), (a3, b3) in zip(rand[1:], rand):
            K.vlak([(a2, b2), (a3, b3), (a3, h1), (a2, h1)])
        om = [(l, onder), (m, onder), *rand]
        for (a2, b2), (a3, b3) in zip(om, om[1:] + om[:1]):
            K.vlak([(a2, b2, 0), (a3, b3, 0), (a3, b3, -diep), (a2, b2, -diep)])
        a = m
    K.vlak([(a, h0), (a1, h0), (a1, h1), (a, h1)])


def _blok(K, a0, a1, h0, h1, u, mat, v0=None, v1=None):
    """Blok tegen de muur, zonder achterkant. v0 en v1: verstek aan dat einde (hoeveel het per meter uitsteek verspringt)."""
    b0, b1 = a0 - (v0 or 0) * u, a1 + (v1 or 0) * u
    K.vlak([(b0, h0, u), (b1, h0, u), (b1, h1, u), (b0, h1, u)], mat)
    K.vlak([(a0, h1, 0), (b0, h1, u), (b1, h1, u), (a1, h1, 0)], mat)
    K.vlak([(a0, h0, 0), (a1, h0, 0), (b1, h0, u), (b0, h0, u)], mat)
    if v0 is None:
        K.vlak([(a0, h0, 0), (a0, h0, u), (a0, h1, u), (a0, h1, 0)], mat)
    if v1 is None:
        K.vlak([(a1, h0, 0), (a1, h1, 0), (a1, h1, u), (a1, h0, u)], mat)


def _boog(hart, h, r, n):
    return [(hart + r * math.cos(math.pi * i / n), h + r * math.sin(math.pi * i / n)) for i in range(n + 1)]


def _kroon(B, lig, d, omtrek, vloer, simpel=False):
    """Lijst, boeibord, dakrand en plat dak langs een gesloten omtrek (x, y), tegen de klok in, en de vloer binnen."""
    P = Kader(B, (0, 0, lig.peil), (1, 0, 0), (0, 1, 0), (0, 0, 1), KOZIJN)
    om = omtrek[::-1]                                                     # met de klok mee: links is buiten
    lijst = d["lijst_m"] if not simpel else [d["lijst_m"][1], *d["lijst_m"][-3:]]
    P.veeg(om, [(u, h) for u, h in lijst], KOZIJN, dicht=True)
    for (h0, h1, uit), mat in ((d["boeibord_m"], RAAM), (d["dakrand_m"], "zink")):
        P.veeg(om, [(0, h0), (uit, h0), (uit, h1), (0, h1)], mat, dicht=True)
    P.vlak([(x, y, d["dakrand_m"][1]) for x, y in omtrek], "zink")
    P.vlak([(x, y, 1.0) for x, y in vloer], HARD)                         # sluit de opening in het perron onder het gebouwtje af


class _Voorkant(Kader):
    """Voor het webmodel: van het houtwerk in een opening alleen de voorkant."""

    def __init__(self, K):
        self.__dict__.update(K.__dict__)

    def doos(self, a0, a1, b0, b1, c0, c1, mat=None, dicht=True):
        self.vel([(a0, b0), (a1, b0), (a1, b1), (a0, b1)], max(c0, c1), mat)


class Gebouw:
    """Bakstenen gebouwtje met lisenen op de hoeken, banden van lichte steen en rondboogvensters."""

    def __init__(self, B, lig, d, g):
        self.B, self.lig, self.d, self.g, self.r = B, lig, d, g, d["raam"]
        self.privaat = g["naam"] == "privaat"
        self.wachten = g["naam"] in ("wacht3", "wacht12") and g.get("binnen", True) and B.detail > 0
        self.web = getattr(B, "web", False)
        self.n = 8 if self.web else 24
        self.kruin = d["lijst_m"][0][1]

    def bouw(self):
        d, g = self.d, self.g
        (x0, x1), (y0, y1), br = g["x_m"], g["y_m"], d["liseen_m"]
        ul, uk = d["uit_lang_m"], d["uit_kop_m"]
        i = d["vloer_in_m"]
        _kroon(self.B, self.lig, d, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)],
               voorruimte.vloer(self.lig) if self.privaat else wachthuis.vloer(self.lig,g) if self.wachten else [(x0 + i, y0 + i), (x1 - i, y0 + i), (x1 - i, y1 - i), (x0 + i, y1 - i)], self.web)
        if self.B.detail == 0:
            P = Kader(self.B, (0, 0, self.lig.peil), (1, 0, 0), (0, 1, 0), (0, 0, 1), STEEN)
            P.plaat([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], d["voet_m"], self.kruin, achter=False)
            return
        lang = {"land": ((x0, y0 + ul), (x1, y0 + ul), g.get("land", g.get("lang")), lambda x: x - x0),
                "spoor": ((x1, y1 - ul), (x0, y1 - ul), g.get("spoor", g.get("lang")), lambda x: x1 - x)}
        kop = {"noord": ((x1 - uk, y0), (x1 - uk, y1), g["noord"], lambda y: y - y0),
               "zuid": ((x0 + uk, y1), (x0 + uk, y0), g["zuid"], lambda y: y1 - y)}
        for zijde, uit, lisenen in ((lang, ul, g["liseen_x_m"]), (kop, uk, [])):
            for p, q, openingen, om in zijde.values():
                K, n = _gevelkader(self.B, self.lig, p, q)
                self.gevel(K, br, n - br, uit, [(om(h), s) for h, s in openingen], [om(x) for x in lisenen])
        for x, y in ((x0, y0), (x1 - br, y0), (x1 - br, y1 - br), (x0, y1 - br)):
            self.hoek(x, y, br)
        if self.wachten:
            if g["naam"] == "wacht12":
                from . import leeszaal
                wachthuis.zaal(self.B, self.lig, dict(g, banken=False), br)
                leeszaal.inrichting(self.B, self.lig, g)
            else:
                wachthuis.zaal(self.B, self.lig, g, br)
        if self.privaat:
            voorruimte.voorruimten(self.B, self.lig, d, g)

    def hoek(self, x, y, br):
        """Hoeklisene: één penant op de hoek, met de banden eromheen."""
        d = self.d
        P = Kader(self.B, (0, 0, self.lig.peil), (1, 0, 0), (0, 1, 0), (0, 0, 1), STEEN)
        P.doos(x, x + br, y, y + br, d["voet_m"], self.kruin)
        banden = [(d["voet_m"], d["plint_m"][0], d["plint_m"][1], HARD), (*d["dorpelband_m"], LICHT), (*d["impost_m"], LICHT), (*d["kapje_m"], LICHT)]
        for h0, h1, uit, mat in banden:
            P.doos(x - uit, x + br + uit, y - uit, y + br + uit, h0, h1, mat)

    def gevel(self, K, a0, a1, uit, openingen, lisenen):
        d, r, soorten = self.d, self.r, self.d["soort"]
        br, gaten = d["liseen_m"], []
        for hart, s in openingen:
            b, deur = soorten[s]["breed_m"], soorten[s].get("deur")
            onder = r["deur_m"]["onder_m"] if deur else r["hardsteen_m"][1]
            gaten.append((hart, b, onder - 0.02, r["geboorte_m"], b / 2))
        diep = r["diep_m"] + r["kozijn_m"][1]
        _muurvlak(K, a0, a1, d["voet_m"], self.kruin, gaten, diep, self.n)
        if self.wachten:
            wachthuis.binnenwand(K, a0, a1, br-uit, gaten, diep, self.n)
        if self.privaat:
            voorruimte.binnenwand(K, a0, a1, self.kruin, gaten, self.n)
        randen = sorted((h - b / 2, h + b / 2, onder) for h, b, onder, *_ in gaten)
        vast = [(a - br / 2, a + br / 2) for a in lisenen]
        for l0, l1 in vast:
            _blok(K, l0, l1, d["voet_m"], self.kruin, uit, STEEN)
        # banden: over de muur tussen de openingen, en om de lisenen heen
        for h0, h1, u, mat in ((d["voet_m"], *d["plint_m"], HARD), (*d["dorpelband_m"], LICHT), (*d["impost_m"], LICHT)):
            stuk, a = [], a0 + u
            for l, m, onder in randen:
                if onder < h1 - 0.07 or h0 > onder:                       # de band stuit tegen de opening
                    stuk.append((a, l))
                    a = m
            stuk.append((a, a1 - u))
            for l0, l1 in vast:
                _blok(K, l0 - u, l1 + u, h0, h1, uit + u, mat)
                stuk = [t for s0, s1 in stuk for t in (((s0, l0 - u), (l1 + u, s1)) if s0 < l0 < s1 else ((s0, s1),))]
            for s0, s1 in stuk:
                if s1 - s0 > 0.01:
                    _blok(K, s0, s1, h0, h1, u, mat)
        h0, h1, u = d["kapje_m"]
        for l0, l1 in vast:
            _blok(K, l0 - 0.015, l1 + 0.015, h0, h1, uit + u, LICHT)
        # opstaande blokken op de impostband, hoogstens de halve penant breed
        grens = [a0] + [q for l, m, _ in randen for q in (l, m)] + [a1]
        _, boven, u = d["impost_m"]
        for i in range(1, len(grens) - 1):
            naar = grens[i - 1] if i % 2 else grens[i + 1]
            breed = min(d["blok_m"][0], abs(naar - grens[i]) / 2 - 0.01)
            a = grens[i] + math.copysign(breed, naar - grens[i])
            _blok(K, *sorted((grens[i], a)), boven, d["blok_m"][1], u, LICHT)
        for hart, s in openingen:
            self.opening(_Voorkant(K) if self.web and not (self.privaat or self.wachten) else K, hart, soorten[s])

    # --- vensters en deuren ---------------------------------------------------------------------------------------------

    def opening(self, K, hart, s):
        d, r = self.d, self.r
        b, deur, klein = s["breed_m"], s.get("deur"), s.get("klein")
        l, m, straal, gb = hart - b / 2, hart + b / 2, b / 2, r["geboorte_m"]
        bk, dik = r["kozijn_m"]
        voor, glas = -r["diep_m"], -r["diep_m"] - dik + 0.02
        raam0, raam1 = glas - 0.005, glas - 0.005 + r["raamhout_m"]
        glasvoet = r["deur_m"]["onder_m"] if deur else r["hardsteen_m"][1]
        if (self.privaat or self.wachten) and deur:
            glasvoet = r["kalf_m"][1]  # het glas in het deurblad draait apart mee
        K.vlak([(l, glasvoet, glas), (m, glasvoet, glas),
                *[(p, q, glas) for p, q in _boog(hart, gb, straal, self.n)]], GLAS)
        sb, st, sh, su = r["sluitsteen_m"]
        v = b / 1.43 if klein else 1.0                                    # boven een smalle opening een kleinere steen
        kruin = gb + math.sqrt(straal ** 2 - (sb * v / 2) ** 2)
        K.plaat([(hart - sb * v / 2, kruin), (hart + sb * v / 2, kruin), (hart + st * v / 2, kruin + (sh - 4.535) * v), (hart - st * v / 2, kruin + (sh - 4.535) * v)], 0, su, LICHT)
        # kozijn: stijlen, kalf, onderdorpel en de ring van de boog
        k0, k1 = r["kalf_m"]
        onder = r["deur_m"]["onder_m"] if deur else r["onderdorpel_m"][0]
        for a, c in ((l, l + bk), (m - bk, m)):
            K.doos(a, c, onder, gb, voor - dik, voor, KOZIJN, dicht=False)
        K.doos(l + bk, m - bk, k0, k1, voor - dik, voor, KOZIJN)
        self.ring(K, hart, gb, straal, r["kozijn_boog_m"], voor - dik, voor, KOZIJN)
        # bovenlicht
        rb, ro, rr = r["bovenlicht_m"]
        zij = l + bk
        self.ring(K, hart, gb, straal - r["kozijn_boog_m"], rb, raam0, raam1, RAAM)
        K.doos(zij, m - bk, k1, k1 + ro, raam0, raam1, RAAM)
        K.doos(hart - rr / 2, hart + rr / 2, k1 + ro, gb + straal - r["kozijn_boog_m"] - rb, raam0, raam1, RAAM, dicht=False)
        if deur:
            if self.wachten:
                wachthuis.kopdeur(K, self.g, zij, m - bk, k0)
            elif self.privaat:
                voorruimte.buitendeur(K, self.lig, self.g, zij, m - bk, k0)
            else:
                self.deur(K, zij, m - bk, hart, k0, raam0, raam1, klein)
        else:
            h0, h1 = r["onderdorpel_m"]
            K.doos(l, m, *r["hardsteen_m"][:2], -r["diep_m"], r["hardsteen_m"][2], HARD)
            K.doos(zij, m - bk, h0, h1, voor - dik, voor + 0.02, RAAM)
            helften = [(zij, m - bk, 0, 0)] if klein else [(zij, hart, 0, 1), (hart, m - bk, 1, 0)]
            for a, c, ma, mc in helften:
                self.draairaam(K, a, c, h1, k0, raam0, raam1, ma, mc)
            if not self.web and not klein:
                self.ruit(K, hart)

    def ring(self, K, hart, h, r, breed, c0, c1, mat):
        buiten, binnen = _boog(hart, h, r, self.n), _boog(hart, h, r - breed, self.n)
        for (p, q), (s, t) in zip(zip(buiten, buiten[1:]), zip(binnen, binnen[1:])):
            K.vlak([(*s, c1), (*p, c1), (*q, c1), (*t, c1)], mat)
            if self.wachten:
                K.vlak([(*t, c0), (*q, c0), (*p, c0), (*s, c0)], mat)
            if not self.web or self.wachten:
                K.vlak([(*s, c0), (*s, c1), (*t, c1), (*t, c0)], mat)

    def draairaam(self, K, a, c, h0, h1, c0, c1, ma, mc):
        """Eén raam; ma en mc zeggen of die kant tegen het midden zit."""
        zij, midden, onder, boven = self.r["draairaam_m"]
        a1, c2 = a + (midden if ma else zij), c - (midden if mc else zij)
        for p, q in ((a, a1), (c2, c)):
            K.doos(p, q, h0, h1, c0, c1, RAAM, dicht=False)
        K.doos(a1, c2, h0, h0 + onder, c0, c1, RAAM)
        K.doos(a1, c2, h1 - boven, h1, c0, c1, RAAM)
        h, br = self.r["roede_m"]
        K.doos(a1, c2, h - br / 2, h + br / 2, c0, c1 - 0.01, RAAM)

    def deur(self, K, a, c, hart, h1, c0, c1, enkel):
        """Deur met een paneel onder en glas boven, in één of twee bladen."""
        q = self.r["deur_m"]
        s, h0 = q["stijl_m"], q["onder_m"] + 0.01
        for a0, a1 in ([(a, c)] if enkel else [(a, hart - 0.002), (hart + 0.002, c)]):
            for p, t in ((a0, a0 + s), (a1 - s, a1)):
                K.doos(p, t, h0, h1, c0, c1, "deur", dicht=False)
            for p, t in ((h0, h0 + q["onderregel_m"]), (q["borst_m"] - s, q["borst_m"]), (h1 - s, h1)):
                K.doos(a0 + s, a1 - s, p, t, c0, c1, "deur")
            K.doos(a0 + s, a1 - s, h0 + q["onderregel_m"], q["borst_m"] - s, c0, c1 - 0.02, "deur", dicht=False)

    def ruit(self, K, hart):
        """Ruit van uitgemetselde koppen onder het venster, met het hart open."""
        breed, h0, h1, uit = self.d["ruit_m"]
        rij = (h1 - h0) / 5
        for j in range(-2, 3):
            half = breed / 2 * (1 - abs(j) / 2.6)
            open_ = 0.0 if abs(j) == 2 else breed / 2 * (0.42 if j == 0 else 0.12)
            m = (h0 + h1) / 2 + j * rij
            for a, c in ([(-half, half)] if not open_ else [(-half, -open_), (open_, half)]):
                _blok(K, hart + a, hart + c, m - rij / 2 + 0.004, m + rij / 2 - 0.004, uit, STEEN)


def _raam(K, d, hart, breed, h0, h1, ruiten, diep=0.11):
    """Rechthoekig houten raam met staande roeden."""
    l, m, c0, c1 = hart - breed / 2, hart + breed / 2, -diep - 0.06, -diep
    K.vlak([(l, h0, c0 + 0.01), (m, h0, c0 + 0.01), (m, h1, c0 + 0.01), (l, h1, c0 + 0.01)], GLAS)
    for a, c in ((l, l + 0.07), (m - 0.07, m)):
        K.doos(a, c, h0, h1, c0, c1, KOZIJN, dicht=False)
    for p, q in ((h0, h0 + 0.08), (h1 - 0.07, h1)):
        K.doos(l + 0.07, m - 0.07, p, q, c0, c1, KOZIJN)
    for i in range(1, ruiten):
        a = l + breed * i / ruiten
        K.doos(a - 0.025, a + 0.025, h0 + 0.08, h1 - 0.07, c0, c1 - 0.01, RAAM, dicht=False)
    h = h0 + 0.68 * (h1 - h0)
    K.doos(l + 0.07, m - 0.07, h - 0.02, h + 0.02, c0, c1 - 0.012, RAAM)


def _seinhuis(B, lig, d):
    """Seinhuis P: een achthoek, met puien in de lange gevels en in de schuine hoeken om langs het perron te kijken."""
    s = d["seinhuis"]
    (x0, x1), (y0, y1), t = s["x_m"], s["y_m"], s["schuin_m"]
    om = [(x0 + t, y0), (x1 - t, y0), (x1, y0 + t), (x1, y1 - t), (x1 - t, y1), (x0 + t, y1), (x0, y1 - t), (x0, y0 + t)]
    soort = ["lang", "schuin", "noord", "schuin", "lang", "schuin", "zuid", "schuin"]
    web = getattr(B, "web", False)
    i = d["vloer_in_m"]
    a, b, c, e, v = x0 + i, x1 - i, y0 + i, y1 - i, t - 0.586 * i
    _kroon(B, lig, d, om, [(a + v, c), (b - v, c), (b, c + v), (b, e - v), (b - v, e), (a + v, e), (a, e - v), (a, c + v)], web)
    kruin = d["lijst_m"][0][1]
    if B.detail == 0:
        Kader(B, (0, 0, lig.peil), (1, 0, 0), (0, 1, 0), (0, 0, 1), STEEN).plaat(om, d["voet_m"], kruin, achter=False)
        return
    from . import seinpost
    seinpost.bouw(B, lig, d, om, soort, _gevelkader, _blok)


def _plaatskaarten(B, lig, d):
    """Houten hokje: stijlen en regels met panelen, ramen erboven en een plat dak met een overstek."""
    q = d["plaatskaarten"]
    (x0, x1), (y0, y1), (h0, h1), s = q["x_m"], q["y_m"], q["h_m"], q["stijl_m"]
    om = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    P = Kader(B, (0, 0, lig.peil), (1, 0, 0), (0, 1, 0), (0, 0, 1), "houtwerk")
    over, dik = q["dak_m"]
    P.doos(x0 - over, x1 + over, y0 - over, y1 + 0.02, h1, h1 + dik, "houtwerk_licht")
    P.vlak([(x, y, h1 + dik + 0.004) for x, y in ((x0 - over, y0 - over), (x1 + over, y0 - over), (x1 + over, y1 + 0.02), (x0 - over, y1 + 0.02))], "zink")
    if B.detail == 0:
        P.plaat(om, h0, h1, achter=False)
        return
    borst = q["borst_m"]
    for x, y in ((x0, y0), (x1 - s, y0), (x1 - s, y1 - s), (x0, y1 - s)):
        P.doos(x, x + s, y, y + s, h0, h1)
    for i, (p, r) in enumerate(zip(om, om[1:] + om[:1])):
        K, n = _gevelkader(B, lig, p, r)
        vakken, dik = q["vakken"] if i % 2 == 0 else 2, s - 0.02
        K.vlak([(s, h0, -0.05), (n - s, h0, -0.05), (n - s, borst, -0.05), (s, borst, -0.05)], "houtwerk")
        # Twee mogelijke verkoopramen bij de bestaande legbladen. Geen aangenomen personeelsdeur.
        schuif = i == 0 and q.get("schuiframen", True)
        if schuif:
            _verkoopglas(K, q, n, s, borst, h1)
        else:
            K.vlak([(s, borst, -0.06), (n - s, borst, -0.06), (n - s, h1, -0.06), (s, h1, -0.06)], GLAS)
        for b, c, uit in ((h0, 1.20, 0.01), (borst - 0.05, borst + 0.05, 0.0), (2.95, 3.02, -0.015), (h1 - 0.12, h1, -0.005)):
            K.doos(s, n - s, b, c, -dik, uit, "houtwerk")
        for k in range(1, vakken):
            a = k * n / vakken
            for b, c in ((1.20, borst - 0.05), (borst + 0.05, 2.95), (3.02, h1 - 0.12)):
                K.doos(a - 0.04, a + 0.04, b, c, -dik, -0.01, "houtwerk", dicht=False)
        if i == 0:                                                        # loketten aan de kant van het spoor bij het station
            for k in q["loket"]:
                K.doos(k * n / vakken + 0.06, (k + 1) * n / vakken - 0.06, borst + 0.05, borst + 0.09, -0.05, 0.16, "houtwerk_licht")


def _verkoopglas(K, q, n, s, borst, boven):
    """Eilandloketten vanaf de perronzijde, een verplaatsbare aanname binnen de bestaande vijf vakken."""
    vakken, nummers = q["vakken"], q["loket"]
    hoogten = q.get("loket_schuif_m", [0.0] * len(nummers))
    if len(hoogten) != len(nummers) or any(not 0 <= h <= 0.280 for h in hoogten):
        raise ValueError("Per plaatskaartenloket is een schuifstand van 0 tot 0,28 m nodig.")
    blad, dag, links = borst + 0.09, 0.172, s
    def glas(a, b, laag, hoog, c):
        K.vlak([(a, laag, c), (b, laag, c), (b, hoog, c), (a, hoog, c)], GLAS)
    for nummer, lift in sorted(zip(nummers, hoogten)):
        x = (nummer + 0.5) * n / vakken
        glas(links, x - 0.224, borst, boven, -0.060)
        glas(x - dag, x + dag, blad + 0.315, blad + 0.586, -0.060)
        glas(x - 0.224, x + 0.224, blad + 0.609, boven, -0.060)
        links = x + 0.224
        # Aansluiting achter het blad, tot voorbij de binnenste glasgeleider.
        K.doos(x - 0.224, x + 0.224, blad - 0.040, blad, -0.112, -0.050, RAAM)
        for om in (-1, 1):
            # Goot van 26 mm rond een schuifraam van 22 mm. Het glas schuift achter het vaste deel.
            a, b = x + om * dag, x + om * 0.224
            top = blad + 0.586
            K.doos(a, b, blad, top, -0.070, -0.030, KOZIJN)
            K.doos(a, b, blad, top, -0.108, -0.096, KOZIJN)
            K.doos(x + om * 0.197, b, blad, top, -0.096, -0.070, KOZIJN)
            # Houten consoles met een korte holle aanloop, binnen de bestaande voorrand.
            Q = K.gedraaid(x + om * 0.353, blad - 0.040)
            Q.plaat([(-0.049, -0.205), (-0.009, -0.205), (0.004, -0.143), (0.030, -0.096),
                     (0.070, -0.063), (0.130, -0.040), (0.130, 0), (0.0, 0), (0.0, -0.10), (-0.049, -0.10)],
                    -0.019, 0.019, "houtwerk")
        K.doos(x - dag, x + dag, blad + 0.288, blad + 0.315, -0.070, -0.030, KOZIJN)
        K.doos(x - 0.224, x + 0.224, blad + 0.586, blad + 0.609, -0.108, -0.030, KOZIJN)
        # De onderregel en het handvat bewegen mee. In de nulstand sluit de regel op het blad aan.
        laag, hoog = blad + lift, blad + lift + 0.298
        for a, b in ((laag, laag + 0.032), (hoog - 0.026, hoog)):
            K.doos(x - 0.194, x + 0.194, a, b, -0.094, -0.072, RAAM)
        for om in (-1, 1):
            K.doos(x + om * 0.154, x + om * 0.194, laag + 0.032, hoog - 0.026, -0.094, -0.072, RAAM)
        glas(x - 0.154, x + 0.154, laag + 0.032, hoog - 0.026, -0.083)
        if not getattr(K.B, "web", False):
            for om in (-1, 1):
                u = x + om * 0.049
                K.stang((u, laag + 0.016, -0.094), (u, laag + 0.016, -0.121), 0.006, 8, False, "gietijzer")
            K.stang((x - 0.056, laag + 0.016, -0.121), (x + 0.056, laag + 0.016, -0.121), 0.006, 10, True, "gietijzer")
    glas(links, n - s, borst, boven, -0.060)
