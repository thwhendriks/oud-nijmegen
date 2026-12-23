"""De opbouw van het stationsgebouw uit de bouwdelen in gebouw.toml.

Elke functie bouwt één bouwdeel. De hoofdmaten komen uit gebouw.toml; wat hier
als getal staat is stijlinvulling (profielen, blokhoogten) zonder eigen bron.
"""
import math
from mathutils import Vector

from . import fries, hoekgevel, kammen, middenbouw_dak, noordgevel, penanten, sierankers, vensters
from .pleinluifel import luifel
from .pleinramen import halfvenster, tweelicht
from .dakkapel import HOUT, dakkapelletje
from .topgevel import afdek, boogfries, knip_omtrek, kruisbloem, risalietgevel, schijf
from .postingang import brievenbus, ingang, trechterpijp
from .geo import (Stelsel, Z, gevel, nisbanden, voor, speklagen, hoekblokken, kroonlijst, zadeldak_y, zadeldak_x,
                  nokkam, pinakel, toren)

VOOR = (0, -1, 0)
ACHTER = (0, 1, 0)
LINKS = (-1, 0, 0)
RECHTS = (1, 0, 0)
PLINT = (0.0, 1.0, 0.06, "hardsteen")


def plintbanden(m):
    """De plint is metselwerk met een lichte waterslag erop (F65726, F65727 en F65728), als twee banden voor gevel()."""
    onder, boven = m["waterslag_m"]
    return [(0.0, onder, 0.06, "baksteen"), (onder, boven - onder, 0.06, "natuursteen")]




def schoorsteen(B, x, y, z0, z1, b=0.75, d=0.6):
    B.doos("baksteen", x - b / 2, y - d / 2, z0, x + b / 2, y + d / 2, z1)
    if B.detail >= 1:
        z = z0 + 0.5
        while z < z1 - 0.3:
            B.doos("natuursteen", x - b / 2 - 0.02, y - d / 2 - 0.02, z, x + b / 2 + 0.02, y + d / 2 + 0.02, z + 0.14)
            z += 0.5
        B.doos("natuursteen", x - b / 2 - 0.08, y - d / 2 - 0.08, z1, x + b / 2 + 0.08, y + d / 2 + 0.08, z1 + 0.15)
        B.doos("roet", x - b / 4, y - d / 4, z1 + 0.15, x + b / 4, y + d / 4, z1 + 0.45)


def kraagschoorsteen(B, x, y, z0, m):
    """Schoorsteen van de hoekgebouwen naar 959-3207: een vierkante stam, een stenen kraag en een smallere schacht
    met afgeschuinde hoeken. Op de kraag staan stenen punten in de hoeken en tussen de rookkanalen (GN8177).

    m: stam en schacht als [maat in x, maat in y], kraag [onder, boven], punten (hoogte), kop [onder, boven],
    kanalen (aantal in x en in y), banden (onderkant van elke speklaag). Zijn onder en boven van de kraag gelijk,
    dan staat de schacht zonder kraag op de stam; stam_van is het materiaal van de stam.
    """
    if B.detail < 1:
        return
    (sx, sy), (bx, by) = m["stam_m"], m["schacht_m"]
    zk, zs = m["kraag_m"]
    ka, kb = m["kop_m"]
    (nx, ny), h = m["kanalen"], m["band_hoogte_m"]

    def blok(mat, a, b, za, zb):
        B.doos(mat, x - a / 2, y - b / 2, za, x + a / 2, y + b / 2, zb)

    blok(m.get("stam_van", "baksteen"), sx, sy, z0, zk)
    if zs > zk:
        blok("natuursteen", sx + 0.06, sy + 0.06, zk, zk + 0.12)
        blok("natuursteen", sx + 0.14, sy + 0.14, zk + 0.12, zs)
    else:
        B.vlak("natuursteen", [(x + a * sx / 2, y + b * sy / 2, zs) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    v, w = bx / nx, by / ny
    c = 0.29 * min(v, w)

    def omtrek(xc, yc, op=0.0):
        a, b, k = v / 2 + op, w / 2 + op, c + 0.4 * op
        return [(xc - a, yc - b + k), (xc - a + k, yc - b), (xc + a - k, yc - b), (xc + a, yc - b + k),
                (xc + a, yc + b - k), (xc + a - k, yc + b), (xc - a + k, yc + b), (xc - a, yc + b - k)]

    def schacht(mat, hart, za, zb, op=0.0, op2=None, dicht=False):
        o, q = omtrek(*hart, op), omtrek(*hart, op if op2 is None else op2)
        for i in range(8):
            j = (i + 1) % 8
            B.vlak(mat, [(*o[i], za), (*o[j], za), (*q[j], zb), (*q[i], zb)])
        if dicht:
            B.vlak(mat, [(*r, zb) for r in q])

    for xc, yc in ((x + (i - (nx - 1) / 2) * v, y + (j - (ny - 1) / 2) * w) for i in range(nx) for j in range(ny)):
        hart = (xc, yc)
        schacht("baksteen", hart, zs, ka)
        for z in m["banden_m"]:
            if z > zs:
                schacht("natuursteen", hart, z, z + h, 0.012)
        # kop: een uitstekende rand, een holle hals en een dekplaat, op de foto's zwart van het roet
        schacht("steen_zwart", hart, ka, ka + 0.07, 0.07)
        if penanten.fijn(B):
            B.vlak("steen_zwart", [(*r, ka + 0.07) for r in omtrek(*hart, 0.07)])
        schacht("steen_zwart", hart, ka + 0.07, kb - 0.07, 0.0, 0.035)
        schacht("steen_zwart", hart, kb - 0.07, kb, 0.05, dicht=True)
        B.vlak("roet", [(xc + a * v * 0.28, yc + b * w * 0.28, kb + 0.004) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        # punten op de kraag, tegen de afgeschuinde hoeken
        for a in (-1, 1):
            for b in (-1, 1):
                hoek = Vector((xc + a * v / 2, yc + b * w / 2, zs))
                p, q = hoek - Vector((0, b * c, 0)), hoek - Vector((a * c, 0, 0))
                top = (p + q) / 2 + Z * m["punten_m"]
                for r in ([hoek, p, top], [q, hoek, top]):
                    B.vlak("natuursteen", r if a * b < 0 else r[::-1])
    for z in m["banden_m"]:
        if z0 < z < zk:
            blok("natuursteen", sx + 0.03, sy + 0.03, z, z + h)


def topgevel(B, st, uc, breedte, z_voet, z_top, raam=None, banden=(), mat="baksteen",
             top_breedte=0.5, trappen=False, extra=(), trap_h=0.55, aanzet=None, schouder=None):
    """F5. Verticale kanten tot de aanzet, dan rechte deklijsten. Alleen D1/D2 vragen treden."""
    half, hb = breedte / 2, top_breedte / 2
    u0, u1 = uc - half, uc + half
    i0 = B.merk()
    ops = list(extra)
    if raam:
        ops.append(raam)
    gevel(B, st, mat, u0, u1, z_voet, z_top, ops, banden)
    za = z_voet if aanzet is None else aanzet
    dz, dx = z_top - za, half - hb
    if schouder:
        # Op 3206 draagt één gemetselde schouder per flank een tweede pinakel.
        xh, xs, zs, xb, zb = schouder
        knip_omtrek(B, i0, st, [
            [(u0, z_voet), (u1, z_voet), (u1, za), (u0, za)],
            [(uc - xh, za), (uc + xh, za), (uc + xs, zs), (uc - xs, zs)],
            [(uc - xs, zs), (uc + xs, zs), (uc + xs, zb), (uc - xs, zb)],
            [(uc - xb, zb), (uc + xb, zb), (uc + hb, z_top), (uc - hb, z_top)],
        ])
        lijsten = [(xh, za, xs, zs), (xb, zb, hb, z_top)]
    else:
        B.knip(i0, st.p(u1, za), st.u * dz + Z * dx)
        B.knip(i0, st.p(u0, za), st.u * (-dz) + Z * dx)
        lijsten = [(half, za, hb, z_top)]
    if B.detail >= 1 and trappen:
        n = max(3, int(dz / trap_h))
        for k in range(n):
            f0, f1 = k / n, (k + 1) / n
            for s in (-1, 1):
                ua = uc + s * (half - dx * f0)
                ub = uc + s * (half - dx * f1)
                lo, hi = sorted((ua, ub))
                B.sdoos(st, "natuursteen", lo - 0.05, hi + 0.05, za + dz * f0, za + dz * f1 + 0.12, -0.3, 0.06, rug=True)
    elif B.detail >= 1 and aanzet is not None:
        # Een expliciete aanzet onderscheidt F5 van de eenvoudige kopgevels bij de bijgebouwen.
        for x0, z0, x1, z1 in lijsten:
            for s in (-1, 1):
                afdek(B, st, (uc + s * x0, z0), (uc + s * x1, z1), dikte=0.16 if schouder else 0.12)
    else:
        B.sdoos(st, mat, u0, u1, z_voet, z_voet + 0.01, -0.3, 0)


def _nissen(uc, voet, maten):
    """Blinde rondbogen met terugliggend metselwerk, gespiegeld om de middenas."""
    return [dict(u=uc + s * x, b=b, z0=voet, z1=top - b / 2, boog=b / 2, soort="blind",
                 diepte=0.15, blok=False, dorpel=False, ring=0.13, sluit=min(0.07, 0.17 * b))
            for x, b, top in maten for s in (-1, 1)]


def _balkondeur(B, st, uc, b, z0, z1):
    """Smalle deur met bovenlicht en ijzeren hek. Het beslag is vereenvoudigd (C)."""
    kalf = z0 + (z1 - z0) * 0.72
    if B.detail >= 1:
        w = b / 2 + 0.12
        B.sdoos(st, "natuursteen", uc - w, uc + w, z0 - 0.13, z0, -0.24, 0.18)
        for z in (z0 + 0.1, z0 + 0.87):
            B.sdoos(st, "gietijzer", uc - w, uc + w, z, z + 0.04, 0.08, 0.13, rug=True)
        n = round(2 * w / 0.14)
        for k in range(n + 1):
            u = uc - w + 2 * w * k / n
            B.paal("gietijzer", *st.p(u, 0, 0.105).xy, z0, z0 + 0.93, 0.023 if k in (0, n) else 0.014, 4)
    if B.detail >= 2:
        # Verticale delen en twee gesmede gehengen onder het bovenlicht.
        n = round(b / 0.115)
        for k in range(1, n):
            u = uc - b / 2 + b * k / n
            B.sdoos(st, "kozijn", u - 0.009, u + 0.009, z0 + 0.06, kalf - 0.03, -0.18, -0.162)
        for z in (z0 + 0.43, kalf - 0.35):
            B.sdoos(st, "gietijzer", uc - b / 2 + 0.04, uc + b / 2 - 0.04, z, z + 0.043, -0.162, -0.14)
    return dict(u=uc, b=b, z0=z0, z1=z1, boog=b * 0.26, soort="deur", deur_h=kalf - z0,
                glas="glas", delen=2 if b > 0.8 else 1, kalf=[kalf, z1], blok=False,
                kozijnbreedte=0.05, ring=0.16, sluit=0.08, diepte=0.22)


def _torentje(B, st, uc, z, top, b, deksteen=None):
    """Vierkante voet, smallere schacht, leien kap en makelaar naar 3205 en 3206."""
    h, r = top - z, b / 2
    zm = deksteen if deksteen is not None else z + h * 0.29
    zk = zm + (top - zm) * 0.32
    o = st.p(uc, 0, -0.1)
    for breed, onder, boven, mat in (
            (r, z, zm, "baksteen"), (r * 1.14, zm - 0.12, zm, "natuursteen"),
            (r * 0.57, zm, zk, "baksteen"), (r * 0.76, zk - 0.08, zk, "natuursteen")):
        B.sdoos(st, mat, uc - breed, uc + breed, onder, boven, -0.1 - breed, -0.1 + breed, rug=True)
    if B.detail >= 2:
        for s in (-1, 1):
            u = uc + s * (r - 0.055)
            B.sdoos(st, "natuursteen", u - 0.055, u + 0.055, z, zm - 0.12, r - 0.105, r - 0.07)
    voet = [st.p(uc + s * r * 0.76, zk, -0.1 + t * r * 0.76) for s, t in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
    for a, b_ in zip(voet, voet[1:] + voet[:1]):
        B.vlak("lei", [a, b_, st.p(uc, z + h * 0.92, -0.1)])
    B.paal("gietijzer", o.x, o.y, z + h * 0.8, top, 0.04, 8, r1=0.018)
    B.ring("gietijzer", o.x, o.y, 0.035, top - 0.22, 0.1, top - 0.14, 8)
    B.ring("gietijzer", o.x, o.y, 0.1, top - 0.14, 0.018, top - 0.04, 8)
    if B.detail >= 2:
        # Gebogen ijzers op het kapje, de kleine krullen op 3205 versimpeld.
        for s in (-1, 1):
            lijn = [st.p(uc + s * r * x, zk + (top - zk) * f, -0.1)
                    for x, f in ((0.57, 0.12), (0.77, 0.39), (0.63, 0.50), (0.34, 0.41))]
            for a, b_ in zip(lijn, lijn[1:]):
                B.staaf("gietijzer", a, b_, 0.024)


def _sieranker(B, st, u, z, r):
    """Gesmeed anker met een open rozet onder de bekroning (profiel C)."""
    if B.detail < 2:
        return
    m = "gietijzer"
    B.staaf(m, st.p(u, z - 1.8 * r, 0.075), st.p(u, z + 1.5 * r, 0.075), 0.018)
    B.staaf(m, st.p(u, z), st.p(u, z, 0.10), 0.035)
    schijf(B, st, m, u, z, 0.32 * r, 0.10, seg=12)
    for k in range(8):
        a = k * math.pi / 4
        punten = [st.p(u + r * f * math.cos(a + v), z + r * f * math.sin(a + v), 0.08)
                  for f, v in ((0.18, 0), (0.65, -0.34), (1, 0), (0.65, 0.34))]
        for p, q in zip(punten, punten[1:] + punten[:1]):
            B.staaf(m, p, q, 0.014)


def _dakhuis(B, st, uc, deel, z0, dak_begin, dak_diepte, dak_nok, kap_voet=None, vak=None, breedte=None):
    """F5 op de vleugels en hoekgebouwen. De wangen sluiten aan op het hoofddak.

    kap_voet: hoogte van de dakrand als het dakhuis onder de doorlopende nok van een hoekgebouw ligt (A7.6). Zijn
    dak ligt dan in het vlak van de lange schilden en de wangen zijn van leien (GN8177, F33189, HUA 809779).
    vak, breedte: het veld onder het fries en het dakhuis met de lisenen, als [van, tot] (zie fries.onder_dakhuis)."""
    breed, za = deel["topgevel_breedte_m"], deel["topgevel_aanzet_m"]
    op = deel["topgevel_opening"]
    # Op 3207 loopt de nok vrijwel horizontaal tot tegen de voet van het torentje.
    hoek = "topgevel_voet_torentje_m" in deel
    zt = deel.get("topgevel_voet_torentje_m", deel["topgevel_hoogte_m"])
    zd = op["dorpel_m"]
    half = breed / 2
    voet = 0.9 if hoek else 0.72
    # Neem het overstek weg tot achter het kozijn. De rest van het dak blijft liggen.
    knip_buiten(B, dak_begin, [(st.p(uc, 0, -0.36), -st.n),
                               (st.p(uc - half, 0), -st.u), (st.p(uc + half, 0), st.u)])
    deur = _balkondeur(B, st, uc, op["breedte_m"], zd, op["boven_m"])
    nissen = _nissen(uc, zd, deel["topgevel_nissen"])
    banden = penanten.banden(deel["topgevel_speklagen_m"], deel["topgevel_speklaag_hoogte_m"])
    topgevel(B, st, uc, breed, z0, zt, deur, banden,
             top_breedte=voet, extra=nissen + (fries.gat_dakhuis(B, deel["fries_dakhuis"], vak, z0) if vak else []), aanzet=za)
    # Beide dakschilden lopen terug tot de knik of nok. Laat ook de wangen
    # met de nok meelopen, zodat de vier hoekpunten van elk schild in één vlak liggen.
    voor = zt - 0.12
    goot = za - (0.45 if hoek else 0.1)
    if kap_voet is not None:
        voor, goot = dak_nok, kap_voet
    achter = goot + dak_nok - voor
    for s in (-1, 1):
        u = uc + s * half
        if kap_voet is not None:
            zo = z0 - 0.15          # tot onder de bodem van de bakgoot
            zij = [st.p(u, zo, -0.3), st.p(u, zo, -dak_diepte), st.p(u, goot, -dak_diepte), st.p(u, goot, -0.3)]
            B.vlak("lei", zij if s > 0 else zij[::-1])
            if B.detail >= 1:       # zinken gootje langs de dakrand
                B.sdoos(st, "zink", *sorted((u, u + s * 0.1)), goot - 0.06, goot + 0.08, -dak_diepte, -0.3, rug=True)
        wang = [st.p(u, z0), st.p(u, z0, -dak_diepte), st.p(u, achter, -dak_diepte), st.p(u, goot)]
        muur = wang if kap_voet is None else [st.p(u, zo), st.p(u, zo, -0.3), st.p(u, goot, -0.3), wang[3]]
        B.vlak("baksteen", muur if s > 0 else muur[::-1])
        begin = 0 if kap_voet is None else -0.29        # het doorlopende dak begint achter de topgevel
        lei = [st.p(u, goot, begin), wang[-2], st.p(uc, dak_nok, -dak_diepte), st.p(uc, voor, begin)]
        B.vlak("lei", lei if s > 0 else lei[::-1])
        # Kop en rug van het uitstekende metselwerk langs de schuine lijst.
        rug = [st.p(u, za, -0.3), st.p(uc + s * voet / 2, zt, -0.3),
               st.p(uc, zt, -0.3), st.p(uc, voor - 0.25, -0.3), st.p(u, goot - 0.25, -0.3)]
        B.vlak("baksteen", rug[::-1] if s > 0 else rug)
        rand = [wang[-1], st.p(u, za), rug[0], st.p(u, goot + 0.3 * (achter - goot) / dak_diepte, -0.3)]
        B.vlak("baksteen", rand[::-1] if s > 0 else rand)
    if B.detail == 0:
        return
    _torentje(B, st, uc, zt, deel["topgevel_pinakel_m"], voet, deel["topgevel_hoogte_m"] if hoek else None)
    # De witte speklagen lopen op GN8178 ook door het metselwerk achter in de nissen.
    nisbanden(B, st, nissen, banden)
    _sieranker(B, st, uc, zt - 0.34, 0.29)
    if not deel.get("topgevel_deur"):       # boven de postingang ligt de lijst lager: bouwlib/postingang.py
        B.sdoos(st, "natuursteen", uc - half, uc + half, zd - 0.18, zd - 0.05, 0, 0.10)
    for s in (-1, 1):
        u = uc + s * (half - 0.09)
        B.sdoos(st, "natuursteen", u - 0.17, u + 0.17, za - 0.46, za, -0.23, 0.08, rug=True)
        B.sdoos(st, "natuursteen", u - 0.22, u + 0.22, za, za + 0.11, -0.28, 0.14, rug=True)
        if "topgevel_schouder_m" in deel:
            onder, boven = deel["topgevel_schouder_m"]
            o = st.p(u, 0, 0.15)
            pinakel(B, o.x, o.y, onder, 0.16, boven - onder, bol=False)
        _sieranker(B, st, u - s * 0.19, za - 0.36, 0.18)
    if vak:
        fries.onder_dakhuis(B, st, deel["fries_dakhuis"], vak, breedte, z0)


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
    lagen = penanten.banden(m["speklagen_m"], m["speklaag_hoogte_m"])
    plint = plintbanden(m)
    banden = plint + lagen
    zdeur = vl + m["deur_hoogte_m"]

    def ops_zij(assen, kant):
        o = []
        for a in assen:
            o.append(halfvenster(a, m["raam_breedte_m"], m["raam_dorpel_m"], m["raam_geboorte_m"], m["raam_boog_m"]))
            tweelicht(B, st, o[-1], lagen)
        for (a, soort) in m["begane_grond_voor"]:
            if (a < 0) != (kant < 0):
                continue
            if soort == "deur":
                o.append(dict(u=a, b=m["deur_breedte_m"], z0=vl, z1=m["bovenlicht_top_m"], soort="deur", glas="glas_lood", delen=2, deur_h=m["deur_hoogte_m"], kalf=[zdeur + 0.12], blok=False))
            else:
                o.append(dict(u=a, b=m["bg_raam_breedte_m"], z0=m["bg_raam_dorpel_m"], z1=m["bovenlicht_top_m"], glas="glas_lood", delen=2, kalf=[zdeur + 0.12], blok=False))
        return o

    f = m["fries"]          # de gevels lopen tot de voet van het fries
    d, zf = f["diep_m"], f["voet_m"]
    gevel(B, st, "baksteen", xl, rl, 0, zf, ops_zij(m["raamassen_links_m"], -1), banden)
    gevel(B, st, "baksteen", rr, xr, 0, zf, ops_zij(m["raamassen_rechts_m"], 1), banden)
    lis, voorvlak = [a["x"] for a in m["penanten"]], fries.naar_voren(st, d)
    fries.goot(B, voorvlak, xl - d, rl, f, fries.tussen(lis, f["nissen_links"], b=rl), ("hoek", "muur"))
    fries.goot(B, voorvlak, rr, xr + d, f, fries.tussen(lis, f["nissen_rechts"], a=rr), ("muur", "hoek"))
    for a in m["penanten"]:
        penanten.arm(B, st, *a["x"], a["uitsteek_m"], a["versnijding_m"], zf, lagen, m["penant_plint"])

    # zijgevels: beneden de scheidingsmuur met de vleugel, erboven de vrije kopgevel
    sl = Stelsel((xl, dp, 0), LINKS)   # u = -y, van achter naar voren
    gevel(B, sl, "baksteen", 0, dp, 0, zf, [], banden)
    za_, zb_, n_ = f["nissen_zij"]
    fries.goot(B, fries.naar_voren(sl, d), -d, dp + d, f, [(dp - zb_, dp - za_, n_)], ("hoek", "hoek"))
    a = m["zijarm_links"]
    penanten.arm(B, sl, dp - a["y"][1], dp - a["y"][0], a["uitsteek_m"], a["versnijding_m"], zf, lagen, m["penant_plint"])
    sr_ = Stelsel((xr, 0, 0), RECHTS)
    gevel(B, sr_, "baksteen", 0, dp, 0, zf, [], banden)
    fries.goot(B, fries.naar_voren(sr_, d), -d, dp + d, f, [(za_, zb_, n_)], ("hoek", "hoek"))

    # het dak: twee kappen met een zakgoot ertussen (959-3204, doorsnede GH), zie middenbouw_dak.py
    dak = middenbouw_dak.Dak(m, r)
    middenbouw_dak.hoofddak(B, dak)
    zw_, hw = r["dwarsdak_goot_m"], r["dwarsdak_half_m"]
    xm = (rl + rr) / 2

    # bordessen: één voor het risaliet en één voor elke zij-ingang
    if B.detail >= 1:
        n, aan = m["treden"], m["aantrede_m"]
        p = max(a["uitsteek_m"][0] for a in r["penanten"]) + r["penant_plint"]["uitsteek_m"]
        # De vloer loopt tussen de penanten door tot de deuren.
        penanten.bordes(B, xm - m["stoep_x_m"], xm + m["stoep_x_m"], -rv + r["dagkant_m"][-1][1],
                        -m["stoep_diepte_m"], vl, n, aan, y_treden=-rv - p)
        for (x0, x1) in m.get("zijstoepen_x_m", []):
            penanten.bordes(B, x0, x1, 0, -m["zijstoep_diepte_m"], vl, n, aan,
                            opzij=m["zijstoep_aantrede_opzij_m"])

    # ---- risaliet met topgevel
    B.kies("middenrisaliet")
    sr = Stelsel((0, -rv, 0), VOOR)
    lagen = penanten.banden(r["speklagen_m"], r["speklaag_hoogte_m"])
    risalietgevel(B, sr, r, vl, m["deur_hoogte_m"], plint + lagen)
    for s in (-1, 1):
        for a in r["penanten"]:
            penanten.arm(B, sr, *sorted(xm + s * x for x in a["x"]), a["uitsteek_m"], a["versnijding_m"],
                         r["waterlijst_m"] - 0.1, lagen, r["penant_plint"])
    # zijwanden van het uitspringende deel: dicht, met een blinde nis en een eigen goot
    zn_, za = r["zijnis"], r["zijarm"]
    ug = r["dwarsgoot_achter_m"]
    for s2, richt in ((Stelsel((rl, 0, 0), LINKS), -1), (Stelsel((rr, 0, 0), RECHTS), 1)):
        # u = 0 in het vlak van de voorgevel van de middenbouw; links loopt u naar het plein, rechts ervandaan
        def uu(a, b):
            return (a, b) if richt < 0 else (-b, -a)
        nis = dict(u=-richt * zn_["hart_m"], b=zn_["breedte_m"], z0=zn_["dorpel_m"], z1=zn_["geboorte_m"], boog=zn_["boog_m"],
                   soort="blind", vulling="baksteen", diepte=zn_["diepte_m"], dorpel=True, blok=False)
        f = r["fries"]
        zf, (na, nb, n), (oa, ob, oz) = f["voet_m"], f["nissen"], f["doorlaat"]
        gevel(B, s2, "baksteen", *uu(0, rv), 0, zf, [nis], plint + [q for q in lagen if q[0] + q[1] < zf - 0.3])
        gevel(B, s2, "baksteen", *uu(-ug, 0), zg - 0.5, zf)
        fries.goot(B, fries.naar_voren(s2, f["diep_m"]), *uu(-ug, rv - r["topgevel_dik_m"]),
                   {**f, "doorlaat": [(*uu(oa, ob), oz)]}, [(*uu(na, nb), n)],
                   ("recht", "muur")[::-richt], rand=hw + rl - f["diep_m"], band=True)
        penanten.arm(B, s2, *uu(rv - za["diepte_m"][1], rv - za["diepte_m"][0]), za["uitsteek_m"], za["versnijding_m"],
                     r["kraag_m"][0], lagen, r["penant_plint"])
    # dwarsdak van de topgevel aan het plein tot die aan het perron, tot aan de kappen
    ya = dp + ach.get("voorsprong_m", 0.0)
    middenbouw_dak.dwarskap(B, dak, -rv + r["topgevel_dik_m"], ya, ug, -rv + 0.4, ya - 0.4)

    # ---- traptoren
    B.kies("traptoren")
    vl_ = D["rechtervleugel"]
    toren(B, t["x_m"], t["y_m"], t["straal_m"], t["hoogte_kraag_m"], t["hoogte_goot_m"], t["hoogte_spits_m"], t["hoogte_top_m"], r_boven=t["straal_boven_m"],
          m=t, kap=dak, vleugeldak=(vl_["dakvoet_m"], (vl_["knik_y_m"][0], vl_["hoogte_knik_m"])))


def dakprofiel(w):
    """Het gebroken dak als lijn van punten (y, z), van de voet aan het plein tot de voet aan het perron."""
    zk = w["hoogte_knik_m"]
    kv, ka = w["knik_y_m"]
    return [w["dakvoet_m"], (kv, zk), (w["nok_y_m"], w["hoogte_nok_m"]), (ka, zk), *w["dakvoet_achter_m"]]


def gebroken_kap(B, x0, x1, lijn, roef=None):
    """Steile leien vlakken aan plein en perron, daartussen flauw zink met roeven (HUA 809779)."""
    for k, ((ya, za), (yb, zb)) in enumerate(zip(lijn, lijn[1:])):
        B.vlak("zink" if k in (1, 2) else "lei", [(x0, ya, za), (x1, ya, za), (x1, yb, zb), (x0, yb, zb)])
    if B.detail < 2 or not roef:
        return
    eerste, stap = roef
    x = eerste - stap * math.floor((eerste - x0 - 0.1) / stap)
    top = Vector((0, 0, 0.05))
    while x < x1 - 0.1:
        for a, b in ((lijn[1], lijn[2]), (lijn[2], lijn[3])):
            p, q = Vector((x, *a)), Vector((x, *b))
            for s in (-1, 1) if penanten.fijn(B) else (-1,):
                e = Vector((s * 0.03, 0, 0))
                v = [p + e, q + e, q + top, p + top]
                B.vlak("zink", v[::-1] if s > 0 else v)
        x += stap
    if not penanten.fijn(B):
        return
    y, z = lijn[2]
    for s in (-1, 1):
        d = 0.18 * (z - lijn[1][1]) / (y - lijn[1][0])
        v = [(x0, y, z + 0.06), (x1, y, z + 0.06), (x1, y + s * 0.18, z - d + 0.03), (x0, y + s * 0.18, z - d + 0.03)]
        B.vlak("zink", v if s > 0 else v[::-1])


def dakpijp(B, x, y, z0, z1, r, kap=0.0):
    """Zinken ontluchtingspijp op het dak, met of zonder kapje."""
    if B.detail < 1:
        return
    seg = 8 if penanten.fijn(B) else 4
    B.paal("zink", x, y, z0, z1, r, seg)
    if kap:
        B.ring("gietijzer", x, y, kap, z1, 0.0, z1 + 0.09, seg)
        B.schijf("gietijzer", x, y, kap, z1, seg)
    else:
        B.schijf("zink", x, y, r, z1, seg)


def _risaliet_venster(B, sg, uc, w, ops, lagen, top, diep):
    """As met het topgeveltje in de linkervleugel: een venster in een diepe, getrapte dagkant tussen twee voetblokken (959-3205)."""
    m, half = w["risaliet"], w["topgevel_breedte_m"] / 2
    za, zb, uit = m["waterslag_m"]
    hoekgevel._paneel(B, sg, uc - half, uc + half, 0, top, ops, [(za, zb - za, uit, "natuursteen")] + lagen)
    for s in (-1, 1):
        wang = [sg.p(uc + s * half, 0, -diep), sg.p(uc + s * half, 0, 0), sg.p(uc + s * half, top, 0), sg.p(uc + s * half, top, -diep)]
        B.vlak("baksteen", wang[::-1] if s > 0 else wang)
        a, b = sorted((uc + s * m["voetblok_binnen_m"], uc + s * half))
        p, z0, z1 = m["plint"]["uitsteek_m"], m["plint"]["hoogte_m"], m["plint"]["schouder_m"]
        ua, ub = (a, b + p) if s > 0 else (a - p, b)
        B.sdoos(sg, "baksteen", ua, ub, 0, z0, -diep, p)
        penanten._schuin(B, sg, "natuursteen", (ua, ub, z0, p), (a, b, z1, 0))
    if B.detail >= 1:
        z0, z1, uit = m["lijst_m"]
        B.sdoos(sg, "natuursteen", uc - half - uit, uc + half + uit, z0, z1, 0, uit)


def vleugel(B, w, naam, vormen):
    x0, x1, yv, dp = w["x_links_m"], w["x_rechts_m"], w["y_voorgevel_m"], w["diepte_m"]
    vl, zg, zn = w["hoogte_vloer_m"], w["hoogte_goot_m"], w["hoogte_nok_m"]
    assen, soort = w["assen_m"], w["as_soort"]
    gi = next(k for k, s in enumerate(soort) if s.startswith("topgevel"))
    gc, gb = assen[gi], w["topgevel_breedte_m"]
    B.kies(naam)
    st = Stelsel((0, yv, 0), VOOR)              # het vlak van de lisenen; de velden met de vensters liggen daarachter
    m, typen, f = w["voorgevel"], w["vensters"], w["fries"]
    veld = Stelsel((0, yv + m["veld_m"], 0), VOOR)
    lagen = penanten.banden(w["speklagen_m"], w["speklaag_hoogte_m"])
    voetband = [(m["voetband_m"][0], m["voetband_m"][1] - m["voetband_m"][0], 0.025, "natuursteen")]
    patroon = dict(zip(assen, w["boogvelden"]))
    ops = []
    for a, s in zip(assen, soort):
        if s in ("raam", "deur"):
            ops.append(vensters.opening(a, typen["deur" if s == "deur" else "begane_grond"], boogveld=patroon[a]))
        if s == "raam":
            ops.append(hoekgevel.kelderlicht(a, m["kelderlicht"]))
    xg = w.get("gevel_x_links_m", x0)       # links van dit punt staat de zuidtoren voor de vleugel
    if B.detail == 0:
        gevel(B, st, "baksteen", xg, x1, 0, zg)
    else:
        lis = [[p, q, m["veld_m"], f["voet_m"]] for p, q in m["lisenen"]]
        for a, b in ((xg, gc - gb / 2), (gc + gb / 2, x1)):
            deel = {**m, "rand_m": [a, b], "lisenen": [q for q in lis if a - 0.05 < q[0] and q[1] < b + 0.05],
                    "dicht": []}
            hoekgevel.veldgevel(B, veld, deel, lambda p, q: (p, q), ops, voetband + lagen)
        for x in m["regenpijp_x_m"]:
            trechterpijp(B, x, yv + m["veld_m"] - 0.13)
    for a, b, n in ((xg, gc - gb / 2, f["nissen_links"]), (gc + gb / 2, x1, f["nissen_rechts"])):
        fries.goot(B, st, a, b, f, fries.tussen(m["lisenen"], n, a, b), rand=0.0)
    # as met topgevel, iets naar voren
    diep = w["risaliet_voorsprong_m"]           # vanaf de velden
    vooruit = diep - m["veld_m"]
    sg = Stelsel((0, yv - vooruit, 0), VOOR)
    a, r = w["sierankers"], w["sierankers"]["risaliet"]
    sierankers.rij(B, st, a["x_m"], [a["midden_m"]])
    sierankers.rij(B, sg, [gc - r["u_m"], gc + r["u_m"]], [r["midden_m"]])
    voet = w["topgevel_opening"]["dorpel_m"] - 0.2
    if soort[gi] == "topgevel_deur":
        ingang(B, sg, gc, gb, voet, diep)
        brievenbus(B, st, (assen[gi + 2] + assen[gi + 3]) / 2)
    elif B.detail == 0:
        gevel(B, sg, "baksteen", gc - gb / 2, gc + gb / 2, 0, voet)
    else:
        rk = w["risaliet"]["kelderlicht"]
        _risaliet_venster(B, sg, gc, w, [vensters.opening(gc, typen["risaliet"], boogveld=patroon[gc]), hoekgevel.kelderlicht(gc, rk)],
                          lagen, voet, diep)
    # Het dakhuis breekt door de goot en onderbreekt de kam op de knik.
    lijn = dakprofiel(w)
    (y0, z0), (yk, zk) = lijn[:2]
    if y0 > yv:     # de bak van de goot ligt achter het gevelvlak (doorsnede GH)
        for a, b in ((xg, gc - gb / 2), (gc + gb / 2, x1)):
            B.vlak("zink", [(a, yv, z0), (b, yv, z0), (b, y0, z0), (a, y0, z0)])
    i_dak = B.merk()
    gebroken_kap(B, x0 - 0.05, x1 + 0.05, lijn, w.get("roeven_x_m"))
    _dakhuis(B, sg, gc, w, voet, i_dak, yk - (yv - vooruit), zk)
    helling = (zk - z0) / (yk - y0)
    # F3. De band staat rechtop vóór het steile vlak en dekt bovenaan af op het flauwe.
    k = w["knikkam"]
    (y2, z2), (zb, zt) = lijn[2], k["band_m"]
    kammen.knikkam(B, yk - (zk - zb) / helling - 0.035, yk + (zt - zk) * (y2 - yk) / (z2 - zk) + 0.04,
                   ((x0, gc - 0.35), (gc + 0.35, x1)), (zb, zt), k["steek_m"])
    if B.detail >= 1:
        m = {"licht": True, **w["dakkapel"]}
        z = m["onder_m"]
        # aan het plein staat het voorvlak op de voet van het dak, met een borstwering van leien (GN8178)
        m["voor_m"] = (z - z0) / helling
        for x in w["dakkapellen_x_m"]:
            dakkapelletje(B, (x, y0 + (z - z0) / helling, z), VOOR, helling, m, vormen)
        # aan het perron staat de dakkapel op GH recht op het dakvlak, zonder borstwering
        z, m = m.get("onder_perron_m", z), m | {"voor_m": 0.0}
        (ka, _), (ya, za) = lijn[3:5]
        helling = (zk - za) / (ya - ka)
        for x in w.get("dakkapellen_perron_x_m", []):
            dakkapelletje(B, (x, ya - (z - za) / helling, z), ACHTER, helling, m, vormen)
        for pijp in w.get("dakpijpen", []):
            dakpijp(B, *pijp)
        for x in w.get("schoorstenen_x_m", []):
            schoorsteen(B, x, yv + dp * 0.5, zn - 0.3, zn + 1.6)
    if B.detail >= 2:
        z = w.get("zonneschermen", {})
        for k in z.get("assen", []):
            vlak_ = sg if k - 1 == gi else veld
            vensters.markies(B, vlak_, assen[k - 1], typen["begane_grond"]["profiel_m"][1][0] - 0.01, z, z["stand"])


def dakraam(B, o, n, helling, maat):
    """Dakraam in een schild: een licht kozijn dat iets boven de leien ligt, met glas en staande roeden (HUA 809779).

    o: midden van de onderkant, op het dakvlak. n: kijkrichting. maat: breedte, lengte langs het dak, kozijn, roeden."""
    if B.detail < 1:
        return
    n = Vector(n)
    op_ = (Z * helling - n).normalized()          # langs het dak omhoog
    uit = (n * helling + Z).normalized()          # loodrecht op het dak
    u = op_.cross(uit)
    o, b, h, k = Vector(o), maat["breedte_m"] / 2, maat["lengte_m"], maat["kozijn_m"]
    hoog, glas = 0.12, 0.07

    def p(a, s, d):
        return o + u * a + op_ * s + uit * d

    def lat(a0, a1, s0, s1, d1, d0=-0.02):
        B.vlak(HOUT, [p(a0, s0, d1), p(a1, s0, d1), p(a1, s1, d1), p(a0, s1, d1)])
        r = [(a0, s0), (a1, s0), (a1, s1), (a0, s1)]
        for i in range(4):
            q0, q1 = r[i], r[(i + 1) % 4]
            B.vlak(HOUT, [p(*q0, d0), p(*q1, d0), p(*q1, d1), p(*q0, d1)])

    if not penanten.fijn(B):        # webmodel: een plaat met het glas erop
        lat(-b, b, 0, h, hoog)
        B.vlak("glas", [p(a, s, hoog + 0.01) for a, s in ((-b + k, k), (b - k, k), (b - k, h - k), (-b + k, h - k))])
        return
    lat(-b, b, 0, k, hoog)
    lat(-b, b, h - k, h, hoog)
    lat(-b, -b + k, k, h - k, hoog)
    lat(b - k, b, k, h - k, hoog)
    B.vlak("glas", [p(-b + k, k, glas), p(b - k, k, glas), p(b - k, h - k, glas), p(-b + k, h - k, glas)])
    for i in range(maat["roeden"]):
        a = (-b + k) + (i + 1) * 2 * (b - k) / (maat["roeden"] + 1)
        lat(a - 0.015, a + 0.015, k, h - k, glas + 0.025, glas)


# ------------------------------------------------------------ hoekgebouwen

def hoekdak(B, p, xm):
    """Dak van een hoekgebouw (959-3204, -3205, -3207, -3208). Geeft de hoogte van de dakrand van het bovendak.

    De lange schilden lopen in één vlak van de goot tot de nok. Voor en achter ligt een schild dat ophoudt waar de
    kap even breed is als het dakhuis; daarboven lopen nok en lange schilden door tot tegen de topgevels."""
    d, zn, half = p["dak"], p["hoogte_nok_m"], p["topgevel_breedte_m"] / 2
    x0, x1, zg = p["x_links_m"], p["x_rechts_m"], p["hoogte_goot_m"]
    y0 = p["y_voorgevel_m"]
    y1 = y0 + p["diepte_m"]
    v, a, zv, k = d["voet_half_m"], d["voet_diepte_m"], d["voet_hoogte_m"], d["knik_diepte_m"]
    zk = zn - half * (zn - zv) / v
    vlak = middenbouw_dak._dakvlak
    for s in (-1, 1):
        def q(u, y, z):
            return Vector((xm + s * u, y, z))
        vlak(B, "lei", [q(v, y0 + a, zv), q(half, y0 + k, zk), q(half, y1 - k, zk), q(v, y1 - a, zv)])
        vlak(B, "lei", [q(half, y0 + k, zk), q(0, y0 + k, zn), q(0, y1 - k, zn), q(half, y1 - k, zk)])
        for ya, yk in ((y0 + a, y0 + k), (y1 - a, y1 - k)):
            vlak(B, "lei", [q(v, ya, zv), q(half, ya, zv), q(half, yk, zk)])
    if B.detail < 1:
        return zk
    # bakgoot tussen de lijst (fries.py) en de voet van het dak
    zb = p["fries"]["bodem_m"]
    buiten = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    binnen = [(xm - v, y0 + a), (xm + v, y0 + a), (xm + v, y1 - a), (xm - v, y1 - a)]
    for i in range(4):
        j = (i + 1) % 4
        b0, b1, c0, c1 = buiten[i], buiten[j], binnen[i], binnen[j]
        B.vlak("zink", [(*b0, zb), (*b1, zb), (*c1, zb), (*c0, zb)])
        B.vlak("zink", [(*c0, zb), (*c1, zb), (*c1, zv), (*c0, zv)])
    # loden nokafdekking. 3207 tekent er een kam op; op GN8177, F33189 en F91745 staat die er niet meer. Kleur: op de
    # luchtfoto licht de nok niet op zoals het zink, op GN8177 is hij zo donker als de leien; daarom "lood_donker".
    t, h = (zn - zv) / v, d["nokafdekking_m"]
    lijn = [(0.2, zn - 0.2 * t + 0.03), (0.05, zn + 0.03), (0.045, zn + h - 0.05), (0.0, zn + h)]
    for s in (-1, 1):
        for (u0, z0), (u1, z1) in zip(lijn, lijn[1:]):
            pts = [Vector((xm + s * u, y, z)) for u, y, z in ((u0, y0 + 0.3, z0), (u0, y1 - 0.3, z0), (u1, y1 - 0.3, z1), (u1, y0 + 0.3, z1))]
            vlak(B, "lood_donker", pts, Vector((s, 0, 0.1)))
    return zk


def paviljoen(B, p, naam, vrij, z_vleugel, y_vleugel, vormen, z_trottoir):
    """Hoekgebouw van twee bouwlagen. vrij: -1 = de vrije eindgevel ligt links (zuid), +1 = rechts (noord). y_vleugel: het vlak van de
    velden van de vleugel ernaast."""
    x0, x1, yv, dp = p["x_links_m"], p["x_rechts_m"], p["y_voorgevel_m"], p["diepte_m"]
    vl, zg, zn, zb = p["hoogte_vloer_m"], p["hoogte_goot_m"], p["hoogte_nok_m"], p["hoogte_band_m"]
    B.kies(naam)
    i_peil, peil = B.merk(), p.get("peil_m", 0.0)       # dit deel is in zijn eigen hoogten gebouwd en gaat aan het eind omhoog
    z_kap = B.perronmuur_m - peil                       # tot hier loopt de perrongevel door
    z_vleugel, z_trottoir = z_vleugel - peil, z_trottoir - peil
    if "speklagen_m" in p:
        lagen = [(zb, p["band_dikte_m"], 0.06, "natuursteen")] + penanten.banden(p["speklagen_m"], p["speklaag_hoogte_m"])
    else:
        lagen = speklagen(1.3, zb - 0.4, stap=0.5) + [(zb, 0.16, 0.06, "natuursteen")] + speklagen(zb + 0.6, zg - 0.9, stap=0.5)
    if "voorgevel" in p:
        za, zw, uit = p["voorgevel"]["waterslag_m"]
        banden = [(za, zw - za, uit, "natuursteen")] + lagen
    else:
        banden = [PLINT] + lagen
    gb = p["topgevel_breedte_m"]
    if "vensters" in p:
        onder, boven_ = p["vensters"]["beneden"], p["vensters"]["boven"]
    else:
        onder, boven_ = ({"breedte_m": p["raam_breedte_m"], "dorpel_m": p[f"{k}_dorpel_m"], "geboorte_m": p[f"{k}_geboorte_m"], "boog_m": pijl,
                          "kalf_m": p[f"{k}_geboorte_m"] - kalf} for k, pijl, kalf in (("raam", 0.45, 1.3), ("raam2", 0.35, 1.1)))

    def venster(uc, m, **anders):
        if "profiel_m" in m:            # het terugkerende venster (F1)
            return vensters.opening(uc, m, boogveld=p["boogveld"], **({"nis": True} if anders.get("soort") == "blind" else {}))
        o = dict(u=uc, b=m["breedte_m"], z0=m["dorpel_m"], z1=m["geboorte_m"], boog=m["boog_m"], glas="glas", delen=2, kalf=[m["kalf_m"]], diepte=0.28)
        return {**o, **anders}

    def ramen(assen, beneden=None, boven=None, onder=onder):
        ops = []
        for i, uc in enumerate(assen):
            soort = beneden[i] if beneden else "raam"
            if soort:
                ops.append(venster(uc, onder))
            bv = boven[i] if boven else True
            if bv == "blind":       # blinde nis met dezelfde omlijsting als een venster
                ops.append(venster(uc, boven_, soort="blind"))
            elif bv:
                ops.append(venster(uc, boven_))
        return ops

    av = p["assen_voor_m"]
    i_dak, diep = B.merk(), p["dak"]["knik_diepte_m"]
    kap_voet = hoekdak(B, p, av[1])

    # voorgevel
    sv = Stelsel((0, yv, 0), VOOR)
    sa = Stelsel((0, yv + dp, 0), ACHTER)   # u = -x
    half, lis, hv = p["topgevel_breedte_m"] / 2, p["voorgevel"]["lisenen"], p["fries_dakhuis"]["perron_half_m"]
    _dakhuis(B, sv, av[1], p, zg, i_dak, diep, zn, kap_voet, (lis[1][1], lis[2][0]),
             (max(av[1] - half, lis[1][0]), min(av[1] + half, lis[2][1])))
    _dakhuis(B, sa, -av[1], p, zg, i_dak, diep, zn, kap_voet, (-av[1] - hv, -av[1] + hv), (-av[1] - half, -av[1] + half))
    inspring = 0.0
    if "voorgevel" in p and B.detail:
        m = p["voorgevel"]
        inspring = m["veld_m"] - m["hoek_m"]        # de hoeken liggen achter het vlak van het dakhuis
        midden = m["ramen_x_m"][1]
        ops = [o for o in ramen(m["ramen_x_m"]) if o["u"] != midden]
        ops.append(vensters.opening(midden, p["vensters"]["midden"], boogveld=p["boogveld"]))
        ops.append(vensters.opening(midden, p["vensters"]["boven_midden"]))         # met maaswerk (A7.3)
        k = m["kelderlicht"]
        ops += [hoekgevel.kelderlicht(x, k) for x in k["x_m"]]
        kelder = [(x - k["breedte_m"], x + k["breedte_m"], -peil) for x in k["x_m"] if k["dorpel_m"] < 0]        # de muur begint op de grond
        veld = Stelsel((0, yv + m["veld_m"], 0), VOOR)
        if "keldertrap" in p:
            t = p["keldertrap"]
            kelder.append((*t["x_m"], t["bordes_hoogte_m"]))
            ops.append(dict(u=t["deur_x_m"], b=t["deur_breedte_m"], z0=t["bordes_hoogte_m"], z1=t["deur_geboorte_m"], boog=t["deur_boog_m"],
                            soort="deur", glas="roet", delen=2, deur_h=t["deur_geboorte_m"] - t["bordes_hoogte_m"], sier=False, boogring=0.2, diepte=0.3))
        i_lis = B.merk()
        hoekgevel.veldgevel(B, veld, m, lambda a, b: (a, b), ops, lagen, kelder)
        hoekgevel.zonder_zijkant(B, i_lis, 0, x1 if vrij < 0 else x0)       # daar loopt de zijmuur naar de vleugel door
        for a, b, d, _ in m["lisenen"]:
            sierankers.rij(B, fries.naar_voren(veld, d), [(a + b) / 2], p["sierankers"]["midden_m"])
        for x in m["regenpijp"]["x_m"] if "regenpijp" in m else ():
            hoekgevel.regenpijp(B, veld, x, m["regenpijp"], z_trottoir)
        z = m.get("zonneschermen")
        vak = Stelsel(veld.o + veld.n * m["midden"]["voor_m"], veld.n)      # het middenvak ligt naar voren
        for x in z["x_m"] if z else ():
            vensters.markies(B, vak if x == midden else veld, x, z["half_m"], z, z["stand"])
    else:
        gevel(B, sv, "baksteen", x0, x1, 0, zg, ramen(av), banden)
        hoekblokken(B, sv, x0, x0 + 0.6, 1.0, zg - 0.85, d=0.08)
        hoekblokken(B, sv, x1 - 0.6, x1, 1.0, zg - 0.85, d=0.08)
    sg = Stelsel((0, yv + inspring, 0), VOOR)
    f = p["fries"]
    zf, mid = f["voet_m"], p["voorgevel"]["midden"]
    # het middenvak ligt in hetzelfde vlak als de voorplaat, en het veld van de voorgevel loopt achter de nissen door
    for a, b, e in ((x0, av[1] - gb / 2, ("hoek", inspring)), (av[1] + gb / 2, x1, (inspring, "hoek"))):
        fries.goot(B, sg, a, b, f, [q for q in f["nissen_voor"] if a < q[0] < b], e, rand=inspring, rug=False,
                   leeg=[(max(a, mid["van_m"]), min(b, mid["tot_m"]))])
    # vrije eindgevel
    zd = p["assen_zij_diepte_m"]
    eb, ev = p.get("eind_begane_grond"), p.get("eind_verdieping")
    if vrij < 0:
        se, assen_u = Stelsel((x0, yv + dp, 0), LINKS), [dp - d for d in zd]
        si = Stelsel((x1, yv, 0), RECHTS)
        strook = (inspring, y_vleugel - yv)
    else:
        se, assen_u = Stelsel((x1, yv, 0), RECHTS), list(zd)
        si = Stelsel((x0, yv + dp, 0), LINKS)
        strook = (dp - (y_vleugel - yv), dp - inspring)
    if "eindgevel" in p and B.detail:
        m = p["eindgevel"]
        veld = Stelsel(se.o - se.n * m["veld_m"], se.n)

        def langs(a, b=None):       # van diepte achter de voorgevel naar u, aan beide kanten van links naar rechts
            u = [dp - d if vrij < 0 else d for d in (a, a if b is None else b)]
            return u[0] if b is None else sorted(u)

        ops, kelder = ramen(assen_u, eb, ev, p.get("vensters", {}).get("eind", onder)), []
        if "lichtkoker" in p:
            t = p["lichtkoker"]
            for d in t["diepte_m"]:
                ops.append(hoekgevel.kelderlicht(langs(d), t["kelderlicht"]))
                kelder.append((*langs(d - t["breedte_m"] / 2, d + t["breedte_m"] / 2), t["bodem_m"]))
                hoekgevel.lichtkoker(B, veld, langs(d), t, z_trottoir)
        vakken = [{**v, "u": langs(v["diepte_m"]), "diep": v["diep_m"]} for v in p.get("ingang", [])]
        i_lis = B.merk()
        hoekgevel.veldgevel(B, veld, m, langs, ops, lagen, kelder, vakken, lambda v: noordgevel.vulling(B, veld, v))
        hoekgevel.zonder_zijkant(B, i_lis, 1, yv + dp)                      # daar loopt de perrongevel door
        # boven de perronkap houdt de hoekliseen op bij het veld van de perronkant, net als aan de voorkant (959-3206, 959-3207)
        eind, (_, _, uit_, top) = dp - p["voorgevel"]["veld_m"], m["lisenen"][-1]
        knip_buiten(B, i_lis, [((0, yv + eind, 0), (0, -1, 0)), ((0, 0, z_kap), (0, 0, -1))])
        kop = [veld.p(langs(eind), z, d) for z, d in ((z_kap, uit_), (z_kap, 0), (top, 0), (top, uit_))]
        B.vlak("baksteen", kop if vrij > 0 else kop[::-1])
        for v in vakken:
            noordgevel.opstap(B, veld, v, z_trottoir)
        a = p["sierankers"]
        for i, rij in a["eind"]:
            sierankers.rij(B, fries.naar_voren(veld, m["lisenen"][i][2]), [langs(sum(m["lisenen"][i][:2]) / 2)], [a["midden_m"][rij]])
        for d in m["regenpijp"]["diepte_m"]:
            hoekgevel.regenpijp(B, veld, langs(d), m["regenpijp"], z_trottoir)
    else:
        gevel(B, se, "baksteen", 0, dp, 0, zg, ramen(assen_u, eb, ev), banden)
    # aan beide kanten ligt het vlak van de lisenen inspring achter het dakhuis (959-3207)
    loop = (inspring, dp - inspring)
    if B.detail:
        vakken = fries.tussen([langs(*q[:2]) for q in m["lisenen"]], f["nissen_eind"][::vrij])
        fries.goot(B, se, *loop, f, vakken, ("hoek", "hoek"), rand=0.0)
    # dakkapellen en dakramen op de lange dakschilden, per kant: "eind" is de vrije eindgevel, "vleugel" de kant naar het
    # midden van het station
    dak = p["dak"]
    zv, v = dak["voet_hoogte_m"], dak["voet_half_m"]
    th = (zn - zv) / v

    def op_schild(kant, diepte, z):
        s = vrij if kant == "eind" else -vrij
        return (av[1] + s * (v - (z - zv) / th), yv + diepte, z), RECHTS if s > 0 else LINKS

    for soort in ("dakkapel_groot", "dakkapel_klein"):
        m = {"licht": True, **p[soort]}
        for kant, diepten in m["diepte_m"].items():
            for diepte in diepten:
                o, n = op_schild(kant, diepte, m["onder_m"])
                dakkapelletje(B, o, n, th, m, vormen)
    if "dakraam" in p:
        m = p["dakraam"]
        for kant, diepten in m["diepte_m"].items():
            for diepte in diepten:
                o, n = op_schild(kant, diepte, m["onder_m"])
                dakraam(B, o, n, th, m)
    # zijde naar de vleugel: het stuk dat voor de vleugel uitspringt over de volle hoogte, de rest boven het vleugeldak
    blok = "blok" in p["toren"]      # alleen de zuidtoren, die tekent hier de plint zelf, tussen de hoekliseen en zijn blok
    if "voorgevel" in p and B.detail:       # de waterslag begint achter de plint van de hoekliseen
        flank = sorted(d if vrij < 0 else dp - d for d in (p["voorgevel"]["veld_m"], y_vleugel - yv))
        if not blok:
            B.sdoos(si, "natuursteen", *flank, za, zw, 0, uit)
        banden = lagen
    gevel(B, si, "baksteen", strook[0], strook[1], 0, zf, [], banden)
    terug = p["voorgevel"]["veld_m"] if "voorgevel" in p and B.detail else 0.0
    for z0, z1, d in ((z_vleugel, z_kap, 0.0), (max(z_vleugel, z_kap), zf, terug)):     # boven de perronkap ligt het veld terug
        if z1 > z0:
            gevel(B, si, "baksteen", *((strook[1], dp - d) if vrij < 0 else (d, strook[0])), z0, z1, [], [])
    a, b, n = f["nissen_vleugel"]
    fries.goot(B, si, *loop, f, [(a, b, n) if vrij < 0 else (dp - b, dp - a, n)], ("hoek", "hoek"), rand=0.0, vlak=True)
    for s in p["schoorstenen"]:
        kraagschoorsteen(B, s["x_m"], s["y_m"], s["voet_m"], s)
    # de toren krijgt de speklagen, de lijst en de plint van het hoekgebouw mee, en het dakschild waar zijn dakje op uitkomt
    t = {**p["toren"], "lagen": [(z, z + h) for z, h, _, _ in lagen[1:]], "lijst": lagen[0][:3], "trottoir_m": z_trottoir,
         "plint": p["voorgevel"]["plint"], "zijmuur_y_m": yv + p["voorgevel"]["veld_m"]}
    toren(B, t["x_m"], t["y_m"], t["straal_m"], t["hoogte_kraag_m"], t["hoogte_goot_m"], t["hoogte_spits_m"], t["hoogte_top_m"],
          r_boven=t.get("straal_boven_m", t["straal_m"] + 0.18), m=t, schild=((av[1] + v, zv), (av[1], zn)))      # beide torens staan aan de noordkant
    if peil:                    # de voet van de muren en de put van de keldertrap blijven staan
        B.v[i_peil:] = [(mat, [q if abs(q[2]) < 1e-6 or q[2] < -1 else Vector((q[0], q[1], q[2] + peil)) for q in pts]) for mat, pts in B.v[i_peil:]]
    if "keldertrap" in p and "voorgevel" in p:
        t = p["keldertrap"]
        hek = {**t["hek"], "boven_m": t["hek"]["boven_m"] + peil, "onderregel_m": t["hek"]["onderregel_m"] + peil}
        hoekgevel.keldertrap(B, yv + p["voorgevel"]["veld_m"], {**t, "hek": hek}, z_trottoir + peil)


# ------------------------------------------------------------ perronzijde

def perronnissen(rijen):
    """Nisrijen [van, tot, aantal] in x van het station, omgerekend naar u aan het perron."""
    return [(-b, -a, n) for a, b, n in rijen]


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
                   deur_h=p["deur_hoogte_m"], kalf=[zd + 0.1], omlijsting=p["omlijsting"]) for x in assen]
    xa, xb = D["linkerpaviljoen"]["x_links_m"], D["rechterpaviljoen"]["x_rechts_m"]
    plint = plintbanden(p)
    lv, rv = D["linkervleugel"], D["rechtervleugel"]
    zl, zr = lv["hoogte_goot_achter_m"], rv["hoogte_goot_achter_m"]
    laag = min(zl, zr)
    f = p["fries"]
    lagen = penanten.banden(p["speklagen_m"], p["speklaag_hoogte_m"])
    gevel(B, st, "baksteen", -xb, -xa, 0, laag, arcade, plint + lagen)
    # Achter de goot van de vleugels houdt de muur op; bij de hoogbouw loopt hij door tot de volgende gevel.
    xl, xr = (lv["x_links_m"], lv["x_rechts_m"]), (rv["x_links_m"], rv["x_rechts_m"])
    for x0, x1, z in ((xa, xl[0], zw), (*xl, zl), (xl[1], xr[0], zw), (*xr, zr), (xr[1], xb, zw)):
        if z > laag:
            B.vlak("baksteen", [st.p(-x1, laag), st.p(-x0, laag), st.p(-x0, z), st.p(-x1, z)])
    nissen = sorted(perronnissen(f["nissen"]))
    fries.goot(B, fries.naar_voren(st, f["diep_m"]), -xb, -xa, f, nissen, rug=False, band=True)
    if B.detail >= 1:       # de lisenen tussen de vakken, van de plint tot het fries, met de speklagen eromheen
        randen = [-xb, *(u for q in nissen for u in q[:2]), -xa]
        def om(mat, a, b, z0, z1, d):       # voorkant en zijkanten; boven- en onderkant alleen in het volle model
            if penanten.fijn(B):
                return B.sdoos(st, mat, a, b, z0, z1, 0, d)
            for (u, e), (v, g) in (((a, 0), (a, d)), ((a, d), (b, d)), ((b, d), (b, 0))):
                B.vlak(mat, [st.p(u, z0, e), st.p(v, z0, g), st.p(v, z1, g), st.p(u, z1, e)])
        for a, b in zip(randen[::2], randen[1::2]):
            (za, zb), v, uit = p["waterslag_m"], 0.05, f["diep_m"] + 0.06       # een bredere voet met een schuine kop (959-3206, F65728)
            om("baksteen", a - v, b + v, hp - 0.1, za, uit)
            penanten._schuin(B, st, "natuursteen", (a - v, b + v, za, uit), (a, b, zb, f["diep_m"]))
            om("baksteen", a, b, zb, f["voet_m"], f["diep_m"])
            for z, h, uit, mat in lagen:
                om(mat, a - 0.004, b + 0.004, z, z + h, f["diep_m"] + voor(B, uit))
    a = p["sierankers"]
    sierankers.rij(B, fries.naar_voren(st, f["diep_m"]), [-x for x in a["x_m"]], [a["midden_m"]], "perron")
    # middenbouw boven de perronkap
    zg = m["hoogte_goot_m"]
    ach = r["achter"]
    mb, rb = p["midden_boven"], p["risaliet_boven"]
    band = penanten.banden(mb["speklagen_m"], p["speklaag_hoogte_m"])

    def halvensters(stelsel, assen_, v, banden_):
        """De gekoppelde vensters van de hal, met dezelfde bogen als aan het plein (959-3206)."""
        uit = [dict(u=-a, b=v["breedte_m"], z0=v["dorpel_m"], z1=v["geboorte_m"], boog=v["boog_m"], glas="glas_lood", delen=2, kalf=[],
                    sier=False, kozijn="gietijzer", dorpelblok=(-0.22, 0.0)) for a in assen_]
        for o in uit:
            tweelicht(B, stelsel, o, banden_)
        return uit

    def lisenen(a, b, vakken, z1, d, banden_, st=st):
        """De lisenen tussen de vakken van het fries, van de kap tot het fries, met de speklagen eromheen (959-3206)."""
        randen = [a, *(u for q in sorted(vakken) if a < q[0] < b for u in q[:2]), b]
        for p0, p1 in zip(randen[::2], randen[1::2]) if B.detail else ():
            B.sdoos(st, "baksteen", p0, p1, zw, z1, 0, d)
            for z, h, uit, mat in banden_:
                if B.detail > 1:
                    B.sdoos(st, mat, p0 - 0.004, p1 + 0.004, z, z + h, 0, d + voor(B, uit))

    ops = halvensters(st, mb["assen_m"], mb, band)
    f = m["fries"]
    gevel(B, st, "baksteen", -m["x_rechts_m"], -ach["x_rechts_m"], zw, f["voet_m"], ops, band)
    gevel(B, st, "baksteen", -ach["x_links_m"], -m["x_links_m"], zw, f["voet_m"], ops, band)
    d, nissen = f["diep_m"], perronnissen(f["nissen_perron"])
    for a, b, e in ((-m["x_rechts_m"] - d, -ach["x_rechts_m"], ("hoek", "muur")), (-ach["x_links_m"], -m["x_links_m"] + d, ("muur", "hoek"))):
        fries.goot(B, fries.naar_voren(st, d), a, b, f, [q for q in nissen if a < q[0] < b], e, band=True)
        lisenen(a, b, nissen, f["voet_m"], d, band)
    # risaliet aan het perron met topgevel
    B.kies("middenrisaliet")
    sg = Stelsel((0, ya + ach["voorsprong_m"], 0), ACHTER)
    zl, zt = ach["hoogte_lijst_m"], ach["hoogte_top_m"]
    band = penanten.banden(rb["speklagen_m"], p["speklaag_hoogte_m"])
    opr = halvensters(sg, rb["assen_m"], rb, band) + halvensters(sg, [0.0], rb["midden"], band)
    u0, u1 = -ach["x_rechts_m"], -ach["x_links_m"]
    # 959-3206: het fries boven de hal ligt tussen de voeten van de klimmende nissen.
    z0 = ach["nis_voet_m"] - 0.15
    gevel(B, sg, "baksteen", u0, u1, zw, z0, opr, band)
    xh, zh = ach["hoekpinakel_binnen_x_m"], ach["hoekpinakel_voet_m"]
    for u in (u0, u1):
        B.sdoos(sg, "baksteen", u - 0.01, u + 0.01, zw, zh, -ach["voorsprong_m"], -0.002, rug=True)
    zd = ach["raam_dorpel_m"]
    deur = _balkondeur(B, sg, 0, ach["raam_breedte_m"], zd, ach["raam_geboorte_m"])
    nissen = _nissen(0, ach["nis_voet_m"], ach["nissen"])
    nissen += _nissen(0, zd, [ach["zijnis"]])
    xs, xb = ach["schouder_x_m"], ach["schouder_binnen_x_m"]
    zs, zb = ach["schouder_onder_m"], ach["schouder_boven_m"]
    band_top = penanten.banden(rb["topgevel_speklagen_m"], p["speklaag_hoogte_m"])
    nisbanden(B, sg, nissen, band_top)
    topgevel(B, sg, 0, u1 - u0, z0, zt, deur, band_top,
             top_breedte=0.85, extra=nissen, aanzet=zh, schouder=(xh, xs, zs, xb, zb))
    # De onderste lijst begint binnen de hoekpinakel. Sluit de ruimte achter
    # de lijst tot aan het bredere dwarsdak uit middenbouw() met leien.
    xk, zk = r["dwarsdak_knik_m"]
    helling = (r["hoogte_dwarsnok_m"] - zk) / xk
    for s in (-1, 1):
        rug = [sg.p(s * x, z, -0.24) for x, z in (
            (xs, zk), (xk, zk), (xs, r["hoogte_dwarsnok_m"] - xs * helling))]
        B.vlak("lei", rug if s > 0 else rug[::-1])
    if B.detail >= 1:
        _torentje(B, sg, 0, zt, ach["hoogte_pinakel_m"], 0.85)
        _sieranker(B, sg, 0, zt - 0.9, 0.44)
        # de lisenen tussen en naast de drie vensters, met de speklagen eromheen, en de boogfriezen ertussen (959-3206)
        q = rb["lisenen"]
        for s in (-1, 1):
            for a, b, top in q["x_m"]:
                ua, ub = sorted((s * a, s * b))
                B.sdoos(sg, "baksteen", ua, ub, zw, top, 0, q["voor_m"])
                for z, h, uit, mat in band:
                    B.sdoos(sg, mat, ua - 0.004, ub + 0.004, z, z + h, 0, q["voor_m"] + voor(B, uit))
            ua, ub = sorted((s * q["x_m"][0][1], s * q["x_m"][1][0]))
            boogfries(B, sg, ua, ub, q["fries_top_m"], stap=(ub - ua) / 8, d=q["voor_m"])
            B.sdoos(sg, "baksteen", ua, ub, q["fries_top_m"], z0, 0, q["voor_m"])
        boogfries(B, sg, -1.4, 1.4, zl + 0.17, stap=0.35, d=q["voor_m"])
        B.sdoos(sg, "baksteen", -1.4, 1.4, zl + 0.17, zl + 0.35, 0, q["voor_m"])
        B.sdoos(sg, "natuursteen", -1.42, 1.42, *rb["band_midden_m"], 0, voor(B, 0.025))
        B.sdoos(sg, "natuursteen", -1.7, 1.7, zl + 0.35, zl + 0.49, 0, 0.18)
        B.sdoos(sg, "natuursteen", -1.52, 1.52, zd - 0.15, zd, 0, 0.12)
        for s in (-1, 1):
            B.sdoos(sg, "natuursteen", s * 1.6, s * 5.0, z0 - 0.02, z0 + 0.13, 0, 0.14)
            # Een brede voet aan de goot en een tweede, smallere boven op de schouder.
            for x, voet, top in (((u1 + xh) / 2, zh, ach["hoekpinakel_top_m"]),
                                 ((xs + xb) / 2, zb, ach["schouderpinakel_top_m"])):
                u = s * x
                B.sdoos(sg, "natuursteen", u - 0.36, u + 0.36, voet - 0.82, voet, -0.3, 0.1, rug=True)
                B.sdoos(sg, "natuursteen", u - 0.41, u + 0.41, voet, voet + 0.13, -0.35, 0.16, rug=True)
                kruisbloem(B, sg, u, voet + 0.13, top - voet - 0.13, b=0.31)
            console = Stelsel(sg.p(0, 0, 0.1), ACHTER)
            _sieranker(B, console, s * (u1 - 0.36), zh - 0.56, 0.22)
    # hoekgebouwen boven de perronkap
    B.kies("perronzijde")
    pb = p["paviljoen_boven"]
    for pn in ("linkerpaviljoen", "rechterpaviljoen"):
        pv = D[pn]
        x0, x1, zgp = pv["x_links_m"], pv["x_rechts_m"], pv["hoogte_goot_m"] + pv.get("peil_m", 0.0)
        ops = []
        fd, banden_ = pv["fries_dakhuis"], penanten.banden(pb["speklagen_m"], p["speklaag_hoogte_m"])
        # Dezelfde vlakken als aan het plein: het dakhuis vooraan, het veld eronder en de hoeklisenen hoek_m terug, de velden
        # daarnaast veld_m (959-3206, 959-3207). Op de vrije hoek blijft een inspringend hoekje open (959-3203, 959-3206).
        hoek, diep = (pv["voorgevel"]["hoek_m"], pv["voorgevel"]["veld_m"]) if B.detail else (0.0, 0.0)
        terug, zij = fries.naar_voren(st, -hoek), fries.naar_voren(st, -diep)
        kier = pv["eindgevel"]["veld_m"] if B.detail else 0.0
        links, rechts = (0.0, kier) if pn == "linkerpaviljoen" else (kier, 0.0)
        # de zijvensters staan midden onder hun fries, het middenvenster onder het dakhuis (959-3206)
        for x, v, sv in ((pv["assen_voor_m"][1], pb["midden"], terug), *(((a + b) / 2, pb["zij"], zij) for a, b, _ in pv["fries"]["nissen_perron"])):
            ops.append(dict(u=-x, b=v["breedte_m"], z0=v["dorpel_m"], z1=v["geboorte_m"], boog=v["boog_m"], glas="glas", delen=2,
                            kalf=[v["kalf_m"]], diepte=0.2, omlijsting=v["omlijsting"]))
            if v["boog_m"] and B.detail:        # het boogveld is dicht, op een lat
                half, lat = v["breedte_m"] / 2, v["lat_m"]
                B.sdoos(sv, "kozijn", -x - half, -x + half, lat[0], lat[1], -0.2, -0.08)
                B.sdoos(sv, "baksteen", -x - half, -x + half, lat[1], v["geboorte_m"], -0.2, -0.1)
                vensters.boogveld(B, sv, -x, v["breedte_m"], v["geboorte_m"], v["boog_m"], -0.1, "ruit")
        f, dz = pv["fries"], pv.get("peil_m", 0.0)
        zf = f["voet_m"] + dz
        uc, half = -pv["assen_voor_m"][1], pv["topgevel_breedte_m"] / 2
        # onder het dakhuis loopt de muur door tot de goot; daarnaast houdt hij op onder het fries
        half_v = fd["perron_half_m"] if B.detail else half
        zm = max(zgp, fd["voet_m"] + dz) if B.detail else zgp
        for a, b, z, sv in ((-x1 + links, uc - half, zf, zij), (uc - half_v, uc + half_v, zm, terug), (uc + half, -x0 - rechts, zf, zij)):
            gevel(B, sv, "baksteen", a, b, zw, z, ops, banden_)
        zo = zgp - 0.15         # vanaf hier is de buitenkant de wang van het dakhuis
        for a, b in ((uc - half, uc - half_v), (uc + half_v, uc + half)) if B.detail else ():
            B.sdoos(st, "baksteen", a, b, zw, zo, -diep, 0)
            B.vlak("baksteen", [st.p(a, zo), st.p(b, zo), st.p(b, zgp), st.p(a, zgp)])
            u, om = (b, 1) if b < uc else (a, -1)
            B.vlak("baksteen", [st.p(u, zo), st.p(u, zo, -diep), st.p(u, zgp, -diep), st.p(u, zgp)][::om])
            for z, h, uit, mat in banden_ if B.detail > 1 else ():
                B.sdoos(st, mat, a - 0.004, b + 0.004, z, z + h, -diep, voor(B, uit))
        if B.detail:        # de bovenkant van de muur onder de kap, waar de gevel terugligt
            B.vlak("baksteen", [st.p(-x1, zw), st.p(-x0, zw), st.p(-x0, zw, -diep), st.p(-x1, zw, -diep)])
        nissen = perronnissen(f["nissen_perron"])
        for a, b, e, ka, kb in ((-x1, uc - half, ("hoek", hoek), links, 0.0), (uc + half, -x0, (hoek, "hoek"), 0.0, rechts)):
            fries.goot(B, terug, a, b, f, [q for q in nissen if a < q[0] < b], e, rand=hoek, dz=dz)
            lisenen(a + ka, b - kb, nissen, zf, diep - hoek, banden_, zij)
        a = pv["sierankers"]
        sierankers.rij(B, st, [-x for x in a["perron_x_m"]], [a["perron_midden_m"] + dz])     # in het vlak van het dakhuis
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
    B.friesvorm, B.ankervorm = G["boogjesfries"], G["sieranker"]
    D = {d["naam"]: d for d in G["bouwdeel"]}
    vensters.tabellen(G, D)
    B.perronmuur_m = D["perronzijde"]["wand_hoogte_m"]
    middenbouw(B, D)
    luifel(B, D)
    vormen = D["middenbouw"]["dakkapel_vorm"]
    for wn in ("linkervleugel", "rechtervleugel"):
        vleugel(B, D[wn], wn, vormen)
    lv, rv = D["linkervleugel"], D["rechtervleugel"]
    z_trottoir = G["omgeving"]["plein_voorplein"]["hoogte_m"]
    paviljoen(B, D["linkerpaviljoen"], "linkerpaviljoen", -1, lv["hoogte_goot_m"], lv["y_voorgevel_m"] + lv["voorgevel"]["veld_m"], vormen, z_trottoir)
    paviljoen(B, D["rechterpaviljoen"], "rechterpaviljoen", +1, rv["hoogte_goot_m"], rv["y_voorgevel_m"] + rv["voorgevel"]["veld_m"], vormen, z_trottoir)
    perronzijde(B, D, G["stramien"])
    for d in G["bouwdeel"]:
        if "volumes" in d:
            bijgebouw(B, d)
    return D
