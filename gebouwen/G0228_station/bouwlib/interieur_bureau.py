"""De driedelige tochtpui op HUA 959-3210, en de aanroep van het plaatskaartenbureau."""
from math import asin, cos, radians, sin

from mathutils import Matrix, Vector

from .geo import Stelsel
from .plaatskaartenbureau.kast import HOUT, OP, boogkop, paneel, profiel, strook


def windvang(B, p):
    """Tochtportaal: vaste vakken en dubbele deuren, onder een gekanteelde kroon.

    Stijlen, boogjes, roeden, panelen en hout zijn die van het plaatskaartenbureau: op F65731 is het hetzelfde timmerwerk.
    De stijlen staan op 959-3210, de hoogten komen van F65729, F33161 en F65731.
    Een punt ligt op afstand t langs een lijn, d meter naar de hal toe.
    """
    B.kies("windvang")
    g = p.data["windvang"]
    vloer, midden = p.z, sum(p.assen)/2
    b, zij = g["middenfront_m"]/2, g["asafstand_m"]/2
    y = p.d-g["zijschot_m"]
    neus = y+g["uitbouw_m"]
    breed = p.wangen[1]-midden
    licht, tussen = g["licht_m"], g["roedestijl_m"]
    onder, (glas0, glas1), (roede0, roede1) = g["paneel_m"], g["glas_m"], g["roede_m"]
    boven0, boven1 = g["bovenlicht_m"]
    kroon, (tand0, tand1), (groef, bodem) = g["kroon_m"], g["tand_m"], g["fries_m"]
    voet, voorkant, dak = kroon[0][1], kroon[-1][0], g["dak_m"]
    top, (steek, gleuf, diep) = g["hoogte_m"], g["kanteel_m"]

    class Lijn:
        """Gebroken lijn met verstekhoeken. De hal ligt links van de looprichting."""

        def __init__(self, punten):
            self.q = [Vector((midden+x, yy, 0)) for x, yy in punten]
            self.r = [(n-m).normalized() for m, n in zip(self.q, self.q[1:])]
            self.n = [Vector((-r.y, r.x, 0)) for r in self.r]
            self.l = [(n-m).length for m, n in zip(self.q, self.q[1:])]

        def p(self, i, t, h, d):
            for rand, k in ((t <= 0, i), (t >= self.l[i], i+1)):
                if rand:
                    m, n = self.n[max(k-1, 0)], self.n[min(k, len(self.n)-1)]
                    plek = self.q[k]+(m+n)*d/(1+m.dot(n))
                    break
            else:
                plek = self.q[i]+self.r[i]*t+self.n[i]*d
            return (plek.x, plek.y, vloer+h)

        def blok(self, mat, i, t0, t1, h0, h1, d0, d1, rug=True, schuin=0):
            a, v = ([self.p(i, t1-c, h0, d), self.p(i, t0+c, h0, d), self.p(i, t0+c, h1, d), self.p(i, t1-c, h1, d)]
                    for d, c in ((d0, 0), (d1, schuin)))
            B.hex(mat, a, v, rug)

        def profiel(self, mat, punten):
            for (d0, h0), (d1, h1) in zip(punten, punten[1:]):
                for i, l in enumerate(self.l):
                    B.vlak(mat, [self.p(i, l, h0, d0), self.p(i, 0, h0, d0), self.p(i, 0, h1, d1), self.p(i, l, h1, d1)])

        def hoek(self, k, half, d0, d, reeks):
            """Hoekstijl om punt k, met de twee kanten evenwijdig aan de vakken en afgeschuinde randen naast het glas."""
            i, j = k-1, k
            li = self.l[i]
            rond = [[self.p(i, li-half, h, d-c), self.p(i, li-half+c, h, d), self.p(i, li, h, d), self.p(j, half-c, h, d),
                     self.p(j, half, h, d-c), self.p(j, half, h, d0), self.p(i, li, h, d0), self.p(i, li-half, h, d0)]
                    for h, c in reeks]
            for (r, s), (c0, c1) in zip(zip(rond, rond[1:]), zip([c for _, c in reeks], [c for _, c in reeks][1:])):
                for m in range(8):
                    n = (m+1) % 8
                    hoeken = [(r[n], c0), (r[m], 1), (s[m], 1), (s[n], c1)] if m in (0, 3) else [(q, 1) for q in (r[n], r[m], s[m], s[n])]
                    houd = [q for q in range(4) if hoeken[q][1]]
                    if m not in (0, 3) or c0 or c1:
                        strook(B, HOUT, [hoeken[q][0] for q in houd], [OP[q] for q in houd])

    class Raam:
        """Een zijde van het portaal zoals het plaatskaartenbureau hem verwacht: u loopt naar rechts, gezien uit de hal."""

        def __init__(self, lijn, i):
            self.lijn, self.i = lijn, i

        def p(self, u, h, d):
            return self.lijn.p(self.i, -u, h, d)

    voetreeks = [(0, 0, 0)]+g["uitsnede_voet_m"]
    kopreeks, om_roede = g["uitsnede_kop_m"], g["uitsnede_roede_m"]
    d0, d1 = g["uitsnede_d_m"]
    laag0, laag1, hoog0, hoog1 = g["paneelstop_m"]
    schuin = g["afschuining_m"]
    paneelreeks = [(0, 0, 0), (laag0, 0, 0), (laag1, schuin, 0), (hoog0, schuin, 0), (hoog1, 0, 0), (glas0, 0, 0)]
    schuin, laag0, laag1, hoog0, hoog1 = g["stijlrand_m"]
    postreeks = [(0, 0, 0), (laag0, 0, 0), (laag1, schuin, 0), (hoog0, schuin, 0), (hoog1, 0, 0), (voet+.01, 0, 0)]

    def uitgesneden(lijn, i, a, e, reeks, zijden, d0=d0, d1=d1, draairand=0, sponning=False):
        """Stijl met de uitsnede van het plaatskaartenbureau, aan de kant van elk licht.

        reeks = [(hoogte, afschuining, inkeping)] van onder naar boven; zijden = waar een licht aan grenst.
        De achterkant blijft recht: op F65729 heeft elk licht één rechte en één uitgesneden kant.
        """
        def rand(h, c, k):
            (m, q), (n, r) = ((c*z, k*z) for z in zijden)
            return [lijn.p(i, t, h, d) for t, d in ((a, d0), (a+q, d1-m), (a+q+m, d1), (e-r-n, d1), (e-r, d1-n), (e, d0))]
        for onder_, boven in zip(reeks, reeks[1:]):
            r, s = rand(*onder_), rand(*boven)
            for k in range(5):
                if not zijden[k > 2] and k != 2:
                    continue
                if sponning and k in (0, 4):
                    # B1-01. Laat de uitsnede 5 mm vóór de ruit ophouden (C).
                    # De rechte rug en de uitgesneden voorzijde op F65729 komen
                    # nu samen in een sponning, zonder verwrongen zijvlakken.
                    t, teken = (a, 1) if k == 0 else (e, -1)
                    def snede(z, c, q):
                        u = t+teken*q
                        rij = [(u, d1-c), (u, .006), (t, .006), (t, d0)]
                        return [lijn.p(i, x, z, d) for x, d in rij[::teken]]
                    laag, hoog = snede(*onder_), snede(*boven)
                    for j in range(3):
                        punten = [laag[j], laag[j+1], hoog[j+1], hoog[j]]
                        houd = [m for m in range(4) if punten[m] != punten[m-1]]
                        if len(houd) >= 3:
                            strook(B, HOUT, [punten[m] for m in houd], [OP[m] for m in houd])
                    continue
                hoeken, slijt = [r[k+1], r[k], s[k], s[k+1]], OP
                if k in (1, 3):                 # de afschuining loopt op een punt uit
                    houd = [m for m in range(4) if (m not in (1, 2) if k == 3 else m not in (0, 3)) or (onder_, onder_, boven, boven)[m][1]]
                    if len(houd) < 3:
                        continue
                    hoeken, slijt = [hoeken[m] for m in houd], [OP[m] for m in houd]
                strook(B, HOUT, hoeken, slijt)
        # Rug, en een rechte zijkant waar geen licht aan grenst.
        h0, h1 = reeks[0][0], reeks[-1][0]
        if draairand:
            # B1-01. De rechthoekige achterhoek zou tijdens de slag door de post
            # draaien. Rond de rug concentrisch af, tot 3 mm vrij bij een as op 45 mm.
            # De voorzijde draait van de post weg. Behoud daar de bestaande snede.
            t = a if draairand > 0 else e
            r, n = .042, 6 if B.detail == 1 else 12
            boog = [asin(d0/r)*(1-j/n) for j in range(n+1)]
            randje = [(t+draairand*r*(1-cos(u)), r*sin(u)) for u in boog]+[(t, d1)]
            rugpunt = e if draairand > 0 else a
            keten = [(rugpunt, d0)]+randje
            if draairand > 0:
                keten.reverse()
            laag, hoog = ([lijn.p(i, x, h, d) for x, d in keten] for h in (h0, h1))
            for j in range(len(keten)-1):
                # Geen kunstmatige slijtlijn op ieder segment van de ronding.
                slijt = [(0, 0)]*4
                if j == 0:
                    slijt[0] = slijt[3] = (-1, 0)
                if j == len(keten)-2:
                    slijt[1] = slijt[2] = (1, 0)
                strook(B, HOUT, [laag[j], laag[j+1], hoog[j+1], hoog[j]], slijt)
            # Onderzijde van de hangstijl en de kop naast de terugliggende bovenregel.
            if h0 == 0:
                B.vlak(HOUT, (laag+[lijn.p(i, rugpunt, h0, d1)])[::-1])
            else:
                stoot = t+draairand*.032
                kop = [(stoot, d0)]+randje+[(rugpunt, d1), (rugpunt, .033), (stoot, .033)]
                B.vlak(HOUT, [lijn.p(i, x, h1, d) for x, d in kop[::-draairand]])
            return
        for (t, d), (w, q), open_ in (((a, d0), (e, d0), False), ((e, d0), (e, d1), zijden[1]), ((a, d1), (a, d0), zijden[0])):
            if not open_:
                B.vlak(HOUT, [lijn.p(i, t, h0, d), lijn.p(i, w, h0, q), lijn.p(i, w, h1, q), lijn.p(i, t, h1, d)])

    def vak(lijn, i, t0, t1, n=2, hart=None, breedte=licht, sier=True, deel=None, hang=0):
        """Vak met n lichten: panelen, glas met een roede, regel met lijst en bovenlichten.
        deel: "blad" is alleen het stuk onder de lijst, het deurblad; "boven" alleen wat erboven vast blijft staan."""
        hart = (t0+t1)/2 if hart is None else hart
        eerste = hart-(n*breedte+(n-1)*tussen)/2
        ramen = [(eerste+k*(breedte+tussen), eerste+k*(breedte+tussen)+breedte) for k in range(n)]
        randen = [t0]+[t for r in ramen for t in r]+[t1]
        pijl = g["boogje_m"]
        kop = pijl+.006 if sier else 0
        onderkant, neus0, neus1 = g["regellijst_m"]
        neus_r = g["roedeneus_m"]
        blad, boven_ = deel != "boven", deel != "blad"
        for k, (a, e) in enumerate(zip(randen[::2], randen[1::2])):
            if not sier:
                lijn.blok(HOUT, i, a, e, 0, glas1, -.036, .030)
                lijn.blok(HOUT, i, a, e, boven0, boven1, -.036, .030)
                continue
            kant = hang if (k == 0 and hang > 0) or (k == n and hang < 0) else 0
            if blad:
                uitgesneden(lijn, i, a, e, paneelreeks, (k > 0, k < n), d0, .030, kant)
            laag, hoog = ([(h+m, c, q) for m, c, q in voetreeks] for h in (glas0, boven0))
            midden_ = [(roede0-m, c, q) for m, c, q in om_roede]+[(roede1+m, c, q) for m, c, q in reversed(om_roede)]
            koppen = [[(h-m, c, q) for m, c, q in kopreeks] for h in (glas1, boven1)]
            if blad:
                uitgesneden(lijn, i, a, e, laag+midden_+koppen[0]+[(onderkant, 0, 0)], (k > 0, k < n),
                            draairand=kant, sponning=bool(hang))
            if boven_:
                uitgesneden(lijn, i, a, e, hoog+koppen[1]+[(voet+.004, 0, 0)], (k > 0, k < n))
        for a, e in ramen:
            if blad:
                B.vlak(HOUT, [lijn.p(i, t, h, -.012) for t, h in ((a, onder[0]), (e, onder[0]), (e, onder[1]), (a, onder[1]))])
                if sier:
                    paneel(B, Raam(lijn, i), [-e, -a], *onder, -.005, .014, .014)      # steile rand: die blijft scherp
                else:
                    lijn.blok(HOUT, i, a, e, *onder, -.006, .008, False)
                lijn.blok(HOUT, i, a, e, 0, onder[0], -.033, .027)
                lijn.blok(HOUT, i, a, e, onder[1], glas0, -.033, .027)
                if sier:                            # roede met een neus, zoals de tussenregel van het bureau
                    profiel(B, HOUT, Raam(lijn, i), [-e, -a], [(d1-.004, roede0), (d1+neus_r, roede0+.012), (d1+neus_r, roede1-.012),
                                                               (d1-.020, roede1), (-.022, roede1), (-.022, roede0)])
                else:
                    lijn.blok(HOUT, i, a, e, roede0, roede1, -.022, .022)
            for h0, h1 in ((glas0, glas1),)*blad+((boven0, boven1),)*boven_:
                lijn.blok("portaalglas", i, a-.012, e+.012, h0-.004, h1+.004, -.003, .001)   # randen in de sponning
                if sier:
                    lijn.blok(HOUT, i, a, e, h1, h1+kop, d0, .008)
                    boogkop(B, Raam(lijn, i), -e, -a, h1, onderkant if h1 == glas1 else voet+.004, pijl, .008, d1-.003,
                            B.detail != 1)
        in_ = .002 if deel == "blad" else 0             # een los blad laat zijn kopse kant zien: daar valt de regel net binnen de stijlen
        a, e = t0+(.032 if hang > 0 else in_), t1-(.032 if hang < 0 else in_)
        lijn.blok(HOUT, i, a, e, glas1+kop if blad else onderkant, boven0 if boven_ else onderkant, -.039, .033)
        if boven_:
            lijn.blok(HOUT, i, t0, t1, boven1+kop, voet+.01, -.039, .033)
        if sier and boven_:
            lijn.blok(HOUT, i, t0, t1, onderkant, onderkant+.012, .030, d1+.006)
            # Dorpels waar de stijlen op staan, met een schuine bovenkant. Onder de bovenste een lijst met een neus.
            raam, us = Raam(lijn, i), [-t1, -t0]
            profiel(B, HOUT, raam, us, [(d1, neus0-.012), (d1+.016, neus0-.008), (d1+.022, neus0+.002), (d1+.030, neus0+.006),
                                        (d1+.030, neus1-.014), (d1+.020, neus1-.003), (d1+.020, neus1), (d1+.022, neus1),
                                        (d1+.022, boven0-.012), (d1, boven0), (.030, boven0), (.030, neus0-.012)])
        if sier and blad:
            raam, us = Raam(lijn, i), [-t1, -t0]
            dorpel = [(d1+.014, onder[1]), (d1+.014, glas0-.014), (d1, glas0), (.025, glas0), (.025, onder[1])]
            profiel(B, HOUT, raam, us, dorpel)
            if deel == "blad" and not hang:             # bij B1-01 sluit profiel() de koppen al
                for t, rij in ((t0, dorpel), (t1, dorpel[::-1])):
                    B.vlak(HOUT, [lijn.p(i, t, h, d) for d, h in rij])

    zuid = g.get("stand_zuid_graden") or [g["stand_graden"]]*2
    if len(zuid) != 2 or not all(0 <= hoek <= 90 for hoek in zuid):
        raise ValueError("stand_zuid_graden verwacht [binnen, buiten] tussen 0 en 90 graden")
    noord = g.get("stand_noord_graden", [])
    if noord == []:
        noord = [g["stand_graden"]]*2
    if not isinstance(noord, list) or len(noord) != 2 or not all(
            type(hoek) in (float, int) and 0 <= hoek <= 90 for hoek in noord):
        raise ValueError("stand_noord_graden verwacht [middenzijde, noordzijde] tussen 0 en 90 graden")

    def los(i):
        if i == 4:      # Ook dicht blijven de twee noordbladen op hun eigen taatsen staan.
            return True
        return any(zuid) if i == 0 else bool(g["stand_graden"])

    def noordbeslag(hang, vrij):
        """Lokale bladcoördinaten. Behoud de speling onder en boven het eiken."""
        pen, kraag, voetplaat = g["taats_noord_m"]
        boven = g["regellijst_m"][0]
        n = 8 if B.detail == 1 else 16
        # Het tegelvlak ligt 1 mm boven peil. De twee uiteinden sluiten aan op
        # tegel, blad en vaste regel, zonder tweede vlak op het raakvlak.
        for laag, hoog, onder_r, boven_r in ((.001, .008, voetplaat, kraag),
                                             (boven-.006, boven, kraag, voetplaat)):
            profiel = [(onder_r, laag), (onder_r, laag+.001), (pen, laag+.002),
                       (pen, hoog-.002), (boven_r, hoog-.001), (boven_r, hoog)]
            for (r, h), (s, z) in zip(profiel, profiel[1:]):
                B.ring("brons", 0, 0, r, h, s, z, n)
        # Een dunne eiken lip op iedere sluitkant. Laat de rug tegen de stijl open.
        lip = g["sluitlip_noord_m"]
        rij = [(vrij, -.006), (vrij+hang*lip, -.004), (vrij+hang*lip, .004), (vrij, .006)]
        laag, hoog = ([(u, d, z) for u, d in rij[::hang]] for z in (.008, boven-.006))
        for j in range(3):
            B.vlak(HOUT, [laag[j], laag[j+1], hoog[j+1], hoog[j]])
        B.vlak(HOUT, laag[::-1])
        B.vlak(HOUT, hoog)

    def aanslag(lijn, i, t):
        """Lat in de naad van een dubbele deur: de naad blijft te zien, maar je kijkt er niet doorheen."""
        lijn.blok(HOUT, i, t-.012, t+.012, g["regellijst_m"][0] if los(i) else 0, voet, -.026, .014)

    def deurblad(naam, i, vrij, as_t, hart):
        """Een vleugel van een klapdeur, van de sluiting (vrij) tot de stijl waar hij aan hangt (as_t). Open is hij een eigen voorwerp met de oorsprong op
        zijn as. Die ligt een halve bladdikte in het blad: open blijft er zo een naad van 6 tot 9 mm naast de stijl. Hij draait het portaal in."""
        t0, t1 = sorted((vrij, as_t))
        if not los(i):
            vak(front, i, t0, t1, hart=hart)
            return
        vak(front, i, t0, t1, hart=hart, deel="boven")
        as_ = Vector(front.p(i, as_t+(.045 if vrij > as_t else -.045), 0, 0))
        B.vorm("portaalblad_"+naam)
        # B1-01. Bij een kier blijft ook de andere vleugel een afzonderlijk blad.
        hang = (1 if vrij > as_t else -1) if i in (0, 4) else 0
        if i == 4:     # In noord loopt de lijn van het midden naar buiten.
            hoek = noord[0 if hang > 0 else 1]
        else:
            hoek = zuid[0 if hang < 0 else 1] if i == 0 else g["stand_graden"]
        vak(front, i, t0+(.003 if hang > 0 else 0), t1-(.003 if hang < 0 else 0),
            hart=hart, deel="blad", hang=hang)
        for _, punten in B.v:
            punten[:] = [Vector((q[0], q[1], min(max(q[2], vloer+.008), vloer+g["regellijst_m"][0]-.006)))-as_ for q in punten]      # vrij van de vloer en van de lijst
        if i == 4:
            noordbeslag(hang, vrij-as_t-hang*.045)
        kant = 1 if front.p(i, vrij, 0, 0)[0] > as_.x else -1
        B.plaats(f"windvang.deurblad_{naam}", "portaalblad_"+naam,
                 Matrix.Translation(as_) @ Matrix.Rotation(radians(-kant*hoek), 4, "Z"))
        B.kies("windvang")

    front = Lijn([(-breed, y), (-zij, y), (-b, neus), (b, neus), (zij, y), (breed, y)])
    half, dikte = (m/2 for m in g["stijl_m"])
    rug, voor = g["stijl_voor_m"]-2*dikte, g["stijl_voor_m"]
    for k in range(1, 5):
        front.hoek(k, half, rug, voor, [(h, c) for h, c, _ in postreeks])
    # Zijvakken: vast vak, dubbele deur, vast vak. x is de afstand tot de middenas.
    s1, s2 = g["zijstijlen_m"]
    deur, einde = (s1+s2)/2, g["zijeinde_m"]
    for i, om in ((0, lambda x: breed-x), (4, lambda x: x-zij)):
        def zijvak(x0, x1, hart):
            vak(front, i, *sorted((om(x0), om(x1))), hart=om(hart))
        for x in (s1, s2):
            uitgesneden(front, i, *sorted((om(x-half), om(x+half))), postreeks, (True, True), rug, voor)
        uitgesneden(front, i, *sorted((om(einde-.03), om(breed))), postreeks, (i == 4, i == 0), rug, voor)
        zijvak(zij+half, s1-half, (zij+s1)/2+.045)
        for k, kant, s in ((s1+half, "binnen", -1), (s2-half, "buiten", 1)):
            deurblad(f"{'zuid' if i == 0 else 'noord'}_{kant}", i, om(deur+s*.004), om(k), om(deur+s*g["bladhart_m"][0]))
        zijvak(s2+half, einde-.03, (s2+einde)/2)
        aanslag(front, i, om(deur))
    # Schuine kanten met drie lichten en het middenfront met een dubbele deur.
    for i in (1, 3):
        l = front.l[i]
        vak(front, i, half, l-half, 3, breedte=g["licht_schuin_m"])
    for s in (-1, 1):
        deurblad(f"midden_{'zuid' if s < 0 else 'noord'}", 2, b+s*.004, b+s*(b-half), b+s*g["bladhart_m"][1])
    aanslag(front, 2, b)

    # Kroon: lijsten, hangende tandjes en een fries. Daarboven dunne kantelen; onder elke opening een schuin vlak.
    front.profiel(HOUT, [(.02, voet)]+kroon)
    achter = voorkant-g["friesplank_m"]
    # B1-02. De haakse projectie van het verstek op het glasvlak ligt bij een holle
    # knik verder dan het halve kanteel. Houd daar hout over vóór de eerste sleuf.
    def inspringing(i, d):
        a = Vector(front.p(i, 0, 0, d))-front.q[i]
        b = front.q[i+1]-Vector(front.p(i, front.l[i], 0, d))
        return a.dot(front.r[i]), b.dot(front.r[i])

    def kanteel(i, t0, t1):
        # RAN F65731, bovenrand van de schuine kant. De donkere band is ca. twee
        # scanpixels hoog (B). Een afgeschuinde neus van 3 mm is een interpretatie (C).
        kop = [(achter, bodem), (voorkant, bodem), (voorkant, groef),
               (voorkant-.005, groef), (voorkant-.005, groef+.006), (voorkant, groef+.006),
               (voorkant, top-.015), (voorkant+.003, top-.012), (voorkant+.003, top-.002),
               (voorkant+.001, top), (voorkant-diep, top), (voorkant-diep, groef+.006),
               (achter, groef+.006)]
        r, s = ([front.p(i, t, h, d) for d, h in kop] for t in (t0, t1))
        # De naastliggende helft sluit op het verstek aan. Geen dubbel kopshout in het midden.
        if t0 > 0:
            B.vlak(HOUT, r[::-1])
        if t1 < front.l[i]:
            B.vlak(HOUT, s)
        for j in range(len(kop)):
            k = (j+1) % len(kop)
            strook(B, HOUT, [s[j], r[j], r[k], s[k]], ((0,-1), (0,-1), (0,1), (0,1)))

    def tand(i, t, onder, boven, uit, rug=True):
        # De buitenhoek ligt voorbij de glashoek. Daar mag t dus ook iets
        # buiten de glasmaat liggen, zonder op het verstek vast te klikken.
        def vlak(d):
            hart = front.q[i]+front.r[i]*t+front.n[i]*d
            return [hart+front.r[i]*u+Vector((0, 0, vloer+h))
                    for u, h in ((.020, onder), (-.020, onder), (-.020, boven), (.020, boven))]
        B.hex(HOUT, vlak(.085), vlak(uit), rug)

    for i, l in enumerate(front.l):
        n = max(1, round(l/steek))
        links, rechts = inspringing(i, voorkant+.003)
        marge = gleuf/2+.006
        sleuven = [min(l-rechts-marge, max(links+marge, (k+.5)*l/n)) for k in range(n)]
        for k in range(n+1):
            t0 = sleuven[k-1]+gleuf/2 if k else 0
            t1 = sleuven[k]-gleuf/2 if k < n else l
            if i in (1, 2, 3) or (i == 0 and k == n) or (i == 4 and k == 0):
                kanteel(i, t0, t1)
            else:
                front.blok(HOUT, i, t0, t1, bodem, groef, achter, voorkant)
                front.blok(HOUT, i, t0, t1, groef, groef+.006, achter, voorkant-.005, False)
                front.blok(HOUT, i, t0, t1, groef+.006, top, voorkant-diep, voorkant)
            if k < n:
                e = t1+gleuf
                B.vlak(HOUT, [front.p(i, e, bodem, voorkant), front.p(i, t1, bodem, voorkant),
                              front.p(i, t1, groef+.012, achter), front.p(i, e, groef+.012, achter)])
                front.blok(HOUT, i, t1, e, bodem-.05, groef+.012, achter-.012, achter)
        links, rechts = inspringing(i, g["tand_d_m"])
        for k in range(2*n):
            # Twee tanden per steek. Verdeel ze over het werkelijke voorvlak. Alleen de
            # eerste twee tanden van elk zijfront sluiten aan op de nieuwe hoek.
            t = (k+.5)*l/(2*n)
            if i in (1, 2, 3):
                t = links+(k+.5)*(l-links-rechts)/(2*n)
            elif i == 0 and k >= 2*n-2:
                t -= rechts*(k-(2*n-2)+.5)/2
            elif i == 4 and k < 2:
                t += links*(1.5-k)/2
            if i in (1, 2, 3):
                tand(i, t, tand0, tand1, g["tand_d_m"])
                tand(i, t, g["tandtrede_m"][0], tand0, g["tandtrede_m"][1], False)
            else:
                front.blok(HOUT, i, t-.020, t+.020, tand0, tand1, .085, g["tand_d_m"])
                front.blok(HOUT, i, t-.020, t+.020, g["tandtrede_m"][0], tand0, .085, g["tandtrede_m"][1], False)

    # Zijschotten tussen de drie ingangen: vast licht, enkele klapdeur, vast licht en een dicht stuk.
    for s in (-1, 1):
        schot = Lijn([(s*zij, y-dikte), (s*zij, p.v)])
        q0, q1, q2 = (q-dikte for q in g["schotstijlen_m"])
        for q in (q0, q1, q2):
            schot.blok(HOUT, 0, q-half, q+half, 0, voet, -.070, .070)
        vak(schot, 0, 0, q0-half, 1, sier=False)
        vak(schot, 0, q0+half, q1-half, 2, sier=False)
        vak(schot, 0, q1+half, q2-half, 1, sier=False)
        schot.blok(HOUT, 0, q2+half, schot.l[0], 0, voet, -.045, .045)

    # Plankendak achter de kantelen (959-3211) en een plafond op balkjes, door de bovenlichten te zien (F33161).
    lijn = [(x-midden, yy) for x, yy, _ in [front.p(0, 0, 0, .051)]+[front.p(i, front.l[i], 0, .051) for i in range(5)]]
    maat, half_b, diep_b = g["balkje_m"][0], g["balkje_m"][1]/2, g["balkje_m"][2]
    laag, hoog = voet+.004, voet+.004+diep_b
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(lijn, lijn[1:])):
        plafond = [(midden+x0, p.v), (midden+x1, p.v), (midden+x1, y1), (midden+x0, y0)]
        B.vlak("eiken", [(*q, vloer+hoog) for q in reversed(plafond)])
        front.blok("eiken", i, 0, front.l[i], voet, hoog+.004, -.037, .031)
    for s in (-1, 1):
        schot = Lijn([(s*zij, y-dikte), (s*zij, p.v)])
        schot.blok("eiken", 0, 0, schot.l[0], voet, hoog+.004, -.045, .045)
    for k in range(int((breed-half_b)/maat+.5)):
        for x in (-(k+.5)*maat, (k+.5)*maat):
            voor = next(y0+(y1-y0)*(x-x0)/(x1-x0) for (x0, y0), (x1, y1) in zip(lijn, lijn[1:]) if x0 <= x <= x1)-.09
            l, r = midden+x-half_b, midden+x+half_b
            for hoeken in ([(l, voor, laag), (r, voor, laag), (r, p.v, laag), (l, p.v, laag)],
                           [(l, voor, laag), (l, p.v, laag), (l, p.v, hoog), (l, voor, hoog)],
                           [(r, p.v, laag), (r, voor, laag), (r, voor, hoog), (r, p.v, hoog)]):
                B.vlak("lijst", [(u, v, vloer+h) for u, v, h in hoeken])
    (_, (x1, y1), (x2, y2)), naad = lijn[:3], .004
    for a, e in ((p.v, y1), (y1, y2)):
        n = max(1, round((e-a)/g["dakplank_m"]))
        for k in range(n):
            q0, q1 = a+(e-a)*k/n+naad, a+(e-a)*(k+1)/n-naad
            r0, r1 = (breed if q < y1 else -x1+(x1-x2)*(q-y1)/(y2-y1) for q in (q0, q1))
            B.vlak("eiken", [(midden-r0, q0, vloer+dak), (midden+r0, q0, vloer+dak),
                             (midden+r1, q1, vloer+dak), (midden-r1, q1, vloer+dak)])


def loketten(B, p):
    """Het plaatskaartenbureau (B1.7) staat per onderdeel in de map plaatskaartenbureau/."""
    from . import plaatskaartenbureau
    plaatskaartenbureau.bouw(B, p)
