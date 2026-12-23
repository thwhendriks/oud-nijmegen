"""Ingangen in de eindgevel van het noordelijke hoekgebouw (A8.4): deur en vensters samen in één sponning, met stoep of helling.

Hoogten en vorm naar 959-3207, plaats en diepte naar 959-3203 en 959-3208. De maten staan in gebouw.toml.
"""
from . import hoekgevel
from .geo import Stelsel, gevel
from .penanten import fijn
from .postingang import _segment, _strook

STEEN = "natuursteen"


def _lichten(uc, m):
    """Drie smalle lichten naast elkaar, het middelste hoger, elk onder een eigen boogje van natuursteen."""
    ops = []
    for s in (-1, 0, 1):
        b, z, pijl = m["zij_m"] if s else m["midden_m"]
        ops.append(dict(u=uc + s * m["hart_m"], b=b, z0=m["onder_m"], z1=z, boog=pijl, glas="glas", delen=1, kalf=[], kozijnbreedte=0.035,
                        sier=False, diepte=m["diepte_m"]))
    return ops


def _drielicht(B, st, uc, half, m):
    """Dorpel, boogjes en de lichte blokken in de stijlen tussen de lichten. st ligt in het achtervlak van de sponning."""
    if B.detail < 1:
        return
    z0, z1 = m["dorpel_m"]
    B.sdoos(st, STEEN, uc - half, uc + half, z0, z1, 0, m["dorpel_uit_m"])
    for o in _lichten(uc, m):
        hoekgevel._boogring(B, st, o["u"], o["b"], o["z1"], o["boog"], m["ring_m"], 0.025, n=6 if fijn(B) else 4)
    if B.detail < 2:
        return
    (bz, _, _), (bm, _, _), h = m["zij_m"], m["midden_m"], m["hart_m"]
    for s in (-1, 1):
        binnen, buiten = sorted((uc + s * bm / 2, uc + s * (h - bz / 2))), sorted((uc + s * (h + bz / 2), uc + s * half))
        for za, zb in m["blokken_m"]:
            for a, b in (binnen, buiten):
                B.sdoos(st, STEEN, a, b, za, zb, 0, 0.02)


def _paneeldeur(B, st, uc, m):
    """Dichte paneeldeur onder een segmentboog, met een kozijn. De opening en het vlak van de deur zelf tekent gevel()."""
    if B.detail < 2:
        return
    half, blad, z0, zg, pijl = m["breedte_m"] / 2, m["blad_m"] / 2, m["onder_m"], m["geboorte_m"], m["boog_m"]
    d, kb = -m["diepte_m"], half - blad
    n = 8 if fijn(B) else 4
    buiten = _segment(uc, half, zg, zg + pijl, n)
    binnen = _segment(uc, blad, zg - 0.03, zg + pijl - kb, n)
    for s in (-1, 1):
        u0, u1 = sorted((uc + s * blad, uc + s * half))
        B.sdoos(st, "kozijn", u0, u1, z0, zg - 0.03, d, d + 0.05)
        t = [st.p(uc + s * blad, zg - 0.03, d + 0.05), st.p(uc + s * half, zg - 0.03, d + 0.05), st.p(uc + s * half, zg, d + 0.05)]
        B.vlak("kozijn", t if s > 0 else t[::-1])
    _strook(B, st, "kozijn", binnen, buiten, d + 0.05, d + 0.05)
    _strook(B, st, "kozijn", binnen[::-1], binnen[::-1], d, d + 0.05)
    r = (blad ** 2 + (pijl - kb + 0.03) ** 2) / (2 * (pijl - kb + 0.03))

    def top(u):
        return zg + pijl - kb - r + (r * r - u * u) ** 0.5

    kolommen = sorted(m["kolommen_m"])
    rand = [-blad] + [u for k in kolommen for u in k] + [blad]
    for a, b in zip(rand[::2], rand[1::2]):         # stijlen
        B.sdoos(st, "deur", uc + a, uc + b, z0, min(top(a), top(b)) if max(-a, b) < blad else zg - 0.03, d, d + 0.028)
    for (a, b), kop in zip(kolommen, m["koppen_m"]):
        rijen = [*m["rijen_m"][:-1], [m["rijen_m"][-1][0], kop]]
        grens = [z0] + [z for q in rijen for z in q] + [min(top(a), top(b)) - 0.002]
        for za, zb in zip(grens[::2], grens[1::2]):  # regels; de panelen liggen daardoor verdiept
            B.sdoos(st, "deur", uc + a, uc + b, za, zb, d, d + 0.026)
        if fijn(B):
            for za, zb in rijen:
                B.sdoos(st, "deur", uc + a + 0.035, uc + b - 0.035, za + 0.035, zb - 0.035, d, d + 0.014)
    if m.get("naald_m"):
        w = m["naald_m"] / 2
        B.sdoos(st, "deur", uc - w, uc + w, z0, top(w), d, d + 0.045)


def _tweeling(B, st, links, rechts, uc, z0, z1, m):
    """Twee nissen naast elkaar, elk onder een eigen boog, met een klein venster erin (kast en privaat op 959-3208)."""
    v = m["venster"]
    for s in (-1, 1):
        ui = uc + s * m["hart_m"]
        a, b = (links, uc) if s < 0 else (uc, rechts)
        hoekgevel._sponningvlak(B, st, a, b, z0, z1, ui, [{**m, "diep": m["diep_m"], "aanzet_m": (0, 0, 0)}], [])
        diep, half = Stelsel(st.o - st.n * m["diep_m"], st.n), m["breedte_m"] / 2
        op = dict(u=ui, b=v["breedte_m"], z0=v["onder_m"], z1=v["geboorte_m"], boog=v["boog_m"], glas="glas", delen=1, kozijnbreedte=0.04,
                  kalf=[], sier=False, diepte=v["diepte_m"])
        gevel(B, diep, "baksteen", ui - half, ui + half, m["onder_m"], m["geboorte_m"] + m["boog_m"], [op], [], n_boog=6)
        hoekgevel._boogring(B, diep, ui, v["breedte_m"], v["geboorte_m"], v["boog_m"], v["ring_m"], 0.02, n=6 if fijn(B) else 4)
        if B.detail < 2:
            continue
        hv, d = v["breedte_m"] / 2, -v["diepte_m"]
        za, zb = v["glas_m"]            # daaronder een dicht paneel, daarboven een dicht boogveld
        B.sdoos(diep, "kozijn", ui - hv, ui + hv, v["onder_m"], za, d, d + 0.045)
        B.sdoos(diep, "kozijn", ui - hv, ui + hv, zb, v["geboorte_m"] + v["boog_m"] * 0.6, d, d + 0.045)
        B.sdoos(diep, STEEN, ui - half, ui + half, m["onder_m"], m["onder_m"] + 0.03, 0, m["diep_m"] + 0.03)


def sluitsteen(B, st, v):
    """De sluitsteen boven een ingang, die iets boven de boog uitsteekt. st ligt in het vlak van het veld."""
    if "sluitsteen_m" in v and B.detail >= 2:
        breed, top = v["sluitsteen_m"]
        B.sdoos(st, STEEN, v["u"] - breed / 2, v["u"] + breed / 2, v["geboorte_m"] + v["boog_m"], top, 0, 0.06)


def vulling(B, st, v):
    """Wat er in een sponning zit. st ligt in het vlak van het verdiepte veld, v is een vak uit gebouw.toml met zijn plaats u."""
    uc, half, z0, z1 = v["u"], v["breedte_m"] / 2, v["onder_m"], v["geboorte_m"] + v["boog_m"]
    links, rechts = uc - half, uc + half
    achter = Stelsel(st.o - st.n * v["diep"], st.n)
    ops = []
    if "drielicht" in v:
        ops += _lichten(uc, v["drielicht"])
    if "deur" in v:
        m = v["deur"]
        ops.append(dict(u=uc, b=m["breedte_m"], z0=m["onder_m"], z1=m["geboorte_m"], boog=m["boog_m"], soort="blind", vulling="deur", sier=False,
                        diepte=m["diepte_m"]))
    if "nissen" in v:
        _tweeling(B, achter, links, rechts, uc, z0, v["drielicht"]["dorpel_m"][0], v["nissen"])
        z0 = v["drielicht"]["dorpel_m"][0]
    gevel(B, achter, "baksteen", links, rechts, z0, z1, ops, [], n_boog=8)
    sluitsteen(B, st, v)
    if "drielicht" in v:
        _drielicht(B, achter, uc, half, v["drielicht"])
    if "deur" in v:
        m = v["deur"]
        hoekgevel._boogring(B, achter, uc, m["breedte_m"], m["geboorte_m"], m["boog_m"], m["ring_m"], 0.03, vol=False)
        _paneeldeur(B, achter, uc, m)


def opstap(B, st, v, z):
    """Stoep of helling voor een deur. st ligt in het vlak van het veld, z is de hoogte van het trottoir."""
    if B.detail < 1 or "deur" not in v:
        return
    uc, drempel = v["u"], v["deur"]["onder_m"] + 0.003       # net boven het metselwerk van de sponning
    half, diep = v["deur"]["breedte_m"] / 2, v["diep"] + v["deur"]["diepte_m"]
    B.sdoos(st, "hardsteen", uc - half, uc + half, 0, drempel, -diep, 0)
    for breed, boven, uit in v.get("treden_m", []):
        B.sdoos(st, "hardsteen", uc - breed / 2, uc + breed / 2, 0, boven + 0.003, -v["diep"], uit)
    if "helling" in v:
        m, p, op = v["helling"], st.p, (0, 0, 1)
        voet = z - 0.1                      # tot onder het trottoir, dat van de gevel af iets daalt
        f = (drempel - voet) / (drempel - z)
        (a, b), uit = m["boven_m"], m["lang_m"] * f
        c, d = a + (m["voet_m"][0] - a) * f, b + (m["voet_m"][1] - b) * f
        boven, voor = [p(uc + u, drempel, 0) for u in (a, b)], [p(uc + u, voet, uit) for u in (a, b)]
        hoekgevel._vlak(B, m["van"], op, boven[0], boven[1], voor[1], voor[0])
        for k, u in enumerate((c, d)):
            hoekgevel._vlak(B, m["van"], op, boven[k], voor[k], p(uc + u, voet, 0))
