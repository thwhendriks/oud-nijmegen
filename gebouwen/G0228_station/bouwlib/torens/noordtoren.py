"""Noordtoren halverwege de noordelijke eindgevel (A8.2), met de spits uit spits.py.

Zelfde ontwerp als de zuidtoren, een kwartslag gedraaid: van onder naar boven een vierkante trapuitbouw, een achtkant, een
gemetselde overgang en een ronde klokverdieping. Naar 959-3203, 3204 en 3208 (plattegronden en doorsnede) en 959-3205, 3206 en
3207 (gevels), getoetst op F65726. Dossier: boom/A_buitenkant/A8_noordelijk_hoekgebouw/A8.2_noordtoren.md. De maten staan in
gebouw.toml, [rechterpaviljoen].toren; wat hier als getal staat is profilering.

Alles wordt gemeten vanuit de as van de toren. Het voorvlak is O; Z kijkt naar het plein, N naar het perron. Alleen die drie kanten
van de uitbouw steken uit de eindgevel.
"""
import math

from mathutils import Vector

from ..geo import Stelsel
from ..penanten import fijn
from .spits import spits
from .traptoren import MUUR, STEEN, T, VLAKKEN, bekroning
from .zuidtoren import Rond, _gat, _hoekafzaat, _muur, klok, lancet, overgang

VRIJ = ("Z", "O", "N")                      # kanten van de uitbouw die uit de gevel steken


def noordtoren(B, cx, cy, r, z_kraag, z_goot, z_spits, z_top, dak="lei_spits", r_boven=None, m=None, schild=None):
    """m: de tabel toren uit gebouw.toml, aangevuld met lagen (speklagen van het hoekgebouw), lijst en plint.
    schild: twee punten (x, z) van het dakschild van het hoekgebouw waar de toren doorheen steekt."""
    st = {k: Stelsel((cx, cy, 0), (math.sin(i * math.pi / 4), -math.cos(i * math.pi / 4), 0)) for i, k in enumerate(VLAKKEN)}
    i0 = B.merk()
    uitbouw(B, st, r, m)
    achtkant(B, st, r, m)
    overgang(B, st, r, r_boven, m)
    B.knip(i0, (m["uitbouw"]["gevel_x_m"] - .01, 0, 0), (-1, 0, 0))      # daarachter staat het hoekgebouw
    klok(B, cx, cy, r_boven, m, z_goot)
    if fijn(B):
        gat(B, cx, cy, r_boven, *m["klok"]["rond_gat"])
    if B.detail >= 1:
        zadel(B, cx, cy, r_boven, m["zadel"], schild)
    profiel = spits(B, "noordtoren", cx, cy, r_boven, z_goot, z_spits, dak)
    bekroning(B, cx, cy, profiel, z_goot, z_top, m["bekroning"], achtkant=False)


# ---------------------------------------------------------------- uitbouw

def _om(B, st, rijen):
    """Lijst om de drie vrije kanten van de uitbouw, met verstek op de hoeken. rijen: [afstand, hoogte, materiaal van het vlak erna]."""
    for k in VRIJ:
        for (a, za, mat), (b, zb, _) in zip(rijen, rijen[1:]):
            B.vlak(mat, [st[k].p(-a, za, a), st[k].p(a, za, a), st[k].p(b, zb, b), st[k].p(-b, zb, b)])


def uitbouw(B, st, a, m):
    """Vierkant blok om de spiltrap: plint, speklagen, twee lichtspleten, twee smalle vensters en de lijst (3203, 3205, 3207)."""
    k, p = m["uitbouw"], m["plint"]
    boven, (zl, hl, uit) = k["boven_m"], m["lijst"]
    lagen = [b for b in m["lagen"] if b[1] < boven] + [tuple(k["onderband_m"])]
    if B.detail < 1:
        for v in VRIJ:
            B.vlak(MUUR, [st[v].p(-a, 0, a), st[v].p(a, 0, a), st[v].p(a, boven, a), st[v].p(-a, boven, a)])
        return
    for v in VRIJ:
        # vensters van onder naar boven; de muur wordt er steeds halverwege gesplitst, tussen twee speklagen
        rij = sorted((x for x in k["vensters"] if x["kant"] == v), key=lambda x: x["onder_m"])
        naden = [0, *(x["tot_m"] for x in rij[:-1]), boven]
        for i, (z0, z1) in enumerate(zip(naden, naden[1:])):
            hier = [b for b in lagen if z0 <= b[0] and b[1] <= z1]
            if not rij:
                _muur(B, st[v], a, [-a, a], z0, z1, None, hier)
                continue
            x = rij[i]
            u, g = x["u_m"], _gat(x, x)
            s = Stelsel(st[v].o + st[v].u * u, st[v].n)
            _muur(B, s, a, [-a - u, -g["b"] / 2, g["b"] / 2, a - u], z0, z1, g, hier)
            lancet(B, s, a, g, x, "raam", hier)
    d, z0, z1 = a + p["uitsteek_m"], p["hoogte_m"], p["schouder_m"]
    _om(B, st, [(d, 0, MUUR), (d, z0, STEEN), (a, z1, None)])
    _om(B, st, [(a, zl, STEEN), (a + uit, zl, STEEN), (a + uit, zl + hl, STEEN), (a, zl + hl, None)])


# ---------------------------------------------------------------- achtkant

def achtkant(B, st, a, m):
    """De achtkant boven de uitbouw, met het venster in het voorvlak en een gemetselde halve piramide met knop op elke hoek."""
    z0, z1, v, h = m["uitbouw"]["boven_m"], m["overgang"]["lijst_m"][0], m["venster"], a * T
    lagen = [b for b in m["lagen"] if b[0] > z0]
    for k in ("Z", "ZO", "O", "NO", "N"):
        s = st[k]
        if k == "O" and B.detail >= 1:
            g = _gat(v, v["achtkant"])
            _muur(B, s, a, [-h, -g["b"] / 2, g["b"] / 2, h], z0, z1, g, lagen)
            lancet(B, s, a, g, v, "raam", lagen)
        else:
            _muur(B, s, a, [-h, h], z0, z1, None, lagen)
    if B.detail < 1:
        return
    p = m["achtkant"]
    for kant in (-1, 1):
        _hoekafzaat(B, st["O"], a, kant, z0, p["afzaat_top_m"])
        if B.detail >= 2:
            knop(B, st["O"].p(kant * (a + h) / 2, 0, (a + h) / 2), *p["knop_m"])


def knop(B, c, z0, z1):
    """Lichte kop met een ruitvormige knop op de punt van een piramide (3205, 3206, 3207)."""
    f = z1 - z0
    rijen = [(.075, 0), (.075, .2), (.05, .26), (.105, .5), (.045, .78), (.03, .88), (0, 1)] if fijn(B) else [(.075, 0), (.1, .5), (0, 1)]
    for (p, zp), (q, zq) in zip(rijen, rijen[1:]):
        B.ring(STEEN, c.x, c.y, p, z0 + f * zp, q, z0 + f * zq, 10 if fijn(B) else 4)


# ---------------------------------------------------------------- aansluiting op het dak

def gat(B, cx, cy, r, graden, z, straal, n=12):
    """Klein rond gat in de muur, graden van het pleinvlak naar het westen (3204 en F65726). Waarvoor het dient is niet bekend."""
    s = Rond(cx, cy, -math.pi / 2 - math.radians(graden), r)
    B.vlak("roet", [s.p(straal * math.cos(2 * math.pi * i / n), z + straal * math.sin(2 * math.pi * i / n), r + .004) for i in range(n)])


def zadel(B, cx, cy, r, m, schild):
    """Leien zadel achter de toren, dat het water van het dakschild om de toren heen leidt (3204)."""
    (xa, za), (xb, zb) = schild
    k = (zb - za) / (xa - xb)                                 # helling van het schild
    zn = m["nok_m"]
    x0 = xa - (zn - za) / k                                   # waar de nok het schild raakt
    # de vlakken hebben de helling van het schild, dus de killen lopen in plattegrond onder 45 graden
    eind = math.pi
    while eind > math.pi / 2 and r * math.sin(eind) < cx + r * math.cos(eind) - x0:
        eind -= .005                                          # tot de kil de muur raakt
    n, ri = 6 if fijn(B) else 2, r - .03
    for e in (-1, 1):
        bij = [Vector((cx + ri * math.cos(t), cy + e * ri * math.sin(t), zn - ri * math.sin(t) * k))
               for t in (math.pi + (eind - math.pi) * i / n for i in range(n + 1))]
        for p, q in zip(bij, bij[1:]):
            B.vlak("lei", [Vector((x0, cy, zn)), p, q][::e])
    if not fijn(B):
        return
    B.staaf("lood_donker", Vector((x0, cy, zn)), Vector((cx - r + .03, cy, zn)), .03, 6)
