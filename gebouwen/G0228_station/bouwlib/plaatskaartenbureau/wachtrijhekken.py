"""B1.7.7 Wachtrijhekken: smeedijzeren hekken die de rijen voor de loketten scheiden.

Zes vaste hekken staan op de penanten, met een ronde leuning die voorover krult. Daartussen staan op de
loketassen vijf losse hekken met een brede houten leuning. Dat zijn de stangen en ovalen op HUA 959-3210.
Vormen staan in meters, gemeten op F65729: d vanaf de pui de hal in, t omlaag vanaf de onderkant van de
leuning. Bron per maat in B1.7.7_wachtrijhekken.md.
"""
from math import cos, pi, sin
import bpy
from mathutils import Matrix, Vector
from .. import geo
from ..interieur_detail import polijst, vloeiend
from .kast import HOUT

IJZER = "ijzer"
REGEL = .127                                # hart van de onderregel boven de vloer
POST, STIJL = .020, .012                    # halve dikte van een eindstijl en een tussenstijl
VOET = .034                                 # halve voetplaat
VAST_VOOR, VAST_ACHTER = .194, .050         # voorste stijl vanaf de punt, achterste stijl vanaf de bladrand
VRIJ_STIJL = .212                           # eindstijlen aan weerszijden van het hart
BREED = .080                                # halve vakbreedte waarop de krullen hieronder zijn gemeten

# Halve vakvulling (opzij vanaf het hart van het vak, t): de krul onder de leuning, de steel naar de stijl en de staart.
KRUL = [(.018, .020), (.045, .014), (.068, .025), (.079, .050), (.070, .078), (.048, .090), (.028, .078), (.023, .058), (.034, .043), (.050, .048)]
STEEL = [(.018, .020), (.008, .035), (.005, .062), (.012, .090), (.035, .122), (.062, .152), (.077, .182), (.079, .200), (.076, .222),
         (.066, .246), (.045, .250), (.026, .262), (.019, .287), (.028, .312), (.052, .330), (.078, .342)]
STAART = [(.079, .345), (.069, .373), (.050, .375), (.038, .388), (.044, .406), (.061, .419)]
OOR = [(-.004, .032), (.018, .038), (.025, .054), (.014, .070), (.002, .078)]
# Knopen en bolletjes: (opzij, t, straal).
BOLLEN = [(.018, .020, .0095), (.060, .044, .0085), (.074, .350, .0065), (.069, .424, .0075), (.036, .002, .006), (.052, .001, .005)]
# Zelfde vormen met minder punten voor de kijker.
KRUL_WEB = [KRUL[i] for i in (0, 1, 3, 5, 7, 9)]
STEEL_WEB = [STEEL[i] for i in (0, 2, 4, 7, 9, 10, 12, 15)]

# Voorkant van de vaste leuning: hart van de leuning vanaf de voorste stijl (d, z), en de bol in de krul.
VOORKRUL = [(0, 0), (.067, -.004), (.112, -.020), (.152, -.050), (.172, -.091), (.158, -.127), (.129, -.147), (.095, -.149),
            (.067, -.131), (.056, -.102), (.066, -.073), (.088, -.062), (.108, -.074)]
VOORBOL = (.103, -.096, .022)
# Doorsnede van de houten leuning: inspringing vanaf de rand en diepte onder de bovenkant.
LEUNING = [(.022, 0), (.018, -.0035), (.014, -.0015), (.006, -.004), (0, -.015), (.002, -.026), (.013, -.033), (.024, -.036), (.036, -.043), (.044, -.052)]
LEUNING_WEB = [LEUNING[i] for i in (0, 4, 6, 9)]


class Hek:
    """Tekent in het vlak van één hek: opzij (e), vanaf de pui (d) en boven de vloer (z)."""

    def __init__(self, B, plek):
        self.B, self.plek, self.licht = B, plek, B.detail == 1

    def lint(self, mat, pad, breed, dik, n=8, web=3):
        """Staaf langs een lijn in het vlak van het hek. breed = halve maat dwars, dik = halve maat in het vlak."""
        pad = [Vector(q) for q in pad]
        dik = dik if isinstance(dik, list) else [dik]*len(pad)
        if self.licht:
            n = web
        elif len(pad) > 2:
            pad, dik = vloeiend(pad, 5), vloeiend(dik, 5)
        ringen = []
        for i, (q, r) in enumerate(zip(pad, dik)):
            t = (pad[min(i+1, len(pad)-1)]-pad[max(i-1, 0)]).normalized()
            haaks, w = Vector((-t.y, t.x)), breed*r/dik[0]
            ringen.append([self.plek(w*cos(a), *(q+haaks*r*sin(a))) for a in (2*pi*(j+.5)/n for j in range(n))])
        self.schil(mat, ringen, dicht=not self.licht)

    def schil(self, mat, ringen, dicht=True):
        """Vlakken tussen opeenvolgende ringen, met een deksel aan beide einden."""
        for r0, r1 in zip(ringen, ringen[1:]):
            for j in range(len(r0)):
                self.B.vlak(mat, [r0[j-1], r0[j], r1[j], r1[j-1]])
        if dicht:
            self.B.vlak(mat, ringen[0][::-1])
            self.B.vlak(mat, ringen[-1])

    def blok(self, d, reeks, dicht=True):
        """Vierkant smeedwerk rond een stijl: reeks van (z, halve maat dwars, halve maat langs), van onder naar boven."""
        self.schil(IJZER, [[self.plek(a*e, d+b*g, z) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for z, e, g in reeks], dicht)

    def bol(self, d, z, r, n=10):
        if self.licht:
            return
        self.schil(IJZER, [[self.plek(r*sin(a)*cos(b), d+r*sin(a)*sin(b), z-r*cos(a)) for b in (-2*pi*j/n for j in range(n))]
                           for a in (pi*(k+.15)/(n//2+.3) for k in range(n//2+1))])

    def eindstijl(self, d, boven, half, kop):
        """Zware stijl met geprofileerde voet op een plaat en een kop onder de leuning."""
        v = VOET
        if self.licht:
            self.blok(d, [(0, v, v), (.05, half, half), (boven, half, half)], dicht=False)
            return
        self.blok(d, [(0, v, v), (.008, v, v), (.013, v-.003, v-.003), (.028, half+.005, half+.005), (.046, half+.002, half+.002), (.054, half+.002, half+.002)])
        self.blok(d, [(.053, half+.003, half+.003), (.057, half+.008, half+.008), (.063, half+.008, half+.008), (.067, half+.003, half+.003)])
        self.blok(d, [(.05, half, half), (boven, half, half)])
        for t0, t1, uit in kop:
            m = (t1-t0)*.25
            self.blok(d, [(boven-t1, half+.002, half+.002), (boven-t1+m, half+uit, half+uit), (boven-t0-m, half+uit, half+uit), (boven-t0, half+.002, half+.002)])

    def tussenstijl(self, d, boven, getordeerd):
        if self.licht or not getordeerd:
            self.blok(d, [(REGEL, STIJL, STIJL), (boven, STIJL, STIJL)], dicht=not self.licht)
            return
        # Eén slag op 11 cm. De uiteinden blijven recht, zoals bij een getordeerde spijl hoort.
        n = 72
        ringen = []
        for k in range(n+1):
            z = REGEL+(boven-REGEL)*k/n
            a = 2*pi*min(max(z-REGEL-.06, 0), boven-REGEL-.12)/.11
            ringen.append([self.plek(STIJL*1.35*cos(a+b), d+STIJL*1.35*sin(a+b), z) for b in (-pi/2*j+pi/4 for j in range(4))])
        self.schil(IJZER, ringen)

    def regel(self, a, b):
        """Platte onderregel, die door de eindstijlen heen steekt."""
        self.lint(IJZER, [(a, REGEL), (b, REGEL)], .021, .015, 4, 4)
        if not self.licht:
            for d in (a, b):
                self.blok(d, [(REGEL-.015, .019, .006), (REGEL+.015, .019, .006)])

    def vulling(self, a, b, boven):
        """Twee krullen per vak, die samen een hart vormen en de stijlen raken."""
        hart, schaal = (a+b)/2, (b-a)/2/BREED
        for s in (-1, 1):
            def pad(punten):
                return [(hart+s*u*schaal, boven-t) for u, t in punten]
            if self.licht:
                self.lint(IJZER, pad(KRUL_WEB), .0075, .0055)
                self.lint(IJZER, pad(STEEL_WEB), .0075, .0055)
                continue
            self.lint(IJZER, pad(KRUL), .0065, [.0055]*7+[.005, .0048, .0045])
            self.lint(IJZER, pad(STEEL), .0065, .005)
            self.lint(IJZER, pad(STAART), .006, .0046)
            for u, t, r in BOLLEN:
                self.bol(hart+s*u*schaal, boven-t, r)
            d = hart+s*(.079*schaal)
            self.blok(d, [(boven-.207, .0095, .0085), (boven-.190, .0095, .0085)])
        if not self.licht:
            self.blok(hart, [(boven-.071, .009, .0145*schaal), (boven-.054, .009, .0145*schaal)])
            self.lint(IJZER, [(hart-.018*schaal, boven-.02), (hart+.018*schaal, boven-.02)], .0055, .0045)


def vast(hek, g):
    """Hek vast aan het bureau, op een penant."""
    punt = g["overstek_m"]-g["blad_bol_m"]+g["hek_m"]
    voor, achter = punt-VAST_VOOR, g["overstek_m"]+VAST_ACHTER
    hart = g["hek_hoogte_m"]-.019
    boven = hart-.017
    recht = [(g["overstek_m"]-.03, hart)]+([] if hek.licht else [(voor-.12, hart), (voor-.06, hart)])
    pad = recht+[(voor+d, hart+z) for d, z in VOORKRUL]
    hek.lint(IJZER, pad, .026, [.019]*(len(recht)+3)+[.0185, .018, .0175, .017, .0165, .016, .015, .014, .013, .011], 12, 5)
    d, z, r = VOORBOL
    hek.bol(voor+d, hart+z, r, 16)
    hek.eindstijl(voor, boven, .018, [(0, .050, .009), (.054, .066, .012), (.098, .112, .010)])
    hek.eindstijl(achter, boven, .018, [(0, .012, .006)])
    vakken = [achter+(voor-achter)*k/3 for k in range(4)]
    for d in vakken[1:-1]:
        hek.tussenstijl(d, boven, True)
    hek.regel(achter-.045, voor+.045)
    half = [.018, STIJL, STIJL, .018]
    for (a, ra), (b, rb) in zip(zip(vakken, half), zip(vakken[1:], half[1:])):
        hek.vulling(a+ra, b-rb, boven)


def vrij(hek, g, getordeerd=False):
    """Los hek met een brede houten leuning, op de as van een loket."""
    top, half = g["beugel_hoogte_m"], g["beugel_breedte_m"]/2
    hart, recht = g["beugel_hart_m"], g["beugel_m"]/2-half
    n = 4 if hek.licht else 16
    ringen = []
    for in_, z in LEUNING_WEB if hek.licht else LEUNING:
        r = half-in_
        ringen.append([hek.plek(r*cos(a), hart+s*recht+r*sin(a), top+z)
                       for s, a0 in ((1, 0), (-1, pi)) for a in (a0+pi*k/n for k in range(n+1))])
    hek.schil(HOUT, ringen)
    boven = top+LEUNING[-1][1]
    a, b = hart-VRIJ_STIJL, hart+VRIJ_STIJL
    for d, s in ((a, -1), (b, 1)):
        hek.eindstijl(d, boven, POST, [(0, .016, .012), (.020, .028, .007), (.074, .084, .005)])
        if not hek.licht:
            hek.lint(IJZER, [(d+s*(POST+u), boven-t) for u, t in OOR], .006, .005)
            hek.bol(d+s*(POST+.006), boven-.082, .0075)
    hek.tussenstijl(hart, boven, getordeerd)
    hek.regel(a-.045, b+.045)
    hek.vulling(a+POST, hart-STIJL, boven)
    hek.vulling(hart+STIJL, b-POST, boven)


def plan(h):
    """Soort en plaats van elk hek: vaste op de penanten, losse op de assen ertussen."""
    penanten = h.grenzen[1:-1]
    assen = [(a+b)/2 for a, b in zip(penanten, penanten[1:])]
    midden = min(assen, key=abs)
    return {"vast": penanten, "vrij": [x for x in assen if x != midden], "vrij_getordeerd": [midden]}


MAAK = {"vast": vast, "vrij": vrij, "vrij_getordeerd": lambda hek, g: vrij(hek, g, True)}


def bouw(B, h):
    """Kijker: lichte hekken in het bureau zelf. De render krijgt instanties, zie snijwerk."""
    if B.detail != 1:
        return
    for soort, plaatsen in plan(h).items():
        for x in plaatsen:
            voet = h.st.p(x, h.z, 0)
            MAAK[soort](Hek(B, lambda e, d, z: voet+Vector((e, -d, z))), h.g)


def snijwerk(binnen, h, betrouwbaarheid, klei=False):
    """Render en GLB: per soort één gaas, de rest zijn instanties."""
    for soort, plaatsen in plan(h).items():
        B = geo.Bouwer().kies("hek")
        MAAK[soort](Hek(B, lambda e, d, z: Vector((e, -d, z))), h.g)
        me = gaas("wachtrijhek_"+soort, B.v, klei)
        for x in plaatsen:
            ob = bpy.data.objects.new(me.name, me)
            ob["betrouwbaarheid"] = betrouwbaarheid
            bpy.context.scene.collection.objects.link(ob)
            ob.matrix_world = Matrix.Translation(h.st.p(x, h.z, 0))
            binnen[ob.name] = ob


def gaas(naam, vlakken, klei):
    mats = sorted({m for m, _ in vlakken})
    hoeken = [q for _, pts in vlakken for q in pts]
    tel, reeksen = 0, []
    for _, pts in vlakken:
        reeksen.append(range(tel, tel+len(pts)))
        tel += len(pts)
    me = bpy.data.meshes.new(naam)
    me.from_pydata(hoeken, [], [list(r) for r in reeksen])
    for m in mats:
        me.materials.append(bpy.data.materials["klei" if klei else m])
    for f, (m, _) in zip(me.polygons, vlakken):
        f.material_index = mats.index(m)
    polijst(me)
    return me
