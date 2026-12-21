# B1.1 Wanden en wandpijlers

*G0228 Station › Binnen › Vestibule › Wanden* · issue: nog aan te maken · [terug naar de vestibule](../README.md)

## Wat het is

De twee lange wanden van de vestibule: de perronwand en de pleinwand. Ze zijn geleed door kruisvormige
wandpijlers. Tussen de pijlers liggen nissen met deuren en ramen; boven de pijlers rust de gaanderij (B1.3).

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3210 | 1:50 (118 px/m) | perronwand: kruisvormige pijlers met getrapte hoeken, stam ca. 0,55 m breed, steekt ca. 0,76 m de hal in; nissen van ca. 2,3 m met dubbele deuren (draaicirkels getekend); drie deuren per zijbeuk; achter het plaatskaartenbureau raam-deur-raam met T-pijlers en ingezette ronde responds | x 2050-5850, y 1950-2950 |
| HUA 959-3210 | 1:50 | pleinwand: pijlers steken ca. 0,4 m in; per zijbeuk raam-deur-raam | x 1950-5000, y 3450-4100 |
| HUA 959-3211 | 1:50 | gewelfplan: stammen van de wandpijler naar de gaanderijrand, met dubbele kraagstukjes of zuiltjes aan het eind | x 3900-6100, y 1750-2100 |
| HUA 959-3211 | 1:50 | gaanderijplan, perron- en pleinzijde | x 2000-3700, y 1750-2650 en y 3250-4200 |

Werkuitsneden (lokaal, niet in git): `t10_achter_links.jpg`, `t10_achter_rechts.jpg`, `t10_voor_links.jpg`,
`t11_gewelf_achter.jpg`.

## Foto's

| Foto | Jaar | Wat | Gebruik |
|---|---|---|---|
| F33161 | 1892 | pleinwand: het raam zit diep onder een boog tussen zware pijlers | diepte van nissen en pijlers |
| F65730 | 1895 | perronwand: bogen onder de gaanderij met een diepe onderzijde | geleding, bogen |
| HUA-beeldbank 152535 | 1945-1947 | uitgebrande hal: pijlers en bogen staan nog | bevestigt de vorm tot 1944 |
| F65729 | 1895 | naar het noorden: pleinzijde met nis, hoog raam en geschilderd wapen; bogen met verdiepte panelen; middendeur met kraagstenen | nissen, bogen, wanddikte in de dagkanten (W24, W25, W29, W30, W34) |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Wanddikte lange gevel | ca. 0,64 m | 959-3210 (ca. 75 px) | A |
| Pijlers aan de perronzijde | stam 0,55 m breed, 0,76 m diep | 959-3210 | A |
| Pijlers aan de pleinzijde | ca. 0,4 m diep | 959-3210 | A |
| Nissen | ca. 2,3 m breed | 959-3210 | A |
| Deur | 3,10 m hoog | 959-3205 (bovendorpel) | B |
| Onderkant gaanderij | ca. 6,52 m | 959-3205 en F33161 | B |

## Waarnemingen

| Nr | Wat | Foto en plek | Waarom |
|---|---|---|---|
| W24 | Onder de grote bogen, in de dagkant, liggen lange verdiepte rechthoekige panelen, minstens twee per boog. De rug van de boog is getand, de stenen zijn licht. | F65729, x 1260-1640, y 1000-1520 | ontbreekt in het model; de diepte van de dagkant toont de dikte van boog en wand |
| W25 | Boven de middendeur dragen twee uitgehakte kraagstenen met een hangend ornament de boog. | F65729, x 1090-1370, y 1640-1850 | beeldbepalend op ooghoogte |
| W29 | In een hoge rondboognis in de bovenzone, naast het hoge raam aan de noordkant, is het wapen van Nijmegen geschilderd: een dubbelkoppige adelaar met borstschild onder een keizerskroon, in loofwerk. | F65729, x 1680-1915, y 360-1120 | was niet bekend; heeft nog geen eigen dossier |
| W30 | Het hoge raam heeft twee lichten met een rondboog en kleine rechthoekige ruitjes. De lage ramen naast de middendeur hebben ruitvormig lood. De dagkanten zijn diep en gebandeerd. | F65729, hoog raam x 2180-2448, y 280-1100; lage ramen x 1450-1520, y 1600-2140 | twee glaspatronen; zie ook A2 |
| W34 | Links van het tochtportaal een grote rondboognis met een glad gepleisterd veld, met een donkere band op de hoogte van de kampfer. | F65729, x 1620-1980, y 1170-1700 | de nissen ontbreken in het model |

- Zie ook W12 in B1.12 over de banden in de wanden, en W28 over de bogen.

## Het model nu

- Code: `bouwlib/interieur.py` (functies `wand`, `dozen`), `bouwlib/interieur_inrichting.py` (`wandwerk`).
  Maten in `interieur.toml` [hal] en [peilen].
- De wand is vlak, met pilasters van 0,28 x 0,12 m. De gaanderij is een plaat die uitkraagt van die vlakke
  wand. Achter het plaatskaartenbureau staan drie deuren in plaats van raam-deur-raam.
- Wijkt af: pijlers ca. 0,3-0,6 m te ondiep, nissen ontbreken, de gaanderij heeft geen drager.

## Interpretatie

- De vorm van de pijlers boven de gaanderij volgt uit het gewelfplan; de hoogten daarvan uit de foto's (C).

## Onderdelen

- Nog niet opgedeeld. Als het groot wordt: B1.1.1 perronwand, B1.1.2 pleinwand.

## Open vragen

- Het Algemeen Handelsblad van 8-8-1894 schrijft, direct na de loketten in de hal: "het beneden gedeelte
  der wanden is met geschilderde tegels bekleed", met een gekroonde W, het zinnebeeld van de stoomdienst en
  een oranjeappel; de tegels kwamen uit Makkum (zie 0.2.8). Waar dat tegelwerk zat en hoe hoog het liep, is
  onbekend: na te gaan op 152534 en F65730 en in de bestektekst.

- Exacte diepte van de pijlers aan de pleinzijde: na te meten op 959-3210.
