"""Meten op de gescande bestektekeningen (referenties/tekeningen, niet in git).

Draai met de Python van Blender (die heeft numpy), niet met Blender zelf:
  PY=/Applications/Blender.app/Contents/Resources/5.3/python/bin/python3.13
  $PY -I hulp/meet_tekening.py kijk 3205 --o 4010,3975 --x -20 20 --z 0 30 --uit /tmp/top.png
  $PY -I hulp/meet_tekening.py lijnen 3205 --o 4010,3975 --x -20 20 --z 2 4 --as x

kijk    snijdt een stuk uit een blad en legt er een raster in meters overheen: dunne lijn per
        meter, dikke lijn per vijf meter, cijfers langs de rand. Zo is een maat af te lezen.
lijnen  zoekt in een strook de donkere lijnen dwars op de gevraagde as en drukt hun plaats in
        meters af. Daarmee is de plaats van een muur of lijst op een paar centimeter te vinden.

--o     de oorsprong op het blad in pixels (x, y): x = 0 in het model en z = 0 (trottoir).
--ppm   pixels per meter (59 bij 1:100, 118 bij 1:50, 29.5 bij 1:200).
--spiegel  x loopt op het blad van rechts naar links (perrongevel, van achteren gezien).
--plat  het blad is een plattegrond: de tweede as is dan de diepte y, die naar boven op het blad
        toeneemt (perron boven, plein onder).

De archieftekeningen zelf komen niet in git en niet in voorbeeld/. De uitvoer van dit script
ook niet: schrijf die buiten de repository of in referenties/_werk.
"""
import argparse
import glob
import os
import struct
import subprocess
import zlib

import numpy as np

HIER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CIJFERS = {
    "0": "111101101101111", "1": "010110010010111", "2": "111001111100111", "3": "111001111001111",
    "4": "101101111001001", "5": "111100111001111", "6": "111100111101111", "7": "111001010010010",
    "8": "111101111101111", "9": "111101111001111", "-": "000000111000000", ",": "000000000010100",
}


def blad(deel):
    lijst = sorted(glob.glob(os.path.join(HIER, "referenties", "tekeningen", "**", f"*{deel}*"), recursive=True))
    lijst = [p for p in lijst if p.lower().endswith((".jpg", ".png"))]
    if len(lijst) != 1:
        raise SystemExit(f"'{deel}' wijst {len(lijst)} bladen aan: {[os.path.basename(p) for p in lijst][:6]}")
    return lijst[0]


def lees(pad, x, y, w, h, breed=None):
    """Grijswaarden van een uitsnede, via ffmpeg. breed: verklein tot deze breedte."""
    vf = f"crop={w}:{h}:{x}:{y},format=gray"
    if breed and breed < w:
        hh = max(2, round(h * breed / w))
        vf = f"crop={w}:{h}:{x}:{y},scale={breed}:{hh}:flags=area,format=gray"
        w, h = breed, hh
    ruw = subprocess.run(["ffmpeg", "-loglevel", "error", "-i", pad, "-vf", vf, "-f", "rawvideo", "-"],
                         capture_output=True, check=True).stdout
    return np.frombuffer(ruw, np.uint8).reshape(h, w)


def schrijf_png(pad, rgb):
    h, w, _ = rgb.shape
    rijen = np.zeros((h, w * 3 + 1), np.uint8)
    rijen[:, 1:] = rgb.reshape(h, w * 3)

    def stuk(soort, inhoud):
        return struct.pack(">I", len(inhoud)) + soort + inhoud + struct.pack(">I", zlib.crc32(soort + inhoud))

    with open(pad, "wb") as fh:
        fh.write(b"\x89PNG\r\n\x1a\n" + stuk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, 2, 0, 0, 0))
                 + stuk(b"IDAT", zlib.compress(rijen.tobytes(), 6)) + stuk(b"IEND", b""))


def tekst(rgb, x, y, s, kleur, maat=2):
    for teken in s:
        bits = CIJFERS.get(teken)
        if bits:
            for i, b in enumerate(bits):
                if b == "1":
                    yy, xx = y + (i // 3) * maat, x + (i % 3) * maat
                    rgb[max(0, yy):yy + maat, max(0, xx):xx + maat] = kleur
        x += 4 * maat


def venster(a):
    """Het gevraagde stuk in bladpixels: (x, y, w, h) en functies van meters naar bladpixels."""
    ox, oy = a.o
    s = -1 if a.spiegel else 1
    xa, xb = sorted((ox + s * a.x[0] * a.ppm, ox + s * a.x[1] * a.ppm))
    ya, yb = sorted((oy - a.z[0] * a.ppm, oy - a.z[1] * a.ppm))
    return int(round(xa)), int(round(ya)), int(round(xb - xa)), int(round(yb - ya))


def kijk(a):
    pad = blad(a.blad)
    x, y, w, h = venster(a)
    g = lees(pad, x, y, w, h, a.breed)
    f = g.shape[1] / w
    rgb = np.repeat(g[:, :, None], 3, axis=2).copy()
    s = -1 if a.spiegel else 1
    ppm = a.ppm * f
    stap_label = 1 if ppm >= 26 else (5 if ppm >= 6 else 10)
    for m in range(int(np.floor(min(a.x))), int(np.ceil(max(a.x))) + 1):
        px = int(round((a.o[0] + s * m * a.ppm - x) * f))
        if 0 <= px < rgb.shape[1]:
            vijf = m % 5 == 0
            if vijf or ppm >= 9:
                rgb[:, px] = (rgb[:, px] * (0.35 if vijf else 0.7) + np.array((255, 40, 40)) * (0.65 if vijf else 0.3)).astype(np.uint8)
            if m % stap_label == 0:
                tekst(rgb, px + 2, 2, str(m), (200, 0, 0))
                tekst(rgb, px + 2, rgb.shape[0] - 13, str(m), (200, 0, 0))
    for m in range(int(np.floor(min(a.z))), int(np.ceil(max(a.z))) + 1):
        py = int(round((a.o[1] - m * a.ppm - y) * f))
        if 0 <= py < rgb.shape[0]:
            vijf = m % 5 == 0
            if vijf or ppm >= 9:
                rgb[py, :] = (rgb[py, :] * (0.35 if vijf else 0.7) + np.array((30, 60, 255)) * (0.65 if vijf else 0.3)).astype(np.uint8)
            if m % stap_label == 0:
                tekst(rgb, 2, py + 2, str(m), (0, 0, 200))
                tekst(rgb, rgb.shape[1] - 4 * 2 * len(str(m)) - 2, py + 2, str(m), (0, 0, 200))
    schrijf_png(a.uit, rgb)
    print(f"{os.path.basename(pad)}: bladpixels x {x}..{x + w}, y {y}..{y + h}; {ppm:.1f} px per meter in {a.uit}")


def lijnen(a):
    pad = blad(a.blad)
    x, y, w, h = venster(a)
    g = lees(pad, x, y, w, h).astype(np.float32)
    donker = 255.0 - g
    s = -1 if a.spiegel else 1
    if a.as_ == "x":
        prof = donker.mean(axis=0)
        naar_m = lambda i: s * (x + i - a.o[0]) / a.ppm
    else:
        prof = donker.mean(axis=1)
        naar_m = lambda i: (a.o[1] - (y + i)) / a.ppm
    glad = np.convolve(prof, np.ones(3) / 3, mode="same")
    drempel = max(a.drempel, 0.0) if a.drempel else float(np.median(glad) + 0.45 * (glad.max() - np.median(glad)))
    uit = []
    i = 1
    while i < len(glad) - 1:
        if glad[i] >= drempel:
            j = i
            while j < len(glad) - 1 and glad[j + 1] >= drempel:
                j += 1
            k = i + int(np.argmax(glad[i:j + 1]))
            uit.append((naar_m(k), float(glad[k]), (j - i + 1) / a.ppm))
            i = j + 1
        else:
            i += 1
    uit.sort()
    print(f"{os.path.basename(pad)}: {len(uit)} lijnen dwars op {a.as_} (drempel {drempel:.0f} van 255)")
    print("  " + "  ".join(f"{m:+.2f}" + (f"[{d:.2f}]" if d > 0.12 else "") for m, v, d in uit))


def main():
    p = argparse.ArgumentParser()
    p.add_argument("wat", choices=["kijk", "lijnen"])
    p.add_argument("blad")
    p.add_argument("--o", type=lambda s: tuple(float(v) for v in s.split(",")), required=True)
    p.add_argument("--x", type=float, nargs=2, required=True)
    p.add_argument("--z", type=float, nargs=2, required=True)
    p.add_argument("--ppm", type=float, default=59.0)
    p.add_argument("--spiegel", action="store_true")
    p.add_argument("--breed", type=int, default=1500)
    p.add_argument("--uit", default="/private/tmp/meet.png")
    p.add_argument("--as", dest="as_", choices=["x", "z"], default="x")
    p.add_argument("--drempel", type=float, default=0.0)
    a = p.parse_args()
    (kijk if a.wat == "kijk" else lijnen)(a)


if __name__ == "__main__":
    main()
