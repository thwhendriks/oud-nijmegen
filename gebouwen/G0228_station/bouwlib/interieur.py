"""Interieur G0228. De schil blijft apart, ook bij het exporteren."""
import time
import tomllib
from pathlib import Path
import bpy
from mathutils import Vector
from . import interieur_detail, interieur_gaanderij, interieur_gewelf
from . import geo, render, interieur_bogen, interieur_borden, interieur_inrichting, interieur_materialen, interieur_schilderingen, interieur_uitvoer
from . import plaatskaartenbureau, schaal
from .middenbouw_dak import Dak
from . import garderobe, dienstgang


class KijkerBouwer(geo.Bouwer):
    """Eenvoudiger profielen bij de bron, vóór de reductie voor de telefoon."""
    def __init__(self):
        super().__init__(detail=1)

    def staaf(self, mat, p, q, r, seg=4):
        super().staaf(mat, p, q, r, min(seg, 4 if r < .04 else 7))


def op_gevelpeil(wanden, vloer, factor):
    """Vensters en deuren in de lange wanden zitten vast aan de gevel: verandert de vloer, dan houden zij hun plaats.

    vloer: hoogte van de vloer. factor: die van de pleingevel (959-3205), want deze maten zijn met dezelfde schaal afgelezen. De perrongevel
    onder de kap heeft geen factor. Het deurblad (eerste getal van deur_m) staat op de vloer en houdt zijn hoogte. De tegels, steenbanden,
    consoles, pijlers en bogen horen bij de hal en gaan met de vloer mee."""
    peil = wanden["gevelpeil_m"]

    def schuif(v, f=factor):
        if isinstance(v, dict):
            return {k: schuif(q, f) for k, q in v.items()}
        if isinstance(v, list):
            return [schuif(q, f) for q in v]
        if v < 0:       # een verschil met een andere gevelmaat: die volgt de gevel al, en zou hier dubbel tellen
            raise ValueError(f"[wandpijlers] gevelmaten: {v} is geen hoogte boven de vloer")
        return round((v+peil)*f-vloer, 4)

    for naam in ("plein", "risaliet", "perron"):
        wand = wanden[naam]
        for sleutel in wanden["gevelmaten"]:
            if sleutel in wand:
                oud = wand[sleutel]
                wand[sleutel] = schuif(oud, 1 if naam == "perron" else factor)
                if sleutel == "deur_m" and naam != "perron":
                    wand[sleutel][0] = oud[0]
    klok = wanden["risaliet"]["klok"]
    klok["koppen_m"] = schuif(klok["koppen_m"])
    klok["driehoek_m"] = [[x, *schuif(z)] for x, *z in klok["driehoek_m"]]      # het eerste getal is een breedte


class Plan:
    def __init__(self, g):
        with Path(__file__).resolve().parents[1].joinpath("interieur.toml").open("rb") as f:
            self.data = tomllib.load(f)
        delen = {d["naam"]: d for d in g["bouwdeel"]}
        m = self.m = delen["middenbouw"]
        r = self.r = delen["middenrisaliet"]
        w = self.w = delen["linkerpaviljoen"]
        self.data["kelder_iii"] = w["keldertrap"]["kelder_iii"]
        self.luifel = delen["luifel"]
        self.t = t = delen["traptoren"]
        tabel = schaal.lees()
        # gevelvlak aan het plein, van het risaliet, en aan het perron; daarna de hallijnen erachter
        self.y0, self.y1 = m["y_voorgevel_m"], m["y_voorgevel_m"]+m["diepte_m"]
        self.gevel = self.y0-r["voorsprong_m"]
        self.d, self.achter = schaal.hal(self.data, tabel, self.y0)
        d, self.voorwand = self.d, tabel["hal"]["risalietwand_m"]
        vrij = self.data["hal"]["plafond_vrij_m"]
        self.kop = self.data["hal"]["kopwand_m"]
        self.l, self.h = m["x_links_m"]+self.kop, m["x_rechts_m"]-self.kop
        self.perron = delen["perronzijde"]
        self.a, self.b = r["x_links_m"], r["x_rechts_m"]
        self.v = self.gevel+self.voorwand
        self.z, self.top = m["hoogte_vloer_m"], m["hoogte_goot_m"] - vrij
        # De middelste strook ligt onder het dwarsdak van het risaliet en loopt hoger op (F33161).
        self.midtop = self.z + self.data["peilen"]["gewelf_m"]
        op_gevelpeil(self.data["wandpijlers"], self.z, tabel["blad"]["HUA 959-3205"]["hoogte"])
        schaal.kamers(self.data, tabel, self.z)
        if self.data["dienstgang"]["aan"]:
            # De ene vitrage van het pleinraam blijft bij kamers.kamers.
            gang, = (d for d in self.data["kamers"]["kamer"] if d["naam"] == "gang" and d["laag"] == "begane_grond")
            gang["in_plaats_van"] = "dienstgang"
            self.gangraam = dienstgang.venster(delen["rechtervleugel"], g["venstertype"], self.data["dienstgang"])
        zuil = self.data["zuilen"]
        midden = (self.a+self.b)/2
        self.assen = (midden-zuil["hart_x_m"]/2, midden+zuil["hart_x_m"]/2)
        achter = self.data["hal"]["wang_achter_m"]
        self.wangen = (self.assen[0]-achter, self.assen[1]+achter)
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
        self.wr = min(w["x_rechts_m"]-self.kop, self.wl+self.data["wachtkamer"]["breedte_m"])
        self.wv = w["y_voorgevel_m"]+self.data["wachtkamer"]["pleinwand_m"]
        self.wa = w["y_voorgevel_m"]+w["diepte_m"]-self.kop
        from . import wachtzaal
        self.zaalramen = wachtzaal.plan(self, delen["linkervleugel"], g["venstertype"])
        self.restaurantvensters = wachtzaal.plan(self, delen["linkervleugel"], g["venstertype"], (1, 2, 3))
        self.wz = w["hoogte_vloer_m"]
        self.wtop = self.wz+self.data["peilen"]["verdieping_gh_m"]-.34
        self.gaten = {}         # openingen per kamer en wand, zoals wand() ze in de gevel vindt
        if self.data["chef"]["aan"]:
            from . import chef
            chef.plan(self, delen["rechtervleugel"], g["venstertype"])

        from . import noorddienst
        noorddienst.plan(self)
        from . import telegraaf
        telegraaf.plan(self)
        from . import adjunct
        adjunct.plan(self)
        from . import conducteurs
        conducteurs.plan(self)
        from . import treinkasten
        treinkasten.plan(self)
        from . import werklieden
        werklieden.plan(self)

    def standpunten(self):
        for naam in ("F65731", "F65730", "ZN36252", "F65729"):
            c = self.data["camera"][naam]
            yield dict(naam=naam, positie_m=(self.h-c["wand_m"], c["diepte_m"], self.z+c["oog_m"]),
                       kijk_graden=(c["richting"], 0, c["rol"]), brandpunt_mm=c["lens_mm"],
                       verschuiving=c["verschuiving"], beeld_px=c["beeld_px"], vrij_m=c["vrij_m"],
                       hoogteschaal=c.get("hoogteschaal", 1))
        yield dict(naam="eindrender", positie_m=(self.h-1.6, self.d+3.05, self.z+1.68),
                   kijk_graden=(160, 0, 0), brandpunt_mm=16.5,
                   verschuiving=(.045, .153), beeld_px=(16, 9))
        yield dict(naam="F33162", positie_m=(self.wl+.5, self.wv+.35, self.wz+1.6),
                   kijk_graden=(35, 0, 0), brandpunt_mm=13.27,
                   verschuiving=(0, .09), beeld_px=(16, 9))

        # F33161: vanuit het zuidelijke zijveld schuin naar de voorwand, wijzerplaat links van de zuil
        yield dict(naam="F33161", positie_m=(self.assen[0]-.83, self.hart+1.39, self.z+1.72),
                   kijk_graden=(-79, 0, 0), brandpunt_mm=13.72, verschuiving=(0, .151), beeld_px=(16, 9))
        yield dict(naam="F65733", positie_m=(self.h-1.33, self.achter-1.64, self.kapiteel+1.45),
                   kijk_graden=(214, 20, 0), brandpunt_mm=22.5, beeld_px=(16, 9))
        yield dict(naam="wijzerplaat", positie_m=(.18, self.hart+.285, self.z+2.55),
                   kijk_graden=(-91, 42, 0), brandpunt_mm=26, beeld_px=(16, 9))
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
                                            self.y0-self.m["stoep_diepte_m"]+.33, self.z+1.57),
                   kijk_graden=(90, 0, 0), brandpunt_mm=20,
                   verschuiving=(0, .045), beeld_px=(16, 9))
        yield dict(naam="doorsnede", positie_m=(self.h+30, self.y1*.32, self.r["hoogte_leeuw_m"]*.48),
                   kijk_graden=(180, 0, 0), brandpunt_mm=40, schaal=self.r["hoogte_leeuw_m"]*2.08,
                   beeld_px=(16, 9))
        yield dict(naam="betrouwbaarheid", positie_m=((self.wl+self.h)/2+9, (self.y0+self.y1)/2-32, 37),
                   kijk_graden=(105.7, -45, 0), brandpunt_mm=40, schaal=(self.h-self.wl)*1.32,
                   beeld_px=(16, 9))


def wand(B, schil, deel, st, lengte, vloer, top, dikte, achter=None, nissen=None):
    """Binnenvlak met echte gaten. Projecteer de glaspolygonen op het binnenblad.

    u loopt naar rechts gezien vanuit de kamer, d positief de kamer in.
    Ook de diepte van de bestaande negge komt zo uit de gebouwde gevel.
    Met nissen (de lange wanden van de vestibule) krijgt elke opening de plaats en
    de schuine dagkanten van 959-3210; de negge loopt van daar naar het buitenglas.
    """
    gaten = []
    vlakken = schil.delen[deel] + schil.openingen.get(deel, [])
    grenzen = {0, lengte}
    if achter:
        # Boven de middelste drie perrondeuren ligt het glas in een eigen topgevel.
        vlakken = vlakken + schil.delen["middenrisaliet"]
        dikte += achter.r["achter"]["voorsprong_m"]
        a, b = [x-st.o.x for x in achter.assen]
        grenzen.update((a, b))

    def dek(u):
        return achter.midtop if achter and a < u < b else top

    for mat, punten in vlakken:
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
        if max(z for u, z in rand) > dek((links+rechts)/2):
            # Een opening die boven de wand uitsteekt krijgt geen binnenopening.
            continue
        # Sluit de negge tegen het binnenste glasblad. Houd het uitstekende
        # perronrisaliet vrij van de aanzet van de perronkap (959-3221).
        d = ds[0]+.003
        if achter:
            kap = min(k["y_m"][0] for k in achter.perron["kappen"])
            d = max(d, st.o.y-kap+.025)
        gaten.append((links, rechts, rand, d))
    if nissen:
        gaten = interieur_inrichting.openingen(gaten, vloer, "klok" in nissen)
        nissen.update(interieur_inrichting.nisdiepte(nissen, gaten, vloer))         # ook voor wandwerk(), dat dezelfde maten krijgt
        return interieur_inrichting.nissen(B, st, lengte, vloer, dek, gaten, nissen, grenzen)

    def vlak(u, v, laag, hoog):
        if hoog-laag > .0001:
            B.vlak("kalk", [st.p(u, laag), st.p(v, laag), st.p(v, hoog), st.p(u, hoog)])

    grenzen = sorted(grenzen | {u for gat in gaten for u in gat[:2]})
    for u, v in zip(grenzen, grenzen[1:]):
        z = vloer
        for l, r, rand, _ in sorted(gaten, key=lambda g: min(p[1] for p in g[2])):
            if l <= (u+v)/2 <= r:
                vlak(u, v, z, min(p[1] for p in rand))
                z = max(p[1] for p in rand)
        vlak(u, v, z, dek((u+v)/2))
    for l, r, rand, d in gaten:
        kruin = max(z for u, z in rand)
        voet = min(z for u, z in rand)
        for p, q in zip(rand, rand[1:]+rand[:1]):
            if p[1] == q[1] == voet and voet <= vloer+.001:
                # De hardstenen dorpel vangt het peilverschil met het perron op.
                B.vlak("voet", [st.p(p[0], vloer), st.p(q[0], vloer), st.p(*q, d), st.p(*p, d)])
            else:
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
        B.vlak(glas, [st.p(*p, d) for p in rand])
    print(f"{deel}: {len(gaten)} openingen bij {tuple(round(v, 2) for v in st.o)}")
    return gaten


def dozen(B, schil, p):
    from . import muurkasten
    muurkasten.kamer(B, p)

    def kamer(naam, omtrek, delen, z, top):
        B.kies("tegels" if naam == "hal" else naam)
        # Aan het perron ligt het wandvlak van 959-3210 iets dieper dan de omtrek; de vloer loopt tot dat vlak.
        perron = p.achter-p.data["wandpijlers"]["perron"]["vlak_m"]
        if naam == "wachtkamer":          # deel voor deel: elk vloerdeel heeft een iets andere tint
            (links, voor), (rechts, achter) = omtrek[0], omtrek[2]
            from . import spiltrap
            breed = p.data["wachtkamer"]["vloerdeel_m"]
            for i in range(int((rechts-links)/breed)+1):
                x0, x1 = links+i*breed, min(rechts, links+(i+1)*breed)
                if x1-x0 > .001:
                    spiltrap.plank(B,p,f"planken_{(i*7+i//3) % 3}",x0,x1,voor,achter,z+.001)
            if p.data["kelder_iii"]["aan"]:
                from . import kelder_iii
                kelder_iii.kamer(B, p)
        else:
            B.vlak("tegel", [(x, perron if y == p.achter else y, z+.001) for x, y in omtrek])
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
                dikte = p.b-p.wangen[1] if deel == r and dx == 0 else p.kop if dx == 0 or naam == "wachtkamer" else p.voorwand if deel == r else p.y1-p.achter if deel == a else p.d-p.y0
                if naam == "hal" and deel == m and dx == 0:
                    interieur_inrichting.kopwand(B, p, st, hoog)
                    continue
                achter = p if naam == "hal" and deel == "perronzijde" else None
                nissen = None
                if naam == "hal" and dy == 0:
                    # De lange wanden: het wandvlak van 959-3210, met wandpijlers en nissen. Het risaliet heeft eigen openingen.
                    nissen = p.data["wandpijlers"]
                    zijde = "perron" if achter else "risaliet" if deel == r else "plein"
                    nissen = {**nissen, **nissen[zijde], **interieur_inrichting.gevelmaten(p, zijde)}
                    st = geo.Stelsel(st.p(0, 0, nissen["vlak_m"]), st.n)
                    if not achter:
                        # De pleindeuren horen bij de gevel: het vlak van de lichten daar, en het einde van de stenen drempel.
                        q = p.m["onder_luifel"]
                        nissen["lichtvlak_y_m"] = p.gevel+p.r["dagkant_m"][-1][1] if deel == r else p.y0+q["dagkant_m"]["deur"][-1][1]
                        nissen["drempel_m"] = nissen["lichtvlak_y_m"]+q["deurkozijn"]["diepte_m"][-1]-st.o.y
                    dikte += nissen["vlak_m"]
                gaten = wand(B, schil, deel, st, lengte, z, hoog, dikte, achter, nissen)
                p.gaten[naam, k] = gaten
                interieur_inrichting.wandwerk(B, p, st, lengte, gaten, naam, nissen)
                B.kies(naam)
            elif naam != "wachtkamer":    # perronwand en noordwand: zie interieur_inrichting.wachtkamer
                B.vlak("kalk", [(*b, z), (*a, z), (*a, hoog), (*b, hoog)])

    from . import buffetkamer
    buffetkamer.kamer(B, p, schil)
    from . import uitgifte
    uitgifte.kamer(B, p)
    from . import woningportaal
    woningportaal.kamer(B, p, schil)
    from . import bovenkeuken
    bovenkeuken.kamer(B, p, schil)
    from . import keukenkasten
    keukenkasten.kamer(B, p)
    from . import provisie
    provisie.kamer(B, p)
    from . import wachtzaal
    wachtzaal.kamer(B, p, schil)
    from . import damessalon
    damessalon.kamer(B, p, schil)
    from . import restauratiezaal
    restauratiezaal.kamer(B, p, schil)

    m, r, a = "middenbouw", "middenrisaliet", "perronzijde"
    zuid, noord = p.wangen
    if p.data["chef"]["aan"]:
        from . import chef
        chef.kamer(B, p, schil)
    kamer("hal", [(p.l, p.d), (zuid, p.d), (zuid, p.v),
                  (noord, p.v), (noord, p.d), (p.h, p.d),
                  (p.h, p.achter), (p.l, p.achter)],
          [m, r, r, r, m, m, a, m], p.z, p.top)
    kamer("wachtkamer", [(p.wl, p.wv), (p.wr, p.wv), (p.wr, p.wa), (p.wl, p.wa)],
          ["linkerpaviljoen", None, None, "linkerpaviljoen"], p.wz, p.wz+p.data["wachtkamer"]["hoogte_m"])
    from . import noorddienst
    noorddienst.kamer(B, p)
    from . import telegraaf
    telegraaf.kamer(B, p)
    from . import adjunct
    adjunct.kamer(B, p)
    from . import conducteurs
    conducteurs.kamer(B, p)
    from . import treinkasten
    treinkasten.kamer(B, p)
    from . import werklieden
    werklieden.kamer(B, p)
    garderobe.kamer(B, p)
    dienstgang.kamer(B, p)


def licht(positie, richting, vermogen, maat, kleur=(1, .937, .83)):
    lamp = bpy.data.lights.new("Daglicht", "AREA")
    lamp.energy, lamp.size, lamp.color = vermogen, maat, kleur
    ob = bpy.data.objects.new(lamp.name, lamp)
    bpy.context.scene.collection.objects.link(ob)
    ob.location = positie
    ob.rotation_euler = Vector(richting).to_track_quat("-Z", "Y").to_euler()
    return ob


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
    # Daglicht in de ruiten van de dichte pleindeuren. De three.js-kijker heeft echt doorzichtig glas en slaat dit over.
    B.delen["betimmering"].extend(B.vormen.pop("daglicht", []))
    interieur_gewelf.gewelf(B, p)
    interieur_bogen.arcaden(B, p)
    interieur_gaanderij.gaanderijen(B, p)
    interieur_inrichting.loketten(B, p)
    interieur_inrichting.losse_inrichting(B, p)
    interieur_borden.borden(B, p)
    interieur_schilderingen.schilderingen(B, p)
    interieur_inrichting.windvang(B, p)
    interieur_inrichting.wachtkamer(B, p)
    if opties.web:
        # Bij het inklappen van de duizenden glasroeden verdwenen de dunne,
        # lange tegelstroken in de muur. Geef het glazuur een eigen atlas.
        vlakken = B.delen["betimmering"]
        B.delen["lambrisering"] = [v for v in vlakken if v[0] == "ruitjes"]
        B.delen["betimmering"] = [v for v in vlakken if v[0] != "ruitjes"]
    onder_dak(B, p)
    controleer(B, p)
    from . import herenkapsalon
    herenkapsalon.kamer(B, p, geveldetail=schil.detail)
    from . import pleinkamer
    pleinkamer.kamer(B, p)
    binnen = render.maak_objecten(B, {k: p.data[k]["betrouwbaarheid"] for k in B.delen},
                                  klei=opties.klei)
    interieur_detail.werk_af(binnen, B)
    interieur_detail.beeldhouwwerk(binnen, p, opties.klei, opties.web)
    interieur_gaanderij.afdrukken(binnen, p, opties.klei, opties.web)
    if not opties.web:
        plaatskaartenbureau.snijwerk(binnen, p, opties.klei)
    bpy.context.view_layer.update()
    ornamenten = geo.Bouwer().kies("reliëf")
    for naam, ob in binnen.items():
        if naam not in B.delen:
            ornamenten.vlak("snijwerk", [ob.matrix_world @ Vector(v) for v in ob.bound_box])
    controleer(ornamenten, p)
    # Echte ramen in de kijker: de hal krijgt haar licht van zon en hemel door het glas, niet van hulplampen.
    fotoreeks = getattr(opties, "fotos", None)
    echt = bool(fotoreeks or (getattr(opties, "web", False) and g.get("web", {}).get("ramen_doorzichtig")))
    if not echt:
        koel = (.775, .876, 1)
        licht((0, p.hart, p.top+.35), (0, 0, -1), 435, 7, koel)
        # Weerkaatst raamlicht op de onderste vlakken van de kalkgewelven.
        for x in (p.l, p.h):
            licht((x*.74, p.hart, p.kapiteel+1.1), (-x*.04, 0, 1), 181, 5, (1, .906, .789))
        for x in p.assen:
            licht((x+2.36, p.d+.75, p.top-2.58), (-.46, 1, -.61), 685, 3.8)
            licht((x-2.4, p.achter-.62, p.top-2.29), (.23, -1, -.4), 510, 4.1, koel)
            h = p.kapiteel+(p.na-p.voor)/2-.23-9.83*p.straal
            licht((x, p.hart, h), (0, 0, -1), 47, .54, (1, .624, .309))
        licht((0, p.voor+.68, p.kapiteel-.48), (.15, 1, -.41), 403, 5, (.975, .897, .79))
        licht((p.h-1, p.hart, p.kapiteel+1), (-1, -.21, -.47), 385, 4, koel)
        for x in p.r["raamassen_m"]:
            licht((x, p.v+.64, p.r["raam_dorpel_m"]+1.35), (.38, 1, -.67), 145, 2.45)
        licht((0, p.v+.5, p.r["klok_hoogte_m"]), (.1, 1, -.55), 70, 1.7)   # licht door de wijzerplaat
        # Daglicht door de buitendeuren in het tochtportaal: op F65729 en F33161 is het achter het glas lichter dan ervoor.
        midden = sum(p.assen)/2
        for x in (-3.4, 0, 3.4):
            lamp = licht((midden+x, p.v+1.3, p.z+2.88), (0, 0, -1), 110, 1.4, koel)
            lamp.visible_transmission = lamp.visible_glossy = False
        licht(((p.wl+p.wr)/2, p.wv+1, p.wtop-1.6), (0, 1, -.36), 348, 3, koel)
        licht((p.wl+1.04, p.wv+1.23, p.wz+2.55), (1, .84, -.04), 250, 3)
        licht(((p.wl+p.wr)/2, p.wa-.49, p.wz+2.8), (0, -1, -.22), 310, 5, koel)
        licht((-2, p.y0-p.m["stoep_diepte_m"]-1, p.z+2.7), (.75, 1, -.4), 340, 3)
    print(f"INTERIEUR {time.time()-t:.2f} s, hal y={p.v:.3f}..{p.achter:.3f}, vloer {p.z:.3f}")
    if fotoreeks:
        # de fotoreeks (bouwlib/fotos.py): buiten met donker glas, daarna binnen met daglicht door de ruiten
        from . import fotos, uitvoer

        def voor_binnen():
            interieur_uitvoer.proefdruk(binnen)
            uitvoer.maak_ramen_doorlatend()
        fotos.maak(scene, g, opties, voor_binnen)
        return
    if getattr(opties, "web", False):
        # het interieur voor de kijker: materiaal en licht gebakken (zie uitvoer.bak_interieur_web)
        from . import uitvoer
        interieur_uitvoer.proefdruk(binnen)
        if echt:
            uitvoer.maak_ramen_doorlatend()
        web = dict(g["web"])
        web["inklap_interieur"] = p.data["web"]["inklap"]
        pad = str(Path(opties.uit) / "interieur_web.glb")
        with interieur_uitvoer.tegenvlak(B, p):
            uitvoer.bak_interieur_web(scene, binnen, dict(g, web=web), pad,
                                      samples=opties.baksamples, schaal=opties.bakschaal, buiten=buiten)
        return
    interieur_uitvoer.beelden(scene, p, B, schil, binnen, buiten, opties, breed)
    if opties.blend:
        bpy.ops.wm.save_as_mainfile(filepath=str(Path(opties.blend).resolve()))


def dakvlakken(p):
    """De dakvlakken om de middenstrook: (functie, begin, eind) in |x| en in y, als hellingen per zijde.

    dwars(|x|) is het dwarsdak van het risaliet met de knik bij de dakvoet. hoofd geeft per zijde (1 plein, -1 perron)
    het steile vlak van de kap boven de holle dakvoet, als (hoogte op het gevelvlak, helling)."""
    r = p.r
    zg, half, (xk, zk), nok = r["dwarsdak_goot_m"], r["dwarsdak_half_m"], r["dwarsdak_knik_m"], r["hoogte_dwarsnok_m"]
    steil, flauw = (nok-zk)/xk, (zk-zg)/(half-xk)
    voor, achter = Dak(p.m, r).steil()
    return dict(steil=(nok, steil), flauw=(zg+half*flauw, flauw), hoofd={1: voor, -1: achter},
                dwars=lambda x: max(nok-abs(x)*steil, zg+(half-abs(x))*flauw), knik=xk)


def onder_dak(B, p, marge=.12):
    """Snijd het hoge gewelf af waar het door de kap zou steken, en sluit het met een schuin vlak onder het dak.

    Bij de voorgevel en bij het perron begint het hoofddak nog laag. Daar ligt de zijkant van de middenstrook
    onder de dakvoet van het dwarsdak (959-3209, goot op 13,95 m), lager dan de kruin van het gewelf.

    Alleen in de middenstrook. In de zijbeuken past alles onder het echte dak: dat heeft een holle voet en ligt aan de rand hoger dan het
    doorgetrokken steile vlak waarlangs hier gesneden wordt (#288)."""
    d = dakvlakken(p)
    midden, half = (p.a+p.b)/2, (p.y0+p.y1)/2
    (z1, h1), (z2, h2) = d["steil"], d["flauw"]
    strook = p.assen[1]-midden+.02      # tot de scheibogen
    dak = Dak(p.m, p.r)
    for zijde in (-1, 1):
        for y0, dy, eind in ((p.y0, 1, p.v), (p.y1, -1, p.achter)):
            zm, hm = d["hoofd"][dy]
            # Normaal naar buiten van het stuk boven het dak: naar beneden, dus de dakvlakken omgekeerd.
            boven = [((midden, 0, z1-marge), (-zijde*h1, 0, -1)), ((midden, 0, z2-marge), (-zijde*h2, 0, -1)),
                     ((0, y0, zm-marge), (0, dy*hm, -1)), ((midden, 0, 0), (-zijde, 0, 0)), ((0, half, 0), (0, dy, 0))]
            # Naast de middenstrook alleen de muur boven de zuilen, en pas boven de laagste plek van het echte dak: het plafond ligt daaronder.
            laag = min(dak.hoogte(midden+zijde*strook, y) for y in (p.d, p.achter))-.05
            grens = (midden+zijde*strook, 0, 0)
            weg = [boven+[(grens, (zijde, 0, 0))],
                   boven+[(grens, (-zijde, 0, 0)), ((midden+zijde*(p.b-midden), 0, 0), (zijde, 0, 0)), ((0, 0, laag), (0, 0, -1))]]
            geknipt = 0
            for naam, vlakken in B.delen.items():
                uit = []
                for v in vlakken:
                    stukken = [v]
                    for volume in weg if max(q.z for q in v[1]) > d["dwars"](half)-marge else ():
                        if raakt(v, volume):
                            stukken = [r for q in stukken for r in buiten_volume(q, volume)]
                            geknipt += 1
                    uit += stukken
                vlakken[:] = uit
            # De muur boven de zuilen is iets breder dan het risaliet. Waar hij boven het hoofddak uitkomt
            # houdt hij op achter de zijwand van het dwarsdak.
            muur = p.b-midden
            naast = [((midden+zijde*(muur-.02), 0, 0), (-zijde, 0, 0)), ((midden+zijde*(muur+.1), 0, 0), (zijde, 0, 0)),
                     ((0, y0, zm-marge), (0, dy*hm, -1)), ((0, 0, p.m["hoogte_goot_m"]), (0, 0, -1)), ((0, half, 0), (0, dy, 0))]
            for vlakken in B.delen.values():
                vlakken[:] = [q for v in vlakken for q in (buiten_volume(v, naast) if max(c.z for c in v[1]) > p.m["hoogte_goot_m"]
                                                           and raakt(v, naast) else [v])]
            if not geknipt:
                continue
            B.kies("gewelf")
            # De nis van het risaliet is smaller dan de middenstrook, die tot de scheibogen loopt.
            top, xs = p.midtop, (0, d["knik"], p.b-p.kop-midden, strook)
            def z(x, y):
                return d["dwars"](x)-marge, zm+(y-y0)*dy*hm-marge
            diep = y0+dy*(top+marge-zm)/hm
            for a, b in zip(xs, xs[1:]):
                rand = p.d if dy > 0 and a == xs[2] else eind
                i0 = B.merk()
                B.vlak("gewelfkalk", [(midden+zijde*x, y, z(x, y)[0]) for x, y in ((a, rand), (b, rand), (b, diep), (a, diep))][::zijde*dy])
                B.knip(i0, (0, y0, zm-marge), (0, dy*hm, -1))
                B.knip(i0, (0, 0, top), (0, 0, 1))
            # het stuk langs het hoofddak, zover dat boven het dwarsdak ligt
            i0 = B.merk()
            B.vlak("gewelfkalk", [(midden+zijde*x, y, z(x, y)[1]) for x, y in ((0, y0), (xs[-1], y0), (xs[-1], diep), (0, diep))][::zijde*dy])
            for punt, normaal in boven[:2]:
                B.knip(i0, punt, normaal)


def raakt(vlak, volume):
    """Ligt een deel van het vlak binnen het convexe volume?"""
    b = geo.Bouwer().kies("proef")
    b.v.append((vlak[0], list(vlak[1])))
    for punt, normaal in volume:
        b.knip(0, punt, normaal)
    return any(max((q-r).length for q in pts for r in pts) > .0005 for _, pts in b.v)


def buiten_volume(vlak, volume):
    """De stukken van het vlak die buiten het convexe volume liggen."""
    b = geo.Bouwer().kies("proef")
    for k, (punt, normaal) in enumerate(volume):
        j0 = b.merk()
        b.v.append((vlak[0], list(vlak[1])))
        b.knip(j0, punt, -Vector(normaal))
        for punt2, normaal2 in volume[:k]:
            b.knip(j0, punt2, normaal2)
    return b.v


def controleer(B, p):
    """Toets ook de verspringende voorgevel, schuine dakschilden en toren."""
    dwarsdak = dakvlakken(p)["dwars"]
    m, w = p.m, p.w
    t = p.t
    hoofddak = Dak(m, p.r)
    for naam, vlakken in B.delen.items():
        if naam == "provisie":
            from . import provisie
            provisie.controleer(p, vlakken)
            continue
        if naam == "keukenkasten":
            from . import keukenkasten
            keukenkasten.controleer(p, vlakken)
            continue
        if naam == "bovenkeuken":
            from . import bovenkeuken
            bovenkeuken.controleer(p, vlakken)
            continue
        if naam == "woningportaal":
            from . import woningportaal
            woningportaal.controleer(p, vlakken)
            continue
        if naam == "chef":
            from . import chef
            chef.controleer(p, vlakken)
            continue
        for mat, punten in vlakken:
            for x, y, z in punten:
                if naam == "dienstgang":
                    binnen = dienstgang.binnen(p, x, y, z)
                elif naam == "garderobe":
                    binnen = garderobe.binnen(p, x, y, z)
                elif naam == "buffetkamer":
                    from . import buffetkamer
                    binnen = buffetkamer.binnen(p, x, y, z)
                elif naam == "uitgifte":
                    from . import uitgifte
                    binnen = uitgifte.binnen(p, x, y, z)
                elif naam == "wachtzaal":
                    from . import wachtzaal
                    binnen = wachtzaal.binnen(p, x, y, z)
                elif naam == "damessalon":
                    from . import damessalon
                    binnen = damessalon.binnen(p, x, y, z)
                elif naam == "restauratiezaal":
                    from . import restauratiezaal
                    binnen = restauratiezaal.binnen(p, x, y, z)
                elif x < m["x_links_m"]:
                    binnen = (w["x_links_m"] < x < w["x_rechts_m"]
                              and w["y_voorgevel_m"] < y < w["y_voorgevel_m"]+w["diepte_m"]
                              and (0 < z < w["hoogte_goot_m"] or
                                   (naam == "kelder_iii" and -2.72 < z <= 0)))
                    if naam == "kelder_iii" and not binnen:
                        # B3-08. Voeten onder het buffet en de binnenrand van de meetstand.
                        binnen = (-2.71 <= z <= p.z-.079 and
                                  ((-45.20 < x < -44.05 and 8.0 < y < 12.40) or
                                   (-47.61 < x < -46.40 and 4.0 < y < 6.60)))
                    if naam == "kelder_iii" and not binnen and p.data["kelder_iii"]["spiltrap"]["aan"]:
                        binnen = -47.61 < x <= -46.69 and 4.45 < y < 6.28 and -2.71 <= z < 1.75
                else:
                    voor = p.gevel if p.a < x < p.b else p.y0
                    dak = hoofddak.hoogte(x, y)
                    if p.a-.01 <= x <= p.b+.01:
                        # onder het dwarsdak van het risaliet: doorlopend tot de topgevel aan het perron
                        dak = max(dak, dwarsdak(x-(p.a+p.b)/2))
                    achter = p.r["achter"]
                    uit = achter["voorsprong_m"] if (achter["x_links_m"] < x < achter["x_rechts_m"]
                          and z >= p.perron["wand_hoogte_m"]) else 0
                    binnen = (m["x_links_m"] < x < m["x_rechts_m"] and voor < y < p.y1+uit
                              and 0 < z < max(dak, m["hoogte_goot_m"])
                              and (z < t["dakrand_m"] or (x-t["x_m"])**2+(y-t["y_m"])**2 > t["straal_m"]**2))
                if not binnen:
                    if naam == "muurkasten":
                        from . import muurkasten
                        if muurkasten.binnen(p, x, y, z):
                            continue
                    if naam == "perrongang":
                        from . import noorddienst
                        if noorddienst.binnen(p, x, y, z):
                            continue
                    if naam == "telegraaf":
                        from . import telegraaf
                        if telegraaf.binnen(p, x, y, z):
                            continue
                    if naam == "adjunct":
                        from . import adjunct
                        if adjunct.binnen(p, x, y, z):
                            continue
                    if naam == "conducteurs":
                        from . import conducteurs
                        if conducteurs.binnen(p, x, y, z):
                            continue
                    if naam == "treinkasten":
                        from . import treinkasten
                        if treinkasten.binnen(p, x, y, z):
                            continue
                    if naam == "werklieden":
                        from . import werklieden
                        if werklieden.binnen(p, x, y, z):
                            continue
                    raise ValueError(f"Buiten de schil: {naam} {mat} {x:.3f}, {y:.3f}, {z:.3f}")
    print(f"Pasproef: {sum(len(v) for v in B.delen.values())} vlakken binnen de schil. "
          f"Achterste zuilen y={p.na:.3f}, loketfront y={p.front:.3f}")
