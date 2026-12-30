"""Onder de buffetten, B3-08. Twee steunpunten in de fundering van 959-3202.

De voorlopige onderbreking in de ring dient alleen om de uitstap te meten.
De onderbouw krijgt hier geen keldervloer, kamer of toegangsdeur.
"""
from math import acos, sin, cos, pi, radians


def _steun(B,x,y,b,d,z,top,randvloer):
    """Lijnmaten op de schacht. Versnijdingen bij de voet en de dekplaat zijn analogie."""
    def rand(uit,h):
        # De voorzijde van de bovenste deksteen stopt onder het eigen vloerdeel.
        voor=y-d/2-uit
        if h>=top-.145:
            voor=max(voor,randvloer)
        a,boven=x-b/2-uit,y+d/2+uit
        e=x+b/2+uit
        return [(a,voor,h),(e,voor,h),(e,boven,h),(a,boven,h)]

    lagen=[(z-.46,.14,"hardsteen"),(z-.245,.14,"hardsteen"),(z-.245,.082,"hardsteen"),
           (z,.082,"natuursteen"),(z,0,"natuursteen"),(top-.248,0,"baksteen"),
           (top-.145,.073,"natuursteen"),(top-.145,.09,"natuursteen"),(top,.09,"hardsteen")]
    if B.rijk and B.detail>1:
        lagen[4:5]=[(z,.046,"natuursteen"),(z+.07,.046,"natuursteen"),(z+.119,0,"natuursteen")]
        lagen[-1:]=[(top-.025,.09,"hardsteen"),(top,.074,"hardsteen")]
    vorige=None
    for h,uit,mat in lagen:
        nu=rand(uit,h)
        if vorige:
            for i in range(4):
                if i==1 and vorige[0][1:]==nu[0][1:]:
                    continue
                B.vlak(mat,[vorige[i-1],vorige[i],nu[i],nu[i-1]])
        else:
            B.vlak(mat,nu[::-1])
        vorige=nu
    B.vlak("hardsteen",vorige)


def bouw(B,p):
    k=p.data["kelder_iii"]
    v=k["buffetvoet"]
    if not k["aan"] or not v["aan"]:
        return
    y0=p.data.get("buffetkamer",{}).get("y_m",[11.57])[0]
    for i,maat in enumerate(v["steunen_m"]):
        _steun(B,*maat,k["peilen_m"][0],p.z-.08,y0 if not i else 0)


def meetstand(B,p):
    """Alleen bij proefstand. Buitenboog vervangt die van B3-05 met dezelfde twee eindpunten.

    Snijlijnen op de buiten- en binnenstraal. De proefhoogte is bruto,
    voordien is geen aftrek gedaan voor een boventrede of stortbord.
    """
    k=p.data["kelder_iii"]
    v=k["buffetvoet"]
    x,y,r=k["ring_m"]
    e,a,b=k["grenzen_m"][1:]
    z,dek=k["peilen_m"]
    onder=z+v["bruto_m"]
    binnen=v["binnen_m"]
    links,rechts=map(radians,v["sector_graden"])
    grens=acos((x-e)/r)
    if not (pi-grens < links < rechts < pi+grens and z<onder<dek and 0<binnen<r):
        raise ValueError("De meetsector valt buiten de projectie van B3-05")
    def punt(u,straal=r):
        return x+straal*cos(u),y+straal*sin(u)
    def wang(u,v,a=z,b=dek):
        B.vlak("baksteen",[(*u,a),(*v,a),(*v,b),(*u,b)])
    wang((e,b),punt(pi-grens))
    wang(punt(pi+grens),(e,a))
    for l,h,laag in ((pi-grens,links,z),(links,rechts,onder),(rechts,pi+grens,z)):
        n=max(1,round((h-l)/(2*grens)*(48 if B.rijk and B.detail>1 else 18)))
        for j in range(n):
            u,vv=l+(h-l)*j/n,l+(h-l)*(j+1)/n
            wang(punt(u),punt(vv),laag)
            if laag==onder:
                B.vlak("natuursteen",[(*q,onder) for q in
                       (punt(vv),punt(u),punt(u,binnen),punt(vv,binnen))])
                wang(punt(vv,binnen),punt(u,binnen),onder)
    wang(punt(links),punt(links,binnen),z,onder)
    wang(punt(rechts,binnen),punt(rechts),z,onder)
