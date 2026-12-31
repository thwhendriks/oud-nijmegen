"""E5.3 · vlakke zeefdruk, zonder lettertype of ingesloten foto."""
from math import cos, sin, tau

from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt


def ovaal(x, y, a, b, n):
    return [(x + a*cos(i*tau/n), y + b*sin(i*tau/n)) for i in range(n)]


def pad(n, *ankers):
    """Eindpunt, of twee raakpunten en een eindpunt van een kubische boog."""
    uit = []
    for p in ankers:
        if len(p) == 2:
            uit.append(p)
            continue
        x, y = uit[-1]
        for j in range(1, n+1):
            t = j/n
            s = 1-t
            uit.append(tuple(s**3*a + 3*s*s*t*b + 3*s*t*t*c + t**3*d
                             for a,b,c,d in zip((x,y), p[:2], p[2:4], p[4:])))
    return uit


def telefoon(rijk):
    """GN8177/78. Contourknopen bijgelezen op de zijruit van NG-2018-490,
    Commons Telephone booth (the Netherlands) img.03, naar 1020 x 300.
    Nulpunt linksboven. Geen typografische vervanging van de twee e's en o's.
    """
    n = 8 if rijk else 4
    t = pad(n, (17,144),(30,144),(30,124),(56,102),(56,144),(85,144),
            (85,172),(56,172),(56,242),(56,256,64,263,78,263),
            (78,291),(49,291,30,275,30,246),(30,172),(17,172))
    e = pad(n, (135,229),(144,257,181,269,203,244),(224,265),
            (181,314,100,286,100,214),(100,171,132,139,174,139),
            (218,139,251,176,246,229))
    oog = pad(n, (134,200),(146,162,198,161,211,200))
    f = pad(n, (492,289),(492,172),(486,172),(486,142),(492,142),
            (492,117),(492,67,566,63,566,118),(538,118),
            (538,107,522,107,522,118),(522,142),(552,142),
            (552,172),(522,172),(522,289))
    boog = pad(n, (894,289),(894,141),(921,141),(925,147),
               (963,124,1007,154,1007,194),(1007,289),(979,289),
               (979,196),(979,160,925,160,925,196),(925,289))
    vormen = [t,e,oog,[(273,76),(302,76),(302,291),(273,291)],
              [(x+226,y) for x,y in e],[(x+226,y) for x,y in oog],f]
    for x in (639,801):
        vormen += [ovaal(x,214,73,75,n*4),ovaal(x,214,41,42,n*4)]
    return vormen + [boog]


def druk(lussen):
    """Eén sluitende driehoeksverdeling inclusief de binnenogen.
    Het aantal overlappende contouren bepaalt de kleur van ieder vakje.
    """
    punten, randen, vakken = [], [], []
    for lus in lussen:
        rij = list(range(len(punten), len(punten)+len(lus)))
        punten.extend(Vector(p) for p in lus)
        randen.extend(zip(rij, rij[1:]+rij[:1]))
        vakken.append(rij)
    v, _, f, _, _, lagen = delaunay_2d_cdt(punten, randen, vakken, 1, .0001)
    return [(len(ids) % 2, [tuple(v[i]) for i in face]) for ids,face in zip(lagen,f)]


def band(rijk):
    return druk([[(0,0),(1020,0),(1020,300),(0,300)]] + telefoon(rijk))


def bijschrift():
    """Kleine neventekst op de deurruit, naar de museumopstelling (C)."""
    ringen = [ovaal(5,5,5,5,24), ovaal(5,5,3,3,24)]
    stok = [(0,-4),(2,-4),(2,10),(0,10)]
    p = lambda *a: pad(5,*a)
    n = p((0,10),(0,0),(2,0),(2,.6),(5,-1,9,0,9,4),(9,10),
          (7,10),(7,4),(7,1,2,1,2,4),(2,10))
    m = p((0,10),(0,0),(2,0),(2,.6),(3,-.4,6,-.4,7,1.3),
          (10,-1,14,0,14,4),(14,10),(12,10),(12,4),(12,1,8,1,8,4),
          (8,10),(6,10),(6,4),(6,1,2,1,2,4),(2,10))
    tekens = {
        'o': ringen, 'l': [stok],
        'g': [p((8,1),(8,0),(10,0),(10,10),(10,15,4,17,1,13),(2.6,11.8),
                (5,14,8,13,8,10),(8,9),(4,12,0,9,0,5),(0,1.7,3,-.6,6,.22),(7,.5)),
              ringen[1]],
        'n':[n], 'm':[m],
        'k':[[(0,10),(0,-4),(2,-4),(2,4),(6,0),(8.7,0),(4,4.7),(9,10),(6.3,10),(2,5.6),(2,10)]],
        'r':[p((0,0),(2,0),(2,1),(3,.2,4,0,5.5,0),(5.5,2),
               (3,2,2,3,2,5),(2,10),(0,10))],
        't':[[(0,0),(1,0),(1,-1.5),(3,-3),(3,0),(5,0),(5,2),(3,2),
              (3,7),(4,8),(5,8),(5,10),(3,10),(1,8),(1,2),(0,2)]],
        'e':[[(x/15-100/15,(y-139)/15) for x,y in lijn] for lijn in telefoon(False)[1:3]]}
    tekens['a'] = [p((8,1),(8,0),(10,0),(10,10),(8,10),(8,9),
                     (4,12,0,9,0,5),(0,1.7,3,-.6,6,.22),(7,.5)),ringen[1]]
    x = 0
    for letter in 'ook telegrammen':
        if letter == ' ':
            x += 3
            continue
        s = .48 if x < 18 else 1.
        for inkt, driehoek in druk(tekens[letter]):
            if inkt:
                yield [(x+u*s, (10-v)*s) for u,v in driehoek]
        x += s*(max(u for lus in tekens[letter] for u,v in lus)+1.55)
