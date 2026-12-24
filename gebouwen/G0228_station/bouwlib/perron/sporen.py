"""Sporen, wissels, ballast, overpaden en waterkranen (C3).

Elk spoor is een baan: een rechte of een boog, van zuid naar noord. De wissels staan niet als losse vormen in de code. Ze
volgen uit de banen: waar een spoorstaaf in de groef van een andere baan komt, wordt hij afgesneden (puntstuk) of loopt hij
dun uit (tong). De maten staan in [bouwdeel.sporen] in gebouw.toml: x langs het perron, y dwars, hoogten boven peil
(0 = bovenkant spoorstaaf). Zie boom/C_perron/C3_sporen/README.md.
"""
import math
import random

import numpy as np
from mathutils import Matrix

from ..materialen import biels, effen, grind, verf
from .ligging import Ligging
from .staal import zet

NAAM = "perronzijde.sporen"
SCHUIN = 0.05              # onder deze hoek (rad) raken twee banen elkaar, erboven kruisen ze


def bouw(B, D):
    S = Sporen(B, D)
    if not S.web:
        _materialen(S.d)
        _vak(S)
    B.vorm("sporen")
    S.staven()
    S.liggers()
    S.ballast()
    for w in S.d["overpad"]:
        S.overpad(w)
    for w in S.d["waterkraan"]:
        _voet(S, w)
    zet(B, NAAM, "sporen")
    _waterkraan(S)
    for i, w in enumerate(S.d["waterkraan"], 1):
        zet(B, f"perronzijde.waterkraan_{i}", "waterkraan", Matrix.Translation((*w["plaats_m"], S.z(0))))
    _wissellantaarn(S)
    for i, (x, y) in enumerate(S.d["lantaarn"]["plaats_m"], 1):
        zet(B, f"perronzijde.wissellantaarn_{i:02d}", "wissellantaarn", Matrix.Translation((x, y, S.z(0))))
    for baan, i in S.vakken:
        zet(B, f"perronzijde.spoorvak_{baan.naam}_{i:02d}", "spoorvak", Matrix.Translation((S.x0 + i * S.vak, baan.y0, S.z(0))))
    B.kies("perronzijde")


def _materialen(d):
    k = d["kleur"]
    effen("rail_roest", (*k["rail"], 1), ruw=0.75, vuil=0.3)
    biels("dwarsligger", k["dwarsligger"], k["dwarsligger_licht"])
    biels("overpad", k["overpad"], k["overpad_licht"], langs_x=True)
    grind("ballast", k["ballast"], k["ballast_donker"], d["ballast"]["steen_m"])
    grind("ballast_spoor", k["bed"], k["bed_donker"], d["ballast"]["steen_m"])
    verf("waterkraan", (*k["waterkraan"], 1), ondergrond=(0.05, 0.04, 0.035, 1), slijtage=0.25, ruw=0.5, roest=0.4)


# --- banen --------------------------------------------------------------------------------------------------------------

class Lijn:
    """Rechte baan. s = afstand vanaf het begin, d = afstand links van de as (naar het noordoosten)."""

    def __init__(self, naam, p, q, hoofd):
        self.naam, self.hoofd = naam, hoofd
        self.x0, self.y0 = p
        self.h = math.atan2(q[1] - p[1], q[0] - p[0])
        self.L = math.hypot(q[0] - p[0], q[1] - p[1])

    def hoek(self, s):
        return self.h + 0 * s

    def p(self, s, d=0.0):
        c, w = math.cos(self.h), math.sin(self.h)
        return self.x0 + s * c - d * w, self.y0 + s * w + d * c

    def q(self, x, y):
        c, w = math.cos(self.h), math.sin(self.h)
        return (x - self.x0) * c + (y - self.y0) * w, (y - self.y0) * c - (x - self.x0) * w

    def kort_in(self, begin, eind):
        x, y = self.p(begin)
        self.L -= begin + eind
        self.x0, self.y0 = x, y


class Boog:
    """Cirkelboog; r is positief als hij naar links draait."""
    hoofd = False

    def __init__(self, naam, p, h, r, L):
        self.naam, self.h, self.r, self.L = naam, h, r, L
        self.mx, self.my = p[0] - r * math.sin(h), p[1] + r * math.cos(h)

    def hoek(self, s):
        return self.h + s / self.r

    def p(self, s, d=0.0):
        h = self.h + s / self.r
        return self.mx + (self.r - d) * np.sin(h), self.my - (self.r - d) * np.cos(h)

    def q(self, x, y):
        k = 1 if self.r > 0 else -1
        vx, vy = (x - self.mx) * k, (y - self.my) * k
        h = np.arctan2(vx, -vy) - self.h
        return (np.arctan2(np.sin(h), np.cos(h))) * self.r, self.r - k * np.hypot(vx, vy)


def op_x(baan, x):
    """Plaats en y van de baan bij een x, of None buiten de baan."""
    s = (x - baan.p(0.0)[0]) / math.cos(baan.hoek(0.0))
    for _ in range(4):
        s += (x - baan.p(s)[0]) / math.cos(baan.hoek(s))
    return (s, float(baan.p(s)[1])) if -1e-6 <= s <= baan.L + 1e-6 and abs(baan.p(s)[0] - x) < 0.01 else None


class Sporen:
    def __init__(self, B, D):
        self.B, self.lig = B, Ligging(D)
        self.d = d = self.lig.p["sporen"]
        self.web = getattr(B, "web", False)
        self.z = self.lig.z
        self.x0, self.x1 = d["x_m"]
        r, w = d["rail"], d["dwarsligger"]
        self.half = r["kop_m"] / 2
        self.hart = d["spoor_m"] / 2 + self.half           # hart van de spoorstaaf uit de as
        self.steek, self.vak = w["steek_m"], w["steek_m"] * w["per_vak"]
        kop, voet, lijf, h = r["kop_m"] / 2, r["voet_m"] / 2, r["lijf_m"] / 2, r["hoog_m"]
        rechts = [(kop - 0.006, 0), (kop, -0.007), (kop, -r["kop_hoog_m"]), (lijf, -r["kop_hoog_m"] - 0.012),
                  (lijf, -h + 0.022), (voet, -h + 0.003)]
        if self.web:
            rechts = [(kop, 0), (kop, -h)]
        self.profiel = [(-u, v) for u, v in rechts[::-1]] + rechts       # van links onder via de kop naar rechts onder
        self.banen = self._banen()
        self.vakken = [] if self.web else self._vakken()
        self.stukken = []                                   # (baan, kant, s begin, s eind): voor de platen op de liggers
        self.tongen = []
        self.naast = []                                     # punten van vleugelstaven, en strijkregels die nog moeten
        self.strijk = []

    def _banen(self):
        d = self.d
        lijnen = {q["naam"]: Lijn(q["naam"], *q["punten_m"], q.get("hoofd", False)) for q in d["lijn"]}
        bogen, kort = [], {n: [0.0, 0.0] for n in lijnen}
        for b in d["boog"]:
            m, n = (lijnen[q] for q in b["lijnen"])        # van lijn m (zuidkant) naar lijn n (noordkant)
            t = math.tan(n.h) - math.tan(m.h)
            x = (m.y0 - m.x0 * math.tan(m.h) - n.y0 + n.x0 * math.tan(n.h)) / t
            y = m.y0 + (x - m.x0) * math.tan(m.h)
            draai = n.h - m.h
            T = b.get("raak_m", d["raak_m"])
            R = math.copysign(T / math.tan(abs(draai) / 2), draai)
            for lijn, kant in ((m, 1), (n, 0)):            # een lijn die in de wissel eindigt, begint pas na de boog
                s = lijn.q(x, y)[0]
                if abs(s - (lijn.L if kant else 0)) < 0.02:
                    kort[lijn.naam][kant] = T
            s = m.q(x, y)[0] - T
            bogen.append(Boog("boog " + "-".join(b["lijnen"]), m.p(s), m.h, R, R * draai))
        for n, (a, b) in kort.items():
            lijnen[n].kort_in(a, b)
        return list(lijnen.values()) + bogen

    def _vakken(self):
        """Vakken van een spoorstaaflengte waar geen wissel ligt: die komen als instantie."""
        uit = []
        for b in self.banen:
            if not b.hoofd:
                continue
            for i in range(int((self.x1 - self.x0) / self.vak + 1e-6)):
                a, e = self.x0 + i * self.vak, self.x0 + (i + 1) * self.vak
                if a < b.x0 - 1e-6 or e > b.x0 + b.L + 1e-6:
                    continue
                vrij = all(q is None or abs(q[1] - b.y0) > self.d["wissel_vrij_m"]
                           for c in self.banen if c is not b and not c.hoofd
                           for q in (op_x(c, a + (e - a) * k / 8) for k in range(9)))
                if vrij:
                    uit.append((b, i))
        return uit

    # --- spoorstaven ----------------------------------------------------------------------------------------------------

    def _conflicten(self, e, kant):
        """Stukken van een spoorstaaf die in de groef van een andere baan liggen: (soort, baan, s's, diepte)."""
        g = self.d["groef_m"]
        diep = 2 * self.half + g
        s = np.arange(0.0, e.L + 0.02, 0.05)
        x, y = e.p(s, kant * self.hart)
        for f in self.banen:
            if f is e:
                continue
            sf, df = f.q(x, y)
            in_ = self.hart - np.abs(df)
            goed = (sf >= 0) & (sf <= f.L) & (in_ > 1e-4) & (in_ < diep)
            rand = np.flatnonzero(np.diff(np.concatenate(([0], goed.astype(int), [0]))))
            for a, b in zip(rand[::2], rand[1::2]):
                m = (a + b - 1) // 2
                draai = float(e.hoek(s[m]) - (f.hoek(sf[m])))
                yield ("tong" if abs(draai) < SCHUIN else "kruis"), f, s[a:b], in_[a:b], df[a:b], draai

    def staven(self):
        for rang, e in enumerate(self.banen):
            z = 0.0 if e.hoofd else -0.0003 * rang         # banen die samenvallen, liggen 0,3 mm uit elkaar
            for kant in (1, -1):
                self._staaf(e, kant, z)
        for f, d, midden in self.strijk:
            self._strijkregel(f, d, midden)

    def _staaf(self, e, kant, z):
        w = self.d["wissel"]
        weg = []                                            # (begin(u), eind(u)): hier ligt geen gewone staaf
        for soort, f, s, in_, df, draai in self._conflicten(e, kant):
            if soort == "tong":
                punt = 0 if in_[0] < in_[-1] else -1       # de tong begint waar de staven samenvallen
                heel = s[-1] if punt == 0 else s[0]
                k = int(np.argmax(in_ > w["tong_punt_m"])) if punt == 0 else len(s) - 1 - int(np.argmax(in_[::-1] > w["tong_punt_m"]))
                tip = s[k]
                if e.hoofd or isinstance(e, Lijn):
                    a, b = sorted((tip, heel))
                else:                                       # de boog zelf begint pas bij de punt van zijn tong
                    a, b = (-1.0, heel) if punt == 0 else (heel, e.L + 1.0)
                weg.append((lambda u, a=a: a, lambda u, b=b: b))
                if all(self.x0 < e.p(q)[0] < self.x1 for q in (tip, heel)):
                    self.tongen.append((e, kant, f, tip, heel, not isinstance(e, Lijn)))
            else:
                m = len(s) // 2
                t = math.copysign(1.0, df[m])
                k, c = math.sin(draai), math.cos(draai)
                grens = sorted((self.hart - self.half - self.d["groef_m"], self.hart - self.half), reverse=(k * t < 0))
                snij = [(lambda u, q=q: s[m] + (t * q - df[m] - u * c) / k) for q in grens]
                weg.append(tuple(snij))
                s0 = float(s[m] + (t * self.hart - df[m]) / k)
                if not self.web and 0 <= s0 <= e.L:         # op de naad van twee banen telt het puntstuk maar bij één ervan
                    self._puntstuk(e, kant, f, t, s0, k)
        if e.hoofd:
            x = [(self.x0 + i * self.vak - e.x0, self.x0 + (i + 1) * self.vak - e.x0) for b, i in self.vakken if b is e]
            weg += [(lambda u, a=a: a, lambda u, b=b: b) for a, b in x]
        for x, voor in ((self.x0, True), (self.x1, False)):    # de rand van het model
            q = op_x(e, x)
            if q:
                a, b = (-1.0, q[0]) if voor else (q[0], e.L + 1.0)
                weg.append((lambda u, a=a: a, lambda u, b=b: b))
        weg.sort(key=lambda q: q[0](0.0))
        begin = lambda u: 0.0
        for a, b in weg + [(lambda u: e.L, None)]:
            if a(0.0) - begin(0.0) > 0.12:
                self._stuk(e, kant, begin, a, z)
            if b is not None and b(0.0) > begin(0.0):
                begin = b
        for t in [q for q in self.tongen if q[0] is e and q[1] == kant]:
            self._tong(*t, z)

    def _stuk(self, e, kant, a, b, z):
        """Spoorstaaf van a tot b. Elk punt van het profiel heeft een eigen begin en eind: zo loopt een puntstuk schuin uit."""
        lang = b(0.0) - a(0.0)
        n = max(1, math.ceil(lang / 4.4)) if isinstance(e, Boog) else 1
        rij = []
        for i in range(n + 1):
            r = []
            for u, v in self.profiel:
                s = a(u) + (b(u) - a(u)) * i / n
                r.append((*(float(q) for q in e.p(s, kant * self.hart + u)), self.z(v + z)))
            rij.append(r)
        m = len(self.profiel)
        for p, q in zip(rij, rij[1:]):
            for j in range(m - 1):
                kop = self.profiel[j][1] > -0.008 and self.profiel[j + 1][1] > -0.008
                self.B.vlak("rail" if kop else "rail_roest", [p[j], p[j + 1], q[j + 1], q[j]][::-1])
        self.B.vlak("rail_roest", rij[0])
        self.B.vlak("rail_roest", rij[-1][::-1])
        self.stukken.append((e, kant, a(0.0), b(0.0)))

    def _tong(self, e, kant, f, tip, heel, open_, z):
        """Wisseltong: aan de punt dun tegen de aanslagstaaf, naar de hiel toe een hele kop. De wissels staan recht: de tong
        van de rechte baan sluit, die van de boog staat open."""
        w, laag, n = self.d["wissel"], -self.d["rail"]["hoog_m"] + 0.012, 1 if self.web else 4
        rij = []
        for i in range(n + 1):
            t = i / n
            s = tip + (heel - tip) * t
            _, df = f.q(*e.p(s, kant * self.hart))
            breed = min(2 * self.half, max(0.004, self.hart - abs(float(df)) - 0.001))
            los = w["tong_open_m"] * (1 - t) if open_ else 0.0
            a = kant * (self.hart - self.half - los)       # loopkant
            b = a + kant * breed
            rij.append([(*(float(q) for q in e.p(s, d)), self.z(v + z))
                        for d, v in ((a, laag), (a, -0.003), (b, -0.003), (b, laag))])
        om = (kant > 0) != (heel > tip)
        for p, q in zip(rij, rij[1:]):
            for j in range(3):
                v = [p[j], p[j + 1], q[j + 1], q[j]]
                self.B.vlak("rail" if j == 1 else "rail_roest", v if om else v[::-1])
        self.B.vlak("rail_roest", rij[0][::-1] if om else rij[0])
        self.stukken.append((e, kant, *sorted((tip, heel))))

    def _puntstuk(self, e, kant, f, t, s0, k):
        """Vleugelstaaf langs het puntstuk en strijkregel ertegenover. e snijdt spoorstaaf t van baan f op s0."""
        if kant == t:
            return                                          # stomp puntstuk: daar volstaat de groef
        w = self.d["wissel"]
        x, y = e.p(s0, kant * self.hart)
        sf = float(f.q(x, y)[0])
        weg = self.hart - self.half - self.d["groef_m"] - self.half                    # hart van een staaf naast de groef
        naar = math.copysign(1.0, k * t)                                               # hierheen opent het hart
        knik = (self.hart - weg) / abs(k)
        self._regel(f, t * weg, sf - naar * knik, sf + naar * w["vleugel_m"], (0.0, 0.05), self.half)
        x, y = f.p(np.linspace(sf - naar * knik, sf + naar * w["vleugel_m"], 24), t * weg)
        self.naast += list(zip(x, y))
        self.strijk.append((f, -t * weg, sf))

    def _strijkregel(self, f, d, midden):
        """Strijkregel langs de staaf tegenover het puntstuk, zo lang als er plaats is."""
        lang = self.d["wissel"]["strijkregel_m"]
        ss = np.arange(midden - lang / 2, midden + lang / 2 + 0.01, 0.1)
        x, y = f.p(ss, d)
        vrij = (ss > 0.1) & (ss < f.L - 0.1)
        for g in self.banen:
            if g is not f:
                sg, dg = g.q(x, y)
                vrij &= ~((sg >= 0) & (sg <= g.L) & (np.abs(np.abs(dg) - self.hart) < 0.13))
        for px, py in self.naast:
            vrij &= np.hypot(x - px, y - py) > 0.12
        for w in self.d["overpad"]:                         # in een overpad houden de planken de groef vrij
            vrij &= ~((x > w["x_m"][0] - 0.05) & (x < w["x_m"][1] + 0.05) & (y > w["y_m"][0]) & (y < w["y_m"][1]))
        rand = np.flatnonzero(np.diff(np.concatenate(([0], vrij.astype(int), [0]))))
        if len(rand):
            i, j = max(zip(rand[::2], rand[1::2] - 1), key=lambda q: q[1] - q[0])
            if ss[j] - ss[i] > 1.5:
                self._regel(f, d, float(ss[i]), float(ss[j]), (0.045, 0.045), 0.02)
                self.naast += list(zip(x[i:j + 1], y[i:j + 1]))         # een volgende regel komt er niet overheen

    def _regel(self, f, d, a, b, wijk, half):
        """Vleugelstaaf of strijkregel naast de groef; de einden wijken naar het midden van het spoor."""
        naar, r = -math.copysign(1.0, d), 0.35 * math.copysign(1.0, b - a)
        lijn = [(a, wijk[0]), (a + r, 0.0), (b - r, 0.0), (b, wijk[1])] if wijk[0] else [(a, 0.0), (b - r, 0.0), (b, wijk[1])]
        if not all(-0.01 <= s <= f.L + 0.01 for s, _ in lijn):
            return
        laag = -self.d["rail"]["hoog_m"] + 0.012
        rij = [[(*(float(q) for q in f.p(s, d + naar * los + u)), self.z(v))
                for u, v in ((-half, laag), (-half, -0.004), (half, -0.004), (half, laag))] for s, los in lijn]
        for p, q in zip(rij, rij[1:]):
            for j in range(3):
                v = [p[j], p[j + 1], q[j + 1], q[j]]
                self.B.vlak("rail" if j == 1 and half > 0.03 else "rail_roest", v[::-1] if b > a else v)
        self.B.vlak("rail_roest", rij[0] if b > a else rij[0][::-1])
        self.B.vlak("rail_roest", rij[-1][::-1] if b > a else rij[-1])

    # --- dwarsliggers ---------------------------------------------------------------------------------------------------

    def liggers(self):
        """Liggers buiten de gewone vakken: in de wissels lopen ze door onder beide sporen en worden ze langer."""
        if self.web:
            return
        w = self.d["dwarsligger"]
        top = -self.d["rail"]["hoog_m"]
        gewoon = {(b.naam, i) for b, i in self.vakken}
        toeval = random.Random(33)
        for k in range(int((self.x1 - self.x0) / self.steek)):
            x = self.x0 + (k + 0.5) * self.steek
            ys = []
            for b in self.banen:
                q = op_x(b, x)
                if q and (b.naam, int(k // w["per_vak"])) not in gewoon:
                    ys.append(q[1])
            stuk = []
            for y in sorted(ys):
                a, b = y - w["lang_m"] / 2, y + w["lang_m"] / 2
                if stuk and a - stuk[-1][1] < 0.35:
                    stuk[-1][1] = b
                else:
                    stuk.append([a, b])
            for a, b in stuk:
                n = math.ceil((b - a) / w["langst_m"])
                deel = [a] + [a + (b - a) * (i + (0.09 if k % 2 else -0.09)) / n for i in range(1, n)] + [b]     # naden om en om
                for c, e in zip(deel, deel[1:]):
                    _ligger(self.B, x, c + 0.01, e - 0.01, self.z(top), w, toeval)
        platen = {}                                         # platen onder de spoorstaven in de wissels, per ligger
        for e, kant, a, b in self.stukken:
            (xa, _), (xb, _) = e.p(a, kant * self.hart), e.p(b, kant * self.hart)
            for k in range(math.ceil((xa - self.x0) / self.steek - 0.5), math.floor((xb - self.x0) / self.steek - 0.5) + 1):
                x = self.x0 + (k + 0.5) * self.steek
                x_, y = e.p(a + (b - a) * (x - xa) / (xb - xa), kant * self.hart)
                if abs(x_ - x) < 0.05:
                    platen.setdefault(k, []).append([y - 0.15, y + 0.15])
        for k, rij in platen.items():
            x, h, een = self.x0 + (k + 0.5) * self.steek, self.z(top + 0.004), []
            for a, b in sorted(rij):
                if een and a <= een[-1][1]:
                    een[-1][1] = max(b, een[-1][1])
                else:
                    een.append([a, b])
            for a, b in een:
                self.B.vlak("rail_roest", [(x - 0.08, a, h), (x + 0.08, a, h), (x + 0.08, b, h), (x - 0.08, b, h)])
        stangen = {}                                        # wisselstang tussen de tongen, zo mogelijk tot aan de lantaarn
        for e, kant, f, tip, heel, open_ in self.tongen:
            if open_:
                x, y = (float(q) for q in e.p(tip + math.copysign(0.25, heel - tip)))
                stangen[round(x), f.naam] = x, y
        for x, y in stangen.values():
            bij = [ly for lx, ly in self.d["lantaarn"]["plaats_m"] if abs(lx - x) < 1.6 and 1.4 < abs(ly - y) < 2.6]
            ys = [y - 0.70, y + 0.70] + bij[:1]
            self.B.staaf("rail_roest", (x, min(ys), self.z(-0.10)), (x, max(ys), self.z(-0.10)), 0.016, 4)
        for e, kant, f, tip, heel, open_ in self.tongen:    # stoelen aan de buitenkant van de aanslagstaaf
            if open_:
                for s in np.arange(min(tip, heel) + 0.4, max(tip, heel), self.steek):
                    x, y = (float(q) for q in f.p(f.q(*e.p(s, kant * self.hart))[0], kant * (self.hart + 0.135)))
                    self.B.doos("rail_roest", x - 0.05, y - 0.075, self.z(top), x + 0.05, y + 0.075, self.z(-0.055))

    # --- ballast --------------------------------------------------------------------------------------------------------

    def ballast(self):
        """Tussen de sporen ligt de ballast bijna op peil, in het spoor net onder de bovenkant van de liggers."""
        b = self.d["ballast"]
        for omtrek in b["vlak_m"]:
            self.B.vlak("ballast", [(x, y, self.z(b["hoog_op_m"])) for x, y in omtrek])
        for strook in b["strook"]:
            self._strook(b, strook)
        for omtrek in b["bestrating_m"]:
            self.B.vlak("perron" if self.web else "perron_kei_recht", [(x, y, self.z(-0.004)) for x, y in omtrek])
        for (xa, ya), (xb, yb), (nx, ny) in b["talud_m"]:  # de rand van het bed, waar het model ophoudt
            t, h, v = 0.5, self.z(b["hoog_op_m"]), self.z(b["voet_op_m"])
            self.B.vlak("ballast", [(xa + nx * t, ya + ny * t, v), (xb + nx * t, yb + ny * t, v), (xb, yb, h), (xa, ya, h)])

    def _strook(self, b, strook):
        (x0, x1), namen = strook["x_m"], strook["banen"]
        laag, hoog, voet, kruin = b["bed_op_m"], b["hoog_op_m"], b["bed_half_m"], b["helling_m"]
        banen = [q for q in self.banen if any(q.naam == n or q.naam.startswith("boog") and n in q.naam[5:].split("-") for n in namen)]
        rand = [[(q[0], q[k]) for q in strook["rand_m"]] for k in (1, 2)]          # [x, y laag, y hoog]
        xs = {x0, x1} | {q[0] for q in strook["rand_m"]}
        for e in banen:
            n = 1 if isinstance(e, Lijn) else 6
            xs |= {float(e.p(e.L * i / n)[0]) for i in range(n + 1)}
        # ook waar de tussenruimte tussen twee banen op- of dichtgaat
        for i, e in enumerate(banen):
            for f in banen[i + 1:]:
                a, c = (max(float(q.p(0.0)[0]) for q in (e, f)), min(float(q.p(q.L)[0]) for q in (e, f)))
                if c - a < 0.05:
                    continue
                m = [(x, abs(op_x(e, x)[1] - op_x(f, x)[1])) for x in np.linspace(a + 1e-4, c - 1e-4, 40)]
                for (xa, ga), (xb, gb) in zip(m, m[1:]):
                    for grens in (2 * voet, 2 * voet + 2 * kruin):
                        if (ga - grens) * (gb - grens) < 0:
                            xs.add(float(xa + (xb - xa) * (grens - ga) / (gb - ga)))
        xs = sorted(x for x in xs if x0 - 1e-6 <= x <= x1 + 1e-6)
        xs = [x for i, x in enumerate(xs) if i == 0 or x - xs[i - 1] > 0.02]
        z = self.z
        for xa, xb in zip(xs, xs[1:]):
            m = (xa + xb) / 2
            rij = sorted((op_x(e, m)[1], i) for i, e in enumerate(banen) if op_x(e, m))
            yy = lambda e, x: op_x(e, min(max(x, float(e.p(0.0)[0])), float(e.p(e.L)[0])))[1]
            onder, boven = ([float(np.interp(x, *zip(*r))) for x in (xa, xb)] for r in rand)
            self.B.vlak("ballast_spoor", [(xa, onder[0], z(laag)), (xb, onder[1], z(laag)), (xb, boven[1], z(laag)), (xa, boven[0], z(laag))])
            kanten = [(None, onder)] + [(banen[i], [yy(banen[i], x) for x in (xa, xb)]) for _, i in rij] + [(None, boven)]
            for (e, p), (f, q) in zip(kanten, kanten[1:]):
                self._rug(xa, xb, p, q, e is None, f is None, laag, hoog, voet, kruin)

    def _rug(self, xa, xb, p, q, wand0, wand1, laag, hoog, voet, kruin):
        """Rug van ballast tussen twee sporen, of tussen een spoor en een wand."""
        rijen = []
        for a, b in zip(p, q):
            a, b = a + (0 if wand0 else voet), b - (0 if wand1 else voet)
            vrij = b - a
            if vrij < 1e-3:
                rijen.append([(a, laag)] * 4 if vrij > -0.05 else None)
                continue
            hel = min(kruin, vrij / (2 - wand0 - wand1 or 1))
            h = laag + (hoog - laag) * hel / kruin
            rijen.append([(a, h if wand0 else laag), (a if wand0 else a + hel, h), (b if wand1 else b - hel, h), (b, h if wand1 else laag)])
        if None in rijen:
            return
        r, s = rijen
        for i in range(3):
            v = [(xa, *r[i]), (xb, *s[i]), (xb, *s[i + 1]), (xa, *r[i + 1])]
            if max(r[i + 1][0] - r[i][0], s[i + 1][0] - s[i][0]) > 1e-4:
                self.B.vlak("ballast", [(x, y, self.z(h)) for x, y, h in v])

    # --- overpaden ------------------------------------------------------------------------------------------------------

    def overpad(self, w):
        """Planken op peil tussen de spoorstaven, in de lengte van het spoor."""
        (x0, x1), (y0, y1), breed = w["x_m"], w["y_m"], self.d["plank_m"]
        staven = []
        for e in self.banen:
            q = [op_x(e, x) for x in (x0, x1)]
            if None not in q:
                staven += [([y + k * self.hart for _, y in q], e, k) for k in (1, -1)]
        staven = [r for r in staven if y0 < min(r[0]) and max(r[0]) < y1]
        staven.sort(key=lambda r: r[0][0])
        kanten = [((y0, y0), None, 0)] + staven + [((w.get("y_eind_m", [y1, y1])), None, 0)]
        for (p, e, ke), (q, f, kf) in zip(kanten, kanten[1:]):
            los = [0.0 if b is None else self.half + (self.d["groef_m"] + 0.01 if in_ else 0.012)
                   for b, in_ in ((e, ke < 0), (f, kf > 0))]
            a, b = [v + los[0] for v in p], [v - los[1] for v in q]
            w0, w1, xa, xb, dun = b[0] - a[0], b[1] - a[1], x0, x1, 0.04
            if max(w0, w1) < 0.06:
                continue
            if min(w0, w1) < dun:                           # spie tussen twee staven die elkaar kruisen
                t = (dun - w0) / (w1 - w0)
                j = 0 if w0 < w1 else 1
                xa, xb = (x0 + (x1 - x0) * t, x1) if j == 0 else (x0, x0 + (x1 - x0) * t)
                a[j], b[j] = a[0] + (a[1] - a[0]) * t, b[0] + (b[1] - b[0]) * t
            n = max(1, round(max(b[0] - a[0], b[1] - a[1]) / breed))
            for i in range(n):
                t0, t1 = i / n, (i + 1) / n
                r = [[a[j] + (b[j] - a[j]) * t for j in (0, 1)] for t in (t0, t1)]
                h0, h1 = self.z(-0.06), self.z(-0.006)
                k = min(0.005, min(r[1][0] - r[0][0], r[1][1] - r[0][1]) / 4)
                pts = [(xa, r[0][0] + k), (xb, r[0][1] + k), (xb, r[1][1] - k), (xa, r[1][0] - k)]
                self.B.vlak("overpad", [(*v, h1) for v in pts])
                for j, (v, u) in enumerate(zip(pts, pts[1:] + pts[:1])):      # de koppen, en de zijkanten langs een groef
                    if j % 2 or (j == 0 and i == 0) or (j == 2 and i == n - 1):
                        self.B.vlak("overpad", [(*v, h0), (*u, h0), (*u, h1), (*v, h1)])


def _ligger(B, x, y0, y1, top, w, toeval):
    """Een dwarsligger; hij ligt niet precies recht."""
    b, h, m = w["breed_m"] / 2, w["hoog_m"], (y0 + y1) / 2
    scheef, zij = toeval.uniform(-0.008, 0.008), toeval.uniform(-0.015, 0.015)
    pts = [(x + sx * b + scheef * (y - m), y + zij) for sx, y in ((-1, y0), (1, y0), (1, y1), (-1, y1))]
    B.vlak("dwarsligger", [(*p, top) for p in pts])
    for p, q in zip(pts, pts[1:] + pts[:1]):
        B.vlak("dwarsligger", [(*p, top - h), (*q, top - h), (*q, top), (*p, top)])


def _vak(S):
    """Eén spoorstaaflengte: twee staven, de liggers met kraagschroeven en de lasplaten."""
    B, d = S.B, S.d
    B.vorm("spoorvak")
    w, r = d["dwarsligger"], d["rail"]
    baan, z, top = Lijn("vak", (0.0, 0.0), (S.vak, 0.0), False), S.z, -r["hoog_m"]
    S.z = lambda h: h                                       # de vorm staat op peil 0
    for kant in (1, -1):
        S._stuk(baan, kant, lambda u: d["las"]["open_m"] / 2, lambda u: S.vak - d["las"]["open_m"] / 2, 0.0)
        y = kant * S.hart
        for x0, x1 in ((0.0, d["las"]["lang_m"] / 2), (S.vak - d["las"]["lang_m"] / 2, S.vak)):
            for c in (1, -1):                               # lasplaat tussen kop en voet
                a, b = y + c * r["lijf_m"] / 2, y + c * d["las"]["uit_m"]
                h0, h1 = -r["hoog_m"] + 0.018, -r["kop_hoog_m"] - 0.006
                v = [(x0, b, h0), (x1, b, h0), (x1, b, h1), (x0, b, h1)]
                B.vlak("rail_roest", v if c < 0 else v[::-1])
                for x, om in ((x0, c), (x1, -c)):
                    v = [(x, a, h0), (x, b, h0), (x, b, h1), (x, a, h1)]
                    B.vlak("rail_roest", v if om < 0 else v[::-1])
    toeval = random.Random(7)
    for i in range(w["per_vak"]):
        x = (i + 0.5) * w["steek_m"]
        _ligger(B, x, -w["lang_m"] / 2, w["lang_m"] / 2, top, w, toeval)
        for kant in (1, -1):
            for c in (1, -1):
                _schroef(B, x + c * 0.05, kant * S.hart + c * (r["voet_m"] / 2 + 0.012), top)
    S.stukken = []
    S.z = z


def _schroef(B, x, y, z, r=0.02, h=0.024):
    """Kop van een kraagschroef op de voet van de spoorstaaf."""
    onder = [(x - r, y - r), (x + r, y - r), (x + r, y + r), (x - r, y + r)]
    boven = [(x + (p - x) * 0.55, y + (q - y) * 0.55, z + h) for p, q in onder]
    B.vlak("rail_roest", boven)
    for i in range(4):
        j = (i + 1) % 4
        B.vlak("rail_roest", [(*onder[i], z), (*onder[j], z), boven[j], boven[i]])


# --- waterkranen --------------------------------------------------------------------------------------------------------

def _voet(S, w):
    """Fundament met een band van hardsteen, en de put met rooster ernaast."""
    B, z = S.B, S.z
    top, onder = S.d["kraan"]["voet_op_m"], S.d["ballast"]["bed_op_m"] - 0.05

    def rand(x0, x1, y0, y1, band, vulling):
        bu, bi = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(x0 + band, y0 + band), (x1 - band, y0 + band), (x1 - band, y1 - band), (x0 + band, y1 - band)]
        for i in range(4):
            j = (i + 1) % 4
            B.vlak("hardsteen", [(*bu[i], z(top)), (*bu[j], z(top)), (*bi[j], z(top)), (*bi[i], z(top))])
            B.vlak("hardsteen", [(*bu[i], z(onder)), (*bu[j], z(onder)), (*bu[j], z(top)), (*bu[i], z(top))])
            B.vlak("hardsteen", [(*bi[j], z(top - 0.017)), (*bi[i], z(top - 0.017)), (*bi[i], z(top)), (*bi[j], z(top))])
        B.vlak(vulling, [(*p, z(top - 0.017)) for p in bi])     # net boven de ballast (-0,02), anders vallen de vlakken samen

    rand(*w["fundament_m"], S.d["kraan"]["band_m"], "hardsteen")
    x0, x1, y0, y1 = w["put_m"]
    rand(x0, x1, y0, y1, S.d["kraan"]["putrand_m"], "hardsteen")
    mx, my, r, n = (x0 + x1) / 2, (y0 + y1) / 2, S.d["kraan"]["rooster_m"] / 2, 5 if S.web else 11
    B.schijf("roet", mx, my, r, z(top - 0.016), 12 if S.web else 24)
    B.ring("gietijzer", mx, my, r + 0.05, z(top - 0.004), r, z(top - 0.004), 12 if S.web else 24)
    for i in range(n):                                      # spijlen langs het spoor, zoals 3218 ze tekent
        y = -r + 2 * r * (i + 0.5) / n
        h, b = math.sqrt(max(0.0, r * r - (abs(y) + 0.02) ** 2)), 0.02
        B.vlak("gietijzer", [(mx - h, my + y - b, z(top - 0.006)), (mx + h, my + y - b, z(top - 0.006)),
                             (mx + h, my + y + b, z(top - 0.006)), (mx - h, my + y + b, z(top - 0.006))])
    ax, ay = w["afsluiter_m"]
    nk = 8 if S.web else 14
    for (ra, ha), (rb, hb) in zip(AFSLUITER, AFSLUITER[1:]):
        B.ring("gietijzer", ax, ay, ra, z(top + ha), rb, z(top + hb), nk)
    if not S.web:                                           # handwiel
        h, rw = z(top + AFSLUITER[-1][1] + 0.02), 0.22
        for i in range(12):
            a0, a1 = 2 * math.pi * i / 12, 2 * math.pi * (i + 1) / 12
            B.staaf("gietijzer", (ax + rw * math.cos(a0), ay + rw * math.sin(a0), h), (ax + rw * math.cos(a1), ay + rw * math.sin(a1), h), 0.014, 4)
        for i in range(4):
            a = math.pi / 2 * i + 0.4
            B.staaf("gietijzer", (ax, ay, h), (ax + rw * math.cos(a), ay + rw * math.sin(a), h), 0.01, 4)
    p = S.d["kraan"]["plaat_m"] / 2
    x, y = w["plaats_m"]
    B.doos("gietijzer", x - p, y - p, z(top - 0.02), x + p, y + p, z(top + 0.025))


# (straal, hoogte boven het fundament): kolom van de afsluiter, naar de foto's van 1932 en 1948
AFSLUITER = [(0.13, 0.0), (0.13, 0.03), (0.075, 0.05), (0.075, 0.24), (0.095, 0.25), (0.095, 0.28), (0.07, 0.29), (0.065, 0.70), (0.085, 0.72), (0.085, 0.76), (0.03, 0.78), (0.03, 0.80)]


def _waterkraan(S):
    """Vrijstaande kraan in rust: de uitlegger langs het spoor naar het zuiden, een lantaarn op de kop (luchtfoto 809779).
    De verhoudingen komen van foto's van hetzelfde type uit 1932 en 1948."""
    B, k = S.B, S.d["kraan"]
    B.vorm("waterkraan")
    n, voet = 8 if S.web else 18, k["voet_op_m"] + 0.025
    kop, arm = k["kop_op_m"], k["arm_op_m"]
    rk, rh, ra = k["kolom_m"] / 2, k["kop_breed_m"] / 2, k["arm_dik_m"] / 2
    hals = arm - 0.62                                       # flens met de draaikrans
    lijn = [(rk * 1.45, voet), (rk * 1.45, voet + 0.03), (rk * 1.12, voet + 0.05), (rk, voet + 0.35), (rk * 0.92, hals - 0.08),
            (rk * 1.35, hals - 0.07), (rk * 1.35, hals - 0.01), (rk * 1.12, hals), (rk * 1.12, hals + 0.03), (rk * 1.35, hals + 0.04),
            (rk * 1.35, hals + 0.09), (rk * 1.0, hals + 0.11), (rk * 0.95, arm - 0.18), (rh * 0.9, arm - 0.06), (rh * 1.12, arm + 0.0),
            (rh * 1.12, arm + 0.05), (rh, arm + 0.09), (rh, kop - 0.30), (rh * 1.14, kop - 0.29), (rh * 1.14, kop - 0.24)]
    lijn += [(rh * 0.94 * math.cos(a), kop - 0.24 + 0.24 * math.sin(a)) for a in (math.pi / 2 * i / 4 for i in range(4))] + [(0.0, kop)]
    if S.web:
        lijn = [(rk * 1.45, voet), (rk, voet + 0.05), (rk * 0.95, arm - 0.18), (rh, arm), (rh, kop - 0.24), (rh * 0.6, kop - 0.05), (0.0, kop)]
    for (r0, h0), (r1, h1) in zip(lijn, lijn[1:]):
        B.ring("waterkraan", 0, 0, r0, h0, r1, h1, n)
    # De uitlegger: een buis die iets afloopt, met een bocht en een slang van zeildoek.
    m, L, val, rb = 6 if S.web else 14, k["arm_m"], 0.12, 0.24
    bocht = [math.pi / 2 * i / (2 if S.web else 6) for i in range(3 if S.web else 7)]
    lijn = [(-rk * 0.7, arm)] + [(-L + rb - rb * math.sin(a), arm - val - rb * (1 - math.cos(a))) for a in bocht]
    _buis(B, "waterkraan", lijn, ra, m)
    xe, ze = lijn[-1]
    _buis(B, "doek", [(xe, ze + 0.06), (xe, ze - k["slang_m"])], ra * 1.15, m)
    if S.web:
        return
    for x in (-rh - 0.05, -L * 0.52):                       # flenzen in de uitlegger
        h = arm - val * (-x - rk * 0.7) / (L - rb - rk * 0.7)
        B.staaf("waterkraan", (x, 0, h), (x - 0.035, 0, h), ra * 1.6, 14)
        for kop_x, om in ((x, 1), (x - 0.035, -1)):
            ring = [(kop_x, ra * 1.6 * math.cos(2 * math.pi * i / 14), h + ra * 1.6 * math.sin(2 * math.pi * i / 14)) for i in range(14)]
            B.vlak("waterkraan", ring[::om])
    for i in range(8):                                      # bouten in de flens onder de koepel
        a = 2 * math.pi * (i + 0.5) / 8
        x, y = rh * 1.09 * math.cos(a), rh * 1.09 * math.sin(a)
        B.paal("waterkraan", x, y, kop - 0.24, kop - 0.205, 0.018, 6)
        B.schijf("waterkraan", x, y, 0.018, kop - 0.205, 6)
    for y in (-0.05, 0.05):                                 # trekstangen van de kop naar de uitlegger
        B.staaf("gietijzer", (-rh * 0.8, y, kop - 0.2), (-L + rb, y * 0.6, arm - val + ra - 0.01), 0.008, 5)
    # Lantaarn: vierkant, naar boven wijder, met een kap.
    h = kop
    B.paal("gietijzer", 0, 0, h - 0.02, h + 0.03, 0.06, 10, 0.02)
    B.paal("gietijzer", 0, 0, h, h + 0.16, 0.018, 8)
    a, b, h0, h1 = 0.10, 0.15, h + 0.16, h + 0.50
    onder, boven = ([(sx * q, sy * q) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q in (a, b))
    B.vlak("gietijzer", [(x, y, h0) for x, y in onder[::-1]])
    for i in range(4):
        j = (i + 1) % 4
        B.vlak("lamp", [(*onder[i], h0), (*onder[j], h0), (*boven[j], h1), (*boven[i], h1)])
        B.staaf("gietijzer", (*onder[i], h0), (*boven[i], h1), 0.010, 5)
    B.ring("gietijzer", 0, 0, 0.25, h1, 0.06, h1 + 0.11, 4, a0=math.pi / 4, a1=math.pi / 4 + 2 * math.pi)
    B.vlak("gietijzer", [(x * 1.18, y * 1.18, h1) for x, y in boven[::-1]])
    B.paal("gietijzer", 0, 0, h1 + 0.11, h1 + 0.17, 0.05, 8)
    B.schijf("gietijzer", 0, 0, 0.05, h1 + 0.17, 8)


def _buis(B, mat, lijn, r, n):
    """Gebogen buis in het xz-vlak: ringen haaks op de lijn, zonder kieren in de bocht."""
    rijen = []
    for i, (x, z) in enumerate(lijn):
        (xa, za), (xb, zb) = lijn[max(0, i - 1)], lijn[min(len(lijn) - 1, i + 1)]
        g = math.hypot(xb - xa, zb - za)
        nx, nz = -(zb - za) / g, (xb - xa) / g
        rijen.append([(x + nx * r * math.cos(t), r * math.sin(t), z + nz * r * math.cos(t)) for t in (2 * math.pi * j / n for j in range(n))])
    for p, q in zip(rijen, rijen[1:]):
        for j in range(n):
            m = (j + 1) % n
            B.vlak(mat, [q[j], q[m], p[m], p[j]])


# --- wissellantaarns ----------------------------------------------------------------------------------------------------

def _wissellantaarn(S):
    """Handwissel met lantaarn: 3216-3218 tekenen de plaats (rondje met steel bij de tongen). De vorm komt van een foto uit
    1932: een gietijzeren stoel met tuimelaar en gewicht, en daarop een kast met een wit bord met zwarte lijnen naar beide kanten."""
    B, d = S.B, S.d["lantaarn"]
    B.vorm("wissellantaarn")
    hoog, b, top = d["hoog_m"], d["kast_m"] / 2, -S.d["rail"]["hoog_m"]
    onder = hoog - 2 * b
    for y in (-0.22, 0.22):                                 # twee lange liggers onder de stoel
        if not S.web:
            B.doos("dwarsligger", y - 0.12, -0.36, top - 0.1, y + 0.12, 0.36, top - 0.004)
    B.doos("gietijzer", -0.30, -0.16, top, 0.30, 0.16, top + 0.04)
    B.doos("gietijzer", -0.13, -0.11, top + 0.04, 0.13, 0.11, 0.30)
    B.doos("gietijzer", -0.10, -0.09, 0.30, 0.10, 0.09, onder - 0.04)
    B.doos("gietijzer", -b, -b * 0.8, onder - 0.04, b, b * 0.8, onder)
    B.doos("roet", -b * 0.8, -b, onder, b * 0.8, b, hoog)
    B.doos("gietijzer", -b * 0.45, -b * 0.45, hoog, b * 0.45, b * 0.45, hoog + 0.05)
    m, k = onder + b, 0.018                                 # vier witte ruiten met een zwarte streep ertussen
    for kant in (1, -1):
        x = kant * (b * 0.8 + 0.002)
        for sy in (1, -1):
            for sz in (1, -1):
                v = [(x, sy * k, m + sz * k), (x, sy * (b - 0.03), m + sz * k), (x, sy * (b - 0.03), m + sz * (b - 0.03)), (x, sy * k, m + sz * (b - 0.03))]
                B.vlak("paal_wit", v if kant * sy * sz > 0 else v[::-1])
        v = [(x + kant * 0.002, y * kant, m + h) for y, h in ((-b + 0.02, -b + 0.05), (-b + 0.05, -b + 0.02), (b - 0.02, b - 0.05), (b - 0.05, b - 0.02))]
        B.vlak("roet", v)
    if not S.web:                                           # tuimelaar met gewicht, dwars op het spoor
        B.staaf("gietijzer", (0.0, 0.10, 0.02), (0.0, 0.52, 0.10), 0.018, 6)
        B.staaf("gietijzer", (0.0, 0.50, 0.095), (0.0, 0.52, 0.10), 0.018, 6)
        B.ring("gietijzer", 0.0, 0.46, 0.09, 0.03, 0.09, 0.15, 12)
        B.schijf("gietijzer", 0.0, 0.46, 0.09, 0.15, 12)
