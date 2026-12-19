"""Interieur G0228. De schil blijft apart, ook bij het exporteren."""
import time
import tomllib
from pathlib import Path
import bpy
from mathutils import Vector
from . import geo, materialen, render, interieur_bogen, interieur_inrichting


class Plan:
    def __init__(self, g):
        with Path(__file__).resolve().parents[1].joinpath("interieur.toml").open("rb") as f:
            self.data = tomllib.load(f)
        delen = {d["naam"]: d for d in g["bouwdeel"]}
        m = self.m = delen["middenbouw"]
        r = self.r = delen["middenrisaliet"]
        w = self.w = delen["linkervleugel"]
        t = delen["traptoren"]
        self.d = d = self.data["hal"]["wand_m"]
        vrij = self.data["hal"]["plafond_vrij_m"]
        self.l, self.h = m["x_links_m"] + d, m["x_rechts_m"] - d
        self.toren = t["x_m"] - t["straal_m"] - vrij
        self.hoek = t["y_m"] + t["straal_m"] + d
        self.a, self.b = r["x_links_m"], r["x_rechts_m"]
        self.v = d - r["voorsprong_m"]
        self.diep = m["diepte_m"]
        self.achter = self.diep - d
        self.z, self.top = m["hoogte_vloer_m"], m["hoogte_goot_m"] - vrij
        zuil = self.data["zuilen"]
        self.voor = self.diep*zuil["fractie"]
        self.na = self.diep-self.voor
        self.kapiteel = self.z+(self.na-self.voor)*zuil["hoogte_per_overspanning"]
        self.straal = (self.na-self.voor)*zuil["diameter_per_overspanning"]/2
        stap = (w["x_rechts_m"] - w["x_links_m"]) / w["traveeen"]
        self.wl = w["x_links_m"] + (self.data["wachtkamer"]["eerste_travee"] - 1) * stap + d
        self.wr = w["x_rechts_m"] - d
        self.wv = w["y_voorgevel_m"] + d
        self.wa = w["y_voorgevel_m"] + w["diepte_m"] - d
        self.wz, self.wtop = w["hoogte_vloer_m"], w["hoogte_goot_m"] - vrij

    def standpunten(self):
        for naam in ("F65731", "F65730"):
            dx, fy, oog, hoek, lens, sx, sy = self.data["camera"][naam]
            yield dict(naam=naam, positie_m=(self.h-dx, self.diep*fy, self.z+oog),
                       kijk_graden=(hoek, 0, 0), brandpunt_mm=lens,
                       verschuiving=(sx, sy), beeld_px=(16, 9))
        yield dict(naam="F33162", positie_m=(self.wl+.5, self.wv+.35, self.wz+1.6),
                   kijk_graden=(37, 0, 0), brandpunt_mm=15,
                   verschuiving=(0, .068), beeld_px=(16, 9))


def wand(B, schil, deel, st, lengte, vloer, top, dikte):
    """Binnenvlak met echte gaten. Projecteer de glaspolygonen op het binnenblad.

    u loopt naar rechts gezien vanuit de kamer, d positief de kamer in.
    Ook de diepte van de bestaande negge komt zo uit de gebouwde gevel.
    """
    gaten = []
    for mat, punten in schil.delen[deel]:
        if not mat.startswith("glas"):
            continue
        ds = [(p-st.o).dot(st.n) for p in punten]
        if min(ds) < -dikte or max(ds) >= 0 or max(ds)-min(ds) > .001:
            continue
        rand = [((p-st.o).dot(st.u), p.z) for p in reversed(punten)]
        links, rechts = min(u for u, z in rand), max(u for u, z in rand)
        if links < 0 or rechts > lengte or min(z for u, z in rand) >= top:
            continue
        gaten.append((links, rechts, rand, ds[0]))

    def vlak(u, v, laag, hoog):
        if hoog-laag > .0001:
            B.vlak("kalk", [st.p(u, laag), st.p(v, laag), st.p(v, hoog), st.p(u, hoog)])

    grenzen = sorted({0, lengte} | {u for gat in gaten for u in gat[:2]})
    for u, v in zip(grenzen, grenzen[1:]):
        z = vloer
        for l, r, rand, _ in sorted(gaten, key=lambda g: min(p[1] for p in g[2])):
            if l <= (u+v)/2 <= r:
                vlak(u, v, z, min(p[1] for p in rand))
                z = max(p[1] for p in rand)
        vlak(u, v, z, top)
    for l, r, rand, d in gaten:
        kruin = max(z for u, z in rand)
        for p, q in zip(rand, rand[1:]+rand[:1]):
            B.vlak("kalk", [st.p(*p), st.p(*q), st.p(*q, d), st.p(*p, d)])
            if p[0] > q[0]:
                drie = [st.p(*q), st.p(*p)]
                for u, z in (p, q):
                    if z < kruin-.0001:
                        drie.append(st.p(u, kruin))
                if len(drie) > 2:
                    B.vlak("kalk", drie)
        B.vlak("matglas", [st.p(*p, d+.005) for p in rand])
    print(f"{deel}: {len(gaten)} openingen bij {tuple(round(v, 2) for v in st.o)}")
    return gaten


def dozen(B, schil, p):
    def kamer(naam, omtrek, delen, z, top):
        B.kies(naam)
        B.vlak("tegel", [(x, y, z+.001) for x, y in omtrek])
        if naam == "wachtkamer":
            B.vlak("kalk", [(x, y, top) for x, y in reversed(omtrek)])
        else:
            B.doos("kalk", p.a+p.d, p.v, top-.04, p.b-p.d, p.d, top)
        for a, b, deel in zip(omtrek, omtrek[1:]+omtrek[:1], delen):
            dx, dy = b[0]-a[0], b[1]-a[1]
            st = geo.Stelsel((*b, 0), (-dy, dx, 0))
            if deel:
                wand(B, schil, deel, st, (dx*dx+dy*dy)**.5, z, top, p.d)
            else:
                B.vlak("kalk", [(*b, z), (*a, z), (*a, top), (*b, top)])

    m, r, a = "middenbouw", "middenrisaliet", "perronzijde"
    kamer("hal", [(p.l, p.d), (p.a+p.d, p.d), (p.a+p.d, p.v),
                  (p.b-p.d, p.v), (p.b-p.d, p.d), (p.toren, p.d),
                  (p.toren, p.hoek), (p.h, p.hoek), (p.h, p.achter), (p.l, p.achter)],
          [m, None, r, None, m, None, None, m, a, m], p.z, p.top)
    kamer("wachtkamer", [(p.wl, p.wv), (p.wr, p.wv), (p.wr, p.wa), (p.wl, p.wa)],
          ["linkervleugel", None, a, None], p.wz, p.wtop)


def licht(positie, richting, vermogen, maat):
    lamp = bpy.data.lights.new("Daglicht", "AREA")
    lamp.energy, lamp.size = vermogen, maat
    ob = bpy.data.objects.new(lamp.name, lamp)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = positie
    ob.rotation_euler = Vector(richting).to_track_quat("-Z", "Y").to_euler()


def bouw(scene, g, schil, buiten, opties, breed):
    t = time.time()
    p = Plan(g)
    B = geo.Bouwer()
    materialen.effen("kalk", (.71, .66, .55, 1))
    materialen.effen("tegel", (.33, .3, .26, 1))
    materialen.effen("matglas", (.87, .92, 1, 1), gloed=3)
    for naam, rgb in p.data["kleur"].items():
        if isinstance(rgb, list):
            materialen.effen(naam, (*rgb, 1), .29 if naam in ("ruit", "lijst", "eiken") else .55,
                             .75 if naam in ("brons", "messing") else 0)
    materialen.effen("opaal", (1, .77, .44, 1), gloed=4)
    dozen(B, schil, p)
    interieur_bogen.gewelf(B, p)
    interieur_bogen.arcaden(B, p)
    interieur_inrichting.loketten(B, p)
    interieur_inrichting.windvang(B, p)
    interieur_inrichting.wachtkamer(B, p)
    binnen = render.maak_objecten(B, {k: p.data[k]["betrouwbaarheid"] for k in B.delen},
                                  klei=opties.klei)
    licht((0, p.diep/2, p.top+.35), (0, 0, -1), 900, 6)
    for x in (p.a, p.b):
        licht((x, p.d+1, p.top-2), (-.25, 1, -.62), 950, 4)
        licht((x, p.achter-1, p.top-2), (0, -1, -.56), 560, 3)
    licht(((p.wl+p.wr)/2, p.wv+1, p.wtop-1), (0, 1, -1), 800, 4)
    print({k:len(v) for k,v in B.delen.items()})
    print(f"INTERIEUR {time.time()-t:.2f} s, hal y={p.v:.3f}..{p.achter:.3f}, vloer {p.z:.3f}")
    # Alleen voor de opnamen. De losse speklagen onder het dwarsdak
    # (zie #2) vallen in de hal. Het oorspronkelijke object blijft intact.
    selectie = geo.Bouwer()
    selectie.kies("opname")
    for mat, punten in schil.delen["middenrisaliet"]:
        if (mat in ("natuursteen", "hardsteen") and min(q.y for q in punten) >= 0
                and max(q.z for q in punten) < p.m["hoogte_goot_m"]):
            continue
        selectie.vlak(mat, punten)
    kopie = render.maak_objecten(selectie, {}, klei=opties.klei)["opname"]
    buiten["middenrisaliet"].hide_render = True
    for sp in p.standpunten():
        naam = sp["naam"]
        if opties.render and naam not in opties.render.split(","):
            continue
        render.camera(scene, sp, breed)
        render.render(scene, str(Path(opties.uit) / f"interieur_vergelijking_{naam}.png"))
    buiten["middenrisaliet"].hide_render = False
    bpy.data.objects.remove(kopie, do_unlink=True)
    if opties.blend:
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(opties.blend).resolve()))
