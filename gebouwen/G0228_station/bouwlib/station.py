"""De opbouw van het stationsgebouw uit de bouwdelen in gebouw.toml.

Elke functie bouwt één bouwdeel. De hoofdmaten komen uit gebouw.toml; wat hier
als getal staat is stijlinvulling (profielen, blokhoogten) zonder eigen bron.
"""
import math
from .topgevel import risalietgevel
from .geo import (Stelsel, Z, gevel, speklagen, hoekblokken, kroonlijst, schilddak, zadeldak_y, zadeldak_x,
                  nokkam, pinakel, dakkapel, toren)

VOOR = (0, -1, 0)
ACHTER = (0, 1, 0)
LINKS = (-1, 0, 0)
RECHTS = (1, 0, 0)
PLINT = (0.0, 1.0, 0.06, "hardsteen")


def schoorsteen(B, x, y, z0, z1, b=0.75, d=0.6):
    B.doos("baksteen", x - b / 2, y - d / 2, z0, x + b / 2, y + d / 2, z1)
    if B.detail >= 1:
        z = z0 + 0.5
        while z < z1 - 0.3:
            B.doos("natuursteen", x - b / 2 - 0.02, y - d / 2 - 0.02, z, x + b / 2 + 0.02, y + d / 2 + 0.02, z + 0.14)
            z += 0.5
        B.doos("natuursteen", x - b / 2 - 0.08, y - d / 2 - 0.08, z1, x + b / 2 + 0.08, y + d / 2 + 0.08, z1 + 0.15)
        B.doos("roet", x - b / 4, y - d / 4, z1 + 0.15, x + b / 4, y + d / 4, z1 + 0.45)


def topgevel(B, st, uc, breedte, z_voet, z_top, raam=None, banden=(), mat="baksteen", top_breedte=0.5, trappen=True, extra=(), trap_h=0.55):
    """Topgevel boven de gootlijst met trapsgewijze dekstenen. Geeft niets terug."""
    u0, u1 = uc - breedte / 2, uc + breedte / 2
    i0 = B.merk()
    ops = list(extra)
    if raam:
        ops.append(raam)
    gevel(B, st, mat, u0, u1, z_voet, z_top, ops, banden)
    hb = top_breedte / 2
    dz = z_top - z_voet
    dx = breedte / 2 - hb
    # rechter- en linkerschuinte
    B.knip(i0, st.p(u1, z_voet), st.u * dz + Z * dx)
    B.knip(i0, st.p(u0, z_voet), st.u * (-dz) + Z * dx)
    if B.detail >= 1 and trappen:
        n = max(3, int(dz / trap_h))
        for k in range(n):
            f0, f1 = k / n, (k + 1) / n
            for s in (-1, 1):
                ua = uc + s * (breedte / 2 - dx * f0)
                ub = uc + s * (breedte / 2 - dx * f1)
                lo, hi = sorted((ua, ub))
                B.sdoos(st, "natuursteen", lo - 0.05, hi + 0.05, z_voet + dz * f0, z_voet + dz * f1 + 0.12, -0.3, 0.06, rug=True)
    else:
        B.sdoos(st, mat, u0, u1, z_voet, z_voet + 0.01, -0.3, 0)


def knip_buiten(B, i0, vlakken):
    """Houdt van de vlakken vanaf i0 alleen wat buiten een convex volume ligt.
    vlakken: [(punt, normaal naar buiten), ...]; het volume is alles wat binnen al die vlakken ligt."""
    from mathutils import Vector
    bron = B.v[i0:]
    del B.v[i0:]
    for k, (p, n) in enumerate(vlakken):
        j0 = B.merk()
        B.v.extend((m, list(q)) for m, q in bron)
        B.knip(j0, p, -Vector(n))
        for (p2, n2) in vlakken[:k]:
            B.knip(j0, p2, n2)


# ------------------------------------------------------------ middenbouw

def middenbouw(B, D):
    m, r, t = D["middenbouw"], D["middenrisaliet"], D["traptoren"]
    xl, xr, dp = m["x_links_m"], m["x_rechts_m"], m["diepte_m"]
    vl, zg, zn = m["hoogte_vloer_m"], m["hoogte_goot_m"], m["hoogte_nok_m"]
    rl, rr, rv = r["x_links_m"], r["x_rechts_m"], r["voorsprong_m"]
    zr, zt = r["hoogte_lijst_m"], r["hoogte_top_m"]
    znr = r.get("hoogte_dwarsnok_m", zt - 0.35)
    zl = D["luifel"]["hoogte_muur_m"]
    ach = r.get("achter", {})

    B.kies("middenbouw")
    st = Stelsel((0, 0, 0), VOOR)
    banden = [PLINT] + speklagen(1.35, zl - 0.3) + speklagen(m["raam_dorpel_m"] - 0.16, zg - 0.95)
    zdeur = vl + m["deur_hoogte_m"]

    def ops_zij(assen, kant):
        o = []
        for a in assen:
            o.append(dict(u=a, b=m["raam_breedte_m"], z0=m["raam_dorpel_m"], z1=m["raam_geboorte_m"], boog=m["raam_boog_m"], glas="glas_lood", delen=2,
                          kalf=[m["raam_geboorte_m"], (m["raam_dorpel_m"] + m["raam_geboorte_m"]) / 2]))
        for (a, soort) in m["begane_grond_voor"]:
            if (a < 0) != (kant < 0):
                continue
            if soort == "deur":
                o.append(dict(u=a, b=m["deur_breedte_m"], z0=vl, z1=m["bovenlicht_top_m"], soort="deur", glas="glas_lood", delen=2, deur_h=m["deur_hoogte_m"], kalf=[zdeur + 0.12]))
            else:
                o.append(dict(u=a, b=m["bg_raam_breedte_m"], z0=m["bg_raam_dorpel_m"], z1=m["bovenlicht_top_m"], glas="glas_lood", delen=2, kalf=[zdeur + 0.12]))
        return o

    gevel(B, st, "baksteen", xl, rl, 0, zg, ops_zij(m["raamassen_links_m"], -1), banden)
    gevel(B, st, "baksteen", rr, xr, 0, zg, ops_zij(m["raamassen_rechts_m"], 1), banden)
    kroonlijst(B, st, xl, rl, zg)
    kroonlijst(B, st, rr, xr, zg)
    hoekblokken(B, st, xl, xl + 0.75, 1.0, zg - 0.85, d=0.1)

    # zijgevels: beneden de scheidingsmuur met de vleugel, erboven de vrije kopgevel
    sl = Stelsel((xl, dp, 0), LINKS)   # u = -y, van achter naar voren
    gevel(B, sl, "baksteen", 0, dp, 0, zg, [], banden)
    kroonlijst(B, sl, 0, dp, zg)
    sr_ = Stelsel((xr, 0, 0), RECHTS)
    gevel(B, sr_, "baksteen", 0, dp, 0, zg, [], banden)
    kroonlijst(B, sr_, 0, dp, zg)

    # hoofddak: steil, met een plat erboven. Wat onder het dwarsdak van het risaliet valt wordt weggeknipt.
    i_dak = B.merk()
    (ins, insz), znok = schilddak(B, "lei", xl - 0.3, xr + 0.3, -0.3, dp + 0.3, zg, m["dakhelling_graden"], zn, helling_zij=m["dakhelling_zij_graden"])
    hw = (rr - rl) / 2 + 0.2            # halve breedte van het dwarsdak bij de goot
    h_dw = znr - zr
    xm = (rl + rr) / 2
    knip_buiten(B, i_dak, [((rl, 0, 0), (-1, 0, 0)), ((rr, 0, 0), (1, 0, 0)),
                           ((rl - 0.2, 0, zr), (-h_dw, 0, hw)), ((rr + 0.2, 0, zr), (h_dw, 0, hw))])
    xv = hw * (1 - (znok - zr) / h_dw)   # waar het dwarsdak door het plat van het hoofddak steekt
    nokkam(B, (xl - 0.3 + insz, -0.3 + ins, znok), (xm - xv, -0.3 + ins, znok))
    nokkam(B, (xm + xv, -0.3 + ins, znok), (xr + 0.3 - insz, -0.3 + ins, znok))
    if B.detail >= 1:
        t_ = math.tan(math.radians(m["dakhelling_graden"]))
        zk = zg + 1.0
        yk = -0.3 + (zk - zg) / t_
        for xk in m["dakkapellen_x_m"]:
            dakkapel(B, xk, yk, zk, VOOR)
        for (x, y, z0, z1) in m["schoorstenen"]:
            schoorsteen(B, x, y, z0, z1)
        # dakkapellen met puntdak op de zijschilden (doorsnede GH)
        tz = math.tan(math.radians(m["dakhelling_zij_graden"]))
        zkz = zg + 1.3
        for yk_ in m.get("zijdakkapellen_y_m", []):
            dakkapel(B, xl - 0.3 + (zkz - zg) / tz, yk_, zkz, LINKS, b=1.7, h=1.7, diep=2.2)
            dakkapel(B, xr + 0.3 - (zkz - zg) / tz, yk_, zkz, RECHTS, b=1.7, h=1.7, diep=2.2)
        for x in (xl - 0.3 + insz, xr + 0.3 - insz):
            pinakel(B, x, -0.3 + ins, znok, 0.18, 1.1, "gietijzer", bol=False)

    # bordessen: één voor het risaliet en één voor elke zij-ingang
    if B.detail >= 1:
        n = m["treden"]

        def bordes(x0, x1, y_muur, diep):
            yt = y_muur - diep
            B.doos("hardsteen", x0, y_muur, 0, x1, yt, vl)
            for k in range(1, n):
                B.doos("hardsteen", x0 - 0.32 * k, y_muur, 0, x1 + 0.32 * k, yt - 0.32 * k, vl - (vl / n) * k)

        bordes(rl - 0.3, rr + 0.3, -rv, m["stoep_diepte_m"] - rv)
        for (x0, x1) in m.get("zijstoepen_x_m", []):
            bordes(x0, x1, 0, m.get("zijstoep_diepte_m", 1.6))

    # ---- risaliet met topgevel
    B.kies("middenrisaliet")
    sr = Stelsel((0, -rv, 0), VOOR)
    band_r = [PLINT] + speklagen(1.35, zl - 0.3) + speklagen(r["raam_dorpel_m"] + 0.1, zr - 0.95)
    band_voor = [PLINT] + speklagen(1.35, zl - 0.3) + speklagen(r["raam_dorpel_m"] + 0.1, r["waterlijst_m"] - 0.3)
    risalietgevel(B, sr, r, vl, m["deur_hoogte_m"], band_voor, zl)
    # zijwanden van het uitspringende deel, elk met een hoog venster
    zj = r.get("zijraam")
    ops = [dict(u=rv / 2, b=zj["breedte_m"], z0=zj["dorpel_m"], z1=zj["geboorte_m"], boog=zj["boog_m"], glas="glas_lood", delen=1)] if zj else []
    for s2 in (Stelsel((rl, 0, 0), LINKS), Stelsel((rr, -rv, 0), RECHTS)):
        gevel(B, s2, "baksteen", 0, rv, 0, zr, ops, band_r)
        kroonlijst(B, s2, 0, rv, zr, hoogte=0.9)
    # dwarsdak van de topgevel aan het plein tot die aan het perron. Wat binnen het hoofddak valt wordt weggeknipt.
    i_dw = B.merk()
    ya = dp + ach.get("voorsprong_m", 0.0)
    B.vlak("baksteen", [(rl, ya, zg), (rl, 0, zg), (rl, 0, zr), (rl, ya, zr)])
    B.vlak("baksteen", [(rr, 0, zg), (rr, ya, zg), (rr, ya, zr), (rr, 0, zr)])
    B.vlak("lei", [(rl - 0.2, ya, zr), (rl - 0.2, -rv, zr), (xm, -rv, znr), (xm, ya, znr)])
    B.vlak("lei", [(rr + 0.2, -rv, zr), (rr + 0.2, ya, zr), (xm, ya, znr), (xm, -rv, znr)])
    t_ = math.tan(math.radians(m["dakhelling_graden"]))
    knip_buiten(B, i_dw, [((0, -0.3, zg), (0, -t_, 1)), ((0, dp + 0.3, zg), (0, t_, 1)), ((0, 0, znok), (0, 0, 1))])
    nokkam(B, (xm, -rv + 0.4, znr), (xm, ya - 0.4, znr))

    # ---- traptoren
    B.kies("traptoren")
    toren(B, t["x_m"], t["y_m"], t["straal_m"], t["hoogte_kraag_m"], t["hoogte_goot_m"], t["hoogte_spits_m"], t["hoogte_top_m"], r_boven=t["straal_boven_m"])


def luifel(B, D):
    l, m, r = D["luifel"], D["middenbouw"], D["middenrisaliet"]
    xl = m["x_links_m"]
    xr = D["traptoren"]["x_m"] - D["traptoren"]["straal_m"]
    zw, zr_, p, pm = l["hoogte_muur_m"], l["hoogte_rand_m"], l["uitsteek_m"], l["uitsteek_midden_m"]
    pz = l.get("uitsteek_zij_midden_m", pm)
    ml, mr = l["midden_x_links_m"], l["midden_x_rechts_m"]
    rv = r["voorsprong_m"]
    B.kies("luifel")

    def rand(p0, p1):
        (x0, y0), (x1, y1) = p0, p1
        B.vlak("luifelrand", [(x0, y0, zr_ - 0.3), (x1, y1, zr_ - 0.3), (x1, y1, zr_ + 0.04), (x0, y0, zr_ + 0.04)])
        B.vlak("luifelrand", [(x1, y1, zr_ - 0.3), (x0, y0, zr_ - 0.3), (x0, y0, zr_ + 0.04), (x1, y1, zr_ + 0.04)])

    def afdak(x0, x1, uit, open_links, open_rechts):
        yf = -uit
        B.vlak("luifeldak", [(x0, yf, zr_), (x1, yf, zr_), (x1, 0, zw), (x0, 0, zw)])
        B.vlak("luifelhout", [(x0, yf, zr_ - 0.05), (x0, 0, zw - 0.05), (x1, 0, zw - 0.05), (x1, yf, zr_ - 0.05)])
        if open_links:
            B.vlak("luifelhout", [(x0, yf, zr_), (x0, 0, zw), (x0, 0, zr_)])
            rand((x0, 0), (x0, yf))
        if open_rechts:
            B.vlak("luifelhout", [(x1, 0, zr_), (x1, 0, zw), (x1, yf, zr_)])
            rand((x1, yf), (x1, 0))
        rand((x0, yf), (x1, yf))
        return yf

    # zijstukken tegen de voorgevel, tot aan de zijwand van het risaliet
    yf_z = afdak(xl, ml, p, True, False)
    afdak(mr, xr, p, False, True)
    # middenstuk om het risaliet: voorschild met twee zijschilden
    yw, yf_m = -rv, -rv - pm
    a, b = ml - pz, mr + pz
    B.vlak("luifeldak", [(a, yf_m, zr_), (b, yf_m, zr_), (mr, yw, zw), (ml, yw, zw)])
    B.vlak("luifeldak", [(a, yf_z, zr_), (a, yf_m, zr_), (ml, yw, zw)])
    B.vlak("luifeldak", [(b, yf_m, zr_), (b, yf_z, zr_), (mr, yw, zw)])
    B.vlak("luifelhout", [(a, yf_m, zr_ - 0.05), (ml, yw, zw - 0.05), (mr, yw, zw - 0.05), (b, yf_m, zr_ - 0.05)])
    rand((a, yf_m), (b, yf_m))
    rand((a, yf_z), (a, yf_m))
    rand((b, yf_m), (b, yf_z))
    if B.detail >= 1:
        # gietijzeren kolommen met schoren
        def kolommen(x0, x1, yf, n):
            for k in range(n):
                x = x0 + 0.25 + (x1 - x0 - 0.5) * k / max(1, n - 1)
                B.paal("gietijzer", x, yf + 0.25, 0, zr_ - 0.1, 0.075, 8)
                B.paal("gietijzer", x, yf + 0.25, 0, 0.5, 0.13, 8)
                if B.detail >= 2:
                    for dx in (-0.7, 0.7):
                        B.staaf("gietijzer", (x, yf + 0.25, zr_ - 0.9), (x + dx, yf + 0.25, zr_ - 0.12), 0.03)
                    B.staaf("gietijzer", (x, yf + 0.25, zr_ - 1.0), (x, yf + 1.3, zr_ + 0.3), 0.03)
        kolommen(xl, a - 0.6, yf_z, l["kolommen_zij"])
        kolommen(b + 0.6, xr, yf_z, l["kolommen_zij"])
        kolommen(a, b, yf_m, l["kolommen_midden"])
        # klok op het middenstuk
        zk, rk = l["klok_hoogte_m"], l["klok_straal_m"]
        hell = (zw - zr_) / pm
        yk = yf_m + (zk - rk - 0.1 - zr_) / hell
        seg = 20
        st = Stelsel((0, yk, 0), VOOR)
        B.sdoos(st, "luifelhout", -rk - 0.18, rk + 0.18, zk - rk - 0.25, zk + rk + 0.18, -0.9, 0, rug=True)
        B.vlak("gietijzer", [st.p((rk + 0.12) * math.cos(2 * math.pi * k / seg), zk + (rk + 0.12) * math.sin(2 * math.pi * k / seg), 0.03) for k in range(seg)])
        B.vlak("wijzerplaat_wit", [st.p(rk * math.cos(2 * math.pi * k / seg), zk + rk * math.sin(2 * math.pi * k / seg), 0.05) for k in range(seg)])
        B.vlak("gietijzer", [st.p(-0.02, zk, 0.06), st.p(0.02, zk, 0.06), st.p(0.02, zk + rk * 0.8, 0.06), st.p(-0.02, zk + rk * 0.8, 0.06)])
        B.vlak("gietijzer", [st.p(0, zk - 0.02, 0.06), st.p(rk * 0.55, zk + 0.2, 0.06), st.p(rk * 0.55, zk + 0.25, 0.06), st.p(0, zk + 0.03, 0.06)])


# --------------------------------------------------------------- vleugels

def mansarde_x(B, x0, x1, y0, y1, z0, helling, zknik, ztop, z0_achter=None):
    """Mansardedak met de nok in de X-richting: steil tot de knik, daarboven flauw (zink)."""
    za = z0 if z0_achter is None else z0_achter
    t = math.tan(math.radians(helling))
    i, ia = (zknik - z0) / t, (zknik - za) / t
    B.vlak("lei", [(x0, y0, z0), (x1, y0, z0), (x1, y0 + i, zknik), (x0, y0 + i, zknik)])
    B.vlak("lei", [(x1, y1, za), (x0, y1, za), (x0, y1 - ia, zknik), (x1, y1 - ia, zknik)])
    ym = (y0 + y1) / 2
    B.vlak("zink", [(x0, y0 + i, zknik), (x1, y0 + i, zknik), (x1, ym, ztop), (x0, ym, ztop)])
    B.vlak("zink", [(x1, y1 - ia, zknik), (x0, y1 - ia, zknik), (x0, ym, ztop), (x1, ym, ztop)])
    return i


def vleugel(B, w, naam):
    x0, x1, yv, dp = w["x_links_m"], w["x_rechts_m"], w["y_voorgevel_m"], w["diepte_m"]
    vl, zg, zn = w["hoogte_vloer_m"], w["hoogte_goot_m"], w["hoogte_nok_m"]
    zknik = w.get("hoogte_knik_m", zn)
    assen, soort = w["assen_m"], w["as_soort"]
    gi = next(k for k, s in enumerate(soort) if s.startswith("topgevel"))
    gc, gb = assen[gi], w["topgevel_breedte_m"]
    B.kies(naam)
    st = Stelsel((0, yv, 0), VOOR)
    banden = [PLINT] + speklagen(1.3, zg - 0.9, stap=0.5)
    zr1, zr2 = w["raam_dorpel_m"], w["raam_geboorte_m"]

    def raam(uc):
        return dict(u=uc, b=w["raam_breedte_m"], z0=zr1, z1=zr2, boog=w["raam_boog_m"], glas="glas", delen=2, kalf=[zr2, zr2 - 1.2])

    ops = []
    for a, s in zip(assen, soort):
        if s == "raam":
            ops.append(raam(a))
        elif s == "deur":
            ops.append(dict(u=a, b=w["deur_breedte_m"], z0=vl, z1=zr2, boog=w["raam_boog_m"], soort="deur", glas="glas", delen=2,
                            deur_h=w["deur_hoogte_m"], kalf=[vl + w["deur_hoogte_m"] + 0.1]))
    gevel(B, st, "baksteen", x0, gc - gb / 2, 0, zg, ops, banden)
    gevel(B, st, "baksteen", gc + gb / 2, x1, 0, zg, ops, banden)
    kroonlijst(B, st, x0, gc - gb / 2, zg)
    kroonlijst(B, st, gc + gb / 2, x1, zg)
    # as met topgevel, iets naar voren
    sg = Stelsel((0, yv - 0.22, 0), VOOR)
    zt = w["topgevel_hoogte_m"]
    if soort[gi] == "topgevel_deur":
        onder = [dict(u=gc, b=1.5, z0=vl, z1=vl + 2.55, boog=0.3, soort="deur", glas="glas", delen=2, deur_h=2.55),
                 dict(u=gc, b=1.7, z0=vl + 3.45, z1=vl + 4.4, boog=0.45, glas="glas", delen=3, blok=False)]
    else:
        onder = [raam(gc)]
    gevel(B, sg, "baksteen", gc - gb / 2, gc + gb / 2, 0, zg + 0.3, onder, banden + speklagen(zg - 0.6, zg + 0.2, stap=0.4))
    for s in (-1, 1):
        B.sdoos(sg, "baksteen", gc + s * gb / 2 - 0.01, gc + s * gb / 2 + 0.01, 0, zg + 0.3, -0.22, 0, rug=True)
    raam_top = dict(u=gc, b=0.7, z0=zg + 0.9, z1=zg + 2.5, boog=0.15, glas="glas", delen=1, blok=False)
    topgevel(B, sg, gc, gb, zg + 0.3, zt, raam_top, speklagen(zg + 0.45, zt - 0.2, stap=0.4), top_breedte=0.45)
    if B.detail >= 1:
        pinakel(B, gc, yv - 0.3, zt, 0.4, w["topgevel_pinakel_m"] - zt)
        if soort[gi] == "topgevel_deur":
            for k in range(4):
                B.doos("hardsteen", gc - 1.2, yv - 0.22 - 0.3 * (k + 1), 0, gc + 1.2, yv - 0.22 - 0.3 * k, vl - vl / 4 * k)
    # dak
    ya = yv + dp
    ins = mansarde_x(B, x0 - 0.05, x1 + 0.05, yv - 0.3, ya + 0.1, zg, w["dakhelling_graden"], zknik, zn, z0_achter=w.get("hoogte_goot_achter_m"))
    # dakje achter het topgeveltje: twee driehoeken van de gevelrand naar het punt waar de nok het dak raakt
    t_ = math.tan(math.radians(w["dakhelling_graden"]))
    zk_ = min(zt - 0.15, zknik)
    yk_ = yv - 0.3 + (zk_ - zg) / t_
    B.vlak("lei", [(gc - gb / 2, yv - 0.22, zg + 0.3), (gc, yv - 0.22, zt - 0.15), (gc, yk_ + (zt - 0.15 - zk_) * 2.0, zt - 0.15 if zt - 0.15 <= zknik else zknik + 0.3)])
    B.vlak("lei", [(gc, yv - 0.22, zt - 0.15), (gc + gb / 2, yv - 0.22, zg + 0.3), (gc, yk_ + (zt - 0.15 - zk_) * 2.0, zt - 0.15 if zt - 0.15 <= zknik else zknik + 0.3)])
    nokkam(B, (x0, yv - 0.3 + ins, zknik), (x1, yv - 0.3 + ins, zknik), h=0.35)
    if B.detail >= 1:
        zk = zg + 0.75
        yk = yv - 0.3 + (zk - zg) / t_
        for x in w.get("dakkapellen_x_m", []):
            dakkapel(B, x, yk, zk, VOOR, b=0.8, h=0.95)
        for x in w.get("schoorstenen_x_m", []):
            schoorsteen(B, x, yv + dp * 0.5, zn - 0.3, zn + 1.6)
    if B.detail >= 2:
        for k in w.get("zonneschermen_assen", []):
            uc = assen[k - 1]
            b = w["raam_breedte_m"]
            zs = zr2 + w["raam_boog_m"] * 0.4
            B.vlak("doek", [st.p(uc - b / 2, zs - 1.0, 0.9), st.p(uc + b / 2, zs - 1.0, 0.9), st.p(uc + b / 2, zs, 0.02), st.p(uc - b / 2, zs, 0.02)])
            for s in (-1, 1):
                B.vlak("doek", [st.p(uc + s * b / 2, zs - 1.0, 0.9), st.p(uc + s * b / 2, zs, 0.02), st.p(uc + s * b / 2, zs - 1.0, 0.02)])
            B.vlak("doek", [st.p(uc - b / 2, zs - 1.22, 0.9), st.p(uc + b / 2, zs - 1.22, 0.9), st.p(uc + b / 2, zs - 1.0, 0.9), st.p(uc - b / 2, zs - 1.0, 0.9)])


# ------------------------------------------------------------ hoekgebouwen

def paviljoen(B, p, naam, vrij, z_vleugel, y_vleugel):
    """Hoekgebouw van twee bouwlagen. vrij: -1 = de vrije eindgevel ligt links (zuid), +1 = rechts (noord)."""
    x0, x1, yv, dp = p["x_links_m"], p["x_rechts_m"], p["y_voorgevel_m"], p["diepte_m"]
    vl, zg, zn, zb = p["hoogte_vloer_m"], p["hoogte_goot_m"], p["hoogte_nok_m"], p["hoogte_band_m"]
    B.kies(naam)
    banden = [PLINT] + speklagen(1.3, zb - 0.4, stap=0.5) + [(zb, 0.16, 0.06, "natuursteen")] + speklagen(zb + 0.6, zg - 0.9, stap=0.5)
    zt, gb = p["topgevel_hoogte_m"], p["topgevel_breedte_m"]
    b = p["raam_breedte_m"]

    def ramen(assen, beneden=None, boven=None):
        ops = []
        for i, uc in enumerate(assen):
            soort = beneden[i] if beneden else "raam"
            if soort == "deur":
                ops.append(dict(u=uc, b=1.5, z0=vl, z1=vl + 2.6, boog=0.3, soort="deur", glas="glas", delen=2, deur_h=2.6))
                ops.append(dict(u=uc, b=1.5, z0=vl + 3.3, z1=p["raam_geboorte_m"], boog=0.45, glas="glas", delen=3, blok=False))
            else:
                ops.append(dict(u=uc, b=b, z0=p["raam_dorpel_m"], z1=p["raam_geboorte_m"], boog=0.45, glas="glas", delen=2, kalf=[p["raam_geboorte_m"] - 1.3]))
            bv = boven[i] if boven else True
            if bv == "blind":       # blinde nis met dezelfde omlijsting als een venster
                ops.append(dict(u=uc, b=b, z0=p["raam2_dorpel_m"], z1=p["raam2_geboorte_m"], boog=0.35, soort="blind"))
            elif bv:
                ops.append(dict(u=uc, b=b, z0=p["raam2_dorpel_m"], z1=p["raam2_geboorte_m"], boog=0.35, glas="glas", delen=2, kalf=[p["raam2_geboorte_m"] - 1.1]))
        return ops

    (ins, insz), znok = (0, 0), zn

    def dakkapelgevel(st, uc):
        """Dakkapel met topgevel in het gevelvlak; het dakje loopt terug naar de nok."""
        raam = dict(u=uc, b=1.0, z0=zg + 1.3, z1=zg + 3.7, boog=0.3, glas="glas", delen=2, blok=False)
        topgevel(B, st, uc, gb, zg - 0.05, zt, raam, speklagen(zg + 0.1, zt - 0.2, stap=0.45), top_breedte=0.5)
        if B.detail >= 1:
            o = st.p(uc, 0, -0.15)
            pinakel(B, o.x, o.y, zt, 0.4, p["topgevel_pinakel_m"] - zt)
        a, b_, c = st.p(uc - gb / 2, zg, -0.05), st.p(uc + gb / 2, zg, -0.05), st.p(uc, zt - 0.15, -0.05)
        c2 = st.p(uc, zn, -(ins + 0.3))
        B.vlak("lei", [a, c, c2])
        B.vlak("lei", [c, b_, c2])

    # dak: schilddak met de nok haaks op de voorgevel
    hz = math.degrees(math.atan((zn - zg) / ((x1 - x0) / 2 + 0.3 - 0.15)))
    (ins, insz), znok = schilddak(B, "lei", x0 - 0.3, x1 + 0.3, yv - 0.3, yv + dp + 0.3, zg, p["dakhelling_graden"], zn, helling_zij=hz)
    xm = (x0 + x1) / 2
    nokkam(B, (xm, yv - 0.3 + ins, znok), (xm, yv + dp + 0.3 - ins, znok))

    # voorgevel
    sv = Stelsel((0, yv, 0), VOOR)
    av = p["assen_voor_m"]
    gevel(B, sv, "baksteen", x0, x1, 0, zg, ramen(av), banden)
    kroonlijst(B, sv, x0, av[1] - gb / 2, zg)
    kroonlijst(B, sv, av[1] + gb / 2, x1, zg)
    dakkapelgevel(sv, av[1])
    hoekblokken(B, sv, x0, x0 + 0.6, 1.0, zg - 0.85, d=0.08)
    hoekblokken(B, sv, x1 - 0.6, x1, 1.0, zg - 0.85, d=0.08)
    # dakkapel met topgevel aan het perron
    sa = Stelsel((0, yv + dp, 0), ACHTER)   # u = -x
    dakkapelgevel(sa, -av[1])
    # vrije eindgevel
    zd = p["assen_zij_diepte_m"]
    eb, ev = p.get("eind_begane_grond"), p.get("eind_verdieping")
    if vrij < 0:
        se, assen_u = Stelsel((x0, yv + dp, 0), LINKS), [dp - d for d in zd]
        si = Stelsel((x1, yv, 0), RECHTS)
        strook = (0, y_vleugel - yv)
    else:
        se, assen_u = Stelsel((x1, yv, 0), RECHTS), list(zd)
        si = Stelsel((x0, yv + dp, 0), LINKS)
        strook = (dp - (y_vleugel - yv), dp)
    gevel(B, se, "baksteen", 0, dp, 0, zg, ramen(assen_u, eb, ev), banden)
    kroonlijst(B, se, 0, dp, zg)
    # dakkapellen op de lange dakschilden (eindgevels 959-3207): een grote laag in het midden en,
    # alleen aan de zuidkant getekend, twee kleine hoog op het dak. Het schild naar de vleugel is gespiegeld.
    if B.detail >= 1:
        th = math.tan(math.radians(hz))

        def kapel(d, zk, b_, h_, diep_):
            dakkapel(B, x0 - 0.3 + (zk - zg) / th, yv + d, zk, LINKS, b=b_, h=h_, diep=diep_)
            dakkapel(B, x1 + 0.3 - (zk - zg) / th, yv + d, zk, RECHTS, b=b_, h=h_, diep=diep_)
        if "dakkapel_zij_groot_diepte_m" in p:
            kapel(p["dakkapel_zij_groot_diepte_m"], zg + 0.9, 0.9, 1.1, 1.6)
        for d in p.get("dakkapellen_zij_diepte_m", []):
            kapel(d, zg + 3.5, 0.55, 0.7, 1.0)
    # zijde naar de vleugel: het stuk dat voor de vleugel uitspringt over de volle hoogte, de rest boven het vleugeldak
    gevel(B, si, "baksteen", strook[0], strook[1], 0, zg, [], banden)
    gevel(B, si, "baksteen", 0, dp, z_vleugel, zg, [], [])
    kroonlijst(B, si, 0, dp, zg)
    if B.detail >= 1:
        for (x, y, z0, z1) in p["schoorstenen"]:
            schoorsteen(B, x, y, z0, z1)
    t = p["toren"]
    toren(B, t["x_m"], t["y_m"], t["straal_m"], t["hoogte_kraag_m"], t["hoogte_goot_m"], t["hoogte_spits_m"], t["hoogte_top_m"], r_boven=t["straal_m"] + 0.18)


# ------------------------------------------------------------ perronzijde

def perronzijde(B, D, stramien):
    """Perrongevel naar HUA 959-3206 en de overkapping van het hoofdperron."""
    p, m, r = D["perronzijde"], D["middenbouw"], D["middenrisaliet"]
    ya, hp, zw = p["y_gevel_m"], p["perron_hoogte_m"], p["wand_hoogte_m"]
    B.kies("perronzijde")
    st = Stelsel((0, ya, 0), ACHTER)   # u = -x
    s0, stap = stramien["as_eerste_m"], stramien["as_stap_m"]
    assen = list(p["assen_midden_m"]) + [-(s0 + k * stap) for k in range(p["assen_links_aantal"])] + [s0 + k * stap for k in range(p["assen_rechts_aantal"])]
    zd = hp + p["deur_hoogte_m"]
    # de openingen van de hal hebben glas-in-lood, net als binnen; de rest blank glas
    arcade = [dict(u=-x, b=p["opening_breedte_m"], z0=hp, z1=p["opening_geboorte_m"], boog=p["opening_boog_m"], soort="deur",
                   glas="glas_lood" if m["x_links_m"] < x < m["x_rechts_m"] else "glas", delen=2,
                   deur_h=p["deur_hoogte_m"], kalf=[zd + 0.1]) for x in assen]
    xa, xb = D["linkerpaviljoen"]["x_links_m"], D["rechterpaviljoen"]["x_rechts_m"]
    plint = [(0.0, hp + 0.9, 0.06, "hardsteen")]
    gevel(B, st, "baksteen", -xb, -xa, 0, zw, arcade, plint + speklagen(hp + 1.3, zw - 0.9, stap=0.5))
    for wn in ("linkervleugel", "rechtervleugel"):
        w = D[wn]
        kroonlijst(B, st, -w["x_rechts_m"], -w["x_links_m"], zw, hoogte=0.7)
    # middenbouw boven de perronkap
    zg = m["hoogte_goot_m"]
    ach = r["achter"]
    mb, rb = p["midden_boven"], p["risaliet_boven"]
    ops = [dict(u=-a, b=mb["breedte_m"], z0=mb["dorpel_m"], z1=mb["geboorte_m"], boog=mb["boog_m"], glas="glas_lood", delen=2, kalf=[mb["geboorte_m"]]) for a in mb["assen_m"]]
    band = speklagen(zw + 0.5, zg - 0.95)
    gevel(B, st, "baksteen", -m["x_rechts_m"], -ach["x_rechts_m"], zw, zg, ops, band)
    gevel(B, st, "baksteen", -ach["x_links_m"], -m["x_links_m"], zw, zg, ops, band)
    kroonlijst(B, st, -m["x_rechts_m"], -ach["x_rechts_m"], zg)
    kroonlijst(B, st, -ach["x_links_m"], -m["x_links_m"], zg)
    # risaliet aan het perron met topgevel
    B.kies("middenrisaliet")
    sg = Stelsel((0, ya + ach["voorsprong_m"], 0), ACHTER)
    zl, zt = ach["hoogte_lijst_m"], ach["hoogte_top_m"]
    opr = [dict(u=-a, b=rb["breedte_m"], z0=rb["dorpel_m"], z1=rb["geboorte_m"], boog=rb["boog_m"], glas="glas_lood", delen=2, kalf=[rb["geboorte_m"]]) for a in rb["assen_m"]]
    opr.append(dict(u=0, b=rb["midden_breedte_m"], z0=rb["midden_dorpel_m"], z1=rb["midden_geboorte_m"], boog=rb["boog_m"], glas="glas_lood", delen=2, kalf=[rb["midden_geboorte_m"]]))
    u0, u1 = -ach["x_rechts_m"], -ach["x_links_m"]
    gevel(B, sg, "baksteen", u0, u1, zw, zl, opr, speklagen(zw + 0.5, zl - 0.3))
    for s in (u0, u1):
        B.sdoos(sg, "baksteen", s - 0.01, s + 0.01, zw, zl, -ach["voorsprong_m"], 0, rug=True)
    zd1, zd2 = ach["raam_dorpel_m"], ach["raam_geboorte_m"]
    zij = [dict(u=s * 1.5, b=0.8, z0=zd1, z1=zd2 - 1.2, boog=0.3, glas="glas", delen=1, blok=False) for s in (-1, 1)]
    topgevel(B, sg, 0, u1 - u0, zl, zt, dict(u=0, b=1.0, z0=zd1, z1=zd2, boog=0.35, glas="glas", delen=2, blok=False),
             speklagen(zl + 0.4, zt - 0.3), top_breedte=0.8, extra=zij, trap_h=0.9)
    if B.detail >= 1:
        o = sg.p(0, 0, -0.2)
        pinakel(B, o.x, o.y, zt, 0.5, ach["hoogte_pinakel_m"] - zt)
    # hoekgebouwen boven de perronkap
    B.kies("perronzijde")
    pb = p["paviljoen_boven"]
    for pn in ("linkerpaviljoen", "rechterpaviljoen"):
        pv = D[pn]
        x0, x1, zgp = pv["x_links_m"], pv["x_rechts_m"], pv["hoogte_goot_m"]
        ops = [dict(u=-x, b=pb["breedte_m"], z0=pb["dorpel_m"], z1=pb["geboorte_m"], boog=pb["boog_m"], glas="glas", delen=2) for x in assen if x0 + 1 < x < x1 - 1]
        gevel(B, st, "baksteen", -x1, -x0, zw, zgp, ops, speklagen(zw + 0.5, zgp - 0.9, stap=0.5))
        kroonlijst(B, st, -x1, -x0, zgp)
    # overkapping van het hoofdperron (HUA 959-3221): boogspanten van de gevel naar een rij kolommen
    # aan de perronrand, dak deels glas. Daarachter de kap van het middenperron, als massa.
    for kap in p["kappen"]:
        y0, y1 = kap["y_m"]
        x0, x1 = kap["x_m"]
        zv, zk = kap["hoogte_voet_m"], kap["hoogte_kruin_m"]
        n = 12
        b = y1 - y0
        h = zk - zv
        R = (b * b / 4 + h * h) / (2 * h)
        a = math.asin((b / 2) / R)
        ym = (y0 + y1) / 2
        pts = [(ym - R * math.sin(a - 2 * a * i / n), zk - R + R * math.cos(a - 2 * a * i / n)) for i in range(n + 1)]
        for i in range(n):
            mat = "kapglas" if kap.get("glas") and n // 2 - 2 <= i < n // 2 + 2 else "kapdak"
            B.vlak(mat, [(x0, pts[i][0], pts[i][1]), (x1, pts[i][0], pts[i][1]), (x1, pts[i + 1][0], pts[i + 1][1]), (x0, pts[i + 1][0], pts[i + 1][1])])
            if mat == "kapdak":     # onder het glas geen beschot: daar valt het daglicht door
                B.vlak("kapdak", [(x1, pts[i][0], pts[i][1] - 0.06), (x0, pts[i][0], pts[i][1] - 0.06), (x0, pts[i + 1][0], pts[i + 1][1] - 0.06), (x1, pts[i + 1][0], pts[i + 1][1] - 0.06)])
        if B.detail >= 1:
            stap = kap["spantafstand_m"]
            ns = max(1, round((x1 - x0) / stap))
            for j in range(ns + 1):
                xx = x0 + (x1 - x0) * j / ns
                for yk in ([y1] if kap.get("tegen_gevel") else [y0, y1]):
                    B.paal("gietijzer", xx, yk - (0.3 if yk == y1 else -0.3), hp, zv, 0.11, 8)
                if B.detail >= 2:
                    for i in range(n):
                        B.staaf("gietijzer", (xx, pts[i][0], pts[i][1] - 0.12), (xx, pts[i + 1][0], pts[i + 1][1] - 0.12), 0.05)
        # het perron eronder
        B.doos("perron", x0 - 2.0, y0, 0, x1 + 2.0, y1 + 1.5, hp)


# ------------------------------------------------------------ bijgebouwen

def volume(B, v):
    """Eenvoudig bakstenen volume met zadeldak, voor de bijgebouwen: wanden met een rij vensters,
    op de kopse kanten een trapgevel. Omtrek en hoogten komen uit gebouw.toml."""
    x0, x1, y0, y1 = v["x0"], v["x1"], v["y0"], v["y1"]
    zg, zn = v["goot"], v["nok"]
    langs_x = v.get("nok_richting", "x") == "x"
    banden = [PLINT] + speklagen(1.3, zg - 0.7, stap=0.5)
    open_zijden = v.get("ramen", "VRAL")
    zr0, zr1 = 1.4, min(4.4, zg - 1.7)
    zijden = {"V": (Stelsel((x0, y0, 0), VOOR), x1 - x0), "R": (Stelsel((x1, y0, 0), RECHTS), y1 - y0),
              "A": (Stelsel((x1, y1, 0), ACHTER), x1 - x0), "L": (Stelsel((x0, y1, 0), LINKS), y1 - y0)}
    for code, (st, lengte) in zijden.items():
        kop = (code in "RL") if langs_x else (code in "VA")
        n = max(1, round(lengte / 3.4))
        ops = []
        if code in open_zijden:
            ops = [dict(u=(k + 0.5) * lengte / n, b=1.5, z0=zr0, z1=zr1, boog=0.45, glas="glas", delen=2, kalf=[zr1 - 0.9]) for k in range(n)]
        gevel(B, st, "baksteen", 0, lengte, 0, zg, ops, banden)
        if kop:
            raam = dict(u=lengte / 2, b=1.1, z0=zg + 0.8, z1=zg + (zn - zg) * 0.5, boog=0.3, glas="glas", delen=2, blok=False)
            topgevel(B, st, lengte / 2, lengte, zg, zn + 0.5, raam if code in open_zijden else None,
                     speklagen(zg + 0.3, zn, stap=0.5), top_breedte=0.8, trappen=v.get("trapgevels", False), trap_h=0.7)
            if B.detail >= 1 and v.get("trapgevels"):
                o = st.p(lengte / 2, 0, -0.15)
                pinakel(B, o.x, o.y, zn + 0.5, 0.45, 1.3)
        else:
            kroonlijst(B, st, 0, lengte, zg, hoogte=0.6)
    if langs_x:
        zadeldak_x(B, "lei", x0 + 0.05, x1 - 0.05, y0 - 0.25, y1 + 0.25, zg, zn)
        nokkam(B, (x0 + 0.3, (y0 + y1) / 2, zn), (x1 - 0.3, (y0 + y1) / 2, zn), h=0.3)
    else:
        zadeldak_y(B, "lei", x0 - 0.25, x1 + 0.25, y0 + 0.05, y1 - 0.05, zg, zn)
        nokkam(B, ((x0 + x1) / 2, y0 + 0.3, zn), ((x0 + x1) / 2, y1 - 0.3, zn), h=0.3)


def bijgebouw(B, d):
    B.kies(d["naam"])
    for v in d["volumes"]:
        volume(B, v)
    sch = d.get("fabrieksschoorsteen")
    if sch:
        x, y, h, r0, r1 = sch["x_m"], sch["y_m"], sch["hoogte_m"], sch["straal_voet_m"], sch["straal_top_m"]
        B.doos("baksteen", x - r0 - 0.3, y - r0 - 0.3, 0, x + r0 + 0.3, y + r0 + 0.3, 3.0)
        B.ring("baksteen", x, y, r0, 3.0, r1, h, 12)
        B.ring("natuursteen", x, y, r1 + 0.12, h - 0.5, r1 + 0.12, h, 12)
        B.schijf("roet", x, y, r1 - 0.15, h - 0.05, 12)


def bouw_station(B, G):
    D = {d["naam"]: d for d in G["bouwdeel"]}
    middenbouw(B, D)
    luifel(B, D)
    for wn in ("linkervleugel", "rechtervleugel"):
        vleugel(B, D[wn], wn)
    lv, rv = D["linkervleugel"], D["rechtervleugel"]
    paviljoen(B, D["linkerpaviljoen"], "linkerpaviljoen", -1, lv["hoogte_goot_m"], lv["y_voorgevel_m"])
    paviljoen(B, D["rechterpaviljoen"], "rechterpaviljoen", +1, rv["hoogte_goot_m"], rv["y_voorgevel_m"])
    perronzijde(B, D, G["stramien"])
    for d in G["bouwdeel"]:
        if "volumes" in d:
            bijgebouw(B, d)
    return D
