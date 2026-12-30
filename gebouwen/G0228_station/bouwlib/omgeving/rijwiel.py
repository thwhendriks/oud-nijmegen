"""E3.2 • rijwielbewaarplaats, peilbeeld 1935–1939.

Vaste aanzichten in gebouw.toml. Interieur en opschrift zijn afzonderlijke aannamen.
Alle afstanden in meters, de z-maten zijn hoogten in de assen van het station.
"""
from math import ceil, pi, sin, cos
import bpy
import bmesh
from mathutils import Vector, Matrix
from ..geo import Stelsel
from ..materialen import _basis, _ruis
from .stalling_detail import (STAAND, LIGGEND, IVOOR, LIJST, EIKEN, STEEN, KRUK, IJZER,
                               stoffen, fijnwerk, schaaf, bossing, beslag, scharnier, schroef)

PAN = "stalling_pan"
PROFIEL = [(0, 0), (3, 5), (10, 5), (13, 9), (19, 9), (26, 4), (29, -1), (35, -4), (38, -9)]
KRAAL = [(0, 0), (3, 5), (6, 6), (9, 5), (12, 1), (17, -3)]


def _pannen():
    if PAN in bpy.data.materials:
        return
    mat, k, bs = _basis(PAN)
    p = k.n("ShaderNodeNewGeometry").outputs["Position"]
    klei = _ruis(k, p, 4.7, 4, .64, .83)
    stof = _ruis(k, p, 96, 3, .64)
    aanslag = k.ramp(_ruis(k, p, .57, 6, .69), .47, .77)
    rood = k.mix(k.ramp(klei, .24, .69), (.083, .027, .014, 1), (.335, .104, .041, 1))
    vlek = k.mix(aanslag, rood, (.049, .041, .023, 1))
    k.nt.links.new(vlek, bs.inputs["Base Color"])
    bs.inputs["Roughness"].default_value = .77
    bult = k.n("ShaderNodeBump", ins={"Height": stof, "Strength": .71, "Distance": .003})
    k.nt.links.new(bult.outputs[0], bs.inputs["Normal"])
    mat.diffuse_color = (.248, .066, .028, 1)


def _deel(B, naam):
    vorm = "noord_" + naam
    B.vorm(vorm)
    B.plaats("stoffering." + vorm + "_0", vorm, Matrix.Identity(4))


def _plank(B, st, mat, a, b, z, t, d, dik, r=.003):
    if fijnwerk(B):
        schaaf(B, st, mat, a, b, z, t, d, dik, r)
    else:
        B.sdoos(st, mat, a, b, z, t, d-dik, d, True)


def _metsel(B, st, a, b, z, t, diepte=0):
    """Halfsteens verband. Een terugliggende voeg tussen de afzonderlijke strekken."""
    vol = fijnwerk(B)
    B.sdoos(st, "stalling_kalk" if vol else "baksteen", a, b, z, t, diepte-.136, diepte+.021, True)
    if not vol:
        return
    n = round((t-z)/.063)
    for i in range(n):
        h = z+i*(t-z)/n
        x = a-.109*(i%2)
        while x < b:
            l, r = max(a, x)+.0045, min(b, x+.218)-.0045
            if r-l > .015:
                uit = diepte+.031+.0029*sin(x*311.23+19*i)
                schaaf(B, st, STEEN, l, r, h+.005, h+(t-z)/n-.005, uit, .018, .003)
            x += .218


def _veld(B, st, a, b, z, t, d=.017, mat=IVOOR):
    """Licht ingelijst vlak, materiaal C. De lichte rechthoeken op F33007 hebben een donkere binnenbies."""
    B.sdoos(st, mat, a, b, z, t, d-.055, d, True)
    if fijnwerk(B):
        bossing(B, st, LIJST, a, b, z, t, d+.025, PROFIEL)
        bossing(B, st, STAAND, a+.038, b-.038, z+.038, t-.038, d+.016, KRAAL)
        bossing(B, st, LIJST, a+.055, b-.055, z+.055, t-.055, d+.013, [(0,0),(13,-13)])


def _lichten(B, st, a, b, z, t, n):
    """Vlakke glasbladen in doorlopende openingen, ook van binnen afgelijst."""
    for i in range(n):
        l = a+(b-a)*i/n
        r = a+(b-a)*(i+1)/n
        v, w = l+.029, r-.029
        B.vlak("glas", [st.p(x,y,-.002) for x,y in ((v,z),(w,z),(w,t),(v,t))])
        if i:
            _plank(B, st, STAAND, l-.029, l+.029, z, t, .049, .125)
        if fijnwerk(B):
            bossing(B, st, LIJST, v, w, z, t, .018, [(0,0),(12,-1),(19,-20)])
            bossing(B, st, EIKEN, v, w, z, t, -.036, [(0,0),(14,0),(23,-32)], -1)
    for x in (a, b-.029):
        _plank(B, st, STAAND, x, x+.029, z, t, .049, .125)


def _wand(B, d, p, q, z, top, vensters=(), portiek=False):
    st = Stelsel((*p,0), (q[1]-p[1],p[0]-q[0],0))
    lengte = (Vector(q)-Vector(p)).length
    plint = d["plint_m"]
    laag, hoog = d["venster_onder_m"], d["venster_boven_m"]
    dorpel, licht = d["etalage_boven_m"], d["ruitjes_onder_m"]
    velden = list(map(tuple, vensters))
    if portiek:
        velden.append((p[1]-d["portiek_y_m"][0][0],p[1]-d["portiek_y_m"][1][1],"toegang"))
    vorige = 0
    for a,b,soort in sorted(velden)+[(lengte,lengte,"einde")]:
        if a-vorige > .01:
            B.sdoos(st, STAAND, vorige, a, plint, hoog, -.124, .006, True)
            if fijnwerk(B):
                for x in (vorige+.018, a-.102):
                    _plank(B,st,STAAND,x,x+.084,plint,hoog+.011,.063,.071)
                if a-vorige>.29:
                    _plank(B,st,LIGGEND,vorige+.10,a-.1,licht-.11,licht,.05,.058)
                if a-vorige>.85:
                    n = ceil((a-vorige)/.175)
                    for i in range(n):
                        x = vorige+(i+.5)*(a-vorige)/n
                        B.sdoos(st,STAAND,x-.009,x+.009,plint,hoog,.004,.028)
        if soort == "einde":
            break
        vorige = b
        if soort == "toegang":
            continue
        _plank(B, st, LIGGEND, a, b, plint, laag, .049, .17)
        if soort == "hoog":
            _veld(B,st,a,b,laag,hoog)
        else:
            _veld(B,st,a,b,laag,dorpel)
            _plank(B,st,LIGGEND,a,b,dorpel,licht,.055,.175)
            _lichten(B,st,a,b,licht,hoog,6 if soort!="kort" else 3)
        if fijnwerk(B):
            _plank(B,st,LIJST,a-.025,b+.025,laag-.056,laag-.018,.088,.072)
            for x in (a-.05,b+.05):
                for y in (laag+.06,licht-.064,hoog-.075):
                    schroef(B,st,x,y,.063,r=.005,hoek=x+y)
    stukken = [(0,lengte)]
    if portiek:
        l,r,_ = velden[-1]
        stukken = [(0,l),(r,lengte)]
        _plank(B,st,LIGGEND,l,r,2.38,top,.033,.162)
    for a,b in stukken:
        _metsel(B,st,a,b,z,plint)
        _plank(B,st,LIGGEND,a,b,hoog,top,.038,.187)
        if fijnwerk(B):
            _plank(B,st,LIGGEND,a,b,hoog+.017,hoog+.102,.058,.032)
            _plank(B,st,"hardsteen",a,b,plint-.049,plint+.003,.061,.215)
            _plank(B,st,LIGGEND,a,b,top-.12,top,.069,.056)
    if portiek:
        return st, l, r


def _boei(B,x0,x1,y0,y1,top,dik,portiek=False):
    z = top-dik
    B.doos(LIJST,x0+.008,y0+.008,z,x1-.008,y1-.008,top-.043)
    B.doos("dakleer",x0,y0,top-.043,x1,y1,top)
    hoeken = [(x0,y0),(x1,y0),(x1,y1),(x0,y1)]
    for p,q in zip(hoeken,hoeken[1:]+hoeken[:1]):
        st = Stelsel((*p,0), (q[1]-p[1],p[0]-q[0],0))
        w = (Vector(q)-Vector(p)).length
        _plank(B,st,LIJST,0,w,z,top-.044,.014,.028)
        if not fijnwerk(B):
            if B.detail and not portiek:
                for fractie in (.14,.29,.51,.73):
                    h = z+dik*fractie
                    B.vlak(LIJST,[st.p(u,v,uit) for u,v,uit in ((0,h,.046),(w,h,.046),(w,h+.037,.015),(0,h+.037,.015))])
            continue
        _plank(B,st,"zink",-.028,w+.028,top-.049,top+.011,.037,.052)
        if not portiek:
            for fractie in (.14,.29,.51,.73):
                h = z+dik*fractie
                # Werk de horizontale wel rondom in verstek. Gelijke dieptes ontmoeten elkaar op de bissectrice.
                profiel = [(.012,0),(.038,0),(.042,.006),(.042,.021),(.051,.026),
                           (.055,.032),(.051,.038),(.044,.042),(.012,.042)]
                for (u,l),(v,r) in zip(profiel,profiel[1:]):
                    B.vlak(LIJST,[st.p(-u,h+l,u),st.p(w+u,h+l,u),st.p(w+v,h+r,v),st.p(-v,h+r,v)])
    if fijnwerk(B):
        for i in range(1,ceil(y1-y0)):
            y = y0+i*(y1-y0)/ceil(y1-y0)
            B.doos("dakleer",x0+.055,y,top-.01,x1-.055,y+.048,top+.007)


def _dakvlak(B, p, q, a, b):
    """Opgebogen zijsluitingen per pan. Snijd iedere rij schuin langs de noord- en zuidkeper af."""
    punten = [p,q,b] if a == b else [p,q,b,a]
    B.vlak(PAN if fijnwerk(B) else "dakpan",punten)
    if not fijnwerk(B):
        return
    u = q-p
    w = u.length
    u.normalize()
    terug = (a-p).dot(u)
    omhoog = a-p-terug*u
    rijen = round(omhoog.length/.332)
    n = u.cross(omhoog).normalized()
    stap = w/round(w/.235)
    for j in range(rijen):
        v, t = j/rijen,(j+1)/rijen
        def profiel(x):
            f = x/stap
            return .014+.027*(.5+.5*cos(2*pi*f))**2+.003*sin(33.7*f+17*j)
        def rij(y, d):
            l = terug*y
            r = w-l
            return p+u*min(r,max(l,d))+omhoog*y+n*(profiel(min(r,max(l,d)))+.004+.013*(t-y)*rijen)
        vorige = None
        for i in range(-1, int(w/stap)*5+2):
            x = i*stap/5
            if x+stap/5 < terug*v or x-stap/5 > w-terug*v:
                continue
            onder,boven = rij(v,x),rij(t,x)
            if vorige:
                l,h = vorige
                if (l-onder).length>.00004:
                    B.vlak(PAN,[l,onder,boven]+([h] if (h-boven).length>.00004 else []))
                    B.vlak(PAN,[l-.037*n,onder-.037*n,onder,l])
            vorige = onder,boven


def _kap(B,d):
    x0,x1,y0,y1 = d["vleugel_m"]
    g,h,o = d["goot_m"],d["nok_m"],d["overstek_m"]
    x = (x0+x1)/2
    a = Vector((x,y0+d["schild_m"],h))
    b = Vector((x,y1-d["schild_m"],h))
    c = [Vector((u,v,g)) for u,v in ((x0-o,y0-o),(x1+o,y0-o),(x1+o,y1+o),(x0-o,y1+o))]
    for i,(l,r) in enumerate(((a,a),(a,b),(b,b),(b,a))):
        p,q = c[i], c[(i+1)%4]
        _dakvlak(B,p,q,l,r)
        st = Stelsel((p.x,p.y,0),(q.y-p.y,p.x-q.x,0))
        w = (q-p).length
        _plank(B,st,LIJST,0,w,g-.155,g+.003,.005,.135)
        if fijnwerk(B):
            B.staaf("zink",st.p(0,g-.025,.042),st.p(w,g-.025,.042),.047,12)
            B.staaf(LIJST,st.p(0,g+.019,.086),st.p(w,g+.019,.086),.012,8)
            B.staaf(PAN,p,l,.083,12)
    B.staaf(PAN,a,b,.104,16)
    if fijnwerk(B):
        for p,q in [(a,b),(c[0],a),(c[1],a),(c[2],b),(c[3],b)]:
            n = round((q-p).length/.348)
            for i in range(n):
                B.staaf(PAN,p.lerp(q,i/n),p.lerp(q,(i+.109)/n),.118 if p==a else .095,16)
    B.doos(LIJST,x0-o+.04,y0-o+.04,g-.138,x1+o-.04,y1+o-.04,g-.054)
    for p in (a,b):
        if not fijnwerk(B):
            B.paal(LIJST,p.x,p.y,h-.04,h+d["pijp_hoogte_m"],.096,8)
            B.schijf(LIJST,p.x,p.y,.096,h+d["pijp_hoogte_m"],8)
            continue
        for l,r,r0,r1,mat in [(-.096,.18,.263,.102,"zink"),(.18,.22,.123,.123,LIJST),
                               (.22,d["pijp_hoogte_m"],.096,.096,LIJST)]:
            B.paal(mat,p.x,p.y,h+l,h+r,r0,18,r1)
        z = h+d["pijp_hoogte_m"]
        B.paal(LIJST,p.x,p.y,z-.087,z,.119,18)
        B.ring(LIJST,p.x,p.y,.119,z,.071,z,18)
        B.paal("roet",p.x,p.y,z,z-.081,.071,18)
        B.schijf("roet",p.x,p.y,.071,z-.081,18)
    ax0,ax1,ay0,ay1 = d["achterbouw_m"]
    dak = d["achterbouw_dak_m"]
    opzij,voor = d["achterbouw_overstek_m"]
    start = x1+o-(dak-g)*(x1+o-x)/(h-g)
    _boei(B,start,ax1+opzij,ay0-voor,ay1+opzij,dak,d["achterbouw_boei_m"])
    B.doos("lood",start-.081,ay0-voor,dak-.036,start+.12,ay1+opzij,dak+.046)
    if B.detail and not fijnwerk(B):
        B.paal("zink",ax1-.103,ay0-.13,.12,dak-d["achterbouw_boei_m"],.053,6)
    if fijnwerk(B):
        for xx,yy,z in ((ax1-.103,ay0-.13,dak-d["achterbouw_boei_m"]),
                       (x1+.128,ay0-.117,g-.13),(x0-.12,y1-.16,g-.014),(x0-.126,y0+.17,g-.014)):
            B.paal("zink",xx,yy,.12,z,.051,16)
            B.paal(IJZER,xx,yy,.10,.55,.067,16)
            for h in (.48,1.33,z-.11):
                B.paal(IJZER,xx,yy,h,h+.045,.062 if h>.55 else .073,16)
                B.staaf(IJZER,(xx,yy,h+.022),(xx+.12,yy+.126,h+.022),.013,8)


def _naam(B,st):
    """Losse lettervormen, naar de tekst uit 1921. Lettertype C."""
    schrift = dict(R="00 06 36 45 44 33 03/23 40",I="10 16",J="46 41 30 10 01 02",
        W="06 10 23 30 46",E="46 06 00 40/03 33",L="06 00 40",B="00 06 36 45 44 33 03/33 42 41 30 00",
        A="00 26 40/12 32",P="00 06 36 45 44 33 03",T="06 46/26 20",S="45 36 16 05 04 13 33 42 41 30 10 01")
    tekst = "RIJWIELBEWAARPLAATS"
    for i,c in enumerate(tekst):
        for lijn in schrift[c].split("/"):
            pts = [st.p(1.9875-(len(tekst)-1)*.09-.058+i*.18+.029*int(u),3.015+.038*int(h),.034) for u,h in lijn.split()]
            for p,q in zip(pts,pts[1:]):
                if fijnwerk(B):
                    B.staaf(STAAND,p,q,.0145,8)
                else:
                    v = (q-p).normalized().cross(st.n)*.0145
                    B.vlak(STAAND,[p+v,q+v,q-v,p-v])


def _poort(B,d,st,l,r,z):
    x = d["vleugel_m"][0]-d["portiek_sprong_m"]
    for a,b in d["portiek_y_m"]:
        front = Stelsel((x,b,0),(-1,0,0))
        B.doos("baksteen",x+.025,a+.03,z,x+.85,b-.03,2.585)
        _metsel(B,front,0,b-a,z,2.558)
        for y,s in ((a,-1),(b,1)):
            zij = Stelsel((x if s<0 else x+.82,y,0),(0,s,0))
            _metsel(B,zij,0,.82,z,2.558)
        B.doos("hardsteen",x-.061,a-.048,2.529,x+.874,b+.048,2.632)
        B.doos("hardsteen",x-.055,a-.043,z,x+.871,b+.043,.409)
    px,qx,py,qy,top = d["portiek_dak_m"]
    # Beide zware posten krijgen een doorlopende oplegging.
    qy,py = max(qy,d["portiek_y_m"][0][1]+.125), min(py,d["portiek_y_m"][1][0]-.125)
    px = min(px, x-.068)
    _boei(B,px,qx,py,qy,top,d["bord_hoogte_m"],True)
    B.doos(LIGGEND,px+.002,py+.011,2.60,qx-.018,qy-.011,top-d["bord_hoogte_m"]+.013)
    front = Stelsel((px,qy,0),(-1,0,0))
    for h in (top-.53,top-.084):
        _plank(B,front,LIGGEND,.021,qy-py-.018,h,h+.039,.048,.045)
    if d["opschrift"] and B.detail:
        _deel(B,"opschrift")
        _naam(B,front)
    _deel(B,"deuren")
    for a in (l,r-.096):
        _plank(B,st,STAAND,a,a+.096,.126,2.38,.048,.249)
    _plank(B,st,LIGGEND,l+.096,r-.096,2.27,2.379,.052,.25)
    for i,u in enumerate((l+.096,r-.096)):
        # Open naar binnen. De vrije middengang blijft bruikbaar met een fiets aan de hand.
        deur = Stelsel(st.p(u,0,-.165),(0,1,0))
        if not i:
            deur = Stelsel(st.p(u,0,-.165),(0,-1,0))
        w = (r-l)*.5-.10
        a,b = (0,w) if not i else (-w,0)
        for x in (a,b-.122):
            _plank(B,deur,STAAND,x,x+.122,.155,2.258,.034,.072)
        for h,t in ((.155,.296),(.87,.981),(2.14,2.258)):
            _plank(B,deur,LIGGEND,a+.122,b-.122,h,t,.034,.072)
        _veld(B,deur,a+.122,b-.122,.296,.87,-.009,EIKEN)
        _lichten(B,deur,a+.122,b-.122,.981,2.14,2)
        if fijnwerk(B):
            if not i:
                beslag(B,deur,b-.069,1.127,.034,1)
                beslag(B,deur,b-.069,1.127,-.038,-1)
            for h in (.288,1.55,2.051):
                scharnier(B,deur,0,h,.037)


def _polijst(objs):
    """Doorlopend strijklicht op rond beslag en fietsbuizen. Scherpe hoeken blijven staan."""
    gezien = set()
    for naam,obj in objs.items():
        if not naam.startswith(("stoffering.noord_deuren","stoffering.noord_heren","stoffering.noord_dames")):
            continue
        me = obj.data
        if me in gezien:
            continue
        gezien.add(me)
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=list(bm.verts),dist=.000009)
        bm.normal_update()
        for f in bm.faces:
            if "deuren" not in naam or me.materials[f.material_index].name == KRUK:
                f.smooth = True
                for e in f.edges:
                    e.smooth = e.is_manifold and e.calc_face_angle(2)<.71
        bm.to_mesh(me)
        bm.free()
        me.update()


def bewaarplaats(B,d,z):
    stoffen()
    _pannen()
    terug = B.v
    if fijnwerk(B):
        B.na_objecten.append(_polijst)
    x0,x1,y0,y1 = d["vleugel_m"]
    ax0,ax1,ay0,ay1 = d["achterbouw_m"]
    vloer = z+.045
    B.doos("hardsteen",x0,y0,z-.01,x1,y1,vloer-.019)
    B.doos("hardsteen",ax0-.003,ay0,z-.01,ax1,ay1,vloer-.019)
    for l,r,a,b in ((x0+.025,x1,y0+.018,y1-.018),(ax0,ax1-.023,ay0+.023,ay1-.023)):
        n = ceil((b-a)/.162) if fijnwerk(B) else 1
        for i in range(n):
            B.doos(EIKEN,l,a+(b-a)*i/n,vloer-.022,r,a+(b-a)*(i+1)/n-.002,vloer)
    _deel(B,"kap")
    _kap(B,d)
    _deel(B,"gevel")
    g = d["goot_m"]-.116
    t = d["achterbouw_dak_m"]-d["achterbouw_boei_m"]+.019
    st,l,r = _wand(B,d,(x0,y1),(x0,y0),z,g,d["vensters_voor"],True)
    _wand(B,d,(x0,y0),(x1,y0),z,g,d["vensters_kop"])
    _wand(B,d,(x1,y0),(x1,ay0),z,g,d["vensters_zij"])
    _wand(B,d,(x1,ay1),(x1,y1),z,g)
    _wand(B,d,(x1,y1),(x0,y1),z,g)
    _wand(B,d,(ax0,ay0),(ax1,ay0),z,t,d["vensters_achterbouw"])
    _wand(B,d,(ax1,ay0),(ax1,ay1),z,t,d["vensters_noord"])
    _wand(B,d,(ax1,ay1),(ax0,ay1),z,t)
    _deel(B,"portiek")
    _poort(B,d,st,l,r,z)
    if d["inrichting"] and B.detail:
        from .stalling_binnen import interieur
        _deel(B,"binnen")
        interieur(B,d,vloer)
    B.v = terug
