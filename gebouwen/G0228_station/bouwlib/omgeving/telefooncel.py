"""E5.3 · openbare telefooncel op het halte-eiland, 1935–1939.

Lokale werktekening in mm, vloerpeil vanaf het trottoir. Deur vooraan (−Y),
de leidingbuizen langs de achterruit. Geheel draaibaar om het hart van #73.
Zie LOGBOEK en celletters voor bronkeuze en grenzen van de reconstructie.
"""
from math import cos, sin, pi, tau, radians
from mathutils import Vector

from .. import materialen as mat
from .celletters import band, bijschrift, druk, ovaal

LAK, RAND, KIT, NIK = "cel_lak", "cel_zoom", "cel_kit", "cel_nikkel"
BAK, EMAIL, LOOD, KOPER = "cel_bakeliet", "cel_email", "cel_ijzer", "cel_messing"
BLAUW, MELK, GLAS = "cel_kobalt", "cel_opaal", "cel_glas"
LETTER, ZOOM = "cel_letterglas", "cel_voetrand"
GRANIET, BETON, VILT, ROOD = "cel_granito", "cel_beton", "cel_vilt", "cel_alarm"


def materialen():
    import bpy
    if GLAS in bpy.data.materials:
        return
    mat.verf(LAK, (.51,.535,.55,1), (.11,.105,.094,1), .21, .29, metaal=.23)
    # Eigen microreliëf in de hamerslaglak, persmassa, verzinkt metaal en terrazzo.
    for naam,rgb,ruw,metaal,korrel,diep in (
        (RAND, (.31,.34,.36), .32,.47,0,0),
        (KIT, (.046,.043,.039), .67,0,0,0),
        (NIK, (.58,.56,.51), .215,.88,0,0),
        (BAK, (.013,.009,.007), .24,.03,260,.00007),
        (EMAIL, (.009,.012,.014), .18,.26,115,.00009),
        (LOOD, (.083,.083,.074), .46,.53,0,0),
        (KOPER, (.54,.345,.128), .32,.82,0,0),
        (BLAUW, (.0045,.012,.305), .048,0,0,0),
        (LETTER, (.80,.81,.76), .048,0,0,0),
        (MELK, (.83,.83,.76), .30,.02,0,0),
        (GRANIET, (.33,.28,.21), .46,0,210,.00021),
        (BETON, (.030,.028,.026), .48,0,118,.00063),
        (ZOOM, (.014,.014,.015), .42,0,161,.00032),
        (VILT, (.37,.335,.265), .91,0,317,.0007),
        (ROOD, (.26,.019,.008), .3,.03,0,0)):
        m = mat.effen(naam, (*rgb,1), ruw, metaal, gloed=.085 if naam == MELK else 0)
        if naam in (BLAUW, LETTER):
            # Gemeenschappelijk buitenoppervlak van de bovenruit. De zeefdruk
            # en de matte uitsparing verschillen in kleur onder dezelfde glans.
            b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
            b.inputs["IOR"].default_value = 1.5
            k = mat.K(m.node_tree)
            pos = k.n("ShaderNodeNewGeometry").outputs["Position"]
            golf = k.n("ShaderNodeTexNoise",ins={"Vector":pos,"Scale":4.6,"Detail":2}).outputs[0]
            normaal = k.n("ShaderNodeBump",ins={"Height":golf,"Strength":.18,"Distance":.00064}).outputs[0]
            k.nt.links.new(normaal,b.inputs["Normal"])
            m["zonder_tegel"] = True  # de golving niet als herhaalde losse tegels per kleur bakken
            continue
        if not korrel:
            continue
        b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED')
        k = mat.K(m.node_tree)
        pos = k.n("ShaderNodeNewGeometry").outputs["Position"]
        fijn = k.n("ShaderNodeTexNoise", ins={"Vector":pos,"Scale":korrel,"Detail":3}).outputs[0]
        if naam in (BETON,ZOOM):
            grof = k.n("ShaderNodeTexNoise",ins={"Vector":pos,"Scale":13,"Detail":5}).outputs[0]
            toon = k.mix(k.ramp(grof,.26,.74),tuple(.5*c for c in rgb)+(1,),tuple(1.75*c for c in rgb)+(1,))
            toon = k.mix(k.ramp(fijn,.71,.83),toon,(.19,.176,.151,1))
        elif naam == GRANIET:
            chip = k.n("ShaderNodeTexVoronoi", ins={"Vector":pos,"Scale":147,"Randomness":.95})
            tint = k.n("ShaderNodeSeparateXYZ", ins={0:chip.outputs["Color"]}).outputs[0]
            mix = k.mix(k.ramp(tint,.19,.82),(.07,.061,.05,1),(.67,.62,.49,1))
            toon = k.mix(k.ramp(chip.outputs[0],.30,.38),mix,(*rgb,1))
        else:
            toon = k.mix(k.ramp(fijn,.24,.8),tuple(c*.66 for c in rgb)+(1,),tuple(c*1.22 for c in rgb)+(1,))
        k.nt.links.new(toon,b.inputs["Base Color"])
        k.nt.links.new(k.n("ShaderNodeBump",ins={"Height":fijn,"Distance":diep,"Strength":.37}).outputs[0],b.inputs["Normal"])
        k.nt.links.new(k.math("ADD",ruw-.054,k.math("MULTIPLY",fijn,.11)),b.inputs["Roughness"])

    # Eén grensvlak per ruit. Recht doorvallend licht, Fresnel-reflectie en
    # zwakke golving. Geen tweede laag die bij afstand gaat flikkeren.
    m,k,b = mat._basis(GLAS)
    m.diffuse_color = (.84,.9,.91,.11)
    b.inputs["Base Color"].default_value = (.86,.91,.93,1)
    b.inputs["Roughness"].default_value = .053
    b.inputs["Metallic"].default_value = 1
    pos = k.n("ShaderNodeNewGeometry").outputs["Position"]
    golf = k.n("ShaderNodeTexNoise",ins={"Vector":pos,"Scale":5,"Detail":2}).outputs[0]
    normaal = k.n("ShaderNodeBump",ins={"Height":golf,"Strength":.14,"Distance":.003}).outputs[0]
    k.nt.links.new(normaal,b.inputs["Normal"])
    f = k.n("ShaderNodeFresnel",ins={"IOR":1.5,"Normal":normaal}).outputs[0]
    door = k.n("ShaderNodeBsdfTransparent",ins={0:(.953,.976,.973,1)}).outputs[0]
    uit = next(n for n in k.nt.nodes if n.type == 'OUTPUT_MATERIAL')
    k.nt.links.new(k.n("ShaderNodeMixShader",ins={0:k.math("MULTIPLY",f,1.35,klem=True),
                                                1:door,2:b.outputs[0]}).outputs[0], uit.inputs[0])


def rond(x, y, b, h, r, n):
    if not r:
        return [(x+sx*b/2,y+sy*h/2) for sx,sy in ((1,1),(-1,1),(-1,-1),(1,-1))]
    punten = []
    for i,(sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(n+1):
            t = (i+j/n)*pi/2
            punten.append((x+sx*(b/2-r)+r*cos(t), y+sy*(h/2-r)+r*sin(t)))
    return punten


class Cel:
    def __init__(self,B,m,stoep):
        self.B, self.m = B,m
        self.rijk = B.detail > 1 and B.rijk and not getattr(B,'web',False)
        self.s = -1 if m["deur_naar_station"] else 1
        self.hart = (m["x_m"],m["y_m"],stoep)
        self.b,self.d = 500*m["breedte_m"],500*m["diepte_m"]
        self.z = 1000*m["hoogte_m"]
        self.kwart = 0
        self.delen = {}

    def begin(self,naam):
        self.delen[naam] = self.B.merk()

    def punt(self,x,y,z):
        for _ in range(self.kwart):
            x,y = -y,x
        a,b,h = self.hart
        return (a+x*self.s*.001,b+y*self.s*.001,h+z*.001)

    def vlak(self,k,pts):
        self.B.vlak(k,[self.punt(*p) for p in pts])

    def doos(self,k,x,y,z,b,d,h):
        self.B.doos(k,*self.punt(x-b/2,y-d/2,z-h/2),*self.punt(x+b/2,y+d/2,z+h/2))

    def mantel(self,k,rijen,dicht=True):
        if dicht:
            self.vlak(k,reversed(rijen[0]))
        for a,b in zip(rijen,rijen[1:]):
            for j in range(len(a)):
                self.vlak(k,[a[j-1],a[j],b[j],b[j-1]])
        if dicht:
            self.vlak(k,rijen[-1])

    def afgerond(self,k,x,y,z,b,d,h,r=3,zoom=0,front=False):
        """Afgeronde hoeken en een omgezette of afgeronde rand."""
        a,l,t = (h,d,z) if front else (d,h,y)
        n = 5 if self.rijk else 1
        lagen = [(-l/2,0),(l/2,0)]
        if zoom and self.rijk:
            lagen = [(-l/2,zoom),(-l/2+.3*zoom,.3*zoom),(-l/2+zoom,0),
                     (l/2-zoom,0),(l/2-.3*zoom,.3*zoom),(l/2,zoom)]
        rijen = []
        for v,e in lagen:
            ring = rond(x,t,b-2*e,a-2*e,max(r-e,.15),n)
            rijen.append([(i,y-v,j) if front else (i,j,z+v) for i,j in ring])
        self.mantel(k,rijen)

    def draai(self,k,p,as_,profiel,n=24,dicht=True):
        """Draaiprofiel, lijst van (afstand, radius) vanaf p."""
        a = Vector(as_).normalized()
        u = a.orthogonal().normalized()
        v = a.cross(u)
        n = n if self.rijk else max(6,n//3)
        richting = [u*cos(i*tau/n)+v*sin(i*tau/n) for i in range(n)]
        self.mantel(k,[[Vector(p)+a*z+r*q for q in richting] for z,r in profiel],dicht)

    def buis(self,k,a,b,r,n=12):
        as_ = Vector(b)-Vector(a)
        self.draai(k,a,as_,[(0,r),(as_.length,r)],n)

    def lijn(self,k,punten,r,n=10):
        """Buig een doorlopende buis langs de hartlijn, zonder losse eindstukken."""
        p = list(map(Vector,punten))
        n = n if self.rijk else 6
        rijen = []
        u = (p[1]-p[0]).orthogonal().normalized()
        for i,q in enumerate(p):
            a = (p[min(i+1,len(p)-1)]-p[max(0,i-1)]).normalized()
            v = a.cross(u).normalized()
            u = v.cross(a)
            rijen.append([q+r*(u*cos(j*tau/n)+v*sin(j*tau/n)) for j in range(n)])
        self.mantel(k,rijen)

    def bout(self,x,y,z,r=3,as_=(0,-1,0)):
        if not self.rijk:
            return
        self.draai(NIK,(x,y,z),as_,[(0,r),(r*.34,r),(r*.5,r*.76)],12)
        if as_ == (0,-1,0):
            self.doos(KIT,x,y-r*.51,z,r*1.28,.13,r*.21)


    def onderbouw(self):
        self.begin("Voet en terrazzo")
        w,d = [1000*maat for maat in self.m["voet_m"]]
        self.afgerond(ZOOM,0,0,-40,w,d,100,14,4)
        self.afgerond(ZOOM,0,0,13,w-9,d-9,8,11,2)
        b,t = self.b,self.d
        self.mantel(BETON,[[(x,y,z) for x,y in rond(0,0,2*b+v,2*t+v,12,3)]
                            for z,v in ((16,134),(32,76),(52,38),(91,6),(137,-9))])
        self.afgerond(LOOD,0,0,139,2*b-11,2*t-11,8,8,2)
        self.afgerond(GRANIET,0,0,153,2*b-47,2*t-47,20,6,2)
        self.doos(NIK,0,-t+38,162,2*b-113,74,4)
        if self.rijk:
            for j in range(5):
                self.doos(LOOD,0,-t+17+j*9,164.5,2*b-138,2,1.2)
            for x in (-325,325):
                self.bout(x,-t+65,164,4,(0,0,1))
        self.begin("Hoekstijlen")
        for i in range(4):
            self.kwart = i
            w,v = (b,t) if i%2==0 else (t,b)
            self.afgerond(LAK,w-27,-v+27,(self.z+25)/2,54,54,self.z-261,5)
            if self.rijk:
                self.afgerond(RAND,w-18,-v, (self.z+31)/2,4,3,self.z-275,1)
                for z in (202,360,1220,2140,2290):
                    self.bout(w-30,-v,z,2.4)
                if i:
                    self.doos(RAND,0,-v+48,186,2*w-110,16,45)
            if i:
                self.doos(LAK,0,-v+25,226,2*w-108,42,165)
                self.doos(RAND,0,-v+22,305,2*w-108,51,9)
                self.doos(LOOD,0,-v+25,145,2*w-109,44,4)
        self.kwart = 0

    def gevel(self,i,letters):
        deur = i == 0
        self.kwart = i
        self.begin(("Deur","Zijruit rechts","Achterruit","Zijruit links")[i])
        w,d = (self.b,self.d) if i%2==0 else (self.d,self.b)
        a = w-(138 if deur else 54)
        y = -d+24
        z1 = self.z-410
        if deur:
            self.afgerond(LAK,0,y,244,2*w-116,41,150,3)
            for s in (-1,1):
                self.afgerond(LAK,s*(a+40),y,1309,80,42,1982,3)
            self.doos(LAK,0,y,2266,2*a,40,68)
            self.doos(KIT,0,y,2304,2*w-116,33,8)
            self.doos(RAND,0,y,314,2*a,46,10)
            self.greep(y,a)
        else:
            self.doos(LAK,0,y,315,2*a,35,12)
            self.doos(LAK,0,y,2325,2*a,41,20)
        # 4 velden, 3 smalle tussenregels. Achter twee leidingbuizen, geen middenstijl.
        for j in range(4):
            z = 312+(z1-312)*(j+1)/4
            vorig = 312+(z1-312)*j/4
            top = z-13
            onder = vorig+(13 if j else 7)
            if not (deur and j == 3):
                self.afgerond(LAK,0,y,z,2*a,34,26,3,1.6,True)
                if self.rijk:
                    self.doos(RAND,0,y-17,z-5,2*a-4,2,6)
            else:
                self.doos(LAK,0,y,z+4.5,2*a,40,35)
            self.vlak(GLAS,[(-a,y,onder),(a,y,onder),(a,y,top),(-a,y,top)])
            if self.rijk:
                for s in (-1,1):
                    self.doos(RAND,s*(a-5),y,(onder+top)/2,10,24,top-onder)
                    self.doos(KIT,s*(a-11),y,(onder+top)/2,3,9,top-onder)
                for v in (onder+2,top-2):
                    self.doos(KIT,0,y,v,2*a-25,10,4)
                    self.doos(RAND,0,y-5,v,2*a-25,9,2)
        if deur and self.rijk and self.m["telegrammen"]:
            regels = list(bijschrift())
            schaal = 405/max(x for p in regels for x,z in p)
            for p in regels:
                self.vlak(MELK,[(a-429+x*schaal,y-1.6,1663+z*schaal) for x,z in p])

        # Afzonderlijke deurruit met kleinere bedrukking. Geen opgeplakte tekst.
        laag,hoog = (2062,2232) if deur else (z1+13,2315)
        for inkt,p in letters:
            self.vlak(BLAUW if inkt else LETTER,
                      [((x/510-1)*a,y,hoog-v/300*(hoog-laag)) for x,v in reversed(p)])
        for s in (-1,1):
            self.doos(RAND,s*(a-1.5),y,(laag+hoog)/2,3,19,hoog-laag)
        self.kwart = 0

    def greep(self,y,a):
        x,z = -a-42,1176
        for s in (-1,1):
            punten = [(x,y+20*s,z-77),(x,y+55*s,z-77)]
            for j in range(1,9):
                f = j*pi/16
                punten.append((x,y+s*(55+35*sin(f)),z-42-35*cos(f)))
            punten += [(u,v,2*z-w) for u,v,w in reversed(punten)]
            self.lijn(NIK,punten,8.5,20)
            for h in (z-77,z+77):
                self.buis(RAND,(x,y+20*s,h),(x,y+26*s,h),13)
            self.draai(NIK,(x,y,z),(0,s,0),[(21,13),(25,13),(27,10),(33,10)],24)
        self.doos(LOOD,x,y-33.2,z,2,1,11)
        self.buis(LOOD,(x-1,y-34,z+2),(x-1,y-33,z+2),2.6)
        for v in (348,2125):
            for dz in (-47,47):
                self.doos(RAND,396+(-17 if dz<0 else 17),-502,v+dz,34,9,75)
                for q in (-25,25):
                    self.bout(396+(-24 if dz<0 else 24),-506.5,v+dz+q)
            self.draai(RAND,(396,-508,v),(0,0,1),[(-91,7),(-88,11),(-3,11),(-2,9),
                        (2,9),(3,11),(88,11),(91,7)],20)
            self.buis(NIK,(396,-508,v-2),(396,-508,v+2),10)

    def dak(self):
        self.begin("Zinken kap en druiprand")
        z,b,d = self.z,self.b,self.d
        self.afgerond(LOOD,0,0,z-115,2*b+18,2*d+18,14,8,2)
        self.afgerond(RAND,0,0,z-108,2*b+43,2*d+43,11,15,2)
        lagen = [(-105,21),(-100,22),(-44,22),(-29,19),(-17,11),(-9,0),(-5,-14),(-6,-105)]
        self.mantel(LAK,[[(x,y,z+dz) for x,y in rond(0,0,2*(b+e),2*(d+e),17,5 if self.rijk else 1)]
                         for dz,e in lagen])
        self.afgerond(LOOD,0,0,z-4,b*1.45,d*1.49,6,13,2)
        self.afgerond(RAND,0,0,z-2,b*1.4,d*1.44,4,10,1)
        self.doos(VILT,0,0,z-129,2*b-89,2*d-115,30)
        self.doos(LAK,0,-d+23,z-130,2*b-108,45,24)
        self.doos(NIK,0,-d,z-134,2*b-110,8,9)
        self.begin("Plafondlicht")
        self.draai(LAK,(0,0,z-142),(0,0,-1),[(0,133),(11,137),(16,129),(25,124)],40)
        self.draai(MELK,(0,0,z-166),(0,0,-1),[(0,120),(20,119),(32,107),(40,82),(44,40)],40)
        if self.rijk:
            self.draai(RAND,(0,0,z-158),(0,0,-1),[(0,128),(6,129),(11,123)],40)
            for j in range(3):
                t = j*tau/3
                self.bout(129*cos(t),129*sin(t),z-157,4,(cos(t),sin(t),0))
            self.buis(RAND,(0,121,z-151),(0,389,z-151),7)
            self.afgerond(RAND,0,386,z-157,294,57,38,7,3)
            for i in range(4):
                self.kwart = i
                for x in (-337,337):
                    self.bout(x,-(self.b if i%2 else self.d)-22,2391,4)
            self.kwart = 0


    def tekst(self,k,x,y,z,tekst,breedte,hoogte):
        """Alleen voor de kleine cijferplaat en vervangbare opschriften binnen."""
        if not self.rijk:
            return
        import bpy
        t = bpy.data.curves.new("cel_proefletter","FONT")
        ob = bpy.data.objects.new("cel_zetsel",t)
        try:
            t.body,t.resolution_u,t.fill_mode = tekst,4,'FRONT'
            me = ob.to_mesh()
            pts = [v.co for v in me.vertices]
            x0,x1 = min(p.x for p in pts),max(p.x for p in pts)
            z0,z1 = min(p.y for p in pts),max(p.y for p in pts)
            for tri in me.loop_triangles:
                self.vlak(k,[(x+breedte*((pts[i].x-x0)/(x1-x0)-.5),y,
                              z+hoogte*((pts[i].y-z0)/(z1-z0)-.5)) for i in tri.vertices])
        finally:
            ob.to_mesh_clear()
            bpy.data.objects.remove(ob)
            bpy.data.curves.remove(t)

    def leidingwerk(self):
        self.begin("Buizen en kabelkasten")
        for x in (-109,109):
            self.buis(RAND,(x,406,164),(x,406,2306),15,24)
            self.afgerond(RAND,x,390,273,92,81,132,11,4,True)
            self.afgerond(LAK,x,344,273,89,13,121,10,3,True)
            if self.rijk:
                for z in (164,187,344,1110,1638,2210):
                    self.draai(NIK,(x,406,z),(0,0,1),[(0,19),(4,21),(11,19),(13,19)],20)
                for s in (-1,1):
                    self.doos(RAND,x+s*29,364,273,6,38,132)
                    for h in (233,313):
                        self.bout(x+s*30,337,h,3.8)
                self.afgerond(RAND,x,333,270,42,9,38,5,2,True)
                self.bout(x,328,270,5)
                self.draai(RAND,(x,406,163),(0,0,1),[(0,31),(6,31),(8,23)],16)
                for u in (-24,24):
                    self.bout(x+u,406,169,3,(0,0,1))
        self.begin("Bagagerek")
        for x in (-111,111):
            self.lijn(RAND,[(x,403,379),(x,361,401),(x,191,401)],8)
            self.buis(RAND,(x,393,348),(x,226,396),5)
        for j in range(5):
            y = 193+j*42
            self.buis(NIK,(-210,y,415),(210,y,415),6,16)
        self.begin("Schrijfblad")
        self.afgerond(LAK,16,269,1027,304,294,13,9,3)
        self.afgerond(RAND,16,269,1035,300,290,5,8,1.3)
        self.doos(LAK,16,128,1001,288,9,40)
        for x in (-109,109):
            self.doos(RAND,x,266,1002,12,289,37)
            self.buis(RAND,(x,401,943),(x,307,990),7)
            self.bout(x,123,1002,5)
        self.begin("Alarmbord")
        self.afgerond(NIK,0,378,1986,298,11,130,6,2,True)
        self.afgerond(ROOD,0,371,1986,289,4,121,4,1,True)
        for i,s in enumerate(("brandweer","politie","eerste hulp")):
            self.tekst(MELK,-53,368,2019-i*33,s,129 if i!=1 else 81,20)
        if self.rijk:
            self.doos(MELK,27,368,1986,1,1,94)
            # Nummerstroken leeg laten. Plaatselijke nummers zijn niet aangetoond.
            for j in range(3):
                self.doos(KOPER,79,368.2,2004-j*33,83,.7,1)
            for x in (-135,135):
                for z in (1938,2034):
                    self.bout(x,369,z)

    def schijf(self,x,y,z):
        self.begin("Draaischijf")
        as_ = (0,-1,0)
        self.draai(BAK,(x,y,z),as_,[(0,54),(7,54),(12,52),(14,48)],52)
        self.draai(MELK,(x,y-14,z),as_,[(0,46),(1,46)],52)
        n = 20 if self.rijk else 8
        gaten = []
        for i in range(10):
            t = radians(53+i*29)
            a,b = x+34*cos(t),z+34*sin(t)
            self.tekst(EMAIL,a,y-15.35,b,str((i+1)%10),4 if i==0 else 6.1,9)
            gaten.append(ovaal(a,b,8.35,8.35,n))
        # De tien gaten en de naaf zijn werkelijk uit de vernikkelde plaat gesneden.
        lussen = [ovaal(x,z,46.6,46.6,n*3),ovaal(x,z,21,21,n*2)] + gaten
        for vol,vlak in druk(lussen):
            if vol:
                self.vlak(NIK,[(u,y-22.8,v) for u,v in vlak])
                if self.rijk:
                    self.vlak(NIK,[(u,y-19.2,v) for u,v in reversed(vlak)])
        for i,lus in enumerate(lussen):
            if i:
                lus.reverse()
            self.mantel(NIK,[[(u,y-d,v) for u,v in lus] for d in (19.2,22.8)],False)
        self.draai(BAK,(x,y-15,z),as_,[(0,21),(9,21),(11,18),(12,16)],40)
        self.buis(NIK,(x,y-27,z),(x,y-28,z),14,36)
        self.buis(EMAIL,(x,y-28,z),(x,y-29,z),12.5,36)
        self.tekst(MELK,x,y-29.4,z,"PTT",14,5.8)
        self.lijn(NIK,[(x+45,y-8,z-26),(x+45,y-26,z-26),(x+27,y-26,z-17)],3.3,12)

    def toestel(self):
        """Münzfernsprecher 28c naar de replica. Bovenin een schuine muntinworp,
        links haak en hoorn, onder rechts de vernikkelde teruggaveklep."""
        self.begin("Munttoestel")
        self.afgerond(RAND,21,375,1373,312,35,521,26,6,True)
        # Lichte rug tussen de leidingen in de twee glasnegatieven (vorm C).
        self.afgerond(LAK,0,394,1373,194,12,513,10,3,True)
        self.afgerond(LOOD,21,349,1373,314,21,516,28,5,True)
        self.afgerond(EMAIL,21,297,1373,312,103,515,26,15,True)
        self.afgerond(EMAIL,21,253,1373,298,22,497,23,10,True)
        self.afgerond(NIK,21,238,1569,191,10,68,6,2,True)
        self.afgerond(MELK,21,232,1569,185,3,62,3,1,True)
        self.tekst(EMAIL,21,230,1585,"RIJKSTELEFOON",109,10.5)
        self.tekst(EMAIL,21,230,1554,"LOCALE GESPREKKEN",105,7.2)
        self.doos(ROOD,21,230,1570,163,.6,1.3)
        for s in (-1,1):
            a = 21+s*100
            self.afgerond(MELK,a,239,1474,73,7,24,6,2,True)
            self.tekst(EMAIL,a,235,1474,"INWORP" if s<0 else "TERUG",32,7)
            for u in (-30,30):
                self.bout(a+u,235.5,1474,2)
        for x,z in ((-92,1378),(25,1248),(139,1438)):
            self.draai(KOPER,(x,242,z),(0,-1,0),[(0,9),(3,9),(5,7.6)],20)
            self.doos(BAK,x,236,z,2,2,8)
            self.buis(BAK,(x,237,z+3),(x,235,z+3),2)
        self.schijf(21,242,1474)

        self.begin("Muntkop en teruggave")
        self.afgerond(EMAIL,70,297,1634,126,87,18,8,3)
        self.mantel(BAK,[[(u,v,h) for u,v in rond(70,y,109,d,4,3)]
                         for h,y,d in ((1641,295,75),(1690,307,29))])
        for i in range(3):
            y,z = 264+i*9,1657+i*13
            self.doos(NIK,96,y,z,40,9,10)
            self.doos(KIT,96,y-4.8,z+1,31,2,4.5)
            self.doos(NIK,43,y-1,z,33,3,1.35)
        self.mantel(NIK,[[(u,229-v,z) for u,v in rond(104,0,w,d,7,3)] for z,w,d in
                         ((1236,76,45),(1240,82,47),(1311,66,34),(1332,50,29))])
        self.afgerond(NIK,104,209,1286,66,12,85,9,3,True)
        self.afgerond(BAK,104,201,1286,58,8,72,8,3,True)
        self.doos(NIK,104,193,1251,52,16,4)
        self.buis(NIK,(74,199,1323),(134,199,1323),4)
        self.tekst(MELK,104,196.6,1297,"Geld",32,12)
        self.tekst(MELK,104,196.6,1280,"terug",37,13)
        for x in (82,126):
            self.bout(x,196.8,1261,2.1)

def bouw_cel(B,m,stoep):
    materialen()
    c = Cel(B,m,stoep)
    letters = band(c.rijk)
    c.onderbouw()
    for i in range(4):
        c.gevel(i,letters)
    c.dak()
    c.leidingwerk()
    c.toestel()
    from . import celbeslag
    celbeslag.hoorn(c)
    celbeslag.dranger(c)
    return c
