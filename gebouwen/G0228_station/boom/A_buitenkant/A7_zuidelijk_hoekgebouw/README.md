# A7 Zuidelijk hoekgebouw (het linkerpaviljoen)

*G0228 Station › Buitenkant › Zuidelijk hoekgebouw* · issue: nog aan te maken · [terug naar de buitenkant](../README.md)

## Wat het is

Het hoekgebouw aan het zuideinde (links gezien vanaf het plein): twee bouwlagen, beneden de wachtkamer 3e
klasse met vier zuilen, boven de woning van de restaurateur. Steil leien dak met een dakhuis en topgevel aan
plein en perron. In de hoek met de vleugel de zuidtoren, met beneden de ingang van de woning. Vrije
eindgevel naar het zuiden.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3205 | 1:100 (59 px/m) | voorgevel met dakhuis en toren; grond op y ca. 4020 | x 550-2150, y 2150-4050 |
| HUA 959-3207 | 1:100, gefotografeerd op 80-81 px/m | zuidelijke eindgevel | x 4220-5570, y 2700-5900 |
| HUA 959-3203 | 1:100 | plattegrond met wachtkamer, trappenhuis en keldertrap | x 540-1550, y 2870-3950 |
| HUA 959-3204 (kapplan) | 1:200 (29,5 px/m) | dak met dakhuizen voor en achter, dakkapellen, toren als cirkel | x 2300-3450, y 3450-4100 |
| HUA 959-3208 | 1:100 | plattegrond van de woning van de restaurateur | zie `3208_woning_restaurateur_x2600_y3700.jpg` |

Werkuitsneden (lokaal, niet in git): `vg_links_paviljoen.jpg`, `vg_zuidtoren_voet.jpg`, `eg_zuid_boven.jpg`,
`kap_zuid.jpg`, `pl_zuidtoren_x950_y3350_x2.png`; van de onderzoeker van de kap `z_kap_pav_zuid.jpg`,
`z_pav_zuid_voor.jpg`, `3205_zuidpav_bg_x600_y3400.jpg`.

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| F33007 | 1930 | hoekgebouw met toren van rechts | silhouet |
| F33189 | 1935 | hoekgebouw van dichtbij, met zonneschermen | voorgevel |
| F91745 | 1939-1941 | van een bovenverdieping links voor: zijgevel en diepte | eindgevel |
| F33104 | 1938 | het hele front van ver | silhouet |
| GN1169-A | 1941 | toren achter het tramhuisje | toren |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Breedte x diepte | 10,5 x 14,9 m, 0,85 m vóór de vleugel | 3203 (`gebouw.toml`) | A |
| Verdiepingsband | 6,05 m | 3205 | B |
| Goot | 12,0-12,2 m | 3205 | B |
| Assen aan het plein | drie | 3205 | A |

## Waarnemingen

-

## Het model nu

- Code: `paviljoen()` in `bouwlib/station.py` r. 276-366, met `vrij` = -1. Sleutels `[linkerpaviljoen]` in
  `gebouw.toml`.
- Terugkerende elementen: [F1](../../F_terugkerend/F1_venster_vleugel_paviljoen.md),
  [F2](../../F_terugkerend/F2_dakkapel.md), [F3](../../F_terugkerend/F3_nokkam.md),
  [F4](../../F_terugkerend/F4_boogjesfries.md), [F5](../../F_terugkerend/F5_topgevel.md),
  [F6](../../F_terugkerend/F6_sierankers.md), [F7](../../F_terugkerend/F7_torenspits.md),
  [F8](../../F_terugkerend/F8_speklagen.md).

## Interpretatie

-

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| A7.1 | Dakhuis met topgevel | [dossier](A7.1_dakhuis.md) | wijkt af (getrapte driehoek) → F5 |
| A7.2 | Zuidtoren | [dossier](A7.2_zuidtoren.md) | gedaan (#58) |
| A7.3 | Maaswerkvenster op de verdieping | [dossier](A7.3_maaswerkvenster.md) | gedaan (#50) |
| A7.4 | Keldertrap met hek | [dossier](A7.4_keldertrap.md) | gedaan (#46) |
| A7.5 | Zuidelijke eindgevel | [dossier](A7.5_eindgevel_zuid.md) | gedaan (#46), wacht op F1, F4, F6 |
| A7.6 | Dak | [dossier](A7.6_dak.md) | deels |

A7.5 en A7.6 zijn nieuw ten opzichte van de eerste inhoudsopgave.

## Open vragen

-
