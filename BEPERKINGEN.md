# Beperkingen en ontbrekingen

Dit document is bewust uitgebreid. Het hoort bij de bron van waarheid.
Elk punt heeft een nummer, zodat je er in een issue naar kunt verwijzen.

Laatst bijgewerkt: 26 december 2026.

## A. Het project zelf

**1. (Deels opgelost op 19-12-2026.)** Er is één 3D-model: het station van 1894 (G0228),
in Blender gebouwd uit tekst, met renders, een webmodel en een kijker in de browser. Wat daar nog niet klopt,
staat in hoofdstuk I.
Rest: de rest van de stad heeft nog geen model. De opdracht in PROMPT.md is nog niet uitgevoerd.

**2. Niemand heeft de inhoud gecontroleerd.** De opzet is in één sessie gemaakt
met een AI-assistent. Het station bouwen AI-agents. Een aparte review-agent controleert of het geheel klopt en voegt
samen; de beheerder beslist over de belangrijke keuzes en bekijkt niet elke wijziging zelf.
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
Utrechts Archief, Open Beelden en Delpher (`gebouwen/G0228_station/boom/0_algemeen/0.2_bronnen.md`). Op 23-12-2026
is verder gezocht in kranten, jaarverslagen en vakbladen (`0.2.8_het_station_in_gebruik.md`, in dezelfde map).

## D. Feiten die niet zijn opgezocht

**15.** Deze beweringen komen uit de kennis van de AI-assistent. Controleer ze:
- de route van tramlijn 1 is niet gecontroleerd op een kaart van het peiljaar. Dat lijn 1 in 1935-1939 over het
  Stationsplein reed, is wel nagezocht (`gebouwen/G0228_station/boom/E_omgeving/E4_tram/E4.4_tramlijnen_en_halte.md`)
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
`main` is beschermd: wijzigen kan alleen via een pull request.
Rest: Discussions staat nog uit, en de formulieren zijn niet door anderen getest (zie 23). Zie GITHUB-INSTELLEN.md.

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

## I. Het station: model en kijker

Stand van 26 december 2026. De dossiers in `gebouwen/G0228_station/boom/` geven per onderdeel meer.

**30. (Grotendeels opgelost op 25-12-2026.)** De gevel stond ongeveer 4 procent te hoog, doordat de scans van de
bouwtekeningen in de hoogte zijn uitgerekt. De goot van de middenbouw ligt nu op 12,65 m; de metingen lopen van 12,4 tot
12,9 m. Het hoofdgebouw is een halve meter minder diep (beslispunt 0.1.9).
Rest: de gewone kijker (punt 37) heeft nog de oude hoogte. De nok van 18,3 m komt van foto's; met de helling van de tekening zou hij
op 17,8 m liggen. Of de hal nog 0 tot 2 procent te laag is, is niet beslist: de foto's spreken elkaar tegen. De muur
tussen de hal en het perron is in het model 0,41 m dik, op de tekening 0,54 m.

**31. De lengte van het hoofdgebouw is niet zeker.** Het model is 112,9 m. De tekeningen wijzen op 113,9 m, een krant
uit 1894 noemt 113 m en een kaart uit 1946 geeft 111,7 m. De lengte blijft voorlopig 112,9 m. Daardoor staan de spanten
van de perronkap niet precies op de muurpijlers, terwijl foto's laten zien dat ze daar wel stonden. Een meting van het
kadaster van rond 1894 kan het beslissen; of die bestaat, is niet bekend (beslispunt 0.1.1).

**32. Een groot deel van het model is afgeleid.** `gebouw.toml` bevat 135 oordelen over betrouwbaarheid: 22 keer A,
58 keer B en 55 keer C.

**33. Van de meeste kamers is geen foto van vóór 1945 gevonden.** Dat geldt voor de restauratie, de wachtkamer 1e en
2e klasse, het postkantoor, de dienstruimten en de woningen. Van hun inrichting is alleen iets bekend uit de tekeningen,
kranten en jaarverslagen. In het volledige model (punt 37) staan er sinds 25 december eenvoudige kamers: vloer, wanden, plafond,
een paar deuren en vitrage. De indeling volgt waar het kan de plattegrond, de rest is een aanname. In de gewone kijker en
in de renders zijn deze kamers nog leeg.

**34. In de gewone kijker kijk je op veel plekken door het gebouw heen.** Dat komt door de lege kamers van punt 33. De
kijker laat ook de wachtkamer 3e klasse en het buffet weg, die wel in het model zitten. In het volledige model (punt 37)
is dit opgelost ([issue 232](https://github.com/thwhendriks/oud-nijmegen/issues/232)). De zwarte spleet boven de gaanderij,
die je zag als je in een zijbeuk van de hal recht omhoog keek, is in het model dicht
([issue 288](https://github.com/thwhendriks/oud-nijmegen/issues/288)); in de kijkers verdwijnt hij pas als die opnieuw
worden gebouwd. De gewone kijker krijgt de kamers pas als hij
opnieuw wordt gebouwd.

**35. De omgeving is nog niet als geheel getoetst.** Buiten het gebouw valt niet alles samen met de luchtfoto's
([issue 195](https://github.com/thwhendriks/oud-nijmegen/issues/195)). Het terras van de restauratie ontbreekt
([issue 213](https://github.com/thwhendriks/oud-nijmegen/issues/213)). Naast het machinegebouw ligt sinds 25 december de
helling naar het erf van de gasfabriek. De meeste bomen en struiken daarop zijn aangenomen, het erf is leeg, en het model
houdt daar op. In de gewone kijker is het terrein er nog vlak. Voorbij de rand van het model toont het volledige model
nevel. Wat daar in het echt lag, staat er niet in.

**36. Het beeldhouwwerk is deels nieuw en deels nog eenvoudig**
([issue 192](https://github.com/thwhendriks/oud-nijmegen/issues/192)). In het volledige model (punt 37) zijn sinds 27
december opnieuw gemaakt: de zuiltjes onder de luifel, de kapitelen op de gaanderij, onder de ribben en op de grote
zuilen, de sluitstenen, de rozetten in het gewelf en de kopjes in het boogjesfries.
- Scherpe foto's van dichtbij zijn er bijna niet. Waar een foto onscherp is, zijn de fijne vormen ingevuld: het blad van de
  luifelzuiltjes, het gezicht en de lokken van de leeuw op de sluitsteen, en de kop met krulhaar.
- De kopjes van man en vrouw zijn groter, dieper en scherper dan op de foto uit 2020. De volgorde van de kopjes is verzonnen.
- Nog eenvoudig: het vensterkapiteel ([issue 258](https://github.com/thwhendriks/oud-nijmegen/issues/258)), de zuil in
  de wachtkamer ([issue 259](https://github.com/thwhendriks/oud-nijmegen/issues/259)), het geschilderde fries
  ([issue 260](https://github.com/thwhendriks/oud-nijmegen/issues/260)) en de beelden op de topgevel
  ([issue 261](https://github.com/thwhendriks/oud-nijmegen/issues/261)).
- De gewone kijker heeft de oude vormen.

**37. Het volledige model online vraagt een recente browser en veel data.** Sinds 26 december staat het volledige model op de
openbare pagina ([issue 240](https://github.com/thwhendriks/oud-nijmegen/issues/240)). Het laadt in delen, terwijl de film speelt.
- Het werkt alleen in browsers met WebGPU: Safari vanaf iOS 26 of macOS 26, en recente versies van Chrome en Edge. Andere browsers
  krijgen de gewone kijker. Die toont minder dan het model: aan de perronzijde zijn onder meer de consoles, de hekken en de tunnel
  lichter gemaakt, en een telefoon krijgt een nog lichtere uitvoering.
- Een eerste bezoek haalt ongeveer 377 MB op met een telefoon en 386 MB met een computer. Chrome op Android laadt op mobiel
  internet alleen wat je ziet. Een iPhone vertelt de pagina niet of hij op wifi zit, en haalt dus altijd alles op.
- De browser bewaart de bestanden. Heeft het toestel weinig vrije ruimte, dan lukt dat niet en komt alles de volgende keer opnieuw.
- GitHub Pages is bedoeld voor hoogstens 100 GB verkeer per maand. Dat zijn ongeveer 260 eerste bezoeken. Voor meer bezoekers is een
  andere hosting nodig.
- GitHub Pages neemt een site aan van hoogstens 1.074 MB, ingepakt geteld. Deze site is nu 930 MB. Er kan dus nog ongeveer
  143 MB bij.

**38. Het licht in de gewone kijker is vooraf berekend.** Je kunt het weer van zonnig naar bewolkt zetten, maar de zon staat
stil. Het volledige model heeft levend weer (punt 47). In de gewone kijker is het onder de perronkap en in de tunnel te donker. Een deel van de oorzaak is bekend: het
licht van lange, smalle vlakken is alleen op hun hoeken berekend. De planken van de kap zijn in het model 112 m lang en hun
hoeken zitten tegen de eindmuren aan, waar bijna geen licht komt. Het volledige model (punt 37) heeft eigen licht
en past de belichting per plek aan. Daar is dit opgelost.

**39. De kijkers zijn maar op één echte telefoon gemeten.** Dat is de telefoon van de beheerder, een iPhone. De gewone
kijker van 25 december liep er goed op. Het volledige model (punt 37) haalde er op 27 december 60 beelden per seconde,
met 426 MB geheugen voor de videokaart. Dat was nog zonder het nieuwe beeldhouwwerk. Dat zwaardere model is alleen
gemeten op telefoonformaat, in een browser op de computer: ook 60 beelden per seconde, met 429 MB. De hele pagina
gebruikt daar 0,6 GB, en tijdens het laden even 0,94 GB. Voor andere telefoons zijn de grenzen voor geheugen en
driehoeken een eigen schatting. De motion blur ([issue 246](https://github.com/thwhendriks/oud-nijmegen/issues/246)) en
de camerabewegingen ([issue 249](https://github.com/thwhendriks/oud-nijmegen/issues/249)) zijn alleen op de computer
nagekeken. Loopt een telefoon vast, dan begint de pagina de volgende keer zuiniger, en gaat het nog eens mis, dan komt
de gewone kijker. Iedereen kan zijn eigen toestel meten met de knop "Toestel meten"
([issue 264](https://github.com/thwhendriks/oud-nijmegen/issues/264)).

**40. De pagina's lopen achter op `main`.** Ze worden met de hand gebouwd en gepubliceerd, en dat kost enkele uren
rekentijd. Welke versie online staat, staat in `README.md`.

**41. De vloer sluit niet overal aan op de deuren aan het plein.** De vloer van de hal, de vleugels en de hoekgebouwen
ligt sinds 24 december 0,64 m boven het trottoir. Dat is een keuze: de foto's en tekeningen geven geen eenduidige hoogte.
De drempels van de postingang (0,76 m), de zuidtoren (0,71 m) en de kapsalon (0,69 m) liggen hoger, zoals op de foto's
en tekeningen. Of daar binnen een trede of een helling zat, laat geen bron zien (beslispunt 0.1.4).

**42. De perrondeuren van de wachtkamer 3e klasse staan binnen niet helemaal recht achter de deuren buiten.** Het verschil
is 2, 19 en 12 cm. Om erdoor te kunnen lopen zijn de deuren binnen 30 tot 67 cm opgeschoven; ze staan dus niet meer op de plek
van foto F33162 ([issue 308](https://github.com/thwhendriks/oud-nijmegen/issues/308)). De zuidelijke eindmuur ligt in het model ongeveer 66 cm te dicht bij de laatste deur
([issue 195](https://github.com/thwhendriks/oud-nijmegen/issues/195)).
Van het perron zie je het aan de ruiten boven de deuren: het eikenhout binnen bedekt een deel van elke ruit.
De kleuren in deze zaal zijn een aanname. Er is één foto, zwart-wit en van vóór de opening. De grijsgroene schroten en het lichte
eiken van deuren en toonbank zijn een keuze van de eigenaar. Of er later een andere kleur op zat, is niet bekend.
's Nachts brandt er in deze zaal geen lamp, dus door de open deuren kijk je in het donker. Uit de verlichte hal valt 's nachts ook geen
zichtbare lichtvlek op de stoep of het perron.

**43. Het tramhuisje is van binnen een aanname.** Er is geen plattegrond gevonden. Het plafond, de tussenwanden en de
schoorsteen tot op de vloer zijn gemaakt zodat je er niet doorheen kijkt.

**44. De film tijdens het laden vertelt het kort, en niet alles erin is zeker**
([issue 233](https://github.com/thwhendriks/oud-nijmegen/issues/233), [issue 236](https://github.com/thwhendriks/oud-nijmegen/issues/236)).

- De klok die terugdraait naar 13.28 uur is de torenklok van het station van 1954. Ze laat zien wanneer de bommen vielen. Of er toen
  op het oude station een klok stil bleef staan, is niet bekend.
- De laatste foto (GN8177) dateert het archief omstreeks 1930. In de film staat er 1940 bij: op het plein staat de witte verkeerszuil
  van het Spoorwegfeest, en kranten van eind maart 1940 beschrijven die.
- Bij drie ansichtkaarten geeft het archief een periode. In de film staat het midden daarvan: 1900 (1898-1902), 1915 (1914-1916) en
  1927 (1925-1930).
- Het jaartal telt elk jaar mee, maar niet van elk jaar is er een foto. De grootste stap is van 1971 naar 1960.
- "Een paleis" is het woord van één krant, het Algemeen Handelsblad, bij het openingsfeest van augustus 1894.
- "Bijna 800 mensen kwamen om het leven" gaat over de hele stad. Officieel zijn het er 773, waarschijnlijk meer dan 800. Hoeveel het er bij
  het station waren, is niet gevonden.
- Foto en model vallen niet overal precies samen. De voorgevel wijkt gemiddeld 0,45 procent van de breedte van de foto af, het
  meest bij de achterste nok van het rechter hoekgebouw (2 procent).

**45. Springen en rennen in het volledige model hebben grenzen** ([issue 263](https://github.com/thwhendriks/oud-nijmegen/issues/263)).

- Plafonds zitten niet in de gegevens waar je tegenaan botst. Bij een sprong kan de camera dus door een laag plafond komen, vooral in de
  tunnel. Hoe vaak is niet precies gemeten: op 46 van de 42.798 plekken ligt er een vloer of dak op minder dan 2,75 m boven je voeten.
- Je klimt niet hoger dan 1,3 m, zodat je niet via een kozijn op een dak komt en daar doorheen valt.
- Van 1.134 van de 1.165 lage plekken naast een rand kom je er met een sprong meteen weer op. Bij de andere 31 loop je eromheen. Die liggen
  (x en z in de browser) rond -36, -57 en 41, -57 (helling, rand van 2,1 tot 2,2 m), -22, -25 en 6, -22 en -2, -20 (trappen van de tunnel),
  -59, -13 en -59, -4 en -50, -1 (plein), 19, -53 en 19, -62, 113, -29 en -3, -9 (hal).
- Bukken laat alleen de camera zakken. Je past er niet mee onder iets door.

**46. Het geluid in het volledige model is berekend en gemaakt, niet gemeten of opgenomen** ([issue 266](https://github.com/thwhendriks/oud-nijmegen/issues/266)).

- Er is geen opname of meting van het station bekend. Hoe lang het ergens nagalmt, volgt uit het model en uit wat elke bouwstof in een
  laboratorium opneemt. Een gemeten hal die erop lijkt, om mee te vergelijken, is niet gevonden.
- De kamers staan leeg, en een lege kamer galmt langer dan een ingerichte. Komt er een inrichting in het model, dan verandert de galm mee.
- Drie bijgebouwen (douane, bestelgoederen en ketelhuis) zijn van binnen nog een lege schil. Daar rekent het geluid met een bedachte
  hoeveelheid spullen. Zonder die spullen galmde het er tot acht seconden na, nu twee tot drie.
- Je hoort geen mensen, treinen, trams of auto's. In het echt was het station dus veel luider.
- Welke vogels er zaten en waar, hoe luid de stad was en welke toon de klok van de Stevenskerk had, is niet gevonden. Dat zijn aannames,
  met de reden erbij in `three/geluid.toml` van het station.
- Hoe je stappen klinken op tegel, steen en hout volgt een meting met leren zolen. Op metaal, grind en gras is het geschat, en ook
  hoe hard je kleren ritselen.
- Regen hoor je alleen in het levende weer (beperking 47). Een meting van regen op straat is niet gevonden, dus hoe luid hij op het
  plein is, is geschat. Regen op een dun dak volgt een meting aan golfplaat. Op het perron vloeit het getrommel door de galm samen tot
  ruisen.
- Het verschil tussen zacht en hard is kleiner dan in het echt. Een telefoon kan die verschillen niet laten horen.
- Klinkt een geluid ergens anders op het terrein, buiten je zicht, dan is de galm ervan gemiddeld 2,5 dB te zacht. Buiten, vlak bij een
  muur, ontbreekt de tweede weerkaatsing.
- De galm van een plek ligt vast. Komt er later een trein langs het perron te staan, dan houdt die wel geluid tegen, maar de galm
  verandert niet.
- De deuren van de hal en van de wachtkamer 3e klasse staan open omdat de eigenaar dat koos
  ([issue 308](https://github.com/thwhendriks/oud-nijmegen/issues/308)). Op foto GN11219 uit 1935 zijn de middelste deuren aan het plein dicht.
- Je kunt door deuren die dicht zijn en door ruiten heen lopen. Vanaf een meter ervoor gaan ze voor je oren langzaam open.
- Alleen de volledige kijker heeft geluid, de gewone kijker niet.
- Het geluid is getest op een Mac, in Chrome en in de motor van Safari. Op een echte telefoon is het nog niet geprobeerd.

**47. Het levende weer in het volledige model** ([issue 264](https://github.com/thwhendriks/oud-nijmegen/issues/264)).

- Het gaat vanzelf aan. Sloot een telefoon de pagina af omdat ze te veel geheugen vroeg, dan blijft het weer daar een dag lang uit, net zo lang als de zuinige stand duurt. Ook wie op een telefoon zelf voor zuinig kiest, begint zonder. Met de knop Weer kan het dan alsnog aan. Uitzetten kan bij "meer".
- Het weer is bedacht, niet het echte weer van een dag in 1937. Alleen de stand van de zon en de maan volgt uit datum en plaats.
- In de hal klopt het weerkaatste licht bij een lage zon maar ongeveer: vlekken zonlicht verschuiven er niet precies mee. Buiten klopt het beter.
- Regen: hoe snel de straat nat wordt en droogt is een keuze op het oog. Plassen liggen op vaste plekken. De straat en de vloer van de hal spiegelen wat er echt tegenover staat, ook verlichte vensters en klokken, maar zonder gras. De lantaarns spiegelen ook door een gebouw heen dat ertussen staat. Er is geen sneeuw of onweer.
- Ruiten spiegelen wat er nu tegenover staat, zonder gras. Hoogstens vier glasvlakken tegelijk krijgen een eigen, scherp spiegelbeeld, en op een telefoon drie. De andere ruiten tonen een zacht beeld van de omgeving. Ruiten die vlak achter elkaar liggen delen één spiegelbeeld. In een schuine gevel lukt dat delen niet, en dan toont de achterste ruit ook alleen dat zachte beeld. Bij de etalage van het tramhuisje gebeurt dat op vier meter afstand: de boom achter je staat er dan niet in. Onder "Meer" kun je het aantal vlakken zelf kiezen, en een proef aanzetten die ze anders verdeelt. Tramdraden staan er alleen in als je stilstaat. In een ruit die achter het portaal ligt kan een stukje luifel ontbreken. Een ruit in een open deur spiegelt scherp wat zelf in beeld is. De rest is daar een vaag beeld van de hal, of een effen kleur voor de muur.
- IJzer, rails en tegels achter het station spiegelen het licht en het weer van nu, uit één beeld per ruimte dat met je meeloopt. Vlak bij een voorwerp klopt dat niet precies: een leuning kan iets spiegelen wat een paar meter verderop te zien is. In het glas en het ijzer aan de pleinkant en in de hal komt een deel van de spiegeling nog uit een vast beeld, dat alleen lichter of donkerder wordt.
- Wolken en wind: de wind komt altijd uit het zuidwesten, en hoe hard hij op wolkenhoogte waait is een vuistregel. Vlaggen, draden en hangende lampen bewegen niet mee, en de bomen hoor je niet. Met drijvende wolken blijft de kijker ook tekenen als je stilstaat, 30 keer per seconde. Dat kost op een telefoon batterij.
- Mist is overal even dicht en hangt stil: er drijven geen flarden. Onder de kappen en boven het spoor vangt hij het licht dat daar overdag is gemeten; hoe hoog je kijkt en waar langs het perron telt niet mee. Lampen verlichten de mist 's nachts niet. In de hal en de vleugels hangt geen mist.
- Voorbij de rand van het model ligt een kale vlakte.
- Hoe sterk de lantaarns op het Stationsplein waren is een aanname, naar een krantenbericht uit 1932 over de hele stad. Ze branden de hele nacht, en elke nacht is even licht: er is geen maan die schijnt.
- De sterren, de planeten en de Melkweg staan waar ze op dat tijdstip boven Nijmegen stonden. Hoe fel ze zijn en hoe donker de lucht is, zijn keuzes op het oog: de lucht is nog altijd lichter dan
  in een echte nacht, en de zwakste sterren zijn wat feller. Een scherm kan het verschil met de lantaarns anders niet aan.
- De maan zelf is niet te zien. In spiegelbeelden, zoals een plas of een ruit, staan geen sterren en is de lucht zo licht als eerst.
- De snelheid is alleen op een Mac gemeten, niet op een telefoon.
