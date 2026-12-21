# A4 Traptoren

*G0228 Station › Buitenkant › Traptoren* · issue: nog aan te maken · [terug naar de buitenkant](../README.md)

## Wat het is

De slanke toren op de noordelijke voorhoek van de middenbouw, rechts naast het risaliet gezien vanaf het
plein. Binnen een wenteltrap; buiten een achtkante schacht met smalle trapvensters, een boogjesrand,
daarboven een open klokverdieping en een ingezwenkte leien spits met dakkapelletjes en een ijzeren bekroning
met windvaan. Het hoogste punt van het gebouw (ca. 29-30 m).

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3203 | 1:100 (59 px/m) | plattegrond: buitenkant achtkant, binnen een rond trappenhuis met wenteltrap; half voor de gevel van de middenbouw | x 4700-5100, y 3550-3950 |
| HUA 959-3205 | 1:100 | de hele toren van voren | x 4800-5700, y 2100-4000 |
| HUA 959-3206 | 1:100 (59 px/m) | de toren van het perron uit | x 2800-3100, y 2400-4250 |
| HUA 959-3204 (kapplan) | 1:200 (29,5 px/m) | de toren als cirkel | zie `3204_c2_x3950_y3000.jpg` |

Werkuitsneden (lokaal, niet in git): `pl_traptoren_x4700_y3550_x3.png`, `vg_traptoren.jpg`, `pg_midden.jpg`;
van de onderzoeker van de kap `3205_traptoren_x4800_y2200.jpg`, `3204_c2_x3950_y3000.jpg`.

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| GN8177 (uitsnede x 2450-2950, y 400-1800) | ca. 1930 | de hele toren scherp: banden, boogjesrand, lancetten, ingezwenkte spits, dakkapelletjes, windvaan | vorm en peiljaar |
| F33007 | 1930 | de toren schuin | ijkpunten (dakvoet, windvaan) |
| GN44447 | 1930 volgens het archief, vermoedelijk ouder | idem, onscherp | ijkpunten |
| KLM-luchtfoto 809779 | 1930-1940 | de toren van boven, met facetten | plattegrond |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Plattegrond buitenkant | achtkant, ca. 2,6 m over de vlakken, voorvlak ca. 1,0 m | 3203 | B |
| Plattegrond binnen | rond trappenhuis met wenteltrap | 3203 | A |
| Hart | x 15,85 m | 3203 (onderzoeker plattegrond) | B |
| Hoogten | zie de onderdelen | | |

## Waarnemingen

| Nr | Wat | Plek | Waarom | Peiljaar |
|---|---|---|---|---|
| WA3 | Sterk ingezwenkte spits met dakkapelletjes; zie [A4.3](A4.3_spits.md) | GN8177 | hoogste silhouet | 1930 |
| WA13 | De toren toont facetten op de luchtfoto; de zuidelijke toren is daar rond (onderzoeker kap) | KLM 809779 | rond of achtkant | 1930-1940 |

## Het model nu

- Code: `toren()` in `bouwlib/geo.py` r. 444, aangeroepen in `middenbouw()` (`bouwlib/station.py` r. 186).
- Sleutels `[traptoren]` in `gebouw.toml`: `x_m` 16,2, `y_m` 0,05, `straal_m` 1,15, `straal_boven_m` 1,35,
  `hoogte_kraag_m` 14,1, `hoogte_goot_m` 17,6, `hoogte_spits_m` 25,1, `hoogte_top_m` 29,0.
- Twee hoogten zijn naar de foto's bijgesteld: dakvoet 17,3 → 17,6 m en windvaan 29,8 → 29,0 m (logboek ronde 12 en 14).
- Wijkt af: rond (16 segmenten) in plaats van achtkant; hart 0,35 m verder naar rechts; zie verder de onderdelen.

## Interpretatie

-

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| A4.1 | Schacht met trapvensters | [dossier](A4.1_schacht.md) | wijkt af |
| A4.2 | Klokverdieping met boogjesrand | [dossier](A4.2_klokverdieping.md) | ontbreekt |
| A4.3 | Spits | [dossier](A4.3_spits.md) | wijkt af (rechte kegel) → F7 |
| A4.4 | Bekroning en windvaan | [dossier](A4.4_bekroning.md) | vereenvoudigd |

A4.1 tot en met A4.4 zijn nieuw ten opzichte van de eerste inhoudsopgave.

## Open vragen

- Beslispunt 0.1.2, rond of achtkant: 3203 (buitenkant), 3205 (graatlijnen op de spits, schuin vlak langs de
  schacht), de luchtfoto en de onderzoeker van de kap wijzen op achtkant. Alleen het kapplan 3204 tekent een
  cirkel, en het model is rond.
