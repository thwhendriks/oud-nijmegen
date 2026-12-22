"""B1.7.2 Kap: het gebogen, geribde dak van het plaatskaartenbureau."""
from math import cos, sin, sqrt, pi
from ..interieur_detail import buis


def ribben(h):
    """De plaats van de ribben langs de x-as. De kuif staat op dezelfde punten."""
    return [h.links+(h.rechts-h.links)*k/(h.n*3) for k in range(h.n*3+1)]


def bouw(B, h):
    st, a = h.st, h.achter

    def kap(x, t, dh=0):
        dx = max(0, abs(x-st.x)-st.half)
        voor = h.y+st.r-sqrt(max(0, st.r**2-dx**2))
        return (x, (a+voor)/2+(a-voor)*cos(t)/2, h.lijst+.128+h.g["kap_m"]*sin(t)+dh)

    xs = ribben(h)
    for x0, x1 in zip(xs, xs[1:]):
        for j in range(28):
            t, t1 = j*pi/28, (j+1)*pi/28
            B.vlak("kap", [kap(x0, t), kap(x0, t1), kap(x1, t1), kap(x1, t)])
    for x in xs:
        buis(B, "lijst", [kap(x, k*pi/28, .015) for k in range(29)], .027, 8)
    for x in (h.links, h.rechts):
        B.vlak("kap", [kap(x, k*pi/28) for k in range(29)])
