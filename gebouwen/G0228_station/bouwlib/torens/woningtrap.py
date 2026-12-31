"""Z-01. Ingang op 959-3203, spil en bovenuittrede op 959-3208.

De draai, de optrede en de houtprofielen zijn een reconstructie. Hoogten
in dit bestand zijn modelpeilen. Het hoekgebouw verhoogt de bouwgroep later.
"""
from math import sin,cos,tan,radians,pi
from mathutils import Vector
from ..geo import fijn
from ..schaal import gevelfactor

OPTIES = dict(aan=True, graden=0, trap=True, spijlen=True)
AS = (-46.30, 3.1814)
P = round(.20*gevelfactor(),4)
VLOER, BOVEN, AANSLUITING = .640, 6.250, 4.680
R, T = 1.258, tan(pi/8)
BEGIN, EINDE, AANTAL = 32., 427.5, 27
STIJG = (BOVEN-VLOER)/(AANTAL+3)
DELTA = (EINDE-BEGIN)/AANTAL
RECHT = AS[1]+.50/T
R_TREDE, R_LEUNING = 1.124, 1.064
WAND, HOUT, EIK, STEEN, METAL = "kozijn_licht", "deur", "raamhout", "hardsteen", "gietijzer"


def opties(m):
    return {**OPTIES, **m.get("woningtrap",{})}


def voordeur(B,s,d,opening,z0,m,graden):
    """Eén blad met twee glasstroken, paneelrug, gehengen en een vast bovenlicht."""
    if not 0<=graden<=90:
        raise ValueError("Stand van de buitendeur buiten de slag")
    h,zg,kruin,_=opening
    b,top=m["half_m"],m["boven_m"]
    laag,hoog=m["panelen_m"]
    def rechthoek(l,r,u,v,a,t,mat=HOUT):
        B.sdoos(s,mat,l,r,u,v,d+a,d+t,rug=True)
    for k in (-1,1):
        a,c=sorted([k*b,k*h])
        rechthoek(a,c,z0,zg,-.102,.050)
        rechthoek(*sorted([k*(b-.014),k*(b+.022)]),z0,top,.030,.049)
    rechthoek(-b,b,top,zg,-.102,.050)
    n=16 if fijn(B) else 6
    from .zuidtoren import _segment
    boog=sorted(_segment(h,zg,kruin,n))
    # Gesloten boogveld met een dagkant van dezelfde diepte als de stijlen.
    for a,c in zip(boog,boog[1:]):
        B.vlak(HOUT,[s.p(*a,d-.102),s.p(*a,d),s.p(*c,d),s.p(*c,d-.102)])
        for uit in (0,-.102):
            vlak=[(a[0],zg),(c[0],zg),c,a]
            vlak=[q for i,q in enumerate(vlak) if abs(q[0]-vlak[i-1][0])+abs(q[1]-vlak[i-1][1])>1e-6]
            B.vlak(HOUT,[s.p(*q,d+uit) for q in (vlak if not uit else vlak[::-1])])
    e=b-.006
    # De buitenzijde blijft op het oude houtvlak. Blad en beslag draaien samen de nis uit.
    eerste=B.merk()
    x0,x1=.05,b-.080
    voor=.025
    zijden=(-e,-x1),(-x0,x0),(x1,e)
    for a,c in zijden:rechthoek(a,c,z0+.005,top-.006,-.025,voor)
    for teken in (-1,1):
        l,r=sorted([teken*x0,teken*x1])
        for a,c in ((z0+.005,laag[0]),(laag[1],hoog[0]),(hoog[1],top-.006)):
            rechthoek(l,r,a,c,-.025,voor)
        rechthoek(l,r,*laag,-.011,.013)
        if fijn(B):
            rechthoek(l+.035,r-.035,laag[0]+.035,laag[1]-.035,-.017,.018)
        B.vlak("glas",[s.p(u,z,d+.004) for u,z in ((l,hoog[0]),(r,hoog[0]),(r,hoog[1]),(l,hoog[1]))])
        if not fijn(B):continue
        for zij in (-1,1):
            diepte=sorted([zij*.015,zij*.022])
            for a,c in ((l,l+.013),(r-.013,r)):
                rechthoek(a,c,*hoog,*diepte,EIK)
            for u in (hoog[0],hoog[1]-.013):
                rechthoek(l+.013,r-.013,u,u+.013,*diepte,EIK)
        x,v=(l+r)/2,d+.018
        B.staaf(METAL,s.p(x,hoog[0],v),s.p(x,hoog[1]-.16,v),.008,8)
        ring=[s.p(x+.045*cos(t*pi/10),hoog[1]-.115+.045*sin(t*pi/10),v) for t in range(21)]
        for a,c in zip(ring,ring[1:]):
            B.staaf(METAL,a,c,.008,6)
        for z in (hoog[0]+.22,hoog[1]-.34):
            B.staaf(METAL,s.p(l,z,v),s.p(r,z,v),.007,8)
    for z in m["gehengen_m"]:
        rechthoek(-e+.012,e-.012,z-.02,z+.02,voor,voor+.008,METAL)
    for kant in (-1,1):
        x,z=0.,1.36
        if kant<0:x=e-.052
        a,c=s.p(x,z,d+.025*kant),s.p(x,z,d+.083*kant)
        B.staaf("uurkoper",a,c,.011,10)
        if kant<0:
            B.staaf("uurkoper",c,s.p(x-.095,z,d-.083),.013,10)
        else:
            for i in range(-4,4):
                t,u=pi*i/8,pi*(i+1)/8
                B.ring("uurkoper",c.x,c.y,max(.001,.03*cos(t)),c.z+.03*sin(t),
                       max(.001,.03*cos(u)),c.z+.03*sin(u),12)
    as_=s.p(-e,z0,d-.025)
    a=radians(graden)
    for _,vlak in B.v[eerste:]:
        for q in vlak:
            x,y=q.x-as_.x,q.y-as_.y
            q.x,q.y=as_.x+x*cos(a)-y*sin(a),as_.y+x*sin(a)+y*cos(a)
    for z in m["gehengen_m"]:
        B.paal(METAL,as_.x,as_.y,z-.052,z+.052,.009,10)
    # Dorpel en de afstap naar de vestibule blijven buiten de zwaai.
    rechthoek(-h,h,VLOER-P-.045,z0,-.110,0,STEEN)


def _schijf(B,mat,om,laag,hoog):
    """Dichte plaat in modelpeilen, met de omtrek linksom van boven gezien."""
    p=[(x,y,laag-P) for x,y in om]
    q=[(x,y,hoog-P) for x,y in om]
    B.vlak(mat,p[::-1])
    B.vlak(mat,q)
    for i in range(len(p)):
        B.vlak(mat,[p[i-1],p[i],q[i],q[i-1]])


def _blok(B,mat,a,b,x,y,l,h):
    B.doos(mat,a,x,l-P,b,y,h-P)


def _wand(B,a,b,l,h,mat=WAND):
    B.vlak(mat,[(*b,l-P),(*a,l-P),(*a,h-P),(*b,h-P)])


def omtrek():
    x,y=AS
    return [(x-.84,y-1.14),(x+.84,y-1.14),(x+R,y-.568),(x+R,y+.704),
            (x+.50,RECHT),(x-.50,RECHT),(x-R,y+R*T),(x-R,y-.60)]


def ruimte(B,m):
    x,y=AS
    om=omtrek()
    f=om[0][1]
    dak=7.205
    _schijf(B,STEEN,om,VLOER-.084,VLOER)
    for i in (1,3,5,6,7):
        a,b=om[i],om[(i+1)%8]
        _wand(B,a,b,VLOER,dak)
        n=Vector((a[1]-b[1],b[0]-a[0])).normalized()
        for l,h,d,mat in ((.64,.742,.018,STEEN),(.742,.770,.024,HOUT)):
            _schijf(B,mat,[a,b,tuple(Vector(b)+n*d),tuple(Vector(a)+n*d)],l,h)
    # Oostelijke wand tot de bestaande negge van B3-03. Deze kamer beheert kozijn en dorpel.
    u,v=x+R,-44.49
    a,b=3.006,3.826
    for p,q in ((om[2][1],a),(b,om[3][1])):
        _blok(B,WAND,u,-44.400,p,q,VLOER,dak)
    _blok(B,WAND,u,-44.400,a,b,2.880,dak)
    _blok(B,STEEN,u,v,a,b,VLOER-.084,VLOER)
    # Achter de westmuur ligt een andere trap. De bovendoorgang blijft open tot Z-02.
    _wand(B,om[4],om[5],VLOER,BOVEN-2*STIJG)
    for x0 in (x-.50,x+.50):
        zijde=(x0,RECHT),(x0,AANSLUITING)
        _wand(B,*(zijde if x0>x else zijde[::-1]),BOVEN-2*STIJG,dak)
    # Binnenvlak van de nis, de dagkant van het drielicht en de twee bakstenen stijlen.
    rechts=m["drielicht"]
    z0,z1=[z+P for z in rechts["dorpel_m"]]
    kop=m["ingang"]["dagkant_m"][-1][1]+P
    for a,b in ((-.84,-.50),(.50,.84)):
        _wand(B,(x+a,f),(x+b,f),VLOER,kop)
    # Snijd de getoogde bovenkant van het kozijn uit.
    from .zuidtoren import _segment
    rij=sorted(_segment(*m["ingang"]["dagkant_m"][-1][:3],16 if fijn(B) else 6))
    for (a,l),(b,h) in zip(rij,rij[1:]):
        B.vlak(WAND,[(x+b,f,h),(x+a,f,l),(x+a,f,z0-P),(x+b,f,z0-P)])
    for a,b in ((-.84,-.50),(.50,.84)):
        _wand(B,(x+a,f),(x+b,f),kop,z0)
    _wand(B,om[0],om[1],z0,z1)
    glas=y-m["straal_m"]+m["blok"]["nis"]["diep_m"]+.17
    begin=-.84
    bovenzijde=5.81
    for l,r,zg,top in rechts["lichten_m"]:
        _wand(B,(x+begin,f),(x+l,f),z1,bovenzijde)
        begin=r
        boog=sorted(_segment((r-l)/2,zg,top,6 if fijn(B) else 2))
        boog=[(x+(l+r)/2+i,z) for i,z in boog]
        for (u,z),(v,t) in zip(boog,boog[1:]):
            B.vlak(WAND,[(v,f,t),(u,f,z),(u,f,bovenzijde-P),(v,f,bovenzijde-P)])
            B.vlak(WAND,[(u,glas,z),(u,f,z),(v,f,t),(v,glas,t)])
        for k,teken in ((l,1),(r,-1)):
            B.vlak(WAND,[(x+k,glas,z1-P),(x+k,f,z1-P),(x+k,f,zg),(x+k,glas,zg)][::teken])
        B.vlak("natuursteen",[(x+l,glas,z1-P),(x+r,glas,z1-P),(x+r,f,z1-P),(x+l,f,z1-P)])
    _wand(B,(x+begin,f),om[1],z1,bovenzijde)
    _wand(B,om[0],om[1],bovenzijde,dak)


def _punt(a,r):
    a=radians(a)
    return AS[0]+r*cos(a),AS[1]+r*sin(a)


def _draai(B,x,y,voet,profiel,mat,seg):
    for (z,r),(t,s) in zip(profiel,profiel[1:]):
        B.ring(mat,x,y,r,voet+z-P,s,voet+t-P,seg)
    z,r=profiel[-1]
    B.schijf(mat,x,y,r,voet+z-P,seg)


def trap(B,opt):
    x,y=AS
    rijk=fijn(B)
    n=5 if rijk else 2
    # Spil en gedraaide kap. De kap steekt boven de bovenste trede uit.
    hoogte=BOVEN-VLOER+.69
    _draai(B,x,y,VLOER,[(0,.152),(.091,.152),(.111,.137),(.143,.120),(.17,.115),
           (.18,.132),(.196,.132),(.21,.105),(hoogte-.14,.105),(hoogte-.11,.128),
           (hoogte-.082,.128),(hoogte-.070,.088),(hoogte-.039,.108),(hoogte,.019)],HOUT,36 if rijk else 14)
    for i in range(AANTAL):
        a=BEGIN+i*DELTA
        b=a+DELTA
        h=VLOER+(i+1)*STIJG
        # Loopvlak met korte oversteek van de neus. Openingen aan de spil worden achter de huls gesloten.
        punten=[_punt(a-.87+(DELTA+.87)*j/n,R_TREDE) for j in range(n+1)]
        _schijf(B,EIK,[_punt(a-.87,.100),*punten,_punt(b,.100)],h-.043,h)
        _schijf(B,HOUT,[_punt(a,.100),_punt(a,R_TREDE-.012),
                   _punt(a+1.12,R_TREDE-.012),_punt(a+1.12,.100)],h-STIJG,h-.043)
        if rijk:
            _schijf(B,HOUT,[_punt(a-.87,.105),_punt(a-.87,R_TREDE),_punt(a-.28,R_TREDE),
                     _punt(a-.28,.105)],h-.049,h-.043)
            B.paal(EIK,x,y,h-.074-P,h-.045-P,.115,28)
        # Gebogen buitenboom onder de trede met staande sierstijlen.
        for j in range(n):
            l=a+DELTA*j/n
            r=a+DELTA*(j+1)/n
            p,q=_punt(l,R_TREDE),_punt(r,R_TREDE)
            u,v=h-STIJG*(1-j/n)-P,h-STIJG*(1-(j+1)/n)-P
            B.vlak(HOUT,[(*p,u-.115),(*q,v-.115),(*q,h-.043-P),(*p,h-.043-P)])
        if opt["spijlen"]:
            for f in (.22,.72):
                u,v=_punt(a+DELTA*f,R_LEUNING)
                lengte=.837+STIJG*f
                profiel=[(0,.018),(.048,.018),(.075,.012),(lengte-.116,.011),(lengte-.08,.018),
                         (lengte-.05,.014),(lengte,.014)] if rijk else [(0,.014),(lengte,.014)]
                _draai(B,u,v,h,profiel,METAL,8 if rijk else 5)
    laatste=BOVEN-2*STIJG
    _schijf(B,EIK,[_punt(EINDE,.101),(x+.50,RECHT),(x-.50,RECHT),_punt(EINDE+45,.101)],
               laatste-.055,laatste)
    _schijf(B,HOUT,[_punt(EINDE,.101),_punt(EINDE,R_TREDE),_punt(EINDE+1.3,R_TREDE),
               _punt(EINDE+1.3,.101)],laatste-STIJG,laatste-.055)
    _blok(B,EIK,x-.5,x+.5,RECHT,AANSLUITING,laatste+STIJG-.046,laatste+STIJG)
    _blok(B,HOUT,x-.50,x+.50,RECHT,RECHT+.024,laatste,BOVEN-STIJG-.046)
    _blok(B,HOUT,x-.50,x+.50,AANSLUITING-.024,AANSLUITING,BOVEN-STIJG,BOVEN)
    if not opt["spijlen"]:return
    # Langs de vrije rand van het bovenste waaierstuk. De handregel sluit aan op de spil.
    a=EINDE+45
    l=.105
    u=1.255
    for i in range(1,9):
        r=l+i*(u-l)/8
        px,py=_punt(a,r)
        straal=.013 if i<8 else .028
        B.paal(METAL,px,py,laatste-P,laatste+.91-P,straal,10 if rijk else 5)
    B.staaf(HOUT,(*_punt(a,l),laatste+.915-P),(*_punt(a,u+.026),laatste+.915-P),.031,14 if rijk else 7)
    # Geschaafde houten krulregel. Eén doorgaand profiel om de hele buitenboog.
    for a,h in ((BEGIN,VLOER+STIJG),(EINDE,laatste)):
        u,v=_punt(a,R_LEUNING)
        _draai(B,u,v,h,[(0,.052),(.058,.052),(.09,.039),(.12,.042),(.14,.032),(.795,.030),
               (.826,.046),(.85,.046),(.876,.038),(.924,.053),(.963,.032),(.984,.006)],HOUT,16 if rijk else 8)
    profiel=[(-.029,-.014),(-.029,.007),(-.020,.020),(.0,.026),(.020,.020),(.029,.007),(.029,-.014),(.020,-.022),(-.020,-.022)]
    vorige=None
    for i in range(AANTAL*n+1):
        a=BEGIN+DELTA*i/n
        h=VLOER+STIJG*(1+i/n)+.851-P
        ring=[(*_punt(a,R_LEUNING+u),h+z) for u,z in profiel]
        if vorige:
            for j in range(len(ring)):
                B.vlak(HOUT,[vorige[j-1],vorige[j],ring[j],ring[j-1]])
        vorige=ring


def kamer(B,m):
    instelling=opties(m)
    if not instelling["aan"] or B.detail<1:return
    ruimte(B,m)
    if instelling["trap"]:trap(B,instelling)
