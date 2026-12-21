# E Omgeving

*G0228 Station › Omgeving* · issue: nog aan te maken · [terug naar de boom](../README.md)

## Wat het is

Het Stationsplein vóór het station en de straten eromheen: voorplein, trottoirs, rijbanen, plantsoenen,
eilanden, tram, kiosken en lichtmasten. Het plein staat op de voorgrond van elk vooraanzicht.

**Twee toestanden.** De situatietekening van 1892 (HUA 959-3201) toont het ontwerp: een plein met
keien en klinkers, twee grote plantsoenen, een elektrische lantaarn op de as en een remise van de stoomtram.
In de jaren dertig was het plein heringericht: een geplaveid voorplein met tramhuisje, een noordeiland met
een gebouw, een kleiner zuidplantsoen en tramsporen met een keerlus. Volgens de regel van het project zijn
tekeningen en kaarten de basis: voor 1892 is dat 959-3201; voor het peiljaar zijn het de SS-tekening van
1919, de luchtfoto van 1936 en de verwoestingskaart van 1946. Foto's controleren en sturen bij.

| Onderdeel | Ontwerp 1892 (959-3201) | Jaren dertig (1919, 1936, 1946, foto's) |
|---|---|---|
| Voor de gevel | trottoir tot Y ≈ −2,7, voor de middenbouw tot −3,9, rond de bordessen tot −6,9 | geplaveid voorplein voor de middenbouw tot een band op Y ≈ −28 tot −35 |
| Lantaarn | elektrische lantaarn op de as, (−0,3; −31,5) | lichtmast met drie armen op het voorplein, ca. (−6; −14) |
| Zuid | plantsoen 70 x 36 m, X −90..−20, Y −10..−47 | vijfhoekig plantsoen X ≈ −46..−77, Y ≈ −14..−41, met populieren en een kiosk |
| Noord | driehoekig plantsoen X 19,5..42, Y −11..−32 | driehoekig eiland met een langgerekt gebouw, X ≈ 28..52 |
| Tram | remise en bureau van de stoomtram; geen sporen getekend | sporen in bogen, keerlus, tramhuisje op ca. (−18; −12) |
| Straten | Diemerbroekstraat langs het plein, Stationsweg in twee armen met middenplantsoen, Spoorstraat | Burgemeester van Schaeck Mathonsingel met plantsoenstroken; plantsoen voor het Oranje Hotel |

## Tekeningen

| Blad of kaart | Schaal | Jaar | Wat | Uitsnede of kader |
|---|---|---|---|---|
| HUA 959-3201 (blad 1, "Situatie v/h Hoofdgebouw met Voorplein en Hoofdperron") | 1:200 (29,5 px/m) | 1892 | plein, trottoirs, bestrating, plantsoenen, lantaarn, straten, remise, peilen, riolering | plein x 700-6900, y 2650-5400 |
| SS-schaaltekening "Station Nijmegen" (sporenplan.nl, collectie Van de Meene) | 1:2000 (0,436 m/px, geijkt op de luchtfoto 1936) | januari 1919 | tramsporen, keerlus, wachthuisje, kruisvormig object | x 1950-2750, y 130-750 (blad omgekeerd: plein boven, noord links) |
| Luchtfoto 1936, gemeente Nijmegen (WMS laag 1936_lufo) | 0,2466 m/px | 1936 | het plein van boven | x 680-1880, y 652-1852 van de uitsnede RD 186800-187400 / 428110-428710 |
| Verwoestingskaart van de omgeving van het station, Gelders Archief 0039 inv. 12798-0002 | 1:1250 (ca. 4,4 px/m, geijkt op de lengte van het hoofdgebouw) | juli 1946 | stratenplan, eilanden, plantsoen, verwoeste gebouwen | x 1500-2300, y 1150-2300 |
| HUA 959-3350 | 1:1000 | 1902 | emplacement; het plein valt buiten het blad | - |

**Meetwaarschuwing 959-3201.** Het blad is ongeveer 0,93 graden gedraaid opgenomen: de zuidelijke
voorgevelhoek van het hoofdgebouw ligt op (x 2085, y 3018), de noordelijke op (x 5400, y 3072). Aan de
randen van het plein scheelt dat meters. Alle modelcoördinaten uit 959-3201 in de dossiers van E zijn
gecorrigeerd:

dx = x − 3742,5; dy = y − 3045; u = dx·cos θ + dy·sin θ; v = −dx·sin θ + dy·cos θ (θ = 0,93°);
**X = −1,65 + u/29,5; Y = 0,6 − v/29,5**.

**SS-tekening 1919 naar modelstelsel:** X = (2262 − x)·0,436; Y = 1,45 + (y − 332)·0,436 (middenrisaliet
x ≈ 2262, straatgevel y ≈ 332, volgens de notities bij de kaarten). Onzekerheid ca. 3 procent plus 1 px.

**Luchtfoto 1936 naar modelstelsel:** geankerd op het RD-punt uit `gebouw.toml` (187109, 428403) plus 7 m
naar het plein, lengteas 14 graden. Pleinelementen die ook op de kaart van 1946 en op GN8177 voorkomen
(tramhuisje, zuidplantsoen, noordeiland, middenplantsoen) komen dan ca. 10 m te ver naar het zuiden en ca.
5 m te ver naar het gebouw uit. De waarden uit de luchtfoto in deze dossiers zijn met (+10; −5) gecorrigeerd
en hebben betrouwbaarheid C.

**Verwoestingskaart 1946 naar modelstelsel:** geankerd op de twee hoeken van de voorgevel van het hoofdgebouw
op de kaart; nauwkeurigheid enkele meters (C/B).

**Peil.** "Peil = bovenk. Spoorstaaf = 23,80 + AP" (verklaring op 959-3201, x 6200-7100, y 4550-5250).
Het plein ligt op 0,36 tot 0,56 + P.

Werkuitsneden van het onderzoek van 21-12-2026 (lokaal, niet in git): `3201_plein_links_x700_y2700.jpg`,
`3201_plein_midden_x3100_y2650.jpg`, `3201_plein_rechts_x5100_y2500.jpg`, `3201_straten_links_x700_y4400.jpg`,
`3201_straten_rechts_x3100_y4400.jpg`, `3201_legenda_x6200_y4550.jpg`, `sporenplan1919_plein_3x.jpg`,
`sporenplan1919_station_2x.jpg`, `lufo1936_gedraaid_raster10m.png` (in modelassen, raster 10 m, zonder de
correctie van (+10; −5)), `lufo1936_plein_zoom2x_x1100_y950.png`, `verwoesting1946_stationsplein_x1500_y1150_2x.jpg`.

## Foto's

| Foto | Jaar (archief) | Wat je ziet | Gebruik |
|---|---|---|---|
| GN8177, GN8178 | ca. 1930 (zie WE4) | voorplein van dichtbij: bestrating, band, tramhuisje met klokhuisje, lichtmast, telefooncel, vlaggenmast, gedenkteken | ligging op het plein; GN8177 heeft een geijkte camera in `gebouw.toml` |
| GN285 | ca. 1930 | hoog, frontaal: voorplein met afgeronde hoeken, tramhuisje links, gebouw op het noordeiland rechts | vorm voorplein |
| F33007 | 1930 | plein van rechts: tram, bussen, tramhuisje, sporen in de keien | sporen, tweede geijkte camera |
| F45954 | 1930 | vanuit het Oranje Hotel: tramhuisje, tram, plantsoen met hek en boog "Oranje Hotel" | plantsoen Oranje Hotel |
| F67796 | 1935 | KLM-luchtfoto, schuin van zuidoost, scherp | hele indeling in het peiljaar |
| HUA-beeldbank 809779, 161887 | 1930-1940 | KLM-luchtfoto's van zuidoost en noordoost | idem |
| F58063 | 1930 | luchtfoto van rechts | idem |
| F97122 | 1935 | prentbriefkaart; volgens het archief "op de voorgrond het tram wachtlokaal van de M.B.S. (Maas-Buurtspoorweg)" | functie van een paviljoen (WE3) |
| F93152, F93148 | 1932-1944 | hoog links voor; plein rechts met fabrieksschoorsteen | kiosk, controle |
| GN5833, GN5834, GN5835 | 1935-1938 | vanaf het station naar de singel: lichtmast op een eiland, plantsoen met hek, sporen, bovenleiding | plantsoen Oranje Hotel, sporen, masten |
| F91508 | 1936-1938 | prentbriefkaart Oranje Hotel met plantsoen | idem |
| L45261, F58050, F58052 | 1927, 1933 | luchtfoto's van de singel en het Keizer Karelplein | middenplantsoen |
| GN1169-A | 1941 | tramhuisje van dichtbij | tramhuisje (na het peiljaar) |

HUA-beeldbank 152540 (1945-1946) toont een noodhal; die zegt niets over het plein.

## Wat we weten

Zie de tabel bovenaan en de dossiers. Algemeen:

| Gegeven | Waarde | Bron | Betr. |
|---|---|---|---|
| Peil plein | 0,36-0,56 + P; voor het ketelhuis 0,80 + P | 959-3201 | A |
| Afwatering | straatkolken met roosters, riolen met peilen | 959-3201 (verklaring) | A |
| Bestrating 1892 | "Klinkerbestrating" langs het trottoir en voor het douanegebouw, "Kei-bestrating" op de rest van het plein | 959-3201 | A |

## Waarnemingen

| Nr | In kort | Dossier |
|---|---|---|
| WE1 | Voorplein loopt op GN8177 zonder rijbaan van de bordessen tot de band | [E1.1](E1_stationsplein/E1.1_voorplein.md) |
| WE2 | F67796 (1935): auto's geparkeerd langs de gevel van linkervleugel en middenbouw | [E1.1](E1_stationsplein/E1.1_voorplein.md), [E1.3](E1_stationsplein/E1.3_rijbanen_en_bestrating.md) |
| WE3 | F97122 (1935): "tram wachtlokaal van de M.B.S." op de voorgrond | [E5.1](E5_straatmeubilair/E5.1_kiosk.md), [E3.2](E3_noordeiland/E3.2_gebouw.md) |
| WE4 | Het gedenkteken met wielen en bliksem op GN8177 past eerder bij 1939 dan bij "ca. 1930" | [E5.3](E5_straatmeubilair/E5.3_telefooncel_vlaggenmast_gedenkteken.md) |
| WE5 | Luchtfoto 1936: dak van het tramhuisje als vierkant, schuin op de gevel | [E4.2](E4_tram/E4.2_tramhuisje.md) |
| WE6 | SS 1919: keerlus met wachthuisje vóór het douanegebouw | [E4.1](E4_tram/E4.1_sporen_en_bovenleiding.md) |

## Het model nu

- Code: `bouwlib/omgeving.py`, functie `bouw_omgeving(B, G)`, met `eiland()`, `_veelhoek_eiland()`,
  `spoor()`, `boog()`, `mast()`, `lantaarn()`, `tramhuisje()`, `kiosk()`, `boom()` en `tram()`.
- Sleutels: `gebouw.toml` [omgeving] (`plein_*`, `stoepen`, `eiland`, `tramhuisje`, `kiosk`, `lantaarns`,
  `masten`, `rijdraad_hoogte_m`, `trams`, `bomen`) en [[omgeving.sporen]].
- Methode volgens `gebouw.toml`: "Ronde 11: alle maten hieronder zijn met 1,14 vermenigvuldigd, omdat ze
  waren ingemeten met de oude, te kleine schaal; opnieuw inmeten volgt." Betrouwbaarheid C.
- Het model heeft: één vlak van keien (x ±182,4, y −182,4..15,5), stoepen langs de vleugels (y −2,9..1,5),
  één ovaal eiland (x −33,1..23,9, y −47,3..−17,7), tramhuisje, kiosk, één lichtmast, vier bovenleidingmasten,
  twee sporen en dertien bomen aan de zijkanten.
- Het ontbreekt aan: plantsoenen, het noordeiland en zijn gebouw, rijbanen en bestratingsverschil, het
  stratenplan. Tramhuisje, kiosk en lichtmast staan 15-20 m te ver van de gevel (zie E4.2, E5).
- Het RD-punt in `gebouw.toml` [ligging] (187109, 428403) heet daar "midden van de voorgevel", maar ligt op
  de luchtfoto van 1936 ongeveer 7 m achter de voorgevel, in het gebouw, en vermoedelijk ook ca. 10 m
  zuidelijker dan het midden van de middenbouw (C).

## Interpretatie

- Welke toestand in 1935-1939 gold, volgt uit de luchtfoto's van 1935-1936 en de kaart van 1946; tussen
  1936 en 1944 zijn wijzigingen niet uit te sluiten.

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| E1 | Stationsplein: voorplein, trottoir, rijbanen | [dossier](E1_stationsplein/) | wijkt sterk af |
| E2 | Plantsoenen | [dossier](E2_plantsoenen/) | ontbreekt |
| E3 | Noordeiland met gebouw | [dossier](E3_noordeiland/) | ontbreekt |
| E4 | Tram: sporen, tramhuisje, remise stoomtram | [dossier](E4_tram/) | wijkt af |
| E5 | Straatmeubilair: kiosken, lichtmast, telefooncel, vlaggenmast | [dossier](E5_straatmeubilair/) | wijkt af |
| E6 | Straten en rooilijnen | [dossier](E6_straten_en_rooilijnen/) | ontbreekt |

## Open vragen

- Het RD-punt van het gebouw: nameten op de luchtfoto van 1936 met de hoeken van het hoofdgebouw.
- Bestaat er een grootschalige gemeentekaart (1:1000-1:2500) van het plein tussen 1925 en 1944? Zie de
  notities bij de kaarten (Regionaal Archief Nijmegen, KPD-reeks; Kadaster).
