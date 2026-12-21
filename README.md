# Oud Nijmegen (werknaam)

Een open project om de binnenstad van Nijmegen van vóór 1944 in 3D zichtbaar te maken.
Peiljaar: 1935-1939.

*English: an open project to reconstruct the pre-1944 city centre of Nijmegen in 3D.
Reference period 1935-1939. The first building, the railway station of 1894, can be viewed
in the browser. Documentation is in Dutch.*

## Bekijk het station

- **Demo:** [thwhendriks.github.io/oud-nijmegen](https://thwhendriks.github.io/oud-nijmegen/).
  Het station van buiten en de hal van binnen, met beelden. Gemaakt voor de telefoon.
- **Proef:** [een tweede kijker in three.js](https://thwhendriks.github.io/oud-nijmegen/three/), met
  ingebakken licht.

De demo wordt met de hand bijgewerkt (`gebouwen/G0228_station/hulp/publiceer.sh`) en kan achterlopen
op `main`.

## Stand van zaken (21 december 2026)

**Het eerste gebouw staat: het station van 1894 (G0228)**, ontworpen door C.H. Peters, in
`gebouwen/G0228_station/`. Het is een proef voor de werkwijze van het hele project.

- **Wat er in het model zit:** het hoofdgebouw met middenbouw, ingangspartij, torens, luifel,
  vleugels en hoekgebouwen; de perronkap; de bijgebouwen (douane, bestelgoederen, ketelhuis); de hal
  van binnen met het plaatskaartenbureau; en het Stationsplein met trottoirs, rijbanen en tramsporen.
- **De basis zijn de bestektekeningen van 1892** (bestek 1034, Het Utrechts Archief). Foto's
  controleren en sturen bij. Het eerste model was uit foto's afgeleid en bleek 13 procent te klein.
  Daarom is het op 20 december opnieuw opgezet volgens de tekeningen.
- **Het werk is opgedeeld in een boom.** Elk onderdeel van het station heeft een dossier
  (`gebouwen/G0228_station/boom/`) en een eigen issue: 85 issues, waarvan er 3 zijn afgerond (de
  topgevels, de torenspitsen en het Stationsplein).
- **AI-agents bouwen, een mens beoordeelt.** Claude en Codex werken elk aan één taak op een eigen
  branch, en leveren een pull request met vergelijkingsbeelden. De beoordelaar voegt samen.
- **Uitvoer:** renders, een GLB-model, een lichter webmodel met ingebakken licht en een fotoreeks.

Voor de rest van de stad is er nog alleen de voorbereiding:

- een onderbouwde keuze voor het peiljaar
- een inventaris van 7 gebieden, 107 straten en 228 gebouwen (227 kandidaten uit fototitels,
  plus het station)
- lijsten met ruim 9.000 archiefrecords als referentie

Lees ook [BEPERKINGEN.md](BEPERKINGEN.md). Daar staat wat ontbreekt en wat onzeker is.

## Waarom

Het bombardement van 22 februari 1944, de gevechten van september 1944 en de sloop
daarna hebben de oude binnenstad grotendeels doen verdwijnen. Dit project wil die stad
weer laten zien: voor Nijmegenaren, voor onderwijs, en als inspiratie voor nieuwe
architectuur in de stad.

## Regels van het project

1. **Deze repository is de bron van waarheid.** Wat hier niet staat, is niet besloten.
2. **Eén peiljaar.** Alles toont de stad van 1935-1939. Andere periodes zijn aparte lagen.
3. **Elke bewering heeft een bron.** Geen bron? Dan staat erbij dat het een aanname is.
4. **De tekening is de basis.** Maten, vorm en constructie komen uit de bouwtekeningen. Een foto
   controleert en stuurt bij, en gaat alleen voor waar het gebouw aantoonbaar later is veranderd.
5. **Een gok heet een gok.** Elk gebouw, en elk onderdeel daarvan, krijgt een betrouwbaarheid A, B of C.
6. **Geen archiefbeelden in de code.** Verwijs met het archiefnummer. Alleen de branch
   `review-beelden` bevat vergelijkingen met een tekening of foto, voor de beoordeling van een pull
   request (zie [BESLISSINGEN.md](BESLISSINGEN.md), B4).
7. **Ontbrekingen staan open en bloot** in BEPERKINGEN.md. Los je er één op, werk het dan bij.

## Hoe een gebouw ontstaat

[WERKWIJZE.md](WERKWIJZE.md) beschrijft het voor elk gebouw. In het kort:

1. **Bronnen:** tekeningen, kaarten en foto's zoeken, en per blad de schaal meten.
2. **Boom:** het gebouw opdelen zoals op de plattegrond, met per onderdeel een dossier (wat we weten)
   en een issue (wat er moet gebeuren).
3. **Bouwen:** één taak per keer, diep uitgewerkt, in een vaste volgorde. Elk gebouw is tekst
   (`gebouw.toml` en Python); Blender bouwt er het model uit.
4. **Toetsen:** het model op schaal naast de tekening (`scripts/aanzichten.py`), en een render naast
   de foto vanaf hetzelfde standpunt.
5. **Beoordelen:** de beelden staan in de pull request, zodat je zonder de code te lezen ziet of het
   klopt, ook op een telefoon.

## Indeling

| Pad | Inhoud |
|---|---|
| `BEPERKINGEN.md` | Wat ontbreekt, wat onzeker is, wat niet gecontroleerd is |
| `BESLISSINGEN.md` | Genomen en open besluiten, met onderbouwing |
| `BRONNEN.md` | Alle bekende bronnen, met licentie en of ze al gebruikt zijn |
| `WERKWIJZE.md` | Hoe een gebouw wordt opgebouwd: volgorde, rollen, de boom met dossiers, taken en waarnemingen |
| `CONTRIBUTING.md` | Hoe je meewerkt, ook zonder technische kennis |
| `AGENTS.md`, `CLAUDE.md` | Instructies voor AI-agents (Claude Code, Codex): bouwen, toetsen, pull request, review |
| `PROMPT.md` | Een opdracht voor een later stadium; alleen uitvoeren als een issue erom vraagt |
| `GITHUB-INSTELLEN.md` | Eenmalige instellingen op GitHub, voor de beheerder |
| `CODE_OF_CONDUCT.md` | Omgangsregels |
| `LICENSE.md` | Licenties |
| `gebouwen/` | Eén map per gebouw, en `_sjabloon/` voor een nieuw gebouw |
| `gebouwen/G0228_station/` | Het station: `gebouw.toml`, `bouw.py` en `bouwlib/`, de boom met dossiers, logboeken en `voorbeeld/` (renders, modellen, demopagina) |
| `inventaris/` | De werklijst: gebieden, straten en gebouwen met status; route van tramlijn 1 |
| `data/afgeleid/` | Lijsten met archiefrecords per gebied (links naar het archief) |
| `data/bron/` | Plek voor het bronbestand van het archief (niet in git) |
| `onderzoek/` | Verslagen van onderzoek, met cijfers |
| `scripts/` | De inventaris uit de brondata bouwen; Blender starten; aanzichten op schaal; beelden voor de review; status op het projectbord |
| `.github/` | Sjablonen voor issues en pull requests, en de controle van de inventaris |

## De 7 gebieden

| Nr | Gebied | Straten | Records 1930-1943 | Aard |
|---|---|---|---|---|
| 1 | Stadshart | 31 | 1.418 | grotendeels verwoest in 1944 |
| 2 | Benedenstad | 33 | 990 | grotendeels gesloopt na 1945 |
| 3 | Valkhof en Kelfkensbos | 13 | 541 | nog niet onderzocht |
| 4 | Hezelstraten en Kronenburg | 12 | 249 | nog niet onderzocht |
| 5 | Station | 3 | 145 | station verwoest in 1944 |
| 6 | Singels en Keizer Karelplein | 13 | 474 | grotendeels bewaard |
| 7 | Berg en Dalseweg | 2 | 194 | grotendeels bewaard |

De kolom "Aard" is een grove typering per gebied. Per straat en per gebouw is het lot
nog niet onderzocht (zie BEPERKINGEN.md, punt 6).

## Meedoen

Iedereen kan bijdragen. De snelste manier kost vijf minuten en vraagt geen technische
kennis: open een issue en vertel wat je weet over een straat of gebouw. Zie je iets op een
foto of tekening van het station dat in het model ontbreekt of niet klopt? Gebruik dan het
sjabloon "Ik zie iets op een foto of tekening".

Wil je bouwen, met of zonder je eigen AI-agent? Kies een open taak bij het station: elk issue
verwijst naar het dossier van zijn onderdeel. Agents lezen [AGENTS.md](AGENTS.md).
Zie [CONTRIBUTING.md](CONTRIBUTING.md) voor alle manieren.

## Licentie

3D-modellen: CC BY-SA 4.0. Inventaris en teksten: CC BY 4.0. Scripts: MIT.
Zie [LICENSE.md](LICENSE.md). We doen dit voor de stad en al haar inwoners:
wie het model verbetert, deelt die verbetering weer met iedereen.

## Herkomst

De opzet is op 19 december 2026 gemaakt door Tim Hendriks, met hulp van een
AI-assistent (Claude). Sindsdien bouwen AI-agents (Claude en Codex) aan het station,
en beoordeelt Tim Hendriks hun werk. Geen historicus heeft de inhoud tot nu toe gecontroleerd.

De archiefgegevens komen van het Regionaal Archief Nijmegen (open data, CC-BY 4.0).
De bouwtekeningen van het station komen van Het Utrechts Archief; ze staan niet in de
repository.
