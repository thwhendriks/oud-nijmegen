# F3 Nokkam met makelaars

*G0228 Station › Terugkerende elementen › Nokkam met makelaars* · issue: nog aan te maken ·
[terug naar de terugkerende elementen](README.md)

## Wat het is

De ijzeren sierkam op de nokken van alle leien daken: een lijst met een doorlopende rij gietijzeren
bloemmotieven (klaverblad of lelie), en aan de nokeinden hoge makelaars met krullen en een knop. De
tekening noemt hem niet; in het model heet hij `nokkam`.

Komt voor in: [A1](../A_buitenkant/A1_middenbouw/README.md) (hoofddak en dwarsdak),
[A5.3](../A_buitenkant/A5_linkervleugel/A5.3_dak.md), [A6.3](../A_buitenkant/A6_rechtervleugel/A6.3_dak.md),
[A7.6](../A_buitenkant/A7_zuidelijk_hoekgebouw/A7.6_dak.md), [A8.5](../A_buitenkant/A8_noordelijk_hoekgebouw/A8.5_dak.md).

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3205 | 1:100 (59 px/m) | kam op de nok van middenbouw en vleugels; hoge makelaars op de nokeinden van de middenbouw | middenbouw x 3100-5100, y 2150-3200; linkervleugel x 1400-3300, y 3300-3450 |
| HUA 959-3209 (doorsnede GH) | 1:50 (118 px/m) | kam op de nok van het dwarsdak, van opzij | zie de uitsneden van de onderzoeker van de kap: `3209_c1_x2450_y1900.jpg`, `3209_c2_x3950_y1900.jpg` (lokaal, niet in git) |
| HUA 959-3207 | 1:100 (80-81 px/m) | kam op de nok van de hoekgebouwen | x 2000-3350 en x 4220-5570, y 3200-3400 |

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| GN8177 | ca. 1930 | fijne kam op middenbouw en vleugels, makelaars op de nokeinden | bevestigt dat de kam er in het peiljaar nog was |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Hoogte van de kam | ca. 0,35-0,45 m | 3205 (vleugel) | B |
| Motief | rij staande bloemmotieven (klaverblad of lelie) op een lijst, steek ca. 0,3-0,4 m | 3205, 3207 | B |
| Makelaars op de nokeinden van de middenbouw | ca. 1,5-1,8 m hoog, met krullen | 3205 | B |
| Materiaal | gietijzer | gebruikelijk; niet op de tekening vermeld | C |

## Waarnemingen

-

## Het model nu

- Code: `nokkam()` in `bouwlib/geo.py` r. 398: "een lijst met punten", standaard 0,4 m hoog met een
  steek van 0,4 m; alleen bij detail 2. Aangeroepen in `station.py` r. 127-128 (middenbouw), r. 182
  (dwarsdak), r. 255 (vleugels, 0,35 m), r. 319 (hoekgebouwen). Makelaars op de nokeinden van de
  middenbouw: `pinakel(... "gietijzer", bol=False)` r. 143-144, 1,1 m.
- Klopt: plaats en hoogte.
- Wijkt af: zaagtanden in plaats van bloemmotieven; de makelaars zijn kale piramides zonder krullen en
  ongeveer 0,5 m lager.

## Interpretatie

- Het precieze motief is op 1:100 niet scherp. Het lijkt op een klaverblad op een steel. (C)

## Onderdelen

-

## Open vragen

- Kleur: zwart, donkergroen of deels verguld? Zie 0.3.
