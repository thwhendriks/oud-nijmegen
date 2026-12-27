"""Steenwerk. Profielen in verhouding tot de schacht, vrije invulling C."""
from math import asin, cos, pi, radians, sin
from mathutils import Vector
from .geo import Stelsel
from .interieur_detail import buis, metsel, op_gaanderij, verspring, vloeiend
from .interieur_gewelf import pijler
from functools import lru_cache
from pathlib import Path
from mathutils import Vector
import tomllib


def draai(B, x, y, z, profiel, n=16):
    if B.detail == 1:
        n = min(n, 32 if max(w for _, w, _ in profiel) > .3 else 16)
    for (h, r, mat), (h1, r1, _) in zip(profiel, profiel[1:]):
        B.ring(mat, x, y, r, z+h, r1, z+h1, n)


def boog(B, st, u, z, r, h, breed, diep, top=None, n=40):
    """Elliptische archivolt, sluitstenen en eventueel het vlak tot de lijst."""
    if B.detail == 1:
        n = min(n, 24 if r > 2 else 12)

    def punt(a, t, d):
        return st.p(u+(r+t)*cos(a), z+(h+t)*sin(a), d)

    for i in range(n):
        a, b = i*pi/n, (i+1)*pi/n
        blok = i % 3 == 1 or i in (n//2, n//2-1)
        w = breed*(1.15 if blok else .91)
        d = diep+(.024 if blok else 0)
        B.hex("steen" if blok else "snijwerk",
              [punt(a, 0, -d), punt(a, w, -d), punt(b, w, -d), punt(b, 0, -d)],
              [punt(a, 0, d), punt(a, w, d), punt(b, w, d), punt(b, 0, d)])
        for k in (-1, 1):
            B.staaf("snijwerk", punt(a, .04, k*d), punt(b, .04, k*d), breed*.095)
            if top:
                p, q = punt(a, .02, k*diep*.83), punt(b, .02, k*diep*.83)
                B.vlak("kalk", [q, p, (*p.xy, top), (*q.xy, top)][::k])
    if top:
        B.sdoos(st, "steen", u-r, u+r, top-.12, top, -diep, diep, rug=True)


def achtkant(B, x, y, lagen, mat):
    """Achtkante lagen met de vlakken langs de assen (959-3210). lagen: (hoogte, breedte over de vlakken)."""
    def rand(h, w):
        r = w/2/cos(pi/8)
        return [(x+r*cos((i+.5)*pi/4), y+r*sin((i+.5)*pi/4), h) for i in range(8)]

    randen = [rand(*q) for q in lagen]
    for a, b in zip(randen, randen[1:]):
        for i in range(8):
            B.vlak(mat, [a[i-1], a[i], b[i], b[i-1]])
    B.vlak(mat, randen[-1])


def hoofdzuil(B, p, x, y):
    """Vrijstaande zuil of muurzuil: achtkante voet, ringen, tapse schacht, halsring en dekplaat."""
    g, z = p.data["zuilen"], p.z
    r, boven, hals = g["diameter_m"]/2, g["schacht_boven_m"]/2, g["halsring_m"]
    plint, schuin, kant, dik, dun, begin = g["voet_hoogten_m"]
    achtkant(B, x, y, [(z, g["voet_m"]), (z+plint, g["voet_m"]), (z+schuin, g["voet_boven_m"]),
                       (z+kant, g["voet_boven_m"])], "zuil")
    # Basis: dikke ring, holte, dunne ring en de uitloop naar de schacht (F65730).
    m, w = (kant+dik)/2, (dik-kant)/2
    ring = [(m-w*cos(t), .378-w*.8*(1-sin(t))) for t in [i*pi/6 for i in range(7)]]
    ring[0] = (kant, .30)
    profiel = ring+[(dik+.012, .31), (dik+.03, .289), (dun-.02, .286), (dun-.012, .296),
                    (dun, .301), (dun+.013, .296), (dun+.02, .283), (begin, r)]
    rond = 96 if B.rijk else 48
    draai(B, x, y, z, [(h, b, "zuil") for h, b in profiel], rond)

    def straal(h):
        # Op de foto's 0,55 m tot 1 m hoogte, 0,535 op 1,9 m, 0,52 op 3 m en 0,50 onder de halsring.
        t = max(0, (h-begin)/(hals-begin))
        return r-(r-boven)*t**1.35

    schacht = [(begin, r)]
    for h in g["naden_m"]:
        w = straal(h)
        schacht += [(h-.005, w), (h-.002, w-.004), (h+.002, w-.004), (h+.005, w)]
    schacht.append((hals-.03, boven))
    draai(B, x, y, z, [(h, b, "zuil") for h, b in schacht], rond)
    top = p.data["peilen"]["kapiteel_m"]
    if B.rijk:
        # Halsring: een halfronde rol van 4,9 cm hoog, een smalle holte en een lijstje van 0,9 cm (F65730, F65731).
        rol = [(.0035+.0245*sin(q*pi/12), .0125+.0245*cos(q*pi/12)) for q in range(-5, 7)]
        ring = [(-.034, 0), (-.0325, .014), (-.030, .0175), (-.0265, .0175), (-.0240, .0145), (-.0225, .0080), *rol]
    else:
        ring = [(-.03, 0), (-.026, .024), (0, .037), (.022, .026), (.028, .004)]
    draai(B, x, y, z, [(hals+h, boven+b, "snijwerk") for h, b in ring]+[(hals+.030, .19, "snijwerk"), (top-.1, .19, "snijwerk")],
          96 if B.rijk else 32)      # daarboven zit het beeldhouwwerk eromheen (zuilkapiteel.py)
    dekplaat(B, x, y, z+top, g)


def dekplaat(B, x, y, z, g):
    """Rechthoekige plaat met aan beide kanten een halfronde uitbouw voor het gestreepte zuiltje."""
    (dwars, langs, dik), (hart, r) = g["dekplaat_m"], g["uitbouw_m"]
    n = 5 if B.detail == 1 else 24 if B.rijk else 8

    def omtrek(h, t):
        a, b, s = dwars/2-t, langs/2-t, r-t
        begin = asin(min(1, max(-1, (a-hart)/s)))
        uit = []
        for k in (1, -1):
            uit.append((x+k*a, y-k*b, z+h))
            for i in range(n+1):
                q = -pi/2+begin+(pi-2*begin)*i/n
                uit.append((x+k*(hart+s*cos(q)), y+k*s*sin(q), z+h))
            uit.append((x+k*a, y+k*b, z+h))
        return uit

    # Vlakke rand, diepe groef, rol en een holte naar het kapiteel (F65731, F65730).
    lagen = [(-dik, .115), (-dik+.024, .11), (-dik+.040, .086), (-dik+.056, .050), (-dik+.070, .030), (-dik+.076, .024),
             (-dik+.078, .012), (-dik+.090, .006), (-dik+.104, .010), (-dik+.108, .030), (-dik+.120, .030),
             (-dik+.122, 0), (-.004, 0), (0, .004)]
    randen = [omtrek(*q) for q in lagen]
    for a, b in zip(randen, randen[1:]):
        for i in range(len(a)):
            B.vlak("steen", [a[i-1], a[i], b[i], b[i-1]])
    for rand in (randen[0][::-1], randen[-1]):
        midden = (x, y, rand[0][2])
        for a, b in zip(rand, rand[1:]+rand[:1]):
            B.vlak("steen", [midden, a, b])


def scheiboog(B, st, u0, u1, as0, as1, z, kruin, ring, blok, blokken, lijst, steen, d, vakken, kanten=(-1, 1), roos=False):
    """Halve cirkel op korte rechte stukken, met losse boogstenen, kraal en casementen.

    u0, u1 = dagkanten; as0, as1 = tot waar het muurvlak loopt; d = halve muurdikte.
    vakken = [bogen.vakken] uit interieur.toml; roos = onder de kruin geen vak, daar zit de roos met de lampbeugel.
    Hoogten in modelmaat: z = dekplaat, steen = bovenkant massief natuursteen, lijst = onderkant lijst.
    blokken = halve breedte en hoeken van de uitstekende blokken, in graden naast de kruin.
    """
    hart, r = (u0+u1)/2, (u1-u0)/2
    zc = kruin-r
    eerste = asin((steen-zc)/(r+ring))          # hier houdt het massieve steen op en begint de ring
    fijn = pi/(24 if B.detail == 1 else 48)

    def p(a, t, e):
        return st.p(hart+(r+t)*cos(a), zc+(r+t)*sin(a), e)

    def boogpunten(a, b):
        n = max(1, round(abs(b-a)/fijn))
        return [a+(b-a)*i/n for i in range(n+1)]

    half, hoeken = radians(blokken[0]), [radians(q) for q in blokken[1]]
    grenzen, soort = [eerste], []
    for q in sorted({pi/2+s*h for h in hoeken for s in (-1, 1)}):
        grenzen += [q-half, q+half]
        soort += ["ring", "blok"]
    grenzen.append(pi-eerste)
    soort.append("ring")
    randen = sorted({round(a, 6) for q0, q1 in zip([0]+grenzen, grenzen+[pi]) for a in boogpunten(q0, q1)})
    naad, kr = .0025, .10                        # voeg, en breedte van de kraal

    for k in kanten:
        def vlak(mat, punten):
            B.vlak(mat, punten[::k])

        # Boogstenen: glad iets voor het muurvlak, de blokken verder uit.
        for a, b, s in zip(grenzen, grenzen[1:], soort):
            hoog, uit = (ring+blok, d+.016) if s == "blok" else (ring, d+.008)
            mat = "steen"                   # ring en blokken zijn dezelfde donkere steen (F65730, F65729)
            a, b = a+naad/r, b-naad/r
            hs = boogpunten(a, b)
            for i, j in zip(hs, hs[1:]):
                vlak(mat, [p(i, kr, k*uit), p(i, hoog, k*uit), p(j, hoog, k*uit), p(j, kr, k*uit)])
                vlak(mat, [p(i, hoog, k*uit), p(i, hoog, k*(d-.01)), p(j, hoog, k*(d-.01)), p(j, hoog, k*uit)])
                if s == "blok":         # de onderkant, zichtbaar boven de kraal
                    vlak(mat, [p(i, kr, k*(d-.01)), p(i, kr, k*uit), p(j, kr, k*uit), p(j, kr, k*(d-.01))])
            vlak(mat, [p(a, kr, k*(d-.01)), p(a, hoog, k*(d-.01)), p(a, hoog, k*uit), p(a, kr, k*uit)])
            vlak(mat, [p(b, kr, k*uit), p(b, hoog, k*uit), p(b, hoog, k*(d-.01)), p(b, kr, k*(d-.01))])
        for i, j in zip(randen, randen[1:]):
            if i >= eerste-.001 and j <= pi-eerste+.001:
                vlak("voeg", [p(i, kr-.01, k*(d+.005)), p(i, ring, k*(d+.005)),   # bijna gelijk met de steen: licht op de foto
                              p(j, ring, k*(d+.005)), p(j, kr-.01, k*(d+.005))])
                # Pleister van de ring tot de lijst.
                a, b = p(i, ring, k*d), p(j, ring, k*d)
                vlak("kalk", [a, (a.x, a.y, lijst), (b.x, b.y, lijst), b])
        # Massief steen boven de zuil, en pleister ernaast tot de lijst.
        for kant, as_, om in ((0, as1, 1), (pi, as0, -1)):
            def massief(punten):
                vlak("steen", punten[::-om])
            hs = boogpunten(0, eerste)
            q = [st.p(hart+om*(r+kr), z, k*d)]+[p(kant+om*a, kr, k*d) for a in hs]
            for a, b in zip(q, q[1:]):
                o = Vector(st.p(as_, 0, k*d))
                massief([a, b, (o.x, o.y, b.z), (o.x, o.y, a.z)])
            a, b, o = q[-1], p(kant+om*eerste, ring, k*d), st.p(as_, 0, k*d)
            massief([a, b, (o.x, o.y, steen), (o.x, o.y, a.z)])
            vlak("kalk", [b, (b.x, b.y, lijst), (o.x, o.y, lijst), (o.x, o.y, steen)][::-om])
        # Kraal op de hoek van de dagkant, over het rechte stuk en de boog.
        groef = vakken["groef_m"]
        prof = [(0, -groef-.012), (.012, -groef-.004), (.001, -groef+.004), (.006, -.028), (.022, 0), (.05, .014),
                (.078, 0), (.09, -.02), (kr, .008)]
        if B.detail == 1:
            prof = [prof[0], *prof[3:6:2], *prof[6::2]]
        for (t0, e0), (t1, e1) in zip(prof, prof[1:]):
            q0 = [st.p(u1+t0, z, k*(d+e0))]+[p(a, t0, k*(d+e0)) for a in randen]+[st.p(u0-t0, z, k*(d+e0))]
            q1 = [st.p(u1+t1, z, k*(d+e1))]+[p(a, t1, k*(d+e1)) for a in randen]+[st.p(u0-t1, z, k*(d+e1))]
            for a, b, c, e in zip(q0, q1, q1[1:], q0[1:]):
                vlak("snijwerk", [a, b, c, e])

    # Onderkant van de boog: doorgaande randen en verdiepte casementen (F65729, F65731).
    b0 = d-vakken["groef_m"]-.012
    if len(kanten) == 1:
        k = kanten[0]
        q = [st.p(u1, z, 0)]+[p(a, 0, 0) for a in randen]+[st.p(u0, z, 0)]
        q1 = [st.p(u1, z, k*b0)]+[p(a, 0, k*b0) for a in randen]+[st.p(u0, z, k*b0)]
        for a, b, c, e in zip(q, q1, q1[1:], q[1:]):
            B.vlak("snijwerk", [a, b, c, e][::k])
        return
    voet = zc-z
    lengte = pi*r+2*voet
    # Vakken van de dekplaat tot het midden; de tussenruimte volgt uit de lengte van de boog.
    aantal, eerste_vak, vak = vakken["aantal"][roos], vakken["eerste_m"], vakken["lang_m"]
    vrij = lengte/2-vakken["voet_m"]-eerste_vak-(aantal-1)*vak
    tussen = (vrij-vakken["roos_m"])/(aantal-1) if roos else vrij/(aantal-.5)
    half_ = [(vakken["voet_m"], vakken["voet_m"]+eerste_vak)]
    while len(half_) < aantal:
        begin = half_[-1][1]+tussen
        half_.append((begin, begin+vak))
    verdeling = half_+[(lengte-t, lengte-q) for q, t in half_[::-1]]

    knopen = [0]+[voet+r*a for a in randen]+[lengte]

    def exact(s, t, e):
        if s <= voet:
            return st.p(u1+t, z+s, e)
        if s >= lengte-voet:
            return st.p(u0-t, z+lengte-s, e)
        return p((s-voet)/r, t, e)

    def op(s, t, e):
        """Punt op afstand s langs de dagkant, t naar binnen in de steen, e dwars.

        Tussen twee knopen op de rechte lijn, zodat alles sluit op de kraal (anders blijven er kieren).
        """
        for a, b in zip(knopen, knopen[1:]):
            if s <= b+1e-6:
                w = min(1, max(0, (s-a)/(b-a))) if b-a > 1e-6 else 0
                return Vector(exact(a, t, e)).lerp(Vector(exact(b, t, e)), w)

    def strook(s0, s1, t0, t1, e0, e1):
        grens = [s0]+[q for q in knopen if s0+1e-4 < q < s1-1e-4]+[s1]
        for a, b in zip(grens, grens[1:]):
            B.vlak("snijwerk", [op(a, t0, e0), op(a, t1, e1), op(b, t1, e1), op(b, t0, e0)])

    # Elk vak ligt in twee treden: de foto's tonen een dubbele lijn langs alle vier de randen.
    e, trede = vakken["half_m"], vakken["trede_m"]
    treden = [(0, .032)] if B.detail == 1 else [(0, .014), (trede, .032)]
    for a, b in ((-b0, -e), (e, b0)):
        strook(0, lengte, 0, 0, a, b)
    vorig = 0
    for s0, s1 in verdeling+[(lengte, lengte)]:
        strook(vorig, s0, 0, 0, -e, e)
        vorig = s1
    for s0, s1 in verdeling:
        t0 = 0
        for k, (binnen, t1) in enumerate(treden):
            a, b, f = s0+binnen, s1-binnen, e-binnen
            strook(a, b, t0, t1, -f, -f)
            strook(a, b, t1, t0, f, f)
            for q, om in ((a, 1), (b, -1)):
                B.vlak("snijwerk", [op(q, t0, -f), op(q, t0, f), op(q, t1, f), op(q, t1, -f)][::om])
            if k+1 < len(treden):           # de trede zelf, rondom
                n = treden[k+1][0]
                strook(a, b, t1, t1, -f, -e+n)
                strook(a, b, t1, t1, e-n, f)
                strook(a, s0+n, t1, t1, -e+n, e-n)
                strook(s1-n, b, t1, t1, -e+n, e-n)
            else:
                strook(a, b, t1, t1, -f, f)
            t0 = t1


def lijst(B, st, u0, u1, z, d, kanten=(-1, 1)):
    """Waterlijst met een schuine bovenkant naar de pijlers erboven (F65731, F65729)."""
    prof = [(0, 0), (.03, 0), (.045, .03), (.075, .04), (.075, .085), (-.03, .25)]
    for k in kanten:
        for (a, h), (b, i) in zip(prof, prof[1:]):
            B.vlak("steen", [st.p(u0, z+h, k*(d+a)), st.p(u1, z+h, k*(d+a)),
                             st.p(u1, z+i, k*(d+b)), st.p(u0, z+i, k*(d+b))][::k])
        for u, om in ((u0, 1), (u1, -1)):
            B.vlak("steen", [st.p(u, z+h, k*(d+a)) for a, h in prof+[(-.03, 0)]][::om*k])
    if len(kanten) == 2:
        B.vlak("steen", [st.p(u0, z+.25, .03-d), st.p(u0, z+.25, d-.03),
                         st.p(u1, z+.25, d-.03), st.p(u1, z+.25, .03-d)])


def gestreept(B, x, y, z, vakken, r, lagen, n=24):
    """Rond zuiltje van gestapelde banden, baksteen en natuursteen om en om, op de hoogten in vakken.

    lagen = aantal steenlagen in elk baksteenvak. Het verband zelf telt acht lagen op 0,536 m.
    """
    begin = B.merk()
    metsel(B, [(x, y, z+h) for h in vakken], r, ["snijwerk" if k % 2 else "rib" for k in range(len(vakken)-1)], n, 0, "ring")
    n = min(n, 12) if B.detail == 1 else n
    vlakken = iter(v for mat, v in B.v[begin:] if mat == "rib")
    for i, aantal in enumerate(lagen[:len(vakken)//2]):
        du, dv = verspring((x, y, z+vakken[2*i]))
        for v in [next(vlakken) for _ in range(n)]:
            top = max(b for a, b in v.uv)
            v.uv = [(a+du, b/top*aantal/8+dv) for a, b in v.uv]


def bundelvoor(p):
    """Afstand van de zuilas tot de voorkant van de middelste pijler."""
    return p.data["gewelf"]["muraalrib_m"][0]+p.data["gewelf"]["bundel_voor_m"]


def bundel(B, p, x, y, s, dek, zij):
    """Drie gemetselde pijlers op het kapiteeltje: de middelste naar voren tot het begin van de gordel, ernaast twee smallere (F65733)."""
    g = p.data["gewelf"]
    m, diep, schuin = g["midden" if zij else "zij"], .13, g["schuin_m"]
    uit = bundelvoor(p)-diep
    midden, naast = ([dek, *(p.z+h for h in m[naam][1:])] for naam in ("pijler_lagen_m", "zijpijler_lagen_m"))
    einde = p.midtop-g["inzet_m"]-.10 if zij else p.top-1.40
    pijler(B, x+s*diep, s, y, g["pijler_m"], uit, midden, schuin)
    for k in (-1, 1):
        pijler(B, x+s*diep, s, y+k*g["bundel_opzij_m"], g["zijpijler_m"], uit-g["terug_m"][0], [*naast, einde], schuin, (k < 0, k > 0))


def schalk(B, p, x, y, zij, onder):
    """Gestreept zuiltje voor de muur, van de dekplaat of de sluitsteen tot het kapiteeltje."""
    g = p.data["bogen"]
    hart = g["hartzuiltje"] if onder != p.kapiteel else None     # het korte zuiltje op de sluitsteen
    nek = p.z+(hart["kapiteel_m"] if hart else g["kapiteeltje_m"][zij])[0]
    r, rv = g["zuiltje_m"]/2, g["zuiltje_voet_m"][0]/2
    voet = p.z+(hart["voet_m"] if hart else g["zuiltje_voet_m"][1])
    draai(B, x, y, 0, [(onder, rv, "steen"), (voet-.05, rv, "steen"), (voet-.045, rv+.012, "snijwerk"),
                       (voet-.02, rv+.016, "snijwerk"), (voet-.005, rv, "snijwerk"),
                       (voet+.03, r+.004, "snijwerk"), (voet+.05, r, "snijwerk")], 24)
    vakken, lagen = g["zuiltje_vak_m"][zij], g["zuiltje_lagen"]
    if hart:
        vakken, lagen = [hart["voet_m"]+.05, hart["kapiteel_m"][0]-.01], [hart["lagen"]]
    gestreept(B, x, y, p.z, vakken, r, lagen)
    # Tussen de bovenste band en het kapiteeltje een glad stuk natuursteen, tot net in het kapiteeltje.
    draai(B, x, y, 0, [(p.z+vakken[-1], r, "steen"), (nek+.01, r, "steen")], 24)


def arcaden(B, p):
    g, z = p.data["bogen"], p.z
    top_plaat = p.kapiteel
    wanden = p.data["zuilen"]
    zuilen = [p.d+wanden["responds_voor_m"], p.voor, p.na, p.achter-wanden["responds_achter_m"]]
    d, aanzet = g["dikte_m"]/2, g["aanzet_m"]
    boogmaat = {bool(i): (p.z+g["kruin_m"][i], g["ring_m"][i], g["blok_m"][i],
                          (g["blok_graden"][i][0], g["blok_graden"][i][1:])) for i in (0, 1)}
    lijsten = [p.z+h for h in g["lijst_m"]]
    for x in p.assen:
        naar_midden = -1 if x > 0 else 1
        st = Stelsel((x, 0, 0), (1, 0, 0))
        B.kies("zuilen")
        for y in zuilen:
            hoofdzuil(B, p, x, y)
        muurstukken(B, p, x, zuilen, naar_midden)
        B.kies("bogen")
        for i, (l, h) in enumerate(zip(zuilen, zuilen[1:])):
            midden = i == 1
            kruin, ring, blok, blokken = boogmaat[midden]
            scheiboog(B, st, l+aanzet, h-aanzet, l, h, top_plaat, kruin, ring, blok, blokken,
                      lijsten[midden], p.z+g["steen_m"], d, g["vakken"], roos=midden)
            lijst(B, st, l, h, lijsten[midden], d)
            if midden:
                rozet_onder(B, x, (l+h)/2, kruin)
        # De zijmuur van het risaliet heeft dezelfde boog, blind en op de muurzuil (F65729).
        einde, h = -g["wang_m"]-aanzet, zuilen[0]
        kruin, ring, blok, blokken = boogmaat[False]
        scheiboog(B, st, *g["wang_boog_m"], einde, h, top_plaat, kruin, ring, blok, blokken,
                  lijsten[0], p.z+g["steen_m"], d, g["vakken"], (naar_midden,))
        lijst(B, st, einde, h, lijsten[0], d, (naar_midden,))
        hoekpijler(B, p, x, naar_midden)
        for y in zuilen+[p.hart]:
            for zij, s in ((1, naar_midden), (0, -naar_midden)):
                dek = p.z+(g["hartzuiltje"]["kapiteel_m"] if zij and y == p.hart else g["kapiteeltje_m"][zij])[1]
                if op_gaanderij(zuilen, y, zij):
                    continue            # deze bundels staan op de rand van de gaanderij (interieur_gaanderij)
                bundel(B, p, x, y, s, dek, zij)
                if y == p.hart and not zij:
                    # Hier draagt de sluitsteen de bundel zelf, met een dun plaatje onder de middelste pijler (F65731, F65733).
                    half, voor = p.data["gewelf"]["pijler_m"]/2+.025, bundelvoor(p)+.07
                    B.doos("steen", x+s*(d-.05), y-half, p.z+g["sluitsteen_m"][1]-.02, x+s*voor, y+half, dek)
                    continue
                schalk(B, p, x+s*g["zuiltje_hart_m"], y, zij,
                       p.z+g["sluitsteen_m"][1] if y == p.hart else p.kapiteel)
        B.kies("lampen")
        lamp(B, x, p.hart, p.z+g["kruin_m"][1], p.data["lampen"])


def muurstukken(B, p, x, zuilen, naar_midden):
    """De muur tussen de muurzuil en de buitenmuur (959-3210).

    Aan het plein loopt hij door als zijmuur van het risaliet, met tegels en twee banden (F65729).
    Aan het perron laat hij de gaanderij vrij (959-3211).
    """
    g, b = p.data["zuilen"], p.data["bogen"]
    binnen, buiten = g["muurstuk_achter_m"]
    x0, x1 = sorted((x+naar_midden*binnen, x-naar_midden*buiten))
    # Onder de dekplaat houdt de muur vóór de zuil op, met een smalle nek ertussen (959-3210).
    nek, eind = g["muurstuk_nek_m"]
    B.doos("kalk", x0, p.achter-eind, p.z, x1, p.achter+.025, p.kapiteel-.1)
    B.doos("steen", x-nek, zuilen[-1], p.z, x+nek, p.achter-eind+.01, p.kapiteel-.1)
    B.doos("kalk", x0, zuilen[-1], p.kapiteel-.1, x1, p.achter+.025, p.z+g["muurstuk_hoog_m"])
    binnen, buiten = g["muurstuk_voor_m"]
    x0, x1 = sorted((x+naar_midden*binnen, x-naar_midden*buiten))
    # Daarboven staan de doorgang en de open vakken van de gaanderij (interieur_gaanderij).
    B.doos("kalk", x0, p.d-.01, p.z, x1, zuilen[0], p.z+p.data["gaanderij"]["rand_m"][0]-.01)
    # Zijmuur van het risaliet: tot de lijst, in hetzelfde vlak als het muurstuk.
    st = Stelsel((x+naar_midden*binnen, 0, 0), (naar_midden, 0, 0))
    u0, u1 = sorted((st.u.y*-b["wang_m"], st.u.y*zuilen[0]))
    plint, tegel, rand = g["wang_tegel_m"]
    # Vanaf de voorgevel is het muurstuk zelf het vlak: twee vlakken op dezelfde plek worden zwart.
    grens = st.u.y*(p.d-.01)
    B.sdoos(st, "kalk", *sorted((st.u.y*-b["wang_m"], grens)), p.z, p.z+b["lijst_m"][0], -.2, 0)
    for laag, hoog, stof, uit in [(0, plint, "voet", .03), (plint, tegel-rand, "ruitjes", .008), (tegel-rand, tegel, "voet", .04),
                                  *[(*q, "steen", .006) for q in g["wang_banden_m"]]]:
        B.sdoos(st, stof, u0, u1, p.z+laag, p.z+hoog, -.1, uit)


def hoekpijler(B, p, x, naar_midden):
    """Pijler met een glad kapiteel onder het andere eind van de blinde boog (F65729, 959-3210).

    Hij ligt gelijk met de zijmuur van het risaliet, die erachter doorloopt tot de voorgevel. De lijsten van het
    kapiteel gaan om de hoek en stoppen tegen de console onder de voorboog (interieur_gaanderij).
    """
    b, g = p.data["bogen"], p.data["zuilen"]
    st = Stelsel((x, 0, 0), (naar_midden, 0, 0))
    s, d, top = st.u.y, b["dikte_m"]/2, p.kapiteel
    begin, eind = -b["wang_m"], p.data["gaanderij"]["midden"]["rand_m"]-p.data["gaanderij"]["midden"]["terug_m"]
    plint, tegel, rand = g["wang_tegel_m"]

    def blok(stof, y0, y1, z0, z1, uit, diep=0):
        B.sdoos(st, stof, *sorted((s*y0, s*y1)), z0, z1, diep, d+uit)

    blok("steen", begin, begin-b["aanzet_m"], p.z, top, 0)
    for z0, z1, uit in ((p.z, p.z+.33, .05), (p.z+.33, p.z+.47, .025)):
        blok("steen", begin+uit, begin-b["aanzet_m"], z0, z1, uit)
    for laag, hoog, uit in b["hoekpijler_m"]:
        blok("steen", begin+uit, eind+.02, top+laag, top+hoog, uit)
    # De muur erachter, met plint, tegels en de banden die F65729 naast en boven het tochtportaal laat zien.
    achter = begin-b["aanzet_m"]
    blok("kalk", achter+.01, p.v-.02, p.z, top, -.002)
    for laag, hoog, stof, uit in [(0, plint, "voet", .03), (plint, tegel-rand, "ruitjes", .008), (tegel-rand, tegel, "voet", .04),
                                  *[(*q, "steen", .006) for q in g["wang_banden_m"]]]:
        blok(stof, achter-.001, p.v-.02, p.z+laag, p.z+hoog, uit, d-.05)


def rozet_onder(B, x, y, z):
    """Roos onder de middenboog, tussen de ogen van de lampbeugel (F65731, F65729)."""
    draai(B, x, y, z, [(h, r, "snijwerk") for h, r in
          [(-.085, .001), (-.08, .03), (-.055, .052), (-.03, .06), (-.022, .075), (-.022, .125),
           (-.045, .14), (-.05, .16), (-.035, .185), (0, .20)]], 28)


@lru_cache
def _gegevens():
    with Path(__file__).resolve().parents[1].joinpath("interieur.toml").open("rb") as f:
        return tomllib.load(f)


def lampmaten():
    return _gegevens()["lampen"]


def kleuren():
    return _gegevens()["kleur"]


def wiel(B, mat, m, r, half, n=14):
    """Katrolschijf met de as dwars op de boog."""
    voor, achter = ([(m[0]+s*half, m[1]+r*cos(i*2*pi/n), m[2]+r*sin(i*2*pi/n)) for i in range(n)]
                    for s in (1, -1))
    B.vlak(mat, voor)
    B.vlak(mat, achter[::-1])
    for i in range(n):
        B.vlak(mat, [achter[i-1], achter[i], voor[i], voor[i-1]])


def porselein(B, x, y, z):
    """Isolator met een groef voor de draad."""
    draai(B, x, y, z, [(a, w, "room") for a, w in
          [(-.026, 0), (-.026, .024), (-.009, .022), (0, .013), (.009, .022), (.026, .024), (.026, 0)]], 8)


def lamp(B, x, y, z, m):
    """Booglamp onder de middenboog, met katrol en contragewicht, en de haken in de bogen ernaast.

    z = onderkant van de middenboog. Alle hoogten in [lampen] zijn boven de vloer, bij een kruin op
    kruin_m; zo hangt de lamp altijd aan de boog. m = [lampen], omgerekend naar de gebouwde hal.
    """

    def punt(dx, dy, h):
        return x+dx, y+dy, z+h-m["kruin_m"]

    def draaiwerk(mat, reeks, n, dy=0):
        draai(B, x, y+dy, z-m["kruin_m"], [(h, w, mat) for h, w in reeks], n)

    def isolator(dy, h, dx=0):
        porselein(B, x+dx, y+dy, z+h-m["kruin_m"])

    def kabel(punten, dikte=.0045):
        buis(B, "ijzer", vloeiend([Vector(punt(*q)) for q in punten], 2), dikte, 4)

    ophanging(B, m, punt, draaiwerk, isolator, kabel)
    booglamp(B, m, punt, draaiwerk, isolator, kabel)
    dx = m["haak_x_m"]*(1 if x > 0 else -1)
    for dy in m["haak_y_m"]:
        # Op F65729 en F65730 hangt alleen aan de noordkant bij het plein een lamp; de andere haken zijn leeg.
        haak = m["haak_m"]
        B.staaf("ijzer", punt(dx, dy, m["kruin_zij_m"]+.03), punt(dx, dy, haak), .003, 3)
        buis(B, "ijzer", [punt(dx, dy+.021*sin(a*pi/6), haak-.021+.021*cos(a*pi/6)) for a in range(11)], .003, 4)
        if x > 0 and dy < 0:
            petroleumlamp(B, m, x+dx, y+dy, z-m["kruin_m"]+m["petroleum_onder_m"])


def ophanging(B, m, punt, draaiwerk, isolator, kabel):
    """Halve beugel onder de roos, katrollen, hijslijn langs de boog en contragewicht."""
    kruin, half, laag = m["kruin_m"], m["beugel_m"]/2, m["beugel_onder_m"]
    top = kruin-m["boogstraal_m"]+(m["boogstraal_m"]**2-half**2)**.5      # de boog buigt hier al iets weg
    for s in (-1, 1):
        draaiwerk("ijzer", [(top-.060, 0), (top-.055, .028), (top-.032, .036), (top-.016, .072), (top+.02, .076)],
                  12, s*half)
    buis(B, "ijzer", [punt(0, half*cos(i*pi/20), top-.03-(top-.03-laag)*sin(i*pi/20)) for i in range(21)], .019, 6)
    # Schuine stang door de beugel: boven de isolator van de toevoer, onder het blok van de hijslijn.
    arm, h_arm = m["arm_m"]
    blok = m["blok_m"]
    B.staaf("ijzer", punt(0, arm, h_arm), punt(0, 0, laag), .012, 6)
    B.staaf("ijzer", punt(0, 0, laag), punt(0, 0, blok), .014, 6)
    draaiwerk("ijzer", [(laag-.035, .012), (laag-.03, .030), (laag+.03, .030), (laag+.035, .012)], 8)
    wiel(B, "ijzer", punt(0, 0, blok), .045, .014)
    B.staaf("beslag", punt(-.022, 0, blok), punt(.022, 0, blok), .012, 6)
    wiel(B, "ijzer", punt(0, arm, h_arm), .030, .016, 10)
    B.staaf("ijzer", punt(0, arm-.02, h_arm+.03), punt(0, arm+.07, h_arm+.045), .010, 5)
    wiel(B, "ijzer", punt(0, .05, blok-.09), .030, .016, 10)
    B.staaf("ijzer", punt(0, 0, blok), punt(0, .05, blok-.09), .008, 4)
    # Toevoer: twee draden van de isolator naar de boog, aan de perronkant.
    for dx, dy in ((-.05, .96), (.05, 1.02)):
        h = kruin-m["boogstraal_m"]+(m["boogstraal_m"]**2-dy**2)**.5-.03
        kabel([(0, arm, h_arm+.02), (dx/2, (arm+dy)/2, (h_arm+h)/2-.03), (dx, dy, h)], .003)
        isolator(dy, h, dx)
    # Hijslijn: over het blok naar de katrol op de boog en langs de boog omlaag.
    ky, kh = m["zijkatrol_m"]
    gy, gh = m["gewicht_m"]
    wiel(B, "ijzer", punt(0, ky, kh), .052, .016)
    hart = kruin-m["boogstraal_m"]
    lengte = (ky**2+(kh-hart)**2)**.5
    n = ky/lengte, (kh-hart)/lengte                                       # haaks op de boog
    voet = [m["boogstraal_m"]*q for q in n]
    for s in (-1, 1):
        B.staaf("ijzer", punt(s*.022, ky, kh), punt(s*.022, voet[0], hart+voet[1]), .010, 4)
    a, b = ([punt(dx, voet[0]-n[0]*d+s*.036*n[1], hart+voet[1]-n[1]*d-s*.036*n[0])
             for dx, s in ((-.032, -1), (.032, -1), (.032, 1), (-.032, 1))] for d in (-.045, .012))     # tot in het casement
    B.hex("ijzer", a, b)
    B.staaf("ijzer", punt(0, .04, blok+.02), punt(0, ky, kh+.052), .0045, 4)
    B.staaf("ijzer", punt(0, ky+.052, kh), punt(0, gy, gh+.15), .0045, 4)
    draaiwerk("ijzer", [(gh, 0), (gh, .046), (gh+.008, .048), (gh+.115, .061), (gh+.125, .062), (gh+.13, .052),
                        (gh+.135, .010), (gh+.17, .010), (gh+.175, 0)], 14, gy)


def lamplichaam(B, m, punt, draaiwerk, isolator):
    """Melkglazen bol met net, vlakke rand, glimmende bus en dwarsstang met isolatoren (F65729, F65730).

    Dezelfde lamp hangt onder de hoge kap van het perron: zie perron/lampen.py."""
    hart, r = m["bol_hart_m"], m["bol_m"]/2
    rand, h = m["rand_m"]/2, m["rand_hoogte_m"]
    onder, boven, bus = *m["bus_m"], m["bus_dikte_m"]/2
    stang, half = m["stang_m"], m["stang_lengte_m"]/2
    ts = [-1.10+2.20*i/11 for i in range(12)]
    draaiwerk("opaal", [(hart+r*sin(t), r*cos(t)) for t in ts], 24)
    # Het net: acht draden naar elke kant, die elkaar halverwege kruisen.
    for j in range(8):
        for s in (-1, 1):
            draad = [(t, (j+.5)*pi/4+s*(t/1.10)*pi/8) for t in (-1.10+.44*i for i in range(6))]
            buis(B, "ijzer", [punt((r+.004)*cos(t)*cos(a), (r+.004)*cos(t)*sin(a), hart+(r+.004)*sin(t))
                              for t, a in draad], .0018, 3)
    dop = hart-r*sin(1.10)
    draaiwerk("brons", [(dop-.062, 0), (dop-.060, .010), (dop-.042, .014), (dop-.030, .030), (dop-.016, .088),
                        (dop+.004, .096), (dop+.010, .092)], 16)
    kraag = .48*r                                                         # hier raakt de rand het glas
    draaiwerk("brons", [(hart+(r**2-kraag**2)**.5-.004, kraag), (h-.022, kraag+.014), (h-.010, rand-.006),
                        (h-.004, rand), (h+.008, rand), (h+.012, rand-.010), (h+.036, .110), (h+.042, bus+.012),
                        (h+.080, bus+.012), (onder, bus+.002)], 24)
    draaiwerk("staal", [(onder, bus), (boven-.015, bus)], 24)
    draaiwerk("ijzer", [(boven-.015, bus+.004), (boven, bus+.004), (boven+.006, bus-.010), (boven+.012, 0)], 20)
    for s in (-1, 1):
        B.staaf("beslag", punt(0, s*(bus+.010), h+.03), punt(0, s*(bus+.010), onder+.07), .006, 5)
        B.staaf("ijzer", punt(0, s*.014, boven), punt(0, s*.014, stang-.07), .004, 4)
        B.staaf("ijzer", punt(0, s*.012, stang+.06), punt(0, s*.030, m["blok_m"]), .0045, 4)
        isolator(s*half, stang)
    draaiwerk("ijzer", [(stang-.075, 0), (stang-.075, .042), (stang-.060, .034), (stang-.030, .020), (stang+.015, .015),
                        (stang+.025, .021), (stang+.050, .016), (stang+.075, 0)], 10)
    B.staaf("ijzer", punt(0, -half, stang), punt(0, half, stang), .007, 6)


def booglamp(B, m, punt, draaiwerk, isolator, kabel):
    """De lamp met twee kabels met een lus, zodat hij kan zakken: van de ophanging langs de dwarsstang naar de rand."""
    lamplichaam(B, m, punt, draaiwerk, isolator)
    h, stang, half = m["rand_hoogte_m"], m["stang_m"], m["stang_lengte_m"]/2
    arm, h_arm = m["arm_m"]
    laag = m["lus_m"]
    kabel([(0, arm, h_arm), (.05, -.12, stang+.45), (.028, -half, stang), (.02, -.30, h),
           (0, -.33, 4.8), (0, -.39, 4.2), (0, -.385, 3.85), (0, -.30, laag+.13), (0, -.15, laag),
           (0, -.03, laag+.05), (0, .015, laag+.2), (0, -.02, laag+.5), (0, .03, 4.35), (.04, -.03, 4.75),
           (.17, -.12, 5.03), (.215, -.155, 5.25), (.175, -.155, h)])
    kabel([(0, .05, m["blok_m"]-.09), (.02, .14, stang+.16), (.028, half, stang), (.02, .29, h), (.02, .27, 4.95),
           (0, .21, 4.45), (0, .17, 3.95), (0, .15, laag+.18), (0, .08, laag), (0, 0, laag+.07),
           (0, -.05, laag+.3), (0, -.03, 4.2), (0, -.02, 4.6), (-.04, -.02, 4.82), (-.11, -.07, 5.0),
           (-.21, -.14, 5.14), (-.23, -.155, 5.30), (-.175, -.155, h)])


def petroleumlamp(B, m, x, y, z):
    """Vaasvormig reservoir, brander met pitknop, lampenglas en vlakke rookschijf (F65729, F65730)."""
    def deel(mat, reeks, n):
        draai(B, x, y, z, [(h, w, mat) for h, w in reeks], n)

    def q(dx, dy, h):
        return x+dx, y+dy, z+h

    schijf = m["petroleum_schijf_m"]/2
    deel("ijzer", [(0, 0), (0, .057), (.010, .062), (.035, .056), (.060, .049), (.070, .050), (.183, .077),
                   (.190, .083), (.212, .084), (.220, .078)], 20)
    deel("staal", [(.215, .078), (.240, .072), (.265, .055), (.282, .036)], 20)
    deel("brons", [(.282, .034), (.292, .038), (.305, .031), (.316, .038), (.345, .037), (.352, .026)], 14)
    deel("portaalglas", [(.345, .027), (.370, .036), (.400, .036), (.430, .026), (.460, .0245), (.600, .0245)], 14)
    deel("staal", [(.553, .040), (.553, schijf), (.559, schijf), (.563, .052), (.585, .050), (.585, .042),
                   (.553, .040)], 28)
    B.staaf("brons", q(0, .02, .290), q(0, .078, .290), .0045, 6)
    B.staaf("brons", q(0, .070, .290), q(0, .079, .290), .011, 8)
    for s in (-1, 1):
        buis(B, "ijzer", [q(s*.083, 0, .205), q(s*.066, 0, .40), q(s*.050, 0, .56), q(s*.020, 0, .76),
                          q(0, 0, .845)], .0042, 4)
