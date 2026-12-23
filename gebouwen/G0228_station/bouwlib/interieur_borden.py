"""B1.10 Aanplakborden en affiches in de vestibule: papieren op de kopwanden en twee vrijstaande borden.

Plaats en maat staan in interieur.toml [borden]. De beelden zijn eigen werk in de stijl van de jaren
dertig en staan in texturen/borden/, met het script dat ze tekent.
"""
from pathlib import Path
import bpy
from mathutils import Vector
from . import materialen as m
from .geo import Stelsel

BEELD = Path(__file__).resolve().parents[1] / "texturen" / "borden"


def borden(B, p):
    w = p.data["borden"]
    B.kies("borden")
    vlak = p.data["kopwanden"]["vlak_m"]
    wanden = {"zuid": Stelsel((p.l+vlak, 0, 0), (1, 0, 0)), "noord": Stelsel((p.h-vlak, 0, 0), (-1, 0, 0))}
    los, uit = w["papier_los_m"][0 if B.detail == 1 else 1], w["tegellijst_m"]
    for kant, st in wanden.items():
        for beeld, y0, y1, laag, hoog, soort in w[kant]:
            a, b = sorted((y0*st.u.y, y1*st.u.y))
            hangt(B, st, beeld, a, b, p.z+laag, p.z+hoog, soort, los, uit, w)
        for beeld, y0, y1, laag, hoog in w["opschrift"].get(kant, ()):
            a, b = sorted((y0*st.u.y, y1*st.u.y))
            papier(B, st, beeld, a, b, p.z+laag, p.z+hoog, .006+los, p.data["kleur"])
    m.effen("zwart_bord", (.018, .017, .016, 1), .5)
    for q in w["vrijstaand"]["bord"]:
        (x0, y0), (x1, y1) = q["palen_m"]
        n = Vector((y1-y0, x0-x1, 0))
        vrijstaand(B, Stelsel((x0, y0, p.z), n), n.length, w["vrijstaand"], q["briefjes"], los)


def hangt(B, st, beeld, a, b, laag, hoog, soort, los, uit, w):
    """Boven de tegels plakt papier op de pleister. Lager hangt het over de tegellijst en dus los van de tegels."""
    d = los if soort == "muur" else uit+los
    if soort == "lijst":
        r, dik = w["lijst_m"]
        for u, v, z0, z1 in ((a, b, hoog-r, hoog), (a, b, laag, laag+r), (a, a+r, laag+r, hoog-r), (b-r, b, laag+r, hoog-r)):
            B.sdoos(st, "eiken", u, v, z0, z1, uit, uit+dik)
        a, b, laag, hoog = a+r, b-r, laag+r, hoog-r
    elif soort == "bord":
        r, dik = w["lijst_m"]
        B.sdoos(st, "eiken", a, b, laag, hoog, uit, uit+dik)
        B.vlak("zwart_bord", rechthoek(st, a+r, b-r, laag+r, hoog-r, uit+dik+los))
        return
    papier(B, st, beeld, a, b, laag, hoog, d)


def vrijstaand(B, st, breed, v, briefjes, los):
    """Raam met kantelen tussen twee gedraaide palen, elk op een dwarse voet met schoren. Onder het raam is het open."""
    fijn = B.detail != 1
    dik = v["raam_dik_m"]/2

    def balk(u0, u1, z0, z1, d=dik):
        B.sdoos(st, "eiken", u0, u1, z0, z1, -d, d, True)

    blok = v["blok_m"][0]/2
    s0, s1 = v["stijl_m"]
    boven, onder, voetregel = v["regels_m"]
    balk(blok, breed-blok, *boven)
    balk(s0, breed-s0, *onder)
    balk(.03, breed-.03, *voetregel, dik*.8)
    for u0, u1 in ((s0, s1), (breed-s1, breed-s0)):
        balk(u0, u1, onder[1], boven[0])
    if fijn:
        # het lijstje dat op F65729 als lichte streep onder de kantelen loopt
        for h, d in v["profiel_m"]:
            balk(blok, breed-blok, h-.011, h+.011, dik+d)
    kanteel, gat, top = v["kanteel_m"]
    n = int((breed-2*blok+gat)/(kanteel+gat))
    u = breed/2-(n*(kanteel+gat)-gat)/2
    for i in range(n):
        B.sdoos(st, "eiken", u+i*(kanteel+gat), u+i*(kanteel+gat)+kanteel, boven[1], top, -dik, dik)
        B.vlak("eiken", [st.p(u+i*(kanteel+gat)+t, z, -dik) for t, z in ((kanteel, boven[1]), (0, boven[1]), (0, top), (kanteel, top))])
    for u in (0, breed):
        paal(B, st, u, v, fijn)
    beeld, laag, hoog = v["papier"]
    papier(B, st, beeld, s1, breed-s1, laag, hoog, .001+los)
    B.vlak("eiken", rechthoek(st, s1, breed-s1, onder[1], boven[0], 0)[::-1])
    B.vlak("eiken", rechthoek(st, s1, breed-s1, onder[1], boven[0], .001))
    for beeld, a, b, laag, hoog in briefjes:
        dik += .001        # ze hangen over de onderste regel en over elkaar
        papier(B, st, beeld, a, b, laag, hoog, dik+los)


def paal(B, st, u, v, fijn):
    x, y, z = st.p(u, 0)
    b, laag, hoog = v["blok_m"]
    n = 10 if fijn else 4
    draai = 0 if fijn else .785
    profiel = v["paal_m"] if fijn else [q for q in v["paal_m"] if q[2]]
    for (h0, r0, _), (h1, r1, _) in zip(profiel, profiel[1:]):
        if h0 != h1:
            B.ring("eiken", x, y, r0, z+h0, r1, z+h1, n, draai, draai+6.28318530718)
    B.sdoos(st, "eiken", u-b/2, u+b/2, laag, hoog, -b/2, b/2, True)
    breed, lang, dik = v["voet_m"]
    B.sdoos(st, "eiken", u-breed/2, u+breed/2, 0, dik, -lang/2, lang/2)
    hoogte, uitloop, dikte = v["schoor_m"]
    for s in (-1, 1):
        a, c = st.p(u, dik, s*uitloop), st.p(u, hoogte, 0)
        B.staaf("eiken", a, c, dikte/2, 4)
    if fijn:
        # knoppen van de pennen waarmee het raam aan de palen vastzit
        kant = -1 if u == 0 else 1
        for h in v["pennen_m"]:
            B.staaf("eiken", st.p(u, h), st.p(u+kant*.09, h), .016, 8)
            B.sdoos(st, "eiken", u+kant*.066, u+kant*.094, h-.024, h+.024, -.024, .024, True)


def rechthoek(st, a, b, laag, hoog, d):
    return [st.p(x, z, d) for x, z in ((a, laag), (b, laag), (b, hoog), (a, hoog))]


def papier(B, st, beeld, a, b, laag, hoog, d, band=None):
    hoeken = rechthoek(st, a, b, laag, hoog, d)
    B.vlak(materiaal(beeld, band, *hoeken), hoeken)


def materiaal(beeld, band, hoek, rechts, _, boven):
    """Het beeld op het papier. De plek volgt uit drie hoeken, dus het gaas heeft geen eigen uitslag nodig.
    Met band is het beeld een letter op de steen: wit wordt steen, zwart wordt inkt."""
    mat, k, bs = m._basis("bord_"+beeld)
    im = bpy.data.images.load(str(BEELD / f"{beeld}.png"), check_existing=True)
    if band:
        im.colorspace_settings.name = "Non-Color"
    im.pack()
    plek = k.n("ShaderNodeVectorMath", {"operation": "SUBTRACT"}, {0: k.n("ShaderNodeNewGeometry").outputs["Position"], 1: hoek})

    def langs(punt):
        as_ = punt-hoek
        return k.n("ShaderNodeVectorMath", {"operation": "DOT_PRODUCT"}, {0: plek.outputs[0], 1: as_/as_.length_squared}).outputs["Value"]
    uv = k.n("ShaderNodeCombineXYZ", ins={0: langs(rechts), 1: langs(boven)})
    kleur = k.n("ShaderNodeTexImage", {"image": im, "extension": "EXTEND"}, {0: uv.outputs[0]}).outputs[0]
    if band:
        kleur = k.mix(kleur, (*band["inkt"], 1), (*band["steen"], 1))
    mat.diffuse_color = (.8, .74, .6, 1)
    k.nt.links.new(kleur, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = .8
    return mat.name
