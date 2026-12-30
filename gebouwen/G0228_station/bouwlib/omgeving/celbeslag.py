"""Telefooncel E5.3. De hoorn van de 28c en het beslag van de deur. Maten in mm."""
from math import sin, cos, tau, pi, sqrt, hypot, radians, atan2
from mathutils import Vector
from mathutils.geometry import interpolate_bezier
from .. import materialen as mat
from .celletters import ovaal, druk

HARS, KAP, KOORD, TULE, GAT = 'cel_hoorn','cel_dop','cel_linnen','cel_rubber','cel_holte'
STAAL, NIK, ZWART, DRAAD = 'cel_zoom','cel_nikkel','cel_ijzer','cel_messing'


def materialen():
    """Persmassa met een warmbruine breuktoon en sporen van aanraken op de greep."""
    import bpy
    if HARS in bpy.data.materials:
        return
    mat.effen(GAT,(.0014,.0011,.001,1),.85)
    mat.effen(TULE,(.016,.014,.013,1),.56)
    for naam,rgb,ruw in [(HARS,(.013,.0085,.0067),.205),(KAP,(.009,.0065,.0053),.254),
                         (KOORD,(.027,.023,.019),.72)]:
        m=mat.effen(naam,(*rgb,1),ruw,0)
        b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        a=mat.K(m.node_tree)
        p=a.n("ShaderNodeNewGeometry").outputs["Position"]
        def ruis(pos,maat):
            return a.n("ShaderNodeTexNoise",ins={"Vector":pos,"Scale":maat,"Detail":3.5,"Roughness":.62}).outputs[0]
        fijn=ruis(p,2450)
        vlok=ruis(p,196)
        patina=ruis(p,43)
        b.inputs['IOR'].default_value=1.57
        if naam==KOORD:
            # Fijne kruising van twee draadrichtingen. Het hoofdreliëf is geometrie.
            draai=a.n("ShaderNodeVectorRotate",{"rotation_type":"Y_AXIS"},{"Vector":p,"Angle":.68}).outputs[0]
            draden=a.n("ShaderNodeTexWave",{"bands_direction":"X"},{"Vector":draai,"Scale":688,"Distortion":2.1}).outputs[0]
            hoogte=a.mix(.39,draden,fijn)
            hoogte=a.n('ShaderNodeRGBToBW',ins={0:hoogte}).outputs[0]
            kleur=a.mix(hoogte,(.009,.008,.007,1),(.055,.042,.03,1))
            diepte=.00019
        else:
            vlak=a.ramp(patina,.29,.72)
            basis=a.mix(vlok,(.0038,.0028,.0022,1),(.022,.013,.008,1))
            kleur=a.mix(a.math('MULTIPLY',.48,vlak),basis,(*rgb,1))
            hoogte=a.math('ADD',fijn,a.math('MULTIPLY',.34,vlok))
            diepte=.000021
            b.inputs['Coat Weight'].default_value=.085
            b.inputs['Coat Roughness'].default_value=.19
        a.nt.links.new(kleur,b.inputs["Base Color"])
        a.nt.links.new(a.math("ADD",ruw-.095,a.math("MULTIPLY",patina,.19)),b.inputs["Roughness"])
        bump=a.n("ShaderNodeBump",ins={"Height":hoogte,"Distance":diepte,"Strength":.36})
        a.nt.links.new(bump.outputs[0],b.inputs["Normal"])


def klankplaat(c,p,as_,diep,r,mond):
    """Een open geboorde plaat. Achter de ronde boringen ligt de donkere membraanruimte."""
    x=Vector(as_).normalized()
    u=Vector((0,1,0))
    v=x.cross(u)
    at=lambda a,b,h:Vector(p)+x*h+u*a+v*b
    ringen=[(1,0,1.58)]
    ringen+= [(6,4.23,1.28),(12,8.0,1.19)] if mond else [(6,4.75,1.48)]
    rij=[ovaal(0,0,r,r,44)]
    for aantal,straal,d in ringen:
        for i in range(aantal):
            hoek=tau*(i+.25)/aantal
            rij.append(ovaal(straal*cos(hoek),straal*sin(hoek),d,d,12))
    for vol,vlak in druk(rij):
        if vol:c.vlak(KAP,[at(a,b,diep) for a,b in vlak])
    for gat in rij[1:]:
        mx,my=(sum(pt[j] for pt in gat)/len(gat) for j in (0,1))
        c.mantel(HARS,[[at(mx+(a-mx)*f,my+(b-my)*f,diep+h) for a,b in gat]
                        for h,f in ((0,1),(-.28,.85),(-1.9,.85))],False)
    c.draai(GAT,p,x,[(diep-2.95,r+.15),(diep-2.06,r+.15)],36)


def capsule(c,mond):
    p,as_=((-215,292,1283),(1,0,.255)) if mond else ((-218,292,1476),(1,0,-.126))
    # Verschillende rondingen bij oor en mond, mate van profilering naar het aanzicht M 28c.
    if not c.rijk:
        c.draai(HARS,p,as_,[(0,10),(9,24),(24,31),(36,32),(39,30),(44,33),(51,31),
                             (60 if mond else 52,22)],36)
        return
    if mond:
        romp=[(0,7),(1,13),(4,19),(10,24.5),(16,28),(22,30.2),(27,31.25),(32,31.4),
              (33,31.8),(35.2,31.75),(35.7,30.6),(37.4,30.6),(39,31.2),(43,30.4),(46,28)]
        rand=[(37.1,30.85),(37.8,32),(39,32.8),(41.5,32.8),(42.5,31.7),(43,31.6),
              (43.8,32.7),(46,32.7),(47.8,31.7),(50,29.3),(53,26.5),(56,25.3),
              (59,25.45),(61,26.3),(63,26.6),(64.8,25.7),(65.7,24),(65.3,22.4),(64,21.2),
              (60,20.1),(56.4,18.3),(53,15.4),(51,12),(50.5,11.3)]
    else:
        romp=[(0,7),(1.2,13),(3,17),(5,20.4),(9,24.6),(15,27.8),(22,29.7),
              (27,30.1),(29,30.2),(30.2,31),(31.6,31),(32.1,29.85),(34,29.85),(37,30.2),(39,29)]
        rand=[(33.7,30),(34,31),(35.2,32.1),(37.8,32.2),(38.7,31.55),(39.4,31.55),
              (40,32.45),(43,32.6),(46,32.45),(48.8,31.5),(51,29.4),(52.35,27.4),
              (53.2,24.5),(53.4,22.25),(52.85,20.4),(51.2,18.9),(48.1,16.75),
              (45.7,14.3),(44,11.2),(43.6,9.5)]
    c.draai(HARS,p,as_,romp,48)
    c.draai(KAP,p,as_,rand,56,False)
    z,r=rand[-1]
    klankplaat(c,p,as_,z,r,mond)
    j=35.9 if mond else 32.3
    r=30.89 if mond else 30.13
    c.draai(GAT,p,as_,[(j,r),(j+1.18,r)],48,False)


def hoorn(c):
    materialen()
    c.begin("Ophanghaak")
    c.afgerond(ZWART,-143,292,1549,28,44,43,6,2)
    c.afgerond(NIK,-158,292,1549,7,30,24,3,1)
    # De haak steekt door het hangoog boven aan het oorstuk.
    c.lijn(NIK,[(-155,292,1548),(-164,292,1548),(-174,292,1539),(-179,292,1537),
                (-198,292,1537),(-203,292,1538.5),(-208,292,1547)],4.5,16)
    c.begin("Bakelieten greep")
    # Afgeplat, aan beide uiteinden uitlopend. De duimzijde buigt terug bij de hals.
    profiel=[(1282,-194,12,15),(1287,-197,20,20),(1295,-201,20.4,20.2),(1304,-206,18,18.5),
             (1314,-211,15.8,16.7),(1326,-215,13.7,15.8),(1347,-218,12.9,15.2),
             (1374,-219.7,12.6,15),(1400,-219,12.9,15.4),(1424,-216.5,13.7,15.9),
             (1440,-213,15.1,16.6),(1450,-208.5,17.1,17.6),(1458,-203,19.7,19.7),
             (1468,-197,20,20.7),(1476,-193,13,16)]
    rijen=[]
    for i,(a,b) in enumerate(zip(profiel,profiel[1:])):
        if not c.rijk and i%2:continue
        links,rechts=profiel[max(0,i-1)],profiel[min(len(profiel)-1,i+2)]
        for t in ((0,.5) if c.rijk else (0,)):
            z,x,bx,by=[y+(v-l)*t/2+(2*l-5*y+4*v-w)*t*t/2+(3*(y-v)+w-l)*t**3/2
                       for l,y,v,w in zip(links,a,b,rechts)]
            n=24 if c.rijk else 10
            rijen.append([(x+bx*cos(j*tau/n),292+by*sin(j*tau/n),z) for j in range(n)])
    c.mantel(HARS,rijen)
    c.begin("Luisterdop")
    capsule(c,False)
    c.draai(ZWART,(-187,292,1499),(0,0,1),[(0,6),(6,7),(8,6),(11,4.2),(21,4.2)],20)
    n=32 if c.rijk else 12
    c.lijn(NIK,[(-187,292+11.5*sin(tau*i/n),1532.55-11.5*cos(tau*i/n)) for i in range(n+1)],2.55,12)
    c.begin("Spreekdop")
    capsule(c,True)
    c.begin("Trekontlasting")
    c.draai(TULE,(-188,292,1267),(0,0,-1),[(0,9),(6,11.2),(9,11.1),(11,9.6),(14,9.6),
              (15,8.3),(32,5.3),(38,5.2),(40,4.4)],24)
    if c.rijk:
        for i in range(5):
            r=5.8+i*.72
            c.draai(TULE,(-188,292,1230+4.4*i),(0,0,1),[(0,r-.5),(.6,r),(2,r),(2.6,r-.32)],20,False)
    c.begin("Omvlochten snoer")
    punten=[]
    for a,b,d,e in (
            ((-188,292,1228),(-189,287,1009),(-280,218,702),(-183,223,671)),
            ((-183,223,671),(-99,227,642),(-168,310,924),(-155,326,1034)),
            ((-155,326,1034),(-149,332,1085),(-114,341,1078),(-114,341,1128))):
        punten.extend(interpolate_bezier(Vector(a),Vector(b),Vector(d),Vector(e),33 if c.rijk else 11)[bool(punten):])
    c.lijn(KOORD,punten,3.8,12)
    c.draai(ZWART,(-114,341,1105),(0,0,1),[(0,6),(7,9),(21,9)],14)


# De H-as loopt door beide scharnierpennen. A is de veeras onder de dakstijl,
# B de pen op het deurblad. Alle draaipunten in mm, gezien van boven.
H=(396,-508)
A=(265,-390)
B=(66,-433)
L1,L2=220,250


def stand(hoek):
    """Stand van de twee starre armen. Hoek in radialen, 0 = dicht."""
    x,y=B[0]-H[0],B[1]-H[1]
    bx=H[0]+x*cos(hoek)-y*sin(hoek)
    by=H[1]+x*sin(hoek)+y*cos(hoek)
    dx,dy=bx-A[0],by-A[1]
    d=hypot(dx,dy)
    assert abs(L1-L2)<d<L1+L2
    p=(L1**2-L2**2+d*d)/(2*d)
    v=sqrt(L1**2-p*p)
    jx=A[0]+(p*dx+v*dy)/d
    jy=A[1]+(p*dy-v*dx)/d
    return (jx,jy),(bx,by),atan2(jy-A[1],jx-A[0]),atan2(jy-by,jx-bx)


def dranger(c):
    c.begin("Vast drangerhuis")
    # Brug tegen de vaste bovendorpel, in de voeg tussen glas en plafond.
    c.afgerond(STAAL,212,-398,2301,216,88,10,6)
    # Omgezette lip boven de kier. Ruim 2 mm vrij van het rubber op de deur.
    c.afgerond(STAAL,212,-429,2306,198,23,11,3)
    c.afgerond(STAAL,212,-449,2313,198,48,6,3)
    c.afgerond(ZWART,212,-391,2280,202,65,41,12,4)
    c.afgerond(STAAL,212,-391,2296,206,69,6,12)
    c.draai(ZWART,(*A,2250),(0,0,1),[(0,14),(6,21),(11,24),(27,25)],24)
    if c.rijk:
        for x in (132,292):
            for y in (-362,-434):
                c.bout(x,y,2296,4,(0,0,-1))
        c.draai(DRAAD,(112,-391,2278),(-1,0,0),[(0,7),(4,7),(6,5)],20)
        c.doos(ZWART,105.8,-391,2278,.65,6,1)
    j,b,_,_=stand(0)
    # Schoen op het 68 mm hoge staal boven de deurruit.
    c.begin("Deurschoen")
    c.afgerond(STAAL,66,-452,2268,76,9,47,5,1.2,True)
    c.afgerond(STAAL,66,-437.5,2257,32,38,12,6,1.2)
    c.draai(NIK,(*b,2216),(0,0,1),[(0,9),(3,10),(5,7),(34,7),(39,10)],20)
    if c.rijk:
        for x in (40,92):
            for z in (2256,2279):
                c.bout(x,-448,z,3,(0,1,0))
    def arm(p,z,breedte):
        a,b=p
        x,y=j
        d=hypot(x-a,y-b)
        u,v=(x-a)/d,(y-b)/d
        def punt(l,r,h):return a+u*l-v*r,b+v*l+u*r,z+h
        lagen=[]
        for h,af in ([(-5,1),(-4,0),(4,0),(5,1)] if c.rijk else [(-5,0),(5,0)]):
            lagen.append([punt(l,r,h) for l,r in [(0,af-breedte),(d,-7+af),(d,7-af),(0,breedte-af)]])
        c.mantel(STAAL,lagen)
        for q in (p,j):
            c.draai(STAAL,(*q,z),(0,0,1),[(-6,10),(-5,12),(5,12),(6,10)],20)
    c.begin("Veerarm")
    arm(A,2243,10)
    c.draai(NIK,(*A,2233),(0,0,1),[(0,9),(3,10),(4,7),(22,7)],16)
    c.draai(NIK,(*j,2216),(0,0,1),[(0,8),(3,9),(4,6),(34,6),(35,9),(38,8)],20)
    c.begin("Trekstang")
    arm(b,2227,8)
    if c.rijk:
        dx,dy=(j[0]-b[0])/L2,(j[1]-b[1])/L2
        c.draai(ZWART,(b[0]+dx*67,b[1]+dy*67,2227),(dx,dy,0),[(0,9),(3,10),(53,10),(56,9)],12)
        for q in (54,124):
            c.draai(NIK,(b[0]+dx*q,b[1]+dy*q,2227),(dx,dy,0),[(0,11.2),(9,11.2)],6)
