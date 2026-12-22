"""B1.7.6 Legblad: het doorlopende marmeren blad vóór de loketten."""


def bouw(B, h):
    h.band(B, "marmer", -h.eind, h.eind, h.blad-.073, h.blad, -.126, h.uit)
