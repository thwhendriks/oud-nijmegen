"""Maakt gegevens.js voor de speler (web/film/speler.js): maten, kleuren, tijden, teksten, de plek van de fotograaf en de bronnen.

Gebruik:  python3 gegevens.py <map met slot_liggend.html en slot_staand.html> <uit>

De twee pagina's komen van maak.sh: de film zoals de browser hem opbouwt, met in data-slot wat er op het laatste beeld staat.
"""
import html
import json
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
LICENTIE = {"CC BY-SA 4.0": "licenses/by-sa/4.0", "CC BY-SA 3.0": "licenses/by-sa/3.0", "CC BY 2.0": "licenses/by/2.0",
            "CC0": "publicdomain/zero/1.0", "Publiek domein": "publicdomain/mark/1.0"}


def lees(*pad):
    with open(os.path.join(*pad), encoding="utf-8") as bestand:
        return bestand.read()


def slot(pagina):
    gevonden = re.search(r'data-slot="([^"]+)"', pagina)
    if not gevonden:
        sys.exit("de browser gaf geen laatste beeld terug")
    return json.loads(html.unescape(gevonden[1]))


def main():
    bron, uit = sys.argv[1:3]
    camera, fotos = json.loads(lees(HIER, "camera.json")), json.loads(lees(HIER, "fotos.json"))
    d = {maat: slot(lees(bron, f"slot_{maat}.html")) for maat in ("liggend", "staand")}
    for m in d.values():
        tekst = m.pop("tekst")
        m["lens"]["f"] = round(camera["brandpunt_mm"] / 36 * m["lens"].pop("breed"), 1)
    yaw, pitch, rol = camera["kijk_graden"]
    d["plek"] = {"pos": camera["positie_m"], "yaw": round(yaw - 90, 2), "pitch": pitch, "rol": rol}
    for sleutel, regel in (("slotregel", "slot"), ("wasregel", "was"), ("losregel", "los"), ("weerregel", "weer")):
        d[sleutel] = [r.strip() for r in tekst[regel].split("|")]
    d["verteld"] = tekst["verteld"]
    d["fotos"] = [{k: f[k] for k in ("jaar", "maker", "bron", "link", "licentie", "noot") if k in f}
                  | {"licentielink": f"https://creativecommons.org/{LICENTIE[f['licentie']]}/deed.nl"} for f in fotos]
    with open(uit, "w", encoding="utf-8") as bestand:
        bestand.write("// Gemaakt door film/maak.sh: niet met de hand aanpassen.\nexport default "
                      + json.dumps(d, ensure_ascii=False, separators=(",", ":")) + ";\n")


if __name__ == "__main__":
    main()
