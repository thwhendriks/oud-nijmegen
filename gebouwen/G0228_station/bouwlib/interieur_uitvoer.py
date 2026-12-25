"""Alleen tijdelijke renderselecties. Geen wijziging aan meshes van de schil."""
from contextlib import contextmanager
from pathlib import Path
import bpy
from . import geo, render, uitvoer, interieur_detail, interieur_materialen


@contextmanager
def opname(p, B, schil, binnen, buiten, naam, klei):
    selectie = geo.Bouwer()
    verborgen = []
    mallen = {}
    reliëfs = [ob for k, ob in binnen.items() if k not in B.delen]
    kaart = naam == "betrouwbaarheid"
    entree = naam == "ingang"
    if naam == "doorsnede" or kaart:
        # Losse leien, bomen en gras staan niet in de lijsten hieronder en zouden vóór de snede zweven.
        eigen = {*buiten.values(), *binnen.values()}
        verborgen.extend(ob for ob in bpy.context.scene.objects
                         if ob.type not in ("CAMERA", "LIGHT") and ob not in eigen and not ob.hide_render)

    if naam == "doorsnede":
        verborgen.extend([*buiten.values(), *binnen.values()])
        # Snijd ook de belichting open, zodat de dikte van de neggen afleesbaar is.
        selectie.kies("snede")
        for deel in ("middenbouw", "middenrisaliet", "luifel", "perronzijde"):
            for mat, punten in schil.delen[deel]:
                if deel == "perronzijde" and min(q.y for q in punten) > p.diep+.31:
                    continue
                selectie.vlak(mat, punten)
        for k, vorm, plek in schil.plaatsen:
            if ".deurblad_midden" in k:
                selectie.v.extend((mat, [plek @ q for q in punten]) for mat, punten in schil.vormen[vorm])
        for vlakken in B.delen.values():
            selectie.v.extend(vlakken)
        selectie.knip(0, (.23, 0, 0), (1, 0, 0))
        selectie.knip(0, (p.l-.5, 0, 0), (-1, 0, 0))
        selectie.doos("voet", p.l, -p.m["stoep_diepte_m"], -.03, .23, p.diep, p.z-.003)
        # Vul de gezaagde wand tussen de twee bladen alleen in deze snede.
        # De begrenzingen komen uit het glas dat de snijlijn kruist.
        openingen = sorted((min(q.z for q in punten), max(q.z for q in punten))
                           for mat, punten in B.delen["hal"]
                           if mat in ("matglas", "uurglas") and max(q.y for q in punten) < 0
                           and min(q.x for q in punten) < .23 < max(q.x for q in punten))
        for i, (_, onder) in enumerate(openingen):
            boven = openingen[i+1][0] if i+1 < len(openingen) else p.midtop
            selectie.doos("steen", .23, -p.r["voorsprong_m"], onder, .234, p.v, boven)
    elif kaart:
        verborgen.extend([*buiten.values(), *binnen.values()])
        # Opengewerkte maquette. Laat de achterste gewelfstrook staan.
        for deel, vlakken in B.delen.items():
            selectie.kies(deel)
            kleur = "betr_"+p.data[deel]["betrouwbaarheid"]
            for mat, punten in vlakken:
                if deel in ("hal", "betimmering") and min(q.y for q in punten) < p.d+.4:
                    continue
                if deel in ("wachtkamer", "buffet") and mat != "planken":
                    if min(q.y for q in punten) < p.wv+.24 or min(q.z for q in punten) > p.wtop-.48:
                        continue
                selectie.vlak(kleur, punten)
            if deel == "gewelf":
                selectie.knip(0, (0, p.na, 0), (0, -1, 0))
            if deel in ("hal", "betimmering"):
                selectie.knip(0, (0, 0, p.kapiteel), (0, 0, 1))
    else:
        def deuropening(punten):
            return all(abs(q.x-p.r["raamassen_m"][1]) <= p.r["deur_breedte_m"]/2+.002
                       and q.z < p.m["latei_m"]+.5 and q.y < 0 for q in punten)

        verborgen.append(buiten["middenrisaliet"])
        selectie.kies("opname")
        for mat, punten in schil.delen["middenrisaliet"]:
            if entree and deuropening(punten):
                if mat in ("glas", "deur") or (mat == "kozijn" and all(abs(q.x) < .1 for q in punten)):
                    continue
            selectie.vlak(mat, punten)
        if entree:
            verborgen.extend(ob for k, ob in buiten.items() if ".deurblad_midden_2" in k)
            verborgen.append(binnen["betimmering"])
            for mat, punten in B.delen["betimmering"]:
                if not deuropening(punten):
                    selectie.vlak(mat, punten)
            verborgen.append(binnen["hal"])
            for mat, punten in B.delen["hal"]:
                if mat != "matglas" or not deuropening(punten):
                    selectie.vlak(mat, punten)

    if kaart:
        for ob in reliëfs:
            if ob.data not in mallen:
                mallen[ob.data] = ob.data.materials[0]
                ob.data.materials[0] = bpy.data.materials["betr_"+ob["betrouwbaarheid"]]
    elif naam == "doorsnede":
        for ob in reliëfs:
            if ob.location.x < 0:
                verborgen.remove(ob)
    tijdelijk = render.maak_objecten(selectie, {}, klei=klei and not kaart)
    for k, ob in tijdelijk.items():
        interieur_detail.bekleed(ob.data, selectie.delen[k])
    try:
        for obj in verborgen:
            obj.hide_render = True
        yield
    finally:
        for me, mat in mallen.items():
            me.materials[0] = mat
        for obj in verborgen:
            obj.hide_render = False
        for obj in tijdelijk.values():
            me = obj.data
            bpy.data.objects.remove(obj, do_unlink=True)
            bpy.data.meshes.remove(me)


@contextmanager
def tegenvlak(B, p):
    """Geef dunne schotten een rug voor de richtingsproef van de webbakker.

    De vrije ruimte tussen de spanten of ín de kiosk is soms groter dan
    die voor het vlak, bijvoorbeeld vlak achter een zuil. De ruimtetoets
    keert zo'n vlak dan naar de spouw. Alleen tijdens die toets krijgt
    het een binnenste blad. Cycles en de GLB zien dat hulpblad niet.
    """
    from mathutils import Vector
    blad = geo.Bouwer().kies("rug_interieur")
    for mat, punten in B.delen["hal"]:
        if mat != "kalk":
            continue
        # Alleen het pleistervlak, niet de haakse dagkanten.
        x, y = punten[0].xy
        if all(abs(q.y-y) < 1e-5 for q in punten):
            if min(abs(y-v) for v in (p.v, p.d, p.achter)) > 1e-5:
                continue
            stap = Vector((0, .045 if y > p.hart else -.045, 0))
        elif all(abs(q.x-x) < 1e-5 for q in punten):
            if min(abs(x-u) for u in (p.l, p.h, *p.wangen)) > 1e-5:
                continue
            stap = Vector((.045 if x > sum(p.assen)/2 else -.045, 0, 0))
        else:
            continue
        blad.vlak(mat, [q+stap for q in punten])
    # De kap is halfelliptisch. Leg het tegenvlak enkele cm binnen de kap.
    for mat, punten in B.delen["loketten"]:
        if mat == "kap" and len(punten) == 4:
            n = (punten[1]-punten[0]).cross(punten[3]-punten[0]).normalized()
            blad.vlak(mat, [q-n*.065 for q in punten])
    ob = render.maak_objecten(blad, {})["rug_interieur"]
    for soort in ("camera", "diffuse", "glossy", "transmission", "volume_scatter", "shadow"):
        setattr(ob, "visible_"+soort, False)
    try:
        yield
    finally:
        me = ob.data
        bpy.data.objects.remove(ob, do_unlink=True)
        bpy.data.meshes.remove(me)


def proefdruk(binnen):
    """Bewaar het metsel- en loodverband apart van de UV-atlas voor het baklicht."""
    import numpy as np
    for ob in binnen.values():
        me = ob.data
        uv = me.uv_layers.get("Verband")
        if uv is None:
            continue
        coords = np.zeros((len(me.loops), 3), dtype=np.float32)
        vlak = np.empty(len(me.loops)*2, dtype=np.float32)
        uv.data.foreach_get("uv", vlak)
        coords[:, :2] = vlak.reshape(-1, 2)
        me.uv_layers.remove(uv)
        attribuut = me.attributes.new("Patroon", 'FLOAT_VECTOR', 'CORNER')
        attribuut.data.foreach_set("vector", coords.ravel())
    for naam in ("matglas", "rib"):
        nt = bpy.data.materials[naam].node_tree
        voor = next(n for n in nt.nodes if n.type == "UVMAP")
        na = nt.nodes.new("ShaderNodeAttribute")
        na.attribute_name = "Patroon"
        for link in list(voor.outputs[0].links):
            nt.links.new(na.outputs["Vector"], link.to_socket)
        nt.nodes.remove(voor)


def exporteer(binnen, pad):
    kopieën = []
    mallen = {}
    for naam, obj in binnen.items():
        if obj.data in mallen:
            k = mallen[obj.data].copy()
            bpy.context.scene.collection.objects.link(k)
        else:
            k = uitvoer._kopie(obj, "interieur_"+naam)
            mallen[obj.data] = k
            uitvoer._las(k.data, .00005)
            for i, mat in enumerate(list(k.data.materials)):
                e = uitvoer._effen_materiaal(mat)
                if mat.name in ("rib", "matglas") and not any(n.type == "TEX_IMAGE" for n in e.node_tree.nodes):
                    t = e.node_tree.nodes.new("ShaderNodeTexImage")
                    t.image = bpy.data.images.get("Patroon_"+mat.name) or interieur_materialen.tegelbeeld(mat.name)
                    bs = next(n for n in e.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
                    e.node_tree.links.new(t.outputs[0], bs.inputs["Base Color"])
                k.data.materials[i] = e
        k.matrix_world = obj.matrix_world
        kopieën.append(k)
    uitvoer._exporteer(kopieën, str(pad), draco=True, pas_toe=False)
    meshes = {k.data for k in kopieën}
    for k in kopieën:
        bpy.data.objects.remove(k, do_unlink=True)
    for me in meshes:
        bpy.data.meshes.remove(me)
    print(f"GLB interieur {pad.stat().st_size/1e6:.2f} MB")


def beelden(scene, p, B, schil, binnen, buiten, opties, breed):
    pad = Path(opties.uit)
    if opties.glb or opties.render is None:
        exporteer(binnen, pad / "interieur.glb")
    standpunten = {s["naam"]: s for s in p.standpunten()}
    namen = list(standpunten) if opties.render is None else opties.render.split(",")
    if opties.betrouwbaarheid:
        namen = ["betrouwbaarheid"]
    for naam in namen:
        if naam == "geen":
            continue
        sp = standpunten[naam]
        camera = render.camera(scene, sp, breed)
        camera.data.clip_start = sp.get("vrij_m", .3)
        if "schaal" in sp:
            camera.data.type = "ORTHO"
            camera.data.ortho_scale = sp["schaal"]

        with opname(p, B, schil, binnen, buiten, naam, opties.klei), legenda(scene, camera, naam, p):
            bestand = "vergelijking_"+naam if naam.startswith("F") else naam
            doel = pad / f"interieur_{bestand}.png"
            render.render(scene, str(doel))
            if opties.kwaliteit == "eind":
                palet(doel, 144 if naam in ("betrouwbaarheid", "doorsnede") else 192)


def palet(pad, aantal):
    """Geïndexeerde PNG voor het budget van 10 MB. Kies het palet per opname.

    Verdeel het RGB-histogram bij de gewogen mediaan op de as met de grootste
    variantie. Wijs elke kleur daarna aan de dichtstbijzijnde paletkleur toe.
    """
    import struct
    import zlib
    import numpy as np

    im = bpy.data.images.load(str(pad))
    im.colorspace_settings.name = "Non-Color"
    w, h = im.size
    pixels = np.empty(w*h*4, np.float32)
    im.pixels.foreach_get(pixels)
    bpy.data.images.remove(im)
    rgb = np.rint(pixels.reshape(h, w, 4)[::-1, :, :3]*255).astype(np.int32)
    codes, index, aantallen = np.unique(rgb @ [65536, 256, 1], return_inverse=True, return_counts=True)
    kleuren = ((codes[:, None] >> [16, 8, 0]) & 255).astype(np.float32)
    gewicht = aantallen**.8

    def vak(ids):
        g = gewicht[ids]
        centrum = np.average(kleuren[ids], axis=0, weights=g)
        fout = ((kleuren[ids]-centrum)**2*g[:, None]).sum(axis=0)
        return fout.sum(), fout.argmax(), centrum, ids

    vakken = [vak(np.arange(len(codes)))]
    while len(vakken) < min(aantal, len(codes)):
        i = max(range(len(vakken)), key=lambda k: vakken[k][0])
        _, asnr, _, ids = vakken.pop(i)
        ids = ids[np.argsort(kleuren[ids, asnr])]
        som = np.cumsum(gewicht[ids])
        knip = min(len(ids)-1, som.searchsorted(som[-1]/2)+1)
        vakken.extend((vak(ids[:knip]), vak(ids[knip:])))
    tabel = np.rint([v[2] for v in vakken]).astype(np.float32)
    tabel = tabel[np.argsort(tabel.sum(axis=1))]
    mapping = np.empty(len(codes), np.uint8)
    for i in range(0, len(codes), 4096):
        blok = kleuren[i:i+4096]
        afstand = ((blok[:, None, :]-tabel)**2).sum(axis=2)
        mapping[i:i+len(blok)] = afstand.argmin(axis=1)
    rijen = np.zeros((h, w+1), np.uint8)
    rijen[:, 1:] = mapping[index.reshape(h, w)]

    def chunk(soort, inhoud):
        return (struct.pack(">I", len(inhoud))+soort+inhoud+
                struct.pack(">I", zlib.crc32(soort+inhoud)))

    data = (b"\x89PNG\r\n\x1a\n"+chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 3, 0, 0, 0))+
            chunk(b"PLTE", tabel.astype(np.uint8).tobytes())+
            chunk(b"IDAT", zlib.compress(rijen.tobytes(), 9))+chunk(b"IEND", b""))
    if len(data) < pad.stat().st_size:
        pad.write_bytes(data)


@contextmanager
def legenda(scene, camera, naam, p):
    """Opschriften in het vlak van de orthografische camera, maten in beeldbreedten."""
    from . import materialen
    if naam not in ("doorsnede", "betrouwbaarheid"):
        yield
        return
    schaal = camera.data.ortho_scale
    obs = []
    oud = scene.world
    omgeving = bpy.data.worlds.new("Blad")
    omgeving.use_nodes = True
    lucht = next(n for n in omgeving.node_tree.nodes if n.type == "BACKGROUND")
    lucht.inputs[0].default_value = (.92, .91, .86, 1)
    lucht.inputs[1].default_value = 1.65
    zon = bpy.data.lights["zon"]
    sterkte = zon.energy
    zon.energy = 1.8
    if naam == "doorsnede":
        lamp = bpy.data.lights.new("Snijvlak", "AREA")
        lamp.energy, lamp.size = 2800, 15
        invul = bpy.data.objects.new("Invullicht", lamp)
        scene.collection.objects.link(invul)
        invul.location = (10, p.diep/2, p.top)
        invul.rotation_euler[1] = 1.570796
    scene.world = omgeving
    kleur = {"inkt": (.028, .038, .046, 1), "grijs": (.084, .092, .098, 1),
             **materialen.BETROUWBAARHEID}

    def letter(x, y, regel, maat=.012, tint="inkt"):
        mat = "schrift_"+tint
        if mat not in bpy.data.materials:
            materialen.effen(mat, kleur[tint], gloed=.42)
        tekst = bpy.data.curves.new("Toelichting", "FONT")
        tekst.body = regel
        tekst.size = schaal*maat
        tekst.materials.append(bpy.data.materials[mat])
        obj = bpy.data.objects.new("Bijschrift", tekst)
        scene.collection.objects.link(obj)
        obj.parent = camera
        obj.location = (x*schaal, y*schaal, -1)
        obj.visible_shadow = False
        obj.visible_diffuse = False
        obs.append(obj)

    def peil(z, y, opschrift):
        # De projectie van de snede is (Y, Z). Maatlijn tot op de gevel.
        v = (z-camera.location.z)/schaal
        eind = (y-camera.location.y)/schaal
        letter(-.47, v+.007, opschrift.replace(".", ","), .013)
        lijn = bpy.data.curves.new("Peil", "CURVE")
        lijn.dimensions = "3D"
        lijn.bevel_depth = .00053*schaal
        lijn.bevel_resolution = 0
        segment = lijn.splines.new("POLY")
        segment.points.add(1)
        for punt, x in zip(segment.points, (-.47, eind)):
            punt.co = (schaal*x, schaal*v, 0, 1)
        lijn.materials.append(bpy.data.materials["schrift_grijs"])
        obj = bpy.data.objects.new("Maatlijn", lijn)
        scene.collection.objects.link(obj)
        obj.parent = camera
        obj.location.z = -1
        obj.visible_shadow = False
        obj.visible_diffuse = False
        obs.append(obj)

    letter(-.47, .24, "NIJMEGEN    /    G0228                                      1894", .011, "grijs")
    if naam == "doorsnede":
        letter(-.47, .199, "Doorsnede stationshal", .026)
        letter(-.47, .172, "Van Stationsplein naar perron", .014, "grijs")
        letter(-.47, .077, "Middenrisaliet", .018)
        roos, dorpel = p.r["klok_hoogte_m"], p.r["raam_dorpel_m"]
        luifel = p.luifel["hoogte_rand_m"]
        peil(roos, -p.r["voorsprong_m"], f"Hart wijzerplaat    +{roos:.2f} m")
        peil(dorpel, p.v, f"Raamdorpel    +{dorpel:.2f} m")
        peil(luifel, -p.r["voorsprong_m"]-p.luifel["uitsteek_midden_m"],
             f"Luifelrand    +{luifel:.2f} m")
        peil(0, -p.m["stoep_diepte_m"], "Stationsplein    0,00 m")
        letter(.28, .042, "Hal en loketten", .018)
        letter(.28, .019, f'Zuilen tot kapiteel    {p.kapiteel-p.z:.2f} m'.replace(".", ","))
        letter(.28, -.004, f'Balie boven vloer     {p.data["loketten"]["blad_m"]:.2f} m'.replace(".", ","))
        letter(.28, -.23, f'Vloerpeil   +{p.z:.2f} m'.replace(".", ","), .014)
    else:
        letter(-.47, .199, "Betrouwbaarheid", .026)
        letter(-.47, -.235, "A", .024, "A")
        letter(-.445, -.233, "Vorm op meerdere foto's", .015)
        letter(-.192, -.235, "B", .024, "B")
        letter(-.168, -.233, "Deels afgeleid", .015)
        letter(.024, -.235, "C", .024, "C")
        letter(.049, -.233, "Verondersteld", .015)
        letter(.266, -.228, "Kleuren geïnterpreteerd", .012, "grijs")
        letter(.266, -.246, "Bestek 1892 en archieffoto’s", .012, "grijs")
    try:
        yield
    finally:
        zon.energy = sterkte
        if naam == "doorsnede":
            bpy.data.objects.remove(invul, do_unlink=True)
            bpy.data.lights.remove(lamp)
        scene.world = oud
        for obj in obs:
            curve = obj.data
            bpy.data.objects.remove(obj, do_unlink=True)
            bpy.data.curves.remove(curve)
        bpy.data.worlds.remove(omgeving)
