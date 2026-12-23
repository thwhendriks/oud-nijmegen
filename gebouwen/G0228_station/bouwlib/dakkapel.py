"""F2. De houten dakkapel met het ingezwenkte spitsdakje en de makelaar, op alle daken van het station.

Vorm en maten komen van doorsnede GH (959-3209, schaal 1:50), waar hij twee keer van voren staat: een grote met vier ruitjes
en twee kronen om de makelaar, en een kleine met één ruit en één kroon. F65727 toont dezelfde vorm van dichtbij.

Het dakje is een halve achthoek met een plat vlak van voren. Naar achteren loopt het door tot in het dak. Onder de dakvoet
zit een lijst die de achthoek volgt; het rechte lijf springt daaronder terug.
"""
import math
from mathutils import Vector

from .geo import Stelsel, Z
from .penanten import fijn

HOUT = "luifelrand"      # de licht geverfde vensterstijlen (GN8177, HUA 809779)
IJZER = "gietijzer"
LICHT = 0.03             # zink en lood liggen net boven de leien
ACHT = math.tan(math.pi / 8)        # halve zijde van een achthoek, bij een halve breedte van 1
LIJST = 0.8              # halve breedte van de lijst onder de dakvoet, als deel van die van het dakje (GH)
HOEK = 1 / math.cos(math.pi / 8)    # en de afstand van het hart tot een hoekpunt

# Een krul van de kroon op GH: van de spiraal boven naar het omgeslagen puntje onder. [afstand tot het hart, hoogte vanaf de
# ring], als deel van de uitslag en de hoogte van de kroon.
KRUL = ((0.75, 0.23), (0.66, 0.33), (0.79, 0.41), (0.96, 0.36), (1.0, 0.2), (0.88, 0.0), (0.66, -0.2), (0.54, -0.39), (0.62, -0.55), (0.76, -0.57), (0.82, -0.45))


def draai(B, mat, x, y, z, rijen, seg, a0=0.0):
    """Omwentelingsvorm: rijen van (straal, hoogte)."""
    for (r0, h0), (r1, h1) in zip(rijen, rijen[1:]):
        if r0 < 1e-6:
            continue
        B.ring(mat, x, y, r0, z + h0, r1, z + h1, seg, a0, a0 + 2 * math.pi)


def strook(B, mat, p, q, n, t, b, op=LICHT):
    """Strook zink of lood op een dakvlak: van de lijn p-q over breedte b in richting t."""
    a = [p + n * op, q + n * op, q + n * op + t * b, p + n * op + t * b]
    B.vlak(mat, a if (a[1] - a[0]).cross(a[2] - a[1]).dot(n) > 0 else a[::-1])


def _tussen(B, mat, onder, boven):
    """Vlakken tussen twee lijnen met evenveel punten; vallen er twee samen, dan wordt het vlak een driehoek."""
    for i in range(len(onder) - 1):
        ring = [onder[i], onder[i + 1], boven[i + 1], boven[i]]
        ring = [q for j, q in enumerate(ring) if (q - ring[j - 1]).length > 1e-5]
        if len(ring) > 2:
            B.vlak(mat, ring)


def _makelaar(B, x, y, z, voet, vorm, f, grof, assen):
    """Loden kegel op het dakje met een ijzeren schacht, kronen van krullen en een dunne pen met een knopje.

    GH tekent de schacht tot de knop dik. Op F65727 en GN8177 is hij boven de laatste kroon een dunne pen."""
    rk, hk = vorm["kegel_m"]
    top, kronen = vorm["top_m"], vorm["kronen_m"]
    hv = vorm["spits_m"][-1][0]
    draai(B, "lood", x, y, z, [(voet * HOEK, hv * f), (rk * HOEK * f, hk * f)], 4 if grof == 2 else 8, math.pi / 4 if grof == 2 else math.pi / 8)
    if grof:
        rij = [(rk, hk)]
        for h, *_ in kronen[1:]:
            rij.append((0.045, h))
        rij += [(0.03, kronen[-1][0] + 0.03), (0, top)]
        if grof == 2:
            rij = [(0.07, hk), (0.03, kronen[-1][0]), (0, top)]
    else:
        rij = [(rk, hk), (rk + 0.03, hk + 0.01), (rk + 0.03, hk + 0.035), (rk + 0.01, hk + 0.045)]
        for i, (h, *_) in enumerate(kronen):
            hals, ring = (rk + 0.01, rk + 0.025) if i == 0 else (0.042, 0.065)
            rij += [(hals, h - 0.022), (ring, h - 0.018), (ring, h + 0.015), (0.05 if i < len(kronen) - 1 else 0.022, h + 0.05)]
        rij += [(0.018, top - 0.1), (0.038, top - 0.08), (0.038, top - 0.05), (0, top)]
    draai(B, IJZER, x, y, z, [(r * f, h * f) for r, h in rij], (6, 4, 3)[grof])
    o = Vector((x, y, z))
    for h, uit, hoog in kronen:
        def p(e, a, b):
            return o + e * (a * uit * f) + Z * ((h + b * hoog) * f)
        if grof == 2:           # op afstand: per kroon twee driehoeken
            for s in (-1, 1):
                a = [p(assen[0], 0.1 * s, -0.5), p(assen[0], s, 0.4), p(assen[0], 0.1 * s, 0.1)]
                B.vlak(IJZER, a if s > 0 else a[::-1])
            continue
        for e in assen if not grof else (assen[0], -assen[0]):
            lijn = [p(e, *q) for q in (KRUL if not grof else KRUL[1::3])]
            for a, b in zip(lijn, lijn[1:]):
                B.staaf(IJZER, a, b, 0.012, seg=3)


def dakkapelletje(B, o, n, helling, maat, vormen):
    """Eén dakkapel.

    o: midden van de onderkant van het voorvlak, op het dakvlak. n: kijkrichting. helling: tangens van het schild.
    maat: hoog (van de dorpel tot de dakvoet), lijf en dakje (breedten), raam [breedte, hoogte] van het glas, ruitjes, as (hoe
    ver het hart van het spits achter het voorvlak staat), voor (hoe ver de dakkapel onderaan uit het dak steekt; daaronder een
    borstwering van leien), vorm ("groot" of "klein"). Met licht = true krijgt het webmodel een eenvoudige uitvoering.
    vormen: dakkapel_vorm uit gebouw.toml. Het spits gaat mee met de breedte van het dakje.
    """
    if B.detail < 1:
        return
    vorm = vormen[maat.get("vorm", "groot")]
    z0, hv = o[2], maat["hoog_m"]
    b, w0 = maat["lijf_m"] / 2, maat["dakje_m"] / 2
    rb, rh = maat["raam_m"]
    f = maat["dakje_m"] / vorm["dakje_m"]
    zv = z0 + hv                    # dakvoet
    zh = zv - 0.14 * f              # onderkant van de lijst onder de dakvoet
    grof = 0 if fijn(B) else 2 if maat.get("licht") else 1
    voor = maat.get("voor_m", 0.0)
    da = -maat["as_m"]
    n = Vector(n)
    st = Stelsel((o[0] + n.x * voor, o[1] + n.y * voor, 0), n)

    def terug(z):
        return -voor - (z - z0) / helling

    def achthoek(w, z):
        t = w * ACHT
        lijn = [(-w, terug(z)), (-w, da + t), (-t, da + w), (t, da + w), (w, da + t), (w, terug(z))]
        return [st.p(u, z, d) for u, d in lijn]

    # borstwering en wangen van leien (GN8177, GN8178)
    if voor:
        zo = z0 - voor * helling
        B.vlak("lei", [st.p(-b, zo, 0), st.p(b, zo, 0), st.p(b, z0, 0), st.p(-b, z0, 0)])
    for s in (-1, 1):
        wang = [st.p(s * (b - 0.012), z, d) for z, d in ((z0, terug(z0)), (z0, -0.02), (zh, -0.02), (zh, terug(zh)))]
        B.vlak("lei", wang if s < 0 else wang[::-1])
        if voor:
            wang = [st.p(s * b, zo, 0), st.p(s * b, z0, 0), st.p(s * b, z0, -voor)]
            B.vlak("lei", wang if s < 0 else wang[::-1])

    # voorvlak: licht geverfde stijlen en dorpel, daartussen een donker raam (GN8177, HUA 809779)
    zd = z0 + 0.07
    zr = z0 + (hv - 0.02 - rh) / 2
    g0, g1 = -rb / 2, rb / 2
    if grof == 2:
        for q in ((-b, g0, z0, zh), (g1, b, z0, zh), (g0, g1, z0, zr), (g0, g1, zr + rh, zh)):
            B.vlak(HOUT, [st.p(q[0], q[2], 0), st.p(q[1], q[2], 0), st.p(q[1], q[3], 0), st.p(q[0], q[3], 0)])
        B.vlak("glas", [st.p(g0, zr, -0.01), st.p(g1, zr, -0.01), st.p(g1, zr + rh, -0.01), st.p(g0, zr + rh, -0.01)])
        c = b + 0.06
        B.vlak(HOUT, [st.p(-c, z0 - 0.02, 0.07), st.p(c, z0 - 0.02, 0.07), st.p(c, zd, 0.07), st.p(-c, zd, 0.07)])
        B.vlak(HOUT, [st.p(-c, zd, 0.07), st.p(c, zd, 0.07), st.p(c, zd, 0), st.p(-c, zd, 0)])
    else:
        k = 0.1
        for s in (-1, 1):
            B.sdoos(st, HOUT, min(s * b, s * (b - k)), max(s * b, s * (b - k)), zd, zh, -0.1, 0)
        B.sdoos(st, HOUT, -b - 0.06, b + 0.06, z0 - 0.02, zd, -0.12, 0.07)
        B.sdoos(st, HOUT, -b + k, b - k, zh - 0.05 * f, zh, -0.1, -0.01)
        zk = zh - 0.05 * f
        for q in ((-b + k, g0, zd, zk), (g1, b - k, zd, zk), (g0, g1, zd, zr), (g0, g1, zr + rh, zk)):
            B.sdoos(st, "kozijn", *q, -0.1, -0.035)
        for m_, d in (("glas", -0.07), ("roet", -0.16)):
            B.vlak(m_, [st.p(g0, zr, d), st.p(g1, zr, d), st.p(g1, zr + rh, d), st.p(g0, zr + rh, d)])
        if maat.get("ruitjes") and B.detail >= 2:
            B.sdoos(st, "kozijn", -0.013, 0.013, zr, zr + rh, -0.07, -0.045)
            B.sdoos(st, "kozijn", g0, g1, zr + rh / 2 - 0.013, zr + rh / 2 + 0.013, -0.07, -0.047)
    if not grof:                    # voetstukken van de stijlen op de dorpel (GH)
        for s in (-1, 1):
            u = sorted((s * (b + 0.025), s * (b - 0.12)))
            B.sdoos(st, HOUT, *u, zd, z0 + 0.13, -0.1, 0.03)

    # dakvoet, met een lijst eronder die de achthoek volgt en aan de onderkant dicht is (GH van opzij, F65727 van onderen)
    voet = achthoek(w0, zv)
    rand = [q - Z * 0.045 for q in voet]
    _tussen(B, "lood", rand, voet)
    lijst = achthoek(w0 * LIJST, zh)
    hol = [lijst, rand] if grof else [lijst, achthoek(w0 * LIJST, zh + 0.05 * f), achthoek(w0 * (LIJST - 0.03), zh + 0.055 * f), rand]
    for onder, boven in zip(hol, hol[1:]):
        _tussen(B, "kozijn", onder, boven)
    B.vlak("kozijn", lijst[::-1])

    # het dakje: een halve achthoek met holle vlakken, van opzij tot in het schild
    rijen = vorm["spits_m"]
    if grof:
        rijen = [rijen[0], rijen[2], rijen[-1]] if grof == 2 else [rijen[0], rijen[1], rijen[3], rijen[-1]]
    lagen = [achthoek(w * f, zv + h * f) for h, w in rijen]
    for onder, boven in zip(lagen, lagen[1:]):
        if grof or boven is not lagen[-1]:
            _tussen(B, "lei", onder, boven)
        else:                       # het lood van de kegel begint van voren lager dan de nok (GH, F65727)
            _tussen(B, "lood", onder[1:5], boven[1:5])
            for i in (0, 4):
                _tussen(B, "lei", onder[i:i + 2], boven[i:i + 2])
        if not grof:                # zinken kilgoot tegen het schild: op GN8177 een smalle lichte streep
            nd = (st.n + Z / helling).normalized()
            for i, s in ((0, -1), (5, 1)):
                t = nd.cross((boven[i] - onder[i]).normalized())
                strook(B, "zink", onder[i], boven[i], nd, t if t.dot(st.u) * s > 0 else -t, 0.05)
    # vlakke loden nok achter de kegel, op HUA 809779 een lichte streep
    w, zt = rijen[-1][1] * f, lagen[-1][0].z
    if grof == 2:
        q = [st.p(-w, zt, terug(zt)), st.p(-w, zt, da), st.p(w, zt, da), st.p(w, zt, terug(zt))]
        B.vlak("zink", q)
    else:
        B.sdoos(st, "zink", -w, w, zt - 0.01, zt + 0.03, terug(zt + 0.03), da)
    m = st.p(0, 0, da)
    _makelaar(B, m.x, m.y, zv, w, vorm, f, grof, (st.u, -st.u, st.n, -st.n))
