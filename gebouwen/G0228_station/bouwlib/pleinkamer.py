"""B3-03. Kleine kamer tussen de werkvloer en de woningtrap.

HUA 959-3203, twee openingen en één ondiep vak. Functie onbekend.
Paneelwerk, bovenstof en scharnierzijden vervangbaar. Geen nieuwe woonroute.
"""
from . import geo,kamers,muurkasten as hout
NAAM="pleinkamer"
OPTIES=dict(aan=True,betrouwbaarheid="C",graden=[0,0],vak=True,bovenstof=True)
W,O,V,A=-44.400,-41.100,2.3596,4.680
G=2.2596
Z,H,T=.640,6.026,6.220
X=-42.820
BUFFET,TRAP=-43.440,3.416
U,VAK=-41.835,.737
EIK,DONKER="eiken_licht","eiken_donker"
BESLAG="beslag"
PLEISTER="kalk"


def omtrek(B):
    """Plankenvloer, paneelstroken en plafond. Vaste westwand blijft bij Z-01."""
    b=B.doos
    for i in range(20):
        x=W+(O-W)*i/20
        b("planken_"+str((i*7+i//4)%3),x,V,Z-.026,x+(O-W)/20,A,Z)
    b(PLEISTER,W,V,H,O,A,T)
    b(PLEISTER,O,V,Z,O+.150,A,T)
    for l,r in ((V,TRAP-.410),(TRAP+.410,A)):
        b(PLEISTER,W,l,Z,W+.020,r,H)
    b(PLEISTER,W,TRAP-.410,Z+.015+hout.DAG+hout.STIJL,W+.020,TRAP+.410,H)
    # Achterwand in twee trappen. Grotere breedte aan de buffetkant.
    top=Z+.015+hout.DAG+hout.STIJL
    for l,r,half in ((A,4.794,.4575),(4.794,4.960,.551)):
        for a,d in ((W,BUFFET-half),(BUFFET+half,U-VAK/2),(U+VAK/2,O)):
            b(PLEISTER,a,l,Z,d,r,top)
    b(PLEISTER,W,A,top,O,4.96,T)
    b("hardsteen",BUFFET-.4575,A,Z-.026,BUFFET+.4575,4.794,Z+.015)
    b("hardsteen",BUFFET-.551,4.794,Z-.026,BUFFET+.551,4.960,Z+.015)
    b("hardsteen",W-.090,TRAP-.410,Z-.026,W+.036,TRAP+.410,Z+.015)
    # Schilderwerk aan de buffetzijde, met zichtbare binnennegge.
    for x in (BUFFET-.551,BUFFET+.4575):
        b(EIK,x,4.794,Z+.015,x+.0935,4.819,top)
    b(EIK,BUFFET-.551,4.794,top-.036,BUFFET+.551,4.819,top)


def wand(B,o,n,breed):
    st=geo.Stelsel(o,n)
    for mat,h,H_,d in [(DONKER,0,.120,.029),(EIK,.120,.150,.033),
             ("wandverf",.150,1.00,.014),(DONKER,1,1.027,.023),(EIK,1.027,1.057,.042),
             ("kalk",H-Z-.160,H-Z-.128,.032),("kalk",H-Z-.128,H-Z-.042,.055),
             ("kalk",H-Z-.042,H-Z,.102)]:
        B.sdoos(st,mat,0,breed,h,H_,0,d,rug=True)
    n=max(1,round(breed/.465))
    for j in range(n):
        l,r=breed*j/n,breed*(j+1)/n
        B.sdoos(st,"wandverf",l,l+.026,.15,1,.014,.025,rug=True)
        for h in (.18,.935):
            B.sdoos(st,"wandverf",l+.026,r,h,h+.033,.014,.025,rug=True)
        if B.detail>1 and B.rijk:
            B.sdoos(st,"wandverf",l+.050,r-.024,.237,.911,.014,.018,rug=True)


def venster(B,p,bovenstof):
    b=B.doos
    a,d=X-.80,X+.80
    for l,r in ((W,a),(d,O)):b(PLEISTER,l,G,Z,r,V,H)
    b(PLEISTER,a,G,Z,d,V,1.542)
    b(PLEISTER,a,G,5.183,d,V,H)
    b(EIK,a-.075,G,1.542,d+.075,V+.081,1.5807)
    b(DONKER,a-.051,V,1.518,d+.051,V+.060,1.542)
    for x in (a-.070,d):
        b("kozijn_licht",x,V,1.581,x+.070,V+.027,5.1828)
        b(EIK,x+.007,V+.027,1.581,x+.022,V+.033,5.1828)
    b("kozijn_licht",a-.070,V,5.1828,d+.070,V+.027,5.268)
    for x in (a,d-.100):b("raamhout",x,G,1.5807,x+.100,G+.024,5.1828)
    for z,t in ((1.5807,1.7436),(3.717,3.8894),(5.0966,5.1828)):
        b("raamhout",a+.100,G,z,d-.100,G+.024,t)
    for z,t in ((1.7436,3.717),(3.8894,5.0966)):
        b("raamhout",X-.045,G,z,X+.045,G+.024,t)
    # Bestaande plooimethode. Alleen de bovenruiten krijgen een korte tweede baan.
    st=geo.Stelsel((d,G,0),(0,1,0))
    for l,r in ([(1.591,2.665),(3.8894,5.152)] if bovenstof else [(1.591,2.665)]):
        kamers._doek(B,st,.013,1.587,l,r,.050,p.data["kamers"]["vitrage"]["plooi_m"],not B.rijk)
        for x in (a+.030,d-.030):
            b("ijzer",x-.007,G+.021,r-.009,x+.007,G+.062,r+.009)
        B.staaf("beslag",(a+.027,G+.056,r),(d-.027,G+.056,r),.007,8)


def vak(B,aan):
    """Het oude smalle teken eindigt in een ondiepe nis, zonder achterdeur."""
    b=B.doos
    l,r=U-VAK/2,U+VAK/2
    top=Z+.015+hout.DAG+hout.STIJL
    if not aan:
        b(PLEISTER,l,A,Z,r,4.96,top)
        return
    for a,d in ((-42.55,-42.515),(-41.175,-41.140)):
        b(EIK,a,4.960,Z,d,5.560,Z+2.42)
    b(DONKER,-42.515,5.507,Z,-41.175,5.560,Z+2.42)
    b(EIK,-42.515,4.960,Z,-41.175,5.507,Z+.046)
    b(EIK,-42.515,4.960,Z+2.375,-41.175,5.507,Z+2.42)
    b(DONKER,-42.515,4.960,top,-41.175,5.046,Z+2.375)
    for a,d in ((-42.515,l),(r,-41.175)):
        b(DONKER,a,4.96,Z+.046,d,5.046,top)
    # Aparte dichte deur. Een doorlopende plaat achter de twee verhoogde spiegels.
    b(EIK,l,A,Z,r,4.96,Z+.046)
    for x in (l,r-.045):
        b(EIK,x,A,Z+.046,x+.045,A+.102,top)
    b(EIK,l+.045,A,top-.061,r-.045,A+.102,top)
    b("wandverf",l+.045,A+.031,Z+.046,r-.045,A+.054,top-.061)
    for x in (l+.045,r-.114):b(EIK,x,A-.002,Z+.046,x+.069,A+.031,top-.061)
    for h,t in ((.046,.164),(1.028,1.130),(2.093,top-Z-.061)):
        b(EIK,l+.114,A-.002,Z+h,r-.114,A+.031,Z+t)
    for h,t in ((.181,1.009),(1.149,2.074)):
        b("wandverf",l+.134,A+.020,Z+h,r-.134,A+.031,Z+t)
    b(BESLAG,l+.063,A-.007,Z+.938,l+.099,A-.002,Z+1.114)
    B.staaf(BESLAG,(l+.081,A-.008,Z+1.08),(l+.081,A-.058,Z+1.08),.011,10)
    B.staaf(BESLAG,(l+.081,A-.055,Z+1.08),(l+.177,A-.055,Z+1.08),.012,10)
    for h in (.394,.832,1.27,1.708):
        b(EIK,-42.515,5.046,Z+h,-41.175,5.507,Z+h+.027)


def portaal(B,i,hoek):
    """Herbruik het Nijmeegse timmerwerk van B7-03, inclusief pen, kruk en paumelles."""
    z=Z+.015
    l,r,s=((-.4575,.4575,-1) if i==0 else (-.410,.410,1))
    w=hout.Werk(z,B.detail>1 and B.rijk)
    w.groep="kozijn"
    f=hout.FRONT
    rug=f-(.112 if i==0 else .110)
    for a,d in ((l,l+hout.STIJL),(r-hout.STIJL,r)):
        w.blok(EIK,rug,f,a,d,0,hout.DAG)
    w.blok(EIK,rug,f,l,r,hout.DAG,hout.DAG+hout.STIJL)
    for a in (l+hout.STIJL,r-hout.STIJL-.016):
        w.blok(DONKER,f-.091,f-.049,a,a+.016,0,hout.DAG-.016)
    w.blok(DONKER,f-.091,f-.049,l+hout.STIJL,r-hout.STIJL,hout.DAG-.016,hout.DAG)
    for a in (l-.054,r-.041):
        w.blok(EIK,f,f+.022,a,a+.095,0,hout.DAG+hout.STIJL)
        w.blok(DONKER,f+.022,f+.029,a+.008,a+.021,.107,hout.DAG+hout.STIJL)
    w.blok(EIK,f,f+.022,l-.054,r+.054,hout.DAG+hout.STIJL,hout.DAG+hout.STIJL+.083)
    w.blok(DONKER,f,f+.031,l-.064,r+.064,hout.DAG+hout.STIJL+.083,hout.DAG+hout.STIJL+.100)
    hout.deur(w,i,l,r,s,hoek)
    # Tweede kruk aan de andere zijde van het blad, met doorgaande stift.
    w.asdeur=(l+hout.STIJL if s==1 else r-hout.STIJL,s,hout.cos(hout.radians(hoek)),hout.sin(hout.radians(hoek)))
    w.groep='blad'+str(i)
    k=r-l-2*hout.STIJL-.056
    w.blok(BESLAG,-.049,-.046,k-.020,k+.020,.953,1.129)
    w.draai(BESLAG,0,(0,k,1.076),[(-.101,.012),(-.088,.010),(-.053,.011),(-.049,.017)])
    w.draai(BESLAG,1,(-.094,k,1.076),[(-.118,.008),(-.108,.011),(-.092,.008),(0,.011)])
    def wereld(x,y,h):
        return (BUFFET+y,A-(x-f),h) if i==0 else (W+.02+x-f,TRAP+y,h)
    for tag,mat,vl in w.delen:
        for v in vl:B.vlak(mat,[wereld(*punt) for punt in v])


def kamer(B,p,zonder=()):
    m=p.data.setdefault(NAAM,dict(OPTIES))
    oud=next(d for d in p.data["kamers"]["kamer"] if d["naam"]=="kamer aan het plein")
    if m["aan"]:oud["in_plaats_van"]=NAAM
    else:oud.pop("in_plaats_van",None)
    oud["eigen_vitrage"]=m["aan"] and NAAM not in zonder
    if not oud["eigen_vitrage"]:return
    assert abs(p.z-Z)<.0001
    # In de lage detaillering kan de gevel van A5.4 met de stof ontbreken.
    from . import kapsalon
    kapsalon._stoffen(dict(vitrage=[.50,.48,.42],rood=[.33,.025,.02]))
    vorige=B.v
    B.kies(NAAM)
    omtrek(B)
    venster(B,p,m["bovenstof"])
    vak(B,m["vak"])
    for o,n,b in (((O,A,Z),(-1,0,0),A-V),((O,V,Z),(0,1,0),O-W),
        ((W+.02,V,Z),(1,0,0),TRAP-.47-V),((W+.02,TRAP+.47,Z),(1,0,0),A-TRAP-.47)):
        wand(B,o,n,b)
    for i,h in enumerate(m["graden"]):portaal(B,i,h)
    B.v[:]=geo.houtrichting(B.v)
    B.v=vorige
