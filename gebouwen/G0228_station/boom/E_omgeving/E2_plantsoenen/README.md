# E2 Plantsoenen

*G0228 Station › Omgeving › Plantsoenen* · issue: [#69](https://github.com/thwhendriks/oud-nijmegen/issues/69) · [terug naar de omgeving](../README.md)

## Wat het is

De groene vakken op en rond het plein. Op 959-3201 (1892) "Plantsoen": een groot rechthoekig plantsoen aan
de zuidkant, een driehoekig plantsoen aan de noordkant (nu E3, het noordeiland) en een plantsoen tussen de
twee armen van de Stationsweg. In de jaren dertig: een kleiner zuidplantsoen met populieren, het
middenplantsoen van de Burgemeester van Schaeck Mathonsingel, en een plantsoen met hek voor het Oranje Hotel.

## Tekeningen

| Blad of kaart | Schaal | Wat | Uitsnede |
|---|---|---|---|
| HUA 959-3201 | 1:200 | zuidplantsoen, middenplantsoen Stationsweg; gearceerde randen | x 700-3200, y 2700-4450; x 700-3200, y 4400-5400 |
| Luchtfoto 1936 | 0,2466 m/px | alle plantsoenen van boven | x 680-1880, y 652-1852 |
| Verwoestingskaart 1946 | 1:1250 | zuidplantsoen als vijfhoek, middenplantsoen als afgeronde strook | x 1500-2300, y 1150-2300 |

Meetwaarschuwing 959-3201: 0,93 graden gedraaid; coördinaten gecorrigeerd (formule in [E](../README.md)).

## Foto's

F67796 (1935), KLM 809779 en 161887, GN5834, GN5835, F91508, F45954, L45261, F58050: zie de onderdelen.

## Wat we weten

Zie de onderdelen.

## Waarnemingen

*22-12-2026, bij het bouwen (#69).* X loopt langs de voorgevel, noord is +X. Het plein ligt
aan de oostkant van het gebouw, dus oost is −Y.

- **Van 1892 naar 1935.** Op 959-3201 is het zuidplantsoen een rechthoek van X −90 tot −20 en Y −10 tot −47. Op
  de luchtfoto van 1936 en op 809779 is de hele noordkant weg: het schuine tramspoor loopt daar. Het
  plantsoen is dan een vijfhoek van 41 × 35,5 m. De lange zijden (Y −10,1 en −45,6) liggen nog bijna op de lijn van 1892.
- **Middenplantsoen.** In 1892 begint het op Y −64 en is het circa 26 m breed, recht voor het plein. In de
  jaren dertig ligt de ronde kop op Y −86, is het 23 m breed over de banden en staat de as 8,9° scheef.
- **Oranje Hotel.** Het vak heet in 1892 nog "Bebouwd terrein". De rand van de tuin aan het plein (Y −66,5) ligt op de
  rooilijn van 1892 (Y −67).
- **Geen hagen.** Op 809779, F58063 en GN5834 is om het zuid- en middenplantsoen geen haag te zien. Het gras
  loopt tot het trottoir. In het zuidplantsoen staat alleen op de noordoosthoek een laag wit hekje van
  paaltjes, circa 0,5 m hoog.
- **Hek Oranje Hotel.** GN5835 laat een hoog spijlenhek met boogjes zien. Het staat langs de Stationsplein-
  en singelzijde en aan beide kanten van een gebogen ijzeren poort. Langs het pad staan rozen aan draden
  tussen staken, in de vorm van aaneengesloten driehoeken.
- **Vijver.** Het donkere vlak in het zuidplantsoen heeft een scherpe rand en op beide KLM-foto's dezelfde vorm.
  In het midden staat iets pluimvormigs. Gelezen als vijver met een pluim; een perk met donkere planten kan ook.
- **Populieren.** Vijf in de zuidwesthoek van het zuidplantsoen, aan de kant van het gebouw, volgens hun beeldhoogte op 809779 tussen
  8,8 en 12,4 m hoog.

### Hoe er gemeten is

HUA beeldbank 809779 en F58063 zijn samen met de luchtfoto van 1936 vereffend op 17 punten van het gebouw
(maten uit het bestek) en 14 punten op de grond die op meer dan één foto te zien zijn. F58063 en HUA
beeldbank 161887 zijn dezelfde opname.

| Bron | Camera (X, Y, Z in m) | Kijkrichting, helling, rol | Brandpunt | Restfout |
|---|---|---|---|---|
| 809779, 3771 × 2754 px | −286,84; −305,87; 205,14 | 53,22°; −25,36°; −1,70° | 6129,6 px | gebouw 5,5 px, grond tot 0,7 m |
| F58063, 2706 × 2013 px | 376,26; −349,76; 241,69 | 140,95°; −25,63°; −0,98° | 5344,2 px | gebouw 4,3 px, grond tot 0,7 m |

De inleg van de luchtfoto van 1936 uit [E1](../E1_stationsplein/README.md) is na de vereffening 1,25 m in X en 0,20 m in Y verschoven en
2,4° gedraaid. De randen van het halte-eiland uit E1 dienden als vaste
punten en veranderen niet. Een camera die alleen op het gebouw was gepast, zat verderop op het plein 3 tot 11 m mis.

**Controle met een foto die niet is gebruikt om te meten.** GN5834 is een glasnegatief, genomen vanaf het
station. De camera is achteraf gepast op 18 punten van het gebouwde plantsoen. Hij komt uit op X −2,0, Y −7,8 en
16,7 m hoogte, dus voor de middenbouw. De punten wijken gemiddeld 29 px af op een beeld van 5407 px breed,
dat is circa een halve meter bij de poort.

## Het model nu

Gebouwd in #69: `bouwlib/omgeving/plantsoenen.py`, maten in `gebouw.toml` onder `[omgeving.plantsoenen]`.

- **Zuid:** eiland met band en trottoir (hergebruik van het eiland uit E1), twee gazons, een grindpad, vijver,
  vijf populieren, een boom, heesters en het witte hekje.
- **Midden:** eiland met ronde kop, drie gazonvakken, plantstroken langs de band met 16 jonge bomen, kegels op de
  hoeken, perken, een rond bloemperk in de kop en een rond perk met vaas in het tweede vak.
- **Oranje Hotel:** tuin met slingerpad, ovaal gazon en bloemperk, rozenslingers, spijlenhek, poort, heesters en
  bomen. Het hotel zelf hoort bij latere bebouwing.
- **`[omgeving] bomen`:** de dertien bomen uit ronde 11 zijn vervallen. Links stonden ze op het
  goederenemplacement en rechts deels op het postgebouw. Er staan nu 28 bomen op hun plek van 809779 en de luchtfoto
  van 1936: 13 in de bosstrook noordoostelijk van het plein, 8 langs de Spoorstraat en 7 aan de zuidoostkant, voor de villa's.
- **Driehoeken:** 27.194 op detail 2, 21.866 op detail 0 en 1 (budget 30.000). De spijlen van het hek zijn er
  alleen op detail 2.
- **Bomen als kopie, niet als instantie.** Het issue vraagt om instanties. De bouwer voegt elk bouwdeel samen tot één
  mesh, dus echte instanties vragen een wijziging in `render.py`. Elke soort is nu één vorm die met een eigen
  maat en draaiing wordt gekopieerd.

## Interpretatie

Allemaal betrouwbaarheid C:

- De kleuren. Alle bronnen zijn zwart-wit.
- De vijver, en de pluim erin.
- Soort en vorm van bomen en heesters. Plaats en kroonmaat zijn gemeten, de rest is een eenvoudige vorm.
- De hoogte van het hek (0,95 m), de poort (palen 2,3 m, top van de boog 3,25 m) en de rozen (1,1 m), geschat
  naar de voetgangers op GN5834 en GN5835.
- De tuin achter het gazon van het Oranje Hotel (voorbij Y −96): op 809779 staan daar boomkronen voor.
- Het derde vak van het middenplantsoen loopt in het model tot 85 m van de kop. In werkelijkheid gaat de singel verder.
- De letters op de poort zijn weggelaten.

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| E2.1 | Zuidplantsoen | [dossier](E2.1_zuidplantsoen.md) | gebouwd in #69, wacht op beoordeling |
| E2.2 | Middenplantsoen Stationsweg (Burgemeester van Schaeck Mathonsingel) | [dossier](E2.2_middenplantsoen_stationsweg.md) | gebouwd in #69, wacht op beoordeling |
| E2.3 | Plantsoen voor het Oranje Hotel | [dossier](E2.3_plantsoen_oranje_hotel.md) | gebouwd in #69, wacht op beoordeling |

## Open vragen

- Wat betekent de arcering langs de rand van de plantsoenen op 959-3201: een haag, een rand van heesters of
  een hek?

  Voor de jaren dertig is dit niet meer van belang: er is dan geen rand te zien. De betekenis in 1892 blijft open.
- Is het donkere vlak in het zuidplantsoen een vijver? Een foto vanaf de grond zou dit beslissen.
- F93152 toont het zuidplantsoen van dichtbij met een andere aanleg. Deze foto is ouder en is niet gevolgd.
