"""Maakt van voorbeeld/interieur.glb een lichte webversie: voorbeeld/interieur_web.glb.

Gebruik:  scripts/blender.sh --background --python gebouwen/G0228_station/hulp/licht_interieur.py [-- doel_driehoeken]

Het volledige interieur heeft ruim een half miljoen driehoeken, vooral in het beeldhouwwerk
en de gladde zuilen. Voor de kijker op een telefoon geldt hoogstens 200.000. De zwaarste
gazen worden vereenvoudigd (Decimate) tot het totaal onder het doel ligt; vlakke wanden,
vloeren en vensters blijven zoals ze zijn. Objectnamen en de eigenschap betrouwbaarheid blijven.
"""
import os
import sys
import bpy

HIER = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BRON = os.path.join(HIER, "voorbeeld", "interieur.glb")
DOEL = os.path.join(HIER, "voorbeeld", "interieur_web.glb")
argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
doel = int(argv[0]) if argv else 185000


def driehoeken(me):
    return sum(len(p.vertices) - 2 for p in me.polygons)


bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=BRON)
obs = [o for o in bpy.context.scene.objects if o.type == "MESH"]
gazen = {}
for o in obs:
    gazen.setdefault(o.data.name, (o.data, []))[1].append(o)
# hoe vaak staat een gaas op het scherm: gedeelde gazen (zuilen, lampen) tellen per exemplaar
telling = {n: (driehoeken(me), len(lijst)) for n, (me, lijst) in gazen.items()}
totaal = sum(t * k for t, k in telling.values())
print(f"BRON: {totaal} driehoeken op het scherm, {len(gazen)} gazen, {len(obs)} objecten")

grens = 4000                      # gazen onder deze maat blijven ongemoeid
zwaar = [n for n, (t, k) in telling.items() if t > grens]
licht = totaal - sum(telling[n][0] * telling[n][1] for n in zwaar)
for n in sorted(telling, key=lambda n: -telling[n][0] * telling[n][1]):
    print(f"  bron {n}: {telling[n][0]} driehoeken x {telling[n][1]}")


def verhouding(n, f):
    # een gaas dat maar één keer voorkomt (wanden, betimmering) mag fijner blijven dan een mal die vaak terugkomt
    return max(0.03, min(1.0, f * (2.0 if telling[n][1] == 1 else 1.0)))


lo, hi = 0.0, 1.0
for _ in range(40):
    f = (lo + hi) / 2
    if licht + sum(telling[n][0] * telling[n][1] * verhouding(n, f) for n in zwaar) > doel:
        hi = f
    else:
        lo = f
for n in zwaar:
    me, lijst = gazen[n]
    eigen = me.copy()             # een gedeeld gaas kan niet rechtstreeks worden bewerkt
    o = lijst[0]
    o.data = eigen
    bpy.context.view_layer.objects.active = o
    for x in bpy.context.scene.objects:
        x.select_set(x is o)
    m = o.modifiers.new("licht", "DECIMATE")
    m.ratio = verhouding(n, lo)
    m.use_collapse_triangulate = True
    bpy.ops.object.modifier_apply(modifier=m.name)
    for ander in lijst[1:]:
        ander.data = eigen
    gazen[n] = (eigen, lijst)
    print(f"  {n}: {telling[n][0]} -> {driehoeken(eigen)} driehoeken x {telling[n][1]}")
na = sum(driehoeken(me) * len(lijst) for me, lijst in gazen.values())
for o in bpy.context.scene.objects:
    o.select_set(o.type == "MESH" or o.type == "EMPTY")
bpy.ops.export_scene.gltf(filepath=DOEL, export_format="GLB", use_selection=True, export_apply=False, export_yup=True,
                          export_extras=True, export_cameras=False, export_lights=False, export_animations=False,
                          export_draco_mesh_compression_enable=True, export_image_format="AUTO")
print(f"WEB interieur_web.glb: {na} driehoeken op het scherm (was {totaal}), {os.path.getsize(DOEL) / 1e6:.2f} MB")
