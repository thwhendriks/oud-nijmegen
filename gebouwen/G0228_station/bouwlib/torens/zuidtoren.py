"""Zuidtoren in de hoek van het zuidelijke hoekgebouw en de linkervleugel (A7.2), met de spits uit spits.py.

Van onder naar boven: een vierkant blok met de ingang van de woning, een achtkant, een gemetselde overgang en een ronde
klokverdieping. Naar 959-3203, 3204 en 3208 (plattegronden), 959-3205 en 3206 (gevels), getoetst op F65722 en GN2935.
Dossier: boom/A_buitenkant/A7_zuidelijk_hoekgebouw/A7.2_zuidtoren.md. De maten staan in gebouw.toml, [linkerpaviljoen].toren; wat
hier als getal staat is profilering.

Alles wordt gemeten vanuit de as van de toren: u naar rechts, d naar het plein. De vlakken van de achtkant heten als bij de
traptoren: Z kijkt naar het plein, O naar de vleugel.
"""
import math

from mathutils import Vector

from ..geo import Stelsel, boogpunten
from ..penanten import fijn
from ..schaal import gevelfactor
from .spits import spits
from . import woningtrap, woningbordes
from .traptoren import MUUR, STEEN, T, VLAKKEN, _blok, _boog, _dagkant, _rond, _versiering, bekroning

LAAG = 0.0625          # hoogte van een steen met voeg (materialen.baksteen)
DEUR, KOZIJN = "deur", "kozijn"


class Rond:
    """Stelsel dat om een cilinder is gebogen: u loopt langs de omtrek op straal r, d is de afstand tot de as."""

    def __init__(self, cx, cy, hoek, r):
        self.cx, self.cy, self.hoek, self.r = cx, cy, hoek, r

    def p(self, u, z, d=0.0):
        a = self.hoek + u / self.r
        return Vector((self.cx + d * math.cos(a), self.cy + d * math.sin(a), z))


def zuidtoren(B, cx, cy, r, z_kraag, z_goot, z_spits, z_top, dak="lei_spits", r_boven=None, m=None, schild=None):
    """m: de tabel toren uit gebouw.toml, aangevuld met lagen (speklagen van het hoekgebouw), lijst, plint en trottoir_m.
    schild: twee punten (x, z) van het dakschild van het hoekgebouw waar het dakje tegenaan loopt."""
    st = {k: Stelsel((cx, cy, 0), (math.sin(i * math.pi / 4), -math.cos(i * math.pi / 4), 0)) for i, k in enumerate(VLAKKEN)}
    i0 = B.merk()
    blok(B, st["Z"], r, m)
    achtkant(B, st, r, m)
    B.knip(i0, (m["blok"]["x_links_m"], 0, 0), (-1, 0, 0))      # links staat het hoekgebouw
    woningtrap.kamer(B,m)
    woningbordes.kamer(B,m)
    overgang(B, st, r, r_boven, m)
    klok(B, cx, cy, r_boven, m, z_goot)
    if B.detail >= 1:
        dakje(B, cx, cy, r_boven, m["dakje"], schild)
    profiel = spits(B, "zuidtoren", cx, cy, r_boven, z_goot, z_spits, dak)
    bekroning(B, cx, cy, profiel, z_goot, z_top, m["bekroning"], achtkant=False)


# ---------------------------------------------------------------- bouwstenen

def _muur(B, s, a, us, z0, z1, gat=None, lagen=(), mat=MUUR):
    """Muurvlak op afstand a in stroken tussen de u's, met hooguit één opening onder een boog om u = 0, en de speklagen.

    gat: dict(b, za, zg, pijl); de u's bevatten dan ook -b/2 en b/2. lagen: [onder, boven].
    """
    half = gat["b"] / 2 if gat else 0
    kruin = gat["zg"] + gat["pijl"] if gat else 0
    boog = _boog(B, gat)[::-1] if gat else []

    def vlak(p, q, za, zb, d=a, m=mat):
        if zb - za > 1e-6:
            B.vlak(m, [s.p(p, za, d), s.p(q, za, d), s.p(q, zb, d), s.p(p, zb, d)])
    stroken = []
    for p, q in zip(us, us[1:]):
        if gat and p > -half - 1e-6 and q < half + 1e-6:
            continue
        stroken.append((p, q))
        vlak(p, q, z0, z1)
    if gat:
        assert z0 <= gat["za"] + 1e-6 and kruin < z1 and us[0] < -half < half < us[-1], f"opening past niet: {gat}"
        for (p, zp), (q, zq) in zip(boog, boog[1:]):
            vlak(p, q, z0, gat["za"])
            B.vlak(mat, [s.p(p, zp, a), s.p(q, zq, a), s.p(q, z1, a), s.p(p, z1, a)])
    if B.detail < 1:
        return
    for onder, boven in lagen:
        if onder < z0 - 1e-6 or boven > z1 + 1e-6:
            continue
        dicht = gat and gat["za"] < boven - 1e-3 and kruin > onder
        rij = stroken + ([] if not gat or dicht else [(p, q) for (p, _), (q, _) in zip(boog, boog[1:])])
        _laag(B, s, a, rij, onder, boven, (us[0], us[-1]))


def _laag(B, s, a, rij, onder, boven, eind=(None, None), uit=.012, mat=STEEN):
    """Speklaag of lijst in stroken; de kopse kanten alleen waar geen strook of hoek aansluit."""
    b = a + uit
    for p, q in rij:
        B.vlak(mat, [s.p(p, onder, b), s.p(q, onder, b), s.p(q, boven, b), s.p(p, boven, b)])
        if not fijn(B) and uit < .03:
            continue
        B.vlak(mat, [s.p(p, boven, b), s.p(q, boven, b), s.p(q, boven, a), s.p(p, boven, a)])
        B.vlak(mat, [s.p(p, onder, a), s.p(q, onder, a), s.p(q, onder, b), s.p(p, onder, b)])
        if not any(abs(p - w) < 1e-6 for _, w in rij) and p != eind[0]:
            B.vlak(mat, [s.p(p, onder, a), s.p(p, onder, b), s.p(p, boven, b), s.p(p, boven, a)])
        if not any(abs(q - w) < 1e-6 for w, _ in rij) and q != eind[1]:
            B.vlak(mat, [s.p(q, onder, b), s.p(q, onder, a), s.p(q, boven, a), s.p(q, boven, b)])


def _segment(half, zg, kruin, n):
    """Punten van een segmentboog om u = 0, van rechts naar links."""
    return boogpunten(0, 2 * half, zg, kruin - zg, n)[0]


def _boogblokken(B, s, d, half, zg, pijl, dikte, blokken, uit=.03, vanaf=0.0):
    """Gemetselde boog om een opening met een paar lichte blokken erin. blokken: [hart, breedte] langs de boog, vanaf de kruin.
    vanaf: hoogte waaronder de stenen achter de aanzetblokken verdwijnen."""
    if B.detail < 2:
        return
    n = 18
    _, (cu, cz, r) = boogpunten(0, 2 * half, zg, pijl, n)
    eind = math.asin(min(1, half / r))

    def stuk(mat, a0, a1, r0, r1, uit):
        o = [(cu + q * math.sin(a), cz + q * math.cos(a)) for q, a in ((r0, a0), (r0, a1), (r1, a1), (r1, a0))]
        if fijn(B):
            B.hex(mat, [s.p(*q, d) for q in o], [s.p(*q, d + uit) for q in o], rug=False)
        else:
            B.vlak(mat, [s.p(*q, d + uit) for q in o])
    rm = r + dikte / 2
    vak = [((u - b / 2) / rm, (u + b / 2) / rm) for u, b in blokken]
    for a0, a1 in vak:
        stuk(STEEN, a0, a1, r - .004, r + dikte, uit)
    if not fijn(B):
        return
    stap = 2 * eind / n                          # stenen op hun kant, met de naad als voeg
    for i in range(n):
        a0, a1 = -eind + stap * (i + .05), -eind + stap * (i + .95)
        if cz + r * math.cos((a0 + a1) / 2) > vanaf and not any(a0 < v and a1 > w for w, v in vak):
            stuk(MUUR, a0, a1, r, r + dikte, .012)


def _dorpel(B, s, us, z0, d0, z1, d1):
    """Schuine gemetselde dorpel van (z0, d0) aan de voorkant naar (z1, d1) achterin, in stroken als de muur gebogen is."""
    for p, q in zip(us, us[1:]):
        B.vlak(MUUR, [s.p(p, z0, d0), s.p(q, z0, d0), s.p(q, z1, d1), s.p(p, z1, d1)])


def _vulling(B, s, mat, d, z0, boog):
    """Vlak in een boogopening vanaf z0; in stroken als de muur gebogen is. boog: van rechts naar links."""
    if isinstance(s, Rond):
        for (q, zq), (p, zp) in zip(boog, boog[1:]):
            B.vlak(mat, [s.p(p, z0, d), s.p(q, z0, d), s.p(q, zq, d), s.p(p, zp, d)])
    else:
        B.vlak(mat, [s.p(boog[-1][0], z0, d), s.p(boog[0][0], z0, d)] + [s.p(*q, d) for q in boog])


def _band(top, h):
    return (top - h, top)


# ---------------------------------------------------------------- vierkant blok

def blok(B, s, a, m):
    """Vierkant blok met ingang en drielicht, tot de lijst op de hoogte van de goot van de vleugel."""
    k, n = m["blok"], m["blok"]["nis"]
    ul, ur, boven = k["x_links_m"] - s.o.x, a, k["boven_m"]
    achter = [s.p(ur, 0, k["diep_m"] + a - 2 * k["diep_m"]), s.p(ur, boven, a - k["diep_m"])]
    B.vlak(MUUR, [s.p(ur, 0, a), achter[0], achter[1], s.p(ur, boven, a)])
    if B.detail < 1:
        B.vlak(MUUR, [s.p(ul, 0, a), s.p(ur, 0, a), s.p(ur, boven, a), s.p(ul, boven, a)])
        return
    half = n["breedte_m"] / 2
    gat = dict(b=n["breedte_m"], za=0, zg=n["geboorte_m"], pijl=n["boog_m"])
    lagen = [b for b in m["lagen"] if b[1] < boven] + [tuple(k["onderband_m"])]
    _muur(B, s, a, [ul, -half, half, ur], 0, boven, gat, lagen)
    zl, hl, uit = m["lijst"]
    _laag(B, s, a, [(ul, ur)], zl, zl + hl, (ul, None), uit)
    _dagkant(B, s, a, gat, n["diep_m"])
    _boogblokken(B, s, a, half, n["geboorte_m"], n["boog_m"], n["ring_m"], n["blokken_m"], vanaf=n["aanzet_m"][1] - .08)
    if B.detail >= 2:
        z0, z1, b = n["aanzet_m"]
        for i in (-1, 1):
            _blok(B, s, a, *sorted((i * half, i * (half + b))), z0, z1, .035)
    b = a - n["diep_m"]
    ingang(B, s, a, b, half, m)
    drielicht(B, s, b, half, gat, m["drielicht"], woningtrap.opties(m)["aan"])
    _plint(B, s, a, b, ul, ur, m)


def _plint(B, s, a, b, ul, ur, m):
    """Bakstenen plint met een lichte, schuine bovenkant, in één lijn met die van de hoekliseen. Hij begint tegen de zijmuur van het
    hoekgebouw en keert bij de ingang naar binnen."""
    p, half = m["plint"], m["ingang"]["dagkant_m"][0][0]
    uit, z0, z1 = p["uitsteek_m"], p["hoogte_m"], p["schouder_m"]
    d, e, w, d1 = a + uit, a - m["blok"]["diep_m"], ur + uit, m["y_m"] - m["zijmuur_y_m"]
    for u0, u1, v0, v1 in ((ul + uit, -half, ul, -half), (half, w, half, ur)):
        B.vlak(MUUR, [s.p(u0, 0, d), s.p(u1, 0, d), s.p(u1, z0, d), s.p(u0, z0, d)])
        B.vlak(STEEN, [s.p(u0, z0, d), s.p(u1, z0, d), s.p(v1, z1, a), s.p(v0, z1, a)])
    B.vlak(MUUR, [s.p(ul + uit, 0, d1), s.p(ul + uit, 0, d), s.p(ul + uit, z0, d), s.p(ul + uit, z0, d1)])
    B.vlak(STEEN, [s.p(ul + uit, z0, d1), s.p(ul + uit, z0, d), s.p(ul, z1, a), s.p(ul, z1, d1)])
    B.vlak(MUUR, [s.p(w, 0, d), s.p(w, 0, e), s.p(w, z0, e), s.p(w, z0, d)])
    B.vlak(STEEN, [s.p(w, z0, d), s.p(w, z0, e), s.p(ur, z1, e), s.p(ur, z1, a)])
    for k in (-1, 1):
        q = [s.p(k * half, 0, b), s.p(k * half, 0, d), s.p(k * half, z0, d), s.p(k * half, z0, b)]
        B.vlak(MUUR, q[::k])
        q = [s.p(k * half, z0, b), s.p(k * half, z0, d), s.p(k * half, z1, a), s.p(k * half, z1, b)]
        B.vlak(STEEN, q[::k])


# ---------------------------------------------------------------- ingang

def ingang(B, s, a, b, half, m):
    """Muurvlak in de nis onder het drielicht, met de getrapte dagkant, de deur en de treden. a: voorvlak, b: vlak van de nis."""
    g = m["ingang"]
    stap, dorpel = g["dagkant_m"], m["drielicht"]["dorpel_m"][0]
    h0, zg, kruin, _ = stap[0]
    gat = dict(b=2 * h0, za=0, zg=zg, pijl=kruin - zg)
    _muur(B, s, b, [-half, -h0, h0, half], 0, dorpel, gat, [x for x in m["lagen"] if x[1] < dorpel])
    n = 8 if fijn(B) else 4
    vloer = min(z for z, _, _ in g["treden_m"] if z > m["trottoir_m"])
    neut0, neut1, breed = g["neut_m"]
    delen = [(0, neut1, STEEN), (neut1, None, MUUR)] if B.detail >= 2 else [(0, None, MUUR)]
    van = b
    for i, (h, zg, kruin, diep) in enumerate(stap):
        tot = a - diep
        boog = _segment(h, zg, kruin, n)
        volgend = stap[i + 1] if i + 1 < len(stap) else None
        for k in (-1, 1):
            for za, zb, mat in delen:
                p = [s.p(k * h, za, van), s.p(k * h, zb or zg, van), s.p(k * h, zb or zg, tot), s.p(k * h, za, tot)]
                B.vlak(mat, p[::k])
                if volgend:
                    h2, zg2 = volgend[:2]
                    # het vlak evenwijdig aan de muur, tot de aanzet van de boog
                    p = [s.p(k * h2, za, tot), s.p(k * h, za, tot), s.p(k * h, zb or zg, tot), s.p(k * h2, zb or zg2, tot)]
                    B.vlak(mat, p[::k])
        for p, q in zip(boog, boog[1:]):
            B.vlak(MUUR, [s.p(*p, van), s.p(*q, van), s.p(*q, tot), s.p(*p, tot)])
        if volgend:
            binnen = _segment(*volgend[:3], n)
            for p, q, w, v in zip(boog, boog[1:], binnen[1:], binnen):
                B.vlak(MUUR, [s.p(*p, tot), s.p(*q, tot), s.p(*w, tot), s.p(*v, tot)])
        van = tot
    if B.detail >= 2:
        _boogblokken(B, s, b, h0, stap[0][1], stap[0][2] - stap[0][1], g["ring_m"], [(0, g["sluitsteen_m"])], .025)
        # stenen neut onder de getrapte dagkant, die doorloopt op het voorvlak
        for k in (-1, 1):
            _blok(B, s, a, *sorted((k * half, k * (half + breed))), neut0, neut1, .035)
            _blok(B, s, b, *sorted((k * (h0 + .003), k * (half - .002))), neut0, neut1, .03)
    keuze = woningtrap.opties(m)
    boventrede = max(z for z, _, _ in g["treden_m"])
    if keuze["aan"]:
        woningtrap.voordeur(B, s, van, stap[-1], boventrede, g["deur"], keuze["graden"])
    else:
        voordeur(B, s, van, stap[-1], boventrede, g["deur"])
    achter, onder = van, min(0, m["trottoir_m"] - .05)
    for z, h, d in g["treden_m"]:
        if z >= vloer - 1e-6:
            B.sdoos(s, "hardsteen", -h, h, onder, z, achter, a + d)
        achter = a + d


def voordeur(B, s, d, opening, z0, m):
    """Paneeldeur met twee smalle ruiten achter siersmeedwerk en een houten boogveld erboven (3205; glas op GN2935)."""
    h, zg, kruin, _ = opening
    n = 8 if fijn(B) else 4
    boog = _segment(h, zg, kruin, n)
    B.vlak(DEUR, [s.p(-h, z0, d), s.p(h, z0, d)] + [s.p(*q, d) for q in boog])
    if B.detail < 2:
        return
    b, top = m["half_m"], m["boven_m"]
    e = d + .05
    for u0, u1, za, zb in ((-h, -b, z0, zg), (b, h, z0, zg), (-b, b, top, top + .06)):
        B.sdoos(s, DEUR, u0, u1, za, zb, d, e)
    laag, hoog = m["panelen_m"]
    x0, x1 = .05, b - .08
    voor = d + .025
    rand = [z0, laag[0], laag[1], hoog[0], hoog[1], top]
    B.sdoos(s, DEUR, -x0, x0, z0, top, d, voor)
    for k in (-1, 1):
        B.sdoos(s, DEUR, *sorted((k * x1, k * b)), z0, top, d, voor)
        for za, zb in zip(rand[::2], rand[1::2]):
            B.sdoos(s, DEUR, *sorted((k * x0, k * x1)), za, zb, d, voor)
        u0, u1 = sorted((k * x0, k * x1))
        B.vlak("roet", [s.p(u0, hoog[0], d + .004), s.p(u1, hoog[0], d + .004), s.p(u1, hoog[1], d + .004), s.p(u0, hoog[1], d + .004)])
        if not fijn(B):
            continue
        B.sdoos(s, DEUR, u0 + .035, u1 - .035, laag[0] + .035, laag[1] - .035, d, d + .015)
        # siersmeedwerk voor de ruit: een stijl met een ring boven en een punt onder (3205)
        um, v = (u0 + u1) / 2, d + .018
        B.staaf("gietijzer", s.p(um, hoog[0], v), s.p(um, hoog[1] - .16, v), .008)
        for i in range(8):
            c = [s.p(um + .045 * math.cos(t), hoog[1] - .115 + .045 * math.sin(t), v) for t in (i * math.pi / 4, (i + 1) * math.pi / 4)]
            B.staaf("gietijzer", *c, .008, 3)
        for z in (hoog[0] + .22, hoog[1] - .34):
            B.staaf("gietijzer", s.p(u0, z, v), s.p(u1, z, v), .007)
    if not fijn(B):
        return
    for z in m["gehengen_m"]:
        B.sdoos(s, "gietijzer", -b + .01, b - .01, z - .02, z + .02, voor, voor + .008)
    _bol = s.p(0, 1.36, voor + .03)
    B.ring("uurkoper", _bol.x, _bol.y, 0, _bol.z - .03, .03, _bol.z, 8)
    B.ring("uurkoper", _bol.x, _bol.y, .03, _bol.z, 0, _bol.z + .03, 8)


# ---------------------------------------------------------------- drielicht

def drielicht(B, s, b, half, nis, m, binnen=False):
    """Drie lichten onder de boog van de nis, met kolommetjes ertussen. b: vlak van de nis."""
    z0, z1 = m["dorpel_m"]
    B.sdoos(s, STEEN, -half, half, z0, z1, b - .22, b + .16)
    voor, glas = b - .03, b - .17                # voorkant van het maaswerk; de ruit
    boog = _boog(B, nis)[::-1]

    def hoogte(u):
        """Hoogte van de boog van de nis op u."""
        for (p, zp), (q, zq) in zip(boog, boog[1:]):
            if p - 1e-9 <= u <= q + 1e-9:
                return zp + (zq - zp) * (u - p) / (q - p)
        return boog[0][1]
    if B.detail < 2 and not binnen:
        B.vlak("roet", [s.p(-half, z1, glas), s.p(half, z1, glas)] + [s.p(*q, glas) for q in boog[::-1]])
        B.vlak(MUUR, [s.p(*q, voor) for q in ((-half, z1 - .01), (-half, z1), (half, z1), (half, z1 - .01))][::-1])
    lichten = m["lichten_m"]
    n = 6 if fijn(B) else 2
    bogen = [_segment((q - p) / 2, zg, kruin, n)[::-1] for p, q, zg, kruin in lichten]
    bogen = [[((p + q) / 2 + u, z) for u, z in rij] for (p, q, _, _), rij in zip(lichten, bogen)]
    # het maaswerk boven de lichten, tot de boog
    randen = [(-half, lichten[0][0], lichten[0][2])]
    for (_, q, zq, _), (p, _, zp, _) in zip(lichten, lichten[1:]):
        randen.append((q, p, min(zq, zp)))
    randen.append((lichten[-1][1], half, lichten[-1][2]))
    for rij in bogen:
        for (p, zp), (q, zq) in zip(rij, rij[1:]):
            B.vlak(STEEN, [s.p(p, zp, voor), s.p(q, zq, voor), s.p(q, hoogte(q), voor), s.p(p, hoogte(p), voor)])
            if B.detail >= 2:
                B.vlak(STEEN, [s.p(p, zp, glas), s.p(q, zq, glas), s.p(q, zq, voor), s.p(p, zp, voor)])
    # kolommetjes en zijstijlen: baksteen met lichte blokken bij voet, midden en kop
    for p, q, zk in randen:
        B.vlak(STEEN, [s.p(p, zk, voor), s.p(q, zk, voor), s.p(q, hoogte(q), voor), s.p((p + q) / 2, hoogte((p + q) / 2), voor), s.p(p, hoogte(p), voor)])
        buiten = p <= -half + 1e-6 or q >= half - 1e-6
        if B.detail >= 2:       # de stijl naast een licht dat hoger doorloopt dan het licht ernaast
            for u, zg in [(v, l[2]) for l in lichten for v in l[:2] if abs(v - p) < 1e-6 or abs(v - q) < 1e-6]:
                if zg > zk + 1e-6:
                    w = [s.p(u, zk, voor), s.p(u, zk, glas), s.p(u, zg, glas), s.p(u, zg, voor)]
                    B.vlak(STEEN, w if u > (p + q) / 2 else w[::-1])
        if not fijn(B) or buiten:
            B.vlak(MUUR, [s.p(p, z1, voor), s.p(q, z1, voor), s.p(q, zk, voor), s.p(p, zk, voor)])
        else:
            c = s.p((p + q) / 2, 0, voor - (q - p) / 2)
            B.ring(MUUR, c.x, c.y, (q - p) * .42, z1, (q - p) * .42, zk, 12)
            B.sdoos(s, MUUR, p + .02, q - .02, z1 + .01, zk - .01, glas, voor - (q - p) / 2)
        if B.detail < 2 and not binnen:
            continue
        for u, kant in ((p, -1), (q, 1)):
            if abs(u) < half - 1e-6:
                w = [s.p(u, z1, voor), s.p(u, z1, glas), s.p(u, hoogte(u), glas), s.p(u, hoogte(u), voor)]
                if buiten:
                    B.vlak(MUUR, w if kant > 0 else w[::-1])
        for i, (za, zb) in enumerate(m["blokken_m"]):
            top = min(zb, zk) if i == 2 else zb
            uit = .012
            if fijn(B):
                B.sdoos(s, STEEN, p - (0 if p <= -half + 1e-6 else uit), q + (0 if q >= half - 1e-6 else uit), za, top, glas, voor + uit)
            else:
                B.vlak(STEEN, [s.p(p, za, voor + uit), s.p(q, za, voor + uit), s.p(q, top, voor + uit), s.p(p, top, voor + uit)])
    if B.detail < 2 and not binnen:
        return
    for (p, q, zg, kruin), rij in zip(lichten, bogen):
        B.vlak("glas", [s.p(p, z1, glas), s.p(q, z1, glas)] + [s.p(*w, glas) for w in rij[::-1]])
        if not fijn(B):
            continue
        # stenen onderdorpeltje en de roeden
        B.vlak(STEEN, [s.p(p, z1, voor), s.p(q, z1, voor), s.p(q, z1 + .10, glas + .012), s.p(p, z1 + .10, glas + .012)])
        e = glas + .012
        z = z1 + .10 + m["roede_m"] / 2
        while z < zg:
            B.sdoos(s, KOZIJN, p, q, z - .011, z + .011, glas, e)
            z += m["roede_m"]
        for i in (1, 2):
            u = p + (q - p) * i / 3
            B.sdoos(s, KOZIJN, u - .008, u + .008, z1 + .08, zg, glas, e - .003)


# ---------------------------------------------------------------- achtkant

def achtkant(B, st, a, m):
    """De achtkant boven het blok, met het venster in het voorvlak, de afzaten op de hoeken en de pinakel."""
    z0, z1, v = m["blok"]["boven_m"], m["overgang"]["lijst_m"][0], m["venster"]
    h = a * T
    f = gevelfactor()       # de hoogten op het dak van de vleugel zijn afgelezen op 3205
    # onderkant per vlak: O en NO staan in het dak van de vleugel, W en NW in het hoekgebouw
    onder = {"Z": z0, "ZO": z0, "ZW": z0, "O": 7.5 * f, "NO": z1 - .4, "N": z1 - .4, "NW": z1 - .4}
    lagen = [b for b in m["lagen"] if b[0] > z0]
    for k, z in onder.items():
        s = st[k]
        if k == "Z" and B.detail >= 1:
            g = _gat(v, v["achtkant"])
            _muur(B, s, a, [-h, -g["b"] / 2, g["b"] / 2, h], z, z1, g, lagen)
            lancet(B, s, a, g, v, "raam", lagen)
        else:
            _muur(B, s, a, [-h, h], z, z1, None, lagen)
    if B.detail < 1:
        return
    top = m["achtkant"]["afzaat_top_m"]
    s = st["Z"]
    _hoekafzaat(B, s, a, -1, z0, top[0])
    _hoekafzaat(B, s, a, 1, z0, top[1])
    pinakel(B, s, a, z0, m["achtkant"]["pinakel"])
    # het hoekje tussen de pinakel en het dak van de vleugel: de kopse kant van dat dak
    p = m["achtkant"]["pinakel"]
    e = a - p["diepte_m"]
    B.vlak(MUUR, [s.p(a - .004, z0, e), s.p(a - .004, z0, h), s.p(a - .004, 8.4 * f, h), s.p(a - .004, 7.62 * f, e)])


def _hoekafzaat(B, s, a, kant, z0, top):
    """Halve piramide op een hoek van het blok, van de twee zijden naar het midden van het schuine vlak van de achtkant."""
    h = a * T
    hoeken, punt = [(kant * h, a), (kant * a, a), (kant * a, h)], (kant * (a + h) / 2, (a + h) / 2)

    def rij(t):
        return [(u + (punt[0] - u) * t, d + (punt[1] - d) * t) for u, d in hoeken]

    def vlak(*pts):
        B.vlak(MUUR, [s.p(u, z, d) for (u, d), z in (pts if kant > 0 else pts[::-1])])
    if not fijn(B):
        for p, q in zip(hoeken, hoeken[1:]):
            vlak((p, z0), (q, z0), (punt, top))
        return
    # laag voor laag gemetseld: op F65722 vangt elke laag licht
    n = round((top - z0) / LAAG)
    for i in range(n):
        za, zb, r0, r1 = z0 + (top - z0) * i / n, z0 + (top - z0) * (i + 1) / n, rij(i / n), rij((i + 1) / n)
        for (p, q), (v, w) in zip(zip(r0, r0[1:]), zip(r1, r1[1:])):
            vlak((p, za), (q, za), (q, zb), (p, zb))
            vlak((p, zb), (q, zb), (w, zb), (v, zb))


def pinakel(B, s, a, z0, m):
    """Pinakel op de rechterhoek: schacht, dekplaat, gemetseld spitsje, lichte kop en knop (3205; vorm van de top F65722)."""
    b, d = m["breedte_m"], m["diepte_m"]
    (za, zb), zs, zt = m["dekplaat_m"], m["spits_m"], m["knop_m"]
    u, v = a - b / 2, a - d / 2                                    # hart
    # een haar vóór het blok: de onderste laag van de afzaat ligt in datzelfde vlak
    B.sdoos(s, MUUR, a - b, a + .004, z0, za, a - d, a + .004)

    def plaat(hu, hd, z, w, mat=STEEN):
        B.sdoos(s, mat, u - hu, u + hu, z, w, v - hd, v + hd)
    plaat(b / 2 + .05, d / 2 + .05, za, zb)
    B.vlak(STEEN, [s.p(u + i * (b / 2 + .05), zb, v + j * (d / 2 + .05)) for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))])
    r0, r1 = .22, .14
    if fijn(B):
        n = round((zs - zb) / LAAG)
        for i in range(n):
            r = r0 + (r1 - r0) * i / n
            z, w = zb + (zs - zb) * i / n, zb + (zs - zb) * (i + 1) / n
            plaat(r, r, z, w, MUUR)
            B.vlak(MUUR, [s.p(u + i_ * r, w, v + j * r) for i_, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))])
    else:
        for i in range(4):
            p, q = [[(-1, 1), (1, 1), (1, -1), (-1, -1)][(i + e) % 4] for e in (0, 1)]
            B.vlak(MUUR, [s.p(u + p[0] * r0, zb, v + p[1] * r0), s.p(u + q[0] * r0, zb, v + q[1] * r0),
                          s.p(u + q[0] * r1, zs, v + q[1] * r1), s.p(u + p[0] * r1, zs, v + p[1] * r1)])
    # lichte kop: een vierkant blok met een gedraaide knop
    f, k = zt - zs, .155
    plaat(k, k, zs, zs + .3 * f)
    hoek = ((-1, 1), (1, 1), (1, -1), (-1, -1))
    B.vlak(STEEN, [s.p(u + i * k, zs + .3 * f, v + j * k) for i, j in hoek])
    B.vlak(STEEN, [s.p(u + i * k, zs, v + j * k) for i, j in hoek[::-1]])
    c = s.p(u, 0, v)
    rijen = [(.10, .3), (.07, .36), (.07, .44), (.115, .52), (.05, .66), (.075, .76), (.08, .86), (.05, .95), (0, 1)] if fijn(B) else \
        [(.09, .3), (.05, .6), (.09, .85), (0, 1)]
    for (p, zp), (q, zq) in zip(rijen, rijen[1:]):
        B.ring(STEEN, c.x, c.y, p, zs + f * zp, q, zs + f * zq, 12 if fijn(B) else 4)


# ---------------------------------------------------------------- vensters

def _gat(v, m):
    return dict(b=v["breedte_m"][0], za=m["onder_m"], zg=m["geboorte_m"], pijl=v["boog_m"], dorpel=m["dorpel_m"],
                band=m.get("aanzet_onder_m", m["geboorte_m"] - .05))


def lancet(B, s, a, g, v, soort, lagen):
    """Smal venster met een terugsprong, een schuine gemetselde dorpel en blokken. soort: raam, open, donker of nis.
    v zonder aanzet_m: geen blokken en geen sluitsteen; latei_m: het glas houdt zoveel onder de bovenkant van de opening op."""
    half, h2 = g["b"] / 2, v["breedte_m"][1] / 2
    sprong, diep = v["sprong_m"], v["diep_m"] if soort != "nis" else v["sprong_m"] + .06
    zm = g["za"] + (g["dorpel"] - g["za"]) * .45
    if "aanzet_m" in v:
        _versiering(B, s, a, g, v, v.get("dorpelblok_onder_m", g["za"]))
    if B.detail < 2:
        _dagkant(B, s, a, g, sprong)
        _vulling(B, s, "roet" if soort != "nis" else MUUR, a - sprong, g["za"], _boog(B, g))
        return
    # buitenste dagkant, zonder onderkant: daar ligt de schuine dorpel
    boog = _boog(B, g)
    rand = [(half, g["za"]), *boog, (-half, g["za"])]
    for p, q in zip(rand, rand[1:]):
        B.vlak(MUUR, [s.p(*p, a), s.p(*q, a), s.p(*q, a - sprong), s.p(*p, a - sprong)])
    f = h2 / half
    top = g["zg"] - v.get("latei_m", 0)
    binnen = dict(b=2 * h2, za=zm, zg=top, pijl=g["pijl"] * f)
    bb = _boog(B, binnen)
    b = a - sprong
    rechtop = lambda rij: [u for u, _ in rij[::-1]] if isinstance(s, Rond) else [rij[-1][0], rij[0][0]]
    _dorpel(B, s, rechtop(boog), g["za"], a, zm, b)
    for p, q, w, u in zip(boog, boog[1:], bb[1:], bb):
        B.vlak(MUUR, [s.p(*p, b), s.p(*q, b), s.p(*w, b), s.p(*u, b)])
    for k in (-1, 1):
        w = [s.p(k * h2, zm, b), s.p(k * half, zm, b), s.p(k * half, g["zg"], b), s.p(k * h2, top, b)]
        B.vlak(MUUR, w[::k])
    c = a - diep
    rand = [(h2, zm), *bb, (-h2, zm)]
    for p, q in zip(rand, rand[1:]):
        B.vlak(MUUR, [s.p(*p, b), s.p(*q, b), s.p(*q, c), s.p(*p, c)])
    z0 = g["dorpel"]
    _dorpel(B, s, rechtop(bb), zm, b, z0, c)
    if soort == "nis":
        _vulling(B, s, MUUR, c, z0, bb)
        for onder, boven in lagen:
            if onder > z0 and boven < top:
                _laag(B, s, c, [(-h2, h2)], onder, boven, (-h2, h2))
        return
    if soort != "open":
        _vulling(B, s, "glas" if soort == "raam" else "roet", c, z0, bb)
    # kozijn met roeden
    e, w = c + .035, .035
    for k in (-1, 1):
        B.sdoos(s, KOZIJN, *sorted((k * h2, k * (h2 - w))), z0, top, c, e, rug=soort == "open")
    z = z0 + v["roede_m"]
    B.sdoos(s, KOZIJN, -h2 + w, h2 - w, z0, z0 + w, c, e - .003, rug=soort == "open")
    while z < top:
        B.sdoos(s, KOZIJN, -h2 + w, h2 - w, z - .016, z + .016, c, e - .006, rug=soort == "open")
        z += v["roede_m"]


# ---------------------------------------------------------------- overgang

def overgang(B, st, a, r, m):
    """Achtkante schuinte op de achtkant; de cilinder erboven steekt er per vlak boogvormig doorheen.

    De schuinte loopt op de ribben tot ribtop_m; daar raakt de rib de cilinder. In het midden van een vlak gebeurt dat al lager.
    """
    o = m["overgang"]
    zl, zh, uit = o["lijst_m"]
    zt = o["ribtop_m"]
    ae = r * math.cos(math.pi / 8)                       # apothema waarbij de rib op de cilinder ligt
    k_ = (a - ae) / (zt - zh)
    apo = lambda z: a - k_ * (z - zh)
    if B.detail < 1:
        for k in VLAKKEN:
            s = st[k]
            B.vlak(MUUR, [s.p(-a * T, zl, a), s.p(a * T, zl, a), s.p(ae * T, zt, ae), s.p(-ae * T, zt, ae)])
        return
    vl = [k for k in VLAKKEN if k != "W"]                # het westvlak zit in de muur van het hoekgebouw
    _rond(B, st, STEEN, [(a, zl - .01), (a + uit, zl + .02), (a + uit, zh - .04), (a - .01, zh)] if fijn(B) else
          [(a + uit, zl), (a + uit, zh - .03), (a, zh)], vl)
    n = round((zt - zh) / LAAG) if fijn(B) else 4
    for k in vl:
        s = st[k]
        for i in range(n):
            za, zb = zh + (zt - zh) * i / n, zh + (zt - zh) * (i + 1) / n
            p, q = apo(za), apo(zb)
            # hoe ver de cilinder het vlak al heeft bereikt, gemeten vanaf het midden van het vlak
            vp, vq = (math.sqrt(max(0.0, r * r - w * w)) if w < r else 0.0 for w in (p, q))
            for e in (-1, 1):
                if fijn(B):
                    trap = [[s.p(e * vp, za, p), s.p(e * p * T, za, p), s.p(e * p * T, zb, p), s.p(e * vp, zb, p)],
                            [s.p(e * vp, zb, p), s.p(e * p * T, zb, p), s.p(e * q * T, zb, q), s.p(e * vq, zb, q)]]
                else:
                    trap = [[s.p(e * vp, za, p), s.p(e * p * T, za, p), s.p(e * q * T, zb, q), s.p(e * vq, zb, q)]]
                for w in trap:
                    B.vlak(MUUR, w[::e])
        # knop op de rib links van het vlak
        if B.detail >= 2:
            c = s.p(-ae * T, 0, ae)
            f = 1 / math.hypot(c.x - s.o.x, c.y - s.o.y)
            c = c + Vector(((c.x - s.o.x) * f * .03, (c.y - s.o.y) * f * .03, 0))
            h = o["knop_m"] - zt
            rijen = [(.05, -.35), (.085, -.1), (.085, .12), (.05, .25), (.075, .45), (.07, .65), (0, 1)] if fijn(B) else [(.08, -.3), (.08, .4), (0, 1)]
            for (p, zp), (q, zq) in zip(rijen, rijen[1:]):
                B.ring(STEEN, c.x, c.y, p, zt + h * zp, q, zt + h * zq, 8 if fijn(B) else 4)


# ---------------------------------------------------------------- ronde klokverdieping

def klok(B, cx, cy, r, m, z_goot):
    """Ronde klokverdieping: vensters en nissen om en om, speklagen, het fries van kruisen en de gootlijst.
    klok.dicht: kanten zonder venster of nis. klok.glas: de vensters zijn beglaasd in plaats van open."""
    c, v = m["klok"], m["venster"]
    z0, z1 = m["overgang"]["lijst_m"][1] + .15, c["lijst_m"]
    if B.detail < 1:
        B.ring(MUUR, cx, cy, r, z0, r, z_goot, 16)
        return
    U = r * math.pi / 8
    lagen = [_band(t, c["speklaag_hoogte_m"]) for t in c["speklagen_m"]]
    g = _gat(v, v["rond"])
    half, fijn_ = g["b"] / 2, fijn(B)
    k = 4 if fijn_ else 1
    kant = [half + (U - half) * i / k for i in range(k + 1)]
    us = [-u for u in reversed(kant)] + kant
    heel = [-U + 2 * U * i / 10 for i in range(11)] if fijn_ else [-U, -U / 3, U / 3, U]
    glas = c.get("glas", False)
    for i, kant_ in enumerate(VLAKKEN):
        s = Rond(cx, cy, -math.pi / 2 + i * math.pi / 4, r)
        if kant_ == "W" or kant_ in c.get("dicht", ()):              # W: hier komt het dakje aan, de doorgang ligt daaronder
            _muur(B, s, r, heel, z0, z1 + .1, None, lagen)
        else:
            soort = "nis" if i % 2 else "raam" if glas else "open" if fijn_ else "donker"
            _muur(B, s, r, us, z0, z1 + .1, g, lagen)
            lancet(B, s, r, g, {**v, **v["rond"]}, soort, lagen)
        _fries(B, s, r, c["kruis"], U)
    if fijn_ and not glas:
        _binnen(B, cx, cy, r, c, v, g, z_goot)
    _gootlijst(B, cx, cy, r, z1, z_goot)


def _fries(B, s, r, m, U):
    """Kruisvormig blok met een rond gat boven elk venster en een klein blokje tussen twee kruisen."""
    z, d = m["hart_m"], r + .012
    ha, hb = m["arm_m"][0] / 2, m["arm_m"][1] / 2
    H, b, g = m["hoog_m"] / 2, m["breed_m"] / 2, m["gat_m"]
    if B.detail < 2:
        return
    for u0, u1, z0, z1 in ((-b, -ha, -hb, hb), (ha, b, -hb, hb), (-ha, ha, -H, -ha), (-ha, ha, ha, H)):
        if fijn(B):
            B.sdoos(s, STEEN, u0, u1, z + z0, z + z1, r - .01, d)
        else:
            B.vlak(STEEN, [s.p(u0, z + z0, d), s.p(u1, z + z0, d), s.p(u1, z + z1, d), s.p(u0, z + z1, d)])
    n = 16 if fijn(B) else 8
    rond = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
    vier = [(x * ha / max(abs(x), abs(y)), y * ha / max(abs(x), abs(y))) for x, y in rond]
    for (p, q), (v, w) in zip(zip(rond, rond[1:]), zip(vier, vier[1:])):
        B.vlak(STEEN, [s.p(g * p[0], z + g * p[1], d), s.p(v[0], z + v[1], d), s.p(w[0], z + w[1], d), s.p(g * q[0], z + g * q[1], d)])
    for (x, y), (v, w) in zip(rond, rond[1:]):          # vanuit het hart, want de muur erachter is bol
        B.vlak("roet", [s.p(0, z, r + .006), s.p(g * x, z + g * y, r + .004), s.p(g * v, z + g * w, r + .004)])
    k = m["blokje_m"] / 2
    B.vlak(STEEN, [s.p(U + x * k, z + y * k, d) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    if fijn(B):
        B.vlak("roet", [s.p(U + .04 * x, z + .04 * y, d + .002) for x, y in rond[:-1:2]])


def _binnen(B, cx, cy, r, c, v, g, z_goot):
    """Binnenkant van de klokverdieping, te zien door de open vensters."""
    b, seg = r - c["muur_m"], 24
    z0, z1 = c["speklagen_m"][0] + .05, z_goot - .15
    h2 = v["breedte_m"][1] / 2
    binnen = dict(b=2 * h2, za=g["dorpel"], zg=g["zg"], pijl=g["pijl"] * h2 / (g["b"] / 2))
    U = r * math.pi / 8
    for i in range(8):
        s = Rond(cx, cy, -math.pi / 2 + i * math.pi / 4, r)     # u blijft langs de buitenkant gemeten: dagkanten lopen radiaal
        j0 = B.merk()
        open_ = i % 2 == 0 and i != 6
        _muur(B, s, b, [-U, -(U + h2) / 2, -h2, h2, (U + h2) / 2, U] if open_ else [-U, 0, U], z0, z1, binnen if open_ else None)
        B.v[j0:] = [(mat, p[::-1]) for mat, p in B.v[j0:]]
        if open_:       # de dagkant achter het kozijn
            _dagkant(B, s, r - v["diep_m"], binnen, c["muur_m"] - v["diep_m"])
    B.schijf("luifelhout", cx, cy, b, z0, seg)
    B.vlak("luifelhout", [(cx + b * math.cos(2 * math.pi * k / seg), cy - b * math.sin(2 * math.pi * k / seg), z1) for k in range(seg)])


def _gootlijst(B, cx, cy, r, z0, z_goot):
    """Houten lijst die van de muur schuin naar de dakrand loopt, met bovenin een rij tandjes (F65722, GN2935)."""
    z2, za, zt = z_goot - .13, z0 + .07, z_goot - .135
    seg = 72 if fijn(B) else 16
    rijen = [(r, z0), (r + .02, z0), (r + .02, z0 + .015), (r + .085, za - .01), (r + .085, zt), (r + .20, z2)]
    if not fijn(B):
        rijen = [(r, z0), (r + .085, za), (r + .20, z2)]
    for (p, zp), (q, zq) in zip(rijen, rijen[1:]):
        B.ring("luifelhout", cx, cy, p, zp, q, zq, seg)
    if not fijn(B):
        return
    n = 144
    for i in range(n):
        s = Rond(cx, cy, 2 * math.pi * i / n, r)
        b, w = r + .085, .018
        p = [(-w, za), (w, za), (w, zt), (-w, zt)]
        q = [s.p(u, z, b + .04) for u, z in p]
        o = [s.p(u, z, b) for u, z in p]
        B.vlak("luifelhout", q)
        for x, y in ((0, 1), (1, 2), (3, 0)):
            B.vlak("luifelhout", [o[x], o[y], q[y], q[x]])


# ---------------------------------------------------------------- dakje naar het hoekgebouw

def dakje(B, cx, cy, r, m, schild):
    """Leien zadeldakje van de klokverdieping naar het dak van het hoekgebouw, met leien wangen eronder (3204-3206, F65722)."""
    (xa, za), (xb, zb) = schild
    x_op = lambda z: xa + (z - za) * (xb - xa) / (zb - za)          # waar het schild op hoogte z ligt
    half, zn, (z0, z1), o = m["half_m"], m["nok_m"], m["goot_m"], m["oversteek_m"]
    helling = (zn - z1) / half
    zv = z1 - o * helling                                            # onderkant van de leien, met de oversteek
    bij = lambda y: cx - math.sqrt(max(0.0, r * r - y * y)) + .03     # tot net in de cilinder
    for k in (-1, 1):                                                # k = -1: de kant van het plein
        e, w = k * (half + o), k * half
        V = lambda x, y, z: Vector((x, cy + y, z))

        def vlak(mat, *p):
            B.vlak(mat, p if k < 0 else p[::-1])
        vlak("lei", V(x_op(zv), e, zv), V(bij(e), e, zv), V(bij(0), 0, zn), V(x_op(zn), 0, zn))
        # gootplank met de onderkant tot de wang
        vlak("luifelhout", V(x_op(zv - .07), e, zv - .07), V(bij(e), e, zv - .07), V(bij(e), e, zv), V(x_op(zv), e, zv))
        vlak("luifelhout", V(x_op(zv - .07), w, zv - .07), V(bij(w), w, zv - .07), V(bij(e), e, zv - .07), V(x_op(zv - .07), e, zv - .07))
        vlak("lei", V(x_op(za), w, za), V(bij(w), w, za), V(bij(w), w, zv - .07), V(x_op(zv - .07), w, zv - .07))
    if fijn(B):
        B.staaf("lood_donker", Vector((x_op(zn) - .02, cy, zn)), Vector((bij(0), cy, zn)), .03, 6)
