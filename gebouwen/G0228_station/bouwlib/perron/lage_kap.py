"""Lage kap van gebogen golfplaat met de luifel boven de perronrand (C1.4).

Maten: [bouwdeel.kappen.lage_kap] in gebouw.toml, uit HUA 959-3221 (DD, EE, FF, GG) en 959-3224-1 (1:5).
De kap loopt over 350 m door, langs het zuidelijke eiland, het douanegebouw, de hal, het bestelgoederengebouw en de
keermuur. De kant van rij 2 is overal gelijk; aan de landkant wisselt het steunpunt. De stijlen en de wand op de keermuur
staan in stijlwand.py.

Assen van een vorm: x langs het perron, y = 0 in het hart van de goot, z = 0 op peil. De landkant is dezelfde vorm, een
halve slag gedraaid. In een doorsnede is g de afstand naar het midden van de boog, d die naar de andere kant.
"""
import math

from mathutils import Matrix

from . import stijlwand
from .ligging import Ligging
from .staal import Kader, knip, met_gat, rondje, strook, t_profiel, vereenvoudigd, zet

STAP = 0.1          # stap in de boog van het dak (rad): 5 mm pijl op R = 4,3 m


class LageKap:
    """Maten, assen en plaatsing."""

    def __init__(self, B, lig):
        self.B, self.lig = B, lig
        self.t = t = lig.kap["lage_kap"]
        self.y_land, self.y_rij2 = t["goot_y_m"]
        x0, x1 = t["rij2_x_m"]
        self.vak = t["veld_m"]
        self.rij2 = [x0 + self.vak * i for i in range(round((x1 - x0) / self.vak) + 1)]
        self.x0, self.x1 = x0 - t["overstek_m"], x1 + t["overstek_m"]      # einden van de gordingen
        self.G = Kader(B, (0, 0, 0), (0, -1, 0), (0, 0, 1), (1, 0, 0))     # a = g
        self.D = Kader(B, (0, 0, 0), (0, 1, 0), (0, 0, 1), (1, 0, 0))      # a = d
        self.web = getattr(B, "web", False)
        k = t["karbeel"]
        self.helling = math.atan(k["helling"])
        self.h0 = k["hartlijn_h_m"]

    def plek(self, x, land=False):
        m = Matrix.Translation((x, self.y_land if land else self.y_rij2, self.lig.peil))
        return m @ Matrix.Rotation(math.pi, 4, "Z") if land else m

    def wereld(self, land=False, luifel=False):
        """Kader op zijn plaats, voor wat over de hele lengte doorloopt."""
        r = (1 if land else -1) * (-1 if luifel else 1)
        return Kader(self.B, (0, self.y_land if land else self.y_rij2, self.lig.peil), (0, r, 0), (0, 0, 1), (1, 0, 0))

    def hart(self, u, v):
        """Punt (d, h) op u langs en v haaks op de hartlijn van het karbeel."""
        s, c = math.sin(self.helling), math.cos(self.helling)
        return (u * c - v * s, self.h0 + u * s + v * c)

    def dak(self, hoek, r):
        """Punt (g, h) op de boog, hoek vanuit de top."""
        d = self.t["dek"]
        return (d["as_uit_goot_m"] - r * math.sin(hoek), d["middelpunt_h_m"] + r * math.cos(hoek))

    @property
    def hoek_a(self):
        return math.radians(self.t["dek"]["hoek_a_graden"])


def bouw(B, D):
    m = LageKap(B, Ligging(D))
    B.kies("perronzijde")
    dek(B, m)
    if B.detail < 1:
        return
    goten(B, m)
    velden(B, m)
    steunpunten(B, m)
    stijlwand.bouw(B, m)
    B.kies("perronzijde")
    randen(B, m)


# ---------------------------------------------------------------- dak en goten

def dek(B, m):
    """De boog en de luifels van golfplaat, in stroken over de hele lengte."""
    d, lu = m.t["dek"], m.t["luifel"]
    ri, ru = d["straal_m"]
    eind = m.hoek_a + d["voorbij_a_m"] / 4.25
    n = math.ceil(2 * eind / STAP)
    hoeken = [-eind + 2 * eind * i / n for i in range(n + 1)]
    x0, x1 = m.x0 - 0.060, m.x1 + 0.060
    m.wereld(True).plaat([m.dak(h, ru) for h in hoeken] + [m.dak(h, ri) for h in hoeken[::-1]], x0, x1, "kapdak")
    (u0, u1), (v0, v1) = lu["dek_u_m"], lu["dek_v_m"]
    om = [m.hart(u0, v0), m.hart(u1, v0), m.hart(u1, v1), m.hart(u0, v1)]
    m.wereld(luifel=True).plaat(om, x0, x1, "kapdak")
    m.wereld(True, True).plaat(om, x0, m.t["landluifel_eind_x_m"], "kapdak")


def goten(B, m):
    g = m.t["goot"]
    half = [tuple(p) for p in g["lijn_m"]]
    lijn = half + [(-a, b) for a, b in half[::-1]]
    (kg, kh, kr) = g["kraal_m"]
    for land in (True, False):
        k = m.wereld(land)
        k.plaat(strook(lijn, g["dik_m"]), m.x0, m.x1, "zink")
        for s in (-1, 1):
            k.plaat(rondje((s * kg, kh), kr, 6), m.x0, m.x1, "zink")
        for x in (m.x0, m.x1):                                  # kopschot
            k.plaat(lijn, x - 0.002, x + 0.002, "zink", rand=False)


# ---------------------------------------------------------------- gordingen

def velden(B, m):
    vak, x0, eind = m.vak, m.rij2[0], m.t["landluifel_eind_x_m"]
    B.vorm("lage_kap_boogging")
    _boogging(B, m, vak)
    B.vorm("lage_kap_luifel")
    _luifel(B, m, vak)
    for i, x in enumerate(m.rij2[:-1]):
        zet(B, f"perronzijde.lage_gording_{i + 1:02d}", "lage_kap_boogging", m.plek(x))
        zet(B, f"perronzijde.lage_gording_land_{i + 1:02d}", "lage_kap_boogging", m.plek(x + vak, True))
        zet(B, f"perronzijde.luifel_{i + 1:02d}", "lage_kap_luifel", m.plek(x))
    eiland = m.t["eiland_x_m"]
    for i, x in enumerate(eiland[:-1]):
        zet(B, f"perronzijde.luifel_land_{i + 1:02d}", "lage_kap_luifel", m.plek(x + vak, True))
    # het laatste veld van de landluifel is korter en zit in de muur van het douanegebouw
    B.vorm("lage_kap_luifel_kort")
    _luifel(B, m, eind - eiland[-1], muur=True)
    zet(B, "perronzijde.luifel_land_kort", "lage_kap_luifel_kort", m.plek(eind, True))
    # stukjes gording voorbij de eerste en de laatste kolom
    B.vorm("lage_kap_overstek")
    o = m.t["overstek_m"]
    _flenzen_boog(B, m, 0, o)
    _flenzen_luifel(B, m, 0, o)
    B.vorm("lage_kap_overstek_boog")
    _flenzen_boog(B, m, 0, o)
    zet(B, "perronzijde.overstek_1", "lage_kap_overstek", m.plek(m.x0))
    zet(B, "perronzijde.overstek_2", "lage_kap_overstek", m.plek(x0, True))
    zet(B, "perronzijde.overstek_3", "lage_kap_overstek", m.plek(m.rij2[-1]))
    zet(B, "perronzijde.overstek_4", "lage_kap_overstek_boog", m.plek(m.x1, True))


def _boogging_kader(B, m):
    return Kader(B, (0, -m.t["boogging"]["g_m"], 0), (1, 0, 0), (0, 0, 1), (0, -1, 0))


def _luifel_kader(B, m, u):
    """a = x, b = haaks op de hartlijn; b = 0 op de onderkant van de gording."""
    d, h = m.hart(u, m.t["luifel"]["gording_onder_v_m"])
    s, c = math.sin(m.helling), math.cos(m.helling)
    return Kader(B, (0, d, h), (1, 0, 0), (0, -s, c), (0, -c, -s))


def _flens(k, x0, x1, b0, b1, maat, kop=False):
    """Boven- en onderflens van een gording."""
    if getattr(k.B, "web", False):
        for b in (b1 - maat[1], b0):
            k.band([(x0, b), (x1, b)], [(0, maat[0] / 2), (0, -maat[0] / 2)])
        return
    pr = t_profiel(*maat)
    k.veeg([(x0, b1), (x1, b1)], [(-n, c) for n, c in pr], kop0=kop, kop1=kop)
    k.veeg([(x0, b0), (x1, b0)], pr, kop0=kop, kop1=kop)


def _flenzen_boog(B, m, x0, x1):
    b = m.t["boogging"]
    _flens(_boogging_kader(B, m), x0, x1, *b["h_m"], b["flens_m"], x1 - x0 < 1)
    # langsregel onder de golfplaat, met twee strippen ertussen: één getrapte doorsnede
    half, (r0, r1) = b["regel_breed_m"] / 2, b["regel_r_m"]
    p = lambda s, r: m.dak(m.hoek_a + s / r, r)
    (b1, _, top), (b2, _, mid) = b["strip_m"]
    om = [p(-b1 / 2, top), p(-b1 / 2, mid), p(-b2 / 2, mid), p(-b2 / 2, r1), p(-half, r1), p(-half, r0)]
    om += [p(half, r0), p(half, r1), p(b2 / 2, r1), p(b2 / 2, mid), p(b1 / 2, mid), p(b1 / 2, top)]
    if m.web:
        om = [p(-half, top), p(-half, r0), p(half, r0), p(half, top)]
    boven = {om[0], om[-1]}
    kop = x1 - x0 < 1
    m.G.plaat(om, x0, x1, rand=lambda q, r: {q, r} != boven, voor=kop, achter=kop)


def _vakwerk(k, m, knopen, h0, h1, nagel, staaf, lijf, eind=None):
    """Diagonalen om en om aan weerskanten van het lijf; bovenknopen zijn gegeven, onderknopen liggen er midden tussen.
    Van een strip van 8 mm dik staan alleen de voor- en achterkant in het model: er zijn er ruim zesduizend."""
    b, dik = staaf
    z0, z1 = h0 + nagel, h1 - nagel
    for p, q in zip(knopen, knopen[1:]):
        mid = (p + q) / 2
        for (r, s), kant in ((((p, z1), (mid, z0)), 1), (((mid, z0), (q, z1)), -1)):
            u = b / 2 * math.hypot(s[0] - r[0], s[1] - r[1]) / (z1 - z0)      # halve breedte, horizontaal gemeten
            om = [(r[0] - u, r[1]), (s[0] - u, s[1]), (s[0] + u, s[1]), (r[0] + u, r[1])]
            if eind:                                                              # voorbij de klinknagel door tot de flens
                (x0, x1), tot, f = sorted((r[0], s[0])), nagel - 0.006, (s[0] - r[0]) / (s[1] - r[1])
                laag, hoog = z0 - tot, z1 + tot
                op = lambda z: r[0] + (z - r[1]) * f
                om = knip([(op(hoog) - u, hoog), (op(laag) - u, laag), (op(laag) + u, laag), (op(hoog) + u, hoog)], [(-1, 0, eind - x0), (1, 0, eind + x1)])
            k.plaat(om, *sorted((kant * lijf / 2, kant * (lijf / 2 + dik))), rand=False)


def _knopen(m, lang, muur=False):
    e, st = m.t["luifel"]["knoop_m"]
    if muur:                                    # vanaf de kolom geteld, het overschot zit bij de muur
        n = int((lang - e - 0.05) / st)
        return [lang - e - st * i for i in range(n + 1)][::-1]
    n = round((lang - 2 * e) / st)
    return [e + (lang - 2 * e) * i / n for i in range(n + 1)]


def _boogging(B, m, lang):
    b = m.t["boogging"]
    k = _boogging_kader(B, m)
    _flenzen_boog(B, m, 0, lang)
    if m.web:
        k.doos(0, lang, b["h_m"][0] + 0.01, b["h_m"][1] - 0.01, -0.004, 0.004, dicht=False)     # dichte wand in plaats van vakwerk
        return
    _vakwerk(k, m, _knopen(m, lang), *b["h_m"], b["nagel_m"], b["staaf_m"], b["flens_m"][3])
    # tussen de steunpunten een vereenvoudigde stoel: de vorm is alleen bij een steunpunt getekend
    st = [tuple(q) for q in b["stoel_m"]]
    kort = [st[0], st[1], st[4], st[5], st[7], st[8], st[-1]]
    half = b["stoel_breed_m"] / 2
    for x in b["stoel_op_m"][1:]:
        m.G.plaat(kort, x - half, x + half, rand=lambda p, q: {p, q} not in ({st[0], st[-1]}, {st[4], st[5]}))


def _flenzen_luifel(B, m, x0, x1):
    """x0 en x1 in het hart van een karbeel; kop_m is de ruimte tussen dat hart en de kop van de gording."""
    lu = m.t["luifel"]
    kop = 0.0 if m.web else lu.get("kop_m", 0.0)
    kort = x1 - x0 < 1
    for u, maat in zip(lu["gording_u_m"], lu["flens_m"]):
        _flens(_luifel_kader(B, m, u), x0 + kop, x1 - (0 if kort else kop), 0, lu["gording_hoog_m"], maat, kort or kop > 0)


def _luifel(B, m, lang, muur=False):
    """Achter- en voorgording van de luifel. muur: bij x = 0 zit het eind met hoekstalen in de muur."""
    lu = m.t["luifel"]
    H = lu["gording_hoog_m"]
    _flenzen_luifel(B, m, 0, lang)
    nagels = lu["nagel_m"] if isinstance(lu["nagel_m"], list) else [lu["nagel_m"]] * 2
    for u, maat, nagel in zip(lu["gording_u_m"], lu["flens_m"], nagels):
        k = _luifel_kader(B, m, u)
        if m.web:
            k.doos(0, lang, 0.007, H - 0.007, -0.004, 0.004, dicht=False)
        else:
            _vakwerk(k, m, _knopen(m, lang, muur), 0, H, nagel, lu["staaf_m"], maat[3], lu.get("staaf_eind_m"))
        if muur:
            kort, been, dik = lu["muurhoek_m"]
            k.doos(0, 0.270, 0.007, H - 0.007, -0.012, 0.012, dicht=False)
            k.doos(0.085, 0.085 + dik, 0, H, -kort, kort)                    # tegen de gevel, 85 mm voor het eind
            k.doos(0.085, 0.085 + been, 0.007, H - 0.007, -0.022, 0.022, dicht=False)


# ---------------------------------------------------------------- steunpunten

def steunpunten(B, m):
    t = m.t
    B.vorm("lage_kap_karbeel")
    _karbeel(B, m)
    B.vorm("lage_kap_trekstang")
    _trekstang(B, m, t["trekstang"])
    tussen = t["tussenstang"]
    B.vorm("lage_kap_tussenstang")
    _trekstang(B, m, tussen)
    for i, x in enumerate(m.rij2[:-1]):
        for j, op in enumerate(tussen["op_m"]):
            zet(B, f"perronzijde.tussenstang_{i + 1:02d}{'ab'[j]}", "lage_kap_tussenstang", m.plek(x + op))
    for i, x in enumerate(m.rij2):
        zet(B, f"perronzijde.karbeel_{i + 1:02d}", "lage_kap_karbeel", m.plek(x))
        zet(B, f"perronzijde.lage_trekstang_{i + 1:02d}", "lage_kap_trekstang", m.plek(x))
    for i, x in enumerate(t["eiland_x_m"]):
        zet(B, f"perronzijde.karbeel_land_{i + 1:02d}", "lage_kap_karbeel", m.plek(x, True))
    B.vorm("lage_kap_wandconsole")
    _wandconsole(B, m)
    B.vorm("lage_kap_console_steen")
    w = t["wandconsole"]
    m.G.plaat([tuple(p) for p in w["steen_m"]], -w["steen_breed_m"] / 2, w["steen_breed_m"] / 2, "natuursteen",
              rand=lambda p, q: not p[0] == q[0] == w["muur_g_m"])
    for i, x in enumerate(t["muur_x_m"]):
        zet(B, f"perronzijde.wandconsole_{i + 1:02d}", "lage_kap_wandconsole", m.plek(x, True))
        if x in w["steen_x_m"]:
            zet(B, f"perronzijde.console_steen_{i + 1:02d}", "lage_kap_console_steen", m.plek(x, True))
    B.vorm("lage_kap_kastligger")
    _kastligger(B, m)
    for i, x in enumerate(m.lig.spanten):
        zet(B, f"perronzijde.kastligger_{i + 1:02d}", "lage_kap_kastligger", m.plek(x, True))


def draagstel(B, m, beugels=1):
    """Wat op elk steunpunt gelijk is: de console met de goot en de voet van de boogging. beugels: 1 = kant van de boog, 2 = beide."""
    g, b, G = m.t["goot"], m.t["boogging"], m.G
    voet, kop, h, br = g["console_m"]
    onder = m.t["trekstang"]["h_m"][1]
    G.plaat([(-voet, onder), (voet, onder), (voet, h), (kop, 4.80), (-kop, 4.80), (-voet, h)], -br / 2, br / 2)
    (v0, v1, vd), (h0, h1) = b["voetplaat_m"], b["h_m"]
    G.doos(v0, v1, h0 - vd, h0, -0.100, 0.100)
    s, r = b["schot_m"]
    gg = b["g_m"]
    acht = [(gg + a, c) for a, c in ((-s, h0 + r), (r - s, h0), (s - r, h0), (s, h0 + r), (s, h1 - r), (s - r, h1), (r - s, h1), (-s, h1 - r))]
    G.plaat(acht, -0.005, 0.005, rand=not m.web)
    ab, ad = b["aansluitplaat_m"]
    _boogging_kader(B, m).doos(-ab, ab, h0 + 0.009, h1 - 0.009, -ad, ad, dicht=False)
    t0, t1, td = b["topplaat_m"]
    G.doos(t0, t1, h1, h1 + td, -0.100, 0.100)
    st, half = [tuple(q) for q in b["stoel_m"]], b["stoel_breed_m"] / 2
    G.plaat(st, -half, half, rand=lambda p, q: {p, q} not in ({st[0], st[-1]}, {st[4], st[5]}))
    if m.web:
        return
    lijn, br = [tuple(q) for q in g["beugel_m"]], g["beugel_breed_m"] / 2
    for s in (1, -1)[:beugels]:
        G.plaat(strook([(s * a, c) for a, c in lijn], 0.006), -br, br, voor=False, achter=False)


def _karbeel(B, m):
    """Karbeel van geklonken staal op een kolom, met de boogschoor. Aan de landkant eindigt het met trapjes onder de trekstang."""
    k, D = m.t["karbeel"], m.D
    v, dik = k["hoog_m"] / 2, k["plaat_dik_m"] / 2
    u1, u2 = k["eind_u_m"]
    b, fd, lijf, w = k["flens_m"]
    land = [tuple(p) for p in k["land_m"]]
    top = land[0][1] + 0.0045
    d0, d1 = k["onderflens_d_m"]
    # holle kop: kwartronding van de bovenste naar de onderste hoekstalen
    hol = [m.hart(u1 - 0.030 - 0.090 * (1 - math.cos(a)), v - 0.065 - 0.090 * math.sin(a)) for a in (math.pi * i / 6 for i in range(4))]
    om = land[::-1] + [(land[0][0], top), (0, top), m.hart(u1, v), m.hart(u1, v - 0.035)] + hol + [m.hart(u2, -v)]
    om += [m.hart((d1 + 0.02), -v), (d1, land[-1][1])]
    if m.web:                                   # de plaat en de twee flenzen als losse vlakken
        D.vel(vereenvoudigd(om, 0.012))
        D.band([m.hart(u1, v), (0, top), (land[0][0], top)], [(0, -b / 2), (0, b / 2)])
        D.band([m.hart(d1 + 0.02, -v), m.hart(u2, -v)], [(0, b / 2), (0, -b / 2)])
        draagstel(B, m)
        _boogschoor(B, m)
        return
    D.plaat(om, -dik, dik, rand=lambda p, q: p in hol or q in hol or (p in land and q in land))
    pr = t_profiel(b, fd, lijf, w)
    D.veeg([(land[0][0], top), (0, top), m.hart(u1, v)], [(-n, c) for n, c in pr], kop0=True, kop1=True)
    D.veeg([m.hart(d1 + 0.02, -v), m.hart(u2, -v)], pr, kop1=True)
    # lasplaat over de naad
    p, q = k["lasplaat_u_m"]
    D.strip(m.hart(p, 0), m.hart(q, 0), 2 * v - 0.014, -0.018, 0.018, koppen=True)
    # hoekstalen op het kapiteel
    ob, od, oh = k["onderflens_m"]
    z = land[-1][1]
    D.doos(d0, d1, z, z + od, -ob / 2, ob / 2)
    D.doos(d0, d1, z + od, z + oh, -0.014, 0.014)
    draagstel(B, m)
    gordingvoeten(B, m)
    _boogschoor(B, m)


def gordingvoeten(B, m):
    """Voeten van de luifelgordingen op het karbeel: achthoekige plaat en aansluitplaat op het lijf."""
    lu, v = m.t["luifel"], m.t["karbeel"]["hoog_m"] / 2
    voet = lu["voetplaat_m"] if isinstance(lu["voetplaat_m"][0], list) else [[*lu["voetplaat_m"], lu["voetplaat_m"][2]]] * 2
    s, c = math.sin(m.helling), math.cos(m.helling)
    (ab, ad), kop = lu["aansluitplaat_m"], 0.0 if m.web else lu.get("kop_m", 0.0)
    for u, (hb, hd, rb, rd) in zip(lu["gording_u_m"], voet):
        o = m.hart(u, v)
        g = Kader(B, (0, *o), (0, c, s), (1, 0, 0), (0, -s, c))
        g.plaat([(-hd, rb - hb), (rd - hd, -hb), (hd - rd, -hb), (hd, rb - hb), (hd, hb - rb), (hd - rd, hb), (rd - hd, hb), (-hd, hb - rb)], 0, lu["gording_onder_v_m"] - v)
        k = _luifel_kader(B, m, u)
        for x0, x1 in ((-ab, -kop), (kop, ab)) if kop else ((-ab, ab),):
            k.doos(x0, x1, 0.007, lu["gording_hoog_m"] - 0.007, -ad / 2, ad / 2, dicht=kop > 0)


def _boogschoor(B, m):
    s, v, D = m.t["boogschoor"], m.t["karbeel"]["hoog_m"] / 2, m.D
    R, (md, mh) = s["straal_m"], s["middelpunt_m"]
    eind, knik = math.radians(s["hoek_graden"]), math.radians(s["hoekstaal_tot_graden"])
    n = 4 if m.web else 9
    p = lambda a, r: (md - r * math.cos(a), mh + r * math.sin(a))
    v0, v1, h0, h1, vd = s["voet_m"]
    onder = p(0, R)[0]                          # buitenkant van de flens onderaan; tot op de console loopt hij recht door
    boog = [(onder, h0)] + [p(knik * i / n, R) for i in range(n + 1)]
    if not m.web:
        D.veeg(boog, t_profiel(*s["flens_m"]), kop0=True, kop1=True)
        D.plaat([p(a, r) for a, r in ((knik, R), (eind, R), (eind, R + s["strip_dik_m"]), (knik, R + s["strip_dik_m"]))], -s["flens_m"][0] / 2, s["flens_m"][0] / 2)
    # plaat: boven stopt hij tegen het karbeel, onder tegen de kolom
    Rp, langs = s["plaat_r_m"], [tuple(q) for q in s["plaat_kolom_m"]]
    grens = lambda q: m.h0 + q[0] * math.tan(m.helling) - (v + 0.006) / math.cos(m.helling)
    begin = math.acos((md - langs[0][0]) / Rp)
    top = next(a for a in (begin + 0.002 * i for i in range(2000)) if p(a, Rp)[1] >= grens(p(a, Rp)))
    buiten = [p(begin + (top - begin) * i / n, Rp) for i in range(n + 1)]
    flens = [p(knik * i / n, R + 0.004) for i in range(n + 1)] + [p(eind, R + 0.004)]
    laatste = flens[-1]
    om = [(onder - 0.004, langs[-1][1])] + flens + [(laatste[0], grens(laatste))] + buiten[::-1] + langs
    if m.web:
        D.vel(om)
        D.band(boog + [p(eind, R)], [(0, s["flens_m"][0] / 2), (0, -s["flens_m"][0] / 2)])
        q, r, br, einde, _ = s["schoor_m"]
        D.strip(q, (r[0], grens(r)), br, -0.010, 0.010)
        return
    D.plaat(om, -0.004, 0.004, rand=lambda q, r: q in buiten and r in buiten)
    # voet op de consoleknop
    k = s["voet_hoek_m"]
    D.plaat([(v0, h0), (v1, h0), (v1, h1 - k), (v1 - k, h1), (v0, h1)], -vd / 2, vd / 2)
    # schoen onder het karbeel
    u0, u1 = s["schoen_u_m"]
    h = -v - s["schoen_hoog_m"]
    D.plaat([m.hart(u0, -v - 0.012), m.hart(u0, h + 0.030), m.hart(u0 + 0.040, h), m.hart(u1 - 0.060, h), m.hart(u1 - 0.015, h + 0.025), m.hart(u1, -v - 0.012)], -0.010, 0.010)
    D.plaat([m.hart(u0, -v), m.hart(u0, -v - 0.012), m.hart(u1, -v - 0.012), m.hart(u1, -v)], -0.064, 0.064)
    # korte schoorstaaf, bovenaan passend gemaakt onder het karbeel
    q, r, br, einde, recht = s["schoor_m"]
    lang = math.dist(q, r)
    e = ((r[0] - q[0]) / lang, (r[1] - q[1]) / lang)
    rand = lambda t, v: (q[0] + e[0] * t + e[1] * v, q[1] + e[1] * t - e[0] * v)       # t langs de staaf, v > 0 naar de kolom
    a, b = rand(0, -br / 2), rand(lang, -br / 2)                                        # bovenrand
    helling, vlak = (b[1] - a[1]) / (b[0] - a[0]), math.tan(m.helling)
    x = (grens((0, 0)) - a[1] + helling * a[0]) / (helling - vlak)
    c, d = rand(0, br / 2), rand(lang + einde, br / 2)
    onder = (recht, c[1] + (d[1] - c[1]) / (d[0] - c[0]) * (recht - c[0]))
    D.plaat([onder, d, rand(lang + einde, -br / 2), (x, grens((x, 0))), (recht, grens((recht, 0)))], -0.016, 0.016)


def _trekstang(B, m, maat):
    """T van twee hoekstalen met een strip ertussen, van de ene naar de andere gording. maat: de tabel met g_m en h_m."""
    s = m.t["trekstang"]
    h0, h1 = maat["h_m"]
    g0 = maat["g_m"]
    g1 = m.y_rij2 - m.y_land - g0
    b, dik, lijf, w = s["flens_m"]
    # hij schuift in de ligger, het karbeel en de console: 0,3 mm kleiner, anders vallen de vlakken samen en worden ze zwart
    los = 0.0003
    m.G.veeg([(g0, h1 - los), (g1, h1 - los)], [(-n, c) for n, c in t_profiel(b - 2 * los, dik, lijf, w - 2 * los)])
    hoog, sd, uit = s["strip_m"]
    m.G.doos(g0, g1, h0 - uit, h0 - uit + hoog, los - sd / 2, sd / 2 - los)


def _ligger(B, m, g0, kop, h0, h1):
    """I-vormige ligger van g0 naar de boog, met trapjes aan de kop. Boven hoekstalen 70 x 70, onder op +4,51."""
    G, s = m.G, m.t["trekstang"]
    b, dik, lijf, w = s["flens_m"]
    kop = [tuple(p) for p in kop]
    # plaat van 8 mm; 0,3 mm dikker, want hij valt samen met de plaat van de hoge kap en met die van de trekstang
    G.plaat([(g0, h0)] + kop + [(g0, h1)], -0.0043, 0.0043, rand=lambda p, q: p in kop and q in kop)
    pr = t_profiel(b, dik, lijf, w)
    G.veeg([(g0, h1), (kop[-1][0], h1)], [(-n, c) for n, c in pr], kop1=True)
    G.veeg([(g0, h0), (kop[0][0], h0)], pr, kop1=True)


def _wandconsole(B, m):
    w = m.t["wandconsole"]
    _ligger(B, m, w["muur_g_m"], w["kop_m"], *w["h_m"])
    draagstel(B, m)


def _kastligger(B, m):
    k = m.t["kastligger"]
    _ligger(B, m, k["begin_g_m"], k["kop_m"], *m.t["wandconsole"]["h_m"])
    draagstel(B, m, beugels=2)


# ---------------------------------------------------------------- zinken randen langs de einden

def _tanden(m, punt, gaten):
    """Onderrand met ronde gaten en punten, van links naar rechts. punt(s, w): plek op s langs en w boven de lijn van de gaten."""
    r = m.t["rand"]
    rg, hals = r["gat_m"]
    diep = math.sqrt(rg * rg - hals * hals)
    uit = []
    for i, s in enumerate(gaten):
        if i:
            uit.append(punt(s - r["steek_m"] / 2, -r["tand_m"]))
        if m.web:
            uit.append(punt(s, 0))
            continue
        uit.append(punt(s - hals, -diep))
        uit += [punt(s + rg * math.cos(math.radians(a)), rg * math.sin(math.radians(a))) for a in (180, 126, 54, 0)]
        uit.append(punt(s + hals, -diep))
    return uit


def _ring(m, r, hoeken):
    return [(m[0] + r * math.cos(math.radians(a)), m[1] + r * math.sin(math.radians(a))) for a in hoeken]


def _boogbord(m):
    """Omtrek en bovenlijn van het bord onder de boog, in (g, h) vanaf de goot aan de landkant."""
    r = m.t["rand"]
    R, breed = r["gat_r_m"], 2 * m.t["dek"]["as_uit_goot_m"]
    spiegel = lambda ps: [(breed - g, h) for g, h in ps][::-1]
    knik = (-r["knik_dh_m"][0], r["knik_dh_m"][1])
    kd, kh, kr = r["krul_dh_m"]
    # van de knik langs de naad met de luifel, om de krul en omhoog naar het eerste gat
    staart = [knik, *[tuple(q) for q in r["naad_gh_m"]], *_ring((-kd, kh), kr, (90, 135, 180, 225, 270) if m.web else range(90, 271, 30)), *[tuple(q) for q in r["staart_gh_m"]]]
    begin = m.hoek_a * R - r["eerste_gat_m"] + r["steek_m"]
    n = round(2 * begin / r["steek_m"])
    onder = _tanden(m, lambda s, w: m.dak(-s / R, R + w), [-begin + 2 * begin * i / n for i in range(n + 1)])
    stap = math.ceil(2 * m.hoek_a / STAP)
    boven = [m.dak(m.hoek_a - 2 * m.hoek_a * i / stap, r["boven_r_m"]) for i in range(stap + 1)]
    om = staart + onder + spiegel(staart) + boven[::-1]
    if not m.web:
        for g in (-kd, breed + kd):
            om = met_gat(om, (g, kh), r["krul_gat_m"])
    return om, [knik, *boven, (breed - knik[0], knik[1])]


def _luifelbord(m):
    """Omtrek en bovenlijn van het bord onder de luifel, in (d, h)."""
    r = m.t["rand"]
    knik, eind, v = tuple(r["knik_dh_m"]), r["luifel_eind_u_m"], r["luifel_v_m"]
    gaten = [r["luifel_gat_u_m"] + r["steek_m"] * i for i in range(-10, 3)]
    punt = lambda u, w: m.hart(u, r["luifel_gat_v_m"] + w)
    ku, kv, kr = r["luifel_krul_uv_m"]
    krul = [m.hart(*q) for q in _ring((ku, kv), kr, (-90, -30, 30, 106) if m.web else (-90, -60, -30, 0, 30, 60, 85, 106))]
    om = [knik] + [(-g, h) for g, h in r["naad_gh_m"]] + _tanden(m, punt, gaten)
    om += [punt(gaten[-1] + r["steek_m"] / 2, -r["tand_m"])] + krul + [m.hart(eind + 0.012, 0.290), m.hart(eind, 0.380), m.hart(eind, v)]
    return om if m.web else met_gat(om, m.hart(ku, kv), r["krul_gat_m"]), [knik, m.hart(eind, v)]


def randen(B, m):
    """Zinken bord met tanden, een ronde kraal bovenaan en een strip over de golfplaat."""
    r = m.t["rand"]
    rk, voor = r["kraal_m"]
    hol, laag = r["kraal_onder_m"]
    # zinken rol langs de bovenrand: halfrond, een kleine holle aansluiting en een vlakke strook tegen het bord
    rol = [(-rk + rk * math.cos(a), voor + rk * math.sin(a)) for a in (math.pi * i / (3 if m.web else 7) for i in range((3 if m.web else 7) + 1))]
    rol = [(0, 0)] + rol + ([] if m.web else [(-0.055, 0.007), (-hol, 0.003), (-laag, 0.003)]) + [(-hol if m.web else -laag, 0)]
    boog_, luifel = _boogbord(m), _luifelbord(m)
    for x, naar in ((m.x0 - r["uit_gording_m"], -1), (m.x1 + r["uit_gording_m"], 1)):
        borden = [(m.wereld(True), boog_), (m.wereld(luifel=True), luifel)]
        if naar < 0:
            borden.append((m.wereld(True, True), luifel))
        for k, (om, lijn) in borden:
            k = Kader(B, k.p(0, 0, x), k.a, k.b, k.c)
            k.plaat(om, *sorted((0, naar * r["dik_m"])), "zink", rand=False)
            k.veeg(lijn, [(n, naar * (c + r["dik_m"])) for n, c in rol], "zink", kop0=True, kop1=True)
            k.veeg(lijn, [(-0.004, 0), (0, 0), (0, -naar * r["strip_m"]), (-0.004, -naar * r["strip_m"])], "zink")
