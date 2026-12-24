# A5 Linkervleugel

*G0228 Station › Buitenkant › Linkervleugel* · issue: nog aan te maken · [terug naar de buitenkant](../README.md)

## Wat het is

De zuidelijke vleugel tussen de middenbouw en het zuidelijke hoekgebouw (links gezien vanaf het plein): één
bouwlaag onder een gebroken leien kap, met binnen de buffetten, restauratie, wachtkamers 1e en 2e klasse en
het damessalon. Aan het plein negen assen: vier vensters, in het midden een vleugelrisaliet met topgeveltje,
drie vensters en naast de middenbouw een deur.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3205 | 1:100 (59 px/m) | voorgevel van de vleugel met dak, dakkapellen en nokkam | x 1400-3300, y 2750-4050 |
| HUA 959-3206 | 1:100 (59 px/m) | perronzijde; de zuidvleugel staat hier rechts op het blad | x 4850-6700, y 2950-4250 |
| HUA 959-3209 (doorsnede GH) | 1:50 (118 px/m) | doorsnede door deze vleugel: kap, gevels, luifel en perronkap | x 2500-5500, y 1850-6100 |
| HUA 959-3203 | 1:100 | plattegrond | x 1180-3090, y 2870-3770 |
| HUA 959-3204 (kapplan) | 1:200 (29,5 px/m) | dak en dakkapellen in bovenaanzicht | x 2670-3610, y 3530-3970 |

Werkuitsneden (lokaal, niet in git): `vg_linkervleugel.jpg`; van de onderzoeker van de kap
`3209_c3_x2450_y3450.jpg`, `3209_c4_x3950_y3450.jpg`.

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| F33007 | 1930 | de vleugel schuin van rechts, met zonneschermen | controle |
| F33035 | 1930 | de vleugel van boven, met zonneschermen | zonneschermen |
| F33189 | 1935 | vleugel en topgeveltje schuin, klein | controle (zie WA12) |
| GN285 | ca. 1930 | traveeën van boven | aantal assen |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Lengte | van -47,6 tot -15,3 m | 3203 (`gebouw.toml`) | A |
| Voorgevel | 1,45 m achter de middenbouw | 3203 | A |
| Diepte | 14,05 m | 3203 | A |
| Assen | negen, stramien 3,29 m | 3203, 3205 | A |
| Goot aan het plein | 7,25 m | 3205 | B |
| Dak | zie [A5.3](A5.3_dak.md) | | |

## Waarnemingen

Zie [F1](../../F_terugkerend/F1_venster_vleugel_paviljoen.md) (WA7, zonneschermen) en [F5](../../F_terugkerend/F5_topgevel.md) (WA12).

## Het model nu

- Code: `vleugel()` in `bouwlib/station.py` r. 202-271. Sleutels `[linkervleugel]` in `gebouw.toml`.
- Terugkerende elementen in deze vleugel: [F1](../../F_terugkerend/F1_venster_vleugel_paviljoen.md),
  [F2](../../F_terugkerend/F2_dakkapel.md), [F3](../../F_terugkerend/F3_nokkam.md),
  [F4](../../F_terugkerend/F4_boogjesfries.md), [F5](../../F_terugkerend/F5_topgevel.md),
  [F6](../../F_terugkerend/F6_sierankers.md), [F8](../../F_terugkerend/F8_speklagen.md).

## Interpretatie

-

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| A5.1 | Vensters en deur | [dossier](A5.1_vensters.md) | wijkt af → F1 |
| A5.2 | Vleugelrisaliet met topgeveltje | [dossier](A5.2_vleugelrisaliet.md) | wijkt af (getrapt) → F5 |
| A5.3 | Dak | [dossier](A5.3_dak.md) | kleine afwijkingen; dakkapellen aan het perron ontbreken |
| A5.4 | Kapsalon (as 8 en 9) | [dossier](A5.4_kapsalon.md) | gebouwd naar GN8178, F33007 en F33035 (#196) |

## Open vragen

-
