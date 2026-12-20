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


def raster(p, wand):
    """Plaatzijde, glazuur en voegen. Elke plaat heeft een vaste eigen ruisbasis."""
    naam = "ruitjes" if wand else "tegel"
    mat, k, bs = m._basis(naam)
    f = k.math
    v, assen = m._gevelcoord(k, plat=not wand)
    x, y = assen.outputs[0], assen.outputs[1]
    maat = p.data["tegels"]["ruit_m" if wand else "plaat_m"]
    if wand:
        v = k.n("ShaderNodeVectorRotate", {"rotation_type": "Z_AXIS"},
                {"Vector": v, "Angle": .785398}).outputs[0]
    uv = rek(k, v, (1/maat, 1/maat, 0))
    doos = k.n("ShaderNodeVectorMath", {"operation": "FLOOR"}, {0: uv}).outputs[0]
    toeval = k.n("ShaderNodeTexWhiteNoise", ins={"Vector": doos})
    zaad = toeval.outputs[0]
    lokaal = k.n("ShaderNodeVectorMath", {"operation": "ADD"},
                  {0: v, 1: toeval.outputs["Color"]}).outputs[0]
    delen = k.n("ShaderNodeSeparateXYZ", ins={0: uv}).outputs
    a, b = [afstand(k, f("FRACT", q), .5) for q in (delen[0], delen[1])]
    rand = f("SUBTRACT", .5, f("MAXIMUM", a, b))
    korrel = ruis(k, v, 69)
    voeg = f("ADD", f("MULTIPLY", korrel, .24), f("MULTIPLY", zaad, .18))
    rand = f("SUBTRACT", f("MULTIPLY", rand, maat), f("MULTIPLY", voeg, .004))
    naad = k.ramp(rand, .0029 if wand else .0021, -.00012)
    tand = k.n("ShaderNodeTexChecker", ins={"Vector": v, "Scale": 1/maat}).outputs["Fac"]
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
        draad = k.ramp(afstand(k, ader, .52), .032, .002)
        marmer = k.mix(f("MULTIPLY", draad, .37), (.71, .673, .578, 1), (.201, .211, .217, 1))
        blauw = k.mix(k.ramp(ader, .24, .69), (.161, .179, .19, 1), (.285, .303, .301, 1))
        c = k.mix(tand, marmer, blauw)
        for aslijn in p.assen:
            d = afstand(k, x, aslijn)
            c = k.mix(k.ramp(afstand(k, d, maat), .023, .017), c, blauw)
        # Lichte kantstrook met dunne blauwe bies aan de rechte binnenwanden.
        kant = f("MINIMUM", f("MINIMUM", afstand(k, x, p.l), afstand(k, x, p.h)),
                 f("MINIMUM", afstand(k, y, p.achter), afstand(k, y, p.v)))
        breedte = p.data["tegels"]["bies_m"]
        c = k.mix(k.ramp(kant, breedte+.003, breedte), c, marmer)
        c = k.mix(k.ramp(afstand(k, kant, breedte), .022, .018), c, blauw)
        spoor = f("MULTIPLY", pad(k, x, y, p), f("ADD", .45, ruis(k, v, 1.61)))
        c = k.mix(f("MULTIPLY", spoor, .218), c, (.705, .655, .544, 1))
        h = f("ADD", f("MULTIPLY", ader, .13), f("MULTIPLY", korrel, .084))
        ruw = f("ADD", f("ADD", .219, f("MULTIPLY", zaad, .128)), f("MULTIPLY", spoor, .276))
    c = k.mix(f("MULTIPLY", zaad, .153), c, (.082, .061, .041, 1))
    c = k.mix(naad, c, k.mix(korrel, (.042, .036, .029, 1), (.238, .219, .181, 1)))
    ruw = f("ADD", ruw, f("MULTIPLY", naad, .45))
    afwerken(k, bs, c, ruw, f("SUBTRACT", h, naad), .0036)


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
        diep = .0037
    donker = f("ADD", donker, f("MULTIPLY", k.ramp(vlek, .22, .75), .211))
    donker = f("ADD", donker, f("MULTIPLY", k.ramp(korrel, .37, .711), .154))
    c = k.mix(donker, (*rgb, 1), tuple(v*.242 for v in rgb)+(1,))
    afwerken(k, bs, c, f("ADD", .457, f("MULTIPLY", klein, .226)),
             f("ADD", klein, f("MULTIPLY", korrel, .47)), diep)
