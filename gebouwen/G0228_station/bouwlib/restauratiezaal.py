"""B4-01. Restauratie tussen buffet en wachtkamer. De kast en de neveningang blijven van B3."""
from math import sin,cos,pi,radians
from .geo import Stelsel,houtrichting
from . import chef, garderobe as hout, wachtzaal as zaal

EIK,LICHT,DONKER=hout.EIK,hout.LICHT,hout.DONKER


def binnen(p,x,y,z):
    c=p.data["restauratiezaal"]
    return (-41.1001<=x<=-30.9099 and 2.2595<=y<=15.1301 and
            p.z-.0801<=z<=c["plafond_m"][1]+.0001)


def _blad(B,x,e,a,b,z,mat,fijn):
    """Afgeronde hoeken en een kleine kraal langs de overstekende rand."""
    def rand(i,h):
        n=6 if fijn else 2
        r=.082
        return [(u+(r-i)*cos(t*pi/2+j*pi/(2*n)),v+(r-i)*sin(t*pi/2+j*pi/(2*n)),z+h)
                for t,(u,v) in enumerate(((e-r,b-r),(x+r,b-r),(x+r,a+r),(e-r,a+r)))
                for j in range(n+1)]
    profiel=((.022,-.067),(.012,-.052),(.012,-.048),(.004,-.043),(0,-.036),(0,-.009),(.007,0))
    hout._profiel(B,mat,[rand(i,h) for i,h in profiel])


def _toog(B,p,c,fijn):
    x,e,a,b=c["toog_m"]
    z=p.z
    _blad(B,x,e,a,b,z+1.0,"kap",fijn)
    # Het voorvlak loopt aan de zaalkant door over de twee einden.
    st=Stelsel((e-.056,0,0),(1,0,0))
    voor=a+.068
    achter=b-.068
    links=x+.056
    rechts=e-.056
    B.doos(DONKER,links,voor,z,rechts,achter,z+.933)
    for s,l,r,n in ((st,voor,achter,9),
                    (Stelsel((0,voor,0),(0,-1,0)),links,rechts,1),
                    (Stelsel((0,achter,0),(0,1,0)),-rechts,-links,1)):
        for h,k,d in ((0,.102,.018),(.102,.132,.029),(.132,.172,.037),(.172,.809,.014),
                      (.809,.840,.030),(.840,.871,.035),(.871,.933,.028)):
            B.sdoos(s,"lijst" if h in (.132,.840) else EIK,l,r,z+h,z+k,0,d)
        for i in range(n):
            u,v=l+i*(r-l)/n,l+(i+1)*(r-l)/n
            zaal._paneel(B,s,u+.051,v-.051,z+.222,z+.761,.014,fijn)
            for hoek in (u+.005,v-.038):
                B.sdoos(s,LICHT,hoek,hoek+.033,z+.172,z+.809,.014,.028)
                if fijn:
                    B.sdoos(s,DONKER,hoek+.012,hoek+.021,z+.197,z+.784,.028,.030)
    # Negen laden aan de kant van de bediening.
    rug=Stelsel((links,0,0),(-1,0,0))
    for i in range(9):
        u,v=-achter+i*(achter-voor)/9,-achter+(i+1)*(achter-voor)/9
        B.sdoos(rug,EIK,u+.004,v-.004,z+.12,z+.719,0,.015)
        zaal._paneel(B,rug,u+.064,v-.064,z+.161,z+.683,.015,fijn)
        B.sdoos(rug,LICHT,u+.004,v-.004,z+.729,z+.917,0,.020)
        for j in (-1,1):
            t=(u+v)/2+j*.065
            B.staaf("messing",rug.p(t,z+.825,.020),rug.p(t,z+.825,.054),.009,8)
        B.staaf("messing",rug.p((u+v)/2-.065,z+.825,.054),
                rug.p((u+v)/2+.065,z+.825,.054),.009,8)
    # Een losse voetstang op kleine gebogen steunen.
    B.staaf("brons",st.p(voor+.12,z+.188,.184),st.p(achter-.12,z+.188,.184),.022,12)
    for i in range(6):
        u=voor+.12+(achter-voor-.24)*i/5
        hout._buis(B,"brons",[st.p(u,z+h,d) for h,d in
                  ((.065,.016),(.068,.108),(.098,.166),(.188,.184))],.012,8)
    if c["servies"]:
        for v in (6.25,9.82,10.43):
            u=e-.333
            zaal._rond(B,"brons",u,v,z+1,[(.143,0),(.162,.016),(.156,.021),(.140,.006)],18)
            for j in range(3):
                zaal._rond(B,"room",u,v,z+1.006+.012*j,[(.088,0),(.137,.017),(.137,.021),(.085,.006)],18)


def _bediening(B,p,c,fijn):
    x,e=c["x_m"]
    a,b=c["y_m"]
    z=p.z
    laag,top=c["plafond_m"]
    l,r,k=c["nis_m"]
    r0,hart=p.data["buffetkamer"]["restauratie_m"]
    if abs(x-r0)>.0001:raise ValueError("Controleer de zijdeur van B3-02")
    zijde,knik=c["sprong_m"]
    st=Stelsel((x,0,0),(1,0,0))
    # De kast staat achter de opening. De vloer van B3-01 eindigt op x −41,10.
    hout._vloer(B,-41.10,x,l,r,z)
    B.doos("kalk",-41.10,a,z,x-.002,l,top)
    B.doos("kalk",-41.10,r,z,x-.002,p.data["buffetkamer"]["y_m"][0],top)
    B.doos("kalk",-41.10,l,k,x-.002,r,top)
    B.vlak("zaalpapier",[st.p(u,h) for u,h in ((l,k),(r,k),(r,laag),(l,laag))])
    for u,v in ((l-.108,l),(r,r+.108)):
        B.sdoos(st,EIK,u,v,z,k,-.398,.031,rug=True)
        for i in range(3):
            B.sdoos(st,LICHT,u+.018+.027*i,u+.030+.027*i,z+.155,k-.07,.031,.042)
    B.sdoos(st,EIK,l-.142,r+.142,k,k+.068,0,.057)
    B.sdoos(st,LICHT,l-.151,r+.151,k+.068,k+.109,0,.069)
    # De deur naar de buffetkamer is al in B3-02 opgebouwd. Hier komen alleen de daglijsten.
    boven=z+2.357
    for u,v in ((a,l-.108),(r+.108,hart-.518),(hart+.518,knik)):
        zaal._vak(B,st,u,v,z,laag,fijn)
    for u,v in ((hart-.569,hart-.448),(hart+.448,hart+.569)):
        B.sdoos(st,EIK,u,v,z+.013,boven,0,.038)
        B.sdoos(st,LICHT,u+.022,v-.022,z+.174,boven-.076,.038,.053)
    B.sdoos(st,EIK,hart-.448,hart+.448,boven-.077,boven,0,.038)
    B.vlak("zaalpapier",[st.p(u,k) for u,k in ((hart-.518,boven),(hart+.518,boven),
                                               (hart+.518,laag),(hart-.518,laag))])
    B.sdoos(st,"lijst",hart-.579,hart+.579,boven,boven+.083,0,.065)
    # De kleine sprong houdt de bestaande stijl en de naald van de perrondeur vrij.
    hout._vloer(B,zijde,x,knik,b,z)
    B.doos("kalk",zijde,knik,laag,x,b,top)
    for s,u,v in ((Stelsel((zijde,0,0),(1,0,0)),knik,b),
                  (Stelsel((0,knik,0),(0,1,0)),-x,-zijde)):
        B.vlak("zaalpapier",[s.p(t,h) for t,h in ((u,z),(v,z),(v,laag),(u,laag))])
        B.sdoos(s,DONKER,u,v,z,z+.147,0,.026)
        B.sdoos(s,"lijst",u,v,z+.147,z+.172,0,.038)


def _doorgang(B,p,c,fijn):
    """B4 maakt de hele scheiding en beide bladen. Vrije sprong gemeten op 3203."""
    x,e=c["x_m"]
    a,b=c["y_m"]
    z=p.z
    laag,top=c["plafond_m"]
    w=p.data["wachtzaal"]
    hart=w["restauratie_m"]
    rug=w["x_m"][0]
    links,rechts=hart-1,hart+1
    vrij=.875
    kop=z+2.315
    st=Stelsel((e,hart,0),(-1,0,0))
    zijde=Stelsel((rug,hart,0),(1,0,0))
    for u,v in ((a,links),(rechts,b)):
        B.doos("kalk",e+.002,u,z,rug-.002,v,top)
        zaal._vak(B,st,hart-v,hart-u,z,laag,fijn)
    B.doos("kalk",e+.002,links,z+2.72,rug-.002,rechts,top)
    B.vlak("zaalpapier",[st.p(u,k) for u,k in ((-1,z+2.72),(1,z+2.72),(1,laag),(-1,laag))])
    B.doos("steen",e,links,z-.021,rug,rechts,z+.012)
    B.doos(EIK,e,links,kop,rug,rechts,z+2.72)
    for u,v in ((links,hart-vrij),(hart+vrij,rechts)):
        B.doos(EIK,e,u,z+.012,rug,v,kop)
    for vlak in (st,zijde):
        for u,v in ((-1.026,-vrij),(vrij,1.026)):
            B.sdoos(vlak,"lijst",u,v,z+.012,kop,0,.048)
            for k in (.023,.061,.099):
                B.sdoos(vlak,LICHT,u+k,u+k+.017,z+.151,kop-.118,.048,.057)
            B.sdoos(vlak,EIK,u,v,z+.012,z+.128,.048,.072)
        B.sdoos(vlak,"lijst",-1.023,1.023,kop,z+2.701,0,.026)
        for u in (-.896,.012):
            zaal._paneel(B,vlak,u,u+.884,kop+.056,z+2.642,.026,fijn)
        for h,k,d in ((2.701,2.733,.057),(2.733,2.761,.073),(2.761,2.788,.086)):
            B.sdoos(vlak,LICHT,-1.053,1.053,z+h,z+k,0,d)
    for s,hoek in zip((-1,1),c["graden"],strict=True):
        if not 0<=hoek<=90:raise ValueError("Kies 0 tot 90 graden")
        # Eén naar de zaal gericht blad en een omgekeerd stelsel voor het andere blad.
        spil=st.p(-s*vrij,0,.067)
        for h in (.28,1.09,2.085):
            B.staaf("brons",st.p(-s*vrij,z+h-.059,.067),
                    st.p(-s*vrij,z+h+.059,.067),.011,8)
            B.sdoos(st,"beslag",-s*vrij-.026,-s*vrij+.026,z+h-.037,z+h+.037,.048,.067,rug=True)
        t=radians(hoek)
        draai=Stelsel(spil,(-s*cos(t),sin(t),0))
        blad=Stelsel(draai.p(0,0,.022),draai.n)
        zaal._blad(B,blad,vrij-.002,z,kop,fijn)
        if s>0:
            B.sdoos(blad,LICHT,vrij-.026,vrij+.016,z+.016,kop-.005,0,.011,rug=True)
    for u,v in ((-vrij,-vrij+.014),(vrij-.014,vrij)):
        B.sdoos(st,LICHT,u,v,z+.012,kop,-.016,0,rug=True)
    B.sdoos(st,LICHT,-vrij+.014,vrij-.014,kop-.018,kop,-.016,0,rug=True)

def _plafond(B,p,c):
    x,e=c["x_m"]
    a,b=c["y_m"]
    laag,top=c["plafond_m"]
    B.doos("kalk",x,a,laag,e,b,top)
    B.doos("kalk",-41.10,p.data["buffetkamer"]["y_m"][0],6.22,x,c["sprong_m"][1],top)
    for st,u,v in ((Stelsel((0,a,0),(0,1,0)),-e+.12,-x-.12),(Stelsel((0,b,0),(0,-1,0)),x+.12,e-.12),
                   (Stelsel((x,0,0),(1,0,0)),a,c["sprong_m"][1]),(Stelsel((e,0,0),(-1,0,0)),-b,-a)):
        for l,r,d in ((.364,.326,.047),(.326,.251,.064),(.251,.106,.052),(.106,.066,.094),(.066,0,.120)):
            B.sdoos(st,"kalk",u,v,laag-l,laag-r,0,d)
    for y in p.data["wachtzaal"]["pijlers_m"]:
        B.doos(EIK,x,y-.129,laag-.164,e,y+.129,laag)
        B.doos("lijst",x,y-.148,laag-.189,e,y+.148,laag-.164)
        for stijl,u in ((Stelsel((e,0,0),(-1,0,0)),-y),(Stelsel((x,0,0),(1,0,0)),y)):
            for h,k,d in ((.584,.511,.154),(.511,.378,.235),(.378,.265,.331),(.265,.189,.403)):
                B.sdoos(stijl,"lijst",u-.129,u+.129,laag-h,laag-k,0,d)
            B.sdoos(stijl,LICHT,u-.157,u+.157,laag-.229,laag-.189,0,.442)


def _dek(B,x,y,z,fijn):
    """Eenvoudig couvert met bord, bestek, kop en een omgeslagen linnen servet."""
    h=z+.785
    n=18 if fijn else 8
    for s in (-1,1):
        u=x+s*.261
        for r,v in ((.132,y),(.068,y+.287*s)):
            zaal._rond(B,"room",u,v,h,[(r*.58,0),(r,.018),(r,.024),(r*.72,.020),(r*.66,.009)],n)
        v=y+.287*s
        zaal._rond(B,"room",u,v,h,[(.033,.009),(.047,.063),(.049,.079),(.041,.079),(.037,.053)],n)
        B.schijf("inkt",u,v,.037,h+.055,n)
        if fijn:
            oog=[(u,v+.040+.026*sin(i*pi/6),h+.049+.017*cos(i*pi/6)) for i in range(7)]
            hout._buis(B,"room",oog,.004,6)
            for i in (-1,1):
                v=y+.167*i*s
                B.doos("brons",u-.109,v-.007,h,u+.124,v+.007,h+.009)
                a,b=sorted((u-.108*s,u-.031*s))
                if i<0:
                    for m in (-1,1):
                        B.doos("brons",a,v+.008*m-.002,h+.009,b,v+.008*m+.002,h+.012)
                else:
                    B.doos("brons",a,v-.009,h+.009,b,v+.009,h+.013)
        B.doos("zaalkleed",u-.103,y-.045,h+.024,u+.097,y+.043,h+.031)
        B.doos("zaalkleed",u-.085,y-.043,h+.031,u+.109,y+.041,h+.035)


def kamer(B,p,schil=None):
    c=p.data["restauratiezaal"]
    if not c["aan"]:return
    if not all(p.data[k]["aan"] for k in ("wachtzaal","buffetkamer","uitgifte")):
        raise ValueError("Controleer de aansluiting op de buffetkamer, de uitgifte en de wachtzaal")
    oud,=(d for d in p.data["kamers"]["kamer"] if d["naam"]=="restauratie")
    oud["in_plaats_van"]="restauratiezaal"
    vorige=B.v
    B.kies("restauratiezaal")
    fijn=B.rijk and B.detail>1
    x,e=c["x_m"]
    a,b=c["y_m"]
    laag,top=c["plafond_m"]
    assen=zaal.buitenassen(p,c)
    zijde=c["sprong_m"][0]
    if len(assen)!=3 or len(p.restaurantvensters)!=3 or assen[0]-.995<zijde:
        raise ValueError("Controleer de perronstijl bij de buffetkamer")
    if schil is not None and schil.detail:
        for naam,rij,y in (("perronzijde",assen,15.13),
                           ("linkervleugel",[r[0] for r in p.restaurantvensters],2.2596)):
            if naam not in schil.delen:continue
            for as_ in rij:
                glas=[v for mat,v in schil.delen[naam] if mat=="glas" and len(v)==4 and
                      max(q.z for q in v)<5.5 and min(q.z for q in v)>.50 and
                      all(abs(q.y-y)<.0002 for q in v) and abs(sum(q.x for q in v)/4-as_)<.001]
                if len(glas)!=1:
                    raise ValueError(f"Controleer het bestaande glas op {as_} en {y}")
    hout._vloer(B,x,e,a,b,p.z)
    zaal.plein(B,p,c,p.restaurantvensters,fijn)
    zaal.perron(B,p,dict(c,x_m=(zijde,e)),fijn)
    _bediening(B,p,c,fijn)
    _doorgang(B,p,c,fijn)
    _plafond(B,p,c)
    _toog(B,p,c,fijn)
    if c["tafels"]:
        for u,v in ((-38.27,3.83),(-35.42,3.83),(-32.68,3.83),
                    (-36.52,6.21),(-33.34,6.21),(-34.26,10.48),(-33.34,12.78)):
            zaal.tafel(B,u,v,p.z,fijn,True,False)
            if c["servies"]:_dek(B,u,v,p.z,fijn)
    if c["verlichting"]:
        for u in (-37.22,-33.72):
            for v in (4.11,8.52,12.61):
                zaal.lamp(B,u,v,laag,fijn)
    B.v[:]=houtrichting([("restauratiepapier" if m=="zaalpapier" else m,v) for m,v in B.v])
    B.v=vorige
