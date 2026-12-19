# Logboek station

Schrijf na elke werkronde een korte notitie: datum, wie (mens of welk AI-model),
wat er is gedaan, wat de volgende stap is, en hoe lang het bouwen en renderen duurde.

| Datum | Wie | Wat | Volgende stap | Rekentijd |
|---|---|---|---|---|
| 2026-12-19 | Tim Hendriks met Claude | Map, gegevensbestand en opdracht klaargezet | Referentiefoto's kiezen | n.v.t. |
| 2026-12-19 | Claude Fable 5.2 | Ronde 1: 42 foto's bekeken en beschreven, maatstok bepaald, gebouw in negen bouwdelen opgedeeld, grijs volume gebouwd en over GN8177 gelegd | Ronde 2: gevels (vensters, speklagen, topgevels, torens) | bouwen 0,1 s; render 960 px 4 s (eerste keer 60 s door het laden van Cycles) |
| 2026-12-19 | Claude Fable 5.2 | Ronde 2: gevels op detailniveau 2, eerste materialen en plein; tweede standpunt F33007 geijkt; risaliet, torens en rechterpaviljoen bijgesteld | Ronde 3: materialen, licht en eindrender | bouwen 0,3 s; werkrender 960 px 6-7 s |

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
