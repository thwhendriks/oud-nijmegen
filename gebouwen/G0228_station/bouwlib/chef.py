"""B8-07. Chefkamer met twee ramen van de rechtervleugel en twee verschillende gangen.

N3, NA 4.RGD 983.3 bijgewerkt in november 1935. De twee kasten links
van de bureaukamer en de dienstgang aan het plein staan in B7-03 en B7-02.
GN8177 en GN8178 tonen de onderste ruiten in 1940. De bestaande vitrage
van de eenvoudige kamer blijft daarom achter het tweede pleinraam staan.
"""
from math import cos, sin, pi, radians
from . import garderobe as hout
from .geo import Stelsel, houtrichting

EIK, LICHT, DONKER, BESLAG = hout.EIK, hout.LICHT, hout.DONKER, hout.BESLAG
BEHANG = "chefbehang"


def plan(p, vleugel, typen):
    """Meet dezelfde kozijnen als vensters._ramen. De gevel levert het glas."""
    if vleugel["as_soort"][1:3]!=["raam","raam"] or vleugel.get("peil_m",0):
        raise ValueError("Controleer vensters twee en drie van de noordvleugel")
    t=vleugel["vensters"]["begane_grond"]
    t=typen[t] if isinstance(t,str) else t
    glas=vleugel["y_voorgevel_m"]+vleugel["voorgevel"]["veld_m"]+t["glas_diep_m"]
    p.cheframen=[(x,glas,t) for x in vleugel["assen_m"][1:3]]
    oud,=(d for d in p.data["kamers"]["kamer"] if d["naam"]=="chef" and d["laag"]=="begane_grond")
    oud["in_plaats_van"]="chef"  # kamers.kamers behoudt de vitrage en slaat alleen de doos over


def controleer(p, vlakken):
    """Begrens elk onderdeel. Vóór het wandvlak zijn alleen de twee dagkanten toegestaan."""
    c=p.data["chef"]
    x,e=c["x_m"]
    a,b=c["y_m"]
    west,_,eind=c["gang_m"]
    eps=.00003
    for mat,punten in vlakken:
        for i,j,z in punten:
            past=(west-eps<=i<=e+.16+eps and a-eps<=j<=b+.16+eps and
                  p.z-.08-eps<=z<=c["balklaag_m"][1]+eps and (i>=x-eps or j<=eind+eps))
            if j<a-eps:
                past=any(abs(i-as_)<=t["kozijn_m"]+eps and j>=glas-eps and
                         t["raam_m"][0]-.06<=z<=t["raam_m"][1]+eps for as_,glas,t in p.cheframen)
            if not past:
                raise ValueError(f"B8-07 buiten de eigen grenzen, {mat} {i:.4f}, {j:.4f}, {z:.4f}")


def vensters_alleen(B,p):
    """Twee originele glasvlakken met buitenkozijnen voor een plaatselijke proef."""
    from . import vensters
    B.kies("rechtervleugel")
    for x,glas,t in p.cheframen:
        st=Stelsel((0,glas-t["glas_diep_m"],0),(0,-1,0))
        vensters._ramen(B,st,x,t)


def _wandvak(B,st,a,b,z,top,fijn,marge=.01):
    """Behang met smalle gedrukte bies en een geweven motief. Jaarverslag 1896 noemt alleen behang."""
    B.vlak(BEHANG,[st.p(u,h) for u,h in ((a,z),(b,z),(b,top),(a,top))])
    if b-a<.16:
        return
    if fijn:
        n=max(1,round((b-a)/.45))
        for i in range(n):
            u=a+(b-a)*(i+.5)/n
            for j in range(8):
                h=z+1.79+.45*j
                for d in (-.032,.032):
                    B.vlak("chefdruk",[st.p(u+d+du,h+dh,.0015) for du,dh in
                                     ((0,-.077),(.021,0),(0,.077),(-.021,0))])
    for h in (top-.42,top-.375):
        B.sdoos(st,"chefdruk",a,b,h,h+.012,0,.002)
    _hout(B,st,a+marge,b-.01,z,1.50,fijn)


def _hout(B,st,a,b,z,h,fijn):
    B.sdoos(st,DONKER,a,b,z,z+.146,0,.034)
    B.sdoos(st,EIK,a,b,z+.146,z+.168,0,.039)
    B.sdoos(st,"lijst",a,b,z+.168,z+h-.072,0,.017)
    B.sdoos(st,EIK,a,b,z+h-.072,z+h-.022,0,.035)
    B.sdoos(st,LICHT,a,b,z+h-.022,z+h,0,.047)
    if fijn and b-a>.26:
        n=max(1,round((b-a)/.57))
        for i in range(n):
            l,r=[a+j*(b-a)/n for j in (i,i+1)]
            hout._lijst(B,st,l+.023,r-.023,z+.195,z+h-.104,EIK,
                        [(0,.017),(.016,.029),(.037,.029),(.055,.017)])


def _raam(B,st,as_,glas,t,z,plafond,fijn):
    """Kamerzijde van de bestaande ramen, met doorlopende negge en gemodelleerde aanslag."""
    y=st.o.y
    koz,vrij,stijl=t["kozijn_m"],t["glas_m"],t["stijl_m"]/2
    l,r=as_-koz,as_+koz
    voet,kop=t["raam_m"]
    (a,b),(c,d)=t["ruiten_m"]
    for onder,boven in ((z,voet),(kop,plafond)):
        B.vlak(BEHANG, [st.p(u,h) for u,h in ((-r,onder),(-l,onder),(-l,boven),(-r,boven))])
    for u,s in ((l,1),(r,-1)):
        B.vlak(EIK,[(u,glas,voet),(u,y,voet),(u,y,kop),(u,glas,kop)][::s])
    B.vlak(EIK,[(l,glas,kop),(l,y,kop),(r,y,kop),(r,glas,kop)])
    rug=Stelsel((as_,glas,0),(0,1,0))
    for u,v,h,k in ((-koz,-vrij,voet,kop),(vrij,koz,voet,kop),(-vrij,vrij,voet,a),
                    (-vrij,vrij,b,c),(-vrij,vrij,d,kop),(-stijl,stijl,a,b),(-stijl,stijl,c,d)):
        B.sdoos(rug,LICHT,u,v,h,k,0,.010)
    if fijn:
        for u,v in ((-vrij,-stijl),(stijl,vrij)):
            for h,k in ((a,b),(c,d)):
                hout._lijst(B,rug,u-.012,v+.012,h-.012,k+.012,LICHT,
                            [(0,.010),(.004,.015),(.009,.015),(.012,.010)])
    # Geen tweede ruit. De bestaande vitrage zit 35 mm achter glas, vrij van deze lijsten.
    _hout(B,st,-r,-l,z,voet-z-.106,fijn)
    B.doos(EIK,l,glas,voet-.042,r,y,voet)
    B.doos(EIK,l-.075,y,voet-.042,r+.075,y+.092,voet)
    B.doos(LICHT,l-.075,y+.092,voet-.037,r+.075,y+.100,voet-.008)
    B.doos(EIK,l-.012,y,voet-.106,r+.012,y+.042,voet-.042)
    for u,v in ((l-.074,l),(r,r+.074)):
        B.sdoos(st,EIK,-v,-u,voet,kop,0,.028)
        B.sdoos(st,LICHT,-v+.012,-u-.012,voet,kop,.028,.034)
    B.sdoos(st,EIK,-r-.074,-l+.074,kop,kop+.070,0,.03)
    B.sdoos(st,"lijst",-r-.094,-l+.094,kop+.070,kop+.098,0,.048)


def _blad(B,st,l,r,voet,kop,kruk,fijn):
    """Eén massief blad. Schuin profiel op beide gezichten en een dubbele kruk."""
    dik=.042
    B.sdoos(st,EIK,l,r,voet,kop,0,dik,rug=True)
    for h,k in ((voet+.16,voet+.78),(voet+.89,kop-.115)):
        for s,d in ((1,dik),(-1,0)):
            merk=B.merk()
            profiel=[(0,d),(.012,d+s*.012),(.030,d+s*.012),(.050,d+s*.004)]
            if not fijn:
                profiel=[(0,d),(.028,d+s*.005)]
            rand=hout._lijst(B,st,l+.072,r-.072,h,k,"lijst",profiel)
            B.vlak(LICHT,rand)
            if s<0:
                for _,punten in B.v[merk:]:
                    punten.reverse()
    u=l+.045 if kruk<0 else r-.045
    h=voet+1.093
    for s,d in ((1,dik),(-1,0)):
        B.sdoos(st,BESLAG,u-.019,u+.019,h-.14,h+.04,d,d+s*.006,rug=True)
        B.staaf("messing",st.p(u,h,d+s*.006),st.p(u,h,d+s*.06),.010,8)
        B.staaf("messing",st.p(u+.01*kruk,h,d+s*.06),st.p(u-.105*kruk,h,d+s*.06),.012,8)
        B.sdoos(st,DONKER,u-.004,u+.004,h-.086,h-.069,d+s*.006,d+s*.008,rug=True)


def gangdeur(B,p,graden):
    """Draai van de gang af, om de dagkant aan de zijde van de kasten."""
    c=p.data["chef"]
    x=c["x_m"][0]
    hart=c["gang_m"][1]
    if not 0<=graden<=90:
        raise ValueError("Kies 0 tot 90 graden voor de chefdeur")
    # u langs y bij 0 graden. De dissel ligt aan de binnenzijde.
    t=radians(graden)
    st=Stelsel((x+.056,hart+.389,0),(cos(t),sin(t),0))
    blad=Stelsel(st.p(0,0,-.055),st.n)
    _blad(B,blad,-.776,-.004,p.z+.019,p.z+2.268,-1,B.rijk and B.detail>1)


def _gang(B,p,c,fijn):
    x=c["x_m"][0]
    a=c["y_m"][0]
    west,hart,eind=c["gang_m"]
    z=p.z
    plafond,top=c["balklaag_m"]
    l,r=hart-.390,hart+.390
    kop=z+2.27
    st=Stelsel((x,0,0),(1,0,0))
    # Beide kanten van de scheiding. De gangkamer stopt tegen dit westvlak.
    for u,v in ((a,l-.09),(r+.09,eind)):
        B.doos("kalk",west,u,z,x-.002,v,top)
        _wandvak(B,st,u,v,z,plafond,fijn)
        B.doos("kalk",x-.002,u,plafond,x,v,top)
    B.doos("kalk",west,l-.09,kop+.09,x-.002,r+.09,top)
    B.vlak(BEHANG,[st.p(u,h) for u,h in ((l-.09,kop+.09),(r+.09,kop+.09),(r+.09,plafond),(l-.09,plafond))])
    B.doos("steen",west,l-.09,z-.015,x,r+.09,z+.015)
    for u,v in ((l-.09,l),(r,r+.09)):
        B.doos(EIK,west,u,z+.015,x,v,kop)
        B.doos("lijst",x,u+.009,z+.015,x+.016,v-.009,kop)
    B.doos(EIK,west,l-.09,kop,x,r+.09,kop+.09)
    B.doos("lijst",x,l-.109,kop+.09,x+.049,r+.109,kop+.13)
    # Sponning aan de gangzijde. De deur draait naar de kamer.
    for u,v in ((l,l+.014),(r-.014,r)):
        B.doos(EIK,x-.017,u,z+.015,x,v,kop-.014)
    B.doos(EIK,x-.017,l,kop-.014,x,r,kop)
    for h in (.28,1.12,2.01):
        B.doos(BESLAG,x,r+.012,z+h-.034,x+.056,r+.041,z+h+.034)
        B.staaf(BESLAG,(x+.056,hart+.389,z+h-.058),(x+.056,hart+.389,z+h+.058),.009,10)
    gangdeur(B,p,c["deur_graden"])


def _dienst(B,p,c,fijn):
    """Tweede aansluiting op N3. Houd dit blad dicht tot de perrongang B8-02 is gemaakt."""
    x,e=c["x_m"]
    b=c["y_m"][1]
    z=p.z
    plafond,top=c["balklaag_m"]
    l,r=c["dienstdeur_m"]
    kop=z+2.30
    st=Stelsel((0,b,0),(0,-1,0))
    for u,v in ((x,l),(r,e)):
        _wandvak(B,st,u,v,z,plafond,fijn,.025 if u==x else .01)
        B.doos("kalk",u,b+.002,z,v,b+.160,top)
    B.doos("kalk",l,b+.002,kop+.09,r,b+.16,top)
    B.vlak(BEHANG,[st.p(u,h) for u,h in ((l,kop+.09),(r,kop+.09),(r,plafond),(l,plafond))])
    for u,v in ((l,l+.09),(r-.09,r)):
        B.sdoos(st,EIK,u,v,z+.015,kop,-.16,.024,rug=True)
    B.sdoos(st,EIK,l,r,kop,kop+.09,-.16,.024,rug=True)
    B.sdoos(st,"steen",l,r,z-.015,z+.015,-.16,0,rug=True)
    for u,v in ((l+.09,l+.106),(r-.106,r-.09)):
        B.sdoos(st,EIK,u,v,z+.015,kop-.016,-.016,0,rug=True)
    B.sdoos(st,EIK,l+.09,r-.09,kop-.016,kop,-.016,0,rug=True)
    mid=(l+r)/2
    _blad(B,st,l+.092,mid-.001,z+.019,kop-.002,1,fijn)
    _blad(B,st,mid+.001,r-.092,z+.019,kop-.002,-1,fijn)
    B.sdoos(st,"lijst",mid-.013,mid+.013,z+.019,kop-.002,.042,.053,rug=True)


def _schil(B,p,c,fijn):
    x,e=c["x_m"]
    a,b=c["y_m"]
    laag,top=c["balklaag_m"]
    z=p.z
    hout._vloer(B,x,e,a,b,z)
    B.doos("kalk",x,a,laag,e,b,top)
    B.doos("kalk",e+.002,a,z,e+.16,b,top)
    _wandvak(B,Stelsel((e,b,0),(-1,0,0)),0,b-a,z,laag,fijn)
    _gang(B,p,c,fijn)
    _dienst(B,p,c,fijn)
    # Achter de twee gevelramen blijven neggen, vensterbanken en het bovenlicht leesbaar.
    st=Stelsel((0,a,0),(0,1,0))
    begin=x
    for as_,glas,t in p.cheframen:
        _wandvak(B,st,-as_+t["kozijn_m"],-begin,z,laag,fijn)
        _raam(B,st,as_,glas,t,z,laag,fijn)
        begin=as_+t["kozijn_m"]
    _wandvak(B,st,-e,-begin,z,laag,fijn)
    # Twee getekende stippellijnen op de middenas. Onderslag en consolevorm C, naar P–R.
    as_=sum(u for u,_,_ in p.cheframen)/2
    B.doos("kalk",as_-.09,a,laag-.24,as_+.09,b,laag)
    for y in (a+.105,b-.105):
        B.doos("kalk",as_-.115,y-.098,laag-.32,as_+.115,y+.098,laag-.24)
        B.doos("kalk",as_-.081,y-.073,laag-.43,as_+.081,y+.073,laag-.32)
    # Binnenprofiel van de kroonlijst. Aan de westzijde blijft de ruimte van de kasten vrij.
    for st,l,r in ((Stelsel((0,a,0),(0,1,0)),-e,-x),(Stelsel((0,b,0),(0,-1,0)),x,e),
                   (Stelsel((e,b,0),(-1,0,0)),.068,b-a-.068),
                   (Stelsel((x,a,0),(1,0,0)),.068,c["gang_m"][2]-a)):
        B.sdoos(st,"kalk",l,r,laag-.175,laag-.126,0,.042)
        B.sdoos(st,"kalk",l,r,laag-.126,laag-.069,0,.064)
        B.sdoos(st,"kalk",l,r,laag-.069,laag,0,.095)


def _stoel(B,x,y,z,kijk,fijn):
    """Houten kantoorstoel op vier poten, met drie rugstijlen en een geprofileerde leuning."""
    st=Stelsel((x,y,0),(kijk,0,0))
    def plank(mat,u,v,h,k,d,e):
        B.sdoos(st,mat,u,v,z+h,z+k,d,e,rug=True)
    for u in (-.194,.194):
        for d in (-.191,.191):
            plank(EIK,u-.019,u+.019,0,.427,d-.019,d+.019)
        plank("lijst",u-.018,u+.018,.367,.427,-.172,.172)
        plank(EIK,u-.014,u+.014,.163,.190,-.172,.172)
    plank(EIK,-.175,.175,.365,.427,.17,.201)
    plank(EIK,-.175,.175,.120,.152,-.211,-.173)
    plank("lijst",-.227,.227,.427,.459,-.227,.227)
    plank(LICHT,-.204,.204,.459,.465,-.204,.204)
    for u in (-.194,.194):
        plank(EIK,u-.019,u+.019,.459,.950,-.223,-.183)
    for u in (-.102,0,.102):
        plank("lijst",u-.019,u+.019,.465,.816,-.212,-.193)
    plank(EIK,-.175,.175,.816,.936,-.215,-.188)
    if fijn:
        hout._lijst(B,st,-.160,.160,z+.830,z+.922,LICHT,[(0,-.188),(.006,-.181),(.013,-.188)])
    plank(EIK,-.224,.224,.950,.976,-.230,-.175)


def _werkplek(B,z,fijn,kleed):
    """Bureau met twee ladeblokken, blad en open sorteervakken aan het korte einde."""
    # Aan de kastzijde blijft meer dan 1,50 m van het front tot de eerste stoel.
    x,e,a,b=24.83,25.72,4.36,6.43
    hoog=z+.781
    hout._profiel(B,EIK,[hout._hoekig(x+i,e-i,a+i,b-i,hoog+h,.039)
                         for h,i in ((-.055,.009),(-.045,0),(-.010,0),(0,.009))])
    for y in (4.675,6.115):
        B.doos(DONKER,x+.066,y-.251,z,e-.066,y+.251,z+.087)
        B.doos(EIK,x+.085,y-.238,z+.087,e-.106,y+.238,hoog-.055)
        st=Stelsel((e-.106,y,0),(1,0,0))
        for i in range(4):
            h=z+.105+.149*i
            B.sdoos(st,"lijst",-.212,.212,h,h+.141,0,.026,rug=True)
            if fijn:
                hout._lijst(B,st,-.206,.206,h+.008,h+.133,EIK,[(0,.026),(.010,.033),(.019,.026)])
            for u in (-.066,.066):
                B.staaf("messing",st.p(u,h+.079,.026),st.p(u,h+.079,.052),.012,6)
            B.staaf(BESLAG,st.p(-.076,h+.079,.052),st.p(.076,h+.079,.052),.009,8 if fijn else 4)
    B.doos(EIK,x+.06,4.913,z+.242,x+.099,5.877,hoog-.055)
    hout._lijst(B,Stelsel((x+.06,5.395,0),(-1,0,0)),-.425,.425,z+.286,z+.671,
                "lijst",[(0,0),(.016,.012),(.030,.012),(.050,0)])
    # Acht open vakken naar de stoel van de chef.
    B.doos(DONKER,x+.092,5.660,hoog,x+.114,6.298,hoog+.427)
    for y in (5.66,5.969,6.278):
        B.doos(EIK,x+.114,y,hoog,x+.396,y+.020,hoog+.427)
    for j in range(5):
        h=hoog+.102*j
        for y in (5.68,5.989):
            B.doos(LICHT,x+.114,y,h,x+.396,y+.289,h+.019)
    B.doos("lijst",x+.072,5.644,hoog+.427,x+.414,6.314,hoog+.451)
    _stoel(B,26.269,5.346,z,-1,fijn)
    _stoel(B,24.09,5.04,z+kleed,1,fijn)
    _stoel(B,24.09,5.91,z+kleed,1,fijn)


def _aankleding(B,z,fijn):
    # Een vrijliggende rand van het kleed onder de bezoekersstoelen, buiten de kastuitslag.
    x,e,a,b=23.54,24.71,4.505,6.33
    buiten=[(x,a,z),(e,a,z),(e,b,z),(x,b,z)]
    for mat,d in zip(("chefkleed","chefkleed","papier","chefkleed","chefdruk"),(0,.038,.049,.11,.136)):
        binnen=[(u,v,z+.006) for u,v in ((x+d,a+d),(e-d,a+d),(e-d,b-d),(x+d,b-d))]
        for j in range(4):
            B.vlak(mat,[buiten[j-1],buiten[j],binnen[j],binnen[j-1]])
        buiten=binnen
    B.vlak("chefkleed",buiten)
    # Vloeiblad, pen, inktpot met dop en losse papieren. Geen fictieve opschriften.
    h=z+.781
    B.doos("wandverf",25.12,4.862,h,25.67,5.585,h+.005)
    for j in range(3):
        B.doos("papier",25.27-j*.012,5.070+j*.016,h+.005+j*.002,25.60-j*.012,5.31+j*.016,h+.007+j*.002)
    B.staaf("inkt",(25.44,4.921,h+.011),(25.514,5.047,h+.011),.005,7)
    for mat,r,u,v in (("inkt",.043,0,.069),("messing",.032,.069,.089)):
        B.paal(mat,25.022,5.412,h+u,h+v,r,12)
        B.schijf(mat,25.022,5.412,r,h+v,12)
    for i,j,count in ((0,0,3),(1,1,1),(0,2,2),(1,3,2)):
        for k in range(count):
            y=(5.696,6.011)[i]+k*.005
            o=h+.019+.102*j+.016*k
            B.doos("papier",24.963+k*.011,y,o,25.215+k*.011,y+.231,o+.016)
    # Wandklok aan de dichte wand. Geen tijd als historische bron claimen.
    x,y,v=27.63,5.72,z+2.94
    st=Stelsel((x,y,0),(-1,0,0))
    n=40 if fijn else 16
    for mat,r,d,e in ((EIK,.305,0,.094),("messing",.279,.094,.110),("room",.258,.110,.114)):
        B.staaf(mat,st.p(0,v,d),st.p(0,v,e),r,n)
        B.vlak(mat,[st.p(r*cos(i*2*pi/n),v+r*sin(i*2*pi/n),e) for i in range(n)])
    for i in range(12):
        t=i*pi/6
        B.staaf("inkt",st.p(.209*cos(t),v+.209*sin(t),.120),
                st.p(.243*cos(t),v+.243*sin(t),.120),.007,5)
    for u,h in ((.122,.193),(-.139,.080)):
        B.staaf("inkt",st.p(0,v,.122),st.p(u,v+h,.122),.009,6)


def kamer(B,p,schil=None):
    """Houd de ramen uit de gevel aan en verifieer de twee ruiten bij een echte schil."""
    c=p.data["chef"]
    if not c["aan"]:
        return
    if schil is not None and schil.detail>0 and "rechtervleugel" in schil.delen:
        glas=[punten for mat,punten in schil.delen["rechtervleugel"] if mat=="glas"]
        for as_,y,t in p.cheframen:
            a,b=t["raam_m"]
            match=[v for v in glas if len(v)==4 and
                   all(abs(q.y-y)<.001 and abs(abs(q.x-as_)-t["kozijn_m"]+.01)<.001 for q in v)
                   and abs(min(q.z for q in v)-a-.01)<.001 and abs(max(q.z for q in v)-b+.01)<.001]
            if len(match)!=1:
                raise ValueError(f"B8-07 verwacht één ruit bij x {as_} op y {y}")
    vorige=B.v
    B.kies("chef")
    fijn=B.rijk and B.detail>1
    _schil(B,p,c,fijn)
    if c["meubels"]:
        _werkplek(B,p.z,fijn,.006 if c["invulling"] else 0)
        if c["invulling"]:
            _aankleding(B,p.z,fijn)
    B.v[:]=houtrichting(B.v)
    B.v=vorige
