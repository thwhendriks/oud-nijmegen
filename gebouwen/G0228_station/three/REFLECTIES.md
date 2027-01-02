# Reflecties in de volledige stationskijker

Een ruit moet ook de boom achter je kunnen laten zien. Als je dichterbij komt, moet die boom ten opzichte van de spijlen verschuiven. Bij een plas hoort de voet van de lantaarn op de grond te blijven en mag de lamp zelf in een lange, onrustige streep veranderen. Dit zijn de eerste controles bij iedere wijziging van de kijker. Kijk ook naar wat er na het stoppen gebeurt.

De volledige kijker draait op WebGPU met eigen WGSL. Dit document hoort bij die kijker in `web/volledig`. De eenvoudige kijker heeft een andere renderer.

## Een materiaal toevoegen

1. Kies het materiaal op basis van wat het is. Hergebruik bij helder getrokken glas de materiaalnaam `glas` of `ruit`. Voeg een nieuwe glassoort met zijn exacte materiaalnaam toe aan `[glas].materialen` in `three/instellingen.toml`. De export in `bouwlib/three_uitvoer.py` maakt hiervan een groep met `soort = glas`. Een naam die alleen het woord glas bevat is onvoldoende.
2. Geef de ruit een vlak met een consistente normaal en de juiste maat. Draai het gebouw gerust. Houd kozijn, stopverf en spijlen apart van het glas. Gebruik één zichtbaar vlak voor een dunne ruit. Controleer bij dikke panelen de twee zijden. Twee bijna samenvallende ruiten kunnen het patroon verdubbelen.
3. De standaardwaarden staan in [reflecties.js](web/volledig/reflecties.js). Voor een afwijkende afwerking voeg je **één** ingang toe onder `PROFIEL.glas` of `PROFIEL.vast`. Een kleurkaart bevat geen ingeschilderde hooglichten of lucht. Dezelfde optiek geldt dan voor het stationsgebouw, de tramhalte en alle volgende gebouwen. Geef nooit een asset een eigen spiegelcamera.
4. Gebruik bij het bestaande loodpatroon `lood: true` en leg de UV-laag `Ruit` of het hoekattribuut `Patroon` aan. [delen.mjs](gereedschap/delen.mjs) en [motor.js](web/volledig/motor.js) gebruiken hetzelfde profiel om de UV's te bewaren en de patroontextuur te kiezen. Een ander motief vereist ook een nieuwe patroonbron. Bij een andere UV-indeling opnieuw inpakken.
5. Voor een vast materiaal komen basiskleur, metaalfractie, ruwheid en eventueel de normaalkaart uit de bestaande materiaalexport. Gebruik de metaalfractie alleen voor blootliggend metaal. Verf en lak hebben een eigen buitenlaag. Behoud de basiskleur ook voor volledig metaal. Een oude, uitsluitend diffuse kaart die naar zwart is omgerekend bevat die informatie niet meer.
6. Controleer de nieuwe versie met onderstaande toetsen en loop vanaf beide kanten langs het materiaal. Bekijk een raam ook van binnenuit. Bij een nieuw gebouw vraagt de keuze van binnenruimte een aparte controle.

| Oppervlak | Instelling voor de maker | Gevolg in de kijker |
| --- | --- | --- |
| Gewone ruit | standaard, eventueel `golf: 0.001` | eigen spiegelrichting per punt, lokale vervorming |
| Loket, portaal | bestaande profielen `glas_loket`, `portaalglas` | correctie voor dikte, andere golving |
| Glas in lood | `glas_lood`, bestaand `matglas` | UV-patroon en loodlijnen blijven afzonderlijk zichtbaar |
| Nieuw diffuus glas | bijvoorbeeld `{ ruw: 0.32, door: 0.4, strooi: 0.16, golf: 0 }` | zachte omgevingsreflectie zonder eigen scherpe opname |
| Droge tegel of gelakt hout | ruwheid uit de kaart, eventueel `{ ior: 1.5, nat: false }` | brede of smalle glans volgens de kaart, geen waterfilm |
| Kassei, trottoir, perron | bestaande plassenkaart in `licht.nat` en buitenzone | regen, droging, kringen en spiegeling op zichtbaar nat oppervlak |
| Vijver | `vijverwater` of `{ water: true }` op een horizontaal vlak | permanente waterspiegel, ook tijdens droogte |
| Rail, brons, ijzer | kleur en metaalfractie van de ondergrond, ruwheid van het oppervlak | gekleurde reflectie uit de plaatselijke omgeving |

Nieuwe bestrating kan al een dunne waterfilm krijgen. Voor diepe plassen is ook de kaart met de lokale verdeling nodig. Neem het materiaal op in `NAT` bij de export en controleer de generatie van de kaart en `licht.nat`. Een intact dak of binnenzone hoort de bestrating droog te houden. Een vijver heeft geen plassenkaart nodig.

`oppervlak(info, materiaal)` accepteert ook `materiaal.reflectie` uit een aangeleverd manifest. De bestaande Blender-export voegt dat optionele veld niet zelf toe. Gebruik in dit project het centrale profiel en bewerk geen gebouwde JSON. Bij glas liggen `door`, `strooi` en `ruw` tussen 0 en 1, `golf` tussen 0 en 0,05, `dikte` en `lood` zijn booleans. De brekingsindex `ior` ligt tussen 1 en 3. De speciale schakelaars voor kaplicht en tweede beglazing blijven intern. De gewone ruwheid in oude glasexports is vaak 0,6 en is geen betrouwbare meting van de buitenkant.

## Hoe de kijker een spiegelbeeld kiest

**Materiaal en licht.** De reflectie bij loodrechte inval per grensvlak volgt uit `F0 = ((ior - 1) / (ior + 1))²`. Dat geeft circa 3,50% bij dit getrokken glas, 2,04% voor water en standaard 4% voor een droog diëlektricum. Bij schuin kijken neemt de bijdrage toe. De glasberekening combineert beide grensvlakken, doorzicht en verstrooiing. In een volle plas ligt de waterlaag boven het materiaal. Bestaande GGX-belichting, de lokale horizon, contactschaduw, zon, mist en lichtkaarten blijven in gebruik. Een lamp die al in de vloeropname zit krijgt geen tweede volledige glans.

**Vlak glas.** [rondkijk.js](web/volledig/rondkijk.js) groepeert zichtbare geometrie in gedeelde vlakken. Schermoppervlak, kijkas, richting, verplaatsing en zichtbaarheid bepalen de volgorde. Maximaal vier actieve vlakken delen zes lagen, inclusief vorige beelden. Twee dieptecorrecties verplaatsen de reflectie met de echte kijker mee. Binnen drie meter gebruikt de spiegel bij een zijstap het huidige oog. De uitsnede kan wel vooruitkijken. Nabije vlakken krijgen tijdens het lopen extra gewicht. Bij stoppen krijgt de resterende overgang meer tijd, met behoud van het al getoonde aandeel. In overlappende delen mengen we op de vierkantswortel van de lineaire kleur om een plotselinge lichtflits te beperken. Bij elk bijgewerkt vlak ontstaan maximaal drie kleinere kleurbeelden. De breedte van de lichtbundel hangt af van ruwheid, uitsnede, kijkhoek, pixelgrootte en afstand achter de ruit. De dieptetoets gebruikt altijd het scherpste beeld. Aan onzekere randen weegt de minder vervaagde kleur zwaarder.

**Rest van de omgeving.** Tussen effectieve ruwheid 0,14 en 0,20 neemt de scherpe bijdrage geleidelijk af. Dichtbij zoekt dwars glas in een ontbrekend stukje ook in het vorige scherm. Die aanvulling dooft uit tussen 1,75 en 5 m. De omgevingskaarten vullen de rest aan. [ruimten.js](web/volledig/ruimten.js) vernieuwt perron, tunnel, helling, spoor en middenperron per kubuszijde. De bestaande kaarten voor plein en hal blijven belangrijk. Ruwe en gebogen materialen gebruiken een gefilterde omgeving. Ze kunnen een voorwerp achter de kijker dus benaderen zonder een exacte positie per beeldpunt te garanderen. Ook spiegelingen van spiegelingen zijn begrensd.

**Glas op het plein.** [plaatselijk.js](web/volledig/plaatselijk.js) kiest uit de zichtbare, bijna verticale glasvlakken op het plein (z vanaf 5 m) een ruit binnen 14 m. De keuze volgt onder meer beeldoppervlak, afstand en ligging ten opzichte van het beeldmidden. Bij gelijkwaardige kandidaten houdt de huidige ruit voorrang. De grootste zichtbare driehoek levert het richtpunt. Het opnamepunt ligt aan de kant van de kijker, op hoogstens 35 cm voor het glas. Hiervoor hoeft de maker geen gebouwnaam of extra camera op te geven.

Na 145 ms stabiele keuze en bij voldoende ruimte in het rekenbudget maakt de kijker één verplaatsbare kaart. De zes zijden en zes filterstappen delen de wachtrij en wissellaag van de bestaande ruimten. Een nieuwe glasopname gaat voor. Alleen een complete kaart mag invloeien. De kaart krijgt 260 ms om op te komen. De bijdrage neemt af tussen 1,3 en 3,2 m van de opnameplek, bij een verkeerde kijkrichting, bij sterk veranderd licht en bij ruwheid boven 0,25. Ook glad beslag in de buurt kan de kaart gebruiken. Een vlakopname met goede dekking blijft leidend. Reken voor de ene extra laag met zes zijden van 256 × 256 en zes mipniveaus circa 2 MiB bij vier bytes per texel of 4 MiB bij acht bytes. Elke extra ruit deelt dit budget.

**Water.** [waterpeil.js](web/volledig/waterpeil.js) krijgt op de bestaande lichtmeting van 48 × 32 punten de diepte van zichtbare natte fragmenten mee. De shader bewaart de dichtstbijzijnde treffer en vergelijkt die met de uiteindelijke scènediepte. Een muur vóór de plas telt dus mee als afdekking. Elk vierde beeld en bij sprongen wordt gemeten als een leesbuffer vrij is. Terugprojectie met de bijbehorende camera levert de hoogte op centimeters. Drie meetpunten starten een opname, twee kunnen hem behouden. Bij een wisseling vloeit het oude beeld in 0,18 s uit via de omgeving. De kijker deelt één horizontale opname. Op verschillende peilen tegelijk is het dominante vlak het nauwkeurigst. Kleine, sterk hellende of afgedekte plassen kunnen uitsluitend de omgeving zien.

**Tijd en weer.** De bewaarde lichtstand bevat zonrichting, directe en indirecte RGB-waarden, mist en natheid. Een veranderende kleur of draaiende zon kan daarmee ook bij gelijke helderheid tot een nieuwe opname leiden. Een grote verandering wist de geschiedenis van het water. Het verversen kost meerdere beelden, vooral bij de kubuskaarten.

## Het aantal vlakken zelf kiezen, en meten wat dat doet

Open de regel met beelden per seconde. Onder Scherpte staat **Glasreflecties**: Automatisch, of een vaste grens van 0 tot en met 4. De keuze geldt meteen, zonder herladen, en elke sessie begint weer op Automatisch. De grens staat in `motor.glasgrens`. De planner leest hem bij het volgende beeld en laat vlakken die te veel zijn in 0,26 s uitvloeien. Bij 0 komen er geen vlakopnamen meer. De omgevingskaarten, het doorzicht, het water, de vloer en het zoeken in het vorige scherm gaan gewoon door.

Met **Toon meetwaarden** blijft er een regel in beeld, ook met het menu dicht.

| In de regel | Hoe het geteld wordt ([glasgrens.js](web/volledig/glasgrens.js), [glasproef.js](web/volledig/glasproef.js)) |
| --- | --- |
| Glasvlakken, bijvoorbeeld 3 / 4 +1 | Verschillende opnamen met gewicht, voor glas dat in beeld is, en de grens van de planner. +1 is een vlak dat nog uitvloeit. Een opname voor een ruit net naast het beeld telt niet als actief en staat in de zin eronder |
| Vernieuwd/s | Beelden waarin echt een vlak is opgenomen. Ruiten die delen en de vorige laag tellen niet dubbel |
| Beelden/s en P95 | Tussenpozen tussen getekende beelden, in een venster van vijf seconden. Het begint opnieuw na een wissel, en tussen lopen en stilstaan. Bij stilstand tekent de kijker met opzet minder |
| Scherpte | De interne maat van het beeld |

**Vergelijk hier** speelt dezelfde beweging vier keer af: A, B, B, A, met 3 s aanloop en 10 s meten. De camera volgt de tijd en niet het aantal beelden. Vooraf loopt de kijker de route één keer na, zodat alles binnen is. Daarna staan scherpte, weer en klok stil en wordt er niets meer bijgeladen: in alle vier de ritten is het detail precies gelijk. Een rit waarin de scherpte wisselt, toch nog iets laadt of de pagina uit beeld is, telt niet en gaat over, hoogstens drie keer. Het percentiel komt uit alle tussenpozen van beide ritten samen. Lees de uitslag in deze volgorde, zoals `oordeel` in glasproef.js:

1. Deed er geen extra vlak mee, dan zegt de uitslag niets over de kosten. De kaart wijst een drukkere kijkrichting aan.
2. Houden beide standen het tempo van het scherm bij (minstens 97% van de beelden), dan is onbekend hoeveel ruimte de videokaart nog heeft.
3. Wijzen de paren A-B en B-A niet dezelfde kant op, of scheelt het minder dan 1 ms, dan is er geen eenduidig verschil.
4. Pas daarna is B min A een verschil in beeldtijd.

In Safari rondt de klok af op hele milliseconden, en komt een beeld soms 4 ms vroeger of later. De P95 staat daar dan rond 20 ms, terwijl er geen beeld gemist is. "Later dan 16,7 ms" telt daarom alleen beelden die minstens één beurt van het scherm na die grens kwamen.

Een ander spiegelbeeld in de ruit blijkt niet uit de teller. Controleer details altijd in het eindbeeld, met `gereedschap/glasproef.mjs`. Met `motor=webkit` draait die proef in WebKit, de motor van Safari. Die hoort bij macOS en heeft WebGPU ([webkit.mjs](gereedschap/webkit.mjs)). Dat laat zien of de shaders en de bediening er werken. Het zegt niets over de snelheid of het geheugen van een iPad.

### Wanneer kan een ruit een opname lenen?

Ruiten die evenwijdig en vlak achter elkaar liggen, zoals een portaal en de etalage ernaast, delen één opname. Gemeten op 1 januari 2027 met `glasproef.mjs verdeling`, in Chromium met WebGPU op de Mac, 1280 × 720, telefoonprofiel. Per paar: de ruit met een eigen opname, met de geleende opname en zonder opname. De fout is het verschil met de eigen opname, als deel van de fout zonder opname.

| Geleend van een vlak dat... | Verwachte verschuiving | Fout |
| --- | --- | --- |
| ervoor ligt | tot 24 beeldpunten | 3 tot 18% |
| ervoor ligt | 27 tot 45 beeldpunten | 10 tot 77%, wisselend per plek |
| ervoor ligt | vanaf 48 beeldpunten | 73 tot 107%: niets meer waard |
| erachter ligt | ongeveer 8 beeldpunten | 68% |
| erachter ligt | vanaf 16 beeldpunten | 92 tot 350%: vaak slechter dan geen opname, want de gevel zelf staat in beeld |

De verwachte verschuiving is `2 × diepte × sin(hoek) × beeldpunten per radiaal / (afstand tot het glas + 3 m)`, voor een voorwerp op 3 m voor de ruit.

**In een schuine gevel werkt lenen in versie 7 niet.** De planner rekent erop, maar de shader wijst het af. De normaal van een hoekpunt is opgeslagen in twee keer acht bits en zit bij een schuine gevel tot 0,45° naast het vlak. Bij het tramhuisje is dat 0,31°, en `glasbeeld` kort de marge al vanaf 0,26°. Van de 64 cm blijft 38 cm over, en het portaal ligt 60 cm verder. Zo'n ruit toont alleen het omgevingsbeeld, terwijl de planner haar als bediend beschouwt. Daarom verdween de meetstaaf op 4 m, en de boom achter de bezoeker ook. Een vierde vlak verandert daar niets aan. Een controle met de exacte normaal ziet deze fout niet.

Onder Glasreflecties staat **Verdeling van de vlakken**. *Zoals nu* is versie 7. *Nieuw (proef)* is [glasverdeling.js](web/volledig/glasverdeling.js). Na een wissel maakt de kijker alle opnamen opnieuw, net als na een sprong: anders kan een opname van de vorige verdeling blijven staan en zie je geen verschil. Lenen werkt daar ook in een schuine gevel (bit 6 in `stand.x`), met een eigen marge naar voren en naar achteren. De keuze van de vlakken weegt de verwachte fout van lenen af tegen wat een andere ruit verliest. Het aantal vlakken blijft gelijk, en delen gaat nooit verder dan in versie 7. `HERSTEL` in hetzelfde bestand is de keuze van versie 7 met alleen het herstelde lenen, om de twee uit elkaar te houden.

Hoe ver zit het glas van het ideaal af, waarin elke ruit in beeld een eigen opname heeft? Zie je de ene ruit door de andere, dan hebben ze er in het ideaal tegelijk een. 100% is hetzelfde beeld zonder vlakopnamen (`glasproef.mjs winst`, 2 januari 2027, stilstaand, de zes grootste ruiten per plek, drie vlakken tenzij anders vermeld).

| Plek | Zoals nu | Zoals nu, vier vlakken | Nieuw | Nieuw, vier vlakken |
| --- | ---: | ---: | ---: | ---: |
| Tramhuisje, 1,5 m | 12% | 11% | 12% | 12% |
| Tramhuisje, 4 m | 34% | 35% | 29% | 9% |
| Tramhuisje, 8 m | 36% | 35% | 29% | 26% |
| Tramhuisje, 12 m | 27% | 20% | 16% | 10% |
| Tramhuisje, 16 m | 12% | 13% | 10% | 13% |
| Tramhuisje, opzij | 59% | 59% | 8% | 7% |
| Perron | 3% | 3% | 3% | 3% |
| Langs de perrongevel | 5% | 3% | 5% | 3% |
| Plein | 74% | 74% | 80% | 80% |
| Hal | 34% | 19% | 36% | 36% |

De winst zit bij schuine gevels, en is het grootst samen met een vierde vlak. Op het plein is de nieuwe verdeling in getallen iets slechter. In de hal geeft hij het vierde vlak aan een andere kleine ruit, die niet bij de zes grootste hoort. In de beelden is op beide plekken geen verschil te zien.

**Waarom het plein ver van het ideaal zit.** In rust houdt de planner daar twee van de drie vlakken klaar voor ruiten aan de rand en naast het beeld (`zijruiten`). Dat is met opzet, zie [#339](https://github.com/thwhendriks/oud-nijmegen/issues/339): wie snel naar links draait ziet de boom dan al in de eerste smalle ruit van het tramhuisje. Voor de gevel in beeld blijft één vlak over. Beide verdelingen doen dit zo.

**Welke ruit verliest haar plek?** Met evenveel vlakken gaat de winst van de ene ruit ten koste van een andere. Elke ruit kreeg daarom om de beurt een meetstaaf op 3 m, geteld in het eindbeeld (`glasproef.mjs ruiten`). Bij het tramhuisje, op 4 m en opzij, zijn er negen ruiten waarin de staaf bij een eigen opname te zien is.

| Verdeling | Ruiten met de staaf | Deel van dat glas |
| --- | ---: | ---: |
| Zoals nu, 3 vlakken | 6 van 9 | 66% |
| Zoals nu, 4 vlakken | 6 van 9 | 66% |
| Nieuw, 3 vlakken | 6 van 9 | 90% |
| Nieuw, 4 vlakken | 8 van 9 | 98% |

De nieuwe verdeling geeft de etalage haar spiegelbeeld terug. Met drie vlakken verliest de smalle zijruit van het portaal daarvoor het hare, en krijgt een lichte streep uit de omgevingskaart. Met vier vlakken hebben ze het allebei. In de verdeling van nu gaat het vierde vlak hier naar een ruit die er weinig aan heeft, want de planner denkt dat de etalage al bediend is. De negende ruit zit in het station, 21 m verderop, en krijgt in geen enkele verdeling een plek.

### Wat zes vlakken zou vragen

Nagerekend in de code, niet gemeten. Het menu biedt ze daarom niet aan.

| Onderdeel | Nu, met 4 | Met 6 |
| --- | --- | --- |
| Shader en buffers | `SPIEGELS = 4`, 504 getallen in `Beeld` | 584 getallen. De lus in `glasbeeld` gaat van 4 naar 6 vlakken, met per vlak tot 8 keer lezen tijdens een overgang |
| Lagen | 6: vier vlakken en twee die uitvloeien | 8. Dat past net: `stand.x` bewaart elke laag in drie bits |
| Geheugen, telefoonprofiel (ook een iPad van 11 inch) | 15,9 MiB | 21,2 MiB |
| Geheugen, computerprofiel (ook een iPad van 12,9 inch) | 35,8 MiB | 47,7 MiB |
| Verversen | hoogstens één vlak per beeld, om de 2 tot 4 beelden | elk vlak komt pas na 12 tot 24 beelden weer aan de beurt. Bij wandelen is het oog dan 0,6 tot 1,3 m verder. Een opname vervaagt vanaf ongeveer 1 m en is bij 2,2 m weg, vlak bij het glas al eerder |

Het geheugen is dus niet het grootste bezwaar. Zes vlakken helpen vooral wie stilstaat. Voor lopen moet eerst de planner vaker dan eens per beeld kunnen opnemen, en dat kost wel rekentijd.

## Rekentijd en controles

Streef op deze Mac naar 60 beelden per seconde tijdens het lopen met de bestaande kijkinstellingen. Houd als eerste grens voor het gemeten GPU-venster op de gezamenlijke route een 95e percentiel van 16,7 ms aan. Noteer daarnaast de traagste afzonderlijke route, aantallen boven 25 ms en het verschil met dezelfde route op de basisversie. Het venster is een asynchrone indicatie van GPU-werk inclusief de gemeten extra opnamen en schaduw. CPU, modelkeuze, delen van de luchtberekening en presentatie vallen er geheel of gedeeltelijk buiten. Zonder GPU-tijdvragen blijven schaal en vaste limieten beschikbaar.

Per beeld wordt maximaal één nieuw glasvlak getekend. Bij ruimte en beweging kan dat iedere twee beelden, onder druk doorgaans iedere vier. Kleine projecties krijgen een kleinere uitsnede. De lagen zelf blijven gereserveerd. De extra kleurtrappen kosten ongeveer een derde bovenop het bestaande glasgeheugen. Het water voegt 6 KiB per meetbuffer toe. Bij meer dan 11 ms afgevlakte GPU-tijd kan één wateropname bij een kleine beweging één beeld langer mee, maximaal 45 ms. Als minder dan 3% van de meetpunten water laat zien, mag dit tot twee beelden, samen hoogstens 56 ms vanaf de opname, ook bij lagere belasting. Vanaf 4,5% vervalt die uitzondering. Alle peilen tellen mee. De camera, positie en belichting van die opname blijven gekoppeld. Onder druk gaat het maximum van acht naar vier glansmonsters tijdens beweging. Bij een sprong, andere lens, grote draaiing of in rust wordt opnieuw getekend.

Voer vanuit `three/` de lichte controles uit.

```sh
node gereedschap/toets_glas.mjs
node gereedschap/toets_glasgrens.mjs
node gereedschap/toets_glasproef.mjs
node gereedschap/toets_glasverdeling.mjs
node gereedschap/toets_plaatselijk.mjs
node gereedschap/toets_reflecties.mjs
node gereedschap/toets_reflecties.mjs /pad/naar/volledig/data/inhoud.json
```

Vergelijk daarna op dezelfde machine, beeldmaat en schaal, met afwisselende volgorde. Meet beeldkwaliteit apart van snelheid. Controleer de draai bij de oostgevel uit [#339](https://github.com/thwhendriks/oud-nijmegen/issues/339), de eerste zichtbare strook bij het tramhuisje, de vitrage op het perron, de hal, de vijver in zon en regen, een spiegeling bij nacht en het opdrogende plein vanaf meer dan 15 m. Meet 42 beelden na stoppen mee voor de helderheidscontrole. Let op lekkend buitenlicht, verschuivende boomstammen, dubbel getelde lampen en uitdoven van kleine ruiten. Op deze Mac gaan de volledige kijkerproeven via Mac-regie.

## Vergelijking met ander werk

| Onderzoek en broncode | Beslissing voor Nijmegen |
| --- | --- |
| [Filament, materiaalmodel en reflectie](https://google.github.io/filament/main/filament.html) | Gebruik brekingsindex, metaalfractie en ruwheid als invoer. Laat de hoekafhankelijkheid aan de shader. |
| [Three.js, ReflectorNode r188](https://github.com/mrdoob/three.js/blob/r188/src/nodes/utils/ReflectorNode.js) | Gebruik een gespiegeld oog met een snijvlak en gefilterde kleur. Deel de opname tussen ruiten met dezelfde geometrie. |
| [AMD FidelityFX, stochastic screen space reflections](https://gpuopen.com/manuals/fidelityfx_sdk/techniques/stochastic-screen-space-reflections/) | Selecteer zinvolle pixels op grond van ruwheid en zichtbaarheid. Een scherm bevat geen boom achter de camera. Houd de schermtechniek daarom aanvullend. |
| [Godot, ReflectionProbes](https://github.com/godotengine/godot-docs/blob/master/tutorials/3d/global_illumination/reflection_probes.rst) | Kies de kaart per ruimte. Gebruik een begrensde kaart bij kleine bijgebouwen. Een vaste doos voor de open buitenruimte gaf in vier van zes aanzichten een grotere helderheidsfout dan de onverschoven lokale richting. |
| [Unity HDRP, volgorde van reflectiebronnen](https://docs.unity.cn/Packages/com.unity.render-pipelines.high-definition%4015.0/manual/reflection-refraction-hierarchy.html) | Vul ontbrekende dekking aan met de volgende bron. Een treffer op het vlak en een kaart met dezelfde lamp mogen samen geen dubbele lamp opleveren. |

Deze bronnen dienen als technische vergelijking. Er zijn geen externe renderbibliotheken of gekopieerde shaders toegevoegd.

## Grenzen en volgende controle

Controleer bij een nieuwe gezamenlijke export ook met echte deuren en kozijnen het zicht door de telefooncel. Toets beide kanten van de ruit op vreemde lichtinval. De kaart volgt één glasvlak tegelijk en kent geen gesloten binnenruimte van een nieuw gebouw. Meet nabij een stijl naast helderheid de positie van een weerspiegelde boom. Controleer op een fysieke telefoon de beeldtijd en opwarming tijdens lopen en bij plotselinge weerswisselingen. Herhaal de proef met afzonderlijke wateropnamen als er grotere hoogteverschillen of twee beeldvullende wateroppervlakken komen.

## Schaduw en spiegelingen over opeenvolgende beelden

De volledige kijker tekent per beeld hoogstens één van de drie schaduwkaarten. Daarnaast is er plaats voor één scherp glasvlak of één kubuszijde en zo nodig voor het water. Het gewone beeld blijft elke tekenbeurt nodig. [spreiding.js](web/volledig/spreiding.js) bevat de regels voor samenloop. Nieuwe materialen hebben geen eigen planning nodig.

- **Zon en schaduw.** Een ontbrekende kaart of een camera die de dekking verlaat, krijgt direct een beurt. De grens voor de hoek van de zon blijft gelijk. Als bij een bewegende camera en lopende tijd net een wateropname is gemaakt en de afgevlakte GPU-tijd boven 11 ms ligt, mag de zon na vijf beelden aan de beurt komen in plaats van zes. Bij een sprong in de tijd geldt de bestaande directe verversing.
- **Scherp glas.** De eerste opname van een zichtbaar vlak blijft vooraan staan. Bij een interval van vier beelden en hergebruik van een grote waterspiegel mag de glasopname één beeld eerder plaatsvinden. De kijker toetst nog steeds of het vlak moet worden bijgewerkt en of een laag vrij is.
- **Onderhoud.** Alleen een bestaande schaduwprojectie die na het laden of een wijziging opnieuw moet worden getekend kan één beurt wijken voor een glasopname. De oude projectie en diepte blijven dan bij elkaar. De timer begint pas bij werkelijk tekenen. De volgende beurt krijgt onderhoud opnieuw een kans. Dekking en zon blijven voorgaan. Bij lopende tijd of een sprong vervalt deze uitzondering.
- **Omgevingskaarten.** Een kubuszijde kan wijken voor schaduw of een dure wateropname boven 13 ms afgevlakte GPU-tijd. De zes zijden delen maximaal vier extra wachtbeurten. Vanaf 240 ms na de start van de ronde komt er geen extra uitstel bij. Glas kan nog steeds een beurt bezetten. De zes filterstappen hoeven niet op schaduw of water te wachten. Bij een sprong of een lichtverschil van minstens 0,12 tijdens de ronde gaat de omgeving voor. Voor urgente ruimten geldt alleen de hieronder beschreven ruil.
- **Beeldkwaliteit.** De spreiding verandert geen schaduwresolutie, monsterpatroon, materiaal, lichtmodel, maximumleeftijd van water of aantal kaartzijden. Als alle bronnen tegelijk nodig zijn mag een beeld meer kosten.

Deze aanpak sluit aan bij de [tijdverdeling van reflectiekaarten in Unity](https://docs.unity3d.com/ru/current/ScriptReference/Rendering.ReflectionProbeTimeSlicingMode.html). De waarschuwing voor wisselend licht is van belang voor dag en nacht. De [HDRP-documentatie over schaduwkaarten in een cache](https://docs.unity3d.com/cn/Packages/com.unity.render-pipelines.high-definition%4010.4/api/UnityEngine.Rendering.HighDefinition.HDCachedShadowManager.html) onderscheidt ook opnieuw tekenen op verzoek. De drempels in deze kijker komen uit de lokale proeven. Er is geen externe rendercode toegevoegd.

Draai naast de materiaaltoetsen ook `node gereedschap/toets_spreiding.mjs`. Meet in de kijker het GPU-venster op het nummer van het ingediende beeld. De laatst beschikbare tijd kan enkele beelden achterlopen. Controleer de winterhal, een draai bij de luifel, de vijver in regen met lopende tijd en de eerste zichtbare strook van een ruit. Vergelijk bij wijzigingen in de schaduwplanning vaste punten met een verse nabijkaart op elk beeld. Houd die kwaliteitscontrole apart van de snelheidstest.

## Regen, lucht en de meting van water

Houd het bepalen van het dominante waterpeil apart van de kleur. De kleurshader voor een natte steen of vijver mag geen meetbuffer beschrijven, ook niet achter een voorwaarde. Op de Apple GPU kan dat de berekening van afgedekte pixels afdwingen. De extra meetvariant van [vast](web/volledig/shaders.js) gebruikt dezelfde materiaalcode tot en met de ruwheid en de hoeveelheid water. Alle afgeleiden die hij nodig heeft worden vóór de selectie van de meetpunten bepaald. Gebruik bij een nieuw materiaal expliciete gradiënten voor de textuur na die selectie.

[Motor.tekenAlles](web/volledig/motor.js) tekent bij een geplande meting alleen de geselecteerde natte groepen nogmaals, in dezelfde renderpass en zonder kleur of diepte te schrijven. Gebruik voor nieuwe natte materialen de bestaande kenmerken `nat` of `water` van de shader. Houd de dieptecontrole tegen de uiteindelijke scène in Waterpeil. Ook een graspol, muur of voertuig kan het water aan het zicht onttrekken.

Draai `node gereedschap/toets_watermeting.mjs` naast de materiaal- en spreidingstoetsen. Controleer bij een gewijzigde shader ook dezelfde camera met dezelfde wind, lucht, belichting, diepte en vorige beelden op de GPU. Vergelijk de ruwe meetpunten, het zichtbare waterpeil en de uiteindelijke kleur afzonderlijk. Houd de extra tekeningen van de beeldvergelijking buiten de snelheidsproef.

## Schaduwkeuze tijdens een glas- of omgevingsopname

De schaduw en de reflectie lenen dezelfde GPU-lijst. Tussen beide opdrachten kan de processor de GPU laten wachten als hij de blokken voor dezelfde schaduw herhaaldelijk selecteert. [Model.kiesSchaduw](web/volledig/model.js) bepaalt in één doorgang welke van de oorspronkelijke foutgrenzen past. De fout vermenigvuldigt per poging met 1,4. Een blok telt mee vanaf de trede waarop zijn eigen vorm voldoet tot de trede waarop de ouder die vorm vervangt. De wortels volgen hun eigen straalgrens. Tel per trede zowel blokken als hoeken. Kies de eerste passende trede, ook als de aantallen verderop weer toenemen.

De vier tabellen horen bij één model met vaste geometrie en materiaalgrenzen. Bij vervanging van die invoer moet ook het model worden vernieuwd. Zicht, zon, afdekking, verborgen materialen en beschikbare pagina's worden bij iedere nieuwe selectie betrokken. De bestaande regel voor hergebruik bij een langzaam draaiende zon blijft van kracht. De selectiemethode staat los van de planning van glas, water en de omgevingskaarten.

Draai ook `node gereedschap/toets_schaduwlijst.mjs`. Controleer bij wijzigingen op het echte model de originele selectielus naast de nieuwe keuze, met dezelfde geladen pagina's en tekenlimieten. Vergelijk de index van ieder blok en het begin van de bijbehorende hoeklijst. Meet de snelheid apart. Let op de tijd tussen een reflectie en het volgende werk, de totale tijd van de processor, de langste GPU-vensters en het daadwerkelijke interval tussen beelden.

## De middelste schaduwkaart en een urgente omgeving

De kaart van 130 meter omvat vaak veel boomkronen. Houd het volledige blad, de zonrichting, het vaste raster van 2048 bij 2048 en de zachte randen aan. Bij beweging met stilstaande tijd mag de kijker deze kaart vanaf 16% verplaatsing vernieuwen als er na de keuzes voor glas, omgeving en water een vrije beurt overblijft. Ook een filterstap van de omgeving bezet de beurt. Na 18% geldt de gewone verplaatsingsregel. De projectie verandert pas als de bijbehorende diepte ook wordt getekend. Een eerdere beurt verandert de termijn voor het bijwerken van geladen geometrie niet.

Een urgente omgevingskaart kan bij de middelste of verste schaduwkaart één opnamebeurt ruilen met het laatste filter. Dat mag alleen als er al een actuele kaart voor die ruimte bestaat, het lichtverschil met die kaart en de lopende ronde kleiner is dan 0,1 en de ronde nog geen 200 ms loopt. De verplaatsbare kaart bij een raam, de eerste opname, een sprong en lopende tijd zijn uitgesloten. De zes zijden en zes filterstappen blijven in dezelfde volgorde. Alleen de filters van 16 en 8 pixels komen dan samen in de laatste beurt. Glas kan een beurt voor zichzelf vragen. Controleer daarom zowel het aantal beurten als de werkelijke eindtijd en afgebroken rondes.

Draai ook `node gereedschap/toets_middenschaduw.mjs`. Beoordeel schaduwranden onderweg naast een versie die de middelste kaart ieder beeld ververst. Vergelijk bij de kijkerproef het aantal gelijktijdige opnamen, de volledige GPU-vensters en de intervallen tussen schermbeelden. Voorkom dat een onvolledige kubus of een ongebruikte projectie al zichtbaar kan worden.

## Dynamische omgevingskaarten

Gebruik voor een materiaal de bestaande ruwheid en ruimtetoewijzing. Houd glad glas, licht verstrooiend glas en natte steen uit elkaar. Een glad oppervlak leest de scherpe opname. De vijf zachtere niveaus sluiten aan op de ruwheidsverdeling van de kijker. Vlakke weerspiegelingen op glas en water blijven eigen opnamen.

Neem bij distributie ook `web/volledig/kubusfilter.js` mee. De weerlaag maakt één filter voor de lucht en de ruimten. Alleen de lokale GGX-richtingen, gewichten en filterbreedtes zijn vooraf bekend. Iedere kleur komt uit de nieuwe omgevingskaart. De tabel veronderstelt 256 × 256 per zijde, een vast ruwheidsverloop en een blik langs de normaal van de kubus. Bij een andere resolutie of andere materiaalverdeling moeten ook de richtingen en filterbreedtes opnieuw worden bepaald. Het eenmalig inlezen van de vaste kaarten bij het starten houdt zijn eigen filter voor verschillende resoluties.

Houd bij het verkleinen alle zes zijden van de vorige maat leesbaar. Per maat schrijven twee tekenopdrachten elk drie afzonderlijke zijden. Gebruik bij een lokale opname alleen de vrije laag tot alle zes zijden en alle ruwheden klaar zijn. Het mengen van de hal leest de nieuwe kaart en laadt de bestaande doellaag voor de overgang van 400 ms.

Draai ook `node gereedschap/toets_kubusfilter.mjs`. Vergelijk op de GPU dezelfde opname in beide kleurformaten met een fijnere GGX-referentie. Meet ook de randen, de overgang van de hal en het interval tussen schermbeelden. Vergelijk bij wijzigingen zowel stilstaande als versnelde tijd en een lichtsprong.
