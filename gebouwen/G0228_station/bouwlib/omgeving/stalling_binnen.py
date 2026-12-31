"""Uitneembare invulling E3.2 • de plaats van elk voorwerp is een voorstel.

De fiets vóór F86868 geeft de proporties en de gesloten kast. De krant meldt ook
een damesrijwiel. Er is geen telling van de gestalde fietsen of aangetoonde rekmaat.
"""
from math import pi, sin, cos
from mathutils import Vector, Matrix
from ..geo import Stelsel
from .stalling_detail import IJZER, KRUK, EIKEN, IVOOR, STAAND, fijnwerk, bossing, _as
from .rijwiel import PROFIEL, _plank, _deel


def _fiets(B, laag):
    """Eén gedeeld gaas per frametype. Vlak XZ, voorwiel rechts."""
    rijk = fijnwerk(B)
    n = 48 if rijk else 22
    def p(x,z,y=0):
        return Vector((x,y,z))
    def buis(a,b,r=.014,m=IJZER):
        B.staaf(m,a,b,r,10 if rijk else 5)
    def boog(m,x,z,r,buisstraal,a=0,b=2*pi,y=0):
        # Eén doorlopend wielprofiel. Geen lichtkieren tussen rechte buisjes.
        vorig = None
        for i in range(n+1):
            t = a+(b-a)*i/n
            rij=[]
            for j in range(10):
                h = 2*pi*j/10
                d = r+buisstraal*cos(h)
                rij.append(p(x+d*cos(t),z+d*sin(t),y+buisstraal*sin(h)))
            if vorig:
                for j in range(10):
                    B.vlak(m,[vorig[j],rij[j],rij[j-1],vorig[j-1]])
            elif b-a < 2*pi-.001:
                B.vlak(m,rij)
            vorig=rij
        if b-a < 2*pi-.001:
            B.vlak(m,rij[::-1])
    Z = .354
    bracket = p(-.09,.282)
    zadel = p(-.246,.812)
    nek = p(.337,.815)
    balhoofd = p(.401,.647)
    for x in (-.535,.535):
        boog("roet",x,Z,.333,.021)
        boog("zink",x,Z,.312,.008)
        buis(p(x,Z,-.061),p(x,Z,.061),.025,"zink")
        spaken = 36 if rijk else 14
        for i in range(spaken):
            a = i*2*pi/spaken
            buis(p(x+.019*cos(a+.47),Z+.019*sin(a+.47),.034*(-1)**i),
                 p(x+.312*cos(a),Z+.312*sin(a)),.0016 if rijk else .0025,"zink")
        a,b = (-.11,2.977) if x<0 else (.55,3.54)
        boog(IJZER,x,Z,.371,.019,a,b)
        for t in (a,b):
            r = p(x+.371*cos(t),Z+.371*sin(t))
            buis(r,p(r.x,r.z-.024),.017,"roet")
        for y in (-.034,.034):
            t = b-.048
            voet = p(x+.371*cos(t),Z+.371*sin(t),y)
            buis(p(x,Z,y),voet,.004)
            buis(voet,p(voet.x,voet.z,.011 if y>0 else -.011),.005,"zink")
            if x<0:
                buis(p(x,Z,y),bracket,.011)
                buis(p(x,Z,y),zadel,.010)
            else:
                buis(p(x,Z,y),p(.47,.415,y),.011)
                buis(p(.47,.415,y),balhoofd,.013)
    buis(bracket,zadel,.016)
    buis(balhoofd,nek,.023)
    buis(bracket,balhoofd,.017)
    if laag:
        buis(p(-.139,.45),p(.139,.501),.015)
        buis(p(.139,.501),p(.364,.759),.015)
    else:
        buis(zadel,nek,.015)
    # Kettingkast met afgeronde uiteinden en fijne bies.
    for y in (-.066,-.042):
        ketting = [p(x+r*cos(t),z+r*sin(t),y)
                   for x,z,r,a in ((-.09,.282,.112,-pi/2),(-.535,Z,.066,pi/2))
                   for t in (a+i*pi/14 for i in range(15))]
        B.vlak(IJZER,ketting[::1 if y<-.05 else -1])
        if y<-.05:
            rand = ketting
        else:
            for i in range(len(rand)):
                j=(i+1)%len(rand)
                B.vlak(IJZER,[rand[i],ketting[i],ketting[j],rand[j]])
                if rijk:
                    buis(rand[i],rand[j],.0032,"zink")
    buis(p(-.09,.282,-.083),p(-.09,.282,.083),.018,"zink")
    for s in (-1,1):
        a,b = p(-.09,.282,s*.08),p(-.091+s*.12,.282+s*.108,s*.08)
        buis(a,b,.012,"zink")
        buis(b,b+p(0,0,.112*s),.009,"zink")
        B.doos("roet",b.x-.034,s*.106,b.z-.011,b.x+.034,s*.194,b.z+.013)
    buis(zadel,p(-.27,.883),.013,"zink")
    buis(nek,p(.29,.952),.014,"zink")
    buis(p(.29,.952),p(.39,.964),.013,"zink")
    for s in (-1,1):
        buis(p(.39,.964),p(.38,1.023,s*.184),.011,"zink")
        buis(p(.38,1.023,s*.184),p(.321,1.052,s*.241),.012,"zink")
        _as(B,EIKEN,[(p(x,1.046+(x-.19)*.046,s*.245),r) for x,r in
                   ((.328,.015),(.32,.021),(.308,.017),(.247,.018),(.20,.019),(.19,.017),(.185,.008))],12)
        buis(p(.313,1.052,s*.245),p(.304,1.052,s*.245),.019,"zink")
        buis(p(-.535,Z,.047*s),p(-.69,.781,.069*s),.007)
        buis(p(-.786,.781,.069*s),p(-.25,.78,.069*s),.007)
        buis(p(-.364,.906,s*.054),p(-.24,.863),.007,"zink")
        if rijk:
            for i in range(4):
                boog("zink",-.333,.865+i*.01,.019,.0029,y=s*.045)
    for j in range(6):
        x=-.785+j*.084
        buis(p(x,.781,-.069),p(x,.781,.069),.006)
    randen=[]
    for x,w,z in ((-.398,.042,.901),(-.368,.095,.923),(-.311,.101,.917),(-.217,.053,.91),(-.145,.021,.915),(-.13,.007,.915)):
        rij=[p(x,z+.024*sin(i*pi/7),w*cos(i*pi/7)) for i in range(14)]
        if not randen:
            B.vlak(EIKEN,rij[::-1])
        if randen:
            for i in range(14):
                B.vlak(EIKEN,[randen[i-1],randen[i],rij[i],rij[i-1]])
        randen=rij
    B.vlak(EIKEN,randen)
    B.paal(KRUK,.318,-.244,1.044,1.082,.031,14,.021)
    B.schijf(KRUK,.318,-.244,.021,1.082,14)
    buis(p(.366,.778),p(.495,.797),.012)
    _as(B,IJZER,[(p(x,.798),r) for x,r in ((.443,.011),(.452,.029),(.466,.043),(.479,.047),(.548,.047))],16)
    _as(B,"zink",[(p(x,.798),r) for x,r in ((.526,.049),(.55,.05),(.557,.045))],16)
    B.vlak("lamp",[p(.558,.798+.043*cos(i*pi/10),.043*sin(i*pi/10)) for i in range(20)])


def _balie(B,z):
    st = Stelsel((27.61,-22.28,0),(0,-1,0))
    B.sdoos(st,EIKEN,0,2,z,1.10,-.62,-.016,True)
    _plank(B,st,EIKEN,-.07,2.07,1.07,1.143,.074,.757,.011)
    _plank(B,st,STAAND,-.031,2.031,z,z+.104,.046,.68)
    if not fijnwerk(B):
        return
    for i in range(3):
        a,b = i*2/3+.046,(i+1)*2/3-.046
        bossing(B,st,EIKEN,a,b,.327,.986,.037,PROFIEL,vlak=True)
        bossing(B,st,STAAND,a+.052,b-.052,.389,.923,.032,[(0,0),(9,9),(22,9),(31,-5)],vlak=True)
    for i in range(4):
        _plank(B,st,EIKEN,i*2/3-.034,i*2/3+.034,.23,1.08,.044,.08)
    # Een stapel ontvangstbewijzen en een open boek, zonder verzonnen tarieven.
    for i in range(8):
        x = .27+.004*sin(i*3)
        B.sdoos(st,"venster_wit",x,x+.146,1.143+i*.004,1.1469+i*.004,-.227,-.141,True)
    for j in range(6):
        B.sdoos(st,"roet",.294+.018*j,.296+.018*j,1.1747,1.1754,-.199,-.163,True)
    B.sdoos(st,EIKEN,1.012,1.493,1.143,1.154,-.488,-.199,True)
    for i in range(2):
        l = 1.025+.228*i
        B.sdoos(st,"venster_wit",l,l+.224,1.154,1.172,-.478,-.203,True)
        for j in range(15):
            h = -.45+j*.015
            B.vlak("roet",[st.p(u,1.1724,d) for u,d in ((l+.019,h),(l+.202,h),(l+.202,h+.00075),(l+.019,h+.00075))])
    B.staaf(EIKEN,st.p(.70,1.149,-.29),st.p(.802,1.149,-.202),.005,8)
    # Blusapparaat (bericht 1933), fabrikaat en plaats onbekend.
    x,y = 27.424,-21.958
    for a,b,r,s in ((0,.051,.101,.101),(.051,.568,.091,.091),(.568,.612,.091,.042),(.612,.674,.036,.031)):
        B.paal(KRUK,x,y,z+a,z+b,r,20,s)
    B.staaf(IJZER,(x-.073,y,z+.678),(x+.062,y,z+.678),.011,10)
    B.staaf(IJZER,(x+.063,y,z+.64),(x+.139,y,z+.414),.013,8)


def interieur(B,d,z):
    _balie(B,z)
    # Gebinten tussen beide ruimten, onder het lagere plafond.
    for y in (-29.36,-26.44,-20.56,-17.64):
        B.doos(STAAND,31.76,y-.076,z,31.92,y+.076,2.38)
        for s in (-1,1):
            B.staaf(EIKEN,(31.84,y,1.98),(31.84,y+s*.42,2.358),.059,8)
        B.doos(EIKEN,26.485,y-.065,2.328,38.28,y+.065,2.464)
    B.doos(EIKEN,31.75,-29.47,2.32,31.94,-17.55,2.455)
    for x in (28.225,30.125,34.4,36.16):
        for a,b in ([(-33.92,-13.78)] if x<31 else [(-29.398,-17.56)]):
            B.doos(EIKEN,x-.041,a,2.407,x+.041,b,2.471 if x<31 else 2.544)
    if not fijnwerk(B):
        # Kleine tweezijdige fietssilhouetten, de kijker van het hele plein houdt zijn eigen budget.
        for x,y in ((27.49,-27.1),(27.49,-28.5),(30.7,-30.8),(37.21,-25.1)):
            for asx in (x-.535,x+.535):
                for i in range(12):
                    B.vlak(IJZER,[(asx+r*cos(a),y,z+.355+r*sin(a))
                           for r,a in ((.35,i*pi/6),(.35,(i+1)*pi/6),(.31,(i+1)*pi/6),(.31,i*pi/6))])
            for a,b in [((-.535,.35),(-.24,.86)),((-.535,.35),(-.09,.28)),((-.24,.86),(-.09,.28)),
                        ((-.24,.81),(.35,.81)),((-.09,.28),(.39,.66)),((.535,.35),(.306,.965))]:
                B.staaf(IJZER,(x+a[0],y,z+a[1]),(x+b[0],y,z+b[1]),.016,3)
        return
    for laag in (False,True):
        B.vorm("noord_dames" if laag else "noord_heren")
        _fiets(B,laag)
    _deel(B,"rekken")
    nummer = 0
    for x,s,y0,n,bezet in [(27.49,-1,-33.347,11,(0,1,3,6,9,10)),(30.70,1,-33.347,6,(0,2,4,5)),
                            (27.49,-1,-20.26,9,(0,1,3,5,6,8)),(30.70,1,-16.71,4,(1,2)),
                            (37.21,1,-28.835,16,(0,2,3,6,7,9,11,14,15))]:
        for dx in (.195,.805):
            B.doos(IJZER,x+s*dx-.023,y0-.224,z,x+s*dx+.023,y0+(n-1)*.706+.224,z+.055)
        for i in range(n):
            y = y0+i*.706
            for v in (-.059,.059):
                a = (x+s*.195,y+v,z+.046)
                b = (x+s*.738,y+v,z+.369)
                B.staaf(IJZER,a,b,.012,8)
                B.staaf(IJZER,b,(x+s*.805,y+v,z+.043),.012,8)
            if i in bezet:
                vorm = "noord_dames" if (nummer%3==1) else "noord_heren"
                plek = Matrix.Translation((x,y,z)) @ Matrix.Rotation(pi if s<0 else 0,4,"Z")
                B.plaats(f"stoffering.{vorm}_{nummer}",vorm,plek)
                nummer += 1
