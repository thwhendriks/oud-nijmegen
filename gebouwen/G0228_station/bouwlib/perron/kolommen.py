"""Gietijzeren kolommen onder de overkapping van het hoofdperron, met de afvoerpijpen (C1.5).

Maten: [bouwdeel.kappen.kolom] in gebouw.toml, uit HUA 959-3224-1 scan 09 tot en met 12 en 23. Zeven typen: A en B (B')
onder de lage kap, met een console voor de boogschoor; C (C'), D en E onder de hoge kap. B en C hebben een afvoerpijp naast
zich, E en C' ribben waar het hek van de tunneltrap tegen komt.

Assen van een vorm: x langs het perron, y naar het spoor, z = 0 op peil, hart van de kolom in de oorsprong.
"""
import math

import bmesh
from mathutils import Matrix

from .ligging import Ligging
from .staal import Kader, _normalen, rondje, vereenvoudigd, zet

SCHERP = math.radians(50)      # groter dan de knik in een wulst, kleiner dan die van een band


def bouw(B, D):
    lig = Ligging(D)
    t, lage = lig.kap["kolom"], lig.kap["lage_kap"]
    y_land, y_rij2 = lage["goot_y_m"]
    x0 = lage["rij2_x_m"][0]
    plekken = [(naam, x0 + lage["veld_m"] * i, y_rij2, False, "rij2") for i, naam in enumerate(t["rij2"])]
    plekken += [(naam, x, y_land, True, "eiland") for naam, x in zip(t["eiland"], lage["eiland_x_m"])]
    plekken += [(naam, x, lig.y_rij1, False, "rij1") for naam, x in zip(t["rij1"], lig.spanten)]
    if B.detail < 1:
        for naam, x, y, _, _ in plekken:
            B.paal("gietijzer", x, y, lig.p["perron_hoogte_m"], lig.z(t["kapiteel_op_m"][naam[0]]), 0.12, 6)
        return
    k = Kolom(B, t)
    for soort in ("A", "B", "B'", "C", "C'", "D", "E"):
        B.vorm(f"kolom_{soort}")
        k.kolom(soort)
    for soort, maak in (("pijp_b", k.pijp_b), ("pijp_c", k.pijp_c), ("neut", lambda: k.neut(False)), ("neut_c", lambda: k.neut(True))):
        B.vorm(f"kolom_{soort}")
        maak()
    for naam, x, y, draai, rij in plekken:
        soort = naam.rstrip("0123456789")
        m = Matrix.Translation((x, y, lig.peil))
        if draai:
            m = m @ Matrix.Rotation(math.pi, 4, "Z")
        eigen = f"{rij}_{naam}"
        zet(B, f"perronzijde.kolom_{eigen}", f"kolom_{soort}", m)
        for i, hoek in enumerate({"B": (0, math.pi), "B'": (math.pi,)}.get(soort, ())):
            zet(B, f"perronzijde.pijp_{eigen}_{'ab'[i]}", "kolom_pijp_b", m @ Matrix.Rotation(hoek, 4, "Z"))
        if soort[0] == "C":
            zet(B, f"perronzijde.pijp_{eigen}", "kolom_pijp_c", m)
        if rij == "rij1" and naam not in t["op_dekplaat"]:
            zet(B, f"perronzijde.neut_{eigen}", "kolom_neut_c" if soort[0] == "C" else "kolom_neut", m)
        if B.detail > 1 and not k.web:
            B.kies("perronzijde")
            k.merk(m, naam)
    B.na_objecten.append(_glad)


def _glad(objs):
    """Last de gazen van de kolommen aan elkaar en maakt het draaiwerk glad; de achthoekige plaat blijft kantig."""
    for me in {ob.data for ob in objs.values() if ob.data.name.startswith("kolom_")}:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.00005)
        bm.to_mesh(me)
        bm.free()
        me.shade_smooth()
        me.set_sharp_from_angle(angle=SCHERP)
        for p in me.polygons:
            if p.center.z > 4.4601 and abs(p.normal.z) < 0.9 and me.materials[p.material_index].name == "gietijzer":
                p.use_smooth = False


def profiel(leden, r, h, n=2):
    """Punten (r, h) van een rij leden, zonder het beginpunt. n = stukjes per kwartrond."""
    uit = []
    for soort, hoog, eind in leden:
        if soort == "recht":
            uit.append((eind, h - hoog))
        elif soort == "wulst":                  # de buik steekt uit vanaf de straal waar hij begint
            uit += [(r + (eind - r) * math.sin(math.pi * i / (2 * n)), h - hoog / 2 * (1 - math.cos(math.pi * i / (2 * n)))) for i in range(1, 2 * n + 1)]
            eind = r
        else:
            f = [math.pi / 2 * i / n for i in range(1, n + 1)]
            if soort == "neer":
                uit += [(eind + (r - eind) * math.cos(q), h - hoog * math.sin(q)) for q in f]
            else:
                uit += [(r + (eind - r) * math.sin(q), h - hoog * (1 - math.cos(q))) for q in f]
        r, h = eind, h - hoog
    return uit


class Kolom:
    def __init__(self, B, t):
        self.B, self.t = B, t
        self.web = getattr(B, "web", False)
        self.n = 8 if self.web else 16

    def draai(self, lijn, mat="gietijzer", hart=0.0, n=None, maat=0.016):
        """Draaiwerk om een as op y = hart: (r, h) van boven naar beneden."""
        if self.web:
            lijn = vereenvoudigd(lijn, maat)
        for (r0, h0), (r1, h1) in zip(lijn, lijn[1:]):
            self.B.ring(mat, 0, hart, r1, h1, r0, h0, n or self.n)

    def lijn(self, begin, *delen):
        h, r = begin
        pts = [(r, h)]
        for d in delen:
            pts += profiel(self.t[d], *pts[-1])
        return pts

    def kolom(self, soort):
        t, s = self.t, soort[0]
        lang = s in "AB"
        self._plaat(s)
        # ronde lijst, holte van twee bogen, hals, schacht, sierband, onderschacht en voet
        kop = self.lijn(t["kop_m"], "kop")
        (r0, h0, a), (r1, h1, b) = t["holte_m"]
        raak = math.atan2(h0 - h1, r0 - r1)
        begin = math.atan2(kop[-1][1] - h0, kop[-1][0] - r0)
        kop += [(r0 + a * math.cos(q), h0 + a * math.sin(q)) for q in (begin + (raak - begin) * i / 3 for i in range(1, 3))]
        kop += [(r1 + b * math.cos(q), h1 + b * math.sin(q)) for q in (raak + (math.pi - raak) * i / 4 for i in range(5))]
        maat = "lang" if lang else "kort"
        delen = ["hals", f"schacht_{maat}", "sierband", "onderschacht", f"voet_{maat}"]
        for d in delen:
            if d == "sierband":
                band = kop[-1][1]
            kop += profiel(t[d], *kop[-1])
        if s in "DE":
            kop += [(r, h) for h, r, _ in t["voetplaat_m"][1:]]
        self.draai(kop)
        if s == "C":
            self._ei("gietijzer", t["voetplaat_m"])
        self._bouten(soort, band)
        if lang:
            self._console()
        for hoek in {"E": (0, 180), "C'": (180, 270)}.get(soort, ()):
            self._uit(hoek).plaat([tuple(q) for q in t["rib_m"]] + [(0.14, t["rib_m"][-1][1]), (0.14, t["rib_m"][0][1])], -t["rib_dik_m"] / 2, t["rib_dik_m"] / 2)

    def _uit(self, graden):
        """Kader met a van de kolom af, b omhoog en c dwars."""
        c, s = (round(f(math.radians(graden)), 9) for f in (math.cos, math.sin))
        return Kader(self.B, (0, 0, 0), (c, s, 0), (0, 0, 1), (s, -c, 0))

    def _ringen(self, ringen, mat, dicht=True):
        """Huid over gesloten ringen (x, y, z) van boven naar beneden, tegen de klok in gezien van boven."""
        for r0, r1 in zip(ringen, ringen[1:]):
            n = len(r0)
            for i in range(n):
                j = (i + 1) % n
                self.B.vlak(mat, [r1[i], r1[j], r0[j], r0[i]])

    def _plaat(self, s):
        t = self.t
        x, y, v = t["kapiteel_x_m"][s], t["kapiteel_y_m"], t["kapiteel_vlak_m"]
        acht = [(x, -v), (x, v), (v, y), (-v, y), (-x, v), (-x, -v), (-v, -y), (v, -y)]
        h1, h2, binnen = t["kapiteel_schuin_m"]
        klein = [(p[0] + n[0] * binnen, p[1] + n[1] * binnen) for p, n in zip(acht, _normalen(acht, True))]
        ringen = [[(*p, h) for p in om] for om, h in ((acht, t["kapiteel_op_m"][s]), (acht, h1), (klein, h2))]
        self._ringen(ringen, "gietijzer")
        self.B.vlak("gietijzer", ringen[0])
        self.B.vlak("gietijzer", ringen[-1][::-1])

    def _ei(self, mat, lagen, dicht=True):
        """Plaat om de kolom en de pijp van C: twee cirkels met hun raaklijnen. lagen: hoogte, straal, straal van de pijp."""
        d = self.t["pijp_c_m"][0]
        n1, n2 = (3, 5) if self.web else (7, 13)
        ringen = []
        for h, r1, r2 in lagen:
            a = math.acos((r1 - r2) / d)
            q = math.pi / 2
            om = [(r2 * math.cos(q - a + 2 * a * i / (n1 - 1)), d + r2 * math.sin(q - a + 2 * a * i / (n1 - 1)), h) for i in range(n1)]
            om += [(r1 * math.cos(q + a + 2 * (math.pi - a) * i / (n2 - 1)), r1 * math.sin(q + a + 2 * (math.pi - a) * i / (n2 - 1)), h) for i in range(n2)]
            ringen.append(om)
        self._ringen(ringen, mat)
        self.B.vlak(mat, ringen[0])

    def _bouten(self, soort, band):
        """Bolkopbouten rondom; bij C ligt er een op de as naar het spoor, bij de andere op de lengteas."""
        if self.web:
            return
        onder, r, hoog, rb = self.t["bout_m"]
        weg = {"B": (0, 180), "B'": (180,), "C": (90,), "C'": (90,)}.get(soort, ())
        begin = 90 if soort[0] == "C" else 0
        n = 8
        for i in range(10):
            hoek = (begin + 36 * i) % 360
            if hoek in weg:
                continue
            k = self._uit(hoek)
            h = band - onder
            ring = lambda straal, a: [(a, h + straal * math.sin(2 * math.pi * j / n), straal * math.cos(2 * math.pi * j / n)) for j in range(n)]
            ringen = [ring(r, rb - 0.006), ring(r * 0.95, rb + hoog * 0.35), ring(r * 0.55, rb + hoog)]
            for r0, r1 in zip(ringen, ringen[1:]):
                for j in range(n):
                    q = (j + 1) % n
                    k.vlak([r0[q], r0[j], r1[j], r1[q]])
            k.vlak(ringen[-1][::-1])

    def _console(self):
        op, r = self.t["console_op_m"]
        rij = self.t["console_m"]
        if self.web:
            rij = [rij[i] for i in (0, 4, 7, 8, 13, 17, 20, 27)]
        k = self._uit(90)
        u = [[(0.09, op - h, -w), (r + d, op - h, -w), (r + d, op - h, w), (0.09, op - h, w)] for h, w, d in rij]
        for boven, onder in zip(u, u[1:]):
            for i in range(3):
                k.vlak([onder[i + 1], onder[i], boven[i], boven[i + 1]])
        k.vlak(u[0][::-1])

    def _beugel(self, k, soort, h):
        """Lip aan de kolom met de klemband van de pijp eromheen en een zeskante bout."""
        a0, a1, hart, lip = self.t["beugel_m"][soort]
        half, dik, band, moer, hoog, schuin = self.t["beugel_maat_m"]
        if self.web:
            return k.doos(a0, a1, h - half, h + half, -dik - band, dik + band)
        k.doos(a0, a1, h - half, h + half, -dik, dik)
        for s in (-1, 1):
            c0, c1 = sorted((s * dik, s * (dik + band)))
            k.plaat([(a1, h - half), (a1, h + half), (lip + schuin, h + half), (lip, h + half - schuin), (lip, h - half + schuin), (lip + schuin, h - half)], c0, c1, voor=s > 0, achter=s < 0)
            c0, c1 = sorted((s * (dik + band), s * (dik + band + hoog)))
            zes = [(hart + moer * math.cos(math.pi / 3 * i + math.pi / 6), h + moer * math.sin(math.pi / 3 * i + math.pi / 6)) for i in range(6)]
            k.plaat(zes, c0, c1, voor=s > 0, achter=s < 0)
        k.plaat([(hart + 0.5 * (a - hart), h + 0.5 * (b - h)) for a, b in zes], c1, c1 + 0.006, achter=False)

    def pijp_b(self):
        """Pijp van B in +x: gietijzer tot de sierband, zink tot de goot."""
        t = self.t
        uit, op, r = t["pijp_b_m"]
        B, i0 = self.B, self.B.merk()
        n = 6 if self.web else 12
        self.draai(self.lijn((op, r), "pijp_b"), n=n)
        self.draai(self.lijn(t["zink_b_m"], "zink_b"), "zink", n=n)
        for i in range(i0, len(B.v)):
            mat, pts = B.v[i]
            B.v[i] = (mat, [Matrix.Translation((uit, 0, 0)) @ p for p in pts])
        self._beugel(self._uit(0), "B", op - 0.120)

    def pijp_c(self):
        """Pijp van C aan de kant van het spoor, met de vergaarbak en de pijp uit de goot."""
        t = self.t
        uit, op, r = t["pijp_c_m"]
        n = 6 if self.web else 14
        self.draai(self.lijn((op, r), "pijp_c"), hart=uit, n=n)
        h, r = t["zink_c_m"]
        self.draai(self.lijn((h, r), "zink_c"), "zink", hart=uit, n=n)
        self.B.schijf("zink", 0, uit, r, h - 0.012, n)
        pts = t["goot_c_m"]                    # in een schuin staand vlak: a van de goot naar de vergaarbak
        (x0, y0, _), (x1, y1, _) = pts[0], pts[-1]
        lang = math.hypot(x1 - x0, y1 - y0)
        a = ((x1 - x0) / lang, (y1 - y0) / lang)
        kn = Kader(self.B, (x0, y0, 0), (*a, 0), (0, 0, 1), (a[1], -a[0], 0), "zink")
        kn.veeg([((x - x0) * a[0] + (y - y0) * a[1], z) for x, y, z in pts], rondje((0, 0), t["goot_c_straal_m"], 6 if self.web else 12))
        self._beugel(self._uit(90), "C", op - 0.120)
        k, hart = self._uit(90), t["trompet_h_m"]
        ringen = [[(a, hart - h, -w), (a, hart - h, w), (a, hart + h, w), (a, hart + h, -w)] for a, h, w in t["trompet_m"]]
        for r0, r1 in zip(ringen, ringen[1:]):
            for i in range(4):
                j = (i + 1) % 4
                k.vlak([r0[i], r0[j], r1[j], r1[i]])

    def neut(self, met_pijp):
        lagen = self.t["neut_m"]
        if met_pijp:
            self._ei("hardsteen", lagen)
            return
        n = 10 if self.web else 24
        self.draai([(r, h) for h, r, _ in lagen], "hardsteen", n=n, maat=0.001)
        self.B.schijf("hardsteen", 0, 0, lagen[0][1], lagen[0][0], n)

    def merk(self, plek, naam):
        """Gegoten merk uit het schema, bijvoorbeeld C19 (op het middenperron een nummer), op de dwarsas aan de kant zonder console of pijp."""
        t = self.t
        letter, cijfer, uit = t["merk_hoog_m"]
        begin = -115 if naam.startswith("C'") else -90          # bij C' staat daar een rib
        tekens = [(c, letter if c.isalpha() or c == "'" else cijfer) for c in naam]
        breed = [TEKENS[c][0] * h for c, h in tekens]
        for r, onder in t["merk_lang_m"] if naam[0] in "AB" or naam.isdigit() else t["merk_kort_m"]:
            u = -(sum(breed) + 0.006 * (len(breed) - 1)) / 2
            for (c, h), b in zip(tekens, breed):
                hoek = math.radians(begin) + (u + b / 2) / r
                deel = math.pi / self.n
                vlak = r * math.cos(deel) / math.cos(hoek % (2 * deel) - deel)      # de schacht is een veelhoek
                as_ = plek.to_3x3()
                k = Kader(self.B, plek @ Matrix.Translation((0, 0, onder)).translation, as_ @ _v(-math.sin(hoek), math.cos(hoek)), _v(0, 0, 1), as_ @ _v(math.cos(hoek), math.sin(hoek)))
                for lijn in TEKENS[c][1]:
                    for p, q in zip(lijn, lijn[1:]):
                        k.strip(*(((a - TEKENS[c][0] / 2) * h, e * h) for a, e in (p, q)), 0.15 * h, vlak - 0.003, vlak + uit, koppen=True)
                u += b + 0.006


def _v(x, y, z=0.0):
    from mathutils import Vector
    return Vector((x, y, z))


# Streepletters voor de merken: breedte en lijnen, bij een hoogte van 1
TEKENS = {
    "A": (0.60, [[(0.05, 0), (0.30, 0.97), (0.55, 0)], [(0.15, 0.30), (0.45, 0.30)]]),
    "B": (0.58, [[(0.08, 0.93), (0.08, 0.07), (0.36, 0.07), (0.50, 0.18), (0.50, 0.40), (0.36, 0.52), (0.08, 0.52)], [(0.36, 0.52), (0.46, 0.62), (0.46, 0.82), (0.34, 0.93), (0.08, 0.93)]]),
    "C": (0.58, [[(0.50, 0.72), (0.42, 0.90), (0.20, 0.93), (0.08, 0.75), (0.08, 0.25), (0.20, 0.07), (0.42, 0.10), (0.50, 0.28)]]),
    "D": (0.58, [[(0.08, 0.93), (0.08, 0.07), (0.32, 0.07), (0.50, 0.25), (0.50, 0.75), (0.32, 0.93), (0.08, 0.93)]]),
    "E": (0.52, [[(0.46, 0.93), (0.08, 0.93), (0.08, 0.07), (0.46, 0.07)], [(0.08, 0.52), (0.40, 0.52)]]),
    "'": (0.16, [[(0.10, 1.0), (0.06, 0.78)]]),
    "0": (0.58, [[(0.08, 0.25), (0.08, 0.75), (0.22, 0.93), (0.36, 0.93), (0.50, 0.75), (0.50, 0.25), (0.36, 0.07), (0.22, 0.07), (0.08, 0.25)]]),
    "1": (0.34, [[(0.04, 0.76), (0.24, 0.95), (0.24, 0.0)]]),
    "2": (0.58, [[(0.08, 0.72), (0.18, 0.92), (0.40, 0.92), (0.50, 0.72), (0.46, 0.52), (0.08, 0.07), (0.52, 0.07)]]),
    "3": (0.58, [[(0.08, 0.93), (0.48, 0.93), (0.28, 0.58), (0.44, 0.54), (0.50, 0.34), (0.42, 0.12), (0.22, 0.07), (0.07, 0.20)]]),
    "4": (0.60, [[(0.42, 0.0), (0.42, 0.95), (0.06, 0.28), (0.56, 0.28)]]),
    "5": (0.58, [[(0.48, 0.93), (0.13, 0.93), (0.10, 0.55), (0.32, 0.60), (0.50, 0.42), (0.48, 0.18), (0.30, 0.07), (0.08, 0.14)]]),
    "6": (0.58, [[(0.44, 0.93), (0.20, 0.70), (0.08, 0.38), (0.12, 0.14), (0.30, 0.07), (0.48, 0.18), (0.48, 0.42), (0.30, 0.54), (0.12, 0.44)]]),
    "7": (0.56, [[(0.06, 0.93), (0.50, 0.93), (0.22, 0.0)]]),
    "8": (0.58, [[(0.29, 0.53), (0.12, 0.66), (0.14, 0.86), (0.29, 0.93), (0.44, 0.86), (0.46, 0.66), (0.29, 0.53), (0.08, 0.36), (0.10, 0.14), (0.29, 0.07), (0.48, 0.14), (0.50, 0.36), (0.29, 0.53)]]),
    "9": (0.58, [[(0.46, 0.56), (0.28, 0.46), (0.10, 0.58), (0.10, 0.82), (0.28, 0.93), (0.46, 0.86), (0.50, 0.62), (0.38, 0.30), (0.14, 0.07)]]),
}
