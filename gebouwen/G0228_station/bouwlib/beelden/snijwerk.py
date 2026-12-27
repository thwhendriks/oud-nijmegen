"""Blad, krul en draaiwerk voor gebeeldhouwde ornamenten, bovenop de klei uit perron/beeldhouw.py.

Een ornament ontstaat bij elke bouw opnieuw uit de maten in de tekst: het gaas staat nergens in een bestand en er komt geen foto
aan te pas. Herhaalde ornamenten worden één keer gemaakt en daarna als instantie geplaatst.
"""
import functools
import hashlib
import inspect
import math
import os
from pathlib import Path

import numpy as np

from .klei import vloeiend

HIER = Path(__file__).resolve().parent
KLAAR = HIER.parents[1] / "cache" / "beelden"          # staat niet in git


def _bronnen(maak):
    """De bestanden waar een vorm uit ontstaat: dat van de vorm zelf, het gereedschap, en wat hij van andere modules uit bouwlib gebruikt."""
    uit = {Path(inspect.getfile(maak)).resolve(), HIER / "snijwerk.py", HIER / "klei.py", HIER.parent / "perron" / "beeldhouw.py"}
    for q in maak.__globals__.values():
        if inspect.ismodule(q) or inspect.isfunction(q) or inspect.isclass(q):
            try:
                pad = Path(inspect.getfile(q)).resolve()
            except (TypeError, OSError):                       # ingebouwd in Python of Blender
                continue
            if HIER.parent in pad.parents:
                uit.add(pad)
    return sorted(uit)


def bewaar(maak):
    """Onthoudt een gemaakte vorm (punten, vlakken) in cache/beelden/, zodat een volgende bouw hem niet opnieuw hoeft te boetseren. De
    sleutel is de tekst van de bestanden waar de vorm uit ontstaat (_bronnen) en de maten: verandert daar iets, dan wordt de vorm opnieuw
    gemaakt. De map mag altijd leeg."""
    @functools.wraps(maak)
    def met(*maten, **opties):
        som = hashlib.sha256(repr((maak.__qualname__, maten, sorted(opties.items()))).encode())
        for pad in _bronnen(maak):
            som.update(pad.read_bytes())
        pad = KLAAR / f"{maak.__name__}_{som.hexdigest()[:20]}.npz"
        if not pad.exists():
            P, V = maak(*maten, **opties)
            KLAAR.mkdir(parents=True, exist_ok=True)
            los = pad.with_name(f"{pad.stem}.{os.getpid()}.npz")          # pas onder zijn eigen naam als hij af is
            np.savez_compressed(los, punten=np.array(P, np.float32), hoeken=np.array([i for q in V for i in q], np.int32), aantal=np.array([len(q) for q in V], np.int32))
            os.replace(los, pad)
        with np.load(pad) as d:
            hoeken, eind = d["hoeken"].tolist(), np.cumsum(d["aantal"]).tolist()
            return [tuple(p) for p in d["punten"].tolist()], [tuple(hoeken[a:b]) for a, b in zip([0] + eind, eind)]
    return met


def kromme(punten, n=6):
    """Vloeiende lijn door de punten, met per punt de raaklijn erbij."""
    L = np.array(vloeiend(punten, n), float)
    R = np.gradient(L, axis=0)
    return L, R / np.maximum(np.linalg.norm(R, axis=1), 1e-9)[:, None]


def spiraal(hart, r0, r1, hoek, slagen, n=48, macht=1.0):
    """Punten (x, y) van een krul: van straal r0 op hoek (graden) naar r1 na zoveel slagen (negatief = met de klok mee)."""
    uit = []
    for i in range(n + 1):
        f = i / n
        a = math.radians(hoek + 360 * slagen * f)
        r = r0 + (r1 - r0) * f ** macht
        uit.append((hart[0] + r * math.cos(a), hart[1] + r * math.sin(a)))
    return uit


def blad(klei, punten, normaal, breedte, dik=0.005, onder=None, bol=0.0, nerf=0.003, steek=0.03, schuin=0.6, lob=0.3, diep=0.003, k=0.003, n=6, fase=0.0, tip=0.0, wijd=0.09):
    """Gelobd blad langs een kromme, met een hoofdnerf en per lob een bolling met een groef ernaast.
    breedte = [(deel van de lengte, halve breedte)]; dik = dikte boven de kromme, onder = eronder (getal, of [(deel, dikte)]): diep genoeg
    en het blad groeit vast aan wat erachter zit; bol > 0: de randen buigen naar achteren; nerf = hoogte van de hoofdnerf; steek = lengte
    van een lob, schuin = hoeveel de lobben naar voren wijzen, lob = insnijding (getal of [(deel, insnijding)]), diep = groef tussen twee
    lobben, fase = verschuiving van de lobben, tip = hoeveel de punten van de lobben naar voren komen, wijd = breedte van de hoofdnerf (deel)."""
    L, _ = kromme(punten, n)
    N = np.array(vloeiend(normaal, n), float) if np.ndim(normaal) > 1 else np.repeat([normaal], len(L), axis=0)
    lang = np.linalg.norm(np.diff(L, axis=0), axis=1).sum()
    ft, fw = np.array(breedte, float).T
    ot, ow = np.array(onder if np.ndim(onder) > 1 else [(0, onder or dik), (1, onder or dik)], float).T
    lt, lw = np.array(lob if np.ndim(lob) > 1 else [(0, lob), (1, lob)], float).T
    ver = fw.max() * (1 + abs(bol)) + max(dik + nerf + tip, ow.max()) + 0.004

    def vorm(t, w, h):
        f = t / lang
        b = np.maximum(np.interp(f, ft, fw), 1e-4)
        x = np.abs(w)
        rel = np.clip(x / b, 0, 1.2)
        q = 2 * (((t - schuin * x) / steek + fase) % 1.0) - 1                     # -1 en 1: tussen twee lobben, 0: midden op een lob
        diepte = np.interp(f, lt, lw)
        rand = b * (1 - diepte * (1 - (1 - np.abs(q) ** 2.4) ** (1 / 2.4)))
        mee = np.clip((rel - 0.12) * 3, 0, 1)                                     # bij de hoofdnerf is er nog geen groef
        voor = dik - bol * b * rel ** 2 + nerf * (np.exp(-(x / (wijd * b + 0.0012)) ** 2) - 0.45 * np.exp(-((x - 0.24 * b) / (0.08 * b + 0.001)) ** 2)) \
            - diep * mee * np.exp(-((1 - np.abs(q)) / 0.24) ** 2) + 0.35 * diep * mee * (1 - q * q) + tip * rel ** 3 * (1 - q * q) \
            - 0.5 * dik * np.clip(rel, 0, 1) ** 6
        achter = -np.interp(f, ot, ow) - bol * b * rel ** 2
        return np.maximum(np.maximum(h - voor, achter - h), (x - rand) * 0.85) * 0.85

    klei.langs(L, N, vorm, ver, k)


def lint(klei, punten, normaal, dik, diep, k=0.002, n=5):
    """Lint op zijn kant: de rand van dik x 2 breed kijkt naar normaal, het lint zelf loopt diep de steen in. diep = getal of per punt."""
    L, _ = kromme(punten, n)
    N = np.array(vloeiend(normaal, n), float)
    weg = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(L, axis=0), axis=1))])
    D = np.interp(np.linspace(0, 1, len(L)), np.linspace(0, 1, np.size(diep)), np.atleast_1d(diep)) if np.ndim(diep) else np.full(len(L), diep)
    r = 0.004

    def vorm(t, w, h):
        d = np.interp(t, weg, D)
        q = np.stack([np.abs(w) - dik + r, np.abs(h + d / 2) - d / 2 + r])
        return np.hypot(np.maximum(q[0], 0), np.maximum(q[1], 0)) + np.minimum(np.maximum(q[0], q[1]), 0) - r
    klei.langs(L, N, vorm, max(D.max(), dik) + 0.006, k)


def lok(klei, punten, normaal, breedte, dik=0.016, onder=0.060, strengen=3, k=0.002, n=6):
    """Haarlok langs een kromme: rond van doorsnee, met groeven zodat hij uit strengen bestaat. breedte = [(deel van de lengte, halve breedte)]."""
    L, _ = kromme(punten, n)
    N = np.array(vloeiend(normaal, n), float) if np.ndim(normaal) > 1 else np.repeat([normaal], len(L), axis=0)
    lang = np.linalg.norm(np.diff(L, axis=0), axis=1).sum()
    ft, fw = np.array(breedte, float).T
    plaats = [0.0] if strengen == 2 else [-0.38, 0.30]

    def vorm(t, w, h):
        b = np.interp(t / lang, ft, fw)
        x = w / np.maximum(b, 1e-4)
        op = np.sqrt(np.clip(1 - np.minimum(np.abs(x), 1) ** 2.4, 0, 1))
        d = np.minimum(dik, 0.9 * b)
        top = d * op - 0.30 * d * sum(np.exp(-((x - m) / 0.13) ** 2) for m in plaats)
        return np.maximum(np.maximum(h - top, -onder - h), np.abs(w) - b) * 0.75
    klei.langs(L, N, vorm, max(fw.max() + dik, onder) + 0.004, k)


def veld(u, v, tabel, stap=0.003, glad=0.006):
    """Glad hoogteveld uit een tabel met de hand: tabel[i][j] hoort bij v[i] en u[j] (allebei oplopend). Geeft f(x, y) met x langs u en y
    langs v. stap en glad (hoe ver de overgangen uitvloeien) mogen per richting verschillen: (u, v)."""
    u, v, tabel = (np.array(q, float) for q in (u, v, tabel))
    (du, dv), (gu, gv) = np.broadcast_to(stap, 2), np.broadcast_to(glad, 2)
    U, V = np.arange(u[0], u[-1] + du, du), np.arange(v[0], v[-1] + dv, dv)
    G = np.stack([np.interp(U, u, rij) for rij in tabel])
    G = np.stack([np.interp(V, v, kolom) for kolom in G.T], axis=1)

    def zacht(A, X, s):
        W = np.exp(-0.5 * ((X[:, None] - X[None]) / s) ** 2)
        return (W / W.sum(axis=1, keepdims=True)) @ A
    G = zacht(zacht(G, V, gv).T, U, gu).T

    def f(x, y):
        j, i = np.clip((x - U[0]) / du, 0, len(U) - 1.001), np.clip((y - V[0]) / dv, 0, len(V) - 1.001)
        a, b = i.astype(int), j.astype(int)
        i, j = i - a, j - b
        return (G[a, b] * (1 - j) + G[a, b + 1] * j) * (1 - i) + (G[a + 1, b] * (1 - j) + G[a + 1, b + 1] * j) * i
    return f


def veelhoek(x, y, punten):
    """Afstand tot een veelhoek in het vlak, negatief erbinnen. Voor een gezaagde of gehakte vorm met een getekend profiel."""
    d, binnen = np.full(np.shape(x), 1e9), np.zeros(np.shape(x), bool)
    for (ax, ay), (bx, by) in zip(punten, punten[1:] + punten[:1]):
        ex, ey = bx - ax, by - ay
        t = np.clip(((x - ax) * ex + (y - ay) * ey) / (ex * ex + ey * ey), 0, 1)
        d = np.minimum(d, np.hypot(x - ax - t * ex, y - ay - t * ey))
        binnen ^= ((ay > y) != (by > y)) & (x < ex * (y - ay) / (ey or 1e-12) + ax)
    return np.where(binnen, -d, d)


def draai(profiel, seg=48, golf=None):
    """Draaiwerk om de z-as: (punten, vlakken) uit profiel = [(straal, z)], van onder naar boven. Een straal 0 aan een eind sluit het
    af. golf(hoek, z, straal) geeft de verplaatsing naar buiten, bijvoorbeeld voor ribben."""
    P, V = [], []
    rijen = []
    for r, z in profiel:
        if r < 1e-6:
            rijen.append([len(P)])
            P.append((0.0, 0.0, z))
            continue
        rij = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            q = r + (golf(a, z, r) if golf else 0.0)
            rij.append(len(P))
            P.append((q * math.cos(a), q * math.sin(a), z))
        rijen.append(rij)
    for a, b in zip(rijen, rijen[1:]):
        for i in range(seg):
            j = (i + 1) % seg
            if len(a) == 1 and len(b) == 1:
                continue
            if len(a) == 1:
                V.append((a[0], b[j], b[i]))
            elif len(b) == 1:
                V.append((a[i], a[j], b[0]))
            else:
                V.append((a[i], a[j], b[j], b[i]))
    return P, V


def voeg(*delen):
    """Losse (punten, vlakken) samen in één lijst."""
    P, V = [], []
    for p, v in delen:
        n = len(P)
        P.extend(tuple(q) for q in p)
        V.extend(tuple(i + n for i in q) for q in v)
    return P, V
