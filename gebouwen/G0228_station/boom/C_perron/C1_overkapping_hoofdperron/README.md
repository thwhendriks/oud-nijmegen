# C1 Overkapping hoofdperron (de perronkap)

*G0228 Station › Perron › Overkapping hoofdperron* · issue: nog aan te maken · [terug naar het perron](../README.md)

## Wat het is

De ijzeren overkapping van het hoofdperron, op de tekeningen "Overkapping hoofdperron". Ze bestaat uit twee
delen:

- de **hoge overkapping** (de grote boog): een vakwerkboog van 12,78 m tussen de perrongevel en kolomrij 1,
  over de 112,56 m tussen de twee bijgebouwen. Daarboven, aan de spoorkant, de **lichtband**;
- de **lage overkapping**: een lagere boog van 6,88 m tussen kolomrij 1 en kolomrij 2, met een **luifel**
  over het spoor. Die loopt over de hele lengte van het perron door, ook langs en voorbij de bijgebouwen:
  circa 350 m.

Doorsnede FF (959-3221) is de hal; EE ligt langs de bijgebouwen, DD op het eilanddeel in het zuiden, GG
op het noorddeel langs de keermuur.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3221, doorsnede FF | 1:50 (118 px/m) | hal: aanzet +7,80, trekstang +7,638, top +10,482; 13,32 m vanaf de gevel; kolomrij 1 op 12,92 m; lage boog 6,88 m (aanzet +4,51, top +6,65); kolomrij 2 op 7,28 m van rij 1; luifel; perron +1,25 / +1,22 / +0,895; rand 1,67 m van rij 2; spoor 1,58 m van de rand | x 3550-5550, y 1700-3400 (`3221_FF_links.jpg`) en x 5100-6800, y 1700-3400 (`3221_FF_rechts.jpg`) (lokaal, niet in git) |
| HUA 959-3221, doorsnede DD | 1:50 | eilanddeel zuid: twee kolomrijen 6,88 m, perron 10,22 m, luifel aan beide kanten | x 1420-3320, y 2200-3350 (`3221_DD.jpg`) |
| HUA 959-3221, doorsnede EE | 1:50 | langs de bijgebouwen: lage boog van een wandconsole ("Perrongevel bijgebouwen", 0,18 m uit de muur, +4,51) naar de kolom op 7,06 m; perron 8,73 m | x 1300-2800, y 3500-4700 (`3221_EE.jpg`) |
| HUA 959-3221, doorsnede GG | 1:50 | noorddeel: aan de landzijde een stijl met schoor op de keermuur; kolom op 6,616 m | x 2800-4300, y 3500-4700 (`3221_GG.jpg`) |
| HUA 959-3217 (blad 2) | 1:200 | plattegrond van de hal: 12,92 en 7,28; kolommen om de 10 m; eerste kolom 3,003 m van het zuidelijk bijgebouw, laatste 9,56 m van het noordelijk; hal 17,026 + 42,976 + 52,56 m | x 1950-4150 en 4050-6250, y 2000-3900 (`3217_zuidhelft.jpg`, `3217_noordhelft.jpg`) |
| HUA 959-3224-1, scan 23 | 1:5 en schema | kolommen; "Schema plaatsing der kolommen" | heel blad |
| HUA 959-3224-1, scan 03 tot en met 22, 24 | 1:5 | spant, knie, gordingen, langsligger, stijlen, versieringen | zie de onderdelen |

## Foto's

| Foto | Jaar | Wat | Gebruik |
|---|---|---|---|
| HUA-beeldbank 154648 | 1918-1923 | de hal onder de hoge kap, met lichtband en lage kap links | bevestigt de constructie (WC1-WC5, WC8, WC13) |
| HUA-beeldbank 809779 | 1930-1940 | van boven: hoge kap achter het gebouw, lage kap langs het hele perron | lengte (WC11) |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Lengte hoge kap (tussen de bijgebouwen) | 112,56 m (17,026 + 42,976 + 52,56) | 959-3217, maatcijfers | A |
| Kolomrij 1 (hal) | 12,92 m uit de perrongevel, h.o.h. 10,00 m, 11 kolommen | 959-3221 FF, 3217, 3221 detail CC | A |
| Kolomrij 2 | 20,20 m uit de perrongevel (12,92 + 7,28), h.o.h. 10,00 m | 959-3221 FF, 3217 | A |
| Lengte lage kap en luifel | ca. 350 m; 36 kolommen in de buitenrij om de 10 m | 959-3224-1 scan 23 (schema), 3216-3218 | B |
| Indeling van zuid naar noord | eilanddeel DD (ca. 69 m), langs het zuidelijk bijgebouw (EE), hal (FF, 112,56 m), langs het noordelijk bijgebouw (EE), noorddeel met stijlen op de keermuur (GG) | 959-3216-3218, 3221 | B (lengtes afgemeten) |
| Zuidelijk eind | eerste kolom 2,25 m van het eind van het perron | 959-3216 | A |
| Model y van rij 1 en 2 | 28,42 en 35,70 | afgeleid | B |

Hoogtes per onderdeel; omrekening naar het model in [C Perron](../README.md#wat-we-weten).

## Waarnemingen

| Nr | Wat | Plek op 154648 | Waarom | Dossier |
|---|---|---|---|---|
| WC8 | Aan het eind van de hal staat de gevel van een bijgebouw met twee rijen vensters en banden; de hal is daar dicht | x 870-1300, y 470-670 | de hal eindigt niet in open lucht | C1, D |

De andere waarnemingen staan bij de onderdelen.

## Het model nu

- `bouwlib/station.py`, `perronzijde()`, lus vanaf regel 426; `gebouw.toml` `kappen`, regel 430.
- Eén segmentboog van y 15,5 tot 28,82 en x −57,9 tot 55,1 (113,0 m), aanzet z 8,5, top z 11,18. Een glasstrook
  in de vier middelste van de twaalf segmenten; elders dakvlak met een tweede vlak 0,06 m eronder.
- Palen van 0,22 m (achtkant) op y 28,52 van het perron tot de aanzet, om de 8,07 m (14 velden).
- Bij detail 2 staven van 0,05 m langs de boog.
- Wat klopt: de lengte van de hal (0,4 m verschil), de overspanning van de hoge boog, de plaats van rij 1
  (0,1 m).
- Wat afwijkt: de hoogte (1,25 m te hoog, zie C1.1), de spantafstand, de kolommen, het glas.
- Wat ontbreekt: knie, trekstang, hangstangen, gordingen, beschot, lichtband, lage kap, kolomrij 2,
  luifel, het deel buiten de hal, ornament en verlichting.

## Interpretatie

- Tussen 1892 en 1935 is er geen aanwijzing voor een grote wijziging (foto 1918-1923, luchtfoto jaren
  dertig) (C).

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| C1.1 | Hoge kap | [dossier](C1.1_hoge_kap/) | wijkt sterk af |
| C1.2 | Consoles met leeuwenkop | [dossier](C1.2_consoles_leeuwenkop.md) | ontbreekt |
| C1.3 | Lichtband (langsligger met glasramen) | [dossier](C1.3_lichtband.md) | ontbreekt |
| C1.4 | Lage kap en luifel | [dossier](C1.4_lage_kap_en_luifel/) | ontbreekt |
| C1.5 | Kolommen | [dossier](C1.5_kolommen.md) | wijkt af |
| C1.6 | Ornament | [dossier](C1.6_ornament.md) | ontbreekt |
| C1.7 | Verlichting | [dossier](C1.7_verlichting.md) | ontbreekt |
| C1.8 | Kleur van ijzer en beschot | [dossier](C1.8_kleur.md) | aanname |

## Open vragen

- Hoe sluit de hoge kap aan op de kopgevels van de bijgebouwen (WC8)? Daar is geen blad van bekeken.
- Waar staat de grens tussen de delen DD, EE en GG precies (lengtes afgemeten, niet als maatcijfer)?
