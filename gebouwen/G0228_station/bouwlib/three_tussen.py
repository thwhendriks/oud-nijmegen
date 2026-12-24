"""Bewaart het licht na elke bakgang, zodat een afgebroken bak verder kan waar hij was (three_uitvoer.bak_licht).

Eén zone bakken duurt uren en bestaat uit acht of negen gangen (kleur, zon, hemel, ...). licht_in_cache bewaart pas
iets als de hele zone klaar is. Hier komt elke gang meteen op schijf, in three/cache/licht/bezig_<zone>_<sleutel>.
De sleutel is die van de zone: verandert het model, het licht of het aantal monsters, dan telt de map niet meer mee.
Alleen numpy, dus ook buiten Blender te testen."""
import json
import os
import shutil
import zipfile

import numpy as np


class Tussen:
    def __init__(self, cache, zone, sleutel, vormen):
        """vormen: naam van de groep -> hash van het gaas; een gang telt alleen als die voor alle groepen gelijk is."""
        self.cache, self.zone, self.vormen = cache, zone, vormen
        self.map = os.path.join(cache, f"bezig_{zone}_{sleutel}")

    def _pad(self, soort, gang):
        return os.path.join(self.map, f"{soort}_{gang}.npz")

    def _merk(self, namen):
        return json.dumps([[n, self.vormen.get(n)] for n in namen])

    def lees(self, soort, gang, namen):
        """{naam: {sleutel: rij}} van een gang die al klaar is, of None."""
        try:
            with np.load(self._pad(soort, gang)) as d:
                if str(d["merk"]) != self._merk(namen):
                    return None
                uit = {n: {} for n in namen}
                for k in d.files:
                    if k != "merk":
                        i, sleutel = k.split("|")
                        uit[namen[int(i)]][sleutel] = d[k]
                return uit
        except (OSError, ValueError, KeyError, EOFError, zipfile.BadZipFile):       # er is niets, of het bestand is niet af
            return None

    def schrijf(self, soort, gang, namen, per_groep):
        os.makedirs(self.map, exist_ok=True)
        pad = self._pad(soort, gang)
        with open(pad + ".nieuw", "wb") as f:
            np.savez(f, merk=np.array(self._merk(namen)), **{f"{i}|{k}": a for i, n in enumerate(namen) for k, a in per_groep[n].items()})
        os.replace(pad + ".nieuw", pad)                         # pas zichtbaar als het bestand af is

    def klaar(self):
        """De zone is af: alles wat onderweg bewaard is van deze zone mag weg."""
        for d in os.listdir(self.cache):
            if d.startswith(f"bezig_{self.zone}_"):
                shutil.rmtree(os.path.join(self.cache, d))
