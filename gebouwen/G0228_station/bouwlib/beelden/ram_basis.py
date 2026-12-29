"""Ondergrond van proef B. Uitsluitend het dier aan de middenboog van het noordelijke bladkapiteel.
De overige drie zijden komen uit de ongewijzigde bouwcode. De afstandsvelden zijn een lokale rekencache.
"""
import hashlib
import os
from pathlib import Path
import numpy as np
from . import zuilkapiteel as z
from . import snijwerk as sn


def ondergrond():
    """Twee kwarten, het ene als op main, het andere zonder snuit, manen, hoorns en kaak."""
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
