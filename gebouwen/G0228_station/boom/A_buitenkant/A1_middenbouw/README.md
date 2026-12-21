# A1 Middenbouw

*G0228 Station › Buitenkant › Middenbouw* · issue: nog aan te maken · [terug naar de buitenkant](../README.md)

## Wat het is

Het hoge middendeel van het hoofdgebouw, met binnen de vestibule (de hal, [B1](../../B_binnen/B1_vestibule/README.md)).
Aan het plein drie hoge halvensters aan weerszijden van het middenrisaliet ([A2](../A2_middenrisaliet/README.md)),
rechts de traptoren ([A4](../A4_traptoren/README.md)), onder de halvensters de luifel ([A3](../A3_luifel/README.md)).
Steil leien schilddak met een plat van zink, met dwars daaroverheen het dak van het risaliet, van topgevel
tot topgevel. Dit dossier gaat over de zijvakken en het dak; het risaliet heeft een eigen dossier.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3205 | 1:100 (59 px/m) | voorgevel: zijvakken, goot, voorschild met twee dakkapellen, nokkam, makelaars, schoorsteen links | x 3100-5100, y 2150-4050 |
| HUA 959-3206 | 1:100 (59 px/m) | perrongevel van de middenbouw | x 2800-4900, y 2400-4250 |
| HUA 959-3209 (doorsnede GH) | 1:50 (118 px/m) | zijkant van de middenbouw achter de snede: zijschild met dakkapellen, dwarsdak met dakkapellen en kam | x 2450-5000, y 1900-3300 |
| HUA 959-3204 (kapplan) | 1:200 (29,5 px/m) | dakvlakken, dwarsdak met kilkepers, dakkapellen | zie `z_kap_midden.jpg` |
| HUA 959-3203 | 1:100 | omtrek | x 3118-4857, y 2955-3798 |

Werkuitsneden (lokaal, niet in git): `vg_midden.jpg`, `pg_midden.jpg`, `gh_dakkapellen.jpg`; van de
onderzoeker van de kap `z_kap_midden.jpg`, `3209_c1_x2450_y1900.jpg`, `3209_c2_x3950_y1900.jpg`,
`3205_middenbouw_bg_x3100_y3450.jpg`.

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| GN8177 | ca. 1930 | middenbouw frontaal: halvensters, voorschild met dakkapellen en kam, schoorsteen | controle |
| F33189 | 1935 | zuidelijk zijschild schuin, met twee dakkapellen met topgeveltje | zijschild |
| F93148 | 1932-1944 | middenbouw schuin van rechts | controle |
| KLM-luchtfoto 809779 | 1930-1940 | dakvorm met het dwarsdak | dakvorm |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Breedte x diepte | 30,6 x 15,5 m | 3203 (`gebouw.toml`) | A |
| Goot | 12,9-13,0 m (voorgevel); 12,7 m (doorsnede GH) | 3205; 3209 (onderzoeker kap) | B |
| Knik naar het plat | 18,5 m | 3205, 3209 | B |
| Nok van het dwarsdak | 22,2 m | 3209 (onderzoeker kap); model 22,3 | B |
| Helling voor- en achterschild | ca. 60 graden | 3209, `gebouw.toml` | B |
| Helling zijschilden | ca. 71-74 graden (uitslag 1,6-1,9 m) | 3209 (onderzoeker kap) | B |
| Materiaal | rode baksteen met speklagen ([F8](../../F_terugkerend/F8_speklagen.md)), leien, zink | 3205; `gebouw.toml` | B |

## Waarnemingen

-

## Het model nu

- Code: `middenbouw()` in `bouwlib/station.py` r. 74-186. Dak: `schilddak()` (r. 120) met daarover het
  dwarsdak (r. 174-182); nokkam r. 127-128 en 182 ([F3](../../F_terugkerend/F3_nokkam.md)); dakkapellen
  r. 133-142 ([F2](../../F_terugkerend/F2_dakkapel.md)); goot `kroonlijst()` r. 106-107 ([F4](../../F_terugkerend/F4_boogjesfries.md)).
- Sleutels: `[middenbouw]` in `gebouw.toml`: `hoogte_goot_m` 12,9, `hoogte_nok_m` 18,5, `dakhelling_graden` 60,
  `dakhelling_zij_graden` 68, `dakkapellen_x_m`, `zijdakkapellen_y_m`, `schoorstenen`; `[middenrisaliet]`
  `hoogte_dwarsnok_m` 22,3.
- Klopt: omtrek, goot, knik, dwarsdak.
- Wijkt af: zijschilden 68 graden tegen ca. 71-74; dakkapellen (zie A1.1 en A1.2); kam en goot (F3, F4).

## Interpretatie

-

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| A1.1 | Dwarsdak met dakkapellen | [dossier](A1.1_dwarsdak_dakkapellen.md) | dakkapellen ontbreken |
| A1.2 | Zijschilden: stenen dakkapellen met puntfront | [dossier](A1.2_zijschilden_dakkapellen.md) | vereenvoudigd |
| A1.3 | Zijvakken van de voorgevel: halvensters en benedenzone | [dossier](A1.3_zijvakken_voorgevel.md) | grotendeels gedaan; zie 0.1.3 |

A1.3 is nieuw ten opzichte van de eerste inhoudsopgave.

## Open vragen

- Loopt het dwarsdak in het midden dieper door dan de knik op 18,5 m? Op het kapplan ligt de rand 4,1 m uit
  de as, in het model 2,9 m; in doorsnede GH staat een dakkapel op 15,8-16,8 m. Er loopt een naad door de
  scan van GH rond 15 m. (onderzoeker kap)
