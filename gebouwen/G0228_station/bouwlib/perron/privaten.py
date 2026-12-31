"""Drie vakken op 959-3217. De deuren en houten banken zijn een werkhypothese."""
from math import sin,cos,pi
from .staal import Kader
from . import voorruimte as V

ZUID=dict(letter='Z',randen=(V.ZUID+.017,26.174,27.256,V.LINKS-.094),
    front=(25.666,26.718,27.790),lijn=55.994,bank=55.258,
    toestellen=((25.637,55.033),(26.674,55.024),(27.804,55.020)),slag=(1,1,-1))
BREED=.650
HALF=.030
HOUT,LIJST,DONKER=V.LICHT,V.LIJST,V.HOUT

def schot(B,x,lijn,z):
    k=Kader(B,(x,0,z),(0,1,0),(0,0,1),(1,0,0))
    a,b=V.LAND+.017,lijn-.030
    k.doos(a,b,0,.117,-.030,.030,V.HARD)
    k.doos(a,b,2.190,2.240,-.030,.030,LIJST)
    for y in (a,b-.058):
        k.doos(y,y+.058,.117,2.190,-.030,.030,LIJST)
    a+=.058;b-=.058
    for v,h in ((.117,.207),(1.003,1.076),(2.115,2.190)):
        k.doos(a,b,v,h,-.024,.024,LIJST)
    for v,h in ((.207,1.003),(1.076,2.115)):
        k.doos(a,b,v,h,-.014,.014,HOUT)
        for t in (-1,1):
            c,d=sorted((t*.014,t*.021))
            for y in (a,b-.018):k.doos(y,y+.018,v,h,c,d,LIJST)
            for u in (v,h-.018):k.doos(a+.018,b-.018,u,u+.018,c,d,LIJST)
            if not getattr(B,"web",False):
                for i in range(1,10):
                    y=a+(b-a)*i/10
                    k.doos(y-.001,y+.001,v+.018,h-.018,min(t*.014,t*.015),max(t*.014,t*.015),LIJST)

def front(B,z,lijn,l,r,x,stand,slag):
    a,b=x-BREED/2,x+BREED/2
    k=Kader(B,(0,lijn,z),(1,0,0),(0,0,1),(0,1,0))
    k.doos(l,r,2.155,2.240,-.030,.044,LIJST)
    k.doos(l,r,2.240,2.260,-.034,.048,HOUT)
    for u,v in ((l,a-.056),(b+.056,r)):
        assert v-u>.032
        k.doos(u,v,0,.117,-.030,.039,V.HARD)
        k.doos(u,v,.117,2.155,-.015,.026,HOUT)
        for h in (.117,.976,2.097):
            k.doos(u,v,h,h+.058,.026,.037,LIJST)
    for u in (a-.056,b):
        k.doos(u,u+.056,0,2.155,-.030,.044,LIJST)
        k.doos(u+.004,u+.052,.117,2.155,.044,.052,HOUT)
        if not getattr(B,'web',False):
            for h in (.178,2.089):k.stang((u+.028,h,.052),(u+.028,h,.055),.005,10,True,V.BESLAG)
    p=Kader(B,(0,lijn-.034,z),k.a,k.b,k.c)
    V.blad(p,a,b,.012,2.155,stand,slag,False,DONKER)

def zitting(B,z,l,r,x,y,voor):
    """Bank over de celbreedte met een echte ovale opening in het blad en een los gelegde bril."""
    achter=V.LAND+.017
    def blok(m,a,b,u,v,h,H):B.doos(m,a,u,z+h,b,v,z+H)
    # Vloersokkel, twee dwarsregels en uitneembaar voorpaneel.
    blok(V.HARD,l,r,voor-.063,voor-.025,0,.078)
    blok(LIJST,l,r,voor-.043,voor-.020,.078,.381)
    for a,b in ((l,l+.057),(r-.057,r)):
        blok(HOUT,a,b,voor-.020,voor-.008,.078,.381)
        blok(LIJST,a,b,achter,voor-.043,0,.381)
    for h in (.078,.319):
        blok(HOUT,l+.057,r-.057,voor-.020,voor-.008,h,h+.062)
    blok(LIJST,l+.057,r-.057,achter,achter+.041,.339,.381)
    fijn=not getattr(B,'web',False)
    if fijn:
        k=Kader(B,(0,voor,z),(1,0,0),(0,0,1),(0,1,0))
        for a in (l+.029,r-.029):
            for h in (.113,.348):k.stang((a,h,-.008),(a,h,-.006),.005,10,True,V.BESLAG)
    # Hoekpunten van het blad in dezelfde volgorde als de ring, zonder naad tot in de uitsparing.
    n=14 if fijn else 7
    rechthoek=[]
    for (a,b),(c,d) in (((r,achter),(r,voor)),((r,voor),(l,voor)),((l,voor),(l,achter)),((l,achter),(r,achter))):
        for j in range(n):
            rechthoek.append((a+(c-a)*j/n,b+(d-b)*j/n))
    def ring(h,rx=None,ry=None):
        if not rx:return [(a,b,z+h) for a,b in rechthoek]
        return [(x+rx*cos(i*pi/(2*n)-pi/4),y+ry*sin(i*pi/(2*n)-pi/4),z+h) for i in range(n*4)]
    def verbind(m,rij):
        for a,b in zip(rij,rij[1:]):
            for i in range(len(a)):B.vlak(m,[a[i-1],a[i],b[i],b[i-1]])
    buiten=ring(.381)
    verbind(DONKER,[buiten,ring(.413),ring(.413,.126,.154),ring(.381,.126,.154),buiten])
    voet=ring(.413,.156,.184)
    verbind(LIJST,[voet,ring(.417,.164,.192),ring(.430,.164,.192),ring(.438,.157,.185),
        ring(.441,.131,.159),ring(.436,.121,.149),ring(.421,.118,.146),ring(.413,.121,.150),voet])
    # De binnenbak eindigt binnen de ombouw. De ligging van de afvoer onder de vloer is onbekend.
    rand=ring(.381,.126,.154)
    bodem=ring(.153,.046,.048)
    verbind(V.TEGEL,[rand,ring(.364,.121,.147),ring(.272,.108,.122),ring(.190,.070,.078),bodem])
    B.vlak(V.IJZER,bodem)

def rij(B,lig,g,r):
    z=lig.peil+1.
    a,b,c,d=r['randen']
    lijn=r['lijn']
    for x in (b,c):schot(B,x,lijn,z)
    for i,(l,h) in enumerate(((a,b),(b,c),(c,d))):
        s=r['letter']+str(i+1)
        stand=g.get('standen',{}).get(s,0)
        slag=g.get('scharnieren',{}).get(s,r['slag'][i])
        front(B,z,lijn,l,h,r['front'][i],stand,slag)
        u=l+(HALF if i else 0)
        v=h-(HALF if i<2 else 0)
        zitting(B,z,u,v,*r['toestellen'][i],r['bank'])

NOORD=dict(letter='N',randen=(V.RECHTS+.094,31.581,32.704,V.NOORD-.017),
    front=(31.032,32.123,33.213),lijn=56.010,bank=55.298,
    toestellen=((31.022,55.093),(32.133,55.058),(33.203,55.082)),slag=(1,-1,-1))

def bouw(B,lig,g):
    rij(B,lig,g,ZUID)
    rij(B,lig,g,NOORD)
