# A9 Perrongevel

*G0228 Station › Buitenkant › Perrongevel* · issue: nog aan te maken · [terug naar de buitenkant](../README.md)

## Wat het is

De gevel van het hoofdgebouw aan het hoofdperron, over de volle lengte, onder en boven de perronkap. Beneden
een doorlopende rij deuren tussen lisenen om de 3,33 m (de benedenzone); daarboven het dak van de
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

| Foto | Jaar | Wat | Standpunt |
|---|---|---|---|
| [RAN F65728](https://hdl.handle.net/21.12122/241553) | 1894 | de zuidvleugel en de middenbouw, van heel dichtbij: deuren, bovenlichten, boogvelden, fries, sierankers, borden | `F65728` |
| [RAN F45949](https://hdl.handle.net/21.12122/364436) | 1895 | de middenbouw en de noordvleugel, tot de kopgevel | `F45949` |
| HUA-beeldbank 154648 | 1918-1923 | de hal; de gevel ligt in de schaduw | `HUA154648` |

Wat erop te zien is, met de plek op de foto en gemeten maten, staat in
[0.2.7 Perronfoto's](../../0_algemeen/0.2.7_perronfotos.md). De twee foto's van 1894 en 1895 zijn gevonden op 21-12-2026,
na het eerste onderzoek van deze gevel.

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Perron | 0,60 m boven het trottoir (getekend: 0,70 m) | F65728, F45949; zie WA27 en beslispunt 0.1.4 | B |
| Voet van de hoge vensters boven de kap | schuin metselwerk van 0,32 m onder het glas, tussen lichte blokken, zoals aan het plein | 3206 | A |
| Roeden van die vensters | overgenomen van het plein (F65727); er is geen foto van deze vensters | afgeleid | C |
| Goot van de vleugels | ca. 7,0 m boven het perron (7,5 m boven het trottoir volgens GH; 7,85 m in het model) | 3206, 3209 | B |
| Goot middenbouw | gelijk aan de voorgevel (ca. 13,0 m) | 3206 | B |
| Bovenvensters middenbouw | rondboog met twee lichten, ca. 8,0-11,5 m boven het trottoir | 3206 | B |

## Waarnemingen

| Nr | Wat | Dossier |
|---|---|---|
| WA27 | het perron ligt op de foto's 0,1 m lager dan getekend; vanaf het perron kloppen de banden met het blad; boog en fries liggen ca. 0,16 m lager | [A9.1](A9.1_benedenzone.md) |
| WA28 | siermetselwerk in de boogvelden, per vak een ander patroon | [A9.1](A9.1_benedenzone.md) |
| WA29 | 959-3206 is in de lengte ruim 1% te kort | [A9.1](A9.1_benedenzone.md) |
| WA30, WA31 | leiding naar het bord AFGIFTE BAGAGE; paaltje met knop op het perron | [A9.1](A9.1_benedenzone.md) |
| WA32 | rode sierstenen naast en in de bogen van de vleugels | [A9.1](A9.1_benedenzone.md) |
| WA33 | de muur is paarsbruin, donkerder en minder rood dan in het model | [A9.1](A9.1_benedenzone.md) |

## Het model nu

- Code: `perronzijde()` in `bouwlib/station.py`; de benedenzone staat in `bouwlib/perrongevel.py`. Sleutels `[perronzijde]` in
  `gebouw.toml`: `benedenzone`, `fries`, `sierankers`, `wand_hoogte_m` 7,85, `midden_boven`, `risaliet_boven`, `paviljoen_boven`,
  `kappen`.
- Terugkerende elementen: [F2](../../F_terugkerend/F2_dakkapel.md), [F4](../../F_terugkerend/F4_boogjesfries.md),
  [F5](../../F_terugkerend/F5_topgevel.md), [F6](../../F_terugkerend/F6_sierankers.md),
  [F8](../../F_terugkerend/F8_speklagen.md).

## Interpretatie

-

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| A9.1 | Benedenzone | [dossier](A9.1_benedenzone.md) | gedaan (#47), wacht op C1.2 |
| A9.2 | Borden | [dossier](A9.2_borden.md) | gedaan (#184): vier aan de noordkant, drie aan de zuidkant; opschriften aangenomen |

## Open vragen

- Zijn er foto's van de perronzijde van het hoofdgebouw uit 1930-1944? Zoeken in de beeldbanken.
