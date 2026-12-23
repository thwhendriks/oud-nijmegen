"""Ligging van de perronzijde: het peil van de tekeningen, de assen van de kap en de plaats van de spanten.

Alles aan de perronkant rekent in tekeningmaten: s dwars op het perron, z boven peil (0 = bovenkant spoorstaaf) en
x langs het perron. Deze klasse zet dat om naar het model.
"""
from .staal import Kader


class Ligging:
    def __init__(self, D):
        self.p = p = D["perronzijde"]
        self.kappen = {k["naam"]: k for k in p["kappen"]}
        self.kap = kap = self.kappen["hoofdperron"]
        self.peil = p["peil_z_m"]
        self.y_gevel = p["y_gevel_m"]
        self.y_oost = self.y_gevel + kap["as_oost_uit_gevel_m"]                 # hart van de voet aan de gevel
        self.y_as = self.y_oost + kap["spant"]["halve_overspanning_m"]          # hart van de hal
        self.y_rij1 = self.y_as + kap["spant"]["halve_overspanning_m"]          # hart van kolomrij 1
        self.x0, self.x1 = kap["x_m"]                                           # gevels van de twee bijgebouwen
        self.spanten = kap["spant_x_m"]

    def z(self, h):
        """Modelhoogte van een maat boven peil."""
        return self.peil + h

    def kaders(self, B):
        """Per voet van het spant: a = s (naar het midden van de hal), b = hoogte boven peil, c = x."""
        return {"west": Kader(B, (0, self.y_rij1, self.peil), (0, -1, 0), (0, 0, 1), (1, 0, 0)),
                "oost": Kader(B, (0, self.y_oost, self.peil), (0, 1, 0), (0, 0, 1), (1, 0, 0))}
