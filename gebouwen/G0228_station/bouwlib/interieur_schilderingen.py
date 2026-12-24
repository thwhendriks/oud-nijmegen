"""B1.2.1 Schilderingen in de bovenzone: acht nissen van de kopwanden en het wapenveld naast de voorgevel.

Plaats en maat staan in interieur.toml [schilderingen] en [kopwanden]. De beelden zijn eigen werk en staan in
texturen/schilderingen/, met het script dat ze tekent.
"""
from math import cos, radians, sin
from .geo import Stelsel
from .interieur_inrichting import kolommen, segment, strook
from .interieur_materialen import schildering


def schilderingen(B, p):
    w, m = p.data["schilderingen"], p.data["kopwanden"]
    los = w["los_m"][0 if B.detail == 1 else 1]
    _, bodem, geboorte, kruin = m["nis_m"]
    B.kies("schilderingen")
    for kant, x, n in (("zuid", p.l+m["vlak_m"], 1), ("noord", p.h-m["vlak_m"], -1)):
        st = Stelsel((x, 0, 0), (n, 0, 0))
        for beeld, (hart, breed) in zip(w[kant], m["nissen_m"]):
            if not beeld:
                continue
            u = hart*st.u.y
            veld(B, st, beeld, (u-breed/2, u+breed/2), p.z+bodem, p.z+geboorte, p.z+kruin, los,
                 (u-breed/2, u+breed/2, p.z+bodem, p.z+kruin))
    for x in p.assen:
        wangnis(B, p, x, w, los)


def veld(B, st, beeld, breed, bodem, geboorte, kruin, d, kader):
    """Vlak in de vorm van de nis, tot aan de rand van het beeld. kader is de plaats van het hele beeld: links, rechts, onder, boven.

    Is de nis breder dan het beeld, dan blijft daar de muur zichtbaar, zoals naast het wapen op F65729."""
    l, r = breed
    a, b, laag, hoog = kader
    mat = schildering(beeld, st.p(a, laag, d), st.p(b, laag, d), st.p(a, hoog, d))
    B.vlak(mat, [st.p(min(max(u, a), b), min(max(h, laag), hoog), d) for u, h in [(l, bodem), (r, bodem), *segment(l, r, geboorte, kruin, 8)]])


def wangnis(B, p, x, w, los):
    """Zijmuur van het risaliet boven de lijst, met een ondiepe nis (959-3211, F65731 en F65729)."""
    naar_midden = -1 if x > 0 else 1
    st = Stelsel((x+naar_midden*(p.data["gaanderij"]["vakken"]["muur_m"]/2-.003), 0, 0), (naar_midden, 0, 0))
    q, z = w["wang"], p.z

    def lijn(ys, hoogten):
        l, r = sorted(y*st.u.y for y in ys)
        bodem, geboorte, kruin = (z+h for h in hoogten)
        return [(l, bodem), *segment(l, r, geboorte, kruin, 8)[::-1], (r, bodem)]

    B.kies("hal")
    voor, rug = lijn(q["opening_m"], q["opening_hoog_m"]), lijn(q["rug_m"], q["rug_hoog_m"])
    onder, top = z+p.data["bogen"]["lijst_m"][0]+.02, z+q["top_m"]
    strook(B, st, "kalk", voor, 0, rug, -q["diep_m"])
    B.vlak("kalk", [st.p(*voor[0], 0), st.p(*voor[-1], 0), st.p(*rug[-1], -q["diep_m"]), st.p(*rug[0], -q["diep_m"])])
    kolommen(B, st, "kalk", voor[1:-1], top, 0)
    B.vlak("kalk", [st.p(*v, -q["diep_m"]) for v in [rug[0], rug[-1], *rug[-2:0:-1]]])
    # De neg aan het plein loopt door tot de voorgevel. Aan de andere kant begint de nis tegen het muurstuk.
    a, b = sorted((q["eind_m"]*st.u.y, q["opening_m"][1]*st.u.y))
    B.sdoos(st, "kalk", a, b, onder, top, -q["dik_m"], 0)
    B.vlak("kalk", [st.p(voor[0][0], onder), st.p(voor[-1][0], onder), st.p(*voor[-1]), st.p(*voor[0])])
    B.kies("betimmering")
    for laag, hoog in q["banden_m"]:
        B.vlak("steen", [st.p(u, z+h, .004) for u, h in ((a, laag), (b, laag), (b, hoog), (a, hoog))])
        # De lagen lopen de hoek om, over de dagkant van de nis (F65729).
        u, v = (q[k][1]*st.u.y for k in ("opening_m", "rug_m"))
        s = 1 if v > u else -1
        B.vlak("steen", [st.p(k+s*.004, z+h, d) for k, h, d in ((u, laag, .004), (v, laag, -q["diep_m"]), (v, hoog, -q["diep_m"]), (u, hoog, .004))][::s])
    l, r = voor[0][0], voor[-1][0]
    pijl = q["opening_hoog_m"][2]-q["opening_hoog_m"][1]
    straal = ((r-l)**2/4+pijl**2)/2/pijl
    hart = ((l+r)/2, z+q["opening_hoog_m"][2]-straal)
    half, lang, *graden = q["blok"]
    for g in graden:
        B.vlak("steen", [st.p(*punt(hart, straal+t, g+k), .004) for k, t in ((half, 0), (half, lang), (-half, lang), (-half, 0))])
    if naar_midden < 0:
        B.kies("schilderingen")
        c, breed, laag, hoog = q["beeld_m"]
        u = c*st.u.y
        veld(B, st, q["beeld"], (rug[0][0], rug[-1][0]), rug[0][1], z+q["rug_hoog_m"][1], z+q["rug_hoog_m"][2], los-q["diep_m"],
             (u-breed/2, u+breed/2, z+laag, z+hoog))


def punt(hart, straal, graden):
    return hart[0]+straal*sin(radians(graden)), hart[1]+straal*cos(radians(graden))
