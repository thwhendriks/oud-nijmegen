"""De voorgevel van het middenrisaliet met de topgevel, naar F33027 en GN8178.

Opbouw van onder naar boven: deuren en hoge halvensters, een boogfries op de flanken,
het roosvenster in het midden, een waterlijst met daarboven vijf klimmende nissen per
flank, in het midden een boogfries, een balkonlijst en drie vensters, bovenin een rij
kleine nissen, en als bekroning een blok met medaillon, twee kruisbloemen en de leeuw.
De omtrek heeft rechte schuine zijden met halverwege één schouder met pinakel.
De penanten voor de gevel en de getrapte dagkanten van de ingangen staan in penanten.py.

De maten staan in gebouw.toml bij het bouwdeel middenrisaliet; wat hier als getal staat
is profilering (dikte van lijsten, breedte van zuiltjes) zonder eigen bron.
"""
import math

from .uurwerk import gevelklok
from .penanten import dagkant, fijn as is_fijn, kraag
from .pleinramen import portaal, tweelicht
from .geo import Z, boogpunten, gevel, pinakel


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


def boogfries(B, st, u0, u1, z_top, stap=0.36, d=0.145, mat="baksteen", seg=8):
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


def risalietgevel(B, st, r, vloer, deur_h, band_onder):
    """Bouwt de hele voorgevel van het risaliet. st ligt in het vlak tussen de penanten (u = x).

    De topgevel (sb) begint boven de boogfriezen, is breder dan de wand eronder en ligt iets naar voren.
    De deuren staan in een eigen, teruggelegd vlak (sp) achter de getrapte dagkanten.
    """
    W0, W1 = r["x_links_m"], r["x_rechts_m"]
    c = (W0 + W1) / 2
    W = r["topgevel_x_m"]
    zr, zt = r["hoogte_lijst_m"], r["hoogte_top_m"]
    zw = r["waterlijst_m"]
    xa = r["voet_x_m"]
    xs, zs0, zs1, xd = r["schouder_x_m"], r["schouder_onder_m"], r["schouder_boven_m"], r["schouder_binnen_x_m"]
    tb = r["top_breedte_m"] / 2
    xm = r["middenvak_x_m"]
    vp, dik = r["topgevel_voor_m"], r["topgevel_dik_m"]
    sb = st.__class__(st.p(0, 0, vp), st.n)
    stappen = r["dagkant_m"]
    sp = st.__class__(st.p(0, 0, -stappen[-1][1]), st.n)
    fijn = B.detail >= 2

    # ---- onderbouw: ingangen met getrapte dagkant, hoge vensters en het ronde venster
    ops, deuren, ramen = [], [], []
    zgd, pd = r["dagkant_geboorte_m"], r["dagkant_boog_m"]
    for a in r["raamassen_m"]:
        zgeb = r["raam_geboorte_m"] - (r.get("raam_midden_lager_m", 0) if abs(a) < 0.01 else 0)
        ramen.append(dict(u=a, b=r["raam_breedte_m"], z0=r["raam_dorpel_m"], z1=zgeb, boog=r["raam_boog_m"], glas="glas_lood", delen=2,
                          kalf=[], sier=False, kozijn="gietijzer"))
        ops.append(dict(u=a, b=2 * stappen[0][0], z0=vloer, z1=zgd, boog=pd, soort="blind", vulling="weg", dagkant="weg", sier=False))
        deuren += [dict(u=a, b=r["deur_breedte_m"], z0=vloer, z1=vloer + deur_h, glas="glas_lood", delen=2, kalf=[], sier=False, diepte=.2),
                   # glas-in-loodvensters boven de deuren (GN11218, F33161)
                   dict(u=a, b=r["bovenlicht_breedte_m"], z0=r["bovenlicht_dorpel_m"], z1=r["bovenlicht_top_m"],
                        glas="glas_lood", delen=3, blok=False, sier=False, diepte=.2)]
    # Het middelste venster en het roosvenster liggen samen in één hoge boognis.
    rk, rn = r["klok_straal_m"], r["roosnis"]
    sn = st.__class__(st.p(0, 0, -rn["diepte_m"]), st.n)
    inde_nis = [dict(raam, dorpel=False) for raam in ramen if abs(raam["u"] - c) < 0.01]
    naast = [raam for raam in ramen if abs(raam["u"] - c) >= 0.01]
    ops += naast
    for vlak, stel in ((naast, st), (inde_nis, sn)):
        for raam in vlak:
            tweelicht(B, stel, raam)
    inde_nis.append(dict(u=c, b=2 * rk, z0=r["klok_hoogte_m"] - rk, z1=r["klok_hoogte_m"] + rk, rond=True, glas="glas_lood", diepte=0.28))
    ops.append(dict(u=c, b=rn["breedte_m"], z0=r["raam_dorpel_m"], z1=rn["geboorte_m"], boog=rn["boog_m"], soort="blind", vulling="weg",
                    diepte=rn["diepte_m"], blok=False, dorpel=True))
    zf, zm = r["fries_onder_top_m"], r["fries_boven_top_m"]
    i0 = B.merk()
    for u0, u1, top in ((W0, c - xm, zf), (c - xm, c + xm, zm), (c + xm, W1, zf)):
        gevel(B, st, "baksteen", u0, u1, 0, top, ops, band_onder)
    B.v[i0:] = [v for v in B.v[i0:] if v[0] != "weg"]
    i0, bh = B.merk(), rn["breedte_m"] / 2
    gevel(B, sn, "baksteen", c - bh, c + bh, r["raam_dorpel_m"] - 0.02, rn["geboorte_m"] + rn["boog_m"], inde_nis)
    boog, _ = boogpunten(0, rn["breedte_m"], rn["geboorte_m"], rn["boog_m"], 12 if is_fijn(B) else 6)
    knip_omtrek(B, i0, sn, [[(c - bh, r["raam_dorpel_m"] - 0.02), (c + bh, r["raam_dorpel_m"] - 0.02)] + [(c + u, z) for u, z in boog]])
    if B.detail >= 1:
        n = 12 if is_fijn(B) else 4
        binnen, _ = boogpunten(0, 2 * stappen[-1][0], zgd, pd * stappen[-1][0] / stappen[0][0], n)
        for k, a in enumerate(r["raamassen_m"]):
            dagkant(B, st, a, vloer, zgd, pd, stappen, band_onder[1:], r["penant_plint"]["hoogte_m"])
            portaal(B, sp, deuren[2 * k], deur_h)
            i1 = B.merk()
            b = stappen[-1][0]
            gevel(B, sp, "baksteen", a - b, a + b, vloer, zgd + pd * b / stappen[0][0], deuren[2 * k:2 * k + 2])
            knip_omtrek(B, i1, sp, [[(a - b, vloer), (a + b, vloer), (a + b, zgd)] + [(a + u, z) for u, z in binnen[1:-1]] + [(a - b, zgd)]])

    # ---- topgevel
    ops = []
    gd, gg = r["gevelraam_dorpel_m"], r["gevelraam_geboorte_m"]
    gx, gb, gbm = r["gevelraam_x_m"], r["gevelraam_breedte_m"], r["gevelraam_midden_breedte_m"]
    for s in (-1, 1):
        ops.append(dict(u=c + s * gx, b=gb, z0=gd, z1=gg, boog=0.35, glas="glas", delen=1, blok=False, dorpel=False, kalf=[gg, gd + 1.9], ring=0.16))
    ops.append(dict(u=c, b=gbm, z0=gd, z1=gg + 0.05, boog=0.45, glas="glas", delen=2, blok=False, dorpel=False, kalf=[gg + 0.05, gd + 1.9], ring=0.16))
    if fijn:
        # klimmende nissen op de flanken
        nb, nv = r["nis_breedte_m"], r["nis_voet_m"]
        for (x, top) in r["nissen"]:
            for s in (-1, 1):
                ops.append(dict(u=c + s * x, b=nb, z0=nv, z1=top - 0.18, boog=0.18, soort="blind", vulling="baksteen", diepte=0.2, blok=False, dorpel=False, ring=0.13))
        # rij kleine nissen bovenin
        tv = r["topnis_voet_m"]
        for (x, top) in r["topnissen"]:
            for s in ((-1, 1) if x > 0 else (1,)):
                ops.append(dict(u=c + s * x, b=r["topnis_breedte_m"], z0=tv, z1=top - 0.11, boog=0.11, soort="blind", vulling="baksteen", diepte=0.15, blok=False, dorpel=False, ring=0.07))
    hs = r["speklaag_hoogte_m"]
    lagen = [(z - hs, hs, .025, "natuursteen") for z in r["speklagen_m"][-1:] + r["speklagen_top_m"]]
    zk0, zk1 = r["kraag_m"]
    i0 = B.merk()
    for u0, u1, voet in ((c - W, c - xm, zk1), (c - xm, c + xm, zm), (c + xm, c + W, zk1)):
        gevel(B, sb, "baksteen", u0, u1, voet, zt, ops, lagen)
    omtrek = [
        [(c - W, zk1), (c + W, zk1), (c + W, zr), (c - W, zr)],
        [(c - xa, zr), (c + xa, zr), (c + xs, zs0), (c - xs, zs0)],
        [(c - xs, zs0), (c + xs, zs0), (c + xs, zs1), (c - xs, zs1)],
        [(c - xd, zs1), (c + xd, zs1), (c + tb, zt), (c - tb, zt)],
    ]
    # Tussen de kraag en het fries is de topgevel alleen op de hoek breder dan de wand.
    knip_omtrek(B, i0, sb, [[(c - W, zk1), (W0, zk1), (W0, zf), (c - W, zf)], [(W1, zk1), (c + W, zk1), (c + W, zf), (W1, zf)],
                            [(c - W, zf), (c + W, zf), (c + W, zr), (c - W, zr)]] + omtrek[1:])
    for s in (-1, 1):
        # de zijkant, de onderkant en de wang naar het lager liggende middenvak
        def zij(u, z0, z1, d0, d1):
            B.vlak("baksteen", [st.p(c + s * u, z, d) for z, d in ((z0, d0), (z1, d0), (z1, d1), (z0, d1))][::s])
        zij(W, zk1, zr, vp, -dik)
        zij(xm, zf, zm, 0, vp)
        B.vlak("baksteen", [st.p(c + s * u, zf, d) for u, d in ((xm, 0), (xm, vp), (W, vp), (W, 0))][::s])
        kraag(B, st, c + s * W1, s, zk0, zk1, W - W1, dik, vp)
        # de achterkant, voor zover die boven het dwarsdak uitkomt
        xk, zk = r["dwarsdak_knik_m"]
        nok = r["hoogte_dwarsnok_m"]

        def dak(x):
            hw, zg = r["dwarsdak_half_m"], r["dwarsdak_goot_m"]
            return zg + (hw - x) * (zk - zg) / (hw - xk) if x > xk else nok - x * (nok - zk) / xk
        for (xo, zo), (xi, zi) in (((W, zr), (xa, zr)), ((xa, zr), (xs, zs0)), ((xs, zs1), (xd, zs1)), ((xd, zs1), (tb, zt))):
            B.vlak("baksteen", [st.p(c + s * x, z, -dik) for x, z in ((xo, dak(xo) - .1), (xo, zo), (xi, zi), (xi, dak(xi) - .1))][::s])
        B.vlak("baksteen", [st.p(c + s * x, z, -dik) for x, z in ((W, zk1), (W, dak(W)), (W1, dak(W1)), (W1, zk1))][::s])
    B.vlak("baksteen", [st.p(c + x, z, -dik) for x, z in ((tb, dak(tb) - .1), (tb, zt), (-tb, zt), (-tb, dak(tb) - .1))])

    gevelklok(B, sn, c, r["klok_hoogte_m"], r["klok_straal_m"])
    if B.detail == 0:
        return

    # flanken: boogfries boven de hoge vensters en de waterlijst waarop de nissen staan
    for s in (-1, 1):
        px = r["penanten"][0]["x"][0]
        ua, ub = sorted((c + s * xm, c + s * px))
        la, lb = sorted((c + s * xm, c + s * px))
        boogfries(B, st, ua, ub, zf, stap=(ub - ua) / 8, d=vp)
        B.sdoos(sb, "natuursteen", la, lb, zw, zw + 0.15, 0, 0.13)
        B.sdoos(sb, "natuursteen", la, lb, zw - 0.08, zw, 0, 0.07)
    # zuiltjes tussen de nissen
    if fijn:
        nis = sorted(r["nissen"])
        for s in (-1, 1):
            for (xa_, ta), (xb, tb_) in zip(nis[:-1], nis[1:]):
                u = c + s * (xa_ + xb) / 2
                B.sdoos(sb, "natuursteen", u - 0.04, u + 0.04, zw + 0.15, min(ta, tb_) - 0.25, 0, 0.05)
                B.sdoos(sb, "natuursteen", u - 0.07, u + 0.07, zw + 0.15, nv + 0.12, 0, 0.08)
                B.sdoos(sb, "natuursteen", u - 0.07, u + 0.07, min(ta, tb_) - 0.25, min(ta, tb_) - 0.13, 0, 0.08)
    # middenvak: boogfries en lekdorpel, stijlen met natuurstenen blokken tussen de drie vensters
    zl = r["balkonlijst_m"]
    boogfries(B, st, c - xm + 0.1, c + xm - 0.1, zm, stap=(2 * xm - .2) / 8, d=vp)
    B.sdoos(sb, "natuursteen", c - xm, c + xm, zl, zl + 0.16, 0, 0.16)
    B.sdoos(sb, "natuursteen", c - xm + .08, c + xm - .08, zl - 0.07, zl, 0, 0.08)
    if fijn:
        for s in (-1, 1):
            tussen = sorted((c + s * (gx - gb / 2), c + s * gbm / 2))
            buiten = sorted((c + s * (gx + gb / 2), c + s * (gx + gb / 2 + .2)))
            for (ua, ub), hoogten in ((tussen, ((gd - .02, gd + .34), (gd + 1.82, gd + 1.98), (gg - .1, gg + .52))),
                                      (buiten, ((gd - .02, gd + .24), (gg - .1, gg + .36)))):
                for za, zb in hoogten:
                    B.sdoos(sb, "natuursteen", ua, ub, za, zb, 0, 0.05)
        # hellende afzaat onder de vensters
        B.vlak("baksteen", [sb.p(c - xm + .1, zl + .16, .12), sb.p(c + xm - .1, zl + .16, .12), sb.p(c + xm - .1, gd, .0), sb.p(c - xm + .1, gd, .0)])
    # lijst onder de rij kleine nissen
    zb = r["topnis_voet_m"]
    B.sdoos(sb, "natuursteen", c - 1.2, c + 1.2, zb - 0.2, zb - 0.05, 0, 0.1)

    # deklijsten langs de schuine zijden, schouders met pinakel, beelden op de hoeken
    for s in (-1, 1):
        afdek(B, sb, (c + s * xa, zr), (c + s * xs, zs0), d0=-dik - vp - .04)
        afdek(B, sb, (c + s * xd, zs1), (c + s * tb, zt), d0=-dik - vp - .04)
        # het blok op de schouder springt buiten de schuine zijde uit
        xb = r["schouderblok_x_m"]
        ua, ub = sorted((c + s * xd, c + s * (xb + 0.06)))
        B.sdoos(sb, "baksteen", *sorted((c + s * (xs - .3), c + s * xb)), zs0 + .1, zs1, -dik - vp, 0.02, rug=True)
        for z in (zs0 + .1, zs0 + .5):
            B.sdoos(sb, "natuursteen", *sorted((c + s * (xs - .14), c + s * (xb + .02))), z, z + .22, -dik - vp - .02, 0.05, rug=True)
        B.sdoos(sb, "natuursteen", ua - 0.05, ub + 0.05, zs1 - .02, zs1 + 0.12, -dik - vp - .08, 0.14, rug=True)
        kruisbloem(B, sb, c + s * r["schouderpinakel_x_m"], zs1 + 0.12, r["schouderpinakel_top_m"] - zs1 - 0.12, d_mid=-0.2, b=0.34)
        B.sdoos(sb, "natuursteen", *sorted((c + s * xa, c + s * (W + .05))), zr - 0.09, zr + .02, -dik - vp - .05, 0.08, rug=True)
        hoekbeeld(B, sb, c + s * (W - 0.55), zr + .02, s)

    st = sb
    # bekroning: blok met medaillon, twee kruisbloemen, voetstuk en leeuw
    zk, zv, zleeuw = r["hoogte_blok_m"], r["hoogte_bekroning_m"], r["hoogte_leeuw_m"]
    bb = r["blok_breedte_m"] / 2
    B.sdoos(st, "baksteen", c - bb, c + bb, zt, zk, -0.6, 0.1, rug=True)
    for zz in (zt, zt + 0.42, zk - 0.36):
        B.sdoos(st, "natuursteen", c - bb - 0.02, c + bb + 0.02, zz, zz + 0.14, -0.62, 0.12, rug=True)
    B.sdoos(st, "natuursteen", c - bb - 0.12, c + bb + 0.12, zk - 0.02, zk + 0.15, -0.7, 0.22, rug=True)
    schijf(B, st, "natuursteen", c, (zt + zk) / 2 - 0.02, 0.34, 0.13, 16)
    schijf(B, st, "roet", c, (zt + zk) / 2 - 0.02, 0.2, 0.135, 16)
    for s in (-1, 1):
        kruisbloem(B, st, c + s * r["kruisbloem_x_m"], zk + 0.15, r["kruisbloem_top_m"] - zk - 0.15, d_mid=-0.2, b=0.22)
    B.sdoos(st, "baksteen", c - 0.32, c + 0.32, zk + 0.15, zv - 0.12, -0.55, 0.05, rug=True)
    B.sdoos(st, "natuursteen", c - 0.38, c + 0.38, zv - 0.12, zv, -0.6, 0.1, rug=True)
    B.sdoos(st, "natuursteen", c - 0.34, c + 0.34, zk + 0.5, zk + 0.62, -0.57, 0.07, rug=True)
    leeuw(B, st.__class__(st.p(c, 0, -0.1), st.n), zv, zleeuw)
