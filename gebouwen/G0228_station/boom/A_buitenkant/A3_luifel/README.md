# A3 Luifel

*G0228 Station › Buitenkant › Luifel* · issue: nog aan te maken · [terug naar de buitenkant](../README.md)

## Wat het is

De houten, met leien gedekte kap over de volle breedte van de middenbouw, boven de deuren. Aan de gevel op
houten stijlen met een gesneden korbeel, die op natuurstenen zuiltjes staan; aan de voorkant een geschulpte
daklijst. Boven de ingang een eigen schild met een klok op de dakrand. Volgens de kranten van 1894 van Amerikaans grenen.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3205 | 1:100 (59 px/m) | luifel van voren: drie delen, middenschild met klok, zuiltjes | x 3170-4960, y 3590-3820 |
| HUA 959-3209 (doorsnede GH) | 1:50 (118 px/m) | luifel van opzij: lessenaarsdak op driehoekige consoles met krullen, geschulpte lijst, zuiltje met knop | x 4300-5300, y 3700-5200; zuiltje x 4684-4710, y 4360-4509; korbeel x 4700-4742, y 4278-4346 |

Werkuitsneden (lokaal, niet in git): `vg_midden.jpg`, `gh_luifel_gevelprofiel.jpg`.

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| GN11218 | 1935 | twee zuiltjes aan het linker zijvak van dichtbij: bladkapiteel met hoekkrullen, geribde bol; houten stijl met een gesneden bloem en een gesneden korbeel | beste bron voor vleugelzuiltje, stijl en korbeel (#251) |
| HUA 152772 | ca. 1945 | de zuiltjes na de brand, zonder luifel: vier aan het zijvak, een op de zijkant van de hoekpenant en twee aan de voorkant van de ingangspartij | aantal, plaats en de twee soorten (#251) |
| HUA 155204 | ca. 1945 | voorkant van de ingangspartij | voet van het ingangszuiltje (#251) |
| GN11219 | 1935 | klok op de luifel, gezaagde punten, schulpen | gebruikt in ronde 19 |
| GN8177, F33007 | ca. 1930 | luifel en klok | controle |
| F45954 | 1930 volgens het archief; het beeld is ouder (paardentram) | luifel al aanwezig | ouderdom |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Aanzet aan de muur | 6,75-6,8 m | 3205 | B |
| Dakrand (goot) | 4,8-5,05 m | 3205 | B |
| Uitsprong | 3,8 m | 3209 | B |
| Stijlen en zuiltjes | assen uit 3205; op de zijkant van de hoekpenanten midden op het stuk dat voor de gevel uitsteekt, 0,23 m voor het gevelvlak | 3205 (`gebouw.toml` [luifel]); GH, HUA 152772 | B |
| Aantal zuiltjes | 14: acht aan de zijvakken, vier aan de voorkant van de ingangspartij en twee op de zijkant van de hoekpenanten | HUA 152772, 155204; GH; F65727 | A |
| Materiaal | natuursteen: licht als de speklagen, en na de brand blijven ze staan als de luifel weg is | HUA 152772 | A |
| Zuiltje aan zijvak en zijkant | 1,00 m lang, schacht 0,14 m dik, bol 0,23 m (gebouwde maat) | GN11218, HUA 152772 | A |
| Zuiltje aan de ingang | 1,10 m lang, met een vaasvorm en een kussen onder de schacht | HUA 155204, 152772 | B |
| Houten stijl | 0,15 m breed, 0,17 m voor de penant; bloem met acht blaadjes vlak boven het zuiltje | GN11218; GH 0,167 m | A |
| Korbeel | S-vorm met een grote en een kleine voluut op de zijkant, gesneden voorkant | GH; GN11218 | A vorm, B het blad op de voorkant |
| Klok op de rand | hart 5,90 m, doorsnede 0,87 m | GN8177, F33007 (ronde 19) | B |
| Hout | Amerikaans grenen; leien | kranten 1894 | A |

## Waarnemingen

- **De zuiltjes zijn korter gebouwd dan getekend.** 959-3205 tekent 1,30 m en doorsnede GH 1,27 m (tekenmaat), met de bol 0,2 m
  onder de speklaag van 4,02. Op GN11218 hangt de bol ter hoogte van die speklaag: het zuiltje is zestien steenlagen lang, 1,04 m in
  tekenmaat en 1,00 m gebouwd. De ingangszuiltjes zijn ongeveer 0,1 m langer (#251).
- **GH tekent draaiende ribben op de bol**; op de foto's lopen ze recht omlaag.
- **Het zuiltje opzij van de ingang staat op de voorste penant, niet op de zijarm.** Doorsnede GH tekent het daar. Een camera op HUA 152772,
  gepast op de andere zuiltjes (4 tot 15 beeldpunten fout), legt het 0,22 m voor het gevelvlak: midden op de zijkant van de penant. Erboven
  zitten op die foto de resten van de stijl in het metselwerk. Daar stond dus ook een stijl met een schoor, die het zijschild van de luifel
  droeg. De foto en GH tonen de linkerkant; rechts is gespiegeld.

## Het model nu

- Gedaan in ronde 19: `luifel()` in `bouwlib/pleinluifel.py`, met `dakschild()`, `windveer()` en `console()`; de klok in
  `luifelklok()` (`bouwlib/uurwerk.py`). Alle maten in `gebouw.toml` [luifel], met methode en bronnen.
- Zuiltjes, korbeel en bloem (#251): `bouwlib/beelden/luifelzuil.py`, maten in `[bouwdeel.zuiltje]`, `stijl_m`, `trekregel_m` en
  `roosje_m`. Elk stuk is één vorm die veertien keer is geplaatst. Het webmodel houdt een paaltje met een knop, de lichte kijker een
  vereenvoudigd zuiltje.

## Interpretatie

- Profielen, kleuren en de plaatsing van de sporen zijn C (zie `gebouw.toml` [luifel]).

## Onderdelen

-

## Open vragen

- Kleur van hout en schulprand: zie 0.3.
- Onder het zuiltje op de hoekpenant zit op HUA 152772 een lichte plek van ca. 0,25 m, met de schaduw van de bol erop. Een steen, of
  een reparatie? Niet gemodelleerd.
- Het blad op de voorkant van het korbeel: op GN11218 is een hangende vorm met een rand eromheen te zien, de rest valt buiten beeld. C.
