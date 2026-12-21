# B1.3 Gaanderij

*G0228 Station › Binnen › Vestibule › Gaanderij* · issue: nog aan te maken · [terug naar de vestibule](../README.md)

## Wat het is

De galerij op ongeveer 6,5 m hoogte langs de lange wanden van de vestibule, met smeedijzeren balustrades,
en loopbruggen langs de zuillijnen.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3211 | 1:50 (118 px/m) | gaanderijplan: aan het perron 1,24 m diep, aan het plein 0,81 m; vloer van kleine tegels van ca. 0,2 m; op de rand een zuiltje boven elke wandpijler; zuiltjes in de dagkanten van de vensters | perron y 1916-2062, plein y 3500-3595 |
| HUA 959-3211 | 1:50 | langs elke zuillijn een smalle loopbrug met rechthoekige pijlers met aan beide kanten een ingezet zuiltje (y 2443, 2784, 3122) en losse zuiltjes ertussen; ritme 2-4-2 openingen boven de bogen | x 2000-3700, y 1750-4200 |
| HUA 959-3211 | 1:50 | langs de kopwanden geen gaanderij, alleen een richel van ca. 0,2 m | |

Werkuitsneden (lokaal, niet in git): `t11_gaanderij_achter_links.jpg`, `t11_gaanderij_midden_trap.jpg`,
`t11_gaanderij_voor_links.jpg`.

## Foto's

| Foto | Jaar | Wat | Gebruik |
|---|---|---|---|
| F33161 | 1892 | gesmeed hek met tien tussenruimten en krullen | balustrade |
| F65730 | 1895 | balustrade aan de perronzijde | balustrade, hoogte |
| F65731 | 1892 | bovenarcade met een middenzuiltje boven de zijbogen; lijstwerk boven de grote boog ca. 0,8-1 m hoger | loopbrug, hoogtesprong |
| HUA-beeldbank 152535 | 1945-1947 | balustrades nog aanwezig | toestand tot 1944 |

## Wat we weten

`interieur.toml` [gaanderij] (B) en [peilen]:

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Diepte aan het plein | 0,81 m | 959-3211 (y 3500 tot 3595) | A |
| Diepte aan het perron | 1,24 m | 959-3211 (y 1916-2062) | A |
| Hoogte vloer gaanderij | ca. 6,52 m | 959-3205, F33161 | B |
| Zuiltje op de rand | ca. 0,34 m | 959-3211 (40 px per dam) | B |
| Hek | ca. 0,91 m | F33161 (deel van een travee) | C |

## Waarnemingen

-

## Het model nu

- Code: `bouwlib/interieur.py`, `bouwlib/interieur_bogen.py`. Maten in `interieur.toml` [gaanderij].
- De diepten volgen de tekening. Het ritme 2-4-2 op de zuillijn klopt.
- Wijkt af: een doorgaande richel met hek en zeven zuiltjes langs beide kopwanden (niet getekend); de
  loopbrug op de zuillijn is als loopvlak niet te herkennen; de drager (de wandpijlers) ontbreekt (B1.1).

## Interpretatie

- Hoogte van het hek en de krullen: uit F33161 (C).

## Onderdelen

- Nog niet opgedeeld. Mogelijk later: balustrade, loopbruggen, zuiltjes.

## Open vragen

- Hoe groot is de hoogtesprong van de loopbrug boven de grote boog (F65731)?
