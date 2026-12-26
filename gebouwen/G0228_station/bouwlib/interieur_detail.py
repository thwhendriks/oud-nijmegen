"""Draaiwerk, gebogen profielen en in steen gehouwen maskers van de hal."""
from math import cos, pi, radians, sin
from random import Random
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
    """Dier onder de boog, in meters. Snuit naar +Y, z = 0 bovenkant dekplaat (F65731, F65730).

    Een brede gladde nek ligt om de kelk, buigt bovenaan naar buiten en hangt als kop met open bek over.
    Een losse onderkaak, krulhaar op het voorhoofd, een ringvormig oor en een geschulpte rand langs de nek.
    """
    def om(x, y, w=1):
        """Leg een punt om de ronde kelk."""
        return y-w*(.30-(.30**2-min(abs(x), .27)**2)**.5)

    def streng(pad, dikte, w=1, n=8):
        buis(B, "snijwerk", [plaats((x, om(x, y, w), z)) for x, y, z in pad], dikte, n)

    def bol(x, y, z, rx, ry, rz, w=1):
        n, y = 12, om(x, y, w)
        huid(B, [[plaats((x+max(.001, cos(t))*rx*cos(j*2*pi/n), y+max(.001, cos(t))*ry*sin(j*2*pi/n), z+rz*sin(t)))
                  for j in range(n)] for t in [i*pi/8 for i in range(-4, 5)]])

    def romp(lagen, n=24):
        """Brede, platte vorm langs een lijn in het vlak x = 0. lagen: (y, z, halve breedte, halve dikte, kromming)."""
        randen = []
        for i, (y, z, b, d, w) in enumerate(lagen):
            (y0, z0), (y1, z1) = lagen[max(i-1, 0)][:2], lagen[min(i+1, len(lagen)-1)][:2]
            lang = ((y1-y0)**2+(z1-z0)**2)**.5
            ny, nz = -(z1-z0)/lang, (y1-y0)/lang
            rand = []
            for q in [k*2*pi/n for k in range(n)]:
                a, c = (abs(v)**.75*(1 if v > 0 else -1) for v in (cos(q), sin(q)))
                rand.append(plaats((b*a, om(b*a, y+d*c*ny, w), z+d*c*nz)))
            randen.append(rand)
        huid(B, randen)

    # Nek en kop in een doorgaande boog, de snuit hangt over de bek.
    romp([(.240, -.60, .190, .032, 1), (.246, -.575, .212, .046, 1), (.248, -.52, .212, .052, 1), (.248, -.45, .204, .055, 1),
          (.252, -.38, .190, .062, .9), (.270, -.325, .164, .066, .7), (.305, -.292, .135, .060, .5), (.340, -.302, .115, .055, .4),
          (.363, -.340, .096, .047, .3), (.372, -.39, .080, .038, .2), (.372, -.435, .062, .026, .2), (.367, -.460, .042, .012, .2)])
    romp([(.250, -.505, .085, .030, .3), (.285, -.528, .078, .026, .2), (.315, -.548, .064, .020, .2), (.338, -.556, .048, .015, .1),
          (.350, -.547, .030, .009, .1)])
    bol(0, .398, -.405, .038, .020, .027, 0)             # neus
    for k in (-1, 1):
        # Mondhoek: van de bovenlip rond de bek naar de onderkaak.
        streng([(k*.055, .368, -.44), (k*.080, .328, -.418), (k*.092, .292, -.44), (k*.088, .274, -.485), (k*.070, .294, -.53)],
               [.013, .021, .023, .021, .014], .2)
        streng([(k*.014, .386, -.325), (k*.052, .384, -.298), (k*.094, .352, -.288), (k*.118, .312, -.312)], [.016, .024, .022, .012], .3)
        bol(k*.056, .390, -.345, .018, .013, .013, .2)   # oog
        # Oor: een ring achter het voorhoofd.
        streng([(k*(.150+.012*sin(q)), .285+.036*cos(q), -.248+.036*sin(q)) for q in [i*2*pi/14 for i in range(15)]], .016, 0)
        # Geschulpte rand langs de nek, tegen de console, en een krul op de flank.
        for i in range(8):
            q = i/7
            bol(k*(.212-.026*q), .272+.012*q, -.580+.250*q, .022, .034, .021)
        streng([(k*.108, .290, -.565), (k*.138, .291, -.545), (k*.146, .292, -.505), (k*.122, .293, -.482), (k*.103, .293, -.50),
                (k*.114, .293, -.52)], [.013, .016, .016, .014, .012, .009])
        streng([(k*.150, .285, -.46), (k*.158, .29, -.42), (k*.140, .30, -.39)], [.010, .015, .008])
    # Krulhaar op het voorhoofd, tegen de onderkant van de plaat.
    for x, y, z in ((-.105, .325, -.232), (-.056, .365, -.222), (0, .380, -.218), (.056, .365, -.222), (.105, .325, -.232),
                    (-.082, .300, -.200), (-.028, .325, -.192), (.030, .327, -.194), (.084, .300, -.200)):
        streng([(x*.92, y-.040, z-.045), (x, y, z-.002), (x*1.06, y+.032, z-.012), (x*1.04, y+.034, z-.042), (x, y+.014, z-.04)],
               [.026, .029, .023, .016, .009], 0)


def kapiteel(zacht, strak):
    """Kapiteel zonder dekplaat, in meters. x dwars op de bogen, y langs de bogen, z = 0 bovenkant dekplaat.

    Twee dieren, elk onder een boog, en daartussen aan de twee kanten van de muur een console met voluten
    onder het gestreepte zuiltje. Trossen en ranken hangen over de halsring (F65730, F65731, F65729).
    Op F65731 staat bij de schuin geziene zuil links van de console maar een kop, in profiel. Nagerekend met de
    camera wijken twee dieren langs de bogen hooguit 6 px af (ca. 3 cm), vier koppen op de hoeken 15 px (ca. 7 cm).
    """
    # Slanke kelk van de halsring tot de plaat, met een blok onder de plaat (F65731).
    mof(strak, [(0, 0, -.62, .25, .25), (0, 0, -.50, .25, .25), (0, 0, -.36, .252, .252), (0, 0, -.15, .262, .262)], 24)
    huid(strak, [[(-.25, -k, z), (.25, -k, z), (.25, k, z), (-.25, k, z)] for z, k in ((-.222, .325), (-.205, .345), (-.15, .345))])
    for s in (-1, 1):
        leeuw(zacht, lambda q: Vector((-s*q[0], s*q[1], q[2])))
    for s in (-1, 1):
        # Trommel onder de uitbouw van de plaat.
        mof(strak, [(s*.37, 0, -.262, .15, .15), (s*.37, 0, -.25, .185, .185), (s*.37, 0, -.225, .198, .198),
                    (s*.37, 0, -.15, .20, .20)], 20)
        # Console: loopt van de trommel taps toe naar de halsring en krult er als een tong overheen.
        randen = []
        for z, uit, half, b, hol in ((-.215, .556, .178, .058, .022), (-.255, .55, .172, .06, .026), (-.30, .522, .152, .06, .026),
                                     (-.35, .478, .126, .056, .024), (-.40, .43, .104, .05, .018), (-.45, .388, .094, .044, .008),
                                     (-.51, .355, .092, .036, -.004), (-.575, .335, .096, .03, -.010), (-.615, .33, .10, .03, -.012),
                                     (-.655, .338, .10, .03, -.012), (-.69, .332, .098, .03, -.010), (-.715, .30, .095, .03, 0)):
            m = half-b
            rand = [(.20, -half), (uit-.012, -half), (uit+.010, -half+b*.28), (uit+.010, -half+b*.72), (uit-.006, -m),
                    (uit-hol, -m*.92), (uit-hol-(.006 if hol < 0 else 0), -m*.45), (uit-hol+(.006 if hol < 0 else 0), 0)]
            rand += [(x, -y) for x, y in rand[-2::-1]]
            randen.append([(s*x, s*y, z) for x, y in rand])
        huid(strak, randen[::-1])
        for k in (-1, 1):
            # De randbanden krullen boven naar buiten, en onder de ring nog een keer klein.
            krul(strak, (s*.515, k*.212, -.285), (-s*.55, k*.83, 0), .062, .062, .019, 1.45, pi, -1,
                 [(s*.42, k*.088, -.42), (s*.47, k*.11, -.36), (s*.52, k*.138, -.315)])
            krul(strak, (s*.312, k*.122, -.685), (-s*.3, k, 0), .03, .045, .013, 1.2, pi, 1,
                 [(s*.327, k*.09, -.63)], 10)
        for i, (x, z) in enumerate(((.532, -.245), (.522, -.28), (.50, -.312), (.473, -.342), (.444, -.37))):
            knop(strak, s*x, 0, z, .014, .017-.002*i, .013, 8)
        # Korte tros onder de tong: drie lagen vruchten en een punt.
        for z, r, m in ((-.742, .030, 3), (-.80, .032, 3), (-.853, .027, 2), (-.893, .022, 1), (-.92, .012, 1)):
            for i in range(m):
                y = (i-(m-1)/2)*r*1.75
                knop(zacht, s*(.285-abs(y)*.2), y, z-abs(y)*.12, r*.92)
        buis(zacht, "snijwerk", [(s*.262, 0, -.70), (s*.262, 0, -.80), (s*.258, 0, -.90)], [.045, .036, .015], 8)
        # Onder het dier hangt een lange rank over de halsring.
        for pad, d in (
                ([(0, .275, -.575), (0, .302, -.60), (.01, .306, -.65), (.03, .285, -.72)], [.032, .036, .034, .02]),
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
    for z, half, uit, bol in ((-.70, .235, .0, .01), (-.685, .245, .028, .012), (-.63, .25, .05, .02), (-.57, .255, .075, .035),
                              (-.45, .275, .105, .06), (-.30, .30, .14, .075), (-.17, .315, .165, .07), (-.115, .32, .175, .055),
                              (-.105, .325, .215, .04), (-.075, .33, .245, .04), (-.04, .325, .25, .04), (-.012, .305, .235, .04),
                              (0, .28, .205, .035)):
        rol = z > -.11
        b = .035
        rand = [(-.06, -half), (uit-.02, -half), (uit+.022, -half+.012), (uit+.022, -half+b-.006),
                (uit+(.02 if rol else -.004), -half+b)]
        rand += [(uit+(.02 if rol else -.004)+bol*(1-(i/3)**2), (half-b)*i/3) for i in (-2, -1, 0, 1, 2)]
        rand += [(x, -y) for x, y in rand[4::-1]]
        randen.append([(x, y, z) for x, y in rand])
    huid(strak, randen)
    for k in (-1, 1):
        # Bovenaan rolt de rand naar binnen, onderaan zwaait hij naar buiten over de kraal.
        krul(strak, (.225, k*.272, -.14), (0, k, 0), .04, .05, .013, 1.3, 0, 1, (), 12)
        krul(strak, (.08, k*.292, -.615), (0, k, 0), .04, .08, .014, 1.3, pi, 1,
             [(.13, k*.262, -.47), (.105, k*.25, -.55)], 12)
        # Twee paar voluten naast het masker, de onderste het grootst.
        krul(strak, (.235, k*.135, -.18), (.12, k, 0), .056, .06, .018, 1.35, pi, -1,
             [(.215, k*.055, -.31), (.228, k*.07, -.24)], 12)
        krul(strak, (.195, k*.185, -.405), (.12, k, 0), .078, .07, .02, 1.45, pi*.62, -1,
             [(.215, k*.065, -.315), (.215, k*.105, -.315)], 12)

    def streng(pad, dikte):
        buis(zacht, "snijwerk", pad, dikte, 8)

    # Masker: lang gezicht met zware wenkbrauwen en een open bek boven het blad.
    knop(zacht, .195, 0, -.32, .075, .08, .11, 12)
    streng([(.245, 0, -.225), (.28, 0, -.285), (.30, 0, -.355)], [.022, .026, .032])
    knop(zacht, .20, 0, -.475, .06, .055, .024)
    for k in (-1, 1):
        streng([(.262, k*.006, -.243), (.265, k*.052, -.218), (.225, k*.10, -.25)], [.02, .026, .015])
        knop(zacht, .24, k*.058, -.34, .036, .031, .038)
        streng([(.29, k*.014, -.375), (.27, k*.052, -.40), (.235, k*.07, -.455)], [.018, .025, .014])
        # Voorhoofdsblad, met een tweede blad tussen de krullen en de lijst.
        streng([(.24, k*.02, -.215), (.268, k*.035, -.165), (.285, k*.065, -.12), (.278, k*.085, -.14)], [.025, .032, .025, .012])
        streng([(.21, k*.17, -.27), (.21, k*.215, -.24), (.215, k*.245, -.20), (.21, k*.24, -.18)], [.02, .028, .022, .01])
        streng([(.19, k*.21, -.30), (.185, k*.25, -.29), (.18, k*.265, -.32)], [.018, .024, .01])
        for y, z, r in ((.20, -.225, .02), (.255, -.255, .018), (.262, -.37, .018), (.255, -.46, .018), (.11, -.27, .018)):
            knop(zacht, .215+z*.09, k*y, z, r)
        # Acanthus onder de kin: per kant een grote nerf met lobben, tot over de kraal.
        nerf = [(.20, k*.03, -.49), (.185, k*.085, -.54), (.155, k*.15, -.58), (.13, k*.21, -.585)]
        streng(nerf, [.036, .042, .038, .018])
        for (x, y, z), dy, dz in ((nerf[1], .035, -.085), (nerf[1], .00, -.095), (nerf[2], .045, -.075), (nerf[2], .01, -.085),
                                  (nerf[2], .055, .03), (nerf[1], .05, .035)):
            streng([(x, y, z), (x-.01, y+k*dy*.6, z+dz*.6), (x-.025, y+k*dy, z+dz)], [.032, .03, .013])
        streng([(.19, k*.014, -.51), (.17, k*.024, -.59), (.13, k*.034, -.675)], [.03, .032, .013])
    streng([(.24, 0, -.215), (.278, 0, -.16), (.30, 0, -.108), (.30, 0, -.078)], [.028, .037, .034, .015])


def kapiteeltje(zacht, strak):
    """Klein kapiteel van een gestreept zuiltje. x uit de muur (0 = hart zuiltje), y langs, z = 0 bovenkant.

    Een smalle hals met blad om het zuiltje. Pas daarboven wordt het breed: in het midden een kelk en
    aan elke kant een ronde kraagsteen met een krul, onder de zijpijlers van de bundel (F65731, F65729).
    """
    mof(strak, [(0, 0, z, r, r) for z, r in ((-.56, .106), (-.552, .124), (-.53, .124), (-.522, .108), (-.42, .112), (-.30, .128),
                                             (-.18, .165), (-.055, .19))], 14)

    def blok(x0, x1, y0, y1, z0, z1):
        huid(strak, [[(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)] for z in (z0, z1)])

    blok(-.12, .19, -.16, .16, -.055, 0)
    for k in (-1, 1):
        # Kraagsteen: een liggende rol met een krul op de kop.
        rol = [(k*(.235+.115*cos(a)), -.165+.115*sin(a)) for a in [pi+i*pi/7 for i in range(8)]]
        rol += [(k*.35, -.05), (k*.12, -.05)]
        randen = [[(x, y, z) for y, z in (rol if k > 0 else rol[::-1])] for x in (-.12, .10)]
        huid(strak, randen)
        blok(-.12, .115, *sorted((k*.13, k*.365)), -.055, -.006)
        krul(strak, (.10, k*.245, -.158), (0, k, 0), .085, .035, .02, 1.45, -pi*.75, 1,
             [(.09, k*.12, -.36), (.095, k*.15, -.275)], 11)
    # Blad: een krans tegen de hals, en bladen tegen de kelk met omgebogen punt.
    for i in range(5):
        a = (i-2)*pi/4.2
        c, t = cos(a), sin(a)
        buis(zacht, "snijwerk", [(r*c, r*t, z) for r, z in ((.105, -.51), (.122, -.44), (.142, -.375), (.158, -.352), (.156, -.375))],
             [.024, .032, .03, .021, .01], 8)
    for i in range(3):
        a = (i-1)*pi/3.6
        c, t = cos(a), sin(a)
        buis(zacht, "snijwerk", [(r*c, r*t, z) for r, z in ((.12, -.38), (.145, -.27), (.19, -.16), (.225, -.115), (.222, -.145))],
             [.03, .042, .042, .028, .012], 8)
    for k in (-1, 1):
        knop(zacht, .165, k*.075, -.085, .026)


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


def afdruk(naam, vorm, betrouwbaarheid, klei, stof="snijwerk"):
    """Origineel uit (punten, vlakken) van bouwlib/beelden: glad, met scherpe randen waar de steen een hoek maakt."""
    B = geo.Bouwer().kies(naam)
    punten = [Vector(q) for q in vorm[0]]
    for v in vorm[1]:
        B.vlak(stof, [punten[i] for i in v])
    ob = render.maak_objecten(B, {naam: betrouwbaarheid}, klei)[naam]
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.00005)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.shade_smooth()
    ob.data.set_sharp_from_angle(angle=radians(50))
    return ob


def op_gaanderij(zuilen, y, midden):
    """Aan de lange wanden loopt de bundel door tot op de gaanderij; alleen in de middenbeuk aan het plein staat hij op een zuiltje."""
    return y == zuilen[-1] or (y == zuilen[0] and not midden)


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
                if op_gaanderij(zuilen, y, s == midden):
                    continue
                nek, dek = g["hartzuiltje"]["kapiteel_m"]
                # Boven de sluitsteen is het kapiteel korter (F65729).
                plaatsen["kapiteeltje"].append((x+s*g["zuiltje_hart_m"], y, *((p.z+dek, hoek, (dek-nek)/.56) if y == p.hart else (top, hoek))))
    # Dezelfde kapiteeltjes staan op de zuiltjes van de twee kopwanden (F65729, F65730).
    k = p.data["kopwanden"]
    for x, s in ((p.l, 1), (p.h, -1)):
        for y in (p.voor, p.hart, p.na):
            plaatsen["kapiteeltje"].append((x+s*(k["vlak_m"]+k["voor_m"]+k["zuiltje_m"][0]), y, p.z+p.data["gewelf"]["kopbundel_m"][1], 0 if s > 0 else pi))
    # driehoeken = alleen het zachte snijwerk; het strakke werk komt erbij.
    for naam, vorm, korrel, driehoeken, bron in (("kapiteel", kapiteel, .006, 5000, "masker"),
                                                 ("sluitsteen", sluitsteen, .0055, 3000, "masker"),
                                                 ("kapiteeltje", kapiteeltje, .007, 600, "voluut")):
        ob = gebeeld(naam, vorm, korrel, driehoeken, p.data[bron]["betrouwbaarheid"], klei)
        if naam == "kapiteeltje" and not klei:      # op F65730 en F65729 zo donker als de bogen
            for i in range(len(ob.data.materials)):
                ob.data.materials[i] = bpy.data.materials["steen"]
        for i, (x, y, z, a, *hoog) in enumerate(plaatsen[naam]):
            k = ob if not i else ob.copy()
            if i:
                bpy.context.scene.collection.objects.link(k)
            k.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((1, 1, *(hoog or [1]), 1))
            binnen[k.name] = k


class Steenlaag(list):
    """Vlak met voegcoördinaten, ook na een ongeknipte kopie in een doorsnede."""


VOEGVRIJ = (.0125, .1125)       # een strook binnen een halve steen: in geen enkele laag een staande voeg


def verspring(plek):
    """Waar een vak baksteen in het verband begint, uit zijn plek: hele stenen opzij en een even aantal lagen hoger. De
    voegen blijven dan liggen en toch hebben geen twee vakken dezelfde stenen."""
    lot = Random(" ".join(f"{q+0:.2f}" for q in plek))
    return lot.randrange(8)/4, lot.randrange(32)/4


def metsel(B, pad, r, materialen, n, begin=0, soort=None):
    """Rol het verband rond een rechte of gebogen pijler, met hele stenen rondom.

    begin = hoek van het eerste hoekpunt (pi/8 zet bij n=8 een plat vlak naar voren).
    soort = "pijler": elk baksteenvak begint met een hele laag. "ring": ook zonder staande voegen,
    want de dunne zuiltjes zijn van ronde stenen gestapeld (F65731, F65729).
    """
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
        rand = [p+r*(a*cos(begin+j*2*pi/n)+b*sin(begin+j*2*pi/n)) for j in range(n)]
        if i == 0:
            B.vlak("steen", rand[::-1])
        if i:
            if soort:
                lengte = 0
            eind = lengte+(p-ps[i-1]).length
            for j in range(n):
                k = (j+1)%n
                vlak = Steenlaag([vorig[j], vorig[k], rand[k], rand[j]])
                u, v = omtrek*j/n, omtrek*(j+1)/n
                if soort == "ring":
                    u, v = (.05, .075) if j % 2 else (.075, .05)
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
