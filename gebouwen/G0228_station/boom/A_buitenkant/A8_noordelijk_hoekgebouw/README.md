# A8 Noordelijk hoekgebouw (het rechterpaviljoen)

*G0228 Station › Buitenkant › Noordelijk hoekgebouw* · issue: nog aan te maken · [terug naar de buitenkant](../README.md)

## Wat het is

Het hoekgebouw aan het noordeinde (rechts gezien vanaf het plein): twee bouwlagen, beneden het sorteerlokaal
van de post, boven de woning van een spoorwegbeambte. Als het zuidelijke hoekgebouw ([A7](../A7_zuidelijk_hoekgebouw/README.md)),
maar de toren staat halverwege de noordelijke eindgevel, op een vierkante trapuitbouw. De "eindbouw" is
de strook langs de noordelijke eindgevel binnen dit hoekgebouw (3203): aan het plein een portaal met de
ingang van de woning ("Ing. W."), dan de trap met de uitbouw, dan een portaal met een deur naar het noorden,
en aan het perron de kamer van de postconducteurs.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3205 | 1:100 (59 px/m) | voorgevel met dakhuis en toren aan de rechterkant; grond op y ca. 3990 | x 6550-7850, y 2250-4150 |
| HUA 959-3207 | 1:100, gefotografeerd op 80-81 px/m | noordelijke eindgevel met de toren; grond op y ca. 4795 | x 2000-3350, y 2700-5900 |
| HUA 959-3208 | 1:100 (59 px/m) | doorsnede NO door het hoekgebouw met de toren; woning op de verdieping | zie `3208_NO_x2580_y1550.jpg`, `3208_woning_beambte_x4250_y3700.jpg` |
| HUA 959-3204 (kapplan) | 1:200 (29,5 px/m) | dak, dakhuizen, toren als cirkel halverwege de eindgevel | zie `z_kap_pav_noord.jpg` |
| HUA 959-3203 | 1:100 | plattegrond: sorteerlokaal, portalen, trap met uitbouw ("Ing. W.", "Post conducteurs") | x 6550-7350, y 2800-3850 |

Werkuitsneden (lokaal, niet in git): `pl_noordeinde_x6550_y2800.png`, `vg_rechts_paviljoen.jpg`, `eg_noord_boven.jpg`, `eg_noord_onder.jpg`,
`eg_noordtoren_strook_x2300_y3400.png`; van de onderzoeker van de kap `z_NO_toren_boven.jpg`, `z_NO_voet.jpg`,
`z_kap_pav_noord.jpg`, `z_vg_noordpav_goot.jpg`, `z_vg_noordpav_voet.jpg`, `3205_noordpaviljoen_x6500_y2300.jpg`.

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| GN8177 (uitsnede x 2850-3950, y 1050-1950) | ca. 1930 | het hoekgebouw rechts: dakhuis met pinakel, twee hoge gebande schoorstenen, dakkapellen | dak en schoorstenen |
| F93148 | 1932-1944 | het hoekgebouw met torentje en schoorstenen | de enige goede foto van dit hoekgebouw |
| KLM-luchtfoto 809779 | 1930-1940 | ronde toren met kegelspits aan de noordkant | plattegrond van de toren |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Breedte x diepte | 10,5 x 14,9 m | 3203 (`gebouw.toml`) | A |
| Goot | 12,0 m (voorgevel); ca. 11,5-11,7 m (3207) | 3205; 3207 | B |
| Toren | halverwege de noordelijke eindgevel, hart op de eindmuur | 3203, 3204, 3207 | A |

## Waarnemingen

| Nr | In kort | Dossier |
|---|---|---|
| WA8 | twee hoge gebande schoorstenen op dit hoekgebouw | [A8.3](A8.3_schoorsteen.md) |
| WA26 | gat met staafjes in het middelste lancet van het maaswerkvenster | [A7.3](../A7_zuidelijk_hoekgebouw/A7.3_maaswerkvenster.md) |
| WA23, WA24, WA25 | toren: later venster, klokverdieping en bekroning anders dan getekend | [A8.2](A8.2_noordtoren.md) |

## Het model nu

- Code: `paviljoen()` in `bouwlib/station.py` r. 276-366, met `vrij` = +1. Sleutels `[rechterpaviljoen]`.
- Terugkerende elementen: als [A7](../A7_zuidelijk_hoekgebouw/README.md).

## Interpretatie

-

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| A8.1 | Dakhuis met topgevel | [dossier](A8.1_dakhuis.md) | wijkt af (getrapte driehoek) → F5 |
| A8.2 | Noordtoren | [dossier](A8.2_noordtoren.md) | gedaan (#59) |
| A8.3 | Schoorsteen op de nok | [dossier](A8.3_schoorsteen.md) | deels |
| A8.4 | Noordelijke eindgevel | [dossier](A8.4_eindgevel_noord.md) | gedaan (#89), wacht op F1, F4, F6 |
| A8.5 | Dak | [dossier](A8.5_dak.md) | als A7.6 |

A8.4 en A8.5 zijn nieuw ten opzichte van de eerste inhoudsopgave. Het maaswerkvenster op de verdieping is
gelijk aan dat van het zuidelijke hoekgebouw en gebouwd in #50: zie [A7.3](../A7_zuidelijk_hoekgebouw/A7.3_maaswerkvenster.md).

## Open vragen

-
