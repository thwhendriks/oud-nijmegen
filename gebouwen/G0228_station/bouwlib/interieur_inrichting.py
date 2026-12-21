"""Windvang, plaatsbewijzen en wachtkamer. Sierprofielen zijn invulling C."""
from math import cos, sin, pi
from .geo import Stelsel
from .interieur_bureau import windvang, loketten
from .interieur_ramen import tweelicht, hek
from .interieur_bogen import zuil, draai


def paneel(B, st, u, b, z, h, d=0, mat="eiken"):
    B.sdoos(st, mat, u-b/2, u+b/2, z, z+h, d-.055, d, rug=True)
    for s in (-1, 1):
        a = u+s*(b/2-.035)
        B.sdoos(st, "lijst", a-.035, a+.035, z, z+h, d, d+.036)
    for zz in (z, z+h-.07):
        B.sdoos(st, "lijst", u-b/2, u+b/2, zz, zz+.07, d, d+.036)


def glasdeur(B, st, u, b, z, h, doorzicht=False):
    for s in (-1, 1):
        a = u+s*b*.25
        paneel(B, st, a, b/2, z, h*.26)
        if not doorzicht:
            B.sdoos(st, "ruit", a-b*.25, a+b*.25, z+h*.26, z+h, -.07, -.05)
        for k in (-1, 0, 1):
            t = a+k*(b*.25-.03)
            B.sdoos(st, "eiken", t-.029, t+.029, z+h*.26, z+h, -.08, .045, rug=True)
        for f in (.26, .63, .75, .99):
            B.sdoos(st, "lijst", a-b*.25, a+b*.25, z+h*f-.04, z+h*f+.04, -.08, .05, rug=True)
        a -= s*b*.175
        B.staaf("messing", st.p(a, z+.96, .08), st.p(a, z+1.23, .08), .02, 6)


def kroon(B, st, l, r, z):
    for h, d, mat in [(-.12, .09, "lijst"), (-.04, .13, "eiken"), (.065, .18, "lijst")]:
        B.sdoos(st, mat, l-d, r+d, z+h, z+h+.085, -.1, d, rug=True)
    n = int((r-l)/.134)
    for i in range(n):
        u = l+(r-l)*(i+.5)/n
        B.sdoos(st, "eiken", u-.035, u+.035, z-.12, z-.04, .08, .135)


def bank(B, st, u, z, b):
    for j in range(5):
        d = j*.099
        B.sdoos(st, "lijst", u, u+b, z+.42, z+.47, d, d+.09, rug=True)
    for x in (u+.16, u+b-.16):
        for d in (.035, .395):
            B.sdoos(st, "eiken", x-.042, x+.042, z, z+.42, d, d+.07, rug=True)
        for d in (0, .48):
            B.staaf("lijst", st.p(x, z, d), st.p(x, z+.42, .48-d), .04)


def wachtkamer(B, p):
    B.kies("buffet")
    l, r, v, a, z = p.wl, p.wr, p.wv, p.wa-1.1, p.wz
    top = p.wtop-.38
    breed = r-l
    for f in (-.5, .5):
        x = (l+r)/2+f*p.data["wachtkamer"]["assen_x_m"]
        for k in (-.5, .5):
            zuil(B, x, (v+p.wa)/2+k*p.data["wachtkamer"]["assen_y_m"], z, top-z, .194, True)
        B.doos("eiken", x-.21, v, top, x+.21, a, p.wtop)
        B.doos("lijst", x-.24, v, top-.04, x+.24, a, top+.04)
    for i in range(24):
        y = v+(a-v)*(i+.5)/24
        B.doos("lijst", l, y-.045, p.wtop-.11, r, y+.045, p.wtop)
    st = Stelsel((0, a, 0), (0, -1, 0))
    for k in range(3):
        x = l+breed*(k+.5)/3
        b = p.w["raam_breedte_m"]*.64
        glasdeur(B, st, x, 2*b, z, p.w["raam_geboorte_m"]-z, True)
        for s in (-1, 1):
            B.sdoos(st, "kalk", x+s*b, x+s*breed/6, z, p.wtop, -.12, 0, rug=True)
            B.sdoos(st, "lijst", x+s*b-.087, x+s*b+.087, z, top-.79, 0, .119)
        B.sdoos(st, "kalk", x-b, x+b, p.w["raam_geboorte_m"], p.wtop, -.12, 0)
        kroon(B, st, x-b, x+b, p.w["raam_geboorte_m"])
    st = Stelsel((r, a, 0), (-1, 0, 0))
    st2 = Stelsel((l, v, 0), (1, 0, 0))
    for s in (st, st2):
        for i in range(15):
            b = (p.wa-v)/15
            paneel(B, s, b*(i+.5)-(p.wa-a if s == st else 0), b, z, 1.45, .08, "room")
        B.sdoos(s, "lijst", 0, a-v, z+1.43, z+1.51, 0, .16)
    bank(B, st, a-v-2.95, z, 2.85)
    bank(B, st2, 1, z, a-v-2)
    h = p.data["loketten"]["blad_m"]
    for i in range(7):
        paneel(B, st, .35+(i+.5)*.57, .57, z, h, 1.12, "room")
    B.sdoos(st, "marmer", .24, 4.45, z+h, z+h+.065, 0, 1.23, rug=True)
    B.sdoos(st, "ruit", .55, 4.2, z+h, z+2.67, .18, .22)
    for i in range(5):
        B.sdoos(st, "eiken", .5, 4.25, z+h+.38*i, z+h+.06+.38*i, .215, .42, rug=True)
    for u in (.52, 1.6, 2.76, 4.2):
        B.sdoos(st, "lijst", u-.06, u+.06, z+h, z+2.72, .22, .43)
    kroon(B, st, .48, 4.3, z+2.72)
    for u in (2.18, 5.26):
        paneel(B, st, u, .49, z+3.06, 1.14, .04, "inkt")


def wijzerplaat(B, st, u, z, r, d):
    """Doorschijnende wijzerplaat in het ronde venster (F33161): natuurstenen rand in de wand,
    twee ijzeren ringen met de uren ertussen en een ster in het midden. Met twaalf medaillons."""
    from math import cos, sin, pi

    def ring(mat, r0, r1, diep, n=48):
        for k in range(n):
            a, b = 2*pi*k/n, 2*pi*(k+1)/n
            B.vlak(mat, [st.p(u+r0*cos(a), z+r0*sin(a), diep), st.p(u+r1*cos(a), z+r1*sin(a), diep),
                         st.p(u+r1*cos(b), z+r1*sin(b), diep), st.p(u+r0*cos(b), z+r0*sin(b), diep)])

    ring("steen", r, r+.2, .012)
    ring("snijwerk", r+.2, r+.27, .03)
    # De buitenzijde is leesbaar vanaf het plein. In F33161 staat I links van XII.
    g = d+.022
    ring("ijzer", r*.968, r, g)
    ring("ijzer", r*.514, r*.535, g)
    ring("ijzer", r*.067, r*.111, g)
    uren = ("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")
    for h, tekst in enumerate(uren):
        a = pi/2+pi*h/6
        def punt(t, v):
            return st.p(u+r*(v*cos(a)-t*sin(a)), z+r*(v*sin(a)+t*cos(a)), g+.003)
        for j in range(24):
            b, c = pi*j/12, pi*(j+1)/12
            B.vlak("ijzer", [punt(w*cos(t), .744+w*sin(t)) for w, t in
                             ((.141, b), (.16, b), (.16, c), (.141, c))])
        B.staaf("ijzer", punt(.137, .51), punt(.258, .961), .009*r, 6)
        for j, letter in enumerate(tekst):
            x = (j-(len(tekst)-1)/2)*.054
            benen = {"I": [(0, 0)], "X": [(-.022, .022), (.022, -.022)],
                     "V": [(-.022, 0), (.022, 0)]}[letter]
            for boven, onder in benen:
                B.staaf("ijzer", punt(x+boven, .83), punt(x+onder, .657), .009*r, 6)
        w = .051 if h%2 == 0 else .024
        B.vlak("ijzer", [punt(-w, .081), punt(0, .508), punt(w, .081)])


def wandwerk(B, p, st, lengte, gaten, naam):
    """Alle stijlen, boogjes en wandstroken afzetten op de werkelijke neggen."""
    from .interieur_bogen import boog
    z = p.z if naam == "hal" else p.wz
    B.kies("betimmering" if naam == "hal" else "buffet")
    laag = []
    for l, r, rand, d in gaten:
        hart = (l+r)/2
        voet = min(z for x, z in rand)
        top = max(z for x, z in rand)
        aanzet = max(z for x, z in rand if x == l)
        deur = voet <= z+.001
        if voet < z+2:
            laag.append((l, r, voet, top))
        if len(rand) > 20:
            # ronde opening: de doorschijnende wijzerplaat van F33161
            wijzerplaat(B, st, hart, (voet+top)/2, (r-l)/2, d)
            continue
        if deur:
            perron = st.n.y < -.9
            h = p.perron["deur_hoogte_m"] if perron else p.m["deur_hoogte_m"]
            deurhoogte = min(aanzet-voet, h)
            glasdeur(B, st, hart, r-l, z, deurhoogte+voet-z, True)
            if aanzet > voet+deurhoogte+.15:
                tweelicht(B, st, l, r, voet+deurhoogte, aanzet, top, d)
        else:
            B.sdoos(st, "steen", l-.1, r+.1, voet-.124, voet, d+.01, .11, rug=True)
            # Bij de kopgevels eindigt het vleugeldak in de negge.
            # Schuif het hele binnenkozijn daar tot op het pleistervlak.
            zij = naam == "hal" and abs(st.n.x) > .99
            bovenlicht = naam == "hal" and z+2 < voet < z+4.5
            tweelicht(B, st, l, r, voet, aanzet, top, max(d, -.031) if zij else d,
                      aantal=3 if bovenlicht else 1 if zij else 2)
        begin = B.merk()
        if top-aanzet > .01:
            boog(B, st, hart, aanzet, (r-l)/2, top-aanzet, .135, .065, n=12)
        else:
            B.sdoos(st, "steen", l-.08, r+.08, top, top+.115, -.01, .088)
        if naam == "hal" and abs(st.n.x) > .99:
            # De vleugeldaken eindigen ín deze muur. Beperk de achterzijde
            # van het sierprofiel tot het pleistervlak, buiten de negge.
            B.knip(begin, st.o, -st.n)

    if naam == "wachtkamer":
        return
    if not laag and gaten:
        # Enkel hoog zijraam in de wang van het tochtportaal.
        for mat, a, b in (("voet", 0, .18), ("ruitjes", .18, 1.25), ("steen", 1.25, 1.34)):
            B.sdoos(st, mat, 0, lengte, z+a, z+b, -.01, .05)
        return
    if not laag:
        # Blinde arcade aan de kopwand. Dienstdeuren naar ZN36252.
        n = 6
        stap = lengte/n
        for i in range(n):
            u = (i+.5)*stap
            boog(B, st, u, z+4.18, stap*.448, stap*.423, .213, .113, n=14)
            if i:
                x = stap*i
                B.sdoos(st, "steen", x-.14, x+.14, z, z+4.18, 0, .13)
                B.sdoos(st, "snijwerk", x-.215, x+.215, z+3.99, z+4.23, .1, .24)
            if i in (2, 3):
                b = p.m["deur_breedte_m"]*.78
                laag.append((u-b/2, u+b/2, z, z+2.55))
                paneel(B, st, u, b, z, 2.26, .119)
                for k in (-1, 1):
                    paneel(B, st, u+k*b/4, b*.46, z+.19, 1.87, .154)
                boog(B, st, u, z+2.26, b/2, .22, .14, .127, n=10)
            else:
                paneel(B, st, u, stap*.61, z+1.52, .99, .079, "papier")
                for k in range(7):
                    B.sdoos(st, "voet", u-.39, u+.38, z+1.73+.08*k,
                            z+1.74+.08*k, .079, .081)
        bank(B, st, .35, z, stap*1.6)
        # De blinde bogen op de kopwand lopen door boven de lijst (F65730).
        for i in range(n):
            u = (i+.5)*stap
            boog(B, st, u, p.top-1.67, stap*.441, 1.09, .187, .123, p.top-.23, 16)
            if i:
                zuil(B, *st.p(i*stap, z+5.77, .135)[:2], z+5.77, p.top-1.67-z-5.77, .132)
            hek(B, st, u, stap/2, z+5.77, .136, p.data["gaanderij"]["hek_m"])
        B.sdoos(st, "steen", 0, lengte, z+5.61, z+5.78, -.03, .29, True)
    else:
        # De galerij ligt onder de hoge vensters. De bovenlichten boven de deuren (F33161) liggen eronder.
        boven = min((min(z for x, z in rand) for l, r, rand, d in gaten
                     if min(z for x, z in rand) > z+4.5), default=p.top)
        lijst = boven-.14
        galerij = p.data["gaanderij"]
        diepte = galerij["voor_m" if st.n.y > 0 else "achter_m"]
        B.sdoos(st, "steen", 0, lengte, lijst-.205, lijst, -.01, diepte, rug=True)
        B.sdoos(st, "snijwerk", 0, lengte, lijst-.04, lijst+.05, diepte-.052, diepte+.04)
        B.sdoos(st, "steen", 0, lengte, lijst-.15, lijst-.112, diepte-.05, diepte+.032)
        for i in range(int(lengte/.094)):
            x = i*.094
            B.sdoos(st, "snijwerk", x, x+.053, lijst-.117, lijst-.038, diepte-.004, diepte+.022)
        ramen = sorted((l+r)/2 for l, r, rand, d in gaten if min(q[1] for q in rand) > z+4.5 and len(rand) <= 20)
        midden = any(len(rand) > 20 for _, _, rand, _ in gaten)
        randst = Stelsel(st.p(0, 0, diepte-.157), st.n)
        for i, u in enumerate(ramen):
            hoog = midden or (st.n.y < 0 and p.assen[0] < st.p(u, 0).x < p.assen[1])
            dek = (p.midtop if hoog else p.top)-.138
            geboorte = dek-(1.62 if hoog else 1.28)
            links = 0 if i == 0 else (u+ramen[i-1])/2
            rechts = lengte if i == len(ramen)-1 else (u+ramen[i+1])/2
            hek(B, st, u, min(u-links, rechts-u), lijst, diepte-.071, galerij["hek_m"])
            if geboorte-lijst > 1.27:
                boog(B, randst, (links+rechts)/2, geboorte, (rechts-links)/2-.142,
                     dek-geboorte-.211, .173, .157, dek, n=18)
                for x in ([links, rechts] if i == len(ramen)-1 else [links]):
                    x = max(.141, min(lengte-.141, x))
                    q = randst.p(x, lijst)
                    zuil(B, q.x, q.y, lijst, geboorte-lijst, galerij["stijl_m"]/2)
                    B.sdoos(randst, "steen", x-.155, x+.155, geboorte, dek, -.144, .144, True)
        B.sdoos(st, "steen", 0, lengte, lijst-.32, lijst-.2, -.01, .213, True)
        assen = sorted((l+r)/2 for l, r, voet, _ in laag)
        for i, u in enumerate(assen):
            b = min(u-.23, lengte-u-.23, (assen[1]-assen[0])/2)
            boog(B, st, u, lijst-1.42, b*.93, .997, .26, .138, lijst-.19, n=16)
            posities = [(u+assen[i-1])/2] if i else [u-b]
            if i == len(assen)-1:
                posities.append(u+b)
            for x in posities:
                B.sdoos(st, "steen", x-.14, x+.14, z, lijst-1.14, 0, .12)
                B.sdoos(st, "kalk", x-.176, x+.176, lijst-1.39, lijst-.19, -.01, .119)
                B.sdoos(st, "steen", x-.158, x+.158, lijst-1.39, lijst-1.12, 0, .183)
                B.sdoos(st, "snijwerk", x-.21, x+.21, lijst-1.59, lijst-1.37, 0, .2)
    for a, b, mat, uit in [(0, .18, "voet", .085), (.18, 1.25, "ruitjes", .042),
                           (1.25, 1.34, "steen", .075), (2.68, 2.81, "steen", .023),
                           (3.99, 4.12, "steen", .023), (5.66, 5.79, "steen", .024)]:
        start = 0
        for l, r, voet, top in sorted(laag):
            if voet < z+b and top > z+a:
                if l > start:
                    B.sdoos(st, mat, start, l, z+a, z+b, -.01, uit)
                start = r
        if start < lengte:
            B.sdoos(st, mat, start, lengte, z+a, z+b, -.01, uit)
