"""B3-07, fundering aan de perronzijde onder III. Geen bevloering of toegang.

Binnen de bestaande zaalassen. In A–B liggen de geprojecteerde koppen naast
de snijlijn. De drie bogen onder de perronmuur lopen dwars op de kelderbogen.
"""
from .geo import boogpunten

MUUR, STEEN, LAAG = "baksteen", "hardsteen", "natuursteen"


def _wand(B, x, e, y, eind, z, dek, boven, aanzetten):
    """Eén doorlopend voorkantprofiel inclusief de uitkragingen van de twee bogen."""
    pad=[(x,y)]
    for hart, breed, punt in aanzetten:
        l,r=hart-breed/2,hart+breed/2
        pad.extend(((l,y),(l,punt),(r,punt),(r,y)))
    pad.append((e,y))
    for (a,b,mat) in ((z,z+.135,LAAG),(z+.135,dek-.125,MUUR),(dek-.125,dek,LAAG)):
        for u,v in zip(pad,pad[1:]):
            B.vlak(mat,[(*u,a),(*v,a),(*v,b),(*u,b)])
    # Onder- en bovenvlak raken de buitenste zijden van de vloer en het plafond van B3-05.
    for u,v in ((x,e),(e,x)):
        h=z-.46 if u==x else boven
        B.vlak(MUUR,[(u,y,h),(u,eind,h),(v,eind,h),(v,y,h)])
        B.vlak(MUUR,[(u,y,z-.46),(u,y,boven),(u,eind,boven),(u,eind,z-.46)][::1 if u==x else -1])
    B.vlak(MUUR,[(e,eind,z-.46),(x,eind,z-.46),(x,eind,boven),(e,eind,boven)])


def _kop(B,x,y,begin,breed,diep,hals,z,dek):
    """Metselwerk met een smalle verbinding naar de dwarsmuur, getrapte voet in doorsnede."""
    def rand(extra):
        l,r=x-breed/2-extra,x+breed/2+extra
        a,b=y-diep/2-extra,y+diep/2+extra
        c,d=x-hals/2-extra,x+hals/2+extra
        return [(c,begin),(d,begin),(d,a),(r,a),(r,b),(l,b),(l,a),(c,a)]
    vorig=None
    for marge,voet,top,mat in ((.12,z-.46,z-.23,STEEN),(.065,z-.23,z,LAAG),
                               (0,z,dek-.115,MUUR),(0,dek-.115,dek,LAAG)):
        nu=rand(marge)
        for j in range(1,len(nu)):
            a,b=nu[j],nu[(j+1)%len(nu)]
            B.vlak(mat,[(*a,voet),(*b,voet),(*b,top),(*a,top)])
            if vorig and vorig!=nu:
                u,v=vorig[j],vorig[(j+1)%len(nu)]
                B.vlak(mat,[(*u,voet),(*v,voet),(*b,voet),(*a,voet)])
        vorig=nu
    # Afdekking van de uitstekende schouders naast de onderslag.
    for a,b in ((x-breed/2,x-hals/2),(x+hals/2,x+breed/2)):
        B.vlak(LAAG,[(a,y-diep/2,dek),(b,y-diep/2,dek),(b,y+diep/2,dek),(a,y+diep/2,dek)])


def _boogwand(B,x,e,y,buiten,z,zaal,assen):
    """Drie gemetselde segmentbogen. De zijkanten onder de geboorten staan op de versnijdingen."""
    onderkant=.45  # perrongevel.ONDER
    def dam(a,b):
        for marge,voet,top,mat in ((.135,z-.46,z-.245,STEEN),(.068,z-.245,z,LAAG),(0,z,onderkant,MUUR)):
            B.doos(mat,max(x,a-marge),y,voet,min(e,b+marge),buiten,top)
    links=x
    for as_,breed,onder,pijl in assen:
        l,r=as_-breed/2,as_+breed/2
        dam(links,l)
        links=r
        n=20 if B.detail>1 and B.rijk else 8
        pts,_=boogpunten(as_,breed,zaal-onder-pijl,pijl,n)
        for (u,h),(v,k) in zip(pts,pts[1:]):
            B.vlak(MUUR,[(u,y,h),(v,y,k),(v,buiten,k),(u,buiten,h)])
            for zijde,s in ((y,-1),(buiten,1)):
                for a,b,c,d,mat in ((h,k,h+.21,k+.21,"rollaag"),(h+.21,k+.21,onderkant,onderkant,MUUR)):
                    B.vlak(mat,[(u,zijde,a),(v,zijde,b),(v,zijde,d),(u,zijde,c)][::s])
    dam(links,e)


def bouw(B,p):
    k=p.data["kelder_iii"]
    v=k["perronvoet"]
    if not k["aan"] or not v["aan"]:
        return
    x,e,_,a=k["grenzen_m"]
    z,dek=k["peilen_m"]
    b=v["achtervlak_m"]
    zaal=p.data["wachtkamer"]
    assen=[x+u for u in zaal["zuilen_x_m"]]
    steun=p.wv+zaal["zuilen_y_m"][1]
    aanzetten=[(u,k["steunen_m"][i][2],v["aanzet_m"][i]) for i,u in enumerate(assen)]
    _wand(B,x,e,a,b,z,dek,p.wz,aanzetten)
    if not v["constructie"]:
        return
    if not (b<steun<p.wa<v["buiten_m"]<p.w["y_voorgevel_m"]+p.w["diepte_m"]):
        raise ValueError("Controleer de aansluiting van de perronvoet op de wachtkamer")
    for hart,maat in zip(assen,v["koppen_m"]):
        _kop(B,hart,steun,b,*maat,z,dek)
        hals=maat[2]/2
        B.doos(STEEN,hart-hals,b,dek,hart+hals,p.wa,dek+.075)
    # Tegen de bestaande planken. Het profiel van de balken is een werkkeuze.
    B.doos(MUUR,x,b,p.wz-.10,e,p.wa,p.wz)
    for rij in v["balkrijen"]:
        y=b+(3752-rij)*(p.wa-b)/(3752-3584)
        onder,boven=dek+.075,p.wz-.10
        if B.detail>1 and B.rijk:
            for a,h,d in ((onder,onder+.016,.063),(onder+.016,boven-.016,.011),(boven-.016,boven,.063)):
                B.doos("gietijzer",x,y-d,a,e,y+d,h)
        else:
            B.doos("gietijzer",x,y-.063,onder,e,y+.063,boven)
    _boogwand(B,x,e,p.wa,v["buiten_m"],z,p.wz,v["bogen_m"])
