"""E5.2 · Stationsplein en singel, ca. 1935–1939.

GN8177 en GN8178 voor voorplein en voet, GN5833 en GN17105 voor het ronde
eiland, GN5835 voor de hotelmast, F97122 voor de zuidelijke klok. Profielen in meters, maten van
het beslag en de niet zichtbare binnenzijde zijn interpretaties (C).
"""
from math import cos, sin, pi, radians, isfinite
from mathutils import Matrix, Vector

from .. import materialen
from ..interieur_detail import buis, polijst, vloeiend
from ..perron.staal import Kader, zet

LAK, WIT, STAAL = "straatlamp_lak", "paal_wit", "lamp_staal"
VLUCHT = 1.236
ARM_BOVEN_LAMP = .35   # 11,25 boven plein volgens de ijking van GN8177 in three/film/camera.py
PEN = .04              # extra lengte van de pen boven het huis, behoud de plaats van het glas


def _lak():
    """De hele buitenkant van het ijzer heeft dezelfde groenzwarte lak (C).
    Positie in meters houdt de korrel gelijk op voet, beslag, arm, bol en kap.
    Eén tegel in de stationskijker, ook bij minder geometrisch detail.
    """
    import bpy
    if LAK in bpy.data.materials:
        return
    mat = materialen.effen(LAK, (.025, .04, .03, 1), .415, .20)
    k = materialen.K(mat.node_tree)
    bs = next(n for n in k.nt.nodes if n.type == 'BSDF_PRINCIPLED')
    pos = k.n("ShaderNodeNewGeometry").outputs["Position"]

    def ruis(schaal, detail):
        return k.n("ShaderNodeTexNoise", ins={"Vector": pos, "Scale": schaal, "Detail": detail,
                                              "Roughness": .61}).outputs["Fac"]

    laag, korrel = ruis(8, 5), ruis(305, 2)
    roest = k.ramp(ruis(32, 3), .66, .81)
    # Fijne variatie in de verf blijft ook in de schaduw van een bout leesbaar.
    fijn = ruis(790, 1)
    tint = k.math("ADD", k.math("MULTIPLY", laag, .88), k.math("MULTIPLY", korrel, .12))
    lak = k.mix(tint, (.014, .023, .017, 1), (.036, .057, .043, 1))
    k.nt.links.new(k.mix(roest, lak, (.105, .047, .021, 1)), bs.inputs["Base Color"])
    dof = k.math("ADD", k.math("MULTIPLY", laag, .17), k.math("MULTIPLY", roest, .29))
    k.nt.links.new(k.math("ADD", .33, dof), bs.inputs["Roughness"])
    laagje = k.math("ADD", korrel, k.math("MULTIPLY", fijn, .20))
    relief = k.math("SUBTRACT", laagje, k.math("MULTIPLY", roest, 1.8))
    bump = k.n("ShaderNodeBump", ins={"Strength": .28, "Distance": .00043, "Height": relief})
    k.nt.links.new(bump.outputs["Normal"], bs.inputs["Normal"])


def _draai(B, mat, profiel, n, x=0, z=0, hoek=0):
    """Gesloten omwentelingslichaam, (hoogte, straal) van onder naar boven.
    Een punt op de as krijgt een waaier, geen viervlakken met dubbele hoeken.
    """
    rijen = []
    for h, r in profiel:
        rij = [(x + r*cos(hoek+i*2*pi/n), r*sin(hoek+i*2*pi/n), z+h) for i in range(n)]
        rijen.append(rij)
    if profiel[0][1]:
        B.vlak(mat, rijen[0][::-1])
    for j, (a, b) in enumerate(zip(rijen, rijen[1:])):
        for i in range(n):
            vlak = [a[i-1], a[i], b[i], b[i-1]]
            if not profiel[j][1]:
                vlak.pop(0)
            elif not profiel[j+1][1]:
                vlak.pop()
            B.vlak(mat, vlak)
    if profiel[-1][1]:
        B.vlak(mat, rijen[-1])


def _band(B, mat, z, r, breed, n, rand=.008):
    """Mof met twee afgeschuinde randen om een buis."""
    b, t = breed/2, min(.004, breed/4)
    _draai(B, mat, [(-b, r), (-b+t, r+rand), (b-t, r+rand), (b, r)], n, z=z)


def _beslag(k, diepte, hoog, voorplein, fijn):
    """Bol beslag in de bovenhelft van het paneel. De functie is onbekend.

    GN8177 en GN8178 tonen ook licht tussen de flanken. GN5835 geeft
    bij het hotel een breder, ronder vlak. Doorsnede en onderlip zijn C.
    De maten hieronder zijn halve breedte, hoogte en uitsteek in meters.
    """
    if hoog:
        w, h, z = .065, .182, .060
        top = (1.152 if voorplein else 1.187) - .51
    else:
        w, h, z = .056, .130, .043
        top = .952 - .36

    # Lopen van boven naar beneden over de bolle zijde en aan de
    # binnenkant terug. De onderzoom trekt in het midden iets omhoog.
    if fijn:
        n = 48
        schil = [(0, .080, .050), (.013, .188, .161), (.045, .338, .288),
                 (.105, .480, .415), (.205, .618, .580), (.36, .754, .763),
                 (.54, .876, .904), (.715, .962, .981), (.86, .996, 1),
                 (.957, .996, .994), (.982, 1, .993), (.998, .985, .976),
                 (1, .961, .946), (.989, .936, .924), (.96, .936, .919),
                 (.86, .933, .924), (.715, .899, .903), (.54, .814, .827),
                 (.36, .678, .676), (.205, .527, .480), (.105, .365, .313),
                 (.061, .212, .168), (.046, .063, .042)]
        # Tussen de gekozen profielpunten ligt een kubische boog. Houd de
        # tussenpunten binnen de beide eindmaten, ook bij de omgezette lip.
        ringen = []
        for i, punt in enumerate(schil):
            ringen.append(punt)
            if 0 < i < len(schil)-2 and abs(punt[0]-schil[i+1][0]) > .025:
                ringen.append(tuple(max(min(b, c), min(max(b, c), (9*(b+c)-a-d)/16))
                                    for a, b, c, d in zip(*schil[i-1:i+3])))
        schil = ringen
    else:
        n = 6
        schil = [(0, .10, .05), (.12, .48, .43), (.5, .86, .90), (1, 1, 1),
                 (.96, .88, .85), (.5, .72, .76), (.15, .36, .31), (.06, .08, .04)]
    rijen = []
    for t, breed, diep in schil:
        rij = []
        for i in range(n+1):
            a = pi*(i/n-.5)
            rij.append((w*breed*sin(a), top-h*(t-.20*t**3*cos(a)), diepte+z*diep*cos(a)))
        rijen.append(rij)
    for r, q in zip(rijen, rijen[1:]+rijen[:1]):
        for i in range(n):
            k.vlak([r[i], q[i], q[i+1], r[i+1]])
    # Beide aansluitranden vallen achter het voorvlak van het deksel.
    k.vlak([r[0] for r in reversed(rijen)])
    k.vlak([r[-1] for r in rijen])


def _hoekbout(k, hoogte):
    """Gelakte zeskant met afgeschuinde kanten op een dunne ring (C)."""
    def lichaam(omtrek, profiel):
        rijen = [[(r*x, hoogte+r*y, d) for x, y in omtrek] for d, r in profiel]
        k.vlak(rijen[0][::-1])
        for a, b in zip(rijen, rijen[1:]):
            for i in range(len(a)):
                k.vlak([a[i-1], a[i], b[i], b[i-1]])
        k.vlak(rijen[-1])

    # De buitenzijde van de hoekrib ligt op 5 mm. De ring zit er iets in.
    cirkel = [(cos(i*pi/12), sin(i*pi/12)) for i in range(24)]
    lichaam(cirkel, [(.0046, .0105), (.0051, .011), (.0062, .011), (.0066, .0106)])
    hoeken = cirkel[::4]
    kop = []
    for (x, y), (u, v) in zip(hoeken, hoeken[1:]+hoeken[:1]):
        for t in (.038, .962):
            kop.append((x+(u-x)*t, y+(v-y)*t))
    lichaam(kop, [(.0064, .0093), (.00695, .00985), (.0114, .00985),
                  (.01235, .0089), (.0125, .00855)])


def _luik(B, afstand, breed, laag, hoog, fijn, voorplein):
    """Afzonderlijke afdekplaat in een sponning. Zie dossier E5.2, mastvoet."""
    k = Kader(B, (0, -afstand, laag), (1, 0, 0), (0, 0, 1), (0, -1, 0), LAK)
    w, h = breed/2, hoog-laag
    groot = breed > .18
    d = .012 if groot else .008
    k.doos(-w, w, 0, h, -.004, d, LAK)
    _beslag(k, d-.001, groot, voorplein, fijn)
    if not fijn:
        inzet = .008 if groot else .004
        k.doos(-w+inzet, w-inzet, .015, h-.015, d-.002, d+.005)
        return
    # Smalle open voeg. Geen vrijstaande scharnieren of vierkant slot
    # veronderstellen. Het type sluiting is op de opnamen niet leesbaar.
    def lijn(inzet, hoek):
        a, b = w-inzet, inzet
        return [(-a, b+hoek), (-a+hoek, b), (a-hoek, b), (a, b+hoek),
                (a, h-b-hoek), (a-hoek, h-b), (-a+hoek, h-b), (-a, h-b-hoek)]

    om = lijn(.002, .008)
    if not groot:
        # Eén rand van 5 mm laat aan weerszijden van het beslag 2 mm vrij.
        k.veeg(om, [(-.002, d-.003), (-.002, d+.001), (-.001, d+.003),
                    (0, d+.004), (.002, d+.004), (.003, d+.003), (.003, d-.002)], dicht=True)
        return
    k.veeg(om, [(-.002, d-.003), (-.002, d+.002), (0, d+.007),
                (.002, d+.009), (.005, d+.009), (.007, d+.006), (.007, d-.002)], dicht=True)
    plaat = lijn(.013, .008)
    k.plaat(plaat, d-.001, d+.005)
    k.veeg(plaat, [(-.001, d+.001), (-.001, d+.005), (.001, d+.007),
                   (.003, d+.007), (.005, d+.004)], dicht=True)
    if voorplein:
        # Lichte horizontale lijn op beide negatieven, als regendruiprand (C).
        k.veeg([(-w-.003, h), (w+.003, h)],
               [(-.009, d+.003), (-.009, d+.024), (-.013, d+.027),
                (-.009, d+.03), (.001, d+.029), (.009, d-.004), (-.004, d-.004)],
               kop0=True, kop1=True)


def _voet(B, zwaar, fijn, voorplein):
    # De onderste 9 cm vallen op het voorplein in de bestrating.
    n, r, h, a = (6, .298, 1.51, 0) if zwaar else (8, .165, 1.18, pi/8)
    if voorplein:
        r, h = .266, 1.536
    wand = r*cos(pi/n)
    _draai(B, LAK, [(0, r+.012), (.133, r+.012), (.16, r), (h-.054, r),
                     (h-.042, r+.006), (h-.016, r+.006), (h, r-.004)], n, hoek=a)
    _luik(B, wand, .235 if zwaar else .126, .51 if zwaar else .36,
          1.33 if voorplein else h-.19, fijn, voorplein)
    if fijn:
        # Opstaande hoeken en een terugliggende, geknikte bovendorpel.
        for i in range(n):
            b = a + 2*pi*i/n
            x, y = cos(b), sin(b)
            k = Kader(B, (x*r, y*r, 0), (-y, x, 0), (0, 0, 1), (x, y, 0), LAK)
            k.veeg([(0, .15), (0, h-.04)],
                   [(-.012, -.012), (-.012, .001), (-.008, .005),
                    (.008, .005), (.012, .001), (.012, -.012)], kop0=True, kop1=True)
            _hoekbout(k, h-.087)
        _draai(B, LAK, [(.123, r+.011), (.129, r+.015), (.14, r+.015), (.147, r+.009)], n, hoek=a)
    if zwaar:
        # Afgeschuind deksel en de kraag van de buis.
        p = [(-.028, .295), (-.018, .308), (.005, .308), (.026, .287),
             (.111, .155), (.137, .133), (.16, .124)]
        if voorplein:
            # Geronde schouder boven de hoekribben, zonder materiaalwissel.
            p = [(-.029, r-.005), (-.021, r+.004), (-.012, r+.009), (0, r+.009),
                 (.013, r+.005), (.026, r-.004), (.078, .184), (.102, .153),
                 (.129, .133), (.156, .126), (.177, .124)]
        _draai(B, LAK, p, n, z=h)
        if voorplein:
            h += .024
        _draai(B, LAK, [(.128, .125), (.135, .139), (.155, .139), (.162, .119),
                         (.18, .116), (.19, .108)], 32 if fijn else 10, z=h)
        if fijn:
            _band(B, LAK, h+.152, .134, .011, 32)
    else:
        _draai(B, LAK, [(-.024, .158), (.004, .173), (.022, .164),
                         (.065, .093), (.092, .084)], n, z=h, hoek=a)


def _bovenaansluiting(zwaar):
    # GN17101. Boven het bovenijzer blijft ook bij de korte mast wit zichtbaar.
    return .985 if zwaar else .835


def _mast(B, h, lamp, zwaar, draad, fijn, voet_graden):
    begin = B.merk()
    _voet(B, zwaar, fijn, draad)
    if draad or voet_graden:
        # Het luik staat op GN8177 vrijwel frontaal en op GN8178 links van de as.
        draai = Matrix.Rotation(radians(-11 if draad else voet_graden), 3, 'Z')
        for _, punten in B.v[begin:]:
            for p in punten:
                p.rotate(draai)
    n = 36 if fijn else 10
    r = .100 if zwaar else .080
    z1, z2 = h*.46, h*.72
    # Doorlopende buis met twee verjongingen, zonder dwarsvlak in de schacht.
    _draai(B, WIT, [(1.665 if zwaar else 1.25, r), (z1-.05, r), (z1+.03, r*.82),
                    (z2-.045, r*.82), (z2+.026, r*.64), (h-.17, r*.64)], n)
    if fijn:
        for z, straal in ((z1-.052, r), (z2-.046, .82*r)):
            _band(B, WIT, z, straal-.001, .032, n, .004)
            _band(B, LAK, z-.021, straal-.001, .007, n, .002)
    if draad:
        # De spandraad vertrekt op de as op h_lamp − 2 (tram.bouw_tram).
        _band(B, LAK, lamp-2, .82*r-.001, .062, n, .011)
        if fijn:
            for z in (1.98, 2.33):  # twee banden op GN8178, geen leesbaar opschrift
                _band(B, LAK, z, r-.001, .021, n)
    arm = lamp+ARM_BOVEN_LAMP
    for z in (arm-1.18, arm+_bovenaansluiting(zwaar)):
        _band(B, LAK, z, r*.64-.001, .048, n, .009)
    _bekroning(B, h, r, zwaar, fijn)


def _bekroning(B, h, r, zwaar, fijn):
    """Eén bol met doorlopende omtrek en platte stijlen over de lichte hals.

    GN8177/78, GN5833, GN17101 en GN5032. Het zichtbare aantal donkere
    stroken wisselt met de kijkrichting. Vier stijlen rondom is een reconstructie.
    """
    rb = .137 if zwaar else .105
    onder = h - (.525 if zwaar else .450)
    hals = h - 1.68*rb
    # In de ronding opgenomen kraal. Geen tweede band onderaan de stijlen.
    n, m = (64, 32) if fijn else (14, 8)
    grens = 2.22
    profiel = [(-1.688, .745), (-1.669, .787), (-1.635, .797)]
    if fijn:
        profiel = [(-1.688, .745), (-1.684, .766), (-1.672, .783),
                   (-1.654, .795), (-1.640, .798), (-1.620, .797)]
    profiel += [(cos(grens*i/m)-1, sin(grens*i/m)) for i in range(m, -1, -1)]
    _draai(B, LAK, [(z*rb, straal*rb) for z, straal in profiel], n, z=h)
    # De buitenomtrek van de stroken is op de glasnegatieven ongeveer
    # 0,65 tot 0,82 bolbreedte. De stroken vallen iets in de schacht.
    w, d, e = .139*rb, .766*rb, .64*r-.006
    for i in range(4):
        a = radians(34+90*i)
        k = Kader(B, (0, 0, onder), (-sin(a), cos(a), 0), (0, 0, 1),
                  (cos(a), sin(a), 0), LAK)
        z = hals-onder+.006
        if fijn:
            f = .003
            # De buiteneinden lopen met een klein facet naar het voorvlak.
            rand = [(-w, e), (-w, d-f), (-w+f, d), (w-f, d), (w, d-f), (w, e)]
            k.veeg([(0, z), (0, 0)], rand, kop0=True, kop1=True)
        else:
            k.doos(-w, w, 0, z, e, d)


def _beugel(B, fijn, zwaar):
    """Eén doorlopend gebogen bovenijzer, schoor en rechte trekstang.
    In het zijaanzicht blijft tussen de drie een kleine driehoek open.
    """
    k = Kader(B, (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0), LAK)
    boven = _bovenaansluiting(zwaar)
    # Bij de kortere mast is de pen langer. De lichtpunten blijven op peil.
    pen = 0 if zwaar else .090
    boog = [(.055, boven+.015), (.086, boven*.76), (.145, .515), (.233, .35),
            (.366, .211), (.547, .101), (.755, .041), (.977, .013), (1.202, .009)]
    schoor = [(.055, -1.196), (.088, -.88), (.158, -.51),
              (.291, -.051), (.366, .211)]

    if pen:
        # Bovenste en onderste aansluitingen blijven op de mastbanden.
        boog = [(x, y+pen*min(1, max(0, (x-.087)/.279))) for x, y in boog]
        schoor = [(x, y+pen*min(1, max(0, (x-.088)/.203))) for x, y in schoor]
        # Donkere uiteinden met een smalle lichte bus, zichtbaar op GN17101.
        _draai(B, LAK, [(-.022, .016), (.01, .016), (.018, .013),
                        (.072, .013), (.078, .019), (.090, .019)], 20 if fijn else 8, VLUCHT)
        _draai(B, WIT, [(.012, .015), (.015, .017), (.061, .017), (.065, .015)],
               20 if fijn else 8, VLUCHT)

    def strip(lijn, w, d):
        if fijn:
            f = .003
            profiel = [(-w, -d+f), (-w+f, -d), (w-f, -d), (w, -d+f),
                       (w, d-f), (w-f, d), (-w+f, d), (-w, d-f)]
            lijn = vloeiend([Vector(p) for p in lijn], 4) if len(lijn) > 2 else lijn
        else:
            profiel = [(-w, -d), (w, -d), (w, d), (-w, d)]
        k.veeg(lijn, profiel, kop0=True, kop1=True)

    strip(boog, .020, .014)
    strip(schoor, .019, .015)
    # Het laatste deel van de boog raakt de trekstang ruim voor de pen.
    k = Kader(B, (0, 0, pen), (1, 0, 0), (0, 0, 1), (0, -1, 0), LAK)
    strip([(.291, -.051), (1.28, .003)], .017, .013)
    # Het laatste stuk loopt uit in een verdikte ophanging.
    k.plaat([(1.164, -.026), (1.261, -.027), (1.289, 0), (1.276, .024),
             (1.164, .027)], -.019, .019)
    if not fijn:
        return
    for a, b in ((.366, .211), (.291, -.051), (VLUCHT, .002)):
        k.stang((a, b, -.021), (a, b, .021), .025, 16, True)
        k.stang((a, b, -.028), (a, b, .028), .012, 6, True, STAAL)
    # Klemplaten tegen de twee mastbanden, met een doorgaande pen.
    k = Kader(B, (0, 0, 0), (1, 0, 0), (0, 0, 1), (0, -1, 0), LAK)
    for z in (-1.18, boven):
        k.doos(.048, .087, z-.04, z+.04, -.022, .022)
        k.stang((.068, z, -.029), (.068, z, .029), .011, 6, True, STAAL)


def _schotel(B, fijn):
    """GN5835, GN8177 en GN8178. Rechte lichte mantel met lip en rond hart.
    De open onderzijde en de losse binnenbol zijn een interpretatie (C).
    """
    n = 48 if fijn else 12
    x = VLUCHT
    if fijn:
        _draai(B, LAK, [(-.103, .014), (-.067, .014), (-.061, .019), (-.03+PEN, .019),
                           (-.027+PEN, .024), (-.016+PEN, .024)], 16, x)
        _draai(B, LAK, [(-.186, .049), (-.168, .053), (-.099, .053), (-.096, .059),
                        (-.082, .059), (-.077, .054), (-.068, .034), (-.064, .027)], 32, x)
        _draai(B, LAK, [(-.165, .054), (-.16, .055), (-.155, .054)], 32, x)
        # GN5032 en GN17101. Smalle uitstekende zoom en een tweede
        # schouder hoger op de kap. De exacte profilering is een aanname.
        kap = [(-.282, .161), (-.282, .177), (-.279, .181), (-.274, .181),
               (-.271, .178), (-.269, .162), (-.263, .156), (-.254, .147),
               (-.249, .146), (-.246, .151), (-.241, .151), (-.237, .143),
               (-.232, .127), (-.222, .108), (-.205, .085), (-.187, .067),
               (-.178, .062), (-.17, .062)]
        mantel = [(-.439, .151), (-.438, .154), (-.435, .156), (-.429, .156),
                  (-.424, .153), (-.418, .151), (-.363, .146), (-.31, .144),
                  (-.296, .148), (-.282, .149), (-.265, .146)]
        binnen = [(-.265, .137), (-.31, .135), (-.366, .137), (-.419, .142),
                  (-.432, .143), (-.437, .146), (-.439, .151)]
        bol = [(-.459, 0), (-.456, .019), (-.447, .036), (-.432, .05),
               (-.418, .057), (-.401, .06), (-.384, .058), (-.368, .052),
               (-.351, .042), (-.335, .031), (-.324, .028), (-.307, .028)]
        # Eén type bij alle korte kappen. Op GN5835 en GN17101 is een fijne
        # lus naast de hals te zien. Op het voorplein is de lus afgeleid.
        lus = [Vector((x, y, z)) for y, z in ((.012, -.042), (.083, -.059),
               (.124, -.083), (.126, -.119), (.099, -.158), (.051, -.175))]
        buis(B, LAK, vloeiend(lus, 4), .0045, 8)
        _draai(B, LAK, [(-.303, .153), (-.301, .159), (-.293, .161),
                        (-.286, .16), (-.278, .161)], n, x)
        for i in range(3):
            a = 2*pi*i/3
            k = Kader(B, (x, 0, 0), (-sin(a), cos(a), 0), (0, 0, 1), (cos(a), sin(a), 0), LAK)
            k.veeg([(-.016, -.255), (-.016, -.286), (-.011, -.294), (.011, -.294),
                    (.016, -.286), (.016, -.255)], [(-.004, .141), (.004, .141),
                                                   (.004, .182), (-.004, .182)], STAAL, kop0=True, kop1=True)
            k.stang((0, -.26, .17), (0, -.26, .186), .007, 6, True, STAAL)
    else:
        _draai(B, LAK, [(-.185, .052), (-.08, .052), (-.069, .019), (-.016+PEN, .019)], 8, x)
        kap = [(-.282, .18), (-.252, .18), (-.18, .061), (-.165, .061)]
        mantel = [(-.439, .151), (-.43, .156), (-.414, .15), (-.32, .144), (-.265, .146)]
        binnen = [(-.265, .136), (-.32, .134), (-.427, .141), (-.439, .151)]
        bol = [(-.459, 0), (-.442, .042), (-.405, .06), (-.368, .052), (-.33, .028), (-.307, .028)]
    _draai(B, LAK, kap, n, x)
    _draai(B, "lamp_room", [(-.324, .034), (-.316, .038), (-.275, .038)], n, x)
    # Houd de mantel en de bol in dezelfde lichtgroep zonder schijf over de mond.
    _draai(B, "lamp", bol, max(n, 16), x)
    for mat, rij in (("lamp", mantel + binnen[:1]), ("lamp_room", binnen)):
        for (z0, r0), (z1, r1) in zip(rij, rij[1:]):
            B.ring(mat, x, 0, r0, z0, r1, z1, n)


def _klok(B, fijn):
    """GN5833 en F97122. Lange hanger met twee bussen, open klok met lichte binnenkant.
    Het licht komt uit het glas in de kap. Er zit geen schijf over de mond.
    """
    x, n = VLUCHT, 48 if fijn else 12
    if fijn:
        pen = [(-.425, .023), (-.31, .023), (-.30, .032), (-.28, .032),
               (-.27, .018), (-.247, .018), (-.238, .034), (-.224, .034),
               (-.218, .046), (-.106, .046), (-.098, .051), (-.084, .051),
               (-.072, .029), (-.062, .021), (-.021+PEN, .021)]
        hals = [(-.501, .061), (-.48, .051), (-.433, .053), (-.43, .06),
                (-.407, .06), (-.4, .048), (-.352, .044), (-.345, .031), (-.337, .031)]
        buiten = [(-.827, .185), (-.825, .192), (-.819, .195), (-.811, .194),
                  (-.806, .19), (-.776, .186), (-.738, .177), (-.69, .159),
                  (-.623, .122), (-.575, .09), (-.54, .073), (-.505, .063), (-.495, .063)]
        binnen = [(-.5, .054), (-.533, .061), (-.574, .08), (-.624, .112), (-.692, .151),
                  (-.739, .169), (-.78, .178), (-.815, .182), (-.827, .185)]
        glas = [(-.643, 0), (-.636, .031), (-.619, .055), (-.59, .071), (-.573, .071),
                (-.55, .058), (-.522, .04), (-.497, .031), (-.469, .031)]
    else:
        pen = [(-.39, .021), (-.235, .021), (-.222, .046), (-.087, .046), (-.071, .02), (-.021+PEN, .02)]
        hals = [(-.501, .061), (-.414, .061), (-.34, .031)]
        buiten = [(-.827, .185), (-.81, .194), (-.733, .175), (-.614, .116), (-.50, .061)]
        binnen = [(-.51, .05), (-.62, .105), (-.74, .165), (-.827, .185)]
        glas = [(-.643, 0), (-.612, .061), (-.58, .071), (-.535, .045), (-.469, .031)]
    if fijn:
        # Naad in de aansluitbus, kartelrand en borgschroeven in de onderste bus.
        _draai(B, LAK, [(-.115, .045), (-.114, .048), (-.109, .048), (-.108, .045)], 28, x)
        _draai(B, LAK, [(-.379, .045), (-.377, .048), (-.37, .048), (-.368, .045)], 24, x)
        for i in range(3):
            a = 2*pi*i/3
            k = Kader(B, (x, 0, 0), (-sin(a), cos(a), 0), (0, 0, 1), (cos(a), sin(a), 0), LAK)
            k.stang((0, -.419, .057), (0, -.419, .068), .008, 6, True, STAAL)
        for i in range(12):
            a = i*pi/6
            p = (x+.045*cos(a), .045*sin(a))
            buis(B, LAK, [(*p, -.217), (*p, -.193)], .0023, 6)
    _draai(B, LAK, pen, 24 if fijn else 8, x)
    _draai(B, LAK, hals, 24 if fijn else 8, x)
    _draai(B, STAAL, [(-.517, .035), (-.51, .042), (-.465, .042)], 20 if fijn else 8, x)
    # Ook bij laag detail voldoende punten voor de bolherkenning in licht.swift.
    _draai(B, "lamp", glas, max(n, 16), x)
    for mat, rij in ((LAK, buiten + binnen[:1]), ("lamp_room", binnen)):
        for (z0, r0), (z1, r1) in zip(rij, rij[1:]):
            B.ring(mat, x, 0, r0, z0, r1, z1, n)


def richtingen(aantal, eerste=90):
    """Eén, twee of drie gelijk verdeelde armen vanaf de positieve X-as."""
    if type(aantal) is not int or aantal not in (1, 2, 3) or not isfinite(eerste):
        raise ValueError("Kies één tot drie lampen en een eindige beginhoek")
    return tuple((eerste+i*(360//aantal)) % 360 for i in range(aantal))


def plaats(B, x, y, h, h_lamp, armen, klok, voet_graden=0, *, richting=90, voorplein=False):
    """Eén mast met gedeelde beugels en armaturen.

    'armen' is een aantal of de bestaande expliciete hoeken uit de stationsbouw.
    Mastmaat, tramdraad en kap hangen niet af van het aantal lampen.
    """
    if isinstance(armen, int):
        armen = richtingen(armen, richting)
    else:
        armen = tuple(a % 360 for a in armen)
        if not 1 <= len(armen) <= 3 or len(set(armen)) != len(armen) or not all(map(isfinite, armen)):
            raise ValueError("Geef één tot drie verschillende armrichtingen op")
    zwaar = h >= 13
    draad = voorplein
    fijn = B.detail == 2 and B.rijk and not getattr(B, "web", False)
    _lak()
    basis = Matrix.Translation((x, y, 0))
    naam = f"stoffering.lichtmast_{x:g}_{y:g}"

    def onderdeel(soort, maak, matrix, achter=""):
        mal = "lichtmast_" + soort
        if mal not in B.vormen:
            vorig = B.v
            B.vorm(mal)
            maak()
            B.v = vorig
            if not getattr(B, "web", False):
                B.na_objecten.append(lambda objs: polijst(objs[naam+achter].data))
        zet(B, naam+achter, mal, matrix)

    def armatuur():
        begin = B.merk()
        (_klok if klok else _schotel)(B, fijn)
        for _, punten in B.v[begin:]:
            for p in punten:
                p.z -= PEN

    soort = "plein" if draad else "eiland" if zwaar else "singel"
    onderdeel(f"{soort}_{h:g}_{h_lamp:g}_{voet_graden:g}",
              lambda: _mast(B, h, h_lamp, zwaar, draad, fijn, voet_graden), basis)
    drager = "beugel_hoog" if zwaar else "beugel_laag"
    kap = "klok" if klok else "schotel"
    for hoek in armen:
        M = basis @ Matrix.Translation((0, 0, h_lamp+ARM_BOVEN_LAMP)) @ Matrix.Rotation(radians(hoek), 4, 'Z')
        onderdeel(drager, lambda: _beugel(B, fijn, zwaar), M, f"_arm_{hoek}")
        onderdeel(kap, armatuur, M, f"_kap_{hoek}")
