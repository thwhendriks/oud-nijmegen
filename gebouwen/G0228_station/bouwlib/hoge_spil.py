"""A4-01 binnen de achtkant. Onderste trapveld naar 3210, bovenste naar 3211.

De 32 optredes en de z-positie van het bordes zijn proefmaten. Het veld
achter de dienstgang blijft dicht. Geen nieuwe deur, ruit of aansluiting
op het gewelfplan. De torenschil levert de zes kozijnen met hun glas. A4-03 sluit de binnenwand aan op de bovenbouw.
"""
import math
from mathutils import Vector
from .geo import Bouwer, Stelsel
from .torens.traptoren import _gat, _boog, VLAKKEN

R, SPIL, KOP = 0.900, 0.078, 8.95
HOUT, LICHT, IJZER = "kozijn", "houtwerk_licht", "gietijzer"
STEEN, VOET = "natuursteen", "hardsteen"
# Positieve x naar rechts op het blad, +y naar het perron. Omhoog met de klok.
HOEK = tuple([-23 - i * 216 / 11 for i in range(11)] +
             [-239 - i * 62 / 3 for i in range(3)] +
             [-301 - i * 298 / 17 for i in range(18)])


def aan(m):
    return m.get("spiltrap", True)


def eigen_ruit(m, hart):
    """Alleen de ramen met een nieuwe negge binnen de ronde schacht."""
    if not aan(m) or (hart.z >= KOP and not m.get("bovenbouw", True)):
        return False
    v = m["trapvenster"]
    for kant, band, top in m["trapvensters"]:
        a = VLAKKEN.index(kant) * 45 - 90
        h = (band + v["dorpel_boven_band_m"] + top + v["kruin_boven_band_m"]) * .5
        r = m["straal_m"] - v["diep_m"]
        if math.dist(hart, punt(m["x_m"], m["y_m"], r, a, h)) < .003:
            return True
    return False


def maten(D):
    m = D["traptoren"]
    x, y = m["x_m"], m["y_m"]
    z = D["middenbouw"]["hoogte_vloer_m"]
    boven = z + m.get("opgang", 6.25)
    return x, y, z, boven, (boven - z) / len(HOEK)


def punt(x, y, r, a, z):
    t = math.radians(a)
    return (x + r * math.cos(t), y + r * math.sin(t), z)


def vrij(B, x, y, vloer, dek=KOP):
    """Verwijder alleen het verborgen deel van beide oude doorlopende gevels.

    Een zestienhoek vlak achter de ronde wand, onder de voet en boven
    het tijdelijke plafond. Bewaar onaangeraakte vlakken met hun punten.
    """
    vlakken = [((x, y, vloer - .018), (0, 0, -1)), ((x, y, dek + .018), (0, 0, 1))]
    for i in range(16):
        vlakken.append((punt(x, y, .915, i * 22.5, 0), punt(0, 0, 1, i * 22.5, 0)))
    vlakken = [(Vector(p), Vector(n)) for p, n in vlakken]
    kopie = Bouwer().kies("snede")
    for naam in ("middenbouw", "rechtervleugel"):
        lijst = B.delen.get(naam, [])
        herstel = []
        for mat, punten in lijst:
            if (max(p.x for p in punten) < x - .94 or min(p.x for p in punten) > x + .94 or
                    min(p.y for p in punten) > y + .94 or min(p.z for p in punten) > dek + .02):
                herstel.append((mat, punten))
                continue
            binnen, buiten = [(mat, punten)], []
            for p, n in vlakken:
                if not binnen:
                    break
                kopie.v = list(binnen)
                kopie.knip(0, p, -n)
                buiten.extend(kopie.v)
                kopie.v = list(binnen)
                kopie.knip(0, p, n)
                binnen = kopie.v
            if binnen:
                herstel.extend(buiten)
            else:
                herstel.append((mat, punten))
        lijst[:] = herstel


def wand(B, m, x, y, z, dek=KOP):
    """Ronde binnenwand. De neggen sluiten op de echte bogen en dorpels van de schil."""
    v = m["trapvenster"]
    for i, naam in enumerate(VLAKKEN):
        as_ = i * 45 - 90
        st = Stelsel((x, y, 0), punt(0, 0, 1, as_, 0))
        gaten = [_gat(band, top, v) for kant, band, top in m["trapvensters"]
                 if kant == naam and z <= band + v["dorpel_boven_band_m"] < dek]
        a = R * math.sin(math.pi / 8)
        half = v["breedte_m"] / 2
        d = m["straal_m"] - v["diep_m"]
        def p(u, h):
            # De bovenste velden delen hun hoekpunt, zonder twee afzonderlijke
            # afrondingen van de stelsels aan weerszijden van dezelfde voeg.
            if z >= KOP and abs(abs(u)-a) < 1e-8:
                return Vector(punt(x, y, R, (as_+math.copysign(22.5,u))%360, h))
            return st.p(u, h, math.sqrt(R * R - u * u))
        def stuk(u, w, h0, h1, top0=None, top1=None):
            B.vlak(STEEN, [p(w, h0), p(u, h0), p(u, h1 if top0 is None else top0),
                           p(w, h1 if top1 is None else top1)])
        if not gaten:
            n = 12 if B.rijk else 6
            for k in range(n):
                stuk(a * (2*k/n - 1), a * (2*(k+1)/n - 1), z, dek)
            continue
        n = 3 if B.rijk else 2
        for sign in (-1, 1):
            for j in range(n):
                u, w = sorted(sign * (half + (a - half) * f / n) for f in (j, j + 1))
                stuk(u, w, z, dek)
        # Curveer ook de strook tussen twee boven elkaar gelegen vensters.
        boog = list(reversed(_boog(B, gaten[0])))
        if boog[0][0] > boog[-1][0]:
            boog.reverse()
        vorig = [(u, z) for u, _ in boog]
        for g in gaten:
            b = sorted(_boog(B, g))
            h = g["dorpel"]
            for ((u, laag), (w, laag2)), ((_, kop), (_, kop2)) in zip(zip(vorig, vorig[1:]), zip(b, b[1:])):
                B.vlak(STEEN, [p(w, laag2), p(u, laag), p(u, h), p(w, h)])
                B.vlak(VOET, [p(u, h), st.p(u, h, d), st.p(w, h, d), p(w, h)])
                B.vlak(STEEN, [p(w, kop2), st.p(w, kop2, d), st.p(u, kop, d), p(u, kop)])
            for u, teken in ((-half, 1), (half, -1)):
                B.vlak(STEEN, [p(u, h), p(u, g["zg"]), st.p(u, g["zg"], d), st.p(u, h, d)][::teken])
            vorig = b
        for (u, h), (w, h2) in zip(vorig, vorig[1:]):
            B.vlak(STEEN, [p(w, h2), p(u, h), p(u, dek), p(w, dek)])


def trede(B, x, y, a, b, laag, hoog, steen=False, pas=False):
    """Wig met een stootbord, losse neus en houten onderkant."""
    n = 4 if B.rijk else 2
    P = lambda r, f, z: punt(x, y, r, f, z)
    onder = hoog - .052
    kern, rand = SPIL - .002, R + .009
    voor, binnen = (VOET, STEEN) if steen else (HOUT, LICHT)
    for k in range(n):
        p, q = (a + (b-a)*j/n for j in (k,k+1))
        for h, om, mat in ((hoog, 1, voor), (onder, -1, binnen)):
            B.vlak(mat, [P(kern, p, h), P(kern, q, h), P(rand, q, h), P(rand, p, h)][::om])
    B.vlak(voor, [P(kern,a,onder), P(kern,a,hoog), P(rand,a,hoog), P(rand,a,onder)])
    voet = laag if pas else laag-.052
    B.vlak(binnen, [P(kern,a,voet), P(kern,a,onder), P(rand,a,onder), P(rand,a,voet)])
    if B.rijk:
        B.staaf(voor, P(kern,a,hoog-.018), P(R,a,hoog-.018), .017, 10)


def spil(B, x, y, z, boven, pas=False):
    n = 96 if pas else 32 if B.rijk else 16
    B.schijf(VOET, x, y, R + .010, z, n * 2)
    B.paal(HOUT, x, y, z+.180 if pas else z, boven + .920, SPIL, n)
    B.schijf(HOUT, x, y, SPIL, boven + .920, n)
    if pas:
        # Sluit de ijzeren manchet tegen de voet, ook aan de onderzijde.
        B.ring(IJZER, x, y, SPIL, z+.180, .091, z+.181, n)
        B.ring(IJZER, x, y, .082, z+.211, SPIL, z+.211, n)
    for h, profiel, mat in (
        (z, [(0, .128), (.090, .128), (.115, .112), (.155, .112), (.174, .096), (.180, SPIL)], VOET),
        (z + .181, [(0, .091), (.024, .091), (.030, .082)], IJZER),
        (boven, [(.003, .099), (.045, .099), (.060, SPIL)], IJZER),
        (boven, [(.790, .080), (.802, .093), (.819, .093), (.839, .081), (.880, .095), (.916, SPIL)], HOUT)):
        for (a, r), (b, s) in zip(profiel, profiel[1:]):
            B.ring(mat, x, y, r, h+a, s, h+b, n)


def handregel(B, x, y, z, optrede):
    """Ronde muurregel op gesmede steunen. Aan de vensters blijven de neggen vrij."""
    n, m = (12, 4) if B.rijk else (7, 2)
    def p(r, a, h):
        return punt(x, y, r, a, h)
    vorige = None
    for i in range((len(HOEK)-1)*m + 1):
        j = min(i//m, len(HOEK)-2)
        f = i/m - j
        a = HOEK[j] * (1-f) + HOEK[j+1] * f
        h = z + (.55 + i/m) * optrede + .860
        ring = [p(.818 + .026*math.cos(2*math.pi*k/n), a, h + .026*math.sin(2*math.pi*k/n)) for k in range(n)]
        if vorige:
            for k in range(n):
                B.vlak(HOUT, [vorige[k-1], vorige[k], ring[k], ring[k-1]])
        else:
            B.vlak(HOUT, list(reversed(ring)))
        vorige = ring
        if i % (3*m) == 0 or i == (len(HOEK)-1)*m:
            # Sla een muursteun voor een dagopening over.
            if any(abs((a-u+180)%360-180) < 16 and lo-.12 < h < hi+.15
                   for u,lo,hi in ((0,1.73,3.17),(-90,3.33,4.76),(-45,4.92,6.33),(-90,7.21,8.87))):
                continue
            B.staaf(IJZER, p(.818,a,h-.014), p(.818,a,h-.089), .009, n)
            B.staaf(IJZER, p(.818,a,h-.089), p(.902,a,h-.089), .009, n)
            B.staaf(IJZER, p(.885,a,h-.089), p(.903,a,h-.089), .034, n)
            B.vlak(IJZER, [p(.885,a+2.35*math.cos(2*math.pi*k/n),h-.089+.034*math.sin(2*math.pi*k/n))
                          for k in range(n)][::-1])
    B.vlak(HOUT, vorige)


def bouw(B, D):
    m = D["traptoren"]
    if B.detail == 0 or not aan(m):
        return
    x, y, z, boven, optrede = maten(D)
    hoog = m.get("bovenbouw", True)
    eind = m["hoogte_kraag_m"]-.18 if hoog else KOP
    licht = B.detail == 2 and B.rijk and not getattr(B, "web", False) and m.get("spillicht", True)
    vrij(B, x, y, z, eind)
    B.kies("traptoren")
    begin = B.merk()
    wand(B, m, x, y, z)
    w = B.merk()
    spil(B, x, y, z, boven, licht)
    f = B.merk()
    for i, (a, b) in enumerate(zip(HOEK, HOEK[1:])):
        trede(B, x, y, a, b, z + i*optrede, z + (i+1)*optrede, i == 0, licht and i == 0)
    t = B.merk()
    handregel(B, x, y, z, optrede)
    B.vlak(HOUT, [punt(x, y, R+.010, -k*5, KOP) for k in range(72)])
    if m.get("sectorbordes", True):
        from . import torenbordes
        torenbordes.bouw(B, m, x, y, boven, optrede)
    sluiting = B.merk()
    if hoog:
        # Vrij hart van de schacht. De tijdelijke afsluiting van A4-02 blijft op haar plaats.
        wand(B, m, x, y, KOP, eind)
        # Neem elke werkelijke eindkoorde over, ook boven de twee verschillende kozijnen.
        vlak = m["straal_boven_m"]-m["klok"]["muur_m"]
        assen = [Vector(punt(0,0,1,i*45-90,0)) for i in range(8)]
        o = Vector((x,y,eind))
        def rand(q):
            r = q-o
            return o+r*(vlak/max(n.dot(r) for n in assen))+Vector((0,0,.23))
        for _, punten in B.v[sluiting:]:
            kant = [q for q in punten if abs(q.z-eind)<1e-5]
            if len(kant)==2:
                a, b = kant
                B.vlak(STEEN, [b, a, rand(a), rand(b)])
    if licht:
        from . import spillicht
        spillicht.registreer(B, x, y, begin, w, f, t, sluiting)
