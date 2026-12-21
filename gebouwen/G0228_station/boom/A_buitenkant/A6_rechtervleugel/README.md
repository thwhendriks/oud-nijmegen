# A6 Rechtervleugel

*G0228 Station › Buitenkant › Rechtervleugel* · issue: nog aan te maken · [terug naar de buitenkant](../README.md)

## Wat het is

De noordelijke vleugel tussen de traptoren en het noordelijke hoekgebouw (rechts gezien vanaf het plein):
één bouwlaag onder een gebroken leien kap, met binnen garderobe, chef, telegrafie, dienstruimten en de
postvestibule. Aan het plein acht assen: drie vensters, op de vierde as de postingang onder een topgeveltje,
en vier vensters. Bij de postingang een brievenbus.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3205 | 1:100 (59 px/m) | voorgevel van de vleugel met dak, dakkapellen, postingang en brievenbus; grond op y ca. 3985 | x 5000-6900, y 2750-4050 |
| HUA 959-3206 | 1:100 (59 px/m) | perronzijde; de noordvleugel staat hier links op het blad | x 1000-2900, y 2950-4250 |
| HUA 959-3203 | 1:100 | plattegrond met postvestibule | x 4860-6600, y 2870-3770 |
| HUA 959-3204 (kapplan) | 1:200 (29,5 px/m) | dak en dakkapellen | x 4520-5350, y 3530-3970 |

Werkuitsneden (lokaal, niet in git): `vg_rechtervleugel.jpg`, `pg_links.jpg`.

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| GN8177 (uitsnede x 2850-3950, y 1050-1950) | ca. 1930 | de vleugel scherp: vensters met zonneschermen, topgeveltje, postingang met reliëf, dakkapellen, kam | vorm en peiljaar |
| GN8178 | ca. 1930 | idem, dichterbij | detail |
| F93148 | 1932-1944 | de vleugel schuin van links | controle |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Lengte | van 15,3 tot 44,3 m | 3203 (`gebouw.toml`) | A |
| Voorgevel, diepte | 1,45 m achter de middenbouw; 14,05 m | 3203 | A |
| Assen | acht, stramien 3,29 m | 3203, 3205 | A |
| Goot | 7,25 m | 3205 | B |

## Waarnemingen

| Nr | In kort | Dossier |
|---|---|---|
| WA6 | reliëf of wapen boven de postingang | [A6.4](A6.4_postingang.md) |
| WA9 | brievenbus op een pijler | [A6.5](A6.5_brievenbus.md) |

## Het model nu

- Code: `vleugel()` in `bouwlib/station.py` r. 202-271. Sleutels `[rechtervleugel]` in `gebouw.toml`.
- Terugkerende elementen: [F1](../../F_terugkerend/F1_venster_vleugel_paviljoen.md),
  [F2](../../F_terugkerend/F2_dakkapel.md), [F3](../../F_terugkerend/F3_nokkam.md),
  [F4](../../F_terugkerend/F4_boogjesfries.md), [F5](../../F_terugkerend/F5_topgevel.md),
  [F6](../../F_terugkerend/F6_sierankers.md), [F8](../../F_terugkerend/F8_speklagen.md).

## Interpretatie

-

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| A6.1 | Vensters | [dossier](A6.1_vensters.md) | wijkt af → F1 |
| A6.2 | Vleugelrisaliet met topgeveltje | [dossier](A6.2_vleugelrisaliet.md) | wijkt af (getrapt) → F5 |
| A6.3 | Dak | [dossier](A6.3_dak.md) | als A5.3 |
| A6.4 | Postingang | [dossier](A6.4_postingang.md) | deels; peiljaar open |
| A6.5 | Brievenbus | [dossier](A6.5_brievenbus.md) | ontbreekt |

## Open vragen

-
