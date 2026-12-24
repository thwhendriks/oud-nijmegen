"""Maakt de papieren en affiches voor de wanden van de hal (B1.10): eigen werk in de stijl van de jaren dertig.

De maten zijn millimeters. Vormen, teksten en vertrektijden zijn bedacht: niets is overgenomen van een
bestaande affiche of dienstregeling. Plaats en formaat komen van F65730, F65729 en ZN36252 (dossier B1.10).
Gebruik: python3 maak.py (vraagt Pillow en de lettertypen van macOS).
"""
import math
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HIER, NS = Path(__file__).parent, "NEDERLANDSCHE SPOORWEGEN"
FIJN, GROF = .8, 3                          # pixels per millimeter; daarvoor zoveel keer groter getekend
LETTER = {"boek": ("Baskerville.ttc", 4), "fijn": ("Baskerville.ttc", 0), "vet": ("Baskerville.ttc", 1),
          "kop": ("SuperClarendon.ttc", 5), "smal": ("DIN Condensed Bold.ttf", 0), "strak": ("Futura.ttc", 2),
          "rank": ("Futura.ttc", 0), "letter": ("DIN Alternate Bold.ttf", 0)}
PAPIER, INKT = (236, 228, 206), (32, 30, 28)


class Vel:
    """Tekenvel in millimeters, linksboven is 0, 0."""
    def __init__(self, breed, hoog, grond=PAPIER):
        self.s, self.b, self.h = FIJN*GROF, breed, hoog
        self.im = Image.new("RGB", (round(breed*self.s), round(hoog*self.s)), grond)
        self.d = ImageDraw.Draw(self.im)

    def letter(self, soort, maat):
        naam, nr = LETTER[soort]
        for map_ in ("/System/Library/Fonts/Supplemental/", "/System/Library/Fonts/"):
            if Path(map_+naam).exists():
                return ImageFont.truetype(map_+naam, maat*self.s, index=nr)
        raise SystemExit(f"Lettertype {naam} ontbreekt")

    def vorm(self, punten, kleur):
        self.d.polygon([(x*self.s, y*self.s) for x, y in punten], kleur)

    def vlak(self, x0, y0, x1, y1, kleur):
        self.vorm(((x0, y0), (x1, y0), (x1, y1), (x0, y1)), kleur)

    def bol(self, x, y, r, kleur, plat=1):
        self.d.ellipse([(x-r)*self.s, (y-r*plat)*self.s, (x+r)*self.s, (y+r*plat)*self.s], kleur)

    def lijn(self, punten, dik, kleur):
        self.d.line([(x*self.s, y*self.s) for x, y in punten], kleur, max(1, round(dik*self.s)), joint="curve")

    def tekst(self, x, y, tekst, soort, maat, kleur=INKT, anker="lm", ruim=None):
        """Regel op x, y; kleiner gezet als hij breder is dan ruim."""
        f = self.letter(soort, maat)
        while ruim and f.getlength(tekst) > ruim*self.s:
            maat *= .97
            f = self.letter(soort, maat)
        self.d.text((x*self.s, y*self.s), tekst, kleur, f, anchor=anker)
        return maat

    def midden(self, y, tekst, soort, maat, kleur=INKT, marge=30):
        return self.tekst(self.b/2, y, tekst, soort, maat, kleur, "mm", self.b-2*marge)

    def bewaar(self, naam, kleuren=48):
        im = self.im.resize((round(self.b*FIJN), round(self.h*FIJN)), Image.LANCZOS)
        im.quantize(kleuren, dither=Image.Dither.NONE).save(HIER / f"{naam}.png", optimize=True)


def golf(x0, x1, y, hoog, lengte, onder, fase=0):
    """Vlak met een golvende bovenrand."""
    n = 60
    boven = [(x0+(x1-x0)*i/n, y+hoog*math.sin(fase+2*math.pi*(x1-x0)*i/n/lengte)) for i in range(n+1)]
    return boven+[(x1, onder), (x0, onder)]


# De richtingen en stations staan in het dossier; de tijden zijn bedacht.
LIJNEN = (("ARNHEM", ("Elst", "Arnhem", "Utrecht", "Amsterdam")), ("'s-HERTOGENBOSCH", ("Wijchen", "Oss", "'s-Hertogenbosch", "Tilburg")),
          ("VENLO", ("Cuijk", "Boxmeer", "Venlo", "Roermond")), ("KLEEF", ("Groesbeek", "Kranenburg", "Kleef", "Krefeld")))


def tijden(aantal, stops, zaad):
    """Bedachte vertrektijden, van de vroege ochtend tot de late avond."""
    kans, uit = random.Random(zaad), []
    stap = (1350-312)/aantal
    for n in range(aantal):
        q, rij = 312+zaad % 7*3+stap*(n+.7*kans.random()), []
        for i in range(stops):
            rij.append(f"{int(q)//60}.{int(q) % 60:02d}")
            q += kans.randint(9, 22)
        uit.append(rij)
    return uit


def dienstregeling(naam, breed, hoog, kop, lijnen, zaad, woord="NAAR"):
    """Vel met tijden in kolommen: grote kop, dunne lijnen, kleine cijfers."""
    v = Vel(breed, hoog, (212, 202, 176))
    v.midden(32, NS, "vet", 30)
    v.midden(78, kop, "kop", 44)
    v.lijn(((30, 108), (breed-30, 108)), 2.5, INKT)
    w = (breed-60)/len(lijnen)
    for i, (richting, stops) in enumerate(lijnen):
        x = 30+i*w
        v.tekst(x+w/2, 132, f"{woord} {richting}", "smal", 34, INKT, "mm", w-14)
        kol = (w-8)/len(stops)
        for j, s in enumerate(stops):
            v.tekst(x+4+kol*(j+.5), 160, s, "vet", 14, INKT, "mm", kol-3)
        v.lijn(((x+3, 172), (x+w-3, 172)), 1.2, INKT)
        n = int((hoog-215)/16.5)
        for r, rij in enumerate(tijden(n, len(stops), zaad+i)):
            y = 184+r*16.5
            for j, t in enumerate(rij):
                v.tekst(x+4+kol*(j+.5), y, t, "boek", 13.5, INKT, "mm")
            if r % 5 == 4:
                v.lijn(((x+3, y+8.2), (x+w-3, y+8.2)), .7, INKT)
        for j in range(1, len(stops)):
            v.lijn(((x+4+kol*j, 150), (x+4+kol*j, hoog-28)), .5, INKT)
        if i:
            v.lijn(((x, 112), (x, hoog-24)), 1.8, INKT)
    v.lijn(((30, hoog-22), (breed-30, hoog-22)), 1.2, INKT)
    v.midden(hoog-11, "Zon- en feestdagen: zie het afzonderlijke bericht.", "boek", 11)
    v.bewaar(naam, 16)


def waalbrug(naam, breed, hoog):
    """Affiche van Nijmegen: de boog van de Waalbrug (open sinds 1936) boven de rivier."""
    geel, rood, blauw, diep, wit = (232, 190, 96), (182, 62, 40), (54, 104, 128), (26, 48, 66), (240, 232, 212)
    v = Vel(breed, hoog, geel)
    y0, r = hoog*.60, breed*.52
    v.bol(breed*.70, hoog*.27, breed*.13, (244, 222, 160))
    # stad op de heuvel, met een toren
    v.vorm([(0, y0), (0, hoog*.50), (breed*.10, hoog*.47), (breed*.22, hoog*.48), (breed*.40, hoog*.545), (breed*.55, y0)], (120, 84, 62))
    v.vlak(breed*.115, hoog*.33, breed*.165, hoog*.49, (92, 62, 50))
    v.vorm([(breed*.108, hoog*.335), (breed*.14, hoog*.27), (breed*.172, hoog*.335)], diep)
    for x, b, h in ((.02, .07, .455), (.19, .06, .455), (.26, .05, .475), (.32, .05, .50)):
        v.vlak(breed*x, hoog*h, breed*(x+b), hoog*.53, (150, 70, 50))
    v.vlak(0, y0, breed, hoog*.80, blauw)
    for i in range(7):
        v.vlak(breed*(.06+.13*i), y0+hoog*(.03+.022*i), breed*(.30+.10*i), y0+hoog*(.035+.022*i), (96, 146, 162))
    # brug: boog, rijdek en hangers
    c = (breed*.62, y0+breed*.13)
    boog = [(c[0]+r*math.cos(a), c[1]-r*.78*math.sin(a)) for a in (math.pi*i/60 for i in range(6, 55))]
    v.lijn(boog, breed*.034, diep)
    v.lijn([(x, y+breed*.055) for x, y in boog], breed*.012, diep)
    dek = y0-hoog*.035
    for x, y in boog[4:-4:4]:
        v.lijn(((x, y), (x, dek)), breed*.007, diep)
    v.vlak(0, dek, breed, dek+hoog*.018, diep)
    v.vlak(breed*.10, dek, breed*.135, hoog*.66, diep)
    v.vlak(0, hoog*.80, breed, hoog, rood)
    v.midden(hoog*.875, "NIJMEGEN", "strak", hoog*.115, wit)
    v.midden(hoog*.955, "PER SPOOR NAAR DE WAAL", "strak", hoog*.034, wit)
    v.bewaar(naam)


def strand(naam, breed, hoog):
    zand, zee, lucht, rood, wit = (234, 206, 148), (40, 112, 130), (150, 196, 200), (196, 70, 44), (244, 238, 222)
    v = Vel(breed, hoog, lucht)
    v.bol(breed*.24, hoog*.20, breed*.12, (248, 226, 150))
    v.vlak(0, hoog*.42, breed, hoog*.60, zee)
    for i in range(4):
        v.vorm(golf(0, breed, hoog*(.455+.035*i), hoog*.006, breed*.22, hoog*(.462+.035*i), i), (110, 166, 174))
    v.vorm(golf(0, breed, hoog*.585, hoog*.02, breed*1.7, hoog), zand)
    # parasol
    x, y, r = breed*.62, hoog*.50, breed*.27
    v.lijn(((x+breed*.02, y-r*.4), (x-breed*.05, hoog*.76)), breed*.018, (96, 66, 44))
    def baan(k):
        return [(x+r*k*math.sin(t), y-r*.72*math.cos(t)) for t in (math.pi/2*i/10 for i in range(11))]
    for i in range(6):
        p, q = baan(i/3-1), baan((i+1)/3-1)
        m = ((p[-1][0]+q[-1][0])/2, y+r*.07)
        v.vorm(p+[m]+q[::-1], rood if i % 2 else wit)
    v.lijn(((x, y-r*.72), (x+breed*.004, y-r*.86)), breed*.014, (96, 66, 44))
    v.vorm([(breed*.30, hoog*.76), (breed*.56, hoog*.70), (breed*.62, hoog*.735), (breed*.37, hoog*.80)], (66, 122, 120))
    v.midden(hoog*.88, "NAAR ZEE", "strak", hoog*.125, rood)
    v.midden(hoog*.955, "MET EEN DAGRETOUR", "strak", hoog*.040, (52, 60, 66))
    v.bewaar(naam)


def bergen(naam, breed, hoog):
    nacht, sneeuw, schaduw, oranje = (32, 58, 92), (240, 240, 234), (142, 170, 196), (222, 126, 48)
    v = Vel(breed, hoog, nacht)
    v.vorm([(0, hoog*.62), (breed*.30, hoog*.20), (breed*.52, hoog*.50), (breed*.74, hoog*.12), (breed, hoog*.46), (breed, hoog*.80), (0, hoog*.80)], schaduw)
    v.vorm([(0, hoog*.62), (breed*.30, hoog*.20), (breed*.34, hoog*.38), (breed*.22, hoog*.52), (breed*.30, hoog*.70), (0, hoog*.80)], sneeuw)
    v.vorm([(breed*.52, hoog*.50), (breed*.74, hoog*.12), (breed*.76, hoog*.34), (breed*.66, hoog*.46), (breed*.74, hoog*.72), (breed*.40, hoog*.74)], sneeuw)
    v.vorm(golf(0, breed, hoog*.72, hoog*.035, breed*1.4, hoog, 2.2), sneeuw)
    for x, h in ((.08, .13), (.16, .10), (.90, .14), (.82, .10)):
        for k in range(3):
            w = breed*.05*(1-.22*k)
            v.vorm([(breed*x-w, hoog*(.76-h*k*.28)), (breed*x, hoog*(.76-h*(.45+k*.28))), (breed*x+w, hoog*(.76-h*k*.28))], (28, 66, 62))
    v.vlak(0, hoog*.80, breed, hoog, oranje)
    v.midden(hoog*.87, "WINTERSPORT", "strak", hoog*.105, sneeuw)
    v.midden(hoog*.945, "RECHTSTREEKSCHE RIJTUIGEN", "strak", hoog*.036, nacht)
    v.bewaar(naam)


def velden(naam, breed, hoog):
    """Bollenvelden: banen naar een verdwijnpunt, met een molen."""
    lucht, wit, donker = (188, 212, 206), (246, 240, 224), (52, 52, 58)
    v = Vel(breed, hoog, lucht)
    hz, p = hoog*.42, (breed*.62, hoog*.40)
    kleuren = ((204, 58, 50), (92, 128, 68), (238, 190, 62), (92, 128, 68), (224, 126, 150), (92, 128, 68), (150, 74, 132), (92, 128, 68))
    for i in range(-10, 20):
        v.vorm([p, (breed*(i*.14-.2), hoog), (breed*((i+1)*.14-.2), hoog)], kleuren[i % 8])
    v.vlak(0, 0, breed, hz, lucht)
    v.vlak(0, hz-hoog*.012, breed, hz+hoog*.006, (70, 104, 74))
    x = breed*.27
    v.vorm([(x-breed*.065, hz), (x-breed*.038, hz-hoog*.17), (x+breed*.038, hz-hoog*.17), (x+breed*.065, hz)], (112, 66, 50))
    v.vorm([(x-breed*.042, hz-hoog*.168), (x, hz-hoog*.215), (x+breed*.042, hz-hoog*.168)], donker)
    for a in (35, 125, 215, 305):
        q = math.radians(a)
        v.lijn(((x, hz-hoog*.175), (x+breed*.19*math.cos(q), hz-hoog*.175-breed*.19*math.sin(q))), breed*.022, donker)
    v.vlak(0, hoog*.80, breed, hoog, (36, 74, 70))
    v.midden(hoog*.875, "HOLLAND", "strak", hoog*.12, wit)
    v.midden(hoog*.955, "BOLLENVELDEN IN BLOEI", "strak", hoog*.038, wit)
    v.bewaar(naam)


def schip(naam, breed, hoog):
    zee, wit, rood, zwart, lucht = (34, 78, 92), (240, 234, 216), (190, 62, 44), (30, 32, 38), (222, 176, 110)
    v = Vel(breed, hoog, lucht)
    v.vlak(0, hoog*.62, breed, hoog*.82, zee)
    v.vorm([(breed*.20, hoog*.62), (breed*.10, hoog*.42), (breed*.95, hoog*.36), (breed*.86, hoog*.66)], zwart)
    v.vorm([(breed*.24, hoog*.40), (breed*.27, hoog*.33), (breed*.82, hoog*.295), (breed*.86, hoog*.365)], wit)
    v.vorm([(breed*.33, hoog*.32), (breed*.35, hoog*.275), (breed*.74, hoog*.25), (breed*.76, hoog*.30)], wit)
    for x in (.44, .60):
        v.vorm([(breed*x, hoog*.265), (breed*(x+.015), hoog*.12), (breed*(x+.10), hoog*.112), (breed*(x+.105), hoog*.255)], rood)
        v.vorm([(breed*(x+.013), hoog*.14), (breed*(x+.015), hoog*.12), (breed*(x+.10), hoog*.112), (breed*(x+.101), hoog*.133)], zwart)
    for i in range(11):
        v.bol(breed*(.18+.062*i), hoog*(.452-.0036*i), breed*.009, lucht)
    for i in range(4):
        v.vorm(golf(0, breed, hoog*(.64+.04*i), hoog*.007, breed*.26, hoog*(.65+.04*i), i*1.3), (92, 140, 148))
    v.vlak(0, hoog*.82, breed, hoog, wit)
    v.midden(hoog*.88, "NAAR ENGELAND", "strak", hoog*.090, zwart)
    v.midden(hoog*.95, "PER SPOOR EN BOOT", "strak", hoog*.044, rood)
    v.bewaar(naam)


def heide(naam, breed, hoog):
    paars, groen, lucht, wit, geel = (140, 88, 128), (44, 78, 62), (226, 214, 180), (246, 240, 224), (230, 178, 70)
    v = Vel(breed, hoog, lucht)
    v.bol(breed*.30, hoog*.25, breed*.15, geel)
    v.vorm(golf(0, breed, hoog*.50, hoog*.03, breed*1.3, hoog, 1), (178, 136, 160))
    v.vorm(golf(0, breed, hoog*.60, hoog*.03, breed*1.6, hoog, 3), paars)
    for x, y, s in ((.72, .60, 1.), (.86, .64, .8), (.60, .57, .6)):
        v.vlak(breed*(x-.012*s), hoog*(y-.18*s), breed*(x+.012*s), hoog*y, (76, 54, 46))
        for k in range(3):
            v.bol(breed*(x+(k-1)*.05*s), hoog*(y-(.20+.03*(k == 1))*s), breed*.075*s, groen, .75)
    v.vorm([(breed*.30, hoog*.82), (breed*.44, hoog*.62), (breed*.47, hoog*.62), (breed*.56, hoog*.82)], lucht)
    v.vlak(0, hoog*.80, breed, hoog, groen)
    v.midden(hoog*.875, "DE VELUWE", "strak", hoog*.105, wit)
    v.midden(hoog*.952, "WANDELEN VAN STATION TOT STATION", "strak", hoog*.036, geel)
    v.bewaar(naam)


def drukwerk(naam, breed, hoog, regels, grond=PAPIER, inkt=INKT):
    """Affiche van alleen letters: regels van (tekst, letter, maat, ruimte erna); None is een streep."""
    v = Vel(breed, hoog, grond)
    y = hoog*.05
    for tekst, soort, maat, na in regels:
        if tekst is None:
            v.lijn(((breed*.2, y), (breed*.8, y)), maat, inkt)
        else:
            y += maat*.5
            maat = v.midden(y, tekst, soort, maat, inkt, breed*.05)
            y += maat*.5
        y += na
    assert y <= hoog, f"{naam}: tekst loopt van het vel ({y:.0f} > {hoog})"
    v.bewaar(naam, 16)


def kaart(naam, breed, hoog):
    """Schets van het spoorwegnet rond Nijmegen; ligging bij benadering."""
    v = Vel(breed, hoog, (232, 226, 206))
    punten = {"Nijmegen": (.52, .52), "Arnhem": (.60, .33), "Utrecht": (.25, .24), "Amsterdam": (.17, .08), "'s-Hertogenbosch": (.25, .60),
              "Tilburg": (.13, .72), "Venlo": (.72, .86), "Roermond": (.66, .97), "Kleef": (.76, .54), "Zutphen": (.74, .19), "Eindhoven": (.36, .86),
              "Tiel": (.36, .43)}
    def p(n):
        return punten[n][0]*breed, 28+punten[n][1]*(hoog-44)
    for a, b in (("Nijmegen", "Arnhem"), ("Arnhem", "Utrecht"), ("Utrecht", "Amsterdam"), ("Nijmegen", "'s-Hertogenbosch"), ("'s-Hertogenbosch", "Tilburg"),
                 ("Nijmegen", "Venlo"), ("Venlo", "Roermond"), ("Nijmegen", "Kleef"), ("Arnhem", "Zutphen"), ("'s-Hertogenbosch", "Eindhoven"),
                 ("Eindhoven", "Venlo"), ("Utrecht", "'s-Hertogenbosch"), ("Nijmegen", "Tiel"), ("Tiel", "Utrecht")):
        v.lijn((p(a), p(b)), 3.2, (150, 48, 38))
    for n in punten:
        x, y = p(n)
        v.bol(x, y, 6 if n == "Nijmegen" else 4, INKT)
        v.tekst(x+9, y-6, n, "vet" if n == "Nijmegen" else "boek", 20 if n == "Nijmegen" else 15)
    v.vlak(0, 0, breed, 26, (40, 62, 82))
    v.midden(13, "HET NET", "strak", 19, PAPIER)
    v.bewaar(naam, 24)


def opschrift(naam, breed, tekst, van, tot):
    """Letters op de steenband boven de deuren van de noordwand, verdeeld tussen van en tot (HUA 152534).
    Zwart is letter, wit is band: de kleuren komen uit interieur.toml."""
    v = Vel(breed, 180, (255, 255, 255))
    f = v.letter("letter", 176)
    maten = [f.getlength(c)/v.s for c in tekst]
    ruim = (tot-van-sum(maten))/(len(tekst)-1)
    x = van
    for c, w in zip(tekst, maten):
        v.d.text((x*v.s, 90*v.s), c, (0, 0, 0), f, anchor="lm")
        x += w+ruim
    v.bewaar(naam, 16)


if __name__ == "__main__":
    dienstregeling("vertrek_1", 790, 985, "VERTREK DER TREINEN", LIJNEN[:2], 1)
    dienstregeling("vertrek_2", 770, 985, "VERTREK DER TREINEN", LIJNEN[2:], 5)
    dienstregeling("vertrek_breed", 1810, 985, "VERTREK DER TREINEN IN ALLE RICHTINGEN", LIJNEN, 9)
    dienstregeling("aansluiting", 1610, 1025, "AANSLUITINGEN TE ARNHEM EN 's-HERTOGENBOSCH", LIJNEN[:3], 14)
    dienstregeling("aankomst", 1700, 1025, "AANKOMST DER TREINEN", [(a, b[::-1]) for a, b in LIJNEN[1:]], 18, "UIT")
    dienstregeling("bord", 1500, 990, "DIENSTREGELING", LIJNEN, 21)
    waalbrug("waalbrug", 1480, 960)
    waalbrug("waalbrug_staand", 560, 1015)
    strand("strand", 630, 1050)
    bergen("bergen", 960, 675)
    bergen("bergen_staand", 550, 910)
    velden("velden", 560, 1015)
    schip("schip", 650, 950)
    heide("heide", 650, 950)
    heide("heide_breed", 780, 1000)
    drukwerk("dagretours", 1030, 1000, (
        (NS, "vet", 46, 26), (None, "", 3, 40), ("GOEDKOOPE", "smal", 150, 0), ("DAGRETOURS", "kop", 150, 34), ("op Zon- en feestdagen", "vet", 62, 34),
        (None, "", 3, 34), ("DERDE KLASSE", "smal", 110, 24), ("Vraagt de lijst van bestemmingen", "boek", 42, 8), ("aan het loket.", "boek", 42, 30)))
    drukwerk("bericht", 500, 620, (
        (NS, "vet", 24, 14), (None, "", 2, 16), ("BERICHT", "kop", 74, 16), ("Zomerdienst", "smal", 74, 10), ("ingaande 15 Mei 1938", "vet", 34, 18),
        (None, "", 2, 16), ("De gewijzigde vertrektijden", "boek", 26, 4), ("zijn in deze hal aangeplakt.", "boek", 26, 6)), (222, 206, 160))
    drukwerk("vel", 620, 990, (
        (NS, "vet", 30, 20), (None, "", 2, 24), ("GEVONDEN", "smal", 120, 0), ("VOORWERPEN", "smal", 120, 24), ("Inlichtingen bij den", "boek", 44, 4),
        ("Stationschef", "vet", 56, 60), (None, "", 2, 30), ("BAGAGE", "kop", 90, 20), ("wordt aangenomen tot een", "boek", 38, 4), ("kwartier voor vertrek.", "boek", 38, 10)))
    drukwerk("strook", 230, 640, (
        (NS, "vet", 20, 14), (None, "", 1.5, 14), ("TARIEVEN", "smal", 60, 14), ("Enkele reis en retour", "boek", 20, 4), ("tweede en derde klasse", "boek", 20, 40),
        ("ABONNEMENTEN", "smal", 40, 10), ("Vraagt inlichtingen", "boek", 20, 4), ("aan het loket", "boek", 20, 20)))
    drukwerk("briefje", 230, 340, (
        ("WIJZIGING", "kop", 34, 12), (None, "", 1.5, 12), ("De trein van 7.42", "boek", 20, 4), ("vertrekt op werkdagen", "boek", 20, 4), ("tien minuten later.", "boek", 20, 14)), (240, 234, 216))
    drukwerk("wijziging", 1210, 530, (
        (NS, "vet", 30, 12), (None, "", 2, 18), ("GEWIJZIGDE TREINENLOOP", "smal", 110, 12), ("op Zon- en feestdagen", "kop", 54, 22),
        ("De treinen, in de dienstregeling met een kruisje gemerkt, rijden dan niet.", "boek", 32, 10)), (214, 200, 164))
    kaart("kaart", 620, 515)
    opschrift("opschrift_post", 2330, "POST EN TELEGRAAF", 20, 1925)
    opschrift("opschrift_bagage", 2330, "BEWAARPLAATS REISGOED", 20, 2215)
    print(sum(p.stat().st_size for p in HIER.glob("*.png"))/1e3, "kB")
