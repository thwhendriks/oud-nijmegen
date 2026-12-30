"""B6-02. De zaak van 1926 achter het bestaande glas van A5.4.

Marmeren vloer, gelegenheid tot zelf scheren en parfumerie volgens PGNC
30 april 1926. De doorbraak, meubels en hun plaats blijven herroepbaar.
Het peiljaar en de inrichting na mei 1936 zijn onzeker. Geen extra uitgang.
"""
from math import pi,cos,sin
from . import geo, interieur_detail
NAAM="herenkapsalon"
OUD=("toilet west","toilet oost")
OPTIES=dict(aan=True,betrouwbaarheid="C",verbinding=True,inrichting=True)
W,O=-21.100,-15.500
G=2.2596
V,A=G+.100,6.304
Z,H=.640,6.026
RAAM,DEUR=-19.90,-16.80
DAM=(-15.881,4.565,5.090)
MARMER="marmer_legblad"
HOUT="eiken_licht"
DUISTER="eiken_donker"
BESLAG="beslag"
IJZER="ijzer"

def stoffen():
    from . import materialen
    for naam,rgb,r,m in (
        ("salon_spiegel",(.73,.76,.75),.075,.95),
        ("salon_leer",(.112,.048,.024),.52,0),
        ("salon_steen",(.133,.150,.140),.37,0),
        ("salon_email",(.736,.723,.637),.22,.08),
        ("salon_amber",(.189,.062,.015),.18,.21),
        ("salon_groen",(.038,.142,.118),.21,.17),
        ("salon_doek",(.679,.649,.586),.87,0)):
        materialen.effen(naam,(*rgb,1),r,m)

def polijst(objecten):
    """Gemiddelde normalen op gebogen delen, zonder de UV's of de vlakvolgorde te wijzigen."""
    if NAAM not in objecten:return
    me=objecten[NAAM].data
    stoffen={"salon_leer","salon_amber","salon_groen","salon_email","salon_doek",BESLAG,IJZER,"staal"}
    groepen={}
    normalen=[(0,0,0)]*len(me.loops)
    for f in me.polygons:
        if me.materials[f.material_index].name not in stoffen:continue
        f.use_smooth=True
        n=f.normal.copy()
        for i in f.loop_indices:
            sleutel=(f.material_index,tuple(me.vertices[me.loops[i].vertex_index].co))
            groepen.setdefault(sleutel,[]).append((i,n))
    for groep in groepen.values():
        for i,n in groep:
            v=n.copy()
            for j,m in groep:
                if i!=j and n.dot(m)>.758:v+=m
            normalen[i]=v.normalized()
    me.normals_split_custom_set(normalen)
    me.update()


class Werk:
    """Vaste groepnamen voor de afzonderlijke controle van blad, interieur en doorgang."""
    def __init__(self,B):
        self.b=B
        self.fijn=B.detail>1 and B.rijk
    def blok(self,m,x,X,y,Y,z,h):
        self.b.doos(m,x,y,z,X,Y,h)
    def profiel(self,m,as_,hart,rij,rek=1):
        maat=max(r for _,r in rij)
        n=(72 if self.fijn else 28) if maat>.085 else (28 if self.fijn else 14)
        lagen=[]
        for d,r in rij:
            laag=[]
            for j in range(n):
                t=2*pi*j/n
                a=list(hart)
                for k,v in enumerate((d,r*cos(t),r*sin(t)*rek)):
                    a[(as_+k)%3]+=v
                laag.append(a)
            lagen.append(laag)
        self.b.vlak(m,lagen[0][::-1])
        for a,b in zip(lagen,lagen[1:]):
            for i in range(len(a)):self.b.vlak(m,[a[i-1],a[i],b[i],b[i-1]])
        self.b.vlak(m,lagen[-1])
    def staf(self,m,a,b,r):
        interieur_detail.buis(self.b,m,[a,b],r,24 if self.fijn else 10)
    def kussen(self,x,X,y,Y,z,h):
        # Dezelfde hoekharten over de hele hoogte. Twee afgeronde randen om de band.
        lagen=[]
        n=6 if self.fijn else 3
        k=.032
        s=.018
        for op in (False,True):
            for j in range(n+1):
                u=pi*.5*(1-j/n if not op else j/n)
                v=(h-s+s*sin(u)) if op else (z+s-s*sin(u))
                r=k-s*(1-cos(u))
                ring=[]
                for l,(a,b) in enumerate(((X-k,y+k),(X-k,Y-k),(x+k,Y-k),(x+k,y+k))):
                    for i in range(n+1):
                        t=pi*.5*(l-1+i/n)
                        ring.append((a+r*cos(t),b+r*sin(t),v))
                lagen.append(ring)
        self.b.vlak("salon_leer",lagen[0][::-1])
        for a,b in zip(lagen,lagen[1:]):
            for i in range(len(a)):self.b.vlak("salon_leer",[a[i-1],a[i],b[i],b[i-1]])
        self.b.vlak("salon_leer",lagen[-1])


def vloer(w):
    # Gesloten voegbed en afgepaste marmerplaten binnen een donkere kaderstrook.
    b=w.blok
    b("salon_steen",W,O,V,A,Z-.040,Z-.004)
    for x,X,y,Y in ((W,O,V,V+.16),(W,O,A-.16,A),(W,W+.16,V+.16,A-.16),(O-.16,O,V+.16,A-.16)):
        b("salon_steen",x,X,y,Y,Z-.004,Z)
    for j in range(8):
        for i in range(12):
            x=W+.16+i*.44
            y=V+.16+j*(A-V-.32)/8
            x1,y1=x+.44,y+(A-V-.32)/8
            b(MARMER,x+.001,x1-.001,y+.001,y1-.001,Z-.004,Z)
    b("kalk",W,O,V,A,H,H+.065)

LIJSTEN=[(0,.124,"salon_steen",.022),(.124,.143,MARMER,.026),
         (.97,1.005,DUISTER,.025),(1.005,1.024,HOUT,.029),
         (H-Z-.126,H-Z-.091,HOUT,.034),(H-Z-.091,H-Z-.044,"kalk",.052),
         (H-Z-.044,H-Z,"kalk",.084)]

def afwerking(w,verbinding):
    """De uitstekende lijsten eindigen koud tegen elkaar. De plint loopt onder het raam door."""
    x,y,Y=DAM
    l,r=-18.390,-18.220
    for z,h,m,d in LIJSTEN:
        def strook(a,b,c,e):
            assert b>a and e>c
            w.blok(m,a,b,c,e,Z+z,Z+h)
        # Aan beide koppen komt de langsstrook precies tegen het binnenvlak van de zijstrook.
        strook(W,W+d,V,A)
        strook(O-d,O,V,y-d)
        strook(O-d,O,Y+d,A)
        strook(x,O,y-d,y)
        strook(x,O,Y,Y+d)
        strook(x-d,x,y-d,Y+d)
        for a,b in ((W+d,l),(r,O-d)):
            strook(a,b,A-d,A)
        # De zijstroken van de brede doorbraak vallen binnen de lijsten tegen de gevels.
        for a,b in ((l-d,l),(r,r+d)):
            if verbinding and z<2.555:
                strook(a,b,V+d,3.220-.065)
                strook(a,b,5.395+.065,A-d)
            else:strook(a,b,V+d,A-d)
        if z<.97:
            vakken=((W+d,l),(r,DEUR-.870),(DEUR+.870,O-d))
        elif z<2:
            vakken=((W+d,RAAM-.870),(RAAM+.870,l),(r,DEUR-.870),(DEUR+.870,O-d))
        else:
            vakken=((W+d,l),(r,O-d))
        for a,b in vakken:strook(a,b,V,V+d)

def omtrek(w,verbinding):
    b=w.blok
    b("kalk",W-.120,W,V,A,Z,H)
    b("kalk",O,O+.100,V,A,Z,H)
    b("kalk",W,O,A,6.435,Z,H)
    x,y,Y=DAM
    b("kalk",x,O,y,Y,Z,H)
    afwerking(w,verbinding)
    # De twee muren van de oude kamervulling maken plaats voor één wand met een brede opening.
    l,r=-18.390,-18.220
    a,d=3.220,5.395
    hoog=Z+2.555
    b("kalk",l,r,V,a,Z,H)
    b("kalk",l,r,d,A,Z,H)
    b("kalk",l,r,a,d,hoog,H)
    if not verbinding:
        b("kalk",l,r,a,d,Z,hoog)
        return
    for u,v in ((a,a+.046),(d-.046,d)):
        b(HOUT,l-.008,r+.008,u,v,Z,hoog-.046)
        for x,X in ((l-.024,l),(r,r+.024)):
            b(DUISTER,x,X,u-.065 if u==a else v,v-.046 if u==a else v+.065,Z,hoog)
    b(HOUT,l-.008,r+.008,a,d,hoog-.046,hoog)
    for x,X in ((l-.029,l),(r,r+.029)):
        b(DUISTER,x,X,a-.069,d+.069,hoog,hoog+.064)
        b(HOUT,x-.003,X+.003,a-.074,d+.074,hoog+.064,hoog+.078)

def neggen(w):
    """Rond het bestaande glas. Het gedichte middenvlak van de oude kamer vervalt."""
    b=w.blok
    for x,X in ((W,RAAM-.8),(RAAM+.8,DEUR-.8),(DEUR+.8,O)):
        b("kalk",x,X,G,V,Z,H)
    b("kalk",RAAM-.8,RAAM+.8,G,V,Z,1.553)
    b(MARMER,RAAM-.822,RAAM+.822,G,V+.063,1.553,1.5807)
    for as_ in (RAAM,DEUR):
        b("kalk",as_-.8,as_+.8,G,V,5.1828,H)
        for v in (as_-.870,as_+.800):
            b("kozijn_licht",v,v+.070,V,V+.022,1.5807 if as_==RAAM else Z,5.1828)
        b("kozijn_licht",as_-.87,as_+.87,V,V+.022,5.1828,5.2528)
    # Achterkant van het vaste venster en het bovenlicht zonder extra stof of glas.
    for a,h,H_,stijl,regels in [(RAAM,1.5807,5.1828,.04,[(1.5807,1.7052),(3.7649,3.8512),(5.1061,5.1828)]),
                                 (DEUR,3.8607,5.1828,.055,[(3.8607,3.8895),(5.1157,5.1828)])]:
        g=.75 if a==RAAM else .72
        for u,v in ((a-.8,a-g),(a+g,a+.8)):
            b("raamhout",u,v,G,G+.037,h,H_)
        for u,v in regels:b("raamhout",a-g,a+g,G,G+.034,u,v)
        for (_,u),(v,_) in zip(regels,regels[1:]):
            b("raamhout",a-stijl,a+stijl,G,G+.037,u,v)
    b("kozijn_licht",DEUR-.8,DEUR+.8,G,G+.054,3.5254,3.8607)
    # A5.4 eindigt aan de glaslijn. Een binnenstuk overbrugt precies de resterende 100 mm.
    b("hardsteen",DEUR-.8,DEUR+.8,G,V,Z-.040,.7185)

def blad(w,s):
    """Binnenzicht per blad, afgestemd op de bestaande roeden en regels van A5.4."""
    a=DEUR
    z,h=.7185,3.5254
    def hout(m,l,r,b,t,d=.036):
        w.blok(m,a+s*l,a+s*r,G,G+d,b,t)
    for l,r in ((.002,.180),(.700,.798)):
        hout("deur",l,r,z+.004,h-.004)
    for b,t in ((z+.004,.9293),(1.4562,1.552),(1.8489,1.9064),(2.9985,3.056),(3.3817,h-.004)):
        hout("deur",.18,.70,b,t)
    for b,t in ((1.552,1.8489),(1.9064,2.9985),(3.056,3.3817)):
        hout("deur",.4225,.4575,b,t,.028)
    hout("deur",.18,.70,.9293,1.4562,.018)
    for l,r in ((.18,.204),(.676,.70)):
        w.blok("deur",a+s*l,a+s*r,G+.018,G+.032,.9293,1.4562)
    for b,t in ((.9293,.9533),(1.4322,1.4562)):
        w.blok("deur",a+s*.204,a+s*.676,G+.018,G+.032,b,t)
    for h in (.963,2.026,3.244):
        w.profiel(IJZER,2,(a+s*.791,G+.041,h),[(-.052,.008),(.052,.008)])
    x=a+s*.083
    w.blok(BESLAG,x-.024,x+.024,G+.036,G+.042,1.623,1.916)
    for h in (1.676,1.862):
        w.profiel(BESLAG,1,(x,G,h),[(.042,.016),(.049,.016),(.053,.010),(.101,.010)])
    w.profiel(BESLAG,2,(x,G+.094,0),[(1.655,.010),(1.661,.014),(1.87,.014),(1.881,.010)])

def stoel(w,x,y):
    """Draaibare kappersstoel met voet, krans, geklede zitting, rug en voetsteun."""
    b=w.blok
    w.profiel(IJZER,2,(x,y,Z),[(0,.274),(.012,.274),(.022,.258),(.039,.254),(.075,.134),(.109,.107),(.265,.095)])
    w.profiel("salon_email",2,(x,y,Z),[(.106,.108),(.124,.119),(.142,.116),(.255,.108),(.273,.115),(.285,.115)])
    w.profiel("staal",2,(x,y,Z),[(.285,.106),(.296,.106),(.302,.066),(.428,.066),(.440,.157),(.460,.157)])
    b(DUISTER,x-.256,x+.256,y-.254,y+.251,Z+.460,Z+.512)
    w.kussen(x-.251,x+.251,y-.246,y+.248,Z+.512,Z+.632)
    for s in (-1,1):
        a=x+s*.245
        for j in (-.182,.160):
            w.staf("staal",(a,y+j,Z+.495),(x+s*.277,y+j,Z+.799),.017)
        w.kussen(x+s*.272-.046,x+s*.272+.046,y-.232,y+.216,Z+.79,Z+.861)
        k=x+s*.173
        # Twee rugijzers om de bekleding heen, met steunplaten en afgedekte uiteinden.
        w.staf("staal",(k,y-.240,Z+.489),(k,y-.354,Z+.641),.016)
        w.staf("staal",(k,y-.354,Z+.632),(k,y-.354,Z+.985),.016)
        for h in (.737,.962):
            w.profiel("staal",1,(k,y,Z+h),[(-.367,.021),(-.346,.021),(-.338,.027),(-.324,.027)])
            w.profiel(BESLAG,1,(k,y,Z+h),[(-.374,.007),(-.371,.011),(-.367,.011)])
        w.staf(IJZER,(k,y+.21,Z+.482),(k,y+.447,Z+.210),.014)
        w.staf(IJZER,(k,y+.447,Z+.210),(k,y+.576,Z+.210),.014)
        w.profiel(BESLAG,0,(x+s*.236,y-.18,Z+.49),[(-.031,.020),(.031,.020)])
    w.kussen(x-.233,x+.233,y-.324,y-.219,Z+.654,Z+1.056)
    w.staf("staal",(x,y-.278,Z+1.056),(x,y-.278,Z+1.192),.014)
    w.profiel("staal",2,(x,y-.278,Z),[(1.056,.026),(1.063,.026),(1.069,.018),(1.087,.018)])
    w.profiel(BESLAG,2,(x,y-.278,Z),[(1.179,.019),(1.185,.025),(1.192,.025)])
    w.kussen(x-.130,x+.130,y-.323,y-.216,Z+1.192,Z+1.281)
    b(IJZER,x-.205,x+.205,y+.421,y+.606,Z+.22,Z+.245)
    for j in range(6):b("staal",x-.190,x+.190,y+.437+j*.028,y+.445+j*.028,Z+.245,Z+.249)
    if w.fijn:
        for j in range(8):
            w.profiel(BESLAG,1,(x-.196+j*.056,y-.324,Z+1.016),[(-.005,.004),(-.004,.005),(0,.005)])

def spiegel(w,x,y,breed,hoog,zij=False):
    """Geslepen spiegel in een houten lijst tegen de wand."""
    def deel(m,a,d,v,t,l,r):
        if zij:w.blok(m,x+v,x+t,y+a,y+d,Z+l,Z+r)
        else:w.blok(m,x+a,x+d,y-t,y-v,Z+l,Z+r)
    b=breed/2
    deel(DUISTER,-b,b,0,.026,1.082,hoog)
    deel("salon_spiegel",-b+.044,b-.044,.026,.032,1.126,hoog-.044)
    for a,d in ((-b,-b+.044),(b-.044,b)):deel(HOUT,a,d,.026,.062,1.082,hoog)
    for l,r in ((1.082,1.126),(hoog-.044,hoog)):deel(HOUT,-b+.044,b-.044,.026,.062,l,r)
    deel(DUISTER,-b-.023,b+.023,0,.077,hoog,hoog+.029)

def fles(w,x,y,z,k):
    m=("salon_groen","salon_amber","salon_email")[k%3]
    r=(.026,.032,.029)[k%3]
    h=(.108,.136,.092)[k%3]
    w.profiel(m,2,(x,y,z),[(0,r*.91),(.004,r),(h-.020,r),(h-.012,r*.87),(h,.011),(h+.020,.011)])
    w.profiel(BESLAG,2,(x,y,z),[(h+.020,.014),(h+.034,.014),(h+.037,.012)])
    if w.fijn:w.profiel("salon_doek",2,(x,y,z),[(.036,r+.0008),(.069,r+.0008)])

def werkblad(w,a,d,y):
    b=w.blok
    b(DUISTER,a,d,y-.333,y-.044,Z,Z+.088)
    b(HOUT,a,d,y-.36,y-.043,Z+.088,Z+.851)
    n=round((d-a)/.45)
    for i in range(n):
        l=a+(d-a)*i/n+.008
        r=a+(d-a)*(i+1)/n-.008
        for h,t in ((.096,.639),(.647,.844)):
            b("eiken_bureau",l,r,y-.38,y-.36,Z+h,Z+t)
            b(HOUT,l+.032,r-.032,y-.389,y-.38,Z+h+.032,Z+t-.032)
            w.profiel(BESLAG,1,((l+r)/2,y,Z+t-.076),[(-.418,.010),(-.412,.015),(-.404,.013),(-.400,.007),(-.389,.007)])
    b(MARMER,a-.014,d+.014,y-.420,y-.030,Z+.851,Z+.889)
    b(MARMER,a,d,y-.046,y-.030,Z+.889,Z+1.040)

KOM=(W+.305,3.260,Z)
ZITTING=.711

def schaal(w):
    # De buitenzijde heeft een vlakke draagring r=86..126 mm. Binnen gaat de bodem
    # vloeiend over in de kuip. Het afschot aan de rand is deel van hetzelfde profiel.
    rij=[(.697,.045),(.701,.060),(.711,.086),(ZITTING,.126)]
    def boog(q,r,s,n):
        a,b=rij[-1]
        for j in range(1,n+1):
            t=j/n
            u=1-t
            rij.append(tuple(u**3*d+3*t*u*u*e+3*t*t*u*f+t**3*g for d,e,f,g in zip((a,b),q,r,s)))
    n=10 if w.fijn else 5
    boog((.733,.195),(.816,.213),(.857,.222),n)
    boog((.870,.225),(.876,.222),(.876,.210),n//2)
    boog((.876,.202),(.873,.198),(.863,.197),n//2)
    boog((.774,.187),(.743,.120),(.733,.028),n)
    w.profiel("salon_email",2,KOM,rij,1.26)

def consoles(w):
    x,y,z=KOM
    for s in (-1,1):
        v=y+s*.131
        # De bovenkant van het drukstuk steunt precies onder de draagring.
        w.blok(IJZER,W,W+.010,v-.024,v+.024,Z+.455,Z+.696)
        w.blok(IJZER,W+.010,x+.023,v-.016,v+.016,Z+.657,Z+.681)
        w.staf(IJZER,(W+.005,v,Z+.489),(x-.036,v,Z+.666),.011)
        w.profiel(IJZER,2,(x,v,z),[(.681,.013),(.701,.013),(.705,.017)])
        w.profiel("salon_steen",2,(x,v,z),[(.705,.016),(ZITTING,.016)])
        for h in (.468,.626):
            w.profiel("staal",0,(W,v,Z+h),[(.010,.007),(.013,.007),(.015,.005)])

def sanitair(w):
    x,y,z=KOM
    n=12 if w.fijn else 5
    # Afvoer met flens, verdiepte zeef, teruggebogen buis en muurrozet.
    w.profiel("staal",2,KOM,[(.732,.027),(.736,.027),(.738,.024),(.738,.016),(.734,.015)])
    w.profiel(IJZER,2,KOM,[(.734,.014),(.735,.014)])
    if w.fijn:
        for i in range(-2,3):
            l=(.015**2-(i*.005)**2)**.5
            w.staf("staal",(x-l,y+i*.005,Z+.736),(x+l,y+i*.005,Z+.736),.001)
    w.profiel("staal",2,KOM,[(.653,.026),(.671,.026),(.678,.034),(.697,.034)])
    pad=[(x,y,Z+.653)]
    for j in range(n+1):
        t=pi*j/(2*n)
        pad.append((x-.052+.052*cos(t),y,Z+.514-.052*sin(t)))
    pad.append((W+.016,y,Z+.462))
    interieur_detail.buis(w.b,"staal",pad,.023,32 if w.fijn else 14)
    w.profiel("staal",0,(W,y,Z+.462),[(0,.048),(.006,.048),(.012,.036),(.016,.029)])
    # Wandkraan met gekromde uitloop, ventielkast, spindel, doppen en tuit.
    w.profiel(BESLAG,0,(W,y,Z+1.01),[(.029,.025),(.032,.025),(.036,.024),(.041,.018),(.049,.016)])
    pad=[(W+.049,y,Z+1.010)]
    for j in range(n+1):
        t=pi*j/(2*n)
        pad.append((W+.180+.030*sin(t),y,Z+.980+.030*cos(t)))
    pad.append((W+.210,y,Z+.964))
    interieur_detail.buis(w.b,BESLAG,pad,.012,28 if w.fijn else 12)
    w.profiel(BESLAG,2,(W+.210,y,Z),[(.955,.009),(.949,.009),(.949,.013),(.951,.014),(.964,.014)])
    w.profiel(BESLAG,2,(W+.107,y,Z),[(.993,.010),(.998,.016),(1.016,.018),(1.029,.015),
                                    (1.032,.017),(1.037,.017),(1.040,.009),(1.063,.009),(1.072,.013)])
    w.profiel(BESLAG,1,(W+.107,y,Z+1.068),[(-.052,.005),(-.051,.009),(-.048,.011),
        (-.042,.011),(-.037,.008),(-.010,.008),(-.005,.011),(.005,.011),
        (.010,.008),(.037,.008),(.042,.011),(.048,.011),(.051,.009),(.052,.005)])

def wassen(w):
    b=w.blok
    y=KOM[1]
    spiegel(w,W,y,.932,2.008,True)
    schaal(w)
    consoles(w)
    sanitair(w)
    b(MARMER,W,W+.184,y-.420,y-.290,Z+.870,Z+.904)
    for i in range(2):fles(w,W+.058+i*.076,y-.348,Z+.904,i)

def inventaris(w):
    b=w.blok
    werkblad(w,-20.857,-18.624,A)
    for x in (-20.316,-19.142):
        spiegel(w,x,A,.963,2.236)
        stoel(w,x,5.234)
        for k in range(3):fles(w,x-.363+k*.104,A-.219,Z+.889,k)
        for j in range(3):b("salon_doek",x+.069,x+.356,A-.370,A-.168,Z+.889+j*.032,Z+.921+j*.032)
    wassen(w)
    # Parfumerie. Geen veronderstelde merknamen, etiketten of prijzen.
    werkblad(w,-17.990,-15.811,A)
    b(DUISTER,-17.920,-15.88,A-.040,A,Z+1.052,Z+2.184)
    for x in (-17.920,-16.926,-15.919):
        b(HOUT,x,x+.039,A-.204,A-.040,Z+1.052,Z+2.184)
    for i in range(4):
        h=Z+1.052+i*.368
        b(HOUT,-17.938,-15.861,A-.214,A-.040,h,h+.028)
        if i<3:
            for k in range(6 if w.fijn else 3):
                for x in (-17.764,-16.761):
                    fles(w,x+k*.117,A-.125,h+.028,i+k)
    # Wachtbankje buiten de deurzwaai.
    for y in (3.282,4.202):
        for x in (O-.442,O-.104):
            b(DUISTER,x-.027,x+.027,y-.027,y+.027,Z,Z+.404)
    b(HOUT,O-.472,O-.066,3.203,4.293,Z+.404,Z+.457)
    w.kussen(O-.460,O-.077,3.214,4.279,Z+.457,Z+.529)
    for y in (3.289,4.208):
        b(DUISTER,O-.084,O-.040,y-.026,y+.026,Z+.405,Z+.908)
    b(HOUT,O-.102,O-.041,3.218,4.277,Z+.749,Z+.886)

def kamer(B,p,zonder=(),geveldetail=2):
    m=p.data.setdefault(NAAM,dict(OPTIES))
    oud=[d for d in p.data["kamers"]["kamer"] if d["naam"] in OUD]
    assert len(oud)==2
    for d in oud:
        d["eigen_vitrage"]=geveldetail>=2
        if m["aan"]:d["in_plaats_van"]=NAAM
        else:d.pop("in_plaats_van",None)
    if not m["aan"] or NAAM in zonder:return
    assert abs(p.z-Z)<.00001
    stoffen()
    vorige=B.v
    B.kies(NAAM)
    w=Werk(B)
    vloer(w)
    omtrek(w,m["verbinding"])
    neggen(w)
    for s in (-1,1):blad(w,s)
    if m["inrichting"]:inventaris(w)
    B.v[:]=geo.houtrichting(B.v)
    B.na_objecten.append(polijst)
    B.v=vorige
