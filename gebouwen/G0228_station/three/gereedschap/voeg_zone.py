"""Voegt één opnieuw gebakken zone (THREE_ZONE=binnen) samen met een eerdere volledige bak.

    python3 three/gereedschap/voeg_zone.py <map met de zone> <map met de volledige bak> <zone>

Werkt de volledige bak ter plekke bij: het model, de lichtkaarten en eigen texturen van de zone, de spiegeling
en het deel van scene.json. Wat van de andere zone is, blijft staan.
"""
import json
import os
import shutil
import sys


def main(nieuw, vol, zone):
    with open(os.path.join(nieuw, "scene.json")) as f:
        n = json.load(f)
    with open(os.path.join(vol, "scene.json")) as f:
        v = json.load(f)
    vreemd = [g for g, d in n["groepen"].items() if d["zone"] != zone]
    if vreemd or not n["groepen"]:
        sys.exit(f"{nieuw} bevat niet alleen zone {zone}: {vreemd[:5]}")
    for k in ("zon", "hemel_vlak", "hal", "hal_three", "halmidden", "belichting", "kap_three"):
        if json.dumps(n[k]) != json.dumps(v[k]):
            print(f"let op: {k} verschilt: {v[k]} -> {n[k]}")
    ander = {g: d for g, d in v["groepen"].items() if d["zone"] != zone}
    tex_n, tex_v = os.path.join(nieuw, "tex"), os.path.join(vol, "tex")
    for f in os.listdir(tex_v):
        if f.startswith((f"lm_{zone}_", f"uniek_{zone}_")):
            os.remove(os.path.join(tex_v, f))
    for f in os.listdir(tex_n):
        # een tegel van een materiaal dat ook in de andere zone zit komt uit dezelfde cache; overschrijven mag
        shutil.copyfile(os.path.join(tex_n, f), os.path.join(tex_v, f))
    for f in (f"{zone}.glb", f"{zone}_licht.glb", f"spiegel_{zone}.hdr"):
        shutil.copyfile(os.path.join(nieuw, f), os.path.join(vol, f))
    v["groepen"] = {**ander, **n["groepen"]}
    nodig = {d["mat"] for d in v["groepen"].values()}
    v["materialen"] = {m: d for m, d in {**v["materialen"], **n["materialen"]}.items() if m in nodig}
    if zone in n["licht_lagen"]:
        v["licht_lagen"][zone] = n["licht_lagen"][zone]
    v["gebouwd"] = n["gebouwd"]
    for naam in ("tegels_licht.json",):
        with open(os.path.join(nieuw, naam)) as f, open(os.path.join(vol, naam)) as f2:
            samen = {**json.load(f2), **json.load(f)}
        with open(os.path.join(vol, naam), "w") as f:
            json.dump(samen, f, indent=1)
    with open(os.path.join(vol, "scene.json"), "w") as f:
        json.dump(v, f, indent=1, ensure_ascii=False)
    # alles wat scene.json noemt moet er staan
    namen = set()

    def beelden(x):
        if isinstance(x, dict):
            for y in x.values():
                beelden(y)
        elif isinstance(x, list):
            for y in x:
                beelden(y)
        elif isinstance(x, str) and x.endswith(".png"):
            namen.add(x)
    beelden(v)
    mist = sorted(x for x in namen if not os.path.exists(os.path.join(tex_v, x)))
    print(f"{zone}: {len(n['groepen'])} groepen vervangen, {len(ander)} van de andere zone gehouden, {len(namen)} beelden, ontbreekt: {mist}")
    if mist:
        sys.exit(1)


if __name__ == "__main__":
    main(*sys.argv[1:4])
