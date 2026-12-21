# B1.12 Wanden en bogen in twee tinten

*G0228 Station › Binnen › Vestibule › Twee tinten* · issue: nog aan te maken · [terug naar de vestibule](../README.md)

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
| F65731 | 1892 | donkere banden van ca. 0,6-0,8 m in lichte wanden; zes baksteenlagen per donkere band op de ingezette zuiltjes | ritme van de banden |
| F33161 | 1892 | bogen met een getande rug van afwisselend donkere en lichte blokken | bogen |
| F65730 | 1895 | het hele beeld (W12) | samenhang |
| F65733 | 1892 | gewelfribben met lichtere lint- en stootvoegen | ribben |
| HUA-beeldbank 152535 | 1945-1947 | banden en blokken nog zichtbaar | **bestonden tot 1944** |
| F65729 | 1895 | bogen, pijlers en nissen van dichtbij | verschil tussen grote en kleine bogen (W28) |

## Wat we weten

`interieur.toml` [kleur] en [detail] (C):

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Donkere banden in de wanden | ca. 0,6-0,8 m hoog | F65731, F33161 | B |
| Bogen | getande rug, blokken afwisselend licht en donker | F33161, F65730 | B |
| Pijlers boven de kapitelen | ca. zes lagen donkere baksteen per lichte steen | F65731 | B |
| Baksteen | laag ca. 67 mm, steen ca. 184 mm | F65731, F65733 | C |
| Kleuren | licht kalkpleister, grijsbeige hardsteen, roestbruine ribben | interpretatie | C |

## Waarnemingen

| Nr | Wat | Bron | Waarom |
|---|---|---|---|
| W12 | Wanden met horizontale donkere banden, bogen met afwisselend lichte en donkere blokken, pijlers met donkere lagen | F65730, F33161, F65731 | bepaalt het karakter van de hal; nu vlak en licht in het model |
| W28 | De grote bogen tussen zuilen en wanden zijn van lichte steen met een getande rug, zonder donkere blokken. De kleine bogen (de nissen met schilderingen, de wapennis, de gaanderij) hebben afwisselend lichte en donkere blokken. Boven de kapitelen: een kern van donkere baksteen met lichte blokken om de circa zes lagen. | F65729 | verfijnt W12: niet elke boog heeft donkere blokken; toets aan F33161 |

## Het model nu

- Code: `bouwlib/interieur_materialen.py`, `bouwlib/interieur_bogen.py` (`gestreept`). Kleuren in
  `interieur.toml` [kleur].
- Gestreepte zuiltjes en roestrode ribben bestaan. De wanden en bogen zijn vlak crème met een paar dunne
  lijsten; de banden en de blokken ontbreken.
- Op de foto's lijkt de baksteen bijna zwart; in het model is hij roestrood en lichter.

## Interpretatie

- Alle tinten (C). Zwart-witfoto's geven licht en donker, geen kleur.

## Onderdelen

-

## Open vragen

- Waren de banden van steen of geverfd?
- Welke kleur had de baksteen: donkerrood-bruin, of verglaasd? Zie 0.3 (bestektekst, atlas van Peters).
