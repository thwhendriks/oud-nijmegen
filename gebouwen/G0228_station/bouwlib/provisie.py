"""Z-08. Provisie volgens blad 8. De stelling is een losse vergelijking met Weert."""
from . import geo,woningportaal as wp,bovenkeuken as wk
from .herenkapsalon import Werk

NAAM="provisie"
OPTIES=dict(aan=True,betrouwbaarheid="C",stelling=True,voorraad=True,licht=True,schacht=False)
W,O,V,A=-47.520,-44.270,9.424,14.960
Z,H=wp.L,wp.TOP
KNIK,VOET=13.414,7.838
EIK,DONKER,KALK="eiken_licht","eiken_donker","kalk"
KEER=-44.110
STAAND=(9.986,10.971,11.956,12.941,13.926)
DIEP,VOOR=O-.064,O-.507


def kruin(y):
    return H-max(0,y-KNIK)*(H-VOET)/(A-KNIK)


def prisma(B,mat,l,r,ring):
    """Gesloten dwarsprofiel, ring loopt tegen de klok in gezien vanaf +x."""
    a,b=[[(x,y,z) for y,z in ring] for x in (l,r)]
    B.vlak(mat,a[::-1])
    B.vlak(mat,b)
    for i in range(len(ring)):
        B.vlak(mat,[a[i-1],a[i],b[i],b[i-1]])


def vloer(B,p):
    x,e,y,t=p.data["uitgifte"]["lift_m"]
    # Houd de opening van de uitgifte exact aan, met rondom een uitgewisseld randdeel.
    for a,b,u,v in ((W,x,V,A),(x,e,V,y),(x,e,t,A),(e,O,V,A)):
        B.doos("planken_naad",a,u,Z-.030,b,v,Z-.004)
        n=max(1,round((b-a)/.148))
        for i in range(n):
            l=a+(b-a)*i/n
            r=a+(b-a)*(i+1)/n
            B.doos("planken_"+str((i*5+i//3)%3),l+.0004,u,Z-.004,r-.0004,v,Z)
            if B.rijk:
                for s in (u+.044,v-.044):
                    for d in (l+.025,r-.025):
                        B.paal(DONKER,d,s,Z,Z+.0005,.0021,7)


def kap(B):
    lijn=[(V,Z-.030),(A,Z-.030),(A,VOET+.066),(KNIK,H+.066),(V,H+.066)]
    prisma(B,KALK,O,KEER,lijn)
    einde=wk.DOOR.y+wp.HALF
    prisma(B,KALK,wp.LAAG,W,[(einde,Z-.030),*lijn[1:-1],(einde,H+.066)])
    prisma(B,KALK,W,O,[(A,Z-.030),(A+.069,Z-.030),(A+.069,kruin(A+.069)+.066),(A,VOET+.066)])
    B.doos(KALK,W,V,H,O,KNIK,H+.066)
    prisma(B,KALK,W,O,[(KNIK,H),(A,VOET),(A,VOET+.066),(KNIK,H+.066)])
    # Gordingen onder het steile dakvlak, los van de gesloten binnenbekleding.
    for y in (KNIK+.078,14.238):
        l,r=y-.043,y+.043
        prisma(B,EIK,W,O,[(l,kruin(l)-.138),(r,kruin(r)-.138),(r,kruin(r)),(l,kruin(l))])
    for y in (V,KNIK-.067):
        B.doos("wandverf",W,y,H-.071,O,y+.067,H)
    for x in (W,O-.056):
        B.doos("wandverf",x,V+.067,H-.071,x+.056,KNIK-.067,H)
    q=wp.DEUREN["Z-08"]
    opening=wp.HALF+.067
    for d,h,t in ((.021,0,.120),(.028,.120,.130),(.018,.130,.144)):
        B.doos(DONKER,W,A-d,Z+h,O,A,Z+t)
        B.doos(DONKER,O-d,V,Z+h,O,A-d,Z+t)
        B.doos(DONKER,W,V,Z+h,q.x-opening,V+d,Z+t)
        B.doos(DONKER,q.x+opening,V,Z+h,O-d,V+d,Z+t)
        for l,r in ((V+d,10.203),(11.340,wk.DOOR.y-opening),(wk.DOOR.y+opening,A-d)):
            B.doos(DONKER,W,l,Z+h,W+d,r,Z+t)


def afdekking(B,p):
    """Voorlopige dichte bekleding rondom het vak tot de zelfstandige lift is geplaatst."""
    a,b,l,r=p.data["uitgifte"]["lift_m"]
    e=b+.067
    for u,v in ((l-.055,l),(r-.055,r)):
        B.doos(KALK,W,u,Z,e,v,H)
    B.doos(KALK,b,l,Z,e,r-.055,H)
    B.doos(DONKER,b,l-.055,Z,e+.022,r,Z+.139)
    B.doos(DONKER,b,l-.055,H-.088,e+.038,r,H)


def pot(B,gerei,x,y,z,i):
    mat=(wk.EMAIL,"keukenkom","keukensteen")[i%3]
    r=.067 if i%2 else .082
    h=.175 if i%2 else .228
    fijn=B.rijk and B.detail>1
    rij=[(0,r*.83),(.009,r*.95),(.025,r),(h-.035,r),(h-.014,r*.76),(h,r*.76)]
    gerei.profiel(mat,2,(x,y,z),rij if fijn else rij[::2]+rij[-1:])
    gerei.profiel(DONKER,2,(x,y,z+h),[(0,r*.81),(.011,r*.81),(.016,r*.72)])
    if fijn:
        gerei.profiel(mat,2,(x,y,z+h+.016),[(0,.010),(.009,.015),(.015,.013)])
        for k in (.046,h-.056):
            B.ring("keukenkoper",x,y,r+.0008,z+k,r+.0008,z+k+.006,28)


def krat(B,x,y,z):
    B.doos(EIK,x,y,z,x+.318,y+.609,z+.019)
    for a in (x+.023,x+.268):
        for d in (y+.023,y+.559):
            B.doos(EIK,a,d,z+.019,a+.027,d+.027,z+.247)
    for i in range(3):
        h=z+.019+i*.079
        for a in (x,x+.295):
            B.doos(EIK,a,y,h,a+.023,y+.609,h+.070)
            if B.rijk:
                for d in (y+.035,y+.574):
                    B.staaf("ijzer",(a-.001,d,h+.031),(a+.024,d,h+.031),.003,7)
        for d in (y,y+.586):
            for a,b in ([(.023,.295)] if i<2 else [(.023,.102),(.216,.295)]):
                B.doos(EIK,x+a,d,h,x+b,d+.023,h+.070)


def stelling(B,inhoud):
    gerei=Werk(B)
    for y in STAAND:
        for x in (VOOR,DIEP-.044):
            B.doos(EIK,x,y-.025,Z,x+.044,y+.025,Z+2.214)
            B.doos(DONKER,x-.005,y-.028,Z,x+.049,y+.028,Z+.051)
        for h in (.172,.584,1.016,1.434,1.853,2.214):
            B.doos(DONKER,VOOR+.044,y-.026,Z+h-.043,DIEP-.044,y+.026,Z+h)
            if B.rijk:
                B.staaf("beslag",(VOOR-.002,y,Z+h-.018),(VOOR+.002,y,Z+h-.018),.005,10)
    for s,(a,b) in enumerate(zip(STAAND,STAAND[1:])):
        for j,k in enumerate((.172,.584,1.016,1.434,1.853,2.214)):
            h=Z+k
            B.doos(EIK,VOOR+.044,a+.0007,h,DIEP-.044,b-.0007,h+.024)
            B.doos(EIK,VOOR+.017,a+.025,h,VOOR+.044,b-.025,h+.024)
            if B.rijk:
                B.doos(DONKER,VOOR+.013,a+.025,h+.005,VOOR+.017,b-.025,h+.011)
                if j in (1,2,3):
                    B.doos("beslag",VOOR+.009,a+.407,h,VOOR+.013,a+.578,h+.024)
                    B.doos(wk.EMAIL,VOOR+.008,a+.415,h+.004,VOOR+.009,a+.570,h+.020)
            if inhoud:
                if j==0 or (s,j)==(1,1):
                    krat(B,VOOR+.058,a+.18,h+.024)
                elif (s,j) in ((0,1),(0,3),(1,3),(2,2),(3,4)):
                    for i in range(3+(s+j)%2):
                        pot(B,gerei,VOOR+.161+.066*(i%2),a+.158+.215*i,h+.024,s+i+j)
        if s in (0,3):
            y,t=(a,b) if s==0 else (b,a)
            B.staaf("ijzer",(DIEP+.003,y,Z+.229),(DIEP+.003,t,Z+2.147),.009,8)


def kamer(B,p):
    c=p.data.setdefault(NAAM,dict(OPTIES))
    if not c["aan"] or not wp.aan(p) or not p.data.get(wk.NAAM,wk.OPTIES)["aan"]:
        return
    vorige=B.v
    B.kies(NAAM)
    vloer(B,p)
    kap(B)
    if not c["schacht"]:
        afdekking(B,p)
    if c["stelling"]:
        stelling(B,c["voorraad"])
    if c["licht"]:
        wp.lichtpunt(B,-45.745,11.677)
    B.v[:]=geo.houtrichting(B.v)
    B.v=vorige


def controleer(p,vlakken):
    for mat,vlak in vlakken:
        for x,y,z in vlak:
            if not (wp.LAAG-.001<x<KEER+.001 and V-.001<y<A+.070 and Z-.031<z<kruin(y)+.067):
                raise ValueError(f"Provisie buiten grens {mat} {x} {y} {z}")
