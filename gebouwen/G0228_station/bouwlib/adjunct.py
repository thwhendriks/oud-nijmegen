"""B8-03. De adjunct-chef en de twee K's aan het uiteinde van de dienstgang.

1935, NA 4.RGD 983.3. Twee K's op HUA 959-3203. De werkplek blijft een
proefopstelling. Het gevelopschrift uit 1895 geeft geen latere kamerindeling.
"""
from .geo import Stelsel, houtrichting
from . import chef, garderobe as hout, noorddienst as gang, muurkasten as kast, telegraaf
from .garderobe import EIK, LICHT, DONKER, BESLAG


def plan(p):
    if p.data["adjunct"]["aan"]:
        oud,=(d for d in p.data["kamers"]["kamer"] if
              d["naam"]=="souschefs" and d["laag"]=="begane_grond")
        oud["in_plaats_van"]="adjunct"


def binnen(p,x,y,z):
    c=p.data["adjunct"]
    e=.00003
    west=p.data["chef"]["x_m"][1] if y<=8.13+e else p.data["perrongang"]["x_m"][1]-.034
    return (west-e<=x<=c["noordwand_m"]+e
            and 7.97-e<=y<=15.13+e and p.z-.08-e<=z<=p.data["chef"]["balklaag_m"][1]+e)


def kastvak(B,c,i,z,fijn,hoek):
    """Het Nijmeegse timmerwerk van de chef een kwartslag gedraaid.

    De deuren houden hun echte dikte en de vaste sponning. Alleen de breedte
    van de drie plankenvelden en hun diepte volgen de beschikbare ruimte.
    """
    west,l,r,oost=c["vakken_m"][i]
    front=c["kastfront_m"]
    rug,neg=8.29,9.24
    a,d=kast.VAKKEN[i][:2]
    u,v=a+oost-r,a+oost-l
    w=kast.Werk(z,fijn)
    kast.kozijn(w,i,u,v)
    kast.deur(w,i,u,v,-1 if i==0 else 1,hoek)
    kast.binnenwerk(w,i,a,a+oost-west)
    for groep,mat,vlakken in w.delen:
        # Alle drie plintstukken komen uit één profiel, ook het stuk over de middenwand.
        hoogte=max(q[2] for vlak in vlakken for q in vlak)-z
        if groep.startswith("kozijn") and .12<=hoogte<.15:
            continue
        def punt(x,y,z):
            if groep.startswith("stelling"):
                b=rug+(x-kast.VOERING)*(neg-rug)/(kast.NEGGE-kast.VOERING)
            else:
                b=front+x-kast.FRONT
                if groep.startswith("kozijn") and abs(y-d)<.000001:
                    y=a+oost-west
            return (oost-(y-a),b,z)
        for vlak in vlakken:
            pts=[punt(*q) for q in vlak]
            if groep.startswith("kozijn") and all(abs(q[1]-front)<.00001 for q in pts):
                # De achterkanten van een opgelegde lijst vallen exact op de vaste voorzijde.
                if min(q[0] for q in pts)<l-.00001 or max(q[0] for q in pts)>r+.00001:
                    continue
            if mat in ("ijzer","beslag") and all(abs(q[1]-front)<.00001 for q in pts):
                # De verborgen voet van paumelle en rozet ligt al tegen hout of schild.
                A,C,D=pts[:3]
                if (C[2]-A[2])*(D[0]-A[0])-(D[2]-A[2])*(C[0]-A[0])<0:
                    continue
            B.vlak(mat,pts)
    # Gepleisterde koppen en latei. Een doorlopende houten vloer tot aan het kozijn.
    hoog=z+kast.DAG+kast.STIJL
    for m,n in ((west,l),(r,oost)):
        B.doos("kalk",m,neg,z,n,front,hoog)
    for m,n in ((l,l+kast.STIJL),(r-kast.STIJL,r)):
        B.doos(LICHT,m,neg,z,n,front-.112,z+kast.DAG)
    B.doos(LICHT,l,neg,z+kast.DAG,r,front-.112,hoog)
    hout._vloer(B,west,oost,rug,front,z)
    B.doos("kalk",west,rug,hoog,oost,front,hoog+.13)


def kastwand(B,c,z,top,fijn):
    """Eén zichtvlak op de afgewerkte wand, met dezelfde bies en druk als de zijwand."""
    l,r=c["x_m"]
    y=c["kastfront_m"]
    st=Stelsel((0,y,0),(0,1,0))
    k=z+kast.DAG+kast.STIJL
    a,b=c["vakken_m"]
    velden=((l,a[1]-.054),(a[2]+.054,b[1]-.054),(b[2]+.054,r))
    def vlak(u,v,h,H):
        B.vlak(chef.BEHANG,[st.p(-x,t) for x,t in ((v,h),(u,h),(u,H),(v,H))])
    for u,v in velden:
        # Aansluiting tegen de twee zijplinten. De rechter muur ligt 2 mm naar binnen.
        i=u+.034 if u==l else u
        j=v-.036 if v==r else v
        B.sdoos(st,DONKER,-j,-i,z,z+.130,0,.019)
        B.sdoos(st,LICHT,-j,-i,z+.130,z+.146,0,.025)
        B.sdoos(st,LICHT,-j+(.005 if v==r else 0),-i-(.005 if u==l else 0),z+.146,z+.149,0,.025)
        vlak(u,v,z+.149,k+.083)
        vlak(u+(.010 if u!=l else 0),v-(.010 if v!=r else 0),k+.083,k+.100)
    vlak(l,r,k+.100,top)
    for h in (top-.42,top-.375):
        B.sdoos(st,"chefdruk",-r,-l,h,h+.012,0,.002)
    if fijn:
        n=round((r-l)/.45)
        for i in range(n):
            x=l+(r-l)*(i+.5)/n
            for j in range(8):
                h=z+1.79+.45*j
                if h-.077<k+.100 and not any(u+.061<x<v-.061 for u,v in velden):
                    continue
                for d in (-.032,.032):
                    B.vlak("chefdruk",[st.p(-x+d+du,h+dh,.0015) for du,dh in
                                      ((0,-.077),(.021,0),(0,.077),(-.021,0))])


def _schil(B,p,c,fijn):
    d=p.data["perrongang"]
    l,r=c["x_m"]
    g=d["x_m"][1]
    a,b=c["kastfront_m"],d["y_m"][1]
    z=p.z
    h,t=p.data["chef"]["balklaag_m"]
    u,v=d["adjunct_m"]
    hout._vloer(B,l,r,a,b,z)
    B.doos("kalk",l,8.29,h,r,b,t)
    # De kastwand tot aan de post. Sluit aan op het einde van de achterwand van de chef op x 27,63.
    merk=B.merk()
    B.doos("kalk",g,8.13,z,r,8.29,t)
    B.doos("kalk",27.63,7.97,z,r,8.13,t)
    B.doos("kalk",g,8.29,z,l,a,t)
    B.doos("kalk",r,7.97,z,c["noordwand_m"],b,t)
    B.doos("kalk",c["vakken_m"][0][3],8.29,z,c["vakken_m"][1][0],a,z+kast.DAG+kast.STIJL+.13)
    for i,hoek in enumerate(c["kast_graden"]):
        kastvak(B,c,i,z,fijn,hoek)
    hoog=z+kast.DAG+kast.STIJL+.13
    B.doos("kalk",l,8.29,hoog,r,a,h)
    # De pleister op x=g is al van de gang. Ook op het kastfront nergens dubbele huid.
    def contact(m,vlak):
        return m=="kalk" and (all(abs(q.x-g)<.00001 for q in vlak)
                            or all(abs(q.y-a)<.00001 for q in vlak))
    B.v[merk:]=[(m,vlak) for m,vlak in B.v[merk:] if not contact(m,vlak)]
    kastwand(B,c,z,h,fijn)
    # Verwijder het kale zichtvlak achter behang. De gang levert uitsluitend de pleister buiten.
    i=B.merk()
    telegraaf.zijdeur(B,p,l,g,u,v,a,b,c["graden"],fijn)
    B.v[i:]=[(m,q) for m,q in B.v[i:] if m!="kalk" or not all(abs(w.x-l)<.00001 for w in q)]
    zij=B.merk()
    st=Stelsel((l,0,0),(1,0,0))
    B.vlak(chef.BEHANG,[st.p(y,w) for y,w in ((u,z+2.39),(v,z+2.39),(v,h),(u,h))])
    for m,n,j,k in ((a,u,a,u-.064),(v,b,v+.064,b-.047)):
        B.vlak(chef.BEHANG,[st.p(y,w) for y,w in ((m,z),(n,z),(n,h),(m,h))])
        chef._hout(B,st,j,k,z,1.50,fijn)
    st=Stelsel((r-.002,b,0),(-1,0,0))
    begin=B.merk()
    chef._wandvak(B,st,0,b-a,z,h,fijn)
    # Het laatste stukje van de zijplint moet tot de kastwand doorlopen.
    for mat,pts in B.v[begin:]:
        if mat in (DONKER,EIK,LICHT,"lijst"):
            for q in pts:
                if abs(q.y-a-.010)<.00001:q.y=a
    # Geen verborgen eindkoppen van de zijlijsten op het behang van de kastwand.
    B.v[zij:]=[(m,q) for m,q in B.v[zij:] if not all(abs(w.y-a)<.00001 for w in q)]
    # Eén perronvak, met het buitenste glas en kozijn uit de bestaande schil.
    x,_,vak=gang.vak(p,4)
    open_deur=any(abs(q[0]-x)<.001 and any(q[1:]) for q in vak["open"])
    m,n=gang.perronvak(B,p,4,l,r,b,h,open_deur)
    st=Stelsel((0,b-.002,0),(0,-1,0))
    chef._wandvak(B,st,l,m,z,h,fijn,.033)
    chef._wandvak(B,st,n,r,z,h,fijn,.005)
    gang.omlijst(B,l,r,a,b,h)
    if c["lamp"]:
        gang.lamp(B,(l+r)/2,12.12,h,fijn)


def werkplek(B,z,fijn):
    """Schrijftafel met lade, bureauonderlegger en een losse houten stoel."""
    l,r,a,b=29.74,30.77,11.62,13.43
    h=z+.788
    hout._profiel(B,EIK,[hout._hoekig(l+i,r-i,a+i,b-i,h+t,.032)
                        for i,t in ((.009,-.058),(0,-.045),(0,-.012),(.009,0))])
    for x in (l+.092,r-.092):
        for y in (a+.105,b-.105):
            hout._profiel(B,EIK,[hout._hoekig(x-d,x+d,y-d,y+d,z+t,k)
                           for t,d,k in ((0,.036,.004),(.055,.036,.004),(.069,.031,.009),
                                         (.547,.042,.011),(.584,.042,.002),(.730,.042,.002))])
        B.doos(EIK,x-.025,a+.147,z+.625,x+.025,b-.147,z+.730)
    for y in (a+.105,b-.105):
        B.doos(EIK,l+.134,y-.018,z+.141,r-.134,y+.018,z+.184)
        B.doos(EIK,l+.134,y-.025,z+.566,r-.134,y+.025,z+.730)
    st=Stelsel((l+.067,b,0),(-1,0,0))
    for k in (.157,1.26):
        B.sdoos(st,DONKER,k,k+.392,z+.548,z+.624,-.805,0,True)
        B.sdoos(st,"lijst",k,k+.392,z+.548,z+.715,0,.026,True)
        if fijn:
            hout._lijst(B,st,k+.010,k+.382,z+.559,z+.703,EIK,[(0,.026),(.008,.035),(.021,.026)])
        for u in (k+.115,k+.277):
            B.staaf("messing",st.p(u,z+.63,.026),st.p(u,z+.63,.058),.009,10)
        B.staaf(BESLAG,st.p(k+.105,z+.63,.058),st.p(k+.287,z+.63,.058),.008,12)
    B.doos(DONKER,l+.051,12.06,h,l+.629,12.94,h+.008)
    B.doos("papier",l+.108,12.24,h+.008,l+.492,12.52,h+.011)
    n=36 if fijn else 12
    B.staaf(EIK,(l+.211,12.565,h+.013),(l+.382,12.636,h+.013),.005,n)
    B.staaf(BESLAG,(l+.211,12.565,h+.013),(l+.201,12.561,h+.013),.0054,n)
    B.staaf("messing",(l+.201,12.561,h+.013),(l+.192,12.557,h+.013),.003,n)
    B.staaf("inkt",(l+.192,12.557,h+.013),(l+.187,12.555,h+.013),.001,n)
    B.doos("lijst",l+.727,12.213,h,l+.920,12.780,h+.031)
    for y in (12.291,12.698):
        profiel=[(.031,.035),(.035,.040),(.091,.040),(.098,.038),(.108,.029),(.111,.026),
                 (.116,.026),(.117,.028),(.119,.029),(.123,.029),(.124,.028),(.133,.028),(.137,.024)]
        for (z0,r0),(z1,r1) in zip(profiel,profiel[1:]):
            B.ring("inkt" if z0<.116 else "messing",l+.824,y,r0,h+z0,r1,h+z1,n)
        B.schijf("messing",l+.824,y,.024,h+.137,n)
    chef._stoel(B,29.24,12.53,z,1,fijn)


def kamer(B,p):
    c=p.data["adjunct"]
    if not c["aan"]:
        return
    vorige=B.v
    B.kies("adjunct")
    fijn=B.rijk and B.detail>1
    _schil(B,p,c,fijn)
    if c["meubels"]:
        werkplek(B,p.z,fijn)
    B.v[:]=houtrichting(B.v)
    B.v=vorige
