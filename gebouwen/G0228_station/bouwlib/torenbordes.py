"""A4-02. De vrije sector op het gewelfplan 3211, gesloten richting dak en gaanderij."""
import math
from .geo import Stelsel
from .hoge_spil import HOEK, HOUT, LICHT, IJZER, SPIL, R, punt


def bouw(B, m, x, y, h, op):
    begin, eind = HOEK[-1] % 360, HOEK[-18] % 360
    assert (begin, eind) == (121, 59)
    n = 12 if B.rijk else 7
    kern, rand, onder = SPIL - .002, R + .009, h - .058
    def p(r, a, z):
        return punt(x, y, r, a, z)
    def as_(a):
        # De lokale x-as van dit stelsel wijst van de spil naar de muur.
        return Stelsel((x, y, 0), punt(0, 0, 1, a-90, 0))
    def regel(s, mat, r0, r1, laag, hoog, dikte):
        B.sdoos(s, mat, r0, r1, laag, hoog, -.5*dikte, .5*dikte, rug=True)
    # Vijf uitwaaierende planken. De kleine velling blijft onderdeel van de vloer.
    lijn = [(begin,h)]
    for k in range(5):
        hoek = begin - (begin-eind)*(k+1)/5
        lijn.append((hoek + 6.2,h))
        if k<4 and B.rijk:
            lijn.extend(((hoek+.14,h), (hoek,h-.002), (hoek-.14,h)))
        else:
            lijn.append((hoek,h))
    for (a,za), (b,zb) in zip(lijn, lijn[1:]):
        B.vlak(HOUT, [p(kern,a,za), p(kern,b,zb), p(rand,b,zb), p(rand,a,za)])
        B.vlak(LICHT, [p(kern,a,onder), p(rand,a,onder), p(rand,b,onder), p(kern,b,onder)])
    B.vlak(HOUT, [p(kern,begin,onder), p(kern,begin,h), p(rand,begin,h), p(rand,begin,onder)])
    B.vlak(LICHT, [p(kern,begin,h-op-.052), p(kern,begin,onder),
                   p(rand,begin,onder), p(rand,begin,h-op-.052)])
    B.vlak(HOUT, [p(kern,eind,onder), p(rand,eind,onder), p(rand,eind,h), p(kern,eind,h)])
    if B.rijk:
        B.staaf(HOUT, p(kern,begin,h-.018), p(R,begin,h-.018), .017, 10)
    # Radiale schenkels onder de plaat met een ijzeren schoenenpaar op de spil.
    for a in (begin-6, eind+6):
        s = as_(a)
        regel(s, HOUT, .138, R+.004, onder-.116, onder, .062)
        regel(s, IJZER, .074, .138, onder-.116, onder, .062)
        if B.rijk:
            regel(s, IJZER, .079, .179, onder-.124, onder-.116, .072)
    if not m.get("bordeshek", True):
        return

    # De buitenregel loopt door vanaf de laatste ring van de stijgende leuning.
    plaats = eind + 3
    h0 = h+.860-.45*op
    vorig = None
    stappen = 14 if B.rijk else 8
    for i in range(stappen+1):
        a = begin + (plaats-begin)*i/stappen
        z = h0 + (h+.860-h0)*min(i/(.3*stappen), 1)
        ring = [p(.818+.026*math.cos(2*math.pi*j/n), a, z+.026*math.sin(2*math.pi*j/n))
                for j in range(n)]
        if vorig:
            for j in range(n):
                B.vlak(HOUT, [vorig[j-1], vorig[j], ring[j], ring[j-1]])
        vorig = ring
    # Afneembaar eindhek op de open rand, ruim binnen de dag van het ronde trappenhuis.
    s = as_(plaats)
    regel(s, HOUT, .073, .796, h+.801, h+.842, .048)
    regel(s, HOUT, .073, .796, h+.842, h+.883, .066)
    regel(s, IJZER, .081, .796, h+.067, h+.093, .032)
    for i in range(7):
        r = .140 + .097*i
        u,v,_ = p(r, plaats, h)
        B.paal(IJZER, u, v, h+.091, h+.806, .0085, n)
        if B.rijk:
            for z in (h+.093, h+.773):
                B.paal(IJZER, u, v, z, z+.028, .0165, n)
                B.ring(IJZER, u, v, .0085, z, .0165, z, n)
                B.ring(IJZER, u, v, .0165, z+.028, .0085, z+.028, n)
    u,v,_ = p(.818, plaats, h)
    B.paal(HOUT, u, v, h, h+.922, .043, n)
    B.schijf(HOUT, u, v, .043, h+.922, n)
    for z, r, mat in ((0,.058,IJZER),(.099,.053,HOUT),(.741,.053,HOUT),(.885,.048,HOUT)):
        B.paal(mat, u, v, h+z, h+z+.028, r, n)
        B.ring(mat, u, v, .043, h+z, r, h+z, n)
        B.ring(mat, u, v, r, h+z+.028, .043, h+z+.028, n)
