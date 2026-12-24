"""E4.2. Tramhuisje op het voorplein: piramidedak, vier portalen met boogkap en klok, schoorsteen met windvaan.

Het huisje staat om de oorsprong, met vier gelijke zijden. Per zijde loopt u van links naar
rechts voor wie ervoor staat; d is de afstand tot het midden. plaats_bij_spoor() zet het op zijn plek.
"""
import math

from mathutils import Matrix, Vector

from ..geo import Stelsel
from ..materialen import _basis, effen

HOUT = "tramhuis_hout"
PAN = "tramhuis_dakpan"
VOOR = 0.28   # de boogband steekt voor het portaal uit, bijna tot de goot


def _dakpan(naam, breed=0.18, hoog=0.23):
    """Geglazuurde pannen met het patroon evenwijdig aan de goot. Het gedeelde materiaal dakpan
    rekent met x + y en geeft op dit gedraaide dak scheve pannen. Maat uit GN1169-A (C)."""
    m, k, b = _basis(naam)
    g = k.n("ShaderNodeNewGeometry")
    langs = k.n("ShaderNodeVectorMath", {"operation": "CROSS_PRODUCT"}, {0: (0, 0, 1), 1: g.outputs["True Normal"]}).outputs[0]
    langs = k.n("ShaderNodeVectorMath", {"operation": "NORMALIZE"}, {0: langs}).outputs[0]
    u = k.n("ShaderNodeVectorMath", {"operation": "DOT_PRODUCT"}, {0: g.outputs["Position"], 1: langs}).outputs["Value"]
    z = k.n("ShaderNodeSeparateXYZ", ins={0: g.outputs["Position"]}).outputs[2]
    vec = k.n("ShaderNodeCombineXYZ", ins={0: u, 1: k.math("MULTIPLY", z, 1.71), 2: 0.0}).outputs[0]
    t = k.n("ShaderNodeTexBrick", {"offset": 0.0}, {
        "Vector": vec, "Color1": (0.06, 0.036, 0.03, 1), "Color2": (0.085, 0.047, 0.037, 1), "Mortar": (0.02, 0.013, 0.011, 1), "Scale": 1.0,
        "Mortar Size": 0.012, "Mortar Smooth": 0.6, "Bias": 0.0, "Brick Width": breed, "Row Height": hoog})
    k.nt.links.new(t.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.38
    golf = k.math("SINE", k.math("MULTIPLY", u, 2 * math.pi / breed))
    bump = k.n("ShaderNodeBump", ins={"Strength": 0.7, "Distance": 0.03, "Height": k.math("SUBTRACT", k.math("MULTIPLY", golf, 0.5), t.outputs[1])})
    k.nt.links.new(bump.outputs[0], b.inputs["Normal"])
    m.diffuse_color = (0.075, 0.042, 0.034, 1)


def _materialen():
    """Groen houtwerk en bruine pannen. De helderheid volgt de foto's, de kleur is een keuze (C)."""
    import bpy
    if HOUT not in bpy.data.materials:
        effen(HOUT, (0.05, 0.085, 0.05, 1), 0.45, vuil=0.2)
        _dakpan(PAN)


def _v(B, st, mat, u0, u1, z0, z1, d):
    """Vlak evenwijdig aan de zijde, naar buiten gekeerd."""
    B.vlak(mat, [st.p(u0, z0, d), st.p(u1, z0, d), st.p(u1, z1, d), st.p(u0, z1, d)])


def _bank(B, st, mat, u0, u1, z, d0, d1, onder=False):
    """Liggend vlak: bovenkant, of onderkant met onder=True."""
    p = [st.p(u0, z, d1), st.p(u1, z, d1), st.p(u1, z, d0), st.p(u0, z, d0)]
    B.vlak(mat, p[::-1] if onder else p)


def _wang(B, st, mat, u, z0, z1, d0, d1, rechts):
    """Vlak haaks op de zijde. rechts=True: naar +u gekeerd."""
    p = [st.p(u, z0, d1), st.p(u, z0, d0), st.p(u, z1, d0), st.p(u, z1, d1)]
    B.vlak(mat, p if rechts else p[::-1])


def _kappen(m, seg):
    """Doorsnede van de boogkap van links naar rechts: [(u, z buiten), (u, z binnen)]."""
    zc, r, ri = m["hoogte_klok_m"], m["boog_straal_m"], m["boog_binnenstraal_m"]
    hals = [((-u, z), (-u + 0.05, z - 0.13)) for u, z in ((1.22, 3.68), (1.06, 3.80), (0.86, 3.94))]
    boog = []
    for k in range(seg + 1):
        a = math.pi * (1 - k / seg)
        boog.append(((r * math.cos(a), zc + r * math.sin(a)), (ri * math.cos(a), zc + ri * math.sin(a))))
    return hals + boog + [((-a[0], a[1]), (-b[0], b[1])) for a, b in hals[::-1]]


def _portaal(B, st, m, zg, half, helling):
    """Uitbouw met deur, twee zijlichten, bovenlichten en de boogkap met de klok."""
    d, dw, b = m["portaal_diepte_m"], m["wand_diepte_m"], m["portaal_breedte_m"] / 2
    vloer, plint, regel, top = m["vloer_m"], m["hoogte_plint_m"], m["hoogte_tussenregel_m"], zg - 0.32
    deur, s = m["deur_breedte_m"] / 2, 0.12
    for u0 in (-b, -deur - s, deur, b - s):
        _v(B, st, HOUT, u0, u0 + s, vloer, top, d)
        _wang(B, st, HOUT, u0, vloer, top, d - 0.1, d, False)
        _wang(B, st, HOUT, u0 + s, vloer, top, d - 0.1, d, True)
    for u0, u1 in ((-b + s, -deur - s), (deur + s, b - s)):
        _v(B, st, "baksteen", u0, u1, vloer, plint, d - 0.02)
        _bank(B, st, HOUT, u0, u1, plint, d - 0.1, d - 0.02)
        _v(B, st, "glas", u0, u1, plint, regel, d - 0.08)
    _v(B, st, HOUT, -deur, deur, vloer, regel, d - 0.1)
    _v(B, st, "glas", -deur + 0.12, deur - 0.12, plint, regel - 0.18, d - 0.085)
    _bank(B, st, "natuursteen", -b - 0.05, b + 0.05, vloer + 0.03, d - 0.1, d + 0.12)
    _v(B, st, "natuursteen", -b - 0.05, b + 0.05, vloer - 0.1, vloer + 0.03, d + 0.12)
    # bovenlichten met roeden
    _v(B, st, "glas", -b + s, b - s, regel, top, d - 0.08)
    _v(B, st, HOUT, -b, b, regel - 0.06, regel + 0.08, d + 0.03)
    _bank(B, st, HOUT, -b, b, regel - 0.06, d - 0.1, d + 0.03, onder=True)
    _bank(B, st, HOUT, -b, b, regel + 0.08, d - 0.1, d + 0.03)
    for u in (-0.78, -0.21, 0.0, 0.21, 0.78):
        _v(B, st, HOUT, u - 0.015, u + 0.015, regel, top, d - 0.06)
    _v(B, st, HOUT, -b, b, regel + 0.4, regel + 0.43, d - 0.055)
    for rechts in (False, True):
        u = b if rechts else -b
        _wang(B, st, "baksteen", u, vloer, plint, dw - 0.1, d - 0.1, rechts)
        _wang(B, st, HOUT, u, plint, top, dw - 0.1, d - 0.1, rechts)
        ug = u + (0.01 if rechts else -0.01)
        _wang(B, st, "glas", ug, plint + 0.1, regel - 0.05, dw + 0.05, d - 0.18, rechts)
    # boogkap: voorplaat, boogband en zinken dak tot in het dakvlak
    prof = _kappen(m, 8)
    voor = d + VOOR
    B.vlak(HOUT, [st.p(-b, top, d), st.p(b, top, d)] + [st.p(q[0], q[1], d) for _, q in prof[::-1]])
    for (a0, i0), (a1, i1) in zip(prof[:-1], prof[1:]):
        B.vlak(HOUT, [st.p(*i0, voor), st.p(*i1, voor), st.p(*a1, voor), st.p(*a0, voor)])
        B.vlak(HOUT, [st.p(*i1, voor), st.p(*i0, voor), st.p(*i0, d), st.p(*i1, d)])
        g0, g1 = (half - (a[1] - zg) / helling for a in (a0, a1))
        B.vlak("zink", [st.p(*a0, voor), st.p(*a1, voor), st.p(a1[0], a1[1], min(g1, voor)), st.p(a0[0], a0[1], min(g0, voor))])
    zc, rk = m["hoogte_klok_m"], m["klok_middellijn_m"] / 2
    for mat, r, dd, nh in (("gietijzer", rk + 0.05, 0.03, 8), ("wijzerplaat_wit", rk, 0.05, 12)):
        B.vlak(mat, [st.p(r * math.cos(2 * math.pi * k / nh), zc + r * math.sin(2 * math.pi * k / nh), d + dd) for k in range(nh)])
    for hoek, lengte in ((60, 0.13), (84, 0.2)):   # even na enen, zoals op GN8177
        c, s_ = math.cos(math.radians(hoek)), math.sin(math.radians(hoek))
        B.vlak("gietijzer", [st.p(x * c - y * s_, zc + x * s_ + y * c, d + 0.06) for x, y in ((0, -0.01), (lengte, -0.006), (lengte, 0.006), (0, 0.01))])


def _wand(B, st, u0, u1, d, m, top, stijlen):
    """Wand met stenen plint, tussenregel en ramen. stijlen: [u, breedte] op het vlak."""
    vloer, plint, regel = m["vloer_m"], m["hoogte_plint_m"], m["hoogte_tussenregel_m"]
    _v(B, st, "baksteen", u0, u1, vloer, plint, d)
    _bank(B, st, HOUT, u0, u1, plint, d - 0.08, d)
    _v(B, st, "glas", u0, u1, plint, top, d - 0.08)
    _v(B, st, HOUT, u0, u1, regel - 0.06, regel + 0.08, d - 0.02)
    for u, b in stijlen:
        _v(B, st, HOUT, u - b / 2, u + b / 2, plint, top, d)


def _binnen(B, st, hoek, m, zo, dw, w, d, b, schuin, lang):
    """De binnenkant van één zijde en de hoek rechts ervan: plafond, achterkanten en een tussenwand naar de schoorsteen.

    Zonder deze vlakken kijkt u dwars door het huisje. Vlakken met u1 vóór u0 zijn naar binnen gekeerd."""
    vloer, plint, regel = m["vloer_m"], m["hoogte_plint_m"], m["hoogte_tussenregel_m"]
    dik, half = m["plint_dikte_m"], m["binnenwand_dikte_m"] / 2
    deur, s, r = m["deur_breedte_m"] / 2, 0.12, m["schoorsteen_m"] / 2
    zp = zo - 0.01                               # net onder het houten vlak van het overstek
    in_ = dik * math.tan(math.pi / 8)            # de binnenhoek van de achthoek ligt zoveel korter
    B.vlak(HOUT, [(0, 0, zp), st.p(w, zp, dw), st.p(-w, zp, dw)])
    B.vlak(HOUT, [(0, 0, zp), hoek.p(lang, zp, schuin), hoek.p(-lang, zp, schuin)])
    _bank(B, st, HOUT, -b, b, zp, dw, d - 0.1, onder=True)
    for vl, u0, u1, dd in ((st, -w + in_, -b, dw), (st, b, w - in_, dw), (hoek, -lang + in_, lang - in_, schuin)):
        _v(B, vl, HOUT, u1, u0, vloer, plint, dd - dik)
        _bank(B, vl, HOUT, u0, u1, plint, dd - dik, dd - 0.08)
        _v(B, vl, HOUT, u1, u0, regel - 0.06, regel + 0.08, dd - 0.1)
    for vl, u, br, dd in [(st, k * (w - 0.06), 0.12, dw) for k in (-1, 1)] + [(hoek, k * (lang - 0.05), 0.1, schuin) for k in (-1, 1)] \
            + [(hoek, -lang / 3, 0.08, schuin)]:
        _v(B, vl, HOUT, u + br / 2, u - br / 2, plint, zp, dd - 0.1)
    # portaal: deur, borstwering, stijlen, regel en wangen
    _v(B, st, HOUT, deur, -deur, vloer, regel, d - 0.14)
    for u0 in (-b, -deur - s, deur, b - s):
        _v(B, st, HOUT, u0 + s, u0, vloer, zp, d - 0.13)
    for u0, u1 in ((-b + s, -deur - s), (deur + s, b - s)):
        _v(B, st, HOUT, u1, u0, vloer, plint, d - 0.12)
    _v(B, st, HOUT, b, -b, regel - 0.06, regel + 0.08, d - 0.12)
    for rechts in (False, True):
        _wang(B, st, HOUT, (b - 0.04) if rechts else (-b + 0.04), vloer, zp, dw - dik, d - 0.12, not rechts)
    # schoorsteen tot de vloer, en de tussenwand van daar naar de rand van het hoekraam: zo heeft elk vertrek
    # één hoekraam, en kijkt u niet van het ene hoekraam door het volgende weer naar buiten
    _v(B, st, "baksteen", -r, r, vloer, zp, r)
    x, y, _ = hoek.p(lang - 0.05, 0, schuin - 0.09)
    n = math.hypot(x, y)
    dx, dy = x / n, y / n
    for k in (1, -1):
        van, tot = ((r * dx - k * half * dy, r * dy + k * half * dx), (x - k * half * dy, y + k * half * dx))
        if k > 0:
            van, tot = tot, van
        B.vlak(HOUT, [(*van, vloer), (*tot, vloer), (*tot, zp), (*van, zp)])


def _schoorsteen(B, m, zdak):
    """Gemetselde schoorsteen met deksteen, smeedijzeren kroon en windvaan (GN1169-A)."""
    r = m["schoorsteen_m"] / 2
    w = math.sqrt(2)

    def blok(mat, r0, z0, r1, z1):
        B.ring(mat, 0, 0, r0 * w, z0, r1 * w, z1, 4, math.pi / 4, math.pi * 9 / 4)

    kap, kroon, vaan, spits = m["schoorsteen_top_m"], m["kroon_top_m"], m["windvaan_m"], m["hoogte_spits_m"]
    blok("lood", r + 0.1, zdak - 0.1 * 0.72, r + 0.02, zdak + 0.18)
    blok("baksteen", r, zdak, r, kap - 0.26)
    blok("natuursteen", r + 0.05, kap - 0.72, r, kap - 0.64)
    blok("natuursteen", r, kap - 0.26, r + 0.08, kap - 0.22)
    blok("natuursteen", r + 0.08, kap - 0.22, r + 0.1, kap)
    B.vlak("natuursteen", [(x * (r + 0.1), y * (r + 0.1), kap) for x, y in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    for k in range(4):
        st = Stelsel((0, 0, 0), (math.cos(k * math.pi / 2), math.sin(k * math.pi / 2), 0))
        _v(B, st, "roet", -0.065, 0.065, kap - 0.5, kap - 0.37, r + 0.004)
        a = math.pi / 4 + k * math.pi / 2
        rib = [(rr, kap + f * (kroon - kap)) for rr, f in ((0.26, 0), (0.32, 0.38), (0.27, 0.62), (0.09, 0.84), (0.015, 1))]
        for (r0, z0), (r1, z1) in zip(rib[:-1], rib[1:]):
            B.staaf("gietijzer", (r0 * math.cos(a), r0 * math.sin(a), z0), (r1 * math.cos(a), r1 * math.sin(a), z1), 0.016, 3)
    B.staaf("gietijzer", (0, 0, kap), (0, 0, spits), 0.018, 3)
    B.staaf("gietijzer", (-0.1, 0, kroon + 0.27), (0.1, 0, kroon + 0.27), 0.025, 3)
    for s in (1, -1):   # vaan van twee kanten zichtbaar
        p = [(0.004 * s, y, vaan + z) for y, z in ((-0.26, 0), (-0.14, -0.05), (0.2, -0.05), (0.2, 0.06), (-0.14, 0.06))]
        B.vlak("gietijzer", p if s > 0 else p[::-1])


def tramhuisje(B, m):
    _materialen()
    half, zg, zt = m["dakzijde_m"] / 2, m["hoogte_goot_m"], m["hoogte_top_m"]
    helling = (zt - zg) / half
    dw, w, d, b = m["wand_diepte_m"], m["wand_breedte_m"] / 2, m["portaal_diepte_m"], m["portaal_breedte_m"] / 2
    top, zo, vloer = zg - 0.32, zg - 0.22, m["vloer_m"]
    sch = m["schoorsteen_m"] / 2
    schuin = (dw + w) / math.sqrt(2)          # afstand van de schuine hoekwand tot het midden
    lang = (dw - w) / math.sqrt(2)            # halve lengte daarvan
    for k in range(4):
        a = -math.pi / 2 + k * math.pi / 2
        st = Stelsel((0, 0, 0), (math.cos(a), math.sin(a), 0))
        hoek = Stelsel((0, 0, 0), (math.cos(a + math.pi / 4), math.sin(a + math.pi / 4), 0))
        if B.detail == 0:
            for u0, u1, dd in ((-w, -b, dw), (b, w, dw), (-b, b, d)):
                _v(B, st, HOUT, u0, u1, 0, zo, dd)
            _wang(B, st, HOUT, -b, 0, zo, dw, d, False)
            _wang(B, st, HOUT, b, 0, zo, dw, d, True)
            _v(B, hoek, HOUT, -lang, lang, 0, zo, schuin)
            B.vlak(PAN, [st.p(-half, zg, half), st.p(half, zg, half), (0, 0, zt)])
            _v(B, st, "zink", -half, half, zo, zg, half)
            z1 = zg + 1.05
            g = half - (z1 - zg) / helling
            B.vlak(HOUT, [st.p(-0.7, zg, half), st.p(0.7, zg, half), st.p(0.45, z1, half), st.p(-0.45, z1, half)])
            B.vlak("zink", [st.p(-0.45, z1, half), st.p(0.45, z1, half), st.p(0.45, z1, g), st.p(-0.45, z1, g)])
            B.vlak("zink", [st.p(0.7, zg, half), st.p(0.45, z1, g), st.p(0.45, z1, half)])
            B.vlak("zink", [st.p(-0.7, zg, half), st.p(-0.45, z1, half), st.p(-0.45, z1, g)])
            _v(B, st, "baksteen", -sch, sch, zt - 0.3, m["schoorsteen_top_m"], sch)
            continue
        # dakvlak met een uitsparing die de snijlijn met de boogkap volgt
        n, dn = 1.22, d - 0.02
        kap = [(u, half - (z - zg) / helling) for u, z in ((n, 3.68), (1.06, 3.80))] + [(0.97, dn)]
        zs = zt - sch * helling
        B.vlak(PAN, [st.p(-half, zg, half), st.p(-n, zg, half)] + [st.p(-u, zg + (half - g) * helling, g) for u, g in kap]
               + [st.p(u, zg + (half - g) * helling, g) for u, g in kap[::-1]] + [st.p(n, zg, half), st.p(half, zg, half),
                          st.p(sch, zs, sch), st.p(-sch, zs, sch)])
        B.staaf("zink", hoek.p(0, zg + 0.02, half * math.sqrt(2)), hoek.p(0, zs + 0.02, sch * math.sqrt(2)), 0.05, 3)
        for rechts in (False, True):
            u0, u1 = (n, half) if rechts else (-half, -n)
            _v(B, st, "zink", u0, u1, zo, zg, half)
            B.vlak(HOUT, [st.p(u, z, dd) for u, z, dd in ((u1 if not rechts else u0, zo, half), (u1 if not rechts else u0, zo, d - 0.1),
                          (u1 if not rechts else u0, zg + (half - d + 0.1) * helling, d - 0.1), (u1 if not rechts else u0, zg, half))][::-1 if rechts else 1])
            _bank(B, st, HOUT, b if rechts else -3.0, half if rechts else -b, zo, 3.0, half, onder=True)
        _portaal(B, st, m, zg, half, helling)
        for u0, u1, stijl in ((-w, -b, -w + 0.06), (b, w, w - 0.06)):
            _wand(B, st, u0, u1, dw, m, zo, [(stijl, 0.12)])
        _wand(B, hoek, -lang, lang, schuin, m, zo, [(-lang + 0.05, 0.1), (-lang / 3, 0.08), (lang / 3, 0.08), (lang - 0.05, 0.1)])
        _bank(B, hoek, HOUT, -lang + 0.1, lang - 0.1, vloer + 0.45, schuin, schuin + 0.42)
        _v(B, hoek, HOUT, -lang + 0.1, lang - 0.1, vloer + 0.38, vloer + 0.45, schuin + 0.42)
        _binnen(B, st, hoek, m, zo, dw, w, d, b, schuin, lang)
        # vrijstaande paal onder de dakhoek
        p = m["paal_m"] * math.sqrt(2)
        x, y, _ = hoek.p(0, 0, p)
        for z0, z1, r0, r1 in ((vloer, zo - 0.32, 0.1, 0.1), (zo - 0.32, zo, 0.1, 0.3)):
            B.ring(HOUT, x, y, r0 * math.sqrt(2), z0, r1 * math.sqrt(2), z1, 4, a + math.pi / 4, a + math.pi * 9 / 4)
    if B.detail == 0:
        return
    _schoorsteen(B, m, zt - sch * helling)
    # lage stoep onder het dak
    s, r = m["stoep_zijde_m"] / 2, m["stoep_straal_m"]
    rand = []
    for k in range(4):
        cx, cy = [(s - r) * f for f in ((1, 1), (-1, 1), (-1, -1), (1, -1))[k]]
        rand += [(cx + r * math.cos(math.radians(h)), cy + r * math.sin(math.radians(h))) for h in (90 * k, 90 * k + 45, 90 * k + 90)]
    B.vlak("trottoir", [(x, y, vloer) for x, y in rand])
    for (x0, y0), (x1, y1) in zip(rand, rand[1:] + rand[:1]):
        B.vlak("trottoir", [(x0, y0, 0), (x1, y1, 0), (x1, y1, vloer), (x0, y0, vloer)])


def plaats_bij_spoor(B, begin, gegevens):
    """Draai alleen de zojuist gebouwde vlakken om hun lokale oorsprong."""
    draai = Matrix.Rotation(math.radians(gegevens.get("richting_graden", 0)), 3, "Z")
    hart = Vector((gegevens["x_m"], gegevens["y_m"], 0))
    for _, punten in B.v[begin:]:
        for punt in punten:
            punt[:] = hart + draai @ punt


def bouw_tramhuisje(B, o):
    th = o["tramhuisje"]
    begin = B.merk()
    tramhuisje(B, th)
    plaats_bij_spoor(B, begin, th)
