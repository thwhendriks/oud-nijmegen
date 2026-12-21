# D2 Bestelgoederengebouw

*G0228 Station › Bijgebouwen › Bestelgoederengebouw* · issue: nog aan te maken · [terug naar de bijgebouwen](../README.md)

## Wat het is

Het gebouw voor bestelgoederen (pakjes en kleine vracht) aan de noordkant van het station, op 959-3213
"Bestelgoederen-gebouw". Het staat, net als het douanegebouw, een gebouwdiepte terug langs het hoofdperron
en raakt met zijn zuidwesthoek de noordwesthoek van het hoofdgebouw. Binnen, van zuid naar noord:
Hoofdportaal met toiletten, Kantoor, de zalen "Bestelgoederen H.IJ.S.M." en "Bestelgoederen S.S." (twee
spoorwegmaatschappijen), Stovenlokaal, Kantoor en Lampenlokaal. Naar het plein steekt een uitbouw van twee
lagen uit, met beneden portaal en bergplaatsen en boven de "Woning van den Machinist".

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3213 (blad 19) | 1:100 (59 px/m) | voorgevel (pleinzijde) | x 2060-4210, y 2770-3770 (maaiveld y ≈ 3695) |
| HUA 959-3213 | 1:100 | perrongevel | ca. x 2150-4350, y 1660-2600 (alleen verkleind bekeken) |
| HUA 959-3213 | 1:100 | zuidelijke eindgevel (naar de kap) | ca. x 4600-5600, y 1570-2650 (alleen verkleind bekeken) |
| HUA 959-3213 | 1:100 | noordelijke eindgevel | x 4340-5740, y 2700-3800 (maaiveld y ≈ 3675) |
| HUA 959-3213 | 1:100 | plattegrond, met de verdieping van de uitbouw apart getekend | x 2030-4180, y 3850-5400 |
| HUA 959-3213 | 1:100 | doorsnede A-B door zaal en uitbouw, met kelderbogen | x 4340-5740, y 4000-5150 (maaiveld y ≈ 4940) |
| HUA 959-3212 (blad 18) | 1:100 | fundering | niet bekeken |
| HUA 959-3201 (situatie) | 1:200 (29,5 px/m) | ligging en indeling | x 5200-7300, y 2100-3000 |

**Meetwaarschuwing 959-3201:** 0,93 graden gedraaid; coördinaten gecorrigeerd volgens de formule in
[D](../README.md). Zonder correctie komt het gebouw ca. 1,7 m te ver naar het plein uit.

Werkuitsneden (lokaal, niet in git): `3213_voorgevel_x2060_y2770.jpg`, `3213_noordeindgevel_x4340_y2700.jpg`,
`3213_plattegrond_x2030_y3850.jpg`, `3213_doorsnede_x4340_y4000.jpg`, `3201_bestel_ketel_x5200_y2100.jpg`.

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| HUA-beeldbank 161887 (KLM 15840) | 1930-1940 | van noordoost: noordelijke trapgevel, uitbouw, open erf ervoor met een vrachtauto | controle in het peiljaar |
| HUA-beeldbank 809779 | 1930-1940 | van zuidoost: het gebouw rechts achter het noordelijke hoekgebouw | idem |
| F67796 | 1935 | idem, scherp | idem |

Op de verwoestingskaart van 1946 (Gelders Archief 0039 inv. 12798-0002) staat het gebouw als "bestaande
bebouwing": het overleefde de oorlog.

## Wat we weten

| Gegeven | Waarde | Bron | Betr. |
|---|---|---|---|
| Ligging zaal | X 54,3..88,5; Y 15,8..28,8 | 959-3201, gecorrigeerd | B |
| Perrongevel volgens het perron | Y 28,64: de lage kap rust daar op een wandconsole 0,18 m uit de muur, op +4,51; het perron is daar 8,73 m breed | HUA 959-3221 doorsnede EE (onderzoek perron, 21-12-2026) | A/B |
| Ligging uitbouw | X 80,2..88,3; Y 8,4..15,8 | 959-3201, gecorrigeerd | B |
| Zaal | 34,4 x 13,5 m | 959-3213 plattegrond | A |
| Uitbouw | 8,4 x 7,1-7,4 m, twee lagen | 959-3213, 959-3201 | A, B |
| Goot zaal | 7,45-7,5 m (voorgevel, doorsnede); voet van de noordelijke trapgevel 6,9 m | 959-3213 | B |
| Nok zaal | 13,0-13,4 m; nokkam tot 13,7 m | 959-3213 | B |
| Vloer zaal | ca. 0,7 m boven het plein; kelderbogen eronder | 959-3213 doorsnede | B |
| Dak | drie dakkapellen met spits aan het plein → [F2](../../README.md); twee schoorstenen op de nok; nokkam → [F3](../../README.md); boogjesfries onder de goot → [F4](../../README.md) | 959-3213 | A |

## Waarnemingen

| Nr | In kort | Dossier |
|---|---|---|
| WD2 | Zuidkop naar de kap is een glasgevel | [D2.4](D2.4_zuidkop.md) |
| WD3 | Uitbouw met schilddak en dakkapel-topgevel | [D2.2](D2.2_uitbouw_woning_machinist.md) |
| WD4 | Laadplankier met luifel | [D2.3](D2.3_laadplankier_met_luifel.md) |

## Het model nu

- `bouwlib/station.py`, `volume()`; `gebouw.toml` `[[bouwdeel]]` naam `bestelgoederengebouw`:
  - `zaal`: x 55,1..89,5, y 14,0..27,4, goot 6,9, nok 13,1, nok langs x, trapgevels;
  - `woning`: x 80,8..89,5, y 6,0..14,0, goot 6,9, nok 12,7, nok langs y, trapgevels, ramen VRL.
- Perrongevel in het model op y 27,4 (dakrand tot 27,65). Eigen meting op 959-3201: 28,8; doorsnede EE op
  959-3221: 28,64. Het perrononderzoek noemt voor de bijgebouwen in het model ca. y 29,8; dat geldt voor het
  douanegebouw (29,5, dakrand 29,75), niet voor dit gebouw.
- Klopt: lengte en diepte binnen 0,5 m; X binnen 1 m.
- Wijkt af: het gebouw ligt 1,7 m (zaal) tot 2,4 m (uitbouw) te ver naar het plein. Dat komt door de
  draaiing van 959-3201. Goot ca. 0,5 m te laag.
- Ontbreekt of wijkt af per onderdeel: zie hieronder.

## Interpretatie

-

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| D2.1 | Zaal: hoofdvolume, dak, voorgevel en perrongevel | [dossier](D2.1_zaal.md) | wijkt af (ligging, gevels) |
| D2.2 | Uitbouw met de woning van de machinist | [dossier](D2.2_uitbouw_woning_machinist.md) | wijkt af (dak, ligging) |
| D2.3 | Laadplankier met luifel | [dossier](D2.3_laadplankier_met_luifel.md) | ontbreekt |
| D2.4 | Zuidkop: glasgevel naar de kap | [dossier](D2.4_zuidkop.md) | ontbreekt |
| D2.5 | Noordkop: trapgevel | [dossier](D2.5_noordkop.md) | deels |
| D2.6 | Fundering en kelder (959-3212) | - | blad niet bekeken |

## Open vragen

- Perrongevel op y 28,8 (959-3201, afgemeten en gecorrigeerd) of 28,64 (959-3221 doorsnede EE)? Het
  verschil van 0,16 m valt binnen de afleesfout van 959-3201; 959-3221 heeft maatcijfers.
- Het model heeft voor dit gebouw y 27,4, het perrononderzoek noemt ca. 29,8 voor de bijgebouwen: welke
  waarde in het model geldt, nagaan in `gebouw.toml` (gelezen op 21-12-2026: 27,4).
- Was het erf vóór het gebouw in de jaren dertig nog keibestrating zoals op 959-3201?
