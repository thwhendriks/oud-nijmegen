# F2 Dakkapel met spitsdakje

*G0228 Station › Terugkerende elementen › Dakkapel met spitsdakje* · issue: nog aan te maken ·
[terug naar de terugkerende elementen](README.md)

## Wat het is

De kleine dakkapel die op bijna alle leien daken staat: een smal voorvlak met één venster, wangen, en een
hoog spits leien dakje met een ingezwenkte voet, bekroond door een ijzeren makelaar (staaf met krullen en
een knop). De tekening noemt hem niet apart. Op de torenspitsen staat een kleinere uitvoering (zie
[F7](F7_torenspits.md)).

De stenen dakkapellen met puntfront op de zijschilden van de middenbouw zijn een ander type: zie
[A1.2](../A_buitenkant/A1_middenbouw/A1.2_zijschilden_dakkapellen.md).

Komt voor in: [A1](../A_buitenkant/A1_middenbouw/README.md) (voorschild twee, dwarsdak, zijschilden),
[A5.3](../A_buitenkant/A5_linkervleugel/A5.3_dak.md), [A6.3](../A_buitenkant/A6_rechtervleugel/A6.3_dak.md),
[A7.6](../A_buitenkant/A7_zuidelijk_hoekgebouw/A7.6_dak.md), [A8.5](../A_buitenkant/A8_noordelijk_hoekgebouw/A8.5_dak.md).

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3209 (doorsnede GH) | 1:50 (118 px/m) | de duidelijkste: dakkapel tussen de twee stenen dakkapellen op het zijschild van de middenbouw, met venster in vier ruitjes, ingezwenkt dakje en makelaar met krullen; drie kleinere hoger op het dwarsdak | x 3000-4400, y 2600-3300 |
| HUA 959-3205 | 1:100 (59 px/m) | twee op het voorschild van de middenbouw, zes op de linker- en vijf op de rechtervleugel | x 3100-5100, y 2150-4050; vleugels x 1400-3300 en 5000-6900, y 2750-4050 |
| HUA 959-3207 | 1:100 (80-81 px/m) | op de lange schilden van de hoekgebouwen: zuid twee kleine hoog en één grotere in het midden; noord één grote | zuid x 4220-5570, noord x 2000-3350, y 2700-4450 |
| HUA 959-3204 (kapplan) | 1:200 (29,5 px/m) | ligging in bovenaanzicht als puntige tekens; aan de perronzijde twee per vleugel (volgens de onderzoeker van de kap) | zie [A5.3](../A_buitenkant/A5_linkervleugel/A5.3_dak.md) |

Werkuitsnede (lokaal, niet in git): `gh_dakkapellen.jpg`.

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| GN8177 | ca. 1930 | spitse dakkapelletjes met makelaar op middenbouw en vleugels | bevestigt de vorm in het peiljaar |
| GN8177 (uitsnede x 2850-3950, y 1050-1950) | ca. 1930 | rechtervleugel: dakkapellen met spits dakje en makelaar | idem |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Breedte voet van het dakje (zijschild middenbouw) | ca. 1,0 m | 3209, 1:50 | B |
| Venster (zijschild middenbouw) | ca. 0,85 x 1,05 m, vier ruitjes | 3209 | B |
| Hoogte van het dakje | ca. 1,05 m, makelaar daarboven ca. 1,4 m | 3209 | B |
| Op de vleugels | kleiner: venstertje ca. 0,5 m breed, onderkant ca. 8,6 m, makelaar tot ca. 11,6 m | 3205 | B |
| Vorm van het dak | ingezwenkt spits, leien; makelaar van ijzer met krullen en knop | 3209, 3205 | A |
| Aantal op het voorschild middenbouw | 2 | 3205 | A |
| Aantal aan het plein, linkervleugel / rechtervleugel | 6 / 5 | 3205 | A |
| Aantal aan het perron per vleugel | 2 | 3204 (onderzoeker kap) | B |

## Waarnemingen

-

## Het model nu

- Code: `dakkapel()` in `bouwlib/geo.py` r. 428: "Kleine dakkapel met puntdak". Het dakje is een rechte
  piramide van vier driehoeken; bij detail 2 een dunne staaf als makelaar.
- Aangeroepen in `station.py`: `middenbouw()` r. 133-142 (`dakkapellen_x_m`, `zijdakkapellen_y_m`),
  `vleugel()` r. 259-260 (`dakkapellen_x_m`), `paviljoen()` r. 351-357
  (`dakkapel_zij_groot_diepte_m`, `dakkapellen_zij_diepte_m`), en op de torenspitsen in `toren()`.
- Klopt: aantal en plaats aan het plein (binnen ongeveer 0,4 m volgens de onderzoeker van de kap).
- Wijkt af: recht piramidedakje in plaats van een hoog ingezwenkt spits; geen makelaar met krullen; venster
  zonder roeden.
- Ontbreekt: de dakkapellen aan de perronzijde van de vleugels en op het dwarsdak van de middenbouw.

## Interpretatie

- Het dakje is in bovenaanzicht vierkant of achtkant; de tekening laat beide toe. (C)

## Onderdelen

-

## Open vragen

- Waren de wangen van lood of van zink?
- Hadden de vensters van de dakkapellen op de vleugels roeden, zoals die op 3209?
