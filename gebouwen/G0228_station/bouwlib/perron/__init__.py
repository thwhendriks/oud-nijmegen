"""De perronzijde: overkappingen, kolommen, perrons, sporen, tunnel en keermuren (hoofddeel C van de boom).

Elk onderdeel heeft een eigen bestand met een functie bouw(B, D), zodat er aan meer onderdelen tegelijk gewerkt kan
worden. Wat nog geen eigen taak heeft gehad, staat er als stub of als de oude vereenvoudigde vorm.
"""
from . import console, hoge_kap, keermuren, kolommen, lage_kap, lampen, lichtband, middenperron, perron, sporen, tunnel


def bouw(B, D):
    for deel in (hoge_kap, console, lampen, lichtband, lage_kap, kolommen, perron, sporen, tunnel, middenperron, keermuren):
        B.kies("perronzijde")
        deel.bouw(B, D)
    B.kies("perronzijde")
