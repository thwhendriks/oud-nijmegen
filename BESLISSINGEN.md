# Beslissingen

Elk besluit heeft een status: **genomen**, **voorstel** of **open**.
Een genomen besluit kan worden herzien. Leg dan vast waarom.

## Genomen

**B1. Peiljaar 1935-1939.** (19-12-2026)
Reden: voor 1930-1939 bestaan 2.574 archiefrecords van de binnenstad. Dat is ruim
2,5 keer zoveel als elk eerder decennium (1900-09: 917, 1910-19: 834, 1920-29: 1.025).
De bebouwing was in 1939 nog vrijwel compleet. Zie `onderzoek/2026-12-19-bronnenonderzoek.md`.
Zwak punt: de keuze rust op aantallen, niet op de kwaliteit van de foto's.

**B2. Andere periodes zijn aparte lagen.** (19-12-2026)
Een laag "ca. 1870" (met muren en poorten) of "1945" (de verwoeste stad) kan later
worden toegevoegd. Lagen worden niet gemengd.

**B3. Oudere foto's mogen dienen voor onverbouwde panden.** (19-12-2026)
Een foto uit 1900-1929 is bruikbaar als het pand in 1939 hetzelfde was.
Dat moet per pand worden aangetoond.

**B4. Geen archieffoto's als textuur, geen afbeeldingen in de repository.** (19-12-2026)
Reden: de rechten verschillen per record.
Herzien op 21-12-2026: één uitzondering. De branch `review-beelden` mag vergelijkingen van het model met
een tekening of foto uit het archief bevatten, met de bron in het bijschrift, zodat een pull request
zonder de code te lezen te beoordelen is, ook op een telefoon. Die branch wordt nooit samengevoegd en kan
in één keer leeg als een rechthebbende bezwaar maakt. In de code (`main` en de taakbranches) blijft B4
gelden. Zie `scripts/review_beelden.py`.

**B5. Deze repository is de bron van waarheid, in CSV en Markdown.** (19-12-2026)
Reden: leesbaar op GitHub, bewerkbaar zonder speciale software, wijzigingen zijn te volgen.

**B6. Zes statusstappen en betrouwbaarheid A/B/C.** (19-12-2026)
Zie `inventaris/README.md`.

**B7. Licenties.** (19-12-2026)
3D-modellen, scènes en renders: CC BY-SA 4.0. Inventaris, teksten en onderzoek: CC BY 4.0.
Scripts: MIT. Reden: het project is voor de stad en al haar inwoners. Met BY-SA blijft
elke verbeterde versie van het model open. Zie `LICENSE.md`.

**B8. Elke regel heeft een vast nummer; scripts raken handwerk niet aan.** (19-12-2026)
Straten hebben een nummer `S001`, gebouwen `G0001`. Het script ververst alleen de
tellingen en voegt nieuwe regels toe. Het wijzigt nooit `gebied`, `status`,
`lot_na_1939`, `betrouwbaarheid_ABC` of `opgepakt_door`, en het verwijdert geen regels.
Een automatische controle op GitHub bewaakt de vaste waarden.

**B9. Bijdragen kan op drie niveaus.** (19-12-2026)
Via een formulier (geen technische kennis), via de browser, of met git.
Zie `CONTRIBUTING.md`.

**B10. De bron van een gebouw is tekst, niet een Blender-bestand.** (19-12-2026)
Elk gebouw is een map met `gebouw.toml` (maten, bronnen, betrouwbaarheid) en `bouw.py`
(Blender-script). Het model wordt daaruit gebouwd. Reden: git kan tekst vergelijken en
samenvoegen, iedereen kan een maat aanpassen, en een AI-agent kan ermee werken.
Nadeel: wie alles met de hand modelleert, moet zijn werk als losse onderdelen aanleveren.
Zie `gebouwen/README.md`. Dit besluit is nog niet in de praktijk getest.

**B11. Eerst een test met één gebouw, dan pas bijdragers werven.** (19-12-2026)
De test: kan een AI-model van nu, op een Mac mini M1, een betrouwbare en realistische
weergave maken van het verwoeste station? Zie `gebouwen/G0228_station/OPDRACHT.md`.
De eerste issues voor bijdragers wachten op de uitkomst.

**B12. Taken staan als issues op GitHub, niet in bestanden.** (19-12-2026)
`AGENTS.md` bevat alleen vaste instructies. Een taak is een issue dat verwijst naar de
map van het gebouw. De uitgebreide opdracht staat daar in `OPDRACHT.md`.
Reden: een bestand met "de huidige taak" veroudert zodra de taak klaar is.

## Voorstel

**V1. Start met gebied 1: Grote Markt, Korte Burchtstraat, St. Stevenskerkhof.**
Reden: 694 records uit 1930-1943, en drie ankerpunten die nog bestaan
(Waag, Kerkboog, Stevenskerk).

**V2. Zeven gebieden.** Zie README.md. De indeling is voorlopig.

**V3. Rijksdriehoekscoördinaten en schaal in meters.**

**V4. Een bestaand gebouw als ijkmeting.**
Bouw na het station ook de Waag of de Kerkboog met dezelfde werkwijze. Die staan er
nog, dus de afwijking is te meten. Dat zegt hoe ver het model van het station te
vertrouwen is.

## Open

**O1. Naam van het project.** "Oud Nijmegen" is een feitelijke werknaam.
**O2. Taal.** Nu Nederlands. Engels erbij voor bijdragers van buiten?
**O3. Wie controleert?** Stap 6 van het statusmodel vraagt een tweede persoon.
Is er een historicus of het Regionaal Archief bij te betrekken?
**O4. Samenwerking met bestaande projecten.** "De Brandende Stad" (3D-app over
september 1944) en "Nijmegen, zo mooi als het was".
**O5. Gereedschap.** Blender is het uitgangspunt. Hoe werken meerdere mensen
aan één scène?
**O6. Presentatie naar buiten.** Een idee voor later: de kijker stapt in tram 1 en
rijdt door de stad. De route raakt 6 van de 7 gebieden. Dit is een creatieve richting
en nog niet gekozen. De route zelf staat als feit in `inventaris/tramlijnen.csv`.
