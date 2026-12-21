# E5 Straatmeubilair

*G0228 Station › Omgeving › Straatmeubilair* · issue: nog aan te maken · [terug naar de omgeving](../README.md)

## Wat het is

De losse objecten op het plein: kiosken, de lichtmast en lantaarns, de telefooncel, de vlaggenmast en een
tijdelijk reclameobject. De bovenleidingmasten staan bij [E4.1](../E4_tram/E4.1_sporen_en_bovenleiding.md),
het tramhuisje bij [E4.2](../E4_tram/E4.2_tramhuisje.md).

## Tekeningen

| Blad of kaart | Schaal | Jaar | Wat | Uitsnede |
|---|---|---|---|---|
| HUA 959-3201 | 1:200 | 1892 | "Electr. Lantaarn" op de as van het plein | x 3700-3830, y 3930-4060 |
| Overige kaarten | - | 1919-1946 | geen straatmeubilair getekend, behalve het kruisvormige object (E4.2) | - |

Meetwaarschuwing 959-3201: 0,93 graden gedraaid; coördinaten gecorrigeerd (formule in [E](../README.md)).

## Foto's

GN8177, GN8178 (ca. 1930), F67796 (1935), F93148, F93152 (1932-1944), F97122 (1935), GN5833, F91508: zie de
onderdelen.

## Wat we weten

Zie de onderdelen. Liggingen uit GN8177 zijn bepaald met de geijkte camera uit `gebouw.toml`
([[standpunt]] GN8177): een straal door het beeldpunt (pixels van het origineel, 3972 x 2688) tot het
maaiveld. Een fout van 5 px in de rij geeft 2 tot 4 m in Y. Betrouwbaarheid C.

## Waarnemingen

WE3 en WE4: zie [E5.1](E5.1_kiosk.md) en [E5.3](E5.3_telefooncel_vlaggenmast_gedenkteken.md).

## Het model nu

- `bouwlib/omgeving.py`: `kiosk()`, `lantaarn()`; `gebouw.toml` [omgeving] `kiosk`, `lantaarns`.
- Volgens het logboek (ronde 2) zijn voet en top van de lichtmast en de kiosk op GN8177 teruggerekend met de
  toen geldende camera; sinds ronde 11 alleen met 1,14 vermenigvuldigd, niet opnieuw ingemeten.

## Interpretatie

-

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| E5.1 | Kiosken | [dossier](E5.1_kiosk.md) | wijkt af (ligging), tweede kiosk ontbreekt |
| E5.2 | Lichtmast en lantaarns | [dossier](E5.2_lichtmast.md) | wijkt af (ligging) |
| E5.3 | Telefooncel, vlaggenmast en gedenkteken | [dossier](E5.3_telefooncel_vlaggenmast_gedenkteken.md) | ontbreekt (bewust, zie dossier) |

## Open vragen

- Zie de onderdelen.
