"""Het plaatskaartenbureau in de vestibule (B1.7), met één bestand per onderdeel van de boom.

De vaste maten en de vorm van het front staan in hoofdvorm.py. Elk ander bestand heeft een
functie bouw(B, h) en gebruikt alleen die gedeelde maten, zodat taken naast elkaar kunnen lopen.
Dossiers: boom/B_binnen/B1_vestibule/B1.7_plaatskaartenbureau/.
"""
from . import hoofdvorm, kast, loketopeningen, mededelingen, legblad, wachtrijhekken, kap, kuif, werkbank


def bouw(B, p):
    B.kies("loketten")
    h = hoofdvorm.Hoofdvorm(p)
    for deel in (kast, loketopeningen, mededelingen, legblad, wachtrijhekken, kap, kuif, werkbank):
        deel.bouw(B, h)


def snijwerk(binnen, p, klei=False):
    """Losse stukken die zich herhalen: één gaas per soort, de rest zijn instanties."""
    h = hoofdvorm.Hoofdvorm(p)
    for deel in (wachtrijhekken, kuif):
        deel.snijwerk(binnen, h, h.g["betrouwbaarheid"], klei)
