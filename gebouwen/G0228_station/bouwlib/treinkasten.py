"""B8-05. Smalle kastvakken en één doorlopende ruimte met twee openingen.

N3 bepaalt de plattegrond, snede P–R de hoogte en vier legplanken.
De beide laatste kasten verschijnen samen met de kamer van de treinsmid.
"""
from .geo import houtrichting
from . import garderobe as hout, muurkasten as kast
from .garderobe import EIK,LICHT,DONKER,BESLAG


def plan(p):
    c=p.data["treinkasten"]
    if not c["aan"]:return
    if not p.data["conducteurs"]["aan"]:c["aan"]=False
    assert len(c["fronten"])==len(c["graden"])==9
    for i,l,r,s in c["fronten"]:
        a,b=c["vakken_m"][i]
        assert a+.10<l<r<b-.10 and s in (-1,1)


def binnen(p,x,y,z):
    c=p.data["treinkasten"]
    d=p.data["conducteurs"]
    e=.00003
    return (d["x_m"][0]-e<=x<=c["vakken_m"][-1][1]+e and c["rug_m"][0]-e<=y<=d["y_m"][0]+.86+e
            and p.z-.08-e<=z<=d["balklaag_m"][1]+e)


def blad(z,fijn,l,r,s,graden):
    """Eiken kozijn met sponning en herbruikbaar paneelblad. Deurgat per vak gemeten."""
    w=kast.Werk(z,fijn)
    kast.deur(w,0,-r,-l,s,graden)
    return w.delen


def _deur(B,z,fijn,l,r,s,graden,front,neg):
    for groep,m,vlakken in blad(z,fijn,l,r,s,graden):
        for vlak in vlakken:B.vlak(m,[(-y,front+x-kast.FRONT,h) for x,y,h in vlak])
    h=z+kast.DAG
    k=h+kast.STIJL
    a,b=l+kast.STIJL,r-kast.STIJL
    for u,v in ((l,a),(b,r)):
        B.doos(LICHT,u,neg,z,v,front,h)
    B.doos(LICHT,l,neg,h,r,front,k)
    for x in (a,b-.016):
        B.doos("lijst",x,front-.091,z,x+.016,front-.049,h-.016)
    B.doos("lijst",a,front-.091,h-.016,b,front-.049,h)
    for x in (l-.054,r-.041):
        B.doos(EIK,x,front,z,x+.095,front+.029,z+.14)
        B.doos(LICHT,x,front,z+.14,x+.095,front+.022,k)
        if fijn:
            for v in (x+.009,x+.076):
                B.doos(EIK,v,front+.022,z+.14,v+.009,front+.028,k)
    B.doos(LICHT,l-.054,front,k,r+.054,front+.022,k+.083)
    B.doos(EIK,l-.064,front,k+.083,r+.064,front+.031,k+.100)
    if fijn:B.doos("lijst",l-.054,front+.022,k+.01,r+.054,front+.028,k+.019)


def _stelling(B,z,fijn,l,r,rug,hoogten):
    """Vier planken op regels. De brede ruimte houdt één doorlopende achterwand."""
    rand=rug+.817
    breed=r-l>2
    for h in hoogten:
        k=z+h
        for x in (l,r-.034):
            B.doos(EIK,x,rug,k-.068,x+.034,rand-.021,k-.025)
        B.doos(EIK,l+.034,rug,k-.068,r-.034,rug+.034,k-.025)
        # Legplanken langs de wand, ieder een eigen kop en nerf, beëindigd met een lat.
        for j in range(5):
            B.doos(LICHT,l+.002,rug+j*.16,k-.025,r-.002,rug+(j+1)*.16,k)
        B.doos(EIK,l+.002,rand-.017,k-.031,r-.002,rand,k+.001)
        for j in range(5 if breed else 1):
            x=l+(r-l)*(j+.5)/(5 if breed else 1)
            B.doos(BESLAG,x-.018,rug,k-.278,x+.018,rug+.018,k-.068)
            B.doos(BESLAG,x-.018,rug+.034,k-.039,x+.018,rand-.06,k-.025)
            B.hex("ijzer",*[[ (u,rug+.018,k-.271),(u,rand-.068,k-.039),
                               (u,rand-.123,k-.039),(u,rug+.018,k-.253)] for u in (x-.008,x+.008)])
            if fijn:
                w=kast.Werk(k,True)
                w.pen(rug+.018,-x,-.151,"staal")
                for _,m,vlakken in w.delen:
                    for vlak in vlakken:B.vlak(m,[(-v,u,h) for u,v,h in vlak])


def _groep(B,p,c,fijn,eerste,einde):
    z=p.z
    d=p.data["conducteurs"]
    top=d["kastkop_m"]
    front=d["y_m"][0]
    a,rug=c["rug_m"]
    neg=c["negge_m"]
    h,t=d["balklaag_m"]
    k=z+kast.DAG+kast.STIJL
    l=c["vakken_m"][eerste][0]
    r=c["vakken_m"][einde-1][1]
    B.doos("kalk",l,a,z,r,rug,t)
    B.doos("kalk",l,rug,h,r,front,t)
    B.doos(EIK,l,rug,top-.076,r,front,top)
    B.doos("kalk",l,neg,k,r,front,top-.076)
    B.doos(EIK,l,front,top-.076,r,front+.043,top-.042)
    B.doos(LICHT,l,front,top-.042,r,front+.064,top)
    hout._vloer(B,l,r,rug,front,z)
    begin=l
    for i in range(eerste,einde):
        u,v=c["vakken_m"][i]
        if begin<u:B.doos("kalk",begin,rug,z,u,neg,top-.076)
        if c["planken"]:_stelling(B,z,fijn,u,v,rug,c["plankhoogten_m"])
        begin=v
    def penant(u,v,m,n):
        B.doos("kalk",u,neg,z,v,front,k)
        for mat,w,dik,H in ((DONKER,0,.029,.120),(EIK,.120,.037,.153),
                           (LICHT,.153,.018,1.146),(EIK,1.146,.038,1.216)):
            B.doos(mat,m,front,z+w,n,front+dik,z+H)
    begin=lat=l
    for (i,u,v,s),hoek in zip(c["fronten"],c["graden"]):
        if not eerste<=i<einde:continue
        penant(begin,u,lat,u-.054)
        _deur(B,z,fijn,u,v,s,hoek,front,neg)
        begin=v
        lat=v+.054
    penant(begin,r,lat,r)


def kamer(B,p):
    c=p.data["treinkasten"]
    if not c["aan"]:return
    vorige=B.v
    B.kies("treinkasten")
    fijn=B.rijk and B.detail>1
    d=p.data["conducteurs"]
    _groep(B,p,c,fijn,0,6)
    B.doos("kalk",d["x_m"][1],c["rug_m"][0],p.z,d["scheiding_m"],d["y_m"][0],d["balklaag_m"][1])
    if p.data.get("werklieden",{}).get("aan",False):
        _groep(B,p,c,fijn,6,8)
    B.v[:]=houtrichting(B.v)
    B.v=vorige
