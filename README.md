# Oud Nijmegen (werknaam)

Een open project om de binnenstad van Nijmegen van vóór 1944 in 3D zichtbaar te maken.
Peiljaar: 1935-1939.

*English: an open project to reconstruct the pre-1944 city centre of Nijmegen in 3D.
Reference period 1935-1939. The first building, the railway station of 1894, can be viewed
in the browser. Documentation is in Dutch.*

## Bekijk het station

- **[Nieuwste versie](https://thwhendriks.github.io/oud-nijmegen/proef/)** (proefversie van 25 december): loop
  over het Stationsplein, door de hal en over het perron, en zet het weer van zonnig naar bewolkt. Een telefoon
  krijgt vanzelf een lichtere uitvoering. Terwijl het model laadt, speelt een film van een halve minuut. Die gaat van
  het station van nu terug naar het station van voor de oorlog, en de laatste foto gaat over in het model
  ([issue 233](https://github.com/thwhendriks/oud-nijmegen/issues/233)). Wie de foto's maakte, staat achter de knop met de i.
- [De vorige versie van deze kijker](https://thwhendriks.github.io/oud-nijmegen/three/) en
  [de eerste demo](https://thwhendriks.github.io/oud-nijmegen/), om te vergelijken.

De pagina's worden met de hand bijgewerkt en lopen achter op `main`. Het model in de proefversie is
gebouwd uit [`main` van 24 december, 15:06](https://github.com/thwhendriks/oud-nijmegen/commit/be50f8a2); wat later aan het
gebouw is veranderd zit er nog niet in. Het licht is vooraf berekend, dus opnieuw bouwen kost enkele uren.

## Stand van zaken (26 december 2026)

**Het eerste gebouw staat: het station van 1894 (G0228)**, ontworpen door C.H. Peters, in
`gebouwen/G0228_station/`. Het is een proef voor de werkwijze van het hele project.

**Wat er in het model zit**

- **Buitenkant:** de middenbouw met ingangspartij en luifel, de torens, de vleugels en de hoekgebouwen, met
  onder meer de kapsalon en de postingang.
- **Binnen:** de hal met het gewelf, de gaanderijen, het plaatskaartenbureau, de schilderingen en de affiches; en
  de wachtkamer 3e klasse met het buffet.
- **Perron:** de perrongevel, de hoge en de lage kap, het hoofdperron en het middenperron, de sporen, en de tunnel
  met zijn toegang.
- **Bijgebouwen:** het douanegebouw, het bestelgoederengebouw en het ketelhuis met schoorsteen.
- **Omgeving:** het Stationsplein met bestrating, plantsoenen en bomen, de tramsporen met bovenleiding en
  tramhuisje, de kiosken, lichtmast en telefooncel, de straten rond het plein, en de begroeide helling bij het
  machinegebouw.

**Wat nog niet klopt of ontbreekt**

- **De meeste kamers zijn leeg.** Achter de ramen van de vleugels en hoekgebouwen is nog niets gebouwd, en de
  kijker laat de wachtkamer en het buffet weg. Daardoor kijk je er dwars door het gebouw heen. In de proef met het
  volledige model (hieronder) staan er eenvoudige kamers met vitrage; hun inrichting is een aanname.
- **In de online versie is de gevel nog ongeveer 4 procent te hoog, en het terrein bij het machinegebouw te vlak.** Op
  `main` is dat hersteld: de scans van de bouwtekeningen bleken in de hoogte uitgerekt
  ([beslispunt 0.1.9](gebouwen/G0228_station/boom/0_algemeen/0.1_beslispunten.md)), en naast het machinegebouw ligt nu de
  helling naar het erf van de gasfabriek. Online zie je het pas als daar een nieuwe versie staat.
- **De perrondeuren van de wachtkamer 3e klasse staan binnen niet recht achter de deuren buiten.** Het verschil is 40
  tot 70 cm.
- **Buiten het gebouw valt nog niet alles samen met de luchtfoto's.** Het hele model wordt later getoetst met een
  vaste set foto's ([issue 195](https://github.com/thwhendriks/oud-nijmegen/issues/195)).
- **De gasfabriek ontbreekt.** Onder aan de helling ligt een leeg erf, en daar houdt het model op. De meeste bomen en
  struiken op de helling zijn een aanname.
- **Beeldhouwwerk en ornamenten zijn deels vereenvoudigd**
  ([issue 192](https://github.com/thwhendriks/oud-nijmegen/issues/192)).
- **Het terras van de restauratie aan het plein ontbreekt**
  ([issue 213](https://github.com/thwhendriks/oud-nijmegen/issues/213)).
- **De kleuren zijn een interpretatie:** alle bronnen zijn zwart-wit.
- **Onder de perronkap en in de tunnel is het te donker** in de kijker. In de proef is dat opgelost.
- **De kijker is niet op een echte telefoon gemeten.** De proefversie van 25 december liep goed op de telefoon van de
  beheerder. De snelheid en het geheugen zijn alleen op telefoonformaat gemeten, in een browser op de computer.
- **De kijker toont minder dan het model**, vooral op de telefoon. Een proef die het volledige model in delen laadt
  is klaar om te testen, maar staat nog niet online ([issue 230](https://github.com/thwhendriks/oud-nijmegen/issues/230),
  [issue 232](https://github.com/thwhendriks/oud-nijmegen/issues/232)).

**Hoe het gemaakt wordt**

- **De basis zijn de bestektekeningen van 1892** (bestek 1034, Het Utrechts Archief). Foto's
  controleren en sturen bij. Het eerste model was uit foto's afgeleid en bleek 13 procent te klein.
  Daarom is het op 20 december opnieuw opgezet volgens de tekeningen.
- **Het werk is opgedeeld in een boom.** Elk onderdeel van het station heeft een dossier
  (`gebouwen/G0228_station/boom/`) en een eigen issue: ruim 100, waarvan er 84 zijn afgerond op 26 december.
- **AI-agents bouwen en controleren, een mens beslist.** Claude en Codex werken elk aan één taak op een eigen
  branch en leveren een pull request met vergelijkingsbeelden. Een aparte review-agent bewaakt of alles bij elkaar past
  en voegt samen; belangrijke keuzes gaan naar de beheerder. Er zijn 122 pull requests samengevoegd.
- **Het model heeft geen maximum aan detail.** Alleen de versies voor het web worden lichter gemaakt.
- **Uitvoer:** renders, een GLB-model, twee kijkers voor de browser, een proef met een derde, een film voor tijdens het
  laden, en een fotoreeks.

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
| `gebouwen/G0228_station/` | Het station: `gebouw.toml`, `bouw.py` en `bouwlib/`, de boom met dossiers, logboeken, `three/` (de kijker voor de browser, met in `film/` de film voor tijdens het laden en in `web/volledig/` de proef met het volledige model) en `voorbeeld/` (renders, modellen, de eerste demopagina) |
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
en beslist Tim Hendriks over de belangrijke keuzes. Geen historicus heeft de inhoud tot nu toe gecontroleerd.

De archiefgegevens komen van het Regionaal Archief Nijmegen (open data, CC-BY 4.0).
De bouwtekeningen van het station komen van Het Utrechts Archief; ze staan niet in de
repository.
