"""De uitkragende kap aan het Stationsplein, naar bestek 1034 en GN11218/19.

De houten stijlen staan op natuurstenen zuiltjes (beelden/luifelzuil.py): acht aan de zijvakken, vier aan de voorkant van de
ingangspartij en twee op de zijkanten daarvan."""
from math import cos, sin, pi, radians

import bmesh
from mathutils import Matrix, Vector
from .beelden import luifelzuil
from .geo import Stelsel, Z
from .perron.staal import zet
from .schaal import gevelfactor
from .uurwerk import luifelklok, rond, vlak

HOUT = "luifelhout"
STEEN = "natuursteen"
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


def beeld(B, mat, naam, maak):
    """Maakt een vorm één keer; daarna komt hij met zet() overal waar hij hoort."""
    if naam in B.vormen:
        return
    hier = B.v
    P, V = maak()
    B.vorm(naam)
    for q in V:
        B.vlak(mat, [P[i] for i in q])
    B.v = hier


def zuiltje(B, m, nr, soort, M):
    """Een natuurstenen zuiltje; M zet het hart van de schacht op zijn plek, met de muur aan de kant van +y. Het webmodel krijgt een paaltje
    met een knop, de lichte kijker een vereenvoudigd zuiltje; elk zuiltje is een afdruk van dezelfde vorm."""
    voet = m["boven_m"]-m[soort]["hoog_m"]
    if B.detail < 2 or getattr(B, "web", False):
        r, (rb, zb, _), (x, y, _) = m["schacht_m"], m["bol_m"], M.translation
        B.paal(STEEN, x, y, voet+.02, m["boven_m"], r, 6)
        B.ring(STEEN, x, y, 0, voet, rb, voet+zb, 6)
        return
    beeld(B, STEEN, f"luifelzuil_{soort}", lambda: luifelzuil.zuiltje(m, soort, licht=not B.rijk))
    zet(B, f"luifel.zuiltje_{nr:02d}", f"luifelzuil_{soort}", M @ Matrix.Translation((0, 0, voet)))


def _glad(objs):
    for me in {ob.data for n, ob in objs.items() if n.startswith("luifel.")}:
        bm = bmesh.new()
        bm.from_mesh(me)
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.00005)
        bm.to_mesh(me)
        bm.free()
        me.shade_smooth()
        me.set_sharp_from_angle(angle=radians(48))


def console(B, l, M, nr, soort, diepte, helling, fijn):
    """Een zuiltje met daarop de houten stijl, schoor, trekregel en korbeel. M zet hem op zijn plek: in de eigen assen wijst -y uit de
    muur en ligt de voorkant van de penant op y = -.11."""
    m, i0 = l["zuiltje"], B.merk()
    zuiltje(B, m, nr, soort, M @ Matrix.Translation((0, -.11-m["muur_m"], 0)))      # half in de muur (GH en GN11218)
    zr = l["hoogte_rand_m"]
    zw = zr+diepte*helling      # hoogte van het dakvlak bij de stijl
    half, diep = l["stijl_m"][0]/2, .11+l["stijl_m"][1]
    B.doos(HOUT, -half, -diep, m["boven_m"], half, 0, zw-.15)
    A = Vector((0, -.21, zw-.32))
    C = Vector((0, -diepte+.15, zr-.233))
    B.staaf(HOUT, A, C, .14)
    if fijn:
        # Trekregel, schoor, korbeel en ijzeren verbindingsplaten (GH); de bloem op de stijl van GN11218.
        onder = l["trekregel_m"]
        K = A.lerp(C, (A.z-onder-.073)/(A.z-C.z))
        P = Vector((0, -.21, K.z))
        B.staaf(HOUT, P, K, .103)
        B.staaf(HOUT, P.lerp(K, .19), A.lerp(C, .26), .094)
        beeld(B, HOUT, "luifelkorbeel", lambda: luifelzuil.korbeel(half, gevelfactor(), licht=not B.rijk))
        zet(B, f"luifel.korbeel_{nr:02d}", "luifelkorbeel", M @ Matrix.Translation((0, -diep, onder)))
        if B.rijk:
            r, op = l["roosje_m"]
            beeld(B, HOUT, "luifelroosje", lambda: luifelzuil.roosje(r))
            zet(B, f"luifel.roosje_{nr:02d}", "luifelroosje", M @ Matrix.Translation((0, -diep, m["boven_m"]+op)))
        for s in (-1, 1):
            for a in (A, K, A.lerp(C, .26), A.lerp(C, .83), P):
                B.staaf(IJZER, a, a+Vector((s*.15, 0, 0)), .029, 8)
        for i in range(9):
            p = A.lerp(C, .55+.048*i)
            B.staaf(HOUT, p-Z*.077, p-Z*.114, .087, 10)
        B.staaf(IJZER, C-Z*.08, C+Z*.12, .092, 8)
    B.v[i0:] = [(mat, [M @ p for p in pts]) for mat, pts in B.v[i0:]]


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
    # De penanten: de voorkant ligt .11 voor de lijn waar de houten stijl vanaf rekent (console).
    uit = {d["naam"]: max(a["uitsteek_m"][0] for a in d["penanten"])-.11 for d in (m, r)}
    ym, yz = y-uit["middenrisaliet"], y0-uit["middenbouw"]
    plekken = [(soort, Matrix.Translation((x, v, 0)), v-goot_y, muur_y-goot_y)
               for assen, soort, v, goot_y, muur_y in (("consoles_midden_m", "ingang", ym, voor, y), ("consoles_links_m", "vleugel", yz, zij, y0),
                                                       ("consoles_rechts_m", "vleugel", yz, zij, y0)) for x in l[assen]]
    # Ook op de zijkant van de twee hoekpenanten van de ingangspartij staat er een, midden op het stuk voor de gevel (HUA 152772, 959-3210).
    hoek, breed = max(r["penanten"], key=lambda q: q["x"][1]), l["uitsteek_zij_midden_m"]
    uit, v = hoek["x"][1]-.11, y-hoek["uitsteek_m"][0]/2
    plekken += [("vleugel", Matrix.Translation((s*uit, v, 0)) @ Matrix.Rotation(s*pi/2, 4, "Z"), breed+abs(x)-uit, breed) for s, x in ((-1, ml), (1, mr))]
    for nr, (soort, M, diepte, schild) in enumerate(plekken, 1):
        console(B, l, M, nr, soort, diepte, (zw-zr)/schild, fijn)
    B.na_objecten.append(_glad)
    luifelklok(B, l, (ml+mr)/2, voor)
