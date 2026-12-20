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
    patroon("tegel", p.data["tegels"]["plaat_m"],
            (.49, .415, .30, 1), (.265, .227, .184, 1))
    patroon("ruitjes", .136, (.55, .395, .205, 1), (.039, .099, .089, 1), wand=True)
    patroon("planken", .153, (.30, .143, .063, 1), (.115, .052, .023, 1), hout=True)
    verband("matglas")
    verband("rib")
    melkglas()
    mat, k, bs = m._basis("portaalglas")
    mat.diffuse_color = (.15, .189, .205, 1)
    bs.inputs["Base Color"].default_value = (.86, .945, .934, 1)
    bs.inputs["Transmission Weight"].default_value = .95
    bs.inputs["Roughness"].default_value = .088
    bs.inputs["IOR"].default_value = 1.46
    m.effen("ijzer", (.042, .049, .055, 1), .32, .78)
    m.effen("beslag", (.43, .252, .091, 1), .245, .87)
    m.effen("staal", (.235, .214, .18, 1), .194, .92)
    for naam, rgb in dict(p.data["kleur"], kalk=[.62, .55, .432]).items():
        if not isinstance(rgb, list) or naam == "rib":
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
        groot = k.n("ShaderNodeTexNoise", ins={"Vector": vec, "Scale": 1.7 if naam != "kalk" else .85, "Detail": 6}).outputs[0]
        klein = k.n("ShaderNodeTexNoise", ins={"Vector": vec, "Scale": 8 if hout else 49,
                                               "Detail": 3}).outputs[0]
        donker = tuple(x*(.29 if hout else (.728 if naam == "kalk" else .58)) for x in rgb)+(1,)
        kleur = k.mix(k.ramp(groot, .22, .78), (*rgb, 1), donker)
        if naam in ("steen", "snijwerk", "voet", "kalk"):
            korrel = k.n("ShaderNodeTexNoise", ins={"Vector": vec, "Scale": 224, "Detail": 2}).outputs[0]
            spat = k.math("ADD", k.math("MULTIPLY", k.ramp(klein, .31, .75), .19),
                          k.math("MULTIPLY", k.ramp(korrel, .47, .71), .31))
            kleur = k.mix(spat, kleur, tuple(.275*x for x in rgb)+(1,))
            klein = k.math("ADD", klein, k.math("MULTIPLY", korrel, .49))
        k.nt.links.new(kleur, bs.inputs["Base Color"])
        bs.inputs["Roughness"].default_value = .27 if hout else .68
        bump = k.n("ShaderNodeBump", ins={"Height": klein, "Strength": .23, "Distance": .004})
        k.nt.links.new(bump.outputs[0], bs.inputs["Normal"])


def tegelbeeld(naam):
    """Naadloze kleurtegels voor Cycles én GLB. Alle pixels komen uit het verband."""
    import bpy
    import numpy as np
    rng = np.random.default_rng(1894)
    w, h = (384, 288) if naam == "rib" else (160, 384)
    v, u = np.mgrid[0:h, 0:w]+.5
    x, y = u/w*4, v/h
    if naam == "rib":
        y *= 8
        x += .5*(np.floor(y)%2)
        tint = rng.uniform(.68, 1.24, (8, 4))[y.astype(int), x.astype(int)%4]
        ader = np.sin(u*.32+np.sin(v*.12))*.014 + np.sin(v*1.1+np.cos(u*.17))*.021
        ruis = rng.normal(0, .057, (h, w))+ader
        voeg = np.minimum((.5-abs(x%1-.5))*184, (.5-abs(y%1-.5))*67)
        factor = np.clip((6-voeg+ruis*13)/2.5, 0, 1)
        kleur = (tint+ruis)[:, :, None]*[.185, .052, .029]
        rand = [.43, .384, .3]
    else:
        y *= 4
        dx, dy = abs(x-np.round(x)), abs(y-np.round(y))*2.55
        # Puntige koppen van de zeskanten raken elkaar op de horizontale as.
        lijn = np.minimum(abs(.5-dx-dy)*.707, np.maximum(dx, .5-dy))
        factor = np.clip((.049-lijn)*68, 0, 1)
        tint = rng.uniform(.495, .96, (4, 4))[y.astype(int), x.astype(int)]
        tint = np.where(dx+dy < .5, .99, tint)
        kleur = tint[:, :, None]*[.85, .895, .91]
        rand = [.009, .012, .015]
    pixels = np.ones((h, w, 4), dtype=np.float32)
    pixels[:, :, :3] = kleur+(rand-kleur)*factor[:, :, None]
    im = bpy.data.images.new("Patroon_"+naam, width=w, height=h, alpha=False)
    # Blender bewaart de kleurkanalen van een 8-bits afbeelding als sRGB.
    pixels[:, :, :3] = 1.055*np.maximum(pixels[:, :, :3], 0)**(1/2.4)-.055
    im.pixels.foreach_set(pixels.ravel())
    im.pack()
    return im


def verband(naam):
    mat, k, bs = m._basis(naam)
    glas = naam == "matglas"
    mat.diffuse_color = (.8, .83, .87, 1) if glas else (.2, .08, .054, 1)
    vec = k.n("ShaderNodeNewGeometry").outputs["Position"]
    kleur = k.n("ShaderNodeTexImage", {"image": tegelbeeld(naam)}).outputs[0]
    fijn = k.n("ShaderNodeTexNoise", ins={"Vector": vec, "Scale": 83, "Detail": 5}).outputs[0]
    grof = k.n("ShaderNodeTexNoise", ins={"Vector": vec, "Scale": 2.4, "Detail": 5}).outputs[0]
    if glas:
        hoogte = k.n("ShaderNodeSeparateXYZ", ins={0: vec}).outputs[2]
        licht = k.math("ADD", k.math("MULTIPLY", k.ramp(hoogte, 2, 10), 1.49),
                       k.math("ADD", .56, k.math("MULTIPLY", grof, 1.47)))
        k.nt.links.new(kleur, bs.inputs["Emission Color"])
        k.nt.links.new(licht, bs.inputs["Emission Strength"])
        bs.inputs["Roughness"].default_value = .185
        bs.inputs["Coat Weight"].default_value = .45
        relief = k.math("ADD", grof, k.math("MULTIPLY", fijn, .043))
    else:
        kleur = k.mix(k.math("MULTIPLY", grof, .43), kleur, (.039, .017, .011, 1))
        relief = k.math("SUBTRACT", k.math("MULTIPLY", fijn, .142), kleur)
        bs.inputs["Roughness"].default_value = .82
    k.nt.links.new(kleur, bs.inputs["Base Color"])
    bump = k.n("ShaderNodeBump", ins={"Height": relief, "Distance": .004 if glas else .017,
                                      "Strength": .39 if glas else .69})
    k.nt.links.new(bump.outputs[0], bs.inputs["Normal"])


def melkglas():
    mat, k, bs = m._basis("opaal")
    mat.diffuse_color = (.97, .824, .645, 1)
    bs.inputs["Base Color"].default_value = mat.diffuse_color
    bs.inputs["Roughness"].default_value = .22
    bs.inputs["Coat Weight"].default_value = .34
    bs.inputs["Emission Color"].default_value = (1, .725, .395, 1)
    hoek = k.n("ShaderNodeLayerWeight").outputs["Facing"]
    k.nt.links.new(k.mix(hoek, (1.36, 1.36, 1.36, 1), (.12, .12, .12, 1)),
                   bs.inputs["Emission Strength"])
