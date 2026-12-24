"""Procedurele afwerking. Kleurkeuzes zijn interpretaties van toonwaarden."""
from math import cos, radians, sin
from pathlib import Path
import bpy
from . import materialen as m
from . import interieur_afwerking as afwerking


METAAL = {"ijzer": ((.042, .049, .055, 1), .32, .78), "beslag": ((.43, .252, .091, 1), .245, .87),      # kleur, ruw, metaal
          "staal": ((.235, .214, .18, 1), .194, .92)}


def lampstoffen(kleur):
    """De stoffen van de booglamp uit de hal, voor dezelfde lampen op het perron. kleur: [kleur] uit interieur.toml."""
    melkglas("lamp_opaal")
    m.effen("lamp_brons", (*kleur["brons"], 1), .36, .72)
    m.effen("lamp_room", (*kleur["room"], 1), .3)
    for naam, stof in METAAL.items():
        m.effen("lamp_"+naam, *stof)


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
    getrokken_glas("glas_loket", .0036)
    getrokken_glas("portaalglas", .0007)      # op F65731 weerspiegelt een rechte lijn bijna recht
    marmer_legblad(p)
    m.effen("loketluik", (.27, .255, .215, 1), .55)
    for naam, stof in METAAL.items():
        m.effen(naam, *stof)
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
        kleur = (tint+ruis)[:, :, None]*[.22, .1, .066]
        rand = [.36, .322, .252]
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


def getrokken_glas(naam, golving):
    """Oud getrokken glas: helder, met lange golven die het beeld erachter vervormen (F65730 en F65729).

    Alleen de blik breekt. Voor schaduw en strooilicht is de ruit doorzichtig, anders blijft het erachter donker.
    """
    mat, k, bs = m._basis(naam)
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
    bump = k.n("ShaderNodeBump", ins={"Height": hoogte, "Distance": golving, "Strength": 1})
    k.nt.links.new(bump.outputs[0], bs.inputs["Normal"])
    pad = k.n("ShaderNodeLightPath")
    door = k.n("ShaderNodeBsdfTransparent", ins={0: (.86, .89, .85, 1)})
    keuze = k.n("ShaderNodeMixShader", ins={0: k.math("MAXIMUM", pad.outputs["Is Shadow Ray"], pad.outputs["Is Diffuse Ray"]),
                                            1: bs.outputs[0], 2: door.outputs[0]})
    uit = next(n for n in k.nt.nodes if n.type == "OUTPUT_MATERIAL")
    k.nt.links.new(keuze.outputs[0], uit.inputs["Surface"])


def marmer_legblad(p):
    """Gepolijst wit marmer met grijze wolken en aders, per plaat anders. Voor elk loket is de glans weggesleten.

    Tekening van de steen en slijtage zijn een aanname (dossier B1.7.6), de lichte toon komt van F65730 en F65729.
    """
    g = p.data["loketten"]
    mat, k, bs = m._basis("marmer_legblad")
    mat.diffuse_color = (.66, .635, .57, 1)
    f = k.math
    vec = k.n("ShaderNodeNewGeometry").outputs["Position"]
    x, y, z = k.n("ShaderNodeSeparateXYZ", ins={0: vec}).outputs
    as_, half = sum(p.assen)/2, g["recht_m"]/2
    plaat = f("FLOOR", f("DIVIDE", f("ADD", x, half-as_), g["recht_m"]/(g["vakken"]-2)))
    v = k.n("ShaderNodeCombineXYZ", ins={0: f("ADD", x, f("MULTIPLY", plaat, 5.37)),
                                          1: f("ADD", y, f("MULTIPLY", plaat, 2.91)), 2: z}).outputs[0]
    v = afwerking.rek(k, v, (1, 1.7, 1.7))
    ader, takje = afwerking.ruis(k, v, 1.9, 7), afwerking.ruis(k, v, 5.3, 6)
    wolk = k.ramp(afwerking.ruis(k, v, 1.3, 5), .36, .70)
    draad = f("MULTIPLY", k.ramp(afwerking.afstand(k, ader, .5), .021, .002), k.ramp(takje, .36, .60))
    haar = k.ramp(afwerking.afstand(k, takje, .47), .010, .001)
    c = k.mix(f("MULTIPLY", wolk, .60), (.69, .66, .59, 1), (.385, .385, .37, 1))
    c = k.mix(f("MULTIPLY", draad, .74), c, (.135, .142, .145, 1))
    c = k.mix(f("MULTIPLY", haar, .26), c, (.22, .215, .20, 1))
    # Slijtage waar het geld wordt geschoven: vóór elk loket, tot aan de voorrand.
    slijt, r = 0, g["hoekstraal_m"]
    hoek, d = radians(g["hoekloket_graden"]), .27
    plekken = [(as_+j*g["stap_m"], p.front-d) for j in range(-(g["vakken"]//2)+1, g["vakken"]//2)]
    plekken += [(as_+s*(half+(r+d)*sin(hoek)), p.front+r-(r+d)*cos(hoek)) for s in (-1, 1)]
    for px, py in plekken:
        slijt = f("MAXIMUM", slijt, f("MULTIPLY", afwerking.nabij(k, x, px, .36), afwerking.nabij(k, y, py, .30)))
    slijt = f("MULTIPLY", slijt, k.ramp(afwerking.ruis(k, vec, 7), .30, .62))
    c = k.mix(f("MULTIPLY", slijt, .34), c, (.42, .37, .29, 1))
    ruw = f("ADD", f("ADD", .13, f("MULTIPLY", slijt, .26)), f("MULTIPLY", afwerking.ruis(k, vec, 60, 2), .06))
    afwerking.afwerken(k, bs, c, ruw, f("MULTIPLY", slijt, afwerking.ruis(k, vec, 24, 3)), .0006)


def melkglas(naam="opaal"):
    mat, k, bs = m._basis(naam)
    mat.diffuse_color = (.97, .824, .645, 1)
    bs.inputs["Base Color"].default_value = mat.diffuse_color
    bs.inputs["Roughness"].default_value = .22
    bs.inputs["Coat Weight"].default_value = .34
    bs.inputs["Emission Color"].default_value = (1, .725, .395, 1)
    hoek = k.n("ShaderNodeLayerWeight").outputs["Facing"]
    k.nt.links.new(k.mix(hoek, (1.36, 1.36, 1.36, 1), (.12, .12, .12, 1)),
                   bs.inputs["Emission Strength"])


def schildering(beeld, hoek, rechts, boven):
    """Geschilderd vlak uit texturen/schilderingen. De plek volgt uit drie hoeken, dus er is geen UV-laag nodig."""
    mat, k, bs = m._basis("schildering_"+beeld)
    pad = Path(__file__).resolve().parents[1] / "texturen" / "schilderingen" / f"{beeld}.jpg"
    im = bpy.data.images.load(str(pad), check_existing=True)
    im.pack()
    plek = k.n("ShaderNodeVectorMath", {"operation": "SUBTRACT"}, {0: k.n("ShaderNodeNewGeometry").outputs["Position"], 1: hoek})
    langs = [k.n("ShaderNodeVectorMath", {"operation": "DOT_PRODUCT"}, {0: plek.outputs[0], 1: (q-hoek)/(q-hoek).length_squared}).outputs["Value"]
             for q in (rechts, boven)]
    uv = k.n("ShaderNodeCombineXYZ", ins={0: langs[0], 1: langs[1]})
    kleur = k.n("ShaderNodeTexImage", {"image": im, "extension": "EXTEND"}, {0: uv.outputs[0]}).outputs[0]
    mat.diffuse_color = (.2, .19, .15, 1)
    k.nt.links.new(kleur, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = .9
    return mat.name
