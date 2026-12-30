"""B5-01. Wachtkamer eerste en tweede klasse. G–H kijkt naar de salonwand."""
from math import sin,cos,pi,radians
from .geo import Stelsel, houtrichting
from . import chef, garderobe as hout, perrongevel as gevel

RAND="lijst"
EIK,LICHT,DONKER=hout.EIK,hout.LICHT,hout.DONKER


def binnen(p,x,y,z):
    c=p.data["wachtzaal"]
    eps=.0001
    return (c["x_m"][0]-eps<=x<=c["achterkant_m"]+eps and
            2.2596-eps<=y<=15.13+eps and p.z-.0801<=z<=c["plafond_m"][1]+eps and
            (x<=c["x_m"][1]+eps or y>=6.304-eps or x<=-21.22+eps))


def plan(p,vleugel,typen,indices=(4,5,6)):
    ramen=[]
    for i in indices:
        soort=vleugel["as_soort"][i]
        if soort not in ("topgevel","raam"):
            raise ValueError(f"Controleer raam {i+1} op de linkervleugel")
        t=vleugel["vensters"]["risaliet" if soort=="topgevel" else "begane_grond"]
        t=typen[t] if isinstance(t,str) else t
        sprong=vleugel["risaliet_voorsprong_m"] if soort=="topgevel" else 0
        y=vleugel["y_voorgevel_m"]+vleugel["voorgevel"]["veld_m"]-sprong+t["glas_diep_m"]
        ramen.append((vleugel["assen_m"][i],y,t))
    return ramen


def buitenassen(p,c):
    m=p.perron["benedenzone"]
    x,e=c["x_m"]
    begin,stap=m["eerste_liseen_m"],m["vak_m"]
    return sorted(-begin-(i+.5)*stap for i in range(m["vakken"][0])
                  if x<-begin-(i+.5)*stap<e)


def deurstand(p,x):
    return next((d[1:] for d in p.perron["benedenzone"]["vleugel"]["open"] if abs(d[0]-x)<.001),(0,0))


def gevelproef(B,p,c=None,ramen=None):
    """Alleen voor de plaatselijke proef. De werkelijke schil levert de ruiten, beslag en dorpels."""
    from . import vensters
    if c is None:
        c,ramen=p.data["wachtzaal"],p.zaalramen
    B.kies("linkervleugel")
    for x,y,t in ramen or ():
        st=Stelsel((0,y-t["glas_diep_m"],0),(0,-1,0))
        vensters._ramen(B,st,x,t)
    m=p.perron["benedenzone"]
    vl=dict(m["vleugel"])
    vl.update(aanzet=vl["aanzet_m"],plint=m["plint_m"][0][0])
    boog=gevel._Boog.om(vl["half_m"],*vl["boog_m"])
    d=vl["kozijn_d_m"]-.07
    hp=p.perron["perron_hoogte_m"]
    q=vl["deur"]
    h=q["half_m"]
    B.kies("perronzijde")
    for x in buitenassen(p,c):
        st=Stelsel((x,p.perron["y_gevel_m"]-m["muur_terug_m"],0),(0,1,0))
        stand=deurstand(p,x)
        gevel._vleugeldeur(B,st,vl,m["speklagen_m"],boog,not any(stand))
        gevel._dorpel(B,st,0,vl["half_m"],hp,m,d)
        top=vl["latei_m"][0]
        onder=vl["regels_m"][1][0]+.02 if any(stand) else hp
        gevel._plat(B,st,"glas",[(-h,onder),(h,onder),(h,top),(-h,top)],d)
        if any(stand):
            gevel.deurbladen(B,st,"perronzijde",str(x),"vleugel",q,h,vl["kozijn_d_m"]-.025,
                             q["top_m"]-gevel.BLAD_SPELING,q["stijlen_m"],stand,binnenverf=LICHT)


def _paneel(B,st,l,r,h,k,d,fijn):
    rand=hout._lijst(B,st,l,r,h,k,"lijst",[(0,d),(.007,d+.010),(.015,d+.010),(.024,d+.003)]
                     if fijn else [(0,d),(.016,d+.004)])
    B.vlak(LICHT,rand)


def _vak(B,st,a,b,z,top,fijn,n=None):
    """Twee rijen vakken tussen plint en deklijst. Wandpapier binnen de hoge lijst."""
    if b-a<.0005:return
    B.vlak("zaalpapier",[st.p(u,h) for u,h in ((a,z),(b,z),(b,top),(a,top))])
    if b-a<.06:return
    for m,h,k,d in ((DONKER,0,.150,.049),(EIK,.150,.184,.053),(EIK,.184,1.091,.028),
                    (LICHT,1.091,1.144,.051),("lijst",1.144,1.186,.066),(LICHT,1.186,1.205,.078)):
        B.sdoos(st,m,a,b,z+h,z+k,0,d)
    n=n or max(1,round((b-a)/.232))
    if (b-a)/n>.115:
        for i in range(n):
            l=a+(b-a)*i/n
            r=a+(b-a)*(i+1)/n
            for h,k in ((.239,.775),(.832,1.002)):
                _paneel(B,st,l+.016,r-.016,z+h,z+k,.028,fijn)
    if b-a>.31:
        hout._lijst(B,st,a+.055,b-.055,z+1.319,z+4.971,"zaalbies",
                    [(0,.001),(.012,.008),(.030,.008),(.042,.001)])
        if fijn:
            n=max(1,round((b-a)/.29))
            for i in range(n):
                u=a+(b-a)*(i+.5)/n
                for j in range(10):
                    h=z+1.545+.332*j
                    B.vlak("zaalbies",[st.p(u+du,h+dh,.0014) for du,dh in
                                      ((0,-.055),(.024,.002),(0,.055),(-.024,.002))])


def plein(B,p,c,ramen,fijn):
    x,e=c["x_m"]
    a,b=c["y_m"]
    top=c["plafond_m"][0]
    st=Stelsel((0,a,0),(0,1,0))
    begin=x
    for as_,glas,t in ramen:
        _vak(B,st,-as_+t["kozijn_m"],-begin,p.z,top,fijn)
        i=B.merk()
        chef._raam(B,st,as_,glas,t,p.z,top,fijn)
        B.v[i:]=[("zaalpapier" if m==chef.BEHANG else m,v) for m,v in B.v[i:]]
        begin=as_+t["kozijn_m"]
    _vak(B,st,-e,-begin,p.z,top,fijn)


def perron(B,p,c,fijn):
    """Twee binnengezichten. Bestaande deurmaten, slotzijde en ruitvlakken van C2-01."""
    x,e=c["x_m"]
    a,b=c["y_m"]
    z=p.z
    top=c["plafond_m"][0]
    m=p.perron["benedenzone"]["vleugel"]
    q=m["deur"]
    half=m["half_m"]
    glas=p.perron["y_gevel_m"]-p.perron["benedenzone"]["muur_terug_m"]+m["kozijn_d_m"]-.07
    st=Stelsel((0,b,0),(0,-1,0))
    vorige=x
    (r0,r1),(k0,k1)=m["regels_m"]
    licht,post,hart,breed,_=m["stijlen_m"]
    for as_ in buitenassen(p,c):
        l,r=as_-half,as_+half
        _vak(B,st,vorige,l,z,top,fijn)
        B.vlak("zaalpapier",[st.p(u,h) for u,h in ((l,r1),(r,r1),(r,top),(l,top))])
        # Oorspronkelijk ontbrak hier 12 mm. Sluit precies bij het achterste randje van de steen.
        B.vlak("steen",[(l,b,z),(r,b,z),(r,glas,.643),(l,glas,.643)])
        s=Stelsel((as_,glas,0),(0,-1,0))
        for u,v in ((-half,-post),(post,half)):
            B.sdoos(s,LICHT,u,v,.643,k0,0,glas-b+.033)
            B.sdoos(s,EIK,u+.016,v-.016,.655,k0,glas-b+.033,glas-b+.044)
        for u,v in ((-half,-licht),(licht,half)):
            B.sdoos(s,LICHT,u,v,k1,r0,0,glas-b+.033)
        for h,k in ((k0,k1),(r0,r1)):
            B.sdoos(s,LICHT,-half,half,h,k,0,glas-b+.033)
        for h in (-hart,hart):
            B.sdoos(s,LICHT,h-breed/2,h+breed/2,k1,r0,0,.076)
            B.sdoos(s,EIK,h-.014,h+.014,k1,r0,.076,.083)
        for u,v in ((-licht,-hart-breed/2),(-hart+breed/2,hart-breed/2),(hart+breed/2,licht)):
            hout._lijst(B,s,u,v,k1,r0,LICHT,[(0,.064),(.023,.064),(.045,.037)])
            for h,k in ((k1+.045,k1+.100),(r0-.050,r0-.045)):
                B.sdoos(s,LICHT,u+.045,v-.045,h,k,0,.037)
        B.sdoos(s,EIK,-half-.027,half+.027,r1,r1+.064,glas-b,glas-b+.066)
        B.sdoos(s,LICHT,-half-.035,half+.035,r1+.064,r1+.092,glas-b,glas-b+.078)
        if any(deurstand(p,as_)):
            vorige=r
            continue
        regels=[(.651,q["regels_m"][0][1]),*q["regels_m"][1:]]
        i=B.merk()
        gevel._deur(B,s,q,q["stijlen_m"],regels,.045,q["top_m"],diep=.002,binnen="brons")
        B.v[i:]=[(LICHT if m==gevel.DEUR else m,v) for m,v in B.v[i:]]
        vorige=r
    _vak(B,st,vorige,e,z,top,fijn)


def _fronton(B,st,z,half,fijn):
    """G–H, vloer tot de nok van de bekroning 2,95 m. Verdiept driehoekig veld."""
    B.sdoos(st,EIK,-half,half,z+2.659,z+2.689,0,.103)
    driehoek=None
    lagen=((0,.082),(.018,.119),(.033,.119),(.042,.095),(.054,.095),(.062,.065))
    for k,d in (lagen if fijn else (lagen[0],lagen[1],lagen[-1])):
        x=half-k*4
        punten=[st.p(u,z+h,d) for u,h in ((-x,2.689+k),(x,2.689+k),(0,2.950-k))]
        if driehoek is None:
            achter=[st.p(u,z+h,0) for u,h in ((-x,2.689),(x,2.689),(0,2.950))]
            for i in range(3):
                B.vlak(EIK,[achter[i-1],achter[i],punten[i],punten[i-1]])
        else:
            for i in range(3):
                B.vlak("lijst",[driehoek[i-1],driehoek[i],punten[i],punten[i-1]])
        driehoek=punten
    B.vlak(LICHT,driehoek)


def _blad(B,st,breed,z,kop,fijn):
    B.sdoos(st,EIK,.002,breed-.002,z+.016,kop-.003,-.044,0,rug=True)
    achter=Stelsel(st.p(breed,0,-.044),tuple(-i for i in st.n))
    for zijde in (st,achter):
        for i in range(3):
            l=.079+i*(breed-.158)/3
            r=l+(breed-.158)/3-.022
            for h,k in ((.232,.826),(.909,2.045)):
                _paneel(B,zijde,l+.011,r+.011,z+h,z+k,0,fijn)
    for zijde,u,s in ((st,breed-.053,-1),(achter,.053,1)):
        h=z+1.043
        B.sdoos(zijde,"beslag",u-.019,u+.019,h-.126,h+.042,0,.009)
        B.sdoos(zijde,DONKER,u-.004,u+.004,h-.080,h-.061,.009,.011)
        B.staaf("messing",zijde.p(u,h,.009),zijde.p(u,h,.056),.012,8)
        B.staaf("messing",zijde.p(u-.008*s,h,.056),zijde.p(u+.108*s,h,.056),.011,8)


def _kader(B,p,c,hart,salon,fijn):
    x=c["x_m"][1]
    diep=c["achterkant_m"]-x
    st=Stelsel((x,hart,0),(-1,0,0))
    vrij,hoog,half=(.908,2.124,.767) if salon else (.948,2.133,.772)
    b,z=vrij/2,p.z
    kop=z+hoog
    voet=b+.112
    B.sdoos(st,"steen",-voet,voet,z-.023,z+.012,-diep,0,rug=True)
    for u,v in ((-voet,-b),(b,voet)):
        B.sdoos(st,EIK,u,v,z+.012,kop,-diep,.036,rug=True)
        for h,k,d in ((.015,.198,.087),(.198,2.048,.059),(2.048,hoog,.078)):
            B.sdoos(st,"lijst",u-.015,v+.015,z+h,z+k,.036,d)
        for q in (u+.024,u+.05,u+.076):
            B.sdoos(st,LICHT,q,q+.010,z+.211,z+2.035,.059,.067)
    B.sdoos(st,EIK,-voet,voet,kop,z+2.659,-diep,.036,rug=True)
    B.sdoos(st,RAND,-voet-.053,voet+.053,kop,z+2.213,.036,.095)
    _paneel(B,st,-b,b,z+2.295,z+2.64,.036,fijn)
    _fronton(B,st,z,half,fijn)
    for u,v in ((-b,-b+.015),(b-.015,b)):
        B.sdoos(st,EIK,u,v,z+.012,kop,-.016,.005,rug=True)
    B.sdoos(st,EIK,-b+.015,b-.015,kop-.014,kop,-.016,.005,rug=True)
    for h in (.28,1.10,1.916):
        B.sdoos(st,"beslag",-b-.048,-b-.008,z+h-.034,z+h+.034,.067,.078,rug=True)
        B.staaf("beslag",st.p(-b+.002,z+h-.058,.076),st.p(-b+.002,z+h+.058,.076),.009,8)
    hoek=c["salon_graden"] if salon else 0
    if not 0<=hoek<=90:raise ValueError("Kies 0 tot 90 graden")
    t=radians(hoek)
    spil=Stelsel(st.p(-b+.002,0,.076),(-cos(t),sin(t),0))
    _blad(B,Stelsel(spil.p(0,0,-.021),spil.n),vrij-.004,z,kop,fijn)


def _console(B,st,as_,z,top,fijn,laag):
    """Trapvormige aanzet met twee geschulpte zijden en een houten rozet op de kop."""
    B.sdoos(st,"kalk",as_-.161,as_+.161,z,top,0,.092)
    for h,k,d,b in ((0,.17,.176,.198),(.17,.22,.187,.184),(.22,1.15,.135,.161),
                    (1.15,1.22,.169,.186),(1.22,laag,.117,.141)):
        B.sdoos(st,"lijst",as_-b,as_+b,z+h,z+k,.092,d)
    B.sdoos(st,LICHT,as_-.108,as_+.108,z+1.31,z+laag-.080,.117,.131)
    profiel=[(.09,laag),(.158,laag),(.211,laag+.055),(.218,laag+.184),
             (.159,laag+.28),(.163,3.795),(.224,4.039),(.378,4.286),
             (.526,4.378),(.642,4.413),(.685,4.50),(.673,4.606),(.612,4.659),(.09,4.659)]
    for s in (-1,1):
        zij=[st.p(as_+s*.108,z+h,d) for d,h in profiel]
        B.vlak(EIK,zij[::-s])
    for i,(d,h) in enumerate(profiel):
        e,k=profiel[(i+1)%len(profiel)]
        B.vlak(EIK,[st.p(as_-.108,z+h,d),st.p(as_+.108,z+h,d),
                    st.p(as_+.108,z+k,e),st.p(as_-.108,z+k,e)])
    B.sdoos(st,"lijst",as_-.155,as_+.155,z+4.659,z+4.743,.09,.702)
    B.sdoos(st,"kalk",as_-.132,as_+.132,z+4.743,top-.316,.09,.573)
    B.sdoos(st,LICHT,as_-.185,as_+.185,top-.316,top-.252,.090,.729)
    if fijn:
        for i in range(-1,2):
            for (d,h),(e,k) in zip(profiel[3:9],profiel[4:10]):
                B.staaf(LICHT,st.p(as_+.059*i,z+h,d+.002),st.p(as_+.059*i,z+k,e+.002),.009,6)
        for s in (-1,1):
            B.staaf("lijst",st.p(as_+s*.108,z+4.534,.520),st.p(as_+s*.126,z+4.534,.520),.102,18)
            B.vlak("lijst",[st.p(as_+s*.126,z+4.534+.100*sin(j*pi/9),.520+.100*cos(j*pi/9))
                            for j in range(18)][::-s])
            for i in range(8):
                t=i*pi/4
                B.staaf(LICHT,st.p(as_+s*.13,z+4.534,.52),
                        st.p(as_+s*.13,z+4.534+.072*sin(t),.52+.072*cos(t)),.008,5)


def _langs(B,p,c,fijn):
    x,e=c["x_m"]
    a,b=c["y_m"]
    z=p.z
    laag,top=c["plafond_m"]
    oud,salon=c["panelen_m"]
    p1,p2=c["pijlers_m"]
    # Noordwand. De onderbrekingen gaan tot de werkelijke achterzijde van de kozijnen.
    st=Stelsel((e,0,0),(-1,0,0))
    delen=((a,p1-.161,13),(p1+.161,oud-.586,5),(oud+.586,salon-.566,5),
           (salon+.566,p2-.161,5),(p2+.161,b,13))
    for u,v,n in delen:
        _vak(B,st,-v,-u,z,laag,fijn,n)
    for u,v in ((a,6.304),(6.304,oud-.586),(oud+.586,salon-.566),(salon+.566,b)):
        einde=-21.222 if u==a else c["achterkant_m"]
        B.doos("kalk",e+.002,u,z,einde,v,top)
    for hart,h,s in ((oud,.586,False),(salon,.566,True)):
        B.doos("kalk",e+.002,hart-h,z+2.659,c["achterkant_m"],hart+h,top)
        B.vlak("zaalpapier",[st.p(u,k) for u,k in ((-hart-h,z+2.659),(-hart+h,z+2.659),
                                                   (-hart+h,laag),(-hart-h,laag))])
        _kader(B,p,c,hart,s,fijn)
    # B4 levert één kozijn met dorpel. Het bestaande eenvoudige zaalvlak blijft voorlopig dicht.
    l,r=c["restauratie_m"]-1,c["restauratie_m"]+1
    zuid=Stelsel((x,0,0),(1,0,0))
    for u,v in ((a,p1-.161),(p1+.161,l),(r,p2-.161),(p2+.161,b)):
        _vak(B,zuid,u,v,z,laag,fijn)
    B.vlak("zaalpapier",[zuid.p(u,k) for u,k in ((l,z+2.72),(r,z+2.72),(r,laag),(l,laag))])
    if not p.data.get("restauratiezaal",{}).get("aan",False):
        # Alleen tot B4 haar eigen kozijn levert. Geen open gat in een proef van alleen deze kamer.
        B.vlak(EIK,[zuid.p(u,k) for u,k in ((l,z),(r,z),(r,z+2.72),(l,z+2.72))])
        for i in range(2):
            for h,k in ((.17,.82),(.94,2.25)):
                _paneel(B,zuid,l+.085+i,l+.915+i,z+h,z+k,0,fijn)
    for i,y in enumerate((p1,p2)):
        for stijl,u in ((st,-y),(zuid,y)):
            _console(B,stijl,u,z,laag,fijn,3.195 if i==0 else 3.046)
        B.doos(EIK,x,y-.118,laag-.252,e,y+.118,laag)
        B.doos("lijst",x,y-.134,laag-.250,e,y+.134,laag-.215)
    for stijl,u,v in ((st,-b,-a),(zuid,a,b),(Stelsel((0,a,0),(0,1,0)),-e+.12,-x-.12),
                      (Stelsel((0,b,0),(0,-1,0)),x+.12,e-.12)):
        for l,r,d in ((.465,.413,.041),(.413,.359,.070),(.359,.103,.057),(.103,.061,.092),(.061,0,.12)):
            B.sdoos(stijl,"kalk",u,v,laag-l,laag-r,0,d)

def _rond(B,mat,x,y,z,profiel,n):
    hout._profiel(B,mat,[[(x+r*cos(j*2*pi/n),y+r*sin(j*2*pi/n),z+h)
                       for j in range(n)] for r,h in profiel])


def lamp(B,x,y,top,fijn):
    """Hangend opaalglas zoals op de opname van Utrecht in 1936. Geen extra lichtbron."""
    n=16 if fijn else 8
    _rond(B,"lamp_brons",x,y,top,[(.032,-.133),(.051,-.086),(.114,-.053),(.126,-.035),(.126,0)],n)
    B.paal("lamp_brons",x,y,top-2.125,top-.133,.009,8)
    _rond(B,"lamp_brons",x,y,top,[(.077,-2.208),(.080,-2.176),(.034,-2.143),(.023,-2.125)],n)
    _rond(B,"lamp_opaal",x,y,top,[(.062,-2.478),(.131,-2.463),(.181,-2.430),(.201,-2.407),
                                  (.199,-2.380),(.123,-2.315),(.078,-2.246),(.066,-2.208)],n)


def _tafelkleed(B,x,y,h,fijn):
    """Vier panden met hangende hoeken en een smalle ingeweven rand."""
    r=.49
    n=12 if fijn else 4
    lijnen=[[],[],[]]
    for k in range(4):
        for j in range(n):
            t=j/n
            u,v=(r*(2*t-1),-r)
            for _ in range(k):
                u,v=-v,u
            val=.174+.156*abs(2*t-1)**6
            uit=.027+.017*cos((j+2)*pi/2)
            for rij,(d,hoog) in enumerate(((1,0),(1+uit,-val+.025),(1+uit*1.07,-val))):
                lijnen[rij].append((x+u*d,y+v*d,h+hoog))
    B.vlak("zaalkleed",[(x-r,y-r,h),(x+r,y-r,h),(x+r,y+r,h),(x-r,y+r,h)])
    for a,b,mat in zip(lijnen,lijnen[1:],("zaalkleed","zaalbies")):
        for i in range(len(a)):
            B.vlak(mat,[a[i-1],b[i-1],b[i],a[i]])


def _onderstel(B,x,y,z):
    """Gedraaide stam met een ronde hiel en kleine kraag onder het blad, invulling C."""
    # De buitenmaat blijft 540 mm, de onderzijde van het blad blijft op 720 mm.
    # De kleine kraal en de twee uitsprongen worden als één gesloten profiel gedraaid.
    _rond(B,DONKER,x,y,z,[
        (.255,0),(.264,.003),(.269,.010),(.270,.015),
        (.270,.026),(.266,.037),(.256,.044),
        (.247,.049),(.247,.052),(.241,.057),
        (.203,.060),(.165,.068),(.153,.073),
        (.142,.085),(.132,.089),
        (.127,.098),(.118,.108),(.098,.134),(.084,.159),(.073,.184),
        (.062,.222),(.064,.233),(.064,.237),
        (.055,.244),(.051,.300),(.051,.564),
        (.056,.590),(.065,.599),(.065,.604),
        (.063,.614),(.069,.624),(.082,.637),(.104,.651),
        (.120,.658),(.132,.670),(.132,.677),
        (.123,.684),(.121,.688),(.132,.697),
        (.136,.704),(.136,.717),(.133,.720)],80)


def _linnen(B,x,y,h):
    """Afgeronde vouw om het blad, zachte plooien in de hoeken, twee banen in de zoom."""
    n=28
    r=.480
    B.vlak("zaalkleed",[(x-r,y-r,h),(x+r,y-r,h),(x+r,y+r,h),(x-r,y+r,h)])
    rijen=[[] for _ in range(13)]
    for k in range(4):
        for j in range(n):
            t=2*j/n-1
            q=abs(t)
            # De hoeken hangen dieper. Daar komt meer stof samen dan langs het midden.
            val=.174+.156*q**6
            golf=.010+.004*cos(3*pi*t)-q**2*(.009*cos(5*pi*t)+.005*cos(9*pi*t))
            zoom=.011+.004*cos(4*pi*t)+.006*cos(6*pi*t)
            for i,hoek in enumerate((0,pi/8,pi/4,3*pi/8,pi/2)):
                straal=r+.010*sin(hoek)
                u,v=straal*t,-straal
                for _ in range(k):
                    u,v=-v,u
                rijen[i].append((x+u,y+v,h-.010*(1-cos(hoek))))
            for i,diepte in enumerate((.036,.071,.104,val-.042,val-.026,val-.015,val-.005,val)):
                f=(diepte-.010)/(val-.010)
                uitsteken=.490+(.35*zoom+.65*golf)*f**1.25
                u,v=t*uitsteken+.009*f*f*sin(3*pi*t)*(1-q),-uitsteken
                for _ in range(k):
                    u,v=-v,u
                rijen[i+5].append((x+u,y+v,h-diepte))
    for j,(a,b) in enumerate(zip(rijen,rijen[1:])):
        mat="zaalbies" if j in (9,11) else "zaalkleed"
        for i in range(len(a)):
            B.vlak(mat,[a[i-1],b[i-1],b[i],a[i]])


def _porselein(B,x,y,h):
    """Schoteltje met opstaande rand. Hol kopje met voetring en één gebogen oor."""
    _rond(B,"room",x,y,h,[(.038,0),(.040,.002),(.041,.003),(.056,.004),
            (.073,.007),(.086,.011),(.095,.014),(.097,.015),(.098,.017),(.097,.0187),
            (.095,.019),(.086,.016),(.070,.011),(.055,.009),(.042,.008),(.031,.008)],32)
    _rond(B,"room",x,y,h,[(.029,.008),(.030,.009),(.030,.012),(.033,.014),
            (.038,.018),(.041,.022),(.044,.029),(.046,.036),(.0485,.052),(.050,.074),
            (.0498,.076),(.0487,.0776),(.0475,.078),(.046,.0775),(.045,.076),
            (.044,.064),(.043,.047),(.041,.034),(.038,.025),(.032,.019),(.025,.016)],32)
    B.schijf("inkt",x,y,.045,h+.074,32)
    # De doorsneden volgen de raaklijn aan het oor, zonder losse eindrollen.
    oor=[]
    for i in range(17):
        t=i*pi/16
        b=.0455+.0025*cos(t)+.022*sin(t)
        z=.048+.019*cos(t)
        dy=.0025*sin(t)-.022*cos(t)
        dz=-.019*sin(t)
        lengte=(dy*dy+dz*dz)**.5
        r=.004+.0016*cos(t)**4
        oor.append([(x+r*cos(j*pi/5),y-b+dz*r*sin(j*pi/5)/lengte,h+z-dy*r*sin(j*pi/5)/lengte)
                    for j in range(10)])
    hout._profiel(B,"room",oor)


def tafel(B,x,y,z,fijn,doek,invulling):
    """Twee bezoekersstoelen, vierkante tafel met doek of een rond houten blad."""
    h=z+.785
    n=40 if fijn else 10
    if fijn:
        _onderstel(B,x,y,z)
    else:
        _rond(B,DONKER,x,y,z,[(.27,0),(.27,.036),(.236,.057),(.146,.073),(.133,.086),(.069,.196),
                              (.052,.241),(.051,.592),(.087,.635),(.132,.67),(.136,.72)],n)
    if doek:
        B.doos(EIK,x-.486,y-.486,h-.065,x+.486,y+.486,h-.003)
        if fijn:
            _linnen(B,x,y,h)
        else:
            _tafelkleed(B,x,y,h,False)
    elif fijn:
        _rond(B,EIK,x,y,h,[(.458,-.065),(.472,-.064),(.485,-.061),(.498,-.055),(.505,-.049),
                           (.507,-.045),(.507,-.039),(.504,-.036),(.506,-.032),(.510,-.027),
                           (.511,-.021),(.511,-.011),(.510,-.006),(.508,-.002),(.506,0)],96)
    else:
        _rond(B,EIK,x,y,h,[(.458,-.065),(.507,-.045),(.511,-.021),(.506,0)],n)
    for s in (-1,1):
        chef._stoel(B,x+.79*s,y,z,-s,fijn)
        if fijn:
            # De rugstijlen vallen tot op de zitting, ook op de achterste 8 mm voorbij de inleg.
            st=Stelsel((x+.79*s,y,0),(-s,0,0))
            for u in (-.102,0,.102):
                B.sdoos(st,"lijst",u-.019,u+.019,z+.459,z+.465,-.212,-.204,rug=True)
    if not invulling:return
    # Twee schoteltjes, kopjes en staart van het oor. Geen verzonnen tekst op de krant.
    for s in (-1,1):
        a,b=x+s*.302,y-s*.112
        if fijn:
            _porselein(B,a,b,h)
            continue
        _rond(B,"room",a,b,h,[(.053,0),(.098,.014),(.098,.019),(.086,.019),(.036,.008)],n)
        _rond(B,"room",a,b,h,[(.029,.008),(.046,.036),(.050,.078),(.045,.078),(.042,.073)],n)
        B.schijf("inkt",a,b,.041,h+.074,n)
    if doek:
        B.doos("papier",x-.145,y+.016,h,x+.145,y+.207,h+.004)
        B.doos("papier",x-.137,y+.018,h+.004,x+.129,y+.198,h+.006)
    else:
        _rond(B,"messing",x,y,h,[(.067,0),(.068,.017),(.036,.021),(.027,.164),(.048,.167)],n)
        _rond(B,"lamp_room",x,y,h,[(.045,.166),(.071,.192),(.073,.243),(.046,.278),(.026,.281)],n)


def kamer(B,p,schil=None):
    """Laat kamers.kamers alleen de drie oorspronkelijke ondergordijnen aan het plein maken."""
    c=p.data["wachtzaal"]
    if not c["aan"]:return
    oud,=(d for d in p.data["kamers"]["kamer"] if d["naam"]=="wachtkamer eerste en tweede klasse")
    oud["in_plaats_van"]="wachtzaal"
    vorige=B.v
    B.kies("wachtzaal")
    fijn=B.rijk and B.detail>1
    x,e=c["x_m"]
    a,b=c["y_m"]
    laag,top=c["plafond_m"]
    if len(buitenassen(p,c))!=3 or len(p.zaalramen)!=3:
        raise ValueError("De wachtkamer heeft drie paren aan het perron en drie ramen aan het plein")
    if schil is not None and schil.detail:
        for naam,assen,y in (("perronzijde",buitenassen(p,c),15.13),
                             ("linkervleugel",[r[0] for r in p.zaalramen],2.2596)):
            if naam not in schil.delen:continue
            for as_ in assen:
                glas=[v for mat,v in schil.delen[naam] if mat=="glas" and len(v)==4 and
                      max(q.z for q in v)<5.5 and min(q.z for q in v)>.50 and
                      all(abs(q.y-y)<.0002 for q in v) and abs(sum(q.x for q in v)/4-as_)<.001]
                if len(glas)!=1:
                    raise ValueError(f"Wachtkamer I en II verwacht één gevelruit op {as_} en {y}")
    hout._vloer(B,x,e,a,b,p.z)
    B.doos("kalk",x,a,laag,e,b,top)
    plein(B,p,c,p.zaalramen,fijn)
    perron(B,p,c,fijn)
    _langs(B,p,c,fijn)
    if c["meubels"]:
        for i,(u,v) in enumerate(((-29.35,3.83),(-26.36,3.83),(-23.19,3.83),(-29.35,6.17),
                                  (-23.19,6.17),(-29.24,11.91),(-23.30,11.91))):
            tafel(B,u,v,p.z,fijn,i not in (1,5),c["invulling"])
        for u in (-28.71,-23.80):
            for v in (4.28,8.52,12.76):
                lamp(B,u,v,laag,fijn)
    B.v[:]=houtrichting(B.v)
    B.v=vorige
