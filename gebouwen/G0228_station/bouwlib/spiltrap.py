"""B3-04. Kleine spil tussen buffet en kelder III. De kant van de zaal blijft dicht."""
from math import acos, cos, sin, pi, radians, atan2, hypot

IJZER, EIK, STEEN = "gietijzer", "eiken", "hardsteen"


def gat(p):
    k=p.data["kelder_iii"]
    s=k["spiltrap"]
    return k["aan"] and s["aan"] and s["uitsparing"]


def _snede(p):
    """Eén veelhoek voor planken, naden, de zware vloer en de kring langs het gat."""
    s=p.data["kelder_iii"]["spiltrap"]
    x,y=s["as_m"]
    r=s["straal_m"]
    dx,dy,boog=p.data["buffet"]["noordwand"]["rond_m"]
    # Inclusief de pijl van een koorde op het lichte niveau, ruim 4 mm.
    if hypot(x-p.wr-dx,y-p.wv-dy)+r >= boog-.012:
        raise ValueError("Het trapgat valt buiten de gesloten wand van III")
    hoek=acos((x-p.wr)/r)
    return [(x-r*cos(i*hoek/42),r*sin(i*hoek/42)) for i in range(43)]


def _stukken(p,x0,x1,a,b):
    s=p.data["kelder_iii"]["spiltrap"]
    x,y=s["as_m"]
    links=x-s["straal_m"]
    if x0<links:
        e=min(x1,links)
        yield [(x0,a),(e,a),(e,b),(x0,b)]
    if x1<=links:
        return
    knopen=_snede(p)
    for (u,m),(v,n) in zip(knopen,knopen[1:]):
        l,r=max(x0,u),min(x1,v)
        if r-l < .000001:
            continue
        dl=m+(l-u)*(n-m)/(v-u)
        dr=m+(r-u)*(n-m)/(v-u)
        yield [(l,a),(r,a),(r,y-dr),(l,y-dl)]
        yield [(l,y+dl),(r,y+dr),(r,b),(l,b)]


def plank(B,p,mat,x,e,a,b,z):
    if not gat(p):
        B.vlak(mat,[(x,a,z),(e,a,z),(e,b,z),(x,b,z)])
        return
    for vlak in _stukken(p,x,e,a,b):
        B.vlak(mat,[(*u,z) for u in vlak])


def ondervloer(B,p):
    k=p.data["kelder_iii"]
    x,e,a,b=k["grenzen_m"]
    z,h=k["peilen_m"][1],p.wz
    for vlak in _stukken(p,x,e,a,b):
        B.vlak("baksteen",[(*u,h) for u in vlak])
        B.vlak("baksteen",[(*u,z) for u in vlak[::-1]])
    y=k["spiltrap"]["as_m"][1]
    rand=_snede(p)
    omtrek=[(x,a),(e,a),*((u,y-d) for u,d in reversed(rand)),*((u,y+d) for u,d in rand[1:]),(e,b),(x,b)]
    for i,v in enumerate(omtrek):
        u=omtrek[i-1]
        B.vlak("baksteen",[(*u,z),(*v,z),(*v,h),(*u,h)])


def _schacht(B,p,fijn):
    """De binnenkant volgt de ring onder III. Het aansluitende vlak aan III is van B3-05."""
    k=p.data["kelder_iii"]
    v=k["buffetvoet"]
    x,y,_=k["ring_m"]
    z,dek=k["peilen_m"]
    r=v["binnen_m"]
    hoek=acos((p.wr-x)/r)
    n=42 if fijn else 22
    def punt(u):
        return x+r*cos(u),y+r*sin(u)
    # Het deel naast de keldervloer. De koorde bij x = -48,05 blijft een aansluiting.
    q=[punt(-hoek+2*i*hoek/n) for i in range(n+1)]
    B.vlak(STEEN,[(*u,z) for u in q])
    B.vlak(STEEN,[(*u,z-.23) for u in reversed(q)])
    for a,b in zip(q,q[1:]):
        B.vlak(STEEN,[(*a,z-.23),(*b,z-.23),(*b,z),(*a,z)])
    # Tegen de dagkanten van de optionele meetsector van B3-08.
    l,h=map(radians,v["sector_graden"])
    for a,b in ((0,l),(h,2*pi)) if v["aan"] and v["uitstap"] else ((-hoek,2*pi-hoek),):
        m=max(1,round(n*(b-a)/(2*hoek)))
        for j in range(m):
            u,w=[punt(a+(b-a)*t/m) for t in (j,j+1)]
            B.vlak("baksteen",[(*w,z),(*u,z),(*u,dek),(*w,dek)])


def _hout(B,rand,z,d):
    B.vlak(EIK,[(*u,z) for u in rand])
    B.vlak(EIK,[(*u,z-d) for u in reversed(rand)])
    for i,v in enumerate(rand):
        u=rand[i-1]
        B.vlak("eiken_donker",[(*u,z-d),(*v,z-d),(*v,z),(*u,z)])


def bouw(B,p):
    k=p.data["kelder_iii"]
    s=k["spiltrap"]
    if not (k["aan"] and s["aan"]):
        return
    fijn=B.rijk and B.detail>1
    n=16 if fijn else 8
    _schacht(B,p,fijn)
    x,y=s["as_m"]
    z=k["peilen_m"][0]
    h=p.z
    r,b,d=s["trede_m"]
    aantal=s["optreden"]
    a0=radians(s["begin_graden"])
    stap=radians(s["stap_graden"])
    optrede=(h-z)/aantal
    if not (0<r<b and b+hypot(x-k["ring_m"][0],y-k["ring_m"][1])<k["buffetvoet"]["binnen_m"]
            and 0<d<optrede and 0<a0<.32 and .25<stap<.55 and 14<=aantal<=24):
        raise ValueError("Controleer spil en treden binnen de ring")
    def punt(t,R,H=None):
        q=(x+R*cos(t),y+R*sin(t))
        return q if H is None else (*q,H)
    # Gietijzeren spil met hulzen en een greep boven het bordes.
    profiel=[(z,.111),(z+.050,.111),(z+.083,.073),(z+.105,r),(h+.798,r),
             (h+.833,.039),(h+.855,.062),(h+.891,.062),(h+.918,.027)]
    for (u,ra),(w,rb) in zip(profiel,profiel[1:]):
        B.paal(IJZER,x,y,u,w,ra,n,r1=rb)
    B.schijf(IJZER,x,y,.027,h+.918,n)
    for i in range(1,aantal):
        laag=h-i*optrede
        l=a0-stap*i
        u=l+stap
        midden=(l+u)/2
        nboog=6 if fijn else 3
        rand=[punt(l,.063)]+[punt(l+stap*j/nboog,b) for j in range(nboog+1)]+[punt(u,.063)]
        _hout(B,rand,laag,d)
        B.paal(IJZER,x,y,laag-d-.029,laag-d,.069,n,r1=.084)
        B.ring(IJZER,x,y,.084,laag-d,r,laag-d,n)
        B.ring(IJZER,x,y,r,laag-d-.029,.069,laag-d-.029,n)
        B.staaf(IJZER,punt(midden,.060,laag-d-.030),punt(midden,b-.065,laag-d-.012),.016,6 if fijn else 4)
        if fijn:
            B.staaf("brons",punt(l+.028,.27,laag+.001),punt(l+.012,b-.034,laag+.001),.003,6)
    # Het bordes eindigt tegen het bestaande, gesloten retour van de werkvloer.
    grens=-46.71
    einde=atan2(6.202-y,grens-x)
    rand=[punt(a0,.063),(grens,y+(grens-x)*sin(a0)/cos(a0)),(grens,6.202),punt(einde,.063)]
    _hout(B,rand,h,.080)
    rail=[]
    for i in range(6):
        u,v=punt(einde,.075+i*.25)
        B.paal(IJZER,u,v,h,h+.864,.014,8 if fijn else 5)
        rail.append((u,v,h+.864))
        if fijn:
            B.paal("brons",u,v,h,h+.046,.024,8,r1=.018)
    B.staaf(EIK,rail[0],rail[-1],.031,10 if fijn else 6)
    B.staaf(IJZER,(*rail[0][:2],h+.304),(*rail[-1][:2],h+.304),.011,6)
