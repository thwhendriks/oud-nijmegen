# F4 Boogjesfries onder de goot

*G0228 Station › Terugkerende elementen › Boogjesfries onder de goot* · issue: nog aan te maken ·
[terug naar de terugkerende elementen](README.md)

## Wat het is

De rij kleine boogjes op consoletjes, met een hangend druppeltje tussen elk paar, direct onder de
gootlijst. Hij loopt onder alle goten van het hoofdgebouw door: middenbouw, vleugels en hoekgebouwen, aan
het plein, aan het perron en op de eindgevels. Ook de topgevels en de ring van de torens hebben een
boogjesfries (zie [F5](F5_topgevel.md) en [F7](F7_torenspits.md)).

Komt voor in: [A1](../A_buitenkant/A1_middenbouw/README.md), [A5](../A_buitenkant/A5_linkervleugel/README.md),
[A6](../A_buitenkant/A6_rechtervleugel/README.md), [A7](../A_buitenkant/A7_zuidelijk_hoekgebouw/README.md),
[A8](../A_buitenkant/A8_noordelijk_hoekgebouw/README.md), [A9](../A_buitenkant/A9_perrongevel/README.md).

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3205 | 1:100 (59 px/m) | fries onder de goot van de linkervleugel, scherp | x 1420-1720, y 3560-3650 |
| HUA 959-3205 | 1:100 | fries onder de goot van het zuidelijke hoekgebouw (spitse boogjes) | x 700-1000, y 3300-3370 |
| HUA 959-3205 | 1:100 | fries onder de goot van de middenbouw | x 3100-5100, y 3240-3300 |
| HUA 959-3206 | 1:100 (59 px/m) | fries onder de goot van de vleugels aan het perron | x 1000-2900, y 3740-3800 |
| HUA 959-3207 | 1:100 (80-81 px/m) | fries onder de goot van beide eindgevels | noord x 2000-3350, zuid x 4220-5570, y 3820-3900 |

Werkuitsnede (lokaal, niet in git): `vg_vleugelraam_strook_x1420_y3520_x2.png`.

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| GN8177 | ca. 1930 | doorlopende boogjesfries onder de goten van middenbouw en rechtervleugel | bevestigt het element in het peiljaar |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Hoogte van de fries | ca. 0,3-0,4 m, direct onder de gootlijst | 3205 | B |
| Steek van de boogjes | ca. 0,45 m | 3205 (vleugel) | B |
| Vorm | rond- of spitsboogjes op consoletjes, met druppel; in de hoekgebouwen spitser dan in de vleugels | 3205 | B |
| Vleugel: bovenkant gootlijst | 7,25 m; fries op ca. 6,7-7,0 m | 3205 | B |

## Waarnemingen

| Nr | Wat | Plek | Waarom | Peiljaar |
|---|---|---|---|---|
| WA11 | Doorlopende boogjesfries onder alle goten, ook boven de vleugels | GN8177, rechtervleugel en middenbouw | geeft de daklijn haar ritme | 1930: bestaand |

## Het model nu

- Code: `kroonlijst()` in `bouwlib/geo.py` r. 340: "Lijst onder de goot: tandfries, band en gootlijst".
  Met `tanden=True` (standaard) een rij rechthoekige blokjes met een steek van 0,42 m; alleen bij detail 2.
- Aangeroepen voor alle goten in `station.py`: r. 106-107, 113, 116, 172, 226-227, 325-326, 345, 361, 389,
  398-399, 425.
- Een echte boogfries bestaat al wel: `boogfries()` in `bouwlib/topgevel.py` r. 33, gebruikt in de
  topgevel van het middenrisaliet.
- Klopt: plaats en hoogte. Wijkt af: blokjes (tandlijst) in plaats van boogjes.

## Interpretatie

- De boogjes zijn vermoedelijk van baksteen of formsteen, de druppels van natuursteen. (C)

## Onderdelen

-

## Open vragen

- Baksteen, formsteen of natuursteen?
