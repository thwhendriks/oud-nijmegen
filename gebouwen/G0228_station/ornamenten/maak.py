"""Herbouw één ornament of neem een bestaande reeks over. Zie README.md."""
import argparse
from pathlib import Path
import re
import shutil
import subprocess
import tomllib
from urllib.parse import urlencode, urlsplit

HIER = Path(__file__).resolve().parent
GEBOUW = HIER.parent
BLENDER = GEBOUW.parents[1] / "scripts/blender.sh"
VERSIES = ("main", "proef", "gelijk", "licht")
LICHT = ("bewolkt", "zon", "strijklicht", "regen", "avond")


def blender(script, *opties, bestand=None):
    cmd = [BLENDER, "-b", "--factory-startup", "--python-exit-code", "1"]
    if bestand:
        cmd.append(bestand)
    cmd += ["--python", script]
    if opties:
        cmd += ["--", *opties]
    subprocess.run(cmd, check=True, cwd=GEBOUW)


def bouw(kaart, map_, metal):
    stappen = kaart["opbouw"]
    hulp = GEBOUW / "hulp"
    model = hulp / stappen["model"]
    toets = hulp / stappen["toets"]
    scene = map_ / "modellen" / kaart["blend"]
    blender(model, "--uit", map_, "--stand", "", "--versies", ",".join(VERSIES), "--save")
    blender(toets, bestand=scene)
    blender(BLENDER.parent / "aanzichten.py", hulp / stappen["aanzichten"], map_ / "metingen", bestand=scene)
    blender(toets, "--inbouw")
    for reeks in stappen["reeks"]:
        blender(model, "--uit", map_, "--stand", ",".join(reeks["stand"]),
                "--licht", ",".join(reeks["licht"]), "--versies", ",".join(reeks["versies"]),
                "--maat", str(reeks["maat"]), "--samples", str(reeks["samples"]),
                *(["--metal"] if metal else []))
    if "omgeving" in stappen:
        blender(hulp / stappen["omgeving"], "--uit", map_, "--samples", "26",
                *(["--metaal"] if metal else []))


def verwacht(kaart):
    stappen = kaart["opbouw"]
    for reeks in stappen["reeks"]:
        for hoek in reeks["stand"]:
            for licht in reeks["licht"]:
                for versie in reeks["versies"]:
                    yield f"{hoek}-{licht}-{versie}.png"
    if "omgeving" in stappen:
        for licht in LICHT:
            for versie in ("main", "proef"):
                yield f"{stappen['naam_omgeving']}-{licht}-{versie}.png"


def importeer(kaart, bron, map_):
    """Houd modellen, opnamen en meetgegevens van één ronde bijeen."""
    for sub in ("beelden", "modellen", "metingen"):
        (map_ / sub).mkdir()
    for foto in verwacht(kaart):
        shutil.copyfile(bron / "beelden" / foto, map_ / "beelden" / foto)
    for bestand in (kaart["blend"], *(k + ".glb" for k in (*VERSIES, kaart["context"]))):
        shutil.copyfile(bron / "modellen" / bestand, map_ / "modellen" / bestand)
    for bestand in ("model.json", "aanzichten.json"):
        shutil.copyfile(bron / "metingen" / bestand, map_ / "metingen" / bestand)
    for pad in (bron / "metingen").glob("*.png"):
        shutil.copyfile(pad, map_ / "metingen" / pad.name)


def maak():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("id", help="Naam van de TOML-kaart zonder extensie")
    parser.add_argument("--uit", type=Path, default=GEBOUW / "cache/ornamenten")
    parser.add_argument("--metal", action="store_true", help="Cycles op de videokaart van de Mac")
    bron = parser.add_mutually_exclusive_group()
    bron.add_argument("--importeer", type=Path, help="Bestaande complete proef overnemen")
    bron.add_argument("--alleen-site", action="store_true", help="Gebruik de modellen, metingen en opnamen in --uit")
    parser.add_argument("--met-fotos", action="store_true", help="Lokale studie met archieffoto’s buiten de repository")
    parser.add_argument("--station", help="Basisadres van de gebouwde stationskijker, zonder parameters")
    args = parser.parse_args()
    if not re.fullmatch("[a-z][a-z0-9_]*", args.id):
        parser.error("Gebruik een korte naam met kleine letters, cijfers of _")
    uit = args.uit.resolve()
    map_ = uit / args.id
    if args.met_fotos and uit.is_relative_to(GEBOUW.parents[1]):
        parser.error("Kies voor archieffoto’s een lokale uitvoermap buiten de repository.")
    kaart = tomllib.loads((HIER / f"{args.id}.toml").read_text())
    if args.station:
        url = urlsplit(args.station)
        if url.scheme not in ("http", "https") or not url.netloc or url.query or url.fragment:
            parser.error("Geef het HTTP(S)-adres van de stationskijker zonder parameters.")
        kaart["kijker"] = args.station + "?" + urlencode({"plek": kaart["station"]["naam"]})
    if not args.alleen_site:
        if map_.exists() and any(map_.iterdir()):
            parser.error(f"{map_} is al in gebruik. Kies een nieuwe uitvoermap voor een herbouw.")
        map_.mkdir(parents=True, exist_ok=True)
        if args.importeer:
            importeer(kaart, args.importeer, map_)
        else:
            bouw(kaart, map_, args.metal)
        blender(HIER / "occlusie.py", map_ / "modellen", kaart["context"])
    from collectie import bundel
    bundel(uit, args.id, kaart, list(verwacht(kaart)), GEBOUW / "referenties" if args.met_fotos else None)
    print(f"Collectie gereed in {uit / 'index.html'}")


if __name__ == "__main__":
    maak()
