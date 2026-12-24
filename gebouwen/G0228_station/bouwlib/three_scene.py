"""Buitenkant en interieur samen in één scène, voor de three.js-kijker (map three/).

Dit volgt de opbouw van bouw.py en interieur.bouw tot het moment dat er objecten zijn, maar rendert
niets en bakt niets. De bouwmodules zelf blijven ongewijzigd: alles wat hier anders moet, gebeurt na
afloop op de objecten.
"""
import time

import bpy
from mathutils import Vector


def bouw(g, detail=2):
    """Geeft (scene, buiten, binnen, plan). buiten en binnen: naam -> object."""
    from . import geo, station, omgeving, materialen, render
    from . import interieur, interieur_gewelf, interieur_bogen, interieur_inrichting, interieur_materialen
    from . import interieur_detail, interieur_uitvoer, uitvoer, plaatskaartenbureau

    t0 = time.time()
    scene = render.leeg_scene()
    luifel = next((d for d in g.get("bouwdeel", []) if d["naam"] == "luifel"), None)
    materialen.maak_alle(g.get("kleuren"), g.get("schil"), luifel)
    B = geo.Bouwer(detail=detail)
    station.bouw_station(B, g)
    lichte_perronzijde(B, g, detail)
    omgeving.bouw_omgeving(B, g)
    betr = {d["naam"]: d["betrouwbaarheid"] for d in g["bouwdeel"]}
    buiten = render.maak_objecten(B, betr)

    # het interieur, zoals interieur.bouw het opbouwt (volle detaillering, niet de kijkerbouwer)
    p = interieur.Plan(g)
    Bi = geo.Bouwer()
    interieur_materialen.maak(p)
    interieur.dozen(Bi, B, p)
    interieur_gewelf.gewelf(Bi, p)
    interieur_bogen.arcaden(Bi, p)
    interieur_inrichting.loketten(Bi, p)
    interieur_inrichting.windvang(Bi, p)
    interieur_inrichting.wachtkamer(Bi, p)
    interieur.onder_dak(Bi, p)                          # het gewelf onder de lagere dakvoet van de middenbouw
    interieur.controleer(Bi, p)
    binnen = render.maak_objecten(Bi, {k: p.data[k]["betrouwbaarheid"] for k in Bi.delen})
    for naam, ob in binnen.items():
        interieur_detail.bekleed(ob.data, Bi.delen[naam])
        if naam in ("zuilen", "lampen", "bogen", "buffet", "gewelf", "betimmering", "loketten", "windvang"):
            interieur_detail.polijst(ob.data)
    interieur_detail.beeldhouwwerk(binnen, p, False)
    plaatskaartenbureau.snijwerk(binnen, p, False)      # wachtrijhekken en kuif: losse stukken die zich herhalen
    bpy.context.view_layer.update()
    # het patroon van tegels en lood uit de UV-laag 'Verband' naar een eigen attribuut (zoals bij --web)
    interieur_uitvoer.proefdruk(binnen)
    # de hal krijgt haar licht door echt glas
    uitvoer.maak_ramen_doorlatend()
    print(f"THREE: scène gebouwd in {time.time() - t0:.0f} s: {len(buiten)} delen buiten, {len(binnen)} binnen", flush=True)
    return scene, buiten, binnen, p, B, Bi


def lichte_perronzijde(B, g, detail):
    """Vervangt de perronzijde door de lichte bouw van het webmodel (Bouwer.web, zie bouw.py): dezelfde maten, zonder klinknagels,
    losse stenen en beeldhouwwerk. Voluit telt ze ruim vier miljoen driehoeken; de lichte versie van de kijker mag er 0,65 miljoen."""
    from . import geo, station
    licht = geo.Bouwer(detail=detail)
    licht.web = True
    station.bouw_station(licht, g)
    B.delen["perronzijde"] = licht.delen["perronzijde"]
    B.plaatsen = [q for q in B.plaatsen if not q[0].startswith("perronzijde.")]
    nodig = {vorm for _, vorm, _ in B.plaatsen}
    B.vormen = {naam: vlakken for naam, vlakken in B.vormen.items() if naam in nodig}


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
