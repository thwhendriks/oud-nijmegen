"""Reliëf dat uit één dicht blok wordt gehakt, zoals het bladwerk en de leeuw op de sluitstenen in de hal.

Begin met dichte platen met een getekende omtrek, snijd daar scherpe vouwen in, en boor alleen een gat waar het op de foto donker is. Zo blijft
blad of haar één massa, en worden het geen losse ranken op een kale bodem. Hoogte 0 is het voorvlak van de steen; alle maten in meters.
"""
import math

import numpy as np

from . import snijwerk as sn
from .relief import Relief


def deel(t, rij):
    """Waarde op deel t (0..1) van een lijn, uit een rij waarden die gelijk over de lijn verdeeld zijn."""
    rij = np.atleast_1d(rij)
    return np.interp(t, np.linspace(0, 1, len(rij)), rij)


def beide(omtrek):
    """Omtrek die op de middellijn (x = 0) begint en eindigt, aangevuld met zijn spiegelbeeld."""
    return list(omtrek) + [(-x, y) for x, y in reversed(omtrek[1:-1])]


class Blok(Relief):
    def __init__(self, laag, hoog, stap, bodem):
        """laag, hoog = hoeken van het vlak; bodem = zo diep (negatief) reiken de boorgaten."""
        super().__init__(laag, hoog, stap)
        self.bodem = bodem
        self.h[:] = bodem

    def binnen(self, omtrek, n=4):
        """Hoe ver elk punt binnen een vloeiende omtrek ligt (buiten: negatief)."""
        lijn = sn.kromme([(*p, 0) for p in list(omtrek) + [omtrek[0]]], n)[0][:-1, :2]
        return -sn.veelhoek(self.X, self.Y, [tuple(p) for p in lijn])

    def ovaal(self, hart, maat, draai=0.0):
        """Afstand tot hart, gedeeld door de halve maten; daarna de plaats binnen het ovaal (x, y)."""
        c, s = math.cos(math.radians(draai)), math.sin(math.radians(draai))
        x, y = ((self.X - hart[0]) * c + (self.Y - hart[1]) * s) / maat[0], ((self.Y - hart[1]) * c - (self.X - hart[0]) * s) / maat[1]
        return np.hypot(x, y), x, y

    def plaat(self, omtrek, hoog, rond=0.010, bol=0.0, ver=0.030):
        """Dicht stuk steen binnen een omtrek, met een ronde kant; bol = zoveel hoger, ver van de rand."""
        d = self.binnen(omtrek)
        h = hoog + bol * (1 - (1 - np.clip(d / ver, 0, 1)) ** 2) - rond * (1 - np.sqrt(1 - (1 - np.clip(d / rond, 0, 1)) ** 2))
        self.h = np.maximum(self.h, np.where(d > 0, h, self.bodem))

    def boor(self, omtrek, tot=None, flank=0.003):
        """Haalt de steen weg binnen een omtrek, met een steile wand."""
        d, tot = self.binnen(omtrek), self.bodem if tot is None else tot
        self.h = np.minimum(self.h, np.where(d > -flank, tot + (self.h - tot) * np.clip((flank - d) / (2 * flank), 0, 1), self.h))

    def boorgat(self, hart, maat, tot=None, flank=0.002):
        """Ovaal boorgat."""
        self.boor([(hart[0] + maat[0] * math.cos(q), hart[1] + maat[1] * math.sin(q)) for q in np.linspace(0, 2 * math.pi, 9)[:-1]], tot, flank)

    def vouw(self, lijn, breed, diep):
        """Scherpe snede tussen twee lobben."""
        q, t, _ = self._bij(lijn, breed)
        self.h -= deel(t, diep) * np.clip(1 - q, 0, 1) ** 1.2

    def rug(self, lijn, breed, hoog):
        """Zachte verhoging langs een lijn; een negatieve hoogte geeft een holte."""
        self.groef(lijn, breed, [-v for v in np.atleast_1d(hoog)] * (2 if np.size(hoog) == 1 else 1))

    def band(self, lijn, breed, hoog, hol=0.0, naad=0.0, ver=1.45, aan=0):
        """Dikke band over het blad heen: bolle kanten, een ondiepe holte over het midden, en ernaast een snede in wat eronder ligt.
        aan = 1 of -1: alleen aan die kant een snede."""
        q, t, kant = self._bij(lijn, breed)
        self.h -= deel(t, naad) * np.clip((ver - q) / (ver - 1.0), 0, 1) * (1.0 if not aan else np.where(kant * aan > 0, 1.0, 0.0))
        lijf = deel(t, hoog) - 0.010 * (1 - np.clip(1 - np.clip(q, 0, 1) ** 4, 0, 1) ** 0.25) - deel(t, hol) * np.exp(-(q / 0.55) ** 2)
        self.h = np.maximum(self.h, np.where(q < 1, lijf, self.bodem))

    def knop(self, hart, maat, hoog, dik=0.016, draai=0.0, hol=0.0, kom=(0.0, 0.0), wijd=0.65):
        """Bolle knop met een ovale omtrek; hol = een kom erin (kom = hoe ver uit het midden), zodat er een rand omheen staat."""
        q, x, y = self.ovaal(hart, maat, draai)
        lijf = hoog - dik * (1 - np.sqrt(np.clip(1 - np.clip(q, 0, 1) ** 2.2, 0, 1))) - hol * np.clip(1 - (np.hypot(x - kom[0], y - kom[1]) / wijd) ** 2, 0, 1)
        self.h = np.maximum(self.h, np.where(q < 1, lijf, self.bodem))

    def berg(self, hart, maat, top, draai=0.0, k=0.010, rond=2.2, voet=None):
        """Bolle massa die vloeiend overloopt in wat er al staat, zoals een wang of een voorhoofd. voet = de hoogte waar hij begint: zonder voet
        komt hij steil uit de bodem omhoog, met een voet vlak onder het oppervlak wordt het een flauwe bult."""
        self._bult(self.ovaal(hart, maat, draai)[0], top, k, rond, voet)

    def wal(self, lijn, breed, hoog, k=0.010, rond=2.2, voet=None):
        """Hetzelfde langs een lijn: een neusrug, een kaak."""
        q, t, _ = self._bij(lijn, breed)
        self._bult(q, deel(t, hoog), k, rond, voet)

    def _bult(self, q, top, k, rond, voet):
        voet = self.bodem if voet is None else voet
        self.vloei(np.where(q < 1, voet + (top - voet) * np.clip(1 - np.clip(q, 0, 1) ** rond, 0, 1) ** (1 / rond), self.bodem), k)

    def vloei(self, h, k):
        a, b = self.h, h
        self.h = np.maximum(a, b) + np.maximum(k - np.abs(a - b), 0) ** 2 / (4 * k) * (np.minimum(a, b) > self.bodem)

    def lok(self, lijn, breed, hoog, strengen=3, groef=0.004, naad=0.010, dik=0.014, ver=1.35):
        """Haarlok: rond van doorsnee, met groeven zodat hij uit strengen bestaat, en ernaast een snede in wat eronder ligt."""
        q, t, kant = self._bij(lijn, breed)
        self.h -= naad * np.clip((ver - q) / (ver - 1.0), 0, 1)
        x = q * kant
        lijf = deel(t, hoog) - dik * (1 - np.sqrt(np.clip(1 - np.clip(q, 0, 1) ** 2.4, 0, 1)))
        for m in np.linspace(-1, 1, strengen + 1)[1:-1]:
            lijf = lijf - groef * np.exp(-((x - m) * strengen / 0.62) ** 2) * np.clip(t * 8, 0, 1)
        self.h = np.maximum(self.h, np.where(q < 1, lijf, self.bodem))

    def zak(self, begin, eind, diep):
        """Laat wat er al staat van begin naar eind geleidelijk weglopen, tot diep lager: blad dat in de schaduw verdwijnt."""
        dx, dy = eind[0] - begin[0], eind[1] - begin[1]
        t = np.clip(((self.X - begin[0]) * dx + (self.Y - begin[1]) * dy) / (dx * dx + dy * dy), 0, 1)
        self.h = np.maximum(self.h - diep * t * t * (3 - 2 * t), self.bodem)

    def klaar(self, zacht):
        self.h = np.maximum(self.h, self.bodem)
        self.zacht(zacht)
        return self
