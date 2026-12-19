"""Bouwt het station uit gebouw.toml.

Gebruik:  blender --background --python gebouwen/G0228_station/bouw.py

Dit is een leeg begin. Het leest alleen gebouw.toml en meldt wat er staat.
De opbouw in Blender moet nog geschreven worden. Zie OPDRACHT.md.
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
        print("Nog geen bouwdelen in gebouw.toml. Er valt niets te bouwen.")
        return
    try:
        import bpy  # noqa: F401  (alleen beschikbaar binnen Blender)
    except ImportError:
        sys.exit("Draai dit script met Blender: blender --background --python bouw.py")
    raise NotImplementedError("De opbouw in Blender is nog niet geschreven. Zie OPDRACHT.md.")

if __name__ == "__main__":
    main()
