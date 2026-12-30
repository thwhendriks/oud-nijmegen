"""B3-06. Twee draaibare bladen, hardstenen drempel en binnenzijde van de segmentboog.

Bestek 1034, bladen 2, 3, 5 en 7. De bestaande boogring blijft in hoekgevel.
De vorm van het poortje en de stand van de deuren zijn reconstructies.
"""
from math import cos, radians, sin
from .geo import Stelsel, boogpunten

IJZER, KOZIJN = "gietijzer", "kozijn"


def _hoek(graden):
    if not 0 <= graden <= 90:
        raise ValueError("B3-06 verwacht een deurstand tussen 0 en 90 graden")
    return radians(graden)


def _scharnier(B, x, y, z, r):
    # De onderste huls is vast, de bovenste draait om dezelfde verticale pen.
    n = 12 if B.detail > 1 and B.rijk else 6
    for a,b in ((-.061,-.001),(.001,.061)):
        B.paal(IJZER,x,y,z+a,z+b,r,n)
        B.schijf(IJZER,x,y,r,z+b,n)
        B.schijf(IJZER,x,y,r,z+a,n)
        B.v[-1][1].reverse()
    B.paal(IJZER,x,y,z-.001,z+.001,r*.72,n)


def poortje(B, x, y, einde, z, h, graden, hek):
    """Losse hypothese aan het noordeinde. Scharnier bij de hoekstijl, opening op de stoep."""
    hoek = _hoek(graden)
    a, b = sin(hoek), cos(hoek)
    spil = y+.072
    lengte = einde-.091-spil
    top = h["boven_m"]
    k = h["stijl_m"]/2
    B.doos(IJZER,x-k,einde-.050,z,x+k,einde,top)
    hek(B,(x,spil),(x+a*lengte,spil+b*lengte),z+.061,h)
    for hoogte in (z+.206,top-.182):
        _scharnier(B,x,spil,hoogte,.014)
        B.doos(IJZER,x-.011,y+k,hoogte-.049,x+.011,spil,hoogte-.011)
    st = Stelsel((x,spil,0),(b,-a,0))
    B.sdoos(st,IJZER,k,lengte-k,z+.061,z+.087,-.014,.014,rug=True)
    B.sdoos(st,IJZER,lengte-.116,lengte+.024,top-.286,top-.164,-.020,.020,rug=True)
    for s in (-1,1):
        p = st.p(lengte-.079,top-.216,s*.020)
        q = st.p(lengte-.079,top-.216,s*.049)
        B.staaf(IJZER,p,q,.012,8)
        B.staaf(IJZER,q,st.p(lengte-.139,top-.216,s*.049),.011,8)


def _boog(B, x, y, half, geboorte, pijl):
    """Sluit de rechthoekige uitsparing af tot de feitelijke segmentboog."""
    punten,_ = boogpunten(x,2*half,geboorte,pijl)
    top = geboorte+pijl
    st = Stelsel((0,y,0),(0,-1,0))
    # Diepte van het kozijn in de dag en dichte houten vulling boven het kalf.
    for q,p in zip(punten,punten[1:]):
        buiten = [p,q,(q[0],top),(p[0],top)]
        for d in (0,-.30):
            rand = [st.p(*v,d) for v in buiten]
            if abs(q[1]-top)<1.e-6:
                del rand[2]
            if abs(p[1]-top)<1.e-6:
                del rand[-1]
            B.vlak("baksteen",rand if not d else rand[::-1])
        B.vlak("baksteen",[st.p(*q),st.p(*p),st.p(*p,-.30),st.p(*q,-.30)])
        # De opening loopt vanaf geboorte tot de onderzijde van het segment.
        hoogte = [p,(p[0],geboorte), (q[0],geboorte),q]
        rand = [v for i,v in enumerate(hoogte) if not ((i==1 and p[1]<=geboorte+1.e-6)
                                                      or (i==2 and q[1]<=geboorte+1.e-6))]
        for d in (-.248,-.30):
            vlak = [st.p(*v,d) for v in rand]
            B.vlak(KOZIJN,vlak if d>-.30 else vlak[::-1])
        B.vlak(KOZIJN,[st.p(*p,-.248),st.p(*q,-.248),st.p(*q,-.30),st.p(*p,-.30)])
        if B.detail>1 and B.rijk:
            # Smalle binnenlijst langs de segmentboog, in dezelfde verdeling als de ring.
            onder = [(u,z-.016*(z-geboorte)/pijl) for u,z in (p,q)]
            lijst = [st.p(*v,-.246) for v in (onder[0],onder[1],q,p)]
            if abs(q[1]-geboorte)<1.e-6:
                del lijst[2]
            if abs(p[1]-geboorte)<1.e-6:
                del lijst[-1]
            B.vlak("deur",lijst)


def _blad(B, s, x, y, w, voet, kap, graden):
    """Hangzijde op x. Positieve stand draait beide sluitkanten naar het bordes."""
    hoek = _hoek(graden)
    st = Stelsel((x,y,0),(s*sin(hoek),-cos(hoek),0))
    fijn = B.detail>1 and B.rijk
    dik = .041
    l,r = .012,w-.003
    def strook(mat,a,b,z0,z1,d0,d1):
        B.sdoos(st,mat,-s*a,-s*b,z0,z1,d0,d1,rug=True)
    # Verticale delen met een vlakke achterzijde en wisselende breedte bij de sluitstijl.
    n = 5
    for i in range(n):
        a,b = (l+(r-l)*k/n for k in (i,i+1))
        naad = .002 if i and fijn else 0
        strook("deur",a+naad,b,voet,kap,-dik,0)
        if naad:
            strook(KOZIJN,a,a+naad,voet,kap,-dik,-.003)
    # De twee halve stolpnaalden bewegen met het blad.
    strook(KOZIJN,r-.039,r,voet,kap,0,.012)
    for h in (voet+.209,kap-.209):
        strook(IJZER,.008,.358,h+.008,h+.050,0,.006)
        strook(KOZIJN,l+.020,r-.017,h-.046,h+.064,-dik,-dik-.018)
        if fijn:
            for a in (.046,.218,.323):
                B.staaf(IJZER,st.p(-s*a,h+.029,.006),st.p(-s*a,h+.029,.012),.007,8)
    # Twee getrokken ijzeren beugels, één per blad aan de buitenzijde.
    u = -s*(r-.112)
    h = voet+.914
    for hoogte in (h-.074,h+.074):
        B.staaf(IJZER,st.p(u,hoogte,0),st.p(u,hoogte,.048),.011,8)
    B.staaf(IJZER,st.p(u,h-.074,.048),st.p(u,h+.074,.048),.011,8)
    if fijn:
        strook(IJZER,r-.147,r-.077,h-.118,h+.118,0,.004)
        for hoogte in (h-.102,h+.102):
            B.staaf(IJZER,st.p(u,hoogte,.004),st.p(u,hoogte,.009),.004,6)


def ingang(B, y, m, peil):
    """Dagkant vanaf de middenrisaliet tot y 1,318. Alle hoogten na peilcorrectie."""
    x = m["deur_x_m"]
    half = m["deur_breedte_m"]/2
    z = m["bordes_hoogte_m"]
    dorpel = z+m["dorpel_m"]
    geboorte = m["deur_geboorte_m"]+peil
    kalf = geboorte-.035
    _boog(B,x,y,half,geboorte,m["deur_boog_m"])
    B.doos("hardsteen",x-half,y,z,x+half,y+.30,dorpel)
    w = half-.070
    spil = y+.234
    for s,graden in zip((-1,1),m["deur_graden"],strict=True):
        u = x+s*half
        r = [(u,y,dorpel),(u,y+.30,dorpel),(u,y+.30,geboorte),(u,y,geboorte)]
        B.vlak("baksteen",r if s<0 else r[::-1])
        B.doos(KOZIJN,u,y+.248,dorpel,x+s*w,y+.30,kalf)
        B.doos(KOZIJN,x+s*w,y+.277,dorpel,x+s*(w-.019),y+.30,kalf)
        for h in (dorpel+.008+.209,kalf-.005-.209):
            _scharnier(B,x+s*w,spil,h,.012)
            B.doos(IJZER,x+s*w,spil,h-.051,x+s*(w+.049),spil+.014,h-.010)
        _blad(B,s,x+s*w,spil,w,dorpel+.008,kalf-.005,graden)
    B.doos(KOZIJN,x-half,y+.248,kalf,x+half,y+.30,geboorte)
