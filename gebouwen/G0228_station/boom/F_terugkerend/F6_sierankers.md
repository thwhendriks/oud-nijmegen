# F6 Sierankers

*G0228 Station › Terugkerende elementen › Sierankers* · issue: #55 ·
[terug naar de terugkerende elementen](README.md)

## Wat het is

Smeedijzeren muurankers met krullen, midden op de lisenen tussen de vensterassen. Ze houden de balklagen aan de gevel vast en zijn
tegelijk versiering. Er zijn twee vormen:

- **Krulanker**, aan het plein en op de eindgevels: een staaf met een blad bovenaan, twee kleine hangende krullen, twee grote voluten,
  een hart waarvan de benen elkaar kruisen en een blad onderaan.
- **Lieranker**, aan het perron onder de kap: twee voluten die onderaan in haken uitlopen, met spaken en krullen ertussen, een staaf met
  een ring en twee voetjes, en een punt die naar voren omkrult.

Komt voor in: [A5](../A_buitenkant/A5_linkervleugel/README.md) en [A6](../A_buitenkant/A6_rechtervleugel/README.md)
(één rij, onder de goot), [A7](../A_buitenkant/A7_zuidelijk_hoekgebouw/README.md) en
[A8](../A_buitenkant/A8_noordelijk_hoekgebouw/README.md) (twee rijen: bij de verdiepingsband en onder de
goot, ook op de eindgevels), [A9.1](../A_buitenkant/A9_perrongevel/A9.1_benedenzone.md) (perronzijde van de
vleugels), en losse ankers in de topgevel van het middenrisaliet ([A2.2](../A_buitenkant/A2_middenrisaliet/A2.2_topgevel_plein/README.md)).

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3205 | 1:100 (59 px/m) | anker op de pijler naast het eerste vleugelvenster, scherp | x 1620-1660, y 3600-3700 |
| HUA 959-3205 | 1:100 | twee ankers boven elkaar op het zuidelijke hoekgebouw | x 840-880, y 3340-3700 |
| HUA 959-3205 | 1:100 | rij ankers langs de hele linker- en rechtervleugel | x 1400-3300 en x 5000-6900, y 3600-3700 |
| HUA 959-3206 | 1:100 (59 px/m) | ankers tussen de deuren aan het perron | x 1000-2900, y 3790-3880 |
| HUA 959-3207 | 1:100 (80-81 px/m) | twee rijen op de zuidelijke eindgevel | x 4680-5110, y 3880-4360 |

Werkuitsneden (lokaal, niet in git): `vg_vleugelraam_strook_x1420_y3520_x2.png`, `vg_paviljoenraam_x700_y3300_x3.png`,
`eg_zuid_boven.jpg`.

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| GN8177 | ca. 1930 | donkere ankers boven aan de pijlers van de rechtervleugel | bevestigt de ankers in het peiljaar |
| F65726 | 1894-1895 | tien ankers op het noordelijke hoekgebouw en de rechtervleugel, 61 px/m | vorm, maat en hoogte van het krulanker |
| F65728 | 1894 | twee ankers aan het perron langs de zuidvleugel, van dichtbij (tot 205 px/m) | vorm en maat van het lieranker |
| F45949 | 1895 | twee ankers aan het perron langs de noordvleugel | hoogte van het lieranker |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Krulanker | 1,12 m hoog, 0,43 m breed; 3205 en 3207 tekenen 1,32 bij 0,46 m | F65726 | A |
| Lieranker | 1,15 m hoog, 0,41 m breed; 3206 tekent 1,45 m | F65728, F45949 | B |
| Vleugels: midden | 6,22 m; op het risaliet 6,09 m. 3205: 6,11 m | F65726, GN8177 | A; risaliet linkervleugel B |
| Hoekgebouwen: midden | 6,0 en 10,71 m boven het eigen peil | F65726, 3205, 3207 | A |
| Hoekgebouwen aan het perron: midden | 10,87 m, boven de kap | 3206 | B |
| Perron: midden | 6,25 m | F65728, F45949 | B |
| Plaats | midden op elke liseen; bij vleugels en perron niet op de lisenen met een regenpijp of kapspant | 3205, 3206, 3207 | A |
| Aantal | 41 krulankers en 16 lierankers | 3205, 3206, 3207 | A |
| Dikte van het ijzer, afstand tot de muur | 0,022 tot 0,028 m; 0,04 tot 0,045 m | aanname | C |
| Materiaal | smeedijzer, donker geverfd | gebruikelijk; op F65726 donker grijsbruin | C |

## Waarnemingen

| Nr | Wat | Plek | Waarom | Peiljaar |
|---|---|---|---|---|
| WA10 | Sierankers op twee hoogten tussen de vensterassen | 3205, hoekgebouwen; GN8177, rechtervleugel | herhaald, donker ornament op elke pijler | 1930: bestaand |

## Het model nu

- Code: `krulanker()`, `lieranker()` en `rij()` in `bouwlib/sierankers.py`; aangeroepen in `station.py` per gevel.
- Maten: `[sieranker]` in `gebouw.toml` heeft hoogte, breedte en dikte; elk bouwdeel heeft onder `sierankers` de plaatsen.
- Webversie: alleen de voorkant, 86 driehoeken per krulanker en 72 per lieranker.
- De ankers op de dakhuizen, de topgevels en de stenen dakkapel zijn een ander, kleiner soort en horen bij die onderdelen.

## Interpretatie

- Twee vormen, niet een. 3206 tekent aan het perron een ander anker dan 3205 aan het plein, en de foto's bevestigen dat. (A)
- De ankers zijn korter uitgevoerd dan getekend: 0,2 m aan het plein, 0,3 m aan het perron. (A)
- De vulling van de lier is op de foto's bijna dicht. Dat er krullen tussen de spaken zitten is zeker, hun lijn is een aanname. (C)

## Onderdelen

-

## Open vragen

- Zwart geteerd of geverfd? De foto's zijn zwart-wit; het model gebruikt de donkere verf van het andere ijzerwerk.
