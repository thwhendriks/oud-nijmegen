# Instructies voor AI-agents

Dit bestand is voor Claude Code, Codex en andere agents die in deze repository werken.

## Het project

Een open project om de binnenstad van Nijmegen van vóór 1944 in 3D zichtbaar te maken.
Peiljaar: 1935-1939. De voertaal is Nederlands: schrijf documentatie, commits en
toelichting in het Nederlands.

## De huidige taak

Bouw het station van 1894. De volledige opdracht staat in:

    gebouwen/G0228_station/OPDRACHT.md

Lees die opdracht en voer hem uit. Werk in de map `gebouwen/G0228_station/`.
`PROMPT.md` in de hoofdmap is een opdracht voor een later stadium; die voer je nu niet uit.

## Controleer eerst

1. **Blender.** Draai `scripts/blender.sh --version`. Geeft dat een fout, vraag de
   gebruiker dan om Blender te installeren of het pad te geven.
2. **Referentiefoto's.** Kijk of `gebouwen/G0228_station/referenties/` foto's bevat.
   Is de map leeg of afwezig, vraag de gebruiker dan om de foto's.
3. **Branch.** Werk op de branch `gebouw/G0228-station`. Maak hem aan als hij niet bestaat.

## Zo werk je

- **Bouwen en renderen:** `scripts/blender.sh --background --python gebouwen/G0228_station/bouw.py`
- **Kijk naar je eigen renders.** Open na elke render het PNG-bestand en leg het naast
  de referentiefoto. Verbeter op basis van wat je ziet.
- **Commit na elke ronde.** Eén ronde is: bouwen, renderen, vergelijken, bijwerken.
  Schrijf in de commit wat er is veranderd aan het gebouw.
- **Push naar je eigen branch**, niet naar `main`. De gebruiker voegt samen.
- **Werk het logboek bij** in `gebouwen/G0228_station/LOGBOEK.md`, met je modelnaam.

## Vaste regels

- **De bron is tekst.** Een gebouw staat in `gebouw.toml` (maten, bronnen,
  betrouwbaarheid) en `bouw.py` (opbouw in Blender). Het model wordt daaruit gebouwd.
- **Geen maat zonder bron.** Elke maat in `gebouw.toml` heeft een bron, een methode
  en een betrouwbaarheid A, B of C.
- **Archieffoto's komen nooit in git.** De map `referenties/` staat in `.gitignore`.
  Zet ook geen archieffoto in `voorbeeld/` en gebruik er geen als textuur.
- **Blender-bestanden komen niet in git.** `*.blend` staat in `.gitignore`.
- **Houd `voorbeeld/` klein.** Renders als PNG, modellen als GLB, samen hoogstens 40 MB.
- **Blijf binnen de map van het gebouw.** Wijzig `inventaris/`, `data/` en de
  documenten in de hoofdmap alleen als de gebruiker daarom vraagt.

## Het format van een gebouw

Zie `gebouwen/README.md` en het voorbeeld in `gebouwen/_sjabloon/gebouw.toml`.
Blender leest TOML met `tomllib`; installeer daarvoor niets.

## Handige feiten

- De machine is een Mac mini M1 (2020). Render met Cycles op Metal.
- Archiefnummers zien eruit als `GN44447` of `F35227`. De links in `bronnen.md`
  wijzen naar het Regionaal Archief Nijmegen.
- Betrouwbaarheid: A = meerdere foto's of tekeningen, B = deels afgeleid,
  C = afgeleid uit kaart, stijl en buurdelen.
- De inventaris controleer je met `python3 scripts/controleer_inventaris.py inventaris`.
