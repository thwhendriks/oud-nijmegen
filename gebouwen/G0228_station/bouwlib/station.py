"""De opbouw van het stationsgebouw uit de bouwdelen in gebouw.toml.

Elke functie bouwt één bouwdeel. De hoofdmaten komen uit gebouw.toml; wat hier
als getal staat is stijlinvulling (profielen, blokhoogten) zonder eigen bron.
"""
import math
from .geo import (Stelsel, Z, gevel, speklagen, hoekblokken, kroonlijst, schilddak, zadeldak_y,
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


# ------------------------------------------------------------ middenbouw

def middenbouw(B, D):
    m, r, t = D["middenbouw"], D["middenrisaliet"], D["traptoren"]
    xl, xr, dp = m["x_links_m"], m["x_rechts_m"], m["diepte_m"]
    vl, zg, zn = m["hoogte_vloer_m"], m["hoogte_goot_m"], m["hoogte_nok_m"]
    rl, rr, rv = r["x_links_m"], r["x_rechts_m"], r["voorsprong_m"]
    zr, zt = r["hoogte_lijst_m"], r["hoogte_top_m"]
    zl = D["luifel"]["hoogte_muur_m"]

    B.kies("middenbouw")
    st = Stelsel((0, 0, 0), VOOR)
    banden = [PLINT] + speklagen(1.35, zl - 0.3) + speklagen(m["raam_dorpel_m"] - 0.16, zg - 0.95)

    def ops_zij(assen):
        o = []
        for i, a in enumerate(assen):
            o.append(dict(u=a, b=m["deur_breedte_m"], z0=vl, z1=vl + m["deur_hoogte_m"], boog=0.28, soort="deur", glas="glas", delen=2, deur_h=m["deur_hoogte_m"] - 0.55))
            o.append(dict(u=a, b=m["raam_breedte_m"], z0=m["raam_dorpel_m"], z1=m["raam_geboorte_m"], boog=m["raam_boog_m"], glas="glas_lood", delen=2,
                          kalf=[m["raam_geboorte_m"], (m["raam_dorpel_m"] + m["raam_geboorte_m"]) / 2]))
        return o

    gevel(B, st, "baksteen", xl, rl, 0, zg, ops_zij(m["raamassen_links_m"]), banden)
    gevel(B, st, "baksteen", rr, xr, 0, zg, ops_zij(m["raamassen_rechts_m"]), banden)
    kroonlijst(B, st, xl, rl, zg)
    kroonlijst(B, st, rr, xr, zg)
    hoekblokken(B, st, xl, xl + 0.75, 1.0, zg - 0.85, d=0.1)
    if B.detail >= 1:
        pinakel(B, xl + 0.4, 0.3, zg, 0.6, 2.0)

    # zijgevels boven de vleugels
    zv = D["linkervleugel"]["hoogte_goot_m"]
    yv = D["linkervleugel"]["y_voorgevel_m"]
    ops_z = [dict(u=u, b=1.3, z0=m["raam_dorpel_m"], z1=m["raam_geboorte_m"] - 0.3, boog=0.45, glas="glas", delen=2) for u in (dp * 0.32, dp * 0.68)]
    sl = Stelsel((xl, dp, 0), LINKS)   # u = -y, van achter naar voren
    gevel(B, sl, "baksteen", 0, dp, 0, zg, ops_z, banden)
    kroonlijst(B, sl, 0, dp, zg)
    sr_ = Stelsel((xr, 0, 0), RECHTS)
    gevel(B, sr_, "baksteen", 0, dp, 0, zg, ops_z, banden)
    kroonlijst(B, sr_, 0, dp, zg)

    # hoofddak
    (ins, insz), znok = schilddak(B, "lei", xl - 0.3, xr + 0.3, -0.3, dp + 0.3, zg, m["dakhelling_graden"], zn, helling_zij=m["dakhelling_zij_graden"])
    nokkam(B, (xl - 0.3 + insz, -0.3 + ins, znok), (rl, -0.3 + ins, znok))
    nokkam(B, (rr, -0.3 + ins, znok), (xr + 0.3 - insz, -0.3 + ins, znok))
    if B.detail >= 1:
        t_ = math.tan(math.radians(m["dakhelling_graden"]))
        zk = zg + 1.0
        yk = -0.3 + (zk - zg) / t_
        for xk in m["dakkapellen_x_m"]:
            dakkapel(B, xk, yk, zk, VOOR)
        for (x, y, z0, z1) in m["schoorstenen"]:
            schoorsteen(B, x, y, z0, z1)
        for x in (xl - 0.3 + insz, xr + 0.3 - insz):
            pinakel(B, x, -0.3 + ins, znok, 0.18, 1.1, "gietijzer", bol=False)

    # stoep met treden
    if B.detail >= 1:
        xs1 = t["x_m"] - t["straal_m"]
        yt = -m["stoep_diepte_m"]
        B.doos("hardsteen", xl, 0, 0, xs1, yt, vl)
        n = m["treden"]
        for k in range(1, n):
            B.doos("hardsteen", xl, yt - 0.32 * (k - 1), 0, xs1, yt - 0.32 * k, vl - (vl / n) * k)

    # ---- risaliet met topgevel
    B.kies("middenrisaliet")
    sr = Stelsel((0, -rv, 0), VOOR)
    band_r = [PLINT] + speklagen(1.35, zl - 0.3) + speklagen(r["raam_dorpel_m"] + 0.1, zr - 0.95)
    ops = []
    for a in r["raamassen_m"]:
        ops.append(dict(u=a, b=r["deur_breedte_m"], z0=vl, z1=vl + m["deur_hoogte_m"], boog=0.3, soort="deur", glas="glas", delen=2, deur_h=m["deur_hoogte_m"] - 0.55))
        zgeb = r["raam_geboorte_m"] - (r.get("raam_midden_lager_m", 0) if abs(a) < 0.01 else 0)
        ops.append(dict(u=a, b=r["raam_breedte_m"], z0=r["raam_dorpel_m"], z1=zgeb, boog=r["raam_boog_m"], glas="glas_lood", delen=2,
                        kalf=[zgeb, r["raam_dorpel_m"] + 1.35, r["raam_dorpel_m"] + 2.6]))
    gevel(B, sr, "baksteen", rl, rr, 0, zr, ops, band_r)
    kroonlijst(B, sr, rl, rr, zr, hoogte=0.9)
    hoekblokken(B, sr, rl, rl + 0.7, 1.0, zr - 0.9, d=0.12)
    hoekblokken(B, sr, rr - 0.7, rr, 1.0, zr - 0.9, d=0.12)
    # klok
    zk, rk = r["klok_hoogte_m"], r["klok_straal_m"]
    if B.detail >= 1:
        seg = 24
        buiten = [sr.p((rk + 0.25) * math.cos(2 * math.pi * k / seg), zk + (rk + 0.25) * math.sin(2 * math.pi * k / seg), 0.08) for k in range(seg)]
        binnen = [sr.p(rk * math.cos(2 * math.pi * k / seg), zk + rk * math.sin(2 * math.pi * k / seg), 0.05) for k in range(seg)]
        B.vlak("natuursteen", buiten)
        B.vlak("wijzerplaat", [p + sr.n * 0.05 for p in binnen])
        if B.detail >= 2:
            for k in range(12):
                a = 2 * math.pi * k / 12
                B.vlak("gietijzer", [sr.p(rk * 0.72 * math.cos(a) - 0.04, zk + rk * 0.72 * math.sin(a) - 0.04, 0.11), sr.p(rk * 0.72 * math.cos(a) + 0.04, zk + rk * 0.72 * math.sin(a) - 0.04, 0.11),
                                     sr.p(rk * 0.9 * math.cos(a) + 0.04, zk + rk * 0.9 * math.sin(a) + 0.04, 0.11), sr.p(rk * 0.9 * math.cos(a) - 0.04, zk + rk * 0.9 * math.sin(a) + 0.04, 0.11)])
            B.vlak("gietijzer", [sr.p(-0.03, zk, 0.115), sr.p(0.03, zk, 0.115), sr.p(0.33, zk + rk * 0.6, 0.115), sr.p(0.27, zk + rk * 0.6, 0.115)])
            B.vlak("gietijzer", [sr.p(-0.03, zk, 0.115), sr.p(0.0, zk - 0.04, 0.115), sr.p(-rk * 0.75, zk + 0.2, 0.115), sr.p(-rk * 0.75, zk + 0.26, 0.115)])
    # topgevel
    gb = r["gevelraam_breedte_m"]
    stap = r["gevelraam_stap_m"]
    z0g, z1g = r["gevelraam_dorpel_m"], r["gevelraam_top_m"]
    extra = [dict(u=s * stap, b=gb, z0=z0g, z1=z1g - 0.45, boog=0.15, glas="glas", delen=1, blok=False) for s in (-1, 1)]
    midden = dict(u=0, b=gb + 0.1, z0=z0g, z1=z1g - 0.2, boog=0.2, glas="glas", delen=1, blok=False)
    band_t = speklagen(zr + 0.25, zt - 0.3)
    topgevel(B, sr, 0, rr - rl, zr, zt, midden, band_t, top_breedte=r["top_breedte_m"], extra=extra, trap_h=0.42)
    if B.detail >= 1:
        # bekroning met leeuw
        tb = r["top_breedte_m"] / 2
        zb = r["hoogte_bekroning_m"]
        zleeuw = r["hoogte_leeuw_m"]
        B.sdoos(sr, "natuursteen", -tb, tb, zt, zb, -0.5, 0.1, rug=True)
        B.sdoos(sr, "natuursteen", -tb - 0.12, tb + 0.12, zb, zb + 0.15, -0.6, 0.2, rug=True)
        for s in (-1, 1):
            pinakel(B, s * (tb + 0.22), -rv - 0.05, zt - 0.6, 0.28, 2.0)
            pinakel(B, s * r["schouderpinakel_x_m"], -rv - 0.05, zr + (zt - zr) * (1 - r["schouderpinakel_x_m"] / (rr - 0.3)) - 0.2, 0.32, 1.7)
            pinakel(B, s * (rr - 0.35), -rv - 0.05, zr, 0.55, 2.1)
        # zittende leeuw met schild, sterk vereenvoudigd
        y = -rv - 0.05
        B.doos("natuursteen", -0.22, y - 0.3, zb + 0.15, 0.22, y + 0.3, zb + 0.15 + (zleeuw - zb) * 0.55)
        B.doos("natuursteen", -0.17, y - 0.34, zb + (zleeuw - zb) * 0.5, 0.17, y + 0.05, zleeuw - 0.25)
        B.doos("natuursteen", -0.14, y - 0.3, zleeuw - 0.3, 0.14, y - 0.02, zleeuw)
        B.doos("natuursteen", -0.2, y - 0.42, zb + 0.2, 0.2, y - 0.3, zb + 0.75)
    # zijwanden van het risaliet
    ydiep = r["dak_diepte_m"]
    for kant, xk in ((LINKS, rl), (RECHTS, rr)):
        if kant == LINKS:
            s2 = Stelsel((xk, 0, 0), LINKS)   # u = -y
            gevel(B, s2, "baksteen", 0, rv, 0, zr, [], band_r)
            gevel(B, s2, "baksteen", -ydiep, 0, zg, zr, [], band_r)
            kroonlijst(B, s2, -ydiep, rv, zr, hoogte=0.9)
        else:
            s2 = Stelsel((xk, -rv, 0), RECHTS)  # u = +y vanaf de voorkant
            gevel(B, s2, "baksteen", 0, rv, 0, zr, [], band_r)
            gevel(B, s2, "baksteen", rv, rv + ydiep, zg, zr, [], band_r)
            kroonlijst(B, s2, 0, rv + ydiep, zr, hoogte=0.9)
    # dwarsdak achter de topgevel, aan de perronzijde afgewolfd
    znr = zt - 0.35
    ya = ydiep
    yn = max(2.0, ya - 5.0)
    B.vlak("lei", [(rl - 0.2, ya, zr), (rl - 0.2, -rv, zr), (0, -rv, znr), (0, yn, znr)])
    B.vlak("lei", [(rr + 0.2, -rv, zr), (rr + 0.2, ya, zr), (0, yn, znr), (0, -rv, znr)])
    B.vlak("lei", [(rr + 0.2, ya, zr), (rl - 0.2, ya, zr), (0, yn, znr)])
    nokkam(B, (0, -rv + 0.4, znr), (0, yn, znr))
    if B.detail >= 1:
        schoorsteen(B, rr - 1.2, yn + 1.0, zr + 1.0, znr + 0.8)

    # ---- traptoren
    B.kies("traptoren")
    toren(B, t["x_m"], t["y_m"], t["straal_m"], t["hoogte_kraag_m"], t["hoogte_goot_m"], t["hoogte_spits_m"], t["hoogte_top_m"], r_boven=t["straal_boven_m"])


def luifel(B, D):
    l, m, r = D["luifel"], D["middenbouw"], D["middenrisaliet"]
    xl = m["x_links_m"]
    xr = D["traptoren"]["x_m"] - D["traptoren"]["straal_m"]
    zw, zr_, p, pm = l["hoogte_muur_m"], l["hoogte_rand_m"], l["uitsteek_m"], l["uitsteek_midden_m"]
    ml, mr = l["midden_x_links_m"], l["midden_x_rechts_m"]
    rv = r["voorsprong_m"]
    B.kies("luifel")

    def afdak(x0, x1, yw, uit, zmuur):
        yf = yw - uit
        B.vlak("luifeldak", [(x0, yf, zr_), (x1, yf, zr_), (x1, yw, zmuur), (x0, yw, zmuur)])
        B.vlak("luifelhout", [(x0, yf, zr_ - 0.05), (x0, yw, zmuur - 0.05), (x1, yw, zmuur - 0.05), (x1, yf, zr_ - 0.05)])
        for x in (x0, x1):
            B.vlak("luifelhout", [(x, yf, zr_), (x, yw, zmuur), (x, yw, zr_)])
        # schulprand
        B.doos("luifelrand", x0, yf - 0.03, zr_ - 0.3, x1, yf, zr_ + 0.04)
        for x in (x0, x1):
            B.doos("luifelrand", x - 0.015, yf, zr_ - 0.3, x + 0.015, yw, zr_ + 0.02)
        return yf

    yf_l = afdak(xl, ml, 0, p, zw)
    afdak(mr, xr, 0, p, zw)
    yf_m = afdak(ml, mr, -rv, pm, zw + 0.25)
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
        kolommen(xl, ml, yf_l, l["kolommen_zij"])
        kolommen(mr, xr, yf_l, l["kolommen_zij"])
        kolommen(ml, mr, yf_m, l["kolommen_midden"])
        # klok op het middendeel
        zk, rk = l["klok_hoogte_m"], l["klok_straal_m"]
        hell = (zw + 0.25 - zr_) / pm
        yk = yf_m + (zk - rk - 0.1 - zr_) / hell
        seg = 20
        st = Stelsel((0, yk, 0), VOOR)
        B.sdoos(st, "luifelhout", -rk - 0.18, rk + 0.18, zk - rk - 0.25, zk + rk + 0.18, -0.9, 0, rug=True)
        B.vlak("gietijzer", [st.p((rk + 0.12) * math.cos(2 * math.pi * k / seg), zk + (rk + 0.12) * math.sin(2 * math.pi * k / seg), 0.03) for k in range(seg)])
        B.vlak("wijzerplaat_wit", [st.p(rk * math.cos(2 * math.pi * k / seg), zk + rk * math.sin(2 * math.pi * k / seg), 0.05) for k in range(seg)])
        B.vlak("gietijzer", [st.p(-0.02, zk, 0.06), st.p(0.02, zk, 0.06), st.p(0.02, zk + rk * 0.8, 0.06), st.p(-0.02, zk + rk * 0.8, 0.06)])
        B.vlak("gietijzer", [st.p(0, zk - 0.02, 0.06), st.p(rk * 0.55, zk + 0.2, 0.06), st.p(rk * 0.55, zk + 0.25, 0.06), st.p(0, zk + 0.03, 0.06)])


# --------------------------------------------------------------- vleugels

def mansarde_x(B, x0, x1, y0, y1, z0, helling, ztop):
    i = (ztop - z0) / math.tan(math.radians(helling))
    B.vlak("lei", [(x0, y0, z0), (x1, y0, z0), (x1, y0 + i, ztop), (x0, y0 + i, ztop)])
    B.vlak("lei", [(x1, y1, z0), (x0, y1, z0), (x0, y1 - i, ztop), (x1, y1 - i, ztop)])
    ym = (y0 + y1) / 2
    B.vlak("zink", [(x0, y0 + i, ztop), (x1, y0 + i, ztop), (x1, ym, ztop + 0.35), (x0, ym, ztop + 0.35)])
    B.vlak("zink", [(x1, y1 - i, ztop), (x0, y1 - i, ztop), (x0, ym, ztop + 0.35), (x1, ym, ztop + 0.35)])
    return i


def vleugel(B, w, naam):
    x0, x1, yv, dp = w["x_links_m"], w["x_rechts_m"], w["y_voorgevel_m"], w["diepte_m"]
    vl, zg, zn = w["hoogte_vloer_m"], w["hoogte_goot_m"], w["hoogte_nok_m"]
    n, gi = w["traveeen"], w["topgevel_travee"] - 1
    bx0 = w.get("travee_x_links_m", x0)   # de traveeën beginnen soms pas naast een toren
    tb = (w.get("travee_x_rechts_m", x1) - bx0) / n
    B.kies(naam)
    st = Stelsel((0, yv, 0), VOOR)
    banden = [PLINT] + speklagen(1.3, zg - 0.9, stap=0.5)
    gc = bx0 + (gi + 0.5) * tb
    gb = w["topgevel_breedte_m"]
    ops = []
    for k in range(n):
        if k == gi:
            continue
        uc = bx0 + (k + 0.5) * tb
        ops.append(dict(u=uc, b=w["raam_breedte_m"], z0=w["raam_dorpel_m"], z1=w["raam_geboorte_m"], boog=w["raam_boog_m"], glas="glas", delen=2, kalf=[w["raam_geboorte_m"], w["raam_geboorte_m"] - 0.75]))
    gevel(B, st, "baksteen", x0, gc - gb / 2, 0, zg, ops, banden)
    gevel(B, st, "baksteen", gc + gb / 2, x1, 0, zg, ops, banden)
    kroonlijst(B, st, x0, gc - gb / 2, zg)
    kroonlijst(B, st, gc + gb / 2, x1, zg)
    # travee met topgevel, iets naar voren
    sg = Stelsel((0, yv - 0.22, 0), VOOR)
    zt = w["topgevel_hoogte_m"]
    if w.get("topgevel_deur"):
        onder = [dict(u=gc, b=1.25, z0=vl, z1=vl + 2.3, boog=0.3, soort="deur", glas="glas", delen=2, deur_h=2.3),
                 dict(u=gc, b=1.5, z0=vl + 3.0, z1=vl + 4.0, boog=0.45, soort="blind", vulling="natuursteen", blok=False)]
    else:
        onder = [dict(u=gc, b=w["raam_breedte_m"], z0=w["raam_dorpel_m"], z1=w["raam_geboorte_m"], boog=w["raam_boog_m"], glas="glas", delen=2, kalf=[w["raam_geboorte_m"]])]
    gevel(B, sg, "baksteen", gc - gb / 2, gc + gb / 2, 0, zg + 0.3, onder, banden + speklagen(zg - 0.6, zg + 0.2, stap=0.4))
    for s in (-1, 1):
        B.sdoos(sg, "baksteen", gc + s * gb / 2 - 0.01, gc + s * gb / 2 + 0.01, 0, zg + 0.3, -0.22, 0, rug=True)
    raam = dict(u=gc, b=0.6, z0=zg + 0.75, z1=zg + 2.05, boog=0.12, glas="glas", delen=1, blok=False)
    topgevel(B, sg, gc, gb, zg + 0.3, zt, raam, speklagen(zg + 0.45, zt - 0.2, stap=0.4), top_breedte=0.45)
    if B.detail >= 1:
        pinakel(B, gc, yv - 0.3, zt, 0.4, w["topgevel_pinakel_m"] - zt)
        if w.get("topgevel_deur"):
            for k in range(4):
                B.doos("hardsteen", gc - 1.1, yv - 0.22 - 0.3 * (k + 1), 0, gc + 1.1, yv - 0.22 - 0.3 * k, vl - vl / 4 * k)
    # dak
    ins = mansarde_x(B, x0 - 0.4, x1 + 0.4, yv - 0.3, yv + dp + 0.3, zg, w["dakhelling_graden"], zn)
    B.vlak("lei", [(gc - gb / 2, yv - 0.22, zg + 0.3), (gc, yv - 0.22, zt - 0.15), (gc, yv + ins, zt - 0.15), (gc - gb / 2, yv + ins * 0.6, zg + 0.3)])
    B.vlak("lei", [(gc, yv - 0.22, zt - 0.15), (gc + gb / 2, yv - 0.22, zg + 0.3), (gc + gb / 2, yv + ins * 0.6, zg + 0.3), (gc, yv + ins, zt - 0.15)])
    nokkam(B, (x0, yv - 0.3 + ins, zn), (x1, yv - 0.3 + ins, zn), h=0.35)
    if B.detail >= 1:
        t_ = math.tan(math.radians(w["dakhelling_graden"]))
        zk = zg + 0.75
        yk = yv - 0.3 + (zk - zg) / t_
        for k in w["dakkapel_traveeen"]:
            dakkapel(B, bx0 + (k - 0.5) * tb, yk, zk, VOOR, b=0.8, h=0.85)
        for x in w.get("schoorstenen_x_m", []):
            schoorsteen(B, x, yv + dp * 0.5, zn - 0.3, zn + 1.6)
    if B.detail >= 2:
        for k in w.get("zonneschermen_traveeen", []):
            uc = bx0 + (k - 0.5) * tb
            b = w["raam_breedte_m"]
            zs = w["raam_geboorte_m"] + w["raam_boog_m"] * 0.4
            B.vlak("doek", [st.p(uc - b / 2, zs - 1.0, 0.9), st.p(uc + b / 2, zs - 1.0, 0.9), st.p(uc + b / 2, zs, 0.02), st.p(uc - b / 2, zs, 0.02)])
            for s in (-1, 1):
                B.vlak("doek", [st.p(uc + s * b / 2, zs - 1.0, 0.9), st.p(uc + s * b / 2, zs, 0.02), st.p(uc + s * b / 2, zs - 1.0, 0.02)])
            B.vlak("doek", [st.p(uc - b / 2, zs - 1.22, 0.9), st.p(uc + b / 2, zs - 1.22, 0.9), st.p(uc + b / 2, zs - 1.0, 0.9), st.p(uc - b / 2, zs - 1.0, 0.9)])


# ------------------------------------------------------------ paviljoens

def paviljoen(B, p, naam, torenkant):
    """torenkant: +1 = toren op de rechtervoorhoek, -1 = op de linkervoorhoek."""
    x0, x1, yv, dp = p["x_links_m"], p["x_rechts_m"], p["y_voorgevel_m"], p["diepte_m"]
    vl, zg, zn = p["hoogte_vloer_m"], p["hoogte_goot_m"], p["hoogte_nok_m"]
    B.kies(naam)
    banden = [PLINT] + speklagen(1.3, zg - 0.9, stap=0.5)
    zt = p["topgevel_hoogte_m"]
    gb = p["topgevel_breedte_m"]

    def zijde(st, u0, u1, n, met_top=True):
        tb = (u1 - u0) / n
        ops = []
        for k in range(n):
            uc = u0 + (k + 0.5) * tb
            ops.append(dict(u=uc, b=p["raam_breedte_m"], z0=p["raam_dorpel_m"], z1=p["raam_geboorte_m"], boog=0.5, glas="glas", delen=2, kalf=[p["raam_geboorte_m"]]))
            ops.append(dict(u=uc, b=p["raam_breedte_m"], z0=p["raam2_dorpel_m"], z1=p["raam2_geboorte_m"], boog=0.4, glas="glas", delen=2, kalf=[p["raam2_geboorte_m"]]))
        gevel(B, st, "baksteen", u0, u1, 0, zg, ops, banden)
        uc = (u0 + u1) / 2
        if met_top:
            kroonlijst(B, st, u0, uc - gb / 2, zg)
            kroonlijst(B, st, uc + gb / 2, u1, zg)
            raam = dict(u=uc, b=0.9, z0=zg + 0.5, z1=zg + 1.9, boog=0.2, glas="glas", delen=2, blok=False)
            topgevel(B, st, uc, gb, zg - 0.05, zt, raam, speklagen(zg + 0.1, zt - 0.2, stap=0.45), top_breedte=0.5)
            if B.detail >= 1:
                o = st.p(uc, 0, -0.15)
                pinakel(B, o.x, o.y, zt, 0.4, 1.3)
            # dakje achter de topgevel
            a, b_, c = st.p(uc - gb / 2, zg, -0.05), st.p(uc + gb / 2, zg, -0.05), st.p(uc, zt - 0.15, -0.05)
            a2, b2, c2 = st.p(uc - gb / 2, zg, -2.0), st.p(uc + gb / 2, zg, -2.0), st.p(uc, zt - 0.15, -3.6)
            B.vlak("lei", [a, c, c2, a2])
            B.vlak("lei", [c, b_, b2, c2])
        else:
            kroonlijst(B, st, u0, u1, zg)

    zijde(Stelsel((0, yv, 0), VOOR), x0, x1, p["traveeen_voor"], met_top=p.get("topgevel_voor", True))
    if torenkant > 0:
        zijde(Stelsel((x0, yv + dp, 0), LINKS), 0, dp, p["traveeen_zij"])            # vrije zijde links
        zijde(Stelsel((x1, yv, 0), RECHTS), 0, dp, p["traveeen_zij"], met_top=False)  # kant van de vleugel
    else:
        zijde(Stelsel((x1, yv, 0), RECHTS), 0, dp, p["traveeen_zij"])
        zijde(Stelsel((x0, yv + dp, 0), LINKS), 0, dp, p["traveeen_zij"], met_top=False)
    (ins, insz), znok = schilddak(B, "lei", x0 - 0.3, x1 + 0.3, yv - 0.3, yv + dp + 0.3, zg, p["dakhelling_graden"], zn)
    nokkam(B, (x0 - 0.3 + insz, yv - 0.3 + ins, znok), (x1 + 0.3 - insz, yv - 0.3 + ins, znok))
    if B.detail >= 1:
        for (x, y, z0, z1) in p["schoorstenen"]:
            schoorsteen(B, x, y, z0, z1)
        t_ = math.tan(math.radians(p["dakhelling_graden"]))
        zk = zg + 1.3
        for xk in (x0 + (x1 - x0) * 0.2, x0 + (x1 - x0) * 0.8):
            dakkapel(B, xk, yv - 0.3 + (zk - zg) / t_, zk, VOOR, b=0.7, h=0.8)
        for (x, z0, z1) in p.get("gevelschoorstenen", []):
            schoorsteen(B, x, yv + 0.25, z0, z1, b=0.95, d=0.7)
    t = p["toren"]
    if t.get("vorm") == "vierkant":
        torenuitbouw(B, t, yv, vl)
    else:
        toren(B, t["x_m"], t["y_m"], t["straal_m"], t["hoogte_kraag_m"], t["hoogte_goot_m"], t["hoogte_spits_m"], t["hoogte_top_m"], r_boven=t["straal_m"] + 0.18)


def torenuitbouw(B, t, yv, vl):
    """Vierkante torenuitbouw met spits voor de gevel van het rechterpaviljoen (F93148)."""
    xc, b, uit = t["x_m"], t["breedte_m"], t["voorsprong_m"]
    zg, zs, zt = t["hoogte_goot_m"], t["hoogte_spits_m"], t["hoogte_top_m"]
    x0, x1 = xc - b / 2, xc + b / 2
    y0, y1 = yv - uit, yv - uit + b
    banden = [PLINT] + speklagen(1.3, zg - 0.9, stap=0.5)
    ops = [dict(u=xc, b=1.2, z0=vl + 1.05, z1=vl + 3.4, boog=0.4, glas="glas", delen=2),
           dict(u=xc, b=1.2, z0=6.2, z1=8.5, boog=0.4, glas="glas", delen=2),
           dict(u=xc, b=0.8, z0=zg - 3.1, z1=zg - 1.6, boog=0.3, glas="glas", delen=1)]
    gevel(B, Stelsel((0, y0, 0), VOOR), "baksteen", x0, x1, 0, zg, ops, banden)
    kroonlijst(B, Stelsel((0, y0, 0), VOOR), x0, x1, zg)
    for st in (Stelsel((x0, y1, 0), LINKS), Stelsel((x1, y0, 0), RECHTS), ):
        gevel(B, st, "baksteen", 0, b, 0, zg, [], banden)
        kroonlijst(B, st, 0, b, zg)
    gevel(B, Stelsel((x1, y1, 0), ACHTER), "baksteen", 0, b, zg - 5.0, zg, [], [])
    hoekblokken(B, Stelsel((0, y0, 0), VOOR), x0, x0 + 0.45, 1.0, zg - 0.9, d=0.06)
    hoekblokken(B, Stelsel((0, y0, 0), VOOR), x1 - 0.45, x1, 1.0, zg - 0.9, d=0.06)
    o = 0.3
    top = (xc, (y0 + y1) / 2, zs)
    c = [(x0 - o, y0 - o, zg), (x1 + o, y0 - o, zg), (x1 + o, y1 + o, zg), (x0 - o, y1 + o, zg)]
    for i in range(4):
        B.vlak("lei", [c[i], c[(i + 1) % 4], top])
    if B.detail >= 2:
        B.paal("gietijzer", top[0], top[1], zs - 0.3, zt, 0.035, 5)
        B.ring("lood", top[0], top[1], 0.0, zs - 0.05, 0.16, zs + 0.25, 6)
        B.ring("lood", top[0], top[1], 0.16, zs + 0.25, 0.0, zs + 0.6, 6)
        dakkapel(B, xc, y0 - o + (zs - zg) * 0.2 * (b / 2 + o) / (zs - zg), zg + (zs - zg) * 0.2, VOOR, b=0.5, h=0.6, diep=0.6)


# ------------------------------------------------------------- eindbouwen

def eindbouw(B, e, naam, kant):
    """kant: -1 = links van het geheel, +1 = rechts. Sober volume (betrouwbaarheid C)."""
    B.kies(naam)
    banden = [PLINT] + speklagen(1.3, e["hoogte_goot_m"] - 0.6, stap=0.5)
    # tussenlid
    tx0, tx1, ty, td = e["tussen_x_links_m"], e["tussen_x_rechts_m"], e["tussen_y_voorgevel_m"], e["tussen_diepte_m"]
    tz, tn = e["tussen_hoogte_goot_m"], e["tussen_hoogte_nok_m"]
    st = Stelsel((0, ty, 0), VOOR)
    n = max(1, round((tx1 - tx0) / 3.0))
    ops = [dict(u=tx0 + (k + 0.5) * (tx1 - tx0) / n, b=1.3, z0=1.7, z1=3.6, boog=0.4, glas="glas", delen=2) for k in range(n)]
    gevel(B, st, "baksteen", tx0, tx1, 0, tz, ops, [PLINT] + speklagen(1.3, tz - 0.6, stap=0.5))
    kroonlijst(B, st, tx0, tx1, tz, hoogte=0.6, tanden=False)
    ym = ty + td / 2
    B.vlak("lei", [(tx0, ty - 0.2, tz), (tx1, ty - 0.2, tz), (tx1, ym, tn), (tx0, ym, tn)])
    B.vlak("lei", [(tx1, ty + td, tz), (tx0, ty + td, tz), (tx0, ym, tn), (tx1, ym, tn)])
    # eindblok met trapgevel naar het plein
    x0, x1, yv, dp = e["x_links_m"], e["x_rechts_m"], e["y_voorgevel_m"], e["diepte_m"]
    zg, zt = e["hoogte_goot_m"], e["hoogte_top_m"]
    sv = Stelsel((0, yv, 0), VOOR)
    xm = (x0 + x1) / 2
    n = 3
    ops = [dict(u=x0 + (k + 0.5) * (x1 - x0) / n, b=1.3, z0=1.7, z1=4.0, boog=0.45, glas="glas", delen=2) for k in range(n)]
    gevel(B, sv, "baksteen", x0, x1, 0, zg, ops, banden)
    raam = dict(u=xm, b=1.1, z0=zg + 0.8, z1=zg + 2.5, boog=0.3, glas="glas", delen=2, blok=False)
    topgevel(B, sv, xm, x1 - x0, zg, zt, raam, speklagen(zg + 0.2, zt - 0.3, stap=0.5), top_breedte=0.6)
    if B.detail >= 1:
        pinakel(B, xm, yv - 0.1, zt, 0.45, 1.4)
    zadeldak_y(B, "lei", x0 - 0.1, x1 + 0.1, yv + 0.05, yv + dp, zg, zt - 0.2)
    # vrije zijgevel
    if kant < 0:
        sz = Stelsel((x0, yv + dp, 0), LINKS)
    else:
        sz = Stelsel((x1, yv, 0), RECHTS)
    ops = [dict(u=(k + 0.5) * dp / 4, b=1.2, z0=1.7, z1=4.0, boog=0.4, glas="glas", delen=2) for k in range(4)]
    gevel(B, sz, "baksteen", 0, dp, 0, zg, ops, banden)
    kroonlijst(B, sz, 0, dp, zg, hoogte=0.6, tanden=False)
    # dichte zijde naar het tussenlid
    if kant < 0:
        s2 = Stelsel((x1, yv, 0), RECHTS)
    else:
        s2 = Stelsel((x0, yv + dp, 0), LINKS)
    gevel(B, s2, "baksteen", 0, dp, 0, zg, [], banden)


# ------------------------------------------------------------ perronzijde

def perronzijde(B, D):
    """Achtergevels en perronkap. Van deze kant is geen bruikbare foto gekozen: sober, C."""
    p = D["perronzijde"]
    B.kies("perronzijde")
    for naam in ("linkereindbouw", "linkerpaviljoen", "linkervleugel", "middenbouw", "rechtervleugel", "rechterpaviljoen", "rechtereindbouw"):
        d = D[naam]
        x0, x1 = d["x_links_m"], d["x_rechts_m"]
        ya = d.get("y_voorgevel_m", 0) + d["diepte_m"]
        zg = d["hoogte_goot_m"]
        st = Stelsel((0, ya, 0), ACHTER)   # u = -x
        n = max(1, round((x1 - x0) / 3.2))
        ops = [dict(u=-(x0 + (k + 0.5) * (x1 - x0) / n), b=1.4, z0=1.7, z1=4.2, boog=0.45, glas="glas", delen=2, sier=False) for k in range(n)]
        if zg > 8:
            ops += [dict(u=o["u"], b=1.4, z0=6.6, z1=8.8, boog=0.45, glas="glas", delen=2, sier=False) for o in ops]
        gevel(B, st, "baksteen", -x1, -x0, 0, zg, ops, [PLINT])
        kroonlijst(B, st, -x1, -x0, zg, hoogte=0.6, tanden=False)
    # achterwand van het risaliet boven het dak
    r, m = D["middenrisaliet"], D["middenbouw"]
    st = Stelsel((0, r["dak_diepte_m"], 0), ACHTER)
    gevel(B, st, "baksteen", -r["x_rechts_m"], -r["x_links_m"], m["hoogte_goot_m"], r["hoogte_lijst_m"], [], [])
    # perronkappen: flauwe boogdaken evenwijdig aan het gebouw
    for (y0, y1) in p["kappen_y_m"]:
        x0, x1 = p["kap_x_links_m"], p["kap_x_rechts_m"]
        zv, zk = p["kap_hoogte_voet_m"], p["kap_hoogte_kruin_m"]
        n = 10
        b = y1 - y0
        h = zk - zv
        R = (b * b / 4 + h * h) / (2 * h)
        a = math.asin((b / 2) / R)
        ym = (y0 + y1) / 2
        pts = [(ym - R * math.sin(a - 2 * a * i / n), zk - R + R * math.cos(a - 2 * a * i / n)) for i in range(n + 1)]
        for i in range(n):
            B.vlak("kapdak", [(x0, pts[i][0], pts[i][1]), (x1, pts[i][0], pts[i][1]), (x1, pts[i + 1][0], pts[i + 1][1]), (x0, pts[i + 1][0], pts[i + 1][1])])
        for x in (x0, x1):
            B.vlak("kapdak", [(x, yy, zz) for yy, zz in pts])
        if B.detail >= 1:
            xx = x0 + 6
            while xx < x1:
                for yy in (y0, y1):
                    B.paal("gietijzer", xx, yy, 0, zv, 0.1, 6)
                xx += p["kap_spantafstand_m"]


def bouw_station(B, G):
    D = {d["naam"]: d for d in G["bouwdeel"]}
    middenbouw(B, D)
    luifel(B, D)
    vleugel(B, D["linkervleugel"], "linkervleugel")
    vleugel(B, D["rechtervleugel"], "rechtervleugel")
    paviljoen(B, D["linkerpaviljoen"], "linkerpaviljoen", +1)
    paviljoen(B, D["rechterpaviljoen"], "rechterpaviljoen", -1)
    eindbouw(B, D["linkereindbouw"], "linkereindbouw", -1)
    eindbouw(B, D["rechtereindbouw"], "rechtereindbouw", +1)
    perronzijde(B, D)
    return D
