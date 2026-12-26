"""Bestelgoederengebouw aan de noordkant (D2), naar HUA 959-3213 (blad 19, 1:100).

Vijf delen: de zaal met het hoofdportaal, de lokalen en de perrongevel (D2.1), de uitbouw met de woning van de machinist
(D2.2), het laadplankier met de luifel (D2.3), de zuidkop onder de hoge kap (D2.4) en de vrije noordkop (D2.5).
Alle maten staan in gebouw.toml bij het bouwdeel bestelgoederengebouw.

Het gebouw is familie van het douanegebouw (D1): de kop onder de hoge kap, het zaaldak en de groepen vensters komen
uit douanegebouw.py, het gevelwerk en het dakwerk uit gevelwerk.py en dakwerk.py.
"""
import math

from mathutils import Vector

from ..geo import Stelsel
from . import dakwerk as dk
from . import douanegebouw as dg
from . import gevelwerk as gw
from .douanegebouw import ACHTER, LINKS, RECHTS, VOOR
from .gevelwerk import BAK, DEUR, HARD, HOUT, IJZER, LOOD, STEEN, VLAK_BIJ, ZINK, Vlak, gat, plaat
from .ontdubbel import onder_de_vloer, ontdubbel

VERF, PLANK, VLOER = "luifelrand", "houtwerk_licht", "vloerhout"
ANKER = 0.43            # het hart van de muurankers ligt overal zoveel onder de bovenkant van het fries


def bestelgoederengebouw(B, d):
    B.kies(d["naam"])
    z = d["zaal"]
    x0, x1 = z["x_m"]
    i0 = B.merk()
    voorgevel(B, d)
    plankier(B, d)
    _tot_maaiveld(B, i0, d["maaiveld_m"])
    stoep(B, d)
    luifel(B, d)
    perrongevel(B, d)
    dg.kopgevel(B, d, d["zuidkop"], Stelsel((x0, d["zuidkop"]["hart_m"], 0), LINKS))     # u = hart - y: links het perron
    noordkop(B, d)
    t = d["zuidkop"]["trapgevel"]
    dg.zadeldak(B, z, x0 + t["dik_m"], x1 - d["noordkop"]["trapgevel"]["dik_m"], t["midden_rug_m"][0])
    for x in z["dak"]["schoorstenen_x_m"]:
        dk.schoorsteen(B, x, z["dak"]["nok_m"][0], z["schoorsteen"])
    uitbouw(B, d)
    gw.rek(B, i0, d["lengte"])
    ontdubbel(B)
    onder_de_vloer(B, d["perron_m"])


def _x(d, u):
    """X van een maat langs de voorgevel, die op het blad vanaf de zuidgevel is gemeten."""
    return d["zaal"]["x_m"][0] + u


def _tot_maaiveld(B, i0, z):
    """Trekt alles wat op Z 0 begint door tot het terrein, dat aan deze kant lager is getekend dan het trottoir."""
    for _, p in B.v[i0:]:
        if min(q.z for q in p) > -1e-6:                # niet de kelderlichten, die zelf onder Z 0 doorlopen
            for q in p:
                if q.z < 1e-6:
                    q.z = z


# ---------------------------------------------------------------- D2.1 zaal: voorgevel

def voorgevel(B, d):
    z = d["zaal"]
    uit = d["liseen_uit_m"]
    st = Stelsel((0, z["y_m"][0] + uit, 0), VOOR)      # u = x
    x0, x1 = z["x_m"][0], d["uitbouw"]["x_m"][0]
    goot, banden, fr = d["goot_hoog_m"], d["banden_hoog_m"], d["fries_m"]
    v = Vlak(B, st, x0, x1, 0, goot, banden)
    p, k, vl, ld = d["hoofdportaal"], z["kruisvenster"], z["vijflicht"], z["laaddeur"]
    gaten = []
    for u in p["u_m"]:
        dg._portaal(v, _x(d, u), p["venster"], p["deur"], p["drempel_m"], banden, "dubbel", plint=d["plint_hoog_m"])
        gaten.append((_x(d, u), p["venster"]["breedte_m"]))
    for u in k["u_m"]:
        gw.kruisvenster(v, _x(d, u), k)
    for u in vl["u_m"]:
        dg._portaal(v, _x(d, u), vl, ld, vl["drempel_m"], banden, "laad", plint=d["plint_laag_m"])
        gaten.append((_x(d, u), vl["breedte_m"]))
    v.maak()
    if B.detail < 1:
        return
    gaten = [(u - b / 2, u + b / 2) for u, b in gaten]
    lis = [(_x(d, a), _x(d, b)) for a, b in z["lisenen_u_m"]]
    hoog = _x(d, p["stoep"]["tot_u_m"]) + 0.3          # tot en met de liseen naast het hoofdportaal ligt de voet hoger
    B.sdoos(st, BAK, x0, x1, fr, goot - 0.4, 0, uit)
    for a, b in lis:
        gw.liseen(B, st, a, b, fr, uit, banden, d["voet_hoog_m"] if b < hoog else d["voet_laag_m"])
    roosters = [(_x(d, u), *z["kelderrooster_m"]) for u in k["u_m"]] + [(_x(d, u), *r) for u, *r in z["keldervenster_u_m"]]
    for (a, b), n in zip(dg._velden(lis), z["fries_boogjes"]):
        gw.fries(B, st, a, b, fr, n, uit)
        gw.plint(B, st, a, b, *d["plint_hoog_m" if b < hoog else "plint_laag_m"], gaten=gaten, rooster=[r for r in roosters if a < r[0] < b])
    for a, b in lis[1:-1]:
        gw.sieranker(B, st, (a + b) / 2, fr - ANKER, uit, 1.08)
    gw.goot(B, st, x0 + 0.40, x1 - 0.06, goot, uit)
    if B.detail >= 2:                                  # de koekoeken voor de kelderlichten onder de kruisvensters (plattegrond)
        b, diep = z["koekoek_m"]
        for u in k["u_m"]:
            u = _x(d, u)
            plaat3(B, "roet", [st.p(u - b / 2, 0.012, uit), st.p(u + b / 2, 0.012, uit), st.p(u + b / 2, 0.012, uit + diep), st.p(u - b / 2, 0.012, uit + diep)])
            for a, c, e, f in ((u - b / 2, u - b / 2 + 0.1, 0.05, diep), (u + b / 2 - 0.1, u + b / 2, 0.05, diep), (u - b / 2, u + b / 2, diep - 0.1, diep)):
                B.sdoos(st, HARD, a, c, -0.1, 0.05, uit + e, uit + f)


def plaat3(B, mat, p):
    """Een liggend vlak met de bovenkant naar boven."""
    p = [Vector(q) for q in p]
    B.vlak(mat, p if (p[1] - p[0]).cross(p[2] - p[1]).z > 0 else p[::-1])


def stoep(B, d):
    """Het verhoogde trottoir voor het hoofdportaal met de hardstenen trede over de volle breedte."""
    if B.detail < 1:
        return
    p = d["hoofdportaal"]
    s, t = p["stoep"], p["trede"]
    st = Stelsel((0, d["zaal"]["y_m"][0], 0), VOOR)    # d = 0 op de voorkant van de lisenen
    a, b = _x(d, 0.0), _x(d, s["tot_u_m"])
    (za, zb), vlak, L = s["hoogte_m"], s["diep_m"], s["helling_m"]
    plaat3(B, HARD, [st.p(a, za, -0.3), st.p(b, zb, -0.3), st.p(b, zb, vlak), st.p(a, za, vlak)])
    plaat3(B, HARD, [st.p(a, za, vlak), st.p(b, zb, vlak), st.p(b, 0, vlak + L), st.p(a, 0, vlak + L)])
    B.vlak(HARD, [st.p(b, 0, vlak + L), st.p(b, 0, -0.3), st.p(b, zb, -0.3), st.p(b, zb, vlak)])
    # de trede: aan het einde met een kwart cirkel naar de gevel toe
    c, e, r, h = _x(d, t["tot_u_m"]), t["diep_m"], t["straal_m"], t["hoogte_m"]
    n = 6 if gw.fijn(B) else 3
    rand = [(a, e)] + [(c - r + r * math.sin(math.pi / 2 * i / n), e - r + r * math.cos(math.pi / 2 * i / n)) for i in range(n + 1)] + [(c, -0.3)]
    plaat3(B, HARD, [st.p(u, h, q) for u, q in rand + [(a, -0.3)]])
    for (u0, q0), (u1, q1) in zip(rand, rand[1:]):
        B.vlak(HARD, [st.p(u0, zb - 0.02, q0), st.p(u1, zb - 0.02, q1), st.p(u1, h, q1), st.p(u0, h, q0)])


# ---------------------------------------------------------------- D2.1 zaal: perrongevel

def perrongevel(B, d):
    z = d["zaal"]
    p, w = z["perronpui"], z["drielicht"]
    uit = d["liseen_uit_m"]
    st = Stelsel((0, z["y_m"][1] - uit, 0), ACHTER)    # u = -x
    x0, x1 = z["x_m"]
    goot, fr, alle, vloer = d["goot_hoog_m"], d["fries_m"], d["banden_hoog_m"], d["perron_m"]
    pl = z["perronlijst"]["profiel_m"]
    lijst = [next(h for x, h in pl if x > -0.01), pl[-1][1]]      # hier komt de lijst gelijk met de lisenen, en de bovenkant

    def U(u):                                          # op het blad gemeten vanaf de noordgevel
        return u - x1
    onderband = [alle[0], alle[1], [alle[2][0], pl[0][1] + 0.02]]      # de derde verdwijnt bovenaan achter de lijst
    v = Vlak(B, st, -x1, -x0, 0, goot, onderband + [alle[5]])
    ld = z["laaddeur"] | p["laaddeur"]
    gaten = []
    for u in p["laaddeur_u_m"]:
        gw.deur(v, U(u), ld, "laad", vloer)
        gaten.append((U(u), ld["breedte_m"]))
    g = p["doorgang"]
    gw.deur(v, U(g["u_m"]), g, "open", vloer)
    gaten.append((U(g["u_m"]), g["breedte_m"]))
    for r in (w, w | w["twee"], w | w["onder"]):
        for u, licht, stijl in r["vensters_m"]:        # de vensters verschillen onderling een paar centimeter
            dg._driekoppel(v, U(u), r | {"licht_m": licht, "stijl_m": stijl})
    v.maak()
    if B.detail < 1:
        return
    dg._doorgang(B, st, U(g["u_m"]), 2.4, vloer - 0.02, 3.6, p["portaal_diep_m"], -0.23)
    onder = [(U(a), U(b)) for a, b in p["lisenen_onder_u_m"]]
    boven = [(U(a), U(b)) for a, b in p["lisenen_boven_u_m"]]
    for a, b in onder:                                 # op de zuidhoek loopt de liseen langs de lijst door
        gw.liseen(B, st, a, b, lijst[1] if b > -x0 - 0.1 else lijst[0], uit, onderband, d["voet_hoog_m"])
    for a, b in boven:                                 # boven de lijst staan er vier meer
        B.sdoos(st, BAK, a, b, lijst[1], fr, 0, uit)
        B.sdoos(st, STEEN, a - 0.004, b + 0.004, *alle[5], 0, uit + VLAK_BIJ)          # alleen de bovenste band loopt door
    B.sdoos(st, BAK, -x1, -x0, fr, goot - 0.4, 0, uit)
    gat_ = [(u - b / 2, u + b / 2) for u, b in gaten]
    o = w["onder"]                                     # de drie onderramen staan met hun bank in de kap van de plint
    ramen = [(U(u) - b, U(u) + b) for u, licht, stijl in o["vensters_m"] for b in [licht * 1.5 + stijl + o["oor_m"][0]]]
    for a, b in dg._velden(onder):
        gw.plint(B, st, a, b, *d["plint_hoog_m"], gaten=gat_, half=ramen)
    ws = w["waterslag_m"]
    for (a, b), n in zip(dg._velden(boven), p["fries_boogjes"]):
        gw.fries(B, st, a, b, fr, n, uit)
        B.vlak(STEEN, [st.p(a, ws[0], uit), st.p(b, ws[0], uit), st.p(b, ws[1], 0.004), st.p(a, ws[1], 0.004)])
    for a, b in boven[1:-1]:
        gw.sieranker(B, st, (a + b) / 2, fr - ANKER - 0.03, uit, 1.14)
    if B.detail >= 2:
        for u, b in gaten:
            dg._stootblokken(B, st, u, b, vloer)
    h = p["hoekpenant"]                                # de zuidgevel steekt boven de lijst als een smal penant buiten de perrongevel uit
    a, b, e = U(h["u_m"][0]), U(h["u_m"][1]), uit + h["uit_m"]
    k0, k1 = h["kraag_m"]
    B.sdoos(st, BAK, a, b, k1, h["top_m"], 0, e)
    for za, zb in h["banden_m"]:
        B.sdoos(st, STEEN, a - 0.004, b + 0.004, za, zb, 0, e + VLAK_BIJ)
    k = d["zuidkop"]                                   # dezelfde banden lopen om de hoek door op de zuidgevel
    zs = Stelsel((d["zaal"]["x_m"][0], k["hart_m"], 0), LINKS)
    q0, q1 = k["hart_m"] - d["zaal"]["y_m"][1] - h["uit_m"], -k["hoekpenant_m"][0]
    plaat(B, zs, BAK, q0, q1, k1, k["lijst_m"][1], 0.006)
    for za, zb in h["banden_m"]:
        plaat(B, zs, STEEN, q0, q1, za, zb, 0.012)
    n = 5 if gw.fijn(B) else 1
    for i in range(n):                                 # de kraag: een rij uitgemetselde koppen
        c = a + (b - a) * i / n
        B.sdoos(st, BAK, c + (0.008 if n > 1 else 0), c + (b - a) / n - (0.008 if n > 1 else 0), k0, k1, 0, uit + h["uit_m"] * 0.55)
    gw.goot(B, st, -x1 + 0.25, -x0 - 0.32, goot, uit)
    w = z["wandconsole"]
    us = [-gw.op_blad(d["lengte"], x) for x in w["x_m"]]
    gw.tandlijst(B, st, -x1, max(us) - w["kapiteel_breed_m"] / 2, z["perronlijst"], uit, z["lijst_begin_m"])
    for u, x in zip(us, w["x_m"]):
        gw.wandconsole(B, st, u, w, uit)
        if x in w["blok_x_m"]:                         # boven een laaddeur zit geen liseen: het kapiteel staat op een blok in de boog
            B.sdoos(st, STEEN, u - w["kapiteel_breed_m"] / 2, u + w["kapiteel_breed_m"] / 2, w["blok_m"], w["kapiteel_m"][0][1], 0, uit, rug=False)


# ---------------------------------------------------------------- D2.5 noordkop

def noordkop(B, d):
    q = d["noordkop"]
    uit = d["liseen_uit_m"]
    st = Stelsel((d["zaal"]["x_m"][1] - uit, q["hart_m"], 0), RECHTS)       # u = y - hart: links het plein
    half = (d["zaal"]["y_m"][1] - d["zaal"]["y_m"][0]) / 2
    banden, fr, t = d["banden_hoog_m"], d["fries_m"], q["trapgevel"]
    l0, l1, lb = q["lijst_m"]
    v = Vlak(B, st, -half, half, 0, l1, banden)
    vens = q["venster"]
    for u in q["velden_m"]:
        dg._portaal(v, u, vens, q["deur"], q["drempel_m"], banden, "planken", plint=d["plint_hoog_m"])
    v.maak()
    nissen = []
    for i, (c, b, kr) in enumerate(t["nissen_m"]):
        for s in (-1, 1):
            oren = gw.oorstenen(t["nissen_m"], s, t["oor_m"][0])[i]
            if i == t["venster_nis"]:
                nissen.append(lambda v, s=s, c=c, b=b, kr=kr, oren=oren: dg._raamnis(v, s * c, b, t["voet_m"], kr, b * 0.3, t["venster_m"], oren, 0.15, t["oor_m"][1:], t["omlijsting_m"], t["dorpel_m"], t["bank_m"]))
            else:
                nissen.append(gw.blindnis(s * c, b, t["voet_m"], kr, b * 0.3, ring=0.15, oren=oren, oor_z=t["oor_m"][1:]))
    gw.trapgevel(B, st, 0.0, t, nissen + [lambda v: dg._luiknis(v, 0.0, t)], uit, t["banden_m"])
    if B.detail < 1:
        return
    lis = [tuple(r) for r in q["lisenen_m"]]
    for r in lis:
        gw.liseen(B, st, *r, fr, uit, banden, d["voet_hoog_m"])
    B.sdoos(st, BAK, -half, half, fr, l1, 0, uit)
    gaten = [(u - vens["breedte_m"] / 2, u + vens["breedte_m"] / 2) for u in q["velden_m"]]
    for a, b in dg._velden(lis):
        gw.fries(B, st, a, b, fr, q["fries_boogjes"], uit)
        gw.plint(B, st, a, b, *d["plint_hoog_m"], gaten=gaten)
    for a, b in lis[1:-1]:
        gw.sieranker(B, st, (a + b) / 2, fr - ANKER, uit, 1.08)
    B.sdoos(st, STEEN, -lb, lb, l0 + 0.07, l1 - 0.02, 0, uit + 0.11)
    B.sdoos(st, STEEN, -lb, lb, l0, l0 + 0.07, 0, uit + 0.06)
    for u, z in t["ankers_m"]:
        for s in (-1, 1):
            gw.sieranker(B, st, s * u, z, uit)
    gw.wielanker(B, st, *t["wielanker_m"], uit)
    if B.detail >= 2:                                  # één hardstenen trede voor elke deur
        for u in q["velden_m"]:
            B.sdoos(st, HARD, u - 1.0, u + 1.0, 0, q["drempel_m"] - 0.1, uit, uit + 0.35)


# ---------------------------------------------------------------- D2.2 uitbouw

def uitbouw(B, d):
    r = d["uitbouw"]
    uit = d["liseen_uit_m"]
    x0, x1 = r["x_m"]
    r0, r1 = (_x(d, u) for u in r["risaliet_u_m"])
    goot, fr, banden = r["goot_m"], r["fries_m"], r["banden_m"]
    wl = r["waterlijst_m"]
    voet, pl = d["voet_laag_m"], d["plint_laag_m"]
    st = Stelsel((0, r["y_m"] + uit, 0), VOOR)
    ri = Stelsel((0, r["risaliet_y_m"] + uit, 0), VOOR)
    lijst = r["topgevel"]["lijst_m"]
    lis = [(_x(d, a), _x(d, b)) for a, b in r["lisenen_u_m"]]
    sp, nv = r["spaarvelden"], r["nisvenster"]

    def aankleding(st, stel, n, gaten=()):
        """Lisenen, fries, waterlijst en plint van één gevelvlak."""
        for q in stel:
            gw.liseen(B, st, *q, fr, uit, banden, voet)
        for a, b in dg._velden(stel):
            gw.fries(B, st, a, b, fr, n, uit)
            gw.plint(B, st, a, b, *pl, gaten=gaten)
            B.sdoos(st, STEEN, a, b, wl[0], wl[0] + 0.08, 0, 0.07)
            B.hex(STEEN, [st.p(a, wl[0] + 0.08, 0), st.p(b, wl[0] + 0.08, 0), st.p(b, wl[1], 0), st.p(a, wl[1], 0)],
                  [st.p(a, wl[0] + 0.08, 0.055), st.p(b, wl[0] + 0.08, 0.055), st.p(b, wl[1], 0.014), st.p(a, wl[1], 0.014)], rug=False)

    # de drie vlakken aan het plein; het middelste springt naar voren
    for s, a, b, top, stel, velden in ((st, x0, r0, goot, lis[:2], sp["u_m"][:1]), (ri, r0, r1, lijst[1], lis[2:4], ()), (st, r1, x1, goot, lis[4:], sp["u_m"][1:])):
        v = Vlak(B, s, a, b, 0, top, banden)
        for u in velden:
            _spaarveld(v, _x(d, u), sp)
            if abs(u - nv["u_m"]) < 0.1:
                _nisvenster(v, _x(d, u), nv, banden)
        if s is ri:
            _toogvenster(v, _x(d, r["venster"]["u_m"]), r["venster"], r["venster"]["smal_m"])
        v.maak()
        if B.detail < 1:
            continue
        aankleding(s, stel, r["fries_boogjes"][0])
        B.sdoos(s, BAK, a, b, fr, top - 0.02 if s is ri else goot - 0.4, 0, uit)
        for q in stel:
            if q[1] - q[0] > 0.4:
                gw.sieranker(B, s, sum(q) / 2, fr - ANKER, uit, 1.08)
        if s is st:
            gw.goot(B, st, a - (0.04 if a == x0 else 0), b + (0.08 if b == x1 else 0), goot, uit)
        else:
            B.sdoos(ri, STEEN, a - 0.05, b + 0.03, lijst[0] + 0.05, lijst[1], 0, uit + 0.09)
            B.sdoos(ri, STEEN, a - 0.02, b, lijst[0], lijst[0] + 0.05, 0, uit + 0.05)
    for x, n in ((r0, LINKS), (r1, RECHTS)):           # de zijkanten van het risaliet
        q = Stelsel((x, 0, 0), n)
        a, b = sorted((q.u.y * r["risaliet_y_m"], q.u.y * (r["y_m"] + uit)))
        plaat(B, q, BAK, a, b, 0, lijst[1], 0.0)
    _topgevel(B, d, r, Stelsel((0, r["risaliet_y_m"], 0), VOOR))

    # de zijgevels
    w = r["venster"]
    ye = d["zaal"]["y_m"][0] + uit
    for x, n, stel, ramen in ((x1, RECHTS, r["lisenen_noord_y_m"], w["noord_y_m"]), (x0, LINKS, r["lisenen_zuid_y_m"], w["zuid_y_m"])):
        t = 1 if x == x1 else -1
        zs = Stelsel((x - t * uit, 0, 0), n)           # u = y aan de noordkant, -y aan de zuidkant
        stel = sorted(tuple(sorted((t * a, t * b))) for a, b in stel)
        u0, u1 = sorted((t * (r["y_m"] + uit), t * ye))
        v = Vlak(B, zs, u0, u1, 0, goot, banden)
        gaten = []
        for y in ramen:
            _toogvenster(v, t * y, w, w["breedte_m"])
        if t > 0:
            q = r["voordeur"]
            for y in q["y_m"]:
                _voordeur(v, y, q)
                gaten.append((y - q["breedte_m"] / 2, y + q["breedte_m"] / 2))
            for y in r["spleetvenster"]["y_m"]:
                _spleetvenster(v, y, r["spleetvenster"])
        else:
            q = r["portaaldeur"]
            gw.deur(v, -q["y_m"], q, "dubbel")
            gaten.append((-q["y_m"] - q["breedte_m"] / 2, -q["y_m"] + q["breedte_m"] / 2))
            gw.kruisvenster(v, -r["kruisvenster"]["y_m"], r["kruisvenster"])
        v.maak()
        if B.detail < 1:
            continue
        aankleding(zs, stel, r["fries_boogjes"][1], gaten)
        B.sdoos(zs, BAK, stel[0][0], stel[-1][1], fr, goot - 0.4, 0, uit)
        gw.sieranker(B, zs, sum(stel[1]) / 2, fr - ANKER, uit, 1.08)
        gw.goot(B, zs, stel[0][0], stel[-1][1], goot, uit)
        if t < 0:
            for half, e, h in r["portaaldeur"]["treden_m"]:
                B.sdoos(zs, HARD, -q["y_m"] - half, -q["y_m"] + half, 0, h, 0, uit + e)
            p = r["vlonder"]
            _vlonder(B, Stelsel((x0, 0, 0), n), -p["y_m"][1], -p["y_m"][0], p["diep_m"], p["hoog_m"], [-y for y in p["stijlen_y_m"]])
            ya, yb, za, zb = r["bord_m"]
            B.sdoos(zs, VERF, -yb, -ya, za, zb, uit + 0.03, uit + 0.07)
    if B.detail >= 1:                                  # regenpijp naast het risaliet
        x, z1 = _x(d, r["regenpijp_u_m"]), goot - 0.42
        B.staaf(ZINK, st.p(x, 0, uit + 0.07), st.p(x, z1, uit + 0.07), 0.05, 8 if gw.fijn(B) else 5)
        B.staaf(ZINK, st.p(x, z1, uit + 0.07), st.p(x, goot - 0.15, uit + 0.2), 0.05, 8 if gw.fijn(B) else 5)
    _uitbouwdak(B, d, r)


def _strek(B, st, u, b, toog, h, r):
    """Rechte natuurstenen strek boven een flauwe toog, in drie blokken. r = [halve breedte, onder, boven]."""
    w, z0, z1 = r
    n = 6 if gw.fijn(B) else 3
    R = (b * b / 4 + h * h) / (2 * h)

    def onder(x):
        return toog + h - R + math.sqrt(R * R - x * x) if abs(x) < b / 2 else z0
    for s in (-1, 1):                                  # de blokken op de penanten
        a, c = sorted((u + s * b / 2, u + s * w))
        plaat(B, st, STEEN, a, c, z0, z1, 0.02)
    for i in range(n):
        x, y = -b / 2 + b * i / n, -b / 2 + b * (i + 1) / n
        o0, o1 = (toog if abs(abs(q) - b / 2) < 1e-6 else onder(q) for q in (x, y))
        B.vlak(STEEN, [st.p(u + x, o0, 0.02), st.p(u + y, o1, 0.02), st.p(u + y, z1, 0.02), st.p(u + x, z1, 0.02)])
        B.vlak(STEEN, [st.p(u + x, o0, 0.0), st.p(u + y, o1, 0.0), st.p(u + y, o1, 0.02), st.p(u + x, o0, 0.02)])
    if gw.fijn(B):                                     # de sluitsteen steekt iets uit; de voegen lopen schuin
        for s in (-1, 1):
            p = [(b * 0.42, onder(b * 0.42)), (b * 0.44, onder(b * 0.44)), (b * 0.52, z1), (b * 0.50, z1)]
            p = [(u + s * x, z) for x, z in p]
            B.vlak("roet", [st.p(x, z, 0.022) for x, z in (p if s > 0 else p[::-1])])


def _hoekblokken(B, st, u, b, z0, z1, w=0.14):
    """Natuurstenen blokken aan weerszijden van een vensterbank."""
    for s in (-1, 1):
        e = u + s * b / 2
        plaat(B, st, STEEN, *sorted((e, e + s * w)), z0, z1, VLAK_BIJ + 0.006)


def _toogvenster(v, u, r, b):
    """Venster van een woonvertrek: een klein kruiskozijn onder een strek, op een schuine natuurstenen bank."""
    B, st = v.B, v.st
    b0, b1 = r["bank_m"]
    k0, km, k1 = r["kozijn_m"]
    z, h = r["toog_m"]
    diep = 0.16
    n = v.verdiep(gat(u, b, b0, z, h, diep))
    kb = b - 2 * r["negge_m"]
    n.opening(gat(u, kb, k0, k1, 0, 0.06, "glas", HOUT), lambda: gw._kruis(B, n.st, u, kb, k0, km, k1, *r["hout_m"]))

    def na():
        _strek(B, st, u, b, z, h, r["strek_m"])
        B.sdoos(n.st, STEEN, u - b / 2, u + b / 2, k1, k1 + 0.05, 0, 0.03)
        if B.detail < 2:
            return
        gw.afzaat(B, st, u - b / 2, u + b / 2, b0, b1, diep, STEEN)
        _hoekblokken(B, st, u, b, b0, b0 + 0.25)
    v.na.append(na)


def _spaarveld(v, u, r):
    """Dichtgemetseld veld onder een segmentboog, met een bank als bij een venster."""
    B, st = v.B, v.st
    b, (b0, b1), z, h = r["breedte_m"], r["bank_m"], r["geboorte_m"], r["boog_m"]
    n = v.verdiep(gat(u, b, b0, z, h, 0.12))

    def na():
        gw.boogring(B, st, u, b, z, h, r["ring_m"], oor=r["oor_m"])
        if B.detail < 2:
            return
        gw.afzaat(B, st, u - b / 2, u + b / 2, b0, b1, 0.116, STEEN)
        _hoekblokken(B, st, u, b, b0, b1 + 0.02)
        for s in (-1, 1):                              # de sprong in de negge
            e = u + s * b / 2
            B.sdoos(n.st, BAK, e, e - s * 0.05, b1, z, 0, 0.06)
    v.na.append(na)


def _nisvenster(v, u, r, banden):
    """Het venster van de trap: twee lichten in de bovenhelft van een hoge nis, de rest is dichtgemetseld."""
    B, st = v.B, v.st
    b, (b0, b1), z, h = r["breedte_m"], r["bank_m"], r["geboorte_m"], r["boog_m"]
    d0, d1, db = r["dorpel_m"]
    kb, k0, k1 = r["kozijn_m"]
    n = v.verdiep(gat(u, b, b0, z, h, 0.12), [q for q in banden if q[0] > b1 and q[1] < d0])
    n.opening(gat(u, kb, k0, k1, 0, 0.06, "glas", HOUT))

    def na():
        gw.boogring(B, st, u, b, z, h, r["ring_m"], oor=r["oor_m"])
        gw.donker(B, n.st, u, kb, k0, k1, -0.3)
        B.sdoos(n.st, STEEN, u - b / 2, u + b / 2, *r["latei_m"], 0, 0.03)
        gw.waterdorpel(B, n.st, u - db / 2, u + db / 2, d0, d1)
        if B.detail < 2:
            return
        gw.afzaat(B, st, u - b / 2, u + b / 2, b0, b1, 0.116, STEEN)
        _hoekblokken(B, st, u, b, b0 + 0.05, b1 + 0.06, 0.12)
        k = 0.055
        for a, c, y0, y1 in ((-kb / 2, -kb / 2 + k, k0, k1), (kb / 2 - k, kb / 2, k0, k1), (-0.05, 0.05, k0, k1), (-kb / 2, kb / 2, k0, k0 + k), (-kb / 2, kb / 2, k1 - k, k1)):
            B.sdoos(n.st, HOUT, u + a, u + c, y0, y1, -0.06, 0.01)
        if gw.fijn(B):
            for s in (-1, 1):                          # het raamhout van de twee draairamen
                a, c = sorted((s * 0.05, s * (kb / 2 - k)))
                for e, f, y0, y1 in ((a, a + 0.04, k0 + k, k1 - k), (c - 0.04, c, k0 + k, k1 - k), (a, c, k0 + k, k0 + k + 0.04), (a, c, k1 - k - 0.04, k1 - k)):
                    B.sdoos(n.st, HOUT, u + e, u + f, y0, y1, -0.06, -0.02)
    v.na.append(na)


def _spleetvenster(v, u, r):
    """Smal licht van de bergplaats onder een klein natuurstenen boogje."""
    B, st = v.B, v.st
    b, (b0, b1) = r["breedte_m"], r["bank_m"]
    gb, g0, g1 = r["glas_m"]
    kt, z, h = r["kozijn_m"], r["geboorte_m"], r["boog_m"]
    n = v.verdiep(gat(u, b, b0, z, h, 0.12))
    kb = gb + 0.13
    n.opening(gat(u, kb, b1, kt, 0, 0.05, "glas", HOUT))

    def na():
        gw.donker(B, n.st, u, kb, b1, kt, -0.3)
        gw.boogring(B, st, u, b, z, h, r["ring_m"], blokken=((0.0, 1.0),))
        if B.detail < 2:
            return
        gw.afzaat(B, st, u - b / 2, u + b / 2, b0, b1, 0.116, STEEN)
        _hoekblokken(B, st, u, b, b0, b1 + 0.03, 0.09)
        for a, c, y0, y1 in ((-kb / 2, -gb / 2, b1, kt), (gb / 2, kb / 2, b1, kt), (-kb / 2, kb / 2, b1, g0), (-kb / 2, kb / 2, g1, kt)):
            B.sdoos(n.st, HOUT, u + a, u + c, y0, y1, -0.05, 0.0)
    v.na.append(na)


def _voordeur(v, u, r):
    """Huisdeur met drie rijen panelen onder een bovenlicht van drie ruiten, op een hardstenen drempel met een trede ervoor."""
    B, st = v.B, v.st
    b, bl, z, h = r["breedte_m"], r["blad_m"], r["geboorte_m"], r["boog_m"]
    t0, z0 = r["drempel_m"]
    k0, k1 = r["kalf_m"]
    l0, l1, l2 = r["bovenlicht_m"]
    n = v.verdiep(gat(u, b, z0, z, h, 0.16))
    zb, hb = r["hout_boog_m"]                          # het deurhout zit onder een flauwere, lagere boog dan de gevel
    n.opening(gat(u, bl, z0, zb, hb, 0.07, gw.OPEN, HOUT))

    def na():
        gw.boogring(B, st, u, b, z, h, r["ring_m"], oor=r["oor_m"])
        B.sdoos(st, HARD, u - bl / 2 - 0.06, u + bl / 2 + 0.06, t0, z0 + 0.02, -0.26, 0.13)
        ds = gw.verdiept(st, 0.23)
        kol = [(bl * (f - 0.5), bl * (g - 0.5)) for f, g in r["kolommen"]]
        gw._deurvlak(B, ds, u, bl, z0 + 0.02, k0, 0, [(u + a, u + c, y0, y1) for a, c in kol for y0, y1 in r["regels_m"]] if B.detail >= 2 else ())
        B.sdoos(ds, HOUT, u - bl / 2, u + bl / 2, k0, k1, 0, 0.07)
        # het bovenlicht: een wand van hout met drie ruiten, de middelste hoger
        w = Vlak(B, ds, u - bl / 2, u + bl / 2, k1, zb + hb, (), [gw.boogvorm(u, bl, k1, zb, hb, gw.bogen(B))], HOUT)
        for i, (a, c) in enumerate(kol):
            w.opening(gat(u + (a + c) / 2, c - a, l0, l2 if i == 1 else l1, 0, 0.035, "glas", HOUT))
        w.maak()
        gw.donker(B, ds, u, bl * 0.8, l0, l2, -0.2)
        if gw.fijn(B):
            g = u + bl * 0.43
            B.staaf("uurkoper", ds.p(g, 1.42, 0.04), ds.p(g, 1.56, 0.04), 0.012, 6)
            for a, c in kol:
                for y0, y1 in r["regels_m"]:
                    for e, f, za, zc in ((a, a + 0.016, y0, y1), (c - 0.016, c, y0, y1), (a, c, y1 - 0.016, y1)):
                        B.sdoos(ds, DEUR, u + e, u + f, za, zc, -0.03, 0.008)
        B.sdoos(st, HARD, u - b / 2 - 0.2, u + b / 2 + 0.2, 0, t0, 0, 0.46)
    v.na.append(na)


def _topgevel(B, d, r, st):
    """De trapgevel op het risaliet, met het dakje erachter. st: het vlak van de lisenen van het risaliet."""
    t = r["topgevel"]
    m = _x(d, t["hart_u_m"])
    v0, dik = t["lijst_m"][1], t["dik_m"]
    w, z1 = t["romp_m"]
    sw, s0, s1 = t["schouder_m"]
    a, za, c, zc = t["schuin_m"]
    bh, bz = t["blok_m"]
    stukken = [[(m - w, v0), (m + w, v0), (m + w, z1), (m - w, z1)], [(m - sw, z1), (m + sw, z1), (m + sw, s0), (m - sw, s0)],
               [(m - a, s0), (m + a, s0), (m + a, za), (m - a, za)], [(m - a, za), (m + a, za), (m + c, zc), (m - c, zc)],
               [(m - bh, zc), (m + bh, zc), (m + bh, bz), (m - bh, bz)]]
    v = Vlak(B, st, m - sw, m + sw, v0, bz, t["banden_m"], stukken)
    for q, b, kr in t["nissen_m"]:
        for s in (-1, 1):
            gw.blindnis(m + s * q, b, v0 + 0.03, kr, b * 0.3, ring=0.14)(v)
    dg._luiknis(v, m, t)
    v.maak()
    rug = Stelsel(st.p(0, 0, -dik), -st.n)
    i0 = B.merk()
    B.vlak(BAK, [rug.p(-m - sw, v0), rug.p(-m + sw, v0), rug.p(-m + sw, bz), rug.p(-m - sw, bz)])
    gw.knip_omtrek(B, i0, rug, [[(-x, z) for x, z in reversed(p)] for p in stukken])
    for s in (-1, 1):
        for x, y0, y1 in ((w, v0, z1), (sw, z1, s0), (bh, zc, bz)):
            p = [st.p(m + s * x, y0, 0), st.p(m + s * x, y0, -dik), st.p(m + s * x, y1, -dik), st.p(m + s * x, y1, 0)]
            B.vlak(BAK, p if s > 0 else p[::-1])
        e, f = sorted((m + s * w, m + s * sw))
        B.vlak(STEEN, [st.p(e, z1, -dik), st.p(f, z1, -dik), st.p(f, z1, 0), st.p(e, z1, 0)])     # onderkant van de uitgekraagde schouder
        e, f = sorted((m + s * (a - 0.06), m + s * sw))
        gw.gestapeld(B, st, STEEN, e, f, -dik, 0, [(0.045, s0), (0.045, s0 + 0.05), (-0.01, s1)])
        e, f = sorted((m + s * t["zij_m"][0], m + s * t["zij_m"][1]))
        gw.gestapeld(B, st, STEEN, e, f, -dik, 0, [(0, bz), (0.05, t["zij_m"][2]), (0.05, t["zij_m"][2] + 0.05), (0.0, t["zij_m"][3])])
        if B.detail < 1:
            continue
        gw.deklijst(B, st, (m + s * a, za), (m + s * c, zc), t["deklijst_m"], -dik - 0.03, 0.06)
        gw.krulsteen(B, st, m + s * c, zc, 0.19, 0.22, -dik - 0.03, 0.075, s)
        for q, z in t["ankers_m"]:
            gw.sieranker(B, st, m + s * q, z, 0)
        if B.detail >= 2:                              # hoekstenen onder en boven in de schouder
            for q, y0, y1 in ((sw - 0.32, z1, z1 + 0.15), (sw - 0.21, s0 - 0.21, s0)):
                plaat(B, st, STEEN, *sorted((m + s * q, m + s * sw)), y0, y1, VLAK_BIJ + 0.004)
    B.vlak(STEEN, [st.p(m - bh, bz, 0), st.p(m + bh, bz, 0), st.p(m + bh, bz, -dik), st.p(m - bh, bz, -dik)])
    if "midden_m" in t:
        half, kap, top = t["midden_m"]
        gw.pinakel(B, st, m - half, m + half, bz, kap, top, -dik, 0)
    gw.wielanker(B, st, m + t["wielanker_m"][0], *t["wielanker_m"][1:3], 0, 0)
    # het zadeldakje tussen de topgevel en het schild van de uitbouw
    k = r["dak"]
    (xa, xb, yv, zv), (_, yn, zn) = k["voet_m"], k["nok_m"]
    half, zg, zk = t["dakje_m"]
    y0 = r["risaliet_y_m"] + dik
    tg = (zn - zv) / (yn - yv)

    def y(z):                                          # waar het schild op hoogte z ligt
        return yv + (z - zv) / tg
    for s in (-1, 1):
        x = m + s * half
        dk.dakvlak(B, [(x, y0, zg), (m, y0, zk), (m, y(zk), zk), (x, y(zg), zg)])
        p = [(x, y0, zv), (x, y(zv), zv), (x, y(zg), zg), (x, y0, zg)]
        B.vlak("lei", p if s > 0 else p[::-1])
    dk.nok(B, (m, y0, zk), (m, y(zk) + 0.06, zk), zk - 0.14, zk + 0.10, (zk - zg) / half)


def _uitbouwdak(B, d, r):
    """Zadeldak met een schild aan het plein; achteraan loopt het in het dak van de zaal."""
    k, zd = r["dak"], d["zaal"]["dak"]
    (xa, xb, ya, zv), (xm, yn, zn) = k["voet_m"], k["nok_m"]
    tz = (zd["nok_m"][1] - zd["voet_m"][1]) / (zd["nok_m"][0] - zd["voet_m"][0])

    def y(z):                                          # waar het dakvlak van de zaal op hoogte z ligt
        return zd["voet_m"][0] + (z - zd["voet_m"][1]) / tz
    dk.dakvlak(B, [(xa, ya, zv), (xm, yn, zn), (xm, y(zn), zn), (xa, y(zv), zv)])
    dk.dakvlak(B, [(xb, ya, zv), (xm, yn, zn), (xm, y(zn), zn), (xb, y(zv), zv)])
    dk.dakvlak(B, [(xa, ya, zv), (xb, ya, zv), (xm, yn, zn)])
    n0, n1 = k["nokband_m"]
    dk.nok(B, (xm, yn, zn), (xm, y(zn) + 0.1, zn), n0, n1, (zn - zv) / (xb - xm))
    if B.detail >= 2:                                  # loden kilgoten
        for x in (xa, xb):
            p0, p1 = Vector((x, y(zv), zv + 0.03)), Vector((xm, y(zn), zn + 0.03))
            q = Vector((0, -0.16, 0))
            e = Vector((0, 0.05, 0.05 * tz))
            dk.dakvlak(B, [p0 + q, p1 + q, p1 + e, p0 + e], LOOD)
    _dakraam(B, (xa, zv), (xm, zn), *k["dakraam_m"])
    s = r["schoorsteen"]
    y0, y1 = s["y_m"]
    if k["nokversiering"]:
        dk.kam(B, (xm, k["makelaar_y_m"] + 0.25, n1), (xm, y0, n1), *k["kam_m"])
        dk.kam(B, (xm, y1, n1), (xm, y(zn) + 0.1, n1), *k["kam_m"])
        dk.makelaar(B, xm, k["makelaar_y_m"], n0 + 0.2, k["makelaar_m"])
    # de schoorsteen: twee achtkante pijpen op één voet
    b = s["breedte_m"] / 2
    st = Stelsel((xm, 0, 0), VOOR)                     # d = -y
    v0, v1, v2 = s["voet_m"]
    gw.gestapeld(B, st, LOOD if B.detail else BAK, -b, b, -y1, -y0, [(0.012, s["lood_m"][0]), (0.012, s["lood_m"][1])])
    gw.gestapeld(B, st, STEEN if B.detail else BAK, -b, b, -y1, -y0, [(0, v0), (0, v1)])
    pd, top = s["pijp_m"]
    b0, b1 = s["band_m"]
    k0, k1 = s["kroon_m"]
    h = k1 - k0
    for a, c in ((y0, y0 + pd), (y1 - pd, y1)):
        if B.detail < 1:
            gw.gestapeld(B, st, BAK, -b, b, -c, -a, [(0, v1), (0, k1)])
            continue
        afk = (2 * b * 0.29, pd * 0.29)
        gw.afschuiningsblok(B, st, STEEN, -b, b, -c, -a, afk, v1, v2, v2 - v1 - 0.01)
        for mat, za, zb in ((BAK, v2, b0), (STEEN, b0, b1), (BAK, b1, k0)):
            gw.achtkant(B, st, mat, -b, b, -c, -a, afk, [(0.012 if mat == STEEN else 0, za), (0.012 if mat == STEEN else 0, zb)], deksel=False)
        gw.achtkant(B, st, STEEN, -b, b, -c, -a, afk, [(0.0, k0), (0.07, k0 + h * 0.06), (0.07, k0 + h * 0.18), (0.01, k0 + h * 0.78), (0.03, k0 + h * 0.84), (0.03, k1)])
        if B.detail >= 2:
            gw.achtkant(B, st, "roet", -b * 0.6, b * 0.6, -c + pd * 0.2, -a - pd * 0.2, (afk[0] * 0.6, afk[1] * 0.6), [(0, k1), (0, k1 + 0.004)])


def _dakraam(B, p, q, y, z, b, h):
    """Dakraam met een lichte zinken rand op het dakvlak van p naar q = (x, z); y, z = het hart, b x h = de maat op het vlak."""
    if B.detail < 1:
        return
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    op, uit = Vector(((q[0] - p[0]) / L, 0, (q[1] - p[1]) / L)), Vector((-(q[1] - p[1]) / L, 0, (q[0] - p[0]) / L))
    c = Vector((p[0] + (z - p[1]) * (q[0] - p[0]) / (q[1] - p[1]), y, z))

    def blok(mat, u0, u1, v0, v1, d0, d1):
        r = [[c + Vector((0, -u, 0)) + op * v + uit * e for u, v in ((u0, v0), (u1, v0), (u1, v1), (u0, v1))] for e in (d0, d1)]
        B.hex(mat, *r, rug=False)
    b, h, w = b / 2, h / 2, 0.09
    for u0, u1, v0, v1 in ((-b, -b + w, -h, h), (b - w, b, -h, h), (-b + w, b - w, -h, -h + w), (-b + w, b - w, h - w, h)):
        blok(ZINK, u0, u1, v0, v1, 0.0, 0.09)
    blok("glas", -b + w, b - w, -h + w, h - w, 0.0, 0.05)
    if B.detail >= 2:
        blok(ZINK, -0.015, 0.015, -h + w, h - w, 0.05, 0.065)


# ---------------------------------------------------------------- D2.3 luifel en laadplankier

def luifel(B, d):
    """Houten luifel op zeven consoles over de laaddeuren (doorsnede A-B)."""
    r = d["luifel"]
    y0 = d["zaal"]["y_m"][0]
    st = Stelsel((0, y0, 0), VOOR)                     # d = 0 op de voorkant van de lisenen
    a, b = (_x(d, u) for u in r["u_m"])
    zm = r["muur_m"]
    yv, zv = r["voor_m"]
    dv = y0 - yv
    dik = 0.05

    def rand(q):                                       # onderkant van het dak op afstand q van de gevel
        return zm + (zv - zm) * q / dv - dik
    p = [(-0.09, rand(-0.09)), (dv, rand(dv))]
    voor = [st.p(a, p[1][1], dv), st.p(b, p[1][1], dv), st.p(b, p[0][1], -0.09), st.p(a, p[0][1], -0.09)]
    top = [q + Vector((0, 0, dik)) for q in voor]
    dk.dakvlak(B, top, ZINK)
    B.vlak(PLANK, voor[::-1])
    for i in range(4):
        j = (i + 1) % 4
        B.vlak(VERF, [voor[i], voor[j], top[j], top[i]])
    g0, g1 = (_x(d, u) for u in r["goot_u_m"])
    ga, gb, gz0, gz1 = r["gootbak_m"]
    B.sdoos(st, ZINK, g0, g1, gz0, gz1, y0 - gb, y0 - ga, rug=True)
    if B.detail < 1:
        return
    r0, r1 = r["regel_m"]
    e = y0 - gb                                        # de regel ligt achter de goot
    B.sdoos(st, ZINK, g0 - 0.01, g1 + 0.01, gz1 - 0.04, gz1 + 0.012, y0 - ga - 0.03, y0 - ga + 0.025)
    B.sdoos(st, VERF, a - 0.02, b + 0.02, r0, r1, e + 0.02, e + 0.12, rug=True)
    for x in (a, b):                                   # de windveren aan de einden
        q = [(0, rand(0) - 0.10), (dv, rand(dv) - 0.10), (dv, rand(dv) + dik + 0.02), (0, rand(0) + dik + 0.02)]
        for s in (-1, 1):
            w = [st.p(x + s * 0.04, z, c) for c, z in q]
            B.vlak(VERF, w if s < 0 else w[::-1])
        for (c0, za), (c1, zb) in zip(q, q[1:] + q[:1]):
            B.vlak(VERF, [st.p(x - 0.04, za, c0), st.p(x + 0.04, za, c0), st.p(x + 0.04, zb, c1), st.p(x - 0.04, zb, c1)])
    zs, sb = r["stijl_m"]
    sz, sy = r["schoor_m"]
    for x in (_x(d, u) for u in r["consoles_u_m"]):
        s0, s1 = x - sb / 2, x + sb / 2
        B.sdoos(st, VERF, s0, s1, zs, rand(0.05) - 0.05, 0, 0.12)                             # stijl tegen de liseen
        _schuin(B, st, VERF, s0 + 0.01, s1 - 0.01, (0.0, rand(0) - 0.09), (e + 0.02, rand(e) - 0.09), 0.16)      # ligger onder het dakbeschot
        _schuin(B, st, VERF, s0 + 0.02, s1 - 0.02, (0.08, sz), (y0 - sy, rand(y0 - sy) - 0.14), 0.11)            # schoor
        if gw.fijn(B):                                 # de knop onder aan de stijl
            gw.gestapeld(B, st, VERF, s0 + 0.02, s1 - 0.02, 0.0, 0.10, [(0.0, zs - 0.10), (0.02, zs - 0.06), (0.0, zs - 0.02), (0.0, zs)])
    if B.detail < 2:
        return
    n, q0, q1 = r["sporen"]
    for i in range(n):                                 # de koppen van de sporen op de regel
        x = _x(d, q0 + (q1 - q0) * i / (n - 1))
        B.sdoos(st, VERF, x - 0.04, x + 0.04, r0 + 0.03, r1, e + 0.12, e + 0.17)
        if gw.fijn(B):
            _schuin(B, st, PLANK, x - 0.035, x + 0.035, (0.0, rand(0) - 0.045), (e, rand(e) - 0.045), 0.09)
    # het geschulpte beschot onder de windveer (doorsnede A-B)
    for x in (a, b):
        n = round((e - 0.1) / 0.17)
        for i in range(n):
            c0, c1 = 0.12 + (e - 0.1) * i / n, 0.12 + (e - 0.1) * (i + 1) / n
            onder = max(r0 + 0.03, 0)
            if min(rand(c0), rand(c1)) - 0.1 < onder + 0.08:
                break
            punt = [(c0, onder + 0.06), ((c0 + c1) / 2, onder), (c1, onder + 0.06), (c1, rand(c1) - 0.1), (c0, rand(c0) - 0.1)]
            for s in (-1, 1):
                w = [st.p(x + s * 0.012, z, c) for c, z in punt]
                B.vlak(PLANK, w if s < 0 else w[::-1])


def _schuin(B, st, mat, u0, u1, p, q, dik):
    """Balk in een vlak dwars op de gevel, van p naar q = (afstand tot de gevel, hoogte van de hartlijn)."""
    L = math.hypot(q[0] - p[0], q[1] - p[1])
    nd, nz = -(q[1] - p[1]) / L * dik / 2, (q[0] - p[0]) / L * dik / 2
    om = [(p[0] - nd, p[1] - nz), (q[0] - nd, q[1] - nz), (q[0] + nd, q[1] + nz), (p[0] + nd, p[1] + nz)]
    for u, s in ((u0, -1), (u1, 1)):
        w = [st.p(u, z, c) for c, z in om]
        B.vlak(mat, w if s < 0 else w[::-1])
    for (c0, z0), (c1, z1) in zip(om, om[1:] + om[:1]):
        B.vlak(mat, [st.p(u0, z0, c0), st.p(u0, z1, c1), st.p(u1, z1, c1), st.p(u1, z0, c0)][::-1])


def _vlonder(B, st, a, b, L, hoog, stijlen):
    """Een houten vloer van a tot b langs de gevel, L diep, op een balk met stijlen. hoog = onder- en bovenkant balk, bovenkant planken."""
    if B.detail < 1:
        return
    z0, z1, z2 = hoog
    if gw.fijn(B):
        n = 5
        for i in range(n):                             # losse planken langs de gevel
            B.sdoos(st, VLOER, a - 0.03, b + 0.03, z1, z2, L * i / n + 0.006 - (0.09 if i == 0 else 0), L * (i + 1) / n + (0.04 if i == n - 1 else -0.006), rug=True)
    else:
        B.sdoos(st, VLOER, a - 0.03, b + 0.03, z1, z2, -0.09, L + 0.04, rug=True)
    B.sdoos(st, VLOER, a, b, z0, z1, L - 0.10, L, rug=True)
    for x in stijlen:
        B.sdoos(st, VLOER, x - 0.05, x + 0.05, 0, z0, L - 0.10, L, rug=True)


def plankier(B, d):
    """Houten laadplankier voor de twee laaddeuren, met een trapje aan beide einden."""
    if B.detail < 1:
        return
    r = d["plankier"]
    st = Stelsel((0, d["zaal"]["y_m"][0], 0), VOOR)
    a, b = (_x(d, u) for u in r["u_m"])
    L, (z0, z1, z2), t = r["diep_m"], r["hoog_m"], r["trap_m"]
    _vlonder(B, st, a, b, L, r["hoog_m"], [_x(d, u) for u in r["stijlen_u_m"]])
    for s, x in ((-1, a), (1, b)):
        for q in (0.04, L - 0.04):                     # de bomen van het trapje
            p = [(x, z2), (x - s * 0.12, z0), (x + s * (t - 0.36), 0.001), (x + s * t, 0.001)]
            p = p if s < 0 else p[::-1]
            v = [st.p(u, z, q + 0.03) for u, z in p]
            w = [st.p(u, z, q - 0.03) for u, z in p]
            B.hex(VLOER, w, v)
        for h, e in ((0.31, x + s * (t * 0.34 - 0.13)), (0.15, x + s * (t * 0.68 - 0.13))):
            B.sdoos(st, VLOER, e - 0.12, e + 0.12, h - 0.04, h, 0.04, L - 0.04, rug=True)
