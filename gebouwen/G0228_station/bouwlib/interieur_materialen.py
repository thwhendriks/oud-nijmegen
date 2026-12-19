"""Procedurele afwerking. Kleurkeuzes zijn interpretaties van toonwaarden."""
from . import materialen as m


def patroon(naam, maat, licht, donker, wand=False, hout=False):
    mat, k, bs = m._basis(naam)
    mat.diffuse_color = tuple((x+y)/2 for x, y in zip(licht, donker))
    vec, _ = m._gevelcoord(k, plat=not wand)
    if wand:
        vec = k.n("ShaderNodeVectorRotate", {"rotation_type": "Z_AXIS"},
                  {"Vector": vec, "Angle": .785398}).outputs[0]
    breed = maat*8 if hout else maat
    t = k.n("ShaderNodeTexBrick", {"offset": .5 if hout else 0},
            {"Vector": vec, "Color1": licht, "Color2": donker,
             "Mortar": (.07, .054, .038, 1), "Scale": 1.0,
             "Mortar Size": .0028, "Mortar Smooth": .5,
             "Brick Width": breed, "Row Height": maat})
    c = t.outputs[0]
    if not hout:
        f = k.n("ShaderNodeTexChecker", ins={"Vector": vec, "Scale": 1/maat,
                "Color1": licht, "Color2": donker}).outputs[0]
        c = k.mix(t.outputs[1], k.mix(.83, c, f), (.088, .067, .055, 1))
    vlek = k.n("ShaderNodeTexNoise", ins={"Vector": vec, "Scale": 1.8, "Detail": 6}).outputs[0]
    nerf = k.n("ShaderNodeTexNoise", ins={"Vector": vec, "Scale": 46, "Detail": 3}).outputs[0]
    c = k.mix(k.math("MULTIPLY", k.ramp(vlek, .28, .71), .31), c, (.14, .10, .073, 1))
    k.nt.links.new(c, bs.inputs["Base Color"])
    k.nt.links.new(k.math("ADD", .185, k.math("MULTIPLY", vlek, .34)), bs.inputs["Roughness"])
    reliëf = k.math("SUBTRACT", k.math("MULTIPLY", nerf, .22), t.outputs[1])
    bump = k.n("ShaderNodeBump", ins={"Height": reliëf, "Distance": .006, "Strength": .48})
    k.nt.links.new(bump.outputs[0], bs.inputs["Normal"])


def maak(p):
    patroon("tegel", p.data["tegels"]["per_diameter"]*2*p.straal,
            (.49, .415, .30, 1), (.265, .227, .184, 1))
    patroon("ruitjes", .136, (.55, .395, .205, 1), (.039, .099, .089, 1), wand=True)
    patroon("planken", .153, (.30, .143, .063, 1), (.115, .052, .023, 1), hout=True)
    m.effen("matglas", (.85, .91, 1, 1), gloed=2.1)
    m.effen("opaal", (1, .72, .4, 1), gloed=3.1)
    for naam, rgb in dict(p.data["kleur"], kalk=[.62, .55, .432]).items():
        if not isinstance(rgb, list):
            continue
        hout = naam in ("lijst", "eiken", "kap")
        if naam in ("brons", "messing", "ruit", "papier", "inkt"):
            m.effen(naam, (*rgb, 1), .14 if naam == "ruit" else .36,
                    .72 if naam in ("brons", "messing") else 0)
            continue
        mat, k, bs = m._basis(naam)
        mat.diffuse_color = (*rgb, 1)
        vec = k.n("ShaderNodeNewGeometry").outputs["Position"]
        if hout:
            vec = k.n("ShaderNodeVectorMath", {"operation": "MULTIPLY"},
                      {0: vec, 1: (24, 24, 1.7)}).outputs[0]
        groot = k.n("ShaderNodeTexNoise", ins={"Vector": vec, "Scale": 1.7, "Detail": 6}).outputs[0]
        klein = k.n("ShaderNodeTexNoise", ins={"Vector": vec, "Scale": 8 if hout else 49,
                                               "Detail": 3}).outputs[0]
        donker = tuple(x*(.29 if hout else .58) for x in rgb)+(1,)
        kleur = k.mix(k.ramp(groot, .22, .78), (*rgb, 1), donker)
        k.nt.links.new(kleur, bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = .27 if hout else .68
        bump = k.n("ShaderNodeBump", ins={"Height": klein, "Strength": .23, "Distance": .004})
        k.nt.links.new(bump.outputs[0], bs.inputs["Normal"])
