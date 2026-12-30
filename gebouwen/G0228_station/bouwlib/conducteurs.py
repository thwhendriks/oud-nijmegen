"""B8-04. Verblijf van de conducteurs. Deur van het perron in het eerste vak.

De betimmering volgt de snede P–R. De binnenwand ligt op N3 een vak verder
dan op HUA 959-3203. De postvleugel houdt de bestaande lengte van de schil.
"""
from math import sin,cos,pi
from .geo import Stelsel, houtrichting
from . import chef, garderobe as hout, noorddienst as gang
from .garderobe import EIK, LICHT, DONKER, BESLAG


def staaf(B,mat,a,b,r,n):
    i=B.merk()
    B.staaf(mat,a,b,r,n)
    kring=B.v[i:]
    B.vlak(mat,[p[0] for _,p in kring][::-1])
    B.vlak(mat,[p[3] for _,p in kring])


def plan(p):
    if p.data["conducteurs"]["aan"]:
        for naam in ("conducteurs","treinsmid"):
            oud,=(d for d in p.data["kamers"]["kamer"] if
                  d["naam"]==naam and d["laag"]=="begane_grond")
            oud["in_plaats_van"]="conducteurs"


def binnen(p,x,y,z):
    c=p.data["conducteurs"]
    e=.00003
    return (c["x_m"][0]-e<=x<=c["scheiding_m"]+e and c["y_m"][0]-e<=y<=15.13+e
            and p.z-.08-e<=z<=c["balklaag_m"][1]+e)


def panelen(B,st,a,b,z,hoogtes,fijn,haken=True):
    """Eiken schroten, plint, brede kapstokplank en schuine pennen op de hoge band."""
    laag,hoog=hoogtes
    if b-a<.08:
        return
    for m,h,k,d in ((DONKER,0,.120,.029),(EIK,.120,.153,.037),(LICHT,.153,laag-.034,.018),
                    (EIK,laag-.034,laag+.036,.038),("wandverf",laag+.036,hoog-.041,.022),
                    (EIK,hoog-.041,hoog,.032)):
        B.sdoos(st,m,a,b,z+h,z+k,0,d)
    n=max(1,round((b-a)/.148))
    for j in range(n):
        u=a+(j+.50)*(b-a)/n
        if fijn and j:
            v=a+j*(b-a)/n
            B.sdoos(st,DONKER,v-.002,v+.002,z+.153,z+laag-.034,.018,.020)
        if haken:
            h=z+laag+.068
            B.sdoos(st,BESLAG,u-.016,u+.016,h,h+.084,.022,.028)
            staaf(B,"brons",st.p(u,h+.015,.028),st.p(u,h+.143,.095),.011,12 if fijn else 5)
            if fijn:
                staaf(B,BESLAG,st.p(u,h+.133,.090),st.p(u,h+.150,.098),.016,12)
                staaf(B,"messing",st.p(u,h+.065,.028),st.p(u,h+.065,.032),.004,8)


def _schil(B,p,c,fijn):
    l,r=c["x_m"]
    e=c["scheiding_m"]
    a,b=c["y_m"]
    z=p.z
    h,t=c["balklaag_m"]
    hoogtes=c["betimmering_m"]
    hout._vloer(B,l,r,a,b,z)
    B.doos("kalk",l,a,h,r,b,t)
    # De buitenzijde staat vast op 44,33. Houd het volledige kozijn van het laatste vak vrij.
    # De laatste 45 cm van de binnenzijde verlopen schuin van 44,08 tot 44,30.
    k=b-.45
    einde=e-.03
    B.doos("kalk",r,a,z,e,k,t)
    B.hex("kalk",[(r,k,z),(e,k,z),(e,b,z),(einde,b,z)],[(r,k,t),(e,k,t),(e,b,t),(einde,b,t)])
    B.vlak("planken_1",[(r,k,z),(einde,b,z),(r,b,z)])
    B.vlak("kalk",[(r,b,h),(einde,b,h),(r,k,h)])
    B.vlak("kalk",[(r,k,t),(einde,b,t),(r,b,t)])
    # Een losse sluiting aan de achterzijde vervalt zodra de kastvakken B8-05 meedoen.
    if not p.data.get("treinkasten",{}).get("aan",False):
        B.vlak("kalk",[(r,a,z),(l,a,z),(l,a,c["kastkop_m"]),(r,a,c["kastkop_m"])])
    B.vlak("kalk",[(r,a,c["kastkop_m"]),(l,a,c["kastkop_m"]),(l,a,h),(r,a,h)])
    panelen(B,Stelsel((l,0,0),(1,0,0)),a+.04,b-.038,z,hoogtes,fijn)
    panelen(B,Stelsel((r,0,0),(-1,0,0)),-k,-a-.04,z,hoogtes,fijn,False)
    st=Stelsel((0,b,0),(0,-1,0))
    links=l
    for i,(m,n) in enumerate(((l,35.0),(35.0,38.333),(38.333,41.666),(41.666,einde)),5):
        x,_,vak=gang.vak(p,i)
        open_deur=any(abs(q[0]-x)<.001 and any(q[1:]) for q in vak["open"])
        u,v=gang.perronvak(B,p,i,m,n,b,h,open_deur)
        panelen(B,st,links,u,z,hoogtes,fijn,False)
        links=v
    # Twee lijsten plus een onderslag met console op de doorlopende stippelparen van N3.
    gang.omlijst(B,l,r,a,b,h)
    for x in c["onderslagen_m"]:
        B.doos("gewelfkalk",x-.116,a+.106,5.64,x+.116,b-.106,h)
        B.doos("kalk",x-.131,a+.106,5.60,x+.131,b-.106,5.64)
        for y,s in ((a,1),(b,-1)):
            B.doos("kalk",x-.154,y,5.55,x+.154,y+s*.42,5.60)
            B.doos("kalk",x-.132,y,5.25,x+.132,y+s*.117,5.55)
            staaf(B,"kalk",(x-.124,y+s*.256,5.407),(x+.124,y+s*.256,5.407),.143,24 if fijn else 10)
            for d in (-1,1):
                staaf(B,"steen",(x+d*.124,y+s*.256,5.407),(x+d*.131,y+s*.256,5.407),.088,24 if fijn else 10)
                staaf(B,"kalk",(x+d*.131,y+s*.256,5.407),(x+d*.135,y+s*.256,5.407),.064,24 if fijn else 10)
    if c["lampen"]:
        for x in (33.0,36.16,39.62,42.71):
            gang.lamp(B,x,12.42,h,fijn)


def tafel(B,z,fijn):
    """Vier stoelen per zijde van een tafel met drie jukken en doorlopende trekregel."""
    l,r=35.05,40.31
    a,b=11.66,12.64
    for x in (l+.31,(l+r)/2,r-.31):
        for y in (a+.105,b-.105):
            hout._profiel(B,EIK,[hout._hoekig(x-w,x+w,y-w,y+w,z+h,k) for h,w,k in
                          ((0,.051,.003),(.079,.051,.003),(.102,.042,.011),(.601,.042,.011),
                           (.629,.048,.002),(.730,.048,.002))])
        B.doos(EIK,x-.025,a+.147,z+.176,x+.025,b-.147,z+.248)
        B.doos(EIK,x-.039,a+.153,z+.615,x+.039,b-.153,z+.730)
        for y in (a+.106,b-.106):
            if fijn:
                staaf(B,DONKER,(x-.049,y,z+.665),(x+.049,y,z+.665),.012,10)
    for x,y in ((l+.36,(l+r)/2-.05),((l+r)/2+.05,r-.36)):
        B.doos(EIK,x-.025,(a+b)/2-.023,z+.183,y+.025,(a+b)/2+.023,z+.243)
        for m in (a+.106,b-.106):
            B.doos(EIK,x-.002,m-.018,z+.623,y+.002,m+.018,z+.730)
    for i in range(5):
        y=a+i*.196
        hout._profiel(B,LICHT,[hout._hoekig(l+k,r-k,y+k,y+.196-k,z+h,.004) for h,k in
                              ((.73,.001),(.77,.001),(.778,.004))])
    for i in range(4):
        for s in (-1,1):
            merk=B.merk()
            chef._stoel(B,0,0,z,1,fijn)
            x=l+(i+.5)*(r-l)/4
            y=(a+b)/2-s*.95
            for _,vlak in B.v[merk:]:
                for q in vlak:q.x,q.y=x-s*q.y,y+s*q.x


def kookplek(B,z,fijn):
    """Eén los toestel op een gedekte tafel. De aansluiting uit 1907 is niet gelokaliseerd."""
    l,r,a,b=43.13,43.89,11.46,12.72
    for x in (l+.061,r-.061):
        for y in (a+.061,b-.061):
            B.doos(EIK,x-.032,y-.032,z,x+.032,y+.032,z+.849)
        B.doos(EIK,x-.019,a+.093,z+.724,x+.019,b-.093,z+.849)
    for y in (a+.061,b-.061):
        B.doos(EIK,l+.093,y-.023,z+.724,r-.093,y+.023,z+.849)
    B.doos("steen",l,a,z+.849,r,b,z+.899)
    n=36 if fijn else 12
    x,y=43.53,12.10
    for i in (-1,1):
        for j in (-1,1):
            B.doos(BESLAG,x+i*.191-.011,y+j*.19-.011,z+.899,x+i*.191+.011,y+j*.19+.011,z+.979)
        B.doos("ijzer",x-.209,y+i*.198-.009,z+.952,x+.209,y+i*.198+.009,z+.979)
        B.doos("ijzer",x+i*.20-.009,y-.19,z+.952,x+i*.20+.009,y+.19,z+.979)
        B.doos("ijzer",x-.195,y+i*.073-.010,z+.933,x+.195,y+i*.073+.010,z+.952)
        for j in (-1,1):
            staaf(B,"ijzer",(x+i*.186,y+j*.186,z+.975),(x+i*.075,y+j*.075,z+.996),.011,n//2)
    B.paal(BESLAG,x,y,z+.952,z+.978,.100,n)
    B.ring("ijzer",x,y,.100,z+.978,.088,z+.987,n)
    B.ring("ijzer",x,y,.088,z+.987,.060,z+.987,n)
    B.ring("ijzer",x,y,.060,z+.987,.049,z+.957,n)
    B.schijf(BESLAG,x,y,.049,z+.957,n)
    staaf(B,"brons",(x,y,z+.958),(l+.039,y,z+.958),.013,n//2)
    staaf(B,"messing",(l+.039,y,z+.958),(l+.008,y,z+.958),.025,n)
    staaf(B,BESLAG,(l+.010,y-.046,z+.958),(l+.010,y+.046,z+.958),.009,n//2)


def kamer(B,p):
    c=p.data["conducteurs"]
    if not c["aan"]:
        return
    vorige=B.v
    B.kies("conducteurs")
    fijn=B.rijk and B.detail>1
    _schil(B,p,c,fijn)
    if c["tafel"]:tafel(B,p.z,fijn)
    if c["koken"]:kookplek(B,p.z,fijn)
    B.v[:]=houtrichting(B.v)
    B.v=vorige
