# A1 Middenbouw

*G0228 Station › Buitenkant › Middenbouw* · issue: nog aan te maken · [terug naar de buitenkant](../README.md)

## Wat het is

Het hoge middendeel van het hoofdgebouw, met binnen de vestibule (de hal, [B1](../../B_binnen/B1_vestibule/README.md)).
Aan het plein drie hoge halvensters aan weerszijden van het middenrisaliet ([A2](../A2_middenrisaliet/README.md)),
rechts de traptoren ([A4](../A4_traptoren/README.md)), onder de halvensters de luifel ([A3](../A3_luifel/README.md)).
Twee steile leien kappen achter elkaar, evenwijdig aan de voorgevel, met een zinken zakgoot ertussen. Dwars
daaroverheen loopt het dak van het risaliet, van topgevel tot topgevel. Dit dossier gaat over de zijvakken en het dak; het risaliet heeft een eigen dossier.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3205 | 1:100 (59 px/m) | voorgevel: zijvakken, goot, voorschild met twee dakkapellen, nokkam, makelaars, links en rechts een stenen dakkapel van opzij | x 3100-5100, y 2150-4050 |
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
| GN8177 | ca. 1930 | middenbouw frontaal: halvensters, voorschild met dakkapellen en kam, stenen dakkapel van opzij | controle; maten zoals gebouwd |
| F33189 | 1935 | zuidelijk zijschild schuin, met twee dakkapellen met topgeveltje | zijschild |
| F93148 | 1932-1944 | middenbouw schuin van rechts | controle |
| KLM-luchtfoto 809779 | 1930-1940 | twee kappen, zakgoot, alle dakkapellen op het zuidvlak | dakvorm en maten zoals gebouwd; standpunt `HUA809779` in `gebouw.toml` |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Breedte x diepte | 30,6 x 15,5 m | 3203 (`gebouw.toml`) | A |
| Goot | 13,2 m | 3205; GN8177 en 809779 geven 13,19 m | A |
| Dakvorm | twee kappen, noklijnen 3,68 en 11,9 m achter de voorgevel, x van -13,4 tot 13,4 | 3204, 3209 GH, 3205, 3206; 809779 | A |
| Nok van de kappen | 18,61 m getekend; 18,92 m op de foto's | 3205, 3206; GN8177 met 809779 | A |
| Zakgoot | bodem 15,8 m, opzij dalend naar 14,7 en 13,65 m; rand 14,7 m, afvoeropening bij de dakvoet | 3209 GH, 3204 | A, de laagste punten B |
| Nok van het dwarsdak | leien tot 22,8 m, loden rand tot 23,08 m, kam tot 23,42 m | 3209 GH, gecorrigeerd voor de scheefstand van het blad; 809779 | A |
| Helling voorkap, achterkap | voor 60, achter 62 graden; binnenschilden 60,6 en 57,8 graden | 3209 GH | A |
| Helling zijschilden | 73,5 graden | 3205, 3209 | A |
| Materiaal | rode baksteen met speklagen ([F8](../../F_terugkerend/F8_speklagen.md)), leien, zink | 3205; `gebouw.toml` | B |

## Waarnemingen

-

## Het model nu

- Code: gevels in `middenbouw()` in `bouwlib/station.py`; het hele dak in `bouwlib/middenbouw_dak.py`. De klasse
  `Dak` geeft de vorm (ook aan `interieur.py` en `ijkpunten.py`), `hoofddak()` en `dwarskap()` bouwen hem.
- Los te gebruiken: `dakkapelletje()` ([F2](../../F_terugkerend/F2_dakkapel.md)), `kammen.nok()` en
  `kammen.makelaar()` ([F3](../../F_terugkerend/F3_nokkam.md)). Goot: `kroonlijst()` ([F4](../../F_terugkerend/F4_boogjesfries.md)).
- Sleutels: `[middenbouw]` in `gebouw.toml`: `hoogte_goot_m`, `hoogte_nok_m`, `kapnok_*`, `dakvoet_m`,
  `binnenschild_graden`, `zakgoot_*`, `kam`, `makelaar_top_m`, `makelaar_x_m`, `dakkapel*`, `stenen_dakkapel.*`; `[middenrisaliet]`:
  `hoogte_dwarsnok_m`, `dwarskam`, `dwarsdakkapellen`.
- Schakelaar `dak_zoals_gebouwd`: staat uit (tekening). Aan volgt het dak de maten van GN8177 en 809779.
- Klopt: omtrek, goot, kappen, zakgoot, dwarsdak, dakkapellen, kam.
- Wijkt af: de goot heeft op 3205 en GH zeshoekige schubben en een boogjesfries (F4); het dakje tussen de middenbouw
  en de traptoren ontbreekt nog ([A4](../A4_traptoren/README.md)).

## Interpretatie

-

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| A1.1 | Dwarsdak met dakkapellen | [dossier](A1.1_dwarsdak_dakkapellen.md) | gebouwd (#40) |
| A1.2 | Zijschilden: stenen dakkapellen met puntfront | [dossier](A1.2_zijschilden_dakkapellen.md) | gebouwd (#40) |
| A1.3 | Zijvakken van de voorgevel: halvensters en benedenzone | [dossier](A1.3_zijvakken_voorgevel.md) | gedaan (#167); zie 0.1.3 |
| A1.4 | Pleindeuren, met de borden GEEN TOEGANG | [dossier](A1.4_pleindeuren.md) | wacht op review (#198) |

A1.3 en A1.4 zijn nieuw ten opzichte van de eerste inhoudsopgave.

## Open vragen

- Dak zoals getekend of zoals gebouwd? De nok ligt op twee foto's 0,3 m hoger dan op 959-3205 en 3206. Voorstel: de
  tekening aanhouden, met de schakelaar `dak_zoals_gebouwd` ernaast. (#40)

**Beantwoord (22-12-2026, #40).** Het dwarsdak loopt in het midden inderdaad dieper door, tot de zakgoot op 15,8 m. De
rand op 4,1 m uit de as is de snijlijn van het dwarsdak met die goot. Er is geen plat op 18,5 m; dat was de loden
nokstrook van twee kappen achter elkaar.
