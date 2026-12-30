"""B8-02. De gang van de chef naar het noordelijke perronvak.

N3, november 1935. De twee zijruimten leveren elk hun eigen deuromlijsting,
blad en dorpel. Het dubbele blad van de chef blijft dicht. De buitenbladen,
het glas en de buitenste dorpel zijn onderdeel van de bestaande perrongevel.
"""
from .geo import Stelsel, houtrichting
from .garderobe import EIK, LICHT, DONKER, _wandhout


def plan(p):
    c=p.data["perrongang"]
    if c["aan"]:
        oud,=(d for d in p.data["kamers"]["kamer"] if
              d["naam"]=="gang naar het perron" and d["laag"]=="begane_grond")
        oud["in_plaats_van"]="perrongang"


def binnen(p,x,y,z):
    c=p.data["perrongang"]
    d=p.data["chef"]
    l,r=c["x_m"]
    e=.00003
    return (l-e<=x<=r+e and d["y_m"][1]+.16-e<=y<=p.perron["y_gevel_m"]-.37+e
            and p.z-.08-e<=z<=d["balklaag_m"][1]+e)


def vak(p,n):
    m=p.perron["benedenzone"]
    v=m["vleugel"]
    x=m["eerste_liseen_m"]+(n+.5)*m["vak_m"]
    glas=p.perron["y_gevel_m"]-m["muur_terug_m"]+v["kozijn_d_m"]-.070
    return x,glas,v


def _vloer(B,l,r,a,b,z,fijn):
    """Eén doorgaand dek met een verzonken rand. Steen en voegwerk als proef."""
    B.doos("voeg",l,a,z-.08,r,b,z-.004)
    # Het formaat volgt de breedte, zodat aan de zijkant geen smalle passtukken nodig zijn.
    n=10
    m=round((b-a)/(r-l)*n)
    for i in range(n):
        for j in range(m):
            x,u=(l+(r-l)*k/n for k in (i,i+1))
            y,v=(a+(b-a)*k/m for k in (j,j+1))
            rand=i in (0,n-1) or j in (0,m-1)
            mat=("voet" if (i+j)%2 else "dorpeltegel") if rand else "steen"
            if fijn:
                B.hex(mat,[(x+.001,y+.001,z-.004),(u-.001,y+.001,z-.004),
                           (u-.001,v-.001,z-.004),(x+.001,v-.001,z-.004)],
                          [(x+.002,y+.002,z),(u-.002,y+.002,z),
                           (u-.002,v-.002,z),(x+.002,v-.002,z)],rug=False)
            else:
                B.vlak(mat,[(x,y,z),(u,y,z),(u,v,z),(x,v,z)])


def omlijst(B,l,r,a,b,h):
    """Gepleisterde plafondlijst in verstek. Horizontale vlakken en schuine kwartronde kanten."""
    profiel=[(0,.176),(.025,.176),(.025,.153),(.040,.147),(.040,.121),
             (.043,.103),(.051,.090),(.069,.080),(.081,.078),(.081,.050),
             (.106,.046),(.106,0)]
    def hoek(d,v):
        return [(l+d,a+d,h-v),(l+d,b-d,h-v),(r-d,b-d,h-v),(r-d,a+d,h-v)]
    for c,d in zip(profiel,profiel[1:]):
        p,q=hoek(*c),hoek(*d)
        for i in range(4):
            B.vlak("gewelfkalk",[p[i-1],p[i],q[i],q[i-1]])


def _chef(B,p,c,h):
    d=p.data["chef"]
    z=p.z
    l,r=c["x_m"]
    a=c["y_m"][0]
    basis=d["y_m"][1]+.16
    u,v=d["dienstdeur_m"]
    st=Stelsel((0,a,0),(0,1,0))
    k=z+2.39
    for m,n in ((l,u),(v,r)):
        B.sdoos(st,"kalk",-n,-m,z,h,basis-a,0)
    B.sdoos(st,"kalk",-v,-u,k,h,basis-a,0)
    # Verdiep de nis aan de gangzijde. De bestaande stijlen, bladen en dorpel blijven behouden.
    B.sdoos(st,"steen",-v,-u,z-.015,z+.015,basis-a,0)
    for m,n in ((u,u+.09),(v-.09,v)):
        B.sdoos(st,EIK,-n,-m,z+.015,k,basis-a,0)
    B.sdoos(st,EIK,-v+.09,-u-.09,k-.09,k,basis-a,0)
    for m,n in ((u-.064,u+.033),(v-.033,v+.064)):
        B.sdoos(st,EIK,-n,-m,z+.015,k,0,.022)
        B.sdoos(st,LICHT,-n+.013,-m-.013,z+.015,k,.022,.030)
        B.sdoos(st,"steen",-n,-m,z,z+.015,0,.022)
    B.sdoos(st,EIK,-v-.064,-u+.064,k,k+.068,0,.030)
    B.sdoos(st,LICHT,-v-.082,-u+.082,k+.068,k+.093,0,.047)
    _wandhout(B,st,-u+.064,-l,z)
    _wandhout(B,st,-r,-v-.064,z)


def _zij(B,p,c,h):
    """Alleen het gangvlak. Achter de pleister komen wanden en kozijnen van de buren."""
    z=p.z
    a,b=c["y_m"]
    for s,x,opening in zip((1,-1),c["x_m"],("telegraaf_m","adjunct_m")):
        u,v=c[opening]
        st=Stelsel((x,0,0),(s,0,0))
        for m,n,k in ((a,u,z),(u,v,z+2.39),(v,b,z)):
            B.vlak("kalk", [st.p(s*y,t) for y,t in ((m,k),(n,k),(n,h),(m,h))][::s])
        for m,n in ((a+.045,u-.064),(v+.064,b-.045)):
            _wandhout(B,st,*sorted((s*m,s*n)),z)
        # Binnenhoeken worden per profiellaag tegen de kopwand gesloten.
        for mat,k,t,d in ((DONKER,0,.136,.032),(EIK,.136,.157,.037),
                          ("wandverf",.157,.993,.016),("wandverf",.993,1.039,.030)):
            for m,n in ((a+d,a+.045),(b-.045,b-d)):
                B.sdoos(st,mat,s*m,s*n,z+k,z+t,0,d)


def perronvak(B,p,n,l,r,y,h,open_deur):
    """Dagkant van één vleugelvak vanaf het glas naar binnen, inclusief rug bovenlicht."""
    x,g,v=vak(p,n)
    k,t=v["regels_m"]
    breed=v["half_m"]-.025
    u,w=x-breed,x+breed
    z=p.z
    if not l<u<w<r or g<=y:
        raise ValueError(f"Noordelijk perronvak {n} in de zijwand")
    st=Stelsel((0,y,0),(0,-1,0))
    for a,b in ((l,u),(w,r)):
        B.sdoos(st,"kalk",a,b,z,h,y-g,0)
    B.sdoos(st,"kalk",u,w,k[1],h,y-g,0)
    # De buitenste schuine dorpel eindigt exact op g. Een helling van 3 mm sluit hem aan.
    top=p.perron["perron_hoogte_m"]+p.perron["benedenzone"]["dorpel_m"]+.008
    B.hex("steen",[(u,y,z-.06),(w,y,z-.06),(w,g,z-.06),(u,g,z-.06)],
          [(u,y,z),(w,y,z),(w,g,top),(u,g,top)])
    a,b,c,d,e=v["stijlen_m"]
    rug=Stelsel((x,g,0),(0,-1,0))
    for s in (-1,1):
        for m,j,f in ((b,z,t[0]),(a,t[1],k[0])):
            B.sdoos(rug,LICHT,s*m,s*breed,j,f,.0001,.040)
        B.sdoos(rug,LICHT,s*(c-d/2),s*(c+d/2),t[1],k[0],.0001,.031)
        B.sdoos(rug,EIK,s*(c-e/2),s*(c+e/2),t[1],k[0],.031,.042)
    for m,j in (t,k):
        B.sdoos(rug,LICHT,-breed,breed,m,j,.0001,.040)
    B.sdoos(rug,EIK,-breed,breed,t[0]+.021,t[0]+.048,.040,.051)
    for m,j in ((-a,-c-d/2),(-c+d/2,c-d/2),(c+d/2,a)):
        for f,o,laag,hoog in ((m,m+.045,t[1],k[0]),(j-.045,j,t[1],k[0]),
                              (m+.045,j-.045,t[1],t[1]+.1),(m+.045,j-.045,k[0]-.05,k[0])):
            B.sdoos(rug,EIK,f,o,laag,hoog,.0001,.020)
    if not open_deur:
        # Binnenzijde van de dichte geveldeur. Geen tweede ruit en geen nieuwe bewegende bladen.
        from . import perrongevel
        q=v["deur"]
        regels=[[max(j,perrongevel.BLAD_ONDER),k] for j,k in q["regels_m"]]
        perrongevel._deur(B,rug,q,q["stijlen_m"],regels,perrongevel.DIK,q["top_m"],
                           diep=.0001,binnen=perrongevel.KOPER)
    return u,w


def lamp(B,x,y,h,fijn):
    """Losse proef naar de lamp van de garderobe, zonder lichtbron."""
    n=32 if fijn else 12
    profiel=[(.112,0),(.112,.021),(.096,.028),(.092,.044),(.058,.074),(.027,.085),
             (.027,.121),(.012,.121),(.012,1.48),(.037,1.48),(.037,1.512),
             (.041,1.538),(.079,1.574),(.102,1.59),(.102,1.608),(.116,1.615),(.116,1.634)]
    bol=[(.116,1.634),(.143,1.659),(.167,1.699),(.181,1.736),(.187,1.783),
         (.180,1.831),(.160,1.876),(.126,1.916),(.081,1.943),(.028,1.956)]
    for mat,rij in (("brons",profiel),("opaal",bol)):
        for (r,z),(s,t) in zip(rij,rij[1:]):
            B.ring(mat,x,y,s,h-t,r,h-z,n)
    B.schijf("opaal",x,y,bol[-1][0],h-bol[-1][1],n)
    B.v[-1][1].reverse()


def kamer(B,p):
    c=p.data["perrongang"]
    if not c["aan"]:
        return
    vorige=B.v
    B.kies("perrongang")
    l,r=c["x_m"]
    a,b=c["y_m"]
    h,top=p.data["chef"]["balklaag_m"]
    fijn=B.rijk and B.detail>1
    _vloer(B,l,r,a,b,p.z,fijn)
    B.doos("kalk",l,p.data["chef"]["y_m"][1]+.16,h,r,b,top)
    _chef(B,p,c,h)
    _zij(B,p,c,h)
    x,g,v=vak(p,3)
    open_deur=any(abs(t[0]-x)<.001 and any(t[1:]) for t in v["open"])
    u,w=perronvak(B,p,3,l,r,b,h,open_deur)
    st=Stelsel((0,b,0),(0,-1,0))
    _wandhout(B,st,l,u,p.z)
    _wandhout(B,st,w,r,p.z)
    omlijst(B,l,r,a,b,h)
    if c["lamp"]:
        lamp(B,(l+r)/2,(a+b)/2,h,fijn)
    B.v[:]=houtrichting(B.v)
    B.v=vorige
