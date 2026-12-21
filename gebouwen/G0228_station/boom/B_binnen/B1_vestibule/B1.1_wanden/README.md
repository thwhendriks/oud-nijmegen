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

- (geen eigen waarnemingen; zie W12 in B1.12 over de banden in de wanden)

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
