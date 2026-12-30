"""De benedenzone van de perrongevel, onder de perronkap (A9.1).

Een rij gelijke vakken tussen lisenen. In de vleugels en de hoekgebouwen in elk vak een dubbele deur met een bovenlicht in drie
lichten, onder een segmentboog met siermetselwerk. In de hal deuren met drie getoogde lichten en twee vensters met twee lichten.
Naar 959-3206 en 959-3210, met de hoogten en profielen van F65728 en F45949. Alle maten staan in gebouw.toml onder benedenzone.

Het stelsel ligt in het muurvlak: u langs de gevel (u = -x), z omhoog, d naar het spoor. Een opening is om zijn hart gespiegeld:
elke functie tekent de rechterkant (s = 1) en de linkerkant (s = -1) uit dezelfde punten.
"""
import math
from types import SimpleNamespace

from mathutils import Matrix

from . import fries, sierankers
from .geo import Z, Stelsel, boogdeling, boogstenen, fijn, houtrichting, voor
from .perron.staal import zet
from .pleindeuren import KOPER
from .vensters import _knip

MUUR, STEEN, DONKER, VOEG = "baksteen", "natuursteen", "profielsteen", "voegwerk"
ROOD, KRAAL = "rode_steen", "rode_profielsteen"
KOZIJN, RAAM, DEUR, IJZER = "kozijn_licht", "raamhout", "deur", "gietijzer"
ACHTER = (0, 1, 0)
ONDER = 0.45            # tot hier loopt het werk door onder de perronvloer
LAAG = 0.0625           # laagmaat van het metselwerk, dezelfde als in het materiaal baksteen
STEEK = 0.06            # steek van de staande stenen in de boog
BLAD_ONDER = 0.655      # onderkant van een open haldeur: een centimeter boven de dorpel (0,60 + 0,035 + 0,008)
BLAD_SPELING = 0.02     # en zoveel lager dan het dichte blad: anders raakt hij bij het opendraaien de rol van de console onder de latei. C
DIK = 0.045             # dikte van een deurblad; bij de deuren van de hal zit het glas halverwege


# ------------------------------------------------------------ indeling

def indeling(m, xa, xb):
    """De lisenen als [van, tot] in x, en per vak het hart en de soort van de opening."""
    h, vak, begin = m["liseen_m"] / 2, m["vak_m"], m["eerste_liseen_m"]
    links, rechts = m["vakken"]
    harten = [s * x for x in m["liseen_midden_m"] for s in (-1, 1)]
    harten += [begin + k * vak for k in range(rechts + 1)] + [-begin - k * vak for k in range(links + 1)]
    lisenen = [(xa, xa + m["eindpenant_m"][0]), *((x - h, x + h) for x in sorted(harten)), (xb - m["eindpenant_m"][1], xb)]
    v, hal = m["vleugel"], m["hal"]
    vakken = [(m["eindvak_m"][0], "vleugel", v["velden_links"][0])]
    vakken += [(-begin - (k + 0.5) * vak, "vleugel", v["velden_links"][links - k]) for k in reversed(range(links))]
    vakken += sorted({(s * q[0] + 0.0, "hal", tuple(q[1:])) for q in hal["openingen_m"] for s in (-1, 1)})
    vakken += [(begin + (k + 0.5) * vak, "vleugel", v["velden_rechts"][k]) for k in range(rechts)]
    vakken += [(m["eindvak_m"][1], "vleugel", v["velden_rechts"][-1])]
    return lisenen, vakken


def friesvakken(lisenen):
    """De vakken van het fries tussen de lisenen, met de steek van 0,33 m van de foto's: [van, tot, aantal] in u."""
    uit = []
    for (_, a), (b, _) in zip(lisenen, lisenen[1:]):
        if b - a > 1:
            uit.append((-b, -a, 8 if b - a < 2.7 else 9))
    return sorted(uit)


# ------------------------------------------------------------ kleine bouwstenen

class _Boog:
    """Rechte stijlen met een segmentboog erop. Een binnenlijn op afstand q heeft stijlen op half - q en straal r - q."""

    def __init__(self, half, r, zc, u=0.0):
        self.half, self.r, self.zc, self.u = half, r, zc, u

    @classmethod
    def om(cls, half, kruin, voet, uit, dik):
        """Uit de maten van de ring: kruin en voet van de buitenrand, uitsteek van de voet buiten de opening, dikte."""
        w, pijl = half + uit, kruin - voet
        r = (w * w + pijl * pijl) / (2 * pijl)
        b = cls(half, r - dik, kruin - r)
        b.eind, b.dik = math.asin(w / r), dik
        return b

    @classmethod
    def licht(cls, half, zg, pijl, u=0.0):
        r = (half * half + pijl * pijl) / (2 * pijl)
        return cls(half, r, zg + pijl - r, u)

    def hoek(self, q=0.0):
        return math.asin((self.half - q) / (self.r - q))

    def geboorte(self, q=0.0):
        return self.zc + math.sqrt((self.r - q) ** 2 - (self.half - q) ** 2)

    def z(self, u, q=0.0):
        """Hoogte van de lijn op plaats u (vanaf het hart van deze boog)."""
        u = min(abs(u), self.half - q)
        return self.zc + math.sqrt((self.r - q) ** 2 - u * u)

    def punt(self, a, q=0.0):
        return (self.r - q) * math.sin(a), self.zc + (self.r - q) * math.cos(a)

    def omtrek(self, q, z0, n=8):
        """Bolle veelhoek van de hele opening, tegen de klok in."""
        t = self.hoek(q)
        rond = [self.punt(t - 2 * t * i / n, q) for i in range(n + 1)]
        return [(self.u - self.half + q, z0), (self.u + self.half - q, z0), *((self.u + u, z) for u, z in rond)]


def _plat(B, st, mat, punten, d):
    B.vlak(mat, [st.p(u, z, d) for u, z in punten])


def _rij(B, st, mat, A, C, s):
    """Strook tussen twee profielen van voor naar achter. A ligt lager langs de rand dan C; s = 1 voor de rechterkant."""
    for (a0, a1), (c0, c1) in zip(zip(A, A[1:]), zip(C, C[1:])):
        q = [a1, a0, c0, c1]
        q = [p for i, p in enumerate(q) if p != q[i - 1]]
        if len(q) > 2:
            B.vlak(mat, [st.p(*p) for p in (q if s > 0 else q[::-1])])


def _lagen(banden, z0, z1, mat=MUUR):
    """Verdeel een hoogte in metselwerk en banden van natuursteen: [(onder, boven, materiaal), ...]."""
    uit, z = [], z0
    for a, b in banden:
        if b <= z0 or a >= z1:
            continue
        if a > z:
            uit.append((z, a, mat))
        uit.append((max(a, z), min(b, z1), STEEN))
        z = b
    if z < z1:
        uit.append((z, z1, mat))
    return uit


def _hoeken(boog, kleuren, n):
    """De hoeken waarop _veeg de halve boog in rechte stukken verdeelt, van de geboorte naar de kruin."""
    grens = [boog.hoek(), *sorted({h for h, _ in kleuren if h > 0}, reverse=True), 0.0]
    hoeken = grens[:1]
    for a, b in zip(grens, grens[1:]):
        k = max(1, math.ceil((a - b) / boog.hoek() * n - 1e-6))
        hoeken += [a + (b - a) * i / k for i in range(1, k + 1)]
    return hoeken


def _veeg(B, st, boog, profiel, lagen, kleuren, n):
    """Een profiel [(q, d), ...] langs beide stijlen en de boog. lagen: [(onder, boven, materiaal)] voor de stijlen, de laatste loopt door
    tot de boog; kleuren: [(hoek, materiaal), ...], het materiaal vanaf die hoek naar beneden, gerekend vanaf de kruin."""
    hoeken = [None, *_hoeken(boog, kleuren, n)[1:]]
    for s in (-1, 1):
        def stijl(z):
            return [(boog.u + s * (boog.half - q), min(z, boog.geboorte(q)), d) for q, d in profiel]

        def rond(h):
            return [(boog.u + s * boog.punt(boog.hoek(q) if h is None else h, q)[0], boog.punt(boog.hoek(q) if h is None else h, q)[1], d)
                    for q, d in profiel]

        for i, (z0, z1, mat) in enumerate(lagen):
            _rij(B, st, mat, stijl(z0), stijl(1e3 if i == len(lagen) - 1 else z1), s)
        for h, k in zip(hoeken, hoeken[1:]):
            mid = ((boog.hoek() if h is None else h) + k) / 2
            mat = [m for a, m in kleuren if a <= mid][-1]
            _rij(B, st, mat, rond(h), rond(k), s)


def _tussen(B, st, mat, us, onder, boven, d):
    """Vlak tussen twee lijnen onder(u) en boven(u), in stroken."""
    for a, b in zip(us, us[1:]):
        mid = (a + b) / 2
        e = min(1e-6, (b - a) / 4)
        p = [(a, onder(a + e, mid)), (b, onder(b - e, mid)), (b, boven(b - e, mid)), (a, boven(a + e, mid))]
        if p[3][1] - p[0][1] < 1e-5 and p[2][1] - p[1][1] < 1e-5:
            continue
        p = [q for i, q in enumerate(p) if abs(q[0] - p[i - 1][0]) + abs(q[1] - p[i - 1][1]) > 1e-6]
        _plat(B, st, mat, p, d)


def _doos(B, st, mat, u0, u1, z0, z1, d0, d1, zij=True):
    """Doos zonder achterkant; zonder zij alleen de voorkant."""
    if zij:
        B.sdoos(st, mat, u0, u1, z0, z1, d0, d1)
    else:
        _plat(B, st, mat, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)], d1)


def _schuin(B, st, mat, u0, u1, z0, d0, z1, d1):
    """Hellend vlak over de breedte, van (z0, d0) aan de voorkant naar (z1, d1) erboven of erachter."""
    B.vlak(mat, [st.p(u0, z0, d0), st.p(u1, z0, d0), st.p(u1, z1, d1), st.p(u0, z1, d1)])


# ------------------------------------------------------------ muur, lisenen en plint

def _muurvlak(B, st, a, b, z0, z1, banden, d=0.0):
    for za, zb, mat in _lagen(banden, z0, z1) if B.detail else [(z0, z1, MUUR)]:
        _plat(B, st, mat, [(a, za), (b, za), (b, zb), (a, zb)], d)


def _liseen(B, st, a, b, z0, z1, d, banden, kanten=(-1, 1)):
    """Voorkant en zijkanten, met de banden erin. kanten: welke zijkanten; aan het eind van de gevel is dat vlak er al."""
    _muurvlak(B, st, a, b, z0, z1, banden, d)
    for za, zb, mat in _lagen(banden, z0, z1) if B.detail else [(z0, z1, MUUR)]:
        if -1 in kanten:
            B.vlak(mat, [st.p(a, za, 0), st.p(a, za, d), st.p(a, zb, d), st.p(a, zb, 0)])
        if 1 in kanten:
            B.vlak(mat, [st.p(b, za, d), st.p(b, za, 0), st.p(b, zb, 0), st.p(b, zb, d)])


def _plint(B, st, pad, profiel):
    """De plint langs een pad van rechte hoeken in (u, d), met de wand links van de looprichting."""
    n = [(-(q[1] - p[1]), q[0] - p[0]) for p, q in zip(pad, pad[1:])]
    n = [(x / math.hypot(x, y), y / math.hypot(x, y)) for x, y in n]
    norm = [n[0], *((a[0] + b[0], a[1] + b[1]) for a, b in zip(n, n[1:])), n[-1]]
    if not fijn(B):
        profiel = [profiel[0], profiel[1], profiel[-1]]

    def punt(i, z, e):
        return st.p(pad[i][0] + norm[i][0] * e, z, pad[i][1] + norm[i][1] * e)

    for k, ((z1, e1), (z0, e0)) in enumerate(zip(profiel, [*profiel[1:], (ONDER, profiel[-1][1])])):
        mat = STEEN if k < len(profiel) - 1 else MUUR
        for i in range(len(pad) - 1):
            B.vlak(mat, [punt(i, z0, e0), punt(i + 1, z0, e0), punt(i + 1, z1, e1), punt(i, z1, e1)])


def _vak(B, st, a, b, z1, banden, uc=None, boog=None, z0=ONDER):
    """De muur tussen twee lisenen, met een opening waarvan de rand boog is. z0: onderkant van de opening."""
    if boog is None:
        _muurvlak(B, st, a, b, ONDER, z1, banden)
        return
    if z0 > ONDER:
        _muurvlak(B, st, uc - boog.half, uc + boog.half, ONDER, z0, banden)
    _muurvlak(B, st, a, uc - boog.half, ONDER, z1, banden)
    _muurvlak(B, st, uc + boog.half, b, ONDER, z1, banden)
    t = boog.hoek()
    n = 10 if fijn(B) else 3
    us = [uc + boog.r * math.sin(t * i / n) for i in range(-n, n + 1)]
    _tussen(B, st, MUUR, us, lambda u, _: boog.z(u - uc), lambda u, _: z1, 0.0)


# ------------------------------------------------------------ boog, dagkant en aanzet

def _kraal(vol, eind):
    """Profiel van de dagkant: een ronde kraal op de hoek, een groef en dan recht naar achter (F65728, F45949)."""
    if not vol:
        return [(0.0, 0.0), (0.05, -0.03), (0.025, -0.085), (0.025, eind)]
    c, d, r = 0.038, -0.042, 0.036
    rond = [(c + r * math.sin(math.radians(h)), d + r * math.cos(math.radians(h))) for h in range(-80, 149, 12)]
    return [(0.0, 0.0), (0.0, -0.026), *rond, (0.025, -0.084), (0.025, eind)]


def _vertanding(B, st, boog, banden, z0, breed):
    """Rode stenen naast de opening, om en om kort en lang. breed: hoe ver ze naast de opening doorlopen, [kort, lang]."""
    vakken = [q[:2] for q in _lagen(banden, z0, banden[-1][0]) if q[2] == MUUR]
    for j, (za, zb) in enumerate(reversed(vakken)):
        for k in range(math.floor(za / LAAG), math.ceil(zb / LAAG)):
            a, b = max(za, k * LAAG), min(zb, (k + 1) * LAAG)
            if b - a < 0.02:
                continue
            laag = int(((a + b) / 2 - za) / (zb - za) * 10)     # tien lagen tussen twee banden; in het bovenste vak is de onderste lang
            u = breed[0] if (laag + j) % 2 else breed[1]
            for s in (-1, 1):
                for mat, q1, v, d in ((VOEG, u + 0.009, 0.0, 0.002), (ROOD, u, 0.0045, 0.004)):
                    p = [(boog.half, a + v), (boog.half + q1, a + v), (boog.half + q1, b - v), (boog.half, b - v)]
                    _plat(B, st, mat, [(boog.u + s * e, z) for e, z in p][::s], d)


def _kraalvoegen(B, st, boog, profiel, banden, z0, vakken, hoeken):
    """De voegen tussen de profielstenen van de kraal, als strook van 8 mm net voor het profiel: langs de stijlen op elke laag, in de boog
    op dezelfde plaats als de voegen van de ring. vakken: de stukken boog van baksteen, als hoeken vanaf de kruin. hoeken: uit _hoeken."""
    n = [(p[1] - q[1], q[0] - p[0]) for p, q in zip(profiel, profiel[1:])]      # naar de opening en naar voren
    n = [(x / math.hypot(x, y), y / math.hypot(x, y)) for x, y in n]
    n = [n[0], *((a[0] + b[0], a[1] + b[1]) for a, b in zip(n, n[1:])), n[-1]]
    lijn = [(q + 0.0007 * x / math.hypot(x, y), d + 0.0007 * y / math.hypot(x, y)) for (q, d), (x, y) in zip(profiel, n)]
    top = min(boog.geboorte(q) for q, _ in lijn)
    for za, zb, mat in _lagen(banden, z0, top):
        for k in range(math.ceil((za + 0.01) / LAAG), math.floor((zb - 0.01) / LAAG) + 1) if mat == MUUR else ():
            for s in (-1, 1):
                _rij(B, st, VOEG, *([(boog.u + s * (boog.half - q), k * LAAG + e, d) for q, d in lijn] for e in (-0.004, 0.004)), s)

    def rond(h, s):
        a, b = next(w for w in zip(hoeken, hoeken[1:]) if w[1] <= h)            # de kraal is hier een recht stuk van a tot b
        f = math.cos((a - b) / 2) / math.cos(h - (a + b) / 2)
        return [(boog.u + s * f * (boog.r - q) * math.sin(h), boog.zc + f * (boog.r - q) * math.cos(h), d) for q, d in lijn]

    for a, b in vakken:
        aantal = boogdeling(a, b, boog.r + boog.dik / 2, STEEK)
        for i in range(1, aantal):
            h, e = a + (b - a) * i / aantal, 0.004 / boog.r
            if h < boog.hoek(max(q for q, _ in lijn)):
                for s in (-1, 1):
                    _rij(B, st, VOEG, rond(h + e, s), rond(h - e, s), s)


def _rand(B, st, boog, m, banden, z0, eind):
    """De boogring met lichte blokken, de aanzetblokken, en de kraal eromheen."""
    vol, plint = fijn(B), m["plint"]
    graden = [[math.radians(h) for h in q] for q in m["blokken_graden"]]
    blokken = [(-graden[0][1], graden[0][1])] + [q for a, b in graden[1:] for q in ((-b, -a), (a, b))]
    if B.detail:
        boogstenen(B, st, 0.0, boog.zc, boog.r, boog.dik, (-boog.eind, boog.eind), blokken, web=0.02, steek=STEEK, steen=ROOD)
    kleuren = [(0.0, STEEN), (graden[0][1], KRAAL), (graden[1][0], STEEN), (graden[1][1], KRAAL), (boog.eind, STEEN)] if vol else [(0.0, MUUR)]
    n = 16 if vol else 3
    _veeg(B, st, boog, _kraal(vol, eind), _lagen(banden, z0, boog.geboorte(), KRAAL if vol else MUUR) if B.detail
          else [(z0, boog.geboorte(), MUUR)], kleuren, n)
    if vol:
        if "vertanding_m" in m:
            _vertanding(B, st, boog, banden, max(z0, plint), m["vertanding_m"])
        _kraalvoegen(B, st, boog, _kraal(vol, eind), banden, max(z0, plint), [(graden[0][1], graden[1][0]), (graden[1][1], boog.eind)],
                     _hoeken(boog, kleuren, n))
    if not B.detail:
        return
    buiten, za, zb = m["aanzet"]
    uit = voor(B, 0.03, "blok")
    (ui, zi), (uo, zo) = boog.punt(boog.eind), boog.punt(boog.eind, -boog.dik)
    for s in (-1, 1):
        q = [(s * u, z) for u, z in ((boog.half, za), (buiten, za), (buiten, zb), (uo, zb), (uo, zo), (ui, zi), (boog.half, boog.geboorte()))]
        q = [p for i, p in enumerate(q) if math.dist(p, q[i - 1]) > 0.002][::s]
        B.hex(STEEN, [st.p(*p) for p in q], [st.p(*p, uit) for p in q], rug=False)
        if vol:         # stootsteen waar de kraal op de plint uitkomt
            u0, u1 = sorted((s * (boog.half - 0.08), s * (boog.half + 0.002)))
            if z0 < plint:
                z, k = plint - 0.012, plint + 0.038
                B.sdoos(st, STEEN, u0, u1, plint - 0.152, z, -0.088, 0.006)
                B.hex(STEEN, [st.p(u0, z, -0.088), st.p(u1, z, -0.088), st.p(u1, z, 0.006), st.p(u0, z, 0.006)][::-1],
                      [st.p(u0 + 0.02, k, -0.07), st.p(u1 - 0.02, k, -0.07), st.p(u1 - 0.02, k, -0.014), st.p(u0 + 0.02, k, -0.014)][::-1], rug=False)


# ------------------------------------------------------------ boogvelden van de vleugels

def _veldstenen(soort, half, z0, z1):
    """De stenen van het siermetselwerk als [(materiaal, veelhoek), ...] om het hart. Maten van F65728 en F45949, op 1500 px/m rechtgezet."""
    uit = []

    def zet_(mat, u, z, punten):
        uit.append((mat, [(u + a, z + b) for a, b in punten]))

    if soort == "vlecht":           # donkere stenen om en om schuin naar links en rechts, met lichte ertussen
        steek, laag, lang, breed = 0.177, 0.0835, 0.066, 0.022
        w = math.sqrt(0.5)
        for j in range(int((z1 - z0) / laag) + 3):
            s = 1 if j % 2 else -1
            for i in range(-7, 8):
                u, z = (i + (0.5 if j % 2 else 0.0)) * steek, z0 + 0.035 + (j - 0.0) * laag
                for mat, du, a, b in ((DONKER, 0.0, lang, breed), (STEEN, steek / 2, lang * 0.42, breed)):
                    p = [(-a, -b), (a, -b), (a, b), (-a, b)]
                    zet_(mat, u + du, z, [((x - s * y) * w, (s * x + y) * w) for x, y in p])
    elif soort in ("ster", "ruitster"):     # ring van vier donkere stenen om een licht vierkant op zijn punt
        ster = soort == "ster"
        su, sz, hz = (0.248, 0.13, 0.078) if ster else (0.22, 0.125, 0.06)
        for j in range(int((z1 - z0) / sz) + 3):
            for i in range(-6, 7):
                u, z = (i + (0.5 if ster and j % 2 else 0.0)) * su, z0 + 0.075 + (j - 0.5 + 0.5 * ster) * sz
                f, v, k = hz / 0.078, 0.003, 0.042
                for a in (-1, 1):
                    for b in (-1, 1):
                        p = [(a * x, b * f * y) for x, y in ((v, k + v), (k + v, v), (0.078, v), (0.078, 0.045), (0.05, 0.078), (v, 0.078))]
                        zet_(DONKER, u, z, p if a * b > 0 else p[::-1])
                zet_(STEEN, u, z, [(k - 0.004, 0), (0, (k - 0.004) * f), (-k + 0.004, 0), (0, (0.004 - k) * f)])
                if ster:            # de lichte steen tussen twee ringen
                    zet_(STEEN, u + su / 2, z, [(-0.04, -0.045), (0.04, -0.045), (0.04, 0.0), (-0.04, 0.03)])
    else:                           # blok: strekken om en om met een licht vierkant; schub: hetzelfde met halfronde stenen
        su, sz = (0.2205, 0.0655) if soort == "blok" else (0.222, 0.066)
        steen = [(-0.066, -0.025), (0.066, -0.025), (0.066, 0.025), (-0.066, 0.025)] if soort == "blok" else \
                [(-0.07, -0.024), (0.07, -0.024), (0.06, 0.004), (0.034, 0.024), (-0.034, 0.024), (-0.06, 0.004)]
        for j in range(int((z1 - z0) / sz) + 2):
            for i in range(-6, 7):
                u, z = (i + (0.5 if j % 2 else 0.0)) * su, z0 + 0.036 + j * sz
                zet_(DONKER, u, z, steen)
                zet_(STEEN, u + su / 2, z, [(-0.03, -0.025), (0.03, -0.025), (0.03, 0.025), (-0.03, 0.025)])
    return uit


def _boogveld(B, st, boog, z0, d, soort):
    omtrek = boog.omtrek(0.02, z0, 20 if fijn(B) else 6)
    _plat(B, st, "siersteen" if fijn(B) else MUUR, omtrek, d)
    if fijn(B):
        for mat, p in _veldstenen(soort, boog.half, z0, boog.zc + boog.r):
            p = _knip(p, omtrek)
            if p:
                _plat(B, st, mat, p, d + 0.003)


# ------------------------------------------------------------ deuren

def _afgeschuind(B, st, mat, a, b, z0, z1, d, diep, kanten, af, stop):
    """Een stijl van een deur tussen twee regels. kanten: aan welke zijden (-1, 1) een ruit of paneel grenst; daar is de rand afgeschuind.
    stop: hoe ver de afschuining van de regel eronder en erboven wegblijft. Boven houdt hij abrupt op, onder loopt hij uit in een punt (F65728).
    diep: achterkant van de zijkanten."""
    if not fijn(B):
        _plat(B, st, mat, [(a, z0), (b, z0), (b, z1), (a, z1)], d)
        return
    onder, boven = stop
    zs = [z0, z0 + onder - 0.03, z0 + onder, z1 - boven, z1 - boven + 0.006, z1]
    assert zs == sorted(zs), "de stops passen niet tussen de regels"
    in_ = [0.0, 0.0, af, af, 0.0, 0.0]
    li, re = -1 in kanten, 1 in kanten
    for i in range(5):
        _plat(B, st, mat, [(a + in_[i] * li, zs[i]), (b - in_[i] * re, zs[i]), (b - in_[i + 1] * re, zs[i + 1]), (a + in_[i + 1] * li, zs[i + 1])], d)
        for s, u in ((-1, a), (1, b)):
            if s in kanten:         # een zijkant kijkt van de stijl af: de linkerkant van een stijl is de rechterkant van een ruit
                A, C = ([(u - s * in_[k], zs[k], d), (u, zs[k], d - in_[k]), (u, zs[k], diep)] for k in (i, i + 1))
                _rij(B, st, mat, A, C, -s)


def ruitboog(a, z1, hoek, n=6):
    """De bovenhoek van de buitenste ruit van een haldeur, van de stijl naar de regel: tussen een rechte schuine kant en een kwart ellips in (F45949)."""
    rb, rh = hoek
    uit = []
    for i in range(n + 1):
        t = i / n
        h = math.pi / 2 * t
        uit.append((a - rb + rb * ((1 - t) + math.cos(h)) / 2, z1 - rh + rh * (t + math.sin(h)) / 2))
    return uit


def _paneel(B, st, a, b, z0, z1, d):
    """Verdiept paneel met een schuin oplopende rand. De zijkanten horen bij de stijlen ernaast (_afgeschuind)."""
    if not fijn(B):
        _plat(B, st, DEUR, [(a, z0), (b, z0), (b, z1), (a, z1)], d - 0.02)
        return
    B.vlak(DEUR, [st.p(a, z0, d), st.p(b, z0, d), st.p(b, z0, d - 0.022), st.p(a, z0, d - 0.022)])
    B.vlak(DEUR, [st.p(a, z1, d - 0.022), st.p(b, z1, d - 0.022), st.p(b, z1, d), st.p(a, z1, d)])
    _plat(B, st, DEUR, [(a, z0), (b, z0), (b, z1), (a, z1)], d - 0.022)
    k0, k1 = 0.022, 0.05
    achter, voor_ = ([st.p(p, q, e) for p, q in ((a + k, z0 + k), (b - k, z0 + k), (b - k, z1 - k), (a + k, z1 - k))]
                     for k, e in ((k0, d - 0.021), (k1, d - 0.008)))
    B.hex(DEUR, achter, voor_, rug=False)


def _draaiwerk(B, mat, hart, as_, profiel, n=12):
    """Massief draaistuk met afgedekte uiteinden. Profiel van achter naar voren in mm."""
    as_ = as_.normalized()
    a = as_.cross(Z).normalized()
    b = as_.cross(a)
    rond = [a * math.cos(math.tau * i / n) + b * math.sin(math.tau * i / n) for i in range(n)]
    vorig = None
    for t, r in profiel:
        ring = [hart + as_ * (t / 1000) + v * (r / 1000) for v in rond]
        if vorig is None:
            B.vlak(mat, ring[::-1])
        else:
            for i in range(n):
                B.vlak(mat, [vorig[i - 1], vorig[i], ring[i], ring[i - 1]])
        vorig = ring
    B.vlak(mat, vorig)


def _slot(B, st, mat, u, z, d, s):
    """Perrondeur. RAN F65728, (2416,1298) en F45949, (2728,1770). De donkere plek onder de kruk ligt
    op beide foto's ongeveer 110 mm lager (B). Uitleg als sleutelgat, profiel van de plaat en draaiwerk C."""
    # Het voorvlak loopt tot aan een echte opening. De vernauwing onder het oog en de
    # omgezette rand zijn van dichtbij zichtbaar. Paren (buitenrand, gat) in mm, van onder naar boven.
    half = [((0, -147), (0, -126)), ((14, -147), (5, -126)), ((20, -141), (4, -120)),
            ((20, -113), (3, -110)), ((20, -103), (7, -107)), ((20, -91), (8, -102)),
            ((20, 25), (6, -97)), ((14, 31), (3, -95)), ((0, 31), (0, -94))]
    rand, gat = zip(*half)

    def lus(helft, diepte, krimp=0):
        punten = [*helft, *((-a, b) for a, b in helft[-2:0:-1])]
        return [st.p(u + (a - krimp * a / 20) / 1000, z + (b - krimp * (b + 58) / 89) / 1000,
                     d + diepte / 1000) for a, b in punten]

    bodem = lus(gat, 0.6)
    ringen = (lus(rand, 0), lus(rand, 4), lus(rand, 6, 2), lus(gat, 6), bodem)
    for achter, voor_ in zip(ringen, ringen[1:]):
        for i in range(len(achter)):
            B.vlak(mat, [achter[i - 1], achter[i], voor_[i], voor_[i - 1]])
    for i in range(1, len(gat) - 1):
        B.vlak(IJZER, [bodem[-i], bodem[i], bodem[i + 1], *([bodem[-i - 1]] if i + 2 < len(gat) else [])])
    for h in (-0.134, 0.023):
        _draaiwerk(B, mat, st.p(u, z + h, d), st.n, [(5, 3.5), (6.6, 3.5), (7.5, 2)], 8)
    # Rozet, hals en kruk aan weerszijden van dezelfde stift, boven het sleutelgat.
    _draaiwerk(B, mat, st.p(u, z, d), st.n,
               [(5, 18), (9, 18), (11, 16), (11, 13), (14, 12), (16, 9), (37, 9), (44, 8)])
    _draaiwerk(B, mat, st.p(u, z, d + 0.045), st.u * s - Z * 0.042,
               [(-11, 6), (-9, 10), (-5, 12), (9, 12), (14, 8), (34, 8),
                (39, 10), (77, 12), (96, 11), (107, 9), (113, 6), (115, 3)])


def _hengsel(B, st, u, z, d):
    """Zichtbare helft van de scharnierknoop op de bestaande as. Hoogten uit F45949 en F65728, geleding C."""
    boog = [(math.cos(i * math.pi / 8), math.sin(i * math.pi / 8)) for i in range(9)]
    profiel = [(-60, 8), (-57, 11), (-22, 11), (-21, 9), (-19, 9), (-18, 12),
               (18, 12), (19, 9), (21, 9), (22, 11), (57, 11), (60, 8)]
    ringen = [[st.p(u + x * r / 1000, z + h / 1000, d + y * r / 1000) for x, y in boog]
              for h, r in profiel]
    B.vlak(IJZER, ringen[0])
    for laag, hoog in zip(ringen, ringen[1:]):
        for i in range(1, len(laag)):
            B.vlak(IJZER, [laag[i], laag[i - 1], hoog[i - 1], hoog[i]])
        # Aan de bladzijde ligt het hout in hetzelfde vlak. Sluit alleen de vrije helft af.
        a = 0 if u > 0 else -1
        x, y = (st.p(u, ring[a].z - st.o.z, d) for ring in (laag, hoog))
        B.vlak(IJZER, [laag[a], x, y, hoog[a]][::(1 if u > 0 else -1)])
    B.vlak(IJZER, ringen[-1][::-1])


def _deur(B, st, q, stijlen, regels, d, top, hoek=None, ruithoek=None, diep=None, binnen=False, bladen=(-1, 1)):
    """Dubbele deur met per vleugel acht vakken: drie rijen van twee ruiten en onderin twee panelen.

    q: de maten van het snijwerk en het beslag. stijlen: [van, tot] uit het hart; regels: [onder, boven]. hoek en ruithoek: [breedte, hoogte] van de schuine bovenhoek van de vleugel
    en van zijn buitenste ruit (de deuren van de hal). diep: waar het glas zit; zonder is dat de achterkant van het blad. binnen: het materiaal van de kruk aan de andere kant
    van dezelfde deur, dus zonder hengsels en met de kruk op dezelfde vleugel. bladen: welke vleugels, -1 links en 1 rechts. De lat hoort bij
    de linkervleugel, van de getekende kant af gezien."""
    vol, diep = fijn(B), d - DIK if diep is None else diep
    ub = stijlen[-1][1]
    roeden, af = range(2, len(regels) - 1), q["afschuining_m"][1]
    for s in bladen:
        def sp(a, b):
            return sorted((s * a, s * b))

        for i, (z0, z1) in enumerate(regels):
            if hoek and i == len(regels) - 1:
                bij = ub - hoek[0] * (z0 - top + hoek[1]) / hoek[1] if z0 > top - hoek[1] else ub
                p = [(stijlen[0][0], z0), (bij, z0), *([(ub, top - hoek[1])] if bij == ub else []), (ub - hoek[0], z1), (stijlen[0][0], z1)]
                _plat(B, st, DEUR, [(s * u, z) for u, z in p][::s], d)
            elif vol and i in roeden:       # dunne regel tussen twee ruiten: de stijlen lopen door, ertussen is hij boven en onder afgeschuind
                m, h = (z0 + z1) / 2, q["roede_m"] / 2
                for a, b in stijlen:
                    _plat(B, st, DEUR, [(u, z) for u, z in zip((*sp(a, b), *sp(a, b)[::-1]), (z0, z0, z1, z1))], d)
                for (_, a), (b, _) in zip(stijlen, stijlen[1:]):
                    u0, u1 = sp(a, b)
                    _plat(B, st, DEUR, [(u0, m - h), (u1, m - h), (u1, m + h), (u0, m + h)], d)
                    _schuin(B, st, DEUR, u0, u1, z0, d - af, m - h, d)
                    _schuin(B, st, DEUR, u0, u1, m + h, d, z1, d - af)
                    for k, u in ((1, u0), (-1, u1)):        # de zijkant van de stijl, waar de regel terugwijkt
                        for za, zb in ((z0, m - h), (z1, m + h)):
                            B.vlak(DEUR, [st.p(u, za, d), st.p(u, za, d - af), st.p(u, zb, d)][::k if za < zb else -k])
            else:
                _plat(B, st, DEUR, [(u, z) for u, z in zip((*sp(stijlen[0][0], ub), *sp(stijlen[0][0], ub)[::-1]), (z0, z0, z1, z1))], d)
        for i, ((_, z0), (z1, _)) in enumerate(zip(regels, regels[1:])):
            boven = bool(hoek) and i == len(regels) - 2
            for k, (a, b) in enumerate(stijlen):
                u0, u1 = sp(a, b)
                kanten = {0: (s,), 1: (-1, 1), 2: (-s,)}[k]
                if boven and k == 2:        # de buitenstijl loopt schuin weg naar de bovenregel
                    p = [(a, z0), (b, z0), (b, top - hoek[1]), (ub - hoek[0] * (z1 - top + hoek[1]) / hoek[1], z1), (a, z1)] \
                        if z1 > top - hoek[1] else [(a, z0), (b, z0), (b, z1), (a, z1)]
                    _plat(B, st, DEUR, [(s * u, z) for u, z in p][::s], d)
                    if vol:
                        _rij(B, st, DEUR, [(s * a, z0, d), (s * a, z0, diep)], [(s * a, z1, d), (s * a, z1, diep)], s)
                    rb, rh = ruithoek
                    boog = ruitboog(a, z1, ruithoek) if vol else [(a, z1 - rh), (a - rb, z1)]
                    for (u0, h0), (u1, h1) in zip(boog, boog[1:]):
                        _plat(B, st, DEUR, [(s * u, z) for u, z in ((u0, h0), (a, z1), (u1, h1))][::s], d)
                        if vol:
                            _rij(B, st, DEUR, [(s * u0, h0, d), (s * u0, h0, diep)], [(s * u1, h1, d), (s * u1, h1, diep)], s)
                    continue
                # onderin tussen de panelen, die 0,022 m verdiept liggen, is de afschuining smaller
                _afgeschuind(B, st, DEUR, u0, u1, z0, z1, d, diep if i else d - 0.022, kanten, q["afschuining_m"][min(i, 1)], q["stop_m"][i])
            for (_, a), (b, _) in zip(stijlen, stijlen[1:]):
                u0, u1 = sp(a, b)
                if i == 0:
                    _paneel(B, st, u0, u1, z0, z1, d)
                elif vol:           # boven- en onderkant van de ruit
                    d0, d1 = (d - af * (k in roeden) for k in (i, i + 1))
                    B.vlak(DEUR, [st.p(u0, z0, d0), st.p(u1, z0, d0), st.p(u1, z0, diep), st.p(u0, z0, diep)])
                    B.vlak(DEUR, [st.p(u0, z1, diep), st.p(u1, z1, diep), st.p(u1, z1, d1), st.p(u0, z1, d1)])
        if vol and not binnen:      # hengsels
            for z in q["hengsels_m"]:
                _hengsel(B, st, s * ub, z, d)
    # de lat op de sluiting met twee kralen, en de kruk op de linkervleugel (van het perron af gezien)
    a, z0 = stijlen[0][0], regels[0][0]
    b, uit = q["lat_m"]
    kruk = 1 if binnen else -1
    u0, u1 = -a if -1 in bladen else 0.0, a if 1 in bladen else 0.0
    _plat(B, st, DEUR, [(u0, z0), (u1, z0), (u1, top), (u0, top)], d)
    if vol and -1 in bladen:
        rond = [(-b / 2, 0.0), (-b / 2, uit * 0.55), (-b * 0.36, uit), (-b * 0.12, uit), (0.0, uit * 0.7), (b * 0.12, uit), (b * 0.36, uit), (b / 2, uit * 0.55), (b / 2, 0.0)]
        for (ua, da), (ub_, db) in zip(rond, rond[1:]):
            B.vlak(DEUR, [st.p(ua, z0, d + da), st.p(ub_, z0, d + db), st.p(ub_, top - 0.01, d + db), st.p(ua, top - 0.01, d + da)])
        B.vlak(DEUR, [st.p(u, top - 0.01, d + e) for u, e in rond])
    if vol and kruk in bladen:
        _slot(B, st, binnen or IJZER, kruk * (a + 0.055), q["kruk_m"], d, kruk)
    if not vol and -1 in bladen:
        _doos(B, st, DEUR, -b / 2, b / 2, z0, top, d, d + uit)


# ------------------------------------------------------------ vleugels en hoekgebouwen

def _middenstijl(B, st, uc, z0, z1, breed, smal, d, diep):
    """Middenstijl van het bovenlicht: vierkante kop en voet, daartussen afgeschuinde hoeken (F65728)."""
    h, k = breed / 2, smal / 2
    if not fijn(B):
        B.sdoos(st, KOZIJN, uc - h, uc + h, z0, z1, diep, d)
        return
    f = h - k
    zs = [(z0, h), (z0 + 0.17, h), (z0 + 0.235, k), (z1 - 0.15, k), (z1 - 0.115, h), (z1, h)]
    for (za, a), (zb, b) in zip(zs, zs[1:]):
        _plat(B, st, KOZIJN, [(uc - a, za), (uc + a, za), (uc + b, zb), (uc - b, zb)], d)
        for s in (-1, 1):
            A, C = ([(uc + s * w, z, d), (uc + s * h, z, d - (h - w)), (uc + s * h, z, diep)] for z, w in ((za, a), (zb, b)))
            _rij(B, st, KOZIJN, A, C, -s)


def _vleugeldeur(B, st, m, banden, boog, dicht=True):
    """Alles in de opening van een vleugelvak, op het boogveld en het glas na. dicht: anders alleen het kozijn; de bladen staan dan open (deurbladen)."""
    vol = fijn(B)
    d = m["kozijn_d_m"]
    achter = d - 0.065
    half = boog.half - 0.025
    _rand(B, st, boog, m, banden, ONDER, d - 0.02)
    (r0, r1), (k0, k1) = m["regels_m"]
    licht, bij_deur, hart, breed, smal = m["stijlen_m"]
    top = m["deur"]["top_m"]
    za, zb = m["latei_m"]
    if vol:                         # latei: een smalle lijst boven een terugliggende
        B.sdoos(st, IJZER, -half, half, za + 0.03, zb, d - 0.01, d + 0.035)
        B.sdoos(st, IJZER, -half, half, za, za + 0.03, d - 0.01, d + 0.015)
    else:
        _plat(B, st, IJZER, [(-half, za), (half, za), (half, zb), (-half, zb)], d - 0.005)
    # kozijn: stijlen, bovenregel, onderregel en kalf
    for s in (-1, 1):
        for u, z0, z1 in ((licht, k1, r0), (bij_deur, ONDER, k0)):
            a, b = sorted((s * u, s * half))
            _plat(B, st, KOZIJN, [(a, z0), (b, z0), (b, z1), (a, z1)], d)
            _rij(B, st, KOZIJN, [(s * u, z0, d), (s * u, z0, achter)], [(s * u, z1, d), (s * u, z1, achter)], s)
    _doos(B, st, KOZIJN, -half, half, r0, r1, achter, d)
    if vol:
        _schuin(B, st, KOZIJN, -half, half, k0 + 0.075, d + 0.02, k1, d - 0.02)
        _schuin(B, st, KOZIJN, -half, half, k1, d - 0.02, k1 + 0.001, achter)
        B.sdoos(st, KOZIJN, -half, half, k0 + 0.02, k0 + 0.075, d - 0.01, d + 0.02)
        _plat(B, st, KOZIJN, [(-half, k0), (half, k0), (half, k0 + 0.02), (-half, k0 + 0.02)], d + 0.006)
        B.vlak(KOZIJN, [st.p(-half, k0, achter), st.p(half, k0, achter), st.p(half, k0, d + 0.006), st.p(-half, k0, d + 0.006)])
    else:
        B.sdoos(st, KOZIJN, -half, half, k0, k1, achter, d + 0.015)
    for s in (-1, 1):
        _middenstijl(B, st, s * hart, k1 - 0.02 if vol else k1, r0, breed, smal, d, achter)
    # drie ramen in donker hout
    da, dv = achter, d - 0.045
    for a, b in ((-licht, -hart - breed / 2), (-hart + breed / 2, hart - breed / 2), (hart + breed / 2, licht)):
        for u0, u1, z0, z1 in ((a, a + 0.045, k1, r0), (b - 0.045, b, k1, r0), (a + 0.045, b - 0.045, k1, k1 + 0.1), (a + 0.045, b - 0.045, r0 - 0.05, r0)):
            _doos(B, st, RAAM, u0, u1, z0, z1, da, dv, zij=vol)
    if dicht:
        q = m["deur"]
        _deur(B, st, q, q["stijlen_m"], q["regels_m"], d - 0.025, top)


# ------------------------------------------------------------ hal

def _lichten(m, jamb, deur):
    """De getoogde lichten naast elkaar: [(hart, halve breedte, geboorte, pijl), ...] van links naar rechts."""
    p = m["penant_m"]
    (zm, pm), (zz, pz) = m["licht_midden_m"], m["licht_zij_m"]
    if not deur:
        w = (jamb - p / 2) / 2
        return [(s * (p / 2 + w), w, zz, pz + 0.03) for s in (-1, 1)]
    c = (jamb - p) / (1 + 2 * m["licht_verhouding"])
    w = c * m["licht_verhouding"]
    return [(-c - p - w, w, zz, pz), (0.0, c, zm, pm), (c + p + w, w, zz, pz)]


def _lichtboog(B, st, licht, dik, d, rand, steen=ROOD):
    """De boog van donkere stenen met een lichte sluitsteen om een licht, geknipt op een bolle rand."""
    def stuk(mat, a0, a1, r0, r1, e):
        n = max(1, math.ceil((a1 - a0) / 0.12))
        for i in range(n):
            h, k = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            p = [(licht.u + r * math.sin(a), licht.zc + r * math.cos(a)) for r, a in ((r0, h), (r1, h), (r1, k), (r0, k))][::-1]
            p = _knip(p, rand)
            if p:
                _plat(B, st, mat, p, d + e)

    t, r = licht.hoek(), licht.r
    k0 = 0.058 / r
    stuk(STEEN, -k0, k0, r, r + dik, 0.004)
    for s in (-1, 1):
        a, b = sorted((s * k0, s * t))
        stuk(VOEG, a, b, r, r + dik, 0.002)
        n = max(3, round((t - k0) * (r + dik / 2) / 0.055))
        w, v = (b - a) / n, 0.004 / (r + dik / 2)
        for i in range(n):
            stuk(steen, a + i * w + v, a + (i + 1) * w - v, r + 0.004, r + dik - 0.004, 0.004)


def _raam(B, st, licht, m, z0, glas_d):
    """IJzeren raam met een lichte stopverfrand, bindroeden en, in het volle model, het lood (F45949)."""
    vol = fijn(B)
    d, af = m["raam_d_m"], m["afschuining_m"]       # het raam sluit aan op de achterkant van de schuine kant
    n = 12 if vol else 4
    randen = ((af, af + 0.015, KOZIJN, 0.0), (af + 0.015, af + 0.037, IJZER, 0.006)) if vol else ((af, af + 0.035, IJZER, 0.0),)
    for q0, q1, mat, e in randen:
        t0, t1 = licht.hoek(q0), licht.hoek(q1)
        buiten = [(licht.half - q0, z0), *(licht.punt(t0 - 2 * t0 * i / n, q0) for i in range(n + 1)), (-licht.half + q0, z0)]
        binnen = [(licht.half - q1, z0), *(licht.punt(t1 - 2 * t1 * i / n, q1) for i in range(n + 1)), (-licht.half + q1, z0)]
        for (a, b), (e0, e1) in zip(zip(buiten, buiten[1:]), zip(binnen, binnen[1:])):
            _plat(B, st, mat, [(licht.u + u, z) for u, z in (a, b, e1, e0)], d + e)
    for (u0, za), (u1, zc) in zip(binnen, binnen[1:]):      # het raam heeft dikte: van de binnenrand terug tot het glas
        B.vlak(IJZER, [st.p(licht.u + u0, za, d + e), st.p(licht.u + u1, zc, d + e), st.p(licht.u + u1, zc, glas_d), st.p(licht.u + u0, za, glas_d)])
    w = licht.half - af - 0.025
    _doos(B, st, KOZIJN if vol else IJZER, licht.u - w, licht.u + w, z0, z0 + 0.03, glas_d, d + 0.004, zij=vol)
    if not vol:
        return
    begin, rij = m["roeden_m"]
    top = licht.zc + licht.r - af - 0.035
    rand = licht.omtrek(af + 0.03, z0 + 0.02, 12)
    lood = "lood_m" in m            # anders is het glas in lood een textuur
    aantal = max(2, round(2 * w / m["lood_m"])) if lood else 1
    p = 2 * w / aantal
    h, dun = 0.034, 0.004
    j0 = math.floor((z0 - begin) / rij)
    for j in range(j0, math.ceil((top - begin) / rij) + 1):
        zb = begin + j * rij
        if j % 2 == 0 and z0 + 0.1 < zb < top - 0.05:
            u = w if zb < licht.geboorte() else math.sqrt(max(0.0, (licht.r - af - 0.03) ** 2 - (zb - licht.zc) ** 2))
            B.sdoos(st, IJZER, licht.u - u, licht.u + u, zb - 0.006, zb + 0.006, glas_d + 0.006, glas_d + 0.016)
        for i in range(-aantal // 2 - 1, aantal // 2 + 2) if lood else ():
            u = licht.u + i * p + (p / 2 if aantal % 2 else 0.0)
            lijnen = [((u, zb + h), (u, zb + rij - h)), ((u, zb + h), (u + p, zb - h)), ((u, zb - h), (u + p, zb + h))]
            for (ua, za), (ub, zc) in lijnen:
                L = math.hypot(ub - ua, zc - za)
                nu, nz = -(zc - za) / L * dun, (ub - ua) / L * dun
                q = _knip([(ua - nu, za - nz), (ub - nu, zc - nz), (ub + nu, zc + nz), (ua + nu, za + nz)], rand)
                if q:
                    _plat(B, st, "lood", q, glas_d + 0.004)


def lichtveld(B, st, m, boog, kant, lichten, steen, lv, lb, glas_d):
    """Het vlak in de boog met de getoogde lichten: de penanten ertussen, het metselwerk en de boogjes erboven, de dagkanten en de ramen.
    Ook voor de ingangen en vensters onder de luifel aan het plein (pleinramen.onderlicht).

    kant: zo ver van de stijl begint het vlak. steen: de speklagen, de laatste tot de geboorte van de lichten. lv en lb: voor- en
    achterkant van de schuine dorpel. Bij drie lichten is het middelste hoger."""
    vol, drie = fijn(B), len(lichten) == 3
    d, af, draam, naad = m["vlak_d_m"], m["afschuining_m"], m["raam_d_m"], boog.half - kant
    zs = min(q.geboorte() for q in lichten)

    # het vlak in de boog: naast en boven de lichten
    penanten = [(a.u + a.half, b.u - b.half) for a, b in zip(lichten, lichten[1:])]
    kolommen = [(-naad, lichten[0].u - lichten[0].half), *penanten, (lichten[-1].u + lichten[-1].half, naad)]
    blok, spits = m.get("voet_m", (0.0, 0.072)) if vol else (0.0, 0.0)
    voet = blok + spits
    for i, (a, b) in enumerate(kolommen):
        for z0, z1, mat in _lagen(steen, lv + voet, zs):
            _plat(B, st, mat, [(a, z0), (b, z0), (b, z1), (a, z1)], d)
        if vol:                     # de voet van de penant is vierkant en loopt spits toe
            p0, p1 = (a if i == 0 else a - af), (b if i == len(kolommen) - 1 else b + af)
            hoek = [(p0, lv), (p1, lv)] if not blok else [(p0, lv + blok), (p0, lv), (p1, lv), (p1, lv + blok)]
            _plat(B, st, STEEN, [*hoek, (b, lv + voet), (a, lv + voet)], d)
    n = 10 if vol else 3
    t = boog.hoek(kant)
    us = {round((boog.r - kant) * math.sin(t * i / n), 6) for i in range(-n, n + 1)} | {-naad, naad}
    for q in lichten:
        tq = q.hoek()
        us |= {round(q.u + q.r * math.sin(tq * i / (6 if vol else 2)), 6) for i in range(-6 if vol else -2, 7 if vol else 3)}
    us = sorted(u for u in us if -naad - 1e-6 <= u <= naad + 1e-6)
    us = [u for i, u in enumerate(us) if i == 0 or u - us[i - 1] > 1e-5]

    def onderlijn(u, mid):
        for q in lichten:
            if abs(mid - q.u) < q.half:
                return q.z(u - q.u)
        return zs

    _tussen(B, st, MUUR, us, onderlijn, lambda u, _: max(zs, boog.z(u, kant)), d)
    if vol:
        rand = boog.omtrek(kant + 0.005, zs - 0.2, 20)
        for i, q in enumerate(lichten):
            grens = rand
            if drie and i != 1:     # aan de kant van het hoge middenlicht stopt de boog tegen de penant
                g = penanten[0 if i == 0 else 1][0 if i == 0 else 1]
                zij = [(-9, 0), (g, 0), (g, 9), (-9, 9)] if i == 0 else [(g, 0), (9, 0), (9, 9), (g, 9)]
                grens = _knip(rand, zij)
            if not drie:            # de twee boogjes van een venster raken elkaar boven de middenstijl
                grens = _knip(rand, [(-9, 0), (0, 0), (0, 9), (-9, 9)] if i == 0 else [(0, 0), (9, 0), (9, 9), (0, 9)])
            _lichtboog(B, st, q, m["lichtboog_m"], d, grens, m.get("boogsteen", ROOD))
        for a, b in penanten if drie else ():       # natuurstenen kop van de penant, tot de aanzet van het middenlicht
            _plat(B, st, STEEN, [(a, zs), (b, zs), (b, lichten[1].geboorte() + 0.09), (a, lichten[1].geboorte() + 0.09)], d + 0.006)

    # dagkanten en ramen van de lichten
    profiel = [(0.0, d), (af, d - af), (af, draam)] if vol else [(0.0, d), (af, draam)]
    for q in lichten:
        lagen = _lagen(steen, lv + voet, q.geboorte())
        if lagen[-1][2] == MUUR and q.geboorte() > zs:
            lagen[-1] = (*lagen[-1][:2], STEEN)
        _veeg(B, st, q, profiel, lagen, [(0.0, MUUR)], 6 if vol else 2)
        if vol:
            for s in (-1, 1):
                w, z = q.u + s * (q.half - af), lv + blok
                if blok:
                    _rij(B, st, STEEN, [(w, lv, d), (w, lv, draam)], [(w, z, d), (w, z, draam)], s)
                _rij(B, st, STEEN, [(w, z, d), (w, z, d - af), (w, z, draam)],
                     [(q.u + s * q.half, lv + voet, d), (w, lv + voet, d - af), (w, lv + voet, draam)], s)
        w = q.half - af
        if vol:
            _schuin(B, st, STEEN, q.u - w, q.u + w, lv, d, lb, draam)
        else:                       # tot in de hoeken van de schuine dagkant, want de voet van de penant ontbreekt hier
            B.vlak(STEEN, [st.p(q.u - q.half, lv, d), st.p(q.u + q.half, lv, d), st.p(q.u + w, lb, draam), st.p(q.u - w, lb, draam)])
        _raam(B, st, q, m, lb, glas_d)
    return kolommen


def _hal(B, st, m, banden, boog, half_deur, dicht=True):
    """Alles in de opening van een vak van de hal, op het glas na."""
    vol = fijn(B)
    d, af, neg = m["vlak_d_m"], m["afschuining_m"], m["neg_m"]
    draam, glas_d = m["raam_d_m"], m["raam_d_m"] - 0.07
    jamb, naad, voor_ = boog.half - neg, boog.half - 0.025, boog.half - neg + af
    la, lv, lb = m["latei_m"]
    deur = half_deur > 0
    v = m["venster"]
    onder = ONDER if deur else v["borstwering_m"] - 0.05
    _rand(B, st, boog, m, banden, ONDER if deur else m["plint"], d)
    lichten = [_Boog.licht(w + af, zg, pijl, u) for u, w, zg, pijl in _lichten(m, jamb, deur)]
    steen = [q for q in banden if q[0] < 5] + [[banden[-1][0], min(q.geboorte() for q in lichten)]]
    if not deur:
        la, lb = v["tussendorpel_m"]
        lv = lb - 0.03
    kolommen = lichtveld(B, st, m, boog, 0.025, lichten, steen, lv, lb, glas_d)
    for a, b in (kolommen[0], kolommen[-1]) if deur else kolommen:
        for z0, z1, mat in _lagen(steen, onder, la):
            _plat(B, st, mat, [(a, z0), (b, z0), (b, z1), (a, z1)], d)

    # de latei, of de tussendorpel van een venster
    if deur:
        _plat(B, st, STEEN, [(-naad, la), (naad, la), (naad, lv), (-naad, lv)], d)
        B.vlak(STEEN, [st.p(-jamb, la, draam - 0.03), st.p(jamb, la, draam - 0.03), st.p(jamb, la, d), st.p(-jamb, la, d)])
        if B.detail:
            uit, z0 = m["console_m"]
            for s in (-1, 1):       # kwartronde console in de hoek onder de latei, met een rol
                p = [(naad, z0), (naad, la), (naad - uit, la), (naad - uit, la - 0.045)]
                if vol:
                    c, r = (naad - uit, z0), uit - 0.045
                    p += [(c[0] + r * math.sin(h), c[1] + 0.03 + (la - z0 - 0.09) * math.cos(h)) for h in (math.radians(g) for g in range(15, 91, 15))]
                    rol = [(naad - uit + 0.022 + 0.024 * math.cos(math.radians(g)), la - 0.062 + 0.024 * math.sin(math.radians(g))) for g in range(0, 360, 45)]
                    q = [(s * u, z) for u, z in rol][::s]
                    B.hex(STEEN, [st.p(*x, draam) for x in q], [st.p(*x, d + 0.008) for x in q], rug=False)
                else:
                    p += [(naad - 0.055, z0)]
                q = [(s * u, z) for u, z in p][::s]
                B.hex(STEEN, [st.p(*x, draam) for x in q], [st.p(*x, d + 0.002) for x in q], rug=False)
        _haldeur(B, st, m, banden, jamb, half_deur, naad, voor_, la, dicht)
    else:
        _venster_onder(B, st, m, steen, lichten, naad, jamb, la, lv, onder, glas_d)


def _dagkant_recht(B, st, m, lagen, u, s, d1):
    """Rechte dagkant met een afgeschuinde hoek; u is de voorrand, s de kant van de opening."""
    d, af = m["vlak_d_m"], m["afschuining_m"]
    for z0, z1, mat in lagen:
        if fijn(B):
            A, C = ([(u, z, d), (u - s * af, z, d - af), (u - s * af, z, d1)] for z in (z0, z1))
        else:
            A, C = ([(u, z, d), (u - s * af, z, d1)] for z in (z0, z1))
        _rij(B, st, mat, A, C, s)


def _haldeur(B, st, m, banden, jamb, half, naad, voor_, la, dicht=True):
    """Deur en kozijn onder de latei: schuine bovenhoeken in kozijn, vleugel en buitenste ruit. Het kozijn is zo donker als de deur (F45949).
    dicht: anders alleen het kozijn; de bladen staan dan als eigen voorwerpen open (deurbladen)."""
    q, vol = m["deur"], fijn(B)
    draam, d, top = m["raam_d_m"], q["d_m"], q["top_m"]
    hb, hh = q["hoek_m"]
    rug = d - 0.02 if dicht else d - DIK - 0.01       # zo ver loopt de binnenkant van het kozijn door
    for s in (-1, 1):
        _dagkant_recht(B, st, m, _lagen(banden, ONDER, la), s * voor_, s, draam - 0.03)
        p = [[(half, ONDER), (jamb, ONDER), (jamb, top - hh), (half, top - hh)],
             [(half, top - hh), (jamb, top - hh), (jamb, la), (half - hb, la), (half - hb, top)]]
        for w in p:
            _plat(B, st, DEUR, [(s * u, z) for u, z in w][::s], draam)
        _rij(B, st, DEUR, [(s * half, ONDER, draam), (s * half, ONDER, rug)], [(s * half, top - hh, draam), (s * half, top - hh, rug)], s)
        _rij(B, st, DEUR, [(s * half, top - hh, draam), (s * half, top - hh, rug)], [(s * (half - hb), top, draam), (s * (half - hb), top, rug)], s)
    w = half - hb
    _plat(B, st, DEUR, [(-w, top), (w, top), (w, la), (-w, la)], draam)
    B.vlak(DEUR, [st.p(-w, top, rug), st.p(w, top, rug), st.p(w, top, draam), st.p(-w, top, draam)])
    if dicht:
        _deur(B, st, q, _halstijlen(q, half), q["regels_m"], d, top, q["hoek_m"], q["ruithoek_m"], d - DIK / 2)


def deurbladen(B, st, deel, naam, soort, q, half, d, top, stijlen, graden, hoeken=(None, None), binnenverf=DEUR):
    """Zet de twee bladen van een deur aan het perron open neer, elk als eigen voorwerp met de oorsprong op de scharnieren: aan de voorkant van het blad,
    bij het kozijn.

    st: het muurvlak met de as van de deur op u = 0; graden: per blad (links, rechts, van het perron af gezien), 90 is haaks naar het perron.
    soort: hal of vleugel; d: de voorkant van het dichte blad; hoeken: de schuine bovenhoek van het blad en van de ruit; binnenverf: de kleur van de binnenkant.
    Een blad is DIK dik, met aan de binnenkant hetzelfde snijwerk (C). Het hangt een centimeter boven de dorpel, zodat het vrij draait."""
    hb, hh = hoeken[0] or (0.0, 0.0)
    regels = [[max(BLAD_ONDER, a), min(b, top)] for a, b in q["regels_m"]]
    z0, oud = regels[0][0], B.v
    for s, open_ in zip((-1, 1), graden):
        vorm = f"deurblad_{soort}_{half:.3f}_{s}"
        if vorm not in B.vormen:
            B.vorm(vorm)
            o = -st.u * (s * half) - st.n * d
            voor_, achter = Stelsel(o, st.n), Stelsel(o, -st.n)
            _deur(B, voor_, q, stijlen, regels, d, top, *hoeken, d - DIK / 2, bladen=(s,))
            i = B.merk()
            _deur(B, achter, q, stijlen, regels, DIK - d, top, *hoeken, DIK / 2 - d, binnen=KOPER, bladen=(-s,))
            B.v[i:] = houtrichting([(binnenverf if mat == DEUR else mat, punten) for mat, punten in B.v[i:]])
            rand = [(0.0, z0), (half, z0), (half, top - hh), *([(half - hb, top)] if hb else []), (0.0, top)]
            for (u0, a), (u1, b) in zip(rand, rand[1:] + rand[:1]):
                _rij(B, voor_, DEUR, [(s * u0, a, d), (s * u0, a, d - DIK)], [(s * u1, b, d), (s * u1, b, d - DIK)], -s)
            # Aan elke kant valt een lat over de naad: aan het perron op de linkervleugel, in de hal op de andere. Hier de achterkant van het overstek.
            lat, e, b = (voor_, d, q["lat_m"][0] / 2) if s < 0 else (achter, DIK - d, q["lat_m"][0] / 2)
            B.vlak(DEUR, [lat.p(u, z, e) for u, z in ((0.0, z0), (0.0, top - 0.01), (b, top - 0.01), (b, z0))])
            u0, u1 = sorted((s * (stijlen[0][1] - 0.01), s * (stijlen[-1][0] + 0.01)))
            _plat(B, voor_, "glas", [(u0, regels[1][1] - 0.01), (u1, regels[1][1] - 0.01), (u1, regels[-1][0] + 0.01), (u0, regels[-1][0] + 0.01)], d - DIK / 2)
        B.plaats(f"{deel}.deurblad_perron_{naam}_{'links' if s < 0 else 'rechts'}", vorm,
                 Matrix.Translation(st.p(s * half, 0, d)) @ Matrix.Rotation(math.radians(s * open_), 4, "Z"))
    B.v = oud


def _halstijlen(q, half):
    """De stijlen van één vleugel van een haldeur, als [van, tot] uit het hart: aan de sluiting, in het midden en aan de hengsels."""
    naald, binnen, midden, buiten = q["stijlen_m"]
    ruit = (half - binnen - midden - buiten) / 2
    return [(naald, binnen), (binnen + ruit, binnen + ruit + midden), (half - buiten, half)]


def haldeur_stand(m, x):
    """Hoe ver de twee bladen van de haldeur op as x openstaan, in graden; 0 is dicht."""
    return next(s for (as_, _, _), s in zip(m["openingen_m"], m["stand_graden"], strict=True) if abs(as_ - abs(x)) < 0.001)


def haldeur_van_binnen(B, p, x, vloer):
    """De kant van de hal van een deur naar het perron: hetzelfde blad als aan het perron (_haldeur), met dezelfde stijlen, regels, schuine hoeken
    en verf. Geen foto toont deze kant. C.

    p: het bouwdeel perronzijde; x: ongeveer het hart (de plattegrond van de hal wijkt tot 0,08 m af van de gevel); vloer: de vloer van de hal.
    Geeft terug: het gevelvlak met u = 0 op het hart van de deur en de normaal naar de hal, de halve breedte, de voorkant van het blad en de
    ruiten als veelhoeken, net voor het glas van de gevel. Van een open deur is er geen blad en zijn er geen ruiten: die staan aan het perron."""
    m = p["benedenzone"]["hal"]
    q = m["deur"]
    as_, _, half = min((o for o in m["openingen_m"] if o[2]), key=lambda o: abs(o[0] - abs(x)))
    st = Stelsel((math.copysign(as_, x), p["y_gevel_m"] - p["benedenzone"]["muur_terug_m"], 0), (0, -1, 0))
    stijlen, regels = _halstijlen(q, half), [[max(vloer, a), b] for a, b in q["regels_m"]]
    d, glas = DIK - q["d_m"], DIK / 2 - q["d_m"]
    if haldeur_stand(m, as_):
        return st, half, d, []
    _deur(B, st, q, stijlen, regels, d, q["top_m"], q["hoek_m"], q["ruithoek_m"], glas, binnen="messing")
    ruiten = []
    for s in (-1, 1):
        for (_, z0), (z1, _) in zip(regels[1:], regels[2:]):
            for (_, a), (b, _) in zip(stijlen, stijlen[1:]):
                hoek = ruitboog(b, z1, q["ruithoek_m"]) if z1 == regels[-1][0] and b == stijlen[-1][0] else [(b, z1)]
                ruiten.append([st.p(s * u, z, glas + 0.001) for u, z in [(a, z0), (b, z0), *hoek, (a, z1)][::s]])
    return st, half, d, ruiten


def _venster_onder(B, st, m, steen, lichten, naad, jamb, la, lv, onder, glas_d):
    """Onder de tussendorpel van een venster: twee rechte ramen, een borstwering met rond rooster en een getrapte dorpel."""
    v, vol = m["venster"], fijn(B)
    d, af, draam = m["vlak_d_m"], m["afschuining_m"], m["raam_d_m"]
    zo, zb = v["onderdorpel_m"], v["borstwering_m"]
    _plat(B, st, STEEN, [(-naad, la), (naad, la), (naad, lv), (-naad, lv)], d)
    for q in lichten:
        w = q.half - af
        a, b = q.u - w, q.u + w
        for s in (-1, 1):
            _dagkant_recht(B, st, m, _lagen(steen, onder, la), q.u + s * q.half, s, draam)
        B.vlak(STEEN, [st.p(a - af, la, draam), st.p(b + af, la, draam), st.p(b + af, la, d), st.p(a - af, la, d)])
        for u0, u1, z0, z1 in ((a, a + 0.04, zo, la), (b - 0.04, b, zo, la), (a + 0.04, b - 0.04, la - 0.04, la), (a + 0.04, b - 0.04, zo, zo + 0.05)):
            _doos(B, st, IJZER, u0, u1, z0, z1, glas_d, draam)
        # borstwering: regelwerk met een paneel en een rond rooster
        _plat(B, st, KOZIJN, [(a, zb), (b, zb), (b, zo), (a, zo)], draam + 0.012)
        _schuin(B, st, KOZIJN, a, b, zo, draam + 0.012, zo, draam)
        if B.detail:
            for u0, u1, z0, z1 in ((a, a + 0.09, zb, zo), (b - 0.09, b, zb, zo), (a + 0.09, b - 0.09, zo - 0.07, zo), (a + 0.09, b - 0.09, zb, zb + 0.05)):
                _doos(B, st, KOZIJN, u0, u1, z0, z1, draam + 0.012, draam + 0.032)
            zr, r = v["rooster_m"]
            n = 20 if vol else 8
            rond = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n)]
            _plat(B, st, "roet", [(q.u + x * r * 0.8, zr + y * r * 0.8) for x, y in rond], draam + 0.016)
            for (x0, y0), (x1, y1) in zip(rond, rond[1:] + rond[:1]):
                for (r0, d0), (r1, d1) in (((r, 0.012), (r, 0.034)), ((r, 0.034), (r * 0.78, 0.034)), ((r * 0.78, 0.034), (r * 0.78, 0.016))):
                    B.vlak(IJZER, [st.p(q.u + x0 * r0, zr + y0 * r0, draam + d0), st.p(q.u + x1 * r0, zr + y1 * r0, draam + d0),
                                   st.p(q.u + x1 * r1, zr + y1 * r1, draam + d1), st.p(q.u + x0 * r1, zr + y0 * r1, draam + d1)])
            for i in range(-3, 4) if vol else ():
                u = i * r * 0.2
                h = math.sqrt((r * 0.79) ** 2 - u * u)
                B.sdoos(st, IJZER, q.u + u - 0.004, q.u + u + 0.004, zr - h, zr + h, draam + 0.016, draam + 0.026)
    # de dorpel in treden, en de blokken ernaast
    p = v["dorpel_m"]
    w = naad + 0.025
    for (z1, d1), (z0, d0) in zip(p, p[1:]):
        _schuin(B, st, STEEN, -w, w, z0, d0, z1, d1)
    breed, zt = v["blok_m"]
    uit = voor(B, 0.03, "blok")
    for s in (-1, 1) if B.detail else ():
        q = [(s * u, z) for u, z in ((w, p[-1][0]), (w + breed, p[-1][0]), (w + breed, zt), (w, zt))][::s]
        B.hex(STEEN, [st.p(*x) for x in q], [st.p(*x, uit) for x in q], rug=False)
        a, b = sorted((s * (w - 0.08), s * w))
        B.sdoos(st, STEEN, a, b, p[-1][0], zt, -0.09, uit)


def _dorpel(B, st, u, half, hp, m, d):
    """Lichte dorpel onder een deur, een paar centimeter boven het perron, van de voorkant van de muur tot onder de deur (F45949, F65728)."""
    z = hp + m["dorpel_m"]
    _plat(B, st, STEEN, [(u - half, hp), (u + half, hp), (u + half, z), (u - half, z)], 0.0)
    _schuin(B, st, STEEN, u - half, u + half, z, 0.0, z + 0.008, d)


# ------------------------------------------------------------ van ver af

def _van_ver(B, st, m, boog, soort, deur):
    """Het laagste detailniveau: een vlakke opening met deur en bovenlicht in de goede maten."""
    d = m["kozijn_d_m"] if soort == "vleugel" else m["raam_d_m"]
    _veeg(B, st, boog, [(0.0, 0.0), (0.0, d)], [(ONDER, boog.geboorte(), MUUR)], [(0.0, MUUR)], 3)
    h = boog.half
    if soort == "vleugel":
        lagen = [(ONDER, m["deur"]["top_m"], DEUR), (m["deur"]["top_m"], m["regels_m"][1][1], KOZIJN), (m["regels_m"][1][1], m["regels_m"][0][0], "glas"),
                 (m["regels_m"][0][0], m["latei_m"][1], KOZIJN)]
    elif deur:
        lagen = [(ONDER, m["latei_m"][0], DEUR), (*m["latei_m"][:2], STEEN), (m["latei_m"][1], m["licht_zij_m"][0], "glas_lood")]
    else:
        v = m["venster"]
        lagen = [(ONDER, v["borstwering_m"], MUUR), (v["borstwering_m"], v["onderdorpel_m"], KOZIJN), (v["onderdorpel_m"], v["tussendorpel_m"][0], "glas"),
                 (*v["tussendorpel_m"], STEEN), (v["tussendorpel_m"][1], m["licht_zij_m"][0], "glas_lood")]
    for z0, z1, mat in lagen:
        _plat(B, st, mat, [(-h, z0), (h, z0), (h, z1), (-h, z1)], d)
    _plat(B, st, MUUR, boog.omtrek(0.0, lagen[-1][1], 6), d)


# ------------------------------------------------------------ alles bij elkaar

def bouw(B, D, xa, xb):
    """De benedenzone van xa tot xb, tot en met het fries. Geeft de hoogte waar de muur erboven begint."""
    p = D["perronzijde"]
    m, f, hp = p["benedenzone"], p["fries"], p["perron_hoogte_m"]
    terug, banden = m["muur_terug_m"], m["speklagen_m"]
    st0 = Stelsel((0, p["y_gevel_m"], 0), ACHTER)                   # voorkant van de lisenen
    st = Stelsel((0, p["y_gevel_m"] - terug, 0), ACHTER)            # de muur
    lisenen, vakken = indeling(m, xa, xb)
    ztop, zfries = f["goot_m"][0], f["voet_m"]
    midden = D["middenbouw"]

    vl, hal = dict(m["vleugel"]), dict(m["hal"])
    vl["aanzet"], vl["plint"], hal["plint"] = vl["aanzet_m"], m["plint_m"][0][0], m["plint_m"][0][0]
    boog_vl = _Boog.om(vl["half_m"], *vl["boog_m"])
    openingen = {}
    for x, soort, wat in vakken:
        openingen[x] = boog_vl if soort == "vleugel" else _Boog.om(wat[0], *hal["boog_m"])

    # vormen die vaker voorkomen: één gaas, veel plaatsen
    deel = B.v
    B.vorm("perrondeur")
    if B.detail:
        _vleugeldeur(B, st, vl, banden, boog_vl)
        B.vorm("perrondeur_open")
        _vleugeldeur(B, st, vl, banden, boog_vl, False)
    else:
        _van_ver(B, st, vl, boog_vl, "vleugel", True)
    if fijn(B):
        for veld in sorted({w for _, s, w in vakken if s == "vleugel"}):
            B.vorm(f"perronveld_{veld}")
            _boogveld(B, st, boog_vl, vl["latei_m"][1], vl["kozijn_d_m"] - 0.005, veld)
    else:
        B.vorm("perronveld")
        if B.detail:
            _boogveld(B, st, boog_vl, vl["latei_m"][1], vl["kozijn_d_m"] - 0.005, None)
    for x, s, wat in vakken:
        if s == "hal" and x >= 0:
            boog = openingen[x]
            B.vorm(f"perronhal_{x:.2f}")
            if B.detail:
                _hal(B, st, {**hal, "aanzet": [boog.half + hal["aanzet_uit_m"], *hal["aanzet_m"]]}, banden, boog, wat[1], not haldeur_stand(hal, x))
            else:
                _van_ver(B, st, hal, boog, "hal", wat[1] > 0)
    B.kies("perronzijde")
    assert B.v is deel

    # Het glas, achter kozijn en deur. Bij een deur van de hal zit het onderste deel in het blad: daar kijk je van twee kanten tegenaan. Het
    # interieur leest hieruit zijn openingen, dus samen beslaan de twee vlakken de hele opening.
    for i, (x, soort, wat) in enumerate(vakken):
        plaats = Matrix.Translation((x, 0, 0))
        if soort == "vleugel":
            stand = next((q[1:] for q in vl["open"] if abs(q[0] - x) < 0.001), (0, 0)) if B.detail else (0, 0)
            zet(B, f"perronzijde.deur_{i + 1:02d}", "perrondeur_open" if any(stand) else "perrondeur", plaats)
            zet(B, f"perronzijde.veld_{i + 1:02d}", f"perronveld_{wat}" if fijn(B) else "perronveld", plaats)
            h, dg = vl["deur"]["half_m"], vl["kozijn_d_m"] - 0.07
            if B.detail:
                _dorpel(B, st, -x, vl["half_m"], hp, m, dg)
            onder = vl["regels_m"][1][0] + 0.02 if any(stand) else hp      # bij een open deur zit het glas van de deur in de bladen
            _plat(B, st, "glas", [(-x - h, onder), (-x + h, onder), (-x + h, vl["latei_m"][0]), (-x - h, vl["latei_m"][0])], dg)
            if any(stand):          # van binnen licht hout, zoals het kozijn: licht op F65728 en F33162, eiken is keuze van de eigenaar
                q = vl["deur"]
                deurbladen(B, Stelsel(st.p(-x, 0), st.n), "perronzijde", f"{i + 1:02d}", "vleugel", q, h, vl["kozijn_d_m"] - 0.025, q["top_m"] - BLAD_SPELING,
                           q["stijlen_m"], stand, binnenverf="eiken_licht")
        else:
            zet(B, f"perronzijde.hal_{i + 1:02d}", f"perronhal_{abs(x):.2f}", plaats)
            b = openingen[x]
            h, dg = b.half - hal["neg_m"], hal["raam_d_m"] - 0.07
            if B.detail and wat[1]:
                _dorpel(B, st, -x, b.half, hp, m, dg)
            ruit = _Boog.licht(h, 5.5, b.z(0, 0.05) - 5.5, -x)
            onder = hal["latei_m"][0] if wat[1] else hal["venster"]["onderdorpel_m"]
            _plat(B, st, "glas" if fijn(B) else "glas_lood", ruit.omtrek(0.0, onder, 8), dg)
            if wat[1]:
                open_ = haldeur_stand(hal, x)
                if open_:       # geen glas in de opening: het interieur krijgt alleen de plek
                    B.v = B.openingen.setdefault("perronzijde", [])
                _plat(B, st, "glas", [(-x - h, hp), (-x + h, hp), (-x + h, onder), (-x - h, onder)], hal["deur"]["d_m"] - DIK / 2)
                B.v = deel
                if open_:
                    q = hal["deur"]
                    deurbladen(B, Stelsel(st.p(-x, 0), st.n), "perronzijde", f"{i + 1:02d}", "hal", q, wat[1], q["d_m"], q["top_m"] - BLAD_SPELING,
                               _halstijlen(q, wat[1]), (open_, open_), (q["hoek_m"], q["ruithoek_m"]))

    # de muur tussen de lisenen; zonder fries iets hoger, zodat hij achter de muur erboven doorloopt
    zmuur = ztop + (0.0 if B.detail else 0.2)
    for (_, a), (b, _) in zip(lisenen, lisenen[1:]):
        x = next((q for q in openingen if a < q < b), None)
        venster = x is not None and any(q[0] == x and q[1] == "hal" and not q[2][1] for q in vakken)
        _vak(B, st, -b, -a, zmuur, banden if B.detail else (), None if x is None else -x, openingen.get(x), m["plint_m"][0][0] if venster else ONDER)
    assert all(any(a < x < b for (_, a), (b, _) in zip(lisenen, lisenen[1:])) for x in openingen), "een opening valt op een liseen"
    for a, b in lisenen if not B.detail else ():       # zonder lisenen loopt de muur door
        _muurvlak(B, st, -b, -a, ONDER, zmuur, ())
    if B.detail:
        for a, b in lisenen:
            # de hoekpenant ligt net vóór de omgezette banden van de eindgevel, die op andere hoogten uitkomen
            eind = a == xa or b == xb
            _liseen(B, st, -b, -a, ONDER, zfries, terug + 0.006 * eind, banden, [k for k, x in ((-1, b), (1, a)) if x not in (xa, xb)])
        _plinten(B, st, m, lisenen, vakken, openingen, terug)
        for x in m["regenpijp_x_m"]:
            _regenpijp(B, st, -x, m["regenpijp"], hp)

    # vloer tussen het perron en de deuren
    for a, b in ((xa, midden["x_links_m"]), (midden["x_links_m"], midden["x_rechts_m"]), (midden["x_rechts_m"], xb)):
        d0 = (hal["raam_d_m"] if a == midden["x_links_m"] else vl["kozijn_d_m"]) - 0.08
        B.vlak("perron", [st.p(-b, hp, terug), st.p(-a, hp, terug), st.p(-a, hp, d0), st.p(-b, hp, d0)])

    i = B.merk()
    fries.goot(B, st0, -xb, -xa, f, friesvakken(lisenen), rug=False, band=True)
    # aan beide einden stopt het fries tegen de doorlopende muur van hoekgebouw en bijgebouw (959-3203): zonder kopvlak, want twee vlakken
    # op dezelfde plek geven een zwarte streep
    B.v[i:] = [(mat, p) for mat, p in B.v[i:] if not any(all(abs(q.x - x) < 1e-4 for q in p) for x in (xa, xb))]
    a = p["sierankers"]
    sierankers.rij(B, st0, [-x for x in a["x_m"]], [a["midden_m"]], "perron")
    return ztop


def _regenpijp(B, st, u, m, z0):
    """Ronde pijp met kragen en een vergaarbak die taps toeloopt (F45949, 959-3206)."""
    r, d, h = m["dik_m"] / 2, m["hart_m"], m["breedte_m"] / 2
    trechter, onder, boven = m["bak_m"]
    x, y, _ = st.p(u, 0, d)
    n = 12 if fijn(B) else 5
    B.paal(IJZER, x, y, z0, trechter, r, n)
    B.paal(IJZER, x, y, boven, m["boven_m"], r, n)
    da, dv = 0.004, d + 0.1
    ring = [(-h, da), (h, da), (h, dv), (-h, dv)]
    klein = [(-r, d - r), (r, d - r), (r, d + r), (-r, d + r)]
    for i in range(4):
        (a0, a1), (b0, b1), (c0, c1), (e0, e1) = ring[i], ring[(i + 1) % 4], klein[i], klein[(i + 1) % 4]
        if i:                       # de achterkant staat tegen de muur
            B.vlak(IJZER, [st.p(u + b0, onder, b1), st.p(u + a0, onder, a1), st.p(u + c0, trechter, c1), st.p(u + e0, trechter, e1)][::-1])
    B.sdoos(st, IJZER, u - h, u + h, onder, boven, da, dv)
    if fijn(B):
        for a, b in ((onder - 0.02, onder + 0.02), (boven - 0.05, boven)):
            B.sdoos(st, IJZER, u - h - 0.015, u + h + 0.015, a, b, da, dv + 0.015)
        for z in m["kragen_m"]:     # kraag met een oor aan weerszijden
            B.paal(IJZER, x, y, z - 0.035, z + 0.035, r + 0.014, n)
            B.schijf(IJZER, x, y, r + 0.014, z + 0.035, n)
            B.sdoos(st, IJZER, u - r - 0.045, u + r + 0.045, z - 0.02, z + 0.02, d - 0.012, d + 0.012)


def _plinten(B, st, m, lisenen, vakken, openingen, terug):
    """De plint om de lisenen en de hoek om in elke deuropening; onder een venster loopt hij door."""
    pad = [(-lisenen[-1][1], terug)]
    deuren = {x for x, s, w in vakken if s == "vleugel" or w[1] > 0}
    soort = {x: s for x, s, _ in vakken}
    paden = []
    for (a0, a1), volgende in zip(lisenen[::-1], [*lisenen[-2::-1], None]):
        if pad[-1][0] != -a1 or len(pad) > 1:
            pad += [(-a1, 0.0), (-a1, terug)]
        pad.append((-a0, terug))
        if volgende is None:
            break
        pad.append((-a0, 0.0))
        x = next((q for q in deuren if volgende[1] < q < a0), None)
        if x is not None:
            h = openingen[x].half
            diep = m["vleugel"]["kozijn_d_m"] - 0.01 if soort[x] == "vleugel" else m["hal"]["vlak_d_m"] - 0.02
            pad += [(-x - h, 0.0), (-x - h, diep)]
            paden.append(pad)
            pad = [(-x + h, diep), (-x + h, 0.0)]
            if soort[x] == "vleugel" and fijn(B):       # getrapte blokken onder aan de plint (F65728, 959-3206)
                e = m["plint_m"][-1][1] + 0.006
                top, trap = m["plint_m"][-1][0], m["plint_m"][0][0] - 0.59
                for s in (-1, 1):
                    for u0, u1, z0, z1 in ((h - e, h + 0.1, ONDER, trap), (h - e, h - e + 0.045, trap, top)):
                        q = sorted((-x + s * u0, -x + s * u1))
                        B.sdoos(st, STEEN, *q, z0, z1, -0.05, e)
    paden.append(pad)
    for q in paden:
        _plint(B, st, q, m["plint_m"])
