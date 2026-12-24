"""Stijlen met een wand van golfplaat op de keermuur aan de noordkant (C1.4.3, doorsnede GG).

Maten: [bouwdeel.kappen.lage_kap.stijl], .bekleding en .wand in gebouw.toml, uit 959-3224-1 scan 03, 04, 07, 08, 14 en 15.
Zeven tussenstijlen met de schoor aan de landkant en een halve gietijzeren kolom aan het perron; op x = 185 een eindstijl
met de schoor aan de perronkant, want daar verspringt de keermuur.
"""
import math

from .staal import Kader, met_gat, rondje, strook, t_profiel, vereenvoudigd, zet


def bouw(B, m):
    s = m.t["stijl"]
    n = len(s_x := m.t["stijl_x_m"])
    B.vorm("lage_kap_stijl")
    _stijl(B, m, 1)
    B.vorm("lage_kap_eindstijl")
    _stijl(B, m, -1)
    B.vorm("lage_kap_bekleding")
    _bekleding(B, m)
    for i, x in enumerate(s_x):
        zet(B, f"perronzijde.stijl_{i + 1:02d}", "lage_kap_stijl", m.plek(x, True))
        zet(B, f"perronzijde.bekleding_{i + 1:02d}", "lage_kap_bekleding", m.plek(x, True))
    eind = m.t["eindstijl_x_m"]
    zet(B, f"perronzijde.stijl_{n + 1:02d}", "lage_kap_eindstijl", m.plek(eind, True))
    B.vorm("lage_kap_wand")
    _wand(B, m, m.vak, True)
    for i, x in enumerate(s_x):
        zet(B, f"perronzijde.wand_{i + 1:02d}", "lage_kap_wand", m.plek(x + m.vak, True))
    kort = s_x[0] - m.t["wand"]["zuid_x_m"]
    B.vorm("lage_kap_wand_kort")
    _wand(B, m, kort, False)
    zet(B, "perronzijde.wand_kort", "lage_kap_wand_kort", m.plek(s_x[0], True))


def _stijl(B, m, kant):
    """kant = 1: schoor aan de landkant (tussenstijl); -1: aan de perronkant (eindstijl). e = van het hart naar de schoor."""
    from .lage_kap import draagstel
    s, G = m.t["stijl"], m.G
    p = lambda e, h: (s["g_m"] - kant * e, h)
    h0, h1 = s["h_m"]
    breed, dik = s["plaat_m"]
    d = dik / 2
    # kruis: doorgaande plaat in de doorsnede, dwarsplaat in de wand, vier hoekstalen
    G.doos(p(-breed / 2, 0)[0], p(breed / 2, 0)[0], h0, h1, -d, d)
    dw = s["dwarsplaat_m"]
    G.doos(s["g_m"] - d, s["g_m"] + d, h0, h1, -dw, dw)
    hb, hd = s["hoekstaal_m"]
    G.doos(s["g_m"] - hb, s["g_m"] + hb, h0, h1, -hd / 2, hd / 2, dicht=False)
    G.doos(s["g_m"] - hd / 2, s["g_m"] + hd / 2, h0, h1, -hb, hb, dicht=False)
    # schoor: plaat met een geklonken flens langs de buitenrand
    top, voet = (s[f"schoor_{z}_e_m"][kant < 0] for z in ("top", "voet"))
    knik = h0 if kant > 0 else s["eind_knik_h_m"]
    helling = (voet - top) / (h1 - knik)
    rand = lambda h: voet if h <= knik else top + (h1 - h) * helling
    pb, fb, fd = s["schoor_m"]
    lijn = [(rand(h), h) for h in ([h1, h0] if kant > 0 else [h1, knik, h0])]
    w = pb * math.hypot(1, helling)
    om = [p(e, h) for e, h in lijn] + [p(e - (w if h > h0 or kant > 0 else pb), h) for e, h in lijn[::-1]]
    los = 0.0003                    # platen in hetzelfde vlak liggen in het model een fractie uit elkaar, anders worden ze zwart
    G.plaat(om, -d - los, d + los)
    pr = [(n, c) for n, c in t_profiel(fb, fd, 0.060, 0.020)]
    # van boven naar beneden: links is naar +g; bij kant 1 ligt het lijf aan die kant
    lijn[-1] = (rand(h0 + 0.012), h0 + 0.012)                       # het haakse einde blijft boven de keermuur
    G.veeg([p(e, h) for e, h in lijn], [(kant * n, c) for n, c in pr], kop1=True)
    for a, b in (s["koppel_h_m"] if kant > 0 else s["eind_koppel_h_m"]):
        begin = -breed / 2 if b - a > 0.2 and a > 3 else hb
        G.plaat([p(begin, a), p(rand(a) - fd, a), p(rand(b) - fd, b), p(begin, b)], -d - 0.006 - los, d + 0.006 + los)
    # voet
    hv = s["voet_h_m"]
    G.plaat([p(-breed / 2, h0), p(voet - fd, h0), p(rand(hv) - fd, hv), p(-breed / 2, hv)], -d - 0.004, d + 0.004)
    vb, vd, vh = s["voet_flens_m"]
    v0, v1 = (p(e, 0)[0] for e in s["voet_e_m"])
    G.doos(v0, v1, h0, h0 + vd, -vb / 2, vb / 2)
    G.doos(v0, v1, h0 + vd, h0 + vh, -0.014, 0.014)
    b0, b1, bh, bd = s["anker_m"]
    for e in s["anker_e_m"]:
        G.plaat([p(e - b0 / 2, h0 + vd), p(e + b0 / 2, h0 + vd), p(e + b1 / 2, h0 + bh), p(e - b1 / 2, h0 + bh)], -bd / 2, bd / 2)
    if kant < 0:
        sb, sd, onder = s["eind_strip_m"]
        nb, no, nh = s["eind_neus_m"]
        z = s["eind_koppel_h_m"][2][0]
        for e in s["eind_strip_e_m"]:
            G.doos(p(e - sb / 2, 0)[0], p(e + sb / 2, 0)[0], onder, z, d, d + sd)
            G.plaat([p(e - nb, z), p(e - no, nh), p(e + no, nh), p(e + nb, z)], -d, d)
    # kop: twee hoekstalen onder de goot en de gording, daaronder een plaat met een holle hoek naar de stijl
    tr = m.t["trekstang"]
    fb, fd, lijf, w = tr["flens_m"]
    g0, g1 = s["kop_g_m"]
    z0, z1 = tr["h_m"]
    G.veeg([(g0, z1), (g1, z1)], [(-n, c) for n, c in t_profiel(fb, fd, lijf, w)], kop0=True, kop1=True)
    voor = "" if kant > 0 else "eind_"
    links, rechts = ([tuple(q) for q in s[f"{voor}kop_{z}_m"]] for z in ("links", "rechts"))
    o0, o1, oz = s["kop_onder_m"]
    onder = [] if kant < 0 else [(links[-1][0] + 0.03, links[-1][1] - 0.15), (o0, oz)]
    G.plaat([(g1, z0)] + links + onder + rechts, -d - 2 * los, d + 2 * los)
    if kant > 0:                                # hoekstalen op het kapiteel van de halve kolom
        G.veeg([(o0, oz), (o1, oz)], t_profiel(fb, fd, lijf, w), kop1=True)
    draagstel(B, m)
    _beugel(G, s, m.web)


def _beugel(G, s, web):
    """Versierde strip langs de voorkant van de goot aan de landkant."""
    rij, dik = s["beugel_m"], s["beugel_dik_m"] / 2
    if web:
        rij = [rij[1], rij[3], rij[4], rij[7], rij[-1]]
    for (g0, h0, b0), (g1, h1, b1) in zip(rij, rij[1:]):
        for t in (-dik, dik):
            q = [(g0 + t, h0, -b0 / 2), (g1 + t, h1, -b1 / 2), (g1 + t, h1, b1 / 2), (g0 + t, h0, b0 / 2)]
            G.vlak(q if t > 0 else q[::-1])
        if not web:
            for k in (-1, 1):
                q = [(g0 - dik, h0, k * b0 / 2), (g0 + dik, h0, k * b0 / 2), (g1 + dik, h1, k * b1 / 2), (g1 - dik, h1, k * b1 / 2)]
                G.vlak(q if k > 0 else q[::-1])
    b = s["beugel_krul_breed_m"] / 2
    krul = [tuple(q) for q in s["beugel_krul_m"]]
    G.plaat(krul[1:-1] if web else strook(krul, 2 * dik), -b, b)


def _bekleding(B, m):
    """Halve gietijzeren kolom tegen de stijl: achthoekig kapiteel, schacht met ringen, voet."""
    b, s = m.t["bekleding"], m.t["stijl"]
    z = s["h_m"][0]
    vlak = m.G.gedraaid(s["g_m"] + 0.004)              # a = x, b = h, c = naar het perron
    n = 5 if m.web else 8

    def huid(ringen):
        for r0, r1 in zip(ringen, ringen[1:]):         # van boven naar beneden
            for i in range(len(r0) - 1):
                vlak.vlak([r0[i], r1[i], r1[i + 1], r0[i + 1]])
    u = b["voor_plaat_m"]
    acht = lambda w: [(w, 0), (w, u + w * 0.414), (w * 0.414, u + w), (-w * 0.414, u + w), (-w, u + w * 0.414), (-w, 0)]
    kap = [[(a, z + h, c) for a, c in acht(w)] for w, h in b["kapiteel_m"]]
    huid(kap)
    laagste = b["kapiteel_m"][-1]
    vlak.vlak([(a, z + laagste[1], c) for a, c in acht(laagste[0])])                  # onderkant van het kapiteel
    prof = b["profiel_m"]
    if m.web:
        prof = vereenvoudigd(prof, 0.009)
    half = [(math.cos(math.pi * i / n), math.sin(math.pi * i / n)) for i in range(n + 1)]
    huid([[(r, z + h, 0)] + [(r * c, z + h, u + r * si) for c, si in half] + [(-r, z + h, 0)] for r, h in prof])
    # voetplaat met afgeronde hoeken: a = x, b = naar het perron, c = omhoog
    w, ro, dik = b["voetplaat_m"]
    hoek = [(w - ro + ro * math.cos(q), u + w - ro + ro * math.sin(q)) for q in (math.pi / 6 * i for i in range(4))]
    om = [(w, 0)] + hoek + [(-x, y) for x, y in hoek[::-1]] + [(-w, 0)]
    Kader(B, vlak.p(0, z, 0), vlak.a, vlak.c, vlak.b).plaat(om, 0, dik, achter=False)
    if m.web:
        return
    ro = b["oor_straal_m"]
    for a, h in b["oor_m"]:
        for k in (-1, 1):
            vlak.plaat(rondje((k * a, z + h), ro, 8), 0, 0.008, achter=False)
            vlak.plaat(rondje((k * a, z + h), 0.017, 6), 0.008, 0.022, achter=False)


def _wand(B, m, lang, sier):
    """Wand van een veld, met x = 0 bij de noordelijke stijl: golfplaat, en aan de perronkant de falbala, de band en de plint."""
    w, s = m.t["wand"], m.t["stijl"]
    e0, e1 = w["e_m"]
    G, g = m.G, s["g_m"]
    uit = w["begin_uit_stijl_m"]
    G.plaat([(g - e1, w["h_m"][0]), (g - e0, w["h_m"][0]), (g - e0, w["h_m"][1]), (g - e1, w["h_m"][1])], uit, lang - (uit if sier else 0), "kapdak")
    if not sier:
        return
    x0, x1 = w["sier_begin_m"], lang - w["sier_begin_m"]
    vlak = g - 0.004                             # voorkant van de versieringen: gelijk met de dwarsplaten
    top, hoog, steek = w["falbala_m"]
    lijst_uit, lijst_hoog = w["falbala_lijst_m"]
    n = 2 if m.web else 4
    lijst = [(lijst_uit * (1 - math.sin(q)), lijst_hoog * (1 - math.cos(q))) for q in (math.pi / 2 * i / n for i in range(n + 1))]
    if not m.web:                                # de kleine ronding onder de holle lijst
        lijst[-1:] = [(0.006, lijst_hoog), (0.0, lijst_hoog + 0.010)]
    _profiel(G, vlak, [(u, top - v) for u, v in lijst], x0, x1, "zink", kop=False)
    muur = G.gedraaid(vlak)                      # a = x, b = h, c = naar het perron
    tanden = round((x1 - x0) / steek)
    steek = (x1 - x0) / tanden
    (h1, r1), (h2, r2) = w["falbala_gat_m"]
    om = [(x1, top - lijst_hoog), (x0, top - lijst_hoog), (x0, top - hoog)]
    eind = [tuple(q) for q in w["falbala_eind_m"]]
    begin = [(x0 + a, top - b) for a, b in eind]
    ring = lambda c: [(c + r1 * math.cos(q), top - h1 + r1 * math.sin(q)) for q in (math.radians(v) for v in (228, 160, 90, 20, -48))]
    for i in range(tanden):
        a, t = x0 + steek * i, top - hoog
        c = a + steek / 2                        # hart van het gat tussen twee punten
        if not m.web:                            # de eerste en de laatste helft zijn niet uitgetand
            om += begin if i == 0 else _hap((a, t), (c, top - h1), h2, top, r2)
            om += ring(c)
            om += [(x0 + x1 - x, y) for x, y in begin[::-1]] if i == tanden - 1 else _hap((c, top - h1), (a + steek, t), h2, top, r2)
        else:
            om.append((c, top - h1 + r1))
        om.append((a + steek, t))
    if not m.web:
        ga, gb, gr = w["falbala_eind_gat_m"]
        for x in (x0 + ga, x1 - ga):
            om = met_gat(om, (x, top - gb), gr, 7)
    muur.plaat(om, 0, 0.002, "zink", rand=False, achter=False)
    if not m.web:
        for a, b in w["falbala_plaat_m"]:
            c, half = (a + b) / 2, 0.135
            muur.plaat([(c - half, top - lijst_hoog), (c + half, top - lijst_hoog), (c + half, top - 0.250), (c + 0.088, top - 0.297),
                        (c + 0.024, top - 0.222), (c, top - 0.214), (c - 0.024, top - 0.222), (c - 0.088, top - 0.297), (c - half, top - 0.250)], 0.002, 0.004, "zink", rand=False, achter=False)
    for naam in ("band", "plint"):
        _profiel(G, vlak, [(u, w[f"{naam}_boven_h_m"] - v) for u, v in w[f"{naam}_m"]], x0, x1, "zink")


def _hap(p, q, diep, top, r):
    """Halfrond gat op de schuine rand van een tand, met het hart op diep onder de bovenkant."""
    f = (top - diep - p[1]) / (q[1] - p[1])
    m = (p[0] + (q[0] - p[0]) * f, top - diep)
    d = math.hypot(q[0] - p[0], q[1] - p[1])
    t = ((q[0] - p[0]) / d, (q[1] - p[1]) / d)
    n = (-t[1], t[0])                            # links van de looprichting: de kant van de plaat
    return [(m[0] + r * (-t[0] * math.cos(a) + n[0] * math.sin(a)), m[1] + r * (-t[1] * math.cos(a) + n[1] * math.sin(a))) for a in (0, math.pi / 3, 2 * math.pi / 3, math.pi)]


def _profiel(G, g, lijn, x0, x1, mat, kop=True):
    """Lijst langs de wand: (uit, h) van boven naar beneden, uit = vanaf g naar het perron."""
    pts = [(g + u, h) for u, h in lijn]
    for p, q in zip(pts, pts[1:]):
        G.vlak([(*p, x0), (*q, x0), (*q, x1), (*p, x1)][::-1], mat)
    if kop:
        G.plaat(pts, x0, x1, mat, rand=False)
