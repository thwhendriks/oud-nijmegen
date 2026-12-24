# B1.12 Wanden en bogen in twee tinten

*G0228 Station › Binnen › Vestibule › Twee tinten* · issue: [#26](https://github.com/thwhendriks/oud-nijmegen/issues/26) · [terug naar de vestibule](../README.md)

## Wat het is

De afwisseling van licht en donker materiaal in de hal: horizontale donkere banden in lichte wanden,
bogen met afwisselend lichte en donkere blokken, en pijlers en ribben met lagen donkere baksteen. Dit
bepaalt het karakter van de ruimte.

## Tekeningen

- De bladen geven geen kleur en geen materiaalarcering die licht en donker onderscheidt: de arcering is
  overal gelijk. Alleen de plaats van bogen, pijlers en ribben komt uit de tekening (zie B1.1, B1.4).

## Foto's

| Foto | Jaar | Wat | Gebruik |
|---|---|---|---|
| F65731 | 1892 | donkere banden in lichte wanden; zes baksteenlagen per donkere band op de ingezette zuiltjes | ritme van de banden |
| F33161 | 1892 | bogen met een getande rug van afwisselend donkere en lichte blokken | bogen |
| F65730 | 1895 | het hele beeld (W12) | samenhang |
| F65733 | 1892 | gewelfribben met lichtere lint- en stootvoegen | ribben |
| HUA-beeldbank 152535 | 1945-1947 | banden en blokken nog zichtbaar | **bestonden tot 1944** |
| F65729 | 1895 | bogen, pijlers en nissen van dichtbij | verschil tussen grote en kleine bogen (W28) |

## Wat we weten

`interieur.toml` [kleur] en [detail] (C):

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Donkere banden in de wanden | ca. 0,2 m hoog; aan de pleinkant 0,8 m van band tot band | F65729, F65730 | B |
| Donkere steen (banden, bogen, blokken, muurpijlers, kapiteeltjes) | op de eindwand 0,37 tot 0,44 van de pleister op F65730 en 0,54 tot 0,66 op F65729; in het model 0,42 tot 0,46 | F65730, F65729 | B |
| Lichte steen (schachten van de zuilen, ringen van de gestreepte zuiltjes) | schachten ca. 0,65 van de pleister; de ringen op het oog bijna even licht als de pleister | F65730, F65729 | B |
| Kleur van de zuilen | "grijsgeel" | Rotterdamsch Nieuwsblad 2-5-1894 (zie 0.2.8) | B |
| Baksteen van zuiltjes, bundels en ribben, met voegen | 0,25 tot 0,29 van de pleister op F65730 en 0,39 tot 0,42 op F65729; in het model 0,15 tot 0,18 | F65730, F65729 | B |
| Bogen | getande rug; de grote bogen helemaal van donkere steen (W44), de kleine afwisselend licht en donker (W28) | F33161, F65729, F65730 | B |
| Pijlers boven de kapitelen | ca. zes lagen donkere baksteen per lichte steen | F65731 | B |
| Baksteen | laag ca. 67 mm, steen ca. 184 mm | F65731, F65733 | C |
| Kleuren | licht kalkpleister, grijze steen, grijsgele zuilen, bruinrode baksteen | interpretatie; alleen "grijsgeel" heeft een bron | C |

## Waarnemingen

| Nr | Wat | Bron | Waarom |
|---|---|---|---|
| W12 | Wanden met horizontale donkere banden, bogen met afwisselend lichte en donkere blokken, pijlers met donkere lagen | F65730, F33161, F65731 | bepaalt het karakter van de hal; nu vlak en licht in het model |
| W28 | De grote bogen tussen zuilen en wanden zijn van lichte steen met een getande rug, zonder donkere blokken. De kleine bogen (de nissen met schilderingen, de wapennis, de gaanderij) hebben afwisselend lichte en donkere blokken. Boven de kapitelen: een kern van donkere baksteen met lichte blokken om de circa zes lagen. | F65729 | verfijnt W12: niet elke boog heeft donkere blokken; toets aan F33161 |
| W44 | De ring en de blokken van de grote bogen, en het massieve stuk boven de zuil, zijn één donkere steen met dunne lichte voegen. De steenringen in de gestreepte zuiltjes zijn juist bijna zo licht als de pleister. Er zijn dus twee soorten steen. | F65730, x 0-640, y 520-1360 | corrigeert W28: de grote bogen zijn niet licht. Op F65729 lijken ze lichter door strooilicht |

## Het model nu

- Kleuren in `interieur.toml` [kleur]: `steen` is de donkere steen, `zuil` die van de schachten, `snijwerk` de lichte
  steen van ringen, kapitelen en ramen, `rib` de baksteen. Het baksteenverband staat in
  `bouwlib/interieur_materialen.py`.
- Boogring en blokken hebben dezelfde steen. De kapiteeltjes van de bundels ook.
- Geen extra geometrie.

## Interpretatie

- Alle tinten (C). Zwart-witfoto's geven licht en donker, geen kleur.
- Platen uit 1890-1895 zagen blauw licht en rood bijna zwart. Bij het vergelijken is het model daarom omgerekend met
  65% blauw, 35% groen en geen rood. De baksteen kan in het echt dus lichter zijn geweest dan de foto toont.
- Beide foto's hebben strooilicht: zwart ijzer meet 0,14 van de pleister op F65730 en 0,26 op F65729, in het model 0,04.
  Donkere delen zijn op de foto dus lichter dan ze waren. De meting per vlak staat in het logboek van 23 december 2026.

## Onderdelen

-

## Open vragen

- Waren de banden van steen of geverfd?
- Hoe donker was de steen? Op F65730 mag de voorste boog donkerder, op F65729 is het model juist te donker.
- Welke kleur had de baksteen: donkerrood-bruin, of verglaasd? Zie 0.3 (bestektekst, atlas van Peters).
