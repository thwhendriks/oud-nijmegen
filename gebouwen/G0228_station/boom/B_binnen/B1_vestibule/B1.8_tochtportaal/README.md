# B1.8 Tochtportaal (windvang)

*G0228 Station › Binnen › Vestibule › Tochtportaal* · issue: nog aan te maken ·
[terug naar de vestibule](../README.md)

## Wat het is

Het houten portaal met drie compartimenten achter de drie deuren aan het plein, tegen de tocht. Het
middelste steekt verder de hal in, met afgeschuinde hoeken en een klapdeur.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3210 | 1:50 (118 px/m) | deurtjes aan de halzijde op x 3565, 3965, 4365 (y 3835 en 3745); zijschotten op x 3765 en 4165 tot de buitendeuren op y 4135; middenlicht ca. 226 px recht, dan 90 px schuin terug | x 3050-4950, y 3450-4600 |
| HUA 959-3211 | 1:50 | het portaal met een dak | x 3050-4950, y 3450-4600 |

Werkuitsneden (lokaal, niet in git): `t10_windvang.jpg`, `t11_portaal_boven.jpg`.

## Foto's

| Foto | Jaar | Wat | Gebruik |
|---|---|---|---|
| F33161 | 1892 | het portaal van binnen; de kroon onder de drie bovenlichten | hoogte, kroon |
| F65731 | 1892 | het portaal links | vorm |
| F65729 | 1895 | het portaal schuin van binnen | kroon, glas, lambrisering (W20, W21) |

## Wat we weten

`interieur.toml` [windvang] (A):

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Asafstand | 3,39 m | 959-3210 | A |
| Middenfront | 1,92 m | 959-3210 | A |
| Uitbouw middelste deel | 0,76 m | 959-3210 | A |
| Zijschot | 2,54 m | 959-3210 | A |
| Hoogte | ca. 2,78 m | F33161 en F65731 (halve zuilhoogte) | C |

## Waarnemingen

| Nr | Wat | Foto en plek | Waarom |
|---|---|---|---|
| W20 | De bovenkant is gekanteeld, met een gesneden fries eronder. Glas in twee rijen, met gedraaide spijlen als roeden; daaronder dichte panelen; aan de voorkant deuren met groot glas. | F65729, x 1700-2448, y 1600-2550 | het model heeft een vlakke kroon |
| W21 | De tegellambrisering van de wand loopt door achter het portaal. | F65729, x 1700-1760, y 2080-2300, en door het glas | het portaal staat los voor de wand |

## Het model nu

- Code: `bouwlib/interieur_bureau.py` (`windvang`). Maten in `interieur.toml` [windvang].
- Volgt de tekening. De deuren staan open.

## Interpretatie

- De hoogte (C).

## Onderdelen

-

## Open vragen

- Vlakke kroon (F33161, 1892, en het model) of gekanteeld (F65729, 1895)? Was de kroon in 1892 nog niet
  af?
