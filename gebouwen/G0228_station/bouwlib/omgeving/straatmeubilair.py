"""E5. Straatmeubilair: lichtmasten, lantaarns, telefooncel en het wachtlokaal van de M.B.S. Ook de haltepalen van E4.4."""
import math

from ..geo import Stelsel
from ..materialen import effen


def _materialen():
    """Kleuren zijn een keuze (C): alle foto's zijn zwart-wit, alleen de helderheid volgt de foto."""
    import bpy
    if "mbs_wand" not in bpy.data.materials:
        effen("mbs_wand", (0.13, 0.125, 0.105, 1), 0.6, vuil=0.3)
        effen("mbs_dak", (0.15, 0.15, 0.14, 1), 0.7, vuil=0.3)
        effen("mbs_stijl", (0.36, 0.34, 0.28, 1), 0.55, vuil=0.2)
        effen("bord_wit", (0.75, 0.74, 0.69, 1), 0.45, vuil=0.1)
        effen("bord_letter", (0.03, 0.03, 0.035, 1), 0.5)
        effen("bord_vlak", (0.075, 0.073, 0.066, 1), 0.45, vuil=0.2)
        effen("bord_strook", (0.21, 0.20, 0.175, 1), 0.45, vuil=0.2)
        effen("halte_bord", (0.27, 0.265, 0.24, 1), 0.4, vuil=0.15)
        effen("halte_paal", (0.34, 0.34, 0.32, 1), 0.45, vuil=0.25)


def lantaarn(B, x, y, h=13.0, h_lamp=10.9, armen=3, klok=False, voet_graden=0, *, richting=90, voorplein=False):
    """E5.2. De pleinmast met ondiep glas draagt ook de spandraad van E4.1."""
    from .lichtmasten import plaats
    plaats(B, x, y, h, h_lamp, armen, klok, voet_graden, richting=richting, voorplein=voorplein)


def telefooncel(B, m, stoep=0.09):
    """E5.3, losse uitvoering van de Gispen-cel op het halte-eiland."""
    from .telefooncel import bouw_cel
    bouw_cel(B, m, stoep)


def bordpaal(B, m, stoep):
    """Lage paal met een bord in een lijst. Voet van gietijzer met kragen, naar GN5835. Hoogten boven het trottoir."""
    x, y, h0, h1 = m["x_m"], m["y_m"], m["bord_onder_m"], m["bord_boven_m"]
    B.paal("gietijzer", x, y, 0, stoep + 0.17, 0.09, 8)
    profiel = [(0.09, 0.17), (0.073, 0.18), (0.073, 0.86), (0.086, 0.87), (0.086, 0.89), (0.073, 0.90), (0.073, 0.94), (0.106, 0.97),
               (0.106, 0.99), (0.05, 1.04), (0.06, 1.07), (0.06, 1.17), (0.05, 1.19), (0.05, 1.25), (0.062, 1.26), (0.062, 1.28), (0.04, 1.29)]
    for (r0, z0), (r1, z1) in zip(profiel[:-1], profiel[1:]):
        B.ring("gietijzer", x, y, r0, stoep + z0, r1, stoep + z1, 8)
    B.paal("gietijzer", x, y, stoep + 1.29, stoep + h0, 0.04, 8)
    b, d, lijst = m["bord_breedte_m"] / 2, m["bord_dikte_m"] / 2, 0.035
    for k in (0, 180):                # beide kanten gelijk; alleen de pleinkant is op de foto's te zien
        hoek = math.radians(m["bord_richting_graden"] + k)
        st = Stelsel((x, y, stoep), (math.cos(hoek), math.sin(hoek), 0))
        if k == 0:
            B.sdoos(st, "gietijzer", -b, b, h0, h1, -d, d, rug=True)
        u, z0, z1 = b - lijst, h0 + lijst, h1 - lijst
        zm = z0 + 0.45 * (z1 - z0)    # het bovenste deel is lichter; wat erop stond is niet te lezen
        for mat, a, c in (("bord_vlak", z0, zm), ("bord_strook", zm, z1)):
            B.vlak(mat, [st.p(-u, a, d + 0.003), st.p(u, a, d + 0.003), st.p(u, c, d + 0.003), st.p(-u, c, d + 0.003)])


# Letters als lijnen op een raster van 1 bij 1: M, B en S voor het bord op het dak, de rest voor de haltepaal (GN5835).
# De N heeft de vorm van een poort en de A een platte bovenkant, zoals op de foto. De kleine t staat hoog, als in "St".
LETTERS = {
    "M": [[(0, 0), (0, 1), (0.5, 0.35), (1, 1), (1, 0)]],
    "B": [[(0, 0), (0, 1), (0.7, 1), (0.9, 0.85), (0.9, 0.65), (0.7, 0.52), (0, 0.52)], [(0.7, 0.52), (1, 0.38), (1, 0.15), (0.75, 0), (0, 0)]],
    "S": [[(0.95, 0.85), (0.7, 1), (0.25, 1), (0.02, 0.8), (0.2, 0.57), (0.8, 0.45), (1, 0.22), (0.75, 0), (0.25, 0), (0, 0.15)]],
    "A": [[(0, 0), (0.3, 1), (0.7, 1), (1, 0)], [(0.13, 0.36), (0.87, 0.36)]],
    "C": [[(1, 0.85), (0.8, 1), (0.2, 1), (0, 0.8), (0, 0.2), (0.2, 0), (0.8, 0), (1, 0.15)]],
    "E": [[(1, 1), (0, 1), (0, 0), (1, 0)], [(0, 0.55), (0.8, 0.55)]],
    "G": [[(1, 0.85), (0.8, 1), (0.2, 1), (0, 0.8), (0, 0.2), (0.2, 0), (0.8, 0), (1, 0.2), (1, 0.48), (0.55, 0.48)]],
    "H": [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, 0.55), (1, 0.55)]],
    "I": [[(0.5, 0), (0.5, 1)]],
    "J": [[(1, 1), (1, 0.18), (0.75, 0), (0.2, 0), (0, 0.15)]],
    "K": [[(0, 0), (0, 1)], [(1, 1), (0.05, 0.5), (1, 0)]],
    "L": [[(0, 1), (0, 0), (1, 0)]],
    "N": [[(0, 0), (0, 1), (0.75, 1), (1, 0.85), (1, 0)]],
    "O": [[(0.2, 0), (0, 0.2), (0, 0.8), (0.2, 1), (0.8, 1), (1, 0.8), (1, 0.2), (0.8, 0), (0.2, 0)]],
    "P": [[(0, 0), (0, 1), (0.8, 1), (1, 0.85), (1, 0.6), (0.8, 0.45), (0, 0.45)]],
    "R": [[(0, 0), (0, 1), (0.8, 1), (1, 0.85), (1, 0.62), (0.8, 0.48), (0, 0.48)], [(0.5, 0.48), (1, 0)]],
    "T": [[(0, 1), (1, 1)], [(0.5, 1), (0.5, 0)]],
    "W": [[(0, 1), (0.22, 0), (0.5, 0.8), (0.78, 0), (1, 1)]],
    "Z": [[(0, 1), (1, 1), (0, 0), (1, 0)]],
    "1": [[(0.1, 0.75), (0.7, 1), (0.7, 0)]],
    "t": [[(0, 1), (1, 1)], [(0.5, 1), (0.5, 0.45)]],
    ".": [[(0.35, 0), (0.65, 0)]],
}
SMAL = {"I": 0.12, "1": 0.4, ".": 0.18, " ": 0.55, "J": 0.6, "W": 1.25, "t": 0.6}     # breedte ten opzichte van een gewone letter


def _letter(B, st, teken, u, z, b, h, dik, d):
    for lijn in LETTERS[teken]:
        for i, ((a0, a1), (b0, b1)) in enumerate(zip(lijn[:-1], lijn[1:])):
            e = d + 0.002 * (i % 2)      # buren liggen niet in hetzelfde vlak
            p, q = (u + a0 * b, z + a1 * h), (u + b0 * b, z + b1 * h)
            lang = math.hypot(q[0] - p[0], q[1] - p[1])
            eu, ez = (q[0] - p[0]) / lang * dik / 2, (q[1] - p[1]) / lang * dik / 2
            B.vlak("bord_letter", [st.p(p[0] - eu + ez, p[1] - ez - eu, e), st.p(q[0] + eu + ez, q[1] + ez - eu, e),
                                   st.p(q[0] + eu - ez, q[1] + ez + eu, e), st.p(p[0] - eu - ez, p[1] - ez + eu, e)])


def _regel(B, st, tekst, u0, u1, z0, z1, dik, d):
    """Een regel tekst, passend gemaakt tussen u0 en u1."""
    b = [SMAL.get(t, 1.0) for t in tekst]
    tussen = 0.36
    maat = (u1 - u0) / (sum(b) + tussen * (len(b) - 1))
    u = u0
    for teken, breed in zip(tekst, b):
        if teken != " ":
            _letter(B, st, teken, u, z0, breed * maat, z1 - z0, dik, d)
        u += (breed + tussen) * maat


def _haltebord(B, st, m, p):
    """Bord opzij van de trommel, met een strook met klinknagels boven en onder. Tekst en pijl staan aan de kant van het perron."""
    kant = 1 if p["bord_kant"] == "rechts" else -1
    b, z0, z1 = m["bord_breedte_m"], m["bord_onder_m"], m["hoogte_m"]
    u0 = m["bord_vanaf_m"] if kant > 0 else -m["bord_vanaf_m"] - b
    h, s, d = z1 - z0, 0.036 * (z1 - z0), 0.009
    B.sdoos(st, "halte_bord", u0, u0 + b, z0, z1, -d, d, rug=True)
    # onderste strook loopt door tot voorbij de klem om de paal; de bovenste zit vast aan de trommel
    los = m["trommel_diepte_m"] / 2
    for za, zb, begin in ((z0, z0 + s, -0.1), (z1 - s, z1, los - 0.02)):
        ua, ub = sorted((kant * begin, kant * (m["bord_vanaf_m"] + b)))
        B.sdoos(st, "halte_paal", ua, ub, za, zb, -d - 0.004, d + 0.004, rug=True)
        for k in range(5):
            u, z, r = u0 + b * (0.04 + 0.23 * k), (za + zb) / 2, 0.004
            B.vlak("gietijzer", [st.p(u - r, z - r, d + 0.006), st.p(u + r, z - r, d + 0.006), st.p(u + r, z + r, d + 0.006), st.p(u - r, z + r, d + 0.006)])

    def q(u, v):                      # deel van de breedte vanaf links, deel van de hoogte vanaf boven
        return st.p(u0 + u * b, z1 - v * h, d + 0.002)

    pijl = [[(0.12, 0.095), (0.29, 0.095), (0.31, 0.128), (0.14, 0.128)], [(0.14, 0.128), (0.31, 0.128), (0.29, 0.161), (0.12, 0.161)],
            [(0.30, 0.121), (0.60, 0.121), (0.60, 0.135), (0.30, 0.135)],
            [(0.575, 0.089), (0.905, 0.128), (0.605, 0.128)], [(0.605, 0.128), (0.905, 0.128), (0.575, 0.167)]]
    for deel in pijl:                 # gespiegeld als het bord aan de andere kant zit: de pijl wijst van de paal af
        punten = [q(u if kant > 0 else 1 - u, v) for u, v in deel]
        B.vlak("bord_letter", punten[::-1] if kant > 0 else punten)
    for tekst, ua, ub, va, vb in p.get("tekst", []):
        _regel(B, st, tekst, u0 + ua * b, u0 + ub * b, z1 - vb * h, z1 - va * h, m["letter_dikte_m"], d + 0.002)
    for v in p.get("streepjes", []):  # drie korte strepen onder elke regel
        for dv, half in ((-0.014, 0.04), (0, 0.1), (0.014, 0.04)):
            B.vlak("bord_letter", [q(0.497 - half, v + dv + 0.0025), q(0.497 + half, v + dv + 0.0025), q(0.497 + half, v + dv - 0.0025), q(0.497 - half, v + dv - 0.0025)])


def haltepaal(B, m, p, stoep):
    """Ronde paal met een voetbus, een liggende trommel en een bord. Vorm uit GN5835, trommel ook uit F93148."""
    x, y, top = p["x_m"], p["y_m"], m["hoogte_m"]
    n = math.radians(p["bord_richting_graden"])
    st = Stelsel((x, y, stoep), (math.cos(n), math.sin(n), 0))
    r, rv, hv, z0 = m["paal_diameter_m"] / 2, m["voetbus_diameter_m"] / 2, m["voetbus_hoogte_m"], m["bord_onder_m"]
    R, half = m["trommel_diameter_m"] / 2, m["trommel_diepte_m"] / 2
    zc = top - R
    B.paal("halte_paal", x, y, 0, stoep + hv, rv, 12)
    B.ring("halte_paal", x, y, rv, stoep + hv, r, stoep + hv + 0.008, 12)
    B.paal("halte_paal", x, y, stoep + hv, stoep + z0 - 0.03, r, 12)
    kraag = [(r, z0 - 0.03), (rv + 0.004, z0 - 0.02), (rv + 0.004, z0 + 0.03), (rv, z0 + 0.03), (rv, zc - R), (half, zc - 0.8 * R)]
    for (r0, za), (r1, zb) in zip(kraag[:-1], kraag[1:]):
        B.ring("halte_paal" if zb < z0 + 0.04 else "gietijzer", x, y, r0, stoep + za, r1, stoep + zb, 12)
    # trommel met de as evenwijdig aan het bord: boven licht, daaronder aan beide kanten een venster, onderin donker
    hoeken = [-180, -160, -140, -128, -112, -95, -78] + list(range(-65, 66, 13)) + [78, 95, 112, 128, 140, 160, 180]
    rand = [(R * math.sin(math.radians(a)), zc + R * math.cos(math.radians(a))) for a in hoeken]
    for a, (d0, za), (d1, zb) in zip(hoeken, rand, rand[1:]):
        licht, venster = -78 <= a < 78, -128 <= a < -78 or 78 <= a < 128
        delen = [(-half, half, "bord_wit" if licht else "gietijzer")]
        if venster:
            delen = [(-half, -0.7 * half, "gietijzer"), (-0.7 * half, 0.7 * half, "bord_strook"), (0.7 * half, half, "gietijzer")]
        for ua, ub, mat in delen:
            B.vlak(mat, [st.p(ua, za, d0), st.p(ub, za, d0), st.p(ub, zb, d1), st.p(ua, zb, d1)])
    for kant in (-1, 1):
        B.vlak("bord_wit", [st.p(kant * half, z, d) for d, z in rand[:-1]][::kant])
    _haltebord(B, st, m, p)


def haltezuil(B, m, stoep):
    """Licht zuiltje met een ring, op de andere punt van het zuidelijke eilandje (GN5834, F33104)."""
    x, y, r, h, zr = m["x_m"], m["y_m"], m["diameter_m"] / 2, m["hoogte_m"], m["ring_hoogte_m"]
    B.paal("paal_wit", x, y, 0, stoep + h - 0.04, r, 14)
    B.ring("bord_wit", x, y, r, stoep + h - 0.04, r - 0.03, stoep + h, 14)
    B.schijf("bord_wit", x, y, r - 0.03, stoep + h, 14)
    for (r0, za), (r1, zb) in (((r, zr - 0.02), (r + 0.012, zr - 0.015)), ((r + 0.012, zr - 0.015), (r + 0.012, zr + 0.015)), ((r + 0.012, zr + 0.015), (r, zr + 0.02))):
        B.ring("bord_wit", x, y, r0, stoep + za, r1, stoep + zb, 14)


def wachtlokaal(B, m):
    """E5.1. De kiosk van de M.B.S. op de hoek van het zuidplantsoen."""
    from .wachtlokaal import bouw_mbs
    return bouw_mbs(B, m)


def bouw_straatmeubilair(B, o):
    _materialen()
    for l in o["lantaarns"]:
        lantaarn(B, *l, voorplein=True)
    m = o["straatmeubilair"]
    for naam, x, y in m["lichtmasten"]:
        # Op GN5833 en GN17105 is het luik vanaf het station rechts zichtbaar.
        lantaarn(B, x, y, klok=True, voet_graden=-150 if naam == "rond eiland" else 0)
    for _, x, y, h, h_lamp, richting in m["straatlantaarns"]:
        lantaarn(B, x, y, h, h_lamp, (richting,))
    telefooncel(B, m["telefooncel"], o["plein_voorplein"]["hoogte_m"])
    wachtlokaal(B, m["wachtlokaal_mbs"])
    bordpaal(B, m["bordpaal"], o["plein_voorplein"]["hoogte_m"])
    for p in m["haltepaal"]:
        haltepaal(B, m["haltepaal_vorm"], p, o["plein_voorplein"]["hoogte_m"])
    haltezuil(B, m["haltezuil"], o["plein_voorplein"]["hoogte_m"])
    for _, x, y, h in m["palen"]:
        B.paal("mast", x, y, 0, h, 0.11, 8, r1=0.08)
        B.schijf("mast", x, y, 0.08, h, 8)
