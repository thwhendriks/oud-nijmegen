# Geschilderde lambrisering in de vestibule

De plint en de dekking volgen de bestaande maten van de wandpijlers. Het wandvlak, de kozijnen
en de dorpels blijven op hun plaats. De uitgewerkte tegel is een eigen tekening.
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
noemt Makkum, een gekroonde W, het zinnebeeld van de stoomdienst en een oranjeappel. Het wiel
met vleugels is op de latere baliefoto te zien. Op F65729 is op de wang de W te onderscheiden.
De ronde tekens op F65731 zijn hier ingevuld als oranjeappels. De exacte volgorde van de
emblemen, de kleine details van de kroon, vrucht en bladeren, het glazuur en de kleuren zijn
interpretaties. Het gedempte groen, roomwit en oker zijn aan de eerdere modeltegels ontleend.

De [werktekening](beschildering.svg) bevat acht bij acht tegelmaten. Vanuit de gebouwmap maakt
`node three/gereedschap/makkum.mjs` met de bestaande afhankelijkheden de naadloze kleurkaart,
de kaart met twee normaalcomponenten en ruwheid, en `tegel.json`. De randen, de tussenliggende
voeg en kleine variaties in plaatsing en glans volgen uit vaste rekenregels. De kaarten worden in
Blender en de volledige kijker uit dezelfde bestanden gelezen. De oorsprong van het geschilderde
veld ligt in het model op 0,904 m boven het nulpunt.
