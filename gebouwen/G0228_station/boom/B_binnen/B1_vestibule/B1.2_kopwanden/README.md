# B1.2 Kopwanden

*G0228 Station › Binnen › Vestibule › Kopwanden* · issue: nog aan te maken · [terug naar de vestibule](../README.md)

## Wat het is

De korte wanden aan de zuid- en noordkant van de vestibule. Ze zijn geleed in vier vakken, met boven, op
de hoogte van de gaanderij, geschilderde landschappen (B1.2.1).

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3210 | 1:50 (118 px/m) | zuidwand: vijf lisenen met vier verdiepte vakken op de gordelassen (ca. 3,3 / 2,9 / 2,9 / 3,1 m); **geen openingen** | x 1850-2500, y 2000-3900 |
| HUA 959-3210 | 1:50 | noordwand: dezelfde vier vakken; **twee openingen van ca. 0,97 m** in de twee vakken aan de pleinzijde; in de pleinhoek achter de wand de wenteltrap van de traptoren (A4) | x 5550-6200, y 2000-3900 |
| HUA 959-3203 | 1:100 | achter de noordwand: garderobe en gang | x 2600-5300, y 2600-4400 |
| HUA 959-3211 | 1:50 | langs de kopwanden geen gaanderij, alleen een richel van ca. 0,2 m | |

Werkuitsneden (lokaal, niet in git): `t10_kopwand_links.jpg`, `t10_kopwand_rechts.jpg`,
`t10_kopwand_rechts_deur.jpg`.

## Foto's

| Foto | Jaar | Wat | Gebruik |
|---|---|---|---|
| F65730 | 1895 | één blinde boog per vak, gebandeerde zuiltjes die doorlopen naar het gewelf; schilderingen boven | geleding, schilderingen |
| F65731 | 1892 | dezelfde wand, bovenzone nog kaal, geen galerij | toestand bij de bouw |
| ZN36252 | 1892 (onzeker) | twee deuren in een kopwand | past bij de noordwand als de afdruk gespiegeld is |
| HUA-beeldbank 152535 | 1945-1947 | bogen en schilderingen nog zichtbaar | bevestigt de toestand tot 1944 |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Wanddikte kopwand | ca. 0,42 m | 959-3210 (50 px) | A |
| Vakken | vier, op de gordelassen | 959-3210 | A |
| Openingen zuid | geen | 959-3210 | A |
| Openingen noord | twee, ca. 0,97 m breed, aan de pleinzijde | 959-3210, 959-3203 | A |

## Waarnemingen

- W10 (schilderingen): zie [B1.2.1](B1.2.1_schilderingen.md).

## Het model nu

- Code: `bouwlib/interieur_inrichting.py` (`wandwerk`), `bouwlib/interieur.py`.
- Zes gelijke blinde bogen in plaats van vier vakken; twee dienstdeuren in het midden van de zuidwand
  (niet getekend); de noordelijke openingen staan niet op de plek van de tekening; een doorgaande richel
  met hek en zeven zuiltjes langs beide kopwanden (de tekening heeft alleen een richel van ca. 0,2 m).

## Interpretatie

- De deuren op ZN36252 horen vermoedelijk bij de noordwand, als de afdruk gespiegeld is (C; het opschrift
  op de foto is onleesbaar).

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| B1.2.1 | Schilderingen in de bovenzone | [dossier](B1.2.1_schilderingen.md) | open |

## Open vragen

- Is ZN36252 gespiegeld afgedrukt?
- Waar komen de twee deuren in de zuidwand van het model vandaan?
