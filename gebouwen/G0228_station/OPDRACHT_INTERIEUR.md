# Opdracht: bouw het interieur van het station van 1894

Bouw de binnenkant van het stationsgebouw van Nijmegen (C.H. Peters, 1892-1894):
de hal, de loketten en de wachtkamer. Werk zelfstandig, in meerdere rondes.

De buitenkant bestaat al. Die is gebouwd op de branch `gebouw/G0228-station` en
wordt daar verder uitgewerkt. Jouw werk moet daarop aansluiten: het interieur past
in de schil, en beide worden door hetzelfde script gebouwd.

## Wat er al ligt

- `gebouw.toml`: de maten van de schil per bouwdeel (breedte, diepte, vloer, goot,
  nok, de plaats en maat van elk raam en elke deur), met bron en betrouwbaarheid.
- `bouw.py` en `bouwlib/`: het script dat de buitenkant bouwt en rendert.
  `bouwlib/station.py` bouwt het gebouw, `bouwlib/geo.py` bevat de bouwstenen,
  `bouwlib/materialen.py` de materialen, `bouwlib/render.py` camera en render.
- `bronnen.md`: de gekozen referentiefoto's, met per foto wat erop staat.
- `LOGBOEK.md`: wat er aan de buitenkant is gedaan en wat nog onzeker is.
- `referenties/`: de foto's zelf. Voor het interieur zijn dat F65730, F65733,
  F33161, F33162, F65731 en ZN36252. Zes foto's uit 1892-1895.

Lees dit alles voordat je begint. Lees ook de code in `bouwlib/`, zodat je weet
hoe de muren en de openingen zijn opgebouwd.

## Aansluiten op de buitenkant

Dit is het belangrijkste deel van de opdracht.

1. **De schil is leidend.** Lees de maten van de bouwdelen uit `gebouw.toml`.
   Neem geen getal over in je eigen code of gegevens: reken ermee. Verandert een
   maat van de schil, dan moet het interieur bij de volgende bouw meeschuiven.
2. **Wijzig de buitenkant niet.** Je verandert niets aan de bouwdelen in
   `gebouw.toml`, en niets aan `bouwlib/station.py`, `geo.py`, `materialen.py`,
   `omgeving.py`, `render.py` en `uitvoer.py`. Je mag ze wel importeren en gebruiken.
3. **Je eigen werk staat in eigen bestanden:**
   - `bouwlib/interieur.py`: de opbouw van het interieur. Meer modules mag,
     met een naam die begint met `interieur`.
   - `interieur.toml`: de ruimtes, de maten, de bronnen en de betrouwbaarheid.
   - `LOGBOEK_INTERIEUR.md`: je logboek per ronde, met je modelnaam.
   - `voorbeeld/interieur_*`: je renders en modellen.
4. **In `bouw.py` komt één aanroep bij.** Voeg een optie `--interieur` toe die
   `bouwlib/interieur.py` aanroept. Zonder die optie bouwt het script precies wat
   het nu bouwt. Houd de wijziging in `bouw.py` zo klein mogelijk.
5. **Heb je iets nodig van de buitenkant?** Bijvoorbeeld glas waar je doorheen
   kunt kijken, een deur die open staat of een muur met dikte. Bouw dat niet zelf
   in de code van de buitenkant. Beschrijf in het issue wat je nodig hebt en
   waarom, en werk intussen verder met wat er is.
6. **Haal de buitenkant regelmatig binnen.** Begin elke ronde met
   `git fetch origin` en `git merge origin/gebouw/G0228-station`. Bouw daarna
   opnieuw en kijk of het interieur nog past.

## Wat je bouwt

1. **De hal** in de middenbouw: vloer, wanden, het gewelf of plafond, de entree.
2. **De loketten** (plaatsbewijzen) in de hal.
3. **De wachtkamer.**
4. Wat de foto's verder tonen: lambrisering, tegelvloer, banken, lampen, deuren.

Een ruimte die op geen enkele foto staat, bouw je niet in detail. Geef hem
hoogstens vloer, wanden en plafond, met betrouwbaarheid C.

## Werkwijze

1. **Bekijk de interieurfoto's.** Schrijf per foto in `interieur.toml` of in je
   logboek: welke ruimte, welke kant je op kijkt, wat de schaal aangeeft.
2. **Bepaal waar elke ruimte in het gebouw ligt.** Gebruik de ramen en deuren:
   een raam op een interieurfoto is hetzelfde raam als in de gevel. Leg per
   ruimte vast op welke openingen van welk bouwdeel hij aansluit.
3. **Bouw eerst de ruimtes als lege dozen** binnen de schil. Controleer dat ze
   erin passen, en dat vloeren en raamopeningen op de goede hoogte liggen.
4. **Voeg de inrichting toe**, daarna de materialen en het licht.
5. **Vergelijk na elke stap met de foto's** vanuit hetzelfde standpunt.
6. **Commit na elke ronde**, push naar je eigen branch en meld de voortgang
   in het issue.

## Regels

- **Geen maat zonder bron.** Bij een afgeleide maat staat hoe je hem hebt afgeleid.
- **Wees eerlijk over de bronnen.** Er is geen plattegrond en er zijn zes foto's.
  Het meeste wordt betrouwbaarheid C. Dat is geen probleem, zolang het er staat.
- **De foto's zijn van 1892-1895, het peiljaar is 1935-1939.** Zie de open vraag
  in `gebouw.toml` over verbouwingen. Bouw wat de foto's tonen en noteer per
  ruimte dat de bron van vóór 1930 is.
- **Leg je kleurkeuzes vast.** De foto's zijn zwart-wit of chamois.
- **Maak je eigen materialen.** Archieffoto's zijn referentie, geen textuur.
- **Archieffoto's komen nooit in git** en niet in `voorbeeld/`.
- **Houd `voorbeeld/` klein.** Er staat al 26 MB; de grens is 40 MB voor alles
  samen. Jouw bestanden blijven samen onder 10 MB.
- Verder gelden `AGENTS.md` en de regels in `OPDRACHT.md`.

## De machine

Mac mini M1 (2020), 16 GB. Blender via `scripts/blender.sh`, Cycles op Metal.
Werkrender 960 x 540 met 32 samples, eindrender 1920 x 1080 met 128 samples,
beide met ruisonderdrukking. Binnenruimtes hebben vaak meer samples nodig; pas
dat aan en schrijf op waarom. Op deze machine kan tegelijk een andere agent
renderen: noteer rendertijden, maar trek er geen conclusies uit.

## Wat je oplevert in `voorbeeld/`

1. `interieur_vergelijking_<documentnummer>.png`: de render vanuit het standpunt
   van een interieurfoto. Minstens twee verschillende foto's.
2. `interieur_doorsnede.png`: een doorsnede door hal en gevel, waarop te zien is
   dat vloeren, wanden en ramen van binnen en buiten op elkaar passen.
3. `interieur_ingang.png`: een blik van buiten door de ingang of een raam naar
   binnen, gebouwd met `--interieur`, met de buitenkant erbij.
4. `interieur_betrouwbaarheid.png`: een render waarin elke ruimte of elk
   onderdeel groen (A), geel (B) of rood (C) is.
5. `interieur_eindrender.png`: het beste beeld van de hal.
6. `interieur.glb`: het interieur als model.

## Wanneer is het klaar

1. **Het past.** `scripts/blender.sh --background --python gebouwen/G0228_station/bouw.py -- --interieur`
   bouwt buitenkant en interieur samen, zonder fouten. Geen vloer, wand of
   plafond van het interieur steekt door de schil.
2. **Het schuift mee.** Verander op proef één maat van de middenbouw in
   `gebouw.toml` (bijvoorbeeld de diepte), bouw opnieuw en laat zien dat het
   interieur is meegegaan. Zet de maat daarna terug. Noteer de uitkomst.
3. **Het lijkt.** De render vanuit het standpunt van een interieurfoto komt
   overeen in de hoofdvormen: de plaats van ramen, deuren, loketten en gewelf.
4. **Het is eerlijk.** `interieur_betrouwbaarheid.png` klopt met `interieur.toml`.
5. **De buitenkant is ongewijzigd.** Zonder `--interieur` geeft het script
   dezelfde bouw als op `gebouw/G0228-station`.

## Wat je per ronde opschrijft in `LOGBOEK_INTERIEUR.md`

- Wat je hebt gedaan en wat je daarna gaat doen.
- Welke ruimte op welke openingen van de schil aansluit.
- Wat je van de buitenkant nodig had en hoe je dat hebt opgelost of gevraagd.
- De werktijd en de rekentijd.
