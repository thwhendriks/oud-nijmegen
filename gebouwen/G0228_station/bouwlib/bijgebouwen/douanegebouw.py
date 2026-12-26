"""Douanegebouw aan de zuidkant (D1), naar HUA 959-3214 (blad 20, 1:100).

Vijf delen: de visitatiezaal met het hoofdportaal (D1.1), de pakketpost met trapgevel naar het plein (D1.2), de
aanbouw met schilddak (D1.3), de lage strook met de trapgevel erachter aan de zuidkant (D1.4) en de noordkop
onder de hoge kap (D1.5). Alle maten staan in gebouw.toml bij het bouwdeel douanegebouw.

De bouwvormen die het bestelgoederengebouw (D2) ook heeft, staan in gevelwerk.py en dakwerk.py.
"""
import math

from mathutils import Vector

from ..geo import Stelsel
from . import dakwerk as dk
from . import gevelwerk as gw
from .gevelwerk import BAK, DEUR, HARD, HOUT, IJZER, LOOD, STEEN, ZINK, Vlak, gat, plaat
from .ontdubbel import onder_de_vloer, ontdubbel

VOOR, ACHTER, LINKS, RECHTS = (0, -1, 0), (0, 1, 0), (-1, 0, 0), (1, 0, 0)


def _as(d, k):
    """X van het hart van liseen k, geteld vanaf de noordkant."""
    s = d["zaal"]["stramien_m"]
    return s[0] + s[1] * k


def _travee(d, k):
    return (_as(d, k) + _as(d, k + 1)) / 2


def douanegebouw(B, d):
    B.kies(d["naam"])
    i0 = B.merk()
    voorgevel(B, d)
    perrongevel(B, d)
    noordkop(B, d)
    zuidtop(B, d)
    strook(B, d)
    pakketpost(B, d)
    aanbouw(B, d)
    zaaldak(B, d)
    gw.rek(B, i0, d["lengte"])
    ontdubbel(B)
    onder_de_vloer(B, d["perron_m"])


# ---------------------------------------------------------------- D1.1 visitatiezaal

def _driekoppel(v, u, r):
    """Drie gelijke lichten naast elkaar (of r["aantal"]), met neuten, stijlen en kleine boogjes.

    Optioneel: ring_m (dikte van de boogjes), oor_m [breedte, onder, boven] van de aanzetstenen aan de einden,
    neut_m [onder, boven, uitsteek] van de stenen naast de bank; de bank ligt dan zichtbaar in de opening."""
    B, st = v.B, v.st
    m = r.get("aantal", 3)
    b, s = r["licht_m"], r["stijl_m"]
    z0, z, h = r["dorpel_m"], r["geboorte_m"], r["boog_m"]
    us = [u + (k - (m - 1) / 2) * (b + s) for k in range(m)]
    neut, oor = r.get("neut_m"), r.get("oor_m")
    for x in us:
        v.opening(gat(x, b, neut[0] if neut else z0, z, h, 0.16, "glas", STEEN))

    def na():
        for x in us:
            gw.donker(B, st, x, b, z0, z + h, -0.34)
            gw.boogring(B, st, x, b, z, h, r.get("ring_m", 0.13), blokken=gw.DRIE)
            if B.detail >= 2:
                gw.afzaat(B, st, x - b / 2, x + b / 2, neut[0] if neut else z0 - 0.1, z0, 0.15, STEEN)
        if B.detail < 2:
            return
        for k in range(m + 1):                         # tussen de lichten een stijl, aan de einden alleen de stenen
            x = u + (k - m / 2) * (b + s)
            a, c = x - s / 2, x + s / 2
            if k in (0, m):                            # aan de einden een halve steen
                a, c = (c - s / 2, c) if k == 0 else (a, a + s / 2)
            if oor and k in (0, m):
                e = u + (k - m / 2) * (b + s) + (s / 2 if k == 0 else -s / 2)      # de dagkant van het buitenste licht
                a, c = sorted((e, e + (oor[0] if k else -oor[0])))
            if neut and neut[2]:                       # in de plint: een blok dat even ver uitsteekt
                B.sdoos(st, STEEN, a, c, *neut[:2], 0, neut[2])
            else:
                plaat(B, st, STEEN, a, c, *(neut[:2] if neut else (z0 - 0.12, z0 + 0.1)), 0.016)
            plaat(B, st, STEEN, a, c, *(oor[1:] if oor and k in (0, m) else (z - 0.1, z + 0.12)), 0.022 if oor else 0.016)
            if gw.fijn(B) and k not in (0, m):
                B.staaf(STEEN, st.p(x, z0 + 0.1, 0.0), st.p(x, z - 0.1, 0.0), 0.04, 6)
    v.na.append(na)


def _velden(randen):
    """De velden tussen de lisenen: [(van, tot), ...]."""
    r = sorted(randen)
    return [(a[1], b[0]) for a, b in zip(r, r[1:])]


def voorgevel(B, d):
    z = d["zaal"]
    uit = d["liseen_uit_m"]
    st = Stelsel((0, z["y_m"][0] + uit, 0), VOOR)
    x0, x1 = d["pakketpost"]["x_m"][1], z["x_m"][1]
    goot, banden, fr = d["goot_hoog_m"], d["banden_hoog_m"], d["fries_m"]
    b = z["liseen_m"] / 2
    lis = [(x0, x0 + 0.20)] + [(x - b, x + b) for x in z["lisenen_plein_x_m"]] + [(x1 - z["hoek_plein_m"], x1)]
    v = Vlak(B, st, x0, x1, 0, goot, banden)
    for x in z["kruisvenster"]["x_m"]:
        gw.kruisvenster(v, x, z["kruisvenster"])
    r = dict(z["drielicht"])
    r["dorpel_m"] = 4.98                               # doorsnede A-B: iets hoger dan aan het perron, boven de zakgoot
    for k in r["traveeen_plein"]:
        _driekoppel(v, (sum(lis[7 - k]) + sum(lis[8 - k])) / 4, r)     # lis loopt van zuid naar noord
    p = d["hoofdportaal"]
    vens = p["venster"] | {}
    deuren = []
    for k in (0, 1):
        u = p["venster"]["x_m"][k]
        n = _portaal(v, u, vens, p["deur"], p["drempel_m"], banden, "dubbel")
        deuren.append((u - vens["breedte_m"] / 2, u + vens["breedte_m"] / 2))
    v.maak()
    if B.detail < 1:
        return
    vl = _velden(lis)
    for a, c in lis:
        gw.liseen(B, st, a, c, fr, uit, banden, d["voet_hoog_m"])
    B.sdoos(st, BAK, x0, x1, fr, goot - 0.4, 0, uit)
    kr = z["kelderrooster_m"]
    for k, (a, c) in enumerate(vl):
        gw.fries(B, st, a, c, fr, z["fries_boogjes"], uit)
        rooster = [(z["kruisvenster"]["x_m"][k], *kr)] if k < 2 else []
        if k < 2 or k > 5:
            gw.plint(B, st, a, c, *d["plint_hoog_m"], gaten=deuren, rooster=rooster)
    for a, c in lis[1:-1]:
        gw.sieranker(B, st, (a + c) / 2, fr - 0.385, uit)
    gw.goot(B, st, x0 + 0.12, x1 - 0.32, goot, uit)
    # het maaiveld loopt op naar de deuren van het hoofdportaal
    L, h = p["helling_m"]
    a, c = lis[-3][1], x1
    q = [st.p(a, 0, uit + L), st.p(c, 0, uit + L), st.p(c, h, uit), st.p(a, h, uit)]
    B.vlak(HARD, q)
    B.vlak(HARD, [st.p(a, 0, uit), st.p(a, 0, uit + L), st.p(a, h, uit)])
    B.vlak(HARD, [st.p(a, h, uit), st.p(c, h, uit), st.p(c, h, 0), st.p(a, h, 0)])


def _portaal(v, u, vens, deur, drempel, banden, soort, tralie=None, plint=None):
    """Drielicht boven een deur, samen in één verdiept veld dat tot de grond doorloopt.

    plint = [onder, boven]: de plint loopt op de smalle stroken naast de deur door tot aan de dagkant."""
    B, st = v.B, v.st
    d0, d1, db = vens["dorpel_m"]
    b, z, h = vens["breedte_m"], vens["geboorte_m"], vens["boog_m"]
    n = v.verdiep(gat(u, b, 0, z, h, 0.13), banden)
    licht = [(u + m, br, za, zb, hb) for m, br, za, zb, hb in vens["lichten_m"]]
    for m, br, za, zb, hb in licht:
        n.opening(gat(m, br, za, zb, hb, 0.14, "glas", STEEN))
    if soort == "venster":
        o0, o1 = vens["onderlicht_m"]
        for m, br, *_ in licht:
            n.opening(gat(m, br, o0, o1, 0, 0.14, "glas", STEEN))
            n.na.append(lambda m=m, br=br: gw.donker(B, n.st, m, br, o0, o1, -0.34))
            n.na.append(lambda m=m, br=br: gw.afzaat(B, n.st, m - br / 2, m + br / 2, o0 - 0.12, o0, 0.13, STEEN))
    else:
        r = dict(deur)
        r.setdefault("oor_m", None)
        gw.deur(n, u + r.get("du_m", 0), r, soort, drempel)

    def na():
        gw.boogring(B, st, u, b, z, h, vens["ring_m"], oor=vens.get("oor_m"))
        gw.waterdorpel(B, n.st, u - db / 2, u + db / 2, d0, d1)
        if plint and soort != "venster" and gw.fijn(B):
            c, e = u + deur.get("du_m", 0), deur["breedte_m"] / 2
            gw.plint(B, n.st, u - b / 2, u + b / 2, *plint, gaten=[(c - e, c + e)])
        for m, br, za, zb, hb in licht:
            gw.donker(B, n.st, m, br, za, zb + hb, -0.34)
            gw.boogring(B, n.st, m, br, zb, hb, 0.11, blokken=gw.DRIE)
            if B.detail >= 2:
                gw.afzaat(B, n.st, m - br / 2, m + br / 2, d1, za, 0.13, STEEN)
                if tralie:
                    gw.tralies(B, gw.verdiept(n.st, 0.05), m, br, za, zb + hb * 0.6, tralie, vens["dwars_m"])
        if B.detail < 2:
            return
        for (m0, b0, za, z0, _), (m1, b1, _, z1, _) in zip(licht, licht[1:]):
            a, c = m0 + b0 / 2, m1 - b1 / 2
            for y0, y1 in ((d1, za + 0.1), (min(z0, z1) - 0.05, max(z0, z1) + 0.10)):
                plaat(B, n.st, STEEN, a, c, y0, y1, 0.016)
            if gw.fijn(B):
                B.staaf(STEEN, n.st.p((a + c) / 2, za + 0.1, 0.0), n.st.p((a + c) / 2, min(z0, z1) - 0.05, 0.0), 0.035, 6)
                if soort == "venster":
                    B.staaf(STEEN, n.st.p((a + c) / 2, vens["onderlicht_m"][0], 0.0), n.st.p((a + c) / 2, vens["onderlicht_m"][1], 0.0), 0.035, 6)
    v.na.append(na)
    return n


def _doorgang(B, st, u, b, z0, z1, diep, d):
    """Het portaal achter een open doorgang: een lege, donkere ruimte met een vloer."""
    p = [(u - b / 2, z0), (u + b / 2, z0), (u + b / 2, z1), (u - b / 2, z1)]
    B.vlak(BAK, [st.p(a, z, d - diep) for a, z in p])
    B.vlak(HARD, [st.p(u - b / 2, z0, 0), st.p(u + b / 2, z0, 0), st.p(u + b / 2, z0, d), st.p(u - b / 2, z0, d)])     # de vloer in de muurdikte
    for (a, z), (c, w), m in zip(p, p[1:] + p[:1], (HARD, BAK, "houtwerk_licht", BAK)):
        B.vlak(m, [st.p(a, z, d), st.p(c, w, d), st.p(c, w, d - diep), st.p(a, z, d - diep)][::1])


def perrongevel(B, d):
    z, s = d["zaal"], d["strook"]
    uit = d["liseen_uit_m"]
    st = Stelsel((0, z["y_m"][1] - uit, 0), ACHTER)    # u = -x
    x0, x1 = z["x_m"]
    goot, fr = d["goot_hoog_m"], d["fries_m"]
    alle = d["banden_hoog_m"]
    banden = [alle[0], alle[1], alle[5]]               # boven de lijst alleen de band onder het fries
    b = z["liseen_m"] / 2
    lis = [(-x1, -x1 + z["hoek_perron_m"])] + [(-_as(d, k) - b, -_as(d, k) + b) for k in range(1, 11)]
    u0, u1 = -x1, -_as(d, 10) + b
    v = Vlak(B, st, u0, u1, 0, goot, banden)
    r = z["perrondeur"]
    vl = _velden(lis)
    gaten = []
    for k, (soort, (a, c)) in enumerate(zip(r["soorten"], vl)):
        u = (a + c) / 2
        q = r | ({"blad_m": r["enkel_blad_m"]} if soort == "enkel" else {})
        gw.deur(v, u, q, soort, d["perron_m"] if soort != "blind" else d["plint_hoog_m"][1])
        _driekoppel(v, u, z["drielicht"])
        if soort != "blind":
            gaten.append((u - r["breedte_m"] / 2, u + r["breedte_m"] / 2))
        if soort == "open" and B.detail >= 1:
            _doorgang(B, st, u, c - a, d["perron_m"] - 0.02, 3.6, r["portaal_diep_m"], -0.23)
    v.maak()
    if B.detail < 1:
        return
    for i, (a, c) in enumerate(lis):
        gw.liseen(B, st, a, c, fr, uit, banden + ([alle[4]] if i == 10 else []), d["voet_hoog_m"])
    B.sdoos(st, BAK, u0, u1, fr, goot - 0.4, 0, uit)
    ws = z["drielicht"]["waterslag_m"]
    for k, (a, c) in enumerate(vl):
        gw.fries(B, st, a, c, fr, z["fries_boogjes"], uit)
        gw.plint(B, st, a, c, *d["plint_hoog_m"], gaten=gaten)
        B.vlak(STEEN, [st.p(a, ws[0], uit), st.p(c, ws[0], uit), st.p(c, ws[1], 0.004), st.p(a, ws[1], 0.004)])
        if r["soorten"][k] in ("dubbel", "open") and B.detail >= 2:
            _stootblokken(B, st, (a + c) / 2, r["breedte_m"], d["perron_m"])
    for a, c in lis[1:-1]:
        gw.sieranker(B, st, (a + c) / 2, fr - 0.48, uit)
    gw.goot(B, st, u0 + 0.32, u1 - 0.1, goot, uit)
    c = d["noordkop"]["stijlconsole_m"]                 # de steen van de console aan de noordgevel loopt hier de hoek om
    gw.tandlijst(B, st, u0, -s["x_m"][0] - 0.75, z["perronlijst"], uit, z["lijst_begin_m"])
    plaat(B, st, STEEN, u0, u0 + z["lijst_begin_m"], c[2], c[3], uit + 0.012)
    for x in z["wandconsole"]["x_m"]:                  # de zuidelijkste staat op de hoekliseen van de strook
        gw.wandconsole(B, st, -gw.op_blad(d["lengte"], x), z["wandconsole"], uit)


def _stootblokken(B, st, u, b, vloer):
    """Getrapte natuurstenen blokken aan weerszijden van de deuren, tegen karren."""
    for s in (-1, 1):
        e = u + s * b / 2
        treden = ((0.0, 0.09, 1.03, 0.10), (0.09, 0.17, 0.93, 0.10), (0.17, 0.25, 0.82, 0.08))
        for a, c, h, uit in treden if gw.fijn(B) else ((0.0, 0.12, 1.03, 0.10), (0.12, 0.25, 0.86, 0.09)):
            B.sdoos(st, HARD, e + s * a, e + s * c, vloer - 0.1, h, 0, uit)


def zaaldak(B, d):
    x0, x1 = d["zaal"]["x_m"]
    n = d["noordkop"]["trapgevel"]
    zadeldak(B, d["zaal"], x0 + d["zuidtop"]["trapgevel"]["dik_m"], x1 - n["dik_m"], 0, n["midden_rug_m"][0])


def zadeldak(B, z, x0, x1, k0=0, k1=0):
    """Het dak van de zaal tussen twee trapgevels (x0, x1), met nok, kam en dakkapellen. k0, k1: zoveel houdt de kam op voor de
    dikkere kroon van een trapgevel."""
    dak = z["dak"]
    y0, zv = dak["voet_m"]
    ym, zn = dak["nok_m"]
    tg = (zn - zv) / (ym - y0)
    y1 = 2 * ym - y0
    dk.dakvlak(B, [(x0, y0, zv), (x1, y0, zv), (x1, ym, zn), (x0, ym, zn)])
    dk.dakvlak(B, [(x1, y1, zv), (x0, y1, zv), (x0, ym, zn), (x1, ym, zn)])
    n0, n1 = dak["nokband_m"]
    dk.nok(B, (x0, ym, zn), (x1, ym, zn), n0, n1, tg)
    dk.kam(B, (x0 + k0, ym, n1), (x1 - k1, ym, n1), *dak["kam_m"])
    k = z["dakkapel"]
    diep = (k["dorpel_m"] - zv) / tg
    for x in dak["kappen_plein_x_m"]:
        dk.spitskapel(B, (x, y0 + diep, k["dorpel_m"]), VOOR, tg, k)
    for x in dak["kappen_perron_x_m"]:
        dk.spitskapel(B, (x, y1 - diep, k["dorpel_m"]), ACHTER, tg, k)


# ---------------------------------------------------------------- D1.5 noordkop

def noordkop(B, d):
    q = d["noordkop"]
    kopgevel(B, d, q, Stelsel((d["zaal"]["x_m"][1], q["hart_m"], 0), RECHTS))     # u = y - hart: links het plein


def kopgevel(B, d, q, st):
    """De eindgevel onder de hoge kap. Het bestelgoederengebouw (D2) heeft dezelfde, met de kijkrichting andersom.

    q: de maten van de kop; st: gevelvlak met de oorsprong op het hart van de gevel."""
    i0 = B.merk()
    half = (d["zaal"]["y_m"][1] - d["zaal"]["y_m"][0]) / 2
    banden = d["banden_hoog_m"][:5]
    l0, l1 = q["lijst_m"]
    uit = d["liseen_uit_m"]
    v = Vlak(B, st, -half, half, 0, l1, banden)
    vb, vz, vh, vr = q["veld_m"]
    hp, terug = q["hoekpenant_m"]                      # tussen de hoekpenanten ligt de gevel een halve steen terug
    hu = q.get("hoekpenant_du_m", 0.0)                 # hart van het teruggelegde vlak naast het hart van de gevel
    m = v.verdiep(gat(hu, 2 * hp, 0, l0, 0, terug), banden)
    mt = m.st
    vens = q["venster"]
    for u, soort in zip(q["velden_m"], q["soorten"]):
        n = m.verdiep(gat(u, vb, 0, vz, vh, uit), banden)
        bij_deur = d["plint_hoog_m"] if q.get("plint_bij_deur") else None
        drempel = d["perron_m"] - (0.02 if soort == "open" else 0.0)     # open: gelijk met _doorgang, net onder de perronvloer
        _portaal(n, u, vens, q["deur"], drempel, banden, soort, plint=bij_deur)
        m.na.append(lambda u=u: gw.boogring(B, mt, u, vb, vz, vh, vr))
        m.na.append(lambda u=u: _aanzetstenen(B, mt, u, vb, vz, q["veld_oor_m"]))
        if soort == "open" and B.detail >= 1:
            _doorgang(B, mt, u, 2.4, d["perron_m"] - 0.02, 3.6, q["portaal_diep_m"], -0.45)
        if soort == "venster":
            def bank(n=n, u=u):
                gw.afzaat(B, n.st, u - 1.02, u + 1.02, *q.get("onderbank_m", (1.10, 1.32)), 0.12)
                gw.plint(B, n.st, u - vb / 2, u + vb / 2, *d["plint_hoog_m"])
            m.na.append(bank)
        elif bij_deur:
            m.na.append(lambda n=n, u=u: gw.plint(B, n.st, u - vb / 2, u + vb / 2, *bij_deur, gaten=[(u - vens["breedte_m"] / 2, u + vens["breedte_m"] / 2)]))
    v.maak()
    # de top
    t = q["trapgevel"]
    k = q["kapboog"]
    i1 = B.merk()
    gw.trapgevel(B, st, 0.0, t, [lambda v: _kapveld(v, q, k)] + [lambda v, u=u: _topvenster(v, t["venster_m"], u) for u in t.get("vensters_du", (0.0,))], 0.0, t["banden_m"])
    i2 = B.merk()
    if B.detail >= 1:
        _kopwerk(B, d, q, st, half)
    y0, (y_onder, y_boven) = d["zaal"]["y_m"][0], q["tot_y_m"]
    _doortrekken(B, i0, i1, y0, y_onder)
    _doortrekken(B, i2, B.merk(), y0, y_onder)
    _pinakel_doortrekken(B, i1, i2, y0, y_boven, q["eindgevel_x_m"], st.n.x)


def _doortrekken(B, i0, i1, y0, y1):
    """Trekt de kant van de hoekpenant aan het plein (op y0) door tot tegen de perrongevel (y1), met alles wat daar om de hoek steekt."""
    for _, p in B.v[i0:i1]:
        for v in p:
            if v.y < y0 + 0.02:
                v.y += y1 - y0


def _pinakel_doortrekken(B, i0, i1, y0, y1, x, naar_hal):
    """Als _doortrekken, voor de trapgevel: die is dikker dan de muur eronder. Het verlengde stuk houdt aan de pleinkant op bij het vlak
    van de eindgevel (x), zodat er niets boven het plein zweeft; op de voorgevels van 959-3213 en 3214 blijft de pinakel ook binnen de muur."""
    kop = [(mat, [Vector((v.x, y0, v.z)) for v in p]) for mat, p in B.v[i0:i1] if all(v.y < y0 + 0.02 for v in p)]
    _doortrekken(B, i0, i1, y0, y1)
    heel, na = B.v[i0:i1], B.v[i1:]
    del B.v[i0:]
    B.v += [(mat, [v.copy() for v in p]) for mat, p in heel]
    B.knip(i0, (0, y0, 0), (0, -1, 0))                     # het stuk boven de zaal, met een nieuwe kop
    B.v += [(mat, p) for mat, p in kop if _oppervlak(p) > 1e-6]
    i = B.merk()
    B.v += heel
    B.knip(i, (0, y0, 0), (0, 1, 0))                       # het verlengde stuk
    rand = x + 0.002 * naar_hal
    for _, p in B.v[i:]:
        for v in p:
            if (v.x - rand) * naar_hal < 0:
                v.x = rand
    B.v[i:] = [(mat, p) for mat, p in B.v[i:] if _oppervlak(p) > 1e-6]
    B.v += na


def _oppervlak(p):
    return sum(((p[i] - p[0]).cross(p[i + 1] - p[0]) for i in range(1, len(p) - 1)), Vector()).length / 2


def _kopwerk(B, d, q, st, half):
    """Lijst, voeten van de lisenen, krulconsoles en pomp van de kopgevel."""
    k, (l0, l1) = q["kapboog"], q["lijst_m"]
    vb = q["veld_m"][0]
    hp, terug = q["hoekpenant_m"]
    hu = q.get("hoekpenant_du_m", 0.0)
    mt = gw.verdiept(st, terug)
    w = k["breedte_m"] / 2 + 0.04
    ku = k.get("du_m", 0.0)
    B.sdoos(st, STEEN, ku - w, ku + w, l0 + 0.08, l1 - 0.03, 0, 0.12)
    B.sdoos(st, STEEN, ku - w, ku + w, l0, l0 + 0.08, 0, 0.07)
    # voeten van de lisenen tussen de velden
    e = [hu - hp] + [s for u in q["velden_m"] for s in (u - vb / 2, u + vb / 2)] + [hu + hp]
    f = d["voet_hoog_m"]
    for a, c in zip(e[::2], e[1::2]):
        gw.liseen(B, mt, a, c, f[1] + 0.02, 0.006, (), f)
    for s in (-1, 1):                                  # de hoekpenanten: een console met een krul draagt de voet van de segmentboog
        a, c = sorted((hu + s * hp, s * half))
        gw.liseen(B, st, a, c, f[1] + 0.02, 0.006, (), f)
        _krulconsole(B, st, s, hp + s * hu, half, terug, q["krulconsole_m"], l0)
    if B.detail >= 2:
        _pomp(B, mt, q["pomp"], d["perron_m"])
        c = q["stijlconsole_m"]                         # hierop staat de geklonken stijl van de hoge kap (C1.1)
        gw.console(B, st, c[0], c[1], c[2], c[3], 0, c[4])


def _aanzetstenen(B, st, u, b, z, r):
    """De natuurstenen aanzet links en rechts onder een boogring. r = (breedte, onder, hoogte boven de geboorte)."""
    if B.detail < 2:
        return
    for s in (-1, 1):
        e = u + s * b / 2
        p = [(e, r[1]), (e + s * r[0], r[1]), (e + s * r[0], z + r[2]), (e, z)]
        B.vlak(STEEN, [st.p(a, y, 0.014) for a, y in (p if s > 0 else p[::-1])])


def _krulconsole(B, st, s, hp, half, diep, r, top):
    """Console boven op een hoekpenant: blokken over de penant en een gekrulde kop die over het teruggelegde vlak steekt."""
    uit, z0, z1 = r
    a, c = sorted((s * hp, s * half))
    plaat(B, st, STEEN, a, c, z0, z1, 0.012)
    if gw.fijn(B):                                     # 959-3214, noordgevel, 15x vergroot
        p = [(0, z0), (0.02, z0 + 0.01), (0.075, z0 + 0.04), (0.085, z0 + 0.08), (0.05, z0 + 0.15), (0.06, z0 + 0.22), (0.11, z0 + 0.26), (0.175, z0 + 0.28), (uit, z0 + 0.38), (uit, top), (0, top)]
    else:
        p = [(0, z0), (0.07, z0 + 0.15), (uit, z0 + 0.33), (uit, top), (0, top)]
    p = [(s * (hp - x), z) for x, z in p]
    if s > 0:
        p = p[::-1]
    B.vlak(STEEN, [st.p(x, z, 0.012) for x, z in p])
    for (xa, za), (xb, zb) in zip(p, p[1:] + p[:1]):
        if not (za == zb == top) and not (abs(xa) == abs(xb) == hp):
            B.vlak(STEEN, [st.p(xa, za, 0.012), st.p(xa, za, -diep), st.p(xb, zb, -diep), st.p(xb, zb, 0.012)])


def _kapveld(v, q, k):
    """Het veld onder de segmentboog van de hoge kap: een rij klimmende nissen, in het midden drie vensters."""
    B, st = v.B, v.st
    b, z, h, r = k["breedte_m"], k["geboorte_m"], k["boog_m"], k["ring_m"]
    m = k.get("du_m", 0.0)                             # hart van de segmentboog naast het hart van de gevel
    n = v.verdiep(gat(m, b, q["trapgevel"]["voet_m"], z, h, 0.06))
    vb, v0, v1 = k["venster_m"]
    for i, (c, nb, kr) in enumerate(k["nissen_m"]):
        for s in ((1,) if i == 0 else (-1, 1)):
            gw.blindnis(m + s * c, nb, n.maat[2] + 0.03, kr, nb * 0.28, 0.085, 0.08, oren={s: 0.11 if i + 1 == len(k["nissen_m"]) else 0.075, -s: 0})(n) if i >= k["vensters"] else _vensternis(n, m + s * c, nb, n.maat[2] + 0.03, kr, nb * 0.28, (vb, v0, v1))

    def na():
        # de boogring met natuurstenen blokken; op de stenen de koppen van de gordingen
        bl = ((0.0, 0.03), (0.085, 0.112), (0.157, 0.201), (0.279, 0.299), (0.376, 0.403), (0.486, 0.514), (0.597, 0.624), (0.701, 0.721), (0.799, 0.843), (0.888, 0.915), (0.97, 1.0))
        gw.boogring(B, st, m, b, z, h, r, blokken=bl)
        R = (b * b / 4 + h * h) / (2 * h)
        for c in k["gordingkoppen_m"]:
            for s in (-1, 1):
                w = math.asin(c / R)
                _gordingkop(B, st, m + s * (R + r * 0.55) * math.sin(w), z + h - R + (R + r * 0.55) * math.cos(w), -s * w)
        # speklagen, alleen op de penanten tussen de nissen
        rand = [(c - nb / 2, c + nb / 2, kr - nb * 0.28) for c, nb, kr in k["nissen_m"]]
        rand.append((rand[-1][1] + 0.12, 0, rand[-1][2]))
        for (_, a, top), (e, _, _) in zip(rand, rand[1:]):
            for za, zb in k["banden_m"]:
                if zb < top + 0.02:
                    for s in (-1, 1):
                        plaat(B, n.st, STEEN, *sorted((m + s * a, m + s * e)), za, zb, 0.012)
    v.na.append(na)


def _gordingkop(B, st, u, z, w):
    """Kop van een stalen I-gording in een natuurstenen blok; w = helling van het dak ter plaatse."""
    if B.detail < 2:
        return
    c, s = math.cos(w), math.sin(w)

    def p(a, y, dd):
        return st.p(u + a * c - y * s, z + a * s + y * c, dd)
    B.vlak(STEEN, [p(-0.20, -0.30, 0.028), p(0.20, -0.30, 0.028), p(0.15, 0.20, 0.028), p(-0.15, 0.20, 0.028)])
    B.vlak("roet", [p(-0.10, -0.2, 0.032), p(0.10, -0.2, 0.032), p(0.10, 0.15, 0.032), p(-0.10, 0.15, 0.032)])
    for a0, a1, y0, y1 in ((-0.055, 0.055, 0.09, 0.115), (-0.055, 0.055, -0.1, -0.075), (-0.012, 0.012, -0.1, 0.1)):
        B.vlak(IJZER, [p(a0, y0, 0.05), p(a1, y0, 0.05), p(a1, y1, 0.05), p(a0, y1, 0.05)])


def _vensternis(v, u, b, z0, kruin, h, r):
    """Nis met een smal venster erin."""
    B, st = v.B, v.st
    vb, v0, v1 = r
    n = v.verdiep(gat(u, b, z0, kruin - h, h, 0.10))
    vh = vb * 0.3
    n.opening(gat(u, vb, v0, v1 - vh, vh, 0.12, "glas", STEEN))

    def na():
        gw.donker(B, n.st, u, vb, v0, v1, -0.3)
        gw.boogring(B, st, u, b, kruin - h, h, 0.085, blokken=gw.DRIE)
        gw.boogring(B, n.st, u, vb, v1 - vh, vh, 0.08, blokken=((0, 1),))
        if B.detail >= 2:
            gw.afzaat(B, n.st, u - vb / 2, u + vb / 2, v0 - 0.18, v0, 0.10, STEEN)
            for s in (-1, 1):
                e = u + s * b / 2
                plaat(B, st, STEEN, *sorted((e, e + s * 0.075)), z0, z0 + 0.16, 0.016)
    v.na.append(na)


def _topvenster(v, r, u=0.0):
    b, z0, z1 = r[:3]
    ring, oor = r[3:5] if len(r) > 3 else (0.16, 0.19)
    bank = r[5:]                                       # onderkant van de schuine bank, breedte en dikte van de dorpel eronder
    h = b * 0.3
    B, st = v.B, v.st
    v.opening(gat(u, b, bank[0] if bank else z0, z1 - h, h, 0.16, "glas", STEEN))

    def na():
        gw.donker(B, st, u, b, z0, z1, -0.3)
        gw.boogring(B, st, u, b, z1 - h, h, ring, blokken=gw.DRIE, oor=(oor, z1 - h - 0.17, z1 - h + 0.10))
        if bank:
            gw.afzaat(B, st, u - b / 2, u + b / 2, bank[0], z0, 0.15, STEEN)
            B.sdoos(st, STEEN, u - bank[1] / 2, u + bank[1] / 2, bank[0] - bank[2], bank[0], 0, 0.06)
        else:
            gw.afzaat(B, st, u - b / 2, u + b / 2, z0 - 0.18, z0, 0.15, STEEN)
    v.na.append(na)


def _pomp(B, st, r, vloer):
    """Pomp of drinkfontein tegen de liseen: een rugplaat met een ronde bekroning, een bak en een gedraaide voet.

    Op 959-3213 en 959-3214 hetzelfde element (12x vergroot nagetekend); RAN F45949 (1895) toont hem bij het bestelgoederengebouw."""
    u = r["du_m"]
    b, z0, z1 = r["rug_m"]
    bb, b0, b1 = r["bak_m"]
    h = 0.175                                          # de bekroning
    zb = z1 - h
    fijn = gw.fijn(B)
    B.sdoos(st, HARD, u - b / 2, u + b / 2, z0, zb, 0, 0.10)
    gw.boogring(B, st, u, b, zb, h - 0.05, 0.05, 0.12, ((0, 1),), mat=HARD)
    B.vlak(HARD, [st.p(a, z, 0.10) for a, z in gw.boogvorm(u, b, zb, zb, h - 0.05, 6)[2:]][::1])
    k = z1 - 0.275                                     # hart van de kraan, in het ronde deel van het paneel
    if not fijn:
        plaat(B, st, IJZER, u - 0.13, u + 0.13, z0 + 0.04, k + 0.04, 0.104)
        B.staaf("uurkoper", st.p(u, k, 0.10), st.p(u, k - 0.02, 0.24), 0.016, 6)
        gw.gestapeld(B, st, HARD, u - bb / 2, u + bb / 2, 0.02, 0.42, [(-0.14, b0), (-0.03, b0 + 0.1), (0, b1 - 0.05), (0, b1)])
        voet = [(0.15, 0), (0.15, .06), (0.07, .12), (0.1, .2), (0.07, .28), (0.12, b0 - vloer)]
    else:
        schouder = [(math.cos(w), math.sin(w)) for w in (math.pi / 2 * i / 3 for i in range(4))]
        rand = [(0.13, z0 + 0.04)] + [(0.085 + 0.045 * c, k - 0.05 + 0.045 * s) for c, s in schouder]
        rand += [(0.062 * c, k + 0.04 + 0.062 * s) for c, s in schouder]
        rand += [(-a, z) for a, z in rand[-2::-1]]
        B.vlak(IJZER, [st.p(u + a, z, 0.104) for a, z in rand])
        B.staaf("uurkoper", st.p(u, k, 0.10), st.p(u, k, 0.20), 0.018, 8)
        B.staaf("uurkoper", st.p(u, k, 0.20), st.p(u, k - 0.05, 0.225), 0.014, 8)
        for s in (-1, 1):                              # de krullen naast de bekroning
            e = u + s * (b / 2 + 0.03)
            B.staaf(HARD, st.p(e, zb + 0.005, 0.02), st.p(e, zb + 0.005, 0.13), 0.034, 10)
            B.vlak(HARD, [st.p(e + 0.034 * math.cos(w), zb + 0.005 + 0.034 * math.sin(w), 0.13) for w in (math.pi / 5 * i for i in range(10))])
        m = bb / 2
        c = st.p(u, 0, 0.22)
        bak = [(0.09, b0), (m - 0.10, b0 + 0.03), (m - 0.035, b0 + 0.09), (m - 0.025, b1 - 0.115), (m - 0.05, b1 - 0.10), (m, b1 - 0.07), (m, b1),
               (m - 0.04, b1), (m - 0.09, b1 - 0.09), (0.001, b1 - 0.11)]
        for (ra, za), (rb, zb_) in zip(bak, bak[1:]):
            B.ring(HARD, c.x, c.y, ra, za, rb, zb_, 20)
        voet = [(0.155, 0), (0.155, .04), (0.115, .06), (0.135, .11), (0.10, .15), (0.13, .20), (0.12, .24), (0.078, .27), (0.078, b0 - vloer)]
    c = st.p(u, 0, 0.22)
    for (ra, za), (rb, z_) in zip(voet, voet[1:]):
        B.ring(HARD, c.x, c.y, ra, vloer + za, rb, vloer + z_, 16 if fijn else 8)


# ---------------------------------------------------------------- D1.4 zuidkop

def zuidtop(B, d):
    q = d["zuidtop"]
    x, h = d["zaal"]["x_m"][0], d["noordkop"]["hart_m"]
    st = Stelsel((x, h, 0), LINKS)                     # u = hart - y: links het perron
    t = q["trapgevel"]
    onder = q["lijst_m"][1]
    nis = []
    for i, (c, b, kr) in enumerate(t["nissen_m"]):
        for s in (-1, 1):
            oren = gw.oorstenen(t["nissen_m"], s)[i]
            if i == t["venster_nis"]:
                nis.append(lambda v, s=s, c=c, b=b, kr=kr, oren=oren: _raamnis(v, s * c, b, onder, kr, b * 0.3, t["venster_m"], oren))
            else:
                nis.append(gw.blindnis(s * c, b, onder, kr, b * 0.3, oren=oren))
    gw.trapgevel(B, st, 0.0, t, nis, 0.0, t["banden_m"])
    a, c, w = q["lijst_m"]
    if B.detail >= 1:
        B.sdoos(st, STEEN, -w, w, a + 0.07, c - 0.02, 0, 0.11)
        B.sdoos(st, STEEN, -w, w, a, a + 0.07, 0, 0.06)
    for u, z in t["ankers_m"]:
        for s in (-1, 1):
            gw.sieranker(B, st, s * u, z, 0)
    # het schoorsteenkanaal in het midden, dat buiten de gevel uitsteekt
    r = q["schoorsteen"]
    d0, d1 = x - r["x_m"][1], x - r["x_m"][0]
    k0, k1 = r["kap_m"]
    b = r["half_m"]
    if B.detail < 1:
        gw.pinakel(B, st, -b, b, r["voet_m"], k0, k1, d0, d1)
        return
    # onder vierkant, boven het blok met de driehoekige aanzetten achtkant
    afk, (b0, b1, hoog) = r["afschuining_m"], r["blok_m"]
    gw.gestapeld(B, st, BAK, -b, b, d0, d1, [(0, r["voet_m"]), (0, b0)])
    gw.afschuiningsblok(B, st, STEEN, -b, b, d0, d1, afk, b0, b1, hoog)
    s0, s1 = r["band_boven_m"]
    for mat, za, zb in ((BAK, b1, s0), (STEEN, s0, s1), (BAK, s1, k0)):
        gw.achtkant(B, st, mat, -b, b, d0, d1, afk, [(0, za), (0, zb)], deksel=False)
    h = k1 - k0
    gw.achtkant(B, st, STEEN, -b, b, d0, d1, afk, [(0.0, k0), (0.05, k0 + h * 0.05), (0.05, k0 + h * 0.18), (0.022, k0 + h * 0.34), (-0.004, k0 + h * 0.6), (-0.004, k0 + h * 0.8), (0.03, k0 + h * 0.86), (0.03, k1)]
                if gw.fijn(B) else [(0.045, k0), (0.045, k0 + h * 0.18), (0.0, k0 + h * 0.7), (0.03, k1)])
    for za, zb in r["banden_m"]:
        B.sdoos(st, STEEN, -b - 0.012, b + 0.012, za, zb, d0 - 0.012, d1 + 0.012, rug=True)


def _raamnis(v, u, b, z0, kruin, h, r, oren, ring=0.10, oor_z=(-0.11, 0.09), lijst=None, dorpel=None, bank=0):
    """Blindnis met een smal, recht gesloten venster en een schuine bank; bank = hoogte van de bank onder in de nis.

    lijst = [breedte, onder, boven, hoek]: een natuurstenen omlijsting met afgeschuinde bovenhoeken in plaats van een latei;
    dorpel = [onder, boven] van de waterlijst over de hele nis."""
    B, st = v.B, v.st
    vb, v0, v1 = r
    n = v.verdiep(gat(u, b, z0, kruin - h, h, 0.12))
    n.opening(gat(u, vb, v0, v1, 0, 0.1, "glas", HOUT))

    def na():
        gw.donker(B, n.st, u, vb, v0, v1, -0.3)
        gw.boogring(B, st, u, b, kruin - h, h, ring, blokken=gw.DRIE)
        if lijst:
            _omlijsting(B, n.st, u, vb, v0, v1, *lijst)
        else:
            B.sdoos(n.st, STEEN, u - b / 2, u + b / 2, v1, v1 + 0.14, 0, 0.02)
        if dorpel:
            B.sdoos(n.st, STEEN, u - b / 2, u + b / 2, *dorpel, 0, 0.07)
        if B.detail < 2:
            return
        if bank:
            gw.afzaat(B, st, u - b / 2, u + b / 2, z0, z0 + bank, 0.116, STEEN)
        if not lijst:
            gw.afzaat(B, n.st, u - vb / 2, u + vb / 2, v0 - 0.2, v0, 0.08, STEEN)
        for a, c, za, zb in ((u - vb / 2, u - vb / 2 + 0.05, v0, v1), (u + vb / 2 - 0.05, u + vb / 2, v0, v1), (u - vb / 2, u + vb / 2, v1 - 0.05, v1)):
            B.sdoos(n.st, HOUT, a, c, za, zb, -0.1, -0.05)
        for s in (-1, 1):
            e = u + s * b / 2
            plaat(B, st, STEEN, *sorted((e, e + s * 0.075)), z0, z0 + 0.16, 0.016)
            if oren[s]:
                plaat(B, st, STEEN, *sorted((e, e + s * oren[s])), kruin - h + oor_z[0], kruin - h + oor_z[1], 0.016)
    v.na.append(na)


def _omlijsting(B, st, u, b, z0, z1, w, onder, boven, hoek, uit=0.03):
    """Natuurstenen rand om een smal venster, met twee afgeschuinde bovenhoeken (959-3213, noordgevel, 8x vergroot)."""
    p, q = b / 2, w / 2
    buiten = [(-q, onder), (q, onder), (q, boven - hoek), (q - hoek, boven), (hoek - q, boven), (-q, boven - hoek)]
    binnen = [(-p, z0), (p, z0), (p, z1), (p, z1), (-p, z1), (-p, z1)]
    for i in range(6):
        j = (i + 1) % 6
        v = [buiten[i], buiten[j], binnen[j]] + ([binnen[i]] if binnen[i] != binnen[j] else [])
        B.vlak(STEEN, [st.p(u + x, z, uit) for x, z in v])
        B.vlak(STEEN, [st.p(u + x, z, e) for (x, z), e in ((buiten[i], 0), (buiten[j], 0), (buiten[j], uit), (buiten[i], uit))])


def strook(B, d):
    s = d["strook"]
    uit = d["liseen_uit_m"]
    x0, x1 = s["x_m"]
    y0, y1 = d["zaal"]["y_m"]
    banden = d["banden_laag_m"]
    goot = d["goot_laag_m"]
    voet, pl = d["voet_laag_m"], d["plint_laag_m"]
    st = Stelsel((x0 + uit, 0, 0), LINKS)              # u = -y
    lis = sorted((-b, -a) for a, b in s["lisenen_m"])
    # de vier vensters; het veld aan het perron ligt onder een ontlastingsboog
    h = s["perronhoek"]
    hoek = -h["paal_m"][1]                             # grens tussen het hoge en het lage deel
    v = Vlak(B, st, hoek, -y0, 0, goot, banden)
    for y in s["vensters_m"][:-1]:
        gw.kruisvenster(v, -y, s["venster"])
    v.maak()
    _perronhoek(B, d, st, s, h, banden)
    if B.detail >= 1:
        for a, c in lis[1:]:
            gw.liseen(B, st, a, c, s["veld_boven_m"], uit, banden, voet, tuple(s["groef_m"]))
        B.sdoos(st, BAK, hoek, -y0, s["veld_boven_m"], goot - 0.4, 0, uit)
        for a, c in _velden(lis):
            gw.plint(B, st, a, c, *pl, rooster=[((a + c) / 2, *s["kelderrooster_m"])])
        gw.goot(B, st, hoek + 0.44, -y0 - 0.15, goot, uit)
    # het lessenaarsdak tegen de muur van de zaal
    z0, z1 = s["dak_m"]
    # de hoek aan het perron heeft een eigen dakvlak dat met de schuine deklijst mee klimt; een zinken kilgoot loopt van de
    # penant in de zuidgevel schuin naar de hoek bij de zaal (809779)
    xg, yh = x0 + 0.26, y1 - 0.3
    (ya, za), (yb, zb) = h["omtrek_m"][1:3]
    yk = yh - (z1 - z0) * (ya - yb) / (za - zb)
    dk.dakvlak(B, [(xg, y0 + 0.3, z0), (x1, y0 + 0.3, z1), (x1, yh, z1), (xg, yk, z0)])
    dk.dakvlak(B, [(xg, yk, z0), (x1, yh, z1), (xg, yh, z1)])
    if B.detail >= 1:
        e = Vector((x1 - xg, yh - yk, 0)).normalized()
        n = Vector((-e.y, e.x, 0))
        kil = [Vector((xg, yk, z0 + dk.LICHT)), Vector((x1, yh, z1 + dk.LICHT))]
        tn = (z1 - z0) / (yh - yk) * n.y                # stijging dwars op de goot, in het hoekvlak
        tw = (z1 - z0) / (x1 - xg) * -n.x               # en in het lessenaarsdak
        for a, c, mat in ((0, 0.13, LOOD), (0.13, 0.20, ZINK)):
            for k, t in ((n, tn), (-n, tw)):
                dk.dakvlak(B, [p + k * r + Vector((0, 0, t * r + (0.02 if mat == ZINK else 0))) for p, r in ((kil[0], a), (kil[1], a), (kil[1], c), (kil[0], c))], mat)
    if B.detail >= 1:
        zt = Stelsel((x1, 0, 0), LINKS)
        B.sdoos(zt, LOOD, -y1 + 0.3, -y0 - 0.3, z1 - 0.04, z1 + 0.13, 0, 0.05)     # loodslab
    _pleingevel_strook(B, d, s)
    _borstwering(B, d, s)


def _perronhoek(B, d, st, s, h, banden):
    """Het hoge veld aan het perron: grote boog, klimmende deklijst en de koppen van twee gordingen."""
    uit = d["liseen_uit_m"]
    yh, b, z, hb, ring = h["boog_m"]
    vl = gw.verdiept(st, -uit)                         # de voorkant ligt gelijk met de lisenen
    om = [(-y, zz) for y, zz in h["omtrek_m"]]
    u0, u1 = om[0][0], om[-1][0]
    top = om[0][1]
    # de omtrek in twee bolle stukken: het schuine deel en alles eronder
    stuk = [[(u0, 0), (u1, 0), (u1, om[-1][1]), (u0, om[-1][1])], [(u0, om[-1][1]), (om[2][0], om[2][1]), om[1], (u0, top)]]
    banden = banden[:3] + [h["band_m"], d["banden_hoog_m"][4]]     # de hoge band loopt van de perrongevel de hoek om
    # het veld in de boog is onderaan breder dan de boog: ertussen zit een band met geprofileerde aanzetstenen
    (za, zb), bv = banden[2], h["veld_m"]
    i0 = B.merk()
    for z0, z1, bb, zg, hh, om_ in ((0, za, bv, za, 0, None), (zb, top, b, z, hb, stuk)):
        v = Vlak(B, vl, u0, u1, z0, z1, banden, om_)
        v.opening(gat(-yh, bb, z0, zg, hh, uit))
        v.maak()
    B.v[i0:] = [f for f in B.v[i0:] if not any(all(abs(p.z - q) < 1e-4 for p in f[1]) for q in (za, zb))]
    prof = [(bv, za), (bv - 0.03, za + 0.06), (b + 0.05, za + 0.10), (b, za + 0.14), (b, zb)]
    for t, e in ((-1, u0), (1, u1)):
        for (b0, y0), (b1, y1) in zip(prof, prof[1:]):
            p, q = (-yh + t * b0 / 2, y0), (-yh + t * b1 / 2, y1)
            w = [vl.p(e, y0, gw.VLAK_BIJ), vl.p(*p, gw.VLAK_BIJ), vl.p(*q, gw.VLAK_BIJ), vl.p(e, y1, gw.VLAK_BIJ)]
            r = [vl.p(*p, gw.VLAK_BIJ), vl.p(*p, -uit), vl.p(*q, -uit), vl.p(*q, gw.VLAK_BIJ)]
            B.vlak(STEEN, w if t < 0 else w[::-1])
            B.vlak(STEEN, r if t < 0 else r[::-1])
    n = Vlak(B, gw.verdiept(vl, uit), -yh - bv / 2, -yh + bv / 2, 0, z + hb, banden)
    gw.kruisvenster(n, -s["vensters_m"][-1], s["venster"])
    n.maak()
    if B.detail < 1:
        return
    gw.boogring(B, vl, -yh, b, z, hb, ring, blokken=((0, 0.06), (0.2, 0.28), (0.44, 0.6), (0.72, 0.8), (0.94, 1.0)))
    plaat(B, vl, STEEN, -yh + b / 2, -yh + b / 2 + 0.2, 3.62, 4.05, 0.018)
    z0, zv, z1, bz, bp = h["hoekblok_m"]               # om de gordingkop: het onderste blok loopt door tot de aanzet van de boog
    vp = Stelsel((0, -u0, 0), ACHTER)
    x0 = s["x_m"][0]
    for za, zb, e in ((z0, zv - 0.006, -yh - b / 2), (zv + 0.006, z1, u0 + bz)):
        plaat(B, vl, STEEN, u0 - 0.016, e, za, zb, 0.016)
        plaat(B, vp, STEEN, -x0 - bp, -x0 + 0.016, za, zb, 0.016)
    recht, schuin = h["deklijst_m"]
    gw.deklijst(B, vl, om[2], om[1], schuin, -0.3, 0.07)
    B.sdoos(vl, STEEN, u0, om[1][0], top - recht, top, -0.3, 0.07, rug=True)
    B.sdoos(vl, STEEN, om[2][0], u1, om[2][1] - recht, om[2][1], -0.3, 0.07, rug=True)
    B.vlak(BAK, [vl.p(u1, 4.6, -0.3), vl.p(u0, 4.6, -0.3), vl.p(u0, top, -0.3), vl.p(*om[1], -0.3), vl.p(*om[2], -0.3), vl.p(u1, om[2][1], -0.3)])
    a, c, k, t = h["paal_m"]
    gw.pinakel(B, vl, -c, -a, d["goot_laag_m"] - 0.3, k, t, -0.3, 0)
    f = d["voet_laag_m"]
    gw.liseen(B, vl, u0, u0 + 0.73, f[1] + 0.02, 0.006, (), f)
    if gw.fijn(B):
        m, (gb, g0, _) = u0 + 0.365, s["groef_m"]
        B.sdoos(vl, "roet", m - gb / 2, m + gb / 2, g0, 3.45, 0, 0.003)
        plaat(B, vl, STEEN, m - 0.16, m + 0.16, g0 - 0.02, g0 + 0.18, 0.016)
    for y, zz in h["gordingkoppen_m"]:
        _gordingkop(B, vl, -y, zz, 0.12)


def _pleingevel_strook(B, d, s):
    """De kop van de strook aan het plein: een penant met kap, een klimmende deklijst en een grote blinde boog."""
    p = s["pleingevel"]
    uit = d["liseen_uit_m"]
    x0, x1 = s["x_m"]
    st = Stelsel((0, d["zaal"]["y_m"][0] + uit, 0), VOOR)
    a, c, zs, k, t = p["paal_m"]
    (xa, za), (xb, zb) = p["schuin_m"]
    banden = d["banden_laag_m"][:3] + [[4.25, 4.46], [5.27, 5.47]]
    x2 = x1 + uit                                      # tot tegen de wand van de pakketpost
    v = Vlak(B, st, x0, x2, 0, zb, banden, [[(x0, 0), (x2, 0), (x2, za), (x0, za)], [(xa, za), (x2, za), (x2, zb), (xb, zb)]])
    u, b, z0, z, h, ring = p["nis_m"]
    v.opening(gat(u, b, z0, z, h, 0.12, BAK))
    v.maak()
    if B.detail < 1:
        return
    vb = gw.verdiept(st, 0.12)
    for ba, bb in banden:                              # de speklagen lopen door in de nis
        if z0 < ba and bb < z:
            plaat(B, vb, STEEN, u - b / 2, u + b / 2, ba, bb, gw.VLAK_BIJ)
    gw.boogring(B, st, u, b, z, h, ring, oor=p["nis_oor_m"])
    gw.afzaat(B, st, u - b / 2, u + b / 2, z0, z0 + 0.20, 0.116)
    gw.liseen(B, st, a, c, zs, uit, banden, d["voet_laag_m"], (s["groef_m"][0], s["groef_m"][1], zs))
    gw.plint(B, st, c, x1, *d["plint_laag_m"])
    gw.pinakel(B, st, a, c, zs, k, t, -0.3, uit)
    B.sdoos(st, BAK, a, c, d["goot_laag_m"] - 0.4, zs, -0.3, 0, rug=True)     # de penant achter de liseen, boven de goot
    B.sdoos(st, STEEN, c, xa, za - 0.17, za, -0.3, 0.07, rug=True)
    gw.deklijst(B, st, (xa, za), (xb, zb), 0.15, -0.3, 0.07)
    B.vlak(BAK, [st.p(x1, 4.6, -0.3), st.p(x0, 4.6, -0.3), st.p(x0, za, -0.3), st.p(xa, za, -0.3), st.p(xb, zb, -0.3)])


def _borstwering(B, d, s):
    """De perrongevel van de strook: hoger dan het dak erachter, met zes blinde boogjes en een fontein."""
    uit = d["liseen_uit_m"]
    x0, x1 = s["x_m"]
    st = Stelsel((0, d["zaal"]["y_m"][1] - uit, 0), ACHTER)
    r = s["borstwering"]
    t0, t1 = r["top_m"]
    u0, u1 = -_as(d, 10) + d["zaal"]["liseen_m"] / 2, -x0
    e = u1 - 0.75                                      # de hoekliseen aan de zuidkant
    alle = d["banden_hoog_m"]
    lijst = [z for x, z in d["zaal"]["perronlijst"]["profiel_m"] if x > -0.01]      # hier komt de lijst gelijk met de lisenen
    onder = Vlak(B, st, u0, u1, 0, lijst[0], alle[:2])
    f = s["fontein"]
    fb, (f0, fz, f1), (r0, r1) = f["breedte_m"], f["hoogten_m"], f["stralen_m"]
    onder.opening(gat(-f["x_m"], 2 * r0, fz - 0.12, fz, r0 - 0.002, 0.22, STEEN, STEEN))
    onder.maak()
    vl = gw.verdiept(st, -uit)
    boven = Vlak(B, vl, u0, u1, lijst[0], t0, [alle[4]])
    a, w, n, b, z0, kr = r["boogjes_m"]
    for k in range(n):
        gw.blindnis(-(a + w * k), b, z0, kr, 0.09, 0.10)(boven)
    boven.maak()
    # achterkant en deklijst
    B.vlak(BAK, [vl.p(u1, 4.6, -0.3), vl.p(u0 - 0.4, 4.6, -0.3), vl.p(u0 - 0.4, t0, -0.3), vl.p(u1, t0, -0.3)])
    if B.detail < 1:
        return
    B.sdoos(vl, STEEN, u0, u1 + 0.07, t0, t0 + 0.1, -0.34, 0.08, rug=True)
    B.hex(STEEN, [vl.p(u0, t0 + 0.1, -0.34), vl.p(u1 + 0.05, t0 + 0.1, -0.34), vl.p(u1 - 0.2, t1, -0.24), vl.p(u0, t1, -0.24)],
          [vl.p(u0, t0 + 0.1, 0.06), vl.p(u1 + 0.05, t0 + 0.1, 0.06), vl.p(u1 - 0.2, t1, -0.04), vl.p(u0, t1, -0.04)])
    gw.liseen(B, st, e, u1, lijst[0], uit, d["banden_laag_m"][:3], d["voet_laag_m"])
    m = -f["x_m"]
    gw.plint(B, st, u0, e, *d["plint_hoog_m"], gaten=[(m - r1, m + r1)])
    if B.detail >= 2:
        _fontein(B, st, m, fb, f0, fz, f1, r0, r1)


def _fontein(B, st, u, b, z0, z, z1, r0, r1):
    """Wandfontein: een halfronde nis in een natuurstenen omlijsting met twee ronde gaten, en een bak op een voet."""
    n = 14 if gw.fijn(B) else 8
    e = 0.05
    bg = [(-math.cos(math.pi * i / n), math.sin(math.pi * i / n)) for i in range(n + 1)]
    for (c0, s0), (c1, s1) in zip(bg, bg[1:]):
        # de boogband steekt voor het blok uit
        B.vlak(STEEN, [st.p(u + r0 * c0, z + r0 * s0, e + 0.03), st.p(u + r0 * c1, z + r0 * s1, e + 0.03), st.p(u + r1 * c1, z + r1 * s1, e + 0.03), st.p(u + r1 * c0, z + r1 * s0, e + 0.03)])
        B.vlak(STEEN, [st.p(u + r0 * c0, z + r0 * s0, e + 0.03), st.p(u + r0 * c0, z + r0 * s0, -0.02), st.p(u + r0 * c1, z + r0 * s1, -0.02), st.p(u + r0 * c1, z + r0 * s1, e + 0.03)])
        B.vlak(STEEN, [st.p(u + r1 * c0, z + r1 * s0, e), st.p(u + r1 * c0, z + r1 * s0, e + 0.03), st.p(u + r1 * c1, z + r1 * s1, e + 0.03), st.p(u + r1 * c1, z + r1 * s1, e)][::-1])
        # het blok erboven, tot de rechte bovenkant
        B.vlak(STEEN, [st.p(u + r1 * c0, z + r1 * s0, e), st.p(u + r1 * c1, z + r1 * s1, e), st.p(u + r1 * c1, z1, e), st.p(u + r1 * c0, z1, e)])
    for s in (-1, 1):
        plaat(B, st, STEEN, *sorted((u + s * r1, u + s * b / 2)), z, z1, e)
        B.vlak("roet", [st.p(u + s * 0.49 + 0.08 * math.cos(math.pi * k / 5), z1 - 0.17 + 0.08 * math.sin(math.pi * k / 5), e + 0.006) for k in range(10)])
        B.sdoos(st, STEEN, *sorted((u + s * r0, u + s * (r0 + 0.1))), z0, z, 0, e + 0.03)
    B.sdoos(st, STEEN, u - b / 2, u + b / 2, z1, z1 + 0.02, 0, e + 0.02)
    for a, c in ((u - b / 2, 1), (u + b / 2, -1)):
        w = [st.p(a, z, 0), st.p(a, z, e), st.p(a, z1, e), st.p(a, z1, 0)]
        B.vlak(STEEN, w if c > 0 else w[::-1])
    # bak, treden en voet
    gw.gestapeld(B, st, HARD, u - r0 - 0.02, u + r0 + 0.02, -0.1, 0.24, [(-0.04, z - 0.24), (0.0, z - 0.18), (0.0, z - 0.12), (0.03, z - 0.1), (0.03, z - 0.06)])
    gw.gestapeld(B, st, HARD, u - 0.3, u + 0.3, -0.05, 0.16, [(0.06, z0), (0.06, z0 + 0.1), (0.0, z0 + 0.14), (0.0, z - 0.24)])
    B.staaf("uurkoper", st.p(u, z + 0.2, -0.2), st.p(u, z + 0.17, -0.06), 0.016, 6)


# ---------------------------------------------------------------- D1.2 pakketpost

def pakketpost(B, d):
    p = d["pakketpost"]
    x0, x1 = p["x_m"]
    y0, y1 = p["y_m"], d["zaal"]["y_m"][0]
    uit = d["liseen_uit_m"]
    banden, goot, fr, voet = d["banden_hoog_m"], d["goot_hoog_m"], d["fries_m"], d["voet_hoog_m"]
    t, m = p["trapgevel"], p["hart_m"]
    a, c, w = p["lijst_m"]
    # de kop aan het plein
    st = Stelsel((0, y0 + uit, 0), VOOR)
    v = Vlak(B, st, x0, x1, 0, c, banden)
    for r in p["venster"]:
        for u in r["x_m"]:
            _pakketvenster(v, u, r, banden)
    v.maak()
    gw.trapgevel(B, st, m, t, [gw.blindnis(m + s * q, b, t["voet_m"] + 0.02, kr, b * 0.25, oren=o, oor_z=(-0.06, 0.12)) for s in (-1, 1) for (q, b, kr), o in zip(t["nissen_m"], gw.oorstenen(t["nissen_m"], s, 0.09))]
                 + [lambda v: _luiknis(v, m, t)], uit, t["banden_m"])
    if B.detail >= 1:
        lis = [tuple(q) for q in p["lisenen_m"]]
        for q in lis:
            gw.liseen(B, st, *q, fr, uit, banden, voet)
        B.sdoos(st, BAK, x0, x1, fr, c, 0, uit)
        for (e, f), n in zip(_velden(lis), p["fries_boogjes"]):
            gw.fries(B, st, e, f, fr, n, uit)
            gw.plint(B, st, e, f, *d["plint_hoog_m"], rooster=[((e + f) / 2 + 0.03, *d["zaal"]["kelderrooster_m"])])
        B.sdoos(st, STEEN, m - w, m + w, a + 0.07, c - 0.02, 0, uit + 0.11)
        B.sdoos(st, STEEN, m - w, m + w, a, a + 0.07, 0, uit + 0.06)
        for q, z in t["ankers_m"]:
            for s in (-1, 1):
                gw.sieranker(B, st, m + s * q, z, uit)
        gw.rozet(B, st, m, *t["rozet_m"], uit)
    # de zijgevels: links (zuid) met twee poorten, rechts (noord) gesloten
    for x, n, teken in ((x0, LINKS, -1), (x1, RECHTS, 1)):
        zs = Stelsel((x - teken * uit, 0, 0), n)
        lis = sorted((min(teken * e, teken * f), max(teken * e, teken * f)) for e, f in p["lisenen_zij_m"])
        u0, u1 = lis[0][0], lis[-1][1]
        w0, w1 = (u0 - uit, u1) if teken < 0 else (u0, u1 + uit)     # de wand loopt door tot de wand van de zaal
        v = Vlak(B, zs, w0, w1, 0, goot, banden)
        gaten = []
        if teken < 0:
            q = p["poort"]
            for y in q["y_m"]:
                _portaal(v, -y, q["venster"], q["deur"], q["drempel_m"], banden, "planken", 2)
                gaten.append((-y - q["venster"]["breedte_m"] / 2, -y + q["venster"]["breedte_m"] / 2))
        v.maak()
        if B.detail < 1:
            continue
        for q in lis:
            gw.liseen(B, zs, *q, fr, uit, banden, voet)
        B.sdoos(zs, BAK, u0, u1, fr, goot - 0.4, 0, uit)
        for e, f in _velden(lis):
            gw.fries(B, zs, e, f, fr, d["zaal"]["fries_boogjes"], uit)
            gw.plint(B, zs, e, f, *d["plint_hoog_m"], gaten=gaten)
        gw.sieranker(B, zs, sum(lis[1]) / 2, fr - 0.39, uit)
        gw.goot(B, zs, u0 + (0.2 if teken > 0 else 0), u1 - (0.2 if teken < 0 else 0), goot, uit)     # begint 0,20 m achter de kopgevel
    # het dak loopt door tot in het dakvlak van de zaal
    dak, zd = p["dak"], d["zaal"]["dak"]
    e, zv = dak["voet_m"]
    zn = dak["nok_m"]
    ya = y0 + t["dik_m"]
    tz = (zd["nok_m"][1] - zd["voet_m"][1]) / (zd["nok_m"][0] - zd["voet_m"][0])
    yn = zd["voet_m"][0] + (zn - zd["voet_m"][1]) / tz
    yv = zd["voet_m"][0] + (zv - zd["voet_m"][1]) / tz
    dk.dakvlak(B, [(x0 + e, ya, zv), (m, ya, zn), (m, yn, zn), (x0 + e, yv, zv)])
    dk.dakvlak(B, [(x1 - e, ya, zv), (m, ya, zn), (m, yn, zn), (x1 - e, yv, zv)])
    tg = (zn - zv) / (m - x0 - e)
    n0, n1 = dak["nokband_m"]
    dk.nok(B, (m, ya, zn), (m, yn + 0.1, zn), n0, n1, tg)
    dk.kam(B, (m, ya + 0.05, n1), (m, yn + 0.1, n1), *dak["kam_m"])
    if B.detail >= 2:                                  # loden kilgoten
        for x in (x0 + e, x1 - e):
            p0, p1 = Vector((x, yv, zv + 0.03)), Vector((m, yn, zn + 0.03))
            q = Vector((0, -0.16, 0))
            dk.dakvlak(B, [p0 + q, p1 + q, p1 - q * 0.3 + Vector((0, 0, 0.05 * tz)), p0 - q * 0.3 + Vector((0, 0, 0.05 * tz))], LOOD)


def _pakketvenster(v, u, r, banden):
    """Venster met diefijzers in de bovenhelft van een hoog veld; onder de dorpel is het veld dichtgemetseld."""
    B, st = v.B, v.st
    b, z, h = r["breedte_m"], r["geboorte_m"], r["boog_m"]
    b0, b1 = r["bank_m"]
    d0, d1, db = r["dorpel_m"]
    k0, k1 = r["kozijn_m"]
    n = v.verdiep(gat(u, b, b0, z, h, 0.12), [q for q in banden if q[1] < d0 or q[0] > d1 and q[1] < k0])
    kb = b - 0.22
    n.opening(gat(u, kb, k0, k1, 0, 0.08, "glas", HOUT))

    def na():
        gw.boogring(B, st, u, b, z, h, r["ring_m"], blokken=gw.BLOKKEN if b > 1.3 else ((0, 0.05), (0.4, 0.6), (0.95, 1.0)))
        gw.waterdorpel(B, n.st, u - db / 2, u + db / 2, d0, d1 + 0.05)
        gw.donker(B, n.st, u, kb, k0, k1, -0.3)
        gw.afzaat(B, st, u - b / 2, u + b / 2, b0, b1, 0.116)
        B.sdoos(n.st, STEEN, u - b / 2, u + b / 2, k1, k1 + 0.13, 0, 0.03)
        if B.detail < 2:
            return
        kt = 0.06
        stijlen = [u - kb / 2 + kt / 2, u + kb / 2 - kt / 2] + ([u] if r["ramen"] == 2 else [])
        for x in stijlen:
            B.sdoos(n.st, HOUT, x - kt / 2, x + kt / 2, k0, k1, -0.08, 0.0)
        for y0, y1 in ((k0, k0 + kt), (k1 - kt, k1)):
            B.sdoos(n.st, HOUT, u - kb / 2, u + kb / 2, y0, y1, -0.08, 0.0)
        s = gw.verdiept(n.st, -0.04)
        per = r["staven"] // r["ramen"]
        for i in range(r["ramen"]):
            w = kb / r["ramen"]
            m = u - kb / 2 + (i + 0.5) * w
            gw.tralies(B, s, m, w * 0.86, k0 + 0.04, k1 - 0.04, per, [k0 + 0.2, (k0 + k1) / 2, k1 - 0.3])
    v.na.append(na)


def _luiknis(v, m, t):
    """De hoge middennis van de topgevel: een venster met vier ruiten boven een hijsluik met twee gehengen."""
    B, st = v.B, v.st
    b, z0, kr = t["midden_nis_m"]
    h = b * 0.25
    n = v.verdiep(gat(m, b, z0, kr - h, h, 0.14))
    rb, r0, r1 = t["midden_raam_m"]
    lb, l0, l1 = t["midden_luik_m"]
    n.opening(gat(m, rb, r0, r1, 0, 0.06, "glas", HOUT))
    n.opening(gat(m, lb, l0, l1, 0, 0.05, DEUR, HOUT))

    def na():
        gw.donker(B, n.st, m, rb, r0, r1, -0.3)
        gw.boogring(B, st, m, b, kr - h, h, 0.13, blokken=gw.DRIE, oor=(t.get("midden_oor_m", 0.18), kr - h - 0.07, kr - h + 0.19))
        if B.detail < 2:
            return
        if "midden_bank_m" in t:                        # een bank onder in de nis, een gesloten veld, en een waterlijst met afzaat onder het luik
            y0, y1, y2 = t["midden_bank_m"]
            gw.afzaat(B, st, m - b / 2, m + b / 2, z0, y0, 0.136, STEEN)
            B.sdoos(n.st, STEEN, m - b / 2, m + b / 2, y1, y2, 0, 0.13)
            gw.afzaat(B, st, m - b / 2, m + b / 2, y2, l0, 0.136)
        else:
            gw.afzaat(B, st, m - b / 2, m + b / 2, z0, l0, 0.136)
        s = n.st
        e = 0.045
        for a, c, y0, y1 in ((m - rb / 2, m - rb / 2 + e, r0, r1), (m + rb / 2 - e, m + rb / 2, r0, r1), (m - rb / 2, m + rb / 2, r0, r0 + e),
                             (m - rb / 2, m + rb / 2, r1 - e, r1), (m - 0.018, m + 0.018, r0, r1), (m - rb / 2, m + rb / 2, (r0 + r1) / 2 - 0.018, (r0 + r1) / 2 + 0.018))[:t.get("midden_ruiten", 4) // 2 + 4]:
            B.sdoos(s, HOUT, a, c, y0, y1, -0.06, 0.0)
        if gw.fijn(B):
            for i in range(1, 5):                      # staande delen
                x = m - lb / 2 + lb * i / 5
                B.sdoos(s, "roet", x - 0.005, x + 0.005, l0, l1, -0.05, -0.047)
            for y in t.get("midden_gehengen_m", (l0 + 0.32, l1 - 0.26)):   # gehengen met een lelie
                B.sdoos(s, IJZER, m - lb / 2, m + lb * 0.28, y - 0.018, y + 0.018, -0.05, -0.03)
                for q in (-1, 1):
                    gw.lint(B, s, IJZER, gw.spiraal(m - lb * 0.12, y, 1, q, 0.05, 5), 0.018, -0.028)
    v.na.append(na)


# ---------------------------------------------------------------- D1.3 aanbouw

def aanbouw(B, d):
    a = d["aanbouw"]
    x0, x1 = a["x_m"]
    y0, y1 = a["y_m"], d["zaal"]["y_m"][0]
    uit = d["liseen_uit_m"]
    banden, goot = d["banden_laag_m"], d["goot_laag_m"]
    boven = d["strook"]["veld_boven_m"]
    voet, pl = d["voet_laag_m"], d["plint_laag_m"]
    groef = tuple(d["strook"]["groef_m"])
    st = Stelsel((0, y0 + uit, 0), VOOR)
    v = Vlak(B, st, x0 + uit, x1 - uit, 0, goot, banden)
    for x in a["vensters_m"]:
        gw.kruisvenster(v, x, d["strook"]["venster"])
    v.maak()
    lis = [tuple(q) for q in a["lisenen_m"]]
    if B.detail >= 1:
        for q in lis:
            gw.liseen(B, st, *q, boven, uit, banden, voet, groef)
        B.sdoos(st, BAK, x0, x1, boven, goot - 0.4, 0, uit)
        for (e, f), x in zip(_velden(lis), a["vensters_m"]):
            gw.plint(B, st, e, f, *pl, rooster=[(x, *d["strook"]["kelderrooster_m"])])
        gw.goot(B, st, x0, x1, goot, uit, kop=(0.09, 0.09))
    for x, n, teken in ((x0, LINKS, -1), (x1, RECHTS, 1)):
        zs = Stelsel((x - teken * uit, 0, 0), n)
        u0, u1 = sorted((teken * y0, teken * (y1 + uit)))
        Vlak(B, zs, u0, u1, 0, goot, banden).maak()
        if B.detail < 1:
            continue
        q = (u0, u0 + 0.6) if teken > 0 else (u1 - 0.6, u1)
        gw.liseen(B, zs, *q, boven, uit, banden, voet)
        B.sdoos(zs, BAK, u0, u1, boven, goot - 0.4, 0, uit)
        r = (q[1], u1 - uit) if teken > 0 else (u0 + uit, q[0])
        gw.plint(B, zs, *r, *pl)
        gw.goot(B, zs, u0 + (0.16 if teken < 0 else 0), u1 - (0.16 if teken > 0 else 0), goot, uit, uit=0.09)
    k = a["dak"]
    (xa, ya), (xb, yb), zv = k["voet_m"]
    na, nb, zn = k["nok_m"]
    ym = (ya + yb) / 2
    dk.dakvlak(B, [(xa, ya, zv), (xb, ya, zv), (nb, ym, zn), (na, ym, zn)])
    dk.dakvlak(B, [(xb, yb, zv), (xa, yb, zv), (na, ym, zn), (nb, ym, zn)])
    dk.dakvlak(B, [(xa, yb, zv), (xa, ya, zv), (na, ym, zn)])
    dk.dakvlak(B, [(xb, ya, zv), (xb, yb, zv), (nb, ym, zn)])
    dk.dakvlak(B, [(x0, y0, goot - 0.12), (x1, y0, goot - 0.12), (x1, y1 + uit, goot - 0.12), (x0, y1 + uit, goot - 0.12)], ZINK)   # goot en zakgoot
    n0, n1 = k["nokband_m"]
    dk.nok(B, (na, ym, zn), (nb, ym, zn), n0, n1, (zn - zv) / (ym - ya))
    s = a["schoorsteen"]
    sx, sy = s["plaats_m"]
    dk.schoorsteen(B, sx, sy, s)
    if not k["nokversiering"]:
        return
    m0, m1 = k["makelaar_x_m"]
    b = s["delen"][0][1][0][1] / 2 + 0.03
    zk = k["kam_voet_m"]                               # de kam staat hier op een smalle rand
    if B.detail >= 1:
        B.doos(LOOD, m0, ym - 0.02, n1, m1, ym + 0.02, zk)
    dk.kam(B, (m0 + 0.25, ym, zk), (sx - b, ym, zk), *k["kam_m"], 1)
    dk.kam(B, (sx + b, ym, zk), (m1 - 0.2, ym, zk), *k["kam_m"])
    for x in (m0, m1):
        dk.makelaar(B, x, ym, n0, k["makelaar_m"])
