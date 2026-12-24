"""De bijgebouwen van het station: elk een eigen bestand.

| Bestand | Gebouw | Bouwdeel in gebouw.toml | Dossier |
|---|---|---|---|
| douanegebouw.py | douanegebouw (zuid) | douanegebouw | D1 |
| bestelgoederengebouw.py | bestelgoederengebouw (noord) | bestelgoederengebouw | D2 |
| ketelhuis.py | machine- en ketelgebouw | ketelhuis | D3.1 |
| schoorsteen.py | fabrieksschoorsteen | ketelhuis, `fabrieksschoorsteen` | D3.2 |
| volume.py | eenvoudig volume, voor wat nog niet naar de tekening is gemaakt | | D0 |
"""
from .bestelgoederengebouw import bestelgoederengebouw
from .douanegebouw import douanegebouw
from .ketelhuis import ketelhuis
from .schoorsteen import fabrieksschoorsteen


def machine_en_ketelgebouw(B, d):
    ketelhuis(B, d)
    fabrieksschoorsteen(B, d["fabrieksschoorsteen"])


PER_BOUWDEEL = {"douanegebouw": douanegebouw, "bestelgoederengebouw": bestelgoederengebouw,
                "ketelhuis": machine_en_ketelgebouw}
