"""Hakwerk als hoogtekaart: lobben die elkaar raken, met een diepe snede ertussen.

Wie steen hakt begint met een dichte massa en haalt weg wat er niet hoort. Losse vormen op een ondergrond zetten geeft dunne
blaadjes met gaten ertussen; deze kaart geeft één gesloten huid. Klei.vorm legt hem op de massa: afstand = (vlak van de massa -
hoogte op de kaart). Alleen wat echt ondersneden is (een omkrullende bladpunt, een voluut) komt er als losse klei bij. De kaart
komt uit lijnen en maten in de tekst, nooit uit een foto.
"""
import numpy as np

from . import snijwerk as sn


class Relief:
    """Vlak van laag tot hoog (x, y) met in elk punt een hoogte boven de grond."""

    def __init__(self, laag, hoog, stap=0.0005):
        self.laag, self.stap = np.array(laag, float), stap
        self.x, self.y = (np.arange(a, b + stap, stap) for a, b in zip(laag, hoog))
        self.X, self.Y = np.meshgrid(self.x, self.y, indexing="ij")
        self.h = np.zeros(self.X.shape)

    def _bij(self, lijn, breedte, n=5):
        """Per punt: de afstand tot de lijn gedeeld door de halve breedte daar, op welk deel van de lijn (0..1), en aan welke kant."""
        L = sn.kromme(lijn, n)[0][:, :2]
        s = np.linspace(0, 1, len(L))
        b = np.interp(s, np.linspace(0, 1, len(breedte)), breedte)
        q, t, kant = np.full(self.X.shape, np.inf), np.zeros(self.X.shape), np.zeros(self.X.shape)
        for p, r, b0, b1, s0, s1 in zip(L, L[1:], b, b[1:], s, s[1:]):
            u, X, Y = r - p, self.X - p[0], self.Y - p[1]
            f = np.clip((X * u[0] + Y * u[1]) / max(u @ u, 1e-12), 0, 1)
            d = np.hypot(X - f * u[0], Y - f * u[1]) / (b0 + (b1 - b0) * f)
            nu = d < q
            q[nu], t[nu], kant[nu] = d[nu], (s0 + (s1 - s0) * f)[nu], np.sign(u[0] * Y - u[1] * X)[nu]
        return q, t, kant

    def blad(self, lobben, spiegels=(), vloer=(0.8, 0.7, 0.35, 0.15), rond=3.0, buiten=3.4, over=1.6, onder=0.75, vork=0.10):
        """Een blad uit één stuk: lobben die onderaan in elkaar overlopen en naar buiten steeds dieper gescheiden zijn.
        Een lob is een lijst takken (lijn, halve breedten, hoogten) vanaf de voet; twee takken samen geven een lob met een inkeping in
        de punt. vloer = hoogte van de snede naast de buurlob, als deel van de lob, van de voet naar de punt. De ene lob ligt over zijn
        buur heen (over), de andere eronder (onder). spiegels = plaatsen x waar het blad aan zijn spiegelbeeld grenst."""
        alle = [(lob, 1) for lob in lobben]
        for m in spiegels:
            alle += [([([(2 * m - x, y) for x, y in lijn], b, h) for lijn, b, h in lob], -1) for lob in lobben]
        Q, T, K, D = [], [], [], []
        for lob, kant in alle:
            bij = [self._bij(lijn, b) for lijn, b, _ in lob]
            q = np.stack([a[0] for a in bij])
            i = np.argmin(q, axis=0)[None]
            kies = lambda a: np.take_along_axis(np.stack(a), i, 0)[0]
            Q.append(-vork * np.log(np.exp(-np.minimum(q, 30) / vork).sum(axis=0)) if len(bij) > 1 else q[0])
            T.append(kies([np.interp(a[1], np.linspace(0, 1, len(h)), h) for a, (_, _, h) in zip(bij, lob)]))
            K.append(kies([a[2] for a in bij]) * kant)
            D.append(kies([a[1] for a in bij]))
        Q, T, K, D = (np.stack(a) for a in (Q, T, K, D))
        orde = np.argsort(Q, axis=0)                                    # de dichtste lob, en zijn buur
        pak = lambda a, i: np.take_along_axis(a, orde[i][None], 0)[0]
        q1, q2, top, kant, deel = pak(Q, 0), pak(Q, 1), pak(T, 0), pak(K, 0), pak(D, 0)
        q1, q2 = np.maximum(q1, 1e-4), np.maximum(q2, 1e-4)
        naad = np.clip(2 * q1 / (q1 + q2), 0, 1) ** np.where(kant > 0, onder, over)       # 1 = halverwege de buur
        f = np.interp(deel, np.linspace(0, 1, len(vloer)), vloer)
        rug = np.clip(1 - np.clip(q1, 0, 1) ** buiten, 0, 1) ** (0.8 / buiten)
        self.h = np.maximum(self.h, np.where(q1 < 1, top * rug * (f + (1 - f) * (1 - naad ** rond)), 0))

    def rib(self, lijn, breedte, hoogte, rond=2.0):
        """Ronde richel langs een lijn."""
        q, t, _ = self._bij(lijn, breedte)
        h = np.interp(t, np.linspace(0, 1, len(hoogte)), hoogte) * np.clip(1 - np.clip(q, 0, 1) ** rond, 0, 1) ** (1 / rond)
        self.h = np.maximum(self.h, h)

    def vlak(self, punten, hoogte, hol=0.0, rand=0.004):
        """Vlak stuk binnen een veelhoek, naar het midden hol."""
        d = -sn.veelhoek(self.X, self.Y, list(punten))
        self.h = np.maximum(self.h, np.where(d > 0, hoogte * np.clip(d / 0.001, 0, 1) - hol * np.clip(d / rand, 0, 1), 0))

    def gat(self, punt, straal, diep):
        """Boorgat, zoals in de oksel tussen twee lobben."""
        self.h -= diep * np.exp(-(np.hypot(self.X - punt[0], self.Y - punt[1]) / straal) ** 4)

    def groef(self, lijn, breedte, diep):
        q, t, _ = self._bij(lijn, breedte)
        self.h -= np.interp(t, np.linspace(0, 1, len(diep)), diep) * np.exp(-(q * 1.2) ** 2)

    def zacht(self, straal):
        """Neemt de scherpste randen weg, als een slijpsteen."""
        r = int(np.ceil(3 * straal / self.stap))
        k = np.exp(-0.5 * (np.arange(-r, r + 1) * self.stap / straal) ** 2)
        for as_ in (0, 1):
            p = np.pad(self.h, [(r, r) if a == as_ else (0, 0) for a in (0, 1)], mode="reflect")
            self.h = np.apply_along_axis(lambda v: np.convolve(v, k / k.sum(), "valid"), as_, p)

    def op(self, x, y):
        """Hoogte op de plaatsen (x, y)."""
        i, j = (np.clip((v - v0) / self.stap, 0, n - 1.001) for v, v0, n in zip((x, y), self.laag, self.h.shape))
        a, b = i.astype(int), j.astype(int)
        i, j = i - a, j - b
        return (self.h[a, b] * (1 - j) + self.h[a, b + 1] * j) * (1 - i) + (self.h[a + 1, b] * (1 - j) + self.h[a + 1, b + 1] * j) * i
