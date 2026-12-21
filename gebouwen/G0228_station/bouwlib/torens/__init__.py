"""De drie torens van het station: elk een eigen bestand, met de gedeelde spits (F7) in spits.py.

| Bestand | Toren | Bouwdeel in gebouw.toml | Dossier |
|---|---|---|---|
| traptoren.py | traptoren naast de middenbouw | traptoren | A4 |
| zuidtoren.py | toren van het zuidelijke hoekgebouw | linkerpaviljoen | A7.2 |
| noordtoren.py | toren van het noordelijke hoekgebouw | rechterpaviljoen | A8.2 |
| spits.py | spits, bekroning, dakkapelletjes | | F7 |
"""
from .traptoren import traptoren
from .zuidtoren import zuidtoren
from .noordtoren import noordtoren

PER_BOUWDEEL = {"traptoren": traptoren, "linkerpaviljoen": zuidtoren, "rechterpaviljoen": noordtoren}
