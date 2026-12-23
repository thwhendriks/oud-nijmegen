# C Perron

*G0228 Station › Perron* · issue: nog aan te maken · [terug naar de boom](../README.md)

## Wat het is

Alles aan de spoorzijde van het hoofdgebouw, buiten de perrongevel zelf (die is A9): de overkapping van
het hoofdperron, het hoofdperron, de sporen, de tunnel met de toegangen, het middenperron met zijn kap en
gebouwtjes, en de keermuren met hekken aan de uiteinden. Op de tekeningen van bestek 1034 heet dit
"Overkapping hoofdperron", "Hoofdperron", "Middenperron", "Tunnels en toegang" en "Keermuren aan het
hoofdperron". Het middenperron en zijn kap zijn van een eerder bestek (1014, 1890). Een deel van die kap
bestaat nog.

## Tekeningen

Alle bladen staan in `station-tekeningen/tekeningen/3_perrons-kappen-tunnels/`. De schaal per blad staat
in `tekeningen.json`: 1:50 is 118 px/m, 1:100 is 59 px/m, 1:200 is 29,5 px/m. Op de detailbladen
(1:5) zijn maatcijfers in millimeters gegeven.

| Blad | Schaal | Wat | Dossier |
|---|---|---|---|
| HUA 959-3216, 3217, 3218 (blad 1-3) | 1:200 | situatie met riolering: perrons, sporen, kolommen, gebouwtjes, maatcijfers van de breedtes | C2, C3, C5 |
| HUA 959-3219, 3220 (blad 4-5) | 1:100, 1:20 | tunnels en toegang | C4 |
| HUA 959-3221 (blad 6) | 1:50 | overkapping hoofdperron: doorsneden DD, EE, FF, GG, met maatcijfers; hoge perronmuur | C1, C2 |
| HUA 959-3222 (blad 7) | 1:50, 1:100 | keermuren aan het hoofdperron | C6 |
| HUA 959-3223, 3224 (blad 25A, 28A) | 1:5 | smeedijzeren hek op de zuidelijke keermuur | C6 |
| HUA 959-3224-1, scan 03 tot en met 24 | 1:5 | constructie van de overkapping hoofdperron (blauwdrukken) | C1 |
| HUA 959-3348-1, scan 01 tot en met 12 | 1:5 | overkapping middenperron, bestek 1014 (blauwdrukken) | C5 |
| `details_bestek1014/` (HUA 959-3192 tot en met 3200) | divers | ijzerwerken, gegoten ijzeren ramen, hekken en leuningen middenperron | C4, C5 |
| HUA 959-3209 (doorsnede GH) | 1:50 | aansluiting van de hoge kap op de perrongevel | C1.1, C1.2 |

Werkuitsneden van het onderzoek van 21-12-2026 staan lokaal bij de onderzoeker (niet in git). De dossiers noemen ze bij naam.

## Foto's

| Foto | Jaar | Wat | Gebruik |
|---|---|---|---|
| HUA-beeldbank 154648 | 1918-1923 | het hoofdperron onder de hoge kap, kijkend langs de hal (vermoedelijk naar het noorden): beschot, vakwerkspanten, lichtband, lage kap, bollampen, tunnelhelling | de controle van C1, C2 en C4 |
| HUA-beeldbank 809779 | 1930-1940 (KLM) | het hele emplacement van boven | lengte van de kappen, middenperron |
| HUA-beeldbank 161887 | 1930-1940 (KLM) | luchtfoto | niet bekeken voor dit deel |
| F58063, F67796 (`referenties/`) | | luchtfoto's | niet bekeken voor dit deel |
| F65728 | 1894 | het eerste perron onder de kap, in de lengte: perrongevel met deuren, trapgat naar de tunnel met hek, klinkers, lampen | C2, C4; de oudste foto van het perron |
| F45949 | 1895 | het eerste perron, breder: kapspanten, kolommen aan de spoorzijde, kopgevel met ramen | C1 |
| [RAN 58081](https://hdl.handle.net/21.12122/58081), vermoedelijk dezelfde kaart als F32806 | voor 1902 | prentbriefkaart: de zuidkop van de kap van het middenperron (segmentboog met sierrand), luifels, het tijdelijke douanegebouw | C5 |
| [RAN 2167896695](https://hdl.handle.net/21.12122/2167896695), vrijwel zeker F65104 | 26-9-1913 | ereboog bij het jubileum van de SS; erachter de kap van het middenperron van opzij, het hek en seinhuis P | C3, C5 |
| GN166, afdruk F33114 | 25-2-1944 | de verwoeste zuidvleugel vanaf het eerste perron: kapspanten, perrongevel, kopgevel, hek bij de tunneltrap | C1, C2 |
| [HUA-beeldbank 154650](https://hetutrechtsarchief.nl/beeld/16EC65456B655024845B06DD12E34C12) | 1945 | bijschrift klopt vermoedelijk niet: dit is niet het middenperron van bestek 1014 | niet gebruiken |

De foto's van 1894 tot 1944 zijn gevonden bij de zoektocht van 21-12-2026; zie 0.2.7 voor de rechten en wat er
is nagelezen.

HUA-beeldbank 152540 (1945-1946) toont een noodhal, niet het oude station; geen bron voor het perron.

## Wat we weten

Omrekening naar het model, voor alle dossiers onder C. **Beslispunt 0.1.4 is nog open.**

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Peil 0 op de perronbladen | bovenkant spoorstaaf ("Peil bovenk^t spoorstaaf" bij de rail op 3221 FF; "Peil" bij de sporen op 3216) | 959-3221, 3216 | A voor de lezing, formeel open (0.1.4) |
| Perron aan de perrongevel | +1,25 | 959-3221 FF, maatcijfer | A |
| Perron boven het trottoir | 0,40 m volgens doorsnede GH (onderzoek plattegrond); 0,70 m in het model | 959-3209; `gebouw.toml` perron_hoogte_m | B (GH), model C |
| Hoogte in het model | z = tekening − 0,55 bij perron 0,70 (model nu); z = tekening − 0,85 bij perron 0,40 | afgeleid | C tot 0.1.4 en de perronhoogte beslist zijn |
| Plek in het model | y = 15,5 + afstand tot de perrongevel (`y_gevel_m` = 15,5); x = 0 in het midden van het hoofdgebouw, zuid is −x | `gebouw.toml` | B |
| Breedte van de kap over het perron | 10 m "tusschen het hoofdgebouw en de afsluitende zijgebouwen" | Rotterdamsch Nieuwsblad 2-5-1894; Algemeen Handelsblad 8-8-1894 (zie 0.2.8) | B |
| Kap van het doorgaande perron | 8,50 m breed, 350 m lang | Rotterdamsch Nieuwsblad 2-5-1894 | B |
| Tunnel | hydraulische liften; van de tunnelvloer tot het perron 4,82 m | Dagblad van Zuid-Holland 18-9-1894 | B |
| Verlichting | 36 booglampen en ca. 200 gloeilampen voor gebouwen en terreinen | Dagblad van Zuid-Holland 18-9-1894 | B |
| Koninklijke wachtkamer | aan het eerste perron | Het Vaderland 2-8-1938 | B |

## Waarnemingen

Waargenomen door Claude tijdens het onderzoek van 21-12-2026, op HUA-beeldbank 154648 (1691 x 1179 px) en
809779 (3771 x 2754 px). Elke waarneming staat in het dossier van het onderdeel.

| Nr | In kort | Dossier |
|---|---|---|
| WC1 | beschot zonder glas in de hoge kap | C1.1.5 |
| WC2 | kruisvakwerk in de spanten, vakwerkgordingen in de lengte | C1.1.1, C1.1.4 |
| WC3 | lichtband met ruitroeden | C1.3 |
| WC4 | lage kap op kolommen met gebogen schoren | C1.4, C1.5 |
| WC5 | bollampen aan lange stangen | C1.7 |
| WC6 | tunnelhelling met borstwering, reclamebord, witte tegels, affiches | C4 |
| WC7 | bestrating van kleine blokjes | C2 |
| WC8 | aan het eind van de hal de gevel van een bijgebouw | C1 |
| WC9 | bord met bestemmingen op een paal | C2 |
| WC10 | ijzeren hekwerk rechts van de helling | C4.2 |
| WC11 | lage kap loopt ver voorbij beide bijgebouwen door | C1.4 |
| WC12 | lange middenperronkap met boogvormige kopgevel aan de zuidkant | C5.2 |
| WC13 | gebogen boogvoeten van de hoge kap | C1.1.2 |

## Het model nu

- Code: `bouwlib/station.py`, functie `perronzijde()` (regel 371 en verder). De overkapping is de lus
  vanaf regel 426; het perron is regel 455 (`B.doos("perron", ...)`).
- Instellingen: `gebouw.toml`, `[[bouwdeel]]` met `naam = "perronzijde"` (regel 411-441): `perron_hoogte_m`,
  `y_gevel_m`, `kappen` (regel 429-432). Kleuren: `[kleuren.gietijzer]`, `[kleuren.kapglas]`,
  `[kleuren.zink]`.
- Er zijn twee kappen, beide een enkelvoudige segmentboog: "hoofdperron" tegen de gevel en "middenperron"
  als massa. Sporen, tunnel, keermuren, hekken, gebouwtjes en ornament ontbreken.
- Toetsbeelden van het model (lokaal, niet in git): `render/model_perron_standpunt_foto154648.png`
  (perspectief vanaf het standpunt van 154648) en `render/model_doorsnede_hal_x-20_noord.png` (doorsnede
  op 25 px/m, naast 3221 FF te leggen).

## Interpretatie

- De foto 154648 kijkt naar het noorden: de perrongevel staat rechts, het spoor links (C).
- De tekeningen tonen 1892 (bestek 1034) en 1890 (bestek 1014). De foto's van 1918-1923 en de jaren dertig
  tonen geen grote wijziging in de kappen. Dat de constructie in 1935-1939 nog zo was, is een aanname (C).

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| C1 | Overkapping hoofdperron | [dossier](C1_overkapping_hoofdperron/) | wijkt sterk af |
| C2 | Hoofdperron | [dossier](C2_hoofdperron/) | wijkt af |
| C3 | Sporen | [dossier](C3_sporen/) | ontbreekt |
| C4 | Tunnel en toegang | [dossier](C4_tunnel_en_toegang/) | ontbreekt |
| C5 | Middenperron | [dossier](C5_middenperron/) | wijkt sterk af |
| C6 | Keermuren en hekken | [dossier](C6_keermuren_en_hekken/) | ontbreekt |

## Open vragen

- 0.1.4: is peil 0 op de perronbladen de bovenkant van de spoorstaaf, en hoe hoog ligt het perron boven
  het trottoir: 0,40 m (GH) of 0,70 m (model)?
- De bestektekst van 1034 (materialen van kap, beschot, bestrating, glas) is niet gescand; zie 0.2.2.
- Zijn er foto's van het perron uit 1935-1939?
