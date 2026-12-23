# A9 Perrongevel

*G0228 Station › Buitenkant › Perrongevel* · issue: nog aan te maken · [terug naar de buitenkant](../README.md)

## Wat het is

De gevel van het hoofdgebouw aan het hoofdperron, over de volle lengte, onder en boven de perronkap. Beneden
een doorlopende rij deuren op het stramien van de voorgevel (de benedenzone); daarboven het dak van de
vleugels, de bovenvensters en de topgevel van de middenbouw ([A2.3](../A2_middenrisaliet/A2.3_topgevel_perron.md)),
de traptoren ([A4](../A4_traptoren/README.md)) en de verdiepingen van de hoekgebouwen. De perronkap zelf is
[C1](../../C_perron/).

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3206 | 1:100 (59 px/m) | de hele perrongevel, gezien vanaf het perron (noord links); perron op y ca. 4175 | x 600-7300, y 2350-4250 |
| HUA 959-3206 | 1:100 | middenbouw met risaliet en topgevel | x 2800-4900, y 2400-4250 |
| HUA 959-3206 | 1:100 | noordvleugel, benedenzone en dak | x 1000-2900, y 2950-4250 |
| HUA 959-3209 (doorsnede GH) | 1:50 (118 px/m) | aansluiting van de perronkap op de gevel | zie `3209_perronkap_aansluiting_x2150_y3750.jpg` |

Werkuitsneden (lokaal, niet in git): `pg_midden.jpg`, `pg_links.jpg`, `pg_noordpaviljoen.jpg`; van de
onderzoeker van de kap `3209_perronkap_aansluiting_x2150_y3750.jpg`.

## Foto's

Geen foto van de perrongevel van het hoofdgebouw van vóór 1944 gevonden bij dit onderzoek. HUA-beeldbank
154648 wordt in [C1](../../C_perron/) genoemd voor het perron.

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Perron | 0,7 m boven het trottoir | `gebouw.toml` [perronzijde]; zie beslispunt 0.1.4 | B |
| Goot van de vleugels | ca. 7,0 m boven het perron (7,5 m boven het trottoir volgens GH; 7,85 m in het model) | 3206, 3209 | B |
| Goot middenbouw | gelijk aan de voorgevel (ca. 13,0 m) | 3206 | B |
| Bovenvensters middenbouw | rondboog met twee lichten, ca. 8,0-11,5 m boven het trottoir | 3206 | B |

## Waarnemingen

-

## Het model nu

- Code: `perronzijde()` in `bouwlib/station.py` r. 371-455. Sleutels `[perronzijde]` in `gebouw.toml`:
  `wand_hoogte_m` 7,85, `assen_*`, `opening_*`, `deur_hoogte_m`, `midden_boven`, `risaliet_boven`,
  `paviljoen_boven`, `kappen`.
- Terugkerende elementen: [F2](../../F_terugkerend/F2_dakkapel.md), [F4](../../F_terugkerend/F4_boogjesfries.md),
  [F5](../../F_terugkerend/F5_topgevel.md), [F6](../../F_terugkerend/F6_sierankers.md),
  [F8](../../F_terugkerend/F8_speklagen.md).

## Interpretatie

-

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| A9.1 | Benedenzone | [dossier](A9.1_benedenzone.md) | wijkt af |
| A9.2 | Borden | [dossier](A9.2_borden.md) | ontbreekt; wacht op #47 en op een keuze |

## Open vragen

- Zijn er foto's van de perronzijde van het hoofdgebouw uit 1930-1944? Zoeken in de beeldbanken.
