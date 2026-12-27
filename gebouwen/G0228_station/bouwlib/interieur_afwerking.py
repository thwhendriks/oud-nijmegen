"""Gebruikssporen in meters. Kleur, glans en microreliëf zijn aparte signalen."""
from . import materialen as m


def ruis(k, v, schaal, detail=4):
    return k.n("ShaderNodeTexNoise", ins={"Vector": v, "Scale": schaal, "Detail": detail,
                                          "Roughness": .61}).outputs[0]


def rek(k, v, xyz):
    return k.n("ShaderNodeVectorMath", {"operation": "MULTIPLY"}, {0: v, 1: xyz}).outputs[0]


def afwerken(k, bs, c, ruw, hoogte, diepte):
    k.nt.links.new(c, bs.inputs["Base Color"])
    k.nt.links.new(ruw, bs.inputs["Roughness"])
    bump = k.n("ShaderNodeBump", ins={"Height": hoogte, "Strength": .54, "Distance": diepte})
    k.nt.links.new(bump.outputs[0], bs.inputs["Normal"])


def afstand(k, x, aslijn):
    return k.math("ABSOLUTE", k.math("SUBTRACT", x, aslijn))


def nabij(k, x, aslijn, straal):
    return k.ramp(afstand(k, x, aslijn), straal, .06*straal)


def pad(k, x, y, p):
    """Geleidelijke slijtage bij de drie deuren, langs het loket en dwars door de hal."""
    m0 = k.math
    route = 0
    for u in p.r["raamassen_m"]:
        route = m0("MAXIMUM", route, nabij(k, x, u, 1.29))
    deur = m0("MULTIPLY", route, k.ramp(y, p.hart, p.d))
    balie = m0("MULTIPLY", nabij(k, x, sum(p.assen)/2, p.data["loketten"]["recht_m"]),
               nabij(k, y, p.front-1.11, 1.91))
    spits = m0("MAXIMUM", balie, deur)
    return m0("MAXIMUM", spits, m0("MULTIPLY", nabij(k, y, p.hart, 1.78), .52))


def rooster(k, w, stukken, begin=0.0):
    """Nummer van de plaat langs w en de afstand tot de dichtstbijzijnde voeg in meters.

    stukken = [van, tot, aantal platen] op volgorde; buiten de stukken loopt het nummer niet door.
    """
    f = k.math
    nr, maat, vorige = begin, 0.0, 0.0
    for van, tot, aantal in stukken:
        nr = f("ADD", nr, f("MULTIPLY", k.ramp(w, van, tot), aantal))
        stap = (tot-van)/aantal
        maat = f("ADD", maat, f("MULTIPLY", f("GREATER_THAN", w, van), stap-vorige)) if vorige else stap
        vorige = stap
    deel = f("FRACT", nr)
    return f("FLOOR", nr), f("MULTIPLY", f("MINIMUM", deel, f("SUBTRACT", 1.0, deel)), maat)


def vloerplan(k, x, y, p):
    """De vloer van 959-3210: velden per beuk, banen langs de zuilen, randstroken en platen in de nissen.

    Geeft het plaatnummer (vector), de afstand tot de voeg in meters en 1 voor blauwe steen, 0 voor marmer.
    Het plan is gespiegeld om de as van de hal.
    """
    f, t = k.math, p.data["tegels"]["vloer"]
    r = f("SUBTRACT", x, sum(p.assen)/2)
    u, kant = f("ABSOLUTE", r), f("GREATER_THAN", r, 0)

    def en(*a):
        uit = a[0]
        for q in a[1:]:
            uit = f("MULTIPLY", uit, q)
        return uit

    def boven(w, grens):
        return f("GREATER_THAN", w, grens)

    def onder(w, grens):
        return f("LESS_THAN", w, grens)

    def voegen(w):
        return [[a, b, 1] for a, b in zip(w, w[1:])]

    def kies(masker, a, b):
        return k.n("ShaderNodeMix", {"data_type": "FLOAT"}, {0: masker, 2: a, 3: b}).outputs[0]

    baan, bies_uit, veld, rand = (t["kolom_m"][i][0] for i in (1, 3, 4, 5))
    band0, band1 = t["dwarsband_m"]
    voor, achter = t["zij_rij_m"][0][0], t["zij_rij_m"][-1][1]
    in_midden, in_zij = onder(u, baan), boven(u, veld)
    in_baan = en(boven(u, baan), onder(u, veld))
    dam = t["dambord"]          # [zijbeuk, middenbeuk]: 1 draait licht en donker om

    # Middenbeuk en zijbeuken: een dambord, met eigen rijen per veld. Voor de loketten zijn de platen smaller.
    kol, naad_u = rooster(k, u, t["kolom_m"], .5)
    kol_l, naad_l = rooster(k, u, t["loket_kolom_m"], .5)
    loket = en(in_midden, boven(y, band1))
    kol, naad_u = kies(loket, kol, kol_l), kies(loket, naad_u, naad_l)
    rij_m, naad_m = rooster(k, y, t["midden_rij_m"])
    rij_z, naad_z = rooster(k, y, t["zij_rij_m"])
    rij_b, naad_b = rooster(k, y, t["baan_rij_m"])
    rij = kies(in_midden, kies(in_baan, rij_z, rij_b), rij_m)
    naad_v = kies(in_midden, kies(in_baan, naad_z, naad_b), naad_m)
    even = f("FLOORED_MODULO", f("ADD", kol, rij), 2.0)
    donker = kies(in_midden, kies(even, dam[0], 1-dam[0]), kies(even, dam[1], 1-dam[1]))

    # De baan langs de zuilen: twee donkere biezen van lange stenen, met lichte platen ertussen.
    plaat = en(boven(u, t["kolom_m"][2][0]), onder(u, bies_uit))
    zuilvoet = 0.0
    for van, tot in t["zuilvoet_m"]:
        zuilvoet = f("MAXIMUM", zuilvoet, en(boven(y, van), onder(y, tot)))
    zuilvoet = en(in_baan, zuilvoet)
    donker = kies(in_baan, donker, f("SUBTRACT", 1.0, plaat))
    bies = en(in_baan, f("SUBTRACT", 1.0, plaat))
    rij_s, naad_s = rooster(k, y, voegen(t["bies_voeg_m"]), 120.0)
    naad_v, rij = kies(bies, naad_v, naad_s), kies(bies, rij, rij_s)
    # Om elke zuilvoet één vierkante plaat; daar houden de biezen op.
    van_rand = f("MINIMUM", f("SUBTRACT", u, baan), f("SUBTRACT", veld, u))
    donker, naad_u, naad_v = kies(zuilvoet, donker, 1.0), kies(zuilvoet, naad_u, van_rand), kies(zuilvoet, naad_v, naad_b)
    kol, rij = kies(zuilvoet, kol, 99.0), kies(zuilvoet, rij, rij_b)

    # Dwarsband voor de loketten, randstrook langs de kopwanden.
    dwars = en(in_midden, boven(y, band0), onder(y, band1))
    donker, naad_u, kol = kies(dwars, donker, 1.0), kies(dwars, naad_u, 1.0), kies(dwars, kol, 98.0)
    strook = boven(u, rand)
    rij_r, naad_r = rooster(k, y, voegen(t["rand_m"]), 40.0)
    donker, naad_v, rij = kies(strook, donker, 1.0), kies(strook, naad_v, naad_r), kies(strook, rij, rij_r)

    # Grote platen in de nissen van de deuren en ramen, aan het plein en aan het perron.
    for masker, naden, nummer in ((en(onder(y, voor), boven(u, baan)), t["nis_plein_m"], 50.0),
                                  (en(boven(y, achter), boven(u, baan)), t["nis_perron_m"], 51.0)):
        kol_n, naad_n = rooster(k, u, voegen(naden), 60.0)
        grens = f("MINIMUM", afstand(k, y, voor if nummer == 50 else achter), 1.0)
        donker, naad_u, naad_v = kies(masker, donker, 1.0), kies(masker, naad_u, naad_n), kies(masker, naad_v, grens)
        kol, rij = kies(masker, kol, kol_n), kies(masker, rij, nummer)

    # Het tochtportaal: drie eigen velden met een rand, en grote platen bij de buitendeuren.
    w = p.data["windvang"]
    zijfront = p.d-w["zijschot_m"]
    neus, half, front = zijfront+w["uitbouw_m"], w["asafstand_m"]/2, w["middenfront_m"]/2
    schuin = f("ADD", u, f("MULTIPLY", f("SUBTRACT", y, zijfront), (half-front)/w["uitbouw_m"]))
    # Rond het portaal ligt een strook, evenwijdig aan het hout.
    breed = t["portaalstrook_m"]
    langs = en(in_midden, f("MAXIMUM", onder(y, t["midden_rij_m"][0][0]),
                            en(onder(y, t["portaalstrook_tot_m"]), onder(schuin, half+breed))))
    s_naad = f("MINIMUM", afstand(k, schuin, half+breed), afstand(k, y, t["portaalstrook_tot_m"]))
    donker, naad_u, naad_v = kies(langs, donker, 1.0), kies(langs, naad_u, s_naad), kies(langs, naad_v, 1.0)
    kol, rij = kies(langs, kol, 97.0), kies(langs, rij, 97.0)
    binnen = en(onder(u, veld), f("MAXIMUM", onder(y, zijfront), en(onder(y, neus), onder(schuin, half))))
    kol_p, naad_p = rooster(k, u, t["portaal_kolom_m"], .5)
    rij_p, naad_q = rooster(k, y, t["portaal_rij_m"])
    m_u, m_v, m_s = t["portaal_kolom_m"][0][1], t["portaal_rij_m"][-1][1], half-t["portaal_schuin_m"]
    z_u0, z_u1 = t["portaal_kolom_m"][2][:2]
    laag = t["portaal_rij_m"][0][0]
    vak_m = en(onder(u, m_u), onder(y, m_v), onder(schuin, m_s))
    vak_z = en(boven(u, z_u0), onder(u, z_u1), onder(y, t["portaal_zij_m"]))
    vak = en(boven(y, laag), f("MAXIMUM", vak_m, vak_z))
    d_p = f("SUBTRACT", 1.0, en(vak, f("FLOORED_MODULO", f("ADD", kol_p, rij_p), 2.0)))
    schuinrand = f("ADD", afstand(k, schuin, m_s), boven(u, m_u))
    kol_d, naad_d = rooster(k, u, voegen(t["portaal_nis_m"]), 70.0)
    in_nis = onder(y, laag)
    n_u = kies(in_nis, kies(vak, 1.0, f("MINIMUM", naad_p, schuinrand)), naad_d)
    n_v = kies(in_nis, kies(vak, 1.0, naad_q), afstand(k, y, laag))
    donker, naad_u, naad_v = kies(binnen, donker, d_p), kies(binnen, naad_u, n_u), kies(binnen, naad_v, n_v)
    kol = kies(binnen, kol, kies(in_nis, kies(vak, 96.0, kol_p), kol_d))
    rij = kies(binnen, rij, f("ADD", 100.0, kies(vak, 0.0, rij_p)))

    nummer = k.n("ShaderNodeCombineXYZ", ins={0: kol, 1: rij, 2: kant}).outputs[0]
    return nummer, f("MINIMUM", naad_u, naad_v), donker


def raster(p, wand):
    """Plaatzijde, glazuur en voegen. Elke plaat heeft een vaste eigen ruisbasis."""
    naam = "ruitjes" if wand else "tegel"
    mat, k, bs = m._basis(naam)
    f = k.math
    v, assen = m._gevelcoord(k, plat=not wand)
    x, y = assen.outputs[0], assen.outputs[1]
    if wand:
        maat = p.data["tegels"]["ruit_m"]
        v = k.n("ShaderNodeVectorRotate", {"rotation_type": "Z_AXIS"},
                {"Vector": v, "Angle": .785398}).outputs[0]
        uv = rek(k, v, (1/maat, 1/maat, 0))
        nummer = k.n("ShaderNodeVectorMath", {"operation": "FLOOR"}, {0: uv}).outputs[0]
        delen = k.n("ShaderNodeSeparateXYZ", ins={0: uv}).outputs
        a, b = [afstand(k, f("FRACT", q), .5) for q in (delen[0], delen[1])]
        rand = f("MULTIPLY", f("SUBTRACT", .5, f("MAXIMUM", a, b)), maat)
        tand = k.n("ShaderNodeTexChecker", ins={"Vector": v, "Scale": 1/maat}).outputs["Fac"]
    else:
        nummer, rand, tand = vloerplan(k, x, y, p)
    toeval = k.n("ShaderNodeTexWhiteNoise", ins={"Vector": nummer})
    zaad = toeval.outputs[0]
    lokaal = k.n("ShaderNodeVectorMath", {"operation": "ADD"},
                  {0: v, 1: toeval.outputs["Color"]}).outputs[0]
    korrel = ruis(k, v, 69)
    voeg = f("ADD", f("MULTIPLY", korrel, .24), f("MULTIPLY", zaad, .18))
    rand = f("SUBTRACT", rand, f("MULTIPLY", voeg, .004))
    naad = k.ramp(rand, .0029 if wand else .0021, -.00012)
    if wand:
        # Makkumer ruiten met kleine vierpas, penseelrand en stip in het hart.
        mat.diffuse_color = (.32, .238, .129, 1)
        donker, licht = (.025, .09, .079, 1), (.621, .492, .30, 1)
        c = k.mix(tand, donker, licht)
        radius = f("SQRT", f("ADD", f("MULTIPLY", a, a), f("MULTIPLY", b, b)))
        lob = f("ADD", f("MULTIPLY", f("MINIMUM", a, b), .95), radius)
        motief = f("MAXIMUM", k.ramp(lob, .282, .234), k.ramp(afstand(k, radius, .367), .027, .015))
        c = k.mix(motief, c, k.mix(tand, (.573, .335, .104, 1), (.116, .183, .157, 1)))
        c = k.mix(k.ramp(radius, .084, .064), c, (.274, .117, .045, 1))
        nieuw = f("GREATER_THAN", zaad, .988)
        c = k.mix(f("MULTIPLY", nieuw, .39), c, (.72, .689, .506, 1))
        web = k.n("ShaderNodeTexVoronoi", {"feature": "DISTANCE_TO_EDGE"},
                  {"Vector": lokaal, "Scale": 34}).outputs[0]
        barst = f("MULTIPLY", k.ramp(web, .009, .0005), k.ramp(ruis(k, lokaal, 7), .48, .70))
        c = k.mix(f("MULTIPLY", barst, .46), c, (.061, .044, .029, 1))
        h = f("SUBTRACT", f("MULTIPLY", ruis(k, lokaal, 14), .29), f("MULTIPLY", barst, .055))
        ruw = f("ADD", .185, f("MULTIPLY", zaad, .154))
        bs.inputs["Coat Weight"].default_value = .18
    else:
        mat.diffuse_color = (.417, .398, .334, 1)
        # Dezelfde ader loopt niet door in de volgende plaat.
        ader = ruis(k, rek(k, lokaal, (1.63, .73, 1)), 4.7, 7)
        draad = k.ramp(afstand(k, ader, .52), .11, 0)
        licht, blauw = p.data["tegels"]["marmer"], p.data["tegels"]["blauwe_steen"]
        marmer = k.mix(f("MULTIPLY", draad, .17), (*licht, 1), (*(.42*q for q in licht), 1))
        steen_ = k.mix(k.ramp(ader, .24, .69), (*(.80*q for q in blauw), 1), (*(1.16*q for q in blauw), 1))
        c = k.mix(tand, marmer, steen_)
        spoor = f("MULTIPLY", pad(k, x, y, p), f("ADD", .45, ruis(k, v, 1.61)))
        c = k.mix(f("MULTIPLY", spoor, .218), c, (.705, .655, .544, 1))
        h = f("ADD", f("MULTIPLY", ader, .13), f("MULTIPLY", korrel, .084))
        ruw = f("ADD", f("ADD", .219, f("MULTIPLY", zaad, .128)), f("MULTIPLY", spoor, .276))
    c = k.mix(f("MULTIPLY", zaad, .153), c, (.082, .061, .041, 1))
    c = k.mix(naad, c, k.mix(korrel, (.042, .036, .029, 1), (.238, .219, .181, 1)))
    # De voegen van de vloer liggen bijna vlak: op F33161 zijn ze ook tegen het licht in nauwelijks te zien.
    ruw = f("ADD", ruw, f("MULTIPLY", naad, .45 if wand else .10))
    afwerken(k, bs, c, ruw, f("SUBTRACT", h, naad if wand else f("MULTIPLY", naad, .25)), .0036)


def eiken(k, bs, vec, rgb, p):
    f = k.math
    z = k.n("ShaderNodeSeparateXYZ", ins={0: vec}).outputs[2]
    nerf = rek(k, vec, (11, 11, .638))
    draden = ruis(k, nerf, 4.7, 5)
    porie = ruis(k, nerf, 28, 2)
    grond = k.mix(k.ramp(ruis(k, nerf, .49), .21, .71),
                  tuple(v*1.325 for v in rgb)+(1,), tuple(v*.525 for v in rgb)+(1,))
    c = k.mix(f("MULTIPLY", k.ramp(draden, .457, .697), .54), grond, (.029, .011, .004, 1))
    lokaal = k.n("ShaderNodeAttribute", {"attribute_name": "Slijtrand"}).outputs["Vector"]
    u, v, _ = k.n("ShaderNodeSeparateXYZ", ins={0: lokaal}).outputs
    rand = k.ramp(f("MAXIMUM", f("ABSOLUTE", u), f("ABSOLUTE", v)), .918, .997)
    hand = nabij(k, z, p.z+1.092, .27)
    slijtage = f("MULTIPLY", f("MAXIMUM", rand, f("MULTIPLY", hand, .54)),
                 k.ramp(ruis(k, vec, 6), .38, .68))
    c = k.mix(f("MULTIPLY", slijtage, .455), c, (.401, .225, .105, 1))
    ruw = f("ADD", f("ADD", .163, f("MULTIPLY", porie, .162)), f("MULTIPLY", slijtage, .314))
    afwerken(k, bs, c, ruw, f("ADD", draden, f("MULTIPLY", porie, .52)), .0012)


def steen(k, bs, v, rgb, p, naam):
    f = k.math
    x, y, z = k.n("ShaderNodeSeparateXYZ", ins={0: v}).outputs
    vlek = ruis(k, v, .77, 6)
    klein = ruis(k, v, 39)
    korrel = ruis(k, v, 212, 2)
    diep = .0024
    if naam == "gewelfkalk":
        # Kleur per vak en roetpluimen boven beide lampen.
        indeling = 0
        for grens in p.rijen:
            indeling = f("ADD", indeling, f("GREATER_THAN", y, grens))
        indeling = f("ADD", indeling, f("MULTIPLY", 8, f("FLOOR", f("DIVIDE", x, p.data["zuilen"]["hart_x_m"]/2))))
        tint = k.n("ShaderNodeTexWhiteNoise", {"noise_dimensions": "1D"}, {"W": indeling}).outputs[0]
        stof = 0
        for u in p.assen:
            stof = f("MAXIMUM", stof, f("MULTIPLY", nabij(k, x, u, 1.87), nabij(k, y, p.hart, 2.34)))
        hoek = k.ramp(z, p.top-.23, p.top-1.59)
        donker = f("ADD", f("MULTIPLY", stof, .316),
                   f("ADD", f("MULTIPLY", hoek, .142), f("MULTIPLY", tint, .099)))
    elif naam == "kalk":
        donker = f("MULTIPLY", k.ramp(z, p.z+2.25, p.z), .235)
    else:
        hand = f("MULTIPLY", nabij(k, z, p.z+1.253, .767), k.ramp(vlek, .22, .61))
        donker = f("ADD", f("MULTIPLY", hand, .262), f("MULTIPLY", k.ramp(klein, .42, .72), .195))
        slag = ruis(k, rek(k, v, (1, 1, 6)), 27, 2)
        klein = f("ADD", klein, f("MULTIPLY", slag, .373))
        diep = .0011 if naam == "snijwerk" else .0037         # gehakt beeldwerk is op F65733 glad: de korrel mag de fijne lijnen niet wegdrukken
    donker = f("ADD", donker, f("MULTIPLY", k.ramp(vlek, .22, .75), .211))
    donker = f("ADD", donker, f("MULTIPLY", k.ramp(korrel, .37, .711), .154))
    c = k.mix(donker, (*rgb, 1), tuple(v*.242 for v in rgb)+(1,))
    afwerken(k, bs, c, f("ADD", .457, f("MULTIPLY", klein, .226)),
             f("ADD", klein, f("MULTIPLY", korrel, .47)), diep)
