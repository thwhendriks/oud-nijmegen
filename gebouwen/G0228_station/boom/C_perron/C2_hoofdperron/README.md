# C2 Hoofdperron (het perron langs het gebouw)

*G0228 Station › Perron › Hoofdperron* · issue: nog aan te maken · [terug naar het perron](../README.md)

## Wat het is

Het perron langs de perrongevel en de bijgebouwen, op de tekeningen "Hoofdperron". In de hal is het 21,87 m
breed. Langs de bijgebouwen is het smaller, in het zuiden is het een eilandperron. Aan de spoorkant staat een
perronmuur met een kantsteen, ongeveer 0,9 m boven de spoorstaaf ("Hooge perronmuur"). De vloer loopt af
naar de rand.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3221 FF | 1:50 | perron +1,25 aan de gevel, +1,22 bij rij 1, rand +0,895; rand 1,67 m voorbij rij 2 | x 3550-6800, y 2900-3400 (onderkant van `3221_FF_links.jpg` en `3221_FF_rechts.jpg`, lokaal, niet in git) |
| HUA 959-3221 EE, DD, GG | 1:50 | langs de bijgebouwen +1,15 aan de gevel, 8,73 m breed; eilanddeel zuid 10,22 m, +1,00 in het midden; noord +1,02 bij de keermuur | zie [C1.4](../C1_overkapping_hoofdperron/C1.4_lage_kap_en_luifel/README.md) |
| HUA 959-3221, "Hooge perronmuur" | 1:50 | opstand, doorsneden AA en BB, plattegrond CC: kantsteen, perronmuur met sleuven, funderingen van de kolommen op de hartlijn, 10,00 en 5,00 m; legenda "Bestaand metselwerk volgens bestek 1014" | x 4350-6750, y 3500-4600 (`3221_perronmuur.jpg`) |
| HUA 959-3216, 3217, 3218 (blad 1-3) | 1:200 | breedtes, peilen (+1,00, +1,15), riolering (zinkputten, buizen "A.B. wijd 0,15 M"), perronuiteinden met hellingen (+0,37) | 3216: x 2350-4750 en 4500-6900, y 1950-3450 (`3216_westdeel.jpg`, `3216_oostdeel.jpg`); 3217: x 1950-4150 en 4050-6250, y 2000-3900; 3218: x 1500-4100, y 2950-3400 (`3218_hoofdperron_noord.jpg`) |
| HUA 959-3209 (doorsnede GH) | 1:50 | perron tegen de gevel, vergeleken met het trottoir aan de pleinzijde | x 2400-3900, y 3450-4950 (`3209_perronzijde.jpg`) |

## Foto's

| Foto | Jaar | Wat | Gebruik |
|---|---|---|---|
| HUA-beeldbank 154648 | 1918-1923 | de vloer in de hal; een bord met bestemmingen op een paal | WC7, WC9 |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Perron aan de perrongevel | +1,25 | 959-3221 FF | A |
| Bij kolomrij 1 | +1,22 | FF | A |
| Rand (bovenkant kantsteen) | +0,895; onderkant kantsteen +0,775 | FF, AA, BB | A |
| Afschot | 0,36 m van gevel tot rand | afgeleid | A |
| Breedte in de hal | 21,87 m (12,92 + 7,28 + 1,67); rand op y 37,37 | FF, 3217 | A |
| Breedte langs de bijgebouwen | 8,73 m (7,06 + 1,67); gevel bijgebouw dus op y 28,64 | EE, 3216 | A |
| Eilanddeel zuid | 10,22 m (1,67 + 6,88 + 1,67), +1,00 midden | DD, 3216 | A |
| Zuidelijk eind | helling naar +0,37 (+0,37 tot +1,00 over ca. 8 m) | 3216 | A |
| Kantsteen | 0,40 m breed, 0,12 m dik | "Hooge perronmuur" AA, BB | A |
| Perronmuur | 0,77 m dik, baksteen, "bestaand volgens bestek 1014", sleuven in de muur, fundering tot −0,54 | "Hooge perronmuur" | A |
| Perron boven het trottoir | 0,40 m (GH, onderzoek plattegrond); model 0,70 m | 959-3209 | B |
| Bestrating | kleine blokjes | 154648 | C |

## Waarnemingen

| Nr | Wat | Plek op 154648 | Waarom | Peiljaar |
|---|---|---|---|---|
| WC7 | De vloer is van kleine blokjes, in rijen | x 0-1691, y 990-1179 | een groot vlak in elk perronbeeld | niet bevestigd |
| WC9 | Een bord met bestemmingen op een paal, links in de hal (tekst niet leesbaar) | x 55-150, y 360-630 | inrichting van het perron | 1918-1923 |

## Het model nu

- `bouwlib/station.py` regel 455: `B.doos("perron", x0 − 2, y0, 0, x1 + 2, y1 + 1,5, hp)`: een vlakke doos van
  x −59,9 tot 57,1, y 15,5 tot 30,32, z 0 tot 0,70 (`perron_hoogte_m = 0.7`).
- De rand ligt op y 30,32 in plaats van 37,37: 7,05 m te smal. Geen afschot, geen kantsteen, geen
  perronmuur.
- Buiten de hal is er geen perron.
- In het model lopen de bijgebouwen tot ca. y 29,8 (afgelezen uit `aanzichten/situatie.png`); volgens EE
  staat hun gevel op y 28,64. Dat is D.

## Interpretatie

- Klinkers of kleine keien in de hal: van de foto, materiaal onbekend (C).

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| C2.1 | Perronrand en perronmuur | nog geen dossier; gegevens hierboven | ontbreekt |
| C2.2 | Vloer, afschot en bestrating | nog geen dossier; gegevens hierboven | wijkt af |
| C2.3 | Inrichting (borden, banken) | nog geen dossier; bronnen nodig | ontbreekt |

## Open vragen

- 0.1.4: peil 0 en de hoogte van het perron boven het trottoir (0,40 of 0,70 m).
- Materiaal van kantsteen (hardsteen?) en bestrating: bestektekst 1034 (0.2.2).
- Is de perronmuur bij de rand zichtbaar metselwerk met sleuven?
