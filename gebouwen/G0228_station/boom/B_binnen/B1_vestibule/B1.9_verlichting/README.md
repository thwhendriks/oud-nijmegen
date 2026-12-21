# B1.9 Verlichting

*G0228 Station › Binnen › Vestibule › Verlichting* · issue: nog aan te maken ·
[terug naar de vestibule](../README.md)

## Wat het is

De hanglampen van de vestibule: grote glazen lantaarns aan een lijn over een katrol bij de sluitsteen van
de boog, en kleinere lampen van een ander type.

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

`interieur.toml` [lampen] (B) en [detail] (C):

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Ophanging | ring met katrol aan de sluitsteen van de boog | F65731, 152535 | B |
| Bol | eivormig, met meridianen en draadnet; diameter ongeveer gelijk aan de zuilschacht | F65730 | B |
| Kap boven de bol | ca. 1,2 boldiameter | F65730 | C |
| Bus | glimmend, ruim één boldiameter hoog | F65730 | C |
| Hoogte | onderkant nabij de kapiteelhoogte | F65730 | C |

## Waarnemingen

| Nr | Wat | Foto en plek | Waarom |
|---|---|---|---|
| W1 | Grote glazen hanglantaarn, opgehangen aan een lijn die over een katrol bij de boog loopt en langs de boog omlaag gaat, met een gewicht. De lamp kon zo omhoog en omlaag. | F65730, x 1950-2600, y 100-1100 | beeldbepalend in de middenbeuk; het mechanisme maakt de ruimte echt |
| W2 | Links een platte schijf met een donkere hanglantaarn eronder: een ander lamptype | F65730, x 315-550, y 345-640 | er zijn meer soorten lampen dan nu in het model |
| W15 | In de boog boven de middendeuren hangt laag een kleine donkere lantaarn: ring, lange stang, platte schijf, glazen kooi met een brander, donker bolvormig onderstuk met een knop. Waarschijnlijk het type van W2. | F65729, x 1220-1380, y 1420-1680 | het tweede lamptype helemaal, en waar het hing |
| W16 | De bollamp onder de grote boog van de kopwand hangt aan een gebogen beugel onder de leeuwenkop. Boven de bol een vlakke ring, een hoge slanke cilinder en een dwarsstang met lijnen. | F65729, x 330-560, y 800-1300 | vorm van de bovenkant; zie interpretatie |

## Het model nu

- Code: `bouwlib/interieur_bogen.py` (`lamp`). Maten in `interieur.toml` [lampen] en [detail].
- Bestaat: de bol met kap, bus, beugel en katrol; de snoeren zijn ingekort.
- Ontbreekt: de lijn langs de boog met het contragewicht, en het tweede lamptype (W2).

## Interpretatie

- Draadnet, felsranden en kleuren van metaal en glas (C).
- De hoge cilinder boven de bol (W16) wijst op een booglamp: de kranten van 1894 noemen de verlichting
  elektrisch, en de katrol met contragewicht past bij het vervangen van de koolspitsen (C).

## Onderdelen

- Mogelijk later: B1.9.1 grote hanglantaarn, B1.9.2 lamp met schijf.

## Open vragen

- Welke lampen hingen er in 1935-1939? Waren ze intussen vervangen door elektrische armaturen?
- Wat is de lamp met de platte schijf (W2)? F65729 toont hem helemaal (W15); gas of elektrisch is nog
  onbekend.
