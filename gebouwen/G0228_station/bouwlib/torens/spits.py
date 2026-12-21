"""Ingezwenkte torenspits (F7): de leien spits, de bekroning erop en de dakkapelletjes.

Dossier: boom/F_terugkerend/F7_torenspits.md. Gedeeld door de drie torens in deze map.

De spits is bovenin recht en zwenkt onderaan naar buiten, zodat de voet als een klok over de muur
steekt. Op de tekeningen (959-3205, 3206, 3207) volgt de rand op 1 à 2 cm een rechte lijn plus een
inzwenking die naar boven exponentieel afneemt:

    r(h) = r_lijn * (1 - h / H) + inzwenking * exp(-h / verval)

met h de hoogte boven de dakvoet, H de hoogte van de spits (dakvoet tot punt, uit gebouw.toml) en
r_lijn zo dat r(0) = r_voet. Voor de achtkante spits is r de afstand van het hart tot een vlak.
"""
import math
from ..geo import Stelsel, Z

# Gemeten op de tekeningen, per pixelrij (zie "Wat we weten" in F7_torenspits.md):
#   overstek    hoeveel de voet buiten de muur eronder steekt (m)
#   inzwenking  hoeveel de voet per kant buiten de rechte lijn van de spits steekt (m)
#   verval      hoogte waarover de inzwenking met een factor e afneemt (m)
#   naad        richting (rad, 0 = +x) waar het leipatroon rond een ronde spits sluit: een kant die je niet ziet
PROFIEL = {
    # 959-3205 x 4920-5110, y 2580-2990; voet 2,89 m, klokverdieping 2,57 m; graatlijnen: achtkant
    "traptoren": dict(achtkant=True, overstek=0.155, inzwenking=0.38, verval=0.55),
    # 959-3205 x 1200-1500, y 2600-3070; voet 3,71 m, schacht 3,10 m; rond
    "zuidtoren": dict(achtkant=False, overstek=0.30, inzwenking=0.51, verval=0.66, naad=math.pi / 2),
    # gemiddelde van 959-3207 x 2310-2640, y 3100-3520 (80,8 px/m; inzwenking 0,37, verval 0,34) en
    # 959-3205 x 7150-7400, y 2600-3010 (0,47 en 0,53); voet met de lijst 3,56-3,66 m, schacht 3,13-3,22 m; rond
    "noordtoren": dict(achtkant=False, overstek=0.22, inzwenking=0.42, verval=0.44, naad=math.pi),
}
ROND = 32      # segmenten van een ronde spits
LIJST = 0.10   # hoogte van de zinken lijst aan de voet (959-3205, 3207: 0,1 à 0,17 m)
# hoogten boven de dakvoet, in eenheden van het verval; daarboven is de inzwenking < 1 procent
RINGEN = (0, 0.12, 0.25, 0.4, 0.6, 0.85, 1.15, 1.5, 2.0, 2.7, 3.6, 4.8)


def profiel(soort, r_voet, H):
    """Straal (hart tot vlak) als functie van de hoogte boven de dakvoet."""
    p = PROFIEL[soort]
    a, lam = p["inzwenking"], p["verval"]
    r_lijn = r_voet - a
    return lambda h: max(0.0, r_lijn * (1 - h / H) + a * math.exp(-h / lam) - a * math.exp(-H / lam) * h / H)


def spits(B, soort, cx, cy, r_muur, z_goot, z_spits, dak="lei_spits"):
    """Ingezwenkte spits op een toren met straal r_muur onder de dakvoet; de rechte lijn sluit op z_spits.

    De leien houden op in het hart van de bol (zie BEKRONING), net onder z_spits. Geeft de profielfunctie
    terug, zodat de dakkapelletjes, de krullen en de bekroning op het dakvlak kunnen staan."""
    p = PROFIEL[soort]
    r_voet = r_muur + p["overstek"]
    H = z_spits - z_goot
    r = profiel(soort, r_voet, H)
    if p["achtkant"]:
        # vlakken naar de vier windstreken (959-3205: één vlak recht naar het plein)
        seg, a0, f = 8, math.pi / 8, 1 / math.cos(math.pi / 8)
    else:
        seg, a0, f = ROND, 0.0, 1.0
    a1 = a0 + 2 * math.pi
    h_eind = H - BEKRONING[soort]["bol"]
    hs = sorted({min(h_eind, k * p["verval"]) for k in RINGEN} | {h_eind})
    if dak == "lei_spits":
        dak = _leien(soort, cx, cy, z_goot, H, r, r_voet)
    for h0, h1 in zip(hs, hs[1:]):
        B.ring(dak, cx, cy, r(h0) * f, z_goot + h0, r(h1) * f, z_goot + h1, seg, a0, a1)
    if p["achtkant"] and B.detail >= 1:
        _graten(B, dak, cx, cy, z_goot, r, f, hs)
    if B.detail >= 2:
        # aanmelden voor de echte leien in de renderscène (bouwlib/leien.py)
        deel = next((k for k, v in B.delen.items() if v is B.v), None)
        if not hasattr(B, "leispitsen"):
            B.leispitsen = []
        B.leispitsen.append(dict(deel=deel, soort=soort, cx=cx, cy=cy, z0=z_goot, h_eind=h_eind, r=r,
                                 achtkant=p["achtkant"]))
    if B.detail >= 1:
        # zinken lijst aan de voet, met een onderkant tot tegen de muur
        rl = (r_voet + 0.01) * f
        B.ring("zink", cx, cy, rl, z_goot - LIJST, rl, z_goot, seg, a0, a1)
        B.ring("zink", cx, cy, r_muur - 0.05, z_goot - LIJST, rl, z_goot - LIJST, seg, a0, a1)
    return r


def _leien(soort, cx, cy, z_goot, H, r, r_voet):
    """Het leimateriaal van deze spits, met de as en het profiel erin (zie materialen.leispits)."""
    import bpy
    from .. import materialen
    naam = f"lei_spits_{soort}"
    if naam not in bpy.data.materials:
        p = PROFIEL[soort]
        hs = [H * i / 48 for i in range(49)]

        def nz(h):
            a, b = max(0.0, h - 0.01), min(H, h + 0.01)
            d = (r(b) - r(a)) / (b - a)
            return -d / math.sqrt(1 + d * d)
        materialen.leispits(naam, spits=dict(
            **{"as": (cx, cy)}, naad=p.get("naad", math.pi), z0=z_goot, H=H, R0=r_voet, achtkant=p["achtkant"],
            straal=[(h / H, min(1.0, r(h) / r_voet)) for h in hs], nz=[(h / H, max(0.0, nz(h))) for h in hs]))
    return naam


def _graten(B, mat, cx, cy, z_goot, r, f, hs, w=0.04, e=0.015):
    """Graatleien op de acht graten van de achtkante spits (C: op 959-3205 alleen als lijn getekend; op GN8177
    vallen ze nauwelijks op). Een flauw dakje van leien over elke graat: 0,04 m naar weerszijden, 0,015 m opgezet,
    zodat de graat geen kale, strakke knik is."""
    for g in range(8):
        a = math.pi / 8 + g * math.pi / 4
        ca, sa = math.cos(a), math.sin(a)
        l = (math.cos(a - math.pi / 4) - ca, math.sin(a - math.pi / 4) - sa)
        rr = (math.cos(a + math.pi / 4) - ca, math.sin(a + math.pi / 4) - sa)
        nl, nr = math.hypot(*l), math.hypot(*rr)
        l, rr = (l[0] / nl, l[1] / nl), (rr[0] / nr, rr[1] / nr)

        def punten(h):
            R = r(h) * f
            hx, hy, z = cx + R * ca, cy + R * sa, z_goot + h
            ww = min(w, R * 0.3)
            return ((hx + l[0] * ww, hy + l[1] * ww, z), (hx + ca * e, hy + sa * e, z), (hx + rr[0] * ww, hy + rr[1] * ww, z))
        for h0, h1 in zip(hs, hs[1:]):
            (l0, c0, r0), (l1, c1, r1) = punten(h0), punten(h1)
            B.vlak(mat, [l0, c0, c1, l1])
            B.vlak(mat, [c0, r0, r1, c1])


# Bekroning, gemeten op 959-3205 (traptoren x 4910-5110, y 2170-2610; zuidtoren x 1273-1413,
# y 2400-2740), 959-3206 (traptoren, ter controle) en 959-3207 (noordtoren x 2398-2558, y 2660-3100).
# Hoogten in m ten opzichte van het hart van de bol; maten (breedte, hoogte) in m.
#   bol        hoeveel het hart van de bol onder de punt van de rechte lijn (z_spits) ligt
#   krullen    ijzeren S-krullen rondom op de spits, zoveel onder de bol
#   luiken     richtingen (graden; 0 = +x, -90 = naar het plein) van een luikje tussen de krullen
#   krans      opengewerkte bol (rozet) op de makelaar
#   lelie, top hart van de lelie en de punt. De punt komt op hoogte_top_m uit gebouw.toml; de
#              afstanden tussen de onderdelen schalen daarmee mee, hun maten niet
#   vaan, pijl windvaan (rechthoek, rechts gezien van het plein) en tegenarm met pijlpunt
BEKRONING = {
    "traptoren": dict(bol=0.10, bolmaat=(0.64, 0.36), krullen=1.68, luiken=(),
                      krans=1.16, kransmaat=(0.74, 0.80), lelie=4.32, top=4.87,
                      vaan=2.72, vaanmaat=(0.70, 0.81), pijl=2.42, pijllengte=1.08),
    "zuidtoren": dict(bol=0.65, bolmaat=(0.53, 0.32), krullen=1.88, luiken=(-90,),
                      krans=1.10, kransmaat=(0.74, 0.59), lelie=2.46, top=3.14),
    "noordtoren": dict(bol=0.45, bolmaat=(0.66, 0.29), krullen=1.89, luiken=(-90, 0),
                       krans=1.16, kransmaat=(0.70, 0.54), lelie=2.54, top=2.97),
}


def bekroning(B, soort, cx, cy, r, z_goot, z_spits, z_top):
    """IJzeren bekroning: krullen en luikjes op de spits, bol, makelaar met krans en lelie, windvaan."""
    k = BEKRONING[soort]
    ij = "gietijzer"
    zb = z_spits - k["bol"]
    schaal = (z_top - zb) / k["top"]
    # krullen rondom en luikjes ertussen, op het dakvlak
    zk = zb - k["krullen"]
    rk = r(zk - z_goot)
    for g in range(4):
        _krul(B, ij, cx, cy, g * math.pi / 2, rk, zk)
    for g in k["luiken"]:
        a = math.radians(g)
        n = (math.cos(a), math.sin(a), 0)
        st = Stelsel((cx + (rk + 0.02) * n[0], cy + (rk + 0.02) * n[1], 0), n)
        B.sdoos(st, "lood", -0.12, 0.12, zk - 0.2, zk + 0.16, -0.2, 0, rug=False)
    # bol, makelaar met ringen, krans
    bw, bh = k["bolmaat"]
    _bol(B, ij, cx, cy, zb, bw / 2, bh / 2, 16)
    B.paal(ij, cx, cy, zb, z_top - 0.3, 0.045, 6)
    zkr = zb + k["krans"] * schaal
    kw, kh = k["kransmaat"]
    for z in (zb + bh / 2 + 0.06, zkr - kh / 2 - 0.04, zkr + kh / 2 + 0.04):
        _bol(B, ij, cx, cy, z, 0.08, 0.04, 8)
    _krans(B, ij, cx, cy, zkr, kw / 2, kh / 2)
    _lelie(B, ij, cx, cy, zb + k["lelie"] * schaal, z_top)
    if "vaan" in k:
        vb, vh = k["vaanmaat"]
        zv = zb + k["vaan"] * schaal
        st = Stelsel((cx, cy, 0), (0, -1, 0))   # u = +x: de vaan rechts, gezien van het plein
        B.sdoos(st, ij, 0.05, 0.05 + vb, zv - vh / 2, zv + vh / 2, -0.01, 0.01, rug=True)
        _bol(B, ij, cx, cy, zv - vh / 2 - 0.05, 0.07, 0.04, 8)
        zp = zb + k["pijl"] * schaal
        L = k["pijllengte"]
        B.staaf(ij, (cx, cy, zp), (cx - L + 0.12, cy, zp), 0.015)
        B.vlak(ij, [(cx - L, cy, zp), (cx - L + 0.16, cy, zp - 0.07), (cx - L + 0.12, cy, zp), (cx - L + 0.16, cy, zp + 0.07)])
        for u in (0.35, 0.6):
            _hoepel(B, ij, cx - L + u, cy, zp + 0.05, 0.06, 0.05, 0.0, 0.01, 8)


def _bol(B, mat, cx, cy, zc, r, h, seg=12):
    """Afgeplatte bol: straal r, halve hoogte h."""
    hoeken = (-90, -50, -15, 15, 50, 90)
    for a, b in zip(hoeken, hoeken[1:]):
        a, b = math.radians(a), math.radians(b)
        B.ring(mat, cx, cy, r * math.cos(a), zc + h * math.sin(a), r * math.cos(b), zc + h * math.sin(b), seg)


def _hoepel(B, mat, cx, cy, zc, R, Rz, ang, dik, n=16):
    """Staande ring (ellips met halve assen R en Rz) in het verticale vlak door (cx, cy), richting ang."""
    ca, sa = math.cos(ang), math.sin(ang)
    pts = [(cx + R * math.cos(t) * ca, cy + R * math.cos(t) * sa, zc + Rz * math.sin(t))
           for t in (2 * math.pi * i / n for i in range(n + 1))]
    for p, q in zip(pts, pts[1:]):
        B.staaf(mat, p, q, dik, 4)


def _krans(B, mat, cx, cy, zc, R, Rz):
    """Opengewerkte bol: twee staande ringen kruiselings, met knopjes rondom (rozet op 959-3205, 3207)."""
    for ang in (0.0, math.pi / 2):
        _hoepel(B, mat, cx, cy, zc, R - 0.06, Rz - 0.06, ang, 0.018)
        for i in range(8):
            t = 2 * math.pi * (i + 0.5) / 8
            x, y = cx + (R - 0.04) * math.cos(t) * math.cos(ang), cy + (R - 0.04) * math.cos(t) * math.sin(ang)
            z = zc + (Rz - 0.04) * math.sin(t)
            B.ring(mat, x, y, 0.0, z - 0.045, 0.045, z, 4)   # knopje: een achtvlak
            B.ring(mat, x, y, 0.045, z, 0.0, z + 0.045, 4)


def _lelie(B, mat, cx, cy, zl, zt):
    """Lelie op de makelaar: een rechte punt en vier bladen die naar buiten en omlaag krullen."""
    vier = (4, math.pi / 4, math.pi / 4 + 2 * math.pi)
    B.ring(mat, cx, cy, 0.05, zl - 0.12, 0.05, zl - 0.06, 6)
    B.ring(mat, cx, cy, 0.0, zl - 0.06, 0.06, zl, *vier)
    B.ring(mat, cx, cy, 0.06, zl, 0.0, zt, *vier)
    for g in range(4):
        a = g * math.pi / 2
        pts = [(0.03, 0.0), (0.12, 0.08), (0.22, 0.06), (0.25, -0.03), (0.2, -0.08)]
        pts = [(cx + d * math.cos(a), cy + d * math.sin(a), zl + z) for d, z in pts]
        for p, q in zip(pts, pts[1:]):
            B.staaf(mat, p, q, 0.018, 4)


def _krul(B, mat, cx, cy, a, r0, z):
    """IJzeren S-krul die van het dakvlak naar buiten steekt."""
    pts = [(r0 - 0.02, z - 0.04), (r0 + 0.08, z - 0.06), (r0 + 0.14, z + 0.02), (r0 + 0.12, z + 0.12), (r0 + 0.06, z + 0.13)]
    pts = [(cx + d * math.cos(a), cy + d * math.sin(a), zz) for d, zz in pts]
    for p, q in zip(pts, pts[1:]):
        B.staaf(mat, p, q, 0.02, 4)


# Dakkapelletje op de spits van de traptoren, gemeten op 959-3205 (x 4940-5080, y 2700-2830) en
# 959-3206 (x 2920-3060, y 2930-3060). De maten komen van de tekening; de hoogte van de foto GN8177
# (x 2570-2790, y 780-1000), op verzoek van Tim (#56). De bladen geven de onderkant 2,46 m boven de
# spitsvoet; op de foto, met de geijkte camera teruggerekend, staat hij op ca. 1,5 m (venster en
# gootlijsten geven 1,39-1,52 m). Het lijf en het spitsje zijn op de foto even groot als getekend.
KAPEL = dict(
    hoogte=1.50,        # onderkant van het lijf boven de dakvoet (GN8177; tekening 2,46)
    breedte=0.48, wand=0.63,            # lijf (wangen en voorkant)
    venster=(0.37, 0.51),               # breedte, hoogte
    kap=(0.54, 0.47, 0.60),             # spitsje: breedte, diepte, hoogte; het hart ligt op de voorkant
    makelaar=0.75,                      # ijzeren makelaar met bol boven de punt
)


def dakkapelletjes(B, cx, cy, r, z_goot):
    """Vier dakkapelletjes op de hoofdvlakken (voor, achter, links, rechts), elk met een spitsje.

    r is de profielfunctie van de spits; de voorkant staat op het dakvlak ter hoogte van de onderkant."""
    k = KAPEL
    for ang in (-math.pi / 2, math.pi / 2, 0, math.pi):
        n = (math.cos(ang), math.sin(ang), 0)
        rf = r(k["hoogte"]) + 0.02
        st = Stelsel((cx + rf * n[0], cy + rf * n[1], 0), n)
        _kapel(B, st, z_goot + k["hoogte"])


def _kapel(B, st, z):
    k = KAPEL
    s, zw = k["breedte"] / 2, z + k["wand"]
    B.sdoos(st, "lood", -s, s, z, zw, -0.45, 0, rug=False)
    vb, vh = k["venster"]
    z0 = z + (k["wand"] - vh) / 2
    B.vlak("glas", [st.p(-vb / 2, z0, 0.01), st.p(vb / 2, z0, 0.01), st.p(vb / 2, z0 + vh, 0.01), st.p(-vb / 2, z0 + vh, 0.01)])
    # spitsje: vierkante voet met overstek, onderaan iets ingezwenkt, recht naar de punt
    kb, kd, kh = k["kap"]
    voet = [(-kb / 2, -kd / 2), (kb / 2, -kd / 2), (kb / 2, kd / 2), (-kb / 2, kd / 2)]
    knik = [(u * 0.62, d * 0.62) for u, d in voet]
    zk = zw + kh * 0.18
    top = st.p(0, zw + kh, 0)
    B.vlak("lood", [st.p(u, zw, d) for u, d in reversed(voet)])
    for i in range(4):
        j = (i + 1) % 4
        a, b, c, d = voet[i], voet[j], knik[j], knik[i]
        B.vlak("lei_spits", [st.p(a[0], zw, a[1]), st.p(b[0], zw, b[1]), st.p(c[0], zk, c[1]), st.p(d[0], zk, d[1])])
        B.vlak("lei_spits", [st.p(d[0], zk, d[1]), st.p(c[0], zk, c[1]), top])
    if B.detail >= 2:
        B.staaf("gietijzer", top, top + Z * k["makelaar"], 0.02)
        bol = top + Z * (k["makelaar"] - 0.05)
        B.ring("gietijzer", bol.x, bol.y, 0.0, bol.z - 0.06, 0.06, bol.z, 6)
        B.ring("gietijzer", bol.x, bol.y, 0.06, bol.z, 0.0, bol.z + 0.06, 6)
