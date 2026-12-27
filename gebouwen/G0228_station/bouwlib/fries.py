"""F4. Boogjesfries met de goot erboven: onder alle goten van middenbouw, vleugels en hoekgebouwen.

Van onder naar boven: een rij spitse nissen tussen de lisenen (onder elke dam een kopje), een muizentand met een laag strekken erop,
een hol profiel van staande stenen, een vlakke strook en de goot met een ronde rand. De goot van de middenbouw en van de vleugels aan
het plein is bekleed met twee rijen zeshoekige leien, die van de hoekgebouwen is glad zink.

Naar 959-3205, 959-3206, 959-3207 en doorsnede GH (959-3209); de vorm van dichtbij van F65727, F65728 en een foto van FakirNL (2020).
De hoogten per bouwdeel staan in gebouw.toml bij het bouwdeel (fries), de vorm die overal gelijk is in [boogjesfries].

Het stelsel ligt in het vlak van de lisenen: d = 0 is de voorplaat, d = -diep_m het veld met de achterkant van de nissen.
"""
import math

from mathutils import Matrix

from .geo import Stelsel, Z, fijn, voor

STEEN, PROFIEL, VOEG, ROOD = "baksteen", "profielsteen", "voegwerk", "rode_profielsteen"


def naar_voren(st, d):
    """Hetzelfde stelsel, d meter naar voren."""
    return Stelsel(st.o + st.n * d, st.n)


def tussen(lisenen, aantallen, a=-math.inf, b=math.inf):
    """De nisrijen [van, tot, aantal] tussen opeenvolgende lisenen, voor zover ze tussen a en b liggen. Een aantal per vak."""
    rij = sorted(q[:2] for q in lisenen if a - 0.05 < q[0] and q[1] < b + 0.05)
    vakken = [(p[1], q[0]) for p, q in zip(rij, rij[1:])]
    assert len(vakken) == len(aantallen), f"{len(vakken)} vakken en {len(aantallen)} aantallen"
    return [(p, q, n) for (p, q), n in zip(vakken, aantallen)]


def _buiten(u0, u1, stukken):
    """Wat er van u0 tot u1 overblijft buiten de stukken [van, tot]."""
    uit, u = [], u0
    for a, b in sorted(q[:2] for q in stukken) + [(u1, u1)]:
        if a - u > 1e-6:
            uit.append((u, a))
        u = max(u, b)
    return uit


def _nismaat(v, a, b, n):
    """Van n nissen tussen a en b: de steek, de halve breedte en de top van de ring boven de voet."""
    s = (b - a + v["dam_m"]) / n
    half = (s - v["dam_m"]) / 2
    return s, half, v["aanzet_m"] + v["rijzing"] * half + v["ring_m"]


def _hol(z0, z1, d0, d1, n):
    """Holle lijst: onderaan verticaal, bovenaan horizontaal naar voren."""
    return [(z0 + (z1 - z0) * math.sin(math.pi / 2 * i / n), d0 + (d1 - d0) * (1 - math.cos(math.pi / 2 * i / n)))
            for i in range(n + 1)]


def _spits(half, z0, z1, n):
    """Spitse kop van twee cirkelbogen, van links naar rechts, om u = 0."""
    if n == 1:
        return [(-half, z0), (0.0, z1), (half, z0)]
    b, h = 2 * half, z1 - z0
    r = (b * b / 4 + h * h) / b
    top = math.asin(min(1.0, h / r))
    links = [(-half + r - r * math.cos(top * i / n), z0 + r * math.sin(top * i / n)) for i in range(n + 1)]
    return links + [(-u, z) for u, z in links[-2::-1]]


def _voorbij(vorm, grens):
    """Het deel van een veelhoek [(z, d), ...] met d groter dan grens."""
    uit = []
    for (z0, d0), (z1, d1) in zip(vorm, [*vorm[1:], vorm[0]]):
        if d0 > grens:
            uit.append((z0, d0))
        if (d0 > grens) != (d1 > grens):
            uit.append((z0 + (z1 - z0) * (grens - d0) / (d1 - d0), grens))
    return uit


class _Loop:
    """Een stuk fries van u0 tot u1. Aan een uitwendige hoek ("hoek") loopt het profiel in verstek door."""

    def __init__(self, B, st, u0, u1, eind):
        self.B, self.st, self.u0, self.u1, self.eind = B, st, u0, u1, eind
        self.s = [1.0 if e == "hoek" else 0.0 for e in eind]

    def rand(self, a, b, d):
        """[a, b] op diepte d, afgesneden op het verstek."""
        return max(a, self.u0 - self.s[0] * d), min(b, self.u1 + self.s[1] * d)

    def baan(self, mat, pad, a=None, b=None):
        """Vlakken langs een profiel [(z, d), ...] van onder naar boven, over de hele loop of van a tot b."""
        a, b = -math.inf if a is None else a, math.inf if b is None else b
        for (za, da), (zb, db) in zip(pad, pad[1:]):
            (p, q), (r, s) = self.rand(a, b, da), self.rand(a, b, db)
            if q - p < 1e-5 and s - r < 1e-5:
                continue
            pts = [self.st.p(p, za, da), self.st.p(max(q, p), za, da), self.st.p(max(s, r), zb, db), self.st.p(r, zb, db)]
            pts = [v for i, v in enumerate(pts) if (v - pts[i - 1]).length > 1e-6]
            if len(pts) > 2:
                self.B.vlak(mat, pts)

    def kop(self, mat, vorm):
        """Sluit een recht eind met het profiel [(z, d), ...], tegen de klok in gezien van rechts. Tegen een blok alleen het deel
        dat ervoor uitsteekt: twee vlakken op dezelfde plek geven een donkere vlek."""
        for u, e, om in ((self.u0, self.eind[0], -1), (self.u1, self.eind[1], 1)):
            if e == "recht" or not isinstance(e, str):
                rij = vorm if e == "recht" else _voorbij(vorm, e)
                if len(rij) > 2:
                    self.B.vlak(mat, [self.st.p(u, z, d) for z, d in rij][::om])


def _kopje(L, v, u, k, diep):
    """Een gebeeldhouwd kopje onder de dam op u, van het veld achter in de nis tot aan de voorkant van de dam. Geeft de bovenkant."""
    from .beelden import frieskop
    from .perron.staal import beeld, zet
    B, st = L.B, L.st
    deel = next(q for q, w in B.delen.items() if w is B.v)
    nr = sum(q.startswith(deel + ".frieskop_") for q, _, _ in B.plaatsen)
    naam, maak = frieskop.kopje(nr + v["kop_begin"].get(deel, 0))
    beeld(B, ROOD, naam, maak, 80)
    M = Matrix((-st.u, st.n * (diep / frieskop.VOOR), Z * (v["aanzet_m"] / frieskop.HOOG))).transposed().to_4x4()
    M.translation = st.p(u, k, -diep)
    zet(B, f"{deel}.frieskop_{nr:03d}", naam, M)
    return k + v["aanzet_m"]


def _nissen(L, v, a, b, n, k, t, diep, rug, wang=True):
    """Een rij van n nissen tussen de lisenen a en b, met de plaat eromheen, van k tot t. Onder elke dam zit een kopje van dezelfde rode steen
    als de ring en de binnenkant van de boog; de lichte kijker en het webmodel krijgen daar een glad kraagje en baksteen.
    wang: ook de zijkant van de lisenen, als die er nog niet staat."""
    B, p, vol = L.B, L.st.p, fijn(L.B)
    koppen = vol and B.rijk
    binnen = ROOD if koppen else STEEN
    dam = v["dam_m"]
    s, half, _ = _nismaat(v, a, b, n)
    zs = k + v["aanzet_m"]
    za = zs + v["rijzing"] * half
    boog = _spits(half, zs, za, v["segmenten"] * (2 if koppen else 1) if vol else 1)
    kraag = _hol(k, k + v["kraag_m"], -diep + v["kraag_terug_m"], 0.0, 3) if vol else [(k, 0.0)]
    if rug:
        B.vlak(STEEN, [p(a, k, -diep), p(b, k, -diep), p(b, za + 0.01, -diep), p(a, za + 0.01, -diep)])
    for i in range(n):
        uc = a + half + i * s
        ul, ur = uc - half, uc + half
        for (ua, z0), (ub, z1) in zip(boog, boog[1:]):
            ua, ub = uc + ua, uc + ub
            B.vlak(STEEN, [p(ua, z0), p(ub, z1), p(ub, t), p(ua, t)])
            B.vlak(binnen, [p(ua, z0), p(ua, z0, -diep), p(ub, z1, -diep), p(ub, z1)])
        for u, buiten, om in ((ul, i == 0, 1), (ur, i == n - 1, -1)):     # de wangen; tegen een liseen zonder kraagje
            if not wang if buiten else koppen:
                continue                # daar staat de liseen al, of zit het blok van het kopje
            voet = [(k, 0.0)] if buiten else kraag
            B.vlak(binnen, [p(u, z, d) for z, d in [(k, -diep), (zs, -diep), (zs, 0.0), *voet[::-1]]][::om])
        if i < n - 1 and koppen:
            z = _kopje(L, v, ur + dam / 2, k, diep)
            B.vlak(STEEN, [p(ur, z), p(ur + dam, z), p(ur + dam, t), p(ur, t)])
            B.vlak(STEEN, [p(ur, z, -diep), p(ur + dam, z, -diep), p(ur + dam, z), p(ur, z)])
        elif i < n - 1:
            B.vlak(STEEN, [p(ur, kraag[-1][0]), p(ur + dam, kraag[-1][0]), p(ur + dam, t), p(ur, t)])
            for (z0, d0), (z1, d1) in zip(kraag, kraag[1:]):
                B.vlak(STEEN, [p(ur, z0, d0), p(ur + dam, z0, d0), p(ur + dam, z1, d1), p(ur, z1, d1)])
            if vol:             # de onderkant van het kraagje
                B.vlak(STEEN, [p(ur, k, -diep), p(ur + dam, k, -diep), p(ur + dam, k, kraag[0][1]), p(ur, k, kraag[0][1])])
        if vol:
            _ring(B, p, v, uc, s / 2, half, boog, k, za, *((ROOD, diep) if koppen else (PROFIEL, 0)), (i > 0, i < n - 1))


def _ring(B, p, v, uc, m, half, boog, k, za, mat, diep, buur):
    """Twee schuine stenen boven een nis, met hun voegen. diep: tot hier loopt de middelste voeg door langs de kruin van de boog.
    buur: links en rechts nog een nis; in het volledige model zit daar een steentje tussen de twee ringen. Naast een liseen staat de ring
    daar op een halve dam van dezelfde steen."""
    zo, zd, zs = za + v["ring_m"], k + v["ring_dal_m"], k + v["aanzet_m"]
    w, d = v["voeg_m"], 0.0015
    links = boog[:len(boog) // 2 + 1]
    for om, naast in ((1, buur[0]), (-1, buur[1])):
        def q(u, z, d=d):
            return p(uc + om * u, z, d)
        e = m - v["sluit_m"] / 2 if diep and naast else m
        steen = [q(*x) for x in links] + [q(0, zo), q(-e, zd), *([q(-m, zd)] if e < m else []), q(-m, zs)]
        voegen = [[q(0, zo - w, 2 * d), q(0, zo, 2 * d), q(-e, zd, 2 * d), q(-e, zd - w, 2 * d)],
                  [q(-m, zs, 2 * d), q(-half, zs, 2 * d), q(-half, zs + w, 2 * d), q(-m, zs + w, 2 * d)]]
        if e < m:
            voegen += [[q(-m, zd - w, 2 * d), q(-e, zd - w, 2 * d), q(-e, zd, 2 * d), q(-m, zd, 2 * d)],
                       [q(-e - w / 2, zs + w, 2 * d), q(-e + w / 2, zs + w, 2 * d), q(-e + w / 2, zd - w, 2 * d), q(-e - w / 2, zd - w, 2 * d)]]
        B.vlak(mat, steen[::om])
        if diep and not naast:
            B.vlak(mat, [q(-m, k), q(-half, k), q(-half, zs), q(-m, zs)][::om])
        for vlak in voegen:
            B.vlak(VOEG, vlak[::om])
    d *= 2.3            # net voor de schuine voegen, die eronder doorlopen
    B.vlak(VOEG, [p(uc - w / 2, za, d), p(uc + w / 2, za, d), p(uc + w / 2, zo, d), p(uc - w / 2, zo, d)])
    if diep:            # dezelfde voeg langs de kruin van de boog
        z = za - w / 2 * (boog[len(links) - 1][1] - boog[len(links) - 2][1]) / (boog[len(links) - 1][0] - boog[len(links) - 2][0]) - 0.0003
        B.vlak(VOEG, [p(uc - w / 2, z, d), p(uc - w / 2, z, -diep), p(uc + w / 2, z, -diep), p(uc + w / 2, z, d)])


def rij(B, st, a, b, n, k, t, diep):
    """Alleen de nissen met de plaat eromheen, van a tot b en van k tot t, zonder goot. De muur achterin en de lisenen staan er al."""
    _nissen(_Loop(B, st, a, b, ("recht", "recht")), B.friesvorm, a, b, n, k, t, diep, False, False)


def _muizentand(L, v, a, b, hoek, z0, z1):
    """Een laag stenen die schuin in de muur liggen, met de punt net voor de muur, van a tot b. Ertussen blijven driehoekige holten open.
    hoek: aan dat eind loopt het fries de hoek om; daar blijft een stuk dicht."""
    B, p, uit, w = L.B, L.st.p, v["tand_uit_m"], v["voeg_m"]
    ua, ub = a + 0.06 * hoek[0], b - 0.06 * hoek[1]
    n = max(1, round((ub - ua) / v["tand_m"]))
    s = (ub - ua) / n
    dal = uit - s / 2           # de stenen liggen onder 45 graden
    banen = [(PROFIEL, z0, z1 - w), (VOEG, z1 - w, z1)] if B.rijk else [(PROFIEL, z0, z1)]
    for i in range(n):
        ul, um, ur = ua + i * s, ua + (i + 0.5) * s, ua + (i + 1) * s
        for mat, za, zb in banen:
            B.vlak(mat, [p(ul, za, dal), p(um, za, uit), p(um, zb, uit), p(ul, zb, dal)])
            B.vlak(mat, [p(um, za, uit), p(ur, za, dal), p(ur, zb, dal), p(um, zb, uit)])
        B.vlak(PROFIEL, [p(um - uit, z0), p(um + uit, z0), p(um, z0, uit)])                     # de punt, van onderen
    B.vlak(PROFIEL, [p(ua, z0), p(ub, z0), p(ub, z0, dal), p(ua, z0, dal)])                     # bodem en zoldering van de holten
    B.vlak(PROFIEL, [p(ua, z1, dal), p(ub, z1, dal), p(ub, z1), p(ua, z1)])
    for u, om in ((ua, 1), (ub, -1)):
        B.vlak(PROFIEL, [p(u, z0, dal), p(u, z0), p(u, z1), p(u, z1, dal)][::-om])
    for u0, u1 in ((a, ua), (ub, b)):
        if u1 - u0 > 1e-6:
            B.vlak(PROFIEL, [p(u0, z0), p(u1, z0), p(u1, z1), p(u0, z1)])
    if B.rijk:
        B.vlak(VOEG, [p(a, z0 - w, 0.0015), p(b, z0 - w, 0.0015), p(b, z0, 0.0015), p(a, z0, 0.0015)])


def _strekken(L, v, z0, z1, d):
    """De laag strekken op de muizentand, die er net overheen steekt. In het volledige model met voegen."""
    w = v["voeg_m"] if L.B.rijk else 0.0
    L.baan(PROFIEL, [(z0, 0.0), (z0, d), (z1 - w, d)])
    if w:
        L.baan(VOEG, [(z1 - w, d), (z1, d)])
        n = max(1, round((L.u1 - L.u0) / v["strek_m"]))
        for i in range(1, n):
            u, e = L.u0 + i * (L.u1 - L.u0) / n, d + 0.0015
            L.B.vlak(VOEG, [L.st.p(u - w / 2, z0, e), L.st.p(u + w / 2, z0, e), L.st.p(u + w / 2, z1 - w, e), L.st.p(u - w / 2, z1 - w, e)])


def _ribbels(L, v, pad, d_eind, mat):
    """Staande stenen van het holle profiel, met lichte voegen ertussen."""
    a, b = L.u0 - L.s[0] * d_eind, L.u1 + L.s[1] * d_eind
    n = max(1, round((b - a) / v["ribbel_m"]))
    stap, w = (b - a) / n, v["voeg_m"]
    L.baan(VOEG, [(z, d - 0.003) for z, d in pad])
    for i in range(n):
        L.baan(mat, pad, a + i * stap + w / 2, a + (i + 1) * stap - w / 2)


def _leien(L, v, z0, z1, d, mat):
    """Twee rijen leien op de goot: onder zeshoeken die onder de rand hangen, boven een halve steek verschoven."""
    a, b = L.u0 - L.s[0] * d, L.u1 + L.s[1] * d
    n = max(1, round((b - a) / v["lei_breed_m"]))
    w, h, dik, kier = (b - a) / n, v["lei_hoog_m"], v["lei_dik_m"], 0.002
    p = L.st.p

    def lei(vorm, op):
        vorm = [(u, z) for u, z in vorm]
        voor = [p(u, z, d + op + dik) for u, z in vorm]
        L.B.vlak(mat, voor)
        for i, (u, z) in enumerate(vorm):
            (u1, zz) = vorm[(i + 1) % len(vorm)]
            L.B.vlak(mat, [p(u, z, d), p(u1, zz, d), voor[(i + 1) % len(vorm)], voor[i]])

    def los(i, j):          # elke lei ligt net iets anders
        return 0.003 * math.modf(abs(math.sin(i * 12.9898 + j * 78.233 + a)) * 43758.5453)[0]

    for i in range(n):
        ul, ur = a + i * w + kier, a + (i + 1) * w - kier
        uc = (ul + ur) / 2
        lei([(uc, z0), (ur, z0 + h / 4), (ur, z0 + 3 * h / 4), (uc, z0 + h), (ul, z0 + 3 * h / 4), (ul, z0 + h / 4)], los(i, 0))
    for i in range(n + 1):
        uc = a + i * w
        links = [(uc - w / 2 + kier, z1), (uc - w / 2 + kier, z0 + h + kier)] if i else [(uc, z1)]
        rechts = [(uc + w / 2 - kier, z0 + h + kier), (uc + w / 2 - kier, z1)] if i < n else [(uc, z1)]
        lei([(uc, z0 + 0.75 * h + 2 * kier), *rechts, *links], los(i, 1) + 0.002)


def _doorlaat(L, v, a, b, k, zo, t, diep):
    """Een losse opening met spitse kop in de voorplaat, van k tot zo, donker van binnen."""
    B, p, uc, half = L.B, L.st.p, (a + b) / 2, (b - a) / 2
    zs = zo - v["rijzing"] * half
    boog = [(uc + u, z) for u, z in _spits(half, zs, zo, v["segmenten"] if fijn(B) else 1)]
    omtrek = [(a, k), *boog, (b, k)]
    for (ua, z0), (ub, z1) in zip(omtrek, omtrek[1:]):
        if ub - ua > 1e-6:
            B.vlak(STEEN, [p(ua, z0), p(ub, z1), p(ub, t), p(ua, t)])
        B.vlak(STEEN, [p(ua, z0), p(ua, z0, -diep), p(ub, z1, -diep), p(ub, z1)])
    B.vlak("roet", [p(u, z, -diep) for u, z in omtrek[::-1]])


def gat_dakhuis(B, m, vak, z0):
    """De uitsparing voor het fries in de voorgevel van een dakhuis, als opening voor gevel(). Alleen als de nissen getekend worden."""
    a, b = vak
    top = m["voet_m"] + _nismaat(B.friesvorm, a, b, m["nissen"])[2] + 0.03
    return [dict(u=(a + b) / 2, b=b - a, z0=z0, z1=top, soort="gat")] if B.detail >= 2 else []


def onder_dakhuis(B, st, m, vak, rand, z0):
    """Fries zonder goot onder het dakhuis van een hoekgebouw, boven een verdiept veld.

    st ligt in het vlak van het dakhuis, het veld diep_m erachter. vak: [van, tot] van het veld, rand: [van, tot] van het dakhuis
    met de lisenen. z0: hier begint de voorgevel van het dakhuis; daaronder staan de lisenen al. Onder de nissen loopt een lichte
    band over veld en lisenen.
    """
    if B.detail == 0:
        return
    (a, b), v, p, diep, k = vak, B.friesvorm, st.p, m["diep_m"], m["voet_m"]
    if B.detail >= 2:
        _nissen(_Loop(B, st, a, b, ("recht", "recht")), v, a, b, m["nissen"], k, k + _nismaat(v, a, b, m["nissen"])[2] + 0.03, diep, True)
        for u, om in ((a, 1), (b, -1)):
            B.vlak(STEEN, [p(u, z0, -diep), p(u, k, -diep), p(u, k), p(u, z0)][::om])
    else:
        B.vlak(STEEN, [p(a, z0, -diep), p(b, z0, -diep), p(b, z0), p(a, z0)])
    uit = voor(B, 0.025)
    B.sdoos(st, "natuursteen", a, b, k - v["band_m"], k, -diep, -diep + uit)
    for ua, ub in ((rand[0], a + 0.6 * uit), (b - 0.6 * uit, rand[1])):
        B.sdoos(st, "natuursteen", ua, ub, k - v["band_m"], k, 0, uit)


def goot(B, st, u0, u1, m, vakken=(), eind=("recht", "recht"), rand=None, dz=0.0, rug=True, vlak=False, leeg=(), band=False):
    """Fries en goot van u0 tot u1; st ligt in het vlak van de lisenen.

    m: de hoogten en uitsteken van het bouwdeel (fries in gebouw.toml). vakken: [van, tot, aantal nissen].
    eind: links en rechts "hoek" (verstek), "recht" (dichte kop), "muur" (stoot tegen een muur) of een maat (stoot tegen een blok
    waarvan de voorkant zo ver voor st ligt). rand: hier sluit de bodem van de
    goot aan. rug: teken de achterkant van de nissen; niet nodig waar het veld doorloopt. vlak: de muur eronder ligt in het vlak van
    de voorplaat, de nissen zijn erin uitgespaard. leeg: [van, tot] waar al een muur in het vlak van de voorplaat staat.
    band: teken ook de lichte band onder het fries.
    """
    if B.detail == 0:
        return
    v, vol = B.friesvorm, fijn(B)
    L = _Loop(B, st, u0, u1, eind)
    diep = m["diep_m"]
    k, h0, h1, g0, g1 = (z + dz for z in (m["voet_m"], *m["hol_m"], *m["goot_m"]))
    zt = h0 - v["laag_m"]           # onder het holle profiel een laag strekken, daaronder een laag muizentand; tot daar komt de voorplaat
    t = zt - v["laag_m"]
    uit = m["uit_m"]
    rand = -diep if rand is None else rand

    # de voorplaat: nissen in de vakken, daartussen dicht
    vakken = sorted(tuple(q) for q in vakken) if B.detail >= 2 else []
    dicht = _buiten(u0, u1, [*vakken, *leeg])
    gaten = [] if B.detail < 2 else m.get("doorlaat", [])        # [van, tot, bovenkant], gerekend als de vakken
    for a, b in dicht:
        x = a
        for ga, gb, zo in sorted(g for g in gaten if a < g[0] and g[1] < b):
            B.vlak(STEEN, [st.p(x, k), st.p(ga, k), st.p(ga, t), st.p(x, t)])
            _doorlaat(L, v, ga, gb, k, zo + dz, t, diep)
            x = gb
        B.vlak(STEEN, [st.p(x, k), st.p(b, k), st.p(b, t), st.p(x, t)])
        if not vlak:
            ra, rb = L.rand(a, b, -diep)        # op een hoek in verstek met het fries om de hoek
            B.vlak(STEEN, [st.p(ra, k, -diep), st.p(rb, k, -diep), st.p(b, k), st.p(a, k)])
    for a, b, n in vakken:
        _nissen(L, v, a, b, n, k, t, diep, rug)
        if vlak:
            B.vlak(STEEN, [st.p(a, k), st.p(b, k), st.p(b, k, -diep), st.p(a, k, -diep)])
    if not vlak:
        L.kop(STEEN, [(k, -diep), (g1, -diep), (g1, 0), (k, 0)])
    if band and B.detail >= 1:
        B.sdoos(st, "natuursteen", u0, u1, k - v["band_m"], k, -diep, -diep + voor(B, 0.025))

    # de muizentand, de laag strekken en het holle profiel
    steen = PROFIEL if vol else STEEN
    d1 = v["strek_uit_m"]
    hol = _hol(h0, h1, d1, uit - v["strook_terug_m"], 4 if vol else 2)
    d2 = hol[-1][1]
    leien = m.get("bekleding") == "lei"
    zk = g0 + v["lei_hoog_m"] / 4 if leien and vol else g0       # de punten van de onderste leien hangen vrij
    vlakken = _buiten(u0, u1, leeg)         # waar al een muur staat, past geen muizentand
    if vol:
        for a, b in vlakken:
            _muizentand(L, v, a, b, (a == u0 and eind[0] == "hoek", b == u1 and eind[1] == "hoek"), t, zt)
        _strekken(L, v, zt, h0, d1)
        _ribbels(L, v, hol, d2, ROOD if B.rijk else PROFIEL)
    else:
        for a, b in vlakken:
            B.vlak(steen, [st.p(a, t), st.p(b, t), st.p(b, h0), st.p(a, h0)])
        L.baan(steen, [(h0, 0.0), *hol])
    L.baan(steen, [(h1, d2), (zk, d2)])

    # de goot
    lip = v["plaat_m"]
    if "rol_m" in m:
        r0, r1 = (z + dz for z in m["rol_m"])
        r, n = (r1 - r0) / 2, 8 if vol else 2
        hart = m["rol_uit_m"] - r
        rol = [(r0, uit)] + [((r0 + r1) / 2 - r * math.cos(math.pi * i / n), hart + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
    else:
        r0, rol = g1, [(g1, uit)]
    bodem = m["bodem_m"] + dz if "bodem_m" in m else None
    binnen = [(g1, uit - lip), (bodem, uit - lip), (bodem, rand)] if bodem is not None else [(g1, rand)]
    los = m.get("bekleding") == "steen"      # geen goot aan de muur, maar een laag strekken onder de goot van de perronkap
    metaal = STEEN if los else "zink"
    kast = ("gootlei" if vol else "lei") if leien else metaal
    L.baan(kast, [(zk, d2), (zk, uit), (r0, uit)])
    L.baan(metaal, rol + binnen)
    if leien and vol:
        _leien(L, v, g0, r0, uit, kast)
    L.kop(STEEN, [*([(zt, 0.0), (zt, d1)] if vol else [(h0, 0.0)]), *hol, (zk, d2), (zk, 0.0)][::-1])
    L.kop(metaal, [(zk, 0.0), (zk, uit), *rol, (g1, 0.0)][::-1])
