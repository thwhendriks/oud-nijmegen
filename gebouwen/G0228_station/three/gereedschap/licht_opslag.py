"""Zet het berekende licht (licht_<groep>.bin van het lichtprogramma) om naar wat de kijker inleest.

    python3 licht_opslag.py <map van licht_vorm.mjs> <uitvoermap van Blender>     (Python met numpy, zoals die in Blender)

Naar <uitvoermap>/licht:
- lm_<groep>.png   het licht bij volle zon als logaritme: 0 is 2^laag, 255 is 2^hoog. Zo zijn de stappen in een donkere hoek even fijn als in
                   het volle daglicht; gewoon opgeslagen licht liet daar vlekken en verkeerde kleuren zien.
- zon_<groep>.png  rood: welk deel daarvan weerkaatst zonlicht is (dat gaat weg als het bewolkt is), groen: hoe nat de bestrating kan worden.
                   Op halve grootte, behalve voor natte bestrating.
- vc_<groep>.bin   per hoekpunt één getal: helderheid als logaritme (9 bits), kleur (2 x 7) en deel zon (7). De bovenste twee zijn
                   voor de betrouwbaarheid (delen.mjs).
- licht.json       per groep: laag, hoog, de kleur van het weerkaatste zonlicht en het vuil (welk deel van de kleur van het materiaal gemiddeld
                   overblijft); en de rang van groepen die in hetzelfde vlak liggen."""
import json
import os
import struct
import sys
import zlib

import numpy as np

LICHT, UIT = sys.argv[1:3]
NAAR = os.path.join(UIT, "licht")
LUM = np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)
SAMEN = 0.0006                   # m: dichter bij elkaar dan dit is hetzelfde vlak
DONKERST = -10.5                 # stops: in het pikdonker (de bagagetunnel) blijft overal evenveel over, anders is de ene muur zwart en de andere niet
KLEUR_HOOG = 0.7                 # het aandeel rood of groen in de kleur van een hoekpunt loopt van 0 tot dit


def png(pad, a):
    a = np.ascontiguousarray(a, dtype=np.uint8)
    h, w, c = a.shape
    regels = np.zeros((h, 1 + w * c), dtype=np.uint8)
    rij = a.reshape(h, -1)
    regels[:, 0] = 2             # verschil met de rij erboven: pakt gladde kaarten klein in
    regels[0, 1:] = rij[0]
    regels[1:, 1:] = rij[1:] - rij[:-1]

    def blok(naam, d):
        return struct.pack(">I", len(d)) + naam + d + struct.pack(">I", zlib.crc32(naam + d))
    with open(pad, "wb") as f:
        f.write(b"\x89PNG\r\n\x1a\n" + blok(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, {1: 0, 3: 2, 4: 6}[c], 0, 0, 0)) + blok(b"IDAT", zlib.compress(regels.tobytes(), 3)) + blok(b"IEND", b""))


def vul(a, m):
    """Vult de lege plekken met de dichtstbijzijnde waarden: eerst steeds grover gemiddeld, dan van grof naar fijn terug."""
    lagen = [(a * m[..., None], m.astype(np.float32))]
    while lagen[-1][0].shape[0] > 1:
        b, w = lagen[-1]
        n = b.shape[0] // 2
        lagen.append((b.reshape(n, 2, n, 2, -1).sum((1, 3)), w.reshape(n, 2, n, 2).sum((1, 3))))
        b, w = lagen[-1]
        t = np.maximum(w, 1e-9)[..., None]
        lagen[-1] = (b / t * (w > 0)[..., None], (w > 0).astype(np.float32))
    vol = lagen[-1][0]
    for b, w in lagen[-2::-1]:
        grof = vol.repeat(2, 0).repeat(2, 1)
        vol = np.where((w > 0)[..., None], b, grof)
    return vol


def bereik(t):
    """Van en tot, in stops. Wat donkerder is dan de donkerste halve procent telt niet mee; meer dan 11 stops is nooit nodig."""
    laag, hoog = np.percentile(t.min(1), 0.4), np.percentile(t.max(1), 99.95)
    hoog = max(float(np.log2(max(hoog, 2 ** -16)) + 0.02), DONKERST + 0.5)
    return max(float(np.log2(max(laag, 2 ** -16))), hoog - 11.0, DONKERST), hoog


def dobbel(vorm, zaad=1944):
    """Ruis van een halve stap: maakt van een trapje in een zacht verloop een vloeiende overgang."""
    return np.random.default_rng(zaad).random(vorm, dtype=np.float32)


def aanvullen(g, totaal, zon, goed):
    """Een hoekpunt zonder licht zit onder de vloer of in een muur. De driehoek die eraan vastzit kan wel te zien zijn, dus het krijgt het
    gemiddelde (als logaritme, zo vult de kijker het ook in) van de hoekpunten waar het aan vastzit. Wat dan nog leeg is ziet niemand."""
    drie = np.memmap(os.path.join(LICHT, "vorm.bin"), np.uint32, "r", g["idx"], (g["ni"] // 3, 3))
    ribbe = np.concatenate([drie[:, [0, 1]], drie[:, [1, 2]], drie[:, [2, 0]], drie[:, [1, 0]], drie[:, [2, 1]], drie[:, [0, 2]]])
    w = np.concatenate([np.log2(np.maximum(totaal, 2.0 ** -20)), zon / np.maximum(totaal, 1e-9)], 1)
    for _ in range(16):
        ribbe = ribbe[~goed[ribbe[:, 1]]]
        van, naar = ribbe[goed[ribbe[:, 0]]].T
        if not len(naar):
            break
        tel = np.bincount(naar, minlength=len(goed))
        nieuw = tel > 0
        for k in range(6):
            w[nieuw, k] = np.bincount(naar, w[van, k], len(goed))[nieuw] / tel[nieuw]
        goed = goed | nieuw
    w[~goed] = np.median(w[goed], 0)
    totaal = np.exp2(w[:, :3]).astype(np.float32)
    return totaal, totaal * w[:, 3:].astype(np.float32)


def groep(g, gegevens):
    naam = g["naam"]
    a = np.fromfile(os.path.join(LICHT, f"licht_{naam}.bin"), dtype=np.float16).astype(np.float32).reshape(-1, 8)
    goed = a[:, 3] > 0
    if not goed.any():
        a[:] = (0.01, 0.01, 0.01, 1, 0, 0, 0, 0)
        goed[:] = True
    hemel, zon = a[:, :3], a[:, 4:7]
    totaal = hemel + zon
    if g["soort"] != "lm" and not goed.all():
        totaal, zon = aanvullen(g, totaal, zon, goed)
    laag, hoog = bereik(totaal[goed])
    lt, lz = totaal @ LUM, zon @ LUM
    deel = np.where(lt > 1e-9, lz / np.maximum(lt, 1e-9), 0)
    zk = zon[goed].sum(0)
    zk = zk / max(float(zk @ LUM), 1e-9) if zk.max() > 0 else np.ones(3)
    uit = {"laag": round(laag, 4), "hoog": round(hoog, 4), "vuil": round(float(LUM @ g["echt"]) / max(float(LUM @ g["kleur"]), 1e-4), 4), "zonkleur": [round(float(x), 4) for x in zk], "hemel": float((hemel[goed] @ LUM).mean()), "zon": float(lz[goed].mean())}
    if g["soort"] == "lm":
        px = g["px"]
        m = goed.reshape(px, px)
        code = (np.log2(np.maximum(totaal, 2.0 ** (laag - 1))) - laag) / (hoog - laag)
        code = vul(np.clip(code, 0, 1).reshape(px, px, 3), m)
        png(os.path.join(NAAR, f"lm_{naam}.png"), np.clip(code * 255 + dobbel((px, px, 1)), 0, 255))
        d = vul(deel.reshape(px, px, 1), m)[..., 0]
        kleur = os.path.join(UIT, "kleur", naam + ".npz")
        nat = None
        if os.path.exists(kleur):
            z = np.load(kleur)
            if "ruw" in z.files:
                mk = z["masker"]
                r = z["ruw"].astype(np.float32)[:, 0]
                vel = np.zeros((px, px, 1), dtype=np.float32)
                vel[mk, 0] = np.clip(r / max(float(np.median(r)), 1e-3), 0, 1.5) / 1.5
                nat = vul(vel, mk)[::-1, :, 0]
        if nat is None:
            d = d.reshape(px // 2, 2, px // 2, 2).mean((1, 3))
            png(os.path.join(NAAR, f"zon_{naam}.png"), np.repeat(np.clip(d * 255 + 0.5, 0, 255)[..., None], 3, 2))
        else:
            uit["nat"] = True
            png(os.path.join(NAAR, f"zon_{naam}.png"), np.clip(np.stack([d, nat, np.zeros_like(d)], 2) * 255 + 0.5, 0, 255))
        uit["px"], uit["vol"] = px, round(float(m.mean()), 3)
    else:
        som = np.maximum(totaal.sum(1), 1e-9)
        helder = np.clip((np.log2(np.maximum(lt, 2.0 ** -20)) - laag) / (hoog - laag), 0, 1)
        r, gr = np.clip(totaal[:, 0] / som / KLEUR_HOOG, 0, 1), np.clip(totaal[:, 1] / som / KLEUR_HOOG, 0, 1)
        q = (helder * 511 + 0.5).astype(np.uint32) | (r * 127 + 0.5).astype(np.uint32) << 9 | (gr * 127 + 0.5).astype(np.uint32) << 16 | (np.clip(deel, 0, 1) * 127 + 0.5).astype(np.uint32) << 23
        q.tofile(os.path.join(NAAR, f"vc_{naam}.bin"))
    return uit


def rangen(vorm):
    """Liggen twee groepen in hetzelfde vlak, dan flikkeren ze door elkaar. De kleinste hoort bovenop (een plint op de muur, een naad op
    het zink) en krijgt een hogere rang: de kijker tekent hem per rang een millimeter dichterbij. Uit dubbel.json van het lichtprogramma."""
    pad = os.path.join(LICHT, "dubbel.json")
    if not os.path.exists(pad):
        return {}
    soort, maat, samen = {x["naam"]: x["soort"] for x in vorm["groepen"]}, {x["naam"]: x["opp"] for x in vorm["groepen"]}, {}
    for q in json.load(open(pad)):
        s = tuple(sorted((q["a"], q["b"])))
        if s[0] != s[1] and abs(q["d"]) < SAMEN and "glas" not in (soort[s[0]], soort[s[1]]):
            samen[s] = samen.get(s, 0) + q["o"]
    rang = {}
    for naam in sorted({n for s, o in samen.items() if o > 0.02 for n in s}, key=lambda n: -maat[n]):
        eronder = [rang[m] for s, o in samen.items() if o > 0.02 and naam in s for m in s if m in rang]
        rang[naam] = max(eronder, default=-1) + 1
    return {n: r for n, r in rang.items() if r}


os.makedirs(NAAR, exist_ok=True)
vorm = json.load(open(os.path.join(LICHT, "vorm.json")))
weg = [g["naam"] for g in vorm["groepen"] if g["soort"] != "glas" and not os.path.exists(os.path.join(LICHT, f"licht_{g['naam']}.bin"))]
if weg:
    sys.exit(f"geen licht voor {len(weg)} groepen ({', '.join(weg[:3])}): laat het lichtprogramma opnieuw rekenen")
alles = {}
for g in vorm["groepen"]:
    if g["soort"] == "glas":
        continue
    alles[g["naam"]] = groep(g, vorm)
rang = rangen(vorm)
json.dump({"kleur_hoog": KLEUR_HOOG, "groepen": alles, "rang": rang}, open(os.path.join(NAAR, "licht.json"), "w"), indent=1)
lm = [r for r in alles.values() if "px" in r]
print(f"{len(alles)} groepen, {sum(r['px'] ** 2 for r in lm) / 1e6:.1f} miljoen texels; bereik gemiddeld {np.mean([r['hoog'] - r['laag'] for r in alles.values()]):.1f} stops; {len(rang)} groepen met een rang, hoogste {max(rang.values(), default=0)}")
