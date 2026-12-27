"""Beeldhouwwerk uit klei: bollen en worsten die in elkaar overvloeien, daarna één gaas over het oppervlak.

Klei is een rooster met in elk punt de afstand tot het oppervlak (negatief is binnen). Het gaas legt in elke cel waar het
oppervlak doorheen gaat één hoekpunt ("surface nets"). Een stuk is gewoonlijk gespiegeld om a = 0: je kneedt dan alleen de helft
a >= 0. Met spiegel=False kneed je beide kanten, zodat links en rechts kunnen verschillen.
"""
import bpy
import numpy as np


class Klei:
    def __init__(self, laag, hoog, stap, spiegel=True):
        """laag en hoog zijn de hoeken (a, g, h) van het blok; a begint op 0 als het stuk gespiegeld wordt."""
        self.spiegel = spiegel
        self.o, self.stap = np.array(laag, float), stap
        self.n = [int(round((b - a) / stap)) + 1 for a, b in zip(laag, hoog)]
        self.f = np.full(self.n, 1.0)

    def _deel(self, laag, hoog):
        i0 = [max(0, int(np.floor((a - o) / self.stap))) for a, o in zip(laag, self.o)]
        i1 = [min(n, int(np.ceil((b - o) / self.stap)) + 1) for b, o, n in zip(hoog, self.o, self.n)]
        if any(a >= b for a, b in zip(i0, i1)):
            return None, None
        wijk = tuple(slice(a, b) for a, b in zip(i0, i1))
        assen = [o + self.stap * np.arange(a, b) for a, b, o in zip(i0, i1, self.o)]
        return wijk, np.stack(np.meshgrid(*assen, indexing="ij"), axis=-1)

    def _meng(self, wijk, d, k, weg):
        f = self.f[wijk]
        if weg:
            f, d = -f, d
        h = np.maximum(k - np.abs(f - d), 0) / k if k > 0 else 0
        r = np.minimum(f, d) - h * h * k / 4
        self.f[wijk] = -r if weg else r

    def bol(self, hart, straal, k=0.01, draai=0.0, weg=False):
        """Ellipsoïde; draai = graden om de as a, van g naar h."""
        c, r = np.array(hart, float), np.array(straal, float)
        m = max(r) + k + 2 * self.stap
        wijk, P = self._deel(c - m, c + m)
        if wijk is None:
            return
        P = P - c
        if draai:
            co, si = np.cos(np.radians(draai)), np.sin(np.radians(draai))
            P = np.stack([P[..., 0], P[..., 1] * co + P[..., 2] * si, P[..., 2] * co - P[..., 1] * si], axis=-1)
        k0 = np.linalg.norm(P / r, axis=-1)
        k1 = np.linalg.norm(P / (r * r), axis=-1)
        self._meng(wijk, np.where(k1 > 1e-9, k0 * (k0 - 1) / np.maximum(k1, 1e-9), -min(r)), k, weg)

    def worst(self, lijn, stralen, k=0.01, weg=False):
        """Worst door de punten van een lijn, met per punt een straal."""
        L = [np.array(p, float) for p in lijn]
        for p, q, r0, r1 in zip(L, L[1:], stralen, stralen[1:]):
            m = max(r0, r1) + k + 2 * self.stap
            wijk, P = self._deel(np.minimum(p, q) - m, np.maximum(p, q) + m)
            if wijk is None:
                continue
            u = q - p
            t = np.clip((P - p) @ u / max(u @ u, 1e-12), 0, 1)
            self._meng(wijk, np.linalg.norm(P - p - t[..., None] * u, axis=-1) - (r0 + (r1 - r0) * t), k, weg)

    def vorm(self, laag, hoog, afstand, k=0.01, weg=False):
        """Vrije vorm: afstand(P) geeft per punt de afstand tot het oppervlak, negatief is binnen."""
        wijk, P = self._deel(np.array(laag, float), np.array(hoog, float))
        if wijk is not None:
            self._meng(wijk, afstand(P), k, weg)

    def langs(self, lijn, normaal, vorm, ver, k=0.01, weg=False):
        """Vorm langs een kromme, zoals een blad of een band. normaal = per punt de richting waarin het blad naar je toe ligt.
        vorm(t, w, h) geeft de afstand tot het oppervlak: t = weg langs de lijn (m), w = opzij, h = van het blad af; ver = zo ver reikt hij."""
        L, N = np.array(lijn, float), np.array(normaal, float)
        wijk, P = self._deel(L.min(axis=0) - ver - k, L.max(axis=0) + ver + k)
        if wijk is None:
            return
        dichtst = np.full(P.shape[:-1], np.inf)
        t, w, h, over = (np.zeros(P.shape[:-1]) for _ in range(4))
        af, eerste, rand = 0.0, self.o + self.stap * np.array([q.start for q in wijk]), ver + k + 2 * self.stap
        for i, (p, q) in enumerate(zip(L, L[1:])):
            u = q - p
            lang = np.linalg.norm(u)
            if lang < 1e-9:
                continue
            u = u / lang
            # alleen het blokje rond dit stuk van de lijn: verderop komt de vorm toch niet
            van = np.maximum(np.floor((np.minimum(p, q) - rand - eerste) / self.stap), 0).astype(int)
            tot = np.maximum(np.ceil((np.maximum(p, q) + rand - eerste) / self.stap), 0).astype(int) + 1
            blok = tuple(slice(a, b) for a, b in zip(van, tot))
            Q = P[blok]
            s = (Q - p) @ u
            r = np.clip(s, 0, lang)
            D = Q - p - r[..., None] * u
            d2 = np.einsum("...i,...i", D, D)
            nu = d2 < dichtst[blok]
            if nu.any():
                n = N[i] + (r[nu] / lang)[:, None] * (N[i + 1] - N[i])
                n = n - (n @ u)[:, None] * u
                n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
                dichtst[blok][nu] = d2[nu]
                t[blok][nu], h[blok][nu], w[blok][nu] = af + r[nu], np.einsum("ij,ij->i", D[nu], n), np.einsum("ij,ij->i", D[nu], np.cross(u, n))
                over[blok][nu] = np.abs(s[nu] - r[nu]) if i in (0, len(L) - 2) else 0
            af += lang
        raak = np.isfinite(dichtst)
        d = np.ones(P.shape[:-1])
        d[raak] = vorm(t[raak], w[raak], h[raak])
        self._meng(wijk, np.where(over > 0, np.hypot(np.maximum(d, 0), over), d), k, weg)

    def vierkant(self):
        """Van een kwart (a en g vanaf 0, gespiegeld gekneed om de diagonaal) naar een stuk dat om vier hoeken gelijk is."""
        kwart = np.minimum(self.f, self.f.transpose(1, 0, 2))
        self.f = np.concatenate([kwart[:, :0:-1], kwart], axis=1)
        self.o[1] -= self.stap * (self.n[1] - 1)
        self.n[1] = self.f.shape[1]

    def ook_g(self, ander=None):
        """Spiegel ook om g = 0: van een kwart (a en g vanaf 0) naar een stuk met twee gelijke voorkanten en twee gelijke zijkanten.
        ander = een tweede kwart op hetzelfde rooster, voor een stuk waarvan de kant g < 0 anders is."""
        self.f = np.concatenate([(ander or self).f[:, :0:-1], self.f], axis=1)
        self.o[1] -= self.stap * (self.n[1] - 1)
        self.n[1] = self.f.shape[1]

    def voeg(self, ander, k=0.01):
        """Voeg een ander stuk klei met dezelfde stap toe; de roosters moeten op elkaar passen."""
        f, o = ander.heel()
        i0 = np.round((o - self.o) / self.stap).astype(int)
        i1 = i0 + f.shape
        a0, a1 = np.maximum(i0, 0), np.minimum(i1, self.n)
        eigen, stuk = tuple(slice(a, b) for a, b in zip(a0, a1)), tuple(slice(a - i, b - i) for a, b, i in zip(a0, a1, i0))
        self._meng(eigen, f[stuk], k, False)

    def heel(self):
        """Het rooster met de gespiegelde helft erbij, en de hoek waar het begint."""
        if not self.spiegel:
            return self.f, self.o
        return np.concatenate([self.f[:0:-1], self.f], axis=0), self.o - [self.stap * (self.n[0] - 1), 0, 0]

    def raak(self, begin, richting, ver):
        """Het punt waar een straal van buiten naar binnen het oppervlak raakt (begin = midden, richting = naar buiten)."""
        b, u = np.array(begin, float), np.array(richting, float)
        u /= np.linalg.norm(u)
        for s in np.arange(ver, 0, -self.stap / 2):
            p = b + s * u
            i = np.round((np.array([abs(p[0]) if self.spiegel else p[0], p[1], p[2]]) - self.o) / self.stap).astype(int)
            if np.all(i >= 0) and np.all(i < self.n) and self.f[tuple(i)] < 0:
                return p
        return None

    def strijk(self, sterk=0.5):
        """Eén keer glad strijken: haalt rafels weg waar twee vormen dichter dan één cel bij elkaar komen."""
        f = np.pad(self.f, 1, mode="edge")
        if self.spiegel:
            f[0] = f[2]
        buur = (f[:-2, 1:-1, 1:-1] + f[2:, 1:-1, 1:-1] + f[1:-1, :-2, 1:-1] + f[1:-1, 2:, 1:-1] + f[1:-1, 1:-1, :-2] + f[1:-1, 1:-1, 2:]) / 6
        self.f = (1 - sterk) * self.f + sterk * buur

    def dicht(self, n=0):
        """Maak het oppervlak eenduidig, zodat het gaas ver terug te brengen is: vul plekken waar twee stukken klei elkaar alleen met een
        rand raken. Met n worden ook gaatjes en kieren tot 2n cellen breed dichtgesmeerd, voor een lichte uitvoering."""
        for kies in (np.minimum, np.maximum):                 # eerst n cellen uitdijen, dan weer krimpen
            for _ in range(n):
                f = np.pad(self.f, 1, mode="edge")
                if self.spiegel:
                    f[0] = f[2]
                self.f = kies.reduce([self.f, f[:-2, 1:-1, 1:-1], f[2:, 1:-1, 1:-1], f[1:-1, :-2, 1:-1], f[1:-1, 2:, 1:-1], f[1:-1, 1:-1, :-2], f[1:-1, 1:-1, 2:]])
        for _ in range(n):
            self.strijk(0.6)
        for _ in range(20):
            gevuld = 0
            for as_ in range(3):
                f = np.moveaxis(self.f, as_, 2)               # f blijft een blik op self.f
                a, b, c, d = f[:-1, :-1], f[1:, :-1], f[1:, 1:], f[:-1, 1:]
                for (p, q), (r, s) in (((a, c), (b, d)), ((b, d), (a, c))):
                    scheef = (p < 0) & (q < 0) & (r >= 0) & (s >= 0)
                    r[scheef] = -0.02 * self.stap
                    gevuld += scheef.sum()
            if not gevuld:
                break

    def gaas(self, doel=None, gelijk=True):
        """(punten, vlakken) van de hele vorm, met de normalen naar buiten; doel = zoveel driehoeken mogen er overblijven. gelijk = links en
        rechts op dezelfde manier uitdunnen. Dat vouwt op vlakke stukken driehoeken om, zichtbaar als scheurtjes: bij een stuk met grote
        gladde vlakken kan het beter uit."""
        punten, vier = self._net()
        deel = doel / (2 * len(vier)) if doel else 1
        if deel >= 1:
            return punten.tolist(), vier.tolist()
        me = bpy.data.meshes.new("klei")
        me.from_pydata(punten.tolist(), [], vier.tolist())
        ob = bpy.data.objects.new("klei", me)
        bpy.context.scene.collection.objects.link(ob)
        mod = ob.modifiers.new("minder", "DECIMATE")
        mod.ratio, mod.use_symmetry, mod.symmetry_axis = deel, self.spiegel and gelijk, "X"
        klaar = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
        dun = klaar.to_mesh()
        uit = [tuple(q.co) for q in dun.vertices], [tuple(q.vertices) for q in dun.polygons]
        klaar.to_mesh_clear()
        bpy.data.objects.remove(ob)
        bpy.data.meshes.remove(me)
        return uit

    def _net(self):
        f, o = self.heel()
        binnen = f < 0
        hoeken = np.stack([binnen[i:f.shape[0] - 1 + i, j:f.shape[1] - 1 + j, k:f.shape[2] - 1 + k]
                           for i in (0, 1) for j in (0, 1) for k in (0, 1)])
        som = hoeken.sum(axis=0)
        cel = (som > 0) & (som < 8)
        nr = np.full(cel.shape, -1)
        nr[cel] = np.arange(cel.sum())
        c = np.argwhere(cel)
        plek, tel = np.zeros((len(c), 3)), np.zeros(len(c))
        for as_ in range(3):
            for p in (0, 1):
                for q in (0, 1):
                    d = np.zeros(3, int)
                    d[(as_ + 1) % 3], d[(as_ + 2) % 3] = p, q
                    e = d.copy()
                    e[as_] += 1
                    fa, fb = f[tuple((c + d).T)], f[tuple((c + e).T)]
                    snijdt = (fa < 0) != (fb < 0)
                    t = np.where(snijdt, fa / np.where(snijdt, fa - fb, 1), 0)
                    v = np.repeat(d[None].astype(float), len(c), 0)
                    v[:, as_] += t
                    plek += v * snijdt[:, None]
                    tel += snijdt
        punten = o + self.stap * (c + plek / tel[:, None])
        vier = []
        for as_ in range(3):
            b, e = (as_ + 1) % 3, (as_ + 2) % 3
            hoger = [slice(None)] * 3
            hoger[as_] = slice(1, None)
            lager = [slice(None)] * 3
            lager[as_] = slice(None, -1)
            fa, fb = binnen[tuple(lager)], binnen[tuple(hoger)]
            for uit, orde in ((fa & ~fb, 1), (~fa & fb, -1)):
                r = np.argwhere(uit)
                r = r[(r[:, b] > 0) & (r[:, e] > 0) & (r[:, b] < f.shape[b] - 1) & (r[:, e] < f.shape[e] - 1)]
                ring = []
                for db, de in ((1, 1), (0, 1), (0, 0), (1, 0))[::orde]:
                    s = r.copy()
                    s[:, b] -= db
                    s[:, e] -= de
                    ring.append(nr[tuple(s.T)])
                vier.append(np.stack(ring, axis=1))
        return punten, np.concatenate(vier)


class Elders:
    """Kneedt in een ander stuk klei op een andere plek: verplaatst (van -> naar), gedraaid om de as a en geschaald. Zo is een kop die
    voor het ene beeld is gemaakt ook in een ander beeld te gebruiken. graden > 0 laat hem voorover kijken; breed rekt hem opzij uit."""

    def __init__(self, klei, van, naar, graden=0.0, schaal=1.0, breed=1.0):
        self.klei, self.van, self.naar, self.graden, self.schaal = klei, np.array(van, float), np.array(naar, float), graden, schaal
        self.rek = np.array([schaal * breed, schaal, schaal])
        c, s = np.cos(np.radians(graden)), np.sin(np.radians(graden))
        self.R = np.array([[1, 0, 0], [0, c, -s], [0, s, c]])             # rijen = richting van a, g en h in het nieuwe stuk

    def punt(self, p):
        return self.naar + ((np.array(p, float) - self.van) * self.rek) @ self.R

    def terug(self, P):
        return self.van + (P - self.naar) @ self.R.T / self.rek

    def bol(self, hart, straal, k=0.01, draai=0.0, weg=False):
        self.klei.bol(self.punt(hart), np.array(straal, float) * self.rek, k * self.schaal, draai - self.graden, weg)

    def worst(self, lijn, stralen, k=0.01, weg=False):
        self.klei.worst([self.punt(p) for p in lijn], np.array(stralen, float) * self.schaal, k * self.schaal, weg)

    def vorm(self, laag, hoog, afstand, k=0.01, weg=False):
        hoeken = np.array([self.punt([(laag, hoog)[i][0], (laag, hoog)[j][1], (laag, hoog)[m][2]]) for i in (0, 1) for j in (0, 1) for m in (0, 1)])
        self.klei.vorm(hoeken.min(axis=0), hoeken.max(axis=0), lambda P: self.schaal * afstand(self.terug(P)), k * self.schaal, weg)

    def langs(self, lijn, normaal, vorm, ver, k=0.01, weg=False):
        s = self.schaal
        self.klei.langs([self.punt(p) for p in lijn], np.array(normaal, float) @ self.R, lambda t, w, h: s * vorm(t / s, w / s, h / s), ver * s, k * s, weg)
