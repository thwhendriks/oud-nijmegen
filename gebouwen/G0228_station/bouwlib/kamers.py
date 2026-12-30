"""Eenvoudige kamers achter de ramen van de vleugels en de hoekgebouwen (#232).

Zonder die kamers keek je dwars door het gebouw heen: van het perron zag je door twee ramen het plein. De maten staan in
interieur.toml, [kamers]. Een kamer is hier een doos met echte openingen voor de ramen, een lambrisering, een kroonlijst en
een paar deuren; achter het glas hangt vitrage. Alles is betrouwbaarheid C en per kamer te vervangen door een uitgewerkte.

Achter ramen waar geen kamer ligt (dakkapellen, torens, kelderlichten) komt een ondiepe bergruimte: zie zolders()."""
import math

import bmesh
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from . import geo

KOPS = .3            # zo ver mag een raam voorbij een tussenwand steken; boven het plafond twee keer zo ver
WANDEN = {"plein": (0, -1), "oost": (1, 0), "perron": (0, 1), "west": (-1, 0)}     # welke kant de wand op wijst, van de kamer af


def materialen(p):
    from . import materialen as m
    for naam, rgb in p.data["kamers"]["kleur"].items():
        if isinstance(rgb, list):
            m.effen(naam, (*rgb, 1), .62 if naam == "kamerhout" else .85)


def ramen(schil):
    """Alle rechte ruiten van de buitengevel als (as, vlak, van, tot, onder, boven); as 'x': de ruit staat dwars op de x-as."""
    stukken = []
    for vlakken in schil.delen.values():
        for mat, punten in vlakken:
            if not mat.startswith("glas"):
                continue
            for as_, ander in ((0, 1), (1, 0)):
                w = [q[as_] for q in punten]
                if max(w) - min(w) < .002:
                    a, z = [q[ander] for q in punten], [q[2] for q in punten]
                    if max(a) - min(a) > .08 and max(z) - min(z) > .08:
                        stukken.append(["xy"[as_], sum(w) / len(w), min(a), max(a), min(z), max(z)])
    # ruiten die alleen door een stijl of roede gescheiden zijn, vormen samen één raam
    heel = []
    while stukken:
        r = stukken.pop()
        for q in heel:
            if q[0] == r[0] and abs(q[1] - r[1]) < .02 and all(r[i] < q[i + 1] + .25 and r[i + 1] > q[i] - .25 for i in (2, 4)):
                heel.remove(q)
                stukken.append([q[0], q[1], min(q[2], r[2]), max(q[3], r[3]), min(q[4], r[4]), max(q[5], r[5])])
                break
        else:
            heel.append(r)
    return [r for r in heel if r[3] - r[2] > .3 and r[5] - r[4] > .3]


class Kamer:
    def __init__(self, k, d, lagen, glas):
        self.naam, self.d = d["naam"], d
        self.z0, self.z1 = lagen[d["laag"]]
        self.gaten = {w: [] for w in WANDEN}
        diep = k["achter_glas_m"]
        x, y = d["x_m"], d["y_m"]
        los = {"plein": y[0], "perron": y[1], "west": x[0], "oost": x[1]}
        self.maat = {w: v for w, v in los.items() if not isinstance(v, str)}
        self.gevels = [w for w, v in los.items() if isinstance(v, str)]
        midden = k["gevels_m"]
        for w in self.gevels:
            as_ = "y" if w in ("plein", "perron") else "x"
            a, b = (los["west"], los["oost"]) if as_ == "y" else (los["plein"], los["perron"])
            uiterst = (-58.0, 54.7) if as_ == "y" else (.8, 15.3)                      # het gebouw zelf, niet de hekken en poorten ernaast
            a, b = (uiterst[0] if isinstance(a, str) else a), (uiterst[1] if isinstance(b, str) else b)
            dichtbij = [g for g in glas if g[0] == as_ and abs(g[1] - midden[w]) < .8 and min(b, g[3]) - max(a, g[2]) > .3 and g[4] < 11]
            if not dichtbij:
                raise ValueError(f"Kamer {self.naam}: geen raam gevonden aan de kant {w}")
            eigen = [g for g in dichtbij if min(self.z1, g[5]) - max(self.z0, g[4]) > .4]
            naar = 1 if w in ("plein", "west") else -1                                 # de kamer in
            vlak = [g[1] for g in eigen or dichtbij]
            self.maat[w] = (max(vlak) if naar > 0 else min(vlak)) + naar * diep
            self.gaten[w] = eigen

    def stelsel(self, w):
        """Het wandvlak, met de normaal de kamer in; u loopt van links naar rechts voor wie er in de kamer naar kijkt."""
        m = self.maat
        hoek = {"plein": (m["oost"], m["plein"]), "oost": (m["oost"], m["perron"]), "perron": (m["west"], m["perron"]), "west": (m["west"], m["plein"])}[w]
        nx, ny = WANDEN[w]
        lengte = m["oost"] - m["west"] if w in ("plein", "perron") else m["perron"] - m["plein"]
        return geo.Stelsel((*hoek, 0), (-nx, -ny, 0)), lengte

    def glasdiepte(self, w, g):
        """Van het wandvlak tot het glas van raam g."""
        return abs(self.maat[w] - g[1])

    def langs(self, w, a, b):
        """Een stuk [a, b] in wereldmaten als [u0, u1] op de wand."""
        st, _ = self.stelsel(w)
        as_ = 0 if w in ("plein", "perron") else 1
        u = sorted((q - st.o[as_]) * st.u[as_] for q in (a, b))
        return u[0], u[1]


def _wand(B, st, lengte, z0, z1, gaten, mat):
    """Een wandvlak met rechthoekige gaten [u0, u1, z0, z1]."""
    grenzen = sorted({0.0, lengte, *(min(max(u, 0.0), lengte) for g in gaten for u in g[:2])})
    for u, v in zip(grenzen, grenzen[1:]):
        if v - u < 1e-4:
            continue
        z = z0
        for g in sorted((g for g in gaten if g[0] < (u + v) / 2 < g[1]), key=lambda g: g[2]):
            if g[2] - z > 1e-4:
                B.vlak(mat, [st.p(u, z), st.p(v, z), st.p(v, g[2]), st.p(u, g[2])])
            z = max(z, g[3])
        if z1 - z > 1e-4:
            B.vlak(mat, [st.p(u, z), st.p(v, z), st.p(v, z1), st.p(u, z1)])


def _kamer(B, k, c):
    begin = B.merk()
    m, z0, z1 = c.maat, c.z0, c.z1
    x0, x1, y0, y1 = m["west"], m["oost"], m["plein"], m["perron"]
    boven = c.d["laag"] == "verdieping"
    lam = k["plint_m"] if boven else k["lambrisering_m"]
    B.vlak("kamervloer", [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)])
    B.vlak("kamerplafond", [(x0, y1, z1), (x1, y1, z1), (x1, y0, z1), (x0, y0, z1)])
    for w in WANDEN:
        st, lengte = c.stelsel(w)
        gaten = []
        for g in c.gaten[w]:
            u0, u1 = c.langs(w, g[2], g[3])
            s0, s1, r1 = max(u0 - .02, -KOPS), min(u1 + .02, lengte + KOPS), min(g[5] + .02, z1 + 2 * KOPS)
            u0, u1 = max(s0, 0), min(s1, lengte)
            a, b = max(g[4] - .02, z0), min(r1, z1 - .02)
            if g[4] < z0 + .3:
                a = z0
            if u1 - u0 < .1 or b - a < .1:
                continue
            gaten.append((u0, u1, a, b))
            # Steekt het raam een stukje voorbij de tussenwand of het plafond, dan zit daar de kopse kant van die wand of vloer
            for e, f, o, t in ((s0, 0, a, r1), (lengte, s1, a, r1), (max(s0, 0), min(s1, lengte), z1 - .02, r1)):
                if f - e > .001 and t - o > .001:
                    B.vlak("kamerwand", [st.p(f, o), st.p(e, o), st.p(e, t), st.p(f, t)])
            u0, u1, b = min(u0, s0), max(u1, s1), max(b, r1)
            d = .012 - c.glasdiepte(w, g)                    # de dagkant, tot vlak voor het glas
            for p, q in (((u0, a), (u1, a)), ((u1, a), (u1, b)), ((u1, b), (u0, b)), ((u0, b), (u0, a))):
                mat = "kamerhout" if p[1] == q[1] == a else "kamerwand"
                B.vlak(mat, [st.p(*p), st.p(*q), st.p(*q, d), st.p(*p, d)])
        doorgang = c.d.get("woningdoorgang")
        if doorgang and doorgang[0] == w:
            _, (a, b), doorgang_top = doorgang
            # Hier staat de afgewerkte wand van het portaal, ook aan de kamerzijde.
            gaten.append((*c.langs(w, a, b), z0, doorgang_top))
        _wand(B, st, lengte, z0, z1, gaten, "kamerwand")
        # lambrisering: een plank van 2 cm met een lijst erop, onderbroken bij deuren en ramen
        deuren = [c.langs(w, a, b) for kant, a, b in c.d.get("deuren", []) if kant == w]
        weg = [(u - k["deur_m"][1], v + k["deur_m"][1], 9) for u, v in deuren] + [(u, v, a - z0) for u, v, a, b in gaten if a - z0 < lam + .02]
        grenzen = sorted({0.0, lengte, *(min(max(u, 0.0), lengte) for g in weg for u in g[:2])})
        for u, v in zip(grenzen, grenzen[1:]):
            raak = [g for g in weg if g[0] < (u + v) / 2 < g[1]]
            h = min([lam] + [0 if g[2] == 9 else g[2] - .03 for g in raak])
            if v - u > .02 and h > .1:
                B.sdoos(st, "kamerhout", u, v, z0, z0 + h, 0, .02)
                if not boven:
                    B.sdoos(st, "kamerhout", u, v, z0 + h - .05, z0 + h, .02, .045)
                    B.sdoos(st, "kamerhout", u, v, z0, z0 + .16, .02, .035)
        h = k["kroonlijst_m"]
        B.vlak("kamerplafond", [st.p(0, z1 - h, 0), st.p(lengte, z1 - h, 0), st.p(lengte, z1 - h, .03), st.p(0, z1 - h, .03)])
        B.vlak("kamerplafond", [st.p(0, z1 - h, .03), st.p(lengte, z1 - h, .03), st.p(lengte, z1, h * .8), st.p(0, z1, h * .8)])
        hoog, stijl = k["deur_m"]
        for u, v in deuren:
            B.sdoos(st, "kamerhout", u, v, z0, z0 + hoog, 0, .012)
            for a, b in ((u - stijl, u), (v, v + stijl)):
                B.sdoos(st, "kamerhout", a, b, z0, z0 + hoog + stijl, 0, .05)
            B.sdoos(st, "kamerhout", u, v, z0 + hoog, z0 + hoog + stijl, 0, .05)
            n = 2 if v - u > 1.3 else 1                      # vleugels, elk met twee panelen
            for i in range(n):
                a, b = u + (v - u) * i / n + .12, u + (v - u) * (i + 1) / n - .12
                for onder, top in ((.2, .85), (1.05, hoog - .15)):
                    B.sdoos(st, "kamerhout", a, b, z0 + onder, z0 + top, .012, .024)
    for y in c.d.get("balken_y_m", []):
        B.doos("kamerplafond", x0, y - .15, z1 - .32, x1, y + .15, z1 + .01)
    for a, b, e, f, h in c.d.get("meubels", []):
        B.doos("kamerhout", a, e, z0, b, f, z0 + h - .04)
        B.doos("kamerhout", a - .04, e - .04, z0 + h - .04, b + .04, f + .04, z0 + h)

    if "hoek_werklieden" in c.d:
        from . import werklieden
        werklieden.hoek(B, begin, *c.d["hoek_werklieden"])


def _doek(B, st, u0, u1, z0, z1, d, plooi, grof):
    """Vitrage in plooien, d meter voor het wandvlak (negatief: naar het glas). Twee kanten, want je ziet hem van buiten en van binnen."""
    breed, diep = plooi
    n = max(2, round((u1 - u0) / breed * (4 if not grof else 2)))
    hoog = max(1, round((z1 - z0) / (.9 if not grof else 2.0)))
    lijn = [(u0 + (u1 - u0) * i / n, d + diep * math.sin((u1 - u0) * i / n / breed * 2 * math.pi)) for i in range(n + 1)]
    for (a, da), (b, db) in zip(lijn, lijn[1:]):
        for j in range(hoog):
            o, t = z0 + (z1 - z0) * j / hoog, z0 + (z1 - z0) * (j + 1) / hoog
            B.vlak("vitrage", [st.p(a, o, da), st.p(b, o, db), st.p(b, t, db), st.p(a, t, da)])
            B.vlak("vitrage", [st.p(b, o, db - .002), st.p(a, o, da - .002), st.p(a, t, da - .002), st.p(b, t, db - .002)])


def kamers(B, schil, p, zonder=(), grof=False):
    """zonder: uitgewerkte ruimten die niet meegaan; daar komt de eenvoudige voor in de plaats. grof: minder plooien (web)."""
    k = p.data["kamers"]
    materialen(p)
    B.kies("kamers")
    glas = ramen(schil)
    v = k["vitrage"]
    alle, gebouwd, gehangen = [], 0, 0
    for d in k["kamer"]:
        if d["laag"] == "verdieping" and "woningportaal" not in zonder:
            from . import woningportaal
            if d["naam"] in woningportaal.OUD and woningportaal.aan(p):
                # De achterliggende kamer houdt de oude raamwand. Alleen het echte kozijn gebruiken.
                d = dict(d, deuren=[], woningdoorgang=woningportaal.oud(d["naam"]))
        c = Kamer(k, d, k["lagen"], glas)
        if d["laag"] == "verdieping" and "wachtkamer" not in zonder and min(c.maat["oost"], p.wr) - max(c.maat["west"], p.wl) > .1:
            c.z0 = max(c.z0, p.wz + p.data["wachtkamer"]["hoogte_m"] + .05)     # niet door het gewelf van de zaal eronder (F33162) heen (#308)
        if d.get("woningdoorgang"):
            c.z0 = max(c.z0, woningportaal.H)
        alle.append(c)
        if "in_plaats_van" not in d or d["in_plaats_van"] in zonder:
            _kamer(B, k, c)
            gebouwd += 1
    for c in alle:
        if c.d.get("eigen_vitrage"):
            continue  # as 8 en 9 van A5.4 hebben hun eigen vitrage, ook bij weglaten
        for w in c.gevels:
            st, _ = c.stelsel(w)
            for g in c.gaten[w]:
                soort = next((s for x, laag, s in v["ramen"] if w == "plein" and laag == c.d["laag"] and abs((g[2] + g[3]) / 2 - x) < .4), None)
                if w == "perron" and "plein" in c.gevels:        # van gevel tot gevel: niet erdoorheen kijken
                    if "in_plaats_van" in c.d and c.d["in_plaats_van"] not in zonder:
                        continue            # een uitgewerkte zaal met open deuren (#308): door de bovenlichten zie je van het perron alleen het plafond
                    if "hoek_werklieden" in c.d and g[3] <= c.d["hoek_werklieden"][0]:
                        continue  # het perronvak ligt geheel in de nieuwe kamer
                    soort = "heel"
                for a, b, o, t in v["delen"].get(soort, []):
                    u0, u1 = c.langs(w, g[2] + (g[3] - g[2]) * a, g[2] + (g[3] - g[2]) * b)
                    ver = .035 - c.glasdiepte(w, g)              # 35 mm achter het glas
                    _doek(B, st, u0, u1, g[4] + (g[5] - g[4]) * o, g[4] + (g[5] - g[4]) * t, ver, v["plooi_m"], grof)
                    gehangen += 1
    print(f"kamers: {gebouwd} gebouwd, {gehangen} stukken vitrage, {len(B.v)} vlakken", flush=True)
    return alle


def zolders(buiten, binnen, p):
    """Een ondiepe bergruimte achter elk raam waar je anders door het gebouw heen of tegen de binnenkant van een muur kijkt.
    Kijkt per raam met stralen naar binnen: komt meer dan een vijfde nergens op uit, dan ontbreekt daar een ruimte."""
    from . import hoge_spil
    k = p.data["kamers"]["zolder"]
    diepst, minst = k["diep_m"]
    V, F, ruiten = [], [], []
    for zone, obs in (("buiten", buiten), ("binnen", binnen)):
        for naam, ob in obs.items():
            me, mw = ob.data, ob.matrix_world
            hoeken = [mw @ Vector(h) for h in ob.bound_box]
            if max(h.x for h in hoeken) < -62 or min(h.x for h in hoeken) > 60 or max(h.y for h in hoeken) < -2 or min(h.y for h in hoeken) > 18:
                continue
            mats = [m.name if m else "-" for m in me.materials]
            n0 = len(V)
            V += [mw @ q.co for q in me.vertices]
            for q in me.polygons:
                m = mats[q.material_index] if mats else "-"
                if m.startswith("glas"):
                    if zone == "buiten" and q.area > .03:
                        ruiten.append([V[n0 + i] for i in q.vertices])
                elif m not in ("matglas", "uurglas", "portaalglas", "ruit", "kapglas"):
                    F.append([n0 + i for i in q.vertices])
    boom = BVHTree.FromPolygons(V, F)
    # ruiten die in één vlak aan elkaar grenzen zijn één raam
    ramen_ = []
    for r in ruiten:
        n = (r[1] - r[0]).cross(r[2] - r[0]).normalized()
        if abs(n.z) > .8:
            continue
        lo, hi = [min(q[i] for q in r) for i in range(3)], [max(q[i] for q in r) for i in range(3)]
        for w in ramen_:
            if n.dot(w[0]) > .98 and all(lo[i] < w[2][i] + .12 and hi[i] > w[1][i] - .12 for i in range(3)):
                w[1], w[2] = [min(a, b) for a, b in zip(w[1], lo)], [max(a, b) for a, b in zip(w[2], hi)]
                w[3] += r
                break
        else:
            ramen_.append([n, lo, hi, list(r)])
    B = geo.Bouwer().kies("zolders")
    gemaakt, klein = 0, 0
    for n, lo, hi, punten in ramen_:
        m = Vector([(a + b) / 2 for a, b in zip(lo, hi)])
        if not (-60.5 < m.x < 58 and -1.2 < m.y < 17.5 and m.z > -1):
            continue
        if p.l - .7 < m.x < p.h + .7 and -1 < m.y < 15.7 and p.z < m.z < 13.5:      # de hal
            continue
        if hoge_spil.eigen_ruit(p.t, m):
            continue
        # opzij, langs het glas omhoog en naar buiten: ook goed voor een dakraam, dat schuin ligt
        opzij = Vector((0, 0, 1)).cross(n).normalized()
        op = n.cross(opzij)

        def p3(a, b, c):
            return m + opzij * a + op * b + n * c
        us, zs, ds = ([(q - m).dot(as_) for q in punten] for as_ in (opzij, op, n))
        u0, u1, z0, z1, d = min(us), max(us), min(zs), max(zs), min(ds) - .012
        if (u1 - u0) * (z1 - z0) < .08:
            continue
        slecht, tal = 0, 0
        for i in range(5):
            for j in range(12):
                o = p3(u0 + (u1 - u0) * (.15 + .7 * i / 4), z0 + (z1 - z0) * (.15 + .7 * (i * 2 % 5) / 4), d)
                a, h = j * 2.399963, math.radians(8 + 42 * j / 11)
                r = (-n * math.cos(h) + (opzij * math.cos(a) + op * math.sin(a)) * math.sin(h)).normalized()
                plek, nor, _, _ = boom.ray_cast(o, r, 40)
                tal += 1
                slecht += plek is None or nor.dot(r) > 0
        if slecht < .2 * tal:
            continue
        vrij = 99.0
        for u in (.08, .5, .92):
            for z in (.08, .5, .92):
                o = p3(u0 + (u1 - u0) * u, z0 + (z1 - z0) * z, d)
                plek, _, _, ver = boom.ray_cast(o, -n, 40)
                vrij = min(vrij, ver if plek is not None else 99)
        diep = min(diepst, vrij * .45 if vrij < 3 else vrij - .3)       # torens: ook de overkant krijgt er een
        if diep < minst:
            klein += 1
            continue
        e = d - diep
        for (a, b), (c, f) in (((u0, z0), (u1, z0)), ((u1, z0), (u1, z1)), ((u1, z1), (u0, z1)), ((u0, z1), (u0, z0))):
            B.vlak("zolderhout", [p3(a, b, d), p3(c, f, d), p3(c, f, e), p3(a, b, e)])
        B.vlak("zolderhout", [p3(u0, z0, e), p3(u1, z0, e), p3(u1, z1, e), p3(u0, z1, e)])
        gemaakt += 1
    if B.v:
        me = bpy.data.meshes.new("zolders")
        bm = bmesh.new()
        for _, punten in B.v:
            bm.faces.new([bm.verts.new(q) for q in punten])
        bm.to_mesh(me)
        bm.free()
        me.materials.append(bpy.data.materials["zolderhout"])
        ob = bpy.data.objects.new("zolders", me)
        ob["betrouwbaarheid"] = k["betrouwbaarheid"]
        bpy.context.scene.collection.objects.link(ob)
        binnen["zolders"] = ob
    print(f"zolders: {gemaakt} van de {len(ramen_)} ramen kregen een bergruimte, {klein} hadden er geen plaats voor", flush=True)
