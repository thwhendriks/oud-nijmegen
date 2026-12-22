# A2.2 Topgevel aan het plein

*G0228 Station › Buitenkant › Middenrisaliet › Topgevel aan het plein* · issue: nog aan te maken ·
[terug naar het middenrisaliet](../README.md)

## Wat het is

De grote topgevel boven de ingang, het hoogste punt van de voorgevel na de traptoren. Opbouw van onder naar
boven: schouders met een dierfiguur op elke hoek, een boogjesfries, een groep van drie vensters (in het
midden een balkondeur met ijzeren hek), vijf klimmende nissen langs elke schuine zijde, vier kleine nissen in
de top, rechte schuine deklijsten met een pinakel halverwege, en bovenin een smal lantaarntorentje met
hoekpinakels, een rozet en de bekroning. Het is de grote uitvoering van [F5](../../../F_terugkerend/F5_topgevel.md).

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3205 | 1:100 (59 px/m) | de hele topgevel, scherp | x 3580-4580, y 2420-3320 |
| HUA 959-3209 (doorsnede GH) | 1:50 (118 px/m) | de topgevel van opzij (diepte, zie A2.1) | zie `3209_c2_x3950_y1900.jpg` |

Werkuitsneden (lokaal, niet in git): `vg_topgevel_detail.jpg`, `vg_midden.jpg`.

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| GN8177 (uitsnede x 1450-2250, y 300-1300) | ca. 1930 | de topgevel frontaal, scherp: deklijsten, pinakels, lantaarn, leeuw, figuur op de rechterschouder | controle; bekroning in het peiljaar |
| F33027 | 1930 | van onderaf, met feestversiering | pinakels, leeuw |
| F45955 | 1930 | frontaal | verhoudingen |

## Wat we weten

Afgelezen op 3205 vanaf de grond op y 4005; afleesfout ongeveer 0,3 m. Ter vergelijking de waarde in
`gebouw.toml` [middenrisaliet].

| Gegeven | Tekening | Model | Bron | Betrouwbaarheid |
|---|---|---|---|---|
| Boogjesfries onder de vensters | ca. 15,2-15,6 m | fries 15,45, balkonlijst 15,6 | 3205 | B |
| Vensters (drie lichten), onderkant en top | ca. 16,0 en 19,9 m | dorpel 16,1, geboorte 18,7 | 3205 | B |
| Breedte van de venstergroep | ca. 3,2 m | | 3205 | B |
| Kleine nissen in de top | ca. 20,3-21,6 m | voet 20,2 | 3205 | B |
| Pinakels op de schouders, voet en top | 19,37 en 21,1 m | 19,37 en 20,92 m (GN8178) | 3205; GN8178 | B |
| Blok, sieranker, pinakels en leeuw | 22,2 tot 26,4 m | gelijk, zie [A2.2.1](A2.2.1_bekroning.md) | 3205, 3209, GN8178 | B |
| Rand langs de schuine zijden | ronde lijst met ezelsrug, 0,18 m breed en 0,57 m diep, baksteen met korte natuurstenen stukken | gelijk | 3205, 3209 | A |

## Waarnemingen

| Nr | Wat | Plek | Waarom | Peiljaar |
|---|---|---|---|---|
| WA1 | Rechte schuine deklijsten met pinakels erop en een smal lantaarntorentje bovenin; geen treden | GN8177, x 1450-2250, y 300-1300; 3205 | het silhouet dat vanaf het plein het eerst opvalt | 1930 gelijk aan 1892 |

## Het model nu

- Code: `risalietgevel()` in `bouwlib/topgevel.py`, met `boogfries()` en `hoekbeeld()`. De rand, de schouders
  en de bekroning staan in `bouwlib/beelden/bekroning.py`. Maten in `gebouw.toml` [middenrisaliet].
- Klopt: rechte deklijsten, nissen, vensters, fries en hoogten binnen de afleesfout. Dit is de enige
  topgevel die niet met `topgevel()` en treden wordt gemaakt (zie F5).
- Wijkt af: in het vooraanzicht steekt de getrapte topgevel aan het perron ([A2.3](../A2.3_topgevel_perron.md))
  boven deze deklijsten uit.
- De dierfiguren op de schouders zijn nog blokken. Sierankers ([F6](../../../F_terugkerend/F6_sierankers.md))
  naast de vensters ontbreken.

## Interpretatie

-

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| A2.2.1 | Bekroning | [dossier](A2.2.1_bekroning.md) | gemodelleerd (#41) |
| A2.2.2 | Dierfiguren op de schouders | [dossier](A2.2.2_dierfiguren.md) | als blokken |

## Open vragen

- Is de middelste opening van de venstergroep een balkondeur met hek (zo getekend) of een venster met
  borstweringshek? Op GN8177 zijn verticale staven te zien.
