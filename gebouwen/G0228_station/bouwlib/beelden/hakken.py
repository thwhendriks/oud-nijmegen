"""Handgrepen om een ornament uit één blok te hakken, met een foto ernaast.

De werkwijze is die van een steenhouwer: eerst de grote massa in klei (perron/beeldhouw.py), daarna met scherpe sneden, gaten en reliëf
eraf wat er niet hoort.

Foto en Vel zijn om te tekenen in beeldpunten. Een lijn die op een archieffoto is afgelezen, gaat langs de kijkrichting van de camera
naar de klei. Zo is elk getal op de foto na te meten. De foto zelf doet niet mee: geen textuur en geen hoogtekaart, alleen de
afgelezen lijnen en de plaats van de camera.
"""
import math

import numpy as np

from . import snijwerk as sn
from .relief import Relief


def tabel(rij, x):
    """Waarde bij x uit een rij (x, waarde). De rij loopt op; anders geeft np.interp zonder waarschuwing onzin."""
    xs, ys = np.array(rij, float).T
    if np.any(np.diff(xs) <= 0):
        raise ValueError(f"tabel loopt niet op: {rij}")
    return np.interp(x, xs, ys)


def trap(t):
    """Van 0 naar 1 zonder knik."""
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)


def ronde_kant(x, y, r):
    """Wat binnen twee vormen tegelijk ligt (twee afstanden), met een afgeronde kant waar ze elkaar snijden."""
    k = np.maximum(r - np.abs(x - y), 0) / r
    return np.maximum(x, y) + k * k * r / 4


def glad(punten, n=4):
    """Vloeiende lijn door punten (x, y)."""
    return [tuple(p) for p in sn.kromme([(x, y, 0) for x, y in punten], n)[0][:, :2]]


def rol(kl, punten, stralen, k, n=6):
    """Ronde rol langs een vloeiende kromme, waarvan de dikte geleidelijk verloopt."""
    lijn = sn.kromme(punten, n)[0]
    r = np.array(glad(list(enumerate(stralen)), n))
    kl.worst([tuple(p) for p in lijn], [float(v) for v in np.interp(np.linspace(0, len(stralen) - 1, len(lijn)), r[:, 0], r[:, 1])], k=k)


def gat(kl, omtrek, richting, diep, schuin=0.25, k=0.0012, voor=0.02, n=3):
    """Gat met een getekende omtrek: punten (a, g, h) op het oppervlak, richting = naar buiten. schuin = zoveel loopt de wand naar de
    bodem toe naar binnen, voor = zo ver gaat het gat ook voor het oppervlak door."""
    V = np.array(omtrek, float)
    if n:
        V = sn.kromme(np.concatenate([V, V[:1]]), n)[0][:-1]
    r = np.array(richting, float) / np.linalg.norm(richting)
    u = np.cross((0, 0, 1.0), r)
    u /= np.linalg.norm(u)
    v, c = np.cross(r, u), V.mean(axis=0)
    X = [(float((p - c) @ u), float((p - c) @ v)) for p in V]
    m = np.linalg.norm(V - c, axis=1).max() + voor + diep

    def afstand(P):
        z = (P - c) @ r
        return np.maximum((sn.veelhoek((P - c) @ u, (P - c) @ v, X) + schuin * np.maximum(-z, 0)) * 0.95, -z - diep)
    kl.vorm(c - m, c + m, afstand, k, weg=True)


def uitklappen(kl):
    """Van een gespiegeld stuk naar een heel stuk, zodat links en rechts vanaf hier kunnen verschillen."""
    f, o = kl.heel()
    kl.f, kl.o, kl.n, kl.spiegel = f, np.array(o, float), list(f.shape), False


def monster(kl, P):
    """Afstand tot het oppervlak op willekeurige plaatsen in de klei. Ook in de helft die nog niet is uitgeklapt."""
    Q = P.copy()
    if kl.spiegel:
        Q[..., 0] = np.abs(Q[..., 0])
    if kl.o[1] >= 0:
        Q[..., 1] = np.abs(Q[..., 1])
    q, n = (Q - kl.o) / kl.stap, np.array(kl.n)
    buiten = np.any((q < 0) | (q > n - 1.001), axis=-1)
    q = np.clip(q, 0, n - 1.001)
    i = q.astype(int)
    f, uit = q - i, 0
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1):
                deel = np.abs(1 - x - f[..., 0]) * np.abs(1 - y - f[..., 1]) * np.abs(1 - z - f[..., 2])
                uit = uit + deel * kl.f[i[..., 0] + x, i[..., 1] + y, i[..., 2] + z]
    return np.where(buiten, 0.05, uit)


class Foto:
    """Camera van een archieffoto, gezien vanuit het ornament (assen a, g, h; g wijst naar de kijker)."""

    def __init__(self, standpunt, plaats, assen, hart, maat):
        """standpunt = dezelfde sleutels als [[standpunt]] in gebouw.toml. plaats = waar het ornament op de foto staat, en assen = de
        richtingen van a, g en h, beide in het stelsel van het gebouw. hart = beeldpunt midden op het ornament, maat = beeldpunten per meter daar."""
        yaw, pitch, rol_ = (math.radians(v) for v in standpunt["kijk_graden"])
        b, h = standpunt["beeld_px"]
        rek, f, (sx, sy) = standpunt.get("hoogteschaal", 1.0), standpunt["brandpunt_mm"] / 36 * b, standpunt.get("verschuiving", (0, 0))
        voor = np.array((math.cos(pitch) * math.cos(yaw), math.cos(pitch) * math.sin(yaw), math.sin(pitch)))
        r = np.array((math.sin(yaw), -math.cos(yaw), 0))
        o = np.cross(r, voor)
        r, o = r * math.cos(rol_) + o * math.sin(rol_), o * math.cos(rol_) - r * math.sin(rol_)
        A = np.array(assen, float)
        midden = voor + r * (hart[0] - b / 2 + sx * b) / f + o * (h / 2 + sy * b * rek - hart[1]) / (f * rek)
        self.oog = A @ (np.array(standpunt["positie_m"], float) - plaats)
        self.kijk = np.stack([A @ midden, A @ r / f, A @ -o / (f * rek)], axis=1)      # straal door (x, y) = kijk @ (1, x - hart_x, y - hart_y)
        self.terug = np.linalg.inv(self.kijk)
        self.naar = self.oog / np.linalg.norm(self.oog)                                 # van het ornament naar de camera
        self.hart, self.maat = hart, maat

    def vlak(self, *punten):
        """Beeldpunten -> tekenvlak (x naar rechts, y omhoog), in meters bij het ornament."""
        return [((x - self.hart[0]) / self.maat, (self.hart[1] - y) / self.maat) for x, y in punten]

    def plek(self, P):
        """Punten van het ornament -> plaats in het tekenvlak."""
        w = (P - self.oog) @ self.terug.T
        diep = np.where(np.abs(w[..., 0]) < 1e-9, 1e-9, w[..., 0])
        return w[..., 1] / diep / self.maat, -w[..., 2] / diep / self.maat

    def straal(self, x, y):
        d = self.kijk @ np.array((1, x - self.hart[0], y - self.hart[1]))
        return d / np.linalg.norm(d)

    def prik(self, kl, punten):
        """Beeldpunten -> de punten op de klei die je daar ziet."""
        uit, top = [], kl.o[1] + kl.stap * (kl.n[1] - 1) + 0.01
        for x, y in punten:
            d = self.straal(x, y)
            P = self.oog + np.arange((top - self.oog[1]) / d[1], (top - 0.5 - self.oog[1]) / d[1], kl.stap / 3)[:, None] * d
            f = monster(kl, P)
            k = int(np.argmax(f < 0))
            if f[k] >= 0 or k == 0:                           # net ernaast: het dichtste punt
                uit.append(P[int(np.argmin(f))])
            else:
                uit.append(P[k - 1] + f[k - 1] / (f[k - 1] - f[k]) * (P[k] - P[k - 1]))
        return np.array(uit)

    def op_profiel(self, punten, profiel, uit=0.0):
        """Beeldpunten -> punten op een vlak dat alleen naar de hoogte verloopt: g = profiel(h) + uit."""
        r = []
        for x, y in punten:
            d = self.straal(x, y)
            dicht, ver = (max(g for _, g in profiel) + 0.05 - self.oog[1]) / d[1], (min(g for _, g in profiel) - 0.05 - self.oog[1]) / d[1]
            for _ in range(40):
                m = (dicht + ver) / 2
                p = self.oog + m * d
                dicht, ver = (m, ver) if p[1] > tabel(profiel, p[2]) + uit else (dicht, m)
            r.append(self.oog + dicht * d)
        return np.array(r)


class Vel(Relief):
    """Reliëf, getekend in beeldpunten van een foto (hoogten in meters). leg() brengt het langs de kijkrichting op de klei."""

    def __init__(self, foto, x0, y0, x1, y1, stap=0.0005):
        """Het stuk van de foto waarop getekend wordt: van (x0, y0) linksboven tot (x1, y1) rechtsonder."""
        super().__init__(foto.vlak((x0, y1))[0], foto.vlak((x1, y0))[0], stap)
        self.foto = foto

    def langs(self, lijn, breed):
        """Afstand tot een lijn gedeeld door de halve breedte daar, en het deel van de lijn (0..1)."""
        q, t, _ = self._bij(self.foto.vlak(*lijn), [b / self.foto.maat for b in breed])
        return q, t

    def plaat(self, omtrek, hoogte, flank=2.0, bol=0.0, breed=10.0):
        """Alles binnen de omtrek omhoog (of omlaag), met een flank van zoveel beeldpunten; bol = extra naar het midden toe."""
        q = self.foto.vlak(*omtrek)
        d = -sn.veelhoek(self.X, self.Y, glad(q + q[:1], 3)[:-1]) * self.foto.maat
        self.h += hoogte * trap(d / flank) + bol * (1 - (1 - np.clip(d / breed, 0, 1)) ** 2)

    def richel(self, lijn, breed, hoogte, rond=2.0):
        q, t = self.langs(lijn, breed)
        self.h += np.interp(t, np.linspace(0, 1, len(hoogte)), hoogte) * np.clip(1 - np.clip(q, 0, 1) ** rond, 0, 1) ** (1 / rond)

    def snede(self, lijn, breed, diep):
        """V-vormige snede."""
        q, t = self.langs(lijn, breed)
        self.h -= np.interp(t, np.linspace(0, 1, len(diep)), diep) * np.clip(1 - q, 0, 1)

    def dal(self, lijn, breed, diep):
        """Zachte, brede geul."""
        q, t = self.langs(lijn, breed)
        self.h -= np.interp(t, np.linspace(0, 1, len(diep)), diep) * np.exp(-(q * 1.1) ** 2)

    def leg(self, kl, laag, hoog, ver=0.03, sterk=0.92, recht=None):
        """Brengt het reliëf op de klei tussen de hoeken laag en hoog, alleen binnen ver (m) van het oppervlak. recht = (van, tot): op een vlak
        dat van de camera wegloopt smeert een lijn uit; onder de eerste waarde (cosinus van de hoek) blijft het vlak zoals het is."""
        wijk, P = kl._deel(np.array(laag, float), np.array(hoog, float))
        f = kl.f[wijk]
        deel = np.clip((ver - np.abs(f)) / (0.3 * ver), 0, 1)
        if recht:
            r = P - self.foto.oog
            r /= np.linalg.norm(r, axis=-1)[..., None]
            c = -sum(np.gradient(f, kl.stap, axis=i) * r[..., i] for i in range(3))
            deel = deel * trap((c - recht[0]) / (recht[1] - recht[0]))
        kl.f[wijk] = f - self.op(*self.foto.plek(P)) * sterk * deel
