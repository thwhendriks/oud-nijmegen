# B1.4 Gewelf

*G0228 Station › Binnen › Vestibule › Gewelf* · issue: nog aan te maken · [terug naar de vestibule](../README.md)

## Wat het is

De kruisgewelven boven de vestibule: een middenbeuk en twee zijbeuken, met gordels, diagonale ribben en
rozetten op de kruisingen. De kruin van de middenbeuk ligt op ongeveer 15 m.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3211 | 1:50 (118 px/m) | gewelfplan (rechterhelft): een ruitnet van diagonale ribben (ca. 0,18-0,21 m); gordels (ca. 0,25 m) als dubbele lijnen op y 2068, 2438, 2780, 3120 en 3488, met grote rozetten erop; kleine sluitringen in het hart van elke cel; halve rozetten aan wand en as; getrapte pijlers op de zuillijn met kraagstukjes op de hoeken | x 3900-6100, y 1750-3850 |

Werkuitsneden (lokaal, niet in git): `t11_gewelf_achter.jpg`, `t11_gewelf_voor.jpg`,
`t11_gewelf_pijler_detail.jpg`.

## Foto's

| Foto | Jaar | Wat | Gebruik |
|---|---|---|---|
| F65733 | 1892 | hoog langs de gewelven naar de vensterwand | vorm van de kappen, ribben |
| F65731 | 1892 | ribben van donkere baksteen met lichte blokken; geen zichtbare lengterib | ribben, kleur |
| HUA-beeldbank 152535 | 1945-1947 | gewelven verwoest; aanzetten en bogen nog zichtbaar | aanzetten |
| F65729 | 1895 | gewelven boven de kopwand en de gaanderij, met hangende ornamenten | ribben, ornament, gewelfjes (W26, W27) |

## Wat we weten

`interieur.toml` [gewelf] (A voor de indeling):

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Indeling | 6 kolommen, 4 rijen | 959-3211 | A |
| Diagonale rib | ca. 0,18 m | 959-3211 (21 px) | A |
| Gordel | ca. 0,25 m | 959-3211 (30 px) | A |
| Sluitringen | ca. 0,39 en 0,64 m | 959-3211 (46 en 76 px) | A |
| Kruin middenbeuk | ca. 15,0 m | kranten 1894 | B |
| Pijlhoogte van de kappen | ca. 1,50 m | 959-3211 en F65733, geschat | C |

## Waarnemingen

| Nr | Wat | Foto en plek | Waarom |
|---|---|---|---|
| W26 | Waar de ribben van donkere baksteen samenkomen, achterin bovenin, hangen uitgehakte knoppen met loofwerk naar beneden. | F65729, x 590-790, y 110-330 en x 760-920, y 440-640 | ornament dat het model mist |
| W27 | De traveeën van de gaanderij hebben eigen kleine ribgewelven, achter de zuiltjes op de rand. Ook de beschilderde nissen van de kopwand hebben een klein ribgewelf (W33). | F65729, x 600-950, y 80-560 | vorm van de gewelven boven gaanderij en nissen |

## Het model nu

- Code: `bouwlib/interieur_gewelf.py` (`gewelf`, `veld`, `rib`, `rozet`). Maten in `interieur.toml`
  [gewelf].
- Indeling en sluitstenen kloppen.
- Volgens het onderzoek van 21-12-2026 loopt er in het model een extra rib door elke rij rozetten
  (x ≈ -5, 0, +5), waardoor elk vak een rechthoek met een kruis wordt in plaats van een ruit. Nog te
  controleren met een aanzicht van het gewelf van onderen naast de uitsnede.
- De ribben zijn roestrood; op de foto's lijkt de baksteen bijna zwart (zie B1.12).

## Interpretatie

- Het hoogteprofiel van de gewelfkappen (C).

## Onderdelen

- Nog niet opgedeeld. Mogelijk later: ribben, gordels, rozetten en sluitringen.

## Open vragen

- Welke lijnen op 959-3211 zijn gordels en welke ribben, precies? Een aanzicht van het model naast de
  uitsnede maakt dat zichtbaar.
