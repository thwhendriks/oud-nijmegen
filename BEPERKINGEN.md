# Beperkingen en ontbrekingen

Dit document is bewust uitgebreid. Het hoort bij de bron van waarheid.
Elk punt heeft een nummer, zodat je er in een issue naar kunt verwijzen.

Laatst bijgewerkt: 19 december 2026.

## A. Het project zelf

**1. Er is nog geen 3D-model.** Geen Blender-bestand, geen render, geen test.
De opdracht in PROMPT.md is nog niet uitgevoerd.

**2. Niemand heeft de inhoud gecontroleerd.** De opzet is in één sessie gemaakt
met een AI-assistent. Geen historicus, archivaris of bouwhistoricus heeft meegelezen.

**3. Niemand heeft de foto's bekeken.** De keuze voor het peiljaar rust op
aantallen records. Of die foto's scherp zijn, de juiste gevels tonen en echt uit
het genoemde jaar komen, is niet beoordeeld.

**4. Het stratenplan van 1939 is niet vastgesteld.** Straten zijn na de oorlog
verlegd, verbreed of verdwenen. De inventaris gebruikt de straatnamen van het archief.
Die volgen deels de huidige situatie. Voorbeeld: "Burchtstraat" staat naast
"Korte Burchtstraat" en "Lange Burchtstraat".

**5. Er is geen coördinatenstelsel vastgelegd.** Het voorstel is Rijksdriehoek (RD),
maar er is nog geen nulpunt gekozen.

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
- luchtfoto's van het NIMH en van KLM Aerocarto
- het cultuurhistorisch onderzoek naar het station (SteenhuisMeurs, 2012)
- Noviomagus.nl (was niet bereikbaar tijdens het onderzoek)
- adresboeken van rond 1939

**14. De online beeldbank is niet doorzocht.** Een bot-controle hield de
AI-assistent tegen. Alle cijfers komen uit het open-databestand.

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
Deze repository bevat daarom geen afbeeldingen, alleen links.

**18. Archieffoto's zijn geen texturen.** Ze dienen als referentie.

## F. Beeld

**19. De bronnen zijn zwart-wit.** Elke kleur in het model is een interpretatie.
Ingekleurde films op YouTube zijn niet bruikbaar als kleurbron: de makers melden
zelf dat de kleuren niet historisch juist zijn.

**20. Hoogtedata tonen de huidige stad.** Het Actueel Hoogtebestand Nederland
geeft het maaiveld van nu. Waar straten na de oorlog zijn opgehoogd of afgegraven,
klopt dat niet met 1939.

## G. Meewerken

**21. De repository staat op GitHub, maar is nog privé en niet ingericht.**
Sinds 19-12-2026 staat alles op GitHub. De automatische controle werkt. Niet getest
zijn de formulieren. Nog niet ingesteld zijn de labels, Discussions en de bescherming
van `main`. Zie GITHUB-INSTELLEN.md.

**22. Er is één beheerder en nog geen tweede controleur.** Statusstap 6 kan nu
niemand uitvoeren.

**23. De drempel voor niet-technische bijdragers is niet getest.** Niemand buiten
de maker heeft het formulier of de uitleg geprobeerd.

## H. De eerste test

**24. Het format voor gebouwen is niet getest.** `gebouw.toml` en `bouw.py` zijn
bedacht, niet gebruikt. `bouw.py` is een leeg begin dat alleen het gegevensbestand leest.
Er is nog niets in Blender gedraaid.

**25. De lijst met kandidaat-foto's van het station is op titel gekozen.** Niemand
heeft de foto's bekeken. De indeling in voorgevel, perronzijde en interieur is een
gok op basis van woorden in de titel.

**26. Van het station zijn geen maten bekend.** Er is geen plattegrond, bouwtekening
of opmeting gevonden. Elke maat in de eerste ronde wordt een afleiding uit foto's.

**27. De renderinstellingen voor de Mac mini M1 zijn niet getest.** Dat geldt ook
voor `scripts/blender.sh` en voor de instructies in `AGENTS.md`: er heeft nog geen
agent mee gewerkt.

**28. Het lot van het station past niet in de vaste waarden.** Het gebouw is in
februari 1944 beschadigd en in oktober 1944 uitgebrand. De kolom staat daarom op
"te onderzoeken"; de toelichting staat in `gebouw.toml`.
