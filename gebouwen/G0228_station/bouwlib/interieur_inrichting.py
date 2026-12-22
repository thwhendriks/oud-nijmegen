"""Windvang, plaatsbewijzen en wachtkamer. Sierprofielen zijn invulling C."""
from math import acos, cos, hypot, pi, sin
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
    from math import acos, cos, hypot, pi, sin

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


def segment(l, r, aanzet, top, n=10):
    """Cirkelboog van rechts naar links door de twee geboorten en de kruin."""
    hart, half, hoog = (l+r)/2, (r-l)/2, top-aanzet
    straal = (half*half+hoog*hoog)/2/hoog
    a = acos((straal-hoog)/straal)
    return [(hart+straal*sin(a-2*a*k/n), top-straal+straal*cos(a-2*a*k/n)) for k in range(n+1)]


def omtrek(l, r, voet, aanzet, top, knik):
    """Opening met een boog in vijftien punten, linksom vanaf de rechtergeboorte."""
    return segment(l, r, aanzet, top)+[(l, knik), (l, voet), (r, voet), (r, knik)]


def nissen(B, st, lengte, vloer, dek, gaten, m, grenzen):
    """De lange wanden van 959-3210. Elke opening staat tussen de punten van twee wandpijlers.

    Vanaf het wandvlak loopt een schuine dagkant naar het glas en vandaar een negge naar
    het glas van de gebouwde gevel. Die negge mag scheef zijn: de gevel (A1.3) staat tot
    0,3 m naast de plattegrond. Geeft de openingen terug: l, r, omtrek, diepte, soort, lichten.
    """
    n, uit = m["negge_m"], []
    tegel = vloer+m["tegel_m"]
    for links, rechts, rand, d in gaten:
        x = st.p((links+rechts)/2, 0).x
        voet, top = min(z for _, z in rand), max(z for _, z in rand)
        laag = voet < vloer+2
        hart, breed, *rest = min(m["laag" if laag else "hoog"], key=lambda o: abs(o[0]-x))
        soort, lichten = rest if laag else ("hoog", 2)
        u = (hart-st.o.x)*st.u.x
        l, r = u-breed/2, u+breed/2
        aanzet = max(z for v, z in rand if v == links)
        if len(rand) == 13:
            boog = rand[:11]
        else:
            boog = [((links+rechts)/2+(rechts-links)/2*cos(pi*k/10), top) for k in range(11)]
        # Het buitenglas in dezelfde vijftien punten.
        knik = voet+(aanzet-voet)*.4
        buiten = boog+[(links, knik), (links, voet), (rechts, voet), (rechts, knik)]
        onder = voet
        if laag:
            voet = vloer+(m["raam_m"][0] if soort == "raam" else 0)
            aanzet, top = (vloer+h for h in m[soort+"_m"][-2:])
            onder, knik = vloer, tegel
        else:
            aanzet = top-m["hoog_boog_m"]
        diep = max(d+.02, -m[{"hoog": "hoog_glas_m", "deur": "deur_glas_m", "raam": "glas_m"}[soort]])
        ringen = [(omtrek(l-n, r+n, onder, aanzet, top+n, knik), 0),
                  (omtrek(l-n/2, r+n/2, onder, aanzet, top+n/2, knik), diep*.5),
                  (omtrek(l, r, onder, aanzet, top, knik), diep)]
        glas = omtrek(l, r, voet, aanzet, top, max(knik, voet+.01))
        uit.append((l, r, glas, diep, soort, lichten, ringen, buiten, d))

    def strook(a, da, b, db, mat):
        for i, (p, q) in enumerate(zip(a, a[1:]+a[:1])):
            s, t = b[i], b[(i+1) % len(b)]
            stof = mat[0] if i < 11 or i == 14 else mat[1]
            if stof and p != q:
                B.vlak(stof, [st.p(*p, da), st.p(*q, da), st.p(*t, db), st.p(*s, db)])

    grenzen = sorted(set(grenzen) | {u for o in uit for u in (o[6][0][0][10][0], o[6][0][0][0][0])})
    for u, v in zip(grenzen, grenzen[1:]):
        z = vloer
        for o in sorted(uit, key=lambda o: o[6][0][0][12][1]):
            rand = o[6][0][0]
            if rand[10][0]-1e-6 <= u and v <= rand[0][0]+1e-6:
                if rand[12][1]-z > .001:
                    B.vlak("kalk", [st.p(u, z), st.p(v, z), st.p(v, rand[12][1]), st.p(u, rand[12][1])])
                z = max(q[1] for q in rand)
        B.vlak("kalk", [st.p(u, z), st.p(v, z), st.p(v, dek((u+v)/2)), st.p(u, dek((u+v)/2))])
    for l, r, glas, diep, soort, lichten, ringen, buiten, d in uit:
        rand = ringen[0][0]
        kruin = max(z for _, z in rand)
        for p, q in zip(rand[:10], rand[1:11]):
            B.vlak("kalk", [st.p(*q), st.p(*p)]+[st.p(u, kruin) for u, z in (p, q) if z < kruin-.0001])
        for (a, da), (b, db), mat in zip(ringen, ringen[1:], ("kalk", "snijwerk")):
            strook(a, da, b, db, (mat, "voet" if soort != "hoog" else "steen"))
        strook(glas, diep, buiten, d, ("kalk", "voet"))
        B.vlak("matglas", [st.p(*q, diep) for q in glas])
    # Sluit de sprong naar de wang van het risaliet of naar de kopwand: die eindigen op de wanddikte van [hal].
    for u, s in ((0, 1), (lengte, -1)):
        if m["vlak_m"] < 0 or abs(st.p(u, 0).x) < m["muurzuil_m"][1]:
            hoek = [st.p(u, vloer), st.p(u, vloer, -m["vlak_m"]), st.p(u, dek(u), -m["vlak_m"]), st.p(u, dek(u))]
            B.vlak("kalk", hoek[::-s])
    print(f"lange wand: {len(uit)} openingen bij {tuple(round(v, 2) for v in st.o)}")
    return [o[:6] for o in uit]


def raamwerk(B, st, l, r, voet, boog, d, koppen, stijl, stap):
    """Stenen stijlen met een boogje boven elk licht en windijzers (F33161, F65729, 959-3206).

    boog = geboorte en kruin van de opening, of None onder een tussendorpel. koppen = per licht
    de geboorte en de kruin van zijn eigen boogje.
    """
    rand, voor = .03, d+.1
    breed = (r-l-2*rand-(len(koppen)-1)*stijl)/len(koppen)
    vakken = [(l+rand+i*(breed+stijl), l+rand+i*(breed+stijl)+breed) for i in range(len(koppen))]
    if boog:
        hart, straal = (l+r)/2, ((r-l)**2/4+(boog[1]-boog[0])**2)/2/(boog[1]-boog[0])

    def kruin(u):
        return boog[1]-straal+max(0, straal*straal-(u-hart)**2)**.5+.008

    def streep(u, v, a, b):
        B.vlak("ijzer", [st.p(u, a, d+.014), st.p(v, a, d+.014), st.p(v, b, d+.014), st.p(u, b, d+.014)])

    for (a, b), (laag, top) in zip(vakken, koppen):
        n = max(1, round((laag-voet)/stap))
        for i in range(n+1):
            streep(a, b, voet+(laag-voet)*i/n-.011, voet+(laag-voet)*i/n+.011)
        streep(a, a+.028, voet, laag)
        streep(b-.028, b, voet, laag)
        if boog:
            # Het veld boven het licht, met de dagkant van het boogje.
            kop = segment(a, b, laag, top, 6)
            for (u, x), (v, y) in zip(kop, kop[1:]):
                B.vlak("snijwerk", [st.p(v, y, voor), st.p(u, x, voor), st.p(u, kruin(u), voor), st.p(v, kruin(v), voor)])
                B.vlak("snijwerk", [st.p(v, y, d), st.p(u, x, d), st.p(u, x, voor), st.p(v, y, voor)])
    grenzen = [l, *(u for vak in vakken for u in vak), r]
    toppen = [k[0] for k in koppen]
    for i, (a, b) in enumerate(zip(grenzen[::2], grenzen[1::2])):
        top = min(toppen[max(0, i-1):i+1])
        B.sdoos(st, "snijwerk", a, b, voet, top, d, voor)
        if boog:
            links, rechts = (toppen[max(0, i-1)], toppen[min(i, len(toppen)-1)])
            B.vlak("snijwerk", [st.p(a, top, voor), st.p(b, top, voor), st.p(b, kruin(b), voor), st.p(a, kruin(a), voor)])
            # Buitenkant van het raamwerk, anders kijk je langs de boog naar buiten.
            if i == 0:
                B.vlak("snijwerk", [st.p(a, top, d), st.p(a, top, voor), st.p(a, kruin(a), voor), st.p(a, kruin(a), d)])
            if i == len(koppen):
                B.vlak("snijwerk", [st.p(b, top, voor), st.p(b, top, d), st.p(b, kruin(b), d), st.p(b, kruin(b), voor)])
            # Naast een hoger licht loopt de stijl door tot de geboorte van dat boogje.
            if links > top:
                B.vlak("snijwerk", [st.p(a, top, d), st.p(a, top, voor), st.p(a, links, voor), st.p(a, links, d)])
            if rechts > top:
                B.vlak("snijwerk", [st.p(b, top, voor), st.p(b, top, d), st.p(b, rechts, d), st.p(b, rechts, voor)])


def pleindeur(B, st, l, r, z, d, hoog, kroonlijst):
    """Dubbele deur met per vleugel twee smalle ruiten van 0,9 m tot onder de kroon (F65729)."""
    st = Stelsel(st.p(0, 0, d), st.n)
    hart, vleugel = (l+r)/2, (r-l)/2
    ruit = (vleugel-.31)/2
    B.sdoos(st, "eiken", l, r, z, z+.9, 0, .06)
    for a, b in ((1.17, 1.25), (hoog-.4, hoog-.33), (hoog-.05, hoog+.02)):
        B.sdoos(st, "eiken", l, r, z+a, z+b, 0, .055)
    for s in (-1, 1):
        for u, b in ((.06, .12), (.12+ruit+.035, .07), (vleugel-.06, .12)):
            u = hart+s*u
            B.sdoos(st, "eiken", u-b/2, u+b/2, z+.9, z+hoog, 0, .06)
        for k in (.12+ruit/2, .19+ruit*1.5):
            u = hart+s*k
            B.sdoos(st, "lijst", u-ruit/2, u+ruit/2, z+.2, z+.78, .06, .078)
        # De buitenste bovenruit heeft een afgeschuinde hoek (F33161, 959-3205).
        u, x = hart+s*(vleugel-.12), z+hoog-.05
        B.vlak("eiken", [st.p(u, x, .05), st.p(u-s*.1, x, .05), st.p(u, x-.1, .05)][::s])
        B.staaf("messing", st.p(hart+s*.07, z+.98, .1), st.p(hart+s*.07, z+1.22, .1), .016, 4)
    B.sdoos(st, "eiken", l, r, z+hoog, z+kroonlijst-.14, 0, .08)
    B.sdoos(st, "lijst", l, r, z+kroonlijst-.15, z+kroonlijst-.06, 0, .13)
    B.sdoos(st, "eiken", l, r, z+kroonlijst-.06, z+kroonlijst, 0, .17)


def console(B, st, u, b, z, stam, eind, maten):
    """Kraagstuk op de stam: een voluut onder de voorboog en een hangende geribde knop (F65729)."""
    hart, straal, boven, laag, knop = maten
    v = eind-straal
    pad = [(stam, hart-straal-.1), (stam+(v-stam)*.55, hart-straal-.1),
           (stam+(v-stam)*.62, hart-straal-.03)]
    pad += [(v+straal*sin(pi*k/8), hart-straal*cos(pi*k/8)) for k in range(6)]
    pad += [(v+straal*.93, hart+straal*.38), (eind-.09, hart+straal*.92), (eind-.09, hart+straal*1.15),
            (eind-.01, hart+straal*1.4), (eind-.01, boven), (stam, boven)]
    zij = [[st.p(u+s*b/2, z+h, d) for d, h in pad] for s in (-1, 1)]
    B.vlak("steen", zij[0])
    B.vlak("steen", zij[1][::-1])
    for i in range(len(pad)):
        j = (i+1) % len(pad)
        B.vlak("steen", [zij[0][i], zij[1][i], zij[1][j], zij[0][j]])
    for s in (-1, 1):
        # Twee treden in de zijkant geven de windingen van de voluut.
        for w, dik in ((.72, .014), (.3, .03)):
            krans = [(straal*w*cos(pi*k/5), straal*w*sin(pi*k/5)) for k in range(10)]
            voor = [st.p(u+s*(b/2+dik), z+hart+y, v+x) for x, y in krans]
            rug = [st.p(u+s*b/2, z+hart+y, v+x) for x, y in krans]
            B.vlak("steen", voor[::-s])
            for i in range(10):
                j = (i+1) % 10
                B.vlak("steen", [rug[i], rug[j], voor[j], voor[i]][::-s])
    B.sdoos(st, "steen", u-b/2-.03, u+b/2+.03, z+boven-.05, z+boven, stam-.02, eind+.02, rug=True)
    x, y, _ = st.p(u, 0, stam+.15)
    h = knop-laag
    draai(B, x, y, z+laag, [(0, .012, "steen"), (.1*h, .05, "steen"), (.2*h, .045, "steen"),
                            (.45*h, .135, "steen"), (.8*h, .165, "steen"), (h, .13, "steen")], 8)
    B.sdoos(st, "steen", u-.17, u+.17, z+knop-.02, z+hart-straal-.09, stam-.02, stam+.3, rug=True)


def voorboog(B, st, l, r, grens, gewelf, z, voor, boven, m):
    """Gemetselde boog onder de rand van de gaanderij, met een tongewelfje tot de wand."""
    aanzet, kruin, lijst = (z+h for h in m["boog_m"])
    hart, half, hoog = (l+r)/2, (r-l)/2, kruin-aanzet
    band, blok = m["boogband_m"], m["boogblok_m"]
    rug = voor-m["voorboog_diep_m"]
    n = 12

    def punt(a, t, d):
        c = cos(a)
        ruimte = grens[1]-hart if c > 0 else hart-grens[0]
        if abs(c) > .01:
            t = min(t, ruimte/abs(c)-half)
        return st.p(hart+(half+t)*c, min(aanzet+(hoog+t)*sin(a), boven), d)

    for i in range(n):
        a, b = pi*i/n, pi*(i+1)/n
        B.vlak("steen", [punt(a, 0, voor), punt(a, band, voor), punt(b, band, voor), punt(b, 0, voor)])
        B.vlak("steen", [punt(a, 0, rug), punt(a, 0, voor), punt(b, 0, voor), punt(b, 0, rug)])
        B.vlak("steen", [punt(b, 0, rug), punt(b, .1, rug), punt(a, .1, rug), punt(a, 0, rug)])
        # Het profiel op een derde van de band.
        B.vlak("steen", [punt(a, .1, voor+.028), punt(a, .15, voor+.028),
                         punt(b, .15, voor+.028), punt(b, .1, voor+.028)])
        B.vlak("steen", [punt(a, .1, voor), punt(a, .1, voor+.028), punt(b, .1, voor+.028), punt(b, .1, voor)])
        B.vlak("steen", [punt(b, .15, voor), punt(b, .15, voor+.028), punt(a, .15, voor+.028), punt(a, .15, voor)])
        p, q = punt(a, band, voor), punt(b, band, voor)
        if (p-q).to_2d().length > .001:
            B.vlak("kalk", [p, (*p.xy, boven), (*q.xy, boven), q])
    for a in (45, 67, 90, 113, 135):
        a, w = a*pi/180, .13/(half+band)
        B.hex("steen", [punt(a-w, .15, voor), punt(a-w, blok, voor), punt(a+w, blok, voor), punt(a+w, .15, voor)],
              [punt(a-w, .15, voor+.015), punt(a-w, blok, voor+.015),
               punt(a+w, blok, voor+.015), punt(a+w, .15, voor+.015)], rug=False)
    # Tongewelfje op de lijst van de schotten, tussen de voorboog en de wand.
    l, r = gewelf
    pad = [((l+r)/2+(r-l)/2*cos(pi*i/n), lijst+(kruin+.06-lijst)*sin(pi*i/n)) for i in range(n+1)]
    for p, q in zip(pad, pad[1:]):
        B.vlak("kalk", [st.p(*p, 0), st.p(*p, rug), st.p(*q, rug), st.p(*q, 0)])


def wandpijlers(B, p, st, lengte, gaten, m, lijst, rand):
    """Kruisvormige pijlers met console, die de voorbogen onder de gaanderij dragen."""
    z, boven = p.z, lijst-.2
    voor = rand-.02
    achterkant = voor-m["voorboog_diep_m"]
    impost = z+m["boog_m"][2]

    def plaats(x):
        return (x-st.o.x)*st.u.x

    # hart, afstand tot de voorboog, grens van de boogvelden, afstand tot het tongewelfje
    dragers = [(0, .06, 0, .05), (lengte, .06, lengte, .05)]
    for x, b, diep in m["stammen"]:
        u = plaats(x)
        if not 0 < u < lengte:
            continue
        dragers.append((u, .17, u, m["schot_m"]/2-.01))
        B.sdoos(st, "steen", u-b/2, u+b/2, z, impost, -.01, diep)
        voet, helling = m["stamplint_m"]
        e = m["stamplint_uit_m"]
        B.sdoos(st, "steen", u-b/2-e, u+b/2+e, z, z+voet, -.01, diep+e)
        B.sdoos(st, "steen", u-b/2-e/2, u+b/2+e/2, z+voet, z+helling, -.01, diep+e/2)
        console(B, st, u, b, z, diep, voor, m["console_m"])
        # De stam boven de gaanderij steekt op 959-3211 nog 0,1 m uit.
        b, diep = m["gaanderijstam_m"]
        B.sdoos(st, "kalk", u-b/2, u+b/2, lijst, p.top-.02, -.01, diep)
        for laag, hoog in m["hoge_banden_m"]:
            if z+laag > lijst:
                B.sdoos(st, "steen", u-b/2-.006, u+b/2+.006, z+laag, z+hoog, -.01, diep+.006)
    a, b, diep = m["muurzuil_m"]
    half = (b-a)/2
    for s, as_ in zip((-1, 1), p.assen):
        u, u0, u1 = (plaats(x) for x in (as_, s*a, s*b))
        if -.2 < u < lengte+.2:
            u0, u1 = sorted((u0, u1))
            dragers.append((u, .45, u, .255))
            # De korte muur naar de muurzuil: pleister en tegels, alleen het eind is van steen.
            # Aan het plein loopt de muur naar de middenbeuk door als zijmuur van het risaliet, zonder
            # stenen eind (F65729). Die hoort bij B1.5; dit deel blijft er 1,5 cm achter.
            if st.n.y > 0:
                u0, u1 = sorted((plaats(s*(a+.03)), plaats(s*b)))
            eind = diep-.17
            B.sdoos(st, "kalk", u0, u1, z, impost, -.15, eind)
            B.sdoos(st, "steen", u0-.012, u1+.012, z, z+m["boog_m"][0], eind, diep)
            for laag, hoog, stof, uit in [(0, m["plint_m"], "voet", m["plint_uit_m"]),
                    (m["plint_m"], m["tegel_m"]-m["lijst_m"], "ruitjes", .008),
                    (m["tegel_m"]-m["lijst_m"], m["tegel_m"], "voet", .04),
                    *[(*band, "steen", .006) for band in m["banden_m"]]]:
                B.sdoos(st, stof, u0-uit, u1+uit, z+laag, z+hoog, -.1, eind)
    schot = m["schot_m"]/2
    top = z+m["console_m"][2]
    if st.n.y > 0:
        # De pleinwand loopt per zijbeuk van de kopwand tot de muurzuil.
        dragers = [q for q in dragers if q[1] != .06 or abs(st.p(q[0], 0).x) > m["stammen"][-1][0]]
    for u, ruim, _, _ in dragers:
        if ruim == .06:
            # In de hoek met de kopwand draagt een vlakke kraagsteen de boog (C).
            a, b = max(0, u-.1), min(lengte, u+.1)
            B.sdoos(st, "steen", a, b, top-.32, z+m["boog_m"][0], 0, voor, rug=True)
            B.sdoos(st, "kalk", a+.03 if u else a, b-.03 if not u else b, z+m["boog_m"][0], impost, 0, achterkant)
            B.sdoos(st, "steen", a, b, impost-.1, impost, 0, achterkant)
        elif ruim == .17:
            B.sdoos(st, "steen", u-ruim, u+ruim, top-.01, z+m["boog_m"][0], achterkant, voor)
            B.sdoos(st, "kalk", u-schot, u+schot, top-.01, impost, 0, achterkant)
            B.sdoos(st, "steen", u-schot-.035, u+schot+.035, impost-.1, impost, 0, achterkant)
        else:
            a, b = u-half-.035, u+half+.035
            if st.n.y > 0:
                # Aan het plein ligt de kant van de middenbeuk achter de zijmuur van het risaliet.
                binnen = p.assen[1]-m["muurzuil_m"][0]-.026
                a, b = (u-binnen, b) if abs(st.p(b, 0).x) > abs(st.p(a, 0).x) else (a, u+binnen)
            B.sdoos(st, "steen", a, b, impost-.1, impost, 0, achterkant)
    dragers.sort()
    for (u, a, k, e), (v, b, h, f) in zip(dragers, dragers[1:]):
        voorboog(B, st, u+a, v-b, (k, h), (u+e, v-f), z, voor, boven, m)


def langewand(B, p, st, lengte, gaten, m, lijst):
    """Tegels, banden, deuren en ramen van de lange wanden, met de wandpijlers ervoor."""
    z, n = p.z, m["negge_m"]
    tegel, plint, uit = m["tegel_m"], m["plint_m"], m["plint_uit_m"]

    def boogblokken(l, r, aanzet, top, d):
        """Vijf donkere blokken in de lichte boog om de opening (F33161)."""
        wand, binnen = segment(l-n, r+n, aanzet, top+n), segment(l-n/2, r+n/2, aanzet, top+n/2)
        half, hoog = (r-l)/2+n, top+n-aanzet
        midden = ((l+r)/2, top+n-(half*half+hoog*hoog)/2/hoog)

        def op(ring, t):
            # Op de veelhoek van omtrek(), dan ligt het blok strak op de dagkant.
            i = min(9, int(t))
            return tuple(p+(q-p)*(t-i) for p, q in zip(ring[i], ring[i+1]))

        def uit(p, lang):
            x, y = p[0]-midden[0], p[1]-midden[1]
            k = lang/hypot(x, y)
            return p[0]+x*k, p[1]+y*k

        for a, b in ((1.55, 2.7), (4.35, 5.65), (7.3, 8.45)):
            punten = [a, *range(int(a)+1, int(b)+1), b]
            for t, v in zip(punten, punten[1:]):
                p, q = op(wand, t), op(wand, v)
                B.vlak("steen", [st.p(*w, .012) for w in (p, uit(p, m["blok_m"]), uit(q, m["blok_m"]), q)])
                B.vlak("steen", [st.p(*op(binnen, t), d/2+.012), st.p(*p, .012), st.p(*q, .012), st.p(*op(binnen, v), d/2+.012)])
        # De onderste twee staan op de band en sluiten schuin aan op de boog.
        band = z+m["banden_m"][-1][1]
        for i, s in ((0, 1), (10, -1)):
            p = wand[i]
            q = uit(p, m["blok_m"])
            u = p[0]+s*.25
            boven = p[1]+(q[1]-p[1])*.25/abs(q[0]-p[0])
            hoek = [st.p(p[0], min(band, p[1]), .012), st.p(u, min(band, p[1]), .012), st.p(u, boven, .012), st.p(*p, .012)]
            B.vlak("steen", hoek[::s])
            if p[1]-band > .01:
                k = binnen[i][0]
                hoek = [st.p(k, band, d/2+.012), st.p(p[0], band, .012), st.p(*p, .012), st.p(k, p[1], d/2+.012)]
                B.vlak("steen", hoek[::s])

    laag = sorted((o for o in gaten if o[4] != "hoog"), key=lambda o: o[0])
    hoog = sorted((o for o in gaten if o[4] == "hoog"), key=lambda o: o[0])
    for l, r, glas, d, soort, lichten in gaten:
        voet, aanzet, top = glas[12][1], glas[0][1], glas[5][1]
        if soort == "hoog":
            koppen = [[top-h for h in m["hoog_kop_m"]]]*2
        else:
            zij, midden = ([z+h for h in kop] for kop in m["koppen_m"][str(lichten)])
            koppen = [zij, midden, zij] if lichten == 3 else [zij]*2
            boogblokken(l, r, aanzet, top, d)
        if soort == "raam":
            onder, boven = (z+h for h in m["raam_m"][1:3])
            raamwerk(B, st, l, r, voet, None, d, [(onder, onder)]*lichten, m["stijl_m"], .39)
            raamwerk(B, st, l, r, boven, (aanzet, top), d, koppen, m["stijl_m"], .39)
            B.sdoos(st, "steen", l, r, onder, boven, d, d+.115)
            # Borstwering met tegels in de nis, 0,12 m achter het wandvlak.
            a, b, w = l-n/2, r+n/2, -.12
            B.sdoos(st, "voet", a, b, z, z+plint, d, w+uit)
            B.sdoos(st, "ruitjes", a, b, z+plint, voet-.18, d, w)
            B.sdoos(st, "steen", a, b, voet-.18, voet-.05, d, w+.012)
            B.sdoos(st, "voet", a, b, voet-.05, voet, d, w+.035)
        elif soort == "deur":
            hoogte, kroonlijst = m["deur_m"][:2]
            pleindeur(B, st, l, r, z, d, hoogte, kroonlijst)
            raamwerk(B, st, l, r, z+kroonlijst, (aanzet, top), d, koppen, m["stijl_m"], .39)
        else:
            raamwerk(B, st, l, r, voet, (aanzet, top), d, koppen, m["stijl_m"], .75)
            B.sdoos(st, "steen", l-n, r+n, voet-.1, voet, d, .03)

    def damvlak(rij, a, b, mat, d, dagkant=True):
        # Alleen op de dammen tussen de openingen, met een korte slag de dagkant in.
        begin = 0
        for l, r, glas, diep, *_ in [*rij, (lengte+n, lengte+n, None, 0)]:
            if l-n-begin > .02:
                B.vlak(mat, [st.p(begin, a, d), st.p(l-n, a, d), st.p(l-n, b, d), st.p(begin, b, d)])
            if glas and dagkant:
                for u, s in ((l, 1), (r, -1)):
                    hoek = [st.p(u-s*n, a, d), st.p(u-s*n/2+s*.004, a, diep/2+d)]
                    hoek += [(*hoek[1].xy, b), (*hoek[0].xy, b)]
                    B.vlak(mat, hoek[::s])
            begin = r+n

    for a, b in m["banden_m"]:
        damvlak(laag, z+a, z+b, "steen", .006)
    for a, b in m["hoge_banden_m"]:
        if z+a > lijst:
            damvlak(hoog, z+a, z+b, "steen", .006)
    damvlak(laag, z+plint, z+tegel-m["lijst_m"], "ruitjes", .012, False)
    begin = 0
    for l, r in [(o[0]-n, o[1]+n) for o in laag]+[(lengte, lengte)]:
        if l-begin > .02:
            B.sdoos(st, "voet", begin, l, z, z+plint, -.01, uit)
            B.sdoos(st, "voet", begin, l, z+tegel-m["lijst_m"], z+tegel, -.01, .04)
        begin = r


def wandwerk(B, p, st, lengte, gaten, naam, nissen=None):
    """Alle stijlen, boogjes en wandstroken afzetten op de werkelijke neggen."""
    from .interieur_bogen import boog
    z = p.z if naam == "hal" else p.wz
    B.kies("betimmering" if naam == "hal" else "buffet")
    laag = []
    openingen = gaten
    gaten = [o[:4] for o in gaten]
    for l, r, rand, d in [] if nissen else gaten:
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
    if not laag and gaten and not nissen:
        # Enkel hoog zijraam in de wang van het tochtportaal.
        for mat, a, b in (("voet", 0, .18), ("ruitjes", .18, 1.25), ("steen", 1.25, 1.34)):
            B.sdoos(st, mat, 0, lengte, z+a, z+b, -.01, .05)
        return
    if not laag and not nissen:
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
        if nissen:
            # De rand blijft op zijn plaats; het wandvlak ligt op de maat van 959-3210.
            diepte -= nissen["vlak_m"]
            langewand(B, p, st, lengte, openingen, nissen, lijst)
            wandpijlers(B, p, st, lengte, openingen, nissen, lijst, diepte)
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
        if nissen:
            return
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
