# Opdracht: bouw het station van 1894 in Blender

Bouw het verdwenen stationsgebouw van Nijmegen na als een betrouwbaar en
realistisch 3D-model. Werk zelfstandig. Neem de tijd om te onderzoeken, keuzes
te herzien en het werk in meerdere rondes te verbeteren.

Het doel is een model dat het waard is om te tonen: herkenbaar voor wie het
station van foto's kent, en controleerbaar voor wie wil weten waar elke maat
vandaan komt.

## Het gebouw

Het stationsgebouw van Nijmegen, ontworpen door C.H. Peters, gebouwd 1892-1894 in
neorenaissancestijl. Verwoest in 1944. Peiljaar voor het model: 1935-1939.
De bekende gegevens staan in `gebouw.toml`. De maten bepaal jij.

## De machine

Mac mini M1 (2020).

- Draai Blender zonder scherm: `scripts/blender.sh --background --python gebouwen/G0228_station/bouw.py`
- Render met Cycles op de grafische chip (Metal).
- Werkrender: 960 x 540, 32 samples, met ruisonderdrukking.
- Eindrender: 1920 x 1080, 128 samples, met ruisonderdrukking.
- Controleer het geheugen van de machine voordat je begint, en houd de scène daarbinnen.
- Noteer de bouwtijd en de rendertijd in `LOGBOEK.md`.

Pas de instellingen aan als dat een beter beeld geeft, en schrijf op waarom.

## Wat je vooraf krijgt

- `gebouw.toml`: de gegevens en vijf open vragen.
- `bronnen.md`: kandidaat-foto's uit het archief. De gekozen foto's hebben een x.
- `referenties/`: de gekozen foto's als bestand, met het documentnummer als naam.
  Deze map staat alleen op deze computer. Zet de foto's nooit in git.

Is `referenties/` leeg? Vraag dan eerst om de foto's.

## Werkwijze

1. **Bekijk alle referentiefoto's.** Schrijf per foto in `bronnen.md` wat erop staat:
   standpunt, welke gevel, wat scherp is, wat de schaal aangeeft (mensen, tram, deur).
2. **Deel het gebouw op in bouwdelen.** Bijvoorbeeld middenbouw, vleugels, torens,
   perronkap. Zet ze in `gebouw.toml`.
3. **Bepaal de maten.** Zoek eerst een harde maat: de bewaarde perronkap, een kaart
   op schaal, een bouwtekening. Leid de rest daaruit af. Schrijf bij elke maat de
   bron, de methode en de betrouwbaarheid (A, B of C).
4. **Bouw eerst het volume.** Alleen de hoofdvormen, in grijs. Render vanuit het
   standpunt van de beste referentiefoto en vergelijk.
5. **Voeg de gevel toe.** Ramen, deuren, daklijn, torens, banden van natuursteen,
   topgevels en ornamenten.
6. **Voeg materialen toe.** Baksteen, natuursteen, dak. Maak ze zelf of procedureel.
   Geef ze de sporen van veertig jaar gebruik: verwering, roet, regenstrepen.
7. **Zet het gebouw in zijn omgeving.** Het Stationsplein met bestrating, tramrails,
   bovenleiding en lantaarns, voor zover de foto's die tonen.
8. **Vergelijk na elke stap met de foto's.** Zoek zelf de verschillen en verbeter.
9. **Werk `gebouw.toml`, `LOGBOEK.md` en `voorbeeld/` bij** na elke ronde.

Stop niet zodra het er "ongeveer goed" uitziet. Blijf de renders naast de foto's
leggen en gebruik elk verschil om het model te verbeteren.

## Regels

- **Geen maat zonder bron.** Bij een afgeleide maat staat hoe je hem hebt afgeleid.
- **Bouw wat de bronnen tonen.** Een kant die op geen enkele foto staat, krijgt een
  sober volume in dezelfde stijl en betrouwbaarheid C.
- **Leg je kleurkeuzes vast.** De foto's zijn zwart-wit. Noteer de kleur en de reden
  (vergelijkbare gebouwen van Peters, bewaarde resten).
- **Maak je eigen materialen.** Archieffoto's zijn referentie, geen textuur.
- **De bron is tekst.** Alles wat het model bepaalt, staat in `gebouw.toml` of `bouw.py`.
  Wijzigingen in Blender zelf neem je altijd over in die bestanden.
- **Lever met de hand gemaakte onderdelen aan als GLB** in `onderdelen/`.

## Wat het belangrijkst is

- Architectuur die klopt met dit gebouw en deze stad, geen algemeen oud station.
- Baksteen en natuursteen in detail.
- Zacht Nederlands licht, liefst na regen, met een natte bestrating die spiegelt.
- Fotografisch realisme en een overtuigend gevoel van diepte.

## Wat je oplevert in `voorbeeld/`

1. `vergelijking_<documentnummer>.png`: de render vanuit het standpunt van een
   referentiefoto. Minstens twee verschillende standpunten.
2. `betrouwbaarheid.png`: dezelfde render, waarin elk bouwdeel een kleur heeft:
   groen voor A, geel voor B, rood voor C.
3. `eindrender.png`: het beste beeld, op ooghoogte vanaf het Stationsplein.
4. `station.glb`: het volledige model.
5. `station_web.glb` en `index.html`: het model om in de browser te bekijken.
   Zie hieronder.

Zet de referentiefoto zelf niet in `voorbeeld/`. Noem alleen het documentnummer.

## Het model voor de browser

Iedereen moet het station in 3D kunnen bekijken en ronddraaien, op een telefoon
of een oude laptop, zonder iets te installeren.

- Maak `station_web.glb`: een lichte versie van het model in glTF-formaat.
- Bak de materialen naar afbeeldingen. Procedurele materialen uit Blender komen
  niet mee in glTF. Bak ook het licht en de schaduw mee, zodat het model er in de
  browser goed uitziet zonder zware berekeningen.
- Houd het klein: hoogstens 200.000 driehoeken, afbeeldingen van hoogstens
  2048 x 2048, en een bestand van hoogstens 15 MB. Gebruik compressie.
- Maak `index.html`: één pagina die het model toont met een vrij te draaien camera.
  Gebruik een bestaande open viewer, bijvoorbeeld de webcomponent model-viewer
  of three.js. De pagina werkt als statisch bestand, zonder server-software.
- Zet een knop op de pagina die wisselt tussen het gewone beeld en de
  betrouwbaarheidskleuren (groen A, geel B, rood C).
- Test de pagina in een browser op deze machine en noteer in `LOGBOEK.md` hoe
  vloeiend het draait.

## Wanneer is het klaar

1. **Overlay.** De render ligt over de referentiefoto. Dakrand, torens en raamassen
   vallen samen. Noteer de grootste afwijking, geschat in meters.
2. **Eerlijke kaart.** `betrouwbaarheid.png` bestaat en klopt met `gebouw.toml`.
3. **Eindbeeld.** `eindrender.png` is een beeld dat je naast de archieffoto's kunt hangen.
4. **Browser.** `index.html` toont het model, en je kunt het vloeiend ronddraaien.

## Wat je per ronde opschrijft in `LOGBOEK.md`

- Wat je hebt gedaan en wat je daarna gaat doen.
- Welk deel van het gebouw betrouwbaarheid A, B en C heeft.
- De werktijd en de rekentijd.
