# Geschilderde lambrisering in de vestibule

De plint en de dekking volgen de bestaande maten van de wandpijlers. Het wandvlak, de kozijnen
en de dorpels blijven op hun plaats. De tegel heeft een eigen werktekening met overgetrokken contouren.
De eindjaren dertig zijn het uitgangspunt. De vroege foto's bepalen de verdeling op de wand.
De latere detailopname helpt bij de penseelstreken en het glazuur.

## Hoe de maat is gevonden

De kleine lichte en donkere vlekken keren in de lengte en in de hoogte terug.
Per uitsnede zijn de gemiddelde helderheid van elke rij en kolom weggehaald om een lichtverloop
of stijl minder te laten meetellen. De herhaling is bepaald uit de hoogste overeenkomst tussen het
beeld en een verticaal verschoven kopie rond de op het oog getelde stap. De verhouding tussen de
veldhoogte en de stap blijft ook bij een schuine opname bruikbaar op een smal stuk van de muur.

| RAN | x en y in de scan, vanaf linksboven | hoogte in px | stap in px | aantal |
|---|---|---:|---:|---:|
| F65731 | 3037–3125, 2250–2476 | 226 | 55,83 | 4,05 |
| F65731, kopwand | 1273–1436, 2164–2247 | 83 | 20,16 | 4,12 |
| F65729 | 1628–1730, 2097–2282 | 185 | 46,15 | 4,01 |
| F65730 | 856–925, 1753–1891 | 138 | 34,26 | 4,03 |
| F33161 | 2084–2170, 2118–2340 | 222 | 56,55 | 3,93 |
| F33161, onder het raam | 1707–2070, 2232–2337 | 105 | 54,09 | 1,94 |

De motieven vormen vier dubbele rijen. Onder het raam aan het plein staan er twee.
De voeg is recht. De bladranden vormen de ruiten. Dit is goed te zien aan de linkerzijde
van [HUA 172199 uit 1941](https://hetutrechtsarchief.nl/beeldmateriaal/detail/ff433b1f-5688-59fa-e053-8f04000a0542)
in [het detail naast de balie](https://images.memorix.nl/utr/iiif/6006b3af-11b7-5285-5666-89e3f96e2e91/0,1990,400,1360/full/0/default.jpg).
Op de glimmende kanten liggen de voegen op circa 145 pixels van elkaar. De grote bloemen keren
om de circa 290 pixels terug. Bovenin is ongeveer een halve bloem zichtbaar.

Boven de plint van 25 cm blijven tot de bovenkant op 1,42 m achtereenvolgens een lichte bies
van 14 mm, het patroon van 1047 mm, een tweede bies, een vlakke strook van 45 mm en een lijst
van 50 mm. Dat geeft een rekenmaat van 130,875 mm per tegel inclusief voeg, historisch circa 13 cm.
Het kleine verschil tot de raamplaat is aan de stenen strook toegevoegd. De randvorm volgt het
lichtstreepje en de afgeronde beëindiging op HUA 172199. Het precieze profiel is geschat.

## Motieven en materiaal

Het [Algemeen Handelsblad van 8 augustus 1894](https://resolver.kb.nl/resolve?urn=ddd:010147448:mpeg21:a0009)
noemt Makkum, een gekroonde W, het zinnebeeld van de stoomdienst en een oranjeappel. Op F65729 is op de wang de W te onderscheiden.
De plaatsing van de emblemen, de kleine details van de kroon, vrucht en bladeren, het glazuur
en de kleuren blijven interpretaties. De donkere vlek bij de balie kan een leeuw voorstellen.
Het ronde teken met de puntige uitloper kan een wiel zijn. Zie de afweging hieronder.

De [werktekening](beschildering.svg) bevat acht bij acht tegelmaten. Vanuit de gebouwmap maakt
`node three/gereedschap/makkum.mjs` met de bestaande afhankelijkheden de naadloze kleurkaart,
de kaart met twee normaalcomponenten en ruwheid, en `tegel.json`. De randen, de tussenliggende
voeg en kleine variaties in plaatsing en glans volgen uit vaste rekenregels. De kaarten worden in
Blender en de volledige kijker uit dezelfde bestanden gelezen. De oorsprong van het geschilderde
veld ligt in het model op 0,904 m boven het nulpunt.

## Doorgaand patroon uit de contouren

De vergroting van HUA 172199 uit 1941 met ChatGPT Images is gebruikt als leeshulp.
De helderheidsgrenzen op die vergroting zijn als gesloten vectorpaden overgetrokken.
De vormen in de vergroting kunnen afwijken van de werkelijke schildering.
De archieffoto en de vergroting zijn geen onderdeel van de kleurkaart.

De bloem, twee paren kelken, dubbele schildlijnen, de onzekere figuur en het ronde teken
zijn losgemaakt van de voegen en glansstrepen. Kleine ruiseilandjes zijn weggelaten.
Waar de afsluitlijst een vorm aan de rand afdekte, is de tegenoverliggende zijde gebruikt.
De wisselende streekbreedte, ongelijke lobben en lichte openingen binnen de vormen blijven
zichtbaar in de vectorlagen. De W en oranjeappel zijn bewerkingen van de eerdere tekening.
De ondergrond is gebroken wit (#f2f0e5), met donkergroen en spaarzaam oker. De glazuurkaart
en kleine verschillen tussen de tegels worden door de bestaande generator gemaakt.

Per veld van acht bij acht tegelmaten staan zestien bloemharten en zestien schilden.
De kelken volgen de diagonale verdeling uit de zaalopnamen. De figuur uit de baliefoto staat
op twee van de zestien schilden. De twee schilden recht boven elkaar uit diezelfde opname
zijn als aparte variant getoetst. In de zeven overzichtsvakken schelen beide verdelingen
gemiddeld 0,002 in correlatie. De balie geeft onvoldoende grond om deze afwijkende schikking
overal te herhalen. De regelmatige diagonalen zijn daarom behouden.

Dezelfde acht uitsneden als bij de tweede fototoets geven de volgende correlaties voor het
licht en donker in de tekeningen, bij een vaste plaatsing en dezelfde vervaging. Een hogere
waarde wijst op een betere overeenkomst van het patroon, zonder uitspraak over kleur of herkomst.

| Uitsnede | Eerdere tekening | Opgeschoonde contouren |
|---|---:|---:|
| F33161 raam | 0,566 | 0,579 |
| F33161 pijler | 0,471 | 0,497 |
| F65731 kopwand | 0,648 | 0,645 |
| F65731 tweede deel | 0,461 | 0,458 |
| F65731 zijwand | 0,584 | 0,607 |
| F65729 wang | 0,528 | 0,564 |
| F65730 perron | 0,652 | 0,698 |
| HUA 172199 balie | 0,269 | 0,440 |
| Gemiddeld | 0,522 | 0,561 |

De grootste verbetering zit bij de balie, die tevens de vormbron is. De twee delen van de
kopwand scoren iets lager. Bij de afzonderlijke toets van de gerenderde 3D-wand op F33161
blijft de overeenkomst nagenoeg gelijk. Onder het raam gaat de correlatie van 0,5447 naar
0,5454 en op de pijler van 0,5334 naar 0,5353. De projectie en werkwijze staan onderaan.

## Voorgaande proeven met de foto's

Bij de eerste vergelijking was de donkere omlijsting van de ster te zwaar. De gewijzigde
tekening houdt het schild lichter en maakt het onderscheid tussen bladparen, vruchtvormen en
bloemhart duidelijker. Bij dezelfde meetpunten komt de verdeling van licht en donker in acht
uitsneden dichter bij de foto. Dat is een hulp bij het tekenen. Dezelfde opnamen zijn gebruikt
bij het ontwerp en bewijzen de kleuren en de volgorde van de schilden niet.

**Pleinraam.** Op [F33161](https://hdl.handle.net/21.12122/201178) liggen twee afgelezen punten
van de dorpel bij (1703, 2188) en (2071, 2195). De plintkop ligt bij (1704, 2338) en (2072, 2346).
Projecteer de rechthoek van 1,68 × 0,75 m tussen deze vier punten. Het geschilderde vlak ligt
tussen 0,014 en 0,5375 m boven de plintkop. De onderlinge afstand van de rozetten volgt nu
uit de modelmaat, zonder ze afzonderlijk uit te lijnen. Dat geeft midden onder het raam 57,4 px
horizontaal tegen circa 57,1 px op de foto. Midden boven ligt de beschildering bij y 2234,1 in
plaats van 2231,5. Midden onder is het verschil minder dan een pixel. Het aflezen van de wat
wazige rand en het uitsteeksel van de dorpel beïnvloeden deze uitkomst. De tegelmaat is behouden.

**Balie.** In de uitsnede van HUA 172199 uit 1941 staan twee stervormige schilden boven
elkaar. Naast het bloemhart ligt een rond teken met een puntige uitloper links (circa 237, 492).
De dubbele rand, het donkere hart en de op spaken lijkende lijnen passen bij een wiel. De lichte
vakjes doen ook aan een doorgesneden citrusvrucht denken. Het donkere teken erboven
(circa 238, 352) kan een klimmende leeuw voorstellen. De foto laat de kop, poten en staart
onvoldoende scherp zien om een bepaald wapen te identificeren. Het krantenverslag noemt
geen leeuw op de tegels. Er is een aparte proef van deze schikking bij het inlichtingenbureau.
Voor een herhaling door de hele hal in de jaren dertig is geen aanwijzing gevonden.

## Tweede fototoets van de 3D-wand vóór het overtrekken

De drie blaadjes in de hoeken en de openingen tussen de sprieten naast de knop volgen het detail van het
inlichtingenbureau. Waar bronnen verschillen, wegen de eerdere zaalopnamen zwaarder voor
het doorgaande patroon. De lichte baan tussen bloem en sterschild blijft op grotere afstand
zichtbaar. Bij dezelfde acht uitsneden en meetpunten is de gemiddelde correlatie van de
lichtverdeling in de tekening gestegen van 0,260 naar 0,522. De opnamen zijn ook gebruikt bij
het ontwerpen. Deze vergelijking is geen onafhankelijke datering of kleurmeting.

De werkwijze uit het onderzoek naar de ornamenten is hier op het schilderwerk toegepast.
Een beeldstudie met ChatGPT Images hielp om de openingen naast de knop en de rondgaande
bogen te onderscheiden. De zijblaadjes zijn losser getekend na controle op HUA 172199.
De zwaardere dubbele boog verminderde de overeenkomst met de eerdere overzichtsfoto’s.
F33161 en F65730 waren buiten de beeldopdracht gehouden. De plaatsing van het wiel op
de kaart week af van de baliefoto. Er zijn geen beeldpixels of maten van de gegenereerde
kaart in de textuur of in de metingen gebruikt.

**Strook rechts van het raam op F33161.** Op de foto ligt de hoek van de nis bij x 2083.
Het bovenste schild staat rond x 2115–2116. De randen van de voorste strook zijn voor de
vorige en nieuwe render op dezelfde punten vastgezet. Boven bij de lijst zijn dat (2083, 2096)
en (2181, 2097), bij de plint (2083, 2347) en (2182, 2349). De zijkant van de liseen ligt in
het model op x −8,42 m, de nishoek op −7,975 m. De hele strook tot de deur loopt achter
de liseen door. De hoek ligt op y 1,1468 m. Het terugliggende vlak onder het raam heeft
y 1,0288 m. De standaardcoördinaat x + y bracht het eerste schild op 63 mm van de hoek.
De foto geeft circa 148 mm. Op alleen dit hoge vlak is de horizontale textuurcoördinaat
daarom met 85 mm vergroot. De schatting heeft een onzekerheid van enkele fotopixels.
De raamnis, plint en afstanden tussen de rozetten zijn ongewijzigd.

De projectie van de twee 3D-opnamen geeft voor het eerste schild eerst x 2097 en nu
x 2116. Op het beeldvak x 2091–2169, y 2124–2339 gaat de patrooncorrelatie van
-0,067 naar 0,533. Voor het raamvak x 1710–2065, y 2239–2332 gaat die van
0,320 naar 0,545. Voor beide renders zijn de pixelwaarden over een fotopixel gemiddeld,
vervaagd met een standaardafwijking van 2,25 pixels, en per rij en kolom gecorrigeerd voor
lichtverloop. Grote afwijkingen tellen tot twee standaardafwijkingen mee. De linker- en
bovenranden horen bij het meetvak, de rechter- en onderranden vallen erbuiten.
