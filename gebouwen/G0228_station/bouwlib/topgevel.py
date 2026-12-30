"""De voorgevel van het middenrisaliet met de topgevel, naar F33027 en GN8178.

Opbouw van onder naar boven: deuren en hoge halvensters, een fries met kopjes op de flanken,
het roosvenster in het midden, een waterlijst met daarboven vijf klimmende nissen per
flank, in het midden een zelfde fries, een balkonlijst en drie vensters, bovenin een rij
kleine nissen, en als bekroning een blok met medaillon, twee kruisbloemen en de leeuw.
De omtrek heeft rechte schuine zijden met halverwege één schouder met pinakel.
De penanten voor de gevel en de getrapte dagkanten van de ingangen staan in penanten.py.

De maten staan in gebouw.toml bij het bouwdeel middenrisaliet; wat hier als getal staat
is profilering (dikte van lijsten, breedte van zuiltjes) zonder eigen bron.
"""
import math

from . import fries
from .beelden.bekroning import D_HART, bekroning, ezelsrug, schouder
from .beelden.fabeldier import fabeldier
from .beelden.klei import zet
from .uurwerk import gevelklok
from .penanten import fijn as is_fijn, kraag
from .perrongevel import _Boog, _lagen, _tussen
from .pleinramen import halfvenster, onderopening, tweelicht
from .geo import Z, gedraaid, gevel, nisbanden, pinakel as rechte_pinakel, voor
from .vensters import boogveld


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


def topfries(B, st, a, b, n, k, t, d):
    """Een fries op een topgevel, van a tot b en van de lichte band op k tot t, d voor de muur: dezelfde nissen met kopjes als onder de goten
    (F4). De lichte kijker en het webmodel houden een rij rondbogen."""
    if is_fijn(B) and B.rijk:
        fries.rij(B, fries.naar_voren(st, d), a, b, n, k, t, d)
    else:
        boogfries(B, st, a, b, t, stap=(b - a) / n, d=d)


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


def hoekbeeld(B, st, c, s, W, xa, z0):
    """Gevleugeld fabeldier met schild op zijn voetplaat, op de schouder aan kant s; het linker is het spiegelbeeld (A2.2.2)."""
    if B.detail == 0:
        return
    a, b = sorted((c + s * (xa + 0.02), c + s * (W + 0.07)))      # de plaat houdt op bij de voet van de schuine rand (F65727)
    B.sdoos(st, "hardsteen", a, b, z0 - 0.01, z0 + 0.08, 2 * D_HART + 0.02, 0.05, rug=True)
    # In 1893 was de steen licht (F65727); op GN8177 (ca. 1930) is het dier donkerder dan de banden en de pinakels op de schouders.
    if B.detail >= 2 and B.rijk and not getattr(B, "web", False):
        from mathutils import Matrix
        from .beelden import vleugel18
        from .perron.staal import beeld, zet as plaats

        def dier():
            v, f = vleugel18.vorm()
            if s < 0:
                v[:, 0] *= -1
                f = f[:, ::-1]
            return v, f

        vorm = "vleugel18_" + ("links" if s < 0 else "rechts")
        beeld(B, "steen_zwart", vorm, dier)
        groep = next(k for k, laag in B.delen.items() if laag is B.v)
        naam = groep + "." + vorm
        stand = Matrix((st.u, -st.n, (0, 0, 1))).transposed().to_4x4()
        stand.translation = st.p(c + s * 5.0, z0 + 0.08, D_HART)
        plaats(B, naam, vorm, stand)

        def duid(objs):
            objs[naam]["betrouwbaarheid"] = "C"

        B.na_objecten.append(duid)
        return
    doel = 5000 if is_fijn(B) else 1800 if B.detail >= 2 else 500
    net = fabeldier(doel=doel) if B.detail >= 2 else fabeldier(stap=0.018, doel=doel, fijn=False)
    zet(B, st.__class__(st.p(c + s * 5.0, z0 + 0.08, D_HART), st.n), "steen_zwart", net, spiegel=s < 0)


def kruisbloem(B, st, uc, z0, h, d_mid=-0.1, b=0.2):
    """Pinakel met kruisbloem: schacht, spits en twee paar armen."""
    o = st.p(uc, 0, d_mid)
    rechte_pinakel(B, o.x, o.y, z0, b, h * 0.82)
    if B.detail >= 2:
        for (zz, bb) in ((z0 + h * 0.72, 0.2), (z0 + h * 0.86, 0.13)):
            B.sdoos(st, "natuursteen", uc - bb, uc + bb, zz, zz + 0.07, d_mid - 0.04, d_mid + 0.04, rug=True)
            B.sdoos(st, "natuursteen", uc - 0.04, uc + 0.04, zz, zz + 0.07, d_mid - bb, d_mid + bb, rug=True)
        B.sdoos(st, "natuursteen", uc - 0.035, uc + 0.035, z0 + h * 0.8, z0 + h, d_mid - 0.035, d_mid + 0.035, rug=True)


def roosvlak(B, st, c, voet, zk, rk, ring, half, nis, lagen, diep):
    """Het vlak in de nis achter en om de ring van de klok. Onder de ring is het open, voor het middelste venster (pleinramen.tweelicht)."""
    vol = is_fijn(B)
    n, bh = 24 if vol else 8, nis["breedte_m"] / 2
    boog = _Boog.licht(bh, nis["geboorte_m"], nis["boog_m"])
    kleur = [[z, z + h] for z, h, _, _ in lagen]
    for s in (-1, 1):                               # de smalle strook naast het venster, met de speklagen
        for z0, z1, mat in _lagen(kleur, voet - .02, boog.geboorte()):
            B.vlak(mat, [st.p(c + s * u, z, 0) for u, z in ((half, z0), (bh, z0), (bh, z1), (half, z1))][::s])
        B.vlak("baksteen", [st.p(c + s * u, z, 0) for u, z in ((half, boog.geboorte()), (bh, boog.geboorte()), (half, boog.z(half)))][::s])
    rond = [math.sin(math.pi * (i / n - .5)) for i in range(n + 1)]
    sp = st.__class__(st.p(c, 0, 0), st.n)
    binnen = [q * rk for q in rond]
    _tussen(B, sp, "baksteen", binnen, lambda u, _: zk + math.sqrt(max(0, rk * rk - u * u)), lambda u, _: boog.z(u) + .03, 0)   # iets achter de rand van de nis
    _tussen(B, sp, "baksteen", binnen, lambda u, _: zk - math.sqrt(ring * ring - u * u), lambda u, _: zk - math.sqrt(max(0, rk * rk - u * u)), 0)
    for s in (-1, 1):
        us = sorted(s * (rk + (ring - rk) * i / 3) for i in range(4))
        _tussen(B, sp, "baksteen", us, lambda u, _: zk - math.sqrt(max(0, ring * ring - u * u)), lambda u, _: boog.z(u) + .03, 0)   # iets achter de rand van de nis
    seg = 32
    pts = [(rk * math.sin(2 * math.pi * k / seg), zk + rk * math.cos(2 * math.pi * k / seg)) for k in range(seg)]
    for (a, b), (e, f) in zip(pts, pts[1:] + pts[:1]):
        B.vlak("natuursteen" if b + f < 2 * (zk - .37 * rk) else "baksteen", [sp.p(a, b, 0), sp.p(e, f, 0), sp.p(e, f, -diep), sp.p(a, b, -diep)])
    B.vlak("glas_lood", [sp.p(u, z, -diep) for u, z in pts[::-1]])


def risalietgevel(B, st, r, vloer, deur_h, band_onder, onder_luifel):
    """Bouwt de hele voorgevel van het risaliet. st ligt in het vlak tussen de penanten (u = x).

    De topgevel (sb) begint boven de boogfriezen, is breder dan de wand eronder en ligt iets naar voren.
    onder_luifel: de maten van de lichten en deuren achter de getrapte dagkanten.
    """
    W0, W1 = r["x_links_m"], r["x_rechts_m"]
    c = (W0 + W1) / 2
    W = r["topgevel_x_m"]
    zr, zt = r["hoogte_lijst_m"], r["hoogte_top_m"]
    zw = r["waterlijst_m"]
    xa = r["voet_x_m"]
    xs, zs0, zs1, xd = r["schouder_x_m"], r["schouder_onder_m"], r["schouder_boven_m"], r["schouder_binnen_x_m"]
    tb = r["top_breedte_m"] / 2
    xm, xv = r["balkonlijst_x_m"], r["middenvak_x_m"]
    xp = r["penanten"][0]["x"][1]
    vp, dik = r["topgevel_voor_m"], r["topgevel_dik_m"]
    sb = st.__class__(st.p(0, 0, vp), st.n)
    stappen = r["dagkant_m"]
    fijn = B.detail >= 2

    # ---- onderbouw: ingangen met getrapte dagkant, hoge vensters en het ronde venster
    ops, ramen = [], []
    zgd, pd = r["dagkant_geboorte_m"], r["dagkant_boog_m"]
    for a in r["raamassen_m"]:
        ramen.append(halfvenster(a, r["raam_breedte_m"], r["raam_dorpel_m"], r["raam_geboorte_m"], r["raam_boog_m"], roeden=r["raam_roeden_m"], afzaat=r["raam_afzaat_m"]))
        ops.append(dict(u=a, b=2 * stappen[0][0], z0=vloer, z1=zgd, boog=pd, soort="blind", vulling="weg", dagkant="weg", sier=False))
    # Het middelste venster en het roosvenster liggen samen in één hoge boognis.
    rk, rn, zk = r["klok_straal_m"], r["roosnis"], r["klok_hoogte_m"]
    sn = st.__class__(st.p(0, 0, -rn["diepte_m"]), st.n)
    naast = [raam for raam in ramen if abs(raam["u"] - c) >= 0.01]
    ops += naast
    for raam in naast:
        tweelicht(B, st, {**raam, "glas_m": rn["diepte_m"] + r["raam_midden"]["glas_m"]}, band_onder[2:])     # drie vensters met het glas op één lijn (3211)
    rm = r["raam_midden"]
    tweelicht(B, sn, dict(u=c, b=2 * rm["half_m"], z0=r["raam_dorpel_m"], z1=zk, boog=1, roeden=r["raam_roeden_m"], afzaat=r["raam_afzaat_m"], roos={**rm, "klok": [zk, rk], "voet_m": r["raam_dorpel_m"]}), band_onder[2:])
    ops.append(dict(u=c, b=rn["breedte_m"], z0=r["raam_dorpel_m"], z1=rn["geboorte_m"], boog=rn["boog_m"], soort="blind", vulling="weg",
                    diepte=rn["diepte_m"], dorpel=True, omlijsting=rn["omlijsting"]))
    zf, zm = r["fries_onder_top_m"], r["fries_boven_top_m"]
    i0 = B.merk()
    hs = r["speklaag_hoogte_m"]
    band_f, band_m = r["speklagen_m"][-1], r["speklagen_top_m"][1]         # de lichte banden waar de friezen op staan
    onder_m = [(band_m - hs, hs, .025, "natuursteen")]
    for u0, u1, top, banden in ((W0, c - xm, zf, []), (c - xm, c + xm, zm, onder_m), (c + xm, W1, zf, [])):
        gevel(B, st, "baksteen", u0, u1, 0, top, ops, band_onder + banden)
    B.v[i0:] = [v for v in B.v[i0:] if v[0] != "weg"]
    if B.detail:
        roosvlak(B, sn, c, r["raam_dorpel_m"], zk, rk, rk + rm["ring_m"], rm["half_m"], rn, band_onder[2:], rm["glas_m"])
    for a in r["raamassen_m"]:
        onderopening(B, st, a, "risaliet", 3, onder_luifel, stappen, zgd, pd, band_onder[1:], vloer, deur_h)

    # ---- topgevel
    ops = []
    gd, gg = r["gevelraam_dorpel_m"], r["gevelraam_geboorte_m"]
    gx, gb, gbm = r["gevelraam_x_m"], r["gevelraam_breedte_m"], r["gevelraam_midden_breedte_m"]
    for s in (-1, 1):
        ops.append(dict(u=c + s * gx, b=gb, z0=gd, z1=gg, boog=0.35, glas="glas", delen=1, blok=False, dorpel=False, kalf=[gg, gd + 1.9], ring=0.16, sluit=0.07))
    ops.append(dict(u=c, b=gbm, z0=gd, z1=gg + 0.05, boog=0.45, glas="glas", delen=2, blok=False, dorpel=False, kalf=[gg + 0.05, gd + 1.9], ring=0.16, sluit=0.08))
    if fijn:
        # klimmende nissen op de flanken
        nb, nv = r["nis_breedte_m"], r["nis_voet_m"]
        for (x, top) in r["nissen"]:
            for s in (-1, 1):
                ops.append(dict(u=c + s * x, b=nb, z0=nv, z1=top - 0.18, boog=0.18, soort="blind", vulling="baksteen", diepte=0.2, blok=False, dorpel=False, ring=0.13, sluit=0.055))
        # rij kleine nissen bovenin
        tv = r["topnis_voet_m"]
        for (x, top) in r["topnissen"]:
            for s in ((-1, 1) if x > 0 else (1,)):
                ops.append(dict(u=c + s * x, b=r["topnis_breedte_m"], z0=tv, z1=top - 0.11, boog=0.11, soort="blind", vulling="baksteen", diepte=0.15, blok=False, dorpel=False, ring=0.07, sluit=0.03))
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
    knip_omtrek(B, i0, sb, [[(c - W, zk1), (c - xp, zk1), (c - xp, zf), (c - W, zf)], [(c + xp, zk1), (c + W, zk1), (c + W, zf), (c + xp, zf)],
                            [(c - W, zf), (c + W, zf), (c + W, zr), (c - W, zr)]] + omtrek[1:])
    for s in (-1, 1):
        # de zijkant, de onderkant en de wang naar het lager liggende middenvak
        def zij(u, z0, z1, d0, d1):
            B.vlak("baksteen", [st.p(c + s * u, z, d) for z, d in ((z0, d0), (z1, d0), (z1, d1), (z0, d1))][::s])
        zij(W, zk1, zr, vp, -dik)
        zij(xv, zf, zm, 0, vp)
        gevel(B, sb, "baksteen", *sorted((c + s * xv, c + s * xm)), zf, zm, [], lagen)          # de penant loopt gelijk door naast het middenvak
        B.vlak("baksteen", [st.p(c + s * u, zf, d) for u, d in ((xv, 0), (xv, vp), (W, vp), (W, 0))][::s])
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

    gevelklok(B, sn, c, r["klok_hoogte_m"], r["klok_straal_m"], rm["ring_m"], rm["glas_m"])
    if B.detail == 0:
        return

    # flanken: fries boven de hoge vensters en de waterlijst waarop de nissen staan
    for s in (-1, 1):
        ua, ub = sorted(c + s * x for x in r["flankfries_x_m"])
        la, lb = sorted(c + s * x for x in r["waterlijst_x_m"])
        topfries(B, st, ua, ub, 8, band_f, zf, vp)
        B.sdoos(sb, "natuursteen", la, lb, zw, zw + 0.15, 0, 0.13)
        B.sdoos(sb, "natuursteen", la, lb, zw - 0.08, zw, 0, 0.07)
    if fijn:
        # de vensters in de topgevel en de nissen eronder hebben een boogveld van siermetselwerk (F65727)
        for o in ops:
            blind = o.get("soort") == "blind"
            if not blind:       # lat onder het boogveld
                B.sdoos(sb, "kozijn", o["u"] - o["b"] / 2, o["u"] + o["b"] / 2, o["z1"] - 0.05, o["z1"] + 0.03, -0.28, -0.185)
            if o["b"] > 0.3:
                boogveld(B, sb, o["u"], o["b"], o["z1"], o["boog"], -o["diepte"] if blind else -0.2, "vlecht" if blind or o["u"] == c else "vlecht_recht", vlak=not blind)
        nisbanden(B, sb, [o for o in ops if o.get("soort") == "blind"], lagen)
    def zuil(u, z0, z1, r_, d):
        """Rond zuiltje van baksteen met de speklagen eromheen."""
        z = z0
        for za, h, _, mat in [q for q in lagen if z0 < q[0] and q[0] + q[1] < z1] + [(z1, 0, 0, "")]:
            B.staaf("baksteen", sb.p(u, z, d), sb.p(u, za, d), r_, 14)
            if h:
                B.staaf(mat, sb.p(u, za, d), sb.p(u, za + h, d), r_, 14)
            z = za + h

    # zuiltjes tussen de nissen: van baksteen, met de speklagen eromheen en een lichte voet en kop (F65727)
    if fijn:
        nis = sorted(r["nissen"])
        for s in (-1, 1):
            for (xa_, ta), (xb, tb_) in zip(nis[:-1], nis[1:]):
                u = c + s * (xa_ + xb) / 2
                kop = min(ta, tb_) - 0.25
                zuil(u, nv, kop, 0.06, -0.005)
                B.sdoos(sb, "natuursteen", u - 0.07, u + 0.07, zw + 0.15, nv + 0.12, 0, 0.08)
                B.sdoos(sb, "natuursteen", u - 0.07, u + 0.07, min(ta, tb_) - 0.25, min(ta, tb_) - 0.13, 0, 0.08)
    # middenvak: fries en lekdorpel, stijlen met natuurstenen blokken tussen de drie vensters
    zl = r["balkonlijst_m"]
    topfries(B, st, c - xv, c + xv, 8, band_m, zm, vp)
    B.sdoos(sb, "natuursteen", c - xm, c + xm, zl, zl + 0.16, 0, 0.16)
    B.sdoos(sb, "natuursteen", c - xm + .08, c + xm - .08, zl - 0.07, zl, 0, 0.08)
    if fijn:
        for s in (-1, 1):
            tussen = sorted((c + s * (gx - gb / 2), c + s * gbm / 2))
            buiten = sorted((c + s * (gx + gb / 2), c + s * (gx + gb / 2 + .15)))
            um = (tussen[0] + tussen[1]) / 2        # rond zuiltje op een lichte voet, met een kop en een blok tot tussen de bogen (F65727)
            zuil(um, gd + .15, gg - .2, .125, -.03)
            gedraaid(B, sb, um, -.03, "natuursteen", [(.125, gg - .22), (.145, gg - .2), (.145, gg - .17), (.128, gg - .14), (.15, gg), (0, gg)])
            B.sdoos(sb, "natuursteen", um - .14, um + .14, gd - .2, gd + .15, 0, .12)
            B.sdoos(sb, "natuursteen", *tussen, gg, gg + .5, 0, voor(B, .05, "blok"))
            B.sdoos(sb, "natuursteen", *buiten, gg - .1, gg + .45, 0, voor(B, .05, "blok"))
        # hellende afzaat onder de vensters
        B.vlak("baksteen", [sb.p(c - xm + .1, zl + .16, .12), sb.p(c + xm - .1, zl + .16, .12), sb.p(c + xm - .1, gd, .0), sb.p(c - xm + .1, gd, .0)])
    # lijst onder de rij kleine nissen
    zb = r["topnis_voet_m"]
    B.sdoos(sb, "natuursteen", c - 1.2, c + 1.2, zb - 0.2, zb - 0.05, 0, 0.1)

    # deklijsten langs de schuine zijden, schouders met pinakel, beelden op de hoeken
    for s in (-1, 1):
        ezelsrug(B, sb, c, s, (xa, zr), (xs, zs0), r["randstenen_onder_m"])
        ezelsrug(B, sb, c, s, (xd, zs1), (tb, zt), r["randstenen_boven_m"])
        schouder(B, sb, c, s, r)
        B.sdoos(sb, "steen_zwart", *sorted((c + s * xa, c + s * (W + .09))), zr - 0.08, zr, -dik - vp - .05, 0.07, rug=True)
        hoekbeeld(B, sb, c, s, W, xa, zr)

    bekroning(B, sb, r, c)
