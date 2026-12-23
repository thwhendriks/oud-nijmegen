"""Gevels van de hoekgebouwen: lisenen met verdiepte velden, kelderlichten, regenpijpen en de keldertrap (A7.4, A7.5).

Naar 959-3207 (eindgevels), 959-3205 (voorgevel), 959-3203 (plattegrond) en 959-3202 (fundering, met de keldertrap in
doorsnede). De maten staan in gebouw.toml; wat hier als getal staat is invulling zonder eigen bron.
"""
import math

from mathutils import Vector

from . import penanten, vensters
from .geo import Stelsel, boogpunten, gevel, omlijsting, voor

IJZER = "gietijzer"


def _boogring(B, st, uc, b, z, h, dikte, d, vol=True, n=10):
    """Boogstenen om een segmentboog. vol: een dichte lichte ring, anders drie lichte blokken in een rollaag, zoals bij de vensters (F1)."""
    if B.detail < 2:
        return
    if not vol:
        half = b / 2
        omlijsting(B, st, uc, half, z, h, {"ring_m": dikte, "blokken_m": [0.12 * half, [0.53 * half, 0.76 * half]]}, web=d)
        return
    d = voor(B, d, "blok")
    punten, (cu, cz, r) = boogpunten(uc, b, z, h, n)
    f = (r + dikte) / r
    for q, p in zip(punten, punten[1:]):
        uit = [(cu + (u - cu) * f, cz + (w - cz) * f) for u, w in (q, p)]
        omtrek = [p, q, *uit]
        B.hex("natuursteen", [st.p(*v) for v in omtrek], [st.p(*v, d) for v in omtrek], rug=False)


def _blokken(B, st, links, rechts, za, zb, breed, d=0.035):
    """Een blok natuursteen aan weerszijden van een opening."""
    d = voor(B, d, "blok")
    if B.detail == 2 and zb > za:
        B.sdoos(st, "natuursteen", links - breed, links, za, zb, 0, d)
        B.sdoos(st, "natuursteen", rechts, rechts + breed, za, zb, 0, d)


def _paneel(B, st, a, b, z0, z1, ops, banden):
    """gevel() met de vensters, plus aanzetstenen naast de boog en naast de dorpel (blokken) en een dichte boog (boogring)."""
    ops = [o for o in ops if a < o["u"] < b]
    # gevel() slaat een opening die niet in het vlak past stil over; hier is dat een fout in de maten
    fout = [o for o in ops if o["u"] - o["b"] / 2 < a - 1e-6 or o["u"] + o["b"] / 2 > b + 1e-6]
    assert not fout, f"opening past niet tussen {a:.2f} en {b:.2f}: {fout}"
    # gevel() onderbreekt een band over zijn hele hoogte; knip hem daarom op de kruin van een opening
    kruinen = [o["z1"] + o["boog"] for o in ops]
    delen = []
    for z, h, uit, mat in banden:
        rand = [z, *sorted(k for k in kruinen if z < k < z + h), z + h]
        delen += [(p, q - p, uit, mat) for p, q in zip(rand, rand[1:])]
    gevel(B, st, "baksteen", a, b, z0, z1, [{**o, "lagen": banden} if "venster" in o else o for o in ops], delen)
    for o in ops:
        links, rechts = o["u"] - o["b"] / 2, o["u"] + o["b"] / 2
        if o.get("blokken"):
            za, zb, breed = o["blokken"]["aanzet_m"]
            _blokken(B, st, links, rechts, za, zb, breed)
            za, zb, breed = o["blokken"]["dorpel_m"]
            _blokken(B, st, links, rechts, za, min(zb, o["z0"] + 0.03), breed)
        if "rooster" in o:
            vensters.ruitrooster(B, st, o["u"], o["rooster"], -0.1)
        if "boogring" in o:
            _boogring(B, st, o["u"], o["b"], o["z1"], o["boog"], o["boogring"], 0.045)


def _sponningvlak(B, st, a, b, z0, z1, uc, gaten, lagen):
    """Muurvlak met verdiepte omlijstingen (sponningen) boven elkaar, elk onder een segmentboog. st ligt in het voorvlak.

    gaten: van onder naar boven {breedte_m, onder_m, geboorte_m, boog_m, ring_m, aanzet_m, diep} en zo nodig voetblok_m.
    """
    def vlak(ua, ub, za, zb):
        if zb - za > 1e-6 and ub - ua > 1e-6:
            B.vlak("baksteen", [st.p(ua, za), st.p(ub, za), st.p(ub, zb), st.p(ua, zb)])

    z = z0
    for g in gaten:
        links, rechts = uc - g["breedte_m"] / 2, uc + g["breedte_m"] / 2
        top = g["geboorte_m"] + g["boog_m"]
        vlak(a, b, z, g["onder_m"])
        vlak(a, links, g["onder_m"], top)
        vlak(rechts, b, g["onder_m"], top)
        boog = boogpunten(uc, g["breedte_m"], g["geboorte_m"], g["boog_m"])[0]
        for q, p in zip(boog, boog[1:]):
            B.vlak("baksteen", [st.p(*p), st.p(*q), st.p(q[0], top), st.p(p[0], top)])
        rand = [(links, g["onder_m"]), (rechts, g["onder_m"]), *boog]
        for p, q in zip(rand, rand[1:] + rand[:1]):
            B.vlak("baksteen", [st.p(*p), st.p(*q), st.p(*q, -g["diep"]), st.p(*p, -g["diep"])])
        _boogring(B, st, uc, g["breedte_m"], g["geboorte_m"], g["boog_m"], g["ring_m"], 0.04, vol=False)
        _blokken(B, st, links, rechts, *g["aanzet_m"])
        if "voetblok_m" in g:
            _blokken(B, st, links, rechts, *g["voetblok_m"])
        z = top
    vlak(a, b, z, z1)
    for zl, h, uit, mat in lagen:
        if zl < z0 or zl + h > z1:
            continue
        om = [g for g in gaten if g["onder_m"] < zl + h and g["geboorte_m"] + g["boog_m"] > zl]
        stukken = [(a, uc - om[0]["breedte_m"] / 2), (uc + om[0]["breedte_m"] / 2, b)] if om else [(a, b)]
        for ua, ub in stukken:
            B.sdoos(st, mat, ua, ub, zl, zl + h, 0, voor(B, uit))


def veldgevel(B, st, m, om, ops, lagen, kelder=(), vakken=(), vul=None):
    """Gevel met lisenen vóór verdiepte velden. st ligt in het vlak van de velden.

    m: lisenen [van, tot, voorsprong, bovenkant] en dicht [van, tot, voorsprong, onderkant, bovenkant], het deel boven de
    velden dat weer naar voren ligt; waterslag [onder, boven, uitsteek] tussen de lisenen, met metselwerk eronder, en plint
    (als bij de penanten).
    midden: een vak dat in zijn geheel naar voren ligt, met de vensters in een sponning; lisenen kunnen daar vóór liggen. Een venster
    met een eigen dagkant ("venster" uit vensters.opening) staat daar zonder sponning in, onder de hoogte splits_m.
    rand_m: [van, tot] van de gevel als die voorbij de buitenste lisenen doorloopt, zoals achter de torens.
    voet_uit_m: zo ver ligt het metselwerk onder de waterslag voor de velden; de waterslag loopt daar schuin naar terug.
    om: rekent [van, tot] om naar u. kelder: [van, tot, z] in u, waar de muur onder de grond doorloopt.
    vakken: sponningen in een veld, met hun plaats u en diepte diep; vul(vak) tekent wat erin zit.
    """
    def voet(a, b):
        return min([0.0] + [z for ka, kb, z in kelder if ka < b and kb > a])

    za, zb, uit = m["waterslag_m"]
    voetband = [] if "voet_uit_m" in m else [(za, zb - za, uit, "natuursteen")]

    def paneel(a, b, z1):
        z0 = voet(a, b)
        if "voet_uit_m" not in m:
            _paneel(B, st, a, b, z0, z1, ops, voetband + lagen)
            return
        d = m["voet_uit_m"]
        onder = Stelsel(st.o + st.n * d, st.n)
        lip = za + 0.6 * (zb - za)                  # een rechte lip en een schuin vlak naar de velden (doorsnede GH)
        prof = [(z0, d), (za, d), (za, uit), (lip, uit), (zb, 0)]
        deuren = [(o["u"] - o["b"] / 2, o["u"] + o["b"] / 2) for o in ops if o["z0"] < za < o["z1"] and a < o["u"] < b]
        randen = [a, *(u for deur in sorted(deuren) for u in deur), b]
        for ua, ub in zip(randen[::2], randen[1::2]):
            _paneel(B, onder, ua, ub, z0, za, [o for o in ops if o["z1"] < za], [])
            for p, q in zip(prof[1:], prof[2:]):
                B.vlak("natuursteen", [st.p(ua, *p), st.p(ub, *p), st.p(ub, *q), st.p(ua, *q)])
            for u, om_ in ((ua, -1), (ub, 1)):      # de kopse kanten naast een deur
                if u not in (a, b):
                    for mat, vorm in (("baksteen", [(z0, 0), (z0, d), (za, d), (za, 0)]), ("natuursteen", [(za, 0), *prof[2:]])):
                        B.vlak(mat, [st.p(u, *q) for q in vorm][::-om_])
        _paneel(B, st, a, b, za, z1, [o for o in ops if o["z1"] > za], lagen)

    lis = sorted((*sorted(om(a, b)), d, z) for a, b, d, z in m["lisenen"])
    mid = m.get("midden")
    rij = sorted(lis + ([(mid["van_m"], mid["tot_m"], mid["voor_m"], mid["boven_m"])] if mid else []))
    rechts, top = rij[0][1], rij[0][3]
    if "rand_m" in m:
        van, tot = m["rand_m"]
        if van < rij[0][0]:
            paneel(van, rij[0][0], top)
        if tot > rij[-1][1]:
            paneel(rij[-1][1], tot, rij[-1][3])
    for a, b, d, z in rij[1:]:
        eigen = sorted((v for v in vakken if rechts < v["u"] < a), key=lambda v: v["onder_m"])
        if eigen:
            _sponningvlak(B, st, rechts, a, 0, max(top, z), eigen[0]["u"], eigen, voetband + lagen)
            for v in eigen:
                vul(v)
        elif a > rechts:
            paneel(rechts, a, max(top, z))
        rechts, top = max(rechts, b), z
    for a, b, d, z in lis:
        penanten.arm(B, st, a, b, [d], [], z, lagen, m["plint"])
        if voet(a, b) < 0:
            B.sdoos(st, "baksteen", a, b, voet(a, b), 0, 0, d)
    for a, b, d, za_, zb_ in m["dicht"]:
        B.sdoos(st, "baksteen", *om(a, b), za_, zb_, 0, d)
    if mid:
        a, b, d, zm = mid["van_m"], mid["tot_m"], mid["voor_m"], mid["boven_m"]
        voor, uc = Stelsel(st.o + st.n * d, st.n), mid["hart_m"]
        gaten = [{**g, "diep": d} for g in mid["sponningen"]]
        half = max(g["breedte_m"] for g in gaten) / 2
        zs = mid.get("splits_m", zb)
        _paneel(B, voor, a, b, voet(a, b), zs, [o for o in ops if o["z0"] < 0 or "venster" in o], voetband + (lagen if zs > zb else []))
        _sponningvlak(B, voor, a, b, zs, zm, uc, gaten, lagen)
        _paneel(B, st, uc - half, uc + half, zs, zm, [{**o, "ring": 0.0} for o in ops if o["z0"] > zs], [])
        for u in (a, b):       # de zijkanten van het vak
            zijkant = [st.p(u, voet(a, b)), st.p(u, zm), voor.p(u, zm), voor.p(u, voet(a, b))]
            B.vlak("baksteen", zijkant if u == b else zijkant[::-1])


def zonder_zijkant(B, i0, as_, waarde):
    """Haal de zijkant van een hoekliseen weg die in het vlak van de muur om de hoek ligt. Twee vlakken op dezelfde plek geven
    een zwarte streep. as_: 0 voor x, 1 voor y. Alleen boven de grond: daaronder loopt de andere muur niet door."""
    B.v[i0:] = [(mat, pts) for mat, pts in B.v[i0:]
                if not (mat == "baksteen" and all(abs(q[as_] - waarde) < 1e-4 and q[2] > -1e-4 for q in pts))]


def kelderlicht(u, m):
    """Opening voor gevel(): een drielicht of tralievenster onder een segmentboog, laag in de plint.

    De ruit is donker en dof: de kelder erachter is niet gemodelleerd, en interieur.wand() maakt van elke "glas"-ruit een venster in
    de kamer.
    """
    return dict(u=u, b=m["breedte_m"], z0=m["dorpel_m"], z1=m["geboorte_m"], boog=m["boog_m"], glas="roet", delen=m["lichten"],
                kozijnbreedte=m["stijl_m"], kozijn=m.get("van", "kozijn"), sier=False, boogring=m["ring_m"], diepte=0.2,
                **({"kalf": [], "rooster": m} if "ruit_m" in m else {}))


def _vlak(B, mat, kant, *punten):
    """Vlak met de voorkant naar kant (x, y, z): de webkijker tekent alleen voorkanten."""
    a, b, c = (Vector(p) for p in punten[:3])
    goed = (b - a).cross(c - b).dot(Vector(kant)) > 0
    B.vlak(mat, list(punten) if goed else list(reversed(punten)))


def lichtkoker(B, st, uc, m, z):
    """Gemetselde bak voor een kelderlicht. st ligt in het vlak van het verdiepte veld, z is de hoogte van het trottoir."""
    if B.detail < 1:
        return
    b, w, uit, zo, zr = m["breedte_m"] / 2, m["muur_m"], m["uitsteek_m"], m["bodem_m"], z + m["rand_m"]
    p, i, d, op = st.p, b - w, uit - w, (0, 0, 1)
    _vlak(B, "hardsteen", op, p(uc - i, zo, 0), p(uc - i, zo, d), p(uc + i, zo, d), p(uc + i, zo, 0))
    _vlak(B, "baksteen", -st.n, p(uc - i, zo, d), p(uc - i, zr, d), p(uc + i, zr, d), p(uc + i, zo, d))
    _vlak(B, "hardsteen", op, p(uc - i, zr, d), p(uc + i, zr, d), p(uc + b, zr, uit), p(uc - b, zr, uit))
    _vlak(B, "hardsteen", st.n, p(uc - b, 0, uit), p(uc + b, 0, uit), p(uc + b, zr, uit), p(uc - b, zr, uit))
    for s in (-1, 1):
        ui, ub = uc + s * i, uc + s * b
        _vlak(B, "baksteen", st.u * -s, p(ui, zo, 0), p(ui, zo, d), p(ui, zr, d), p(ui, zr, 0))
        _vlak(B, "hardsteen", op, p(ui, zr, 0), p(ub, zr, 0), p(ub, zr, uit), p(ui, zr, d))
        _vlak(B, "hardsteen", st.u * s, p(ub, 0, 0), p(ub, 0, uit), p(ub, zr, uit), p(ub, zr, 0))


def regenpijp(B, st, u, m, z):
    """Ronde pijp met vergaarbak onder de fries, in een verdiept veld."""
    if B.detail < 1:
        return
    r, d = m["dik_m"] / 2, m["hart_m"]
    (b0, b1), hb, db = m["bak_hoogte_m"], m["bak_breedte_m"] / 2, d + r + 0.05
    x, y, _ = st.p(u, 0, d)
    n = 10 if penanten.fijn(B) else 6
    B.paal(IJZER, x, y, z, b0, r, n)
    B.paal(IJZER, x, y, b1, m["boven_m"], r, n)
    if not penanten.fijn(B):
        B.sdoos(st, IJZER, u - hb, u + hb, b0, b1, 0, db)
        return
    B.sdoos(st, IJZER, u - hb, u + hb, b0 + 0.06, b1 - 0.05, 0, db)
    B.sdoos(st, IJZER, u - hb - 0.02, u + hb + 0.02, b1 - 0.05, b1, 0, db + 0.02)
    B.sdoos(st, IJZER, u - hb * 0.6, u + hb * 0.6, b0, b0 + 0.06, 0, db - 0.04)
    for k in range(5):          # beugels
        zk = z + 0.5 + k * (b0 - z - 0.9) / 4
        B.paal(IJZER, x, y, zk, zk + 0.05, r + 0.012, n)
        B.schijf(IJZER, x, y, r + 0.012, zk + 0.05, n)


def _hek(B, p, q, z, m, eind=(True, True)):
    """Hek van p naar q (x, y) op hoogte z: handlijst, onderregel en spijlen, met boogjes en knoppen onder de handlijst."""
    lang = math.dist(p, q)
    n = max(1, round(lang / m["spijl_om_m"]))
    rx, ry = (q[0] - p[0]) / lang, (q[1] - p[1]) / lang
    st = Stelsel((p[0], p[1], 0), (ry, -rx, 0))        # u loopt van p naar q
    top, h, r = m["boven_m"], m["lijst_m"], m["spijl_m"] / 2
    B.sdoos(st, IJZER, 0, lang, top - h, top, -h * 0.6, h * 0.6, rug=True)
    zo = m["onderregel_m"]
    B.sdoos(st, IJZER, 0, lang, zo - 0.02, zo + 0.02, -0.012, 0.012, rug=True)
    for k in range(n + 1):
        u = lang * k / n
        if k in (0, n):
            if eind[0 if k == 0 else 1]:
                s = m["stijl_m"] / 2
                B.sdoos(st, IJZER, u - s, u + s, z, top - h, -s, s, rug=True)
            continue
        B.staaf(IJZER, st.p(u, z), st.p(u, top - h), r, 4 if penanten.fijn(B) else 3)
    if not penanten.fijn(B):
        return
    a, zk = lang / n / 2, top - h - m["knop_onder_m"]
    for k in range(n):
        uc = lang * (k + 0.5) / n
        boog = [(uc - a * math.cos(math.pi * i / 6), zk + (top - h - zk) * 0.92 * math.sin(math.pi * i / 6)) for i in range(7)]
        for v, w in zip(boog, boog[1:]):
            B.staaf(IJZER, st.p(*v), st.p(*w), 0.009, 4)
    for k in range(1, n):
        x, y, _ = st.p(lang * k / n, 0)
        g = m["knop_m"] / 2
        B.paal(IJZER, x, y, zk - g, zk, 0.012, 6, g)
        B.paal(IJZER, x, y, zk, zk + g, g, 6, 0.012)


def keldertrap(B, y_muur, m, z):
    """Open trap langs de voorgevel naar de kelderdeur, in een gemetselde bak met een rand van hardsteen en een hek.

    y_muur: het verdiepte veld van de voorgevel. z: hoogte van het trottoir. De trap daalt van noord naar zuid.
    """
    if B.detail < 1:
        return
    (x0, x1), yv, zb = m["x_m"], m["y_m"], m["bordes_hoogte_m"]
    n, aan = m["optreden"], m["aantrede_m"]
    zr, w = z + m["rand_m"], m["rand_breedte_m"]
    op = (z - zb) / n
    xt = x1 - (n - 1) * aan
    op_, zuid, noord, plein = (0, 0, 1), (-1, 0, 0), (1, 0, 0), (0, 1, 0)
    _vlak(B, "hardsteen", op_, (x0, yv, zb), (xt, yv, zb), (xt, y_muur, zb), (x0, y_muur, zb))
    for k in range(n):
        x, za = xt + k * aan, zb + k * op
        zt = za + op if k < n - 1 else 0      # de bovenste optrede is boven de grond de drempel zelf
        _vlak(B, "hardsteen", zuid, (x, yv, za), (x, y_muur, za), (x, y_muur, zt), (x, yv, zt))
        if k < n - 1:
            _vlak(B, "hardsteen", op_, (x, yv, za + op), (x + aan, yv, za + op), (x + aan, y_muur, za + op), (x, y_muur, za + op))
    _vlak(B, "baksteen", noord, (x0, yv, zb), (x0, y_muur, zb), (x0, y_muur, 0), (x0, yv, 0))      # erboven de rand
    _vlak(B, "baksteen", plein, (x0, yv, zb), (x0, yv, 0), (x1, yv, 0), (x1, yv, zb))
    B.doos("hardsteen", x0 - w, yv - w, 0, x1 + w, yv, zr)
    B.doos("hardsteen", x0 - w, yv, 0, x0, y_muur, zr)
    B.doos("hardsteen", x1, yv, 0, x1 + w, y_muur, z + 0.01)       # drempel: hier komt men binnen
    xa, xb, yh = x0 - w / 2, x1 + w / 2, yv - w / 2
    h = m["hek"]
    _hek(B, (xa, y_muur), (xa, yh), zr, h, (False, False))
    _hek(B, (xa, yh), (xb, yh), zr, h)
    _hek(B, (xb, yh), (xb, y_muur), z, h, (False, True))


def uitsparingen(p):
    """De gaten in het trottoir voor de keldertrap en de lichtkokers van een hoekgebouw, als hoekpunten die vanaf de muur
    naar buiten en terug lopen: langs de voorgevel van noord naar zuid, langs de zuidgevel van voor naar achter."""
    voor, zij = [], []
    if "keldertrap" in p:
        m = p["keldertrap"]
        w = m["rand_breedte_m"] / 2
        (x0, x1), y = m["x_m"], m["y_m"] - w
        voor = [(x1 + w, y), (x0 - w, y)]
    if "lichtkoker" in p:
        m, y = p["lichtkoker"], p["y_voorgevel_m"]
        x, b = p["x_links_m"] + p["eindgevel"]["veld_m"] - m["uitsteek_m"] + m["muur_m"] / 2, (m["breedte_m"] - m["muur_m"]) / 2
        zij = [((x, y + d - b), (x, y + d + b)) for d in sorted(m["diepte_m"])]
    return voor, zij
