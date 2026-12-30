"""Procedurele materialen. Geen archieffoto als textuur: alles komt uit knooppunten.

De kleuren zijn interpretaties (alle bronnen zijn zwart-wit); de keuzes en redenen
staan in gebouw.toml onder [kleuren].
"""
import json
import math

import bpy


class K:
    """Kleine hulp om knooppunten te maken en te verbinden."""

    def __init__(self, nt):
        self.nt = nt

    def n(self, soort, props=None, ins=None):
        node = self.nt.nodes.new(soort)
        for k, v in (props or {}).items():
            setattr(node, k, v)
        for k, v in (ins or {}).items():
            sock = node.inputs[k]
            if isinstance(v, bpy.types.NodeSocket):
                self.nt.links.new(v, sock)
            else:
                sock.default_value = v
        return node

    def math(self, op, a, b=None, klem=False):
        ins = {0: a}
        if b is not None:
            ins[1] = b
        return self.n("ShaderNodeMath", {"operation": op, "use_clamp": klem}, ins).outputs[0]

    def mix(self, fac, a, b, soort="MIX"):
        n = self.n("ShaderNodeMix", {"data_type": "RGBA", "blend_type": soort}, {0: fac, 6: a, 7: b})
        return n.outputs[2]

    def ramp(self, fac, p0, p1):
        return self.n("ShaderNodeMapRange", {"clamp": True}, {0: fac, 1: p0, 2: p1, 3: 0.0, 4: 1.0}).outputs[0]


def _basis(naam):
    m = bpy.data.materials.new(naam)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    uit = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], uit.inputs[0])
    return m, K(nt), b


def _gevelcoord(k, plat=False):
    """(u, v): u = x + y langs de gevel (op een schuin vlak langs het vlak zelf), v = z. Voor de grond: (x, y)."""
    pos = k.n("ShaderNodeNewGeometry").outputs["Position"]
    s = k.n("ShaderNodeSeparateXYZ", ins={0: pos})
    if plat:
        return k.n("ShaderNodeCombineXYZ", ins={0: s.outputs[0], 1: s.outputs[1], 2: 0.0}).outputs[0], s
    u = k.math("ADD", s.outputs[0], s.outputs[1])
    # Op een schuin vlak (een achtkante of ronde toren) rekt x + y de stenen uit, of blijft hij overal gelijk zodat de
    # stootvoegen verdwijnen. Daar loopt u langs de horizontale raaklijn van het vlak zelf.
    n = k.n("ShaderNodeSeparateXYZ", ins={0: k.n("ShaderNodeNewGeometry").outputs["True Normal"]})
    nx, ny = n.outputs[0], n.outputs[1]
    prod = k.math("MULTIPLY", nx, ny)
    langs = k.math("SUBTRACT", k.math("MULTIPLY", s.outputs[0], k.math("ABSOLUTE", ny)),
                   k.math("MULTIPLY", k.math("MULTIPLY", s.outputs[1], k.math("ABSOLUTE", nx)), k.math("SIGN", prod)))
    schuin = k.math("GREATER_THAN", k.math("ABSOLUTE", prod), 0.05)
    u = k.math("ADD", k.math("MULTIPLY", u, k.math("SUBTRACT", 1.0, schuin)), k.math("MULTIPLY", langs, schuin))
    return k.n("ShaderNodeCombineXYZ", ins={0: u, 1: s.outputs[2], 2: 0.0}).outputs[0], s


def _vuil(k, vec, s, sterkte=0.5, strepen=True):
    """Factor 0..1 voor roet en regenstrepen: verticale strepen plus vlekken, meer bij de grond."""
    schaal = k.n("ShaderNodeVectorMath", {"operation": "MULTIPLY"}, {0: vec, 1: (3.0, 0.22, 1.0)}).outputs[0]
    streep = k.n("ShaderNodeTexNoise", ins={"Vector": schaal, "Scale": 1.0, "Detail": 5.0, "Roughness": 0.6}).outputs[0]
    vlek = k.n("ShaderNodeTexNoise", ins={"Vector": vec, "Scale": 0.35, "Detail": 4.0, "Roughness": 0.55}).outputs[0]
    f = k.math("ADD", k.ramp(streep, 0.42, 0.78), k.math("MULTIPLY", k.ramp(vlek, 0.4, 0.75), 0.6))
    voet = k.ramp(s.outputs[2], 2.2, 0.0)
    f = k.math("ADD", f, k.math("MULTIPLY", voet, 0.7))
    # roet blijft zitten in hoeken en onder lijsten en dorpels, waar de regen niet komt
    ao = k.n("ShaderNodeAmbientOcclusion", {"samples": 6}, {"Distance": 0.7}).outputs["AO"]
    f = k.math("ADD", f, k.math("MULTIPLY", k.ramp(ao, 0.95, 0.45), 1.3))
    return k.math("MULTIPLY", f, sterkte, klem=True)


# Het noorden in modelassen: de lengteas van het gebouw (+X) wijst naar 14 graden, het plein ligt bij -Y.
NOORD = (0.97, 0.24, 0.0)


def _ruis(k, vec, schaal, detail=3.0, ruw=0.55, vervorming=0.0):
    return k.n("ShaderNodeTexNoise", ins={"Vector": vec, "Scale": schaal, "Detail": detail, "Roughness": ruw, "Distortion": vervorming}).outputs[0]


def _per_steen(k, vec, breed, hoog, offset=0.5):
    """Een willekeurig getal 0..1 per steen, lei of ruit: dezelfde indeling als het patroon zelf."""
    t = k.n("ShaderNodeTexBrick", {"offset": offset}, {"Vector": vec, "Color1": (0, 0, 0, 1), "Color2": (1, 1, 1, 1), "Mortar": (0.5, 0.5, 0.5, 1),
                                                       "Scale": 1.0, "Mortar Size": 0.0, "Bias": 0.0, "Brick Width": breed, "Row Height": hoog})
    return k.n("ShaderNodeRGBToBW", ins={0: t.outputs[0]}).outputs[0]


def _alg(k, vec, s, sterkte=1.0):
    """Groene aanslag: op vlakken die naar het noorden kijken en onderaan bij de plint, in vlekken."""
    geo = k.n("ShaderNodeNewGeometry")
    dot = k.n("ShaderNodeVectorMath", {"operation": "DOT_PRODUCT"}, {0: geo.outputs["Normal"], 1: NOORD}).outputs["Value"]
    noord = k.ramp(dot, 0.1, 0.8)
    voet = k.ramp(s.outputs[2], 1.5, 0.05)
    vlek = k.ramp(_ruis(k, vec, 0.7, 5.0, 0.65), 0.38, 0.72)
    f = k.math("ADD", k.math("MULTIPLY", noord, 0.55), k.math("MULTIPLY", voet, 0.5))
    return k.math("MULTIPLY", k.math("MULTIPLY", f, vlek), sterkte, klem=True)


def _uitloging(k, vec):
    """Lichte, verticale banen waar regenwater het roet heeft afgespoeld en kalk heeft achtergelaten."""
    schaal = k.n("ShaderNodeVectorMath", {"operation": "MULTIPLY"}, {0: vec, 1: (1.7, 0.12, 1.0)}).outputs[0]
    return k.ramp(_ruis(k, schaal, 1.0, 4.0, 0.6), 0.62, 0.8)


STEEN_M = (0.22, 0.0625)                 # lengte van een steen en hoogte van een laag, met voeg
VERBAND_STENEN, VERBAND_LAGEN = 4, 8     # in één eenheid van de UV-laag "Verband"
VERBAND_M = (VERBAND_STENEN * STEEN_M[0], VERBAND_LAGEN * STEEN_M[1])


def baksteen(naam="baksteen", k1=(0.30, 0.085, 0.05, 1), k2=(0.40, 0.13, 0.075, 1), voeg=(0.22, 0.2, 0.17, 1), roet=0.55,
             herstel=(0.42, 0.15, 0.085, 1), alg=(0.07, 0.10, 0.045, 1), verband=None):
    """Handvormsteen: elke steen een eigen tint en glans, bakplekken, golvende lagen, ongelijke voegen,
    een enkele beschadigde hoek en plekken die met een andere steen zijn hersteld.

    Met verband (de naam van een UV-laag) ligt dezelfde steen om een vorm binnen, zoals de ribben van het gewelf in de
    hal. Eén eenheid van die laag is VERBAND_STENEN stenen breed en VERBAND_LAGEN lagen hoog (interieur_detail.metsel).
    Regen, groene aanslag en herstelde lappen zijn er dan niet."""
    m, k, b = _basis(naam)
    vec, s = _gevelcoord(k)
    if verband:
        # in de UV-laag verspringen de oneven lagen, in het steenpatroon van Blender de even: een halve steen opzij
        v2 = k.n("ShaderNodeVectorMath", {"operation": "MULTIPLY_ADD"},
                 {0: k.n("ShaderNodeUVMap", {"uv_map": verband}).outputs[0], 1: (VERBAND_M[0], VERBAND_M[1], 1.0), 2: (STEEN_M[0] / 2, 0.0, 0.0)}).outputs[0]
    else:
        # de lagen golven een fractie
        uv = k.n("ShaderNodeSeparateXYZ", ins={0: vec})
        golf = k.math("MULTIPLY", k.math("SUBTRACT", _ruis(k, vec, 0.4, 2.0), 0.5), 0.014)
        golf.node.name = "golf"          # de three.js-kijker zet hem op nul en golft zelf (three_uitvoer.losse_stenen)
        v2 = k.n("ShaderNodeCombineXYZ", ins={0: uv.outputs[0], 1: k.math("ADD", uv.outputs[1], golf), 2: 0.0}).outputs[0]
    # de voeg is niet overal even breed
    voegmaat = k.math("ADD", 0.0042, k.math("MULTIPLY", _ruis(k, vec, 2.6, 2.0), 0.0045))
    t = k.n("ShaderNodeTexBrick", {"offset": 0.5}, {"Vector": v2, "Color1": k1, "Color2": k2, "Mortar": voeg, "Scale": 1.0,
                                                    "Mortar Size": voegmaat, "Mortar Smooth": 0.35, "Bias": 0.0, "Brick Width": 0.22, "Row Height": 0.0625})
    r = _per_steen(k, v2, 0.22, 0.0625)
    kleur = t.outputs[0]
    # donkere, hard gebakken stenen en een enkele bleke steen
    hard = k.ramp(r, 0.86, 0.96)
    kleur = k.mix(k.math("MULTIPLY", hard, 0.75), kleur, (0.075, 0.032, 0.036, 1))
    kleur = k.mix(k.math("MULTIPLY", k.ramp(r, 0.09, 0.02), 0.55), kleur, (0.50, 0.21, 0.10, 1))
    # bakplekken en korrel binnen de steen
    plek = _ruis(k, v2, 15.0, 2.0)
    kleur = k.mix(k.math("MULTIPLY", k.ramp(plek, 0.56, 0.8), 0.3), kleur, (0.10, 0.045, 0.04, 1))
    korrel = _ruis(k, v2, 70.0, 3.0)
    kleur = k.mix(k.math("MULTIPLY", k.ramp(korrel, 0.3, 0.8), 0.22), kleur, (0.12, 0.05, 0.035, 1))
    # partijen steen: grote, vage tintverschillen
    partij = _ruis(k, vec, 0.18, 3.0, 0.6)
    kleur = k.mix(k.math("MULTIPLY", k.ramp(partij, 0.35, 0.75), 0.32), kleur, (0.09, 0.03, 0.022, 1))
    # herstelde plekken: een lap van een paar meter in een iets andere, schonere steen
    lap = 0.0 if verband else k.ramp(_ruis(k, vec, 0.11, 1.0, 0.4, 0.6), 0.665, 0.685)
    kleur = k.mix(k.math("MULTIPLY", lap, 0.6), kleur, k.mix(r, herstel, tuple(x * 0.8 for x in herstel[:3]) + (1,)))
    # beschadigde hoeken: schaars, een lichtere breuk
    cel = k.n("ShaderNodeTexVoronoi", {"feature": "F1"}, {"Vector": v2, "Scale": 9.0}).outputs["Distance"]
    schaars = k.ramp(_ruis(k, v2, 1.7, 1.0), 0.66, 0.7)
    breuk = k.math("MULTIPLY", k.ramp(cel, 0.11, 0.05), schaars)
    kleur = k.mix(k.math("MULTIPLY", breuk, 0.7), kleur, (0.33, 0.14, 0.085, 1))
    # de voeg terugzetten: grijs met vlekken, lichter in de herstelde plekken
    voegkleur = k.mix(_ruis(k, vec, 5.0, 2.0), voeg, tuple(x * 0.6 for x in voeg[:3]) + (1,))
    voegkleur = k.mix(k.math("MULTIPLY", lap, 0.5), voegkleur, (0.42, 0.40, 0.36, 1))
    kleur = k.mix(t.outputs[1], kleur, voegkleur)
    # vuil waar de regen niet komt, schoon waar het afspoelt, groen aan de noordkant en bij de plint
    v = _vuil(k, vec, s, roet)
    if not verband:
        schoon = k.math("MULTIPLY", _uitloging(k, vec), 0.55)
        v = k.math("MULTIPLY", v, k.math("SUBTRACT", 1.0, schoon))
    kleur = k.mix(v, kleur, (0.035, 0.03, 0.028, 1))
    if not verband:
        kleur = k.mix(k.math("MULTIPLY", _alg(k, vec, s), 0.5), kleur, alg)
    k.nt.links.new(kleur, b.inputs["Base Color"])
    ruw = k.math("SUBTRACT", k.math("ADD", 0.7, k.math("MULTIPLY", r, 0.22)), k.math("MULTIPLY", hard, 0.3))
    k.nt.links.new(ruw, b.inputs["Roughness"])
    m.diffuse_color = tuple((a + c) * 0.42 for a, c in zip(k1[:3], k2[:3])) + (1,)
    # reliëf: de voeg ligt terug, niet overal even diep; stenen steken ongelijk uit
    diep = k.math("ADD", 0.55, k.math("MULTIPLY", _ruis(k, vec, 3.5, 2.0), 0.9))
    h = k.math("MULTIPLY", k.math("SUBTRACT", 1.0, t.outputs[1]), diep)
    h = k.math("ADD", h, k.math("MULTIPLY", r, 0.25))
    h = k.math("ADD", h, k.math("MULTIPLY", korrel, 0.08))
    h = k.math("SUBTRACT", h, k.math("MULTIPLY", breuk, 0.8))
    bump = k.n("ShaderNodeBump", ins={"Strength": 0.4, "Distance": 0.012, "Height": h})
    k.nt.links.new(bump.outputs[0], b.inputs["Normal"])
    return m


def natuursteen(naam="natuursteen", kleur=(0.60, 0.54, 0.43, 1), roet=0.75, ruw=0.7, alg=(0.075, 0.105, 0.045, 1)):
    """Natuursteen: verweerd, met afwateringsstrepen, roet onder lijsten en groene aanslag."""
    m, k, b = _basis(naam)
    vec, s = _gevelcoord(k)
    fijn = _ruis(k, vec, 9.0, 5.0, 0.6)
    c = k.mix(k.ramp(fijn, 0.3, 0.8), kleur, tuple(x * 0.72 for x in kleur[:3]) + (1,))
    # aders en verkleuring in de steen
    ader = _ruis(k, vec, 1.6, 4.0, 0.7, 1.2)
    c = k.mix(k.math("MULTIPLY", k.ramp(ader, 0.5, 0.75), 0.25), c, tuple(x * 0.55 for x in kleur[:3]) + (1,))
    v = _vuil(k, vec, s, roet)
    schoon = k.math("MULTIPLY", _uitloging(k, vec), 0.7)
    v = k.math("MULTIPLY", v, k.math("SUBTRACT", 1.0, schoon))
    c = k.mix(v, c, (0.07, 0.065, 0.06, 1))
    c = k.mix(k.math("MULTIPLY", schoon, 0.25), c, tuple(min(1.0, x * 1.25) for x in kleur[:3]) + (1,))
    c = k.mix(k.math("MULTIPLY", _alg(k, vec, s), 0.65), c, alg)
    k.nt.links.new(c, b.inputs["Base Color"])
    k.nt.links.new(k.math("ADD", ruw - 0.08, k.math("MULTIPLY", fijn, 0.2)), b.inputs["Roughness"])
    m.diffuse_color = tuple(x * 0.8 for x in kleur[:3]) + (1,)
    put = k.ramp(_ruis(k, vec, 40.0, 2.0), 0.62, 0.75)      # putjes van verwering
    h = k.math("SUBTRACT", fijn, k.math("MULTIPLY", put, 0.6))
    bump = k.n("ShaderNodeBump", ins={"Strength": 0.22, "Distance": 0.01, "Height": h})
    k.nt.links.new(bump.outputs[0], b.inputs["Normal"])
    return m


LEI_DONKER, LEI_LICHT = (0.021, 0.024, 0.030, 1), (0.031, 0.035, 0.042, 1)


def leispits(naam="lei_spits", donker=LEI_DONKER, licht=LEI_LICHT, lap=(0.06, 0.064, 0.072, 1),
             mos=(0.04, 0.055, 0.03, 1), breed=0.20, rij=0.11, spits=None, lappen=0.0, rijen=None):
    """Leien dak: oude natuurleien in rijen, elke lei net anders. Gemaakt voor de torenspitsen (F7), nu
    op alle leien daken (`lei`, `luifeldak`).

    Zonder `spits` liggen de leien per vlak (de spitsjes van de dakkapelletjes). Met `spits` (een dict uit
    bouwlib/torens/spits.py: as, naad, dakvoet z0, hoogte H, straal- en normaalprofiel, achtkant) kent het
    materiaal de toren: de vlakken van een spits delen geen hoekpunten, dus Blender kan ze niet glad arceren,
    en daarom rekent de shader zelf een gladde normaal uit het profiel. Bij een ronde spits ook rondom (de
    facetranden verdwijnen) en liggen de leien rond de as, met per rij een heel aantal leien dat naar boven
    afneemt, zoals bij een kegeldak; bij de achtkante alleen in de hoogte, de graten blijven scherp.

    Op GN8177 is de spits donker en mat, met een fijne, onrustige structuur en hier en daar een lichtere
    vervangen lei. De leien liggen per vlak: u loopt horizontaal langs het vlak (uit de eigen normaal), v is
    de afstand langs de helling (de hoogte gedeeld door de sinus van de helling), zodat de rijen rondom op
    gelijke hoogte doorlopen en een lei op een flauw vlak niet uitrekt. Met `rijen` (dict z0, stap) valt
    elke rij op een vaste hoogte: zo houdt de luifel de 23 rijen die op GN11219 zijn geteld.

    `lappen` (0..1): herstellappen, zoals op GN8177 en GN8178 (WA5, gebouw.toml): wolken van lichtere,
    nieuwere leien tussen de oude, elke lap opgebouwd uit hele leien. De donkere en lichte kleur mogen
    anders zijn dan die van de spits; de afgeleide tinten (splijtvlakken, vlekken) schuiven dan mee.

    Opbouw zoals in tegel- en dakgeneratoren gebruikelijk (een eigen nummer per lei, daaruit alle variatie):
    - rijen van 0,11 m, licht golvend; leien van wisselende breedte (0,6-1,4 maal 0,20 m), de voegen
      verspringen willekeurig (leien van gemengde breedte);
    - per lei een eigen dikte, kanteling en toon, een onderrand die niet precies op de lijn ligt en rafelt,
      en bij ongeveer een op de acht leien een afgebroken hoek; daar is de lei eronder te zien, in de schaduw;
    - een gespleten, golvend oppervlak (de splijtvlakken van de lei);
    - grote, zachte vlekken in toon en ruwheid, regenstrepen en wat aanslag op het noorden.
    Maat en kleur zijn C: de arcering op 959-3205 komt op ongeveer dezelfde rijhoogte; de foto's zijn zwart-wit."""
    m, k, b = _basis(naam)
    M = k.math
    geo = k.n("ShaderNodeNewGeometry")
    s = k.n("ShaderNodeSeparateXYZ", ins={0: geo.outputs["Position"]})
    n = k.n("ShaderNodeSeparateXYZ", ins={0: geo.outputs["True Normal"]})
    raak = k.n("ShaderNodeCombineXYZ", ins={0: M("MULTIPLY", n.outputs[1], -1.0), 1: n.outputs[0], 2: 0.0}).outputs[0]
    raak = k.n("ShaderNodeVectorMath", {"operation": "NORMALIZE"}, {0: raak}).outputs[0]
    u = k.n("ShaderNodeVectorMath", {"operation": "DOT_PRODUCT"}, {0: geo.outputs["Position"], 1: raak}).outputs["Value"]
    xyz = lambda a, b_, c=0.0: k.n("ShaderNodeCombineXYZ", ins={0: a, 1: b_, 2: c}).outputs[0]
    rond = spits is not None and not spits["achtkant"]
    if rond:
        # hoek rond de as, met de naad (±pi) aan de kant die je niet ziet
        cx, cy = spits["as"]
        dx, dy = M("SUBTRACT", s.outputs[0], cx), M("SUBTRACT", s.outputs[1], cy)
        fi = spits["naad"] - math.pi
        dxr = M("ADD", M("MULTIPLY", dx, math.cos(fi)), M("MULTIPLY", dy, math.sin(fi)))
        dyr = M("SUBTRACT", M("MULTIPLY", dy, math.cos(fi)), M("MULTIPLY", dx, math.sin(fi)))
        hoek = M("ARCTAN2", dyr, dxr)
        rho = M("SQRT", M("ADD", M("MULTIPLY", dx, dx), M("MULTIPLY", dy, dy)))
        u = M("MULTIPLY", hoek, rho)
    if spits:
        zv = s.outputs[2]
    elif rijen:
        zv = M("MULTIPLY", M("SUBTRACT", s.outputs[2], rijen["z0"]), rij / rijen["stap"])
    else:
        sin = M("SQRT", M("ADD", M("MULTIPLY", n.outputs[0], n.outputs[0]), M("MULTIPLY", n.outputs[1], n.outputs[1])))
        zv = M("DIVIDE", s.outputs[2], M("MAXIMUM", sin, 0.25))
    vec = xyz(u, zv)
    helder = (sum(donker[:3]) + sum(licht[:3])) / (sum(LEI_DONKER[:3]) + sum(LEI_LICHT[:3]))

    def tint(*c):
        return tuple(x * helder for x in c) + (1,)

    def hash3(a, b_, c):
        return k.n("ShaderNodeTexWhiteNoise", {"noise_dimensions": "3D"}, {"Vector": xyz(a, b_, c)})

    # rijen, niet volmaakt recht
    v = M("ADD", zv, M("MULTIPLY", M("SUBTRACT", _ruis(k, vec, 1.3, 2.0), 0.5), 0.014))
    vr = M("DIVIDE", v, rij)
    i = M("FLOOR", vr)
    y = M("SUBTRACT", vr, i)                       # 0 aan de onderrand van de rij, 1 bovenaan
    # per rij een willekeurige verspringing, per voeg een willekeurige plek: leien van gemengde breedte
    off = M("ADD", M("MULTIPLY", i, 0.5), M("MULTIPLY", M("SUBTRACT", hash3(i, 0.0, 7.0).outputs["Value"], 0.5), 0.4))
    if rond:
        # per rij een heel aantal leien rondom, naar de straal halverwege de rij: geen naad in het patroon
        t_rij = k.ramp(M("MULTIPLY", M("ADD", i, 0.5), rij), spits["z0"], spits["z0"] + spits["H"])
        r_rij = M("MULTIPLY", _kromme(k, t_rij, spits["straal"]), spits["R0"])
        N = M("MAXIMUM", 3.0, M("ROUND", M("DIVIDE", M("MULTIPLY", r_rij, 2 * math.pi), breed)))
        x = M("ADD", M("MULTIPLY", M("ADD", M("DIVIDE", hoek, 2 * math.pi), 0.5), N), off)
        lb = M("DIVIDE", M("MULTIPLY", rho, 2 * math.pi), N)        # breedte van een lei hier (m)
        nr = lambda jj: M("SUBTRACT", jj, M("MULTIPLY", N, M("FLOOR", M("DIVIDE", jj, N))))
    else:
        x = M("ADD", M("DIVIDE", u, breed), off)
        lb = breed
        nr = lambda jj: jj
    j0 = M("FLOOR", x)
    f = M("SUBTRACT", x, j0)

    def voeg(jj):
        """Plek van de linkervoeg van lei jj, in leibreedten ten opzichte van jj (± 0,2)."""
        return M("MULTIPLY", M("SUBTRACT", hash3(i, nr(jj), 1.0).outputs["Value"], 0.5), 0.4)
    d1 = voeg(M("ADD", j0, 1.0))
    j = M("ADD", M("SUBTRACT", j0, M("LESS_THAN", f, voeg(j0))), M("GREATER_THAN", f, M("ADD", 1.0, d1)))
    L = M("ADD", j, voeg(j))
    R = M("ADD", M("ADD", j, 1.0), voeg(M("ADD", j, 1.0)))
    dl = M("MULTIPLY", M("SUBTRACT", x, L), lb)             # afstand tot de linkervoeg (m)
    dr = M("MULTIPLY", M("SUBTRACT", R, x), lb)             # tot de rechtervoeg
    sl = M("DIVIDE", M("SUBTRACT", x, L), M("SUBTRACT", R, L))   # 0..1 over de lei
    zb = M("MULTIPLY", y, rij)                               # hoogte boven de onderrand (m)
    jn = nr(j)
    kl = k.n("ShaderNodeSeparateColor", ins={0: hash3(i, jn, 2.0).outputs["Color"]})
    r_toon, r_dik, r_rand = kl.outputs[0], kl.outputs[1], kl.outputs[2]
    r_hoek = hash3(i, jn, 3.0).outputs["Value"]
    r_los = hash3(i, jn, 4.0).outputs["Value"]

    # onderrand: per lei iets hoger of lager, en rafelig; afgebroken hoeken bij ongeveer een op de acht
    rafel = M("MULTIPLY", M("SUBTRACT", _ruis(k, xyz(u, M("MULTIPLY", i, 3.1)), 22.0, 3.0, 0.6), 0.5), 0.010)
    rand = M("MAXIMUM", 0.0, M("ADD", M("MULTIPLY", M("SUBTRACT", r_rand, 0.35), 0.014), rafel))
    hoek_l = M("MULTIPLY", k.ramp(r_hoek, 0.93, 1.0), 0.03)
    hoek_r = M("MULTIPLY", k.ramp(M("FRACT", M("MULTIPLY", r_hoek, 13.7)), 0.94, 1.0), 0.03)
    onder = M("MAXIMUM", M("LESS_THAN", zb, rand),
              M("MAXIMUM", M("LESS_THAN", M("ADD", dl, zb), hoek_l), M("LESS_THAN", M("ADD", dr, zb), hoek_r)))
    voegje = M("LESS_THAN", M("MINIMUM", dl, dr), M("ADD", 0.001, M("MULTIPLY", r_rand, 0.0015)))
    gat = M("MAXIMUM", onder, voegje)                         # 1 = hier zie je de lei eronder, in de schaduw

    # gespleten oppervlak: golvend, langs de lei uitgerekt
    splijt = _ruis(k, xyz(M("MULTIPLY", u, 2.5), M("MULTIPLY", v, 9.0), M("MULTIPLY", r_dik, 10.0)), 3.0, 4.0, 0.62)
    # groot: zachte vlekken in toon en ruwheid
    groot = k.ramp(_ruis(k, vec, 0.35, 3.0, 0.55), 0.3, 0.75)

    # kleur per lei, met een enkele vervangen (lichter, blauwer) of verkleurde lei
    c = k.mix(k.math("POWER", r_toon, 1.3), donker, licht)
    c = k.mix(M("MULTIPLY", k.ramp(r_dik, 0.82, 1.0), 0.5), c, tint(0.034, 0.030, 0.037))   # paarsig
    c = k.mix(M("MULTIPLY", k.ramp(r_los, 0.975, 0.992), 0.85), c, lap)
    nieuw = None
    if lappen > 0:
        # herstellappen: de kans dat een lei vervangen is volgt een wolk over het dak, gemeten in het midden
        # van de lei, zodat een lap uit hele leien bestaat; daarbuiten hier en daar een losse nieuwe lei
        midden = xyz(M("MULTIPLY", M("SUBTRACT", M("MULTIPLY", M("ADD", L, R), 0.5), off), lb),
                     M("MULTIPLY", M("ADD", i, 0.5), rij), 0.0)
        wolk = k.ramp(_ruis(k, midden, 0.55, 3.0, 0.6), 0.48, 0.68)
        kans = M("ADD", 0.07, M("MULTIPLY", wolk, 0.6))
        r_lap = hash3(i, jn, 5.0).outputs["Value"]
        nieuw = M("MULTIPLY", M("LESS_THAN", r_lap, kans), lappen)
        r_ntoon = M("FRACT", M("MULTIPLY", r_lap, 17.3))
        nkleur = k.mix(r_ntoon, tuple(x * 0.65 for x in lap[:3]) + (1,), tuple(x * 1.35 for x in lap[:3]) + (1,))
        c = k.mix(nieuw, c, nkleur)
    c = k.mix(M("MULTIPLY", k.ramp(splijt, 0.5, 0.78), 0.3), c, tint(0.042, 0.046, 0.053))
    c = k.mix(M("MULTIPLY", k.ramp(splijt, 0.45, 0.22), 0.35), c, tint(0.012, 0.013, 0.016))
    c = k.mix(M("MULTIPLY", groot, 0.35), c, tint(0.030, 0.032, 0.034))
    # schaduw onder de onderrand van de rij erboven, en in de gaten
    c = k.mix(M("MULTIPLY", k.ramp(y, 0.80, 1.0), 0.5), c, tint(0.004, 0.004, 0.005))
    c = k.mix(M("MULTIPLY", onder, 0.6), c, tint(0.007, 0.008, 0.010))
    c = k.mix(M("MULTIPLY", voegje, 0.25), c, tint(0.006, 0.007, 0.008))
    c = k.mix(_vuil(k, vec, s, 0.2), c, tint(0.017, 0.019, 0.017))
    c = k.mix(M("MULTIPLY", _alg(k, vec, s, 1.2), 0.35), c, mos)
    k.nt.links.new(c, b.inputs["Base Color"])
    ruw = M("ADD", 0.48, M("ADD", M("MULTIPLY", r_dik, 0.3), M("MULTIPLY", groot, 0.12)))
    if nieuw is not None:
        ruw = M("SUBTRACT", ruw, M("MULTIPLY", nieuw, 0.1))       # nieuwe lei: gladder, nog niet verweerd
    k.nt.links.new(M("ADD", ruw, M("MULTIPLY", gat, 0.2)), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.35
    m.diffuse_color = tuple((a + c_) * 0.5 for a, c_ in zip(donker[:3], licht[:3])) + (1,)

    # hoogte: dikte per lei, de onderrand steekt uit, elke lei iets gekanteld, gespleten oppervlak
    h = M("ADD", M("MULTIPLY", r_dik, 0.35), M("MULTIPLY", M("SUBTRACT", 1.0, y), 0.6))
    h = M("ADD", h, M("MULTIPLY", M("SUBTRACT", sl, 0.5), M("MULTIPLY", M("SUBTRACT", r_toon, 0.5), 0.7)))
    h = M("ADD", h, M("MULTIPLY", M("SUBTRACT", y, 0.5), M("MULTIPLY", M("SUBTRACT", r_rand, 0.5), 0.6)))
    h = M("ADD", h, M("MULTIPLY", splijt, 0.18))
    h = M("MULTIPLY", h, M("SUBTRACT", 1.0, onder))        # de voegjes alleen in de kleur: geen glimrand
    bump = k.n("ShaderNodeBump", ins={"Strength": 0.55, "Distance": 0.005, "Height": h})
    if spits:
        # gladde normaal: helling uit het profiel, richting rond de as (rond) of van het vlak (achtkant)
        nz = _kromme(k, k.ramp(s.outputs[2], spits["z0"], spits["z0"] + spits["H"]), spits["nz"])
        if rond:
            hx, hy = M("DIVIDE", dx, rho), M("DIVIDE", dy, rho)
        else:
            hn = k.n("ShaderNodeVectorMath", {"operation": "NORMALIZE"}, {0: xyz(n.outputs[0], n.outputs[1])}).outputs[0]
            hs_ = k.n("ShaderNodeSeparateXYZ", ins={0: hn})
            hx, hy = hs_.outputs[0], hs_.outputs[1]
        hz = M("SQRT", M("SUBTRACT", 1.0, M("MULTIPLY", nz, nz)))
        k.nt.links.new(xyz(M("MULTIPLY", hx, hz), M("MULTIPLY", hy, hz), nz), bump.inputs["Normal"])
    # en het hele vlak niet volmaakt vlak: flauwe golving over een halve meter
    bolling = k.n("ShaderNodeBump", ins={"Strength": 0.25, "Distance": 0.02, "Height": _ruis(k, vec, 1.8, 2.0), "Normal": bump.outputs[0]})
    k.nt.links.new(bolling.outputs[0], b.inputs["Normal"])
    return m


def lei3d(naam, donker=LEI_DONKER, licht=LEI_LICHT, lap=(0.06, 0.064, 0.072, 1), mos=(0.04, 0.055, 0.03, 1), lappen=0.0,
          variatie=1.0):
    """De echte leien (bouwlib/leien.py): elke lei is geometrie, dus vorm, kanteling, rand en schaduw zijn echt.
    Dit materiaal geeft alleen kleur, glans en het gespleten oppervlak, per lei uit drie willekeurige getallen
    (lei_r) en het midden (lei_m) op de instantie of het vlak; zelfde kleuren en lappen als leispits.
    Mat (weinig glans, ruw), zoals verweerde lei; variatie (0..1) tempert het verschil tussen de leien."""
    m, k, b = _basis(naam)
    M = k.math
    xyz = lambda a, b_, c=0.0: k.n("ShaderNodeCombineXYZ", ins={0: a, 1: b_, 2: c}).outputs[0]

    def attr(nm):
        # instanties lezen het attribuut van de instantie, afgesneden leien dat van hun eigen vlak
        a = k.n("ShaderNodeAttribute", {"attribute_type": "INSTANCER", "attribute_name": nm}).outputs["Vector"]
        g = k.n("ShaderNodeAttribute", {"attribute_type": "GEOMETRY", "attribute_name": nm}).outputs["Vector"]
        return k.n("ShaderNodeVectorMath", {"operation": "ADD"}, {0: a, 1: g}).outputs[0]
    rr = k.n("ShaderNodeSeparateXYZ", ins={0: attr("lei_r")})
    r_toon, r_dik, r_los = rr.outputs[0], rr.outputs[1], rr.outputs[2]
    uv = k.n("ShaderNodeSeparateXYZ", ins={0: k.n("ShaderNodeUVMap", {"uv_map": "Lei"}).outputs[0]})
    u, v = uv.outputs[0], uv.outputs[1]
    vec, s = _gevelcoord(k)
    helder = (sum(donker[:3]) + sum(licht[:3])) / (sum(LEI_DONKER[:3]) + sum(LEI_LICHT[:3]))

    def tint(*c):
        return tuple(x * helder for x in c) + (1,)

    # gespleten oppervlak, per lei een ander stuk van de ruis en langs de lei uitgerekt
    splijt = _ruis(k, xyz(M("ADD", M("MULTIPLY", u, 2.5), M("MULTIPLY", r_toon, 10.0)), M("MULTIPLY", v, 9.0),
                          M("MULTIPLY", r_dik, 10.0)), 3.0, 4.0, 0.62)
    groot = k.ramp(_ruis(k, vec, 0.35, 3.0, 0.55), 0.3, 0.75)
    c = k.mix(M("ADD", M("MULTIPLY", M("POWER", r_toon, 1.3), variatie), 0.5 * (1 - variatie)), donker, licht)
    c = k.mix(M("MULTIPLY", k.ramp(r_dik, 0.82, 1.0), 0.5 * variatie), c, tint(0.034, 0.030, 0.037))   # paarsig
    c = k.mix(M("MULTIPLY", k.ramp(r_los, 0.975, 0.992), 0.85 * variatie), c, lap)
    nieuw = None
    if lappen > 0:
        # herstellappen: wolken van nieuwere, lichtere leien (WA5), gemeten in het midden van de lei
        wolk = k.ramp(_ruis(k, attr("lei_m"), 0.55, 3.0, 0.6), 0.48, 0.68)
        kans = M("ADD", 0.05, M("MULTIPLY", wolk, 0.5))
        nieuw = M("MULTIPLY", M("LESS_THAN", M("FRACT", M("MULTIPLY", r_los, 7.31)), kans), lappen)
        nkleur = k.mix(M("FRACT", M("MULTIPLY", r_los, 17.3)), tuple(x * 0.75 for x in lap[:3]) + (1,),
                       tuple(x * 1.1 for x in lap[:3]) + (1,))
        c = k.mix(nieuw, c, nkleur)
    c = k.mix(M("MULTIPLY", k.ramp(splijt, 0.5, 0.78), 0.3 * variatie), c, tint(0.042, 0.046, 0.053))
    c = k.mix(M("MULTIPLY", k.ramp(splijt, 0.45, 0.22), 0.35 * variatie), c, tint(0.012, 0.013, 0.016))
    c = k.mix(M("MULTIPLY", groot, 0.35), c, tint(0.030, 0.032, 0.034))
    c = k.mix(_vuil(k, vec, s, 0.2), c, tint(0.017, 0.019, 0.017))
    c = k.mix(M("MULTIPLY", _alg(k, vec, s, 1.2), 0.35), c, mos)
    k.nt.links.new(c, b.inputs["Base Color"])
    ruw = M("ADD", 0.68, M("ADD", M("MULTIPLY", r_dik, 0.16 * variatie), M("MULTIPLY", groot, 0.1)))
    if nieuw is not None:
        ruw = M("SUBTRACT", ruw, M("MULTIPLY", nieuw, 0.06))
    k.nt.links.new(ruw, b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.18
    m.diffuse_color = tuple((a + c_) * 0.5 for a, c_ in zip(donker[:3], licht[:3])) + (1,)
    fijn = _ruis(k, xyz(M("MULTIPLY", u, 40.0), M("MULTIPLY", v, 40.0), M("MULTIPLY", r_toon, 5.0)), 1.0, 3.0, 0.6)
    bump = k.n("ShaderNodeBump", ins={"Strength": 0.15, "Distance": 0.001,
                                      "Height": M("ADD", splijt, M("MULTIPLY", fijn, 0.15))})
    k.nt.links.new(bump.outputs[0], b.inputs["Normal"])
    return m


def _kromme(k, waarde, punten):
    """Float Curve door de punten (x, y), beide 0..1: een tabel van het profiel in de shader."""
    node = k.n("ShaderNodeFloatCurve", ins={"Factor": 1.0, "Value": waarde})
    c = node.mapping.curves[0]
    c.points[0].location = punten[0]
    c.points[1].location = punten[-1]
    for p in punten[1:-1]:
        c.points.new(*p)
    node.mapping.update()
    return node.outputs[0]


def glas(naam="glas", lood=False, doorzichtig=False):
    """Oud getrokken glas: het golft licht, elke ruit spiegelt iets anders, een enkele ruit is dof of vuil."""
    m, k, b = _basis(naam)
    vec, s = _gevelcoord(k)
    breed, hoog = 0.16, 0.16
    is_lood = None
    if lood:
        # het zeskantige glas-in-lood van de hal (interieur_materialen.tegelbeeld), op de UV-laag 'Ruit'
        beeld = bpy.data.images.get("Patroon_matglas")
        if beeld is None:
            from . import interieur_materialen
            beeld = interieur_materialen.tegelbeeld("matglas")
        patroon = k.n("ShaderNodeTexImage", {"image": beeld}, {0: k.n("ShaderNodeUVMap", {"uv_map": "Ruit"}).outputs[0]})
        r = k.n("ShaderNodeRGBToBW", ins={0: patroon.outputs[0]}).outputs[0]      # per ruitje een andere tint
        is_lood = k.math("LESS_THAN", r, 0.06)
    else:
        # blank glas: de roeden zijn geometrie en vallen niet samen met een raster, dus hier loopt het
        # verschil tussen de ruiten vloeiend (elke meter een ander stuk van de golving)
        r = _ruis(k, vec, 0.9, 1.0)
    # per ruit een ander stuk van de golving: verschuif het ruisveld met het getal van de ruit. Niet bij blank glas: daar verandert
    # dat getal vloeiend, en de verschuiving trekt de golving dan samen tot fijne ringen die je op de perrondeuren van dichtbij ziet.
    schuif = vec if not lood else k.n("ShaderNodeVectorMath", {"operation": "ADD"}, {0: vec, 1: k.n("ShaderNodeCombineXYZ", ins={0: k.math("MULTIPLY", r, 37.0), 1: k.math("MULTIPLY", r, 91.0), 2: 0.0}).outputs[0]}).outputs[0]
    golf = _ruis(k, schuif, 2.2 if not lood else 7.0, 1.0, 0.5, 0.8)
    bump = k.n("ShaderNodeBump", ins={"Strength": 0.09 if not lood else 0.16, "Distance": 0.03, "Height": k.math("ADD", golf, k.math("MULTIPLY", r, 0.35))})
    k.nt.links.new(bump.outputs[0], b.inputs["Normal"])
    dof = k.ramp(r, 0.86, 0.95)                               # een enkele doffe ruit
    vuil = k.math("MULTIPLY", k.ramp(_ruis(k, vec, 1.1, 3.0), 0.45, 0.8), 0.5)
    onder = k.ramp(k.math("FRACT", k.math("DIVIDE", s.outputs[2], hoog)), 0.25, 0.0)   # vuil onderin elke ruit
    aanslag = k.math("ADD", k.math("MULTIPLY", dof, 0.5), k.math("MULTIPLY", vuil, k.math("ADD", 0.25, k.math("MULTIPLY", onder, 0.5))), klem=True)
    if lood:
        basis = k.mix(is_lood, (0.04, 0.05, 0.05, 1), (0.03, 0.03, 0.03, 1))
        ruw = k.math("ADD", k.math("MULTIPLY", is_lood, 0.5), 0.08)
    else:
        basis = (0.02, 0.025, 0.028, 1)
        ruw = 0.04
    kleur = k.mix(aanslag, basis, (0.10, 0.10, 0.09, 1))
    k.nt.links.new(kleur, b.inputs["Base Color"])
    k.nt.links.new(k.math("ADD", ruw, k.math("MULTIPLY", aanslag, 0.35)), b.inputs["Roughness"])
    b.inputs["Specular IOR Level"].default_value = 0.9
    m.diffuse_color = (0.03, 0.04, 0.045, 1)
    if doorzichtig:
        # voor het interieur: glas waar licht en blik doorheen gaan (schakelaar [schil] in gebouw.toml)
        for l in list(b.inputs["Base Color"].links):
            k.nt.links.remove(l)
        b.inputs["Base Color"].default_value = (0.85, 0.9, 0.88, 1) if not lood else (0.75, 0.8, 0.7, 1)
        b.inputs["Transmission Weight"].default_value = 1.0
        b.inputs["Specular IOR Level"].default_value = 0.5
        for l in list(b.inputs["Roughness"].links):
            k.nt.links.remove(l)
        b.inputs["Roughness"].default_value = 0.02 if not lood else 0.18
    return m


def verf(naam, kleur, ondergrond=(0.16, 0.10, 0.06, 1), slijtage=0.35, ruw=0.45, roest=0.0, metaal=0.0):
    """Geschilderd hout of ijzer: lagen verf met kleurverschil, slijtage tot op de ondergrond op handhoogte
    en bij de drempel, en roest bij ijzer waar water blijft staan."""
    m, k, b = _basis(naam)
    vec, s = _gevelcoord(k)
    laag = _ruis(k, vec, 3.0, 4.0, 0.6)
    c = k.mix(k.math("MULTIPLY", k.ramp(laag, 0.3, 0.8), 0.35), kleur, tuple(x * 0.6 for x in kleur[:3]) + (1,))
    # slijtage: onderaan (drempel, schoenen) en rond handhoogte, in vlekken
    hoogte = k.math("ADD", k.ramp(s.outputs[2], 1.1, 0.7), k.math("MULTIPLY", k.math("MULTIPLY", k.ramp(s.outputs[2], 1.5, 1.8), k.ramp(s.outputs[2], 2.3, 2.0)), 0.6), klem=True)
    kaal = k.math("MULTIPLY", k.ramp(_ruis(k, vec, 9.0, 4.0, 0.7), 0.5, 0.72), k.math("MULTIPLY", hoogte, slijtage))
    c = k.mix(kaal, c, ondergrond)
    v = _vuil(k, vec, s, 0.25)
    c = k.mix(v, c, tuple(x * 0.3 for x in kleur[:3]) + (1,))
    if roest > 0:
        ao = k.n("ShaderNodeAmbientOcclusion", {"samples": 4}, {"Distance": 0.25}).outputs["AO"]
        vlek = k.ramp(_ruis(k, vec, 6.0, 4.0, 0.7), 0.5, 0.75)
        f = k.math("MULTIPLY", k.math("ADD", k.math("MULTIPLY", k.ramp(ao, 0.97, 0.6), 0.9), k.math("MULTIPLY", vlek, 0.35)), roest, klem=True)
        c = k.mix(f, c, (0.16, 0.065, 0.025, 1))
        k.nt.links.new(k.math("ADD", ruw, k.math("MULTIPLY", f, 0.4)), b.inputs["Roughness"])
    else:
        k.nt.links.new(k.math("ADD", ruw, k.math("MULTIPLY", kaal, 0.35)), b.inputs["Roughness"])
    k.nt.links.new(c, b.inputs["Base Color"])
    b.inputs["Metallic"].default_value = metaal
    m.diffuse_color = tuple(kleur[:3]) + (1,)
    bump = k.n("ShaderNodeBump", ins={"Strength": 0.12, "Distance": 0.004, "Height": k.math("SUBTRACT", laag, k.math("MULTIPLY", kaal, 0.8))})
    k.nt.links.new(bump.outputs[0], b.inputs["Normal"])
    return m


def zink(naam="zink", kleur=(0.30, 0.32, 0.33, 1)):
    """Zink: mat grijs patina met witte uitslag en donkere banen waar het water loopt."""
    m, k, b = _basis(naam)
    vec, s = _gevelcoord(k, plat=True)
    vlek = _ruis(k, vec, 0.9, 5.0, 0.65)
    c = k.mix(k.ramp(vlek, 0.35, 0.7), kleur, tuple(x * 0.6 for x in kleur[:3]) + (1,))
    wit = k.ramp(_ruis(k, vec, 3.5, 3.0), 0.6, 0.78)
    c = k.mix(k.math("MULTIPLY", wit, 0.35), c, (0.55, 0.57, 0.56, 1))
    naad = k.n("ShaderNodeTexBrick", {"offset": 0.0}, {"Vector": vec, "Color1": (1, 1, 1, 1), "Color2": (1, 1, 1, 1), "Mortar": (0, 0, 0, 1), "Scale": 1.0,
                                                       "Mortar Size": 0.012, "Mortar Smooth": 0.3, "Bias": 0.0, "Brick Width": 0.65, "Row Height": 30.0})
    c = k.mix(k.math("MULTIPLY", naad.outputs[1], 0.5), c, (0.08, 0.085, 0.09, 1))
    k.nt.links.new(c, b.inputs["Base Color"])
    k.nt.links.new(k.math("ADD", 0.35, k.math("MULTIPLY", vlek, 0.3)), b.inputs["Roughness"])
    b.inputs["Metallic"].default_value = 0.45
    m.diffuse_color = tuple(kleur[:3]) + (1,)
    bump = k.n("ShaderNodeBump", ins={"Strength": 0.5, "Distance": 0.02, "Height": naad.outputs[1]})   # felsnaden
    k.nt.links.new(bump.outputs[0], b.inputs["Normal"])
    return m


def golfplaat(naam, kleur, golf=0.0911, diep=0.032, plaat=0.638, naad=2.70):
    """Gebogen gegalvaniseerde golfplaat, golven langs de boog van de kap: dwars op x. Alle maten in meters. plaat is de
    dekkende breedte van een plaat (zeven golven), naad de x van een overlap. Bron: [bouwdeel.kappen.dek] in gebouw.toml."""
    m, k, b = _basis(naam)
    vec, s = _gevelcoord(k)
    x = s.outputs[0]
    # elke plaat verweert anders en aan de overlap blijft roet zitten
    plek = k.math("DIVIDE", k.math("SUBTRACT", x, naad), plaat)
    toon = k.n("ShaderNodeTexWhiteNoise", {"noise_dimensions": "1D"}, {"W": k.math("FLOOR", plek)}).outputs[0]
    kl = k.mix(k.math("MULTIPLY", toon, 0.35), kleur, tuple(c * 0.55 for c in kleur[:3]) + (1,))
    rand = k.ramp(k.math("FRACT", plek), 0.07, 0.02)
    kl = k.mix(k.math("MULTIPLY", rand, 0.7), kl, tuple(c * 0.25 for c in kleur[:3]) + (1,))
    kl = k.mix(_vuil(k, vec, s, 0.3), kl, tuple(c * 0.3 for c in kleur[:3]) + (1,))
    k.nt.links.new(kl, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.6
    m.diffuse_color = tuple(kleur[:3]) + (1,)
    hoogte = k.math("MULTIPLY", k.math("SINE", k.math("MULTIPLY", x, 2 * math.pi / golf)), 0.5)
    bump = k.n("ShaderNodeBump", ins={"Strength": 1.0, "Distance": diep, "Height": hoogte})
    k.nt.links.new(bump.outputs[0], b.inputs["Normal"])
    return m


def grind(naam, kleur, donker, steen=0.045):
    """Ballast van gebroken steen, van boven gezien: losse stenen met eigen toon en reliëf, met vlekken van roet en olie."""
    m, k, b = _basis(naam)
    vec, _ = _gevelcoord(k, plat=True)
    scheef = k.n("ShaderNodeTexNoise", ins={"Vector": vec, "Scale": 1.3 / steen, "Detail": 2.0}).outputs[1]                     # hoekige stenen
    hoekig = k.n("ShaderNodeVectorMath", {"operation": "MULTIPLY_ADD"}, {0: scheef, 1: (steen * 0.9,) * 3, 2: vec}).outputs[0]
    vor = k.n("ShaderNodeTexVoronoi", {"voronoi_dimensions": "2D"}, {"Vector": hoekig, "Scale": 1 / steen, "Randomness": 1.0})
    toon = k.n("ShaderNodeRGBToBW", ins={0: vor.outputs["Color"]}).outputs[0]
    klein = k.n("ShaderNodeTexVoronoi", {"voronoi_dimensions": "2D"}, {"Vector": hoekig, "Scale": 2.6 / steen, "Randomness": 1.0})
    c = k.mix(k.ramp(toon, 0.15, 0.85), (*donker, 1), (*kleur, 1))
    c = k.mix(k.math("MULTIPLY", k.ramp(vor.outputs["Distance"], 0.45, 0.8), 0.75), c, tuple(x * 0.25 for x in donker) + (1,))     # de kieren
    c = k.mix(k.math("MULTIPLY", k.ramp(_ruis(k, vec, 0.6, 5.0, 0.65), 0.42, 0.75), 0.55), c, tuple(x * 0.55 for x in donker) + (1,))
    k.nt.links.new(c, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.95
    m.diffuse_color = (*kleur, 1)
    h = k.math("ADD", k.math("SUBTRACT", 1.0, k.math("POWER", vor.outputs["Distance"], 1.6)), k.math("MULTIPLY", toon, 0.7))
    h = k.math("ADD", h, k.math("MULTIPLY", k.math("SUBTRACT", 1.0, klein.outputs["Distance"]), 0.25))
    bump = k.n("ShaderNodeBump", ins={"Strength": 0.9, "Distance": steen * 0.45, "Height": h})
    k.nt.links.new(bump.outputs[0], b.inputs["Normal"])
    return m


def biels(naam, kleur, licht, langs_x=False):
    """Zwaar hout dat buiten ligt: grijs verweerd met scheuren in de draad. De draad loopt langs y, of langs x bij planken."""
    m, k, b = _basis(naam)
    vec, _ = _gevelcoord(k, plat=True)
    draad = k.n("ShaderNodeVectorMath", {"operation": "MULTIPLY"}, {0: vec, 1: (1.1, 16.0, 1.0) if langs_x else (16.0, 1.1, 1.0)}).outputs[0]
    nerf = _ruis(k, draad, 2.2, 6.0, 0.7, 0.4)
    c = k.mix(k.ramp(nerf, 0.35, 0.68), (*kleur, 1), (*licht, 1))
    c = k.mix(k.math("MULTIPLY", k.ramp(_ruis(k, vec, 1.3, 4.0, 0.6), 0.4, 0.7), 0.6), c, tuple(x * 0.45 for x in kleur) + (1,))
    scheur = k.ramp(_ruis(k, draad, 1.4, 3.0, 0.5), 0.35, 0.28)
    c = k.mix(k.math("MULTIPLY", scheur, 0.8), c, (0.008, 0.007, 0.006, 1))
    k.nt.links.new(c, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.88
    m.diffuse_color = (*kleur, 1)
    bump = k.n("ShaderNodeBump", ins={"Strength": 0.7, "Distance": 0.006, "Height": k.math("SUBTRACT", nerf, k.math("MULTIPLY", scheur, 1.5))})
    k.nt.links.new(bump.outputs[0], b.inputs["Normal"])
    return m


def effen(naam, kleur, ruw=0.6, metaal=0.0, vuil=0.0, gloed=0.0):
    m, k, b = _basis(naam)
    if vuil > 0:
        vec, s = _gevelcoord(k)
        v = _vuil(k, vec, s, vuil)
        k.nt.links.new(k.mix(v, kleur, tuple(x * 0.25 for x in kleur[:3]) + (1,)), b.inputs["Base Color"])
    else:
        b.inputs["Base Color"].default_value = kleur
    b.inputs["Roughness"].default_value = ruw
    m.diffuse_color = tuple(kleur[:3]) + (1,)
    b.inputs["Metallic"].default_value = metaal
    if gloed > 0:
        b.inputs["Emission Color"].default_value = kleur
        b.inputs["Emission Strength"].default_value = gloed
    return m


def losse_steen(naam, kleur, ruw=0.8, vuil=0.0, variatie=0.2):
    """Als effen, maar elke steen (een los vlak in het model) is iets lichter of donkerder."""
    m = effen(naam, kleur, ruw, vuil=vuil)
    k = K(m.node_tree)
    doel = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Base Color"]
    bron = doel.links[0].from_socket if doel.links else tuple(kleur[:3])
    maat = k.math("ADD", 1.0 - variatie, k.math("MULTIPLY", k.n("ShaderNodeNewGeometry").outputs["Random Per Island"], 2 * variatie))
    m.node_tree.links.new(k.n("ShaderNodeVectorMath", {"operation": "SCALE"}, {0: bron, "Scale": maat}).outputs[0], doel)
    return m


def lichtdoorlatend(naam, kleur, helder=0.45, ruw=0.5):
    """Oud ruw glas in een kap: laat daglicht door zonder dat je er scherp doorheen kijkt.
    Een deel gaat recht door (helder), de rest wordt verstrooid of kaatst terug. Geen brekend glas:
    Cycles rekent het licht door brekend glas op een mat vlak niet mee zonder caustics."""
    m = bpy.data.materials.new(naam)
    m.use_nodes = True
    nt = m.node_tree
    for n in list(nt.nodes):
        nt.nodes.remove(n)
    uit = nt.nodes.new("ShaderNodeOutputMaterial")
    door = nt.nodes.new("ShaderNodeBsdfTransparent")
    door.inputs["Color"].default_value = (0.9, 0.93, 0.92, 1)
    mat = nt.nodes.new("ShaderNodeBsdfTranslucent")
    mat.inputs["Color"].default_value = kleur
    vlak = nt.nodes.new("ShaderNodeBsdfDiffuse")
    vlak.inputs["Color"].default_value = tuple(x * 0.5 for x in kleur[:3]) + (1,)
    vlak.inputs["Roughness"].default_value = ruw
    m1 = nt.nodes.new("ShaderNodeMixShader")
    m1.inputs[0].default_value = 0.3            # 30% van het niet-heldere deel kaatst terug
    nt.links.new(mat.outputs[0], m1.inputs[1])
    nt.links.new(vlak.outputs[0], m1.inputs[2])
    m2 = nt.nodes.new("ShaderNodeMixShader")
    m2.inputs[0].default_value = helder
    nt.links.new(m1.outputs[0], m2.inputs[1])
    nt.links.new(door.outputs[0], m2.inputs[2])
    nt.links.new(m2.outputs[0], uit.inputs[0])
    m.diffuse_color = tuple(kleur[:3]) + (1,)
    return m


def _keper(k, u, v, H, n):
    """Keperverband van stenen van n bij 1 hokjes van H: kenmerk (twee getallen) en de afstand tot het hart van de steen.

    Op rij j beginnen de liggende stenen (langs u) in kolom j, j + 2n, ...; de n hokjes ertussen horen bij staande stenen."""
    M = k.math
    i, j = M("FLOOR", M("DIVIDE", u, H)), M("FLOOR", M("DIVIDE", v, H))
    q = M("FLOORED_MODULO", M("SUBTRACT", i, j), 2.0 * n)
    ligt = M("LESS_THAN", q, n - 0.5)
    kies = lambda a, b: M("ADD", M("MULTIPLY", a, ligt), M("MULTIPLY", b, M("SUBTRACT", 1.0, ligt)))
    op = lambda w, begin, maat: M("SUBTRACT", w, M("MULTIPLY", M("ADD", begin, maat / 2), H))
    links, onder = M("SUBTRACT", i, q), M("SUBTRACT", j, M("SUBTRACT", 2.0 * n - 1, q))
    return (kies(links, M("ADD", i, 0.37)), kies(j, onder), kies(op(u, links, n), op(v, onder, n)),
            kies(op(v, j, 1), op(u, i, 1)))


def steenwerk(naam, s, laag):
    """Keien, tegels of bandstukken, steen voor steen, nat na regen.

    De UV-laag geeft per vak meters langs de rij (u) en van rij naar rij (v); zie omgeving/bestrating.py. Elke steen
    krijgt een eigen lengte, stand, hoogte, toon en voeg. s is een tabel [omgeving.bestrating.steen.*] uit gebouw.toml.
    Zonder rij_m ligt er één rij, voor de banden. Met verband = "keper" liggen de stenen om en om langs u en langs v;
    lengte_m is dan een geheel aantal malen rij_m, en de zigzag loopt schuin, langs u = v. Met verband = "recht" lopen de
    voegen in beide richtingen door, zoals bij wandtegels."""
    if naam in bpy.data.materials:              # het webmodel bouwt een deel opnieuw
        return bpy.data.materials[naam]
    m, k, b = _basis(naam)
    m["steen"] = json.dumps(s)                  # voor de three.js-kijker: die legt de stenen zelf (three_uitvoer.losse_stenen)
    M = k.math
    L, H, nat = s["lengte_m"], s.get("rij_m", 0.0), s["nat"]
    ruis = lambda v, schaal, detail=2.0, w=None: k.n("ShaderNodeTexNoise", {"noise_dimensions": "4D" if w is not None else "3D"},
                                                     {"Vector": v, "Scale": schaal, "Detail": detail, **({"W": w} if w is not None else {})}).outputs[0]
    wit = lambda x, y, z=0.0: k.n("ShaderNodeSeparateColor", ins={0: k.n("ShaderNodeTexWhiteNoise", ins={
        "Vector": k.n("ShaderNodeCombineXYZ", ins={0: x, 1: y, 2: z}).outputs[0]}).outputs["Color"]}).outputs
    om = lambda x, maat: M("MULTIPLY", M("SUBTRACT", x, 0.5), 2 * maat)       # 0..1 naar -maat..maat
    vec = k.n("ShaderNodeUVMap", {"uv_map": laag}).outputs[0]
    uv = k.n("ShaderNodeSeparateXYZ", ins={0: vec}).outputs
    u, v = uv[0], uv[1]

    # Geen steen is zuiver recht: de zijden lopen iets scheef.
    if s.get("scheef_m"):
        scheef = lambda w: om(ruis(vec, 5.0, 1.0, w), 1.6 * s["scheef_m"])
        u, v = M("ADD", u, scheef(3.1)), M("ADD", v, scheef(8.7))
    if s.get("verband") == "keper":
        kol, rij, du, dv = _keper(k, u, v, H, round(L / H))
        steen, steen2 = wit(kol, rij, 1.0), wit(kol, rij, 5.0)
    # De rijen golven licht en verschillen in breedte.
    elif H:
        v = M("ADD", v, om(ruis(vec, 0.9, 1.0), s["golf_m"]))
        alleen_v = k.n("ShaderNodeCombineXYZ", ins={1: v}).outputs[0]
        v = M("ADD", v, om(ruis(alleen_v, 0.6 / H, 0.0), s["rij_spreiding"] * H))
        rij = M("FLOOR", M("DIVIDE", v, H))
        dv = M("SUBTRACT", v, M("MULTIPLY", M("ADD", rij, 0.5), H))           # afstand tot de hartlijn van de rij
        half = 0.0 if s.get("verband") == "recht" else M("MULTIPLY", M("FLOORED_MODULO", rij, 2.0), 0.5)
        per_rij = wit(rij, 7.3)
        u = M("ADD", u, M("MULTIPLY", M("ADD", half, om(per_rij[0], s["verband_spreiding"])), L))
    else:
        rij, dv = 0.0, None
    if s.get("verband") != "keper":
        # Stenen van ongelijke lengte: de voegen schuiven per rij anders.
        langs = k.n("ShaderNodeCombineXYZ", ins={0: u, 1: M("MULTIPLY", rij, 31.7)}).outputs[0]
        u = M("ADD", u, om(ruis(langs, 0.6 / L, 0.0), s["lengte_spreiding"] * L))
        kol = M("FLOOR", M("DIVIDE", u, L))
        du = M("SUBTRACT", u, M("MULTIPLY", M("ADD", kol, 0.5), L))
        steen, steen2 = wit(kol, rij, 1.0), wit(kol, rij, 5.0)

    # Afstand tot de rand van de steen, met ronde hoeken en een ruwe kant.
    R, rand = s["hoek_m"], M("MULTIPLY", om(ruis(vec, 45.0, 3.0), 1.0), s["ruwe_kant_m"])
    ver = lambda d, maat, voeg, r: M("SUBTRACT", M("ABSOLUTE", d), M("SUBTRACT", maat / 2 - R, M("MULTIPLY", voeg / 2, M("ADD", 0.6, M("MULTIPLY", r, 0.8)))))
    qu = ver(du, L, s["kopvoeg_m"], steen2[0])
    qv = ver(dv, H, s["voeg_m"], steen2[1]) if H else -1.0
    buiten = M("SQRT", M("ADD", M("POWER", M("MAXIMUM", qu, 0.0), 2.0), M("POWER", M("MAXIMUM", qv, 0.0), 2.0)))
    d = M("SUBTRACT", R, M("ADD", buiten, M("MINIMUM", M("MAXIMUM", qu, qv), 0.0)))
    d = M("ADD", d, rand)
    vlak = k.ramp(d, 0.0, s["scherp_m"])                                       # 1 op de steen, 0 in de voeg
    bol = M("SUBTRACT", 1.0, M("POWER", M("SUBTRACT", 1.0, k.ramp(d, 0.0, s["bol_m"])), 2.0))

    # Vocht en vuil liggen los van de stenen. Een plas vult eerst de voegen en dan pas de koppen.
    pos = _gevelcoord(k, plat=True)[0]
    grof = ruis(pos, 0.09, 3.0)
    diep = M("ADD", M("ADD", grof, M("MULTIPLY", ruis(pos, 1.3, 3.0), 0.12)), M("MULTIPLY", bol, -0.03))
    recht = k.n("ShaderNodeSeparateXYZ", ins={0: k.n("ShaderNodeNewGeometry").outputs["True Normal"]}).outputs[2]
    plas = M("MULTIPLY", M("MULTIPLY", k.ramp(diep, 0.665, 0.685), nat), M("GREATER_THAN", M("ABSOLUTE", recht), 0.9995))      # niet op een helling
    vocht = k.ramp(ruis(pos, 0.3, 4.0), 0.3, 0.7)
    vlek = om(ruis(pos, 0.7, 4.0), s["vlekken"])

    # Toon: per steen, met enkele donkere en lichte stenen, en een fijne korrel.
    toon = M("ADD", 1.0, M("ADD", om(steen[0], s["toon_spreiding"]), vlek))
    toon = M("MULTIPLY", toon, M("ADD", 1.0, om(ruis(vec, 220.0, 3.0), s["korrel"])))
    toon = M("MULTIPLY", toon, M("SUBTRACT", 1.0, M("MULTIPLY", M("LESS_THAN", steen[1], s["donker_deel"]), 1 - s["donker_toon"])))
    grond = k.mix(steen[2], (*s["kleur"], 1), (*s["kleur2"], 1))
    schaal = k.n("ShaderNodeCombineColor", ins={0: toon, 1: toon, 2: toon}).outputs[0]
    kleur = k.mix(1.0, grond, schaal, "MULTIPLY")
    # Het reliëf werpt zelf geen schaduw. Naar de voeg toe valt er minder licht op de steen.
    kleur = k.mix(M("MULTIPLY", M("SUBTRACT", 1.0, bol), s["rand_donker"]), kleur, (*s["voeg_kleur"], 1))
    voeg = k.mix(k.ramp(ruis(pos, 1.7, 5.0), 0.35, 0.65), (*s["voeg_kleur"], 1), (*s["zand_kleur"], 1))
    kleur = k.mix(vlak, voeg, kleur)
    kleur = k.mix(M("MULTIPLY", vocht, 0.35 * nat), kleur, (0.02, 0.02, 0.02, 1))
    kleur = k.mix(plas, kleur, (0.015, 0.016, 0.017, 1))
    k.nt.links.new(kleur, b.inputs["Base Color"])
    ruw = M("SUBTRACT", s["ruw"] - 0.14 * nat, M("MULTIPLY", vocht, 0.10 * nat))
    ruw = M("ADD", ruw, M("MULTIPLY", M("SUBTRACT", 1.0, vlak), 0.95 - s["ruw"]))
    ruw = M("ADD", M("MULTIPLY", ruw, M("SUBTRACT", 1.0, plas)), M("MULTIPLY", plas, 0.015))
    k.nt.links.new(ruw, b.inputs["Roughness"])

    # Hoogte in meters: bolle kop, eigen hoogte en een lichte kanteling per steen.
    h = M("MULTIPLY", bol, s["relief_m"])
    los = M("ADD", om(steen2[2], s["hoogte_spreiding_m"]), M("MULTIPLY", du, om(steen2[0], s["kanteling"])))
    if H:
        los = M("ADD", los, M("MULTIPLY", dv, om(steen2[1], s["kanteling"])))
    h = M("ADD", h, M("MULTIPLY", los, bol))
    h = M("ADD", h, om(ruis(vec, 70.0, 3.0), s["korrel_m"]))
    bump = k.n("ShaderNodeBump", ins={"Strength": M("SUBTRACT", 1.0, plas), "Distance": 1.0, "Height": h})
    k.nt.links.new(bump.outputs[0], b.inputs["Normal"])
    m.diffuse_color = tuple((a + c) * 0.45 for a, c in zip(s["kleur"], s["kleur2"])) + (1,)
    return m


def dakpan(naam="dakpan"):
    m, k, b = _basis(naam)
    vec, s = _gevelcoord(k)
    t = k.n("ShaderNodeTexBrick", {"offset": 0.0}, {"Vector": vec, "Color1": (0.075, 0.04, 0.032, 1), "Color2": (0.1, 0.05, 0.038, 1), "Mortar": (0.04, 0.02, 0.015, 1), "Scale": 1.0,
                                                    "Mortar Size": 0.02, "Mortar Smooth": 0.8, "Bias": 0.0, "Brick Width": 0.22, "Row Height": 0.3})
    v = _vuil(k, vec, s, 0.4)
    k.nt.links.new(k.mix(v, t.outputs[0], (0.03, 0.03, 0.025, 1)), b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.5
    m.diffuse_color = (0.085, 0.045, 0.035, 1)
    bump = k.n("ShaderNodeBump", ins={"Strength": 0.6, "Distance": 0.03, "Height": k.math("SUBTRACT", 1.0, t.outputs[1])})
    k.nt.links.new(bump.outputs[0], b.inputs["Normal"])
    return m


def gietverf(naam, kleur, kier, licht, vlek, sterk=(0.8, 0.3, 0.25), ruw=0.55, diep=0.012, strepen=(), roest=None):
    """Oude verf op gietijzer, voor het wapenbord (beelden/wapenbord.py): vuil in de kieren, lichte slijtage op wat uitsteekt, vage
    vlekken en, met `strepen`, roest die van een vast punt omlaag is gelopen. De tinten en de plaats van de strepen zijn gemeten op een
    foto van het bord in Winkel; de foto zelf wordt niet gebruikt.

    sterk = kieren, uitstekende delen, vlekken. strepen = (x, hoogte van boven, lengte, halve breedte, sterkte) in meters op het bord;
    `plaats_bord` zet de oorsprong. In de kijkers blijft het materiaal zonder eigen textuur (`zonder_tegel`)."""
    m, k, b = _basis(naam)
    m["zonder_tegel"] = True
    hart = k.n("ShaderNodeCombineXYZ")
    hart.name = "bordplaats"
    pos = k.n("ShaderNodeNewGeometry")
    vec = k.n("ShaderNodeVectorMath", {"operation": "SUBTRACT"}, {0: pos.outputs["Position"], 1: hart.outputs[0]}).outputs[0]
    ao = k.n("ShaderNodeAmbientOcclusion", {"samples": 8, "only_local": False}, {"Distance": diep}).outputs["AO"]
    grof, fijn = _ruis(k, vec, 16.0, 6.0, 0.72), _ruis(k, vec, 70.0, 3.0, 0.65)
    c = k.mix(k.math("MULTIPLY", k.ramp(pos.outputs["Pointiness"], 0.52, 0.64), k.math("MULTIPLY", k.ramp(fijn, 0.3, 0.6), sterk[1])), kleur, licht)
    c = k.mix(k.math("MULTIPLY", k.ramp(grof, 0.44, 0.60), sterk[2]), c, vlek)
    kierf = k.math("MULTIPLY", k.ramp(ao, 0.96, 0.50), k.math("ADD", 0.55, k.math("MULTIPLY", fijn, 0.9)))
    c = k.mix(k.math("MULTIPLY", kierf, sterk[0], klem=True), c, kier)
    ruwheid = k.math("ADD", ruw, k.math("MULTIPLY", kierf, 0.2))
    if strepen:
        s = k.n("ShaderNodeSeparateXYZ", ins={0: vec})
        # de baan slingert een fractie en is van binnen fijn gestreept
        x = k.math("ADD", s.outputs[0], k.math("MULTIPLY", k.math("SUBTRACT", _ruis(k, vec, 14.0, 2.0), 0.5), 0.010))
        rek = k.n("ShaderNodeVectorMath", {"operation": "MULTIPLY"}, {0: vec, 1: (190.0, 190.0, 7.0)}).outputs[0]
        draad = k.math("ADD", 0.45, k.math("MULTIPLY", _ruis(k, rek, 1.0, 3.0, 0.6), 1.1))
        som = 0.0
        for x0, z0, lang, half, kracht in strepen:
            dwars = k.ramp(k.math("ABSOLUTE", k.math("SUBTRACT", x, x0)), half, 0.0)
            af = k.math("SUBTRACT", z0, s.outputs[2])
            baan = k.math("MULTIPLY", k.math("MULTIPLY", dwars, k.ramp(af, -0.004, 0.006)), k.math("MULTIPLY", k.ramp(af, lang, 0.0), kracht))
            som = k.math("ADD", som, baan)
        f = k.math("MULTIPLY", som, draad, klem=True)
        c = k.mix(k.ramp(f, 0.0, 0.5), c, vlek)
        c = k.mix(k.ramp(f, 0.35, 1.0), c, roest)
        # spikkels waar de verf is doorgeroest
        cel = k.n("ShaderNodeTexVoronoi", {"feature": "F1"}, {"Vector": vec, "Scale": 34.0}).outputs["Distance"]
        spat = k.math("MULTIPLY", k.ramp(cel, 0.13, 0.05), k.ramp(_ruis(k, vec, 11.0, 1.0), 0.60, 0.66))
        c = k.mix(k.math("MULTIPLY", spat, 0.7), c, tuple(q * 0.5 for q in roest[:3]) + (1,))
    k.nt.links.new(c, b.inputs["Base Color"])
    k.nt.links.new(ruwheid, b.inputs["Roughness"])
    m.diffuse_color = tuple(kleur[:3]) + (1,)
    return m


def plaats_bord(punt):
    """Zet de oorsprong (as, onderste punt) van het wapenbord, zodat de roeststrepen op hun plek komen."""
    for m in bpy.data.materials:
        n = m.node_tree.nodes.get("bordplaats") if m.node_tree else None
        if n:
            for i in range(3):
                n.inputs[i].default_value = punt[i]


def maak_wapenbord(c):
    from .beelden.wapenbord import STREPEN
    q = lambda *v: v + (1,)
    kier = c("wapen_vuil", (0.05, 0.022, 0.008))
    roest, vlek = c("wapen_roest", (0.42, 0.17, 0.032)), c("wapen_vlek", (0.50, 0.25, 0.075))
    gietverf("wapen_grond", c("wapen_grond", (0.65, 0.44, 0.22)), vlek, q(.72, .52, .30), vlek, (0.7, 0.15, 0.20), strepen=STREPEN, roest=roest)
    gietverf("wapen_rand", c("wapen_rand", (0.17, 0.084, 0.041)), kier, q(.29, .18, .11), q(.20, .058, .020), (0.9, 0.6, 0.65), 0.6)
    gietverf("wapen_letter", c("wapen_letter", (0.107, 0.023, 0.034)), q(.20, .07, .03), q(.27, .11, .07), q(.050, .022, .048), (0.6, 0.25, 0.75), 0.45)
    gietverf("wapen_leeuw", c("wapen_leeuw", (0.37, 0.17, 0.025)), q(.115, .026, .004), q(.56, .29, .06), q(.29, .105, .016), (1.0, 0.4, 0.55), 0.5, 0.017)
    gietverf("wapen_blauw", c("wapen_blauw", (0.008, 0.028, 0.125)), q(.004, .010, .028), q(.045, .075, .15), q(.005, .015, .058), (0.9, 0.2, 0.7), 0.38)
    gietverf("wapen_goud", c("wapen_goud", (0.34, 0.275, 0.14)), q(.045, .022, .010), q(.53, .43, .29), q(.20, .125, .055), (1.0, 0.5, 0.65), 0.42, 0.020)
    gietverf("wapen_rood", c("wapen_rood", (0.22, 0.01, 0.017)), q(.05, .006, .006), q(.36, .06, .05), q(.13, .010, .012), (0.7, 0.3, 0.3), 0.4)
    gietverf("wapen_wit", c("wapen_wit", (0.7, 0.68, 0.62)), q(.20, .12, .06), q(.78, .76, .70), q(.55, .48, .36), (0.7, 0.2, 0.35), 0.4)


BETROUWBAARHEID = {"A": (0.10, 0.50, 0.12, 1), "B": (0.85, 0.65, 0.05, 1), "C": (0.70, 0.07, 0.05, 1), "omgeving": (0.35, 0.35, 0.35, 1)}


def maak_alle(kleuren=None, schil=None, luifel=None, vloer=0.0):
    """Maakt alle materialen. kleuren: tabel [kleuren] uit gebouw.toml (lineair RGB). vloer: hoogte van de vloer van de hal (m)."""
    kl = kleuren or {}

    def c(naam, standaard):
        v = kl.get(naam, {}).get("rgb", standaard)
        return tuple(v[:3]) + (1,)

    tinten = dict(k1=c("baksteen_donker", (0.30, 0.085, 0.05)), k2=c("baksteen_licht", (0.40, 0.13, 0.075)),
                  herstel=c("baksteen_herstel", (0.42, 0.15, 0.085)), alg=c("aanslag", (0.07, 0.10, 0.045)))
    baksteen("baksteen", **tinten)
    baksteen("rib", **tinten, verband="Verband")      # de ribben en zuiltjes in de hal zijn van dezelfde steen als de gevel
    natuursteen("natuursteen", c("natuursteen", (0.60, 0.54, 0.43)), alg=c("aanslag", (0.07, 0.10, 0.045)))
    natuursteen("hardsteen", c("hardsteen", (0.20, 0.21, 0.22)), roet=0.4, ruw=0.5, alg=c("aanslag", (0.07, 0.10, 0.045)))
    # beeldhouwwerk dat op alle foto's zwart verweerd is (leeuw en pinakels op de topgevel); effen, dus zonder textuur in het web
    effen("steen_zwart", c("steen_zwart", (0.068, 0.064, 0.058)), 0.85)
    # het grote dak: dezelfde leien als de spitsen, maar op GN8177 lichter ten opzichte van de muur (dak/muur
    # 0,86 tegen 0,68 met de kleur van de spits) en vol lichtere herstellappen (WA5)
    leispits("lei", donker=tuple(x * 1.45 for x in LEI_DONKER[:3]) + (1,), licht=tuple(x * 1.45 for x in LEI_LICHT[:3]) + (1,),
             lap=(0.085, 0.09, 0.098, 1), lappen=1.0)
    leispits("luifeldak", lappen=0.4, breed=0.24, rij=0.18,
             rijen=dict(z0=luifel["hoogte_rand_m"] + 0.013,
                        stap=(luifel["hoogte_muur_m"] - luifel["hoogte_rand_m"]) / luifel["leirijen"]) if luifel else None)
    leispits("lei_spits")
    # de echte leien in de renderscène (bouwlib/leien.py), in dezelfde kleuren als de vlakken eronder
    lei3d("lei3d", donker=tuple(x * 1.45 for x in LEI_DONKER[:3]) + (1,), licht=tuple(x * 1.45 for x in LEI_LICHT[:3]) + (1,),
          lap=(0.072, 0.076, 0.085, 1), lappen=1.0)
    lei3d("lei3d_luifel", lappen=0.4)
    lei3d("lei3d_spits", variatie=0.45)
    dz = bool((schil or {}).get("glas_doorzichtig", False))
    glas("glas", doorzichtig=dz)
    glas("glas_lood", lood=True, doorzichtig=dz)
    zink("zink", c("zink", (0.30, 0.32, 0.33)))
    effen("lood", (0.13, 0.14, 0.15, 1), 0.5, 0.3, vuil=0.2)
    # verweerde nokafdekking: op GN8177 even donker als de leien, dus zonder glans in de lage zon
    dof = effen("lood_donker", (0.034, 0.037, 0.042, 1), 0.9)
    next(n for n in dof.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs["Specular IOR Level"].default_value = 0.1
    # het wapenbord boven de postingang (beelden/wapenbord.py): verf op gietijzer, effen zodat het web geen textuur krijgt
    maak_wapenbord(c)
    verf("gietijzer", c("gietijzer", (0.025, 0.04, 0.03)), ondergrond=(0.05, 0.04, 0.035, 1), slijtage=0.3, ruw=0.4, roest=0.55, metaal=0.2)
    verf("kozijn", c("kozijn", (0.045, 0.035, 0.025)), ondergrond=c("kaal_hout", (0.17, 0.12, 0.075)), slijtage=0.25)
    # vensters van vleugels en hoekgebouwen (F1)
    verf("kozijn_licht", c("kozijn_licht", (0.60, 0.54, 0.42)), ondergrond=c("kaal_hout", (0.17, 0.12, 0.075)), slijtage=0.2)
    verf("raamhout", c("raamhout", (0.16, 0.12, 0.08)), ondergrond=c("kaal_hout", (0.17, 0.12, 0.075)), slijtage=0.2)
    effen("siersteen", c("siersteen", (0.36, 0.20, 0.115)), 0.8, vuil=0.3)
    # fries en goot (F4): profielsteen en voegen van dichtbij, en de leien op de goot. Alleen in het volledige model.
    effen("profielsteen", c("profielsteen", (0.18, 0.058, 0.041)), 0.85, vuil=0.45)
    effen("voegwerk", c("voegwerk", (0.22, 0.20, 0.17)), 0.95, vuil=0.45)
    effen("gootlei", c("gootlei", (0.038, 0.043, 0.052)), 0.7, vuil=0.2)
    effen("glazuursteen", c("glazuursteen", (0.05, 0.032, 0.026)), 0.45, vuil=0.2)
    # de rode sierstenen van de perrongevel: losse stenen in boog en vertanding, en de profielsteen van de kraal (A9.1)
    losse_steen("rode_steen", c("rode_steen", (0.31, 0.085, 0.055)), 0.8, vuil=0.4)
    effen("rode_profielsteen", c("rode_steen", (0.31, 0.085, 0.055)), 0.8, vuil=0.4)
    effen("rollaag", c("rollaag", (0.11, 0.045, 0.034)), 0.8, vuil=0.4)
    verf("luifelhout", c("luifelhout", (0.06, 0.07, 0.05)), ondergrond=c("kaal_hout", (0.17, 0.12, 0.075)), slijtage=0.15, ruw=0.5)
    verf("luifelrand", c("luifelrand", (0.78, 0.713, 0.562)), ondergrond=c("kaal_hout", (0.17, 0.12, 0.075)), slijtage=0.2, ruw=0.5)
    verf("windveer", c("windveer", (0.26, 0.205, 0.135)), ondergrond=c("kaal_hout", (0.17, 0.12, 0.075)), slijtage=0.2, ruw=0.55)
    effen("doek", c("doek", (0.62, 0.56, 0.42)), 0.9, vuil=0.25)
    effen("doek_streep", c("doek_streep", (0.5, 0.44, 0.32)), 0.9, vuil=0.25)["zonder_tegel"] = True
    effen("uurkoper", c("uurkoper", (0.31, 0.175, 0.061)), .32, .68, vuil=.24)
    effen("cijferlak", (.275, .036, .015, 1), .32)
    effen("wijzerplaat", (0.02, 0.025, 0.04, 1), 0.3)
    effen("wijzerplaat_wit", (0.8, 0.78, 0.7, 1), 0.3, gloed=0.4)
    effen("roet", (0.01, 0.01, 0.01, 1), 0.9)
    golfplaat("kapdak", (0.13, 0.135, 0.135, 1))
    lichtdoorlatend("kapglas", c("kapglas", (0.62, 0.68, 0.66)))
    # omgeving
    # keien, tegels en banden: omgeving/bestrating.py, met de maten uit [omgeving.bestrating]
    effen("rail", (0.25, 0.24, 0.23, 1), 0.2, 0.9)
    effen("draad", (0.02, 0.02, 0.02, 1), 0.5, 0.5)
    effen("mast", (0.05, 0.06, 0.055, 1), 0.5, 0.3)
    effen("paal_wit", (0.7, 0.7, 0.66, 1), 0.4, vuil=0.2)
    effen("lamp", (0.9, 0.88, 0.8, 1), 0.2, gloed=0.6)
    # uit de hal: de booglamp hangt ook op het perron, en de deuren zijn van het hout van de ingangen en het loket
    from . import interieur_bogen, interieur_materialen
    interieur_materialen.lampstoffen(interieur_bogen.kleuren())
    interieur_materialen.wachtkamerhout(interieur_bogen.kleuren())      # de open deuren naar het perron zijn aan de binnenkant van hetzelfde hout
    deur = kl.get("deur", {})
    interieur_materialen.hout("deur", interieur_bogen.kleuren()[deur.get("hout", "eiken_bureau")], vloer, deur.get("dof", 0), deur.get("donker", 1))
    # B1-11. Het hout van de klokkap is zichtbaar zonder verflaag.
    effen("kaal_hout", c("kaal_hout", (0.17, 0.12, 0.075)), 0.75)
    effen("houtwerk", (0.035, 0.055, 0.04, 1), 0.45, vuil=0.2)
    effen("houtwerk_licht", (0.55, 0.52, 0.42, 1), 0.5, vuil=0.2)
    effen("vloerhout", (0.20, 0.165, 0.125, 1), 0.85, vuil=0.35)      # ongeverfd laadplankier: op HUA 809779 zo grijs als de keien (tint: C)
    effen("beroet", c("beroet", (0.050, 0.030, 0.024)), 0.9)
    effen("perron", (0.16, 0.16, 0.15, 1), 0.5)
    effen("wandtegel", (0.62, 0.62, 0.59, 1), 0.3)               # webmodel; de renderscène tekent elke tegel (perron/tunnel.py)
    effen("tram_creme", (0.72, 0.66, 0.48, 1), 0.3, vuil=0.15)
    effen("tram_dak", (0.25, 0.25, 0.24, 1), 0.5)
    effen("tram_onder", (0.03, 0.03, 0.03, 1), 0.6)
    effen("blad", (0.012, 0.02, 0.01, 1), 0.8)
    effen("stam", (0.05, 0.04, 0.03, 1), 0.8)                    # van de lichte beplanting; de kijkers verbergen die zodra de echte bomen er staan
    effen("steunpaal", (0.05, 0.04, 0.03, 1), 0.8)               # de paal naast een jonge straatboom
    dakpan("dakpan")
    for k_, v in BETROUWBAARHEID.items():
        effen("betr_" + k_, v, 0.7)
    effen("klei", (0.55, 0.55, 0.55, 1), 0.8)
