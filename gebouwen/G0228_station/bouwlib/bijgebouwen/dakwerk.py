"""Dakwerk van de bijgebouwen: nok met kam, dakkapellen met spits, makelaars en schoorstenen (959-3214, 959-3213).

De maten staan in gebouw.toml. Wat hier als getal staat is profilering zonder eigen bron (betrouwbaarheid C)."""
import math

from mathutils import Vector

from ..geo import Stelsel, Z
from .gevelwerk import BAK, HOUT, IJZER, LOOD, STEEN, ZINK, fijn, gestapeld, lint, spiraal

LICHT = 0.03            # lood en zink liggen net boven de leien


def dakvlak(B, pts, mat="lei"):
    """Een dakvlak met de buitenkant omhoog."""
    p = [Vector(q) for q in pts]
    B.vlak(mat, p if (p[1] - p[0]).cross(p[2] - p[1]).z > 0 else p[::-1])


def nok(B, p, q, onder, boven, tg):
    """Loden nokband over de bovenste leien: twee schuine vlakken en een opstaande rand waar de kam op staat.

    p, q: de nok zelf (snijlijn van de leien); onder, boven: hoogten van de band; tg: tangens van de dakhelling."""
    if B.detail < 1:
        return
    p, q = Vector(p), Vector(q)
    zij = (q - p).normalized().cross(Z)
    half = (p.z - onder) / tg
    for s in (-1, 1):
        a = [Vector((v.x, v.y, onder + LICHT)) + zij * s * half for v in (p, q)]
        b = [Vector((v.x, v.y, p.z + LICHT)) + zij * s * 0.045 for v in (p, q)]
        c = [Vector((v.x, v.y, boven)) + zij * s * 0.045 for v in (p, q)]
        dakvlak(B, [a[0], a[1], b[1], b[0]], LOOD)
        w = [b[0], b[1], c[1], c[0]]
        B.vlak(LOOD, w if (w[1] - w[0]).cross(w[2] - w[1]).dot(zij * s) > 0 else w[::-1])
    t = [Vector((v.x, v.y, boven)) + zij * s for v, s in ((p, -0.045), (q, -0.045), (q, 0.045), (p, 0.045))]
    dakvlak(B, t, LOOD)


def _kampatroon(hoog, laag, stap, fijn_):
    """Eén hoge en één lage bloem met de slingers ernaast, als lijst van veelhoeken (u, z). kam() herhaalt dit patroon.

    Nagetekend van 959-3214 (voorgevel, 16x vergroot): een klaver van drie open lobben op een hals; vanuit elke hals zwaait een
    slinger omlaag tot op de nok en omhoog naar de volgende bloem. Onder elke bloem zit een voetje."""
    delen = []

    def streep(p, dikte):
        for (ua, za), (ub, zb) in zip(p, p[1:]):
            L = math.hypot(ub - ua, zb - za)
            nu, nz = -(zb - za) / L * dikte / 2, (ub - ua) / L * dikte / 2
            delen.append([(ua - nu, za - nz), (ub - nu, zb - nz), (ub + nu, zb + nz), (ua + nu, za + nz)])

    hals = {0: hoog - 0.165, 1: laag - 0.155}
    for k, h in enumerate((hoog, laag)):
        u = k * stap
        for du, z, r in ((-0.063, h - 0.095, 0.043), (0.063, h - 0.095, 0.043), (0, h - 0.047, 0.047)):
            if fijn_:                                  # een open lob: een ring met een oog
                p = [(math.cos(math.pi * i / 4), math.sin(math.pi * i / 4)) for i in range(9)]
                delen += [[(u + du + q * r * c, z + q * r * s) for q, (c, s) in ((0.3, b), (0.3, a), (1, a), (1, b))] for a, b in zip(p, p[1:])]
            else:
                delen.append([(u + du - r, z), (u + du, z - r), (u + du + r, z), (u + du, z + r)])
        if fijn_:
            delen.append([(u - 0.02, hals[k]), (u + 0.02, hals[k]), (u + 0.035, h - 0.085), (u - 0.035, h - 0.085)])
            delen.append([(u - 0.012, 0), (u + 0.012, 0), (u, 0.035)])
        a, b = hals[k], hals[1 - k]
        if fijn_:                                      # de slinger naar de volgende bloem
            streep([(u + stap * f, z) for f, z in ((0.03, a), (0.13, a * 0.62), (0.27, 0.042), (0.42, 0.02), (0.58, 0.02), (0.73, 0.042), (0.87, b * 0.62), (0.97, b))], 0.032)
        else:
            streep([(u + stap * f, z) for f, z in ((0, a), (0.5, 0.02), (1, b))], 0.032)
    return delen


def kam(B, p, q, hoog, laag, stap, eerst=0):
    """Gietijzeren kam: het patroon van een hoge en een lage bloem, herhaald van p naar q. eerst = 1: laag begint."""
    if B.detail < 2:
        return
    p, q = Vector(p), Vector(q)
    L = (q - p).length
    e = (q - p) / L
    st = Stelsel((p.x, p.y, p.z), Vector((e.y, -e.x, 0)))         # u loopt van p naar q
    if (st.u - e).length > 1e-3:
        st = Stelsel((p.x, p.y, p.z), Vector((-e.y, e.x, 0)))
    n = max(2, round(L / stap))
    w = L / n
    patroon = _kampatroon(hoog, laag, w, fijn(B))
    for k in range(eerst - 2, n, 2):                    # begint een patroon te vroeg: die slinger loopt tot het einde van de nok
        for v in patroon:
            pts = [(u + (k + 0.5) * w, z) for u, z in v]
            if min(u for u, _ in pts) < 0 or max(u for u, _ in pts) > L:
                if max(u for u, _ in pts) <= 0 or min(u for u, _ in pts) >= L:
                    continue
                pts = [(min(max(u, 0), L), z) for u, z in pts]
            B.vlak(IJZER, [st.p(u, z) for u, z in pts])


def makelaar(B, x, y, z, m):
    """Loden obelisk op een nokeind, met vier krullen en een geschakelde spits. m: voet, hals, top (hoogten), breed."""
    if B.detail < 1:
        return
    st = Stelsel((x, y, 0), (0, -1, 0))
    b = m["breed_m"] / 2
    hals, top = m["hals_m"], m["top_m"]
    gestapeld(B, st, LOOD, -b, b, -b, b, [(0, z), (-b * 0.75, hals)])
    h = top - hals
    rijen = [(0.07, 0), (0.07, 0.07), (0.025, 0.15), (0.035, 0.27), (0.025, 0.35), (0.115, 0.47), (0.115, 0.52), (0.03, 0.6), (0.064, 0.70),
             (0.064, 0.76), (0.02, 0.82), (0.055, 0.90), (0.045, 0.96), (0, 1.0)]
    if not fijn(B):
        rijen = [(0.06, 0), (0.03, 0.35), (0.11, 0.5), (0.03, 0.62), (0.06, 0.75), (0, 1.0)]
    for (r0, f0), (r1, f1) in zip(rijen, rijen[1:]):
        B.ring(IJZER, x, y, r0, hals + h * f0, r1, hals + h * f1, 8 if fijn(B) else 4)
    if B.detail < 2:
        return
    krul = [(0.11, -0.50), (0.21, -0.37), (0.285, -0.22), (0.285, -0.12), (0.225, -0.07), (0.165, -0.11), (0.16, -0.17), (0.20, -0.19)]
    klein = [(0.05, -0.16), (0.09, -0.10), (0.115, -0.04), (0.08, -0.01)]
    for nn in ((0, -1, 0), (1, 0, 0)):
        s_ = Stelsel((x, y, 0), nn)
        for s in (-1, 1):
            lint(B, s_, IJZER, [(s * u, hals + v) for u, v in krul], 0.034, 0)
            if fijn(B):
                lint(B, s_, IJZER, [(s * u, hals + v) for u, v in klein], 0.028, 0)
                lint(B, s_, IJZER, [(s * u, hals + v) for u, v in ((0.21, -0.36), (0.17, -0.27), (0.10, -0.24))], 0.022, 0)


def spitskapel(B, o, n, tg, m):
    """Smalle houten dakkapel onder een ingezwenkt leien spits met ijzeren top (vormtype F2 bij de bijgebouwen).

    o: midden van het voorvlak op het dak; n: kijkrichting; tg: tangens van het dakvlak.
    m: dorpel, dak (hoogten), breed, dakje (breedte), raam [breedte, onder, boven], spits [[hoogte, halve breedte], ...], top."""
    if B.detail < 1:
        return
    st = Stelsel((o[0], o[1], 0), n)
    z0, z1, b, w = m["dorpel_m"], m["dak_m"], m["breed_m"] / 2, m["dakje_m"] / 2
    rb, r0, r1 = m["raam_m"]

    def terug(z):
        return -(z - z0) / tg

    for s in (-1, 1):                                  # wangen
        v = [st.p(s * b, z0, 0), st.p(s * b, z0, terug(z0) - 0.02), st.p(s * b, z1, terug(z1)), st.p(s * b, z1, 0)]
        B.vlak(LOOD, v if s > 0 else v[::-1])
    verf = "luifelrand"
    g = rb / 2
    for a, c, za, zb in ((-b, -g, z0, z1), (g, b, z0, z1), (-g, g, z0, r0), (-g, g, r1, z1)):
        B.vlak(verf, [st.p(a, za, 0), st.p(c, za, 0), st.p(c, zb, 0), st.p(a, zb, 0)])
    B.vlak("glas", [st.p(-g, r0, -0.05), st.p(g, r0, -0.05), st.p(g, r1, -0.05), st.p(-g, r1, -0.05)])
    B.vlak("roet", [st.p(-g, r0, -0.12), st.p(g, r0, -0.12), st.p(g, r1, -0.12), st.p(-g, r1, -0.12)])
    B.sdoos(st, verf, -b - 0.04, b + 0.04, z0 - 0.09, z0 + 0.04, -0.1, 0.06)
    if "loodslab_m" in m:                              # onder de dorpel ligt een loodslab over de leien
        a, zl = b + 0.02, m["loodslab_m"]
        B.vlak(LOOD, [st.p(-a + 0.05, zl, terug(zl) + 0.02), st.p(a - 0.05, zl, terug(zl) + 0.02), st.p(a, z0 - 0.07, terug(z0 - 0.07) + 0.02), st.p(-a, z0 - 0.07, terug(z0 - 0.07) + 0.02)])
    B.sdoos(st, verf, -b - 0.04, b + 0.04, z1 - 0.07, z1, terug(z1), m["voor_m"] - 0.12)   # de lijst onder het uitstekende spits
    B.sdoos(st, verf, -b - 0.04, b + 0.04, z1 - 0.14, z1 - 0.07, terug(z1), m["voor_m"] - 0.22)
    if fijn(B):
        for a, c, za, zb in ((-g - 0.05, -g, r0 - 0.05, r1 + 0.05), (g, g + 0.05, r0 - 0.05, r1 + 0.05), (-g, g, r0 - 0.05, r0), (-g, g, r1, r1 + 0.05)):
            B.sdoos(st, HOUT, a, c, za, zb, -0.05, 0.02)
    # het spits: vooraan een halve achtkant met een hol profiel, erachter een nok die in het dakvlak loopt
    rij = m["spits_m"] if fijn(B) else m["spits_m"][::2] + ([m["spits_m"][-1]] if len(m["spits_m"]) % 2 == 0 else [])
    dm = 0.0                                           # het hart van het spits staat boven het voorvlak (doorsnede A-B)
    vk = m["voor_m"] / m["spits_m"][0][1]              # de voet steekt naar voren iets verder uit dan opzij

    def omtrek(h, r):
        q = r * 0.414
        return [st.p(-r, h, terug(h) if h < rij[-1][0] else dm), st.p(-r, h, dm + q * 0.8), st.p(-q, h, dm + r * vk), st.p(q, h, dm + r * vk), st.p(r, h, dm + q * 0.8), st.p(r, h, terug(h) if h < rij[-1][0] else dm)]

    # tot de helft van het spits loopt het dak naar achteren door; daarboven staat het los
    zn = m["nok_m"]
    for (h0, a0), (h1, a1) in zip(rij, rij[1:]):
        p, q = omtrek(h0, a0), omtrek(h1, a1)
        for i in range(1, 4):
            B.vlak("lei", [p[i], p[i + 1], q[i + 1], q[i]])
        if h1 <= zn + 1e-6:
            B.vlak("lei", [p[0], p[1], q[1], q[0]])
            B.vlak("lei", [p[4], p[5], q[5], q[4]])
        else:
            for r_, s in ((0, -1), (0, 1)):
                v = [st.p(s * a0, h0, dm + a0 * 0.414), st.p(s * a0, h0, dm - a0 * 0.8), st.p(s * a1, h1, dm - a1 * 0.8), st.p(s * a1, h1, dm + a1 * 0.414)]
                B.vlak("lei", v if s > 0 else v[::-1])
            B.vlak("lei", [st.p(a0, h0, dm - a0 * 0.8), st.p(-a0, h0, dm - a0 * 0.8), st.p(-a1, h1, dm - a1 * 0.8), st.p(a1, h1, dm - a1 * 0.8)])
    an = max(a for h, a in rij if h >= zn - 1e-6)
    # licht zink op de nok en in de kilgoten langs het hoofddak (809779: de drie lichte lijnen om elke dakkapel)
    B.vlak(ZINK, [st.p(-an, zn, dm - 0.02), st.p(an, zn, dm - 0.02), st.p(an, zn, terug(zn)), st.p(-an, zn, terug(zn))])
    kil = [(a, h) for h, a in rij if h <= zn + 1e-6]
    for s in (-1, 1):
        (a0, h0), h1 = kil[-1], zn - 0.12              # het zink slaat aan weerszijden over de nok
        a1 = a0 + (kil[-2][0] - a0) * (h0 - h1) / (h0 - kil[-2][1])
        e = 0.012
        v = [st.p(s * (a1 + e), h1, dm + 0.02), st.p(s * (a1 + e), h1, terug(h1)), st.p(s * (a0 + e), h0, terug(h0)), st.p(s * (a0 + e), h0, dm + 0.02)]
        B.vlak(ZINK, v if s > 0 else v[::-1])
        for (a0, h0), (a1, h1) in zip(kil, kil[1:]):
            dakvlak(B, [st.p(s * a0, h0 + LICHT, terug(h0)), st.p(s * (a0 + 0.13), h0 + LICHT, terug(h0)),
                        st.p(s * (a1 + 0.13), h1 + LICHT, terug(h1)), st.p(s * a1, h1 + LICHT, terug(h1))], ZINK)
    # ijzeren top met twee paar krullen, donker (809779)
    t0, t1 = rij[-1][0], m["top_m"]
    c = st.p(0, 0, dm)
    B.ring(IJZER, c.x, c.y, 0.06, t0 - 0.05, 0.025, t1 - 0.12, 6 if fijn(B) else 4)
    if B.detail < 2:
        return
    for r0, z0_, r1, z1_ in ((0.02, t1 - 0.17, 0.062, t1 - 0.11), (0.062, t1 - 0.11, 0.0, t1), (0.06, t0 - 0.02, 0.13, t0 + 0.02), (0.13, t0 + 0.02, 0.05, t0 + 0.07)):
        B.ring(IJZER, c.x, c.y, r0, z0_, r1, z1_, 6)
    k = 7 if fijn(B) else 4
    for vs in (Stelsel(c, n), Stelsel(c, (-n[1], n[0], 0)))[:2 if fijn(B) else 1]:   # krullen naar vier kanten, in het webmodel naar twee
        for f, r in ((0.08, 0.105), (0.44, 0.078)):
            z = t0 + (t1 - t0) * f
            for s in (-1, 1):
                lint(B, vs, IJZER, spiraal(0, z, s, 1, r, k, 1.45), 0.024, 0)


def schoorsteen(B, x, y, s):
    """Schoorsteen op een nok, gestapeld uit delen van baksteen en natuursteen.

    s: plaats, diep_factor (diepte gedeeld door breedte), delen [[materiaal, [[hoogte, breedte, afschuining], ...]], ...] van
    onder naar boven en banden [[onder, boven], ...]. Afschuining is het deel van de breedte dat op elke hoek wegvalt."""
    st = Stelsel((x, y, 0), (0, -1, 0))
    f = s["diep_factor"]

    def ring(z, b, a):
        u, d, c = b / 2, b / 2 * f, b * a
        if not c:
            return [st.p(*q) for q in ((-u, z, d), (u, z, d), (u, z, -d), (-u, z, -d))]
        return [st.p(*q) for q in ((-u + c, z, d), (u - c, z, d), (u, z, d - c), (u, z, c - d), (u - c, z, -d), (c - u, z, -d), (-u, z, c - d), (-u, z, d - c))]

    def deel(mat, rijen):
        for (z0, b0, a0), (z1, b1, a1) in zip(rijen, rijen[1:]):
            p, q = ring(z0, b0, a0), ring(z1, b1, a1)
            if len(p) == len(q):
                n = len(p)
                for i in range(n):
                    B.vlak(mat, [p[i], p[(i + 1) % n], q[(i + 1) % n], q[i]])
            else:                                      # van vierkant naar achtkant: op elke hoek een driehoek
                for i in range(4):
                    B.vlak(mat, [p[i], p[(i + 1) % 4], q[2 * i + 1], q[2 * i]])
                    B.vlak(mat, [p[(i + 1) % 4], q[(2 * i + 2) % 8], q[2 * i + 1]])

    if B.detail < 1:
        rijen = [r for _, d in s["delen"] for r in (d[0], d[-1])]
        deel(BAK, [(z, b, 0) for z, b, _ in rijen])
        B.vlak(BAK, ring(rijen[-1][0], rijen[-1][1], 0))
        return
    for mat, rijen in s["delen"]:
        deel(mat, rijen)
        for z0, z1 in s["banden_m"]:
            for (za, ba, a), (zb, bb, _) in zip(rijen, rijen[1:]):
                if mat == BAK and za <= z0 and z1 <= zb:
                    deel(STEEN, [(z, ba + (bb - ba) * (z - za) / (zb - za) + 0.012, a) for z in (z0, z1)])
    z, b, a = s["delen"][-1][1][-1]
    B.vlak(s["delen"][-1][0], ring(z, b, a))
    if B.detail >= 2:
        B.vlak("roet", ring(z + 0.004, b * 0.6, a))
