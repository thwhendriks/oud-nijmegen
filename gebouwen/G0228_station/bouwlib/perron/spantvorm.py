"""De meetkunde van het kapspant van de hoge kap: lijnen en punten, zonder Blender.

Bron: HUA 959-3224-1 (bestek 1034, schaal 1:5), scan 05/06 (kapspant), 16/17 (ondergedeelte westzijde) en
18/19 (ondergedeelte oostzijde). Dezelfde lijnen gaan naar het model (hoge_kap.py) en over de scans
(hulp/over_scan.py), zodat de toets op de tekening precies het model toetst.

Assen: s vanaf het hart van de voet naar het midden van de kap, z het peil van de tekening (0 = bovenkant
spoorstaaf). Het spant is links en rechts gelijk vanaf het raakpunt van de binnenflens; alleen de voeten verschillen:
west staat op de kolom van rij 1, oost hangt aan de perrongevel.
"""
import math


def boog(c, r, a0, a1, n):
    """Punten op een cirkel, hoeken vanaf de verticaal (rechtsom positief)."""
    return [(c[0] + r * math.sin(a0 + (a1 - a0) * i / n), c[1] + r * math.cos(a0 + (a1 - a0) * i / n)) for i in range(n + 1)]


def snij_lijn(pts, z):
    """De s van een lijn op hoogte z."""
    for (s0, z0), (s1, z1) in zip(pts, pts[1:]):
        if min(z0, z1) - 1e-9 <= z <= max(z0, z1) + 1e-9 and abs(z1 - z0) > 1e-12:
            return s0 + (s1 - s0) * (z - z0) / (z1 - z0)
    raise ValueError(f"geen snijpunt op z {z}")


class Spantvorm:
    """Alle lijnen van één spant. m: de tabel `spant` van de hoofdkap in gebouw.toml."""

    def __init__(self, m, fijn=1):
        self.m = m
        self.half = m["halve_overspanning_m"]
        self.c = (self.half, m["boog_middelpunt_z_m"])
        self.R = m["boog_straal_as_m"]
        self.h = m["hoogte_m"]
        self.Ru, self.Ri = self.R + self.h / 2, self.R - self.h / 2       # buiten- en binnenflens
        self.a_raak = math.radians(m["raakpunt_graden"])
        self.fijn = fijn
        # verdeling van het vakwerk vanuit het midden: 4 velden, lasplaat 5, 8 velden, lasplaat 3, 5 velden, knieplaat
        v, p = m["veld_rad"], m["lasplaat_rad"]
        n5, n3, nk = m["velden"]
        self.a5 = n5 * v + p / 2                 # hart van knooppunt 5 (en 7)
        self.a3 = self.a5 + p + n3 * v           # hart van knooppunt 3 (en 9)
        self.a_eind = self.a3 + p / 2 + nk * v + m["knieplaat_rad"]      # rand van de knieplaat
        self.velden = ([(k * v, (k + 1) * v) for k in range(n5)]
                       + [(self.a5 + p / 2 + k * v, self.a5 + p / 2 + (k + 1) * v) for k in range(n3)]
                       + [(self.a3 + p / 2 + k * v, self.a3 + p / 2 + (k + 1) * v) for k in range(nk)])
        self.west = Voet(self, m["west"])
        self.oost = Voet(self, m["oost"])

    def op(self, a, r):
        """Punt op hoek a (vanaf het midden naar de voet) en straal r."""
        return (self.c[0] - r * math.sin(a), self.c[1] + r * math.cos(a))

    def pen_hang(self, a):
        """Pen waaraan een hangstang hangt, recht onder het hart van de lasplaat."""
        s, z = self.op(a, self.Ri)
        return (s, z - self.m["hangpen_onder_flens_m"])


class Voet:
    """Eén voet: binnenflens met knie, knieplaat, oor voor de trekstang."""

    def __init__(self, sp, m):
        self.sp, self.m = sp, m
        n = sp.fijn
        r = sp.m["knie_straal_m"]
        onder, knik = m["been_onder_m"], m["been_boven_m"]
        # de knie raakt het been in `knik` en de binnenflens in het raakpunt
        t = math.atan2(knik[0] - onder[0], knik[1] - onder[1])     # helling van het been uit het lood
        self.knie_c = (knik[0] + r * math.cos(t), knik[1] - r * math.sin(t))
        self.raak = sp.op(sp.a_raak, sp.Ri)
        a0 = math.atan2(knik[0] - self.knie_c[0], knik[1] - self.knie_c[1])
        a1 = math.atan2(self.raak[0] - self.knie_c[0], self.raak[1] - self.knie_c[1])
        self.sluitfout = math.hypot(self.raak[0] - self.knie_c[0], self.raak[1] - self.knie_c[1]) - r
        # van onder naar het raakpunt; het laatste punt is het raakpunt zelf
        self.been = [tuple(onder)] + boog(self.knie_c, r, a0, a1, 6 * n)[:-1] + [self.raak]
        # buitenflens: van het begin bij de voet tot de knieplaat
        self.a_begin = math.asin((sp.half - m["flens_begin_s_m"]) / sp.Ru)
        self.begin = sp.op(self.a_begin, sp.Ru)
        self._oor(n)

    def _oor(self, n):
        """Het oor buiten de binnenflens: ronde schijf om de pen, met holle hoeken naar de flens."""
        sp, m = self.sp, self.m
        p, r = sp.m["pen_m"], sp.m["oor_straal_m"]
        rb, ro = sp.m["oor_hol_boven_m"], m["oor_hol_onder_m"]
        zb = m["oor_hol_boven_z_m"]
        cb = (p[0] + r + rb, zb)                    # raakt de staande lijn naast de schijf op hoogte zb
        co = (p[0], p[1] - r - ro)
        flens = self.been[1:] + boog(sp.c, sp.Ri, -sp.a_raak, -sp.a_eind + 0.12, 6)[1:]
        # boven: van de flens een kort staand randje, dan de holle boog, dan recht omlaag naar de zijkant van de schijf
        se = sp.m["oor_eind_s_m"]
        jb = next(j for j in range(len(flens) - 1) if flens[j][0] <= se <= flens[j + 1][0] and flens[j][1] > zb)
        (s0, z0), (s1, z1) = flens[jb], flens[jb + 1]
        sb = (se, z0 + (z1 - z0) * (se - s0) / (s1 - s0))
        kap_b = boog(cb, rb, math.asin((se - cb[0]) / rb), -math.pi / 2, 4 * n)
        # onder: de holle boog eindigt tegen de flens op de hoogte van de doorsnede (scan 16: BB, scan 18: AA)
        zo = m["oor_hol_onder_z_m"]
        eind = math.acos((zo - co[1]) / ro)
        kap_o = boog(co, ro, 0.0, -eind, 6 * n)
        so = (snij_lijn(flens, zo), zo)
        jo = max(j for j, q in enumerate(flens) if q[1] <= zo)
        a0 = math.pi / 2
        schijf = boog(p, r, a0, math.pi, 8 * n)
        self.oor = ([sb] + kap_b + schijf + kap_o[1:] + [so]
                    + flens[jo + 1:jb + 1])


def omtrek_west(sp):
    """Knieplaat met kast boven kolomrij 1 (scan 16/17), rechtsom vanaf linksonder."""
    v, m = sp.west, sp.west.m
    s0, kr = m["rand_s_m"], m["uitkraging"]
    z0 = m["been_onder_m"][1]
    z1 = z0 + kr["hoog_m"]
    r = kr["straal_m"]
    hoek = boog((s0 - r, z1 + r), r, math.pi, math.pi / 2, 4)         # holle hoek naar de uitkraging
    return ([(kr["rand_s_m"], z0), (kr["rand_s_m"], z1)] + hoek
            + [(s0, m["boven_z_m"]), (m["inham_s_m"], m["boven_z_m"]), v.begin] + _bovenrand(sp, v) + _onderrand(sp, v))


def omtrek_oost(sp):
    """Knieplaat tegen de perrongevel (scan 18/19)."""
    v, m = sp.oost, sp.oost.m
    return ([(m["rand_s_m"], m["been_onder_m"][1]), (m["rand_s_m"], m["boven_z_m"]), (m["inham_s_m"], m["boven_z_m"]), v.begin]
            + _bovenrand(sp, v) + _onderrand(sp, v))


def _bovenrand(sp, v):
    n = 3 * sp.fijn
    return [sp.op(v.a_begin + (sp.a_eind - v.a_begin) * i / n, sp.Ru) for i in range(1, n + 1)]


def _onderrand(sp, v):
    n = max(1, sp.fijn)
    boogje = [sp.op(sp.a_eind + (sp.a_raak - sp.a_eind) * i / n, sp.Ri) for i in range(n + 1)] if sp.a_eind < sp.a_raak else [sp.op(sp.a_eind, sp.Ri)]
    been = [q for q in v.been[::-1] if q[1] < boogje[-1][1] - 1e-6]
    return boogje + been
