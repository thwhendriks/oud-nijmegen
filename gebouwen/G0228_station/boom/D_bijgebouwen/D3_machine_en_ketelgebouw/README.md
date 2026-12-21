# D3 Machine- en ketelgebouw

*G0228 Station › Bijgebouwen › Machine- en ketelgebouw* · issue: nog aan te maken · [terug naar de bijgebouwen](../README.md)

## Wat het is

Het "Machine- en Ketelgebouw" ten noorden van het bestelgoederengebouw: de stoomketels en machines die
het station van elektrisch licht voorzagen (op het plein stond in 1892 een "Electr. Lantaarn"). Een
langwerpig gebouw met de nok haaks op het perron, aan de perronkant het "Ketel-huis", aan de pleinkant het
"Machine-lokaal". Ernaast een ommuurd "Kolenpark" met de fabrieksschoorsteen, en een lage aanbouw tegen de
zuidzijde.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3215 | 1:100 (59 px/m) | noordelijke zijgevel, perrongevel, zuidelijke zijgevel, voorgevel | x 2750-5500, y 1650-3400 |
| HUA 959-3215 | 1:100 | plattegrond (later overgetekend, zie WD5) en doorsnede A-B | x 2750-5250, y 3450-5150 |
| HUA 959-3215 | 1:50 (118 px/m) | aanzicht van de schoorsteen | x 1950-3250, y 1250-5150 |
| HUA 959-3215 | afwijkend, niet 1:100 | doorsnede van de schoorsteen met wanddikten en "31,10 + P" | x 5050-5650, y 2650-5250 |
| HUA 959-3201 (situatie) | 1:200 (29,5 px/m) | "Ketel-huis", "Machine-lokaal", "Bergplaats", "Kolenpark", schoorsteen | x 6450-7100, y 2240-2880 |

**Meetwaarschuwing 959-3201:** 0,93 graden gedraaid; coördinaten gecorrigeerd volgens de formule in
[D](../README.md).

Werkuitsneden (lokaal, niet in git): `3215_gevels_x2750_y1650.jpg`, `3215_plattegrond_doorsnede_x2750_y3450.jpg`,
`3215_schoorsteen_kroon.jpg`, `3215_schoorsteen_sokkel.jpg`, `3215_schoorsteen_voet_label.jpg`,
`3215_schoorsteen_snede_x5050_y2650.jpg`, `3201_bestel_ketel_x5200_y2100.jpg`.

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| HUA-beeldbank 161887 (KLM 15840) | 1930-1940 | ketelhuis en schoorsteen van noordoost | bestaan in het peiljaar; silhouet schoorsteen |
| HUA-beeldbank 809779 (KLM 15841) | 1930-1940 | schoorsteen boven de perronkap | idem |
| F67796 | 1935 | idem, scherp | idem |
| F93148 | 1932-1944 | plein, rechterhelft, fabrieksschoorsteen | idem |

## Wat we weten

| Gegeven | Waarde | Bron | Betr. |
|---|---|---|---|
| Ligging gebouw | X 93,4..103,9; Y 8,4..28,9 | 959-3201, gecorrigeerd | B |
| Ligging schoorsteen (hart) | (106,5; 27,6) | 959-3201, gecorrigeerd | B |
| Kolenpark | X 103,9..110,4; Y 16,9..28,7 | 959-3201, gecorrigeerd | B |
| Afstand tot bestelgoederengebouw | ca. 5 m | 959-3201, 959-3215 | B |
| Peil | "Str. 0,80 + P" voor het gebouw, "Str. 1,00 M + P" in het kolenpark; P = bovenkant spoorstaaf = 23,80 + AP | 959-3201 | A |

Verder per onderdeel.

## Waarnemingen

| Nr | In kort | Dossier |
|---|---|---|
| WD5 | Plattegrond 959-3215 is later overgetekend | [D3.1](D3.1_gebouw.md) |
| WD6 | Schoorsteen met sokkel, siering en kroon | [D3.2](D3.2_schoorsteen.md) |

## Het model nu

- `gebouw.toml` `[[bouwdeel]]` naam `ketelhuis`: één volume x 94,2..106,2, y 15,8..26,8, goot 5,5, nok 9,0,
  nok langs x; `fabrieksschoorsteen` x 107,3, y 25,0, hoogte 28,0, straal 1,3 naar 0,8.
- Code: `volume()` en `bijgebouw()` in `bouwlib/station.py`.
- Betrouwbaarheid in `gebouw.toml`: C ("hoogten geschat uit de KLM-luchtfoto's; blad 959-3215 is nog niet
  gemeten").
- Wijkt af: zie de onderdelen. Het gebouw is half zo diep als getekend en de nok ligt in de verkeerde
  richting; kolenpark en aanbouw ontbreken; de schoorsteen is 2,6 m te laag en heeft de verkeerde vorm.

## Interpretatie

- Functie (elektriciteit voor het station): uit de opschriften "Machine-lokaal", "Acculaad ruimte" en de
  "Electr. Lantaarn" op 959-3201 (C).

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| D3.1 | Gebouw: ketelhuis en machinelokaal | [dossier](D3.1_gebouw.md) | wijkt sterk af |
| D3.2 | Fabrieksschoorsteen | [dossier](D3.2_schoorsteen.md) | wijkt af (hoogte, vorm) |
| D3.3 | Kolenpark | [dossier](D3.3_kolenpark.md) | ontbreekt |
| D3.4 | Aanbouw en doorgang | [dossier](D3.4_aanbouw_en_doorgang.md) | ontbreekt |

## Open vragen

- Wanneer is de plattegrond van 959-3215 overgetekend, en zag het gebouw er in 1935-1939 van buiten nog
  zo uit als in 1892?
