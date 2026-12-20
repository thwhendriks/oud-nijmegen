"""Interieur G0228. De schil blijft apart, ook bij het exporteren."""
import time
import tomllib
from pathlib import Path
import bpy
from mathutils import Vector
from . import interieur_detail, interieur_gewelf
from . import geo, render, interieur_bogen, interieur_inrichting, interieur_materialen, interieur_uitvoer


class KijkerBouwer(geo.Bouwer):
    """Eenvoudiger profielen bij de bron, vóór de reductie voor de telefoon."""
    def __init__(self):
        super().__init__(detail=1)

    def staaf(self, mat, p, q, r, seg=4):
        super().staaf(mat, p, q, r, min(seg, 4 if r < .04 else 7))


class Plan:
    def __init__(self, g):
        with Path(__file__).resolve().parents[1].joinpath("interieur.toml").open("rb") as f:
            self.data = tomllib.load(f)
        delen = {d["naam"]: d for d in g["bouwdeel"]}
        m = self.m = delen["middenbouw"]
        r = self.r = delen["middenrisaliet"]
        w = self.w = delen["linkerpaviljoen"]
        self.luifel = delen["luifel"]
        self.t = t = delen["traptoren"]
        self.d = d = self.data["hal"]["wand_m"]
        vrij = self.data["hal"]["plafond_vrij_m"]
        self.kop = self.data["hal"]["kopwand_m"]
        self.l, self.h = m["x_links_m"]+self.kop, m["x_rechts_m"]-self.kop
        self.toren = t["x_m"] - t["straal_m"] - vrij
        self.hoek = t["y_m"] + t["straal_m"] + d
        self.a, self.b = r["x_links_m"], r["x_rechts_m"]
        self.v = d - r["voorsprong_m"]
        self.diep = m["diepte_m"]
        self.achter = self.diep - d
        self.z, self.top = m["hoogte_vloer_m"], m["hoogte_goot_m"] - vrij
        # De middelste strook ligt onder het dwarsdak van het risaliet en loopt hoger op (F33161).
        self.midtop = self.top + self.data["gewelf"]["rijzing_m"] + .12
        zuil = self.data["zuilen"]
        midden = (self.a+self.b)/2
        self.assen = (midden-zuil["hart_x_m"]/2, midden+zuil["hart_x_m"]/2)
        self.voor = d+zuil["eerste_rij_m"]
        self.na = self.voor+zuil["hart_y_m"]
        self.hart = (self.voor+self.na)/2
        gaanderij = self.data["gaanderij"]
        self.rijen = [d+gaanderij["voor_m"], self.voor, self.hart, self.na,
                      self.achter-gaanderij["achter_m"]]
        self.kapiteel = self.z+self.data["peilen"]["kapiteel_m"]
        self.straal = zuil["diameter_m"]/2
        self.front = self.achter-self.data["loketten"]["diepte_m"]
        self.wl = w["x_links_m"]+self.data["hal"]["kopwand_m"]
        self.wr = min(w["x_rechts_m"]-d, self.wl+self.data["wachtkamer"]["breedte_m"])
        self.wv = w["y_voorgevel_m"]+d
        self.wa = w["y_voorgevel_m"]+w["diepte_m"]-d
        self.wz = w["hoogte_vloer_m"]
        self.wtop = self.wz+self.data["peilen"]["verdieping_gh_m"]-.34

    def standpunten(self):
        for naam in ("F65731", "F65730"):
            dx, fy, oog, hoek, lens, sx, sy = self.data["camera"][naam]
            yield dict(naam=naam, positie_m=(self.h-dx, self.diep*fy, self.z+oog),
                       kijk_graden=(hoek, 0, 0), brandpunt_mm=lens,
                       verschuiving=(sx, sy), beeld_px=(16, 9))
        yield dict(naam="eindrender", positie_m=(self.h-1.42, self.diep*.274, self.z+1.68),
                   kijk_graden=(160, 0, 0), brandpunt_mm=13.9,
                   verschuiving=(.045, .153), beeld_px=(16, 9))
        yield dict(naam="F33162", positie_m=(self.wl+.5, self.wv+.35, self.wz+1.6),
                   kijk_graden=(35, 0, 0), brandpunt_mm=13.27,
                   verschuiving=(0, .09), beeld_px=(16, 9))

        # F33161: vanuit het zuidelijke zijveld schuin naar de voorwand, wijzerplaat links van de zuil
        yield dict(naam="F33161", positie_m=(self.assen[0]-1.98, self.hart+1.36, self.z+1.6),
                   kijk_graden=(-73, 0, 0), brandpunt_mm=12.65, verschuiving=(0, .185), beeld_px=(16, 9))
        yield dict(naam="F65733", positie_m=(self.h-1.42, self.d+1.23, self.kapiteel+1.45),
                   kijk_graden=(146, 23, 0), brandpunt_mm=20, beeld_px=(16, 9))
        yield dict(naam="wijzerplaat", positie_m=(.18, self.hart+.285, self.z+2.55),
                   kijk_graden=(-91, 46, 0), brandpunt_mm=26, beeld_px=(16, 9))
        yield dict(naam="kapiteel", positie_m=(self.assen[1]-1.6, self.voor+1.95, self.kapiteel-.845),
                   kijk_graden=(-57, 6, 0), brandpunt_mm=31, beeld_px=(16, 9),
                   scherptediepte_m=2.05, diafragma=5.6)
        lamp = self.kapiteel+(self.na-self.voor)/2-.23-8.55*self.straal
        yield dict(naam="hanglamp", positie_m=(self.assen[1]-1.6, self.hart+3.1, lamp+.25),
                   kijk_graden=(-68, 3.5, 0), brandpunt_mm=30, beeld_px=(16, 9),
                   scherptediepte_m=3.46, diafragma=6.3)
        yield dict(naam="venster", positie_m=(self.r["raamassen_m"][1]+1.5, self.v+4.18,
                                             self.r["raam_dorpel_m"]+.42),
                   kijk_graden=(-112, 14, 0), brandpunt_mm=20, beeld_px=(16, 9))
        yield dict(naam="ingang", positie_m=(self.r["raamassen_m"][1],
                                            -self.m["stoep_diepte_m"]+.33, self.z+1.57),
                   kijk_graden=(90, 0, 0), brandpunt_mm=20,
                   verschuiving=(0, .045), beeld_px=(16, 9))
        yield dict(naam="doorsnede", positie_m=(self.h+30, self.diep*.32, self.r["hoogte_leeuw_m"]*.48),
                   kijk_graden=(180, 0, 0), brandpunt_mm=40, schaal=self.r["hoogte_leeuw_m"]*2.08,
                   beeld_px=(16, 9))
        yield dict(naam="betrouwbaarheid", positie_m=((self.wl+self.h)/2+9, self.diep/2-32, 37),
                   kijk_graden=(105.7, -45, 0), brandpunt_mm=40, schaal=(self.h-self.wl)*1.32,
                   beeld_px=(16, 9))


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
        if rechts-links < .3:
            continue        # de naaf van het ronde venster is geen opening
        if max(z for u, z in rand) > top:
            # Een opening die boven de wand uitsteekt krijgt geen binnenopening.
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
        voet = min(z for u, z in rand)
        for p, q in zip(rand, rand[1:]+rand[:1]):
            B.vlak("kalk", [st.p(*p), st.p(*q), st.p(*q, d), st.p(*p, d)])
            if p[0] > q[0]:
                drie = [st.p(*q), st.p(*p)]
                for u, z in (p, q):
                    if z < kruin-.0001:
                        drie.append(st.p(u, kruin))
                if len(drie) > 2:
                    B.vlak("kalk", drie)
            elif p[0] < q[0]:
                # onderrand van een ronde opening: vul de hoeken tot de voet
                drie = [st.p(u, voet) for u, z in (p, q) if z > voet+.0001]+[st.p(*q), st.p(*p)]
                if len(drie) > 2:
                    B.vlak("kalk", drie)
        glas = "uurglas" if len(rand) > 20 else "matglas"
        B.vlak(glas, [st.p(*p, d+.005) for p in rand])
    print(f"{deel}: {len(gaten)} openingen bij {tuple(round(v, 2) for v in st.o)}")
    return gaten


def dozen(B, schil, p):
    def kamer(naam, omtrek, delen, z, top):
        B.kies("tegels" if naam == "hal" else naam)
        B.vlak("tegel" if naam == "hal" else "planken", [(x, y, z+.001) for x, y in omtrek])
        B.kies(naam)
        if naam == "wachtkamer":
            B.vlak("kalk", [(x, y, top) for x, y in reversed(omtrek)])
        for k, (a, b, deel) in enumerate(zip(omtrek, omtrek[1:]+omtrek[:1], delen)):
            dx, dy = b[0]-a[0], b[1]-a[1]
            st = geo.Stelsel((*b, 0), (-dy, dx, 0))
            # de nis van het risaliet (wangen en voorwand) loopt op tot onder het hoge middengewelf
            hoog = p.midtop if naam == "hal" and k in (1, 2, 3) else top
            if deel:
                lengte = (dx*dx+dy*dy)**.5
                gaten = wand(B, schil, deel, st, lengte, z, hoog, p.d)
                interieur_inrichting.wandwerk(B, p, st, lengte, gaten, naam)
                B.kies(naam)
            else:
                B.vlak("kalk", [(*b, z), (*a, z), (*a, hoog), (*b, hoog)])

    m, r, a = "middenbouw", "middenrisaliet", "perronzijde"
    kamer("hal", [(p.l, p.d), (p.a+p.kop, p.d), (p.a+p.kop, p.v),
                  (p.b-p.kop, p.v), (p.b-p.kop, p.d), (p.toren, p.d),
                  (p.toren, p.hoek), (p.h, p.hoek), (p.h, p.achter), (p.l, p.achter)],
          [m, None, r, None, m, None, None, m, a, m], p.z, p.top)
    kamer("wachtkamer", [(p.wl, p.wv), (p.wr, p.wv), (p.wr, p.wa), (p.wl, p.wa)],
          ["linkerpaviljoen", None, a, "linkerpaviljoen"], p.wz, p.wtop)


def licht(positie, richting, vermogen, maat, kleur=(1, .937, .83)):
    lamp = bpy.data.lights.new("Daglicht", "AREA")
    lamp.energy, lamp.size, lamp.color = vermogen, maat, kleur
    ob = bpy.data.objects.new(lamp.name, lamp)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = positie
    ob.rotation_euler = Vector(richting).to_track_quat("-Z", "Y").to_euler()


def bouw(scene, g, schil, buiten, opties, breed):
    t = time.time()
    p = Plan(g)
    B = KijkerBouwer() if opties.web else geo.Bouwer()
    interieur_materialen.maak(p)
    scene.view_settings.exposure = -.65
    if opties.kwaliteit == "eind":
        # Minstens 16 monsters om het fijne smeedwerk bij adaptief renderen te behouden.
        scene.cycles.adaptive_min_samples = 16
        scene.cycles.adaptive_threshold = .042
    dozen(B, schil, p)
    interieur_gewelf.gewelf(B, p)
    interieur_bogen.arcaden(B, p)
    interieur_inrichting.loketten(B, p)
    interieur_inrichting.windvang(B, p)
    interieur_inrichting.wachtkamer(B, p)
    controleer(B, p)
    binnen = render.maak_objecten(B, {k: p.data[k]["betrouwbaarheid"] for k in B.delen},
                                  klei=opties.klei)
    for naam, ob in binnen.items():
        interieur_detail.bekleed(ob.data, B.delen[naam])
        if naam in ("zuilen", "lampen", "bogen", "buffet", "gewelf", "betimmering", "loketten"):
            interieur_detail.polijst(ob.data)
    interieur_detail.beeldhouwwerk(binnen, p, opties.klei)
    koel = (.775, .876, 1)
    licht((0, p.diep/2, p.top+.35), (0, 0, -1), 435, 7, koel)
    for x in p.assen:
        licht((x+2.36, p.d+.75, p.top-2.58), (-.46, 1, -.61), 685, 3.8)
        licht((x-1.5, p.achter-.62, p.top-2.29), (.23, -1, -.4), 510, 4.1, koel)
        h = p.kapiteel+(p.na-p.voor)/2-.23-9.83*p.straal
        licht((x, p.hart, h), (0, 0, -1), 47, .54, (1, .624, .309))
    licht((0, p.voor+.68, p.kapiteel-.48), (.15, 1, -.41), 403, 5, (.975, .897, .79))
    licht((p.h-1, p.diep/2, p.kapiteel+1), (-1, -.21, -.47), 385, 4, koel)
    for x in p.r["raamassen_m"]:
        licht((x, p.v+.64, p.r["raam_dorpel_m"]+1.35), (.38, 1, -.67), 145, 2.45)
    licht((0, p.v+.5, p.r["klok_hoogte_m"]), (.1, 1, -.55), 70, 1.7)   # licht door de wijzerplaat
    licht(((p.wl+p.wr)/2, p.wv+1, p.wtop-1.6), (0, 1, -.36), 348, 3, koel)
    licht((p.wl+1.04, p.wv+1.23, p.wz+2.55), (1, .84, -.04), 250, 3)
    licht(((p.wl+p.wr)/2, p.wa-.49, p.wz+2.8), (0, -1, -.22), 310, 5, koel)
    licht((-2, -p.m["stoep_diepte_m"]-1, p.z+2.7), (.75, 1, -.4), 340, 3)
    print(f"INTERIEUR {time.time()-t:.2f} s, hal y={p.v:.3f}..{p.achter:.3f}, vloer {p.z:.3f}")
    if getattr(opties, "web", False):
        # het interieur voor de kijker: materiaal en licht gebakken (zie uitvoer.bak_interieur_web)
        from . import uitvoer
        interieur_uitvoer.proefdruk(binnen)
        web = dict(g["web"])
        web["inklap_interieur"] = p.data["web"]["inklap"]
        uitvoer.bak_interieur_web(scene, binnen, dict(g, web=web), str(Path(opties.uit) / "interieur_web.glb"),
                                  samples=opties.baksamples, schaal=opties.bakschaal)
        return
    interieur_uitvoer.beelden(scene, p, B, schil, binnen, buiten, opties, breed)
    if opties.blend:
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(opties.blend).resolve()))


def controleer(B, p):
    """Toets ook de verspringende voorgevel, schuine dakschilden en toren."""
    from math import tan, radians
    m, w = p.m, p.w
    t = p.t
    helling = tan(radians(m["dakhelling_graden"]))
    kop = tan(radians(m["dakhelling_zij_graden"]))
    for naam, vlakken in B.delen.items():
        for mat, punten in vlakken:
            for x, y, z in punten:
                if x < m["x_links_m"]:
                    binnen = (w["x_links_m"] < x < w["x_rechts_m"]
                              and w["y_voorgevel_m"] < y < w["y_voorgevel_m"]+w["diepte_m"]
                              and 0 < z < w["hoogte_goot_m"])
                else:
                    voor = -p.r["voorsprong_m"] if p.a < x < p.b else 0
                    dak = min(m["hoogte_nok_m"], m["hoogte_goot_m"]+
                              min(min(y, p.diep-y)*helling,
                                  min(x-m["x_links_m"], m["x_rechts_m"]-x)*kop))
                    if p.a-.01 <= x <= p.b+.01:
                        # onder het dwarsdak van het risaliet: zijschilden en het wolfeind aan de perronzijde
                        r = p.r
                        zr, nok = r["hoogte_lijst_m"], r["hoogte_top_m"]-.35
                        half = (p.b-p.a)/2+.2
                        dwars = zr+(half-abs(x-(p.a+p.b)/2))*(nok-zr)/half
                        ya = r["dak_diepte_m"]
                        yn = max(2.0, ya-5.0)
                        if y > yn:
                            dwars = min(dwars, zr+(ya-y)*(nok-zr)/(ya-yn))
                        dak = max(dak, dwars)
                    binnen = (m["x_links_m"] < x < m["x_rechts_m"] and voor < y < p.diep
                              and 0 < z < max(dak, m["hoogte_goot_m"])
                              and (x-t["x_m"])**2+(y-t["y_m"])**2 > t["straal_m"]**2)
                if not binnen:
                    raise ValueError(f"Buiten de schil: {naam} {mat} {x:.3f}, {y:.3f}, {z:.3f}")
    print(f"Pasproef: {sum(len(v) for v in B.delen.values())} vlakken binnen de schil. "
          f"Achterste zuilen y={p.na:.3f}, loketfront y={p.front:.3f}")
