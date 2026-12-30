"""B8-06. Arbeiders en treinsmid. Geen aanwijzing voor een smidse in deze kamer."""
from .geo import Stelsel, houtrichting
from . import garderobe as hout, noorddienst as gang, conducteurs
from .garderobe import EIK,LICHT,DONKER


def plan(p):
    c=p.data["werklieden"]
    if not c["aan"]:return
    assert p.data["conducteurs"]["aan"] and p.data["treinkasten"]["aan"]
    oud,=(d for d in p.data["kamers"]["kamer"] if
          d["naam"]=="sorteerlokaal" and d["laag"]=="begane_grond")
    oud["hoek_werklieden"]=c["post_m"]


def hoek(B,begin,x,y):
    """Laat aan de oude post alleen vlakken buiten de nieuwe hoek over.

    Stukken die de snede niet raken blijven integraal staan. Een vlak dat
    beide assen kruist wordt eerst langs de achterwand van de kast gesplitst.
    """
    vlakken=B.v[begin:]
    del B.v[begin:]
    for m,pts in vlakken:
        if min(q.x for q in pts)>=x or max(q.y for q in pts)<=y:
            B.v.append((m,pts))
            continue
        if min(q.y for q in pts)<y:
            i=B.merk()
            B.v.append((m,pts))
            B.knip(i,(0,y,0),(0,1,0))
        if max(q.x for q in pts)>x:
            i=B.merk()
            B.v.append((m,pts))
            B.knip(i,(0,y,0),(0,-1,0))
            B.knip(i,(x,0,0),(-1,0,0))


def binnen(p,x,y,z):
    c=p.data["werklieden"]
    e=.00003
    return (c["x_m"][0]-e<=x<=c["post_m"][0]+e and c["post_m"][1]-e<=y<=15.13+e
            and p.z-.08-e<=z<=c["balklaag_m"][1]+e)


def _wand(B,p,c,fijn):
    l,r=c["x_m"]
    e,laag=c["post_m"]
    a,b=c["y_m"]
    h,t=c["balklaag_m"]
    z=p.z
    hout._vloer(B,l,r,a,b,z)
    B.doos("kalk",l,a,h,r,b,t)
    # De kastkop en de brede rug van de twee laatste vakken zijn onderdeel van B8-05.
    k=p.data["conducteurs"]["kastkop_m"]
    B.vlak("kalk",[(r,a,k),(l,a,k),(l,a,h),(r,a,h)])
    # Laat het bestaande deurkozijn vrij. De wand loopt de laatste 45 cm iets terug.
    eind=r+.13
    u=b-.45
    B.doos("kalk",r,laag,z,e,u,t)
    B.hex("kalk",[(r,u,z),(e,u,z),(e,b,z),(eind,b,z)],[(r,u,t),(e,u,t),(e,b,t),(eind,b,t)])
    B.doos("kalk",eind,b,z,e,15.13,t)
    B.vlak("planken_1",[(r,u,z),(eind,b,z),(r,b,z)])
    B.vlak("kalk",[(r,b,h),(eind,b,h),(r,u,h)])
    B.vlak("kalk",[(r,u,t),(eind,b,t),(r,b,t)])
    x,_,v=gang.vak(p,9)
    open_deur=any(abs(q[0]-x)<.001 and any(q[1:]) for q in v["open"])
    m,n=gang.perronvak(B,p,9,l,eind,b,h,open_deur)
    hoogtes=p.data["conducteurs"]["betimmering_m"]
    wand=conducteurs.panelen
    wand(B,Stelsel((l,0,0),(1,0,0)),a+.04,b-.038,z,hoogtes,fijn,False)
    wand(B,Stelsel((r,0,0),(-1,0,0)),-u,-a-.04,z,hoogtes,fijn,False)
    wand(B,Stelsel((0,b,0),(0,-1,0)),l,m,z,hoogtes,fijn,False)
    gang.omlijst(B,l,r,a,b,h)
    if c["lamp"]:gang.lamp(B,46.00,12.27,h,fijn)


def _tafel(B,z,fijn):
    """Losse tafel met een getoogd schot en twee lage krukken aan de koppen."""
    l,r,a,b=44.65,45.54,11.67,13.33
    for i in range(5):
        x=l+i*(r-l)/5
        hout._profiel(B,LICHT,[hout._hoekig(x+d,x+(r-l)/5-d,a+d,b-d,z+k,.005)
                                for d,k in ((.001,.736),(.001,.772),(.005,.777))])
    for y in (a+.165,b-.165):
        for x in (l+.106,r-.106):
            hout._profiel(B,EIK,[hout._hoekig(x-w,x+w,y-w,y+w,z+h,d)
                            for w,h,d in ((.044,0,.005),(.044,.075,.005),(.039,.101,.012),
                                          (.039,.583,.012),(.044,.611,.005),(.044,.736,.005))])
        B.doos(EIK,l+.145,y-.024,z+.147,r-.145,y+.024,z+.213)
        for i in range(12):
            x=l+.15+(r-l-.30)*i/12
            w=x+(r-l-.30)/12
            def onder(v):
                return z+.576+.056*(1-((v-(l+r)/2)/((r-l)/2-.15))**2)
            B.hex(EIK,*[[(v,y-.021,onder(v)),(v,y+.021,onder(v)),
                         (v,y+.021,z+.736),(v,y-.021,z+.736)] for v in (x,w)])
        if fijn:
            for x in (l+.106,r-.106):
                conducteurs.staaf(B,DONKER,(x,y-.046,z+.66),(x,y+.046,z+.66),.010,12)
    B.doos(EIK,45.07,a+.189,z+.152,45.12,b-.189,z+.208)
    for x in (l+.106,r-.106):
        B.doos(EIK,x-.021,a+.209,z+.625,x+.021,b-.209,z+.736)
    for y in (11.26,13.74):
        x=(l+r)/2
        for s in (-1,1):
            for d in (-1,1):
                u,v=x+s*.159,y+d*.126
                B.doos(EIK,u-.026,v-.026,z,u+.026,v+.026,z+.416)
            B.doos(EIK,x-.133,y+s*.126-.018,z+.295,x+.133,y+s*.126+.018,z+.416)
            B.doos(EIK,x+s*.159-.017,y-.100,z+.146,x+s*.159+.017,y+.100,z+.201)
            B.doos(EIK,x+s*.159-.017,y-.100,z+.352,x+s*.159+.017,y+.100,z+.416)
        hout._profiel(B,LICHT,[hout._hoekig(x-.246+d,x+.246-d,y-.186+d,y+.186-d,z+k,.028)
                               for d,k in ((0,.416),(0,.445),(.005,.450))])


def kamer(B,p):
    c=p.data["werklieden"]
    if not c["aan"]:return
    vorige=B.v
    B.kies("werklieden")
    fijn=B.rijk and B.detail>1
    _wand(B,p,c,fijn)
    if c["tafel"]:_tafel(B,p.z,fijn)
    B.v[:]=houtrichting(B.v)
    B.v=vorige
