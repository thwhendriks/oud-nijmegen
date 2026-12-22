"""B1.7.8 Mededelingen: vijf borden aan de penanten, een affiche op de stijlen en papieren achter het glas.

Plek en maat komen van F65730. De teksten zijn eigen werk in de stijl van de jaren dertig en staan als
beeld in texturen/mededelingen/. Bron per maat in het dossier B1.7.8_mededelingen.md.
"""
from pathlib import Path
import bpy
from .. import materialen as m
from ..geo import Stelsel
from .kast import GLAS, HOUT, LANGS, NEUS, VOOR, strook

BEELD = Path(__file__).resolve().parents[2] / "texturen" / "mededelingen"
BORD = .46                                  # breedte van het papier in een bord
# Onder- en bovenkant van dat papier boven de vloer, per penant van links. Ze hingen niet precies gelijk.
BORDEN = ((1.335, 1.917), (1.308, 1.934), (1.330, 1.910), (1.337, 1.930), (1.340, 1.934))
LIJST, KOP = .042, .065                     # breedte van de lijst opzij en onder, en boven
# Affiche van twee vellen op de stijlen van loket 4: naam, van en tot langs het front, van en tot boven de vloer.
AFFICHE = (("affiche_boven", -0.280, 0.330, 1.725, 2.171), ("affiche_onder", -0.300, 0.310, 1.354, 1.725))
# Papieren achter het glas, van links naar rechts.
PAPIER = (("avond", -3.489, -3.309, 1.273, 1.521), ("beurt", -3.197, -2.902, 1.617, 1.830),
          ("weekend", -2.015, -1.835, 1.275, 1.523), ("abonnementen", -1.656, -1.489, 1.586, 1.837),
          ("honden", 0.895, 1.075, 1.321, 1.568), ("buitenland", 1.285, 1.450, 1.592, 1.849),
          ("rijwielen", 2.420, 2.600, 1.283, 1.531), ("stations", 3.883, 4.088, 1.213, 1.514),
          ("bagage", 4.849, 5.060, 1.210, 1.545))


def bouw(B, h):
    fijn = B.detail != 1
    for nr, (u, (laag, hoog)) in enumerate(zip(h.grenzen[1:], BORDEN), 1):
        bord(B, raaklijn(h, u), f"bord_{nr}", h.z+laag, h.z+hoog, fijn)
    for naam, a, b, laag, hoog in AFFICHE:
        papier(B, raaklijn(h, 0), naam, a, b, h.z+laag, h.z+hoog, VOOR+.014)
    # In de kijker vóór de ruit, zodat het papier zijn eigen plek in de gebakken textuur krijgt.
    d = GLAS+(-.012 if fijn else .006)
    for naam, a, b, laag, hoog in PAPIER:
        u, w = (a+b)/2, (b-a)/2
        papier(B, raaklijn(h, u), naam, -w, w, h.z+laag, h.z+hoog, d)


def raaklijn(h, u):
    """Recht vlak dat het front raakt in u. Papier en borden zijn plat, ook naast de bocht."""
    return Stelsel(h.st.p(u, 0), h.st.p(u, 0, 1)-h.st.p(u, 0))


def bord(B, lijn, naam, laag, hoog, fijn):
    """Papier in een houten lijst, plat tegen de pilaster en midden op de penant."""
    w = BORD/2
    papier(B, lijn, naam, -w, w, laag, hoog, NEUS+.012)
    # Doorsnede van de lijst: deel van de breedte vanaf de buitenkant, en de dikte.
    reeks = ((0, .001), (0, .020), (.08, .025), (.42, .025), (.52, .020), (.85, .017), (1, .012)) if fijn else \
            ((0, .001), (0, .024), (.60, .024), (1, .012))

    def ring(deel, d):
        o, k = LIJST*(1-deel), KOP*(1-deel)
        return [lijn.p(x, y, NEUS+d) for x, y in ((-w-o, laag-o), (w+o, laag-o), (w+o, hoog+k), (-w-o, hoog+k))]
    for p, q in zip(reeks, reeks[1:]):
        r, s = ring(*p), ring(*q)
        for i in range(4):
            j = (i+1) % 4
            strook(B, HOUT, [r[i], r[j], s[j], s[i]], LANGS)


def papier(B, lijn, naam, a, b, laag, hoog, d):
    hoeken = [lijn.p(x, y, d) for x, y in ((a, laag), (b, laag), (b, hoog), (a, hoog))]
    B.vlak(materiaal(naam, *hoeken), hoeken)


def materiaal(naam, hoek, rechts, _, boven):
    """Papier met inkt. De plek op het beeld volgt uit de drie hoeken, dus het gaas heeft geen eigen uitslag nodig."""
    mat, k, bs = m._basis("mededeling_"+naam)
    vel, inkt = (bpy.data.materials[n].diffuse_color for n in ("papier", "inkt"))
    mat.diffuse_color = vel
    beeld = bpy.data.images.load(str(BEELD / f"{naam}.png"), check_existing=True)
    beeld.colorspace_settings.name = "Non-Color"
    beeld.pack()
    plek = k.n("ShaderNodeVectorMath", {"operation": "SUBTRACT"}, {0: k.n("ShaderNodeNewGeometry").outputs["Position"], 1: hoek})

    def langs(punt):
        as_ = punt-hoek
        return k.n("ShaderNodeVectorMath", {"operation": "DOT_PRODUCT"}, {0: plek.outputs[0], 1: as_/as_.length_squared}).outputs["Value"]
    uv = k.n("ShaderNodeCombineXYZ", ins={0: langs(rechts), 1: langs(boven)})
    wit = k.n("ShaderNodeTexImage", {"image": beeld, "extension": "EXTEND"}, {0: uv.outputs[0]}).outputs[0]
    k.nt.links.new(k.mix(wit, tuple(inkt), tuple(vel)), bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = .8
    return mat.name
