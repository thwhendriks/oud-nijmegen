"""De kap van het middenperron: spanten, gordingen, langsliggers, bedekking, goten, luifels en kolommen (C5.2).

Maten: [[bouwdeel.kappen]] "middenperron" in gebouw.toml, uit HUA 959-3348-1 (bestek 1014, 1:5 en ware grootte). Het spant,
de gordingen, het karbeel met de boogschoor en de kolommen zijn die van het hoofdperron: de vormen uit hoge_kap.py,
lage_kap.py en kolommen.py worden hier opnieuw geplaatst. Wat anders is staat in de tabellen van het middenperron.

Eén vak van 10,00 m is een vorm die 34 keer wordt geplaatst. De twee rijen kolommen zijn elkaars spiegelbeeld: de vormen
aan de kant van het hoofdperron zijn een halve slag gedraaid. Assen van zo'n vorm: x langs het perron vanaf het spant,
y naar het spoor vanaf het hart van de kolom, z vanaf peil.
"""
import copy
import math

from mathutils import Matrix

from . import hoge_kap, lage_kap, middenkap_sier
from .kolommen import Kolom
from .lage_kap import LageKap
from .lichtband import Vak, hoek
from .ligging import Ligging
from .spantvorm import Spantvorm, _bovenrand, _onderrand, boog
from .staal import Kader, knip, met_gat, rondje, strook, t_profiel, vereenvoudigd, zet


def samen(basis, eigen):
    """Tabel van het hoofdperron, met daarover wat op het middenperron anders is."""
    uit = dict(basis)
    for k, v in eigen.items():
        uit[k] = samen(uit[k], v) if isinstance(v, dict) and isinstance(uit.get(k), dict) else v
    return uit


class Kap:
    """Assen, plaatsen en maten van de kap."""

    def __init__(self, B, D):
        self.B, self.lig = B, Ligging(D)
        self.t = t = self.lig.kappen["middenperron"]
        self.hoofd = hoofd = self.lig.kap
        self.peil = self.lig.peil
        self.web = getattr(B, "web", False)
        self.y = t["y_m"]
        self.y_as = sum(self.y) / 2
        self.x0, self.x1 = t["x_m"]
        self.vak = t["spantafstand_m"]
        self.x = [self.x0 + self.vak * i for i in range(round((self.x1 - self.x0) / self.vak) + 1)]
        # het spant: aan beide kanten dezelfde voet
        spant = {k: v for k, v in samen(hoofd["spant"], t["spant"]).items() if k != "voet"}
        spant["west"] = spant["oost"] = samen(hoofd["spant"]["west"], t["spant"]["voet"])
        self.sp = Spantvorm(spant)
        self.licht = samen(hoofd["lichtband"], t["lichtband"])
        # de luifel rekent met de assen van de lage kap: hart van de kolomrij in plaats van hart van de goot
        lu, lage = t["luifel"], hoofd["lage_kap"]
        lig = copy.copy(self.lig)
        lig.kap = {**hoofd, "lage_kap": {**lage, "goot_y_m": self.y, "rij2_x_m": t["x_m"], "veld_m": self.vak,
                                         "overstek_m": lu["gording_overstek_m"], "luifel": samen(lage["luifel"], lu),
                                         "karbeel": samen(lage["karbeel"], t["karbeel"])}}
        self.luifel = LageKap(B, lig)

    def z(self, h):
        return self.peil + h

    def kaders(self):
        """Per rij: a = s naar het midden, b = hoogte boven peil, c = x."""
        return {"hal": Kader(self.B, (0, self.y[0], self.peil), (0, 1, 0), (0, 0, 1), (1, 0, 0)),
                "spoor": Kader(self.B, (0, self.y[1], self.peil), (0, -1, 0), (0, 0, 1), (1, 0, 0))}

    def plek(self, x, hal):
        """Plaats van een vorm op rij 2, of een halve slag gedraaid op de rij aan het hoofdperron."""
        m = Matrix.Translation((x, self.y[0] if hal else self.y[1], self.peil))
        return m @ Matrix.Rotation(math.pi, 4, "Z") if hal else m

    def vakken(self, naam, vorm):
        """Zet een vorm van een heel vak in alle 34 vakken, aan beide kanten."""
        for i, x in enumerate(self.x[:-1]):
            zet(self.B, f"perronzijde.{naam}_{i + 1:02d}", vorm, self.plek(x, False))
            zet(self.B, f"perronzijde.{naam}_hal_{i + 1:02d}", vorm, self.plek(x + self.vak, True))

    def steunpunten(self, naam, vorm):
        for i, x in enumerate(self.x):
            zet(self.B, f"perronzijde.{naam}_{i + 1:02d}", vorm, self.plek(x, False))
            zet(self.B, f"perronzijde.{naam}_hal_{i + 1:02d}", vorm, self.plek(x, True))


def bouw(B, D):
    kap = Kap(B, D)
    B.kies("perronzijde")
    dak(B, kap)
    if B.detail < 1:
        return
    goten(B, kap)
    spanten(B, kap)
    langsliggers(B, kap)
    luifels(B, kap)
    kolommen(B, kap)
    middenkap_sier.bouw(B, kap)
    B.kies("perronzijde")


# ---------------------------------------------------------------- spanten en gordingen

def omtrek(kap):
    """Knieplaat met de kast op de kolom en het begin van het karbeel (scan 08), rechtsom vanaf linksonder."""
    sp, v, k = kap.sp, kap.sp.west, kap.luifel
    m = v.m
    s0, naad, half = m["rand_s_m"], m["karbeel_naad_s_m"], k.t["karbeel"]["hoog_m"] / 2
    rand = lambda s, op: k.h0 - s * math.tan(k.helling) + op * half / math.cos(k.helling)     # randen van het karbeel
    flens, z0 = m["onderflens_m"][0], m["been_onder_m"][1]
    h, r = m["karbeel_hol_m"]
    hol = boog((s0 - r, h), r, math.pi / 2, math.pi + k.helling, 4)
    return ([(flens, z0), (flens, rand(flens, -1)), (naad, rand(naad, -1)), (naad, rand(naad, 1))] + hol[::-1]
            + [(s0, m["boven_z_m"]), (m["inham_s_m"], m["boven_z_m"]), v.begin] + _bovenrand(sp, v) + _onderrand(sp, v))


def spanten(B, kap):
    sp = kap.sp
    B.vorm("midden_spant")
    for naam, k in kap.kaders().items():
        v = sp.west
        hoge_kap._flenzen(k, sp, v)
        hoge_kap._vakwerk(B, k, sp)
        hoge_kap._knie(k, sp, v, omtrek(kap))
        hoge_kap._trekstang(B, k, sp)
        for a, lang in zip((sp.a5, sp.a3), sp.m["hangstang_lang_m"]):
            hoge_kap._hangstang(B, k, sp, a, lang)
        hoge_kap._voet_west(k, sp, v)
        if naam == "hal":
            hoge_kap._spanslot(k, sp)
    for i, x in enumerate(kap.x):
        zet(B, f"perronzijde.midden_spant_{i + 1:02d}", "midden_spant", Matrix.Translation((x, 0, 0)))
    # gordingen en koppelstrippen: die van het hoofdperron
    g, z_as = kap.hoofd["gording"], kap.z(sp.c[1])
    for knoop, a in (("3", sp.a3), ("5", sp.a5), ("7", -sp.a5), ("9", -sp.a3)):
        plek = Matrix.Translation((0, kap.y_as + sp.R * math.sin(a), z_as + sp.R * math.cos(a))) @ Matrix.Rotation(-a, 4, "X")
        for i, x in enumerate(kap.x[:-1]):
            zet(B, f"perronzijde.midden_gording_{knoop}_{i + 1:02d}", f"hoge_kap_gording_{knoop}_vak", Matrix.Translation((x, 0, 0)) @ plek)
    B.vorm("midden_koppel")
    hoge_kap._koppelstrippen(kap.kaders(), sp, kap.hoofd["koppel"], g)
    kwart, midden = g["stijl_m"]
    for i, x in enumerate(kap.x[:-1]):
        for j, u in enumerate((kwart, midden, kap.vak - kwart)):
            zet(B, f"perronzijde.midden_koppel_{i + 1:02d}{'abc'[j]}", "midden_koppel", Matrix.Translation((x + u, 0, 0)))


# ---------------------------------------------------------------- langsliggers

class MiddenVak(Vak):
    """Langsligger van één vak: a = u langs het perron, b = hoogte boven peil, c = uit het hart van de rij (spoorkant +)."""

    def __init__(self, k, m, lang, sp, dak_r):
        self.k, self.m, self.lang, self.sp, self.dak_r = k, m, lang, sp, dak_r
        self.licht = getattr(k.B, "web", False)
        self.d = k.gedraaid(0)
        self.midden = m["midden_m"]
        om = lambda u: 2 * self.midden - u
        half = [tuple(o) for o in m["opening_m"]]
        self.openingen = half + [(om(b), om(a)) for a, b in half[-2::-1]]
        self.boven = m["knoop_boven_m"] + [om(u) for u in m["knoop_boven_m"][::-1]]
        self.onder = m["knoop_onder_m"] + [om(u) for u in m["knoop_onder_m"][-2::-1]]
        self.z0, self.z1 = m["z_m"]

    def koker(self):
        """In plaats van een koker staan hier zes stoelen, met de regel onder het dak en de consoles onder de goot."""
        m, d, z1 = self.m, self.d, self.z1
        dik = m["stoel_dik_m"] / 2
        om = [(-s, z1 + h) for s, h in m["stoel_m"]]
        been, hd = m["stoel_hoekstaal_m"]
        c0, c1 = m["console_c_m"]
        breed, cd, lip, staand = m["console_m"]
        (p, q) = om[3], om[2]                                     # de schuine kant: hoekstaal onder de regel
        lang = math.dist(p, q)
        n = ((q[1] - p[1]) / lang * -hd, -(q[0] - p[0]) / lang * -hd)
        for u in m["stoel_u_m"] + [2 * self.midden - v for v in m["stoel_u_m"][::-1]]:
            kant = 1 if u < self.midden else -1
            if self.licht:
                d.vel(om, u)
                continue
            d.plaat(om, u - dik, u + dik)
            d.doos(c0, c1, z1, z1 + cd, u - breed / 2, u + breed / 2)
            d.doos(c1 - cd, c1, z1 + cd - lip, z1, u - breed / 2, u + breed / 2)
            w = dik + cd
            d.plaat([(om[0][0], z1 + cd), (c1 - 0.005, z1 + cd), (c1 - 0.040, z1 + staand), (om[0][0], z1 + staand)], u - w, u + w)
            d.doos(om[1][0], om[0][0], z1 + cd, z1 + been, u - w, u + w)
            strip = [p, q, (q[0] + n[0], q[1] + n[1]), (p[0] + n[0], p[1] + n[1])]
            for zij in (kant,) if min(u, 2 * self.midden - u) < 0.2 else (-1, 1):      # naast het spant maar aan één kant
                d.plaat(strip, *sorted((u + zij * dik, u + zij * (dik + been))))
        # de regel: hoekstaal met zijn hoek tegen de golfplaat, één been langs het dak en één haaks naar binnen
        sp, (been, hd) = self.sp, m["regel_m"]
        a = math.asin((sp.half - m["regel_s_m"]) / self.dak_r)
        s, h = sp.op(a, self.dak_r - 0.001)
        langs, naar = (math.cos(a), math.sin(a)), (math.sin(a), -math.cos(a))
        w = (-s, h)
        if self.licht:
            d.band([w, (w[0] - langs[0] * been, w[1] + langs[1] * been)], [(0, 0.10), (0, self.lang - 0.10)])
            return
        self.lengte(hoek(w, (w[0] - langs[0] * been, w[1] + langs[1] * been), (w[0] - naar[0] * been, w[1] + naar[1] * been), hd), 0.10, self.lang - 0.10)

    def vakwerk(self):
        """W van hoekstalen aan de kant van de kap: het platte been aan de binnenkant van de randen, het staande been
        steekt ertussen naar buiten en heeft schuine koppen."""
        k, m = self.k, self.m
        c, (been, dik), kop = m["rand_uit_hart_m"], m["staaf_m"], m["staaf_kop_m"]
        rand = m["rand_hal_m"][0]
        zb, zo = self.z1 - m["nagel_m"], self.z0 + m["nagel_m"]
        knopen = sorted([(u, zb) for u in self.boven] + [(u, zo) for u in self.onder])
        for i, (p, q) in enumerate(zip(knopen, knopen[1:])):
            lang = math.dist(p, q)
            e = ((q[0] - p[0]) / lang, (q[1] - p[1]) / lang)
            uit = lambda t, v: (p[0] + e[0] * t - e[1] * v, p[1] + e[1] * t + e[0] * v)
            om = [uit(-0.025, -been / 2), uit(lang + 0.025, -been / 2), uit(lang + 0.025, been / 2), uit(-0.025, been / 2)]
            if i:                                               # in een knoop sluiten twee staven in verstek op elkaar
                om = _links_van(om, p[0], -1)
            if i < len(knopen) - 2:
                om = _links_van(om, q[0], 1)
            if self.licht:
                k.vel(om, -c, keer=True)
                continue
            k.plaat(om, -c, -c + dik, rand=lambda a, b: abs(a[0] - b[0]) > 1e-6)
            over = (rand - m["nagel_m"]) / abs(e[1]) + 0.010      # tot de rand van de hoekstalen
            half = been / 2
            for v, keer in ((half, False), (half - dik, True)):
                om = [(*uit(over, v), -c), (*uit(lang - over, v), -c), (*uit(lang - over - kop, v), -c + dik - been), (*uit(over + kop, v), -c + dik - been)]
                k.vlak(om[::-1] if keer else om)
            om = [(*uit(t, v), -c + dik - been) for t, v in ((over + kop, half), (lang - over - kop, half), (lang - over - kop, half - dik), (over + kop, half - dik))]
            k.vlak(om)

    def dorpel(self):
        """Waterdorpel: gebogen plaat van 2 mm onder de rand, boven de benedengoot."""
        m = self.m
        lijn = [tuple(q) for q in m["dorpel_m"]]
        if self.licht:
            self.d.band([lijn[0], lijn[1], lijn[-1]], [(0, 0), (0, self.lang)])
            return
        self.lengte(strook(lijn, m["dorpel_dik_m"]), 0, self.lang)


def _links_van(om, u, kant):
    """Snijdt van een omtrek weg wat voorbij u ligt (kant 1: rechts ervan, kant -1: links ervan)."""
    uit = []
    for a, b in zip(om, om[1:] + om[:1]):
        da, db = kant * (a[0] - u), kant * (b[0] - u)
        if da <= 0:
            uit.append(a)
        if da * db < 0:
            f = da / (da - db)
            uit.append((u, a[1] + (b[1] - a[1]) * f))
    return uit


def langsliggers(B, kap):
    B.vorm("midden_licht")
    k = Kader(B, (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0))
    v = MiddenVak(k, kap.licht, kap.vak, kap.sp, kap.t["dek"]["onder_r_m"])
    v.bouw()
    if not kap.web:
        _beugels(v.d, kap)
    kap.vakken("midden_licht", "midden_licht")


# ---------------------------------------------------------------- bedekking en goten

def _daklijn(kap, r, n=30):
    """Boog op straal r over de hele breedte, in (y, h); de rand is haaks op het dak afgesneden boven de goot."""
    sp, dek = kap.sp, kap.t["dek"]
    a = sp.west.a_begin
    n = min(n, 14) if kap.web else n
    c, s = math.cos(a), math.sin(a)
    # langs de raaklijn verder tot de onderkant op rand_s_m boven de goot ligt
    t = (sp.op(a, dek["onder_r_m"])[0] - dek["rand_s_m"]) / c
    half = [sp.op(a * i / n, r) for i in range(n + 1)]
    p = half[-1]
    half.append((p[0] - t * c, p[1] - t * s))
    punten = [(kap.y[1] - x, z) for x, z in half[::-1]] + [(kap.y[0] + x, z) for x, z in half[1:]]
    return punten


def dak(B, kap):
    dek, lu, k = kap.t["dek"], kap.t["luifel"], Kader(B, (0, 0, kap.peil), (0, 1, 0), (0, 0, 1), (1, 0, 0))
    ru, eind = dek["onder_r_m"], dek["eind_m"]
    omtrek = _daklijn(kap, ru + dek["golf_diep_m"]) + _daklijn(kap, ru)[::-1]
    if B.detail < 1 or kap.web:
        k.plaat(omtrek, kap.x0 + eind, kap.x1 - eind, "kapdak")
    else:
        B.vorm("midden_dek")
        Kader(B, (0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0)).plaat(omtrek, eind, kap.vak - eind, "kapdak")
        for i, x in enumerate(kap.x[:-1]):
            zet(B, f"perronzijde.midden_dek_{i + 1:02d}", "midden_dek", Matrix.Translation((x, 0, kap.peil)))
        B.kies("perronzijde")
    # luifels
    m = kap.luifel
    (u0, u1), (v0, v1) = lu["dek_u_m"], lu["dek_v_m"]
    om = [m.hart(u0, v0), m.hart(u1, v0), m.hart(u1, v1), m.hart(u0, v1)]
    for land in (False, True):
        m.wereld(land, True).plaat(om, kap.x0 - lu["overstek_m"], kap.x1 + lu["overstek_m"], "kapdak")
    if B.detail < 1:
        return
    # over elk spant een kap van dekplaten
    breed, tussen, hoog, dik = dek["spantkap_m"]
    top, voet = _daklijn(kap, ru + hoog), _daklijn(kap, ru + 0.004)
    B.vorm("midden_spantkap")
    v = Kader(B, (0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0))
    if kap.web:
        # dezelfde verdeling als het dak: dan ligt de strip er overal 30 mm boven en steekt het dak er niet doorheen
        v.band(_daklijn(kap, ru + dek["golf_diep_m"] + 0.030, 14), [(0, breed / 2), (0, -breed / 2)], "zink")
    else:
        binnen = _daklijn(kap, ru + hoog - dik)
        v.plaat(top + binnen[::-1], -breed / 2, breed / 2, "zink")
        for c in (-1, 1):
            v.plaat(binnen + voet[::-1], *sorted((c * tussen / 2, c * (tussen / 2 - dik))), "zink", rand=False)
    for i, x in enumerate(kap.x[1:-1]):
        zet(B, f"perronzijde.midden_spantkap_{i + 2:02d}", "midden_spantkap", Matrix.Translation((x, 0, kap.peil)))


def goten(B, kap):
    g = kap.t["goot"]
    B.kies("perronzijde")
    m = kap.luifel
    kralen = {"boven": [g["boven_kraal_m"]], "onder": g["onder_kraal_m"]}
    for wat, over in (("boven", g["boven_overstek_m"]), ("onder", g["onder_overstek_m"])):
        lijn = [tuple(p) for p in g[wat + "_m"]]
        if kap.web:
            lijn = [lijn[0], lijn[2], lijn[-3], lijn[-1]] if wat == "boven" else [lijn[0], lijn[2], lijn[-3], lijn[-1]]
        x0, x1 = kap.x0 - over, kap.x1 + over
        for land in (False, True):
            k = m.wereld(land, True)                         # a = d, naar het spoor
            k.plaat(strook(lijn, g["dik_m"]), x0, x1, "zink")
            for c, h, r in kralen[wat]:
                k.plaat(rondje((c, h), r, 5 if kap.web else 10), x0, x1, "zink")
            for x in (x0, x1):                               # eindafsluiting
                k.plaat(lijn, x - 0.001, x + 0.001, "zink", rand=False)


def _beugels(d, kap):
    """Gootbeugels C op de consoles en D onder de benedengoot. d: a = uit het hart van de rij, b = hoogte, c = langs."""
    g, li = kap.t["goot"], kap.licht
    mid = li["midden_m"]
    spiegel = lambda us: us + [2 * mid - u for u in us[::-1]]
    breed, dik = g["beugel_d_strip_m"]
    lijn = [tuple(p) for p in g["beugel_d_m"]]
    for u in spiegel(g["beugel_d_u_m"]):
        d.plaat(strook(lijn, dik), u - breed / 2, u + breed / 2, "zink")
    for u in spiegel(li["stoel_u_m"]):
        _beugel_c(d, g, u)


def _beugel_c(d, g, u):
    """Lelievormige beugel van gebogen strip: van voren de omtrek van scan 10, van opzij de gebogen lijn."""
    zij = [tuple(p) for p in g["beugel_c_m"]]
    dik = g["beugel_c_dik_m"]
    voor = [tuple(p) for p in g["beugel_c_voor_m"]]
    knik, laag = g["beugel_c_knik_m"]                     # daarboven de drie bladen, daaronder de drie lobben

    def c_op(h):
        for (c0, h0), (c1, h1) in zip(zij, zij[1:]):
            if h1 <= h <= h0:
                return c0 + (c1 - c0) * (h0 - h) / (h0 - h1)
        return zij[0][0] if h > zij[0][1] else zij[7][0]

    def plat(pts, h0, h1):
        """Plat stuk tussen twee hoogten: de strip loopt daar vrijwel recht."""
        c0, c1 = c_op(h0), c_op(h1)
        f = lambda h: c0 + (c1 - c0) * (h - h0) / (h1 - h0)
        for uit, keer in ((dik / 2, False), (-dik / 2, True)):
            om = [(f(h) + uit, h, u + a) for a, h in pts]
            d.vlak(om if keer else om[::-1], "zink")
    def moer(a):
        """Zeskante moer met het eind van de bout, haaks op de strip en met een punt omhoog."""
        _, h, vlak, dik_m, r, uit = g["beugel_c_bout_m"]
        c = c_op(h) + dik / 2
        for (r, n, c0, c1) in ((vlak / math.sqrt(3), 6, c, c + dik_m), (r, 8, c + dik_m, c + uit)):
            om = [(h + r * math.cos(2 * math.pi * i / n), a + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
            d.vlak([(c1, *q) for q in om], "zink")
            for p, q in zip(om, om[1:] + om[:1]):
                d.vlak([(c0, *p), (c0, *q), (c1, *q), (c1, *p)], "zink")

    boven = [p for p in voor if p[1] >= knik]
    plat(boven + [(-a, h) for a, h in boven[::-1] if a > 1e-6], knik, voor[0][1])
    # het midden: banden tussen de knikken van de omtrek en die van de strip
    rest = [p for p in voor if p[1] <= knik]
    breedte = lambda h: next(a0 + (a1 - a0) * (h0 - h) / (h0 - h1) if h0 > h1 else a0 for (a0, h0), (a1, h1) in zip(rest, rest[1:]) if h1 <= h <= h0)
    hs = sorted({h for _, h in rest if h >= laag} | {h for _, h in zij if laag < h < knik} | {laag}, reverse=True)
    for h0, h1 in zip(hs, hs[1:]):
        b0, b1 = breedte(h0 - 1e-7), breedte(h1 + 1e-7)
        plat([(b0, h0), (b1, h1), (-b1, h1), (-b0, h0)], h0, h1)
    # drie lobben, met een inkeping ertussen
    zijlob, mid = [tuple(p) for p in g["beugel_c_lob_m"]], [tuple(p) for p in g["beugel_c_midden_m"]]
    zijlob = [(breedte(laag), laag)] + zijlob + [(zijlob[-1][0], laag)]
    mid = [(mid[0][0], laag)] + mid
    eind = mid[-1][1]
    plat(zijlob, laag, eind)
    plat([(-a, h) for a, h in zijlob[::-1]], laag, eind)
    plat(met_gat(mid + [(-a, h) for a, h in mid[::-1] if a > 1e-6], (0, g["beugel_c_gat_m"][0]), g["beugel_c_gat_m"][1], 12), laag, eind)
    a0, a1, r = g["beugel_c_krul_m"]
    ch, hh = g["beugel_c_krul_hart_m"]
    for s in (-1, 1):
        d.plaat(rondje((ch, hh), r, 10), *sorted((u + s * a0, u + s * a1)), "zink")
        moer(u + s * g["beugel_c_bout_m"][0])


# ---------------------------------------------------------------- luifels en kolommen

def luifels(B, kap):
    m, t = kap.luifel, kap.t
    B.vorm("midden_karbeel")
    _karbeel(B, m)
    kap.steunpunten("midden_karbeel", "midden_karbeel")
    B.vorm("midden_luifel")
    lage_kap._luifel(B, m, kap.vak)
    kap.vakken("midden_luifel", "midden_luifel")
    B.vorm("midden_luifel_eind")
    lage_kap._flenzen_luifel(B, m, 0, m.t["overstek_m"])
    for i, (x, hal) in enumerate(((m.x0, False), (kap.x0, True), (kap.x1, False), (m.x1, True))):
        zet(B, f"perronzijde.midden_luifel_eind_{i + 1}", "midden_luifel_eind", m.plek(x, hal))
    if kap.web:
        return
    B.vorm("midden_uitzetting")
    _uitzetting(B, kap)
    for i, x in enumerate(t["uitzetting"]["x_m"]):
        zet(B, f"perronzijde.midden_uitzetting_{i + 1}", "midden_uitzetting", kap.plek(x, False))
        zet(B, f"perronzijde.midden_uitzetting_hal_{i + 1}", "midden_uitzetting", kap.plek(x, True))
    B.vorm("midden_windverband")
    _windverband(B, kap)
    for i in t["windverband"]["vakken"]:
        zet(B, f"perronzijde.midden_windverband_{i:02d}", "midden_windverband", kap.plek(kap.x[i - 1], False))
        zet(B, f"perronzijde.midden_windverband_hal_{i:02d}", "midden_windverband", kap.plek(kap.x[i], True))


def _karbeel(B, m):
    """Karbeel met de boogschoor. De plaat begint op de naad met de kastplaat; de hoekstalen lopen door tot de kruisstijl."""
    k, D = m.t["karbeel"], m.D
    v, dik = k["hoog_m"] / 2, k["plaat_dik_m"] / 2
    u1, u2 = k["eind_u_m"]
    b, fd, lijf, w = k["flens_m"]
    cos, tan = math.cos(m.helling), math.tan(m.helling)
    op = lambda d, kant: (d, m.h0 + d * tan + kant * v / cos)                     # rand van het karbeel op afstand d
    begin, (l0, l1) = k["begin_d_m"], k["lasplaat_d_m"]
    naad, flens = l1 - 0.278, 0.275
    hol = [m.hart(u1 - 0.030 - 0.090 * (1 - math.cos(a)), v - 0.065 - 0.090 * math.sin(a)) for a in (math.pi * i / 6 for i in range(4))]
    om = [op(naad, -1), op(naad, 1), m.hart(u1, v), m.hart(u1, v - 0.035)] + hol + [m.hart(u2, -v)]
    if not m.web:
        D.plaat(om, -dik, dik, rand=lambda p, q: p in hol or q in hol)
    if m.web:
        D.vel(vereenvoudigd(om, 0.012))
        D.band([m.hart(u1, v), op(begin, 1)], [(0, -b / 2), (0, b / 2)])
        D.band([op(flens, -1), m.hart(u2, -v)], [(0, b / 2), (0, -b / 2)])
        lage_kap._boogschoor(B, m)
        return
    pr = t_profiel(b, fd, lijf, w)
    D.veeg([op(begin, 1), m.hart(u1, v)], [(-n, c) for n, c in pr], kop1=True)
    D.veeg([op(flens, -1), m.hart(u2, -v)], pr, kop1=True)
    d0 = dik + 0.004
    e = 0.007 / cos
    laag = [(flens, op(flens, -1)[1] + e), (l0, m.h0 + flens * tan - v / cos + e)]
    D.plaat([(l0, op(l0, 1)[1] - e), laag[1], laag[0], (l1, op(l1, -1)[1] + e), (l1, op(l1, 1)[1] - e)], -d0, d0)
    lage_kap.gordingvoeten(B, m)
    lage_kap._boogschoor(B, m)


def _windverband(B, kap):
    """Zes diagonalen onder de gordingen, van voor- naar achtergording en terug. In elke knoop komen ze in verstek samen, en
    ze zijn gelijk met de buitenranden van de gordingen afgesneden. Het staande been zit steeds aan dezelfde kant."""
    m, w = kap.luifel, kap.t["windverband"]
    lang, kort, dik = w["hoekstaal_m"]
    lu, uit = m.t["luifel"], w["been_uit_m"]
    s, c = math.sin(m.helling), math.cos(m.helling)
    d, z = m.hart(0, lu["gording_onder_v_m"] - 0.0002)
    k = Kader(B, (0, d, z), (1, 0, 0), (0, c, s), (0, -s, c))                      # a = langs, b = u, c = haaks op de luifel
    ua, uv = lu["gording_u_m"]
    rand = [(0, -1, lu["flens_m"][0][0] / 2 - ua), (0, 1, uv + lu["flens_m"][1][0] / 2)]
    (vx, vu), (ax, au) = w["nagel_m"]
    vak = kap.vak
    voor = [*w["voor_u_m"], *(vak - x for x in w["voor_u_m"][::-1])]
    achter = [*w["achter_u_m"], vak - w["achter_u_m"][0]]
    for x0, x1, omlaag in [(a, b, True) for a, b in zip(voor, achter)] + [(b, a, False) for a, b in zip(voor[1:], achter)]:
        p, q = ((x0 + vx, uv + vu), (x1 - ax, ua + au)) if omlaag else ((x0 + ax, ua + au), (x1 - vx, uv + vu))
        n = math.dist(p, q)
        r = ((q[0] - p[0]) / n, (q[1] - p[1]) / n)
        e = (-r[1], r[0]) if r[1] < 0 else (r[1], -r[0])                       # haaks erop, naar +x
        op = lambda t, h: (p[0] + r[0] * t + e[0] * h, p[1] + r[1] * t + e[1] * h)
        grens = [(-1, 0, -x0), (1, 0, x1), *rand]
        for h0, h1, c0, c1 in ((uit - lang, uit, -dik, 0.0), (uit - dik, uit, -kort, -dik)):
            k.plaat(knip([op(-0.2, h0), op(n + 0.2, h0), op(n + 0.2, h1), op(-0.2, h1)], grens), c0, c1)


def _uitzetting(B, kap):
    """Beweegbare bevestiging van beide gordingen: twee platen met een hoekstaal op de voetplaat en twee gebogen platen."""
    m, t = kap.luifel, kap.t["uitzetting"]
    (half, hoog, dik), (been, hd), breed, bd = t["plaat_m"], t["hoek_m"], t["bocht_breed_m"], t["bocht_dik_m"]
    lijf = m.t["luifel"]["aansluitplaat_m"][1] / 2
    for u, w, h in zip(m.t["luifel"]["gording_u_m"], t["half_m"], t["bocht_h_m"]):
        k = lage_kap._luifel_kader(B, m, u)
        for kant in (-1, 1):
            op = lambda c0, c1: sorted((kant * c0, kant * c1))
            k.doos(-half, half, 0, hoog, *op(w, w + dik))
            k.doos(-half, half, 0, hd, *op(w + dik, w + dik + been))
            k.doos(-half, half, hd, been, *op(w + dik, w + dik + hd))
            binnen = [(lijf, h[0]), (lijf, h[1]), (w - bd, h[2]), (w - bd, h[3]), (lijf, h[4]), (lijf, h[5])]
            z = Kader(B, k.p(0, 0), k.c * kant, k.b, k.a)
            z.plaat(strook([(c + bd / 2, b) for c, b in binnen], bd), -breed, breed)


def kolommen(B, kap):
    t, pijp = kap.hoofd["kolom"], kap.t["kolom"]["met_pijp"]
    merk = Kolom(B, t)
    n = len(kap.x)
    for hal in (True, False):
        for i, x in enumerate(kap.x):
            nr = i + 1 if hal else 2 * n - i
            m = kap.plek(x, hal)
            zet(B, f"perronzijde.midden_kolom_{nr:02d}", "kolom_B" if nr in pijp else "kolom_A", m)
            if nr in pijp:
                for j, h in enumerate((0, math.pi)):
                    zet(B, f"perronzijde.midden_pijp_{nr:02d}{'ab'[j]}", "kolom_pijp_b", m @ Matrix.Rotation(h, 4, "Z"))
                zet(B, f"perronzijde.midden_uitloop_{nr:02d}", _uitloop(B, kap), m)
            if B.detail > 1 and not kap.web:
                B.kies("perronzijde")
                merk.merk(m, str(nr))


def _uitloop(B, kap):
    """Twee afvoeren naast kolom II: recht omlaag uit de bovengoot en schuin uit de benedengoot."""
    naam = "midden_uitloop"
    if naam in B.vormen:
        return naam
    g = kap.t["goot"]
    B.vorm(naam)
    h0, h1, r = g["uitloop_boven_m"]
    p, q, ro = g["uitloop_onder_m"]
    n = 5 if kap.web else 12
    for u in (-g["uitloop_u_m"], g["uitloop_u_m"]):
        B.staaf("zink", (u, 0, h0), (u, 0, h1), r, n)
        B.staaf("zink", (u, *p), (u, *q), ro, n)
    return naam
