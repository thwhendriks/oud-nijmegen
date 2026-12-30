"""E4.2 · GTN, Stationsplein. Lengtematen en keuzen in [omgeving.tramhuisje].

Zijde 0 kijkt naar het schuine spoor. u loopt van links naar rechts voor wie
buiten staat, d naar buiten. Pas na de lokale bouw draaien we naar het plein.
"""
import math
from math import cos, sin, pi, sqrt

from mathutils import Matrix, Vector

from .. import uurwerk
from . import tramhuis_rond as rond
from .tramhuis_detail import metsel, bossing, schroef, polijst
from ..geo import Stelsel, WERELD
from .tramhuis_werk import (HOUT, NERF, PAN, KLEI, METAAL, BRONS, BLEEK, rijk,
                            materialen, blok, vak, deur, scherm, etalage,
                            schot, zitbank, toonbank)

VOOR = .28


def _klok(B, st, m):
    """GN8177 en GN1169-A. Arabische cijfers als lezing, soort letter C."""
    r, n = m["klok_middellijn_m"]/2, 60 if rijk(B) else 24
    c = Stelsel(st.p(0, m["hoogte_klok_m"], m["portaal_diepte_m"]+.118), st.n)
    uurwerk.draai(B, c, METAAL, 0, 0, [(r-.004, -.008), (r, .043), (r+.022, .059),
                  (r+.051, .043), (r+.067, .009), (r+.067, -.126)], n)
    # Geprofileerde onderkrans tussen het uurwerk en de verticale delen, F91747.
    uurwerk.draai(B, c, HOUT, 0, 0, [(r+.062, -.055), (r+.102, -.031), (r+.128, -.046),
                  (r+.146, -.021), (r+.178, -.035), (r+.192, -.112)], n, pi, 2*pi)
    uurwerk.rond(B, c, "wijzerplaat_wit", 0, 0, r, 0, n)
    if rijk(B):
        uurwerk.draai(B, c, BRONS, 0, 0, [(r+.014,.054),(r+.017,.060),(r+.021,.063),
                      (r+.026,.062),(r+.03,.059),(r+.031,.053)], n)
        uurwerk.draai(B,c,METAAL,0,0,[(r-.004,.013),(r-.006,.019),(r-.005,.023),
                      (r+.002,.024),(r+.005,.022)], n)
        for j in range(8):
            x,h = uurwerk.uurpunten((j+.5)*1.5)(0,r+.04)
            schroef(B,c,x,h,.0495,r=.0045,hoek=j*1.76)
    for i in range(60):
        if i%5 and not rijk(B):
            continue
        p = uurwerk.uurpunten(i/5)
        uurwerk.streek(B, c, "wijzerplaat", p(0, .963*r), p(0, (.917 if i%5 else .862)*r),
                       .002 if i%5 else .006, .002)
    if rijk(B):
        for i in range(1, 13):
            x, z = uurwerk.uurpunten(i)(0, .722*r)
            for j, cijfer in enumerate(str(i)):
                dx = x+(j-(len(str(i))-1)/2)*.036
                for lijn in uurwerk.CIJFERS[int(cijfer)].split():
                    punten = [(dx+(int(a)-2.5)*.0053, z+(4.5-int(b))*.0057)
                              for a, b in zip(lijn[::2], lijn[1::2])]
                    for a, b in zip(punten, punten[1:]):
                        uurwerk.streek(B, c, "wijzerplaat", a, b, .0066, .003)
    uurwerk.wijzers(B, c, r, .008, m["klok_uren"], m["klok_minuten"], rijk(B))


def _kappen(m, seg):
    """De bolle bovenboog loopt aan weerszijden via een holle schouder naar de goot."""
    zc, r, ri = m["hoogte_klok_m"], m["boog_straal_m"], m["boog_binnenstraal_m"]
    b, z = m["portaal_breedte_m"]/2, m["hoogte_goot_m"]
    links = [((-b-.017, z-.164), (-b+.13, z-.164)),
             ((-b-.017, z+.114), (-b+.13, z+.012))]
    for j in range(1, seg//2+1):
        a = j*pi/seg
        links.append(((-b-.017+.345*sin(a), z+.114+.298*(1-cos(a))),
                      (-b+.13+.348*sin(a), z+.012+.259*(1-cos(a)))))
    links += [((-.769, zc-.098), (-.562, zc-.239)), ((-.735, zc-.039), (-.51, zc-.094))]
    boog = [((-r*cos(pi*i/seg), zc+r*sin(pi*i/seg)),
             (-ri*cos(pi*i/seg), zc+ri*sin(pi*i/seg))) for i in range(seg+1)]
    return links+boog+[((-x, h), (-u, v)) for (x, h), (u, v) in reversed(links)]


def _huif(B, st, m):
    half, zg = m["dakzijde_m"]/2, m["hoogte_goot_m"]
    helling = (m["hoogte_top_m"]-zg)/half
    d = m["portaal_diepte_m"]
    voor = d+VOOR
    prof = _kappen(m, 32 if rijk(B) else 12)
    # Achterplaat met opgaande kraaldelen. Gesloten tot onder de goot.
    contour = [(-m["portaal_breedte_m"]/2, zg-.23), (m["portaal_breedte_m"]/2, zg-.23)]
    contour += [q for q, _ in reversed(prof)]
    uurwerk.vlak(B, st, HOUT, contour, d)
    if rijk(B):
        for j in range(-6, 7):
            x = j*.158
            top = max(h for (u, h), _ in prof if abs(u) >= abs(x))-.04
            blok(B, st, "raamhout", x-.009, x+.009, zg-.19, top, d+.013, .018)
    # Zinken wangen links en rechts van het gat in het onderdak.
    rand, knip = _uitsparing(m)
    for s in (-1, 1):
        x = s*(m["portaal_breedte_m"]/2+.016)
        B.vlak(HOUT, [st.p(x, h, g) for h, g in [(zg-.225, voor), (zg-.225, knip-.03),
                (zg+(half-knip)*helling, knip-.03), (zg+.111, voor)]][::s])
        B.vlak("zink", [st.p(s*u, h, g) for u, h, g in
                [(rand+.022, zg+.057, half), (rand+.022, zg+(half-knip)*helling+.072, knip),
                 (abs(x)-.006, zg+(half-knip)*helling+.08, knip), (abs(x)-.006, zg+.113, voor)]][::s])
    # Zink sluit op de helling aan. Het laagste stuk gaat door tot de voorrand.
    def aansluiting(u, z):
        g = min(knip, half-(z-zg)/helling-.055)
        return st.p(u, max(z, zg+(half-knip)*helling+.032), g)

    for (a0, i0), (a1, i1) in zip(prof, prof[1:]):
        B.vlak(HOUT, [st.p(*i0, voor), st.p(*i1, voor), st.p(*a1, voor), st.p(*a0, voor)])
        B.vlak(HOUT, [st.p(*i1, voor), st.p(*i0, voor), st.p(*i0, d), st.p(*i1, d)])
        # Slabbe tot ónder de eerstvolgende pan. Bij de schouders loopt
        # het zink op, anders zou je van bovenaf het donkere onderdak zien.
        if a0[0] != a1[0]:
            B.vlak("zink", [st.p(*a0, voor), st.p(*a1, voor), aansluiting(*a1), aansluiting(*a0)])
        for f, mat, r in ((.13, "raamhout", .021), (.85, "zink", .018)):
            p, q = [st.p(a[0]*f+i[0]*(1-f), a[1]*f+i[1]*(1-f), voor+.006)
                    for a, i in ((a0, i0), (a1, i1))]
            B.staaf(mat, p, q, r, 6 if rijk(B) else 3)
    # Boeibord en onderzijde van de vooruitspringende kap.
    b = m["portaal_breedte_m"]/2
    blok(B, st, HOUT, -b, b, zg-.227, zg-.163, voor+.008, VOOR+.13)
    for s in (-1, 1):
        x = s*(b-.068)
        blok(B, st, HOUT, x-.085, x+.085, zg-.184, zg+.048, voor, VOOR+.04)


def _portaal(B, st, m, met_deur):
    d, dw, b = m["portaal_diepte_m"], m["wand_diepte_m"], m["portaal_breedte_m"]/2
    deurmaat = m["deur_breedte_m"]/2
    z, t = m["vloer_m"], m["hoogte_goot_m"]-.22
    deur(B, st, m, d, met_deur)
    for s in (-1, 1):
        for x in (s*(b-.055), s*(deurmaat+.058)):
            blok(B, st, HOUT, x-.058, x+.058, z, t, d+.011, .16)
            if rijk(B):
                blok(B, st, HOUT, x-.035, x+.035, z+.14, t-.07, d+.02, .014)
                bossing(B,st,HOUT,x-.034,x+.034,z+.15,t-.084,d+.02,
                        [(0,0),(2,2),(4,2.4),(7,1),(10,1),(13,3),(16,4),(20,1)])
                for h in (z+.18,1.175,2.436,t-.12):
                    schroef(B,st,x,h,d+.0205,r=.0041,hoek=2*h)
        vak(B, st, m, *sorted((s*(deurmaat+.116), s*(b-.113))), d, 2)
        wang = Stelsel(st.p(s*b, 0, d), s*st.u)
        vak(B, wang, m, *sorted((s*.115, s*(d-dw+.092))), 0, 2)
        x = s*(b-.038)
        blok(B, st, HOUT, x-.051, x+.051, z, t, dw+.042, .231)
    for h in (m["hoogte_tussenregel_m"]-.06, t-.081):
        blok(B, st, HOUT, -b-.015, b+.015, h, h+.036, d+.041, .093)


def _wand(B, st, hoek, m):
    dw, w, b = m["wand_diepte_m"], m["wand_breedte_m"]/2, m["portaal_breedte_m"]/2
    z, t = m["vloer_m"], m["hoogte_goot_m"]-.22
    schuin, lang = (dw+w)/sqrt(2), (dw-w)/sqrt(2)
    for s in (-1, 1):
        vak(B, st, m, *sorted((s*b, s*(w-.094))), dw, 4)
        x = s*(w-.048)
        blok(B, st, HOUT, x-.067, x+.067, z, t, dw+.018, .206)
        if m["hoekvorm"] == "rond":
            continue
        x = s*(lang-.049)
        blok(B, hoek, HOUT, x-.059, x+.059, z, t, schuin+.009, .207)
    if m["hoekvorm"] == "rond":
        return
    for j in (-1, 0, 1):
        u = 2*lang*j/3
        vak(B, hoek, m, max(-lang+.1, u-lang/3+.042), min(lang-.1, u+lang/3-.042), schuin, 3)
    for u in (-lang/3, lang/3):
        blok(B, hoek, HOUT, u-.042, u+.042, z, t, schuin+.006, .20)


def _uitsparing(m):
    """Eerste drie pannenrijen onderbreken. De snede ligt aan een panrand."""
    half = m["dakzijde_m"]/2
    breedte = m["pan_breedte_m"]
    helling = (m["hoogte_top_m"]-m["hoogte_goot_m"])/half
    l = half-m["schoorsteen_m"]/2
    rijen = round(l*math.hypot(1, helling)/m["pan_lengte_m"])
    return math.ceil(m["portaal_breedte_m"]/(2*breedte))*breedte, half-3*l/rijen


def _dak(B, st, m):
    """Eén dakschild. Kleinschalige golven met per rij een overhangende voorkant."""
    half, zg, zt = m["dakzijde_m"]/2, m["hoogte_goot_m"], m["hoogte_top_m"]
    sch, helling = m["schoorsteen_m"]/2, (zt-zg)/half

    def punt(u, g, h=0):
        return st.p(u, zt-g*helling+h, g)

    # De kapjes staan vóór de pannen. Een gesloten onderdak voorkomt kieren.
    rand, knip = _uitsparing(m)
    B.vlak("lood_donker" if rijk(B) else PAN,
           [punt(-half, half), punt(-rand, half), punt(-rand, knip), punt(rand, knip),
            punt(rand, half), punt(half, half), punt(sch, sch), punt(-sch, sch)])
    hoek = Stelsel((0, 0, 0), st.u+st.n)
    def keper(g, h):
        return hoek.p(0, zt-g*helling+h, g*sqrt(2))

    B.staaf("zink", keper(half, .045), keper(sch, .045), .082, 10 if rijk(B) else 5)
    as_keper = (keper(half, .045)-keper(sch, .045)).normalized()
    dwars = as_keper.cross(hoek.u)
    B.vlak("zink", [keper(half, .045)+.082*(hoek.u*cos(i*pi/5)+dwars*sin(i*pi/5)) for i in range(10)])
    if not rijk(B):
        return
    stap = m["pan_breedte_m"]
    n = round((half-sch)*math.hypot(1, helling)/m["pan_lengte_m"])
    for j in range(n):
        g = half-(half-sch)*j/n
        l = half-(half-sch)*(j+1)/n
        # Bij de snijlijn met de huif verdwijnen de pannen onder het zink.
        for i in range(math.floor(-g/stap), math.ceil(g/stap)):
            if j < 3 and abs((i+.5)*stap) < rand:
                continue
            if g > half-1.32 and abs((i+.5)*stap) < .36:
                continue
            rij = [(max(-g, min(g, (i+f)*stap)), h)
                   for f, h in ((0, .012), (.17, .003), (.42, 0), (.59, .01), (.76, .046), (.89, .042), (1, .012))]
            for (x, h), (y, k) in zip(rij, rij[1:]):
                if y-x < .0001:
                    continue
                a, b = max(-l, min(x, l)), max(-l, min(y, l))
                p, q = punt(x, g, h+.036), punt(y, g, k+.036)
                boven = [punt(b, l, k+.01), punt(a, l, h+.01)] if b-a > .0001 else [punt(b, l, .026)]
                B.vlak(KLEI, [p, q, *boven])
                B.vlak(KLEI, [punt(x, g, h+.006), punt(y, g, k+.006), q, p])
    for j in range(24):
        g = half-(half-sch)*j/24
        B.staaf("zink", keper(g, .045), keper(g-.021, .045), .094, 10)


def _goot(B, st, m):
    half, z = m["dakzijde_m"]/2, m["hoogte_goot_m"]
    for s in (-1, 1):
        a, b = sorted((s*1.215, s*half))
        for mat, laag, hoog, d, dik in ((HOUT, -.22, -.04, 0, .14), ("zink", -.128, .002, .02, .092),
                                         (HOUT, -.232, -.192, .031, .178), ("zink", -.024, .023, .047, .141)):
            # Eén kopse kant loopt door, de volgende sluit er haaks op aan.
            links = a+dik if s<0 and d==0 else a
            blok(B, st, mat, links, b, z+laag, z+hoog, half+d, dik)
        if rijk(B):
            for i in range(6):
                x = s*(1.46+i*.645)
                blok(B, st, "lood", x-.019, x+.019, z-.173, z-.008, half+.029, .036)
                schroef(B, st, x, z-.092, half+.029, r=.0061, hoek=.71*i)
            B.staaf("zink", st.p(a,z+.016,half+.051), st.p(b,z+.016,half+.051),.015,10)
    # Ringbalk tussen de opstaande stijlen van de vier hoeken.
    p = m["paal_m"]
    blok(B, st, HOUT, -p, p, z-.353, z-.219, p+.085, .17)
    if rijk(B):
        for i in range(-9, 10):
            x = i*.52
            if abs(x) > 1.24:
                blok(B, st, HOUT, x-.035, x+.035, z-.291, z-.219, half-.117, .954)


def _paal(B, st, m):
    """Hardstenen voet, afgeschuinde schacht en gebogen schoren onder de ringbalk."""
    p, v, t = m["paal_m"], m["vloer_m"], m["hoogte_goot_m"]-.35
    x, y, _ = st.p(p, 0, p)
    # De hartlijnen blijven vast. Onderste schacht apart van voet, schorenaanslag en kapiteel.
    r = m["paal_breedte_m"]*.5
    profiel = [(1.48*r,v), (1.48*r,v+.137), (r,v+.18), (r,1.15), (1.18*r,1.17),
               (1.18*r,1.227), (.92*r,1.266), (.92*r,2.45), (1.43*r,2.485), (1.59*r,2.562),
               (1.13*r,2.62), (1.13*r,t-.098), (.143,t-.041), (.143,t)]
    for j, ((r0, a), (q, b)) in enumerate(zip(profiel, profiel[1:])):
        mat = "hardsteen" if j < 2 else ("raamhout" if j in (4, 8, 12) else HOUT)
        B.ring(mat, x, y, r0*sqrt(2), a, q*sqrt(2), b, 4, pi/4, pi*2.25)
    B.vlak(HOUT, [(x+i*.143, y+j*.143, t) for i, j in ((-1,-1), (1,-1), (1,1), (-1,1))])
    for n in (st.u, st.n):
        for s in (-1, 1):
            vl = Stelsel((x, y, 0), n*s)
            if rijk(B):
                blok(B, vl, HOUT, -.036, .036, v+.217, 1.13, r+.004, .011)
                bossing(B,vl,HOUT,-.036,.036,v+.214,1.134,r+.003,
                        [(0,0),(3,4),(7,6),(10,6),(14,2),(16,2),(19,5),(21,4),(24,1)])
                for u in (-.025,0,.025):
                    blok(B,vl,HOUT,u-.006,u+.006,1.33,2.37,.92*r+.004,.009)
            # Kwartboog met een open zwik, F91747.
            seg = 12 if rijk(B) else 5
            lijn = [vl.p(.54-(.54-r)*cos(pi*j/(2*seg)), 2.554+.608*sin(pi*j/(2*seg))) for j in range(seg+1)]
            for a, b in zip(lijn, lijn[1:]):
                B.staaf(HOUT, a, b, .031, 6 if rijk(B) else 4)


def _schoorsteen(B, m):
    """Doorlopende rookopeningen en een open ijzeren bekroning naar F32804 en GN1169-A."""
    r, kap = m["schoorsteen_m"]/2, m["schoorsteen_top_m"]
    kroon, vaan, spits = m["kroon_top_m"], m["windvaan_m"], m["hoogte_spits_m"]
    z = m["hoogte_top_m"]-2*r*(m["hoogte_top_m"]-m["hoogte_goot_m"])/m["dakzijde_m"]
    def vierkant(mat, breed, a, b):
        B.doos(mat, -breed, -breed, a, breed, breed, b)
    vierkant("lood", r+.061, z-.104, z+.154)
    if rijk(B):
        for i in range(4):
            st=Stelsel((0,0,0),(sin(i*pi/2),-cos(i*pi/2),0))
            # Omgezette loodslab met afwaterende schuine rug over de pannen.
            lip = r+.064
            B.vlak("lood",[st.p(x,h,g) for x,h,g in [(-lip,z+.149,lip),
                     (lip,z+.149,lip),(r,z+.192,r),(-r,z+.192,r)]])
            blok(B,st,"lood",-lip,lip,z+.13,z+.158,lip+.007,.018)
            maat = .374 if i%2 else .3551
            blok(B,st,"zink",-maat,maat,kap-.049,kap-.026,.374,.019)
    metsel(B,r,z+(.186 if rijk(B) else .138),kap-.494)
    vierkant("hardsteen", r+.039, kap-.604, kap-.551)
    metsel(B,r,kap-.494,kap-.278,rook=True)
    metsel(B,r,kap-.278,kap-.193)
    vierkant("natuursteen", r+.051, kap-.193, kap-.14)
    vierkant("hardsteen", r+.095, kap-.14, kap-.036)
    vierkant("zink", r+.11, kap-.036, kap)
    n = 8 if rijk(B) else 4
    for i in range(4):
        a = pi/4+i*pi/2
        def punt(rd, f):
            return (rd*cos(a), rd*sin(a), kap+f*(kroon-kap))
        profiel = [(.318, 0), (.318, .114), (.353, .119), (.385, .18), (.404, .283),
                   (.395, .37), (.367, .46), (.327, .516), (.249, .57), (.155, .666),
                   (.076, .79), (.021, .946)]
        for p, q in zip(profiel, profiel[1:]):
            B.staaf(METAAL, punt(*p), punt(*q), .015, n)
        B.staaf(METAAL, punt(.03, .206), punt(.366, .206), .011, n)
        B.staaf(METAAL, punt(.148, .065), punt(.148, .437), .012, n)
        if rijk(B):
            B.staaf(METAAL, punt(.148, .381), punt(.148, .44), .022, 6)
    B.paal(METAAL, 0, 0, kap, spits, .019, n, .009)
    for h, r0 in ((kroon, .042), (kroon+.19, .035), (spits-.266, .026)):
        B.paal(METAAL, 0, 0, h-.063, h, .015, n, r0)
        B.paal(METAAL, 0, 0, h, h+.063, r0, n, .014)
    for s in (-1, 1):
        B.staaf(METAAL, (0, 0, kroon+.17), (0, s*.104, kroon+.235), .013, n)
        B.staaf(METAAL, (0, s*.104, kroon+.235), (0, s*.11, kroon+.059), .011, n)
    if m["windvaan"]:
        rand = [(-.28, 0), (-.13, -.048), (.219, -.048), (.161, .005), (.22, .074), (-.13, .066)]
        for s in (-1, 1):
            B.vlak(METAAL, [(.006*s, y, vaan+h) for y, h in rand[::s]])


def _binnen(B, st, m, met_bank):
    """Eén wand uit #218 en de optionele inrichting van de wachtvakken."""
    dw, w = m["wand_diepte_m"]-.12, m["wand_breedte_m"]/2-.03
    stelsel = Stelsel((0, 0, 0), st.u*dw+st.n*w)
    if m["schotten"]:
        schot(B, Stelsel((0, 0, 0), -stelsel.n), m, math.hypot(w, dw)+.07)
        if met_bank:
            bank = Stelsel(stelsel.p(-2.51, 0, .093), stelsel.n)
            zitbank(B, bank, m, 0, 2.19)


def _vloer(B, m):
    """Planken binnen de gevel, stoep onder het overstek."""
    dw, w = m["wand_diepte_m"]-.072, m["wand_breedte_m"]/2
    v, b = m["vloer_m"], m["portaal_breedte_m"]/2
    trap = m["portaal_diepte_m"]-.11
    n = 52 if rijk(B) else 1
    # Achter de smalle planknaden ligt een doorlopende ondervloer.
    omtrek = [(dw, w), (w, dw), (-w, dw), (-dw, w), (-dw, -w), (-w, -dw), (w, -dw), (dw, -w)]
    def eind(y):
        return min(dw, dw+w-abs(y))

    if m["hoekvorm"] == "rond":
        boog = rond.Boog(m)
        c = boog.hart/sqrt(2)
        r = boog.r-.072

        # De plankkoppen verspringen achter de dichte wangen. Dezelfde omtrek
        # sluit de ondervloer en de vereenvoudigde vloer onder het beschot.
        def eind(y):
            if abs(y) <= w-.095:
                return dw
            return max(w-.052, c+sqrt(max(0, r*r-(abs(y)-c)**2)))

        kwart = [(dw,w-.052)]
        for j in range(17):
            a = pi/4+boog.half*(j/8-1)
            kwart.append((c+r*cos(a), c+r*sin(a)))
        kwart.append((w-.052,dw))
        omtrek = []
        for i in range(4):
            omtrek.extend(kwart)
            kwart = [(-y,x) for x,y in kwart]
    B.vlak("roet", [(x, y, v+.004) for x, y in omtrek])
    if n > 1:
        for i in range(n):
            y = -dw+2*dw*i/n
            h = y+2*dw/n-.003
            a, breed = eind(y), eind(h)
            B.vlak(NERF, [(-a, y, v+.018), (a, y, v+.018), (breed, h, v+.018), (-breed, h, v+.018)])
    else:
        B.vlak(NERF, [(x, y, v+.018) for x, y in omtrek])
    for i in range(4):
        st = Stelsel((0, 0, 0), (sin(i*pi/2), -cos(i*pi/2), 0))
        B.vlak(NERF, [st.p(x, v+.018, d) for x, d in ((-b, trap), (b, trap), (b, dw), (-b, dw))])
    s, r = m["stoep_zijde_m"]/2, m["stoep_straal_m"]
    rand = []
    n = 10 if rijk(B) else 4
    for i, (sx, sy) in enumerate(((1, 1), (-1, 1), (-1, -1), (1, -1))):
        for j in range(n+1):
            a = (i+j/n)*pi/2
            rand.append(((s-r)*sx+r*cos(a), (s-r)*sy+r*sin(a)))
    B.vlak("trottoir", [(x, y, v) for x, y in rand])
    for (x, y), (a, b) in zip(rand, rand[1:]+rand[:1]):
        B.vlak("hardsteen", [(x, y, 0), (a, b, 0), (a, b, v), (x, y, v)])


def _volume(B, m):
    """Alleen de silhouetten, zonder ramen. De hoofdbouw laat dit niveau weg."""
    dw, w = m["wand_diepte_m"], m["wand_breedte_m"]/2
    d, b = m["portaal_diepte_m"], m["portaal_breedte_m"]/2
    half, z = m["dakzijde_m"]/2, m["hoogte_goot_m"]
    for i in range(4):
        st = Stelsel((0, 0, 0), (sin(i*pi/2), -cos(i*pi/2), 0))
        rand = [(-w, dw), (-b, dw), (-b, d), (b, d), (b, dw), (w, dw), (dw, w)]
        if m["hoekvorm"] == "rond":
            boog = rond.Boog(m)
            c = boog.hart/sqrt(2)
            rand = rand[:-1]+[(c+boog.r*sin(pi/4+boog.half*(i/4-1)),
                               c+boog.r*cos(pi/4+boog.half*(i/4-1))) for i in range(9)]+rand[-1:]
        for (u, a), (v, c) in zip(rand, rand[1:]):
            B.vlak(HOUT, [st.p(u, 0, a), st.p(v, 0, c), st.p(v, z, c), st.p(u, z, a)])
        B.vlak(PAN, [st.p(-half, z, half), st.p(half, z, half), (0, 0, m["hoogte_top_m"])])
        uurwerk.vlak(B, st, HOUT, [(-half, z-.2), (half, z-.2), (half, z), (-half, z)], half)
        blok(B, st, HOUT, -.6, .6, z, m["hoogte_klok_m"]+.52, d+VOOR, 1.35)
    r = m["schoorsteen_m"]/2
    B.doos("baksteen", -r, -r, m["hoogte_top_m"]-.27, r, r, m["schoorsteen_top_m"])


def tramhuisje(B, m):
    if m["hoekvorm"] not in ("schuin","rond"):
        raise ValueError(m["hoekvorm"])
    materialen(m)
    if m["hoekvorm"] == "rond":
        rond.stoffen(m)
    if not B.detail:
        _volume(B, m)
        return
    dw, w = m["wand_diepte_m"], m["wand_breedte_m"]/2
    b = m["portaal_breedte_m"]/2
    schuin, lang = (dw+w)/sqrt(2), (dw-w)/sqrt(2)
    hoek = Stelsel((0, 0, 0), (1, -1, 0))
    t, half = m["hoogte_goot_m"]-.22, m["dakzijde_m"]/2
    r = m["schoorsteen_m"]/2
    deel = B.v

    def reeks(naam, maker, *args, zijden=range(4)):
        # Dezelfde maas delen, ook voor de geprofileerde pannen en het beslag.
        if not zijden:
            return
        vorm = "gtn_"+naam
        B.vorm(vorm)
        maker(B, *args)
        B.v = deel
        for i in zijden:
            B.plaats(f"stoffering.{vorm}_{i}", vorm, Matrix.Rotation(i*pi/2, 4, "Z"))

    reeks("dak", _dak, WERELD, m)
    reeks("goot", _goot, WERELD, m)
    reeks("huif", _huif, WERELD, m)
    reeks("klok", _klok, WERELD, m, zijden=range(4 if m["vierde_klok"] else 3))
    reeks("portaal", _portaal, WERELD, m, True, zijden=range(4 if m["vierde_deur"] else 3))
    if not m["vierde_deur"]:
        reeks("blind", _portaal, WERELD, m, False, zijden=[3])
    B.na_objecten.append(polijst)
    reeks("gevel", _wand, WERELD, hoek, m)
    reeks("paal", _paal, WERELD, m)
    if m["hoekvorm"] == "rond":
        reeks("bocht", rond.wand, hoek, m)
        reeks("bank", rond.bank, hoek, m, zijden=m["banken"])
        reeks("veld", rond.veld, hoek, m, zijden=m["lichte_hoeken"])
    else:
        reeks("bank", zitbank, hoek, m, schuin+.016, 2*lang-.174, zijden=m["banken"])
        reeks("scherm", scherm, hoek, m, schuin, 2*lang-.168, zijden=m["scherm"])
    if m["schotten"]:
        wachten = [i for i in range(4) if m["inrichting"] and i != m["etalage"]]
        reeks("binnen", _binnen, WERELD, m, True, zijden=wachten)
        reeks("schot", _binnen, WERELD, m, False, zijden=[i for i in range(4) if i not in wachten])
    if m["etalage"] >= 0:
        reeks("vitrine", etalage, WERELD, m, -w+.115, -b-.024, dw, zijden=[m["etalage"]])
        if m["inrichting"] and m["schotten"]:
            reeks("toonbank", toonbank, WERELD, m, zijden=[m["etalage"]])
    B.vorm("gtn_kap")
    _schoorsteen(B, m)
    B.doos(HOUT, -half, -half, t, half, half, t+.09)
    if rijk(B):
        for j in range(-23, 24):
            y = j*.212
            B.doos("raamhout", -half+.11, y-.009, t-.009, half-.11, y+.009, t+.002)
    B.plaats("stoffering.gtn_kap", "gtn_kap", Matrix.Identity(4))
    B.v = deel
    metsel(B,r,m["vloer_m"],t)
    _vloer(B, m)


def plaats_bij_spoor(B, begin, gegevens, eerste=0):
    """Alleen het eigen vlakwerk en de zojuist geplaatste delen transformeren."""
    draai = Matrix.Rotation(math.radians(gegevens["richting_graden"]), 4, "Z")
    wereld = Matrix.Translation(Vector((gegevens["x_m"], gegevens["y_m"], 0))) @ draai
    for _, punten in B.v[begin:]:
        for punt in punten:
            punt[:] = wereld @ punt
    for i in range(eerste, len(B.plaatsen)):
        naam, vorm, plek = B.plaatsen[i]
        if vorm.startswith("gtn_"):
            B.plaatsen[i] = (naam, vorm, wereld @ plek)


def bouw_tramhuisje(B, o):
    th = o["tramhuisje"]
    begin, eerste = B.merk(), len(B.plaatsen)
    tramhuisje(B, th)
    plaats_bij_spoor(B, begin, th, eerste)
