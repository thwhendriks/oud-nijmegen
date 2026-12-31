"""GTN op armlengte. Profielen en reliëf in meters, alle details op dit niveau C.

De donkere stijlen en de verdeling van de panelen volgen GN8177. De afrondingen,
de vorm van het messing beslag en de verwering zijn modelkeuzes. Niets hiervan
wijzigt het hout, metselwerk of beslag van het stationsgebouw zelf.
"""
from math import sin, cos, pi, hypot
import bmesh
from mathutils import Vector
from ..materialen import _basis, _gevelcoord, _ruis
from ..geo import fijn, Stelsel

STAAND = "tramhuis_hout"
LIGGEND = "tramhuis_regel"
KANT = "tramhuis_kant"
EIKEN = "tramhuis_eiken"
LAT = "tramhuis_zitlat"
BOCHT = "tramhuis_booglat"
VELD = "tramhuis_hoekveld"
BINNEN = "tramhuis_binnenlat"
KRUK = "tramhuis_messing"
IJZER = "gietijzer"
STEEN = "tramhuis_handvorm"


def polijst(objs):
    """Alleen de rondingen van het eigen beslag gladstrijken, met harde randen op de schilden."""
    for me in {ob.data for n, ob in objs.items() if n.startswith("stoffering.gtn_portaal_")}:
        i = me.materials.find(KRUK)
        if i < 0:
            continue
        bm = bmesh.new()
        bm.from_mesh(me)
        punten = [v for f in bm.faces if f.material_index == i for v in f.verts]
        bmesh.ops.remove_doubles(bm, verts=list(set(punten)), dist=.00001)
        bm.normal_update()
        for f in bm.faces:
            if f.material_index == i:
                f.smooth = True
                for e in f.edges:
                    e.smooth = e.is_manifold and e.calc_face_angle(2) < .70
        bm.to_mesh(me)
        bm.free()
        me.update()


def _hout(naam, liggend, lak, kant=False, boog=None):
    """Doorlopende jaarringen met eigen golf, open poriën, verbleekte verf en slijtplekken."""
    mat, k, bs = _basis(naam)
    f = k.math
    wand, s = _gevelcoord(k)
    nz = k.n("ShaderNodeSeparateXYZ", ins={0: k.n("ShaderNodeNewGeometry").outputs["True Normal"]}).outputs[2]
    vlak = f("GREATER_THAN", f("ABSOLUTE", nz), .7)
    grond = k.n("ShaderNodeCombineXYZ", ins={0: s.outputs[0], 1: s.outputs[1]}).outputs[0]
    if naam in (LAT, BINNEN, EIKEN):
        # De zitlatten draaien met hun gedeelde maas. Het vlak van de vloer blijft lokaal X.
        co = k.n("ShaderNodeTexCoord").outputs["Object"]
        hoek = pi/4 if naam==LAT else 1.066 if naam==BINNEN else 0
        grond = k.n("ShaderNodeVectorRotate", {"rotation_type":"Z_AXIS"},
                    {"Vector":co, "Angle":-hoek}).outputs[0]
    uv = k.n("ShaderNodeMix", {"data_type":"VECTOR"}, {0: vlak, 4: wand, 5: grond}).outputs[1]
    if boog:
        # Op gebogen latten loopt de draad langs de boog, ook op het voorvlak.
        co = k.n("ShaderNodeTexCoord").outputs["Object"]
        x, y, z = k.n("ShaderNodeSeparateXYZ", ins={0: co}).outputs
        u = f("MULTIPLY", f("ADD", x, y), 2**-.5)
        d = f("SUBTRACT", f("MULTIPLY", f("SUBTRACT", x, y), 2**-.5), boog.hart)
        lengte = f("MULTIPLY", f("ARCTAN2", u, d), boog.r)
        r = f("SQRT", f("ADD", f("MULTIPLY", d, d), f("MULTIPLY", u, u)))
        maat = f("ADD", f("MULTIPLY", vlak, r), f("MULTIPLY", f("SUBTRACT", 1., vlak), z))
        uv = k.n("ShaderNodeCombineXYZ", ins={0: lengte, 1: maat, 2: r}).outputs[0]
    u, v, _ = k.n("ShaderNodeSeparateXYZ", ins={0: uv}).outputs
    langs, dwars = (u, v) if liggend else (v, u)

    def vezel(x, y, seed, detail=3):
        vec = k.n("ShaderNodeCombineXYZ", ins={0: f("MULTIPLY", langs, x),
                  1: f("MULTIPLY", dwars, y), 2: seed}).outputs[0]
        return _ruis(k, vec, 1., detail, .61)

    golving = f("ADD", f("MULTIPLY", vezel(1.82, 9, 8), .044), f("MULTIPLY", vezel(7, 37, 4), .0079))
    fase = f("MULTIPLY", f("ADD", dwars, golving), 2*pi/.0107)
    ring = f("POWER", f("ADD", .50, f("MULTIPLY", .5, f("SINE", fase))), 3.2)
    breed, draad = vezel(3.21, 86, 2), vezel(13, 610, 3.1)
    porie = k.ramp(vezel(97, 1110, 5.2, 2), .58, .77)
    naald = f("ADD", f("MULTIPLY", .19, ring), f("MULTIPLY", .81, draad))
    nerf = f("ADD", f("MULTIPLY", .48, breed), f("MULTIPLY", .52, naald))
    hout = k.mix(k.ramp(nerf, .20, .79), (.223,.111,.042,1), (.034,.012,.005,1))
    hout = k.mix(f("MULTIPLY", .44, porie), hout, (.037,.012,.003,1))
    vlek = _ruis(k, uv, 5.7, 5., .63, .18)
    stof = _ruis(k, uv, 180., 3., .63)
    if lak:
        krijt = k.mix(k.ramp(vlek,.27,.76), (.017,.041,.034,1), (.053,.103,.086,1))
        krijt = k.mix(f("MULTIPLY",nerf,.47), krijt, (.014,.027,.024,1))
        hand = k.ramp(f("ABSOLUTE",f("SUBTRACT",s.outputs[2],1.16)),.34,.04)
        voet = k.ramp(s.outputs[2], .84,.19)
        bloot = f("MAXIMUM",hand,voet)
        barst = f("ADD", f("MULTIPLY",.43,vlek), f("ADD",f("MULTIPLY",.30,stof),f("MULTIPLY",.27,vezel(21,179,1.1))))
        grens = f("ADD",barst,f("MULTIPLY",.074,bloot))
        kapot = k.ramp(grens, .626 if kant else .673, .688 if kant else .717)
        grondverf = k.ramp(grens, .593 if kant else .653, .652 if kant else .691)
        kleur = k.mix(kapot, k.mix(grondverf,krijt,(.144,.097,.049,1)), hout)
        kleur = k.mix(f("MULTIPLY", voet, .36),kleur,(.030,.025,.018,1))
        ruw = f("ADD",f("ADD",.278,f("MULTIPLY",vlek,.252)),f("MULTIPLY",kapot,.22))
        h = f("SUBTRACT",f("ADD",f("MULTIPLY",.77,naald),f("MULTIPLY",.44,stof)),
              f("ADD",f("MULTIPLY",kapot,1.65),f("MULTIPLY",.17,porie)))
        mat.diffuse_color = (.045,.079,.065,1) if not kant else (.12,.089,.056,1)
    else:
        kleur = k.mix(f("MULTIPLY", k.ramp(vlek,.43,.75),.19), hout, (.38,.271,.157,1))
        ruw = f("ADD", .24, f("MULTIPLY",.34,breed))
        h = f("SUBTRACT",naald, f("MULTIPLY",.58,porie))
        mat.diffuse_color = (.177,.08,.033,1)
    bs.inputs["Coat Weight"].default_value = .14 if lak else .24
    bs.inputs["Coat Roughness"].default_value = .36
    k.nt.links.new(kleur,bs.inputs["Base Color"])
    k.nt.links.new(ruw,bs.inputs["Roughness"])
    bobbel = k.n("ShaderNodeBump", ins={"Height":h,"Distance":.00096 if lak else .00078,"Strength":.56})
    k.nt.links.new(bobbel.outputs[0],bs.inputs["Normal"])


def _metaal():
    mat,k,b = _basis(KRUK)
    pos = k.n("ShaderNodeNewGeometry").outputs["Position"]
    vlek = _ruis(k,pos,41,4,.65)
    stof = _ruis(k,pos,420,2,.61)
    patina = k.ramp(k.math("ADD",vlek,k.math("MULTIPLY",.23,stof)),.56,.86)
    kleur = k.mix(patina,(.49,.270,.094,1),(.084,.049,.027,1))
    k.nt.links.new(kleur,b.inputs["Base Color"])
    b.inputs["Metallic"].default_value=.91
    k.nt.links.new(k.math("ADD",.176,k.math("MULTIPLY",patina,.24)),b.inputs["Roughness"])
    slijp = k.n("ShaderNodeVectorMath",{"operation":"MULTIPLY"},{0:pos,1:(77,77,1450)}).outputs[0]
    fijn = _ruis(k,slijp,1.,2.,.65,.21)
    haarlijn = k.ramp(fijn,.605,.765)
    ruw = k.math("ADD",stof,k.math("MULTIPLY",haarlijn,.68))
    kras = k.n("ShaderNodeBump",ins={"Height":ruw,"Strength":.47,"Distance":.000119})
    k.nt.links.new(kras.outputs[0],b.inputs["Normal"])
    mat.diffuse_color=(.46,.24,.065,1)


def _steen():
    mat,k,b = _basis(STEEN)
    p = k.n("ShaderNodeNewGeometry").outputs["Position"]
    laag = _ruis(k,p,6.6,4,.63)
    klei = _ruis(k,p,38,4,.68,.41)
    zand = _ruis(k,p,240,2,.64)
    put = k.ramp(_ruis(k,p,114,2),.621,.752)
    kleur = k.mix(k.ramp(laag,.31,.663),(.247,.079,.041,1),(.071,.030,.024,1))
    kleur = k.mix(k.math("MULTIPLY",k.ramp(klei,.33,.68),.47),kleur,(.042,.022,.018,1))
    kleur = k.mix(k.math("MULTIPLY",.42,put),kleur,(.034,.021,.018,1))
    # Lichte insluitsels en neerslag onder de dekplaat.
    zout = k.ramp(k.math("ADD",klei,k.math("MULTIPLY",.43,zand)),.83,1.08)
    kleur = k.mix(k.math("MULTIPLY",.27,zout),kleur,(.349,.249,.134,1))
    vlam = k.ramp(_ruis(k,p,12.4,4,.61),.38,.67)
    kleur = k.mix(k.math("MULTIPLY",vlam,.26),kleur,(.038,.033,.026,1))
    k.nt.links.new(kleur,b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=.79
    bron = k.math("SUBTRACT",k.math("ADD",klei,k.math("MULTIPLY",zand,.59)),put)
    reliëf = k.n("ShaderNodeBump",ins={"Height":bron,"Strength":.83,"Distance":.0044})
    k.nt.links.new(reliëf.outputs[0],b.inputs["Normal"])
    mat.diffuse_color=(.189,.054,.03,1)


def hoekstoffen(boog):
    """Lichte geschilderde huid met fijne kwastbanen, krijt en een donkere rand onder de lijst."""
    import bpy
    if BOCHT in bpy.data.materials:
        return
    _hout(BOCHT, True, False, boog=boog)
    mat, k, b = _basis(VELD)
    f = k.math
    pos = k.n("ShaderNodeTexCoord").outputs["Object"]
    z = k.n("ShaderNodeSeparateXYZ", ins={0:pos}).outputs[2]
    streep = k.n("ShaderNodeVectorMath", {"operation":"MULTIPLY"},
                 {0:pos, 1:(82.,82.,3.)}).outputs[0]
    verf = _ruis(k, streep, 1., 3., .59)
    korrel = _ruis(k, pos, 252., 3., .64)
    krijt = _ruis(k, pos, 4.3, 5., .63, .28)
    toon = k.mix(k.ramp(krijt,.26,.74),(.43,.354,.237,1),(.62,.554,.408,1))
    rand = f("MAXIMUM", k.ramp(z,1.31,1.05), k.ramp(z,2.95,3.2))
    toon = k.mix(f("MULTIPLY",f("ADD",rand,.23),f("MULTIPLY",.44,verf)),toon,(.19,.13,.074,1))
    k.nt.links.new(toon,b.inputs["Base Color"])
    k.nt.links.new(f("ADD",.53,f("MULTIPLY",.34,krijt)),b.inputs["Roughness"])
    reliëf = k.n("ShaderNodeBump", ins={"Height":f("ADD",verf,korrel),"Strength":.34,"Distance":.0005})
    k.nt.links.new(reliëf.outputs[0],b.inputs["Normal"])
    mat.diffuse_color=(.54,.468,.332,1)


def stoffen():
    _hout(STAAND,False,True)
    _hout(LIGGEND,True,True)
    _hout(KANT,False,True,True)
    _hout(EIKEN,True,False)
    _hout(LAT,True,False)
    _hout(BINNEN,True,False)
    _metaal()
    _steen()
    mat,k,b = _basis("tramhuis_kalk")
    pos=k.n("ShaderNodeNewGeometry").outputs["Position"]
    korrel=_ruis(k,pos,179,3,.72)
    kleur=k.mix(k.ramp(korrel,.29,.72),(.061,.053,.041,1),(.224,.190,.155,1))
    k.nt.links.new(kleur,b.inputs["Base Color"])
    b.inputs["Roughness"].default_value=.93
    hobbel=k.n("ShaderNodeBump",ins={"Height":korrel,"Distance":.003,"Strength":.81})
    k.nt.links.new(hobbel.outputs[0],b.inputs["Normal"])
    mat.diffuse_color=(.151,.123,.096,1)


def fijnwerk(B):
    return fijn(B) and B.rijk


def _verbind(B,mat,eerst,dan):
    n=len(eerst)
    for i in range(n):
        j=(i+1)%n
        B.vlak(mat,[eerst[i],eerst[j],dan[j],dan[i]])


def schaaf(B,st,mat,a,b,z,t,d,dik,r):
    """Breek de hoeken van de plank. In de sponning blijft een vlakke aanzet."""
    def rand(h,schuin):
        e = schuin
        return [st.p(u,v,h) for u,v in [(a+e,z),(b-e,z),(b,z+e),(b,t-e),
                (b-e,t),(a+e,t),(a,t-e),(a,z+e)]]
    achter = rand(d-dik,r)
    voor = rand(d-r,r)
    B.vlak(mat,achter[::-1])
    _verbind(B, mat, achter,voor)
    vlak = [st.p(u,v,d) for u,v in [(a+r,z+r),(b-r,z+r),(b-r,t-r),(a+r,t-r)]]
    for i in range(4):
        j=(i+1)%4
        kant = KANT if mat in (STAAND,LIGGEND) else mat
        B.vlak(kant,[voor[2*i],voor[2*i+1],vlak[j],vlak[i]])
        B.vlak(kant,[voor[2*i+1],voor[2*j],vlak[j]])
    B.vlak(mat,vlak)


def bossing(B,st,mat,a,b,z,t,d,profiel,s=1,vlak=False):
    """Verstek, ojief en kraal uit een reeks (inzet, uitsteek) in millimeters."""
    vorige=None
    for j,(inzet,uit) in enumerate(profiel):
        e=inzet*.001
        lijn=[st.p(u,h,d+s*uit*.001) for u,h in ((a+e,z+e),(b-e,z+e),(b-e,t-e),(a+e,t-e))]
        if vorige:
            for i in range(4):
                k=(i+1)%4
                stof = LIGGEND if mat==STAAND and i%2==0 else mat
                if mat==STAAND and j in (3,7):
                    stof=KANT
                B.vlak(stof,[vorige[i],vorige[k],lijn[k],lijn[i]][::s])
        vorige=lijn
    if vlak:
        B.vlak(mat,lijn[::s])


def _as(B,mat,voets,seg):
    """Draai een profiel om een gebogen as. De kruk buigt zonder knik de hand in."""
    vorige=None
    for j,(p,straal) in enumerate(voets):
        a=voets[max(j-1,0)][0]
        b=voets[min(j+1,len(voets)-1)][0]
        asje=((p-a).normalized()+(b-p).normalized()).normalized()
        op=Vector((0,0,1)) if abs(asje.z)<.96 else Vector((1,0,0))
        v=op.cross(asje).normalized()
        w=asje.cross(v)
        rij=[p+straal*(v*cos(2*pi*i/seg)+w*sin(2*pi*i/seg)) for i in range(seg)]
        if vorige:
            _verbind(B,mat,vorige,rij)
        else:
            B.vlak(mat,rij[::-1])
        vorige=rij
    B.vlak(mat,rij)


def schroef(B,st,x,z,d,s=1,r=.00365,hoek=.4):
    van=st.p(x,z,d)
    _as(B,KRUK,[(van+st.n*s*h*r,b*r) for h,b in ((-.23,1),(.12,1),(.35,.76),(.46,.29))],12)
    dx,dz=r*cos(hoek),r*sin(hoek)
    for a,h1,b,h2 in ((-.81,.35,-.28,.49),(-.28,.49,.28,.49),(.28,.49,.81,.35)):
        B.vlak("roet",[st.p(x+dx*u-dz*v,z+dz*u+dx*v,d+s*r*h)
                for u,v,h in ((a,-.10,h1),(b,-.10,h2),(b,.10,h2),(a,.10,h1))][::s])


def beslag(B,st,x,z,d,s):
    """Langschild, bolle schroefkoppen, sleutelgat, halsringen en kruk aan weerszijden."""
    vol=fijnwerk(B)
    def p(u,v,h):
        return st.p(x+u*.001,z+v*.001,d+s*h*.001)

    # De buitenrand maakt twee insnoeringen. Afgeronde uiteinden en een opstaande binnenrand.
    rechts=[(0,-129),(9,-128),(18,-124),(23,-119),(25,-113),(25,-104),
            (21,-99),(20,-91),(20,-43),(23,-29),(29,-20),(32,-9),(32,12),
            (30,23),(26,32),(23,37),(23,43),(19,49),(12,54),(5,56),(0,56)]
    if not vol:
        rechts=rechts[::2]
    omtrek=rechts+[(-u,h) for u,h in rechts[-2:0:-1]]
    if vol:
        # Hoeken afsnijden tot een vloeiende contour, ook bij de insnoeringen.
        for _ in range(2):
            omtrek=[(a+(b-a)*t,c+(d0-c)*t)
                    for (a,c),(b,d0) in zip(omtrek,omtrek[1:]+omtrek[:1]) for t in (.25,.75)]
    # Vaste afstand tot de rand. Schalen vanuit het midden geeft plooien in de hals.
    binnen=[]
    for i,(u,v) in enumerate(omtrek):
        a,b=omtrek[i-1]
        c,g=omtrek[(i+1)%len(omtrek)]
        l=hypot(c-a,g-b)
        binnen.append(((b-g)/l,(c-a)/l))
    vorige=None
    for e,h in ((0,-.35),(0,2.8),(.85,3.9),(1.85,4.1),(2.65,3.2)):
        rand=[p(u+e*i,v+e*j,h) for (u,v),(i,j) in zip(omtrek,binnen)][::s]
        if vorige:
            _verbind(B,KRUK,vorige,rand)
        vorige=rand
    B.vlak(KRUK,rand)
    if vol:
        for i,v in enumerate((41,-113)):
            schroef(B,st,x,z+.001*v,d+s*.00325,s,.0042,.43+i*.81)
        sleutel=[(6.6*cos(i*pi/24),-70+6.6*sin(i*pi/24)) for i in range(-8,33)]
        sleutel.extend([(-5,-91),(5,-91)])
        # Een terugliggende donkere opening met gerolde rand.
        for i,(w,h,diepte) in enumerate(((1.48,1.22,3.0),(1.39,1.17,4.2),
                                         (1.19,1.085,5.1),(1,1,4.6),(.98,.985,3.36))):
            ring = [p(u*w,(v+75)*h-75,diepte) for u,v in sleutel][::s]
            if i:
                _verbind(B,KRUK if i<4 else "roet",vorige,ring)
            vorige = ring
        B.vlak("roet",ring)
    # Profilering bij het draaipunt en kraag vóór de bocht.
    kraag=[(3,25),(5,25),(6.4,23.6),(7.5,21),(8,18),(9,18),(10,20),
           (12,20),(14,18.5),(15,15),(16,13),(19,12),(22,12),(24,14),(26,14),(28,11)]
    if not vol:
        kraag=[(3,24),(9,22),(14,16),(22,12),(28,11)]
    pad=[(p(0,0,h),.001*r) for h,r in kraag]
    n=12 if vol else 5
    for i in range(n+1):
        a=i*pi/(2*n)
        pad.append((p(-21*(1-cos(a)),0,36+21*sin(a)),.0103+.0007*cos(2*a)))
    profiel=[(26,9.3),(29,10),(31,12),(33,12),(35,10),(38,10),(42,11),
             (50,12.4),(65,13.7),(86,14.4),(103,14.15),(115,13.3),(122,12.5),
             (124,11),(126,10),(128,11.8),(130,12),(132,11),(135,9),(137,6),(138,2.4)]
    if not vol:
        profiel=[(32,11),(64,13),(97,14),(123,12),(132,10),(137,4)]
    for h,r in profiel:
        pad.append((p(-h,-3.3*sin((h-23)*pi/118),57-4*((h-23)/115)**2),r*.001))
    if vol:
        # Rond de greep af in langsrichting. De halsringen behouden hun scherpe overgangen.
        hand=pad[-len(profiel):]
        zacht=[(a.lerp(b,t),r+t*(q-r)) for (a,r),(b,q) in zip(hand,hand[1:]) for t in (.225,.775)]
        pad=pad[:-len(profiel)]+zacht+[hand[-1]]
    _as(B,KRUK,pad,40 if vol else 10)


def scharnier(B,st,x,z,d):
    for i in range(3):
        h=z+.038*i
        _as(B,KRUK,[(st.p(x,h+a,d+.004),r) for a,r in ((0,.0095),(.002,.0115),(.035,.0115),(.037,.0095))],12)
        richting=(-1)**i
        vlak=sorted((x+richting*.002,x+richting*.052))
        if richting>0:
            schaaf(B,st,KRUK,x+.003,x+.010,h+.001,h+.036,d,.074,.00085)
        y = d-.067 if richting>0 else d+.014
        schaaf(B,st,KRUK,*vlak,h+.001,h+.036,y,.005 if richting>0 else .015,.00085)
        for k in (0,1):
            schroef(B,st,x+richting*.033,h+.011+.014*k,y,1,.0032,.7+i+k)
    for h,s in ((z,-1),(z+.113,1)):
        _as(B,KRUK,[(st.p(x,h+s*a,d+.004),r) for a,r in ((0,.009),(.004,.012),(.011,.01),(.016,.004))],12)


def metsel(B,r,voet,top,rook=False):
    """Gemetselde lagen op een doorlopende mortelkern. De openingen blijven doorzichtig."""
    if not fijnwerk(B):
        if not rook:
            B.doos("baksteen",-r,-r,voet,r,r,top)
        else:
            for i in (-1,1):
                for j in (-1,1):
                    B.doos("baksteen",i*.069,j*.069,voet,i*r,j*r,top)
        return
    a = r-.009
    if rook:
        for i in (-1,1):
            for j in (-1,1):
                B.doos("tramhuis_kalk",i*.069,j*.069,voet,i*a,j*a,top)
    else:
        B.doos("tramhuis_kalk",-a,-a,voet,a,a,top)
    n=max(1,round((top-voet)/.0625))
    stap=(top-voet)/n
    for i in range(4):
        st=Stelsel((0,0,0),(sin(i*pi/2),-cos(i*pi/2),0))
        for j in range(n):
            z=voet+j*stap
            variatie=.00115*sin(42.15*j+.5*i)
            v=z+.0045+variatie
            t=z+stap-.004+variatie
            doorlopend=(j+i)%2==0
            rand=r if doorlopend else r-.014
            if rook:
                for zijde in (-1,1):
                    binnen=Stelsel((0,0,0),-zijde*st.u)
                    schaaf(B,binnen,STEEN,*sorted((zijde*.069,zijde*(r-.014))),
                           v,t,-.064,.014,.0024)
            vakken=[(-rand,-.069),(.069,rand)] if rook else [
                (-rand,-.154),(-.145,.052),(.061,rand)] if doorlopend else [
                (-rand,-.054),(-.045,.151),(.16,rand)]
            for k,(links,rechts) in enumerate(vakken):
                d=r+.00235*sin((i+1)*1.3+j*17.84+k*5.58)
                ruw = .0013*sin(i*13.4+j*5.1+k*.81)
                schaaf(B,st,STEEN,links+ruw,rechts+ruw,v+ruw,t,d,.017,.0033+.00095*cos(k+j))
