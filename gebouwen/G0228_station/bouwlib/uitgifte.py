"""B3-01. Twee haakse buffetkasten, werkvloer en uitgifte van de mogelijke keukenlift.

De bestaande zaalzijde blijft bij III. Aan restauratiezijde blijft het
zicht vanuit de zaal voorlopig afgesloten door de eenvoudige kamer.
"""
from math import sin, cos, pi
from .geo import Stelsel, houtrichting
from . import garderobe as hout

EIK,KAP,RAND,DONKER="eiken","kap","lijst","eiken_donker"
III,RESTAURATIE=-46.59,-42.30
HOEK=10.09
RUG,RUG_R=-45.88,-42.66
LAGEN=((3.004,3.231),(2.650,2.854),(2.300,2.518))


def binnen(p,x,y,z):
    a,b=p.data["uitgifte"]["werk_m"]
    eps=.0001
    return (p.wr-eps<=x<=-41.10+eps and a-eps<=y<=b+eps and
            p.z-.08-eps<=z<=p.data["uitgifte"]["balklaag_m"][1]+eps and
            (x>=-46.71-eps or y>=6.57-eps) and (x>=-47.666-eps or y<=10.185+eps))


def _vloer(B,p,c):
    """De zaalvloer loopt tot x -48,05. Laat de ronde trap en het luik buiten de nieuwe balklaag."""
    a,b=c["werk_m"]
    l,r=c["balklaag_m"]
    i,j,y,_=c["lift_m"]
    vakken=[(-46.71,-41.10,a,6.57),(p.wr,-41.10,6.57,10.185),(-47.666,-41.10,10.185,b)]
    for x,e,v,w in vakken:
        hout._vloer(B,x,e,v,w,p.z)
    for x,e,v,w in vakken[:2]+[(-47.666,i,10.185,b),(i,j,10.185,y),(j,-41.10,10.185,b)]:
        B.doos("kalk",x,v,l,e,w,r)
    # Korte dichte retouren. De werkvloer stopt vóór het onzekere spilgat bij III.
    z=p.z
    B.doos("kalk",-46.71,a,z,-44.40,a+.031,l)
    B.doos("kalk",-46.71,a+.031,z,-46.68,6.57,l)
    B.doos("kalk",p.wr,6.57,z,-46.68,6.60,l)
    B.doos("kalk",-47.666,10.185,z,-47.632,b,l)
    zaal=p.data.get("restauratiezaal",{})
    if zaal.get("aan"):
        voor,achter,hoog=zaal["nis_m"]
        B.doos("kalk",-41.135,5.56,z,-41.10,voor,l)
        B.doos("kalk",-41.135,achter,z,-41.10,b,l)
        B.doos("kalk",-41.135,voor,hoog,-41.10,achter,l)
    else:
        B.doos("kalk",-41.135,5.56,z,-41.10,b,l)
    # De hoek bij B3-03 krijgt de omkasting van B3-03 op deze vloer.
    B.doos("kalk",-41.135,a,z,-41.10,5.56,l)
    if abs(b-p.data["buffetkamer"]["achterwerk_m"])>.0001:
        raise ValueError("Controleer de dorpel van B3-02")
    # Eén nis tegenover III. Behoud het bovenvenster van III vrij in de terugliggende kalkwand.
    m=p.data["buffet"]["noordwand"]
    y0,y1=[p.wv+v for v in m["opening_y_m"]]
    h=p.z+m["opening_kader_m"][2]
    B.doos(EIK,p.wr+.061,y0,h,-47.666,y1,h+.069)
    B.doos(EIK,p.wr+.061,6.60,z,-47.666,y0+.023,h)
    B.doos(EIK,p.wr+.061,y1-.023,z,-47.666,y1,h)
    B.doos("kalk",-47.703,6.60,h+.069,-47.666,y1,z+3.598)
    B.doos("kalk",-47.703,6.60,z+5.029,-47.666,y1,l)
    for u,v in ((6.60,p.wv+m["venster_m"][0]-.255),(p.wv+m["venster_m"][0]+.255,y1)):
        B.doos("kalk",-47.703,u,z+3.598,-47.666,v,z+5.029)
    # Betimmering op de werkzijde van de kasten.
    hout._wandhout(B,Stelsel((0,a+.031,0),(0,1,0)),44.42,46.655,z)
    for x in (-45.52,-43.27):
        B.doos("kalk",x-.060,a,l-.115,x+.060,b,l)
        B.doos("kalk",x-.081,a,l-.140,x+.081,b,l-.115)


def _veldstijl(B,st,a,b,h,k,fijn):
    rand=hout._lijst(B,st,a,b,h,k,RAND,[(0,0),(.017,.018),(.033,.018),(.046,.006)]
                     if fijn else [(0,0),(.027,.005)])
    B.vlak(EIK,rand)


def _glas(B,st,a,b,h,k,mat):
    """Gebroken bovenhoeken als in de bestaande kast, met een houten sponning rondom."""
    def vorm(d,r):
        return [st.p(u,v,d) for u,v in ((a-r,h-r),(b+r,h-r),(b+r,k-.036+r),
                  (b-.072+r,k+r),(a+.072-r,k+r),(a-r,k-.036+r))]
    binnen=vorm(0,0)
    B.vlak(mat,binnen)
    for d,r,m in ((.010,.010,KAP),(.010,.019,RAND),(0,.028,KAP)):
        buiten=vorm(d,r)
        for j in range(len(binnen)):
            B.vlak(m,[buiten[j-1],buiten[j],binnen[j],binnen[j-1]])
        binnen=buiten


def _arm(B,st,l,r,a,b,z,mat,fijn):
    """Stelsel wijst naar de betreffende gastzijde. Lagen staan op de gemeten peilen."""
    B.sdoos(st,EIK,l,r,z,3.435,-.078,-.007,rug=True)
    B.sdoos(st,DONKER,l,r,z,z+.104,-.007,.065)
    B.sdoos(st,KAP,l,r,z+.104,z+1.24,-.007,.051)
    paneel=Stelsel(st.p(0,0,.051),st.n)
    _veldstijl(B,paneel,l+.037,r-.037,z+.168,z+1.19,fijn)
    B.sdoos(st,RAND,l,r,z+1.24,z+1.289,-.007,.091)
    for u,v in ((l,l+.042),(r-.042,r)):
        B.sdoos(st,EIK,u,v,z+1.289,3.321,-.007,.021)
    for h,k in LAGEN:
        _glas(B,st,a,b,h,k,mat)
        B.sdoos(st,KAP,l,r,h-.094,h-.042,-.007,.051)
        B.sdoos(st,RAND,l,r,h-.072,h-.047,.051,.067)
    B.sdoos(st,KAP,l,r,3.300,3.365,-.007,.085)
    B.sdoos(st,RAND,l,r,3.365,3.435,-.007,.104)


def _kasten(B,p,c,fijn):
    z=p.z
    # Twee horizontale en verticale armen. Het eerste paar lichte vakken blijft vanaf III zichtbaar.
    _arm(B,Stelsel((0,HOEK,0),(0,-1,0)),-47.94,III,-47.833,-47.267,z,c["glas"],fijn)
    _arm(B,Stelsel((III,0,0),(-1,0,0)),-HOEK,-9.455,-10.024,-9.571,z,c["glas"],fijn)
    x=c["hoekstijl_m"]
    B.doos(KAP,x-.024,HOEK-.065,z+1.289,x+.024,HOEK,3.322)
    B.doos(RAND,x-.010,HOEK-.076,z+1.289,x+.010,HOEK-.065,3.322)
    # B4. Vergelijkbare terugkeer met vakken, zonder beeldclaim voor hun aantal.
    _arm(B,Stelsel((0,10.89,0),(0,-1,0)),RESTAURATIE,-41.18,-41.998,-41.357,z,"ruit",fijn)
    _arm(B,Stelsel((RESTAURATIE,0,0),(1,0,0)),9.09,10.89,9.79,10.40,z,"ruit",fijn)
    for x,front,achter,begin,eind,vakken in (
        (RUG,III,-46.29,6.80,10.168,[(7.35,8.05),(8.11,8.96)]),
        (RUG_R,RESTAURATIE,-42.405,5.64,10.968,[(8.104,8.96)])):
        s=1 if x==RUG else -1
        # Doorlopend boven de kasten. Dichte laden en gesloten rug tussen de bedieningsvakken.
        B.doos("kalk",x,begin,3.435,x-.10*s,eind,c["balklaag_m"][0])
        B.doos(KAP,x,begin,z,achter,eind,z+.942)
        B.doos(RAND,x+.014*s,begin,z+.942,achter,eind,z+.995)
        B.doos(EIK,x,begin,z+1.945,achter,eind,3.435)
        werk=Stelsel((x,0,0),(s,0,0))
        vorig=begin
        for a,b in vakken:
            B.doos(KAP,x,vorig,z+.995,achter,a,z+1.945)
            # Donker vak met onderdorpel, geen personenroute.
            B.doos("inkt",achter,a,z+.995,achter+.022*s,b,z+1.945)
            B.doos(RAND,x,a,z+.995,x-.32*s,b,z+1.017)
            u,v=sorted((a*s,b*s))
            for h in (z+1.957,z+2.238,z+2.520):
                B.sdoos(werk,RAND,u,v,h,h+.038,0,.145,rug=True)
            vorig=b
        B.doos(EIK,x,vorig,z+.995,achter,eind,z+1.945)
        for v in (begin,eind-.029):
            B.doos(EIK,front,v,z,x,v+.029,3.435)
        for h in (z+.005,3.382):
            B.doos(EIK,front,begin,h,achter,eind,h+.053)
        n=5 if s>0 else 8
        u,v=sorted((begin*s,eind*s))
        for i in range(n):
            l=u+i*(v-u)/n+.016
            r=u+(i+1)*(v-u)/n-.016
            _veldstijl(B,werk,l,r,z+.095,z+.668,fijn)
            B.sdoos(werk,RAND,l,r,z+.692,z+.901,0,.018)
            B.staaf("messing",werk.p((l+r)/2,z+.79,.018),werk.p((l+r)/2,z+.79,.062),.016,8 if fijn else 5)
    # De hoge lichte accenten op de achterlijn. Geen mechanische toewijzing.
    st=Stelsel((-46.29,0,0),(-1,0,0))
    for u in (-9.275,-9.125,-8.92):
        B.sdoos(st,"lijst",u-.009,u+.009,2.95,3.26,0,.034,rug=True)

def _lift(B,p,c,fijn):
    """Het kleine vak onder Lift. Losse proef met afsluitbaar loket, geen bediening of aandrijving."""
    a,b,u,v=c["lift_m"]
    z=p.z
    top=c["balklaag_m"][1]
    lijf,kop=z+1.015,z+1.85
    for i,j in ((u-.055,u),(v-.055,v)):
        B.doos("kalk",a-.048,i,z,b+.067,j,top)
    B.doos("kalk",a-.048,u,z,a,v-.055,top)
    voor=(u+v)/2
    for i,j in ((u,voor-.31),(voor+.31,v-.055)):
        B.doos(EIK,b,i,z,b+.067,j,top)
    B.doos(EIK,b,voor-.31,z,b+.067,voor+.31,lijf)
    B.doos(EIK,b,voor-.31,kop,b+.067,voor+.31,top)
    B.doos("ijzer",a,u,lijf-.053,b,v-.055,lijf)
    B.doos(RAND,b,voor-.35,lijf-.042,b+.177,voor+.35,lijf)
    st=Stelsel((b+.067,voor,0),(1,0,0))
    for k in (-1,1):
        m=k*.326
        B.sdoos(st,"lijst",m-.016,m+.016,lijf,kop+.861,0,.044,rug=True)
        B.sdoos(st,"ijzer",m-.006,m+.006,lijf,kop+.861,.044,.051)
    d=kop if c["luik_open"] else lijf
    B.sdoos(st,EIK,-.309,.309,d,d+.834,.003,.035,rug=True)
    voorblad=Stelsel(st.p(0,0,.035),(1,0,0))
    _veldstijl(B,voorblad,-.278,.278,d+.043,d+.797,fijn)
    for i in (-.092,.092):
        B.staaf("brons",voorblad.p(i,d+.132,.006),voorblad.p(i,d+.132,.060),.009,8)
    B.staaf("brons",voorblad.p(-.103,d+.132,.060),voorblad.p(.103,d+.132,.060),.010,8)


def _servies(B,p,fijn):
    """Losse kommen op twee van de werkplanken. Vergelijkingsmateriaal C."""
    n=14 if fijn else 7
    for x,y,z in ((-45.803,8.35,2.635),(-45.803,8.54,2.635),(-42.737,8.41,2.916)):
        hout._profiel(B,"room",[[(x+r*cos(j*2*pi/n),y+r*sin(j*2*pi/n),z+h)
                       for j in range(n)] for r,h in ((.030,0),(.048,.019),(.062,.076),(.056,.076),(.036,.015))])


def kamer(B,p):
    c=p.data["uitgifte"]
    if not c["aan"]:
        return
    vorige=B.v
    B.kies("uitgifte")
    fijn=B.rijk and B.detail>1
    _vloer(B,p,c)
    _kasten(B,p,c,fijn)
    _lift(B,p,c,fijn)
    if c["invulling"]:
        _servies(B,p,fijn)
    B.v[:]=houtrichting(B.v)
    B.v=vorige
