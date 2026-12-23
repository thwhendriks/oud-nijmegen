# B1.10 Aanplakborden en affiches

*G0228 Station › Binnen › Vestibule › Aanplakborden* · issue: [#25](https://github.com/thwhendriks/oud-nijmegen/issues/25) ·
[terug naar de vestibule](../README.md)

## Wat het is

De borden met dienstregelingen, mededelingen en reclameaffiches op de begane grond langs de wanden.

## Tekeningen

- Geen.

## Foto's

| Foto | Jaar | Wat | Gebruik |
|---|---|---|---|
| F65730 | 1895 | ingelijste dienstregelingen en borden, en affiches die op reclame lijken (W11) | plaats, formaat, lijsten |
| HUA-beeldbank 152540 | 1945-1946 | **noodhal, niet de oude hal**: dienstregeling "N.V. Nederlandsche Spoorwegen", affiches (Pullman, N.S.-K.L.M.), borden "UIT" en "IN", "PLAATSKAARTEN" | stijl van borden en affiches dicht bij het peiljaar |
| F65729 | 1895 | vrijstaand mededelingenbord tussen de deuren van de noordwand; affiches op de kopwand (W18, W19) | vorm van het bord; plaats en formaat van affiches |
| HUA-beeldbank 152534 | 1913 of eerder | een rij affiches onder de blinde bogen van de noordwand; opschriften boven de deuren (rechts "BEWAARPLAATS REISGOED", links eindigt op "TELEGRAAF"); een vrijstaand bord dwars in de hal. Dezelfde opname als ZN36252, maar niet gespiegeld | plaats van affiches en opschriften dichter bij het peiljaar (W42, W43) |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Plaats | op de begane grond langs de wanden | F65730 | B |
| Papieren op de zuidwand | 18 stuks; maten per stuk in `interieur.toml` [borden] | F65730, rechtgetrokken op het wandvlak | B |
| Rij affiches op de noordwand | onderkant 3,40, bovenkant 4,40 m, direct onder de tweede steenband | ZN36252 en HUA beeldbank 152534 | B |
| Opschriften | op de onderste steenband (3,02 tot 3,20 m); BEWAARPLAATS REISGOED 2,2 m breed, POST EN TELEGRAAF 1,9 m | HUA beeldbank 152534 | B |
| Vrijstaand bord | palen 1,80 m uit elkaar, knop op 2,43 m, raam van 0,80 tot 2,14 m met kantelen om de 0,10 m, daaronder open | F65729, F65730, 152534 | B |
| Plaats van de twee vrijstaande borden, 1895 | noord (13,18; 5,62) tot (13,05; 3,82); zuid (-14,0; 3,90), de andere paal valt buiten beeld | F65729 en F65730 | B |
| Plaats van een vrijstaand bord, 1913 of eerder | dwars in de hal naast de zuil, van (-2,97; 4,9) tot (-4,7; 5,05) | HUA beeldbank 152534 | B |
| Inhoud 1895 | dienstregelingen, mededelingen, reclame | F65730 | B |
| Inhoud 1935-1939 | onbekend; de Nederlandsche Spoorwegen bestaan sinds 1938 | algemeen | - |
| September 1939 | tijdelijke versiering voor 100 jaar spoorwegen: portretten boven de uitgang, een spreuk boven de loketten, tapijten en groen | Provinciale Geldersche en Nijmeegsche Courant 20-9-1939 (Delpher `MMRANM02:000034673:mpeg21:a0014`) | A |

## Waarnemingen

| Nr | Wat | Foto en plek | Waarom |
|---|---|---|---|
| W11 | Op de begane grond langs de wanden: ingelijste dienstregelingen en borden, en affiches die op reclame lijken | F65730, x 0-1420, y 1585-1905 | vullen de onderste zone; de inhoud hoort bij het jaar |
| W18 | Tussen de twee deuren van de noordwand staat een vrijstaand mededelingenbord: een donker houten raam op gedraaide palen met knoppen, een gekanteelde bovenregel, de kop "NEDERLANDSCHE STAATSSPOORWEGEN", een dienstregeling en briefjes eronder. | F65729, x 570-830, y 1920-2220 | vorm en plaats; de inhoud hoort bij 1895 |
| W19 | Affiches rechtstreeks op de kopwand, boven de lambrisering, links van de deuren. Op één staat "WERELDTENTOONSTELLING" (mogelijk Antwerpen 1894); een ander eindigt mogelijk op "Hoek van Holland". | F65729, x 0-320, y 1860-2200 | plaats en formaat; mogelijk een datering van de foto |
| W42 | Een vrijstaand bord, op zijn kant gezien, naast de zuil: lange voet van ca. een halve meter dwars op het bord, met een schuine schoor naar de paal, en een knop op 2,42 m. | HUA beeldbank 152534, x 610-650, y 640-900 | zelfde soort bord als in 1895, maar verplaatst; vorm van de voet |
| W43 | Onder de tweede steenband hangt op de noordwand een rij affiches: drie in vak 2, drie in vak 3 en minstens één in vak 4, waar het bureau ervoor staat. In vak 1 een liggende plaat, half achter de zuil. | ZN36252 (teruggespiegeld) en HUA beeldbank 152534 | plaats en formaat van de reclame na 1895 |

## Het model nu

- `bouwlib/interieur_borden.py`, maten in `interieur.toml` [borden], beelden in `texturen/borden/` met het script
  dat ze tekent (`maak.py`).
- Zuidwand: 18 papieren, platen en borden op de plaats en het formaat van F65730. Drie randen achter een zuil zijn aangenomen.
- Noordwand: de rij van acht affiches en de twee opschriften van 152534.
- Twee vrijstaande borden op de plaats van 1895.
- In de kijker 968 driehoeken en 0,8 MB aan beelden.

## Interpretatie

- Alles over de inhoud in 1935-1939 is interpretatie (C). Affiches uit die jaren hebben vaak nog
  auteursrecht; eigen, nagemaakte borden zijn veiliger dan scans.
- De dienstregelingen, berichten en affiches zijn daarom bedacht en zelf getekend. De vertrektijden zijn niet echt.
- De papieren van F65729 op de noordwand (W19) zijn er niet: op die plek kwam later de derde deur.
- De twee donkere vlakken rechts op de zuidwand zijn als leeg bord gebouwd. Op F65730 is er niets op te lezen.

## Onderdelen

-

## Open vragen

- Waar stonden de vrijstaande borden in 1935-1939, en stonden ze er nog? 1895 en 1913 verschillen.
- Welke vaste borden hingen er (wegwijzers, klokken, "Uitgang", "Naar de perrons")?
- Is F65729 van 1894 (Wereldtentoonstelling Antwerpen, mei tot november 1894) in plaats van 1895?
- Zijn er foto's uit de jaren dertig van stations van de Staatsspoorwegen met hun borden, als voorbeeld?
