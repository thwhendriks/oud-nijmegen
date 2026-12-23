# B1.9 Verlichting

*G0228 Station › Binnen › Vestibule › Verlichting* · issue [#24](https://github.com/thwhendriks/oud-nijmegen/issues/24) ·
[terug naar de vestibule](../README.md)

## Wat het is

De lampen van de vestibule: twee booglampen onder de middenbogen, aan een lijn over een katrol met een
contragewicht, en petroleumlampen aan haken in de bogen ernaast.

## Tekeningen

- Geen. De bladen tonen geen lampen.

## Foto's

| Foto | Jaar | Wat | Gebruik |
|---|---|---|---|
| F65730 | 1895 | grote eivormige glazen lantaarn met kap en bus, aan een lijn over een katrol, met een gewicht (W1); links een platte schijf met een donkere lantaarn eronder (W2) | vorm, ophanging |
| F65731 | 1892 | beugel en katrol | ophanging |
| F33161, ZN36252 | 1892 | lampen in de hal | aantal, plaats |
| HUA-beeldbank 152535 | 1945-1947 | ringen met een katrolwiel hangen nog aan de leeuwenkop-sluitstenen van de bogen; de lampen zelf zijn weg | **de ophanging bestond nog in het peiljaar** |
| F65729 | 1895 | hanglantaarn met schijf boven de middendeuren (W15); bollamp met hoge cilinder aan de leeuwenkop van de kopwandboog (W16) | vorm, plaats |
| HUA-beeldbank 152534 | 1913 of eerder | bollampen met een sierlijke lantaarnkooi boven de bol, ook in de boog voor de kopwand | toestand dichter bij het peiljaar |

## Wat we weten

Alle maten staan in `interieur.toml` [lampen], per maat met bron en betrouwbaarheid in [lampen.verantwoording].
Hoogten zijn boven de vloer.

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Bol van melkglas | rond, 0,405 m; hart op 5,29 m | F65729 0,407 m en 5,31 m, F65730 0,401 m en 5,27 m | A |
| Rand boven de bol | vlak, 0,47 m, op 5,51 m | F65729, F65730 | B |
| Glimmende bus | 0,138 m dik, van 5,60 tot 6,10 m | F65729, F65730 | B |
| Dwarsstang met isolatoren | 0,57 m lang, op 6,22 m | F65729 | B |
| Halve beugel | 0,956 m breed, laagste punt op 6,82 m | gemiddelde van F65729 en F65731 | B |
| Zijkatrol tegen de boog | 1,955 m uit het hart naar het perron, op 6,17 m | F65730 | B |
| Contragewicht | naast de voet van de perronzuil, onderkant op 0,55 m | F65730; ook op 152534 aan de loketkant | B |
| Losse kabels | lus tot 3,51 m | F65730 | B, verloop C |
| Haken in de zijbogen | midden van elke boog, haak op 4,89 m | F65730 (twee lege haken), F65729, F65731 | A hoogte, B plaats |
| Petroleumlamp | onderkant op 3,99 m, schijf 0,48 m | F65729, F65730 | A en B |

## Waarnemingen

| Nr | Wat | Foto en plek | Waarom |
|---|---|---|---|
| W1 | Grote glazen hanglantaarn, opgehangen aan een lijn die over een katrol bij de boog loopt en langs de boog omlaag gaat, met een gewicht. De lamp kon zo omhoog en omlaag. | F65730, x 1950-2600, y 100-1100 | beeldbepalend in de middenbeuk; het mechanisme maakt de ruimte echt |
| W2 | Links een platte schijf met een donkere hanglantaarn eronder: een ander lamptype | F65730, x 315-550, y 345-640 | er zijn meer soorten lampen dan nu in het model |
| W15 | In de boog boven de middendeuren hangt laag een kleine donkere lantaarn: ring, lange stang, platte schijf, glazen kooi met een brander, donker bolvormig onderstuk met een knop. Waarschijnlijk het type van W2. | F65729, x 1220-1380, y 1420-1680 | het tweede lamptype helemaal, en waar het hing |
| W16 | De bollamp onder de grote boog van de kopwand hangt aan een gebogen beugel onder de leeuwenkop. Boven de bol een vlakke ring, een hoge slanke cilinder en een dwarsstang met lijnen. | F65729, x 330-560, y 800-1300 | vorm van de bovenkant; zie interpretatie |
| W37 | In de zuidelijke boog bij het plein hangt op F65730 een lijn met een lege haak, precies op de gespiegelde plek van de petroleumlamp. In de zuidelijke boog bij het perron hangt er nog een. | F65730, x 127, y 1022 en x 1798, y 1145 | er waren vier ophangpunten; niet overal hing een lamp |
| W38 | Aan de zuidkant bij het plein hangt in 1892 een petroleumlamp in een ronde hoepel. | F33161, x 1430-1510, y 1230-1440 | in 1892 hingen er al petroleumlampen, en ook aan de zuidkant |
| W39 | Het contragewicht: een taps blok van 0,12 m aan de lijn, vlak boven de vloer naast de voet van de zuil. | F65730, x 2745-2800, y 1970-2040 | de onderkant van het mechanisme |

## Het model nu

- Code: `bouwlib/interieur_bogen.py` (`lamp`, `ophanging`, `booglamp`, `petroleumlamp`).
- Twee booglampen met beugel, katrollen, hijslijn, contragewicht, dwarsstang en losse kabels: de toestand van 1895.
- Vier haken in de bogen ernaast. Alleen aan de noordkant bij het plein hangt een petroleumlamp, zoals op F65729 en F65730.
- Driehoeken op detail 2: 3.938 per booglamp met ophanging, 1.196 voor de petroleumlamp, 90 per haak.
- De lamp volgt de kruin van de middenboog. Die klopt pas met PR #128 (issue #117) erbij.

## Interpretatie

- **Booglamp.** De hoge bus, de isolatoren, de losse kabels en de katrol passen bij een elektrische booglamp: de lamp moest
  omlaag om de koolspitsen te vervangen. De kranten van 1894 noemen booglampen in het station (C).
- **Petroleumlamp (W2, W15).** De lamp met de platte schijf heeft een vaasvormig reservoir, een brander met een pitknop en een
  lampenglas. Het is dus een petroleumlamp, met een schijf tegen de rook. In 1895 waarschijnlijk als noodverlichting (C).
- **Vrij hangend.** Op F65729 staat de dwarsstang langs de boog, op F65730 ongeveer dwars. De lamp kon draaien; het model volgt F65729.
- **Later een sierlijke kooi.** Op ZN36252 en 152534 zit om de bus een opengewerkte metalen kooi met armpjes, op de foto's van
  1895 nog niet. Beide zijn dus waarschijnlijk van na 1895. Voor ZN36252 past dat slecht bij het archiefjaar 1892; de vestibule noemt die datering al onzeker (C).
- Kleuren van metaal en glas, het net op de bol en de profielen van de bus en het reservoir (C).

## Onderdelen

- Mogelijk later: B1.9.1 de kooi om de booglamp (toestand 1913), als die voor het peiljaar gekozen wordt.

## Open vragen

- Welke lampen hingen er in 1935-1939? De laatste foto met lampen is 152534 (1913 of eerder), met kooi. Op 152535
  (1945-1947) hangen alleen de beugels nog. Of de lampen in de jaren dertig dezelfde waren, is niet bekend.
- Hingen de petroleumlampen er toen nog? Op 152534 valt hun plek achter een zuil.
