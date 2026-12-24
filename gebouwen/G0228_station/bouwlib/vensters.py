"""F1. Het venster van de vleugels en de hoekgebouwen, met zijn omlijsting, borstwering, kelderlicht en markies.

Naar 959-3205 (voorgevel), 959-3207 (eindgevels) en 959-3209 (doorsnede GH: de diepten). De maten staan in gebouw.toml onder
[venstertype.*]; alle breedten zijn halve breedten uit het hart, d is de diepte ten opzichte van het vlak van de gevel (- = naar
binnen). profiel_m beschrijft de dagkant van voren naar achter: per rand halve breedte, geboorte, kruin en diepte.

Van buiten naar binnen: een dagkant van profielsteen, een dicht boogveld van siermetselwerk op een lat, een kozijn met boven- en
onderraam van elk twee ruiten, een lekdorpel en een schuine borstwering van vier lagen. Eromheen een boog met drie lichte blokken,
aanzetstenen en dorpelblokken.
"""
import math

from . import maaswerk
from .geo import VLAK, boogstenen, fijn, voor

STEEN, MUUR = "natuursteen", "baksteen"
KOZIJN, RAAM = "kozijn_licht", "raamhout"
SIER, GLAZUUR = "siersteen", "glazuursteen"
ROLLAAG, VOEG = "rollaag", STEEN
UIT = 0.03                     # blokken voor het metselwerk in het webmodel; in het volle model liggen ze vlak (geo.VLAK)


# ------------------------------------------------------------ maten

HOOGTEN = {"veld_m", "lat_m", "ruiten_m", "raam_m", "lekdorpel_m", "borst_m", "blok_m", "blok_binnen_m", "nis_borst_m", "nis_blok_m"}


def _zak(v, dz):
    return [_zak(x, dz) for x in v] if isinstance(v, list) else round(v + dz, 4)


def verplaatst(t, dz):
    """Tabel van een venster met alle hoogten dz hoger."""
    uit = {k: _zak(v, dz) if k in HOOGTEN else v for k, v in t.items()}
    uit["profiel_m"] = [[u, round(g + dz, 4), round(k + dz, 4), d] for u, g, k, d in t["profiel_m"]]
    uit["aanzet_m"] = [[u, round(z + dz, 4)] for u, z in t["aanzet_m"]]
    if "maaswerk" in t:
        uit["maaswerk"] = maaswerk.verplaatst(t["maaswerk"], lambda v: _zak(v, dz))
    return uit


def tabellen(G, D):
    """Zet bij elk bouwdeel de naam van een venstertype om in zijn maten, geteld vanaf de voet van dat bouwdeel."""
    for d in D.values():
        if "vensters" in d:
            peil = d.get("peil_m", 0.0)
            d["vensters"] = {k: verplaatst(G["venstertype"][v], -peil) if isinstance(v, str) else v for k, v in d["vensters"].items()}


def opening(uc, t, **anders):
    """Opening voor gevel(). Het gat loopt van de voet van de borstwering tot de kruin van de boog."""
    half, zg, kruin, _ = t["profiel_m"][0]
    voet = t["nis_borst_m"] if anders.get("nis") else t["borst_m"]
    return dict(u=uc, b=2 * half, z0=voet[0], z1=zg, boog=kruin - zg, venster=t, **anders)


# ------------------------------------------------------------ vlakken

def _cirkel(half, zg, kruin):
    r = (half * half + (kruin - zg) ** 2) / (2 * (kruin - zg))
    return kruin - r, r


def _boog(uc, half, zg, kruin, n):
    """Punten over een segmentboog van links naar rechts: n+1 gelijk verdeeld, of op de stenen van een _Rollaag."""
    zc, r = _cirkel(half, zg, kruin)
    a = math.asin(half / r)
    hoeken = n.hoeken(a) if isinstance(n, _Rollaag) else [-a + 2 * a * i / n for i in range(n + 1)]
    return [(uc + r * math.sin(h), zc + r * math.cos(h)) for h in hoeken]


class _Rollaag:
    """De stenen van de boog, een voor een: staande stenen met een voeg ertussen, en de drie lichte blokken. De naden lopen
    straalsgewijs door in de dagkant, zodat elk vlak daar vlak is."""

    def __init__(self, t):
        half, zg, kruin, _ = t["profiel_m"][0]
        r = _cirkel(half, zg, kruin)[1]
        k0, (k1, k2) = t["boogblokken_m"]
        steen, voeg = t["rollaag_m"]
        h0, h1, self.h2, self.eind = (math.asin(k / r) for k in (k0, k1, k2, half))
        rechts, soort = [0.0, h0], [STEEN]
        for a, b in ((h0, h1), (self.h2, self.eind)):
            if a == self.h2:
                rechts.append(a)
                soort.append(STEEN)
            m = round((b - a) * r / (steen + voeg))
            stap, smal = (b - a) / m, voeg / r
            for i in range(m):
                rechts += [a + i * stap + smal, a + (i + 1) * stap]
                soort += [VOEG, ROLLAAG]
        self.lijst = [-h for h in reversed(rechts[1:])] + rechts
        self.soort = soort[::-1] + soort
        # voor de boog liggen de lichte blokken als losse stenen: daar geen strook
        self.voor = [None if h0 > abs(a + b) / 2 or h1 < abs(a + b) / 2 < self.h2 else m for a, b, m in zip(self.lijst, self.lijst[1:], self.soort)]

    def hoeken(self, eind):
        """De naden op een boog die tot de hoek eind loopt: tot en met de lichte blokken gelijk, daarbuiten naar verhouding."""
        f = (eind - self.h2) / (self.eind - self.h2)
        return [h if abs(h) <= self.h2 else math.copysign(self.h2 + (abs(h) - self.h2) * f, h) for h in self.lijst]


def _vier(B, st, mat, a, b, c, d):
    """Vierhoek uit vier punten (u, z, d), tegen de klok in gezien van voren."""
    B.vlak(mat, [st.p(*a), st.p(*b), st.p(*c), st.p(*d)])


def _knip(poly, rand):
    """Doorsnede van twee bolle veelhoeken, allebei tegen de klok in."""
    for (ax, ay), (bx, by) in zip(rand, rand[1:] + rand[:1]):
        def kant(p):
            return (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax)
        uit = []
        for p, q in zip(poly, poly[1:] + poly[:1]):
            kp, kq = kant(p), kant(q)
            if kp >= 0:
                uit.append(p)
            if (kp > 0 > kq) or (kp < 0 < kq):
                f = kp / (kp - kq)
                uit.append((p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f))
        poly = uit
        if len(poly) < 3:
            return []
    return poly


def _patroon(soort, half, z0, z1):
    """Tegels van de lichte steen in het boogveld, als bolle veelhoeken om het hart. De maten zijn van F65726 geschat (C)."""
    tegels = []
    if soort == "ruit":
        su, sz, b, h = 0.18, 0.11, 0.075, 0.048
        for j in range(int((z1 - z0) / sz * 2) + 2):
            for i in range(-6, 7):
                u, z = (i + (j % 2) / 2) * su, z0 + j * sz / 2
                tegels.append([(u - b, z), (u, z - h), (u + b, z), (u, z + h)])
    elif soort == "blokken":
        for j in range(int((z1 - z0) / 0.12) + 1):
            for i in range(-4, 5):
                u, z = (i + (j % 2) / 2) * 0.3, z0 + 0.07 + j * 0.125
                tegels.append([(u - 0.055, z - 0.03), (u + 0.055, z - 0.03), (u + 0.055, z + 0.03), (u - 0.055, z + 0.03)])
    elif soort == "staand":
        for i in range(-6, 7):
            for j in range(int((z1 - z0) / 0.07) + 1):          # staande lagen die per steen iets verspringen
                u, z = i * 0.15 + 0.03 * (-1) ** j, z0 + j * 0.07
                tegels.append([(u - 0.03, z), (u + 0.03, z), (u + 0.03, z + 0.066), (u - 0.03, z + 0.066)])
    elif soort in ("vlecht", "vlecht_recht"):                   # om en om gedraaide stenen, schuin of recht (topgevel van het risaliet, F65727)
        s, c = (math.sqrt(0.5),) * 2 if soort == "vlecht" else (0.0, 1.0)
        for j in range(int((z1 - z0) / 0.1) + 2):
            for i in range(-7, 8):
                p, q = (0.062, 0.017) if (i + j) % 2 else (0.017, 0.062)
                tegels.append([(i * 0.1 + x * c - y * s, z0 + j * 0.1 + x * s + y * c) for x, y in ((-p, -q), (p, -q), (p, q), (-p, q))])
    else:                                                       # schuin, fijn (schuin met een kleinere steek) en keper
        stap, dik = (0.13, 0.05) if soort == "fijn" else (0.2, 0.075)
        for i in range(-14, 15):
            for s in ((-1, 1) if soort == "keper" else (1,)):
                a = i * stap
                b = a + (z1 - z0)
                t = [(a, z0), (a + dik, z0), (b + dik, z1), (b, z1)]
                if soort == "keper":
                    t = [(-u, z) for u, z in reversed(t)] if s < 0 else t
                    helft = [(0, z0), (half, z0), (half, z1), (0, z1)] if s < 0 else [(-half, z0), (0, z0), (0, z1), (-half, z1)]
                    t = _knip(t, helft)
                if t:
                    tegels.append(t)
    return tegels


def boogveld(B, st, uc, b, zg, pijl, d, soort, vlak=True):
    """Siermetselwerk in de boog van een venster of nis, zoals in het boogveld van F1. vlak: teken ook het metselwerk erachter."""
    omtrek = [(uc - b / 2, zg), (uc + b / 2, zg), *_boog(uc, b / 2, zg, zg + pijl, 12)[::-1][1:-1]] if pijl <= b / 2 else []
    if not omtrek:
        return
    if vlak:
        B.vlak(MUUR, [st.p(*q, d) for q in omtrek])
    for tegel in _patroon(soort, b / 2, zg, zg + pijl):
        stuk = _knip([(uc + u, z) for u, z in tegel], omtrek)
        if stuk:
            B.vlak(SIER, [st.p(*q, d + 0.004) for q in stuk])


# ------------------------------------------------------------ onderdelen

class _Voet:
    """Het schuine vlak van de borstwering, waar alle randen van de dagkant op uitkomen."""

    def __init__(self, z0, z1, diep):
        self.z0, self.z1, self.diep, self.f = z0, z1, diep, diep / (z1 - z0)

    def z(self, d):
        return min(self.z1, self.z0 + d / self.f)

    def pad(self, h0, d0, h1, d1):
        """Onderrand van een strook tussen twee randen (halve breedte, diepte), van ondiep naar diep."""
        punten = [(h0, self.z(d0), -d0)]
        if d0 < self.diep < d1:
            k = (self.diep - d0) / (d1 - d0)
            punten.append((h0 + (h1 - h0) * k, self.z1, -self.diep))
        return punten + [(h1, self.z(d1), -d1)]


def _dagkant(B, st, uc, ringen, voet, lagen, blok, n, t):
    """De stroken tussen de randen van de dagkant, van voren naar achter. In de voorste loopt elke speklaag door, met lagen_diep in alle
    stroken van het profiel. Dan ligt er in de binnenste strook ook een tweede dorpelblok. n: aantal stukken van de boog, of een _Rollaag."""
    diep = t.get("lagen_diep", False) and fijn(B)
    soorten = n.soort if isinstance(n, _Rollaag) else [MUUR] * n
    for k, ((h0, g0, k0, d0), (h1, g1, k1, d1)) in enumerate(zip(ringen, ringen[1:])):
        z0 = max(voet.z(d0), voet.z(d1))
        grens = [(z0, g0, MUUR)]
        doorlopend = k == 0 or (diep and k < len(ringen) - 2)
        if doorlopend and fijn(B):
            if k and k == len(ringen) - 3 and "blok_binnen_m" in t:
                p, q = t["blok_binnen_m"]
                grens = [(z0, p, MUUR), (p, q, STEEN), (q, g0, MUUR)] if p > z0 else [(z0, q, STEEN), (q, g0, MUUR)]
            if blok and k == 0:
                grens = [(z0, blok, STEEN), (blok, g0, MUUR)] if blok > z0 else grens
            for z, h, _, mat in lagen:
                a, b, m = grens[-1]
                if z >= a and z + h <= min(b, g1):
                    grens[-1:] = [(a, z, m), (z, z + h, mat), (z + h, b, m)]
        for s in (-1, 1):
            def v(mat, *pts):
                uniek = [p for i, p in enumerate(pts) if math.dist(p, pts[i - 1]) > 1e-6]
                if len(uniek) > 2:
                    punten = [st.p(uc + s * u, z, d) for u, z, d in uniek]
                    B.vlak(mat, punten if s < 0 else punten[::-1])
            pad = voet.pad(h0, d0, h1, d1)
            v(grens[0][2], *pad, (h1, z0, -d1), (h0, z0, -d0))
            for a, b, mat in grens:
                v(mat, (h0, a, -d0), (h1, min(a, g1), -d1), (h1, g1 if b == g0 else min(b, g1), -d1), (h0, b, -d0))
        buiten, binnen = _boog(uc, h0, g0, k0, n), _boog(uc, h1, g1, k1, n)
        for a, b, c, d, soort in zip(buiten, buiten[1:], binnen, binnen[1:], soorten):
            _vier(B, st, soort if doorlopend else MUUR, (*c, -d1), (*d, -d1), (*b, -d0), (*a, -d0))


def _omlijsting(B, st, uc, t, blok, n):
    """Boogstenen, aanzetstenen en dorpelblokken voor het metselwerk."""
    half, zg, kruin, _ = t["profiel_m"][0]
    zc, r = _cirkel(half, zg, kruin)
    k0, (k1, k2) = t["boogblokken_m"]
    eind, uit = math.asin(half / r), voor(B, UIT, "blok")
    blokken = [[math.asin(q / r) for q in p] for p in ((-k2, -k1), (-k0, k0), (k1, k2))]
    if isinstance(n, _Rollaag):         # de stenen lopen door in de dagkant (A7.3)
        def steen(mat, hoeken, r0, d):
            a, b, c, e = ((uc + q * math.sin(h), zc + q * math.cos(h)) for q in (r0, r + t["ring_m"]) for h in hoeken)
            B.hex(mat, [st.p(*q, 0) for q in (a, b, e, c)], [st.p(*q, d) for q in (a, b, e, c)], rug=False)
        for h0, h1, soort in zip(n.lijst, n.lijst[1:], n.voor):
            if soort:
                steen(soort, (h0, h1), r, VLAK["steen" if soort == ROLLAAG else "voeg"])
        for hoeken in blokken:
            steen(STEEN, hoeken, r - 0.004, uit)
    else:
        boogstenen(B, st, uc, zc, r, t["ring_m"], (-eind, eind), blokken, web=UIT)
    for s in (-1, 1):
        def prisma(punten):
            p = [(uc + s * u, z) for u, z in punten]
            p = p if s > 0 else p[::-1]
            B.hex(STEEN, [st.p(*q, 0) for q in p], [st.p(*q, uit) for q in p], rug=False)
        if t["aanzet_m"]:
            prisma(t["aanzet_m"])
        if blok:
            z0, z1 = blok
            prisma([(half, z0), (t["blok_buiten_m"], z0), (t["blok_buiten_m"], z1), (half, z1)])


def _borstwering(B, st, uc, ringen, voet, aantal):
    """Schuin vlak van de muur naar de lekdorpel, in fijn als losse donkere lagen met lichte voegen."""
    knik = sorted({(voet.z(d), h) for h, _, _, d in ringen if d <= voet.diep})     # hier wordt de opening smaller

    def half(z):
        for (za, ha), (zb, hb) in zip(knik, knik[1:]):
            if za <= z < zb:
                return ha + (hb - ha) * (z - za) / (zb - za)
        return knik[-1][1] if z >= knik[-1][0] else knik[0][1]

    def strook(mat, a, b, op, neer):
        """Van hoogte a tot b; op en neer: hoever de onder- en bovenrand voor het schuine vlak liggen."""
        zs = [a, *(z for z, _ in knik if a < z < b), b]
        rand = [(uc + half(z), z, -voet.f * (z - voet.z0) + op + (neer - op) * (z - a) / (b - a)) for z in zs]
        B.vlak(mat, [st.p(*q) for q in rand] + [st.p(2 * uc - u, z, d) for u, z, d in reversed(rand)])
        return rand

    if not fijn(B):
        strook(GLAZUUR, voet.z0, voet.z1, 0, 0)
        return
    strook(STEEN, voet.z0, voet.z1, 0, 0)
    stap = (voet.z1 - voet.z0) / aantal
    for k in range(aantal):
        a, b = voet.z0 + k * stap + 0.006, voet.z0 + (k + 1) * stap - 0.006
        rand = strook(GLAZUUR, a, b, 0.02, 0.006)
        for i, uit in ((0, 0.02), (-1, 0.006)):
            u, z, d = rand[i]
            v = 2 * uc - u
            onder = [(u, z, d - uit), (u, z, d), (v, z, d), (v, z, d - uit)]
            B.vlak(GLAZUUR, [st.p(*q) for q in (onder if i == 0 else onder[::-1])])


def _raster(B, st, mat, lijst, d0, d1):
    """Platte latten [u0, u1, z0, z1] met hun zijkanten, tussen diepte d0 en d1."""
    for u0, u1, z0, z1 in lijst:
        B.sdoos(st, mat, u0, u1, z0, z1, d0, d1)


def _pui(B, st, uc, t):
    """Dubbele deur met een bovenlicht, en de treden ervoor (959-3205)."""
    m, bin_, koz, glas = t["deur"], t["profiel_m"][-1][0], t["kozijn_m"], t["glas_m"]
    dk, dr, dg, stijl = t["kozijn_diep_m"], t["raam_diep_m"], t["glas_diep_m"], t["stijl_m"] / 2
    z0, (ka, kb), (la, lb), zl = m["onder_m"], m["kalf_m"], m["bovenlicht_m"], t["lat_m"][0]
    _raster(B, st, KOZIJN, [(uc - bin_, uc - koz, z0, zl), (uc + koz, uc + bin_, z0, zl), (uc - koz, uc + koz, t["raam_m"][1], zl)], -dg, -dk)
    B.sdoos(st, KOZIJN, uc - bin_, uc + bin_, ka, kb, -dg, -dk + 0.02)
    B.sdoos(st, KOZIJN, uc - bin_, uc + bin_, kb - 0.1, kb, -dg, -dk + 0.06)
    # bovenlicht
    za, zb = t["raam_m"]
    _raster(B, st, RAAM, [(uc - koz, uc - glas, za, zb), (uc + glas, uc + koz, za, zb), (uc - glas, uc + glas, za, la), (uc - glas, uc + glas, lb, zb),
                          (uc - stijl, uc + stijl, la, lb)], -dg, -dr)
    # deurbladen
    a, b = m["vak_m"]
    mid = (a + b) / 2
    for s in (-1, 1):
        def lat(u0, u1, z0_, z1_, d):
            p, q = sorted((uc + s * u0, uc + s * u1))
            B.sdoos(st, "deur", p, q, z0_, z1_, -dg, d)
        lat(0, a, z0, ka, -dr)
        lat(b, koz, z0, ka, -dr)
        lat(mid - m["roede_m"] / 2, mid + m["roede_m"] / 2, z0, ka, -dr - 0.006)
        for r0, r1 in m["regels_m"]:
            lat(a, b, r0, r1, -dr)
        lat(a, b, m["regels_m"][0][1], m["regels_m"][1][0], -dr - 0.018)        # het paneel onder het glas
        p, q = sorted((uc + s * a, uc + s * b))
        _vier(B, st, "glas", (p, m["regels_m"][1][1], -dg), (q, m["regels_m"][1][1], -dg), (q, ka - 0.05, -dg), (p, ka - 0.05, -dg))
    B.sdoos(st, "deur", uc - m["naald_m"] / 2, uc + m["naald_m"] / 2, z0, ka, -dr, -dr + 0.03)
    _vier(B, st, "glas", (uc - koz + 0.01, za + 0.01, -dg), (uc + koz - 0.01, za + 0.01, -dg), (uc + koz - 0.01, zb - 0.01, -dg), (uc - koz + 0.01, zb - 0.01, -dg))
    n, half = m["treden"], t["profiel_m"][0][0]
    B.sdoos(st, "hardsteen", uc - half, uc + half, 0, z0, -dg, 0)               # de dorpel vult de dagkant tot de grond
    for k in range(1, n):                       # de onderste trede het verst naar voren
        B.sdoos(st, "hardsteen", uc - m["trede_half_m"], uc + m["trede_half_m"], 0, z0 * (n - k) / n, m["aantrede_m"] * (k - 1), m["aantrede_m"] * k)


def _ramen(B, st, uc, t):
    """Kozijn, boven- en onderraam met middenstijl, en één ruit erachter: het interieur maakt van elke ruit een venster."""
    dk, dr, dg = t["kozijn_diep_m"], t["raam_diep_m"], t["glas_diep_m"]
    bin_, koz, glas, stijl = t["profiel_m"][-1][0], t["kozijn_m"], t["glas_m"], t["stijl_m"] / 2
    z0, z1 = t["raam_m"]
    zk = t["lat_m"][0]
    (a0, a1), (b0, b1) = t["ruiten_m"]
    kozijn = [(uc - bin_, uc - koz, z0, zk), (uc + koz, uc + bin_, z0, zk), (uc - koz, uc + koz, z1, zk)]
    if fijn(B):
        _raster(B, st, KOZIJN, kozijn, -dg, -dk)
        zm = (a1 + b0) / 2
        for onder, za, zb, top, d in ((z0, a0, a1, zm, dr), (zm, b0, b1, z1, dr - 0.012)):
            _raster(B, st, RAAM, [(uc - koz, uc - glas, onder, top), (uc + glas, uc + koz, onder, top)], -dg, -d)
            _raster(B, st, RAAM, [(uc - glas, uc + glas, onder, za), (uc - glas, uc + glas, zb, top)], -dg, -d - 0.002)
            _raster(B, st, RAAM, [(uc - stijl, uc + stijl, za, zb)], -dg, -d - 0.002)
    else:
        def plat(mat, u0, u1, za, zb):
            _vier(B, st, mat, (u0, za, -dk), (u1, za, -dk), (u1, zb, -dk), (u0, zb, -dk))
        for vak in kozijn:
            plat(KOZIJN, *vak)
        for vak in ((uc - koz, uc - glas, z0, z1), (uc + glas, uc + koz, z0, z1), (uc - glas, uc + glas, z0, a0),
                    (uc - glas, uc + glas, a1, b0), (uc - glas, uc + glas, b1, z1), (uc - stijl, uc + stijl, a0, a1),
                    (uc - stijl, uc + stijl, b0, b1)):
            plat(RAAM, *vak)
        for za, zb in ((a0, a1), (b0, b1)):                 # de sponning rond de ruiten, anders kijk je er schuin langs
            for u, s in ((uc - glas, 1), (uc + stijl, 1), (uc - stijl, -1), (uc + glas, -1)):
                w = [(u, za, -dg), (u, za, -dk), (u, zb, -dk), (u, zb, -dg)]
                _vier(B, st, RAAM, *(w if s < 0 else w[::-1]))
            _vier(B, st, RAAM, (uc - glas, zb, -dg), (uc + glas, zb, -dg), (uc + glas, zb, -dk), (uc - glas, zb, -dk))
            _vier(B, st, RAAM, (uc - glas, za, -dk), (uc + glas, za, -dk), (uc + glas, za, -dg), (uc - glas, za, -dg))
    g = 0.01
    _vier(B, st, "glas", (uc - koz + g, z0 + g, -dg), (uc + koz - g, z0 + g, -dg), (uc + koz - g, z1 - g, -dg), (uc - koz + g, z1 - g, -dg))


def _onderraam(B, st, uc, t, voet):
    """De lekdorpel en het kozijn met zijn ramen."""
    half, (z0, z1) = t["profiel_m"][-1][0], t["lekdorpel_m"]
    B.sdoos(st, STEEN, uc - half, uc + half, z0, z1, -t["glas_diep_m"], -voet.diep + 0.015)
    _ramen(B, st, uc, t)


def teken(B, st, mat, o):
    """Vult het gat dat gevel() voor een venster openlaat. o komt uit opening()."""
    t, uc, lagen, nis = o["venster"], o["u"], o.get("lagen", ()), o.get("nis", False)
    n = (_Rollaag(t) if "rollaag_m" in t else 12) if fijn(B) else 6
    half, zg, kruin, _ = t["profiel_m"][0]
    bin_, zi, ki, di = t["profiel_m"][-1]
    for (ua, za), (ub, zb) in zip(_boog(uc, half, zg, kruin, n), _boog(uc, half, zg, kruin, n)[1:]):
        B.vlak(mat, [st.p(ua, za), st.p(ub, zb), st.p(ub, kruin), st.p(ua, kruin)])     # de muur boven de boog
    dv, dg = t.get("veld_diep_m"), t["glas_diep_m"]
    (zb0, zb1), blok = (t["nis_borst_m"], t["nis_blok_m"]) if nis else (t["borst_m"], t.get("blok_m"))
    pui = "deur" in t
    voet = _Voet(0, t["deur"]["onder_m"], 1e-6) if pui else _Voet(zb0, zb1, di + 0.02 if nis else t["borst_diep_m"])
    ringen = t["profiel_m"] + [[bin_, zi, ki, dv if nis else dg]]
    _dagkant(B, st, uc, ringen, voet, lagen, blok and blok[1], n, t)
    if not pui:
        _borstwering(B, st, uc, ringen, voet, t["nis_lagen"] if nis else t["borst_lagen"])
    if B.detail >= 2:
        _omlijsting(B, st, uc, t, blok, n)
    u0, u1 = uc - bin_, uc + bin_
    binnen = _boog(uc, bin_, zi, ki, n)
    if nis:
        B.vlak(MUUR, [st.p(u0, zb1, -dv), st.p(u1, zb1, -dv)] + [st.p(*q, -dv) for q in reversed(binnen)])
        _vier(B, st, STEEN, (u0, zb1, -voet.diep), (u1, zb1, -voet.diep), (u1, zb1, -dv), (u0, zb1, -dv))
        for z, h, uit, m in lagen if B.detail >= 2 else ():
            if z >= zb1 and z + h <= zi:
                B.sdoos(st, m, u0, u1, z, z + h, -dv, -dv + voor(B, uit))
        return
    if "maaswerk" in t:
        maaswerk.teken(B, st, uc, t)
        _onderraam(B, st, uc, t, voet)
        return
    zv, (zl, zt) = t["veld_m"], t["lat_m"]                  # het boogveld op zijn lat
    omtrek = [(u0, zv), (u1, zv)] + list(reversed(binnen))
    B.vlak(MUUR, [st.p(*q, -dv) for q in omtrek])
    if fijn(B):
        for tegel in _patroon(o.get("boogveld", "ruit"), bin_, zv, ki):
            stuk = _knip([(uc + u, z) for u, z in tegel], omtrek)
            if stuk:
                B.vlak(SIER, [st.p(*q, -dv + 0.004) for q in stuk])
        B.sdoos(st, KOZIJN, u0, u1, zl, zt - 0.045, -dg, -dv - 0.005)
        B.sdoos(st, KOZIJN, u0, u1, zt - 0.045, zt, -dg, -dv + 0.03)
    else:
        B.sdoos(st, KOZIJN, u0, u1, zl, zt, -dg, -dv + 0.012)
    if pui:
        _pui(B, st, uc, t)
        return
    _onderraam(B, st, uc, t, voet)


# ------------------------------------------------------------ kelderlicht en markies

def ruitrooster(B, st, uc, m, d):
    """Gietijzeren rooster met schuine staven voor een kelderlicht (959-3205)."""
    if B.detail < 2:
        return
    half, z0, z1 = m["breedte_m"] / 2, m["dorpel_m"], m["geboorte_m"] + m["boog_m"]
    rand = [(uc - half, z0), (uc + half, z0), (uc + half, m["geboorte_m"]), (uc, z1), (uc - half, m["geboorte_m"])]
    stap, dik = m["ruit_m"], m["stijl_m"] / 2 * math.sqrt(2)
    hoog = z1 - z0
    for s in (-1, 1):
        for k in range(-math.ceil((2 * half + hoog) / stap), math.ceil((2 * half + hoog) / stap)):
            a = uc + s * (k * stap)
            staaf = [(a - dik, z0), (a + dik, z0), (a + dik + s * hoog, z1), (a - dik + s * hoog, z1)]
            stuk = _knip(staaf, rand)
            if stuk:
                B.vlak("gietijzer", [st.p(*q, d + 0.004 * s) for q in stuk])


def markies(B, st, uc, half, m, soort):
    """Zonnescherm van gebogen banen: "open" of "op" (opgetrokken in de dagkant). st ligt in het vlak van het veld.

    m: boven_m, hoog_m en uit_m van een open markies, op_m (hoogte die een opgetrokken markies nog inneemt), rand_m (de geschulpte
    voorrand). GN8177 en F33007 (vorm), de maten zijn van de foto geschat. banen: gestreept doek, met zoveel banen naast elkaar.
    """
    if B.detail < 2:
        return
    zt, rand, web = m["boven_m"], m["rand_m"], not fijn(B)
    hoog, uit, d0, tand = (m["hoog_m"], m["uit_m"], -0.02, 0.2) if soort == "open" else (m["op_m"], 0.06, -0.1, 0.13)
    banen = m.get("banen", 0)
    n = 3 if web else 24 if banen else 7                            # een lange val vraagt meer stappen om rond te blijven
    prof = [(zt - hoog * (1 - math.cos(math.pi / 2 * i / n)), d0 + uit * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]
    L, R = uc - half, uc + half
    stroken = [(L + (R - L) * i / (banen or 1), L + (R - L) * (i + 1) / (banen or 1), "doek_streep" if i % 2 else "doek") for i in range(banen or 1)]
    for (za, da), (zb, db) in zip(prof, prof[1:]):
        for kant in ((0, 1) if soort == "open" else (0,)):          # ook van onderen te zien
            for a, b, stof in stroken:
                q = [st.p(a, zb, db), st.p(b, zb, db), st.p(b, za, da), st.p(a, za, da)]
                B.vlak(stof, q if not kant else [p - st.n * 0.004 for p in reversed(q)])
    zv, dv = prof[-1]
    for u, s in ((L, -1), (R, 1)):                                  # de wangen
        w = [st.p(u, z, d) for z, d in prof] + [st.p(u, zv, d0)]
        B.vlak("doek", w[::-1] if s < 0 else w)
        if soort == "open":
            B.vlak("doek", [p - st.u * s * 0.004 for p in (w if s < 0 else w[::-1])])
    if web:
        for a, b, stof in stroken:
            _vier(B, st, stof, (a, zv - rand, dv), (b, zv - rand, dv), (b, zv, dv), (a, zv, dv))
        return
    k = banen or max(4, round(2 * half / tand))                     # bij strepen één schulp per baan
    b = 2 * half / k
    for i in range(k):                                              # geschulpte rand
        a = L + i * b
        schulp = [(a + b / 2 - b / 2 * math.cos(math.pi * j / 6), zv - rand * (0.45 + 0.55 * math.sin(math.pi * j / 6))) for j in range(7)]
        punten = [st.p(*q, dv) for q in schulp + [(a + b, zv), (a, zv)]]
        stof = "doek_streep" if banen and i % 2 else "doek"
        B.vlak(stof, punten)
        B.vlak(stof, [p - st.n * 0.004 for p in reversed(punten)])
    if soort == "open":
        for u in (L, R):                                            # beugel onder de voorrand
            B.staaf("gietijzer", st.p(u, zv, dv - 0.01), st.p(u, zv, d0), 0.012, 4)
        B.staaf("gietijzer", st.p(L, zv, dv - 0.01), st.p(R, zv, dv - 0.01), 0.012, 4)
