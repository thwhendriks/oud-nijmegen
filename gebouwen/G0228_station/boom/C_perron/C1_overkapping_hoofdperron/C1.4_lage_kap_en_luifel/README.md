# C1.4 Lage kap en luifel

*G0228 Station › Perron › Overkapping hoofdperron › Lage kap en luifel* · issue: [#30](https://github.com/thwhendriks/oud-nijmegen/issues/30) ·
[terug naar de overkapping](../README.md)

## Wat het is

Op de blauwdrukken "Lage overkapping hoofdperron". Een lagere boogkap van 6,88 m staat tussen kolomrij 1 (in
de hal) of de gevel van een bijgebouw en kolomrij 2. Aan rij 2 hangt een luifel die naar het spoor
oploopt. Aan de noordoostzijde rust de lage kap aan de landkant op geklonken stijlen op de keermuur. Dit
deel loopt over de hele lengte van het hoofdperron, circa 350 m.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3221 FF | 1:50 | hal: lage boog 6,88 m van de kast van rij 1 naar rij 2; rij 2 op 7,28 m van rij 1; luifel; rand 1,67 m van rij 2 | x 5100-6800, y 1700-3400 (`3221_FF_rechts.jpg`, lokaal, niet in git) |
| HUA 959-3221 DD | 1:50 | eilanddeel zuid: twee rijen op 6,88 m, luifel aan beide kanten, perron 10,22 m | x 1420-3320, y 2200-3350 (`3221_DD.jpg`) |
| HUA 959-3221 EE | 1:50 | langs de bijgebouwen: lage boog vanaf een wandconsole 0,18 m uit de muur op +4,51; kolom op 7,06 m | x 1300-2800, y 3500-4700 (`3221_EE.jpg`) |
| HUA 959-3221 GG | 1:50 | noorddeel: stijl met schoor op de keermuur; kolom op 6,616 m | x 2800-4300, y 3500-4700 (`3221_GG.jpg`) |
| HUA 959-3224-1, scan 22 | 1:5 | "Lage overkapping hoofdperron. Gordingen voor de luifel": voorgording, abnormale voorgording, achtergording, abnormale achtergording | alleen verkleind bekeken |
| HUA 959-3224-1, scan 14 en 15 | 1:5 | "Lage overkapping hoofdperron. Stijlen (Noordoostzijde hoofdperron)", met eindstijl | titel x 3000-5000, y 380-1080 (`3224-1_s14_titel.jpg`) |
| HUA 959-3224-1, scan 07 en 08 | 1:5, 1:40 | rand langs de einden, wandversiering, aansluiting van de golfplaat | zie C1.4.1 en C1.4.3 |
| HUA 959-3216, 3217, 3218 (blad 1-3) | 1:200 | ligging van de 36 kolommen, de stijlen en de perronkoppen | langs de hele onderkant van de bladen |
| HUA 959-3213 | | perrongevel van het noordelijke bijgebouw met de consoles onder de lage kap | |

## Foto's

| Foto | Jaar | Wat | Gebruik |
|---|---|---|---|
| HUA-beeldbank 154648 | 1918-1923 | de lage kap links, onder de lichtband, op kolommen met gebogen schoren | WC4 |
| HUA-beeldbank 809779 | 1930-1940 | lange lage kap langs het hele perron, ook voorbij beide bijgebouwen | WC11 |
| RAN F65728, F45949 | 1894, 1895 | de lage kap naast de hal, van binnen | tussenstangen, trekstangen, karbeel |
| RAN F78537, F11312 | 1969, 1960 | kolom met karbeel en goot; de kap van onderen | alleen de vorm: na de oorlog hersteld |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Kolomrij 2 | 20,20 m uit de perrongevel (y 35,70); 10,00 m h.o.h. | 959-3221 FF, 3217 | A |
| Lengte | 350 m; 36 kolommen om de 10,00 m, x −165 tot 185 | 959-3224-1 scan 23; 3216-3218; luchtfoto 809779 | A |
| Deel DD (zuid) | x −165 tot −105: zeven kolommen in een tweede rij, luifel aan twee kanten | 3216; scan 23 | A |
| Deel EE | tien consoles in de bijgebouwen: x −95 tot −65 en 55 tot 105 | 3216, 3217, 3213 | A |
| Deel FF (hal) | x −55 tot 45, aan kolomrij 1 | 3217 | A |
| Deel GG (noord) | zeven stijlen x 115 tot 175 en een eindstijl op 185 | 3218; scan 14 en 15 | A |
| Dak | golfplaat als boog tussen de gordingen, zonder eigen spanten | scan 08 en 14 | A |
| Breedte per deel | hal: 7,28 m tussen de kolommen; bijgebouwen: 7,06 m van gevel tot kolom; zuid: 6,88 m tussen de kolommen; noord: 6,616 m van stijl tot kolom | 959-3221 FF, EE, DD, GG | A |

## Waarnemingen

| Nr | Wat | Plek | Waarom | Dossier |
|---|---|---|---|---|
| WC4 | De lage kap op slanke kolommen met gebogen schoren, onder de lichtband | 154648, x 150-860, y 490-680 | de kap tussen de reiziger en het spoor | C1.4.1, C1.5 |
| WC11 | De lage kap loopt ver voorbij beide bijgebouwen door | 809779, ca. x 0-1230, y 1600-2000 (zuid) en ca. x 3200-3700, y 700-900 (noord) | de kap is veel langer dan de hal | C1.4 |

## Het model nu

Gebouwd in `bouwlib/perron/lage_kap.py` en `stijlwand.py`, met de maten in `gebouw.toml`, `[bouwdeel.kappen.lage_kap]`.
Dak, gordingen, goten, trekstangen, tussenstangen, karbelen, luifels, wandconsoles, stijlen, golfplaatwand en randen staan
erin, over de volle 350 m. De kolommen zijn nog gladde palen (C1.5, #31).

| Toets | Uitkomst |
|---|---|
| 959-3221 DD, EE, FF, GG (1:50) | de lijnen vallen op elkaar; restfout van de inpassing 1,9 tot 4,1 mm |
| Detailbladen 959-3224-1 (1:5), elf uitsneden | gemiddeld 0,6 tot 1,6 mm |
| Wandvak op scan 07 (1:40) | gemiddeld 9 mm |
| Luchtfoto 809779 | drie van de vier dakhoeken op 3 tot 5 px (0,3 tot 0,4 m), de stijlen op 1 px; de luifelhoek in het noorden op 11 px (1 m), daar heeft het dak de kleur van de ballast; 10 m korter of langer past duidelijk slechter |
| RAN F65728 en F45949 | trekstangen en tussenstangen vallen op de foto, op F65728 op 0 tot 5 px (hoogstens 3 cm) |

## Interpretatie

- Boven DD en FF klopt de getekende top van de boog met het maatcijfer +6,65. In EE en GG is hij 5 tot 10 cm hoger getekend.
  Het maatcijfer is aangehouden.
- In FF is de luifel 8 tot 10 cm te kort getekend; de maatcijfers van scan 07 (275 + 1945 + 600 mm) zijn aangehouden.
- Het dak steekt 0,11 m voorbij de laatste kolom, de rand 0,21 m: niet gemaatvoerd (C).
- De consoles op x 95 en 105 hangen vrij tot het noordelijke bijgebouw er staat (D3).

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| C1.4.1 | Lage boogkap | [dossier](C1.4.1_lage_boogkap.md) | gebouwd |
| C1.4.2 | Luifel | [dossier](C1.4.2_luifel.md) | gebouwd |
| C1.4.3 | Stijlen noordoostzijde en wandbekleding | [dossier](C1.4.3_stijlen_en_wandbekleding.md) | gebouwd |

## Open vragen

- Blad 7A (trekstang en karbeel van de lage kap) ontbreekt in de scans van het archief. Bestaat het nog?
- Bestaan er tussen 1895 en 1940 foto's van de lage kap van onderen? Dan zijn de tussenstangen voor het peiljaar te controleren.
