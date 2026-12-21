# C3 Sporen

*G0228 Station › Perron › Sporen* · issue: nog aan te maken · [terug naar het perron](../README.md)

## Wat het is

De spoorbaan tussen en naast de perrons: drie sporen tussen hoofdperron en middenperron, één spoor aan de
buitenkant van het middenperron, en de as van de doorgaande spoorweg ("As van den spoorweg",
Maastricht–Arnhem). Op de situatiebladen staan ook wissels en waterkranen.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3216 (blad 1) | 1:200 | spoorassen met maatcijfers: 1,58, 4,50, 4,50, 1,58, en 1,58 en 4,00 aan de buitenkant van het middenperron; waterkranen | x 2350-4750, y 1950-3450 (`3216_westdeel.jpg`, lokaal, niet in git) |
| HUA 959-3217 (blad 2) | 1:200 | sporen langs de hal, kruiswissels, maatcijfers 4,00, 1,58, 4,50 | x 1950-6250, y 2000-3900 (`3217_zuidhelft.jpg`, `3217_noordhelft.jpg`) |
| HUA 959-3218 (blad 3) | 1:200 | sporen noord, twee waterkranen | klein bekeken |
| HUA 959-3221 FF, DD, EE | 1:50 | spoorstaaf en ballastbed in doorsnede; "Peil bovenk^t spoorstaaf"; vrijeruimteprofiel | `3221_FF_rechts.jpg`, `3221_DD.jpg` |

## Foto's

| Foto | Jaar | Wat | Gebruik |
|---|---|---|---|
| HUA-beeldbank 809779 | 1930-1940 | het emplacement met veel sporen, treinen en wagons | aantal sporen ter controle; niet geteld |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Spoor 1 (langs het hoofdperron) | 1,58 m uit de rand; y 38,95 | 959-3221 FF, 3216 | A |
| Spoor 2 en 3 | elk 4,50 m verder; y 43,45 en 47,95 | 3216, 3217 | A |
| Rand middenperron | 1,58 m voorbij spoor 3; y 49,53 | 3216, 3217 | A |
| Spoor 4 (buitenkant middenperron) | 1,58 m uit de rand; y 67,05 | 3216 | A |
| As van de spoorweg | 4,00 m verder; y 71,05 | 3216, 3217 | A |
| Bovenkant spoorstaaf | peil 0; model z −0,55 (perron 0,70) of −0,85 (perron 0,40) | 3221 | A (z: C, 0.1.4) |
| Eilanddeel zuid | ook aan de landkant een spoor | 959-3221 DD, 3216 | A |
| Waterkranen | twee op blad 1, twee op blad 3, tussen de sporen | 3216, 3218 | A (plaats B) |

## Waarnemingen

-

## Het model nu

Ontbreekt. Er zijn geen spoorstaven, dwarsliggers of ballast. `bouwlib/omgeving.py` heeft alleen
tramsporen op het plein.

## Interpretatie

- Normaalspoor (1,435 m), houten dwarsliggers en ballast: gangbaar, niet gemeten (C).

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| C3.1 | Waterkranen | nog geen dossier; 3216, 3218; bronnen voor de vorm nodig | ontbreekt |

## Open vragen

- Hoeveel sporen en wissels lagen er in 1935-1939? Luchtfoto 809779 en 161887 tellen.
- Welke vorm hadden de waterkranen?
