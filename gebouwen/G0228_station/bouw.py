"""Bouwt het station uit gebouw.toml en maakt de renders en modellen in voorbeeld/.

Gebruik:
    scripts/blender.sh --background --python gebouwen/G0228_station/bouw.py
    scripts/blender.sh --background --python gebouwen/G0228_station/bouw.py -- --render GN8177 --kwaliteit werk

Zonder opties: alles (vergelijkingen, betrouwbaarheid, eindrender, GLB, webmodel).
Opties na "--":
    --interieur            bouw ook het interieur en maak de interieurbeelden
    --render NAAM[,NAAM]   alleen deze standpunten ("geen" = niets renderen)
    --kwaliteit werk|eind  960 px / 32 samples of 1920 px / 128 samples
    --detail 0|1|2         0 = alleen volumes, 1 = gevelindeling, 2 = alles
    --klei                 alles in één grijs materiaal
    --betrouwbaarheid      render de betrouwbaarheidskaart (groen A, geel B, rood C)
    --uit MAP              schrijf renders naar deze map in plaats van voorbeeld/
    --glb                  schrijf station.glb
    --web                  bak en schrijf station_web.glb
    --fotos [NAAM,NAAM]    render de fotoreeks ([[foto]] in gebouw.toml): echte lens, scherptediepte
    --blend PAD            bewaar de scène als .blend (niet in git)
    --three                buitenkant en hal samen voor de three.js-kijker (three/uit/, zie three/LOGBOEK_THREE.md)
    --three-planten        de bomen, struiken en grassprieten van de renderscène voor die kijker, los van het bakken
"""
import argparse
import os
import sys
import time
import tomllib

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)


def lees_gebouw():
    """De afgelezen maten van gebouw.toml, omgerekend naar de gebouwde maten (schaal.toml, beslispunt 0.1.9)."""
    from bouwlib.schaal import schaal
    with open(os.path.join(HIER, "gebouw.toml"), "rb") as f:
        return schaal(tomllib.load(f))


def opties():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    p = argparse.ArgumentParser()
    p.add_argument("--interieur", action="store_true")
    p.add_argument("--render", default=None)
    p.add_argument("--kwaliteit", default="eind", choices=["werk", "eind"])
    p.add_argument("--detail", type=int, default=2)
    p.add_argument("--klei", action="store_true")
    p.add_argument("--betrouwbaarheid", action="store_true")
    p.add_argument("--uit", default=os.path.join(HIER, "voorbeeld"))
    p.add_argument("--glb", action="store_true")
    p.add_argument("--web", action="store_true")
    p.add_argument("--blend", default=None)
    p.add_argument("--breedte", type=int, default=None)
    p.add_argument("--samples", type=int, default=None)
    p.add_argument("--baksamples", type=int, default=None)
    p.add_argument("--bakschaal", type=float, default=1.0)
    p.add_argument("--fotos", nargs="?", const="alle", default=None)
    p.add_argument("--three", action="store_true")
    p.add_argument("--three-planten", action="store_true")
    a = p.parse_args(argv)
    a.alles = not argv
    return a


def main():
    g = lees_gebouw()
    delen = g.get("bouwdeel", [])
    print(f"{g['id']} {g['naam']}: {len(delen)} bouwdelen, {len(g.get('open_vraag', []))} open vragen")
    if not delen:
        print("Vul eerst de bouwdelen in gebouw.toml in.")
        return
    try:
        import bpy  # noqa: F401  (alleen beschikbaar binnen Blender)
    except ImportError:
        sys.exit("Draai dit script met Blender: blender --background --python bouw.py")
    from bouwlib import geo, station, omgeving, materialen, render

    a = opties()
    if a.three_planten:
        from bouwlib import three_planten
        return three_planten.maak(g, a, HIER)
    if a.three:
        from bouwlib import three_uitvoer
        return three_uitvoer.maak(g, a, HIER)
    t0 = time.time()
    scene = render.leeg_scene()
    materialen.maak_alle(g.get("kleuren"), g.get("schil"), next(d for d in delen if d["naam"] == "luifel"),
                         vloer=next(d["hoogte_vloer_m"] for d in delen if d["naam"] == "middenbouw"))
    B = geo.Bouwer(detail=a.detail)
    station.bouw_station(B, g)
    omgeving.bouw_omgeving(B, g)
    betr = {d["naam"]: d["betrouwbaarheid"] for d in delen}
    objs = render.maak_objecten(B, betr, klei=a.klei)
    # echte leien, alleen in de renderscène: niet in de GLB, niet gebakken (bouwlib/leien.py)
    leien_obs = []
    if not a.klei and a.detail >= 2:
        from bouwlib import leien
        leien_obs = leien.maak(B, next(d for d in delen if d["naam"] == "luifel"))
    # bomen, struiken en gras als model, ook alleen in de renderscène; de GLB en het webmodel houden de lichte beplanting
    # (bouwlib/omgeving/bomen.py en gras.py)
    boom_obs, gras_obs = [], []
    if not a.klei and a.detail >= 2:
        from bouwlib.omgeving import bomen, gras
        boom_obs = bomen.maak(B, g)
        gras_obs = gras.maak([o for n, o in objs.items() if n != "beplanting"], g)

    def groen(modellen):
        """Wisselt tussen de modellen en de lichte beplanting."""
        if boom_obs:
            bomen.wissel(boom_obs, objs["beplanting"], modellen)
        if gras_obs:
            gras.wissel(gras_obs, modellen)

    groen(True)
    nvlak = sum(len(o.data.polygons) for o in objs.values())
    ndrie = sum(sum(len(p.vertices) - 2 for p in o.data.polygons) for o in objs.values())
    bouwtijd = time.time() - t0
    print(f"BOUW: {len(objs)} objecten, {nvlak} vlakken, {ndrie} driehoeken, {bouwtijd:.1f} s")

    werk = a.kwaliteit == "werk"
    breed = a.breedte or (960 if werk else 1920)
    samples = a.samples or (32 if werk else 128)
    render.cycles(scene, breed, breed * 9 // 16, samples)
    render.wereld(scene, g["licht"])
    os.makedirs(a.uit, exist_ok=True)
    sps = {s["naam"]: s for s in g.get("standpunt", [])}

    if a.interieur or a.fotos:
        from bouwlib import interieur
        if a.web:
            groen(False)
        return interieur.bouw(scene, g, B, objs, a, breed)

    if a.alles:
        namen = list(sps)
    elif a.render in (None, "geen"):
        namen = []
    else:
        namen = a.render.split(",")
    tijden = {}
    for naam in namen:
        sp = sps[naam]
        render.camera(scene, sp, breed)
        bestand = "eindrender.png" if naam == "eindrender" else f"vergelijking_{naam}.png"
        if not (a.betrouwbaarheid and not a.alles):
            tijden[bestand] = render.render(scene, os.path.join(a.uit, bestand))
            if naam == "eindrender" and not a.klei:
                nb = g.get("nabewerking", {})
                render.nabewerk(os.path.join(a.uit, bestand), nb.get("vignet", 0.25), nb.get("korrel", 0.012))

    if a.glb or a.alles:
        from bouwlib import uitvoer
        uitvoer.schrijf_glb(objs, os.path.join(a.uit, "station.glb"))
    if a.blend:
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.blend))
    if a.betrouwbaarheid or a.alles:
        if leien_obs:
            leien.verberg(leien_obs)
        groen(False)
        oud = render.kleur_betrouwbaarheid(objs)
        sp = sps[g.get("betrouwbaarheidskaart", {}).get("standpunt", "eindrender")]
        render.camera(scene, sp, breed)
        tijden["betrouwbaarheid.png"] = render.render(scene, os.path.join(a.uit, "betrouwbaarheid.png"))
        render.herstel_materialen(objs, oud)
        if leien_obs:
            leien.verberg(leien_obs, False)
        groen(True)
    if a.web or a.alles:
        # als laatste: het bakken duurt het langst
        from bouwlib import uitvoer
        # Klein beslag aan de luifel en de pui alleen in de opnamen en het volledige model.
        # Bouw deze groepen opnieuw, ook als in dezelfde aanroep een gewone GLB is gemaakt.
        # De lichte beplanting gaat daarbij op in de stoffering.
        licht = geo.Bouwer(detail=a.detail)
        licht.web = True
        station.bouw_station(licht, g)
        omgeving.bouw_omgeving(licht, g)
        lichte_delen = ("luifel", "middenbouw", "middenrisaliet", "traptoren", "linkervleugel", "rechtervleugel", "linkerpaviljoen", "rechterpaviljoen", "perronzijde",
                        "stoffering", "douanegebouw", "bestelgoederengebouw", "ketelhuis")
        licht.delen = {k: licht.delen[k] for k in lichte_delen if k in licht.delen}
        bomen_licht = objs.pop("beplanting", None)
        if bomen_licht:
            bomen_licht.hide_render = True
        for o in boom_obs + gras_obs:
            o.hide_render = True
        for naam in [*licht.delen, *(n for n, _, _ in licht.plaatsen)]:
            objs[naam].hide_render = True
        # losse stukken, zoals de spanten van de perronkap en de zuiltjes van de luifel: het webmodel bakt per object, dus daar zitten ze in het bouwdeel
        for naam in [n for n in objs if "." in n and n.split(".")[0] in lichte_delen]:
            objs.pop(naam).hide_render = True
        objs.update(render.maak_objecten(licht, betr, klei=a.klei))
        if leien_obs:
            leien.verberg(leien_obs)
        uitvoer.bak_en_schrijf_web(scene, objs, g, os.path.join(a.uit, "station_web.glb"), samples=a.baksamples, schaal=a.bakschaal)
    print(f"KLAAR: bouwtijd {bouwtijd:.1f} s, rendertijden {', '.join(f'{k} {v:.0f} s' for k, v in tijden.items())}, totaal {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
