"""E5. Straatmeubilair: lichtmasten, lantaarns, telefooncel en het wachtlokaal van de M.B.S."""
import math

from ..geo import Stelsel
from ..materialen import effen


def _materialen():
    """Kleuren zijn een keuze (C): alle foto's zijn zwart-wit, alleen de helderheid volgt de foto."""
    import bpy
    if "mbs_wand" not in bpy.data.materials:
        effen("mbs_wand", (0.13, 0.125, 0.105, 1), 0.6, vuil=0.3)
        effen("mbs_dak", (0.15, 0.15, 0.14, 1), 0.7, vuil=0.3)
        effen("mbs_stijl", (0.36, 0.34, 0.28, 1), 0.55, vuil=0.2)
        effen("bord_wit", (0.75, 0.74, 0.69, 1), 0.45, vuil=0.1)
        effen("bord_letter", (0.03, 0.03, 0.035, 1), 0.5)
        effen("bord_vlak", (0.075, 0.073, 0.066, 1), 0.45, vuil=0.2)
        effen("bord_strook", (0.21, 0.20, 0.175, 1), 0.45, vuil=0.2)


def _arm(B, x, y, h, h_lamp, richting, klok):
    """Gebogen arm van 1,24 m met schoor en hanglamp. Vorm uit GN8177 en GN5833."""
    c, s = math.cos(math.radians(richting)), math.sin(math.radians(richting))
    eind = h_lamp + 0.3

    def p(r, z):
        return (x + r * c, y + r * s, z)

    bocht = [p(0.05, eind + 1.0), p(0.1, eind + 0.65), p(0.19, eind + 0.42), p(0.36, eind + 0.19), p(0.7, eind + 0.05), p(1.236, eind)]
    schoor = [p(0.06, eind - 1.2), p(0.13, eind - 0.6), p(0.36, eind + 0.19)]
    for lijn, dik in ((bocht, 0.028), (schoor, 0.024), ([p(0.29, eind - 0.03), p(1.236, eind)], 0.02)):
        for a, b in zip(lijn[:-1], lijn[1:]):
            B.staaf("gietijzer", a, b, dik, 3)
    ex, ey, _ = p(1.236, 0)
    if klok:     # diepe metalen kap, open aan de onderkant
        B.ring("gietijzer", ex, ey, 0.05, eind, 0.05, eind - 0.22, 5)
        B.ring("gietijzer", ex, ey, 0.05, eind - 0.22, 0.19, eind - 0.55, 8)
        B.ring("lamp", ex, ey, 0.19, eind - 0.55, 0, eind - 0.5, 8)
    else:        # ondiepe kap met een glazen bol eronder
        B.ring("gietijzer", ex, ey, 0.03, eind, 0.07, eind - 0.14, 5)
        B.ring("gietijzer", ex, ey, 0.07, eind - 0.14, 0.18, eind - 0.25, 8)
        B.ring("lamp", ex, ey, 0.17, eind - 0.25, 0.12, eind - 0.42, 8)
        B.ring("lamp", ex, ey, 0.12, eind - 0.42, 0, eind - 0.46, 8)


def lantaarn(B, x, y, h=13.0, h_lamp=10.9, armen=(90, 210, 330), klok=False):
    """Witte buismast op een donkere voet. Drie armen: de hoge lichtmast. Eén arm: de slankere lantaarn."""
    zwaar = len(armen) > 1
    rv, hv, r0 = (0.31, 1.5, 0.1) if zwaar else (0.17, 1.2, 0.08)
    seg = 6 if zwaar else 8
    B.ring("gietijzer", x, y, rv, 0, rv, hv, seg)
    B.ring("gietijzer", x, y, rv, hv, r0 + 0.02, hv + (0.2 if zwaar else 0.06), seg)
    z = [hv, 0.46 * h, 0.72 * h, h - 0.55]      # de buis versmalt in stappen
    for k in range(3):
        r = r0 * (1 - 0.18 * k)
        B.paal("paal_wit", x, y, z[k], z[k + 1], r, 8)
        B.ring("paal_wit", x, y, r, z[k + 1], r * 0.8, z[k + 1] + 0.05, 8)
    B.paal("gietijzer", x, y, h - 0.55, h - 0.24, 0.07, 6)
    bol = [(0.06, h - 0.27), (0.14, h - 0.19), (0.14, h - 0.09), (0.07, h - 0.01), (0, h)]
    for (r1, z1), (r2, z2) in zip(bol[:-1], bol[1:]):
        B.ring("gietijzer", x, y, r1, z1, r2, z2, 8)
    for richting in armen:
        _arm(B, x, y, h, h_lamp, richting, klok)


def telefooncel(B, m):
    """Vierkante cel: een open raam van staal, zonder de heldere ruiten. Verdeling uit GN8177."""
    x, y, a, h = m["x_m"], m["y_m"], m["zijde_m"] / 2, m["hoogte_m"]
    B.doos("trottoirband", x - a, y - a, 0, x + a, y + a, 0.2)
    B.doos("bord_wit", x - a - 0.03, y - a - 0.03, h - 0.12, x + a + 0.03, y + a + 0.03, h)
    band = h - 0.4
    regels = [0.33 * h, 0.5 * h, 0.665 * h, band]
    for k in range(4):
        hoek = k * math.pi / 2
        st = Stelsel((x, y, 0), (math.cos(hoek), math.sin(hoek), 0))
        B.sdoos(st, "paal_wit", -a, -a + 0.05, 0.2, h - 0.12, a - 0.05, a, rug=True)
        B.sdoos(st, "paal_wit", -a + 0.05, a - 0.05, 0.2, 0.42, a - 0.04, a - 0.01, rug=True)
        B.sdoos(st, "mbs_wand", -a + 0.05, a - 0.05, band, h - 0.12, a - 0.04, a - 0.01, rug=True)
        for z in regels:
            B.sdoos(st, "paal_wit", -a + 0.05, a - 0.05, z - 0.02, z + 0.02, a - 0.04, a - 0.005, rug=True)
    # toestel en aanwijzingen aan de binnenkant (C)
    B.doos("gietijzer", x + a - 0.22, y - 0.17, 1.15, x + a - 0.06, y + 0.17, 1.6)
    B.doos("bord_wit", x + a - 0.09, y - 0.2, 1.65, x + a - 0.06, y + 0.2, 1.95)


def bordpaal(B, m, stoep):
    """Lage paal met een bord in een lijst. Voet van gietijzer met kragen, naar GN5835. Hoogten boven het trottoir."""
    x, y, h0, h1 = m["x_m"], m["y_m"], m["bord_onder_m"], m["bord_boven_m"]
    B.paal("gietijzer", x, y, 0, stoep + 0.17, 0.09, 8)
    profiel = [(0.09, 0.17), (0.073, 0.18), (0.073, 0.86), (0.086, 0.87), (0.086, 0.89), (0.073, 0.90), (0.073, 0.94), (0.106, 0.97),
               (0.106, 0.99), (0.05, 1.04), (0.06, 1.07), (0.06, 1.17), (0.05, 1.19), (0.05, 1.25), (0.062, 1.26), (0.062, 1.28), (0.04, 1.29)]
    for (r0, z0), (r1, z1) in zip(profiel[:-1], profiel[1:]):
        B.ring("gietijzer", x, y, r0, stoep + z0, r1, stoep + z1, 8)
    B.paal("gietijzer", x, y, stoep + 1.29, stoep + h0, 0.04, 8)
    b, d, lijst = m["bord_breedte_m"] / 2, m["bord_dikte_m"] / 2, 0.035
    for k in (0, 180):                # beide kanten gelijk; alleen de pleinkant is op de foto's te zien
        hoek = math.radians(m["bord_richting_graden"] + k)
        st = Stelsel((x, y, stoep), (math.cos(hoek), math.sin(hoek), 0))
        if k == 0:
            B.sdoos(st, "gietijzer", -b, b, h0, h1, -d, d, rug=True)
        u, z0, z1 = b - lijst, h0 + lijst, h1 - lijst
        zm = z0 + 0.45 * (z1 - z0)    # het bovenste deel is lichter; wat erop stond is niet te lezen
        for mat, a, c in (("bord_vlak", z0, zm), ("bord_strook", zm, z1)):
            B.vlak(mat, [st.p(-u, a, d + 0.003), st.p(u, a, d + 0.003), st.p(u, c, d + 0.003), st.p(-u, c, d + 0.003)])


# Letters als lijnen op een raster van 1 bij 1, voor het bord op het dak.
LETTERS = {
    "M": [[(0, 0), (0, 1), (0.5, 0.35), (1, 1), (1, 0)]],
    "B": [[(0, 0), (0, 1), (0.7, 1), (0.9, 0.85), (0.9, 0.65), (0.7, 0.52), (0, 0.52)], [(0.7, 0.52), (1, 0.38), (1, 0.15), (0.75, 0), (0, 0)]],
    "S": [[(0.95, 0.85), (0.7, 1), (0.25, 1), (0.02, 0.8), (0.2, 0.57), (0.8, 0.45), (1, 0.22), (0.75, 0), (0.25, 0), (0, 0.15)]],
}


def _letter(B, st, teken, u, z, b, h, dik, d):
    for lijn in LETTERS[teken]:
        for i, ((a0, a1), (b0, b1)) in enumerate(zip(lijn[:-1], lijn[1:])):
            e = d + 0.002 * (i % 2)      # buren liggen niet in hetzelfde vlak
            p, q = (u + a0 * b, z + a1 * h), (u + b0 * b, z + b1 * h)
            lang = math.hypot(q[0] - p[0], q[1] - p[1])
            eu, ez = (q[0] - p[0]) / lang * dik / 2, (q[1] - p[1]) / lang * dik / 2
            B.vlak("bord_letter", [st.p(p[0] - eu + ez, p[1] - ez - eu, e), st.p(q[0] + eu + ez, q[1] + ez - eu, e),
                                   st.p(q[0] + eu - ez, q[1] + ez + eu, e), st.p(p[0] - eu - ez, p[1] - ez + eu, e)])


def _hokwand(B, st, u0, u1, stijlen, vakken, zo):
    """Houten wand: plint, een rij vakken, bovenlichten en lichte stijlen. vakken: w = wit bord, h = hout, g = glas."""
    def v(mat, a, b, z0, z1, d):
        B.vlak(mat, [st.p(a, z0, d), st.p(b, z0, d), st.p(b, z1, d), st.p(a, z1, d)])

    v("mbs_wand", u0, u1, 0, 0.95, 0)
    v("glas", u0, u1, 2.12, zo, -0.03)
    for k, (a, b) in enumerate(zip(stijlen[:-1], stijlen[1:])):
        v({"w": "bord_wit", "h": "mbs_wand", "g": "glas"}[vakken[k]], a, b, 0.95, 2.12, -0.03)
    for z0, z1 in ((0.9, 1.0), (2.08, 2.16)):
        B.sdoos(st, "mbs_stijl", u0, u1, z0, z1, -0.03, 0.03)
    for u in stijlen:
        B.sdoos(st, "mbs_stijl", max(u0, u - 0.045), min(u1, u + 0.045), 0, zo, -0.03, 0.02)


def wachtlokaal(B, m):
    """Houten wachtlokaal van de Maas-Buurtspoorweg in het zuidplantsoen (HUA 809779, F97122)."""
    x0, x1, y0, y1 = m["x_west_m"], m["x_oost_m"], m["y_zuid_m"], m["y_noord_m"]
    zg, zn, over = m["hoogte_goot_m"], m["hoogte_nok_m"], m["overstek_m"]
    nok, ys, yn = (x0 + x1) / 2, m["y_dak_zuid_m"], y1 + 0.6
    lx, ly = x1 - x0, y1 - y0
    west, oost = Stelsel((x0, y1, 0), (-1, 0, 0)), Stelsel((x1, y0, 0), (1, 0, 0))
    zuid, noord = Stelsel((x0, y0, 0), (0, -1, 0)), Stelsel((x1, y1, 0), (0, 1, 0))
    _hokwand(B, west, 0, ly, [0, 0.8, 1.5, 2.25, ly], "hwwh", zg)
    _hokwand(B, oost, 0, ly, [0, ly / 2, ly], "gg", zg)
    _hokwand(B, zuid, 0, lx, [0, 1.2, 2.3, 3.1, lx], "gggg", zg)
    _hokwand(B, noord, 0, lx, [0, lx / 2, lx], "hh", zg)
    # uitgebouwd loket onder de luifel
    lu, lb, ld = m["loket_x_m"] - x0, m["loket_breedte_m"], y0 - m["loket_y_m"]
    lok = Stelsel((x0, m["loket_y_m"], 0), (0, -1, 0))
    _hokwand(B, lok, lu, lu + lb, [lu, lu + lb], "w", zg)
    _hokwand(B, Stelsel((x0 + lu, y0, 0), (-1, 0, 0)), 0, ld, [0, ld], "g", zg)
    _hokwand(B, Stelsel((x0 + lu + lb, y0 - ld, 0), (1, 0, 0)), 0, ld, [0, ld], "g", zg)
    B.doos("mbs_stijl", x1 - 0.75, ys + 0.12, 0, x1 - 0.66, ys + 0.21, zg + 0.2)
    # licht hellend zadeldak met de nok haaks op de gevel van het station
    dik = 0.09
    for kant in (-1, 1):
        xg = nok + kant * (lx / 2 + over)
        a, b, c, d = (xg, ys, zg), (xg, yn, zg), (nok, yn, zn), (nok, ys, zn)
        boven = [a, b, c, d] if kant < 0 else [d, c, b, a]
        B.vlak("mbs_dak", boven[::-1])
        B.vlak("mbs_wand", [(p[0], p[1], p[2] - dik) for p in boven])
        rand = [(p, q) for p, q in zip(boven, boven[1:] + boven[:1]) if not (p[0] == nok and q[0] == nok)]
        for p, q in rand:
            B.vlak("mbs_stijl", [p, q, (q[0], q[1], q[2] - dik), (p[0], p[1], p[2] - dik)])
    zt = zn - dik
    for y, om in ((y0, 1), (y1, -1)):       # topgevels boven de wanden
        B.vlak("mbs_wand", [(x0, y, zg - 0.05), (x1, y, zg - 0.05), (nok, y, zt)][::om])
    # kachelpijp door het westelijke dakvlak
    px, py = m["kachelpijp_m"]
    zp = zg + (px - x0 + over) / (lx / 2 + over) * (zn - zg)
    B.paal("gietijzer", px, py, zp - 0.1, zp + 1.0, 0.07, 6)
    B.paal("gietijzer", px, py, zp + 1.0, zp + 1.25, 0.1, 6)
    B.schijf("gietijzer", px, py, 0.1, zp + 1.25, 6)
    # wit bord op de nok, met de letters naar de straat
    n0, n1 = 0.0, yn - ys - 0.45
    z0, z1 = zn - 0.02, m["hoogte_bord_m"]
    nokw, noko = Stelsel((nok - 0.03, yn - 0.2, 0), (-1, 0, 0)), Stelsel((nok + 0.03, yn - 0.2 - n1, 0), (1, 0, 0))
    vorm = [(n0, z0), (n1, z0), (n1, z0 + 0.5), (n1 - 0.4, z1), (n0 + 0.4, z1), (n0, z0 + 0.5)]
    B.vlak("bord_wit", [nokw.p(u, z) for u, z in vorm])
    B.vlak("bord_wit", [noko.p(u, z) for u, z in vorm])
    for (ua, za), (ub, zb) in zip(vorm, vorm[1:] + vorm[:1]):
        B.vlak("bord_wit", [nokw.p(ub, zb), nokw.p(ua, za), nokw.p(ua, za, -0.06), nokw.p(ub, zb, -0.06)])
    for k, teken in enumerate("MBS"):
        u = 1.0 + k * 1.05
        _letter(B, nokw, teken, u, z0 + 0.25, 0.48, 0.58, 0.07, 0.006)
        B.vlak("bord_letter", [nokw.p(u + a, z0 + b, 0.006) for a, b in ((0.66, 0.23), (0.74, 0.23), (0.74, 0.31), (0.66, 0.31))])
    # bord met de dienstregeling aan de topgevel
    gb = Stelsel((nok, ys - 0.03, 0), (0, -1, 0))
    b, zb0, zb1 = m["gevelbord_breedte_m"] / 2, m["gevelbord_onder_m"], m["gevelbord_boven_m"]
    B.sdoos(gb, "mbs_stijl", -b, b, zb0, zb1, -0.05, 0, rug=True)
    zm = zb1 - 0.42 * (zb1 - zb0)
    B.vlak("bord_wit", [gb.p(-b, zm, 0.005), gb.p(b, zm, 0.005), gb.p(b, zb1, 0.005), gb.p(-b, zb1, 0.005)])
    for k in range(3):
        u = -b + 0.05 + k * 2 * b / 3
        B.vlak("mbs_wand", [gb.p(u, zb0 + 0.05, 0.005), gb.p(u + 2 * b / 3 - 0.1, zb0 + 0.05, 0.005), gb.p(u + 2 * b / 3 - 0.1, zm - 0.05, 0.005), gb.p(u, zm - 0.05, 0.005)])


def bouw_straatmeubilair(B, o):
    _materialen()
    for l in o["lantaarns"]:
        lantaarn(B, *l)
    m = o["straatmeubilair"]
    for _, x, y in m["lichtmasten"]:
        lantaarn(B, x, y, klok=True)
    for _, x, y, h, h_lamp, richting in m["straatlantaarns"]:
        lantaarn(B, x, y, h, h_lamp, (richting,))
    telefooncel(B, m["telefooncel"])
    wachtlokaal(B, m["wachtlokaal_mbs"])
    bordpaal(B, m["bordpaal"], o["plein_voorplein"]["hoogte_m"])
    for _, x, y, h in m["palen"]:
        B.paal("mast", x, y, 0, h, 0.11, 8, r1=0.08)
        B.schijf("mast", x, y, 0.08, h, 8)
