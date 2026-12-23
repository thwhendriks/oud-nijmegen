# B1.6 Vloer

*G0228 Station › Binnen › Vestibule › Vloer* · issue: #14 · [terug naar de vestibule](../README.md)

## Wat het is

De stenen vloer van de vestibule. Volgens de kranten van 1894 van wit marmer en blauwe steen. Op de
tekening is hij per beuk in velden verdeeld, met banden langs de zuilen.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3210 | 1:50 (118 px/m) | zijvelden van elk 21 x 29 platen van 0,426 x 0,458 m, met daarvoor aan het plein een rij grote platen; middenbeuk 23 platen van ca. 0,405 m in de breedte | zijvelden, bijv. x 2215-3300, y 2115-3795 |
| HUA 959-3210 | 1:50 | langs elke zuilas een band van ca. 0,92 m: bies 0,25 m, één plaat, bies 0,24 m | x 3250-4700, y 2900-3800 |
| HUA 959-3210 | 1:50 | randstrook van ca. 0,33 m langs de kopwanden; grote platen van ca. 0,8 m diep in de deurnissen | |
| HUA 959-3210 | 1:50 | voor de loketten een zone van ca. 1,44 m (zie B1.7.7), daarachter een dwarsband van ca. 0,22 m | x 3450-4350, y 2550-3150 |

Werkuitsneden (lokaal, niet in git): `t10_middenbeuk_vloer.jpg`, `t10_achter_links.jpg`.

## Foto's

| Foto | Jaar | Wat | Gebruik |
|---|---|---|---|
| F65730 | 1895 | dambord met laag contrast; rond de zuilvoet breekt het patroon (W14) | patroon, contrast |
| F65731 | 1892 | vloer bij de bouw | patroon |
| F33161 | 1892 | zuidveld tot aan de pleinwand | dambord loopt door tot de strook langs het plein (W40) |
| HUA-beeldbank 152535 | 1945-1947 | vloer met lichte platen | toestand tot 1944 |
| F65729 | 1895 | dambord met laag contrast, schuin van boven; achtkantige getrapte zuilvoet | contrast (W36) |
| HUA-beeldbank 152534 | 1913 of eerder | dambord van lichte en donkere platen, in de lengte van de hal gezien, met de baan bij de zuil. Dezelfde opname als ZN36252 | richting van het patroon (W36), verdeling en baan in het zuidveld (W41) |

## Wat we weten

`interieur.toml` [tegels.vloer], met per maat de bron in [tegels.vloer.verantwoording]:

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Materiaal | wit marmer en blauwe steen | kranten 1894 | A |
| Plaat zijveld | 0,426 m breed, 0,458 m diep; 21 bij 29 | 959-3210, F65730 | A |
| Plaat middenveld | 0,406 m breed, 0,459 m diep; 23 breed, een plaat op de as | 959-3210, F65730, F65729 | A |
| Plaat achter de dwarsband | 0,373 x 0,36 m; 25 breed | 959-3210, F65730 | A |
| Dwarsband voor de loketten | 0,24 m, y 7,43 tot 7,67 | 959-3210, F65730 | A |
| Band langs de zuilas | 0,905 m: bies 0,24, plaat 0,42, bies 0,245 | 959-3210 | A |
| Stenen van de biezen | 0,9 tot 1,0 m lang; het blad tekent geen dwarsvoegen | F65730 | B |
| Plaat om de zuilvoet | 0,94 m, over de volle band | 959-3210, F65730 | A |
| Randstrook kopwand | 0,33 tot 0,39 m | 959-3210 | A |
| Platen in de nissen | 0,8 tot 1,7 m breed, tot 0,8 m diep | 959-3210 | B |
| Verdeling | dambord per plaat; in de band de platen licht en de biezen donker | F65730, F65729, F33161 | A |
| Strook langs het plein | even donker als de donkere platen | F33161 | B |
| Strook langs het perron en de kopwanden, vloer in het portaal | donkere rand, dambord in het portaal | geen foto | C |
| Contrast | laag: lichte platen op F65730 1,2 tot 1,4 keer zo helder als donkere | F65730, F65729, F33161 | B |

## Waarnemingen

| Nr | Wat | Foto en plek | Waarom |
|---|---|---|---|
| W14 | Rond de zuilvoet breekt het vloerpatroon: door het midden van de zuil loopt een andere strook | F65730, x 845-1360, y 2355-2563 | klopt met 959-3210: de band van 0,92 m langs elke zuilas |
| W36 | Een dambord van lichte en iets donkere platen, met laag contrast. Op F65729 lijkt het diagonaal door het schuine standpunt; op 152534 lopen de voegen evenwijdig aan de as van de hal. | F65729, x 1000-2448, y 2200-2844; 152534, onderste derde | richting en contrast van het patroon; toets aan 959-3210 |
| W40 | In het zuidveld wisselen licht en donker per plaat tot y 1,11; de strook daarvoor is egaal donker | F33161, x 1500-2350, y 2400-2500 | verdeling langs het plein; bevestigt dat het veld op het blad 29 rijen heeft |
| W41 | Zuidveld: het dambord ligt op de voegen van het blad, 74 van de 75 platen zijn licht of donker zoals in het model. De baan heeft twee donkere biezen met lichte platen ertussen, net als de noordelijke baan op F65730 | HUA beeldbank 152534, x 80-600, y 860-1000 | bevestigt de verdeling in het zuidveld, en dat deze vloer er in 1913 nog lag |

## Het model nu

- Code: `bouwlib/interieur_afwerking.py` (`vloerplan`, `rooster`, `raster`). Maten in `interieur.toml`
  [tegels] en [tegels.vloer]. Alles zit in de shader, er is geen geometrie bij.
- Velden per beuk, de band langs de zuilen met de plaat om de zuilvoet, de dwarsband en de smallere platen
  voor de loketten, de randstroken, de platen in de nissen en de vloer in het portaal volgen 959-3210.
- Wijkt af: de vloer onder het plaatskaartenbureau loopt door als dambord. Het blad tekent daar geen platen.
  Van buiten is dat niet te zien.

## Interpretatie

- De kleur van de stroken langs het perron en de kopwanden, en de verdeling in het portaal (C).
- De echte tint van het marmer en de blauwe steen (C). Oude zwart-witplaten geven blauw te licht weer, dus het
  verschil kan groter zijn geweest dan de foto's tonen.

## Onderdelen

-

## Open vragen

- Beantwoord: de platen zijn iets langwerpig. Blad en foto's geven dezelfde maat.
- Beantwoord: wit en blauw wisselen per plaat, met donkere biezen langs de zuilen.
- Welke kleur hadden de stroken langs het perron en de kopwanden?
