"""Seinhuis P. Foto 2167896695, 1913. Het binnenwerk is vervangbaar."""
from math import tan,pi,sin,cos
from .staal import Kader
from . import voorruimte as V

STEEN,KALK,KOZIJN,GLAS="baksteen","natuursteen","kozijn","glas"
MAT,HOUT,DONKER,STAAL="houtwerk_licht","houtwerk","deur","gietijzer"
T=tan(pi/8)
D=.170
# Extra zichtbare dekking bij de twee gemeten puien. Op andere zijden een herhaling.
DEKKING={"lang":.070,"schuin":.060,"zuid":0.0}

def plat(K):
    return Kader(K.B,K.p(0,0,0),K.a,-K.c,K.b)

def wand(K,n,l,r,h,H,diepte=D):
    """Voegen in verstek. Waar de stijlen samenkomen eindigt de negge op 40 mm."""
    a=T*diepte if l==0 else l
    b=n-T*diepte if r==n else r
    p=plat(K)
    p.plaat([(l,0),(r,0),(b,diepte),(a,diepte)],h,H,STEEN,
            rand=lambda x,y:not (x[1]==y[1]==diepte))
    K.vel([(a,h),(b,h),(b,H),(a,H)],-diepte,KALK,keer=True)

def post(K,n,a,s,st,hoek):
    # Twee lipsponningen om de plaat en het glas op 90 mm diepte.
    def xy(x,d):
        q=K.p(x,0,-d)
        return (q.x,q.y)
    def eind(d):
        return xy((0 if s==1 else n)+s*d*T if hoek else a,d)
    u=a+s*st
    return [eind(.040),xy(u,.040),xy(u,.085),xy(u-s*.009,.085),
            xy(u-s*.009,.095),xy(u,.095),xy(u,D),eind(D)]

def pui(K,s,l,r,st,ruiten):
    dorpel,paneel,regel,glas,mat=s["pui_h_m"]
    onder,boven=s["raam_h_m"]
    a,b=l+st,r-st
    kop=boven-.045
    K.doos(a,b,onder,(onder+dorpel)/2,-D,.030,KOZIJN)
    K.doos(a,b,(onder+dorpel)/2,dorpel,-D,-.040,KOZIJN)
    K.doos(a,b,paneel,regel,-D,-.025,KOZIJN)
    K.doos(a,b,regel,glas,-.11,-.06,HOUT)
    K.doos(a,b,mat,mat+.040,-.11,-.06,HOUT)
    K.doos(a,b,kop,boven,-D,-.040,KOZIJN)
    # Cassette met een ingelaten paneel, een borstlijst en een lichte onderruit.
    K.doos(a,b,dorpel,paneel,-.11,-.07,HOUT)
    for d,e in ((-.070,-.053),(-.127,-.110)):
        for u in (a,b-.040):K.doos(u,u+.040,dorpel,paneel,d,e,DONKER)
        for h in (dorpel,paneel-.040):K.doos(a+.04,b-.04,h,h+.040,d,e,DONKER)
    K.doos(a+.060,b-.060,dorpel+.060,paneel-.060,-.132,-.110,HOUT)
    u=a-.007
    for j in range(ruiten):
        x=l+(r-l)*(j+1)/ruiten
        v=x-.020 if j<ruiten-1 else b+.007
        K.vel([(u,glas),(v,glas),(v,mat),(u,mat)],-.090,MAT)
        K.vel([(u,mat+.040),(v,mat+.040),(v,kop),(u,kop)],-.090,GLAS)
        if j<ruiten-1:
            for h,H in ((glas,mat),(mat+.040,kop)):
                K.doos(v,x+.020,h,H,-.110,-.060,HOUT)
            u=x+.020
    # Een ondiepe legplank voor de binnenzijde.
    K.doos(a,b,dorpel-.041,dorpel,-.227,-D,KOZIJN)

def ingang(K,s,l,r):
    a,b=l+.07,r-.07
    H=3.365
    t=s["raam_h_m"][1]
    K.doos(a,b,.976,1.008,-.190,0,V.HARD)
    for x in (l,b):K.doos(x,x+.070,1,t,-D,-.071,KOZIJN)
    K.doos(a,b,H,H+.067,-D,-.060,KOZIJN)
    K.doos(a,b,t-.060,t,-D,-.060,KOZIJN)
    K.doos((l+r)/2-.018,(l+r)/2+.018,H+.067,t-.060,-.142,-.088,HOUT)
    K.vel([(a,H+.067),(b,H+.067),(b,t-.06),(a,t-.06)],-.128,GLAS)
    k=Kader(K.B,K.p(0,0,-.174),K.a,K.b,K.c)
    V.blad(k,a,b,1.008,H,s.get('deurstand',0),1,True)

def gevels(B,lig,d,om,soort,kader,blok):
    s=d['seinhuis']
    h,H=s['raam_h_m']
    top=d['lijst_m'][0][1]
    p=Kader(B,(0,0,lig.peil),(1,0,0),(0,1,0),(0,0,1))
    hoeken={}
    binnen=[]
    for i,(u,v,naam) in enumerate(zip(om,om[1:]+om[:1],soort)):
        k,n=kader(B,lig,u,v)
        binnen.append(tuple(k.p(D*T,0,-D))[:2])
        naar=-1 if i in (1,5) else 1
        ramen=[(n/2+naar*a-b/2,n/2+naar*a+b/2,j) for a,b,j in s['raam_m'][naam]]
        deur=naam=="zuid"
        if deur:
            a,b=s['deur_m']
            ramen.append((n/2+a-b/2,n/2+a+b/2,0))
        wand(k,n,0,n,H,top)
        start=0
        voet=[(0,n)]
        for l,r,j in sorted(ramen):
            wand(k,n,start,l,h,H,.040 if l<.03 else D)
            start=r
            if not j:
                ingang(k,s,l,r)
                voet=[(0,l),(r,n)]
                continue
            st=s['pui_stijl_m']+DEKKING[naam]
            pui(k,s,l,r,st,j)
            for x,sign in ((l,1),(r,-1)):
                hoek=min(x,n-x)<.030
                profiel=post(k,n,x,sign,st,hoek)
                if hoek:hoeken.setdefault((i+(sign<0))%8,[]).append(profiel)
                else:p.plaat(profiel,h,H,KOZIJN)
        wand(k,n,start,n,h,H,.040 if n-start<.030 else D)
        for l,r in voet:
            wand(k,n,l,r,d["voet_m"],h)
            blok(k,l,r,d["voet_m"],d["plint_m"][0],d["plint_m"][1],V.HARD,T if not l else None,T if r==n else None)
            for m,a,b,diep in ((V.HARD,1,1.125,.018),(DONKER,1.125,1.159,.022)):
                plat(k).plaat([((D+dd)*T if x==0 else (n-(D+dd)*T if x==n else x),D+dd)
                    for x,dd in ((l,0),(r,0),(r,diep),(l,diep))],a,b,m)
    assert len(hoeken)==4
    for eerste,tweede in hoeken.values():
        # Eén kern, één omtrek en op elk van de twee gezichten zijn eigen glassponning.
        assert max(abs(u-v) for a,b in ((eerste[0],tweede[0]),(eerste[-1],tweede[-1])) for u,v in zip(a,b))<.00001
        p.plaat(eerste+tweede[-2:0:-1],h,H,KOZIJN)
    p.plaat(binnen,5.070,5.130,KALK)
    p.veeg(binnen,[(0,5.000),(.042,5.000),(.042,5.036),(.074,5.036),(.074,5.070),(0,5.070)],KOZIJN,dicht=True)

def werkbank(k,l,r):
    """Eiken bank op een paar geschoorde jukken, met gesloten boek en smalle lades."""
    for x in (l+.055,r-.115):
        for d in (.082,.585):
            k.doos(x,x+.06,0,.776,d,d+.056,DONKER)
            k.doos(x-.003,x+.063,0,.037,d-.003,d+.059,STAAL)
        k.doos(x,x+.06,.164,.214,.138,.585,HOUT)
    k.doos(l+.115,r-.115,.170,.209,.296,.356,DONKER)
    k.doos(l+.115,r-.115,.604,.776,.080,.609,DONKER)
    k.doos(l,r,.776,.818,.046,.701,HOUT)
    k.doos(l-.003,r+.003,.778,.808,.701,.714,KOZIJN)
    for i in range(3):
        a,b=l+.120+(r-l-.23)*i/3,l+.110+(r-l-.23)*(i+1)/3
        k.doos(a,b,.611,.768,.609,.647,KOZIJN)
        x=(a+b)/2
        for v in (x-.046,x+.046):
            k.stang((v,.695,.647),(v,.695,.684),.006,12,True,V.BESLAG)
        k.stang((x-.052,.695,.684),(x+.052,.695,.684),.008,12,True,V.BESLAG)
    for s in (-1,1):
        for d in (.111,.610):
            k.strip(((r if s<0 else l)+s*.085,.475),((r if s<0 else l)+s*.259,.617),
                    .037,d,d+.025,DONKER,True)
    # Gebonden register en een inktpot met deksel. Geen nummers of tekst overgenomen.
    a=(l+r)/2
    k.doos(a-.17,a+.17,.818,.825,.310,.589,DONKER)
    k.doos(a-.16,a+.16,.825,.855,.315,.582,KALK)
    k.doos(a-.17,a+.17,.855,.862,.310,.589,DONKER)
    k.doos(a-.17,a-.16,.825,.855,.310,.589,DONKER)
    k.doos(a+.28,a+.39,.818,.844,.355,.469,STAAL)
    k.stang((a+.335,.844,.412),(a+.335,.904,.412),.039,20,True,STAAL)
    k.stang((a+.335,.904,.412),(a+.335,.912,.412),.041,20,True,V.BESLAG)

def bediening(k,l,einde,rijk):
    """Losse proefopstelling voor de werkhouding. Geen verondersteld merk, opschriften of seinplan."""
    n=24 if rijk else 12
    rond=48 if rijk else 16
    jukken=(l,l+.693,einde-.067)
    for a in jukken:
        k.doos(a,a+.067,.048,.802,.185,.263,STAAL)
        k.doos(a,a+.067,.048,.802,.620,.698,STAAL)
        k.doos(a-.017,a+.084,0,.048,.155,.726,STAAL)
        k.doos(a-.006,a+.073,.728,.802,.263,.620,STAAL)
        k.doos(a,a+.067,.090,.139,.263,.620,STAAL)
    for a,b in zip(jukken,jukken[1:]):
        # Eindig tegen de poten. De doorlopende zijvlakken gaven zwarte rechthoeken op de jukken.
        k.doos(a+.067,b,.210,.257,.189,.259,STAAL)
        k.doos(a+.067,b,.270,.327,.630,.696,STAAL)
    k.doos(l-.016,einde+.016,.802,.839,.121,.762,DONKER)
    z=.839
    # Gemeenschappelijke as, lagerschalen en sleuven in de gebogen borgplaten.
    k.stang((l,.935,.533),(einde,.935,.533),.024,n,True,STAAL)
    for i in range(6):
        x=l+.128+(einde-l-.256)*i/5
        alpha=(-.22,.28,-.22,.28,.28,-.22)[i]
        k.doos(x-.065,x+.065,z,.877,.318,.743,STAAL)
        for t in (-1,1):
            u=x+t*.041
            # Een lagerbus om de doorlopende as. De voet blijft terug van de zichtbare uiteinden.
            k.doos(u-.011,u+.011,.877,.907,.493,.573,STAAL)
            asvlak=k.gedraaid(u)
            profiel=[(-.013,.0243),(-.013,.043),(-.011,.045),(.011,.045),
                     (.013,.043),(.013,.0243),(-.013,.0243)]
            ringen=[[(.533+straal*cos(2*pi*j/n),.935+straal*sin(2*pi*j/n),dwars)
                     for j in range(n)] for dwars,straal in profiel]
            for a,b in zip(ringen,ringen[1:]):
                for j in range(n):
                    asvlak.vlak([a[j-1],a[j],b[j],b[j-1]],V.BESLAG)
            for d in (.378,.683):
                k.stang((u,.877,d),(u,.888,d),.011,8,True,V.BESLAG)
            def rand(h,straal):
                a=-.535+1.07*h/n
                return (.533+straal*sin(a),1.011+straal*cos(a))
            buiten=[rand(h,.213) for h in range(n+1)]
            binnen=[rand(h,.190) for h in range(n+1)]
            k.gedraaid(u).plaat(buiten+binnen[::-1],-.009,.009,STAAL)
            for diepte,hoogte in (binnen[0],binnen[-1]):
                k.stang((u,.877,diepte),(u,hoogte,diepte),.010,n,True,STAAL)
        def p(h):return (x,.935+h*cos(alpha),.533+h*sin(alpha))
        k.stang(p(0),p(.455),.018,n,True,STAAL)
        k.stang(p(.455),p(.476),.026,n,True,V.BESLAG)
        k.stang(p(.476),p(.601),.023,n,True,DONKER)
        k.stang(p(.601),p(.612),.019,n,True,V.BESLAG)
    # Een vrijstaand kastje met ronde vensters en twee bellen achter het frame.
    for a in (l+.14,einde-.19):k.doos(a,a+.05,z,1.296,.132,.224,DONKER)
    k.doos(l+.075,einde-.075,1.334,1.757,.086,.293,HOUT)
    for h in (1.296,1.757):k.doos(l+.057,einde-.057,h,h+.038,.074,.314,KOZIJN)
    for i in range(4):
        x=l+.24+(einde-l-.48)*i/3
        k.doos(x-.123,x+.123,1.354,1.733,.293,.311,DONKER)
        k.stang((x,1.611,.311),(x,1.611,.335),.084,rond,True,V.BESLAG)
        k.stang((x,1.611,.335),(x,1.611,.338),.067,rond,True,KALK)
        if rijk:
            for j in range(13):
                a=(j-6)*pi/9
                def streep(straal):
                    return (x+straal*sin(a),1.611+straal*cos(a))
                k.strip(streep(.052 if j%3==0 else .056),streep(.062),.0018,.338,.339,STAAL,True)
        k.strip((x-.026,1.650),(x+.007,1.601),.006,.338,.340,STAAL,True)
        k.stang((x,1.611,.340),(x,1.611,.343),.005,n,True,V.BESLAG)
        k.stang((x,1.425,.311),(x,1.425,.348),.023,n,True,STAAL)
        k.stang((x,1.425,.348),(x,1.425,.374),.032,n,True,V.BESLAG)
    for x in (l+.294,einde-.294):
        k.stang((x,1.795,.174),(x,1.939,.174),.009,n,True,STAAL)
        # Doorlopend omgeslagen klokprofiel met een holle binnenzijde en een zichtbare klepel.
        doorsnede=[(.009,1.912),(.032,1.900),(.053,1.883),(.072,1.855),
                   (.077,1.850),(.083,1.850),(.083,1.855),(.078,1.859),
                   (.065,1.879),(.051,1.896),(.036,1.910),(.018,1.918),(.009,1.918)]
        hoeken=[(cos(2*pi*j/rond),sin(2*pi*j/rond)) for j in range(rond)]
        ringen=[[(x+straal*a,h,.174+straal*b) for a,b in hoeken] for straal,h in doorsnede]
        for laag,hoog in zip(ringen,ringen[1:]):
            for j in range(rond):
                k.vlak([laag[j-1],hoog[j-1],hoog[j],laag[j]],V.BESLAG)
        k.stang((x,1.836,.174),(x,1.852,.174),.015,n,True,V.BESLAG)

def inrichting(B,lig,s):
    z=lig.peil+1
    k=Kader(B,(s['x_m'][1]-D,0,z),(0,1,0),(0,0,1),(-1,0,0))
    rijk=not getattr(B,'web',False)
    if s.get('bediening',True):bediening(k,55.045,56.610,rijk)
    werkbank(k,58.260,59.978)
    x,y=17.986,59.168
    p=Kader(B,(x,y,z),(1,0,0),(0,1,0),(0,0,1))
    # Kruk met schuine poten en een kruis van sporten.
    for s in (-1,1):
        for t in (-1,1):
            p.stang((s*.128,t*.128,.005),(s*.093,t*.093,.48),.019,16,True,DONKER)
            p.stang((s*.128,t*.128,0),(s*.128,t*.128,.024),.023,16,True,STAAL)
        p.stang((s*.114,-.114,.188),(s*.114,.114,.188),.012,12,True,HOUT)
        p.stang((-.114,s*.114,.189),(.114,s*.114,.189),.012,12,True,HOUT)
    p.stang((0,0,.469),(0,0,.517),.207,48 if rijk else 20,True,HOUT)
    p.stang((0,0,.517),(0,0,.522),.201,48 if rijk else 20,True,DONKER)

def bouw(B,lig,d,om,soort,kader,blok):
    gevels(B,lig,d,om,soort,kader,blok)
    s=d['seinhuis']
    if s.get('inrichting',True):inrichting(B,lig,s)
