"""Toets en export voor #319 vanuit Blender. Met --inbouw ook de plaatsing in de hal."""
import json
from pathlib import Path
import struct
import sys
import bmesh
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree

sys.path.insert(0, str(Path(__file__).resolve().parent))
import proef_gaanderijkapiteel as proef
from bouwlib import interieur, interieur_gaanderij as rij, render
from bouwlib.beelden import gaanderijkapiteel as kap


def schrijf_json(pad, resultaat):
    pad.write_text(json.dumps(resultaat, indent=2, ensure_ascii=False, allow_nan=False)+"\n")


def boom(me):
    return BVHTree.FromPolygons([v.co[:] for v in me.vertices],
                                [t.vertices[:] for t in me.loop_triangles], all_triangles=True)


def oppervlakte(me, bvh):
    """Eenzijdige afstand van beide gedetailleerde koppen tot de vereenvoudigde huid."""
    d = [1000*bvh.find_nearest(v.co)[3] for v in me.vertices
         if abs(v.co.x) > .090 and -.31 < v.co.z < -.028]
    return dict(aantal=len(d), mediaan=round(float(np.median(d)), 3),
                p95=round(float(np.percentile(d, 95)), 3), grootste=round(max(d), 3))


def kop(bvh, teken):
    """Meet in millimeters, bij gelijke lokale Y voor beide korte kanten."""
    def voor(y, z):
        punt = bvh.ray_cast((teken*.32, y/1000, z/1000), (-teken, 0, 0))[0]
        if punt is None:
            raise ValueError(f"Geen oppervlak op {y}, {z} mm")
        return round(teken*punt.x*1000, 2)

    # De snuit zelf gaat verder dan de kaak. Neem het profiel vlak bij de
    # mondhoek, buiten de snorkussens. Op 67 mm meet je de bodem van de
    # muil. Op 72 mm snijdt de meetlijn de opstaande rand van de onderlip.
    kaak = [round(voor(s*72, -175)-voor(s*72, -205), 2) for s in (-1, 1)]
    # Meet elk gat ten opzichte van de brug tussen de sleuven. Zoek het
    # diepste punt in de centrale strook, vrij van het knopje onderaan.
    brug = voor(0, -216)
    sleuven = [round(brug-min(voor(s*y, -216) for y in range(26, 39)), 2) for s in (-1, 1)]
    return dict(overstek_mm=kaak, sleuven_mm=sleuven, neus_mm=voor(0, -156),
                wang_mm=[voor(-72, z) for z in (-100, -120, -140, -150)],
                wenkbrauw_mm=[voor(s*66, -94) for s in (-1, 1)])


def meet(me, bvh):
    bm = bmesh.new()
    bm.from_mesh(me)
    # Zowel de schacht als de dekplaat omsluiten een open snede door de kelk.
    # Houd deze randen en het gedraaide profiel apart van gaten in het snijwerk.
    def hals(e):
        return e.is_boundary and all(v.co.z < -.35 and v.co.xy.length < .123 for v in e.verts)

    def dek(e):
        return e.is_boundary and all(-.0275 < v.co.z < 0 and abs(v.co.x) < .250
                                     and abs(v.co.y) < .144 for v in e.verts)

    r = dict(punten=len(me.vertices), driehoeken=len(me.loop_triangles),
             randen_hals=sum(hals(e) for e in bm.edges),
             randen_dekplaat=sum(dek(e) for e in bm.edges),
             randfouten=sum(not (e.is_contiguous and e.is_manifold)
                            and not (hals(e) or dek(e)) for e in bm.edges),
             losse_punten=sum(not v.link_faces for v in bm.verts))
    bm.free()
    punten = np.empty((len(me.vertices), 3), dtype="f")
    me.vertices.foreach_get("co", punten.ravel())
    assert np.isfinite(punten).all()
    r["omvang_mm"] = np.round(np.ptp(punten.astype(float), axis=0)*1000, 2).tolist()
    r["kanten"] = {kant: kop(bvh, s) for kant, s in (("plus_x", 1), ("min_x", -1))}
    # Bij pen3 staat de andere korte kant naar de camera. Transformeer de hele
    # huid voor de projectie, inclusief de omkering van de ongelijke wenkbrauwen.
    r["F65733_px"] = {}
    for plaats, teken, dx in (("pen2", 1, 0), ("pen3", -1, -3.19)):
        g, a, h = punten.T
        voor = (teken*g > .265) & (np.abs(a) < .032) & (h < -.13) & (h > -.181)
        x, y = kap.FOTO.plek(np.column_stack((teken*a[voor], teken*g[voor]+dx, h[voor])))
        u, v = kap.FOTO.hart
        r["F65733_px"][plaats] = np.round([u+x.min()*kap.FOTO.maat, v-y.max()*kap.FOTO.maat,
                                            u+x.max()*kap.FOTO.maat, v-y.min()*kap.FOTO.maat], 2).tolist()
    return r


def exporteer(ob, pad, steen):
    for o in bpy.context.scene.objects:
        o.select_set(False)
    ob.animation_data_clear()
    ob.hide_viewport = ob.hide_render = False
    bpy.context.view_layer.update()
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob
    ob.data.materials[0] = steen
    bpy.ops.export_scene.gltf(filepath=str(pad), export_format="GLB", use_selection=True,
                              export_texcoords=False, export_normals=True, export_yup=True,
                              export_animations=False, export_materials="EXPORT")
    with pad.open("rb") as f:
        kop_, versie, grootte, n, soort = struct.unpack("<4sIII4s", f.read(20))
        assert (kop_, versie, grootte, soort) == (b"glTF", 2, pad.stat().st_size, b"JSON")
        doc = json.loads(f.read(n))
        lengte, blok = struct.unpack("<I4s", f.read(8))
        assert blok == b"BIN\0"
        data = f.read(lengte)
    mesh, = doc["meshes"]
    deel, = mesh["primitives"]
    node, = [v for v in doc["nodes"] if "mesh" in v]
    assert not set(node).intersection(("matrix", "scale", "translation", "rotation"))
    assert {"POSITION", "NORMAL"} <= set(deel["attributes"])
    aantal = doc["accessors"][deel["indices"]]["count"]
    assert aantal > 0 and aantal % 3 == 0
    resultaat = dict(bytes=grootte, driehoeken_glb=aantal//3)
    if pad.stem in ("proef", "gelijk", "licht"):
        def lees(i):
            acc = doc["accessors"][i]
            view = doc["bufferViews"][acc["bufferView"]]
            offset = view.get("byteOffset", 0) + acc.get("byteOffset", 0)
            assert "byteStride" not in view
            k = {"SCALAR": 1, "VEC3": 3}[acc["type"]]
            return np.frombuffer(data, {5121: "u1", 5123: "<u2", 5125: "<u4", 5126: "<f4"}[acc["componentType"]],
                                 acc["count"]*k, offset).reshape(-1, k)

        # Toets de geëxporteerde steen zelf. In GLB wijst Y omhoog. Een vlakke
        # plaat en een gedraaide ring mogen verschillende diagonalen hebben.
        xyz = lees(deel["attributes"]["POSITION"])
        punten = [tuple(q) for q in np.rint(xyz.astype(float)*1e6).astype(int).tolist()]
        spiegel = [(-x, y, z) for x, y, z in punten]
        assert set(punten) == set(spiegel)
        drie = lees(deel["indices"]).reshape(-1, 3)
        koppen = drie[(xyz[drie, 1].max(1) < -.028) & (xyz[drie, 1].min(1) > -.35)].tolist()

        def sleutel(a, b, c):
            return min((a, b, c), (b, c, a), (c, a, b))

        origineel = {sleutel(punten[a], punten[b], punten[c]) for a, b, c in koppen}
        assert origineel == {sleutel(spiegel[c], spiegel[b], spiegel[a]) for a, b, c in koppen}
        resultaat["spiegeling_x"] = dict(unieke_punten=len(set(punten)), driehoeken_snijwerk=len(koppen),
                                         raster_mm=.001, ontbrekende_spiegelbeelden=0)
    return resultaat


def plaatsen(p):
    uit = {}
    for plek, m in rij.kapiteelplaatsen(p):
        richting = 1 if m[0][0] > 0 else -1
        assert m.to_3x3().determinant() > 0
        assert abs(m[0][1])+abs(m[1][0]) < 1e-5
        assert plek not in uit
        uit[plek] = dict(positie=[round(x, 5) for x in m.translation],
                         schaal=[round(x, 6) for x in m.to_scale()], graden=0 if richting == 1 else 180,
                         band_naar_plus_x="links" if richting == 1 else "rechts",
                         band_naar_min_x="rechts" if richting == 1 else "links",
                         bron="F65733, alleen +X" if plek in ("pen2", "pen3") else "C")
    assert len(uit) == 32
    assert sum(v["graden"] == 180 for v in uit.values()) == 12
    assert sum(plek.startswith("k") for plek in uit) == 8
    for plek, v in uit.items():
        klein = plek.startswith("k")
        assert np.allclose(v["schaal"], [.215/.245, .215/.245, .255/.38] if klein else [1]*3, atol=1e-6)
        assert v["graden"] == (180 if not klein and int(plek[-1]) % 2 else 0)
    for plek, xyz in (("pen2", [11.82, 13.7776, 9.78]), ("pen3", [8.63, 13.7776, 9.78]),
                      ("kn4", [5.125, 12.1328, 11.015])):
        assert np.allclose(uit[plek]["positie"], xyz)
    return uit


def toets():
    uit = Path(bpy.data.filepath).parent
    map_ = uit.parent/"metingen"
    modellen = {k: bpy.data.objects["Kop "+k] for k in ("main", "proef", "gelijk", "licht")}
    steen = bpy.data.materials.new("Matte kalksteen")
    steen.diffuse_color, steen.roughness = (.443, .374, .279, 1.), .79
    rapport = {}
    for k, ob in modellen.items():
        bvh = boom(ob.data)
        r = meet(ob.data, bvh)
        if k in ("gelijk", "licht"):
            r["afstand_van_proef_mm"] = oppervlakte(modellen["proef"].data, bvh)
        r.update(exporteer(ob, uit/(k+".glb"), steen))
        rapport[k] = r
        print(k, r, flush=True)
    context = bpy.data.objects["Schacht en aanzet"]
    info = exporteer(context, uit/"zuil.glb", steen)
    info["driehoeken"] = len(context.data.loop_triangles)
    schrijf_json(map_/"context.json", info)
    schrijf_json(map_/"model.json", rapport)
    schrijf_json(map_/"plaatsen.json", plaatsen(interieur.Plan(proef.lees_gebouw())))
    assert abs(rapport["gelijk"]["driehoeken_glb"]/rapport["main"]["driehoeken_glb"]-1) < .002
    # Vergelijk ook bytes met de lichte GLB van de bestaande steen, in dezelfde exporteur.
    oud = proef.werk.object_steen("Bestaande lichte vorm", kap.kapiteel(1), steen,
                                  proef.werk.collectie("Vergelijking"), True)
    oudlicht = exporteer(oud, map_/"oudlicht.glb", steen)
    schrijf_json(map_/"oudlicht.json", oudlicht)
    for k in ("bytes", "driehoeken_glb"):
        assert rapport["licht"][k] <= oudlicht[k]
    for k, r in rapport.items():
        assert r["losse_punten"] == 0
        for kant in r["kanten"].values():
            assert 270 < kant["neus_mm"] < 290
            assert min(kant["sleuven_mm"]) > 15
            assert all(65 < d < 100 for d in kant["overstek_mm"])
        if k != "main":
            assert r["randfouten"] <= rapport["main"]["randfouten"]


def inbouw():
    """Gebruik de echte afdrukken. De stand alle geldt alleen in het geheugen van deze toets."""
    from bouwlib import three_uitvoer
    p = interieur.Plan(proef.lees_gebouw())
    kaart = plaatsen(p)
    for stand, fijn in (("uit", 2), ("proef", 2), ("alle", 2), ("uit", 1), ("alle", 1), ("alle", 0)):
        render.leeg_scene()
        bpy.data.materials.new("klei")
        p.data["gaanderij"]["dierenkop"] = stand
        binnen = {}
        rij.zet_kapitelen(binnen, p, True, fijn)
        bpy.context.view_layer.update()
        assert len(binnen) == 32
        verwacht = set() if not fijn or stand == "uit" else {"pen2"} if stand == "proef" else set(kaart)
        obj = {o["ornament_plek"]: o for o in binnen.values() if o.get("ornament") == "gaanderijkapiteel"}
        assert set(obj) == verwacht
        assert len({ob.data.name for ob in binnen.values()}) == (2 if stand == "proef" else 1)
        for plek, ob in obj.items():
            m = ob.matrix_world
            assert np.allclose(m.translation, kaart[plek]["positie"], atol=.00001)
            assert np.allclose(m.to_scale(), kaart[plek]["schaal"], atol=1e-6)
            assert (m[0][0] < 0) == (kaart[plek]["graden"] == 180)
        aantal = sum(len(o.data.loop_triangles) for o in binnen.values())
        print(stand, fijn, len(obj), "nieuwe kapitelen,", aantal, "driehoeken in de rij", flush=True)
        if fijn == 1:
            if stand == "uit":
                grens = aantal
            else:
                assert aantal <= grens
        if not obj:
            continue
        # Controleer op drie karakteristieke plaatsen ook de echte export in wereldassen.
        selectie = {o.name: o for k, o in obj.items() if k in ("pen2", "pen3", "kn4")}
        telling = {o["ornament_plek"]: len(o.data.loop_triangles) for o in selectie.values()}
        cfg = three_uitvoer.lees_instellingen(str(proef.ROOT))
        groepen = three_uitvoer.verdeel({}, selectie, cfg, {})
        assert {v["ornament_plek"] for v in groepen.values()} == set(telling)
        for gr in groepen.values():
            assert gr["ornament"] == "gaanderijkapiteel" and gr["soort"] == "vc"
            assert gr["standpunt"]["naam"] == proef.KAART["station"]["naam"]
            assert len(gr["ob"].data.loop_triangles) == telling[gr["ornament_plek"]]
            if gr["ornament_plek"] == "kn4":
                bvh = boom(gr["ob"].data)
                x, y, z = kaart["kn4"]["positie"]
                for s in (-1, 1):
                    hit = bvh.ray_cast((x+s*.32, y, z-.156*.255/.38), (-s, 0, 0))[0]
                    assert hit and .225 < abs(hit.x-x) < .26


if __name__ == "__main__":
    inbouw() if "--inbouw" in sys.argv else toets()
