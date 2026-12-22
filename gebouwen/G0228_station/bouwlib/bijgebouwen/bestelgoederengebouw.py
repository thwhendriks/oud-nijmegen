"""Bestelgoederengebouw aan de noordkant (D2), naar HUA 959-3213. Nu nog eenvoudige volumes."""
from .volume import volume


def bestelgoederengebouw(B, d):
    B.kies(d["naam"])
    for v in d["volumes"]:
        volume(B, v)
