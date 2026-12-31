# Logboek station

Schrijf na elke werkronde een korte notitie: datum, wie (mens of welk AI-model),
wat er is gedaan, wat de volgende stap is, en hoe lang het bouwen en renderen duurde.

| Datum | Wie | Wat | Volgende stap | Rekentijd |
|---|---|---|---|---|
| 2026-12-19 | Tim Hendriks met Claude | Map, gegevensbestand en opdracht klaargezet | Referentiefoto's kiezen | n.v.t. |
| 2026-12-19 | Claude Fable 5.2 | Ronde 1: 42 foto's bekeken en beschreven, maatstok bepaald, gebouw in negen bouwdelen opgedeeld, grijs volume gebouwd en over GN8177 gelegd | Ronde 2: gevels (vensters, speklagen, topgevels, torens) | bouwen 0,1 s; render 960 px 4 s (eerste keer 60 s door het laden van Cycles) |
| 2026-12-19 | Claude Fable 5.2 | Ronde 2: gevels op detailniveau 2, eerste materialen en plein; tweede standpunt F33007 geijkt; risaliet, torens en rechterpaviljoen bijgesteld | Ronde 3: materialen, licht en eindrender | bouwen 0,3 s; werkrender 960 px 6-7 s |
| 2026-12-19 | Claude Fable 5.2 | Ronde 3: materialen met verwering, licht na regen, eindrender, derde standpunt GN44447 | Ronde 4: uitvoer en webmodel | eindrender 1920 px, 128 samples: 50 s |
| 2026-12-19 | Claude Fable 5.2 | Ronde 4: `station.glb`, betrouwbaarheidskaart, webmodel met ingebakken licht, `index.html` getest in de browser | Beoordeling door de gebruiker; open vragen in `gebouw.toml` | hele bouw 993 s, waarvan bakken 719 s |
| 2026-12-19 | Claude Fable 5.2 | Ronde 5: topgevel van het risaliet opnieuw opgemeten en gedetailleerd (nissen, boogfriezen, roosvenster, bekroning) | Spiegelende ruiten en plassen in het webmodel | hele bouw 1079 s; webmodel opnieuw gebakken 1144 s |
| 2026-12-19 | Claude Fable 5.2 | Ronde 6: spiegelende ruiten en plassen in het webmodel | Beoordeling door de gebruiker | webmodel bakken 760 s |
| 2026-12-19 | Claude Fable 5.2 | Ronde 7: afstemming met het interieur (issue 2): speklagen, hoofddak, roosvenster als opening, bovenlichten, schakelaar voor doorzichtig glas | Beoordeling door de gebruiker | hele bouw 1370 s |
| 2026-12-19 | Claude Fable 5.2 | Ronde 8: interieur (issue 2) samengevoegd met de buitenkant, demopagina voor de telefoon, gepubliceerd via GitHub Pages | Hal optrekken tot het roosvenster; eindbeelden van het interieur opnieuw | pasproef en bouw 5 s; lichte webversie interieur 20 s |
| 2026-12-19 | Claude Fable 5.2 | Ronde 9: hal opgetrokken tot de wijzerplaat (F33161), interieur voor de kijker gebakken met materiaal en licht | Beoordeling door de gebruiker | interieur bakken 683 s; twaalf eindbeelden ongeveer 30 minuten |
| 2026-12-19 | Claude Fable 5.2 | Ronde 10: demopagina in de vormtaal van de doorsnede; gebaren, telefoongevoel en animaties nagelopen | Testen op een echte telefoon | geen rekentijd |
| 2026-12-20 | Claude Fable 5.2 | Ronde 11 (fase 1): schil opnieuw opgezet naar de bestektekeningen van 1892; model was 13 procent te klein | Fase 2: gevels, eindgevels, bijgebouwen, perronkap, materialen, alle beelden opnieuw | bouwen 0,3 s; drie kleirenders 42 s |
| 2026-12-20 | Claude Fable 5.2 | Ronde 12 (fase 2): camera's bijgesteld, bijgebouwen en perronkap, materialen opnieuw, alle beelden en het webmodel opnieuw | Gevels verder in detail; eindgevels; omgeving opnieuw inmeten | hele bouw 1233 s, waarvan bakken 902 s |
| 2026-12-20 | Claude Fable 5.2 | Ronde 13: dakkapellen op de zijschilden en hoekgebouwen, indeling noordelijke eindgevel; alles opnieuw gebouwd | Zie "wat nog niet klopt" bij ronde 12 | hele bouw 1212 s |
| 2026-12-20 | Claude Fable 5.2 | Ronde 14: laatste bijstelling van de camera's; alle drie de overlays onder 0,82 m | Zie "wat nog niet klopt" bij ronde 12 | hele bouw 1220 s |
| 2026-12-20 | Claude Fable 5.2 | Ronde 15: beide eindgevels naar blad 959-3207 (blinde nissen, dakkapellen); alles opnieuw gebouwd | Zie "wat nog niet klopt" bij ronde 15 | hele bouw 1219 s |
| 2026-12-20 | Claude Fable 5.2 | Ronde 16: licht opnieuw: zon uit het hemelmodel, hemel goed om, kleurweergave van het bakken gelijk aan de renders, hemel in de kijker, glas in de perronkap | Zie "wat nog niet klopt" bij ronde 16 | hele bouw 1997 s, waarvan bakken 1570 s |
| 2026-12-20 | Claude Fable 5.2 | Ronde 17: echt doorzichtige ruiten: de hal gebakken met daglicht door het glas, doorkijk van buiten naar binnen en van binnen naar buiten | Zie "wat nog niet klopt" bij ronde 17 | hal 667 s, buiten 1989 s |
| 2026-12-20 | Claude Fable 5.2 | Ronde 18: het glas-in-lood van de hal ook op de buitenruiten; spiegeling als echt glas | Zie "wat nog niet klopt" bij ronde 18 | hal 670 s, buiten 1997 s |
| 2026-12-20 | Claude Fable 5.2 | Fotoreeks: elf opnamen met een echte lens en scherptediepte, binnen met daglicht door de ruiten | Zie de fotoreeks onderaan | dertien proefopnamen 2143 s, twee opnieuw 432 s |

## Ronde 1: onderzoek en volume (Claude Fable 5.2, 19-12-2026)

**Gedaan**
- Alle 42 foto's bekeken; per foto staat in `bronnen.md` wat erop staat en hoe bruikbaar hij is.
  Zeven foto's dragen het model: GN8177, GN8178, GN44447, F33007, F45955, F67796 en F93148.
- Geen harde maat gevonden. Bouwtekeningen en de maten van de bewaarde perronkap staan niet
  in openbare bronnen (gezocht op het web, 19-12-2026). De schaal komt daarom uit foto GN8177:
  de camera stond op ooghoogte (hoofden op de horizon), en de afstand van horizon tot maaiveld
  geeft 72,5 pixels per meter bij de gevel. Zie `[maatstok]` in `gebouw.toml`.
- Het gebouw is niet symmetrisch: de linkervleugel heeft negen traveeën van 3,1 m, de
  rechtervleugel zeven van 2,85 m. Dat volgt uit GN44447, GN285 en GN8178.
- Camera's worden gezocht met `hulp/zoek_camera.py` uit benoemde ijkpunten. De plaats van het
  midden van de gevel is getoetst met twee schuine foto's uit tegengestelde richting.
- Grijs volume (`--detail 0 --klei`) over GN8177 gelegd met `hulp/overlay.py`. Daklijn, topgevel,
  toren, vleugel en de hoek van het rechterpaviljoen vallen samen. Twee dingen bijgesteld op de
  overlay: de kopse dakvlakken van de middenbouw zijn steiler (63 graden) en de nok ligt op
  16,1 m; de rechtervleugel is 20 m lang, niet 17,5 m.

**Afwijking na ronde 1:** 18 ijkpunten op GN8177, gemiddeld 0,35 m, grootste 0,7 m
(pinakel van de rechtervleugel).

**Betrouwbaarheid**
- A: middenbouw, middenrisaliet, traptoren, rechtervleugel (vorm uit meerdere scherpe foto's; maten B).
- B: luifel, linkervleugel, linkerpaviljoen.
- C: rechterpaviljoen, beide eindbouwen, de hele perronzijde met de perronkappen.

**Open vraag over foto's van vóór 1930:** GN44447 en F45954 zijn ouder dan het peiljaar (geen
eiland, paardentram). Het metselwerk van de gevel is op die foto's gelijk aan GN8177; de luifel
is er al. Ze zijn gebruikt voor verhoudingen, niet voor de stoffering van het plein.

**Werktijd:** ongeveer 50 minuten. **Rekentijd:** bouwen 0,1 s, werkrender 4 s.

## Ronde 2: gevels, plein en tweede standpunt (Claude Fable 5.2, 19-12-2026)

**Gedaan**
- Het model bouwt nu op detailniveau 2: vensters met dagkanten, glas, kozijnen en roeden,
  speklagen, hoekblokken, tandlijsten, trapgevels, pinakels, dakkapellen, nokkammen, luifel op
  gietijzeren kolommen met klok, traptoren met spits. 83.500 driehoeken.
- Eerste procedurele materialen (baksteen, natuursteen, leien met herstellappen, glas in lood,
  natte kasseien met plassen). Geen archieffoto als textuur.
- Plein naar GN8177: met het nieuwe `hulp/grondpunt.py` zijn de voet en de top van de lichtmast,
  de vakwerkmast van de bovenleiding, de dakrand van het tramhuisje en de kiosk teruggerekend
  van fotopixels naar meters op het plein. De reclamezuil en de vlaggenmast op GN8177 horen
  bij een tijdelijke actie en zijn niet nagebouwd.
- Tweede standpunt: F33007 (van rechts gezien) is geijkt op 18 punten. Dat leverde drie
  correcties op die één foto niet kon geven:
  - de toren van het linkerpaviljoen is 2,8 m hoger (spits op 20,6 m);
  - het middenrisaliet springt 1,2 m naar voren in plaats van 0,6 m. De twee foto's kijken
    van weerszijden; hun afwijkingen wezen in tegengestelde richting. De maat blijft onzeker:
    tussen 1,2 en 1,8 m passen beide foto's bijna even goed;
  - klok, halvensters en top van het risaliet liggen 0,2 tot 0,3 m lager.
- Rechterpaviljoen: op F93148 staat geen ronde hoektoren maar een vierkante torenuitbouw met
  spits voor de gevel, en een gestreepte schoorsteen op de gevel. Zo gebouwd; blijft C.

**Afwijking na ronde 2** (ijkpunten, camera gezocht met vaste ooghoogte en zonder rol)
- GN8177: 18 punten, gemiddeld 19 px van 3972 (ongeveer 0,27 m), grootste 0,55 m (pinakel rechtervleugel).
- F33007: 18 punten, gemiddeld 13,5 px van 1881 (ongeveer 0,5 m), grootste 0,77 m (top van de topgevel).
- Daklijn, torens en vensterassen vallen op beide overlays samen. De overlays zelf bevatten
  de foto en staan daarom alleen in `referenties/_werk/` (niet in git).

**Betrouwbaarheid:** ongewijzigd. A: middenbouw, middenrisaliet, traptoren, rechtervleugel.
B: luifel, linkervleugel, linkerpaviljoen. C: rechterpaviljoen, eindbouwen, perronzijde.

**Werktijd:** ongeveer 45 minuten. **Rekentijd:** bouwen 0,3 s; werkrender 960 px 6 tot 7 s;
proefrender 1600 px 11 tot 18 s.

## Ronde 3: materialen, licht en eindrender (Claude Fable 5.2, 19-12-2026)

**Gedaan**
- Materialen, allemaal procedureel (geen archieffoto als textuur): baksteen met tintverschillen
  per partij, natuursteen, leien met lichtere herstellappen zoals op GN8177, glas in lood,
  zink, gietijzer, natte kasseien met plassen.
- Verwering: roetstrepen van boven naar beneden, donkerder bij de voet, en roet in hoeken en
  onder lijsten en dorpels (waar de regen niet komt).
- Licht: ochtend na regen. De bui trekt weg achter het gebouw; een lage zon van links voor
  geeft strijklicht over de gevel. Dat is een vrije keuze en staat onder `[licht]`.
- Eindrender vanaf het plein op ooghoogte (1,6 m), 35 mm, met rechte verticalen. Alleen de
  eindrender krijgt lichte vignettering en filmkorrel (`[nabewerking]`).
- Derde standpunt: GN44447, bijna recht van voren. Bij zo'n foto zijn afstand en brandpunt
  niet los van elkaar te bepalen; het brandpunt is vastgezet op 40 mm (aanname).
- Alle kleuren zijn een interpretatie (de bronnen zijn zwart-wit); keuzes en redenen staan
  onder `[kleuren]`, allemaal C.

**Afwijking na ronde 3** (ijkpunten, grootste afwijking per foto)
| Foto | Standpunt | Punten | Gemiddeld | Grootste |
|---|---|---|---|---|
| GN8177 | links van het midden | 18 | 19 px van 3972 (0,27 m) | 0,55 m (pinakel rechtervleugel) |
| F33007 | rechts, kijkend naar links | 18 | 13,5 px van 1881 (0,5 m) | 0,77 m (top van de topgevel) |
| GN44447 | recht van voren, brandpunt aangenomen | 9 | 44 px van 5376 (0,55 m) | 0,82 m (pinakel rechtervleugel) |

De grootste afwijking over drie standpunten is dus **0,82 m**. Daklijn, torens en vensterassen
vallen op alle drie de overlays samen.

**Wat nog niet goed is (eerlijk)**
- De topgevel van het risaliet is vereenvoudigd: op de foto's heeft hij kleine nissen langs de
  schuine zijden, een boogfries en beeldhouwwerk. Het model heeft trappen en een leeuw als blokken.
- Geen mensen, voertuigen of trams. De kasseien zijn te regelmatig. Het tramhuisje is een
  eenvoudig volume.
- De voorsprong van het risaliet (1,2 m) en alle diepten blijven onzeker.

**Betrouwbaarheid:** ongewijzigd (A: middenbouw, middenrisaliet, traptoren, rechtervleugel;
B: luifel, linkervleugel, linkerpaviljoen; C: rechterpaviljoen, eindbouwen, perronzijde).

**Werktijd:** ongeveer 35 minuten. **Rekentijd:** werkrender 6 tot 14 s; eindrender 50 tot 100 s.

## Ronde 4: uitvoer en webmodel (Claude Fable 5.2, 19-12-2026)

**Gedaan**
- `bouw.py` zonder opties bouwt nu alles in `voorbeeld/`: drie vergelijkingsrenders, de
  eindrender, `betrouwbaarheid.png`, `station.glb` en `station_web.glb`.
- `station.glb`: het volledige model, 78.849 driehoeken, één object per bouwdeel met de
  betrouwbaarheid als eigenschap, effen kleur per materiaal. 4,1 MB.
- `betrouwbaarheid.png`: zelfde standpunt als de eindrender; groen A, geel B, rood C, grijs
  de omgeving. De kleur komt per bouwdeel uit `gebouw.toml`.
- `station_web.glb`: 43.687 driehoeken, 13 texturen (hoogstens 2048 x 2048), 8,0 MB,
  Draco-compressie, JPEG. Materiaal, licht en schaduw zijn per bouwdeel gebakken (48 samples).
  Vlakken die van buiten nooit te zien zijn (de rugzijde van muren, alles binnen de schil)
  worden eerst verwijderd; dat scheelt 16.718 vlakken en de helft van de textuurruimte.
- `index.html`: de kijker is model-viewer 4.0.0 van Google (open bron), geladen van het web.
  De knop wisselt tussen gewoon beeld en betrouwbaarheidskleuren; licht en schaduw blijven
  daarbij zichtbaar, de kleur wordt in de browser over de gebakken textuur gelegd.
- Er zijn geen handgemaakte onderdelen: alles komt uit `bouw.py`. De map `onderdelen/` blijft leeg.

**Getest in de browser** (ingebouwde browser van de Claude-app, Chromium, Mac mini M1, Metal)
- Het model laadt zonder foutmeldingen. Een volle draai in 5 s gaf 60 beelden per seconde bij
  850 x 725 pixels; het langste beeld duurde 19 ms. Bij 1183 x 1114 pixels op dubbele dichtheid
  (met een proefversie van hetzelfde model) 57 beelden per seconde.
- De knop voor de betrouwbaarheid werkt; het wisselen duurt minder dan een seconde.
- Let op: de pagina werkt alleen via een webserver, niet door het bestand te openen
  (bijvoorbeeld `python3 -m http.server` in `voorbeeld/`), en heeft internet nodig voor de kijker.

**Rekentijd van de hele bouw:** 993 s (16,5 minuut). Bouwen 0,3 s; vergelijkingsrenders 63, 68
en 67 s; eindrender 50 s; betrouwbaarheidskaart 25 s; bakken 719 s (ongeveer 70 s per textuur
van 2048 pixels). **Werktijd:** ongeveer 40 minuten.

**Volgende stap:** beoordeling door de gebruiker. Wat het model het meest zou helpen is één
harde maat (zie de open vragen): een meting aan de bewaarde perronkap of een bouwtekening.

## Ronde 5: de topgevel (Claude Fable 5.2, 19-12-2026)

Op verzoek van de gebruiker: de topgevel gedetailleerder, met nissen en boogfries.

**Gedaan**
- De topgevel is opnieuw opgemeten op GN8178 (scherp, schuin van links) en F33027 (van dichtbij).
  Hij bleek anders dan in ronde 2 was gebouwd: het is geen trapgevel. De zijden lopen recht en
  schuin op, met halverwege één schouder waarop een pinakel staat.
- Nieuw in het model (`bouwlib/topgevel.py`, maten in `gebouw.toml` bij `middenrisaliet`):
  - per flank vijf klimmende nissen met zuiltjes ertussen, op een waterlijst op 12,45 m;
  - een boogfries op de flanken boven de halvensters en een tweede in het midden onder de balkonlijst;
  - een balkonlijst met balusters, daarboven drie vensters met stenen stijlen (14,6 tot 17,6 m);
  - bovenin een rij van vijf kleine nissen;
  - deklijsten langs de schuine zijden, schouders met kruisbloem, een zittend dier op elke hoek;
  - de bekroning: een blok met medaillon (19,5 tot 20,7 m), twee kruisbloemen, het voetstuk en de leeuw.
- Het ronde venster is een roosvenster met spaken, geen klok. Dat is zo gebouwd; de klok hangt
  alleen op de luifel. De sleutels in `gebouw.toml` heten nog `klok_*`.
- Het webmodel controleert nu fijner welke vlakken van buiten zichtbaar zijn (een raster van
  meetpunten per vlak); een stuk muur boven het roosvenster viel eerst weg.

**Afwijking:** ongewijzigd op de ijkpunten (GN8177 0,55 m, F33007 0,77 m, GN44447 0,82 m).

**Wat nog niet goed is:** de leeuw en de hoekbeelden zijn blokken die alleen het silhouet geven.
De breedten van nissen en vensters zijn op 5 cm afgerond. Het beeldhouwwerk in de zwikken en het
maaswerk in de vensterbogen ontbreken.

**Cijfers:** 88.375 driehoeken; `station.glb` 83.540 driehoeken, 4,3 MB; `station_web.glb`
47.720 driehoeken, 13 texturen, 8,2 MB. **Rekentijd:** hele bouw 1079 s (eindrender 56 s); het
webmodel daarna nog eens gebakken in 1144 s. **Werktijd:** ongeveer 40 minuten.

## Ronde 6: spiegelingen in het webmodel (Claude Fable 5.2, 19-12-2026)

Op verzoek van de gebruiker: ruiten die echt spiegelen en weerspiegelingen in het water op de
straat, binnen de grenzen van het webprototype.

**Gedaan**
- **Ruiten.** De glasvlakken zijn uit de gebakken textuur gehaald en hebben een eigen spiegelend
  materiaal (`webglas_*`). De kijker spiegelt er een rondom-opname van lucht en plein in
  (`lucht.jpg`, 2048 x 1024, 0,3 MB, gerenderd uit dezelfde scène zonder het gebouw). De spiegeling
  verschuift mee als het model draait.
- **Plassen.** Het plein (`webnat_*`) draagt zijn gebakken licht als eigen licht en krijgt daar in
  de kijker een natte glans overheen. Een masker (1024 pixels, uit de gebakken ruwheid) zegt waar
  de plassen liggen: daar is het plein voor 60 procent doorzichtig. Onder het plein staat het
  gebouw nog eens, omgekeerd: dat is het spiegelbeeld dat door de plassen te zien is. Het is
  hetzelfde gaas (geen extra bestandsgrootte), alleen twee keer getekend.
- Rond het plein ligt een effen grondvlak, zodat het spiegelbeeld alleen door de plassen te zien
  is. Om dezelfde reden is de camera begrensd op 86 graden en 190 m.
- De verhoogde delen van het plein (eiland, stoepen) zijn dekkend gehouden: doorzichtig materiaal
  schrijft geen diepte en zou het eiland overtekenen. De plassen daar spiegelen alleen de lucht.
- De knop voor de betrouwbaarheid werkt ook op de nieuwe materialen; het spiegelbeeld kleurt mee.

**Binnen de grenzen van het webprototype**
| Grens | Waarde |
|---|---|
| Hoogstens 200.000 driehoeken | 47.720 in het bestand, 95.284 op het scherm (met het spiegelbeeld) |
| Texturen hoogstens 2048 x 2048 | 13 gebakken texturen (2048 of 1024), één masker van 1024, omgeving 2048 x 1024 |
| Hoogstens 15 MB | `station_web.glb` 8,7 MB plus `lucht.jpg` 0,3 MB |
| Compressie | Draco voor de geometrie, JPEG voor de texturen, PNG voor het masker |

**Getest in de browser** (ingebouwde browser van de Claude-app, Chromium, Mac mini M1, Metal)
- Een volle draai in 5 s: 60 beelden per seconde bij 1183 x 1174 pixels op dubbele dichtheid;
  het langste beeld duurde 18 ms. Het spiegelbeeld kost dus geen merkbare snelheid.
- De knop wisselt in 1,1 s (eerste keer; daarna direct).
- Eén waarschuwing in de console: de kijker zoekt in `lucht.jpg` naar HDR-gegevens en gebruikt
  daarna het gewone beeld. Dat is onschuldig.

**Wat het niet is (eerlijk)**
- De ruiten spiegelen de opname van lucht en plein, niet de lichtmast, het tramhuisje of elkaar.
- Het spiegelbeeld in de plassen is even sterk onder elke hoek; echt water spiegelt sterker
  naarmate je er vlakker over kijkt.
- Het glas-in-loodpatroon van de halvensters is uit het webmodel verdwenen; de roeden zijn er nog.
- De eindrender (Cycles) had al echte spiegelingen en is niet veranderd.

**Rekentijd:** webmodel bakken 760 s; een proef op halve resolutie met 2 samples 100 s
(`--bakschaal 0.5 --baksamples 2`). **Werktijd:** ongeveer 35 minuten.

## Ronde 7: afstemming met het interieur (Claude Fable 5.2, 19-12-2026)

Het interieur wordt door een andere agent gebouwd in issue 2, op de branch
`gebouw/G0228-station-interieur`. In issue 2 stonden drie vragen aan de buitenkant. Die zijn verwerkt.

**Gedaan**
- **Speklagen door de hal.** De bovenwanden van het risaliet (boven de goot van de middenbouw)
  kregen de banden van de hele gevel mee, ook de banden die onder die wand lagen. `geo.gevel`
  tekent een band nu alleen als hij binnen het vlak valt.
- **Hoofddak achter het roosvenster.** Het schilddak van de middenbouw liep als één vlak door het
  dwarsdak van het risaliet. Het deel dat binnen het dwarsdak valt is weggeknipt
  (`station.knip_buiten`). Van buiten is er niets veranderd: gecontroleerd van boven, voor en achter.
- **Roosvenster.** Het is nu een echte ronde dagopening in de gevel (28 cm diep) met het
  maaswerk vlak voor het glas. `geo.gevel` kent daarvoor een opening met `rond = true`.
- **Bovenlichten.** GN11218 (onder de luifel) laat boven elke deur een glas-in-loodvenster in
  drie lichten zien. Toegevoegd boven de drie deuren van het risaliet (3,9 tot 5,7 m). De
  bovenkant valt buiten de foto en is geschat; de breedte is die van de deur. Een ronde
  wijzerplaat boven de deur is aan de buitenkant niet te zien.
- **Doorzichtig glas.** Nieuwe schakelaar `[schil] glas_doorzichtig` in `gebouw.toml`, standaard
  uit. De buitenkant rekent met donker spiegelend glas, omdat de schil van binnen leeg is; het
  interieur kan de schakelaar aanzetten voor daglicht en een doorkijk.
- De deuren zijn dicht gebleven.

**Voor het interieur gewijzigd sinds commit 3f22396** (ook gemeld in issue 2)
- `middenrisaliet`: `hoogte_lijst_m` 14,3 naar 14,15; `top_breedte_m` 1,2 naar 1,7;
  `hoogte_bekroning_m` 21,1 naar 21,8; de velden `gevelraam_stap_m`, `gevelraam_top_m` en
  `schouderpinakel_x_m` zijn vervallen; `gevelraam_dorpel_m` is nu 14,6 en er is
  `gevelraam_geboorte_m`. Nieuwe openingen: het roosvenster en drie bovenlichten.
- Geen bouwdeel is hernoemd; breedte, diepte, vloer, goot en nok van de bouwdelen zijn gelijk.

**Afwijking:** ongewijzigd (GN8177 0,55 m, F33007 0,77 m, GN44447 0,82 m).

**Cijfers:** 88.709 driehoeken; `station.glb` 83.950 driehoeken; `station_web.glb` 95.716
driehoeken op het scherm, 8,8 MB; `voorbeeld/` samen 28,7 MB (grens voor de buitenkant: 30 MB).
In de browser 60 beelden per seconde, langste beeld 19 ms. **Rekentijd:** hele bouw 1370 s,
waarvan bakken 1080 s. **Werktijd:** ongeveer 30 minuten.

## Ronde 8: samenvoegen met het interieur en een demo (Claude Fable 5.2, 19-12-2026)

Op verzoek van de gebruiker, omdat de agent van het interieur door zijn tegoed heen was.

**Gedaan**
- `gebouw/G0228-station-interieur` (882c868) is samengevoegd in `gebouw/G0228-station`. Dat ging
  zonder conflicten. Het interieur heeft een eigen logboek: `LOGBOEK_INTERIEUR.md`.
- In de werkmap van de interieur-agent stond nog niet vastgelegd werk van zijn laatste ronde:
  negen regels code, een nieuw `interieur.glb` en nieuwe eindbeelden (hal, kapiteel, hanglamp,
  venster en de drie fotovergelijkingen). Dat is overgenomen. Zijn werkmap is niet gewijzigd.
- Samengevoegd brak de bouw op de pascontrole van het interieur: het nieuwe roosvenster steekt
  boven het plafond van de hal uit. `interieur.wand` slaat een opening nu over als hij boven het
  plafond uitkomt. De pasproef slaagt weer: 249.687 vlakken binnen de schil, negen openingen in
  het risaliet (drie deuren, drie halvensters, drie bovenlichten).
- `interieur_web.glb`: lichte versie van het interieur voor de kijker (`hulp/licht_interieur.py`).
  Het volledige model tekent 1.535.683 driehoeken, vooral door twintig leeuwenkoppen van elk
  36.615. De webversie heeft er 184.981 en is 0,8 MB.
- `index.html` is een demopagina voor de telefoon: één kijker met een schakelaar tussen buiten
  en de hal van binnen (er is steeds maar één model geladen), daaronder de beelden.
- Gepubliceerd via GitHub Pages vanaf de branch `gh-pages`. `hulp/publiceer.sh` maakt de inhoud
  van die branch uit `voorbeeld/`: alleen de twee webmodellen, de omgeving en de beelden als JPEG.
  De repository is daarvoor publiek gemaakt, na controle: geen archieffoto ooit in git, geen
  sleutels of wachtwoorden, en alle commits dragen het noreply-adres van GitHub.

**Wat nog niet klopt (eerlijk)**
- Het roosvenster is van binnen niet te zien: de hal is daar nog niet hoog genoeg. Het dak
  erachter is vrij; de middelste travee moet tot in het dwarsdak worden opgetrokken.
- De eindbeelden van het interieur zijn gerenderd vóór de laatste wijziging aan de schil. De
  bovenlichten boven de deuren staan er dus nog niet op.
- Het interieur in de kijker heeft geen ingebakken licht (effen kleuren). De spiegelingen en
  het gebakken licht van de buitenkant heeft het niet.
- De demo is getest in de ingebouwde browser op de Mac mini in telefoonformaat, niet op een
  echte telefoon.

**Werktijd:** ongeveer 45 minuten.

## Ronde 9: de hal met wijzerplaat en een gebakken interieur (Claude Fable 5.2, 19-12-2026)

Op verzoek van de gebruiker: de hal miste in de kijker texturen en licht, en het ronde venster
was van binnen niet te zien. De code van het interieur is van de andere agent (issue 2); deze
ronde bouwt daarop voort. Zie ook `LOGBOEK_INTERIEUR.md`.

**Bevinding uit F33161.** Het ronde venster is van binnen een doorschijnende wijzerplaat met
Romeinse cijfers en een ster in het midden, direct boven het middelste halvenster, onder een
hoog gewelf. In ronde 5 schreef ik "een roosvenster, geen klok": dat was te stellig en is in
`gebouw.toml` rechtgezet. Dezelfde foto laat de bovenlichten boven de windvang zien.

**De hal**
- De middelste strook van de hal ligt onder het dwarsdak van het risaliet. Het gewelf blijft
  daar nu over de hele diepte hoog, en de nis van het risaliet loopt op tot 13,65 m.
- De wijzerplaat heeft een binnenopening met een natuurstenen rand, twee ijzeren ringen, de
  uren als streepjes en een ster. De cijfers zelf zijn niet uitgeschreven.
- De bakstenen bovenwand van het risaliet staat op de scheibogen van de hal en was van binnen
  onbepleisterd zichtbaar. Hij is aan beide kanten gepleisterd tot aan het gewelf.
- De galerij ligt weer onder de hoge vensters; de bovenlichten boven de deuren liggen eronder.
- De pascontrole rekent in de middelste strook met het dwarsdak. Pasproef: 252.016 vlakken
  binnen de schil.

**Het interieur in de kijker** (`interieur_web.glb`, `uitvoer.bak_interieur_web`)
- Materiaal, licht en schaduw zijn per gaas in één textuur gebakken, zoals bij de buitenkant.
- Van 1.465.827 naar 193.484 driehoeken op het scherm. De leeuwenkoppen en voluten (samen ruim
  een miljoen) zijn sterk ingeklapt; bij het strakke werk zijn eerst vlakke stukken samengevoegd
  en is daarna per gaas licht ingeklapt. De loketten zijn niet ingeklapt: de borden vielen
  anders weg. Eerdere poging met één factor voor alles gaf rafelige bogen en houtwerk.
- De wachtkamer en het buffet doen in de kijker niet mee: vanuit de hal zijn ze niet te zien.
- Bakken belicht de kant waar de normaal naar wijst. Vlakken die met hun rug naar de hal staan
  (schildmuren, de kap van de loketten) worden eerst gekeerd, anders worden ze zwart.

| Grens van het prototype | Interieur in de kijker |
|---|---|
| Hoogstens 200.000 driehoeken | 193.484 op het scherm |
| Texturen hoogstens 2048 x 2048 | 11 texturen, 2048 of 1024 |
| Hoogstens 15 MB | 7,3 MB |

**Ruimte in `voorbeeld/`.** De drie vergelijkingsbeelden en de betrouwbaarheidskaart van de
buitenkant zijn teruggebracht tot een palet van 240 kleuren (van 12 naar 3 MB), met de functie
die het interieur daarvoor al had. De eindrender van buiten is ongemoeid.

**Wat nog niet goed is (eerlijk)**
- Alle twaalf beelden van de hal zijn opnieuw gerenderd met de opgetrokken hal (ongeveer
  2,5 minuut per beeld). In de doorsnede staat nog "Hart roosvenster"; dat is de wijzerplaat.
- De kap van de loketten is van boven donker: hij staat onder de galerij, in de schaduw.
- Het interieur in de kijker spiegelt niet; het is mat gebakken.
- Niet getest op een echte telefoon.

**Rekentijd:** interieur bakken 683 s; proef op halve resolutie 90 s. **Werktijd:** ongeveer 80 minuten.

## Ronde 10: de demopagina (Claude Fable 5.2, 19-12-2026)

Op verzoek van de gebruiker: de ervaring van de pagina verbeteren met de vormtaal van de
doorsnede (`interieur_doorsnede.png`) als uitgangspunt, en gebaren en animaties nalopen.
Alleen `voorbeeld/index.html` is gewijzigd.

**Vormtaal, naar de doorsnede**
- Lichtgrijs blad, dunne schreefloze letters (Gill Sans waar het toestel die heeft), een
  opschrift in kleine kapitalen (NIJMEGEN / G0228 ... 1894) en haarlijnen met een naam links
  en een maat rechts. Koppen en cijfers gebruiken dat patroon; er is een blad "Hoogten" bij
  gekomen met de peilmaten uit `gebouw.toml`.

**Gebaren**
- Gevonden fout: op een telefoon kon je in de hal niet omhoog kijken. Verticaal vegen scrolt
  de pagina, en dat moet zo blijven, anders zit je vast in de kijker. Opgelost met vaste
  standpunten boven in de kijker (buiten: plein, topgevel, van boven, perron; binnen:
  loketten, wijzerplaat, ingang, gewelf) en een volledig-schermstand waarin alle bewegingen
  van de kijker zijn.
- In de hal volgt de wand nu de vinger. De kijker draait standaard om een punt, zodat de wand
  tegen de vinger in bewoog en drie keer te snel. Het draaigevoel is omgekeerd en volgt de
  kijkhoek (gevoel = min de kijkhoek gedeeld door 360), ook na in- of uitzoomen.
- Verschuiven met twee vingers staat uit: het model blijft op zijn plaats.
- De beeldstroken gebruiken het eigen scrollen van de browser met vaste rustpunten, en een
  teller (3 / 10). Geen zelfgebouwd sleepgedrag.

**Telefoongevoel**
- Geen grijze tikflits, directe drukreactie op elke knop, raakvlakken van minstens 44 pixels,
  knoptekst is niet te selecteren, hover alleen waar een muis is, randen houden rekening met
  de inkeping en de thuisbalk, hoogten in `svh` en `dvh`, de hulptekst houdt ruimte vrij
  zodat de pagina niet verspringt bij het wisselen.

**Animaties: elk met een reden, anders niet**
- Drukreactie op knoppen (120 ms). Het vlak onder Buiten / De hal schuift mee (220 ms).
- De legenda groeit uit haar knop en sluit sneller dan ze opent (200 en 130 ms).
- Wisselen van model: het oude vervaagt, het nieuwe komt op als het geladen is.
- Een gekozen standpunt: de camera glijdt erheen; een nieuwe sleepbeweging neemt het over.
- Bij het scrollen wordt per blad één keer de haarlijn getrokken en komt de regel erbij.
- Alleen `transform`, `opacity` en `clip-path`; overgangen in plaats van keyframes; niets
  op toetsenbordacties. Bij "minder beweging" blijft alleen vervagen over.

**Niet geverifieerd**
- Op een echte telefoon is niets getest. Tikflits, plakkende hover, inkeping en het gevoel
  van de gebaren zijn daar pas te beoordelen.
- De ingebouwde browser vertraagt animaties als het paneel op de achtergrond staat; duur en
  verloop van de overgangen zijn uit de code beoordeeld, niet op gevoel.

## Ronde 11: de schil naar de bestektekeningen (Claude Fable 5.2, 20-12-2026)

Er zijn bouwtekeningen gevonden: de bestektekeningen van 1892 (rijksbestek 1034), gescand door Het
Utrechts Archief (toegang 959, inv. 3201-3224). Ze staan in `referenties/tekeningen/` (niet in git).
Deze ronde is fase 1 van de herbouw: alleen de schil. Gevels, bijgebouwen, perronkap, materialen
en alle beelden volgen in fase 2.

**Gemeten** met het nieuwe `hulp/meet_tekening.py` (uitsnede met meterraster; plaats van lijnen):
plattegrond 959-3203, voorgevel 3205, perrongevel 3206, eindgevels 3207, kapplan 3204, doorsnede GH 3209.
De maatlat op de bladen is nagemeten: 59 pixels per meter bij 1:100. Blad 3207 is dichterbij
gefotografeerd (80,8 pixels per meter); `tekeningen.json` geeft daar ten onrechte 59.

**Wat de tekeningen veranderen**
| Onderdeel | Was (uit foto's) | Nu (tekening) |
|---|---|---|
| Schaal van het geheel | ooghoogte 1,65 m op GN8177 | ongeveer 13 procent groter; 112,9 m lang (kranten 1894: 113 m) |
| Middenbouw, breedte en diepte | 28,0 bij 16,0 m | 30,6 bij 15,5 m |
| Goot en dakknik middenbouw | 11,2 en 16,1 m | 12,9 en 18,5 m |
| Risaliet, breedte en uitsprong | 9,5 en 1,2 m | 11,2 en 3,0 m |
| Leeuw op de topgevel | 23,15 m | 26,1 m |
| Dwarsdak van het risaliet | afgewolfd, tot halverwege | nok 22,3 m, loopt door tot een tweede topgevel aan het perron |
| Vloer boven het trottoir | 0,70 m | 0,75 m; het perron ligt op 0,70 m |
| Vleugels, voorgevel en diepte | 3,0 m terug, 10 m diep | 1,45 m terug, 14,05 m diep |
| Vleugeldak | goot 6,3, nok 9,7 | goot 7,25 (perron 7,85), knik 10,3, top 11,3 m |
| Rechtervleugel | 7 assen | 8 assen; ingang post op de vierde |
| Hoekgebouwen | goot 10,2, nok 15,2 | goot 12,0, nok 17,7 (haaks op de gevel), dakkapelgevel 19,0 m |
| Toren rechter hoekgebouw | vierkante uitbouw aan de voorkant | ronde traptoren halverwege de noordelijke eindgevel |
| Eindbouwen | twee geschatte volumes | vervallen; het zijn losse bijgebouwen (fase 2) |
| Perronzijde | geschat | rij deuren op het stramien, bovenvensters, topgevel |

De assen van vensters en deuren liggen op een stramien: x = plus of min (16,55 + 3,29 k) m, gelijk aan
voor- en perronzijde.

**De twee punten die om controle vroegen**
- *Nokhoogte.* De 16,1 m in het model was de knik van het dak op de oude schaal. Op de schaal van
  de tekening is dat 18,4 m; de tekening geeft 18,5 m. Geen verschil in ontwerp, alleen in schaal.
- *Uitsprong van de ingangspartij.* Drie bladen geven onafhankelijk ongeveer 3 m (plattegrond 3,05;
  doorsnede 2,6 tot 3,0; kapplan 2,7). De 1,2 m kwam uit een zwakke proef op twee schuine foto's.
  Met 3,0 m vallen de ijkpunten op het risaliet (klok, vensters, top) binnen 0,05 tot 0,36 m.
  De KLM-luchtfoto 809779 (1930-1940) laat het risaliet ver uitspringen, met een eigen dwarsdak.

**Getoetst aan de foto's** (camera opnieuw gezocht, ooghoogte vast op 1,7 m)
| Foto | Punten | Gemiddeld | Grootste afwijking | Was |
|---|---|---|---|---|
| GN8177 | 15 | 14,8 px van 3972 | 0,57 m | 0,55 m |
| F33007 | 18 | 10,9 px van 1881 | 0,83 m (klok op de luifel) | 0,77 m |
| GN44447 | 9 | 50,6 px van 5376 | 1,33 m | 0,82 m |

Dit is zonder bijstellen, rechtstreeks uit de tekening. Het doel (kleiner dan 0,82 m) is dus nog
niet gehaald. Wat opvalt: de top van de windvaan van de traptoren zit op beide foto's 0,8 m lager
dan op de tekening (29,8 m), en de klok op de luifel zit op een andere plaats dan ik hem heb gezet.
Drie ijkpunten zijn vervallen omdat ze bij de nieuwe vorm niet meer eenduidig zijn (lijst van het
risaliet, voet van de stoep, rand van de luifel). GN44447 is bijna frontaal; daar is het brandpunt
een aanname en moeten de punten opnieuw worden aangewezen.

**Wat nog niet klopt (eerlijk)**
- De camera van GN8177 kwam veel dichterbij uit dan voorheen (41 m met 24 mm in plaats van 77 m
  met 45 mm). Beide passen op de middenbouw; ijkpunten op de hoekgebouwen moeten dit beslissen.
- De verticale luchtfoto van 1936 is te onscherp om er de uitsprong of de dakvormen op te toetsen;
  de KLM-foto's zijn daarvoor gebruikt, op het oog.
- De omgeving (plein, tramhuisje, masten) is alleen met 1,14 vermenigvuldigd en nog niet opnieuw
  ingemeten. De bijgebouwen ontbreken. De perronkap is nog een eenvoudig boogdak.
- Alle beelden, `station.glb` en het webmodel in `voorbeeld/` zijn nog van vóór deze ronde, en de
  demopagina ook. De gezamenlijke bouw met `--interieur` breekt tot het interieur de nieuwe maten volgt.
- De eindgevels geven de goot van de hoekgebouwen 0,4 m lager dan de voorgevel; de voorgevel is aangehouden.

**Betrouwbaarheid:** A voor middenbouw, risaliet, traptoren, beide vleugels en beide hoekgebouwen
(tekening, bevestigd door de KLM-luchtfoto en de pleinfoto's); B voor de luifel en de perronzijde
(alleen tekening).

**Cijfers:** 93.712 driehoeken op detail 2. **Werktijd:** ongeveer 2,5 uur, vooral meten.

## Ronde 12: fase 2, bijgebouwen, materialen en alle beelden opnieuw (Claude Fable 5.2, 20-12-2026)

**Camera's bijgesteld**
- Op GN8177 is een ijkpunt op het noordelijke hoekgebouw toegevoegd: het achterste eind van de nok.
  Eerst las ik dat punt als het voorste eind; dan paste geen enkele camera. Vanaf het plein gezien
  ligt het achterste eind links van het voorste. Daarmee is ook de camera beslist: 47 m van de
  gevel, 27 mm (was in ronde 10: 77 m en 45 mm op de oude schaal).
- Bijgesteld naar de foto's: de nok van de hoekgebouwen van 17,7 naar 18,3 m (zo staat hij ook op de
  eindgevels 959-3207), de pinakel van het topgeveltje op de rechtervleugel van 14,3 naar 13,7 m, en
  de top van de windvaan van de traptoren van 29,8 naar 29,0 m (foto gaat voor tekening).
- De klok op de luifel staat op de dakrand; het ijkpunt stond halverwege het dakvlak.

| Foto | Punten | Gemiddeld | Grootste afwijking | Ronde 10 |
|---|---|---|---|---|
| GN8177 | 16 | 13,6 px van 3972 | 0,77 m (nok noordelijk hoekgebouw) | 0,55 m |
| F33007 | 18 | 8,5 px van 1881 | 0,79 m (spits zuidelijke toren) | 0,77 m |
| GN44447 | 9 | 46 px van 5376 | 1,02 m (pinakel rechtervleugel) | 0,82 m |

Twee van de drie zitten onder de 0,82 m, GN44447 niet. Die foto is ouder en bijna frontaal; de negen
punten zijn grof aangewezen en het brandpunt is een aanname. Het gemiddelde is op GN8177 en F33007
beter dan het ooit was, zonder dat een maat van de tekening naar de foto is gebogen (op de drie
hierboven na). Het doel "kleiner dan 0,82 m op alle drie" is dus niet gehaald.

**Bijgebouwen en perronkap**
- `douanegebouw` (zuid) en `bestelgoederengebouw` (noord) als volume met de juiste omtrek, dakvorm en
  trapgevels: omtrek uit de situatie 959-3201, hoogten uit 959-3214 en 959-3213. Ze liggen 14 tot
  16 m terug, langs het perron. De gevels zijn een regelmatige rij vensters, niet de getekende indeling.
- `ketelhuis` met fabrieksschoorsteen: omtrek uit de situatie, hoogten geschat (C). Blad 959-3215 is niet gemeten.
- Overkapping hoofdperron: tussen de twee bijgebouwen, 113 m, tegen de perrongevel; aanzet, top en
  overspanning naar de maatcijfers van 959-3221. Het is een boogdak met spanten en een glasstrook;
  de vakwerkspanten en kolommen van de detailbladen zijn niet nagebouwd. De kap van het
  middenperron is alleen een massa (C).

**Materialen, opnieuw** (alles procedureel, geen foto of tekening als textuur)
- Baksteen: elke steen een eigen tint en glans, hard gebakken donkere stenen en een enkele bleke,
  bakplekken, lagen die een fractie golven, voegen die niet overal even breed en diep zijn, een
  enkele afgebroken hoek, en lappen die met een lichtere steen en voeg zijn hersteld.
- Natuursteen en hardsteen: aders, putjes, roet onder lijsten, lichte banen waar regen afspoelt,
  groene aanslag op vlakken naar het noorden en bij de plint.
- Leien: elke lei ligt iets anders, een paar vervangen (lichter) en een enkele ontbrekende, de
  herstellappen van de foto's, mos op de noordkant.
- Glas: glas in lood per ruitje een andere spiegeling en een enkele doffe ruit; blank glas golft.
  Stopverfranden zijn niet gemaakt.
- Hout en ijzer: verflagen, slijtage tot op het hout bij drempels en op handhoogte, roest bij
  gietijzer waar water blijft staan. Zink met patina, witte uitslag en felsnaden.
- Nieuwe kleurkeuzes staan onder `[kleuren]` (herstelsteen, aanslag, kaal hout), alle C.

**Opnieuw gemaakt:** de drie vergelijkingen, de eindrender (nieuw standpunt, 58 m voor de gevel),
de betrouwbaarheidskaart, `station.glb` (nu met Draco, 0,7 MB) en `station_web.glb`.

| Grens van het webprototype | Waarde |
|---|---|
| Hoogstens 200.000 driehoeken | 182.388 op het scherm (met het spiegelbeeld) |
| Texturen hoogstens 2048 x 2048 | 14 gebakken texturen |
| Hoogstens 15 MB | 11,1 MB plus 0,3 MB omgeving |

In de browser (ingebouwde browser, Mac mini M1): 60 beelden per seconde bij 1183 x 833 en in
telefoonformaat (375 x 550 op dubbele dichtheid), langste beeld 19 ms. `voorbeeld/` is 37,2 MB.

**Wat nog niet klopt (eerlijk)**
- De gevels zijn in deze ronde niet verder gedetailleerd. Ontbreken nog: de dakkapellen met
  topgevel op de zijschilden van de middenbouw, de dakkapellen op de hoekgebouwen, de werkelijke
  indeling van de eindgevels (deuren, de verspringing bij de noordelijke toren) en van de bijgebouwen.
- De omgeving is niet opnieuw ingemeten: plein, tramhuisje, masten en lantaarn staan op de oude
  plaats maal 1,14. De eindrender is daardoor niet te vergelijken met een foto op het niveau van het plein.
- De herstelde plekken, de aanslag en de slijtage zijn verzonnen op een aannemelijke plaats; geen
  foto is scherp genoeg om ze aan te wijzen.
- De hal van binnen in `voorbeeld/` en op de demopagina is nog het model van vóór de tekeningen.
- Niet getest op een echte telefoon.

**Betrouwbaarheid:** A: middenbouw, risaliet, traptoren, vleugels, hoekgebouwen. B: luifel,
perronzijde, douanegebouw, bestelgoederengebouw. C: ketelhuis.

**Rekentijd:** hele bouw 1233 s (vergelijkingen 80 s per stuk, eindrender 65 s, bakken 902 s).
**Werktijd:** ongeveer 2 uur.

## Ronde 13: dakkapellen en noordelijke eindgevel (Claude Fable 5.2, 20-12-2026)

Kleine ronde op de gevels, daarna alles opnieuw gebouwd.
- Middenbouw: twee dakkapellen met puntdak op elk zijschild, op 4,2 en 12,3 m van de voorgevel
  (doorsnede GH, 959-3209). De topgeveltjes die de tekening daar toont zijn vereenvoudigd tot een puntdak.
- Hoekgebouwen: twee kleine dakkapellen op elk lang dakschild (zuidelijke eindgevel 959-3207 en
  luchtfoto 809779; de plaats is bij benadering).
- Noordelijke eindgevel: twee deuren met bovenlicht en één venster op de begane grond, en geen
  bovenvenster naast de toren (959-3207). De zuidelijke eindgevel houdt drie vensters per laag.
- Nieuw `hulp/verklein_beelden.py`: brengt de vergelijkingsrenders en de betrouwbaarheidskaart
  terug tot een palet, zodat `voorbeeld/` onder de 40 MB blijft. Draaien na elke volledige bouw.

Webmodel: 182.688 driehoeken op het scherm, 14 texturen, 11,1 MB. `voorbeeld/` 37,2 MB.
De afwijking op de overlays is niet veranderd (0,77 / 0,79 / 1,02 m). Wat nog niet klopt staat
bij ronde 12 en geldt nog, behalve de dakkapellen en de noordelijke eindgevel.
**Rekentijd:** 1212 s. **Werktijd:** ongeveer 20 minuten.

## Ronde 14: de overlays (Claude Fable 5.2, 20-12-2026)

Het doel uit de opdracht was een grootste afwijking kleiner dan 0,82 m op alle drie de overlays.
Na ronde 12 haalde GN44447 dat niet (1,02 m). Twee oorzaken, allebei in het model of de tijd, niet
in de camera:
- **Dakvoet van de traptoren.** Op alle drie de foto's ligt die hoger dan de 17,3 m die ik van de
  tekening las (0,3 m op GN8177, 0,55 m op F33007, 1,0 m op GN44447). Hij staat nu op 17,6 m. Dat
  is binnen de afleesfout van de tekening (0,2 tot 0,3 m).
- **Pinakel van het topgeveltje op de rechtervleugel.** Op de oudere foto GN44447 zit hij 1,0 m
  hoger dan op de foto's van de jaren dertig, en past hij bij de 14,3 m van de tekening. Op GN8177
  en F33007 is hij 13,7 m. Het model volgt het peiljaar; op GN44447 is het punt als ijkpunt vervallen.
  Of de pinakel is ingekort of vervangen, is niet bekend.

| Foto | Punten | Gemiddeld | Grootste afwijking | Ronde 10 |
|---|---|---|---|---|
| GN8177 | 16 | 13,2 px van 3972 | 0,79 m | 0,55 m |
| F33007 | 18 | 8,0 px van 1881 | 0,78 m | 0,77 m |
| GN44447 | 8 | 35,8 px van 5376 | 0,73 m | 0,82 m |

De grootste afwijking over de drie is nu 0,79 m (was 0,82 m). Het gemiddelde is op alle drie beter
dan in ronde 10. Vier maten zijn in totaal van de tekening naar de foto's bijgesteld (nok
hoekgebouwen, pinakel rechtervleugel, windvaan en dakvoet traptoren); alle andere komen rechtstreeks
van de tekening. Daarna is alles opnieuw gebouwd.

Webmodel na deze ronde: 182.752 driehoeken op het scherm, 14 texturen, 11,1 MB. `voorbeeld/` 37,2 MB.
Op de vergelijking met GN44447 staat het tramhuisje nog voor de linkervleugel; de omgeving is niet
opnieuw ingemeten (zie ronde 12). **Rekentijd:** 1220 s. **Werktijd:** ongeveer 30 minuten.

## Ronde 15: de eindgevels naar de tekening (Claude Fable 5.2, 20-12-2026)

De opdracht vraagt dat de eindgevels de tekeningen volgen. Na ronde 13 gold dat alleen voor de
begane grond van de noordelijke. Beide gevels zijn nu naast blad 959-3207 gelegd (80,8 px/m) en
van voren gerenderd.

| | Tekening | Model vóór deze ronde | Nu |
|---|---|---|---|
| Zuid, begane grond | drie vensters | drie vensters | drie vensters |
| Zuid, verdieping | blinde nis, venster, blinde nis | drie vensters | blinde nis, venster, blinde nis |
| Zuid, dak | grote dakkapel in het midden, twee kleine hoog | twee middelgrote | zoals de tekening |
| Noord, begane grond | deur, toren, dubbele deur, venster | zoals de tekening | ongewijzigd |
| Noord, verdieping | niets, venster, blinde nis | niets, venster, venster | zoals de tekening |
| Noord, dak | één grote dakkapel | twee middelgrote | één grote |

De assen van de vensters zijn niet verschoven: op de gevel lees ik 2,95 / 7,5 / 12,05 m van de
voorgevel, het model houdt de 3,2 / 7,7 / 12,3 m van de plattegrond (verschil binnen de afleesfout
van dit blad, en de plattegrond gaat voor).

**Wat op de eindgevels nog niet klopt**
- Noord: de toren is over de volle hoogte rond. Op de tekening staat hij tot de band op een
  rechthoekige onderbouw met twee steunberen, en heeft hij smalle vensters. Het bovenvenster in het
  midden is op de tekening tweelaags met drie lichten; in het model een gewoon venster.
- Zuid en noord: de lisenen met muurankers tussen de assen, de kelderlichten en de regenpijpen ontbreken.
- De dakkapellen op het schild naar de vleugel zijn gespiegeld van de eindgevel; daar is geen tekening van.
- Zuid: de grote schoorsteen staat op de plaats van de tekening (11,4 m van de voorgevel, tekening 11,5 m), maar is in het model 19,5 m hoog tegen 18,4 m op de tekening. De tweede schoorsteen bij de nok (op 3,7 m) ontbreekt.

Verder geldt de lijst van ronde 12 nog: omgeving niet opnieuw ingemeten, bijgebouwen met een
regelmatige rij vensters, ketelhuis geschat, perronkap zonder vakwerkspanten, hal op de demopagina
nog het oude model, niet getest op een echte telefoon.

Webmodel na deze ronde: 182.458 driehoeken op het scherm, 14 texturen, 11,1 MB. `voorbeeld/` 37,2 MB.
De overlays zijn niet veranderd (0,79 / 0,78 / 0,73 m): op de eindgevels ligt geen ijkpunt.
**Rekentijd:** 1219 s. **Werktijd:** ongeveer 40 minuten.

## Ronde 16: het licht (Claude Fable 5.2, 20-12-2026)

Vraag van Tim: een ronde met realistisch licht, met echte ray tracing, daarna ingebakken zodat het
model snel blijft.

**Wat er al was.** Het webmodel werd al gebakken met de padvolger van Blender (Cycles): per bouwdeel
één textuur met materiaal, zonlicht, hemellicht en weerkaatst licht. Dat het er vlak uitzag, lag
niet aan de methode maar aan vijf dingen eromheen. Die zijn in deze ronde aangepakt.

| Wat | Was | Nu |
|---|---|---|
| Plaats van de zon in de hemel | De heldere kant van de hemel lag achter het gebouw, gespiegeld ten opzichte van de zonlamp: het hemelmodel van Blender telt de draaiing vanaf +Y, ons bestand vanaf het plein (-Y) | Hemel en zon aan dezelfde kant |
| De zon zelf | Losse lamp, sterkte 8 en kleur met de hand gekozen | De zonneschijf van het hemelmodel (meervoudige verstrooiing): sterkte en kleur volgen uit de weg door de dampkring bij 19 graden zonshoogte |
| Lucht | Veel nevel (aerosol en stof 2,5): zacht, plat licht | Schone lucht na regen (1,0), een dunne sluier laat 80% van de zon door, schijf 1,2 graden: scherpe slagschaduwen |
| Wolken | Overal even donker | Aan de zonkant 80% lichter; de bui hangt donker achter het gebouw; een opening rond de zon |
| Weerkaatsingen | Hoogstens 3 diffuse | 8 diffuse, 12 in totaal: licht van het plein komt onder de luifel |
| Kleurweergave van het bakken | Eigen eenvoudige kromme (Reinhard), anders dan de renders | Dezelfde als de renders (AgX, zelfde belichting): Blender bewaart het bakbeeld zoals een render |
| Bakken | 48 samples | 128 samples, met ruisonderdrukking |
| Kap van het hoofdperron | Glasstrook van dicht donker materiaal met een dicht beschot eronder: geen daglicht, het perron was bijna zwart | Glas dat daglicht doorlaat (45% recht, de rest verstrooid), geen beschot onder het glas |
| Pixels van de textuur | Gelijk verdeeld naar oppervlak: aan de perronzijde ging 89% naar perron en kap | Per materiaal een gewicht (`[web].texeldichtheid`): gevels krijgen meer |
| Achtergrond in de kijker | Egaal grijs verloop | De hemel van `[licht]` als rondom-beeld (`hemel.jpg`, 4096 px) |

Gemeten aan de wereld zelf (rondom-render, `lucht_sterkte` 0,16):

| | Oud | Nu |
|---|---|---|
| Zon, loodrecht (rood / groen / blauw) | 8,0 / 7,2 / 6,1 (lamp) | 17,6 / 13,6 / 8,5 (zonneschijf, na 80% doorlating) |
| Zon op een liggend vlak | 2,3 | 4,3 |
| Hemel op een liggend vlak | 1,3 | 1,6 |
| Verhouding zon tot hemel | 1,8 op 1 | 2,7 op 1 |

De zon is dus ruim twee keer zo sterk en duidelijk warmer dan de oude lamp, en de hemel iets
lichter doordat de heldere kant nu aan de goede kant ligt. De belichting is 1,3 stops lager gezet
(van +0,8 naar -0,5).

**De kijker.** Twee kleine dingen horen bij het licht:
- De kijker trekt bij het tekenen van elke kleur een klein bedrag af (toonomzetting "neutral", hoogstens
  0,04). Dat bedrag tellen we er bij het bakken vooraf bij op, zodat het beeld gelijk is aan de bak.
- Het licht is gebakken voor één belichting, die van het zonnige plein. Draait de camera naar de
  perronkant (schaduw), dan maakt de kijker de belichting ruimer, tot 1,6 keer, zoals het oog doet.
  Van boven gezien verandert er niets. Dat is een keuze voor de leesbaarheid, geen eigenschap van het licht.

**Gemeten na de bouw**

| Grens van het webprototype | Waarde |
|---|---|
| Hoogstens 200.000 driehoeken | 182.458 op het scherm (met het spiegelbeeld) |
| Texturen hoogstens 2048 x 2048 | 14 gebakken texturen; de hemel is een rondom-beeld van 4096 x 2048 |
| Hoogstens 15 MB | 12,3 MB plus 0,2 MB hemel en 0,3 MB omgeving |

De hemel is breder dan 2048 px: op 2048 was hij in beeld te wazig. Het is één beeld van 0,2 MB;
wil je strikt binnen de grens blijven, zet dan `[web].hemel_px` op 2048.
In de ingebouwde browser (Mac mini M1): 60 beelden per seconde bij 1183 x 833 en in telefoonformaat
(375 x 550, dubbele dichtheid), langste beeld 19 ms. De belichting loopt bij ronddraaien van 1,0 naar
1,6 en terug; de hal schakelt terug naar 1,0 zonder hemel. `voorbeeld/` is 38,4 MB.
De overlays zijn niet veranderd (0,79 / 0,78 / 0,73 m): alleen het licht is anders.

**Wat nog niet klopt (eerlijk)**
- Het licht blijft een vrije keuze (`[licht]`: ochtend na regen, zon 55 graden links van de gevel,
  19 graden hoog). Geen bron zegt hoe het er op een bepaalde dag uitzag.
- De wolken zijn een ruispatroon op een bol, geen wolken met volume. Ze krijgen geen licht van de zon
  en werpen geen schaduw op het plein.
- De perronkant ligt in de schaduw en blijft donker; de kleur van de baksteen is daar dof. Zo is het
  in het echt op dat uur ook, maar het is minder fraai dan de pleinkant.
- De doorlating en kleur van het kapglas zijn gekozen, niet gemeten. Het glas is in de kijker van
  onderen even donker als van boven: één textuur voor beide kanten.
- Spiegelingen in ruiten en plassen komen in de kijker uit één rondom-beeld, niet uit ray tracing.
- De scherpte van de schaduwen is begrensd door de textuur: 2048 px per bouwdeel. Op het plein is
  een pixel ongeveer 10 cm.
- De hal van binnen (`interieur_web.glb`) is niet opnieuw gebakken; die is van de interieuragent.
  De nieuwe `[licht]` en het grotere aantal weerkaatsingen werken wel door als het interieur opnieuw
  wordt gebouwd.
- Niet getest op een echte telefoon.

**Rekentijd:** hele bouw 1997 s (vergelijkingen ongeveer 100 s per stuk, eindrender 84 s, bakken
1570 s; was 890 s op 48 samples). **Werktijd:** ongeveer 2,5 uur, waarvan tien minuten verloren
aan twee onnodige herstarts van de bouw.

## Ronde 17: echt doorzichtige ruiten, binnen en buiten (Claude Fable 5.2, 20-12-2026)

Vraag van Tim: de hal ook opnieuw bakken met het nieuwe licht, en de ruiten in de binnen- en de
buitenversie echt doorzichtig maken. Daarvoor mocht ik de bestanden van het interieur aanraken.

**Wat er was.** De hal op de interieurbranch werd verlicht met ruim dertig met de hand geplaatste
lampen ("Daglicht") en raamvlakken die zelf licht gaven. De ruiten van de schil waren donker en
spiegelend. Er ging dus geen licht door glas, en geen blik.

**Eerst samengevoegd.** De laatste stand van `gebouw/G0228-station-interieur` (19dd6ea: de hal ingepast
op de schil van 1892) is in deze branch gevoegd. Twee dingen moesten erbij:
- `interieur.py` las nog `perronzijde.kappen_y_m`; dat veld is in ronde 12 vervangen door `kappen`.
- In de werkmap van het interieur stond een niet-vastgelegde hulp voor de bakrichting (`tegenvlak`,
  63 regels, van 11:25 vanochtend). Die heb ik overgenomen, omdat hij precies voor de webbak is
  geschreven; de tabel `[maatverantwoording]` uit dezelfde werkmap niet.

**Het licht in de hal** (alleen voor het webmodel, schakelaar `[web].ramen_doorzichtig`):
- De hulplampen blijven uit. Het glas van de schil en van de binnenwanden laat licht recht door
  (met de tint van het glas) en spiegelt een klein deel. Het glas-in-lood van de binnenwanden houdt
  zijn loodlijnen: die zijn dicht en werpen schaduw. De hal krijgt haar licht dus van dezelfde zon
  en hemel als de buitenkant.
- Geen brekend glas: Cycles rekent licht door brekend glas op een mat vlak niet mee zonder caustics,
  en dan blijft de hal donker. Een dunne ruit breekt de blik ook nauwelijks.
- Belichting van de bak binnen: 4,3 stops (buiten -0,5). Binnen is het bijna vijf stops donkerder
  dan op het plein; zo is het in het echt ook.

**De doorkijk in de kijker.** Er blijven twee modellen, één per stand; samen zouden ze 390.000
driehoeken zijn, bijna het dubbele van de grens.
- *Van binnen naar buiten.* De 42 ruiten van de hal zijn losgemaakt van de wand en doorzichtig
  (dekking 14%, het lood dekt). Erachter ligt `uitzicht.jpg`: een rondom-beeld van buiten, met de
  padvolger gemaakt vanuit het midden van de hal op ooghoogte. Het gebouw zelf is daarin weggelaten
  voor de camera, maar houdt zijn schaduw. Je ziet luifel, plein, tramhuisje, perron en kap.
- *Van buiten naar binnen.* De 41 ruiten van de hal (middenbouw, risaliet, perrongevel, onder de
  goot) zijn half doorzichtig (dekking 30%) en spiegelen nog. Erachter staat de hal zelf, sterk
  vereenvoudigd: `voorbeeld/_bak/hal_schim.glb`, 14.120 driehoeken, met hetzelfde bakbeeld op een
  kwart van de resolutie en 1,5 stop ruimer belicht dan buiten. Wanden met raamopeningen zijn heel
  gelaten, gewelf, bogen en zuilen ingeklapt, het loket is zijn omhulsel in één kleur, betimmering
  en los klein werk zijn weggelaten.
- De andere ruiten (vleugels, hoekgebouwen, bijgebouwen, dakkapellen) blijven spiegelen: daarachter
  is niets gemaakt.

**Volgorde van bouwen.** `hal_schim.glb` staat niet in git. Wie het buitenmodel met doorkijk wil
bouwen, bakt eerst de hal:

    scripts/blender.sh --background --python gebouwen/G0228_station/bouw.py -- --interieur --web
    scripts/blender.sh --background --python gebouwen/G0228_station/bouw.py

Zonder dat bestand werkt de tweede regel ook; de ruiten van de hal spiegelen dan en het logboek zegt dat.

**Gemeten**

| | Buiten | De hal | Grens |
|---|---|---|---|
| Driehoeken op het scherm | 196.578 | 193.711 | 200.000 |
| Texturen | 14 gebakken, plus 8 kleine van de hal | 12 gebakken, plus het glaspatroon | 2048 px |
| Omvang | 12,6 MB + 0,5 MB hemel en omgeving | 6,6 MB + 0,4 MB uitzicht | 15 MB |
| Beelden per seconde (browser, Mac mini M1) | 60 | 60 | |
| Idem in telefoonformaat (375 x 550, dubbele dichtheid) | 60 | 60 | |

`voorbeeld/` is 39,4 MB (grens 40), met de nieuwe losse beelden van de hal. De standpunten in de hal zijn verlegd naar de vrije vloer voor het loket
(het oude punt lag in het nieuwe loket).

**Wat nog niet klopt (eerlijk)**
- Het uitzicht van binnen is één beeld vanaf één punt. Loop je in de hal een paar meter opzij, dan
  verschuift de luifel niet mee zoals hij in het echt zou doen. Het beeld is 4096 px breed (boven de
  grens van 2048 voor texturen) en door de ruimere belichting bleek.
- De hal achter de ruiten is een schim: geen betimmering, geen lampen, het loket een effen blok.
  Van dichtbij door een ruit gezien is dat te zien.
- De ruiten van de schil hebben in de kijker geen glas-in-lood; de binnenruiten wel. Van buiten zie je
  dus blank glas waar van binnen lood zit.
- De interieuragent had in de binnenwanden mat en lichtgevend glas gekozen. Dat is nu doorzichtig
  glas-in-lood. Of het glas van de hal helder of mat was, zegt geen bron die ik heb gezien.
- Alleen de hal is van binnen gemaakt. Wachtkamer en buffet doen in de kijker niet mee.
- De losse beelden van de hal (`interieur_*.png`) zijn opnieuw gerenderd uit de samengevoegde code,
  zodat ze bij de aangepaste hal passen. Ze zijn met de hulplampen van de interieuragent verlicht,
  niet met het daglicht van het webmodel: het model en de beelden verschillen dus in licht.
  `interieur_vergelijking_F65733.png` is gemaakt maar staat niet in `voorbeeld/` (omvang).
- Niet getest op een echte telefoon.

**Een fout van mij, hersteld.** Sinds ronde 16 komt de zon uit het hemelmodel en bestond de lamp
"zon" niet meer. De doorsnede en de betrouwbaarheidskaart van het interieur zetten juist die lamp
aan en liepen daarop vast. De lamp staat er nu weer, zonder licht te geven; die twee bladen zetten
hem zelf aan.

**Rekentijd:** hal bakken 667 s, buitenkant 1989 s (waarvan bakken 1562 s), dertien losse beelden
van de hal 2150 s. **Werktijd:** ongeveer 3,5 uur.

## Ronde 18: glas-in-lood buiten en spiegeling als echt glas (Claude Fable 5.2, 20-12-2026)

Vraag van Tim: het glas-in-lood van binnen ook buiten gebruiken, en de spiegeling in de ruiten
realistischer maken.

**Glas-in-lood buiten**
- De binnenwanden van de hal hebben zeskantig glas-in-lood (patroon `Patroon_matglas` van de
  interieuragent, vijf tegels over de breedte van een opening, één tegel per 0,9 m hoogte). Dat
  patroon ligt nu met dezelfde verdeling op de buitenruiten van de hal. De binnenwand neemt zijn
  openingen over van de schil, dus het lood buiten valt samen met het lood binnen.
- Daarvoor is al het glas van de hal in de schil `glas_lood` geworden: ook de bovenlichten van de
  deuren, de twee vensters op de begane grond en de perrondeuren van de hal. Dat was blank glas.
  De ronde wijzerplaat blijft blank (binnen is dat "uurglas"). Geen maat of opening is gewijzigd.
- Op de ruiten ligt een tweede UV-laag (`Ruit`, in `render.ruit_uv`); de laag voor het bakken blijft
  de eerste.
- In de renders (Cycles) heeft `glas_lood` nu hetzelfde zeskantige patroon in plaats van vierkante
  ruitjes van 16 cm.

**Spiegeling.** De ruiten waren een spiegel van 30 tot 38%, van elke kant even sterk. Dat is geen glas.
- Nu is het glas: recht van voren kaatst een ruit ongeveer 8% (twee glasvlakken van elk 4%), onder
  een schuine hoek loopt dat op naar bijna alles. Dat rekent de kijker zelf uit voor een niet-metaal.
- Achter dicht glas is het donker, zoals bij een onverlichte kamer overdag.
- Elk ruitje van het glas-in-lood is een fractie anders gekanteld (ongeveer anderhalve graad) en een enkel
  ruitje is dof: de spiegeling breekt per ruitje. Blank glas golft licht, zoals getrokken glas.
- De omgeving waarin de ruiten spiegelen is nu een rondom-beeld met volle lichtsterkte (`lucht.hdr`,
  1024 x 512) in plaats van een gewone foto: de lucht bij de zon is echt feller dan de bui erachter.
  De zonneschijf zelf is afgekapt op 300, anders overstraalt hij alles.
- Bij de ruiten met doorkijk dimt de dekking (40%) ook de spiegeling; die is daar evenveel versterkt.

**Wat je ervan ziet.** De ruiten zijn donkerder dan eerst. Van boven en recht van voren spiegelen ze
weinig, want daar kaatst glas weinig en ligt er in de spiegelrichting vooral plein. Langs de gevel
kijkend zie je de lucht erin. Van dichtbij zie je het lood en erachter de hal.

**Wat nog niet klopt (eerlijk)**
- De zon zelf zie je in deze kijker nooit in een ruit spiegelen: daarvoor zou de camera lager dan
  de ruit moeten staan, en hij blijft altijd op of boven zijn richtpunt.
- De spiegeling komt uit één rondom-beeld vanaf één punt (12 m voor de gevel, 8 m hoog). Een ruit
  ver daarvandaan spiegelt dus niet precies wat er tegenover hem staat. Ray tracing van
  spiegelingen per beeld kan de kijker niet.
- Bij doorkijk komt de spiegeling onder een schuine hoek niet verder dan 40% (de dekking); echt glas
  gaat daar naar bijna 100%.
- Of de hal buiten glas-in-lood had en op welke ruiten, zegt geen bron die ik heb gezien. Dit volgt
  de keuze van de interieuragent. De foto's van de voorgevel heb ik er niet opnieuw op nagekeken.
- De losse beelden van de hal zijn niet opnieuw gerenderd; op `interieur_ingang.png` heeft het
  bovenlicht van de deur nog blank glas.
- De eindrender is in `voorbeeld/` teruggebracht tot een palet van 255 kleuren (3,3 naar 1,0 MB), om
  ruimte te maken voor `lucht.hdr`.
- Niet getest op een echte telefoon.

**De hal laadde niet op de telefoon (fout van mij, hersteld tijdens deze ronde).** Tim meldde dat de
binnenkant op de website niet meer laadde: Safari gaf "er heeft zich herhaaldelijk een probleem
voorgedaan". Dat is een pagina die om geheugen wordt afgesloten. Twee oorzaken, allebei van mij:
- In ronde 16 en 17 heb ik hemelbeelden van 4096 px toegevoegd, boven de grens van 2048 voor
  texturen. Ik had dat gemeld, maar de grens bestaat juist voor de telefoon.
- Bij het wisselen van buiten naar binnen hield de kijker het oude model vast tot het nieuwe geladen
  was, en bewaarde hij daarna beide.

Wat er nu gebeurt (in `voorbeeld/index.html` en `hulp/publiceer.sh`, direct op de live pagina gezet):
- Op een telefoon (smal scherm of aanraakbediening) een hemel van 2048 px.
- Bij het wisselen wordt eerst het oude model losgelaten en dan pas het nieuwe geladen; de kijker
  bewaart geen eerdere modellen meer.
- Valt de pagina toch weg tijdens het laden, dan neemt ze de volgende keer lichte modellen met
  texturen van 1024 px (een kwart van het geheugen). `hulp/maak_klein.py` maakt die bij het
  publiceren; ze staan niet in `voorbeeld/`.

Gecontroleerd in de browser in telefoonformaat: wisselen heen en terug zonder fouten, en na een
nagebootste vastloper laadt de pagina de lichte modellen. Niet gecontroleerd op een echte telefoon;
dat kan alleen Tim. Een meting in telefoonformaat op de Mac zegt niets over het geheugen van een iPhone.

**Rondlopen in de hal** (vraag van Tim, tijdens deze ronde; alleen `voorbeeld/index.html`)
- Een tik op de vloer en je loopt erheen. Eén vinger slepen blijft rondkijken. Een tik is pas een tik
  als de vinger minder dan 10 px beweegt en binnen 0,6 s weer omhoog gaat; anders is het kijken.
  Geen sleepgebaar om te lopen: verticaal slepen is op de pagina scrollen.
- Zodra de vinger de vloer raakt ligt daar een ring, nog voor het loslaten. Hij ligt plat op de vloer
  (verder weg kleiner en platter) en vervaagt als je er bent.
- De beweging is een veer zonder doorschieten, 0,8 s voor een stap tot 1,6 s voor de hele hal. Tik je
  onderweg ergens anders, dan buigt hij om vanaf waar je bent, met de snelheid die je had.
- De camera draait nu op een halve meter om het punt waar je staat (was 2,4 m): rondkijken in plaats
  van om een punt heen lopen. De knoppen bovenin lopen naar vaste plekken; dat is ook de weg voor
  toetsenbord en schermlezer.
- Je blijft 0,9 m van de wanden. Op een wand, het loket of een bank tikken doet niets.
- Wie "minder beweging" heeft aangezet, krijgt een korte overvloeiing in plaats van de rit.
- De eerste keer ligt er een ring met "Tik op de vloer om te lopen" op de vloer.

Gebruikte skills van Emil: gestures (tik tegen slepen, volgen van de vinger), apple-design (reactie
bij het neerzetten, veer zonder doorschieten, vertrekken vanaf de huidige plek), interrupt-ui (omkeren
halverwege), mobile-native (raakvlakken, geheugen) en animate (mag dit bewegen, minder beweging).

Getest in de browser in telefoonformaat, met echte muisklikken als tik:

| Waar | Onderbroken door | Wat er gebeurde | Oordeel |
|---|---|---|---|
| Lopen naar links | Tik rechts na 0,4 s | Boog om zonder sprong; grootste stap 0,31 m per 50 ms, daarna naar het nieuwe doel | goed |
| Stilstaan | Horizontaal slepen van 140 px | Draaide, liep niet, geen ring | goed |
| Stilstaan | Tik op het loket | Niets | goed |
| Wisselen naar buiten tijdens lopen | | Niet getest | open |

Wat nog niet klopt: je loopt door de lage afzethekken voor het loket heen (alleen wanden houden je
tegen); het uitzicht door de ruiten is gemaakt vanaf het midden en verschuift niet mee; met twee
vingers of een echt sleepgebaar op een telefoon is het niet getest, en "minder beweging" ook niet.

**Gemeten na de bouw van ronde 18**

| | Buiten | De hal | Grens |
|---|---|---|---|
| Driehoeken op het scherm | 196.578 | 193.711 | 200.000 |
| Omvang | 12,7 MB + 1,4 MB omgeving en hemel | 6,6 MB + 0,4 MB uitzicht | 15 MB |
| Lichte versie voor telefoons (bij publiceren) | 6,1 MB | 4,5 MB | |
| Beelden per seconde (browser, Mac mini M1) | 60 | 60 (in ronde 17 gemeten) | |

`voorbeeld/` is 38,1 MB. **Rekentijd:** hal 670 s, buitenkant 1997 s (waarvan bakken 1563 s).
**Werktijd:** ongeveer 3 uur, met het herstel voor de telefoon en het rondlopen erbij.

## Demopagina: beelden in het groot (Claude Fable 5.2, 20-12-2026)

Vraag van Tim: een soepele manier om de beelden op de site groot te bekijken en naar het vorige en
volgende te vegen. Alleen `voorbeeld/index.html`; geen bibliotheek erbij.

- **Openen.** Tik op een beeld en het groeit vanaf zijn eigen plek tot het scherm vult (340 ms). Sluiten
  brengt het terug naar de plek van het beeld dat je dan voor hebt; de strook erachter schuift mee.
- **Vegen.** Opzij vegen is het schuiven van de browser zelf, met vastklikken per beeld. Dat volgt de
  vinger, houdt zijn vaart en is op elk moment te stoppen; een eigen nagebouwde veeg doet dat slechter.
- **Sluiten met een gebaar.** Omlaag slepen: het beeld volgt de vinger en de achtergrond wordt lichter.
  Verder dan 110 px of een snelle haal sluit, anders veert het terug. Omhoog geeft het mee met weerstand.
- **Toetsenbord en muis.** Pijltjes en Escape werken, zonder beweging. Met een muis staan er pijlknoppen;
  op een telefoon niet. Een echt dialoogvenster: de aandacht blijft erin en keert terug naar het beeld.
- **Geheugen.** Alleen het beeld dat voor staat en zijn buren zijn geladen.
- **Minder beweging.** Dan geen groeien en terugvliegen, alleen verschijnen en verdwijnen.

Gebruikte skills van Emil: gestures (richting kiezen na 10 px, de vinger volgen, afstand of vaart
bij het loslaten, weerstand aan de rand), apple-design (groeien vanaf de bron, dezelfde weg terug),
interrupt-ui (onderstaande proeven), mobile-native (schuiven van de browser, raakvlakken van 44 px,
veilige randen) en animate.

| Waar | Onderbroken door | Wat er gebeurde | Oordeel |
|---|---|---|---|
| Openen | Sluiten na 110 ms | Het beeld vloog terug vanaf waar het was (361 px breed, niet 375), zonder sprong | goed |
| Terugvliegen | Een ander beeld openen | Het nieuwe opende meteen, het oude vloog door en ruimde zichzelf op | goed |
| Slepen, 60 px traag | Loslaten | Veerde terug, bleef open | goed |
| Slepen, 200 px traag | Loslaten | Sloot; de pagina was direct weer te bedienen | goed |
| Slepen omhoog, 150 px | Loslaten | Gaf 52 px mee en veerde terug | goed |
| Open | Escape | Sloot in één keer, aandacht terug op het kleine beeld | goed |
| Slepen tijdens het openen | | Niet getest; het beeld verspringt dan waarschijnlijk | open |

Wat niet getest is: het vegen zelf met een vinger (de proefbrowser stuurt muisklikken; ik heb met de
pijltoetsen en met schuiven uit een script gecontroleerd dat de teller, het laden en het vastklikken
kloppen), inzoomen met twee vingers (zit er niet in), en een echte telefoon.

## Demopagina: focus en indrukken op de telefoon, ronde tekenknoppen (Claude Fable 5.2, 20-12-2026)

Melding van Tim: gekke focus-states op mobiel. Nagelopen met de skill mobile-native; alleen
`voorbeeld/index.html`.

| Wat er mis was | Waarom | Wat er nu staat |
|---|---|---|
| Een rand om een beeld of knop na een tik | De pagina verplaatst zelf de aandacht bij het openen en sluiten van een groot beeld; browsers tekenen daar dan een focusrand omheen, elk op hun eigen manier | De pagina houdt bij of er het laatst met aanwijzer of toetsenbord is bediend. De rand verschijnt alleen bij het toetsenbord |
| Beelden gaven op iOS niets mee onder de vinger | Safari geeft alleen knoppen en koppelingen een ingedrukte staat, tenzij de pagina op aanraking luistert | Een lege luisteraar op aanraking; elk beeld krimpt 1,8% en wordt een tint donkerder. Indrukken begint 60 ms na de aanraking, zodat vegen door de strook niet flitst |
| Lang indrukken op een beeld opende het menu van de telefoon | De beelden zijn hier knoppen | Geen menu, geen meeslepen, geen dubbeltik-zoom op het beeld |
| De balk van de telefoon bleef licht boven het donkere venster | Eén themakleur | De themakleur wordt donker zolang een beeld groot open staat |

De knoppen met alleen een teken (volledig scherm, sluiten, bladeren) zijn rond en van donker glas
zonder rand. De knoppen met tekst en alle letters houden de vorm van het blad (Gill Sans, kleine
kapitalen, rechte hoeken). Hover stond al achter de juiste voorwaarde en de tikflits was al uit.

Gecontroleerd in de browser in telefoonformaat: na openen en sluiten met een tik staat er geen rand
(ook niet op het element dat de aandacht krijgt), en na Tab verschijnt hij wel. Alleen op een echte
telefoon te zien en dus niet gecontroleerd: de ingedrukte staat onder de vinger, het uitblijven van
het menu bij lang indrukken, en de kleur van de balk.

## Fotoreeks: opnamen zoals een fotograaf ze maakt (Claude Fable 5.2, 20-12-2026)

Vraag van Tim: mooiere foto's, als een fotograaf met een camera, vanaf sommige hoeken met bokeh, en
afwisselend.

**Hoe.** Nieuw: `bouwlib/fotos.py`, aan te roepen met `bouw.py -- --fotos`. Elke foto staat als `[[foto]]`
in `gebouw.toml`: standpunt, richtpunt, brandpuntsafstand, diafragma en zo nodig een eigen scherpstelafstand
en belichting. De padvolger rekent de scherptediepte uit zoals een lens het doet; er wordt niets
achteraf vervaagd. Eerst de buitenopnamen met het donkere glas van de renders, daarna wordt het glas
doorlatend en krijgt de hal haar licht van zon en hemel door de ruiten (zoals in het webmodel), zonder
de hulplampen. Na het renderen lichte vignettering en fijne korrel.

| Foto | Lens | Diafragma | Wat het doet |
|---|---|---|---|
| plas | 14 mm | f/8 | laag vanaf de natte keien, alles scherp, lijnen die naar boven lopen |
| mast | 85 mm | f/2 | vakwerkmast scherp op 3,6 m, gevel en klok onscherp |
| luifel | 35 mm | f/2 | een kolom scherp, de deuren lossen op |
| topgevel | 200 mm | f/5,6 | lange lens: de lantaarn van het plein voor de topgevel |
| hal | 20 mm | f/5,6 | het overzicht in ochtendlicht |
| kapiteel | 85 mm | f/1,8 | leeuwenkop scherp, de hal lost op |
| loket | 50 mm | f/2 | lessenaar scherp, afzethekken onscherp |
| hanglamp | 135 mm | f/2,8 | de lamp tegen een onscherpe gaanderij |
| vloer | 35 mm | f/2 | laag over de tegels, een zonnevlek als lichtschijf |
| voorwand | 35 mm | f/4 | omhoog naar vensters, wijzerplaat en gewelf |
| glas | 85 mm | f/2 | glas-in-lood van dichtbij, het plein erachter |

**Wat er op de pagina veranderde.** De elf foto's staan vooraan in de twee beeldbladen; de vergelijkingen
met de archieffoto's, de doorsnede en de betrouwbaarheidskaart staan erachter. Uit `voorbeeld/` zijn
zes beelden van het interieur weggehaald die de pagina niet meer gebruikt (eindrender, wijzerplaat,
kapiteel, hanglamp, venster, ingang). Ze zijn opnieuw te maken met `bouw.py -- --interieur`.

**Omvang.** PNG is geen goede vorm voor foto's. Om onder de 40 MB te blijven staan de foto's in
`voorbeeld/` op 1600 px breed met een palet van 255 kleuren (0,45 tot 0,68 MB per stuk), en is het
omgevingsbeeld `lucht.hdr` teruggebracht van 1024 naar 768 px. `voorbeeld/` is 39,5 MB. Er is geen
ruimte meer over: een beeld erbij betekent een beeld eraf.

**Wat niet goed is (eerlijk)**
- Twee opnamen zijn geprobeerd en weggelaten: omhoog langs de traptoren (vooral lucht) en het perron
  onder de kap (kap en perron zijn daar te kaal voor). De perronkant heeft dus geen foto.
- Op de wanden van de hal zitten in het overzicht nog vlekken van de ruisonderdrukking: het licht komt
  alleen door de ruiten en dat is voor de padvolger moeilijk. Met 512 monsters is het minder, niet weg.
- De scherptediepte laat ook zien waar het model grof is: de vakwerkmast bestaat uit platte strippen,
  de keien bij de plas zijn een patroon op een vlak.
- Het palet geeft in egale luchten lichte banden; de korrel maskeert dat grotendeels.
- Standpunt, lens en licht zijn vrije keuzes van nu. Geen foto doet een archieffoto na; daarvoor
  zijn de vergelijkingen.

**Rekentijd:** dertien opnamen op 1920 px 2143 s (70 tot 255 s per stuk), de plas en de hal opnieuw
432 s. **Werktijd:** ongeveer 2 uur.

## Ronde 19 · Ingang aan het Stationsplein (GPT-6, Codex, 21-12-2026)

Op verzoek van Tim nu de buitenzijde van de vestibule, op de interieurbranch na
synchronisatie met 838219f. De andere werkmap blijft ongemoeid. Onderzoek en
model voor de gewone toestand omstreeks 1935. Zie de bronnentabel in bronnen.md.

- HUA 959-3205 en 3209 GH laten de opbouw van de luifel zien. Op 3210 ontbreekt
  de rij palen voor de deuren. GN11218 bevestigt het vrije bordes, toont de gedraaide
  hangstijlen, meloenvormige knoppen en het schuine kalf. De kap heeft nu vijf
  aaneengesloten dakvlakken, sporen, schoren, lood, een gezaagde lijst en hangstijlen.
- GN11219 geeft de gezaagde punten, donkere schulpen, negen rozetten, Romeinse
  cijfers (IIII), binnenring voor de uren 13–24 en de ruitvormige sierband van het
  uurwerk. Het bestek tekent een groter wit vlak en een andere wijzerstand.
  Gevolgd zijn het latere blad en de stand omstreeks één uur op GN8177 en GN8178.
  Een eerste proef met een losliggende ruitkrans gaf scherpe driehoekige schaduwen.
  De band ligt nu op een geprofileerde rand. De leien verspringen per rij per schild.
- Twaalf medaillons en een ster in het hoge ronde venster naar 3205 en F33161.
  Op GN8177 zijn daar geen grote wijzers af te lezen. Het glas blijft vrij. De
  ijzeren tweelichten, gemetselde rollagen, profiellijsten, bovenlichten en paneeldeuren
  volgen 3205 en GN11218. Na de eerste proef de roeden vlak tegen het glas gezet.
  Alle deuren staan dicht voor de vaste opname. De tijdelijke borden, vlaggen en
  ereversiering op de foto's zijn weggelaten.
- Overlay GN8177 met hulp/overlay.py, werkmateriaal uitsluitend in referenties.
  Op 1920 px ligt het hart van het ronde venster binnen circa 2 px. Drempel in de
  middenas circa 15 px lager (ongeveer 0,45 m). Het peil van de schil en de hal
  blijft 0,75 m. Eerste diameter van de luifelklok 0,94 m. Na projectie van de
  witte cirkel in GN8177 en F33007 bijgesteld naar 0,87 m en het hart naar 5,90 m.
  Bij de vaste camera's resteert circa 0,20 m op GN8177 (14 à 15 px op 3972)
  en 0,14 m op F33007 (4 px op 1881). GN44447 is onscherp, het hart wijkt daar
  ongeveer 1 m af bij de bestaande camera met aangenomen brandpunt.
- A voor de hoofdvorm van de middenbouw, B voor de luifel, C voor kleur, glans,
  houtsnijwerk, de afgedekte voet van de klok en het exacte beslag. De proef op
  doorsnijdingen met BVH-bomen geeft nul contacten van interieur met buitenkant.
  De tien openingen in het voorvlak blijven behouden.

Werktijd circa 23 minuten. Blender 5.3.1, Cycles op Metal. Oude toestand 38 s,
eerste drie proeven 86 s, volgende drie 89 s, overlayrender 37 s, twee laatste
proeven 86 s. De laatste bouw telt 235.103 driehoeken inclusief het plein.
Drie werkbeelden op 960 px in de fotoreeks. Volgende ronde de eindbeelden,
de GLB en de lichtere uitvoering voor de browser.

## F7 Ingezwenkte torenspits, #56 (Claude Opus 5.5, 21-12-2026)

**Gedaan**
- `toren()` opgesplitst in `bouwlib/torens/`: `traptoren.py`, `zuidtoren.py` en `noordtoren.py` met elk de
  huidige schacht, `spits.py` met spits, bekroning en dakkapelletjes. `toren()` in `geo.py` kiest de toren
  aan de hand van het gekozen bouwdeel, zodat `station.py` gelijk blijft. Toets: de vlakken per bouwdeel zijn
  gelijk op detail 0, 1 en 2 (hash), de aanzichten pixel voor pixel, de render van GN8177 op 45 van 624.000
  pixels één grijswaarde na (ruis van Cycles).
- Spits naar 959-3205, 3206 en 3207, per pixelrij gemeten en gefit als rechte lijn plus exponentiële
  inzwenking (restfout 1-3 cm; maten in het dossier F7). Traptoren achtkant, zuid- en noordtoren rond. De
  noordtoren is op 3207 en 3205 gemeten; die verschillen in de inzwenking (verval 0,34 en 0,53 m), het model
  neemt het gemiddelde.
- Dakkapelletjes alleen nog op de traptoren, elk met een spitsje en makelaar; zuid en noord hebben er op de
  tekening geen. Eerst op de hoogte van de tekening (onderkant 2,46 m boven de dakvoet, 3205 en 3206 gelijk),
  daarna op verzoek van Tim op die van GN8177 (1,5 m), zie hieronder.
- Na opmerking van Tim ("vooral de bovenkanten kloppen nog niet") de bekroning naar de tekening: krullen,
  luikjes, bol, makelaar met krans en lelie, windvaan met tegenarm op de traptoren. De leien houden op in de bol.
- Gootlijst van de traptoren 0,12 m in plaats van 0,22 m, zodat hij onder de voet blijft.

**Bijsturing en aannames**
- Hoogten (dakvoet, punt, top) blijven uit `gebouw.toml`. Daardoor is de bekroning van de traptoren 0,82 keer
  zo hoog als getekend (top 29,0 m naar de foto's, logboek ronde 12); GN8177 bevestigt dat. Bij de noordtoren
  ligt de dakvoet 1,2 m hoger dan op 3207 (open vraag A8.2), dus is de spits daar korter dan getekend.
- Dakkapelletjes, bijgestuurd naar GN8177 op verzoek van Tim. Op de tekening (3205 en 3206) staat de onderkant
  2,46 m boven de dakvoet. Op GN8177 staat hij op ca. 1,5 m; dat is teruggerekend door modelpunten met de
  geijkte camera op de foto te projecteren. Het venster en de gootlijsten van drie kapellen gaven 1,39-1,52 m.
  Lijf en spitsje zijn op de foto even groot als getekend. In de overlay vallen venster en makelaars nu op de foto.
  Mijn eerste schatting (0,6 m lager) hield geen rekening met het perspectief: de kapellen steken naar de
  camera toe uit en lijken daardoor hoger.
- Het issue noemde de dakkapelletjes "ca. 1,7 m" te laag; de tekening geeft 0,85 m hoger dan het oude model,
  de foto 0,15 m lager.
- Voet = muur in het model plus het getekende overstek; omdat de schachten in het model breder zijn dan
  getekend, is de voet 0,1-0,25 m breder.

**Toets**
- Aanzichten op schaal (59 en 80,8 px/m) naast 3205 (traptoren, zuid, noord), 3206 (traptoren) en 3207
  (noord), uitgelijnd op de dakvoet. Render GN8177 op 2400 px naast de foto.

- Leitextuur van de spitsen, op verzoek van Tim. Het materiaal `lei` legt de leien met u = x + y; op vlakken
  die schuin op die richting staan, wordt een lei oneindig breed. Op de spitsen gaf dat brede horizontale
  banden, en de herstellappen werden grote lichte vlekken. Nieuw materiaal `lei_spits` in `materialen.py`:
  leien van 0,20 bij 0,11 m, per dakvlak gelegd (uit de eigen normaal), rijen rondom doorlopend, met een
  schaduwrand onder elke rij. Donkerder en matter (ruwheid 0,62-0,84). Ook op de spitsjes van de dakkapelletjes.
  Vanaf het standpunt van GN8177 is de spits nu donker en egaal, zoals op de foto. `lei` op de andere daken
  is ongewijzigd.
- Na opmerking van Tim ("nog iets te perfect") gekeken hoe anderen dit doen: dakgeneratoren voor Blender (Roof
  Builder, [Gn] Procedural Roof Generator), Substance (Tile Sampler, Tile Generator) en anti-herhalingstechnieken
  (stochastische tegels, grote variatie in toon en ruwheid). De gemene deler: een eigen nummer per tegel, daaruit
  willekeurige breedte, verschuiving, kanteling, dikte, toon en ruwheid; onregelmatige, afgebroken randen bij een
  deel van de tegels; vuil en schaduw die de hoogte volgen; grote zachte vlekken. Echte natuurleien hebben
  bovendien een gespleten oppervlak, wisselende dikte en gemengde breedtes. `lei_spits` bouwt nu een eigen
  rooster in plaats van het bakstenenpatroon, met per lei een eigen nummer (white noise op rij en kolom). Daarmee:
  gemengde breedte, rafelige onderrand, af en toe een afgebroken hoek, eigen dikte, kanteling, toon en glans,
  gespleten oppervlak en een flauwe golving van het vlak. Geen extra geometrie, dus het webmodel blijft gelijk.
- Na opmerking van Tim (de strakke verticale polygoonlijnen geven een te gerenderd gevoel): de vlakken van een
  spits delen geen hoekpunten (`render.maak_objecten`), dus gladde arcering in Blender helpt niet. Elke spits
  krijgt daarom een eigen leimateriaal met de as en een tabel van het profiel (Float Curve: straal en helling
  naar de hoogte), en de shader rekent de gladde normaal zelf uit. Bij zuid en noord glad rondom; de leien liggen
  rond de as met per rij een heel aantal (naar boven minder), de naad van het patroon aan een kant die je niet
  ziet. Bij de traptoren alleen glad in de hoogte; op de graten een smalle rug van graatleien. Een eerste proef
  met loden graatstroken was te licht en te breed, als witte biezen. Driehoeken traptoren 2.138 (graten +384).
- De ingezwenkte voet is slanker dan de oude kegel. Daardoor kwamen bij de zuid- en noordtoren de bovenste
  spleetramen van de schacht door de spits heen (ze liepen tot 0,5 m boven de dakvoet). Die lopen nu tot onder
  de gootlijst; wat eronder zichtbaar was, blijft gelijk.

- Op verzoek van Tim dezelfde leien op de rest van het dak, met dezelfde imperfecties. `lei` en `luifeldak`
  komen nu uit `leispits`; het oude materiaal met het bakstenenpatroon is weg. Rijen langs de helling (de
  hoogte gedeeld door de sinus van de helling), zodat een lei op een dak van 60 graden niet uitrekt; de
  luifel houdt zijn 23 rijen. De herstellappen van GN8177 en GN8178 (WA5) blijven, maar zijn nu wolken
  van hele, lichtere leien in plaats van vage vlekken. Met de kleur van de spits werd het dak te donker
  (dak/muur 0,68 tegen 0,86 op GN8177); de leien van het dak zijn daarom lichter, na de echte leien en
  de mattere glans 1,45 keer (dak/muur nu 0,75-0,81). Op de foto is het dak nog vlekkeriger dan in het model. De tekening
  geeft geen leimaat: de arcering op 3205 loopt van 4 px bij de nok naar 13 px bij de goot, schaduwarcering
  en geen rijen. Daarom dezelfde maat als de spits (C).
- Na opmerking van Tim ("lage kwaliteit, niet scherp, alsof het 2D-texturen zijn") echte leien als
  geometrie, alleen in de renderscène (`bouwlib/leien.py`). Op zijn verzoek op een manier die goed presteert:
  instanties met Geometry Nodes, zoals bij verstrooiing in film en games. Zestien leivormen staan één keer in
  het geheugen; per lei alleen een instantie met eigen breedte, dikte, kanteling en draaiing, en drie
  willekeurige getallen voor de shader (`lei3d`). Alleen afgesneden leien langs graten en randen en de
  graatleien zijn eigen geometrie. Dubbele dekking: een lei is 2,7 rijen lang en rust op de rij eronder; de
  onderrand ligt hoog genoeg om niet door de rij erboven te steken (controle `_stapel`). Niet in de GLB en
  niet gebakken: het webmodel houdt de procedurele leien.
- Daarna, na opmerking van Tim ("te reflectief en bolvormig, op de torens te druk"): minder glans (spiegeling
  0,18, ruwheid 0,68-0,94), vlakker (kanteling ca. 3 graden in plaats van 4,5, dunnere leien, kleinere
  draaiing), lagere en smallere graatleien, op de torens de helft minder verschil in toon en glans tussen de
  leien, en op ronde spitsen naar boven smallere leien (0,08-0,20 m). Kleine vlakken (dakkapellen,
  spitsjes) krijgen leien van 0,13 bij 0,07 m.
- Het "bolvormige" kwam vooral door een fout: meshes die uit Python worden gemaakt zijn in Blender 5 glad
  gearceerd, zodat de normaal van het bovenvlak van elke lei werd gemiddeld met de dunne zijkanten (een
  kussen). Nu vlak gearceerd. Daarnaast had 60% van de leivormen een afgebroken hoek, wat als visschubben
  las; nu twee van de zestien vormen en bij afgesneden leien een op de acht, zoals in `leispits`.
- Close-ups rekenden eerst op de processor (3,5 min): het hulpscript zette Metal niet aan. Op de GPU ca. 1 min.

**Rekentijd:** bouwen 1 s, met echte leien 3-4 s; aanzichten enkele seconden; werkrender GN8177 960 px 12 s;
2400 px 66 s.
**Driehoeken per spits:** 1.754 / 2.006 / 2.016 (budget 4.000); de echte leien tellen niet mee (niet in de GLB).
**Bijsturing dakkapelletjes:** projectie en een render van GN8177 op 2400 px, 68 s.

## Ronde 20 · Rechte deklijsten van de topgevels, F5 (#54) · GPT-6, Codex, 21-12-2026

De nulmeting op 59 px/m liet boven de pleingevel drie treden per kant van de
perrongevel zien. De zeven fronten van A2.3, A5.2, A6.2, A7.1 en A8.1 volgen
nu 959-3205 en 3206. De bijgebouwen houden hun eigen instelling voor treden.
De zes kleine fronten kregen verticale wangen, een dak tot de knik of nok,
rondboognissen en een smalle deur met hek. Aan het perron zijn ook de twee
paren pinakels, het boogfries en de rozet aangebracht.

- A voor de rechte lijsten en de indeling met nissen. B voor de maten vanaf
  het lokale maaiveld op 3205 en het perron op 3206 (59 px/m, circa 0,3 m
  afleesfout, perron op +0,70 m). De pinakel boven de post blijft inclusief
  makelaar 13,7 m volgens GN8177 en F33007 in ronde 14. Het ontwerp geeft
  circa 14,3 m. De oorzaak van het verschil is onbekend.
- C voor de interpretatie als balkondeur, de profilering en het vereenvoudigde
  beslag. Geen reeks hogels op de lijsten. GN8177 en GN8178 tonen lichte
  banden die ook over het terugliggende metselwerk lopen.
- Eerste proef op 25 en 59 px/m naast 3205 en 3206, daarna GN8177 op 960 px.
  De treden zijn weg. De schuinte op de hoekgebouwen liep te ver door.
  Op 3207 loopt de nok tot vlak achter het front. Het vierkante voetblok
  boven de schuinte en de deksteen zijn nu afzonderlijk gemeten. Ook de lage
  pinakels aan het perron vrijgezet van de lijst.
  Blender 5.3.1, Apple M1, Cycles op Metal. Bouw 1,0 s, interieur 8,4 s,
  GN8177 22,3 s. Werktijd tot de eerste bijsturing circa tien minuten.

### Hertoets

De onderste deklijst op 3206 begint direct aan de binnenkant van de
hoekpinakel. De tweede proef liet zien dat de lijst nog achter de pinakel
doorliep. De aanzet ligt nu 4,85 m uit de as, op 14,9 m. Achter die lijst
is de aansluiting op het bredere dwarsdak met leien ingevuld (C).
De losse uitsnede van de perrongevel laat ook het kleine buitenste boogje
naast de vier klimmende bogen zien.

- Op 25 px/m zijn de schuine lijnen aan beide kanten van het hoofdgebouw
  recht. In het volledige achteraanzicht blijft de top van de pleingevel
  boven de perrongevel zichtbaar. De aparte uitsnede op 59 px/m toont alleen
  het achterste front. Vergelijkingen met 3205, 3206, GN8177 en de nulmeting
  staan lokaal in `referenties/_werk/f5-54/`.
- GN8177, vaste camera op 1920 px. De makelaar van de post staat circa
  9 px links en 2 px boven het ijkpunt (circa 0,38 m in het beeldvlak).
  Het achterste torentje van het noordelijke hoekgebouw staat circa
  39 px links en 15 px onder de vermoedelijke top op de foto, samen circa
  2,2 m in het beeldvlak. De oorzaak is onzeker. De as en het gevelvlak
  zijn gehandhaafd op grond van het kapplan 3204 en de eindgevels 3207.
- Webgeometrie op detail 2, vóór het bakken, geteld als hoekpunten per
  vlak min twee. Links 2.391 en rechts 2.448 driehoeken, bij de hoekgebouwen
  hoogstens 2.533 per front, midden aan het perron 4.933. De telling van
  de kleine fronten omvat ook de aangrenzende dakvlakken. Grens per front
  8.000. Op detail 0, 1 en 2 zijn de geometrie van de pleingevel A2.2
  en die van de drie bijgebouwen vergeleken met 3492f10 en gelijk gebleven.
- Laatste bouw 1,0 s, interieur 8,5 s, acht aanzichten in circa 4 s.
  Controlebeeld op 1920 px en 32 samples in 84,4 s op Metal. De hogere
  resolutie maakt de pinakels beter meetbaar. Totale werktijd circa
  negentien minuten. Beoordeling door de gebruiker staat open.

## D Bijgebouwen, #61 (Claude Code, vanaf 22-12-2026)

### #62 · Code van de bijgebouwen opgesplitst (Claude Code, 22-12-2026)

De bijgebouwen stonden als twee algemene functies in `bouwlib/station.py`. Ze staan nu in de map `bouwlib/bijgebouwen/`, elk in een
eigen bestand: douanegebouw, bestelgoederengebouw, ketelhuis en schoorsteen. `volume.py` bevat het eenvoudige volume dat ze
voorlopig alle drie gebruiken. Er is geen maat en geen vorm veranderd.

**Toets.** Van elk bouwdeel is op detail 0, 1 en 2 een vingerafdruk van alle hoekpunten, vlakken en materialen gemaakt, voor en na:
alle gelijk. De render vanaf GN8177 verschilt nergens meer dan 1 van de 255 grijswaarden (ruis van de renderer).

### #63 · D1 Douanegebouw (Claude Code, 22-12-2026)

Het douanegebouw bestond uit drie dozen met een standaardtrapgevel. Het is nu gevel voor gevel opgebouwd naar HUA 959-3214 (blad 20,
1:100): visitatiezaal, pakketpost, aanbouw, zuidelijke strook en noordkop. Alle maten staan in `gebouw.toml`.

**Werkwijze.** Per gevel zijn de zichtbare lijnen van het model over de scan gelegd (59,06 px/m) en bijgesteld tot ze op de getekende
lijnen liggen. Dat is twaalf ronden gedaan, ook voor kleine onderdelen: aanzetstenen, krullen op de deklijsten, ankers, tralies, de kam, de
pinakels, de fontein en de pomp. De afwijking is nu doorgaans hoogstens 0,05 m, ongeveer de tekenfout van het blad. Daarna is een
camera gepast op de daken van HUA 809779 (1935, restfout ca. 2 px) en is de render over de luchtfoto gelegd.

**Lengte.** Het blad is in de lengte 1,8% te kort. De lage kap (C1.4) steunt op vier plekken op deze gevel. Die staan volgens de maatcijfers op
959-3216 10,00 m uit elkaar, op het blad 9,81 tot 9,87 m. De maten in `gebouw.toml` blijven die van het blad; `gevelwerk.rek()` zet ze om. De
steunpunten en de noordgevel vallen daarna binnen 0,05 m. De zuidgevel komt op X −95,54; 3,70 + 5,655 m vanaf de kolom op −105 geeft −95,65.
De hoogten kloppen wel met doorsnede EE.

**Aansluiting op de lage kap.** De stenen wandconsoles en de tandlijst horen bij dit gebouw, de ijzeren liggers en de goot bij de kap (C1.4).
Lijst en consoles volgen nu het profiel van doorsnede EE (959-3221). De bovenste lijnen op 959-3214 zijn de goot van de kap; die waren eerst als
steen gebouwd.

**Vorm.** De kam op de nok is een patroon van een hoge en een lage bloem dat zich elke 0,59 m herhaalt (idee van de gebruiker).
Ook het fries is één uitgewerkt boogje dat zich herhaalt. Op 11x vergroting blijken die boogjes spits te zijn, niet rond.

**Aangepast aan de foto van 1935, tegen het bestek van 1894 in:**

| Wat | Bestek (959-3214) | Model | Bron |
|---|---|---|---|
| Schoorsteen van de aanbouw, hoogte | 13,80 m | 11,35 m, met lichte kap | 809779 |
| Schoorsteen van de aanbouw, plaats | X −71,37 (voorgevel), −70,95 (plattegrond) | X −70,98 | 809779 |
| Kam en makelaars op de aanbouw | getekend | weggelaten | 809779, F93152 |
| Dakkapellen aan het perron | drie | twee | kapplan 959-3204, 809779 |
| Dak van de strook, hoek aan het perron | onduidelijk | tweede dakvlak met schuine zinken kilgoot | 809779 |
| Noordkop, vierde veld | venster met drie lichten | dubbele deur onder een boog | GN166 (1944) |

**Toets met een foto van dichtbij.** RAN GN166 (25-2-1944) kwam boven bij het werk aan de perronkap (#28) en toont de noordkop van voren. De
gevel is op de foto rechtgezet met veertien punten uit het bestek; die passen op 0,034 m. De nissen, vensters, bogen, banden en de kroon van het
model vallen daarna op de foto, op het vierde veld na. Dat is aangepast. Wanneer het venster daar een deur werd, is onbekend.

**Verbeterd ten opzichte van het dossier.** De noordkop is geen glasgevel: in de segmentboog zitten zeventien gemetselde nissen, waarvan drie met
glas. De boogopening in de kop van de strook is een blinde nis. Bij de naad in het blad ontbreekt geen strook.

**Tweede meting van de noordkop (23-12-2026).** De vier velden lagen symmetrisch om het hart van de gevel. Een helderheidsprofiel van de
staande lijnen laat zien dat ze op het blad 0,05 tot 0,08 m naar het perron staan: de hoekpenant aan het plein is 0,64 m breed, die aan het
perron 0,49 m. De segmentboog en de nissen staan 0,045 m opzij; de trapgevel staat wel in het midden. Op GN166 staat het topvenster ook links
van het hart van de nissen (0,05 m, op het blad 0,06 m). Het model volgt nu het blad. De pomp is opnieuw getekend op 12x vergroting: rugplaat met
ronde bekroning, kraan, ronde bak en gedraaide voet. In de muurdikte van de open doorgang ontbrak de vloer; die ligt er nu.

**Dubbele vlakken.** Waar lisenen en plinten van twee gevels op een hoek samenkomen, lagen vlakken op elkaar. In de render werden dat
zwarte vlekken. `ontdubbel.py` ruimt ze op (11,4 m² teruggebracht tot 0,2 m², alleen nog in klein ijzerwerk).

**Toets.** Volledige bouw zonder fouten. Detail 0: 1.065 driehoeken, detail 1: 26.053, detail 2: 84.442, webmodel: 39.022 (budget
40.000). GN8177 verandert niet, het gebouw valt daar buiten beeld.

**Open.** Perrongevel op Y 28,64 (doorsnede EE) of 28,9 (situatie); de luchtfoto beslist het niet. Goten en pinakelkappen zijn op de foto's
donkerder door verwering; het materiaal is gedeeld met het hoofdgebouw en niet aangepast. Een staander met schoor op de zuidgevel en twee
losse lijntjes op het blad zijn niet gebouwd, omdat onbekend is wat ze voorstellen.

### #64 · D2 Bestelgoederengebouw (Claude Code, 22-12-2026)

Het bestelgoederengebouw bestond uit twee dozen met standaardtrapgevels, 1,7 tot 2,4 m te ver naar het plein. Het is nu gevel voor gevel
opgebouwd naar HUA 959-3213 (blad 19, 1:100): zaal, uitbouw met de woning van de machinist, laadplankier met luifel, zuidkop en noordkop.

**Werkwijze.** Als bij D1: de lijnen van het model over de scan, per gevel, tot ze op de getekende lijnen liggen. Gevels, doorsnede en omtrek
liggen nu doorgaans binnen 0,05 m. De bouwstenen (vensters, fries, trapgevels, dakkapellen, kam) zijn gedeeld met het douanegebouw in
`gevelwerk.py` en `dakwerk.py`. Met een vingerafdruk van alle punten en vlakken is getoetst dat D1 daardoor niet verandert.

**Lengte.** Het blad is in de lengte 1,1% te kort, gemeten aan de vier steunpunten van de lage kap (10,00 m uit elkaar). De omzetting is die
van D1. Het gebouw loopt nu van X 54,54 tot 89,31. Op 959-3218 (1:200) meet ik 89,49.

**Aansluiting op de lage kap.** Tandlijst en wandconsoles volgen doorsnede EE (959-3221), op X 55, 65, 75 en 85. Boven de middelste laaddeur
staat het kapiteel op een blok in de boog, zoals op het blad.

**Aangepast aan de foto's van 1930-1940, tegen het bestek van 1894 in:**

| Wat | Bestek (959-3213) | Model | Bron |
|---|---|---|---|
| Schoorstenen op de nok van de zaal | twee | geen | 809779, 161887 |
| Luifel aan het plein | schuin dak, van 3,93 naar 3,05 m | vrijwel vlak dak, voorrand op 3,92 m | 809779, 161887 |
| Kam en makelaar op de uitbouw | getekend | weggelaten | 809779, 161887 |
| Dakraam in het westelijke dakvlak van de uitbouw | niet getekend | toegevoegd | 809779 |
| Stoep voor de portaaldeur van de uitbouw | drie treden | houten vlonder langs de gevel | 809779 |
| Lichte plaat op de zuidgevel van de uitbouw | niet getekend | toegevoegd, zonder tekst | 809779 |
| Regenpijp naast het risaliet | niet getekend | toegevoegd | 809779, 161887 |

**Verbeterd ten opzichte van het dossier.** De zuidkop is geen glasgevel, maar een segmentboog met zeventien gemetselde nissen, waarvan drie
met glas. RAN F45949 (1895) en F65728 (1894) tonen hem onder de kap; het dossier kende geen foto. Rechtgezet vallen vensters, bogen, nissen en
deuren van het model erop, binnen 0,05 (F65728) en 0,1 m (F45949). F45949 toont ook de pomp, op de getekende plek en hoogte. Hij is, net als
bij D1, opnieuw getekend op 12x vergroting. Blad 959-3212 (fundering) is bekeken.

**Materiaal.** `vloerhout` (ongeverfd, vergrijsd) is nieuw, voor het laadplankier en de vlonder: op 809779 zijn die even grijs als de straat (C).

**Toets.** Volledige bouw zonder fouten. Detail 0: 873 driehoeken, detail 1: 27.246, detail 2: 80.966, webmodel: 39.827 (budget 40.000).
GN8177 verandert niet, het gebouw valt daar buiten beeld.

**Open.** De hoogte van het perron (beslispunt 0.1.4): het model houdt 0,70 aan. Doorsnede EE geeft langs de bijgebouwen +1,15, dat is 0,60 in
het model en 0,10 m lager dan bij het hoofdgebouw (+1,25); op de perrongevel is de perronlijn op ca. 0,45-0,50 getekend. De zuidwesthoek ligt op
959-3213 op Y 15,62 (zuidgevel) of 15,69 (noordgevel), het model houdt 15,71 aan, gelijk met D1. Of
de topgevel van de uitbouw in het peiljaar nog al zijn pinakels had, is op de luchtfoto's niet te zien. De tuinmuur aan de noordkant hoort bij
het ketelgebouw (D3). De ruimten binnen en de fundering zijn niet gebouwd.

### #65 · D3 Machine- en ketelgebouw (Claude Code, 23-12-2026)

Het ketelhuis was een dwarse doos: half zo diep als getekend, met de nok in de verkeerde richting. Het is nu opgebouwd naar HUA 959-3215
(1:100): het gebouw met dakruiter (D3.1), het kolenpark (D3.3) en de aanbouw met de doorgang (D3.4). De schoorsteen volgt in #66.

**Welke toestand.** Rechtsonder op het blad staat "Bijgewerkt H.N. 11/9 '26". De inkt geeft dus 1926, het uitgegomde potlood 1892-1894. Het
model volgt de inkt: een smalle aanbouw, twee portalen in de zuidgevel vervangen door een dicht veld onder twee balken NP 45, een verplaatst
W.C.-huisje, een kolenopslagruimte en een put. Luchtfoto 809779 bevestigt de aanbouw met het kleine vierkante venster.

**Werkwijze.** Als bij D1 en D2: de lijnen van het model over de scan, per gevel en in negenentwintig uitsneden, tot ze op de getekende lijnen
liggen. Dat is doorgaans binnen 0,05 m. De plattegrond is getoetst met een snede op 0,9 en 2,4 m hoogte.

**IJking.** In de breedte meet het blad 58,9 tot 59,5 px/m, in de hoogte 60,6 px/m; dat blijkt uit de ronde vensters. De plaats komt van de
wandconsoles op X 95 en 105 (959-3218), de hoogte van de lijst onder de lage kap (959-3221 EE). De vier gevels liggen op het blad niet even
hoog: van de voorgevel gaat 0,07 m af, van de zijgevels 0,12 m. Daarna kloppen perron, plint, goot, trapvelden en nok onderling binnen
0,03 m. De plattegrond is ten noorden van het gebouw 3 tot 5% te kort; daar gaan het maatcijfer 2,00 en de perrongevel voor.

**Kleine onderdelen.** De windveren eindigen in een uitgezaagde voluut, nagetekend op 10x vergroting en als één patroon gebruikt voor alle
hoeken, de aanbouw, de dakruiter en het W.C.-huisje. Bij de laatste controle, op 16x vergroting, zat de voluut van de dakruiter nog 0,09 m te
ver naar buiten en 0,06 m te hoog; die is verplaatst. Achter de voluten zat een open kier onder de leien, daar zit nu een plankje. De leien lopen langs de windveren over 0,20 m op, zoals in de zijaanzichten te zien is.
Klossen onder de gooteinden, gekruiste roosters in de plint en de planken van de schutting volgen het blad.

**Aangepast aan de foto's van 1930-1940.** De tekening zegt niets over kleur. Op 809779 en 161887 zijn de windveren niet wit: grijswaarde 96 tot
138 in het vlak van de voorgevel, tegen 93 voor de baksteen en 198 voor de natuursteen. Daarvoor is er een nieuw materiaal `windveer`. De lange
kanten van de dakruiter zijn zo donker als de leien; de lamellen zijn daarom van donker hout (tint C). Op het noordelijke dakvlak staat op beide
foto's een schoorsteen die op geen gevel is getekend. Hij hoort bij het rookkanaal van de smederij op de plattegrond; daar staat hij nu, met de
hoogte van de foto's (10,2 m). Op de foto's lijkt hij 0,3 tot 0,6 m noordelijker, dat valt binnen de onnauwkeurigheid van de cameraberekening.

**Zon.** Uit de schaduwen van twee lantaarns op 809779 volgt de zon: schaduw 28 graden met de voorgevel, zonshoogte 42 graden. Met die zon
geeft het model dezelfde donkere band onder de windveren als de foto. Het overstek van de dakrand klopt daarmee.

**Grens met C6.2.** De lage muur met spijlenhek langs het talud en de poort bij X 98,5 staan op 959-3218 en 959-3222 en horen bij C6.2. Dit
onderdeel bouwt alleen wat op 959-3215 staat: tot en met de perronmuur van het kolenpark (X 112,11).

**Toets.** Volledige bouw zonder fouten. Detail 0: 242 driehoeken, detail 1: 6.437, detail 2: 15.259, webmodel: 6.839 (budget 15.000), met de
oude schoorsteen erbij. Het douanegebouw is punt voor punt gelijk aan dat van #63.

**Naden met de perronkap (C).** Een proefbouw met de tak van C1.5 past: de ijzeren ligger komt op X 95 en 105 precies boven de console uit. De
consoles zijn daarbij opnieuw gemeten: gemiddeld 0,22 m breed op zes plekken (959-3213 en 959-3215), eerst 0,20 m; bij #63 en #64 is dat ook
aangepast. De perronkap heeft zelf nog stenen consoles in haar lijst `steen_x_m`; die moet leeg zodra #64 en #65 zijn samengevoegd.

**Open.** Op beide luchtfoto's staat ten noorden van het kolenpark (X ca. 117 tot 133, Y ca. 24,5 tot 29) een langwerpig gebouw van 3,5 tot 4 m
hoog dat op geen blad en in geen issue voorkomt; niet gebouwd. Tussen X 106,42 en 109,22 is de perronmuur open tot de sokkel van de schoorsteen
er staat (#66). De hoogten van het venster bij "Raam", de kolenopslagruimte, de put en de afsluiting van de doorgang zijn aannames (C).

### Fabrieksschoorsteen, #66 (23-12-2026)

De schoorsteen staat nu op zijn plek (107,85; 27,28), met de vorm van het aanzicht 1:50 op 959-3215 en de staat van de jaren dertig. Het oude
model was een kale ronde schacht van 28 m, 2,3 m te dicht bij het plein.

**De tekening.** Vierkante sokkel met een getrapte kap en vier hoekpinakels, een achtkante schacht tot en met de siersband (32 puntstenen, acht
bolpinakels), daarboven een ronde schacht en een kroon op zestien consoles. De vraag "rond of achtkant" is dus: allebei. De bliksemafleider is met
zijn moffen, beugels en knikken gevolgd. Elk herhaald onderdeel is één element dat rond wordt gezet.

**Aangepast aan de foto's van rond 1935.** De schoorsteen is gemeten op 809779 en 161887 en vergeleken met F93148:

- **Iets hoger.** De eerste meting gaf +1,4 m, op 809779 en op F67796. Bij de controle klopte 161887 daar niet mee: daar zat de top bijna op de
  getekende hoogte. KLM 15840 en 15841 zijn opeenvolgende opnamen, dus verbouwd kan hij daartussen niet zijn. De oorzaak was de camera: die was
  alleen op de bijgebouwen gepast en zat bij de kap erachter 7 tot 9 px mis. Les: een camera heeft ook vaste punten achter het gemeten voorwerp nodig. Met de middenperronkap erbij en beide foto's in één berekening komt
  de top op 31,2 tot 31,4 m. Gekozen: 0,75 m hoger dan getekend (B, ± 0,3 m).
- **F67796 is hetzelfde negatief als 809779** en telt dus niet als tweede meting. Het dateert 809779 wel op 1935.
- **Geen siersband meer.** Op 809779 en F93148 steekt daar niets buiten de schacht uit. Er is een smalle rand over.
- **IJzeren banden.** Donkere ringen, scherp te zien op 809779 vanaf 15,4 m (B); lager zwakker (C).
- **Roet** op de kroon en de bovenste 0,7 m van de schacht: nieuw effen materiaal `beroet`, zonder textuur voor de webversie.

De maten van de tekening blijven in `gebouw.toml` staan. `toestand = "1894"` geeft het getekende ontwerp, `toestand = "peiljaar"` de staat van de foto's.

**Toets.** Toestand 1894 ligt binnen de lijndikte over het aanzicht 1:50 en over de perrongevel 1:100. Toestand peiljaar valt op 809779 bij
top, banden, rand en sokkel binnen 2 px (0,2 m) en op 161887 bij de top binnen 2 px (0,3 m). Volledige bouw zonder fouten: 435.608
driehoeken, geen samenvallende vlakken. De schoorsteen heeft 4.705 driehoeken in het webmodel (budget 6.000).

**Open.** GN8177 kan niet als toets dienen: de schoorsteen valt daar buiten het beeld. De schacht is boven 18,5 m op 809779 lichter dan
eronder; dat is niet gebouwd. Op vlakken die 45 graden gedraaid staan rekt het voegpatroon van `baksteen` uit tot strepen (`_gevelcoord`:
u = x + y). Dat is te zien op het achtkant en op een smalle strook van de ronde schacht, en geldt voor elke toren in het model. Het is hier niet
aangepast, omdat het materiaal van het hele station is.

**Bij het samenvoegen (review-agent, 23-12-2026).** De lichte versie van het douanegebouw, het bestelgoederengebouw en het ketelhuis werd wel gemaakt,
maar `bouw.py` zette haar niet in het webmodel. Dat is hersteld. Webproef van D en de tramhalte samen: 331.483 driehoeken op het scherm in plaats van
487.903; `main` had er 249.827. Per gebouw, zonder spiegelbeeld: douanegebouw 31.003, bestelgoederengebouw 32.276, ketelhuis met schoorsteen 10.101.

## E1 Stationsplein, #68 (Codex, GPT-6, 21-12-2026)

### Splitsing van de omgeving

De zeven onderdelen hebben nu elk een bestand in `bouwlib/omgeving/`.
`bouw_omgeving` houdt de bouwvolgorde aan. E3 en E6 hebben een lege
bouwfunctie voor het latere werk aan het noordeiland en de straten.

Voor en na de splitsing zijn de punten, vlakindeling en materiaaltoewijzing
van alle 14 objecten identiek (235.103 driehoeken). Het verschilbeeld van
de snede op z = 0,90 m met `scripts/aanzichten.py` is volledig zwart
(5605 × 1770 px, 29,5 px/m). Bij GN8177 op 960 × 650 px verschillen
1.362 pixels met hoogstens 2 op 255 per kleurkanaal tussen de twee
Cycles-renders. De oude ovaal en de onderbreking voor de bordessen zijn
nog zichtbaar. Volgende stap is de vloer opnieuw uitzetten op 959-3201.

Werktijd circa 4 minuten. Blender 5.3.1, bouwen 1,0 en 0,9 s, Cycles op
Metal 37 en 21 s, beide sneden samen circa 4 s.

### Eerste inpassing en bijsturing

Op 959-3201 de scan 0,93° rechtgezet en de buitenlijn op 29,5 px/m
gevolgd. De gebogen banden lopen door tot de bijgebouwen (B). De dubbele
lijn is ongeveer 22 cm breed. De strook voor het douanegebouw en de
zuidvleugel kreeg klinkers, de rest van de rijbaan keien. De opschriften
op het blad zijn duidelijk (A), de begrenzing en kleur in het peiljaar
zijn geschat (C). De bestrating is procedureel.

In plaats van de ovaal nu een voorplein dat aan de drie bordessen aansluit.
WE1 op GN8177 geeft de doorslag voor de doorlopende tegels in het midden.
Op F67796 en KLM 809779 lijkt er wel een donkere strook langs de hele gevel
te lopen. De rijbanen blijven langs de vleugels open (WE2). De oude band
rond de bordessen ligt als vlakke strook in de tegels (C).

De band op GN8177 knikt. Bij 26 metingen langs de voet week de proef
gemiddeld 1,4 px af en maximaal 3,8 px op 3972 px breedte. Na vergelijking
de schuine zijde bijgesteld en de opstaande kant donkerder gemaakt.
De bocht bij het douanegebouw lag in de overlay te ver naar rechts en is
0,25 m naar het zuiden verlegd. De peilen in AP zijn niet overgenomen.
Straatpeil is z = 0 en de opstap van 9 cm volgt uit de foto (C).

Blender 5.3.1, eerste inpassing 1,3 s bouwen, GN8177 op 960 px 17 s met
Cycles op Metal, snede circa 2 s. Volgende stap is de bijstelling toetsen
met de luchtfoto, GN8177 en een proef van de webuitvoer.

### Toets na de bijstelling

- Snede op z = 0,90 m naast HUA 959-3201, met de modelband op de tekening.
  De bochten liggen nu op de dubbele lijnen bij beide koppen. De tijdelijke
  instellingen, meetpunten en de lokale correctie staan in het [dossier E1](boom/E_omgeving/E1_stationsplein/README.md).
- Voor de luchtfoto van 1936 na de 7 m uit E lokaal (+10, +3) m gebruikt.
  De twee vermoedelijke objecten op het plein en het tramhuisje geven geen
  eenduidige verschuiving (C). Het RD-punt is ongewijzigd. De noordhoek
  past, de lichte driehoek bij de tram blijft onzeker.
- Op GN8177 volgt de voet van de band bij de tweede inpassing de foto
  gemiddeld tot op 0,9 px en maximaal 2,3 px. F33007 bevestigt de keien,
  maar de bussen ontnemen het zicht op de aansluiting bij de ingang.
  Het tramhuisje en de lichtmast staan nog buiten het nieuwe voorplein.
  Hun plaats hoort bij E4 en E5.
- Alleen het gaas van `plein` is veranderd ten opzichte van vóór de taak.
  Op detail 0, 1 en 2 blijft de route van gevel naar voorplein op één hoogte.
  De pasproef met interieur slaagt. Webproef van alleen het plein met de
  bestaande uitsnede en gebakken materialen op 1024 px. De GLB bevat 968
  driehoeken voor het plein en 8 voor de grond eromheen. De beelden,
  vergelijkingen en proefbestanden zijn lokaal gebleven.

Werktijd voor inpassing en toets samen circa 14 minuten. Bouwen 1,1 s,
interieur aanvullend 8,2 s. GN8177 en F33007 op 1920 px, 48 samples, elk
69 s op Metal. Snede 3 s, overzicht zonder stoffering 16 s, webproef 8 s.
Volgende stap is beoordeling van de aansluiting bij de ingang en de
schuine rand bij de tram.

### #68 · Bestrating na de review (Codex, GPT-6, 21-12-2026)

De klinkerstrook liep in de eerste versie van #93 los van de voorpleinband
af en was veel te rood. Het hele blad 959-3201 toont twee dwarslijnen bij
het toenmalige plantsoen. De inventaris noemt een nieuw bestek in 1900.
Op KLM 809779, RAN F58063 en GN8179 zijn de plattegrond en het tramtracé
inmiddels veranderd. Een proef met twee klinkervakken rond het diagonale
spoor volgde die rails, maar gaf een verschil in kleur en materiaal weer
waarvoor de foto's geen bewijs leveren. Na de review die indeling geschrapt.

De rijbaan is één vlak tot aan de band. De keien uit GN8177 en F33007
zijn langs de gevel een benadering (C). De oude knippunten in de stoep
zijn vervallen. Het [dossier E1](boom/E_omgeving/E1_stationsplein/README.md)
geeft de bronnen. Op de geprojecteerde foto valt de dwarsstoep bij de
zuidgevel te ver van het gebouw. In de volgende ronde die bocht inmeten.

Blender 5.3.1 met Metal. Eerste proef 0,9 s bouwen, GN8177 28 s en
zuidkant 54 s. Doorlopend wegdek 0,9 s bouwen, GN8177 34 s, zuidkant
32 s, overzicht 24 s. Sneden circa 2 s per stuk. Proef-GLB 950 driehoeken
voor het plein. Op alle drie detailniveaus is de rijbaan doorlopend.

### #68 · Dubbele bocht bij het zuidpaviljoen (Codex, GPT-6, 21-12-2026)

Op de aangewezen uitsnede van KLM 809779 loopt de band tussen twee auto's
vlak langs de zijgevel. RAN F58063 bevestigt de bocht van de andere kant.
Daarom de dwarsband 2,25 m naar het paviljoen verlegd, van X −63,85 op
959-3201 naar X −61,6 (C). De boogstralen en rechte stukken evenwijdig
aan de voorgevel zijn behouden. Op 15 punten langs de bocht daalde de
gemiddelde afwijking in de beeldrij van 13,4 naar 0,5 px. De camera en
de meetpunten staan in het [dossier E1](boom/E_omgeving/E1_stationsplein/README.md).

De snede laat de bedoelde afwijking van de tekening zien. De band op
GN8177 blijft op gemiddeld 0,9 px en maximaal 2,3 px van de foto. Alleen
het gaas van het plein is veranderd. De hoogte en het materiaal aan
beide kanten van de bocht kloppen op detail 0, 1 en 2. De pasproef met
interieur slaagt. Webproef met gebakken materialen op 1024 px, 950
driehoeken voor het plein en 8 voor de omringende grond.

Blender 5.3.1, bouw 1,0 s, interieur aanvullend 7,8 s. Cycles op Metal
voor GN8177 23 s, zuidkant 32 s, standpunt 809779 26 s en overzicht
28 s. Sneden circa 2 s per stuk, bakken 10 s. Voor de controle van de
vloer is de stoffering in de schuine aanzichten verborgen. Volgende stap
is beoordeling van de dubbele bocht en de doorlopende bestrating in #93.

### #68 · Rijbaan bij de trappen en los halte-eiland (Codex, GPT-6, 21-12-2026)

Op KLM 809779 en RAN F58063 lopen twee randen langs de ingang. GN8179
toont het donkere wegdek ertussen. Bij de eerdere lezing van GN8177 had
ik de diepte van het plein onderschat. De onderkant van de linkertrap
stak bovendien door de oude knik in de band. Nu volgt de stoep de drie
onderste treden en loopt de rijbaan tussen stoep en halte door. Het
wegdek houdt één materiaal. De dubbele bocht bij het paviljoen blijft.

Het wachthuis en klokhuis staan op de afgeronde kop langs het schuine
tramspoor. De foto van 1936 bevestigt de stand van het dak. De maat van
de wanden is ontleend aan de kaart van 1946 en vereenvoudigd (C).
De rails en draden volgen bij de halte de schuine lijnen op 809779.
De verder gelegen sporen uit ronde 11 zijn behouden. Het hele net en
de exacte wissels vallen onder E4.

Eerste bouw 0,9 s, GN8177 13 s, snede 1 s, entree 21 s en standpunt
809779 18 s met Blender 5.3.1 op Metal. De snede en de projectie op
809779 tonen de open doorgang. Na de toets het wachthuis met klokhuis
0,15 m naar het zuiden en 0,30 m naar de rails geschoven om de achterste
steunpaal van de band te halen. Op detail 0, 1 en 2 is 6,62 m rijbaan vrij.
De vaste gevelcamera van GN8177 geeft de halte nu te groot weer. Volgende
stap is een afzonderlijke ijking voor de voorgrond en toets van het webmodel.

### #68 · Noordbocht en hoek tegenover de tramhalte (Codex, GPT-6, 21-12-2026)

De blauwe lijn op 809779 liep bij het noordpaviljoen buiten de zichtbare
bocht. De zijband ligt nu op X +58,6 in plaats van +60,25. Gemeten vanaf
de gevel is dat circa 3,8 m (C). De gemiddelde afstand op negen punten
van de bocht daalde van 5,9 naar 0,9 px bij dezelfde overzichtscamera.
De kleine lichte hoek bij de bus ligt nu op dezelfde hoogte als het grote
eiland. De mast staat erop en beide tramsporen liggen vrij tussen de twee
banden. De punt achter de bus en de hoogte van de opstap blijven onzeker.

De camera van GN8177 voor de gevel is behouden. Die geeft de band op de
voorgrond 404 px te laag weer. De proef met een afzonderlijk standpunt
voor het plein past de band op gemiddeld 1,8 px, maar de gevel minder goed.
De vorm komt daarom uit de luchtfoto's. De ijkpunten en de lokale correctie
op de foto van 1936 staan in het [dossier E1](boom/E_omgeving/E1_stationsplein/README.md).

Op detail 0, 1 en 2 is de doorgang tussen de trappen en het eiland op
een raster van 10 cm getest. De treden en steunpalen staan vrij van de band.
De kortste gemeten afstand van een rail tot de band bij de halte is 0,89 m.
De eerste verdeling van de rijbaan rond de kleine hoek gaf één omgekeerde
driehoek. Na verlegging van de aansluiting naar de dichtstbijzijnde boog
zijn er ook na de webuitsnede geen omgekeerde of lege driehoeken meer.

Blender 5.3.1 met Metal. Eerste controle na verplaatsing wachthuis 0,9 s
bouwen en 14 tot 21 s per beeld. Na de noordbocht 0,9 s bouwen, snede
1 s, GN8177 12 s, proef met voorgrond 13 s, entree 20 s, tegenaanzicht
23 s en twee beelden vanuit KLM 18 en 31 s. Interieur 7,4 s met geslaagde
pasproef. Webproef van het plein op 1024 px in 11 s, 1607 driehoeken voor
het plein en 8 voor de omringende grond. Volgende stap is beoordeling van
beide hoeken en de rijbaan in #93.

### #71 · Tramsporen en bovenleiding (Claude Code, 22-12-2026)

De tramsporen liggen nu zoals in 1935. De vier oude sporen zijn vervangen: twee
rechte sporen uit ronde 11 die op geen foto uit 1935 of 1936 staan, en twee
geschatte sporen langs de halte. Nieuw zijn het dubbelspoor van de stadstram, dat
van de singel om de kop van het plein de Spoorstraat in draait, en het schuine
spoor met omloopspoor langs het tramhuisje.

De rails zijn om de 0,25 m gevolgd op 809779 en F58063 en daarna benaderd met
rechte stukken en bogen. De rest is 0,02 tot 0,12 m, hoogstens 0,30 m. De
spoorwijdte van 1,067 m past het best van alle maten tussen 0,95 en 1,435 m.
De twee foto's verschillen onderling meer: tot 1,3 m op het plein, 2,2 m in de
Spoorstraat en 1,5 m op de singel. Op het plein ligt het model ertussenin. In de
Spoorstraat besliste de luchtfoto van 1936, die daar met F58063 samenvalt.

Bijsturingen onderweg:
- Eerst stond er geen rijdraad boven het schuine spoor, omdat ik het voor een
  spoor van de Maas-Buurtspoorweg hield. De tekening van 1919 noemt het
  vermoedelijk "Gemeente tram", en op GN8177 hangen de twee draden er zichtbaar
  boven. Met de pleincamera uit E1 komen ze op 5,9 m uit. Dat was 6,38 m.
- De masten waren 10,03 m hoog. Gemeten is 7,1 tot 9,0 m. Van de vijf oude
  plaatsen klopte er één, die aan de overkant van de halte.
- De vakwerkmast had kruisen; de foto's tonen één zigzag per zijde, een dichte
  voet en een buis bovenin. De palen in de Spoorstraat zijn gladde buizen.
- De groef lag aan de buitenkant van de rail en ligt nu aan de binnenkant.

De keerlus van 1919 bestond in 1935 niet meer. F33007 uit 1930 toont nog een
ander sporenplan met kruisingen; het plein is dus tussen 1930 en 1935 veranderd.
Het model volgt 1935.

Aannames (C): de doorgetrokken stukken voorbij de foto's, de meeste spandraden,
de palen in de Spoorstraat en de breedte van railkop en groef. De wissels hebben
geen tongen of puntstuk. De twee halte-eilandjes langs het dubbelspoor ontbreken
nog; dat is bestrating en hoort bij E1 of E6.

Blender 5.3.1 met Metal. Bouwen 4,8 s, renders 30 tot 80 s per beeld. 5.852
driehoeken op detail 0, 1 en 2 (was 4.792, budget 15.000). Webproef geslaagd:
220.639 driehoeken in totaal, tegen 219.871 op `main`.

### #69 · Plantsoenen rond het Stationsplein (Claude Code, 22-12-2026)

De drie plantsoenen en de bomen gebouwd. De tekening van 1892 (HUA
959-3201) geeft hier een oudere toestand: het zuidplantsoen is later
verkleind voor het tramspoor en het middenplantsoen ligt in de jaren
dertig ruim 22 m verder van het station. De maten komen daarom van KLM
809779, F58063 en de luchtfoto van 1936.

Een camera die alleen op het gebouw was gepast, zat verderop op het plein
3 tot 11 m mis. De twee KLM-foto's en de luchtfoto zijn daarom samen
vereffend, met 17 punten op het gebouw en 14 op de grond. Daarna vallen
de drie bronnen op de grond binnen 0,7 m samen. De luchtfoto draait
daarbij 2,4° ten opzichte van de inleg uit E1. Camera's en controle staan
in het [dossier E2](boom/E_omgeving/E2_plantsoenen/README.md). GN5834 is niet gebruikt voor de
plaats en past achteraf op circa een halve meter.

Bijgestuurd na de vergelijkingen: het pad in het zuidplantsoen en de
oprit van het Oranje Hotel verlegd, de vijver kleiner gemaakt, de hoge
bomen achter in de hoteltuin van 13 naar 16 m gebracht en het groen
donkerder gemaakt. In het ovale perk ontbraken de planten door een
fout in de vorm; dat is hersteld.

De dertien bomen uit ronde 11 zijn vervallen: links ligt het
goederenemplacement en rechts deels het postgebouw. Er staan nu 28 bomen
op gemeten plekken. Hagen zijn er niet: op geen van de foto's is er een
te zien. Kleuren, soorten en de vijver zijn interpretatie (C).

Plantsoenen: 27.194 driehoeken op detail 2, budget 30.000. Webproef met
kleine texturen: 235.739 driehoeken op het scherm. Zonder deze taak zijn
dat er 219.871, dus de grens van 200.000 was al overschreden. De oude
tramsporen lopen nog door de heesters van het hotel; #71 legt ze op hun
plek. Blender 5.3.1 op Metal: bouw 4,9 s, beelden 32 tot 59 s, bakken
144 s. Volgende stap is beoordeling van de drie plantsoenen.

Nagekomen bij #74: de drie bomen op de oostelijke stoep van de Spoorstraat zijn 1,5 tot 2,0 m verplaatst, van de rijbaan af.
De eerste plek kwam uit de schaduw op de luchtfoto van 1936. Op F58063 zijn de stamvoeten zelf te zien en
die liggen achter de band die #74 daar heeft ingemeten.

### #69 · Boomsoorten, boommodellen en plaatsing (Claude Code, 22-12-2026)

Op verzoek van de gebruiker zijn de soorten nagegaan en staan er
boommodellen van derden in de renderscène. Geen bron noemt de soorten. Uit
de foto's: Italiaanse populier in het zuidplantsoen (vrij zeker), iep of
linde langs de singel, plataan of esdoorn in de Spoorstraat, plataan in de
bosstrook, linde en één robinia in de hoteltuin. Alles C, zie de tabel in
het [dossier E2](boom/E_omgeving/E2_plantsoenen/README.md).

De modellen zijn van vinish.dev (CC BY 4.0). Hun bladkaarten waren van
dichtbij als platen te zien. Ze zijn vervangen door losse bladeren op ware
grootte. 28 vormen voor 56 bomen, elk met een eigen stand, maat en tint. De
GLB en het webmodel houden de lichte bomen, omdat het webmodel al boven
de grens van 200.000 driehoeken zit.

De gebruiker zag een boom op de tramlijn. Er waren twee oorzaken. Deze
branch heeft nog de geschatte sporen van vóór #71. Daarnaast stonden bomen
echt verkeerd. Alle voeten zijn daarom opnieuw op vier foto's gelegd: de
westrij van de singel stond circa 3 m mis, de bosstrook had twee rijen in
plaats van één, de Spoorstraat west stond 0,3 tot 2,3 m te ver van het
spoor en de robinia stond op het gazon. De bomen in de Spoorstraat zijn
hoger geworden: 5,8 tot 8,0 m. Tegen de rails van #71 is de kleinste
afstand nu 2,1 m.

Bij de controle bleek ook de stoepband van #74 in de bocht naar de
Spoorstraat te krap; die is op die branch bijgesteld.

Bouw 9 s, waarvan bomen 4 s: 3,5 miljoen driehoeken. Webproef met kleine
texturen: 234.833 driehoeken op het scherm. Heesters en kegels zijn nog
eenvoudige vormen.

### #69 · Struiken, kegels, rozen en perken (Claude Code, 22-12-2026)

Op verzoek van de gebruiker zijn ook de struiken en kegels nagegaan en
vervangen door modellen, op dezelfde manier als de bomen. Geen bron noemt de
soorten. Uit de foto's: kegelvormige coniferen langs de singel, taxus in de
rij bij de poort (op GN5835 in de winter vol in blad), rododendron of
laurierkers en bladverliezende heesters in het zuidplantsoen, klimrozen langs
de paden van het hotel. Alles C, zie de tabel in het
[dossier E2](boom/E_omgeving/E2_plantsoenen/README.md).

De modellen zijn van vinish.dev (CC BY 4.0). Van elke struik is de omtrek op
809779 teruggerekend naar plaats, straal en hoogte. De kegels langs de singel
zijn slanker geworden: 1,2 m breed in plaats van 1,5. De perken hadden één
ronde struik per meter en hebben nu lage, losse planten zoals op GN5834. Ook
de perken in het tweede vak zijn nu beplant.

Bij het plaatsen bleek het hek rechts van de poort fout. Het liep eerst 3,7 m
langs het plein en dan pas naar achteren. Op GN5834 en GN5835 gaat het vanaf
de poortpaal recht naar achteren. De rooilijn van #74 volgt dat hek en is op
die branch mee aangepast.

De GLB en het webmodel houden de lichte beplanting. Bouw 9 s: 1,6 miljoen
driehoeken voor 67 vormen, 900 planten in beeld. Webproef: 235.299
driehoeken op het scherm.

### #69 · Gras met losse sprieten en maaibanen (Claude Code, 22-12-2026)

Op verzoek van de gebruiker is het gras uitgewerkt. Het was een vlak met
kleurvlekken en oogde als tapijt. In de renderscène staan nu losse sprieten,
ook langs de graskant en tot aan de rand van de perken. De GLB en het webmodel
houden het vlak.

GN5834 toont maaibanen in het eerste vak van het middenplantsoen. Ze zijn op
de foto gemeten: 0,50 m breed, evenwijdig aan de as. In het model liggen de
sprieten per baan de andere kant op, waardoor de strepen vanzelf ontstaan. In het
eerste ontwerp was het verschil tussen de banen te groot; dat is bijgesteld
op de foto. Hoogte, dichtheid en kleur zijn geschat (C).

De aarde in de perken heeft nu ook structuur. Voor het noordeiland (#70) zijn vier
plantsoorten toegevoegd; het gras daar krijgt dezelfde sprieten.

Bouw 13 s, waarvan gras 4 s: 40 stukken gras met samen 0,4 miljoen
driehoeken, bijna 34.000 keer geplaatst op 2.573 m². De GLB en het webmodel zijn
niet zwaarder geworden. Volgende stap is beoordeling van het gras.

### #70 · Noordeiland met gebouw (Claude Code, 22-12-2026)

Het eiland voor de noordvleugel gebouwd, met het lage paviljoen, het
hokje en de beplanting. De tekening van 1892 (HUA 959-3201) toont hier
nog een klein driehoekig plantsoen zonder gebouw. De maten komen daarom
van KLM 809779 en F58063, met dezelfde vereffening als bij #69. De band
en het gras vallen op de luchtfoto van 1936 op de zichtbare randen.

F67796 blijkt dezelfde opname als 809779, iets kleiner afgedrukt. Het is
dus geen tweede controle, maar 809779 is er wel mee gedateerd: 1935.
GN285 is niet gebruikt voor de plaats en diende als controle. Daarop
bleek de kopgevel 0,25 m te breed en stonden de vensters te hoog; dat is
bijgesteld. Van F33007 zijn alleen verhoudingen gebruikt, want die camera
klopt voor de gevel van het station en niet voor de voorgrond.

De functie blijft onbekend. Het wachtlokaal van de M.B.S. is het niet:
F97122 toont dat in het zuidplantsoen. Kleuren, de noordgevel, de kant
van het station en het hokje zijn interpretatie (C).

3.554 driehoeken op detail 2, budget 8.000. Webproef met kleine texturen:
222.781 driehoeken op het scherm, tegen 219.871 zonder deze taak. Samen
gebouwd met de branch van #69 geeft geen botsing. Blender 5.3.1 op Metal:
bouw 4,9 s, beelden 28 tot 91 s, bakken 97 s. Volgende stap is
beoordeling van het paviljoen en het eiland.

### #70 · Beplanting van het noordeiland (Claude Code, 22-12-2026)

Op verzoek van de gebruiker is de beplanting nagegaan en op dezelfde manier
vervangen als bij #69. Elke plant is teruggerekend uit 809779. De
negentien kleine kegels stonden te ver naar achteren en waren te breed. Er
staan nu 28 slanke coniferen in een boog, met een struik erbij die nog
ontbrak. De boom is 0,7 m verschoven en 6,3 m hoog. De grote conifeer bij de
kopgevel is boller. Het gras loopt niet meer onder de coniferen door: daar ligt
op de foto lichte grond.

Soorten staan in geen bron en zijn C, zie de tabel in het
[dossier E3](boom/E_omgeving/E3_noordeiland/README.md). Van de achterste
dertien coniferen is alleen de top te zien; hun hoogte is aangenomen.

De plantmodellen en de grassprieten komen uit #69. Zonder die branch bouwt
het eiland met eenvoudige vormen. 3.611
driehoeken op detail 2, budget 8.000. Een webproef met alle zes branches van
de omgeving samen telt 245.692 driehoeken op het scherm. Volgende stap is
beoordeling van de beplanting.

### #70 · E3.2 Rijwielbewaarplaats, herzien op 30 december 2026 door Codex GPT-6

De kranten van 1920 en 1921 plaatsen de stalling rechts op het plein. Op F86868 zijn delen
van de noordwand zichtbaar die op de KLM-beelden achter bomen verdwijnen. Zie het
[dossier](boom/E_omgeving/E3_noordeiland/E3.2_gebouw.md) voor de bronnen en de status van de vergunningen.
HOK en MBS staan los van deze bouw. De vleugels blijven op de gemeten voetafdruk.

- Eerste vergelijking op vier standpunten met de oude bouw. Noordwand opengewerkt,
  dubbel stel bovenlichten toegevoegd, geschilderde velden verdiept, boei met hoekaansluiting
  hoger, bevestigingen en pijpen aangebracht. Lichte vak in de kop versmald.
- Controle op dezelfde camera’s. De dakhoek op F86868 kwam van circa (713,376)
  naar (740,348), bij een aflezing van (737,343). GN285 wijst op een lagere lijst
  achter het schuine dak. Niet gebruiken om de noordhoek bij de latere werffoto terug te zetten.
- Open toegang, gemetselde penanten, uitneembare inrichting en opschrift.
  Tweede detailproef met doorlopende verstekken, ronde handvatten, beslag en zadelafwerking.
  Na de close-up zijn de spatbordstangen op de spatborden aangesloten, de wielprofielen
  doorgetrokken en de koplamp en trapas gesloten. Nameting en uitvoertest herhaald.
  Het lichte eiland heeft 5.705 driehoeken inclusief planten en HOK. E3.2 afzonderlijk 3.348 in
  de lichte vorm en 662.524 vóór het samenvoegen van punten in de detailversie.
- De eerste twee fotoreeksen in Cycles duurden ongeveer 15 s per reeks, de tien werkbeelden
  samen ongeveer 36 s op Apple M1. De negen detailbeelden vroegen circa 201 s.
  De eigen proef controleerde ook de hoogte van de deur,
  de vrije route, de tram en de verdeling voor de kijker. Verslag en lokale beelden blijven bij de
  NOORD-overdracht. Volgende stap is beoordeling bij de gezamenlijke integratie.

### #72 · Tramhuisje opnieuw ingemeten (Claude Code, 22-12-2026)

Het tramhuisje is opnieuw gemeten op 809779 en F58063 samen. Het midden ligt op
(−22,35; −20,91), schuin op de gevel en evenwijdig aan het schuine spoor. De vier
dakhoeken en de schoorsteenvoet vallen gemiddeld 1,9 px van hun plek, ongeveer
0,15 m (B).

Het huisje heeft vier gelijke zijden met een portaal, boogkap en klok, schuine
hoekwanden, vier hoekpalen en een schoorsteen met kroon en windvaan. Er is geen
bouwtekening. De vorm komt uit de foto's, de kaart van 1946 bevestigt de kruisvorm.

De kiosk uit E5 blijkt het portaal aan de spoorkant te zijn. Hij staat nog in het
model, vóór dat portaal, en vervalt in #73.

De camera van GN8177 voor de gevel past niet op de voorgrond. Een nieuwe camera
voor gevel en voorgrond samen zet de voet van de hoekpaal op 1 px en die van het
portaal op 12 en 13 px. Zonder het huisje in de passing is dat 53 tot 113 px
zijwaarts. GN8177 bevestigt de plaats dus onafhankelijk tot ongeveer 1 m.

Aangenomen (C): de kleuren, de klok aan de westzijde, de banken en de hoogte van
de stoep. De kroon staat op een foto uit 1941 en is voor 1935-1939 aangenomen,
omdat de luchtfoto's dezelfde hoogte geven.

Het huisje telt 1.314 driehoeken, was 1.322. Het webmodel telt 221.095, inclusief
de oude kiosk; `main` telt 219.871.

### E5.2 · De negen lantaarnpalen, vervolg op #73 (Codex, GPT-6, 30-12-2026)

De vier hoge en vijf slanke palen blijven op de standplaatsen van #73.
De lichte buis versmalt bij twee moffen. Elke arm heeft een doorlopende
boog, een schoor, een trekstang en een hangende fitting. GN8177 en GN8178
tonen de donkere bol, de stijlen eronder, het luik in de voet en de korte
kap met glas. GN5833 toont diepe klokken op het ronde eiland en F97122
dezelfde uitvoering in het zuidplantsoen. HUA 959-3201 geeft alleen de
vroegere plaats uit 1892. Zie [E5.2](boom/E_omgeving/E5_straatmeubilair/E5.2_lichtmast.md)
voor de uitsneden en de aannames over beslag, glas, kleur en noordeiland.

In de eerste proef hingen de armuiteinden enkele pixels te laag. Na correctie
naar 11,25 m op de grote mast blijft het glas op dezelfde hoogte dankzij een
langere pen. De drie eindpunten liggen bij de bestaande filmcamera 0,1 tot
4,8 pixels van GN8177. Het glas in de open klokken is naar boven gebracht om
de hoogte van het bestaande lichtpunt te behouden. De mastklem sluit aan op
de spandraad op 8,90 m.

De eerste vormproef (3c82d6a8) gaf een kleur- en glansverschil bij de
bovenste ringen. In de tweede ronde delen alle gelakte delen, ook de kap,
één groenzwarte lak met dezelfde korrel per meter. De bol is fijner
verdeeld en de kraag heeft een omgezette lip. De 1024 × 1024 px grote
tegel voor de kijker is gecontroleerd met de eigen bakker. De gemiddelde
ruwheid is 0,415. De oorspronkelijke zwart-witfoto's geven geen kleur.

De losse bouw met materialen duurde 1,56 s op de M1. De top op 1920 × 2160
en de kroon op 2400 × 2160 px vergden samen 63 s in Cycles op Metal.
De vormproef telt 178.940 driehoeken, waarvan 49.198 uniek, tegen 3.254 voorheen.
De lichte uitvoering heeft 17.276 driehoeken. De twee versies
houden de 17 armaturen en de drie kraanlampen samen in buiten_lamp_vc.
Bij de gezamenlijke bouw opnieuw de nachtverlichting en weerspiegelingen
beoordelen. Het oppervlak van het lichtgevende glas is gewijzigd.

#### E5.2 · Archiefvergelijking 1, voorplein (Codex, GPT-6, 30-12-2026)

De aangepaste voet van de mast op het voorplein past beter op GN8177 en
GN8178. Het verschil in breedte daalde van 12,0 tot 4,5 px en van 11,6
tot 0,9 px. De kraag ligt nu op 1,75 m, de banden op 1,98 en 2,33 m.
De top van de voet op GN8177 wijkt nog 1,7 px af. De andere acht voeten
zijn in deze ronde niet veranderd. Zie [E5.2](boom/E_omgeving/E5_straatmeubilair/E5.2_lichtmast.md).

#### E5.2 · Archiefvergelijking 2, Oranje Hotel en rond eiland (Codex, GPT-6, 30-12-2026)

Op GN5835 meet de glasrand ongeveer 85% van de kapbreedte. Bij de acht
korte lampen komt de nieuwe rand op 86%, de vorige onderste 30 mm op 71%.
De binnenbol, de open mond en de overdracht op de singel zijn interpretaties.
Op GN17105 en GN5833 ligt het luik rechts. Alleen de voet van het ronde
eiland draait 150° rechtsom. De hoogte van de greep is losgemaakt van het
bovenste scharnier. Zo komt op het voorplein ook in de volle versie de
greep op de plek uit de eerste meting. De lak en de standplaatsen zijn gelijk
gebleven. Zie [bronnen en onzekerheden](boom/E_omgeving/E5_straatmeubilair/E5.2_lichtmast.md).

De volle versie heeft 67.924 unieke driehoeken en 193.992 na plaatsing.
De lichte heeft er 19.644 na plaatsing. Op de M1 duurde de losse bouw
inclusief materialen 1,60 s. De vorm- en lichtproef vergde 9,19 s, de vijf
aanzichten 1,33 s, vier vergelijkingsbeelden samen 22,90 s, de kroon
28,71 s en de ijking op GN8177 17,82 s. Controleer bij de gezamenlijke bouw
het avondlicht en de weerspiegeling van de twintig lichtbronnen.

#### E5.2 · Archiefvergelijking 3, de top (Codex, GPT-6, 30-12-2026)

Op GN17101, GN5032 en GN5835 staan donkere platte stroken onder een
ronde top. De onderste band is vervallen. Bij de korte mast is de bovenste
armbevestiging 15 cm gezakt. Op GN8177 en GN8178 bestrijkt de bekroning
nu 62,5 en 67,3 px hoog langs de as, tegenover circa 63 en 66 px op de foto.
Vier stijlen rondom is een aanname. Zie [E5.2](boom/E_omgeving/E5_straatmeubilair/E5.2_lichtmast.md).
De bouw- en materiaalproef vergde 10,94 s, de zes aanzichten 4,50 s en beide
toprenders samen 24,20 s op de M1. Volgende stap is de vergelijking van
de armaturen bij één en drie armen.

#### E5.2 · Archiefvergelijking 4, armaturen en ophanging (Codex, GPT-6, 30-12-2026)

Op GN17101 en GN5032 meet de afstand van de arm tot de kaprand ongeveer
1,18 en 1,19 maal de breedte van de kap. Bij de slanke mast brengt een
9 cm langere pen die verhouding van 0,87 op 1,12. GN45168 laat een kortere
ophanging zien. De lichtpunten blijven op hun plaats. De korte kap heeft
een tweede schouder en een dunne zoom. De stijlen onder de bol hebben
afgeschuinde kanten. De lichte bus en de lus bij het voorplein blijven
aannames (C). Zie [E5.2](boom/E_omgeving/E5_straatmeubilair/E5.2_lichtmast.md).

Eén mast krijgt één tot drie armen. De beugel is per aansluitmaat gedeeld
en het armatuur per type. Het aantal verandert de spandraad, de kap en de
mastvoet niet. Eén en drie zijn op het plein en de singel te herkennen.
Twee tegenover elkaar is een vrije instelling (C). De negen masten houden
hun zeventien lampen. In beide detailstanden liggen de twintig bronnen
met de kraanlampen in dezelfde lichtgroep. Controleer bij de gezamenlijke
bouw het avondlicht en de weerspiegeling op natte bestrating.

De volle uitvoering telt 60.542 unieke driehoeken en 198.784 na plaatsing.
De lichte telt 20.116 na plaatsing. De volle bouw op de M1 duurde 1,72 s
in de vorm- en lichtproef van 10,13 s. De zes aanzichten waren binnen
1,07 s na de start van Blender geschreven. De twee kapbeelden en de
kroon vergden samen 47,81 s. Alle 24 standen van het losse Blender-object
en de bijbehorende GLB-uitvoer zijn gecontroleerd.

#### E5.2 · Archiefvergelijking 5, de mastvoet (Codex, GPT-6, 30-12-2026)

Mannesmann 160 (1931), nr. 716 C, toont een deur in de sokkel en een
opening in de mast. Union Metal R-419 toont een luik in een buismast
met een hanglamp. Geen leverancier is voor dit plein vastgesteld.
Op GN8177 en GN8178 is ook het midden van het beslag bovenaan licht.
Een bolle kap van 130 × 182 mm geeft in de tweede kijkrichting
19,3 × 26,7 px bij circa 19 × 27 px op de foto. De slanke mast heeft
een kortere kap naar GN5835. De opening onderaan en de diepte zijn
aannames (C). De uitstekende scharnieren en het vierkant vervallen.
Zie de [bronnen en meting](boom/E_omgeving/E5_straatmeubilair/E5.2_mastvoet.md).

Na de toets van de smalle lijst blijft 2 mm ruimte aan weerszijden van
het beslag. De volle bouw duurde 1,73 s op de M1 binnen een vorm- en
lichtproef van 10,17 s. Er zijn 61.324 unieke driehoeken en 200.290
na plaatsing, in de lichte versie 20.980. Zes aanzichten op schaal,
dezelfde voorpleincamera voor de oude en de nieuwe voet (41,93 s)
en een blik van onderen op het hotelbeslag (16,25 s) zijn getoetst.
Alle 24 standen kloppen in Blender en in de lokale GLB-uitvoer.
De integrale controle van schemerlicht en natte bestrating blijft open.

#### E5.2 · Lak, handgreep en hoekbouten (Codex, GPT-6, 30-12-2026)

De kap op het luik, de zeshoekige koppen en de ringen delen de lak van
de mastvoet. De twee maten van de kap blijven behouden. De boog heeft
48 segmenten en het profiel 40 ringen. Zes bouten per zware sokkel en
acht per slanke sokkel hebben een afgeschuinde kop en een dunne ring (C).
De afwerking blijft een keuze. Zie de [lakproef](boom/E_omgeving/E5_straatmeubilair/E5.2_lak.md).

De stationsuitvoer kiest voor de lantaarnlak 2048 px per meter, inclusief
de cachesleutel. De andere materialen houden hun bestaande instelling.
Op de M1 met Metal duurde het maken van de tegel en de uitvoerkanalen
69 s. De vorm- en lichtproef duurde 10,49 s, waarvan 1,83 s voor de
volle bouw. Er zijn 84.830 unieke en 243.396 geplaatste driehoeken.
De lichte uitvoering houdt 20.980 driehoeken. Zes aanzichten en vier
vergelijkingsbeelden zijn gemaakt. Die laatste vergden samen 81,84 s.
Alle 24 standen zijn in Blender en als GLB beproefd. Controleer bij de
gezamenlijke bouw de tegel, het avondlicht en de weerspiegelingen.

### #73 · Straatmeubilair opnieuw ingemeten (Claude Code, 22-12-2026)

De kiosk op het voorplein is vervallen: dat was het portaal van het tramhuisje (#72).
De lichtmast staat nu op (−10,1; −26,8) en is 13,0 m hoog, was 14,48 m.

Nieuw zijn drie lichtmasten met drie armen (rond eiland, zuidplantsoen, noordeiland),
vijf lantaarns met één arm (Oranje Hotel en singel), de telefooncel, het wachtlokaal
van de M.B.S. in het zuidplantsoen en de houten paal ernaast. Vlaggenmast, reclamezuil
en gedenkteken blijven weg.

De plaatsen komen uit 809779 en F58063. Die verschillen op het plein tot 1,3 m en bij het
ronde eiland 2,3 m; het midden is gebruikt. Op de luchtfoto van 1936, die niet is
meegemeten, liggen mast, cel en eilandmast binnen 0,6 m.

Op GN8177 ligt de voet van de lichtmast op 12 px en die van de telefooncel op 4 tot 5 px.
Mast en cel zijn meegenomen in de passing van die camera. Hoogten vallen er 5% te groot
uit en zijn geschaald naar 809779. De masttop zit in de render dus 0,7 m te laag.

Aangenomen (C): de kleuren, de verborgen wanden van het wachtlokaal, het toestel in de
cel, de lampvorm op twee masten en het tweede paar lantaarns langs de singel. Ruiten en
opschrift van de telefooncel zijn weggelaten.

Het straatmeubilair telt 4.232 driehoeken.

**Nagekomen op verzoek van de gebruiker: de paal met een bord in de bocht naar de Spoorstraat.** Bij #74 was hij eerst voor een
lantaarn aangezien. Van dichtbij is het een lage paal op een gietijzeren voet met kragen, met een bord van 0,63 m in een lijst. Hij
staat op (13,9; −67,7), het gemiddelde van GN5834, GN5835 en 809779, die tot 1,9 m verschillen. De hoogte is nagerekend met de
schaduw op 809779. Een eerste versie met een kast van 0,15 m diep was te fors naast GN5835; nu is het bord 0,06 m dik (C). De tekst
is niet te lezen en is weggelaten. Getest op detail 0, 1 en 2. Het straatmeubilair telt nu 4.540 driehoeken; alle taken van E samen
298.218, het webmodel 249.827.

**Waarvoor diende dat bord? (22-12-2026, vraag van de gebruiker.)** Waarschijnlijk een straatnaambord. Nijmeegse naamborden waren in
1939 donker met witte letters en een lichte rand (F17654, F5688, F18038), en dat patroon toont GN5834 ook. GN8180 laat twee gelijke
palen zien, op beide hoeken van de hoteltuin, waar geen gevel staat. Vergeleken met 128 foto's van elders in de stad vallen
tramhalte, ANWB-wegwijzer en verkeersbord af op de vorm. Niet bewezen: de naam is nergens te lezen en een zelfde paal is elders niet
gevonden. Alleen het dossier en de toelichting in `gebouw.toml` zijn aangepast, het model niet.

### E5.3 · Gispen-telefooncel bij #73 (Codex GPT-6, 30-12-2026)

De variant cel-03 vervangt het open raamwerk door zestien ruiten met geprofileerde
regels, een deur met gebogen greep, een afgeronde dakrand en de betonnen voet.
Zelfde middelpunt op het halte-eiland. De maat van de onderbouw en de inrichting
zijn ontleend aan [Rijksmuseum NG-2018-490](https://id.rijksmuseum.nl/200548181)
en de [reconstructie omstreeks 1936](https://bulletin.rijksmuseum.nl/article/download/9731/10513/16662#page=7).
Het woord en de verdeling volgen RAN GN8177 (2420, 1740, 300 × 337), GN8178 en
F93343. De contouren zijn aangevuld naar het
[zijaanzicht van de museumcel](https://commons.wikimedia.org/wiki/File:Telephone_booth_%28the_Netherlands%29_img.03.jpg).

Deur aan de stationskant (B). De twee buizen staan dan binnen 4 px van die in
GN8177 na lokale uitlijning, anders ruim 40 px ernaast. De filmcamera zelf is
ongewijzigd en past lokaal minder goed. C voor de inbouwdiepte, de kleine
opschriften, ‘ook telegrammen’, de scharnierzijde, de tinten en de precieze
uitvoering van de Münzfernsprecher 28c. Geen naoorlogs gidsenrek.

Het [tweede aanzicht van OSeveno](https://commons.wikimedia.org/wiki/File:Telephone_booth_%28the_Netherlands%29_img.02.jpg)
toont muurvoegen in de blauwe band. Op de zijruit weerspiegelen takken en lucht.
De blauwe en uitgespaarde delen krijgen dezelfde glasglans. De schuine sokkel
is donker, de vlakke buitenrand nog iets donkerder. Licht terrazzo alleen binnen.
Het onderscheid tussen de voet en de lichte wand is op GN8177 zichtbaar.
Het precieze oppervlak en hoe ver het onder het straatwerk ligt blijven C.

De [hoorn van de 28c](https://img.webme.com/pic/t/telefonzelle/m28c_sw.jpg) hangt
met een oog aan een haak. De museumcatalogus noemt ook een deurdranger en
schokdemper. Gelede armen bestonden al in [1928](https://patents.google.com/patent/US1692699A/en).
C voor de exacte bevestigingen en sluitsnelheid in Nijmegen. De losse kijker
gebruikt de draaipunten van celbeslag.py. De vaste stationsbouw toont de
gesloten stand. Geen wijziging aan de projectcamera of de loopbesturing.

Los getoetst met het straatmeubilair en de bestrating in Blender 5.3.1.
Volledig 56.972 driehoeken, vereenvoudigd 8.334. Deur van 0° tot 86° in 173
standen, 44 controles op botsingen van het beslag. Geen aanloop vastgesteld.
Bij integratie de glasgroep cel_glas en de aansluiting op de film controleren.

### #74 · Straten en rooilijnen rond het plein (Claude Code, 22-12-2026)

De keien liepen door tot de rand van het model. Nu liggen er banden, trottoirs en rooilijnen langs de singel, de
Spoorstraat, de voorstraat, Bottendaal en de westrand (E6.1 tot en met E6.4). Achter de rooilijn ligt kaal terrein,
want de bebouwing hoort bij andere gebouwen. Ook de twee smalle halten tussen de tramsporen en het ronde
eilandje bij de singel staan erin. Die ontbraken nog en lagen in geen enkel ander onderdeel.

Het opschrift van de straat aan de westkant op 959-3201 is na uitvergroting te lezen: "Bottendaal".

Bijgestuurd op de foto's ten opzichte van 959-3201 (1892):
- De voorstraat is smaller: band Y −62,6 (was −64) en rooilijn Y −66,0 (was −67), gemeten op 1936 en 809779.
- Bottendaal is bijna een meter breder en ligt circa 3 m westelijker. De luchtfoto van 1936 is gevolgd, omdat het issue de rooilijnen
  daarop vraagt. Op 809779 ligt de oostkant 2 m oostelijker (C).
- De noordrand is verlegd: het hek en het Bureau Stoomtram van 1892 lagen tot 20 m dichter bij het plein. Daar loopt in
  1935 de rijbaan. Het model volgt de band langs de bosstrook op 809779.
- Het trottoir langs de westrand eindigt 1,6 m noordelijker, vrij van het gebouw en het tramspoor.

Aannames (C): het verloop voorbij Y −118, de westkant van Bottendaal achter de schaduw, de sprong in de band
ten westen daarvan, de noordrand zonder zichtbare band, het trottoir aan de Van Oldenbarneveltstraat en de kleur
van het terrein.

Toets: de rooilijnen liggen meestal 0 tot 1 m van de rand op de luchtfoto van 1936, in het zuiden van Bottendaal 1,8 m.
Geen omgekeerde of lege vlakken. 1.642 driehoeken (budget 5.000), op detail 0, 1 en 2 gelijk. Webproef op
een achtste van de textuur geslaagd: 220.673 driehoeken (`main` 219.871).

Op deze branch lopen de oude tramsporen uit ronde 11 nog onder de trottoirs door. In een proef waarin #69 tot en
met #74 zijn samengevoegd liggen alle rails vrij van de banden en sluiten de plantsoenen aan.

Nagekomen bij #69: de band in de bocht van het voorplein naar de Spoorstraat is tot circa 1 m naar buiten gelegd. Hij was te
krap: de voorste straatboom stond daardoor op de band. De lijn volgt nu F58063, net als de rails van #71 en de bomen van #69.

Nagekomen bij #69: de rooilijn bij de poort van het Oranje Hotel sprong eerst 3,7 m langs het plein en ging dan pas naar
achteren. Hij volgde daarin een fout in het hek van #69. Op GN5834 en GN5835 loopt het hek vanaf de poortpaal recht naar
achteren; de stoep loopt nu tot aan die lijn.

### #74 · Bestrating steen voor steen (Claude Code, 22-12-2026)

Op verzoek van de gebruiker is uitgezocht welke bestrating er in 1935-1939 lag en hoe de stenen liepen. De keien waren een
herhaald patroon op één vlak, overal in dezelfde richting, met grote steen en strakke voeg. Nu heeft elk deel van het plein
zijn eigen steen, maat, verband en rijrichting, gemeten op de foto's.

| Plek | Bestrating | Bron | Betr. |
|---|---|---|---|
| Rijbaan | bijna vierkante keien, 0,155 bij 0,16 m, halfsteensverband, voeg 15 tot 20 mm | GN5835, GN5834, GN8177, HUA 161891 | B |
| Voor station, plantsoenen en hotel | rijen haaks op de gevel (89 tot 90 graden) | GN8177, GN5834, HUA 161891 | A |
| Naar de Spoorstraat | rijen draaien als een waaier mee, 75 tot 53 graden | GN5835, GN5834 | B |
| Tussen de rails | rijen haaks op het spoor, langs elke rail een rij in de lengte | GN5835, GN5834 | A |
| Voorplein | tegels van 0,30 m, halfsteensverband | GN1169-A, GN8177, GN8178 | A |
| Banden | stukken van gemiddeld 1,45 m | GN8177 | B |
| Spoorstraat, Bottendaal | rijen haaks op de as | geen foto | C |

**Klinkers voor de trappen.** In de review van #93 vroeg de gebruiker met meer bronnen uit te zoeken hoe de klinkerstrook
liep. GN11218 en GN11219 tonen klinkers van de trap tot op de plek van het voorplein. In een eerste versie lag daarom een
strook in de doorgang. Die is er weer uit: op HUA 161890 (1935-1939, nieuwe bron) is de doorgang even donker als de rijbaan
ernaast (toon 0,54 tegen 0,52, voorplein 0,66) en is er geen grens. Het blad van 1892 en de foto's met klinkers tonen een oudere toestand.

**Nieuwe bronnen.** HUA 161890 en 161891, twee prentbriefkaarten. 161891 geeft los van GN5835 een rijafstand van 0,154 tot
0,158 m. Teksten of een bestratingsplan met een jaartal zijn niet gevonden.

**Toets.** Zes foto's naast het model vanaf hetzelfde standpunt. Voor die vergelijking is het model droog gerenderd: de
plassen horen bij het gekozen licht, op de foto's is het plein droog. Alle taken van E samengevoegd: 297.844 driehoeken
(voor de bestrating 293.462).

**Afwijkingen en open punten.** Kleur is niet gemeten, want alle foto's zijn zwart-wit (C). De stenen zijn een patroon op een
vlak: aan een silhouet is geen kop te zien. De inrit bij de poort van het Oranje Hotel (GN5834) ontbreekt. De rijrichting
tussen de rails klopt pas als de sporen van #71 zijn samengevoegd. Op HUA 161891 ligt links van de tramlus vermoedelijk nog
een spoor, dat niet in het model zit.

**Bijgesteld op verzoek van de gebruiker: iets meer diepte, minder glans.** De ruwheid van natte keien gaat van 0,27-0,42 naar
0,50-0,60. De voegen zijn donkerder, elke steen wordt naar de rand donkerder en de keien verschillen iets meer in hoogte en stand.
Een dieper reliëf (12 mm) maakte de keien bol, anders dan op GN5835, en is teruggebracht naar 9,5 mm. Toets vanaf HUA 161890:
tegels 1,25 maal zo licht als keien in het droge model, 1,20 op de foto. Aantal driehoeken en webmodel gelijk gebleven.

**Nagekomen op verzoek van de gebruiker: de inrit van het Oranje Hotel.** GN5834 en GN5835 zijn teruggerekend naar het grondvlak.
De band zakt van X 13,8 tot 11,9 naar 2 cm en komt aan de tuinkant tussen X 5,0 en 2,6 weer omhoog. Het trottoir loopt vanaf
daar op naar de poort. Langs het hek blijft een strook van 0,45 m op hoogte. Een donkere lijn rechts in de inrit was in een eerste
versie een opstaande rand. Hij eindigt op beide foto's los in de bestrating, dus nu is het een naad van 6 cm. Geschat (C): de
hoogte van de verlaagde band, de helling en het begin van de daling aan de tuinkant. De steensoort is niet te lezen: er liggen
tegels. Getest op detail 0, 1 en 2; alle taken van E samen 297.910 driehoeken, het webmodel 249.211.

Gezien, niet verwerkt: op beide foto's staat in de bocht naar de Spoorstraat een lage paal met een bord. Die hoort bij #73.

### #124 en #125 · Bronnenonderzoek naar de tram (Claude Code, 22-12-2026)

Alleen onderzoek, het model is niet veranderd. Uitkomst in [E4.3](boom/E_omgeving/E4_tram/E4.3_remise_stoomtram.md) en het nieuwe dossier
[E4.4](boom/E_omgeving/E4_tram/E4.4_tramlijnen_en_halte.md).

| Vraag | Antwoord | Betr. |
|---|---|---|
| Wanneer is de remise van de stoomtram gesloopt? | 1898, verplaatst naar de Van Diemerbroeckstraat | B |
| Stond het bureau er in de jaren dertig nog? | nee, daar ligt de rijbaan; het sloopjaar is niet gevonden | B |
| Welke lijnen reden er in 1935-1939? | stadstram lijn 1 (St. Anna - Hengstdal) en de M.B.S. | B |
| Was het schuine spoor nog in dienst? | geen vaste lijn, wel in gebruik: in 1938 staat er een tram (F33104) | B |
| Wat staat er op het bord van GN5835? | lijn 1, Keizer Karelplein, Groesbeekscheweg, St. Annastraat, Sportterreinen | A |
| Welke palen stonden er bij de halte? | twee gelijke haltepalen en een laag wit zuiltje, teruggerekend uit GN5834 en GN5835 | B |

**Nieuw gezien.** Langs het zuidplantsoen ligt op 809779 en F58063 een spoor van de M.B.S. dat niet in het model zit. De ligging staat in
[E4.1](boom/E_omgeving/E4_tram/E4.1_sporen_en_bovenleiding.md).

**Tegenspraak tussen bronnen.** De tramsite laat de remise in 1898 wijken voor het nieuwe station, maar dat was in 1894 al klaar. De M.B.S. zou in
1936 tot het wachtlokaal zijn doorgetrokken, terwijl RAN de foto's met dat spoor in 1935 dateert.

**Niet gevonden.** Een dienstregeling uit 1935-1939 en een oorspronkelijk stuk (raadsverslag, krant) over de sloop in 1898.

### #141 · Spoor van de M.B.S. langs het zuidplantsoen (Claude Code, 23-12-2026)

Langs de stadskant van het zuidplantsoen ligt nu het eindpunt van de Maas-Buurtspoorweg, met het begin van het omloopspoor in de Van Diemerbroeckstraat.

- **Tekening:** het M.B.S.-blad "Tramsporen i/d Van Diemerbroekstraat" (1:1000, op maas-buurtspoorweg.nl) tekent het spoor vlak langs de band van het plantsoen, met
  het einde bij de oostpunt. De scan is 700 px breed: goed voor het verloop, niet voor maten.
- **Maten:** de rails zijn op 809779 gevolgd en gepast met rechte stukken en bogen. Rest 0,03 m, hoogstens 0,08 m.
- **Bijgestuurd door de foto:** de wissel van het omloopspoor ligt op 809779 ongeveer 24 m verder van het plantsoen dan op de tekening.
- **Code:** een spoor kan nu een eigen `spoorwijdte_m` hebben (hier 1,00 m) en `rijdraad = false`. De spandraden slaan zo'n spoor over, en de
  bestrating volgt de spoorwijdte. De vier sporen van de stadstram zijn niet veranderd.
- **Toets:** gerenderd vanaf 809779 ligt het hart van het spoor gemiddeld 1,5 px naast de rails op de foto en hoogstens 2,4 px (0,1 en 0,2 m). Op F97122 lopen de rails op
  dezelfde manier schuin naar de band toe. De buitenkant van de rail blijft 0,24 m vrij van de band van het plantsoen. Er is geen draad bijgekomen.
- **Aannames (C):** het einde op X −43, het doorgetrokken deel voorbij X −179 en de rijen keien langs dit spoor, die de regel van de stadstram volgen.
- **Datering:** de tekening is van 28 februari 1935 of 1936; het jaartal is op de scan niet zeker te lezen. Is het 1936, dan zijn 809779 en F97122 later gemaakt
  dan RAN opgeeft (1935). Zie [E4.1](boom/E_omgeving/E4_tram/E4.1_sporen_en_bovenleiding.md).
- **Omvang:** 476 driehoeken: 192 voor de rails en 284 voor de keien eromheen (budget 1.000).

### 30 december 2026 · E5.1 · Wachtlokaal van de M.B.S. (#73 en #141)

Op RAN F33189 en F97122 staat dezelfde rij wachtenden. De eerste afdruk
geeft het opschrift boven het loket het duidelijkst. F93153 laat de uitbouw
en een vrije luifelsteun zien. F24191 geeft de andere zijde van het nokbord.
De langgerekte S, korte insnijding van de M en schouders van de drager zijn
naar deze foto's getekend. Op het scherpe deel van het hangbord is de naam
te lezen. De drie velden en streepjes eronder geven het tekstbeeld weer.
Er zijn geen tijden of bestemmingen aangevuld.

De proef kiest de latere stand van het plein, circa 1936–1939. De wijziging
van het spoor in 1936 dateert het houtwerk niet. Grondplan, paal, spoor en
bovenleiding blijven als in E5 en E4.1. De stoep ligt op 0,09 m. De
borstwering komt op 0,77 m boven de stoep en het hangbord begint op 2,085 m.
Drie aanzichten geven samen een goot op 2,73 m en een nok op 3,42 m.
De sprong van het loket is teruggebracht tot 1,07 m. Op F93153 wijken de
twee controlepunten ervan ongeveer 2,6 en 4,6 beeldpunten af.
De lange kachelpijp volgt F33189. Voor F93153 past pijphoogte_m = 3.36
beter. Op F33189 zijn de vakken bij de pijp licht. Het derde is donker op
F93153. Geen van beide foto's bewijst dichte beschieting, vitrage of het
doel van de afscherming. Alle vakken hebben het gewone stationsglas en
de UV-laag Ruit op 1,20 m. De losse doeken erachter zijn een voorstel (C).
Kies raamdoek = "vlak", "vitrage" of "geen". Met derde_vak = false blijft
het derde scherm weg, ook in de eerste twee standen. In de lichte
webuitvoer houdt web_doorkijk de vlakken van dit huisje bij elkaar.
Hiermee blijven de schermen en binnenvlakken na de selectie bewaard en
krijgen alleen de gemarkeerde ruiten in stoffering doorzicht. Dit werkt
ook zonder het afzonderlijke bestand van het halinterieur.

De donkere lijn onder het bord op F24191 is uitgewerkt als nokafdekking
met draagregel. De vier schoren staan op platen in de dakhelling. De
aansluitingen bij de schouders en de precieze vorm van het beslag blijven
een reconstructie (C). De proef toetst zestien contactpunten, acht pennen
en tien doorsneden van de nok.

Kleur, dakmetaal, deur aan het pad en inrichting zijn aannamen (C).
De herinnering aan Osinga in *Langs de lijn, Nijmegen – Gennep*, § 1.19,
noemt de winterkachel en de verkoop van soep. De meubels zijn één
vervangbare invulling. Zet `inrichting = false` voor de lege schil.
De verf van het M.B.S.-bord, de planknaden en het blanke veld delen één
driehoeksnet per leeszijde. Zo concurreren ze ook op afstand niet om
dezelfde beeldpunten. De twee openingen in de B blijven vrij. De
lettercontouren zijn gelijk aan mbs-02. De vormproef telt nu 42.660
driehoeken, de lichte versie 4.398. De vlakken zijn per teken en per
zijde gecontroleerd, evenals de buitenrand en de normaalrichting.

### #140 · Haltepalen en borden bij de tramhalte (Claude Code, 23-12-2026)

Op de twee eilandjes staan nu de haltepalen van lijn 1 en het witte zuiltje. Bij deze taak hoort geen tekening: de foto's GN5835 (1935), GN5834 (1938),
F93148 en F33104 zijn de bron.

- **Paal en bord:** paal van 2,9 m met een liggende trommel en een bord van 0,51 bij 0,70 m. Op het noordelijke bord staat de tekst van GN5835, met de regels
  op de gemeten plaats. De letters zijn vlakken, geen foto.
- **Zuiltje:** 1,6 m hoog, 0,38 m dik, met een ring op 1,17 m.
- **Bijgestuurd:** het dossier gaf 2,7 tot 3,2 m voor de palen. De lengte van zes mensen op GN5834 en de afstand op GN5835 brengen beide foto's op 2,9 m.
  Het bord wordt daardoor kleiner dan eerst gemeten (0,56 bij 0,78 m).
- **Toets:** naast GN5835 en GN5834 gelegd. De noordelijke paal staat op GN5835 0,1 m naast en 0,15 m onder de paal op de foto: het model neemt het
  midden tussen de ligging op de foto's en de afstand tot de punt van het eilandje. Afstand van de palen tot het hart van het dichtstbijzijnde spoor: 1,69 en 1,91 m.
- **Aannames (C):** het zuidelijke bord heeft alleen een pijl, want de tekst is niet te lezen. De achterkant van de borden is leeg. De kleuren zijn een keuze.
- **Omvang:** ca. 1.500 driehoeken.

### #39 · Diepte en penanten van het middenrisaliet (Claude Code, 22-12-2026)

Het risaliet stond als één vlak op 3,0 m voor de middenbouw. Nu ligt het gevelvlak op 2,8 m en steken er vier penanten met
versnijdingen voor uit, tot 3,25 m. De ingangen liggen terug achter een getrapte dagkant, en de topgevel is een eigen,
bredere schijf op kraagstenen.

**De 2,3 m uit het onderzoek klopt niet.** Die maat is genomen vanaf de voorkant van de penanten van de middenbouw, niet vanaf
de muur. Nagemeten op vijf bladen:

| Blad | Gevelvlak | Penanten |
|---|---|---|
| 959-3210 (1:50) | 2,77-2,86 m | 3,25 m |
| 959-3211 (1:50) | 2,80-2,82 m | |
| 959-3209 GH (1:50, 2 procent gekrompen) | 2,72 m | 3,16 m |
| 959-3203 (1:100) | 2,55 m | 3,0 m |
| 959-3204 (1:200, met overstek) | 2,95 m | |

**959-3203 wijkt af.** Dat blad tekent gevelvlak, penanten en bordes ongeveer 0,3 m ondieper dan het model. De treden zijn er
wel even diep (0,36 m), dus het is geen krimp van het blad. Het model volgt de drie bladen op 1:50, die onderling 0,1 m
verschillen. De snede op 2 m ligt dus op 959-3210 en niet op 959-3203, anders dan het issue vraagt.

**Ook gevonden en verwerkt**
- Het venster in de zijwand was een vergissing: 959-3211 tekent daar dichte muur met een nis van 0,12 m.
- Het dwarsdak heeft een eigen goot op 13,95 m en een knik in de dakvoet (GH). In het model lag de goot op 15,1 m.
- De schuine zijde van de topgevel loopt onder 62 graden (3205; GN8177 geeft 61), vanaf een vlakke voet. Dat was 49 graden.
- Hoge vensters, friezen, roosvenster en speklagen lagen 0,1 tot 0,4 m te laag. Ze volgen nu 959-3205.
- Het roosvenster en het middelste hoge venster liggen samen in één boognis (3205, GN8177, F33027, F33161).
- De zijbordessen lagen 0,6 m te dicht bij het risaliet. Vloer en treden volgen nu 959-3210 (rechts) en 959-3205 (links).
- De middenbouw (A1.3) kreeg zijn eigen penanten met versnijding, en speklagen op de gemeten hoogten.

**Camera's.** GN8177 is opnieuw geijkt met zeventien hoeken van de penanten. Die liggen nu op 0,05 tot 0,15 m van de foto. F33007
is met dezelfde nieuwe maten opnieuw opgelost: gemiddeld 8,5 px op een foto van 1881 px breed.

**Gevolgen buiten de bestanden van het issue**
- `pleinluifel.py`: de consoles staan nu tegen de voorkant van de penanten, zoals op 959-3205 en GH.
- `interieur.py`: het hoge gewelf stak door de lagere dakvoet, waardoor de pasproef faalde. Wat boven het dak uitkomt is
  afgesneden en met een schuin vlak gesloten. F33161 toont dat het echte gewelf aan de zijkant ook laag is. De vorm van het
  gewelf zelf is niet aangepast; dat hoort bij #13.
- `ijkpunten.py`: de penanten zijn als ijkpunt toegevoegd.

**Toets.** Vooraanzicht over 959-3205, zijaanzicht over GH, plattegrondsnede op 2 m over 959-3210 en 959-3203, en de modellijnen over GN8177.
Pasproef van het interieur geslaagd. Station 249.579 driehoeken (was 248.035, dus 1.544 meer). Webversie 167.907 (was 168.131).
Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

**Wat nog niet klopt**
- Nok, goot en dakkapellen van de middenbouw liggen op GN8177 iets hoger dan in het model. Dat hoort bij #40.
- De pinakels op GN8177 missen hun kruisbloem; het model volgt 959-3205. Leeuw en dieren zijn nog blokken (#41, #42).
- De zijvakken van de middenbouw hebben op 959-3210 ook een getrapte dagkant. In het model is dat nog een gewone negge.
- De segmentboog boven de bovenlichten is op hoogte geschat (C), want op 959-3205 hangt de luifel ervoor.

### #40 · Dakkapellen en dak van de middenbouw (Claude Code, 22-12-2026)

De opdracht was dakkapellen toevoegen. Bij het uitmeten bleek het dak eronder een andere vorm te hebben, dus dat is eerst
rechtgezet. Alles staat in het nieuwe `bouwlib/middenbouw_dak.py`.

**Het dak is geen schilddak met een plat.** 959-3204, 3205, 3206 en doorsnede GH tekenen twee steile kappen achter elkaar, met
noklijnen op 3,68 en 11,9 m achter de voorgevel. Ertussen ligt een zinken zakgoot die aan beide koppen open is. De KLM-luchtfoto
HUA 809779 en F33189 tonen hetzelfde.

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Goot | 12,9 m | 13,2 m | 3205; GN8177 en 809779 |
| Nok van de kappen | 18,5 m (plat) | 18,61 m | 3205, 3206 |
| Nok van het dwarsdak | 22,3 m | 22,8 m, met panelenrand 23,07 m | GH; 809779 |
| Dakkapellen op het dwarsdak | geen | acht: per vlak drie kleine en één grote | GH |
| Dakkapellen op voor- en achterschild | twee, voor | twee voor en twee achter | 3205, 3206, 3204 |
| Stenen dakkapellen op de zijschilden | piramidedakje | vier fronten met puntgevel, sierankers en zadeldakje | GH |

**Ook gevonden**
- De "schoorsteen" links op 959-3205 en GN8177 is een stenen dakkapel van opzij. De losse schoorsteen is uit het model gehaald.
- De spitse dakkapel "tussen" de stenen dakkapellen staat op het dwarsdak, achter de zakgoot.
- De "rozet" en "consoles" op het stenen front zijn sierankers, zoals op de topgevels.
- Doorsnede GH ligt ongeveer 0,5 graad scheef op de scan. Zonder correctie kwam de dwarsnok op 22,3 m uit.
- De dakkapellen op het dwarsdak staan op 959-3204 tot 0,8 m anders dan op GH. De luchtfoto geeft GH gelijk.

**Tekening of foto.** GN8177 en de luchtfoto geven, los van elkaar en samen opgelost, een hoger dak dan de tekening: nok 18,92 m in
plaats van 18,61 m, stenen fronten 0,42 m hoger en dakkapellen op het voorschild 0,3 tot 0,45 m hoger. De goot klopt wel. Het model
volgt de tekening. De maten van de foto staan in `gebouw.toml` onder `dak_gebouwd` en gaan aan met `dak_zoals_gebouwd = true`.

**Nieuw standpunt.** `HUA809779` is de camera van de KLM-luchtfoto, opgelost op vijftien punten. Daarmee zijn alle daken te toetsen.

**Gevolgen buiten de bestanden van het issue**
- `interieur.py`: rekent met de vorm van het nieuwe dak. Het gewelf wordt aan voor- en achterkant iets lager afgesneden (#13).
- `ijkpunten.py`: de hoeken van de nok komen uit hetzelfde dak.

**Toets.** Modellijnen over 959-3204, 3205, 3206 en GH, en over GN8177 en HUA 809779. Pasproef van het interieur geslaagd. De
zestien dakkapellen tellen 11.228 driehoeken (budget 15.000). Station 265.837 driehoeken (na #39: 249.579). Webversie
177.027 (was 167.907). Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

**Wat nog niet klopt**
- De goot heeft op 3205 en GH zeshoekige schubben en een boogjesfries (F4).
- Het dakje tussen de middenbouw en de traptoren ontbreekt nog (#57). De traptoren staat op de luchtfoto ongeveer 0,35 m verder
  naar links dan in het model.
- Op 959-3206 heeft de topgevel aan het perron pinakels met krullen, een boog boven het middenvenster en een bekroning. Het model
  heeft die niet.
- De kop van de stenen dakkapellen is op GN8177 bol. Het model volgt de vlakke dekplaat van GH.

### #41 · De leeuw en de bekroning van de topgevel (Claude Code, 22-12-2026)

**De tekening heeft al een leeuw.** Issue en dossier gingen uit van een schild met een kroon op 959-3205. Op volle resolutie is het
een zittende leeuw die een schild vasthoudt. Doorsnede GH (959-3209) tekent hem van opzij op 1:50. Daarmee zijn er twee haakse
aanzichten en is het beeld op te meten.

**Hoe het beeld is gemaakt.** `bouwlib/beelden/klei.py` boetseert uit tekst: bollen, strengen en platen vloeien samen tot één
glad net (OpenVDB, zit in Blender). De vorm van de leeuw staat als maten in `bouwlib/beelden/leeuw.py`. #42 kan dit hergebruiken.

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Leeuw | tien blokken, 24,8 tot 26,3 m | beeld van 25,0 tot 26,36 m | GH, 3205, GN8178 |
| Voetstuk | vierkant blokje | achtkante schacht met ring en uitzwenkende voet | GH, 3205 |
| Blok | vlak, met rond medaillon | hoekstenen met een graat opzij en een gesmeed sieranker | 3205, GH |
| Pinakels op blok en schouders | kruisbloemen | vier voluten, met spitse of ronde knop | GH, 3205, GN8178 |
| Rand van de topgevel | vlakke natuurstenen band | ronde lijst met ezelsrug, baksteen met natuurstenen stukken | 3205, GH |
| Bliksemafleider | geen | staaf achter de leeuw | GN8177, GN8178 |

**Waar de foto voorgaat.** De knop van de pinakels is op zes foto's spits en 0,2 m lager dan getekend. Leeuw, ring en voluten zijn
slanker dan op 959-3205: het schild is 0,67 m breed in plaats van 0,82 m. Op alle foto's zijn leeuw, voetstuk,
dekplaat en de pinakels op het blok bijna zwart.

**Vals alarm.** Op GN8177 staan de schouders 0,2 m verder naar buiten dan in het model. GN8178 en F45955, opgelost op de vensters en
nissen van de gevel, geven de getekende maat (pinakel 2,87 m uit de as). Het is dus een plaatselijke fout van de camera van GN8177.
Er is niets verschoven.

**Gevolgen buiten de bestanden van het issue**
- `gebouw.toml`: de hoogten van de bekroning, en nieuw `bliksemafleider_top_m`, `randstenen_onder_m` en `randstenen_boven_m`.
- `materialen.py`: `steen_zwart`, een effen kleur. In het webmodel kost dat geen extra steentextuur.

**Toets.** Modellijnen over 959-3205, GH en GN8177, en een render naast GN8177. Pasproef van het interieur geslaagd. Detailniveau 0,
1 en 2 bouwen. De leeuw telt 7.000 driehoeken (budget 8.000), in het webmodel 3.000. Station 280.329 driehoeken (na #40: 265.837).
Webversie 182.403 (was 177.027). Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

**Wat nog niet klopt**
- 959-3205 zet ring en voet van de leeuw 0,1 tot 0,2 m lager dan GH. Het model volgt GH, omdat GN8178 dat bevestigt. De top is gelijk.
- De hoekstenen van het blok zijn op de foto donkerder dan in het model.
- Het hele topje staat op GN8177 ongeveer 0,1 m lager dan het model. Dat is dezelfde camerafout; onderling klopt het.
- De dieren op de schouders zijn nog blokken (#42) en de sierankers naast de vensters ontbreken (F6).

### #42 · Fabeldieren op de schouders en de breedte van de topgevel (Claude Code, 22-12-2026)

**Geen griffioen te bewijzen.** De eerste versie was een griffioen met snavel. Na een vraag van de eigenaar zijn extra bronnen
gezocht. Twee foto's van vlak na de bouw, RAN F65727 en F65726, tonen de dieren van dichtbij: vier poten, geribde vleugels, twee
oren, een stompe kop met open bek en een schild. Een snavel is er niet. Geen bron noemt het dier bij naam. Het beeld is opnieuw
geboetseerd en heet nu fabeldier.

**De topgevel is breder gebouwd dan getekend.** F65727 is als standpunt opgelost op 20 hoeken van de penanten (gemiddeld 1,8 px).
Punten die links en rechts voorkomen geven daarna ook hun diepte. De hoek van de gevel ligt 5,70 m uit de as in plaats van 5,56 m,
de schouderpinakels 3,09 m in plaats van 2,87 m. Nissen, banden, fries en waterlijst zijn mee verplaatst.

**Correctie op #41.** Daar stond dat de afwijking van de schouders op GN8177 een camerafout was. Dat is onjuist: GN8177 had gelijk.
Met de nieuwe maten vallen hoek, schouders en pinakels ook op GN8177 samen.

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Dieren | blokken | beeld van 1,17 m op een voetplaat, donkere steen | F65727, F65726, 3205; kleur GN8177 |
| Hoek van de topgevel | 5,56 m | 5,70 m | F65727 |
| Lijst onder de dieren, bovenkant | 15,15 m | 15,42 m | 959-3205; onderkant 15,33 m op F65727 |
| Schouderpinakels, hart en top | 2,87 en 20,92 m | 3,09 en 21,08 m | F65727 |

**Gewijzigd buiten de bestanden van het issue.** `gebouw.toml` (maten hierboven, `flankfries_x_m`, `waterlijst_x_m`, standpunt
F65727) en `bouwlib/beelden/bekroning.py` (schouder schuift mee).

**Toets.** Modellijnen over F65727 (links en rechts) en 959-3205, renders naast F65727 en GN8177. Pasproef van het interieur
geslaagd. Detailniveau 0, 1 en 2 bouwen. Elk dier telt 5.000 driehoeken (budget 5.000), in het webmodel 1.800. Station 290.245
driehoeken (na #41: 280.329). Webversie 185.919 (was 182.403). Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

**Wat nog niet klopt**
- Tenen, ogen, neus en krullen zijn ingevuld: op de foto zijn ze kleiner dan een paar pixels.
- Op F65727 staat de leeuw van #41 ongeveer 0,15 m hoger en naar links. Dat valt binnen de onzekerheid van deze camera op 26 m
  hoogte. Er is niets verschoven.
- Op F65727 zijn sierankers, zuiltjes tussen de nissen, vlechtwerk in de boogvelden en tralies in het middelste venster te zien.
  Die ontbreken nog.

### #43 · Dak van de linkervleugel (Claude Code, 22-12-2026)

Het dak volgt nu doorsnede GH (959-3209). De steile vlakken zijn van leien, het flauwe deel erboven van zink met roeven.

**De schaal van GH.** Het issue noemt knik 10,5-10,7 m en nok 11,5-11,6 m. Dat is gelezen met 118 px/m. Op deze scan is de schaal
115,7 px/m: dan klopt de diepte van de vleugel met de plattegrond en de goot van de middenbouw met 959-3205. Knik en nok komen
dan 0,2 tot 0,3 m hoger uit. Doorsnede PR (959-3208), GN8177 en de luchtfoto HUA 809779 bevestigen dat.

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Goot aan het plein | 7,25 m | 7,72 m | GH; 809779 |
| Goot aan het perron | 7,85 m | 7,5 m | GH |
| Knik | 10,3 m | 10,87 m | GH; 3208 geeft 10,97 m |
| Nok | 11,3 m | 11,76 m | GH; 3208 geeft 11,89 m |
| Bovenste dakvlakken | leien | zink met roeven, ca. 0,92 m hart op hart | 809779 |
| Kam | zaagtanden | zinken band met gietijzeren kam, alleen aan het plein | GN8177, GN8178, 3205, 3206 |
| Dakkapellen | zes piramidedakjes | zes aan het plein en twee aan het perron, met ingezwenkt spits | GH, 3204, 3205, 3206 |
| Pijpen op het dak | geen | twee | GN8177 met 809779 |

**Waar de foto voorgaat.** GH tekent de dakkapellen aan het plein 0,25 m lager dan 959-3205 en iets verder naar achteren. GN8177 en
de luchtfoto, samen opgelost, geven 959-3205 en het kapplan 959-3204 gelijk: het voorvlak staat op de voet van het dak, met een
borstwering van leien tot de goot. Ook de wangen zijn van leien. Het ijzeren spitsje is boven de bovenste krullen een dunne pen; GH tekent hem dik.

**Correctie op #40.** De twee dakkapellen op het voor- en achterschild van de middenbouw stonden 0,4 m te laag en 0,24 m te ver
naar voren. De hoogte was gelezen op 959-3205. GH is op grotere schaal getekend en geeft een dorpel op 14,05 m, net als GN8177
(14,07 m). Ze volgen nu GH. Het dunnere spitsje geldt voor alle dakkapellen van dit type.

**Gewijzigd buiten de bestanden van het issue.** `bouwlib/middenbouw_dak.py`: `dakkapelletje()` kent nu de plaats van het spits, een
borstwering, leien wangen en een lichte uitvoering voor het webmodel. De rechtervleugel gebruikt dezelfde code en krijgt al de kam en de dakkapellen,
maar houdt tot #87 zijn oude maten.

**Toets.** Modellijnen over GH, 3204, 3205, 3206, GN8177 en 809779. Pasproef van het interieur geslaagd. Detailniveau 0, 1 en 2
bouwen. Station 301.467 driehoeken (na #42: 290.245). Webversie 187.495 (was 185.919). Linkervleugel en perrongevel tellen samen
987 driehoeken meer in het webmodel (budget 1.000). Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

**Wat nog niet klopt**
- De perronkap raakt de gevel in het model op 8,5 m; GH tekent ca. 7,7 m. Dat hoort bij de perrongevel (#47) en beslispunt 0.1.4.
- De goot heeft op 3205 en GH een boogjesfries en schubben (F4).
- Het motief van de kam is op de foto maar een paar pixels groot en dus deels ingevuld.

### #87 · Dak van de rechtervleugel (Claude Code, 22-12-2026)

De rechtervleugel heeft dezelfde kap als de linkervleugel en krijgt dezelfde maten en code (#43).

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Goot plein, goot perron, knik, nok | 7,25 / 7,85 / 10,3 / 11,3 m | 7,72 / 7,5 / 10,87 / 11,76 m | GH en 3208, zie #43 |
| Dakkapellen aan het plein | x 21,2 / 26,1 / 32,9 / 37,7 / 42,5 m | x 21,45 / 26,4 / 33,2 / 38,05 / 42,8 m | 3205 |
| Dakkapellen aan het perron | geen | x 23,2 en 36,4 m | 3204, 3206 |

**Tekening en foto.** 959-3205 tekent de dakkapellen op deze vleugel 0,3 tot 0,5 m hoger dan op de linker. GN8177 en de luchtfoto
geven op beide vleugels dezelfde hoogte. Het model volgt daar de foto's.

**Toets.** Modellijnen over 3204, 3205, 3206, GN8177 en 809779. Pasproef van het interieur geslaagd. Detailniveau 0, 1 en 2 bouwen.
Station 302.791 driehoeken (na #43: 301.467). Webversie 187.787 (was 187.495). De rechtervleugel telt in het webmodel
859 driehoeken meer dan voor #43 (budget 1.000). Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

**Wat nog niet klopt**
- Op GN8177 staan de twee rechter dakkapellen 0,3 en 0,45 m verder naar rechts dan in het model.
- Op GN8177 is boven de kam een ronde koker met een kapje te zien. Die staat niet op dit dak en is nog niet thuisgebracht.

### #44 · Postingang en brievenbus (Claude Code, 22-12-2026)

De ingang op as 4 van de rechtervleugel is nieuw gebouwd (`bouwlib/postingang.py`), met de brievenbus op de pijler tussen
as 6 en 7. De tekening (959-3205, 959-3203) is de basis; de uitgevoerde maten zijn gemeten op F65726 en GN8177.

**De camera van GN8177 was rechts in beeld fout.** Een eerste versie lag met zijn randen op de foto, maar het geheel leek er niet
op. Het standpunt in `gebouw.toml` past rechts in beeld niet: verticale lijnen hellen in de render 6 graden, op de foto 2 tot 3.
Eén camera voor de hele foto past nergens beter dan 4 tot 7 pixels. Daarom zijn F65726 en GN8177 elk apart geijkt op vensters,
speklagen en regenpijpen van deze vleugel (rest 0,02 m, grootste afwijking 0,06 en 0,09 m). Wat op beide foto's staat, is gemeten
door de twee te kruisen.

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Voorsprong van het risaliet | 0,22 m | 0,40 m | F65726 x GN8177; 3203 tekent 0,265 m |
| Speklagen | om de 0,5 m | vijf: 1,96 / 2,80 / 3,63 / 4,56 / 5,50 m | 3205, F65726, GN8177 |
| Lijst onder het dakhuis | 7,22 m | 6,73 m, met lichte blokken erop | 3205, F65726, GN8177 |
| Boven de deur | venster met glas | blind drielicht onder een grote boog, met een schild | F65726, GN8177 |
| Treden | vier, even breed | vier, naar onder toe breder | F65726 x GN8177 |
| Regenpijpen, sierankers | geen | twee en twee | 3205, F65726, GN8177 |
| Brievenbus, kastjes, borden | geen | aanwezig | 3205, F65726, GN8177 |

**Waar de foto voor de tekening gaat.** 3205 tekent de grote boog flauwer en 0,14 m hoger, de onderste treden breder en de
brievenbus met een bredere voet en een langere gleuf. F65726 toont het gebouw vlak na de oplevering: zo is het uitgevoerd.

**Veranderd na de oplevering.** Het schild ontbreekt op F65726 (1893-1894) en GN14963B, en hangt er op GN2935 (ca. 1910), GN44447,
GN8177 en GN8178 (ca. 1930). De voorstelling is op geen foto te lezen. Het model toont een verweerd vlak zonder figuur.

**Toets.** Modellijnen over 3205, 3203, F65726 en GN8177; tekening, foto's en model op dezelfde schaal naast elkaar. Pasproef van
het interieur geslaagd. Detailniveau 0, 1 en 2 bouwen. Station 313.460 driehoeken (na #87: 302.791). Webversie 190.075 (was
187.787): 2.288 erbij, budget 4.000. Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

**Wat nog niet klopt**
- De vensters (#49), speklagen (#60), het fries (#53) en de sierankers (#55) in de rest van de vleugel wijken zichtbaar af van
  tekening en foto's. De plint van de vleugel is op GN8177 metselwerk met een lichte band; het model heeft hardsteen.
- De goot van deze vleugel ligt op 3205 op ca. 7,35-7,49 m, op doorsnede GH op 7,72 m. Het model volgt GH (#43, #87).
- Het standpunt GN8177 in `gebouw.toml` is niet aangepast: dat hoort bij geen van deze taken. Metingen rechts in beeld van
  eerdere rondes steunen erop en moeten opnieuw bekeken worden.

### #45 · Dak en schoorstenen van het zuidelijke hoekgebouw (Claude Code, 23-12-2026)

Het dak is opnieuw gebouwd naar 959-3207, 3208, 3205 en 3204: twee lange dakvlakken van de goot tot de nok, een schild aan plein
en perron dat halverwege ophoudt, en een nok die doorloopt tot tegen beide topgevels. De code (`hoekdak()`, `kraagschoorsteen()`)
is ook voor het noordelijke hoekgebouw bedoeld; dat houdt tot #88 zijn oude dak.

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Nok | 18,3 m | leien tot 18,0 m, loden afdekking tot 18,25 m | 3207, 3208; F33189 |
| Lange dakvlakken | 47 graden, over de goot heen | 50 graden, achter een bakgoot | 3205, 3208 |
| Dakhuis en dak | wangen van baksteen | nok en dakrand (15,9 m) lopen door; wangen van leien | 3207; F33189, 809779 |
| Schoorsteen zuidkant | recht blok tot 19,5 m | stam, stenen kraag met punten, twee kanalen, top 18,9 m | 3207; GN8177, 809779 |
| Schoorsteen op de nok | geen | aan de pleinkant, top 20,2 m | 3207; F33189, 809779 |
| Dakkapellen | zes piramidedakjes, ook een grote aan de vleugelzijde | vijf met ingezwenkt spits; de grote alleen aan de zuidkant | 3204, 3205, 3207 |
| Kam | zaagtanden | geen | F33189, F91745, GN8177 |

**Nok 18,0 of 18,3 m?** Allebei: de leien eindigen op 18,0 m, de afdekking komt daar 0,25 m boven. Ronde 12 mat de bovenkant op GN8177.

**Waar de foto voorgaat.** 3207 tekent een kam op de nok. Op F33189 (1935), F91745 en, op het noordelijke hoekgebouw, GN8177 is de
nok glad, terwijl de kam op de vleugels daar wel te zien is. Het model volgt de foto's. De kam is er wel geweest: F65726 (1893-1894)
toont hem over de hele nok. Hij is dus vóór 1935 weggehaald.

**Groot dakraam, niet gebouwd.** F65726 toont aan de vleugelzijde ook een licht vlak van ca. 1,9 bij 2,1 m, waarschijnlijk een dakraam.
Het staat op geen tekening. Op luchtfoto 161887 ligt dit dakvlak in de schaduw, dus voor het peiljaar is er geen bewijs.

**Correctie op het issue.** De schoorsteen aan de zuidkant is 18,9 m hoog, niet 18,4-18,5 m. Op 3207 steekt hij 0,88 m boven de leien
van de nok uit. De luchtfoto geeft ca. 19,2 m.

**Twee fouten van eerder hersteld.** De gevel aan de vleugelzijde stond boven het vleugeldak dubbel. De gootlijsten van de vier
gevels sloten op de hoeken niet aan; het te grote dak verborg dat.

**Camera's.** HUA 809779 en F33189 zijn op dit hoekgebouw apart geijkt; de rest is meestal ca. 0,15 m en hoogstens ca. 0,3 m. De
hoogten van de nok, de dakrand, de schoorsteen op de nok en zijn witte band komen op F33189 binnen 0,15 m op de tekening uit. Opzij
staat die schoorsteen in de overlay ca. 0,2 m links van de foto; dat valt binnen de rest.

**Toets.** Modellijnen over 3204, 3205, 3207, 3208, 809779 en F33189. Pasproef van het interieur geslaagd. Detailniveau 0, 1 en 2
bouwen. Station 316.409 driehoeken (na #44: 313.462). Webversie 190.744 (was 190.077): 667 erbij, budget 1.000. Het webmodel in
`voorbeeld/` is niet opnieuw gebakken.

**Gewijzigd buiten de bestanden van het issue.** `bouwlib/materialen.py`: donker verweerd lood voor de nokafdekking.

**Wat nog niet klopt**
- De topgevels staan in het model steiler en hoger tegen het dak dan op 3205 en F33189, met een te breed torentje
  (A7.1, F5). Issue #54 is gesloten, dus hier is nog geen open taak voor.
- Het leien dakje tussen de toren en dit dak ontbreekt (3204, 3205; #58).
- De makelaar op de dakkapellen is 0,25 m te hoog en de kleine horen één paar krullen te hebben (F2, #51).
- Het materiaal van de schoorsteenkop en van de lichte voet op de nok is een aanname (C).

### #88 · Dak en schoorstenen van het noordelijke hoekgebouw (Claude Code, 23-12-2026)

Het noordelijke hoekgebouw heeft nu hetzelfde dak als het zuidelijke (#45), met zijn eigen dakkapellen, dakramen en schoorstenen.
De oude dakcode van de hoekgebouwen is weg; beide gebruiken `hoekdak()` en `kraagschoorsteen()`.

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Nok en dakvlakken | 18,3 m, 47 graden | leien tot 18,0 m, lood tot 18,25 m, 50 graden, bakgoot | 3207, 3208, 3205 |
| Dakkapellen torenkant | een grote, piramidedakje | een grote, ingezwenkt spits | 3207, 3204 |
| Dakkapellen vleugelzijde | een grote | een grote en twee kleine | 3208, 3204; 809779, GN8177 |
| Dakramen vleugelzijde | geen | twee, weerszijden van de hoge schoorsteen | 809779, GN8177 |
| Schoorsteen op de nok | recht blok op x 52,5 m | vier kanalen, x 49,45 m, top 19,9 m | 3207, 3208; 809779, GN8177 |
| Hoge schoorsteen vleugelkant | geen | gelijk aan die aan de zuidkant, top 18,9 m | F65726, GN8177, 809779 |
| Kam | zaagtanden | geen | GN8177, 809779 |

**Waar de foto voorgaat.** 3208 tekent aan de vleugelzijde de grote dakkapel op 7,45 m diepte en de kleine op 5,1 en 9,8 m. De
foto's geven 8,0, 5,0 en 10,7 m. De nokschoorsteen staat er 0,85 m verder naar het perron dan getekend. Een controle zonder
camera zegt hetzelfde: op 809779 is de afstand tussen de twee kleine dakkapellen, gemeten langs de goot, ca. 5,8 m; de tekening heeft 4,7 m.

**De hoge schoorsteen is niet later bijgebouwd.** Het dossier vermoedde dat. Hij staat al op F65726 (1893-1894), al tekent geen
gevelblad hem.

**Camera's.** GN8177, F65726 en 809779 zijn samen vereffend met onbekende dakpunten, zodat geen plaats vooraf is aangenomen. De
plaats van de hoge schoorsteen is ca. 0,15 m nauwkeurig, die van de dakkapellen en de nokschoorsteen 0,2 tot 0,3 m.

**Toets.** Modellijnen over 3204, 3205, 3207, 3208, GN8177, 809779 en F65726. Pasproef van het interieur geslaagd. Detailniveau 0, 1 en 2 bouwen. Station
319.423 driehoeken (na #45: 316.409). Webversie 191.736 (was 190.744): 992 erbij, budget 1.000. Het webmodel in `voorbeeld/` is
niet opnieuw gebakken.

**Wat nog niet klopt**
- Op F65726 staan de makelaars van de twee zichtbare dakkapellen ca. 0,3 m verder naar het dak toe dan in het model. Op GN8177 en
  3205 is dat niet zo; het model volgt de tekening.
- 3205 tekent aan de torenkant een kleine dakkapel; 3207 en 3204 niet. Op luchtfoto 161887 ligt dit vlak in de schaduw en is alleen
  een lichte raamstijl te zien, op de plek van de grote.
- De topgevels en hun torentjes wijken nog af (F5, zie #45). Het dakje tussen toren en dak ontbreekt (#59).
- Het aantal roeden in de dakramen en het materiaal van de voet op de nok zijn aannames (C).

### #46 · Zuidelijke eindgevel, voorgevel van het hoekgebouw en keldertrap (Claude Code, 23-12-2026)

De eindgevel van het zuidelijke hoekgebouw volgt nu 959-3207. Omdat velden, banden en lisenen om de hoek doorlopen, is de voorgevel van het
hoekgebouw op dezelfde manier opgebouwd (959-3205). De keldertrap met hek en de twee lichtkokers zijn nieuw.

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Vensterassen eindgevel | 3,2 / 7,7 / 12,3 m | 2,87 / 7,43 / 12,0 m | 3207 |
| Vlak van de gevels | een vlak met hoekblokken | lisenen met velden, 0,13 m diep (eindgevel) en 0,12-0,24 m (voorgevel) | 3203, 3205, 3207 |
| Lijst tussen de bouwlagen | 6,05 m | 6,26 m | 3205, 3207 |
| Speklagen | elke 0,5 m een laag | tien lagen op de getekende hoogten | 3205, 3207 |
| Vensters | 1,6 m breed op beide lagen | beneden 1,85 m, boven 1,67 m breed, met blokken bij aanzet en dorpel | 3205, 3207 |
| Middenvak voorgevel | gelijk aan de andere vakken | vensters in een sponning onder een eigen boog | 3205 |
| Plint | hardsteen | metselwerk onder een lichte waterslag, met lichte schouderblokken | F33189, F65726 |
| Kelderlichten | geen | twee in lichtkokers (eindgevel), vier kleine (voorgevel) | 3203, 3205, 3207; 809779 |
| Regenpijpen | geen | een aan de eindgevel, twee aan de voorgevel | 3205, 3207; 809779 |
| Keldertrap | geen | negen optreden, bordes, dubbele deur, hek | 3202, 3203, 3205, 3207; F33189 |

**Geen pinakels op de hoeken.** Dossier en issue noemen hoekpijlers die boven de goot doorlopen tot pinakels. Op 3207 zijn dat de topgevels aan
plein en perron, van opzij gezien. Ze staan precies in het vlak van die gevels, en 809779 toont op de hoeken niets. Ze zijn niet gebouwd.

**De keldertrap was er in het peiljaar nog.** Op 809779 is het open trapgat te zien. Op F33189 (1935) staan links van het tramhuisje spijlen op
regelmatige afstand; de afstand komt overeen met de 0,2 m van 3205.

**De plint is metselwerk.** Het model had overal een hardstenen plint. Op F33189 (1935) heeft de plint van dit hoekgebouw dezelfde grijswaarde
als de baksteen (71-76 tegen 79-82), terwijl de waterslag en de schouderblokken op de lisenen licht zijn (155). Op F65726 zijn bij de rechtervleugel
de lagen in de plint te zien. Eén tegenaanwijzing: op 809779 is de plint van de eindgevel, in de zon, iets lichter dan de
baksteen (184-209 tegen 174-180); aan de voorgevel loopt het uiteen (90-156 tegen 124-146). Hier aangepast (B); de andere bouwdelen hebben nog hardsteen (WA18, #60).

**De gevelbladen zijn in 1926 bijgewerkt.** Rechtsonder staat op 3207 "Bijgewerkt H.M. 10/9 '26" en op 3206 "8/9 '26"; op 3205 staat dezelfde
regel, met het jaar buiten het blad. Ze geven dus niet alleen het ontwerp van 1893. Dat weegt mee bij beslispunt 0.1.3 en 0.1.5, waar 3205 meer
deuren heeft dan de plattegronden.

**Extra: zwarte blokjes in alle vensters.** In `geo._opening` lagen middenstijl en regels in hetzelfde vlak. Op elke kruising gaf dat in Cycles
een zwart vierkantje, in het hele station. De stijl ligt nu 2 mm en de regels 4 mm terug.

**Toets.** Modellijnen over 3207 en 3205: lisenen, velden, banden, vensteropeningen, kalven, blokken, boogstenen, regenpijpen, kelderlichten,
lichtkokers, trapdeur en hek liggen op lijndikte. Op F33189 liggen de banden, de waterslag en de vensters binnen 5 tot 10 cm van de tekening. De
bouw is ook gecontroleerd op vlakken die met hun achterkant naar buiten staan (dan zijn ze in het webmodel onzichtbaar): geen.
Pasproef van het interieur geslaagd. Detailniveau 0, 1 en 2 bouwen. Station 325.404 driehoeken (na #88: 319.423). Webversie 194.603 (was
191.736): 2.867 erbij, budget 4.000. Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

**Wat nog niet klopt**
- Boogjesfries (F4, #53), sierankers (F6), kozijnvorm, borstwering en druiplijst (F1, #49), maaswerk in het middelste venster van de verdieping
  (A7.3, #50) en de topgevels (F5).
- F33189, F91745 en 809779 tonen rechthoekige lichte kozijnen onder een dicht boogveld; het model heeft glas tot in de boog (#49).
- De grond ligt op de tekeningen en op 809779 bij dit hoekgebouw ca. 0,2 m lager dan het trottoir in het model (WA17). Niet aangepast.
- F33189 toont in 1935 zonneschermen boven de verdiepingsvensters. Niet gebouwd.

### #89 · Noordelijke eindgevel en voorgevel van het noordelijke hoekgebouw (Claude Code, 23-12-2026)

De noordelijke eindgevel volgt nu 959-3207, met de plaatsen uit 959-3203 en 959-3208. De voorgevel van het noordelijke hoekgebouw heeft dezelfde
opbouw gekregen als die van het zuidelijke (959-3205), omdat velden, banden en lisenen om de hoek doorlopen.

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Assen achter de voorgevel | 1,9 / 8,2 / 12,5 m | 2,04 / 8,67 / 12,62 m | 3203, 3208 |
| Ingang van de woning | deur van 1,5 m met glas en een bovenlicht | dichte paneeldeur met drie lichten erboven, samen in één sponning, met sluitsteen en twee treden | 3207 |
| Dubbele deur | als de andere deur | twee bladen met panelen, drie lichten erboven, helling ervoor | 3207 |
| Verdieping boven de dubbele deur | een gewoon venster | drie lichten, daaronder twee kleine vensters in nissen | 3207, 3208 |
| Venster aan de perronkant | geboorte 4,95 m | geboorte 5,24 m, met blokken bij aanzet en dorpel | 3207 |
| Vlak van de gevels, banden, lijst, plint | vlak met hoekblokken, elke 0,5 m een laag, plint van hardsteen | lisenen met velden, tien banden, lijst op 6,26 m, plint van metselwerk (als #46) | 3205, 3207 |
| Regenpijpen | geen | twee aan de eindgevel | 3207 |
| Kelderlichten voorgevel | geen | drie met een ruitrooster | 3205 |

**3207 tekent deze gevel te smal.** De noordelijke eindgevel is op het blad horizontaal ongeveer 4% smaller dan op de plattegronden; de hoogten
kloppen wel. De plattegronden 3203 en 3208 zijn het onderling eens en passen ook bij de zuidelijke eindgevel. In de overlay is het blad daarom
horizontaal op 77,6 px/m gelezen en verticaal op 80,6 (WA19).

**Beschrijving verbeterd.** Dossier en issue noemden op de verdieping "twee lagen van drie lichten". De onderste laag bestaat uit twee kleine
vensters, elk in een eigen nis. Op 3208 liggen daarachter de kast en het privaat van de woning. De hoekpinakels uit het dossier zijn ook hier de
topgevels van opzij gezien (zie #46).

**Helling tegenover stoep.** 3207 (bijgewerkt in 1926) tekent voor de dubbele deur een helling, 3203 een rechthoekige stoep. Het jongste blad gaat
voor. Hoe ver de helling naar voren loopt (1,2 m) en de keien zijn een aanname (C).

**Eerste foto van deze kant.** Luchtfoto HUA 161887 (KLM 15840) kijkt vanaf de noordoostkant. De eindgevel ligt in de schaduw: deuren en vensters zijn niet
te herkennen. De hoek, de goot en de plaats van de toren zijn wel te controleren.

**Toets.** Modellijnen over 3207 en 3205: lisenen, velden, sponningen, deuren, lichten, nissen, blokken, boogstenen en regenpijpen liggen op
lijndikte; de banden liggen bij de eindgevel tot 0,07 m hoger dan op 3207, gelijk met de voorgevel. Op F65726 vallen banden en vensters van de voorgevel op hun plaats.
Geen vlakken die met hun achterkant naar buiten staan. Pasproef van het interieur geslaagd. Detailniveau 0, 1 en 2 bouwen. Station 329.903 driehoeken (na #46: 325.404). Webversie 198.288 (was 194.603): 3.685 erbij,
budget 4.000. De richtlijn voor het hele station is 200.000; er is dus nog 1.712 over. Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

**Daarna hersteld: zwarte strepen op de hoeken.** De zijkant van de hoekliseen lag op 0,12 m breedte precies in het vlak van de zijmuur naar de vleugel,
bij beide hoekgebouwen (x -47,60 en 44,30). Twee vlakken op dezelfde plek geven in de render een zwarte streep. De dubbele zijkant is weg. Hetzelfde
is gedaan op de hoek met de perrongevel, in de bak van de keldertrap en bij de opstap van de twee deuren. Alle vlakken van het station zijn hierop
nagelopen; op de hoekgebouwen blijven alleen randjes over bovenop de topgevels en in een schoorsteenpot.

**Wat nog niet klopt**
- De trapuitbouw en de vorm van de noordtoren (A8.2, #59). De liseen erachter is al gebouwd.
- Boogjesfries (F4, #53), sierankers (F6), kozijnvorm, borstwering en vlechtwerk in het boogveld (F1, #49), maaswerk in het middelste venster (A7.3,
  #50) en de topgevels (F5).
- De grond loopt op 3207 langs deze gevel ca. 0,3 m op naar het perron. In het model is het trottoir hier vlak.

### #57 · Traptoren naast de middenbouw (Claude Code, 23-12-2026)

De toren was rond, had twee rijen spleetramen en een paal met een plat vlak als windvaan. Hij volgt nu 959-3205 (voorgevel), 959-3203 en 959-3210
(plattegrond) en 959-3204 (doorsnede op klokhoogte), getoetst op vier foto's: RAN F65727, F65726, GN8178 en GN8177.

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Plattegrond | rond, 2,30 m, hart op x 16,2 | achtkant, 2,54 m over de vlakken, hart op x 15,9 en y 0,52 | 3203, 3204, 3210 |
| Speklagen | om de 0,56 m | dertien lagen op de getekende hoogte, gelijk met de middenbouw | 3205 |
| Trapvensters | twee rijen spleetramen | zes, verspringend met de trap, met blokken en sluitsteen | 3205, 3210, F65726 |
| Plint | geen | metselwerk met een schuine waterslag | 3205, 3210 |
| Rand onder de klokverdieping | tandlijst | drie blinde boogjes per vlak op zuiltjes | 3205, F65727 |
| Klokverdieping | dicht, met spleetramen | open in de vier rechte vlakken, een dichte nis in de vier schuine | 3204, vier foto's |
| Dakje naar de middenbouw | geen | leien dakje vanaf het noordwestvlak | 3204, 3205, GN8177 |
| Bekroning | paal met een plat vlak, bol en krans | loden hals met ringen, haken, bol, krans, windvaan met pijl, lelie | 3205, 3206, F65727 |

**Achtkant (beslispunt 0.1.2).** De drie plattegronden, de voorgevel en alle foto's laten een achtkant zien. Zo is hij gebouwd, als voorstel; de keuze is
aan de eigenaar.

**Bijgestuurd naar de foto's.** De schacht staat op de foto's precies als op 3205 (rest 0,04 m). Daarboven is anders gebouwd dan getekend:
- De klokverdieping en de dakvoet zitten 0,1 tot 0,15 m hoger. Alle vier de foto's geven dezelfde maat.
- Het bovenste zuidoostvenster zit een speklaag hoger.
- De boogjes van de galerij zijn rond; 3205 tekent ze spits.
- De schuine vlakken van de klokverdieping zijn dicht (WA20). 3204 tekent dat ook zo.
- De bekroning is ongeveer een derde kleiner. Bol, krans en vaan zitten 0,3 tot 0,4 m lager dan getekend. De top zit 1,0 m lager, op 29,4 m; het
  model had 29,0 m.

**3205 tekent de toren smaller** (schacht ca. 2,35 m) dan de plattegronden en F65727 (2,54 m). De plattegronden gaan voor.

**Aannames (C).** Het snijwerk in de vaan is op geen bron te lezen; er staan twee krullen als plaatsvervanger. Verder: vloer en plafond van de klokverdieping,
de diepte van de dichte nissen en de aansluiting van het pannendakje achter de toren. De vaan staat in de richting van GN8177.

**Toets.** Modellijnen over 3205: banden, vensters, plint en voet van de galerij liggen op lijndikte; de klokverdieping ligt 0,1 tot 0,15 m hoger en de
bekroning lager, zoals hierboven. Naast GN8177 en F65727 komen opbouw, lagen, vensters, doorkijk en silhouet overeen. Pasproef van het interieur
geslaagd. Detailniveau 0, 1 en 2 bouwen. Webversie van de toren 3.144 driehoeken (budget 12.000 zonder spits); station 341.472, webversie 198.226
(na #89: 198.288). Op detail 2 telt de toren 14.775 driehoeken. Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

**Ook gewijzigd.** De luifel stopt bij de hoekpenant (`x_rechts_m` 14,95), anders stak hij in de toren. Baksteen op schuine vlakken had geen
stootvoegen (`materialen.py`). De daken van de dakkapelletjes op alle drie de spitsen stonden achterstevoren en waren in de webversie onzichtbaar
(`spits.py`). De pasproef rekent de toren pas mee boven het plafond van de hal, want daaronder heeft hij in de middenbouw geen vlakken.

**Wat nog niet klopt**
- De dakkapelletjes hebben op F65727 een breder, klokvormig dak met een knop halverwege de makelaar. De rand onder de spits is op alle foto's donker, in
  het model licht zink (F7).
- Fries en goot van de middenbouw (F4, #53), en de regenpijp met vergaarbak en de getrapte hoekpenant naast de toren.
- De nok van de middenbouw ligt op de foto's 0,2 tot 0,3 m hoger dan in het model.

### #58 · Zuidtoren met de ingang van de woning (Claude Code, 23-12-2026)

De toren was rond vanaf de grond, met een tandlijst en spleetramen. Hij volgt nu 959-3205 (voorgevel), 959-3206 (perronkant), 959-3203 (begane grond),
959-3208 (verdieping) en 959-3204 (doorsnede op klokhoogte), getoetst op RAN F65722 en GN2935. Dat zijn twee foto's waarop hij helemaal te zien is.

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Plattegrond | rond, 3,0 m | beneden een vierkant blok, op de verdieping een achtkant van 3,28 m, daarboven rond, 3,08 m | 3203, 3208, 3204 |
| Voorkant | ca. 0,35 m rond uitstekend | vlak blok van 2,94 m breed, tot de lijst op 6,44 m | 3203, 3205 |
| Ingang van de woning | geen | getrapte rondboog met paneeldeur, gehengen en vier treden | 3205, 3203 |
| Drielicht | geen | drie lichten met gemetselde kolommetjes in een nis | 3205, F65722, GN2935 |
| Hoeken | geen | schuine afzaten, met een pinakel op de rechterhoek | 3205, 3208, F65722 |
| Achtkant naar rond | tandlijst op 14,2 tot 14,7 m | schuinte waar de cilinder boogvormig doorheen steekt, met knoppen op de ribben, 10,83 tot 11,95 m | 3205, 3206, F65722 |
| Vensters | spleetramen | een hoog venster in de achtkant; op de klokverdieping vier open vensters en vier nissen | 3205, 3204, F65722 |
| Fries en gootlijst | geen | kruisen met een rond gat, blokjes ertussen en een houten lijst met tandjes | 3205, 3206, F65722 |
| Dakje naar het hoekgebouw | geen | leien dakje | 3204, 3205, 3206 |
| Spits | dakvoet 16,0 m, zijkanten naar 24,5 m | dakvoet 15,86 m, zijkanten naar 23,7 m, ronde donkere rand | F65722, GN2935, F33189 |
| Bekroning | bol en krans naar 3205 | een derde kleiner, met een geringde loden hals | F65722, GN2935 |

**Rond of achtkant (beslispunt 0.1.2).** Beide, en onderin geen van beide: 3203 snijdt het vierkante blok, 3208 de achtkant en 3204 de ronde klokverdieping. De
voorgevel en de foto's laten alle drie zien. De boogjes op 11 tot 12 m op 3205 zijn geen fries, maar de lijn waar de cilinder door de schuinte steekt.

**Bijgestuurd naar de foto's (WA22).** Tot en met de klokverdieping staat de toren op de foto's zoals op 3205. Daarboven is hij anders gebouwd:
- De leien houden op bij 15,86 m; het breedste punt van de rand ligt op ca. 15,75 m en is 3,52 m breed. 3205 tekent 15,95 m en 3,68 m.
- De zijkanten lopen op F65722 en GN2935 naar 23,6 tot 23,75 m (3205: 24,5 m). F33189 laat in 1935 hetzelfde zien. Het profiel past op 2 cm op de
  gemeten punten van beide foto's.
- De bol zit op ca. 24,4 m. De foto's lopen hier uiteen: F65722 24,1, F33189 24,35, GN2935 24,45 en F33007 24,65 m. Onder de bol zit een loden hals met ringen.
- Op geen foto zijn dakkapelletjes te zien; op 3205 ook niet. Het taps toelopende vlakje dat 3205 bij de punt tussen de haken tekent, stond in het model
  als luikje. Op F65722 zit daar een donker vlekje. Dat past bij de voorste van de vier haken, van voren gezien (B); zo is het nu gebouwd.

Lager zijn er twee verschillen met 3205. De bogen boven de nis en de deur zijn van baksteen met lichte blokken, niet van natuursteen. En het middelste licht
boven de ingang loopt door tot tegen de boog van de nis (5,71 m in plaats van 5,50 m).

**Aannames (C).** Twee staande roeden per licht van het drielicht. De binnenkant van de klokverdieping, te zien door de open vensters.

**Toets.** Modellijnen over 3205: alles onder de dakvoet ligt op lijndikte. Op 3206 ligt de toren gelijk als je het zuideinde van dat blad 0,3 m
verschuift; die afwijking zit in het hele zuideinde van het blad. Naast F65722 en GN2935 komen opbouw, vensters, banden, pinakel, dakrand en silhouet
overeen. De bol zit op F65722 0,3 m lager dan in het model (zie hierboven). Pasproef van het interieur geslaagd. Detailniveau 0, 1 en 2 bouwen. Webversie
van de toren 4.420 driehoeken met spits (budget 12.000 zonder); station 353.578, webversie 199.573 (na #57: 341.456 en 198.210). Het webmodel in
`voorbeeld/` is niet opnieuw gebakken.

**Ook gewijzigd.** `station.py`: de gevel van de linkervleugel begint pas rechts van het blok (`gevel_x_links_m`), en de strook zijmuur van het hoekgebouw
heeft daar geen plint. `noordtoren.py` neemt dezelfde argumenten aan. `spits.py`: profiel en rand van deze spits; de oude bekroning is eruit.
`traptoren.py`: `bekroning()` kan ook rond en zonder windvaan. De traptoren zelf is gelijk gebleven.

**Kruiscontrole van #57.** F65722, GN14963B en GN2935 geven de krans van de traptoren op ca. 26,1 m en de bol op ca. 25,0 m; F65727 en GN8177 geven 26,34
en 25,2 m. Het model houdt de laatste aan. De hoogte van die bekroning staat dus vast op ongeveer 0,2 m.

**Wat nog niet klopt**
- De grond lag bij de bouw ca. 0,2 m lager dan het trottoir in het model (WA17); er zat nog een trede onder.
- De plint volgt die van het hoekgebouw (3207) en ligt 0,05 tot 0,1 m hoger dan op 3205 en F65722.
- De speklagen van de linkervleugel staan in het model om de 0,5 m. Op 3205 en de foto's lopen ze op dezelfde hoogte door als op de toren.
- De nok van de linkervleugel ligt ca. 0,45 m hoger dan op 3205 en 3206. Dat is een eerdere keuze.
- Rechts van het blok ontbreekt de regenpijp van de vleugel. Het boogjesfries (F4, #53) en de sierankers (F6) naast de toren ontbreken ook nog.
- De bekroning en de lichte zinken rand van de noordtoren volgen nog de tekening (A8.2, #59).

### #49 · Vensters van de vleugels en de hoekgebouwen (Claude Code, 23-12-2026)

De vensters van beide vleugels, beide hoekgebouwen en de eindgevels komen nu uit één gedeelde bouwsteen (`bouwlib/vensters.py`) met maten per
type in `gebouw.toml`. De voorgevels van de vleugels hebben dezelfde opbouw gekregen als die van de hoekgebouwen (#46, #89), omdat vensters,
velden en banden niet los van elkaar te plaatsen zijn.

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Hoogte vleugelvensters | dorpel 1,35 m, geboorte 4,95 m, kruin 5,45 m | kozijn 1,65-5,41 m, geboorte 5,83 m, kruin 6,19 m | 3205, 3209 |
| Boog | glas tot in de boog, losse blokken met open voegen | dicht boogveld in siermetselwerk; donkere rollaag met drie lichte blokken en aanzetstenen | 3205, 3209, F65726 |
| Kozijn | twee kalven (vleugels), één kleur | één middenstijl en één kalf; licht kozijn, donkerder ramen | 3205, GN8177 |
| Dagkant | recht | geprofileerd, in twee tot vijf stappen | 3205, 3203, 3209 |
| Onder het venster | vlakke dorpel | schuine borstwering in vier donkere lagen, lichte blokken ernaast | 3205, F65726 |
| Vlak van de vleugels | vlak | lisenen met velden 0,12 m terug, waterslag, plint van metselwerk | 3205, 3203 |
| Speklagen vleugels | om de 0,5 m | vijf, op de getekende hoogten | 3205, F65726 |
| Kelderlichten vleugels | geen | onder elk venster, met ruitrooster | 3205 |
| Deur as 9 | glazen deur | dubbele paneeldeur met glas, lichte tussendorpel, bovenlicht, vijf treden | 3205, GN8177 |
| Hoekgebouwen | trottoir en gevel op hetzelfde peil als de vleugels | 0,20 m hoger (`peil_m`) | 3205, 3207, F65726, GN8177 |
| Zonneschermen | links 3, rechts 2 | links 4 open, rechts 5 opgetrokken, zuidelijk hoekgebouw 3 open | F33007, F33035, GN8177, F33189 |

**De hoekgebouwen lagen 0,20 m te laag.** Dat verklaart WA17: niet het trottoir lag te hoog, maar het gebouw te laag. Gevel, dak, schoorstenen
en hoektorens van beide hoekgebouwen zijn als geheel omhoog gegaan. De ijkpunten zijn mee aangepast.

**Het boogveld is metselwerk, geen glas.** Doorsnede GH (3209) tekent het dicht, en op F65726 zijn de patronen te lezen: ruit, schuin, keper,
blokken en staand. Links zijn op GN8178 de assen 8 (blokken) en 9 (ruit) te lezen (B); van de andere assen en van het zuidelijke hoekgebouw is
geen foto leesbaar, daar zijn de patronen van rechts gebruikt (C).

**Nagekeken bij #53.** De liseen tussen de assen 8 en 9 van de linkervleugel stond 0,41 m te ver naar rechts: hij hoort op x -18,60 tot -18,18
(3205). De buitenste lisenen van die vleugel lopen tot -44,33 en vanaf -15,62.

**Bijgestuurd op de foto.** 3205 tekent de vensters op de assen 5, 6 en 7 rechts 0,1-0,2 m uit het stramien. Plattegrond 3203, F65726 en
GN8177 volgen het stramien; dat is aangehouden. Het noordelijke hoekgebouw staat op 3205 verticaal 0,9% opgerekt; de overlay is daarop gelezen.

**Hersteld onderweg.** Een kier van 0,12 m tussen de zijmuur van de hoekgebouwen en de vleugels, en een gat in de muur achter de torens.

**Lichte bouw voor de webversie.** `bouw.py` bouwde beide vleugels en hoekgebouwen in de webversie op vol detail. Ze staan nu in de lijst
`lichte_delen`; anders was de webversie op 242.649 driehoeken gekomen.

**Toets.** Modellijnen over 3205 (vleugels, risaliet, deur, hoekgebouwen beneden en boven) en 3207 (eindgevels, ingangen): binnen 0,03-0,05 m.
Modellijnen over F65726, GN8177 en F33189: vensters, kalven, banden, blokken en zonneschermen vallen op hun plaats. GN8177 staat als geheel
ca. 0,14 m verschoven door de camerastand. Pasproef van het interieur gelijk aan daarvoor (79 vlakken). Geen vlakken achterstevoren. Detail 0, 1
en 2 bouwen. Station 347.551 driehoeken (na #89: 329.903). Webversie 200.605 (was 198.288). Per venster ca. 590, web ca. 250; budget 1.500.
Een proefbak van het webmodel op lage kwaliteit slaagt. Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

**Wat nog niet klopt**
- Boogjesfries (F4, #53) en sierankers (F6, #55). De oude kroonlijst staat er nog en ligt op de foto's te hoog en te ver naar voren.
- Maaswerk in het middelste venster van de verdieping (A7.3, #50), de topgevels en de torens (#58, #59).
- De webversie zit nog rond de richtlijn van 200.000 driehoeken.
- De regenpijpbakken zijn rond; 3205 tekent ze hoekig.

### #53 · Boogjesfries onder de goot (Claude Code, 23-12-2026)

Onder alle goten van middenbouw, risaliet, vleugels, hoekgebouwen en perrongevel zit nu het fries van de tekening, in plaats van rechthoekige
blokjes met een steek van 0,42 m. Het is één bouwsteen (`bouwlib/fries.py`). De vorm staat in `[boogjesfries]` in `gebouw.toml`, de hoogten en
aantallen staan bij elk bouwdeel onder `fries`.

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Fries | rechthoekige blokjes van natuursteen voor de muur | spitse nissen van 0,12 m diep tussen de lisenen, met dammen die op een kraagje teruglopen en twee schuine stenen boven elke nis | 3205, 3209, F65727 |
| Boven de nissen | vlakke band | laag met koppen om en om, holle lijst van staande stenen | 3209, F65727, F65728 |
| Goot | gladde kast | met een ronde rand; op middenbouw en vleugels bekleed met twee rijen zeshoekige leien | 3209, F65727, GN8177, GN8178 |
| Dossier: bovenkant goot vleugels | 7,25 m | 7,72 m, nissen vanaf 6,67 m (de goot stond in het model al goed) | 3205, 3209 |
| Uitsteek van de goot | overal 0,30 m | middenbouw en hoekgebouwen 0,28 m (later 0,21 m, zie de aanvulling), risaliet 0,31 m, vleugels 0,16 m, perron 0,12 m | 3205, 3206, 3209 |
| Lisenen middenbouw bovenaan | 0,05 m uitstekend | 0,12 m, gelijk met de nissen | F65727 |
| Perrongevel | tandlijst langs de vleugels | fries over de volle lengte in 34 vakken, nissen vanaf 6,49 m, met de lisenen ertussen | 3206, F65728, F45949 |
| Bogen van de perrongevel | bijna halfrond, kruin 6,40 m | segmentboog, kruin 5,92 m: anders steken ze door het fries | F65728, F45949 |
| Band onder het fries van de vleugels | geen | lichte band, bovenkant 6,66 m | 3205, F65726 |

**Alles is baksteen.** De open vraag uit het dossier is beantwoord: op F65727 en F65728 lopen lagen en voegen door in nissen, dammen en holle
lijst. De "druppels" op 3205 zijn de kraagjes onder de dammen, met hun schaduw.

**Bijgestuurd op de foto.**
- Noordelijk hoekgebouw, voorgevel: zes nissen per vak (F65726); 3205 tekent er zeven.
- Bovenkant goot van de middenbouw: 13,20 m (3209 en F65727); 3205 tekent 13,26 m.
- Perrongevel: het fries zit 0,31 m lager dan op 3206 en heeft negen nissen per travee in plaats van acht. F65728 en F45949 zijn met de camera's
  van de perronkap (#28 tot #36) rechtgezet op het gevelvlak. Ze geven dezelfde hoogten op 0,02 m, en de lagen baksteen op de foto bevestigen
  de schaal. Op de hoogte van 3206 zou het fries 0,27 m in de goot van de kap steken (959-3221). Er is daar ook geen goot aan de muur: boven het
  holle profiel ligt een laag strekken.
- In beide zijkanten van het risaliet zit vlak boven de goot van de middenbouw een losse, smalle opening met spitse kop (F65727). GH tekent hem
  niet. Vermoedelijk loopt daar het water uit de killen door (C).

**Aannames (C).** De nissen in de zijgevels van de hoekgebouwen aan de kant van de vleugels: geen blad tekent ze. Aan het perron laten
de foto's x -42 tot 45 zien; bij de hoekgebouwen is dezelfde steek aangehouden.

**Perrongevel, alleen het fries.** De lisenen zijn doorgetrokken tot de plint, omdat het fries erop rust. Consoles, regenpijpen en de rest van
de benedenzone horen bij A9.1 (#47).

**Lichte bouw voor de webversie.** De perrongevel staat nu ook in `lichte_delen` in `bouw.py`. In de webversie heeft een nis een driehoekige
kop en vallen kraagjes, voegen en losse leien weg.

**Toets.** Modellijnen over 3205 (vleugels, middenbouw, hoekgebouwen), 3206 (perrongevel: plaats van de vakken), 3207 (eindgevels) en 3209 (GH): nissen, koppen,
holle lijst en goot liggen op de getekende lijnen, bij vleugels en eindgevels op lijndikte. Bij de middenbouw liggen de nissen tot
0,17 m naast 3205, omdat de penanten daar de plattegrond (3210) volgen; F65727 bevestigt die plaats. Over F65727, F65726, GN8177, F33189
en F45949 gelegd vallen de nissen op hun plaats. Geen vlakken achterstevoren. Detail 0, 1 en 2 bouwen. De torens uit #160 en #164 zitten in deze tak; het fries sluit erop
aan. Station 516.428 driehoeken, waarvan ongeveer 150.000 voor het fries met zijn losse stenen en leien. Webversie 208.176. Het fries zelf is daar
37 driehoeken per meter; budget 40. Ook getoetst in een proefbouw met de 39 open pull requests samen (23-12-2026, zonder #168), onder de kap uit #163.
Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

**Wat nog niet klopt**
- De webversie zit 8.176 driehoeken boven de richtlijn van 200.000. De proefbouw met alle open pull requests komt op 421.725, waarvan 214.130 in
  de perronzijde met de kappen, sporen en hekken.
- De traveeën aan het perron zijn op de foto's en op 959-3217 3,33 m, in het model 3,29 m. In de zuidvleugel ligt het fries daardoor in de lengte
  tot 0,5 m naast F65728 (A9.1, #47).
- Sierankers op de lisenen (F6, #55).

### #55 · Sierankers (Claude Code, 23-12-2026)

Op de lisenen zitten nu de smeedijzeren ankers van de tekening: 41 krulankers aan het plein, op de eindgevels en boven de perronkap, en 16
lierankers aan het perron. De vorm staat in `bouwlib/sierankers.py`, de maten in `[sieranker]` en de plaatsen bij elk bouwdeel onder `sierankers`.

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Vleugels aan het plein | geen; alleen twee eenvoudige ankers bij de postingang | op zes lisenen per vleugel en twee op het risaliet | 3205, F65726, GN8177 |
| Hoekgebouwen, voorgevel | geen | acht per gebouw, op twee hoogten | 3205, F65726 |
| Eindgevels | geen | zuid vier, noord een | 3207 |
| Perron, onder de kap | geen | zestien lierankers | 3206, F65728, F45949 |
| Hoekgebouwen boven de perronkap | geen | twee per gebouw | 3206 |

**Twee vormen.** Het dossier ging uit van een vorm. 3206 tekent aan het perron een ander anker, en F65728 en F45949 laten het van dichtbij
zien: een lier met spaken, haken onderaan, een ring en een punt die naar voren omkrult.

**Bijgestuurd op de foto.**
- Maat: 1,12 m hoog aan het plein (F65726) en 1,15 m aan het perron (F45949). De bladen tekenen 1,32 en 1,45 m.
- Hoogte aan de vleugels: midden op 6,22 m (F65726, GN8177), 3205 tekent 6,11 m. Op het risaliet 6,09 m.
- De punt van het perronanker steekt 0,1 m naar voren en lijkt op de foto daardoor hoger dan hij is. Met de punt in het model klopt de overlay.

**Aannames (C).** De lijn van de krullen in de lier, de dikte van het ijzer, de afstand tot de muur en de kleur.

**Toets.** Modellijnen over 3205, 3206, 3207, F65726, F65728 en F45949. Aan het perron vallen punt, voluten, haken en voet op F45949 binnen
ongeveer 0,01 m. Geen vlakken achterstevoren. Detail 0, 1 en 2 bouwen. De noordtoren (#170) zit in deze tak. Station 588.563 driehoeken, waarvan
ongeveer 63.000 voor de ankers. Webversie 213.344 (was 208.176): de ankers kosten 4.678, dat is 86 per krulanker en 72 per lieranker; budget 300.
Ook getoetst in een proefbouw met de 42 open pull requests samen (23-12-2026). Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

**Wat nog niet klopt**
- F65728 ligt in de lengte tot 0,5 m naast het model, door de traveemaat aan het perron (A9.1, #47).
- De webversie zit 13.344 driehoeken boven de richtlijn van 200.000. De proefbouw met alle open pull requests komt op 426.893.

### #59 · Noordtoren op de trapuitbouw (Claude Code, 23-12-2026)

De toren was rond vanaf de grond, met een tandlijst en spleetramen, en 1,3 m te hoog aan de dakvoet. Hij volgt nu 959-3207 (eindgevel), 959-3205 (voorgevel),
959-3206 (perronkant), 959-3203 (begane grond), 959-3208 (doorsnede NO) en 959-3204 (kapplan). Alleen RAN F65726 (1893-1894) laat hem helemaal zien. Met een
camera die op de speklagen van deze toren is geijkt, is die foto op 2 tot 3 cm te meten.

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Plaats | x 54,3, y 5,5 | x 54,52, y 5,69 | 3203, 3207, 3208, F65726 |
| Beneden | rond, 3,1 m | vierkante uitbouw van 3,34 m breed, 1,38 m uit de gevel, tot 6,44 m | 3203, 3207 |
| Vensters uitbouw | spleetramen | twee lichtspleten en twee smalle vensters | 3207, 3205, 3203, 3208 |
| Hoeken | geen | gemetselde halve piramiden met een lichte knop | 3205, 3206, 3207, F65726 |
| Verdieping | rond | achtkant met een smal venster in het voorvlak | 3207, 3208 |
| Achtkant naar rond | uitkraging op 16,3 m | schuinte met knoppen op de ribben, 10,83 tot 11,95 m | 3205, 3206, 3207 |
| Klokverdieping | geen | rond, 3,08 m, met drie vensters, twee nissen en een fries van kruisen | 3204, 3205, 3207, F65726 |
| Dakvoet | 17,2 m | 15,9 m, met een ronde donkere rand | F65726 |
| Bekroning | bol en krans naar 3207, met een schijf en een staaf | loden hals met ringen, haken, bol op 24,4 m en krans op 25,4 m | F65726 |
| Achter de toren | niets | leien zadel naar het dak | 3204 |

**De drie keuzes uit het issue.**
- *Rond of achtkant:* allebei. 3203 snijdt een vierkant blok met rechte hoeken; de "afgeronde hoeken" uit het dossier zijn nissen aan de binnenkant.
  3207 en 3208 tekenen de achtkant op de verdieping, 3204 de ronde klokverdieping.
- *Afzaten of uitkraging:* allebei. De afzaten gaan van vierkant naar achtkant (6,4 tot 8,1 m), de schuinte van achtkant naar rond (10,8 tot 12 m).
  De boogjesring op 3207 is de lijn waar de ronde muur door die schuinte steekt.
- *Dakvoet:* 15,9 m. De 16,7 en 16,8 m van 3205 waren vanaf een andere grondlijn gemeten. Met de speklagen als maat geven 3205 en 3207 allebei 16,0 m.

**Bijgestuurd naar F65726.**
- De bekroning zit een meter hoger dan op 3205 en 3207, met een geringde loden hals, zoals bij de zuidtoren (WA25). De leien spits is boven 17,5 m zoals
  getekend, op 0,04 m na. De dakvoet ligt 0,1 m lager en zwenkt 0,1 m minder uit.
- De klokverdieping heeft naast het dak geen korte nis (3205 wel). Het pleinvenster is dicht, met een roede op 13,7 m; bij de zuidtoren kijk je er
  op F65722 doorheen. Naast het venster zit een rond gaatje van ca. 0,1 m, dat ook op 3204 staat (WA24).
- Het trapsgewijze lood dat 3205 langs het dak tekent, is op de foto niet te zien. Het is weggelaten.

**Niet naar F65726.** Het smalle venster aan de pleinkant van de uitbouw ontbreekt nog op de foto. 3205 tekent het met weggekraste lijnen eronder, en dat blad
is in september 1926 bijgewerkt. Het hoort dus bij het peiljaar en is gebouwd (WA23).

**Aannames.** De lichtspleet aan de perronkant staat op 3203 en 3208, niet op 3206 (B). Het zadel achter de toren staat op 3204, niet op 3208 (C). De nis
aan de perronkant naast het dak is weggelaten, omdat die aan de pleinkant ook ontbreekt (C). Glas in de drie klokvensters (C): de foto laat alleen zien dat
het pleinvenster dicht is.

**Toets.** Modellijnen over 3207 en 3205: van de grond tot de klokverdieping ligt alles op lijndikte, op de bekende rek van de bladen na (tot 0,1 m). De
plattegrond ligt op 3203. Alleen de boogvormige snijlijn onder de klokverdieping loopt op beide bladen 0,2 tot 0,3 m lager door. Dat past niet bij de
schuinte die dezelfde bladen in silhouet tekenen; op F65722 (zuidtoren, zelfde vorm) ligt het laagste punt op ca. 11,35 m, in het model op 11,4 m. Op 3206
valt de toren samen als je het noordeinde van dat blad 0,15 m opzij en 0,1 m omhoog schuift; de speklagen van het hoekgebouw hebben daar dezelfde afwijking.
Op 3204 (1:200) staat de toren ca. 0,2 m dichter tegen het gebouw; 3203, 3205 en de foto zijn aangehouden. Naast F65726 vallen vensters, banden, fries,
rand, spits, bol en krans binnen enkele pixels samen. Pasproef van het interieur geslaagd. Detailniveau 0, 1 en 2 bouwen. Vol detail: het station komt op
363.553 driehoeken (na #58: 353.578).

**Webversie: eerdere cijfers rechtgezet.** De webcijfers in de eerdere rondes van A (tot 199.573) zijn niet met de richtlijn van 200.000 te vergelijken. Ze
tellen alleen het station, alsof elk bouwdeel licht wordt gebouwd, zonder plein en zonder spiegelbeeld. De richtlijn telt alles op het scherm. Bovendien
bouwde `bouw.py` alleen luifel, middenbouw, middenrisaliet en stoffering licht; de vleugels, de hoekgebouwen en de traptoren gingen op vol detail mee. Die
staan nu ook in de lijst (PR #165 heeft dezelfde regel, zonder de traptoren). Gemeten met een proefbak op lage kwaliteit:

| Stand | Driehoeken op het scherm |
|---|---|
| `main`, zonder de taken van A | 249.827 |
| na #58, met de oude lijst | 371.117 |
| na #59, met de nieuwe lijst | 298.551 |

`main` zat dus al boven de richtlijn, en de taken van A voegen er 48.724 aan toe. De toren zelf telt licht gebouwd 4.016 driehoeken, met spits en bekroning
(budget 12.000 zonder spits). Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

**Ook gewijzigd.** `zuidtoren.py` en `traptoren.py`: een paar maten zijn instelbaar, zodat de noordtoren dezelfde bouwstenen kan gebruiken. `spits.py`: profiel
en rand van deze spits, en de oude bekroning is weg. `station.py`: geeft de torens een paar maten van het gebouw mee. Zuid- en traptoren zijn gelijk gebleven,
op elk detailniveau; dat is vergeleken.

**Wat nog niet klopt**
- Het kozijn in het pleinvenster van de klokverdieping is op F65726 licht. In het model is het donker, zoals de andere kozijnen.
- Waar het ronde gaatje voor dient, is niet bekend. Op 3204 zit het 20 graden naast het venster, op de foto 31.
- Op 3207 loopt rechts naast de toren een smalle strook van de plint tot 14,65 m. Op 3206 en F65726 is die niet te vinden. Niet gebouwd.
- De plint volgt die van het hoekgebouw en ligt ca. 0,05 m hoger dan op 3207.
- De goot en het fries van het hoekgebouw (F4, #53) steken op F65726 rechts 0,2 tot 0,3 m minder ver uit dan in het model.

### #50 · Maaswerkvensters van de hoekgebouwen (Claude Code, 23-12-2026)

Het middelste venster op de verdieping was in beide hoekgebouwen een gewoon segmentboogvenster. Het volgt nu 959-3205: een hogere boog, met daarin drie
kleine rondbogen achter vier kolommetjes. RAN F65726 (1893-1894, noord) en F65722 (zuid, in de zon) laten de uitvoering zien, F33189 de stand van 1935.

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Boog | segmentboog met glas tot in de top | 1,74 m breed, geboorte 11,38 m, kruin 11,89 m, met een rollaag van losse stenen en drie lichte blokken | 3205, F65726 |
| Boven het kozijn | glas | drie dichte lancetten met lichte sluitstenen, vier donkere kolommetjes met voetblok en een taps toelopende lichte steen | 3205, F65726, F65722 |
| Onder de lancetten | kalf | lichte dorpel op een geprofileerde, donkere latei | 3205, F65726, F33189 |
| Raam | twee delen met een kalf | vier ruiten, 7,24 tot 9,98 m, in een licht kozijn | 3205, F65726 |
| Dagkant | recht | in vier stappen; speklagen en boogstenen lopen erin door | 3205, F65726 |
| Borstwering | sponning | schuin, in zes donkere lagen, met twee lichte blokken boven elkaar | 3205, F65726, F65722 |

**De lancetten zijn blind.** Het issue noemt drie vensters. Op F65722 valt de schaduw van de boog en de kolommetjes op een matte wand vlak erachter, en
doorsnede NO (3208) legt daar het plafond (10,2 m) en de zoldervloer (10,7 m). Er zit dus metselwerk in, geen glas.

**De boog is geen halve cirkel.** 3205 tekent een flauwe boog, 0,51 m hoog op 1,74 m breed. Alleen de drie kleine bogen zijn rond.

**De diepte komt uit schaduwen.** De verhouding tussen schaduw en diepte is geijkt op de lisenen, die 0,12 m uitsteken: de achterwand ligt 0,35 m achter het
gevelvlak en 0,16 m achter de kolommetjes. Op F65722 komt de zon van links, op F65726 van rechts; op beide foto's valt de schaduw van elk kolommetje ca.
0,2 m opzij. In een render met de zon van F65722 ligt die schaduw op 0,03 tot 0,05 m op dezelfde plek (de foto heeft hier ca. 50 px/m).

**Kleuren naar de foto's.** De kolommetjes zijn op beide foto's donkerder dan het metselwerk erachter, ook in de zon; ze hebben de donkere steen van de
borstwering gekregen. De rollaag is op F65726 donkerder dan de muur (160 tegen 181) en ligt in kleur tussen gevelsteen en borstwering in. De latei is even
donker als de ramen, ook in 1935 (F33189). De steensoorten zelf zijn niet te lezen (C).

**Een gat met staafjes** onder in het middelste lancet staat niet op 3205, wel op F65726 en F65722, aan beide hoekgebouwen (WA26). Het ligt precies tussen
plafond en zoldervloer; vermoedelijk is het een ventilatieopening (C).

**Code.** Nieuw is `bouwlib/maaswerk.py`. `bouwlib/vensters.py` (#49) kan nu speklagen door de hele dagkant laten lopen en een boog uit losse stenen bouwen;
de andere venstertypen zijn op elk detailniveau exact gelijk gebleven, dat is vergeleken. `veldgevel()` in `bouwlib/hoekgevel.py` heeft de losse sponning voor
dit venster niet meer nodig. Het zonnescherm voor dit venster hangt nu aan het middenvak, dat 0,12 m naar voren ligt. De branch van #49 (PR #165) is in deze
branch samengevoegd.

**Toets.** Modellijnen over 3205: zuid binnen 0,02-0,03 m. Het noordelijke venster staat op het blad 0,03-0,04 m naar rechts, net als de lisenen ernaast; F65726
volgt het stramien en het model ook. Naast F65726 en F65722 vallen boog, blokken, lancetten, dorpel en borstwering op hun plaats; die foto's staan 0,2 m lager
dan de render, omdat hun camera's zijn geijkt voordat de hoekgebouwen omhoog gingen (#49). De camera van F33189 liep hier tot 0,27 m uit de pas. Hij is
opnieuw geijkt op speklagen, sluitstenen en aanzetstenen van dit hoekgebouw. De voetblokjes van de kolommetjes, die niet meetelden bij het ijken, komen
daarmee langs de gevel op 0,02 m uit en in de hoogte op 0,1 m (de foto heeft hier ca. 28 px/m). Geen gaten; geen nieuwe dubbele vlakken.
Pasproef van het interieur gelijk (79 vlakken). Detail 0, 1 en 2 en de webversie bouwen. Per venster ca. 1.850 driehoeken, web 544; budget 3.000.
Proefbak van het webmodel op lage kwaliteit: 304.575 driehoeken op het scherm (na #59: 298.551; het grootste deel van het verschil komt uit #49). Het
webmodel in `voorbeeld/` is niet opnieuw gebakken.

**Wat nog niet klopt**
- De andere vensters (F1) hebben op F65726 dezelfde donkere rollaag van losse stenen. In het model is die nog zo licht als de muur.
- De boogjesfries erboven (F4, #53) heeft op 3205 acht boogjes, het model zeven, ca. 0,1 m hoger. Hersteld in de aanvulling op #53.
- De borstwering heeft in het model alleen liggende naden, zoals op 3205. Op F65722 lijken er in dit venster ook staande naden te zitten, ca. 0,06 m uit
  elkaar. Dat is op de grens van wat de foto kan tonen (ca. 50 px/m), en bij de vensters ernaast is het niet te zien. Niet gebouwd.
- Het kalf van het raam staat op 3205 en F65726; op F65722 is het niet te zien. Gebouwd.
- In het zuiden heeft het venster rond 1892 een lambrekijn met geschulpte rand. Voor het peiljaar is het open zonnescherm van F33189 aangehouden.

### #28 · Hoge kap van het hoofdperron (Claude Code, 22-12-2026)

De glazen boog op palen is vervangen door de geklonken kap van bestek 1034: elf vakwerkspanten met knie, kast en voet,
trekstangen met spanslot, vier gordingen, koppelstrippen, de kokergording langs de gevel, golfplaat en goten. De kap stond
1,25 m te hoog, omdat de hoogten op 959-3221 vanaf de spoorstaaf tellen en niet vanaf het perron. `perronzijde()` in
`station.py` is gesplitst: alles aan de perronkant staat nu in `bouwlib/perron/`, met een bestand per onderdeel.

| Gegeven | Was | Nu | Bron | Betr. |
|---|---|---|---|---|
| Spanten | om de 8,07 m | elf, om de 10,00 m | 959-3224-1 scan 13, 20, 24 | A |
| Aanzet en top (z) | 8,50 en 11,18 | 7,25 en 9,93 | 959-3221 FF | A, peil C |
| Halve overspanning | - | 6,30 m, straal 9,110 en 8,710 | scan 05 | A |
| Dak | glas in de top | golfplaat, geen glas | FF, RAN F65728, F45949 | A |

**Anders dan het issue vraagt.** Het issue noemt 22 spanten om de 5,00 m. Op volle resolutie staat er op drie bladen 10.00
Meter, en op de foto's staat er tussen twee kolommen geen spant. Er zijn er dus elf. Ook de overspanning (6,39) was verkeerd
gelezen: er staat 6,30 Meter. Beslispunt 0.1.7 is hiermee beantwoord; 0.1.4 (peil) is gevolgd zoals het in het issue staat.

**Toets.** De lijnen van het model zijn over de detailbladen (1:5) gelegd: gemiddeld 1,0 tot 3,7 mm ernaast, hoogstens 9,4 mm,
en de scans zijn zelf al een paar millimeter krom. Doorsnede FF (1:50) ligt op 25 px/m op het blad, op twee kleine dingen na:
FF tekent de hangstang aan de gevel ca. 60 mm en de dakrand aan de spoorkant ca. 45 mm anders dan de detailbladen. Op drie
foto's liggen de spanten, gordingen, stangen en voeten op hun plek: 154648 op 1,8 px, F65728 op 8,0 px en F45949 op 7,1 px
(op de spanten hoogstens 0,10 m).

**Fout die de foto's lieten zien.** Tussen de kokergording en het dak lag eerst een doorlopende balk, naar de streep op FF. Op
F65728 en F45949 is die strook open, met losse stoelen, een hoekstaalregel en geklonken stijlen. En een tweede: de camera van
F45949 was eerst alleen op de gevelkant geijkt. Alles leek te passen, maar aan de spoorkant zat er 0,3 m naast. Met de kolom
erbij klopt het aan beide kanten.

**Nieuwe bronnen.** RAN F65728 (1894), F45949 (1895), GN166 en D612 (februari 1944), F11312 (1960), HUA 154650 (1945), een foto van
Van der Grinten (F78537, 1969) en een van Loeffen (1989). Wat erop te zien is van gevel, deuren, borden, hek en kolommen staat in
`boom/0_algemeen/0.2.7_perronfotos.md`. De foto's van na het bombardement zijn niet voor maten gebruikt.

**Afwijkingen en open punten.** Klinknagels zijn niet gebouwd. De golven van het dak zitten in het materiaal, niet in de vorm.
Hoogte van de koppelstrippen en de golfdiepte zijn geschat (C). De kap eindigt op x 54,557, het bestelgoederengebouw begint in het model
op 55,10 (#64). De kolommen zijn nog gladde palen (#31). Tot de lichtband (#29) en de lage kap (#30) er zijn, is de spoorkant open.

**Grootte.** 59.548 driehoeken, met 88 plaatsingen van dertien vormen; het dak, de goten en de koker komen daar met ca. 800 bij.
Het budget was 60.000. In het webmodel telt de hele kap 8.700: 258.539 driehoeken, `main` 249.827. De lichte versie van de
three.js-kijker zit in een proef op 0,56 van de 0,65 miljoen driehoeken. Bouwen duurt 31 s.

**Nagekomen: de camera van 154648 stond een vak te ver naar het zuiden.** Alle vakken van de hal zijn gelijk, dus de foto
paste ook met de verkeerde spanten, op 1,3 px. De eindmuur aan de noordkant is het enige punt dat zegt welk vak het is. Blad
959-3213 tekent hem met vier bogen, 2,91 m hart op hart. Met de camera 10 m verder naar het noorden ligt de muur op 1 px, bij
de oude telling op 11 px en bij een vak verder op 16 px. Voor F65728 en F45949 klopte de telling. De vensters van de eindmuur zijn
nu vaste ijkpunten (`kap.eindvenster_1` tot `_4`) voor alle drie de camera's. Aan het model is niets veranderd.

### #60 · Speklagen, boogstenen en blokken (Claude Code, 23-12-2026)

**Gedaan.** Het patroon van baksteen en lichte steen ligt nu op alle gevels zoals op 959-3205 en 959-3206, in het vlak van de muur.

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Banden | staken 25 tot 30 mm uit | liggen in het vlak van de gevel en lopen de dagkanten in | F65727, F65728 |
| Bogen | om en om licht en donker | staande baksteen, steen voor steen, met drie lichte blokken; de stenen zijn donkerder dan de muur | 3205, 3206, F65727, F65726, F65728 |
| Naast boog en dorpel | blokken om en om langs de hele stijl | een licht blok bij de aanzet en een bij de dorpel | 3205, 3206 |
| Dakhuizen van vleugels en hoekgebouwen | vaste stap van 0,85 m | zes gemeten banden per dakhuis, ook achter in de nissen | 3205, 3206, F65727 |
| Perrongevel | vaste stap | vijf gemeten banden, plint van metselwerk met waterslag, lisenen met een brede voet | F65728, F45949, 3206 |
| Plint middenbouw en perron | effen hardsteen tot 1,0 m | metselwerk met een lichte waterslag tot 1,5 m | 3205, F65727, F65728 |
| Gekoppelde vensters van de hal | een rondboog met een middenstijl | twee lichten onder een ontlastingsboog, met een gemetseld zuiltje | 3205, F65727 |
| Vensters boven de perronkap | rondbogen | als aan het plein; bij de hoekgebouwen twee vensters met een strek en een met een boogveld | 3206 |
| Rand van het ronde venster | hardstenen ringen | rollaag met lichte blokken | F65727 |
| Zuiltjes in de topgevel | vierkant | rond, met de banden eromheen | F65727 |

**De vraag uit het issue.** De banden liggen niet op een vaste stap. Elk bouwdeel heeft eigen hoogten; de afstand wisselt van 0,63 tot 1,25 m. Alle
hoogten staan in het dossier. De stap van 0,85 m uit het issue klopt alleen ongeveer als gemiddelde.

**Bijgestuurd naar de foto's.**
- Onder de perronkap volgen banden en bogen F65728 en F45949. 959-3206 tekent ze 0,12 tot 0,18 m hoger.
- Boven de perronkap lopen de banden door vanaf de voorgevel. Het blad van de perrongevel ligt 0,15 tot 0,2 m lager dan dat van de voorgevel.
- De bogen van de dakhuizen op de vleugels blijven op de hoogte van de foto's (A5, A6); 3205 tekent ze hoger.

**Aannames (C).** De steensoort van de lichte steen, de diepte van de stappen in de dagkant van de halvensters (0,07 en 0,14 m), de voorsprong van de
lisenen op het perronrisaliet (0,12 m) en de vorm van de bladknop onder het ronde venster.

**Samengevoegd met #50 (PR #173).** Het maaswerkvenster had al losse stenen in de boog. Dat venster is gehouden zoals het daar gebouwd is; blokken en stenen
liggen nu even diep als bij de andere vensters. De donkere kleur `rollaag` van dat venster geldt nu voor alle bogen: op F65727, F65726 en F65728 zijn de
staande stenen overal donkerder dan de muur ernaast, aan het perron ook aan de onderkant van de boog.

**Twee fouten hersteld die er al zaten.** In `postingang.py` wezen vier onderkanten van bogen naar binnen; de webkijker tekent zulke vlakken niet. De ankers
van F6 naast het middenvenster boven de perronkap staan nu symmetrisch om het dakhuis, 0,14 tot 0,31 m anders dan op het blad; anders zaten ze half achter
de lisenen.

**Toets.** Modellijnen over 959-3205 en 959-3206: banden, blokken, bogen en lisenen liggen op lijndikte, op de verschillen hierboven na. Naast F65727, F65726
en F65728 vallen banden, blokken en zuiltjes samen. Nieuwe vlakken die samenvielen of achterstevoren stonden zijn opgezocht en hersteld; wat overblijft zat
er al, of zit binnen het metselwerk. Detail 0, 1 en 2 bouwen. Volledig model 641.563 driehoeken (na #55: 588.563; #50 zit nu ook in deze tak). Webversie
210.998 (na #55: 213.344): F8 voegt daar niets toe. Een proefbak van het webmodel op lage kwaliteit slaagt; die is gemaakt voor het samenvoegen met #50.
Ook getoetst in een proefbouw met alle open pull requests samen (23-12-2026). Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

**Wat nog niet klopt**
- De buitenste penanten van het perronrisaliet verspringen op 959-3206 op ca. 8,0 tot 8,3 m en 11,7 tot 12,3 m. Dat zit niet in het model.
- De schuine deklijst van de topgevel aan het plein is op F65727 helemaal licht. Het model heeft baksteen met lichte stukken (A2.2).
- De klimmende nissen in de topgevel lijken op F65727 ondieper dan de 0,2 m van het model.
- Boogvelden en bovenlichten van de perrondeuren horen bij #47.
- In de webversie zijn de stenen tussen de blokken gewone muur. Losse stenen of een donkere strook kosten daar te veel driehoeken.

### #47 · Perrongevel, benedenzone (Claude Code, 23-12-2026)

Onder de perronkap staat op `main` een arcade van gelijke openingen met bijna halfronde bogen; #60 maakte daar segmentbogen met blokken van. De gevel volgt nu 959-3206 en de plattegrond van de hal (959-3210),
met de hoogten en profielen van RAN F65728 (1894) en F45949 (1895). Het dossier kende die foto's nog niet; ze zijn na het eerste onderzoek gevonden.

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Vakmaat | 3,29 m | 3,33 m, een derde van de afstand tussen de kapspanten | 959-3224-1, 959-3217, beide foto's |
| Muur en lisenen | muur waar de voorkant van de lisenen hoort, lisenen er 0,12 m vóór | alles 0,12 m terug: de lisenen sluiten aan op de kapspanten; ze zijn 0,435 m breed | 959-3209 (GH), beide foto's |
| Deuren in de vleugels | 3,4 m hoog, glas met één kalf | dubbele deur met ruiten in drie rijen en vier panelen, daarboven drie ruiten in een licht kozijn | 959-3206, beide foto's |
| Bogen | 1,75 m breed, pijl 0,8 m (#60: 0,42 m) | segmentboog van 1,91 m breed, met lichte blokken, staande stenen en een kraal om de opening | 959-3206, beide foto's |
| Boogvelden | glas | siermetselwerk in vijf patronen | beide foto's |
| Hal | negen gelijke deuren | zeven deuren met schuine bovenhoeken en twee vensters met een rond rooster, met getoogde lichten van glas-in-lood | 959-3206, 959-3210, F45949 |
| Plint | twee banden | metselwerk met een schuine natuurstenen kop, die om de lisenen heen loopt | beide foto's |
| Dorpels | geen | lichte steen onder elke deur | F45949, F65728 |
| Regenpijpen | geen | vijf, met vergaarbak en kragen | 959-3206, F45949 |

**De hoogten komen van de foto's, en het perron ligt nu op 0,60 m.** In de eerste ronde stonden gevel en perron 0,2 m te dicht bij elkaar. Dat kwam door
twee dingen. De camera's van F65728 en F45949 waren geijkt op een vroegere versie van de kap; met de camera's uit #27 (PR #181) ligt de hele gevel
0,06 m (kruin van de boog) tot 0,10 m (plint) hoger. Dat die camera's beter zijn, blijkt uit de natuurstenen plaat onder de kapspanten: 959-3206 tekent
de onderkant op 3,85 m in het model, met de nieuwe camera's valt hij daar ook, met de oude 0,1 m te laag. En het perron lag op 0,70 m, terwijl beide
foto's 0,58 en 0,61 m geven. `perron_hoogte_m` is nu 0,60.

| Boven het perron | 959-3206 (gemiddeld) | Model |
|---|---|---|
| Laagste band, onderkant | 1,61 m | 1,56 m |
| Bovenste band, onderkant | 4,89 m | 4,85 m |
| Kruin van de boog, buitenrand | 5,75 m | 5,59 m |
| Voet van het fries | 6,16 m | 5,98 m |

De banden kloppen dus met het blad; boog en fries zijn ca. 0,16 m lager gebouwd (WA27). De tekst bij commit cfa7ac4 zegt dat ook de bogen met het blad
kloppen; dat was een vergelijking van twee verschillende lijnen en is fout. Het model zelf volgt de foto's. Het fries en de sierankers zijn 0,09 en 0,10 m mee omhoog gegaan. Doorsnede GH (959-3209) leek het perron 0,39 m boven het plein te tekenen, maar dat blad ligt
ruim 1 graad scheef. Rechtgezet geeft het ca. 0,70 m, net als de maatcijfers op 959-3202 en 959-3221 (+1,25). Het bewijs voor een lager perron is dus alleen de
foto, en daarom is de hoogte B. De perronvloer zelf en de sporen horen bij hoofddeel C.

**959-3206 is ruim 1% te kort.** Het blad meet 3,29 m per vak. De maatcijfers van de kap (10,00 m tussen de spanten), 959-3217 en de lisenen op beide foto's
geven 3,33 m. Legt men blad en model op het midden van het gebouw, dan loopt het verschil naar de uiteinden op tot 0,6 m; legt men ze op de spanten, dan
vallen deuren, lisenen en regenpijpen op hun plaats (WA29). De voorgevel staat nog op 3,29 m; daar is in deze taak niets aan veranderd.

**De hal is symmetrisch gemaakt** naar 959-3210. De twee vensters staan op geen foto leesbaar; ze volgen 959-3206, met de hoogten 0,13 m verlaagd zoals bij de
deur ernaast.

**Rode sierstenen.** In de vleugels zijn de staande stenen van de boog, de kraal en een vertande rand naast de opening van rode steen (WA32). De kleur komt van
twee kleurenfoto's van het bewaarde deel van deze gevel (Wikimedia Commons: FakirNL 2020, Willem Nabuurs 2011). Op F65728 en F45949 zijn dezelfde stenen
donkerder dan de muur: de glasplaat van toen zag geen rood. In de hal staat de vertanding niet, want naast de deur op 13,42 heeft de rand op F45949
dezelfde toon als de muur. De kraal is ronder gemaakt en heeft voegen.

**Siermetselwerk.** Negen vakken zijn op de foto's te lezen; de andere zestien herhalen die reeks (C).

**Code.** Nieuw is `bouwlib/perrongevel.py`; `perronzijde()` roept het aan. Buiten de bestanden van het issue is op twee plaatsen iets veranderd. De
zijmuren van de middenbouw in `station.py` liepen door tot voor de nieuwe muur en stoppen nu erachter. In `materialen.py` gaf blank glas van dichtbij fijne
ringen, omdat het ruisveld per ruit verschoof terwijl die waarde vloeiend verloopt; die verschuiving is voor blank glas weg. Dat raakt alle blanke ruiten.


**Toets.** Modellijnen over 959-3206, F45949 en F65728, en renders vanaf de camera's van beide foto's ernaast, rechtgezet op het gevelvlak: banden, plint,
boog, fries en perron vallen binnen 0,02 tot 0,03 m op beide foto's. Pasproef van het interieur geslaagd. Detailniveau 0, 1 en 2 bouwen. Een test met 1,2 miljoen
stralen vindt op detail 0 geen kieren, op detail 1 en 2 losse treffers (11 en 9), hoogstens twee per opening. De andere bouwdelen zijn gelijk gebleven, op
`middenbouw` na: de zijmuren (zie Code) hebben nu ook onder de goot de speklaag op 6,98 m, die eerst op de naad wegviel. Het station telt in de
webversie 273.482 driehoeken (was 264.498; budget 20.000 extra). Een proefbak van de webversie op lage kwaliteit slaagt: 351.399 driehoeken op het
scherm, met de perronkap (#28) en F8 (#60) erbij. Dat is ruim boven de richtlijn van 200.000, die eerder al was overschreden. Het webmodel in
`voorbeeld/` is niet opnieuw gebakken.

**Wat nog niet klopt**
- De camera's van F65728 en F45949 op deze branch zijn nog de oude; de nieuwe komen mee met PR #181. Tot die is samengevoegd ligt een render vanaf die
  standpunten 0,06 tot 0,10 m naast de foto.
- De vloer binnen ligt op 0,75 m, 0,15 m boven het perron. GH en F45949 geven daar ca. 0,04 m. Die vloer hoort bij hoofddeel B en is niet gewijzigd.
- De muur is op de kleurenfoto's paarsbruin, donkerder en minder rood dan `baksteen` in het model (WA33). Die kleur geldt voor het hele station en is niet
  gewijzigd.
- Elke kraagsteen van het boogjesfries is een ander kopje, met rode boogjes (Commons, 2020). Dat hoort bij F4 en is niet gebouwd.
- De leeuwenconsoles onder de kapspanten ontbreken; die horen bij C1.2 (#27).
- De borden, de leiding naar het bord AFGIFTE BAGAGE (WA30) en het paaltje op het perron (WA31) zijn niet gebouwd. Alle deuren zijn dicht.
- De perronvloer is nog een effen vlak en onder de kap is het in de render veel donkerder dan op de foto's.
- Van deze gevel is geen foto uit 1935-1939 gevonden. Het model laat de toestand van 1894-1895 zien.

**Correctie op #87.** Daar staat dat de twee rechter dakkapellen op GN8177 0,3 en 0,45 m verder naar rechts staan dan in het model. Dat kwam door de camera.
Met een camera die op de rechtervleugel is geijkt, staat de ene op 0,1 m van het model en de meest rechtse 0,2 m verder naar links, dezelfde kant op als
op kapplan 959-3204. Het model volgt 959-3205 en blijft zoals het was.

## A9.2 Borden aan de perrongevel, #184 (Claude Opus 5.6, 23-12-2026)

**Gedaan.** Vier borden haaks op de gevel, op de lisenen 11,94, 18,33, 28,33 en 38,33: een witte plaat in een open ijzeren raam, naar HUA-beeldbank
154648 (1918-1923). Nieuw is `bouwlib/perronborden.py`; `perronzijde()` roept het aan. De maten staan onder `[bouwdeel.perronborden]`.

**Keuze.** Voor 1935-1939 is geen bord bewezen. Gevolgd is het voorstel uit #184: de jongste toestand met een bron, alleen waar die te zien is. De
borden van 1894-1895 zijn aan de noordkant aantoonbaar vervangen. De zuidkant staat niet op de foto en is leeg gelaten.

**Opschriften naar de plattegrond.** Op de foto zijn ze niet te lezen. Op 959-3203 liggen alle zeven borden van 1894-1895 bij de ruimte die het blad daar
noemt; dezelfde regel geeft voor de vier nieuwe BAGAGE, TELEGRAAF, STATIONSCHEF en CONDUCTEURS. STATIONSCHEF hangt op de muur tussen de gang naar de
kamer van de Chef en de Souschefs. De tekst zelf en de letterstijl zijn C.

**Opnieuw gemeten.** #47 heeft de gevel 0,06 tot 0,10 m verhoogd, en de camera van 154648 is in PR #181 verbeterd. Met die camera zijn de borden opnieuw
gemeten. In de donkere delen zijn nu ook de openingen, de gaatjes en de knop te tellen.

**Toets.** Modellijnen over 154648, met de camera uit PR #181: plaat, openingen, gaatjes, knop en punt van de borden vallen op de foto, meest binnen 2
pixels (ca. 0,02 m bij het eerste en 0,05 m bij het vierde bord). Detailniveau 0, 1 en 2 bouwen. Webversie 2.636 driehoeken (budget 3.000).

**Wat nog niet klopt**
- `HUA154648` in `gebouw.toml` heeft op deze branch nog de oude camera. Tot PR #181 is samengevoegd ligt een render vanaf dat standpunt een paar pixels naast de foto.
- De bovenkant van het raam valt op de foto weg in het donker en is gespiegeld naar de onderkant (C).
- Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

### Tweede ronde: twee borden aan de zuidkant (Claude Opus 5.6, 23-12-2026)

**Gedaan.** Op verzoek van de gebruiker hangen RESTAURATIE (−38,33) en WACHTKAMER (−28,33) er nu ook, in de vorm van de noordelijke borden. Plaats en ruimte
volgen F65728 (1894) en 959-3203; restauratie en wachtkamer waren in 1936 en 1939 in gebruik (0.2.8). Van de zuidkant is geen foto na 1894 met deze borden,
dus de vorm is daar een aanname (C). DAMESSALON en UITGANG zijn niet gebouwd.

**Webversie.** Zes borden tellen 2.992 driehoeken (budget 3.000). Daarvoor vervallen in de webversie de gaatjes en de knoppen. Het volle model houdt die.
De telling van 2.636 hierboven gold voor vier borden.

### Derde ronde: nagemeten, nieuwe letters en de zuidkant (Claude Opus 5.6, 24-12-2026)

**Correctie.** Op HUA 154648 zijn drie van de vier platen leeg (11,94, 18,33 en 28,33), en op de vierde (38,33) staan twee korte regels die niet te lezen
zijn. De eerdere rondes noemden alles "onleesbaar"; dat was te zwak. De tekst op de noordelijke borden wijkt dus af van de foto. Die keuze ligt bij de gebruiker.

**Letters.** Vorm en verhouding volgen nu GEEN TOEGANG op GN11218 (1935), de scherpste bron uit het peiljaar. De streek hangt aan de hoogte van de letter en niet
meer aan de breedte. Daardoor zijn korte en lange woorden even zwaar.

**Zuidkant.** De gebruiker koos de vorm van 1918-1923. RESTAURATIE en WACHTKAMER hebben nu de tweede regel van 1894, 1E EN 2E KLASSE, en UITGANG is erbij gekomen
op -11,94. Voor de plaats van de uitgang: PGNC 20-9-1939 en de borden GEEN TOEGANG in de pleindeuren aan dezelfde kant (0.2.8).

**Webversie.** Zeven borden tellen 3.280 driehoeken, 280 boven het budget van 3.000 dat voor minder tekst was bedoeld. De hele perronzijde telt er ruim 229.000. In de
webversie vervallen ook de schuine hoekjes van de letters en de smalle openingen boven de gaatjes.

### Vierde ronde: de teksten aan de noordkant (Claude Opus 5.6, 24-12-2026)

De gebruiker koos: AFGIFTE / BAGAGE, TELEGRAAF en STATIONSCHEF, zoals op de borden van 1895 (F45949), en een lege plaat op 38,33. CONDUCTEURS is vervallen: in
1895 hing daar geen bord, en op HUA 154648 staan er twee korte regels die niet te lezen zijn. De tekst op de eerste drie wijkt af van die foto, waar ze leeg
zijn (C). Een lege tekst in `borden` geeft voortaan een lege plaat.

Toets: detail 0, 1 en 2 bouwen, en de vier borden zijn gerenderd vanaf het zuiden. De zeven borden tellen nu 9.698 driehoeken, in de webversie 3.198.

### #167 · Lichten onder de luifel, klok en middenvenster (Claude Code, 23-12-2026)

Van binnen (F33161) steken er boven het tochtportaal drie lichten met boogjes uit, en zitten klok en middenvenster samen in één opening. In het model
eindigden de openingen onder de luifel op 4,65 m, met blinde muur erboven, en stond er een gemetselde boog tussen klok en venster. Van buiten viel dat niet
op, want de luifel verbergt juist die hoogte.

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Lichten boven de drie ingangen en de deuren op ±10,2 | een laag, recht bovenlicht tot 4,65 m | drie lichten met boogjes, de zijlichten tot 5,67 m en het midden tot 5,92 m | F33161, 959-3205, GN11218 |
| Lichten in de andere vier openingen | een recht venster | twee lichten tot 5,73 m, bij de vensters ook twee eronder | F33161, 959-3205 |
| Boog erboven | geen, of te laag | getrapte dagkant met segmentboog, geboorte op 5,74 m | 959-3210, 959-3206 |
| Dorpel en latei | plat | lichte dorpel die schuin afloopt, holle lijst en een vlakke latei | 959-3205, GN11218 |
| Deuropening | 2,75 m boven de vloer | 2,87 m, dus 3,62 m boven het trottoir | 959-3205 (3,62), GN11218 (3,60-3,66) |
| Plaats van de zijopeningen | −13,6 / −10,4 / −7,2 / 7,1 / 10,2 / 13,3 | −13,32 / −10,2 / −7,13 / 7,13 / 10,2 / 13,32 | 959-3210, 959-3205, 959-3211 |
| Speklagen | niet onder en achter de luifel | ook op 4,83, 5,65 en 6,43 m | 959-3205, GN11218; de bovenste afgeleid |
| Klok | glas 1,90 m, ring 0,20 m | glas 2,00 m, ring 0,15 m (buitenmaat gelijk) | 959-3205, F65727, F33161 |
| Middenvenster | eigen boog onder de klok, 0,1 m lager dan de vensters ernaast | sluit met twee boogjes op de ring aan, met een driehoekje glas aan elke kant | 959-3205, F65727, F33161 |
| Wijzerplaat | cirkels vast aan de ringen, koperen knop, alle cijfers met de voet naar het midden | losse cirkels, open roosje, IIII tot en met VIII met de voet naar de rand | F65727, F33161 |
| Roeden in de hoge vensters | 18 dunne per licht | vijf zware in het risaliet, vier in de zijvakken | F65727, GN8177 |
| Voet van de hoge vensters | ijzeren lamellen | schuin metselwerk van zes rijen stenen, 0,43 m hoog, tussen schuine lichte blokken; aan het perron 0,32 m | F65727, 959-3205, 959-3206 |
| Versnijdingen van de penanten | glad schuin vlak met een stenen plaat | vier of vijf overlappende rijen stenen met een druiprand | F65727, 959-3205, 959-3209 |

**Hoogte van de lichten.** Geen tekening of foto van buiten laat de bovenkant zien. De maat komt van F33161, met een camera die op de banden van het
risaliet is gezet (rest 1,2 px): 5,71-5,74 m voor het paar, 5,64-5,68 m voor het zijlicht en 5,88-5,94 m voor het midden. 959-3206 tekent dezelfde lichten
aan het perron 0,04 tot 0,10 m hoger; daar is ook gebleken dat de bogen lager zijn gebouwd dan getekend (WA27). F65729 geeft 0,15 m lager, maar onder een
scherpe hoek. Betrouwbaarheid B.

**Antwoord op de open vragen van het issue.** De pleinkant ligt dus lager dan de perrontekening, maar niet de hele 0,2 m van F65729. De driehoekjes tussen
klok en lichten zijn van glas. De bogen van de binnenwand (#9) passen om de nieuwe lichten; ze hoefden 0,08 m omhoog.

**Drie fouten van vóór deze taak.** Naast F65727 bleken ook de roeden, de voet van de hoge vensters en de versnijdingen niet te kloppen. Die vallen in
dezelfde openingen en zijn daarom meegenomen. De hoogten zijn op de foto gemeten en geijkt op de speklagen van het zuiltje (rest hoogstens 0,015 m). De
steen in de rijen is 0,061 m breed. Van de hoge vensters aan het perron bestaat geen foto; de roeden zijn daar overgenomen van het plein (C). Van binnen
staan de roeden en de voet van het glas op dezelfde hoogte; F33161 toont dezelfde ongelijke afstanden.

**WA34 opgelost.** Het verschil bij de klok kwam vooral door de camera. Met een camera die alleen op de wijzerplaat is gezet vallen ringen, cijfers, ster
en driehoekjes samen. De driehoekjes zijn daarna 0,1 m verlaagd.

**Code.** `onderopening()` en `_onder_de_klok()` in `pleinramen.py` zijn nieuw, `roosvlak()` in `topgevel.py` is herschreven. Het drielicht is gedeeld met de
perrongevel (`lichtveld()` in `perrongevel.py`). `rijen()` in `penanten.py` maakt de schuine vlakken: losse stenen in het volle model, een vlak per rij in
de webversie.

**Webversie: vlakken die ten onrechte wegvielen.** De uitvoer laat vlakken weg die geen open lucht zien. Onder de luifel trof dat ook dagkanten,
boogblokken en stukken muur die je vanaf het plein wel ziet. `_verwijder_binnenkant()` in `uitvoer.py` houdt een vlak nu ook als iemand op ooghoogte op het
plein het ziet. Van 250.000 blikken onder de luifel vielen er eerst 1.981 door een gat, nu 131. De fout zat er al voor deze taak: op `main` zijn het er
3.143. Het kost 7.500 driehoeken, met het spiegelbeeld in de plassen erbij 15.000 op het scherm.

**Samenvallende vlakken.** Na een opmerking bij #179: op 818 plekken (20 m2) lagen twee materialen op precies dezelfde plek, wat in de browser flikkert.
`los_vlakken()` in `station.py` haalt ze uit elkaar met `ontdubbel()` van de bijgebouwen: een bedekt vlak vervalt, een half bedekt vlak komt 3 mm naar voren.
Er blijft 0,08 m2 over in het volle model en 0,05 m2 in de webversie, daar bijna alleen aan de perronkap. De camera `HUA809779` van deze stapel is verwijderd; die van
#188 past over de hele foto en komt daarvoor in de plaats.

**Toets.** Aanzicht op schaal onder de lijnen van 959-3205, met en zonder luifel: vensters, deuren, dorpels en banden vallen over de hele breedte samen.
Renders naast F33161, F65727, GN11218 en GN8177. De gevel zelf telt in de webversie 2.688 driehoeken meer (budget 5.000) en in het volle model 34.427.
Stralentest op kieren: vijf losse treffers in het volle model, elf in de webversie, van 280.000 stralen per richting. Pasproef van het interieur geslaagd. Proefbak van de webversie op lage kwaliteit: 445.815 driehoeken op
het scherm (was 351.399). Daarvan komen er 75.000 van de bijgebouwen uit #130, die via `main` zijn meegekomen. Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

**Buiten de bestanden van het issue.** `pleinramen.py`, `perrongevel.py`, `penanten.py`, `uurwerk.py` en `uitvoer.py`. Verder is hersteld dat het interieur
niet bouwde met #179 en #187 samen (`interieur.py` en `interieur_inrichting.py`).

**Wat nog niet klopt**
- Onder de perronkap vallen in de webversie om dezelfde reden veel vlakken weg: 14.492 van 250.000 blikken op `main`, en 55.562 met de nieuwe gevel van #47.
  Dezelfde oplossing werkt daar (nog 1 blik), maar de perronzijde gaat dan van 30.000 naar 80.000 driehoeken. PR #181 laat het spiegelbeeld van de
  perronzijde weg; daarna is het netto ca. 20.000 extra op het scherm. Dat is een keuze voor de beoordelaar.
- De vensters naast de klok eindigen op 12,02 m, zoals op F65727. 959-3205 tekent ze 0,1 m hoger.
- De blokken in de nisbogen binnen zijn 0,34 m breed; op F33161 lijken ze 0,27 m.
- De speklagen boven de luifel liggen in de zijvakken 0,05 tot 0,13 m lager dan op 959-3205. F65727 geeft de hoogten van het model.
- 959-3209 tekent vijf rijen in de onderste versnijding van de buitenste penant, F65727 toont er vier. Het model volgt de foto.
- De blinde nis in de zijwand van het risaliet heeft op 959-3209 ook een schuin gemetselde voet. In het model is die nog vlak.
- Het zuiltje van het linker hoge venster staat ca. 0,05 m naast 959-3205; het blad is daar bij de vouw vervormd.

### #198 · Pleindeuren die open kunnen, met de borden GEEN TOEGANG (Claude Code, 24-12-2026)

Dossier: [A1.4](boom/A_buitenkant/A1_middenbouw/A1.4_pleindeuren.md). De zes dubbele deuren aan het plein zijn losse bladen geworden die om hun scharnieren
draaien. De twee deuren links van het risaliet staan open zoals in 1935, met in elke opening een bord GEEN TOEGANG en op de bladen een kleiner bord.

| Wat | Uitkomst | Bron | Betr. |
|---|---|---|---|
| Blad | 2,843 m hoog, 0,062 m dik; halve opening 0,705 m (±13,32), 0,785 m (±10,2) en 0,855 m (risaliet) | GN11218, 959-3210 | A |
| Indeling | twee panelen onder, daarboven twee lage, twee hoge en twee korte ruiten; bovenhoeken afgeschuind | 959-3205, GN11218, F65729 | A |
| Stand in 1935 | 112 en 104 graden, 111 en 106 graden, naar buiten | GN11218 | A |
| Borden in de opening | wit, 0,83 x 0,385 m, lijst van latten die elkaar op de hoeken kruisen, letters 0,141 m | GN11218 | A |
| Borden op de bladen | wit, 0,71 m breed; GEEN is gelezen, TOEGANG op de tweede regel is afgeleid | GN11218 | B / C |

**Standpunt.** `GN11218` staat als camera in `gebouw.toml`, geijkt op 33 punten van de lichten, de penanten, de latei en de trap (foto van 5317 px breed). De
middelste afwijking is 1,7 px en 20 punten vallen binnen 5 px. De rest wijkt meer af, tot 61 px: de rand van de dorpel, de derde speklaag en de treden.
Die punten telden licht mee. Voor de deuren is de camera nagekeken met een render over de foto; voor hoogten van de trap is hij niet bruikbaar.

**Tekening en foto.**
- 959-3210 tekent de deuren naar binnen draaiend. In 1935 draaien ze naar buiten (WA37). Ze liggen daarbij 0,44 m achter het gevelvlak; het blad tekent 0,53 m.
- De dorpel onder de lichten boven de zijdeuren ligt op de foto 0,15 tot 0,18 m lager dan op 959-3205 (WA38). Het hout van de deur is daardoor niet hoger;
  de lichten erboven zijn langer.
- De opening op ±10,2 is op de foto breder dan die op ±13,32. 959-3205 tekent ze bijna even breed.
- 959-3210 tekent op −13,32 een venster. 959-3205 en GN11218 geven er een deur.

**De borden.** Ze hangen er ook op een foto van 23 juli 1934. In `bronnen.md` stond dat ze bij de gebeurtenis van 1935 hoorden; dat is verbeterd (WA39).

**Binnen.** De hal kreeg de binnenkant van dezelfde deuren: het kozijn met de kroonlijst staat vast, de bladen zijn die van de gevel. Achter de deuren stond nog
een glasvlak over de hele nis en de tegelvloer viel samen met de stenen drempel; beide zijn hersteld.

**Toets.**
- Render vanaf het geijkte standpunt over GN11218: bladen, ruiten, kozijnen, lijsten en letters vallen op enkele pixels na samen. Bij het linker bord staan
  enkele letters een paar pixels naast de foto; de borden waren niet helemaal gelijk.
- Dichte deur op schaal onder 959-3205: regels, roeden, panelen en latei liggen op dezelfde hoogte. Plattegrond naast 959-3210.
- Dicht en open, van buiten en van binnen: geen zichtbare kieren, en de open bladen draaien vrij langs de dagkanten. In de stralentest gaat per dichte deur één
  straal door de naad van 3 mm boven de naald. Pasproef van het interieur geslaagd.
- Proefbak van de webversie: elk blad en elk bord is een eigen onderdeel, samen 3.852 driehoeken (budget 5.000). De letters staan daar 2 mm voor de plaat
  en in het volle model 1 mm; bij een halve millimeter flikkeren ze in de browser vanaf ongeveer 30 m. Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

**Buiten de bestanden van het issue.** `bouw.py`, `interieur.py` en `interieur_uitvoer.py`, voor de aansluiting van de hal op de open deuren.

**Wat nog niet klopt**
- De achterkant van de borden is blanco; vanuit de hal zijn ze nooit gefotografeerd. Greep, schopplaat en scharnieren zijn overgenomen van het vorige blad (C).
- Het licht op de bladen is in de webversie gebakken in de stand van 1935. Sluit de kijker ze later, dan blijft de buitenkant donker. Daar moet dan een tweede
  textuur voor komen.
- Van buiten zie je in de webversie door de open deuren de vereenvoudigde hal. Achterin, naast de perronvensters, laat die op twee plekken een kier van één tot
  twee pixels zien.
- De onderkant van de derde speklaag ligt op GN11218 op 3,75 m; het model heeft 3,82 m.
- De stoep klopt niet met GN11218. Eerst stond hier dat de foto optreden van 0,187 tot 0,189 m geeft; dat was een kring, want de trap zat met vier gelijke
  treden in de ijking. Opnieuw gemeten met een camera op alleen de gevel: de bovenste drie optreden zijn 0,15 tot 0,16 m en van de onderste is 0,09 m te zien,
  samen 0,53 tot 0,57 m boven de klinkers. Het model heeft vier optreden van 0,1875 m. De hoogte van de vloer ten opzichte van de gevel is op deze foto
  onzeker (0,64 tot 0,83 m, naar gelang de aannames). De foto steunt de vloer op 0,75 m dus niet. Vloer en stoep zijn hier niet veranderd: die keuze raakt
  ook de hal en de deuren aan het perron.
- In de hal staat vóór de perrondeuren een ruit over de volle hoogte. Dat was al zo en hoort bij B1.1.

### #198 · A1.4 Vervolg: de pleindeur vanuit de hal (Claude Code, 24-12-2026)

Bij de review van #198 bleek dat de dichte pleindeur vanuit de hal op twee punten niet meer klopte met F65729.

| Wat | Was | Nu | Bron | Betrouwbaarheid |
|---|---|---|---|---|
| Ruiten van dichte bladen, vanuit de hal | donker: het ondoorzichtige glas van de gevel | licht, met hetzelfde glas als de klok | F65729 | B |
| Kroonlijst boven de deur | twee vlakke planken die 0,5 en 1 cm uitstaken | kap, vlakke band en twee smalle ribben, samen 0,29 m hoog | F65729 | B |
| Uitsteek van de lijst | 1 cm | 6 cm | gekozen, binnen de nis | C |

**Getoetst zonder Blender.** Het kozijn is los opgebouwd en met de camera van F65729 over de foto getekend. De vier donkere voegen in de lijst liggen
binnen 1 cm. De ruiten van alle dichte deuren wijzen naar de hal en liggen 1 mm voor het glas van de gevel.

**Drie uitvoeringen.** De extra ruiten zijn alleen voor de renders, waar het gevelglas ondoorzichtig is. De webversie van de hal had al eigen bladen met
doorzichtig glas. In de three.js-kijker is het gevelglas zelf doorzichtig; daar zouden de extra ruiten vanaf het plein oplichten, dus daar staan ze niet.
De kroonlijst is in alle drie dezelfde.

**Wat afwijkt**
- De bladen liggen in het model dieper in het kozijn dan op F65729 (1895). Die diepte komt van GN11218 (1935) en blijft zo.
- Op de foto lopen drie lichte plekken over de bovenrand van de kap. Niet verklaard, dus niet gemaakt.
- De kleur van het hout is een keuze (C). Op F65729 hebben kozijn en bladen dezelfde toon, maar platen uit die tijd waren meestal weinig gevoelig voor rood:
  roodbruin hout kan er even donker op staan als donkerbruin.

**Eén kleur hout** (keuze van de eigenaar, 24-12). Kozijn en kroonlijst aan de kant van de hal waren roodbruin, zoals het andere hout in de hal, en de bladen
donkerbruin. Nu zijn ze alle drie van het donkere hout van de bladen, ook in de webversie van de hal; daar waren ook de bladen roodbruin.

**Gebouwd en gerenderd** (middag van 24-12). De hal bouwt zonder fouten. Naast F65729 zijn de ruiten licht en heeft de kroonlijst dezelfde kap en ribben op
dezelfde hoogte. Vanaf het plein lichten de ruiten niet op. Daarna is de hal nog eens gebouwd en gerenderd met het donkere kozijn: kozijn, lijst en bladen
hebben nu dezelfde kleur. De webversie en de three.js-kijker zijn nog niet gebouwd.

### #51 · Dakkapel met spitsdakje (Claude Code, 23-12-2026)

**Gedaan.** Alle houten dakkapellen van het station komen nu uit één module, `bouwlib/dakkapel.py`, met een grote en een kleine uitvoering. De maten staan
in `gebouw.toml` onder `dakkapel_vorm`, gemeten op doorsnede GH (959-3209, 1:50).

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Dakje | halfrond, met een rib in het midden | een halve achthoek met een plat vlak van voren, ingezwenkt | 3209, 3205, 3207, F65727 |
| Onder de dakvoet | een plank | een donkere lijst die de achthoek volgt, van onderen dicht | GH van opzij, F65727 |
| Top van het dakje | leien tot aan de makelaar | een loden kegel, die van voren lager begint dan de nok | 3209, F65727 |
| Makelaar, groot | dikke schacht, 2,49 m | dunne pen met twee kronen van vier krullen, 2,21 m boven de dakvoet | F65727, GN8177 |
| Makelaar, klein | als de grote | een kroon, 1,82 m boven de dakvoet | 3209, 3207, F65727 |
| Voorvlak | alles licht | lichte stijlen op voetstukken, dorpel, daartussen een donker raam | 3209, F65727, HUA 809779 |
| Kilgoot tegen het schild | brede strook | 0,05 m zink | GN8177 |

**De open vragen.** De wangen zijn van leien (F65727, F65726, GN8177, GN8178). De vensters op de vleugels hebben geen roeden (3205, F65726, GN8177); die op
de middenbouw en de grote op de hoekgebouwen wel, vier ruitjes (3209, 3207). Het dakje is geen vierkant, maar een halve achthoek.

**Bijgestuurd naar de foto's.**
- Het hart van het spits staat op GH van opzij ca. 0,06 m achter het voorvlak. Op F65727 (twee dakkapellen, van twee kanten gezien) en GN8177 staat het er
  ca. 0,08 m voor. Aangehouden: 0,08 m ervoor, voor de middenbouw, het dwarsdak en de vleugels (B). Bij de hoekgebouwen tekent 3205 het zelf al 0,06 m
  ervoor; dat is overgenomen (was 0,06 tot 0,12 m erachter).
- De makelaar is op de foto's ca. 0,28 m korter dan GH hem van voren tekent, met kleinere kronen en een dunnere pen (B).
- Niet bijgestuurd: de twee dakkapellen op het voorschild van de middenbouw staan op F65727 ca. 0,3 m verder naar buiten dan op 3205 (links x -10,4 in
  plaats van -10,13, rechts 10,3 in plaats van 10,09). GN8177 geeft links hetzelfde, rechts 10,13. In het model staat de tekening; de fotomaat staat in
  `gebouw.toml` bij `dak_gebouwd`, voor als het hele dak naar de uitvoering gaat.
- 3205 tekent die twee ca. 0,55 m lager dan GH. GH is groter van schaal en komt overeen met F65727 en GN8177; dat bleef zo.

**Fout hersteld die er al zat.** In de lichte webversie, en bij de borstwering op de vleugels, wezen vlakken naar binnen. De webkijker tekent zulke vlakken
niet, dus daar keek je door de wang heen.

**Opgeruimd.** `dakkapel()` in `geo.py` (de oude piramide) werd nergens meer gebruikt en is weg.

**Toets.** Modellijnen over GH, 3207 en 3205: dakje, kegel, raam en dorpel op lijndikte; de makelaar bewust lager. Op de foto's F65727 en GN8177 valt de vorm
samen als de dakkapel op de fotoplaats staat. Driehoeken per dakkapel: groot 936, klein 628, webversie 280 en 216, op de vleugels 89 (budget 600). Volledig
model 652.399 (na #60: 641.563), webversie 211.118 (na #60: 210.998). Detail 0, 1 en 2 bouwen. Ook getoetst in een proefbouw met alle open pull requests tot
en met #174. Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

**Wat nog niet klopt**
- De dakkapelletjes op de torenspitsen (F7) hebben hun eigen vorm in `torens/spits.py`; die horen bij #58 en #59.
- Aan het plein staan de dakkapellen op de vleugels volgens GH dieper in het dak en ca. 0,2 m lager. Aangehouden is de hoogte van 3205, met de borstwering van
  GN8177 en GN8178 (A5.3).
- De kap van het dwarsdak ligt op F65727 hoger dan getekend; de kleine dakkapellen daarop dus ook.
- Op GN8177 staat de grote dakkapel op het zuidelijke hoekgebouw ca. 0,25 m dichter bij de goot dan op 3207. De tekening is aangehouden (A7.6).
- De nokkam erachter is #52.

### #52 · Nokkam met makelaars (Claude Code, 23-12-2026)

**Gedaan.** De kammen, de loden rand eronder en de makelaars komen uit een nieuwe module, `bouwlib/kammen.py`. De maten van GH zijn een gemiddelde over
47 vakken van de kam; de makelaar staat daar twee keer scherp van opzij.

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Kam op middenbouw en dwarsdak | klaverbladen van losse schijfjes, 0,49 m hoog | om en om een grote en een kleine lelie, 0,34 m hoog, met een ronde uitholling ertussen | 3209 GH (1:50), F65727 |
| Rand onder die kam | een strook lood, op het dwarsdak een blok met panelen | loden rand van 0,26 m die schuin over de nok hangt, met stijltjes, voetjes en krulgaatjes | 3209, F65727 |
| Kam op de vleugels | dezelfde klavers, ca. 0,3 m te hoog, 0,26 m hart op hart | drielobbige klavers op gebogen poten, op de band van 10,74 tot 10,97 m, 0,50 m van groot tot groot | F65726, F88913, 3205 |
| Makelaars | obelisk met punt, 0,22 m hoger dan GH | schacht op een kraag, met groef, krullen, klok en bol; bovenkant 20,20 m | 3209, F65727 |
| Plaats van de makelaars | 13,28 m uit het midden | 13,23 m | 3205, 3206 |
| Nok van het dwarsdak | 22,8 m | 23,08 m: de bovenkant van de rand. De leien houden op bij 22,83 m | 3209, HUA 809779 |

**De open vraag naar het motief.** Op de middenbouw is het een lelie, op de vleugels een klaverblad. 3205 (1:100) tekent overal klavers, en op de middenbouw
half zo veel als er staan.

**Bijgestuurd naar de foto's.**
- De steek op de vleugels is 0,50 m (F65726, 11 bladen); 3205 tekent 0,34 m.
- De loden rand hangt schuin. Op F65727 hellen de stijltjes aan de linkerkant naar voren, onderaan ca. 0,1 m.
- `dak_gebouwd` heeft een eigen plaats voor de makelaar gekregen: 13,74 m, gemeten op F65727. Die variant staat uit. Ligt het dak hoger, dan verdwijnt de
  kraag erin, zoals op de foto. De bol staat in beide gevallen op 20,20 m.

**Verkeerd gelezen maat hersteld.** Het dossier van A5.3 gaf de band op de knik tot 11,27 m. Dat is op GH een staande plank; op 3205 en F65726 staan daar de
klaverbladen en eindigt de band op 10,97 m.

**Aannames (C).** De dikte van het gietijzer (0,018 m), en lood voor de rand en de schacht. De bladen zijn gaaf, zoals bij de oplevering. Ca. 1930 waren er op de
vleugels veel afgebroken (GN8177, GN8178).

**Toets.** Modellijnen over GH: kam, rand en makelaar liggen op lijndikte. Op F65726 vallen band en kam op dezelfde hoogte samen; de bladen staan er in de
lengte tot een half blad naast, want waar de rij begint is niet te meten. Op F65727, met het dak zoals uitgevoerd, vallen makelaars en vakken samen; rechts
ligt de kam in het model 0,07 m te hoog, links 0,01 m te laag. Dat is de restfout van de fotocamera. Voor- en achterkanten zijn nagelopen, geen nieuwe
samenvallende vlakken. Detail 0, 1 en 2 bouwen. Een makelaar heeft 1.488 driehoeken (budget 1.500). Volledig model 737.110 (na #51: 652.399), webversie
211.246 (na #51: 211.118). Ook getoetst in een proefbouw met alle open pull requests tot en met #180. Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

**Wat nog niet klopt**
- Het issue vraagt voor het web een textuur met alfa. Zo'n textuur kent de webversie nog niet. Er staan eenvoudige bladen, ongeveer even zwaar als de oude kam.
- De hoekgebouwen hebben geen kam. Bij de oplevering stond hij er wel (F65726, F88912), in het peiljaar niet meer (F33189, F91745, GN8177).
- De pinakels en het spitsje op de topgevels van de vleugels zijn eenvoudiger dan op F65726 (A5.2, A6.2).
- De bijgebouwen gebruiken nog de oude `nokkam()` uit `geo.py`.

### #29 · Lichtband tussen de hoge en de lage kap (Claude Code, 22-12-2026)

Boven kolomrij 1 zat open lucht. Daar staat nu de langsligger van bestek 1034: aan de spoorkant vier glasramen per vak met
ruitroeden, aan de halkant een vakwerk van vier V's, ertussen een honingraat van strippen en onderaan een waterdorpel die over
de goot van de lage kap valt. De ligger loopt van het douanegebouw tot de eindmuur aan de noordkant.

| Gegeven | Dossier | Nu | Bron | Betr. |
|---|---|---|---|---|
| Ruiten | 350 mm, van het middenperron | 440 mm, vijf per raam | 959-3224-1 scan 21; 154648 | A |
| Hoogte | +5,165 tot +7,54/+7,77 | gelijk; de ramen van +5,2525 tot +7,4525 | scan 21, 24 | A |
| Vakwerk | een W | vier V's, om en om strip en hoekstaal | scan 24 | A |
| Onderkant | - | honingraat van strippen 50 x 10 | scan 24 E-E, RAN F65728 | A |

**Toets.** De lijnen van het model vallen op scan 21 en 24 (1:5) binnen de kromming van het papier, gemiddeld 0,7 tot 1,9 mm.
Alleen de honingraat ligt bij het midden van het vak tot 16 mm ernaast. In doorsnede FF op 959-3221 (1:50) vallen randen, glas en
waterdorpel op de getekende lijnen. Op foto 154648 liggen 41 kruisingen van roeden, in twee vakken, op 1,4 px; ook de
wisseling van lichte en donkere staven in het vakwerk klopt.

**Wat het ruitwerk aan het licht bracht.** De roeden lagen eerst 3 tot 5 px naast de foto. De tekening klopte, de camera niet:
die was alleen op de kolommen en op de gevelkant geijkt. Bij het narekenen bleek hij ook een heel vak verkeerd te staan. Dat is
hersteld bij #28 (zie daar).

**Nieuwe bron voor het einde van de lichtband.** Blad 959-3213, van het bestelgoederengebouw, tekent op twee plekken een stukje
lichtband: van buiten met de stijl tegen de eindmuur, en van opzij in de eindgevel. Op dat blad staat ook dat de eindmuur tot
voorbij kolomrij 1 loopt (Y 28,6 tot 28,7). In het model is hij te smal (27,4) en heeft hij de verkeerde gevel; dat is voor #64.

**Afwijkingen en open punten.** Klinknagels, slobgaten en de hoekstalen op de tussenschotten zijn niet gebouwd. De indeling van
het noordelijke eindvak is afgeleid en klopt met 154648 (B), die van het zuidelijke niet te controleren (C). Of het glas helder
of ruw was, is niet te zien (C).

**Grootte.** 19.838 driehoeken; het budget was 20.000. Een gewoon vak is één vorm van 1.754 driehoeken, tien keer geplaatst.
Het webmodel telt er 265.667, tegen 258.539 na #28 en 249.827 op `main`; de grens van 200.000 was al overschreden. Daar zitten geen
ruiten in de lichtband. Het bakken ziet een ruit als dichte wand: in de eerste proef werd het glas dof en verdween de helft van
de hoge kap erachter. De three.js-kijker heeft wel echt glas, maar is na deze ronde nog niet opnieuw geproefd.

### #30 · Lage kap met luifel (Claude Code, 22-12-2026)

Naast de hal was het perron open. Daar staat nu de lage kap: een boog van golfplaat tussen twee goten, met een luifel boven het
spoor, over de volle 350 m. Aan de landkant rust hij op vier verschillende dingen: een tweede rij kolommen (zuid), consoles in de
twee bijgebouwen, de kast van kolomrij 1 (hal), en geklonken stijlen met een golfplaatwand ertussen (noord).

| Gegeven | Dossier | Nu | Bron | Betr. |
|---|---|---|---|---|
| Dak | gebogen spar, bedekking onbekend | golfplaat die zichzelf draagt, geen spanten | 959-3224-1 scan 08, 14 | A |
| Uitkraging luifel | ca. 2,7 m, afgemeten | 275 + 1945 + 600 mm | scan 07 | A |
| Grenzen DD, EE, FF, GG | open vraag | per kolom bekend, x −165 tot 185 | 3216-3218, 3213, scan 23 | A |
| Wand noordkant | "houten" bekleding, plaats onzeker | golfplaat tussen de stijlen, met plint, band en falbala | scan 07, 14, 15 | A |
| Tussenstangen | - | twee per vak, hart op ca. +5,19 | RAN F65728, F45949 | B |
| Middenperron | y 40 tot 54, x −150 tot 140 (schatting) | y 51,20 en 63,80, x −155 tot 185 | 3216-3218, 3348-1 scan 04, 08 | A |

**Toets.** Elf uitsneden van de detailbladen (1:5) liggen er gemiddeld 0,6 tot 1,6 mm naast, het wandvak (1:40) 9 mm. In de
doorsneden DD, EE, FF en GG (1:50) vallen de lijnen op elkaar, op twee tekenafwijkingen na: in EE en GG is de top van de boog 5 tot
10 cm hoger getekend dan het maatcijfer +6,65, en in FF is de luifel 8 tot 10 cm te kort. Het maatcijfer is aangehouden. Op F65728 en
F45949 vallen trekstangen en tussenstangen op de foto. Op F65728 lagen ze eerst 3 tot 10 px te hoog. Dat was de
camera: die was aan de spoorkant alleen op een kolom geijkt. Met de kast en twaalf randen van de stangen erbij is het hoogstens
5 px (3 cm), en de hal past even goed als eerst.

**Boogschoor nagemeten.** Bij het tekenen van de kolommen (#31) bleek de schoor onderaan 30 mm boven zijn console te eindigen. Blad
3348-1 scan 08 (middenperron, zelfde karbeel, 1:5) geeft de vorm volledig. De straal van 1,423 m hoort bij de klinknagellijn, niet
bij de flens: die ligt 39 mm verder naar buiten, op 253 mm uit hart kolom. De plaat is 160 mm hoog en sluit tegen de kolom, de voet
staat met een plaat van 120 mm op +3,23, en de korte schoorstaaf loopt van de hoek van het karbeel naar de boog. Alles ligt nu op de
lijnen van het blad, op enkele millimeters na. Onderaan is het blad gescheurd: daar staat de tekening 12 mm uit elkaar.

**Wat de foto's lieten zien en de tekening niet.** Op F65728 en F45949 lopen tussen de trekstangen nog twee geklonken staven per
vak. Ze staan niet op 3221, en blad 7A ontbreekt in de scans. De hoogte is met de geijkte camera's teruggerekend (± 3 cm). De
dichte rij bogen op F11312 (1960) is van het herstel na de oorlog en is niet gebouwd.

**Luchtfoto 809779: het middenperron stond verkeerd.** De eigenaar zag dat de perronkappen op de luchtfoto niet uitlijnden. Dat
klopte: de kap van het middenperron was nog een schatting en stond 11 m te dicht bij de hal en aan de noordkant 45 m te kort.
Hij staat nu volgens de bladen, met de juiste boog, lichtbanden en luifels; de constructie volgt in #35. Ook de camera was niet
goed: die was alleen op het hoofdgebouw geijkt. Nu doen het douanegebouw, de schoorsteen en beide kappen mee.

| Op 809779 | Afwijking |
|---|---|
| Middenperron, tien punten | 0,5 tot 5,6 px, hoogstens 0,6 m (zonder ze in de ijking: 5 tot 12 px) |
| Lage kap, drie hoeken en drie stijlen | 1 tot 5 px, hoogstens 0,4 m |
| Lage kap, luifelhoek in het noorden | 11 px, ca. 1 m; het dak heeft daar de kleur van de ballast |
| Hoofdgebouw en douanegebouw, twintig punten | gemiddeld 5,5 px, hoogstens 13,6 px (0,95 m) |

Hoge punten van het hoofdgebouw (leeuw, spits, pinakel) liggen in het model 0,7 tot 0,9 m hoger dan op deze foto, lage punten te
laag. Is de afdruk in de hoogte 5% anders geschaald dan in de breedte, dan verdwijnt dat bij de leeuw en de spits grotendeels, bij
de pinakel niet. Of de hoogten zelf kloppen hoort bij deel A.

**Afwijkingen en open punten.** Aanname (C): vorm van de stoelen onder de golfplaat, steek van het vakwerk in de gording, doorsnede van
de tussenstangen, 0,11 m overstek aan de einden, de wand in het halve vak x 112,4 tot 115. Scan 14 noemt 24 beugels bij acht
stijlen; er is er één per stijl getekend en gebouwd. Niet gebouwd: klinknagels, ankerstrippen, windverband in de luifel (alleen op
het blad van het middenperron). De consoles op x 95 en 105 hangen vrij tot D3. De keermuur onder de stijlen komt in #36, de
kolommen zijn nog gladde palen (#31).

**Grootte.** De lage kap telt in het webmodel 35.074 driehoeken, met een budget van 40.000. Het nieuwe middenperron voegt er 10.834
toe. Samen komt het webmodel op 311.575, tegen 265.667 na #29. De grens van 200.000 was op `main` (249.827) al overschreden. De proef met de three.js-kijker is na deze ronde nog niet gedaan.

### #31 · Kolommen (Claude Code, 23-12-2026)

De overkapping stond op gladde palen. Daar staan nu de 54 gietijzeren kolommen van bestek 1034, in hun zeven typen: met kapiteel,
ringen, console voor de boogschoor, sierband met bolkopbouten, onderschacht en voet. Naast B en B' loopt aan twee kanten een
regenpijp, naast C en C' een dikkere pijp met een vergaarbak. E en C' hebben ribben waar het hek van de tunneltrap tegenaan komt.

| Gegeven | Dossier | Nu | Bron | Betr. |
|---|---|---|---|---|
| Aantal en plaats | rij 1 en 2 om de 10 m | 36 + 7 + 11 kolommen: 33 A, 9 B, 1 B', 2 C, 1 C', 5 D, 3 E | 959-3224-1 scan 23, schema en gewichtenstaat | A |
| Vorm | gladde paal | profiel per type, 1:5 | scan 09 tot 12 | A |
| Regenpijpen | - | gietijzer tot +2,12 (B) en +2,41 (C), daarboven zink | scan 09 tot 12; 3221 FF | A; zink B |
| Neut onder rij 1 | - | rond, 686 mm, afgeschuinde rand | RAN F65728 en F45949, 3221 FF | B |
| Merken | - | type en nummer in reliëf op kolom en onderstuk | scan 23 | A; kant C |

**Toets.** De lijnen van het model liggen op de detailbladen (1:5) gemiddeld 0,7 tot 2,5 mm naast de paspunten, hoogstens 9 mm;
zo krom liggen de scans zelf ook. Aantal, type en plaats komen overeen met het schema én met de gewichtenstaat. Op HUA 154648,
RAN F65728 en F45949 vallen de kolommen van kapiteel tot voet op de foto, met de bolkopbouten op dezelfde hoeken.

**Camera F65728 opnieuw geijkt.** De onderste helft van de voorste kolom lag eerst 7 px (2,5 cm) naast de foto. De camera was
zonder kolommen geijkt en had een lensverschuiving en een kanteling die niet nodig waren. Met zeven punten en elf randen van
drie kolommen erbij ging de afwijking op de kolommen van gemiddeld 9,6 naar 2,4 px. In de hal liep ze op van 7,6 naar 8,5 px.

**Zwarte vlekken hersteld in #28 en #30.** Waar twee ijzeren platen precies in hetzelfde vlak lagen, rekende Cycles zwart:
rechthoeken op de kastligger, de gordingen en de trekstangen. De platen liggen nu 0,3 mm uit elkaar. De correcties staan op de
branches van die twee taken en zijn hierheen samengevoegd.

**Wat de foto liet zien en de tekening niet.** Bij kolom C27 knikt de pijp vlak boven de vergaarbak naar de kolom toe (HUA 154648);
3221 FF tekent hem recht. De knik is gebouwd. De kant is een keuze (B): aan de zuidkant van de ligger past hij het best op de foto.

**Afwijkingen en open punten.** Aanname (C): de kant waar de merken staan, hun reliëf van 3 mm en de breedte van de
trompetvormige beugel bij C. Het perron ligt nog vlak op +1,25, zodat de neuten en de onderste merken eronder zitten; dat volgt in
#32. Niet gebouwd: voetplaten met ankers, gaatjes in de onderschacht, kruisjes op de bolkoppen en het zinkputje bij C.

**Grootte.** Elk type blijft onder de 3.000 driehoeken (2.788 tot 2.944). In het
webmodel zijn ze grover: daar komen er 40.272 driehoeken bij, van 311.575 naar 351.847. De grens van 200.000 was op `main`
(249.827) al overschreden; dat vraagt na de perronzijde een eigen ronde. De three.js-kijker is na deze ronde nog niet geproefd.

### #32 · Hoofdperron (Claude Code, 23-12-2026)

Het perron was een vlakke doos tot y 30,32, zonder rand en alleen voor de hal. Nu loopt het over de volle lengte, van het overpad
in het zuiden tot voorbij het overpad in het noorden: met afschot, kantsteen, perronmuur, hellingen aan de koppen en bestrating.

| Gegeven | Dossier | Nu | Bron | Betr. |
|---|---|---|---|---|
| Vloer in de hal | vlak op +1,25 | +1,25 aan de gevel, +1,15 bij rij 1, +0,895 aan de rand | 3221 FF, 3217 | A |
| Rand | y 30,32 | y 37,37 | 3221 FF, 3217 | A |
| Langs de bijgebouwen | - | +1,15 aan de gevel, 8,73 m breed | 3221 EE | A |
| Zuidelijk deel | - | 10,22 m breed, tonrond, +1,00 in het midden | 3221 DD | A |
| Noordelijk deel | - | +1,02 bij de keermuur, 7,96 m breed | 3221 GG | A |
| Koppen | - | hellingen van 8,00 m naar +0,37, dan 5,60 m (zuid) en 11,40 + 5,60 m (noord) | 3216, 3218 | A |
| Kantsteen | - | 0,40 x 0,12 m, ronde neus, stenen van 2,50 m met tong en groef | 3221 AA, BB, CC; 3216, 3218 | A; steensoort C |
| Perronmuur | - | 0,55 m, twee uitkragende lagen, voet 0,77 m op ÷0,54 | 3221 AA, BB | A |
| Bestrating | effen | keperverband 0,21 x 0,0525 m; klein vierkant werk van 0,123 m tussen goot en gevel | F65728, F45949, 154648 | B; buiten de hal C |
| Grond onder de sporen | op straathoogte | ÷0,13, met het land tot aan de keermuur | 3221, 3218, 3222 | C |

**Toets.** De doorsneden AA, DD, EE, FF en GG liggen op blad 3221, met paspunten die gemiddeld 2 tot 14 mm en hoogstens 43 mm
schelen. Op de plattegronden (1:200) vallen randen, voegen, hellingen en hoeken op de lijnen van 3216, 3217 en 3218; de paspunten
schelen gemiddeld 2 tot 3,5 cm. Bij 3218 leek de noordkop eerst 0,1 tot 0,2 m te ver naar het spoor te liggen. De spooras op hetzelfde
blad liet zien dat het papier daar buigt: tot x 185 loopt hij recht, daarna zakt hij 5,8 px. Die knik zit nu in de passing.

**De vloer bij de gevel ligt op de foto's lager.** FF schrijft +1,25. Op F65728 en F45949 ligt de voet van de gevel op ongeveer
+1,07 tot +1,15, en ook blad 3206 tekent de vloer verder onder de leeuwenconsoles dan FF. De ijking verklaart het niet: hoog op
dezelfde gevel wijkt het model 2 tot 5 cm af, de andere kant op. Het model houdt het geschreven peil aan. De metingen staan in
het dossier van C2.

**Afwijkingen en open punten.** Aanname (C): steensoort en kleur, het verband buiten de hal, de hoogte van de vloer in de
doorgangen naast de bijgebouwen, en het land achter de keermuur. De vloer is nog dicht op de plek van de tunneltrap en de lift
(#34). Langs de vrije kanten staat een gladde wand tot de keermuren er zijn (#36). De ballast is nog een effen vlak (#33). Niet
gebouwd: de holle ruimte in de perronmuur, de zinkputjes en de riolering.

**Andere bestanden.** `materialen.py` kreeg het keperverband. `omgeving/plein.py` legt de grond achter het station lager en trekt
haar door tot voorbij het perron. `middenperron.py` begint iets dieper, anders zweeft het. In `uitvoer.py` volgt de grond rond het
webmodel die hoogte; de perronzijde heeft geen spiegelbeeld meer in de plassen, want delen onder straathoogte klapten daar omhoog.

**Grootte.** Het perron telt 4.192 driehoeken, met een budget van 5.000. Het webmodel daalt van 351.847 naar ongeveer 279.300
driehoeken, omdat de perronzijde niet meer wordt gespiegeld. Dat is nog boven de grens van 200.000; op `main` waren het er 249.827.

### #33 · Sporen (Claude Code, 23-12-2026)

Er lag niets tussen de perrons. Nu liggen er vijf doorgaande sporen en twee korte sporen aan de landkant, met wissels, overpaden,
waterkranen en wissellantaarns.

| Gegeven | Dossier | Nu | Bron | Betr. |
|---|---|---|---|---|
| Sporen 1 tot 5 | y 38,95 / 43,45 / 47,95 / 67,05 / 71,05 | gelijk | 3216, 3217, 3221 | A |
| "As van den spoorweg" | y 71,05, als spoor | y 69,05: een meetlijn midden tussen spoor 4 en 5 | 3216, 3217 | A |
| Wissels | - | twee verbindingen tussen spoor 1, 2 en 3, kruiswissel 4-5, aftak en Engels wissel in het zuiden, 1:9 | 3216, 3217, 3350 | A; boog B |
| Overloop noordkop | - | spoor 1-2, x 191 tot 231,5 | plan 1919 | B |
| Landsporen | "ook een spoor" | y 25,57 en 21,07, tot de loods op x −124 | 3221 DD, 3216, 809779 | A/B |
| Spoorstaaf en ligger | - | 0,142 m op liggers van 2,60 x 0,25 x 0,14 m, om de 0,78 m | 3221, 809779 | A; NP46 C |
| Waterkranen | twee op blad 1, twee op blad 3 | drie: één van 3216, één van 3218 en één van 1902 | 3216, 3218, 3350, 809779 | A; vorm C |
| Wissellantaarns | - | dertien | 3216, 3217 | A; vorm C |

**Toets.** De sporen zijn op de drie bladen 1:200 gelegd met de kolommen van beide perrons als paspunten, dus zonder de sporen zelf
(gemiddelde restfout 3,0 tot 3,6 cm). De hartlijnen vallen midden tussen de spoorstaven, en de puntstukken, tongen, kranen, putten en
overpaden op hun tekens. Alleen op 3218 voorbij x 185 kwam spoor 1 erbij als paspunt, omdat het papier daar buigt; spoor 2 en 3 zijn
er de toets. Op 3221 DD en FF vallen spoorstaaf en ligger op de doorsnede. Op luchtfoto 809779 valt de kraan van 1902 op de foto, met
uitlegger, kop en lantaarn.

**Wat er na de tekeningen veranderde.** De luchtfoto van 1930-1940 en de sporenplannen van 1902 en 1919 sturen op vier punten bij: de
kraan van 3218 op x 109,7 is weg, die van 1902 op x −144 staat er, bij de noordkop ligt een extra overloop, en de landsporen eindigen
bij een loods die later is gebouwd.

**Afwijkingen en open punten.** 3221 tekent de ballast bol tot peil; op de foto's liggen de liggers vrij, dus ligt hij in het spoor
lager. Aanname (C): profiel, naden, kleur, houten overpaden, keien voor de koppen, en de vorm van kraan en lantaarn (foto's van elders,
1932 en 1948). De letterborden bij de wissels zijn niet gebouwd. Het zuidelijke overpad ligt nog waar 3216 het tekent;
na 1902 is het met de perronkoppen verlengd en ca. 21 m verlegd. Dat is een beslispunt, het staat in het dossier. De loods en het
emplacement voorbij spoor 5 hebben nog geen issue.

**Andere bestanden.** `materialen.py` kreeg grind en dwarsliggers. In `perron.py` geldt de bestrating nu ook voor de twee vlakken
bij de overpaden, en is de voeg tussen de kantstenen dicht aan de vloerkant: daar viel licht door. `gebouw.toml`: de grond onder de
ballast ligt op ÷0,32 in plaats van ÷0,13. `hulp/perron_scans.toml` kreeg vijf bladen.

**Grootte.** De sporen tellen 33.127 unieke driehoeken, met een budget van 30.000: 30.381 vast, en een spoorvak (1.132, 101 keer),
een waterkraan (1.440, drie keer) en een wissellantaarn (174, dertien keer) als instantie. Het webmodel telt nu ongeveer 271.400
driehoeken; na #32 waren het er 279.300. Dat is nog boven de grens van 200.000; op `main` waren het er 249.827.

### #34 · Tunnel en toegang (Claude Code, 23-12-2026)

De tunneltoegang ontbrak. Nu ligt er een open bak van 43,29 m langs kolomrij 1, met helling, zijtrap, trap, tegelwanden en een hek
eromheen, en lopen de personentunnel en de bagagetunnel onder de sporen door tot het middenperron.

| Gegeven | Dossier | Nu | Bron | Betr. |
|---|---|---|---|---|
| Helling | "helling met trappen" | 12 cm per meter, met twee vlakke stukken van 3,00 m op ÷0,425 en ÷1,725; het getrapte profiel op AB is de plint | 3219 AB, 3220 KK | A |
| Zijtrap | open vraag | x −28,17 tot −25,17, 9 optreden, komt uit op het eerste vlakke stuk | 3220 FF | A |
| Grote trap | - | 10 en 9 optreden met een bordes op ÷0,56, dan vier treden haaks naar ÷2,85 | 3220 LL, MM | A |
| Dekplaat | +1,194 | +1,22, 0,173 m dik; +1,194 is de vloer boven de overdekking | 3219 CC-EE | A |
| Hek | "cirkels en spitsbogen, 0,7 m" | 1,12 m hoog, smeedijzer: halve ringen en schuine strippen om een rechthoek | 959-3200, ware grootte | A |
| Postamenten met makelaar | om de 10 m | de kolommen van rij 1, afgebroken getekend | 3219 AB, DD | A |
| Tegels | ruitpatroon, of ramen | witte tegels, diagonaal 0,2195 m, met een rij langs de randen | 3220 DD, 154648 | A; kleur C |
| Gegoten ramen | in de wanden | in de perronmuur boven de tunnels | 959-3195, 3220 MM | A |
| Bagagetunnel | - | x 5,50 tot 12,00, onder de sporen tot 9,00; hekdeur en glasraam in de tussenmuur, liftopening 6,43 x 1,85 m | 3217, 3219, 959-3198 | A; plateau C |

**Toets.** 23 uitsneden van 3219, 3220, 3195, 3198 en 3224-1 met het model eroverheen. Restfout van de paspunten: 1 tot 4 mm op de
bladen 1:20 en groter, 3 tot 22 mm op 1:50 en 1:100, 34 mm op de plattegrond (het papier is daar vervormd). Het hek is los naast
959-3200 gelegd, op ware grootte: binnen 1 mm, met de klinkbouten, de gevorkte voet en het profiel van de leuning. Het tegelpatroon is
gerenderd en over DD, FF en MM gelegd: de ruiten vallen op DD (1:20) samen. Op MM (1:50) schuiven ze naar links een halve ruit weg,
daar is met de hand gerasterd. Op F65728 (1894) en 154648 (1918-1923) vallen hek, dekplaten, trappen en kap op de foto; de camera's
zijn met punten op de tunneltoegang geijkt.

**Foto tegen tekening.** De landkant van de grote trap ligt op 154648 0,13 tot 0,16 m dichter bij de gevel dan op 3219; de tekening is
aangehouden. De leuning loopt op de foto en op de plattegrond met een halve bocht door in het hek, LL en BA tekenen een recht eind; de
foto is aangehouden. De lichtkap tussen spoor 2 en 3 (3217) staat op luchtfoto 809779 niet meer: daar ligt ballast. Hij is niet
gebouwd.

**Afwijkingen en open punten.** Aanname (C): klinkers op de helling, tegels en plint onder de sporen, bakstenen wanden in de
bagagetunnel, het plateau van de lift, de kleur van de tegels en de overgang tussen de vloer op +1,15 en +1,194. De vakken van het hek
zijn geteld, niet gemeten. Het raam "In den Tunneltoegang" op 959-3195 heeft geen plek op 3219 of 3220. Reclame, affiches en borden
zijn niet gebouwd: ze zijn van 1918-1923, niet van het peiljaar. Bij kolom −35 is de uitbouw van de dekplaat weggelaten; de
plattegrond tekent hem, AB en DD niet.

**Andere bestanden.** Nieuw: `hek.py` en `hekdeur.py`. `perron.py`: opening in vloer en perronmuur. `plein.py`: geen grond meer boven
de bak en de tunnels, die sloot hem af. `materialen.py`: wandtegels en klinkers op de helling. `ijkpunten.py`, `over_scan.py`,
`perron_scans.toml`: toets. `gebouw.toml`: maten en twee geijkte camera's.

**Grootte.** De tunneltoegang telt ongeveer 38.800 unieke driehoeken, met een budget van 30.000: 21.100 voor de bak, de trappen en de
tunnels, de rest voor het hek, de hekdeur en de ramen. Van het hek staan 264 vakken en 273 stijlen als instantie. Het webmodel telt nu
278.976 driehoeken; na #33 waren het er 271.388. Dat is nog boven de grens van 200.000; op `main` waren het er 249.827.

### #36 · Keermuren en hekken (Claude Code, 23-12-2026)

Aan de uiteinden van het hoofdperron hield het perron op zonder muur of hek. Nu staan er de keermuur met het siersmeedijzeren hek aan
de zuidkant, een dwarsmuur met poort naar het douanegebouw, de muur onder de stijlen van de lage kap, en de noordelijke keermuur met
het spijlenhek dat met de helling meeloopt.

| Gegeven | Dossier | Nu | Bron | Betr. |
|---|---|---|---|---|
| Keermuur zuid | "ca. 72,6 m", ligging open | 72,567 m, hart van het hek op x −101,375; treden van 0,18 m van +1,26 naar +0,36 | 3222, 3216 | A |
| Laag en hoog hek | open vraag | 11 vakken hoog naast het perron, 36 vakken laag | 3222 | A |
| Poort | open vraag | in de dwarsmuur op y 8,545; stijlen 3,054 m hart op hart | 3216, 3224 | A; plaats B |
| Spijlen | steek 105 en 123 mm | 13 en 11 per vak van 1,495 m, om en om gedraaid en met lelie | 3223 | A |
| Keermuur noord | "ca. 41,4 m" | 41,308 m vanaf x 185, onder 4,87 graden, van +1,00 naar +0,10 | 3222, 3218 | A |
| Spijlenhek | open vraag | 1,10 m hoog, 21 stijlen om de 2,00 m, 10 spijlen per vak | 3222 | A |
| Derde muur op 3222 | open vraag | de keermuur onder de stijlen van de lage kap, 73,025 m, met steunberen aan de landkant | 3222, 3221 GG | A |

**Toets.** Acht uitsneden van 3223 en zes van 3224 (1:5): restfout van de paspunten gemiddeld ruim 1 mm. Regels, spijlen, lelies,
krullen, klinkbouten, kruisen, slot en schampsteen vallen op de lijnen. Vijftien uitsneden van 3222 (1:100, 1:50 en 1:20): de muren en
stijlen liggen op de lijnen, op 1:100 tot 20 mm ernaast; bij de muur onder de lage kap tot 71 mm, want daar zijn de stukken van
10,00 m op het blad ongelijk getekend en is het maatcijfer gevolgd. Op de luchtfoto (HUA 809779) liggen poort en restant ca. 0,8 m naast het
model, op die van 1936 ca. 1,2 tot 1,5 m de andere kant op; de tekening is aangehouden.

**Wat er na de tekeningen veranderde.** Op beide luchtfoto's is de zuidelijke muur doorbroken: tussen de dwarsmuur en y 1,07 loopt een
rijweg, en voorbij y −10,9 staat een loods over de lijn. Het model toont die toestand: 11 vakken hoog hek naast het perron, 8 vakken
laag hek op het restant. Met `toestand = "tekening"` in `gebouw.toml` staat de hele muur er, zoals ontworpen.

**Tegenstrijdig op de bladen.** 3224 tekent de regels van de poort in het aanzicht tegen de draaistijl en in doorsnede aa in het vlak
van de vaste stijl; het aanzicht is gevolgd. Hetzelfde blad noemt de linkervleugel "Noordelijk", op 3216 ligt links het zuiden. De voet
van de poortschoor staat op het maatcijfer 700, getekend is hij 40 mm korter.

**Afwijkingen en open punten.** Aanname (C): kleur, voegen van de deksteen, dikte van de stijlen van het spijlenhek, en de oprit voor
de poort. De deksteen daalt 3 procent naar het plein, de straat dus ook; het plein in het model is vlak. De ijzeren krammen en
ankerbouten van 3222 en het metselwerk onder de vloer zijn niet gebouwd. Nog geen issue: de loods, een gebouw met plat dak tegen de
keermuur (jaren '30), en een tweede poort en muur bij het machinegebouw (3218).

**Andere bestanden.** Nieuw: `sierhek.py`. `perron.py`: metselverband op de keermuren. `materialen.py`: geen plassen meer op een
helling. `gebouw.toml`: maten, en de vloer en de grond tegen de muren aan. `hulp/perron_scans.toml` kreeg twaalf bladen.

**Grootte.** Keermuren en hekken tellen ongeveer 35.700 unieke driehoeken, met een budget van 25.000. Een vak hoog hek is 8.770, een
vak laag hek 5.586 en een poortvleugel 8.504; het meeste zit in de harten, de gedraaide spijlen en de lelies. Ze staan als instantie.
Het webmodel telt nu 286.408 driehoeken; na #34 waren het er 278.976. Dat is nog boven de grens van 200.000; op `main` waren het er
249.827.

### #35 · Middenperron (Claude Code, 23-12-2026)

Het middenperron was een blok met een glad dak. Nu staat er de kap van bestek 1014 over 340 m: 35 vakwerkspanten op gietijzeren
kolommen, langsliggers met glas in een ruitpatroon, luifels, goten met beugels en de versierde koppen. Eronder liggen de vloer met de
trap, de twee hellingen, de lichtopeningen, de hekken en de vijf gebouwtjes, en de rest van de tunnel tot onder het perron.

| Gegeven | Dossier | Nu | Bron | Betr. |
|---|---|---|---|---|
| Spant | "vakwerkboog" | straal 9,11 / 8,91 / 8,71 m, trekstang op +6,40, 35 stuks om de 10,00 m | 959-3348-1 scan 02-04 | A |
| Glas in het dak | open vraag | nee, alleen golfplaat; het glas zit in de langsliggers (ruiten van 350 mm onder 45 graden) | scan 07, 10, 11 | A |
| Gootbeugels, windverband, uitzetting | - | 408 beugels C en 408 D; diagonalen in tien vakken; beweegbare gordingen op 110 en 230 m | scan 05, 06, 10 | A |
| Kolommen met afvoer | "kolom I en II" | 18 van de 70, met hun nummers | scan 02 | A |
| Versiering van de koppen | - | boogrand met tanden, rol en zes schilden; versierde luifeleinden | scan 12, RAN 58081 | A |
| Perron | 15,94 m breed, +1,00 | de landkant ligt 0,1 tot 0,15 m anders dan op 3217: het maatcijfer van 3199 is gevolgd | 3199, 3216-3218 | A |
| Gebouwtje "zonder naam" | open vraag | een lichtopening boven de tunnel, 2,99 x 4,24 m | 3199 | A |
| "Aanbouw" van de dienstlokalen | open vraag | ook een lichtopening | 3217, sporenkaart 1919 | B |
| Dienstlokalen | vorm open | in het peiljaar vervangen door seinhuis P, met een hokje "Plaatskaarten" bij de trap | sporenkaart 1919, kaart 1946 | B; gevels C |
| Wachtverblijf 3e klasse | gevel onbekend | baksteen met lisenen, rondboogvensters, banden van lichte steen | RAN 2112764332 (1989) | B |

**Toets.** Zestien uitsneden van de detailbladen met het model eroverheen: gemiddeld 0,1 tot 4,1 mm, hoogstens 10,2 mm (het blad van
de luifelversiering). Plattegronden 1:200: gemiddeld 33 tot 36 mm; de bladen van 3199 (1:40) 1,3 tot 6,3 mm. Vier foto's met een
geijkte camera: de zuidkop van voren (RAN 58081, 2,9 px van 1710), de binnenkant naar het zuiden (HUA 169136, 1,7 px van 708), de
gevel van het wachtverblijf (RAN 2112764332, 2,5 px van 3108), en de luchtfoto HUA 809779, waar de kap over de volle lengte en met
beide koppen samenvalt.

**Een bron die niet klopt.** HUA 154650 (1945) heeft als bijschrift het middenperron van Nijmegen, en stond zo ook in onze
dossiers. De foto toont een vlakke kap op stalen stijlen, zonder boog, lichtband of gietijzeren kolommen, terwijl de kap van bestek
1014 er rond 1960 en in 1989 nog stond. De verwijzingen zijn aangepast. Er was niets op gemeten.

**Oudere foto dan gedacht.** De prentbriefkaart RAN 58081 is van 1915, maar toont nog het tijdelijke douanegebouw onder de kap. In
1902 staat dat niet meer op 959-3350. De opname is dus van voor 1902.

**Afwijkingen en open punten.** Aanname (C): keperverband van de bestrating, dekplaten op +1,07, tegels en plafonds in de gang, de
gladde platen aan de einden van de hellingen, de hoogte van de leuning, de gevels van seinhuis P, hokje en privaatgebouw, deuren,
daken en kleuren. De lichte langsbalken op 169136 staan niet in het bestek en zijn van later: niet gebouwd. De "Draagligger onder de
Sporen" op scan 09 hoort bij de tunnel (C4). Klinknagels en de sleufgaten van de beweegbare langsligger ontbreken. Het plan van na
1902 verlengt het perron aan de zuidkant; het model volgt 3216.

**Andere bestanden.** Nieuw: `middenkap.py`, `middenkap_sier.py`, `middenvloer.py` en `middengebouwtjes.py`. De kap gebruikt de
vormen van het hoofdperron, dus `hoge_kap.py`, `lage_kap.py`, `lichtband.py`, `kolommen.py`, `staal.py`, `hek.py`, `tunnel.py` en
`perron.py` zijn uitgebreid. Daarbij zijn de luifelgordingen van het hoofdperron verbeterd: de knopen op 182 mm en de koppen op 10 mm
van het hart, zoals 3224-1 scan 22 ze geeft. `gebouw.toml`: maten, geijkte camera's, en de bronnen van de sporen. `materialen.py`,
`ijkpunten.py`, `over_scan.py`, `over_foto.py`, `zoek_camera.py` en `perron_scans.toml`: toets.

**Grootte.** Het volledige model telt voor C5 114.564 unieke driehoeken; veel ervan staat er vaker, zoals 68 keer dezelfde
langsligger. In het webmodel zou dat elke keer meetellen, dus daar is een staaf of strip een enkel vlak, met minder klein werk. Dat
geldt ook voor het hoofdperron. Het middenperron komt zo in het web op naar schatting 58.000 driehoeken; het budget was 60.000. Het
hele webmodel telt er 320.822 (na #36 286.408, `main` 249.827) en zit daarmee nog verder boven de grens van 200.000. De ruiten in de
lichtband zijn in het web platte strips: van dichtbij te zien, schuin langs de kap vallen ze weg.

### #27 · Consoles, gootbeugels en lampen in de hal (Claude Code, 23-12-2026)

De losse punten van de overkapping die geen eigen issue hebben: C1.2, C1.6, C1.7 en C1.8. Onder elk spant van de hoge kap staat nu
een natuurstenen console in de vorm van een zittende leeuw, aan de goot aan de spoorkant hangen de 57 beugels met lelie en krul, en in
de hal hangen drie bollampen.

| Gegeven | Dossier | Nu | Bron | Betr. |
|---|---|---|---|---|
| Consoles | "om de 5 of om de 10 m?", "natuursteen of gietijzer?" | elf, een per spant om de 10,00 m, licht natuursteen | 3217, 3206, RAN F45949 en F65728 | A |
| Vorm | "leeuw of masker" | een zittende leeuw met manen, dekkleed met koord en franje, vier poten, band, schaal en knop | 3221 FF, F45949, F65728, foto van 2011 | B |
| Achterplaat | niet genoemd | natuursteen, 0,44 m breed, van +4,40 tot +6,00 | foto van 2011, F45949, F65728 | B |
| Bovenvoorgoot | plaats open | de goot van de hoge kap aan de spoorkant: 3221 FF tekent daar de krul | 3224-1 scan 07, 3221 FF | A |
| Beugels | "57 stuks" | 280 x 286 mm, om de 2,00 m | scan 07 (1:2) | A; verdeling C |
| Lampen | "bol aan lange stang" | bol ⌀ 0,42 m met schijf en huis, bij x −35, 5 en 45 | HUA 154648, F65728 | B; derde lamp C |
| Kleur van het ijzer | donkergroen (C) | ongewijzigd: er is geen bron met kleur | - | C |

**Toets.** Console op 3221 FF: paspunten gemiddeld 5,4 mm, hoogstens 10,9; de lijn valt erop. Op doorsnede GH (3209) liggen kop en krul
3 tot 4 cm anders dan op FF; FF is aangehouden, daar staat het peil bij. Beugel op scan 07: paspunten 0,3 mm. De krullen onderaan waren
eerst rechte rolletjes die 35 mm te ver naar binnen doorliepen. Nu loopt de strip zoals getekend naar voren en omhoog, wordt hij smaller
en gaat hij van 6 naar 2 mm dik; ook bij het middenperron (#35), met de zijkant van 3348-1 scan 10. Foto's F45949 en F65728:
lijst, dekplaat, krul, manen, kraag, poten, band en schaal vallen op de foto. De twee lampen vallen op 154648 op de foto.

**De leeuw naar de steen.** De consoles bestaan nog. Op Wikimedia Commons staan twee foto's van dichtbij, van Willem Nabuurs (2011) en
van FakirNL (2020). De leeuw van 2011 heeft dezelfde onderdelen als die op de foto's van 1894 en 1895; die van 2020 heeft een ander blad
en een dubbele franje, dus de leeuwen waren niet gelijk. De camera van de foto van 2011 is teruggerekend met de hoogten van FF (ca. 8 mm
nauwkeurig). Daarna zijn de omtrek van het lijf, het koord, de franje en de band op die foto gemeten, en de lokken, de groeven en de
lijn in het dekkleed een voor een overgetrokken (`leeuw_lokken.py`). De eerste versie, vrij geboetseerd naar de foto's van 1894 en 1895,
is daarmee vervangen: wat daar een kraag leek, is de franje van een kleed. Waar steen en FF verschillen is de steen gevolgd: het blad
onder de dekplaat steekt 0,67 m uit in plaats van 0,58, en het koord ligt 4 cm verder naar voren.

**Camera's opnieuw geijkt.** De ijkpunten op de voet van de spanten lagen op een rand die op de foto niet scherp te zien is. Ze liggen nu
waar het ijzer in de lijst van de console verdwijnt, en F45949 heeft vijf punten op de kolommen erbij. F65728 ging van gemiddeld 8,4 naar
5,2 px (van 3204), F45949 staat op 4,3 px (van 3084). Kolommen, lage kap en tunneltoegang uit de eerdere issues vallen nog steeds op de
foto. De vloer bij de gevel is opnieuw gemeten: +1,11 tot +1,20, dus 5 tot 14 cm onder het geschreven +1,25 (was 10 tot
15; zie [C2](boom/C_perron/C2_hoofdperron/README.md)).

**Eerste foto van seinhuis P.** Bij het zoeken naar lampen kwam RAN 2167896695 boven water: spoorpersoneel voor een ereboog, 26 september
1913, publiek domein. Hij stond in de bronnenlijst als foto van de hoge kap, maar toont het middenperron van opzij. Met een geijkte camera
(1,7 px, hoogstens 3 cm op 48 m) vallen kap, lichtband, gootbeugels, luifel, hek, perronrand, spoorstaven en kruiswissel uit #30, #33 en #35
op de foto. Links staat seinhuis P. De aangenomen gevels daarvan zijn vervangen door wat er te zien is:

| Gegeven | Dossier | Nu | Bron | Betr. |
|---|---|---|---|---|
| Ouderdom seinhuis P | tussen 1902 en 1919 | stond er op 26-9-1913 al | RAN 2167896695 | A |
| Omtrek | 4,89 x 7,40 m, schuine hoek 1,05 m | 4,89 x 7,78 m, schuine hoek 0,92 m langs beide assen | 3217, foto 1913 | B |
| Puien | een breed raam (C) | in de lange gevel twee puien van 0,85 m, in elke schuine kant een van 0,97 m: dicht paneel, regel, lichte onderruiten, glas | foto 1913 | B; kanten uit het zicht C |
| Dekplaten middenperron | +1,07 (C) | ongewijzigd, getoetst | foto 1913 | B |

Twee valkuilen bij het ijken van deze foto. De spanten staan om de 10 m, dus een camera die een veelvoud daarvan verschoven staat past even
goed; de eerste poging zat er 30 m naast. De kruiswissel legt de plaats vast. En de afdruk is in de hoogte 2,5% uitgerekt: zonder die
correctie leken sporen, hek en perron 0,14 m te laag te liggen. `zoek_camera.py` en `over_foto.py` kennen daarvoor nu `hoogteschaal`, en
`ijklijnen` voor een punt op een spoorstaaf of perronrand.

**Afwijkingen en open punten.** De vloer van het middenperron ligt op de foto van 1913 bij de kolommen op ca. +1,02, getekend is +0,93: de
tekening is gevolgd. Aanname (C): de flank van de leeuw die niet op de
foto staat (spiegelbeeld), elf gelijke leeuwen, de natuurstenen lijst boven +6,006, de verdeling van de
gootbeugels, de derde lamp, en draad en haak van de lampen. De dekplaat steekt op de foto's ca. 3 cm minder uit dan op FF: de tekening is
gevolgd. Voor de verlichting in 1935-1939 is geen foto: het model toont de bol van 1918-1923. De vlakke kap van februari 1944 (RAN GN166)
zit er als keuze in (`soort = "kap"`). De vierkante lantaarns onder de lage kap (1894) zijn niet gebouwd. De aansluiting van de hoge kap
op de kopgevels van de bijgebouwen (WC8) wacht op deel D (inmiddels gecontroleerd, zie #36 en #32).

**Andere bestanden.** Nieuw: `console.py`, `leeuw.py`, `leeuw_lokken.py`, `beeldhouw.py`, `gootbeugel.py` en `lampen.py`. De beugel is verhuisd uit `middenkap.py`; het
middenperron gebruikt dezelfde code. Daarbij zijn de omgekeerde vlakken van de strip gekeerd. `gebouw.toml`: `[bouwdeel.kappen.console]`,
`.goot.beugel`, `.lamp`, seinhuis P en drie standpunten. `middengebouwtjes.py`: de puien van seinhuis P. `ijkpunten.py`, `hoge_kap.py`,
`perron_scans.toml`, `zoek_camera.py` en `over_foto.py`: ijkpunten, aanroep en toets. `lage_kap.py`: de zes stenen wandconsoles aan de
noordkant zijn weg, want deel D bouwt ze nu zelf (D2 en D3.1); de ijzeren liggers blijven.

**Grootte.** Een console telt 116.055 driehoeken, een beugel 492, een lamp 1.600; elk is één gedeelde vorm. In het
webmodel telt een console 139 driehoeken. Webproef: 320.985 driehoeken (na #35 320.822), waarvan de perronzijde 110.162. De grens van
200.000 was al ruim overschreden; dit onderdeel voegt er 163 aan toe.

### #36 en #32 · Poort bij het machinegebouw en de hoogte van het hoofdperron (Claude Code, 23-12-2026)

Vervolg op #36 en #32: wat daar aan de noordkant was blijven liggen. Bij het machinegebouw staan nu de tweede poort, de gebogen muur met
sierhek en het erf met zijn muurtje. De doorgang naar het perron is een helling. En het hoofdperron ligt langs de gevel 10 cm lager.

| Gegeven | Dossier | Nu | Bron | Betr. |
|---|---|---|---|---|
| Poort en muur bij het machinegebouw | "Niet gebouwd" | gebouwd, zie [C6.4](boom/C_perron/C6_keermuren_en_hekken/C6.4_noordelijke_poort.md) | 959-3218, 3201 | A |
| Plaats van de poort | y 3 tot 7 | hart op y 6,08 (tekening) en 4,20 (peiljaar) | 3218; HUA 809779 | A; B |
| Hek op de gebogen muur | - | laag sierhek, stond er in de jaren dertig | RAN F58063 | A |
| Deksteen | - | drie treden: +0,90, +0,72, +0,54 | einde uit twee foto's | B; verdeling C |
| Drempel in beide poorten | niet genoemd | rollaag met een blok hardsteen voor de grendelstang | 3216, 3218 | A |
| Straat bij de poort | vlak | loopt op naar +0,70 bij de poort en +0,80 tot +0,90 aan de gevels | 3213, 3215, 809779 | B; verloop C |
| Doorgang naast het ketelgebouw | vloer met een stoep bij y 12 | helling van +1,15 naar +0,90 (zuid) en +0,85 (noord), geen stoep | 3213, 3215 | B |
| Vloer hoofdperron aan de gevel | +1,25 | +1,15 | RAN F65728 en F45949 | B |
| Plafond van de tunnels onder de sporen | vlak metselwerk (C) | zestien geklonken liggers met troggen ertussen | 959-3348-1 scan 09 (1:5) | A; afstand C |

**Het geschreven +1,25 is bewust niet gevolgd.** 3221 FF schrijft +1,25 aan de perrongevel, en 3202 ook. Op twee foto's van 1894 en 1895,
elk met een eigen camera, ligt de voet van de gevel op +1,11 tot +1,20. Het model volgt de foto's: 0,60 m boven het trottoir. Dat de
eigenaar daarvoor koos (23-12-2026), is doorgegeven door de agentsessie die het hem vroeg, met de maten van de tekeningen erbij. Alleen
de vloer tussen de gevel en kolomrij 1 is gezakt; `peil_z_m`, kap, kolommen, perronrand, sporen en middenperron zijn gelijk gebleven. Ook
de geschreven peilen rond de tunneltrap (+1,194 en +1,16) staan er nog; de vloer loopt daar 1 tot 4 cm naar op.

**Meetfout in 0.1.4 hersteld.** Van doorsnede GH (959-3209) stond in het dossier dat het perron 0,39 m boven het plein ligt. Die scan staat
1,0 tot 1,4 graden scheef. Rechtgezet is het 0,69 tot 0,80 m, en ligt de vloer van de vleugel gelijk met het perron. GH steunt dus het
geschreven +1,25 en niet een laag perron; de keuze voor +1,15 rust alleen op de foto's.

**De ligger onder de sporen (C4, #34).** Bij het middenperron bleef een blad liggen: de "Draagligger onder de Sporen". Hij is 10,50 m lang.
Dat is 0,50 m oplegging, de personentunnel van 5,00 m, de muur van 1,00 m, de bagagetunnel van 3,50 m en weer 0,50 m. Waar hij oplegt zijn de
nagelkoppen verzonken. Dat bevestigt de breedte van de bagagetunnel, die alleen op 3217 (1:200) stond. De nagels tellen op tot 10,50 m en
liggen gemiddeld 1,0 mm van de tekening. In het webmodel blijft dit plafond vlak.

**Toets.** 3218: poort, bocht, deksteen, koppen en hoekstenen vallen op de lijnen. Bij de eerste overlay lagen drie stukken van de muur
langs het erf 3 tot 11 cm te ver naar buiten; de knikpunten zijn daarna uit dwarsprofielen op de scan bepaald. 809779: met een
plaatselijke correctie van de camera (2,0 en −5,3 px, gemeten aan het machinegebouw) vallen de schampstenen, de bocht en het einde van de
muur op de foto. Vloer: op F65728 en F45949 valt de voet van de gevel op de lijn. Het hele hoofdperron is om de 2 cm afgetast op
gaten; er was er een, rond de neut van kolom −15 (uit #34), en die is dicht.

**Afwijkingen en open punten.** Op 3218 staat het machinegebouw 0,32 m noordelijker en 0,38 m dichter bij het spoor dan op 3215; de muur is
met het gebouw verschoven. Aanname (C): het hekje tussen het muurtje en de poort, het spijlenhek op de muur langs het erf en de ligging
daarvan in het peiljaar, en de vorm van de glooiing. Een boom van de bosstrook staat in het peiljaar net binnen het erf.

**Samengevoegd met `main`.** De bijgebouwen van deel D en het spoor van de M.B.S. (E4) staan nu naast de perronzijde. Het machinegebouw sluit
aan op poort, muurtje en erf. Conflicten in `LOGBOEK.md` en `bouw.py`: beide kanten bewaard. Het douane- en het bestelgoederengebouw rekenden nog met
een perron op 0,70 m; hun deuren, pompen en de drinkfontein staan nu ook op 0,60 m.

**De hal eindigt tegen het bestelgoederengebouw (WC8, #27).** Met deel D erbij valt de eindmuur op HUA 154648 (1918-1923): bogen, drielichten, de drie
smalle ramen in de top en de lamp. Twee verschillen in de muur zelf zijn gemeld bij #64: de deuren hebben hoge, smalle ruiten, en in de bogen onderin zijn
drie lichte blokken te zien waar het model er vijf heeft, plus twee aanzetstenen.

**De kijker op de telefoon.** `--three` nam de volle perronzijde mee: 4,0 miljoen driehoeken, tegen 0,65 miljoen toegestaan in de lichte
versie. Hij krijgt nu dezelfde lichte bouw als het webmodel. Ook zonder de perronzijde was die versie te zwaar aan texturen; dat is hier meteen
opgelost. Zie ronde 6 in `three/LOGBOEK_THREE.md`.

**Kleine herstellingen.** De muurpijler boven elke console was van onderen open (#27). Schuin metselwerk, zoals bij seinhuis P (#35), volgt nu de
oplossing uit #47 voor de torens; het aparte materiaal daarvoor is weg.

**Andere bestanden.** Nieuw: `perron/noordpoort.py` en `omgeving/glooiing.py`. `omgeving/__init__.py`: aanroep van de glooiing.
`keermuren.py`: aanroep, en de overgang bij een sprong als eigen functie. `perron.py`: de stenen van een rollaag liggen dwars op de muur, ook als
die schuin loopt. `gebouw.toml`: `[bouwdeel.keermuren.machine]`, `[omgeving.glooiing]`, de vloer, `perron_hoogte_m` en de rand van het
terrein in `[[omgeving.straten.blok]]` en `[bouwdeel.tunnel.plafond.ligger]`. `tunnel.py`: het plafond onder de sporen en de nagelkoppen. `over_foto.py`: optie `schuif` voor een plaatselijke correctie. Dossiers 0.1, 0.2, C, C2, C4, C5.2 en C6.

**Grootte.** Webproef: 324.664 driehoeken (na #27 320.985), waarvan de perronzijde 114.436. De grens van 200.000 was al overschreden; dit
voegt er 3.679 aan toe.

**Reparatie bij het samenvoegen (review-agent, 23-12-2026).** De vloer van de hal loopt nu ook onder de gevel van het douanegebouw door, zoals bij het
bestelgoederengebouw. De deuren liggen daar iets terug, en tussen de vloer en de dorpels zat een kier van ongeveer 10 cm. In de open doorgang van beide
gevels lag de bakstenen drempel op precies dezelfde hoogte als de perronvloer; hij ligt nu 2 cm lager, gelijk met de vloer van het portaal erachter.

### #27 en #34 · Twee besluiten: de lamp uit de hal, geen reclamebord (Claude Code, 24-12-2026)

De gebruiker koos op 23-12-2026 uit beelden met de mogelijkheden naast elkaar.

| Vraag | Besluit | In het model |
|---|---|---|
| Lampen onder de hoge kap (#27, C1.7) | dezelfde bol als in de stationshal | drie booglampen uit de code van de hal: bol met draadnet, bronzen dop en rand, stalen bus, dwarsstang met isolatoren, twee kabellussen |
| Reclamebord van Driessen boven de trap (#34, WC6) | niet plaatsen | ongewijzigd; het bord stond niet in het model |

**Toets.** Op HUA 154648 (1918-1923) meet de lamp in de perronhal bol 0,42 en rand 0,47 m; de lamp in de hal, gemeten op F65729 en F65730, 0,405 en
0,47 m. Bol, net, rand en de twee lussen vallen op de foto. Boven de bus is op de foto geen dwarsstang te onderscheiden, en de bus lijkt er smaller: dat
deel volgt de lamp in de hal (C). De lampen in de hal zelf zijn niet veranderd: voor en na zijn alle 4.756 vlakken gelijk.

**Andere bestanden.** `interieur_bogen.py`: het lamplichaam en de isolator zijn eigen functies, zodat hal en perron dezelfde code gebruiken.
`interieur_materialen.py` en `materialen.py`: de stoffen van de lamp, ook buiten. De vlakke kap van 1944 zit niet meer als keuze in `gebouw.toml`.

**Grootte.** Een lamp telt 3.010 driehoeken (was 1.600), als één gedeelde vorm; in het webmodel 120.

### #53 · Aanvulling: fries onder het dakhuis en de perronkant van de hoekgebouwen (Claude Code, 23-12-2026)

**Aanleiding.** Op F65726 stak de goot van het noordelijke hoekgebouw verder uit dan op de foto, en onder de dakhuizen stond nog het oude ronde friesje.

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Fries onder de dakhuizen, plein en perron | ronde boogjes, ca. 0,1 m te hoog, zonder band | zeven spitse nissen vanaf 12,07 m, met de kraagjes van F4, en een lichte band eronder die over de lisenen doorloopt | 3205, 3206, F65726, F65722, F33189 |
| Goot van de hoekgebouwen | bak 0,17 m, rand 0,28 m voor de lisenen | 0,13 en 0,21 m | 3205, 3207, F65726 |
| Perronkant boven de kap | alles in één vlak, fries en goot 0,12 m ervoor | dakhuis vooraan, het veld eronder en de hoeklisenen 0,12 m terug, de velden ernaast 0,24 m terug, met een inspringend hoekje aan de vrije kant | 3203, 3206, 3207 |
| Vakken van dat fries, met de vensters eronder | plaats op het blad | gerekend vanaf het dakhuis, 0,09 tot 0,20 m verschoven | 3206 |

**Zeven of acht nissen.** 3205 en 3206 tekenen er acht, de foto's tonen er zeven: F65726 in het noorden, F65722 en F33189 in het zuiden. De foto's zijn
aangehouden. Aan het perron laat geen foto het fries zien; daar is het aantal van het plein gebruikt (C).

**3206 is in de lengte gekrompen.** De vakken stonden op de maat van het blad, het dakhuis en de ankers op de as uit 3205. Nu staan ze ten opzichte van elkaar
zoals getekend. Het noordelijke blok ligt als geheel 0,24 m naast het blad, het zuidelijke valt erop.

**Fouten hersteld die er al zaten.** Onder elk kraagje van F4 ontbrak de onderkant (0,025 m diep). De kop van de goot viel naast het dakhuis samen met de
wang en gaf daar een donkere vlek.

**Toets.** Modellijnen over 3205, 3206 en 3207: nissen, band, velden en goot liggen op lijndikte, op de punten hieronder na. Naast F65726 en F65722 kloppen aantal
en vorm van de nissen en de doorlopende band. Voor- en achterkanten zijn nagelopen, geen nieuwe samenvallende vlakken. Detail 0, 1 en 2 bouwen, het
interieur past. Volledig model 739.132 driehoeken (was 737.110), webversie 210.540 (was 211.246). Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

**Wat nog niet klopt**
- De goot van het noordelijke hoekgebouw ligt aan de vrije kant nog ca. 0,11 m te ver naar buiten. Dat komt door de eindgevel: `x_rechts_m` is 54,80; 3205 geeft
  54,69, 3206 54,72 en F65726 54,67 tot 54,70. De hoekliseen eindigt op 3205 op 54,57, in het model op 54,67. Dat hoort bij A8.4.
- In het zuiden tekent 3205 de goot 0,05 tot 0,1 m verder uitstekend dan het gemiddelde dat is aangehouden.
- Op 3205 en 3206 eindigt het inspringende hoekje bovenaan met een kwartboogje. Dat is er nog niet.
- De lijst onder de balkondeur loopt op 3205, 3206, F65726 en F65722 alleen tussen de lisenen, in het model over de hele breedte van het dakhuis (A7.1, A8.1).

### #44 · Wapenbord boven de postingang (Claude Opus 5.6, 23-12-2026)

Het lege schild is vervangen door het gietijzeren bord "Post- en Telegraafkantoor" met het rijkswapen
(`bouwlib/beelden/wapenbord.py`, lijnen in `wapenbord_lijnen.py`). De eigenaar van het project koos het bewaarde bord in Winkel
als voorbeeld, met tekst en kleuren. De brievenbus, de kastjes en het witte bord zijn niet veranderd.

**Vorm.** In negen ronden overgetrokken: render en foto van Winkel in hetzelfde kader over elkaar, verschil bekeken, bijgesteld.
De laatste drie ronden gingen over de leeuwenkoppen en de manen. Wat nog afwijkt: de kroon, de kroontjes en de kleine leeuw zijn
gladder dan in Winkel, en het lint heeft minder plooien. De foto zelf staat niet in git en is niet als textuur gebruikt.

**Verwering.** Op verzoek van de eigenaar, naar de kleurenfoto van het bord in Winkel: 25 roeststrepen op de plaat (plaats, lengte en
sterkte gemeten op de foto, `STREPEN`), vuil in de kieren, vage vlekken en lichte slijtage op wat uitsteekt. Alles komt uit knopen
(`materialen.gietverf`), niet uit een beeld. Voor Nijmegen is dit een aanname (C). De acht materialen krijgen in de three.js-uitvoer
geen eigen textuur (`zonder_tegel`): daar gaat de verwering per hoekpunt mee, zodat het textuurgeheugen op de telefoon gelijk blijft.
De plaat heeft daar maar weinig hoekpunten, dus de smalle roeststrepen zijn er naar verwachting niet te zien (niet gebakken, niet getest).

**Toets tegen Nijmegen.** Het bord is met de onscherpte van de foto over F40145, F45951 en GN2935 gelegd. Plaats, onscherpte en
tonen zijn per foto gepast. Verklaard deel van het beeld:

| Wat er over de foto ligt | F40145 | F45951 | GN2935 |
|---|---|---|---|
| dit bord | 85 % | 81 % | 89 % |
| hetzelfde wapen ondersteboven | 78 % | 76 % | 87 % |
| een donkere vlek zonder vorm | 77 % | 74 % | 85 % |
| een leeg bord | 47 % | 64 % | 73 % |

**Maat.** Van F45951, met de speklagen, de deur en de sierankers als maatstok: 0,87 x 1,02 m, van 3,95 tot 4,97 m. Het lege
schild was 0,97 x 1,1 m.

**Driehoeken.** Renderversie 109.700 voor het bord (was 4.200). Webversie ongeveer 1.950 (was 420); samen met de rest van de ingang
uit de vorige ronde ongeveer 3.800 erbij (opgeteld, niet gebakken), budget 4.000. Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

**Wat nog niet vaststaat**
- Geen foto of document bewijst dat dit het bord was. Op de drie foto's is geen donkere tekst te vinden.
- De kleuren zijn die van Winkel. Op foto's van 1933 en 1934 is het bord in Nijmegen donker.
- Op F65726 en F45951 lijkt het drielicht eerder een venster met glas in lood dan metselwerk. Niet aangepast.

### #27, #63 en #64 · De hoeken van de perronhal dicht (Claude Code, 24-12-2026)

In beide hoeken van de perronhal stond tussen de perrongevel en de kopgevel van het bijgebouw een kier open, 0,2 m breed en van ruim 1 m
hoogte tot de kap (gevonden bij het nakijken van #188). Vanaf F45949 zag je er daglicht door.

**Welke muur loopt door.** De plattegronden 959-3203, 3213 en 3214 tekenen de kopgevel van het bijgebouw en de eindgevel van het hoekgebouw als
één muur. De perrongevel stopt ertegen. De voorgevels van 3213 en 3214 tekenen diezelfde muur in doorsnede.

| Onderdeel | Was | Nu | Bron |
|---|---|---|---|
| Kopgevel van beide bijgebouwen | hield op bij de zaal, Y 15,71 | loopt door tot de lisenen van de perrongevel, Y 15,50 | 3203, 3213, 3214 |
| Pinakel boven de perronkap | hield op bij Y 15,71, met 0,45 m lucht tot het hoekgebouw | loopt door tot het veld van het hoekgebouw, Y 15,26, vlak met de eindgevel | noordgevel 3214, zuidgevel en voorgevel 3213 |
| Laatste liseen van de eindgevels, onder de kap | hield op bij de perrongevel | loopt aan het plein door tot de hoekliseen van het bijgebouw | 3203 |
| Fries van de perrongevel | kopvlak precies in het vlak van de eindgevel: een zwarte streep van 0,1 bij 0,7 m onder de goot | geen kopvlak | - |

**Toets.** Doorsnede van het model op 2,6 m over 959-3203: de hoek is aan beide kanten gesloten. Render naast F45949 vanaf dezelfde camera: geen kier.
Stralen langs beide hoeken en 80.000 schuine stralen uit de hal: geen enkele gaat er nog doorheen (was een kwart tot een derde van de stralen die de hoek raken).

**Wat nog afwijkt**
- De hoekpenant aan het plein is 0,78 m (noord) en 0,87 m (zuid) breed. F45949 geeft 0,65 m, de bladen 0,56 tot 0,71 m.
- Dat komt doordat de bijgebouwen in het model ongeveer 0,15 m verder naar achteren staan dan op 959-3203. In de lengte staan ze ongeveer 0,35 m
  (noord) en 0,55 m (zuid) verder van het hoofdgebouw dan op dat blad. Ze zijn niet verschoven: dat raakt ook de kap en hoort bij D1 en D2.

### #192 · F9 Per ornament de scherpste bron (Claude Code, 24-12-2026)

**Gedaan**
- Alle gebeeldhouwde motieven in de hal, de wachtkamer 3e klasse en aan de gevels op een rij gezet in
  [F9](boom/F_terugkerend/F9_ornamenten.md), met per motief de scherpste uitsnede en de andere aanzichten.
- De plek van elk kapiteel en elke sluitsteen is met de gepaste camera's op alle foto's geprojecteerd. Zo kwamen er scherpere plekken boven dan die
  in het dossier stonden: het kapiteel van de grote zuil is op F65730 ruim anderhalf keer zo groot als op F65731.
- Nieuwe bron: HUA 152772 (ca. 1945), 155204 en 155205, de gevel na de brand.
- Het model is niet gewijzigd.

**Gevonden**
- De zuiltjes onder de luifel zijn van natuursteen; het model maakt ze van hout.
- De vier sluitstenen van de middenbogen verschillen: bladwerk aan de noordelijke rij, een leeuw en een kop aan de zuidelijke.
- De kapitelen van de gaanderij en de kapiteeltjes onder de ribben zijn maskers met een open muil.
- De kraagstenen van het boogjesfries aan het plein zijn kopjes.
- F65733 kijkt vanaf het perron naar het plein, in de noordelijke zijbeuk. Tot nu toe is hij gelezen als zuidelijke zijbeuk, vanaf het plein. Bij het
  passen van de camera op beide kanten was de restfout gelijk (mediaan 6 px op 1578 px breed), want de hal is bijna draaisymmetrisch. De
  onderdelen die per kant verschillen beslisten: sluitsteen, vensterdorpel, doorgang en muur.

**Wat nog niet klopt**
- De doorgang op de gaanderij aan het plein en de lagere schildrib berusten op de verkeerde kant van F65733. Dat hoort bij B1.3 en B1.4.
- Voor de zuidelijke sluitsteen aan de noordkant en het kapiteel in de wachtkamer is er geen scherpe bron.

**Volgende stap:** de gebruiker kiest in #192 welke ornamenten opnieuw gemaakt worden; elk krijgt een eigen issue.

### #196 · A5.4 Kapsalon in de linkervleugel (Claude Code, 24-12-2026)

In de laatste twee assen van de linkervleugel zat sinds 1926 een kapper. De buitenkant staat er nu: `bouwlib/kapsalon.py`, met de maten in
`[bouwdeel.kapsalon]`. Dossier: [A5.4](boom/A_buitenkant/A5_linkervleugel/A5.4_kapsalon.md).

| Onderdeel | Was | Is | Bron |
|---|---|---|---|
| Venster as 8 | als de andere vensters | ruiten 1,50 m breed, lichte tussenregel, vitrage boven en onder, witte letters COIF en FEUR | GN8178 |
| Tussen as 8 en 9 | leeg | gestreepte kapperspaal met bol, aan twee beugels | GN8178, GN8177 |
| Zonnescherm | los scherm op as 8 | platte kast over beide assen, met één breed scherm met het woord Coiffeur; opgetrokken (keuze van de gebruiker op 24-12-2026, voor nu), te openen met `stand` | kast GN8178 en GN285, scherm HUA 809779 (1935); het doek van F33007 (1930) is te kiezen met `doek` |
| Deur as 9 | naar 959-3205 | bredere ruiten, ronde bovenhoeken, vitrage in de buitenste ruiten en het bovenlicht | GN8178, GN8177 |
| Stoep | treden van 0,15 m, de onderste 0,06 m boven het plein | vier treden met een neus op 0,72 / 0,56 / 0,40 / 0,24 m | GN8178; 959-3205 bevestigt de vorm |

**Tekening en foto.** De verbouwing is van na 959-3205, dus de foto gaat hier voor. De indeling van de deurbladen is op beide gelijk en komt van het blad.

**Standpunt GN8178.** Nieuw in `gebouw.toml`, met 23 punten en 6 speklaagranden. Rest 4 px op 3993 px, mediaan 2 px (0,03 m). Dat lukt alleen met
`hoogteschaal` 0,949: op deze foto is de voorgevel ca. 5% lager ten opzichte van zijn breedte dan in het model. Los daarvan kwam uit GN8177 0,960 en uit
F33007 0,967. Aan de tekening ligt het niet: op 959-3205 liggen de speklagen van de linkervleugel op 59,8 px per meter, tegen 59 in de breedte. De
oorzaak is niet gevonden. De hoogten van de kapsalon hangen daarom aan de speklagen en de dorpel.

**Uitval van het scherm: eerst fout, nu 1,4 m.** Uit F33007 alleen kwam 0,9 m; een smaller doek dichter bij de muur geeft daar hetzelfde beeld. Met
F33035 erbij, dat van de andere kant kijkt, past alleen ca. 1,4 m.

**Tweede ronde: het doek van 1935** (eigen pull request). Het scherm blijft opgetrokken; dit is het doek dat hangt als je het opent. De eerste versie volgde F33007, dat het archief op 1930 zet. De luchtfoto HUA 809779 (archief: 1935) laat een ander doek zien:
korter, met een kleiner woord dat hoog begint en eindigt en daartussen laag is. Die foto ligt in het peiljaar en gaat dus voor. De camera is opnieuw geijkt op zes
ankers en zes dakkapellen van deze vleugel, rest ca. 1 px (0,1 m). De kast, die van GN8178 komt, valt op de luchtfoto vanzelf op zijn plaats. Het doek is
rechtgezet uit twee scans van dezelfde opname; daarop is ook één naad over de lengte te zien. Het woord is niet te lezen: Coiffeur is een aanname. De zijwang
loopt van voren bijna vlak naar achter en gaat pas bij de muur omhoog; zo is hij nu ook gebouwd.

**Losse schermen van as 5 tot en met 7** (zelfde pull request). Ze zijn opgetrokken: keuze van de gebruiker op 24-12-2026, voor nu. De maten hieronder gelden als je ze opent. In het model hingen ze 1,1 m naar beneden, zonder strepen, met geschatte maten. Op HUA 809779 zijn ze met
dezelfde camera gemeten: voorrand op 3,3 m, 1,75 m breed, uitval 1,4 m op as 6 en 7 en 1,0 m op as 5, met dichte wangen. F33007 geeft dezelfde bocht. Donkere banen om de
0,45 m staan op twee scans van de luchtfoto op dezelfde plaats (samenhang 0,93 tot 0,98), dus het zijn geen sporen van de scan. Dossier A5.1 noemde nog een scherm op as 8 en
vijf treden voor de deur; dat is rechtgezet.

**Toets.** Modellijnen over GN8178 (scherm opgetrokken) en F33007 (scherm open), en een aanzicht op schaal naast 959-3205. Volledige bouw op
detail 0, 1 en 2 zonder fouten. Renderversie van de linkervleugel: 7.400 driehoeken erbij. Webversie: 726 erbij, budget 1.500; de twee nieuwe
materialen krijgen in de three.js-uitvoer geen eigen textuur (`zonder_tegel`). Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

**Wat nog niet vaststaat**
- Afstand van de paal tot de muur en de beugels (C): ook GN8177 geeft geen uitsluitsel.
- Kleuren van de paal, het scherm en de letters (C): alle foto's zijn zwart-wit.
- De tekst en de letters op het doek van 1935 (C): alleen de omtrek van het woord is te zien.

**Gezien, niet gewijzigd**
- Op HUA 809779 staat voor as 1 tot en met 4 een terras met één groot, gestreept scherm; op F33035 hangt bij as 1 ook een open scherm. Het terras ontbreekt in het model.

### #36 en #35 · De poort bij het machinegebouw op de plek van de tekening (Claude Code, 24-12-2026)

Twee punten uit C6 en C5 waren nog open. De eigenaar vroeg eerst om meer materiaal en besloot daarna op 24-12-2026.

| Punt | Wat er gevonden is | Besluit van de eigenaar |
|---|---|---|
| Plaats van de poort (C6.4) | Op luchtfoto F58064 (ca. 1927-1930) loopt het lage hek door waar het model de poort had. Poortstijl, hekstijlen en treden vallen samen met 959-3218. Op 809779 past een donkere streep op y 4,4 tot 4,5 bij de rechterstijl van de tekening. | Naar de plek van de tekening |
| Hokje Plaatskaarten (C5.3) | Het staat op de kaarten van 1919 en 1946. Geen enkele foto toont het, dus het uiterlijk is aangenomen (C). | Blijft staan; model niet veranderd |

**Eerdere aanname die niet houdt.** De poort is in #188 1,88 m naar het plein gezet, omdat twee witte vlekken op 809779 voor de schampstenen zijn
gehouden. F58064 spreekt dat tegen. Wat de vlekken wel zijn, is niet bekend.

| Onderdeel | Was | Nu | Bron | Betr. |
|---|---|---|---|---|
| Hart van de poort | y 4,20 | y 6,08 | 3218, 3201, F58064 | A |
| Gebogen muur met laag hek | 4 vakken, eindigt in de bocht | 6 vakken: 2 op +0,54, 3 in de bocht op +0,72, 1 op +0,90 | 3218; sprong en stijlen op F58064 | B |
| Hekje tussen gevel en poort | spijlenhek van 1,6 m (C) | vervallen: het stootblok staat tegen het muurtje, zoals op 3218 | 3218 | A |
| Muur langs het erf | meegeschoven met de poort (C) | op de lijnen van 3218 | 3218 | A |
| Straat in de poort | +0,70 | +0,80, gelijk met de gevel; daarna daalt hij langs de muur | 3215; verloop aangenomen | B; verloop C |

De twee standen `tekening` en `peiljaar` van deze poort zijn samengevoegd tot een. De schakelaar `toestand` in `[bouwdeel.keermuren]` gaat nu alleen
nog over de zuidelijke muur.

Onder het stootblok was de kopse kant van de vloersteen open. Dat viel op nu de straat daar lager ligt. Hij is dicht, ook bij de zuidelijke poort.

**Toets**
- `hulp/over_scan.py`, blad `machine_3218`: poort, muur, deksteensprongen en alle vakken van de erfmuur liggen op de lijnen van de tekening.
- `hulp/over_foto.py` op F58064: de linker poortstijl, de stijlen van het lage hek en de deksteensprong in de bocht vallen samen, 0,05 tot 0,13 m.
- 186.000 stralen van boven op een raster van 3 cm rond de poort en het erf: geen gaten in straat of terrein.
- Detail 0, 1 en 2 bouwen zonder fouten. De poort kost 3.700 driehoeken meer: het lage hek is twee vakken langer.

**Wat nog afwijkt**
- Het hek langs het erf ligt op F58064 lager en dichter bij de bosstrook dan in het model. Op de plek van 3218 is het verschil 0,65 m in hoogte.
  Het terrein van de bosstrook zou daarvoor mee omlaag moeten (deel E).
- 809779 is de foto die het dichtst bij het peiljaar ligt. De witte vlekken daarop zijn nog niet verklaard.

**Verder gevonden**
- Seinhuis P stond er in 1913, 1919, 1946 en 1956, dus ook in het peiljaar.
- In oktober 1932 is een wachtlokaal met restauratie op het tweede perron gegund (HUA 916-1622). De tekening is niet gescand, dus het is niet gebouwd.

**Nieuw in `gebouw.toml`:** het geijkte standpunt `F58064` (gemiddeld 3,6 px, hoogstens 0,5 m op twaalf punten).

### #195 · Hoofdmaten: hoe lang en hoe hoog was het hoofdgebouw? (Claude Code, 24-12-2026)

Alleen onderzoek. `gebouw.toml`, `bouw.py` en `bouwlib/` zijn niet gewijzigd. Tabellen en marges: [0.1.1 en 0.1.9](boom/0_algemeen/0.1_beslispunten.md).

**Gevonden**
- **De scans van HUA 959 zijn in de hoogte uitgerekt.** Op 3217 en 3221 staan in beide richtingen geschreven maten. Daar is een meter in de hoogte
  4,6 tot 4,8% meer pixels dan in de breedte. Het model gebruikte voor beide 59 (of 118) px/m.
- **Hoogte:** de gevel van het model is ca. 3,5% te hoog (2 tot 4,5%). Goot middenbouw 12,75 m ± 0,2 in plaats van 13,2 m.
- **Lengte:** waarschijnlijk 113,9 m ± 0,5 in plaats van 112,9 m, niet zeker. De krant noemt 113 m, de verwoestingskaart van
  1946 geeft 111,7 m ± 1,6.
- **Hal:** niet beslist. De gevel waar hij mee vergeleken werd is te hoog; de hal zelf kan nog 0 tot 2% te laag zijn.

**Wat niet lukte**
- De luchtfoto van 1936 ijken op bewaarde panden: de passing gaf geen eenduidige schaal. De middenperronkap is als toets gebruikt.
- Baksteen als toets op vervorming: alleen op GN11218 zijn lagen en stootvoegen allebei leesbaar, een tweede afdruk ontbreekt.
- Een kadastrale kaart van na 1894 is niet online gevonden. De andere kaarten zijn te grof of hebben geen toetsbare schaal. AHN is van na de sloop.
- Topgevel en vleugels zijn niet apart gemeten.

**Keuze van de eigenaar:** de lengte blijft voorlopig 112,9 m; de goot van de middenbouw komt op 12,65 m
en de rest van de gevel ca. 4% lager. Nok, topgevel, vleugels en diepte worden eerst nagemeten. Uitvoeren gebeurt in een eigen taak; het model is hier niet gewijzigd.

### #205 · B1.1 Raamnissen van de hoge vensters (Claude Code, 24-12-2026)

De nissen om de hoge vensters aan het plein en het perron waren kaal. Op F65733 (1892) is er een van dichtbij te zien, op F65730 de andere kant.

**Gedaan**

| Onderdeel | Was | Nu | Bron |
|---|---|---|---|
| Boog boven het venster | glad pleister | vijf donkere blokken die de nis in lopen, met een dunne voeg om de boog | F65733, F65730, F65729 |
| Vorm van de nis | geboorte en kruin geschat uit 959-3205 | cirkelboog gemeten: straal 1,38 m aan het plein; aan het perron ronder, en in de middenbeuk hoger | F65733, F65730 |
| Rand om elk licht | één schuine kant | profiel: sponning, vlak, schuine kant naar het glas | F65733 |
| Vensterbank | vlakke borstwering | schuin, met twee rijen van tien donkere tegeltjes | F65733, 959-3211 |
| Roeden | alleen de zware | halverwege steeds een dunne | F65733 |
| Middenstijl | 0,14 m | 0,20 m van glas tot glas | F65733, F33161 |
| Nis naast de klok | boog 0,15 m te laag aangezet, banden 0,20 tot 0,45 m te hoog | boog met een cirkel gemeten; banden gelijk met de zijmuur van het risaliet, ook op de penanten naast de klok; band boven de nis | F65729, F33161 |
| Banden op de pleinwand | 0,14 tot 0,30 m hoger dan de steenlagen in de bundels | op dezelfde hoogte, met een band boven de nis; ze lopen de nis in | F65733 |

**Toets.** Venster, nis en banden naast F65733, F65730, F65729 en F33161 gelegd. De vier banden liggen binnen 2 cm op F65733. F65729 geeft voor de roeden van een ander venster dezelfde
hoogten als F65733 (9,58 en 8,88 tegen 9,60 en 8,89 m): twee foto's bevestigen elkaar. De boog van de lichten en de
plaats van de blokken ten opzichte van het glas kloppen. Geen nieuwe samenvallende vlakken in de hal.

**Wat nog afwijkt**
- Het hele venster staat 0,2 tot 0,35 m hoger dan op de foto's, omdat het vastzit aan de gevel. De gevel wordt in een eigen taak verlaagd (goot 12,65 m,
  beslispunt 0.1.9). Roeden en voet komen nu rechtstreeks uit `gebouw.toml` (`gevelmaten`), en de nis staat ten opzichte van de kruin van het gevelraam:
  die schuiven dan vanzelf mee. `raam_m`, `deur_m`, `koppen_m` en de hoogten van het klokvenster zijn vaste getallen en moeten met de hand mee.
- Doorgerekend met die goot en een vloer op 0,64 m (#206): zakt de hele hal met de vloer mee, dan komen de roeden binnen 0,04 m van F65733. Blijven de wanden
  staan, dan komen ze 0,10 tot 0,14 m te laag. Zwakke toets: 1% in de hoogte van de hal is 0,08 m.
- Zolang het venster te hoog staat, blijft er aan het plein 0,33 m ruimte tussen de onderste blokken en de band waar ze op de foto op staan.
- De middenstijl is anders gebouwd dan getekend: 0,20 m op twee foto's en twee vensters, 0,15 tot 0,185 m op 959-3205 en 959-3211. De opening blijft 1,60 m aan het plein, een licht wordt 0,70 m breed. De foto is gevolgd; aan de gevelkant stond hij al op 0,20 m.
- De boog aan het perron is gemeten op een foto die er schuin langs kijkt (C). De vensterbank aan het perron en in het risaliet is overgenomen van het plein (C).

**Na de eerste bouw verbeterd**
- Middenstijl onder de klok: het ronde zuiltje van de gevel stak door de nieuwe kant heen. De stijl is nu 0,235 m breed in plaats van 0,165 m, gemeten op F33161; daardoor past de kant eromheen.
- Vensterbank: achter de raamplaat zat een spleet van 2 cm, en de nis om de klok had geen bank. Op beide plaatsen keek je naar buiten. Dicht; alle 18 hoge vensters nagelopen, van binnen, van buiten en steil van boven.
- Nog niet goed: van plaat tot glas is het onder de klok 0,06 m, tegen 0,11 m op 959-3211 en ca. 0,16 m op F33161. Het glas van de gevel ligt er te ver naar binnen; staat bij A2.1.
  Daardoor steekt ook het kopje van het gevelzuiltje daar nog hoogstens 1,7 cm door de stijl.
- Naad tussen de tegeltjes 0,010 m in plaats van 0,016 m (F65733).

**Hersteld: de rek van oude afdrukken (`hoogteschaal`).** Sinds #117 werkte die niet in elk script gelijk. Nu geldt één afspraak, beschreven in
`hulp/zoek_camera.py`: de hele foto rekt mee, ook de verschuiving van de lens. Nagerekend op de ijkpunten, en daarna getoetst met echte overlays van beide foto's.

| Foto | Wat er mis was | Fout | Nu |
|---|---|---|---|
| GN8178 | `over_foto.py` telde de rek dubbel | 5 px omhoog tot 70 px omlaag | hoogstens 0,2 px |
| GN8178 | `render.py` rekte de verschuiving niet mee | 8 px | 0 px |
| RAN 2167896695 | `over_foto.py` telde de rek dubbel | 7 tot 25 px omhoog | hoogstens 0,2 px |
| F65731, F65733 | gepast met de verschuiving los van de rek | 32 en 26 px tussen `render.py` en `zoek_camera.py` | verschuiving in `interieur.toml` omgerekend, beeld gelijk (0,02 px) |

De maten in het model veranderen hierdoor niet.

**Hersteld: het geschilderde wapen naast de voorgevel (#11).** Sinds #117 (69cd324d) liep het geschilderde vlak door tot in de hoek van de nis, 2 cm voorbij zijn beeld,
en daar stopte de kijker op. Op F65729 houdt de geschilderde rand op bij y -0,73 en ligt de hoek op -0,78, met kale muur ertussen. Een geschilderd vlak houdt nu altijd op bij
de rand van zijn beeld. Nagerekend voor alle negen schilderingen: geen enkele steekt er nog buiten; de acht op de kopwanden zijn gelijk gebleven.

**Gevonden.** De nis met het wapen in de zijwand van het risaliet (B1.11) heeft op F65729 dezelfde blokken: ze lopen daar de nis in, en er loopt een
voeg om de boog. In het model staan ze los boven de nis.

### #206 · A2.5 Vloer van de hal, stoep en pleindeuren op 0,64 m (Claude Code, 24-12-2026)

De stoep was te hoog en vanuit de hal stapte je 15 cm omlaag naar het perron. De eigenaar koos op 24-12-2026 voor 0,64 m boven het trottoir.

| Onderdeel | Was | Nu | Bron | Betr. |
|---|---|---|---|---|
| Vloer van de hal, stoep, zijstoepen, drempels | 0,75 m | 0,64 m, één getal: `hoogte_vloer_m` | GN11218, F45949, 3209 | B |
| Optreden | 4 × 0,19 m | 4 × 0,16 m | GN11218 | B |
| Stap van de hal naar het perron | 0,15 m | 0,04 m | F45949, 3209 | B |
| Latei boven de pleindeuren | 2,85 m boven de vloer | 3,60 m boven het trottoir (`latei_m`), zelfde plek | 3205 | A |
| Deurblad | 2,84 m | 2,95 m: vult de opening, de indeling rekt mee | gevolg van de vaste latei | C |
| Vensters en deuren in de hal | boven de vloer | op hun plek in de gevel (`gevelpeil_m`), dus 0,11 m hoger boven de vloer | 3205, 3210 | B |
| Steenbanden in de hal | boven de vloer | zakken met de vloer mee | F65733 | B |

**Afwijking van de tekening.** 959-3205 tekent de stoep op 0,75 m. De foto en de drempel aan het perron geven een lagere vloer. De hele afweging staat in
[A2.5](boom/A_buitenkant/A2_middenrisaliet/A2.5_tochtportaal_en_bordessen.md).

**Wat GN11218 wel en niet bewijst.** Met een camera op de gevel, waarin de verticale schaal en de hoogte van de trap vrij zijn, liggen de randen van
de vier treden 0 tot 4 cm van de foto (met 0,75 m was dat tot 11 cm). Die oplossing zet de gevel 6 procent lager dan het model. Met het vaste standpunt
`GN11218` uit `gebouw.toml` is het andersom: daar ligt de nieuwe trap 4 tot 8 cm te laag en paste de oude tot op 3 cm. Dat standpunt is mede op de
oude trap geijkt en is dus geen eigen bewijs. Het moet opnieuw worden geijkt als de gevel lager wordt (0.1.9).

**De banden horen bij de hal.** De opdracht legde ze eerst vast aan de gevel. Ze lopen door op de bundels en op de zijmuur van het risaliet, dus daar
zou dan een sprong van 0,11 m in zitten. Met de gevel op 95,8 procent en meezakkende banden liggen de roeden van de hoge vensters op hoogstens 4 cm na
zoals op F65733 (rekening in #206). Bij de lage vensters blijft dan een verschil van 6 tot 9 cm over tussen tussendorpel en band; dat is voor 0.1.9.

**Ook gedicht.** Onder de twee lage perronramen op x ±3,3 m hield de vloer van de hal op bij het wandvlak. In de nis keek je langs de plint tot op het
terrein. Dat gat zat er al. De vloer loopt nu door tot onder de borstwering.

**Toets**
- Stoep op GN11218, voorgevel op schaal bij 959-3205, hal bij F33161 en F65729, en een doorsnede van plein tot perron, steeds voor en na.
- Kierentoets met stralen langs de rand van de vloer: 0 gaten (voor de wijziging 540 treffers, allemaal bij de twee lage perronramen).
- Detail 0, 1 en 2 bouwen zonder fouten (5.414.647 driehoeken op detail 2, met interieur). De webversie van buiten en van binnen bakt zonder fouten,
  op lage kwaliteit als proef; `voorbeeld/` is niet vernieuwd.

- **Nog niet gebouwd of gerenderd:** de banden zijn na deze bouwen omgezet. Alleen de rekenstap is los van Blender getoetst: vensters, deuren en klok
  schuiven 0,11 m, de banden niet.

**Wat nog afwijkt**
- Het deurblad is 0,11 m hoger dan op GN11218 en de vensters in de hal liggen 0,11 m te hoog boven de vloer, ook ten opzichte van de banden. Dat lost
  grotendeels op als de gevel ca. 4 procent lager wordt (0.1.9).
- De vleugels, hoekgebouwen en toren liggen nog op 0,75 m. De deuren tussen hal en vleugels zijn dichte panelen, dus het verschil is nu niet te zien.
  Voorstel: ook 0,64 m (0.1.4).

**Buiten de lijst van het issue gewijzigd:** de dossiers A1.3 en A1.4, omdat `deur_hoogte_m` daar bij naam staat en het deurblad van maat verandert.

### #214 · 0.1.4 Vloer van de vleugels en hoekgebouwen op 0,64 m (Claude Code, 24-12-2026)

De eigenaar koos op 24-12-2026 om de vloer overal gelijk te maken met de hal (#206).

| Onderdeel | Was | Nu | Bron | Betr. |
|---|---|---|---|---|
| Vloer van beide vleugels en beide hoekgebouwen | 0,75 m | 0,64 m (`hoogte_vloer_m`) | 959-3209: gelijk met het perron | B |
| Wachtkamer 3e klasse: vloer, zuilen, betimmering, plafond, perrondeuren | boven de vloer | zakken 0,11 m mee | F33162 | A, ten opzichte van de vloer |
| Vensters van de wachtkamer | in de gevel | zelfde plek, dus 0,11 m hoger boven de vloer | 959-3205, 959-3207 | A |

Dit getal wordt nu alleen in de wachtkamer 3e klasse gebruikt. In de andere ruimten is nog niets gebouwd.

**De drempels aan het plein zijn niet verlaagd.** Het plan was om de ingangen van de kapsalon, de post en de zuidtoren mee te laten zakken. De foto's
spreken dat tegen. De drempel van de postingang ligt op GN8177 op 0,78 m en op F65726 op 0,76 m, met camera's die op de vijf speklagen van dat risaliet
zijn geijkt (rest gemiddeld 0 en 1 px). Met 0,64 m zou hij op GN8177 7 px te laag liggen. De bovenste trede van de kapsalon is op GN8178 al op 0,72 m
gemeten. De ingangen blijven dus zoals ze waren. De tabel staat in [0.1.4](boom/0_algemeen/0.1_beslispunten.md).

**Toets, zonder Blender**
- De ruiten van de wachtkamer komen tot hoogstens 5,52 m, de onderkant van de liggers ligt nu op 6,07 m: geen venster valt achter het plafond.
- De vloer begint op het binnenvlak van de wanden, en de wanden beginnen op de vloer. Beide gebruiken hetzelfde getal.

**Gebouwd en gerenderd** (middag van 24-12)
- De wachtkamer is voor en na de wijziging gerenderd en naast F33162 gelegd. Zuilen, betimmering, toonbank en plafond zijn als geheel gezakt; de vensters
  staan nu 0,11 m hoger boven de vloer.
- Kierentoets met stralen langs de voet van alle vier de wanden (om de 1 cm, tot 6 cm hoog) en een raster van 5 cm over de vloer. Er is één gat: onder
  de deur naar de gang zit een spleet van 1,5 cm hoog en 1,1 m breed, met daarachter geen vloer, want de gang is nog niet gebouwd. Vóór deze wijziging was
  de spleet even groot. De naden hoger in de wanden en langs het plafond zijn niet getoetst.
- De kruin van het plafond ligt op 6,39 m; dat was 6,50 m.

**Wat nog afwijkt**
- De drie deuren naar het perron staan binnen niet recht achter de openingen buiten: 0,41, 0,57 en 0,69 m naast elkaar. Daardoor is de helft van hun
  ruiten donker. Dat was al zo sinds #47: buiten volgen de vakken de pijlers op F65728 en F45949, binnen staan de deuren nog op 959-3203. Oplossen kan
  pas als de lengte van het gebouw vaststaat (0.1.9).
- De drempels liggen 0,08 tot 0,15 m boven de vloer binnen. Dat is nu nergens te zien, maar moet zijn opgelost voordat de kapsalon, het postkantoor of
  het trappenhuis van de zuidtoren wordt gebouwd.

### #218 · E4.2 Tramhuisje van binnen dicht (Claude Code, Opus 5.6, 24-12-2026)

In de kijker keek je dwars door het tramhuisje heen: van binnen was het leeg, en de kijker tekent alleen de voorkant van een vlak.

**Bronnen.** Op GN8177, GN8179, F93148 en GN1169-A is er nergens een doorkijk. GN8177 toont in de zuidhoek een etalage met waar.
Het lichte vlak op de noordoosthoek van GN1169-A leek eerst metselwerk. Dat klopt niet: het patroon is korrel van de scan en zit ook in
de lucht en het houtwerk. De hoek blijft daarom glas.

**Gedaan.** `_binnen()` in `bouwlib/omgeving/tramhuisje.py`: plafond, binnenkanten van plint, stijlen, deuren en portalen, de schoorsteen
tot de vloer en vier tussenwanden van de schoorsteen naar de rand van elk hoekraam. Alle maten volgen uit `[omgeving.tramhuisje]`.
De buitenkant is niet gewijzigd. 232 driehoeken erbij, geen nieuw materiaal.

**Toets.** 40.000 willekeurige kijklijnen rond het huisje, van ooghoogte en van 6 m hoog, op 6,5 tot 25 m van het midden. Van de lijnen die een
ruit raken ging 52% dwars door het huisje, nu 1,0%. Dat zijn geen spleten: die lijnen gaan binnen één vertrek van het hoekraam naar een
raam ernaast, of andersom. In de eerste versie kwam de tussenwand midden in het hoekraam uit; toen was het 1,9%, vooral van hoekraam naar hoekraam.

**Blender.** Gerenderd uit de proefbouw van het hele station, met het glas alleen voor het beeld helder gemaakt: op drie standpunten geen
doorkijk of gat, en de buitenkant is gelijk. In de gewone renders is het glas donker en verandert er dus niets.

**Aangenomen (C):** de indeling, het groene hout en de diktes van plint (0,20 m) en tussenwand (0,08 m). Er is geen plattegrond.

**Nog te doen.** De nieuwe vlakken liggen in de zone buiten en staan pas in de kijker na de eerstvolgende bak daarvan.

### #195 · Nameting van nok, topgevel, vleugels en diepte (Claude Code, 24-12-2026)

Voorbereiding op het aanpassen van de hoofdmaten; aan het model is nog niets gewijzigd. Tabel met bronnen en marges: [0.1.9](boom/0_algemeen/0.1_beslispunten.md).

- **Diepte:** middenbouw 15,0 m (was 15,5), vleugels 13,6 m (was 14,05). 959-3201 is geijkt op 35,70 m aan geschreven maten van 3217.
- **Hoogte:** nok middenbouw 18,3 m, topgevel 21,4 m, nok dwarskap 22,05 m; vleugels goot 7,4, knik 10,5 en nok 11,2 m.
- Geen van de maten wijkt duidelijk af van wat de eigenaar heeft gekozen (goot 12,65 m, rest ca. 4% lager).

- **Aanvulling na de review:** hoekgebouwen 14,6 m diep (was 14,9), nok 17,6 m; torens en luifel nagelopen. De perrongevel blijft staan en de
  pleingevel schuift 0,5 m op, want bijgebouwen, kap en sporen liggen aan de perrongevel vast (959-3201). De borden en de perrongevel onder de kap
  houden hun hoogte. In 0.1.9 staat de lijst van wat wel en niet meeschaalt.
- **Hal:** de hoogten binnen blijven. De roeden van de hoge vensters op F65733 (meting van sessie B, vergelijking van de review-agent) kloppen op
  0,04 m met de lagere gevel. Een ondiepere hal verandert dat niet, en verklaart ook het meeste van de rek op de foto's uit 1892.
- **Halfoto's tellen niet als bewijs** (bijgewerkt, zelfde dag): zij kunnen rek van de afdruk en hoogte van de hal niet uit elkaar houden. De hoogten in de hal blijven als keuze, marge ca. 3%.
- **GN11218 opnieuw geijkt op breedten: onbeslist.** De controlebreedte week 2,1% af, meer dan de vooraf gestelde 1%. De verlaging rust op de tekeningen en GN8178. Zie 0.1.9.
- **Toren en hoekgebouwen nagerekend op GN8178 en GN8177** (zelfde dag): traptoren goot 16,8 m (was 17,1), spits 24,1, top 28,2; nok hoekgebouwen 17,7 m (was 17,6); zuidtoren 15,4 en 22,9 m,
  nu C. F33007 vervalt als bron voor hoogten.
- **Voorwand van het risaliet** (zelfde dag, vraag van de review-agent): op 3210 en 3211 steekt het gevelvlak 2,77 m uit, op GH 2,73 m. Voorstel 2,75 m met een wand van 0,61 m. Met alleen de
  factor 0,968 zou de wand binnen 0,07 m te ver naar binnen staan. De ruimte tussen raamplaat en glas onder de klok komt niet door de plaats van de wand maar door de diepte van het glas. Zie 0.1.9.
  3210 en 3211 spreken elkaar niet tegen: het wandvlak ligt op beide op dezelfde plek en de wand is boven en beneden even dik. De afwijkende aflezingen horen waarschijnlijk bij andere randen.

**Keuze van de eigenaar (24-12-2026):** hij volgt het advies voor de gevelhoogte: goot middenbouw 12,65 m, de rest van de gevel x 0,958, met de eigen waarden uit 0.1.9.

**Schaaltabel klaargezet (Claude Code, 24-12-2026).** `schaal.toml` zegt per maat uit `gebouw.toml` welke factor hij krijgt en van welk blad hij komt; `bouwlib/schaal.py` controleert dat
en kan omrekenen. Nog niet aangesloten, dus het model is gelijk gebleven. Elke maat valt onder precies één regel; een maat zonder blad, met een onbekend blad of onder twee regels geeft een fout.
De uitkomst komt overeen met de tabel in 0.1.9. De hoekgebouwen krijgen een eigen dieptefactor (0,980), want met 0,968 kwamen ze op 14,42 m in plaats van 14,6 m. Alle maten die meegaan staan in
[0.1.9_matenlijst.md](boom/0_algemeen/0.1.9_matenlijst.md), met onderaan de punten om bij de bouw na te gaan.

**Dakkapellen en aansluiting op de perronkap (Claude Code, 24-12-2026).** De dakkapellen en de noklijnen volgen gewoon de factor 0,968; het eerdere voorstel voor de noklijnen (3,45 en 11,65 m) rekende vanaf
een verkeerd beginpunt en vervalt. De hoogbouw past met de factor boven de goot van de kap. Bij de vleugels komt de dakrand 0,05 m onder de rand van die goot; daar komt de dakrand op 7,44 m (akkoord review-agent). De latei van de pleindeuren
krijgt geen factor en blijft 2,85 m boven de vloer. Zie 0.1.9.

**Perrondeuren wachtkamer 3e klasse (Claude Code, 24-12-2026):** open punt. De binnendeuren naar de gevel schuiven past niet: ze botsen dan met de muurpijlers. De oorzaak zit in de zuidelijke eindmuur,
die in het model 0,66 m te dicht bij de laatste deur ligt. Zie 0.1.9.

**Main binnengehaald en de schaaltabel afgemaakt (Claude Opus 5.6, 24-12-2026).** De 80 nieuwe maten uit #205 en PR 210 tot 221 hebben een regel, en alle punten op "nagaan" zijn ingevuld (0.1.9).
Hellingen, volgorde van hoogten en deuren onder hun bovenlicht zijn nagerekend zonder Blender. De tabel is nog niet aangesloten: het model is gelijk aan main.
De postingang bleek geheel uit vaste maten in de code te bestaan en viel daardoor buiten de tabel. Alles wat met de hand moet, staat als handlijst in 0.1.9.

### #195 · Hoofdmaten gebouwd (Claude Opus 5.6, 24-12-2026)

**Wat er is veranderd.** `schaal()` rekent de bladmaten bij het inlezen om naar de gebouwde maten. De getallen in `gebouw.toml` en `interieur.toml` blijven dus wat er op het blad staat.

| | Was | Is |
|---|---|---|
| goot middenbouw | 13,2 m | 12,65 m |
| nok middenbouw | 18,61 m | 18,3 m |
| punt topgevel | 22,2 m | 21,4 m |
| vleugels goot / nok | 7,72 / 11,76 m | 7,4 / 11,2 m |
| hoekgebouwen goot / nok | 12,2 / 18,2 m | 11,7 / 17,7 m |
| diepte middenbouw / vleugels / hoekgebouwen | 15,5 / 14,05 / 14,9 m | 15,0 / 13,6 / 14,6 m |

De perrongevel blijft staan, de pleingevel schuift op. De hal is minder diep, houdt zijn hoogten en ligt 0,64 m boven het trottoir. Bijgebouwen, perrons en kap zijn niet gewijzigd.

**Toets.**

- **Tekening:** aanzicht op schaal over 959-3205, met 58 px/m in de breedte en 61,6 px/m in de hoogte. Goten, vensters, luifel en torens vallen op de lijnen. De nok van de middenbouw ligt
  hoger dan getekend; die hoogte komt van GN8177 en GN8178. Het blad is ook de bron, dus dit toetst de bouw en niet de maat.
- **GN8178** past nu zonder de hoogteschaal van 0,949 die de camera eerst nodig had. De foto telde mee bij de keuze van de hoogte en is dus geen los bewijs.
- **F33161:** de wijzerplaat valt nu deels achter de boog, zoals op de foto.
- **GN11218** kan over de hoogte niet beslissen (0.1.9).
- **Pasproef hal:** geen botsing met de schil. Tussen gewelf en dakvlak blijft bij de goot 0,46 m over.
- **F65730 en F65731:** zuilen, bogen en loketten staan op dezelfde plaats als op de foto. Links vooraan op F65731 staat in het model het vrijstaande bord van 1895; op de foto van 1892 stond het er nog niet.
- **Niet te toetsen:** F65729 (foto niet in `referenties/`), en F65733 en F33162 (de render heeft een ander standpunt dan de foto).

**Fouten onderweg hersteld.** Het maaswerk van de gevelklok lag achter het glas. Het ornament boven de postingang werd uitgerekt, omdat gedeelde hoekpunten meer dan eens werden omgerekend.

**Open.** De dakvlakken van de middenbouw zijn 63 en 64 graden, tegen 60 en 61 op de tekening. De latei van de pleindeuren blijft 2,85 m boven de vloer. De kijkerscène is niet gebouwd; dat hoort bij de
toets van de review-agent.

### #212 · Hoe lag het terrein van de bosstrook? (Claude Code, 24-12-2026)

Maten en bronnen: [E2](boom/E_omgeving/E2_plantsoenen/README.md#de-bosstrook-was-een-helling).

**Gevonden**
- De bosstrook was geen vlak terrein, maar een begroeide helling van de pleinrand naar het erf van de gasfabriek: ca. 11,5 m breed en 8 m hoog.
  959-3218 tekent hem, F58063, F58064 en 809779 geven de hoogte.
- De pleinrand lag in het model in deze hoek 4 tot 5,5 m te ver naar binnen, de stoeprand in de bocht naar de Spoorstraat 1,5 tot 2,5 m te
  dicht bij het hotel. De tramrails kloppen op 0,9 m.
- Op de rand stond een hek (F58064, F33337).

**Voorbereid**
- `gebouw.toml`: `[omgeving.talud]` met hek en begroeiing; band, trottoir en elf bomen van de Noordrand verlegd.
- `bouwlib/omgeving/talud.py`: snijdt het talud uit het plein, legt de helling en het erf, en zet het hek en de struiken. Alleen zonder Blender
  gecontroleerd: de code is leesbaar, de lijnen kruisen elkaar niet, en bomen en masten staan op de stoep, op de boom bij de erfmuur na.
- Na opmerkingen van de review-agent: de boom die over de rand stond is nagemeten. De stoep begint op 809779 breder dan eerst getekend, en de
  stammen in de bocht staan 2 tot 3 m zuidelijker dan de toppen. Hek en zes bomen daarop aangepast.

**Wat niet lukte**
- AHN helpt niet: het plein is na de oorlog over deze plek gelegd.
- De eerste uitkomst voor de voet, −7,5 tot −8,4 m naar gelang de gevelhoogte, was een zwakte van de vereffening. Met punten op het plein en de
  luchtfoto van 1936 erbij is het −8,45 m, los van de gevelhoogte.

**Eerste webversie (`station_web.glb`)**
- `plein_grens_m` geldt alleen voor deze versie en loopt nu tot X 126 in plaats van X 84,4. De grens snijdt de kuil dan nog op twee plaatsen: langs Y −70,7 (79 m lang) en langs X 126, tot
  8,45 m diep. `talud.webwand` sluit die sneden met een wand, alleen in de webopbouw.
- Het spiegelbeeld onder het plein vervalt boven de kuil (`uitvoer._spiegelgaas`), anders steken gespiegelde bomen daar boven de grond uit.
- Minder beplanting dan in het volledige model (9 eenvoudige bomen en 45 struiken, alleen planten die heel binnen de webgrens staan), en een lichter hek.

**Kijker (three.js), nog niet aangepast**
- De kijker heeft sinds pull request 216 een eigen rand: `grens_m` in `three/instellingen.toml`, nu X 110. Die snijdt de kuil ook open. De kijkersessie
  verlegt hem naar ca. X 126; de snede blijft dan open tot ook daar een wand komt, bijvoorbeeld met `talud.webwand` en hun eigen grens.
- De kijker gebruikt het volledige hek en de volledige beplanting: binnen X 126 zijn dat 30 bomen en 353 struiken op de helling.
- Het hek is langs de straten doorgetrokken tot het einde van de helling (C), zodat een bezoeker daar niet van de rand loopt.

**Gebouwd en getoetst (Claude Code, Opus 5.6)**
- Over 959-3218 vallen de muren en de voet samen met de getekende muren en het open riool. Op F58063, F58064 en 809779 vallen stoeprand, bomen en hek samen.
- 94.903 meetpunten op de helling en het erf: geen gat en geen deksel. Alle elf bomen staan op de grond. Langs de rand geen kier van een centimeter of meer;
  22 van 46.341 meetstralen precies op de naad raken niets, dat is afronding.
- Het hek loopt door op de rand, met de opening bij de gebogen muur. Op F58064 houdt het hek daar ook op.
- Volledig model: van 5.424.586 naar 5.452.984 driehoeken. `station_web.glb`: van 506.537 naar 506.858, 15,8 MB voor en na, 15 texturen. Die grens wordt deels
  gehaald doordat het web andere delen iets verder inklapt: perronzijde 120.697 naar 119.996, bestelgoederengebouw 29.803 naar 28.603.

**Hersteld na de eerste bouw**
- De voet had bij de bocht van de Spoorstraat een scherpe hoek; dat gaf deuken. Hij loopt nu mee met de stoep, op 11,5 m.
- Aan de rand van het model stak de bestrating van `[bouwdeel.sporen.ballast]` tot 2 m over de helling, met een kier van 5 cm. De bovenlijn volgt nu die bestrating.

**Na de review van pull request 226: bomen op de helling (Claude Code, Opus 5.6)**
- In de eerste ronde stonden er alleen struiken, om het web licht te houden. Dat mag geen reden zijn voor het volledige model (`WERKWIJZE.md`, regel 7).
- Nu 52 bomen: drie gemeten op F58063 en F58064 samen, elf geschat van een van beide, 38 aangenomen langs de rest van de Spoorstraat en om de hoek.
  Daar toont de luchtfoto van 1936 een doorlopende donkere strook. Struiken van 157 naar 580.
- Vanaf het plein staat er nu groen voor de kale overkant van de kuil.
- Volledig model: 5.500.329 driehoeken. `station_web.glb`: ca. 507.080 driehoeken, ongeveer 16 MB, 15 texturen.
- Op de beelden van de webversie hersteld: bomen op de knipgrens werden opengesneden, en het spiegelbeeld van een struik onder de pleinrand zweefde
  boven de keien. De laatste aanpassing daaraan (muren blijven heel in het spiegelbeeld) is getoetst op het gebouwde bestand, zonder nieuwe webbouw
- De meting op gaten en deksels is herhaald en geeft hetzelfde: 94.903 punten, geen gat; langs de rand dezelfde 22 stralen op de naad.

**Open**
- Alleen drie bomen op de helling zijn op twee foto's gemeten; de andere 49 zijn geschat of aangenomen (C).
- Het erf is leeg en het model houdt op X 235 op. Vanuit de bocht is dat einde te zien als een lagere horizon.
- Twee lichte stroken op F58064, vermoedelijk paden: zie E2.

### #232 · Kamers achter de ramen, hout op alle deuren, de baksteen van de gevel in de hal (Claude Code, Opus 5.6, 25-12-2026)

Tim bekeek de proefkijker met het volledige model en zag drie dingen aan het gebouw: je kijkt van het perron dwars door de vleugels naar het plein, de
baksteen in de hal heeft een andere kleur dan buiten, en de deuren ook. De kijker zelf en het licht staan in een eigen pull request.

**Kamers (B3 tot B11, C).** `bouwlib/kamers.py` zet achter de ramen van de vleugels en de hoekgebouwen 29 eenvoudige kamers: vloer, wanden, plafond,
lambrisering, kroonlijst, deuren en vitrage, verder leeg. Tim koos deze oplossing (C) op 24-12-2026 uit het voorstel.

| Onderdeel | Bron | Betr. |
|---|---|---|
| Indeling en binnenmaten | plattegrond 959-3203, op 0,1 m, via de dossiers B3 tot B11 | C |
| Hoogte van vloer en plafond | doorsneden 959-3208 (PR en NO) en 959-3209 (GH) | B |
| Kleur, profielen, plaats van een deel van de deuren, vitrage | aangenomen | C |

- Aan een gevel loopt een kamer tot 10 cm achter het glas dat er gebouwd is. Verandert de gevel (#195), dan schuift die wand vanzelf mee.
- Op zeven plekken steekt een raam voorbij een tussenwand (tot 23 cm) of boven het plafond (51 cm). Daar staat nu de kopse kant van die wand of vloer achter
  het glas. Nagemeten op de nieuwe hoofdmaten.
- Achter 19 dakramen en torenvensters staat een ondiepe bergruimte. Een straaltoets wijst aan welke ramen er een nodig hebben (`zolders()`).
- Een uitgewerkte kamer komt later in de plaats van een regel in `interieur.toml`, `[[kamers.kamer]]`. De wachtkamer derde klasse is er al een.
- De kamers staan standaard uit. Alleen het volledige model van de proefkijker neemt ze mee; renders, webmodel en gewone kijker blijven zoals ze waren.

**Baksteen in de hal.** Ribben, bogen en zuiltjes hadden een eigen steen, met andere tinten en lichte voegen. Ze gebruiken nu het materiaal van de gevel
(`materialen.baksteen`), met de lagen om de vorm heen. Regen, groene aanslag en herstelde plekken zijn er binnen niet.

**Deuren.** Alle deuren waren effen bruin geverfd, en binnen een andere kleur dan buiten. `[kleuren.deur]` in `gebouw.toml` wijst nu naar het gelakte eiken
van de ingang en het loket (`eiken_bureau`), met nerf.

- Aan het perron was dat eerst te licht, zag Tim. Op HUA 154648 (1918-1923) zijn de deuren daar bijna zwart, zonder weerschijn van het felle licht naast
  de kap. Aan de buitenkant kaatst het hout daarom een derde van het licht terug (`donker`) en glanst het nauwelijks (`dof`). De nerf blijft gelijk.
  De waarde is gekozen uit vier proeven (0,5, 0,4, 0,33 en 0,25) naast die foto.
- In de hal is het precies het hout van het loket. Op GN8177 en GN11218 zijn de deuren ook donker, maar een nerf is er niet op te zien: hout en kleur blijven C.
- De halkant van de perrondeuren en de pleindeuren heeft nu hetzelfde paneelwerk als de buitenkant (`perrongevel.haldeur_van_binnen`). Geen foto toont die kant
  van de perrondeuren.

**Korrel in kale grond.** Terrein, grindpad en het bitumen van de platte daken hadden één effen kleur. Ze hebben nu een korrel met vage vlekken, om dezelfde
gemiddelde kleur heen.

**Lucht rond de zon.** Om de zon vrij te houden sneed `render.wereld` een rondje van 7 tot 20 graden uit de wolken. Vanaf het plein was dat te zien als
een ronde vlek. De wolken trekken er nu open in hun eigen vorm (`wolken_gat_graden` en `wolken_gat_diepte` in `gebouw.toml`, `[licht]`).

**Steunpalen.** De palen naast de jonge straatbomen hebben een eigen materiaal gekregen (`steunpaal`), met dezelfde kleur. Zo kan de kijker de grove stammen
van de lichte uitvoering weglaten zonder de palen te raken.

**Dubbele vlakken.** Liggen twee vlakken op precies dezelfde plek, dan flikkert het beeld in de browser. Elk bouwdeel ruimt dat zelf op, maar tussen de
bouwdelen lag er nog 12,3 m²: de drempels van het douanegebouw en het bestelgoederengebouw op de hoogte van het perron, en de schutting om de kolenbergplaats
tegen de grond erachter. De drempels liggen nu een halve centimeter lager, de onderste plank van de schutting 1 cm naar voren. Over is 0,16 m².

**Gat naast de schutting.** Naast de schutting (x 112,2) springt de grond van 0 naar het aflopende land van het spoorterrein. Daar zat een spleet waar je
onder de grond keek, en ook de laatste 42 cm tot de perronmuur waren open. Een opstand sluit de spleet, en de grond loopt nu door tot onder de muur
(`midden_y_m`).

**Ruit voor het hout.** In de hal liep aan de kant van het perron de ruit van de gevel vóór het kozijn en de stenen raamplaat langs, bij alle zeven deuren
en beide vensters. Op 959-3210 ligt het glas daar 0,26 m achter het wandvlak, in het model 0,10 m: de muur is in het model 0,12 m te dun (zie de open vraag in
B1.1). Met de sprong van het blad (0,135 m) staan plaat en kozijn dan achter de ruit. `nisdiepte` maakt de sprong kleiner waar dat nodig is, aan het perron
0,057 m. De andere wanden houden de maat van het blad.

**Getoetst.**

- De gewone bouw op detail 1, en met `--interieur --render geen`, loopt zonder fouten.
- Kijklijnen door 80 ramen van de vleugels en de hoekgebouwen, vanaf ooghoogte op 7 m, in het volledige model: van 72.100 lijnen door het glas komt er geen
  enkele aan de andere kant weer uit. 52 gaan schuin door een hoekkamer met ramen aan twee kanten, en dat hoort zo.
- Twee kleine ramen aan het plein (x −46,3 en 29,7 m, boven in de kap) kijken in de kale kapruimte. De dakkapellen zien bij 2% van de lijnen hun eigen dak.
- Kijklijnen vanuit de hal door de negen lage openingen aan het perron, op de gebouwde scène: hout en steen staan nu overal vóór de ruit van de gevel. Eerst
  lag er 15 m² vlak achter.
- De kamers gaan mee met de nieuwe hoofdmaten (#195): `schaal.toml`, `[kamers]`, omgezet in `schaal.kamers`. Daarmee geeft dezelfde toets hetzelfde beeld.

**Nog te doen.** De gewone kijker laat hout en baksteen pas zien na een nieuwe bak. De kamers staan daar uit.

## 26-12-2026: beeldhouwwerk en ornamenten rijker, ronde 1 (#192, Claude Opus 5.6)

Tim koos bij #192 "alles volgens voorstel". Elk ornament heeft een eigen taak onder #192 (#251 tot #260) en de beelden op de topgevel staan in #261.

**Hoe een ornament ontstaat.** Elk stuk is tekst: een module in `bouwlib/beelden/` met de vorm in maten. `snijwerk.py` heeft het gereedschap (blad, krul,
draaiwerk, gezaagd profiel) bovenop de klei uit `perron/beeldhouw.py`, die er twee functies bij kreeg: een vorm langs een kromme, en een stuk dat om vier hoeken
gelijk is. Een foto is alleen voorbeeld; er zit geen beeld in het model. Een herhaald ornament is één vorm met veel plaatsen.

- Een gemaakte vorm blijft bewaard in `cache/beelden/` (niet in git), met de tekst en de maten als sleutel. Een volgende bouw is er dan niets aan kwijt.
- `Bouwer.rijk` is uit voor de lichte kijker: die krijgt een eenvoudige uitvoering met een tiende van de driehoeken. Het webmodel houdt wat het had.

**Zuiltjes onder de luifel (#251).** Het houten zuiltje met schijven is vervangen door een natuurstenen zuiltje met bladkapiteel, hoekkrullen en een geribde bol.

- **Veertien in plaats van twaalf, in twee soorten.** HUA 152772 toont er ook een op de zijkant van de hoekpenant van de ingangspartij, met daarboven de resten van
  een stijl in het metselwerk. Doorsnede GH tekent het daar ook. De vier aan de voorkant van de ingang hebben onder de schacht een vaasvorm en een kussen (HUA 155204).
- **Afwijking van de tekening: korter.** 959-3205 en 959-3209 tekenen 1,30 en 1,27 m, met de bol onder de speklaag. Op GN11218 loopt het zuiltje over precies
  zestien steenlagen en hangt de bol ter hoogte van de speklaag: 1,04 m in tekenmaat, 1,00 m gebouwd. De ingangszuiltjes zijn 0,1 m langer.
- **Houten stijl smaller.** Het model had 0,22 m; GN11218 geeft 0,15 m breed en 0,17 m diep, en doorsnede GH dezelfde diepte.
- **Korbeel volgens de tekening.** GH tekent een S-vorm met een grote en een kleine voluut; het model had een boog. Op GN11218 is de voorkant gesneden, met een
  bloem op de stijl eronder. Dat blad is op de foto maar half te zien: C.
- Volledig model 0,64 miljoen driehoeken erbij, lichte kijker 13.000 en webmodel 88 (de twee extra stijlen).

**Kapiteel op de zuiltjes van de gaanderij (#252).** De gladde lobben zijn vervangen door het masker van F65733 (1892), de enige foto waarop het van dichtbij staat.

- **Maten uit de foto teruggerekend.** Twee kapitelen op F65733 samen gepast, met de zuiltjes op hun plaats in het plan: 1 tot 5 beeldpunten fout. De dekplaat
  is geen vierkant van 0,37 m maar 0,508 bij 0,296 m, en de schacht is 0,245 in plaats van 0,28 m.
- **De muur erboven klopte ook niet.** Hij is 0,255 m dik en heeft aan beide kanten een schuine rand, die op 9,31 m begint. Het model had 0,21 m, met alleen aan
  de halzijde een rand die op de dekplaat stond.
- **Voet opnieuw.** F65731, F65729 en F65730 tonen een vierkant blok met een groef en een schuine bovenrand, een achtkant met op elke hoek een spits en een
  knopje, en een dunne en een dikke ring. Eén functie (`zuilvoet`) voor de grote zuiltjes en voor de kleine in de open vakken van de zuilenmuur.
- **Zelfde kapiteel, kleiner, op de acht zuiltjes in de open vakken.** Op de foto's zijn die te klein om te lezen: C.
- **Lichte uitvoeringen zijn niet teruggerekend maar apart gemaakt.** Ver terugbrengen maakte er een verfrommeld geheel van. `Klei.dicht()` smeert eerst kieren
  dicht; het webmodel krijgt een klok met de juiste omtrek. Webmodel: 26.600 driehoeken voor muur en kapitelen, eerst 29.500. Lichte kijker: gelijk. Volledig
  model: 29.000 per kapiteel, 32 keer dezelfde vorm.
- Wat afwijkt: de roos naast het kapiteel is in het model nog een te breed blok (#257), en de achterrand van de boog ligt op de foto 1 tot 2 cm verder naar binnen.

**Sluitstenen van de middenbogen (#253).** Het model had vier keer dezelfde kop met een snor. De foto's tonen één kader met drie vullingen: bladwerk aan beide
kanten van de noordelijke rij, een brullende leeuw aan de zijbeuk en een kop met krulhaar aan de middenbeuk van de zuidelijke rij.

- **Diepte gemeten.** F65731 en F65733 tonen dezelfde steen van links en van rechts. Zestien punten gesneden: de steen hangt voorover, van 0,02 m voor de muur
  onderaan tot 0,35 m bovenaan, met de krullen tot 0,39 m. Het model had 0,25 m. De dekplaat is een halve cirkel met een straal van 0,30 m. Het plaatje onder
  de pijler erboven staat daarom 0,29 m voor de muur, was 0,25 m.
- **Bladwerk twee keer gemaakt.** De eerste versie bestond uit losse bladvingers en leek naast de foto op buisjes. Nu ligt er eerst een vol blad, met
  daarop lobben met een getande rand die half over elkaar liggen, en boorgaten in de oksels. Zo is het ook gehakt.
- **De leeuw staat op twee foto's.** ZN36252 is een gespiegelde afdruk van HUA 152534; dat stond al in `interieur.toml`, het ornamentendossier zag er nog een
  derde opname in. Met HUA 152535 is de indeling af te lezen, de diepte niet. Het gezicht gebruikt de kop van de perronleeuw (`perron/leeuw.py`, `aangezicht`),
  iets breder: de ogen staan op HUA 152535 0,16 m uit elkaar.
- **De kop met krulhaar is C.** Hij is op F65731 90 beeldpunten hoog. Er is niets scherpers.
- **Dezelfde steen als de bogen.** Het snijwerk is op de foto's 0,8 tot 1,0 keer zo licht als de boogsteen ernaast. In het model was dat 1,7 tot 2,0 keer.
- **Scheurtjes in gladde vlakken** kwamen van de spiegelstand bij het uitdunnen van het gaas: die vouwt driehoeken om. Voor de nieuwe ornamenten staat hij uit, ook
  bij #251 en #252. De consoles aan het perron zijn niet veranderd: de leeuwenkop is punt voor punt dezelfde.
- Volledig model 36.300 driehoeken per steen, was 5.162. Lichte kijker 5.140 en webmodel 1.700: allebei lichter dan het was.

**Kapiteeltjes onder de ribben (#254).** Het model had 18 keer een kelk met gladde bladen. Op HUA 152535 en F65731 is het een masker: een voorhoofd als een
schild met een V-vormige rand, een open muil met een tong tot over de ring, en aan elke kant een kraagsteen met een krul. Op de hals eronder zit een uitgehakt
hart met een bloem.

- **Drie versies.** De eerste twee waren te mager: ringen en buisjes. Zacht vergroot laten de foto's vlakken zien: het schild, twee dikke snuitkussens, platte
  lokken met groeven en boorgaten ertussen. Daarnaar is de derde gemaakt.
- **De hals hoort bij het kapiteel.** Het hart zit op een glad stuk steen tot 0,57 m onder de dekplaat. Het zuiltje liep daar in het model doorheen en vulde de
  holte; het houdt nu onder de hals op.
- **Boven de sluitstenen een kort kapiteel.** Daar begint op F65729 onder de ring meteen de baksteen. Het model drukte het hele kapiteel plat tot 73%. Nu staat er
  een eigen uitvoering zonder hals, op ware hoogte.
- **Niet alle kapiteeltjes waren gelijk.** Bij de noordelijke rij zit op F65731 onder de ring een waaier van blad in plaats van een hart. Het model heeft overal het
  hart, dat het scherpst op de foto staat.
- Toets: render naast F65731, F65733, F65729 en F65730 op negen plaatsen, en van dichtbij naast HUA 152535. Dekplaat, ring en het begin van de baksteen vallen op het
  oog op hun plaats. Op de kopwanden nagemeten: de baksteen begon daar 1,5 cm te hoog, dat is aangepast.
- Volledig model 22.000 driehoeken per stuk (was 1.376), lichte kijker en webmodel 1.340, de korte 1.040.

### Na de review: het luifelzuiltje opnieuw gehakt (#251, Claude Opus 5.6, 27-12-2026)

Tim vond de zuiltjes nog niet lijken. De review-agent wees de rode draad aan: het waren losse vormen op een ondergrond, en op de foto's is het één massa waaruit het
beeld is gehakt. Dit zuiltje is de proef voor die manier van werken.

- **Eerst de camera's, dan de vorm.** Vier zuiltjes op twee foto's (GN11218 links en rechts, HUA 152772 twee keer) zijn samen vereffend: plaats van de camera, hoogte en
  stralen tegelijk. De omtrek van het model valt op GN11218 binnen 1 tot 4 beeldpunten op die van de foto.
- **Het zuiltje staat half in de muur.** Het stond er met zijn dekplaat tegenaan. De foto's leggen het hart 0,066 m voor de penant (tekenmaat). Doorsnede GH geeft hetzelfde:
  de voorkant van de schacht staat daar 0,141 m voor de muur, het model geeft 0,142 m. Ook het schijfje onder de bol, dat dichter bij de muur zit dan het hart, is zo getekend.
- **Kapiteel in twee lagen.** Op elke hoek een blad met een dikke rib, waarvan de punt als een schelp voorover hangt; daarboven op elke kant twee holle stelen die in een
  voluut eindigen, met een knopje in de V ertussen. Dat staat op GN11218 en HUA 152772. Hoe de lobben zijn gesneden, komt van de leeuwconsole aan het perron (HUA 156043, 1983,
  CC0): zelfde station, zelfde bladtype, maar scherp en recht van voren. Daarom B.
- **Hakken in plaats van plakken.** Het blad is een reliëf op een klok (`beelden/relief.py`): de lobben lopen onderaan in elkaar over en scheiden naar buiten steeds dieper, met
  boorgaten in de oksels. Alleen wat echt ondersneden is, de bladpunt en de voluut, is klei.
- **De holte boven de bol hoort er te zijn.** HUA 152772 laat zien wat erin zit: een terugliggende hals, met een rand waar acht V-vormige puntjes aan hangen die naar binnen
  buigen. Rand en puntjes zijn nu één stuk.
- **De voet aan de ingang opnieuw gelezen.** Op HUA 152772 en HUA 155204 staan de twee ringen 0,05 m uit elkaar en heeft het kussen vier lobben met een naad op de hoeken. B.
  De hals van de vaas maakte ik daarbij te dun (0,08 m); hieronder staat hoe dat is hersteld.
- **5% smaller dan op de foto, vergeleken met de penant.** Het zuiltje is gemeten met de speklagen als maat en gaat mee met de factor 0,958 van de gevelhoogten. De penant houdt
  zijn getekende breedte. Dat is het gevolg van beslispunt 0.1.9, niet van dit zuiltje.
- **Toets:** was, nu en foto naast elkaar in pull request 262; het zuiltje staat ook in het gebouw naast GN11218 en HUA 152772. Lichte kijker buiten 2.338.777 driehoeken
  tegen 2.338.175 op `main`, webmodel 361.234 tegen 361.146: daar staan nu veertien zuiltjes met een stijl, op `main` twaalf stijlen.
  Eén zuiltje heeft 68.720 driehoeken (ingang 73.224), één gaas per soort; licht 1.906 en 2.134.

**Twee punten uit de review van 27-12-2026.**

- **De hals van de vaas was te dun.** De review-agent vroeg welke rand was afgelezen. Dat bleek de linker te zijn, en daar is de steen grijs tegen een grijze muur: ik las de schaduw als
  rand. Rechts staat op HUA 155204 een zwart venstergat achter de steen. Vijf zuiltjes langs die rand gemeten, met de schacht als maat: straal 0,068 tot 0,080 m, aangehouden 0,075
  (was 0,044), bijna gelijk aan de schacht (0,076). De rand boven de hals werd 0,107 in plaats van 0,0975 en de twee ringen gaan 0,007 m omhoog.
- **De opening tussen rand en bol.** Uitgerold op beide foto's: rand op 0,147 m, bol op 0,118 m (HUA 152772) en 0,103 tot 0,115 m (GN11218). Het model had 0,146 en 0,107 tot 0,113, dus
  de hoogte klopte. Wel loopt de bol op HUA 152772 hoger door naar de hals; dat doet het model nu ook, en de opening is aan de hals 0,025 m in plaats van 0,032 m.
- **Bijna zwart in het gebouw: dat is het materiaal.** `natuursteen` legt roet in alles wat binnen 0,7 m onder iets anders zit. Onder de luifel worden daardoor de zuiltjes en de speklagen
  donker, terwijl ze op GN11218 en HUA 152772 licht zijn. Zonder dat roet, en met licht van het plein, lijkt de opening op GN11218. Het materiaal hoort bij de hele buitenkant; daarom is
  het hier niet veranderd maar voorgelegd in pull request 262. In de kijker speelt het niet: daar wordt de steen op een los vlak gebakken.
- Eén zuiltje heeft nu 68.724 driehoeken, dat van de ingang 72.968. Lichte kijker buiten 2.338.713, webmodel 361.234.
- **Alles samen (#251 tot en met #254).** Het hele station met hal: 6.564.348 driehoeken, gebouwd in 149 s. De hele lichte kijker, na het verdelen: 3.633.179 tegen 3.632.738 op `main`.

### Na de review: het kapiteel op de gaanderij opnieuw gehakt (#252, Claude Opus 5.6, 27-12-2026)

De review-agent: de vormen zijn rond en week, de oren lang en smal, de wangen losse bolletjes en stangen met gaten ertussen. Op F65733 zijn de randen scherp en de schaduwen diep.

- **Twee kapitelen samen gemeten.** Het voorste en het achterste kapiteel op F65733 zijn dezelfde vorm onder een andere hoek. Een punt dat op beide te vinden is, ligt daarmee vast in
  de ruimte: meestal op 1 cm, een vaag punt op 2 cm. De bovenkaak steekt 8 cm over de onderlip heen; in de vorige versie was de muil een ring op een klok.
- **Eén blok.** Kop, wangen en klok zijn nu één massa. De muil, de oren en de sleuven zijn eruit gesneden, met een gewelfd gehemelte. Er zijn geen losse bolletjes meer.
- **De lijnen staan als beeldpunten in de code.** Nieuw gereedschap `beelden/hakken.py`: `Foto` rekent een punt op F65733 om naar meters op het kapiteel, `Vel` legt er een reliëf op. Zo is elke
  gleuf op de foto terug te vinden. De foto zelf doet niet mee, niet als textuur en niet als hoogtekaart.
- **De kop is niet symmetrisch.** Boven het ene oog loopt een band van het oor tot de neus, boven het andere ligt een blok met een gleuf en een haarlok. Op het tweede kapiteel is dat
  gespiegeld. De kapitelen staan daarom om en om een halve slag gedraaid. Alleen deze twee zijn zo te zien; bij de andere is het een aanname (C).
- **De lange kant is meer dan een aanvulling.** De voluut met zijn geboorde oog, het blad daaronder en de lokken langs de muil zijn schuin af te lezen. Het staande blad in het midden is C.
- **Gladder oppervlak.** Alle steen in de hal had dezelfde korrel van 3,7 mm diep. Op beeldwerk drukte die de fijne lijnen weg; op F65733 is het glad gehakt. Voor `snijwerk` is de korrel nu 1,1 mm.
- **Waar het afwijkt.** Links onder het oor is de foto donkerder dan het model. Wat daar in de schaduw zit, is op geen van beide kapitelen te lezen; het model heeft er een gladde wang.
- **Toets:** was, nu en foto in pull request 262, met de camera van F65733 op beide kapitelen. Volledig model 49.560 driehoeken per kapiteel (was 29.032), 32 keer dezelfde vorm; kneden duurt 20 s en
  komt daarna uit de cache. Lichte kijker 2.300 per kapiteel. De hele zaal zonder wanden en wachtkamer is 606.184 driehoeken, tegen 606.259 op `main`, met een lichtere voet onder de zuiltjes.
  Webmodel 289.578 tegen 307.375.

### Na de review: bladwerk en leeuw van de sluitstenen opnieuw gehakt (#253, Claude Opus 5.6, 27-12-2026)

De review-agent: de kaders zijn goed, de vullingen nog niet. Het blad was te mager, met dunne ranken op een kale bodem, en de bek van de leeuw lag als een ring op het gezicht.

- **Eerst uitrollen, dan hakken.** Elke foto is uitgerold op het gebogen voorvlak van de steen, links en rechts apart: F65731, F65733 en F65729 voor het blad, ZN36252 en HUA 152535 voor de
  leeuw. Zo zijn de plaatsen in meters af te lezen, van alle zichten naast elkaar.
- **Eén dicht blok.** Nieuw gereedschap `beelden/blok.py`: een plaat met een getekende omtrek, daarin vouwen en boorgaten, daaroverheen banden en knoppen. Donker is het alleen waar geboord is.
  Blad en leeuw zijn er allebei mee gemaakt en delen het onderste blad: op HUA 152535 ligt de onderrand daarvan op dezelfde hoogte als bij de bladstenen.
- **De knop in het midden van het bladwerk is een klokje.** F65731 en F65729 tonen een vorm van 0,10 m breed met een geschulpte bovenrand, en onderin een donkere ellips met een lichte rand
  eronder: de opening, van onderen gezien. Het model had daar een geribde bal in een gat.
- **De leeuw.** Op beide foto's loopt de kaak smal toe, met tanden als een licht blok in een donkere bek en een brede schaduw onder de kin. De manen lopen door tot een donkere geul langs het
  kader. Lange hoektanden zijn er niet te zien; die zijn weg. Hoe voorhoofd, snuit en lokken zijn gesneden, komt van de leeuwconsole aan het perron (HUA 156043, 1983, CC0): C.
- **De krul van het kader is groter.** Op vijf zichten rolt de band bijna twee slagen op, tot 0,19 m onder de bovenkant; het model hield op 0,165 m op. Dit geldt voor alle vier de stenen.
- **De lichte uitvoering is apart gemaakt.** Uit het volle model teruggerekend werden de kleine gaten boze ogen. Nu heeft elke vulling een eigen versie met alleen de grote vormen.
- **De kop met krulhaar is niet veranderd**, op zijn lichte uitvoering na. Hij blijft een aanname (C).
- **Toets:** was, nu en foto in pull request 262. Volledig model 50.300 driehoeken per steen (was 36.300); met 100.000 was geen verschil te zien. Lichte kijker 5.130 en webmodel 1.700, niet zwaarder dan
  het was. De hele zaal zonder wanden en wachtkamer: lichte kijker 606.106 driehoeken tegen 606.259 op `main`, webmodel 289.540 tegen 307.375.

### Na de review: de hals van het kapiteeltje onder de ribben (#254, Claude Opus 5.6, 27-12-2026)

De review-agent: goed, op één punt na. De lusjes naast de hals hangen los, met licht erachter. Op de foto is dat donker, gesloten blad tegen de steen.

- **De hals uitgerold op vier zichten** (HUA 152535, twee keer F65731, F65733). Opzij zit een blad in twee lobben, dicht tegen het zuiltje aan. Donker is alleen de holte tussen de rand en het
  zuiltje. Zo is het nu gemaakt, uit één massa en zonder licht erachter.
- **Het hart zat 3 cm te hoog.** Het had in het model ook een opstaande rand, die er op de foto niet is. Het is nu in de gladde hals geboord: 0,09 m breed, van 0,505 tot 0,592 m onder de bovenkant.
- **De tong loopt uit in een waaier van blad** van 0,12 m breed, met vier boorgaten (F65731, HUA 152535). Het model had daar twee losse blaadjes.
- **De hals loopt door tot de baksteen.** Hij is 0,60 m lang; eerst was het 0,57 m met een glad stukje steen eronder. Aan de kopwanden begon de baksteen 2,5 cm hoger dan bij de zuilen. Op F65729 en
  F65730 ligt hij daar 0,20 tot 0,22 m onder de ring, en bij de zuilen 0,22 m. Dat is nu gelijk.
- **Elk kapiteeltje had een eigen hals.** Het hart staat op HUA 152535. Op F65731 is de hals bij y 4,99 glad onder de waaier, en zit er bij y 10,60 een ander ornament, dat niet te lezen is. Het model
  heeft overal waaier en hart: C.
- **Toets:** was, nu en foto in pull request 262, op alle vier de zichten. Volledig model 22.000 driehoeken, lichte kijker en webmodel 1.340: gelijk aan de vorige versie.

### #256 · Kapiteel van de grote zuilen (Claude Opus 5.6, 27-12-2026)

Tweede ronde van F9. Het kapiteel had de goede opbouw, maar het snijwerk was teruggebracht tot 5.000 driehoeken.

- **Twee ontwerpen, niet één.** Eerst is één vorm gemaakt uit alle foto's samen. Naast de foto's bleek dat een mengsel: de console heeft op de ene zuil een glad
  schild met een rij schijfjes en op de andere een overhangend blad. Ze wisselen kruislings af. Alle zuilen op alle foto's zijn daarna op dezelfde schaal naast
  elkaar gelegd voordat er verder is gebouwd.
- **Muurzuilen hebben één dier.** F65731 en F65729 tonen aan de muurkant een gladde kelk. Het model had daar ook een kop.
- **Uitbouw van de dekplaat 6 cm terug.** Zes aanzichten van drie zuilen samen opgelost: hart 0,28 m uit de as en straal 0,275 m, was 0,37 en 0,25 m. Het hart
  van het gestreepte zuiltje komt in dezelfde berekening uit op 0,38 m, gelijk aan 959-3211.
- **Onder de ring** hangt een slinger van twee kelken of een palmet. Bij de palmet loopt alleen de middenstrook van de hals over de ring.
- **Hoofdmaten niet veranderd.** De schacht en de halsring zijn op de foto's 2,5 tot 5 cm dunner dan in het model, en naast de muurzuilen zit natuursteen in plaats
  van pleister. Allebei staan als open vraag in B1.5.2.
- Toets: render naast F65730, F65731 en F65729 op acht plaatsen, met de camera van de foto. De voluten en de punt van het blad vallen binnen 1 tot 2 cm.
- Volledig model 288.000 driehoeken voor acht kapitelen (was 70.000). Lichte kijker en webmodel 47.000, met het schild op alle zuilen.

### #256 · Het kapiteel opnieuw, gehakt uit één massa (Claude Opus 5.6, 27-12-2026)

De eerste ronde bestond uit losse vormen op een kelk. De rode draad uit de review van pull request 262 geldt hier ook: begin met de massa en snijd daaruit weg.

- **Kop.** Een smal blok met een breed voorhoofd, een stompe snuit en een onderkaak die er los onder hangt. De bek stopt in een plooi om de mondhoek. Oogkas, neusvleugel en
  plooien zijn op die massa getekend in beeldpunten van F65730.
- **Tussen console en dier zit een blad.** Daar stak in het model een kale balk uit. Op twee zuilen van F65730 is het een blad met een ronde top en drie lobben. Door dezelfde
  inkeping op beide zuilen aan te wijzen, kwam de plaats in de ruimte eruit.
- **Drie slingers.** Onder het schild twee klokjes en een knop, onder het blad een kelk met een dennenappel, op de zuidelijke rij en de muurzuilen een palmet. In de eerste ronde
  waren het er twee.
- **Hanger onder het dier.** Uitgerold op de schacht: een gladde tong uit de kaak, een blad met drie holle lobben, een klok met een scherpe middenrib en een kleine klok.
- **Halsring.** Een ronde rol van 4,9 cm met een lijstje eronder; het model had een schuine band. De straal klopt met F65731. In de eerste ronde stond hier dat de ring te dik was:
  dat was een meetfout.
- **Twee stenen, één model.** De twee scherpste zuilen verschillen 1 tot 2 cm, soms 3. Het model volgt het gemiddelde. Verder verfijnen op één foto maakt het op de andere slechter.
- **Lichte uitvoering.** Eerst was dat de fijne vorm, ver teruggebracht. Ogen, boorgaten en klokjes scheurden daarbij open. Nu wordt een eigen grove vorm gekneed met alleen de grote
  delen. Bij evenveel driehoeken is dat heel.
- Toets: render naast F65730 (twee zuilen) en F65731 (twee zuilen), los en in de hal, met de camera en het licht van de foto.
- Volledig model 785.000 driehoeken voor acht kapitelen. Lichte kijker en webmodel 47.000, gelijk aan de eerste ronde; op `main` 70.000.

### #257 · Rozetten in het gewelf en de roos van de gaanderij (Claude Opus 5.6, 27-12-2026)

Drie vormen naar F65733, elk één origineel met afdrukken: tien grote rozetten, 32 kleine knoppen en 36 rozen in de gaanderij.

- **Grote rozet.** Het model had een kelk met twaalf grove punten. De foto toont drie delen onder elkaar: een schelp van vier lobben die van onderen hol zijn en een
  omgerolde rand hebben, een ronde schaal met een brede lip en een kommetje. De omtrek is uit twee exemplaren teruggerekend; die komen op 1 cm overeen. Vier lobben in
  de onderste schaal, die eerst op de foto leken te staan, bleken lichtval: bij het tweede exemplaar zitten ze ergens anders.
- **Kleine knop.** Een geribde mof met vier bladeren, met in elk blad twee diepe holten schuin boven elkaar en daarin een parel. Vier exemplaren zijn afgerold
  (hoek tegen hoogte) en naast elkaar gelegd. Eén blad is scherp genoeg; de andere drie zijn hetzelfde genomen (C). Hij hangt 0,49 m in plaats van 0,42 m, en de
  stenen ring van 959-3211 zit er nu als vorm omheen.
- **Lage knop tegen de lange wanden.** Op F33161 nagemeten: 0,56 m breed en 0,34 m diep. De vorm is niet te lezen (C).
- **Roos in de gaanderij.** Afgerold om het knopje zijn het zestien blaadjes, geen twintig. Ze staan bovenaan dichter opeen dan onderaan en het knopje ligt onder het
  midden: de roos hangt 42 graden voorover. Erboven een liggend rolletje.
- **De schouder eronder klopte niet.** Hij eindigt op de foto in een rechte punt met drie stroken en twee sleuven, en de voet van de grote boog steekt daar met een
  kwartrond overheen. Het model had een schuin blok.
- **Van voren goed, van opzij niet.** De eerste roos lag van voren op de foto, maar stak op de andere foto's, schuin van opzij, 5 tot 9 cm te weinig uit. Eén mooi
  vooraanzicht zegt niets over de diepte. Hij is langs de kijklijn van F65733 naar voren gezet, zodat het vooraanzicht gelijk bleef.
- Toets: render naast F65733 vanaf hetzelfde standpunt, twee rozetten, drie knoppen en de roos; de roos ook van opzij naast F33161, F65729, F65730 en F65731.
- Volledig model: rozet 26.000 driehoeken, knop 11.000 en roos 4.250 per stuk; samen 765.000. Lichte kijker en webmodel zijn driehoek voor driehoek hetzelfde gebleven.

### #257 · Rozet en knop opnieuw, gehakt uit één massa (Claude Opus 5.6, 27-12-2026)

De review op #251 gaf de rode draad: begin met de dichte massa en snijd daaruit weg. De eerste rozet en knop waren losse vormen op een kern. Beide zijn overgedaan. De roos in de
gaanderij is gebleven.

- **Eerst de omtrek.** Van twee rozetten en drie knoppen is de omtrek per hoogte afgelezen, in meters door de as. Een tabel met de straal per hoogte en hoek geeft de massa. Pas daarna
  zijn er plooien en holten uitgesneden, op een tekening die om die massa gerold ligt.
- **De schelp heeft geen vier gelijke lobben.** Dat stond hier eerst. De ribben van het gewelf lopen over de rozet door: de gordel links en rechts, en vier diagonalen. Daartussen
  hangt een krans van bladlobben. Alleen in de lengte van de beuk komt geen rib aan, en daar zit een diepe holte onder een kap. Dat is de donkere plek op de foto, en op beide
  rozetten zit hij op dezelfde hoek.
- **De schaal** is een breed bord met een geribde lip, een scherpe kam en daarbinnen twaalf blaadjes. Fijne groeven van rand tot kom maakten er een paddenstoel van; het zijn bladeren
  met een oog ertussen.
- **De kleine knop is een krullend blad, geen kelk met gaten.** Het blad buigt 7 cm onder de rib al naar buiten en rolt om: de lip ligt 16 cm lager dan de rib en
  16,5 cm uit het hart. Tussen de bladeren zit om en om een krul en een steel; de krul ligt 4 tot 5 cm terug.
- **Nagemeten waar de omtrek vandaan komt.** Per beeldregel is teruggerekend welk deel van het model de rand maakt. Zo bleek de hals van de rozet 5 cm te breed, op een plek waar je
  het niet zoekt. Nu ligt de omtrek 1 tot 3 cm van de foto. De rechterkant van de achterste rozet wijkt 6 cm af: links en rechts zijn daar op de foto ongelijk, en het model houdt
  het midden.
- **Steen.** De grote rozet was in het model 1,3 keer zo licht als de blokken in de ribben, op de foto 0,75 tot 1,05 keer. Hij is nu van dezelfde steen, ook in de lichte uitvoeringen. De
  kleine knop is op de foto iets lichter dan de blokken en houdt zijn eigen steen.
- **Maten:** rozet 0,76 m onder de gordel (was 0,77), knop 0,47 m onder de kruising (was 0,49), ring 0,39 m (was 0,40).
- Niet aangepast: vlak naast de rozet ligt de gordel op F65733 aan de kant van de camera lager dan in het model. Zie de open vragen in B1.4.
- Toets: render naast F65733 vanaf hetzelfde standpunt, twee rozetten en drie knoppen, los en in de hal; de lage knop naast F33161.
- Volledig model: rozet 34.000 driehoeken en knop 24.000 per stuk, met de rozen samen 1.261.000 (was 765.000). Lichte kijker en webmodel zijn driehoek voor driehoek hetzelfde.

### #255 · Kopjes in het boogjesfries (Claude Opus 5.6, 27-12-2026)

Onder elke dam tussen twee nissen zat in werkelijkheid een gebeeldhouwd kopje. Het model had daar een glad kraagje.

- **Drie koppen naar één foto.** De foto van FakirNL (2020) toont aan het perron drie kopjes van heel dichtbij: een dier met grote oren, een man met een platte hoed en
  een vrouw met een kap. Meer zijn er niet scherp genoeg te vinden. Met hun spiegelbeelden staan ze in een vaste reeks onder 765 dammen. Die volgorde is
  verzonnen (C). Alleen naast de console op x 11,95 staan ze zoals op de foto.
- **Ze zitten overal.** HUA 152772 toont aan het plein onder elk fries kopjes: middenbouw, vleugel, zijkant van het risaliet en topgevel. F65727 (1893-1894) en
  GN8177 (ca. 1930) laten op dezelfde plekken donkere blokjes zien. Aan het perron heeft F65728 (1894) laag voor laag dezelfde indeling als de foto
  uit 2020.
- **Het fries zelf klopte niet, en hier gaat de foto voor de tekening.** De bladen tekenen de nis 0,33 m hoog en de kraagsteen 0,17 m. Drie foto's geven 0,27 tot 0,30 m
  en 0,13 m, en alles valt precies in baksteenlagen van 0,0625 m. Boven de nissen ligt geen laag met koppen om en om, maar een muizentand: stenen die
  schuin in de muur liggen, met een laag strekken erop. De getande laag op doorsnede GH is dat ook.
- **Twee foto's nodig voor één maat.** Uit de foto van 2020 alleen kwam een kopje van 0,16 m. Die camera kijkt bijna 50 graden omhoog: een centimeter fout in de diepte wordt
  daar bijna twee centimeter hoogte. F65728 is van opzij genomen en gaf 0,13 m. De camera is daarna opnieuw gepast op de baksteenlagen.
- **Rode steen.** Kopjes, ringen, de binnenkant van de nis en de staande stenen van het holle profiel zijn oranjerood (FakirNL, Nabuurs 2011), met het materiaal van de
  ronde kraal langs de perrondeuren. Aan het eind van een rij staat de ring op een halve dam van dezelfde steen.
- **Topgevels.** De drie friezen op de topgevel aan het plein hadden rondbogen op de verkeerde plek. Het zijn acht nissen per rij, op de lichte band, gelijk met de
  penanten ernaast (F65727, GN8177, 959-3205). De penanten kwamen daarvoor 5 cm naar voren. Aan het perron acht, negen en acht nissen (959-3206).
- **Buiten de bestanden van het issue:** `topgevel.py` en `station.py` (topgevels, en de kopjes van een hoekgebouw gaan mee omhoog met zijn peil), `perron/staal.py`
  (`beeld()` uit `pleinluifel.py` staat nu hier, voor beide), `gebouw.toml` en `schaal.toml`.
- Toets: render naast FakirNL 2020, en naast F65727 op middenbouw en topgevel, vanaf hetzelfde standpunt. Alle 765 kopjes nagerekend: elk zit onder een dam en geen
  ring raakt de muizentand.
- Volledig model 1.664.000 driehoeken voor de kopjes, 2.200 per stuk met één gaas per kop. Lichte kijker en webmodel krijgen ze niet. Buitenkant van de lichte kijker
  2.330.700 driehoeken tegen 2.338.200 op `main`; webmodel 361.300 tegen 361.100, binnen is het in deze ronde 40.000 lichter geworden.
- Niet aangepast: de lichte banden op de topgevel liggen op F65727 0,1 m hoger dan op GN8177 en in het model. En in het rechter vak van de middenbouw liggen de dammen op
  F65727 0,16 m verder naar rechts.

### Afronding van deze ronde (#192, Claude Opus 5.6, 27-12-2026)

Tim vroeg het werk aan de ornamenten nu af te ronden, is er nog niet helemaal tevreden over en ziet problemen in de aanpak die eerst opgelost moeten worden. Wat er is (#251 tot en met #257) staat live in de
volledige kijker. #258 (vensterkapiteel), #259 (zuil in de wachtkamer), #260 (geschilderd fries) en #261 (topgevel) zijn niet begonnen.

Wat er per ornament nog niet klopt, met foto en model naast elkaar aan Tim laten zien:

| | Ornament | Nog niet goed |
|---|---|---|
| 1 | Zuiltje onder de luifel (#251) | Het blad is op geen enkele foto scherp en dus ingevuld (C). |
| 2 | Kapiteel op de gaanderij (#252) | De linkerwang is te glad. |
| 3 | Sluitsteen met leeuw (#253) | Voorhoofd, snuit en lokken zijn geleend van een andere leeuw aan het station. |
| 4 | Sluitsteen met bladwerk (#253) | De gaten zijn donkerder en scherper dan op de foto. |
| 5 | Kapiteel onder de ribben (#254) | Op één zuil zit in werkelijkheid een ander ornament. |
| 6 | Kopjes in het fries (#255) | Man en vrouw zijn te groot, te diep en te scherp; de volgorde is verzonnen (C). |
| 7 | Kapiteel van de grote zuil (#256) | De zuilen verschillen onderling 1 tot 3 cm; het model is het gemiddelde. |
| 8 | Grote rozet in het gewelf (#257) | Oogt in de kijker te glad. De rechterkant van de achterste rozet wijkt 6 cm af. |
| 9 | Kleine knop in het gewelf (#257) | Eén blad is leesbaar, de andere drie zijn daar kopieën van (C). |

## 27-12-2026: weerpaneel in de volledige kijker (#264, Claude Code)

- **Wat het is.** De knop Weer opent een paneel met zes soorten weer, een schuif voor het tijdstip en de knop Nu in Nijmegen. Alleen zichtbaar met `#levend` in het adres, net als het weer zelf. Het paneel staat daar op de plek van de schuif Bewolkt.
- **Tijd.** De schuif begint bij de zon van het gebakken model (6 februari 1937, 10.15 UTC). Het paneel wijst dan 10.35: in 1937 gold de Amsterdamse Tijd, 20 minuten voor op UTC. De zomertijd van toen telt niet mee. De balk achter de schuif is berekend uit de zonshoogte van die dag; de kleuren zijn een keuze op het oog (C).
- **Klok.** De klok op de luifel volgt de gekozen tijd. Zonder gekozen tijd wijst hij de tijd van nu, zoals eerst.
- **Nu in Nijmegen.** Het weer komt van Open-Meteo (CC BY 4.0), pas na een tik. In het verzoek staat alleen de plek van het station; Open-Meteo ziet wel het internetadres van de bezoeker, zoals elke website. Sneeuw kan de kijker niet tonen: dan is het droog en grijs.
- **Verspringt de tijd,** dan volgen lucht, licht en belichting de zon anderhalve seconde lang sneller. Zonder dat werd het beeld van nacht naar ochtend even wit.
- **Raakvlakken.** Alles in het paneel is op een staande en een liggende telefoon minstens 48 beeldpunten hoog.
- **Nog niet geprobeerd:** Safari en een echte telefoon, en wat het schuiven daar aan rekentijd kost.

## 28-12-2026: snijwerk van de perrondeuren (#308, Claude Code)

- **Aanleiding.** De eigenaar vroeg naar de vorm van de houten deuren tussen hal en perron: het snijwerk was te vlak. De maten van de bladen zelf klopten.
- **Meting.** F45949 en F65728 zijn met de camera's uit #27 rechtgezet op het voorvlak van het blad. Afschuining 0,022 m langs de ruiten en 0,018 m langs de
  onderpanelen, met stops van 0,07 tot 0,15 m; de dunne regels zijn boven en onder afgeschuind; de buitenste ruit heeft een licht gebogen bovenhoek.
- **Lat op de sluiting: smaller, niet breder.** Op F45949 lijkt hij 0,1 m breed. De twee foto's kijken van weerskanten en geven allebei 0,046 m breed en 0,031 m
  dik; de rest van de donkere baan is de zijkant in de schaduw.
- **Beslag.** Kruk 0,08 m (hal) en 0,11 m (vleugels) hoger; hengsels naar de foto. Het onderste hengsel van de haldeur is te donker om te zien (B).
- **Geldt ook voor de vleugels en voor de halkant** van de deuren, die uit dezelfde functie komen. De halkant blijft een aanname (C).
- **Toets.** Renders vanaf de camera's van beide foto's, naast de foto. Buitenkant bouwen 139 s.

## 28-12-2026: spleet boven de gaanderij dicht (#288, Claude Code)

- **Oorzaak.** `onder_dak()` sneed in de zijbeuken plafond en muur af langs het doorgetrokken steile dakvlak. Het echte dak heeft een holle voet en ligt daar hoger.
- **Oplossing.** Het afsnijden gebeurt alleen nog in de middenstrook, en bij de muur boven de zuilen pas boven de laagste plek van het echte dak.
  Zonder dat tweede stuk stak die muur door het dak; de pasproef vond dat.
- **Toets.** 76.800 stralen vanaf de vloer van beide zijbeuken naar de naad tussen plafond en muur. In het vorige model bereikten 2.922 ervan de
  buitenkant, nu geen enkele. De pasproef slaagt.
- **W27 verbeterd:** boven de gaanderij horen geen eigen ribgewelfjes. Het vlakke plafond blijft, als aanname (C).
- **Nog te doen.** Het licht van de hal opnieuw bakken, samen met de open deuren van #308.

## 28-12-2026: deuren van de hal open (#308, Claude Code)

- **Wat open staat.** Alle zes deuren aan het plein, de zes klapdeuren van het tochtportaal aan de kant van de hal, en de zes deuren naar het perron waar je vanuit de hal bij kunt.
  Dicht blijven: de deur achter de loketten, de deuren in de noordwand, de twee klapdeuren in de zijschotten van het portaal en alle deuren van de kamers.
- **Een keuze, geen vondst.** Alleen de twee deuren links aan het plein stonden in 1935 open (GN11218). Op GN11219 zijn de middendeuren dicht. De rest staat open
  omdat de eigenaar dat koos. De draairichting naar het perron en die van de klapdeuren komt van 959-3210 (A); de hoeken zijn een aanname (C).
- **Losse bladen.** De haldeuren aan het perron en de klapdeuren waren één geheel met hun kozijn. Elk open blad is nu een eigen voorwerp met dikte, twee
  uitgewerkte kanten en de oorsprong op de hengsels. De stand staat in graden in `gebouw.toml` en `interieur.toml`; met 0 is de deur weer dicht.
- **Toets.** Elk blad is vergeleken met alles eromheen: er is alleen nog contact bij de hengsels. Daarvoor zijn de perronbladen 2 cm korter, zit er 16 mm boven de
  pleinbladen en hangen de portaalbladen 8 mm vrij van de vloer. Smalste doorgang: 1,26 m bij de deur uiterst links aan het plein.
  Bij de deuren is de enige hoogtesprong 3,6 cm, van de hal naar het perron.
- **Nog te doen.** Licht, botsingen en geluid in de volledige kijker.

## 28-12-2026: deuren van de wachtkamer 3e klasse open (#308, Claude Code)

- **Besluit van de eigenaar.** De drie deuren binnen schuiven 67, 38 en 30 cm op, zodat ze uitkomen bij de deuren in de gevel. Er blijft 2, 19 en 12 cm verschil over.
  Dat wijkt af van F33162. Verder kan niet: het kader staat dan al tegen de zuidwand of een muurpijler.
- **Open.** De bladen van de gevel zijn losse voorwerpen, zoals bij de hal, met een licht geschilderde binnenkant (F65728). De dichte bladen die er binnen tegenaan
  zaten, zijn weg.
- **Stand: 92 graden (C).** Op F65728 staan beide bladen van een gelijke deur ongeveer 120 graden open, nagemeten met de camera uit #27. Het dossier zei: plat tegen de
  pijler; dat is verbeterd. In het model raakt een blad vanaf 94 graden een steenblok op de plint.
- **Achterkanten.** Kozijn en kalf binnen hadden geen achterkant. Achter een dichte deur viel dat niet op, vanaf het perron nu wel. Hersteld.
- **Toets.** Elk blad raakt alleen iets binnen 3 cm van zijn scharnieren. Vrije doorgang 1,49, 1,41 en 1,49 m; de enige sprongen zijn de dorpel van 2 cm en 3,6 cm naar
  het perron.

## 28-12-2026: houtwerk van de wachtkamer 3e klasse is van hout (#308, Claude Code)

- **Aanleiding.** De eigenaar zag dat het houtwerk lichtgrijs was. Bijna al het hout in deze zaal bleek van het materiaal `steen`, ook deuren, kozijnen en schroten.
- **Besluit van de eigenaar.** De schroten met lijst en fries zijn grijsgroen geschilderd. Deuren, kaders, kozijnen en toonbank zijn licht eiken, de vloer is dof en
  grijsbruin. F33162 is zwart-wit en toont alleen licht en donker; de kleuren zijn een aanname (C).
- **Nieuwe houtstof.** Het eiken van het loket paste niet: de nerf werd op licht hout grof en vlekkerig, liep overal verticaal en had slijtplekken op handhoogte.
  `fijn_hout` heeft een fijne nerf die met elk onderdeel meeloopt.
- **Schroten.** De naden liggen nu om de 11,85 cm, onder elk klaverblad, zoals op F33162. Dat was een geschatte 10,5 cm.
- **Vloer.** Elk vloerdeel is een eigen vlak, in drie tinten.
- **Een restauratie met AI** van F33162 gaf de richting voor de kleur, maar is geen bron. Ze tekent de schroten glad en maakt van de bovenste rij van het fries klavers.
- **Alleen in de kijker, en al langer zo.** De vloer van de kamer boven de zaal zakte 38 cm door het plafond en bedekte balken en gewelfjes. Die vloer ligt nu net
  boven het gewelf. De vitrage aan het perron stak door het houtwerk; in deze zaal is ze weg, want F33162 toont geen gordijnen en de deuren staan open.

## 28-12-2026: open deuren in de volledige kijker (#308, #288, Claude Code)

- **Lopen (bouw de60a59f).** Elke open deur is heen en terug te lopen: 6 aan het plein, 6 van de hal naar het perron en 3 van de wachtkamer. De loopproef geeft tussen de
  standpunten geen enkele fout. `toets_mist.mjs`: alles goed.
- **Geluid.** Rekent vanzelf met de open deuren. Van de hal naar het perron, 12 m: van -34 dB door glas naar -15 dB vrij. Nagalm in de hal van 5,3 naar 4,2 s en in de
  wachtkamer van 3,7 naar 2,7 s; onder de kap gelijk. Berekend, niet beluisterd.
- **Nog zichtbaar fout.** Van het perron gezien bedekt het eiken binnenkozijn een deel van elke ruit in de bovenlichten van de wachtkamer. Dat is het restant van 2, 19 en 12 cm:
  de zaal ligt in het model te ver naar het noorden (dossier 0.1.9). Het gaat pas weg als de zaal zelf verschuift.
- **Levend weer.** Het raster paste niet meer: 2% van de perrondeuren lag waar het raster geen licht had. Daarom is het opnieuw berekend,
  met 24 standen van de zon. Nu raakt het raster nergens meer het model (`licht_raster.py past`: 0,0% binnen en buiten). `toets_licht.mjs` slaagt.
- **Rekentijd.** Mac mini M1, losse Chromium, 1400 x 900, 60 beelden per seconde, 6 februari 1937 om 11.15 uur, helder. Som van de stappen op de videokaart in ms,
  twee rondes om en om, ruim 125 metingen per getal. Vóór: het model dat online staat, met dezelfde code.

  | Plek | Vóór | Na |
  |---|---|---|
  | Plein | 19,4 en 19,1 | 19,3 en 19,0 |
  | Voor de open deur | 21,3 en 21,5 | 21,6 en 21,6 |
  | Hal, naar het perron | 21,0 en 21,1 | 21,2 en 21,3 |
  | Hal, naar het plein | 27,4 en 27,6 | 27,5 en 27,6 |
  | Perron | 20,2 en 19,9 | 20,6 en 20,0 |
  | Wachtkamer 3e klasse | 17,9 en 17,6 | 19,6 en 18,9 |

  Alleen in de wachtkamer kost het meer, ruim 1 ms: daar kijk je nu het perron op.
- **Toetsen op deze bouw.** `loopproef.mjs`, `springproef.mjs` (4.500 ritten: nooit door een muur of vast), `toets_mist.mjs`, `toets.mjs`, `toets_paneel.mjs` en
  `toets_start.mjs` slagen. Geluid (`toets_station.mjs zicht`, 60.000 lijnen): 98% van de dichte lijnen is ook in de kijker dicht en 98% van de vrije lijnen vrij, zoals in
  de vorige bouw.
- **'s Nachts.** De wachtkamer is donker: daar brandt geen lamp. Uit de verlichte hal valt geen zichtbare lichtvlek naar buiten. Dat was met dichte deuren ook zo, maar
  het valt nu op.

## 29-12-2026 · Proef B, dierenkop met ramshoorns op het bladkapiteel (#256, Codex GPT-6)

- Gebaseerd op `f66bcda5`. Alleen het dier onder de middenboog op de vrije noordelijke zuil aan de perronkant is
  opnieuw gehakt. De console en de andere kop gebruiken hun bestaande ontwerp. Stand van de proef in
  [B1.5.2](boom/B_binnen/B1_vestibule/B1.5_zuilen/B1.5.2_kapitelen.md). De schakelaar `ramshoorn_middenboog` staat aan.
- Na de eerste lichtproef de hoornribben ondieper gemaakt, de binnenbocht teruggebogen en de sneden in de krullen
  op het lokale oppervlak gelegd. F65730 en F65731 tonen de omtrek en schaduw, de fijnste lijnen blijven invulling.
  De schaalcontrole tegen HUA 959-3210 geeft dezelfde schacht en voet.
- Volledig kapiteel zonder schacht en dekplaat, in driehoeken. De oude Blender-vorm telt 110.584 (GLB 110.580), de proef 244.542,
  de vereenvoudigde proef 110.544 en de lichte proef 26.292. Bij 95% van 23.604 punten op de kop blijft de afstand
  tot de vereenvoudigde proef binnen 0,30 mm, tot de lichte proef binnen 1,43 mm. Dit meet het effect van vereenvoudigen.
- Inbouw getoetst met proef aan en uit en in de twee lichte standen. Acht kapitelen per keer. Bij de proef moest de
  lasafstand van 0,05 naar 0,001 mm om afzonderlijke punten te behouden. Nu nul niet-manifolde of verkeerd aansluitende
  randen in het nieuwe kapiteel, ook na inbouw en verdeling over de webgroepen.
- 48 opnamen. Beide koppen vanaf drie gelijke standpunten in vijf lichtstanden, plus referenties, andere aanzichten
  en lichtere uitvoeringen. Bij koele regenlucht blijven de binnenbocht en de bek zichtbaar. Bij laag licht tekenen
  de ribbels sterk. Op 1,67 m ooghoogte vallen de fijne lipgroeven grotendeels weg. De proef in de hal gebruikt
  de wanden, gaanderij, bogen en gewelven van het project en gesimuleerd invallend licht.
- Op de Mac mini M1 duurde opbouw van de volle proef met de ondergrond al berekend circa 11 s. De twintig losse
  opnamen van 1280 px op Metal duurden samen 326 s inclusief bouw. De tien opnamen van 1100 px in de hal duurden
  439 s inclusief bouw, deels tegelijk met een tweede renderreeks.
- Lokaal in WebGL 2 bij 960 × 720, alleen het kapiteel met schacht en plaat. Mediaan van vijf metingen van 32 beelden
  per model, in vier wisselende rondes per meting, inclusief uitlezen van één pixel. Huidig 2,40 ms, volledig 2,85 ms,
  vereenvoudigd 2,20 ms, licht 1,70 ms. Deze meting geldt alleen voor het losse model.
  Voor de volledige kijker is vanwege de gewenste scherpte de volledige proef gekozen.

### Inbouw en hergebruik in de webversie (#256, Codex GPT-6)

- [Recept, commando's en bestandsindeling](ornamenten/README.md) en [kaart van de ram](ornamenten/ramshoorn.toml).
  De import is byte voor byte vergeleken met de 48 oorspronkelijke PNG's, de zes modelbestanden en de vijf
  bestanden met metingen en aanzichten. De lokale studiemap bevat de twee bronfoto's. De gewone uitvoer
  gebruikt archieflinks. Getest met en zonder foto's.
- Bij een nieuwe opbouw van de volle sculptuur met dezelfde code en instellingen kunnen de vlakken na
  vereenvoudigen lokaal anders vallen. Van 121.855 punten op de opnieuw berekende huid lagen er 44 meer dan
  0,1 mm van de vorige huid, maximaal 0,344 mm. De maten en projecties bleven gelijk op de gemeten precisie.
  Het station gebruikt de opnieuw berekende vorm. De collectie bewaart de eerste ronde als geheel.
- De schakelaar werkt voor het volledige model en voor de lichte uitvoeringen. Zes inbouwcontroles met
  acht kapitelen per opstelling. Het lichte kapiteel blijft bij de telefoonexport op 26.292 driehoeken.
  In de volledige kijker krijgt het ornament een afzonderlijke groep, fijne posities en licht per punt.
  Het detailstandpunt kijkt langs de lampkabel. De tien bestaande sneltoetsen houden hun betekenis.
- De [webcontroles](three/LOGBOEK_THREE.md) zijn uitgevoerd op een lokale stationsbouw. Er is niets gepubliceerd.

### 29-12-2026 · De twaalf koppen onder de zes bogen (#256, Codex GPT-6)

- Vier vrije zuilen met twee koppen en vier muurzuilen met één kop. Het bestaande schild,
  blad en de hangers zijn per zuil behouden. Z4 is afgeleid van N4. De twaalf gezichten zijn
  dezelfde reconstructie. Zie [de verschillen en de meetgrenzen](boom/B_binnen/B1_vestibule/B1.5_zuilen/B1.5.2_kapitelen.md).
- De volle acht kapitelen uit 97169890 vervangen het vorige snijwerk in de lokale stationsbouw.
  De ongewijzigde omgeving komt uit de60a59f. Licht voor de nieuwe groepen met gemiddeld
  1024 stralen per punt (1204 s), passend weerraster en opnieuw berekende galm (452 s).
  De lokale webmap bevat ook het glas en de tegeltexturen van de andere werkronde.
- Na het inpakken opnieuw gemeten aan alle zestien zijden. Op de twaalf open zijden komt de snuit
  418 mm uit de as en zijn de hoorns samen 636 mm breed. Op de vier blinde zijden blijft het
  midden op 247 mm. De acht groepen bevatten samen 2.514.834 driehoeken op het fijnste niveau.
- [De twaalf webopnamen](ornamenten/webbeelden.cjs) met vaste belichting op 1200 × 900 in
  Chromium met WebGPU geladen en visueel vergeleken. Alle fijne modeldelen van het betreffende
  kapiteel zaten per opname in het geheugen. Onder [Plekken in de hal](ornamenten/ramshoorn-plaatsen.html)
  kan de lezer bij elke zuil de foto, de lokale opname en het standpunt in 3D kiezen.
- De normale bediening, het weer en het starten van geluid werkten bij 1440 × 940 en op
  gesimuleerd telefoonformaat 390 × 844. Automatisch laadde N3 in beide gevallen 67 van de 68
  fijnste gegevensblokken. Op telefoonformaat begrenst de kijker de hele scène op 1000 blokken.
  Bij de grote opname op 2100 × 1400 met extra detail waren alle 68 geladen.
- Ter beoordeling blijven de overeenkomst met de foto's, het snijwerk naast de koppen en de
  aanname aan de zuidmuur. Er is niets online gezet.

## 29-12-2026 · Glas en spiegelingen in de volledige webkijker (Codex GPT-6)

- Ruiten in hetzelfde vlak delen een spiegelcamera. De keuze volgt uit de geladen geometrie en het zicht.
  Het portaalglas golft minder dan het loketglas, overeenkomstig RAN F65731 en F65730. De sterkte van
  de golving is geschat. Het lood volgt het bestaande patroon. Het glas van de rozet blijft blank.
- De lokale kijker is bijgewerkt. De bewegingsproef en de snelheidsmeting op vijf routes staan in het
  [logboek van de webkijker](three/LOGBOEK_THREE.md).

## 29-12-2026 · Tegellambrisering in de vestibule (GPT-6 Codex)

- Het ruitpatroon zit in de beschildering op een recht raster. Vier herhalingen op de hoge velden
  en twee onder de ramen aan het plein. Het muurvlak, de raamopeningen en de dorpelhoogten blijven gelijk.
  De bies, plintkop en afgeronde dekking zijn langs de velden doorgezet.
- [Eigen tekening en bronvergelijking](texturen/makkum/README.md) op grond van RAN F33161, F65729,
  F65730 en F65731, HUA 172199 en de krantenbeschrijving van 1894. De kleurstelling is aangehouden.
  De precieze penseelvoering, de verdeling van de schilden en de kromming zijn benaderingen.
- De tegel en de voegen zijn met de bestaande modelcoördinaten gecontroleerd. De webuitvoer deelt
  de kleur- en reliëfkaart met Blender. De gebogen lijst is in Blender op de pleinwand getest.
- [Fototoets](texturen/makkum/README.md) op vijf archieffoto’s. De lichtere omlijsting van de sterren
  en duidelijker bladparen passen beter bij de afdrukken. De projectie van het lage veld op F33161
  geeft 57,4 pixels per herhaling tegen 57,1 op de foto. De lokale kijker is met de nieuwe kaarten
  gecontroleerd. De gewijzigde geometrie komt mee bij de gezamenlijke bouw.

- Vervolg op F33161. De donkere kelken en bladgroepen zijn opnieuw getekend. Een vaste projectie
  van twee Blender-proeven laat zien dat het schilderwerk op de hoge strook rechts van het raam
  te vroeg begon. Alleen daar schuift de horizontale textuurcoördinaat 85 mm op. Het schild
  valt nu rond x 2116 op de scan in plaats van 2097. De ligging van de muren, plint en dorpel
  en het aantal tegelrijen blijven gelijk. Zie de [tweede fototoets](texturen/makkum/README.md).

## 29-12-2026 · Getraceerde tegelmotieven in de vestibule (Codex GPT-6)

De beschildering op alle tegelvlakken van de hal komt uit de [opgeschoonde werktekening](texturen/makkum/beschildering.svg).
De contouren van de bloem, kelken en schilden volgen een AI-vergroting van het detail op HUA 172199.
De oude zaalopnamen bepalen de verdeling. Het [onderzoek](texturen/makkum/README.md) scheidt de
zichtbare vormen van de onzekere figuur, kleur en volgorde. De maat, voegen, ruwheid en ronde lijst
zijn behouden. De kleurkaart en de gemiddelde kleur zijn opnieuw berekend.

## 29-12-2026 · Zuilvoeten en contactschaduw (Codex GPT-6)

- In de hal sluiten de gemeten zuilvoet en tegelvloer op dezelfde hoogte aan. De vorm
  en maatvoering zijn behouden. De volledige webkijker berekent nu tijdens het lopen
  een extra zachte schaduw op plekken waar oppervlakken dicht bij elkaar komen.
- Vergeleken bij de zuil, hekjes van de loketten en ijzeren perronkolommen. De
  twee korte loopproeven bleven op de Mac rond 60 beelden per seconde. Zie het
  [logboek van de kijker](three/LOGBOEK_THREE.md) voor de metingen en beperkingen.

## 29-12-2026 · Gaanderijkapiteel, bron- en profielcontrole (#319, Codex GPT-6)

B1.3, ornament 01. Uitgangsmodel `f66bcda5`, lokale ornamentenproef `97169890`. De taakbranch
bevat alleen het werk aan #319. De proefkaart, camera's, schaalbeelden en metingen gebruiken
de opbouw van de ramshoornproef. De scan blijft lokaal.

- **Tekening en foto.** De maatlat van HUA 959-3211 bevestigt 118 px/m. De twee overeenkomstige
  assen op het gaanderijplan liggen 3,19 m uiteen. De camera voor beide uitsneden van RAN F65733
  volgt de projectie `FOTO` van #252, inclusief helling, rol en verticale rek. De voorste steen
  staat op 11,82 m. De tweede staat op 8,63 m, een halve slag gedraaid.
- **Steen.** De eerste snede onder de band ging aan de buitenkant door de dunne wang heen.
  Daarom volgt het reliëf nu de bestaande huid. Op de bemonsterde lijnen wijkt de wang tot
  ongeveer 9,5 mm terug en komt de rug tot 5,2 mm naar voren. Deze diepten zijn C. De brede
  aanzet van het oor en de ongelijkheid van de wenkbrauwen zijn B. Dekplaat en schacht zijn A.
  De matte grijsgele kalksteen is een materiaalproef (C).
- **Meting vóór de bouw.** Op 67 mm uit het hart van de kop raakt de meetlijn de bodem van
  de muil. Op 72 mm snijdt hij de rand van de onderlip. Daar geeft het basisprofiel een
  overstek van 78,8 mm, gemeten op 175 en 205 mm onder de dekplaat. De toets meet dit
  opnieuw aan de twee korte kanten van het geëxporteerde model.
- **Plaatsing.** De berekende plaatsen, schalen en hoeken van alle 32 stenen komen overeen
  met de inventaris bij `c10b15c7`. De zes standpunten zijn met de standpuntfunctie van de
  kijker nagelopen. In de hal staat de proef alleen op PEN2. De eenvoudigste webvorm blijft
  ongewijzigd. De verdeling en onzekerheden staan in [B1.3](boom/B_binnen/B1_vestibule/B1.3_gaanderij/README.md).
- **Nog te toetsen.** Blender, schaalbeelden, GLB-tellingen en afstanden, vijf lichtstanden,
  losse collectie en volledige kijker wachten op rekencapaciteit. Bij deze voorbereiding
  is geen bouw- of rendertijd gemeten. Toepassing per plaats blijft open tot de beoordeling.

### #319 · Eerste vergelijking · Codex GPT-6 · 29 december 2026

De eerste bouw duurde 84 s. De aanzichten tonen de aansluiting onder de dekplaat en op de
schacht. Op de overeenkomstige planhelft van HUA 959-3211 ligt het hart van de schacht
binnen de inktlijn. Het verschil van circa 10 mm in de eerdere passing is 1,2 px in de scan.
De schacht blijft 245 mm. In de twee uitsneden uit F65733 vallen de oren, neus en sleuven
op dezelfde plaatsen als bij #252. De gleuf aan de rechteroorvoet is minder diep. Bij
bewolking kreeg links de wang te veel licht van de tweede lamp. In de volgende ronde valt
meer van het licht van rechts, voor oud en nieuw gelijk. Deze belichting blijft een schatting.

De eerste GLB met een vergelijkbaar aantal driehoeken zat 132 boven de 49.560 van de oude
steen. Daarom gaat het doel voor de kelk van 48.000 naar 47.868. Het eerste lichte gaas had
2.080 driehoeken en 84.456 bytes, tegen 2.300 en 83.028 van het oude lichte model. De
ondergrens voor de sleuven werd in de oude lichte vorm nergens gehaald. In de nieuwe zijn
ze open. Drie tussenproeven op dezelfde meetpunten lieten zien dat vooral weglaten van
de haarlok en de sneden vóór het uitdunnen veel vorm kost. Met de fijnere uitgangsvorm op
2 mm en daarna uitdunnen zakte p95 van 10,136 naar 5,745 mm en de GLB naar 74.404 bytes.
De eindtoets telt de verborgen aansluitranden in de dekplaat en schacht apart en toetst
ook de bytes van de oude en de nieuwe lichte export.

**Symmetrie op verzoek van Tim.** De eerste proef spiegelde de klei. Na vereenvoudiging
hadden 47.012 van de 49.147 verschillende punten in de GLB geen exact spiegelpunt op 1 µm.
Het verschil in vorm was klein, maar de vlakverdeling verschilde per kop. De tweede proef
spiegelt het uitgedunde gaas en deelt de punten op de naad. De wang krijgt links en rechts
hetzelfde profiel. Binnen één gezicht blijft het verschil tussen de twee wenkbrauwen behouden.
Dat verschil wisselt op de twee zuiltjes in F65733 van kant. De foto laat de achterste kop
van de steen niet zien. De spiegeling naar de achterzijde is een reconstructiekeuze.

**Tweede ronde.** Bouw 60 s. De proef had nul ontbrekende spiegelpunten. De strengere
toets op de driehoeken vond 17 vlakken in de naad die na de spiegeling dubbel lagen.
Ze liggen met alle drie de punten in het spiegelvlak. Daarom haalt ronde drie ze vóór het
spiegelen uit de halve kelk, samen met eventuele verweesde punten.

### #319 · Ronde drie · Codex GPT-6 · 29 december 2026

De bouw duurde 76 s. In de drie nieuwe GLB's heeft elk punt op een raster van 1 µm een
spiegelpunt. Elke getoetste driehoek in het snijwerk heeft een gespiegeld vlak met
omgekeerde puntvolgorde. Geen losse punten en
geen randfouten buiten de aansluitingen in de plaat en de schacht. De uitgangsvorm geeft
een waarschuwing van de GLB-exporteur en 392 randfouten. De GLB van de oude steen heeft
vier driehoeken minder dan het Blender-model. Vergelijking zonder schacht en aanzetsteen
(afzonderlijk 1.340 driehoeken, 29.600 bytes).

| GLB | Driehoeken | Bytes | Punten gemeten | p95 in mm |
|---|---:|---:|---:|---:|
| main | 49.560 | 1.096.880 | — | — |
| proef | 97.658 | 1.855.348 | — | — |
| gelijk | 49.518 | 986.784 | 27.322 | 0,200 |
| licht | 1.998 | 74.820 | 27.322 | 6,020 |

Eenzijdige kortste afstand vanaf punten van de twee volledige koppen naar het vereenvoudigde
oppervlak. Dit is een maat voor het verlies bij uitdunnen. De lichte vorm verliest bij de
mondhoek tot 9 mm overstek. De twee sleuven blijven afzonderlijk open. De oude lichte vorm
heeft in de controle-export 2.300 driehoeken en 83.068 bytes, inclusief de langere objectnaam.
De allerkleinste omtrek blijft 3.968 driehoeken voor de hele rij. De inbouwtoets verifieert
alle 32 naam-, draai- en schaalcombinaties en de export in wereldassen van PEN2, PEN3 en KN4.

De proef naar kaart C van ChatGPT Images kostte 26 s voor acht opnamen. Zie de afweging
in [B1.3](boom/B_binnen/B1_vestibule/B1.3_gaanderij/README.md). De extra uitholling vervalt.
Uit deze enkele proef is geen tijdwinst af te leiden.

**Beelden.** De 56 Cycles-opnamen vergden samen 599 s rendertijd op Metal, exclusief
opbouw en wachtrij. Dezelfde camera en steen per paar. Op de twee uitsneden uit F65733
sluit de brede wenkbrauw zachter op het oor aan. Onder strijklicht volgt de rand van
de linkerwang het jukbeen. De ooghoek blijft dieper beschaduwd dan bij diffuus licht.
Bij regenlucht is de wang vlakker, in de avond valt het licht onder de bovenlip.
De schaduw in de muil is op de bewolkte proef donkerder dan op de scan. Vanaf 1,67 m
boven de halvloer zijn de veranderingen klein, ook in de zon. Op KN4 blijven de twee
sleuven los van elkaar. De lichte versie is van dichtbij duidelijk hoekig.

**Collectie en station.** De lokale collectie doorliep 29 beeldvergelijkingen op elk
van de twee schermbreedtes (390 en 1380 px), de schuif voor de spiegeling, vier modellen
en vijf lichtstanden in WebGL 2. In de eigen volledige kijker is alleen PEN2 vervangen.
De bestaande groepen van ram12 zijn hergebruikt. Het licht van de oude steen is bij
benadering overgedragen op de nieuwe. De plaatsproef bevat geen nieuwe lichtberekening
van het station, wisselend weer of geluid. Voor de schaduw gelden de Cycles-opnamen.

De export van PEN2 heeft `ornament = "gaanderijkapiteel"` en `ornament_plek = "pen2"`.
Na verdeling van lange randen telt de groep 99.618 driehoeken op het fijnste en 95 op
het grofste niveau. Het positieraster is 0,0153 mm. De twee WebGPU-standpunten op de
korte kanten laadden alle 16 pagina's van het fijnste niveau zonder tekort.
`toets_ornament.mjs` slaagde in de eigen kijker voor gaanderijkapiteel en ramshoorn.

**Besluit open.** Alleen PEN2 is voorgesteld voor de gezamenlijke proef.
PEN3, de overige 22 grote en alle 8 kleine kapitelen houden hun bestaande vorm.
Tim beoordeelt eerst de wang, de spiegeling en de kleine maat. De hoofdthread legt
de keuze per plaats vast na die beoordeling.

## 29 december 2026 · B1.1 · Beschildering naar de Makkumer voorbeeldtegels

De vroege halfoto’s (F65729, F65730 en F65731) geven een terugkerend patroon van
rozetten en vruchten tussen bogen, afwisselend liggend en staand. De voorbeelden in
[OKS BCT 2129](https://collectie.oks.nl/collection-detail/20002096bct-2129/kist-nummer-9)
geven de contouren van de bloem, bogen, leeuw, vruchttak en gekroonde W. Het ronde teken
volgt de eerdere overtrek van de vergrote strook bij het latere inlichtingenbureau.
Het verband is doorgezet over de hal. De leesrichting van de schildering is per wand
gecorrigeerd. De kleuren komen van museumvoorbeelden. Het precieze verband, de kleuren
in Nijmegen en de invulling van de emblemen blijven een interpretatie. Zie de
[werktekening en fotoverantwoording](texturen/makkum/README.md).

## 29 december 2026 · B1.1 · Verf en glazuur bij het pleinraam

De overgetrokken vormen uit kist 9 en de plaatsing op alle vier de wanden zijn gelijk
gebleven. De kleur van de gebroken witte grond is getemperd en het verschil tussen geel
en lichtblauw is vergroot. Vergelijk bij de vruchtenparen de donkere plekken met de
dubbele bogen op RAN F33161. De grijswaarden geven geen uitsluitsel over de historische
pigmenten. De vier halopnamen zijn bij gelijke camerastanden en belichting getoetst.
De beschildering, het verband, de eigen aanzet op de hoge strook en het ronde teken blijven
een reconstructie. Zie [beschildering en bronnen](texturen/makkum/README.md).

### 29 december 2026 · B1.1 · Afwerking bij vensterbank en plint

Onder de drie banken aan het plein loopt de steen met een afschuining van 40 mm
hoog en 16 mm diep terug. De opstand bestaat uit 115 mm steen en een donkere glazuurrand van
25 mm boven de lichte bies, met de bestaande voegassen. Het verloop
van de schaduw verzacht de overgang naar de steen. Werkmaten naar F33161. Geen
verschuiving van het glas of van de vier beschilderde rijen. De twee ramen
aan het perron behouden hun eigen hoogte. De vijf banken zijn aan de onderzijde
gesloten en de 36 dagkanten van de hoge bekleding sluiten aan op de nis.

Onder de afgeronde lijst komen de voegen van de geglazuurde strook uit op die
van het tegelveld. De bestaande plintkop van 65 mm boven 185 mm steen is als
smalle rij uitgevoerd. Donker en licht naar F65729 en F65731, controle F65730.
De maat van de plint, het lijstprofiel en de positie van de nissen blijven gelijk.
Bij de hoge ramen toont F65733 een andere betegelde dorpel. Vergelijk ook de
glanslijn en de voeg op HUA 172199 uit 1941. C voor de precieze opbouw van de
randtegels, het blauwzwart, de lijnen in de biezen en de geslepen steen. Geen
bevestiging van de steensoort of afzonderlijke leverancier in de krant uit 1894.

De randtegels gebruiken één diepe inktblauwe basistoon (#23293e), afgestemd
op de donkerste lijnen van de bestaande kist 9-tekening. De oplichting bij het raam,
op de plintkop en in de nis is uit de basiskleur gehaald. Onder de ronde lijst heeft elk tegeltje een licht gebogen vlak.
Het glazuur reflecteert vooral langs de randen. Het cement blijft matter. In de
36 dagkanten lopen de bies en de beschildering mee om de buitenhoek.
De steen onder de plintkop is iets donkerder dan in de vorige proef. De voegen in de stenen pijlers bij het plein
blijven vrij. C voor de kleur van de steen en de beschildering om de hoek. F33161 en F65729
geven hier geen uitsluitsel over een motief, kleur of materiaal. De bestaande
kleurkaart en het reliëf blijven behouden. De kijker tempert de felste
raamreflecties op het geschilderde veld naar het licht ter plekke.


Bij de herijkte camera voor RAN F33161 begint de donkere rand nu op
y 2228 tegen 2230,5 in de scan. De glas- en bankmaten, plinthoogte
(185 mm steen plus 65 mm glazuur), vier rijen met motieven en positie
van beide biezen zijn behouden. Het lichtere glazuur van de 14 mm
onderbies verstrooit de weerspiegeling zonder extra penseelstrepen of
korrel in de normaal. De vaste lichte verflijn op de blauwe rij is
vervallen. De ronde bovenkant en het horizontale vlak vangen meer
raamlicht dan de voorkant. De overgang naar de donkere plint ligt in
de proef nog circa 7 scanpixels lager dan op F33161. De vloerrand
schuift bijna 4 pixels mee. De precieze opbouw blijft een aanname (C).

## 29 december 2026 · Gezamenlijke stationsversie (Codex GPT-6)

- Tim keurde de getoonde dierenkop uit #319 goed voor PEN2. De overige 31
  gaanderijkapitelen houden hun bestaande vorm. De twaalf ramshoorns hebben
  elk een eigen aanzicht in de kijker. De vier blinde muurzijdes blijven dicht.
- De segmentbogen van de [noordkop](boom/D_bijgebouwen/D1_douanegebouw/D1.5_noordkop.md)
  en de [zuidkop](boom/D_bijgebouwen/D2_bestelgoederengebouw/D2.4_zuidkop.md) krijgen
  elk zeventien blinde nissen. De drie middelste per boog werden in HUA 959-3214
  en 959-3213 eerder als vensters gelezen. Op aanwijzing van Tim zijn ze in beide
  gevels gemetseld zoals de aangrenzende nissen (C). De drielichten blijven van glas.
- De kijker kiest bij het lopen en draaien de reflectie van de eerst zichtbare ruit.
  De vloer van de hal kreeg op verzoek van Tim meer glans. De helderheid van
  weerspiegelde ramen wordt begrensd. De mate van glans is een schatting naar
  RAN F65730 en F33161. De afwerking van de vensterbank blijft apart instelbaar.
- De schermschaduw wordt aangevuld met contactkaarten van de ingepakte vorm.
  De zuinige stand beperkt de extra kaarten tot de vloer.
- De zelfstandige fotomodus ondersteunt scherpstellen, diafragma en opslaan.
  Met de optionele archiefset komen daar acht fotoplekken, vergelijking en
  een eigen album bij. Eigen opnamen blijven in de browser van de bezoeker.

De bron en de webuitgave worden afzonderlijk bijgehouden. De gewijzigde nissen,
vensterbanken en tegelrichting vragen bij een volgende webbouw controle van de
geometrie, belichting, contactkaarten en galm. De bouw van vóór dit besluit
toont nog de oude nissen en vensterbanken.

## 29 december 2026 · Geluid onder de luifel (Codex GPT-6)

In de gecombineerde webbouw krijgen vijf van de 470 driehoeken van het
luifeldak een zichtbare achterkant. De geluidscontrole herkende de aparte
materiaalnaam `rug_luifeldak` niet. Die valt nu net als `luifeldak` onder
`stof.dak` in three/geluid.toml. De coëfficiënten blijven gelijk. De controle
met de 315 groepen uit de nieuwe bouw geeft voor elke groep één indeling.

## 29 december 2026 · Verkennen na de openingsfilm (Codex GPT-6)

In de gecombineerde versie van #340 verborg de filmopmaak bij Verkennen
ook de knoppen van het album. Alleen in de combinatie van film en album
mag het paneel weer zichtbaar worden zodra de kijker klaar is. Tijdens
de film, na de film op het eindscherm, bij metingen, zonder bediening
en bij fouten houden de bestaande verbergregels voorrang.

Alle 27 opmaakcontroles zijn geslaagd. In Chromium met WebGPU op 1280 × 720
en op gesimuleerd telefoonformaat 390 × 844 kon ik na de start van beide
filmvarianten de film overslaan, geluid starten, een eigen foto maken,
het album openen en teruggaan naar het station. Geen nieuwe modelbouw.

## 30 december 2026 · GTN op het Stationsplein (Codex GPT-6)

E4.2, vervolg op #72 en #218. Stand en hoofdmaten behouden. F32804 en
F91747 tonen al vroeg een open kroon. De datering in het dossier is bijgesteld.
Portalen, gebogen huiven, panrijen, goot, klokwerk, hoekbank, bovenlichten en
vitrine uitgewerkt. In de tweede ronde zijn de deurpanelen in verstek gezet,
de kruk en het langschild afgerond en de nerf van de zitlatten gecorrigeerd.
Een laatste proef verfijnde de rand van het sleutelgat en de glans van het
beslag. Kleuren, inrichting, windvaan en beslag blijven reconstructies (C).

Het model heeft 302.820 driehoeken na plaatsing, de lichte kijker 25.042.
De toets vond na herstel van de goothoeken geen dubbele vlakken. Van 12.329
zichtlijnen met glas als eerste treffer gingen er 37 geheel door het huisje.
De proef zonder schotten en uitrusting gaf 2.497 op 12.512. Geen doorsnijding
van de tramgeometrie boven de stoep. Alle 42 uitvoergroepen zijn getoetst op
materiaalindeling en detailcoördinaten. De klokken in de nieuwe cameraproef
op F32804 wijken circa 23 en 6 px af. Voor de volgende ronde blijven een
indelingsplan, kleurbewijs en een opname van de westzijde van belang.

Lokale bouw en controle van de varianten met de proef van de uitvoergroepen
duurden circa 15 s. Het pleinbeeld van het losse huisje kostte 15,5 s en de
detailopname van de kruk 23,5 s met Cycles op de Apple M1. Controleer bij de
gezamenlijke bouw het licht onder de kap, de ruiten en de extra geometrie.

### Nameting GTN · 30 december 2026 · Codex GPT-6

Op verzoek van Tim dezelfde camera’s voor en na de correctie gebruikt. Op F32804
meet het scherm circa 106 px. De projectie is van 152,5 naar 105,4 px gegaan.
Een eerste versmalling van de paal liet nog uitstekende sierlijsten staan. Na
herstel van de aansluiting is de breedtefout op alle zes regels meer dan
gehalveerd. Op GN8177 meet de paal nog 19 px tegenover circa 14–16 px. De
dakligging op 809779 verandert niet. De eerdere variant blijft lokaal bewaard.

De eindproef heeft 302.890 driehoeken, de lichte variant 25.038. Van 11.751
eerste treffers op glas gaven er 39 vrij doorzicht. Geen gelijke of lege vlakken
en geen missers bij de plafondtoets. De controles van de looplijn, tram,
42 uitvoergroepen en materiaalregels zijn herhaald. Circa 15 s voor de bouw
en controle van de varianten met de uitvoerproef. Gezamenlijke toets bij de
volgende integratie.

### Hoeken GTN · 30 december 2026 · Codex GPT-6

E4.2, vervolg op de fotoproef bij #72 en #218. RAN GN44446 (1930) laat banken zien
aan weerszijden van het portaal en een breed onverdeeld veld rechts. F91746 en F93257
zijn als hetzelfde gezicht behandeld. Geen maat afgeleid uit de inventaris van doos
123 van de NVBS. Geen van deze bronnen bewijst het wandmateriaal in 1935–1939.

In de nieuwe proef ligt het begin van de gebogen hoek 0,54 m achter de laatste
raamstijl. De wand van 1,75 m straal, zijwangen, bank met booglatten, betimmering
en plankvloer volgen de nis. Op de bocht vervallen per hoek zes glasvlakken.
Op de rechte stukken blijft het glas staan. Herhaling rondom en afwerking C.
Met `hoekvorm = "schuin"` keren de eerdere glasvakken en het scherm terug.

Voor de eerste vergelijking zijn de twee zichtbare banken op GN44446 en de bank
op F91746 en F32804 afgelezen. Voor GN44446 geldt een kwart van de originele
beeldmaat. De horizontale afwijking van de acht uiteinden op de geprojecteerde
modellen daalt gemiddeld van 18,5 naar 5,8 px. Op F91746 wordt de breedte van
de zitting minder nauwkeurig. Het verschil tussen een vlakke en gebogen bank
op gelijke terugstand is klein. De foto’s beslissen de boogstraal niet.

De volumeproef, de twee lichte standen en de rijke uitvoering gaven geen
dubbele of ontaarde vlakken. In de rijke uitvoering bleven 56 glasvlakken over.
De extra proeven in Station-bijgebouwen/GTN-hoeken/controle hebben de wand, wangen,
planknaden en 113 doorsneden van de houten latten getoetst. De eerdere overdracht
in Station-bijgebouwen/GTN blijft apart beschikbaar.

## 30 december 2026 · Gezamenlijke stationsversie (Codex GPT-6)

De gezamenlijke bronversie bouwt voort op #340–342. In 84 geteste bijdragen
zitten 62 interieuronderdelen, de ondergrond, vijf onderdelen van het plein,
vijftien ornamentbijdragen en versie 7 van de reflecties. De ondergrond hoort
bij de reizigers- en bagageroute. Voor de seinpost, wachtkamer, perronplaat,
trap, noordelijke plint en hoge traptoren zijn de laatste correcties gebruikt.
De bovenste dienstlift blijft dicht. Deelproeven en gereconstrueerd meubilair
kunnen afwijken van de werkelijke inrichting in 1935–1939.

De buitenste sluitstenen uit #321 en #322 krijgen de goedgekeurde B1-vorm.
De twee binnenstenen en de eerdere toestand van #320 blijven behouden. De
grote hangrozet uit #323 en de overige vrijgegeven herhalingen zijn opgenomen.
De onzekere toewijzing van de elf leeuwen onder de perronkap blijft open.

De oude ingangen krijgen bij de gezamenlijke plaatsing één bestemming.
Verwijzingen met licht of gewoon kiezen de zuinige stand, vol kiest de
ruime stand. De kijker leest opties en ankers samen. Bij ontbrekende WebGPU
of een herhaalde vastloper verschijnt een melding op dezelfde pagina.

De acht bronproeven voor glas en reflecties en negen toegangsproeven slagen.
In de aanvullende Blender-proef van de dienstvertrekken zijn twaalf camera’s,
26 looprichtingen, 81.984 meetpunten en de plint van de adjunct gecontroleerd.
Blender voegde bij camera 11 het achtervoegsel .001 toe omdat de maas al
dezelfde naam had. De hercontrole op het bewaarde bestand onderscheidt beide
objecttypen. De eerste kijkerproef gebruikt de nieuwe code op de eerdere
webgegevens. De gezamenlijke export en webtoets volgen afzonderlijk.

### 30 december 2026 · Codex · materiaalcontrole bij #343

Bij de gezamenlijke materiaalcontrole bleek dat de klokkap wel een kleur
had in gebouw.toml, maar nog geen eigen Blender-materiaal. Het ongeverfde
hout gebruikt nu die kleur. De matte afwerking met ruwheid 0,75 is een
aanname (C). De echte objectbouw met materialen slaagt in beide
detailstanden met 227 en 723 vlakken. Er is geen station gerenderd.

Voor het nieuwe interieur, de klokkap en het plein zijn 75 namen aan het
bestaande klankmodel gekoppeld. De toewijzingen zijn schattingen. De
controle met stofVan slaagt ook op de 315 groepen van de vorige bouw.
Controleer opnieuw na de gezamenlijke export en het maken van achterkanten.

De vijf materiaalpatronen met een unieke vlakindeling zijn ook met een
achterkant getoetst. De achterkant van de nisschilderingen kreeg daarbij
dezelfde klankstof als de voorkant. Die achterkant kwam in de vorige
bouw niet voor en kan bij een gewijzigde doorkijk wel ontstaan.

### 30 december 2026 · Codex · glans van de telefooncel bij #343

Bij de eerste vormberekening van het gezamenlijke station kreeg het
lichtprogramma drie lege glanswaarden voor cel_glas. Het spiegelende
deel van de mengshader gebruikt metaalwaarde 1. De vaste kleur is dan
de grenswaarde van de glans. Die waarde gaat nu rechtstreeks mee.
De berekening weigert een niet-eindige glans vóór het schrijven van JSON.

De toets op alle 469 groepen vond alleen bij het glas van de telefooncel
een verschil. De glasdoorlaat, de shader en de berekende geometrie blijven
gelijk. De eerste vormstap duurde circa 35 seconden. De kleuruitvoer
duurde 2.887 seconden en blijft bruikbaar. De volgende stap is de
zichttoets met de gecorrigeerde waarden.

### 31 december 2026 · Codex · blokkenindeling van de webkijker bij #343

De ingepakte indeling van 347.931 blokken beslaat 11.346.883 bytes.
De site verdeelt haar over twee bestanden onder de cachegrens van 10 MB.
De kijker haalt ze tegelijk op en leest ze in de oorspronkelijke volgorde.
Kleinere modellen en de bouwmap houden hun ene bestand. De contactkaart,
de mistproef en de ornamenttoets lezen beide indelingen.

De hoofdbelichting duurde circa 115 minuten. Voor deze wijziging blijft
het hele model bruikbaar. De volgende stap is de vergelijking van alle
bytes met de bouwmap en de proef in de volledige kijker.

### 31 december 2026 · Codex · weerspiegeling van de lichtmasten bij #343

Bij de nieuwe proef hingen 27 van de 47 berekende bollen op 93,4 cm.
De koplampen in de fietsenstalling delen hun materiaal met de lichtmasten.
Voor de weerspiegeling op straat tellen nu alleen de vlakken boven de
masthoogtegrens van 3 m mee. De kaart van de 20 bollen behoudt alle
posities en gebruikt alleen hun eigen oppervlak voor de straal. Alle
512 lage driehoeken liggen onder 1 m en de 23.798 hoge liggen boven 4 m.
Fietsen, lichtkaarten en grondmetingen blijven gelijk.

De weerproef laadt nu ook de modules voor reflecties en contactschaduw.
De bestaande toets voor het dak en de hoogte van de lampen slaagt in
circa drie seconden. Controleer hierna het definitieve webpakket bij regen.
