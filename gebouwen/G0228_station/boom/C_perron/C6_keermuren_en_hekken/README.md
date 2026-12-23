# C6 Keermuren en hekken

*G0228 Station › Perron › Keermuren en hekken* · issue [#36](https://github.com/thwhendriks/oud-nijmegen/issues/36) · [terug naar het perron](../README.md)

## Wat het is

De keermuren aan de uiteinden van het hoofdperron, op blad 7, en de muur met poort bij het machinegebouw, op blad 3:

1. **De zuidelijke keermuur**, 72,567 m lang, haaks op het perron bij x −101,4. Hij scheidt het stationsplein van het lagere
   spoorterrein en draagt het siersmeedijzeren hek (C6.1). Naar het plein toe daalt hij in treden van 0,18 m.
2. **De dwarsmuur met de poort**, van de keermuur naar de hoek van het douanegebouw (C6.1).
3. **De keermuur onder de stijlen van de lage kap**, 73,025 m, van het bestelgoederengebouw tot de eindstijl bij x 185.
4. **De noordelijke keermuur**, 41,308 m, die vanaf die eindstijl schuin wegloopt langs de helling van het perron. Hij draagt het
   spijlenhek (C6.2).
5. **De muur met poort bij het machinegebouw** (C6.4): een tweede poort naar het terrein achter het ketelgebouw, een gebogen muur naar
   het plein en een muurtje met spijlenhek langs de bosstrook.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3222 (blad 7) | 1:100 | opstand keermuur zuid met hek | x 1430-5900, y 1960-2420 |
| idem | 1:50 | opstand en plattegrond keermuur noord met spijlenhek | x 1420-6620, y 2720-3540 |
| idem | 1:100 | opstand en plattegrond van de muur onder de lage kap | x 1440-5900, y 3600-4220 |
| idem | 1:50, 1:20, 1:40 | doorsneden AA tot en met GG; HH tot en met KK; LL tot en met RR | x 5860-6660, y 1640-2400; x 5960-6680, y 3700-4820; x 1440-5600, y 4230-4790 |
| HUA 959-3223 (blad 25A) | 1:5 | hek op de zuidelijke keermuur, vast gedeelte | hele blad |
| HUA 959-3224 (blad 28A) | 1:5 | hek op de zuidelijke keermuur, beweegbaar gedeelte (de poort) | hele blad |
| HUA 959-3216 (blad 1) | 1:200 | ligging van de zuidelijke muur, de dwarsmuur en de poort | bij x −101 |
| HUA 959-3218 (blad 3) | 1:200 | ligging van de noordelijke muren; de poort en de muren bij het machinegebouw | vanaf x 112; x 2550-3190, y 3580-4200 |
| HUA 959-3221 GG | 1:50 | keermuur in doorsnede met de stijl van de lage kap | x 2800-4300, y 3500-4700 |

## Foto's

| Foto | Jaar | Wat | Gebruik |
|---|---|---|---|
| HUA-beeldbank 809779 (KLM) | 1930-1940 | dwarsmuur met poort en hek, een opening in de keermuur en een restant met laag hek | wat er in het peiljaar nog stond |
| Gemeente Nijmegen, luchtfoto | 1936 | dezelfde toestand van boven | jaartal van die toestand |
| RAN F58063 (HUA 161887) | 1930-1940 | de gebogen muur met het lage hek bij het machinegebouw, uit het noordoosten | C6.4 |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Keermuur zuid, lengte | 72,567 m, van y −45,373 tot de perronrand op 27,19 | 959-3222 | A |
| Keermuur zuid, ligging | hart van het hek op x −101,375; 3,70 m uit kolom −105 en 5,655 m uit de visitatiezaal | 959-3216 | A |
| Treden | deksteen op +0,36 / 0,54 / 0,72 / 0,90 / 1,08 / 1,26; 11, 10, 4, 4, 4 en 3 lage vakken en 11 hoge | 3222 | A |
| Doorsnede zuid | metselwerk 0,44 m, deksteen 0,57 x 0,18 m, voet in twee trappen tot ÷0,54 | 3222 AA-FF, 3223 | A |
| Dwarsmuur | hart van het hek op y 8,545, van x −101,375 tot −91,93 | 3216, 3222 (18,797 m uit de perronrand) | A |
| Keermuur noord | 41,308 m vanaf x 185,0, y 30,226, onder 4,87 graden: +1,00, dan over 8,00 m naar +0,47, 12,00 m vlak, over 6,00 m naar +0,10, 14,00 m vlak | 3222; 3218 | A |
| Koppen noord | hardsteen, om de 2,00 m, 21 stuks, 0,02 m boven de rollaag | 3222 | A |
| Muur onder de lage kap | rollaag op +1,00, 0,33 m breed; steunberen met schuine schouders onder de stijlen bij x 115 tot 175 | 3222 PP, QQ, RR; 3221 GG | A |

## Waarnemingen

| Nr | Wat | Plek op 809779 | Waarom | Peiljaar |
|---|---|---|---|---|
| WC13 | Opening in de keermuur, van y ca. 1,1 tot de dwarsmuur: een rijweg naar het terrein erachter, met een hoge paal aan de zuidkant | tussen px 1300, 1830 en 1364, 1861 | de muur van 3222 liep door | ja (1936) |
| WC14 | Goederenloods dwars over de lijn van de muur, met een kantoor ertegen | vanaf px 1430, 1890 | de muur kan daar niet meer staan | ja (1936) |
| WC15 | Laag gebouw met plat dak tegen de landkant van de keermuur, x ca. −108 tot −101, y ca. 7 tot 24 | px 1120-1310, 1710-1860 | staat op geen enkele tekening | ja (1936) |

## Het model nu

Gebouwd in `bouwlib/perron/keermuren.py`, met het smeedwerk in `sierhek.py`; de maten staan in `gebouw.toml` onder
`[bouwdeel.keermuren]`. Het model toont het peiljaar: van de zuidelijke muur staan het stuk naast het perron (y 8,5 tot 25,0) en een
restant met laag hek (y −10,9 tot 1,1). Met `toestand = "tekening"` bouwt hij alle 72,567 m.

## Interpretatie

- Wat er in het peiljaar niet meer stond, volgt uit de luchtfoto's (B). De grenzen liggen op het raster van het hek.
- Op 809779 liggen de muren ca. 0,8 m noordelijker en dichter bij het perron dan op de tekening, op de luchtfoto van 1936 ca. 1,2 tot
  1,5 m de andere kant op (daar is de schaduw meegemeten). Dat is de onzekerheid van de camera's; de maatcijfers van 3216 en 3222
  zijn aangehouden.
- De deksteen daalt van het perron naar het plein 0,18 m per 5,98 m, dus daalde de straat ongeveer 3 procent. Het plein ligt in het
  model vlak. Voor de zuidelijke poort loopt daarom een oprit van 4 m (C); voor de noordelijke loopt het plein zelf op (`[omgeving.glooiing]`).
- De voegen van de deksteen liggen midden in de hekvakken, om de twee vakken (C).
- De ijzeren krammen op HH tot en met KK en het metselwerk van de pijlers zitten onder de vloer en zijn niet gebouwd.

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| C6.1 | Keermuur zuid met sierhek en poort | [dossier](C6.1_sierhek_zuid.md) | gebouwd, wacht op review |
| C6.2 | Keermuur noord met spijlenhek | [dossier](C6.2_spijlenhek_noord.md) | gebouwd, wacht op review |
| C6.3 | Keermuur onder de stijlen van de lage kap | dit dossier; 3222, 3221 GG | gebouwd, wacht op review |
| C6.4 | Muur, poort en erf bij het machinegebouw | [dossier](C6.4_noordelijke_poort.md) | gebouwd, wacht op review |

## Open vragen

- Moet het model het peiljaar tonen (opening en restant) of de muur zoals ontworpen?
- De loods, het gebouw met het plat dak en de hoge paal hebben nog geen issue.
- Het plein daalde aan de zuidkant; het model is daar vlak. Dat hoort bij het plein.
