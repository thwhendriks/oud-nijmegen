"""B1.7.6 Legblad: het doorlopende marmeren blad vóór de loketten.

Overstek en loop HUA 959-3210, profiel F65730 en F65729. Zeven platen, met een naad op elke penant. Bron en
betrouwbaarheid per maat staan in interieur.toml [maatverantwoording] en in het dossier B1.7.6_legblad.md.
"""
from math import cos, pi, sin

MARMER = "marmer_legblad"
ACHTER = -.008                              # tot achter de pui, zodat er geen kier is


def bouw(B, h):
    fijn = B.detail != 1
    voeg = h.g["blad_naad_m"]/2
    for links, rechts in zip(h.grenzen, h.grenzen[1:]):
        a = links if links == -h.eind else links+voeg
        b = rechts if rechts == h.eind else rechts-voeg
        plaat(B, h, [(u, neus(h, u)) for u in plekken(h, a, b, fijn)], fijn)


def plekken(h, a, b, fijn):
    """Punten langs het front: dicht op elkaar in de bocht en op de ronde hoek aan het eind."""
    n, m = (36, 6) if fijn else (9, 3)
    r = h.g["blad_hoek_m"]
    us = [s*(h.st.half+h.bocht*j/n) for s in (-1, 1) for j in range(n)]
    us += [s*(h.eind-krimp(h)*r*(1-sin(pi/2*j/m))) for s in (-1, 1) for j in range(m)]
    rand = h.eind-krimp(h)*r
    us = {round(u, 6) for u in us if a+.004 < u < b-.004 and (abs(u) >= rand-1e-6 or abs(u) < rand-.03)}
    return [a]+sorted(us)+[b]


def krimp(h):
    """In de bocht is de buitenrand langer dan het hart van de pui."""
    return h.st.r/(h.st.r+h.uit)


def neus(h, u):
    """Afstand van de voorkant tot de pui: overal het overstek, aan de uiteinden een ronde hoek."""
    r = h.g["blad_hoek_m"]
    over = (abs(u)-(h.eind-krimp(h)*r))/krimp(h)
    return h.uit if over <= 0 else h.uit-r+(max(0, r*r-over*over))**.5


def doorsnede(h, voor, fijn):
    """[(d, z), ...] van onderaan voor omhoog en achterlangs terug. De voorkant is bol, boven ronder dan onder."""
    dik, bol = h.g["blad_dik_m"], h.g["blad_bol_m"]
    n = 7 if fijn else 3
    rug = [(voor-bol+bol*cos(t), h.blad-dik/2+dik/2*sin(t)) for t in (pi*(j/n-.5) for j in range(n+1))]
    return rug+[(ACHTER, h.blad), (ACHTER, h.blad-dik)]


def plaat(B, h, us, fijn):
    st = h.st
    ringen = [[st.p(u, z, d) for d, z in doorsnede(h, voor, fijn)] for u, voor in us]
    for p, q in zip(ringen, ringen[1:]):
        for i in range(len(p)):
            j = (i+1) % len(p)
            B.vlak(MARMER, [p[i], q[i], q[j], p[j]])
    B.vlak(MARMER, ringen[0])
    B.vlak(MARMER, ringen[-1][::-1])
