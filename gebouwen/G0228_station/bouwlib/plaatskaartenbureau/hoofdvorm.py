"""B1.7.1 Hoofdvorm: de plattegrond en de vaste maten waar alle onderdelen aan hangen.

Bron: HUA 959-3210, hoogten uit F65730. De maten zelf staan in interieur.toml [loketten].
Het front buigt op de hoek een kwartslag en sluit aan op een dwarsschot naast de achterste vrije zuil.
De zijschotten staan op de zuilas, tussen die zuil en de respond aan de perronwand.
"""
from math import cos, sin, pi, radians
from mathutils import Vector


class Front:
    """Afstand langs de pui als lokale u. Het blad en de panelen delen de bocht."""
    def __init__(self, x, y, recht, straal):
        self.x, self.y, self.half, self.r = x, y, recht/2, straal

    def p(self, u, z, d=0):
        s = 1 if u >= 0 else -1
        bocht = max(0, abs(u)-self.half)
        a = min(pi/2, bocht/self.r)
        x = self.x+s*(min(self.half, abs(u))+(self.r+d)*sin(a))
        y = self.y+self.r-(self.r+d)*cos(a)+bocht-self.r*a
        return Vector((x, y, z))


class Hoofdvorm:
    """Gedeelde maten. Hoogten zijn absoluut, u loopt langs het front met 0 op de as van de hal."""
    def __init__(self, p):
        g = self.g = p.data["loketten"]
        self.z, self.y, self.achter = p.z, p.front, p.achter-.025
        self.blad, self.lijst = p.z+g["blad_m"], p.z+g["lijst_m"]
        self.st = st = Front(sum(p.assen)/2, p.front, g["recht_m"], g["hoekstraal_m"])
        self.n = n = g["vakken"]
        self.stap = g["stap_m"]
        self.uit = g["overstek_m"]
        self.bocht = st.r*pi/2
        self.eind = st.half+self.bocht
        self.links, self.rechts = st.x-st.half-st.r, st.x+st.half+st.r
        # Zijschot: van de rand van de zuil tot de rand van de respond, op de as van de zuilen.
        self.assen, self.zuil, self.straal = p.assen, p.na, p.straal
        self.zij = (p.na+p.straal, p.rijen[-1]-p.straal)
        self.hoek = st.half+st.r*radians(g["hoekloket_graden"])
        self.grenzen = [-self.eind]+[st.half*(2*k/(n-2)-1) for k in range(n-1)]+[self.eind]

    def vakken(self):
        """Per loket de linker- en rechtergrens en het hart van de opening."""
        for k, (links, rechts) in enumerate(zip(self.grenzen, self.grenzen[1:])):
            yield links, rechts, (-self.hoek if k == 0 else self.hoek if k == self.n-1
                                  else (k-self.n//2)*self.stap)

    def band(self, B, mat, links, rechts, laag, hoog, d0, d1):
        """Doorlopend profiel langs het front. Ook de onderzijde en het overstek volgen de ronding."""
        aantal = max(1, round((rechts-links)/.106))
        for j in range(aantal):
            u = links+(rechts-links)*j/aantal
            v = links+(rechts-links)*(j+1)/aantal
            B.sdoos(self.st, mat, u, v, laag, hoog, d0, d1, True)
