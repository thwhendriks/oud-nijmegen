"""Proef B, noordelijke bladconsole in de vestibule, dier aan de middenboog.
Handgemodelleerd in mm, gerekend vanaf het hart boven op de dekplaat.
a = dwars, g = uit de zuil naar het plein, h = omhoog. Negatieve h onder de plaat.
Grote vormen naar RAN F65730 + F65731. Anatomische invulling en beitelsneden C.
De bronfoto's worden nergens geladen door de modelbouwer.
"""
import math
import numpy as np
from . import ram_basis, ram_net, zuilkapiteel as z, snijwerk as sn  # ram_basis hoort bij de cachesleutel
from .klei import vloeiend


class Hak:
    """Lokale doorsneden met afgeronde snijlijnen. Op één doorlopend veld snijden en aanvullen."""
    def __init__(self, veld, stap):
        self.f = veld
        self.s = stap
        self.orig = np.array(ram_net.I0*2.5+ram_net.KANT)
        self.assen = [np.arange(n,dtype='f')*stap+lo for n,lo in zip(veld.shape,self.orig.astype('f'))]

    def vak(self, onder, boven):
        i0 = np.maximum(0,np.floor((np.array(onder)-self.orig)/self.s).astype(int))
        i1 = np.minimum(self.f.shape,np.ceil((np.array(boven)-self.orig)/self.s).astype(int)+1)
        vak = tuple(slice(a,b) for a,b in zip(i0,i1))
        x,y,h = (a[q] for a,q in zip(self.assen,vak))
        return self.f[vak],x[:,None,None],y[None,:,None],h[None,None,:]

    @staticmethod
    def voeg(f,d,k,snij=False):
        if snij:
            d = -d
            f[:] = np.maximum(f,d)+np.maximum(k-np.abs(f-d),0)**2/(4*k)
        else:
            f[:] = np.minimum(f,d)-np.maximum(k-np.abs(f-d),0)**2/(4*k)

    def e(self,p,r,k=3,snij=False,n=None,u=None,pot=2):
        """Een gedraaide lens. n = normaal, u = richting lange as in het raakvlak."""
        p,r = np.asarray(p,'f'),np.asarray(r,'f')
        if n is not None:
            n = np.asarray(n,'f')
            n /= np.linalg.norm(n)
            u = np.asarray(u if u is not None else (1,0,0),'f')
            u = u-n*(u@n)
            u /= np.linalg.norm(u)
            R = np.array([u,np.cross(n,u),n])
            m = np.sum(np.abs(R)*r[:,None],axis=0)+k+3
        else:
            R = None
            m = r+k+3
        f,x,y,h = self.vak(p-m,p+m)
        a,b,c = x-p[0],y-p[1],h-p[2]
        if R is not None:
            a,b,c = [l*a+j*b+i*c for l,j,i in R]
        vals = [np.abs(t/v)**pot for t,v in zip((a,b,c),r)]
        d = sum(vals)**(1/pot)
        # Lokale eerste-ordebenadering van de afstand, ook bij sterk afgeplatte lenzen.
        gr = np.sqrt(sum(q**(2-2/pot)/(v*v) for q,v in zip(vals,r)))
        self.voeg(f,(d-1)*(d**(pot-1)+1e-5)/(gr+1.e-6),k,snij)

    def baan(self,rij,k=3,snij=False,plat=(1,1,1),n=4):
        """Vloeiende streng met variabele dikte. Voeg de hele lijn in één keer samen tegen bobbels."""
        pad = np.array(vloeiend(rij,n),'f')
        plat = np.array(plat,'f')
        marge = np.maximum(pad[:,3:4],.5)*plat+k+2*self.s
        f,x,y,h = self.vak((pad[:,:3]-marge).min(0),(pad[:,:3]+marge).max(0))
        if not f.size:return
        d = np.full(f.shape,1.e4,'f')
        for p,q in zip(pad,pad[1:]):
            m = max(p[3],q[3])*plat+k+2*self.s
            i = np.maximum(0,np.floor((np.minimum(p[:3],q[:3])-m-[x.flat[0],y.flat[0],h.flat[0]])/self.s).astype(int))
            j = np.ceil((np.maximum(p[:3],q[:3])+m-[x.flat[0],y.flat[0],h.flat[0]])/self.s).astype(int)+1
            r,s,t = [slice(a,b) for a,b in zip(i,j)]
            X,Y,H = (x[r]-p[0])/plat[0],(y[:,s]-p[1])/plat[1],(h[:,:,t]-p[2])/plat[2]
            u = (q[:3]-p[:3])/plat
            a = np.clip((X*u[0]+Y*u[1]+H*u[2])/max(u@u,1.e-6),0,1)
            dist = np.sqrt((X-u[0]*a)**2+(Y-u[1]*a)**2+(H-u[2]*a)**2)-p[3]-(q[3]-p[3])*a
            np.minimum(d[r,s,t],dist,out=d[r,s,t])
        self.voeg(f,d*min(plat),k,snij)

    def huid(self,rij,n,afstand=17):
        """Projecteer regelmatige punten langs de beitelrichting op de dichtstbijzijnde buitenhuid."""
        rij = np.asarray(rij,float)
        n = np.asarray(n,float)
        n /= np.linalg.norm(n)
        t = np.linspace(-afstand,afstand,1+2*afstand)
        punten = rij[:,None,:3]+t[None,:,None]*n
        punten[...,0] = np.abs(punten[...,0])
        x = np.clip((punten-self.orig)/self.s,0,np.array(self.f.shape)-1.001)
        i = x.astype(int)
        a = x-i
        v = 0.
        for dx in (0,1):
            for dy in (0,1):
                for dz in (0,1):
                    w = np.abs((1-dx-a[...,0])*(1-dy-a[...,1])*(1-dz-a[...,2]))
                    v += w*self.f[i[...,0]+dx,i[...,1]+dy,i[...,2]+dz]
        nul = (v[:,1:]>=0)&(v[:,:-1]<0)
        q = np.argmin(np.where(nul,np.abs(t[1:]),999),axis=1)
        m = np.arange(len(rij))
        stap = np.clip(-v[m,q]/np.maximum(v[m,q+1]-v[m,q],.0001),0,1)
        hoogte = np.where(nul.any(axis=1), t[q]+stap,t[np.argmin(np.abs(v),axis=1)])
        return rij[:,:3]+hoogte[:,None]*n

    def steek(self,rij,n=(0,1,0),diep=.68,k=1.25,afstand=17):
        pad = np.array(vloeiend(rij,5))
        xyz = self.huid(pad,n,afstand=afstand)
        xyz[1:-1] = .25*(xyz[:-2]+xyz[2:])+.5*xyz[1:-1]
        xyz += (1-diep)*pad[:,3,None]*np.array(n)/np.linalg.norm(n)
        self.baan(np.c_[xyz,pad[:,3]],k,True,n=1)

    def groef(self,rij,k=1.3,**keuze):
        self.baan(rij,k,True,**keuze)


def blok(b):
    # horizontale doorsneden van snuit, jukbeen en zware aanzet onder het lijstwerk
    # h, halve breedte, plaats van de kruin van de doorsnede, voorvlak, exponent.
    lagen = [
        (-421,  31, 267, 349, 2.0),(-412,  39, 265, 374, 2.1),
        (-399,  65, 252, 391, 2.2),(-383,  79, 246, 400, 2.2),
        (-365,  87, 242, 401, 2.1),(-345,  97, 245, 401, 1.94),
        (-323, 121, 251, 403, 1.93),(-301, 147, 265, 404, 2.2),
        (-279, 177, 273, 401, 2.8),(-252, 189, 282, 398, 3.1),
        (-223, 202, 282, 388, 3.3),(-208, 204, 282, 373, 3.1)]
    f,x,y,h = b.vak((0,183,-437),(218,431,-198))
    Z,A,Y,G,E = np.array(vloeiend(lagen,4),'f').T
    a,mid,g,e = [np.interp(h,Z,s).astype('f') for s in (A,Y,G,E)]
    # Achter de jukboog verdwijnt de doorsnede in de ronde hals.
    d = ((x/a)**e+(np.abs(y-mid)/(g-mid))**e)**(1/e)
    d = (d-1)*np.minimum(.96*a,.85*(g-mid))
    lip = np.interp(x,[0,13,28,47,63,90,120],[-408,-411,-407,-398,-390,-382,-362]).astype('f')
    b.voeg(f,np.maximum(np.maximum(d,lip-h),np.maximum(193-y,h+210)),10)
    # Gebogen onderkaak, opzij smal bij de kin en teruggebogen in de mondhoek.
    b.baan([(0,244,-441,46),(0,275,-454,41),(0,304,-464,32),(0,315,-459,23)],8,
           plat=(1,1,.84))
    b.e((0,304,-455),(37,32,28),6,pot=2.65)
    b.baan([(0,317,-446,13),(16,315,-445,14),(30,304,-444,11),(39,280,-431,9)],5)
    b.e((0,302,-473),(28,22,17),6)
    b.groef([(0,300,-494,5),(21,294,-491,6),(44,267,-487,4)],2.3)
    # Sterk gewelfde jukboog en smalle overgang naar de wang.
    b.baan([(40,354,-370,15),(60,340,-358,18),(86,315,-349,20),
            (105,285,-353,24),(120,245,-355,19)],11,plat=(1,1,1.13))
    b.baan([(79,328,-341,12),(107,296,-330,21),(142,253,-331,21),(157,215,-342,10)],9)
    b.baan([(52,319,-378,13),(58,293,-391,18),(61,275,-414,15),(54,260,-447,15)],9)


def kaak(b):
    # Het gat loopt door tot de mondhoek. Een afgeronde snede spaart de gerolde lip en de onderkaak.
    b.e((0,335,-419),(60,78,20.5),4.4,True,pot=2.35)
    b.e((0,365,-425),(80,70,22),4,True)
    b.baan([(0,381,-396,11),(18,375,-397,15.8),(34,364,-394,15),
            (48,343,-388,13),(54,318,-385,11),(54,296,-398,9.5),
            (53,286,-413,9.7),(49,285,-430,9.4),(44,292,-450,8),
            (34,304,-470,5)],4.2)
    b.baan([(55,282,-395,10),(53,277,-418,11),(50,278,-434,10),
            (45,285,-449,10),(38,296,-461,7),(26,307,-474,4)],3.7)
    b.steek([(58,328,-380,1),(63,312,-382,4.6),(65,293,-392,6.6),
             (62,278,-412,6),(57,273,-435,5.2),(53,277,-456,1.4)],(.98,.36,.04),1.02,afstand=26)
    b.steek([(0,339,-409,3),(17,338,-409,3),(39,332,-403,2.8),(50,311,-397,1.3)],(.1,.23,-1),.85)
    # Beitelkanten langs de lippen. Geen tanden of tong verondersteld.
    b.e((0,309,-446),(33,22,14),4,pot=2.7)
    b.e((0,304,-464),(35,24,21),5,pot=3.1)
    b.e((0,278,-461),(35,41,26),6,pot=3.2)
    b.steek([(0,333,-454,2.45),(12,330,-453,2.75),(24,328,-453,2.4),
             (31,324,-451,1.6),(36,307,-447,.85)],(.33,1,-.12),.96)
    b.steek([(0,337,-439,1.4),(9,335,-439,2.2),(21,330,-438,2.9),
             (28,326,-437,1.0)],(.2,.82,.6),.74)
    b.steek([(3,325,-473,.8),(6,326,-482,1.95),(12,318,-486,.75)],(.12,.84,-.48),.62)


def neus(b):
    # Wig onder de voorhoofdskrullen. Breed, met afgeplatte spiegel, neusvleugel en gekeerde neusopening.
    b.baan([(0,384,-270,25),(0,388,-304,23),(0,390,-339,23),
            (0,393,-354,22),(0,393,-364,15)],9,plat=(1.04,1,1))
    b.e((0,395,-360),(29,21,17),5,pot=2.65)
    b.e((25,387,-361),(17,20,16),6,n=(.4,.86,-.3),u=(.8,-.4,.3))
    b.e((29,365,-379),(26,25,19),6,pot=2.35)
    b.baan([(14,400,-368,6),(23,399,-357,10),(33,393,-354,8),(40,383,-362,7),
            (40,377,-372,5),(35,379,-380,2.2)],3.8)
    b.e((25,402,-367),(12,6.1,14),2.3,True,n=(.46,.72,-.52),u=(.7,-.26,.55))
    b.steek([(12,410,-373,1.4),(21,402,-371,4),(31,397,-364,4.7),
             (34,396,-357,3.4),(31,400,-353,1.3)],(.42,.88,-.28),.96)
    b.steek([(0,410,-374,2),(10,406,-375,3.8),(20,399,-375,3.6),
             (27,395,-373,1.6)],(.18,1,-.45),1.)
    b.steek([(34,389,-344,1.3),(42,383,-350,3.9),(47,379,-363,4.6),
             (48,370,-375,4.3),(44,362,-382,1)],(.78,.62,.03),1.)
    b.steek([(22,401,-310,1.1),(24,399,-324,2.6),(25,398,-338,2.5),(29,402,-347,1.4)],(.6,.81,0))
    b.baan([(24,390,-386,2.4),(39,382,-380,4.0),(52,369,-367,4.5),
            (63,358,-358,4),(75,347,-354,1)],3)
    for i in range(2):
        b.steek([(13,390,-391+5*i,1),(24,388+2*i,-388+6*i,2.3),
                 (36,382+2*i,-383+6*i,2.5),(47,374+2*i,-376+6*i,1)],(.46,.96,-.24))
    b.steek([(0,391,-404,1),(0,396,-398,3.7),(0,398,-386,4.2),(0,403,-377,1.3)],(0,1,-.28),1.)
    # Onder de snuit twee volle lipkussens, een omgeslagen rand en een geultje in de wang.
    b.baan([(11,384,-386,8),(20,381,-385,11),(34,374,-381,12),(44,364,-375,10),
            (53,355,-366,5.4)],3.2)
    for i in range(2):
        b.steek([(7,391,-394+6*i,.7),(16,392,-392+6*i,2.0),(28,385,-390+6*i,2.15),
                 (39,378,-385+6*i,2.3),(48,367,-378+6*i,1.7),(55,351,-373+6*i,.65)],
                (.56,.83,-.25),.94,k=1.)
    b.steek([(6,393,-400,.9),(19,391,-401,2.5),(35,379,-397,3.4),
             (49,357,-389,3.8),(56,332,-382,3.2),(63,320,-379,1.2)],(.6,.68,-.32),.93)
    b.steek([(12,410,-347,.8),(22,406,-346,2.7),(32,398,-346,3.6),
             (42,383,-351,4.2),(48,382,-359,3.5),(50,370,-367,1.3)],(.5,.8,.24),.83)
    b.steek([(0,417,-354,2.3),(9,415,-353,2.2),(19,411,-354,1.2)],(.17,.95,.16),.65)


def ogen(b):
    # Langwerpige kas, oog zonder pupil. De boog van de schaduw staat op F65730.
    # Het ooglid binnen die boog is een interpretatie.
    N = np.array((.73,.69,-.045))
    N /= np.linalg.norm(N)
    U = np.array((.62,-.64,.455))
    U -= (U@N)*N
    U /= np.linalg.norm(U)
    V = np.cross(U,N)
    c = np.array((57.,363.,-326.))
    def p(i,j,d):
        return c+i*U+j*V+d*N
    def rij(a):
        return [(*p(i,j,d),r) for i,j,d,r in a]
    # brede zware wenkbrauw met een knik, naar de voet van de hoorn
    b.baan([(15,388,-299,14),(33,385,-306,17),(56,371,-300,19),
            (78,357,-284,18),(114,346,-278,13),(134,337,-274,8)],9)
    b.e(p(2,1,7),(34,19,23.5),6,True,N,U,pot=2.1)
    b.e(p(0,-3,-9.6),(22,12.4,13.8),2.7,False,N,U)
    b.baan(rij([(-30,-4,-11,4),(-21,2,-5,6.1),(-9,6,.1,6.5),(5,7,1.0,6.7),
                (17,5,-2,5.8),(26,2,-8,3),(33,0,-15,2)]),3.7)
    b.baan(rij([(-28,-4,-10,3.5),(-15,-9,-5,4.3),(0,-11,-1,4.9),
                (15,-9,-3,4.6),(25,-4,-8,4.8),(34,1,-12,2)]),3.7)
    b.steek(rij([(-24,-3,-5,1.1),(-14,0,1,2.2),(0,1,3,2.55),
                 (14,.4,1,2.4),(24,-.3,-4,.8)]),N,1.16,k=1.,afstand=12)
    b.steek(rij([(-27,-5,-6,1),(-15,-14,-4,2.8),(0,-17,-3,3.2),
                 (16,-15,-5,3),(29,-9,-8,1)]),N,1.,afstand=15)
    b.steek(rij([(-23,6,-6,1),(-14,11,0,1.9),(0,13,1,2.7),
                 (16,12,-2,2.6),(28,7,-6,1.2)]),N,1.,afstand=14)
    # Twee groeven aan de wortel van de hoorn, schuin in de wenkbrauw.
    b.steek([(13,399,-292,1.1),(26,398,-300,3.8),(44,392,-294,4.2),
             (59,385,-286,2.9),(73,376,-277,1.1)],(.24,1,-.28),.92)
    b.steek([(21,399,-301,1.0),(35,398,-310,3.3),(51,392,-306,3.1),
             (63,378,-299,1.0)],(.31,1,-.2),.9)
    b.steek([(31,393,-337,1),(39,380,-349,2.9),(55,365,-350,4.3),
             (77,345,-339,3.6),(93,328,-327,1)],(.60,.82,-.26),.8)
    b.steek([(64,366,-356,1),(80,346,-346,2.45),(95,324,-333,2),(108,308,-327,1)],(.66,.79,-.08))


def hoorn(b):
    # De buitenmaat van de krul komt uit F65730 en F33161. Geen vrijhangende ring.
    # De rug van de winding blijft als een stenen brug verbonden met het dekblok.
    b.baan([(95,343,-253,42),(143,334,-259,44),(184,330,-268,37),
            (222,327,-274,33),(266,321,-259,31),(285,316,-243,21)],10,plat=(1,1,.97))
    b.baan([(182,318,-235,29),(225,323,-235,27),(267,324,-231,24),(289,325,-233,14)],9)
    b.e((253,354,-265),(24,28,47),3,True,n=(.17,1,-.28),u=(1,-.16,.06))
    # Eén geveegde doorsnede. De groeven lopen over de bolle rug en verdwijnen in de voet.
    pad = [(30,372,-263,24),(55,387,-262,29),(91,388,-255,29),
           (125,383,-253,27),(157,377,-262,25),(191,367,-285,23),
           (222,354,-303,22)]
    for i,graden in enumerate([-96,-68,-39,-9,21,51,81,111,141,171,201,231,261,288]):
        q = math.radians(graden)
        r = (44,45,46,46,45,44,43,41,38,34,29,25,20,16)[i]
        x = r*math.cos(q)
        y = r*math.sin(q)
        pad.append((253+x,364-.16*x+.30*y+.047*i*i,-270+.955*y,21.4-.37*i-.027*i*i))
    l = np.array(vloeiend(pad,6),'f')
    dist = np.r_[0,np.cumsum(np.linalg.norm(np.diff(l[:,:3],axis=0),axis=1))]
    f,x,y,h = b.vak((0,285,-350),(331,440,-191))
    veld = np.full(f.shape,1.e4,'f')
    beste = np.full_like(veld,1.e6)
    for j,(p,q) in enumerate(zip(l,l[1:])):
        r = p[3]+9
        origin = [x.flat[0],y.flat[0],h.flat[0]]
        v = (np.minimum(p[:3],q[:3])-origin-r)/b.s
        w = (np.maximum(p[:3],q[:3])-origin+r)/b.s
        i1,i2,i3 = [slice(max(0,int(a)),int(c)+2) for a,c in zip(v,w)]
        X,Y,H = x[i1]-p[0],y[:,i2]-p[1],h[:,:,i3]-p[2]
        T = q[:3]-p[:3]
        lengte = np.linalg.norm(T)
        t = np.clip((X*T[0]+Y*T[1]+H*T[2])/(lengte**2),0,1)
        s = dist[j]+t*lengte
        X,Y,H = X-t*T[0],Y-t*T[1],H-t*T[2]
        u = np.clip((s-82)/185,0,1)
        r = p[3]+t*(q[3]-p[3])
        # Het ritme verdicht richting punt, de beitel loopt schuin over de winding.
        fase = .058*s+.000038*s*s+.007*Y+.004*H+.106*np.sin(.066*s)+.038*np.sin(.121*s+.46)
        rib = (.5+.5*np.cos(2*np.pi*fase))**1.7
        d = X*X+(Y*.95)**2+H*H
        vorig = beste[i1,i2,i3]
        waar = d < vorig
        vorig[waar] = d[waar]
        deel = veld[i1,i2,i3]
        deel[waar] = (np.sqrt(d)-r+(.43+1.75*u+.26*np.sin(.124*s+.71))*rib*np.clip((s-105)/139,0,1)*np.clip((dist[-1]-s)/63,.2,1))[waar]
    b.voeg(f,veld,5)
    b.steek([(61,398,-275,1),(88,398,-277,3),(121,396,-275,3.3),
             (147,394,-279,3.7),(175,380,-294,2.3),(203,359,-315,1.1)],(.08,1,-.36),.88,k=1.6)
    b.steek([(77,403,-249,1.2),(108,400,-243,2.1),(145,397,-249,2.4),
             (170,390,-260,2),(190,383,-273,.75)],(.13,1,-.02),.7)
    b.steek([(63,401,-253,1.3),(87,416,-254,2.1),(112,410,-251,2.65),
             (140,402,-254,2.9),(168,395,-268,1.9),(187,381,-282,.75)],(.13,1,-.02),.61)
    b.steek([(92,394,-283,1),(122,389,-282,2.6),(150,379,-290,3.8),
             (164,368,-298,2.8),(175,364,-305,1)],(.08,1,-.38),1)


def manen(b):
    # De wang heeft een diepe ingesneden C, daarachter drie dalende lobben.
    b.baan([(101,275,-347,13),(88,271,-379,14),(80,262,-409,13),
            (88,254,-435,15),(111,243,-444,16),(122,238,-452,14),
            (117,238,-467,12),(97,245,-474,10),(77,251,-470,5)],6)
    b.steek([(107,268,-385,1),(97,263,-392,4.7),(95,262,-408,6),
             (105,257,-423,6),(123,248,-428,5.6),(136,237,-438,4.8),
             (134,231,-451,3)],(.52,.87,0),1.08,afstand=24)
    b.steek([(87,266,-444,1.8),(95,262,-455,3.8),
             (111,255,-458,4),(118,253,-450,1.4)],(.52,.87,0),1.)
    b.baan([(22,251,-469,18),(45,257,-479,15),(76,251,-485,17),
            (107,236,-493,14),(135,221,-493,7)],6)
    # Gefreesde holte onder de wang, met het omgeslagen blad voor de opening.
    b.e((126,224,-544),(55,28,36),4,True,n=(.52,.855,0),u=(.86,-.52,.10),pot=2.45)
    b.baan([(82,221,-518,9),(83,236,-525,11),(86,243,-543,12),
            (96,234,-555,12),(110,214,-557,9)],3)
    for i in range(3):
        q = math.radians(56-4.9*i)
        rij = []
        for j,(h,a,r) in enumerate([(-317,1,3),(-343,0,10),(-385,1,11),
                                    (-422,-1,10),(-465,-4,10),(-498,-3,9),(-534,-5,9),(-561,-9,5)]):
            t = q+math.radians(a)
            if i==0 and j>=3: t+=math.radians(1.7)
            R = [278,270,265,261,255,252,248,241][j]-(0,3,7)[i]
            rij.append((R*math.cos(t),R*math.sin(t),h+i*4,r))
        b.baan(rij,5.2)
        b.steek([(x+7,y-3,h,1.3+2.6*math.sin(math.pi*j/7)) for j,(x,y,h,r) in enumerate(rij)],(.66,.74,0),1.2)
    for i in range(3):
        b.steek([(78+14*i,345-14*i,-323,1),(90+17*i,328-14*i,-343,2.2),
                 (91+18*i,303-13*i,-365,3.2),(84+19*i,283-11*i,-380,2.8),
                 (80+20*i,275-11*i,-397,1.2)],(.65,.76,-.06),.83,k=1.6,afstand=26)


def lokken(b):
    # Verende kuif met twee rijen. De dwarse sneden zijn schaars, de brede krullen werpen zelf schaduw.
    b.e((0,354,-201),(136,26,63),6,pot=2.2)
    b.baan([(0,358,-163,29),(51,359,-166,27),(97,343,-167,31),
            (117,336,-175,27),(138,322,-197,19)],7)
    def lok(cx,cy,cz,rx,rz,start,draai,schuin,breed):
        # Eén naar binnen draaiende massa, met een V-snede van de aanzet tot het slakkenhuis.
        u = np.array([math.cos(schuin),-math.sin(schuin),0])
        n = np.array([math.sin(schuin),math.cos(schuin),0])
        c = np.array((cx,cy,cz))
        b.e(c-n*4,(rx*1.12,rz*1.15,21),5,n=n)
        punten,naad,nerf = [],[],[]
        for t in np.linspace(0,1,44):
            q = math.radians(start+draai*421*t)
            r = 1.12-.98*t
            o = u*math.cos(q)+np.array([0,0,math.sin(q)])
            a = (rx*math.cos(q))*u+np.array((0,0,rz*math.sin(q)))
            p = c+r*a+n*(-10*(1-t)**5+9*math.sin(t*math.pi*.96)+2.5*math.sin(2*q+.8))
            d = breed*(1-.38*t)
            punten.append((*p,d))
            naad.append((*(p-.58*d*o+.58*d*n),4.85-1.6*t))
            nerf.append((*(p+.30*d*o+.82*d*n),2.25-.82*t))
        b.baan(punten,4.25,n=1)
        b.steek(naad[1:-2:2],n,1.62,k=1.6,afstand=14)
        b.steek(nerf[3:-10:3],n,1.08,k=1.15,afstand=12)
        b.e(c+11*n,(.14*rx,.156*rz,11),1.85,True,n=n)
    lok(24,386,-155,22,28,165,-1,.145,13.5)
    lok(76,379,-157,26,29,276,1,.29,14.4)
    lok(124,360,-172,21,24,240,-1,.71,12.7)
    lok(77,394,-214,28,23,57,-1,.33,13.5)
    lok(24,400,-224,20,29,110,-1,.12,12.4)
    b.baan([(121,361,-198,9),(132,356,-208,13),(129,365,-222,11),
            (115,376,-226,10),(103,382,-222,5)],4)
    b.steek([(143,351,-202,1),(140,363,-214,3.5),(130,373,-224,3.4),
             (118,381,-226,1.2)],(.62,.85,.07),1.25)
    b.baan([(29,394,-238,14),(41,402,-254,13),(44,408,-268,11),
            (38,408,-279,8),(25,403,-285,3)],5.4)
    b.steek([(38,409,-248,1),(47,416,-260,4),(48,415,-273,3.7),
             (39,411,-282,3.4),(26,406,-285,1.3)],(.25,1,0),1.32)
    b.steek([(27,408,-248,.8),(35,415,-256,2.6),(39,416,-270,2.4),
             (34,411,-278,1)],(.25,1,0),.94)
    # Geul waar de twee centrale lokken samenkomen.
    b.steek([(0,396,-189,2),(0,409,-210,3.7),(0,413,-228,3.3),
             (0,403,-242,2.1),(0,402,-256,.7)],(0,1,0),1.3)


@sn.bewaar
def gesneden(fijn=True,doel=244000,ontwerp=None,muur=False):
    basis, achterkant, veld = ram_net.begin(fijn,ontwerp,muur)
    b = Hak(veld,1.25 if fijn else 2.5)
    for stap in (blok,kaak,neus,ogen,hoorn,manen,lokken):
        stap(b)
    # Rond de overgangen met een kleine fractie van de stapgrootte af.
    f = b.f
    for i in range(3):
        v = np.moveaxis(f,i,0)
        v[1:-1] += .084*(v[:-2]-2*v[1:-1]+v[2:])
        if i==0: v[0] += .168*(v[1]-v[0])
    data = ram_net.huid(basis,achterkant,f,fijn,dubbel=bool(ontwerp) and not muur)
    return ram_net.net(data,doel)


def steen(fijnheid=2, *, vergelijk=False):
    """Bladkapiteel op x=5,125, y=10,602. Zelfde vorm bij drie verschillende uitvoeringen."""
    if fijnheid == 2:
        doel = 110000 if vergelijk else 244000
        return sn.voeg(gesneden(True,doel),z.strak(48))
    return sn.voeg(gesneden(False,26000),z.strak(24))


def kapiteel(fijnheid, ontwerp, muur=False):
    """Halversie met de nieuwe kop onder iedere boog. Het losse proefmodel blijft reproduceerbaar."""
    fijn = fijnheid == 2
    doel = (224000 if muur else 390000) if fijn else (24000 if muur else 42000)
    # #328 · de nieuwe hanger wordt als aparte afdruk op de schacht gezet.
    klei = gesneden(fijn, doel, ontwerp + "_hanger10" if fijn else ontwerp, muur)
    if muur:
        # De plaatsing in de hal verwacht het dier op +Y en de blinde rug op -Y.
        punten, vlakken = klei
        klei = ([(-a, -g, h) for a, g, h in punten], vlakken)
    return sn.voeg(klei, z.strak(48 if fijn else 24))
