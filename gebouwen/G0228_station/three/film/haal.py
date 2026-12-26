"""Haalt de foto's van fotos.json op, voor zover ze er nog niet zijn.

Gebruik:  python3 haal.py <werkmap>

Eerst kijkt hij in referenties/ van het gebouw. Wat daar niet staat, komt van het adres in het veld "beeld": het Regionaal Archief
Nijmegen (studiezaal.nijmegen.nl) of Wikimedia Commons. Eén voor één en met een pauze van vier tellen ertussen: Commons weigert wie sneller vraagt. Klopt de maat van een foto niet met
fotos.json, dan stopt hij: de knipmaten in knipsels.json horen bij precies deze foto's.
"""
import json
import os
import sys
import time
import urllib.request

import cv2
import numpy as np

HIER = os.path.dirname(os.path.abspath(__file__))
REFERENTIES = os.path.join(HIER, "..", "..", "referenties")


def maat(data):
    foto = cv2.imdecode(np.frombuffer(data, "uint8"), cv2.IMREAD_COLOR)
    return None if foto is None else [foto.shape[1], foto.shape[0]]


def lees(pad):
    with open(pad, "rb") as bestand:
        return bestand.read()


def main():
    doel = os.path.join(sys.argv[1], "foto")
    os.makedirs(doel, exist_ok=True)
    with open(os.path.join(HIER, "fotos.json"), encoding="utf-8") as bestand:
        fotos = json.load(bestand)
    for foto in fotos:
        pad = os.path.join(doel, foto["naam"] + ".jpg")
        if os.path.exists(pad):
            continue
        data, hier = None, os.path.join(REFERENTIES, foto["naam"] + ".jpg")
        if os.path.exists(hier) and maat(lees(hier)) == foto["px"]:
            data = lees(hier)
        else:
            vraag = urllib.request.Request(foto["beeld"], headers={"User-Agent": "foto-haler/1.0"})
            with urllib.request.urlopen(vraag, timeout=90) as antwoord:
                data = antwoord.read(40_000_000)
            time.sleep(4)
        if maat(data) != foto["px"]:
            sys.exit(f"{foto['naam']}: kreeg {maat(data)} in plaats van {foto['px']} van {foto['beeld']}")
        with open(pad, "wb") as bestand:
            bestand.write(data)
        print(f"{foto['naam']}: {foto['bron']}, {foto['maker']}, {foto['licentie']}, {len(data) // 1024} kB")


if __name__ == "__main__":
    main()
