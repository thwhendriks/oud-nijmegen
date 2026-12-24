"""Omgeving van het station, met maten uit [omgeving] in gebouw.toml."""
from .plein import bouw_plein
from .plantsoenen import bouw_plantsoenen
from .noordeiland import bouw_noordeiland
from .tram import bouw_tram
from .tramhuisje import bouw_tramhuisje
from .straatmeubilair import bouw_straatmeubilair
from .straten import bouw_straten
from .bestrating import leg_bestrating
from .glooiing import glooi
from .talud import Talud


def bouw_omgeving(B, G):
    _bouw_delen(B, G)
    leg_bestrating(B, G["omgeving"])       # als laatste: snijdt alle keien en tegels in vakken
    glooi(B, G["omgeving"])                # en laat het plein bij de noordelijke poort aflopen


def _bouw_delen(B, G):
    o = G["omgeving"]
    bouw_plein(B, G)
    bouw_straten(B, o)
    talud = Talud(G)
    talud.bouw(B)
    bouw_noordeiland(B, o)
    if B.detail == 0:
        return
    B.kies("stoffering")
    talud.hek(B)
    if getattr(B, "web", False):
        talud.webwand(B, G["web"]["plein_grens_m"])
    bouw_tramhuisje(B, o)
    bouw_straatmeubilair(B, o)
    bouw_tram(B, o)
    bouw_plantsoenen(B, o, talud)
