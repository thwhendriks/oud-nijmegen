"""Draaiwerk, gebogen profielen en in steen gehouwen maskers van de hal."""
from math import cos, sin, pi
import bmesh
import bpy
from mathutils import Vector, Matrix
from . import geo, render


def vloeiend(reeks, n=4):
    """Catmull-Rom door de getekende steunpunten, ook voor de dikte."""
    uit = []
    p = [reeks[0]] + reeks + [reeks[-1]]
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for j in range(n):
            t = j/n
            uit.append(b+((c-a)+((2*a-5*b+4*c-d)+(3*(b-c)+d-a)*t)*t)*t*.5)
    return uit + [reeks[-1]]


def buis(B, mat, pad, r, n=8, breedte=1):
    """Doorlopend profiel met eventueel variabele straal en afgeplatte doorsnede."""
    ps = [Vector(q) for q in pad]
    if B.detail == 1:
        n = min(n, 5)
    elif isinstance(r, list) and len(pad) <= 10:
        ps, r = vloeiend(ps), vloeiend(r)
    vorig = None
    for i, p in enumerate(ps):
        t = (ps[min(i+1, len(ps)-1)]-ps[max(i-1, 0)]).normalized()
        if i == 0:
            a = t.orthogonal().normalized()
        else:
            a = (a-t*a.dot(t)).normalized()
        b = t.cross(a)
        straal = r[i] if isinstance(r, list) else r
        rand = [p+straal*(a*cos(j*2*pi/n)*breedte+b*sin(j*2*pi/n)) for j in range(n)]
        if vorig is None:
            B.vlak(mat, rand[::-1])
        else:
            for j in range(n):
                B.vlak(mat, [vorig[j-1], vorig[j], rand[j], rand[j-1]])
        vorig = rand
    B.vlak(mat, rand)


def polijst(me):
    """Las de losse vlakken. Behoud snijkanten aan plinten en dekplaten."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.00005)
    bm.normal_update()
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = e.is_manifold and e.calc_face_angle(2) < .72
    bm.to_mesh(me)
    bm.free()
    me.update()


def mof(B, lagen, n=16):
    """Gesloten vorm door ellipsen op elkaar: (x, y, z, halve maat x, halve maat y), van onder naar boven."""
    randen = [[(x+a*cos(i*2*pi/n), y+b*sin(i*2*pi/n), z) for i in range(n)] for x, y, z, a, b in lagen]
    huid(B, randen)


def huid(B, randen):
    """Gesloten huid over een reeks randen met evenveel punten."""
    B.vlak("snijwerk", randen[0][::-1])
    for q, r in zip(randen, randen[1:]):
        for i in range(len(q)):
            B.vlak("snijwerk", [q[i-1], q[i], r[i], r[i-1]])
    B.vlak("snijwerk", randen[-1])


def knop(B, x, y, z, rx, ry=None, rz=None, n=10):
    """Bol of ellipsoïde: een bloem, vrucht of parel in het snijwerk."""
    ry, rz, m = ry or rx, rz or rx, max(2, n//4)
    mof(B, [(x, y, z+rz*sin(t), max(.001, rx*cos(t)), max(.001, ry*cos(t)))
            for t in [i*pi/2/m for i in range(-m, m+1)]], n)


def krul(B, hart, u, r, breed, dik=.016, slagen=1.35, begin=pi, om=-1, aanloop=(), stap=14):
    """Voluut: een platte band die om hart oprolt, met een oog in het midden.

    u is de horizontale richting in het vlak van de krul, breed de maat van de band dwars daarop.
    De aanloop is de band die naar de krul toe komt; om = -1 rolt rechtsom.
    """
    hart, u, v = Vector(hart), Vector(u).normalized(), Vector((0, 0, 1))
    dwars = u.cross(v)
    n = round(slagen*stap)
    pad = [Vector(q) for q in aanloop]
    for i in range(n+1):
        a, w = begin+om*2*pi*slagen*i/n, r*(1-.72*i/n)
        pad.append(hart+u*w*cos(a)+v*w*sin(a))
    randen = []
    for i, p in enumerate(pad):
        t = (pad[min(i+1, len(pad)-1)]-pad[max(i-1, 0)]).normalized()
        d = dwars.cross(t).normalized()
        randen.append([p+dwars*breed*k/2+d*dik*m/2 for k, m in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    huid(B, randen)
    knop(B, *(hart+dwars*breed*.30), r*.30, n=8)


def leeuw(B, plaats):
    """Brullende leeuwenkop met manen, in meters. Snuit naar +Y, z = 0 bovenkant dekplaat (F65731, F65730)."""
    def streng(pad, dikte):
        buis(B, "snijwerk", [plaats(q) for q in pad], dikte, 8)

    def bol(x, y, z, rx, ry, rz):
        n = 12
        for q in range(1):
            randen = [[plaats((x+max(.001, cos(t))*rx*cos(j*2*pi/n), y+max(.001, cos(t))*ry*sin(j*2*pi/n), z+rz*sin(t)))
                       for j in range(n)] for t in [i*pi/8 for i in range(-4, 5)]]
            huid(B, randen)

    # Nek en borst: een S van de halsring naar de hoek van de plaat.
    streng([(0, .275, -.62), (0, .305, -.55), (0, .34, -.47), (0, .365, -.39), (0, .37, -.30), (0, .36, -.22)],
           [.045, .062, .08, .09, .085, .06])
    bol(0, .415, -.30, .068, .075, .062)                 # schedel
    for k in (-1, 1):
        bol(k*.024, .487, -.325, .03, .046, .027)        # snuit, twee helften
        bol(k*.05, .445, -.345, .026, .04, .032)         # wang
        bol(k*.068, .385, -.255, .02, .016, .026)        # oor
        streng([(k*.012, .487, -.272), (k*.04, .478, -.262), (k*.066, .445, -.28)], [.012, .016, .009])  # wenkbrauw
    bol(0, .525, -.312, .021, .017, .014)                # neus
    streng([(0, .43, -.262), (0, .475, -.268), (0, .52, -.298)], [.022, .021, .012])
    bol(0, .462, -.418, .034, .05, .017)                 # onderkaak
    bol(0, .497, -.408, .026, .015, .014)
    for k in (-1, 1):
        # Manen: lokken van het voorhoofd langs de wang naar de borst, met omgekrulde punten.
        for pad, d in (
                ([(.03, .43, -.235), (.065, .405, -.235), (.092, .375, -.275), (.10, .355, -.325), (.108, .365, -.345)], .021),
                ([(.07, .40, -.29), (.098, .375, -.34), (.10, .35, -.40), (.112, .355, -.43)], .023),
                ([(.066, .415, -.35), (.085, .385, -.41), (.082, .35, -.47), (.096, .35, -.50)], .023),
                ([(.045, .43, -.41), (.058, .39, -.47), (.055, .35, -.53), (.07, .345, -.555)], .022),
                ([(.018, .445, -.435), (.022, .41, -.49), (.02, .365, -.55), (.03, .35, -.585)], .021)):
            pad = [(k*x, y, z) for x, y, z in pad]
            streng(pad, [d*.8]+[d]*(len(pad)-2)+[d*.45])
        # Bladkrul boven de kop, onder de hoek van de plaat.
        streng([(k*.02, .36, -.24), (k*.03, .41, -.205), (k*.045, .465, -.185), (k*.06, .485, -.205), (k*.05, .47, -.22)],
               [.03, .028, .022, .017, .01])
    streng([(0, .36, -.23), (0, .43, -.20), (0, .50, -.182), (0, .52, -.20)], [.03, .03, .022, .01])


def kapiteel(zacht, strak):
    """Kapiteel zonder dekplaat, in meters. x dwars op de bogen, y langs de bogen, z = 0 bovenkant dekplaat.

    Vier leeuwenkoppen onder de hoeken van de plaat, aan de twee kanten van de muur een console met
    voluten onder het gestreepte zuiltje, en trossen over de halsring (F65730, F65731, F65729).
    """
    # Kelk van de halsring (0,62 onder de plaat) tot de plaat.
    mof(strak, [(0, 0, -.62, .25, .25), (0, 0, -.50, .262, .265), (0, 0, -.36, .29, .30),
                (0, 0, -.24, .325, .345), (0, 0, -.15, .345, .385)], 20)
    for sx in (-1, 1):
        for sy in (-1, 1):
            c, t = sx*cos(.86), sy*sin(.86)
            leeuw(zacht, lambda q: Vector((c*q[1]-t*q[0], t*q[1]+c*q[0], q[2])))
    for s in (-1, 1):
        # Trommel onder de uitbouw van de plaat.
        mof(strak, [(s*.37, 0, -.262, .15, .15), (s*.37, 0, -.25, .185, .185), (s*.37, 0, -.225, .198, .198),
                    (s*.37, 0, -.15, .20, .20)], 20)
        # Console: loopt van de trommel taps toe naar de halsring en krult er als een tong overheen.
        randen = []
        for z, uit, half, hol in ((-.225, .548, .172, .012), (-.262, .54, .165, .014), (-.31, .505, .15, .014),
                                  (-.37, .452, .132, .012), (-.44, .395, .115, .008), (-.51, .352, .102, .002),
                                  (-.575, .328, .095, -.004), (-.615, .322, .094, -.008), (-.655, .33, .095, -.008),
                                  (-.69, .325, .096, -.008), (-.715, .30, .094, 0)):
            b = min(.04, half*.32)
            rand = [(.20, -half), (uit, -half), (uit+.012, -half+.008), (uit+.012, -half+b-.008), (uit-hol, -half+b),
                    (uit-hol-.004, -half*.33), (uit-hol+.008, 0)]
            rand += [(x, -y) for x, y in rand[-2::-1]]
            randen.append([(s*x, s*y, z) for x, y in rand])
        huid(strak, randen[::-1])
        for k in (-1, 1):
            # De randbanden krullen boven naar buiten, en onder de ring nog een keer klein.
            krul(strak, (s*.50, k*.205, -.29), (-s*.55, k*.83, 0), .055, .055, .017, 1.4, pi, -1,
                 [(s*.40, k*.115, -.43), (s*.455, k*.128, -.365), (s*.505, k*.14, -.32)])
            krul(strak, (s*.312, k*.122, -.685), (-s*.3, k, 0), .03, .045, .013, 1.2, pi, 1,
                 [(s*.327, k*.09, -.63)], 10)
        for i in range(5):
            z = -.262-.034*i
            knop(strak, s*(.545-.030*i-.0035*i*i), 0, z, .012, .013-.0012*i, .012, 8)
        # Korte tros onder de tong: drie lagen vruchten en een punt.
        for z, r, m in ((-.745, .034, 3), (-.795, .036, 3), (-.84, .029, 2), (-.875, .024, 1), (-.90, .014, 1)):
            for i in range(m):
                y = (i-(m-1)/2)*r*1.45
                knop(zacht, s*(.282-abs(y)*.25), y, z-abs(y)*.18, r*.95)
        # Onder de bogen een blad boven de ring en een lange rank eronder.
        for k in (-1, 0, 1):
            buis(zacht, "snijwerk", [(k*.025, s*.27, -.60), (k*.06, s*.30, -.50), (k*.10, s*.345, -.41),
                                     (k*.125, s*.40, -.375), (k*.13, s*.41, -.40)], [.028, .034, .03, .02, .01], 8)
        for pad, d in (
                ([(0, .285, -.57), (0, .335, -.60), (.01, .33, -.655), (.03, .295, -.72)], [.045, .042, .036, .02]),
                ([(-.035, .29, -.66), (-.05, .285, -.71), (-.03, .285, -.755)], [.022, .026, .012]),
                ([(.03, .29, -.71), (.0, .287, -.765), (-.035, .287, -.81), (-.035, .287, -.86), (.005, .287, -.885),
                  (.035, .287, -.86), (.02, .287, -.83)], [.026, .03, .028, .026, .024, .02, .01]),
                ([(0, .283, -.88), (.02, .28, -.94), (.0, .277, -1.01), (-.018, .274, -1.07), (-.005, .268, -1.15)],
                 [.022, .028, .026, .024, .008])):
            buis(zacht, "snijwerk", [(x, s*y, z) for x, y, z in pad], d, 8)
        for x, z, r in ((.055, -.665, .026), (.058, -.77, .024), (-.045, -.93, .022), (.045, -.99, .021), (-.042, -1.035, .02),
                        (.022, -1.085, .018)):
            knop(zacht, x, s*.277, z, r)


def sluitsteen(zacht, strak):
    """Kussenvormige sluitsteen met een masker. x uit het muurvlak, y langs, z = 0 onder de lijst (F65731, F65729)."""
    randen = []
    for z, half, uit, bol in ((-.70, .25, .0, .01), (-.685, .262, .028, .012), (-.63, .272, .05, .018), (-.57, .272, .07, .025),
                              (-.45, .272, .10, .035), (-.30, .28, .135, .04), (-.17, .29, .165, .04), (-.115, .298, .18, .035),
                              (-.105, .315, .22, .03), (-.075, .325, .245, .03), (-.04, .325, .25, .03), (-.012, .315, .235, .03),
                              (0, .295, .205, .03)):
        rol = z > -.11
        b = .035
        rand = [(-.06, -half), (uit+.012, -half), (uit+.022, -half+.01), (uit+.022, -half+b-.006),
                (uit+(.02 if rol else 0), -half+b)]
        rand += [(uit+(.02 if rol else 0)+bol*(1-(i/3)**2), (half-b)*i/3) for i in (-2, -1, 0, 1, 2)]
        rand += [(x, -y) for x, y in rand[4::-1]]
        randen.append([(x, y, z) for x, y in rand])
    huid(strak, randen)
    for k in (-1, 1):
        krul(strak, (.225, k*.262, -.135), (0, k, 0), .036, .05, .012, 1.3, 0, 1, (), 12)
        # Onderaan zwaait de rand naar buiten over de kraal.
        krul(strak, (.075, k*.30, -.615), (0, k, 0), .034, .07, .013, 1.25, pi, 1,
             [(.115, k*.262, -.50), (.095, k*.264, -.56)], 12)
        # Ranken naast het masker.
        krul(strak, (.20, k*.165, -.205), (.12, k, 0), .046, .04, .014, 1.35, -pi*.6, 1,
             [(.185, k*.07, -.30), (.195, k*.11, -.265)], 12)
        krul(strak, (.165, k*.175, -.385), (.12, k, 0), .056, .045, .015, 1.4, pi*.6, -1,
             [(.17, k*.07, -.36), (.175, k*.115, -.335)], 12)

    def streng(pad, dikte):
        buis(zacht, "snijwerk", pad, dikte, 8)

    # Masker: smal gezicht, zware wenkbrauwen, open mond onder een snor.
    knop(zacht, .155, 0, -.30, .065, .075, .10, 12)
    streng([(.205, 0, -.225), (.23, 0, -.27), (.245, 0, -.32)], [.016, .018, .022])
    knop(zacht, .17, 0, -.425, .045, .042, .026)
    for k in (-1, 1):
        streng([(.215, k*.008, -.235), (.215, k*.04, -.222), (.185, k*.078, -.245)], [.014, .017, .01])
        knop(zacht, .19, k*.045, -.315, .028, .024, .024)
        streng([(.232, k*.01, -.345), (.222, k*.045, -.36), (.195, k*.085, -.35), (.19, k*.10, -.325)], [.012, .018, .015, .008])
        # Bladwaaier onder de kin, over de kraal heen.
        for y0, y1, z1, d in ((.02, .035, -.655, .03), (.045, .11, -.645, .032), (.06, .18, -.60, .03), (.07, .225, -.53, .026)):
            streng([(.165, k*y0, -.44), (.15, k*(y0+(y1-y0)*.5), -.44+(z1+.44)*.5), (.118, k*y1, z1+.02), (.122, k*(y1+.01), z1)],
                   [d*.8, d, d*.8, d*.4])
        streng([(.19, k*.02, -.215), (.215, k*.045, -.165), (.235, k*.085, -.13), (.23, k*.105, -.145)], [.02, .026, .02, .01])
    streng([(.20, 0, -.215), (.228, 0, -.165), (.255, 0, -.115), (.262, 0, -.085)], [.02, .03, .028, .012])


def kapiteeltje(zacht, strak):
    """Klein kapiteel van een gestreept zuiltje. x uit de muur (0 = hart zuiltje), y langs, z = 0 bovenkant.

    In drieën: een bladkelk op het zuiltje en aan elke kant een krul onder de dunnere ribben (F65729, F65731).
    """
    randen = []
    n = 24
    for z, r, blad in ((-.47, .106, 0), (-.462, .126, 0), (-.438, .126, 0), (-.43, .108, 0), (-.36, .112, .05), (-.27, .128, .10),
                       (-.21, .148, .14), (-.195, .135, .06), (-.13, .165, .10), (-.065, .20, .12), (-.045, .20, .04)):
        randen.append([(r*(1+blad*cos(6*i*2*pi/n))*cos(i*2*pi/n), r*(1+blad*cos(6*i*2*pi/n))*sin(i*2*pi/n), z)
                       for i in range(n)])
    huid(strak, randen)

    def blok(x0, x1, y0, y1, z0, z1):
        huid(strak, [[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)] for z in (z0, z1)])

    blok(-.12, .195, -.17, .17, -.045, 0)
    for k in (-1, 1):
        y0, y1 = sorted((k*.15, k*.365))
        blok(-.12, .115, y0, y1, -.05, -.004)
        mof(strak, [(-.02, k*.10, -.36, .05, .02), (-.02, k*.17, -.25, .075, .07), (-.02, k*.235, -.14, .09, .10),
                    (-.02, k*.25, -.045, .095, .105)], 10)
        krul(strak, (0, k*.275, -.125), (0, k, 0), .072, .19, .02, 1.35, -pi*.62, 1,
             [(0, k*.12, -.36), (0, k*.16, -.275), (0, k*.205, -.215)])


def gebeeld(naam, vorm, korrel, driehoeken, betrouwbaarheid, klei):
    """Eén licht gaas per soort.

    De lobben van het zachte snijwerk worden tot één steenmassa verenigd en teruggebracht tot het
    gevraagde aantal driehoeken. Het strakke werk (lijsten, consoles, voluten) houdt zijn randen.
    """
    zacht, strak = geo.Bouwer().kies(naam), geo.Bouwer().kies(naam+"_strak")
    vorm(zacht, strak)
    delen = []
    if zacht.v:
        ob = render.maak_objecten(zacht, {naam: betrouwbaarheid}, klei)[naam]
        me = ob.data
        polijst(me)
        bpy.context.view_layer.objects.active = ob
        me.remesh_voxel_size = korrel
        bpy.ops.object.voxel_remesh()
        for soort in ("SMOOTH", "DECIMATE"):
            mod = ob.modifiers.new(soort, soort)
            if soort == "SMOOTH":
                mod.iterations, mod.factor = 1, .5
            else:
                mod.ratio = min(1, driehoeken/max(1, sum(len(f.vertices)-2 for f in me.polygons)))
            bpy.ops.object.modifier_apply(modifier=mod.name)
        for f in me.polygons:
            f.use_smooth = True
        delen.append(ob)
    ob = render.maak_objecten(strak, {naam+"_strak": betrouwbaarheid}, klei)[naam+"_strak"]
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.00005)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(ob.data)
    bm.free()
    polijst(ob.data)
    delen.append(ob)
    if len(delen) > 1:
        bpy.ops.object.select_all(action="DESELECT")
        for ob in delen:
            ob.select_set(True)
        bpy.context.view_layer.objects.active = delen[0]
        bpy.ops.object.join()
    delen[0].name = delen[0].data.name = naam
    return delen[0]


def beeldhouwwerk(binnen, p, klei):
    """Snij één origineel per soort. De afdrukken delen hun mesh, ook in de GLB."""
    g, w = p.data["bogen"], p.data["zuilen"]
    zuilen = [p.d+w["responds_voor_m"], p.voor, p.na, p.achter-w["responds_achter_m"]]
    half = g["dikte_m"]/2
    plaatsen = {"kapiteel": [(x, y, p.kapiteel, 0) for x in p.assen for y in zuilen], "sluitsteen": [], "kapiteeltje": []}
    for x in p.assen:
        midden = -1 if x > 0 else 1
        for s in (-1, 1):
            hoek = 0 if s > 0 else pi
            plaatsen["sluitsteen"].append((x+s*half, p.hart, p.z+g["sluitsteen_m"][1], hoek))
            top = p.z+g["kapiteeltje_m"][1 if s == midden else 0][1]
            for y in zuilen+([p.hart] if s == midden else []):
                plaatsen["kapiteeltje"].append((x+s*g["zuiltje_hart_m"], y, top, hoek))
    # driehoeken = alleen het zachte snijwerk; het strakke werk komt erbij.
    for naam, vorm, korrel, driehoeken, bron in (("kapiteel", kapiteel, .006, 4000, "masker"),
                                                 ("sluitsteen", sluitsteen, .0055, 1500, "masker"),
                                                 ("kapiteeltje", kapiteeltje, .008, 0, "voluut")):
        ob = gebeeld(naam, vorm, korrel, driehoeken, p.data[bron]["betrouwbaarheid"], klei)
        for i, (x, y, z, a) in enumerate(plaatsen[naam]):
            k = ob if not i else ob.copy()
            if i:
                bpy.context.scene.collection.objects.link(k)
            k.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z')
            binnen[k.name] = k


class Steenlaag(list):
    """Vlak met voegcoördinaten, ook na een ongeknipte kopie in een doorsnede."""


def metsel(B, pad, r, materialen, n):
    """Rol het verband rond een rechte of gebogen pijler, met hele stenen rondom."""
    if B.detail == 1:
        n = min(n, 12)
    ps = [Vector(q) for q in pad]
    a = (ps[-1]-ps[0]).cross(geo.Z).normalized()
    if not a.length:
        a = Vector((1, 0, 0))
    lengte = 0
    omtrek = max(3, round(2*pi*r/.184))/4
    for i, p in enumerate(ps):
        t = (ps[min(i+1, len(ps)-1)]-ps[max(i-1, 0)]).normalized()
        b = t.cross(a)
        rand = [p+r*(a*cos(j*2*pi/n)+b*sin(j*2*pi/n)) for j in range(n)]
        if i == 0:
            B.vlak("steen", rand[::-1])
        if i:
            eind = lengte+(p-ps[i-1]).length
            for j in range(n):
                k = (j+1)%n
                vlak = Steenlaag([vorig[j], vorig[k], rand[k], rand[j]])
                u, v = omtrek*j/n, omtrek*(j+1)/n
                vlak.uv = [(u, lengte/.536), (v, lengte/.536), (v, eind/.536), (u, eind/.536)]
                B.v.append((materialen[i-1], vlak))
            lengte = eind
        vorig = rand
    B.vlak("steen", rand)


def bekleed(me, vlakken):
    """Lokale meters per band of per raam. Koppel vóór het lassen van hoekpunten."""
    hout = ("lijst", "kap", "eiken", "eiken_bureau")
    if any(mat in hout for mat, pts in vlakken):
        slijtrand = me.attributes.new("Slijtrand", 'FLOAT_VECTOR', 'CORNER')
        for f, (mat, pts) in zip(me.polygons, vlakken):
            if mat in hout and hasattr(pts, "slijt"):
                for i, plek in zip(f.loop_indices, pts.slijt):
                    slijtrand.data[i].vector = (*plek, 0)
            elif mat in hout and len(pts) == 4:
                w, h = (pts[1]-pts[0]).length/2, (pts[3]-pts[0]).length/2
                for i, (a, b) in zip(f.loop_indices, [(-w,-h),(w,-h),(w,h),(-w,h)]):
                    slijtrand.data[i].vector = (a/w if w else 0, b/h if h else 0, 0)
    if not any(mat in ("matglas", "rib") for mat, pts in vlakken):
        return
    laag = me.uv_layers.new(name="Verband", do_init=False)
    for f, (mat, pts) in zip(me.polygons, vlakken):
        if mat == "matglas":
            us = [q.x+q.y for q in pts]
            u, z = min(us), min(q.z for q in pts)
            b = max(us)-u
            uv = [((a-u)*5/b, (q.z-z)/.9) for a, q in zip(us, pts)]
        elif mat == "rib" and hasattr(pts, "uv"):
            uv = pts.uv
        else:
            continue
        for i, paar in zip(f.loop_indices, uv):
            laag.data[i].uv = paar
