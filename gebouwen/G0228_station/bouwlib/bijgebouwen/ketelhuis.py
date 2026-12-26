"""Machine- en ketelgebouw (D3.1) met de aanbouw (D3.4) en de kolenbergplaats (D3.3), naar HUA 959-3215.

Een zaal van 10,5 x 19,9 m onder één leien zadeldak met windveren, met een open lantaarn (dakruiter) boven de
ketels. Anders dan de andere bijgebouwen is het zonder speklagen gemetseld. De toestand is die van de plattegrond die
op 11 september 1926 is bijgewerkt. Alle maten staan in gebouw.toml bij het bouwdeel ketelhuis.
"""
import math

from ..geo import Stelsel
from . import dakwerk as dk
from . import gevelwerk as gw
from .douanegebouw import ACHTER, LINKS, RECHTS, VOOR
from .gevelwerk import BAK, DEUR, HARD, HOUT, IJZER, LOOD, STEEN, VLAK_BIJ, ZINK, Vlak, boogvorm, gat, plaat, verdiept
from .ontdubbel import ontdubbel

VERF, LEI, ROET, PLANK = "windveer", "lei", "roet", "houtwerk_licht"
HEK = "vloerhout"        # ongeverfd hout van de schutting (C)
LAMEL = "houtwerk"       # de lange kanten van de dakruiter zijn op HUA 809779 zo donker als de leien
NIS = 0.12              # diepte van de vensternissen; op 1:100 niet te meten (C)


def ketelhuis(B, d):
    B.kies(d["naam"])
    voorgevel(B, d)
    perrongevel(B, d)
    noordgevel(B, d)
    zuidgevel(B, d)
    aanbouw(B, d)
    dak(B, d)
    dakruiter(B, d)
    kachelschoorsteen(B, d)
    toilet(B, d)
    kolenbergplaats(B, d)
    doorgang(B, d)
    ontdubbel(B)


def _dak_z(d, x):
    """Bovenkant van het hoofddak op X."""
    n, z = d["dak"]["nok_m"]
    return z - d["dak"]["helling"] * abs(x - n)


# ---------------------------------------------------------------- vensters, deuren en ronde lichten

def _raam(B, st, u, b, r, kol, onder, boven):
    """Houten kozijn met kleine ruiten. r = [onder, tussendorpel, boven]; kol, onder, boven = aantallen ruiten."""
    z0, zk, z1 = r
    gw.donker(B, st, u, b, z0, z1, -0.25)
    a, c, k = u - b / 2, u + b / 2, 0.075
    for x0, x1, y0, y1 in ((a, a + k, z0, z1), (c - k, c, z0, z1), (a + k, c - k, z0, z0 + k), (a + k, c - k, z1 - k, z1)):
        B.sdoos(st, HOUT, x0, x1, y0, y1, -0.07, 0.015)
    B.sdoos(st, HOUT, a, c, zk - 0.045, zk + 0.045, -0.07, 0.03)
    if B.detail < 2:
        return
    a, c = a + k, c - k

    def roe(x0, x1, y0, y1):
        if gw.fijn(B):
            B.sdoos(st, HOUT, x0, x1, y0, y1, -0.07, -0.03)
        else:
            plaat(B, st, HOUT, x0, x1, y0, y1, -0.04)
    for y0, y1, n in ((z0 + k, zk - 0.045, onder), (zk + 0.045, z1 - k, boven)):
        for i in range(1, kol):
            x = a + (c - a) * i / kol
            roe(x - 0.018, x + 0.018, y0, y1)
        for i in range(1, n):
            y = y0 + (y1 - y0) * i / n
            roe(a, c, y - 0.018, y + 0.018)


def _venster(v, u, r, voet=None, diep=NIS):
    """Venster in een nis onder een segmentboog; de nis loopt door tot de plint.

    r: breedte, geboorte, boog, ring, latei, kozijn, ruiten, dorpel, bank. voet: loopt de nis door tot de grond, dan is
    dit de onderkant en is er geen schuine bank."""
    B, st = v.B, v.st
    b, z, h = r["breedte_m"], r["geboorte_m"], r["boog_m"]
    kz, (b0, b1) = r["kozijn_m"], r["bank_m"]
    n = v.verdiep(gat(u, b, b0 if voet is None else voet, z, h, diep))
    kb = b - 0.03
    n.opening(gat(u, kb, kz[0], kz[2], 0, 0.07, "glas", HOUT), lambda: _raam(B, verdiept(st, diep), u, kb, kz, *r["ruiten"]))

    def na():
        gw.boogring(B, st, u, b, z, h, r["ring_m"], blokken=())
        ns = verdiept(st, diep)
        B.sdoos(ns, STEEN, u - b / 2, u + b / 2, *r["latei_m"], 0, 0.03)
        B.sdoos(ns, STEEN, u - b / 2, u + b / 2, r["dorpel_m"], kz[0], -0.05, 0.05)
        if voet is None:
            B.vlak(STEEN, [st.p(u - b / 2, b0, 0.03), st.p(u + b / 2, b0, 0.03), st.p(u + b / 2, b1, -diep), st.p(u - b / 2, b1, -diep)])
    v.na.append(na)
    return n


def _planken(B, st, u, b, z0, z, h, n, vleugels):
    """Deur van staande delen onder een segmentboog (h = 0: recht), in een kozijn van 0,07 m als er een boog boven zit."""
    if h and B.detail >= 1:
        k = 0.07
        rr = (b * b / 4 + h * h) / (2 * h)
        hart = z + h - rr
        zi = hart + math.sqrt((rr - k) ** 2 - (b / 2 - k) ** 2)
        kozijn = Vlak(B, verdiept(st, -0.05), u - b / 2, u + b / 2, z0, z + h, (), [boogvorm(u, b, z0, z, h, gw.bogen(B))], DEUR)
        b, h, z = b - 2 * k, z + h - k - zi, zi
        kozijn.opening(gat(u, b, z0, z, h, 0.05, gw.OPEN, DEUR))
        kozijn.maak()
    w = Vlak(B, st, u - b / 2, u + b / 2, z0, z + h, (), [boogvorm(u, b, z0, z, h, gw.bogen(B))] if h else None, DEUR)
    w.maak()
    if B.detail < 2:
        return
    tot = n * vleugels
    for i in range(1, tot):
        x = u - b / 2 + b * i / tot
        top = z + (h * (1 - (2 * (x - u) / b) ** 2) if h else 0) - 0.01
        half = 0.010 if vleugels == 2 and i == n else 0.006
        plaat(B, st, ROET, x - half, x + half, z0, top, 0.004)
    if not gw.fijn(B):
        return
    for s in ((-1, 1) if vleugels == 2 else (1,)):     # gehengen en een klink
        rand = u + s * b / 2
        for y in (z0 + 0.35, z0 + (z - z0) * 0.8):
            B.sdoos(st, IJZER, rand, rand - s * b / vleugels * 0.62, y - 0.022, y + 0.022, 0, 0.012)
    x = u + 0.07 if vleugels == 2 else u - b / 2 + 0.1
    B.sdoos(st, IJZER, x - 0.02, x + 0.02, z0 + 1.0, z0 + 1.16, 0, 0.03)


def _deur(v, r, u, diep=0.14):
    """Plankendeur in een opening onder een segmentboog, met eventueel een bovenlicht boven een kalf."""
    B, st = v.B, v.st
    b, z0, z, h = r["breedte_m"], r["drempel_m"], r["geboorte_m"], r["boog_m"]
    v.opening(gat(u, b, z0, z, h, diep))
    ds = verdiept(st, diep)

    def na():
        gw.boogring(B, st, u, b, z, h, r["ring_m"], blokken=())
        B.sdoos(st, HARD, u - b / 2, u + b / 2, z0 - 0.1, z0 + 0.02, -diep, 0.03)
        if "kalf_m" not in r:
            _planken(B, ds, u, b, z0, z, h, r["planken"], r["vleugels"])
            return
        k0, k1 = r["kalf_m"]
        _planken(B, ds, u, b, z0, k0, 0, r["planken"], r["vleugels"])
        B.vlak("glas", [ds.p(x, y, -0.02) for x, y in boogvorm(u, b, k1, z, h, gw.bogen(B))])
        B.sdoos(ds, HOUT, u - b / 2, u + b / 2, k0, k1, -0.05, 0.05)
    v.na.append(na)


def _rondlicht(B, st, u, z, glas, kozijn, kruis):
    """Rond venster: een ring van hout met een vierkant in het midden en vier schuine roeden naar de hoeken."""
    n = 32 if gw.fijn(B) else 16

    def p(r, k, dd):
        w = 2 * math.pi * k / n
        return st.p(u + r * math.cos(w), z + r * math.sin(w), dd)
    B.vlak("glas", [p(glas, k, -0.06) for k in range(n)])
    B.vlak(ROET, [p(glas, k, -0.2) for k in range(n)])
    for k in range(n):
        B.vlak(HOUT, [p(glas, k + 1, 0), p(glas, k, 0), p(kozijn, k, 0), p(kozijn, k + 1, 0)])
        B.vlak(HOUT, [p(glas, k, 0), p(glas, k + 1, 0), p(glas, k + 1, -0.06), p(glas, k, -0.06)])
    if B.detail < 2:
        return
    a, c = kruis
    f = glas * math.sqrt(0.5)
    for s, t in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
        gw.lint(B, st, HOUT, [(u + s * a, z + t * c), (u + s * f, z + t * f)], 0.045, -0.025)
    for x0, x1, y0, y1 in ((-a - .03, a + .03, -c - .03, -c + .03), (-a - .03, a + .03, c - .03, c + .03), (-a - .03, -a + .03, -c, c), (a - .03, a + .03, -c, c)):
        if gw.fijn(B):
            B.sdoos(st, HOUT, u + x0, u + x1, z + y0, z + y1, -0.06, -0.02)
        else:
            plaat(B, st, HOUT, u + x0, u + x1, z + y0, z + y1, -0.02)


def _oculus(v, r):
    """Rond venster in een gemetselde ring, in het vlak van de gevel."""
    B, st = v.B, v.st
    u, z, k = r["u"], r["z_m"], r["kozijn_m"]
    o = gat(u, 2 * k, z - k, z + k, 0, 0.10) | {"rond": True, "glas": gw.OPEN}

    def na():
        _rondlicht(B, verdiept(st, 0.10), u, z, r["glas_m"], k, r["kruis_m"])
        _ring(B, st, u, z, k, r["ring_m"], VLAK_BIJ)
    v.opening(o, na)


def _ring(B, st, u, z, r0, r1, dd):
    n = 32 if gw.fijn(B) else 16
    for k in range(n):
        a, b = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        B.vlak(BAK, [st.p(u + r * math.cos(w), z + r * math.sin(w), dd) for r, w in ((r0, b), (r0, a), (r1, a), (r1, b))])


# ---------------------------------------------------------------- de twee topgevels

def _trapveld(B, st, a, b, ref, r, uit, top, midden=False):
    """De getrapte bovenkant van een verdiept veld: per trede een blok van drie uitgekraagde lagen, met erboven het
    vlak van de lisenen tot onder het dak.

    a, b: het veld; ref: +1 als het veld naar b toe oploopt; r = [aantal, onderkant van het laagste blok, sprong, hoogte];
    top(u): hoogte van de dakrand."""
    n, z0, sprong, hoog = r
    w = (b - a) / n
    laag = [(n // 2 - abs(k - n // 2)) if midden else (k if ref > 0 else n - 1 - k) for k in range(n)]
    z = [z0 + sprong * i for i in laag]
    lagen = ((0.0, 0.38, 0.35), (0.38, 0.7, 0.68), (0.7, 1.0, 1.0)) if gw.fijn(B) else ((0.0, 1.0, 1.0),)
    for k in range(n):
        ua, ub = a + k * w, a + (k + 1) * w
        for f0, f1, e in lagen:
            B.sdoos(st, BAK, ua, ub, z[k] + hoog * f0, z[k] + hoog * f1, 0, uit * e)
        y = z[k] + hoog
        kap = [(ub, top(ub)), (ua, top(ua))]
        if midden and k == n // 2:
            m = (a + b) / 2
            kap.insert(1, (m, top(m)))
        B.vlak(BAK, [st.p(ua, y, uit), st.p(ub, y, uit)] + [st.p(u, h, uit) for u, h in kap])
        for q, kant in ((k - 1, 1), (k + 1, -1)):      # de zijkant naar een lager liggend veld
            if 0 <= q < n and z[q] > z[k]:
                x = ua if kant > 0 else ub
                v = [st.p(x, y, 0), st.p(x, y, uit), st.p(x, z[q] + hoog, uit), st.p(x, z[q] + hoog, 0)]
                B.vlak(BAK, v if kant < 0 else v[::-1])


def _topgevel(B, d, g, st, sgn, plint_, vul):
    """Topgevel met vier lisenen en drie velden. sgn: u = sgn * x. vul(v): de openingen."""
    uit = d["liseen_uit_m"]
    x0, x1 = d["x_m"]
    nx, nz = d["dak"]["nok_m"]

    def top(u):
        return _dak_z(d, sgn * u) - 0.03
    u0, u1 = sorted((sgn * x0, sgn * x1))
    v = Vlak(B, st, u0, u1, 0, nz - 0.03, (), [[(u0, 0), (u1, 0), (u1, top(u1)), (sgn * nx, nz - 0.03), (u0, top(u0))]])
    vul(v)
    v.maak()
    if B.detail < 1:
        return []
    lis = sorted(tuple(sorted((sgn * a, sgn * b))) for a, b in g["lisenen_x_m"])
    for a, b in lis:
        laag = min(top(a), top(b))
        gw.liseen(B, st, a, b, laag, uit, (), (*plint_, 0.055, 0.055))
        B.vlak(BAK, [st.p(a, laag, uit), st.p(b, laag, uit), st.p(b, top(b), uit), st.p(a, top(a), uit)])
    velden = [(p[1], q[0]) for p, q in zip(lis, lis[1:])]
    for i, (a, b) in enumerate(velden):
        _trapveld(B, st, a, b, 1 if i == 0 else -1, g["trap_midden_m" if i == 1 else "trap_zij_m"], uit, top, i == 1)
    return velden


def voorgevel(B, d):
    g = d["voorgevel"]
    uit = d["liseen_uit_m"]
    st = Stelsel((0, d["y_m"][0] + uit, 0), VOOR)      # u = x
    w, n = g["venster"], g["nis"]

    def vul(v):
        for x in w["x_m"]:
            _venster(v, x, w)
        diep = 0.10
        q = v.verdiep(gat(n["x_m"], 2 * n["half_m"], n["bank_m"][0], n["kruin_z_m"], n["half_m"], diep))
        _venster(q, n["venster_x_m"], w | {"bank_m": n["venster_bank_m"]}, diep=0.10)
        k = n["kozijn_m"]
        ns = verdiept(st, diep)
        z = n["kruin_z_m"]
        q.opening(gat(n["x_m"], 2 * k, z - k, z + k, 0, 0.08) | {"rond": True, "glas": gw.OPEN},
                  lambda: _rondlicht(B, verdiept(ns, 0.08), n["x_m"], z, n["glas_m"], k, n["kruis_m"]))

        def na():
            h, (b0, b1), x = n["half_m"], n["bank_m"], n["x_m"]
            gw.boogring(B, st, x, 2 * h, z, h, n["ring_m"], blokken=())
            B.vlak(STEEN, [st.p(x - h, b0, 0.03), st.p(x + h, b0, 0.03), st.p(x + h, b1, -diep), st.p(x - h, b1, -diep)])
        v.na.append(na)

    velden = _topgevel(B, d, g, st, 1, d["plint_plein_m"], vul)
    for a, b in velden:
        gw.plint(B, st, a, b, *d["plint_plein_m"])
    if B.detail >= 2:
        for r in g["roosters_m"]:
            _rooster(B, st, *r, 0.075)


def _rooster(B, st, u, b, z0, z1, dd):
    """Rechthoekig luchtrooster naar de kelder, van gekruiste ijzeren strips in een lijst."""
    a, c = u - b / 2, u + b / 2
    plaat(B, st, ROET, a, c, z0, z1, dd)
    for x0, x1, y0, y1 in ((a, a + 0.03, z0, z1), (c - 0.03, c, z0, z1), (a, c, z0, z0 + 0.03), (a, c, z1 - 0.03, z1)):
        B.sdoos(st, IJZER, x0, x1, y0, y1, 0.0, dd + 0.015)
    if not gw.fijn(B):
        return
    h = z1 - z0
    stap = 0.11
    for s in (-1, 1):
        for k in range(1, int((b + h) / stap)):        # lijnen onder 45 graden, geknipt op de lijst
            e = k * stap
            p, q = (max(0.0, e - h), min(h, e)), (min(b, e), max(0.0, e - b))
            gw.lint(B, st, IJZER, [((a + x) if s > 0 else (c - x), z0 + y) for x, y in (p, q)], 0.014, dd + 0.008)


def perrongevel(B, d):
    g = d["perrongevel"]
    uit = d["liseen_uit_m"]
    st = Stelsel((0, d["y_m"][1] - uit, 0), ACHTER)    # u = -x
    r, o = g["deur"], g["oculus"]

    def vul(v):
        _deur(v, r, -r["x_m"])
        _oculus(v, o | {"u": -o["x_m"]})

    velden = _topgevel(B, d, g, st, -1, d["plint_perron_m"], vul)
    if B.detail < 1:
        return
    deur = (-r["x_m"] - r["breedte_m"] / 2, -r["x_m"] + r["breedte_m"] / 2)
    p = d["perronlijst"]
    lijst = p["profiel_m"][-1][1]
    b0, b1 = g["band_m"]
    for a, b in velden:
        gw.plint(B, st, a, b, *d["plint_perron_m"], gaten=[deur])
        plaat(B, st, BAK, a, b, lijst, b0, uit)        # tussen de lijst en de velden erboven
        B.vlak(HARD, [st.p(a, b0, uit + 0.02), st.p(b, b0, uit + 0.02), st.p(b, b1, 0.004), st.p(a, b1, 0.004)])
    gw.tandlijst(B, st, -p["x_m"][1], -p["x_m"][0], p, uit)
    for x in d["wandconsole"]["x_m"]:
        gw.wandconsole(B, st, -x, d["wandconsole"], uit)
    x, z0, z1, b = g["regenpijp_m"]
    n = 8 if gw.fijn(B) else 5
    B.staaf(ZINK, st.p(-x, 0, uit + 0.07), st.p(-x, z0, uit + 0.07), 0.05, n)
    h = b / 2
    B.hex(ZINK, [st.p(-x - 0.06, z0 - 0.08, uit), st.p(-x + 0.06, z0 - 0.08, uit), st.p(-x + h, z0 + 0.08, uit), st.p(-x - h, z0 + 0.08, uit)],
          [st.p(-x - 0.06, z0 - 0.08, uit + 0.14), st.p(-x + 0.06, z0 - 0.08, uit + 0.14), st.p(-x + h, z0 + 0.08, uit + 0.2), st.p(-x - h, z0 + 0.08, uit + 0.2)])
    B.sdoos(st, ZINK, -x - h, -x + h, z0 + 0.08, z1, 0, uit + 0.2)


# ---------------------------------------------------------------- de zijgevels

def _houten_goot(B, st, u0, u1, r, tanden, kop=(0.0, 0.0)):
    """Geprofileerde houten goot met een rij baksteentanden eronder. kop = zoveel steekt de goot aan elk einde uit."""
    if B.detail < 1:
        return
    for z0, z1, e in r:
        B.sdoos(st, VERF, u0 - kop[0], u1 + kop[1], z0, z1, 0, e)
    z1, e = r[-1][1], r[-1][2]
    B.vlak(ZINK, [st.p(u0 - kop[0], z1 + 0.004, 0), st.p(u0 - kop[0], z1 + 0.004, e), st.p(u1 + kop[1], z1 + 0.004, e), st.p(u1 + kop[1], z1 + 0.004, 0)])
    t0, t1, uit, hoh = tanden
    if not gw.fijn(B):
        B.sdoos(st, BAK, u0, u1, (t0 + t1) / 2, t1, 0, uit)
        return
    u0, u1 = u0 + 0.1, u1 - 0.1
    n = round((u1 - u0) / hoh)
    w = (u1 - u0) / n
    for k in range(n):
        B.sdoos(st, BAK, u0 + (k + 0.25) * w, u0 + (k + 0.75) * w, t0, t1, 0, uit)


def _klossen(B, d, st, x, r):
    """Klosjes onder de einden van de goot, op de hoek: aan de lange gevel en om de hoek onder het overstek."""
    if not gw.fijn(B):
        return
    z0, z1, e, b = r
    y0, y1 = d["y_m"]
    for y, n in ((y0, VOOR), (y1, ACHTER)):
        if x < d["dak"]["nok_m"][0] and n == VOOR:         # daar zit de aanbouw
            continue
        kop = Stelsel((0, y, 0), n)
        s = 1 if x > d["dak"]["nok_m"][0] else -1
        for q, u, w, top in ((st, st.u.y * y, st.u.y * (1 if n == VOOR else -1), d["dak"]["goot_m"][0][0]), (kop, kop.u.x * x, -s * kop.u.x, z1)):
            a, c = sorted((u, u + w * b))
            m = (z0 + top) / 2
            B.hex(VERF, [q.p(a, z0, 0), q.p(c, z0, 0), q.p(c, m, 0), q.p(a, m, 0)], [q.p(a, z0, 0.02), q.p(c, z0, 0.02), q.p(c, m, e * 0.6), q.p(a, m, e * 0.6)])
            B.sdoos(q, VERF, a, c, m, top, 0, e)


def noordgevel(B, d):
    g, k = d["noordgevel"], d["dak"]
    x = d["x_m"][1]
    y0, y1 = d["y_m"]
    st = Stelsel((x, 0, 0), RECHTS)                    # u = y
    top = _dak_z(d, x) - 0.03
    v = Vlak(B, st, y0 + 0.004, y1 - 0.004, 0, top)
    w, lk, q = g["venster"], g["luik"], g["deur"]
    gaten = []
    for (y, b), luik in zip(g["vensters_y_m"], g["kolenluik"]):
        n = _venster(v, y, w | {"breedte_m": b}, voet=0.0 if luik else None)
        if luik:
            gaten.append((y - b / 2, y + b / 2))
            _kolenluik(n, y, lk)
    # de deur zit in dezelfde nis als de vensters, met een bovenlicht
    b = q["breedte_m"]
    n = v.verdiep(gat(q["y_m"], b, q["drempel_m"], w["geboorte_m"], w["boog_m"], NIS))
    gaten.append((q["y_m"] - b / 2, q["y_m"] + b / 2))
    k0, k1 = q["kalf_m"]
    z1 = w["latei_m"][0]
    n.opening(gat(q["y_m"], b - 0.03, q["drempel_m"], z1, 0, 0.07, gw.OPEN, HOUT))

    def na():
        y = q["y_m"]
        ns = verdiept(st, NIS)
        ds = verdiept(ns, 0.07)
        gw.boogring(B, st, y, b, w["geboorte_m"], w["boog_m"], w["ring_m"], blokken=())
        B.sdoos(ns, STEEN, y - b / 2, y + b / 2, *w["latei_m"], 0, 0.03)
        _planken(B, ds, y, b - 0.03, q["drempel_m"], k0, 0, q["planken"], 1)
        B.sdoos(ds, HOUT, y - b / 2, y + b / 2, k0, k1, 0, 0.08)
        plaat(B, ds, "glas", y - b / 2, y + b / 2, k1, z1, 0.0)
        kol, rij = q["ruiten"]
        a, c = y - b / 2 + 0.015, y + b / 2 - 0.015
        for i in range(kol + 1):
            u = a + (c - a) * i / kol
            plaat(B, ds, HOUT, max(a, u - 0.03), min(c, u + 0.03), k1, z1, 0.02)
        for i in range(1, rij + 1):
            z = k1 + (z1 - k1) * i / rij
            plaat(B, ds, HOUT, a, c, z - (0.06 if i == rij else 0.02), z if i == rij else z + 0.02, 0.022)
        B.sdoos(st, HARD, y - b / 2, y + b / 2, q["drempel_m"] - 0.12, q["drempel_m"] + 0.02, -NIS - 0.07, 0.03)
    v.na.append(na)
    # het venster van 1926: rechthoekig, met een doorgaande stenen dorpel
    r = g["raam"]
    kz = r["kozijn_m"]
    v.opening(gat(r["y_m"], r["breedte_m"], kz[0], kz[2], 0, 0.12, "glas"), lambda: _raam(B, verdiept(st, 0.05), r["y_m"], r["breedte_m"], kz, *r["ruiten"]))
    v.na.append(lambda: B.sdoos(st, HARD, *r["dorpel_m"], kz[0] - 0.09, kz[0], -0.05, 0.06))
    v.na.append(lambda: B.sdoos(st, BAK, r["y_m"] - r["breedte_m"] / 2 - 0.1, r["y_m"] + r["breedte_m"] / 2 + 0.1, kz[2], kz[2] + 0.22, 0, VLAK_BIJ))
    v.maak()
    if B.detail < 1:
        return
    s = d["plint_sprong_y_m"]
    gw.plint(B, st, y0, s, *d["plint_plein_m"], 0.055)
    gw.plint(B, st, s, y1, *d["plint_perron_m"], 0.055, gaten=gaten)
    _houten_goot(B, st, y0, y1, k["goot_m"], k["goottanden_m"], (y0 - k["y_m"][0], k["y_m"][1] - y1))
    _klossen(B, d, st, x, k["klos_m"])


def _kolenluik(v, u, r):
    """Opening naar de kelder onder een vensternis, met een gemetselde boog en een zwart luik."""
    B, st = v.B, v.st
    b, z0, z, h = r["breedte_m"], r["onder_m"], r["geboorte_m"], r["boog_m"]
    v.opening(gat(u, b, z0, z, h, 0.12, ROET))

    def na():
        gw.boogring(B, st, u, b, z, h, r["ring_m"], blokken=())
        B.sdoos(st, HARD, u - b / 2, u + b / 2, r["dorpel_m"], z0, -0.1, 0.04)
        if B.detail >= 2:
            B.sdoos(st, IJZER, u - b / 2, u + b / 2, z0, z + h * 0.6, -0.11, -0.09)
    v.na.append(na)


def zuidgevel(B, d):
    g, k = d["zuidgevel"], d["dak"]
    x = d["x_m"][0]
    y1, ya = d["y_m"][1], d["aanbouw"]["y_m"][1]
    st = Stelsel((x, 0, 0), LINKS)                     # u = -y
    top = _dak_z(d, x) - 0.03
    v = Vlak(B, st, -y1 + 0.004, -ya, 0, top)
    p, q = g["portaal"], g["deur"]
    diep = 0.11
    # de nis met de overgebleven deur
    n = v.verdiep(gat(-p["y_m"], p["breedte_m"], 0.0, p["geboorte_m"], p["boog_m"], diep))
    _deur(n, q, -q["y_m"])
    v.na.append(lambda: gw.boogring(B, st, -p["y_m"], p["breedte_m"], p["geboorte_m"], p["boog_m"], p["ring_m"], blokken=()))
    # het veld dat in 1926 is dichtgezet, onder de balken
    va, vb = g["veld_y_m"]
    b0, b1, z0, z1 = g["balk_m"]
    v.opening(gat(-(va + vb) / 2, vb - va, 0.0, z0, 0, diep, BAK))
    v.opening(gat(-(b0 + b1) / 2, b1 - b0, z0, z1, 0, 0.07, IJZER, IJZER))
    v.maak()
    if B.detail < 1:
        return
    for za, zb in ((z0, z0 + 0.025), (z1 - 0.025, z1)):     # de flenzen
        B.sdoos(st, IJZER, -b1, -b0, za, zb, -0.07, 0.006)
    pl, laag = d["plint_perron_m"], g["plint_veld_m"]
    nis = (-p["y_m"] - p["breedte_m"] / 2, -p["y_m"] + p["breedte_m"] / 2)
    gw.plint(B, st, -y1, -ya, *pl, 0.055, gaten=[nis, (-vb, -va)])
    ns = verdiept(st, diep)
    gw.plint(B, ns, *nis, *laag, 0.05, gaten=[(-q["y_m"] - q["breedte_m"] / 2, -q["y_m"] + q["breedte_m"] / 2)])
    gw.plint(B, ns, -vb, -va, *laag, 0.05)
    _houten_goot(B, st, -y1, -ya, k["goot_m"], k["goottanden_m"], (k["y_m"][1] - y1, 0.1))
    _klossen(B, d, st, x, k["klos_m"])


# ---------------------------------------------------------------- D3.4 aanbouw

def _aanbouw_z(d, x):
    """Bovenkant van het dak van de aanbouw: het hoofddak loopt er met een knik in door."""
    k, a = d["dak"], d["aanbouw"]
    return _dak_z(d, k["voet_x_m"][0]) - a["helling"] * (k["voet_x_m"][0] - x)


def aanbouw(B, d):
    a = d["aanbouw"]
    x0, x1 = a["x_m"], d["x_m"][0]
    y0, y1 = a["y_m"]
    st = Stelsel((x0, 0, 0), LINKS)                    # u = -y
    v = Vlak(B, st, -y1, -y0, 0, _aanbouw_z(d, x0) - 0.03)
    for r in (a["smal"], a["breed"]):
        _venster(v, -r["y_m"], r)
    _deur(v, a["deur"], -a["deur"]["y_m"])
    v.maak()
    # de twee korte kanten, aan het plein met het kleine venster
    vs = Stelsel((0, y0, 0), VOOR)
    ac = Stelsel((0, y1, 0), ACHTER)
    r = a["luik"]
    for s, sgn in ((vs, 1), (ac, -1)):
        def z(u, sgn=sgn):
            return _aanbouw_z(d, sgn * u) - 0.03
        ua, ub = sorted((sgn * x0, sgn * x1))
        w = Vlak(B, s, ua, ub, 0, max(z(ua), z(ub)), (), [[(ua, 0), (ub, 0), (ub, z(ub)), (ua, z(ua))]])
        if sgn > 0:
            w.opening(gat(r["x_m"], r["breedte_m"], r["onder_m"], r["boven_m"], 0, 0.14, "glas"), lambda: _luik(B, vs, r))
        w.maak()
    if B.detail < 1:
        return
    q = a["deur"]
    gw.plint(B, st, -y1, -y0, *a["plint_m"], 0.055, gaten=[(-q["y_m"] - q["breedte_m"] / 2, -q["y_m"] + q["breedte_m"] / 2)])
    gw.plint(B, vs, x0 - 0.055, x1, *a["plint_m"], 0.055)
    gw.plint(B, ac, -x1, -x0 + 0.055, *a["plint_m"], 0.055)
    _houten_goot(B, st, -y1, -y0, a["goot_m"], a["goottanden_m"], (0.1, y0 - d["dak"]["y_m"][0]))


def _luik(B, st, r):
    """Klein vierkant venster met drie ijzeren staven, een rollaag en een stenen dorpel."""
    u, b, z0, z1 = r["x_m"], r["breedte_m"], r["onder_m"], r["boven_m"]
    B.sdoos(st, BAK, u - b / 2 - 0.02, u + b / 2 + 0.02, z1, z1 + r["rollaag_m"], 0, VLAK_BIJ)
    du, db, dz = r["dorpel_m"]
    B.sdoos(st, HARD, du - db / 2, du + db / 2, dz, z0, -0.05, 0.04)
    for i in range(1, 4):
        x = u - b / 2 + b * i / 4
        B.staaf(IJZER, st.p(x, z0, -0.06), st.p(x, z1, -0.06), 0.012, 6 if gw.fijn(B) else 3)
    k = 0.05
    for xa, xb, za, zb in ((u - b / 2, u - b / 2 + k, z0, z1), (u + b / 2 - k, u + b / 2, z0, z1), (u - b / 2, u + b / 2, z0, z0 + k), (u - b / 2, u + b / 2, z1 - k, z1)):
        B.sdoos(st, HOUT, xa, xb, za, zb, -0.14, -0.10)


# ---------------------------------------------------------------- het dak

# De voluut aan het einde van een windveer, in stralen: de buitenrand van de band per 45 graden, van links onderlangs naar binnen.
VOLUUT = (1.08, 1.0, 0.95, 0.93, 0.93, 0.93, 0.93, 0.75, 0.52, 0.42, 0.30)


def _voluut(B, st, u, z, r, s, voet=0.9):
    """Het uitgezaagde einde van het bord: een band die onderlangs en over de top naar binnen draait, met een blad bij de aanzet.

    voet = waar de onderlijsten eindigen, in stralen voor het hart; het blad schuift mee."""
    n = 3 if gw.fijn(B) else 1                         # stappen per 45 graden
    hoog, laag, rug = 0.030, 0.006, -0.05

    def p(a, b, d):
        return st.p(u + s * a * r, z + b * r, d)

    def vl(v):
        B.vlak(VERF, v if s > 0 else v[::-1])

    def straal(i):
        k, t = divmod(i / n, 1)
        k = int(k)
        return VOLUUT[k] * (1 - t) + VOLUUT[k + 1] * t if k + 1 < len(VOLUUT) else (VOLUUT[k] if k + 1 == len(VOLUUT) else 0.0)

    def op(i, q, d):
        w = math.pi * (1 + i / n / 4)
        return p(q * math.cos(w), q * math.sin(w), d)

    om, top = 8 * n, 6 * n
    rand = [(i, straal(i)) for i in range(top + 1)]
    vl([op(i, q, laag) for i, q in rand] + [p(-0.55, 1.05, laag), p(-1.2, 0.9, laag)])
    vl(([op(i, q, rug) for i, q in rand] + [p(-0.55, 1.05, rug), p(-1.2, 0.9, rug)])[::-1])
    for (i, q), (j, w) in zip(rand, rand[1:]):
        vl([op(i, q, rug), op(j, w, rug), op(j, w, hoog if gw.fijn(B) else laag), op(i, q, hoog if gw.fijn(B) else laag)])
    if not gw.fijn(B):
        return

    def binnen(i):
        return max(0.0, straal(i + om) + 0.11 if i + om <= 10 * n else 0.0)
    for i in range(10 * n):
        o0, o1, b0, b1 = straal(i), straal(i + 1), binnen(i), binnen(i + 1)
        if i >= top + n:                               # de band loopt spits toe in het oog
            b0, b1 = 0.0, 0.0
        vl([op(i, o0, hoog), op(i + 1, o1, hoog), op(i + 1, b1, hoog), op(i, b0, hoog)] if max(b0, b1) > 0 else [op(i, o0, hoog), op(i + 1, o1, hoog), p(0, 0, hoog)])
        if i >= top:
            vl([op(i, o0, laag), op(i + 1, o1, laag), op(i + 1, o1, hoog), op(i, o0, hoog)])
        if max(b0, b1) > 0:
            vl([op(i + 1, b1, laag), op(i, b0, laag), op(i, b0, hoog), op(i + 1, b1, hoog)])
    # de aanzet uit het bord, en het blad op de plek waar de band de onderlijst verlaat
    vl([p(-1.08, 0, hoog), p(-binnen(0), 0, hoog), p(-0.55, 1.05, laag), p(-1.45, 1.0, laag)])
    blad = [(-2.25, 1.25), (-1.45, 0.45), (-1.02, -0.30), (-1.08, 0.05), (-1.30, 0.60), (-1.60, 1.15), (-1.90, 1.38), (-2.10, 1.36)]
    blad = [(x + 0.9 - voet, y) for x, y in blad]
    vl([p(x, y, 0.045) for x, y in blad])
    for (xa, ya), (xb, yb) in zip(blad, blad[1:] + blad[:1]):
        vl([p(xa, ya, -0.10), p(xb, yb, -0.10), p(xb, yb, 0.045), p(xa, ya, 0.045)])


def _windveer(B, st, van, tot, stroken, krul=None):
    """Windveer langs een dakrand, van het punt `van` (hoog) naar `tot` (laag), beide (u, z) op de bovenkant van het dak.

    stroken = [[van, tot onder de dakrand, voor het bord uit], ...]; krul = (u, z, straal): de voluut aan het einde."""
    if B.detail < 1:
        return
    (ua, za), (ub, zb) = van, tot
    s = 1 if ub > ua else -1
    tg = (zb - za) / (ub - ua)

    def dakz(u):
        return za + tg * (u - ua)
    if B.detail < 2 or not gw.fijn(B):                 # in het webmodel een bord met een lijst erboven
        stroken = [stroken[0], [stroken[1][0], stroken[-1][1], 0.0]]
    bord = len(stroken) // 2
    voet = krul[3] if krul is not None and len(krul) > 3 else 0.9
    for i, (h0, h1, e) in enumerate(stroken):
        # de bovenste lijst loopt tot boven het hart van de voluut, het bord gaat erin over en de onderste lijsten lopen ertegen
        f = 0.0 if i < bord else 0.6 if i == bord else voet
        eind = ub if krul is None else krul[0] - s * krul[2] * f
        p = [(ua, za - h1), (eind, dakz(eind) - h1), (eind, dakz(eind) - h0), (ua, za - h0)]
        if s < 0:
            p = [p[1], p[0], p[3], p[2]]
        B.hex(VERF, [st.p(u, z, -0.02 if i == 0 else e - 0.05) for u, z in p], [st.p(u, z, e) for u, z in p], rug=False)
    if krul is not None:
        _voluut(B, st, *krul[:3], s, voet)


def _leien(B, hoog, laag, y0, y1, wip, kops=(0.45, 0.2)):
    """Dakvlak tussen de lijnen hoog en laag, beide (x, z). Langs de windveren lopen de leien over een smalle strook omhoog.

    kops = lengte en diepte van het plankje dat de kopse kant boven de voluut dichtzet."""
    (xa, za), (xb, zb) = hoog, laag
    if B.detail < 1:
        dk.dakvlak(B, [(xa, y0, za), (xa, y1, za), (xb, y1, zb), (xb, y0, zb)])
        return
    w, h = wip
    for a, b, ha, hb in ((y0, y0 + w, h, 0), (y0 + w, y1 - w, 0, 0), (y1 - w, y1, 0, h)):
        dk.dakvlak(B, [(xa, a, za + ha), (xa, b, za + hb), (xb, b, zb + hb), (xb, a, zb + ha)])
        if ha or hb:                                   # het open einde bij de goot, dichtgezet met een plankje
            v = [(xb, a, zb - 0.08), (xb, b, zb - 0.08), (xb, b, zb + hb), (xb, a, zb + ha)]
            B.vlak(VERF, v if xb > xa else v[::-1])
            y = a + 0.01 if ha else b - 0.01           # en de kopse kant ervan, boven de voluut
            lang, diep = kops
            xc = xb - math.copysign(lang, xb - xa)
            zc = zb + (za - zb) * (xb - xc) / (xb - xa)
            v = [(xc, y, zc - diep), (xb, y, zb - diep), (xb, y, zb + h), (xc, y, zc + h)]
            B.vlak(VERF, v if (xb > xc) == bool(ha) else v[::-1])


def dak(B, d):
    k, a = d["dak"], d["aanbouw"]
    nx, nz = k["nok_m"]
    y0, y1 = k["y_m"]
    xl, xr = k["voet_x_m"]
    zv = _dak_z(d, xl)
    ya = a["y_m"][1] + 0.10                            # tot hier loopt het dak over de aanbouw door
    xa = a["voet_x_m"]
    za = _aanbouw_z(d, xa)
    _leien(B, (nx, nz), (xr, _dak_z(d, xr)), y0, y1, k["wip_m"])
    _leien(B, (nx, nz), (xl, zv), y0, y1, k["wip_m"])
    _leien(B, (xl, zv), (xa, za), y0, ya, k["wip_m"])
    if B.detail < 1:
        return
    w0 = k["wip_m"][0]
    dk.nok(B, (nx, y0 + w0, nz), (nx, y1 - w0, nz), k["nokband_m"][0], k["nokband_m"][1], k["helling"])
    # de onderkant van het overstek, achter de windveren
    o = 0.14
    for ya0, ya1 in ((y0, d["y_m"][0] + 0.12), (d["y_m"][1] - 0.12, y1)):
        for x in (xl, xr):
            B.vlak(PLANK, _naar_onder([(nx, ya0, nz - o), (x, ya0, _dak_z(d, x) - o), (x, ya1, _dak_z(d, x) - o), (nx, ya1, nz - o)]))
    for ya0, ya1 in ((y0, a["y_m"][0] + 0.02), (a["y_m"][1] - 0.02, ya)):
        B.vlak(PLANK, _naar_onder([(xl, ya0, zv - o), (xa, ya0, za - o), (xa, ya1, za - o), (xl, ya1, zv - o)]))
    w = k["windveer_m"]
    ku, kz, kr = k["krul_m"]
    voor, achter = Stelsel((0, y0, 0), VOOR), Stelsel((0, y1, 0), ACHTER)
    rechts = (xr, _dak_z(d, xr))
    _windveer(B, voor, (nx, nz), rechts, w, (nx + ku, kz, kr))
    _windveer(B, voor, (nx, nz), (xl, zv), w)
    kx, kz2, kr2 = a["krul_m"]
    _windveer(B, voor, (xl, zv), (xa, za), w, (kx, kz2, kr2))
    _windveer(B, achter, (-nx, nz), (-xr, rechts[1]), w, (-nx - ku, kz, kr))
    _windveer(B, achter, (-nx, nz), (-xl, zv), w, (-nx + ku, kz, kr))
    _windveer(B, Stelsel((0, ya, 0), ACHTER), (-xl, zv), (-xa, za), w, (-kx, kz2, kr2))


def _naar_onder(p):
    """Zelfde vlak met de voorkant naar beneden."""
    (ax, ay, _), (bx, by, _), (cx, cy, _) = p[:3]
    return p[::-1] if (bx - ax) * (cy - by) - (by - ay) * (cx - bx) > 0 else p


def kachelschoorsteen(B, d):
    """Gemetselde schoorsteen van de smederij op het noordelijke dakvlak, met een pijp en een lichte kap (HUA 161887 en 809779)."""
    s = d["dak"]["kachelschoorsteen"]
    (x0, x1), (y0, y1) = s["x_m"], s["y_m"]
    x, y = (x0 + x1) / 2, (y0 + y1) / 2
    z = s["schacht_top_m"]
    B.doos(BAK, x0, y0, _dak_z(d, x1) - 0.05, x1, y1, z)
    if B.detail < 1:
        return
    lood = 0.02                                        # loden voetlood tegen de vier zijden, met het dakvlak mee
    for st, a, b in ((Stelsel((0, y0, 0), VOOR), x0, x1), (Stelsel((0, y1, 0), ACHTER), -x1, -x0)):
        za, zb = (_dak_z(d, abs(q)) for q in (a, b))
        B.vlak(LOOD, [st.p(a, za, lood), st.p(b, zb, lood), st.p(b, zb + 0.15, lood), st.p(a, za + 0.15, lood)])
    for sx, n in ((x0, LINKS), (x1, RECHTS)):
        st = Stelsel((sx, 0, 0), n)
        a, b = sorted((st.u.y * y0, st.u.y * y1))
        zd = _dak_z(d, sx)
        B.vlak(LOOD, [st.p(a, zd, lood), st.p(b, zd, lood), st.p(b, zd + 0.15, lood), st.p(a, zd + 0.15, lood)])
    r, zp = s["pijp_m"]
    seg = 16 if gw.fijn(B) else 8
    B.ring(ROET, x, y, r, z, r, zp, seg)
    rk, z0, z1 = s["kap_m"]
    B.ring(STEEN, x, y, rk, z0, rk, z1, seg)
    B.schijf(STEEN, x, y, rk, z1, seg)
    B.ring(STEEN, x, y, r, z0, rk, z0, seg)


def dakruiter(B, d):
    """Open lantaarn op de nok, met lamellen in de lange kanten en ruiten in de kopse kanten."""
    r = d["dakruiter"]
    nx = d["dak"]["nok_m"][0]
    y0, y1 = r["y_m"]
    half, nz, tg = r["half_m"], r["nok_m"], r["helling"]
    d0, d1 = r["dak_y_m"]
    ov = r["overstek_m"]
    zt = nz - tg * half                                # onderkant van het dak op de wand
    z0 = _dak_z(d, nx + half)
    for s in (-1, 1):
        _leien(B, (nx, nz), (nx + s * ov, nz - tg * ov), d0, d1, r["wip_m"], (0.2, 0.1))
    lang = [Stelsel((nx + s * half, 0, 0), n) for s, n in ((-1, LINKS), (1, RECHTS))]
    kop = [Stelsel((0, y0, 0), VOOR), Stelsel((0, y1, 0), ACHTER)]
    for st in lang:
        a, b = sorted((st.u.y * y0, st.u.y * y1))
        plaat(B, st, ROET, a, b, z0, zt, -0.10 if B.detail >= 1 else 0)
    for st in kop:
        m = st.u.x * nx
        B.vlak("glas" if B.detail >= 1 else HOUT, [st.p(m - half, z0 - 0.02, -0.05), st.p(m, _dak_z(d, nx), -0.05), st.p(m + half, z0 - 0.02, -0.05), st.p(m + half, zt, -0.05), st.p(m, nz - 0.02, -0.05), st.p(m - half, zt, -0.05)])
    if B.detail < 1:
        return
    k = d["dak"]
    w0 = r["wip_m"][0]
    dk.nok(B, (nx, d0 + w0, nz), (nx, d1 - w0, nz), nz - 0.12, nz + 0.02, tg)
    for s in (-1, 1):                                  # onderkant van het overstek
        B.vlak(PLANK, _naar_onder([(nx, d0, nz - 0.08), (nx + s * ov, d0, nz - tg * ov - 0.08), (nx + s * ov, d1, nz - tg * ov - 0.08), (nx, d1, nz - 0.08)]))
    l0, l1, stijl, n = r["lamellen_m"]
    for st in lang:
        a, b = sorted((st.u.y * y0, st.u.y * y1))
        B.sdoos(st, LAMEL, a, b, l0 - 0.10, l0, -0.1, 0.03)
        b0, b1, e = r["boeibord_m"]
        B.sdoos(st, VERF, a, b, b0, b1, -0.1, e)
        B.sdoos(st, VERF, a - 0.02, b + 0.02, b1 - 0.04, b1, 0, e + 0.03)
        plaat(B, st, VERF, a, b, b1, zt, 0.0)
        w = (b - a - stijl) / r["vakken"]
        for i in range(r["vakken"] + 1):
            x = a + i * w
            B.sdoos(st, LAMEL, x, x + stijl, l0, l1, -0.1, 0.02)
        stap = (l1 - l0) / n
        for i in range(r["vakken"]):
            xa, xb = a + i * w + stijl, a + (i + 1) * w
            for j in range(n):
                z = l0 + j * stap
                B.vlak(LAMEL, [st.p(xa, z, 0.0), st.p(xb, z, 0.0), st.p(xb, z + stap * 0.95, -0.08), st.p(xa, z + stap * 0.95, -0.08)])
        # de loodslab onder de wand
        B.vlak(LOOD, [st.p(a, r["voet_m"], (z0 - r["voet_m"]) / k["helling"]), st.p(b, r["voet_m"], (z0 - r["voet_m"]) / k["helling"]), st.p(b, l0 - 0.10, 0.03), st.p(a, l0 - 0.10, 0.03)])
    boven, onder = r["licht_m"]
    for st in kop:
        m = st.u.x * nx

        def rand(x, diep, m=m):
            return nz - tg * abs(x - m) - diep
        # regel langs het hoofddak en onder het eigen dak, met stijlen ertussen: vier ruiten
        for s in (-1, 1):
            for h0, h1 in ((0.0, boven), (onder, None)):
                p = [(m, rand(m, h0)), (m + s * half, rand(m + s * half, h0))]
                q = [(x, _dak_z(d, nx + (x - m)) - 0.02) if h1 is None else (x, rand(x, h1)) for x, _ in p]
                v = [st.p(*q[0]), st.p(*q[1]), st.p(*p[1]), st.p(*p[0])]
                B.vlak(VERF, v if s > 0 else v[::-1])
            (a0, a1), (b0, b1) = r["lichten_m"]
            for xa, xb in ((0, a0), (a1, b0), (b1, half)):
                xa, xb = m + s * xa, m + s * xb
                v = [st.p(xa, rand(xa, onder)), st.p(xb, rand(xb, onder)), st.p(xb, rand(xb, boven)), st.p(xa, rand(xa, boven))]
                B.vlak(VERF, v if s > 0 else v[::-1])
    ku, kz, kr, voet = r["krul_m"]
    for st, y in ((Stelsel((0, d0, 0), VOOR), d0), (Stelsel((0, d1, 0), ACHTER), d1)):
        m = st.u.x * nx
        for s in (-1, 1):
            _windveer(B, st, (m, nz), (m + s * ov, nz - tg * ov), r["windveer_m"], (m + s * ku, kz, kr, voet))


# ---------------------------------------------------------------- W.C., kolenbergplaats en doorgang

def toilet(B, d):
    r = d["toilet"]
    x0, x1 = d["x_m"][1], r["x_m"]
    y0, y1 = r["y_m"]
    ym, half = (y0 + y1) / 2, (y1 - y0) / 2
    nz, tg, zm = r["nok_m"], r["helling"], r["muur_m"]
    pl = d["plint_plein_m"]
    ov = r["overstek_m"]
    for y, n in ((y0, VOOR), (y1, ACHTER)):
        st = Stelsel((0, y, 0), n)
        a, b = sorted((st.u.x * x0, st.u.x * x1))
        v = Vlak(B, st, a, b, 0, nz - tg * half)
        if n == VOOR:
            xm, br, za, zb = r["venster_m"]
            v.opening(gat(xm, br, za, zb, 0, 0.1, "glas", HOUT), lambda st=st: B.sdoos(st, HARD, xm - br / 2 - 0.05, xm + br / 2 + 0.05, za - 0.07, za, -0.05, 0.04))
        v.maak()
        gw.plint(B, st, a, b, *pl, 0.055)
    st = Stelsel((x1, 0, 0), RECHTS)
    v = Vlak(B, st, y0, y1, 0, nz, (), [[(y0, 0), (y1, 0), (y1, nz - tg * half), (ym, nz), (y0, nz - tg * half)]])
    v.maak()
    gw.plint(B, st, y0 - 0.055, y1 + 0.055, *pl, 0.055)
    xe = x1 + ov
    e = half + 0.12
    for s in (-1, 1):
        dk.dakvlak(B, [(x0, ym, nz + 0.02), (xe, ym, nz + 0.02), (xe, ym + s * e, nz + 0.02 - tg * e), (x0, ym + s * e, nz + 0.02 - tg * e)])
        if B.detail >= 1:
            B.vlak(PLANK, _naar_onder([(x0, ym, nz - 0.05), (xe, ym, nz - 0.05), (xe, ym + s * e, nz - 0.05 - tg * e), (x0, ym + s * e, nz - 0.05 - tg * e)]))
    if B.detail < 1:
        return
    dk.nok(B, (x0, ym, nz + 0.02), (xe - 0.02, ym, nz + 0.02), nz - 0.08, nz + 0.05, tg)
    ku, kz, kr = r["krul_m"]
    w = Stelsel((xe, 0, 0), RECHTS)
    for s in (-1, 1):
        _windveer(B, w, (ym, nz + 0.02), (ym + s * e, nz + 0.02 - tg * e), r["windveer_m"], (ym + s * ku, kz, kr))


def kolenbergplaats(B, d):
    r = d["kolenbergplaats"]
    uit = d["liseen_uit_m"]
    yb, yv = r["muur_y_m"]
    st, bi = Stelsel((0, yv, 0), ACHTER), Stelsel((0, yb, 0), VOOR)      # aan het perron u = -x, binnen u = x
    k0, k1, k2 = r["kap_m"]
    q = r["deur"]
    b = q["breedte_m"]
    for xa, xb in r["muur_x_m"]:
        v = Vlak(B, st, -xb, -xa, 0, k0)
        w = Vlak(B, bi, xa, xb, 0, k0)
        gaten = []
        if xa < q["x_m"] < xb:
            _deur(v, q, -q["x_m"])
            w.opening(gat(q["x_m"], b, q["drempel_m"], q["geboorte_m"], q["boog_m"], 0.1, DEUR))
            gaten = [(-q["x_m"] - b / 2, -q["x_m"] + b / 2)]
        v.maak()
        w.maak()
        if xb > 110:                                   # de vrije kop aan de noordkant
            plaat(B, Stelsel((xb, 0, 0), RECHTS), BAK, yb, yv + uit, 0, k0, 0)
        # de ezelsrug
        (e, f), ym = r["kap_uit_m"], (yb + yv + uit) / 2
        om = [(yb - e, k0), (yv + uit + f, k0), (yv + uit + f, k1), (ym, k2), (yb - e, k1)]
        for (y0, z0), (y1, z1) in zip(om, om[1:] + om[:1]):
            B.vlak(HARD, [(xb, y0, z0), (xb, y1, z1), (xa, y1, z1), (xa, y0, z0)])
        B.vlak(HARD, [(xb, y, z) for y, z in om])
        B.vlak(HARD, [(xa, y, z) for y, z in om][::-1])
        if B.detail < 1:
            continue
        # boven de lijst springt de muur uit tot het vlak van de lisenen
        lijst = d["perronlijst"]["profiel_m"][-1][1]
        plaat(B, st, BAK, -min(xb, d["perronlijst"]["x_m"][1]), -xa, lijst, k0, uit)
        gw.plint(B, st, -xb, -xa, *d["plint_perron_m"], gaten=gaten + [(-r["liseen_x_m"][1], -r["liseen_x_m"][0])])
        gw.plint(B, bi, xa, xb, *d["plint_plein_m"], 0.05, gaten=[(-g1, -g0) for g0, g1 in gaten])
    if B.detail >= 1:
        la, lb = r["liseen_x_m"]
        gw.liseen(B, st, -lb, -la, k0, uit, (), (*d["plint_perron_m"], 0.05, 0.05))
        e0, e1 = r["eindblok_m"]
        xe = r["muur_x_m"][-1][1]
        B.sdoos(st, BAK, -xe, -lb, 0, k0, 0, uit * 0.6)
        B.sdoos(st, HARD, -xe - 0.03, -lb, e0, e1, 0, uit + 0.03)
        gw.plint(B, st, -xe - 0.05, -lb, *d["plint_perron_m"], uit + 0.05)
    _schutting(B, r["schutting"])
    _opslag(B, d, r)


def _schutting(B, r):
    """Houten schutting om de kolenbergplaats: gepotdekselde planken aan de binnenkant, stijlen met schoren buiten."""
    z0, z1 = r["hoog_m"]
    (xa, xb), (ya, yb) = r["x_m"], r["y_m"]
    zs, voet = r["schoor_m"]
    for st, u0, u1, stijlen in ((Stelsel((0, ya, 0), VOOR), xa, xb, r["stijlen_x_m"]), (Stelsel((xb, 0, 0), RECHTS), ya, yb, r["stijlen_y_m"])):
        n = round((z1 - z0) / r["plank_m"]) if gw.fijn(B) else 1
        h = (z1 - z0) / n
        plaat(B, st, HEK, u0, u1, 0.0, z0 if n > 1 else z1, 0.01)      # de grond van de bergplaats houdt op het vlak van de schutting op
        for i in range(n):                             # elke plank hangt aan de binnenkant over de plank eronder
            z = z0 + i * h
            e = 0.055 if n > 1 else 0.03
            if n > 1:                                  # de buitenkant, tussen de stijlen
                B.vlak(HEK, [st.p(u0, z, -0.02), st.p(u1, z, -0.02), st.p(u1, z + h, 0), st.p(u0, z + h, 0)])
                B.vlak(HEK, [st.p(u0, z, 0), st.p(u1, z, 0), st.p(u1, z, -0.02), st.p(u0, z, -0.02)])
            B.vlak(HEK, [st.p(u1, z, -e), st.p(u0, z, -e), st.p(u0, z + h, -0.025), st.p(u1, z + h, -0.025)])
            if n > 1:
                B.vlak(HEK, [st.p(u0, z, -e), st.p(u1, z, -e), st.p(u1, z, -0.02), st.p(u0, z, -0.02)])
        plaat(B, Stelsel(st.p(0, 0, 0), -st.n), HEK, -u1, -u0, 0, z0, 0.03) if B.detail >= 1 else None
        # de afdekplank, schuin naar buiten aflopend
        B.hex(HEK, [st.p(u0, z1, -0.08), st.p(u1, z1, -0.08), st.p(u1, z1 + 0.07, -0.08), st.p(u0, z1 + 0.07, -0.08)],
              [st.p(u0, z1 - 0.03, 0.12), st.p(u1, z1 - 0.03, 0.12), st.p(u1, z1 + 0.01, 0.12), st.p(u0, z1 + 0.01, 0.12)])
        if B.detail < 1:
            continue
        for u in stijlen:
            B.sdoos(st, HEK, u - 0.06, u + 0.06, 0, z1 - 0.02, 0, 0.12)
            B.hex(HEK, [st.p(u - 0.05, 0, voet - 0.13), st.p(u + 0.05, 0, voet - 0.13), st.p(u + 0.05, zs - 0.12, 0.1), st.p(u - 0.05, zs - 0.12, 0.1)],
                  [st.p(u - 0.05, 0, voet), st.p(u + 0.05, 0, voet), st.p(u + 0.05, zs + 0.1, 0.1), st.p(u - 0.05, zs + 0.1, 0.1)])


def _opslag(B, d, r):
    """De kolenopslagruimte (halfsteens muurtjes tegen de noordgevel) en de put voor het afblazen van de ketel, van 1926."""
    o, p = r["opslag"], r["put"]
    x0, x1, y1, t = d["x_m"][1], o["x_m"], o["y_m"], o["dik_m"]
    y0 = d["toilet"]["y_m"][1]
    h = o["hoog_m"]
    for a, b, c, e in ((x1, y0, x1 + t, y1 + t), (x0, y1, x1, y1 + t)):
        B.doos(BAK, a, b, 0, c, e, h)
    if B.detail < 1:
        return
    (xa, xb), (ya, yb), w = p["x_m"], p["y_m"], p["rand_m"]
    z = p["hoog_m"]
    for a, b, c, e in ((xa, ya, xb, ya + w), (xa, yb - w, xb, yb), (xb - w, ya + w, xb, yb - w)):
        B.doos(BAK, a, b, 0, c, e, z)
    B.vlak(ROET, [(xa, ya + w, z - 0.12), (xb - w, ya + w, z - 0.12), (xb - w, yb - w, z - 0.12), (xa, yb - w, z - 0.12)])


def doorgang(B, d):
    """Houten afsluiting met een deur tussen het bestelgoederengebouw en de aanbouw."""
    r = d["doorgang"]
    x0, x1 = r["x_m"]
    z0, z1 = r["hoog_m"]
    for st in (Stelsel((0, r["y_m"] - 0.03, 0), VOOR), Stelsel((0, r["y_m"] + 0.03, 0), ACHTER)):
        a, b = sorted((st.u.x * x0, st.u.x * x1))
        plaat(B, st, DEUR, a, b, 0, z1, 0)
        if B.detail < 2:
            continue
        for z in (z0 + 0.25, z1 - 0.25):
            B.sdoos(st, DEUR, a, b, z - 0.06, z + 0.06, 0, 0.03)
        n = r["planken"]
        for i in range(1, n):
            u = a + (b - a) * i / n
            plaat(B, st, ROET, u - 0.006, u + 0.006, 0, z1, 0.004)
    B.doos(DEUR, x0, r["y_m"] - 0.06, z1, x1, r["y_m"] + 0.06, z1 + 0.05)
