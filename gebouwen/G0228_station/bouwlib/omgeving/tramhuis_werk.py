"""E4.2 · Timmerwerk, stoffering en materialen van het GTN-huisje.

Rechthoekige delen in het eigen stelsel van de wand. Alle profielmaten in m zijn
schattingen (C). Het glas blijft één dunne ruit per opening, ook in de deuren.
"""
import math
import bpy
from ..geo import fijn, Stelsel
from ..materialen import _basis, _gevelcoord, _ruis, effen
from . import tramhuis_detail as detail

HOUT, NERF = "tramhuis_hout", "tramhuis_eiken"
PAN, KLEI = "tramhuis_dakpan", "tramhuis_glazuur"
TEGEL, LINNEN = "tramhuis_borstwering", "tramhuis_scherm"
PAPIER, BLEEK = "tramhuis_papier", "kozijn_licht"
METAAL, BRONS = "gietijzer", "uurkoper"


def rijk(B):
    return fijn(B) and B.rijk


def _nerf(naam, laag, hoog, ruw, schaal):
    """Liggende planken en staand weefsel, met kleine oneffenheden in de lak."""
    mat, k, b = _basis(naam)
    vec, _ = _gevelcoord(k)
    xyz = k.n("ShaderNodeVectorMath", {"operation": "MULTIPLY"},
              {0: vec if naam == LINNEN else k.n("ShaderNodeNewGeometry").outputs["Position"], 1: schaal}).outputs[0]
    korrel = _ruis(k, xyz, 1.0, 4.0, .61, .22)
    toon = k.mix(k.ramp(korrel, .25, .75), laag, hoog)
    if naam==KLEI:
        putjes = _ruis(k,xyz,16.3,3.,.62,.12)
        dof = k.ramp(k.math("ADD",putjes,korrel),.92,1.37)
        toon = k.mix(k.math("MULTIPLY",dof,.22),toon,(.175,.124,.072,1))
        korrel = k.math("ADD", korrel,k.math("MULTIPLY",putjes,.50))
        k.nt.links.new(k.math("ADD",.271,k.math("MULTIPLY",dof,.29)),b.inputs["Roughness"])
    k.nt.links.new(toon, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = ruw
    hobbel = k.n("ShaderNodeBump", ins={"Height": korrel, "Distance": .0012, "Strength": .28})
    k.nt.links.new(hobbel.outputs[0], b.inputs["Normal"])
    mat.diffuse_color = tuple((a+c)/2 for a, c in zip(laag, hoog))


def _borstwering():
    """Kleine bonte vlakken onder de ramen op GN8177. Tegel als interpretatie."""
    m, k, b = _basis(TEGEL)
    vec, _ = _gevelcoord(k)
    steen = k.n("ShaderNodeTexBrick", {"offset": 0.0, "offset_frequency": 2}, {
        "Vector": vec, "Color1": (.178, .099, .054, 1), "Color2": (.071, .038, .026, 1),
        "Mortar": (.176, .152, .116, 1), "Scale": 1., "Mortar Size": .0035,
        "Mortar Smooth": .75, "Brick Width": .117, "Row Height": .117})
    vlak = _ruis(k, vec, 26., 4., .67, .56)
    stof = _ruis(k, vec, 218., 2., .63)
    rand = k.math("ADD", k.math("MULTIPLY", vlak,.24), k.math("MULTIPLY",stof,.14))
    glans = k.math("ADD", k.math("MULTIPLY",vlak,.33),k.math("MULTIPLY",steen.outputs[1],.42))
    k.nt.links.new(k.math("ADD", .189, glans), b.inputs["Roughness"])
    k.nt.links.new(k.mix(k.ramp(rand,.112,.398), steen.outputs[0], (.06, .045, .032, 1)), b.inputs["Base Color"])
    bump = k.n("ShaderNodeBump", {"invert": True}, {"Height": k.math("ADD",steen.outputs[1],rand), "Strength": .62, "Distance": .0032})
    k.nt.links.new(bump.outputs[0], b.inputs["Normal"])
    m.diffuse_color = (.18, .102, .058, 1)


def _dakpan(naam, breed=0.18, hoog=0.23):
    """Geglazuurde pannen met het patroon evenwijdig aan de goot. Het gedeelde materiaal dakpan
    rekent met x + y en geeft op dit gedraaide dak scheve pannen. Maat uit GN1169-A (C)."""
    m, k, b = _basis(naam)
    g = k.n("ShaderNodeNewGeometry")
    langs = k.n("ShaderNodeVectorMath", {"operation": "CROSS_PRODUCT"}, {0: (0, 0, 1), 1: g.outputs["True Normal"]}).outputs[0]
    langs = k.n("ShaderNodeVectorMath", {"operation": "NORMALIZE"}, {0: langs}).outputs[0]
    u = k.n("ShaderNodeVectorMath", {"operation": "DOT_PRODUCT"}, {0: g.outputs["Position"], 1: langs}).outputs["Value"]
    z = k.n("ShaderNodeSeparateXYZ", ins={0: g.outputs["Position"]}).outputs[2]
    vec = k.n("ShaderNodeCombineXYZ", ins={0: u, 1: k.math("MULTIPLY", z, 1.71), 2: 0.0}).outputs[0]
    t = k.n("ShaderNodeTexBrick", {"offset": 0.0}, {
        "Vector": vec, "Color1": (0.06, 0.036, 0.03, 1), "Color2": (0.085, 0.047, 0.037, 1), "Mortar": (0.02, 0.013, 0.011, 1), "Scale": 1.0,
        "Mortar Size": 0.012, "Mortar Smooth": 0.6, "Bias": 0.0, "Brick Width": breed, "Row Height": hoog})
    k.nt.links.new(t.outputs[0], b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.38
    golf = k.math("SINE", k.math("MULTIPLY", u, 2 * math.pi / breed))
    bump = k.n("ShaderNodeBump", ins={"Strength": 0.7, "Distance": 0.03, "Height": k.math("SUBTRACT", k.math("MULTIPLY", golf, 0.5), t.outputs[1])})
    k.nt.links.new(bump.outputs[0], b.inputs["Normal"])
    m.diffuse_color = (0.075, 0.042, 0.034, 1)



def materialen(m):
    if HOUT in bpy.data.materials:
        return
    detail.stoffen()
    _dakpan(PAN, m["pan_breedte_m"], m["pan_lengte_m"])
    _borstwering()
    _nerf(KLEI, (.028, .016, .014, 1), (.104, .053, .041, 1), .31, (6., 6., 7.))
    _nerf(LINNEN, (.34, .29, .20, 1), (.70, .61, .44, 1), .9, (65., 4., 1.))
    effen(PAPIER, (.72, .62, .46, 1), .81)


def blok(B, st, mat, a, b, laag, hoog, d, dik):
    """d is het buitenvlak. Ook aan de binnenkant en op de kop gesloten."""
    if mat==HOUT and b-a>hoog-laag:
        mat=detail.LIGGEND
    if rijk(B) and min(b-a,hoog-laag,dik)>.012 and mat in (HOUT,detail.LIGGEND,NERF,detail.LAT,detail.BINNEN,BLEEK,"raamhout","hardsteen"):
        r=min(.0037, .109*min(b-a,hoog-laag,dik))
        detail.schaaf(B,st,mat,a,b,laag,hoog,d,dik,r)
    else:
        B.sdoos(st, mat, a, b, laag, hoog, d-dik, d, True)


def lijst(B, st, mat, a, b, z, t, d, w, dik):
    for x in (a, b-w):
        blok(B, st, mat, x, x+w, z, t, d, dik)
    for h in (z, t-w):
        blok(B, st, mat, a+w, b-w, h, h+w, d, dik)


def raam(B, st, a, b, z, t, d, kolom=1, rij=1):
    """Slanke roeden zoals op F91747. De buitenste lat pakt de glasrand."""
    glas = d-.059
    B.vlak("glas", [st.p(u, h, glas) for u, h in ((a, z), (b, z), (b, t), (a, t))])
    lijst(B, st, HOUT, a-.003, b+.003, z-.003, t+.003, d-.014, .039, .093)
    if rijk(B):
        lijst(B, st, BLEEK, a+.035, b-.035, z+.035, t-.035, d-.029, .012, .05)
        if rij==1:
            detail.bossing(B,st,HOUT,a+.001,b-.001,z+.001,t-.001,d-.014,
                           [(0,-2),(3,2),(6,3.8),(9,2.9),(12,0),(17,0),(22,-1),
                            (25,1.5),(27,1.9),(30,1),(33,-1),(37,-9),(38,-17)])
    for j in range(1, kolom):
        x = a+j*(b-a)/kolom
        blok(B, st, BLEEK, x-.011, x+.011, z+.037, t-.037, d-.032, .046)
    for j in range(1, rij):
        h = z+j*(t-z)/rij
        blok(B, st, BLEEK, a+.037, b-.037, h-.011, h+.011, d-.029, .052)


def vak(B, st, m, a, b, d, n, breed=False):
    """Borstwering, onderlicht en drie rijen bovenlichten."""
    v, p, r = m["vloer_m"], m["hoogte_plint_m"], m["hoogte_tussenregel_m"]
    t, dik = m["hoogte_goot_m"]-.22, m["plint_dikte_m"]
    blok(B, st, "hardsteen", a, b, v, v+.125, d+.005, dik+.012)
    blok(B, st, TEGEL, a, b, v+.125, p-.056, d-.019, dik-.032)
    blok(B, st, HOUT, a, b, v+.122, p-.052, d-dik+.015, .03)
    if rijk(B):
        detail.bossing(B,st,NERF,a+.021,b-.021,v+.16,p-.092,d-dik-.015,
                       [(0,-1),(4,4),(8,5),(12,4),(19,2),(23,3),(28,-1)],-1)
    blok(B, st, HOUT, a, b, p-.056, p+.012, d+.026, dik+.068)
    blok(B, st, HOUT, a, b, r-.054, r+.055, d+.008, .149)
    if rijk(B):
        for h in (p-.065, r-.062):
            blok(B, st, "raamhout", a, b, h, h+.018, d+.034, .065)
    raam(B, st, a, b, p+.012, r-.054, d, 2 if breed else 1)
    raam(B, st, a, b, r+.055, t, d, n, 3)


def deur(B, st, m, d, met_deur):
    """Kozijn met een echt doorzicht boven het getimmerde onderpaneel."""
    v, p, r = m["vloer_m"], m["hoogte_plint_m"], m["hoogte_tussenregel_m"]
    b = m["deur_breedte_m"]/2
    if not met_deur:
        vak(B, st, m, -b, b, d, 5)
        return
    blok(B, st, "hardsteen", -b-.045, b+.045, v, v+.044, d+.188, .40)
    for x in (-b, b-.091):
        blok(B, st, HOUT, x, x+.091, v+.044, r-.054, d-.058, .078)
    a = b-.091
    blok(B, st, HOUT, -a, a, v+.044, p+.038, d-.071, .055)
    blok(B, st, HOUT, -a, a, r-.293, r-.054, d-.059, .076)
    raam(B, st, -a, a, p+.038, r-.293, d-.036)
    if rijk(B):
        # Smalle liggende betimmering boven de deurruit (GN8177).
        for s,h in ((1,d-.059),(-1,d-.135)):
            detail.bossing(B,st,HOUT,-a+.019,a-.019,r-.268,r-.088,h,
                           [(0,-2),(4,7),(9,10),(13,8),(18,3),(24,3),(30,7),(36,7),(42,3)],s,True)
    blok(B, st, HOUT, -b, b, r-.054, r+.055, d+.008, .149)
    raam(B, st, -b, b, r+.055, m["hoogte_goot_m"]-.22, d, 5, 3)
    # Dubbele bossing, met een kraal van 4 mm en verstek op de hoeken.
    mal = [(0,-2),(2,8),(5,13),(9,15.2),(12,15),(15,12),(18,8),(21,8),
           (23,11),(26,12),(29,10),(32,5),(35,2),(41,2),(52,8),(55,9)] if rijk(B) else [(0,-2),(9,14),(33,2),(52,8)]
    for s,h in ((1,d-.071),(-1,d-.126)):
        for x in (-a,.022):
            detail.bossing(B,st,HOUT,x,x+a-.022,v+.165,p-.222,h,mal,s,True)
        detail.bossing(B,st,HOUT,-a,a,p-.203,p+.016,h,mal,s,True)
        detail.beslag(B,st,b-.047,1.171,d-.058 if s>0 else d-.136,s)
    blok(B, st, "lood", -b+.008, b-.008, v+.049, v+.138, d-.052, .016)
    if rijk(B):
        for z in (v+.22,p,r-.36):
            detail.scharnier(B,st,-b,z,d+.012)
        for i in range(7):
            detail.schroef(B,st,(i-3)*.126,v+.116,d-.052,r=.0045,hoek=i*1.72)
        for x in (-b+.04,b-.04):
            for h in (v+.295,p+.015,r-.12):
                B.staaf("raamhout",st.p(x,h,d-.061),st.p(x,h,d-.057),.006,12)



def zitbank(B, st, m, d, lengte):
    """Drie ijzeren steunen met schoren en afzonderlijke latten, F32804 en F93257."""
    v, diepte = m["vloer_m"], m["bank_diepte_m"]
    z = v+m["bank_zithoogte_m"]
    for x in (-lengte*.396, 0, lengte*.396):
        blok(B, st, METAAL, x-.034, x+.034, z-.103, z-.041, d+diepte, diepte)
        for y in (.075, diepte-.08):
            p = st.p(x, v+.031, d+y)
            B.staaf(METAAL, p, st.p(x, z-.08, d+(y+diepte*.5)*.5), .031, 6)
            blok(B, st, METAAL, x-.057, x+.057, v, v+.038, d+y+.054, .108)
        B.staaf(METAAL, st.p(x, z-.085, d+.08), st.p(x, z+.47, d+.012), .023, 6)
    lat = detail.LAT if d > 1 else detail.BINNEN
    for i in range(5):
        blok(B, st, lat, -lengte/2, lengte/2, z-.042, z, d+diepte-i*diepte/5, diepte/5-.009)
        h = z+.066+i*.081
        y = d+.126-.01*i
        blok(B, st, NERF, -lengte/2, lengte/2, h, h+.07, y, .039)
        if rijk(B):
            for x in (-lengte*.396, 0, lengte*.396):
                detail.schroef(B,st,x,h+.035,y,r=.0053,hoek=x+i*2.7)
                B.paal(METAAL,*st.p(x,z-.005,d+diepte-(i+.55)*diepte/5)[:2],z-.005,z+.001,.005,10)
                B.schijf(METAAL,*st.p(x,z,d+diepte-(i+.55)*diepte/5)[:2],.005,z+.001,10)


def scherm(B, st, m, d, breedte):
    """Het lichte vlak op de hoek blijft los van het glas. Linnen is één lezing."""
    z, t = m["hoogte_plint_m"], m["hoogte_goot_m"]-.25
    if m["scherm_voor"]:
        # De lichte rechthoek op F32804 loopt over de roeden door. Laat beide zijlichten vrij.
        a = min(breedte,m["scherm_breedte_m"])/2
        voet = m["scherm_onder_m"]
        boven = t-.113
        blok(B,st,LINNEN,-a,a,voet,boven,d+.064,.012)
        B.staaf(NERF,st.p(-a-.017,boven,d+.064),st.p(a+.017,boven,d+.064),.031,12)
        blok(B,st,NERF,-a-.008,a+.008,voet-.006,voet+.019,d+.076,.029)
        if rijk(B):
            for x in (-a+.008,a-.008):
                blok(B,st,LINNEN,x-.008,x+.008,voet+.019,boven-.014,d+.067,.006)
                blok(B,st,METAAL,x-.019,x+.019,boven-.027,boven+.034,d+.087,.124)
            B.staaf(PAPIER,st.p(a+.026,boven,d+.059),st.p(a+.026,voet+.093,d+.059),.0026,6)
        return
    blok(B, st, LINNEN, -breedte/2, breedte/2, z+.012, t-.07, d-.157, .012)
    for h in (z+.04, t-.055):
        B.staaf(NERF, st.p(-breedte/2, h, d-.18), st.p(breedte/2, h, d-.18), .035, 10)
    if rijk(B):
        x = breedte/2-.055
        B.staaf(PAPIER, st.p(x, t-.06, d-.207), st.p(x, z+.23, d-.207), .003, 5)


def etalage(B, st, m, a, b, d):
    """Presentatie in het smalle vak links van het portaal, F32804 en GN8177."""
    p, t = m["hoogte_plint_m"], m["hoogte_tussenregel_m"]-.059
    blok(B, st, HOUT, a, b, p-.092, t, d-.48, .031)
    for x in (a, b-.027):
        blok(B, st, NERF, x, x+.027, p-.092, t, d-.13, .354)
    for i, z in enumerate((p+.027, p+.405, p+.746, t-.022)):
        blok(B, st, NERF, a, b, z-.026, z, d-.108, .378)
        blok(B, st, BRONS, a, b, z-.022, z-.008, d-.103, .009)
        if i == 3 or not m["waar"]:
            continue
        # Wisselende lichte en donkere doosjes en bladen, zonder opdruk of merk.
        n = (5, 6, 4)[i]
        stap = (b-a-.078)/n
        for j in range(n):
            x = a+.039+stap*(j+.5)
            h = (.16, .225, .125, .19)[(i+j)%4]
            y = d-.147-.021*((i+2*j)%3)
            w = stap*.434
            mat = (PAPIER, "siersteen", "raamhout", BLEEK, "lood")[(2*i+j)%5]
            blok(B, st, mat, x-w, x+w, z, z+h, y, .112)
            blok(B, st, PAPIER if mat != PAPIER else HOUT, x-w*.8, x+w*.8, z+h*.38, z+h*.69, y+.003, .005)
            if rijk(B):
                blok(B, st, mat, x-w-.004, x+w+.004, z+h-.017, z+h+.004, y+.006, .121)
                blok(B, st, "raamhout", x-w*.47, x+w*.47, z+h*.51, z+h*.555, y+.005, .004)


def schot(B, st, m, lengte):
    """De vier vervangbare schotten uit #218 met beschot, bovenregel en plint."""
    z, t = m["vloer_m"], m["hoogte_goot_m"]-.22
    a, b = m["schoorsteen_m"]/2, lengte
    dik = m["binnenwand_dikte_m"]
    blok(B, st, HOUT, a, b, z, t, dik/2, dik)
    for h, maat, mat in ((z, .172, HOUT), (1.14, .086, NERF), (2.47, .061, HOUT), (t-.132, .132, NERF)):
        blok(B, st, mat, a, b, h, h+maat, dik/2+.033, dik+.066)
    n = round((b-a)/.68)
    for i in range(n+1):
        x = a+(b-a)*i/n
        blok(B, st, NERF, x-.027, x+.027, z+.17, t-.13, dik/2+.018, dik+.036)
        if i < n and rijk(B):
            for h, top in ((z+.208, 1.10), (1.273, 2.43)):
                for s in (-1,1):
                    detail.bossing(B,st,NERF,x+.058,x+(b-a)/n-.058,h,top,s*dik/2,
                                   [(0,-1),(3,6),(7,8),(12,5),(15,4),(22,9),(28,1),(32,-1)],s)


def toonbank(B, st, m):
    """Vrije doorgang rechts. Plaats, betimmering en inhoud zijn een proef (C)."""
    z = m["vloer_m"]+.018
    a, b, d = -.792, .78, 2.31
    blok(B, st, HOUT, a, b, z, z+.94, d, .495)
    blok(B, st, NERF, a-.046, b+.046, z+.94, z+.993, d+.055, .605)
    blok(B, st, BRONS, a-.048, b+.048, z+.953, z+.965, d+.058, .009)
    for j in range(3):
        x = a+j*(b-a)/3
        detail.bossing(B,st,NERF,x+.026,x+(b-a)/3-.026,z+.11,z+.861,d,
                       [(0,-1),(4,12),(10,15),(14,13),(23,8),(30,12),(33,16),(40,12),(46,-1)])
    for i in range(4):
        blok(B, st, PAPIER, a+.123+i*.007, a+.38+i*.007, z+.993+i*.008, z+1.001+i*.008, d-.105+i*.003, .21)
    # Lage kast tegen de rechter scheidingswand, van de vloer tot net boven de borstwering.
    kast = Stelsel((0, 0, 0), st.n*.879-st.u*.477)
    for x in (1.46, 2.24, 3.02):
        blok(B, kast, HOUT, x-.028, x+.028, z, 1.72, .433, .332)
    for h in (z+.08, .68, 1.015, 1.35, 1.72):
        blok(B, kast, NERF, 1.413, 3.067, h-.04, h, .453, .374)
    for j in range(6):
        x = 1.54+(j%3)*.214+int(j/3)*.78
        blok(B, kast, (LINNEN, "raamhout", PAPIER)[j%3], x, x+.184, 1.015, 1.225, .392, .231)
        blok(B, kast, BRONS, x+.045, x+.141, 1.102, 1.148, .397, .009)
