# Oud Nijmegen (werknaam)

Een open project om de binnenstad van Nijmegen van vóór 1944 in 3D zichtbaar te maken.
Peiljaar: 1935-1939.

*English: an open project to reconstruct the pre-1944 city centre of Nijmegen in 3D.
Reference period 1935-1939. Documentation is in Dutch.*

## Stand van zaken (19 december 2026)

**Er is nog geen 3D-model.** Deze repository bevat alleen de voorbereiding:

- een onderbouwde keuze voor het peiljaar
- een inventaris van 7 gebieden, 107 straten en 227 kandidaat-gebouwen
- lijsten met ruim 9.000 archiefrecords als referentie
- een opdracht (brief) voor het modelleren in Blender
- een eerste test in voorbereiding: het station van 1894 (`gebouwen/G0228_station/`)

Lees eerst [BEPERKINGEN.md](BEPERKINGEN.md). Daar staat wat ontbreekt en wat onzeker is.

## Waarom

Het bombardement van 22 februari 1944, de gevechten van september 1944 en de sloop
daarna hebben de oude binnenstad grotendeels doen verdwijnen. Dit project wil die stad
weer laten zien: voor Nijmegenaren, voor onderwijs, en als inspiratie voor nieuwe
architectuur in de stad.

## Regels van het project

1. **Deze repository is de bron van waarheid.** Wat hier niet staat, is niet besloten.
2. **Eén peiljaar.** Alles toont de stad van 1935-1939. Andere periodes zijn aparte lagen.
3. **Elke bewering heeft een bron.** Geen bron? Dan staat erbij dat het een aanname is.
4. **Een gok heet een gok.** Elk gebouw krijgt een betrouwbaarheid A, B of C.
5. **Ontbrekingen staan open en bloot** in BEPERKINGEN.md. Los je er één op, werk het dan bij.

## Indeling

| Pad | Inhoud |
|---|---|
| `BEPERKINGEN.md` | Wat ontbreekt, wat onzeker is, wat niet gecontroleerd is |
| `BESLISSINGEN.md` | Genomen en open besluiten, met onderbouwing |
| `BRONNEN.md` | Alle bekende bronnen, met licentie en of ze al gebruikt zijn |
| `CONTRIBUTING.md` | Hoe je meewerkt, ook zonder technische kennis |
| `CODE_OF_CONDUCT.md` | Omgangsregels |
| `LICENSE.md` | Licenties |
| `AGENTS.md` | Instructies voor AI-agents (Claude Code, Codex) |
| `WERKWIJZE.md` | Hoe een gebouw wordt opgebouwd: volgorde, rollen, de boom met dossiers, taken en waarnemingen |
| `PROMPT.md` | De opdracht voor het modelleren in Blender |
| `gebouwen/` | Eén map per gebouw: gegevens, bouwscript, bronnen en renders |
| `inventaris/` | De werklijst: gebieden, straten en gebouwen met status; route van tramlijn 1 |
| `data/afgeleid/` | Lijsten met archiefrecords per gebied (links naar het archief) |
| `data/bron/` | Plek voor het bronbestand van het archief (niet in git) |
| `onderzoek/` | Verslagen van onderzoek, met cijfers |
| `scripts/` | Scripts die de inventaris uit de brondata bouwen |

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
kennis: open een issue en vertel wat je weet over een straat of gebouw.
Zie [CONTRIBUTING.md](CONTRIBUTING.md) voor alle manieren.

## Licentie

3D-modellen: CC BY-SA 4.0. Inventaris en teksten: CC BY 4.0. Scripts: MIT.
Zie [LICENSE.md](LICENSE.md). We doen dit voor de stad en al haar inwoners:
wie het model verbetert, deelt die verbetering weer met iedereen.

## Herkomst

De opzet is op 19 december 2026 gemaakt door Tim Hendriks, met hulp van een
AI-assistent (Claude). Geen historicus heeft de inhoud tot nu toe gecontroleerd.

De archiefgegevens komen van het Regionaal Archief Nijmegen (open data, CC-BY 4.0).
