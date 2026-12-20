"""Procedurele materialen. Geen archieffoto als textuur: alles komt uit knooppunten.

De kleuren zijn interpretaties (alle bronnen zijn zwart-wit); de keuzes en redenen
staan in gebouw.toml onder [kleuren].
"""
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
    """(u, v): u = x + y langs de gevel, v = z. Voor de grond: (x, y)."""
    pos = k.n("ShaderNodeNewGeometry").outputs["Position"]
    s = k.n("ShaderNodeSeparateXYZ", ins={0: pos})
    if plat:
        return k.n("ShaderNodeCombineXYZ", ins={0: s.outputs[0], 1: s.outputs[1], 2: 0.0}).outputs[0], s
    u = k.math("ADD", s.outputs[0], s.outputs[1])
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


def baksteen(naam="baksteen", k1=(0.30, 0.085, 0.05, 1), k2=(0.40, 0.13, 0.075, 1), voeg=(0.22, 0.2, 0.17, 1), roet=0.55):
    m, k, b = _basis(naam)
    vec, s = _gevelcoord(k)
    t = k.n("ShaderNodeTexBrick", {"offset": 0.5}, {"Vector": vec, "Color1": k1, "Color2": k2, "Mortar": voeg, "Scale": 1.0,
                                                    "Mortar Size": 0.006, "Mortar Smooth": 0.3, "Bias": 0.0, "Brick Width": 0.22, "Row Height": 0.0625})
    korrel = k.n("ShaderNodeTexNoise", ins={"Vector": vec, "Scale": 60.0, "Detail": 3.0}).outputs[0]
    kleur = k.mix(k.math("MULTIPLY", k.ramp(korrel, 0.3, 0.8), 0.25), t.outputs[0], (0.12, 0.05, 0.035, 1))
    # grote tintverschillen: partijen steen en oude herstellingen
    partij = k.n("ShaderNodeTexNoise", ins={"Vector": vec, "Scale": 0.18, "Detail": 3.0, "Roughness": 0.6}).outputs[0]
    kleur = k.mix(k.math("MULTIPLY", k.ramp(partij, 0.35, 0.75), 0.35), kleur, (0.09, 0.03, 0.022, 1))
    v = _vuil(k, vec, s, roet)
    kleur = k.mix(v, kleur, (0.035, 0.03, 0.028, 1))
    k.nt.links.new(kleur, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.82
    m.diffuse_color = tuple((a + c) * 0.42 for a, c in zip(k1[:3], k2[:3])) + (1,)
    bump = k.n("ShaderNodeBump", ins={"Strength": 0.35, "Distance": 0.01, "Height": k.math("SUBTRACT", 1.0, t.outputs[1])})
    k.nt.links.new(bump.outputs[0], b.inputs["Normal"])
    return m


def natuursteen(naam="natuursteen", kleur=(0.60, 0.54, 0.43, 1), roet=0.75, ruw=0.7):
    m, k, b = _basis(naam)
    vec, s = _gevelcoord(k)
    fijn = k.n("ShaderNodeTexNoise", ins={"Vector": vec, "Scale": 9.0, "Detail": 5.0, "Roughness": 0.6}).outputs[0]
    c = k.mix(k.ramp(fijn, 0.3, 0.8), kleur, tuple(x * 0.72 for x in kleur[:3]) + (1,))
    v = _vuil(k, vec, s, roet)
    c = k.mix(v, c, (0.07, 0.065, 0.06, 1))
    k.nt.links.new(c, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = ruw
    m.diffuse_color = tuple(x * 0.8 for x in kleur[:3]) + (1,)
    bump = k.n("ShaderNodeBump", ins={"Strength": 0.15, "Distance": 0.01, "Height": fijn})
    k.nt.links.new(bump.outputs[0], b.inputs["Normal"])
    return m


def lei(naam="lei", donker=(0.032, 0.036, 0.043, 1), licht=(0.055, 0.06, 0.068, 1), lap=(0.15, 0.158, 0.16, 1), lappen=0.5):
    """Leien dak; lichte lappen zijn herstellingen zoals op de foto's van rond 1935."""
    m, k, b = _basis(naam)
    vec, s = _gevelcoord(k)
    t = k.n("ShaderNodeTexBrick", {"offset": 0.5}, {"Vector": vec, "Color1": donker, "Color2": licht, "Mortar": (0.015, 0.016, 0.02, 1), "Scale": 1.0,
                                                    "Mortar Size": 0.006, "Mortar Smooth": 0.2, "Bias": 0.0, "Brick Width": 0.26, "Row Height": 0.16})
    grof = k.n("ShaderNodeTexNoise", ins={"Vector": vec, "Scale": 2.2, "Detail": 3.0, "Roughness": 0.6}).outputs[0]
    blok = k.n("ShaderNodeTexBrick", {"offset": 0.5}, {"Vector": vec, "Color1": (0, 0, 0, 1), "Color2": (1, 1, 1, 1), "Mortar": (0, 0, 0, 1), "Scale": 1.0,
                                                       "Mortar Size": 0.0, "Bias": 0.3, "Brick Width": 0.52, "Row Height": 0.32}).outputs[0]
    f = k.math("MULTIPLY", k.ramp(grof, 0.52, 0.57), k.n("ShaderNodeRGBToBW", ins={0: blok}).outputs[0])
    c = k.mix(k.math("MULTIPLY", f, lappen), t.outputs[0], lap)
    v = _vuil(k, vec, s, 0.25)
    c = k.mix(v, c, (0.03, 0.035, 0.03, 1))
    k.nt.links.new(c, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.5
    m.diffuse_color = tuple((a + c) * 0.6 for a, c in zip(donker[:3], licht[:3])) + (1,)
    bump = k.n("ShaderNodeBump", ins={"Strength": 0.4, "Distance": 0.008, "Height": k.math("SUBTRACT", 1.0, t.outputs[1])})
    k.nt.links.new(bump.outputs[0], b.inputs["Normal"])
    return m


def glas(naam="glas", lood=False, doorzichtig=False):
    m, k, b = _basis(naam)
    vec, s = _gevelcoord(k)
    golf = k.n("ShaderNodeTexNoise", ins={"Vector": vec, "Scale": 2.5 if not lood else 9.0, "Detail": 1.0}).outputs[0]
    bump = k.n("ShaderNodeBump", ins={"Strength": 0.05 if not lood else 0.12, "Distance": 0.02, "Height": golf})
    k.nt.links.new(bump.outputs[0], b.inputs["Normal"])
    if lood:
        t = k.n("ShaderNodeTexBrick", {"offset": 0.0}, {"Vector": vec, "Color1": (0.035, 0.045, 0.045, 1), "Color2": (0.05, 0.06, 0.055, 1), "Mortar": (0.03, 0.03, 0.03, 1),
                                                        "Scale": 1.0, "Mortar Size": 0.012, "Mortar Smooth": 0.0, "Bias": 0.0, "Brick Width": 0.16, "Row Height": 0.16})
        k.nt.links.new(t.outputs[0], b.inputs["Base Color"])
        k.nt.links.new(k.math("ADD", k.math("MULTIPLY", t.outputs[1], 0.5), 0.1), b.inputs["Roughness"])
    else:
        b.inputs["Base Color"].default_value = (0.02, 0.025, 0.028, 1)
        b.inputs["Roughness"].default_value = 0.06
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


def bestrating(naam, breed, hoog, k1, k2, voeg, nat=1.0, bolling=0.6):
    """Kasseien of tegels, nat na regen: plassen spiegelen, de rest glimt mat."""
    m, k, b = _basis(naam)
    vec, s = _gevelcoord(k, plat=True)
    t = k.n("ShaderNodeTexBrick", {"offset": 0.5}, {"Vector": vec, "Color1": k1, "Color2": k2, "Mortar": voeg, "Scale": 1.0,
                                                    "Mortar Size": 0.012, "Mortar Smooth": 0.6, "Bias": 0.0, "Brick Width": breed, "Row Height": hoog})
    grof = k.n("ShaderNodeTexNoise", ins={"Vector": vec, "Scale": 0.09, "Detail": 3.0, "Roughness": 0.55}).outputs[0]
    fijn = k.n("ShaderNodeTexNoise", ins={"Vector": vec, "Scale": 1.3, "Detail": 3.0}).outputs[0]
    plas = k.ramp(k.math("ADD", grof, k.math("MULTIPLY", fijn, 0.12)), 0.595, 0.65)
    plas = k.math("MULTIPLY", plas, nat)
    vocht = k.ramp(k.n("ShaderNodeTexNoise", ins={"Vector": vec, "Scale": 0.3, "Detail": 4.0}).outputs[0], 0.3, 0.7)
    kleur = k.mix(k.math("MULTIPLY", vocht, 0.35 * nat), t.outputs[0], (0.02, 0.02, 0.02, 1))
    kleur = k.mix(plas, kleur, (0.015, 0.016, 0.017, 1))
    k.nt.links.new(kleur, b.inputs["Base Color"])
    ruw = k.math("SUBTRACT", 0.55 - 0.2 * nat, k.math("MULTIPLY", vocht, 0.15 * nat))
    ruw = k.math("ADD", k.math("MULTIPLY", ruw, k.math("SUBTRACT", 1.0, plas)), k.math("MULTIPLY", plas, 0.015))
    k.nt.links.new(ruw, b.inputs["Roughness"])
    m.diffuse_color = tuple((a + c) * 0.4 for a, c in zip(k1[:3], k2[:3])) + (1,)
    steen = k.n("ShaderNodeTexNoise", ins={"Vector": vec, "Scale": 14.0, "Detail": 2.0}).outputs[0]
    h = k.math("ADD", k.math("MULTIPLY", k.math("SUBTRACT", 1.0, t.outputs[1]), 1.0), k.math("MULTIPLY", steen, 0.35))
    bump = k.n("ShaderNodeBump", ins={"Strength": k.math("MULTIPLY", k.math("SUBTRACT", 1.0, plas), bolling), "Distance": 0.035, "Height": h})
    k.nt.links.new(bump.outputs[0], b.inputs["Normal"])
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


BETROUWBAARHEID = {"A": (0.10, 0.50, 0.12, 1), "B": (0.85, 0.65, 0.05, 1), "C": (0.70, 0.07, 0.05, 1), "omgeving": (0.35, 0.35, 0.35, 1)}


def maak_alle(kleuren=None, schil=None):
    """Maakt alle materialen. kleuren: tabel [kleuren] uit gebouw.toml (lineair RGB)."""
    kl = kleuren or {}

    def c(naam, standaard):
        v = kl.get(naam, {}).get("rgb", standaard)
        return tuple(v[:3]) + (1,)

    baksteen("baksteen", c("baksteen_donker", (0.30, 0.085, 0.05)), c("baksteen_licht", (0.40, 0.13, 0.075)))
    natuursteen("natuursteen", c("natuursteen", (0.60, 0.54, 0.43)))
    natuursteen("hardsteen", c("hardsteen", (0.20, 0.21, 0.22)), roet=0.4, ruw=0.5)
    lei("lei", lappen=0.4)
    lei("luifeldak", lappen=0.15)
    dz = bool((schil or {}).get("glas_doorzichtig", False))
    glas("glas", doorzichtig=dz)
    glas("glas_lood", lood=True, doorzichtig=dz)
    effen("zink", c("zink", (0.30, 0.32, 0.33)), 0.45, 0.5, vuil=0.3)
    effen("lood", (0.13, 0.14, 0.15, 1), 0.5, 0.3, vuil=0.2)
    effen("gietijzer", c("gietijzer", (0.025, 0.04, 0.03)), 0.42, 0.2)
    effen("kozijn", c("kozijn", (0.045, 0.035, 0.025)), 0.45)
    effen("deur", c("deur", (0.07, 0.04, 0.022)), 0.4, vuil=0.2)
    effen("luifelhout", c("luifelhout", (0.06, 0.07, 0.05)), 0.5)
    effen("luifelrand", c("luifelhout", (0.06, 0.07, 0.05)), 0.5)
    effen("doek", c("doek", (0.62, 0.56, 0.42)), 0.9, vuil=0.25)
    effen("wijzerplaat", (0.02, 0.025, 0.04, 1), 0.3)
    effen("wijzerplaat_wit", (0.8, 0.78, 0.7, 1), 0.3, gloed=0.4)
    effen("roet", (0.01, 0.01, 0.01, 1), 0.9)
    effen("kapdak", (0.05, 0.05, 0.05, 1), 0.55, vuil=0.3)
    # omgeving
    bestrating("kassei", 0.19, 0.125, (0.10, 0.095, 0.085, 1), (0.16, 0.15, 0.135, 1), (0.03, 0.028, 0.025, 1))
    bestrating("trottoir", 0.3, 0.3, (0.2, 0.195, 0.18, 1), (0.24, 0.23, 0.21, 1), (0.05, 0.05, 0.045, 1), nat=0.8, bolling=0.25)
    effen("trottoirband", (0.25, 0.25, 0.24, 1), 0.35)
    effen("rail", (0.25, 0.24, 0.23, 1), 0.2, 0.9)
    effen("draad", (0.02, 0.02, 0.02, 1), 0.5, 0.5)
    effen("mast", (0.05, 0.06, 0.055, 1), 0.5, 0.3)
    effen("paal_wit", (0.7, 0.7, 0.66, 1), 0.4, vuil=0.2)
    effen("lamp", (0.9, 0.88, 0.8, 1), 0.2, gloed=0.6)
    effen("houtwerk", (0.035, 0.055, 0.04, 1), 0.45, vuil=0.2)
    effen("houtwerk_licht", (0.55, 0.52, 0.42, 1), 0.5, vuil=0.2)
    effen("perron", (0.16, 0.16, 0.15, 1), 0.5)
    effen("tram_creme", (0.72, 0.66, 0.48, 1), 0.3, vuil=0.15)
    effen("tram_dak", (0.25, 0.25, 0.24, 1), 0.5)
    effen("tram_onder", (0.03, 0.03, 0.03, 1), 0.6)
    effen("blad", (0.012, 0.02, 0.01, 1), 0.8)
    effen("stam", (0.05, 0.04, 0.03, 1), 0.8)
    dakpan("dakpan")
    for k_, v in BETROUWBAARHEID.items():
        effen("betr_" + k_, v, 0.7)
    effen("klei", (0.55, 0.55, 0.55, 1), 0.8)
