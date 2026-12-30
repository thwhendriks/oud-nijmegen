"""Z-02. Bovenbordes tussen K en Priv. op HUA 959-3208. Maten in modelmeters."""
from . import woningtrap as w
from ..geo import fijn
from .traptoren import _boog

OPTIES = dict(aan=True,graden=0,regel=True,plafond=True)
X,Y = w.AS
Z,P = w.BOVEN,w.P
UIT,VOOR,ACHTER = w.AANSLUITING,5.910,6.050
BINNEN,BUITEN,KOZIJN = .530,.660,.415
LAAG,HOOG = 7.205,10.245
DREMPEL = Z+.013
PLEISTER,EIK,HOUT = w.WAND,w.EIK,w.HOUT
BESLAG = "uurkoper"


def aan(m):
    return w.opties(m)["aan"] and m.get("woningbordes",{}).get("aan",True)


def daksnede(B,start,knip):
    """Alleen de steile voorste lei achter het bestaande achtkant.

    Het venster van de achtkant ligt voor de voet van de kap. Het dak sneed
    vanuit de vleugel door het trapgat. Blijf 0,25 m binnen de buitenhuid.
    """
    vlakken=[((X+a,Y+b,0),(a,b,0)) for a,b in
             ((1.38,0),(-1.38,0),(.98,-.98),(-.98,-.98))]
    vlakken.append(((0,0,HOOG+.045),(0,0,1)))
    kap=[(m,r) for m,r in B.v[start:] if m=="lei" and min(q.y for q in r)<Y and
         min(q.x for q in r)<X+1.38 and max(q.x for q in r)>X-1.38]
    if not kap:return
    rest=[(m,r) for m,r in B.v[start:] if not any(r is v for _,v in kap)]
    B.v[start:]=rest
    j=B.merk()
    B.v.extend(kap)
    knip(B,j,vlakken)


def lancet(B,m):
    """Dagkant tegen het ene echte raam van de achtkant. Geen tweede ruit."""
    x,y=X,w.omtrek()[0][1]
    k=m["venster"]
    b,h=k["breedte_m"]
    v=k["achtkant"]
    z0=v["dorpel_m"]
    z1=v["geboorte_m"]
    half=h/2
    glas=Y-m["straal_m"]+k["diep_m"]
    if B.detail<2:
        # Gelijk aan het vlakke venster in zuidtoren.lancet op deze afstand.
        half=b/2
        glas=Y-m["straal_m"]+k["sprong_m"]
        z0=v["onder_m"]
    a,d=x-half,x+half
    for u,t in ((x-.84,a),(d,x+.84)):
        w._wand(B,(u,y),(t,y),LAAG,HOOG)
    w._wand(B,(a,y),(d,y),LAAG,z0+P)
    B.vlak("natuursteen",[(a,glas,z0),(d,glas,z0),(d,y,z0),(a,y,z0)])
    for i,r in ((a,1),(d,-1)):
        B.vlak(PLEISTER,[(i,glas,z0),(i,y,z0),(i,y,z1),(i,glas,z1)][::r])
    rij=_boog(B,dict(b=half*2,zg=z1,pijl=k["boog_m"]*half*2/b))
    for (r,t),(l,s) in zip(rij,rij[1:]):
        B.vlak(PLEISTER,[(x+l,glas,s),(x+l,y,s),(x+r,y,t),(x+r,glas,t)])
        B.vlak(PLEISTER,[(x+r,y,t),(x+l,y,s),(x+l,y,HOOG-P),(x+r,y,HOOG-P)])
    for zo,zb,uit in ((-.072,-.046,.045),(-.046,-.036,.068),(-.036,0,.080)):
        w._blok(B,"natuursteen",a-.062,d+.062,y,y+uit,z0+P+zo,z0+P+zb)
    if B.detail>=2:
        for i in (a,d-.035):
            w._blok(B,"kozijn_licht",i,i+.035,glas,glas+.034,z0+P,z1+P)
        z=z0+k["roede_m"]
        while z<z1:
            w._blok(B,"kozijn_licht",a+.035,d-.035,glas,glas+.026,z+P-.016,z+P+.016)
            z+=k["roede_m"]


def schacht(B,m,plafond):
    om=w.omtrek()
    for i in (1,2,3,5,6,7):
        a,b=om[i],om[(i+1)%8]
        w._wand(B,a,b,LAAG,HOOG)
    # Einde van de rechte steek. De twee dagkanten sluiten exact aan op Z-01.
    z=Z+2.610
    w._wand(B,om[4],om[5],z,HOOG)
    for k in (-1,1):
        a,d=(X+k*.5,w.RECHT),(X+k*.5,UIT)
        w._wand(B,*( (a,d) if k>0 else (d,a) ),LAAG,z)
        a,d=(X+k*.5,UIT),(X+k*BINNEN,UIT)
        w._wand(B,*( (a,d) if k<0 else (d,a) ),Z,z)
    w._blok(B,PLEISTER,X-.50,X+.50,w.RECHT,UIT,z,z+.104)
    w._wand(B,(X-.53,UIT),(X+.53,UIT),z,HOOG)
    lancet(B,m)
    if plafond:
        w._schijf(B,PLEISTER,om,HOOG,HOOG+.08)
        for i,u in enumerate(om):
            a=om[i-1]
            for laag,hoog,d in ((HOOG-.123,HOOG-.095,.010),(HOOG-.095,HOOG-.047,.022),
                                (HOOG-.047,HOOG,.049)):
                links,rechts=[(X+(q[0]-X)*(1-d),Y+(q[1]-Y)*(1-d)) for q in (a,u)]
                w._schijf(B,PLEISTER,[a,u,rechts,links],laag,hoog)


def loopvloer(B):
    """Dertig millimeter vloerafwerking op de laag van het buffet."""
    # B3-01 eindigt op y 4,96 en x −46,71. Alleen de twee vrije opleggingen aanvullen.
    w._blok(B,PLEISTER,X-BUITEN,X+BUITEN,UIT,4.96,6.026,6.220)
    w._blok(B,PLEISTER,X-BUITEN,-46.71,4.96,ACHTER,6.026,6.220)
    x0=X-BINNEN
    n=7
    breedte=2*BINNEN/n
    w._blok(B,HOUT,x0,x0+2*BINNEN,UIT,VOOR,Z-.030,Z-.004)
    for i in range(n):
        a=x0+i*breedte
        w._blok(B,EIK,a+.0007,a+breedte-.0007,UIT,VOOR,Z-.004,Z)
    w._blok(B,"hardsteen",X-KOZIJN,X+KOZIJN,VOOR,ACHTER,Z-.030,DREMPEL)
    # De zichtbare houten pennen liggen in twee rijen op de vloer.
    if fijn(B):
        for i in range(n):
            for y in (UIT+.043,VOOR-.040):
                for f in (.18,.82):
                    B.paal(HOUT,x0+breedte*(i+f),y,Z-P-.004,Z-P+.0006,.0023,8)


def wanden(B,regel):
    from .. import muurkasten as hout
    top=DREMPEL+hout.DAG+hout.STIJL
    for k in (-1,1):
        def balk(mat,a,b,y,t,l,h):
            w._blok(B,mat,*sorted((X+k*a,X+k*b)),y,t,l,h)
        balk(PLEISTER,BINNEN,BUITEN,UIT,ACHTER,Z-.03,HOOG+.08)
        balk(PLEISTER,KOZIJN,BINNEN,VOOR,ACHTER,Z-.03,top)
        for a,b,d,mat in ((0,.12,.021,HOUT),(.12,.14,.030,EIK),(.14,.15,.016,HOUT),
                (.15,.970,.005,"vloerhout"),(.970,.985,.019,HOUT),(.985,1.005,.028,EIK),
                (HOOG-Z-.125,HOOG-Z-.105,.015,PLEISTER),(HOOG-Z-.105,HOOG-Z-.054,.030,PLEISTER),
                (HOOG-Z-.054,HOOG-Z,.075,PLEISTER)):
            balk(mat,BINNEN-d,BINNEN,UIT,VOOR,Z+a,Z+b)
    w._blok(B,PLEISTER,X-KOZIJN,X+KOZIJN,VOOR,ACHTER,top,HOOG+.08)
    w._blok(B,PLEISTER,X-BINNEN,X+BINNEN,UIT,VOOR,HOOG,HOOG+.08)
    if regel:
        # Eén handregel aan de zijde van de eindstijl, met ronde koppen en gebogen steunen.
        x=X+.433
        z=Z+.919-P
        a,b=w.RECHT+.065,VOOR-.139
        n=20 if fijn(B) else 8
        B.staaf(HOUT,(x,a,z),(x,b,z),.029,n)
        for y in (a,b):
            w._draai(B,x,y,z+P,[(-.032,.005),(-.023,.022),(-.01,.031),
                    (.01,.031),(.023,.022),(.032,.005)],HOUT,n)
        for y in (UIT+.06,(UIT+b)/2,b-.06):
            B.staaf(w.METAL,(X+.53,y,z-.084),(X+.507,y,z-.084),.036,n)
            B.staaf(w.METAL,(X+.510,y,z-.084),(x+.014,y,z-.084),.010,n)
            B.staaf(w.METAL,(x+.014,y,z-.084),(x,y,z-.056),.010,n)
            B.staaf(w.METAL,(x,y,z-.056),(x,y,z-.024),.010,n)


def deur(B,hoek):
    """Paneelblad van het Nijmeegse timmerwerk, met een kruk aan elke zijde. Draait het portaal in."""
    from .. import muurkasten as hout
    if not 0<=hoek<=90:raise ValueError("Stand van de deur naar het woningportaal")
    werk=hout.Werk(DREMPEL-P,fijn(B))
    werk.groep="kozijn"
    f=hout.FRONT
    l,r=-KOZIJN,KOZIJN
    a,b=l+hout.STIJL,r-hout.STIJL
    for p,q in ((l,a),(b,r)):
        werk.blok("eiken_licht",f+VOOR-ACHTER,f,p,q,0,hout.DAG)
    werk.blok("eiken_licht",f+VOOR-ACHTER,f,l,r,hout.DAG,hout.DAG+hout.STIJL)
    for y in (a,b-.015):
        werk.blok("eiken_donker",f-.085,f-.048,y,y+.015,0,hout.DAG-.015)
    werk.blok("eiken_donker",f-.085,f-.048,a,b,hout.DAG-.015,hout.DAG)
    for kant in (-1,1):
        basis=f if kant>0 else f+VOOR-ACHTER
        def profiel(mat,x,d,y,u,v,t):
            werk.blok(mat,*sorted((basis+kant*x,basis+kant*d)),y,u,v,t)
        for y in (l-.054,r-.041):
            profiel("eiken_licht",0,.022,y,y+.095,0,hout.DAG+hout.STIJL)
            profiel("eiken_donker",0,.022,y,y+.095,Z-DREMPEL,0)
            for i in (.009,.077):
                profiel("eiken_donker",.022,.028,y+i,y+i+.009,.135,hout.DAG+hout.STIJL)
        h=hout.DAG+hout.STIJL
        profiel("eiken_licht",0,.022,l-.054,r+.054,h,h+.083)
        profiel("eiken_donker",0,.031,l-.064,r+.064,h+.083,h+.10)
    hout.deur(werk,0,l,r,1,hoek)
    werk.asdeur=(a,1,hout.cos(hout.radians(hoek)),hout.sin(hout.radians(hoek)))
    werk.groep="blad0"
    k=b-a-.056
    werk.blok("beslag",-.049,-.046,k-.020,k+.020,.953,1.129)
    werk.draai("beslag",0,(0,k,1.076),[(-.101,.012),(-.088,.010),(-.053,.011),(-.049,.017)])
    werk.draai("beslag",1,(-.094,k,1.076),[(-.118,.008),(-.108,.011),(-.092,.008),(0,.011)])
    kleuren={"eiken_licht":EIK,"eiken_donker":HOUT,"beslag":BESLAG,"ijzer":w.METAL,
             "wandverf":"kozijn_licht","lijst":HOUT}
    groepen={}
    for naam,mat,vlakken in werk.delen:
        for vlak in vlakken:
            # +x van de lokale kast is +y in de wereld, zodat het blad naar het portaal opent.
            B.vlak(kleuren[mat],[(X-u,ACHTER+x-f,z) for x,u,z in vlak])
            groepen.setdefault(naam,[]).append(B.v[-1])
    return groepen


def kamer(B,m):
    if not aan(m) or B.detail<1:return
    instelling={**OPTIES,**m.get("woningbordes",{})}
    schacht(B,m,instelling["plafond"])
    loopvloer(B)
    wanden(B,instelling["regel"])
    deur(B,instelling["graden"])
