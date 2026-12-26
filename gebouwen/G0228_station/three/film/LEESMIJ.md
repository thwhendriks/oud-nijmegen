# De film tijdens het laden

Wie de kijker opent, ziet eerst een film van bijna anderhalve minuut. Die begint bij het station van nu en vraagt of het er altijd zo uitzag. Dan gaat hij jaar voor jaar terug, langs 1954 en het bombardement van 1944, tot het oude station er in 1894 nieuw bij staat. Je leest wie het ontwierp, en daarna gaat het vooruit tot vlak voor de oorlog. Onderin loopt een tijdlijn mee. Ondertussen laadt het model, en bovenin zie je hoe ver dat is. De laatste foto gaat over in het model, precies op dezelfde plek. Vanaf daar loop je zelf rond.

Zo weet je waar je naar kijkt voordat je begint: mensen die het model voor het eerst zagen, herkenden het oude station niet.

## Maken

```bash
gebouwen/G0228_station/three/film/maak.sh
```

Dat haalt de foto's op, knipt ze uit, neemt de film twee keer op (liggend en staand) en zet alles klaar in `three/uit/film/`. Op de Mac mini M1 duurt het ruim zes minuten. `maak.sh klaar` stopt voor de opname; dan kun je de film al bekijken. Daarna zet deze opdracht de film in `three/site/`:

```bash
THREE_FILM=1 node gebouwen/G0228_station/three/gereedschap/pak.mjs --alleen-web
```

Dat is de gewone kijker. De film die bezoekers meestal zien, staat voor het volledige model, in `proef-volledig/`. Zo komt hij daar:

```bash
THREE_DELEN=<cache/volledig/<commit>/delen> THREE_SITE=<map> THREE_FILM=1 node gebouwen/G0228_station/three/gereedschap/delen.mjs site
```

Daarna plaatst `publiceer.sh` hem (zie `LOGBOEK_THREE.md`, #240). Het model verandert daar niet van, dus dat is snel klaar.

Zonder `THREE_FILM=1` komt er geen film in de site en laadt de kijker zoals altijd. Ook `publiceer.sh` weigert een site met een film erin, tenzij je `THREE_FILM=1` meegeeft. Dat is met opzet: de film bestaat uit archieffoto's, en **of die openbaar online gaan, beslist de gebruiker**. Een nieuwe versie van de film ziet hij eerst. Voor de openbare pagina `proef/` is dat akkoord er sinds 25 december 2026, en voor `proef-volledig/` sinds 26 december 2026. In git komen de foto's en de film nooit.

Eenmalig nodig:

- `node` en `ffmpeg`, en `npm ci --ignore-scripts` in deze map;
- een browser: de headless Chromium van Playwright of Google Chrome;
- Python met `opencv-python-headless` en `numpy`. Staan die niet in je gewone Python, maak dan een eigen omgeving en geef die mee met `PYTHON=/pad/naar/python3`.

Eerst op een echte telefoon proberen kan met een besloten pagina, bijvoorbeeld op claude.ai. Dit zet er alles voor in een map:

```bash
node gebouwen/G0228_station/three/gereedschap/proefpagina.mjs <map>
```

## Het verhaal

| Tijd (s) | Beeld | Tekst |
|---|---|---|
| 0 - 2 | alleen de zin, midden in beeld | Dit is station Nijmegen. |
| 2 - 5 | het station komt op, daarachter 2026, en onderin de tijdlijn | Zo kennen we het nu. |
| 5 - 8 | | Maar zag het er altijd zo uit? |
| 8 - 11 | alleen de zin; de tijdlijn zoomt uit tot 1894, en weer in | In 1894 noemde een krant het station een paleis. |
| 11 - 29 | terug langs 21 foto's, van 2025 tot 1956 | |
| 29 - 32 | 1954; de tijdlijn staat stil en zoomt in | Het station van nu is van 1954. |
| 32 - 37 | de torenklok in; de wijzers draaien terug en het jaartal telt mee, van 1954 naar 1944 | |
| 37 - 39 | de klok staat stil | 22 februari 1944 om 13.28 uur |
| 39 - 43 | de verwoeste zuidvleugel | Er vielen bommen op de stad en op het station. |
| 43 - 47 | de verwoeste zuidvleugel | Bijna 800 mensen kwamen om het leven. |
| 47 - 52 | het uitgebrande station | Later dat jaar brandde de rest van het station uit. |
| 52 - 55 | de ruïne in 1945 | Dit bleef ervan over. |
| 55 - 59 | van de straat naar de torenspits staat alles er weer, en de tijdlijn loopt terug naar 1894 | Dit was station Nijmegen. |
| 59 - 62 | het portret van de architect komt ernaast | De architect was Cornelis Peters. |
| 62 - 66 | Amsterdam Centraal | Zijn leermeester ontwierp Amsterdam Centraal. |
| 66 - 72 | vooruit langs negen foto's, van 1900 tot 1935 | Bijna vijftig jaar lang kwam je hier aan. |
| 72 - 75 | 1940 | Zo stond het er vlak voor de oorlog. |
| 75 - 78 | de tijdlijn zoomt uit tot alles erop past: het oude station van 1894 tot 1944, het station van nu vanaf 1954 | |
| 78 - 83 | de hele voorgevel | Tot nu toe kende je het alleen van oude foto's. |
| daarna, in de pagina | De foto wordt het model, eerst in grijs, dan in kleur | Nu loop je er voor het eerst zelf doorheen. |

Wie de film overslaat of al kent, ziet als laatste beeld "Dit was station Nijmegen." Wie terugkomt, leest daarna "Loop er zelf rond."

Zo is hij geregisseerd, na de reacties op de eerste twee versies. De eerste ging te snel; de tweede was rustiger, maar traag tussen de jaren, en miste de beweging van de eerste:

- **Eén vraag zet de reis in gang**, en één zin belooft wat er wacht. Verder vertelt de film wat er gebeurde, en trekt de kijker zelf zijn conclusie.
- **Het ritme.** Rustig op gang, dan steeds sneller langs de jaren, en vertragen naar 1954. Daar staat hij even stil. Dan iets vlotter door naar 1944.
- **Elk jaar komt voorbij.** Het grote jaartal achter het station telt elk jaar mee, ook als er geen foto van is. Er zijn nooit meer dan elf jaren tussen twee foto's.
- **Elke tijd zijn eigen stijl.** Kleur, cijfers en patroon horen bij de jaren van de foto: de strepen van nu, een zigzag in de jaren negentig, een zon in de jaren tachtig, bogen in de jaren zeventig, sterren in de jaren vijftig.
- **De tijdlijn is het anker.** Het is een spoorlijn met elk jaar erop. Links ligt vroeger, de stip in het midden is waar je bent, en de vier belangrijke jaren hebben een eigen stip: 1894, 1944, 1954 en 2026. Bij drie daarvan zoomt hij in.
- **Eerst staat het beeld, dan komt de zin**, altijd in het midden. Een zin van tien woorden blijft drie en een halve tel staan. De controle van HyperFrames (`npx hyperframes check`) meldt een zin die te kort staat; over de cijfers die doorrollen geeft hij een waarschuwing, en dat is hier de bedoeling.
- **Elke beweging betekent één ding.** Een foto valt op zijn plek: een ander jaar. De toren, en later de voorgevel, staat steeds op dezelfde plek, dus je ziet het gebouw veranderen. Naar links glijden 1944 en 1945 voorbij: de tijd loopt vooruit. Omhoog staat het station er weer.
- **De klok draait terug naar het bombardement.** Het is de torenklok op de foto van 1954: de camera duikt erin, en de getekende klok ligt precies op de echte. De wijzers draaien drie en een half uur terug in de goede verhouding, vertragen, en verspringen op het eind één minuut, zoals een stationsklok.

Waar het op steunt. De kranten staan op Delpher, de krantenbank van de Koninklijke Bibliotheek:

- **Een paleis.** Het [Algemeen Handelsblad van 8 augustus 1894](https://resolver.kb.nl/resolve?urn=ddd:010147448:mpeg21:a0009) wil "een denkbeeld geven van dit paleis". Dat was bij het feest voor de opening. Het station was sinds 8 juli in gebruik ([Het Vaderland, 5 juli 1894](https://resolver.kb.nl/resolve?urn=MMKB23:001429004:mpeg21:a00045)); de bouw begon in 1892.
- **De architect.** Rijksbouwmeester Cornelis Hendrik Peters (1847-1932); het Handelsblad noemt hem in hetzelfde stuk. Hij leerde het vak bij Pierre Cuypers ([Wikipedia](https://nl.wikipedia.org/wiki/Cornelis_Peters), [Bulletin KNOB](https://bulletin.knob.nl/index.php/knob/article/download/770/829/966)), en die ontwierp Amsterdam Centraal, samen met Dolf van Gendt ([Wikipedia](https://nl.wikipedia.org/wiki/Station_Amsterdam_Centraal)). Peters tekende ook het postkantoor in Amsterdam dat nu Magna Plaza heet, niet de Bijenkorf.
- **13.28 uur.** Op 22 februari 1944 vielen toen Amerikaanse bommen op de stad. Officieel zijn er 773 doden, waarschijnlijk meer dan 800. Dat getal geldt voor de hele stad. ([Wikipedia over het bombardement](https://nl.wikipedia.org/wiki/Bombardement_op_Nijmegen_%2822_februari_1944%29), [Historiek](https://historiek.net/het-bombardement-op-nijmegen-1944/1845/))
- **Later dat jaar.** Het station was na februari zwaar beschadigd, maar het stond er nog. De film zegt dus niet dat één bombardement het hele gebouw heeft verwoest. Het hoofdgebouw brandde uit bij de gevechten van september 1944, schrijven het [Algemeen Handelsblad](https://resolver.kb.nl/resolve?urn=KBNRC01:000042742:mpeg21:a0144) en het [Nijmeegsch Dagblad](https://resolver.kb.nl/resolve?urn=MMRANM03:048396049:mpeg21:a00110) van 1 juni 1954. Jongere bronnen noemen oktober ([Wikipedia over het station](https://nl.wikipedia.org/wiki/Station_Nijmegen), [Nijmegen Online](https://www.nijmegenonline.nl/station-nijmegen/)). Daarom noemt de film geen maand.
- **1954.** Het station van nu is van Sybold van Ravesteyn en ging op 1 juni 1954 officieel open (dezelfde twee kranten). Daarna is het een paar keer verbouwd; de laatste grote werkzaamheden lopen sinds 2019. De toren staat er sinds 1954. Daarom ligt elke foto met de toren op dezelfde plek.
- **Bijna vijftig jaar.** Van juli 1894 tot februari 1944.
- **1940.** De laatste foto, RAN GN8177, dateert het archief omstreeks 1930. De witte zuil op het plein is de verkeerszuil van Charles Estourgie voor het Spoorwegfeest, toen op 30 maart 1940 de eerste elektrische trein reed. Kranten uit die week beschrijven hem ([PGNC, 30 maart 1940](https://resolver.kb.nl/resolve?urn=MMRANM02:000034691:mpeg21:a0008), [De Maasbode](https://resolver.kb.nl/resolve?urn=ddd:110529959:mpeg21:a0162)). Daarom staat er 1940 bij. Het model toont 1935 tot 1939, dus zonder de zuil en de vlaggenmast van dat feest.
- **Alleen van oude foto's.** Niet "alleen in zwart-wit", zoals in de tweede versie: er bestaan ingekleurde ansichtkaarten van het oude station, en die zitten nu in de film.

## Foto's

`fotos.json` is de lijst: maker, archief, licentie, vindplaats en het adres van het beeld. Dezelfde lijst staat op de pagina, achter het knopje met de i. De regels:

- alleen foto's met een open licentie of uit het publieke domein, met de maker erbij;
- het jaartal is dat van het archief. Geeft het archief een periode, dan staat het midden daarvan in beeld, en de periode in `noot`;
- de lucht gaat eraf en de foto's worden even groot gelegd. Verder blijft de foto zoals hij is, tenzij het in de lijst staat (veld `noot`);
- geen mensen uitknippen en ergens anders neerzetten;
- de foto's van 1944 worden niet geknipt.

De ruïne van 1945, het nieuwe station van 1894 en de laatste foto van 1940 zijn van bijna dezelfde plek genomen. `voorgevel.py` legt ze precies op elkaar; daarvoor zijn de eerste twee iets rechtgetrokken.

De film valt net als de andere beelden van het project onder CC BY-SA 4.0. Dat past bij de licenties van de foto's.

## Iets veranderen

| Wat | Waar |
|---|---|
| een tekst | `TEKST` bovenin `film.js`: ook die van het slot in de pagina en die voor schermlezers |
| foto, jaartal, kleuren, letter en patroon per jaar | `TERUG` en `VOORUIT` in `film.js` |
| het tempo | het derde getal in `TERUG` en `VOORUIT` (tellen per foto), `RIT` (hoe lang de jaren doorrollen), `DRAAI` (de klok), `STAP` en `RUST` (de strook) in `film.js` |
| de tijdlijn | `lijn` in `MAAT` (plaats en grootte) en `STIP` (de belangrijke jaren) in `film.js` |
| plaats en grootte | `MAAT` in `film.js`: liggend en staand apart |
| een andere foto | een regel in `fotos.json`, de knipmaten in `knipsels.json` (uitleg in `knip.py`) en de foto in `TERUG` of `VOORUIT`. Kijk de rand na in `three/cache/film/controle/` |
| de letter van de teksten | `Lopend` in `film.css`, plus de regels met `jost` in `maak.sh` en `web/film/speler.css` |
| de overgang naar het model, en de laadstand bovenin | `web/film/speler.js` en `speler.css`. Verandert `veilig`, `W` of `H` in `MAAT`, pas dan ook `.toneel > .film-video` in `speler.css` aan |
| wie de film al zag, een nieuwe versie één keer helemaal laten zien | het nummer bij `station3-film` in `web/index.html` en `web/film/speler.js`, nu 3 |

Alles in de film hangt van de tijd af, zodat elk beeld precies terug te vinden is. Gebruik dus geen `Math.random()`, geen klok en geen CSS-animaties. Kijk vooraf met `npx hyperframes preview` in `three/cache/film/liggend/` of `staand/`.

## De plek van de fotograaf

De kijker zet zijn camera precies achter de laatste foto. Waar die stond, staat in `camera.json`; `camera.py` rekent het uit op de voorgevel, de lichtmast en de telefooncel samen. **Verandert het model in de kijker van maat, draai `camera.py` dan opnieuw**, en daarna `maak.sh`. Anders verspringen de gevel en de mast in de overgang. De film zelf verandert daar niet van: alleen `gegevens.js` moet mee.

Sinds 26 december 2026 hoort `camera.json` bij het volledige model, met de nieuwe gevelhoogte (#195). De gewone kijker op `proef/` heeft nog het oudere, hogere model, en zijn eigen `gegevens.js` met de camera die daarbij hoort. Zet die niet over elkaar heen zolang dat model niet opnieuw is gebouwd.

## Waarmee

- [HyperFrames](https://github.com/heygen-com/hyperframes) (Apache-2.0) maakt van een webpagina een video, beeld voor beeld. `maak.sh` zet de gebruiksmetingen en het automatisch bijwerken uit.
- [GSAP](https://github.com/greensock/GSAP) (gratis licentie, ook voor commercieel gebruik) regelt de tijdlijn. Het zit alleen in het maken, niet in de site.
- De letters zijn Jost, Figtree, Fira Sans, Archivo Black, Caprasimo, Bevan, Abril Fatface, Limelight, Amarante en Gravitas One, allemaal onder de SIL Open Font License, via [Fontsource](https://fontsource.org).

Een video in plaats van bewegende HTML, omdat de browser een video buiten de code van de pagina om afspeelt. Hij blijft daardoor vloeiend terwijl het model wordt uitgepakt.
