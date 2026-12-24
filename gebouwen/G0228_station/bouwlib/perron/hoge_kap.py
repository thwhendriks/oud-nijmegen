"""Hoge kap van het hoofdperron: spanten, gordingen, dak en goten.

Maten: [[bouwdeel.kappen]] "hoofdperron" in gebouw.toml, uit HUA 959-3224-1 (1:5) en 959-3221 FF (1:50).
De lijnen van het spant komen uit spantvorm.py. Een spant en een gording zijn elk één vorm die vaker wordt geplaatst.
"""
import math

from mathutils import Matrix

from .gootbeugel import bovenvoorgoot
from .ligging import Ligging
from .spantvorm import Spantvorm, boog, omtrek_oost, omtrek_west, snij_lijn
from .staal import Kader, rondje, strook, t_profiel, vereenvoudigd, zet

STAP = 0.075        # grootste stap in de boog van een spant (rad): 6 mm pijl op R = 9,1 m
STAP_WEB = 0.13     # idem in het webmodel: 19 mm pijl
STAP_DAK = 0.03     # het dak is een glad vlak: 1 mm pijl


def bouw(B, D):
    lig = Ligging(D)
    kap = lig.kap
    sp = Spantvorm(kap["spant"])
    if B.detail >= 1:
        B.vorm("hoge_kap_spant")
        spant(B, lig, sp)
        for i, x in enumerate(lig.spanten):
            zet(B, f"perronzijde.spant_{i + 1:02d}", "hoge_kap_spant", Matrix.Translation((x, 0, 0)))
        gordingen(B, lig, sp)
    if B.detail >= 2 and not getattr(B, "web", False):
        bovenvoorgoot(B, lig)
    B.kies("perronzijde")
    dak(B, lig, sp)


# ---------------------------------------------------------------- spant

def _hoeken(a0, a1, stap=STAP):
    n = max(1, math.ceil(abs(a1 - a0) / stap))
    return [a0 + (a1 - a0) * i / n for i in range(n + 1)]


def spant(B, lig, sp):
    """Eén heel spant op x = 0, met de twee voeten, de trekstang en de vier hangstangen."""
    for naam, k in lig.kaders(B).items():
        v = getattr(sp, naam)
        _flenzen(k, sp, v)
        _vakwerk(B, k, sp)
        _knie(k, sp, v, omtrek_west(sp) if naam == "west" else omtrek_oost(sp))
        _trekstang(B, k, sp)
        for a, lang in zip((sp.a5, sp.a3), sp.m["hangstang_lang_m"]):
            _hangstang(B, k, sp, a, lang)
        if naam == "west":
            _voet_west(k, sp, v)
            _spanslot(k, sp)
        else:
            _voet_oost(B, k, sp, v, lig.kap)


def _flenzen(k, sp, v):
    b, d, h, w = sp.m["flens_m"]
    if getattr(k.B, "web", False):              # per flens een strip en de rug van de hoekstalen
        zo = v.m["oor_hol_onder_z_m"]
        k.band([sp.op(a, sp.Ru) for a in _hoeken(0, v.a_begin, STAP_WEB)], [(d, -b / 2), (d, b / 2)])
        k.band([sp.op(a, sp.Ru) for a in _hoeken(0, sp.a_eind, STAP_WEB)], [(d, 0), (h, 0)])
        k.band([sp.op(a, sp.Ri) for a in _hoeken(0, sp.a_raak, STAP_WEB)], [(0, -b / 2), (0, b / 2)])
        k.band([sp.op(a, sp.Ri) for a in _hoeken(0, sp.a_raak, STAP_WEB)], [(-h, 0), (0, 0)])
        k.band(vereenvoudigd([q for q in v.been[::-1] if q[1] > zo + 1e-6] + [(snij_lijn(v.been, zo), zo)] + [q for q in v.been[::-1] if q[1] < zo - 1e-6], 0.012),
               [(0, -b / 2), (0, b / 2)])
        return
    dik = 2 * d + sp.m["plaat_dik_m"]        # bij de knieplaat zit die plaat tussen de hoekstalen
    vak, voet = t_profiel(b, d, h, w), t_profiel(b, d, h, dik)
    k.veeg([sp.op(a, sp.Ru) for a in _hoeken(0, sp.a_eind)], vak)
    k.veeg([sp.op(a, sp.Ru) for a in _hoeken(sp.a_eind, v.a_begin)], voet, kop1=True)
    # de binnenflens zit aan de andere kant van zijn lijn
    om = lambda pr: [(-n, c) for n, c in pr]
    k.veeg([sp.op(a, sp.Ri) for a in _hoeken(0, sp.a_raak)], om(vak))
    # onder het oor ligt er een strip van 135 x 3 mm op de flens
    zo = v.m["oor_hol_onder_z_m"]
    grens = (snij_lijn(v.been, zo), zo)
    k.veeg([q for q in v.been[::-1] if q[1] > zo + 1e-6] + [grens], om(voet))
    bs, ds = sp.m["strip_m"]
    breed = [(n + (ds if n == 0 else 0), c * (bs / b if abs(c) == b / 2 else 1)) for n, c in om(voet)]
    k.veeg([grens] + [q for q in v.been[::-1] if q[1] < zo - 1e-6], breed, kop1=True)


def _op_cirkel(p, q, c, r):
    """Punt op de lijn p-q waar de afstand tot c gelijk is aan r, het dichtst bij q."""
    d = (q[0] - p[0], q[1] - p[1])
    f = (p[0] - c[0], p[1] - c[1])
    a, b, e = d[0] ** 2 + d[1] ** 2, 2 * (f[0] * d[0] + f[1] * d[1]), f[0] ** 2 + f[1] ** 2 - r * r
    w = math.sqrt(b * b - 4 * a * e)
    u = min(((-b + w) / (2 * a), (-b - w) / (2 * a)), key=lambda x: abs(x - 1))
    return (p[0] + d[0] * u, p[1] + d[1] * u)


def _vakwerk(B, k, sp):
    m = sp.m
    b, dik, _ = m["staaf_m"]
    c0, fl = m["flens_m"][3] / 2, m["flens_m"][1]
    ro, ri = sp.Ru - m["nagel_m"], sp.Ri + m["nagel_m"]
    for a0, a1 in sp.velden:
        # de staven lopen tot tegen de flens (lengte 515) en gaan daar niet doorheen
        for kant, (ra, rb) in ((1, (ro, ri)), (-1, (ri, ro))):
            p, q = sp.op(a0, ra), sp.op(a1, rb)
            d = math.dist(p, q)
            n = (-(q[1] - p[1]) / d * b / 2, (q[0] - p[0]) / d * b / 2)
            eind = {ro: sp.Ru - fl, ri: sp.Ri + fl}
            om = []
            for s in (-1, 1):
                p1, q1 = (p[0] + s * n[0], p[1] + s * n[1]), (q[0] + s * n[0], q[1] + s * n[1])
                om.append((_op_cirkel(q1, p1, sp.c, eind[ra]), _op_cirkel(p1, q1, sp.c, eind[rb])))
            om = [om[0][0], om[0][1], om[1][1], om[1][0]]
            if getattr(B, "web", False):
                k.vel(om, kant * (c0 + dik), keer=kant < 0)
                continue
            k.plaat(om, *sorted((kant * c0, kant * (c0 + dik))), rand=lambda u, w: {om.index(u), om.index(w)} in ({0, 1}, {2, 3}))
    if getattr(B, "web", False):
        return
    # de vulring op de kruising (rond 80 x 12 mm) zit tussen de twee staven en valt daar vrijwel achter weg: niet gebouwd
    w, dik = m["lasplaat_m"]
    for a in (sp.a5, sp.a3):
        # de plaat staat recht op de boog
        k.strip(sp.op(a, sp.Ri + 0.004), sp.op(a, sp.Ru - 0.004), w, -dik / 2, dik / 2)


def _knie(k, sp, v, omtrek):
    m = sp.m
    d = m["plaat_dik_m"] / 2
    if getattr(k.B, "web", False):
        k.vel(vereenvoudigd(omtrek, 0.02))
        k.vel(vereenvoudigd(v.oor, 0.02))
        return

    def vrij(p, q):
        """Een rand die niet onder een flens ligt."""
        op = [[abs(math.dist(r, sp.c) - R) < 1e-4 for R in (sp.Ru, sp.Ri)] + [any(math.dist(r, s) < 1e-6 for s in v.been)] for r in (p, q)]
        return not any(x and y for x, y in zip(*op))
    k.plaat(omtrek, -d, d, rand=vrij)
    oor, schijf = m["oor_dik_m"]
    k.plaat(v.oor, -oor / 2, oor / 2, rand=vrij)
    k.plaat(rondje(m["pen_m"], m["oor_straal_m"], 12), -schijf / 2, schijf / 2)
    # dubbelplaat over de volle breedte van de kast
    z0, z1 = v.m["band_z_m"]
    s0, h = v.m["rand_s_m"], m["flens_m"][2]
    k.plaat([(s0, z0), (snij_lijn(v.been, z0) - h, z0), (snij_lijn(v.been, z1) - h, z1), (s0, z1)], -d - 0.006, d + 0.006)


def _voet_west(k, sp, v):
    m = v.m
    z0 = m["been_onder_m"][1]
    d = sp.m["plaat_dik_m"] / 2 + 0.006
    if getattr(k.B, "web", False):              # alleen de voet op de kolom
        s0, s1, breed = m["onderflens_m"]
        k.doos(s0, s1, z0, z0 + 0.010, -breed / 2, breed / 2, dicht=False)
        return
    # strippen naast de plaat: daar komt de langsligger van de lichtband (C1.3) tegenaan
    (za, zb), (b0, b1) = m["strippen_z_m"], m["band_z_m"]
    for s0, s1 in m["strippen_s_m"]:
        for z0_, z1_ in ((za, min(zb, b0)), (b1, zb)):              # de dubbelplaat loopt ertussen door
            if z1_ > z0_:
                k.doos(s0, s1, z0_, z1_, -d, d, dicht=False)
    # kruisstijl van vier hoekstalen, steekt in de kolom
    b, dik = m["stijl_m"]
    k.doos(-b / 2, b / 2, *m["stijl_z_m"], -dik / 2, dik / 2, dicht=False)
    k.doos(-dik / 2, dik / 2, *m["stijl_z_m"], -b / 2, b / 2, dicht=False)
    s0, s1, breed = m["onderflens_m"]
    k.doos(s0, s1, z0, z0 + 0.010, -breed / 2, breed / 2)
    # tussenflens: hoekstalen met het lange been tegen de plaat, elk met een vulplaat eronder (doorsnede D-D)
    zt, (lang, kort, hd) = m["tussenflens_z_m"], m["tussenflens_m"]
    s1 = snij_lijn(v.been, zt) - sp.m["flens_m"][2]
    dv = sp.m["plaat_dik_m"] / 2 + hd
    k.doos(m["rand_s_m"], s1, zt - hd, zt, -dv - kort, dv + kort)
    k.doos(m["rand_s_m"], s1, zt - lang, zt - hd, -dv - hd, dv + hd)


def _voet_oost(B, k, sp, v, kap):
    m, mp, kk = v.m, kap["muurpijler"], kap["koker"]
    z0, z1 = m["been_onder_m"][1], m["boven_z_m"]
    s = m["rand_s_m"]
    breed, dik = m["rugplaat_m"]
    k.doos(s - dik, s, z0, z1, -breed / 2, breed / 2)
    if B.detail >= 2:
        r = m["anker_ring_m"] / 2
        for z in m["anker_z_m"]:
            for c in (-m["anker_uit_hart_m"], m["anker_uit_hart_m"]):
                g = k.gedraaid(s - dik, z)
                g.plaat(rondje((c, 0), r, 6), 0, dik + 0.004, rand=False, achter=False)
                g.plaat(rondje((c, 0), 0.021, 4), dik + 0.004, dik + 0.028, achter=False)
    h, hd = m["hoekstaal_m"]
    d = sp.m["plaat_dik_m"] / 2 + hd
    k.doos(s, s + h, z0, z1, -d, d)
    k.doos(s, s + hd, z0, z1, -h - 0.004, h + 0.004)
    s0, s1, breed = m["onderflens_m"]
    k.doos(s0, s1, z0, z0 + 0.010, -breed / 2, breed / 2)
    k.doos(s0, s1, z0 + 0.010, z0 + 0.065, -d, d)
    # console onder de kokergording
    b, hc = kk["console_m"]
    sk, zk = kk["s_m"], kk["z_m"][0]
    k.plaat([(sk - b / 2, zk), (sk - b / 2, zk - hc * 0.6), (sk - b / 2 + 0.05, zk - hc), (sk + b / 2 - 0.05, zk - hc), (sk + b / 2, zk - hc * 0.6), (sk + b / 2, zk)], -d, d)
    k.doos(sk - b / 2, sk + b / 2, zk - 0.010, zk, -0.085, 0.085)
    # de koker is met hoekstalen aan de knieplaat geklonken; de hoeken zijn afgeschuind
    (zk1, lh, dk), (u, r) = (kk["z_m"][1], kk["lijf_uit_hart_m"], kk["dekplaat_m"][1]), kk["aansluiting_m"]
    za, zb, dp, hk = zk + dk, zk1 - dk, sp.m["plaat_dik_m"] / 2, kk["hoekstaal_m"][1]
    for kant in (-1, 1):
        p, q = sk + kant * (lh + dk), sk + kant * (lh + dk + u)
        for c in (-1, 1):
            k.plaat([(p, za), (q - kant * r, za), (q, za + r), (q, zb - r), (q - kant * r, zb), (p, zb)],
                    *sorted((c * dp, c * (dp + hk))), rand=False)
            k.doos(p, p + kant * hk, za, zb, *sorted((c * dp, c * (dp + u))), dicht=False)
    # muurpijler met lagen
    lagen = mp["lagen_z_m"]
    for i, (za, zb) in enumerate(zip(lagen, lagen[1:])):
        s0, s1, b2 = *mp["s_m"], mp["breed_m"] / 2
        k.plaat([(s0, za), (s1, za), (s1, zb), (s0, zb)], -b2, b2, "baksteen" if i % 2 else "natuursteen",
                rand=lambda p, q: p[0] == q[0] == s1 or p[1] == q[1] == lagen[0])        # voorkant, zijden en onderkant: de rug zit tegen de gevel


# ---------------------------------------------------------------- trekstang en hangstangen

def _trekstang(B, k, sp):
    m = sp.m
    s, z = m["pen_m"]
    if getattr(B, "web", False):
        k.stang((s, z), (sp.half, z), m["trekstang_m"] / 2, 4)
        return
    n = 8 if B.detail >= 2 else 6
    vork, zeskant, sw = m["trekstang_kop_m"]
    r_oog, d_vork = m["vork_m"]
    hex_r = sw / math.sqrt(3)
    c0 = m["oor_dik_m"][1] / 2
    # vork om het oor
    hals = [(s + 0.045, z + 0.035), (s + vork, z + 0.030), (s + vork, z - 0.030), (s + 0.045, z - 0.035)]
    kop = [(s + r_oog * math.cos(a), z + r_oog * math.sin(a)) for a in [math.radians(g) for g in range(315, 44, -45)]]
    for kant in (-1, 1):
        # de kant tegen het oor en die tegen de vork zijn niet te zien: weglaten
        k.plaat(hals + kop, *sorted((kant * c0, kant * (c0 + d_vork))), voor=kant > 0, achter=kant < 0)
    # moeren op de pen
    c1 = c0 + d_vork
    for kant in (-1, 1):
        k.plaat(rondje((s, z), 0.040, 6), *sorted((kant * c1, kant * (c1 + 0.045))), voor=kant > 0, achter=kant < 0)
    # zeskant, stang, zeskant, schroefdraad
    vb, draad = m["spanslot_m"][0], m["spanslot_m"][1]
    midden = sp.half
    a0 = s + vork
    a1 = a0 + zeskant
    a3 = midden - 0.040
    a2 = a3 - draad
    k.stang((a0 - 0.02, z), (a1, z), hex_r, 6, True)
    k.stang((a1, z), (a2 - vb, z), m["trekstang_m"] / 2, n)
    k.stang((a2 - vb, z), (a2, z), hex_r, 6, True)
    k.stang((a2, z), (a3, z), 0.0325, 8)              # de einden zitten in het zeskant en in het spanslot


def _spanslot(k, sp):
    _, _, lang, hoog, breed = sp.m["spanslot_m"]
    bl, bb, sh = sp.m["spanslot_blok_m"]
    z = sp.m["pen_m"][1]
    g = k.gedraaid(sp.half, z)
    w, h = bb / 2, hoog / 2
    if getattr(k.B, "web", False):
        k.doos(sp.half - lang / 2, sp.half + lang / 2, z - h, z + h, -w, w)
        return
    acht = [(w, -sh / 2), (w, sh / 2), (w - 0.032, h), (0.032 - w, h), (-w, sh / 2), (-w, -sh / 2), (0.032 - w, -h), (w - 0.032, -h)]
    for kant in (-1, 1):
        g.plaat(acht, *sorted((kant * lang / 2, kant * (lang / 2 - bl))))
        k.doos(sp.half - lang / 2, sp.half + lang / 2, z - sh / 2, z + sh / 2, kant * w, kant * breed / 2)


def _hangstang(B, k, sp, a, lang):
    m = sp.m
    pen = sp.pen_hang(a)
    half = m["hangplaat_m"] / 2 / sp.Ri
    d, r = 0.010, m["hangstang_m"] / 2
    if getattr(B, "web", False):
        k.stang(sp.op(a, sp.Ri), (pen[0], m["pen_m"][1]), r, 3)
        return
    # hoekstaal 2 x 60 x 60 x 10 onder de binnenflens, met twee platen van 8 mm om de stang
    k.plaat([sp.op(a + half, sp.Ri), sp.op(a - half, sp.Ri), sp.op(a - half, sp.Ri - d), sp.op(a + half, sp.Ri - d)], -0.060, 0.060)
    onder = boog(pen, 0.036, math.radians(105), math.radians(255), 3)
    vorm = [sp.op(a + half, sp.Ri - d), sp.op(a - half, sp.Ri - d)] + onder
    k.plaat(vorm, -0.018, 0.018)
    eind = pen[1] - lang
    k.stang((pen[0], pen[1]), (pen[0], eind), r, 6)
    # beugel om de trekstang, in het vlak dwars op de kap
    hoog, breed, dik = m["beugel_m"]
    z = m["pen_m"][1]
    zo = z - m["trekstang_m"] / 2 - dik                 # onderkant
    r = (m["trekstang_m"] + dik) / 2                    # hartlijn om de stang; boven dezelfde straal
    dx = breed / 2 - 0.025                              # hoeken 95 mm uit elkaar
    zb = zo + hoog - 0.010 - dik - 0.025
    g = k.gedraaid(pen[0], 0)
    raak = math.pi / 2 + math.atan2(dx, zb - z)         # waar de bocht in de schuine zijde overgaat
    lijn = boog((dx, zb), r, 0, raak, 2) + boog((0, z), r, raak, 2 * math.pi - raak, 3) + boog((-dx, zb), r, 2 * math.pi - raak, 2 * math.pi, 2)
    h = dik / 2
    g.veeg(lijn, [(-h, -h), (h, -h), (h, h), (-h, h)], dicht=True)
    top = zo + hoog
    g.plaat([(-0.0325, top - 0.040), (0.0325, top - 0.040), (0.0225, top), (-0.0225, top)], -0.0275, 0.0275)
    k.plaat([(pen[0] + e, b) for e, b in ((-0.022, top - 0.068), (0.022, top - 0.068), (0.022, top - 0.040), (-0.022, top - 0.040))], -0.022, 0.022)


# ---------------------------------------------------------------- gordingen

def gordingen(B, lig, sp):
    """Vier vakwerkgordingen bij knooppunt 3, 5, 7 en 9. a = langs het perron, b = recht op de boog."""
    xs, g = lig.spanten, lig.kap["gording"]
    z_as = lig.z(sp.c[1])
    vak = xs[1] - xs[0]
    # knooppunt 3 en 5 aan de spoorkant, 7 en 9 aan de gevel; `naar` is de kant van de koppelstrip
    for knoop, a, maat in (("3", sp.a3, "3"), ("5", sp.a5, "5"), ("7", -sp.a5, "5"), ("9", -sp.a3, "3")):
        plek = Matrix.Translation((0, lig.y_as + sp.R * math.sin(a), z_as + sp.R * math.cos(a))) @ Matrix.Rotation(-a, 4, "X")
        # in het vlak van de gording wijst c naar de gevel (-y); aan de gevelkant zit de strip andersom
        kanten = (-1, 1) if maat == "5" else ((1,) if a > 0 else (-1,))
        for vorm in ("vak", "noord", "zuid"):
            B.vorm(f"hoge_kap_gording_{knoop}_{vorm}")
            k = Kader(B, (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0))
            _gording(B, k, g, g["flens_m"][maat], vorm, vak, kanten)
        for i, x in enumerate(xs[:-1]):
            zet(B, f"perronzijde.gording_{knoop}_{i + 1:02d}", f"hoge_kap_gording_{knoop}_vak", Matrix.Translation((x, 0, 0)) @ plek)
        zet(B, f"perronzijde.gording_{knoop}_noord", f"hoge_kap_gording_{knoop}_noord", Matrix.Translation((xs[-1], 0, 0)) @ plek)
        zet(B, f"perronzijde.gording_{knoop}_zuid", f"hoge_kap_gording_{knoop}_zuid", Matrix.Translation((xs[0], 0, 0)) @ plek)
    # koppelstrippen tussen 3-5, 5-7 en 7-9, één vorm per stijl over de hele kap; de koker heeft zijn stijlen op dezelfde plek
    B.vorm("hoge_kap_koppel")
    _koppelstrippen(lig.kaders(B), sp, lig.kap["koppel"], g)
    _koker_stijl(lig.kaders(B)["oost"], sp, lig.kap["koker"])
    n = 0
    for i, x in enumerate(xs):
        stijlen = (g["stijl_m"][0], g["stijl_m"][1], vak - g["stijl_m"][0]) if i < len(xs) - 1 else (*g["stijl_m"], g["noord_m"][0])
        for s in stijlen:
            n += 1
            zet(B, f"perronzijde.koppel_{n:02d}", "hoge_kap_koppel", Matrix.Translation((x + s, 0, 0)))


def _gording(B, k, g, flens, vorm, vak, kanten):
    """Eén vak. vorm: vak (10 m), noord (tot het bijgebouw) of zuid (loopt vanaf het spant naar -x)."""
    b, d, h = flens
    H = g["hoog_m"]
    w = g["lijf_dik_m"]
    kwart, midden = g["stijl_m"]
    plaat = 0.0105                              # halve plaat van het spant
    kant = -1 if vorm == "zuid" else 1
    eind = {"vak": vak - plaat, "noord": g["noord_m"][2], "zuid": g["zuid_m"][1]}[vorm]
    onder, boven = -H / 2, H / 2
    lijn = lambda z: [(kant * plaat, z), (kant * eind, z)]
    web = getattr(B, "web", False)
    if web:                                      # de flenzen als strip, met de normaal naar beneden
        for z in (boven - d, onder):
            k.band(lijn(z)[::kant], [(0, b / 2), (0, -b / 2)])
    else:
        pr = t_profiel(b, d, h, w)
        k.veeg(lijn(boven), [(-n * kant, c) for n, c in pr])
        k.veeg(lijn(onder), [(n * kant, c) for n, c in pr])
    # knopen: om en om boven en onder, met een stijl op een kwart, de helft en driekwart
    e, st = g["eerste_knoop_m"], g["knoop_m"]
    halve = [(e + i * st, i % 2 == 0) for i in range(9)]                          # 0,211 tot 2,451
    rest = [(kwart + (kwart - e - 8 * st) + i * st, i % 2 == 0) for i in range(9)]    # 2,657 tot 4,897
    if vorm == "zuid":
        groepen, stijlen = [(halve + [(e + 9 * st, False)], True)], []
    else:
        m = [(2 * midden - a, t) for a, t in rest[::-1]]
        if vorm == "vak":
            groepen = [(halve, True), (rest, False), (m, False), ([(vak - a, t) for a, t in halve[::-1]], True)]
            stijlen = [kwart, midden, vak - kwart]
        else:
            ln = g["noord_m"][0]
            slot = [(ln + (kwart - e - 8 * st) + i * st, i % 2 == 0) for i in range(7)]
            groepen, stijlen = [(halve, True), (rest, False), (m, False), (slot, True)], [kwart, midden, ln]
    zn = H / 2 - g["nagel_m"]
    for knopen, zwaar in groepen:
        for i, ((a0, t0), (a1, t1)) in enumerate(zip(knopen, knopen[1:])):
            p, q = (kant * a0, zn if t0 else -zn), (kant * a1, zn if t1 else -zn)
            zij = 1 if i % 2 else -1
            br, dk = g["hoekstaal_m"] if zwaar else g["licht_m"]
            if web:
                k.strip(p, q, br, zij * w / 2, zij * w / 2, enkel=True)
                continue
            if zwaar and i % 2:
                k.hoekstaal(p, q, br, dk, zij * w / 2, zij)
            else:
                k.strip(p, q, br, zij * w / 2, zij * (w / 2 + dk))
        if zwaar and B.detail >= 2 and not web:
            for a, t in knopen:                          # hoekplaten
                # van boven zit hij tussen de hoekstalen van de rand; alleen wat eronder uitsteekt, anders vallen er vlakken samen
                z1, z0 = (H / 2 - h, H / 2 - h - 0.045) if t else (h - H / 2, h + 0.045 - H / 2)
                b1 = 0.060 + 0.035 * 0.045 / (h + 0.045 - d)
                k.plaat([(kant * (a - b1), z1), (kant * (a + b1), z1), (kant * (a + 0.060), z0), (kant * (a - 0.060), z0)], -w / 2, w / 2, rand=False)
    bs, ds = g["stijl_plaat_m"]
    for a in stijlen:
        if web:
            k.vel([(a - bs / 2, onder), (a + bs / 2, onder), (a + bs / 2, boven), (a - bs / 2, boven)])
            continue
        k.doos(a - bs / 2, a + bs / 2, onder + d, boven - d, -ds / 2, ds / 2, dicht=False)
        for c in kanten:
            k.doos(a - 0.009, a + 0.009, onder + d, boven - d, c * ds / 2, c * (ds / 2 + g["stijl_been_m"]), dicht=False)
    # aansluitingen: plaat en hoekstalen aan het spant, en aan de gevel van het bijgebouw een plaat met ankers
    ap = g["aansluitplaat_m"]
    einden = [(kant * plaat, kant)] + ([(eind, -1)] if vorm == "vak" else [])
    for a, r in () if web else einden:
        for lang, c in ((ap, 0.011), (0.008, 0.076), (0.065, 0.019)):
            # zonder de kant tegen het spant en zonder de boven- en onderkant tegen de flenzen
            k.plaat([(a, onder + d), (a + r * lang, onder + d), (a + r * lang, boven - d), (a, boven - d)], -c, c,
                    rand=lambda p, q: p[0] == q[0] != a)
    if vorm != "vak":
        mb, md = g["muurplaat_m"]
        a = kant * eind
        k.doos(a, a - kant * 0.162, onder + d, boven - d, -0.018, 0.018)
        k.doos(a, a - kant * md, onder, boven, -mb / 2, mb / 2)
        k.doos(a, a - kant * 0.130, onder - 0.012, onder, -0.130, 0.130)
        k.doos(a, a - kant * 0.012, onder - 0.120, onder - 0.012, -0.150, 0.150)
        if B.detail >= 2 and not web:
            wk = Kader(B, k.p(a - kant * md, 0), k.c, k.b, k.a * -kant, k.mat)
            for c, z in ((-0.130, 0.085), (0.130, 0.085), (-0.130, -0.085), (0.130, -0.085), (-0.1, onder - 0.066), (0.1, onder - 0.066)):
                wk.plaat(rondje((c, z), 0.032, 8), 0, 0.012, achter=False)
                wk.plaat(rondje((c, z), 0.018, 6), 0.012, 0.032, achter=False)


def _koppelstrippen(kk, sp, ko, g):
    lang, hoog, dik = ko["schetsplaat_m"]
    breed, sd = ko["strip_m"]
    w = g["stijl_plaat_m"][1] / 2
    for naam, k in kk.items():
        web = getattr(k.B, "web", False)

        def stuk(a, richting):
            """Schetsplaat aan de gording op hoek a, in de richting +1 = naar het midden. Geeft het eind van de strip."""
            t = (math.cos(a) * richting, math.sin(a) * richting)       # raaklijn aan de boog
            m = sp.op(a, sp.R)
            p0 = (m[0] + t[0] * w, m[1] + t[1] * w)
            p1 = (m[0] + t[0] * lang, m[1] + t[1] * lang)
            k.strip(p0, p1, hoog, -dik / 2, dik / 2, enkel=web)
            f = lang - ko["overlap_m"]
            return (m[0] + t[0] * f, m[1] + t[1] * f)
        p, q = stuk(sp.a3, 1), stuk(sp.a5, -1)
        k.strip(p, q, breed, dik / 2, dik / 2 + sd, enkel=web)
        r = stuk(sp.a5, 1)
        k.strip(r, (sp.half, r[1]), breed, dik / 2, dik / 2 + sd, enkel=web)      # tot het midden; de andere helft komt van de andere kant


# ---------------------------------------------------------------- dak en goten

def dak(B, lig, sp):
    kk, kap = lig.kaders(B), lig.kap
    x0, x1 = lig.x0, lig.x1
    dek, dik = kap["dek"], kap["bedekking_m"]
    for naam, k in kk.items():
        v = getattr(sp, naam)
        # langs de boog, met een recht stuk langs de raaklijn tot de rand boven de goot
        s1 = dek["rand_s_m"][naam]
        hoeken = _hoeken(0, v.a_begin, STAP_DAK)
        t = math.tan(v.a_begin)
        b, u = [], []
        for lijst, r in ((b, sp.Ru + dik), (u, sp.Ru + 0.002)):
            lijst += [sp.op(a, r) for a in hoeken]
            e = lijst[-1]
            lijst.append((s1, e[1] - (e[0] - s1) * t))
        # in het midden sluiten de twee helften op elkaar aan: daar geen rand
        k.plaat(b + u[::-1], x0, x1, "kapdak", rand=lambda p_, q_: abs(p_[0] - sp.half) > 1e-6 or abs(q_[0] - sp.half) > 1e-6)
        if B.detail < 1:
            continue
        go = kap["goot"]
        lijn = [tuple(q) for q in go[naam + "_m"]]
        k.plaat(strook(lijn, go["dik_m"]), x0, x1, "zink")
        k.plaat(rondje(lijn[-1], go["kraal_m"], 6), x0, x1, "zink")
    if B.detail < 1:
        return
    _koker(kk["oost"], sp, kap["koker"], x0, x1)


def _koker(k, sp, kk, x0, x1):
    """Kokergording boven de voet aan de gevel, met de hoekstaalregel onder de golfplaat. Tussen die twee is de strook open."""
    s, (z0, z1), lh = kk["s_m"], kk["z_m"], kk["lijf_uit_hart_m"]
    b, d = kk["dekplaat_m"]
    h, hd = kk["hoekstaal_m"]
    k.doos(s - b / 2, s + b / 2, z0, z0 + d, x0, x1)
    k.doos(s - b / 2, s + b / 2, z1 - d, z1, x0, x1)
    for kant in (-1, 1):
        k.doos(s + kant * lh, s + kant * (lh + d), z0 + d, z1 - d, x0, x1)
        for za, zb in ((z0 + d, z0 + d + hd), (z1 - d - hd, z1 - d)):
            k.doos(s + kant * (lh + d), s + kant * (lh + d + h), za, zb, x0, x1)
        for za, zb in ((z0 + d + hd, z0 + d + h), (z1 - d - h, z1 - d - hd)):
            k.doos(s + kant * (lh + d), s + kant * (lh + d + hd), za, zb, x0, x1)
    wortel, t, n = _regel(sp, kk)
    been, dik = kk["regel_m"]
    uit = lambda u, v: (wortel[0] + t[0] * u + n[0] * v, wortel[1] + t[1] * u + n[1] * v)
    k.plaat([wortel, uit(been, 0), uit(dik, dik), uit(0, been)], x0, x1)


def _regel(sp, kk):
    """Hoekstaal onder de golfplaat: de hoek tegen het dak, de richting langs het dak omhoog en die haaks naar binnen."""
    s0 = kk["regel_s_m"]
    a = math.asin((sp.half - s0) / sp.Ru)
    return sp.op(a, sp.Ru), (math.cos(a), math.sin(a)), (math.sin(a), -math.cos(a))


def _koker_stijl(k, sp, kk):
    """Op een kwart, de helft en driekwart van elk vak: een geklonken stijl op het lijf en een stoel onder de regel (x = 0)."""
    s, (z0, z1), lh = kk["s_m"], kk["z_m"], kk["lijf_uit_hart_m"]
    d, (h, hd), breed = kk["dekplaat_m"][1], kk["hoekstaal_m"], kk["stijl_breed_m"]
    for kant in (-1, 1):
        k.doos(s + kant * (lh + d), s + kant * (lh + d + hd), z0 + d + h, z1 - d - h, -breed / 2, breed / 2, dicht=False)
    (sa, sb), (onder, boven) = kk["stoel_s_m"], kk["stoel_breed_m"]
    wortel, _, n = _regel(sp, kk)
    been = kk["regel_m"][0]
    top = sp.op(math.asin((sp.half - kk["stoel_top_s_m"]) / sp.Ru), sp.Ru)
    om = [(sa, z1), (sb, z1), (wortel[0] + n[0] * been, wortel[1] + n[1] * been), wortel, top]
    w = [(onder + (boven - onder) * (z - z1) / (wortel[1] - z1)) / 2 for _, z in om]      # naar boven toe smaller
    k.vlak([(*p, c) for p, c in zip(om, w)])
    k.vlak([(*p, -c) for p, c in zip(om, w)][::-1])
    for i, j in ((1, 2), (4, 0)):                    # de voorkant en de schuine achterkant
        k.vlak([(*om[i], -w[i]), (*om[j], -w[j]), (*om[j], w[j]), (*om[i], w[i])])
