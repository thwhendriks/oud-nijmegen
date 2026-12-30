"""B3-05 onder de wachtkamer. A–B snijdt over de deuras, tussen de pijlers.

HUA 959-3202 toont de lagere bogen in projectie. Leg ze op beide stippellijnen
door de kruisvormige steunen. De lengte van de gewelfvakken volgt het plan,
de boogrug en lagen zijn analogie. De zaal erboven houdt haar eigen vloer.
"""
from math import acos, asin, cos, sin
from .geo import Stelsel

MUUR, STEEN, LAAG = "baksteen", "hardsteen", "natuursteen"


def _steun(B, x, y, maten, z, dek):
    """Eén kruisvorm per laag, met omgaande voet en sluitlaag. Geen dubbele kern."""
    b, d, hals, arm = (m/2 for m in maten)
    rand = [(x+u,y+v) for u,v in ((-hals,-d),(hals,-d),(hals,-arm),(b,-arm),
                                    (b,arm),(hals,arm),(hals,d),(-hals,d),
                                    (-hals,arm),(-b,arm),(-b,-arm),(-hals,-arm))]
    for a,h,mat in ((z,z+.135,LAAG),(z+.135,dek-.125,MUUR),(dek-.125,dek,LAAG)):
        for i,p in enumerate(rand):
            q=rand[i-1]
            B.vlak(mat,[(*q,a),(*p,a),(*p,h),(*q,h)])


def _boog(B,x,breed,a,b,dek,kruin,straal):
    """Segmentgewelf op de lengteas door een steun, met doorlopende dagkant."""
    midden=(a+b)/2
    n=24 if B.detail>1 and B.rijk else 10
    eind=asin((b-a)/(2*straal))
    rug=.185
    def rand(i):
        hoek=-eind+2*eind*i/n
        y=midden+straal*sin(hoek)
        z=kruin-straal+straal*cos(hoek)
        return y,z
    links,rechts=x-breed/2,x+breed/2
    for i in range(n):
        (u,h),(v,k)=rand(i),rand(i+1)
        # De onderzijde is naar beneden gekeerd, de zijvlakken naar het betreffende vak.
        B.vlak(MUUR,[(links,u,h),(links,v,k),(rechts,v,k),(rechts,u,h)])
        for zijde,s in ((links,-1),(rechts,1)):
            def vlak(laag,hoog,mat):
                q=[(zijde,u,laag[0]),(zijde,v,laag[1]),(zijde,v,hoog[1]),(zijde,u,hoog[0])]
                B.vlak(mat,q[::s])
            vlak((h,k),(h+rug,k+rug),"rollaag")
            vlak((h+rug,k+rug),(dek,dek),MUUR)
            if i and B.detail>1 and B.rijk:
                as_=zijde+s*.002
                # Een smalle voeg tussen twee boogstenen.
                B.vlak("voegwerk",[(as_,u,h),(as_,u+.008,h),(as_,u+.008,h+rug),(as_,u,h+rug)][::s])


def _wand(B,st,a,b,voet,kop,gaten):
    """Metselwerk met een echte inspringing tot het blinde buitenkozijn."""
    def vlak(u,v,z,t):
        if v-u>.0001 and t-z>.0001:
            B.vlak(MUUR,[st.p(u,z),st.p(v,z),st.p(v,t),st.p(u,t)])
    begin=a
    for u,v,z,t,d in sorted(gaten):
        vlak(begin,u,voet,kop)
        vlak(u,v,voet,z)
        vlak(u,v,t,kop)
        rand=[(u,z),(v,z),(v,t),(u,t)]
        for i,q in enumerate(rand):
            p=rand[i-1]
            B.vlak(STEEN if i==1 else MUUR,[st.p(*p),st.p(*q),st.p(*q,-d),st.p(*p,-d)])
        if z>voet+.9:
            # De buitenzijde heeft dicht, donker materiaal roet. Geen tweede ruit.
            for j in (1,2):
                k=u+(v-u)*j/3
                B.sdoos(st,"gietijzer",k-.015,k+.015,z,t,-d,-d+.021,rug=True)
        begin=v
    vlak(begin,b,voet,kop)


def _plein(B,p,x,e,a,b,z,dek):
    w=p.w
    t=w["keldertrap"]
    m=w["voorgevel"]
    y=w["y_voorgevel_m"]+m["veld_m"]
    hart=t["deur_x_m"]
    s=t["deur_breedte_m"]/2-.070-.019
    ingang=y-m["midden"]["voor_m"]+.30
    dorpel=t["bordes_hoogte_m"]+t["dorpel_m"]
    kalf=t["deur_geboorte_m"]+w["peil_m"]-.035
    # De dag van de achterste aanslagen. Het voorgaande deel is B3-06.
    gaten=[(-hart-s,-hart+s,dorpel,kalf,a-ingang)]
    licht=m["kelderlicht"]
    half=licht["breedte_m"]/2-.03
    for u in licht["x_m"]:
        gaten.append((-u-half,-u+half,licht["dorpel_m"]+w["peil_m"]+.03,
                      dek-.022,a-y-.20))
    _wand(B,Stelsel((0,a,0),(0,1,0)),-e,-x,z,dek,gaten)
    k=w["lichtkoker"]
    half=k["kelderlicht"]["breedte_m"]/2-.07
    d=x-w["x_links_m"]-w["eindgevel"]["veld_m"]-.20
    gaten=[]
    for u in k["diepte_m"]:
        v=w["y_voorgevel_m"]+u
        gaten.append((v-half,v+half,k["kelderlicht"]["dorpel_m"]+w["peil_m"]+.07,dek-.022,d))
    _wand(B,Stelsel((x,0,0),(1,0,0)),a,b,z,dek,gaten)
    # Twee geneste rechthoeken op blad 2. Drie afstappen vanaf de hogere steen.
    (y1,b1),(y2,b2)=p.data["kelder_iii"]["trede_m"]
    op=(dorpel-z)/3
    B.doos(STEEN,hart-b2/2,a,z,hart+b2/2,y2,z+op)
    B.doos(STEEN,hart-b1/2,a,z+op,hart+b1/2,y1,z+2*op)


def _rond(B,e,a,b,z,dek,ring):
    """Begrenzing bij de wenteltrap. De stand van de opening in de ring is nog onzeker."""
    x,y,r=ring
    grens=acos((x-e)/r)
    n=32 if B.detail>1 and B.rijk else 12
    lijn=[(e,a)]
    for k in range(n+1):
        hoek=-grens+2*grens*k/n
        lijn.append((x-r*cos(hoek),y+r*sin(hoek)))
    lijn.append((e,b))
    for p,q in zip(lijn, lijn[1:]):
        B.vlak(MUUR,[(*q,z),(*p,z),(*p,dek),(*q,dek)])


def kamer(B,p):
    k=p.data["kelder_iii"]
    if not k["aan"]:
        return
    x,e,a,b=k["grenzen_m"]
    z,dek=k["peilen_m"]
    if any(abs(u-v)>.0001 for u,v in zip((p.wl,p.wr,p.wv),(x,e,a))):
        raise ValueError("Controleer de aansluiting van B3-05 op de wachtkamer")
    vorige=B.v
    B.kies("kelder_iii")
    # De zware ondervloer eindigt bij de dwarsmuur van B3-07.
    B.doos("hardsteen",x,a,z-.46,e,b,z)
    from . import spiltrap
    if spiltrap.gat(p):
        spiltrap.ondervloer(B,p)
    else:
        B.doos(MUUR,x,a,dek,e,b,p.wz)
    _plein(B,p,x,e,a,b,z,dek)
    from . import buffetvoet
    v=k["buffetvoet"]
    if v["aan"] and v["uitstap"]:
        buffetvoet.meetstand(B,p)
    else:
        _rond(B,e,a,b,z,dek,k["ring_m"])
    zaal=p.data["wachtkamer"]
    y=a+zaal["zuilen_y_m"][0]
    for i,u in enumerate(zaal["zuilen_x_m"]):
        as_=x+u
        maten=k["steunen_m"][i]
        _steun(B,as_,y,maten,z,dek)
        breed=maten[2]
        eind=8.93 if i==0 else 8.95
        # Aanzetten tegen de pleinwand. De tegenhangers liggen bij B3-07.
        B.doos(MUUR,as_-breed/2,a,z,as_+breed/2,a+.35,dek)
        for (l,r),(hoog,straal) in zip(((a+.35,y-maten[1]/2),(y+maten[1]/2,eind)),k["bogen_m"]):
            _boog(B,as_,breed,l,r,dek,z+hoog,straal)
    from . import perronvoet
    perronvoet.bouw(B,p)
    buffetvoet.bouw(B,p)
    spiltrap.bouw(B,p)
    B.v=vorige
