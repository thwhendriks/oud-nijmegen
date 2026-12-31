"""C5-12. De noordelijke toegang en zeven vakken op 959-3217.

De achterplaten en doorlopende goot zijn een vervangbare lezing. De
aansluiting blijft boven de vloer bij de spoorzijde, vrij van de helling.
"""
from math import cos,sin,pi
from .staal import Kader
from . import voorruimte as V

ASSEN=(26.646,27.472,28.285,29.065,29.866,30.670,31.393,32.172)
DOOR=(58.119,58.871)
VOOR,ACHTER=59.386,60.050
UIT=29.408
L,R=ASSEN[0]+.074,ASSEN[-1]-.074

def kort(B,x,z,noord):
    """Getrapte einden volgen de plinten van de bestaande lange wand en buitenwand."""
    k=Kader(B,(x,0,z),(0,1,0),(0,0,1),(1,0,0))
    a,b=DOOR
    lagen=((0,.133,.014,.017,.014,V.HARD),(.133,.140,.007,.017,.007,V.TEGEL),
           (.140,.810,.007,.009,.007,V.TEGEL),(.810,.828,.007,.012,.007,V.TEGEL),
           (.828,1.218,.007,0,.007,V.TEGEL),(1.218,1.239,.013,0,.013,V.LIJST),
           (1.239,2.284,0,0,0,None),(2.284,4.055,0,0,0,None),(4.055,4.120,0,.049,0,None))
    for h,H,p,q,d,m in lagen:
        l,r=V.LANG[1]+p,V.SPOOR-q
        for u,v in (((l,a-.019),(b+.019,r)) if noord and h<2.284 else ((l,r),)):
            k.doos(u,v,h,H,-.060,.060,V.NATUUR)
            if d:
                for s in (-1,1):k.doos(u,v,h,H,s*.060,s*(.060+d),m)
    if noord:
        for y in (a-.019,b):
            k.doos(y,y+.019,0,2.245,-.074,.074,V.LICHT)
            for s in (-1,1):
                k.doos(y,y+.019,.133,2.245,s*.074,s*.080,V.LIJST)
        k.doos(a-.019,b+.019,2.245,2.284,-.080,.080,V.LIJST)

def scherm(B,x,z):
    k=Kader(B,(x,0,z),(0,1,0),(0,0,1),(1,0,0))
    rijk=not getattr(B,'web',False)
    n=12 if rijk else 5
    a,b=VOOR,ACHTER
    # Een vrijstaand voetje ontlast de klemmen op de achterplaat.
    u=a+.059
    k.doos(u-.044,u+.044,0,.014,-.044,.044,V.IJZER)
    k.stang((u,.014,0),(u,.187,0),.018,n,True,V.IJZER)
    k.stang((u,.014,0),(u,.039,0),.027,n,True,V.HARD)
    k.doos(u-.040,u+.040,.185,.210,-.025,.025,V.IJZER)
    if rijk:
        for s in (-1,1):
            for t in (-1,1):
                k.stang((u+t*.028,.014,s*.028),(u+t*.028,.020,s*.028),.005,8,True,V.BESLAG)
    pad=[(a,.252),(a+.042,.210),(b,.210),(b,1.560),(a+.108,1.560)]
    pad.extend((a+.108-.108*sin(j*pi/(2*n)),1.452+.108*cos(j*pi/(2*n))) for j in range(1,n+1))
    k.plaat(pad,-.016,.016,V.NATUUR)
    k.veeg(pad[-(n+1):]+[pad[0],pad[1]],[(-.005,-.019),(.002,-.019),(.002,.019),(-.005,.019)],
           V.HARD,kop0=True,kop1=True)
    for s in (-1,1):
        for h in (.344,1.350):
            k.doos(b-.078,b,h,h+.050,s*.016,s*.021,V.IJZER)
            k.doos(b-.005,b,h,h+.050,s*.021,s*.062,V.IJZER)
            for y in (b-.062,b-.032):
                k.stang((y,h+.025,s*.021),(y,h+.025,s*.026),.006,n,True,V.BESLAG)

def achterwand(B,z):
    """Vrij van de schuine dagkanten. De spouw blijft open boven de lage muurafdekking."""
    k=Kader(B,(0,ACHTER,z),(1,0,0),(0,0,1),(0,-1,0))
    k.doos(L,R,0,1.566,-.042,-.010,V.HARD)
    k.doos(L,R,1.566,1.584,-.049,0,V.NATUUR)
    k.doos(L,R,.626,.655,ACHTER-V.SPOOR+.009,-.042,V.HARD)
    for x in ASSEN[1:-1]:
        k.doos(x-.024,x+.024,.655,1.566,-.072,-.042,V.IJZER)
    for a,b in zip(ASSEN,ASSEN[1:]):
        l,r=max(a,L),min(b,R)
        if getattr(B,'web',False):
            k.doos(l,r,.084,1.566,-.010,0,V.TEGEL)
        else:
            for i in range(5):
                x,X=l+(r-l)*i/5,l+(r-l)*(i+1)/5
                for j in range(9):
                    h,H=.084+1.482*j/9,.084+1.482*(j+1)/9
                    k.doos(x+.0008,X-.0008,h+.0008,H-.0008,-.010,0,V.TEGEL)
    # Een lage doorlopende spoelbuis boven de platen, met afgeplatte rozetten en steunen.
    n=16 if not getattr(B,'web',False) else 8
    for a,b in zip(ASSEN,ASSEN[1:]):
        x=(a+b)/2
        k.stang((x,1.598,-.016),(x,1.666,-.016),.010,n,True,V.BESLAG)
        k.stang((x,1.584,-.016),(x,1.600,-.016),.015,n,True,V.IJZER)
        k.stang((x,1.623,-.016),(x,1.623,.044),.010,n,True,V.BESLAG)
        k.stang((x,1.623,.044),(x,1.581,.044),.011,n,True,V.BESLAG)
        k.doos(x-.052,x+.052,1.565,1.583,.031,.057,V.IJZER)
    k.stang((L,1.666,-.016),(R,1.666,-.016),.015,n,True,V.IJZER)
    for x in (L,R):
        k.stang((x-.007,1.666,-.016),(x+.007,1.666,-.016),.021,n,True,V.BESLAG)

def goot(B,z):
    """Lage trog met afschot naar het rooster. Aansluitpunt aan de spoorzijde van vak vier."""
    k=Kader(B,(0,0,z),(0,1,0),(0,0,1),(1,0,0))
    # Voorzijde, rand, schuine binnenkant. Laat tegen de achterwand een uitlaat vrij.
    k.plaat([(59.818,0),(59.818,.076),(59.826,.090),(59.851,.090),(59.865,.070),(59.895,0)],
            L,R,V.HARD)
    for l,r in ((L,UIT-.058),(UIT+.058,R)):
        k.doos(60.022,ACHTER,0,.084,l,r,V.HARD)
    for l,r in ((L,L+.018),(R-.018,R)):
        k.doos(59.895,60.022,0,.084,l,r,V.HARD)
    def bodem(x,h):
        return [(x,y,z+v) for y,v in ((59.865,.070),(59.895,h),(60.003,h),(60.022,.076))]
    for a,b,h,H in ((L+.018,UIT-.058,.053,.026),(UIT+.058,R-.018,.026,.053)):
        u,v=bodem(a,h),bodem(b,H)
        for i in range(3):B.vlak(V.TEGEL,[u[i],v[i],v[i+1],u[i+1]])
    k.doos(59.865,ACHTER,0,.019,UIT-.058,UIT+.058,V.IJZER)
    for i in range(7):
        a=UIT-.053+.016*i
        k.doos(59.865,ACHTER,.019,.031,a,a+.010,V.HARD)
    k.doos(60.024,ACHTER,.031,.084,UIT-.058,UIT+.058,V.IJZER)
    # Geen buis onder de overdekking van de gang.
    k.stang((ACHTER-.026,.054,UIT),(ACHTER-.033,.054,UIT),.022,16,True,V.HARD)

def bouw(B,lig,g):
    z=lig.peil+1
    kort(B,ASSEN[0],z,False)
    kort(B,ASSEN[-1],z,True)
    achterwand(B,z)
    goot(B,z)
    for x in ASSEN[1:-1]:scherm(B,x,z)
