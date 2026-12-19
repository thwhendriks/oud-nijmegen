# Opdracht: bouw het station van 1894 in Blender

Deze opdracht is voor een AI-agent (Claude Code, Codex) of voor een mens.
Hij hoort bij de eerste test van het project.

## De vraag die deze test moet beantwoorden

Kan een AI-model van nu, op een gewone computer, een **betrouwbare en realistische**
3D-weergave maken van een gebouw dat niet meer bestaat?

Een eerlijk "nee" of "deels" is ook een goed antwoord. Schrijf dan op waar het misging.

## Het gebouw

Het stationsgebouw van Nijmegen, ontworpen door C.H. Peters, gebouwd 1892-1894 in
neorenaissancestijl. Verwoest in 1944. Peiljaar voor het model: 1935-1939.
Alles wat bekend is, staat in `gebouw.toml`. Dat is nog weinig: er staan geen maten in.

## De machine

Mac mini M1 (2020). Geen losse grafische kaart, geen rekencluster. Dat is een deel
van de test: het moet hierop kunnen.

- Draai Blender zonder scherm: `blender --background --python bouw.py`
- Render met Cycles op de grafische chip (Metal). Lukt dat niet, gebruik de processor.
- Werkrender: 960 x 540, 32 samples, met ruisonderdrukking.
- Eindrender: 1920 x 1080, 128 samples, met ruisonderdrukking.
- Controleer het geheugen van de machine voordat je begint, en houd de scène daarbinnen.
- Noteer de bouwtijd en de rendertijd in `LOGBOEK.md`.

Deze instellingen zijn een startpunt en niet getest. Pas ze aan en schrijf op waarom.

## Wat je vooraf krijgt

- `gebouw.toml`: de gegevens en vijf open vragen.
- `bronnen.md`: kandidaat-foto's uit het archief. De gekozen foto's hebben een x.
- `referenties/`: de gekozen foto's als bestand, met het documentnummer als naam.
  Deze map staat alleen op deze computer. Zet de foto's nooit in git.

Is `referenties/` leeg? Stop dan en vraag om de foto's. Bouw niet uit je geheugen.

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
5. **Voeg de gevel toe.** Ramen, deuren, daklijn, torens, banden van natuursteen.
6. **Voeg materialen toe.** Baksteen, natuursteen, dak. Maak ze zelf of procedureel.
7. **Vergelijk na elke stap met de foto's.** Zoek zelf de verschillen en verbeter.
8. **Werk `gebouw.toml`, `LOGBOEK.md` en `voorbeeld/` bij** na elke ronde.

Stop niet zodra het er "ongeveer goed" uitziet. Stop wel als je drie rondes achter
elkaar niet dichter bij de foto's komt. Schrijf dan op wat de grens is.

## Regels

- **Geen maat zonder bron.** Een schatting mag, als erbij staat dat het een schatting is.
- **Verzin geen kant die je niet kent.** Is de achterzijde op geen enkele foto te zien,
  bouw dan een sober volume en geef het betrouwbaarheid C. Voeg geen ornament toe.
- **Kleur is interpretatie.** De foto's zijn zwart-wit. Leg je kleurkeuzes vast, met
  de reden (vergelijkbare gebouwen van Peters, bewaarde resten).
- **Geen archieffoto's als textuur.**
- **De bron is tekst.** Alles wat het model bepaalt, staat in `gebouw.toml` of `bouw.py`.
  Wijzig het model nooit alleen in Blender.
- **Lever met de hand gemaakte onderdelen aan als GLB** in `onderdelen/`.

## Wat je oplevert in `voorbeeld/`

1. `vergelijking_<documentnummer>.png`: de render vanuit het standpunt van een
   referentiefoto. Minstens twee verschillende standpunten.
2. `betrouwbaarheid.png`: dezelfde render, waarin elk bouwdeel een kleur heeft:
   groen voor A, geel voor B, rood voor C.
3. `eindrender.png`: het beste beeld, op ooghoogte vanaf het Stationsplein.
4. `station.glb`: het model.

Zet de referentiefoto zelf niet in `voorbeeld/`. Noem alleen het documentnummer.

## Wanneer is de test geslaagd

1. **Overlay.** Leg de render over de referentiefoto. Dakrand, torens en raamassen
   vallen samen. Noteer de grootste afwijking, geschat in meters.
2. **Blinde herkenning.** Iemand die het oude station van foto's kent, herkent het
   zonder uitleg. Dit doet een mens, niet de agent.
3. **Eerlijke kaart.** `betrouwbaarheid.png` bestaat en klopt met `gebouw.toml`.

## Wat je aan het eind opschrijft in `LOGBOEK.md`

- Het antwoord op de testvraag: ja, deels of nee, met de reden.
- Welke delen goed gingen en welke niet.
- Hoeveel van het gebouw betrouwbaarheid A, B en C heeft.
- De totale werktijd en rekentijd.
- Wat een volgende bouwer anders moet doen.
