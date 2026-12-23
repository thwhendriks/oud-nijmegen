"""De versiering aan de koppen van de middenperronkap (C5.2): tanden, rol, schilden en krullen tegen de eindspanten, en
het tandbord met de rol aan de luifeleinden.

Maten: [bouwdeel.kappen.sier] en [bouwdeel.kappen.luifelsier] in gebouw.toml, uit HUA 959-3348-1 scan 12. De prentbriefkaart
RAN 21.12122/58081 (1915) laat dezelfde onderdelen zien aan de zuidkop.
"""
import math

from mathutils import Matrix

from .staal import Kader, oppervlak, rondje, strook, zet

ZINK = "zink"


def bouw(B, kap):
    t = kap.t["sier"]
    B.vorm("midden_sier")
    _eindspant(B, kap, t)
    for naam, x, hoek in (("zuid", kap.x0, math.pi), ("noord", kap.x1, 0)):
        zet(B, f"perronzijde.midden_sier_{naam}", "midden_sier", Matrix.Translation((x, kap.y_as, kap.peil)) @ Matrix.Rotation(hoek, 4, "Z"))
    for naam, uit in (("plus", 1), ("min", -1)):
        B.vorm("midden_luifelsier_" + naam)
        _luifeleind(B, kap, uit)
    for i, (x, hal, naam) in enumerate(((kap.x0, False, "min"), (kap.x0, True, "plus"), (kap.x1, False, "plus"), (kap.x1, True, "min"))):
        zet(B, f"perronzijde.midden_luifelsier_{i + 1}", "midden_luifelsier_" + naam, kap.plek(x, hal))
    B.kies("perronzijde")


# ---------------------------------------------------------------- eindspant

class Boog:
    """Rekent van (w, hoek, r) naar de assen van de vorm: x naar buiten, y over de breedte, z boven peil."""

    def __init__(self, B, zc):
        self.B, self.zc = B, zc

    def p(self, w, a, r):
        return (w, r * math.sin(a), self.zc + r * math.cos(a))

    def ring(self, omtrek, hoeken, koppen=True):
        """Sleept een gesloten omtrek (w, r) langs de boog."""
        if oppervlak(omtrek) < 0:
            omtrek = omtrek[::-1]
        for a0, a1 in zip(hoeken, hoeken[1:]):
            for p, q in zip(omtrek, omtrek[1:] + omtrek[:1]):
                self.B.vlak(ZINK, [self.p(p[0], a0, p[1]), self.p(q[0], a0, q[1]), self.p(q[0], a1, q[1]), self.p(p[0], a1, p[1])][::-1])
        if koppen:
            self.B.vlak(ZINK, [self.p(w, hoeken[-1], r) for w, r in omtrek][::-1])
            self.B.vlak(ZINK, [self.p(w, hoeken[0], r) for w, r in omtrek])

    def kader(self, a):
        """a = w naar buiten, b = r, c = langs de boog."""
        s, c = math.sin(a), math.cos(a)
        return Kader(self.B, (0, 0, self.zc), (1, 0, 0), (0, s, c), (0, -c, s), ZINK)

    def front(self, a):
        """a = langs de boog, b = r, c = w naar buiten."""
        s, c = math.sin(a), math.cos(a)
        return Kader(self.B, (0, 0, self.zc), (0, c, -s), (0, s, c), (-1, 0, 0), ZINK)


def _verdeel(a0, a1, stap):
    n = max(1, math.ceil((a1 - a0) / stap - 1e-9))
    return [a0 + (a1 - a0) * i / n for i in range(n + 1)]


def _eindspant(B, kap, t):
    b, web, gr = Boog(B, kap.sp.c[1]), kap.web, math.radians
    eind = t["eind_rad"]
    hoeken = _verdeel(-eind, eind, gr(6 if web else 2))
    w0, w1 = t["voorplaat_w_m"]
    # omgezette rand en halfronde plaat
    m, rm, r = t["rol_m"]
    rol = [(m + r * math.sin(h), rm + r * math.cos(h)) for h in (math.pi * i / (4 if web else 10) for i in range((4 if web else 10) + 1))]
    lijn = [(t["omzet_m"][0][0], rm + r)] + rol + [tuple(p) for p in t["rol_voet_m"]]
    if web:
        b.ring([(w0, rm + r)] + rol + [(w1, t["rol_voet_m"][-1][1]), (w0, t["rol_voet_m"][-1][1])], hoeken)
    else:
        b.ring(strook(lijn, t["rol_dik_m"]), hoeken)
        b.ring(strook([tuple(p) for p in t["omzet_m"]], t["rol_dik_m"]), hoeken)
    _tanden(b, t, web)
    # afdekking naar het dak
    e = t["dek_eind_rad"]
    dek = [tuple(p) for p in t["dek_m"]]
    b.ring(strook(dek[-2:] if web else dek, 0.002), _verdeel(-e, e, gr(6 if web else 2)))
    b.ring(strook([tuple(p) for p in t["staand_m"]], 0.0015), _verdeel(-e, e, gr(6 if web else 2)), koppen=False)
    for g in t["knoop_graden"]:
        _schild(b, gr(g), t, web)
    if web:
        return
    # strook met lipjes: om de 2 graden, tussen de schilden
    lip, half = [tuple(p) for p in t["lip_m"]], gr(t["lip_breed_graden"]) / 2
    b.ring(strook([lip[0], (lip[0][0], t["lip_r_m"])], 0.0015), hoeken)
    lip[0] = (lip[0][0], t["lip_r_m"])
    g1 = t["beugel_eind_graden"]
    for g in range(-g1 + 2, g1, 2):
        if g not in t["knoop_graden"]:
            b.ring(strook(lip, 0.0015), [gr(g) - half, gr(g), gr(g) + half])
    # beugels naar de bovenflens van het spant
    breed, dik = t["beugel_strip_m"]
    for g in range(-g1, g1 + 1, 2):
        b.kader(gr(g)).plaat(strook([tuple(p) for p in t["beugel_m"]], dik), -breed / 2, breed / 2)
    # bouten door halfronde plaat en strook
    rb, steek, straal = t["bout_m"]
    n = round(2 * eind * rb / steek)
    for i in range(n):
        a = -eind + 2 * eind * (i + 0.5) / n
        b.front(a).plaat([(p, rb + q) for p, q in rondje((0, 0), straal, 6)], -0.1495, -0.1445, achter=True, voor=False)
    # voet: gegoten prop met een slakkenkrul
    p0, p1 = t["prop_w_m"]
    for kant in (-1, 1):
        k = b.front(kant * math.radians(45))
        k.plaat([(kant * s, r) for s, r in t["prop_m"]], -p1, -p0)
        k.plaat(strook([(kant * s, r) for s, r in t["prop_krul_m"]], 0.007), -p1 - 0.005, -p0 + 0.005)


def _tanden(b, t, web):
    """Voorplaat: per 2 graden één tand, met ronde dalen en een halfronde hap in elke flank."""
    w0, w1 = t["voorplaat_w_m"]
    boven, onder = t["voorplaat_r_m"]
    r_dal, r_rond = t["tand_dal_m"]
    r_punt, (hap_op, hap_r) = t["tand_punt_r_m"], t["tand_hap_m"]
    stap = math.radians(1)
    laatste = t["beugel_eind_graden"]
    s, c = math.sin(stap), math.cos(stap)
    dal, punt = (r_dal * s, r_dal * c), (0, r_punt)
    lang = math.dist(dal, punt)
    e = ((punt[0] - dal[0]) / lang, (punt[1] - dal[1]) / lang)
    op = lambda d: (dal[0] + e[0] * d, dal[1] + e[1] * d)
    flank = [dal]
    if not web:
        # het ronde dal: van de as van het dal (naar buiten) langs de cirkel tot de flank
        h0, h1 = math.atan2(c, s), math.atan2(e[1], e[0]) + 2 * math.pi        # rond het hart van het dal, linksom
        flank = [(dal[0] + r_rond * math.cos(h0 + (h1 - h0) * i / 5), dal[1] + r_rond * math.sin(h0 + (h1 - h0) * i / 5)) for i in range(6)]
        m, n = op(hap_op), (e[1], -e[0])                       # n wijst van de tand af; de hap gaat naar de andere kant
        n = n if n[0] > 0 else (-n[0], -n[1])
        flank += [(m[0] - e[0] * hap_r * math.cos(q) - n[0] * hap_r * math.sin(q), m[1] - e[1] * hap_r * math.cos(q) - n[1] * hap_r * math.sin(q))
                  for q in (math.pi * i / 5 for i in range(6))]
    onderkant = [punt] + flank[::-1]                              # rechter helft, van de punt naar het dal
    om = onderkant + [(boven * s, boven * c), (-boven * s, boven * c)] + [(-x, r) for x, r in onderkant[:0:-1]]
    for g in range(-laatste + 2, laatste, 2):
        k = b.front(math.radians(g))
        k.plaat(om, -w1, -w0, rand=False if web else lambda p, q: p[1] < 9.15 and q[1] < 9.15)
    # achter het schild van knooppunt 1 houden de tanden op: een halve tand, en een recht stuk tot het eind
    a0, a1 = math.radians(laatste), t["eind_rad"]
    for kant in (-1, 1):
        k = b.front(kant * a0)
        k.plaat([(-kant * x, r) for x, r in onderkant] + [(-kant * boven * s, boven * c), (0, boven)], -w1, -w0, rand=False)
        b.ring([(w0, onder), (w1, onder), (w1, boven), (w0, boven)], sorted((kant * a0, kant * a1)), koppen=not web)


def _schild(b, a, t, web):
    w0, w1 = t["schild_w_m"]
    half = [tuple(p) for p in t["schild_m"]]
    if web:
        half = [half[i] for i in (3, 6, 7, 10, 12)]
    k = b.front(a)
    k.plaat(half + [(-x, r) for x, r in half[::-1] if x > 0], -w1, -w0, rand=not web)
    if web:
        return
    k, dik = b.kader(a), t["krul_dik_m"]
    h = t["krul_boven_half_m"]
    k.plaat(strook([tuple(p) for p in t["krul_boven_m"]], dik), -h, h)
    h0, h1 = t["krul_oor_half_m"]
    oor = strook([tuple(p) for p in t["krul_oor_m"]], dik)
    for kant in (-1, 1):
        k.plaat(oor, *sorted((kant * h0, kant * h1)))
    # de middenstrook loopt naar beneden breder uit
    lijn = [tuple(p) for p in t["krul_midden_m"]]
    g0, g1, g2 = t["krul_midden_half_m"]
    lengte = [0]
    for p, q in zip(lijn, lijn[1:]):
        lengte.append(lengte[-1] + math.dist(p, q))
    bout = lengte[6]
    breed = [g0 + (g1 - g0) * s / bout if s < bout else min(g2, g1 + (g2 - g1) * (s - bout) / 0.12) for s in lengte]
    om = strook(lijn, dik)
    n = len(lijn)
    links, rechts = om[:n], om[n:][::-1]
    for i in range(n - 1):
        (h0, h1) = breed[i], breed[i + 1]
        for zij, keer in ((links, True), (rechts, False)):
            pts = [(*zij[i], -h0), (*zij[i + 1], -h1), (*zij[i + 1], h1), (*zij[i], h0)]
            k.vlak(pts[::-1] if keer else pts)
        for kant in (-1, 1):
            pts = [(*links[i], kant * h0), (*links[i + 1], kant * h1), (*rechts[i + 1], kant * h1), (*rechts[i], kant * h0)]
            k.vlak(pts if kant < 0 else pts[::-1])


# ---------------------------------------------------------------- luifeleinden

def _luifeleind(B, kap, uit):
    t, m, web = kap.t["luifelsier"], kap.luifel, kap.web
    s, c = math.sin(m.helling), math.cos(m.helling)
    d, h = m.hart(0, 0)
    k = Kader(B, (0, d, h), (0, c, s), (0, -s, c), (1, 0, 0), ZINK)                # a = u, b = v, c = langs het perron
    w, dik, vb = t["bord_w_m"], t["dik_m"], t["boven_v_m"]
    langs = lambda x0, x1: sorted((uit * x0, uit * x1))
    u0, u1 = t["u_m"]
    diep, r = t["dal_m"]
    laag, rk, gat = t["kop_m"]
    dalen, half = t["dal_u_m"], (t["dal_u_m"][0] - t["dal_u_m"][1]) / 2
    vd, vp, vo = vb - diep, vb - t["punt_m"], vb - laag
    # onderrand van buiten (u1) naar binnen (u0)
    nk = 4 if web else 12
    vk, uk = vo + rk, t["kop_uit_m"] - rk                                          # hart van de ronde kop, voorbij het rechte deel
    hoek = math.acos(-uk / rk)
    def kop(m_u, kant):
        """Van de zijkant om de ronde kop naar de onderkant; kant 1 is de buitenkant."""
        return [(m_u + kant * rk * math.cos(q), vk + rk * math.sin(q)) for q in (hoek - (hoek + math.pi / 2) * j / nk for j in range(nk + 1))]
    rand = [(u1, vb)] + kop(u1 + uk, 1) + [(u1 - 0.005, vo + 0.006), (u1 - 0.022, vo + 0.0165)]
    for i, u in enumerate(dalen):
        flank = math.atan2(vp - vd, half)
        if web:
            rand.append((u, vd))
        else:                                                                     # ronde uitsnijding, van buiten naar binnen
            a0, a1 = flank, math.pi - flank
            rand += [(u + r * math.cos(a0 + (a1 - a0) * j / 8), vd + r * math.sin(a0 + (a1 - a0) * j / 8)) for j in range(9)]
        if i < len(dalen) - 1:
            rand.append((u - half, vp))
    rand += [(0.565, 0.225), (0.530, 0.188), (0.490, 0.168), (0.445, vo)]
    rand += kop(u0 - uk, -1)[::-1] + [(u0, vb)]
    c0, c1 = langs(w, w + dik)
    k.plaat(rand, c0, c1, rand=not web)
    if not web:
        for m_u in (u1 + uk, u0 - uk):                                      # gat in de kop: donkere schijf
            k.plaat(rondje((m_u, vk), gat, 12), *langs(w - 0.001, w + dik + 0.001), "gietijzer")
    # bovenplaat en halfronde rol; in dit kader is a = langs het perron, b = v en c = u
    z = Kader(B, (0, d, h), (uit, 0, 0), (0, -s, c), (0, -uit * c, -uit * s), ZINK)
    wr, rr = t["rol_m"]
    nr = 4 if web else 10
    rol = [(w + wr + rr * math.sin(math.pi * i / nr), vb - rr + rr * math.cos(math.pi * i / nr)) for i in range(nr + 1)]
    voet, onder = t["rol_voet_m"]
    lijn = [(w - t["dek_m"], vb)] + rol + [(w + dik + voet, vb - 2 * rr - 0.004), (w + dik + 0.001, vb - 2 * rr - 0.012), (w + dik + 0.001, vb - onder)]
    z.plaat(strook(lijn if not web else lijn[:-2], dik), *sorted((-uit * u0, -uit * (u1 + 0.004))))
    if not web:                                                                   # de rol heeft bolle koppen
        for u, kant in ((u0, -1), (u1 + 0.004, 1)):
            ringen = [[(w + wr + (rr + dik / 2) * math.cos(f) * math.sin(math.pi * i / 6), vb - rr + (rr + dik / 2) * math.cos(f) * math.cos(math.pi * i / 6),
                        -uit * (u + kant * (rr + dik / 2) * math.sin(f))) for i in range(7)] for f in (0, math.pi / 6, math.pi / 3, math.pi / 2 * 0.98)]
            for r0, r1 in zip(ringen, ringen[1:]):
                for i in range(6):
                    q = [r0[i], r0[i + 1], r1[i + 1], r1[i]]
                    for d3 in ((q[0], q[1], q[2]), (q[0], q[2], q[3])):
                        z.vlak(d3[::-1] if kant > 0 else d3)
    if not web:
        for i in range(27):                                                       # bouten onder de rol, om de 100 mm
            u = u0 + 0.025 + i * 0.100
            k.plaat(rondje((u, vb - 0.082), 0.006, 6), *langs(w + dik, w + dik + 0.005))
