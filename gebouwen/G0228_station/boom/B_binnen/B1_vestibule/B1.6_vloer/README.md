# B1.6 Vloer

*G0228 Station › Binnen › Vestibule › Vloer* · issue: nog aan te maken · [terug naar de vestibule](../README.md)

## Wat het is

De stenen vloer van de vestibule. Volgens de kranten van 1894 van wit marmer en blauwe steen. Op de
tekening is hij per beuk in velden verdeeld, met banden langs de zuilen.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3210 | 1:50 (118 px/m) | zijvelden van elk ca. 21 x 30 platen van ca. 0,425 x 0,455 m; middenbeuk 23 platen van ca. 0,405 m in de breedte | zijvelden, bijv. x 2215-3300, y 2115-3795 |
| HUA 959-3210 | 1:50 | langs elke zuilas een band van ca. 0,92 m: bies 0,25 m, één plaat, bies 0,24 m | x 3250-4700, y 2900-3800 |
| HUA 959-3210 | 1:50 | randstrook van ca. 0,33 m langs de kopwanden; grote platen van ca. 0,8 m diep in de deurnissen | |
| HUA 959-3210 | 1:50 | voor de loketten een zone van ca. 1,44 m (zie B1.7.7), daarachter een dwarsband van ca. 0,22 m | x 3450-4350, y 2550-3150 |

Werkuitsneden (lokaal, niet in git): `t10_middenbeuk_vloer.jpg`, `t10_achter_links.jpg`.

## Foto's

| Foto | Jaar | Wat | Gebruik |
|---|---|---|---|
| F65730 | 1895 | dambord met laag contrast; rond de zuilvoet breekt het patroon (W14) | patroon, contrast |
| F65731 | 1892 | vloer bij de bouw | patroon |
| HUA-beeldbank 152535 | 1945-1947 | vloer met lichte platen | toestand tot 1944 |

## Wat we weten

`interieur.toml` [tegels] (B):

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Materiaal | wit marmer en blauwe steen | kranten 1894 | A |
| Plaat | ca. 0,44 m (model); 0,425 x 0,455 m op de tekening | 959-3210 | B |
| Band langs de zuilas | ca. 0,92 m (bies, plaat, bies) | 959-3210 | A |
| Bies | ca. 0,23-0,25 m | 959-3210 | A |
| Randstrook kopwand | ca. 0,33 m | 959-3210 | A |
| Contrast | laag | F65730 | B |

## Waarnemingen

| Nr | Wat | Plek op F65730 | Waarom |
|---|---|---|---|
| W14 | Rond de zuilvoet breekt het vloerpatroon: door het midden van de zuil loopt een andere strook | x 845-1360, y 2355-2563 | klopt met 959-3210: de band van 0,92 m langs elke zuilas |

## Het model nu

- Code: `bouwlib/interieur_materialen.py` (`tegelbeeld`, `verband`), `bouwlib/interieur.py`. Maten in
  `interieur.toml` [tegels].
- Eén doorlopend dambord van 0,44 m, een kantstrook van 0,23 m en dunne blauwe lijnen op ±0,44 m van de
  as. Het contrast is hoog.
- Ontbreekt: velden per beuk, de band langs de zuilen, de randstroken, de platen in de nissen, de zone voor
  de loketten.

## Interpretatie

- Welke platen wit en welke blauw zijn (C).

## Onderdelen

-

## Open vragen

- Zijn de platen vierkant, of iets langwerpig zoals de tekening lijkt te zeggen (tekenslordigheid)?
- Hoe waren wit en blauw over de velden en banden verdeeld?
