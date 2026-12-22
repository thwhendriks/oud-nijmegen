"""B1.7.5 Kuif: gesneden eiken palmetten op de kroonplank, groot en klein om en om, met een gevouwen hoekstuk.

Er zijn drie soorten, elk één keer gesneden en daarna herhaald (F65730, F65731). Vormen staan in meters:
u opzij vanaf het hart, w omhoog vanaf de kroonplank, d naar de hal toe. Bron per maat in B1.7.5_kuif.md.
"""
from math import pi
import bpy
from mathutils import Matrix, Vector
from .. import geo
from ..interieur_detail import buis, vloeiend
from .kap import Kap, kroonlijn, ribben, zijribben
from .kast import HOUT, strook

VOETPLANK, DIK = .045, .036                 # doorlopende voet tussen de palmetten
STEEK = .026                                # afstand tussen de kartels van een blad
# Driehoeken per stuk: in de render en in de kijker.
FIJN = {"groot": 2900, "klein": 2000, "hoek": 2900}
LICHT = {"groot": 320, "klein": 220, "hoek": 560}

# Halve silhouetten van het achterblad (u, w), van de voet naar boven.
GROOT = [(.182, 0), (.182, .072), (.150, .080), (.112, .100), (.088, .130), (.080, .155), (.110, .180), (.146, .196), (.152, .236),
         (.108, .264), (.102, .308), (.064, .332), (.046, .364), (0, .374)]
KLEIN = [(.140, 0), (.140, .056), (.114, .064), (.114, .118), (.082, .146), (.066, .178), (.034, .194), (.022, .222), (0, .226)]
HOEK = [(.225, 0), (.225, .078), (.180, .088), (.140, .115), (.116, .155), (.110, .200), (.128, .230), (.172, .248), (.176, .280),
        (.146, .312), (.176, .345), (.176, .398), (.120, .432), (.066, .446), (.048, .478), (0, .500)]

SMAL = {"groot": .96, "klein": .92, "hoek": 1}

# Bladeren: steunpunten (u, w, d) en de straal erbij. Elk blad staat ook gespiegeld.
BLADEREN = {
    "groot": [
        ([(.030, .100, .010), (.052, .170, .018), (.090, .228, .026), (.137, .238, .030), (.163, .206, .030), (.150, .174, .026), (.122, .184, .024)],
         [.013, .019, .026, .026, .023, .018, .013]),
        ([(.022, .200, .012), (.038, .268, .020), (.070, .315, .028), (.100, .312, .032), (.108, .284, .030), (.090, .272, .026)],
         [.012, .018, .022, .020, .016, .011]),
        ([(.010, .270, .014), (.020, .325, .022), (.043, .354, .030), (.062, .342, .034), (.056, .322, .030)], [.012, .016, .017, .014, .009]),
        ([(.020, .040, .020), (.022, .130, .024), (.030, .220, .026), (.048, .270, .028)], [.008, .008, .007, .005]),
        ([(.168, .064, .012), (.118, .084, .016), (.086, .120, .018), (.070, .165, .018)], [.009, .010, .010, .007]),
    ],
    "klein": [
        ([(.022, .060, .010), (.048, .112, .018), (.088, .136, .026), (.124, .118, .030), (.128, .084, .028), (.104, .070, .026), (.092, .092, .026)],
         [.012, .018, .022, .022, .019, .015, .012]),
        ([(.012, .110, .012), (.026, .160, .020), (.052, .181, .028), (.072, .164, .030), (.062, .146, .028)], [.012, .017, .018, .015, .010]),
        ([(.012, .030, .020), (.014, .090, .024), (.022, .140, .026)], [.007, .007, .005]),
    ],
    "hoek": [
        ([(.050, .180, .012), (.082, .252, .020), (.130, .288, .028), (.176, .280, .032), (.190, .250, .030), (.166, .238, .026)],
         [.014, .020, .025, .022, .018, .013]),
        ([(.028, .290, .014), (.052, .368, .022), (.098, .418, .032), (.152, .412, .038), (.182, .368, .036), (.166, .328, .032), (.132, .336, .030)],
         [.016, .024, .032, .032, .028, .022, .016]),
        ([(.012, .390, .016), (.026, .446, .024), (.050, .462, .030), (.064, .440, .030)], [.014, .019, .018, .012]),
        ([(.212, .070, .014), (.158, .096, .018), (.124, .140, .020), (.112, .196, .020), (.124, .232, .020)], [.010, .012, .012, .010, .007]),
        ([(.034, .050, .018), (.040, .160, .022), (.034, .260, .024)], [.010, .010, .008]),
    ],
}
# Het hart: een nerf met een voorover krullend topblad.
HART = {
    "groot": ([(0, .032, .016), (0, .120, .024), (0, .250, .022), (0, .340, .020), (0, .368, .034), (0, .350, .048)], [.013, .010, .012, .020, .017, .010]),
    "klein": ([(0, .032, .016), (0, .100, .022), (0, .180, .018), (0, .212, .022), (0, .216, .040), (0, .196, .048)], [.012, .010, .018, .021, .017, .010]),
    "hoek": ([(0, .010, 0), (0, .120, 0), (0, .240, 0), (0, .330, 0), (0, .420, 0), (0, .490, 0), (0, .518, 0)], [.024, .018, .024, .018, .026, .031, .021]),
}


def bouw(B, h):
    y, x, z, _ = kroonlijn(h)
    d, top = DIK/2, z+VOETPLANK
    B.doos(HOUT, -x-d, y-d, z-.002, x+d, y+d, top)
    for s in (-1, 1):
        a, b = sorted((s*x-d, s*x+d))
        B.doos(HOUT, a, y+d, z-.002, b, einde(h), top)
    if B.detail == 1:
        # Kijker: lichte kopieën in het bureau zelf. Losse instanties kosten daar elk een eigen textuur.
        for soort, plaatsen in plan(h).items():
            me = snij(soort, LICHT[soort])
            for M in plaatsen:
                for f in me.polygons:
                    strook(B, HOUT, [M @ me.vertices[i].co for i in f.vertices], ((0, 0),)*len(f.vertices))
            bpy.data.meshes.remove(me)


def snijwerk(binnen, h, betrouwbaarheid, klei=False):
    """Render en GLB: per soort één gaas, de rest zijn instanties."""
    for soort, plaatsen in plan(h).items():
        me = snij(soort, FIJN[soort])
        me.materials.append(bpy.data.materials["klei" if klei else HOUT])
        for M in plaatsen:
            ob = bpy.data.objects.new("kuif_"+soort, me)
            ob["betrouwbaarheid"] = betrouwbaarheid
            bpy.context.scene.collection.objects.link(ob)
            ob.matrix_world = M
            binnen[ob.name] = ob


def einde(h):
    """De kuif loopt tot de respond."""
    return h.zij[1]+.06


def plan(h):
    """Plaats van elk stuk: op elke rib één, op het front groot-klein-klein, op de zijkant om en om."""
    y, x, z, _ = kroonlijn(h)
    uit = {"groot": [], "klein": [], "hoek": []}

    def zet(soort, a, b, hoek):
        uit[soort].append(Matrix.Translation((a, b, z)) @ Matrix.Rotation(hoek, 4, "Z"))
    for k, a in enumerate(ribben(h)):
        zet("klein" if k % 3 else "groot", a, y, 0)
    for k, b in enumerate(b for b in zijribben(Kap(h)) if b < einde(h)-.1):
        for s in (-1, 1):
            zet("klein" if k % 2 else "groot", s*x, b, s*pi/2)
    zet("hoek", x, y, 0)
    zet("hoek", -x, y, -pi/2)
    return uit


def snij(soort, driehoeken):
    """Voeg achterblad en bladeren samen tot één massa en breng die terug tot het gevraagde aantal driehoeken."""
    B = geo.Bouwer().kies("mal")
    if soort == "hoek":
        # Twee helften haaks op elkaar: langs het front (-x) en langs de zijkant (+y).
        helft(B, soort, HOEK, lambda u, w, d: Vector((-u, -d, w)))
        helft(B, soort, HOEK, lambda u, w, d: Vector((d, u, w)))
    else:
        for s in (-1, 1):
            helft(B, soort, GROOT if soort == "groot" else KLEIN, lambda u, w, d: Vector((s*u, -d, w)))
    pad, r = HART[soort]
    buis(B, HOUT, [Vector((u, -d, w)) for u, w, d in vloeiend([Vector(q) for q in pad])], vloeiend(r), 10)
    hoeken = [q for _, pts in B.v for q in pts]
    tel, vlakken = 0, []
    for _, pts in B.v:
        vlakken.append(range(tel, tel+len(pts)))
        tel += len(pts)
    me = bpy.data.meshes.new("kuif_"+soort)
    me.from_pydata(hoeken, [], [list(v) for v in vlakken])
    ob = bpy.data.objects.new(me.name, me)
    bpy.context.scene.collection.objects.link(ob)
    bpy.context.view_layer.objects.active = ob
    me.remesh_voxel_size = .0036
    bpy.ops.object.voxel_remesh()
    for naam, waarden in (("SMOOTH", {"iterations": 3, "factor": .6}), ("DECIMATE", {})):
        mod = ob.modifiers.new(naam, naam)
        for k, v in waarden.items():
            setattr(mod, k, v)
        if naam == "DECIMATE":
            mod.ratio = min(1, driehoeken/sum(len(f.vertices)-2 for f in me.polygons))
        bpy.ops.object.modifier_apply(modifier=mod.name)
    me = ob.data
    for f in me.polygons:
        f.use_smooth = True
    bpy.data.objects.remove(ob, do_unlink=True)
    return me


def helft(B, soort, omtrek, plek):
    voor, achter = [[plek(u, w, d) for u, w in omtrek] for d in (.014, -.014)]
    voor, achter = voor+[plek(0, 0, .014)], achter+[plek(0, 0, -.014)]
    B.vlak(HOUT, voor)
    B.vlak(HOUT, achter[::-1])
    for i in range(len(voor)):
        B.vlak(HOUT, [voor[i-1], voor[i], achter[i], achter[i-1]])
    for pad, r in BLADEREN[soort]:
        pad, r = vloeiend([Vector((u*SMAL[soort], w, d)) for u, w, d in pad]), vloeiend(r)
        buis(B, HOUT, [plek(*q) for q in pad], r, 10)
        if max(r) > .0125:                      # een nerf blijft glad, een blad krijgt kartels
            kartels(B, pad, r, plek)


def kartels(B, pad, r, plek):
    """Lobben langs de bolle kant van een blad, zoals bij acanthus."""
    weg = STEEK
    for a, b, straal in zip(pad[2:], pad[3:-3], r[2:]):
        t = b-a
        weg += t.length
        if weg < STEEK:
            continue
        weg = 0
        t.normalize()
        uit = Vector((-t.y, t.x, 0))            # de bladeren krullen naar buiten om: links van de looprichting is bol
        top = a+uit*(straal+.002)+t*.004+Vector((0, 0, .004))
        buis(B, HOUT, [plek(*a), plek(*(a+uit*straal*.8+Vector((0, 0, .006)))), plek(*top)], [straal*.5, .0095, .0085], 8)
