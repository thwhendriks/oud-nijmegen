# A2 Middenrisaliet (de ingangspartij)

*G0228 Station › Buitenkant › Middenrisaliet* · issue: nog aan te maken · [terug naar de buitenkant](../README.md)

## Wat het is

Het vooruitspringende middendeel van de voorgevel met de hoofdingang: beneden het tochtportaal met de
deuren en de bordessen, daarboven drie hoge vensters, het ronde venster (de wijzerplaat van de klok) en de
grote topgevel. Erachter loopt het dwarsdak ([A1.1](../A1_middenbouw/A1.1_dwarsdak_dakkapellen.md)) tot een
tweede topgevel aan het perron. Op 3203 heet het portaal "Tocht-portaal".

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3205 | 1:100 (59 px/m) | voorgevel van het risaliet met topgevel, venster, luifel en portaal | x 3700-4450, y 2280-4050 |
| HUA 959-3206 | 1:100 (59 px/m) | risaliet en topgevel aan het perron | x 3610-4260, y 2690-4250 |
| HUA 959-3203 | 1:100 | tochtportaal met penanten en bordessen in plattegrond | zie `z_tochtportaal.jpg` |
| HUA 959-3209 (doorsnede GH) | 1:50 (118 px/m) | de topgevel van opzij: diepte van het voorvlak | zie `3209_c2_x3950_y1900.jpg` |

Werkuitsneden (lokaal, niet in git): `vg_midden.jpg`, `vg_topgevel_detail.jpg`, `pg_midden.jpg`; van de
onderzoeker van de plattegrond `z_tochtportaal.jpg`, `3205_risaliet_x3560_y2450.jpg`, `3209_c2_x3950_y1900.jpg`.

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| GN8177 | ca. 1930 | het risaliet frontaal | controle, ijkpunten |
| GN11218, GN11219 | 1935 | ingang en luifelklok van dichtbij | details (ronde 19) |
| F33027 | 1930 | topgevel van onderaf, met feestversiering | topgevel |
| F45955 | 1930 | middenbouw frontaal | controle |
| F65729 | 1895 | het hoge raam van binnen: twee lichten met kleine rechthoekige ruitjes; ervoor een smal balkon | glasverdeling (W30 in B1.1, W23 in B1.3) |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Breedte | 11,2 m (portaal 11,6 m) | 3203, 3205 | A |
| Diepte | zie [A2.1](A2.1_diepte_en_penanten.md) | | |
| Lijst onder de topgevel | 15,1 m | 3205 (`gebouw.toml`) | B |
| Top metselwerk / bekroning | 22,2 m / 26,1-26,2 m | 3205 | B |

## Waarnemingen

Zie [A2.2](A2.2_topgevel_plein/README.md) (WA1) en [A2.2.1](A2.2_topgevel_plein/A2.2.1_bekroning.md) (WA2).

## Het model nu

- Code: `middenbouw()` in `bouwlib/station.py` r. 160-182 (risaliet, zijwanden, dwarsdak);
  `risalietgevel()` in `bouwlib/topgevel.py` r. 113 (hele voorgevel van het risaliet met topgevel);
  `perronzijde()` r. 400-416 (topgevel aan het perron); `pleinramen.py` (vensters en portaal);
  `uurwerk.py` (wijzerplaat).
- Sleutels: `[middenrisaliet]` in `gebouw.toml` (alle maten van de topgevel, `voorsprong_m` 3,0, `achter`).

## Interpretatie

-

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| A2.1 | Diepte en penanten | [dossier](A2.1_diepte_en_penanten.md) | wijkt af (bovenwerk 0,7-0,8 m te ver naar voren) |
| A2.2 | Topgevel aan het plein | [dossier](A2.2_topgevel_plein/README.md) | grotendeels gedaan |
| A2.2.1 | Bekroning | [dossier](A2.2_topgevel_plein/A2.2.1_bekroning.md) | leeuw als blokken |
| A2.2.2 | Dierfiguren op de schouders | [dossier](A2.2_topgevel_plein/A2.2.2_dierfiguren.md) | als blokken |
| A2.3 | Topgevel aan het perron | [dossier](A2.3_topgevel_perron.md) | wijkt af (getrapt) |
| A2.4 | Rond venster met wijzerplaat | [dossier](A2.4_rond_venster.md) | gedaan (ronde 19, #167) |
| A2.5 | Tochtportaal, deuren en bordessen | [dossier](A2.5_tochtportaal_en_bordessen.md) | gedaan (ronde 19, #167); zie 0.1.3 |

## Open vragen

- Zie de onderdelen.
