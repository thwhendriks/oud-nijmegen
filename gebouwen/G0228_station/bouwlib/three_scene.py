"""Buitenkant en interieur samen in één scène, voor de three.js-kijker (map three/).

Dit volgt de opbouw van bouw.py en interieur.bouw tot het moment dat er objecten zijn, maar rendert
niets en bakt niets. De bouwmodules zelf blijven ongewijzigd: alles wat hier anders moet, gebeurt na
afloop op de objecten.
"""
import sys
import time

import bpy
from mathutils import Vector


HULP = {"geo", "staal"}          # tekenen voor een ander bestand: dat beslist


def _bouwer(voluit, detail):
    """Een Bouwer die de perronzijde per bestand voluit of licht bouwt. Licht is zoals in het webmodel (Bouwer.web, zie bouw.py):
    dezelfde maten, zonder klinknagels en beeldhouwwerk. De rest van het gebouw is altijd voluit. Alles gaat in één keer, zodat wat
    de bestanden voor later klaarzetten (B.na_objecten, met nummers van vlakken) bij dezelfde vlakken hoort. Staat er "*" in
    voluit, dan is alles voluit."""
    from . import geo, station
    if "*" in voluit:
        return geo.Bouwer(detail=detail)
    perronzijde = station.perronzijde.__code__

    class Bouwer(geo.Bouwer):
        @property
        def web(self):
            f, wie = sys._getframe(1), None
            while f is not None and f.f_code is not perronzijde:
                naam = f.f_globals["__name__"].split(".")[-1]
                if wie is None and naam not in HULP:
                    wie = naam
                f = f.f_back
            return f is not None and wie is not None and wie not in voluit

    b = Bouwer(detail=detail)
    b.rijk = False          # de lichte kijker zit aan zijn grens: beeldhouwwerk dat zich herhaalt gaat er in de eenvoudige uitvoering in
    return b


def bouw(g, detail=2, voluit=(), weglaten=(), met_kamers=False):
    """Geeft (scene, buiten, binnen, plan). buiten en binnen: naam -> object. voluit: zie _bouwer.
    met_kamers: zet eenvoudige kamers achter de ramen van vleugels en hoekgebouwen (kamers.py). weglaten: ruimten die straks
    niet meegaan (three/instellingen.toml, [weglaten]); een eenvoudige kamer neemt dan hun plaats in."""
    from . import geo, station, omgeving, materialen, render
    from . import interieur, interieur_gewelf, interieur_bogen, interieur_inrichting, interieur_materialen
    from . import interieur_borden, interieur_detail, interieur_gaanderij, interieur_schilderingen, interieur_uitvoer
    from . import uitvoer, plaatskaartenbureau, three_beelden, kamers

    t0 = time.time()
    scene = render.leeg_scene()
    luifel = next((d for d in g.get("bouwdeel", []) if d["naam"] == "luifel"), None)
    materialen.maak_alle(g.get("kleuren"), g.get("schil"), luifel, vloer=next(d["hoogte_vloer_m"] for d in g["bouwdeel"] if d["naam"] == "middenbouw"))
    station.bouw_station(geo.Bouwer(detail=detail), g)      # alleen voor de materialen: die maken de bestanden zelf, maar niet als ze licht zijn
    B = _bouwer(set(voluit), detail)
    station.bouw_station(B, g)
    omgeving.bouw_omgeving(B, g)
    betr = {d["naam"]: d["betrouwbaarheid"] for d in g["bouwdeel"]}
    buiten = render.maak_objecten(B, betr)

    # het interieur, zoals interieur.bouw het opbouwt (volle detaillering, niet de kijkerbouwer)
    p = interieur.Plan(g)
    Bi = geo.Bouwer()
    Bi.rijk = B.rijk                                    # alleen de volledige kijker krijgt al het beeldhouwwerk voluit
    interieur_materialen.maak(p)
    interieur.dozen(Bi, B, p)
    interieur_gewelf.gewelf(Bi, p)
    interieur_bogen.arcaden(Bi, p)
    interieur_gaanderij.gaanderijen(Bi, p)
    interieur_inrichting.loketten(Bi, p)
    interieur_borden.borden(Bi, p)
    interieur_schilderingen.schilderingen(Bi, p)
    interieur_inrichting.windvang(Bi, p)
    interieur_inrichting.wachtkamer(Bi, p)
    interieur.onder_dak(Bi, p)                          # het gewelf onder de lagere dakvoet van de middenbouw
    interieur.controleer(Bi, p)
    if met_kamers:
        kamers.kamers(Bi, B, p, weglaten)
    B.leeg()                                            # het binnenwerk was de laatste die de openingen in de gevels nog nodig had
    binnen = render.maak_objecten(Bi, {k: p.data[k]["betrouwbaarheid"] for k in Bi.delen})
    for naam, ob in binnen.items():
        interieur_detail.bekleed(ob.data, Bi.delen[naam])
        if naam in ("zuilen", "lampen", "bogen", "buffet", "gewelf", "betimmering", "loketten", "windvang", "gaanderij"):
            interieur_detail.polijst(ob.data)
    Bi.leeg()
    interieur_detail.beeldhouwwerk(binnen, p, False, False, B.rijk)
    interieur_gaanderij.afdrukken(binnen, p, False, False, B.rijk)      # hekken en kapitelen
    plaatskaartenbureau.snijwerk(binnen, p, False)      # wachtrijhekken en kuif: losse stukken die zich herhalen
    bpy.context.view_layer.update()
    three_beelden.bundel(binnen, "bord_*", "papier_hal", 4096, p.data["kleur"])
    three_beelden.bundel(binnen, "schildering_*", "schildering_hal", 2048, p.data["kleur"])
    if met_kamers:
        kamers.zolders(buiten, binnen, p)
    # het patroon van tegels en lood uit de UV-laag 'Verband' naar een eigen attribuut (zoals bij --web)
    interieur_uitvoer.proefdruk(binnen)
    # de hal krijgt haar licht door echt glas
    uitvoer.maak_ramen_doorlatend()
    print(f"THREE: scène gebouwd in {time.time() - t0:.0f} s: {len(buiten)} delen buiten, {len(binnen)} binnen", flush=True)
    return scene, buiten, binnen, p


def driehoeken(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


def telling(objs):
    """Per object en per materiaal: driehoeken en oppervlak (m2), rekening houdend met gedeelde gazen."""
    rij = []
    for naam, ob in objs.items():
        me = ob.data
        s = ob.matrix_world.to_scale()
        per = {}
        for p in me.polygons:
            m = me.materials[p.material_index].name if me.materials else "-"
            d = per.setdefault(m, [0, 0.0])
            d[0] += len(p.vertices) - 2
            d[1] += p.area * abs(s.x * s.y * s.z) ** (2 / 3)
        rij.append((naam, me.name, ob.get("betrouwbaarheid"), per))
    return rij
