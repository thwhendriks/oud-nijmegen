"""Z-07. De drie vakken K op HUA 959-3208. Profiel, inhoud en scharnierstand zijn hypotheses."""
from . import geo,muurkasten as hout,bovenkeuken as wk
from .herenkapsalon import Werk

NAAM="keukenkasten"
OPTIES=dict(aan=True,betrouwbaarheid="C",graden=[0,0,0,0,0,0],planken=True,inhoud=True)
W,O,RUG,RAND=wk.KAST
Z=wk.Z
SCHAAL=(O-W)/(3201-2981)
ASSEN=(W,W+77*SCHAAL,W+147*SCHAAL,O)
FRONT=RUG+31*SCHAAL
VOET=.116
TOP=VOET+hout.DAG
LAAG=(.452,.788,1.103,1.437,1.842)
VERF,EIK,DONKER="wandverf","eiken_licht","eiken_donker"


def dag(i):
    return ASSEN[i]+(.077 if i==0 else .051),ASSEN[i+1]-(.077 if i==2 else .051)


def wand(B,c):
    def blok(m,x,r,y,t,l,h):
        B.doos(m,x,y,Z+l,r,t,Z+h)
    blok(DONKER,W,O,RUG+.002,RUG+.026,0,TOP+.099)
    for i in range(3):
        l,r=dag(i)
        blok(EIK,l,r,RUG+.026,FRONT-.021,0,VOET)
        blok(DONKER,l,r,FRONT-.021,FRONT-.004,.013,VOET)
        blok(VERF,l,r,RUG+.026,FRONT,TOP,TOP+.099)
        if c["planken"]:
            for h in LAAG:
                blok(EIK,l,r,RUG+.026,FRONT-.064,h-.026,h)
                blok(VERF,l,r,FRONT-.064,FRONT-.055,h-.035,h)
                for x in (l,r-.025):
                    blok(EIK,x,x+.025,RUG+.042,FRONT-.077,h-.061,h-.026)
        if B.rijk:
            for j in range(1,8):
                x=l+(r-l)*j/8
                blok(EIK,x-.003,x+.003,RUG+.026,RUG+.031,VOET,TOP)
    for i in range(4):
        a,b=(W if i==0 else dag(i-1)[1]),(O if i==3 else dag(i)[0])
        blok(VERF,a,b,RUG+.026,FRONT,0,TOP+.099)
        blok(EIK,a+.013,b-.013,FRONT,FRONT+.014,.013,TOP+.032)
        if B.rijk:
            for x in (a+.016,b-.024):
                blok(DONKER,x,x+.008,FRONT+.014,FRONT+.018,VOET,TOP)
    # Afgewerkte koof met twee sprongen. De achterstrook raakt de wand zonder die te vervangen.
    for y,h,t,m in ((FRONT+.031,0,.033,VERF),(FRONT+.045,.033,.049,EIK),
                    (FRONT+.093,.049,.114,VERF),(RAND,.114,.137,EIK)):
        blok(m,W,O,RUG+.002,y,TOP+.099+h,TOP+.099+t)


def blad(B,i,k,hoek):
    if not 0<=hoek<=90:raise ValueError("Stand van een front buiten de kastslag")
    l,r=dag(i)
    breed=(r-l)/2
    hart=(l+r)/2
    werk=hout.Werk(Z+VOET,B.detail>=2 and B.rijk)
    # Beide bladen draaien naar de keuken. De verticale ontmoeting blijft vrij van een vaste stijl.
    s=1 if k else -1
    u,v=(-breed,0.) if k else (0.,breed)
    hout.deur(werk,0,u-hout.STIJL,v+hout.STIJL,s,hoek)
    groepen={}
    for naam,mat,vlakken in werk.delen:
        for vlak in vlakken:
            B.vlak(mat,[(hart-y,FRONT+x-hout.FRONT,z) for x,y,z in vlak])
            groepen.setdefault(naam,[]).append(B.v[-1])
    return groepen


def inhoud(B):
    werk=Werk(B)
    for i in range(3):
        l,r=dag(i)
        x=(l+r)/2
        y=FRONT-.207
        for j in range(3):
            u=x+(j-1)*.278
            aantal=(3,5,4)[j] if i==1 else 2
            for k in range(aantal):
                werk.profiel(wk.EMAIL,2,(u,y,Z+LAAG[1]+.014*k),[(0,.062),(.006,.068),
                        (.023,.101),(.028,.115),(.032,.114),(.029,.099),(.009,.058)])
        for k in (-1,0,1):
            u=x+.247*k
            h=.163+.034*((k+i)%3)
            z=Z+LAAG[2]
            werk.profiel("keukenkom",2,(u,y,z),[(0,.069),(.008,.075),(h-.025,.074),
                    (h-.011,.058),(h,.058)])
            werk.profiel(EIK,2,(u,y,z+h),[(0,.063),(.012,.065),(.019,.051),
                    (.020,.014),(.031,.018),(.043,.008)])


def kamer(B,p):
    c=p.data.setdefault(NAAM,dict(OPTIES))
    if not c["aan"] or not p.data[wk.NAAM]["aan"] or not wk.portaal.aan(p):return
    if len(c["graden"])!=6:raise ValueError("Twee bladen per vak")
    vorige=B.v
    B.kies(NAAM)
    wand(B,c)
    if c["inhoud"] and c["planken"]:inhoud(B)
    for i in range(3):
        for k in (0,1):blad(B,i,k,c["graden"][2*i+k])
    B.v[:]=geo.houtrichting(B.v)
    B.v=vorige


def controleer(p,vlakken):
    for mat,vlak in vlakken:
        for x,y,z in vlak:
            if not (W-.0001<=x<=O+.0001 and RUG+.0019<=y<FRONT+.62 and Z-.0001<z<Z+TOP+.2361):
                raise ValueError(f"Keukenkast buiten vak {mat} {x} {y} {z}")
