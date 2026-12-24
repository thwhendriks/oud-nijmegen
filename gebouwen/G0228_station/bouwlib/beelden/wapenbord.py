"""A6.4 Het gietijzeren wapenbord boven de postingang: "Post- en Telegraafkantoor" met het rijkswapen.

Voorbeeld is het seriebord van gieterij L.I. Enthoven & Co. in Den Haag dat aan het postkantoor van Winkel bewaard is. Vorm, tekst
en kleuren zijn van een foto van dat bord overgetrokken (wapenbord_lijnen.py). Dat dit type ook in Nijmegen hing is waarschijnlijk,
niet bewezen: op F40145, F45951 en GN2935 kloppen de omtrek en de plaats van kroon, leeuwen en schild, maar geen foto is scherp
genoeg om het bord te lezen. De keuze voor dit bord, met tekst en kleuren, is van de eigenaar van het project (23-12-2026).

De grootte komt van F45951, met de speklagen, de deur en de sierankers als maatstok: 0,87 m breed en 1,02 m hoog. B.
De diepte van het reliëf is geschat van de slagschaduwen in Winkel. C.
"""
import functools
import math
import random
import numpy as np
from .klei import Klei, vloeiend
from .wapenbord_lijnen import LINKS, RECHTS, WAPEN

AS, VOET, MAAT = 689, 1578, .00066                     # as en onderste punt op de foto; meter per beeldpunt
DIK = .024                                             # dikte van de plaat
H = DIK
# Halve omtrek vanaf de punt: x vanaf de as, y omlaag. De linker- en rechterhelft van het bord zijn gelijk.
OMTREK = [(0, 1578), (38, 1530), (56, 1470), (100, 1428), (200, 1410), (390, 1402), (490, 1368), (538, 1308), (528, 1262),
          (592, 1235), (632, 1165), (645, 1060), (622, 960), (562, 860), (512, 760), (500, 660), (522, 560), (575, 485),
          (622, 455), (608, 428), (655, 395), (662, 345), (640, 280), (590, 232), (480, 218), (350, 212), (235, 182),
          (165, 150), (160, 105), (122, 55), (62, 31), (0, 25)]
# krullen van de rand: hart, straal en draairichting
KRULLEN = [(600, 408, 26, 1), (598, 466, 22, -1), (530, 1245, 27, 1), (506, 1303, 25, -1), (136, 170, 28, -1), (34, 1486, 20, 1)]
LINT = "JEMAINTIENDRAI"
# Roeststrepen op de plaat, gemeten op de foto (tint ten opzichte van de schone verf): x, bovenkant, lengte, halve breedte, sterkte.
_STREPEN = [(555, 205, 110, 26, 1.0), (813, 210, 110, 24, 1.0), (320, 250, 50, 14, .45), (905, 232, 45, 16, .6), (1050, 243, 45, 18, .4),
            (1240, 240, 60, 34, .5), (320, 392, 150, 18, .6), (395, 385, 60, 14, .4), (1015, 385, 150, 18, .5), (1122, 380, 240, 28, 1.0),
            (1180, 385, 130, 14, .35), (420, 510, 60, 26, .5), (520, 512, 70, 18, .35), (650, 510, 60, 18, .4), (780, 510, 90, 20, .45),
            (905, 512, 100, 18, .45), (975, 505, 120, 26, .65), (150, 955, 290, 28, 1.0), (105, 985, 200, 20, .45), (225, 905, 150, 36, .55),
            (1238, 950, 290, 26, .95), (1285, 985, 210, 26, .5), (1170, 905, 110, 28, .5), (112, 1185, 70, 34, .8), (1270, 1185, 70, 40, .7)]
STREPEN = [((x - AS) * MAAT, (VOET - y) * MAAT, lang * MAAT, half * MAAT, f) for x, y, lang, half, f in _STREPEN]


def _pt(x, y, d):
    return (x - AS) * MAAT, d, (VOET - y) * MAAT


def _spiegel(pts):
    """De omtrek in beeldpunten, uit de rechterhelft."""
    return [(AS + x, y) for x, y in pts] + [(AS - x, y) for x, y in pts[-2:0:-1]]


def _afstand(X, Y, omtrek):
    """Afstand tot de rand van een veelhoek, positief binnen."""
    P = np.asarray(omtrek, float)
    d2, binnen = np.full(X.shape, 1e18), np.zeros(X.shape, bool)
    for (ax, ay), (bx, by) in zip(P, np.roll(P, -1, 0)):
        vx, vy = bx - ax, by - ay
        t = np.clip(((X - ax) * vx + (Y - ay) * vy) / (vx * vx + vy * vy + 1e-12), 0, 1)
        d2 = np.minimum(d2, (X - ax - t * vx) ** 2 + (Y - ay - t * vy) ** 2)
        if ay != by:
            binnen ^= ((ay > Y) != (by > Y)) & (X < vx * (Y - ay) / vy + ax)
    return np.where(binnen, 1, -1) * np.sqrt(d2)


class _Werk:
    """Boetseren in de beeldpunten van de voorbeeldfoto; dieptes in meters."""

    def __init__(self, stap):
        self.k = Klei((-.46, -.004, -.02), (.46, .118, 1.045), stap)

    def lijn(self, pts, dik=None, d=H, k=.003, weg=False, n=4):
        """Streng; pts = (x, y[, dikte]), d = hoogte van het hart: getal, lijst of functie van (x, y)."""
        dik = [p[2] for p in pts] if dik is None else dik if hasattr(dik, "__len__") else [dik] * len(pts)
        hoog = [d(p[0], p[1]) for p in pts] if callable(d) else d if hasattr(d, "__len__") else [d] * len(pts)
        self.k.streng([_pt(p[0], p[1], h) for p, h in zip(pts, hoog)], [q * MAAT for q in dik], k, weg, n)

    def bol(self, x, y, rx, ry, d, diep, k=.003, weg=False):
        self.k.bol(_pt(x, y, d), (rx * MAAT, diep, ry * MAAT), k, weg)

    def gat(self, omtrek, bodem, k=.0015):
        """Snijd alles boven diepte `bodem` binnen de omtrek weg."""
        o = [tuple(p) for p in vloeiend(list(omtrek) + [omtrek[0]], 3)][:-1]
        P = np.array([_pt(x, y, 0) for x, y in o])
        s, x, y, z = self.k._vak((P[:, 0].min(), bodem, P[:, 2].min()), (P[:, 0].max(), .11, P[:, 2].max()), .01)
        X, Y = np.broadcast_arrays(x[:, 0, :] / MAAT + AS, VOET - z[0, :, :] / MAAT)
        self.k._meng(s, np.maximum(-_afstand(X, Y, o)[:, None, :] * MAAT, bodem - y), k, True)

    def kussen(self, omtrek, basis, hoog, r, rand=.006, k=.004, glad=True):
        """Bolle vorm binnen een omtrek: aan de rand `rand` boven de basis, vanaf r punten naar binnen `hoog`.
        Geeft de hoogte van het oppervlak terug als functie van (x, y)."""
        o = [tuple(p) for p in vloeiend(list(omtrek) + [omtrek[0]], 3)][:-1] if glad else list(omtrek)

        def profiel(s):
            t = np.clip(s / r, 0, 1)
            return basis + rand + (hoog - rand) * np.sqrt(1 - (1 - t) ** 2)
        P = np.array([_pt(x, y, 0) for x, y in o])
        s, x, y, z = self.k._vak((P[:, 0].min(), 0, P[:, 2].min()), (P[:, 0].max(), basis + hoog, P[:, 2].max()), .02)
        X, Y = np.broadcast_arrays(x[:, 0, :] / MAAT + AS, VOET - z[0, :, :] / MAAT)
        a = _afstand(X, Y, o)
        d = np.maximum((y - profiel(a)[:, None, :]) * .75, np.maximum(-a[:, None, :] * MAAT, DIK - .006 - y))
        self.k._meng(s, d, k, False)
        return lambda x, y: float(profiel(_afstand(np.array(float(x)), np.array(float(y)), o)))


def plaat(fijn):
    return _blokken([_spiegel(OMTREK) if not fijn else [tuple(p) for p in vloeiend(_spiegel(OMTREK) + [(AS, VOET)], 3)][:-1]], 0, DIK, fijn)


@functools.lru_cache(maxsize=2)
def rand(stap, doel, fijn):
    """De bruine lijst: een dubbel profiel dat bij de hoeken in krullen eindigt, met bladeren en een palmet onderaan."""
    w = _Werk(stap)
    om = [np.array(p[:2]) for p in vloeiend(_spiegel(OMTREK) + [(AS, VOET)], 2)][:-1]

    def binnen(af):
        uit = []
        for a, b, c in zip(om[-1:] + om[:-1], om, om[1:] + om[:1]):
            t = c - a
            uit.append(tuple(b + af * np.array([t[1], -t[0]]) / (np.hypot(*t) + 1e-9)))
        return uit + uit[:1]
    s = 1 if _afstand(*np.array(binnen(8)[10])[:, None], om)[0] > 0 else -1
    w.lijn(binnen(s * 10), 11, H + .003, .002, n=2)
    if fijn:
        w.lijn(binnen(s * 25), 6, H + .002, .001, n=2)
        w.lijn(binnen(s * 17), 3, H + .008, .001, True, n=2)
    for x, y, r, draai in KRULLEN:
        for q in (-1, 1):
            hart = AS + q * x
            if not fijn:
                w.bol(hart, y, r, r, H, .015)
                continue
            w.bol(hart, y, r * .9, r * .9, H, .012, .002)
            sp = [(hart + q * draai * r * (1 - i / 14) * math.cos(i * .62), y + r * (1 - i / 14) * math.sin(i * .62)) for i in range(12)]
            w.lijn(sp, [8 - .3 * i for i in range(12)], [H + .008 + .0008 * i for i in range(12)], .001, n=3)
    if fijn:
        for q in (-1, 1):
            for x, y, l, dx in ((634, 300, 36, -10), (560, 915, 48, -14), (622, 1130, 46, -16)):          # bladeren op de lijst
                for j in range(3):
                    w.lijn([(AS + q * (x + 6 - 14 * j), y - 10 + 6 * j), (AS + q * (x - 10 - 9 * j), y + l * .5), (AS + q * (x + dx + 4 * j), y + l - 9 * j)],
                           [9, 9, 3], H + .009, .0015)
        for j in range(-2, 3):                                                                            # palmet
            w.lijn([(AS + 3 * j, 1492), (AS + 11 * j, 1525), (AS + 17 * j, 1560 - 13 * abs(j))], [7, 10, 5], [H + .008, H + .014, H + .006], .0015)
    return w.k.net(doel)


def _leeuw(w, L, fijn):
    """Eén schildhouder, uit de lijnen van LINKS of RECHTS."""
    w.kussen(L["poot"], H, .024, 30)
    w.lijn(L["staart"], d=H + .008)
    w.kussen(L["wortel"], H, .018, 16)
    pluim = w.kussen(L["pluim"], H, .020, 18)
    romp = w.kussen(L["romp"], H + .002, .034, 42)
    manen = w.kussen(L["manen"], H + .006, .032, 48, .008)
    if fijn:
        for q in L["ribben"]:
            w.lijn(q, [3, 5, 3], lambda x, y: romp(x, y) + .001, .003, True)
        for q in L["spieren"]:
            w.lijn(q, d=[romp(x, y) - r * MAAT * .9 for x, y, r in q], k=.008)
        a, b = sorted((min(L["pluim"]), max(L["pluim"])), key=lambda p: abs(p[0] - AS))                   # van de staart naar buiten
        _vacht(w, L["pluim"], [[a, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - 6), b]], pluim, 20, h=.004)
        ex, ey, _, draai, D = L["gezicht"][0]
        _vacht(w, L["manen"], L["lokken"], manen, 27, lambda x, y: ((x - ex - draai * 30) / (.55 * D)) ** 2 + ((y - ey - 20) / (.70 * D)) ** 2 < 1, .008)
    arm = w.kussen(L["arm"], H + .020, .026, 24)
    klauw = w.kussen(L["klauw"], H + .018, .026, 20)
    if fijn:                                                           # franje van haar onder de voorarm
        o = [np.array(p) for p in vloeiend(L["arm"] + L["arm"][:1], 3)]
        for a, b in zip(o, o[1:]):
            r = (b - a) / (np.hypot(*(b - a)) + 1e-9)
            n = np.array([r[1], -r[0]])
            n = n if _afstand(*(a + 4 * n), L["arm"]) < 0 else -n
            if n[1] > .45:
                w.lijn([tuple(a - 9 * n), tuple(a + 1 * n), tuple(a + 9 * n + 5 * r)], [6, 5, 3], [H + .030, H + .030, H + .022], .001, n=2)
    _gezicht(w, *L["gezicht"][0], manen, fijn)
    if fijn:
        s = 1 if L is LINKS else -1
        for g, (dx, dy, d) in enumerate(((-26, -12, .036), (-32, 0, .038), (-18, -24, .019), (-12, -28, .019))):          # tenen
            for x, y in L["nagels"][3 * g:3 * g + 3]:
                w.lijn([(x + s * dx, y + dy), (x + s * dx * .4, y + dy * .5 - 3), (x, y - 2)], [6, 9.5, 7], H + d, .0012)
        for q in L["plooien"]:                                         # tenen en spieren
            diepst = lambda x, y: max(romp(x, y), arm(x, y) if _in(L["arm"], x, y) else 0, klauw(x, y) if _in(L["klauw"], x, y) else 0)
            w.lijn(q, [3, 5, 4], lambda x, y: diepst(x, y) + .001, .002, True)


def _gezicht(w, ex, ey, helling, draai, D, manen, fijn):
    """Leeuwenkop: (ex, ey) tussen de ogen, helling van de as, draai = hoeveel de snuit opzij staat, D = van voorhoofd tot neus."""
    u = np.array([helling, 1]) / math.hypot(helling, 1)
    p = np.array([u[1], -u[0]])
    top = manen(ex, ey) + .006

    def q(a, b, uit=0.):
        return tuple(np.array([ex, ey]) + D * (a * u + (b * (1 + (.25 * np.sign(b * -draai) if draai else 0)) + draai * uit) * p))

    def bol(a, b, rx, ry, d, diep, k=.004, weg=False, uit=0.):
        w.bol(*q(a, b, uit), rx * D, ry * D, top + d, diep, k, weg)

    def lijn(pts, dik, d, k=.001, weg=False):
        w.lijn([q(*e) for e in pts], dik, top + d, k, weg)
    bol(.28, 0, .66, .74, -.005, .016, .006)
    bol(-.36, 0, .40, .26, -.003, .014, .007)                           # voorhoofd
    for s in (-1, 1):
        bol(.34, s * .50, .24, .30, .000, .013, .006)                  # wang
        bol(-.17, s * .33, .27, .13, .006, .012, .004, uit=.2)         # zware wenkbrauwboog
    for i in range(7):                                                 # brede, platte neusrug
        bol(-.20 + .56 * i / 6, 0, .23, .16, .001 + .010 * i / 6, .011, .005, uit=i / 6)
    for s in (-1, 1):
        bol(.60, s * .24, .30, .20, .010, .015, .003, uit=1)           # snuit
    bol(1.08, 0, .30, .17, .002, .017, .003, uit=.8)                   # onderkaak
    bol(.84, 0, .33, .14, .018, .034, .0012, True, uit=.95)            # open bek
    bol(.40, 0, .22, .11, .020, .010, .001, uit=1)                     # neusspiegel
    bol(.49, 0, .11, .09, .020, .010, .002, uit=1)
    if not fijn:
        return
    for s in (-1, 1):
        lijn([(.06, s * .16, .3), (-.01, s * .32, .2), (-.02, s * .48, .1)], [4, 8, 3], .014, .001, True)                   # oogkas, schuin
        bol(.00, s * .33, .10, .055, .006, .0065, .0005, uit=.2)
        lijn([(-.02, s * .14, .3), (-.10, s * .32, .2), (-.07, s * .50, .1)], [4, 5, 3], .013, .002)                              # bovenlid
        lijn([(.10, s * .20, .3), (.10, s * .34, .2), (.05, s * .46, .1)], [3, 3.5, 3], .008, .002)                              # onderlid
        lijn([(-.24, s * .07), (-.36, s * .09), (-.50, s * .05)], [3, 4, 3], .013, .003, True)                              # frons
        lijn([(.20, s * .30, .6), (.40, s * .50, .9), (.66, s * .58, 1)], [3, 4, 3], .016, .002, True)                      # plooi langs de snuit
        bol(.43, s * .13, .06, .05, .030, .009, .0008, True, uit=1)                                                         # neusgat
        for r in range(3):
            lijn([(.52 + .08 * r, s * .24, 1), (.55 + .10 * r, s * .44, 1)], 3, .0275, .0008, True)                         # snorharen
    lijn([(.52, 0, 1), (.70, 0, 1)], 3, .026, .0008, True)
    bol(.93, 0, .17, .07, -.001, .009, .002, uit=.9)                   # tong


def _vacht(w, omtrek, lokken, hoogte, stap, buiten=lambda x, y: False, h=.0065, lang=3.4):
    """Golvende lokken die als dakpannen over elkaar vallen: elk een bundel van drie strengen die de ingetekende richting volgt en
    in een krul eindigt. Buurlokken golven gelijk op, zoals op het voorbeeld."""
    gok = random.Random(1895)
    lijnen = [np.array(vloeiend(q, 4), float) for q in lokken]
    hart = np.concatenate([(a[1:] + a[:-1]) / 2 for a in lijnen])
    richt = np.concatenate([(a[1:] - a[:-1]) / (np.hypot(*(a[1:] - a[:-1]).T)[:, None] + 1e-9) for a in lijnen])
    P = np.array(omtrek, float)

    def stroom(p):
        g = np.exp(-((hart - p) ** 2).sum(1) / (2 * (stap * 1.1) ** 2)) + 1e-12
        d = (richt * g[:, None]).sum(0)
        return d / (np.hypot(*d) + 1e-9)
    plekken = []
    for r, y in enumerate(np.arange(P[:, 1].min() + .35 * stap, P[:, 1].max(), stap * .95)):
        for x in np.arange(P[:, 0].min() + (r % 2) * stap / 2, P[:, 0].max(), stap):
            p = np.array([x + gok.uniform(-.2, .2) * stap, y + gok.uniform(-.2, .2) * stap])
            if _afstand(p[0], p[1], omtrek) > .25 * stap and not buiten(*p):
                plekken.append(p)
    for p in reversed(plekken):                                        # van onder naar boven: de bovenste valt eroverheen
        L, z, fase, pad, n = stap * lang * gok.uniform(.8, 1.15), gok.choice((-1, 1)), gok.uniform(-.5, .5), [p], 9
        for i in range(n):
            d = stroom(pad[-1])
            basis = .75 * math.sin(fase + i * L / n / stap * 2.6) + (z * .55 * (i - n + 4) if i > n - 4 else 0)
            for af in (0, .4, -.4, .8, -.8, 1.2, -1.2, 1.6, -1.6):     # bij de rand buigt de lok mee naar binnen
                c, s = math.cos(basis + af), math.sin(basis + af)
                e = pad[-1] + L / n * np.array([d[0] * c - d[1] * s, d[0] * s + d[1] * c])
                if _afstand(e[0], e[1], omtrek) > 0 and not buiten(*e):
                    break
            else:
                break
            pad.append(e)
        if len(pad) < 4:
            continue
        m = len(pad) - 1
        for af in (-1, 0, 1):
            q, dik, hoog = [], [], []
            for i, e in enumerate(pad):
                r = pad[min(i + 1, m)] - pad[max(i - 1, 0)]
                u, breed = i / m, math.sin(math.pi * min(1, .18 + .82 * i / m)) ** .6 if i < m else .1
                f = e + np.array([-r[1], r[0]]) / (np.hypot(*r) + 1e-9) * af * stap * .27 * breed
                q.append(tuple(f))
                dik.append(max(3.1, stap * .17 * (.6 + .4 * breed)))
                hoog.append(hoogte(*f) + h * (-.1 + min(1, 2.2 * u) - (.45 * (u - .7) / .3 if u > .7 else 0)) + (.0012 if af == 0 else 0))
            w.lijn(q, dik, hoog, .0004, n=2)


def _in(omtrek, x, y):
    return _afstand(np.array(float(x)), np.array(float(y)), omtrek) > -4


@functools.lru_cache(maxsize=2)
def leeuwen(stap, doel, fijn):
    w = _Werk(stap)
    _leeuw(w, LINKS, fijn)
    _leeuw(w, RECHTS, fijn)
    return w.k.net(doel)


# Lint: de middenbaan en per kant de baan naar buiten, de vouw en de slip (x vanaf de as, y omlaag).
LINT_MIDDEN = [(-246, 1205), (-165, 1203), (-85, 1189), (0, 1183), (85, 1187), (170, 1200), (260, 1207), (262, 1255), (244, 1291),
               (165, 1290), (80, 1272), (0, 1264), (-85, 1274), (-170, 1296), (-238, 1284)]
LINT_BUITEN = [(246, 1200), (300, 1192), (350, 1222), (405, 1252), (478, 1254), (476, 1318), (440, 1332), (375, 1318), (310, 1275), (258, 1250)]
LINT_VOUW = [(150, 1204), (168, 1184), (215, 1180), (275, 1190), (268, 1212), (215, 1214)]
LINT_SLIP = [(300, 1275), (352, 1292), (300, 1338), (215, 1360), (160, 1352), (198, 1326), (182, 1294), (250, 1296)]


@functools.lru_cache(maxsize=2)
def blauw(stap, doel):
    """Het veld van het wapen en het lint."""
    w = _Werk(stap)
    w.kussen(WAPEN["schild"], H, .012, 8, .008, glad=False)
    for q in (-1, 1):
        w.kussen([(AS + q * x, y) for x, y in LINT_SLIP], H, .007, 10, .004)
        w.kussen([(AS + q * x, y) for x, y in LINT_BUITEN], H, .015, 26, .008)
        w.kussen([(AS + q * x, y) for x, y in LINT_VOUW], H, .012, 8, .006)
    w.kussen([(AS + x, y) for x, y in LINT_MIDDEN], H + .004, .017, 30, .012, k=.002)
    return w.k.net(doel)


@functools.lru_cache(maxsize=2)
def goud(stap, doel, fijn):
    """Kroon, blokjes, de klimmende leeuw met zwaard en pijlen, en de kroontjes van de schildhouders."""
    w = _Werk(stap)
    v = H + .012
    kroon = w.kussen(WAPEN["kroon"], H, .046, 90, .008)
    for g in WAPEN["gaten"]:                                                                              # openingen tussen de beugels
        w.gat(_ruimer(g, 1.12), H + .010)
    for q in WAPEN["beugels"]:
        w.lijn(q, [p[2] * .75 for p in q], lambda x, y: kroon(x, y) - .001, .001)
    if fijn:                                                                                              # bladeren boven de band
        for x, s in ((553, -1), (617, -1), (655, 1), (691, 1), (728, -1), (767, 1), (833, 1)):
            for j in (-1, 0, 1):
                w.lijn([(x, 700), (x + 9 * j, 684), (x + 17 * j, 672 + 7 * abs(j))], [5, 7, 3], lambda x, y: kroon(x, y) + .002, .001)
    for q in WAPEN["banden"]:
        w.lijn(q, [p[2] * .5 for p in q], lambda x, y: kroon(x, y) + .003, .001)
        if fijn:
            for dy in (-9, 9):
                w.lijn([(x, y + dy, 2.5) for x, y, _ in q], d=lambda x, y: kroon(x, y) + .002, k=.0008, weg=True)
    w.lijn([(692, 575), (692, 552)], [19, 21], H + .024)
    w.lijn([(692, 540), (692, 528)], [19, 15], H + .024, .001)
    for x, y in WAPEN["blokjes"] if fijn else ():                                                         # te klein voor het web
        w.kussen([(x - 12, y - 18), (x + 12, y - 18), (x + 12, y + 18), (x - 12, y + 18)], v - .002, .007, 2, .006, .001, False)
    # de klimmende leeuw
    w.kussen(WAPEN["poot"], v - .002, .018, 14)
    w.lijn(WAPEN["staart"], d=v + .004)
    w.kussen(WAPEN["romp"], v - .002, .022, 18)
    kop = w.kussen(WAPEN["kop"], v - .002, .028, 24)
    w.kussen(WAPEN["kroontje"], v - .002, .015, 12)
    for x0, y0, x1, y1 in ((736, 812, 728, 796), (752, 806, 752, 789), (768, 812, 776, 795), (782, 824, 791, 812)):
        w.lijn([(x0, y0), (x1, y1)], [7, 4], v + .012, .001)
    w.lijn([(663, 920), (640, 901), (618, 875)], [16, 14, 13], [v + .016, v + .016, v + .012])            # arm met zwaard
    w.lijn([(610, 885), (621, 873), (634, 858)], [13, 15, 9], v + .012)
    w.lijn([(636, 862), (678, 826), (720, 792)], [8, 8, 4], v + .013, .001)
    w.lijn([(668, 960), (621, 955), (584, 950)], [17, 15, 15], [v + .016, v + .014, v + .012])            # arm met de pijlenbundel
    w.kussen([(566, 898), (614, 900), (602, 935), (605, 965), (617, 1010), (568, 1010), (580, 965), (578, 935)], v - .002, .014, 10, .006, .002, False)
    if fijn:
        _vacht(w, WAPEN["kop"], WAPEN["lokken"], kop, 23, lambda x, y: x < 712 and y < 885, .006, 2.6)
        w.bol(690, 838, 5, 3.5, v + .027, .004, .001, True)
        w.lijn([(672, 868), (690, 873), (704, 866)], [3, 5, 2], v + .024, .001, True)
        for j in (-1.5, -.5, .5, 1.5):                                                                    # pijlen
            w.lijn([(592 + 7 * j, 972), (592 + 13 * j, 1008)], 3, v + .0132, .0008, True)
            w.lijn([(590 + 8 * j, 928), (590 + 12 * j, 899)], 3, v + .0132, .0008, True)
        for x, y in ((630, 1098), (642, 1100), (772, 1112), (785, 1116)):                                 # tenen
            w.lijn([(x, y - 9), (x - 3, y + 7)], [2, 2.5], v + .015, .001, True)
        for x0, x1, y in ((570, 600, 938), (568, 600, 950), (570, 600, 962), (603, 622, 868), (606, 626, 880)):
            w.lijn([(x0, y), (x1, y)], 1.8, v + .022, .001, True)
    for L in (LINKS, RECHTS):                                                                             # kroontjes
        w.kussen(L["kroon"], H + .020, .026, 22)
        for q in L["beugels"] if fijn else ():
            w.lijn([(x, y, r * 1.3) for x, y, r in q], d=H + .045, k=.0008)
    return w.k.net(doel)


def _ruimer(g, f):
    m = np.mean(g, 0)
    return [tuple(m + (np.array(p) - m) * f) for p in g]


def _hoogte_kroon():
    w = _Werk(.05)
    return w.kussen(WAPEN["kroon"], H, .046, 90, .008)


@functools.lru_cache(maxsize=1)
def rood(stap, doel):
    """Voering en stenen van de kroon, het lint om de pijlen."""
    w, kroon = _Werk(stap), _hoogte_kroon()
    for g in WAPEN["gaten"]:
        w.kussen(_ruimer(g, 1.2), H, .012, 10, .010, .001)
    w.bol(692, 556, 20, 13, H + .026, .019, .001)
    for x, y, rx, ry in WAPEN["stenen"]:
        w.bol(x, y, rx, ry, kroon(x, y) + .001, .006, .001)
    for L in (LINKS, RECHTS):                                          # muts van de kroontjes
        x, y = np.mean(L["kroon"], 0)
        w.bol(x, y, 27, 14, H + .036, .013, .002)
    w.lijn([(684, 872), (672, 871), (665, 864)], [4, 4, 2], H + .032, .001)                                # tong
    for a, b, c, d in ((566, 940, 554, 960), (560, 962, 556, 984), (612, 978, 626, 982)):
        w.lijn([(a, b), (c, d)], [6, 4], H + .018, .002)
    return w.k.net(doel)


def _bollen(lijst, n=7, m=4):
    """Losse bolletjes (x, y, rx, ry, diepte van het hart, halve diepte) als net."""
    v, f = [], []
    for x, y, rx, ry, d, dd in lijst:
        i = len(v)
        for a in range(m):
            t = math.pi / 2 * (1 - a / (m - 1)) * 1.25 - .39
            for b in range(n):
                v.append(_pt(x + rx * math.cos(t) * math.cos(math.tau * b / n), y + ry * math.cos(t) * math.sin(math.tau * b / n), d + dd * math.sin(t)))
        f += [(i + a * n + b, i + a * n + (b + 1) % n, i + (a + 1) * n + (b + 1) % n, i + (a + 1) * n + b) for a in range(m - 1) for b in range(n)]
    return v, f


@functools.lru_cache(maxsize=1)
def wit():
    """Parels van de kroon en de nagels en tanden van de leeuwen."""
    kroon, uit = _hoogte_kroon(), []
    uit += [(x, y, r * 1.12, r * 1.12, kroon(x, y) + .0045, r * MAAT) for x, y, r in WAPEN["parels"]]
    for L in (LINKS, RECHTS):
        uit += [(x, y, 4.5, 6, H + (.037 if i < 6 else .017), .007) for i, (x, y) in enumerate(L["nagels"])]
        ex, ey, helling, draai, D = L["gezicht"][0]                    # hoektanden
        for s in (-1, 1):
            uit.append((ex + D * (helling * .78 + .95 * draai + s * .17), ey + D * (.78 - helling * s * .17), 4, 7, H + .048, .004))
        for q in L["beugels"]:                                         # parels op de kroontjes
            uit += [(*p[:2], 3.2, 3.2, H + .049, .0025) for p in vloeiend(q, 3)[::2]]
    return _bollen(uit)


@functools.lru_cache(maxsize=1)
def arcering():
    """De waterpasse ribbels van het blauwe veld (in de wapenkunde het teken voor blauw)."""
    v, f, o = [], [], WAPEN["schild"]
    for r in range(64):
        y = 776 + 6.4 * r
        xs = [x for x in range(515, 870, 3) if _afstand(np.array(float(x)), np.array(y), o) > 9]
        if xs:
            i = len(v)
            v += [_pt(x, y + dy, H + .012 + d) for dy, d in ((-2.4, -.0004), (0, .0016), (2.4, -.0004)) for x in (xs[0], xs[-1])]
            f += [(i, i + 1, i + 3, i + 2), (i + 2, i + 3, i + 5, i + 4)]
    return v, f


# ---- letters: een zware romein met blokschreven, uit rechte stukken en delen van ringen

def _ring(cx, cy, rx, ry, dx, dy, a0, a1, n):
    p = [math.radians(a0 + (a1 - a0) * i / n) for i in range(n + 1)]
    uit = [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in p]
    inn = [(cx + (rx - dx) * math.cos(a), cy + (ry - dy) * math.sin(a)) for a in p]
    return [[uit[i], uit[i + 1], inn[i + 1], inn[i]] for i in range(n)]


def _letter(ch, w, h, st, t, n):
    """Veelhoeken van een letter in een vak van w bij h (y omhoog); st = dikke, t = dunne streep."""
    ch, st = ch.upper(), min(st, .34 * w)
    R = lambda a, b, c, d: [(a, b), (c, b), (c, d), (a, d)]
    x0 = .1 * w
    x1 = x0 + st
    stam = [R(x0, t, x1, h - t)]
    voet, kop = R(0, 0, x1 + .1 * w, t), R(0, h - t, x1 + .1 * w, h)
    if ch in "EFL":
        uit = stam + [R(0, 0, w, t), R(w - t, t, w, .32 * h)] if ch != "F" else stam + [voet]
        uit += [kop] if ch == "L" else [R(0, h - t, w, h), R(w - t, .70 * h, w, h - t), R(x1, .47 * h, .7 * w, .47 * h + t), R(.7 * w, .36 * h, .7 * w + t * .8, .68 * h)]
        return uit
    if ch == "T":
        m = w / 2
        return [R(m - st / 2, t, m + st / 2, h - t), R(0, h - t, w, h), R(0, .70 * h, t, h - t), R(w - t, .70 * h, w, h - t), R(m - st, 0, m + st, t)]
    if ch == "I":
        m = w / 2
        return [R(m - st / 2, t, m + st / 2, h - t), R(0, 0, w, t), R(0, h - t, w, h)]
    if ch == "J":
        return [R(w - st - .15 * w, .22 * h, w - .15 * w, h - t), R(.25 * w, h - t, w, h)] + _ring(.45 * w, .22 * h, .4 * w, .22 * h, st * .8, t, 180, 360, n)
    if ch in "PRD":
        y = 0 if ch == "D" else .44 * h
        uit = stam + [voet, kop, R(x1, h - t, .5 * w, h), R(x1, y, .5 * w, y + t)]
        uit += _ring(.5 * w, (h + y) / 2, .5 * w - (.06 * w if ch == "R" else 0), (h - y) / 2, st * .95, t, -90, 90, n)
        return uit + ([[(.48 * w, .46 * h), (.48 * w + st, .46 * h), (.92 * w, .06 * h), (.92 * w - st, 0)], R(.92 * w - st, 0, w, t)] if ch == "R" else [])
    if ch == "O":
        return _ring(w / 2, h / 2, w / 2, h / 2, st, t, 0, 360, 2 * n)
    if ch == "G":
        return _ring(.47 * w, h / 2, .47 * w, h / 2, st, t, 42, 318, 2 * n) + [R(.80 * w - st / 2, .05 * h, .80 * w + st / 2, .40 * h), R(.52 * w, .40 * h, w, .40 * h + t),
                                                                              R(.80 * w, .66 * h, .80 * w + t, .97 * h)]
    if ch == "S":
        lijn = [(.88, .76, .05), (.72, .92, .05), (.48, .95, .05), (.22, .83, .10), (.30, .64, .12), (.55, .50, .13), (.76, .34, .12), (.76, .17, .10), (.50, .05, .05),
                (.26, .08, .05), (.10, .26, .05)]
        q = [np.array(p) for p in vloeiend(lijn, max(1, n // 3))]
        P = [np.array([p[0] * w, p[1] * h]) for p in q]
        L, M = [], []
        for i, p in enumerate(P):
            r = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]
            r = np.array([-r[1], r[0]]) / np.hypot(*r) * q[i][2] * h
            L.append(tuple(p + r))
            M.append(tuple(p - r))
        return [[L[i], L[i + 1], M[i + 1], M[i]] for i in range(len(P) - 1)] + [R(.84 * w, .64 * h, .95 * w, .98 * h), R(.04 * w, .02 * h, .15 * w, .36 * h)]
    if ch == "A":
        a, b = .5 * w - st * .35, .5 * w + st * .45
        return [[(.10 * w, t), (.10 * w + t, t), (b - st * .3, h), (a, h)], [(.88 * w - st, t), (.88 * w, t), (b, h), (a, h)], R(.24 * w, .30 * h, .70 * w, .30 * h + t),
                R(0, 0, .30 * w, t), R(.90 * w - st * 1.25, 0, w, t)]
    if ch == "N":
        return [R(.12 * w, t, .12 * w + t, h - t), R(.88 * w - t, 0, .88 * w, h - t), [(.88 * w - st, 0), (.88 * w, 0), (.10 * w + st, h), (.10 * w, h)], R(0, 0, .30 * w, t),
                R(0, h - t, .10 * w + st, h), R(.68 * w, h - t, w, h)]
    if ch == "M":
        return [R(.10 * w, t, .10 * w + t, h - t), R(.88 * w - st, t, .88 * w, h - t), [(.5 * w - t, 0), (.5 * w + t, 0), (.10 * w + st, h), (.10 * w, h)],
                [(.5 * w - t * .5, 0), (.5 * w + t * .5, 0), (.88 * w, h), (.88 * w - t, h)], R(0, 0, .26 * w, t), R(.72 * w, 0, w, t)]
    if ch == "K":
        return stam + [voet, kop, [(x1, .36 * h), (.80 * w, h - t), (.80 * w - 1.6 * t, h - t), (x1, .36 * h + 1.5 * t)], R(.60 * w, h - t, w, h),
                       [(.42 * w, .52 * h), (.42 * w + st * .8, .64 * h), (.95 * w, t), (.95 * w - st * 1.1, t)], R(.95 * w - st * 1.35, 0, w, t)]
    if ch == "-":
        return [R(0, .42 * h, w, .60 * h)]
    return [[(w / 2 * (1 + math.cos(a)), w / 2 * (1 + math.sin(a))) for a in (math.tau * i / 10 for i in range(10))]]


def _blokken(vlakken, d0, d1, zij):
    """Veelhoeken (in beeldpunten van het bord) als plaatjes van diepte d0 tot d1; zonder zijkanten voor het web."""
    v, f, nr, vorig = [], [], 0, None
    for q in vlakken:
        if not (vorig and len(q) == 4 and vorig[1] == q[0]):                                              # een ring blijft op één hoogte
            nr += 1
        vorig = q
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(q, q[1:] + q[:1])) < 0:                          # y loopt omlaag
            q = q[::-1]
        i, n = len(v), len(q)
        v += [_pt(x, y, d1 + nr % 11 * .00012) for x, y in q]                                               # overlappende stukken elk iets hoger
        f.append(tuple(range(i, i + n)))
        if zij:
            v += [_pt(x, y, d0) for x, y in q]
            f += [((j + 1) % n + i, j + i, j + i + n, (j + 1) % n + i + n) for j in range(n)]
    return v, f


@functools.lru_cache(maxsize=2)
def tekst(fijn):
    uit = []
    for ch, a, b, onder, boven in WAPEN["tekst"]:
        h = onder - boven
        uit += [[(a + 3 + x, onder - y) for x, y in q] for q in _letter(ch, b - a - 6, h, .235 * h, .095 * h, 7 if fijn else 3)]
    return _blokken(uit, H - .002, H + .006, fijn)


@functools.lru_cache(maxsize=1)
def spreuk():
    """JE MAINTIENDRAI op het lint; de regel volgt de boog."""
    uit, breed = [], {"I": 14, "M": 42, "J": 22, "N": 34, "D": 34, "A": 34}
    letters = [(ch, breed.get(ch, 28)) for ch in LINT]
    totaal = sum(b for _, b in letters) + 6 * len(letters) + 12
    x = -totaal / 2 + 6
    for i, (ch, b) in enumerate(letters):
        m = x + b / 2
        y, helling = 1229 + 27 * (m / 235) ** 2, 2 * 27 * m / 235 ** 2
        for q in _letter(ch, b, 44, 8, 3.6, 6):
            uit.append([(AS + 15 + m + (px - b / 2) + helling * (py - 22), y - (py - 22) + helling * (px - b / 2)) for px, py in q])
        x += b + 6 + (12 if i == 1 else 0)
    return _blokken(uit, H + .012, H + .0235, True)


def wapenbord(fijn):
    """De delen van het bord, elk (net, naam van het materiaal). Het web krijgt een grovere versie zonder het kleinste werk."""
    s = .0024 if fijn else .007
    delen = [(plaat(fijn), "wapen_grond"), (rand(s, 9000 if fijn else 420, fijn), "wapen_rand"),
             (blauw(s, 3000 if fijn else 150), "wapen_blauw"), (leeuwen(.0015 if fijn else s, 60000 if fijn else 620, fijn), "wapen_leeuw"),
             (goud(.0018 if fijn else s, 28000 if fijn else 380, fijn), "wapen_goud"), (tekst(fijn), "wapen_letter")]
    if fijn:
        delen += [(rood(s, 1600), "wapen_rood"), (wit(), "wapen_wit"), (arcering(), "wapen_blauw"), (spreuk(), "wapen_goud")]
    return delen
