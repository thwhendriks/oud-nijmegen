"""B8-01. Telegraaf tegen de hal. De vaste zijopening volgt de revisie van 1935.

De drie bestaande deuren leveren elk hun glas. F45949 geeft de plaats van het
bord in 1895, geen latere inventaris. Afzonderlijke schakelaars voor de twee
toestellen, die op vergelijkingen met Opperdoes en Amersfoort berusten.
"""
from math import cos,sin,pi,radians
from . import chef, garderobe as hout, noorddienst as gang
from .geo import Stelsel, houtrichting
from .garderobe import EIK, LICHT, DONKER, BESLAG


def plan(p):
    if p.data["telegraaf"]["aan"]:
        oud,=(d for d in p.data["kamers"]["kamer"] if
              d["naam"]=="telegrafie" and d["laag"]=="begane_grond")
        oud["in_plaats_van"]="telegraaf"


def binnen(p,x,y,z):
    c=p.data["perrongang"]
    l,r=p.data["telegraaf"]["x_m"]
    e=.00003
    return (l-e<=x<=c["x_m"][0]+.034+e and 8.13-e<=y<=15.13+e
            and p.z-.08-e<=z<=p.data["chef"]["balklaag_m"][1]+e)


def blad(B,z,x,u,v,s,hoek,fijn):
    """Eén paneeldeur op drie paumelles. s wijst de kamer in. De kruk blijft van de doorgang af."""
    if not 0<=hoek<=90:
        raise ValueError("Stand van de dienstdeur buiten 0 tot 90 graden")
    a=radians(hoek)
    spil=Stelsel((x+s*.047,v-.080,0),(s*cos(a),sin(a),0))
    st=Stelsel(spil.p(0,0,-.045),spil.n)
    l,r=sorted((-s*.001,-s*(v-u-.158)))
    chef._blad(B,st,l,r,z+.019,z+2.297,-s,fijn)
    for h in (.28,1.10,2.035):
        B.sdoos(st,BESLAG,-s*.008,-s*.044,z+h-.042,z+h+.042,.042,.045,True)
        B.staaf(BESLAG,spil.p(0,z+h-.052),spil.p(0,z+h+.052),.007,12 if fijn else 6)


def zijdeur(B,p,x,g,u,v,a,b,hoek,fijn):
    """Eigen wand tot aan het gangvlak. Aan de gang blijft de pleister van B8-02 vrij."""
    z=p.z
    s=1 if x>g else -1
    k=z+2.39
    h=p.data["chef"]["balklaag_m"][1]
    # Verwijder het contactvlak op de pleister van de gang.
    for m,n,t in ((a,u,z),(v,b,z),(u,v,k)):
        merk=B.merk()
        B.doos("kalk",x,m,t,g,n,h)
        B.v[merk:]=[(mat,r) for mat,r in B.v[merk:] if not all(abs(q.x-g)<.00001 for q in r)]
    B.doos("steen",x,u,z-.015,g,v,z+.015)
    for m,n in ((u,u+.075),(v-.075,v)):
        B.doos(EIK,x,m,z+.015,g,n,k)
    B.doos(EIK,x,u+.075,k-.09,g,v-.075,k)
    for m,n in ((x,s),(g,-s)):
        for y,w in ((u-.064,u+.046),(v-.046,v+.064)):
            B.doos(EIK,m,y,z,m+n*.022,w,k)
            B.doos(LICHT,m+n*.022,y+.010,z+.155,m+n*.029,w-.010,k-.009)
            B.doos(DONKER,m+n*.022,y,z,m+n*.034,w,z+.155)
        B.doos(EIK,m,u-.064,k,m+n*.027,v+.064,k+.073)
        B.doos(LICHT,m,u-.079,k+.073,m+n*.034,v+.079,k+.092)
    for y,w in ((u+.075,u+.088),(v-.088,v-.075)):
        B.doos(EIK,x-s*.017,y,z+.015,x,w,k-.09)
    B.doos(EIK,x-s*.017,u+.088,k-.103,x,v-.088,k-.09)
    for h in (.28,1.10,2.035):
        B.doos(BESLAG,x+s*.029,v-.008,z+h-.048,x+s*.032,v+.040,z+h+.048)
        B.doos(BESLAG,x+s*.030,v-.080,z+h-.046,x+s*.047,v-.007,z+h-.041)
        B.doos(BESLAG,x+s*.030,v-.080,z+h+.041,x+s*.047,v-.007,z+h+.046)
    blad(B,z,x,u,v,s,hoek,fijn)


def _schil(B,p,c,fijn):
    d=p.data["perrongang"]
    l,r=c["x_m"]
    a,b=d["y_m"]
    z=p.z
    h,t=p.data["chef"]["balklaag_m"]
    u,v=d["telegraaf_m"]
    hout._vloer(B,l,r,a,b,z)
    B.doos("kalk",l,a,h,r,b,t)
    # De extra 13,2 mm aan de rug van B7-03 behoren blijvend tot de kasten.
    gangrand=d["x_m"][0]
    oud,=(q for q in p.data["kamers"]["kamer"] if q["naam"]=="telegrafie")
    for x,w,y in ((l,20.03,8.13),(20.03,21.48,oud["y_m"][0]),(21.48,gangrand,8.13)):
        B.doos("kalk",x,y,z,w,a,t)
    B.vlak("kalk",[(l,a,z),(l,b,z),(l,b,h),(l,a,h)])
    zijdeur(B,p,r,gangrand,u,v,a,b,c["graden"],fijn)
    # De eerste opening lijkt in N3 smaller. Behoud maat en indeling van de bestaande perronvakken.
    randen=[l,18.33,21.66,r]
    eind=l
    st=Stelsel((0,b,0),(0,-1,0))
    for i,(m,n) in enumerate(zip(randen,randen[1:])):
        x,_,vak=gang.vak(p,i)
        open_deur=any(abs(q[0]-x)<.001 and any(q[1:]) for q in vak["open"])
        p0,p1=gang.perronvak(B,p,i,m,n,b,h,open_deur)
        hout._wandhout(B,st,eind,p0,z)
        eind=p1
    hout._wandhout(B,st,eind,r,z)
    hout._wandhout(B,Stelsel((0,a,0),(0,1,0)),-r,-l,z)
    for x,sgn in ((l,1),(r,-1)):
        st=Stelsel((x,0,0),(sgn,0,0))
        for m,n in ([(a+.045,b-.045)] if x==l else [(a+.045,u-.064),(v+.064,b-.045)]):
            hout._wandhout(B,st,*sorted((sgn*m,sgn*n)),z)
        for mat,k,o,f in ((DONKER,0,.136,.032),(EIK,.136,.157,.037),
                          ("wandverf",.157,.993,.016),("wandverf",.993,1.039,.030)):
            for m,n in ((a+f,a+.045),(b-.045,b-f)):
                B.sdoos(st,mat,sgn*m,sgn*n,z+k,z+o,0,f)
    gang.omlijst(B,l,r,a,b,h)
    # Twee stippelparen met eindblokken op N3. Onderzijde en consoles zijn een vergelijking.
    for x in c["onderslagen_m"]:
        B.doos("gewelfkalk",x-.111,a+.106,h-.260,x+.111,b-.106,h)
        for y in (a+.105,b-.105):
            B.doos("kalk",x-.211,y-.105,h-.325,x+.211,y+.105,h-.260)
            B.doos("kalk",x-.176,y-.105,h-.394,x+.176,y+.105,h-.325)
            B.doos("kalk",x-.147,y-.086,h-.506,x+.147,y+.086,h-.394)
    if c["lampen"]:
        for x in (16.80,19.92,23.13):
            gang.lamp(B,x,11.86,h,fijn)


def tafel(B,x,y,z,lengte,fijn):
    """Eiken werkblad, open knieruimte en ondiepe schuif onder beide koppen."""
    a,b=y-lengte/2,y+lengte/2
    l,r=x-.412,x+.412
    hout._profiel(B,EIK,[hout._hoekig(l+i,r-i,a+i,b-i,z+t,.025)
                        for i,t in ((.010,.731),(0,.742),(0,.770),(.010,.780))])
    for m in (l+.076,r-.076):
        for n in (a+.080,b-.080):
            hout._profiel(B,EIK,[hout._hoekig(m-d,m+d,n-d,n+d,z+t,k)
                           for t,d,k in ((0,.034,.004),(.048,.034,.004),(.062,.030,.007),
                                         (.547,.038,.009),(.573,.038,.002),(.731,.038,.002))])
            B.doos("lijst",m-.041,n-.041,z+.047,m+.041,n+.041,z+.057)
        B.doos(EIK,m-.016,a+.118,z+.595,m+.016,b-.118,z+.731)
    for n in (a+.08,b-.08):
        for j,t in ((.172,.210),(.565,.731)):
            B.doos(EIK,l+.114,n-.018,z+j,r-.114,n+.018,z+t)
    for m,n in ((a+.124,a+.45),(b-.45,b-.124)):
        B.doos(DONKER,l+.084,m,z+.579,r-.06,n,z+.723)
        B.doos("lijst",r-.060,m,z+.578,r-.042,n,z+.724)
        if fijn:
            hout._lijst(B,Stelsel((r-.042,0,0),(1,0,0)),m+.013,n-.013,z+.59,z+.712,EIK,
                        [(0,0),(.011,.005),(.017,0)])
        for k in (-1,1):
            t=(m+n)/2+k*.048
            B.staaf("messing",(r-.042,t,z+.644),(r-.011,t,z+.644),.007,10)
        B.staaf(BESLAG,(r-.011,(m+n)/2-.056,z+.644),(r-.011,(m+n)/2+.056,z+.644),.007,10)
    chef._stoel(B,r+.558,y,z,-1,fijn)


def _haspel(B,x,y,z,fijn):
    """Opstaande lege velg met rol, as en papierstrook. Wielvorm uit vergelijking, maat onbekend."""
    n=48 if fijn else 20
    h=z+.314
    B.doos(DONKER,x-.047,y-.142,z,x+.051,y+.142,z+.030)
    B.doos("messing",x-.026,y-.096,z+.03,x+.026,y+.096,z+.045)
    B.doos(BESLAG,x-.011,y-.017,z+.045,x+.011,y+.017,h)
    B.staaf("messing",(x-.026,y,h),(x+.132,y,h),.018,n)
    for m in (x+.034,x+.097):
        # Ring in het yz-vlak met open tussenruimten.
        for i in range(n):
            t=i*2*pi/n
            u=(i+1)*2*pi/n
            def rand(d,k):
                return [(m+a,y+cos(k)*r,h+sin(k)*r) for a,r in
                        ((-.005,.181),(.005,.181),(.005,.192),(-.005,.192))][::d]
            p,q=rand(1,t),rand(1,u)
            for k in range(4):
                B.vlak("messing",[p[k-1],p[k],q[k],q[k-1]])
        for i in range(6):
            t=(i+.5)*pi/3
            B.staaf(BESLAG,(m,y,h),(m,y+.184*cos(t),h+.184*sin(t)),.006,8)
    B.staaf("papier",(x+.040,y,h),(x+.091,y,h),.121,n)
    for a,b in (((y-.121,h),(y-.121,z+.155)),((y-.121,z+.155),(y-.277,z+.124))):
        A=[(x+.045,a[0],a[1]),(x+.084,a[0],a[1]),(x+.084,b[0],b[1]),(x+.045,b[0],b[1])]
        B.hex("papier",A,[(u,v+.00045,w-.00045) for u,v,w in A])


def toestel(B,x,y,z,fijn):
    """Voorstel voor een schrijfwerk op houten sokkel, met een afzonderlijke seinsleutel."""
    n=24 if fijn else 10
    hout._profiel(B,EIK,[hout._hoekig(x-.178+i,x+.178-i,y-.203+i,y+.203-i,z+h,.015)
                         for h,i in ((0,.004),(.012,0),(.032,0),(.044,.014))])
    B.doos("messing",x-.139,y-.171,z+.044,x+.031,y+.154,z+.192)
    B.doos(BESLAG,x-.144,y-.176,z+.192,x+.035,y+.159,z+.200)
    for i in (-.123,-.047):
        B.staaf(BESLAG,(x+.031,y+i,z+.112),(x+.113,y+i,z+.112),.031,n)
        B.staaf("messing",(x+.113,y+i,z+.112),(x+.124,y+i,z+.112),.017,n)
    for i in (.086,.130):
        B.paal("messing",x+.069,y+i,z+.044,z+.127,.014,12)
        B.schijf("messing",x+.069,y+i,.014,z+.127,12)
    B.staaf("brons",(x+.069,y+.086,z+.118),(x+.069,y+.193,z+.118),.011,n)
    B.staaf("messing",(x+.059,y+.166,z+.120),(x+.106,y+.166,z+.120),.017,n)
    for dx in (-.102,.115):
        for dy in (-.167,.167):
            B.schijf("messing",x+dx,y+dy,.005,z+.045,12)
    _haspel(B,x+.013,y+.44,z,fijn)
    a=x+.414
    B.doos(EIK,a-.114,y-.062,z,a+.113,y+.062,z+.026)
    for dx in (-.065,.070):
        B.paal("messing",a+dx,y,z+.026,z+.044,.010,n)
        B.schijf("messing",a+dx,y,.010,z+.044,n)
    for j in (-.027,.027):
        B.doos("messing",a-.011,y+j-.005,z+.026,a+.011,y+j+.005,z+.074)
    B.staaf(BESLAG,(a,y-.041,z+.061),(a,y+.041,z+.061),.009,n)
    B.doos("messing",a-.079,y-.012,z+.053,a+.088,y+.012,z+.068)
    B.paal("inkt",a+.077,y,z+.068,z+.096,.024,n)
    B.schijf("inkt",a+.077,y,.024,z+.096,n)
    hout._buis(B,"inkt",[(a-.066,y,z+.030),(a-.175,y,z+.009),(x+.163,y+.123,z+.019),
                         (x+.139,y+.127,z+.072),(x+.077,y+.127,z+.072)],.003,8)


def telefoon(B,x,y,z,fijn):
    """Losse vergelijking met Opperdoes. Een slinger, twee bellen en een afneembare hoorn."""
    n=28 if fijn else 12
    B.doos(DONKER,x-.122,y-.145,z,x+.122,y+.145,z+.027)
    B.doos("lijst",x-.114,y-.134,z+.027,x+.114,y+.134,z+.202)
    B.doos(EIK,x-.119,y-.140,z+.202,x+.119,y+.140,z+.219)
    st=Stelsel((x+.114,y,z),(1,0,0))
    hout._lijst(B,st,-.113,.113,.044,.189,EIK,[(0,0),(.007,.005),(.024,.002)])
    for i in (-.068,.068):
        for h,k,r,t in ((.219,.228,.048,.048),(.228,.244,.048,.043),(.244,.258,.043,.028),
                        (.258,.263,.028,.012),(.263,.267,.012,.0)):
            B.ring("brons",x,y+i,r,z+h,t,z+k,n)
    B.staaf("messing",(x+.047,y-.134,z+.095),(x+.047,y-.186,z+.095),.012,n)
    B.staaf("messing",(x+.047,y-.186,z+.095),(x+.047,y-.186,z+.157),.008,n)
    B.staaf("inkt",(x+.047,y-.186,z+.157),(x+.047,y-.239,z+.157),.011,n)
    for i in (-.086,.086):
        B.staaf("messing",(x-.072,y+i,z+.219),(x-.072,y+i,z+.355),.009,n)
        for s in (-1,1):
            B.staaf("messing",(x-.072,y+i,z+.335),(x-.072+s*.034,y+i,z+.365),.006,n)
    B.staaf("inkt",(x-.072,y-.132,z+.361),(x-.072,y+.132,z+.361),.019,n)
    for i in (-.128,.128):
        for h,k,r,t in ((.29,.306,.045,.045),(.306,.343,.045,.023),(.343,.366,.023,.023),(.366,.388,.023,0)):
            B.ring("inkt",x-.072,y+i,r,z+h,t,z+k,n)
        B.schijf("brons",x-.072,y+i,.042,z+.290,n)
        B.v[-1][1].reverse()
    hout._buis(B,"inkt",[(x-.082,y+.14,z+.35),(x-.164,y+.18,z+.26),(x-.16,y+.14,z+.064),
                         (x-.119,y+.09,z+.12),(x-.11,y+.08,z+.12)],.004,8)


def vakken(B,x,y,z,fijn):
    """Laag rek voor berichten op de tweede tafel. Handgeschreven inhoud is onbekend."""
    B.doos(DONKER,x-.173,y-.305,z,x-.155,y+.305,z+.412)
    for i in range(4):
        t=y-.305+i*.198
        B.doos(EIK,x-.155,t,z,x+.158,t+.016,z+.412)
    for i in range(3):
        t=y-.289+i*.198
        for j in range(4):
            h=z+j*.104
            B.doos(LICHT,x-.155,t,h,x+.158,t+.182,h+.014)
            if (i+j)%3 and j<3:
                B.doos("papier",x-.142,t+.008,h+.014,x+.133,t+.173,h+.025+.005*j)
    B.doos("lijst",x-.179,y-.311,z+.412,x+.169,y+.311,z+.428)
    if fijn:
        B.doos("papier",x+.252,y-.450,z,x+.476,y-.17,z+.005)
        B.staaf(EIK,(x+.273,y-.145,z+.004),(x+.422,y-.097,z+.004),.004,10)


def inrichting(B,p,c,fijn):
    z=p.z
    tafel(B,18.16,11.92,z,2.78,fijn)
    tafel(B,21.65,12.12,z,1.98,fijn)
    vakken(B,21.48,12.60,z+.780,fijn)
    if c["telegraaftoestel"]:
        toestel(B,17.970,11.95,z+.780,fijn)
    if c["telefoon"]:
        telefoon(B,18.14,11.12,z+.780,fijn)


def kamer(B,p):
    c=p.data["telegraaf"]
    if not c["aan"]:
        return
    vorige=B.v
    B.kies("telegraaf")
    fijn=B.rijk and B.detail>1
    _schil(B,p,c,fijn)
    if c["meubels"]:
        inrichting(B,p,c,fijn)
    B.v[:]=houtrichting(B.v)
    B.v=vorige
