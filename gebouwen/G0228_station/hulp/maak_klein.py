"""Maakt van een GLB een lichte versie voor telefoons: dezelfde vorm, de texturen hoogstens N pixels breed.

Gebruik:  python3 gebouwen/G0228_station/hulp/maak_klein.py in.glb uit.glb [1024]

Een textuur van 2048 x 2048 vraagt op de videokaart ruim 20 MB, wat het bestand ook weegt. Veertien
daarvan is meer dan Safari op een telefoon een pagina soms toestaat: de pagina wordt dan afgesloten
("er heeft zich herhaaldelijk een probleem voorgedaan"). Op 1024 is het een kwart. De demopagina
neemt de lichte versie alleen als de gewone niet wilde laden (zie voorbeeld/index.html).
De lichte versies komen niet in voorbeeld/: hulp/publiceer.sh maakt ze bij het publiceren.
Werkt met sips (macOS) voor het verkleinen; geen andere afhankelijkheden.
"""
import json
import os
import struct
import subprocess
import sys
import tempfile


def lees(pad):
    with open(pad, "rb") as fh:
        data = fh.read()
    assert data[:4] == b"glTF", "geen GLB"
    n = struct.unpack("<I", data[12:16])[0]
    j = json.loads(data[20:20 + n])
    rest = data[20 + n:]
    m = struct.unpack("<I", rest[:4])[0]
    assert rest[4:8] == b"BIN\x00", "geen binair deel"
    return j, rest[8:8 + m]


def breedte(pad):
    uit = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", pad], capture_output=True, text=True).stdout
    getallen = [int(r.split(":")[1]) for r in uit.splitlines() if "pixel" in r]
    return max(getallen) if getallen else 0


def main(bron, doel, grens=1024):
    j, bin_ = lees(bron)
    beelden = {im["bufferView"]: im for im in j.get("images", []) if "bufferView" in im}
    stukken, verkleind = [], 0
    with tempfile.TemporaryDirectory() as map_:
        for i, bv in enumerate(j["bufferViews"]):
            stuk = bin_[bv.get("byteOffset", 0):bv.get("byteOffset", 0) + bv["byteLength"]]
            if i in beelden:
                jpeg = beelden[i].get("mimeType") == "image/jpeg"
                pad = os.path.join(map_, f"b{i}." + ("jpg" if jpeg else "png"))
                with open(pad, "wb") as fh:
                    fh.write(stuk)
                if breedte(pad) > grens:
                    opties = ["-s", "formatOptions", "82"] if jpeg else []
                    subprocess.run(["sips", "-Z", str(grens), *opties, pad], capture_output=True, check=True)
                    with open(pad, "rb") as fh:
                        stuk = fh.read()
                    verkleind += 1
            stukken.append(stuk)
    # het binaire deel opnieuw opbouwen, elk stuk op een veelvoud van vier
    nieuw = bytearray()
    for bv, stuk in zip(j["bufferViews"], stukken):
        nieuw += b"\x00" * ((4 - len(nieuw) % 4) % 4)
        bv["byteOffset"] = len(nieuw)
        bv["byteLength"] = len(stuk)
        nieuw += stuk
    nieuw += b"\x00" * ((4 - len(nieuw) % 4) % 4)
    j["buffers"][0]["byteLength"] = len(nieuw)
    tekst = json.dumps(j, separators=(",", ":")).encode("utf-8")
    tekst += b" " * ((4 - len(tekst) % 4) % 4)
    totaal = 12 + 8 + len(tekst) + 8 + len(nieuw)
    with open(doel, "wb") as fh:
        fh.write(b"glTF" + struct.pack("<II", 2, totaal))
        fh.write(struct.pack("<I", len(tekst)) + b"JSON" + tekst)
        fh.write(struct.pack("<I", len(nieuw)) + b"BIN\x00" + bytes(nieuw))
    print(f"KLEIN {os.path.basename(doel)}: {verkleind} texturen verkleind tot {grens} px, {os.path.getsize(bron) / 1e6:.1f} -> {os.path.getsize(doel) / 1e6:.1f} MB")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 1024)
