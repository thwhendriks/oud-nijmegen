"""Lokale arcering van de spiltrap in Blender. De vaste materialen blijven ongemoeid."""
from mathutils import Vector


def steen_en_hout(bron):
    # De buitengevel gebruikt projectie langs het vlak en de z-as. Dat levert op de vloer
    # lijnen x+y op en kiest op een ronde wand bij iedere veelhoek een andere oorsprong.
    # Laat alleen de lokale kopie van die projectie overgaan op ruimtelijke ruis.
    mat = bron.copy()
    mat.name = bron.name+"_spil"
    if not mat.node_tree:
        return mat
    nt = mat.node_tree
    for node in list(nt.nodes):
        if node.type != "COMBXYZ" or not node.inputs[0].links or not node.inputs[1].links:
            continue
        hoogte = node.inputs[1].links[0]
        if hoogte.from_node.type != "SEPXYZ" or hoogte.from_socket.name != "Z":
            continue
        if not hoogte.from_node.inputs[0].links:
            continue
        pos = hoogte.from_node.inputs[0].links[0].from_socket
        if pos.name != "Position":
            continue
        for kabel in list(node.outputs[0].links):
            nt.links.new(pos, kabel.to_socket)
    return mat


def registreer(B, x, y, begin, wand, spil, trede, sluiting):
    eind = B.merk()
    def werk_af(objecten):
        obj = objecten.get("traptoren")
        if obj is None:
            return
        me = obj.data
        if len(me.polygons)<eind:
            raise ValueError("Controleer volgorde traptoren vóór afwerking")
        lokaal = {}
        normalen = [(0.,0.,0.)]*len(me.loops)
        for j in (*range(begin,trede), *range(sluiting,eind)):
            f = me.polygons[j]
            i = f.material_index
            if me.materials[i].name in ("natuursteen","hardsteen","kozijn","houtwerk_licht","gietijzer"):
                if i not in lokaal:
                    lokaal[i] = len(me.materials)
                    # De kijker verzamelt per materiaal van het gaas. Bewaar daar
                    # de vaste naam en plaats de aparte projectie alleen op het object.
                    me.materials.append(me.materials[i])
                    slot = obj.material_slots[lokaal[i]]
                    slot.link = "OBJECT"
                    slot.material = steen_en_hout(me.materials[i])
                f.material_index = lokaal[i]
            rond = j<wand or j>=sluiting
            if not rond and j>=spil:
                continue
            punten = [me.vertices[k].co for k in f.vertices]
            radialen = [Vector((p.x-x,p.y-y,0)) for p in punten]
            # Geen overslag naar dagkanten, horizontale vlakken of de achthoekige overgang.
            if abs(f.normal.z)>.9999 or (rond and any(abs(q.length-.900)>.00001 for q in radialen)):
                continue
            teken = -1 if rond else 1
            if min(f.normal.dot(q.normalized())*teken for q in radialen)<.04:
                continue
            hz = f.normal.z
            factor = teken*(max(0.,1.-hz**2)**.5)
            f.use_smooth = True
            for k, q in zip(f.loop_indices, radialen):
                normalen[k] = tuple(q.normalized()*factor+Vector((0,0,hz)))
        me.normals_split_custom_set(normalen)
        me.update()
    B.na_objecten.append(werk_af)
