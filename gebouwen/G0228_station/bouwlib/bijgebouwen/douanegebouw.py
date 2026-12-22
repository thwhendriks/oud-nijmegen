"""Douanegebouw aan de zuidkant (D1), naar HUA 959-3214. Nu nog eenvoudige volumes."""
from .volume import volume


def douanegebouw(B, d):
    B.kies(d["naam"])
    for v in d["volumes"]:
        volume(B, v)
