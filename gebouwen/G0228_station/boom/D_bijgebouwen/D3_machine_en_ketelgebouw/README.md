# D3 Machine- en ketelgebouw

*G0228 Station › Bijgebouwen › Machine- en ketelgebouw* · issue: [#85](https://github.com/thwhendriks/oud-nijmegen/issues/85) · [terug naar de bijgebouwen](../README.md)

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
| F67796 | 1935 | hetzelfde negatief als 809779, kleiner | dateert 809779 op 1935 |
| F93148 | 1932-1944 | plein, rechterhelft, fabrieksschoorsteen | idem |

## Wat we weten

| Gegeven | Waarde | Bron | Betr. |
|---|---|---|---|
| Ligging gebouw | X 94,76..105,22; Y 8,77..28,64 | 959-3215, geplaatst op het stramien van de lage kap (959-3218) | B |
| Ligging schoorsteen | sokkel X 106,36..109,34, hart (107,85; 27,28) | 959-3215 | B |
| Kolenpark | X 105,22..112,0; Y 18,16..28,64 | 959-3215 | B |
| Afstand tot bestelgoederengebouw | 5,45 m tot de hoofdbouw, 3,1 m tot de aanbouw | 959-3213, 959-3215 | B |
| Peil | "Str. 0,80 + P" voor het gebouw, "Str. 1,00 M + P" in het kolenpark; P = bovenkant spoorstaaf = 23,80 + AP | 959-3201 | A |
| Toestand op het blad | bijgewerkt op 11 september 1926 | 959-3215 | A |

De maten uit 959-3201 (1:200) liggen 1,3 m zuidelijker; het stramien van de kap gaat voor. Verder per onderdeel.

## Waarnemingen

| Nr | In kort | Dossier |
|---|---|---|
| WD5 | 959-3215 is op 11 september 1926 bijgewerkt en geeft de toestand van kort voor het peiljaar | [D3.1](D3.1_gebouw.md) |
| WD6 | Schoorsteen met sokkel, siering en kroon | [D3.2](D3.2_schoorsteen.md) |
| WD11-WD14 | Schoorsteen in het peiljaar: hoger, zonder siersband, met banden en roet | [D3.2](D3.2_schoorsteen.md) |
| WD7-WD10 | IJking van de gevels en de plattegrond, toon van het schilderwerk, zonnestand op 809779 | [D3.1](D3.1_gebouw.md) |

## Het model nu

- `gebouw.toml` `[[bouwdeel]]` naam `ketelhuis`; code in `bouwlib/bijgebouwen/ketelhuis.py` (gebouw, aanbouw, kolenpark) en
  `schoorsteen.py`.
- Gebouw, kolenpark en aanbouw volgen 959-3215 (#65). De schoorsteen ook, met wat er volgens de foto's van de jaren dertig aan veranderd is (#66).

## Interpretatie

- Functie (elektriciteit voor het station): uit de opschriften "Machine-lokaal", "Acculaad ruimte" en de
  "Electr. Lantaarn" op 959-3201 (C).

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| D3.1 | Gebouw: ketelhuis en machinelokaal | [dossier](D3.1_gebouw.md) | volgens 959-3215 (#65) |
| D3.2 | Fabrieksschoorsteen | [dossier](D3.2_schoorsteen.md) | volgens 959-3215, staat van het peiljaar (#66) |
| D3.3 | Kolenpark | [dossier](D3.3_kolenpark.md) | volgens 959-3215 (#65) |
| D3.4 | Aanbouw en doorgang | [dossier](D3.4_aanbouw_en_doorgang.md) | volgens 959-3215 (#65) |

## Open vragen

- Welk gebouw staat er op de luchtfoto's ten noorden van het kolenpark? Zie [D3.3](D3.3_kolenpark.md).
