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
