# Beperkingen en ontbrekingen

Dit document is bewust uitgebreid. Het hoort bij de bron van waarheid.
Elk punt heeft een nummer, zodat je er in een issue naar kunt verwijzen.

Laatst bijgewerkt: 21 december 2026.

## A. Het project zelf

**1. (Deels opgelost op 19-12-2026.)** Er is één 3D-model: het station van 1894 (G0228),
in Blender gebouwd uit tekst, met renders, een webmodel en een demo in de browser.
Rest: de rest van de stad heeft nog geen model. De opdracht in PROMPT.md is nog niet uitgevoerd.

**2. Niemand heeft de inhoud gecontroleerd.** De opzet is in één sessie gemaakt
met een AI-assistent. Het station bouwen AI-agents; de beheerder beoordeelt hun werk.
Geen historicus, archivaris of bouwhistoricus heeft meegelezen.

**3. Niemand heeft de foto's bekeken.** De keuze voor het peiljaar rust op
aantallen records. Of die foto's scherp zijn, de juiste gevels tonen en echt uit
het genoemde jaar komen, is niet beoordeeld. Uitzondering: de 42 gekozen foto's van het
station zijn bekeken en beschreven (zie punt 25).

**4. Het stratenplan van 1939 is niet vastgesteld.** Straten zijn na de oorlog
verlegd, verbreed of verdwenen. De inventaris gebruikt de straatnamen van het archief.
Die volgen deels de huidige situatie. Voorbeeld: "Burchtstraat" staat naast
"Korte Burchtstraat" en "Lange Burchtstraat".

**5. Er is geen coördinatenstelsel vastgelegd.** Het voorstel is Rijksdriehoek (RD),
maar er is nog geen nulpunt voor de stad gekozen. Het station heeft een eigen
referentiepunt in RD (`gebouw.toml`, [ligging]), met betrouwbaarheid C: bij het ankeren
van de luchtfoto van 1936 voor de omgeving bleef een verschil van ongeveer 10 m over.

## B. De inventaris

**6. Het lot na 1939 is niet ingevuld.** De kolom `lot_na_1939` staat overal op
"te onderzoeken". Mogelijke bron: de schadekaart in de Historische @tlas Nijmegen.

**7. Gewone panden ontbreken.** Het archiefbestand heeft geen huisnummers.
`gebouwen.csv` bevat alleen benoemde gebouwen (kerken, hotels, poorten).
Woonhuizen en winkels staan er niet in. Dat is het grootste deel van de stad.

**8. De gebouwenlijst is ruw.** De namen zijn automatisch uit fototitels gehaald.
Bekende fouten:
- dubbele namen (St. Stevenskerk, Stevenskerk, St. Stevenstoren)
- een gebouw staat bij een straat waar het alleen op de achtergrond te zien is
- algemene woorden als "Hotel Café Restaurant" staan als gebouw in de lijst
- gebouwen zonder herkenbaar naampatroon ontbreken

**9. De gebiedsindeling is voorlopig.** De 107 straten zijn ingedeeld op de kennis
van de AI-assistent, niet op een kaart. Vooral de grens tussen Stadshart en
Benedenstad is onzeker. Straten die het archief niet noemt, ontbreken.

**10. De tellingen zijn een ondergrens.** Meegeteld zijn alleen records met een
straat in het straatveld en een dateringsmarge van hoogstens 15 jaar.
246 binnenstadrecords vielen af door een bredere datering.

**11. De dekking is ongelijk.**
- Broerstraat: 39 records uit 1930-1943, weinig voor een hoofdwinkelstraat
- Benedenstad: vóór 1920 bijna geen materiaal van Muchterstraat, Steenstraat en Vleeshouwerstraat
- Station: ongeveer 15 records van het interieur
- 26 van de 107 straten hebben minder dan 5 records uit 1930-1943

**12. (Opgelost op 19-12-2026.)** De scripts overschreven handwerk. Nu heeft elke regel
een vast nummer en raakt het script de handkolommen niet aan. Zie BESLISSINGEN.md, B8.
Rest: het script is op één testgeval gecontroleerd, niet in de praktijk.

## C. Bronnen die nog niet zijn geraadpleegd

**13.** Deze bronnen zijn bekend, maar niet bekeken:
- bouwtekeningen en bouwvergunningen 1900-1940 (onbekend of het archief ze per pand heeft)
- woningkaarten 1920-1946 (Regionaal Archief, toegang 679)
- landmeetkundige kaarten 1:1000 met huisnummers (Regionaal Archief, toegang 594)
- de kaartlagen van de Historische @tlas (1925, 1930, 1938, oorlogsschade)
- de opmetingsrapporten van de Benedenstad 1959-1973 (Rijksdienst voor het Cultureel Erfgoed)
- de originele film van Willy Mullens uit 1920-1922 (Beeld en Geluid)
- luchtfoto's van het NIMH en van KLM Aerocarto (van KLM alleen de twee luchtfoto's van het
  station gebruikt, HUA-beeldbank 161887 en 809779)
- het cultuurhistorisch onderzoek naar het station (SteenhuisMeurs, 2012): alleen enkele
  bladzijden gelezen, de pdf was online te groot
- Noviomagus.nl (alleen doorzocht op het station, 21-12-2026)
- adresboeken van rond 1939

**14. De online beeldbank is niet doorzocht.** Een bot-controle hield de
AI-assistent tegen. Alle cijfers komen uit het open-databestand. Voor het station is
de collectie van het Regionaal Archief op 21-12-2026 via Europeana doorzocht, met Het
Utrechts Archief, Open Beelden en Delpher (`gebouwen/G0228_station/boom/0_algemeen/0.2_bronnen.md`).

## D. Feiten die niet zijn opgezocht

**15.** Deze beweringen komen uit de kennis van de AI-assistent. Controleer ze:
- de route van tramlijn 1 is niet gecontroleerd op een kaart van het peiljaar
- de Valkhofburcht is gesloopt in 1796-1797
- tramlijn 1 reed over de Grote Markt (afgeleid uit de straten ervoor en erna)
- rond 1870 bestaan geen film en geen luchtfoto's van Nijmegen

## E. Rechten

**16. De licenties zijn gekozen, maar niet juridisch getoetst.** Zie LICENSE.md.
De volledige licentieteksten van Creative Commons staan niet in de repository;
er staat een link. GitHub toont de licentie daardoor niet in de zijbalk.

**17. De rechten op afbeeldingen verschillen per record.** De beschrijvingen van
het archief zijn CC-BY 4.0. Voor de afbeeldingen geldt dat niet altijd.
Deze repository bevat daarom geen afbeeldingen, alleen links. Uitzondering: de branch
`review-beelden` bevat vergelijkingsbeelden voor de beoordeling van pull requests, met de
bron erbij. Die branch wordt nooit samengevoegd en kan in één keer leeg (BESLISSINGEN.md, B4).

**18. Archieffoto's zijn geen texturen.** Ze dienen als referentie.

## F. Beeld

**19. De bronnen zijn zwart-wit.** Elke kleur in het model is een interpretatie.
Ingekleurde films op YouTube zijn niet bruikbaar als kleurbron: de makers melden
zelf dat de kleuren niet historisch juist zijn.

**20. Hoogtedata tonen de huidige stad.** Het Actueel Hoogtebestand Nederland
geeft het maaiveld van nu. Waar straten na de oorlog zijn opgehoogd of afgegraven,
klopt dat niet met 1939.

## G. Meewerken

**21. (Deels opgelost.)** De repository staat sinds 19-12-2026 openbaar op GitHub,
voor de demo op GitHub Pages. De automatische controle werkt en de labels staan erin.
Rest: Discussions en de bescherming van `main` zijn nog niet ingesteld, en de formulieren
zijn niet door anderen getest (zie 23). Zie GITHUB-INSTELLEN.md.

**22. Er is één beheerder en nog geen tweede controleur.** Statusstap 6 kan nu
niemand uitvoeren.

**23. De drempel voor niet-technische bijdragers is niet getest.** Niemand buiten
de maker heeft het formulier of de uitleg geprobeerd.

## H. De eerste test

**24. (Opgelost op 19-12-2026.)** Het format voor gebouwen is getest met het station:
`gebouw.toml`, `bouw.py` en `bouwlib/` bouwen het in Blender.
Rest: het sjabloon (`gebouwen/_sjabloon/`) is nog niet bij een tweede gebouw gebruikt, en
`bouwlib/` staat in de map van het station en is niet algemeen gemaakt.

**25. (Opgelost op 19-12-2026.)** De lijst met kandidaat-foto's van het station was op
titel gekozen. Alle 42 gekozen foto's zijn nu bekeken; per foto staat in
`gebouwen/G0228_station/bronnen.md` wat erop staat en hoe bruikbaar hij is.

**26. (Opgelost op 20-12-2026.)** Van het station zijn bouwtekeningen gevonden: de
bestektekeningen van 1892 (rijksbestek 1034), gescand door Het Utrechts Archief (toegang 959,
inv. nrs. 3201-3224). Het model is daarop opnieuw opgezet; het eerste model, afgeleid uit
foto's, was ongeveer 13 procent te klein.
Rest: de bladen 12 tot en met 17 van het bestek (gevels en doorsneden, vermoedelijk op
grotere schaal) zijn niet gescand; de bestektekst ligt alleen in de studiezaal; en waar de
bladen elkaar tegenspreken, staan beslispunten open (`gebouwen/G0228_station/boom/0_algemeen/0.1_beslispunten.md`).

**27. (Opgelost op 19-12-2026.)** De renderinstellingen werken op de Mac mini M1:
Blender met Cycles op Metal, gestart met `scripts/blender.sh`. Agents van Claude en Codex
hebben er met `AGENTS.md` mee gewerkt. De rekentijden staan in het logboek van het station.

**28. Het lot van het station past niet in de vaste waarden.** Het gebouw is in
februari 1944 beschadigd en in oktober 1944 uitgebrand. De kolom staat daarom op
"te onderzoeken"; de toelichting staat in `gebouw.toml`.

**29. De tekeningen en foto's van het station staan niet in de repository.** Ze staan
alleen op de computer van wie bouwt (`referenties/`, niet in git), met de schaal per blad
in `tekeningen.json` en een leeswijzer, die ook niet in git staan. Wie mee wil bouwen, haalt
ze zelf bij het archief; het issue of het dossier noemt per tekening en foto de link.
