"""Z-05. Portaal boven wachtkamer III en de buffetten, HUA 959-3208.

Openingen zijn planmaten. De sprong boven het gewelf, betimmering, verlichting
en scharnierzijden zijn werkhypothesen voor de woning van de restaurateur.
"""
from collections import namedtuple
from . import geo
from .torens import woningbordes as bordes
from . import muurkasten as hout

NAAM="woningportaal"
L,H=6.250,6.560
TOP=10.245
WEST,HOOG,LAAG,OOST=-52.200,-48.050,-47.680,-44.270
VOOR,ACHTER=5.798,9.228
START,EIND=6.570,8.860
KOP=6.050
DAG,STIJL=hout.DAG,hout.STIJL
EIK,DONKER,PLEISTER="eiken_licht","eiken_donker","kalk"
OPTIES=dict(aan=True,betrouwbaarheid="C",graden={},armatuur=True,regels=True)
# x,y is het binnenvlak van de portaalwand. De normaal wijst naar de buur.
Opening=namedtuple("Opening","x y nx ny diep z terug")
DEUREN={
    "Z-06":Opening(-49.50,ACHTER,0,1,.196,H,False),
    "Z-11":Opening(WEST,7.490,-1,0,.200,H,False),
    "Z-13":Opening(-49.54,VOOR,0,-1,.294,H,False),
    "Z-08":Opening(-45.960,ACHTER,0,1,.196,L,False),
    "Z-15":Opening(-45.005,KOP,0,-1,.140,L,True),
    "Z-16":Opening(OOST,6.720,1,0,.160,L,False),
    "Z-17":Opening(OOST,8.597,1,0,.160,L,False),
}
OUD={"kamer zuidoost":("Z-13","perron"),"kamer in het midden":("Z-11","oost"),
     "keuken zuid":("Z-06","plein")}
HALF=bordes.KOZIJN


def oud(kamernaam):
    naam,w=OUD[kamernaam]
    q=DEUREN[naam]
    return w,((WEST,HOOG) if q.ny else (VOOR,ACHTER)),TOP


def aan(p):
    return p.w.get(NAAM,True) and p.data.get(NAAM,{}).get("aan",True)


def houtwerk(B,naam,hoek,opening=None):
    """Eén kozijn met een omkeerbaar paneelblad. Dezelfde verbindingen als Z-02."""
    q=opening or DEUREN[naam]
    s=-1 if q.terug else 1
    x=q.x+(0 if q.terug else q.nx*q.diep)
    y=q.y+(0 if q.terug else q.ny*q.diep)
    v=geo.Bouwer(2)
    v.web=not B.rijk or B.detail<2
    v.kies(naam)
    groepen=bordes.deur(v,hoek)
    # Het privaat scharniert bij de kant van de trap. De andere stand blokkeert de bergplaats.
    spiegel=naam=="Z-15"
    kleuren={bordes.EIK:EIK,bordes.HOUT:DONKER,"kozijn_licht":"wandverf",
             "gietijzer":"ijzer","uurkoper":"beslag"}
    def wereld(punt):
        a,b,z=punt
        u=(a-bordes.X)*(-1 if spiegel else 1)
        d=b-bordes.ACHTER
        if d<-.135:d+=.140-q.diep
        return (x+s*(u*q.ny+d*q.nx),y+s*(-u*q.nx+d*q.ny),z+bordes.P+q.z-L)
    uit={}
    for groep,delen in groepen.items():
        rij=uit[groep]=[]
        for mat,vlak in delen:
            B.vlak(kleuren[mat],[wereld(punt) for punt in (vlak[::-1] if spiegel else vlak)])
            rij.append(B.v[-1])
    return uit


def vlak(B,mat,q,a,b,l,h,d,e):
    """Vanuit de normaal van een wand. De maat langs de wand neemt toe in x of y."""
    def punt(u,v):
        return q.x+abs(q.ny)*u+q.nx*v,q.y+abs(q.nx)*u+q.ny*v
    x,y=punt(a,d)
    u,v=punt(b,e)
    B.doos(mat,x,y,l,u,v,h)


def lambris(B,q,a,b,aanzet=True):
    if b-a<.004:return
    z=q.z
    for l,h,d,mat in ((0,.119,.021,DONKER),(.119,.135,.029,EIK),(.135,.15,.022,DONKER),
                      (.15,.935,.008,"wandverf"),(.935,.982,.020,DONKER),
                      (.982,1.005,.033,EIK),(1.005,1.017,.020,DONKER)):
        vlak(B,mat,q,a,b,z+l,z+h,-d,0)
    if aanzet and b-a>.18:
        n=max(1,round((b-a)/.41))
        for i in range(n):
            u,v=a+(b-a)*i/n,a+(b-a)*(i+1)/n
            for t in (u+.006,v-.022):
                vlak(B,"wandverf",q,t,t+.016,z+.15,z+.935,-.016,-.008)
            for h in (.172,.891):
                vlak(B,"wandverf",q,u+.022,v-.022,z+h,z+h+.023,-.016,-.008)
            if B.rijk:
                vlak(B,"wandverf",q,u+.039,v-.039,z+.214,z+.873,-.011,-.008)


def wand(B,q,a,b,dicht=False):
    """Plaats tussen de hoeken, met passtroken naast de architraven."""
    z=q.z
    kop=z+.013+DAG+STIJL
    vakken=[(a,b)] if dicht else [(a,-HALF),(HALF,b)]
    for l,h in vakken:
        if h-l<=.00001:continue
        vlak(B,PLEISTER,q,l,h,z-.030,TOP,0,q.diep)
        u=l if l!=HALF else l+.054
        v=h if h!=-HALF else h-.054
        lambris(B,q,u,v)
    if not dicht:
        vlak(B,PLEISTER,q,-HALF,HALF,kop,TOP,0,q.diep)
        vlak(B,"hardsteen",q,-HALF,HALF,z-.030,z+.013,0,q.diep)
    for l,h,d in ((.128,.104,.018),(.104,.075,.027),(.075,.035,.044),(.035,0,.072)):
        vlak(B,"kalk",q,a,b,TOP-l,TOP-h,-d,0)


def vloer(B,x,r,y,t,z):
    n=round((r-x)/.153)
    breed=(r-x)/n
    # De doorlopende laag onder de planken sluit de kleine voegen naar beneden af.
    B.doos("planken_naad",x,y,z-.030,r,t,z-.004)
    for i in range(n):
        l=x+i*breed
        mat="planken_"+str((i*5+i//3)%3)
        B.doos(mat,l+.00045,y,z-.004,l+breed-.00045,t,z)
        if B.rijk:
            for a in (y+.047,t-.047):
                for f in (.18,.82):
                    B.paal(DONKER,l+f*breed,a,z-.002,z+.0004,.002,6)
    B.doos(PLEISTER,x,y,TOP,r,t,TOP+.075)


def overgang(B,regels):
    """Het plafond van III steekt 260 mm boven het lage peil uit."""
    # De twee vrijstaande penanten van X 3351..3373. Boven de brede passage één latei.
    for y,t in ((5.504,START),(EIND,9.424)):
        B.doos(PLEISTER,HOOG,y,L-.03,LAAG,t,TOP+.075)
    B.doos(PLEISTER,HOOG,START,H+2.665,LAAG,EIND,TOP+.075)
    B.doos(EIK,HOOG,START,H+2.632,LAAG,EIND,H+2.665)
    B.doos(EIK,HOOG,START,L,HOOG+.023,EIND,H)
    B.doos(DONKER,HOOG+.023,START,L,LAAG,EIND,H-.155-.046)
    B.doos(EIK,HOOG+.023,START,H-.155-.046,LAAG,EIND,H-.155)
    for x,z in ((LAAG,H-.155),(HOOG+.023,H)):
        B.doos(EIK,x,START,z-.038,x+.017,EIND,z)
        B.doos(DONKER,x,START,z-.049,x+.010,EIND,z-.038)
    for y,s in ((START,1),(EIND,-1)):
        def strook(mat,l,h,d):
            B.doos(mat,HOOG,y,l,LAAG+.024,y+s*d,h)
        strook(DONKER,L,H+.10,.022)
        strook(EIK,H+.10,H+.13,.030)
        strook("wandverf",H+.13,H+2.632,.009)
        if regels:
            a,b=(HOOG-.121,y+s*.075,H+.912),(LAAG+.121,y+s*.075,L+.912)
            B.staaf(EIK,a,b,.032,20 if B.rijk else 8)
            for f in (.28,.72):
                x=(1-f)*a[0]+f*b[0]
                z=(1-f)*a[2]+f*b[2]
                B.staaf("beslag",(x,y,z-.069),(x,y+s*.075,z-.069),.011,10)
                B.staaf("beslag",(x,y+s*.075,z-.071),(x,y+s*.075,z-.019),.011,10)
    for x,s,z,laag,hoog in ((HOOG,-1,H,VOOR,ACHTER),(LAAG,1,L,KOP,ACHTER)):
        for y,t in ((laag,START),(EIND,hoog)):
            lambris(B,Opening(x,0,-s,0,0,z,False),y,t)
        for a,b in ((START-.078,START),(EIND,EIND+.078)):
            B.doos(EIK,x,a,z,x+s*.026,b,H+2.660)
        B.doos(EIK,x,START-.078,H+2.66,x+s*.034,EIND+.078,H+2.746)


def lichtpunt(B,x,y):
    # Afneembare hanglamp, zonder lichtbron. Geen geïdentificeerde armatuur.
    n=24 if B.rijk else 10
    for z,r,h in ((TOP-.022,.106,.022),(TOP-.045,.072,.023),(TOP-.103,.030,.058),
                  (TOP-.816,.006,.713),(TOP-.863,.048,.047)):
        B.paal("beslag",x,y,z,z+h,r,n)
    rij=[(-.86,.049),(-.88,.113),(-.916,.148),(-.975,.167),(-1.04,.159),
         (-1.083,.121),(-1.109,.055),(-1.114,.002)]
    for (a,r),(b,t) in zip(rij,rij[1:]):
        B.ring("room",x,y,r,TOP+a,t,TOP+b,n)


def kamer(B,p,schil=None):
    c=p.data.setdefault(NAAM,dict(OPTIES))
    if not aan(p):return
    vorige=B.v
    B.kies(NAAM)
    vloer(B,WEST,HOOG,VOOR,ACHTER,H)
    vloer(B,LAAG,OOST,KOP,ACHTER,L)
    # Onder de terugliggende strook vóór de bestaande balklaag, vrij van B3-01.
    B.doos(PLEISTER,LAAG,KOP,6.026,-46.71,6.57,6.220)
    overgang(B,c["regels"])
    for naam,a,b in (("Z-06",WEST,HOOG),("Z-13",WEST,HOOG),("Z-11",VOOR,ACHTER),
                     ("Z-08",LAAG,OOST),("Z-15",-45.64,OOST),("Z-16",KOP,7.660),("Z-17",7.660,ACHTER)):
        q=DEUREN[naam]
        u=q.x if q.ny else q.y
        wand(B,q,a-u,b-u)
        houtwerk(B,naam,c["graden"].get(naam,0))
    # K heeft zijn ingang in de westelijke tussenmuur, zie X 3362 Y 4631.
    wand(B,Opening(0,KOP,0,-1,.140,L,False),LAAG,-46.960,True)
    if c["armatuur"]:
        lichtpunt(B,-50.13,7.49)
        lichtpunt(B,-45.95,7.87)
    B.v[:]=geo.houtrichting(B.v)
    B.v=vorige


def controleer(p,vlakken):
    for mat,vlak in vlakken:
        for x,y,z in vlak:
            if not (-53.13<x<-43.38 and 4.71<y<10.287 and 6.025<z<10.321 and
                    (x>HOOG-.001 or z>H-.031)):
                raise ValueError(f"Woningportaal buiten grens {mat} {x} {y} {z}")
