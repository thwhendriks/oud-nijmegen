"""Voorbogen onder de gaanderijen (B1.1 en B1.3): consoles, bogen op rechte benen, baksteenlijsten en gewelfjes.

Gebruikt door wandpijlers() in interieur_inrichting.py en voorbogen() in interieur_gaanderij.py. De maten staan in
[wandpijlers.plein.voorboog], [wandpijlers.perron.voorboog] en [wandpijlers.plein.console] van interieur.toml.
In een Stelsel loopt u langs de wand en d van de wand de hal in. Detail 1 is de lichte uitvoering voor het web.
"""
from math import asin, cos, pi, sin, sqrt
from mathutils import Vector
from .interieur_detail import VOEGVRIJ, Steenlaag, verspring

OP = Vector((0, 0, 1))


def naar(B, mat, pts, kant):
    """Vlak met de voorkant naar kant gericht."""
    pts = [Vector(q) for q in pts]
    n = sum(((a-pts[0]).cross(b-pts[0]) for a, b in zip(pts[1:], pts[2:])), Vector((0, 0, 0)))
    B.v.append((mat, pts if n.dot(kant) >= 0 else pts[::-1]))


def baksteen(B, pts, kant, lang=None, lagen=1):
    """Vierhoek van baksteen (onder, onder, boven, boven) op de schaal van het verband op de ribben; zonder lang is hij voegvrij."""
    v = Steenlaag([Vector(q) for q in pts])
    du, dv = verspring(sum(v, Vector())/len(v))
    u0, u1 = (q+du for q in lang or VOEGVRIJ)
    v.uv = [(u0, dv+.012), (u1, dv+.012), (u1, dv+.125*lagen-.015), (u0, dv+.125*lagen-.015)]
    if (v[1]-v[0]).cross(v[2]-v[0]).dot(kant) < 0:
        uv = v.uv[::-1]
        v = Steenlaag(v[::-1])
        v.uv = uv
    B.v.append(("rib", v))


def bloklijst(B, st, u, s, d0, d1, laag, hoog, m, vakjes=True):
    """Uitstekende baksteenlijst op een zijvlak u, naar kant s, van d0 tot d1, met een rij gepleisterde vakjes (F65733)."""
    uit, steek, breed, onder, boven = m
    d0, d1 = sorted((d0, d1))
    opzij, h0, h1 = st.u*s, laag+onder*(hoog-laag), laag+boven*(hoog-laag)

    def p(t, h, d):
        return st.p(u+s*t, h, d)

    def voorkant(a, b, l, h, lagen=1):
        baksteen(B, [p(uit, l, a), p(uit, l, b), p(uit, h, b), p(uit, h, a)], opzij, (a/.736, b/.736), lagen)

    baksteen(B, [p(0, hoog, d0), p(0, hoog, d1), p(uit, hoog, d1), p(uit, hoog, d0)], OP)
    baksteen(B, [p(0, laag, d0), p(0, laag, d1), p(uit, laag, d1), p(uit, laag, d0)], -OP)
    for d, k in ((d0, -1), (d1, 1)):
        baksteen(B, [p(0, laag, d), p(uit, laag, d), p(uit, hoog, d), p(0, hoog, d)], st.n*k)
    if not vakjes:
        voorkant(d0, d1, laag, hoog, 2)
        return
    voorkant(d0, d1, h1, hoog)
    voorkant(d0, d1, laag, h0)
    n = max(1, round((d1-d0)/steek))
    t = (d1-d0)/n
    diep, eind = .006 if B.detail > 1 else uit, d0
    for i in range(n):
        a, b = d0+(i+.5)*t-breed/2, d0+(i+.5)*t+breed/2
        baksteen(B, [p(uit, h0, eind), p(uit, h0, a), p(uit, h1, a), p(uit, h1, eind)], opzij)
        naar(B, "kalk", [p(diep, h0, a), p(diep, h0, b), p(diep, h1, b), p(diep, h1, a)], opzij)
        if B.detail > 1:
            for d, k in ((a, 1), (b, -1)):
                baksteen(B, [p(diep, h0, d), p(uit, h0, d), p(uit, h1, d), p(diep, h1, d)], st.n*k)
            for h, k in ((h0, 1), (h1, -1)):
                baksteen(B, [p(diep, h, a), p(diep, h, b), p(uit, h, b), p(uit, h, a)], OP*k)
        eind = b
    baksteen(B, [p(uit, h0, eind), p(uit, h0, d1), p(uit, h1, d1), p(uit, h1, eind)], opzij)


# ---------------------------------------------------------------- consoles

def console(B, st, u, b, z, stam, eind, maten):
    """Kraagstuk aan het perron: een voluut onder de voorboog en een halve geribde knop tegen de stam (F65731)."""
    hart, straal, boven, laag, knop = maten
    v = eind-straal
    pad = [(stam, hart-straal-.1), (stam+(v-stam)*.55, hart-straal-.1),
           (stam+(v-stam)*.62, hart-straal-.03)]
    pad += [(v+straal*sin(pi*k/8), hart-straal*cos(pi*k/8)) for k in range(6)]
    pad += [(v+straal*.93, hart+straal*.38), (eind-.09, hart+straal*.92), (eind-.09, hart+straal*1.15),
            (eind-.01, hart+straal*1.4), (eind-.01, boven), (stam, boven)]
    zij = [[st.p(u+s*b/2, z+h, d) for d, h in pad] for s in (-1, 1)]
    B.vlak("steen", zij[0])
    B.vlak("steen", zij[1][::-1])
    for i in range(len(pad)):
        j = (i+1) % len(pad)
        B.vlak("steen", [zij[0][i], zij[1][i], zij[1][j], zij[0][j]])
    for s in (-1, 1):
        # Twee treden in de zijkant geven de windingen van de voluut.
        for w, dik, n in ((.72, .014, 10), (.3, .03, 6)):
            krans = [(straal*w*cos(2*pi*k/n), straal*w*sin(2*pi*k/n)) for k in range(n)]
            voor = [st.p(u+s*(b/2+dik), z+hart+y, v+x) for x, y in krans]
            rug = [st.p(u+s*b/2, z+hart+y, v+x) for x, y in krans]
            B.vlak("steen", voor[::-s])
            for i in range(n):
                j = (i+1) % n
                B.vlak("steen", [rug[i], rug[j], voor[j], voor[i]][::-s])
    B.sdoos(st, "steen", u-b/2-.03, u+b/2+.03, z+boven-.05, z+boven, stam-.02, eind+.02, rug=True)
    # De knop steekt half uit de stam: bolletje, taille, geribde knop en hals.
    h = (knop-laag)/.45
    profiel = [(0, .02), (.055, .063), (.105, .048), (.21, .135), (.30, .16), (.385, .125), (.45, .135)]
    for (x, p), (y, q) in zip(profiel, profiel[1:]):
        for k in range(6):
            a, e = pi*k/6, pi*(k+1)/6
            B.vlak("steen", [st.p(u+w*cos(g), z+laag+v*h, stam+w*sin(g)) for g, w, v in ((e, p, x), (a, p, x), (a, q, y), (e, q, y))])


def rol(B, st, u, half, hart, d, straal, top):
    """Rol van een voluut om de as (hoogte hart, diepte d), van onderen tot tegen het blok erboven, met een bies en een spiraal opzij."""
    fijn = B.detail > 1
    n = 16 if fijn else 7
    maat = min(1, straal/.215)                    # bies, spiraal en oog krimpen mee met een kleine rol
    eind = asin((top-hart)/straal) if top-hart < straal else pi/2
    hoeken = [-pi/2+(eind+pi/2)*i/n for i in range(n+1)]
    bies = [(-half, 0), (-half+.03*maat, 0), (-half+.045*maat, -.012*maat), (half-.045*maat, -.012*maat), (half-.03*maat, 0), (half, 0)] if fijn else [(-half, 0), (half, 0)]
    for a, b in zip(hoeken, hoeken[1:]):
        def punt(g, x, r):
            return st.p(u+x, hart+(straal+r)*sin(g), d+(straal+r)*cos(g))
        for (x, r), (y, w) in zip(bies, bies[1:]):
            naar(B, "steen", [punt(a, x, r), punt(a, y, w), punt(b, y, w), punt(b, x, r)], st.n*cos((a+b)/2)+OP*sin((a+b)/2))
        for s in (-1, 1):
            naar(B, "steen", [st.p(u+s*half, hart, d), punt(a, s*half, 0), punt(b, s*half, 0)], st.u*s)
    for s in (-1, 1):
        naar(B, "steen", [st.p(u+s*half, hart, d), punt(eind, s*half, 0), st.p(u+s*half, top, d)], st.u*s)
        # De spiraal ligt op het zijvlak en wordt naar het oog toe smaller.
        n, winding, dik = (40, 1.9, .013) if fijn else (12, 1.25, .013)
        lijn = []
        for i in range(n+1):
            t = i/n
            a, r, w = eind-2*pi*winding*t, (straal-.018*maat)*(1-t)**.85+.035*maat*t, (.017*(1-t)+.009*t)*maat
            lijn.append([(d+(r+e)*cos(a), hart+(r+e)*sin(a)) for e in (w, -w)])
        for i, ((a, b), (c, e)) in enumerate(zip(lijn, lijn[1:])):
            naar(B, "steen", [st.p(u+s*(half+dik), h, x) for x, h in (a, b, e, c)], st.u*s)
            for p0, p1, k in ((a, c, 1), (b, e, -1)):
                buiten = (st.n*((p0[0]+p1[0])/2-d)+OP*((p0[1]+p1[1])/2-hart))*k
                naar(B, "steen", [st.p(u+s*half, p0[1], p0[0]), st.p(u+s*half, p1[1], p1[0]),
                                  st.p(u+s*(half+dik), p1[1], p1[0]), st.p(u+s*(half+dik), p0[1], p0[0])], buiten)
        n = 12 if fijn else 6
        oog = [(d+.038*maat*cos(2*pi*i/n), hart+.038*maat*sin(2*pi*i/n)) for i in range(n)]
        naar(B, "steen", [st.p(u+s*(half+dik+.006), h, x) for x, h in oog], st.u*s)
        for (x, h), (y, k) in zip(oog, oog[1:]+oog[:1]):
            naar(B, "steen", [st.p(u+s*half, h, x), st.p(u+s*half, k, y), st.p(u+s*(half+dik+.006), k, y), st.p(u+s*(half+dik+.006), h, x)],
                 st.n*((x+y)/2-d)+OP*((h+k)/2-hart))


def muurconsole(B, st, y, top, m):
    """Console aan de zijmuur van het risaliet, waar de voorboog op rust: dekplaat, blok, voluut, geribd blok en een staart (F65729).

    Hoogten in de maten zijn gerekend vanaf de bovenkant van het kapiteel ernaast; d loopt van de muur de hal in.
    """
    u, blokken = st.u.y*y, m["blokken_m"]
    for onder, boven, uit, half in blokken:
        B.sdoos(st, "steen", u-half, u+half, top+onder, top+boven, -.01, uit, rug=True)
    hart, straal, diep = m["voluut_m"]
    half = blokken[-2][3]
    B.sdoos(st, "steen", u-half, u+half, top+hart-straal, top+blokken[-2][0], -.01, diep, rug=True)
    rol(B, st, u, half, top+hart, diep, straal, top+blokken[-2][0])
    onder, boven, uit, half = blokken[-1]
    if B.detail > 1:
        # Staande ribben op het voorvlak van het onderste blok.
        n, stap = m["ribben"], 2*half/m["ribben"]
        for i in range(n):
            a = u-half+(i+.5)*stap
            lijn = [(a+.36*stap*sin(pi*(k/6-.5)), uit+.018*cos(pi*(k/6-.5))) for k in range(7)]
            for (x, d), (w, e) in zip(lijn, lijn[1:]):
                naar(B, "steen", [st.p(x, top+onder+.02, d), st.p(w, top+onder+.02, e), st.p(w, top+boven, e), st.p(x, top+boven, d)],
                     st.n+st.u*((x+w)/2-a)/stap)
            naar(B, "steen", [st.p(x, top+onder+.02, d) for x, d in lijn], -OP)
    # De staart loopt in een holle lijn terug naar de muur.
    n, eind = 6 if B.detail > 1 else 3, m["staart_m"]
    pad = [(onder+(eind-onder)*i/n, 1-sin(pi/2*i/n)) for i in range(n+1)]
    for (h, r), (l, w) in zip(pad, pad[1:]):
        hoek = [[st.p(u+s*half*(.35+.65*q), top+k, d) for s, d in ((-1, 0), (-1, uit*q), (1, uit*q), (1, 0))] for k, q in ((h, r), (l, w))]
        for i, kant in enumerate((-st.u, st.n, st.u)):
            naar(B, "steen", [hoek[0][i], hoek[0][i+1], hoek[1][i+1], hoek[1][i]], kant-OP*.1)


def voluutconsole(B, st, u, z, stam, voor, m):
    """Console aan het plein (F65729, F33161): hol met drie cannelures, twee blokken, voluut, twee treden en een meloenknop.

    Dieptes in de maten zijn gerekend vanaf het voorvlak van de voorboog.
    """
    if B.detail > 1 and B.rijk:
        # #324 · één gedeelde mal. Neem de plaats uit de aanroep van wandpijlers
        # of voorbogen. De perronconsole en de consoles van de zijmuur zijn andere stenen.
        from mathutils import Matrix
        from .beelden import wandconsole06
        naam = "voluutconsole06"
        if naam not in B.vormen:
            punten, vlakken = wandconsole06.vorm()
            B.vormen[naam] = [("steen", [Vector(punten[i]) for i in vlak]) for vlak in vlakken]
        oorsprong = st.p(u, z, voor)
        laag = m["knop_profiel_m"][-1][0]
        hoog = m["hol_m"][0]
        # Midden bij het portaal is de sprong kleiner. Houd de voorzijde
        # én de aansluiting op de stam vast. De bovenzijde valt 6 mm in de boog.
        maat = Matrix.Diagonal((m["breed_m"]/.31, (voor-stam)/.6378, (hoog-laag)/1.30, 1))
        draai = Matrix((-st.u, st.n, OP)).transposed().to_4x4()
        matrix = Matrix.Translation(oorsprong+OP*laag) @ draai @ maat @ Matrix.Translation((0, 0, -3.16))
        groep = "gaanderij" if B.v is B.delen.get("gaanderij") else "betimmering"
        sleutel = f"{groep}.{naam}_{round(oorsprong.x*1000):+d}"
        B.plaats(sleutel, naam, matrix)

        def duid(objs):
            # Houd de vrije invulling apart van het bewijs voor de hele gaanderij.
            objs[sleutel]["betrouwbaarheid"] = "C"

        B.na_objecten.append(duid)
        return
    fijn, half = B.detail > 1, m["breed_m"]/2
    boven, onder, terug = m["hol_m"]
    n, q = (6, 6) if fijn else (3, 2)

    def hol(k, x):
        """Punt op het hol: k van boven (0) naar onder (1), x dwars over de breedte in stukken van een cannelure."""
        i, t = int(min(x, 2.9999)), x-int(min(x, 2.9999))
        a = pi/2*k
        d, h = voor-terug*sin(a), boven-(boven-onder)*(1-cos(a))
        groef = .028*sin(pi*min(max((t-.08)/.84, 0), 1))**.7*sin(pi*min(1, .15+k*1.2)) if x < 3 else 0
        return st.p(u-half+(i+t)*2*half/3, z+h+groef*.6, d-groef)

    dwars = [i+t for i in range(3) for t in ([0, .08]+[.08+.84*j/q for j in range(1, q)]+[.92])]+[3]
    for i in range(n):
        for a, b in zip(dwars, dwars[1:]):
            naar(B, "steen", [hol(i/n, a), hol(i/n, b), hol((i+1)/n, b), hol((i+1)/n, a)], st.n-OP)
        for s in (-1, 1):
            a, b = hol(i/n, 0 if s < 0 else 3), hol((i+1)/n, 0 if s < 0 else 3)
            naar(B, "steen", [(*st.p(u+s*half, 0, stam-.01).xy, a.z), a, b, (*st.p(u+s*half, 0, stam-.01).xy, b.z)], st.u*s)
    # Voeg, twee blokken en twee treden.
    h = onder
    for laag, hoog, d in m["blokken_m"]:
        if h-hoog > .001:
            B.sdoos(st, "voet", u-half+.01, u+half-.01, z+hoog-.005, z+h+.005, stam-.01, voor-d-.02)
        B.sdoos(st, "steen", u-half, u+half, z+laag, z+hoog, stam-.01, voor-d, rug=True)
        h = laag
    hart, d, straal = m["voluut_m"]
    d = voor-d
    top = h
    B.sdoos(st, "steen", u-half, u+half, z+hart-straal, z+top, stam-.01, d, rug=True)
    for laag, hoog, e in m["treden_m"]:
        B.sdoos(st, "steen", u-half, u+half, z+laag, z+hoog, stam-.01, voor-e, rug=True)
    rol(B, st, u, half, z+hart, d, straal, z+top)
    # De knop: een meloen met ribben, een hals en een punt. Wat in de stam valt, vervalt.
    e, ribben, profiel = m["knop_m"], m["knop_ribben"], m["knop_profiel_m"]
    e, k = voor-e, 4 if fijn else 2
    if not fijn:
        profiel = [q for i, q in enumerate(profiel) if i % 2 == 0 or i == len(profiel)-1]

    def bol(h, r, i):
        diep = .13*min(1, max(0, (r-.055)/.05))
        w = r*(1-diep+diep*abs(sin(pi*i/k))**.6)
        return st.p(u+w*cos(2*pi*i/k/ribben), z+h, e+w*sin(2*pi*i/k/ribben))

    as_ = st.p(u, 0, e)
    for (h, r), (l, w) in zip(profiel, profiel[1:]):
        for i in range(k*ribben):
            pts = [bol(h, r, i), bol(h, r, i+1), bol(l, w, i+1), bol(l, w, i)]
            if max((q-st.o).dot(st.n) for q in pts) < stam-.002:
                continue
            midden = sum(pts, Vector((0, 0, 0)))/4
            kant = Vector((midden.x-as_.x, midden.y-as_.y, 0)).normalized()*max(h-l, .001)+OP*(w-r)
            naar(B, "steen", pts if w > .001 else pts[:3], kant)


# ---------------------------------------------------------------- bogen

def hoekrol(v, fijn):
    """Profiel van de hoek tussen voorvlak en dagkant: groef, rol, groef. (t van de hoek de steen in, d voor het voorvlak.)"""
    breed, diep = v["rol_m"][:2]
    g, n = .012, 5 if fijn else 2
    a, b = breed-g, diep-g
    rol = [(a*(1-sin(pi/2*i/n)), -b*(1-cos(pi/2*i/n))) for i in range(n+1)]
    return [(breed+g, 0), (breed, -g), *rol, (g, -diep), (0, -diep-g)]


def voorboog(B, st, l, r, grens, voeten, z, voor, boven, v):
    """Vlak boogsegment op rechte benen, met een rol langs de hoek en vijf uitstekende blokken (F65731, F65729, F33161)."""
    fijn = B.detail > 1
    (aanzet, kruin), band = (z+h for h in v["boog_m"]), v["band_m"]
    hart, half, hoog, rug = (l+r)/2, (r-l)/2, kruin-aanzet, voor-v["diep_m"]
    straal = (half*half+hoog*hoog)/2/hoog
    onder = kruin-straal
    profiel = hoekrol(v, fijn)
    rand, begin, stop = profiel[0][0], z+v["rol_m"][2], .07

    def hoogte(x, t):
        return min(onder+sqrt(max(0, (straal+t)**2-(x-hart)**2)), boven)

    # Punten langs de hoek; schuif() verplaatst ze de steen in, op de knik in verstek.
    n = 24 if fijn else 12
    halfhoek = asin(min(1, half/straal))
    xs = [hart+straal*sin(halfhoek*(2*i/n-1)) for i in range(n+1)]

    def schuif(x, h, t):
        if h < aanzet-1e-4 or abs(abs(x-hart)-half) < 1e-6:
            x += -t if x < hart else t
            return x, h if h < aanzet-1e-4 else onder+sqrt(max(0, (straal+t)**2-(x-hart)**2))
        return x+(x-hart)/straal*t, h+(h-onder)/straal*t

    pad = [(l, begin), (l, aanzet), *((x, hoogte(x, 0)) for x in xs[1:-1]), (r, aanzet), (r, begin)]
    for (x, o), (y, q) in zip(pad, pad[1:]):
        # Van de hoek de steen in: langs de straal, bij een been opzij.
        mx, mh = (x+y)/2-hart, (o+q)/2-onder
        steen_in = st.u*(-1 if x < hart else 1) if min(o, q) < aanzet-1e-4 else (st.u*mx+OP*mh).normalized()
        for (t0, d0), (t1, d1) in zip(profiel, profiel[1:]):
            naar(B, "steen", [st.p(*schuif(x, o, t0), voor+d0), st.p(*schuif(x, o, t1), voor+d1),
                              st.p(*schuif(y, q, t1), voor+d1), st.p(*schuif(y, q, t0), voor+d0)], steen_in*(d1-d0)-st.n*(t1-t0))
        naar(B, "steen", [st.p(x, o, rug), st.p(x, o, voor+profiel[-1][1]), st.p(y, q, voor+profiel[-1][1]), st.p(y, q, rug)], -steen_in)
    a, b = grens
    for x, voet, s, g in ((l, voeten[0], -1, a), (r, voeten[1], 1, b)):
        # Onder de rol een scherpe hoek; de rol eindigt er met een schuine stop op.
        hoek = st.p(x, begin-stop, voor)
        lijn = [st.p(x+s*t, begin, voor+d) for t, d in profiel]
        for p, q in zip(lijn, lijn[1:]):
            naar(B, "steen", [hoek, p, q], st.n-st.u*s+OP*.5)
        naar(B, "steen", [st.p(x, voet, voor), st.p(x+s*rand, voet, voor), st.p(x+s*rand, begin, voor), hoek], st.n)
        naar(B, "steen", [st.p(x, voet, voor), hoek, lijn[-1], st.p(x, begin, rug), st.p(x, voet, rug)], -st.u*s)
        # Het been naast de rol, met de onderkant en de achterkant.
        if abs(g-x) > rand:
            naar(B, "steen", [st.p(x+s*rand, voet, voor), st.p(g, voet, voor), st.p(g, hoogte(g, band), voor),
                              st.p(x+s*rand, hoogte(x+s*rand, band), voor)], st.n)
            naar(B, "kalk", [st.p(g, hoogte(g, band), voor), st.p(x+s*rand, hoogte(x+s*rand, band), voor),
                             st.p(x+s*rand, boven, voor), st.p(g, boven, voor)], st.n)
        naar(B, "steen", [st.p(x, voet, rug), st.p(g, voet, rug), st.p(g, voet, voor), st.p(x, voet, voor)], -OP)
        naar(B, "steen", [st.p(x, voet, rug), st.p(g, voet, rug), st.p(g, hoogte(g, band), rug), st.p(x, hoogte(x, band), rug)], -st.n)
    # De band boven de rol en daarboven pleister tot de rand van de gaanderij.
    voorlijn = [schuif(x, h, rand) for x, h in pad[1:-1]]
    voorlijn = [(min(max(x, a), b), h) for x, h in voorlijn]
    for (x, o), (y, q) in zip(voorlijn, voorlijn[1:]):
        if y-x > 1e-5:
            t, w = hoogte(x, band), hoogte(y, band)
            naar(B, "steen", [st.p(x, o, voor), st.p(y, q, voor), st.p(y, w, voor), st.p(x, t, voor)], st.n)
            naar(B, "kalk", [st.p(x, t, voor), st.p(y, w, voor), st.p(y, boven, voor), st.p(x, boven, voor)], st.n)
    for (x, o), (y, q) in zip(pad[1:-1], pad[2:-1]):
        naar(B, "steen", [st.p(x, o, rug), st.p(y, q, rug), st.p(y, min(q+.12, boven), rug), st.p(x, min(o+.12, boven), rug)], -st.n)
    for g in v["blokken"]:
        g, w = pi/2-g*pi/180, .13/(straal+band)

        def punt(a, t, d):
            return st.p(hart+(straal+t)*cos(a), onder+(straal+t)*sin(a), d)
        vorm = [(g+w, rand+.004), (g-w, rand+.004), (g-w, v["blok_m"]), (g+w, v["blok_m"])]
        B.hex("steen", [punt(a, t, voor) for a, t in vorm], [punt(a, t, voor+.012) for a, t in vorm], rug=False)


def gewelfje(B, st, l, r, hl, hr, kruin, diep):
    """Tongewelfje tussen wand en voorboog, van lijst tot lijst; die kunnen links en rechts op een andere hoogte liggen."""
    n = 24 if B.detail > 1 else 12
    pad = []
    for i in range(n+1):
        c, t = cos(pi*i/n), hr if i < n/2 else hl
        pad.append(((l+r)/2+(r-l)/2*c, t+(kruin-t)*sin(pi*i/n)))
    midden = st.p((l+r)/2, min(hl, hr), diep/2)
    for p, q in zip(pad, pad[1:]):
        naar(B, "kalk", [st.p(*p, 0), st.p(*p, diep), st.p(*q, diep), st.p(*q, 0)], midden-st.p((p[0]+q[0])/2, (p[1]+q[1])/2, diep/2))


def schot(B, st, u, half, stam, diep, z, v, lijst):
    """Muurtje van de pijler naar de voorboog: natuursteen, een vak pleister en aan beide kanten een lijst met vakjes."""
    laag, hoog = (z+h for h in v["lijst_m"])
    B.sdoos(st, "steen", u-half, u+half, z+v["voet_m"]-.01, z+v["schotsteen_m"], 0, diep)
    B.sdoos(st, "kalk", u-half, u+half, z+v["schotsteen_m"], hoog, 0, diep)
    for s in (-1, 1):
        bloklijst(B, st, u+s*half, s, stam-.01, diep, laag, hoog, lijst)


def bogenrij(B, p, st, lengte, v, lijst, dragers, half, voor, boven, muurzuil):
    """Alle voorbogen langs een stuk wand. dragers = (hart, uitsprong van de stam); muurzuil = vlakken naar midden- en zijbeuk."""
    z, as_ = p.z, p.assen[1]
    diep, voet = voor-v["diep_m"], z+v["voet_m"]
    muurlaag, muurhoog = (z+h for h in v["lijst_muur_m"])
    pijlerhoog = z+v["lijst_m"][1]
    dragers = sorted(dragers)

    def soort(u):
        if abs(abs(st.p(u, 0).x)-as_) < .01:
            return "zuil"
        return "hoek" if min(u, lengte-u) < .01 else "pijler"

    for (a, stam_a), (b, stam_b) in zip(dragers, dragers[1:]):
        zij = abs(st.p((a+b)/2, 0).x) > as_
        rand = []
        for u, s in ((a, 1), (b, -1)):
            wat = soort(u)
            if wat == "pijler":
                rand.append((u+s*v["been_m"], u, u+s*(half-.01), voet, pijlerhoog))
            elif wat == "zuil":
                been, buiten = v["muurzuil_m"][0 if zij else 1]
                vlak = abs(muurzuil[1 if zij else 0]-as_)
                rand.append((u+s*been, u+s*buiten, u+s*(vlak-.015), p.kapiteel-.03, muurhoog))
                # Tussen de scheiboog en het been: pleister.
                c, d = sorted((u+s*.25, u+s*buiten))
                B.vlak("kalk", [st.p(c, voet, voor), st.p(d, voet, voor), st.p(d, boven, voor), st.p(c, boven, voor)])
                bloklijst(B, st, u+s*vlak, s, 0, diep, muurlaag, muurhoog, lijst, vakjes=False)
            else:
                # In de hoek met de kopwand draagt een vlakke kraagsteen de boog (C).
                rand.append((u+s*.06, u, u+s*.055, voet, muurhoog))
                B.sdoos(st, "steen", u, u+s*.1, voet-.32, voet, 0, voor, rug=True)
                B.sdoos(st, "kalk", u, u+s*.07, voet, muurhoog, 0, diep)
                bloklijst(B, st, u+s*.07, s, 0, diep, muurlaag, muurhoog, lijst, vakjes=False)
        (l, g0, e0, v0, h0), (r, g1, e1, v1, h1) = rand
        voorboog(B, st, l, r, (g0, g1), (v0, v1), z, voor, boven, v)
        gewelfje(B, st, e0, e1, h0, h1, z+v["boog_m"][1]+.05, diep)
    for u, stam in dragers:
        if soort(u) == "pijler":
            schot(B, st, u, half, stam, diep, z, v, lijst)
