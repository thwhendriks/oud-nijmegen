"""C5-04. Losse inrichting voor I/II op het middenperron.

Het typeblad bepaalt de wandvelden in wachthuis.py. Tafels, stoelen, kranten
en lampen zijn afgeleid van andere stations. Ieder onderdeel kan afzonderlijk uit.
"""
from math import cos, sin, pi
from .staal import Kader

HOUT, RAND, LICHT = "deur", "eiken_donker", "eiken_licht_liggend"
PAPIER, METAAL = "lamp_room", "lamp_brons"


def _draai(B,x,y,z,profiel,mat,n):
    """Eén profiel in meters vanaf de vloer. Geen naden tussen de kragen."""
    rij = []
    for r,h in profiel:
        laag = [(x+r*cos(2*pi*j/n),y+r*sin(2*pi*j/n),z+h) for j in range(n)]
        if rij:
            for j in range(n):
                B.vlak(mat,[rij[j-1],rij[j],laag[j],laag[j-1]])
        else:
            B.vlak(mat,laag[::-1])
        rij=laag
    B.vlak(mat,rij)


def _blad(B,x,y,z,a,b,r,h,mat,fijn):
    """Blad met ronde hoeken, gefreesde hiel en smal lichtvangend randje."""
    n=6 if fijn else 2
    P=Kader(B,(x,y,z),(1,0,0),(0,1,0),(0,0,1))
    profiel=[(.010,h-.042),(.005,h-.041),(.002,h-.037),(0,h-.031),(0,h-.011),(.001,h-.005),(.004,h-.001),(.008,h)]
    if not fijn:
        profiel=[profiel[0],profiel[3],profiel[4],profiel[-1]]
    vorige=[]
    for i,hoog in profiel:
        rij=[(u+(r-i)*cos((k+j/n)*pi/2),v+(r-i)*sin((k+j/n)*pi/2),hoog)
             for k,(u,v) in enumerate(((a-r,b-r),(r-a,b-r),(r-a,r-b),(a-r,r-b))) for j in range(n+1)]
        if vorige:
            for j in range(len(rij)):
                P.vlak([vorige[j-1],vorige[j],rij[j],rij[j-1]],mat)
        else:
            P.vlak(rij[::-1],mat)
        vorige=rij
    P.vlak(vorige,mat)


def _stoel(B,x,y,z,s,fijn):
    """Twee staande rugregels, een lage dwarslat en een gebogen kap met een hol midden."""
    K=Kader(B,(x,y,z),(0,1,0),(0,0,1),(s,0,0))
    _blad(B,x,y,z,.218,.221,.042,.463,HOUT,fijn)
    for u in (-.175,.175):
        for d in (-.178,.178):
            K.doos(u-.017,u+.017,0,.421,d-.018,d+.018,HOUT)
        K.doos(u-.013,u+.013,.373,.421,-.160,.160,RAND)
        K.doos(u-.011,u+.011,.161,.182,-.160,.160,HOUT)
        K.gedraaid(u).strip((-.181,.459),(-.231,.878),.032,-.016,.016,HOUT,True)
    K.doos(-.158,.158,.361,.421,.157,.186,HOUT)
    K.doos(-.158,.158,.116,.137,-.187,-.168,HOUT)
    K.doos(-.159,.159,.593,.631,-.214,-.189,LICHT)
    if fijn:
        for i in (-1,1):
            K.stang((i*.175,.633,-.19),(i*.175,.633,-.181),.005,8,True,METAAL)
    n=16 if fijn else 6
    ring=[]
    for j in range(n+1):
        t=2*j/n-1
        u=.204*t
        h=.963-.039*t*t
        d=-.243+.020*t*t
        rand=[(u,.852,d),(u,.852,d+.028),(u,h-.007,d+.028),(u,h,d+.022),(u,h,d)]
        if ring:
            for i in range(len(ring)):
                K.vlak([ring[i-1],ring[i],rand[i],rand[i-1]],HOUT)
        else:
            K.vlak(rand[::-1],HOUT)
        ring=rand
    K.vlak(ring,HOUT)


def _tafel(B,x,y,z,b,fijn):
    a=.427
    _blad(B,x,y,z,a,b,.032,.784,HOUT,fijn)
    profiel=[(.023,0),(.026,.005),(.026,.026),(.022,.029),(.020,.110),(.022,.171),
             (.030,.218),(.034,.230),(.034,.243),(.029,.247),(.027,.266),(.034,.282),
             (.037,.294),(.038,.310),(.034,.332),(.027,.349),(.022,.399),(.022,.485),
             (.024,.528),(.032,.581),(.035,.595),(.035,.604),(.029,.611),(.029,.643)]
    grof=[profiel[i] for i in (0,2,4,7,10,13,16,19,23)]
    for s in (-1,1):
        for t in (-1,1):
            u,v=x+s*(a-.071),y+t*(b-.071)
            _draai(B,u,v,z,profiel if fijn else grof,HOUT,16 if fijn else 8)
            B.doos(HOUT,u-.033,v-.033,z+.643,u+.033,v+.033,z+.742)
        for h,H,w,mat in ((.643,.742,.025,HOUT),(.644,.658,.028,LICHT)):
            u=x+s*(a-.071)
            v=y+s*(b-.071)
            B.doos(mat,u-w/2,y-b+.104,z+h,u+w/2,y+b-.104,z+H)
            B.doos(mat,x-a+.104,v-w/2,z+h,x+a-.104,v+w/2,z+H)
        for t in ((-.47,.47) if b>.8 else (0,)):
            _stoel(B,x+s*.724,y+t,z,-s,fijn)


def _kranten(B,x,y,z,fijn):
    """Een losse leestafel met kranten op stokken. Geen opschriften afgeleid."""
    K=Kader(B,(x,y,z),(0,1,0),(0,0,1),(1,0,0))
    for u in (-.870,.870):
        K.doos(u-.021,u+.021,.784,1.138,-.027,.027,HOUT)
        K.doos(u-.032,u+.032,.784,.813,-.047,.047,RAND)
        _draai(B,x,y+u,z,[(.017,1.138),(.024,1.149),(.020,1.168),(.010,1.176)],METAAL,12 if fijn else 6)
    K.stang((-.89,1.096),(.89,1.096),.012,16 if fijn else 8,True,METAAL)
    for j,u in enumerate((-.625,-.212,.204,.620)):
        a,b=u-.176,u+.176
        lang=.246+(j%3)*.016
        n=8 if fijn else 4
        lijn=[(-.046,1.096-lang),(-.023,1.024)]
        lijn.extend((-.015*cos(i*pi/n),1.096+.015*sin(i*pi/n)) for i in range(n+1))
        lijn.extend([(.022,1.014),(.044+.005*j,1.109-lang)])
        for (c,h),(d,H) in zip(lijn,lijn[1:]):
            K.vlak([(a,h,c),(b,h,c),(b,H,d),(a,H,d)],PAPIER)
        if fijn:
            for s in (-1,1):
                K.stang((u+s*.186,1.105,-.017),(u+s*.186,1.105,.017),.004,8,True,METAAL)
    K.doos(-.401,-.09,.784,.791,.112,.341,PAPIER)
    K.doos(-.402,-.097,.791,.797,.117,.336,PAPIER)


def _lamp(B,x,y,z,fijn):
    n=36 if fijn else 12
    _draai(B,x,y,z,[(.016,4.027),(.046,4.061),(.085,4.100),(.086,4.12),(.068,4.137),(.068,4.170)],METAAL,n)
    B.paal(METAAL,x,y,z+2.982,z+4.027,.007,8)
    _draai(B,x,y,z,[(.084,2.894),(.081,2.914),(.053,2.941),(.036,2.976),(.014,2.982)],METAAL,n)
    _draai(B,x,y,z,[(.039,2.696),(.096,2.714),(.142,2.742),(.157,2.767),(.160,2.780),
                     (.190,2.786),(.197,2.793),(.197,2.804),(.174,2.811),(.132,2.834),(.076,2.894)],"lamp_opaal",n)


def inrichting(B,lig,g):
    """Alleen in wacht12. Tafels, kranten en lampen zijn geen aanwijzing voor een buffet."""
    fijn=not getattr(B,"web",False) and B.detail>1
    z=lig.z(1)
    as_ = sum(g["y_m"])/2
    if g.get("meubels",True):
        for x in (-29.45,-26.565):
            for y in (55.90,59.10):
                _tafel(B,x,y,z,.433,fijn)
        _tafel(B,-32.19,as_,z,1.011,fijn)
        if g.get("kranten",True):
            _kranten(B,-32.19,as_,z,fijn)
    if g.get("lampen",True):
        for x in (-31.84,-27.16):
            _lamp(B,x,as_,z,fijn)
