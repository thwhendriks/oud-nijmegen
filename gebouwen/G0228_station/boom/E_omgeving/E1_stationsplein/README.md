# E1 Stationsplein (voorplein, trottoir, rijbanen)

*G0228 Station › Omgeving › Stationsplein* · issue: nog aan te maken · [terug naar de omgeving](../README.md)

## Wat het is

Het plein direct voor het station, tussen de gevel en de straten (op 959-3201 "Voorplein"; op de kaart van
1946 "Stations Plein"). Dit dossier gaat over de vloer van het plein: het geplaveide voorplein, het trottoir
langs de gevel en de rijbanen met hun bestrating. Plantsoenen, eilanden, tram en straatmeubilair staan in
E2 tot en met E5.

## Tekeningen

| Blad of kaart | Schaal | Wat | Uitsnede |
|---|---|---|---|
| HUA 959-3201 | 1:200 | trottoir langs de gevel met banden en peilen, bordessen, "Klinkerbestrating", "Kei-bestrating" | x 1800-6200, y 2650-3350 (langs de gevel); x 700-5600, y 2650-4550 (plein) |
| SS-schaaltekening 1919 | 1:2000 | geen bestrating; sporen en keerlus (E4) | - |
| Luchtfoto 1936 | 0,2466 m/px | licht geplaveid voorplein met afgeronde hoeken | x 1100-1600, y 950-1550 |
| Verwoestingskaart 1946 | 1:1250 | het plein als open vlak; alleen eilanden en plantsoen getekend | x 1500-2300, y 1150-2300 |

Meetwaarschuwing 959-3201: 0,93 graden gedraaid; coördinaten gecorrigeerd (formule in [E](../README.md)).

## Foto's

GN8177, GN8178, GN285 (ca. 1930), F33007 (1930), F67796 (1935), KLM 809779 en 161887 (1930-1940). Zie
[E](../README.md) en de onderdelen.

## Wat we weten

Zie de onderdelen. Samengevat: in 1892 een trottoir langs de gevel en daarvoor klinkers en keien; in de
jaren dertig een geplaveid voorplein voor de middenbouw tot Y ≈ −28 à −35, met rijbanen langs de vleugels.

## Waarnemingen

WE1 en WE2: zie [E1.1](E1.1_voorplein.md).

## Het model nu

- `bouw_omgeving()` in `bouwlib/omgeving.py`: één vlak `kassei` over het hele plein; `stoepen` langs de
  vleugels via `eiland()` (0,13 m hoog, materiaal `trottoir`, rand `trottoirband`); een ovaal eiland
  (`_veelhoek_eiland`, superellips met macht 2,6) op x −4,56 ± 28,5, y −32,49 ± 14,82.
- Het ovale eiland is de benadering van het voorplein uit GN8177, ingemeten met de oude schaal en daarna met
  1,14 vermenigvuldigd. Tussen stoep en eiland ligt in het model een strook keien van ca. 15 m.

## Interpretatie

-

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| E1.1 | Voorplein (jaren dertig) | [dossier](E1.1_voorplein.md) | wijkt sterk af |
| E1.2 | Trottoir en banden langs de gevel | [dossier](E1.2_trottoir_langs_de_gevel.md) | deels |
| E1.3 | Rijbanen en bestrating | [dossier](E1.3_rijbanen_en_bestrating.md) | wijkt af |

## Open vragen

- Zie de onderdelen.
