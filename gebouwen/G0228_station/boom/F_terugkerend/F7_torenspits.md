# F7 Ingezwenkte torenspits

*G0228 Station › Terugkerende elementen › Ingezwenkte torenspits* · issue: #56 ·
[terug naar de terugkerende elementen](README.md)

## Wat het is

De leien spits van de drie torens: in het bovenste deel recht, in het onderste deel naar buiten gebogen
(ingezwenkt), zodat de voet als een klok over de muur uitsteekt. Bovenop een ijzeren bekroning (bol, krans
of rozet, makelaar, bij de traptoren een windvaan). Op de spits van de traptoren staan dakkapelletjes met
spitsjes.

| Toren | Dossier | Plattegrond van de spits |
|---|---|---|
| Traptoren | [A4.3](../A_buitenkant/A4_traptoren/A4.3_spits.md) | achtkant (graatlijnen op 3205; achtkante schacht op 3203) |
| Zuidtoren | [A7.2](../A_buitenkant/A7_zuidelijk_hoekgebouw/A7.2_zuidtoren.md) | rond (geen graatlijnen op 3205; cirkel op 3204) |
| Noordtoren | [A8.2](../A_buitenkant/A8_noordelijk_hoekgebouw/A8.2_noordtoren.md) | rond: cirkel op 3204; de "graatlijn" op 3207 is een ladder (zie Interpretatie) |

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3205 | 1:100 (59 px/m) | spits van de traptoren met dakkapelletjes, spitsjes en windvaan | x 4800-5200, y 2100-3000 |
| HUA 959-3205 | 1:100 | spits van de zuidtoren | x 1200-1500, y 2400-3100 |
| HUA 959-3205 | 1:100 | spits van de noordtoren | x 7150-7400, y 2390-3010 |
| HUA 959-3207 | 1:100 (80-81 px/m) | spits van de noordtoren, recht van opzij | x 2300-2650, y 2700-3520 |
| HUA 959-3206 | 1:100 (59 px/m) | spits van de traptoren aan het perron | x 2800-3100, y 2400-3450 |
| HUA 959-3205 | 1:100 | bekroning traptoren / zuidtoren | x 4910-5110, y 2170-2610 / x 1273-1413, y 2400-2740 |
| HUA 959-3207 | 1:100 (80,8 px/m) | bekroning noordtoren | x 2398-2558, y 2660-3100 |

Werkuitsneden (lokaal, niet in git): `vg_traptoren.jpg`, `vg_links_paviljoen.jpg`, `vg_rechts_paviljoen.jpg`,
`eg_noord_boven.jpg`.

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| GN8177 (uitsnede x 2450-2950, y 400-1800) | ca. 1930 | traptoren: sterk ingezwenkte voet, dakkapelletjes met spitsjes, bekroning met windvaan | bevestigt de vorm in het peiljaar |
| F33007 | 1930 | zuidtoren en traptoren van opzij; de zuidelijke spits lijkt minder sterk ingezwenkt | controle |
| KLM-luchtfoto 809779 | 1930-1940 | traptoren met facetten; zuidtoren rond met kegel (volgens de onderzoeker van de kap) | plattegrond van de spits |

## Wat we weten

Gemeten per pixelrij op de tekening (buitenste donkere pixels), daarna gefit als rechte lijn plus een
inzwenking die naar boven exponentieel afneemt: `breedte(h) = lijn - helling·h + 2·inzwenking·e^(-h/verval)`,
h boven de dakvoet. De restfout staat erbij. Hoogten ten opzichte van de dakvoet, want de dakvoet zelf
staat in `gebouw.toml`.

| Gegeven | Traptoren | Zuidtoren | Noordtoren | Bron | Betrouwbaarheid |
|---|---|---|---|---|---|
| Vorm | onderaan ingezwenkt, daarboven recht | idem | idem | 3205, 3206, 3207 | A |
| Plattegrond | achtkant, vlakken naar de windstreken | rond | rond | 3205 (graatlijnen), 3204 | A / B |
| Breedte voet, met de lijst | 2,89 m | 3,71 m | 3,56 m (3207), 3,66-3,72 m (3205) | 3205, 3207 | B |
| Breedte muur eronder | 2,57 m | 3,10 m | 3,13 m (3207), 3,22 m (3205) | 3205, 3207 | B |
| Overstek voet over de muur | 0,155 m | 0,30 m | 0,22 m | idem | B |
| Rechte lijn: breedte bij de voet / helling (m breedte per m) | 2,14 m / 0,258 | 2,69 m / 0,315 | 2,67 m / 0,352 (3207); 2,78 m / 0,356 (3205) | idem | B |
| Rechte lijn sluit op | 8,28 m | 8,53 m | 7,58 m (3207); 7,81 m (3205) | idem | B |
| Inzwenking per kant / verval | 0,38 m / 0,55 m | 0,51 m / 0,66 m | 0,37 / 0,34 m (3207); 0,47 / 0,53 m (3205); model: gemiddelde 0,42 / 0,44 m | idem | B |
| Restfout van de fit | 0,9 cm | 2,1 cm | 1,1 cm (3207); 3,3 cm (3205) | | |
| Zinken lijst aan de voet | 0,1-0,17 m hoog | idem | idem | 3205, 3207 | B |
| Krullen (S-vormig, ijzer) | 1,68 m onder de bol | 1,88 m | 1,89 m | 3205, 3207 | B |
| Luikje tussen de krullen | niet getekend | naar het plein | naar het plein (3205) en naar het noorden (3207) | 3205, 3207 | B |
| Bol (breedte × hoogte) | 0,64 × 0,36 m | 0,53 × 0,32 m | 0,66 × 0,29 m | idem | B |
| Bol onder de punt van de rechte lijn | 0,10 m | 0,65 m | 0,45 m | idem | B |
| Krans (opengewerkte bol, rozet) boven de bol | 1,16 m; 0,74 × 0,80 m | 1,10 m; 0,74 × 0,59 m | 1,16 m; 0,70 × 0,54 m | idem | B |
| Lelie / punt boven de bol | 4,32 / 4,87 m | 2,46 / 3,14 m | 2,54 / 2,97 m | idem | B |
| Windvaan boven de bol | 2,72 m (hart); 0,70 × 0,81 m, rechts van het plein gezien | geen | geen | 3205, 3206 | B |
| Tegenarm met pijlpunt | 2,42 m boven de bol; 1,08 m lang, met krullen | | | 3205 | B |
| Dakkapelletjes | vier, op de hoofdvlakken; onderkant 2,46 m boven de dakvoet; lijf 0,48 × 0,63 m, venster 0,37 × 0,51 m; spitsje 0,54 × 0,47 × 0,60 m met het hart op de voorkant; makelaar 0,75 m met bol | geen | geen | 3205 (x 4940-5080, y 2700-2830), 3206 (x 2920-3060, y 2930-3060) | B |
| Dakkapelletjes op de foto | onderkant van het lijf ca. 1,5 m boven de dakvoet (venster en gootlijsten 1,39-1,52 m, teruggerekend met de geijkte camera); lijf en spitsje even groot als getekend | | | GN8177 (x 2570-2790, y 780-1000) | B |
| Dakvoet traptoren op 3205 | 17,4 m (maaiveld y 3996 bij de toren) | | | 3205 | B |
| Dakvoet noordtoren | | | 16,0 m (3207), 16,8 m (3205) | 3207, 3205 | B, tegenstrijdig |

## Waarnemingen

| Nr | Wat | Plek | Waarom | Peiljaar |
|---|---|---|---|---|
| WA3 | De spits van de traptoren buigt onderaan sterk naar buiten; er staan dakkapelletjes met spitsjes op | GN8177, x 2450-2950, y 400-1800 | het hoogste silhouet aan het plein | 1930 gelijk aan 1892 |
| (#56) | Op GN8177 staan de dakkapelletjes ca. 1 m lager dan op 3205 en 3206 (onderkant ca. 1,5 m boven de dakvoet), en is de bekroning van bol tot top ca. 4,0 m in plaats van 4,87 m | GN8177, x 2520-2880, y 380-1100 | hoogte van de dakkapelletjes en de bekroning | 1930 |

## Het model nu

- Code: `bouwlib/torens/spits.py` (#56). `spits()` bouwt de spits met het profiel uit de tabel `PROFIEL`,
  `bekroning()` de krullen, luikjes, bol, makelaar, krans, lelie en windvaan uit `BEKRONING`, en
  `dakkapelletjes()` de vier dakkapelletjes uit `KAPEL`. De torens zelf staan in `traptoren.py`,
  `zuidtoren.py` en `noordtoren.py`; `toren()` in `bouwlib/geo.py` kiest de toren aan de hand van het bouwdeel.
- Sleutels in `gebouw.toml` (ongewijzigd): `[traptoren]` `hoogte_goot_m`, `hoogte_spits_m`, `hoogte_top_m`;
  `[linkerpaviljoen].toren` en `[rechterpaviljoen].toren`. De rechte lijn sluit op `hoogte_spits_m`, de
  punt van de lelie of de windvaan staat op `hoogte_top_m`; de afstanden in de bekroning schalen mee.
- Dakkapelletjes op de hoogte van GN8177 (onderkant 1,5 m boven de dakvoet), op verzoek van Tim (#56); de
  tekening geeft 2,46 m. Vorm en maten van de tekening.
- Materiaal `lei_spits` (`bouwlib/materialen.py`, op verzoek van Tim, #56): oude natuurleien in rijen van
  0,11 m, per dakvlak gelegd (horizontaal langs het vlak, verticaal de hoogte), zodat de rijen rondom
  doorlopen. Elke lei heeft een eigen nummer, en daaruit volgt de variatie, zoals in tegel- en dakgeneratoren
  gebruikelijk:
  - gemengde breedte (0,6-1,4 maal 0,20 m) en verspringende voegen;
  - per lei een eigen dikte, kanteling, toon en glans;
  - een onderrand die niet precies op de lijn ligt en rafelt, en bij ongeveer een op de acht leien een
    afgebroken hoek;
  - een gespleten, golvend oppervlak, grote zachte vlekken in toon en ruwheid, en een flauwe golving van het
    hele vlak.
  Leimaat en kleur zijn C. Op verzoek van Tim liggen dezelfde leien nu ook op de andere daken (`lei`,
  `luifeldak`): rijen langs de helling in plaats van de hoogte, en op het grote dak herstellappen uit hele
  leien (WA5, GN8177). Het dak is 1,45 keer zo licht als de spits: op GN8177 is dak tegen muur 0,86, met de
  kleur van de spits 0,68, nu 0,75-0,81 (C; de foto is zwart-wit en laat rode baksteen mogelijk donkerder zien). De luifel houdt de 23 rijen van GN11219.
- Echte leien in de renderscène (`bouwlib/leien.py`, op verzoek van Tim, #56): elke lei is een plaatje van
  3-4,5 mm dik, 2,7 rijen lang (dubbele dekking), met de onderrand 1,5 cm boven het dakvlak, zodat elke rij
  een eigen schaduwrand heeft en de leien langs de omtrek in silhouet staan. Gemaakt met instanties
  (Geometry Nodes): zestien leivormen met rafelige onderrand en soms een afgebroken hoek, per lei een eigen
  breedte, dikte, kanteling en draaiing; kleur, glans en herstellappen per lei in de shader (`lei3d`).
  Leien die op een graat of rand worden afgesneden zijn eigen geometrie; op graten en nokken graatleien.
  Rond: per rij een heel aantal leien, naar boven smaller (0,08-0,20 m). Op vlakken onder 2 m2
  (dakkapellen, spitsjes) leien van 0,13 bij 0,07 m. Ze gaan niet in de GLB en niet in het webmodel: daar
  blijven de procedurele leien van de dakvlakken, die ook in de voegen te zien zijn. Ca. 160.000 instanties
  en 37.000 eigen leien; bouwen 3 s.
- Elke spits heeft een eigen materiaal (`lei_spits_traptoren`, `_zuidtoren`, `_noordtoren`, gemaakt in
  `spits.py`) met de as en het profiel erin. De vlakken van de spits delen geen hoekpunten, dus Blender kan
  ze niet glad arceren; de shader rekent daarom zelf een gladde normaal uit het profiel. Bij zuid en noord
  is die glad rondom, zodat de facetranden niet meer zichtbaar zijn, en liggen de leien rond de as, met per
  rij een heel aantal leien dat naar boven afneemt, zoals op een kegeldak. Bij de traptoren is de normaal
  alleen in de hoogte glad: de achtkant en de graten blijven.
- Graatleien op de acht graten van de traptoren: een smalle, lage rug van leien, zodat de graat geen kale
  knik is (C).
- Voet = straal van de muur in het model plus het overstek van de tekening. Bij de traptoren steekt de
  gootlijst van de schacht nu 0,12 m uit in plaats van 0,22 m, zodat hij onder de voet blijft.
- Driehoeken per spits met bekroning en dakkapelletjes: traptoren 1.754, zuidtoren 2.006, noordtoren 2.016
  (budget 4.000).
- Klopt: vorm van de spits op alle drie de torens binnen enkele centimeters (aanzichten op schaal naast
  3205, 3206, 3207); achtkant bij de traptoren; bekroning als op de tekening; bol, krans, windvaan en
  dakkapelletjes van de traptoren vallen op GN8177.
- Wijkt af:
  - de voet is in het model 0,1-0,25 m breder dan getekend, omdat de schachten in het model breder zijn
    (A4, A7.2, A8.2);
  - traptoren: de bekroning is 0,82 keer zo hoog als getekend, omdat `hoogte_top_m` (29,0 m) uit de foto's
    komt; de rechte lijn sluit op 25,1 m in plaats van 25,7 m;
  - noordtoren: de dakvoet ligt op 17,2 m (tekening 16,0-16,8 m), dus de spits is 6,4 m hoog in plaats van
    7,6 m en de bekroning 1,3 keer zo hoog als getekend;
  - de dakkapelletjes staan ca. 1 m lager dan op 3205 en 3206 (bijsturing naar GN8177, zie boven);
  - de ornamenten (krans, lelie, krullen) zijn vereenvoudigd; het ornament in de vaan ontbreekt.

## Interpretatie

- De inzwenking is op alle drie de torens getekend; dat ze op F33007 bij de zuidtoren minder lijkt, ligt
  waarschijnlijk aan de hoek en de scherpte van de foto. (C)
- De ene lijn over de noordspits op 3207 is een dubbele lijn die boven de krullen overgaat in sporten: een
  ladder of klimijzers, geen graat. Samen met de cirkel op 3204 is de noordspits daarom rond. (C)
- De rechte lijn van de spits loopt op de tekeningen door tot in de bol; de leien houden daar op. (B)
- De opengewerkte krans is gemaakt als twee staande ringen kruiselings met knopjes; de lelie als een punt
  met vier krullende bladen; de vaan als een effen plaat. (C)
- De vaan staat zoals getekend: rechts, gezien van het plein. In werkelijkheid draait hij met de wind. (C)

## Onderdelen

-

## Open vragen

- Waarom staan de dakkapelletjes op GN8177 ca. 1 m lager dan getekend: anders uitgevoerd, of later
  veranderd? Beslist (Tim, #56): het model volgt de foto. Een foto van vóór 1930 of een tekening van een
  latere verbouwing zou het kunnen verklaren.
- Hoogte van de bekroning van de traptoren: tekening (top ca. 30,4 m op 3205, leeswijzer 29,8 m) of foto's
  (29,0 m, logboek ronde 12)? GN8177 bevestigt de lagere bekroning.
- Dakvoet van de noordtoren: 16,0 m (3207), 16,8 m (3205) of 17,2 m (model)? Zie A8.2.
- De maten in `PROFIEL`, `BEKRONING` en `KAPEL` staan nu in `bouwlib/torens/spits.py`, met de bron erbij.
  Horen ze in `gebouw.toml`?
- Achtkant of rond, per toren: zie beslispunt 0.1.2 en de torendossiers. Dit model: traptoren achtkant,
  zuid en noord rond.
- Kleur en materiaal van de bekroning (verguld?): zie 0.3. Nu donker gietijzer.
- Leidekking: rechthoekige leien (Maasdekking) of schubben? Op GN8177 is dat op deze afstand niet te zien;
  het model neemt rechthoekige leien.
