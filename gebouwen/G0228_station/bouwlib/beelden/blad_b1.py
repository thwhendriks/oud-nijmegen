"""G0228 · #321 en #322. Eén B1 voor beide buitenzijden, zonder oud kader.

Interpretatie van F65731 en F65733, betrouwbaarheid C. Inpassing naar de
beoordeelde stationsproef 36694ef8e2dc. Hoogte 664 mm, lokale +X naar buiten,
6 graden voorover. De twee binnenzijden blijven op de bestaande mallen.
"""
import hashlib
from pathlib import Path
import bpy
import numpy as np


def origineel(naam, fijn, klei):
    soort = "vol" if fijn == 2 else "licht"
    p = Path(__file__).with_name("blad_b1_" + soort + ".txt")
    regels = p.read_bytes()
    if hashlib.sha256(regels).hexdigest() != {"vol": "0fe4103c9008646aca7712d9d7aa0268a48d2fc769f81d71305ef8abbdb0c1a1", "licht": "019ccba68f16fe3c9c39f6c161a15a34022cd7825a7504670ebf49f7b33931aa"}[soort]:
        raise ValueError("Controleer de bronvorm van de sluitstenen")
    kop, inhoud = regels.split(b"\n", 1)
    n, m = map(int, kop.split())
    waarden = np.fromstring(inhoud, sep=" ", dtype=np.float32)
    if len(waarden) != 3*(n+m):
        raise ValueError("Onvolledige vorm van de sluitstenen")
    punten, index = waarden[:3*n], waarden[3*n:].astype(np.int32)
    if index.min() < 0 or index.max() >= n:
        raise ValueError("Ongeldige vlakindices")
    gaas = bpy.data.meshes.new(naam)
    gaas.vertices.add(n)
    gaas.vertices.foreach_set("co", punten)
    gaas.loops.add(3*m)
    gaas.loops.foreach_set("vertex_index", index)
    gaas.polygons.add(m)
    gaas.polygons.foreach_set("loop_start", np.arange(0, 3*m, 3, dtype=np.int32))
    gaas.polygons.foreach_set("use_smooth", np.ones(m, dtype=bool))
    gaas.update(calc_edges=True)
    gaas.materials.append(bpy.data.materials["klei" if klei else "steen"])
    ob = bpy.data.objects.new(naam, gaas)
    ob["betrouwbaarheid"] = "C"
    bpy.context.scene.collection.objects.link(ob)
    return ob
