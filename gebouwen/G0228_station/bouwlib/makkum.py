"""Lambrisering van de hal. Eigen werktekening en glazuur in texturen/makkum."""
import json
from pathlib import Path
import shutil

BRON = Path(__file__).resolve().parents[1] / "texturen" / "makkum"


# F33161, de strook tussen de raamnis bij x -7,135 en de deur bij -10,22.
# De grenzen liggen net in de openingen, zodat de hele strook dezelfde verschuiving krijgt.
# De schilden beginnen circa 0,15 m na de hoek, zie texturen/makkum/README.md.
STROOK_LINKS, STROOK_RECHTS = -9.32, -7.94
STROOK_Y, SPELING, STROOK_DU = 1.1468, .0015, .085


# Bij tegengestelde wanden kijkt de bezoeker in tegengestelde richting.
# Keer U om een tegelhart. Tweede kolom schilden blijft op dezelfde as.
# 12 hele herhalingen minus tweemaal de verschuiving in makkum.mjs.
KEER_U = 12 * 1.047 - 2 * 6.1062


def tegel(maat):
    d = json.loads((BRON / "tegel.json").read_text())
    if any(abs(a-b) > 1e-6 for a, b in zip(d["maat_m"], maat, strict=True)):
        raise ValueError("Maat van de Makkumer tegel wijkt af van de werktekening")
    return d


def webtegel(maat, doel):
    """Dezelfde twee kanalen als in Blender. De voegen liggen al op hun plek."""
    d = tegel(maat)
    for k in ("kleur", "nr"):
        d[k] = f"tegel_ruitjes_{k}.png"
        shutil.copyfile(BRON / f"{k}.png", Path(doel) / d[k])
    return dict(d, coord="gevel")


def materiaal(p):
    import bpy
    from . import materialen as m
    w = p.data["lambrisering"]
    d = tegel([8*p.data["tegels"]["ruit_m"]]*2)
    m.effen("tegellijst", (*w["lijst_rgb"], 1), w["lijst_ruw"])
    mat, k, bs = m._basis("ruitjes")
    mat.diffuse_color = (*d["gemiddeld"], 1)
    bs.inputs["Coat Weight"].default_value = .18
    f = k.math
    pos, xyz = m._gevelcoord(k)
    # Op F33161 loopt het verband opnieuw aan op de strook naast de raamnis.
    # De extra sprong in u is onafhankelijk van de breedte van de tegels.
    x, y = xyz.outputs[0], xyz.outputs[1]
    positie = f("LESS_THAN", f("ABSOLUTE", f("SUBTRACT", y, STROOK_Y)), SPELING)
    binnen = f("MULTIPLY", f("GREATER_THAN", x, STROOK_LINKS), f("LESS_THAN", x, STROOK_RECHTS))
    du = f("MULTIPLY", f("MULTIPLY", positie, binnen), STROOK_DU)
    # De houding van de leeuw en de vruchttak volgt de voorkant van de tegel.
    # Onder de ramen blijft de aanzet op hetzelfde raster als op de hoge velden.
    n = k.n("ShaderNodeNewGeometry").outputs["Normal"]
    nx, ny, _ = k.n("ShaderNodeSeparateXYZ", ins={0: n}).outputs
    keer = f("MAXIMUM", f("LESS_THAN", nx, -.5), f("GREATER_THAN", ny, .5))
    u0 = f("ADD", f("ADD", x, y), du)
    extra_u = f("ADD", du, f("MULTIPLY", keer, f("SUBTRACT", KEER_U, f("MULTIPLY", 2, u0))))
    extra = k.n("ShaderNodeCombineXYZ", ins={0: extra_u}).outputs[0]
    pos = k.n("ShaderNodeVectorMath", {"operation": "ADD"}, {0: pos, 1: extra}).outputs[0]
    # De V van de glTF-laag Detail is 1-z in meters. Dezelfde registratie in
    # Blender, dat de textuur vanaf de onderkant leest. De muur zelf blijft staan.
    verschoven = k.n("ShaderNodeVectorMath", {"operation": "ADD"}, {0: pos, 1: (0, -1, 0)}).outputs[0]
    uv = k.n("ShaderNodeVectorMath", {"operation": "SCALE"},
             {0: verschoven, "Scale": 1/d["maat_m"][0]}).outputs[0]

    def kaart(naam, ruimte):
        im = bpy.data.images.load(str(BRON / (naam + ".png")), check_existing=True)
        im.colorspace_settings.name = ruimte
        return k.n("ShaderNodeTexImage", {"image": im, "extension": "REPEAT"}, {"Vector": uv}).outputs[0]

    k.nt.links.new(kaart("kleur", "sRGB"), bs.inputs["Base Color"])
    r, g, ruw = k.n("ShaderNodeSeparateXYZ", ins={0: kaart("nr", "Non-Color")}).outputs
    k.nt.links.new(ruw, bs.inputs["Roughness"])
    # Draai de horizontale helling van het glazuur met de tekening mee.
    u, v = (f("SUBTRACT", f("MULTIPLY", q, 2), 1) for q in (r, g))
    u = f("MULTIPLY", u, f("SUBTRACT", 1., f("MULTIPLY", 2., keer)))
    dz = f("SQRT", f("MAXIMUM", 0, f("SUBTRACT", 1, f("ADD", f("MULTIPLY", u, u), f("MULTIPLY", v, v)))))
    helling = k.n("ShaderNodeCombineXYZ", ins={0: f("MULTIPLY", u, f("ABSOLUTE", ny)),
                 1: f("MULTIPLY", u, f("ABSOLUTE", nx)), 2: v}).outputs[0]
    vlak = k.n("ShaderNodeVectorMath", {"operation": "SCALE"}, {0: n, "Scale": dz}).outputs[0]
    k.nt.links.new(k.n("ShaderNodeVectorMath", {"operation": "ADD"}, {0: vlak, 1: helling}).outputs[0], bs.inputs["Normal"])


def lijst(B, st, a, b, laag, hoog, profiel, links=False, rechts=False, sprong=0):
    """Donkere afgeronde dekking. Het profiel loopt in verstek de nis in."""
    def punten(h, d):
        z = laag + h*(hoog-laag)
        x, y = a-d*links, b+d*rechts
        rij = [st.p(x, z, d), st.p(y, z, d)]
        if links:
            rij.insert(0, st.p(x, z, -sprong))
        if rechts:
            rij.append(st.p(y, z, -sprong))
        return rij

    vorige = None
    for h, d in profiel:
        rij = punten(h, d)
        if vorige:
            for i in range(len(rij)-1):
                B.vlak("tegellijst", [vorige[i], vorige[i+1], rij[i+1], rij[i]])
        vorige = rij


def lagen(p, plint, tegel, rand, uit=.03):
    """Jaag het verband door op de smalle muurstukken en naast het tochtportaal."""
    bies = p.data["lambrisering"]["bies_m"]
    boven = plint + bies + 8*p.data["tegels"]["ruit_m"]
    kop = plint - p.data["wandpijlers"]["plintkop_m"]
    return [(0, kop, "voet", uit), (kop, plint, "voet", uit+.015),
            (plint, plint+bies, "kalk", .008), (plint+bies, boven, "ruitjes", .008),
            (boven, boven+bies, "kalk", .008), (boven+bies, tegel-rand, "steen", .014),
            (tegel-rand, tegel, "tegellijst", .04)]
