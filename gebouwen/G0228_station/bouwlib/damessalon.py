"""B6-01. Twee perronvakken en de afgewerkte achterkant van de ene deur vanuit B5."""
from math import sin,cos,pi
from .geo import Stelsel,houtrichting
from . import chef, garderobe as hout, wachtzaal as zaal

EIK,LICHT,DONKER=hout.EIK,hout.LICHT,hout.DONKER


def binnen(p,x,y,z):
    c=p.data["damessalon"]
    return (c["x_m"][0]-.0001<=x<=p.m["x_links_m"]-.0619 and
            8.6999<=y<=15.1301 and p.z-.0801<=z<=c["plafond_m"][1]+.0001)


def _kamerwanden(B,p,c,fijn):
    x,e=c["x_m"]
    a,b=c["y_m"]
    z=p.z
    laag,top=c["plafond_m"]
    d,l,r=c["dam_m"]
    hal=p.m["x_links_m"]-.062
    # De achterzijde van de oude hal heeft een plint tot 60 mm voor het muurvlak.
    B.doos("kalk",e+.002,a,z,hal,b,top)
    B.doos("kalk",d+.002,l+.002,z,e+.002,r-.002,laag)
    st=Stelsel((e,0,0),(-1,0,0))
    for u,v in ((a,l),(r,b)):
        zaal._vak(B,st,-v,-u,z,laag,fijn)
    zaal._vak(B,Stelsel((d,0,0),(-1,0,0)),-r,-l,z,laag,fijn)
    for y,s in ((l,-1),(r,1)):
        stijl=Stelsel((0,y,0),(0,s,0))
        zaal._vak(B,stijl,*sorted((-d*s,-e*s)),z,laag,fijn)
    # De muursprong van H6-02 blijft als zelfstandig, gedicht veld herkenbaar.
    midden,breed=c["portaal_m"]
    l,r=midden-breed/2,midden+breed/2
    voor=Stelsel((0,a,0),(0,1,0))
    for u,v in ((x,l),(l,r),(r,e)):
        B.doos("kalk",u,8.70,z,v,a-.002,top)
        zaal._vak(B,voor,-v,-u,z,laag,fijn)
    for u in (-l,-r):
        B.sdoos(voor,"lijst",u-.019,u+.019,z+1.205,z+5.109,0,.033)
    # West. De gedeelde muur, steen, het blad en het beslag behoren aan B5.
    w=p.data["wachtzaal"]
    y=w["panelen_m"][1]
    west=Stelsel((x+.002,0,0),(1,0,0))
    for u,v in ((a,y-.566),(y+.566,b)):
        zaal._vak(B,west,u,v,z,laag,fijn)
    B.vlak("zaalpapier",[west.p(u,h) for u,h in ((y-.566,z+2.659),(y+.566,z+2.659),
                                                  (y+.566,laag),(y-.566,laag))])
    for u,v in ((y-.604,y-.455),(y+.455,y+.604)):
        B.sdoos(west,EIK,u,v,z+.013,z+2.250,-.002,.030)
        for k in (.019,.054,.090):
            B.sdoos(west,LICHT,u+k,u+k+.017,z+.105,z+2.140,.03,.044)
    B.sdoos(west,EIK,y-.455,y+.455,z+2.124,z+2.250,-.002,.030)
    for h,k,d in ((2.25,2.638,.028),(2.638,2.666,.041),(2.666,2.689,.064)):
        B.sdoos(west,"lijst",y-.606,y+.606,z+h,z+k,-.002,d)
    zaal._paneel(B,west,y-.491,y+.491,z+2.30,z+2.60,.028,fijn)
    # De twee perrondeuren blijven van de gevel. B5 levert de binnenraamfunctie.
    zaal.perron(B,p,c,fijn)
    for stijl,u,v in ((west,a,b),(st,-b,-a),(voor,-e+.1,-x-.1),
                      (Stelsel((0,b,0),(0,-1,0)),x+.1,e-.1)):
        for i,j,d in ((.462,.427,.036),(.427,.393,.056),(.393,.136,.049),
                      (.136,.093,.069),(.093,.036,.082),(.036,0,.100)):
            B.sdoos(stijl,"kalk",u,v,laag-i,laag-j,0,d)


def _spiegel(B,x,y,z,fijn):
    """Losse ovale spiegel. De schouw van Sneek is in Nijmegen niet aangetoond."""
    st=Stelsel((x,y,z),(-1,0,0))
    n=48 if fijn else 20
    b,h=.40,.579
    oud=None
    for i,d,m in ((0,.0,EIK),(0,.045,DONKER),(.009,.058,EIK),(.026,.066,EIK),(.034,.051,LICHT),
                  (.043,.062,"messing"),(.053,.046,EIK),(.058,.034,"damesspiegel")):
        ring=[st.p((b-i)*cos(t*2*pi/n),(h-i)*sin(t*2*pi/n),d) for t in range(n)]
        if oud:
            for j in range(n):
                B.vlak(m,[oud[j-1],oud[j],ring[j],ring[j-1]])
        oud=ring
    B.vlak("damesspiegel",oud)
    if fijn:
        for i in (-2,-1,0,1,2):
            punten=[st.p(.042*i*sin(j*pi/16),h-.015+(.181-.024*abs(i))*sin(j*pi/20),.034)
                    for j in range(11)]
            hout._buis(B,EIK,punten,.012,6)
            B.staaf("messing",punten[-1],punten[-1]+st.n*.018,.018,8)


def _leestafel(B,x,y,z,fijn,kranten):
    """Gepolijst houten blad op vier gedraaide poten met regels en krantenstokken."""
    b,d=.44,.805
    h=z+.788
    for s in (-1,1):
        for t in (-1,1):
            u,v=x+s*(b-.088),y+t*(d-.092)
            zaal._rond(B,EIK,u,v,z,[(.039,0),(.042,.025),(.032,.065),(.029,.130),(.033,.203),
                                    (.044,.218),(.038,.238),(.058,.299),(.049,.34),(.030,.392),
                                    (.031,.547),(.049,.569),(.037,.597),(.038,.607)],12 if fijn else 6)
            B.doos("lijst",u-.043,v-.043,z+.607,u+.043,v+.043,h-.05)
        for t in (-.532,.532):
            chef._stoel(B,x+s*.708,y+t,z,-s,fijn)
        v=y+s*(d-.092)
        B.doos(EIK,x-b+.131,v-.021,z+.611,x+b-.131,v+.021,h-.05)
        u=x+s*(b-.088)
        B.doos(EIK,u-.022,y-d+.135,z+.611,u+.022,y+d-.135,h-.05)
        B.doos(LICHT,u-.024,y-d+.135,z+.618,u+.024,y+d-.135,z+.633)
    hout._profiel(B,EIK,[hout._hoekig(x-b+i,x+b-i,y-d+i,y+d-i,h+j,.028)
                          for i,j in ((.014,-.050),(.004,-.043),(.0,-.014),(.009,0))])
    if not kranten:return
    for s in (-1,1):
        u=x+s*.261
        for i in range(3):
            d=.008*i
            B.doos("papier",u-.133+d,y+.212-d,h+i*.005,u+.142+d,y+.599-d,h+(i+1)*.005)
        v=y-.469
        B.doos(DONKER,u-.113,v-.148,h,u+.113,v+.149,h+.024)
        B.doos("papier",u-.108,v-.146,h+.024,u+.108,v+.146,h+.028)
        if fijn:
            for k in range(10):
                B.doos("inkt",u-.077,v-.088+.019*k,h+.028,u+.077,v-.086+.019*k,h+.029)
        B.paal("messing",x,y+s*.684,h,h+.463,.015,8)
        zaal._rond(B,"messing",x,y+s*.684,h,[(.046,0),(.046,.016),(.019,.059)],12)
    B.staaf(EIK,(x,y-.711,h+.433),(x,y+.711,h+.433),.016,10)
    for j in range(-1,2):
        v=y+.42*j
        if fijn:
            B.staaf("messing",(x,v+.17,h+.452),(x,v+.17,h+.410),.005,6)
        for s in (-1,1):
            reeks=[(.002,.450),(.014,.446),(.023,.428),(.034,.258),(.079,.094+j*.018)]
            for (i,k),(l,m) in zip(reeks,reeks[1:]):
                q=[(x+s*u,v+t,h+w) for u,t,w in ((i,-.176,k),(l,-.176,m),(l,.176,m),(i,.176,k))]
                B.vlak("papier",q[::s])
                B.vlak("papier",[(a-s*.002,b,c) for a,b,c in q][::-s])


def kamer(B,p,schil=None):
    c=p.data["damessalon"]
    if not c["aan"]:return
    w=p.data["wachtzaal"]
    x,e=c["x_m"]
    a,b=c["y_m"]
    laag,top=c["plafond_m"]
    if not w["aan"] or abs(w["achterkant_m"]-x)>.0001 or w["plafond_m"]!=c["plafond_m"]:
        raise ValueError("Controleer de aansluiting op de noordwand van B5")
    assen=zaal.buitenassen(p,c)
    if len(assen)!=2:raise ValueError("Controleer de twee perrondeuren")
    if schil is not None and schil.detail and "perronzijde" in schil.delen:
        for as_ in assen:
            glas=[v for mat,v in schil.delen["perronzijde"] if mat=="glas" and len(v)==4 and
                  max(q.z for q in v)<5.5 and min(q.z for q in v)>.50 and
                  all(abs(q.y-15.13)<.0002 for q in v) and abs(sum(q.x for q in v)/4-as_)<.001]
            if len(glas)!=1:raise ValueError(f"Controleer het bestaande glas op {as_}")
    oud,=(d for d in p.data["kamers"]["kamer"] if d["naam"]=="damessalon")
    oud["in_plaats_van"]="damessalon"
    vorige=B.v
    B.kies("damessalon")
    fijn=B.rijk and B.detail>1
    hout._vloer(B,x,e,a,b,p.z)
    B.doos("kalk",x,a,laag,e,b,top)
    _kamerwanden(B,p,c,fijn)
    if c["spiegel"]:
        if schil is not None:
            from . import materialen
            materialen.effen("damesspiegel",(.73,.76,.75,1),.075,.95)
        _spiegel(B,e,12.25,p.z+1.956,fijn)
    if c["leestafel"]:
        _leestafel(B,*c["tafel_m"],p.z,fijn,c["kranten"])
    if c["hanglamp"]:
        zaal.lamp(B,*c["tafel_m"],laag,fijn)
    B.v[:]=houtrichting([("salonpapier" if m=="zaalpapier" else m,v) for m,v in B.v])
    B.v=vorige
