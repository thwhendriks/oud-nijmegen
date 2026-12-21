"""Omgeving van het station, met maten uit [omgeving] in gebouw.toml."""
from .plein import bouw_plein
from .plantsoenen import bouw_plantsoenen
from .noordeiland import bouw_noordeiland
from .tram import bouw_tram
from .tramhuisje import bouw_tramhuisje
from .straatmeubilair import bouw_straatmeubilair
from .straten import bouw_straten


def bouw_omgeving(B, G):
    o = G["omgeving"]
    bouw_plein(B, o)
    bouw_straten(B, o)
    bouw_noordeiland(B, o)
    if B.detail == 0:
        return
    B.kies("stoffering")
    bouw_tramhuisje(B, o)
    bouw_straatmeubilair(B, o)
    bouw_tram(B, o)
    bouw_plantsoenen(B, o)
