"""Kruisgewelven en ringvormige sluitstenen van blad 11 (HUA 959-3211)."""
from math import sin, cos, pi, sqrt
from .interieur_detail import metsel
from .interieur_bogen import draai


def rozet(B, x, y, z, diameter):
    """Gekerfde kelk met twaalf lobben en een afhangende knop, F65733."""
    r = diameter/2
    draai(B, x, y, z, [(h*r, w*r, "snijwerk") for h, w in [
          (-1.47, .01), (-1.41, .26), (-1.28, .36), (-1.17, .29), (-1.12, .43),
          (-1.03, .44), (-.98, .36), (-.63, .73), (-.47, .82), (-.46, 1),
          (-.31, 1.02), (-.25, .97), (-.19, 1.06), (0, 1.06)]], 32)
    for i in range(12):
        t = i*pi/6
        B.staaf("steen", (x+r*.34*cos(t), y+r*.34*sin(t), z-r*1.04),
                (x+r*.80*cos(t), y+r*.80*sin(t), z-r*.47), r*.114, 7)


def rib(B, punten, breedte):
    # Gekoppelde vormstenen met een doorgaande strekvoeg in de lengterichting.
    lagen = ["steen" if j%6 == 4 else "rib" for j in range(len(punten)-1)]
    metsel(B, punten, breedte/2, lagen, 12)


def veld(B, x0, x1, y0, y1, kruin, val, g):
    """Doorsnede van twee tongewelven. De naden zijn tevens de ribassen."""
    x, y = (x1+x0)/2, (y1+y0)/2
    dx, dy = (x1-x0)/2, (y1-y0)/2

    def punt(u, v):
        f = sqrt(max(0, 1-min(abs(u), abs(v))**2))
        return x+dx*u, y+dy*v, kruin-val*(1-f)

    n = 8 if B.detail == 1 else 12
    ts = [sin(i*pi/(2*n)) for i in range(n+1)]
    # Elke helft van een ton bestaat uit stroken evenwijdig aan haar as.
    for s in (-1, 1):
        for t in (-1, 1):
            rib(B, [punt(s*a, t*a) for a in ts], g["rib_m"])
            for i, a in enumerate(ts[:-1]):
                b = ts[i+1]
                for wissel in (False, True):
                    uv = [(a, a), (1, a), (1, b)]
                    if i < n-1:
                        uv.append((b, b))
                    if wissel:
                        uv = [(v, u) for u, v in reversed(uv)]
                    B.vlak("gewelfkalk", [punt(s*u, t*v) for u, v in uv][::-s*t])
    rozet(B, x, y, kruin, g["kleine_sluitsteen_m"])
    for s, t in ((1, 0), (0, 1)):
        rand = [punt(s+t*a, t+s*a) for a in [-a for a in ts[:0:-1]]+ts]
        rib(B, rand, g["gordel_m"])


def gewelf(B, p):
    B.kies("gewelf")
    g = p.data["gewelf"]
    kant = g["gordel_m"]/2+.01
    a, b = max(p.a+kant, p.assen[0]), min(p.b-kant, p.assen[1])
    ys = p.rijen
    hoge_kruin = p.midtop-.145
    lage_kruin = p.top-.154
    val = g["inzet_m"]
    # De gaanderij heeft een eigen zoldering buiten de rij ribben.
    for x0, x1 in ((p.l, a), (b, p.h)):
        for y0, y1 in ((p.d, ys[0]), (ys[-1], p.achter)):
            B.vlak("gewelfkalk", [(x0, y0, p.top), (x0, y1, p.top),
                                  (x1, y1, p.top), (x1, y0, p.top)])
    for i, (x0, x1) in enumerate(((p.l, a), (a, b), (b, p.h))):
        midden = i == 1
        kruin = hoge_kruin if midden else lage_kruin
        xm = (x0+x1)/2
        for j, (y0, y1) in enumerate(zip(ys, ys[1:])):
            for l, h in ((x0, xm), (xm, x1)):
                veld(B, l, h, y0, y1, kruin, val, g)
            if j:
                rozet(B, xm, y0, kruin-val, g["grote_sluitsteen_m"])
        if midden:
            # Twee extra vakken boven het portaal, tot de voorwand met wijzerplaat.
            links, rechts = p.a+p.kop, p.b-p.kop
            voor = p.v+p.data["gaanderij"]["voor_m"]
            # Kies boven het uurwerk een vlakkere aanzet om het glas vrij te houden.
            inval = min(val, max(.18, kruin-p.r["klok_hoogte_m"]-p.r["klok_straal_m"]-.21))
            for l, h in ((links, xm), (xm, rechts)):
                veld(B, l, h, voor, ys[0], kruin, inval, g)
                B.vlak("gewelfkalk", [(l, p.v, kruin), (l, voor, kruin),
                                      (h, voor, kruin), (h, p.v, kruin)])
            for x, u in ((a, links), (b, rechts)):
                B.vlak("gewelfkalk", [(u, p.d, p.top-.14), (u, ys[0], p.top-.14),
                                      (u, ys[0], kruin), (u, p.d, kruin)])
                B.vlak("gewelfkalk", [(u, p.d, p.top-.14), (x, p.d, p.top-.14),
                                      (x, ys[0], p.top-.14), (u, ys[0], p.top-.14)])
                B.vlak("gewelfkalk", [(u, p.d, p.top-.14), (x, p.d, p.top-.14),
                                      (x, p.d, kruin), (u, p.d, kruin)])
                B.vlak("gewelfkalk", [(x, ys[0], p.top), (u, ys[0], p.top),
                                      (u, ys[0], kruin), (x, ys[0], kruin)])
            rozet(B, xm, ys[0], kruin-val, g["grote_sluitsteen_m"])
            B.vlak("gewelfkalk", [(a, ys[-1], p.midtop), (a, p.achter, p.midtop),
                                  (b, p.achter, p.midtop), (b, ys[-1], p.midtop)])
        # Dicht de smalle boogvelden tussen de kruisribben en het dek.
        for l, h in ((x0, xm), (xm, x1)):
            for y in (ys[0], ys[-1]):
                if midden and y == ys[0]:
                    continue
                boven = p.midtop if midden else p.top
                for j in range(24):
                    rand = []
                    for k in (j, j+1):
                        t = pi*k/24
                        rand.append(((l+h+(h-l)*cos(t))/2, y, kruin-val*(1-sin(t))))
                    q, r = rand
                    B.vlak("gewelfkalk", [q, r, (*r[:2], boven), (*q[:2], boven)])
    # Een kraagsteen vangt de bundels op bij de muur en de scheibogen.
    # De tussenliggende ribben boven de vrije ruimte dragen een hangknop.
    for x in (p.l, a, b, p.h):
        for y in ys:
            r = g["kleine_sluitsteen_m"]/2
            z = lage_kruin-val
            draai(B, x, y, z, [(h*r, w*r, "snijwerk") for h, w in
                  [(-1.32, .06), (-1.24, .45), (-.93, .47), (-.55, .91),
                   (-.28, 1.16), (-.25, 1.29), (.02, 1.29), (.14, 1.18)]], 24)
    # De schildmuur kijkt aan beide kanten naar de middenbeuk: links naar +x, rechts naar -x.
    for x, zuil, om in zip((a, b), p.assen, (1, -1)):
        # Het verschil tussen de as van de boog en de binnenzijde van de
        # schildmuur wordt overbrugd door de deksteen op het boogfries.
        B.doos("steen", min(x, zuil)-.145, ys[0], p.top-.27,
               max(x, zuil)+.145, ys[-1], p.top-.115)
        for y, muur in ((ys[0], p.d), (ys[-1], p.achter)):
            kant = om if muur > y else -om
            B.vlak("gewelfkalk", [(x, y, p.top-.185), (x, muur, p.top-.185),
                                  (x, muur, hoge_kruin), (x, y, hoge_kruin)][::kant])
        for y0, y1 in zip(ys, ys[1:]):
            for j in range(24):
                def rand(k):
                    t = pi*k/24
                    return (x, (y0+y1+(y1-y0)*cos(t))/2, hoge_kruin-val*(1-sin(t)))
                q, r = rand(j), rand(j+1)
                B.vlak("gewelfkalk", [q, r, (*r[:2], p.top-.12), (*q[:2], p.top-.12)][::om])
