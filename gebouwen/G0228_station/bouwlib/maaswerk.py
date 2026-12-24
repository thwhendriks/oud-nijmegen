"""A7.3. De drie blinde lancetten boven het middelste venster op de verdieping van de hoekgebouwen.

Naar 959-3205 (vorm, breedten en hoogten), F65726 en F65722 (uitvoering, diepte uit de schaduwen). De maten staan in gebouw.toml onder
[venstertype.maaswerkvenster.maaswerk]; u is de afstand uit het hart en d de diepte achter het vlak van de gevel.

Van onder naar boven: een houten latei op het kozijn, een lichte dorpel, vier kolommetjes op lichte voetblokjes, een lichte steen die
kapiteel en aanzet in één is, en drie rondbogen in twee ordes met een lichte sluitsteen. Erachter staat een gemetselde wand: het plafond van de
kamer en de vloer van de zolder liggen op deze hoogte (959-3208, doorsnede NO).
"""
import math

from .penanten import fijn

STEEN, MUUR = "natuursteen", "baksteen"
KOLOM = "glazuursteen"     # op F65726 en F65722 donkerder dan de muur in de schaduw, ook in de zon
LATEI = "raamhout"         # op F65726 even donker als de ramen, op F33189 (1935) veel donkerder dan de dorpel erboven
HOOGTEN = {"dorpel_m", "voet_m", "kapiteel_m", "steen_boven_m", "rooster_m"}


def verplaatst(m, schuif):
    """De tabel met alle hoogten verplaatst. schuif telt bij elk getal in een lijst dezelfde hoogte op."""
    uit = {k: schuif(v) if k in HOOGTEN else v for k, v in m.items()}
    uit["bogen_m"] = [[u, r, schuif(kruin)] for u, r, kruin in m["bogen_m"]]
    uit["latei_m"] = [[schuif(z), d] for z, d in m["latei_m"]]
    return uit


def _rand(profiel, d):
    """Halve breedte, geboorte en kruin van de dagkant op diepte d."""
    for a, b in zip(profiel, profiel[1:]):
        if a[3] <= d <= b[3]:
            f = (d - a[3]) / (b[3] - a[3])
            return [p + (q - p) * f for p, q in zip(a[:3], b[:3])]
    return profiel[-1][:3]


def _hoogte(half, zg, kruin, u):
    """Hoogte van een segmentboog op afstand u uit het hart."""
    r = (half * half + (kruin - zg) ** 2) / (2 * (kruin - zg))
    return kruin - r + math.sqrt(max(0.0, r * r - u * u))


def _halve_cirkel(c, r, kruin, n):
    return [(c - r * math.cos(math.pi * i / n), kruin - r + r * math.sin(math.pi * i / n)) for i in range(n + 1)]


def _wig(B, st, onder, boven, d0, d1):
    """Lichte steen: onder en boven zijn [u van, u tot, z]. d0 is de achterkant, d1 de voorkant."""
    (a, b, z0), (c, e, z1) = onder, boven
    omtrek = [(a, z0), (b, z0), (e, z1), (c, z1)]
    B.hex(STEEN, [st.p(*q, d0) for q in omtrek], [st.p(*q, d1) for q in omtrek], rug=False)


def _boogwand(B, st, uc, t, m, n):
    """De wand boven de kolommetjes met drie rondbogen. De binnenste orde ligt iets terug."""
    d, d2, achter, orde = m["wand_diep_m"], m["orde_diep_m"], t["glas_diep_m"], m["orde_m"]
    half, zg, kruin = _rand(t["profiel_m"], d)
    z0 = m["kapiteel_m"][1]
    alle = [(s * c, r, k) for c, r, k in m["bogen_m"] for s in ((-1, 1) if c else (1,))]
    alle.sort()
    if not fijn(B):
        orde, d2 = 0.0, d

    def vlak(mat, *q):
        B.vlak(mat, [st.p(uc + u, z, -w) for u, z, w in q])

    # het voorvlak, in staande stroken tussen de bogen en de dagkant
    grenzen = []
    for c, r, k in alle:
        grenzen += [c - r - orde, c + r + orde]
    grenzen = [-half, *grenzen, half]
    assert grenzen == sorted(grenzen), "de bogen van het maaswerk snijden elkaar"
    stroken = []
    for i, (a, b) in enumerate(zip(grenzen, grenzen[1:])):
        if i % 2 == 0:
            if b > a + 1e-6:                    # de pijler tussen twee bogen
                stroken.append(((a, z0), (b, z0)))
        else:
            c, r, k = alle[i // 2]
            punten = [(u, max(z, z0)) for u, z in _halve_cirkel(c, r + orde, k + orde, n)]
            stroken += zip(punten, punten[1:])
    for (a, za), (b, zb) in stroken:
        vlak(MUUR, (a, za, d), (b, zb, d), (b, _hoogte(half, zg, kruin, b), d), (a, _hoogte(half, zg, kruin, a), d))
    for c, r, k in alle:
        buiten, binnen = _halve_cirkel(c, r + orde, k + orde, n), _halve_cirkel(c, r, k, n)
        if buiten[0][1] > z0 + 1e-6:            # boven het kapiteel eerst recht omhoog
            buiten, binnen = ([(p[0][0], z0), *p, (p[-1][0], z0)] for p in (buiten, binnen))
        for p, q, v, w in zip(buiten, buiten[1:], binnen, binnen[1:]):
            if orde:
                vlak(MUUR, (*p, d2), (*q, d2), (*q, d), (*p, d))
                vlak(MUUR, (*v, d2), (*w, d2), (*q, d2), (*p, d2))
            vlak(MUUR, (*v, achter), (*w, achter), (*w, d2), (*v, d2))
    # onderkant van de pijlers, van de straat af te zien
    randen = [-half, *(x for c, r, k in alle for x in (c - r, c + r)), half]
    for a, b in zip(randen[::2], randen[1::2]):
        vlak(MUUR, (a, z0, achter), (b, z0, achter), (b, z0, d), (a, z0, d))
    # sluitstenen in de buitenste orde; bij de middelste boog ook in de binnenste
    s, za, zb = m["sluitsteen_m"]
    for c, r, k in alle if B.detail == 2 else ():
        _wig(B, st, (uc + c - s * 0.85, uc + c + s * 0.85, k + za), (uc + c - s * 1.15, uc + c + s * 1.15, k + zb), -d2, -d + 0.012)
        if c == 0:
            _wig(B, st, (uc - s * 0.6, uc + s * 0.6, k - 0.004), (uc - s * 0.75, uc + s * 0.75, k + za), -d2, -d2 + 0.012)


def _kolommen(B, st, uc, t, m):
    """Kolommetjes met voetblok, en de lichte steen die kapiteel en aanzet van de bogen is."""
    as_, r, n = m["kolom_diep_m"], m["kolom_straal_m"], 12 if fijn(B) else 5
    (v0, v1), (k0, k1), top = m["voet_m"], m["kapiteel_m"], m["steen_boven_m"]
    b, d, half = m["blok_half_m"], m["wand_diep_m"], _rand(t["profiel_m"], m["wand_diep_m"])[0]
    voor = as_ - b
    for u in (s * k for k in m["kolommen_m"] for s in (-1, 1)):
        x, y, _ = st.p(uc + u, 0, -as_)
        a, e = max(-half, u - b), min(half, u + b)
        B.sdoos(st, STEEN, uc + a, uc + e, v0, v1, -as_ - b, -voor)
        B.paal(KOLOM, x, y, v1, k0, r, n)
        if fijn(B):
            B.paal(KOLOM, x, y, v1, v1 + 0.025, r + 0.012, n, r)
        # het kapiteel loopt van de kolom naar een vierkant blok
        onder = [st.p(uc + u + i * r, k0, -as_ + j * r) for i, j in ((-1, 1), (1, 1), (1, -1), (-1, -1))]
        boven = [st.p(uc + w, k1, -as_ + j * b) for w, j in ((a, 1), (e, 1), (e, -1), (a, -1))]
        for i in range(4):
            j = (i + 1) % 4
            B.vlak(STEEN, [onder[i], onder[j], boven[j], boven[i]])
        B.vlak(STEEN, onder[::-1])              # de hoeken om de ronde kolom, van de straat af te zien
        s = m["steen_half_m"]
        if e - a > 2 * b - 0.005:
            _wig(B, st, (uc + a, uc + e, k1), (uc + u - s, uc + u + s, top), -d, -voor)
        else:                                   # aan de dagkant alleen het onderste stuk
            _wig(B, st, (uc + a, uc + e, k1), (uc + a, uc + e, k1 + m["zijsteen_m"]), -d, -voor)


def _dorpel(B, st, uc, t, m):
    """Lichte dorpel met een afwaterend bovenvlak, en de geprofileerde latei eronder. De einden lopen tegen de dagkant."""
    z0, z1, z2 = m["dorpel_m"]
    d, achter = m["dorpel_diep_m"], t["glas_diep_m"]
    lijn = [(STEEN, [(z2, achter), (z1, d), (z0, d), (z0, m["latei_m"][0][1])]), (LATEI, [tuple(q) for q in m["latei_m"]])]
    if not fijn(B):
        (za, da), (zb, db) = m["latei_m"][0], m["latei_m"][-1]
        zk = m["latei_m"][len(m["latei_m"]) // 2]
        lijn[1] = (LATEI, [(za, da), tuple(zk), (zb, zk[1]), (zb, db)])
    for mat, prof in lijn:
        for (za, da), (zb, db) in zip(prof, prof[1:]):
            a, b = (_rand(t["profiel_m"], q)[0] for q in (da, db))
            B.vlak(mat, [st.p(uc - b, zb, -db), st.p(uc + b, zb, -db), st.p(uc + a, za, -da), st.p(uc - a, za, -da)])


def _rooster(B, st, uc, t, m):
    """Boogvormig gat met staafjes onder in het middelste lancet: op F65726 en F65722 te zien, niet op 959-3205."""
    half, (z0, z1), d = m["rooster_half_m"], m["rooster_m"], t["glas_diep_m"] - 0.004
    boog = _halve_cirkel(0, half, z1, 6)
    B.vlak("roet", [st.p(uc + u, z, -d) for u, z in [(-half, z0), (half, z0), *reversed(boog)]])
    if fijn(B):
        for u in (-0.5 * half, 0, 0.5 * half):
            top = z1 - half + math.sqrt(half * half - u * u)
            B.sdoos(st, "gietijzer", uc + u - 0.006, uc + u + 0.006, z0, top, -d, -d + 0.012)


def teken(B, st, uc, t):
    """Alles tussen het kozijn en de boog van een venster met maaswerk. t: de tabel van het venster."""
    m = t["maaswerk"]
    n = 12 if fijn(B) else 6
    half, zg, kruin, _ = t["profiel_m"][-1]
    achter = t["glas_diep_m"]
    boog = [(half - 2 * half * i / n, _hoogte(half, zg, kruin, half - 2 * half * i / n)) for i in range(n + 1)]
    z2 = m["dorpel_m"][2]
    B.vlak(MUUR, [st.p(uc + u, z, -achter) for u, z in [(-half, z2), (half, z2), *boog]])
    _boogwand(B, st, uc, t, m, n)
    _kolommen(B, st, uc, t, m)
    _dorpel(B, st, uc, t, m)
    _rooster(B, st, uc, t, m)
