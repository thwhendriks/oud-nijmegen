# E1 Stationsplein (voorplein, trottoir, rijbanen)

*G0228 Station › Omgeving › Stationsplein* · [issue #68](https://github.com/thwhendriks/oud-nijmegen/issues/68) · [terug naar de omgeving](../README.md)

## Wat het is

Het plein direct voor het station, tussen de gevel en de straten (op 959-3201 "Voorplein"; op de kaart van
1946 "Stations Plein"). Dit dossier gaat over de vloer van het plein: het geplaveide voorplein, het trottoir
langs de gevel en de rijbanen met hun bestrating. Plantsoenen, eilanden, tram en straatmeubilair staan in
E2 tot en met E5.

## Tekeningen

| Blad of kaart | Schaal | Wat | Uitsnede |
|---|---|---|---|
| HUA 959-3201 | 1:200 | trottoir langs de gevel met banden en peilen, bordessen, "Klinkerbestrating", "Kei-bestrating" | x 1800-6200, y 2650-3350 (langs de gevel); x 700-5600, y 2650-4550 (plein) |
| SS-schaaltekening 1919 | 1:2000 | geen bestrating; sporen en keerlus (E4) | - |
| Luchtfoto 1936 | 0,2466 m/px | licht geplaveid voorplein met afgeronde hoeken | x 1100-1600, y 950-1550 |
| Verwoestingskaart 1946 | 1:1250 | het plein als open vlak; alleen eilanden en plantsoen getekend | x 1500-2300, y 1150-2300 |

Meetwaarschuwing 959-3201: 0,93 graden gedraaid; coördinaten gecorrigeerd (formule in [E](../README.md)).

## Foto's

GN8177, GN8178, GN285, GN8179 (ca. 1930), F33007, F58063 (1930), F67796 (1935), KLM 809779 en 161887 (1930-1940). Zie
[E](../README.md) en de onderdelen.

## Wat we weten

Zie de onderdelen. Samengevat: in 1892 een trottoir langs de gevel en daarvoor klinkers en keien; in de
jaren dertig een geplaveid voorplein voor de middenbouw tot Y ≈ −28 à −35, met rijbanen langs de vleugels.

## Waarnemingen

WE1 en WE2: zie [E1.1](E1.1_voorplein.md).

## Het model nu

`bouwlib/omgeving/plein.py` maakt de vloer als één bouwdeel `plein`. De lijnen staan in
`gebouw.toml` onder `omgeving.stoepen`, `omgeving.plein_voorplein` en `omgeving.plein_rijbaan`.
Elke hoek bevat de twee coördinaten van het snijpunt van de rechten en de afrondingsstraal.
De buitenlijn van de stoep is tegelijk de grens van de rijbaan.

| Onderdeel | Inpassing | Bron en betrouwbaarheid |
|---|---|---|
| Trottoir | Buitenrand op Y −2,8 langs de vleugels, −3,9 voor de middenbouw en −6,98 rond de bordessen. Band 0,22 m breed. | 959-3201, buitenste lijn en raakpunten na correctie voor 0,93° (B) |
| Bochten | Zuid via X −61,6 naar Y +6,3 voor het douanegebouw. Noord om de kop naar X +60,25 richting bestelgoederengebouw. | 959-3201 (B), dwarsband zuid op 809779 en F58063 en aansluiting op het perron (C) |
| Voorplein | Tegels tussen X −25 en +11 met afgeronde hoeken. Tussen X −13 en +11 lopen stoep en voorplein op dezelfde hoogte door. | GN8177, GN8178, GN285 en luchtfoto 1936. Vorm en tegels B, aansluitingen en maatvoering C |
| Rijbanen | Eén doorlopend wegdek tot aan de trottoirband, ook voor de douane. | Keien bij de tram op GN8177 en F33007 (B). Hetzelfde materiaal langs de vleugels is een aanname (C). |

De beschrijvingen van het oude model in de drie deeldossiers betreffen de toestand vóór #68.
Het tramhuisje, de masten en de tramsporen hebben nog hun oude plaats. Zie E4 en E5.

## Interpretatie

### Band aan de pleinkant

Op GN8177 is de overgang van de band naar de straat scherp te volgen. Met
`hulp/grondpunt.py` op z = 0 geeft pixel (75, 2169) het punt (−16,22, −21,95),
(2025, 2210) geeft (−4,33, −28,40) en (2775, 2229) geeft (−0,68, −30,58).
Vanaf daar loopt de rand vrijwel evenwijdig aan de gevel op Y ≈ −30,7.
Daarom is de voorrand schuin tot aan de knik en ligt hij bij het midden van de
foto rond Y −28. De zichtbare hoogte van circa 15 px daar komt met dezelfde
camera neer op ongeveer 9 cm. Het model houdt de rijbaan vlak op z = 0.
Het verloop van de peilen en de afwatering op het blad zijn niet gereconstrueerd.

### Lokale correctie op de luchtfoto van 1936 (C)

De uitsnede van 600 × 600 m telt 2433 × 2433 pixels. De lengteas blijft op 14°.
Neem ten opzichte van RD (187109, 428403) de verplaatsing naar het oosten en noorden
als E en N in meters. De uitgangspositie uit [E](../README.md) is dan
`X₀ = E sin(14°) + N cos(14°)` en `Y₀ = −E cos(14°) + N sin(14°) + 7`.
Drie lokale punten geven een schatting van de resterende verschuiving.

| Vermoedelijk punt | Pixel 1936 | (X₀, Y₀) in m | Controle in modelassen | Verschil in m |
|---|---|---|---|---|
| Hart dak tramhuisje | 1302, 1371 | −27,3 / −12,3 | −18 / −12 op de [kaart van 1946](../E4_tram/E4.2_tramhuisje.md) | +9,3 / +0,3 |
| Lichtmast | 1343, 1334 | −16,0 / −19,9 | −6,1 / −15,7 via GN8177 (1471, 2083) | +9,9 / +4,2 |
| Telefooncel | 1354, 1294 | −5,7 / −20,1 | +6,2 / −14,7 via GN8177 (2565, 2061) | +11,9 / +5,4 |

Voor de laatste twee punten is de straal op tegelhoogte z = 0,09 m gesneden.
De twee vlekken op de luchtfoto zijn onscherp. Het afgeronde gemiddelde geeft
**X = X₀ + 10 en Y = Y₀ + 3**. Deze lokale schatting vervangt voor E1 de voorlopige
(+10, −5) uit E. Dezelfde luchtfotopunten liggen daardoor 8 m dichter bij de gevel
dan de reeks −35 tot −43 m uit E1.1. Het RD-punt in `[ligging]` blijft ongewijzigd
in afwachting van [#6](https://github.com/thwhendriks/oud-nijmegen/issues/6).

De afgeronde noordhoek en de voorste lichte rand vallen zo ongeveer samen.
Zuidelijk is er op de luchtfoto meer licht plaveisel dan binnen de schuine band.
Ook F67796 toont daar een lichte driehoek bij de bus en de rails. De precieze
overgang naar de rijbaan is onzeker. Voor de **opstaande** rand volgt het
model GN8177, waar boven- en onderkant afzonderlijk zichtbaar zijn.

### Aansluiting bij de ingang

GN8177 (WE1) laat tegels zien tussen de bordessen en de band. Op F67796 en KLM 809779
lijkt een donkere strook langs de hele gevel door te lopen. De auto's onderbouwen de
rijbanen langs de vleugels (WE2). Voor het midden is gekozen voor doorlopend tegelwerk
met de band van 1892 als vlakke strook in de bestrating. Of de oude band toen nog
zichtbaar was, is onbekend. De grijstinten van tegels, band en keien zijn schattingen bij zwart-witfoto's.

### Dubbele bocht bij het zuidpaviljoen

Vanaf de pakketpost loopt de stoep voor de terugliggende aanbouw langs.
Tussen de twee geparkeerde auto's op KLM 809779 draait de band eerst naar het
plein, dan de hoek om langs het paviljoen. De zijgevel op X −58,1 en de
dwarsband liggen op de foto dichter bij elkaar dan op het ontwerp. Het
model houdt hier **3,5 m** aan, inclusief band, in plaats van 5,75 m.
De straatzijde van de dwarsband komt daarmee op X −61,6. De boogstralen
1,6 en 2,7 m en de lange rechten op Y +6,3 en −2,8 blijven die van 959-3201.

Voor de meting is een camera gepast op de gevelhoeken van de pakketpost,
de aanbouw, het paviljoen en de middenbouw op 809779. De twee lange rechte
stukken van de band geven een lokale correctie van −0,42 m op de Y van
de camera. Deze correctie staat los van de luchtfoto van 1936. De uitsnede
op de originele foto van 3771 × 2754 px begint op (1284, 1320). De volgende
waarden kunnen rechtstreeks naar `bouwlib.render.camera` voor de controle.

```toml
naam = "KLM"
positie_m = [-288.653, -303.383, 204.773]
kijk_graden = [52.57717, -25.51179, -1.18731]
brandpunt_mm = 175.7083
beeld_px = [1280, 520]
verschuiving = [0.030078125, -0.15859375]
```

Per kolom is het midden van de lichte band afgelezen en vergeleken met
de geprojecteerde hartlijn op z = 0,09 m. In de uitsnede horen bij kolommen
460 tot en met 600 in stappen van 10 px de beeldrijen
`350, 347, 343, 342, 343, 347, 352, 358, 364, 369, 374, 377, 378, 376, 375`.
De punten tussen de bogen zijn naar het grondvlak van de stoep teruggerekend.
De straatzijde ligt een halve bandbreedte verder naar het zuiden.
De gemiddelde absolute afwijking over de 15 kolommen daalt van 13,4 naar
0,5 px. Dat is de aansluiting op de gebruikte foto. De geschatte camera
en de plaats van de gevels beperken de nauwkeurigheid in meters (C).
Op F58063 is de buitenbocht vanuit de andere richting te zien. De binnenbocht
gaat daar deels schuil achter een auto en de gevel.

### Bestrating tussen pakketpost en voorplein

Op het [situatieblad HUA 959-3201](https://hetutrechtsarchief.nl/onderzoek/resultaten/archieven?mivast=39&mizig=210&miadt=39&miview=inv2&milang=nl&micode=959&minr=969608)
staan twee opschriften *Klinkerbestrating*. De dunne dwarslijnen bij de uiteinden
van de trottoirring rond het zuidplantsoen liggen op ongeveer X −90 en −20.
De rechte straatzijde van die ring ligt op Y ≈ −11. Dit begrenst het vak op het
ontwerp van **1892**. De eerdere modelgrenzen X −97,5 en −26 en Y −10 hadden
onvoldoende grondslag.

De [inventaris van het Nationaal Archief, 2.16.12, nr. 816](https://www.nationaalarchief.nl/onderzoeken/archief/2.16.12/download/pdf#page=62)
vermeldt in 1900 een bestek voor herbestrating en riolering op het Nijmeegse
voorplein. Uit de vermelding volgt niet wat is uitgevoerd of welke stenen zijn
hergebruikt. De [spoortekeningen uit 1934 en 1936](https://maas-buurtspoorweg.nl/bouwtekeningen.html)
betreffen de Van Diemerbroeckstraat en geven geen materiaalgrens voor de gevel.

Op [RAN F58063](https://hdl.handle.net/21.12122/4004) van de noordoostkant
en [KLM 809779](https://hetutrechtsarchief.nl/beeldmateriaal/detail/4516b676-c9a6-5491-8e44-c0384e6b5881)
van de kant van de douane ligt een kleiner plantsoen met een schuine zijde. Rails
lopen dwars door het vroegere vak naar de pakketpost. [RAN F67796](https://hdl.handle.net/21.12122/297358)
toont dezelfde opname als 809779 en telt dus maar één keer mee.
Ook [RAN GN8179](https://hdl.handle.net/21.12122/17744) laat bij de
plantsoenhoek een verschil in grijstint zien. Op geen van deze opnamen is
daar een wisseling van steenformaat of verband te onderscheiden.

De luchtfoto's onderbouwen daarom geen apart kleurvlak of een precieze naad
in 1935–1939. Het model trekt de keien uit de voorgrond van
[GN8177](https://hdl.handle.net/21.12122/17740) en [F33007](https://hdl.handle.net/21.12122/265947)
door tot de band. Of er langs de gevel nog klinkers lagen, blijft open.

## Toets van de inpassing

Het bovenaanzicht is met `scripts/aanzichten.py` gemaakt. Gebruik voor dezelfde
uitsnede een tijdelijk aanzichtenbestand met onderstaande instellingen. De snede
loopt onder de luifel door. Het middelpunt van het beeld is (−9, −15) en het
noorden ligt rechts. De band bij de bordessen ligt gelijk met het tegelwerk.
Voor de vergelijking is daarom ook de buitenlijn van de band uit het gaas op
het rechtgezette blad getekend.

```toml
[[aanzicht]]
naam = "plein"
camera = [-9, -15, 0.9]
kijkt = "-z"
maat_m = [190, 60]
px_per_m = 29.5
verberg = ["stoffering"]
knip = 0.001
```

Op GN8177 is de onderrand op 26 plaatsen bepaald, van kolom 75 tot en met
3825 in stappen van 150 px. Per kolom is over 90 px breedte het gemiddelde
grijsverloop genomen. De overgang van de donkere band naar de lichtere straat
is vergeleken met de geprojecteerde onderrand. Het absolute verschil in de
beeldrij is gemiddeld 0,9 px en maximaal 2,3 px op 3972 × 2688 px. Dit meet de
aansluiting op de gebruikte foto. De onzekerheid van de camera, de datering
en de plaats van de band in meters blijft bestaan.

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| E1.1 | Voorplein (jaren dertig) | [dossier](E1.1_voorplein.md) | ter beoordeling |
| E1.2 | Trottoir en banden langs de gevel | [dossier](E1.2_trottoir_langs_de_gevel.md) | ter beoordeling |
| E1.3 | Rijbanen en bestrating | [dossier](E1.3_rijbanen_en_bestrating.md) | ter beoordeling |

## Open vragen

- Hoe liep de rijbaan voor de middenbouw in 1935–1939 en waar eindigde het lichte plaveisel bij de tram?
- Is er een latere bestratingstekening die de klinkerstrook en de inpassing van de bordessen bevestigt?
