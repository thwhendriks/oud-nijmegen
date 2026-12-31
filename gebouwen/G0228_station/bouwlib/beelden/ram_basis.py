"""Ondergrond uit het gekozen kapiteel. Behoud de bijbehorende console en hanger."""
import hashlib
import os
from pathlib import Path
import numpy as np
from . import zuilkapiteel as z
from . import snijwerk as sn


def bouwkwart(ontwerp):
    """Het bestaande kwart zonder het dier. De hals, het tussenblad en beide hangers blijven staan."""
    los = ontwerp.endswith("_hanger10")
    console, onder = z.ONTWERP[ontwerp.removesuffix("_hanger10")]
    kl = z.Steen((0, 0, z.ONDER), z.HOOG, .0025)
    kl.vorm((0, 0, -.67), (.34, .37, -.19), z.kelk, k=0)
    for deel in (z.blad, z.hals, console, z.zijkant, *(() if los else (z.hanger,)), onder):
        deel(kl)
    kl.strijk(.42)
    return kl.f.astype('f')


def ondergrond(ontwerp=None, muur=False):
    """Zonder ontwerp bouwen we de losse proef met één oude kop op de rug."""
    if ontwerp:
        basis = bouwkwart(ontwerp)
        rug = z.kwart(.0025, 0, ontwerp.removesuffix("_hanger10"), False).f.astype('f') if muur else basis
        return basis, rug
    sleutel = hashlib.sha256(Path(__file__).read_bytes())
    for bestand in sn._bronnen(z.beeldwerk.__wrapped__):
        sleutel.update(bestand.read_bytes())
    map_ = sn.KLAAR
    map_.mkdir(parents=True, exist_ok=True)
    bestand = map_ / ('ram_basis_' + sleutel.hexdigest()[:14] + '.npz')
    if not bestand.exists():
        kl = z.Steen((0, 0, z.ONDER), z.HOOG, .0025)
        kl.vorm((0,0,-.67), (.34,.37,-.19), z.kelk, k=0)
        for deel in (z.blad, z.hals, z.bladconsole, z.zijkant):
            deel(kl)
        alle = kl.f.copy()
        for deel in (z.hanger, z.kelk_en_appel):
            deel(kl)
        kl.strijk(.42)
        basis = kl.f.astype('f')
        kl.f = alle
        for deel in (z.kop, z.hoorn, z.haar, z.plooien, z.hanger, z.kelk_en_appel):
            deel(kl)
        kl.strijk(.42)
        tmp = bestand.with_suffix('.%d.npz' % os.getpid())
        np.savez(tmp, voor=basis, achter=kl.f.astype('f'))
        os.replace(tmp, bestand)
    with np.load(bestand) as b:
        return b['voor'], b['achter']
