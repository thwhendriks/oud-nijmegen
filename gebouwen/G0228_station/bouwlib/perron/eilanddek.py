"""Eilandperron, 3217. Vloer bij de tweede opening (1904).

De plaats van de betonplaat uit 1921 blijft onbekend. Hier als verwisselbare
interpretatie met een verjongde dag onder de aflopende bovenkant. Geen lift.
"""
from .perron import _op

RAND = "hardsteen"
PLAAT = "natuursteen"  # Bestaande matte steentint voor het proefvlak.



def _plaatmateriaal(bron, x, X, y, Y):
    """Eén lokale kopie. Verander de gevelprojectie in ruimtelijke korrel."""
    m = bron.copy()
    m.name = "perronbeton"
    nt = m.node_tree
    if not nt:
        return m
    for node in list(nt.nodes):
        if node.type != "COMBXYZ" or not node.inputs[1].is_linked:
            continue
        hoogte = node.inputs[1].links[0]
        if hoogte.from_node.type != "SEPXYZ" or hoogte.from_socket.name != "Z":
            continue
        pos = hoogte.from_node.inputs[0].links[0].from_socket
        if pos.name == "Position":
            for kabel in list(node.outputs[0].links):
                nt.links.new(pos, kabel.to_socket)
    # De randsteen en naad krijgen dezelfde maat als de eerdere smalle stroken.
    # De vier lange draagvlakken houden daardoor ook in de kijker een gesloten bovenzijde.
    from ..materialen import K
    k = K(nt)
    bs = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    p = k.n("ShaderNodeSeparateXYZ", ins={0: k.n("ShaderNodeNewGeometry").outputs["Position"]})
    def afstand(i, a, b):
        return k.math("MINIMUM", k.math("SUBTRACT", p.outputs[i], a), k.math("SUBTRACT", b, p.outputs[i]))
    d = k.math("MINIMUM", afstand(0,x,X), afstand(1,y,Y))
    naad = k.math("SUBTRACT", k.ramp(d,.084,.089), k.ramp(d,.101,.106))
    kleur = bs.inputs["Base Color"]
    rand = k.mix(k.ramp(d,.086,.090), (.132,.138,.145,1), kleur.links[0].from_socket)
    nt.links.new(k.mix(naad, rand, (.044,.047,.049,1)), kleur)
    n = bs.inputs["Normal"]
    diepte = k.n("ShaderNodeBump", ins={"Normal": n.links[0].from_socket,
                   "Strength":1., "Distance":.002, "Height":k.math("SUBTRACT",1.,naad)})
    nt.links.new(diepte.outputs[0], n)
    return m


def _afwerking(B, begin, x, X, y, Y):
    """Behoud de materiaalnaam in het gaas voor export, loopvlakken en geluid.

    Alleen het object in Blender krijgt in het eigen extra slot ruimtelijke
    korrel. Op de vlakke delen kiest de kijker al zelf de x- en y-richting.
    """
    groep = next((naam for naam, v in B.delen.items() if v is B.v), None)
    if groep is None:
        return
    indices = [i for i in range(begin, B.merk()) if B.v[i][0] == PLAAT]
    def lokaal(objecten):
        if groep not in objecten:
            return
        obj = objecten[groep]
        me = obj.data
        bron = me.materials[me.polygons[indices[0]].material_index]
        if bron.name != PLAAT or not all(me.materials[me.polygons[i].material_index] == bron for i in indices):
            raise ValueError("Controleer de vlakvolgorde bij het middenperron")
        j = len(me.materials)
        me.materials.append(bron)
        slot = obj.material_slots[j]
        slot.link = "OBJECT"
        slot.material = _plaatmateriaal(bron, x, X, y, Y)
        for i in indices:
            me.polygons[i].material_index = j
        me.update()
    B.na_objecten.append(lokaal)


def bouw(gang, b, onder):
    B = gang.B
    begin = B.merk()
    (x, X), (y, Y) = b["lift_x_m"], b["lift_y_m"]
    dwars = gang.lig.p["middenperron"]["dwars_m"]
    # Zelfde twee sneden en breuklijn als _raster in middenvloer.py.
    i = next(i for i, rij in enumerate(dwars) if rij[0] >= X)
    (a, *links), (buiten, *rechts) = dwars[i - 1], dwars[i]
    assert a <= x and [p for p, _ in links] == [p for p, _ in rechts]
    knik, = [p for p, _ in links if y < p < Y]

    def boven(u, v):
        t = (u - a) / (buiten - a)
        return gang.lig.z((1 - t) * _op(links, v)[1] + t * _op(rechts, v)[1])

    def om(l, r, d, z):
        return [(u, v, z(u, v)) for u, v in ((l, y + d), (r, y + d), (r, knik),
                                              (r, Y - d), (l, Y - d), (l, knik))]

    def rand(p, q, stof):
        for j in range(len(p)):
            B.vlak(stof, [p[j - 1], p[j], q[j]])
            B.vlak(stof, [p[j - 1], q[j], q[j - 1]])

    def midden(p, stof, onderkant=False):
        for indices in ((0, 1, 2, 5), (5, 2, 3, 4)):
            l, r, s, t = [p[j] for j in (indices[::-1] if onderkant else indices)]
            B.vlak(stof, [l, r, s])
            B.vlak(stof, [l, s, t])

    # Eén dragend oppervlak met de knik bij y 54,50. Smalle losse stroken worden bij
    # de vloerselectie van de kijker soms overgeslagen en gaven daar de tunnelhoogte.
    dek = om(x, X, 0, boven)
    midden(dek, PLAAT)

    # C. Vlakke onderkant. De plaat draagt 90 mm op de stenen langs de vier zijden.
    zool = gang.lig.z(b["lift_h_m"]) - .180
    opening = .196
    vlak = lambda d, h: om(x + d, X - d, d, lambda u, v: h)
    onderplaat = vlak(opening, zool)
    midden(onderplaat, PLAAT, True)
    # Het deel van de plaat boven de oplegging is aan het zicht onttrokken.
    lagen = [onderplaat, vlak(opening, zool - .034)]
    if gang.fijn:
        lagen.extend([vlak(.189, zool - .041), vlak(.182, zool - .041),
                      vlak(.182, zool - .053), vlak(.178, zool - .057)])
    lagen.extend([vlak(.178, onder + .045), vlak(.155, onder + .022), vlak(.155, onder)])
    # Aan de zuidkant valt 90 mm buiten de dienstgang. Aan de noordkant draagt de steen
    # nog 90 mm onder de bestrating op de bestaande muur. Geen opening aan de achterzijde.
    l, r = min(x, b["x_m"][0]), max(X, b["x_m"][1])
    lagen.append(om(l, r, 0, lambda u, v: onder))
    for p, q in zip(lagen, lagen[1:]):
        rand(p, q, RAND)
    # Buitenste schouder onder het perron. Sluit ook de zijkant van de constructie.
    basis = vlak(0, onder + .108)
    rand(lagen[-1], basis, RAND)
    rand(basis, dek, RAND)
    _afwerking(B, begin, x, X, y, Y)
