# B3 Buffetten, buffetkamer en kamer

*G0228 Station › Binnen › Buffetten* · issue: [#76](https://github.com/thwhendriks/oud-nijmegen/issues/76) · [terug naar Binnen](../README.md)

## Wat het is

De strook van ongeveer 6,3 m tussen de wachtkamer derde klasse (B2) en de restauratie (B4). In het midden
"Buffetten": een ruimte met aan beide kanten een buffetkast, open naar beide zalen, met daarvoor in elke
zaal een toonbank. Aan de perronzijde een "Kamer" (op 959-3201 "Buffetkamer"), aan de pleinzijde een
tweede "Kamer". Aan de pleinzijde ook de achtkantige traptoren met de ingang van de woning van de
restaurateur ("Ing. W.") en, in de hoek met B2, een wenteltrapje dat vermoedelijk naar de kelder gaat.
Rotterdamsch Nieuwsblad 2-5-1894: "Door de buffetten is de restauratie gescheiden van de wachtkamer 3e
klasse."

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3203 | 1:100 (59 px/m) | Kamer, Buffetten met twee buffetkasten, Kamer, traptoren "Ing. W.", wenteltrapje | x 1120-1620, y 2900-3900 |
| HUA 959-3201 | 1:200 | dezelfde indeling, met de namen "Buffetkamer", "Buffetten", "Kamer" | x 2380-2580, y 2590-3080 |
| HUA 959-3208 | 1:100 | erboven, onder het vleugeldak: Provisiek met "Lift", Portaal, Gang, Priv., Bergplaats en de achtkantige trap (B11) | x 3370-3750, y 3990-4880 |
| HUA 959-3202 | 1:200 | fundering van deze strook | x 2550-2750, y 3550-3980 |

Werkuitsneden (lokaal, niet in git): `3203_c1_x450_y2750.jpg`, `3201_links_x2050_y2500.jpg`,
`3208_woning_restaurateur_x2600_y3700.jpg`.

Geen doorsnede: de lijn I-K (959-3203, y 3328) loopt hier dwars doorheen, maar dat blad is niet gescand.

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| F33162 | 1892 | door de nis in de noordwand van B2 de westelijke buffetkast: glasdeuren en planken, een lage boog erboven | de enige blik in deze ruimte |

Er is geen andere foto gevonden, ook niet bij de tweede zoektocht van 23-12-2026 (waar gezocht is: [0.2.8](../../0_algemeen/0.2.8_het_station_in_gebruik.md)). F33162 is voor B2 met
een berekende camera nagemeten; de maten van de opening en de kast staan bij issue
[#75](https://github.com/thwhendriks/oud-nijmegen/issues/75) en komen met die pull request in het dossier van B2.

## Wat we weten

**Kranten** (Rotterdamsch Nieuwsblad 2-5-1894 en Algemeen Handelsblad 8-8-1894, zie 0.2.8): de buffetten scheiden de restauratie van de wachtkamer 3e klasse.

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Kamer (Buffetkamer) | x −47,3 tot −41,1; y 11,4 tot 14,9; ca. 6,3 x 3,5 m; één opening naar het perron | 959-3203 (x 1190-1560, y 2945-3150); naam 959-3201 | A |
| Buffetten | x −47,3 tot −41,1; y 4,6 tot 11,3; ca. 6,3 x 6,7 m | 959-3203 (y 3160-3550) | A |
| Buffetkasten | twee, elk L-vormig, langs de west- en de oostwand (x −47,3 tot −45,8 en −42,6 tot −41,1) | 959-3203 | A |
| Kamer aan het plein | x −44,4 tot −41,1; y 1,5 tot 4,3; ca. 3,2 x 2,8 m | 959-3203 (x 1365-1555, y 3570-3735) | A |
| Traptoren "Ing. W." | achtkantig, x −47,5 tot −44,5, y 1,3 tot 4,6, ca. 3,0 m breed; wenteltrap; buitendeur met stoep aan het plein op x ca. −46,1 | 959-3203 (x 1180-1360, y 3550-3750); 959-3208 | A |
| Wenteltrapje | x −48,4 tot −46,8; y 4,3 tot 6,0; in de hoek met B2 | 959-3203 | B |
| Lift (spijslift) | vanuit de provisiekamer naast de keuken van de woning; komt uit in het westelijke deel van de buffetten, ca. x −46,9, y 10,1 | 959-3208 ("Lift") | B |
| Kelder | onder de pleinhelft van B2 | 959-3202 | A |
| Hoogte | geen doorsnede; de strook ligt onder het vleugeldak; vergelijk B5: plafond ca. 5,65 m boven de vloer | 959-3209 (in B5) | B |

## Waarnemingen

Gelezen op 23-12-2026; alle bronnen met link in [0.2.8](../../0_algemeen/0.2.8_het_station_in_gebruik.md).

| Code | Waarneming | Bron | Betrouwbaarheid |
|---|---|---|---|
| W1 | in 1922 vraagt een advertentie een juffrouw voor "het 2e klas buffet": het buffet had dus een kant voor de tweede klasse (B4) en een voor de derde (B2), zoals de plattegrond toont | Het nieuws van den dag 28-6-1922 | B |
| W2 | bij een inbraak in januari 1935 verdwenen sigaren, chocolade, bonbons en drank: dat lag er in het peiljaar te koop | Dagblad van Noord-Brabant 1-2-1935 | B |
| W3 | de keuken van de restaurateur kreeg in 1917 een vloer van harde tegels op beton in plaats van hout, en meer daglicht. Dat is vermoedelijk de keuken op de verdieping (B11), waar de lift van de provisiekamer op uitkomt | jaarverslag 1917 | A; de plek C |

## Het model nu

- Er is geen interieur. De strook valt binnen de schil van de linkervleugel.
- De traptoren "Ing. W." bestaat aan de buitenkant als ronde toren (`gebouw.toml` [linkerpaviljoen] toren,
  x −46,1, y 2,6, straal 1,5); op 959-3203 en 959-3208 is hij achtkantig (zie 0.1.2).

## Interpretatie

- De twee toonbanken in B2 en B4 staan voor openingen in de wanden van deze strook; F33162 toont de
  westelijke. Dat de oostelijke er net zo uitzag, is een aanname (C).
- Het wenteltrapje gaat vermoedelijk naar de kelder onder B2 (C).

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| B3.1 | Buffetkasten (twee) | - | geen model |
| B3.2 | Buffetkamer | - | geen model |
| B3.3 | Kamer aan het plein | - | geen model |
| B3.4 | Trap van de woning (traptoren "Ing. W.", buiten: zie A7.2) | - | buiten als ronde toren |
| B3.5 | Wenteltrapje en lift | - | geen model |

## Open vragen

- Het Rotterdamsch Nieuwsblad van 2-5-1894 schrijft over de wachtkamer derde klasse en de restauratie:
  "Door een gang zijn beide aan de perronzijde verbonden." Op 959-3203 ligt daar een kamer (959-3201: Buffetkamer). Was die kamer de
  gang, of is de indeling gewijzigd?
- Hoe zagen de oostelijke buffetkast en de opening naar de restauratie eruit? Niets gevonden (23-12-2026).
- Waar precies kwam de lift uit?
