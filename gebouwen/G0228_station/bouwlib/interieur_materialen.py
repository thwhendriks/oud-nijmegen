"""Procedurele afwerking. Kleurkeuzes zijn interpretaties van toonwaarden."""
from . import materialen as m
from . import interieur_afwerking as afwerking


def maak(p):
    afwerking.raster(p, False)
    afwerking.raster(p, True)
    mat, k, bs = m._basis("planken")
    mat.diffuse_color = (.21, .111, .049, 1)
    afwerking.eiken(k, bs, k.n("ShaderNodeNewGeometry").outputs["Position"], mat.diffuse_color[:3], p)
    verband("matglas")
    verband("rib")
    melkglas()
    m.effen("uurglas", (.934, .913, .812, 1), .28, gloed=2.1)
    mat, k, bs = m._basis("portaalglas")
    mat.diffuse_color = (.15, .189, .205, 1)
    bs.inputs["Base Color"].default_value = (.86, .945, .934, 1)
    bs.inputs["Transmission Weight"].default_value = .95
    bs.inputs["Roughness"].default_value = .088
    bs.inputs["IOR"].default_value = 1.46
    glas_loket()
    m.effen("loketluik", (.27, .255, .215, 1), .55)
    m.effen("ijzer", (.042, .049, .055, 1), .32, .78)
    m.effen("beslag", (.43, .252, .091, 1), .245, .87)
    m.effen("staal", (.235, .214, .18, 1), .194, .92)
    for naam, rgb in p.data["kleur"].items():
        if not isinstance(rgb, list) or naam == "rib":
            continue
        hout = naam in ("lijst", "eiken", "kap", "eiken_bureau")
        if naam in ("brons", "messing", "ruit", "papier", "inkt"):
            m.effen(naam, (*rgb, 1), .14 if naam == "ruit" else .36,
                    .72 if naam in ("brons", "messing") else 0)
            continue
        mat, k, bs = m._basis(naam)
        mat.diffuse_color = (*rgb, 1)
        vec = k.n("ShaderNodeNewGeometry").outputs["Position"]
        if hout:
            afwerking.eiken(k, bs, vec, rgb, p)
        else:
            afwerking.steen(k, bs, vec, rgb, p, naam)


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
        teint = rng.uniform(-.047, .047, (4, 4))[y.astype(int), x.astype(int)]
        kleur = tint[:, :, None]*[.85, .895, .91]+teint[:, :, None]*[1, .37, -.71]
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
    kleur = k.n("ShaderNodeTexImage", {"image": tegelbeeld(naam)}, {0: k.n("ShaderNodeUVMap", {"uv_map": "Verband"}).outputs[0]}).outputs[0]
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
        golf = afwerking.ruis(k, afwerking.rek(k, vec, (1, 1, .48)), 9, 3)
        relief = k.math("ADD", golf, k.math("MULTIPLY", fijn, .043))
    else:
        kleur = k.mix(k.math("MULTIPLY", grof, .43), kleur, (.039, .017, .011, 1))
        relief = k.math("SUBTRACT", k.math("MULTIPLY", fijn, .142), kleur)
        bs.inputs["Roughness"].default_value = .82
    k.nt.links.new(kleur, bs.inputs["Base Color"])
    bump = k.n("ShaderNodeBump", ins={"Height": relief, "Distance": .004 if glas else .017,
                                      "Strength": .39 if glas else .69})
    k.nt.links.new(bump.outputs[0], bs.inputs["Normal"])


def glas_loket():
    """Oud getrokken glas: helder, met lange golven die het beeld erachter vervormen (F65730).

    Alleen de blik breekt. Voor schaduw en strooilicht is de ruit doorzichtig, anders blijft het kantoor donker.
    """
    mat, k, bs = m._basis("glas_loket")
    mat.diffuse_color = (.15, .189, .195, 1)
    bs.inputs["Base Color"].default_value = (.90, .93, .89, 1)
    bs.inputs["Transmission Weight"].default_value = 1
    bs.inputs["Roughness"].default_value = .012
    bs.inputs["IOR"].default_value = 1.46
    vec = k.n("ShaderNodeNewGeometry").outputs["Position"]
    # Sterkte per ruit verschillend: de ene golft duidelijk, de andere is bijna vlak.
    sterk = k.ramp(afwerking.ruis(k, vec, 1.7, 0), .38, .62)
    golf = afwerking.ruis(k, afwerking.rek(k, vec, (1, 1, .3)), 6.5, 0)
    hoogte = k.math("MULTIPLY", golf, k.math("ADD", .25, k.math("MULTIPLY", sterk, .75)))
    bump = k.n("ShaderNodeBump", ins={"Height": hoogte, "Distance": .0036, "Strength": 1})
    k.nt.links.new(bump.outputs[0], bs.inputs["Normal"])
    pad = k.n("ShaderNodeLightPath")
    door = k.n("ShaderNodeBsdfTransparent", ins={0: (.86, .89, .85, 1)})
    keuze = k.n("ShaderNodeMixShader", ins={0: k.math("MAXIMUM", pad.outputs["Is Shadow Ray"], pad.outputs["Is Diffuse Ray"]),
                                            1: bs.outputs[0], 2: door.outputs[0]})
    uit = next(n for n in k.nt.nodes if n.type == "OUTPUT_MATERIAL")
    k.nt.links.new(keuze.outputs[0], uit.inputs["Surface"])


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
