"""E5.1. MBS, vanaf de hoek bij de pijp. +X naar noord, +Y naar het station."""
from math import cos,sin,pi,tau,ceil
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from ..geo import Stelsel
from .. import materialen as mat

HOUT,LIJST,VOEG,BLAD = "mbs_schroot","mbs_groen","mbs_naad","mbs_eiken"
KRIJT,INKT,ZIJ,DAK = "mbs_krijt","mbs_inkt","mbs_veld","mbs_zink"
STAAL,KOPER,LICHT,VLOER = "mbs_kachel","mbs_geelmetaal","mbs_porselein","mbs_vloer"
ROE,BOEK,DRUK,GLAS = "mbs_tin","mbs_pak","mbs_druk","glas"


# Nerf evenwijdig aan staande schroten, dorpel of vloer. Afmetingen in meters.
BIES,LOOD,ZOOM,LICHTHOUT,EMAIL,LINNEN = ('mbs_bies','mbs_lood','mbs_voet','mbs_houtlicht','mbs_email','mbs_linnen')


def materialen():
    import bpy
    if HOUT in bpy.data.materials:
        return
    # Verzadiging terughoudend houden. De zwart-witfoto's geven vooral lichtheidsverschillen.
    for k,rgb,r,m in [
        (INKT,(.045,.049,.043),.54,.02),(VOEG,(.035,.030,.023),.75,0),
        (LICHT,(.64,.63,.54),.19,.01),(KOPER,(.44,.264,.098),.345,.76),
        (BOEK,(.231,.082,.038),.54,0),(DRUK,(.36,.355,.303),.71,0),
        (EMAIL,(.052,.08,.063),.215,.31)]:
        mat.effen(k,(*rgb,1),r,m)
    # Twee frequenties voor de vezels. Lokaal doorslijten van de verf, fijne korrel op metaal.
    for k,rgb,maat,ruw,metaal,diep,verf in [
        (HOUT,(.295,.253,.182),(53,53,2.4),.56,.00,.00035,.24),
        (LICHTHOUT,(.365,.316,.231),(42,42,2.5),.55,0,.00028,.23),
        (LIJST,(.035,.066,.053),(75,75,3.8),.407,0,.00017,.38),
        (BIES,(.073,.110,.085),(4,6,79),.38,0,.0002,.35),
        (ZOOM,(.046,.05,.04),(5,5,67),.62,.02,.00054,.51),
        (KRIJT,(.74,.708,.604),(3,3,68),.58,0,.00021,.26),
        (ZIJ,(.568,.539,.45),(72,72,3),.54,0,.00019,.20),
        (LINNEN,(.743,.706,.595),(5,9,38),.8,0,.0003,.0),
        (BLAD,(.253,.128,.055),(2.3,53,48),.305,.01,.00028,.0),
        (VLOER,(.146,.092,.057),(52,2.4,45),.61,0,.00058,.0),
        (DAK,(.178,.188,.182),(3.1,7,3.5),.54,.54,.00041,0),
        (ROE,(.195,.199,.190),(8,3,7),.39,.68,.00021,0),
        (LOOD,(.116,.122,.128),(5,5,7),.59,.49,.00028,0),
        (STAAL,(.033,.03,.025),(6,7,4),.47,.56,.00032,.4)]:
        materiaal=mat.effen(k,(*rgb,1),ruw,metaal)
        b=next(n for n in materiaal.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
        a=mat.K(materiaal.node_tree)
        pos=a.n("ShaderNodeNewGeometry").outputs["Position"]
        def rek(q,t):
            return a.n("ShaderNodeVectorMath",{"operation":"MULTIPLY"},{0:q,1:t}).outputs[0]
        def ruis(p,f,d=3.0,w=.13):
            return a.n("ShaderNodeTexNoise",ins={"Vector":p,"Scale":f,"Detail":d,"Distortion":w,"Roughness":.62}).outputs[0]
        def maal(f,h):return a.math("MULTIPLY",f,h)
        def op(f,h):return a.math("ADD",f,h)
        q=rek(pos,maat)
        basis=ruis(q,1.,4.7,.26)
        lang=ruis(q,4.7,2.6,.18)
        korrel=ruis(pos,390,2)
        vlekken=ruis(pos,3.6,5.5,.34)
        toon=op(op(maal(basis,.54),maal(lang,.22)),maal(vlekken,.24))
        licht=.27 if k in (KRIJT,ZIJ,LIJST,BIES) else .56 if k==BLAD else .42
        kleur=a.mix(a.ramp(toon,.25,.75),tuple(t*(1-licht) for t in rgb)+(1,),tuple(t*(1+licht) for t in rgb)+(1,))
        barst=a.ramp(op(maal(vlekken,.44),maal(lang,.56)),.644,.73)
        if verf:
            kleur=a.mix(maal(barst,verf),kleur,(.21,.107,.049,1) if k!=STAAL else (.19,.059,.019,1))
        # Vergrijzing bij de onderregel en plaatselijke slagregensporen in de beits.
        if k in (HOUT,LICHTHOUT,ZOOM,LIJST,ZIJ,BIES):
            hoogte=a.n('ShaderNodeSeparateXYZ',ins={0:pos}).outputs[2]
            spoel=ruis(rek(pos,(18,18,1.8)),1.0,4,.3)
            voet=a.ramp(op(hoogte,maal(spoel,.31)),.35,.76)
            smet=maal(a.math('SUBTRACT',1,voet),op(.18,maal(vlekken,.56)))
            kleur=a.mix(smet,kleur,(.048,.042,.032,1))
        if k in (DAK,ROE,LOOD):
            veeg=ruis(rek(pos,(1.6,26,2.1)),1.,4.2,.23)
            oxide=a.ramp(op(maal(veeg,.46),maal(vlekken,.54)),.52,.68)
            kleur=a.mix(maal(oxide,.40),kleur,(.27,.289,.273,1))
        if k in (BLAD,LIJST,BIES,ZIJ):
            b.inputs['Coat Weight'].default_value=.21 if k==BLAD else .095
            b.inputs['Coat Roughness'].default_value=.31
        if k==LINNEN:
            b.inputs['Sheen Weight'].default_value=.25
            b.inputs['Subsurface Weight'].default_value=.07
            b.inputs['Subsurface Scale'].default_value=.009
        rel=op(op(maal(basis,.30),maal(lang,.65)),op(maal(korrel,.39),maal(barst,-.4*verf)))
        n=a.n("ShaderNodeBump",ins={"Height":rel,"Distance":diep,"Strength":.54})
        a.nt.links.new(kleur,b.inputs["Base Color"])
        a.nt.links.new(n.outputs[0],b.inputs["Normal"])
        a.nt.links.new(op(ruw-.165,op(maal(toon,.26),maal(korrel,.07))),b.inputs["Roughness"])


def lijnen(*punten,n=6):
    pad=[]
    for p in punten:
        if len(p)==2:
            pad.append(p)
        else:
            start=pad[-1]
            for i in range(1,n+1):
                t=i/n
                pad.append(tuple((1-t)**3*u+3*t*(1-t)**2*v+3*t*t*(1-t)*w+t**3*x
                                 for u,v,w,x in zip(start,p[:2],p[2:4],p[4:])))
    return pad


def letters(n):
    """Naar F24191 en F33189. Rechte middenstukken van de S en de korte V in de M."""
    M=[(0,0),(0,100),(14,100),(44,61),(74,100),(88,100),(88,0),(74,0),
       (74,78),(45,42),(42,42),(14,78),(14,0)]
    B=lijnen((0,0),(50,0),(85,0,85,42,66,51),(84,65,75,100,52,100),(0,100),n=n)
    o1=lijnen((14,13),(49,13),(69,13,70,44,49,44),(14,44),n=n)
    o2=lijnen((14,57),(49,57),(66,57,67,87,49,87),(14,87),n=n)
    S=lijnen((2,0),(56,0),(84,0,83,56,57,56),(24,56),(12,56,12,86,24,86),
             (76,86),(76,100),(20,100),(-5,100,-6,42,22,42),(55,42),
             (68,42,68,14,54,14),(2,14),n=n)
    # Projectie terug op het vlak van de plank uit F24191 én F33189.
    # Horizontale maten in cm, hoogtes in honderdsten van de letterhoogte.
    for x,f,rij in ((-145,.696,[M]),(-22,.776,[B,o1,o2]),(94,.794,[S])):
        for lus in rij:
            yield [(u*f+x,z) for u,z in lus]
    for x in (-58,57,169):
        yield [(x,0),(x+8,0),(x+8,12),(x,12)]


def bordvlakken(vorm, h, rijk):
    """Eén huid per leeszijde. Elke driehoek is óf hout, óf verf, óf een planknaad."""
    tekens=[[(u*.01,.235+v*.00620) for u,v in lus] for lus in letters(9 if rijk else 4)]
    lussen=[vorm,*tekens]
    if rijk:
        # Dunne, in het oppervlak liggende planknaden. De beschildering loopt door.
        zijde=vorm[:len(vorm)//2]
        for j in (1,2,3):
            y=j*h/4
            t=next(x0+(y+.002-y0)*(x1-x0)/(y1-y0)
                   for (x0,y0),(x1,y1) in zip(zijde,zijde[1:]) if y0<=y+.002<=y1)-.002
            lussen.append([(-t,y-.002),(t,y-.002),(t,y+.002),(-t,y+.002)])
    punten,randen,vlakken=[],[],[]
    for lus in lussen:
        if sum(x*z-y*u for (x,y),(u,z) in zip(lus,lus[1:]+lus[:1]))<0:
            lus=lus[::-1]
        rij=list(range(len(punten),len(punten)+len(lus)))
        punten.extend(Vector(p) for p in lus)
        vlakken.append(rij)
        randen.extend(zip(rij,rij[1:]+rij[:1]))
    punten,_,tris,_,_,herkomst=delaunay_2d_cdt(punten,randen,vlakken,1,1e-7)
    for tri,delen in zip(tris,herkomst):
        if 0 not in delen:continue
        # Twee lussen over elkaar in de B betekenen een onbeschilderde opening.
        inkt=sum(0<i<=len(tekens) for i in delen)%2
        naad=any(i>len(tekens) for i in delen)
        yield INKT if inkt else DRUK if naad else KRIJT, [punten[i] for i in tri]


class Huis:
    def __init__(self,B,m):
        self.b,self.m=B,m
        self.rijk=B.detail>1 and B.rijk and not getattr(B,'web',False)
        self.w=m['x_oost_m']-m['x_west_m']
        self.d=m['y_noord_m']-m['y_zuid_m']
        self.u=m['loket_x_m']-m['x_west_m']
        self.v=self.u+m['loket_breedte_m']
        self.l=m['loket_y_m']-m['y_zuid_m']
        self.g,self.z=m['hoogte_goot_m'],m['hoogte_nok_m']
        self.a=m['y_dak_zuid_m']-m['y_zuid_m']
        self.e=self.d+m['achteroverstek_m']
        self.o=m['overstek_m']
        self.delen={}
        self.start=B.merk()

    def deel(self,naam):
        self.delen[naam]=self.b.merk()

    def lat(self,st,k,x0,x1,z0,z1,a,b):
        self.b.sdoos(st,k,x0,x1,z0,z1,a,b,rug=True)

    def blok(self,st,k,x,z,w,h,d,v):
        self.lat(st,k,x-w/2,x+w/2,z-h/2,z+h/2,d-v/2,d+v/2)

    def profiel(self,st,k,x0,x1,hoogte):
        """Extrudeer een doorlopend lijstprofiel langs de breedte van het vak."""
        links=[st.p(x0,z,d) for z,d in hoogte]
        rechts=[st.p(x1,z,d) for z,d in hoogte]
        self.b.vlak(k,links[::-1])
        self.b.vlak(k,rechts)
        for i in range(len(links)):
            self.b.vlak(k,[links[i-1],links[i],rechts[i],rechts[i-1]])

    def planken(self,st,u,v,z,h,d=-.056,k=HOUT):
        self.lat(st,VOEG if self.rijk else k,u,v,z,h,d-.018,d)
        if not self.rijk:return
        self.lat(st,LICHTHOUT,u,v,z,h,d-.031,d-.017)
        self.lat(st,BIES,u,v,h-.072,h-.036,d-.041,d-.029)
        n=ceil((v-u)/.104)
        for i in range(n):
            x=u+i*(v-u)/n+.0008
            y=u+(i+1)*(v-u)/n-.0008
            top=d+.015+.0013*sin(6.7*x)
            # Vellingkant, kraal en een terugliggende schaduwvoeg. Lichte verwering per plank.
            rij=[(x,d-.0006),(y,d-.0006),(y,top-.004),(y-.004,top),
                 (x+.014,top),(x+.012,top-.002),(x+.009,top),(x+.0045,top),(x,top-.0045)]
            onder=[st.p(q,z,t) for q,t in rij]
            boven=[st.p(q,h,t) for q,t in rij]
            naam=LICHTHOUT if k==HOUT and i%5 in (0,3) else k
            self.b.vlak(naam,onder)
            self.b.vlak(naam,boven[::-1])
            for a in range(len(rij)):
                self.b.vlak(naam,[onder[a],onder[a-1],boven[a-1],boven[a]])
            self.lat(st,BIES,x,x+.004,z+.026,h-.065,d-.034,d-.03)
            for hoogte in (z+.079,h-.043):
                self.b.staaf(LOOD,st.p(x+.024,hoogte,top-.001),st.p(x+.024,hoogte,top+.0017),.0035,7)

    def reeks(self,st,haakjes,k=LIJST,r=.014,d=.04):
        for a,b in zip(haakjes,haakjes[1:]):
            self.b.staaf(k,st.p(*a,d),st.p(*b,d),r,8 if self.rijk else 4)

    def boog(self,st,u,v,lo,hi,r):
        # De zijlichten hebben afgeronde bovenhoeken. Het deurlicht is bijna halfcirkelvormig.
        n=12 if self.rijk else 3
        r=min(r,(v-u)/2-.003,hi-lo-.002)
        def lijn(krimp):
            rij=[]
            for x,begin in ((v-r,0),(u+r,1)):
                for j in range(n+1):
                    a=(begin+j/n)*pi/2
                    rij.append((x+(r-krimp)*cos(a),hi-r+(r-krimp)*sin(a)))
            return rij
        pad=lijn(0)
        glas=[(u,lo),(v,lo)]+pad
        self.b.vlak(GLAS,[st.p(*p,-.045) for p in glas])
        for kant in (0,1):
            q=pad[kant*(n+1):(kant+1)*(n+1)]
            pt=(u if kant else v,hi)
            for d in ([-.07,-.016] if self.rijk else [-.016]):
                self.b.vlak(LIJST,[st.p(*p,d) for p in ([pt]+q[::-1] if d==-.016 else q+[pt])])
        if self.rijk:
            for k,breed,d in [(LIJST,.035,.003),(BIES,.013,.012)]:
                binnen=lijn(breed)
                for a,b,c,e in zip(pad,pad[1:],binnen,binnen[1:]):
                    self.b.vlak(k,[st.p(*q,d) for q in (a,b,e,c)])
                    self.b.vlak(k,[st.p(*c,d),st.p(*e,d),st.p(*e,-.048),st.p(*c,-.048)])
            for x in (u+.0175,v-.0175):
                self.blok(st,LIJST,x,(lo+hi-r)*.5,.035,hi-r-lo,-.02,.054)

    def wand(self,naam,st,X,soorten):
        self.deel(naam)
        g=self.g
        for u,v,k in zip(X,X[1:],soorten):
            if k=='-':continue
            x,y=u+.047,v-.047
            h=self.m['borstwering_m'] if k not in 'Ll' else 1.035
            t=self.m["bovenlicht_m"]
            if k!='D':
                self.planken(st,x,y,.095,h-.04)
                self.lat(st,ZOOM,x,y,.01,.135,-.096,.008)
                self.lat(st,LIJST,x,y,h-.05,h+.035,-.106,.02)
                self.lat(st,BLAD if k in 'Ll' else ZIJ,x-.01,y+.01,h+.032,h+.071,-.125,.17 if k=='L' else .052)
                if self.rijk:
                    self.profiel(st,BIES,x,y,[(h-.091,-.045),(h-.048,-.045),(h-.048,.021),(h-.06,.021),(h-.071,.014),(h-.089,.011)])
                    self.profiel(st,ZOOM,x,y,[(.133,-.054),(.15,-.054),(.15,-.015),(.138,.011),(.133,.011)])
                    if k=='L':
                        self.profiel(st,BLAD,x-.01,y+.01,[(h+.036,.167),(h+.069,.167),(h+.07,.175),(h+.065,.18),(h+.041,.18),(h+.035,.174)])
            else:
                self.lat(st,ROE,x,y,.025,.089,-.135,.038)
                self.planken(st,x+.031,y-.031,.106,.76,-.028)
                for q in (x+.024,y-.024):
                    self.blok(st,LIJST,q,1.10,.048,2.025,-.03,.075)
                for q in (.135,.75,2.06):
                    self.blok(st,LIJST,(x+y)/2,q,y-x-.094,.082,-.034,.073)
                self.lat(st,BIES,x+.047,y-.047,2.096,t-.036,-.074,.007)
                x+=.047
                y-=.047
                h=.716
                if self.rijk:
                    for q in (.32,1.83):
                        self.b.staaf(ROE,st.p(x-.05,q-.07,.014),st.p(x-.05,q+.07,.014),.012,10)
                    self.blok(st,KOPER,y+.016,1.05,.031,.164,.014,.016)
                    self.b.staaf(KOPER,st.p(y+.02,1.05,.021),st.p(y+.02,1.05,.086),.012,12)
                    self.b.staaf(KOPER,st.p(y+.02,1.05,.086),st.p(y-.102,1.05,.086),.014,12)
            # Geopend schuifloket. De doorgang onder het opgetrokken glas blijft vrij.
            onder=1.64 if k=='L' else h+.067
            self.b.vlak(GLAS,[st.p(p,z,-.041) for p,z in ((x,onder),(y,onder),(y,t-.035),(x,t-.035))])
            if k=='L':
                self.blok(st,LIJST,(x+y)/2,onder,y-x,.064,-.034,.066)
                self.blok(st,KOPER,(x+y)/2,onder-.031,.145,.015,.008,.032)
                if self.rijk:
                    for xx in (x+.031,y-.031):
                        self.blok(st,KOPER,xx,(t+1.105)/2,.016,t-1.11,.008,.019)
                        for zz in (1.177,1.58,2.091):
                            self.b.staaf(KOPER,st.p(xx,zz,.016),st.p(xx,zz,.022),.005,10)
                    for xx in ((x+y)/2-.065,(x+y)/2+.065):
                        self.b.staaf(KOPER,st.p(xx,onder,.001),st.p(xx,onder,.043),.010,12)
                    self.b.staaf(KOPER,st.p((x+y)/2-.07,onder,.043),st.p((x+y)/2+.07,onder,.043),.009,12)
            if self.rijk:
                for q in (x+.011,y-.011):
                    self.blok(st,BLAD,q,(t+onder)/2,.026,t-onder-.05,-.015,.028)
            self.lat(st,LIJST,u+.045,v-.045,t-.042,t+.039,-.107,.018)
            self.boog(st,u+.047,v-.047,t+.039,g-.059,.372 if k=='D' else .282 if naam.startswith("Wand") else .135)
            self.lat(st,LIJST,u+.047,v-.047,g-.062,g+.025,-.115,.027)
            if self.rijk:
                self.profiel(st,BIES,u+.046,v-.046,[(t-.055,-.015),(t-.037,-.015),(t-.035,.018),(t-.046,.025),(t-.055,.015)])
                for q in (u+.064,v-.064):
                    self.blok(st,ZIJ,q,(h+t)/2,.018,t-h-.086,-.002,.021)
        for x in X[1:-1]:
            self.blok(st,LIJST,x,g/2,.095,g,-.04,.105)
            if self.rijk:
                self.blok(st,BIES,x,1.155,.046,2.04,.017,.018)
                for z in (.14,t-.03,g-.094):
                    self.blok(st,LIJST,x,z,.122,.066,-.03,.137)

    def raamdoek(self,st,x,y,fase):
        """Los doek áchter een doorlopende ruit. Plooidiepte naar kamers.vitrage, niet historisch vastgelegd."""
        soort=self.m["raamdoek"]
        if soort=='geen':return
        if soort not in ('vlak','vitrage'):raise ValueError('Onbekend raamdoek '+soort)
        weefsel=stof(soort)
        z0=self.m['borstwering_m']+.094
        z1=self.m['bovenlicht_m']-.051
        u,v=x+.059,y-.059
        n=max(3,round((v-u)/.126)) # zelfde maat als interieur.toml [kamers.vitrage]
        stap=n*(8 if self.rijk else 3)
        diep=.012 if soort=='vitrage' else .0012
        def punt(i,boven):
            f=i/stap
            golf=sin(tau*n*f+fase+.06*sin(f*tau)+.09*boven)
            zoom=.002*cos(tau*f+fase)+.001*golf
            return st.p(u+f*(v-u),z1 if boven else z0+zoom,-.0675+diep*golf+.001*sin(f*tau+fase))
        lo=[punt(i,False) for i in range(stap+1)]
        hi=[punt(i,True) for i in range(stap+1)]
        for i in range(stap):
            self.b.vlak(weefsel,[lo[i],lo[i+1],hi[i+1],hi[i]])
        # De rol klemt tussen twee consoles tegen de binnenkant van de bovenregel.
        self.b.staaf(BLAD,st.p(u-.008,z1,-.068),st.p(v+.008,z1,-.068),.016,12 if self.rijk else 6)
        for t in (u,v):
            self.blok(st,ROE,t,z1+.009,.012,.054,-.078,.031)
        if self.rijk:
            # Zachte onderzoom, iets zwaarder weefsel op de omgeslagen rand.
            for a,b in zip(lo,lo[1:]):
                self.b.staaf(weefsel,a,b,.0025,5)


    def wanden(self):
        w,d,l,u,v=self.w,self.d,self.l,self.u,self.v
        self.deel('Vloer en plint')
        b=self.b
        for x0,x1,y0,y1 in [(0,w,0,d),(u,v,l,0)]:
            b.doos(VOEG,x0,y0,0,x1,y1,.052)
            n=ceil((x1-x0)/.157) if self.rijk else 1
            for i in range(n):
                b.doos(VLOER,x0+(x1-x0)*i/n+.001,y0+.001,.05,x0+(x1-x0)*(i+1)/n-.001,y1-.001,.08)
        self.deel('Hoekstijlen')
        for x,y in [(0,0),(w,0),(0,d),(w,d),(u,l),(v,l)]:
            b.doos(LIJST,x-.051,y-.051,0,x+.051,y+.051,self.g+.032)
            if self.rijk:
                for z,h in ((.09,.15),(.20,.031),(2.25,.067),(2.64,.097)):
                    b.doos(LIJST,x-.067,y-.067,z-h/2,x+.067,y+.067,z+h/2)
                for j in (-1,1):
                    b.doos(BIES,x+j*.038-.006,y-.058,.21,x+j*.038+.006,y+.058,2.215)
                for z,w1 in ((.186,.071),(2.583,.079),(2.696,.084)):
                    b.doos(BIES,x-w1,y-w1,z,x+w1,y+w1,z+.017)
        west=Stelsel((0,d,0),(-1,0,0))
        oost=Stelsel((w,0,0),(1,0,0))
        posten=[0,.8,1.53,2.28,d]
        self.wand('Wand aan de kant van de pijp',west,posten,'gggg')
        self.wand('Wand naar het groen',oost,[0,1.02,2.03,d],'ggg')
        # F33189 toont lichte velden. Op F93153 blijft het derde vak donker.
        # De ruit blijft in alle standen aanwezig. De afscherming is afzonderlijk vervangbaar.
        if self.m["raamdoek"]!='geen':
            self.deel("Raamdoeken")
            for j in (0,1,3):self.raamdoek(west,posten[j],posten[j+1],.71*j)
            self.raamdoek(oost,1.02,2.03,.86)
            if self.m["derde_vak"]:
                self.deel("Los scherm")
                self.raamdoek(west,posten[2],posten[3],1.42)
        self.wand('Spoorzijde',Stelsel((0,0,0),(0,-1,0)),[0,u,v,3.10,w],'g-gg')
        self.wand('Deur aan het pad',Stelsel((w,d,0),(0,1,0)),[0,1.46,2.51,w],'gDg')
        self.wand('Loket links',Stelsel((u,0,0),(-1,0,0)),[0,-l],'l')
        self.wand('Loket rechts',Stelsel((v,l,0),(1,0,0)),[0,-l],'l')
        self.wand('Schuifloket',Stelsel((u,l,0),(0,-1,0)),[0,v-u],'L')
        # Volledige bovenkant van het uitgebouwde loket. Zet het gat in de binnenwand niet weer dicht.
        b.doos(HOUT,u-.03,l-.03,self.g-.032,v+.03,.045,self.g+.03)
        b.doos(LIJST,u-.04,-.055,self.g-.07,v+.04,.055,self.g+.021)

    def kap(self):
        self.deel('Staande fels en boeiboorden')
        b,w,d,g,z,o,a,e=self.b,self.w,self.d,self.g,self.z,self.o,self.a,self.e
        x=w/2
        def hoogte(u):
            return z-abs(x-u)*(z-g)/(x+o)
        def baan(k,x0,x1,y0,y1,laag,hoog):
            onder=[(u,y,hoogte(u)+laag) for u,y in [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]]
            i=b.merk()
            b.hex(k,onder,[(u,y,h+hoog-laag) for u,y,h in onder])
            b.v[i:]=[(m,p) for m,p in b.v[i:] if not all(abs(v.x-x)<1.e-6 for v in p)]
        for kant in (-1,1):
            t=x+kant*(x+o)
            u,v=sorted([x,t])
            # De beschoten onderzijde is hout. Op het dak liggen afzonderlijke zinkbanen.
            baan(HOUT,u,v,a,e,-.078,-.009)
            baan(DAK,u,v,a,e,-.011,0)
            for y in (a,e):
                baan(LIJST,u,v,y-.033,y+.033,-.157,-.025)
                baan(ZIJ,u,v,y-.039,y+.039,-.052,-.014)
                if self.rijk:
                    baan(BIES,u,v,y-.044,y+.044,-.143,-.125)
                    baan(ROE,u,v,y-.041,y+.041,-.015,.009)
            b.doos(LIJST,t-.039,a,g-.139,t+.039,e,g-.029)
            b.doos(ROE,t-.046,a,g-.034,t+.046,e,g+.012)
            if self.rijk:
                eind=x+kant*.1415
                van,tot=sorted((eind,t))
                for i in range(9):
                    y=a+.025+(e-a-.05)*i/8
                    baan(ROE,van,tot,y-.008,y+.008,-.002,.029)
                    baan(DAK,van,tot,y-.017,y+.014,.025,.037)
                    baan(ROE,van,tot,y-.017,y-.012,.014,.0255)
                for hoogte_,diep in ((g-.103,.041),(g-.065,.042),(g-.009,.048)):
                    b.staaf(BIES if diep<.045 else ROE,(t+kant*diep,a,hoogte_),
                            (t+kant*diep,e,hoogte_),.011,10)
                # Omslag van het metaal om de druiprand en aparte beugels op de boei.
                b.doos(LOOD,t-.047,a,g-.049,t+.047,e,g-.036)
                for i in range(8):
                    y=a+.102+i*(e-a-.204)/7
                    b.doos(ROE,t-.049,y-.012,g-.118,t+.049,y+.012,g-.044)
                    b.staaf(LOOD,(t,y,g-.093),(t+kant*.055,y,g-.093),.006,8)
                for i in range(15):
                    y=a+.152+(e-a-.304)*i/14
                    baan(BLAD,u,v,y-.03,y+.03,-.163,-.077)
            for y in (0,d):
                if kant<0:
                    b.doos(LIJST,.018,y-.06,g-.03,w-.018,y+.06,g+.032)
                # Twee gevelhelften met verticale beschieting.
                n=17 if self.rijk else 1
                for j in range(n):
                    p=x+kant*(x-.025)*j/n
                    q=x+kant*(x-.025)*(j+1)/n
                    p,q=sorted((p,q))
                    ys=y+(.002 if j%2 else 0)
                    B=[(p,ys+.036,g),(q,ys+.036,g),(q,ys+.036,hoogte(q)-.066),(p,ys+.036,hoogte(p)-.066)]
                    i=b.merk()
                    b.hex(ZIJ if j%4 else LICHTHOUT,B,[(u,yy-.072,h) for u,yy,h in B])
                    if j==0:
                        b.v[i:]=[(m,p) for m,p in b.v[i:] if not all(abs(v.x-x)<1.e-6 for v in p)]
        self.nokvoet()
        if self.rijk:
            # Kraal tegen de onderkant van de windveren, inclusief terugliggende schaduwvoeg.
            for yy in (a-.041,e+.041):
                for kant in (-1,1):
                    b.staaf(ZIJ,(x,yy,z-.135),(x+kant*(x+o),yy,g-.135),.009,10)
                    for i in range(4):
                        u=x+kant*(.36+i*.56)
                        b.staaf(LOOD,(u,yy-.009,hoogte(u)-.087),(u,yy+.009,hoogte(u)-.087),.007,8)
        self.deel('Luifel en schoren')
        p=self.m["steun_vanaf_hoek_m"]
        y=a+.16
        b.doos(LIJST,p-.059,y-.059,0,p+.059,y+.059,hoogte(p)-.093)
        for h,breed in ((.10,.154),(.25,.135),(2.23,.14),(2.59,.16)):
            b.doos(LIJST,p-breed/2,y-breed/2,h-.065,p+breed/2,y+breed/2,h+.065)
        if self.rijk:
            for z0,r in ((.178,.082),(.312,.073),(2.313,.079),(2.495,.087),(2.676,.094)):
                b.doos(BIES,p-r,y-r,z0,p+r,y+r,z0+.025)
            for x1 in (.145,1.46,2.51,w-.145):
                z1=hoogte(x1)-.146
                b.doos(LIJST,x1-.043,d-.065,g-.035,x1+.043,d+.065,z1+.05)
                b.doos(LIJST,x1-.049,d+.044,z1-.027,x1+.049,e-.05,z1+.038)
                b.staaf(LIJST,(x1,d+.036,g-.068),(x1,d+.47,z1-.008),.058,4)
                b.staaf(LOOD,(x1-.054,d+.376,z1-.052),(x1+.054,d+.376,z1-.052),.012,8)
            for x1 in (.05,w-.05):
                for y1 in (.13,1.48,d-.14):
                    b.staaf(LIJST,(x1,y1,g-.231),(x1+(-.282 if x1<2 else .282),y1,g-.031),.055,4)
        for px in (self.u,self.v,p):
            b.doos(LIJST,px-.045,a,hoogte(px)-.249,px+.045,d+.24,hoogte(px)-.127)
            if self.rijk:
                b.staaf(LIJST,(px,-.014,2.49),(px,-.49,hoogte(px)-.169),.056,4)
        b.staaf(LIJST,(p,y,2.29),(p,-.62,hoogte(p)-.22),.056,4)
        for y in (a-.04,e+.04):
            b.doos(LIJST,x-.04,y-.032,z-.413,x+.04,y+.032,z+.18)
            b.doos(BIES,x-.86,y-.031,z-.321,x+.86,y+.031,z-.259)
            if self.rijk:
                b.doos(ZIJ,x-.789,y-.033,z-.31,x+.789,y+.033,z-.294)
                for sign in (-1,1):
                    b.staaf(LOOD,(x+sign*.637,y-.045,z-.281),(x+sign*.637,y+.045,z-.281),.014,12)
            h=self.m['spits_m']
            self.draai(LIJST,x,y,[(z+.065,.062),(z+.21,.059),(z+.25,.098),(z+.267,.097),
                     (z+.293,.059),(z+.325,.045),(z+.36,.062),(z+.389,.046),(z+.433,.030),
                     (z+.468,.05),(z+.53,.047),(z+h-.070,.010),(z+h,.003)],16)
            if self.rijk:
                for t in (.255,.431):
                    self.draai(BIES,x,y,[(z+t-.01,.058),(z+t,.077),(z+t+.009,.067)],16)

    def draai(self,k,x,y,rij,n=16):
        n=n if self.rijk else 7
        r=[[(x+straal*cos(j*tau/n),y+straal*sin(j*tau/n),z) for j in range(n)] for z,straal in rij]
        self.b.vlak(k,r[0][::-1])
        for p,q in zip(r,r[1:]):
            for j in range(n):
                self.b.vlak(k,[p[j-1],p[j],q[j],q[j-1]])
        self.b.vlak(k,r[-1])


    def nokvoet(self):
        """Gezette kap over de twee dakschilden. Een smalle sponning draagt het beschilderde hout."""
        x,z=self.w/2,self.z
        st=Stelsel((x,0,z),(1,0,0))
        f=(z-self.g)/(x+self.o)
        begin,eind=self.a+.225,self.e-.225
        # Volledige lengte, met omgezette randen. De draagregel vult ook de sponning tussen de felsen.
        wang=[(.041,.052),(.039,.059),(.024,.068),(.016,.09),
              (-.136*f+.013,.136),(-.142*f+.009,.142),(-.142*f-.0006,.142),
              (-.126*f-.0006,.126),(-.126*f+.003,.126),(-.068*f+.008,.068)]
        rand=wang+[(.003,0)]+[(h,-u) for h,u in wang[::-1]]
        self.profiel(st,DAK,self.a-.017,self.e+.017,rand)
        # Gootje, lage lijst en schuine afdichting tussen de regel en het bord.
        self.profiel(st,ZOOM,begin-.005,eind+.005,[(.040,-.051),(.046,-.046),(.046,.046),(.040,.051)])
        if self.rijk:
            for s in (-1,1):
                self.b.staaf(LOOD,(x+s*.053,begin,z+.041),(x+s*.053,eind,z+.041),.003,8)

    def steunijzer(self, kant, eind):
        """De twee eindpunten liggen in de pennen van de wandbeugel en de schoen op het schuine dak."""
        b=self.b
        x=self.w/2
        y=(self.e+self.a)/2
        z=self.z
        f=(z-self.g)/(x+self.o)
        # De vage plekken bij de schouders volgen F24191. Bouten en maat van het ijzer zijn invullingen.
        boven=Vector((x+kant*.077,y+eind*1.902,z+.746))
        onder=Vector((x+kant*.568,y+eind*1.970,z-.568*f+.039))
        l=Vector((kant,0,0))
        n=Vector((kant*f,0,1)).normalized()
        dw=Vector((0,1,0))
        def pen(k,a,d,r,seg=10):
            # Gesloten pen. Alle doppen volgen de as, ook op het dak.
            p,q=Vector(a),Vector(d)
            as_=(q-p).normalized()
            u=as_.orthogonal().normalized()*r
            v=as_.cross(u)
            ring=[u*cos(tau*i/seg)+v*sin(tau*i/seg) for i in range(seg)]
            b.vlak(k,[p+w for w in reversed(ring)])
            b.vlak(k,[q+w for w in ring])
            for i,o in enumerate(ring):
                a0=ring[i-1]
                b.vlak(k,[p+a0,p+o,q+o,q+a0])
        # Platte schoen met dezelfde helling als het dak, vrij van alle staande naden.
        def grond(u,v):
            return Vector((x+kant*.568+u,onder.y+v,z-(.568+kant*u)*f))
        voet=[grond(u,v) for u,v in ((-.084,-.041),(.084,-.041),(.084,.041),(-.084,.041))]
        b.hex(LOOD,[p-.001*n for p in voet],[p+.007*n for p in voet])
        plaat=Stelsel((x,y,z),(kant,0,0))
        self.blok(plaat,ROE,kant*eind*1.902,.746,.124,.088,.043,.008)
        # Smalle strip met een oog in beide vorken. In de lichte stand volstaat een eenvoudige stang.
        as_=(onder-boven).normalized()
        if self.rijk:
            pen(ROE,boven,onder,.009,12)
            for hart,dragend,richting,breed in ((boven,l,as_,.030),(onder,n,-as_,.031)):
                # Wangen aan weerszijden van het oog. Basis tot in de voetplaat, bovenzijde op de pen.
                vlak=dragend.cross(dw).normalized()
                for s in (-1,1):
                    laag=hart+dw*(s*.013-.0025)
                    pts=[laag+vlak*u+dragend*v for u,v in
                         ((-.021,-breed-.002),(.021,-breed-.002),(.014,.007),(0,.015),(-.014,.007))]
                    if (pts[1]-pts[0]).cross(pts[2]-pts[0]).dot(dw)<0:pts.reverse()
                    b.vlak(ROE,pts[::-1])
                    b.vlak(ROE,[p+dw*.005 for p in pts])
                    for j,q in enumerate(pts):
                        p=pts[j-1]
                        b.vlak(ROE,[p,q,q+dw*.005,p+dw*.005])
                pen(ROE,hart-dw*.010,hart+dw*.010,.014,14)
                pen(LOOD,hart-dw*.018,hart+dw*.018,.0065)
                for s in (-1,1):
                    pen(ROE,hart+dw*(s*.017),hart+dw*(s*.022),.009,6)
                pen(LOOD,hart+richting*.018,hart+richting*.056,.011)
            for s in (-1,1):
                p=grond(s*.057,0)
                pen(ROE,p+n*.006,p+n*.009,.011,12)
                pen(ROE,p+n*.008,p+n*.016,.0075,6)
                p=boven+dw*(s*.044)
                pen(LOOD,p-l*.031,p-l*.024,.007,8)
        else:
            b.staaf(ROE,boven-l*.033,boven,.013,6)
            b.staaf(ROE,boven,onder,.009,6)
            b.staaf(ROE,onder,onder-n*.033,.013,6)


    def nokbord(self):
        self.deel("Tweezijdig nokbord M.B.S.")
        z=self.z+.045
        x=self.w/2
        y=(self.a+self.e)/2
        q=(self.e-self.a-.45)/2
        h=self.m['hoogte_bord_m']-z
        zijde=lijnen((q,0),(q,.438),(q-.115,.45,q-.276,.58,q-.285,.745),
                     (q-.324,.768),(q-.38,h),n=8 if self.rijk else 3)
        vorm=zijde+[(-i,j) for i,j in reversed(zijde)]
        st=Stelsel((x,y,z),(-1,0,0))
        for a,b in zip(vorm,vorm[1:]+vorm[:1]):
            self.b.vlak(LIJST,[st.p(*a,-.04),st.p(*b,-.04),st.p(*b,.04),st.p(*a,.04)])
        plaat=list(bordvlakken(vorm,h,self.rijk))
        for k in (-1,1):
            st=Stelsel((x,y,z),(k,0,0))
            for materiaal,drie in plaat:
                self.b.vlak(materiaal,[st.p(u,v,.04) for u,v in drie])
            for s in (-1,1):
                self.steunijzer(k,s)
                if self.rijk:
                    for j in range(4):
                        for u in (1.84,.687):
                            v=(j+.49)*h/4
                            self.b.staaf(LOOD,st.p(s*u,v,.038),st.p(s*u,v,.0435),.008,8)

    def hangbord(self):
        import bpy
        self.deel("Bord onder de kap")
        st=Stelsel((self.w/2,self.a-.055,0),(0,-1,0))
        u=self.m["gevelbord_breedte_m"]/2
        z=self.m["gevelbord_onder_m"]
        t=self.m["gevelbord_boven_m"]
        h=z+.47*(t-z)
        self.lat(st,LIJST,-u,u,z,t,-.056,0)
        self.lat(st,KRIJT,-u+.018,u-.018,h,t-.017,0,.012)
        for s in (-1,1):
            self.blok(st,STAAL,s*.805,t+.015,.039,.334,-.057,.012)
        # Brede, smalle, brede kolom. Geen zelfbedachte uren of bestemmingen.
        for i,(l,r) in enumerate([(-u,-.464),(-.464,.196),(.196,u)]):
            self.lat(st,INKT,l+.012,r-.012,z+.018,h-.008,0,.011)
            if self.rijk:
                for j in range(1,7):
                    self.blok(st,DRUK,(l+r)/2,z+.03+j*.059,r-l-.075,.005,.012,.001)
                for k in range(1,3):
                    self.blok(st,DRUK,l+(r-l)*k/3,z+.225,.003,.390,.012,.001)
        if not self.rijk:return
        for sign in (-1,1):
            self.blok(st,ROE,sign*(u-.029),.5*(t+z),.026,t-z-.008,.015,.013)
            for y in (t-.046,z+.041,h):
                self.b.staaf(LOOD,st.p(sign*(u-.033),y,.017),st.p(sign*(u-.033),y,.025),.012,10)
        for y in (t-.009,z+.01,h):
            self.blok(st,ZIJ,0,y,2*u-.025,.019,.016,.018)
        # Onleesbare tekst alleen als wisselende afdruk van de regelgroepen.
        for j,(p,q) in enumerate(((-1.32,-.51),(-.425,.152),(.244,1.353))):
            for i in range(7):
                if (j,i) in ((0,3),(2,0),(2,1)):continue
                for m in range(4):
                    lengte=(q-p)/4
                    fractie=.44+.26*sin(17.2*i+7.61*j+m*5.2)
                    self.blok(st,DRUK,p+(m+.45)*lengte,z+.06+i*.052,lengte*fractie,.017+.009*(i==5),.015,.0014)
        for i in range(2):
            for j in range(7):
                x=-1.138+.38*j
                self.blok(st,ZIJ,x,h+.065+i*.084,.209+.081*sin(i+j*3.4),.026,.015,.001)
        # F33189. Alleen de kop laat zich over de gehele breedte lezen.
        letter=bpy.data.curves.new("Kop_MBS","FONT")
        ob=bpy.data.objects.new("Kop_MBS",letter)
        try:
            letter.body="MAAS - BUURTSPOORWEG"
            letter.resolution_u=4
            letter.fill_mode='FRONT'
            me=ob.to_mesh()
            p=[v.co for v in me.vertices]
            a,b=min(v.x for v in p),max(v.x for v in p)
            lo,hi=min(v.y for v in p),max(v.y for v in p)
            for tri in me.loop_triangles:
                self.b.vlak(INKT,[st.p((p[i].x-a)/(b-a)*2.46-1.23,t-.223+(p[i].y-lo)/(hi-lo)*.157,.014)
                                  for i in tri.vertices])
        finally:
            ob.to_mesh_clear()
            bpy.data.objects.remove(ob)
            bpy.data.curves.remove(letter)
        self.blok(st,DRUK,0,t-.267,2.52,.007,.013,.001)
        for u in (-1.36,0,1.36):
            self.blok(st,DRUK,u,h+.110,.006,.173,.013,.001)

    def inrichting(self):
        b=self.b
        x,y=self.m['kachelpijp_m']
        x-=self.m['x_west_m']
        y-=self.m['y_zuid_m']
        g=self.g+(x+self.o)/(self.w/2+self.o)*(self.z-self.g)
        self.deel('Kachelpijp')
        t=self.m["pijphoogte_m"]
        assert t>=3.33
        self.draai(STAAL,x,y,[(g-.12,.071),(3.317,.071),(3.322,.079),(3.35,.079),(3.36,.071)])
        self.draai(LOOD,x,y,[(g-.074,.164),(g+.066,.102),(g+.091,.092),(g+.115,.087)])
        if self.rijk:
            self.draai(ROE,x,y,[(g+.094,.09),(g+.105,.095),(g+.124,.092)],20)
            self.draai(INKT,x,y,[(3.356,.068),(3.361,.068)],24)
        if t>3.37:
            self.deel("Verlengstuk")
            self.draai(STAAL,x,y,[(3.34,.073),(t-.155,.073),(t-.14,.084),(t-.012,.084),(t,.079)])
            for z in (3.80,t-.146,t-.026):
                if z>t:continue
                self.draai(LOOD,x,y,[(z,.085),(z+.006,.088),(z+.019,.088),(z+.023,.084)])
            if self.rijk:
                self.draai(INKT,x,y,[(t-.004,.071),(t+.0007,.071)])
                for z in (3.79,t-.13):
                    b.staaf(ROE,(x-.091,y,z+.012),(x-.067,y,z+.012),.009,10)
        if not self.m['inrichting']:return
        self.deel("Kachel en vloerplaat")
        a=.443
        b.doos(ROE,.12,.17,.081,.87,1.026,.101)
        self.draai(STAAL,a,y,[(.105,.255),(.19,.254),(.23,.182),(.39,.216),(.68,.198),(.714,.246),(.759,.235),(.789,.196)],32)
        b.staaf(STAAL,(a,y,.769),(a,y,1.61),.065,16)
        b.staaf(STAAL,(a,y,1.56),(x,y,1.80),.067,16)
        b.staaf(STAAL,(x,y,1.755),(x,y,g-.079),.071,16)
        if self.rijk:
            for z in (.191,.38,.678,.75):
                r=.26 if z<.2 else .219 if z<.7 else .24
                self.draai(ROE,a,y,[(z,r),(z+.014,r)],24)
            b.doos(STAAL,.601,y-.136,.405,.689,y+.136,.628)
            b.doos(INKT,.688,y-.109,.421,.699,y+.109,.615)
            for q in range(5):
                b.doos(ROE,.697,y-.072+q*.029,.449,.704,y-.059+q*.029,.522)
            for q in (.433,.573):
                b.staaf(ROE,(.682,y-.121,q),(.682,y-.121,q+.042),.012,10)
            for h in (.868,1.555):
                self.draai(ROE,a,y,[(h,.07),(h+.027,.07)],20)
            b.staaf(KOPER,(.695,y+.07,.531),(.749,y+.07,.531),.017,12)
            for h1 in (.47,.592):
                for y1 in (y-.087,y+.087):
                    b.staaf(ROE,(.696,y1,h1),(.706,y1,h1),.007,12)
            for h1 in (.22,.681,.793):
                self.draai(LOOD,a,y,[(h1-.006,.198),(h1,.212),(h1+.004,.209)],24)
        self.deel('Loketblad en voorraadkast')
        u,v=self.u,self.v
        b.doos(BLAD,u+.084,self.l+.088,1.054,v-.084,self.l+.452,1.102)
        for j in range(2):
            p=u+.10+j*.409
            b.doos(HOUT,p,self.l+.14,.108,p+.39,self.l+.381,1.052)
            if self.rijk:
                for k in range(4):
                    z=.15+.217*k
                    b.doos(BLAD,p+.015,self.l+.38,z,p+.377,self.l+.407,z+.20)
                    b.doos(KOPER,p+.126,self.l+.405,z+.098,p+.282,self.l+.414,z+.158)
                    b.doos(KRIJT,p+.139,self.l+.413,z+.108,p+.268,self.l+.416,z+.145)
                    for xx in (p+.15,p+.25):
                        b.staaf(KOPER,(xx,self.l+.4,z+.069),(xx,self.l+.445,z+.069),.008,10)
                    b.staaf(KOPER,(p+.142,self.l+.445,z+.069),(p+.258,self.l+.445,z+.069),.009,12)
        # Zijtafel naast de uitbouw. De looplijn van de deur naar het schuifraam blijft vrij.
        b.doos(BLAD,2.29,.15,1.035,3.42,.62,1.093)
        for x in (2.34,3.366):
            for y in (.2,.57):
                b.doos(BLAD,x-.038,y-.038,.076,x+.038,y+.038,1.036)
        if self.rijk:
            for x in (2.34,3.366):
                b.doos(BLAD,x-.024,.205,.28,x+.024,.568,.336)
                b.doos(BLAD,x-.022,.20,.921,x+.022,.572,1.043)
            for y in (.2,.57):
                b.doos(BLAD,2.35,y-.017,.921,3.36,y+.017,1.041)
            b.doos(BLAD,2.35,.364,.26,3.36,.397,.322)
            for q in (2.34,3.365):
                b.staaf(KOPER,(q,.608,.986),(q,.611,.986),.009,8)
        self.deel("Bank en schap")
        w,d=self.w,self.d
        b.doos(BLAD,w-.53,.31,.479,w-.093,d-.17,.536)
        for j in range(3):
            y=.38+j*1.19
            b.doos(LIJST,w-.491,y,.075,w-.14,y+.081,.48)
            if self.rijk:
                b.staaf(LIJST,(w-.18,y,.148),(w-.49,y,.47),.038,4)
        for z in (.658,.79,.925):
            b.doos(BLAD,w-.144,.305,z,w-.093,d-.164,z+.102)
        for y in (1.293,2.676):
            b.doos(LIJST,.126,y,.078,.193,y+.08,1.846)
        for z in (.52,1.02,1.42,1.85):
            b.doos(BLAD,.09,1.24,z,.395,2.812,z+.041)
        if not self.rijk:return
        self.deel('Losse inrichting')
        for j in range(5):
            p=1.392+j*.236
            b.doos(BOEK if j%2 else KRIJT,.171,p,1.463,.315,p+.205,1.625)
            b.doos(ZIJ,.314,p+.027,1.49,.317,p+.175,1.579)
        def oor(x,y,z):
            arm=[(x+.035+.039*cos(t*pi/10),y,z+.035*sin(t*pi/10)) for t in range(-4,6)]
            for a,c in zip(arm,arm[1:]):
                b.staaf(LICHT,a,c,.006,6)
        for j in range(5):
            p=1.449+j*.229
            oor(.278,p,1.127)
            self.draai(LICHT,.278,p,[(1.063,.044),(1.074,.039),(1.18,.056),(1.187,.052),(1.176,.05),(1.091,.033)],20)
        self.draai(EMAIL,2.58,.357,[(1.093,.141),(1.114,.154),(1.284,.152),(1.298,.162),(1.308,.159),(1.341,.076)])
        self.draai(KOPER,2.58,.357,[(1.340,.03),(1.373,.019),(1.398,.035)])
        for s in (-1,1):
            b.staaf(INKT,(2.58+s*.134,.357,1.263),(2.58+s*.199,.357,1.267),.016,10)
        for j in range(3):
            oor(2.96+j*.127,.441,1.154)
            self.draai(LICHT,2.96+j*.127,.441,[(1.093,.031),(1.10,.038),(1.197,.044),(1.204,.044),(1.208,.042),(1.207,.039),(1.114,.033)],24)
            self.draai(EMAIL,2.96+j*.127,.441,[(1.197,.0444),(1.202,.0444)],24)
        b.staaf(INKT,(2.88,1.44,2.44),(2.88,1.44,3.08),.006,8)
        self.draai(EMAIL,2.88,1.44,[(2.292,.15),(2.305,.164),(2.412,.041),(2.453,.036)])
        self.draai(LICHT,2.88,1.44,[(2.192,.028),(2.224,.064),(2.268,.065),(2.313,.029)])

def stof(soort):
    """Voor de geplooide proef laat een opener weefsel ook rechtstreeks licht door."""
    if soort!='vitrage':return LINNEN
    import bpy
    naam='mbs_vitrage'
    if naam not in bpy.data.materials:
        m=bpy.data.materials[LINNEN].copy()
        m.name=naam
        bs=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        bs.inputs['Alpha'].default_value=.76
    return naam


def markeer_doorkijk(objs,begin,eind):
    """Bewaar het zicht door de ruiten in de lichte stationsuitvoer, ook na knippen en lassen."""
    if 'stoffering' not in objs:return
    me=objs['stoffering'].data
    veld=me.attributes.get('web_doorkijk') or me.attributes.new('web_doorkijk','INT','FACE')
    for i in range(begin,eind):
        veld.data[i].value=1


def bouw_mbs(B,m):
    materialen()
    h=Huis(B,m)
    h.wanden()
    h.kap()
    h.nokbord()
    h.hangbord()
    h.inrichting()
    o=Vector((m['x_west_m'],m['y_zuid_m'],m['stoep_m']))
    for k,p in B.v[h.start:]:
        for v in p:
            v+=o
    if B.delen.get('stoffering') is B.v:
        begin,eind=h.start,B.merk()
        B.na_objecten.append(lambda objs: markeer_doorkijk(objs,begin,eind))
    return h
