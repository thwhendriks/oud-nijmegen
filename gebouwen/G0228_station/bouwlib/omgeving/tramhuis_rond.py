"""E4.2 · alternatief voor de vlakke hoek. GN44446 en F91746, boogstraal C.

De twee eindstijlen blijven op hun oude plek. De cilindrische wand en alle
latten delen één middelpunt. De diepte is steeds gemeten vanaf de wand.
"""
from math import asin, cos, sin, sqrt, pi
from ..geo import Stelsel
from . import tramhuis_detail as detail
from .tramhuis_werk import HOUT, METAAL, NERF, rijk, blok


class Boog:
    def __init__(self, m):
        w = m["wand_breedte_m"]/2
        d = m["wand_diepte_m"]-m["hoek_terug_m"]
        self.r = m["hoek_straal_m"]
        if not 0 < d-w <= self.r+1e-6:
            raise ValueError("De hoek zou voorbij de rechte ramen steken")
        self.half = asin((d-w)/(sqrt(2)*self.r))
        self.hart = (d+w)/sqrt(2)-self.r*cos(self.half)

    def steun(self, st, a):
        return Stelsel(st.p(self.r*sin(a), 0, self.hart+self.r*cos(a)), st.n*cos(a)+st.u*sin(a))

    def band(self, B, st, mat, binnen, buiten, z, t, hoek=None, kraal=0, midden=0):
        """Gesloten gebogen profiel met afgeronde langsranden en twee kopse vlakken."""
        a = self.half if hoek is None else hoek
        punten = [(binnen,z), (buiten,z), (buiten,t), (binnen,t)]
        if kraal and rijk(B):
            r = min(kraal, (t-z)*.45, (buiten-binnen)*.45)
            punten = []
            for i, (x, y) in enumerate(((binnen+r,z+r),(buiten-r,z+r),
                                         (buiten-r,t-r),(binnen+r,t-r))):
                for j in range(4):
                    phi = ((i+2)+j/3)*pi/2
                    punten.append((x+r*cos(phi), y+r*sin(phi)))
        n = max(1, round(2*a*self.r*(21 if rijk(B) else 6)))
        for i in range(n+1):
            u = midden + (2*i/n-1)*a
            kop = [st.p((self.r+d)*sin(u), h, self.hart+(self.r+d)*cos(u)) for d,h in punten]
            if i:
                for j in range(len(kop)):
                    B.vlak(mat,[vorige[j-1], kop[j-1], kop[j], vorige[j]])
            else:
                B.vlak(mat,kop)
            vorige = kop
        B.vlak(mat,kop[::-1])


def stoffen(m):
    detail.hoekstoffen(Boog(m))


def wand(B, st, m):
    """Gesloten houtwerk met een lichte invulling. Geen glas of rooster achter de bocht."""
    boog = Boog(m)
    v, t = m["vloer_m"], m["hoogte_goot_m"]-.22
    p, dik = m["hoogte_plint_m"], m["plint_dikte_m"]
    band = boog.band
    band(B,st,HOUT,-dik,-.023,v,t)
    band(B,st,"hardsteen",-dik-.007,.005,v,v+.125,kraal=.005)
    band(B,st,detail.LIGGEND,-.031,.003,v+.124,p-.045)
    band(B,st,detail.LIGGEND,-.028,.002,p-.05,t)
    band(B,st,detail.LIGGEND,-.042,.016,t-.134,t,kraal=.005)
    for s in (-1,1):
        # De zijwangen sluiten de nis tussen de vensterstijl en het gebogen veld.
        wang = Stelsel((0,0,0),st.n+s*st.u)
        w, d = m["wand_breedte_m"]/2, m["wand_diepte_m"]
        a,b = sorted((-s*(d-m["hoek_terug_m"]-dik-.021),-s*(d-.063)))
        blok(B,wang,HOUT,a,b,v,t,w-.004,dik)
        blok(B,wang,"hardsteen",a,b,v,v+.125,w+.004,dik+.016)
        if rijk(B):
            for h in (v+.125,t-.113):
                blok(B,wang,detail.LIGGEND,a,b,h,h+.055,w+.007,dik+.020)
        eind = boog.steun(st,s*boog.half)
        blok(B,eind,HOUT,-.033,.033,v,t,.012,dik+.021)
    # Gebogen binnenlambrisering. De lage plint en de kaplijst volgen de dagkant.
    band(B,st,NERF,-dik-.021,-dik+.005,v+.011,v+.17,kraal=.004)
    band(B,st,NERF,-dik-.032,-dik+.005,p-.056,p+.012,kraal=.005)
    band(B,st,NERF,-dik-.025,-dik+.005,t-.13,t-.002,kraal=.004)
    if rijk(B):
        for i in range(-4,5):
            band(B,st,HOUT,-dik-.016,-dik+.004,v+.164,p-.055,
                 .016/boog.r,.003,i*boog.half/4.5)
        band(B,st,NERF,-dik-.022,-dik+.005,p+.035,t-.11,kraal=.005)
        band(B,st,detail.LIGGEND,-.012,.025,t-.152,t-.119,kraal=.008)


def veld(B, st, m):
    """Afzonderlijke lichte afwerking. Geen veronderstelde rolluikkast of optrekkoord."""
    boog = Boog(m)
    a = min(boog.half-.035, m["veld_booglengte_m"]/(2*boog.r))
    onder, boven = m["scherm_onder_m"], m["hoogte_goot_m"]-.368
    boog.band(B,st,detail.VELD,-.003,.014,onder,boven,a,.002)
    for s in (-1,1):
        boog.band(B,st,HOUT,-.005,.022,onder-.013,boven+.015,.014/boog.r,.003,s*(a+.013/boog.r))
    boog.band(B,st,detail.LIGGEND,-.002,.026,onder-.022,onder+.002,a+.019/boog.r,.004)


def bank(B, st, m):
    """Vijf zitlatten en vijf ruglatten rond hetzelfde hart, drie radiale consoles."""
    boog = Boog(m)
    v, diepte = m["vloer_m"],m["bank_diepte_m"]
    z = v+m["bank_zithoogte_m"]
    a = min(boog.half+.012, m["bank_booglengte_m"]/(2*boog.r))
    d = .038
    lat = detail.BOCHT
    for i in range(5):
        e = d+diepte*(1-i/5)
        boog.band(B,st,lat,e-diepte/5+.009,e,z-.042,z,a,.005)
        h = z+.066+i*.081
        y = d+.126-.010*i
        boog.band(B,st,lat,y-.039,y,h,h+.07,a,.0045)
    for u in (-.79*a,0,.79*a):
        arm = boog.steun(st,u)
        blok(B,arm,METAAL,-.034,.034,z-.103,z-.041,d+diepte,diepte)
        for y in (.075,diepte-.08):
            voet = arm.p(0,v+.031,d+y)
            B.staaf(METAAL,voet,arm.p(0,z-.08,d+(y+diepte*.5)*.5),.031,12)
            blok(B,arm,METAAL,-.057,.057,v,v+.038,d+y+.054,.108)
            if rijk(B):
                for x in (-.04,.04):
                    q = arm.p(x,v+.038,d+y)
                    B.paal(METAAL,q.x,q.y,q.z-.003,q.z+.009,.010,6)
                    B.schijf(METAAL,q.x,q.y,.010,q.z+.009,6)
        B.staaf(METAAL,arm.p(0,z-.088,d+.084),arm.p(0,z+.46,d+.021),.024,14)
        if rijk(B):
            for i in range(5):
                detail.schroef(B,arm,0,z+.101+i*.081,d+.126-.010*i,r=.0053,hoek=u+i*2.7)
                p = arm.p(0,z,d+diepte-(i+.55)*diepte/5)
                B.paal(METAAL,p.x,p.y,z-.005,z+.001,.005,10)
                B.schijf(METAAL,p.x,p.y,.005,z+.001,10)
