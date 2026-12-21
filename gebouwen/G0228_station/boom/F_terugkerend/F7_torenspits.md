# F7 Ingezwenkte torenspits

*G0228 Station › Terugkerende elementen › Ingezwenkte torenspits* · issue: nog aan te maken ·
[terug naar de terugkerende elementen](README.md)

## Wat het is

De leien spits van de drie torens: in het bovenste deel recht, in het onderste deel naar buiten gebogen
(ingezwenkt), zodat de voet als een klok over de muur uitsteekt. Bovenop een ijzeren bekroning (bol, krans
of rozet, makelaar, bij de traptoren een windvaan). Op de spits van de traptoren staan dakkapelletjes met
spitsjes.

| Toren | Dossier | Plattegrond van de spits |
|---|---|---|
| Traptoren | [A4.3](../A_buitenkant/A4_traptoren/A4.3_spits.md) | achtkant (graatlijnen op 3205; achtkante schacht op 3203) |
| Zuidtoren | [A7.2](../A_buitenkant/A7_zuidelijk_hoekgebouw/A7.2_zuidtoren.md) | rond (geen graatlijnen op 3205; cirkel op 3204) |
| Noordtoren | [A8.2](../A_buitenkant/A8_noordelijk_hoekgebouw/A8.2_noordtoren.md) | onzeker: één graatlijn op 3207, cirkel op 3204 |

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3205 | 1:100 (59 px/m) | spits van de traptoren met dakkapelletjes, spitsjes en windvaan | x 4800-5200, y 2100-3000 |
| HUA 959-3205 | 1:100 | spits van de zuidtoren | x 1200-1500, y 2400-3100 |
| HUA 959-3205 | 1:100 | spits van de noordtoren | x 7150-7400, y 2390-3010 |
| HUA 959-3207 | 1:100 (80-81 px/m) | spits van de noordtoren, recht van opzij | x 2300-2650, y 2700-3520 |
| HUA 959-3206 | 1:100 (59 px/m) | spits van de traptoren aan het perron | x 2800-3100, y 2400-3450 |

Werkuitsneden (lokaal, niet in git): `vg_traptoren.jpg`, `vg_links_paviljoen.jpg`, `vg_rechts_paviljoen.jpg`,
`eg_noord_boven.jpg`.

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| GN8177 (uitsnede x 2450-2950, y 400-1800) | ca. 1930 | traptoren: sterk ingezwenkte voet, dakkapelletjes met spitsjes, bekroning met windvaan | bevestigt de vorm in het peiljaar |
| F33007 | 1930 | zuidtoren en traptoren van opzij; de zuidelijke spits lijkt minder sterk ingezwenkt | controle |
| KLM-luchtfoto 809779 | 1930-1940 | traptoren met facetten; zuidtoren rond met kegel (volgens de onderzoeker van de kap) | plattegrond van de spits |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Vorm | onderste deel ingezwenkt over ca. 1,5-2 m hoogte; daarboven recht | 3205, 3207 | A |
| Overstek van de voet over de muur | ca. 0,25-0,3 m rondom | 3205 | B |
| Zuidtoren: breedte boven het ingezwenkte deel / bij de voet | ca. 2,4 m / ca. 3,6-3,7 m | 3205 | B |
| Dakvoet traptoren / zuidtoren / noordtoren | 17,3 / 16,0 / 15,9-16,8 m | zie de torendossiers | B |
| Bekroning | ijzer: bol, krans of rozet, makelaar; traptoren met windvaan | 3205, GN8177 | A |

## Waarnemingen

| Nr | Wat | Plek | Waarom | Peiljaar |
|---|---|---|---|---|
| WA3 | De spits van de traptoren buigt onderaan sterk naar buiten; er staan dakkapelletjes met spitsjes op | GN8177, x 2450-2950, y 400-1800 | het hoogste silhouet aan het plein | 1930 gelijk aan 1892 |

## Het model nu

- Code: `toren()` in `bouwlib/geo.py` r. 444. De spits is één rechte kegel:
  `B.ring(dak, cx, cy, rb + 0.25, z_goot, 0.0, z_spits, seg)` (r. 451), met 16 segmenten. Bovenop een
  gietijzeren paal met twee loden kegeltjes en een plat vaantje (r. 482-486). Vier dakkapelletjes op 22
  procent van de spitshoogte (r. 487-492; het commentaar zegt "twee").
- Sleutels: `[traptoren]` (`hoogte_goot_m`, `hoogte_spits_m`, `hoogte_top_m`), `[linkerpaviljoen].toren`,
  `[rechterpaviljoen].toren` in `gebouw.toml`.
- Klopt: hoogten van dakvoet en top binnen ongeveer 1 m (zie de torendossiers); overstek 0,25 m.
- Wijkt af: rechte kegel zonder inzwenking; rond (16-hoek) ook waar de tekening een achtkant toont; bekroning
  als vlaggetje in plaats van bol, krans en windvaan.

## Interpretatie

- De inzwenking is op alle drie de torens getekend; dat ze op F33007 bij de zuidtoren minder lijkt, ligt
  waarschijnlijk aan de hoek en de scherpte van de foto. (C)

## Onderdelen

-

## Open vragen

- Achtkant of rond, per toren: zie beslispunt 0.1.2 en de torendossiers.
- Kleur en materiaal van de bekroning (verguld?): zie 0.3.
