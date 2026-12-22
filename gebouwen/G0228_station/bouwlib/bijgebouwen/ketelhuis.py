"""Machine- en ketelgebouw (D3.1), naar HUA 959-3215. Nu nog eenvoudige volumes."""
from .volume import volume


def ketelhuis(B, d):
    B.kies(d["naam"])
    for v in d["volumes"]:
        volume(B, v)
