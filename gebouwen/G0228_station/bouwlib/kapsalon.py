"""A5.4. De kapsalon in de linkervleugel, achter as 8 (venster) en as 9 (deur): letters op het raam, vitrage, kapperspaal, breed
zonnescherm en stoep.

De tekening uit 1892 (959-3205) heeft hier een gewoon venster en een deur. De inrichting als kapsalon is van later;
de maten komen daarom van de foto's GN8178, GN8177 (1940), F33007 en F33035 (archief: 1930). Ze staan in gebouw.toml onder
[bouwdeel.kapsalon] bij de linkervleugel. Dat blok vervangt ook de maten van het venster en de deur die op de foto anders zijn dan op
de tekening: zie maten().

u loopt langs de gevel (u = x), z is de hoogte, d de afstand voor het vlak van het stelsel. st ligt in het vlak van de lisenen,
veld 0,12 m daarachter, in het vlak van de vensters.
"""
import math
import random

from .geo import fijn

STEEN, KOZIJN, IJZER, DOEK = "hardsteen", "kozijn_licht", "gietijzer", "doek"
WIT, DONKER, ROOD, VITRAGE = "paal_wit", "roet", "kapper_rood", "vitrage"


def _stoffen(k):
    """De twee kleuren die alleen hier voorkomen; de keuze staat in gebouw.toml."""
    import bpy
    from .materialen import effen
    if VITRAGE not in bpy.data.materials:
        for m in (effen(VITRAGE, (*k["vitrage"], 1), 0.85, vuil=0.1), effen(ROOD, (*k["rood"], 1), 0.35, vuil=0.15)):
            m["zonder_tegel"] = True                    # in de kijker geen eigen textuur: dat spaart geheugen op de telefoon


def maten(w, k, t):
    """Tabel van het venster of de deur op as k: die van de tekening, met daaroverheen wat de foto anders laat zien."""
    m = w.get("kapsalon")
    eigen = m and m["openingen"].get(f"as_{k}")
    if not eigen:
        return t
    return {**t, **eigen, **({"deur": {**t["deur"], **eigen["deur"]}} if "deur" in eigen else {})}


# ---------------------------------------------------------------- hulp

def _plat(B, st, mat, punten, d):
    """Vlak in het stelsel, met de voorkant naar buiten, hoe de punten ook lopen."""
    om = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(punten, punten[1:] + punten[:1]))
    B.vlak(mat, [st.p(u, z, d) for u, z in (punten if om > 0 else punten[::-1])])


def _rechthoek(B, st, mat, u0, u1, z0, z1, d):
    _plat(B, st, mat, [(u0, z0), (u1, z0), (u1, z1), (u0, z1)], d)


def _tussen(poly, za, zb):
    """Het deel van een veelhoek tussen twee hoogten."""
    for grens, kant in ((za, 1), (zb, -1)):
        uit = []
        for (u0, z0), (u1, z1) in zip(poly, poly[1:] + poly[:1]):
            a, b = kant * (z0 - grens), kant * (z1 - grens)
            if a >= 0:
                uit.append((u0, z0))
            if a * b < 0:
                s = a / (a - b)
                uit.append((u0 + s * (u1 - u0), grens))
        poly = uit
        if len(poly) < 3:
            return []
    return poly


# ---------------------------------------------------------------- letters

BREED = {"C": 0.8, "O": 0.85, "F": 0.7, "E": 0.72, "U": 0.8, "R": 0.85}       # ten opzichte van elkaar; de I is één streek
TUSSEN = 0.2


def _letter(ch, b, h, s, n, rond):
    """Veelhoeken van een schreefloze letter van b bij h met streekdikte s; n = stukken per ronde hoek, rond = straal van die
    hoek als deel van de kleinste maat. De stukken raken elkaar, maar liggen niet over elkaar."""
    def blok(x0, x1, y0, y1):
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    def baan(punten):
        """Streek langs een lijn van paren (buiten, binnen)."""
        return [[p[0], q[0], q[1], p[1]] for p, q in zip(punten, punten[1:])]

    def hoek(cx, cy, r, van, tot):
        ri = max(r - s, 0.0)
        return [((cx + r * math.cos(a), cy + r * math.sin(a)), (cx + ri * math.cos(a), cy + ri * math.sin(a)))
                for a in (math.radians(van + (tot - van) * i / n) for i in range(n + 1))]

    r = min(max(rond * min(b, h), 1.15 * s), 0.48 * b)
    lb, rb, lo, ro = (lambda v, t: hoek(r, h - r, r, v, t)), (lambda v, t: hoek(b - r, h - r, r, v, t)), \
        (lambda v, t: hoek(r, r, r, v, t)), (lambda v, t: hoek(b - r, r, r, v, t))
    if ch == "I":
        return [blok(0, s, 0, h)]
    if ch in "FE":
        delen = [blok(0, s, 0, h), blok(s, b, h - s, h), blok(s, 0.86 * b, 0.53 * h - s / 2, 0.53 * h + s / 2)]
        return delen + ([blok(s, b, 0, s)] if ch == "E" else [])
    if ch == "O":
        rond = rb(0, 90) + lb(90, 180) + lo(180, 270) + ro(270, 360)
        return baan(rond + rond[:1])
    if ch == "C":
        return baan(rb(0, 90) + lb(90, 180) + lo(180, 270) + ro(270, 360))
    if ch == "U":
        return baan([((0, h), (s, h))] + lo(180, 270) + ro(270, 360) + [((b, h), (b - s, h))])
    if ch == "R":
        laag, rr = 0.44 * h, 0.28 * h
        boog = hoek(b - rr, h - rr, rr, 90, 0) + hoek(b - rr, laag + rr, rr, 0, -90)
        kop = [((s, h), (s, h - s))]
        voet = [((s, laag), (s, laag + s))]
        x = 0.5 * b
        return [blok(0, s, 0, h)] + baan(kop + boog + voet) + [[(b - 1.15 * s, 0), (b, 0), (x + 0.62 * s, laag), (x - 0.53 * s, laag)]]
    raise ValueError(f"geen vorm voor de letter {ch}")


def woord(B, st, mat, tekst, u0, u1, z0, h, s, d, rond):
    """Tekst van u0 tot u1, met de voet op z0."""
    n = 5 if fijn(B) else 2
    vast = s * tekst.count("I")
    maat = (u1 - u0 - vast) / (sum(BREED[c] for c in tekst if c != "I") + TUSSEN * (len(tekst) - 1))
    u = u0
    for ch in tekst:
        b = s if ch == "I" else BREED[ch] * maat
        for poly in _letter(ch, b, h, s, n, rond):
            _plat(B, st, mat, [(u + x, z0 + y) for x, y in poly], d)
        u += b + TUSSEN * maat


# ---------------------------------------------------------------- onderdelen

def _gordijn(B, st, u0, u1, z0, z1, d, plooi):
    """Vitrage vlak achter de ruit. Het glas van de buitenkant is dicht, dus het doek ligt er een paar millimeter voor."""
    if not fijn(B):
        _rechthoek(B, st, VITRAGE, u0, u1, z0, z1, d)
        return
    los = random.Random(round(1000 * (u0 + z0)))         # elke baan valt anders, maar bij elke bouw hetzelfde
    rij, u = [(0.0, 0.0)], 0.0
    while u < u1 - u0:
        breed, diep = plooi * los.uniform(0.5, 1.6), los.uniform(0.003, 0.014)
        rij += [(u + breed * k / 6, diep * (0.5 - 0.5 * math.cos(math.pi * k / 3))) for k in range(1, 7)]
        u += breed
    f = (u1 - u0) / u
    onder = [(u0 + f * x + 0.006 * math.sin(math.pi * f * x / (u1 - u0)) * math.sin(23 * x), d + 1.15 * y) for x, y in rij]
    boven = [(u0 + f * x, d + 0.8 * y) for x, y in rij]
    for (ua, da), (ub, db), (uc, dc), (ud, dd) in zip(onder, onder[1:], boven[1:], boven):
        B.vlak(VITRAGE, [st.p(ua, z0, da), st.p(ub, z0, db), st.p(uc, z1, dc), st.p(ud, z1, dd)])


def _raam(B, veld, uc, t, m):
    """De ruiten van as 8: vitrage boven en onder, de lichte tussenregel en het woord, met de middenstijl tussen de twee F'en."""
    d, g, s = -t["glas_diep_m"] + 0.004, t["glas_m"], t["stijl_m"] / 2
    (a0, _), (b0, b1) = t["ruiten_m"]
    for za, zb in ((a0, m["vitrage_top_m"]), (b0, b1)):
        for p, q in ((-g, -s), (s, g)):
            _gordijn(B, veld, uc + p, uc + q, za, zb, d, m["plooi_m"])
    if fijn(B):
        for p, q in ((-g, -s), (s, g)):                 # het gordijnroetje boven de onderste vitrage
            B.staaf(KOZIJN, veld.p(uc + p, m["vitrage_top_m"], d + 0.008), veld.p(uc + q, m["vitrage_top_m"], d + 0.008), 0.007, 6)
    r0, r1 = m["regel_m"]
    dr = -t["raam_diep_m"] + 0.006
    if fijn(B):
        B.sdoos(veld, KOZIJN, uc - g, uc + g, r0, r1, -t["glas_diep_m"], dr)
    else:
        _rechthoek(B, veld, KOZIJN, uc - g, uc + g, r0, r1, -t["kozijn_diep_m"] + 0.004)
    z0, z1 = m["letters_m"]
    for tekst, (p, q) in zip(m["tekst"], m["letters_u_m"]):
        woord(B, veld, WIT, tekst, uc + p, uc + q, z0, z1 - z0, m["streek_m"], d, m["letter_rond"])


def _deur(B, veld, uc, t, m):
    """As 9: vitrage in het bovenlicht en in de buitenste ruiten, en de ronde bovenhoeken van de deuropening."""
    d, g, s, koz = -t["glas_diep_m"] + 0.004, t["glas_m"], t["stijl_m"] / 2, t["kozijn_m"]
    q = t["deur"]
    la, lb = q["bovenlicht_m"]
    for u0, u1 in ((-g, -s), (s, g)):
        _gordijn(B, veld, uc + u0, uc + u1, la, lb, d, m["plooi_m"])
    mid = sum(q["vak_m"]) / 2 + q["roede_m"] / 2
    z0, z1 = m["vitrage_m"]
    for u0, u1 in ((-q["vak_m"][1], -mid), (mid, q["vak_m"][1])):
        _gordijn(B, veld, uc + u0, uc + u1, z0, z1, d, m["plooi_m"])
    r, n, top = m["hoek_m"], 6 if fijn(B) else 3, q["kalf_m"][0]
    voor, achter = -t["kozijn_diep_m"], -t["raam_diep_m"]
    for k in (-1, 1):
        boog = [(uc + k * (koz - r + r * math.cos(a)), top - r + r * math.sin(a)) for a in (math.pi / 2 * i / n for i in range(n + 1))]
        punt = (uc + k * koz, top)
        for a, b in zip(boog, boog[1:]):
            _plat(B, veld, KOZIJN, [punt, a, b], voor)
            w = [veld.p(*a, achter), veld.p(*b, achter), veld.p(*b, voor), veld.p(*a, voor)]
            B.vlak(KOZIJN, w if k > 0 else w[::-1])


def _stoep(B, veld, uc, m):
    """Vier treden: platen met een neus, op een smallere en terugliggende onderbouw."""
    half, dik, neus, diep = m["half_m"], m["plaat_m"], m["neus_m"], m["aantrede_m"]
    for k, z in enumerate(m["treden_m"]):               # de hoogste tegen de gevel
        B.sdoos(veld, STEEN, uc - half, uc + half, z - dik, z, 0, diep * (k + 1), rug=True)
        B.sdoos(veld, STEEN, uc - half + m["zijkant_m"], uc + half - m["zijkant_m"], 0, z - dik, 0, diep * (k + 1) - neus)


def _paal(B, st, m):
    """Kapperspaal: bol, hals, effen stuk, ringen en een deel met schuine strepen, aan twee beugels voor de liseen."""
    n = 40 if fijn(B) else 8
    c = st.p(m["x_m"], 0, m["voor_m"])
    x, y = c.x, c.y
    z, r = m["bol_m"]
    lagen = 20 if fijn(B) else 4
    hoek = [math.pi * i / lagen - math.pi / 2 for i in range(lagen + 1)]
    for a, b in zip(hoek, hoek[1:]):
        ra, rb = r * math.cos(a), r * math.cos(b)
        if ra < 1e-6:                                   # ring() maakt alleen van een punt aan de bovenkant een driehoek
            B.ring(WIT, x, y, rb, z + r * math.sin(b), 0.0, z - r, n)
            B.v[-n:] = [(mat, p[::-1]) for mat, p in B.v[-n:]]
        else:
            B.ring(WIT, x, y, ra, z + r * math.sin(a), max(rb, 0.0), z + r * math.sin(b), n)
    stof = {"wit": WIT, "donker": DONKER, "ijzer": IJZER}
    for kleur, z0, z1, straal in m["stukken_m"]:
        B.paal(stof[kleur], x, y, z0, z1, straal, n)
        B.schijf(stof[kleur], x, y, straal, z1, n)
        B.schijf(stof[kleur], x, y, straal, z0, n)
        B.v[-1] = (stof[kleur], B.v[-1][1][::-1])       # de onderkant kijkt naar beneden
    # de strepen: één wit en één rood lint, van voren gezien van linksonder naar rechtsboven
    s0, s1, rs, steek = m["strepen_m"]
    stap = steek / n
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        for j in range(math.floor(2 * s0 / steek) - 3, math.ceil(2 * s1 / steek)):
            z = j * steek / 2
            stuk = _tussen([(0, z + i * stap), (1, z + (i + 1) * stap), (1, z + (i + 1) * stap + steek / 2), (0, z + i * stap + steek / 2)], s0, s1)
            if stuk:
                B.vlak(ROOD if j % 2 else WIT, [(x + rs * math.cos(a + (b - a) * f), y + rs * math.sin(a + (b - a) * f), h) for f, h in stuk])
    for z in m["beugels_m"]:
        B.staaf(IJZER, st.p(m["x_m"], z, 0), st.p(m["x_m"], z, m["voor_m"]), 0.012, 6 if fijn(B) else 4)
        if fijn(B):
            B.sdoos(st, IJZER, m["x_m"] - 0.035, m["x_m"] + 0.035, z - 0.06, z + 0.06, 0, 0.008)


def _scherm(B, st, m, stand):
    """Het brede scherm over beide assen, uit een platte kast op de lisenen. stand: "open" of "op" (opgerold in de kast)."""
    (u0, u1), (z0, z1), uit = m["kast_u_m"], m["kast_z_m"], m["kast_uit_m"]
    B.sdoos(st, KOZIJN, u0, u1, z0, z1, 0, uit, rug=True)
    L, R = m["doek_u_m"]
    vol = fijn(B)
    if stand == "op":
        B.sdoos(st, DOEK, L, R, z0 - m["lijst_m"], z0, uit - 0.055, uit - 0.02, rug=True)       # de voorlijst hangt net onder de kast
        return
    d0, n = uit * 0.5, 28 if vol else 4
    hoog, diep = z0 - m["knik_m"], m["uit_m"] - d0
    prof = [(z0 - hoog * (1 - math.cos(math.pi / 2 * i / n)), d0 + diep * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]
    prof.append((m["zoom_m"], m["uit_m"]))
    # het doek is van banen genaaid: tussen de naden zakt het in het volle model een paar millimeter door
    kol = 8 * m["banen"] if vol else 1
    zak = [m["zak_m"] * min(1.0, 3 * k / n, 0.3 + 3 * (len(prof) - 1 - k) / n) for k in range(len(prof))]
    u = [L + (R - L) * i / kol for i in range(kol + 1)]
    golf = [math.sin(math.pi * (i % 8) / 8) if vol else 0.0 for i in range(kol + 1)]
    for k, ((za, da), (zb, db)) in enumerate(zip(prof, prof[1:])):
        for i in range(kol):
            B.vlak(DOEK, [st.p(u[i], zb, db - zak[k + 1] * golf[i]), st.p(u[i + 1], zb, db - zak[k + 1] * golf[i + 1]),
                          st.p(u[i + 1], za, da - zak[k] * golf[i + 1]), st.p(u[i], za, da - zak[k] * golf[i])])
        B.vlak(DOEK, [p - st.n * (0.014 if vol else 0.004) for p in (st.p(L, za, da), st.p(R, za, da), st.p(R, zb, db), st.p(L, zb, db))])
    for u, s in ((L, -1), (R, 1)):                      # de wangen
        w = [st.p(u, z, d) for z, d in prof] + [st.p(u, m["knik_m"], 0.0), st.p(u, z0, 0.0)]
        B.vlak(DOEK, w[::-1] if s < 0 else w)
        B.vlak(DOEK, [p - st.u * s * 0.004 for p in (w if s < 0 else w[::-1])])
        B.staaf(IJZER, st.p(u, m["zoom_m"] + 0.02, m["uit_m"] - 0.015), st.p(u, m["arm_m"], 0.0), 0.014, 6 if vol else 3)
    B.staaf(IJZER, st.p(L, m["zoom_m"] + 0.02, m["uit_m"] - 0.02), st.p(R, m["zoom_m"] + 0.02, m["uit_m"] - 0.02), 0.014, 6 if vol else 3)
    (a, b), (p, q) = m["letters_m"], m["letters_u_m"]
    woord(B, st, DONKER, m["tekst"], p, q, a, b - a, m["streek_m"], m["uit_m"] + (0.003 if vol else 0.008), m["letter_rond"])


def bouw(B, st, veld, w):
    """Alles wat de kapsalon aan de gevel toevoegt."""
    m = w.get("kapsalon")
    if not m or B.detail < 2:
        return
    _stoffen(m["kleuren"])
    k8, k9 = m["assen"]
    typen, assen = w["vensters"], w["assen_m"]
    _raam(B, veld, assen[k8 - 1], maten(w, k8, typen["begane_grond"]), m["raam"])
    _deur(B, veld, assen[k9 - 1], maten(w, k9, typen["deur"]), m["deur"])
    _stoep(B, veld, assen[k9 - 1], m["stoep"])
    _paal(B, st, m["paal"])
    _scherm(B, st, m["scherm"], m["scherm"]["stand"])
