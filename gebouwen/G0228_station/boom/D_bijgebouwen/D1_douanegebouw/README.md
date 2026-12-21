# D1 Douanegebouw

*G0228 Station › Bijgebouwen › Douanegebouw* · issue: nog aan te maken · [terug naar de bijgebouwen](../README.md)

## Wat het is

Het gebouw van de douane aan de zuidkant van het station, op 959-3214 "Douane-gebouw". Het staat een
gebouwdiepte terug, langs het hoofdperron, en raakt met zijn noordoosthoek de zuidwesthoek van het
hoofdgebouw. Binnen: de visitatiezaal met een U-vormige balie, aan de zuidkant de kamers van Ontvanger,
Visiteurs en Lijfvisitatie, aan de noordkant het Hoofdportaal met toiletten; naar het plein de Pakketpost
en een aanbouw met Bergplaats, Kommiezen en Controleur.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3214 (blad 20) | 1:100 (59 px/m) | perrongevel | x 2200-4650, y 1600-2600 |
| HUA 959-3214 | 1:100 | voorgevel (pleinzijde) | x 2100-4400, y 2700-3700 |
| HUA 959-3214 | 1:100 | noordelijke eindgevel | x 4550-5900, y 1530-2650 |
| HUA 959-3214 | 1:100 | zuidelijke eindgevel | x 4550-5900, y 2650-3700 |
| HUA 959-3214 | 1:100 | plattegrond met ruimtenamen | x 2100-4400, y 3850-5150 |
| HUA 959-3214 | 1:100 | doorsnede A-B (dwars, door zaal en aanbouw) | x 4600-5900, y 3900-5100 |
| HUA 959-3201 (situatie) | 1:200 (29,5 px/m) | ligging en indeling | x 900-2900, y 2050-2950 |

Let op: blad 959-3214 is uit twee stukken samengesteld. Er loopt een naad bij x ≈ 4065-4110 (door het
Hoofdportaal in plattegrond, voorgevel en perrongevel); daar kan een strook ontbreken.

**Meetwaarschuwing 959-3201:** het blad is 0,93 graden gedraaid; de modelcoördinaten hieronder zijn
gecorrigeerd volgens de formule in [D](../README.md).

Werkuitsneden (lokaal, niet in git): `3214_voorgevel_x2100_y2700.jpg`, `3214_perrongevel_x2200_y1600.jpg`,
`3214_eindgevels_x4550_y1530.jpg`, `3214_zuideindgevel_x4550_y2650.jpg`, `3214_plattegrond_x2100_y3850.jpg`,
`3214_doorsnede_x4600_y3900.jpg`, `3201_douane_x900_y2050.jpg`.

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| HUA-beeldbank 809779 | 1930-1940 | douanegebouw links naast het zuidelijke hoekgebouw, trapgevel van de pakketpost, dakkapellen | controle massa in het peiljaar |
| F67796 | 1935 | idem, scherp; ten zuiden een laag gebouw met afgeronde hoek en een grote loods | omgeving zuidkant |
| F93152 | 1932-1944 | hoog, links voor: linkereindbouw en omgeving | controle |

Geen foto van dichtbij gevonden. De voorgevel ligt in de jaren dertig deels achter het zuidplantsoen
([E2.1](../../E_omgeving/E2_plantsoenen/E2.1_zuidplantsoen.md)).

## Wat we weten

| Gegeven | Waarde | Bron | Betr. |
|---|---|---|---|
| Lengte | 36,7 m (3214: 2165 px plus naad; 3201: 36,8 m) | 959-3214, 959-3201 | B |
| Diepte zaal | 13,5 m buitenwerks | 959-3214 plattegrond | A |
| Ligging | X −94,2..−57,5; Y 15,9..28,9 | 959-3201, gecorrigeerd | B |
| Perrongevel volgens het perron | Y 28,64: de lage kap rust daar op een wandconsole 0,18 m uit de muur, op +4,51; het perron is daar 8,73 m breed | HUA 959-3221 doorsnede EE (onderzoek perron, 21-12-2026) | A/B |
| Oostwand | in lijn met de zuidgevel van het hoofdgebouw | 959-3201 | A |
| Goot zaal | 6,95 m (voorgevel) tot 7,45 m (doorsnede) | 959-3214 | B |
| Nok zaal | 13,05 m (voorgevel) tot 13,4 m (doorsnede); nokkam tot ca. 13,5 m | 959-3214 | B |
| Vloer zaal | ca. 0,6 m boven het pleinmaaiveld (perronhoogte) | 959-3214 doorsnede | B |
| Visitatiezaal binnenwerks | ca. 22,8 m lang, U-vormige balie | 959-3214 plattegrond | A |
| Perrongevel | tien traveeën van ca. 3,3 m: acht dubbele deuren en twee open bogen beneden, drielichtvensters boven | 959-3214 | A |
| Dakkapellen | vier aan het plein, drie aan het perron, met spits → [F2](../../README.md) | 959-3214 | A |
| Nokkam en boogjesfries onder de goot | → [F3](../../README.md), [F4](../../README.md) | 959-3214 | A |
| Schoorsteen op het dak | één hoge, ca. 23,6 m vanaf de zuidkop | 959-3214 voorgevel | B |
| Kranten 1894 | lengte 35 m | `gebouw.toml` | B |

## Waarnemingen

| Nr | Wat | Plek | Waarom | Onderdeel |
|---|---|---|---|---|
| WD1 | De zuidelijke strook is laag; de trapgevel staat teruggezet op de binnenmuur | 959-3214 zuidgevel x 4645-5410, y 2700-3620 | het silhouet vanaf het plein verandert | D1.4 |
| WD2 | De noordkop, naar de perronkap, is een glasgevel onder een segmentboog met getrapte bekroning | 959-3214 x 4895-5650, y 1600-2520 | het model heeft hier een trapgevel | D1.5 |

## Het model nu

- `bouwlib/station.py`, `volume()`, drie volumes in `gebouw.toml` (`[[bouwdeel]]` naam `douanegebouw`):
  - `visitatiezaal`: x −93,1..−57,9, y 16,3..29,5, goot 7,0, nok 13,7, nok langs x, trapgevels op beide koppen;
  - `pakketpost`: x −89,8..−83,1, y 9,1..16,3, goot 6,5, nok 12,9, nok langs y, trapgevels, ramen VRL;
  - `aanbouw`: x −77,0..−63,7, y 12,0..16,3, goot 4,5, nok 6,9, zadeldak langs x, ramen V.
- Perrongevel in het model op y 29,5 (dakrand tot 29,75; volgens het perrononderzoek loopt het model tot ca.
  y 29,8). Eigen meting op 959-3201: 28,9; doorsnede EE op 959-3221: 28,64. Het model ligt dus 0,6-0,9 m te
  ver naar het spoor.
- Klopt: lengte en diepte binnen ca. 0,5-1 m; aanbouw op 0,5 m.
- Wijkt af: zie de onderdelen. Gevels zijn een regelmatige rij vensters; dakkapellen, nokkam, schoorsteen
  en boogjesfries ontbreken.

## Interpretatie

- De binnenkant in 1935-1939 (gebruik, inrichting) is niet onderzocht.

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| D1.1 | Visitatiezaal: hoofdvolume, dak, perrongevel, voorgevel | [dossier](D1.1_visitatiezaal.md) | wijkt af (gevels, dak) |
| D1.2 | Pakketpost (vleugel met trapgevel naar het plein) | [dossier](D1.2_pakketpost.md) | deels (massa) |
| D1.3 | Aanbouw: Bergplaats, Kommiezen, Controleur | [dossier](D1.3_aanbouw_kantoren.md) | wijkt af (dak) |
| D1.4 | Zuidkop: lage strook en trapgevel | [dossier](D1.4_zuidkop.md) | ontbreekt |
| D1.5 | Noordkop: Hoofdportaal met glasgevel naar de kap | [dossier](D1.5_noordkop.md) | ontbreekt |
| D1.6 | Binnen: visitatiezaal met balie, kamers | - | bronnen nodig |

## Open vragen

- Perrongevel op y 28,9 (959-3201, afgemeten en gecorrigeerd) of 28,64 (959-3221 doorsnede EE)? Het
  verschil van 0,26 m valt binnen de afleesfout van 959-3201 (1:200); 959-3221 heeft maatcijfers.
- Ontbreekt er bij de naad van 959-3214 (x ≈ 4065-4110) een strook van het Hoofdportaal?
- Wat was het lage gebouw met de afgeronde hoek direct ten zuiden van het douanegebouw op F67796 en
  809779? Niet op 959-3201; wel een "Douaneloods" verder zuidelijk op de SS-tekening van 1919.
