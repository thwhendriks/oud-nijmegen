# C1.1 Hoge kap (de grote boog)

*G0228 Station › Perron › Overkapping hoofdperron › Hoge kap* · issue: nog aan te maken ·
[terug naar de overkapping](../README.md)

## Wat het is

Op de blauwdrukken "Hooge overkapping hoofdperron": de grote boog over het perron in de hal, tussen de
perrongevel en kolomrij 1, over de volle 112,56 m tussen de bijgebouwen. Elk spant is een geklonken
vakwerkboog. Hij rust aan de gevel op een console en aan de spoorkant op een geklonken kast boven de
gietijzeren kolom. Aan beide kanten buigt de onderrand omlaag (de knie). Een trekstang met spanslot en vier
hangstangen houdt de boog samen. Op de boog liggen vakwerkgordingen, daaronder een houten beschot.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3221, doorsnede FF | 1:50 | aanzet +7,80 (beide kanten), trekstang +7,638, top +10,482, 13,32 m, rij 1 op 12,92 m; console +6,006 | x 3550-5550, y 1700-3400 (`3221_FF_links.jpg`, lokaal, niet in git) |
| HUA 959-3224-1, scan 05 (en 06, tweede opname) | 1:5 | "Hooge overkapping hoofdperron. Kapspant." Halve overspanning: "Van hart kolommen tot midden kapspant 6,39 Meter"; doorsneden CD, EF, GH; knie met pen; trekstang met driehoekige plaat in het midden | heel blad; titel en vak x 3700-5700, y 1050-2350; doorsneden x 5250-7350, y 2450-3350 (`3224-1_s05_titel_en_vak.jpg`, `3224-1_s05_doorsneden.jpg`, lokaal, niet in git) |
| HUA 959-3224-1, scan 13 en 20 | 1:5 | "Gording bij de knooppunten 3 en 9": normaalvak, noordelijk vak, zuidelijk vak | normaalvak x 700-3300, y 1950-3250 (`3224-1_s13_normaalvak.jpg`) |
| HUA 959-3224-1, scan 16 tot en met 19 | 1:5 | overgang van de boog naar de kast op de kolom (knie) | alleen verkleind bekeken |
| HUA 959-3224-1, scan 21 en 24 | 1:5 | langsligger tussen de spanten: "10,00 M tusschen de kasten der spanten" | zie C1.3 |
| HUA 959-3209 (doorsnede GH) | 1:50 | aansluiting op de perrongevel, met console en leeuwenkop | x 2400-3900, y 3450-4950 (`3209_perronzijde.jpg`) |

## Foto's

| Foto | Jaar | Wat | Gebruik |
|---|---|---|---|
| HUA-beeldbank 154648 | 1918-1923 | de hoge kap van onderen over de hele lengte | WC1, WC2, WC13 |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Aanzet (oplegging gevel en kolomkast) | +7,80; model z 7,25 (perron 0,70) of 6,95 (perron 0,40) | 959-3221 FF | A (z: C tot 0.1.4) |
| Top | +10,482; model z 9,93 of 9,63 | 959-3221 FF | A |
| Pijl | 2,68 m | afgeleid | A |
| Overspanning hart op hart oplegging | 12,78 m (2 x 6,39) | 959-3224-1 scan 05 | A |
| Vrije maat vanaf de gevel | 13,32 m; kolomhart 12,92 m | 959-3221 FF | A |
| Straal van de boog | ca. 8,9 m | berekend uit 6,39 en 2,68 | B |
| Aanzet bij perron +1,25 | 6,55 m boven het perron | FF | A |
| Controle in doorsnede GH | 6,6 tot 6,8 m van perron tot aanzet | 959-3209, afgemeten | B |
| Spanten | om de **5,00 m** h.o.h. ("Hart op Hart spant 5,00 Meter", normaalvak) | 959-3224-1 scan 13 | A |
| Eindvakken | zuid 2,975 m, noord 4,550 m | 959-3224-1 scan 13 | A |
| Hoofdspanten met kast | om de **10,00 m**, op de kolommen van rij 1 | 959-3224-1 scan 24; 3221 CC | A |
| Tussenspanten | halverwege, op de langsligger (C1.3) | afgeleid uit 5,00 en 10,00 | B |
| Aantal spanten in de hal | 22 (11 op kolommen, 11 ertussen) | afgeleid | B |
| Kapplan | spanten om ca. 9,9 m | 959-3204, onderzoek plattegrond, afgemeten | B |

**Over de afstand.** Het kapplan (ca. 9,9 m, afgemeten) en scan 24 (10,00 m tussen de kasten) tonen
dezelfde hoofdspanten op de kolommen. De gording op scan 13 is een maatcijfer van 5,00 m tussen spanten.
De tussenspanten staan dus wel op de constructietekening en niet op het kapplan. Het verschil tussen 9,9
en 10,00 m komt overeen met het stramien van de perrongevel: 3 x 3,29 = 9,87 m, afgemeten. De kolommen
staan op een maatcijfer van 10,00 m. Over 11 velden scheelt dat 1,4 m. Zie de open vragen.

## Waarnemingen

| Nr | Wat | Plek op 154648 | Waarom | Dossier |
|---|---|---|---|---|
| WC2 | De spanten hebben een kruisvakwerk; in de lengte lopen vakwerkbanden (gordingen) | x 870-1450, y 0-330 | bepaalt het beeld van het plafond | C1.1.1, C1.1.4 |
| WC13 | De boogvoeten buigen naar beneden, aan de gevelkant goed te zien | x 1430-1600, y 0-300 | de knie maakt de boog hoger en ronder dan een segment | C1.1.2 |
| WC1 | Donker houten beschot, planken in de lengte, geen glas | x 300-1500, y 0-450 | geen lichtstrook in het dak | C1.1.5 |

## Het model nu

- `bouwlib/station.py`, `perronzijde()`, regel 428-453; `gebouw.toml` regel 430: `hoogte_voet_m = 8.5`,
  `hoogte_kruin_m = 11.18`, `spantafstand_m = 8.07`, `glas = true`.
- Het model telt de maatcijfers op bij het perron (0,7 + 7,80 en 0,7 + 10,482). Het peil van de tekening
  ligt 1,25 m onder het perron. Daardoor staat de kap **1,25 m te hoog**: aanzet z 8,5 in plaats van
  7,25, top 11,18 in plaats van 9,93.
- Spantafstand 8,07 m (14 velden, "geteld op de situatie") in plaats van 5,00 m.
- De boog is een segment zonder knie, vakwerk, trekstang of gordingen.
- Glas in de vier middelste segmenten; volgens de foto is daar beschot (zie C1.1.5).

## Interpretatie

- De tussenspanten hebben geen eigen kolom en geen kast; ze rusten op de langsligger. Afgeleid, niet als
  tekening gezien (B).

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| C1.1.1 | Kapspant (vakwerkboog) | [dossier](C1.1.1_kapspant.md) | ontbreekt (alleen een staaf) |
| C1.1.2 | Knie en kast | [dossier](C1.1.2_knie_en_kast.md) | ontbreekt |
| C1.1.3 | Trekstang en hangstangen | [dossier](C1.1.3_trekstang_en_hangstangen.md) | ontbreekt |
| C1.1.4 | Gordingen | [dossier](C1.1.4_gordingen.md) | ontbreekt |
| C1.1.5 | Beschot en dakbedekking | [dossier](C1.1.5_beschot_en_dakbedekking.md) | wijkt af (glas) |

## Open vragen

- 0.1.4: peil en perronhoogte; daar hangt de z van alles van af.
- 10,00 m (maatcijfer, kolommen) tegen 9,87 m (stramien, afgemeten): heeft de gevel een stramien van 3,333 m,
  of verspringen de consoles ten opzichte van de spanten?
- Hoe rusten de tussenspanten aan de gevelkant: op een console, of op een muurplaat? Zie C1.2.
