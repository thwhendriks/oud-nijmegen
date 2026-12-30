"""Z-06. Keuken boven III. 959-3208, 959-3207 en jaarverslag 1917.
De hardgebakken vloer en de plaats van de spoelbak zijn onderbouwd.
De kraan, kookplaten, losse tafel en afwerking zijn verwijderbare invullingen.
"""
from math import sin,cos,pi
from . import geo,materialen,woningportaal as portaal
from .herenkapsalon import Werk
from .interieur_detail import buis

NAAM="bovenkeuken"
OPTIES=dict(aan=True,betrouwbaarheid="C",graden=0,fornuis=True,tafel=True,
            kraan=True,lampen=True,los=True)
W,O,V,A=-57.675,-48.050,9.424,14.960
Z,H=portaal.H,10.490
KAST=(-54.20,-50.47,V,V+.704)
STOOK=12.411
LIFT=(10.258,11.340)
DOOR=portaal.Opening(portaal.LAAG,12.37,1,0,.160,portaal.L,False)
BESLAG,IJZER,EIK,DONKER="beslag","ijzer","eiken_licht","eiken_donker"
WIT,STEEN,EMAIL,ZWART="kalk","keukensteen","keukenemail","keukenijzer"


def stoffen():
    kleurlijst=[(STEEN,(.244,.226,.194),.76,0),(EMAIL,(.76,.735,.657),.19,.016),
                (ZWART,(.044,.045,.041),.34,.63),("keukenvoeg",(.204,.190,.155),.81,0),
                ("keukenkom",(.49,.53,.44),.34,0),("keukenkoper",(.48,.176,.065),.26,.83)]
    for i,k in enumerate((.89,.94,1.0,1.035)):
        kleurlijst.append(("keukentegel"+str(i),tuple(v*k for v in (.478,.388,.292)),.50,0))
    for naam,rgb,r,m in kleurlijst:
        materialen.effen(naam,(*rgb,1),r,m)


def vloer(B):
    # De onderzijde blijft boven de afdekking op z 6,510 van wachtkamer III.
    B.doos("keukenvoeg",W,V,Z-.039,O,A,Z-.012)
    n,m=48,28
    for i in range(n):
        for j in range(m):
            x,t=[W+(O-W)*q/n for q in (i,i+1)]
            y,u=[V+(A-V)*q/m for q in (j,j+1)]
            mat="keukentegel"+str((i*3+j*5+i*j//3+i*i//5+j*j//7)%4)
            x,t,y,u=x+.0017,t-.0017,y+.0017,u-.0017
            hoek=[(x,y),(t,y),(t,u),(x,u)]
            B.vlak(mat,[(*p,Z) for p in hoek])
            for k,q in enumerate(hoek):
                p=hoek[k-1]
                B.vlak(mat,[(*p,Z-.012),(*q,Z-.012),(*q,Z),(*p,Z)])
    B.doos(WIT,W,V,H,O,A,H+.083)


def perronramen(p):
    maten=p.perron["paviljoen_boven"]
    zij=p.w["fries"]["nissen_perron"]
    middel=p.w["assen_voor_m"][1]
    vv=p.w["voorgevel"]
    for x,k in (((zij[0][0]+zij[0][1])/2,"zij"),(middel,"midden"),((zij[1][0]+zij[1][1])/2,"zij")):
        v=maten[k]
        breed=v["breedte_m"]
        y=p.perron["y_gevel_m"]-vv["hoek_m" if k=="midden" else "veld_m"]-.20
        top=min(v["geboorte_m"],v.get("lat_m",[99])[0])
        yield (x-breed/2,x+breed/2,y,v["dorpel_m"],top,v["kalf_m"])


def gevel(B,p):
    vorig=W
    for l,r,glas,z,h,k in perronramen(p):
        B.doos(WIT,vorig,A,Z-.04,l,A+.085,H+.062)
        vorig=r
        B.doos(WIT,l,A,Z-.04,r,A+.085,z-.037)
        B.doos(WIT,l,A,h,r,glas,H+.062)
        for x,s in ((l,1),(r,-1)):
            B.vlak(WIT,[(x,A,z),(x,glas,z),(x,glas,h),(x,A,h)][::s])
            B.doos("kozijn_licht",x,A,z,x+.066*s,glas,h)
            B.doos("kozijn_licht",x,A-.029,z,x-.076*s,A,h+.085)
            B.doos(EIK,x-.047*s,A-.035,z,x-.058*s,A-.029,h+.085)
        B.doos(STEEN,l-.066,A-.094,z-.037,r+.066,A,z)
        B.doos(STEEN,l,A,z-.037,r,glas,z)
        B.doos("kozijn_licht",l,A-.025,h,r,A,h+.085)
        for a,b in ((z,z+.07),(k-.032,k+.032),(h-.06,h)):
            B.doos("kozijn_licht",l+.066,A+.007,a,r-.066,glas,b)
        mid=(l+r)/2
        for a,b in ((z+.07,k-.032),(k+.032,h-.06)):
            B.doos("kozijn_licht",mid-.042,A+.008,a,mid+.042,glas,b)
        if B.rijk:
            for x in (mid-.023,mid+.023):
                B.doos(BESLAG,x-.011,A-.002,z+.983,x+.011,A+.008,z+1.106)
            B.staaf(BESLAG,(mid,A+.01,z+1.08),(mid,A-.041,z+1.08),.009,12)
            B.staaf(BESLAG,(mid,A-.041,z+1.08),(mid+.085,A-.041,z+1.08),.009,12)
    B.doos(WIT,vorig,A,Z-.04,O,A+.085,H+.062)


def kamerwand(B):
    B.doos(WIT,W-.081,V,Z-.039,W,A,H+.075)
    B.doos(WIT,W,portaal.ACHTER,Z-.039,portaal.WEST,V,H+.075)
    B.doos(WIT,portaal.WEST,portaal.ACHTER,portaal.TOP,O,V,H+.075)
    # De wand aan de provisiezijde is dikker dan de dunne deurvulling.
    a,b=DOOR.y-portaal.HALF,DOOR.y+portaal.HALF
    l,r=LIFT
    for y,t in ((V,l),(r,a),(b,A)):
        B.doos(WIT,O,y,portaal.L-.030,DOOR.x if y==b else DOOR.x+DOOR.diep,t,H+.075)
    # Uitgifte op aanrechthoogte. De sluiting zit aan de schachtzijde en kan Z-09 vervangen.
    B.doos(WIT,O,l,portaal.L-.03,DOOR.x+DOOR.diep,r,Z+.906)
    B.doos(WIT,O,l,Z+1.760,DOOR.x+DOOR.diep,r,H+.075)
    B.doos(DONKER,O-.125,l-.032,Z+.90,O,r+.032,Z+.942)
    B.doos(DONKER,O,l,Z+.906,DOOR.x+DOOR.diep,r,Z+.942)
    for y in (l,r-.044):
        B.doos(EIK,O-.035,y,Z+.942,O+.017,y+.044,Z+1.76)
    B.doos(EIK,O-.035,l,Z+1.76,O+.017,r,Z+1.817)
    # Passage naar Z-08. Het onderste blad scharniert aan de provisiekant.
    top=portaal.L+.013+portaal.DAG+portaal.STIJL
    B.doos(WIT,O,a,top+.248,DOOR.x,b,H+.075)
    B.doos(WIT,DOOR.x,a,top,DOOR.x+DOOR.diep,b,H+.075)
    for y,d in ((a,-.023),(b,.023)):
        B.doos(EIK,O,y,portaal.L,DOOR.x,y+d,top+.248)
    B.doos(EIK,O-.018,a,top+.222,DOOR.x,b,top+.248)
    B.doos(STEEN,O,a,portaal.L-.03,O+.030,b,Z)
    B.doos(STEEN,O+.03,a,portaal.L-.03,DOOR.x-.05,b,Z-.1485)
    B.doos("hardsteen",DOOR.x-.05,a,portaal.L-.03,DOOR.x+DOOR.diep,b,portaal.L+.013)
    # Bij de lage aansluiting valt de eerste optrede samen met de drempel.
    for y,d in ((a,.012),(b,-.012)):
        B.staaf(BESLAG,(O+.03,y+d,Z+.94),(DOOR.x-.02,y+d,Z+.795),.011,12)
    for l,r,y,t in ((W,O,A-.024,A),(W,W+.024,V,A),(W,-54.20,V,V+.024),
                    (-50.47,-49.972,V,V+.024),(-49.025,O,V,V+.024),
                    (O-.024,O,V,a),(O-.024,O,b,A)):
        B.doos(STEEN,l,y,Z,r,t,Z+.125)
    for mat,d,z in ((WIT,.046,H-.089),("kozijn_licht",.085,H-.034)):
        for l,r,y,t in ((W,O,A-d,A),(W,O,V,V+d),(W,W+d,V+d,A-d),(O-d,O,V+d,A-d)):
            B.doos(mat,l,y,z,r,t,z+(.055 if mat==WIT else .034))


def tegels(B,x,e,y,z,h,langs):
    """Smalle voegen en afgeschuinde aftekening rond het werkvak."""
    n,m=round((e-x)/.15),round((h-z)/.15)
    for i in range(n):
        a,b=[x+(e-x)*k/n for k in (i,i+1)]
        for j in range(m):
            l,t=[z+(h-z)*k/m for k in (j,j+1)]
            if langs:B.doos(EMAIL,a+.001,y-.012,l+.001,b-.001,y,t-.001)
            else:B.doos(EMAIL,y,a+.001,l+.001,y+.012,b-.001,t-.001)


def spoel(B,b,keuze):
    x=O-.543
    y=A-.417
    z=Z+.885
    tegels(B,O-1.11,O,A,Z+.845,Z+1.194,True)
    # Geprofileerde spoelbak, teruglopende kom en afvoer naar de hoek.
    rij=[(.50,.37,z-.192),(.53,.392,z-.063),(.53,.392,z-.009),(.524,.387,z),
         (.46,.328,z),(.446,.31,z-.018),(.382,.258,z-.146),(.361,.238,z-.151)]
    n=10 if B.rijk else 4
    vorig=None
    for w,h,t in rij:
        ring=[]
        for i,(l,r) in enumerate(((w-.084,h-.084),(-w+.084,h-.084),(-w+.084,-h+.084),(w-.084,-h+.084))):
            for j in range(n+1):
                a=(i+j/n)*pi/2
                ring.append((x+l+.084*cos(a),y+r+.084*sin(a),t))
        if vorig is None:B.vlak(EMAIL,ring[::-1])
        else:
            for k in range(len(ring)):B.vlak(EMAIL,[vorig[k-1],vorig[k],ring[k],ring[k-1]])
        vorig=ring
    B.vlak(EMAIL,vorig)
    for a in (x-.372,x+.372):
        for d in (y-.231,y+.231):
            b.profiel(ZWART,2,(a,d,Z),[(0,.034),(.064,.034),(.085,.021),(.630,.021),(.693,.038)])
    B.paal(ZWART,x+.224,y+.108,z-.151,z-.148,.037,20)
    B.staaf(ZWART,(x+.224,y+.108,Z+.70),(x+.224,y+.108,Z+.36),.033,16)
    B.staaf(ZWART,(x+.224,y+.108,Z+.36),(O,y+.108,Z+.36),.034,16)
    if keuze["kraan"]:
        u=x+.19
        pad=[(u,A-.014,Z+1.15),(u,A-.164,Z+1.15)]
        for j in range(1,10):
            t=pi*j/18
            pad.append((u,A-.164-.062*sin(t),Z+1.088+.062*cos(t)))
        pad.append((u,A-.226,Z+1.015))
        buis(B,BESLAG,pad,.016,16)
        B.staaf(BESLAG,(u,A-.087,Z+1.15),(u,A-.087,Z+1.208),.014,12)
        B.staaf(BESLAG,(u-.046,A-.087,Z+1.208),(u+.046,A-.087,Z+1.208),.009,12)


def schouw(B,b,keuze):
    y=STOOK
    for a in (y-1.00,y+.853):
        B.doos(WIT,W,a,Z,W+.602,a+.147,Z+1.945)
        B.doos(STEEN,W,a-.012,Z,W+.637,a+.159,Z+.167)
    for d,h,t in ((.708,1.945,1.992),(.759,1.992,2.035),(.725,2.035,2.077)):
        B.doos("kozijn_licht",W,y-1.039,Z+h,W+d,y+1.039,Z+t)
    B.doos(WIT,W,y-1.008,Z+2.077,W+.626,y+1.008,H-.089)
    tegels(B,y-.853,y+.853,W,Z,Z+1.945,False)
    if not keuze["fornuis"]:return
    l,r=W+.062,W+.785
    for x in (l+.09,r-.090):
        for t in (y-.640,y+.640):
            b.profiel(ZWART,2,(x,t,Z),[(0,.045),(.032,.039),(.12,.028),(.156,.051)])
    B.doos(ZWART,l,y-.752,Z+.156,r,y+.752,Z+.817)
    for z in (.156,.686,.799):
        B.doos(IJZER,l,y-.764,Z+z,r+.018,y+.764,Z+z+.023)
    for a,d in ((-.692,-.29),(-.25,.25),(.29,.692)):
        for h,t in ((.224,.350),(.387,.658)):
            B.doos("keukenijzer",r,y+a,Z+h,r+.029,y+d,Z+t)
            B.doos("ijzer",r+.029,y+a+.027,Z+h+.022,r+.037,y+d-.027,Z+t-.022)
            for i in (a+.030,d-.03):
                B.paal("ijzer",r+.039,y+i,Z+h+.028,Z+h+.061,.012,10)
            B.staaf(BESLAG,(r+.036,y+(a+d)/2,Z+t-.053),(r+.086,y+(a+d)/2,Z+t-.053),.019,14)
    B.staaf(BESLAG,(r+.097,y-.733,Z+.758),(r+.097,y+.733,Z+.758),.012,18)
    for t in (y-.67,y,y+.67):
        B.staaf(BESLAG,(r,t,Z+.758),(r+.097,t,Z+.758),.019,12)
    for x in (W+.247,W+.595):
        for t in (y-.479,y,y+.479):
            B.paal("ijzer",x,t,Z+.817,Z+.832,.151,40 if B.rijk else 18)
            B.paal(ZWART,x,t,Z+.832,Z+.835,.111,36 if B.rijk else 15)
            B.paal(IJZER,x,t,Z+.835,Z+.838,.064,32 if B.rijk else 12)
    B.staaf(ZWART,(l+.094,y+.221,Z+.826),(l+.094,y+.221,Z+1.952),.064,24)


def tafel(B,b,x,y,l,w,z,los):
    for i in (-1,1):
        for j in (-1,1):
            u,v=x+i*(l-.09),y+j*(w-.09)
            b.profiel(EIK,2,(u,v,Z),[(0,.035),(.036,.035),(.052,.031),(.106,.025),(.43,.035),
                         (.495,.039),(.517,.044),(.54,.034),(.578,.039),(z-.046,.043)])
        B.doos(EIK,x-l+.09,y+i*(w-.09)-.015,Z+z-.176,x+l-.09,y+i*(w-.09)+.015,Z+z-.046)
        B.doos(EIK,x+i*(l-.09)-.015,y-w+.09,Z+z-.176,x+i*(l-.09)+.015,y+w-.09,Z+z-.046)
    for j in range(4):
        t=y-w+j*w/2
        B.doos("planken_"+str(j%3),x-l,t+.00045,Z+z-.046,x+l,t+w/2-.00045,Z+z)
    if los:
        for i in range(3):
            b.profiel("keukenkom",2,(x+.325,y+.03,Z+z+i*.020),
                [(0,.063),(.007,.065),(.029,.086),(.055,.108),(.062,.103),(.054,.096),(.010,.060)])
        x-=.327
        b.profiel("keukenkoper",2,(x,y-.027,Z+z),[(0,.089),(.022,.103),(.124,.103),(.134,.108),
                                                    (.143,.108),(.143,.095),(.015,.095)])
        for k in (-1,1):
            buis(B,BESLAG,[(x+k*.095,y-.064,Z+z+.093),(x+k*.151,y-.064,Z+z+.109),
                  (x+k*.151,y+.012,Z+z+.109),(x+k*.095,y+.012,Z+z+.093)],.009,10)


def kamer(B,p,schil=None):
    c=p.data.setdefault(NAAM,dict(OPTIES))
    oud,=(d for d in p.data["kamers"]["kamer"] if d["naam"]=="keuken zuid")
    if not c["aan"] or not portaal.aan(p):
        oud.pop("in_plaats_van",None)
        return
    oud["in_plaats_van"]=NAAM
    stoffen()
    vorige=B.v
    B.kies(NAAM)
    b=Werk(B)
    vloer(B)
    gevel(B,p)
    kamerwand(B)
    portaal.houtwerk(B,"Z-08",c["graden"],DOOR)
    if not c.get("schacht",False):
        B.doos(EIK,DOOR.x+DOOR.diep-.023,LIFT[0],Z+.942,DOOR.x+DOOR.diep,LIFT[1],Z+1.760)
    spoel(B,b,c)
    schouw(B,b,c)
    if c["tafel"]:
        tafel(B,b,-52.759,12.388,1.043,.422,.872,c["los"])
        tafel(B,b,-50.615,14.473,1.31,.356,.872,False)
    if c["lampen"]:
        for x in (-55.06,-50.72):
            start=B.merk()
            portaal.lichtpunt(B,x,12.12)
            for _,vlak in B.v[start:]:
                for q in vlak:q.z+=H-portaal.TOP
    B.v[:]=geo.houtrichting(B.v)
    B.v=vorige


def controleer(p,vlakken):
    for mat,vlak in vlakken:
        for x,y,z in vlak:
            if not (W-.09<x<-46.78 and V-.201<y<15.181 and 6.219<z<H+.084
                    and (x>O-.001 or z>Z-.041)):
                raise ValueError(f"Keuken buiten grens {mat} {x} {y} {z}")
