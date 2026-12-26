# De film tijdens het laden

Wie de kijker opent, ziet eerst een film van bijna een minuut. Die begint bij het station van nu, vraagt hoe het er vroeger uitzag, gaat in stappen terug in de tijd en eindigt bij het station van voor de oorlog. Ondertussen laadt het model, en onderin zie je hoe ver dat is. De laatste foto gaat over in het model, precies op dezelfde plek. Vanaf daar loop je zelf rond.

Zo weet je waar je naar kijkt voordat je begint: mensen die het model voor het eerst zagen, herkenden het oude station niet.

## Maken

```bash
gebouwen/G0228_station/three/film/maak.sh
```

Dat haalt de foto's op, knipt ze uit, neemt de film twee keer op (liggend en staand) en zet alles klaar in `three/uit/film/`. Op de Mac mini M1 duurt het ongeveer vier minuten. `maak.sh klaar` stopt voor de opname; dan kun je de film al bekijken. Daarna zet deze opdracht de film in `three/site/`:

```bash
THREE_FILM=1 node gebouwen/G0228_station/three/gereedschap/pak.mjs --alleen-web
```

Dat is de gewone kijker. De film die bezoekers meestal zien, staat voor het volledige model, in `proef-volledig/`. Zo komt hij daar:

```bash
THREE_DELEN=<cache/volledig/<commit>/delen> THREE_SITE=<map> THREE_FILM=1 node gebouwen/G0228_station/three/gereedschap/delen.mjs site
```

Daarna plaatst `publiceer.sh` hem (zie `LOGBOEK_THREE.md`, #240). Het model verandert daar niet van, dus dat is snel klaar.

Zonder `THREE_FILM=1` komt er geen film in de site en laadt de kijker zoals altijd. Ook `publiceer.sh` weigert een site met een film erin, tenzij je `THREE_FILM=1` meegeeft. Dat is met opzet: de film bestaat uit archieffoto's, en **of die openbaar online gaan, beslist de gebruiker**. Voor de openbare pagina `proef/` is dat akkoord er sinds 25 december 2026, en voor `proef-volledig/` sinds 26 december 2026. In git komen de foto's en de film nooit.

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
| 2 - 6 | het station komt op, en daarachter 2026 | Zo kennen we het nu. |
| 6 - 9 | alleen de zin | Maar hoe zag het er vroeger uit? |
| 9 - 17 | terug langs 2013, 1996, 1975 en 1957, elk twee tellen | |
| 17 - 20 | 1954 | Dit gebouw staat er pas sinds 1954. |
| 20 - 26 | de torenklok in; de wijzers draaien terug en het jaartal telt mee, van 1954 naar 1944 | |
| 26 - 28 | de klok staat stil | 22 februari 1944 om 13.28 uur |
| 28 - 33 | de verwoeste zuidvleugel | Er vielen bommen op de stad en op het station. |
| 33 - 37 | de verwoeste zuidvleugel | Bijna 800 mensen kwamen om het leven. |
| 37 - 42 | het uitgebrande station | Later dat jaar brandde de rest van het station uit. |
| 42 - 46 | de ruïne in 1945 | Dit bleef ervan over. |
| 46 - 51 | van de straat naar de torenspits wordt alles weer heel; 1945 wordt 1940 | Dit was station Nijmegen. |
| 51 - 54 | de hele voorgevel | Tot nu toe zag je het alleen in zwart-wit. |
| daarna, in de pagina | 1940 wordt 1939; de foto wordt het model, eerst in grijs, dan in kleur | Nu loop je er voor het eerst zelf doorheen. |

Wie de film overslaat of al kent, ziet als laatste beeld "Dit was station Nijmegen." Wie terugkomt, leest daarna "Loop er zelf rond."

Zo is hij geregisseerd, na de reacties op de eerste versie (die was te snel en er was te veel tegelijk te zien):

- **Nooit twee nieuwe dingen tegelijk.** Eerst staat het beeld, dan komt de zin. Een zin staat altijd in het midden.
- **Tijd om te lezen.** Een zin van tien woorden blijft drie en een halve tel staan. De controle van HyperFrames (`npx hyperframes check`) meldt een zin die te kort staat.
- **Elke beweging betekent één ding.** Van links schuift een ouder beeld over het vorige: terug in de tijd. De toren blijft daarbij op zijn plek, dus je ziet eerst het gebouw veranderen en dan cijfer voor cijfer het jaar. Naar rechts loopt de tijd vooruit: de foto's van 1944 en 1945 glijden als één strook voorbij. Omhoog wordt het station weer heel.
- **Eén plek om naar te kijken.** In de strook is alleen de foto in het midden licht.
- **De klok draait terug naar het bombardement.** Het is de torenklok op de foto van 1954: de camera duikt erin, en de getekende klok ligt precies op de echte. De wijzers draaien drie en een half uur terug in de goede verhouding, vertragen, en verspringen op het eind één minuut, zoals een stationsklok.

Waar het op steunt:

- Op 22 februari 1944 om 13.28 uur vielen Amerikaanse bommen op de stad. Officieel zijn er 773 doden, waarschijnlijk meer dan 800. Dat getal geldt voor de hele stad. ([Wikipedia over het bombardement](https://nl.wikipedia.org/wiki/Bombardement_op_Nijmegen_%2822_februari_1944%29), [Historiek](https://historiek.net/het-bombardement-op-nijmegen-1944/1845/))
- Het station was daarna zwaar beschadigd, maar het stond er nog. In het najaar van 1944 brandde de rest uit, na een Duits bombardement. De film zegt dus niet dat één bombardement het hele gebouw heeft verwoest. Nederlandse bronnen noemen oktober, de Engelse Wikipedia september; daarom staat er "later dat jaar". ([Wikipedia over het station](https://nl.wikipedia.org/wiki/Station_Nijmegen), [Nijmegen Online](https://www.nijmegenonline.nl/station-nijmegen/))
- Het station van nu is van Sybold van Ravesteyn en ging open in 1954. Daarna is het diverse malen verbouwd; de laatste grote werkzaamheden lopen sinds 2019. ([Wikipedia over het station](https://nl.wikipedia.org/wiki/Station_Nijmegen)) De toren staat er sinds 1954. Daarom ligt elke foto met de toren op dezelfde plek.
- De laatste foto, RAN GN8177, dateert het archief omstreeks 1930. De versiering op het plein past bij het feest voor de eerste elektrische trein, rond 1 april 1940 (`boom/0_algemeen/0.2.8_het_station_in_gebruik.md`). Daarom staat er 1940 bij, en pas bij het model 1939.

## Foto's

`fotos.json` is de lijst: maker, archief, licentie, vindplaats en het adres van het beeld. Dezelfde lijst staat op de pagina, achter het knopje met de i. De regels:

- alleen foto's met een open licentie of uit het publieke domein, met de maker erbij;
- de lucht gaat eraf en de foto's worden even groot gelegd. Verder blijft de foto zoals hij is, tenzij het in de lijst staat (veld `noot`);
- geen mensen uitknippen en ergens anders neerzetten;
- de foto's van 1944 worden niet geknipt.

De film valt net als de andere beelden van het project onder CC BY-SA 4.0. Dat past bij de licenties van de foto's.

## Iets veranderen

| Wat | Waar |
|---|---|
| een tekst | `TEKST` bovenin `film.js`: ook die van het slot in de pagina en die voor schermlezers |
| volgorde, kleur of letter per jaartal | `TOREN` in `film.js` |
| het tempo | `SCHUIF` en `MAATSLAG` (de jaren), `DRAAI` (de klok), `STAP` en `rust` (de strook) in `film.js` |
| plaats en grootte | `MAAT` in `film.js`: liggend en staand apart |
| een andere foto | een regel in `fotos.json`, de knipmaten in `knipsels.json` (uitleg in `knip.py`) en de foto in `TOREN`. Kijk de rand na in `three/cache/film/controle/`. De foto's uit de eerste versie die nu niet meedoen, staan met hun knipmaten in de geschiedenis van git (voor issue 236) |
| de letter van de teksten | `Lopend` in `film.css`, plus de regels met `jost` in `maak.sh` en `web/film/speler.css` |
| de overgang naar het model | `web/film/speler.js` |
| wie de film al zag, een nieuwe versie één keer helemaal laten zien | het nummer bij `station3-film` in `web/index.html` en `web/film/speler.js`, nu 2 |

Alles in de film hangt van de tijd af, zodat elk beeld precies terug te vinden is. Gebruik dus geen `Math.random()`, geen klok en geen CSS-animaties. Kijk vooraf met `npx hyperframes preview` in `three/cache/film/liggend/` of `staand/`.

## De plek van de fotograaf

De kijker zet zijn camera precies achter de laatste foto. Waar die stond, staat in `camera.json`; `camera.py` rekent het uit op de voorgevel, de lichtmast en de telefooncel samen. **Verandert het model in de kijker van maat, draai `camera.py` dan opnieuw**, en daarna `maak.sh`. Anders verspringen de gevel en de mast in de overgang. De film zelf verandert daar niet van: alleen `gegevens.js` moet mee.

Sinds 26 december 2026 hoort `camera.json` bij het volledige model, met de nieuwe gevelhoogte (#195). De gewone kijker op `proef/` heeft nog het oudere, hogere model, en zijn eigen `gegevens.js` met de camera die daarbij hoort. Zet die niet over elkaar heen zolang dat model niet opnieuw is gebouwd.

## Waarmee

- [HyperFrames](https://github.com/heygen-com/hyperframes) (Apache-2.0) maakt van een webpagina een video, beeld voor beeld. `maak.sh` zet de gebruiksmetingen en het automatisch bijwerken uit.
- [GSAP](https://github.com/greensock/GSAP) (gratis licentie, ook voor commercieel gebruik) regelt de tijdlijn. Het zit alleen in het maken, niet in de site.
- De letters zijn Jost, Figtree, Fira Sans, Archivo Black, Caprasimo, Bevan en Abril Fatface, allemaal onder de SIL Open Font License, via [Fontsource](https://fontsource.org).

Een video in plaats van bewegende HTML, omdat de browser een video buiten de code van de pagina om afspeelt. Hij blijft daardoor vloeiend terwijl het model wordt uitgepakt.
