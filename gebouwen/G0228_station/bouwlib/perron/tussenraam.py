"""Gietijzer uit 3224-1 scan 04. Eén ruit achter het netwerk, het raam in de tussenmuur."""
from math import hypot


def vakken(r):
    """Ieder vak in omloopzin. Gedeelde randen liggen op de hartlijn van de roede."""
    l, rr, z, top = r["glas_m"]
    n = round((rr - l) / r["veld_m"])
    h = [z + (top - z) * p for p in r["hoogten"]]
    p = lambda i, j: (l + i * (rr - l) / (2 * n), h[j])
    for i in range(0, 2 * n, 2):
        yield [p(i, 0), p(i + 2, 0), p(i + 1, 1)]
        yield [p(i + 1, 2), p(i + 2, 3), p(i + 1, 4), p(i, 3)]
        yield [p(i + 1, 5), p(i + 2, 6), p(i, 6)]
    for j in (0, 3):
        for i in range(0, 2 * n + 1, 2):
            vak = [p(i, j)]
            if i < 2 * n:
                vak.extend([p(i + 1, j + 1), p(i + 1, j + 2)])
            vak.append(p(i, j + 3))
            if i:
                vak.extend([p(i - 1, j + 2), p(i - 1, j + 1)])
            yield vak


def verstek(vak, d, c):
    """Evenwijdige zijden op afstand d sluiten in elk knooppunt aan op hun bissectrice."""
    n = []
    for (x, y), (a, b) in zip(vak, vak[1:] + vak[:1]):
        l = hypot(a - x, b - y)
        n.append(((y - b) / l, (a - x) / l))
    for (x, y), (a, b), (u, v) in zip(vak, n[-1:] + n[:-1], n):
        s = d / (1 + a * u + b * v)
        yield (x + (a + u) * s, y + (b + v) * s, c)


def mantel(K, ringen, mat):
    for p, q in zip(ringen, ringen[1:]):
        for i in range(len(p)):
            K.vlak([p[i - 1], p[i], q[i], q[i - 1]], mat)


def bouw(K, r, buiten, ring, u, achter, web):
    w = r["rand_m"]
    breed, diep = r["roede_m"]
    # De ruit blijft in de bestaande sponning. De kop komt 10 mm vóór het oude aansluitvlak.
    kop = -r["terug_m"] + 0.010
    rug = kop - diep
    glas = rug - 0.002
    vlak = lambda rand, c: [(*p, c) for p in rand]
    mantel(K, [vlak(buiten, 0), vlak(buiten, u), vlak(ring(w + 0.05), u),
               vlak(ring(w), u - 0.03), vlak(ring(w), kop - 0.018)], "hardsteen")
    mantel(K, [vlak(ring(w), rug), vlak(ring(w), achter)], "baksteen")
    # Buitenste profiel c-d, schouder van 18 mm en een 12 mm dikke rug.
    om = [(0, kop), (0.0055, kop), (breed / 2, kop - 0.010), (breed / 2, kop - 0.018),
          (w, kop - 0.018), (w, rug), (0, rug)]
    mantel(K, [vlak(ring(d), c) for d, c in om[::-1]], "gietijzer")
    # Binnenprofiel. De schuine kop verloopt van 11 naar 26 mm, de staart van 11 naar 7 mm.
    profiel = [(0, kop), (0.0055, kop), (breed / 2, kop - 0.010), (breed / 2, kop - 0.015),
               (0.0055, kop - 0.015), (0.0035, rug), (0, rug)]
    if web:
        profiel = [(0, kop), (breed / 2, kop), (breed / 2, rug), (0, rug)]
    for vak in vakken(r):
        mantel(K, [list(verstek(vak, d, c)) for d, c in profiel], "gietijzer")
    # Aanname voor de glasoplegging langs de binnenrand, 2 mm. Geen tweede glasvlak.
    mantel(K, [vlak(ring(0), rug), vlak(ring(0), glas)], "gietijzer")
    K.vlak(vlak(ring(0), glas), "glas")
