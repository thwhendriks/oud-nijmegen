# E4 Tram

*G0228 Station › Omgeving › Tram* · issue: nog aan te maken · [terug naar de omgeving](../README.md)

## Wat het is

Alles van de tram op en bij het plein: sporen en bovenleiding, het tramhuisje (wachthuis met klokhuisje) en,
in de toestand van 1892, de remise en het bureau van de stoomtram. In 1892 was er een stoomtram (remise
naast het station); in 1919 lopen er sporen van de "Nymeegsche Tram Mij" en een gemeentelijke tram met een
keerlus; in de jaren dertig liggen er sporen in bogen over het plein, met een halte voor het voorplein.

## Tekeningen

| Blad of kaart | Schaal | Jaar | Wat | Uitsnede |
|---|---|---|---|---|
| HUA 959-3201 | 1:200 | 1892 | "Remise v/d Stoomtram", "Bureau Stoomtram"; geen sporen getekend; streeplijnen in de straten (betekenis onzeker) | x 5100-6900, y 2500-4800; x 3100-5600, y 4400-5400 |
| SS-schaaltekening 1919 | 1:2000 | 1919 | sporen "Nymeegsche Tram Mij", diagonaal spoor, keerlus, "Wh." | x 1950-2750, y 130-400 |
| Luchtfoto 1936 | 0,2466 m/px | 1936 | sporen, trams en bussen, tramhuisje | x 1100-1700, y 950-1600 |

Meetwaarschuwing 959-3201: 0,93 graden gedraaid; coördinaten gecorrigeerd (formule in [E](../README.md)).

## Foto's

GN8177, GN8178, F33007, F45954, F67796, KLM 809779 en 161887, GN5833-5835, GN1169-A: zie de onderdelen.

## Wat we weten

Zie de onderdelen.

## Waarnemingen

WE5 en WE6: zie [E4.2](E4.2_tramhuisje.md) en [E4.1](E4.1_sporen_en_bovenleiding.md).

## Het model nu

- `bouwlib/omgeving.py`: `spoor()` (twee groefrails, spoorwijdte 1,067 m), `boog()`, `mast()`
  (vakwerkmast), `tramhuisje()`, `tram()` (niet gebruikt: `trams = []`).
- `gebouw.toml` [[omgeving.sporen]], [omgeving] `tramhuisje`, `masten`, `rijdraad_hoogte_m`.

## Interpretatie

-

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| E4.1 | Sporen en bovenleiding | [dossier](E4.1_sporen_en_bovenleiding.md) | wijkt af |
| E4.2 | Tramhuisje (wachthuis met klokhuisje) | [dossier](E4.2_tramhuisje.md) | wijkt af (ligging) |
| E4.3 | Remise en bureau van de stoomtram (1892) | [dossier](E4.3_remise_stoomtram.md) | toestand in het peiljaar onbekend |

## Open vragen

- Welke tramlijnen reden in 1935-1939 over het plein, en waar lag de halte?
