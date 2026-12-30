"""B7-03, de twee K's. N3 november 1935 op gebouwde schaal, maten in meter.

De revisie tekent twee openingen naar de chef. Geen Nijmeegs aanzicht.
Paneelindeling en planken naar Weert, beslag en draairichting invulling C.
"""
from math import cos, sin, pi, radians

VAKKEN=((4.770,6.282,5.080,5.975, 1), (6.414,7.970,6.805,7.655,-1))
OPTIES=dict(aan=True,betrouwbaarheid="C",graden=[0,0],planken=True)
RUG,VOERING,NEGGE,FRONT=20.030,20.175,21.230,21.480
DAG,STIJL,TOP=2.168,.057,6.220
AS=FRONT+.015
EIK="eiken_licht"
VERF="wandverf"
LIJST="lijst"

def binnen(p,x,y,z):
    eps=.00003
    return (RUG-eps<=x<=22.37+eps and 4.51-eps<=y<=8.144+eps and p.z-.036-eps<=z<=TOP+eps
            and (y>=4.77-eps or x<=NEGGE+eps) and (x<=FRONT+eps or y<=7.97+eps))


class Werk:
    """Lagen van een gesloten profiel. Alle maten zijn lokaal vanaf vloerpeil."""
    def __init__(self,z,fijn):
        self.z,self.fijn=z,fijn
        self.delen=[]
        self.groep="wand"
        self.asdeur=None

    def wereld(self,x,y,h):
        if self.asdeur:
            v,s,c,d=self.asdeur
            return AS+x*c+y*d,v+s*(y*c-x*d),self.z+h
        return x,y,self.z+h

    def huid(self,mat,lagen):
        """Elke ring heeft dezelfde hoekvolgorde, gezien van de zichtkant."""
        a=[[self.wereld(*punt) for punt in laag] for laag in lagen]
        if self.asdeur and self.asdeur[1]<0:
            a=[laag[::-1] for laag in a]
        vl=[a[0][::-1],a[-1]]
        for r,t in zip(a,a[1:]):
            vl.extend([r[i-1],r[i],t[i],t[i-1]] for i in range(len(r)))
        self.delen.append((self.groep,mat,vl))

    def blok(self,mat,x,X,y,Y,h,H):
        assert x<X and y<Y and h<H,(self.groep,x,X,y,Y,h,H)
        self.huid(mat,[[(i,y,h),(i,Y,h),(i,Y,H),(i,y,H)] for i in (x,X)])

    def draai(self,mat,as_,hart,profiel):
        n=12 if self.fijn else 8
        lagen=[]
        for d,r in profiel:
            ring=[]
            for j in range(n):
                t=2*pi*j/n
                v=list(hart)
                for k,u in enumerate((d,r*cos(t),r*sin(t))):
                    v[(as_+k)%3]+=u
                ring.append(v)
            lagen.append(ring)
        self.huid(mat,lagen)

    def lijst(self,mat,profiel,y,Y,h,H,onder=True):
        """Vier zijden in verstek. Per knik de diepte en de insprong naar het midden."""
        lagen=[[(x,y+i,h+i),(x,Y-i,h+i),(x,Y-i,H-i),(x,y+i,H-i)] for x,i in profiel]
        for j in range(4):
            if j==0 and not onder:continue
            r,t=([l[k] for l in lagen] for k in (j,(j+1)%4))
            self.huid(mat,[r,t])

    def pen(self,x,y,h,mat="beslag"):
        if self.fijn:
            self.draai(mat,0,(x,y,h),[(0,.0036),(.001,.0036),(.0016,.0023)])


def wanden(w,p,eind):
    """Wandstroken tussen de openingen. Achterkant sluit op de rug van B7-01."""
    b,z=w.blok,p.z
    w.groep="rug"
    b("kalk",RUG,VOERING,4.77,7.97,0,TOP-z)
    w.groep="wand"
    b("kalk",RUG,NEGGE,4.51,4.77,0,TOP-z)
    b("kalk",RUG,FRONT,7.97,8.130,0,TOP-z)
    if eind>8.130:
        b("kalk",RUG,FRONT,8.130,eind,0,TOP-z)
    b("kalk",VOERING,NEGGE,VAKKEN[0][1],VAKKEN[1][0],0,TOP-z)
    for i,(a,d,l,r,s) in enumerate(VAKKEN):
        w.groep="front"+str(i)
        b("kalk",NEGGE,FRONT,a,l,0,DAG+STIJL)
        b("kalk",NEGGE,FRONT,r,d,0,DAG+STIJL)
        b("kalk",NEGGE,FRONT,a,d,DAG+STIJL,TOP-z)
        w.groep="plafond"+str(i)
        b("kalk",VOERING,NEGGE,a,d,5.93-z,TOP-z)
        w.groep="vloer"+str(i)
        for j in range(8):
            b("planken_"+str((i+2*j)%3),VOERING,NEGGE,a+(d-a)*j/8,a+(d-a)*(j+1)/8,-.028,0)
        b("eiken_bureau",NEGGE,FRONT,l,r,-.028,0)
    w.groep="frontmidden"
    b("kalk",NEGGE,FRONT,VAKKEN[0][1],VAKKEN[1][0],0,TOP-z)
    b("eiken_donker",FRONT,FRONT+.019,VAKKEN[0][1],VAKKEN[1][0],0,.13)
    b(EIK,FRONT,FRONT+.025,VAKKEN[0][1],VAKKEN[1][0],.13,.149)


def binnenwerk(w,i,a,d):
    """Open stelling als losse invulling op draagregels met twee middenconsoles."""
    b=w.blok
    w.groep="stelling"+str(i)
    for y in (a,d-.022):
        b("eiken_donker",VOERING,NEGGE,y,y+.022,0,.117)
    b("eiken_donker",VOERING,VOERING+.022,a+.022,d-.022,0,.117)
    hoogten=((.338,.727,1.116,1.505,1.894),(.842,1.578,1.994))[i]
    for j,h in enumerate(hoogten):
        x=VOERING+(.585 if i and not j else .426)
        for y in (a,d-.034):
            b("eiken_bureau",VOERING,x-.021,y,y+.034,h-.05,h)
        b("eiken_bureau",VOERING,VOERING+.034,a+.034,d-.034,h-.05,h)
        n=4 if i and not j else 3
        for k in range(n):
            l=VOERING+(x-VOERING)*k/n
            r=VOERING+(x-VOERING)*(k+1)/n
            b(EIK,l,r,a+.002,d-.002,h,h+.025)
        b("eiken_bureau",x,x+.014,a+.002,d-.002,h-.006,h+.026)
        # Twee geschraagde steunen, met de schuinte afgekort tegen stijl en ligger.
        for y in (a+.468,d-.468):
            b("ijzer",VOERING,VOERING+.018,y-.012,y+.012,h-.217,h-.05)
            b("ijzer",VOERING+.034,x-.032,y-.012,y+.012,h-.014,h)
            w.huid("ijzer",[[(VOERING+.018,v,h-.206),(VOERING+.018,v,h-.186),
                             (x-.064,v,h-.014),(x-.038,v,h-.014)] for v in (y-.007,y+.007)])
            w.pen(VOERING+.018,y,h-.108,"staal")


def kozijn(w,i,l,r):
    w.groep="kozijn"+str(i)
    b=w.blok
    for a,d in ((l,l+STIJL),(r-STIJL,r)):
        b(EIK,FRONT-.112,FRONT,a,d,0,DAG)
    b(EIK,FRONT-.112,FRONT,l,r,DAG,DAG+STIJL)
    # Driedelige sponning met enkele millimeters speling achter het deurblad.
    a,d=l+STIJL,r-STIJL
    for y in (a,d-.016):
        b(LIJST,FRONT-.091,FRONT-.049,y,y+.016,0,DAG-.016)
    b(LIJST,FRONT-.091,FRONT-.049,a,d,DAG-.016,DAG)
    for y in (l-.054,r-.041):
        b(EIK,FRONT,FRONT+.022,y,y+.095,.0015,DAG+STIJL)
        b("eiken_bureau",FRONT,FRONT+.029,y-.002,y+.097,0,.0015)
        if w.fijn:
            for v in (y+.009,y+.076):
                b("eiken_bureau",FRONT+.022,FRONT+.028,v,v+.009,.135,DAG+STIJL)
            for h in (.28,1.22,2.095):w.pen(FRONT+.022,y+.044,h)
    b(EIK,FRONT,FRONT+.022,l-.054,r+.054,DAG+STIJL,DAG+STIJL+.083)
    b("eiken_bureau",FRONT,FRONT+.031,l-.064,r+.064,DAG+STIJL+.083,DAG+STIJL+.100)
    if w.fijn:
        b(LIJST,FRONT+.022,FRONT+.028,l-.054,r+.054,DAG+STIJL+.01,DAG+STIJL+.019)
    # Afgewerkte stukken plint tot tegen de twee deurlijsten.
    u,v=VAKKEN[i][:2]
    for y,Y in ((u,l-.055),(r+.055,v)):
        b("eiken_donker",FRONT,FRONT+.019,y,Y,0,.13)
        b(EIK,FRONT,FRONT+.025,y,Y,.13,.149)


def paneel(w,a,d,h,H):
    """Spiegel in een dunne tong, geprofileerde lijst aan weerszijden van het blad."""
    profiel=[(-.046,0),(-.040,.014),(-.037,.018),(-.036,.022),(-.036,0)]
    # Elke buitenlijst ligt over de rand van de spiegel en sluit op het raamwerk.
    if not w.fijn:profiel=[(-.046,0),(-.036,.022),(-.036,0)]
    w.lijst(VERF,profiel,a,d,h,H)
    w.lijst(VERF,[(-.064-x,i) for x,i in profiel[::-1]],a,d,h,H)
    lagen=[(-.036,0),(-.028,0)]
    w.huid(VERF,[[(x,a+j,h+j),(x,d-j,h+j),(x,d-j,H-j),(x,a+j,H-j)] for x,j in lagen])
    for x,X in [(-.041,-.036),(-.028,-.023)]:
        w.blok(VERF,x,X,a+.033,d-.033,h+.033,H-.033)


def deur(w,i,l,r,s,graden):
    """Eén uitneembaar blad met doorgaande stijlen en drie panelen zoals in Weert."""
    assert 0<=graden<=95
    b=w.blok
    w.groep="blad"+str(i)
    w.asdeur=(l+STIJL if s==1 else r-STIJL,s,cos(radians(graden)),sin(radians(graden)))
    a,d=.004,r-l-2*STIJL-.006
    u,v=a+.093,d-.093
    for y,Y in ((a,u),(v,d)):
        b(VERF,-.046,-.018,y,Y,.010,DAG-.004)
    for h,H in ((.010,.173),(.990,1.134),(DAG-.104,DAG-.004)):
        b(VERF,-.046,-.018,u,v,h,H)
        if w.fijn:
            for j in (a+.036,d-.036):
                for z in (h+.025,H-.025):
                    w.pen(-.018,j,z,"eiken_donker")
    m=(u+v)/2
    b(VERF,-.046,-.018,m-.029,m+.029,.173,.990)
    paneel(w,u,m-.029,.173,.990)
    paneel(w,m+.029,v,.173,.990)
    paneel(w,u,v,1.134,DAG-.104)
    # Schild, sleutelgat, rozet, geknikte kruk met verdikt uiteinde.
    k=d-.050
    b("beslag",-.018,-.015,k-.020,k+.020,.953,1.129)
    w.draai("ijzer",0,(-.015,k,1.001),[(0,.006),(.001,.006)])
    b("ijzer",-.015,-.014,k-.002,k+.002,.987,.996)
    w.draai("beslag",0,(0,k,1.076),[(-.015,.018),(-.009,.018),(-.006,.010),(.030,.010),(.037,.013)])
    w.draai("beslag",1,(.031,k,1.076),[(-.118,.007),(-.113,.011),(-.103,.011),(-.099,.008),(-.025,.010),(-.020,.012),(0,.012)])
    for h in (.965,1.116):w.pen(-.015,k,h)
    for h in (.247,1.091,1.953):
        w.groep="bladbeslag"+str(i)
        b("ijzer",-.018,-.015,.004,.046,h-.015,h+.015)
        b("ijzer",-.015,0,.003,.008,h-.015,h+.015)
        w.draai("ijzer",2,(0,0,h),[(-.015,.007),(.015,.007)])
        w.pen(-.015,.031,h)
    w.asdeur=(w.asdeur[0],s,1,0)
    w.groep="paumelles"+str(i)
    for h in (.247,1.091,1.953):
        for j in (-1,1):
            t=h+j*.027
            b("ijzer",-.015,-.013,-.015,-.004,t-.01,t+.01)
            b("ijzer",-.013,0,-.008,-.003,t-.010,t+.010)
            w.draai("ijzer",2,(0,0,t),[(-.012,.007),(.012,.007)])
        w.draai("beslag",2,(0,0,h),[(.039,.007),(.042,.008),(.046,.004)])
    w.asdeur=None


def delen(p,fijn,graden,planken=True):
    w=Werk(p.z,fijn)
    eind=next((k["y_m"][0] for k in p.data["kamers"]["kamer"] if k["naam"]=="telegrafie"),8.143)
    wanden(w,p,eind)
    for i,(a,d,l,r,s) in enumerate(VAKKEN):
        if planken:binnenwerk(w,i,a,d)
        kozijn(w,i,l,r)
        deur(w,i,l,r,s,graden[i])
    return w.delen


def kamer(B,p):
    from .geo import houtrichting
    m=p.data.setdefault("muurkasten",dict(OPTIES))
    if not m["aan"] or not p.data["garderobe"]["aan"]:return
    vorige=B.v
    B.kies("muurkasten")
    for groep,mat,vlakken in delen(p,B.detail>1 and B.rijk,m["graden"],m["planken"]):
        for v in vlakken:
            # Eén rug. Het gedeelde contactvlak op x 20,03 staat al in B7-01.
            if all(abs(q[0]-RUG)<1e-8 and q[1]<=8.13001 for q in v):continue
            B.vlak(mat,v)
    B.v[:]=houtrichting(B.v)
    B.v=vorige
