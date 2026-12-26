"""De dubbele deuren aan het plein (A1.4): losse bladen die om hun scharnieren draaien, de stenen omlijsting en het houten kozijn, en de
borden GEEN TOEGANG van 1935 (GN11218).

Elk blad is een eigen object met de oorsprong op de scharnieren, op vloerhoogte: draaien om de Z-as is de deur openen. De stand staat per
deur in gebouw.toml ([[bouwdeel.onder_luifel.deur]], stand_graden: 0 is dicht, 90 haaks op de gevel naar buiten).

Maten van het blad: r van de scharnierkant naar de vrije kant, n van de buitenkant (0) naar de binnenkant (dik), z vanaf de vloer.
"""
import math

from mathutils import Matrix, Vector

from .geo import Bouwer, Stelsel, fijn

STEEN, HOUT, KOZIJN, STAAL, KOPER = "natuursteen", "deur", "kozijn", "gietijzer", "uurkoper"
WIT, ZWART = "paal_wit", "roet"
BINNEN = {HOUT: HOUT, KOPER: "messing", STAAL: "ijzer", "glas": "uurglas"}      # dezelfde stoffen in de hal
LAK, WEBLAK = .001, .002                        # zo ver liggen de letters voor de plaat; in de browser verder, anders flikkeren ze van een afstand


# ---------------------------------------------------------------- hulp

def inzet(poly, e):
    """Een veelhoek (tegen de klok in) met alle zijden e naar binnen geschoven."""
    n, uit = len(poly), []
    for i in range(n):
        (ax, ay), (bx, by), (cx, cy) = poly[i - 1], poly[i], poly[(i + 1) % n]
        l1, l2 = math.hypot(bx - ax, by - ay), math.hypot(cx - bx, cy - by)
        n1, n2 = ((ay - by) / l1, (bx - ax) / l1), ((by - cy) / l2, (cx - bx) / l2)
        k = e / (1 + n1[0] * n2[0] + n1[1] * n2[1])
        uit.append((bx + k * (n1[0] + n2[0]), by + k * (n1[1] + n2[1])))
    return uit


def _richt(B, mat, punten, naar):
    """Een vlak met de voorkant naar de richting `naar`."""
    punten = [Vector(p) for p in punten]
    n = sum(((a - punten[0]).cross(b - punten[0]) for a, b in zip(punten[1:], punten[2:])), Vector())
    B.vlak(mat, punten if n.dot(Vector(naar)) >= 0 else punten[::-1])


def contour(half, hoogte, hoek, z0=0.0):
    """De deuropening met afgeschuinde bovenhoeken: open lijn van linksonder over de latei naar rechtsonder."""
    cx, cz = hoek
    return [(-half, z0), (-half, z0 + hoogte - cz), (-half + cx, z0 + hoogte), (half - cx, z0 + hoogte), (half, z0 + hoogte - cz), (half, z0)]


def _wijder(lijn, e):
    """Een contour met alle zijden e naar buiten; de voeten blijven op de vloer."""
    p = inzet(lijn[::-1], -e)[::-1]
    p[0], p[-1] = (p[0][0], lijn[0][1]), (p[-1][0], lijn[-1][1])
    return p


def deurmaten(m, soort):
    """De maten onder de luifel voor deze soort opening: wat onder `soort` staat gaat voor."""
    return {**m, **m.get("soort", {}).get(soort, {})}


def deur_van(m, x):
    """De deur op as x uit gebouw.toml (naam, stand van de bladen, borden)."""
    return min(m["deur"], key=lambda d: abs(d["x_m"] - x))


# ---------------------------------------------------------------- letters

def _streek(pad, dik, dicht=False):
    """Vierhoeken van een lijn met dikte `dik`, met verstek in de knikken."""
    n = len(pad)

    def normaal(a, b):
        k = math.hypot(b[0] - a[0], b[1] - a[1])
        return (a[1] - b[1]) / k, (b[0] - a[0]) / k

    paren = []
    for i in range(n):
        voor = normaal(pad[i - 1], pad[i]) if i or dicht else None
        na = normaal(pad[i], pad[(i + 1) % n]) if i < n - 1 or dicht else None
        voor, na = voor or na, na or voor
        k = dik / 2 / (1 + voor[0] * na[0] + voor[1] * na[1])
        q = (k * (voor[0] + na[0]), k * (voor[1] + na[1]))
        paren.append(((pad[i][0] + q[0], pad[i][1] + q[1]), (pad[i][0] - q[0], pad[i][1] - q[1])))
    return [[paren[i][1], paren[(i + 1) % n][1], paren[(i + 1) % n][0], paren[i][0]] for i in range(n if dicht else n - 1)]


def _letter(c, w, t, bochten=3):
    """Smalle schreefloze letter van hoogte 1, zoals op de borden van GN11218: ronde hoeken aan G en O, de A met een platte kop."""
    h, k = t / 2, .13
    a, b, e = h, w - h, k - t / 2

    def bocht(x, y, van):
        """De ronde hoek van een streek: een kwartslag tegen de klok in om (x, y), met straal k - h voor het hart van de streek."""
        hoeken = [math.radians(van + i * 90 / bochten) for i in range(bochten + 1)]
        return [(x + e * math.cos(a), y + e * math.sin(a)) for a in hoeken]

    def recht(x0, x1, y0, y1):
        return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]

    rond = [*bocht(b - e, 1 - k, 0), *bocht(a + e, 1 - k, 90), *bocht(a + e, k, 180), *bocht(b - e, k, 270)]
    if c == "G":
        return _streek([(b, .71), *rond, (b, .47), (w * .48, .47)], t)
    if c == "O":
        return _streek(rond, t, True)
    if c == "E":
        return [recht(0, t, 0, 1), recht(t, w, 0, t), recht(t, w, 1 - t, 1), recht(t, w * .72, .49 - h, .49 + h)]
    if c == "N":
        return [recht(0, t, 0, 1), recht(w - t, w, 0, 1), [(t, .62), (w - t, 0), (w - t, .38), (t, 1)]]
    if c == "T":
        return [recht(0, w, 1 - t, 1), recht(w / 2 - h, w / 2 + h, 0, 1 - t)]
    if c == "A":
        m, top = w / 2, .8

        def x(y):
            return t + (m - t) * y / top
        return [[(0, 0), (t, 0), (m, top), (m, 1), (m - .17 * w, 1)], [(w, 0), (m + .17 * w, 1), (m, 1), (m, top), (w - t, 0)],
                [(x(.17), .17), (w - x(.17), .17), (w - x(.17 + t), .17 + t), (x(.17 + t), .17 + t)]]
    raise KeyError(c)


def regel(tekst, hoogte, breed=.37, dik=.12, steek=.488, spatie=.27, bochten=3):
    """Een regel letters om het midden (0, 0), als vlakke veelhoeken (u naar rechts, v omhoog)."""
    uit, u = [], 0.0
    for c in tekst:
        if c == " ":
            u += spatie
            continue
        uit += [[(u + x, y - .5) for x, y in q] for q in _letter(c, breed, dik, bochten)]
        u += steek
    mid = (u - steek + breed) / 2
    return [[((x - mid) * hoogte, y * hoogte) for x, y in q] for q in uit]


# ---------------------------------------------------------------- het blad

def _veld(p, mat, poly, profiel, basis, naar):
    """Een verdiept veld in het blad: de lijst eromheen in stappen (inzet, diepte) en het vlak op de bodem.

    basis: het vlak van het blad (n); naar: +1 als dit vlak naar binnen kijkt, -1 naar buiten."""
    vorige = None
    for e, d in profiel:
        rand = [(x, basis - naar * d, z) for x, z in inzet(poly, e)]
        if vorige:
            for i in range(len(rand)):
                j = (i + 1) % len(rand)
                p(HOUT, [vorige[i], vorige[j], rand[j], rand[i]], "veld", poly, naar)
        vorige = rand
    if mat:
        p(mat, vorige, (0, naar, 0))


def blad(B, half, m, s, hoogte, bord=False, kruk=False):
    """Eén deurblad in de stand dicht, met de scharnieras op de oorsprong. s: -1 voor het linker blad (van buiten gezien), 1 voor het rechter.

    half: afstand van het scharnier tot het midden van de deur. hoogte: van de vloer tot de latei; de regels rekken mee. bord: het kleine
    witte bord op de binnenkant (GN11218). kruk: de kruk aan de binnenkant (F65729)."""
    k, vol = m["deurblad"], fijn(B)
    dik, uit, los = k["dik_m"], k["scharnier_uit_m"], k["speling_m"]
    W, H = half - los, hoogte - k["naad_boven_m"]
    rek = H / k["hoogte_m"]
    cx, cz = k["hoek_m"]
    px, pz = k["ruithoek_m"]
    a, mid, vrij = k["scharnierstijl_m"], k["middenstijl_m"], m["vrije_stijl_m"]
    e = W - vrij
    b, c = (a + e - mid) / 2, (a + e + mid) / 2
    zo = k["regels_m"][0][0]                    # de onderkant blijft vrij van de vloer
    regels = [*([z * rek for z in regel] for regel in k["regels_m"]), [k["boven_m"] * rek, H]]
    regels[0][0] = zo

    def punt(r, n, z):
        return -s * r, uit + n, z

    def p(mat, punten, naar, om=None, kant=None):
        """Vlak in de maten van het blad; naar: richting (r, n, z), of "veld" voor de lijst om een veld."""
        if naar == "veld":
            mr, mz = (sum(q[i] for q in om) / len(om) for i in (0, 1))
            gr, gz = (sum(q[i] for q in punten) / len(punten) for i in (0, 2))
            naar = (mr - gr, .3 * kant, mz - gz)
        _richt(B, mat, [punt(*q) for q in punten], (-s * naar[0], naar[1], naar[2]))

    def doos(mat, r0, r1, n0, n1, z0, z1):
        for i, (lo, hi) in enumerate(((r0, r1), (n0, n1), (z0, z1))):
            for v, t in ((lo, -1), (hi, 1)):
                g = [(r0, r1), (n0, n1), (z0, z1)]
                j, l = [q for q in range(3) if q != i]
                hoeken = []
                for x, y in ((0, 0), (1, 0), (1, 1), (0, 1)):
                    q = [0, 0, 0]
                    q[i], q[j], q[l] = v, g[j][x], g[l][y]
                    hoeken.append(q)
                p(mat, hoeken, [t if q == i else 0 for q in range(3)])

    glas = [(0, 0), (.004, .005), (.011, .005), (.016, .012), (.021, .013), (.025, dik / 2 - .002)] if vol else [(0, 0), (.025, dik / 2 - .002)]
    paneel = [(0, 0), (.004, .005), (.011, .005), (.02, .018), (.036, .018), (.052, .008)] if vol else [(0, 0), (.02, .018)]
    zt, zl = regels[-1][0], regels[-1][0] - pz
    for n, naar in ((0.0, -1), (dik, 1)):
        def plat(punten):
            p(HOUT, [(r, n, z) for r, z in punten], (0, naar, 0))

        plat([(0, zo), (a, zo), (a, zl), (0, H - cz)])
        plat([(a, zl), (a + px, zt), (cx, H), (0, H - cz)])
        plat([(a + px, zt), (e, zt), (e, H), (cx, H)])
        plat([(e, zo), (W, zo), (W, H), (e, H)])
        for z0, z1 in regels[:-1]:
            plat([(a, z0), (e, z0), (e, z1), (a, z1)])
        for i, (z0, z1) in enumerate(zip([z for _, z in regels], [z for z, _ in regels[1:]])):
            plat([(b, z0), (c, z0), (c, z1), (b, z1)])
            for r0, r1 in ((a, b), (c, e)):
                poly = [(r0, z0), (r1, z0), (r1, z1), (r0, z1)]
                if i == len(regels) - 2 and r0 == a:
                    poly = [(a, z0), (b, z0), (b, zt), (a + px, zt), (a, zl)]
                _veld(p, HOUT if i == 0 else None, poly, paneel if i == 0 else glas, n, naar)
                if i and naar < 0:
                    ruit = inzet(poly, .02)
                    p("glas", [(r, dik / 2, z) for r, z in ruit], (0, -1, 0))
    rand = [(0, zo), (W, zo), (W, H), (cx, H), (0, H - cz)]
    for (r0, z0), (r1, z1) in zip(rand, rand[1:] + rand[:1]):
        p(HOUT, [(r0, 0, z0), (r1, 0, z1), (r1, dik, z1), (r0, dik, z0)], (z1 - z0, 0, r0 - r1))

    # De naald over de naad: op het linker blad aan de buitenkant, op het rechter aan de binnenkant; de kop loopt af (GN11218).
    breed, hoog, over = k["naald_m"]
    basis, naar = (0, -1) if s < 0 else (dik, 1)
    r0, r1 = W + over - breed, W + over
    vorm = [(r0, .0008), (r0, hoog), (r1, hoog), (r1, .0008)]
    if vol:                                     # met afgeschuinde kanten
        vorm[1:3] = [(r0, .45 * hoog), (r0 + .2 * breed, hoog), (r1 - .2 * breed, hoog), (r1, .45 * hoog)]
    zk = H - .17
    snee = [(zo, 1.0), (zk, 1.0), (H - .015, .3)]
    ringen = [[(r, basis + naar * n * f, z) for r, n in vorm] for z, f in snee]
    for r_, t_ in zip(ringen, ringen[1:]):
        for i in range(len(vorm)):
            j = (i + 1) % len(vorm)
            (ra, na), (rb, nb) = vorm[i], vorm[j]
            p(HOUT, [r_[i], r_[j], t_[j], t_[i]], (na - nb, naar * (rb - ra), .001) if i < len(vorm) - 1 else (0, -naar, 0))
    p(HOUT, ringen[-1], (0, 0, 1))
    p(HOUT, ringen[0], (0, 0, -1))

    if vol:                                     # drie scharnieren met een ronde knoop op de as
        for z in k["scharnieren_m"]:
            B.staaf(STAAL, (0, 0, z), (0, 0, z + .16), .011, 10)
            doos(STAAL, .001, .06, -.003, 0, z + .01, z + .15)
        # aan de buitenkant een koperen greep en schopplaat (3205 tekent ze niet; van het blad van A1.3, C)
        r = W - .06
        doos(KOPER, r - .025, r + .025, -.012, 0, .91, 1.16)
        for z in (.95, 1.12):
            B.staaf(KOPER, punt(r, -.01, z), punt(r, -.06, z), .009, 8)
        B.staaf(KOPER, punt(r, -.06, .93), punt(r, -.06, 1.14), .012, 10)
        doos(KOPER, .03, W - breed - .01, -.004, 0, .04, .2)
    if kruk:                                    # alleen op de noordelijke vleugel (F65729)
        r = W - .055
        B.staaf(KOPER, punt(r, dik, 1.1), punt(r, dik + .05, 1.1), .012, 6)
        B.staaf(KOPER, punt(r, dik + .045, 1.1), punt(r - .12, dik + .045, 1.1), .01, 6)
    if bord:
        q = m["bladbord"]
        r1 = W - (breed - over + .003 if s > 0 else .002)
        r0, z1, z0, n = r1 - q["breed_m"], q["boven_m"] * rek, q["boven_m"] * rek - q["hoogte_m"], dik + .009
        doos(WIT, r0, r1, dik + .001, n, z0, z1)
        rm, richting, lak = (r0 + r1) / 2, 1 if s > 0 else -1, LAK if vol else WEBLAK        # lezen van de binnenkant af
        z = z1 - q["marge_m"] - q["letter_m"] / 2
        for tekst, breed in zip(q["tekst"], q["letter_breed"]):
            for v in regel(tekst, q["letter_m"], breed, .13, breed * 1.32, bochten=3 if vol else 1):
                p(ZWART, [(rm + richting * u, n + lak, z + h) for u, h in v], (0, 1, 0))
            z -= q["letter_m"] + q["regel_m"]
        for r, z in ((r0, z0), (r1, z0), (r1, z1), (r0, z1)) if vol else ():       # een spijker in elke hoek
            r, z = r + math.copysign(.025, rm - r), z + math.copysign(.018, z0 + z1 - 2 * z)
            p(STAAL, [(r + .004 * math.cos(i * math.pi / 4), n + lak, z + .004 * math.sin(i * math.pi / 4)) for i in range(8)], (0, 1, 0))


def _stand(st, s, half, vloer, d, graden):
    """De plaats van een blad: de oorsprong op de scharnieren, op vloerhoogte, en zo ver open."""
    basis = Matrix((st.u, -st.n, Vector((0, 0, 1)))).transposed().to_4x4()
    return Matrix.Translation(st.p(s * half, vloer, d)) @ basis @ Matrix.Rotation(math.radians(s * graden), 4, "Z")


def plaats(B, st, deel, x, m, half, vloer, d, hoogte):
    """Zet de twee bladen van de deur op as x neer, in de stand uit gebouw.toml. st: het gevelvlak; d: de diepte van de scharnieren;
    hoogte: van de vloer tot de latei."""
    deur = deur_van(m, x)
    oud = B.v
    for s, graden in zip((-1, 1), deur["stand_graden"]):
        kant, borden = "links" if s < 0 else "rechts", bool(deur.get("borden"))
        vorm = f"deurblad_{kant}_{deur['soort']}" + "_bord" * borden
        if vorm not in B.vormen:
            blad(B.vorm(vorm), half, m, s, hoogte, borden, st.u.x * s > 0)
        B.plaats(f"{deel}.deurblad_{deur['naam']}_{kant}", vorm, _stand(st, s, half, vloer, d, graden))
    B.v = oud


# ---------------------------------------------------------------- de opening

def omlijsting(B, st, half, naad, vloer, hoogte, m, lijst, uit):
    """De stenen posten en latei om de deur, met een kraal langs de rand, en het houten kozijn erachter (GN11218 en 959-3210).

    st: het vlak van de lichten, met de as van de deur op u = 0. half: halve opening. naad: halve breedte achter de laatste stap van de
    dagkant. lijst en uit: bovenkant en uitsteek van de lijst onder de dorpel van de lichten."""
    k, vol = m["deurkozijn"], fijn(B)
    voor, achter, hout = (-d for d in k["diepte_m"])
    lijn = contour(half, hoogte, m["deurblad"]["hoek_m"], vloer)
    # van de achterrand van de steen naar voren: onderkant, een holletje, de afschuining en het voorvlak
    profiel = [(0, achter), (0, voor - .013), *([(.006, voor - .018), (.010, voor - .010)] if vol else []), (.022, voor)]
    ringen = [(_wijder(lijn, e), d) for e, d in profiel]

    def om(e, z, d):
        return st.p(e, z, d)

    def loop(mat, ringen, naar):
        """Vlakken tussen opeenvolgende ringen; naar: +1 kijkt naar de opening toe."""
        for (p, d0), (q, d1) in zip(ringen, ringen[1:]):
            for i in range(len(p) - 1):
                (u0, z0), (u1, z1) = p[i], p[i + 1]
                binnen = Vector(st.u) * (z1 - z0) + Vector((0, 0, 1)) * (u0 - u1)      # naar het hart van de opening
                voorkant = st.n * (math.hypot(q[i][0] - p[i][0], q[i][1] - p[i][1]) * 1e3 if d1 != d0 else 1)
                _richt(B, mat, [om(*p[i], d0), om(*p[i + 1], d0), om(*q[i + 1], d1), om(*q[i], d1)], binnen * naar + voorkant * .001)

    loop(STEEN, ringen, 1)
    r, zo = ringen[-1][0], lijst - k["lijst_dik_m"]
    # het voorvlak: twee posten, twee hoeken en de latei, tot onder de lijst
    for s, (e, f, g) in ((-1, (r[0], r[1], r[2])), (1, (r[5], r[4], r[3]))):
        w = s * naad
        _richt(B, STEEN, [om(w, vloer, voor), om(e[0], vloer, voor), om(*f, voor), om(w, f[1], voor)], st.n)
        _richt(B, STEEN, [om(w, f[1], voor), om(*f, voor), om(*g, voor), om(g[0], zo, voor), om(w, zo, voor)], st.n)
        # het stuk muur tussen de laatste stap van de dagkant en de post
        _richt(B, "baksteen", [om(w, vloer, voor), om(w, vloer, 0), om(w, zo, 0), om(w, zo, voor)], st.u * -s)
    _richt(B, STEEN, [om(*r[2], voor), om(*r[3], voor), om(r[3][0], zo, voor), om(r[2][0], zo, voor)], st.n)
    # de lijst: een vlakke onderkant met een holle overgang, en de rechte voorkant
    hol = [(zo - .006, voor), (zo - .002, voor + .012), (zo, voor + .03), (zo, uit)] if vol else [(zo, voor), (zo, uit)]
    for (z0, d0), (z1, d1) in zip([*hol], [*hol[1:], (lijst, uit)]):
        _richt(B, STEEN, [om(-naad, z0, d0), om(naad, z0, d0), om(naad, z1, d1), om(-naad, z1, d1)], (st.n if d0 == d1 else Vector((0, 0, -1))))
    # het houten kozijn erachter springt een halve centimeter voor
    smal = _wijder(lijn, -k["kozijn_voor_m"])
    loop(KOZIJN, [(smal, hout), (smal, achter - .002), (_wijder(lijn, .05), achter - .002)], 1)


def bord(B, st, m, hoogte):
    """Het bord GEEN TOEGANG dat in de deuropening hangt (GN11218): een witte plaat in een lijst van geribde latten die elkaar op de hoeken
    kruisen, aan twee haken onder het kozijn."""
    q, vol = m["bord"], fijn(B)
    (w, h), b, steekt = q["wit_m"], q["lat_m"], q["steekt_m"]
    top, d, lak = hoogte - q["onder_latei_m"], -q["diepte_m"], LAK if vol else WEBLAK
    onder, half = top - h, w / 2
    B.sdoos(st, WIT, -half - .01, half + .01, onder - .01, top + .01, d - .008, d, rug=True)
    for v in regel(q["tekst"], q["letter_m"], bochten=3 if vol else 1):
        _richt(B, ZWART, [st.p(u, (top + onder) / 2 + q["letter_op_m"] + z, d + lak) for u, z in v], st.n)

    def lat(langs, hart, d0, d1):
        """Een lat langs u (langs=True) of z, met aan beide einden een ronde neus."""
        lang = half + b + steekt if langs else h / 2 + b + steekt
        mid = 0 if langs else (top + onder) / 2
        neus = [(lang, -b / 2), (lang, b / 2)]
        if vol:
            neus[1:1] = [(lang, -.3 * b), (lang + .008, -.22 * b), (lang + .012, 0), (lang + .008, .22 * b), (lang, .3 * b)]
        pad = neus + [(-x, -y) for x, y in neus]

        def pt(x, y, d_):
            return st.p(x, hart + y, d_) if langs else st.p(hart - y, mid + x, d_)
        _richt(B, HOUT, [pt(x, y, d1) for x, y in pad], st.n)
        _richt(B, HOUT, [pt(x, y, d0) for x, y in pad], -st.n)
        for (x0, y0), (x1, y1) in zip(pad, pad[1:] + pad[:1]):
            c, e = pt(0, 0, 0), pt((x0 + x1) / 2, (y0 + y1) / 2, 0)
            _richt(B, HOUT, [pt(x0, y0, d0), pt(x1, y1, d0), pt(x1, y1, d1), pt(x0, y0, d1)], e - c)
        if vol:                                 # de ribben
            kort = (half if langs else h / 2) - .001
            for y in (-.3 * b, 0, .3 * b):
                B.staaf(HOUT, pt(-kort, y, d1 - .001), pt(kort, y, d1 - .001), .0065, 6)

    for z in (onder - b / 2, top + b / 2):
        lat(True, z, d - .012, d + .012)
    for u in (-half - b / 2, half + b / 2):
        lat(False, u, d - .014, d + .015)
    for u in (-q["haken_m"], q["haken_m"]):
        z0, z1 = top + b, hoogte + .002
        B.staaf(STAAL, st.p(u, z0 + .02, d), st.p(u, z1, d), .0035, 6 if vol else 3)
        if vol:
            for s in (-1, 1):
                B.staaf(STAAL, st.p(u + s * .012, z0, d), st.p(u, z0 + .024, d), .003, 5)


def deur(B, sp, deel, x, m, naad, vloer, hoogte):
    """De hele ingang onder de lichten: omlijsting, bladen en zo nodig het bord. sp: het vlak van de lichten met u = 0 op de as."""
    half = m["deur_half_m"]
    omlijsting(B, sp, half + m["deurblad"]["speling_m"], naad, vloer, hoogte, m, m["dorpel_m"][2], m["dorpel_m"][3])
    plaats(B, sp, deel, x, m, half, vloer, -m["deurblad"]["as_diep_m"], hoogte)
    if deur_van(m, x).get("borden"):
        oud = B.v
        if "deurbord" not in B.vormen:
            bord(B.vorm("deurbord"), Stelsel((0, 0, 0), sp.n), m, hoogte)
        B.plaats(f"{deel}.deurbord_{deur_van(m, x)['naam']}", "deurbord", Matrix.Translation(sp.p(0, vloer)))
        B.v = oud


def halkozijn(B, st, l, r, z, lijn, voor, achter, d, kroon, lijst):
    """Het houten kozijn van een deur aan de kant van de hal, om de contour van de bladen heen, met de kroonlijst erboven (F65729).

    st: het wandvlak van de hal; l en r: de grenzen van de nis; z: de vloer; lijn: de contour van de bladen (contour); voor en achter: de voorkant van
    het kozijn en hoe ver de dagkant naar de bladen loopt; d: tot waar de bovenkant van de lijst naar achteren loopt; kroon: de hoogte daarvan;
    lijst: het profiel (binnenlijst_m). Past het profiel niet boven de bladen, dan wordt het lager."""
    krimp = min(1, (kroon - lijn[2][1] - .012) / lijst[-1][1])
    top = kroon - krimp * lijst[-1][1]
    for (u0, z0), (u1, z1) in zip(lijn, lijn[1:]):
        naar = Vector(st.u) * (z1 - z0) + Vector((0, 0, 1)) * (u0 - u1)
        _richt(B, HOUT, [st.p(u0, z0, voor), st.p(u1, z1, voor), st.p(u1, z1, achter), st.p(u0, z0, achter)], naar)
    for w, (e, f, g) in ((l, lijn[:3]), (r, lijn[:2:-1])):
        if abs(w - e[0]) > .002:
            _richt(B, HOUT, [st.p(w, z, voor), st.p(*e, voor), st.p(*f, voor), st.p(w, f[1], voor)], st.n)
        _richt(B, HOUT, [st.p(w, f[1], voor), st.p(*f, voor), st.p(*g, voor), st.p(g[0], top, voor), st.p(w, top, voor)], st.n)
    _richt(B, HOUT, [st.p(*lijn[2], voor), st.p(*lijn[3], voor), st.p(lijn[3][0], top, voor), st.p(lijn[2][0], top, voor)], st.n)
    profiel = [(voor + uit, kroon - krimp * onder) for uit, onder in lijst]
    for (d0, z0), (d1, z1) in zip([(d, kroon), *profiel], profiel):
        _richt(B, HOUT, [st.p(l, z0, d0), st.p(r, z0, d0), st.p(r, z1, d1), st.p(l, z1, d1)], Vector(st.n) * (z0 - z1) + Vector((0, 0, 1)) * (d1 - d0))
    for (d0, z0), (d1, z1) in zip(profiel, profiel[1:]):         # de kopse kanten: in het risaliet steekt de lijst net voor de wand uit
        for u, naar in ((l, -st.u), (r, st.u)):
            _richt(B, HOUT, [st.p(u, z0, voor), st.p(u, z0, d0), st.p(u, z1, d1), st.p(u, z1, voor)][:3 if d1 == voor else 4], naar)


def binnenkozijn(B, st, l, r, z, d, kroonlijst, m, x, y, hoogte):
    """De binnenkant van de deuropening (F65729): het houten kozijn met de kroonlijst, om de bladen van het buitenmodel heen.
    Kozijn, lijst en bladen zijn van hetzelfde donkere hout: op F65729 hebben ze dezelfde toon.

    st: het wandvlak van de hal; l en r: de grenzen van de nis; d: de diepte van het kozijn; x en y: de as van de deur en het vlak van de
    lichten in de gevel. De kijker toont de hal zonder het buitenmodel; daar komen de dichte bladen er hier bij. Anders alleen hun ruiten, in de
    vorm "daglicht": in de renders is het glas van de gevel ondoorzichtig, en dan zet interieur.bouw() die lichte ruiten er aan de kant van de
    hal voor. Open bladen staan voorbij de haakse stand en zijn vanuit de hal niet te zien."""
    deur = deur_van(m, x)
    q = deurmaten(m, deur["soort"])
    hart, half = (x - st.o.x) * st.u.x, q["deur_half_m"]
    lijn = [(hart + u, v) for u, v in contour(half + q["deurblad"]["speling_m"], hoogte, q["deurblad"]["hoek_m"], z)]
    voor = max(d + .06, y + q["deurkozijn"]["diepte_m"][-1] + .004 - st.o.y)
    halkozijn(B, st, l, r, z, lijn, voor, d - .005, d, z + kroonlijst, q["deurkozijn"]["binnenlijst_m"])
    gevel = Stelsel((x, y, 0), -st.n)
    for s, graden in zip((-1, 1), deur["stand_graden"]):
        if graden < 90:
            mal = Bouwer(detail=1)
            blad(mal.vorm("blad"), half, q, s, hoogte, False, gevel.u.x * s > 0)
            stand = _stand(gevel, s, half, z, -q["deurblad"]["as_diep_m"], graden)
            for mat, punten in mal.vormen["blad"]:
                if B.detail == 1:
                    B.vlak(BINNEN[mat], [stand @ p for p in punten])
                elif mat == "glas":
                    ruit = [stand @ (p + Vector((0, .001, 0))) for p in reversed(punten)]
                    B.vormen.setdefault("daglicht", []).append((BINNEN[mat], ruit))
