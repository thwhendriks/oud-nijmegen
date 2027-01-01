# Oud Nijmegen (werknaam)

Een open project om de binnenstad van Nijmegen van vóór 1944 in 3D zichtbaar te maken.
Peiljaar: 1935-1939.

*English: an open project to reconstruct the pre-1944 city centre of Nijmegen in 3D.
Reference period 1935-1939. The first building, the railway station of 1894, can be viewed
in the browser. Documentation is in Dutch.*

## Bekijk het station

- **[Nieuwste versie](https://thwhendriks.github.io/oud-nijmegen/proef/)** (27 december): het volledige model, met geluid en met nieuw
  beeldhouwwerk in de hal en aan de gevels ([issue 192](https://github.com/thwhendriks/oud-nijmegen/issues/192)). Loop over het
  Stationsplein, door de hal en over het perron, en kies met de knop Weer het weer en het uur van de dag,
  van een heldere ochtend tot een nacht vol sterren ([issue 264](https://github.com/thwhendriks/oud-nijmegen/issues/264)). Eerst speelt een film van bijna
  anderhalve minuut: van het station van nu jaar voor jaar terug tot 1894, en dan vooruit tot vlak voor de oorlog
  ([issue 236](https://github.com/thwhendriks/oud-nijmegen/issues/236)). Intussen laadt het hele model, en de laatste foto
  gaat erin over ([issue 240](https://github.com/thwhendriks/oud-nijmegen/issues/240)). Wie de foto's maakte, staat achter de knop met de i.
  - Het eerste bezoek haalt ongeveer 377 MB op met een telefoon en 386 MB met een computer. Doe dat dus op wifi. De browser bewaart het,
    zodat een volgend bezoek snel begint.
  - Sleep om rond te kijken en tik om ergens heen te lopen. Op een computer kan lopen ook met de pijltjes of met W, A, S en D.
    Kies je bovenaan een plek, dan vliegt de camera erheen: door de deuren, en om muren, palen en gebouwtjes heen
    ([issue 249](https://github.com/thwhendriks/oud-nijmegen/issues/249)). Onderweg kun je altijd iets anders doen.
  - De deuren van de hal en van de wachtkamer 3e klasse staan open, zodat je van het Stationsplein door de hal naar het perron en de
    wachtkamer in loopt ([issue 308](https://github.com/thwhendriks/oud-nijmegen/issues/308)).
  - Op een computer kun je ook rennen met Shift, springen met de spatiebalk, bukken met C, omhoog en omlaag kijken met R en F, en met de
    cijfers naar de plekken bovenaan. H laat alle toetsen zien ([issue 263](https://github.com/thwhendriks/oud-nijmegen/issues/263)).
  - Je hoort geluid dat past bij de plek waar je bent. Op het plein zingt een merel, in de hal galmen je stappen ruim vier
    seconden na, en door de open deuren hoor je buiten. Het begint na je eerste tik. Elk geluid wordt gemaakt terwijl je luistert, er
    zit geen opname in. Je zet het aan en uit met de luidspreker rechtsboven of met M. Op een iPhone moet het knopje aan de zijkant niet op
    stil staan ([issue 266](https://github.com/thwhendriks/oud-nijmegen/issues/266)).
  - Onder "Meer" kies je hoeveel motion blur je ziet als je beweegt, van 0 (uit) tot 10
    ([issue 246](https://github.com/thwhendriks/oud-nijmegen/issues/246)). Hij begint op 3.
  - Daaronder kies je hoeveel ruiten tegelijk een eigen, scherp spiegelbeeld krijgen: vanzelf, of een vast aantal van 0 tot en met 4.
    "Toon meetwaarden" laat zien wat dat doet, en "Vergelijk hier" speelt dezelfde beweging met twee standen af en zet de beeldtijd naast
    elkaar ([uitleg](gebouwen/G0228_station/three/REFLECTIES.md)).
  - Benieuwd hoe goed het op jouw telefoon of computer draait? [Toestel meten](https://thwhendriks.github.io/oud-nijmegen/proef/#meten)
    zoekt het uit, ook te vinden onder "Meer". Het duurt ongeveer dertien minuten en na drie minuten is er al een eerste uitslag. Er wordt niets
    verstuurd: je kopieert de uitslag zelf ([issue 264](https://github.com/thwhendriks/oud-nijmegen/issues/264)).
  - Vraagt je toestel om minder beweging, dan begint de motion blur op 0 en springt de camera naar een plek in plaats van te vliegen.
  - Er is een recente browser voor nodig: Safari vanaf iOS 26 of macOS 26, of een nieuwe Chrome of Edge. Een andere browser krijgt
    vanzelf [de gewone kijker](https://thwhendriks.github.io/oud-nijmegen/proef/?gewoon), met een lichtere uitvoering van het model.
- [De vorige versie van die gewone kijker](https://thwhendriks.github.io/oud-nijmegen/three/) en
  [de eerste demo](https://thwhendriks.github.io/oud-nijmegen/), om te vergelijken.

De pagina's worden met de hand bijgewerkt en lopen achter op `main`. Het volledige model is van 27 december
([`182c6e59`](https://github.com/thwhendriks/oud-nijmegen/commit/182c6e59)). Het model in de gewone kijker is ouder: dat van
[24 december, 15:06](https://github.com/thwhendriks/oud-nijmegen/commit/be50f8a2). Het licht is vooraf berekend, dus opnieuw
bouwen kost anderhalf tot enkele uren.

## Stand van zaken (27 december 2026)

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

- **De meeste kamers zijn een aanname.** Achter de ramen van de vleugels en hoekgebouwen staan in het volledige model eenvoudige
  kamers met vitrage, zodat je niet door het gebouw heen kijkt. Van de meeste is geen foto gevonden. In de gewone kijker zijn die
  kamers nog leeg.
- **De gewone kijker loopt achter.** De gevel is er nog ongeveer 4 procent te hoog en het terrein bij het machinegebouw te vlak. In
  het volledige model is dat hersteld: de scans van de bouwtekeningen bleken in de hoogte uitgerekt
  ([beslispunt 0.1.9](gebouwen/G0228_station/boom/0_algemeen/0.1_beslispunten.md)), en naast het machinegebouw ligt nu de
  helling naar het erf van de gasfabriek.
- **De perrondeuren van de wachtkamer 3e klasse staan binnen niet helemaal recht achter de deuren buiten.** Het verschil
  is nog 2 tot 19 cm. Daarvoor zijn ze binnen 30 tot 67 cm opgeschoven ten opzichte van de foto.
  De kleuren van het hout en de verf in deze zaal zijn een aanname: er is alleen een zwart-witfoto.
- **Buiten het gebouw valt nog niet alles samen met de luchtfoto's.** Het hele model wordt later getoetst met een
  vaste set foto's ([issue 195](https://github.com/thwhendriks/oud-nijmegen/issues/195)).
- **De gasfabriek ontbreekt.** Onder aan de helling ligt een leeg erf, en daar houdt het model op. De meeste bomen en
  struiken op de helling zijn een aanname.
- **Het beeldhouwwerk is deels nieuw en deels nog eenvoudig** ([issue 192](https://github.com/thwhendriks/oud-nijmegen/issues/192)). De zuiltjes onder de luifel, de kapitelen,
  sluitstenen en rozetten in de hal en de kopjes onder de dakrand zijn opnieuw gemaakt naar de foto's. Waar een foto onscherp is, zijn fijne
  vormen ingevuld. Het vensterkapiteel, de zuil in de wachtkamer, het geschilderde fries en de beelden op de topgevel zijn nog eenvoudig.
- **Het terras van de restauratie aan het plein ontbreekt**
  ([issue 213](https://github.com/thwhendriks/oud-nijmegen/issues/213)).
- **De kleuren zijn een interpretatie:** alle bronnen zijn zwart-wit.
- **Onder de perronkap en in de tunnel is het te donker** in de gewone kijker. In het volledige model is dat opgelost.
- **De kijkers zijn niet op een echte telefoon gemeten.** De snelheid en het geheugen zijn alleen op telefoonformaat gemeten, in
  browsers op de computer. Met "Toestel meten" kan dat nu met één knop, maar er is nog geen uitslag van een telefoon. Loopt een
  telefoon vast, dan begint de pagina de volgende keer zuiniger, en daarna met de gewone kijker.

**Hoe het gemaakt wordt**

- **De basis zijn de bestektekeningen van 1892** (bestek 1034, Het Utrechts Archief). Foto's
  controleren en sturen bij. Het eerste model was uit foto's afgeleid en bleek 13 procent te klein.
  Daarom is het op 20 december opnieuw opgezet volgens de tekeningen.
- **Het werk is opgedeeld in een boom.** Elk onderdeel van het station heeft een dossier
  (`gebouwen/G0228_station/boom/`) en een eigen issue: 131, waarvan er 96 zijn afgerond op 27 december.
- **AI-agents bouwen en controleren, een mens beslist.** Claude en Codex werken elk aan één taak op een eigen
  branch en leveren een pull request met vergelijkingsbeelden. Een aparte review-agent bewaakt of alles bij elkaar past
  en voegt samen; belangrijke keuzes gaan naar de beheerder. Er zijn 153 pull requests samengevoegd.
- **Het model heeft geen maximum aan detail.** Alleen de versies voor het web worden lichter gemaakt.
- **Uitvoer:** renders, een GLB-model, drie kijkers voor de browser, waarvan de nieuwste het volledige model laat zien, een film voor
  tijdens het laden, en een fotoreeks.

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
| `gebouwen/G0228_station/` | Het station: `gebouw.toml`, `bouw.py` en `bouwlib/`, de boom met dossiers, logboeken, `three/` (de kijker voor de browser, met in `film/` de film voor tijdens het laden en in `web/volledig/` de kijker voor het volledige model) en `voorbeeld/` (renders, modellen, de eerste demopagina) |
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
