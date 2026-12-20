"""De voorgevel van het middenrisaliet met de topgevel, naar F33027 en GN8178.

Opbouw van onder naar boven: deuren en hoge halvensters, een boogfries op de flanken,
het roosvenster in het midden, een waterlijst met daarboven vijf klimmende nissen per
flank, in het midden een boogfries, een balkonlijst en drie vensters, bovenin een rij
kleine nissen, en als bekroning een blok met medaillon, twee kruisbloemen en de leeuw.
De omtrek heeft rechte schuine zijden met halverwege één schouder met pinakel.

De maten staan in gebouw.toml bij het bouwdeel middenrisaliet; wat hier als getal staat
is profilering (dikte van lijsten, breedte van zuiltjes) zonder eigen bron.
"""
import math

from .geo import Z, gevel, speklagen, hoekblokken, pinakel


def knip_omtrek(B, i0, st, stukken):
    """Houdt van de vlakken vanaf i0 alleen wat binnen de omtrek valt.
    stukken: convexe veelhoeken [(u, z), ...], tegen de klok in gezien van voren; samen de omtrek."""
    bron = B.v[i0:]
    del B.v[i0:]
    for poly in stukken:
        j0 = B.merk()
        B.v.extend((m, list(p)) for m, p in bron)
        n = len(poly)
        for k in range(n):
            (ua, za), (ub, zb) = poly[k], poly[(k + 1) % n]
            B.knip(j0, st.p(ua, za), st.u * (zb - za) + Z * (ua - ub))


def boogfries(B, st, u0, u1, z_top, stap=0.36, d=0.07, mat="natuursteen", seg=6):
    """Rij kleine rondbogen op kraagsteentjes, met de bovenkant op z_top."""
    if B.detail < 2:
        return
    n = max(1, round((u1 - u0) / stap))
    w = (u1 - u0) / n
    r = w / 2 - 0.045
    zs = z_top - 0.07 - r
    for k in range(n):
        uc = u0 + (k + 0.5) * w
        ua, ub = uc - w / 2, uc + w / 2
        B.sdoos(st, mat, ua, uc - r, zs - 0.15, z_top, 0, d)
        B.sdoos(st, mat, uc + r, ub, zs - 0.15, z_top, 0, d)
        boog = [(uc - r * math.cos(math.pi * i / seg), zs + r * math.sin(math.pi * i / seg)) for i in range(seg + 1)]
        for i in range(seg):
            (p, q) = boog[i], boog[i + 1]
            B.vlak(mat, [st.p(p[0], p[1], d), st.p(q[0], q[1], d), st.p(q[0], z_top, d), st.p(p[0], z_top, d)])
            B.vlak(mat, [st.p(p[0], p[1], d), st.p(p[0], p[1], 0), st.p(q[0], q[1], 0), st.p(q[0], q[1], d)])


def afdek(B, st, p0, p1, dikte=0.16, d0=-0.32, d1=0.09, mat="natuursteen"):
    """Schuine deklijst langs een gevelrand van p0 naar p1 (u, z); de dikte ligt aan de buitenkant."""
    du, dz = p1[0] - p0[0], p1[1] - p0[1]
    L = math.hypot(du, dz)
    nu, nz = -dz / L * dikte, du / L * dikte
    if nz < 0:
        nu, nz = -nu, -nz
    vier = [p0, p1, (p1[0] + nu, p1[1] + nz), (p0[0] + nu, p0[1] + nz)]
    if (vier[1][0] - vier[0][0]) * (vier[2][1] - vier[1][1]) - (vier[1][1] - vier[0][1]) * (vier[2][0] - vier[1][0]) < 0:
        vier = vier[::-1]
    B.hex(mat, [st.p(u, z, d0) for u, z in vier], [st.p(u, z, d1) for u, z in vier], rug=True)


def schijf(B, st, mat, uc, zc, r, d, seg=24):
    B.vlak(mat, [st.p(uc + r * math.cos(2 * math.pi * k / seg), zc + r * math.sin(2 * math.pi * k / seg), d) for k in range(seg)])


def ringvlak(B, st, mat, uc, zc, r0, r1, d, seg=32):
    for k in range(seg):
        a0, a1 = 2 * math.pi * k / seg, 2 * math.pi * (k + 1) / seg
        B.vlak(mat, [st.p(uc + r0 * math.cos(a0), zc + r0 * math.sin(a0), d), st.p(uc + r1 * math.cos(a0), zc + r1 * math.sin(a0), d),
                     st.p(uc + r1 * math.cos(a1), zc + r1 * math.sin(a1), d), st.p(uc + r0 * math.cos(a1), zc + r0 * math.sin(a1), d)])


def roosvenster(B, st, uc, zc, r, diep=0.28):
    """Rond venster met spaken (radvenster). De dagopening zelf zit in de gevel (opening met rond=True);
    hier komen de bakstenen rollaag, de natuurstenen rand en het maaswerk vlak voor het glas."""
    if B.detail < 1:
        return
    ringvlak(B, st, "natuursteen", uc, zc, r, r + 0.3, 0.05)
    ringvlak(B, st, "baksteen", uc, zc, r, r + 0.24, 0.07)
    ringvlak(B, st, "natuursteen", uc, zc, r, r + 0.07, 0.085)
    if B.detail < 2:
        return
    d0 = -diep + 0.05
    schijf(B, st, "natuursteen", uc, zc, 0.24, d0 + 0.02, 12)
    schijf(B, st, "glas_lood", uc, zc, 0.12, d0 + 0.025, 12)
    for k in range(12):
        a = 2 * math.pi * k / 12
        c, s = math.cos(a), math.sin(a)
        b = 0.028
        pts = [(uc + 0.24 * c + b * s, zc + 0.24 * s - b * c), (uc + r * c + b * s, zc + r * s - b * c),
               (uc + r * c - b * s, zc + r * s + b * c), (uc + 0.24 * c - b * s, zc + 0.24 * s + b * c)]
        B.vlak("natuursteen", [st.p(u, z, d0 + 0.01) for u, z in pts])
    # kleine rondbogen tussen de spaken, tegen de ring
    for k in range(12):
        a0, a1 = 2 * math.pi * k / 12, 2 * math.pi * (k + 1) / 12
        am = (a0 + a1) / 2
        pts = [(uc + r * math.cos(a0), zc + r * math.sin(a0)), (uc + r * math.cos(a1), zc + r * math.sin(a1)),
               (uc + (r - 0.1) * math.cos(a1 - 0.08), zc + (r - 0.1) * math.sin(a1 - 0.08)),
               (uc + (r - 0.17) * math.cos(am), zc + (r - 0.17) * math.sin(am)),
               (uc + (r - 0.1) * math.cos(a0 + 0.08), zc + (r - 0.1) * math.sin(a0 + 0.08))]
        B.vlak("natuursteen", [st.p(u, z, d0) for u, z in pts])


def hoekbeeld(B, st, uc, z0, kant):
    """Zittend dier met schild op de hoek van de lijst (F33027, GN8178), als silhouet."""
    if B.detail < 2:
        return
    m = "natuursteen"
    B.sdoos(st, m, uc - 0.32, uc + 0.32, z0, z0 + 0.16, -0.25, 0.42, rug=True)
    B.sdoos(st, m, uc - 0.2, uc + 0.2, z0 + 0.16, z0 + 0.6, -0.2, 0.2, rug=True)        # romp
    B.sdoos(st, m, uc - 0.15, uc + 0.15, z0 + 0.5, z0 + 0.95, -0.02, 0.26, rug=True)     # borst
    B.sdoos(st, m, uc - 0.13, uc + 0.13, z0 + 0.9, z0 + 1.18, 0.05, 0.36, rug=True)      # kop
    B.sdoos(st, m, uc - 0.17, uc + 0.17, z0 + 0.18, z0 + 0.66, 0.3, 0.36, rug=True)      # schild
    B.sdoos(st, m, uc + kant * 0.05, uc + kant * 0.3, z0 + 0.5, z0 + 0.95, -0.2, -0.05, rug=True)  # vleugel of staart


def kruisbloem(B, st, uc, z0, h, d_mid=-0.1, b=0.2):
    """Pinakel met kruisbloem: schacht, spits en twee paar armen."""
    o = st.p(uc, 0, d_mid)
    pinakel(B, o.x, o.y, z0, b, h * 0.82)
    if B.detail >= 2:
        for (zz, bb) in ((z0 + h * 0.72, 0.2), (z0 + h * 0.86, 0.13)):
            B.sdoos(st, "natuursteen", uc - bb, uc + bb, zz, zz + 0.07, d_mid - 0.04, d_mid + 0.04, rug=True)
            B.sdoos(st, "natuursteen", uc - 0.04, uc + 0.04, zz, zz + 0.07, d_mid - bb, d_mid + bb, rug=True)
        B.sdoos(st, "natuursteen", uc - 0.035, uc + 0.035, z0 + h * 0.8, z0 + h, d_mid - 0.035, d_mid + 0.035, rug=True)


def leeuw(B, st, z0, z1):
    """Zittende leeuw met schild, naar het plein gekeerd; blokken die samen het silhouet geven."""
    m = "natuursteen"
    h = z1 - z0
    f = h / 1.35
    def blok(u0, u1, a, b, d0, d1):
        B.sdoos(st, m, u0 * f, u1 * f, z0 + a * f, z0 + b * f, d0 * f, d1 * f, rug=True)
    blok(-0.3, 0.3, 0.0, 0.1, -0.5, 0.2)        # plint
    blok(-0.22, 0.22, 0.1, 0.55, -0.48, -0.1)   # achterhand
    blok(-0.18, 0.18, 0.4, 0.98, -0.3, 0.02)    # romp, schuin omhoog
    blok(-0.2, 0.2, 0.78, 1.2, -0.24, 0.08)     # manen
    blok(-0.14, 0.14, 0.98, 1.3, -0.1, 0.2)     # kop
    blok(-0.09, 0.09, 1.02, 1.16, 0.2, 0.3)     # snuit
    blok(-0.17, -0.07, 0.1, 0.62, 0.0, 0.1)     # voorpoten
    blok(0.07, 0.17, 0.1, 0.62, 0.0, 0.1)
    blok(-0.19, 0.19, 0.12, 0.62, 0.1, 0.16)    # schild
    blok(-0.05, 0.05, 1.3, 1.35, -0.06, 0.1)    # kruin


def risalietgevel(B, st, r, vloer, deur_h, band_onder, zluifel):
    """Bouwt de hele voorgevel van het risaliet in het stelsel st (u = x)."""
    W0, W1 = r["x_links_m"], r["x_rechts_m"]
    W = (W1 - W0) / 2
    zr, zt = r["hoogte_lijst_m"], r["hoogte_top_m"]
    zw = r["waterlijst_m"]
    xs, zs0, zs1, xd = r["schouder_x_m"], r["schouder_onder_m"], r["schouder_boven_m"], r["schouder_binnen_x_m"]
    tb = r["top_breedte_m"] / 2
    xm = r["middenvak_x_m"]
    fijn = B.detail >= 2

    ops = []
    for a in r["raamassen_m"]:
        ops.append(dict(u=a, b=r["deur_breedte_m"], z0=vloer, z1=vloer + deur_h, boog=0.3, soort="deur", glas="glas_lood", delen=2, deur_h=deur_h - 0.55))
        zgeb = r["raam_geboorte_m"] - (r.get("raam_midden_lager_m", 0) if abs(a) < 0.01 else 0)
        ops.append(dict(u=a, b=r["raam_breedte_m"], z0=r["raam_dorpel_m"], z1=zgeb, boog=r["raam_boog_m"], glas="glas_lood", delen=2,
                        kalf=[zgeb, r["raam_dorpel_m"] + 1.35, r["raam_dorpel_m"] + 2.6]))
    # glas-in-loodvensters boven de deuren (GN11218)
    if "bovenlicht_dorpel_m" in r:
        for a in r["raamassen_m"]:
            ops.append(dict(u=a, b=r["bovenlicht_breedte_m"], z0=r["bovenlicht_dorpel_m"], z1=r["bovenlicht_top_m"], glas="glas_lood", delen=3, blok=False))
    # het roosvenster als ronde dagopening
    rk = r["klok_straal_m"]
    ops.append(dict(u=(W0 + W1) / 2, b=2 * rk, z0=r["klok_hoogte_m"] - rk, z1=r["klok_hoogte_m"] + rk, rond=True, glas="glas_lood", diepte=0.28))
    # drie vensters in de topgevel
    gd, gg = r["gevelraam_dorpel_m"], r["gevelraam_geboorte_m"]
    gx, gb, gbm = r["gevelraam_x_m"], r["gevelraam_breedte_m"], r["gevelraam_midden_breedte_m"]
    for s in (-1, 1):
        ops.append(dict(u=s * gx, b=gb, z0=gd, z1=gg, boog=0.3, glas="glas", delen=1, blok=False, dorpel=False, kalf=[gg, gd + 1.6], ring=0.16))
    ops.append(dict(u=0, b=gbm, z0=gd, z1=gg + 0.05, boog=0.4, glas="glas", delen=2, blok=False, dorpel=False, kalf=[gg + 0.05, gd + 1.6], ring=0.16))
    if fijn:
        # klimmende nissen op de flanken
        nb, nv = r["nis_breedte_m"], r["nis_voet_m"]
        for (x, top) in r["nissen"]:
            for s in (-1, 1):
                ops.append(dict(u=s * x, b=nb, z0=nv, z1=top - 0.16, boog=0.16, soort="blind", vulling="baksteen", diepte=0.2, blok=False, dorpel=False, ring=0.11))
        # rij kleine nissen bovenin
        tv = r["topnis_voet_m"]
        for (x, top) in r["topnissen"]:
            for s in ((-1, 1) if x > 0 else (1,)):
                ops.append(dict(u=s * x, b=r["topnis_breedte_m"], z0=tv, z1=top - 0.11, boog=0.11, soort="blind", vulling="baksteen", diepte=0.15, blok=False, dorpel=False, ring=0.07))

    banden = list(band_onder) + speklagen(zw + 0.45, zt - 0.25)
    i0 = B.merk()
    gevel(B, st, "baksteen", W0, W1, 0, zt, ops, banden)
    c = (W0 + W1) / 2
    knip_omtrek(B, i0, st, [
        [(W0, 0), (W1, 0), (W1, zr), (W0, zr)],
        [(W0, zr), (W1, zr), (c + xs, zs0), (c - xs, zs0)],
        [(c - xs, zs0), (c + xs, zs0), (c + xs, zs1), (c - xs, zs1)],
        [(c - xd, zs1), (c + xd, zs1), (c + tb, zt), (c - tb, zt)],
    ])
    hoekblokken(B, st, W0, W0 + 0.5, 1.0, zr - 0.1, d=0.1)
    hoekblokken(B, st, W1 - 0.5, W1, 1.0, zr - 0.1, d=0.1)

    roosvenster(B, st, c, r["klok_hoogte_m"], r["klok_straal_m"])
    if B.detail == 0:
        return

    # flanken: boogfries boven de halvensters en de waterlijst waarop de nissen staan
    for (ua, ub, la, lb) in ((W0 + 0.72, c - xm, W0, c - xm), (c + xm, W1 - 0.72, c + xm, W1)):
        boogfries(B, st, ua, ub, r["fries_onder_top_m"])
        B.sdoos(st, "natuursteen", la, lb, zw, zw + 0.15, 0, 0.13)
        B.sdoos(st, "natuursteen", la, lb, zw - 0.1, zw, 0, 0.07)
    # zuiltjes tussen de nissen
    if fijn:
        nis = sorted(r["nissen"])
        for s in (-1, 1):
            for (xa, ta), (xb, tb_) in zip(nis[:-1], nis[1:]):
                u = c + s * (xa + xb) / 2
                B.sdoos(st, "natuursteen", u - 0.045, u + 0.045, zw + 0.15, min(ta, tb_) - 0.25, 0, 0.07)
                B.sdoos(st, "natuursteen", u - 0.08, u + 0.08, zw + 0.15, zw + 0.3, 0, 0.09)
                B.sdoos(st, "natuursteen", u - 0.08, u + 0.08, min(ta, tb_) - 0.25, min(ta, tb_) - 0.13, 0, 0.09)
    # middenvak: penanten, boogfries, balkonlijst met balusters, stijlen tussen de vensters
    zl = r["balkonlijst_m"]
    for s in (-1, 1):
        hoekblokken(B, st, c + s * xm - 0.14, c + s * xm + 0.14, zw + 0.15, gg + 0.75, d=0.07)
    boogfries(B, st, c - xm + 0.14, c + xm - 0.14, r["fries_boven_top_m"])
    B.sdoos(st, "natuursteen", c - xm - 0.1, c + xm + 0.1, zl, zl + 0.18, 0, 0.24)
    B.sdoos(st, "natuursteen", c - xm, c + xm, zl - 0.1, zl, 0, 0.12)
    if fijn:
        nbal = 14
        for k in range(nbal + 1):
            u = c - xm + 0.1 + (2 * xm - 0.2) * k / nbal
            B.sdoos(st, "natuursteen", u - 0.035, u + 0.035, zl + 0.18, gd - 0.07, 0.08, 0.15)
        B.sdoos(st, "natuursteen", c - xm, c + xm, gd - 0.07, gd + 0.03, 0.05, 0.18)
        for s in (-1, 1):
            um = c + s * ((gx - gb / 2) + gbm / 2) / 2
            B.sdoos(st, "natuursteen", um - 0.09, um + 0.09, gd, gg, 0, 0.07)
            B.sdoos(st, "natuursteen", um - 0.12, um + 0.12, gg, gg + 0.14, 0, 0.09)
    # lijst boven de vensters, onder de rij kleine nissen
    zb = r["topnis_voet_m"]
    B.sdoos(st, "natuursteen", c - xm, c + xm, zb - 0.2, zb - 0.05, 0, 0.1)

    # deklijsten langs de schuine zijden, schouders met pinakel, beelden op de hoeken
    for s in (-1, 1):
        afdek(B, st, (c + s * W, zr), (c + s * xs, zs0))
        afdek(B, st, (c + s * xd, zs1), (c + s * tb, zt))
        ua, ub = sorted((c + s * xd, c + s * (xs + 0.08)))
        B.sdoos(st, "natuursteen", ua, ub, zs0, zs1 + 0.08, -0.32, 0.1, rug=True)
        B.sdoos(st, "natuursteen", ua - 0.05, ub + 0.05, zs1 + 0.08, zs1 + 0.18, -0.36, 0.14, rug=True)
        kruisbloem(B, st, c + s * (xs + xd) / 2, zs1 + 0.18, r["schouderpinakel_top_m"] - zs1 - 0.18, d_mid=-0.1, b=0.3)
        B.sdoos(st, "natuursteen", c + s * W - 0.4, c + s * W + 0.4, zr - 0.2, zr, -0.3, 0.3, rug=True)
        hoekbeeld(B, st, c + s * (W - 0.05), zr, s)

    # bekroning: blok met medaillon, twee kruisbloemen, voetstuk en leeuw
    zk, zv, zleeuw = r["hoogte_blok_m"], r["hoogte_bekroning_m"], r["hoogte_leeuw_m"]
    B.sdoos(st, "baksteen", c - tb, c + tb, zt, zk, -0.6, 0.1, rug=True)
    for zz in (zt, zt + 0.42, zk - 0.36):
        B.sdoos(st, "natuursteen", c - tb - 0.02, c + tb + 0.02, zz, zz + 0.14, -0.62, 0.12, rug=True)
    B.sdoos(st, "natuursteen", c - tb - 0.12, c + tb + 0.12, zk - 0.02, zk + 0.15, -0.7, 0.22, rug=True)
    schijf(B, st, "natuursteen", c, (zt + zk) / 2 - 0.02, 0.34, 0.13, 16)
    schijf(B, st, "roet", c, (zt + zk) / 2 - 0.02, 0.2, 0.135, 16)
    for s in (-1, 1):
        kruisbloem(B, st, c + s * (tb - 0.15), zk + 0.15, r["kruisbloem_top_m"] - zk - 0.15, d_mid=-0.2, b=0.22)
    B.sdoos(st, "baksteen", c - 0.32, c + 0.32, zk + 0.15, zv - 0.12, -0.55, 0.05, rug=True)
    B.sdoos(st, "natuursteen", c - 0.38, c + 0.38, zv - 0.12, zv, -0.6, 0.1, rug=True)
    B.sdoos(st, "natuursteen", c - 0.34, c + 0.34, zk + 0.5, zk + 0.62, -0.57, 0.07, rug=True)
    leeuw(B, st.__class__(st.p(c, 0, -0.1), st.n), zv, zleeuw)
