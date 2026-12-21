# A3 Luifel

*G0228 Station › Buitenkant › Luifel* · issue: nog aan te maken · [terug naar de buitenkant](../README.md)

## Wat het is

De houten, met leien gedekte kap over de volle breedte van de middenbouw, boven de deuren. Aan de gevel op
consoles; aan de voorkant een geschulpte daklijst met hangstijlen. Boven de ingang een eigen schild met
een klok op de dakrand. Volgens de kranten van 1894 van Amerikaans grenen.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3205 | 1:100 (59 px/m) | luifel van voren: drie delen, middenschild met klok, hangstijlen | x 3170-4960, y 3590-3820 |
| HUA 959-3209 (doorsnede GH) | 1:50 (118 px/m) | luifel van opzij: lessenaarsdak op driehoekige consoles met krullen, geschulpte lijst, hangstijlen met knop | x 4300-5300, y 3700-5200 |

Werkuitsneden (lokaal, niet in git): `vg_midden.jpg`, `gh_luifel_gevelprofiel.jpg`.

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| GN11218 | 1935 | gedraaide hangstijlen, meloenvormige knoppen | gebruikt in ronde 19 |
| GN11219 | 1935 | klok op de luifel, gezaagde punten, schulpen | gebruikt in ronde 19 |
| GN8177, F33007 | ca. 1930 | luifel en klok | controle |
| F45954 | 1930 volgens het archief; het beeld is ouder (paardentram) | luifel al aanwezig | ouderdom |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Aanzet aan de muur | 6,75-6,8 m | 3205 | B |
| Dakrand (goot) | 4,8-5,05 m | 3205 | B |
| Uitsprong | 3,8 m | 3209 | B |
| Consoles en hangstijlen | assen uit 3205 | 3205 (`gebouw.toml` [luifel]) | B |
| Klok op de rand | hart 5,90 m, doorsnede 0,87 m | GN8177, F33007 (ronde 19) | B |
| Hout | Amerikaans grenen; leien | kranten 1894 | A |

## Waarnemingen

-

## Het model nu

- Gedaan in ronde 19: `luifel()` in `bouwlib/pleinluifel.py` r. 139, met `dakschild()`, `windveer()`,
  `hangstijl()`, `console()`; de klok in `luifelklok()` (`bouwlib/uurwerk.py` r. 86). Alle maten in
  `gebouw.toml` [luifel], met methode en bronnen.
- In dit onderzoek geen afwijking van de tekening gevonden.

## Interpretatie

- Profielen, kleuren en de plaatsing van de sporen zijn C (zie `gebouw.toml` [luifel]).

## Onderdelen

-

## Open vragen

- Kleur van hout en schulprand: zie 0.3.
