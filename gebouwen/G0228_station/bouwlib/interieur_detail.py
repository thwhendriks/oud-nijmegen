"""Draaiwerk, gebogen profielen en de plaatsen van het beeldhouwwerk in de hal."""
from math import cos, pi, radians, sin
from random import Random
import bmesh
import bpy
from mathutils import Vector, Matrix
from . import geo, render


def vloeiend(reeks, n=4):
    """Catmull-Rom door de getekende steunpunten, ook voor de dikte."""
    uit = []
    p = [reeks[0]] + reeks + [reeks[-1]]
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        for j in range(n):
            t = j/n
            uit.append(b+((c-a)+((2*a-5*b+4*c-d)+(3*(b-c)+d-a)*t)*t)*t*.5)
    return uit + [reeks[-1]]


def buis(B, mat, pad, r, n=8, breedte=1):
    """Doorlopend profiel met eventueel variabele straal en afgeplatte doorsnede."""
    ps = [Vector(q) for q in pad]
    if B.detail == 1:
        n = min(n, 5)
    elif isinstance(r, list) and len(pad) <= 10:
        ps, r = vloeiend(ps), vloeiend(r)
    vorig = None
    for i, p in enumerate(ps):
        t = (ps[min(i+1, len(ps)-1)]-ps[max(i-1, 0)]).normalized()
        if i == 0:
            a = t.orthogonal().normalized()
        else:
            a = (a-t*a.dot(t)).normalized()
        b = t.cross(a)
        straal = r[i] if isinstance(r, list) else r
        rand = [p+straal*(a*cos(j*2*pi/n)*breedte+b*sin(j*2*pi/n)) for j in range(n)]
        if vorig is None:
            B.vlak(mat, rand[::-1])
        else:
            for j in range(n):
                B.vlak(mat, [vorig[j-1], vorig[j], rand[j], rand[j-1]])
        vorig = rand
    B.vlak(mat, rand)


def polijst(me):
    """Las de losse vlakken. Behoud snijkanten aan plinten en dekplaten."""
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=.00005)
    bm.normal_update()
    for f in bm.faces:
        f.smooth = True
    for e in bm.edges:
        e.smooth = e.is_manifold and e.calc_face_angle(2) < .72
    bm.to_mesh(me)
    bm.free()
    me.update()


def mof(B, lagen, n=16):
    """Gesloten vorm door ellipsen op elkaar: (x, y, z, halve maat x, halve maat y), van onder naar boven."""
    randen = [[(x+a*cos(i*2*pi/n), y+b*sin(i*2*pi/n), z) for i in range(n)] for x, y, z, a, b in lagen]
    huid(B, randen)


def huid(B, randen):
    """Gesloten huid over een reeks randen met evenveel punten."""
    B.vlak("snijwerk", randen[0][::-1])
    for q, r in zip(randen, randen[1:]):
        for i in range(len(q)):
            B.vlak("snijwerk", [q[i-1], q[i], r[i], r[i-1]])
    B.vlak("snijwerk", randen[-1])


def knop(B, x, y, z, rx, ry=None, rz=None, n=10):
    """Bol of ellipsoïde: een bloem, vrucht of parel in het snijwerk."""
    ry, rz, m = ry or rx, rz or rx, max(2, n//4)
    mof(B, [(x, y, z+rz*sin(t), max(.001, rx*cos(t)), max(.001, ry*cos(t)))
            for t in [i*pi/2/m for i in range(-m, m+1)]], n)


def afdruk(naam, vorm, betrouwbaarheid, klei, stof="snijwerk", lasafstand=.00005):
    """Origineel uit (punten, vlakken) van bouwlib/beelden: glad, met scherpe randen waar de steen een hoek maakt."""
    B = geo.Bouwer().kies(naam)
    punten = [Vector(q) for q in vorm[0]]
    for v in vorm[1]:
        B.vlak(stof, [punten[i] for i in v])
    ob = render.maak_objecten(B, {naam: betrouwbaarheid}, klei)[naam]
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=lasafstand)
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.shade_smooth()
    ob.data.set_sharp_from_angle(angle=radians(50))
    return ob


def op_gaanderij(zuilen, y, midden):
    """Aan de lange wanden loopt de bundel door tot op de gaanderij; alleen in de middenbeuk aan het plein staat hij op een zuiltje."""
    return y == zuilen[-1] or (y == zuilen[0] and not midden)


def beeldhouwwerk(binnen, p, klei, licht=False, rijk=True):
    """Snij één origineel per soort. De afdrukken delen hun mesh, ook in de GLB. licht = webmodel, rijk = False: lichte kijker."""
    from .beelden import ribkapiteel, rozet, sluitsteen, zuilkapiteel   # pas hier: het gereedschap staat bij het perron, en dat haalt zijn lampen weer uit de hal
    from .interieur_gewelf import knoppen

    def zet(ob, matrices):
        """Het origineel op de eerste plaats, op de andere plaatsen kopieën met hetzelfde gaas."""
        if ob.name == "gewelfknop":
            # #325 · de zes lage eindknoppen behouden hun eigen vorm en schaal.
            from .beelden import gewelfknop07
            vrij = [m for m in matrices if m[0][0] == 1]
            matrices = [m for m in matrices if m[0][0] != 1]
            knop = afdruk("gewelfknop07", gewelfknop07.vorm(), "C", klei, lasafstand=.000001)
            zet(knop, vrij)
        for i, m in enumerate(matrices):
            k = ob.copy() if i else ob
            if i:
                bpy.context.scene.collection.objects.link(k)
            k.matrix_world = m
            if k.get("ornament") == "ramshoorn":
                # Klein eigen positieraster per kapiteel, ook voor gedeelde mallen.
                x, y, _ = m.translation
                rij = "n" if x > 0 else "z"
                nr = min(range(len(zuilen)), key=lambda j: abs(zuilen[j]-y)) + 1
                k["ornament_plek"] = f"{rij}{nr}"
                if fijn == 2 and k["ornament_plek"] == "z3" and k.name.startswith("kapiteel_schild_ram"):
                    from .beelden import schild09
                    veld = afdruk("schild09", schild09.vorm(), "C", klei, lasafstand=.000001)
                    veld.matrix_world = m
                    veld["ornament"] = "ramshoorn"
                    veld["ornament_plek"] = "z3"
                    binnen[veld.name] = veld
            binnen[k.name] = k

    g, w = p.data["bogen"], p.data["zuilen"]
    fijn = 0 if licht else 2 if rijk else 1
    zuilen = [p.d+w["responds_voor_m"], p.voor, p.na, p.achter-w["responds_achter_m"]]
    half = g["dikte_m"]/2
    plaatsen = {}
    # De vier vrije zuilen wisselen kruislings. De losse proef heeft één nieuwe kop op N3.
    regels = p.data["zuilkapiteel"]
    proef = regels.get("ramshoorn_middenboog", False)
    alle = proef and regels.get("ramshoorn_alle", False)
    for x, y, ontwerp in zip([a for a in p.assen for _ in (0, 1)], zuilen[1:-1]*2, regels["vrij"]["zuid"]+regels["vrij"]["noord"]):
        soort = ontwerp if fijn == 2 else "schild"
        if alle:
            soort = ontwerp + "_ram"
        elif proef and x == p.assen[1] and y == p.na and ontwerp == "blad":
            soort = "blad_ram"
        plaatsen.setdefault("kapiteel_"+soort, []).append((x, y, p.kapiteel, 0))
    plaatsen["kapiteel_muur"] = [(x, y, p.kapiteel, hoek) for x in p.assen for y, hoek in ((zuilen[0], 0), (zuilen[-1], pi))]
    if alle and fijn == 2:
        from .beelden import hanger10
        hanger = afdruk("hanger10", hanger10.vorm(), "C", klei, lasafstand=.000001)
        hanger["ornament"] = "ramshoorn"
        standen = []
        for groep, plekken in plaatsen.items():
            for x, y, h, hoek in plekken:
                for a in ((hoek+pi,) if groep == "kapiteel_muur" else (0, pi)):
                    standen.append(Matrix.Translation((x, y, h)) @ Matrix.Rotation(a, 4, 'Z'))
        zet(hanger, standen)
    plaatsen.update(kapiteeltje=[], kapiteeltje_kort=[])
    vulling = p.data["sluitsteen"]["vulling"]
    for x in p.assen:
        midden = -1 if x > 0 else 1
        for s in (-1, 1):
            hoek = 0 if s > 0 else pi
            # Alleen de twee buitenzijden delen B1. Binnen blijft de bestaande steen.
            soort = vulling["noord" if x > 0 else "zuid"]["midden"] if s == midden else "b1"
            plaatsen.setdefault("sluitsteen_"+soort, []).append(
                (x+s*half, p.hart, p.z+g["sluitsteen_m"][1], hoek))
            top = p.z+g["kapiteeltje_m"][1 if s == midden else 0][1]
            for y in zuilen+([p.hart] if s == midden else []):
                if op_gaanderij(zuilen, y, s == midden):
                    continue
                # Boven de sluitsteen is het kapiteel kort, zonder de hals onder de ring (F65729).
                kort = y == p.hart
                plaatsen["kapiteeltje_kort" if kort else "kapiteeltje"].append(
                    (x+s*g["zuiltje_hart_m"], y, p.z+g["hartzuiltje"]["kapiteel_m"][1] if kort else top, hoek))
    # Dezelfde kapiteeltjes staan op de zuiltjes van de twee kopwanden (F65729, F65730).
    k = p.data["kopwanden"]
    for x, s in ((p.l, 1), (p.h, -1)):
        for y in (p.voor, p.hart, p.na):
            plaatsen["kapiteeltje"].append((x+s*(k["vlak_m"]+k["voor_m"]+k["zuiltje_m"][0]), y, p.z+p.data["gewelf"]["kopbundel_m"][0], 0 if s > 0 else pi))
    for naam in plaatsen:
        if naam == "sluitsteen_b1":
            from .beelden import blad_b1
            ob = blad_b1.origineel(naam, fijn, klei)
        elif naam.startswith("kapiteel_"):
            muur = naam == "kapiteel_muur"
            if alle or naam == "kapiteel_blad_ram":
                from .beelden import ramshoorn
                # De gebruikelijke lasafstand raakt ook twee paar afzonderlijke punten van het fijnste gaas.
                ontwerp = regels["muur"] if muur else naam.split("_")[1]
                vorm = ramshoorn.kapiteel(fijn, ontwerp, muur) if alle else ramshoorn.steen(fijn)
                ob = afdruk(naam, vorm, regels["betrouwbaarheid"], klei, lasafstand=.000001)
                ob["ornament"] = "ramshoorn"
            else:
                ontwerp = regels["muur"] if muur else naam.split("_")[1]
                ob = afdruk(naam, zuilkapiteel.steen(fijn, ontwerp, muur), regels["betrouwbaarheid"], klei)
        elif naam.startswith("kapiteeltje"):        # deze en de sluitstenen zijn op F65729 en F65731 zo donker als de bogen
            ob = afdruk(naam, ribkapiteel.steen(fijn, naam.endswith("kort")), p.data["ribkapiteel"]["betrouwbaarheid"], klei, "steen")
        else:
            soort = naam.split("_")[1]
            ob = afdruk(naam, sluitsteen.steen(soort, fijn), p.data["sluitsteen"]["zekerheid"][soort], klei, "steen")
        zet(ob, [Matrix.Translation(q[:3]) @ Matrix.Rotation(q[3], 4, 'Z') for q in plaatsen[naam]])
    if fijn == 2:                               # de lichte uitvoeringen hebben eenvoudige knoppen, zie ribben()
        # Op F65733 is de grote rozet zo donker als de stenen blokken in de ribben, en de kleine knop iets lichter.
        for maak, stof, lijst in zip((rozet.gewelfrozet, rozet.gewelfknop), ("steen", "snijwerk"), knoppen(p)):
            if maak is rozet.gewelfrozet:
                # #323 · uitsluitend de tien grote stenen. knoppen() beheert alle aanzetten.
                from .beelden import hangrozet05
                ob = afdruk(maak.__name__, hangrozet05.vorm(), "C", klei, stof, lasafstand=.000001)
            else:
                ob = afdruk(maak.__name__, maak(), p.data["gewelf"]["betrouwbaarheid"], klei, stof)
            zet(ob, [Matrix.Translation(plek) @ Matrix.Diagonal((*schaal, 1)) for plek, schaal in lijst])


class Steenlaag(list):
    """Vlak met voegcoördinaten, ook na een ongeknipte kopie in een doorsnede."""


VOEGVRIJ = (.0125, .1125)       # een strook binnen een halve steen: in geen enkele laag een staande voeg


def verspring(plek):
    """Waar een vak baksteen in het verband begint, uit zijn plek: hele stenen opzij en een even aantal lagen hoger. De
    voegen blijven dan liggen en toch hebben geen twee vakken dezelfde stenen."""
    lot = Random(" ".join(f"{q+0:.2f}" for q in plek))
    return lot.randrange(8)/4, lot.randrange(32)/4


def metsel(B, pad, r, materialen, n, begin=0, soort=None):
    """Rol het verband rond een rechte of gebogen pijler, met hele stenen rondom.

    begin = hoek van het eerste hoekpunt (pi/8 zet bij n=8 een plat vlak naar voren).
    soort = "pijler": elk baksteenvak begint met een hele laag. "ring": ook zonder staande voegen,
    want de dunne zuiltjes zijn van ronde stenen gestapeld (F65731, F65729).
    """
    if B.detail == 1:
        n = min(n, 12)
    ps = [Vector(q) for q in pad]
    a = (ps[-1]-ps[0]).cross(geo.Z).normalized()
    if not a.length:
        a = Vector((1, 0, 0))
    lengte = 0
    omtrek = max(3, round(2*pi*r/.184))/4
    for i, p in enumerate(ps):
        t = (ps[min(i+1, len(ps)-1)]-ps[max(i-1, 0)]).normalized()
        b = t.cross(a)
        rand = [p+r*(a*cos(begin+j*2*pi/n)+b*sin(begin+j*2*pi/n)) for j in range(n)]
        if i == 0:
            B.vlak("steen", rand[::-1])
        if i:
            if soort:
                lengte = 0
            eind = lengte+(p-ps[i-1]).length
            for j in range(n):
                k = (j+1)%n
                vlak = Steenlaag([vorig[j], vorig[k], rand[k], rand[j]])
                u, v = omtrek*j/n, omtrek*(j+1)/n
                if soort == "ring":
                    u, v = (.05, .075) if j % 2 else (.075, .05)
                vlak.uv = [(u, lengte/.536), (v, lengte/.536), (v, eind/.536), (u, eind/.536)]
                B.v.append((materialen[i-1], vlak))
            lengte = eind
        vorig = rand
    B.vlak("steen", rand)


def werk_af(binnen, B):
    """Bekleedt en polijst de delen van het interieur zoals ze uit render.maak_objecten komen, ook wat als los voorwerp is neergezet (Bouwer.plaats)."""
    vormen = {naam: vorm for naam, vorm, _ in B.plaatsen}
    for naam, ob in binnen.items():
        bekleed(ob.data, B.vormen[vormen[naam]] if naam in vormen else B.delen[naam])
        if naam.split(".")[0] in ("zuilen", "lampen", "bogen", "buffet", "gewelf", "betimmering", "loketten", "windvang", "gaanderij"):
            polijst(ob.data)


def bekleed(me, vlakken):
    """Lokale meters per band of per raam. Koppel vóór het lassen van hoekpunten."""
    hout = ("lijst", "kap", "eiken", "eiken_bureau")
    if any(mat in hout for mat, pts in vlakken):
        slijtrand = me.attributes.new("Slijtrand", 'FLOAT_VECTOR', 'CORNER')
        for f, (mat, pts) in zip(me.polygons, vlakken):
            if mat in hout and hasattr(pts, "slijt"):
                for i, plek in zip(f.loop_indices, pts.slijt):
                    slijtrand.data[i].vector = (*plek, 0)
            elif mat in hout and len(pts) == 4:
                w, h = (pts[1]-pts[0]).length/2, (pts[3]-pts[0]).length/2
                for i, (a, b) in zip(f.loop_indices, [(-w,-h),(w,-h),(w,h),(-w,h)]):
                    slijtrand.data[i].vector = (a/w if w else 0, b/h if h else 0, 0)
    if not any(mat in ("matglas", "rib") for mat, pts in vlakken):
        return
    laag = me.uv_layers.new(name="Verband", do_init=False)
    for f, (mat, pts) in zip(me.polygons, vlakken):
        if mat == "matglas" and hasattr(pts, "uv"):
            uv = pts.uv                         # zelfde loodlijnen als aan het plein
        elif mat == "matglas":
            us = [q.x+q.y for q in pts]
            u, z = min(us), min(q.z for q in pts)
            b = max(us)-u
            uv = [((a-u)*5/b, (q.z-z)/.9) for a, q in zip(us, pts)]
        elif mat == "rib" and hasattr(pts, "uv"):
            uv = pts.uv
        else:
            continue
        for i, paar in zip(f.loop_indices, uv):
            laag.data[i].uv = paar
