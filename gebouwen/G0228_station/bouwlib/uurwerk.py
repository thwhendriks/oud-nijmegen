"""De klok in het leien dak (GN11219) en het elektrische uurwerk in de gevel (F33161)."""
from math import cos, sin, pi, hypot, radians
from .geo import Stelsel, boogstenen

IJZER, KOPER = "gietijzer", "uurkoper"
ROMEINS = ("XII", "I", "II", "III", "IIII", "V", "VI", "VII", "VIII", "IX", "X", "XI")
ONDERSTE_UREN = range(4, 9)     # in de gevel staan IIII tot en met VIII met de voet naar de rand, zodat ze rechtop te lezen zijn (F33161)


def vlak(B, st, mat, rand, d):
    B.vlak(mat, [st.p(x, z, d) for x, z in rand])


def rond(B, st, mat, x, z, r, d, n):
    vlak(B, st, mat, [(x+r*cos(i*2*pi/n), z+r*sin(i*2*pi/n)) for i in range(n)], d)


def draai(B, st, mat, x, z, profiel, n=64, begin=0, eind=2*pi):
    """Profiel van binnen naar buiten, met diepte gemeten richting het plein."""
    for i in range(n):
        a, b = [begin+(eind-begin)*k/n for k in (i, i+1)]
        for (r, d), (s, h) in zip(profiel, profiel[1:]):
            B.vlak(mat, [st.p(x+w*cos(t), z+w*sin(t), v) for w, v, t in
                         ((r, d, a), (s, h, a), (s, h, b), (r, d, b))])


def streek(B, st, mat, a, b, dik, d):
    x, z = a
    u, v = b
    f = dik/(2*hypot(u-x, v-z))
    dx, dz = (z-v)*f, (u-x)*f
    vlak(B, st, mat, [(x-dx, z-dz), (u-dx, v-dz), (u+dx, v+dz), (x+dx, z+dz)], d)


def uurpunten(uur):
    """De voeten van de cijfers liggen aan de binnenkant van de krans."""
    a = uur*pi/6
    return lambda x, h: (x*cos(a)+h*sin(a), h*cos(a)-x*sin(a))


def cijfers(B, st, punt, tekst, h, b, hoog, d, fijn):
    for j, letter in enumerate(tekst):
        x = (j-(len(tekst)-1)*.5)*b
        benen = {"I": [(0, 0)], "X": [(-.39, .39), (.39, -.39)], "V": [(-.41, 0), (.41, 0)]}
        for k, (a, v) in enumerate(benen[letter]):
            streek(B, st, "wijzerplaat", punt(x+a*b, h+hoog/2), punt(x+v*b, h-hoog/2),
                   b*(.36 if k == 0 else .19), d)
        if fijn:
            for s in (-1, 1):
                y = h+s*hoog/2
                streek(B, st, "wijzerplaat", punt(x-b*.39, y), punt(x+b*.39, y), hoog*.043, d+.0001)


# Smalle geschilderde 24-uurscijfers, met een doorlopende lijn per cijfer.
CIJFERS = (
    "104051584919080110", "023039 0959", "0210405153240959", "01104051533424 345558491908",
    "49400656", "500004345558491908", "41100207194958553414", "00502519",
    "1403104051441405081949585544", "0839495251401001143544"
)


def etmaal(B, st, i, r, d):
    punt = uurpunten(i)
    for j, c in enumerate(str(24 if i == 0 else i+12)):
        for pad in CIJFERS[int(c)].split():
            pts = [punt((int(x)-2.5+7*(j-.5))*r*.0097, (.482-int(z)*.0106)*r)
                   for x, z in zip(pad[::2], pad[1::2])]
            for a, b in zip(pts, pts[1:]):
                streek(B, st, "cijferlak", a, b, r*.0115, d)


def wijzers(B, st, r, d, uur, minuten, fijn):
    for k, (stand, lengte, w) in enumerate(((uur+minuten/60, .587, .046), (minuten/5, .904, .025))):
        p = uurpunten(stand)
        h = d+k*.017
        rand = [p(u*r*w, v*r) for u, v in
                ((0, -.26), (.9, -.175), (.52, .23), (1.22, lengte*.67), (0, lengte),
                 (-1.22, lengte*.67), (-.52, .23), (-.9, -.175))]
        vlak(B, st, "wijzerplaat", rand, h)
        if fijn:
            vlak(B, st, KOPER, [p(0, .125*r), p(.36*r*w, lengte*.67*r), p(0, lengte*.91*r)], h+.001)
            draai(B, st, "wijzerplaat", *p(0, -.167*r), [(.034*r, h), (.058*r, h)], 20)
    rond(B, st, IJZER, 0, 0, .071*r, d+.021, 24)
    rond(B, st, KOPER, 0, 0, .042*r, d+.026, 16)


def luifelklok(B, l, midden, voor):
    """Maat van email tot daklijst uit de foto. De kap loopt terug tot in de leien."""
    r, z = l["klok_straal_m"], l["klok_hoogte_m"]
    st = Stelsel((midden, voor+.10, z), (0, -1, 0))
    fijn = B.detail == 2 and not getattr(B, "web", False)
    n = 96 if fijn else 32
    voet = l["hoogte_rand_m"]-z+.035
    w = 1.63*r
    dak = 1.78*r
    helling = (l["hoogte_muur_m"]-l["hoogte_rand_m"])/l["uitsteek_midden_m"]
    # Twee wangstukken en een halfcilindrische huif. Achterkant snijdt af op de dakhelling.
    B.sdoos(st, "luifelhout", -w, w, voet, 0, -.14, .008, True)
    for s in (-1, 1):
        B.vlak("luifelhout", [st.p(s*w, voet), st.p(s*w, 0), st.p(s*w, 0, voet/helling)])
    m = n//2
    for i in range(m):
        a, b = pi*i/m, pi*(i+1)/m
        B.vlak("luifelhout", [st.p(0, 0, .008), st.p(w*cos(a), w*sin(a), .008),
                              st.p(w*cos(b), w*sin(b), .008)])
        B.vlak("zink", [st.p(dak*cos(t), dak*sin(t), d) for t, d in
                        ((a, .055), (a, -(dak*sin(a)-voet)/helling+.10),
                         (b, -(dak*sin(b)-voet)/helling+.10), (b, .055))])
    draai(B, st, IJZER, 0, 0, [(w-.04, .013), (dak+.013, .055)], m, 0, pi)
    if fijn:
        for s in (-1, 1):
            B.sdoos(st, IJZER, s*w, s*(w+.027), voet, .012, -.028, .047, True)
            for i in range(4):
                t = voet+.057+i*.046
                B.sdoos(st, "lood", s*(w-.24), s*(w+.024), t, t+.018, -.086, .035)
    B.sdoos(st, "lood", -w-.047, w+.047, voet-.025, voet+.054, -.18, .066, True)
    rond(B, st, "wijzerplaat_wit", 0, 0, r, .087, n)
    draai(B, st, IJZER, 0, 0, [(r, .087), (1.13*r, .124), (1.45*r, .023)], n)
    if fijn:
        draai(B, st, KOPER, 0, 0, [(r*.985, .092), (r, .103), (r*1.03, .099)], n)
        draai(B, st, "lood", 0, 0, [(r*1.098, .126), (r*1.142, .14), (r*1.16, .124)], n)
        draai(B, st, IJZER, 0, 0, [(r*1.54, .024), (r*1.61, .075), (r*1.78, .08),
                                     (r*1.8, .06), (r*1.8, -.06)], m, 0, pi)
        draai(B, st, KOPER, 0, 0, [(r*1.66, .081), (r*1.69, .084)], m, 0, pi)
        draai(B, st, IJZER, 0, 0, [(1.13*r, .124), (1.18*r, .106), (1.531*r, .103),
                                     (1.552*r, .081), (1.552*r, .003)], n)
        for i in range(40):
            p = uurpunten(i*12/40)
            for mat, w_, h_, diepte in (("lood", .106, .179, .108), (IJZER, .092, .159, .111)):
                # De blaadjes van de ruitkrans zijn licht gedraaid.
                rand = [(0, -1), (.68, -.75), (1, -.24), (.94, .36), (0, 1),
                        (-.68, .75), (-1, .24), (-.94, -.36)]
                vlak(B, st, mat, [p(r*(w_*x+.042*y), r*(1.357+h_*y)) for x, y in rand], diepte)
        for s in (-1, 1):
            for i in range(5):
                t = -.29-i*.247
                rand = [(s*r*x, r*(t+v)) for x, v in
                        ((1.205-.07*i, 0), (1.42-.036*i, -.115), (1.637, -.112),
                         (1.637, .107), (1.42-.036*i, .112))]
                vlak(B, st, "luifelrand", rand[::s], .043)
                B.staaf("lood", st.p(*rand[1], .045), st.p(*rand[2], .045), .008, 6)
        for i in range(60):
            p = uurpunten(i/5)
            streek(B, st, "wijzerplaat", p(0, .956*r), p(0, (.897 if i%5 else .87)*r),
                   (.013 if i%5 else .021)*r, .089)
        draai(B, st, "wijzerplaat", 0, 0, [(r*.953, .089), (r*.96, .089)], n)
    for i in range(9):
        x, h = [f(pi*(i+1)/10)*1.776*r for f in (cos, sin)]
        rond(B, st, IJZER, x, h, .195*r, .031, 18 if fijn else 6)
        rond(B, st, KOPER, x, h, .145*r, .039, 20 if fijn else 6)
        if fijn:
            for j in range(8):
                t = j*pi/4
                rond(B, st, "luifelrand", x+r*.087*cos(t), h+r*.087*sin(t), .042*r, .042, 10)
            rond(B, st, IJZER, x, h, r*.049, .045, 16)
    if fijn:
        # Gebogen ruitband tussen de hoeken, zichtbaar onder de klok op GN8178.
        for i in range(-4, 5):
            p = uurpunten(6+i*.289)
            vlak(B, st, "lood", [p(0, 1.53*r), p(.128*r, 1.666*r),
                                  p(0, 1.796*r), p(-.128*r, 1.666*r)], .031)
            rond(B, st, KOPER, *p(0, 1.663*r), .055*r, .037, 12)
    for i, tekst in enumerate(ROMEINS):
        cijfers(B, st, uurpunten(i), tekst, .709*r, .076*r, .257*r, .090, fijn)
        if fijn:
            etmaal(B, st, i, r, .090)
    wijzers(B, st, r, .123, l["klok_uren"], l["klok_minuten"], fijn)


def gevelklok(B, gevel, x, z, r, ring, glas):
    """Het ronde venster blijft open. Smeedwerk voor het opaalglas, zonder witte schijf. glas: diepte van het glas achter het vlak."""
    if B.detail == 0:
        return
    st = Stelsel(gevel.p(x, z), gevel.n)
    fijn = B.detail == 2 and not getattr(B, "web", False)
    n = 80 if fijn else 32
    # F8. De rand is een rollaag met lichte blokken; het onderste derde deel is helemaal licht (F65727). A.
    onder, half = radians(112), radians(7)
    boogstenen(B, st, 0, 0, r, ring, (-pi, pi), [(-pi, -onder), *((radians(h)-half, radians(h)+half) for h in (-92, -65, -33, 0, 33, 65, 92)), (onder, pi)], dag=glas-.029)
    # Losse cirkels om de cijfers, spaken tot de rand en een ster die voor de binnenring eindigt: F65727 van buiten, F33161 van binnen. A.
    d, hart = .027-glas, .744
    for a, b in ((.095, .122), (.512, .54), (.945, .967)):
        draai(B, st, IJZER, 0, 0, [(a*r, d), (b*r, d)], n)
    for i, tekst in enumerate(ROMEINS):
        p = uurpunten(i)
        w = .049 if i%2 == 0 else .022
        vlak(B, st, IJZER, [p(-w*r, .1*r), p(w*r, .1*r), p(0, .47*r)], d)
        draai(B, st, IJZER, *p(0, hart*r), [(.139*r, d), (.162*r, d)], 28 if fijn else 10)
        streek(B, st, IJZER, p(.137*r, .51*r), p(.258*r, .96*r), .03, d)
        if fijn:
            om = -1 if i in ONDERSTE_UREN else 1
            cijfers(B, st, lambda x, h, p=p, om=om: p(om*x, hart*r+om*(h-hart*r)), tekst, hart*r, .046*r, .148*r, d+.005, True)
    if fijn:
        for i in range(24):
            p = uurpunten(i/2)
            streek(B, st, IJZER, p(0, .12*r), p(0, .47*r), .012, d+.003)
        for i in range(7):                          # de opengewerkte roos in het midden
            p = uurpunten(2*i)
            draai(B, st, IJZER, *p(0, .062*r if i else 0), [(.02*r, d+.003), (.033*r, d+.003)], 14)
