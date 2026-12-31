"""B3-02. Tussen de zalen. De buffetwerkplek aan het plein hoort bij B3-01."""
from math import cos, sin, radians
from .geo import Stelsel, houtrichting
from . import garderobe as hout, perrongevel as gevel

EIK, LICHT, DONKER = hout.EIK, hout.LICHT, hout.DONKER


def binnen(p,x,y,z):
    c=p.data["buffetkamer"]
    return (p.wr-.0001<=x<=c["restauratie_m"][0]+.0001 and
            c["achterwerk_m"]-.0001<=y<=glasvlak(p)+.0001 and
            p.z-.0801<=z<=c["plafond_m"][1]+.0001)


def glasvlak(p):
    m=p.perron["benedenzone"]
    return p.perron["y_gevel_m"]-m["muur_terug_m"]+m["vleugel"]["kozijn_d_m"]-.070


def deuren(p):
    """Assen van de perrongevel, zonder eigen afronding of extra glas."""
    c=p.data["buffetkamer"]
    m=p.perron["benedenzone"]
    begin,stap=m["eerste_liseen_m"],m["vak_m"]
    assen=sorted(-begin-(i+.5)*stap for i in range(m["vakken"][0])
                 if c["x_m"][0]<-begin-(i+.5)*stap<c["x_m"][1])
    if len(assen)!=2 or any(abs(u-x)<.001 and (a or b) for x in assen for u,a,b in m["vleugel"]["open"]):
        raise ValueError("Controleer de twee dichte paren achter B3-02")
    return assen


def perron_alleen(B,p):
    """Plaatselijk de twee oorspronkelijke C2-01-paren, inclusief hun eigen dorpels."""
    m=p.perron["benedenzone"]
    vl=dict(m["vleugel"])
    vl.update(aanzet=vl["aanzet_m"],plint=m["plint_m"][0][0])
    boog=gevel._Boog.om(vl["half_m"],*vl["boog_m"])
    d=vl["kozijn_d_m"]-.07
    hp=p.perron["perron_hoogte_m"]
    h=vl["deur"]["half_m"]
    B.kies("perronzijde")
    for x in deuren(p):
        st=Stelsel((x,glasvlak(p)-d,0),(0,1,0))
        gevel._vleugeldeur(B,st,vl,m["speklagen_m"],boog)
        gevel._dorpel(B,st,0,vl["half_m"],hp,m,d)
        top=vl["latei_m"][0]
        gevel._plat(B,st,"glas",[(-h,hp),(h,hp),(h,top),(-h,top)],d)


def _wand(B,st,a,b,z,top,plint=True):
    B.vlak("kalk",[st.p(u,h) for u,h in ((a,z),(b,z),(b,top),(a,top))])
    if plint and b-a>.085:
        hout._wandhout(B,st,a+.01,b-.01,z)


def _perron(B,p,c):
    """Twee binnengezichten. Bestaande deurmaten, slotzijde en ruitvlakken van C2-01."""
    x,e=c["x_m"]
    a,b=c["y_m"]
    z=p.z
    top=c["plafond_m"][0]
    m=p.perron["benedenzone"]["vleugel"]
    q=m["deur"]
    half=m["half_m"]
    glas=glasvlak(p)
    st=Stelsel((0,b,0),(0,-1,0))
    vorige=x
    (r0,r1),(k0,k1)=m["regels_m"]
    licht,post,hart,breed,_=m["stijlen_m"]
    for as_ in deuren(p):
        l,r=as_-half,as_+half
        _wand(B,st,vorige,l,z,top)
        _wand(B,st,l,r,r1,top,False)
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
        regels=[(.651,q["regels_m"][0][1]),*q["regels_m"][1:]]
        i=B.merk()
        gevel._deur(B,s,q,q["stijlen_m"],regels,.045,q["top_m"],diep=.002,binnen="brons")
        B.v[i:]=[(LICHT if m==gevel.DEUR else m,v) for m,v in B.v[i:]]
        vorige=r
    _wand(B,st,vorige,e,z,top)


def _beeld(B,st,l,r,voet,kop,fijn):
    """Twee gefreesde panelen aan één kant van de stijlen."""
    for a,b in ((voet+.145,voet+.78),(voet+.899,kop-.112)):
        rand=hout._lijst(B,st,l+.071,r-.071,a,b,"lijst",
                         [(0,0),(.011,.013),(.033,.013),(.048,.003)] if fijn else [(0,0),(.034,.004)])
        B.vlak(LICHT,rand)


def _kruk(B,st,u,h,s=1):
    B.sdoos(st,"beslag",u-.019,u+.019,h-.126,h+.042,0,.008)
    B.sdoos(st,DONKER,u-.004,u+.004,h-.080,h-.061,.008,.010)
    B.staaf("brons",st.p(u,h,.008),st.p(u,h,.052),.012,8)
    B.staaf("brons",st.p(u-.108*s,h,.052),st.p(u+.010*s,h,.052),.011,8)


def _zijdeur(B,p,c,fijn):
    """III houdt het oorspronkelijke blad en het volledige zaalfront van F33162."""
    z=p.z
    x=c["x_m"][0]
    a,b=c["y_m"]
    m=p.data["buffet"]["noordwand"]
    l,r=[p.wv+v for v in m["deur_y_m"]]
    kop=z+m["deur_h_m"][0]
    st=Stelsel((x,0,0),(1,0,0))
    if abs(x-p.wr-m["muur_m"])>.001:
        raise ValueError("De zuidwand en III vallen niet meer samen")
    for u,v in ((a,l),(r,b)):
        _wand(B,st,u,v,z,c["plafond_m"][0])
    _wand(B,st,l,r,kop,c["plafond_m"][0],False)
    # Het achtervlak van het bestaande blad ontbreekt. Dit vlak sluit aan op de rand van de stijlen.
    d=p.wr+.070
    vlak=Stelsel((d,0,0),(1,0,0))
    B.vlak(LICHT,[vlak.p(u,h) for u,h in ((l,z),(r,z),(r,kop),(l,kop))])
    _beeld(B,vlak,l,r,z,kop,fijn)
    _kruk(B,vlak,l+.08,z+1.05,-1)
    B.doos("steen",p.wr,l,z-.017,x,r,z+.002)
    for u,v in ((l,l+.057),(r-.057,r)):
        B.doos(EIK,d,u,z+.002,x+.020,v,kop)
        B.doos(LICHT,x+.020,u+.009,z+.002,x+.030,v-.009,kop)
    B.doos(EIK,d,l,kop,x+.023,r,kop+.070)
    B.doos(LICHT,x,l-.045,kop+.070,x+.048,r+.045,kop+.102)


def _deur(B,st,breed,z,kop,diep,hoek,fijn):
    """Een kozijn en dorpel over de wanddikte. Positieve draai naar de buffetkamer."""
    if not 0<=hoek<=90:
        raise ValueError("Kies 0 tot 90 graden")
    b=breed/2
    B.sdoos(st,"steen",-b-.070,b+.070,z-.017,z+.012,-diep,0,rug=True)
    for u,v in ((-b-.070,-b),(b,b+.070)):
        B.sdoos(st,EIK,u,v,z+.012,kop,-diep,.018,rug=True)
        B.sdoos(st,LICHT,u+.01,v-.01,z+.012,kop,.018,.033)
    B.sdoos(st,EIK,-b-.070,b+.070,kop,kop+.077,-diep,.018,rug=True)
    B.sdoos(st,LICHT,-b-.093,b+.093,kop+.077,kop+.114,0,.037)
    for h in (.24,1.08,1.98):
        B.sdoos(st,"beslag",-b-.047,-b-.008,z+h-.034,z+h+.034,.033,.062,rug=True)
        B.staaf("beslag",st.p(-b+.002,z+h-.056,.062),st.p(-b+.002,z+h+.056,.062),.009,8)
    t=radians(hoek)
    n=tuple(st.n[i]*cos(t)-st.u[i]*sin(t) for i in range(3))
    as_=Stelsel(st.p(-b+.002,0,.062),n)
    blad=Stelsel(as_.p(0,0,-.013),n)
    b2=breed-.006
    B.sdoos(blad,LICHT,.002,b2,z+.017,kop-.002,-.044,0,rug=True)
    _beeld(B,blad,.002,b2,z+.017,kop-.002,fijn)
    _kruk(B,blad,b2-.050,z+1.08)
    rug=Stelsel(blad.p(0,0,-.044),tuple(-i for i in n))
    _beeld(B,rug,-b2,-.002,z+.017,kop-.002,fijn)
    _kruk(B,rug,-b2+.050,z+1.08,-1)
    for u,v in ((-b,-b+.018),(b-.018,b)):
        B.sdoos(st,EIK,u,v,z+.012,kop,-.017,.003,rug=True)
    B.sdoos(st,EIK,-b+.018,b-.018,kop-.018,kop,-.017,.003,rug=True)

def _scheidingen(B,p,c,fijn):
    x,e=c["x_m"]
    a,b=c["y_m"]
    z=p.z
    laag,top=c["plafond_m"]
    # Enkel kozijn aan de restauratiezijde. Het oude zaalvlak blijft tot B4-01 dicht.
    rug,as_=c["restauratie_m"]
    st=Stelsel((e,as_,0),(-1,0,0))
    vrij=.896
    h=vrij/2+.070
    kop=z+2.28
    for u,v in ((as_-b,-h),(h,as_-a)):
        _wand(B,st,u,v,z,laag)
        zaal=p.data.get("restauratiezaal",{})
        if u<0 and zaal.get("aan"):
            # De perronstijl bij x −40,955 krijgt achter de zijdeur een ondiepe dagkant.
            zijde,knik=zaal["sprong_m"]
            B.sdoos(st,"kalk",u,as_-knik,z,top,e-zijde+.003,-.002,rug=True)
            B.sdoos(st,"kalk",as_-knik,v,z,top,e-rug+.003,-.002,rug=True)
        else:
            B.sdoos(st,"kalk",u,v,z,top,e-rug+.003,-.002,rug=True)
    _wand(B,st,-h,h,kop+.077,laag,False)
    B.sdoos(st,"kalk",-h,h,kop+.077,top,e-rug+.003,-.002,rug=True)
    _deur(B,st,vrij,z,kop,rug-e,c["restauratie_graden"],fijn)
    # Middelste van drie vakken. De andere twee hebben dichte panelen op de kamerwand.
    links,as_,rechts=c["werkvakken_m"]
    st=Stelsel((as_,a,0),(0,1,0))
    vrij=.742
    h=vrij/2+.070
    rug=c["achterwerk_m"]
    for u,v in ((as_-e,-h),(h,as_-x)):
        _wand(B,st,u,v,z,laag,False)
        B.sdoos(st,"kalk",u,v,z,top,rug-a,-.003,rug=True)
    _wand(B,st,-h,h,kop+.077,laag,False)
    B.sdoos(st,"kalk",-h,h,kop+.077,top,rug-a,-.003,rug=True)
    _deur(B,st,vrij,z,kop,a-rug,c["werkdeur_graden"],fijn)
    for midden in (as_-rechts,as_-links):
        B.sdoos(st,LICHT,midden-.435,midden+.435,z,kop+.077,0,.020)
        rand=Stelsel(st.p(midden,0,.020),st.n)
        _beeld(B,rand,-.43,.43,z,kop,fijn)
        B.sdoos(st,DONKER,midden-.435,midden+.435,z,z+.104,.020,.032)
        B.sdoos(st,EIK,midden-.453,midden+.453,kop+.077,kop+.110,0,.037)
    hout._wandhout(B,st,as_-e+.035,as_-rechts-.444,z)
    hout._wandhout(B,st,as_-links+.444,as_-x-.035,z)


def _tafel(B,z,fijn,invulling):
    """Losse smalle afzettafel aan het korte stuk muur, geen extra uitgifte."""
    l,r,a,b=-47.43,-46.05,11.67,12.15
    h=z+.84
    hout._profiel(B,EIK,[hout._hoekig(l+i,r-i,a+i,b-i,h+dh,.032)
                         for dh,i in ((-.043,.006),(-.035,0),(-.008,0),(0,.006))])
    for u in (l+.075,r-.075):
        for v in (a+.067,b-.067):
            B.doos(LICHT,u-.024,v-.024,z,u+.024,v+.024,h-.043)
            for k in (.055,.695):
                B.doos(EIK,u-.029,v-.029,z+k,u+.029,v+.029,z+k+.027)
        B.doos(EIK,u-.018,a+.091,h-.132,u+.018,b-.091,h-.043)
    for v in (a+.067,b-.067):
        B.doos(EIK,l+.099,v-.018,h-.132,r-.099,v+.018,h-.043)
        B.doos(EIK,l+.099,v-.016,z+.125,r-.099,v+.016,z+.158)
    if invulling:
        # Twee stapeltjes geglazuurde borden. Aantal en plaatsing zijn hypothetisch.
        for u,n in ((-47.09,4),(-46.47,2)):
            for i in range(n):
                t=h+.018*i
                ringen=[[(u+r*cos(j*2*3.14159265/seg),11.89+r*sin(j*2*3.14159265/seg),t+dh)
                         for j in range(seg)] for seg in [20 if fijn else 10]
                        for r,dh in ((.071,0),(.109,.015),(.111,.022),(.105,.022),(.068,.008))]
                hout._profiel(B,"room",ringen)


def kamer(B,p,schil=None):
    c=p.data["buffetkamer"]
    if not c["aan"]:
        return
    oud,=(d for d in p.data["kamers"]["kamer"] if d["naam"]=="buffetkamer")
    oud["in_plaats_van"]="buffetkamer"
    x,e=c["x_m"]
    a,b=c["y_m"]
    laag,top=c["plafond_m"]
    if schil is not None and schil.detail and "perronzijde" in schil.delen:
        m=p.perron["benedenzone"]["vleugel"]
        for as_ in deuren(p):
            treffers=[v for mat,v in schil.delen["perronzijde"] if mat=="glas" and len(v)==4 and
                      all(abs(abs(q.x-as_)-m["deur"]["half_m"])<.0001 and abs(q.y-glasvlak(p))<.0001 for q in v)
                      and abs(max(q.z for q in v)-m["latei_m"][0])<.0001]
            if len(treffers)!=1:
                raise ValueError(f"B3-02 verwacht één origineel deurpaar bij {as_}")
    vorige=B.v
    B.kies("buffetkamer")
    fijn=B.rijk and B.detail>1
    hout._vloer(B,x,e,a,b,p.z)
    B.doos("kalk",x,a,laag,e,b,top)
    _perron(B,p,c)
    _zijdeur(B,p,c,fijn)
    _scheidingen(B,p,c,fijn)
    for st,l,r in ((Stelsel((0,a,0),(0,1,0)),-e,-x),(Stelsel((0,b,0),(0,-1,0)),x,e),
                   (Stelsel((x,0,0),(1,0,0)),a+.086,b-.086),
                   (Stelsel((e,0,0),(-1,0,0)),-b+.086,-a-.086)):
        for h,k,d in ((.186,.153,.030),(.153,.09,.047),(.09,.048,.077),(.048,0,.086)):
            B.sdoos(st,"kalk",l,r,laag-h,laag-k,0,d)
    if c["meubels"]:
        _tafel(B,p.z,fijn,c["invulling"])
    B.v[:]=houtrichting(B.v)
    B.v=vorige
