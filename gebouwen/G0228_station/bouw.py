"""Bouwt het station uit gebouw.toml.

Gebruik:  blender --background --python gebouwen/G0228_station/bouw.py

Beginpunt: leest gebouw.toml. De opbouw in Blender komt hier. Zie OPDRACHT.md.
"""
import os, sys, tomllib

HIER = os.path.dirname(os.path.abspath(__file__))

def lees_gebouw():
    with open(os.path.join(HIER, "gebouw.toml"), "rb") as f:
        return tomllib.load(f)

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
    raise NotImplementedError("Schrijf hier de opbouw in Blender. Zie OPDRACHT.md.")

if __name__ == "__main__":
    main()
