"""C5-05. Afwerking van het wachtverblijf op het eiland naar de doorsneden AB en CD.

Alle hoogten vanaf bovenkant spoor. De lichte stroken en donkere afdekking zijn
kleurkeuzen. De losse banken zijn een afzonderlijk uit te zetten interpretatie.
"""
from math import cos, sin, pi
from .staal import Kader
from . import voorruimte

KALK, BLEEK, DONKER = "houtwerk_licht", "kozijn_licht", "kozijn"
EIK, IJZER, STEEN, MESSING = "deur", "gietijzer", "hardsteen", "lamp_beslag"
PLAFOND = 5.17


def vloer(lig, g):
    """Eindig op dezelfde lijn als het keperverband. De dorpel dekt de naad af."""
    x,y = (sum(g[s])/2 for s in ("x_m","y_m"))
    (l,r,a,b), = [q for q in lig.p["middenperron"]["gat_m"] if q[0]<x<q[1] and q[2]<y<q[3]]
    if any(not .13 < abs(u-v) < .31 for u,v in zip((l,r,a,b),(*g["x_m"],*g["y_m"]))):
        raise ValueError("Controleer gat en binnenvloer van het wachthuis samen")
    return [(l,a),(r,a),(r,b),(l,b)]


def kopdeur(K,g,l,r,top):
    """Glas en dubbele krukken draaien naar binnen. De twee standen zijn onafhankelijk."""
    links,rechts = g.get("standen",(0,0))
    if not all(0<=hoek<=90 for hoek in (links,rechts)):
        raise ValueError("Deurstelsel van het wachthuis buiten 0 tot 90 graden")
    d = Kader(K.B,K.p(0,0,-.206),K.a,K.b,K.c)
    midden = (l+r)/2
    voorruimte.blad(d,l,midden,1.008,top,links,1,True)
    voorruimte.blad(d,midden,r,1.008,top,rechts,-1,True)
    # Verdikte hardstenen dorpel met licht aflopende voorrand boven de perronvloer.
    P = K.gedraaid(l)
    P.plaat([(-.310,.981),(-.310,1.008),(-.023,1.008),(0,1.002),(0,.981)],0,r-l,STEEN)
    for a in (l-.054,r+.003):
        K.doos(a,a+.051,1,top,-.211,-.19,DONKER)
    K.doos(l-.054,r+.054,top,top+.052,-.211,-.19,DONKER)


def _omlijsting(K,om,profiel,kleur,wand=False):
    """Vier gedeelde verstekken van 45 graden. De achterzijde ligt op hout of pleisterwerk."""
    tekens=((1,1),(-1,1),(-1,-1),(1,-1))
    ringen=[[(x+sx*u,y+sy*u,d) for u,d in profiel]
            for (x,y),(sx,sy) in zip(om,tekens)]
    for p,q in zip(ringen,ringen[1:]+ringen[:1]):
        for i in range(len(profiel)-1):
            vlak=[p[i],q[i],q[i+1],p[i+1]]
            # Wand naar de kamer, plafondlijst naar beneden en naar binnen.
            K.vlak(vlak if wand else vlak[::-1],kleur)


def _kader(K,a,b,laag,hoog,d,kleur,maat):
    """Rondgaand profiel met verstek. Maat is de totale zichtbare breedte."""
    om = [(a,laag),(b,laag),(b,hoog),(a,hoog)]
    if getattr(K.B,"web",False):
        rand = [(0,d),(.22*maat,d+.011),(maat,d+.011),(maat,d)]
    else:
        rand = [(0,d),(.12*maat,d+.009),(.25*maat,d+.009),(.32*maat,d+.014),
                (.52*maat,d+.018),(.67*maat,d+.015),(.73*maat,d+.009),(maat,d+.004),(maat,d)]
    _omlijsting(K,om,rand,kleur,wand=True)


def _paneel(K,a,b):
    # AB en CD laten per raam twee lage vulpanelen zien.
    K.doos(a,b,1.30,1.82,0,.026,EIK)
    _kader(K,a+.046,b-.046,1.358,1.762,.026,BLEEK,.041)
    K.doos(a+.094,b-.094,1.405,1.715,.026,.030,BLEEK)


def _wandvak(K,a,b):
    """Penant tussen dagkanten. Smalle stroken, dekregel en hoog veld."""
    if b-a<.08:
        return
    K.vel([(a,1),(b,1),(b,PLAFOND),(a,PLAFOND)],0,KALK)
    K.doos(a,b,1.30,2.0,0,.019,BLEEK)
    n = max(2,round((b-a)/.124))
    for i in range(1,n):
        u = a+(b-a)*i/n
        if getattr(K.B,"web",False):
            K.vel([(u-.006,1.30),(u+.006,1.30),(u+.006,2.0),(u-.006,2.0)],.020,DONKER)
        else:
            K.band([(u,1.30),(u,2.0)],[(-.011,.019),(-.005,.023),(0,.025),(.005,.023),(.011,.019)],EIK)
    K.doos(a,b,2.0,2.21,0,.025,EIK)
    K.doos(a,b,2.012,2.046,.025,.037,BLEEK)
    K.doos(a,b,2.21,2.26,0,.036,EIK)
    K.doos(a,b,2.26,2.30,0,.049,DONKER)
    if b-a>.36:
        _kader(K,a+.117,b-.117,2.43,4.73,0,DONKER,.036)
        if not getattr(K.B,"web",False):
            _kader(K,a+.176,b-.176,2.489,4.671,0,BLEEK,.014)


def binnenwand(K,a,b,diepte,gaten,regel,n):
    """Trek de bestaande bogen en neggen door tot de binnenzijde van de hoeklisenen."""
    w = Kader(K.B,K.p(0,0,-diepte),K.a,K.b,-K.c)
    pos = a
    for hart,breed,onder,h,r in sorted(gaten):
        l,t = hart-breed/2,hart+breed/2
        _wandvak(w,pos,l)
        deur = onder<1
        boog = [(hart+r*cos(j*pi/n),h+r*sin(j*pi/n)) for j in range(n+1)]
        for (u,v),(x,y) in zip(boog,boog[1:]):
            w.vel([(x,y),(u,v),(u,PLAFOND),(x,PLAFOND)],0,KALK)
        om = [(t,max(1,onder)),*boog,(l,max(1,onder))]
        for p,q in zip(om,om[1:]):
            w.vlak([(*p,regel-diepte),(*q,regel-diepte),(*q,0),(*p,0)],BLEEK)
        # Binnenzijde van de kozijnboog. De ronding blijft concentrisch met de gevel.
        w.band(om,[(0,0),(-.014,.016),(-.048,.016),(-.058,0)],EIK)
        if not deur:
            w.vel([(l,1),(t,1),(t,onder),(l,onder)],0,KALK)
            _paneel(w,l,hart)
            _paneel(w,hart,t)
            w.doos(l,t,1.830,1.85,.110-diepte,0,STEEN)
            w.doos(l-.052,t+.052,1.82,1.85,0,.066,EIK)
            w.doos(l-.054,t+.054,1.85,1.866,.008,.072,BLEEK)
        pos = t
    _wandvak(w,pos,b)
    # Eén plint per aaneengesloten deel, inclusief de stukken onder de vensters.
    rand = [a+.036,*(h+s*u/2 for h,u,onder,_,_ in gaten if onder<1 for s in (-1,1)),b-.036]
    for l,t in zip(rand[::2],rand[1::2]):
        w.doos(l,t,1,1.26,0,.031,EIK)
        w.doos(l,t,1.26,1.30,0,.036,DONKER)


def _bank(K,l,r):
    """Losse houten bank op drie gietijzeren schragen. Vorm en aantal zijn onzeker."""
    fijn = not getattr(K.B,"web",False)
    for u in (l+.14,(l+r)/2,r-.14):
        # Dwarsprofiel met twee sleden, ronde armleuning aan de uiteinden.
        P = K.gedraaid(u)
        for t,s in ((.17,-1),(.48,1)):
            P.plaat([(t+s*.052-.033,1.023),(t+s*.052+.033,1.023),
                     (t+.024,1.392),(t-.024,1.392)],-.020,.020,IJZER)
            P.doos(t+s*.052-.046,t+s*.052+.046,1,1.023,-.031,.031,IJZER)
        P.doos(.124,.537,1.392,1.419,-.027,.027,IJZER)
        P.strip((.136,1.416),(.076,1.922),.036,-.018,.018,IJZER,True)
        P.strip((.308,1.394),(.151,1.22),.023,-.011,.011,IJZER,True)
        P.strip((.308,1.394),(.503,1.22),.023,-.011,.011,IJZER,True)
        if u!=(l+r)/2:
            P.stang((.502,1.457),(.502,1.656),.015,10,True,IJZER)
            P.doos(.117,.535,1.656,1.69,-.032,.032,EIK)
    for j in range(5):
        d = .139+j*.080
        K.doos(l,r,1.419,1.457,d,d+.073,EIK)
        if fijn:
            for u in (l+.14,(l+r)/2,r-.14):
                K.stang((u,1.457,d+.035),(u,1.459,d+.035),.006,8,True,MESSING)
    for j in range(4):
        h = 1.530+j*.10
        a = .136-.060*(h-1.416)/.506+.018
        P = K.gedraaid(l)
        P.plaat([(a,h),(a+.027,h),(a+.017,h+.087),(a-.010,h+.087)],0,r-l,EIK)
    K.stang((l+.14,1.265,.498),(r-.14,1.265,.498),.016,10,True,IJZER)


def zaal(B,lig,g,br):
    x,t = g["x_m"]
    y,u = g["y_m"]
    a,b,c,d = x+br,t-br,y+br,u-br
    p = Kader(B,(0,0,lig.peil),(1,0,0),(0,1,0),(0,0,1))
    om = [(a,c),(b,c),(b,d),(a,d)]
    p.vel(om,PLAFOND,KALK,keer=True)
    # Het plafond blijft onder het bestaande dak. AB geeft de aanzet van de lijst.
    _omlijsting(p,om,[(.003,4.90),(.030,4.90),(.037,4.928),(.049,4.937),(.052,4.954),
               (.057,4.985),(.094,5.035),(.154,5.080),(.164,5.117),(.189,5.117),(.199,PLAFOND)],BLEEK)
    _omlijsting(p,om,[(0,4.883),(.013,4.883),(.013,4.90),(.003,4.90)],EIK)
    for x0,y0 in ((a,c),(a,d-.036),(b-.036,c),(b-.036,d-.036)):
        p.doos(x0,x0+.036,y0,y0+.036,1,1.30,EIK)
    if g.get("banken",True):
        for land,richting in ((c,1),(d,-1)):
            K = Kader(B,(0,land,lig.peil),(1,0,0),(0,0,1),(0,richting,0))
            for hart,_ in g["lang"]:
                _bank(K,hart-1.058,hart+1.058)
