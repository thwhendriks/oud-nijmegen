"""Windvang, plaatsbewijzen en wachtkamer. Sierprofielen zijn invulling C."""
from math import acos, cos, hypot, pi, sin
from .geo import Stelsel, houtrichting
from . import makkum
from .reisgoed import weegschaal, bagagetafel
from math import acos
from mathutils import Vector
from .interieur_detail import buis as sierbuis, metsel
from .interieur_bureau import windvang, loketten
from .interieur_ramen import tweelicht
from .interieur_voorbogen import bogenrij, console, voluutconsole
from .interieur_bogen import draai, gestreept
from .perrongevel import haldeur_van_binnen
from .pleinramen import drielichtglas
from .pleindeuren import binnenkozijn, contour, deur_van, halkozijn
from .uurwerk import ONDERSTE_UREN
from mathutils import Vector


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


def automaat(B, p, m):
    """B1-06. Kast uit ZN36252. Vorm uiterlijk 1913, product en voortbestaan onbekend.

    In deze lokale assen loopt u naar het plein. De afdruk moet eerst gespiegeld
    worden. Een licht venster met segmentboog, etiket, knop en sleuf. Geen tekst
    leesbaar. Profilering, diepte en metaalsoort zijn een invulling C.
    """
    breed, diep, hoog = m["kast_m"]
    st = Stelsel((p.assen[1]-m["voor_zuil_m"], p.voor, p.z), (-1, 0, 0))
    fijn = B.detail == 2 and B.rijk
    n = 24 if fijn else 10

    def boog(l, r, laag, top, pijl):
        # Dezelfde cirkel als de oude kast, nu ook voor het lichtvlak.
        b = (r-l)/2
        straal = (b*b+pijl*pijl)/(2*pijl)
        return [(l, laag), (r, laag)] + [
            ((l+r)/2+x, top-straal+(straal*straal-x*x)**.5)
            for x in (b-2*b*i/n for i in range(n+1))]

    def profiel(mat, sneden, voor=True, rug=False):
        # Volledige achterplaat, ook bij gebogen contouren met meer dan vier punten.
        lagen = [[st.p(u, h, d) for u, h in rand] for rand, d in sneden]
        if rug:
            B.vlak(mat, lagen[0][::-1])
        for a, b in zip(lagen, lagen[1:]):
            for i in range(len(a)):
                B.vlak(mat, [a[i-1], a[i], b[i], b[i-1]])
        if voor:
            B.vlak(mat, lagen[-1])

    def kast(inzet):
        b = breed/2-inzet
        return boog(-b, b, .070+inzet, hoog-inzet, .085)
    # Steile vouw. Ook naast de boog blijft de hoek aan de plaat groter
    # dan de 0,72 rad van polijst(). Zo loopt de glans niet het front op.
    profiel("inkt", [(kast(.004), -diep), (kast(0), .006-diep),
                      (kast(0), -.0075), (kast(.005), 0)], rug=True)
    if fijn:
        profiel("ijzer", [(kast(.007), 0), (kast(.008), .0015),
                           (kast(.010), .0015), (kast(.011), 0)], voor=False)
    b = breed/2
    B.sdoos(st, "ijzer", -b-.006, b+.006, 0, .057, -diep, .007, rug=True)
    B.sdoos(st, "inkt", -b-.005, b+.005, .057, .070, -diep, .006, rug=True)

    (l, r, laag, top), etiket = m["voorkant"]["papier"]
    def venster(uit):
        return boog(l-uit, r+uit, laag-uit, top+uit, m["venster_pijl_m"])
    profiel("ijzer", [(venster(.012), 0), (venster(.009), .008),
                       (venster(.003), .008), (venster(0), .004)], voor=False)
    B.vlak("papier", [st.p(u, h, .004) for u, h in venster(0)])
    l, r, laag, top = etiket
    B.sdoos(st, "papier", l, r, laag, top, 0, .001)

    knop, sleuf = m["voorkant"]["staal"]
    l, r, laag, top = knop
    def rond(straal):
        return [((l+r)/2+straal*cos(a), (laag+top)/2+straal*sin(a))
                for a in (2*pi*k/n for k in range(n))]
    straal = min(r-l, top-laag)/2
    profiel("ijzer", [(rond(straal+.007), 0), (rond(straal+.004), .006),
                       (rond(straal*.65), .006)], voor=False)
    profiel("staal", [(rond(straal*.65), .006), (rond(straal*.65), .017),
                       (rond(straal), .023), (rond(straal), .030),
                       (rond(straal*.82), .035), (rond(straal*.42), .037)])
    l, r, laag, top = sleuf
    def opening(inzet):
        a, b, u, v = l+inzet, r-inzet, laag+inzet, top-inzet
        return [(a, u+.004), (a+.004, u), (b-.004, u), (b, u+.004),
                (b, v-.004), (b-.004, v), (a+.004, v), (a, v-.004)]
    profiel("staal", [(opening(0), 0), (opening(.003), .007),
                       (opening(.012), .007), (opening(.014), .004)], voor=False)
    # Het donkere vlak van de kast blijft zichtbaar op de bodem van de sleuf.
    profiel("ijzer", [(opening(.014), .004), (opening(.014), 0)], voor=False)


def geleidehekken(B, p, m):
    """Proefopstelling C. Geen bewijs voor deze positie, vorm of dit aantal.

    Gebruik het losse Nijmeegse rijhek B1.7.7 met behoud van maat en materiaal.
    Eén verplaatsbaar paar per lijn. Verander de loketinstellingen niet.
    """
    from .plaatskaartenbureau.wachtrijhekken import Hek, vrij
    x, y = m["hart_m"]
    hoek = m["graden"]*pi/180
    g = p.data["loketten"]
    half = (g["beugel_breedte_m"]+m["vrij_m"])/2
    for kant in (-1, 1):
        def plek(e, d, z):
            a, b = e+kant*half, g["beugel_hart_m"]-d
            return Vector((x+a*cos(hoek)-b*sin(hoek), y+a*sin(hoek)+b*cos(hoek), p.z+z))
        vrij(Hek(B, plek), g)


def lessenaar(B, p, m):
    """Schrijflessenaar bij het linker hoekloket (ZN36252 en HUA 152534). Het blad loopt af naar de schrijver,
    die naar het loket kijkt."""
    z, hoek = p.z, m["hoek_graden"]*pi/180
    st = Stelsel((p.assen[0]+m["hart_vanaf_zuil_m"][0], p.na+m["hart_vanaf_zuil_m"][1], 0),
                 (-sin(hoek), -cos(hoek), 0))
    b, t = m["maat_m"][0]/2, m["maat_m"][1]/2
    voor, achter, bak = z+m["blad_m"][0], z+m["blad_m"][1], z+.76
    for x in (-b+.021, b-.021):
        for d in (-t+.021, t-.021):
            B.sdoos(st, "eiken", x-.016, x+.016, z, bak-.1, d-.016, d+.016)
            B.sdoos(st, "eiken", x-.021, x+.021, bak-.1, bak, d-.021, d+.021, True)
        B.sdoos(st, "eiken", x-.01, x+.01, z+.113, z+.14, -t+.037, t-.037, True)
    B.sdoos(st, "eiken", -b+.037, b-.037, z+.113, z+.14, -t+.011, -t+.031, True)
    B.hex("eiken", [st.p(-b, bak, -t), st.p(b, bak, -t), st.p(b, achter, -t), st.p(-b, achter, -t)],
          [st.p(-b, bak, t), st.p(b, bak, t), st.p(b, voor, t), st.p(-b, voor, t)])
    B.sdoos(st, "lijst", -b, b, z+.80, z+.83, t, t+.012)
    for x in (-b/2, b/2):
        B.sdoos(st, "lijst", x-b/2+.025, x+b/2-.025, z+.85, z+.985, t, t+.008)
    # Hellend blad, rondom iets groter dan de bak.
    u = b+.045
    onder = [st.p(-u, voor-.012, t+.04), st.p(u, voor-.012, t+.04), st.p(u, achter, -t+.02), st.p(-u, achter, -t+.02)]
    B.hex("marmer", onder, [q+Vector((0, 0, .022)) for q in onder])
    # Achterbord met lijst, twee stijltjes, een flauwe boog en een sluitsteen.
    B.sdoos(st, "eiken", -b+.03, b-.03, achter-.03, z+1.30, -t, -t+.018, True)
    B.sdoos(st, "lijst", -b+.02, b-.02, z+1.30, z+1.325, -t-.01, -t+.03, True)
    for x in (-b+.015, b-.015):
        B.sdoos(st, "eiken", x-.017, x+.017, achter-.03, z+1.41, -t-.012, -t+.024, True)
    n = 8
    boog = [((b-.045)*cos(pi*k/n), z+1.325+.095*sin(pi*k/n)) for k in range(n+1)]
    B.hex("eiken", [st.p(x, h, -t) for x, h in boog], [st.p(x, h, -t+.016) for x, h in boog])
    B.sdoos(st, "lijst", -.022, .022, z+1.325, z+1.435, -t-.006, -t+.024, True)


def losse_inrichting(B, p, alleen_controle=False):
    """Meubels van foto's van 1913 of eerder. Of ze er in 1935-1939 nog stonden is niet bekend: staat in
    interieur.toml bepaalt per meubel of het in het model komt."""
    m = p.data["betimmering"]
    if m["automaat"]["staat"]:
        automaat(B.kies("betimmering"), p, m["automaat"])
    for doorgang in m["kaartcontrole"].values():
        if doorgang["staat"]:
            geleidehekken(B.kies("betimmering"), p, doorgang)
    if alleen_controle:
        return
    B.kies("betimmering")
    if m["weegschaal"]["staat"]:
        weegschaal(B, p, m["weegschaal"])
    if m["bagagetafel"]["staat"]:
        bagagetafel(B, p, m["bagagetafel"], m["weegschaal"])
    if m["lessenaar"]["staat"]:
        lessenaar(B, p, m["lessenaar"])


def wachtkamer(B, p):
    """Wachtkamer derde klasse naar 959-3203 en F33162. De pleinwand en de zuidwand staan niet op de foto."""
    B.kies("buffet")
    begin = B.merk()
    k, w = p.data["wachtkamer"], p.data["buffet"]
    l, r, v, a, z = p.wl, p.wr, p.wv, p.wa, p.wz
    top, lam, deur = k["hoogte_m"], w["lambrisering"], w["deuren"]
    assen = [x+s for x, s in zip(deur["assen_m"], deur["schuif_m"], strict=True)]
    open_ = [min(p.perron["benedenzone"]["vleugel"]["open"], key=lambda q: abs(q[0]-l-x)) for x in assen]
    open_ = [abs(q[0]-l-x) < .5 and any(q[1:]) for q, x in zip(open_, assen)]
    for i in range(1, int((r-l)/k["vloerdeel_m"])+1):          # voegen tussen de vloerdelen, naar het perron toe
        x = l+i*k["vloerdeel_m"]
        from . import spiltrap
        spiltrap.plank(B,p,"planken_naad",x-.002,x+.002,v,a,z+.0024)
    for x in k["zuilen_x_m"]:
        for y in k["zuilen_y_m"]:
            wachtzuil(B, l+x, v+y, z, w["zuil"])
    wachtplafond(B, p, z)

    # perrongevel
    st = Stelsel((l, a, 0), (0, -1, 0))
    b, c, boven = deur["dagmaat_m"], deur["stijl_m"], deur["kader_m"][1]
    rand = [0]+[x+s*b for x in assen for s in (-1, 1)]+[r-l]
    for u0, u1 in zip(rand[::2], rand[1::2]):
        B.vlak("kalk", [st.p(u0, z), st.p(u1, z), st.p(u1, z+boven), st.p(u0, z+boven)])
    B.vlak("kalk", [st.p(0, z+boven), st.p(r-l, z+boven), st.p(r-l, z+top), st.p(0, z+top)])
    for x, los in zip(assen, open_):
        deurkader(B, st, x, z, deur)
        perrondeur(B, st, x, z, deur, los)
    pijler = lam["muurpijler_m"][0]/2+.03
    stukken = [0]
    for x in assen:
        stukken += [x-c, x+c]
    stukken.append(r-l)
    for u0, u1 in zip(stukken[::2], stukken[1::2]):
        delen = [u0, *(x+s*pijler for x in k["zuilen_x_m"] if u0 < x < u1 for s in (-1, 1)), u1]
        for q0, q1 in zip(delen[::2], delen[1::2]):
            if q1-q0 > .02:         # anders staat het kader tegen de pijler of de zuidwand
                lambris(B, st, q0, q1, z, lam)
    for x in k["zuilen_x_m"]:
        muurpijler(B, st, x, z, w, lam)
    leiding = w["leiding"]
    q0, q1 = (x+s*lam["muurpijler_m"][0]/2 for x, s in zip(k["zuilen_x_m"], (1, -1)))
    B.staaf("voet", st.p(q0, z+leiding["h_m"][0], .02), st.p(q1, z+leiding["h_m"][1], .02), .011, 6)
    q0, h1, h0 = leiding["tak_m"]
    q0 += deur["schuif_m"][1]                                   # de aftakking hangt boven de middelste deur
    B.staaf("voet", st.p(q0, z+h0, .02), st.p(q0, z+h1, .02), .011, 6)

    st = Stelsel((r, a, 0), (-1, 0, 0))
    noordwand(B, p, st, z, top)
    wachtbank(B, st, a-v, z, w["bank"])
    toonbank(B, p, z)

    # pleinwand en zuidwand: de lambrisering loopt door tot onder de vensters (C). De vensters komen uit de gebouwde
    # gevel; mist er een, dan ligt het binnenvlak niet achter het glas en is de wand ongemerkt dicht.
    def vensters(wand, assen):
        gaten = p.gaten["wachtkamer", wand]
        if len(gaten) != len(p.w[assen]):
            raise ValueError(f"Wachtkamer: {len(gaten)} van de {len(p.w[assen])} vensters uit {assen} gevonden")
        return [(links, rechts, min(h for _, h in rand)-z) for links, rechts, rand, _ in gaten]
    st = Stelsel((r, v, 0), (0, 1, 0))
    ramen = vensters(0, "assen_voor_m")
    delen = [0, *sorted(r-l-x+s*pijler for x in k["zuilen_x_m"] for s in (-1, 1)), r-l]
    for u0, u1 in zip(delen[::2], delen[1::2]):
        lambris(B, st, u0, u1, z, lam, 0, ramen)
    for x in k["zuilen_x_m"]:
        muurpijler(B, st, r-l-x, z, w, lam)
    st = Stelsel((l, v, 0), (1, 0, 0))
    lambris(B, st, 0, a-v, z, lam, 0, vensters(3, "assen_zij_diepte_m"))
    B.v[begin:] = houtrichting(B.v[begin:])


class Ronding:
    """Als Stelsel, maar op een cilinder: u langs de omtrek, d naar buiten. u=0 wijst naar -x."""
    def __init__(self, x, y, r):
        self.x, self.y, self.r = x, y, r

    def p(self, u, z, d=0):
        a = u/self.r
        return Vector((self.x-(self.r+d)*cos(a), self.y-(self.r+d)*sin(a), z))


def parel(B, mat, p, r):
    """Kleine kraal; in de kijker een achtvlak."""
    p = Vector(p)
    n, ringen = (4, ((0, 1),)) if B.detail == 1 else (10, ((-.81, .59), (-.31, .95), (.31, .95), (.81, .59)))
    rij = [[p+Vector((r*b*cos(k*2*pi/n), r*b*sin(k*2*pi/n), r*h)) for k in range(n)] for h, b in ringen]
    for k in range(n):
        B.vlak(mat, [p-Vector((0, 0, r)), rij[0][k], rij[0][k-1]])
        B.vlak(mat, [p+Vector((0, 0, r)), rij[-1][k-1], rij[-1][k]])
        for o, q in zip(rij, rij[1:]):
            B.vlak(mat, [o[k-1], o[k], q[k], q[k-1]])


def reliefblad(B, mat, punt, rijen, nerf=0):
    """Blad in laag reliëf. punt(e, h, r) = plaats; per rij hoogte, halve breedte en straal (of diepte).
    De rand valt terug, de lobben komen op. nerf = aantal ribben, bij een schelp."""
    if nerf and B.detail > 1:
        kolom = [(-1, -.014), *((-.86+1.72*k/(2*nerf), -.007 if k % 2 else .004) for k in range(2*nerf+1)), (1, -.014)]
    elif B.detail > 1:
        kolom = ((-1, -.014), (-.55, .006), (0, -.004), (.55, .006), (1, -.014))
    else:
        kolom = ((-1, -.014), (0, .004), (1, -.014))
    if B.detail > 1:                  # vloeiende omtrek door de gemeten punten
        fijner = []
        for i in range(len(rijen)-1):
            a, b, c, e = (rijen[max(0, min(len(rijen)-1, i+j))] for j in (-1, 0, 1, 2))
            for f in (0, .25, .5, .75):
                fijner.append([(2*q+(r-p)*f+(2*p-5*q+4*r-s)*f*f+(3*q-p-3*r+s)*f**3)/2 for p, q, r, s in zip(a, b, c, e)])
        rijen = [(h, max(b, .002), r) for h, b, r in fijner+[rijen[-1]]]
    rij = [[punt(k*b, h, r+d) for k, d in kolom] for h, b, r in rijen]
    for o, q in zip(rij, rij[1:]):
        for j in range(len(kolom)-1):
            B.vlak(mat, [o[j], o[j+1], q[j+1], q[j]])


def wachtzuil(B, x, y, z, w):
    """Gietijzeren zuil van F33162. De vier grote bladen staan op de diagonalen.
    Kapiteel, liggers en balken zijn bijna zwart op de foto; "inkt" is hier de donkere verf."""
    fijn = B.detail > 1
    n, b = (32 if fijn else 12), w["blad"]
    ring16 = fijn and B.rijk and not getattr(B, "web", False)
    if ring16:
        from .beelden import sieraad16
        from .perron.staal import beeld, zet
        from mathutils import Matrix
        beeld(B, "room", "sieraad16", sieraad16.vorm)
        sleutel = f"buffet.sieraad16_{round(x*1000)}_{round(y*1000)}"
        zet(B, sleutel, "sieraad16", Matrix.Translation((x, y, z)))

        def klasse16(objs):
            objs[sleutel]["betrouwbaarheid"] = "C"

        B.na_objecten.append(klasse16)


    def om(a):                        # plaats rond de zuil, e langs de omtrek vanaf hoek a
        return lambda e, h, r: Vector((x+r*cos(a+e/r), y+r*sin(a+e/r), z+h))

    for deel, mat in (("sokkel", "steen"), ("band", "voet"), ("kraal", "room"), ("kraag", "room"),
                      ("ringvoet", "room"), ("ring", "room"), ("ringkop", "room"), ("krans", "inkt")):
        if ring16 and deel in ("ringvoet", "ring", "ringkop"):
            continue
        rij = w[deel]
        if not fijn and len(rij) > 6:
            rij = rij[:-1:2]+rij[-1:]
        draai(B, x, y, z, [(h, r, mat) for h, r in rij], n)
    for onder, boven in (("kraag", "ringvoet"), ("ringkop", "krans")):
        draai(B, x, y, z, [(*w[onder][-1], "room"), (w[boven][0][0]+.02, w[boven][0][1], "room")], n)

    begin17 = len(B.v)
    # bolle voet met 32 ribben
    stap = ((0, -.032), (.14, -.011), (.32, -.002), (.5, 0), (.68, -.002), (.86, -.011)) if fijn else ((0, -.026), (.5, 0))
    bol = w["bol"] if fijn else w["bol"][1::2]
    ringen = [[(x+(r+d*(r > .19))*cos((j+f)*pi/16), y+(r+d*(r > .19))*sin((j+f)*pi/16), z+h) for j in range(32) for f, d in stap] for h, r in bol]
    for o, q in zip(ringen, ringen[1:]):
        for j in range(len(o)):
            B.vlak("room", [o[j-1], o[j], q[j], q[j-1]])

    for k in range(4):
        a = pi/4+k*pi/2
        punt, zij = om(a), om(a+pi/4)
        reliefblad(B, "room", punt, b["voet"] if fijn else b["voet"][1::2])
        for h, r, q in b["kraal"]:
            parel(B, "room", punt(0, h, q), r)
        for s in (-1, 1):
            if fijn:
                sierbuis(B, "room", [punt(s*e, h, r) for h, e, r in b["krul"]], b["krul_dikte"], 6)
                sierbuis(B, "room", [punt(s*e, h, r) for h, e, r in b["krul_binnen"]], [.010, .016, .015, .006], 6)
                sierbuis(B, "room", [punt(s*e, h, r) for h, e, r in b["krul_onder"]], [.008, .012, .011, .006], 6)
            else:
                reliefblad(B, "room", om(a+s*.25), [(.81, .014, .27), (.90, .046, .336), (1.0, .03, .312)])
        for naam in (() if ring16 else ("ringblad_onder", "ringblad_boven")):
            reliefblad(B, "room", punt, b[naam] if fijn else b[naam][::4])
        reliefblad(B, "inkt", punt, b["hoekblad"] if fijn else b["hoekblad"][::2]+b["hoekblad"][-1:])
        reliefblad(B, "inkt", zij, b["zijblad"] if fijn else b["zijblad"][::2]+b["zijblad"][-1:])
    hh, hb, hz = b["hanger_m"]
    r = w["krans"][0][1]+.001
    m = 12 if fijn else 6
    for k in range(8):
        a = pi/8+k*pi/4
        punt, naast = om(a), om(a+pi/8)
        if not ring16:
            reliefblad(B, "room", punt, b["schelp"] if fijn else b["schelp"][::2], 4)
        reliefblad(B, "inkt", naast, b["kransblad"] if fijn else b["kransblad"][::2])
        reliefblad(B, "inkt", punt, b["stengel"] if fijn else b["stengel"][::3])
        if fijn:
            if not ring16:
                sierbuis(B, "room", [punt(e, h, q) for h, e, q in b["schelp_rand"]], [.006, .010, .011, .010, .006], 6)
            for s in (-1, 1):         # kralen boven de rol en krullen in het blad
                parel(B, "inkt", om(a+s*.17)(0, 4.047, .182), .015)
                sierbuis(B, "inkt", [naast(s*e, h, q) for e, h, q in ((.020, 4.30, .262), (.052, 4.23, .254), (.056, 4.13, .254), (.030, 4.075, .256), (.018, 4.12, .256))],
                     [.006, .012, .014, .012, .008], 6)

        def lus(f, uit, i):           # hangende lus tegen de schacht
            t = i*2*pi/m
            return punt(f*hb*cos(t), hh+f*hz*sin(t), r+uit)
        for i in range(m):
            B.vlak("inkt", [lus(1, .014, i), lus(1, .014, i+1), lus(.55, .014, i+1), lus(.55, .014, i)])
            if fijn:
                B.vlak("inkt", [lus(1, -.004, i), lus(1, -.004, i+1), lus(1, .014, i+1), lus(1, .014, i)])

    if fijn and B.rijk and not getattr(B, "web", False):
        # Alleen de oude donkere kransversiering. De kern en de bovenste
        # hoek- en zijbladen blijven staan, ook in combinatie met ring 16.
        B.v[begin17:] = [(mat, vlak) for mat, vlak in B.v[begin17:]
                         if mat != "inkt" or min(q[2] for q in vlak) >= z + 4.3599]
        from .beelden import sieraad17
        from .perron.staal import beeld, zet
        from mathutils import Matrix
        beeld(B, "inkt", "sieraad17", sieraad17.vorm)
        sleutel17 = f"buffet.sieraad17_{round(x*1000)}_{round(y*1000)}"
        zet(B, sleutel17, "sieraad17", Matrix.Translation((x, y, z)))

        def klasse17(objs):
            objs[sleutel17]["betrouwbaarheid"] = "C"

        B.na_objecten.append(klasse17)
    # vierkant blok, dekplaten en het sleutelstuk onder de ligger
    vier = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for (h, s), (h1, s1) in zip(w["blok"], w["blok"][1:]):
        for (i, j), (k, l) in zip(vier[-1:]+vier, vier):
            B.vlak("inkt", [(x+i*s, y+j*s, z+h), (x+k*s, y+l*s, z+h), (x+k*s1, y+l*s1, z+h1), (x+i*s1, y+j*s1, z+h1)])
    h, s = w["blok"][0]
    B.vlak("inkt", [(x+i*s, y+j*s, z+h) for i, j in vier[::-1]])
    for h, h1, s, t in w["dekplaat"]:
        B.doos("inkt", x-s, y-t, z+h, x+s, y+t, z+h1)
    c = w["sleutelstuk_breed_m"]/2
    for h, y0, h1, y1 in w["sleutelstuk"]:
        B.hex("inkt", [(x-c, y-y0, z+h), (x+c, y-y0, z+h), (x+c, y+y0, z+h), (x-c, y+y0, z+h)],
              [(x-c, y-y1, z+h1), (x+c, y-y1, z+h1), (x+c, y+y1, z+h1), (x-c, y+y1, z+h1)])
    m = 10 if fijn else 6
    for s in (-1, 1):                 # krullen onder de sprongen
        for h, q, r in ((5.07, .395, .043), (5.205, .53, .046), (5.315, .645, .04)):
            B.staaf("inkt", (x-c-.014, y+s*q, z+h), (x+c+.014, y+s*q, z+h), r, m)
            for i in (-1, 1):
                B.vlak("inkt", [(x+i*(c+.014), y+s*q+r*cos(k*2*pi/m), z+h+r*sin(k*2*pi/m)) for k in range(m)][::i])
        if fijn:                      # rank op de wangen
            for i in (-1, 1):
                sierbuis(B, "inkt", [(x+i*c, y+s*q, z+h) for q, h in ((.03, 4.87), (.17, 5.0), (.30, 5.12), (.44, 5.22), (.52, 5.31), (.44, 5.325), (.40, 5.27))],
                     [.012, .018, .02, .02, .018, .014, .008], 6)
                sierbuis(B, "inkt", [(x+i*c, y+s*q, z+h) for q, h in ((.05, 4.93), (.09, 5.08), (.19, 5.22), (.29, 5.28), (.31, 5.21), (.25, 5.18))],
                     [.008, .015, .018, .016, .012, .007], 6)


def wachtplafond(B, p, z):
    """Troggewelfjes op ijzeren balken, twee geklonken liggers op de zuilen."""
    w = p.data["buffet"]["plafond"]
    l, r, v, a = p.wl, p.wr, p.wv, p.wa
    stap = (a-v)/w["vakken"]
    breed, onder, aanzet = w["balk_m"]
    kruin = p.data["wachtkamer"]["hoogte_m"]-.01
    fijn = B.detail > 1
    m = 6 if fijn else 4
    for i in range(w["vakken"]):
        y0, y1 = v+i*stap+(breed*.3 if i else 0), v+(i+1)*stap-(breed*.3 if i < w["vakken"]-1 else 0)
        boog = [(y0+(y1-y0)*k/m, z+aanzet+(kruin-aanzet)*(1-(2*k/m-1)**2)) for k in range(m+1)]
        for (ya, za), (yb, zb) in zip(boog, boog[1:]):
            B.vlak("kalk", [(l, ya, za), (l, yb, zb), (r, yb, zb), (r, ya, za)])
        if i:
            y = v+i*stap
            B.doos("inkt", l, y-breed/2, z+onder, r, y+breed/2, z+aanzet+.012)
    breed, onder, boven = w["ligger_m"]
    n = int((a-v)/w["nagel_m"])
    for u in p.data["wachtkamer"]["zuilen_x_m"]:
        x = l+u
        for h0, h1, b in ((0, .016, .5), (.016, .10, .485), (.10, boven-onder-.07, .43), (boven-onder-.07, boven-onder, .485)):
            B.doos("inkt", x-b*breed, v, z+onder+h0, x+b*breed, a, z+onder+h1)
        if not fijn:
            continue
        for i in range(1, int((a-v)/w["naad_m"])+1):
            y = v+i*w["naad_m"]
            B.doos("inkt", x-.47*breed, y-.05, z+onder+.10, x+.47*breed, y+.05, z+boven-.07)
        for i in range(n):
            y = v+(i+.5)*(a-v)/n
            for s in (-1, 1):
                q, t = x+s*breed*.40, .013
                punt = (q, y, z+onder-.011)
                rand = [(q-t, y-t, z+onder), (q+t, y-t, z+onder), (q+t, y+t, z+onder), (q-t, y+t, z+onder)]
                for k in range(4):
                    B.vlak("inkt", [rand[k-1], punt, rand[k]])
                q, h = x+s*breed*.485, z+onder+.058
                punt = (q+s*.011, y, h)
                rand = [(q, y-t, h-t), (q, y+t, h-t), (q, y+t, h+t), (q, y-t, h+t)][::s]
                for k in range(4):
                    B.vlak("inkt", [rand[k-1], rand[k], punt])


def lambris(B, st, u0, u1, z, w, d=0, ramen=(), naar_plein=0):
    """Geschilderde schroten, lijst en fries. ramen = (links, rechts, dorpel): daar loopt het hout maar tot de dorpel."""
    onder, lijst, top = w["hoogten_m"]
    rond, fijn = isinstance(st, Ronding), B.detail > 1

    def doos(mat, a, b, h0, h1, e0, e1):
        n = max(1, round((b-a)/w["schroot_m"]/(1 if fijn else 2))) if rond else 1
        for i in range(n):
            q, r = a+(b-a)*i/n, a+(b-a)*(i+1)/n
            if rond:                  # alleen voorkant, boven- en onderkant
                B.vlak(mat, [st.p(q, z+h0, d+e1), st.p(r, z+h0, d+e1), st.p(r, z+h1, d+e1), st.p(q, z+h1, d+e1)])
                B.vlak(mat, [st.p(q, z+h1, d+e1), st.p(r, z+h1, d+e1), st.p(r, z+h1, d+e0), st.p(q, z+h1, d+e0)])
                B.vlak(mat, [st.p(q, z+h0, d+e0), st.p(r, z+h0, d+e0), st.p(r, z+h0, d+e1), st.p(q, z+h0, d+e1)])
            else:
                B.sdoos(st, mat, q, r, z+h0, z+h1, d+e0, d+e1)

    def strook(mat, a, b, h0, h1, e):
        B.vlak(mat, [st.p(a, z+h0, d+e), st.p(b, z+h0, d+e), st.p(b, z+h1, d+e), st.p(a, z+h1, d+e)])

    def hart(i, aantal):
        # Alleen tussen plein en ronding van III. F33162 geeft de rij vanaf het tiende
        # vak. Houd het eerste hart vast, anders snijdt de klaver door de pleinwand.
        return a+(b-a)*(i+.5)/aantal + naar_plein*min(1, (aantal-1-i)/9)

    grenzen = sorted({u0, u1, *(g for r in ramen for g in r[:2] if u0 < g < u1)})
    for a, b in zip(grenzen, grenzen[1:]):
        dorpel = [r[2] for r in ramen if r[0] < (a+b)/2 < r[1]]
        hoog = min(onder, dorpel[0]-.05) if dorpel else onder
        doos("wandverf", a, b, 0, hoog, 0, .03)
        doos("wandverf", a, b, 0, .13, .03, .042)
        n = max(1, round((b-a)/w["schroot_m"]))
        for i in range(n):                  # de naden vallen onder de klaverbladen
            u = hart(i, n)
            strook("wandnaad", u-.0035, u+.0035, .13, hoog, .032)
        if dorpel:
            doos("wandverf", a, b, hoog, hoog+.05, 0, .06)
            continue
        doos("wandverf", a, b, onder, lijst, 0, .045)
        doos("wandverf", a, b, lijst, top, 0, .006)
        if fijn:
            for h in (onder+.008, lijst-.020):
                doos("wandnaad", a, b, h, h+.012, .045, .0465)
            doos("wandnaad", a, b, top-.006, top, .006, .010)
        n = max(1, round((b-a)/w["motief_m"]))
        for i in range(n):
            u = hart(i, n)
            h, f = w["klaver_m"], w["lelie_m"]
            if not fijn:
                B.vlak("lijst", [st.p(u+q, z+h+k, d+.007) for q, k in ((-.036, 0), (0, -.036), (.036, 0), (0, .036))])
                B.vlak("lijst", [st.p(u+q, z+f+k, d+.007) for q, k in ((-.011, -.011), (.011, -.011), (.024, .06), (-.024, .06))])
                continue
            doos("wandverf", u-.016, u+.016, (onder+lijst)/2-.010, (onder+lijst)/2+.010, .045, .053)
            for e, g in ((0, .024), (0, -.024), (.024, 0), (-.024, 0)):      # klaver
                B.vlak("lijst", [st.p(u+e+q, z+h+g+k, d+.0068) for q, k in ((-.018, 0), (0, -.018), (.018, 0), (0, .018))])
            strook("lijst", u-.011, u+.011, f-.011, f+.011, .0068)             # lelie
            for e in (-1, 0, 1):
                t = .058+.012*(e == 0)
                B.vlak("wandnaad", [st.p(u+q, z+f+k, d+.0068) for q, k in ((e*.005-.008, .011), (e*.005+.008, .011), (e*.030+.008, t), (e*.030-.008, t))])
            if naar_plein and i == n-1:
                continue  # laatste tussenpunt vervalt bij de pleinwand
            midden = (u+hart(i+1, n))/2 if naar_plein else u+w["motief_m"]/2
            strook("wandnaad", midden-.005, midden+.005, f-.005, f+.005, .0068)


def taps(B, mat, st, u, z, onder, boven):
    """Blok tegen een wand dat naar boven breder of smaller wordt. onder en boven: hoogte, halve breedte, diepte."""
    a, b = ([st.p(u-q, z+h, d), st.p(u+q, z+h, d), st.p(u+q, z+h, 0), st.p(u-q, z+h, 0)] for h, q, d in (onder, boven))
    B.hex(mat, a, b, False)


def pinakel(B, st, u, z, h0, h1, b):
    """Bekroning op een deurstijl: hals, bol en dekplaat (F33162)."""
    f = (h1-h0)/.35
    rij = [(0, .72), (.05, .46), (.08, .46), (.13, .92), (.20, .98), (.25, .62), (.28, .62), (.285, 1.05), (.35, 1.05)]
    if B.detail == 1:
        rij = [rij[i] for i in (1, 3, 4, 5, 7, 8)]
    for (a, p), (c, q) in zip(rij, rij[1:]):
        taps(B, "eiken_licht", st, u, z, (h0+a*f, p*b, .04+p*b*.5), (h0+c*f, q*b, .04+q*b*.5))


def deurkader(B, st, u, z, w):
    """Stijlen met pinakel en de lijst boven een perrondeur."""
    b, c = w["dagmaat_m"], w["stijl_m"]
    lijst, boven, top = w["kader_m"]
    fijn = B.detail > 1

    def rond(m, h, r, d, mat):
        k = 12 if fijn else 6
        B.vlak(mat, [st.p(m+r*cos(i*2*pi/k), z+h+r*sin(i*2*pi/k), d) for i in range(k)])

    for s in (-1, 1):
        m = u+s*(b+c)/2
        h = (c-b)/2
        B.sdoos(st, "eiken_licht", m-h, m+h, z, z+lijst, 0, .05)
        B.sdoos(st, "eiken_licht", m-h-.01, m+h+.01, z, z+.20, 0, .066)
        for h0, h1 in ((.24, 1.17), (1.40, 1.72), (1.95, 2.88), (3.60, lijst-.08)):      # gegroefde velden
            if fijn:
                for e, q in ((-.050, .009), (0, .013), (.050, .009)):
                    B.sdoos(st, "eiken_licht", m+e-q, m+e+q, z+h0, z+h1, .05, .063)
            for e in (-.027, .027):
                B.vlak("eiken_donker", [st.p(m+e-.008, z+h0, .052), st.p(m+e+.008, z+h0, .052), st.p(m+e+.008, z+h1, .052), st.p(m+e-.008, z+h1, .052)])
        for h0, h1 in ((1.18, 1.36), (1.73, 1.91)):
            B.sdoos(st, "eiken_licht", m-h+.012, m+h-.012, z+h0, z+h1, .05, .068)
            rond(m, (h0+h1)/2, .02, .070, "eiken_donker")
        B.sdoos(st, "eiken_licht", m-h, m+h, z+2.94, z+3.13, .05, .08)                         # blokje met rozet
        for r, mat, d in ((.07, "eiken_donker", .082), (.054, "eiken_licht", .084), (.022, "eiken_donker", .086)):
            rond(m, 3.035, r, d, mat)
        B.sdoos(st, "eiken_licht", m-h+.02, m+h-.02, z+3.21, z+3.27, .05, .075)
        rond(m, 3.42, .088, .085, "eiken_licht")                                               # krul erboven
        if fijn:
            for k in range(12):
                q, r = k*pi/6, (k+1)*pi/6
                B.vlak("eiken_licht", [st.p(m+.088*cos(q), z+3.42+.088*sin(q), .05), st.p(m+.088*cos(r), z+3.42+.088*sin(r), .05),
                                 st.p(m+.088*cos(r), z+3.42+.088*sin(r), .085), st.p(m+.088*cos(q), z+3.42+.088*sin(q), .085)])
        for r, mat, d in ((.066, "eiken_donker", .087), (.050, "eiken_licht", .0886), (.026, "eiken_donker", .0902)):
            rond(m, 3.42, r, d, mat)
        B.sdoos(st, "eiken_licht", m-h-.012, m+h+.012, z+lijst, z+boven, 0, .10)
        pinakel(B, st, m, z, boven, top, .10)
    B.sdoos(st, "eiken_licht", u-b, u+b, z+lijst-.02, z+boven-.03, -.10, .055, rug=True)
    B.sdoos(st, "eiken_licht", u-b, u+b, z+boven-.03, z+boven, -.10, .09, rug=True)


def perrondeur(B, st, u, z, w, los=False):
    """Dubbele glasdeur met driedelig bovenlicht, in de gevel zelf. Helder glas: op de foto kijk je door de ruiten.
    los: de bladen staan open en zijn eigen voorwerpen aan het perron (perrongevel.deurbladen); hier blijven kozijn en bovenlicht over."""
    b, v = w["dagmaat_m"], w["vleugel_m"]
    k0, k1, k2 = w["kalf_m"]
    hart, half, glas = w["bovenlicht_m"]
    lijst = w["kader_m"][0]
    def doos(*q):           # staat de deur open, dan zie je vanaf het perron ook de achterkant
        B.sdoos(*q, rug=los)
    achter = -.085 if los else -.10       # een open blad draait net achter het kozijn langs
    laag = k1 if los else w["ruiten_h_m"][0][0]-.05
    B.vlak("uurglas", [st.p(u-v, z+laag, -.06), st.p(u+v, z+laag, -.06), st.p(u+v, z+glas+.05, -.06), st.p(u-v, z+glas+.05, -.06)])
    doos(st, "voet", u-v, u+v, z, z+.02, achter, .012)
    for s in (-1, 1):
        doos(st, "eiken_licht", u+s*v, u+s*b, z, z+lijst, achter, .012)
        if los:             # de deur buiten staat iets verschoven: naast het kozijn kijk je anders achter de wand
            doos(st, "eiken_licht", u+s*b, u+s*(b+.21), z, z+lijst, achter, -.002)
        if B.detail > 1:
            doos(st, "eiken_licht", u+s*(v+.045), u+s*(v+.065), z, z+k0, .012, .022)
    doos(st, "eiken_licht", u-b, u+b, z+k0, z+k1, achter, .03)
    doos(st, "eiken_licht", u-b, u+b, z+k0+.045, z+k0+.085, .03, .06)
    doos(st, "eiken_licht", u-v, u+v, z+k1, z+k2, -.09, -.015)
    doos(st, "eiken_licht", u-v, u+v, z+glas, z+lijst, -.09, -.015)
    rand = [-v, -hart-half, -hart+half, -half, half, hart-half, hart+half, v]
    for q, r in zip(rand[::2], rand[1::2]):
        doos(st, "eiken_licht", u+q, u+r, z+k2, z+glas, -.09, -.015)
    for q in (-hart/2, hart/2):
        doos(st, "eiken_licht", u+q-.03, u+q+.03, z+k1, z+glas, -.015, .012)
    if los:
        return
    for s in (-1, 1):
        def blok(a, c, h0, h1, d0=-.07, d1=-.02):
            B.sdoos(st, "eiken_licht", u+s*a, u+s*c, z+h0, z+h1, d0, d1)
        (r0, r1), (r2, r3) = w["ruiten_u_m"]
        for a, c in ((.008, r0), (r1, r2), (r3, v)):
            blok(a, c, .02, k0)
        p0, p1 = w["paneel_h_m"]
        rij = [(.02, p0), (p1, w["ruiten_h_m"][0][0])]
        rij += [(q[1], r[0]) for q, r in zip(w["ruiten_h_m"], w["ruiten_h_m"][1:])]+[(w["ruiten_h_m"][-1][1], k0)]
        for a, c in ((r0, r1), (r2, r3)):
            for h0, h1 in rij:
                blok(a, c, h0, h1)
            blok(a, c, p0, p1, -.07, -.045)
            if B.detail > 1:
                blok(a+.03, c-.03, p0+.04, p1-.04, -.045, -.032)
    B.sdoos(st, "eiken_donker", u-.008, u+.008, z+.02, z+k0, -.07, -.045)
    B.sdoos(st, "eiken_licht", u-.035, u-.01, z+.02, z+k0, -.02, -.005)
    h = z+w["kruk_m"]
    B.sdoos(st, "brons", u+.035, u+.075, h-.09, h+.05, -.02, -.012)
    B.staaf("brons", st.p(u+.055, h, -.02), st.p(u+.055, h, .035), .009, 6)
    B.staaf("brons", st.p(u+.055, h, .035), st.p(u+.165, h, .035), .009, 6)


def muurpijler(B, st, u, z, w, lam):
    """Pijler onder het eind van een ligger, met kapiteel."""
    breed, diep, onder, boven = lam["muurpijler_m"]
    b, fries = breed/2, lam["hoogten_m"][2]
    B.sdoos(st, "steen", u-b, u+b, z, z+onder, 0, diep)
    for s in (-1, 1):
        B.vlak("voet", [st.p(u+s*(b-.024)+q, z+h, diep+.0008) for q, h in ((-.006, fries+.2), (.006, fries+.2), (.006, onder), (-.006, onder))])

    taps(B, "steen", st, u, z, (fries, b+.03, diep+.006), (fries+.17, b+.001, diep+.0005))       # de voet loopt vloeiend uit
    for h0, h1, q0, q1 in ((onder, onder+.05, .20, .20), (onder+.05, 5.17, .19, .20), (5.17, boven, .20, .235), (boven, boven+.05, .235, .235)):
        taps(B, "inkt", st, u, z, (h0, q0, q0-.07), (h1, q1, q1-.07))
    if B.detail > 1:
        for s in (-1, 0, 1):          # drie opstaande bladen op het kapiteel
            reliefblad(B, "inkt", lambda e, h, q, s=s: st.p(u+s*.128+e, z+onder+h, q),
                 [(.06, .022, .146), (.09, .046, .150), (.20, .058, .150), (.33, .056, .154), (.42, .044, .166), (.47, .020, .186)])
    taps(B, "inkt", st, u, z, (boven+.05, .20, .15), (5.43, .20, .32))
    # de lambrisering loopt om de pijler heen
    lambris(B, st, u-b-.03, u+b+.03, z, lam, diep)
    for s in (-1, 1):
        for h0, h1, mat in ((0, lam["hoogten_m"][0], "wandverf"), (lam["hoogten_m"][0], lam["hoogten_m"][1], "wandnaad"), (lam["hoogten_m"][1], fries, "wandverf")):
            B.sdoos(st, mat, u+s*b, u+s*(b+.03), z+h0, z+h1, 0, diep+.001)


def noordwand(B, p, st, z, top):
    """Deur naar de gang, opening naar de buffetten met de boog erboven, ronde wand van de wenteltrap."""
    w, lam = p.data["buffet"]["noordwand"], p.data["buffet"]["lambrisering"]
    diepte, fijn = p.wa-p.wv, B.detail > 1

    def u(y):
        return diepte-y

    def vlak(mat, a, b, h0, h1, d=0):
        if h1-h0 > .0005 and b-a > .0005:
            B.vlak(mat, [st.p(a, z+h0, d), st.p(b, z+h0, d), st.p(b, z+h1, d), st.p(a, z+h1, d)])

    d1, d0 = (u(y) for y in w["deur_y_m"])
    o1, o0 = (u(y) for y in w["opening_y_m"])
    e1, e0 = (u(y) for y in w["veld_y_m"])
    dh, dk, dt = w["deur_h_m"]
    stijl, onder, latei, kader, dik = w["opening_kader_m"]
    hart, bz, br, veld = w["boog"]
    hart = u(hart)
    vlak("kalk", 0, d0, 0, top)
    vlak("kalk", d0, d1, dh, top)
    vlak("kalk", d1, e0, 0, top)
    vlak("kalk", e1, diepte, 0, top)
    vlak("kalk", e0, o0, 0, kader)
    vlak("kalk", o1, e1, 0, kader)

    # veld onder de boog, met het venstertje
    vm, vb, v0, v1, v2, vd = w["venster_m"]
    vm = u(vm)
    vr = (vb*vb+(v2-v1)**2)/2/(v2-v1)
    n = 18 if fijn else 10
    punten = sorted({*(e0+(e1-e0)*i/n for i in range(n+1)), *(vm+vb*q for q in ((-1, -.6, -.2, .2, .6, 1) if fijn else (-1, -.4, .4, 1)))})
    punten = [q for q in punten if abs(abs(q-vm)-vb) < 1e-6 or min(abs(q-vm-vb), abs(q-vm+vb)) > .02]

    def boog(q):
        return bz+(br*br-(q-hart)**2)**.5

    def raam(q):
        return v2-vr+(vr*vr-(q-vm)**2)**.5

    B.vlak("kalk", [st.p(e0, z+kader, 0), st.p(e1, z+kader, 0), st.p(e1, z+kader, -veld), st.p(e0, z+kader, -veld)])
    for a, b in zip(punten, punten[1:]):
        B.vlak("kalk", [st.p(a, z+boog(a)), st.p(b, z+boog(b)), st.p(b, z+top), st.p(a, z+top)])
        B.vlak("kalk", [st.p(a, z+boog(a), -veld), st.p(b, z+boog(b), -veld), st.p(b, z+boog(b)), st.p(a, z+boog(a))])
        if vm-vb-.001 < a and b < vm+vb+.001:
            vlak("kalk", a, b, kader, v0, -veld)
            B.vlak("kalk", [st.p(a, z+raam(a), -veld), st.p(b, z+raam(b), -veld), st.p(b, z+boog(b), -veld), st.p(a, z+boog(a), -veld)])
            B.vlak("kalk", [st.p(a, z+raam(a), -vd), st.p(b, z+raam(b), -vd), st.p(b, z+raam(b), -veld), st.p(a, z+raam(a), -veld)])
            B.vlak("ruit", [st.p(a, z+v0+.05, -vd), st.p(b, z+v0+.05, -vd), st.p(b, z+raam(b), -vd), st.p(a, z+raam(a), -vd)])
        else:
            B.vlak("kalk", [st.p(a, z+kader, -veld), st.p(b, z+kader, -veld), st.p(b, z+boog(b), -veld), st.p(a, z+boog(a), -veld)])
    for q, s in ((e0, 1), (e1, -1)):
        f = [st.p(q, z+kader, 0), st.p(q, z+kader, -veld), st.p(q, z+boog(q), -veld), st.p(q, z+boog(q), 0)]
        B.vlak("kalk", f[::s])
    for s in (-1, 1):
        f = [st.p(vm+s*vb, z+v0, -veld), st.p(vm+s*vb, z+v0+.05, -vd), st.p(vm+s*vb, z+raam(vm+s*vb), -vd), st.p(vm+s*vb, z+raam(vm+s*vb), -veld)]
        B.vlak("kalk", f[::-s])
    B.hex("steen", [st.p(vm-vb-.02, z+v0-.04, -veld), st.p(vm+vb+.02, z+v0-.04, -veld), st.p(vm+vb, z+v0, -vd), st.p(vm-vb, z+v0, -vd)],
          [st.p(vm-vb-.02, z+v0, -veld+.012), st.p(vm+vb+.02, z+v0, -veld+.012), st.p(vm+vb, z+v0+.05, -vd), st.p(vm-vb, z+v0+.05, -vd)])

    # kader van de opening: dunne stijlen, consoles en latei
    rug = -.06
    for q, s in ((o0, 1), (o1, -1)):
        B.sdoos(st, "eiken_licht", q, q+s*stijl, z, z+onder, rug, dik, True)
        for h0, h1 in ((.22, 1.15), (1.36, 2.50)):
            B.sdoos(st, "eiken_licht", q+s*.06, q+s*(stijl-.06), z+h0, z+h1, dik, dik+.012)
        B.sdoos(st, "eiken_donker", q, q+s*(stijl+.02), z+onder, z+onder+.035, rug, dik+.03, True)
        B.sdoos(st, "eiken_licht", q, q+s*stijl, z+onder+.035, z+kader-.01, rug, dik, True)
        m = 12 if fijn else 6
        r = [st.p(q+s*.115+.066*cos(k*2*pi/m), z+2.76+.066*sin(k*2*pi/m), dik+.03) for k in range(m)]
        B.vlak("eiken_licht", r)
        for k in range(m):
            a, b = r[k-1], r[k]
            B.vlak("eiken_licht", [a-st.n*.03, b-st.n*.03, b, a])
        for a, b, h in ((stijl, stijl+.05, 2.80), (stijl+.05, stijl+.16, 2.92), (stijl+.16, stijl+.29, 2.965)):      # geschulpte console
            B.sdoos(st, "eiken_licht", q+s*a, q+s*b, z+h, z+latei, rug, dik-.005, True)
            B.staaf("eiken_licht", st.p(q+s*(b-.02), z+h+.012, rug), st.p(q+s*(b-.02), z+h+.012, dik+.005), .022, 7)
    B.sdoos(st, "eiken_licht", o0+stijl, o1-stijl, z+latei, z+kader-.01, rug, dik, True)
    B.sdoos(st, "eiken_licht", o0, o1, z+kader-.06, z+kader, 0, dik*2)
    B.sdoos(st, "eiken_donker", o0+.02, o1-.02, z+3.085, z+3.225, dik, dik+.004)
    n = 9
    for i in range(n):
        q = o0+.03+(o1-o0-.06)*(i+.5)/n
        for r, d, mat in ((.05, .008, "eiken_licht"), (.022, .011, "eiken_donker"))[:2 if fijn else 1]:
            B.vlak(mat, [st.p(q+r*cos(k*pi/4), z+3.155+r*sin(k*pi/4), dik+d) for k in range(8)])
    if not p.data["uitgifte"]["aan"]:
        buffetkast(B, p, st, z, o0+.02, o1-.02)

    # deur naar de gang aan de perronzijde
    s0, s1 = d0-.22, d1+.22
    for a, b in ((s0, d0), (d1, s1)):
        B.sdoos(st, "eiken_licht", a, b, z, z+dk, 0, .05)
        B.sdoos(st, "eiken_licht", a-.01, b+.01, z, z+.2, 0, .064)
        for e in (.06, .11, .16):
            B.vlak("eiken_donker", [st.p(a+e-.008, z+.25, .052), st.p(a+e+.008, z+.25, .052), st.p(a+e+.008, z+dh-.05, .052), st.p(a+e-.008, z+dh-.05, .052)])
        pinakel(B, st, (a+b)/2, z, dk, dt, .11)
    B.sdoos(st, "eiken_licht", d0, d1, z+dh, z+dk, -.08, .045)
    B.sdoos(st, "eiken_licht", d0-.02, d1+.02, z+dh+.07, z+dh+.12, .045, .075)
    B.sdoos(st, "eiken_licht", d0, d1, z+dk-.03, z+dk, .045, .07)
    B.sdoos(st, "eiken_licht", d0, d1, z, z+dh, -.07, -.03)
    for q in (d0, d1-.17):
        B.sdoos(st, "eiken_licht", q, q+.17, z, z+dh, -.03, -.012)
    for h0, h1 in ((0, .24), (.86, 1.02), (dh-.17, dh)):
        B.sdoos(st, "eiken_licht", d0+.17, d1-.17, z+h0, z+h1, -.03, -.012)
    for h0, h1 in ((.29, .81), (1.07, dh-.22)):
        B.sdoos(st, "eiken_licht", d0+.22, d1-.22, z+h0, z+h1, -.03, -.018)
    B.staaf("brons", st.p(d1-.08, z+1.05, -.012), st.p(d1-.08, z+1.05, .04), .01, 6)
    B.staaf("brons", st.p(d1-.08, z+1.05, .04), st.p(d1-.19, z+1.05, .04), .01, 6)

    # ronde wand om de wenteltrap
    achter, ry, r = w["rond_m"]
    rond = Ronding(p.wr+achter, p.wv+ry, r)
    half, vo, va, vk = w["rond_venster"]
    hoek = acos(achter/r)
    e = half*pi/180*r
    vr = (e*e+(vk-va)**2)/2/(vk-va)
    n = 24 if fijn else 14
    vast = [e*i/3 for i in range(-3, 4)] if fijn else [-e, -.4*e, .4*e, e]
    rij = sorted({*(q for q in (-hoek*r+2*hoek*r*i/n for i in range(n+1)) if abs(q) > e+.03), *vast})

    def kruin(q):
        return vk-vr+(vr*vr-q*q)**.5

    # van buiten naar binnen: dagkant, kozijn, glas
    lijn = ((1, 0, 0, 0), (.90, -.10, .04, .012), (.76, -.112, .16, .035))
    for a, b in zip(rij, rij[1:]):
        def deel(mat, h0, h1, h2, h3, q0=1, q1=1, e0=0, e1=0):
            B.vlak(mat, [rond.p(a*q0, z+h0, e0), rond.p(b*q0, z+h1, e0), rond.p(b*q1, z+h2, e1), rond.p(a*q1, z+h3, e1)])
        if -e-.001 < a and b < e+.001:
            deel("kalk", 0, 0, vo, vo)
            deel("kalk", kruin(a), kruin(b), top, top)
            for (q0, t0, on0, bo0), (q1, t1, on1, bo1), mat in zip(lijn, lijn[1:], ("kalk", "steen")):
                deel(mat, vo+on0, vo+on0, vo+on1, vo+on1, q0, q1, t0, t1)
                deel(mat, kruin(a)-bo1, kruin(b)-bo1, kruin(b)-bo0, kruin(a)-bo0, q1, q0, t1, t0)
            q, t, on, bo = lijn[-1]
            deel("ruit", vo+on, vo+on, kruin(b)-bo, kruin(a)-bo, q, q, t, t)
        else:
            deel("kalk", 0, 0, top, top)
    for (q0, t0, on0, bo0), (q1, t1, on1, bo1), mat in zip(lijn, lijn[1:], ("kalk", "steen")):
        for s in (-1, 1):
            g = [rond.p(s*e*q0, z+vo+on0, t0), rond.p(s*e*q1, z+vo+on1, t1), rond.p(s*e*q1, z+kruin(e)-bo1, t1), rond.p(s*e*q0, z+kruin(e)-bo0, t0)]
            B.vlak(mat, g[::-s])

    # lambrisering langs de drie delen van de wand
    koorde = (r*r-achter*achter)**.5
    lambris(B, st, d1+.22, o0, z, lam)
    lambris(B, st, o1, u(ry+koorde)+.03, z, lam)
    lambris(B, st, u(ry-koorde)-.03, diepte, z, lam, naar_plein=lam.get("naar_plein_m", .04015))
    lambris(B, rond, -hoek*r, hoek*r, z, lam)


def buffetkast(B, p, st, z, o0, o1):
    """Kast achter de opening. De planken en ruiten staan op de foto op de wand gemeten; hier zijn ze
    vanuit het standpunt van F33162 op het vlak achter de muur geschoven, 0,43 m dieper."""
    oog = p.data["wachtkamer"]["camera_f33162"]
    latei = p.data["buffet"]["noordwand"]["opening_kader_m"][2]
    diepte = p.wa-p.wv
    d = -p.data["buffet"]["noordwand"]["muur_m"]-.045
    f = (p.wr-d-p.wl-oog["x_m"])/(p.wr-p.wl-oog["x_m"])

    def u(y):
        return min(o1, max(o0, diepte-(oog["y_m"]+(y-1.02-oog["y_m"])*f)))

    def h(t):
        return z+oog["oog_m"]+(t-oog["oog_m"])*f

    def ruit(mat, y0, y1, h0, h1, e=.004, boog=0):
        a, b, g0, g1 = u(y0), u(y1), h(h0), h(h1)
        hoek = [(b, g1-.05), (b-.09, g1), (a+.09, g1), (a, g1-.05)] if boog else [(b, g1), (a, g1)]
        B.vlak(mat, [st.p(a, g0, d+e), st.p(b, g0, d+e), *(st.p(q, t, d+e) for q, t in hoek)])

    def plank(mat, y0, y1, h0, h1, uit):
        B.sdoos(st, mat, u(y0), u(y1), h(h0), h(h1), d, d+uit)

    # bekleding van de nis
    t0, t1 = z+.002, z+latei+.06
    B.vlak("eiken", [st.p(o0, t0, d), st.p(o1, t0, d), st.p(o1, t1, d), st.p(o0, t1, d)])
    B.vlak("planken_0", [st.p(o0, t0, 0), st.p(o1, t0, 0), st.p(o1, t0, d), st.p(o0, t0, d)])
    B.vlak("eiken", [st.p(o0, t1, d), st.p(o1, t1, d), st.p(o1, t1, -.06), st.p(o0, t1, -.06)])
    B.vlak("eiken", [st.p(o0, t0, -.06), st.p(o0, t0, d), st.p(o0, t1, d), st.p(o0, t1, -.06)])
    B.vlak("eiken", [st.p(o1, t0, d), st.p(o1, t0, -.06), st.p(o1, t1, -.06), st.p(o1, t1, d)])
    for y0, y1 in ((9.43, 8.95), (8.41, 8.0)):          # lichte ruiten achter de planken, met een flauwe boog
        for h0, h1 in ((2.31, 2.52), (1.985, 2.18), (1.655, 1.855)):
            ruit("uurglas", y0, y1, h0, h1, boog=1)
    ruit("uurglas", 9.10, 8.95, 1.33, 1.52)
    ruit("uurglas", 8.41, 8.32, 1.35, 1.52)
    for h0, h1 in ((2.20, 2.29), (1.87, 1.97), (1.56, 1.64)):
        plank("kap", 9.76, 7.98, h0, h1, .17)
    plank("lijst", 9.76, 7.98, 1.275, 1.31, .20)
    plank("eiken", 9.76, 7.98, .02, 1.275, .16)
    plank("kap", 8.72, 8.66, 1.31, 2.55, .12)           # hoekstijl waar de twee armen van de kast samenkomen
    plank("kap", 7.90, 6.30, 2.20, 2.26, .15)
    for y in (7.71, 7.54, 7.41, 7.29, 7.16):
        plank("lijst", y+.01, y-.01, 2.26, 2.52, .05)
    plank("kap", 9.80, 6.30, 2.55, 2.66, .14)
    for y0, y1 in ((7.80, 7.62), (6.98, 6.80)):          # deur in de achterwand
        plank("lijst", y0, y1, .02, 1.89, .06)
    plank("lijst", 7.80, 6.80, 1.89, 2.03, .06)
    ruit("inkt", 7.62, 6.98, .02, 1.89)


def toonbank(B, p, z):
    """Vrijstaand. Voorkant met consoles, tandlijst en een geschulpte rand; schuine hoek aan de pleinzijde."""
    w, fijn = p.data["buffet"]["toonbank"], B.detail > 1
    (x0, x1), (y0, y1), h = w["x_m"], w["y_m"], w["hoogte_m"]
    x0, x1, y0, y1 = p.wl+x0, p.wl+x1, p.wv+y0, p.wv+y1
    sx, sy = w["schuin_m"]

    def omtrek(i, r=.09):
        q = r*.3
        return [(x0+i, y0+i+r), (x0+i+q, y0+i+q), (x0+i+r, y0+i), (x1-sx-i*.4, y0+i), (x1-i, y0+sy+i*.4),
                (x1-i, y1-i-r), (x1-i-q, y1-i-q), (x1-i-r, y1-i), (x0+i+r, y1-i), (x0+i+q, y1-i-q), (x0+i, y1-i-r)]

    def plaat(mat, i, h0, h1, dek=True, bodem=False):
        rand = omtrek(i)
        for a, b in zip(rand[-1:]+rand, rand):
            B.vlak(mat, [(*a, z+h0), (*b, z+h0), (*b, z+h1), (*a, z+h1)])
        if dek:
            B.vlak(mat, [(*q, z+h1) for q in rand])
        if bodem:
            B.vlak(mat, [(*q, z+h0) for q in rand[::-1]])

    plaat("eiken_licht", .07, 0, h-.05, False)
    plaat("eiken_licht", .062, 0, .16)
    plaat("eiken_licht", .068, h-.105, h-.05, False)
    plaat("eiken_licht", 0, h-.042, h, True, True)
    plaat("eiken_licht", .035, h-.058, h-.042, False, True)
    st = Stelsel((x0+.07, y1, 0), (-1, 0, 0))           # voorkant, u vanaf de perronzijde
    lang = y1-y0
    eerste, stap, aantal = w["console_m"]
    if fijn:                                            # tandlijst
        n = round(lang/.057)
        for i in range(2, n-1):
            q = lang*(i+.5)/n
            B.sdoos(st, "eiken_licht", q-.016, q+.016, z+h-.10, z+h-.058, 0, .03)
    B.sdoos(st, "eiken_licht", .1, lang-.1, z+h-.125, z+h-.105, 0, .034)
    consoles = [p.wv+eerste-stap*i for i in range(aantal)]
    for y in consoles:
        q = y1-y
        B.sdoos(st, "eiken_licht", q-.03, q+.03, z+.13, z+.70, 0, .035)
        B.sdoos(st, "eiken_licht", q-.045, q+.045, z, z+.13, 0, .055)
        taps(B, "eiken_licht", st, q, z, (.70, .03, .035), (.86, .04, .075))
        B.sdoos(st, "eiken_licht", q-.045, q+.045, z+.86, z+h-.045, 0, .07)
        if fijn:
            B.staaf("eiken_licht", st.p(q-.045, z+.70, .042), st.p(q+.045, z+.70, .042), .026, 8)
            B.staaf("eiken_licht", st.p(q-.045, z+.875, .075), st.p(q+.045, z+.875, .075), .022, 8)
            for s in (-1, 1):
                for t, r, d in ((.70, .026, .042), (.875, .022, .075)):
                    B.vlak("eiken_licht", [st.p(q+s*.045, z+t+r*sin(k*pi/4), d+r*cos(k*pi/4)) for k in range(8)][::-s])
    for a, b in zip(consoles, consoles[1:]):            # geschulpte rand: zes punten met een knop per vak
        for i in range(6):
            q = y1-a+.05+(stap-.10)*(i+.5)/6
            rij = ((.762, .014, .016), (.80, .034, .021), (.845, .0455, .024))[::1 if fijn else 2]
            for onder, boven in zip(rij, rij[1:]):
                taps(B, "eiken_licht", st, q, z, onder, boven)
            if fijn:
                B.sdoos(st, "eiken_licht", q-.049, q+.049, z+.845, z+h-.125, 0, .024)
                parel(B, "eiken_licht", st.p(q, z+.745, .012), .021)


def wachtbank(B, st, diepte, z, w):
    """Losse bank zonder rug tegen de noordwand, op gedraaide poten."""
    a, b = (diepte-y for y in w["y_m"][::-1])
    regel, zit, dek = w["hoogte_m"]
    diep = w["diep_m"]
    B.sdoos(st, "lijst", a, b, z+zit, z+dek, .035, diep, True)
    for d in (.07, diep-.05):
        B.sdoos(st, "eiken", a+.06, b-.06, z+regel, z+zit, d-.012, d+.012, True)
        for y in w["poten_y_m"]:
            q = st.p(diepte-y, 0, d)
            draai(B, q.x, q.y, z, [(0, .018, "lijst"), (.05, .024, "lijst"), (.09, .016, "lijst"), (.20, .027, "lijst"), (.27, .018, "lijst"),
                                   (.30, .028, "lijst"), (zit, .028, "lijst")], 8 if B.detail > 1 else 5)


def wijzerplaat(B, st, u, z, r, d, voor=0):
    """Doorschijnende wijzerplaat in het ronde venster (F33161): een ronde stenen lijst op de raamplaat (diepte voor),
    twee ijzeren ringen met de uren ertussen en een ster in het midden. Met twaalf medaillons."""
    from math import acos, cos, hypot, pi, sin

    def ring(mat, r0, r1, diep, n=48):
        for k in range(n):
            a, b = 2*pi*k/n, 2*pi*(k+1)/n
            B.vlak(mat, [st.p(u+r0*cos(a), z+r0*sin(a), diep), st.p(u+r1*cos(a), z+r1*sin(a), diep),
                         st.p(u+r1*cos(b), z+r1*sin(b), diep), st.p(u+r0*cos(b), z+r0*sin(b), diep)])

    # De lijst van F33161: een schuine kant naar het glas, een vlakke band en een smalle rib. Het profiel is op het oog (C).
    n = 64 if B.detail != 1 else 24
    lijst = [(r, d), (r+.03, voor+.02), (r+.08, voor+.02), (r+.09, voor+.036), (r+.11, voor+.036), (r+.12, voor)]
    for (r0, d0), (r1, d1) in zip(lijst, lijst[1:]):
        for k in range(n):
            a, b = 2*pi*k/n, 2*pi*(k+1)/n
            B.vlak("snijwerk", [st.p(u+q*cos(t), z+q*sin(t), e) for q, t, e in ((r0, a, d0), (r1, a, d1), (r1, b, d1), (r0, b, d0))])
    # De buitenzijde is leesbaar vanaf het plein. In F33161 staat I links van XII.
    g = d+.022
    ring("ijzer", r*.945, r*.967, g)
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
        om = -1 if h in ONDERSTE_UREN else 1
        for j, letter in enumerate(tekst):
            x = (j-(len(tekst)-1)/2)*.054
            benen = {"I": [(0, 0)], "X": [(-.022, .022), (.022, -.022)],
                     "V": [(-.022, 0), (.022, 0)]}[letter]
            for boven, onder in benen:
                B.staaf("ijzer", punt(om*(x+boven), .744+om*.086), punt(om*(x+onder), .744-om*.086), .009*r, 6)
        w = .051 if h%2 == 0 else .024
        B.vlak("ijzer", [punt(-w, .081), punt(0, .47), punt(w, .081)])
        if B.detail == 2 and not getattr(B, "web", False):
            # Dunne stralen tussen de punten, en het roosje van zeven cirkeltjes in de binnenste ring.
            for t in (0, pi/12):
                p, q = (.11*sin(t), .11*cos(t)), (.5*sin(t), .5*cos(t))
                B.staaf("ijzer", punt(*p), punt(*q), .005*r, 4)
            for hart in ((.062,) if h%2 == 0 else ()) + ((0,) if h == 0 else ()):
                for j in range(14):
                    b, c = pi*j/7, pi*(j+1)/7
                    B.vlak("ijzer", [punt(w*cos(t), hart+w*sin(t)) for w, t in ((.02, b), (.033, b), (.033, c), (.02, c))])


def segment(l, r, aanzet, top, n=10):
    """Cirkelboog van rechts naar links door de twee geboorten en de kruin."""
    hart, half, hoog = (l+r)/2, (r-l)/2, top-aanzet
    straal = (half*half+hoog*hoog)/2/hoog
    a = acos((straal-hoog)/straal)
    return [(hart+straal*sin(a-2*a*k/n), top-straal+straal*cos(a-2*a*k/n)) for k in range(n+1)]


def omtrek(l, r, voet, aanzet, top, knik):
    """Opening met een boog in vijftien punten, linksom vanaf de rechtergeboorte."""
    return segment(l, r, aanzet, top)+[(l, knik), (l, voet), (r, voet), (r, knik)]


def nisrand(m, soort):
    """Van het wandvlak naar de raamplaat: [ruimte naast het glas, diepte achter de wand]."""
    n = m["negge_m"]
    return m["hoog_rand_m"] if soort == "hoog" else [[n, 0], [n, m["sprong_m"]]]


def nisdiepte(m, gaten, vloer):
    """De maten van een lange wand, met lage nissen die vóór het glas van de gevel blijven.

    Op 959-3210 staan het wandvlak, de stenen plaat met het kozijn, het blad en het glas achter elkaar. De plaat en het kozijn horen hier bij de hal, het
    blad en het glas bij de gevel. Aan het perron ligt het glas maar 0,10 m achter het wandvlak, tegen 0,26 m op het blad (glas_m in interieur.toml):
    met de sprong van het blad stonden plaat en kozijn daar achter de ruit. De sprong wordt dan kleiner, en de schuine hoek van de nis gaat mee.
    Vóór het glas blijft 0,04 m over voor het ijzeren raam van raamwerk()."""
    vrij = min((-d for _, _, rand, d in gaten if min(z for _, z in rand) < vloer+2), default=1)-.04
    f = min(1, vrij/m["sprong_m"])
    schuin, terug, *hoogten = m["nishoek_m"]
    return {**m, "sprong_m": m["sprong_m"]*f, "nishoek_m": [schuin, terug*f, *hoogten]}


def gevelmaten(p, wand):
    """Zware roeden (boven de vloer) en voet van de hoge vensters. Ze volgen de gevel in gebouw.toml, want het is hetzelfde venster."""
    plein, risaliet = p.m["raam_roeden_m"], p.r["raam_roeden_m"]
    if wand == "perron":        # niet te zien: de roeden van het plein, en daarboven die van het risaliet
        return {"hoge_roeden_m": [h-p.z for h in (*plein[1:], risaliet[-1], 2*risaliet[-1]-risaliet[-2])]}
    deel = p.r if wand == "risaliet" else p.m
    maten = {"hoge_roeden_m": [h-p.z for h in deel["raam_roeden_m"]], "hoog_afzaat_m": deel["raam_afzaat_m"]}
    if wand == "risaliet":
        maten["drielicht"] = p.m["onder_luifel"]
    return maten


def hoogmaten(m, x):
    """De maten van een hoog venster. Aan het perron zijn de vensters in de middenbeuk hoger dan die in de zijbeuken."""
    return {**m, **m["hoog_midden"]} if "hoog_midden" in m and abs(x) < 4.5 else m


def openingen(gaten, vloer, klok):
    """Voeg samen wat binnen in één nis zit: de deur of het onderste vensterdeel met de lichten erboven, en het middelste
    venster van het risaliet met de klok. Die laatste krijgt als rand de cirkel van de klok, met daarna de voet van het venster."""
    laag, hoog = {}, []
    for g in gaten:
        if min(z for _, z in g[2]) < vloer+4:
            laag.setdefault(round((g[0]+g[1])/2, 1), []).append(g)
        else:
            hoog.append(g)
    uit = []
    for rij in laag.values():
        links, rechts, rand, _ = max(rij, key=lambda g: max(z for _, z in g[2]))
        oud, voet = min(z for _, z in rand), min(z for g in rij for _, z in g[2])
        if voet > vloer+2.5:
            voet = vloer                    # een pleindeur: de bladen met hun ruiten zijn losse voorwerpen (pleindeuren)
        uit.append((links, rechts, [(u, voet if z == oud else z) for u, z in rand], max(g[3] for g in rij)))
    if klok:
        rond = next(g for g in hoog if len(g[2]) > 20)
        midden = [g for g in hoog if abs(g[0]+g[1]-rond[0]-rond[1]) < 2.4]
        hoog = [g for g in hoog if g not in midden]
        venster = max((g for g in midden if g is not rond), key=lambda g: g[1]-g[0])
        voet = min(z for _, z in venster[2])
        uit.append((*venster[:2], rond[2]+[(venster[0], voet), (venster[1], voet)], max(g[3] for g in midden)))
    return uit+hoog


def klokboog(u, z, r, voet, n):
    """Omtrek van de nis om de klok: van de rechtervoet over de ronde boog naar de linkervoet."""
    return [(u+r, voet)]+[(u+r*cos(pi*k/n), z+r*sin(pi*k/n)) for k in range(n+1)]+[(u-r, voet)]


def klokraam(B, st, u, voet, d, m, zk, rk, vloer):
    """Het middelste venster van het risaliet en de klok in één stenen plaat (F33161, 959-3211): twee lichten, de lijst van de
    klok en aan weerszijden een driehoekje glas."""
    k, z = m["klok"], vloer
    half, (n, diep) = k["half_m"], k["rand_m"][-1]
    voor, rand, gat = -diep, half+n, rk+.06
    kop, split = [z+h for h in k["koppen_m"]], z+k["koppen_m"][1]+m["hoog_kant_m"][0][0]+.05
    raamwerk(B, st, u-half, u+half, n, voet, lambda _: split, d, voor, [kop]*2, {**m, "stijl_m": k["stijl_m"]}, m["hoog_kant_m"], [z+h for h in m["hoge_roeden_m"]],
             m["hoog_voetje_m"], m["hoog_dorpel_m"])
    (a, laag, boven), (punt, mid) = k["driehoek_m"]
    laag, boven, mid = z+laag, z+boven, z+mid
    delen = 24 if B.detail != 1 else 10
    us = {s*v for s in (-1, 1) for v in (0, a, punt, gat, rand, *(gat*sin(pi*i/2/delen) for i in range(delen)), *(rand*sin(pi*i/2/delen) for i in range(delen)))}
    us = sorted(us)

    def rond(v, r):
        return max(0, r*r-v*v)**.5

    def plaat(p, q, onder, top):
        B.vlak("snijwerk", [st.p(u+p, onder(p), voor), st.p(u+q, onder(q), voor), st.p(u+q, top(q), voor), st.p(u+p, top(p), voor)])

    for p, q in zip(us, us[1:]):
        if q-p < 1e-6:
            continue
        v = abs(p+q)/2
        plek = lambda e, h: mid+(h-mid)*(abs(e)-punt)/(a-punt)
        lagen = [lambda e: split]
        if punt < v < a:
            lagen += [lambda e: plek(e, laag), lambda e: plek(e, boven)]
        if v < gat:
            lagen += [lambda e: zk-rond(e, gat), lambda e: zk+rond(e, gat)]
        lagen.append(lambda e: zk+rond(e, rand))
        for onder, top in zip(lagen[::2], lagen[1::2]):
            plaat(p, q, onder, top)
    for s in (-1, 1):
        hoek = [(u+s*a, laag), (u+s*a, boven), (u+s*punt, mid)][::s]
        for p, q in zip(hoek, hoek[1:]+hoek[:1]):
            B.vlak("snijwerk", [st.p(*q, voor), st.p(*p, voor), st.p(*p, d), st.p(*q, d)])
    wijzerplaat(B, st, u, zk, rk, d, voor)


def nissen(B, st, lengte, vloer, dek, gaten, m, grenzen):
    """De lange wanden van 959-3210. Elke opening staat tussen de punten van twee wandpijlers.

    De wand springt haaks terug naar de stenen raamplaat (raamwerk). De hoek van een lage nis is
    schuin; die kant loopt boven de tegels uit in een rechte hoek. Achter het glas loopt
    een negge naar het glas van de gebouwde gevel. Die mag scheef zijn: de gevel (A1.3) staat
    tot 0,3 m naast de plattegrond. Geeft terug: l, r, omtrek, diepte, soort, lichten.
    """
    uit = []
    tegel = vloer+m["tegel_m"]
    for links, rechts, rand, d in gaten:
        x = st.p((links+rechts)/2, 0).x
        voet, top = min(z for _, z in rand), max(z for _, z in rand)
        laag = voet < vloer+2
        if not laag:
            voet += m["hoog_afzaat_m"]-m["hoog_dorpel_m"]["voet"]
        if "klok" in m and len(rand) > 20:
            k = m["klok"]
            zk, rk = (max(z for _, z in rand[:-2])+min(z for _, z in rand[:-2]))/2, (max(z for _, z in rand[:-2])-min(z for _, z in rand[:-2]))/2
            u, half, n = (links+rechts)/2, k["half_m"], k["rand_m"][0][0]
            diep = max(d+.02, -k["glas_m"])
            vorm = omtrek(u-half-n, u+half+n, voet, zk, zk+half+n, zk-.1)
            uit.append((u-half, u+half, vorm, diep, "klok", (zk, rk), [(vorm, 0)], None, d, None))
            continue
        hart, breed, *rest = min(m["laag" if laag else "hoog"], key=lambda o: abs(o[0]-x))
        soort, lichten = rest if laag else ("hoog", 2)
        u = (hart-st.o.x)*st.u.x
        l, r = u-breed/2, u+breed/2
        aanzet = max(z for v, z in rand if v == links)
        if len(rand) == 13:
            boog = rand[:11]
        elif len(rand) == 11:
            boog = segment(links, rechts, aanzet, top)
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
            hm = hoogmaten(m, x)
            top += hm["hoog_kruin_m"]
            aanzet = top-hm["hoog_boog_m"]
        diep = max(d+.02, -m["glas_m" if laag else "hoog_glas_m"])
        ringen = [(omtrek(l-n, r+n, onder, aanzet, top+n, knik), -v) for n, v in nisrand(m, soort)]
        if laag:
            n, (schuin, terug) = m["negge_m"]+m["nishoek_m"][0], m["nishoek_m"][:2]
            ringen[:1] = [(omtrek(l-n, r+n, onder, aanzet, top+n, knik), 0), (ringen[0][0], -terug)]
        glas = omtrek(l, r, voet, aanzet, top, max(knik, voet+.01))
        # Het middelste van drie lichten kan hoger komen dan de rand naast het glas; de ruit loopt daar achter de plaat door.
        kop = max(k[1] for k in m["koppen_m"][str(lichten)])+.03 if laag else 0
        ruit = omtrek(l, r, voet, aanzet, max(top, vloer+kop), max(knik, voet+.01))
        uit.append((l, r, glas, diep, soort, lichten, ringen, buiten, d, ruit))

    def strook(a, da, b, db, mat, bodem=True):
        for i, (p, q) in enumerate(zip(a, a[1:]+a[:1])):
            if i == 12 and not bodem:
                continue
            s, t = b[i], b[(i+1) % len(b)]
            stof = mat[0] if i < 11 or i == 14 else mat[1]
            if stof and p != q:
                B.vlak(stof, [st.p(*p, da), st.p(*q, da), st.p(*t, db), st.p(*s, db)])

    def nishoek(a, da, b, db, voet):
        """Schuine kant om de boog en langs de zijden, met onderaan een stop boven de tegellijst."""
        for i in range(10):
            B.vlak("kalk", [st.p(*a[i], da), st.p(*a[i+1], da), st.p(*b[i+1], db), st.p(*b[i], db)])
        begin, vol = (tegel+h for h in m["nishoek_m"][2:])
        for i, s in ((10, 1), (0, -1)):
            (u, top), w = a[i], b[i][0]
            for mat, *hoek in (("kalk", (u, voet, da), (w, voet, da), (w, begin, da), (u, begin, da)),
                               ("voet", (w, voet, da), (w, voet, db), (w, tegel, db), (w, tegel, da)),
                               ("kalk", (w, tegel, da), (w, tegel, db), (w, begin, db), (w, begin, da)),
                               ("kalk", (u, begin, da), (w, begin, da), (u, vol, da)),
                               ("kalk", (w, begin, da), (w, begin, db), (w, vol, db)),
                               ("kalk", (u, vol, da), (w, begin, da), (w, vol, db)),
                               ("kalk", (u, vol, da), (w, vol, db), (w, top, db), (u, top, da))):
                B.vlak(mat, [st.p(*q) for q in hoek][::s])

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
    def kloknis(u, voet, diep, zk, rk, kruin, d):
        """De nis om venster en klok loopt recht op en eindigt in een ronde boog om het hart van de klok."""
        k = m["klok"]
        half, n = k["half_m"], 32 if B.detail != 1 else 12
        ringen = [(klokboog(u, zk, half+b, voet, n), -v) for b, v in k["rand_m"]]
        for p, q in zip(ringen[0][0][1:-1], ringen[0][0][2:-1]):
            B.vlak("kalk", [st.p(*q), st.p(*p)]+[st.p(v, kruin) for v, z in (p, q) if z < kruin-.0001])
        # De bank van de nis, tot de raamplaat. De voet ligt hoger dan de dorpel van de gevel: zonder bank kijk je er onderdoor naar buiten.
        for (a, da), (b, db) in zip(ringen, ringen[1:]):
            B.vlak("kalk", [st.p(*a[-1], da), st.p(*a[0], da), st.p(*b[0], db), st.p(*b[-1], db)])
        ringen.append((ringen[-1][0], d))
        for (a, da), (b, db) in zip(ringen, ringen[1:]):
            for p, q, t, s in zip(a, a[1:], b[1:], b):
                B.vlak("kalk", [st.p(*p, da), st.p(*q, da), st.p(*t, db), st.p(*s, db)])
        kop = vloer+k["koppen_m"][1]+.02
        B.vlak("matglas", [st.p(v, z, diep) for v, z in ((u-half, voet), (u+half, voet), (u+half, kop), (u-half, kop))])
        (a, laag, boven), (punt, mid) = k["driehoek_m"]
        for s in (-1, 1):
            B.vlak("matglas", [st.p(u+s*v, vloer+z, diep) for v, z in ((a, laag), (a, boven), (punt, mid))][::s])
        c = 64 if B.detail != 1 else 24
        B.vlak("uurglas", [st.p(u+rk*cos(2*pi*i/c), zk+rk*sin(2*pi*i/c), diep) for i in range(c)])

    for l, r, glas, diep, soort, lichten, ringen, buiten, d, ruit in uit:
        rand = ringen[0][0]
        kruin = max(z for _, z in rand)
        if soort == "klok":
            kloknis((l+r)/2, rand[12][1], diep, *lichten, kruin, d)
            continue
        for p, q in zip(rand[:10], rand[1:11]):
            B.vlak("kalk", [st.p(*q), st.p(*p)]+[st.p(u, kruin) for u, z in (p, q) if z < kruin-.0001])
        if soort != "hoog":
            nishoek(*ringen[0], *ringen[1], rand[12][1])
            ringen = ringen[1:]
        for (a, da), (b, db) in zip(ringen, ringen[1:]):
            strook(a, da, b, db, ("kalk", "voet" if soort != "hoog" else "kalk"), soort == "hoog")
        if soort == "deur":
            a, b = ringen[0][0][12][0], ringen[0][0][13][0]
            # De vloerplaten van 959-3210 lopen door tot de deur (issue 14). Aan het perron is dat het blad, een centimeter achter het glas erboven.
            B.kies("tegels")
            eind = m.get("drempel_m", d-.01)
            B.vlak("tegel", [st.p(a, vloer, eind), st.p(a, vloer, -m["vlak_m"]), st.p(b, vloer, -m["vlak_m"]), st.p(b, vloer, eind)])
            B.kies("hal")
        plein = soort == "deur" and "drempel_m" in m
        # Het glas in lood zit alleen boven de kroonlijst; daaronder draaien de deuren (pleindeuren en perrongevel), met hun eigen ruiten.
        onder = vloer+m["deur_m"][1]-.1 if soort == "deur" else None
        if soort == "deur" and not plein:       # de bladen van de gevel staan niet recht achter de nis: de negge ook alleen boven de kroonlijst
            ruit, buiten = (rand[:11]+[(u, onder) for u, _ in rand[11:]] for rand in (ruit, buiten))
        strook(ruit, diep, buiten, d, ("kalk", "voet"), not plein)
        if plein:
            # De stenen drempel hoort bij de gevel. Hier ligt er een vlak net onder, voor de kijker die de hal zonder de gevel toont.
            B.vlak("voet", [st.p(a, vloer-.003, d), st.p(a, vloer-.003, eind), st.p(b, vloer-.003, eind), st.p(b, vloer-.003, d)])
        if soort == "deur":
            ruit = [q for q in ruit if q[1] > onder]+[(ruit[12][0], onder), (ruit[13][0], onder)]
        punten = [st.p(*q, diep) for q in ruit]
        if soort == "deur" and "drielicht" in m:
            drielichtglas(B, "matglas", punten, m["drielicht"])
        else:
            B.vlak("matglas", punten)
    # Sluit de sprong naar de wang van het risaliet of naar de kopwand: die eindigen op de wanddikte van [hal].
    for u, s in ((0, 1), (lengte, -1)) if m["vlak_m"] else ():
        if m["vlak_m"] < 0 or abs(st.p(u, 0).x) < m["muurzuil_m"][1]:
            hoek = [st.p(u, vloer), st.p(u, vloer, -m["vlak_m"]), st.p(u, dek(u), -m["vlak_m"]), st.p(u, dek(u))]
            B.vlak("kalk", hoek[::-s])
    print(f"lange wand: {len(uit)} openingen bij {tuple(round(v, 2) for v in st.o)}")
    return [o[:6] for o in uit]


def bovenlichtijzer(B, st, a, b, voet, geboorte, top, d, boog, gevel):
    """Binnenzijde van een licht van het risaliet. F33161 en F65729 tonen op alle drie dezelfde rijen.
    De middelste ruit heeft bovenin één rij meer. Maten van het ijzerprofiel en de verankering zijn C."""
    fijn = B.detail != 1
    n = len(boog)-1
    buiten = [(b, voet), *boog, (a, voet)]

    def binnen(k):
        return [(b-k, voet+k), *segment(a+k, b-k, geboorte, top-k, n), (a+k, voet+k)]

    # Het raam volgt de hele boog en draait terug tot op het glas. Kleine schuinte aan de binnenrand.
    if fijn:
        ringen = [(buiten, 0), (buiten, .014), (binnen(.024), .014), (binnen(.028), .010), (binnen(.028), 0)]
    else:
        ringen = [(buiten, .014), (binnen(.028), .014)]
    for (p, x), (q, y) in zip(ringen, ringen[1:]):
        for i in range(len(p)):
            B.vlak("ijzer", [st.p(*p[i-1], d+x), st.p(*p[i], d+x), st.p(*q[i], d+y), st.p(*q[i-1], d+y)])

    # Zelfde ijzeren bindroeden als in perrongevel._raam, om de twee rijen glas in lood.
    begin, rij = gevel["roeden_m"]
    for i in range(1, int((top-begin)/(2*rij))+1):
        z = begin+2*i*rij
        if gevel["dorpel_m"][0]+.10 < z < top-.085:
            if fijn:
                # De uiteinden steken over de rand en verdwijnen in de schuine dagkant.
                profiel = [(-.008, .012), (.008, .012), (.008, .027), (.005, .030), (-.005, .030), (-.008, .027)]
                for h, k in zip(profiel, profiel[1:]+profiel[:1]):
                    B.vlak("ijzer", [st.p(u, z+v, d+w) for u, (v, w) in
                                      ((a-.026, h), (a-.026, k), (b+.026, k), (b+.026, h))])
            else:
                B.vlak("ijzer", [st.p(u, z+v, d+.020) for u, v in ((a, -.008), (b, -.008), (b, .008), (a, .008))])


def raamwerk(B, st, l, r, n, voet, boog, d, voor, koppen, m, kant, stap, voetje=None, dorpel=None, stijl=None, drielicht=None):
    """Stenen plaat in de nis, met per licht een opening met een geprofileerde kant en een eigen boogje.

    n = plaat naast het glas, voor en d = diepte van plaat en glas, boog = geboorte en kruin van
    de opening, een functie voor de bovenkant van de plaat, of de hoogte van een tussendorpel boven rechte lichten. koppen = geboorte en kruin per licht.
    kant = de kant om het licht, van de plaat naar het glas: [ruimte naast het glas, diepte achter de plaat]; de laatste stap eindigt op het glas.
    Met een voetje eindigt die kant boven de dorpel op een blokje (F33161, F65729, F65733): hoogte van het blokje, en waar de kant vol is.
    stap = afstand van de roeden, of de hoogten van de zware; dan zit er halverwege steeds een dunne tussen.
    dorpel = het metselwerk onder het glas van een hoog venster, zie tegeldorpel. stijl = breedte tussen twee lichten, van glas tot glas.
    """
    onder = voet
    if dorpel:
        voet += dorpel["voet"]
    stijl, aantal = stijl or m["stijl_m"], len(koppen)
    if drielicht:
        # HUA 959-3205. Dezelfde stijlen en smallere zijlichten als aan de buitenkant (pleinramen.onderopening).
        f, hart = drielicht["licht_verhouding"], (l+r)/2
        c = ((r-l)/2-drielicht["stijl_m"]["drie"])/(1+2*f)
        vakken = [(l, l+2*f*c), (hart-c, hart+c), (r-2*f*c, r)]
    else:
        breed = (r-l-(aantal-1)*stijl)/aantal
        vakken = [(l+i*(breed+stijl), l+i*(breed+stijl)+breed) for i in range(aantal)]
    if isinstance(boog, tuple):
        half, hoog = (r-l)/2+n, boog[1]+n-boog[0]
        straal = (half*half+hoog*hoog)/2/hoog

    boogjes = isinstance(boog, tuple) or callable(boog)
    # De lichte versie krijgt één schuine kant in plaats van het profiel, en geen dunne roeden.
    profiel = [(k, voor-diep) for k, diep in (kant if B.detail != 1 else kant[:1])]+[(0, d)]
    rand = profiel[0][0]

    def kruin(u):
        if callable(boog):
            return boog(u)
        if not boogjes:
            return boog
        return boog[1]+n-straal+max(0, straal*straal-(u-(l+r)/2)**2)**.5+.008

    def streep(u, v, a, b):
        B.vlak("ijzer", [st.p(u, a, d+.014), st.p(v, a, d+.014), st.p(v, b, d+.014), st.p(u, b, d+.014)])

    grenzen = [l-n, *(u for a, b in vakken for u in (a-rand, b+rand)), r+n]
    for u, v in zip(grenzen[::2], grenzen[1::2]):
        B.vlak("snijwerk", [st.p(u, onder, voor), st.p(v, onder, voor), st.p(v, kruin(v), voor), st.p(u, kruin(u), voor)])
    laag, hoog = voetje or (0, 0)
    for (a, b), (geboorte, top) in zip(vakken, koppen):
        delen_boog = 16 if drielicht and B.detail != 1 else 6
        if drielicht:
            bovenlichtijzer(B, st, a, b, voet, geboorte, top, d, segment(a, b, geboorte, top, delen_boog), drielicht)
            hoogten = []
        elif isinstance(stap, list):
            hoogten = [voet, *(z for z in stap if z < geboorte-.1)]
            for z, w in zip(hoogten, hoogten[1:]) if B.detail != 1 else ():
                streep(a, b, (z+w)/2-.005, (z+w)/2+.005)
        else:
            delen = max(1, round((geboorte-voet)/stap))
            hoogten = [voet+(geboorte-voet)*i/delen for i in range(delen+1)]
        for z in hoogten:
            streep(a, b, z-.011, z+.011)
        if not drielicht:
            streep(a, a+.028, voet, geboorte)
            streep(b-.028, b, voet, geboorte)
        begin = voet+hoog
        for u, s in ((a, 1), (b, -1)):
            vlakken = [[st.p(u-s*k, begin, x), st.p(u-s*q, begin, y), st.p(u-s*q, geboorte+(0 if boogjes else q), y),
                        st.p(u-s*k, geboorte+(0 if boogjes else k), x)] for (k, x), (q, y) in zip(profiel, profiel[1:])]
            if voetje:
                h = voet+laag
                vlakken += [[st.p(u, h, voor), st.p(u-s*q, begin, y), st.p(u-s*k, begin, x)] for (k, x), (q, y) in zip(profiel, profiel[1:])]
                vlakken += [[st.p(u-s*rand, onder, voor), st.p(u, onder, voor), st.p(u, h, voor), st.p(u-s*rand, begin, voor)],
                            [st.p(u, onder, voor), st.p(u, onder, d), st.p(u, begin, d), st.p(u, h, voor)]]
            for vlak in vlakken:
                B.vlak("snijwerk", vlak[::s])
        if dorpel:
            tegeldorpel(B, st, a, b, onder, voet, voor, d, dorpel)
        if not boogjes:
            h = geboorte+rand
            for (k, x), (q, y) in zip(profiel, profiel[1:]):
                B.vlak("snijwerk", [st.p(a-q, geboorte+q, y), st.p(a-k, geboorte+k, x), st.p(b+k, geboorte+k, x), st.p(b+q, geboorte+q, y)][::-1])
            B.vlak("snijwerk", [st.p(a-rand, h, voor), st.p(b+rand, h, voor), st.p(b+rand, boog, voor), st.p(a-rand, boog, voor)])
        else:
            bogen = [segment(a-k, b+k, geboorte, top+k, delen_boog) for k, _ in profiel]
            # De ijzeren rand langs het glas loopt over het boogje door.
            if not drielicht:
                smal = segment(a+.028, b-.028, geboorte, top-.028, 6)
                for (u, x), (v, y), (p, h), (q, k) in zip(bogen[-1], bogen[-1][1:], smal, smal[1:]):
                    B.vlak("ijzer", [st.p(q, k, d+.014), st.p(p, h, d+.014), st.p(u, x, d+.014), st.p(v, y, d+.014)])
            for (p, h), (q, k) in zip(bogen[0], bogen[0][1:]):
                B.vlak("snijwerk", [st.p(q, k, voor), st.p(p, h, voor), st.p(p, kruin(p), voor), st.p(q, kruin(q), voor)])
            for buiten, binnen, (_, x), (_, y) in zip(bogen, bogen[1:], profiel, profiel[1:]):
                for p, q, u, v in zip(buiten, buiten[1:], binnen, binnen[1:]):
                    B.vlak("snijwerk", [st.p(*v, y), st.p(*u, y), st.p(*p, x), st.p(*q, x)])


def tegeldorpel(B, st, a, b, onder, glas, voor, d, m):
    """Onder een licht van een hoog venster: vlak pleister, iets achter de raamplaat, en een schuin vlak naar het glas met rijen
    donkere tegeltjes (F65733)."""
    vlak, begin = voor-m["terug"], glas-m["schuin"]
    B.vlak("kalk", [st.p(a, onder, voor), st.p(b, onder, voor), st.p(b, onder, vlak), st.p(a, onder, vlak)])      # de bank van de nis houdt op bij de raamplaat
    B.vlak("kalk", [st.p(a, onder, vlak), st.p(b, onder, vlak), st.p(b, begin, vlak), st.p(a, begin, vlak)])
    B.vlak("kalk", [st.p(a, begin, vlak), st.p(b, begin, vlak), st.p(b, glas, d), st.p(a, glas, d)])

    def op(z):
        return vlak+(d-vlak)*(z-begin)/(glas-begin)+.003
    aantal = m["aantal"] if B.detail != 1 else 1
    steek, naad = (b-a)/aantal, m["naad"]/2
    for hoog, laag in m["rijen"]:
        z, w = glas-laag, glas-hoog
        for i in range(aantal):
            u, v = a+i*steek+naad, a+(i+1)*steek-naad
            B.vlak("dorpeltegel", [st.p(u, z, op(z)), st.p(v, z, op(z)), st.p(v, w, op(w)), st.p(u, w, op(w))])


def haldeur(B, p, st, l, r, z, voor, d, kroonlijst):
    """Een deur naar het perron, van de hal uit gezien: het blad van de gevel (perrongevel.haldeur_van_binnen) met het kozijn en de kroonlijst van de
    pleindeuren eromheen. Zo zijn de deuren van binnen en van buiten gelijk, ook van kleur. l en r: de grenzen van de nis; voor: de voorkant
    van de stenen plaat erboven; d: de diepte van het glas daarin.

    De ruiten van de gevel zijn in de Blender-renders ondoorzichtig. Daarvoor komen er lichte ruiten voor, net als bij de pleindeuren."""
    gevel, half, blad, ruiten = haldeur_van_binnen(B, p.perron, st.p((l+r)/2, 0).x, z)
    hart, diep = (gevel.o.x-st.o.x)*st.u.x, (gevel.p(0, 0, blad)-st.o).dot(st.n)
    q = p.perron["benedenzone"]["hal"]["deur"]
    lijn = [(hart+u, v) for u, v in contour(half, q["top_m"]-z, q["hoek_m"], z)]
    halkozijn(B, st, l, r, z, lijn, voor, diep-.005, d, z+kroonlijst, p.m["onder_luifel"]["deurkozijn"]["binnenlijst_m"])
    if B.detail == 1:           # de kijker toont de hal zonder de gevel
        for ruit in ruiten:
            B.vlak("uurglas", ruit)
    else:
        B.vormen.setdefault("daglicht", []).extend(("uurglas", ruit) for ruit in ruiten)


def wandpijlers(B, p, st, lengte, gaten, m, lijst, rand):
    """Kruisvormige pijlers met console, die de voorbogen onder de gaanderij dragen."""
    z, boven = p.z, p.z+p.data["gaanderij"]["rand_m"][1]
    v = m["voorboog"]
    voor = rand-v["terug_m"]
    achterkant = voor-v["diep_m"]
    pijlertop, muurtop = z+v["lijst_m"][1], z+v["lijst_muur_m"][1]

    def plaats(x):
        return (x-st.o.x)*st.u.x

    # hart en uitsprong van alles wat een voorboog draagt; de pleinwand loopt per zijbeuk van de kopwand tot de muurzuil
    dragers = [(u, 0) for u in (0, lengte) if abs(st.p(u, 0).x) > m["stammen"][-1][0]]
    for x, b, diep in m["stammen"]:
        u = plaats(x)
        if not 0 < u < lengte:
            continue
        dragers.append((u, diep))
        voet, helling = m["stamplint_m"]
        e = m["stamplint_uit_m"]
        schuin, begin, vol = m["stamschuin_m"]

        def schil(laag, hoog, onder, boven, mat, c0=0, c1=0):
            """Drie zijden van de stam, met een schuine kant c op de hoeken aan de halzijde."""
            p, q = ([st.p(u-b/2-w, h, -.01), st.p(u-b/2-w, h, diep+w-c), st.p(u-b/2-w+c, h, diep+w),
                     st.p(u+b/2+w-c, h, diep+w), st.p(u+b/2+w, h, diep+w-c), st.p(u+b/2+w, h, -.01)]
                    for h, w, c in ((z+laag, onder, c0), (z+hoog, boven, c1)))
            for i in range(5):
                if i in (1, 3) and not c1:
                    continue
                B.vlak(mat, [p[i], p[i+1], q[i+1], q[i]] if c0 or i not in (1, 3) else [p[i], q[i+1], q[i]])

        # Voetblok met afschuining, een rechte hoek en daarboven de schuine kant tot onder de lijst (F65729).
        schil(0, voet, e, e, "steen")
        schil(voet, helling, e, 0, "steen")
        schil(helling, begin, 0, 0, "steen")
        schil(begin, vol, 0, 0, "steen", 0, schuin)
        schil(vol, pijlertop-z, 0, 0, "steen", schuin, schuin)
        for h in m["stamvoeg_m"]:
            schil(h-.004, h+.004, .001, .001, "voet", schuin, schuin)
        if "console" in m:
            voluutconsole(B, st, u, z, diep, voor, m["console"])
        else:
            console(B, st, u, m["console_breed_m"], z, diep, voor, m["console_m"])
        # Boven de gaanderij gaat hij verder als penant (interieur_gaanderij).
    a, b, diep = m["muurzuil_m"]
    for s, as_ in zip((-1, 1), p.assen):
        u, u0, u1 = (plaats(x) for x in (as_, s*a, s*b))
        if -.2 < u < lengte+.2:
            u0, u1 = sorted((u0, u1))
            dragers.append((u, 0))
            # De korte muur naar de muurzuil: pleister en tegels, alleen het eind is van steen.
            # Aan het plein loopt de muur naar de middenbeuk door als zijmuur van het risaliet, zonder
            # stenen eind (F65729). Die hoort bij B1.5; dit deel blijft er 1,5 cm achter.
            if st.n.y > 0:
                u0, u1 = sorted((plaats(s*(a+.03)), plaats(s*b)))
            eind, banden = diep-.17, m["banden_m"]
            if "muurkop_m" in m:
                # Aan het perron is alleen de kop van steen, met een breder blok op de hoogte van het kapiteel (F65731).
                eind, banden = diep-.02, banden[:-1]
                laag, hoog, tot = m["muurkop_m"]
                B.sdoos(st, "steen", u0-.02, u1+.02, z+laag, z+hoog, tot, diep+.01)
            B.sdoos(st, "kalk", u0, u1, z, muurtop, -.15, eind)
            B.sdoos(st, "steen", u0-.012, u1+.012, z, muurtop, eind, diep)
            lagen = makkum.lagen(p, m["plint_m"], m["tegel_m"], m["lijst_m"], m["plint_uit_m"])
            for laag, hoog, stof, uit in [*lagen, *[(*band, "steen", .006) for band in banden]]:
                B.sdoos(st, stof, u0-uit, u1+uit, z+laag, z+hoog, -.1, eind)
    bogenrij(B, p, st, lengte, v, m["bloklijst_m"], dragers, m["schot_m"]/2, voor, boven, m["muurzuil_m"][:2])


def langewand(B, p, st, lengte, gaten, m, lijst):
    """Tegels, banden, deuren en ramen van de lange wanden, met de wandpijlers ervoor."""
    z, n, sprong = p.z, m["negge_m"], m["sprong_m"]
    lam = p.data["lambrisering"]
    bies = lam["bies_m"]
    tegel, plint, uit = m["tegel_m"], m["plint_m"], m["plint_uit_m"]
    schuin, terug = m["nishoek_m"][:2]

    def klokblokken(u, zk, rk):
        """Vijf donkere blokken in de lichte boog om de klok, om de dertig graden (F33161)."""
        r0 = m["klok"]["half_m"]+m["klok"]["rand_m"][0][0]
        w = .15/r0
        for hoek in (30, 60, 90, 120, 150):
            a = hoek*pi/180
            p, q, s, t = ((u+e*cos(b), zk+e*sin(b)) for e, b in ((r0, a-w), (r0+m["klok"]["blok_m"], a-w*.8), (r0+m["klok"]["blok_m"], a+w*.8), (r0, a+w)))
            B.vlak("steen", [st.p(*o, .012) for o in (p, q, s, t)])
            for e, f in ((p, q), (q, s), (s, t), (t, p)):
                B.vlak("steen", [st.p(*e), st.p(*f), st.p(*f, .012), st.p(*e, .012)])

    def boogblokken(l, r, aanzet, top, randen, band, voeg=None):
        """Vijf donkere blokken in de lichte boog om de opening (F33161, F65733). De onderste twee staan op een band.

        randen = van het wandvlak de nis in: [ruimte naast het glas, diepte achter de wand]; band = onderkant van die twee.
        voeg = dunne voeg om de lichte boogstenen: afstand tot de hoek van de nis, breedte."""
        # Een blok ligt 12 mm voor de wand en loopt over de schuine kant de nis in.
        lang = m["blok_m"]-(randen[0][0]-randen[1][0])
        e, buiten = randen[1][0]-.006, randen[0][0]
        voorkant = segment(l-buiten, r+buiten, aanzet, top+buiten)
        dagkant = [(segment(l-k+.006, r+k-.006, aanzet, top+k-.006), -v) for k, v in randen[1:]]
        half, hoog = (r-l)/2+e, top+e-aanzet
        midden = ((l+r)/2, top+e-(half*half+hoog*hoog)/2/hoog)

        def op(ring, t):
            # Op de veelhoek van omtrek(), dan ligt het blok strak op de dagkant.
            i = min(9, int(t))
            return tuple(p+(q-p)*(t-i) for p, q in zip(ring[i], ring[i+1]))

        def uit(p, lang):
            x, y = p[0]-midden[0], p[1]-midden[1]
            k = lang/hypot(x, y)
            return p[0]+x*k, p[1]+y*k

        def zijkant(*rand):
            for p, q in zip(rand, rand[1:]):
                B.vlak("steen", [st.p(*p), st.p(*q), st.p(*q, .012), st.p(*p, .012)])

        for a, b in ((1.55, 2.7), (4.35, 5.65), (7.3, 8.45)):
            punten = [a, *range(int(a)+1, int(b)+1), b]
            for t, v in zip(punten, punten[1:]):
                p, q, x = op(voorkant, t), op(voorkant, v), .012
                B.vlak("steen", [st.p(*w, .012) for w in (p, uit(p, lang), uit(q, lang), q)])
                for ring, y in dagkant:
                    o, k = uit(op(ring, t), -.004), uit(op(ring, v), -.004)     # net vóór het pleister van de dagkant
                    B.vlak("steen", [st.p(*o, y), st.p(*p, x), st.p(*q, x), st.p(*k, y)])
                    p, q, x = o, k, y
            p, q = op(voorkant, a), op(voorkant, b)
            zijkant(p, uit(p, lang))
            zijkant(uit(q, lang), q)
        if voeg and B.detail != 1:
            a, b = voeg[0], sum(voeg)
            for p, q in zip(voorkant, voorkant[1:]):
                B.vlak("steen", [st.p(*w, .003) for w in (uit(p, a), uit(p, b), uit(q, b), uit(q, a))])
        # De onderste twee staan op de band en sluiten schuin aan op de boog.
        for i, s in ((0, 1), (10, -1)):
            p, o = voorkant[i], dagkant[0][0][i]
            q = uit(p, lang)
            u = o[0]+s*.25
            boven = p[1]+(q[1]-p[1])*abs(u-p[0])/abs(q[0]-p[0])
            hoek = [st.p(p[0], min(band, p[1]), .012), st.p(u, min(band, p[1]), .012), st.p(u, boven, .012), st.p(*p, .012)]
            B.vlak("steen", hoek[::s])
            zijkant(*[(u, min(band, p[1])), (u, boven), p][::s])
            if p[1]-band > .01:
                u, x = p[0], .012
                for ring, y in dagkant:
                    v = ring[i][0]
                    B.vlak("steen", [st.p(v, band, y), st.p(u, band, x), st.p(u, p[1], x), st.p(v, p[1], y)][::s])
                    u, x = v, y

    kop = m["plintkop_m"]

    def strip(mat, a, b, laag, hoog, voor, achter, onder=None):
        """Voorkant en bovenkant van een strook tussen de dagkanten, met `onder` ook de onderkant tot die diepte."""
        B.vlak(mat, [st.p(a, laag, voor), st.p(b, laag, voor), st.p(b, hoog, voor), st.p(a, hoog, voor)])
        B.vlak(mat, [st.p(a, hoog, voor), st.p(b, hoog, voor), st.p(b, hoog, achter), st.p(a, hoog, achter)])
        if onder is not None:
            B.vlak(mat, [st.p(a, laag, onder), st.p(b, laag, onder), st.p(b, laag, voor), st.p(a, laag, voor)])

    def tegelvak(a, b, laag, hoog, d):
        """Tegels met onder en boven een lichte rand."""
        for mat, u, v in (("kalk", laag, laag+bies), ("ruitjes", laag+bies, hoog-bies), ("kalk", hoog-bies, hoog)):
            B.vlak(mat, [st.p(a, u, d), st.p(b, u, d), st.p(b, v, d), st.p(a, v, d)])

    laag = sorted((o for o in gaten if o[4] in ("deur", "raam")), key=lambda o: o[0])
    hoog = sorted((o for o in gaten if o[4] in ("hoog", "klok")), key=lambda o: o[0])
    for l, r, glas, d, soort, lichten in gaten:
        voet, aanzet, top = glas[12][1], glas[0][1], glas[5][1]
        if soort == "klok":
            klokraam(B, st, (l+r)/2, voet, d, m, *lichten, z)
            klokblokken((l+r)/2, *lichten)
            continue
        if soort == "hoog":
            hm = hoogmaten(m, st.p((l+r)/2, 0).x)
            koppen = [[top-h for h in hm["hoog_kop_m"]]]*2
            boogblokken(l, r, aanzet, top, nisrand(m, soort), aanzet-hm["hoog_blokvoet_m"], m["hoog_voeg_m"])
        else:
            zij, midden = ([z+h for h in kop] for kop in m["koppen_m"][str(lichten)])
            koppen = [zij, midden, zij] if lichten == 3 else [zij]*2
            boogblokken(l, r, aanzet, top, [[n+schuin, 0], [n, terug], [n, sprong]], z+m["banden_m"][-1][1])
        ruim, voor = nisrand(m, soort)[-1]
        voor = -voor
        laagkant, voetje = [[m["raamkant_m"], 0]], m["voetje_m"]
        if soort == "raam":
            glas, boven = (z+h for h in m["raam_m"][1:3])
            onder = boven-m["kalf_m"]
            raamwerk(B, st, l, r, ruim, voet, onder, d, voor, [(glas, glas)]*lichten, m, laagkant, .39, voetje)
            raamwerk(B, st, l, r, ruim, boven, (aanzet, top), d, voor, koppen, m, laagkant, .39)
            a, b = l-n, r+n
            strip("steen", a, b, onder, boven, voor+.015, d, voor)
            if m["vlak_m"] < 0:
                # Aan het perron houdt de vloer van de hal op bij het wandvlak. In de nis loopt hij door tot onder de borstwering.
                e = nisrand(m, soort)[0][0]
                B.kies("tegels")
                B.vlak("tegel", [st.p(l-e, z+.001, voor), st.p(l-e, z+.001), st.p(r+e, z+.001), st.p(r+e, z+.001, voor)])
                B.kies("betimmering")
            # Borstwering met tegels in de nis, gelijk met de raamplaat.
            strip("voet", a, b, z, z+plint-kop, voor+uit, voor)
            strip("voet", a, b, z+plint-kop, z+plint, voor+uit+.015, voor, onder=voor+uit)
            # Twee herhalingen onder het raam aan het plein (F33161). De
            # resterende hoogte hoort bij de steen onder het kozijn.
            rand = voet-.18
            if "drempel_m" in m:
                rand = min(rand, z+plint+2*bies+4*p.data["tegels"]["ruit_m"])
            tegelvak(a, b, z+plint, rand, voor+.004)
            # Bij het plein sluit de onderkant van de bank met een schuine
            # neus op de opstand aan. Werkmaat naar F33161, geen wijziging aan glas of tegelvak.
            neus = "drempel_m" in m
            aanzet = voet-.095 if neus else voet-.055
            strip("steen", a, b, rand, aanzet, voor+.012, voor, onder=voor+.004)
            if neus:
                B.vlak("steen", [st.p(a, aanzet, voor+.012), st.p(b, aanzet, voor+.012),
                                 st.p(b, voet-.055, voor+.028), st.p(a, voet-.055, voor+.028)])
            strip("voet", a, b, voet-.055, voet, voor+.04, d, onder=voor+(.028 if neus else .012))
        elif soort == "deur":
            kroonlijst = m["deur_m"][1]
            if "drempel_m" in m:                # aan het plein
                blad, ruimte = -m["deur_glas_m"], 0 if m.get("stenen_posten") else n
                if m.get("stenen_posten"):
                    for a, b in ((l-n, l), (r, r+n)):
                        B.sdoos(st, "snijwerk", a, b, z, z+kroonlijst, blad, voor)
                q = p.m["onder_luifel"]
                x = deur_van(q, st.p((l+r)/2, 0).x)["x_m"]
                binnenkozijn(B, st, l-ruimte, r+ruimte, z, blad, kroonlijst, q, x, m["lichtvlak_y_m"], p.m["latei_m"]-z)
            else:
                haldeur(B, p, st, l-n, r+n, z, voor, d, kroonlijst)
            raamwerk(B, st, l, r, ruim, z+kroonlijst, (aanzet, top), d, voor, koppen, m, laagkant, .39, voetje,
                     drielicht=m.get("drielicht"))
        else:
            raamwerk(B, st, l, r, ruim, voet, (aanzet, top), d, voor, koppen, m, m["hoog_kant_m"], [z+h for h in m["hoge_roeden_m"]],
                     m["hoog_voetje_m"], m["hoog_dorpel_m"], m["hoog_stijl_m"])

    def dammen(rij, soort):
        """De wand tussen de openingen: begin, eind en of daar een opening begint."""
        e, begin, open_ = nisrand(m, soort)[0][0], 0, False
        for l, r, *_ in rij:
            if l-e-begin > .02:
                yield begin, l-e, open_, True
            begin, open_ = r+e, True
        if lengte-begin > .02:
            yield begin, lengte, open_, False

    def omloop(mat, a, b, links, rechts, laag, hoog, uit, onder=False):
        """Lijst of plint die aan beide kanten de hoek om gaat, de nis in."""
        x, y = a-uit*links, b+uit*rechts
        B.vlak(mat, [st.p(x, laag, uit), st.p(y, laag, uit), st.p(y, hoog, uit), st.p(x, hoog, uit)])
        for h, s in ((hoog, 1), (laag, -1))[:1+onder]:
            B.vlak(mat, [st.p(x, h, uit), st.p(y, h, uit), st.p(y, h, 0), st.p(x, h, 0)][::s])
        for u, v, open_, s in ((x, a, links, 1), (y, b, rechts, -1)):
            if open_:
                B.vlak(mat, [st.p(u, laag, -sprong), st.p(u, laag, uit), st.p(u, hoog, uit), st.p(u, hoog, -sprong)][::s])
                B.vlak(mat, [st.p(u, hoog, 0), st.p(v, hoog, 0), st.p(v, hoog, -sprong), st.p(u, hoog, -sprong)][::s])

    laagste, hoogste = list(dammen(laag, "laag")), list(dammen(hoog, "hoog"))
    for a, b in m["banden_m"]:
        for u, v, links, rechts in laagste:
            p, q = u+schuin*links, v-schuin*rechts
            B.vlak("steen", [st.p(p, z+a, .006), st.p(q, z+a, .006), st.p(q, z+b, .006), st.p(p, z+b, .006)])
            for x, k, open_, s in ((u-.006, p, links, 1), (v+.006, q, rechts, -1)):
                if open_:
                    B.vlak("steen", [st.p(x, z+a, -terug), st.p(k, z+a, .006), st.p(k, z+b, .006), st.p(x, z+b, -terug)][::s])
                    B.vlak("steen", [st.p(x, z+a, -sprong), st.p(x, z+a, -terug), st.p(x, z+b, -terug), st.p(x, z+b, -sprong)][::s])
    randen = nisrand(m, "hoog")
    kruin = max(glas[5][1]+randen[0][0] for _, _, glas, _, soort, _ in hoog if soort == "hoog")
    geboorte = {round(x, 3): glas[0][1] for l, r, glas, *_ in hoog for x in (l-randen[0][0], r+randen[0][0])}
    for a, b in m["hoge_banden_m"]:
        if z+a <= lijst:
            continue
        # Een band boven de nissen loopt door. De andere gaan de hoek om, tot de raamplaat (F65733, F65730).
        for u, v, links, rechts in hoogste if z+a < kruin else [(0, lengte, False, False)]:
            B.vlak("steen", [st.p(u, z+a, .006), st.p(v, z+a, .006), st.p(v, z+b, .006), st.p(u, z+b, .006)])
            for x, open_, s in ((u, links, 1), (v, rechts, -1)):
                if not open_ or z+b > geboorte[round(x, 3)]+.05:
                    continue
                p, y = x, .006
                for k, diep in randen[1:]:
                    q = x-s*(randen[0][0]-k+.006)
                    B.vlak("steen", [st.p(q, z+a, -diep), st.p(p, z+a, y), st.p(p, z+b, y), st.p(q, z+b, -diep)][::s])
                    p, y = q, -diep
    if "kroonband_m" in m:
        # De band boven de nissen, tot de blokken om de klok (F33161).
        a, b = (kruin+h for h in m["kroonband_m"])
        vrij = [(l-randen[0][0]-m["klok"]["blok_m"], r+randen[0][0]+m["klok"]["blok_m"]) for l, r, _, _, soort, _ in hoog if soort == "klok"]
        for u, v in zip([0, *(r for _, r in vrij)], [*(l for l, _ in vrij), lengte]):
            B.vlak("steen", [st.p(u, a, .006), st.p(v, a, .006), st.p(v, b, .006), st.p(u, b, .006)])
    lijstje, vlak = z+tegel-m["lijst_m"], m["lijstvlak_m"]

    # De dagkant stopt aan de muur. De dikte van het tegelpakket blijft
    # zichtbaar, evenals het trapje naar de vlakke afsluiter onder de lijst.
    def dagkant_tegel(u, v, links, rechts):
        for x, open_, s in ((u, links, 1), (v, rechts, -1)):
            if not open_:
                continue
            for onder, boven, d in ((z+plint, lijstje-vlak, .012), (lijstje-vlak, lijstje, .014)):
                B.vlak("voet", [st.p(x, onder), st.p(x, onder, d), st.p(x, boven, d), st.p(x, boven)][::s])
        B.vlak("steen", [st.p(u, lijstje-vlak, .012), st.p(v, lijstje-vlak, .012),
                         st.p(v, lijstje-vlak, .014), st.p(u, lijstje-vlak, .014)])

    for u, v, links, rechts in laagste:
        omloop("voet", u, v, links, rechts, z, z+plint-kop, uit)
        dagkant_tegel(u, v, links, rechts)
        omloop("voet", u, v, links, rechts, z+plint-kop, z+plint, uit+.015)
        makkum.lijst(B, st, u, v, lijstje, z+tegel, lam["lijstprofiel"], links, rechts, sprong)
        B.vlak("steen", [st.p(u, lijstje-vlak, .014), st.p(v, lijstje-vlak, .014), st.p(v, lijstje, .014), st.p(u, lijstje, .014)])
        tegelvak(u, v, z+plint, lijstje-vlak, .012)


def strook(B, st, mat, a, da, b, db):
    """Vlakken tussen twee lijnen van punten (u, z), van links naar rechts. Van de voorkant naar achteren kijken ze naar binnen."""
    for p, q, r, s in zip(a, a[1:], b, b[1:]):
        if (p, da) != (r, db) or (q, da) != (s, db):
            B.vlak(mat, [st.p(*p, da), st.p(*r, db), st.p(*s, db), st.p(*q, da)])


def kolommen(B, st, mat, lijn, z, d):
    """Vul de ruimte tussen een lijn en een vaste hoogte, eronder of erboven."""
    for (u, a), (v, b) in zip(lijn, lijn[1:]):
        if v-u > .0001:
            hoek = [(u, z), (v, z), (v, b), (u, a)] if z <= min(a, b) else [(u, a), (v, b), (v, z), (u, z)]
            B.vlak(mat, [st.p(*q, d) for q in hoek])


def kopliseen(B, st, z, a, b, m, w):
    """Liseen van de kopwand: voetblok, stam met schuine hoeken en een kapiteel van lijsten (F65730)."""
    voor = m["voor_m"]
    voet, helling = w["stamplint_m"]
    e = w["stamplint_uit_m"]
    schuin, begin, vol = w["stamschuin_m"]
    hals = m["kapiteel_m"][0][0]

    def schil(laag, hoog, onder, boven, mat="steen", c0=0, c1=0):
        p, q = ([st.p(a-o, h, 0), st.p(a-o, h, voor+o-c), st.p(a-o+c, h, voor+o), st.p(b+o-c, h, voor+o), st.p(b+o, h, voor+o-c), st.p(b+o, h, 0)]
                for h, o, c in ((z+laag, onder, c0), (z+hoog, boven, c1)))
        for i in range(5):
            hoek = [p[i], p[i+1], q[i+1], q[i]]
            if i in (1, 3):             # de schuine kant: een punt waar hij begint of eindigt
                hoek = [h for h, blijft in zip(hoek, (True, c0, True, c1) if c0 or c1 else ()) if blijft]
            if hoek:
                B.vlak(mat, hoek)

    schil(0, voet, e, e)
    schil(voet, helling, e, 0)
    schil(helling, begin, 0, 0)
    schil(begin, vol, 0, 0, "steen", 0, schuin)
    schil(vol, hals-.17, 0, 0, "steen", schuin, schuin)
    schil(hals-.17, hals-.12, 0, 0, "steen", schuin, 0)
    schil(hals-.12, m["kapiteel_m"][-1][1], 0, 0)
    for h in m["voeg_m"]:
        if B.detail > 1:
            schil(h-.004, h+.004, .001, .001, "voet", schuin, schuin)
        else:
            u, v = a+schuin, b-schuin
            B.vlak("voet", [st.p(u, z+h-.005, voor+.002), st.p(v, z+h-.005, voor+.002), st.p(v, z+h+.005, voor+.002), st.p(u, z+h+.005, voor+.002)])
    for laag, hoog, uit in m["kapiteel_m"]:
        B.sdoos(st, "steen", a-uit, b+uit, z+laag, z+hoog, 0, voor+uit)


def kopconsole(B, st, u, z, m):
    """Console op het kapiteel, onder het zuiltje: een geribde voet, een rol en een blok met dekplaat (F65729, F65730).

    Eronder, op de stam, een plat voetstuk met twee krullen dat in een punt uitloopt.
    """
    voor, (breed, boven, plaat, blok) = m["voor_m"], m["console_m"]
    onder = m["kapiteel_m"][0][1]
    b, straal, hart = breed/2, .115, boven-.295
    n = 7 if B.detail > 1 else 5
    rol = [(voor+blok-.01-straal+straal*sin(a), hart-straal*cos(a)) for a in [pi*k/n for k in range(n)]]
    pad = [(voor, onder), (voor+.05, onder+.01), (voor+.085, onder+.165), *rol,
           (voor+blok-.06, boven-.17), (voor+blok, boven-.16), (voor+blok, boven-.035), (voor, boven-.035)]
    zij = [[st.p(u+s*b, z+h, x) for x, h in pad] for s in (-1, 1)]
    B.vlak("steen", zij[0])
    B.vlak("steen", zij[1][::-1])
    for (a, c), (d, e) in zip(zip(*zij), list(zip(*zij))[1:]):
        B.vlak("steen", [a, c, e, d])
    B.sdoos(st, "steen", u-b-.015, u+b+.015, z+boven-.035, z+boven, voor, voor+plaat)
    for k in range(5):
        v = u+(k-2)*.047
        r = [(v-.017, 0), (v-.009, .013), (v+.009, .013), (v+.017, 0)]
        for (x, d), (y, e) in zip(r, r[1:]):
            B.vlak("steen", [st.p(x, z+onder+.012, voor+.05+d), st.p(y, z+onder+.012, voor+.05+e),
                             st.p(y, z+onder+.15, voor+.082+e), st.p(x, z+onder+.15, voor+.082+d)])
    # Twee randen over de rol.
    for s in (-1, 1):
        v, x = sorted((u+s*b, u+s*(b-.04)))
        rand = [(hart-(straal+.012)*cos(a), voor+blok-.01-straal+(straal+.012)*sin(a)) for a in [pi*k/(n-1) for k in range(1, n-1)]]
        for (h, d), (h1, d1) in zip(rand, rand[1:]):
            B.vlak("steen", [st.p(v, z+h, d), st.p(x, z+h, d), st.p(x, z+h1, d1), st.p(v, z+h1, d1)])
            for q, om in ((u+s*(b-.04), -s), (u+s*b, s)):
                kant = [st.p(q, z+h, d), st.p(q, z+h, d-.014), st.p(q, z+h1, d1-.014), st.p(q, z+h1, d1)]
                B.vlak("steen", kant[::om])
    # Het voetstuk: de omtrek met een dikte, en op elke krul een ring om een verzonken oog.
    punt, h = m["voetstuk_m"], m["kapiteel_m"][0][0]
    half = [(0, punt), (.022, punt+.005), (.045, punt+.035), (.09, punt+.032), (.14, punt+.06), (.155, punt+.10), (.14, punt+.145), (.10, punt+.165), (.11, h)]
    rand = [(u+x, z+q) for x, q in half]+[(u-x, z+q) for x, q in half[:0:-1]]
    B.vlak("snijwerk", [st.p(*q, voor+.02) for q in rand])
    for q, r in zip(rand, rand[1:]+rand[:1]):
        B.vlak("snijwerk", [st.p(*q, voor), st.p(*r, voor), st.p(*r, voor+.02), st.p(*q, voor+.02)])
    for s in (-1, 1):
        n, stralen, hoogten = (4, (.054, .046, .03, .022), (.02, .042, .042, .021)) if B.detail > 1 else (3, (.055, .038, .02), (.02, .042, .021))
        ringen = [[(u+s*.098+r*cos(pi*k/n), z+punt+.103+r*sin(pi*k/n)) for k in range(2*n+1)] for r in stralen]
        for a, d, c, e in zip(ringen, hoogten, ringen[1:], hoogten[1:]):
            for q, r, v, x in zip(a, a[1:], c, c[1:]):
                B.vlak("snijwerk", [st.p(*q, voor+d), st.p(*r, voor+d), st.p(*x, voor+e), st.p(*v, voor+e)])


def kopzuiltje(B, st, u, z, m):
    """Gestreept zuiltje op de console, met de banden van F65729 en F65730."""
    uit, dik, r, voet = m["zuiltje_m"]
    q = st.p(u, 0, m["voor_m"]+uit)
    vakken, onder = m["zuiltje_vak_m"], m["console_m"][1]
    n = 24 if B.detail > 1 else 10
    ring = [(voet+.004, dik+.006), (voet+.03, dik+.006), (voet+.04, dik-.012), (voet+.065, dik-.012), (voet+.08, r+.02)]
    draai(B, q.x, q.y, z, [(onder, dik, "steen"), (voet, dik, "steen"), *((h, s, "snijwerk") for h, s in (ring if B.detail > 1 else ring[1:4:2])),
                           (vakken[0], r, "snijwerk")], n)
    gestreept(B, q.x, q.y, z, vakken, r, m["zuiltje_lagen"], n)


def kopdeur(B, st, z, hart, breed, vorm, m, reisgoed=False):
    """Deur in de noordwand met een stenen omlijsting (F65729, HUA 152534), van het hout van de ingangen en het loket."""
    blad, geboorte, kruin, geboorte2, kruin2 = (z+h for h in m["hoogte_m"])
    rand, extra, uit = m["omlijsting_m"]
    diep, achter, veld = m["diepte_m"]
    l, r = hart-breed/2, hart+breed/2
    opening = [(l, z)]+segment(l, r, geboorte, kruin, 8)[::-1]+[(r, z)]
    buiten = [(l-rand, z)]+segment(l-rand, r+rand, geboorte2, kruin2, 8)[::-1]+[(r+rand, z)]
    # Een smal schuin randje rond de opening.
    kant = [(l-.04, z)]+segment(l-.04, r+.04, geboorte, kruin+.04, 8)[::-1]+[(r+.04, z)]
    strook(B, st, "steen", buiten, uit, kant, uit)
    strook(B, st, "steen", kant, uit, opening, uit-.035)
    strook(B, st, "steen", buiten, 0, buiten, uit)
    strook(B, st, "steen", opening, uit-.035, opening, -diep)
    for laag in (.45, .92, 1.39, 1.86, 2.30):
        for u, v in ((l-rand-extra, l-rand), (r+rand, r+rand+extra)):
            B.sdoos(st, "steen", u, v, z+laag, z+laag+.24, 0, uit)
    B.sdoos(st, "steen", l, r, z-.02, z+.015, -achter-.02, uit)
    # Het kozijn, en daarachter het blad met twee rijen panelen.
    k, paneel = m["kozijn_m"], -achter-.02
    a, b = l+k, r-k
    regels = [[z+h for h in regel] for regel in m["regels_m"]]
    if vorm == "boog":
        binnen = segment(a, b, geboorte, kruin-k, 8)[::-1]
        dek = max(h for u, h in binnen)
        rand = [(a, z), *binnen, (b, z)]
        buitenrand = [(l, z), *segment(l, r, geboorte, kruin, 8)[::-1], (r, z)]
        kolommen(B, st, "eiken_bureau", binnen, z, paneel)
        kolommen(B, st, "eiken_bureau", binnen, regels[2][0], -achter)
        regels = regels[:2]
        top = m["regels_m"][2][0]+z
    else:
        dek = top = blad-k
        voet = z+.015 if reisgoed else z
        rand = [(a, voet), (a, dek), (b, dek), (b, voet)]
        buitenrand = [(l, voet), (l, blad), (r, blad), (r, voet)]
        if not reisgoed:
            B.vlak("eiken_bureau", [st.p(a, z, paneel), st.p(b, z, paneel), st.p(b, dek, paneel), st.p(a, dek, paneel)])
        kolommen(B, st, "steen", [(l, geboorte)]+opening[2:-2]+[(r, geboorte)], blad, -veld)
        B.vlak("steen", [st.p(l, blad, -diep), st.p(r, blad, -diep), st.p(r, blad, -veld), st.p(l, blad, -veld)])
    strook(B, st, "eiken_bureau", buitenrand, -diep, rand, -diep)
    strook(B, st, "eiken_bureau", rand, -diep, rand, -achter if reisgoed else paneel)
    if reisgoed:
        from . import garderobe
        garderobe.deur(B, st, z, a, b, dek, m)
        return
    stijl, midden = m["stijl_m"]
    for u, v in ((a, a+stijl), (hart-midden/2, hart+midden/2), (b-stijl, b)):
        B.sdoos(st, "eiken_bureau", u, v, z, top, paneel, -achter)
    for h, h1 in regels:
        B.sdoos(st, "eiken_bureau", a+stijl, b-stijl, h, h1, paneel, -achter-.001)
    u, h = b-stijl/2, z+m["kruk_m"]
    B.staaf("messing", st.p(u, h, -achter), st.p(u, h, -achter+.05), .011, 4)
    B.staaf("messing", st.p(u+.01, h, -achter+.05), st.p(u-.11, h, -achter+.05), .011, 4)


def kopwand(B, p, st, hoog):
    """Korte wand van de vestibule naar 959-3210 en 959-3211: vijf lisenen, vier blinde bogen en vier nissen.

    De bogen dragen de bovenwand. Die ligt gelijk met de lisenen en is 0,11 m dikker dan het wandvlak eronder.
    Alleen de noordwand heeft deuren. De achterkant van de nissen is kaal: de schilderingen horen bij B1.2.1.
    """
    m, w, z = p.data["kopwanden"], p.data["wandpijlers"], p.z
    st = Stelsel(st.p(0, 0, m["vlak_m"]), st.n)
    voor, half = m["voor_m"], m["liseen_m"]/2
    top = m["kapiteel_m"][-1][1]

    def plek(*ys):
        return sorted((y-st.o.y)*st.u.y for y in ys)

    def recht(mat, a, b, laag, hoog_, d):
        B.vlak(mat, [st.p(a, z+laag, d), st.p(b, z+laag, d), st.p(b, z+hoog_, d), st.p(a, z+hoog_, d)])

    def lambris(a, b):
        """Plint, tegels en tegellijst van [wandpijlers], tussen twee lisenen of tot een deur."""
        plint, tegel, kop, uit = w["plint_m"], w["tegel_m"], w["plintkop_m"], w["plint_uit_m"]
        lijst, vlak = tegel-w["lijst_m"], w["lijstvlak_m"]
        bies = p.data["lambrisering"]["bies_m"]
        makkum.lijst(B, st, a, b, z+lijst, z+tegel, p.data["lambrisering"]["lijstprofiel"])
        for mat, laag, hoog_, d in (("voet", 0, plint-kop, uit), ("voet", plint-kop, plint, uit+.015),
                                    ("kalk", plint, plint+bies, .012), ("ruitjes", plint+bies, lijst-vlak-bies, .012),
                                    ("kalk", lijst-vlak-bies, lijst-vlak, .012), ("steen", lijst-vlak, lijst, .014)):
            recht(mat, a, b, laag, hoog_, d)
        for h, d, e in ((plint-kop, uit+.015, uit), (plint, uit+.015, 0)):
            hoek = [st.p(a, z+h, d), st.p(b, z+h, d), st.p(b, z+h, e), st.p(a, z+h, e)]
            B.vlak("voet", hoek if h == plint else hoek[::-1])

    muren = p.d+w["plein"]["vlak_m"], p.achter-w["perron"]["vlak_m"]
    assen = [p.voor, p.hart, p.na]
    plein, perron = m["hoekliseen_m"]
    lisenen = [plein, *([y-half, y+half] for y in assen), perron]
    deuren = [(plek(y)[0], b, vorm) for y, b, vorm in m["deuren"]["noord"]] if st.n.x < 0 else []
    geboorte, kruin, rug, zwik = m["boog_m"]
    ruim, terug, profiel = m["boograand_m"]
    dorpel, bodem, nisgeboorte, niskruin = m["nis_m"]
    randen = [muren[0], *assen, muren[1]]
    n = 10 if B.detail == 1 else 20
    for i, (nishart, nisbreed) in enumerate(m["nissen_m"]):
        y0, y1 = lisenen[i][1], lisenen[i+1][0]
        # Het laatste stuk van de lange wand af blijft beneden op het wandvlak, achter de gaanderij.
        a, b = plek(randen[i], min(randen[i+1], perron[1]))
        links, rechts = plek(y0, y1)
        hart = (links+rechts)/2
        B.kies("hal")
        vak = sorted((u, breed, vorm) for u, breed, vorm in deuren if links < u < rechts)
        u = links
        for v, breed, vorm in vak:
            l, r = v-breed/2, v+breed/2
            recht("kalk", u, l, 0, top, 0)
            boog = segment(l, r, z+m["deuren"]["hoogte_m"][1], z+m["deuren"]["hoogte_m"][2], 8)[::-1]
            kolommen(B, st, "kalk", boog, z+top, 0)
            u = r
        recht("kalk", u, rechts, 0, top, 0)
        # Blinde boog: het vlak erachter, het profiel, de stenen boog met de zwikken en de pleister erboven.
        def bocht(c, stuk=n):
            straal = (rechts-links)/2-ruim-c
            return [(hart-straal*cos(pi*k/stuk), z+geboorte+(kruin-c-geboorte)*sin(pi*k/stuk)) for k in range(stuk+1)]
        def poort(c):
            lijn = bocht(c)
            return [(lijn[0][0], z+top), *lijn, (lijn[-1][0], z+top)]
        kolommen(B, st, "kalk", bocht(profiel), z+top, 0)
        l, r = links-terug, rechts+terug
        buiten = segment(l, r, z+zwik, z+rug, n)[::-1]
        kolommen(B, st, "kalk", [(a, z+zwik), *buiten, (b, z+zwik)], z+dorpel, voor)
        nl, nr = plek(nishart-nisbreed/2, nishart+nisbreed/2)
        ha, hb = plek(randen[i], randen[i+1])
        nisboog = segment(nl, nr, z+nisgeboorte, z+niskruin, 8)[::-1]
        recht("kalk", ha, nl, dorpel, hoog-z, voor)
        recht("kalk", nr, hb, dorpel, hoog-z, voor)
        kolommen(B, st, "kalk", nisboog, hoog, voor)
        kolommen(B, st, "kalk", nisboog, z+bodem, 0)
        strook(B, st, "kalk", [(nl, z+dorpel), *nisboog, (nr, z+dorpel)], voor, [(nl, z+bodem), *nisboog, (nr, z+bodem)], 0)
        B.kies("betimmering")
        B.vlak("steen", [st.p(nl, z+dorpel, voor), st.p(nr, z+dorpel, voor), st.p(nr, z+bodem, 0), st.p(nl, z+bodem, 0)])
        voorrand = poort(0)
        strook(B, st, "steen", voorrand, voor, voorrand, voor-.03)
        strook(B, st, "steen", voorrand, voor-.03, poort(profiel), 0)
        strook(B, st, "steen", buiten, voor, bocht(0), voor)
        for u, v, s in ((a, l, 1), (b, r, -1)):
            jamb = bocht(0)[0 if s > 0 else -1]
            hoek = [(u, z+top), (jamb[0], z+top), jamb, (v, z+zwik), (u, z+zwik)]
            B.vlak("steen", [st.p(*q, voor) for q in hoek[::s]])
        # Blokken die uit de rug steken, op stralen uit het hart van de rug.
        straal = ((r-l)**2/4+(rug-zwik)**2)/2/(rug-zwik)
        cz = z+rug-straal
        def op(graden, t):
            return (l+r)/2+(straal+t)*sin(graden*pi/180), cz+(straal+t)*cos(graden*pi/180)
        for g0, g1, uit in m["boogblok"]:
            midden = (g0+g1)/2
            B.vlak("steen", [st.p(*q, voor+.004) for q in (op(g1, -.03), op(g1, uit), op(midden, uit+.004), op(g0, uit), op(g0, -.03))])
        for u, v in [(links, rechts)]:
            for laag, hoog_ in m["banden_m"]:
                recht("steen", u, v, laag, hoog_, .006)
        # Banden, aanzetstenen en boogblokken om de nis (F65729).
        breed, blok, ring = m["nisblok_m"]
        for laag, hoog_ in m["nisbanden_m"][:-1]:
            recht("steen", ha, nl, laag, hoog_, voor+.004)
            recht("steen", nr, hb, laag, hoog_, voor+.004)
        laag, hoog_ = m["nisbanden_m"][-1]
        for u, s in ((nl, -1), (nr, 1)):
            recht("steen", *sorted((u, u+s*breed)), dorpel, blok, voor+.004)
            hoek = [(u, z+laag), (u+s*ring, z+laag), (u+s*(ring-.09), z+hoog_+.10), (u, z+nisgeboorte)]
            B.vlak("steen", [st.p(*q, voor+.004) for q in hoek[::s]])
        q = niskruin-nisgeboorte
        straal = ((nr-nl)**2/4+q*q)/2/q
        c = z+niskruin-straal
        for graden in (-33, 0, 33):
            punten = [((nl+nr)/2+t*sin(k*pi/180), c+t*cos(k*pi/180)) for k, t in
                      ((graden+6.4, straal), (graden+6.4, straal+ring), (graden-6.4, straal+ring), (graden-6.4, straal))]
            B.vlak("steen", [st.p(*q, voor+.004) for q in punten])
        # Tegels tot aan de omlijsting van de deuren.
        u = links
        for v, breed, vorm in vak:
            kant = breed/2+m["deuren"]["omlijsting_m"][0]
            lambris(u, v-kant)
            tweede = p.data["garderobe"]["aan"] and abs(st.p(v, 0).y-m["deuren"]["noord"][1][0]) < .001
            eerste = p.data["dienstgang"]["aan"] and abs(st.p(v, 0).y-m["deuren"]["noord"][0][0]) < .001
            kopdeur(B, st, z, v, breed, vorm, m["deuren"], tweede or eerste)
            u = v+kant
        lambris(u, rechts)
    # Achter de liseen bij het perron loopt het wandvlak door tot de perronwand.
    a, b = plek(perron[1], muren[1])
    B.kies("hal")
    recht("kalk", a, b, 0, dorpel, 0)
    u = plek(perron[1])[0]
    hoek = [st.p(u, z+top, 0), st.p(u, z+top, voor), st.p(u, z+dorpel, voor), st.p(u, z+dorpel, 0)]
    B.vlak("kalk", hoek[::1 if st.u.y < 0 else -1])
    B.kies("betimmering")
    lambris(a, b)
    for laag, hoog_ in m["banden_m"]:
        recht("steen", a, b, laag, hoog_, .006)
    for y0, y1 in lisenen:
        kopliseen(B, st, z, *plek(y0, y1), m, w)
    for y in (*assen, *m["hoekconsole_m"]):
        kopconsole(B, st, plek(y)[0], z, m)
    # Doorlopende lijst onder de nissen, tussen de twee gaanderijen.
    a, b = plek(p.rijen[0], p.rijen[-1])
    laag, hoog_, uit = m["lijst_m"]
    recht("steen", a, b, laag, hoog_, voor+uit)
    B.vlak("steen", [st.p(a, z+laag, voor), st.p(b, z+laag, voor), st.p(b, z+laag, voor+uit), st.p(a, z+laag, voor+uit)])
    B.vlak("steen", [st.p(a, z+hoog_, voor+uit), st.p(b, z+hoog_, voor+uit), st.p(b, z+dorpel, voor), st.p(a, z+dorpel, voor)])
    B.kies("bogen")
    for y in assen:
        kopzuiltje(B, st, plek(y)[0], z, m)
    print(f"kopwand: {len(deuren)} deuren bij x {st.o.x:.2f}")


def wandwerk(B, p, st, lengte, gaten, naam, nissen=None):
    """Alle stijlen, boogjes en wandstroken afzetten op de werkelijke neggen."""
    from .interieur_bogen import boog
    z = p.z if naam == "hal" else p.wz
    B.kies("betimmering" if naam == "hal" else "buffet")
    eerste = B.merk()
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
            h = p.perron["deur_hoogte_m"] if perron else p.m["latei_m"]-z
            deurhoogte = min(aanzet-voet, h)
            glasdeur(B, st, hart, r-l, z, deurhoogte+voet-z, True)
            if aanzet > voet+deurhoogte+.15:
                tweelicht(B, st, l, r, voet+deurhoogte, aanzet, top, d)
        else:
            # De dorpel ligt 6 mm op de onderkant van de negge, anders vallen twee vlakken samen.
            B.sdoos(st, "steen", l-.1, r+.1, voet-.124, voet+.006, d+.01, .11, rug=True)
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

    if naam == "wachtkamer":        # kozijn, dorpel en lijst om het venster zijn hier van hout, net als de deurkaders
        B.v[eerste:] = houtrichting([("eiken_licht" if mat == "steen" else mat, pts) for mat, pts in B.v[eerste:]])
        return
    if not laag and not nissen:
        # De wang van het tochtportaal, met hoogstens een hoog zijraam.
        for a, b, mat, uit in makkum.lagen(p, *p.data["zuilen"]["wang_tegel_m"]):
            B.sdoos(st, mat, 0, lengte, z+a, z+b, -.01, .042+uit)
        return
    # De gaanderij zelf (rand, zuiltjes, bogen en hek) staat in interieur_gaanderij.
    if nissen:
        rand = p.data["gaanderij"]["plein" if st.n.y > 0 else "perron"]["rand_m"]
        lijst = z+p.data["gaanderij"]["rand_m"][0]
        langewand(B, p, st, lengte, openingen, nissen, lijst)
        if "stammen" not in nissen:         # in het risaliet staan de bogen op consoles: interieur_gaanderij.voorbogen
            return
        wandpijlers(B, p, st, lengte, openingen, nissen, lijst, abs(rand-st.o.y))
        return
    lagen = makkum.lagen(p, *p.data["zuilen"]["wang_tegel_m"])
    for a, b, mat, uit in [*((a, b, mat, .034+uit) for a, b, mat, uit in lagen),
                           (2.68, 2.81, "steen", .023),
                           (3.99, 4.12, "steen", .023), (5.66, 5.79, "steen", .024)]:
        start = 0
        for l, r, voet, top in sorted(laag):
            if voet < z+b and top > z+a:
                if l > start:
                    B.sdoos(st, mat, start, l, z+a, z+b, -.01, uit)
                start = r
        if start < lengte:
            B.sdoos(st, mat, start, lengte, z+a, z+b, -.01, uit)
