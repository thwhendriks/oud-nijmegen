# F2 Dakkapel met spitsdakje

*G0228 Station › Terugkerende elementen › Dakkapel met spitsdakje* · issue: #51 ·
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

Hoogten zijn boven de dakvoet (de onderrand van het dakje), tenzij anders vermeld.

| Gegeven | Groot | Klein | Bron | Betrouwbaarheid |
|---|---|---|---|---|
| Vorm van het dakje | halve achthoek, voorvlak ca. 0,44 m breed, ingezwenkt | idem | 3209, 3205, 3207, F65727 | A |
| Breedte aan de dakvoet | 1,06 m | 0,83 m | 3209 | A |
| Loden kegel | van 0,97 tot 1,31 m, van voren vanaf 0,81 m | van 0,8 tot 1,05 m, van voren vanaf 0,67 m | 3209, top naar F65727 | B |
| Kronen van krullen | op 1,41 en 1,81 m, uitslag 0,155 en 0,115 m | op 1,15 m, uitslag 0,165 m | 3209, bijgesteld naar F65727 en GN8177 | B |
| Punt van de makelaar | 2,21 m (GH: 2,49 m) | 1,82 m (GH: 1,84 m) | F65727, GN8177 | B |
| Van dorpel tot dakvoet | 1,22 tot 1,26 m; vleugels 1,05 m | 1,0 tot 1,04 m | 3209, 3207, 3205 | A |
| Glas | middenbouw 0,47 x 0,81 m, vier ruitjes; vleugels 0,40 x 0,74 m zonder roeden | 0,29 x 0,60 m, zonder roeden | 3209, 3205, 3207 | A |
| Hart van het spits | 0,08 m voor het voorvlak (GH: 0,06 m erachter); hoekgebouwen 0,06 m ervoor | idem | F65727, GN8177; hoekgebouwen 3205 | B |
| Wangen | leien | leien | F65727, F65726, GN8177, GN8178 | A |

| Aantal | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Voorschild van de middenbouw | 2 | 3205 | A |
| Aan het plein, linkervleugel / rechtervleugel | 6 / 5 | 3205 | A |
| Aan het perron, per vleugel | 2 | 3204 | B |

## Waarnemingen

- 23-12-2026: F65727 toont beide uitvoeringen van dichtbij. De lijst onder het dakje is donker en van onderen dicht; de leien lopen in rechte lagen om de
  achthoek heen. De nok achter de kegel loopt vlak tot in het schild.
- 23-12-2026: op F65727 staan de twee dakkapellen van het voorschild op x -10,4 en 10,3; 3205 tekent ze op -10,13 en 10,09. GN8177 geeft -10,4 en 10,13.
- 23-12-2026: onder de dorpel van de dakkapellen op de vleugels is op GN8177 een lichter vak leien te zien, de borstwering; op F65726 alleen de naden ervan.

## Het model nu

- Code: `dakkapelletje()` in `bouwlib/dakkapel.py`; de vorm staat in `gebouw.toml` onder `dakkapel_vorm.groot` en `dakkapel_vorm.klein`.
- Aangeroepen in `middenbouw_dak.py` (voorschild, achterschild, zijschilden en dwarsdak) en in `station.py` (vleugels en hoekgebouwen).
- Webversie: een eenvoudige vorm van 216 tot 280 driehoeken, op de vleugels 89.
- Wijkt af: de plaats op het voorschild volgt de tekening, niet de foto.
- De torenspitsen hebben een eigen, kleinere uitvoering ([F7](F7_torenspits.md)).

## Interpretatie

- Twee kronen horen bij de grote uitvoering, een bij de kleine. Zo staat het op 3209 en 3207, en F65727 bevestigt het. (A)

## Onderdelen

-

## Open vragen

- De kleur van het houtwerk is niet bekend. De foto's tonen lichte stijlen en een donker raam en donkere lijst.

Beantwoord (#51): de wangen zijn van leien, en de vensters op de vleugels hebben geen roeden.
