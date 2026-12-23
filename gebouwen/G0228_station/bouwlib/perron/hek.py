"""Het ijzeren hek om de tunneltoegang, met zijn houten leuning (C4.2).

Maten: [bouwdeel.tunnel.hek] in gebouw.toml, van HUA 959-3200 (ware grootte). Een hek is een lijn in het platte vlak. De leuning
en de regels volgen die lijn, ook door de bochten. Daartussen staan stijlen met vakken: om elke stijl een ring, tussen twee
stijlen een rechthoekige beugel met schuine strippen naar de regels. Rechte vakken zijn een vorm met veel plaatsen.
"""
import math

from mathutils import Matrix, Vector

from .staal import Kader, _normalen, oppervlak, rondje, zet

DEEL = "perronzijde"


class Pad:
    """Gebroken lijn in het platte vlak met ronde hoeken. s is de lengte langs de lijn; hoek_s zijn de middens van de bochten."""

    def __init__(self, punten, straal, n=4):
        P = [Vector((*p, 0)) for p in punten]
        lijn, midden = [P[0]], []
        for a, v, b in zip(P, P[1:], P[2:]):
            d0, d1 = (v - a).normalized(), (b - v).normalized()
            hoek = d0.angle(d1)
            t = straal * math.tan(hoek / 2)
            om = 1 if d0.cross(d1).z > 0 else -1
            hart = v - d0 * t + Vector((-d0.y, d0.x, 0)) * straal * om
            r = v - d0 * t - hart
            for k in range(n + 1):
                lijn.append(hart + Matrix.Rotation(om * hoek * k / n, 3, "Z") @ r)
                if 2 * k == n:
                    midden.append(len(lijn) - 1)
        lijn.append(P[-1])
        self.lijn, self.s = lijn, [0.0]
        for a, b in zip(lijn, lijn[1:]):
            self.s.append(self.s[-1] + (b - a).length)
        self.hoek_s = [self.s[i] for i in midden]
        self.bocht = [(self.s[i - n // 2], self.s[i + n // 2]) for i in midden]
        self.eind = self.s[-1]

    def op(self, s):
        """Plaats en richting op lengte s; voorbij de einden loopt de lijn recht door."""
        i = next((i for i in range(1, len(self.s)) if s <= self.s[i]), len(self.s) - 1)
        a, b = self.lijn[i - 1], self.lijn[i]
        r = (b - a).normalized()
        return a + r * (s - self.s[i - 1]), r

    def deel(self, s0, s1):
        midden = [(p.x, p.y) for p, s in zip(self.lijn, self.s) if s0 + 1e-4 < s < s1 - 1e-4]
        return [tuple(self.op(s0)[0])[:2], *midden, tuple(self.op(s1)[0])[:2]]

    def bij(self, x):
        """Lengte waar de lijn deze x bereikt, op een stuk dat langs x loopt."""
        for a, b, s in zip(self.lijn, self.lijn[1:], self.s):
            if abs(b.y - a.y) < 1e-4 and min(a.x, b.x) - 1e-6 <= x <= max(a.x, b.x) + 1e-6:
                return s + abs(x - a.x)
        raise ValueError(f"geen punt op x = {x}")


class Padkader(Kader):
    """Kader waarvan a met een pad meeloopt: voor de vakken in een bocht."""

    def __init__(self, B, pad, s0, z):
        super().__init__(B, (0, 0, z), (1, 0, 0), (0, 0, 1), (0, 1, 0))
        self.pad, self.s0 = pad, s0

    def p(self, a, b, c=0.0):
        m, r = self.pad.op(self.s0 + a)
        return Vector((m.x - r.y * c, m.y + r.x * c, self.o.z + b))


class Hek:
    def __init__(self, B, z, h):
        """z is de modelhoogte van de voet: de bovenkant van de dekplaat."""
        self.B, self.z, self.h, self.web = B, z, h, getattr(B, "web", False)
        self.H = h["hoogte_m"]
        if not self.web:
            B.vorm("hek_stijl")
            self.stijl(self.los())
            B.vorm("hek_eindstijl")
            self.stijl(self.los(), h["eindstijl"])
            B.vorm("hek_trapstijl")
            self.stijl(self.los(), h["eindstijl"], schoor=False)

    def los(self):
        return Kader(self.B, (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, 1, 0))

    # --- onderdelen -----------------------------------------------------------------------------------------------------

    def stijl(self, K, eind=None, schoor=True):
        """Stijl op a = 0 met zijn gevorkte voet. De dikke eindstijl heeft een schoor naar de kop van de dekplaat."""
        h, H = self.h, self.H
        w = (eind or h)["stijl_m"] / 2
        hart, buiten, binnen = eind["been_m"] if eind else h["been_m"], h["vork_buiten_m"], h["vork_binnen_m"]
        top = buiten[0][1]
        K.doos(-w, w, top, H - h["leuning_m"], -w, w, dicht=False)
        # De vork als een plaat met een gat: de maten van 3200, voor de dikkere eindstijl opgerekt naar zijn eigen benen.
        smal, wijd = buiten[0][0], buiten[-1][0]
        rek = (hart + wijd - h["been_m"] - w) / (wijd - smal)
        om = [(w + (c - smal) * rek, b) for c, b in buiten] + [(c * (hart - h["been_m"] + binnen[0][0]) / binnen[0][0], b) for c, b in binnen]
        om += [(-c, b) for c, b in om[::-1] if c > 1e-6]
        K.gedraaid(0).plaat(om, -w, w, rand=lambda p, q: abs(p[1] - q[1]) > 1e-9)
        a, c, d = h["voetplaat_m"]
        for kant in (-1, 1):
            K.doos(-a, a, 0.0003, d, kant * hart - c, kant * hart + c)
        for hr in h["regel_m"]:
            for kant in (-1, 1):
                self.bout(K.gedraaid(0), (kant * (h["regel_dwars_m"] + h["regel_dik_m"] * 0.6), H - sum(hr) / 2), (kant, 0))
        if eind:
            (hoog, lang), d = eind["schoor_m"], eind["schoor_dik_m"]
            if schoor:
                K.strip((-w - 0.004, hoog), (-lang, 0.0), d, -d / 2, d / 2)
                K.doos(-lang - 0.03, -lang + 0.03, 0.0003, 0.008, -0.025, 0.025)
                self.klos(K, -w, eind["overstek_m"])

    def klos(self, K, a, uit):
        """Gebogen strip onder de leuning waar die voorbij de laatste stijl steekt."""
        o, (dik, breed) = self.H - self.h["leuning_m"], self.h["strip_m"]
        K.veeg([(a - dik / 2, o - 0.085), (a - uit * 0.30, o - 0.070), (a - uit * 0.62, o - 0.035), (a - uit * 0.80, o - 0.001)], self.plat(dik, breed), kop0=True)

    def bout(self, K, m, richting):
        """Kop van een klinkbout op punt m van het vlak (a, b), van het vlak af in de gegeven richting."""
        if self.web or self.B.detail < 2:
            return
        r, (u, v) = self.h["bout_m"], richting
        ringen = [[K.p(m[0] + u * d - v * q * math.cos(w), m[1] + v * d + u * q * math.cos(w), q * math.sin(w))
                   for w in (math.pi / 3 * i for i in range(6))] for d, q in ((0, r), (r * 0.7, r * 0.6))]
        uit = (K.p(m[0] + u, m[1] + v) - K.p(*m))
        for i in range(6):
            j = (i + 1) % 6
            self._zicht([ringen[0][i], ringen[0][j], ringen[1][j], ringen[1][i]], None, K.p(*m))
        self._zicht(ringen[1], uit)

    def _zicht(self, pts, uit, hart=None):
        n = (pts[1] - pts[0]).cross(pts[2] - pts[0])
        uit = uit if uit is not None else sum(pts, Vector()) / len(pts) - hart
        self.B.vlak("gietijzer", pts if n.dot(uit) > 0 else pts[::-1])

    def halve_ring(self, K, a, kant):
        """Halve ring om de stijl op a, aan de kant van het vak, met de twee oren waarmee hij aan de stijl zit."""
        h = self.h
        (r0, r1, diep), (dik, breed) = h["ring_m"], h["strip_m"]
        r, hart, n = (r0 + r1) / 2, self.H - diep, 4 if self.web else 8
        voet = h["stijl_m"] / 2 + dik / 2
        w0 = math.acos(voet / r)
        boog = [(a + kant * r * math.cos(w), hart + r * math.sin(w)) for w in (w0 - 2 * w0 * i / n for i in range(n + 1))]
        if self.web:
            for p, q in zip(boog, boog[1:]):
                self.dun(K, p, q)
            return
        hoek = math.sqrt(r0 * r0 - (h["stijl_m"] / 2) ** 2)              # vanaf hier meet 3200 het oor en de bout
        lijn = [(a + kant * voet, hart + hoek + h["oor_m"]), *boog, (a + kant * voet, hart - hoek - h["oor_m"])]
        K.veeg(lijn, self.plat(dik, breed), kop0=True, kop1=True)
        for s in (-1, 1):
            self.bout(K, (a + kant * (voet + dik / 2), hart + s * (hoek + h["oor_m"] - h["oor_bout_m"])), (kant, 0))

    @staticmethod
    def plat(dik, breed):
        return [(-dik / 2, -breed / 2), (dik / 2, -breed / 2), (dik / 2, breed / 2), (-dik / 2, breed / 2)]

    def dun(self, K, p, q):
        """Strip in het webmodel: alleen de twee vlakken die je van voren ziet, iets breder dan in het echt."""
        d = math.dist(p, q)
        n = (-(q[1] - p[1]) / d * 0.004, (q[0] - p[0]) / d * 0.004)
        om = [(p[0] - n[0], p[1] - n[1]), (q[0] - n[0], q[1] - n[1]), (q[0] + n[0], q[1] + n[1]), (p[0] + n[0], p[1] + n[1])]
        K.plaat(om, 0, 0, rand=False)

    def vak(self, K, b, spijl=False):
        """Een vak van breedte b tussen twee stijlen op a = 0 en a = b. Naast een hoek staat nog een spijl in de beugel."""
        h, H = self.h, self.H
        dik, breed = h["strip_m"]
        w = h["stijl_m"] / 2
        a0, a1 = w + h["ruimte_m"], b - w - h["ruimte_m"]
        o, u = (H - x for x in h["beugel_h_m"])                      # bovenkant en onderkant van de beugel
        self.halve_ring(K, 0.0, 1)
        self.halve_ring(K, b, -1)
        rh = [(a0 + dik / 2, u + dik / 2), (a1 - dik / 2, u + dik / 2), (a1 - dik / 2, o - dik / 2), (a0 + dik / 2, o - dik / 2)]
        schuin = []
        for rand, kant, regel in ((o, 1, H - h["regel_m"][0][1]), (u, -1, H - h["regel_m"][1][0])):
            schuin.append([(w + dik / 2, regel), (w + dik / 2, regel - kant * h["oor_m"]), (a0 + 0.001, rand + kant * dik / 2),
                           (a1 - 0.001, rand + kant * dik / 2), (b - w - dik / 2, regel - kant * h["oor_m"]), (b - w - dik / 2, regel)])
        if self.web:
            for p, q in zip(rh, rh[1:] + rh[:1]):
                self.dun(K, p, q)
            for s in schuin:
                self.dun(K, s[1], s[2])
                self.dun(K, s[3], s[4])
            return
        K.veeg(rh, self.plat(dik, breed), dicht=True)
        if spijl:
            K.doos((a0 + a1 - dik) / 2, (a0 + a1 + dik) / 2, u + dik, o - dik, -breed / 2, breed / 2, dicht=False)
        for s in schuin:
            K.veeg(s, self.plat(dik, breed))
        hart = H - h["ring_m"][2]
        self.bout(K, (a0 + dik, hart), (1, 0))
        self.bout(K, (a1 - dik, hart), (-1, 0))
        half = 0.017 + (b - 0.313) / 4                                   # tabel op 3200: 34 mm in een vak van 313, 65 mm in een van 375
        self.bout(K, (b / 2, H - h["leuning_m"]), (0, -1))               # schroef door de strip in de leuning
        for a in (b / 2 - half, b / 2 + half):
            for rand, kant in ((o, 1), (u, -1)):
                self.bout(K, (a, rand + kant * dik), (0, kant))
                self.bout(K, (a, rand - kant * dik), (0, -kant))
        for a, kant in ((w + dik, 1), (b - w - dik, -1)):
            for regel, om in ((H - h["regel_m"][0][1], -1), (H - h["regel_m"][1][0], 1)):
                self.bout(K, (a, regel + om * h["oor_bout_m"]), (kant, 0))

    # --- een hele lijn --------------------------------------------------------------------------------------------------

    def lijn(self, naam, l, leuning):
        h, pad = self.h, Pad(l["punten_m"], self.h["hoek_m"])
        vrij = h["kolom_m"]
        kolommen, vakken = [pad.bij(x) for x in l.get("kolom_x_m", [])], list(l["vakken"])
        s0 = vrij if l["begin"] == "kolom" else 0.0
        s1 = pad.eind - (vrij if l["eind"] == "kolom" else 0.0)
        grenzen = [s0] + [q for s in kolommen for q in (s - vrij, s + vrij)] + [s1]
        for i, (a, b) in enumerate(zip(grenzen[::2], grenzen[1::2])):
            begin = l["begin"] if i == 0 else "kolom"
            eind = l["eind"] if 2 * i + 2 == len(grenzen) else "kolom"
            self.stuk(f"{naam}_{'abcde'[i]}", pad, a, b, begin, eind, vakken, leuning)

    def stuk(self, naam, pad, s0, s1, begin, eind, vakken, leuning):
        B, h, H = self.B, self.h, self.H
        Kh = Kader(B, (0, 0, self.z + H), (1, 0, 0), (0, 1, 0), (0, 0, 1))
        B.vorm("hek_" + naam)
        lijn = pad.deel(s0, s1)
        rail(Kh, pad.deel(s0 - h["eindstijl"]["overstek_m"], s1) if begin == "schoor" else lijn, leuning, self.web)
        for o, u in h["regel_m"]:
            if self.web:
                Kh.veeg(lijn, [(-0.02, -u), (0.02, -u), (0.02, -o), (-0.02, -o)], kop0=True, kop1=True)
                continue
            for kant in (-1, 1):
                Kh.veeg(lijn, regelprofiel(kant * h["regel_dwars_m"], kant * h["regel_dik_m"], -u, -o), kop0=True, kop1=True)
        if not self.web:
            for s, kant, soort in ((s0, -1, begin), (s1, 1, eind)):
                if soort == "kolom":
                    self.oren(Kader(B, tuple(self.op_hoogte(pad, s, kant)), tuple(pad.op(s)[1] * kant), (0, 0, 1), tuple(pad.op(s)[1].cross(Vector((0, 0, 1))) * kant)))
        # Stijlen: op de einden, midden in elke bocht en daartussen op gelijke afstand.
        knopen = [s0, *(s for s in pad.hoek_s if s0 < s < s1), s1]
        plek = [s0]
        for a, b in zip(knopen, knopen[1:]):
            n = vakken.pop(0)
            plek += [a + (b - a) * (k + 1) / n for k in range(n)]
        for i, s in enumerate(plek):
            if (i == 0 and begin == "kolom") or (i == len(plek) - 1 and eind == "kolom"):
                continue
            soort = "hek_eindstijl" if i == 0 and begin == "schoor" else "hek_stijl"
            if self.web:
                self.webstijl(Padkader(B, pad, s, self.z))
            else:
                zet(B, f"{DEEL}.{soort}_{naam}_{i:02d}", soort, self.matrix(pad, s))
        for i, (a, b) in enumerate(zip(plek, plek[1:])):
            krom = any(a < q1 and b > q0 for q0, q1 in pad.bocht)
            if self.web or krom:
                self.vak(Padkader(B, pad, a, self.z), b - a, krom)
            else:
                maat = round((b - a) / h["vak_stap_m"]) * h["vak_stap_m"]
                vorm = f"hek_vak_{maat * 1000:.0f}"
                if vorm not in B.vormen:
                    nu = B.v
                    B.vorm(vorm)
                    self.vak(self.los(), maat)
                    B.v = nu
                zet(B, f"{DEEL}.hek_vak_{naam}_{i:02d}", vorm, self.matrix(pad, (a + b - maat) / 2))
        zet(B, f"{DEEL}.hek_{naam}", "hek_" + naam)

    def op_hoogte(self, pad, s, kant):
        """Het hart van de kolom waar het hek op eindigt."""
        m, r = pad.op(s)
        return m.x + r.x * kant * self.h["kolom_m"], m.y + r.y * kant * self.h["kolom_m"], self.z

    def oren(self, K):
        """Gegoten oren aan de kolom: de onderste regel en de leuning zitten eraan vast (3219 DD, 3220 LL). a wijst naar de kolom."""
        d, H = self.h["oor_kolom_m"] / 2, self.H - self.h["leuning_m"]
        laag = [(0.165, 0.050), (0.190, 0.055), (0.193, 0.090), (0.208, 0.118), (0.223, 0.140), (0.223, 0.182), (0.214, 0.191), (0.165, 0.191)]
        hoog = [(0.165, H - 0.145), (0.176, H - 0.105), (0.200, H - 0.060), (0.223, H - 0.035), (0.223, H - 0.0005), (0.165, H - 0.0005)]
        for om in (laag, hoog):
            K.plaat([(-a, b) for a, b in om], -d, d)
        for kant in (-1, 1):
            K.stang((-0.200, 0.158, kant * d), (-0.200, 0.158, kant * (d + 0.008)), 0.010, 6, True)

    def webstijl(self, K):
        w = self.h["stijl_m"] / 2
        K.doos(-w, w, 0.0, self.H - self.h["leuning_m"], -w, w, dicht=False)

    def matrix(self, pad, s):
        m, r = pad.op(s)
        return Matrix.Translation((m.x, m.y, self.z)) @ Matrix.Rotation(math.atan2(r.y, r.x), 4, "Z")


def regelprofiel(c0, dik, u, o):
    """Strip van 8 x 30 mm met een opstaande rand boven en onder, zoals 959-3200 hem tekent: (dwars, hoogte)."""
    r = 0.005
    return [(c0, u), (c0 + dik, u), (c0 + dik, u + r), (c0 + dik * 0.6, u + r), (c0 + dik * 0.6, o - r), (c0 + dik, o - r), (c0 + dik, o), (c0, o)]


def railprofiel(leuning, web):
    hout = leuning["hout_m"]
    if web:
        return [(-0.033, -0.073), (0.033, -0.073), (0.033, -0.012), (0.018, 0.0), (-0.018, 0.0), (-0.033, -0.012)], None
    w, boven, onder = leuning["strip_m"]
    boven = max(boven, hout[-1][1]) + 0.0001                             # de strip ligt verzonken in het hout
    return ([(c, -h) for c, h in hout] + [(-c, -h) for c, h in hout[::-1]],
            [(-w, -onder), (w, -onder), (w, -boven), (-w, -boven)])


def rail(K, lijn, leuning, web):
    """De houten leuning met zijn ijzeren strip, langs een lijn in het platte vlak; K ligt met b dwars en c omhoog."""
    hout, strip = railprofiel(leuning, web)
    K.veeg(lijn, hout, "kozijn", kop0=True, kop1=True)
    if strip:
        K.veeg(lijn, strip, kop0=True, kop1=True)


def rail3d(B, punten, leuning, web, kop0=False):
    """Dezelfde leuning langs een lijn die ook daalt: de doorsnede blijft rechtop en staat haaks op de richting."""
    P = [Vector(p) for p in punten]
    T = [(b - a).normalized() for a, b in zip(P, P[1:])]
    ringen = [[] for _ in range(2)]
    for i, p in enumerate(P):
        t0, t1 = T[max(0, i - 1)], T[min(i, len(T) - 1)]
        t = (t0 + t1).normalized()
        plat = Vector((t.x, t.y, 0))
        if plat.length < 0.2:                          # de krul onderaan: de zijkant houdt de richting van het stuk ervoor
            plat = Vector((T[i - 2].x, T[i - 2].y, 0)) if Vector((T[i - 2].x, T[i - 2].y, 0)).length > 0.2 else laatste
        laatste = plat
        opzij = Vector((-plat.y, plat.x, 0)).normalized()
        op = t.cross(opzij)
        rek = 1 / max(0.5, t.dot(t1))
        for ring, pr in zip(ringen, railprofiel(leuning, web)):
            if pr:
                pr = pr if oppervlak(pr) > 0 else pr[::-1]
                ring.append([p + opzij * c + op * h * rek for c, h in pr])
    for ring, mat in zip(ringen, ("kozijn", "gietijzer")):
        for r0, r1 in zip(ring, ring[1:]):
            for i in range(len(r0)):
                j = (i + 1) % len(r0)
                B.vlak(mat, [r0[i], r0[j], r1[j], r1[i]])
        if ring:
            if kop0:
                B.vlak(mat, ring[0][::-1])
            B.vlak(mat, ring[-1])
