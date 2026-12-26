"""De uitkragende kap aan het Stationsplein, naar bestek 1034 en GN11218/19."""
from math import cos, sin, pi
from mathutils import Vector
from .geo import Stelsel, Z
from .uurwerk import luifelklok, rond, vlak

HOUT = "luifelhout"
RAND = "luifelrand"
IJZER = "gietijzer"


def dakschild(B, l, hoeken, fijn):
    """Eerste twee punten op de goot, laatste twee op de muurplaat."""
    a, b, c, d = hoeken
    B.hex(HOUT, [p - Z*.094 for p in hoeken], hoeken)
    B.vlak("luifeldak", [p + Z*.012 for p in hoeken])
    B.staaf("lood", d, c, .058, 6)
    if not fijn:
        return
    n = round((b-a).length / l["spoorafstand_m"])
    for i in range(n):
        t = (i+.5)/n
        p, q = a.lerp(b, t), d.lerp(c, t)
        B.staaf(HOUT, p-Z*.144, q-Z*.144, .089)
        B.staaf("houtwerk", p-Z*.20, p.lerp(q, .14)-Z*.20, .06)
    # De onderste rand van elke laag ligt iets over de volgende heen.
    rijen = l["leirijen"]
    for i in range(rijen):
        t = i/rijen
        p, q = a.lerp(d, t), b.lerp(c, t)
        B.vlak("luifeldak", [p+Z*.022, q+Z*.022, b.lerp(c, t+1/rijen)+Z*.013,
                             a.lerp(d, t+1/rijen)+Z*.013])
        B.vlak("luifeldak", [p+Z*.012, q+Z*.012, q+Z*.022, p+Z*.022])
        B.staaf(HOUT, p-Z*.095, q-Z*.095, .009, 4)


def windveer(B, l, p, q, fijn):
    """Gezaagde punten met boven elke punt een donkere geschulpte kop."""
    v = q-p
    st = Stelsel(p, v.cross(Z))
    w = v.xy.length
    h = l["rand_hoogte_m"]
    n = round(v.length / l["rand_stap_m"])
    stap = w/n

    def punt(u, z):
        return u, v.z*u/w+z

    def lijst(mat, a, b, d0, d1):
        lus = [punt(0, a), punt(w, a), punt(w, b), punt(0, b)]
        B.hex(mat, *[[st.p(x, z, d) for x, z in lus] for d in (d0, d1)])

    lijst(HOUT, -h*.76, .015, -.118, .014)
    lijst(RAND, -h*.76, -h*.14, .013, .045)
    lijst("lood", -.045, .023, -.13, .066)
    if fijn:
        lijst(HOUT, -h*.98, -h*.73, -.154, -.098)
        for z, d, r, mat in ((.025, .062, .027, "zink"), (-.049, .053, .013, IJZER),
                              (-h*.98, -.104, .022, HOUT)):
            B.staaf(mat, st.p(0, z, d), st.p(w, z+v.z, d), r, 10)
    for i in range(n):
        u = (i+.5)*stap
        driehoek = [punt(u-.5*stap, -h*.76), punt(u, -h), punt(u+.5*stap, -h*.76)]
        vlak(B, st, RAND, driehoek, .045)
        if fijn:
            for a, b in zip(driehoek, driehoek[1:]):
                B.vlak(RAND, [st.p(*a), st.p(*b), st.p(*b, .045), st.p(*a, .045)])
            rand = [punt(u+.46*stap*cos(t*pi/10), -h*.14-.47*stap*sin(t*pi/10))
                    for t in range(10, -1, -1)]
            vlak(B, st, HOUT, rand, .049)
            rond(B, st, "uurkoper", *punt(u, -h*.21), .008, .052, 8)
            B.staaf("houtwerk_licht", st.p(*driehoek[0], .046),
                    st.p(*punt(u-.5*stap, -h*.15), .046), .0025)


def hangstijl(B, l, x, y, top, fijn):
    """Geribde vrucht, geprofileerde hals en omgekruld kapiteel, detail GN11218."""
    z = l["console_voet_m"]
    r = l["console_breedte_m"]/2
    if not fijn:
        B.paal(HOUT, x, y, z, top, r, 6)
        B.ring(HOUT, x, y, 0, z-.04, r*1.52, z+.15, 6)
        return
    prof = [(0, z), (.48, z+.016), (.55, z+.039), (.92, z+.057), (1.34, z+.103),
            (1.51, z+.16), (1.48, z+.207), (1.57, z+.22), (1.51, z+.248),
            (1.35, z+.254), (1.31, z+.29), (1.17, z+.304), (.95, z+.318),
            (1.08, z+.333), (1.04, z+.36), (.93, z+.365), (.93, top-.22),
            (1.13, top-.20), (1.14, top-.174), (1.05, top-.164), (1.34, top-.045),
            (1.57, top-.031), (1.57, top)]
    for (a, lo), (b, hi) in zip(prof, prof[1:]):
        B.ring(HOUT, x, y, a*r, lo, b*r, hi, 32)
    for i in range(20):
        e = Vector((cos(i*pi/10), sin(i*pi/10), 0))
        pad = [Vector((x, y, h))+e*a*r for a, h in prof[2:7]]
        for a, b in zip(pad, pad[1:]):
            B.staaf(HOUT, a, b, .014, 6)
    B.doos(HOUT, x-1.6*r, y-1.6*r, top-.03, x+1.6*r, y+1.6*r, top+.09)
    for i in range(4):
        st = Stelsel((x, y, top), (cos(i*pi/2), sin(i*pi/2), 0))
        for s in (-1, 1):
            rond(B, st, HOUT, s*.104, -.09, .052, .123, 16)
            rond(B, st, IJZER, s*.104, -.09, .036, .124, 16)
            rond(B, st, HOUT, s*.104, -.09, .023, .128, 16)


def console(B, l, x, y, diepte, helling, fijn):
    zr = l["hoogte_rand_m"]
    zw = zr+diepte*helling      # hoogte van het dakvlak bij de hangstijl
    voet = zr-.23
    hangstijl(B, l, x, y-.208, voet, fijn)
    B.doos(HOUT, x-.109, y-.316, voet, x+.109, y, zw-.15)
    A = Vector((x, y-.21, zw-.32))
    C = Vector((x, y-diepte+.15, zr-.233))
    B.staaf(HOUT, A, C, .14)
    if not fijn:
        return
    # Trekregel, schoor, gezaagd korbeel en ijzeren verbindingsplaten (GH).
    K = A.lerp(C, .52)
    P = Vector((x, y-.21, K.z))
    B.staaf(HOUT, P, K, .103)
    B.staaf(HOUT, P.lerp(K, .19), A.lerp(C, .26), .094)
    for s in (-1, 1):
        st = Stelsel((x, y-.21, K.z), (s, 0, 0))
        bocht = [(s*(-.51+.46*cos(t*pi/24)), -.53+.46*sin(t*pi/24)) for t in range(13)]
        contour = [(0, 0), (0, -.54)] + bocht + [(-s*.55, 0)]
        vlak(B, st, HOUT, contour, .087)
        for a, b in zip(bocht, bocht[1:]):
            B.staaf(HOUT, st.p(*a, .085), st.p(*b, .085), .027, 6)
        for u, h in ((-.37, -.08), (-.12, -.3)):
            rond(B, st, HOUT, s*u, h, .065, .093, 16)
            rond(B, st, IJZER, s*u, h, .036, .094, 12)
        for a in (A, K, A.lerp(C, .26), A.lerp(C, .83), P):
            B.staaf(IJZER, a, a+Vector((s*.15, 0, 0)), .029, 8)
    for i in range(9):
        p = A.lerp(C, .55+.048*i)
        B.staaf(HOUT, p-Z*.077, p-Z*.114, .087, 10)
    B.staaf(IJZER, C-Z*.08, C+Z*.12, .092, 8)


def luifel(B, D):
    l, m, r = D["luifel"], D["middenbouw"], D["middenrisaliet"]
    xl = m["x_links_m"]
    xr = l["x_rechts_m"]
    zw, zr = l["hoogte_muur_m"], l["hoogte_rand_m"]
    ml, mr = l["midden_x_links_m"], l["midden_x_rechts_m"]
    a, b = ml-l["uitsteek_zij_midden_m"], mr+l["uitsteek_zij_midden_m"]
    y0 = m["y_voorgevel_m"]
    y = y0-r["voorsprong_m"]
    zij, voor = y0-l["uitsteek_m"], y-l["uitsteek_midden_m"]
    B.kies("luifel")
    fijn = B.detail == 2 and not getattr(B, "web", False)
    goot = [Vector((x, v, zr)) for x, v in
            ((xl, zij), (a, zij), (a, voor), (b, voor), (b, zij), (xr, zij))]
    muur = [Vector((x, v, zw)) for x, v in
            ((xl, y0), (ml, y0), (ml, y), (mr, y), (mr, y0), (xr, y0))]
    for i in range(5):
        dakschild(B, l, [goot[i], goot[i+1], muur[i+1], muur[i]], fijn)
        windveer(B, l, goot[i], goot[i+1], fijn)
    windveer(B, l, muur[0], goot[0], fijn)
    windveer(B, l, goot[-1], muur[-1], fijn)
    for p, q in zip(goot[1:-1], muur[1:-1]):
        B.staaf("zink", p+Z*.02, q+Z*.02, .055, 8)
        B.staaf(HOUT, p-Z*.21, q-Z*.21, .134)
    # De hangstijlen staan tegen de voorkant van de penanten, half in het metselwerk (GH, 3205).
    def steunvlak(d):
        return .11 - max(a["uitsteek_m"][0] for a in d["penanten"])
    ym, yz = y+steunvlak(r), y0+steunvlak(m)
    for assen, v, goot_y, muur_y in (("consoles_midden_m", ym, voor, y), ("consoles_links_m", yz, zij, y0),
                                     ("consoles_rechts_m", yz, zij, y0)):
        for x in l[assen]:
            console(B, l, x, v, v-goot_y, (zw-zr)/(muur_y-goot_y), fijn)
    luifelklok(B, l, (ml+mr)/2, voor)
