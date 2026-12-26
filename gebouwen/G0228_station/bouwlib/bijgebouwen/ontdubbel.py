"""Ruimt vlakken op die precies op elkaar liggen.

Lisenen, plinten en lijsten zijn losse blokken. Waar twee gevels elkaar op een hoek raken, ligt de zijkant van het ene
blok in het vlak van het andere. In een render worden zulke dubbele vlakken zwart, in het webmodel flikkeren ze.
ontdubbel() laat een vlak weg dat helemaal onder een gelijk vlak ligt en legt bij gedeeltelijke overlap het
belangrijkste vlak een fractie naar voren. Vlakken op Z 0 vervallen ook: daar ligt het maaiveld al.
"""
from collections import defaultdict

from mathutils import Vector
from mathutils.geometry import tessellate_polygon

STAP = 0.003                                           # zoveel ligt een vlak voor het vlak eronder
RAAK = 3e-4                                            # kleinere overlap (m2) telt niet
BOVENOP = {"baksteen": 0, "hardsteen": 1, "natuursteen": 2}   # natuursteen gaat voor baksteen; de rest ligt daar weer voor


def _opp(q):
    return sum(x0 * y1 - x1 * y0 for (x0, y0), (x1, y1) in zip(q, q[1:] + q[:1])) / 2


def _bol(q):
    n = len(q)
    return all((q[(i + 1) % n][0] - q[i][0]) * (q[(i + 2) % n][1] - q[(i + 1) % n][1])
               - (q[(i + 1) % n][1] - q[i][1]) * (q[(i + 2) % n][0] - q[(i + 1) % n][0]) > -1e-7 for i in range(n))


def _stukken(q):
    """De veelhoek als bolle stukken, tegen de klok in."""
    if _opp(q) < 0:
        q = q[::-1]
    if _bol(q):
        return [q]
    uit = [[q[i] for i in d] for d in tessellate_polygon([[Vector((x, y, 0)) for x, y in q]])]
    return [d if _opp(d) > 0 else d[::-1] for d in uit]


def _knip(q, rand):
    for (ax, ay), (bx, by) in zip(rand, rand[1:] + rand[:1]):
        uit = []
        for (px, py), (qx, qy) in zip(q, q[1:] + q[:1]):
            c = (bx - ax) * (py - ay) - (by - ay) * (px - ax)
            e = (bx - ax) * (qy - ay) - (by - ay) * (qx - ax)
            if c >= 0:
                uit.append((px, py))
            if (c > 0) != (e > 0) and abs(c - e) > 1e-12:
                t = c / (c - e)
                uit.append((px + t * (qx - px), py + t * (qy - py)))
        q = uit
        if len(q) < 3:
            return 0.0
    return _opp(q)


def onder_de_vloer(B, z, i0=0):
    """Legt de drempels van dit deel op hoogte z een halve centimeter lager. Het perron loopt daar door tot in de deuropening, en dat is een ander
    bouwdeel: ontdubbel() ziet het niet."""
    for _, p in B.v[i0:]:
        if all(abs(q.z - z) < 1e-4 for q in p):
            for q in p:
                q.z -= 0.005


def ontdubbel(B, i0=0):
    """Werkt op de vlakken van het gekozen deel vanaf index i0. Geeft (weggelaten, verschoven) terug."""
    vlakken = B.v[i0:]
    groepen = defaultdict(list)
    normaal, weg = [], set()
    for i, (_, p) in enumerate(vlakken):
        n = Vector()
        for a, b in zip(p, p[1:] + p[:1]):
            n += a.cross(b)
        if n.length < 1e-7:
            normaal.append(None)
            continue
        n.normalize()
        if all(abs(q.z) < 1e-4 for q in p):            # de drempel van een veld dat tot de grond doorloopt: daar ligt het maaiveld
            normaal.append(None)
            weg.add(i)
            continue
        normaal.append(n)
        o = p[0].dot(n) / 0.002
        for k in {round(o), round(o + 0.5) - 0.5}:     # twee roosters, dan valt geen paar net op een grens
            groepen[(round(n.x, 2), round(n.y, 2), round(n.z, 2), k)].append(i)
    plat, raakt = {}, defaultdict(dict)
    for sleutel, lijst in groepen.items():
        if len(lijst) < 2:
            continue
        n = Vector(sleutel[:3]).normalized()
        u = n.orthogonal().normalized()
        w = n.cross(u)
        vak = []
        for i in lijst:
            q = [(p.dot(u), p.dot(w)) for p in vlakken[i][1]]
            plat[i] = (_stukken(q), abs(_opp(q)))
            xs, ys = [x for x, _ in q], [y for _, y in q]
            vak.append((min(xs), max(xs), min(ys), max(ys), i))
        vak.sort()
        for k, (_, x1, y0, y1, i) in enumerate(vak):
            for a0, _, b0, b1, j in vak[k + 1:]:
                if a0 > x1 - 0.002:
                    break
                if b0 > y1 - 0.002 or b1 < y0 + 0.002 or j in raakt[i]:
                    continue
                a = sum(_knip(p, r) for p in plat[i][0] for r in plat[j][0])
                if a > RAAK:
                    raakt[i][j] = raakt[j][i] = a
    rang = {i: (BOVENOP.get(vlakken[i][0], 3), -plat[i][1], i) for i in raakt if raakt[i]}
    hoogte = {}
    for i in sorted(rang, key=rang.get, reverse=True):  # van boven naar beneden: wat helemaal bedekt is, vervalt
        for j, a in raakt[i].items():
            gelijk = vlakken[i][0] == vlakken[j][0]
            if j not in weg and a > plat[i][1] * 0.998 and (gelijk or rang[j] > rang[i]):
                weg.add(i)
                break
    for i in sorted((i for i in rang if i not in weg), key=rang.get):
        hoogte[i] = max((hoogte[j] + 1 for j in raakt[i] if j in hoogte), default=0)
    uit = []
    for i, (m, p) in enumerate(vlakken):
        if i in weg:
            continue
        h = hoogte.get(i, 0)
        uit.append((m, [q + normaal[i] * STAP * h for q in p]) if h else (m, p))
    B.v[i0:] = uit
    return len(weg), sum(1 for h in hoogte.values() if h)
