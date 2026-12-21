# Instructies voor AI-agents

Dit bestand is voor Claude Code, Codex en andere agents die in deze repository werken.

## Het project

Een open project om de binnenstad van Nijmegen van vóór 1944 in 3D zichtbaar te maken.
Peiljaar: 1935-1939. De voertaal is Nederlands: schrijf documentatie, commits en
toelichting in het Nederlands.

## Taken

Taken staan als issues op GitHub, niet in dit bestand. De gebruiker noemt een
issue-nummer, of vraagt je een open issue te kiezen.

- Een issue lezen: `gh issue view <nummer>`
- Open issues bekijken: `gh issue list`
- Werkt `gh` niet, vraag de gebruiker dan om de tekst van het issue.

Een issue voor een gebouw verwijst naar de map van dat gebouw. De volledige opdracht
staat daar in `OPDRACHT.md`. Lees die en voer hem uit.

Een **taak** (titel begint met de gebouwcode, bijvoorbeeld `G0228 · B1.7.6`) is één
afgebakend onderdeel uit de boom van een gebouw. Alles wat je nodig hebt staat in het
issue zelf; het dossier waar het naar verwijst geeft meer achtergrond. Werk alleen in de
bestanden die het issue noemt. Is een taak "geblokkeerd door" een ander issue, begin dan
pas als dat gesloten is.

Kies je zelf een taak, neem dan een met de status **Todo** op het projectbord van het gebouw.
**In Progress** betekent dat iemand eraan werkt; **Review nodig** dat het werk wacht op de
gebruiker.

## Werkwijze

Werk volgens `WERKWIJZE.md`. Kort:
- **De tekening is de basis.** Maten, vorm, gevelindeling en constructie komen uit de
  bouwtekeningen. Een foto controleert en stuurt alleen bij waar het gebouw aantoonbaar
  later veranderde; leg dat vast in het logboek.
- **Lees vóór je begint** het dossier van je onderdeel in `gebouwen/<map>/boom/`, met de
  waarnemingen.
- **Toets je werk** met `scripts/aanzichten.py` tegen de tekening, en met een render tegen
  de foto.

`PROMPT.md` in de hoofdmap is een opdracht voor een later stadium. Voer die alleen uit
als een issue daarom vraagt.

## Controleer eerst

1. **Blender.** Draai `scripts/blender.sh --version`. Geeft dat een fout, vraag de
   gebruiker dan om Blender te installeren of het pad te geven.
2. **Tekeningen en foto's.** Kijk of de map `referenties/` van het gebouw tekeningen en
   foto's bevat, met een leeswijzer. Is de map leeg of afwezig: het issue of het dossier
   noemt per tekening en foto de link naar het archief, waar je ze kunt downloaden.
3. **Branch.** Werk op de branch die in het issue staat. Maak hem aan als hij niet bestaat.

## Zo werk je

- **Bouwen en renderen:** `scripts/blender.sh --background --python gebouwen/<map>/bouw.py`
- **Toets eerst tegen de tekening, dan tegen de foto.** Maak na elke ronde aanzichten op
  schaal met `scripts/aanzichten.py` en leg ze naast de uitsnede van het blad. Leg daarna
  je render naast de referentiefoto vanaf hetzelfde standpunt. Verbeter op basis van wat
  je ziet.
- **Commit na elke ronde.** Eén ronde is: bouwen, renderen, vergelijken, bijwerken.
  Schrijf in de commit wat er is veranderd aan het gebouw, en noem het issue-nummer.
- **Push naar je eigen branch**, niet naar `main`. De gebruiker voegt samen.
- **Open een pull request zodra het werk af is**: `gh pr create --base main`, met `Closes #<nummer>`
  in de beschrijving, wat er veranderde, en wat de gebruiker moet bekijken (de toetsbeelden en de
  aannames). Een gepushte branch zonder pull request ziet de gebruiker niet. Sluit het issue niet zelf:
  het sluit vanzelf als de gebruiker de pull request samenvoegt.
- **Werk het logboek bij** in `LOGBOEK.md` van het gebouw, met je modelnaam.
- **Meld voortgang in het issue** als je een ronde afrondt: `gh issue comment <nummer>`.
  Vink een punt onder "Klaar als" pas af als de gebruiker het heeft gezien.
- **Houd de status op het projectbord bij**, zodat de gebruiker ziet wat er gereviewd moet worden:

  | Wanneer | Status | Opdracht |
  |---|---|---|
  | je begint aan het issue | In Progress | `python3 scripts/issue_status.py <nummer> bezig` |
  | het werk is af en je pull request staat open (zie hierboven) | Review nodig | `python3 scripts/issue_status.py <nummer> review` |
  | je stopt voordat het af is | Todo | `python3 scripts/issue_status.py <nummer> todo`, en schrijf in het issue waar je bent |

  Zet nooit zelf **Done**: dat doet de gebruiker, of GitHub als het issue wordt gesloten.
  Noem in je laatste opmerking in het issue de pull request en wat de gebruiker moet bekijken.
  Lukt het script niet (je hebt geen toegang tot het bord), zet de status dan als opmerking in
  het issue, bijvoorbeeld `Status: Review nodig`.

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
- **Zet geen taken in dit bestand.** Een nieuwe taak is een nieuw issue.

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
