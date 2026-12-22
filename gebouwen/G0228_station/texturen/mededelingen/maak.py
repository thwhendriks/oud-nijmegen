"""Maakt de papieren voor het plaatskaartenbureau (B1.7.8): eigen teksten in de stijl van de jaren dertig.

De maten zijn millimeters, met twee pixels per millimeter. Wit is papier, zwart is inkt; de kleuren komen uit interieur.toml.
Gebruik: python3 maak.py (vraagt Pillow en de lettertypen van macOS). De teksten zijn een aanname:
geen enkele is overgenomen van een bestaande affiche. Bron van de maten: dossier B1.7.8_mededelingen.md.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

HIER, NS = Path(__file__).parent, "NEDERLANDSCHE SPOORWEGEN"
FIJN = 2                                    # pixels per millimeter
LETTER = {"boek": ("Baskerville.ttc", 0), "vet": ("Baskerville.ttc", 1), "kop": ("SuperClarendon.ttc", 5),
          "smal": ("DIN Condensed Bold.ttf", 0)}
STATIONS = """Alkmaar Almelo Amersfoort Amsterdam Apeldoorn Arnhem Assen Bergen-op-Zoom Beugen Boxmeer Boxtel Breda Cuijk
Delft Deventer Doetinchem Dordrecht Eindhoven Elst Enschede Geldermalsen Gennep Gouda 's-Gravenhage Groningen
Haarlem Heerlen Helmond Hengelo 's-Hertogenbosch Hilversum Leeuwarden Leiden Maastricht Middelburg Oss
Ravenstein Roermond Roosendaal Rotterdam Sittard Tiel Tilburg Utrecht Venlo Venray Vlissingen Wageningen Wijchen
Winterswijk Zevenaar Zutphen Zwolle""".split()


def letter(soort, maat):
    naam, nr = LETTER[soort]
    for map_ in ("/System/Library/Fonts/Supplemental/", "/System/Library/Fonts/"):
        if Path(map_+naam).exists():
            return ImageFont.truetype(map_+naam, maat*FIJN, index=nr)
    raise SystemExit(f"Lettertype {naam} ontbreekt")


def breedte(f, tekst):
    return f.getlength(tekst)/FIJN


class Blad:
    """Papier waarop de regels van boven naar beneden komen. Alle maten zijn in millimeters."""
    def __init__(self, breed, hoog, marge):
        self.im = Image.new("L", (breed*FIJN, hoog*FIJN), 255)
        self.d, self.b, self.h, self.m, self.y = ImageDraw.Draw(self.im), breed, hoog, marge, marge

    def tekst(self, x, y, tekst, f):
        self.d.text((x*FIJN, y*FIJN), tekst, 0, f)

    def regel(self, tekst, soort, maat, na=0):
        """Gecentreerde regel, kleiner gezet als hij niet tussen de marges past."""
        while breedte(letter(soort, maat), tekst) > self.b-2*self.m:
            maat -= .5
        f = letter(soort, maat)
        l, t, r, o = (q/FIJN for q in f.getbbox(tekst))
        self.tekst((self.b-r-l)/2, self.y-t, tekst, f)
        self.y += o-t+na

    def alinea(self, tekst, soort, maat, na=0, midden=False):
        f, regels, ruim = letter(soort, maat), [""], self.b-2*self.m
        for woord in tekst.split():
            if regels[-1] and breedte(f, regels[-1]+" "+woord) > ruim:
                regels.append("")
            regels[-1] = (regels[-1]+" "+woord).strip()
        for r in regels:
            self.tekst((self.b-breedte(f, r))/2 if midden else self.m, self.y, r, f)
            self.y += maat*1.26
        self.y += na

    def lijn(self, breed=None, dik=2, na=0):
        w = (breed or self.b-2*self.m)/2
        self.vlak(self.b/2-w, self.y, self.b/2+w, self.y+dik)
        self.y += dik+na

    def vlak(self, x0, y0, x1, y1):
        self.d.rectangle([round(q*FIJN) for q in (x0, y0)]+[round(q*FIJN)-1 for q in (x1, y1)], 0)

    def kolommen(self, woorden, aantal, soort, maat):
        """Lijst in kolommen met een lijntje ertussen."""
        f, rijen, w = letter(soort, maat), -(-len(woorden)//aantal), (self.b-2*self.m)/aantal
        for i, woord in enumerate(woorden):
            self.tekst(self.m+w*(i//rijen)+.3*maat, self.y+maat*1.26*(i % rijen), woord, f)
        onder = self.y+maat*1.26*rijen+2
        for k in range(aantal+1):
            x = min(self.m+w*k, self.b-self.m-.5)
            self.vlak(x, self.y-1, x+.5, onder)
        self.y = onder

    def bewaar(self, naam):
        assert self.y <= self.h, f"{naam}: tekst loopt van het blad ({self.y:.0f} > {self.h})"
        self.im.quantize(16).save(HIER / f"{naam}.png", optimize=True)


def bord(naam, kop, regels, slot=()):
    """Bord aan een penant: 0,46 bij 0,585 m."""
    b = Blad(460, 585, 26)
    b.regel(NS, "vet", 24, 12)
    b.lijn(na=26)
    b.regel(kop, "kop", 60, 26)
    for tekst in regels:
        b.alinea(tekst, "boek", 23, 14, True)
    b.kolommen(slot, 2, "boek", 18) if slot else None
    b.bewaar(naam)


def briefje(naam, breed, hoog, kop, tekst, soort="smal"):
    b = Blad(breed, hoog, 11)
    b.y = round(hoog*.09)
    b.regel(NS, "vet", 12, 6)
    b.lijn(dik=1, na=14)
    b.regel(kop, soort, 38, 14)
    b.alinea(tekst, "boek", 15, 0, True)
    b.bewaar(naam)


def affiche():
    """Twee vellen onder elkaar, samen 0,61 bij 0,81 m, met dezelfde kop als op F65730."""
    b = Blad(610, 441, 24)
    b.y = 52
    b.regel(NS, "vet", 32, 16)
    b.lijn(120, na=22)
    b.regel("Bericht aan het publiek.", "smal", 78, 24)
    b.lijn(60, na=16)
    b.alinea("Met ingang van Zondag 15 Mei 1938 treedt de nieuwe zomerdienst in werking. Op verscheidene lijnen "
             "worden de vertrektijden der treinen gewijzigd.", "boek", 21, 14)
    b.regel("ZOMERDIENST 1938", "kop", 50, 14)
    b.alinea("Reizigers wordt aangeraden de nieuwe dienstregeling tevoren te raadplegen.", "boek", 21)
    b.bewaar("affiche_boven")
    b = Blad(610, 367, 24)
    b.regel("Aan de loketten verkrijgbaar:", "vet", 24, 16)
    b.regel("WEEKEND-RETOURS", "kop", 46, 14)
    b.regel("AVOND-RETOURS", "kop", 46, 20)
    b.lijn(120, na=16)
    b.alinea("Inlichtingen over prijzen en geldigheid worden aan het loket gaarne verstrekt.", "boek", 21, 20, True)
    b.regel("Utrecht, Mei 1938.", "boek", 20, 14)
    b.regel("DE DIRECTIE.", "smal", 40)
    b.bewaar("affiche_onder")


def stationslijst():
    b = Blad(205, 298, 9)
    b.regel(NS, "vet", 12, 5)
    b.regel("PLAATSKAARTEN", "smal", 30, 5)
    b.alinea("Van hier zijn rechtstreeksche kaarten verkrijgbaar naar:", "boek", 9, 3)
    b.kolommen(STATIONS, 3, "boek", 8.4)
    b.bewaar("stations")


def bagage():
    b = Blad(211, 332, 10)
    b.regel(NS, "vet", 12, 6)
    b.regel("BAGAGE", "smal", 44, 8)
    for nr, tekst in enumerate((
            "Bagage wordt aangenomen aan het bagagebureau, uiterlijk een kwartier vóór het vertrek van den trein.",
            "Ieder stuk moet voorzien zijn van naam en bestemming van den reiziger.",
            "Handbagage mag in het rijtuig worden medegenomen, voor zoover zij de medereizigers niet hindert.",
            "Rijwielen worden vervoerd op vertoon van een afzonderlijk bewijs.",
            "Gevonden voorwerpen gelieve men af te geven bij den stationschef."), 1):
        b.alinea(f"{nr}. {tekst}", "boek", 13, 3)
    b.bewaar("bagage")


if __name__ == "__main__":
    bord("bord_1", "BERICHT", ["Reizigers worden verzocht het verschuldigde bedrag zooveel mogelijk afgepast gereed te houden."])
    bord("bord_2", "VERKRIJGBAAR", ["Enkele reizen", "Retours", "Avond-retours", "Weekend-retours", "Abonnementen", "Perronkaartjes"])
    bord("bord_3", "DIENSTREGELING", ["De vertrekstaten der treinen hangen in de vestibule en op het perron."])
    bord("bord_4", "WISSELGELD", ["Men gelieve plaatskaart en wisselgeld aan het loket na te zien.",
                                  "Latere aanspraken kunnen niet worden erkend."])
    bord("bord_5", "KINDEREN", ["beneden vier jaar reizen vrij, mits zij geen afzonderlijke plaats innemen.",
                                "Van vier tot tien jaar halve prijs.", "Halve kaarten o.a. naar:"],
         ["Arnhem", "Boxmeer", "Cuijk", "Elst", "Gennep", "'s-Hertogenbosch", "Oss", "Ravenstein", "Venlo", "Wijchen"])
    affiche()
    briefje("beurt", 295, 211, "OP UW BEURT WACHTEN", "Men wordt verzocht zich tusschen de hekken in de rij op te stellen.")
    briefje("abonnementen", 167, 248, "ABONNEMENTEN", "Aanvragen voor nieuwe abonnementen worden aan dit loket aangenomen.")
    briefje("buitenland", 165, 255, "BUITENLAND", "Rechtstreeksche plaatskaarten naar Kleef, Krefeld en Keulen.")
    briefje("avond", 180, 245, "AVOND-RETOURS", "Aan dit loket verkrijgbaar.")
    briefje("weekend", 180, 245, "WEEKEND-RETOURS", "Aan dit loket verkrijgbaar.")
    briefje("rijwielen", 180, 245, "RIJWIELEN", "Vervoerbewijzen voor rijwielen aan het bagagebureau.")
    briefje("honden", 180, 245, "HONDEN", "Kaarten voor honden aan dit loket.")
    stationslijst()
    bagage()
    print(sum(p.stat().st_size for p in HIER.glob("*.png"))/1e3, "kB")
