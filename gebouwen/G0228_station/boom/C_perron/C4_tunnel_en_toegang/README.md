# C4 Tunnel en toegang

*G0228 Station › Perron › Tunnel en toegang* · issue [#34](https://github.com/thwhendriks/oud-nijmegen/issues/34) · [terug naar het perron](../README.md)

## Wat het is

De voetgangerstunnel onder de sporen naar het middenperron. In de hal, langs kolomrij 1, ligt een open bak van 43,29 m lang: een
helling die in drie stukken naar de tunnel daalt, met een zijtrap halverwege en een grote trap aan het einde. Eromheen ligt een
hardstenen dekplaat met een ijzeren hek. De wanden zijn bekleed met witte tegels in ruitverband. Achter een muur van 1,00 m loopt een
tweede, bredere tunnel voor de bagage, met een liftopening in het perron.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3219 (blad 4) | 1:100, 1:20 | plattegrond, aanzichten AB en BA van de toegang, doorsneden CC, DD, EE (1:20) | hele blad; het papier is plaatselijk vervormd, elke uitsnede heeft eigen paspunten |
| HUA 959-3220 (blad 5) | 1:50 | doorsneden FF (zijtrap), GG, HH, KK (helling), LL (trap), MM (tunnelmuur met deur en raam) | hele blad |
| HUA 959-3217 (blad 2) | 1:200 | ligging in de hal, "Opening lift" | x 1950-4150, y 2000-3900 |
| HUA 959-3195 | 1:1, 1:5, 1:10 | gegoten ramen in de perronmuur boven de tunnels: aanzicht en doorsnede CD | hele blad |
| HUA 959-3198 (blad 72a) | 1:5, 1:1 | beweegbaar hek in de doorgang naar de bagagetunnel | hele blad |
| HUA 959-3200 (blad 75) | 1:1 | het hek en de leuning op ware grootte, met tabellen per vakbreedte | twee scans |
| HUA 959-3224-1, scan 04 | 1:10 | glasraam in de tussenmuur | - |
| HUA 959-3348-1, scan 09 (bestek 1014) | 1:5 | "Draagligger onder de Sporen": aanzicht, doorsnede en gewichtenstaat | x 2240-5900, y 2740-3380 |

## Foto's

| Foto | Jaar | Wat | Gebruik |
|---|---|---|---|
| RAN F65728 | 1894 | het hek en de zijtrap van dichtbij | vorm van de hoeken en de schoor; camera geijkt (restfout 5,2 van 3204 px) |
| HUA-beeldbank 154648 | 1918-1923 | de toegang vanaf de landkant: trap, tegelwand met affiches, reclamebord | tegelmaat, leuningen; camera geijkt (restfout 3,3 van 1691 px) |
| HUA-beeldbank 809779 | 1930-1940 | de sporen van boven | de lichtkap van 3217 staat er niet meer |
| RAN GN166 | 1944 | het hek na het bombardement | alleen of het hek er nog stond; het ijzerwerk is verbogen |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Lengte van de toegang | 43,291 m; model x −41,291 tot 2,00 (tunnelas) | 959-3219 AB | A |
| Breedte tussen de tegels | 4,00 m (y 24,07 tot 28,07), voorbij de overdekking 4,18 m | 3219 | A |
| Trap | 4,20 m breed, y 18,99 tot 23,19 | 3219, 3220 LL | A |
| Personentunnel | 5,00 m breed, x −0,50 tot 4,50 | 3219, 3220 HH | A |
| Bagagetunnel | 6,50 m breed, x 5,50 tot 12,00; onder de sporen (vanaf y 36,66) 3,50 m, x 5,50 tot 9,00 | 3219; 3217 en 3348-1 scan 09 | A |
| Dek onder de sporen | zestien geklonken liggers van 10,50 m over beide tunnels, 0,40 m hoog, flens 0,16 m, om de 0,75 m | 3348-1 scan 09 | A; afstand C |
| Dekplaat | bovenkant +1,22; 0,173 m dik | 3219 CC-EE (1:20) | A |
| Vloer van het perron eromheen | +1,15; boven de overdekking +1,194 | 3219, 3220 | A |
| Vloer tunnel | ÷2,85 onder de hal, dan over 8,08 m dalend naar ÷3,82 | 3220 MM | A |
| Plafond | troggen tussen ijzeren balken, +0,50; boven de helling +0,685 | 3220 HH, KK, MM | A |
| Tegels | wit, ruitverband, diagonaal 0,2195 m; langs de randen een rij van 0,13 x 0,155 m | 3220 DD, 154648 | A; kleur C |
| Plint | hardsteen, 4 cm uit de wand, daalt in sprongen mee met de helling | 3219 AB, BA | A |
| Zijtrapwand | liggende tegels of platen van 0,565 x 0,167 m, geen ruiten | 3220 FF | A |

## Waarnemingen

| Nr | Wat | Plek op 154648 | Waarom | Peiljaar |
|---|---|---|---|---|
| WC6 | Reclamebord "Sportchocolaad de beste 7½ cts reep A. DRIESSEN", ca. 9,0 x 1,1 m, boven de muur aan het einde van de trap, vóór het hek; affiches van ca. 0,59 x 0,86 m op de tegels | x 120-1130, y 670-1000 | het grootste object op het perron in de hal | 1918-1923; of het er in 1935-1939 nog hing is niet bekend |
| WC6b | Dicht paneel in het hek tussen kolom −45 en −35 en een bord "naar UITGANG" | F65728, GN166 | hoort bij de aankleding | 1894 en 1944 |

## Het model nu

Gebouwd in `bouwlib/perron/tunnel.py`, met het hek in `hek.py` en het beweegbare hek in `hekdeur.py`; de maten staan in `gebouw.toml`
onder `[bouwdeel.tunnel]`. De helling, trappen, wanden, plafonds, het glasraam, de ramen in de perronmuur en de bagagetunnel met
liftopening staan er. Onder de sporen lopen beide tunnels door tot de rand van het middenperron (y 49,53); daar gaat C5 verder.

## Interpretatie

- 3217 tekent een glazen lichtkap boven de tunnels, tussen spoor 2 en 3 (x −0,97 tot 9,30, y 44,80 tot 46,58). Op luchtfoto 809779
  (1930-1940) ligt daar alleen ballast. Hij is in het peiljaar dus weg en niet gebouwd (B).
- Het ruitpatroon op 3219 en 3220 zijn de tegels van de foto; de gegoten ramen van 3195 zitten in de perronmuur, boven de tunnels.
- Onder de sporen lopen tegels en plint door zoals 3220 MM ze tot de perronmuur tekent (C).
- Scan 09 zegt niet hoe ver de liggers uit elkaar liggen. Zestien op de 12,00 m tussen de perronmuren is om de 0,75 m; onder het perron is het
  0,74 en 0,67 m. De gemetselde troggen ertussen zijn die van 3220 MM (C).
- De ligger past alleen op deze tunnels: 0,50 m oplegging, 5,00 m, muur van 1,00 m, 3,50 m en weer 0,50 m is 10,50 m. De verzonken
  nagelkoppen zitten precies boven de muren.
- Het plateau van de lift ligt op vloerhoogte, van houten delen (C). De wanden van de bagagetunnel zijn van baksteen (C).
- De vloer van de helling is van klinkers, dwars gelegd (C); de goten van hardsteen staan op 3219.
- 3219 (1:100) tekent een uitbouw aan de dekplaat bij kolom −35, −25 en −5. AB en DD (1:20) tonen hem bij −35 niet; daar is hij
  weggelaten.

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| C4.1 | Helling en trappen | [dossier](C4.1_helling_en_trappen.md) | gebouwd, wacht op review |
| C4.2 | Borstwering en balustrade | [dossier](C4.2_borstwering_en_balustrade.md) | gebouwd, wacht op review |
| C4.3 | Wanden: tegels en gegoten ijzeren ramen | dit dossier; 3219, 3220, 3195, 3224-1 | gebouwd, wacht op review |
| C4.4 | Tunnel onder de sporen en bagagetunnel met lift | dit dossier; 3219, 3220, 3198 | gebouwd tot het middenperron, wacht op review |

## Open vragen

- Welke reclame en affiches hingen er in 1935-1939? **Besluit van de gebruiker (23-12-2026):** het Driessen-bord van 1918-1923 (WC6) komt niet in het model.
- 959-3195 noemt één raam "In den Tunneltoegang" van 2,525 x 1,255 m. Op 3219 en 3220 is er geen plek voor te vinden; niet gebouwd.
