"""Gesloten vak aan het hoofdperron. HUA 959-3219 en 3220, dienstgang.

Eén van beide afdekkingen werd in 1921 van gewapend beton. De plaats is
onbekend. Behoud hier de houten variant, zonder lift, kooideur of bediening.
"""
from .staal import Kader

STAAL,HARD="gietijzer","hardsteen"

def harten(p):
    # Eerste zeventien harten op blad 3219, behoud het laatste daarvan en nummer 18–24.
    return [p['eerste_m']+(p['overgang_m']-p['eerste_m'])*i/16 for i in range(16)]+[
            p['overgang_m']+p['veld_m']*i for i in range(p['aantal']-16)]

def liggers(t,K,p,x0,x1,y):
    h=harten(p)
    b=t.d['plafond']['balk_breed_m']/2
    f=t.d['plafond']['flens_m']
    assert abs(y-h[0]+b)<.00001
    u,v=h[0]+b,h[1]-b
    z=p['onder_m']
    def trog(a,d,n,x,X,eerste,stap):
        t.troggen(K,a,d,dict(p,eerste_m=eerste,veld_m=stap,aantal=n),x,X)
    trog(y,u,1,x0,x1,h[0],h[1]-h[0])
    # Laat het metselwerk in het eerste vak tegen elke raveelbalk eindigen.
    links=x0
    for x in p['raveel_x_m']:
        trog(u,v,0,links,x-b,h[0],h[1]-h[0])
        links=x+b
        K.doos(u,v,z,z+f,x-b,x+b,STAAL)
        K.doos(u,v,z+f,z+.120,x-.008,x+.008,STAAL)
        K.doos(u,v,z+.120,z+.120+f,x-b,x+b,STAAL)
        if t.fijn:
            for a,r in ((u,1),(v,-1)):
                for s in (-1,1):
                    K.doos(a,a+r*.010,z+f,z+.120,x+s*.008,x+s*.041,STAAL)
                    K.doos(a+r*.010,a+r*.067,z+f,z+.120,x+s*.008,x+s*.016,STAAL)
                for hoogte in (.040,.091):
                    K.stang((a+r*.039,z+hoogte,x-.022),(a+r*.039,z+hoogte,x+.022),.010,12,True,STAAL)
    trog(u,v,0,links,x1,h[0],h[1]-h[0])
    trog(v,h[16]-b,15,x0,x1,h[1],h[1]-h[0])
    trog(h[16]-b,p['y_m'][1],len(h)-16,x0,x1,h[16],p['veld_m'])

def dek(t,L,laag,x1):
    B=t.B
    (a,b),(l,r)=L['x_m'],L['y_m']
    z=t.lig.z(L['h_m'])
    hout="houtwerk" if t.web else "overpad"
    T=Kader(B,(0,0,z),(1,0,0),(0,1,0),(0,0,1),hout)
    # Steensponning met een omlopende stalen rand. De bovenkant van het luik blijft op z 0,58.
    diepte=laag-z
    for u,v in ((a,a+.05),(b-.05,b)):
        T.doos(u,v,l,r,diepte,.020,HARD)
    if b<x1:T.doos(b,x1,l,r,diepte,diepte+.055,HARD)
    a+=.05;b-=.05
    for u,v in ((l,l+.055),(r-.055,r)):
        T.doos(a,b,u,v,diepte,.020,HARD)
    l+=.055;r-=.055
    for y,s in ((l,1),(r,-1)):
        T.doos(a,b,y,y+s*.010,-.266,.000,STAAL)
        T.doos(a,b,y+s*.010,y+s*.089,-.266,-.251,STAAL)
        T.doos(a,b,y+s*.010,y+s*.024,-.060,0,STAAL)
    for x,s in ((a,1),(b,-1)):
        T.doos(x,x+s*.022,l+.024,r-.024,-.060,0,STAAL)
    a+=.022;b-=.022
    # Dwarsdragers tussen de beide hoeklijnen. Tien verhoogde lijfplaten en bouten.
    dragers=[a+.065+(b-a-.130)*i/9 for i in range(10)]
    for x in dragers:
        T.doos(x-.047,x+.047,l+.011,r-.011,-.251,-.238,STAAL)
        T.doos(x-.006,x+.006,l+.011,r-.011,-.238,-.074,STAAL)
        T.doos(x-.047,x+.047,l+.011,r-.011,-.074,-.060,STAAL)
        if t.fijn:
            for y in (l+.048,r-.048):
                for v in (x-.028,x+.028):
                    T.stang((v,y,-.273),(v,y,-.266),.010,8,True,STAAL)
    # Hout-op-hout. De 4 mm brede V-groef gaat slechts 2 mm diep.
    l+=.024;r-=.024
    n=max(1,round((r-l)/L['plank_m']))
    K=Kader(B,(0,0,z),(0,1,0),(0,0,1),(1,0,0))
    for j in range(n):
        y=l+(r-l)*j/n
        Y=l+(r-l)*(j+1)/n
        K.plaat([(y,-.060),(Y,-.060),(Y,-.002),(Y-.002,0),(y+.002,0),(y,-.002)],a,b,hout)
        if t.fijn:
            for x in dragers:
                for v in (y+.039,Y-.039):
                    T.stang((x,v,0),(x,v,.0008),.0075,10,True,STAAL)

def bouw(t,K,L,p,x0,x1,boven):
    liggers(t,K,p,x0,x1,L["y_m"][1])
    dek(t,L,t.lig.z(boven),x1)
