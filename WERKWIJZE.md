# Werkwijze: van bron tot model

Hoe een gebouw in dit project wordt opgebouwd: in welke volgorde, door wie en binnen welke kaders.
Dit geldt voor elk gebouw. Het station (G0228) is het eerste voorbeeld: zie
`gebouwen/G0228_station/boom/` (de boom met dossiers) en `gebouwen/G0228_station/VOLGORDE.md`.

## Waarom

Een nauwkeurig model ontstaat niet door één agent het hele gebouw te laten verbeteren. Dan wordt het
werk breed en ondiep, en schuift het naar wat op foto's het eerst opvalt. Het werkt beter met kleine,
afgebakende taken in een vaste volgorde: elke bouwer gaat diep op één onderdeel, en een orchestrator
knoopt het samen.

Bepalen wát er moet gebeuren is het moeilijkste deel. Dat vraagt kijken en interpreteren: wat zie je,
wat is belangrijk, wat valt op vanaf het plein. Dat doen mensen, ondersteund door AI. Daaruit komt een
boom van taken waar bijdragers met hun eigen AI-modellen aan kunnen werken.

## Vaste regels

1. **De tekening is de basis.** Maten, vorm, gevelindeling en constructie komen uit de bouwtekeningen
   en situatiekaarten. Een maatcijfer op de tekening gaat voor op afmeten met de schaal.
2. **De foto controleert en stuurt bij.** Een foto gaat alleen voor waar het gebouw aantoonbaar later
   is veranderd, gezien het peiljaar 1935-1939. Leg elke bijsturing vast in het logboek: welke foto,
   wat er anders is en waarom.
3. **Eén taak, één onderdeel, eigen bestanden.** Een bouwer werkt alleen in de bestanden die op zijn
   taakkaart staan.
4. **Interpretatie is zichtbaar.** Wat niet uit een bron komt, krijgt betrouwbaarheid C en staat op de
   taakkaart en in het logboek.
5. **Elke taak eindigt met een toets.** Het model naast de tekening op dezelfde schaal
   (`scripts/aanzichten.py`), en een render naast de foto vanaf hetzelfde standpunt. Die
   vergelijkingen staan als beelden in de pull request (`scripts/review_beelden.py`), zodat de
   beoordelaar zonder de code te lezen ziet of het klopt.
6. **Archiefmateriaal komt nooit in de code.** Verwijs met het archiefnummer en de uitsnede. Alleen de
   branch `review-beelden` mag vergelijkingen met een tekening of foto bevatten, met de bron erbij;
   die branch wordt nooit samengevoegd en kan in één keer leeg als een rechthebbende bezwaar maakt.
7. **Het volledige model is rijk, de webversie is licht.** Van een rijk model is altijd een lichtere
   webversie te maken; detail dat nooit is gebouwd, komt er niet vanzelf bij. Daarom:
   - Het volledige model (detailniveau 2, voor de renders) heeft geen maximum aan driehoeken. De bronnen
     bepalen het detail. Verzin geen detail dat niet uit een bron komt (regel 4).
   - Alleen de webversie heeft grenzen. Een maximum op een taakkaart gaat over de webversie.
   - Vereenvoudigen gebeurt bij de uitvoer voor het web, of in een aparte lichte uitvoering van het
     onderdeel. Dat laatste is nodig bij dunne delen, zoals hekken: die gaan bij automatisch
     vereenvoudigen als eerste stuk.
   - Bouw herhaalde onderdelen als instantie, zodat hun vorm maar één keer in het geheugen staat.
   - Past het model niet meer in het geheugen van de machine, of duurt het bouwen te lang, meld dat dan
     in de pull request in plaats van detail weg te laten.

## Rollen

| Rol | Wie | Doet | Levert |
|---|---|---|---|
| Bronnenonderzoeker | agent | zoekt tekeningen, kaarten en foto's, meet de schaal van elk blad | bronmap met leeswijzer en `tekeningen.json` |
| Waarnemer | mens, met AI | kijkt naar foto's, tekeningen en het model, schrijft op wat opvalt en wat ertoe doet | waarnemingen in het dossier van het onderdeel |
| Planner | mens en een sterk model | maakt van bladen en waarnemingen een boom van taken, met volgorde en kaders | de boom met dossiers, en de issues |
| Bouwer | bijdrager met eigen AI | werkt één taakkaart diep uit | code, logboek, toetsbeelden |
| Orchestrator | agent, met mens | houdt de boom bij, geeft taken vrij, voegt samen, toetst opnieuw | bijgewerkte boom, samengevoegd model |
| Beoordelaar | mens | beslist bij tegenstrijdige bronnen en keurt af of goed | beslissingen in `BESLISSINGEN.md` |

Eén persoon kan meer rollen hebben. Een bouwer is nooit tegelijk de beoordelaar van zijn eigen werk.

## Fasen

| Fase | Wat | Wie | Klaar als |
|---|---|---|---|
| 1. Bronnen | bronmap, leeswijzer, schaal, pixels per meter en scheefstand per blad | bronnenonderzoeker | elk blad heeft een gemeten schaal |
| 2. Hoofdvorm | omtrek, massa, dakvormen, hoogten | één bouwer | plattegrond- en gevelaanzicht liggen binnen 0,3 m op de tekening |
| 3. Onderdelen uit de tekeningen | gevels, torens, vensters, kap, interieur, perron, bijgebouwen, omgeving | bouwers, parallel | per onderdeel de toets tegen het blad |
| 4. Waarnemen | wat op foto's en tekeningen opvalt | waarnemers | per onderdeel waarnemingen met bron, plek, wat en waarom |
| 5. Details uit foto's | ornament, inrichting, gebruikssporen, bovenop fase 3 | bouwers, parallel | render naast de foto vanaf hetzelfde standpunt |
| 6. Materiaal en kleur | bestektekst, gebouwen van dezelfde architect, kleurfoto's | onderzoeker en bouwer | per materiaal een bron en een betrouwbaarheid |
| 7. Uitvoer | renders, webmodel, kijker | bouwer | zoals in de opdracht van het gebouw |

Fase 2 doet één bouwer achter elkaar: alles grijpt daar in elkaar. Fase 4 kan al tijdens fase 2 en 3
lopen. Fase 5 begint per onderdeel pas als fase 3 van dat onderdeel klaar is.

## De boom

De boom volgt het gebouw, niet het werk. Je moet elk onderdeel op de plattegrond of de gevel kunnen
aanwijzen.

- **Niveaus:** gebouw › hoofddeel (buitenkant, binnen, perron, bijgebouwen, omgeving) › bouwdeel of
  ruimte › object › onderdeel. Bijvoorbeeld: *G0228 Station › Binnen › Vestibule › Plaatskaartenbureau › Kuif
  van houtsnijwerk*.
- **Namen** komen van de tekening (Vestibule, Plaatskaartenbureau), met de gewone naam erbij (de hal, het
  ticketloket).
- **Terugkerende elementen** (vensters, dakkapellen, nokkam, topgevels) staan op één plek in de boom en
  worden van daaruit hergebruikt. Bouwdelen verwijzen ernaar.
- **Een ruimte zonder bronnen** staat er ook in, met "bronnen nodig". Zo is zichtbaar waar zoeken en
  waarnemen nodig zijn.
- **In de repo** is de boom een mappenstructuur: `gebouwen/<map>/boom/`. Elk onderdeel heeft een
  dossier: een map met een `README.md`, of voor het laatste niveau één bestand. `boom/README.md` is de
  inhoudsopgave. Op GitHub klik je zo door het gebouw.
- **Op GitHub** is elk onderdeel een issue, onder zijn ouder (sub-issues). Een object, zoals het
  Plaatskaartenbureau, is een issue; zijn onderdelen, zoals het legblad, zijn sub-issues. De onderste issues zijn
  taakkaarten.
- **Kennis in het dossier, werk in het issue.** Het dossier bewaart wat we weten en groeit mee; het issue
  zegt wat er moet gebeuren en wordt gesloten als het klaar is. Een bouwer werkt het dossier bij met wat
  hij heeft gevonden of aangenomen.
- **Een dossier maak je pas als het onderdeel aan de beurt is.** Tot dan staat het als korte regel in de
  inhoudsopgave.

### Een dossier

Elk dossier heeft dezelfde koppen, zodat een agent weet waar hij moet kijken:

1. **Wat het is**: in een paar zinnen, met de naam van de tekening en de gewone naam.
2. **Tekeningen**: blad, schaal, wat erop staat, uitsnede (x en y op volle resolutie).
3. **Foto's**: welke, uit welk jaar, wat je ziet, waarvoor je ze gebruikt.
4. **Wat we weten**: maten en materialen, met bron en betrouwbaarheid A, B of C.
5. **Waarnemingen**: wat mensen op foto's en tekeningen zien (zie "Waarnemingen").
6. **Het model nu**: welke code en instellingen, wat al klopt, wat ontbreekt.
7. **Interpretatie**: wat niet uit een bron komt.
8. **Onderdelen**: bij een object, de tabel met de onderdelen, hun dossiers en status.
9. **Open vragen**.

## Volgorde

Fase, status, impact en "na" (wat eerst klaar moet zijn) zijn eigenschappen van een taak, geen plek in de
boom. Ze staan op het projectbord van het gebouw (GitHub Projects), met een weergave per fase en per
status. Zolang dat bord er niet is, staat de volgorde in `gebouwen/<map>/VOLGORDE.md`.

- Een bouwer meldt in het issue dat hij de taak oppakt, en werkt op een eigen branch.
- **Status op het bord.** Een bouwer houdt de status van zijn issue bij met `scripts/issue_status.py`:

  | Status | Betekenis | Wie zet hem |
  |---|---|---|
  | Todo | nog niet begonnen, of teruggegeven | het bord (nieuw issue), of de bouwer die stopt |
  | In Progress | iemand werkt eraan | de bouwer, bij het oppakken |
  | Review nodig | het werk is af, de pull request (met `Closes #<nummer>`) staat open | de bouwer, bij het opleveren |
  | Done | goedgekeurd en samengevoegd | de beoordelaar, of GitHub bij het sluiten van het issue |

  Zo ziet de beoordelaar in één weergave wat er op hem wacht.
- **Reviewopmerkingen gaan naar de agent die het werk deed**, met zijn context. Een Claude-agent in de
  Claude-app koppelt zijn pull request aan zijn sessie en zet Auto-fix aan; de app maakt hem wakker bij
  elke opmerking. Voor andere agents volgt een regeling. Zie `AGENTS.md`, "Reviewopmerkingen".
- Gaat een taak bij nader inzien over meer dan één onderdeel, splits hem dan in de boom voordat je begint.

## Waarnemingen

- Iedereen kan een waarneming melden met het issue-sjabloon "Ik zie iets op een foto of tekening".
  Technische kennis is niet nodig: wat je ziet, waar, en waarom het ertoe doet.
- De orchestrator zet waarnemingen in het dossier van het onderdeel waar ze bij horen (kop
  "Waarnemingen"), met een nummer, de bron en de plek. Heeft het onderdeel nog geen dossier, dan in dat
  van de ruimte erboven. Een bouwer leest zo vanzelf alle waarnemingen bij zijn onderdeel.
- Een waarneming is geen opdracht. Of en hoe iets wordt gebouwd, staat op de taakkaart.

## Meten

- Neem de schaal per blad uit `tekeningen.json`, maar controleer hem met de meegefotografeerde maatlat:
  bladen verschillen. Bij het station heeft HUA 959-3207 80,8 pixels per meter in plaats van 59.
- Let op scheef gescande bladen. HUA 959-3201 is 0,93 graden gedraaid; zonder correctie scheelt dat
  aan de randen meters.
- Snijd uit met `ffmpeg -i blad.jpg -vf crop=BREEDTE:HOOGTE:X:Y uitsnede.jpg`. Gebruik niet
  `sips --cropOffset`: bij offset 0 0 snijdt het stilzwijgend uit het midden.
- Noteer een uitsnede als archiefnummer plus x en y van de linkerbovenhoek op volle resolutie.
- Maak aanzichten van het model op schaal met `scripts/aanzichten.py` en `aanzichten.toml` in de
  gebouwmap. Leg ze naast de uitsnede van het blad.

## Peiljaar

De tekeningen tonen het ontwerp, de foto's een bepaald jaar. Controleer bij elk detail uit een foto of
het in 1935-1939 nog bestond: zoek een foto van zo dicht mogelijk bij het peiljaar. Een affiche van 1895
hoort niet in een model van 1937.

## De orchestrator

- houdt de boom, de dossiers en de issues bij;
- geeft een taak pas vrij als de taken waarvan hij afhangt klaar zijn;
- zorgt dat twee bouwers nooit dezelfde bestanden hebben;
- voegt samen, bouwt het geheel opnieuw en toetst het tegen de tekeningen;
- legt tegenstrijdige bronnen voor aan de beoordelaar, en zet de beslissing in `BESLISSINGEN.md`.
