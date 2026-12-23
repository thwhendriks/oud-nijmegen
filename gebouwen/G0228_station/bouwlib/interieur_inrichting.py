"""Windvang, plaatsbewijzen en wachtkamer. Sierprofielen zijn invulling C."""
from math import cos, sin, pi, radians
from mathutils import Vector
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


def blad(B, mat, x0, x1, y0, y1, z, dik):
    """Liggend blad met rondom een ronde neus en geknipte hoeken, bovenkant op z."""
    lagen = []
    for h, i in ((z-dik, .4*dik), (z-.72*dik, 0), (z-.28*dik, 0), (z, .4*dik)):
        a, b, c, d, k = x0+i, x1-i, y0+i, y1-i, .04
        lagen.append([(a+k, c, h), (b-k, c, h), (b, c+k, h), (b, d-k, h),
                      (b-k, d, h), (a+k, d, h), (a, d-k, h), (a, c+k, h)])
    B.vlak(mat, lagen[-1])
    B.vlak(mat, lagen[0][::-1])
    for a, b in zip(lagen, lagen[1:]):
        for i in range(8):
            j = (i+1) % 8
            B.vlak(mat, [a[i], a[j], b[j], b[i]])


def schoor(B, mat, p, q, y, breed=.055, dik=.022):
    """Platte schuine schoor van p naar q (x, z), met de voorkant op y."""
    dx, dz = q[0]-p[0], q[1]-p[1]
    n = (dx*dx+dz*dz)**.5
    nx, nz = -dz/n*breed/2, dx/n*breed/2
    hoek = [(p[0]-nx, p[1]-nz), (q[0]-nx, q[1]-nz), (q[0]+nx, q[1]+nz), (p[0]+nx, p[1]+nz)]
    B.hex(mat, [(x, y+dik, z) for x, z in hoek], [(x, y, z) for x, z in hoek])


def poten(B, mat, x0, x1, y0, y1, z, h, dik=.045):
    for x in (x0, x1-dik):
        for y in (y0, y1-dik):
            B.doos(mat, x, y, z, x+dik, y+dik, z+h)


def buis(B, mat, punten, r, seg=4):
    for a, b in zip(punten, punten[1:]):
        B.staaf(mat, a, b, r, seg)


def weegschijf(B, st, z, r):
    """Bolle metalen schijf met een rand en een lange wijzer. st staat op het hart, d naar voren."""
    n = 20
    ringen = [(r*.96, -.045), (r, -.03), (r, .012), (r*.93, .012), (r*.93, 0), (r*.6, .024)]
    rand = [[st.p(s*cos(2*pi*k/n), z+s*sin(2*pi*k/n), d) for k in range(n)] for s, d in ringen]
    for a, b in zip(rand, rand[1:]):
        for k in range(n):
            j = (k+1) % n
            B.vlak("messing", [a[k], a[j], b[j], b[k]])
    B.vlak("messing", rand[0][::-1])
    top = st.p(0, z, .042)
    for k in range(n):
        B.vlak("messing", [rand[-1][k], rand[-1][(k+1) % n], top])
    voet, kraag, punt = ((-.285, -.47), (-.195, -.09), (.015, .81))
    for a, b, dik in ((voet, kraag, .015), (kraag, punt, .008)):
        B.staaf("ijzer", st.p(a[0]*r, z+a[1]*r, .052), st.p(b[0]*r, z+b[1]*r, .052), dik, 6)


def weegschaal(B, p, m):
    """Bagageweegschaal van F65730: weegvloer op een houten onderstel, met de schijf op een kolom."""
    zx, zy, z = p.assen[1], p.na, p.z
    x0, y0 = zx+m["hoek_vanaf_zuil_m"][0], zy+m["hoek_vanaf_zuil_m"][1]
    breed, diep, hoog = m["vloer_m"]
    x1, y1 = x0+breed, y0+diep
    plank = m["plank_m"]
    # Onderstel: vier poten, een regel en een kruis aan de voorkant.
    voor = y0-.045
    poten(B, "eiken", x0+.015, x1+.067, voor, y1-.02, z, plank-.035)
    B.doos("eiken", x0+.01, voor-.012, z+plank-.1, x1+.05, voor, z+plank-.035)
    B.doos("lijst", x0, voor-.03, z+plank-.09, x1+.05, voor-.012, z+plank-.068)
    onder, boven = z+.045, z+plank-.11
    l, r = x0+.065, x1+.01
    schoor(B, "eiken", (l, boven+.015), (r, onder+.065), voor+.002, .048)
    schoor(B, "eiken", (r, boven+.01), (l, onder), voor+.025, .048)
    # De plank steekt links en aan de voorkant buiten de kist uit.
    blad(B, "eiken", x0-m["plank_uit_m"][0], x1+.046, y0-m["plank_uit_m"][1], y1, z+plank, .035)
    B.doos("lijst", x0, y0, z+plank, x1, y1, z+hoog-.014)
    B.doos("ijzer", x0-.006, y0-.006, z+hoog-.014, x1, y1+.006, z+hoog)
    B.doos("lijst", x0-.008, y0-.008, z+plank, x1, y0, z+plank+.03)
    # De kolom staat op het stuk plank dat links uitsteekt, vlak naast de kist en vrij van de zuilvoet.
    kx, ky = zx+m["kolom_vanaf_zuil_m"][0], zy+m["kolom_vanaf_zuil_m"][1]
    hart, straal = m["schijf_hart_m"], m["schijf_m"]/2
    B.paal("ijzer", kx, ky, z+plank, z+hoog, .04, 10)
    B.paal("ijzer", kx, ky, z+hoog, z+hoog+.03, .044, 10, .038)
    B.paal("staal", kx, ky, z+hoog+.03, z+hart-straal-.05, .034, 10)
    kraag = z+hart-straal-.075
    B.paal("ijzer", kx, ky, kraag-.02, kraag+.02, .046, 10)
    B.schijf("ijzer", kx, ky, .046, kraag+.02, 10)
    st = Stelsel((kx, ky, 0), (1, 0, 0))
    for s in (-1, 1):
        buis(B, "ijzer", [st.p(s*.03, kraag), st.p(s*.057, kraag+.043), st.p(s*.128, z+hart-straal*.86)], .014)
    # Trekstang naast de kolom en een beugel eromheen.
    B.staaf("ijzer", st.p(.142, z+hoog), st.p(.142, z+hart-straal-.02), .011, 6)
    a, b, c = -.095, .284, .043
    for laag, top, li, re in ((z+.99, z+1.273, a, b), (z+hoog, z+1.018, a+.02, b-.066)):
        buis(B, "ijzer", [st.p(li, laag), st.p(li, top-c), st.p(li+c, top), st.p(re-c, top), st.p(re, top-c),
                          st.p(re, laag)], .012)
    schijf = Stelsel((kx+.03, ky, 0), (1, 0, 0))
    weegschijf(B, schijf, z+hart, straal)


def bagagetafel(B, p, m, w):
    """Tafel die op F65730 rechts tegen de weegvloer staat, met het blad op dezelfde hoogte."""
    z = p.z
    x0 = p.assen[1]+w["hoek_vanaf_zuil_m"][0]+w["vloer_m"][0]
    y0 = p.na+w["hoek_vanaf_zuil_m"][1]
    lang, diep, hoog = m["blad_m"]
    uit = m["neus_m"]
    x1, y1 = x0+lang, y0+diep
    blad(B, "eiken", x0, x1, y0-uit, y1+uit, z+hoog, .05)
    B.doos("eiken", x0+uit/2-.01, y0-.01, z+hoog-.1, x1-uit/2+.01, y1+.01, z+hoog-.05)
    poten(B, "eiken", x0+.033, x1-.033, y0+.005, y1, z, hoog-.1)
    l, r = x0+.175, x1-.175
    for a, b in ((l, l+.33), (r, r-.33)):
        schoor(B, "eiken", (a, z+.03), (b, z+hoog-.1), y0+.01)


def automaat(B, p, m):
    """Donkere kast met boog tegen de voorste zuil (ZN36252 en HUA 152534, dezelfde opname)."""
    breed, diep, hoog = m["kast_m"]
    st = Stelsel((p.assen[1]-m["voor_zuil_m"], p.voor, 0), (-1, 0, 0))
    z, b = p.z, breed/2
    pijl = .085
    straal = (b*b+pijl*pijl)/2/pijl
    top = [(b*k/6, z+hoog-straal+(straal*straal-(b*k/6)**2)**.5) for k in range(6, -7, -1)]
    omtrek = [(-b, z+.07), (b, z+.07)]+top
    B.hex("inkt", [st.p(u, h, -diep) for u, h in omtrek], [st.p(u, h, 0) for u, h in omtrek])
    B.sdoos(st, "inkt", -b-.012, b+.012, z, z+.07, -diep, .012)
    for mat, vlakken in m["voorkant"].items():
        for u0, u1, h0, h1 in vlakken:
            B.sdoos(st, mat, u0, u1, z+h0, z+h1, 0, .008)


def lessenaar(B, p, m):
    """Schrijflessenaar bij het linker hoekloket (ZN36252 en HUA 152534). Het blad loopt af naar de schrijver,
    die naar het loket kijkt."""
    z, hoek = p.z, radians(m["hoek_graden"])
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


def losse_inrichting(B, p):
    """Meubels van foto's van 1913 of eerder. Of ze er in 1935-1939 nog stonden is niet bekend: staat in
    interieur.toml bepaalt per meubel of het in het model komt."""
    m = p.data["betimmering"]
    if m["weegschaal"]["staat"]:
        weegschaal(B, p, m["weegschaal"])
    if m["bagagetafel"]["staat"]:
        bagagetafel(B, p, m["bagagetafel"], m["weegschaal"])
    if m["automaat"]["staat"]:
        automaat(B, p, m["automaat"])
    if m["lessenaar"]["staat"]:
        lessenaar(B, p, m["lessenaar"])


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
        if st.n.x < 0:
            losse_inrichting(B, p)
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
