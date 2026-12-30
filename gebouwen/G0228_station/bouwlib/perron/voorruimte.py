"""Privaatgebouw van het middenperron, HUA 959-3217. Peil is bovenkant spoorstaaf.

C5-09 bezit de dwarswanden, de lange wand en drie gevelopeningen. Elke
deur heeft een eigen stand. Tussen het landvak en de zijruimten zijn
deuren een aanname. Een indeling naar gebruikers is niet aangetoond.
"""
from math import cos,sin,pi,radians
from .staal import Kader

ZUID,NOORD,LAND,SPOOR=25.010,33.880,54.718,60.282
LINKS,RECHTS=28.34,30.44
LANG=(57.675,57.795)
KNIKKEN=((25.46,26.31),(32.52,33.37))
GAT=(24.98,33.90,54.650,60.350)
NATUUR,HARD,LIJST,HOUT,IJZER="natuursteen","hardsteen","kozijn","deur","gietijzer"
TEGEL,LICHT="wandtegel","houtwerk_licht"
BESLAG="lamp_beslag"
DEUREN=("zuid","noord","land","links","rechts")

def vloer(lig):
    if list(GAT) not in lig.p["middenperron"]["gat_m"]:
        raise ValueError("Controleer gat privaatgebouw en vloer samen")
    a,b,c,d=GAT
    return [(a,c),(b,c),(b,d),(a,d)]

def blad(K,l,r,laag,hoog,draai,teken,glas=False,kleur=HOUT):
    """Eén blad achter een kozijn. De lokale as c wijst uit de ruimte.
    Het blad draait vanaf c=0 naar binnen. Hout, glas en kruk bewegen samen.
    """
    assert 0<=draai<=95 and teken in (-1,1)
    as_=l if teken==1 else r
    s,c=sin(radians(draai)),cos(radians(draai))
    # k.p(u,h,d) met u vanaf de scharnierpost, d naar buiten.
    k=Kader(K.B,K.p(as_,0,0),K.a*(teken*c)-K.c*s,K.b,K.c*c+K.a*(teken*s),kleur)
    fijn=not getattr(K.B,"web",False)
    u,v=.004,r-l-.006
    a,b=u+(.110 if glas else .084),v-(.110 if glas else .084)
    o,t=laag+.010,hoog-.004
    band=laag+1.050
    p,q=.018,.063
    for i,j in ((u,a),(b,v)):
        k.doos(i,j,o,t,p,q,kleur)
    for h,H in ((o,laag+.220),(band-.110,band),(t-.110,t)):
        k.doos(a,b,h,H,p,q,kleur)
        if fijn:
            for x in (u+.038,v-.038):
                for z in (h+.024,H-.024):
                    k.stang((x,z,q),(x,z,q+.002),.004,8,True,LIJST)
    for h,H,g in ((laag+.220,band-.110,False),(band,t-.110,glas)):
        if g:
            # De enige deurruit zit in het bovenpaneel en draait mee.
            k.vel([(a,h),(b,h),(b,H),(a,H)],.036,"glas")
        else:
            k.doos(a,b,h,H,.033,.044,kleur)
            k.doos(a+.028,b-.028,h+.028,H-.028,.026,.033,kleur)
            k.doos(a+.028,b-.028,h+.028,H-.028,.044,.052,kleur)
        for d,D in ((.022,.033),(.044,.058)):
            if not fijn and not g:continue
            for x in (a,b-.018):k.doos(x,x+.018,h,H,d,D,kleur)
            for z in (h,H-.018):k.doos(a+.018,b-.018,z,z+.018,d,D,kleur)
    # Scharnierrollen, vaste kaart, tweede kaart op het blad.
    for z in (o+.227,(o+t)/2,t-.212):
        K.stang((as_,z-.047,0),(as_,z+.047,0),.0075,10,True,IJZER)
        K.doos(min(as_-.030*teken,as_),max(as_-.030*teken,as_),z-.035,z+.035,-.003,.002,IJZER)
        k.doos(.002,.047,z-.029,z+.029,.015,.018,IJZER)
        k.doos(.002,.006,z-.026,z+.026,0,.015,IJZER)
    # Twee schilden en twee krukken met een gemeenschappelijke stift.
    x,z=v-.053,laag+1.027
    for j,d in ((1,q),(-1,p)):
        d1=d+j*.004
        k.doos(x-.020,x+.020,z-.121,z+.045,min(d,d1),max(d,d1),BESLAG)
        k.stang((x,z,d1),(x,z,d+j*.063),.011,10,True,BESLAG)
        k.stang((x,z,d+j*.056),(x-.109,z,d+j*.056),.012,10,True,BESLAG)
        if fijn:
            for h in (z-.108,z+.033):
                k.stang((x,h,d1),(x,h,d1+j*.002),.003,6,True,IJZER)

def buitendeur(K,lig,g,l,r,hoog):
    """Kopbladen draaien naar de spoorzijde. Landblad draait tegen het linker vak."""
    zijde="land" if abs(K.c.y)>.9 else ("zuid" if K.c.x<0 else "noord")
    p=Kader(K.B,K.p(0,0,-.193),K.a,K.b,K.c)
    hoek=g.get("standen",{}).get(zijde,0)
    blad(p,l,r,1.008,hoog,hoek,-1 if zijde=="noord" else 1,True)
    # Bovenkant 8 mm boven vloer. Voorkant blijft binnen de dagkant van de schil.
    K.doos(l,r,.981,1.008,-.210,0,HARD)
    for a in (l-.054,r+.003):
        K.doos(a,a+.051,1,hoog,-.214,-.190,LIJST)
    K.doos(l-.054,r+.054,hoog,hoog+.052,-.214,-.190,LIJST)

def binnenwand(K,a0,a1,top,gaten,n):
    """Gepleisterde binnenzijde aansluitend op de bestaande rondbogen en neggen."""
    def vlak(punten):
        K.vel(punten,-.190,NATUUR,keer=True)
    def stuk(a,b,h):
        if b<=a or h<=1:return
        vlak([(a,1),(b,1),(b,h),(a,h)])
        K.doos(a,b,1,1.140,-.207,-.190,HARD)
        K.doos(a,b,1.140,min(1.81,h),-.199,-.190,TEGEL)
        K.doos(a,b,min(1.81,h),min(1.828,h),-.202,-.190,LIJST)
    a=a0
    for hart,breed,onder,h,r in sorted(gaten):
        l,t=hart-breed/2,hart+breed/2
        stuk(a,l,top)
        if onder>1:stuk(l,t,onder)
        boog=[(hart+r*cos(j*pi/n),h+r*sin(j*pi/n)) for j in range(n+1)]
        for (u,v),(x,y) in zip(boog,boog[1:]):
            vlak([(x,y),(u,v),(u,top),(x,top)])
        a=t
    stuk(a,a1,top)

def scheiding(K,a,b,hoog,dik=.06):
    K.doos(a,b,1,hoog,-dik,dik,NATUUR)
    for s in (-1,1):
        for h,H,diepte,m in ((1,1.133,.014,HARD),(1.133,2.218,.007,TEGEL),(2.218,2.239,.013,LIJST)):
            u,v=sorted((s*dik,s*(dik+diepte)))
            K.doos(a,b,h,H,u,v,m)
        if not getattr(K.B,"web",False):
            u,v=sorted((s*(dik+.007),s*(dik+.008)))
            for j in range(1,7):
                h=1.133+j*.155
                K.doos(a,b,h,h+.0018,u,v,NATUUR)
            for j in range(1,int((b-a)/.155)+1):
                x=a+j*.155
                if x+.002<b:K.doos(x,x+.0018,1.133,2.218,u,v,NATUUR)

def dwars(B,lig,g,x,naam,s):
    # De dag is 0,785 m. Scharnier aan de kant van de lange wand.
    k=Kader(B,(x,0,lig.peil),(0,1,0),(0,0,1),(-s,0,0))
    a,b=56.425,57.210
    stand=g.get("standen",{}).get(naam,0)
    if stand is None:
        scheiding(k,LAND,LANG[0]-.008,5.120,.08)
        return
    scheiding(k,LAND,a-.052,5.120,.08)
    scheiding(k,b+.052,LANG[0]-.008,5.120,.08)
    k.doos(a-.052,b+.052,3.257,5.120,-.08,.08,NATUUR)
    k.doos(a,b,1,1.009,-.092,.092,HARD)
    for u in (a-.052,b):
        k.doos(u,u+.052,1,3.205,-.085,.085,LIJST)
        k.doos(u,u+.052,1.130,3.205,-.101,-.085,LICHT)
    k.doos(a-.052,b+.052,3.205,3.257,-.085,.085,LIJST)
    k.doos(a-.059,b+.059,3.211,3.274,-.106,-.085,LICHT)
    p=Kader(B,k.p(0,0,-.088),k.a,k.b,k.c)
    blad(p,a,b,1.009,3.205,stand,-1,False,LICHT)

def voorruimten(B,lig,d,g):
    """Een gedeelde lange wand. De voorruimte en de buitenpanelen blijven bij C5-09."""
    p=lig.peil
    k=Kader(B,(0,sum(LANG)/2,p),(1,0,0),(0,0,1),(0,-1,0))
    (a,b),(c,e)=KNIKKEN
    for l,r in ((ZUID,a),(b,c),(e,NOORD)):
        scheiding(k,l,r,5.120)
    for l,r in KNIKKEN:
        k.doos(l,r,3.405,5.120,-.06,.06,NATUUR)
        k.doos(l,r,3.365,3.405,-.074,.074,LIJST)
        for x in (l,r-.016):k.doos(x,x+.016,1,3.365,-.074,.074,LICHT)
    dwars(B,lig,g,LINKS,"links",1)
    dwars(B,lig,g,RECHTS,"rechts",-1)
    # De binnenzijde van de dakplaat met gestucte onderkant en een smalle rand.
    B.doos(NATUUR,ZUID,LAND,p+5.120,NOORD,SPOOR,p+5.185)
    for l,r in ((ZUID,ZUID+.049),(NOORD-.049,NOORD)):
        B.doos(LICHT,l,LAND,p+5.055,r,SPOOR,p+5.120)
    for a,b in ((LAND,LAND+.049),(SPOOR-.049,SPOOR)):
        B.doos(LICHT,ZUID+.049,a,p+5.055,NOORD-.049,b,p+5.120)
    from . import privaten
    privaten.bouw(B,lig,g)
    from . import urinoirs
    urinoirs.bouw(B,lig,g)
