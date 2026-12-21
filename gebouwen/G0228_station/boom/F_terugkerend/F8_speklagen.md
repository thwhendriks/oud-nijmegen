# F8 Speklagen, boogstenen en hoekblokken

*G0228 Station › Terugkerende elementen › Speklagen, boogstenen en hoekblokken* · issue: nog aan te maken ·
[terug naar de terugkerende elementen](README.md)

## Wat het is

Het metselwerkpatroon van alle gevels: rode baksteen met horizontale banden van een lichte steen
(speklagen), boogstenen die om en om licht en donker zijn, en lisenen en hoeken met lichte blokken. Het
bepaalt van een afstand de hele kleur en het ritme van het gebouw. Nieuw element in de boom: het komt in
elk bouwdeel voor en wordt in het model al door één functie gemaakt.

Komt voor in: alle bouwdelen van A, ook de torens ([A4](../A_buitenkant/A4_traptoren/README.md),
[A7.2](../A_buitenkant/A7_zuidelijk_hoekgebouw/A7.2_zuidtoren.md), [A8.2](../A_buitenkant/A8_noordelijk_hoekgebouw/A8.2_noordtoren.md)).

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3205 | 1:100 (59 px/m) | banden op een pijler van de linkervleugel, als dubbele lijnen | x 1640-1760, y 3600-4020 |
| HUA 959-3205 | 1:100 | banden over de hele gevel, ook door de torens en de topgevels | x 600-7450, y 2150-4050 |
| HUA 959-3207 | 1:100 (80-81 px/m) | banden op de eindgevels | noord x 2000-3350, zuid x 4220-5570, y 3850-5900 |

De tekening geeft geen kleur en geen arcering voor materiaal: alleen lijnen. Het materiaal van de banden
staat in de bestektekst, die niet gescand is (zie 0.2.2).

Werkuitsnede (lokaal, niet in git): `vg_pijler_banden_x1640_y3600_x3.png`.

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| GN8177 | ca. 1930 | sterk contrast: donkere baksteen, lichte banden; boogstenen om en om licht en donker; torenschacht gestreept | ritme en contrast in het peiljaar |
| GN8177 (uitsnede x 1450-2250, y 300-1300) | ca. 1930 | topgevel met banden en lichte boogstenen | idem |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Vleugel, tussen dorpel en geboorte | band van ca. 0,15-0,17 m om de ca. 0,85 m | 3205, x 1640-1760 | B |
| Middenrisaliet | stap 0,85 m, band 0,114 m | `gebouw.toml` [middenrisaliet], naar GN8177 | B |
| Boogstenen | om en om licht en donker | GN8177 | B |
| Plint | hardsteen, ca. 1,0-1,1 m hoog | 3205; `PLINT` in `station.py` r. 17 | B |
| Materiaal van de banden | lichte natuursteen (zandsteen of kalksteen) of gele baksteen | `gebouw.toml` [kleuren.natuursteen]: keuze | C |

## Waarnemingen

| Nr | Wat | Plek | Waarom | Peiljaar |
|---|---|---|---|---|
| WA4 | Lichte banden om de paar lagen over alle gevels en de torens, en boogstenen om en om licht en donker | GN8177 | het meest bepalende kenmerk van het gebouw van een afstand | 1930 |

## Het model nu

- Code: `speklagen()` in `bouwlib/geo.py` r. 314 (standaard stap 0,56 m, band 0,14 m); `hoekblokken()`
  r. 323; in de torens een eigen lus in `toren()` (`band_stap` 0,56). Gebruikt in alle gevels van
  `station.py`.
- Stap per bouwdeel: middenbouw 0,56 (standaard), middenrisaliet 0,85 (r. 164-165), vleugels 0,5 (r. 211),
  hoekgebouwen 0,5 (r. 281), topgevels 0,4-0,45.
- Wijkt af: in de vleugels geeft de tekening een stap van ca. 0,85 m met iets dikkere banden; het model
  heeft 0,5 m. De andere bouwdelen zijn niet nagemeten.

## Interpretatie

- De dubbele lijnen op de tekening zijn de boven- en onderkant van één band. (C)

## Onderdelen

-

## Open vragen

- Materiaal en kleur van de banden en blokken: zie 0.3.1 (bestektekst) en 0.3.2 (gebouwen van Peters).
- Liggen de banden overal op dezelfde stap, of per bouwdeel anders?
