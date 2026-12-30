"""Nijmegen B1-08. Losse weegschaal en tafel op RAN F65730 uit 1895.

Maten en schakelaars in interieur.toml. Zichtbare hoofdvorm B, opstelling in
1935–1939 C. Verbindingen, achterzijde en metalen profielen zijn invulling C.
Geen merk, getallen of verondersteld binnenwerk van de weegschaal.
"""
from math import cos, sin, pi, hypot


def fijn(B):
    return B.detail >= 2 and B.rijk


def huid(B, lagen, materialen):
    """Opeenvolgende omtrekken, van de achter- naar de voorzijde."""
    B.vlak(materialen[0], lagen[0][::-1])
    for a, b, mat in zip(lagen, lagen[1:], materialen):
        for i in range(len(a)):
            B.vlak(mat, [a[i-1], a[i], b[i], b[i-1]])
    B.vlak(materialen[-1], lagen[-1])


def draai(B, as_, hart, profiel, n):
    """Draaiprofiel. Per ring afstand langs de as, straal en stof tot de volgende ring."""
    lagen = []
    for d, r, _ in profiel:
        laag = []
        for i in range(n):
            t = i*2*pi/n
            punt = list(hart)
            for k, v in enumerate((d, r*cos(t), r*sin(t))):
                punt[(as_+k)%3] += v
            laag.append(tuple(punt))
        lagen.append(laag)
    huid(B, lagen, [m for _, _, m in profiel])


def blok(B, mat, x0, x1, y0, y1, profiel, knip=.003):
    """Eiken of metalen blok met afgeschuinde hoeken. Per laag hoogte en insprong."""
    lagen = []
    for h, i in profiel:
        a, b, c, d = x0+i, x1-i, y0+i, y1-i
        k = min(knip, (b-a)*.35, (d-c)*.35)
        lagen.append([(a+k,c,h),(b-k,c,h),(b,c+k,h),(b,d-k,h),
                      (b-k,d,h),(a+k,d,h),(a,d-k,h),(a,c+k,h)])
    huid(B, lagen, [mat]*len(lagen))


def blad(B, x0, x1, y0, y1, z, dik):
    """Ronde neus met de twee zichtbare knikken van F65730."""
    lagen = [(0,.40),(.28,0),(.72,0),(1,.40)]
    if fijn(B):
        lagen = [(0,.40),(.06,.19),(.15,.06),(.28,0),(.72,0),(.85,.06),(.94,.19),(1,.40)]
    blok(B, "eiken", x0, x1, y0, y1, [(z-dik+h*dik,i*dik) for h,i in lagen], .040)


def plaat(B, mat, as_, voor, achter, punten):
    """Extrusie in x of y. Ook voor schoren met scheef afgezaagde uiteinden."""
    if sum(u*v1-u1*v for (u,v),(u1,v1) in zip(punten,punten[1:]+punten[:1])) < 0:
        punten = punten[::-1]
    def laag(d):
        return [(d,u,v) if as_==0 else (v,d,u) for u,v in punten]
    huid(B,[laag(voor),laag(achter)],[mat,mat])


def bout(B,x,y,z,r=.007):
    """Kop met sluitring aan de voorzijde, tegen het hout op y."""
    if fijn(B):
        draai(B,1,(x,y,z),[(-.006,.64*r,"staal"),(-.004,r,"staal"),
                            (-.002,r,"ijzer"),(-.002,1.35*r,"ijzer"),(0,1.35*r,"ijzer")],8)


def poot(B,x,y,z,h,stel):
    """Vierkante poot 45 mm. IJzeren stelvoet onder de weegbank, schoen onder de tafel."""
    a,b,c,d=x-.0225,x+.0225,y-.0225,y+.0225
    if stel:
        vorm=[(0,.021,"ijzer"),(.004,.021,"ijzer"),(.006,.009,"staal"),
              (.011,.009,"staal"),(.011,.016,"ijzer"),(.015,.016,"ijzer")]
        draai(B,2,(x,y,z),vorm,12 if fijn(B) else 6)
    else:
        blok(B,"ijzer",a,b,c,d,[(z,.002),(z+.004,0),(z+.015,0)])
    lagen=[(z+.015,0),(h,0)]
    if fijn(B):
        lagen=[(z+.015,0),(z+.099,0),(z+.11,.0015),(h-.109,.0015),(h-.098,0),(h,0)]
    blok(B,"eiken",a,b,c,d,lagen,.002)


def kruis(B,l,r,y,z):
    """Twee even brede planken op verschillende diepten. Afgezaagd tegen poten en regel."""
    # De fotolijnen lopen door tot in het hout van de stijlen. Beperk ze tot de dagmaat.
    x0,x1=l+.065,r+.010
    a,b=l+.060,r-.034
    for links,rechts,voor in ((.380,.110,y-.0445),(.045,.375,y-.0225)):
        helling=(rechts-links)/(x1-x0)
        t=.024*hypot(1,helling)
        def hoogte(x):
            return links+(x-x0)*helling
        rand=[(a,hoogte(a)-t),(b,hoogte(b)-t),(b,hoogte(b)+t),(a,hoogte(a)+t)]
        dag=[]
        for (u,v),(w,h) in zip(rand,rand[1:]+rand[:1]):
            if v<=.375:
                dag.append((u,v))
            if (v-.375)*(h-.375)<0:
                dag.append((u+(w-u)*(.375-v)/(h-v),.375))
        plaat(B,"eiken",1,voor,voor+.021,[(z+h,x) for x,h in dag])
    fractie=(.380-.045)/(.270+.330)
    x=x0+(x1-x0)*fractie
    h=z+.380-.270*fractie
    draai(B,1,(x,y,h),[(-.0455,.010,"ijzer"),(-.0445,.010,"ijzer"),
                         (-.0445,.004,"staal"),(-.0015,.004,"staal"),
                         (-.0015,.008,"ijzer"),(.002,.008,"ijzer")],8)
    bout(B,x,y-.0455,h,.007)


def weegschijf(B,x,y,z,r):
    """Bol front, terugliggende spiegel, opgezette rand en vrijliggende wijzer."""
    n=64 if fijn(B) else 24
    profiel=[(-.045,.96*r,"ijzer"),(-.03,r,"ijzer"),(.006,r,"messing"),
             (.012,r,"messing"),(.012,.93*r,"beslag"),(0,.93*r,"messing")]
    if fijn(B):
        profiel += [(.003,.90*r,"messing"),(.004,.87*r,"messing"),(.015,.74*r,"messing")]
    profiel += [(.024,.60*r,"messing"),(.042,.012,"messing")]
    draai(B,0,(x,y,z),profiel,n)
    # Het geprojecteerde draaipunt volgt de schuine wijzer op de foto.
    u0,v0=-.285*r,-.47*r
    u1,v1=-.195*r,-.09*r
    u2,v2=.015*r,.81*r
    midden=u1-(u2-u1)*v1/(v2-v1)
    draai(B,0,(x,y+midden,z),[(.034,.012,"ijzer"),(.042,.015,"beslag"),
                               (.048,.014,"beslag"),(.049,.011,"beslag")],16 if fijn(B) else 8)
    rand=[(u0-.011,v0),(u0+.011,v0),(u1+.011,v1),(u2+.003,v2),
          (u2,v2+.008),(u2-.003,v2),(u1-.011,v1)]
    plaat(B,"ijzer",0,x+.049,x+.055,[(y+u,z+v) for u,v in rand])
    draai(B,0,(x,y+midden,z),[(.055,.013,"beslag"),(.059,.013,"beslag"),
                               (.062,.009,"staal"),(.064,.006,"staal")],12 if fijn(B) else 8)
    draai(B,0,(x,y+u0,z+v0),[(.055,.018,"ijzer"),(.060,.018,"ijzer"),(.063,.014,"ijzer")],10)


def drager(B,x,y,z,plank,hoog,hart,r):
    """Steun op de plank, vrij van de kist. Smeedwerk en vork zijn een aanname."""
    n=20 if fijn(B) else 10
    kraag=hart-r-.075
    profiel=[(plank,.044,"ijzer"),(plank+.011,.044,"ijzer"),(plank+.023,.036,"ijzer"),
             (hoog,.036,"ijzer"),(hoog+.005,.042,"ijzer"),(hoog+.020,.042,"ijzer"),
             (hoog+.030,.034,"staal"),(kraag-.020,.034,"ijzer"),
             (kraag-.020,.046,"ijzer"),(kraag+.020,.046,"ijzer"),(kraag+.025,.039,"ijzer")]
    draai(B,2,(x,y,z),profiel,n)
    # Vork aan de rug van de kast van de schijf. Twee ronde aansluitstukken.
    for s in (-1,1):
        yz=[(.014,kraag-.009),(.043,kraag-.009),(.143,hart-.202),
            (.142,hart-.190),(.120,hart-.182),(.025,kraag+.039)]
        plaat(B,"ijzer",0,x-.044,x-.022,[(y+s*i,z+j) for i,j in yz])
        draai(B,0,(x,y+s*.124,z+hart-.202),[(-.051,.012,"beslag"),(-.044,.012,"ijzer"),
                                             (-.044,.009,"ijzer"),(-.015,.009,"ijzer")],10)
    # Twee beugels achter de kolom. De onderste staat op de plank.
    # Het midden van iedere regel zit vast aan een band om de kolom.
    for laag,top,a,b in ((.99,1.273,-.095,.284),(plank,1.018,-.075,.218)):
        c=.043
        t=.010
        yz=[(a-t,laag),(a-t,top-c),(a+c,top+t),(b-c,top+t),(b+t,top-c),(b+t,laag),
            (b-t,laag),(b-t,top-c-.008),(b-c-.008,top-t),(a+c+.008,top-t),
            (a+t,top-c-.008),(a+t,laag)]
        plaat(B,"ijzer",0,x-.058,x-.038,[(y+i,z+j) for i,j in yz])
        draai(B,2,(x,y,z+top),[(-.016,.036,"ijzer"),(-.012,.041,"ijzer"),
                                (.012,.041,"ijzer"),(.016,.036,"ijzer")],n)
    B.doos("ijzer",x-.058,y-.105,z+.973,x-.038,y+.294,z+.990)
    # Rechte stang, voet op de plank, bovenste bevestiging naast de kraag.
    draai(B,2,(x,y+.142,z),[(plank,.019,"ijzer"),(plank+.014,.019,"ijzer"),
                             (plank+.023,.011,"staal"),(kraag+.015,.011,"ijzer"),
                             (kraag+.015,.016,"ijzer"),(kraag+.026,.016,"ijzer")],10)
    B.doos("ijzer",x-.010,y+.041,z+kraag-.009,x+.010,y+.142,z+kraag+.009)
    if fijn(B):
        for h in (.99,1.273):
            for u in (-.035,.15):
                draai(B,0,(x,y+u,z+h),[(-.060,.006,"staal"),(-.034,.006,"staal")],8)


def weegschaal(B,p,m):
    """Weegbank op vier stelvoeten met een vrij opgelegde metalen weegvloer."""
    x=p.assen[1]+m["hoek_vanaf_zuil_m"][0]
    y=p.na+m["hoek_vanaf_zuil_m"][1]
    z=p.z
    breed,diep,hoog=m["vloer_m"]
    r,d=x+breed,y+diep
    plank=m["plank_m"]
    links,rechts=x+.0375,r-.0115
    voor,achter=y-.0225,d-.0425
    for u in (links,rechts):
        for v in (voor,achter):
            poot(B,u,v,z,z+plank-.035,True)
        B.doos("eiken",u-.019,y,z+plank-.106,u+.019,achter-.0225,z+plank-.035)
    for v in (voor,achter):
        B.doos("eiken",links+.0225,v-.0225,z+plank-.100,rechts-.0225,v+.0225,z+plank-.035)
    B.doos("lijst",x,y-.057,z+plank-.100,r+.009,y-.045,z+plank-.035)
    B.doos("eiken",x,y-.075,z+plank-.09,r+.009,y-.057,z+plank-.068)
    for u in (links,rechts):
        bout(B,u,y-.075,z+plank-.079,.006)
    kruis(B,x,r,y,z)
    # Aan de tafelzijde eindigt de plank 6 mm voor de poot.
    blad(B,x-m["plank_uit_m"][0],r+.027,y-m["plank_uit_m"][1],d,z+plank,.035)
    # Geprofileerde kist, vier oplegpunten en afzonderlijke stalen plaat.
    blok(B,"lijst",x,r-.004,y-.008,d,[(z+plank,0),(z+plank+.021,0),(z+plank+.030,.004)],.005)
    blok(B,"eiken",x+.006,r-.009,y,d-.005,[(z+plank+.030,0),(z+hoog-.047,0)],.005)
    blok(B,"lijst",x+.002,r-.005,y-.004,d,[(z+hoog-.047,.004),(z+hoog-.043,0),(z+hoog-.028,0)])
    for u in (x+.055,r-.055):
        for v in (y+.050,d-.050):
            draai(B,2,(u,v,z+hoog),[(-.028,.026,"ijzer"),(-.022,.026,"ijzer"),
                                     (-.022,.018,"staal"),(-.014,.018,"staal")],10 if fijn(B) else 6)
    blok(B,"staal",x-.006,r-.002,y-.006,d+.006,
         [(z+hoog-.014,.002),(z+hoog-.012,0),(z+hoog-.003,0),(z+hoog,.003)],.006)
    kx=p.assen[1]+m["kolom_vanaf_zuil_m"][0]
    ky=p.na+m["kolom_vanaf_zuil_m"][1]
    drager(B,kx,ky,z,plank,hoog,m["schijf_hart_m"],m["schijf_m"]/2)
    weegschijf(B,kx+.030,ky,z+m["schijf_hart_m"],m["schijf_m"]/2)


def bagagetafel(B,p,m,w):
    """Afzonderlijke eiken tafel. Achterzijde en voetverbindingen zijn invulling C."""
    x=p.assen[1]+w["hoek_vanaf_zuil_m"][0]+w["vloer_m"][0]
    y=p.na+w["hoek_vanaf_zuil_m"][1]
    z=p.z
    lengte,diepte,hoog=m["blad_m"]
    r,d=x+lengte,y+diepte
    uit=m["neus_m"]
    blad(B,x,r,y-uit,d+uit,z+hoog,.05)
    links,rechts=x+.0555,r-.0555
    voor,achter=y+.0275,d-.0225
    for v in (voor,achter):
        B.doos("eiken",x+.015,v-.0375,z+hoog-.10,r-.015,v+.0275,z+hoog-.05)
        if fijn(B):
            B.doos("lijst",x+.024,v-.043,z+hoog-.093,r-.024,v-.0375,z+hoog-.082)
        for u,s in ((x,1),(r,-1)):
            poot(B,u+s*.0555,v,z,z+hoog-.10,False)
            # Korte eiken voetregel tussen de stijl en de schoor.
            B.doos("eiken",u+s*.078,v-.0225,z+.025,u+s*.258,v+.0225,z+.068)
            B.doos("ijzer",u+s*.036,v-.0265,z+.030,u+s*.237,v-.0225,z+.052)
            for t in (.056,.208):
                bout(B,u+s*t,v-.0265,z+.041,.006)
            # Volle breedte 55 mm, afgezaagd op beide liggers.
            f=.330/(hoog-.130)
            t=.0275*hypot(1,f)
            dag=[]
            for h,k in ((.068,-1),(.068,1),(hoog-.1,1),(hoog-.1,-1)):
                dag.append((z+h,u+s*(.175+(h-.030)*f+k*t)))
            plaat(B,"eiken",1,v-.0175,v+.0045,dag)
            for h in (.091,hoog-.125):
                bout(B,u+s*(.175+(h-.030)*f),v-.0175,z+h,.007)
            bout(B,u+s*.0555,v-.043,z+hoog-.0875,.004)
    for u in (links,rechts):
        B.doos("eiken",u-.020,voor+.0275,z+hoog-.1,u+.020,achter-.0375,z+hoog-.05)
        B.doos("eiken",u-.017,voor+.0225,z+.050,u+.017,achter-.0225,z+.094)
