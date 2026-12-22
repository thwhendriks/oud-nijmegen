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

Voor het station lagen in de jaren dertig **twee afzonderlijke stoepranden**.
De ene liep rond de drie trappen, de andere rond het wachthuis en de lichtmast.
Daartussen liep de rijbaan door. Aan de overkant van de tramsporen lag nog
een kleine afgeronde hoek bij de bushalte. Het ontwerp uit 1892 toont een
eerdere indeling van dit deel van het plein.

## Waarnemingen

WE1 en WE2 in [E1.1](E1.1_voorplein.md) beschrijven de eerste lezing van
GN8177. De schuine luchtfoto's wijzigen die lezing voor de ingang.

## Het model nu

`bouwlib/omgeving/plein.py` maakt de vloer als één bouwdeel `plein`. De lijnen staan in
`gebouw.toml` onder `omgeving.stoepen`, `omgeving.plein_voorplein` en `omgeving.plein_rijbaan`.
Elke hoek bevat de twee coördinaten van het snijpunt van de rechten en de afrondingsstraal.
De buitenlijn van de stoep is tegelijk de grens van de rijbaan.

| Onderdeel | Inpassing | Bron en betrouwbaarheid |
|---|---|---|
| Trottoir | Buitenrand op Y −2,8 langs de vleugels, −3,9 voor de middenbouw en −6,98 rond de bordessen. Band 0,22 m breed. | 959-3201, buitenste lijn en raakpunten na correctie voor 0,93° (B) |
| Bochten | Zuid via X −61,6 naar Y +6,3 voor het douanegebouw. Noord op X +58,6 langs het hoekgebouw. | 959-3201 (B), plaats van beide dwarsbanden volgens 809779 en aansluiting op het perron (C) |
| Voorplein | Afgerond eiland van X −31 tot +5,9 en Y −13,6 tot −39. Afzonderlijke hoek bij de bus aan de overkant van de rails. | 809779, F58063, GN8179, GN8177 en luchtfoto 1936. Vorm en tegels B, maatvoering en kleine hoek C |
| Rijbanen | Eén doorlopend wegdek tot aan de trottoirband, ook voor de douane. Keien, ook voor de trappen. | GN8177, GN5834, GN5835, HUA 161890, HUA 161891 (B). Langs de vleugels C. Zie [E1.3](E1.3_rijbanen_en_bestrating.md). |

De deeldossiers beschrijven de toestand vóór #68. De plaatsing van het
wachthuis, het klokhuis, de lichtmast en de schuine sporen is hier meegenomen
om hun aansluiting op de banden te toetsen. Details van halte en tramnet
blijven bij [E4](../E4_tram/README.md) en [E5](../E5_straatmeubilair/README.md).

## Interpretatie

### De rijbaan bij de ingang

Op [KLM 809779](https://hetutrechtsarchief.nl/beeldmateriaal/detail/4516b676-c9a6-5491-8e44-c0384e6b5881)
staan auto's langs de vleugels en voor de linkertrap. Ook tegenover de
hoofdtrap is tussen de twee banden wegdek zichtbaar. De foto van de andere
kant, [RAN F58063](https://hdl.handle.net/21.12122/4004), toont de afronding
van het eiland en de voet van de trappen. Op [GN8179](https://hdl.handle.net/21.12122/17744)
is de strook achter het huisje te volgen. Op straatniveau in
[GN8177](https://hdl.handle.net/21.12122/17740) vallen de randen in het
beeld vrijwel samen. De plaats van de auto's maakt een doorgang aannemelijk.
De foto's geven geen rijrichting of verkeersregels.

De laagste treden reiken in het model tot Y −2,88 aan weerszijden en
−5,58 in het midden. De band ligt op −3,90 en −6,98. Vóór de treden
blijft dus 1,02 en 1,40 m stoep inclusief band. De gemodelleerde linkertrap
reikt tot X −16,28 en stak door de knik op X −14,8. De knik ligt nu
op −17,6. De zijdelingse aansluiting op de bredere modeltrappen wijkt
daarom af van 959-3201 (C). De rijbaan tussen de banden is op het smalste
punt **6,62 m** breed in het model. Historisch is circa 7 m aannemelijk.

### De twee delen van de halte

Met de hieronder beschreven zuidelijke camera zijn punten op 809779
teruggerekend op z = 0,09 m. De pixels tellen vanaf de linkerbovenhoek
van het volledige beeld van 3771 × 2754. De afgeronde uitkomsten in meters
geven de basis voor de rechte stukken en cirkelbogen.

| Punt | Pixel | X, Y in m |
|---|---|---|
| Band bij de ingang | 2558, 1525 | −6,1 / −13,6 |
| Zijrand noord | 2850, 1560 | +5,9 / −31,0 |
| Voorzijde | 2874, 1630 | −0,5 / −39,5 |
| Schuine zijde bij de tram | 2622, 1669 | −17,9 / −32,4 |
| Kop bij het wachthuis | 2359, 1659 | −30,8 / −19,7 |
| Overkant bij de mast | 2492,5, 1730 | −30,7 / −33,1 |
| Overkant bij de bus | 2618,5, 1734 | −24,6 / −39,0 |

De lichte hoek bij de bus volgt dezelfde buitenlijnen op X circa −31 en
Y circa −39 als de grote halte. De mastvoet op (−26,5, −36,4) valt
binnen die hoek. Het spoor doorsnijdt het lichte vlak. Bij de bus verdwijnt
een deel van de rand uit zicht. De punt, een afronding van 5,2 m aan de
buitenzijde en dezelfde opstap van 9 cm als bij het wachthuis zijn aannames.
De verwoestingskaart van 1946 geeft hier geen trottoirbanden.

De schuine rails langs het huisje gaan op 809779 van ongeveer (−61,4,
−3,8) via (−34, −21,8) naar (−9,5, −38,5). Dat geeft een richting van
circa −34° in de modelassen. De twee sporen liggen circa 3 m hart op
hart. De SS-kaart van 1919 toont al een diagonaal spoor bij het station.
Het model gebruikt de bestaande spoorwijdte van 1,067 m. De splitsing bij
de bomen, de bogen en de uiteinden buiten de halte zijn benaderingen (C).
De twee verdere sporen uit ronde 11 zijn behouden. Het wachthuis volgt de
rails. De dakzijde van circa 10,3 m volgt de twee luchtfoto's. De wanden
vereenvoudigen de kruisvorm van circa 6,7 m uit [E4.2](../E4_tram/E4.2_tramhuisje.md)
tot een vierkant.

### Lokale correctie op de luchtfoto van 1936 (C)

De uitsnede van 600 × 600 m telt 2433 × 2433 pixels. De lengteas blijft op 14°.
Neem ten opzichte van RD (187109, 428403) de verplaatsing naar het oosten en noorden
als E en N in meters. De uitgangspositie uit [E](../README.md) is dan
`X₀ = E sin(14°) + N cos(14°)` en `Y₀ = −E cos(14°) + N sin(14°) + 7`.

De voet van de lichtmast op 809779 komt uit op (−11,4, −27,0).
Uitlijning van pixel (1343, 1334) op deze voet geeft lokaal
**X = X₀ + 4,6 en Y = Y₀ − 7,1**. Dit vervangt de eerdere verschuiving
(+10, +3) op basis van de gevelcamera van GN8177. Het hart van het dak
op (1302, 1371) komt daarmee op (−22,7, −19,4), circa 1,6 m van het
modelhart. De vermoedelijke telefooncel op (1354, 1294) komt op (−1,1,
−27,2), circa 0,6 m van het punt op 809779. De onscherpte en het verschil
tussen dak en grond beperken de nauwkeurigheid. Het RD-punt in `[ligging]`
blijft ongewijzigd in afwachting van [#6](https://github.com/thwhendriks/oud-nijmegen/issues/6).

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

### Noordhoek bij het bestelgoederengebouw

De zuidelijke camera geeft aan de andere kant van het station een verschuiving
van circa 1,8 m in X. Daarom is de afstand tot de band plaatselijk gemeten
vanaf de zichtbare gevelhoek op 809779. De kopgevel en de rechte band komen
op X circa +53,1 en +56,7 uit. Met een halve bandbreedte erbij en de
onzekerheid van de hoek is dat circa 3,8 m. De zijgevel van het model ligt
op +54,8. De buitenrand ligt nu op **+58,6** in plaats van +60,25. Een
cirkel door de bocht geeft een straal van circa 3,9 m, afgerond op 4 m.

Voor het overzicht is één camera op beide koppen gepast met de zuidelijke
ijking en de plaatselijke correctie aan de noordkant. Uitsnede vanaf
(1650, 1090). De lijn achter het noordpaviljoen is op de vergelijking
afgebroken waar de gevel hem aan het zicht onttrekt.

```toml
naam = "KLM_plein"
positie_m = [-261.70539, -269.59091, 182.42499]
kijk_graden = [52.69082, -23.00952, -1.23175]
brandpunt_mm = 127.58099
beeld_px = [1560, 770]
verschuiving = [0.3498266, -0.20353475]
```

In de uitsnede vanaf (2790, 1100) op dubbele grootte zijn de punten
(422, 319), (445, 310), (458, 305), (464, 297), (465, 288), (462, 281),
(454, 273), (439, 263) en (406, 248) afgelezen. De gemiddelde afstand
tot de geprojecteerde buitenrand daalt van 5,9 naar 0,9 px op het originele
beeld. Dit is een controle van de inpassing op dezelfde opname.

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

De luchtfoto's onderbouwen daarom geen klinkervak langs de vleugels in 1935–1939. Daar liggen in het model keien tot
aan de band, zoals op de voorgrond van [GN8177](https://hdl.handle.net/21.12122/17740).

Ook voor de trappen liggen keien. RAN GN11218 en GN11219 (archief 1935) tonen daar nog klinkers, maar op
[HUA 161890](https://hetutrechtsarchief.nl/collectie/beeldmateriaal/catalogusnummer/161890) (1935-1939)
loopt de rijbaan tussen de trappen en het voorplein zonder grens door, in de toon van de keien ernaast. De twee foto's
met klinkers tonen dus een oudere toestand. [E1.3](E1.3_rijbanen_en_bestrating.md) geeft de metingen en de onzekerheden.

## Toets van de inpassing

Het bovenaanzicht is met `scripts/aanzichten.py` gemaakt. Gebruik voor dezelfde
uitsnede een tijdelijk aanzichtenbestand met onderstaande instellingen. De snede
loopt onder de luifel door. Het middelpunt van het beeld is (−9, −15) en het
noorden ligt rechts. De opstaande band volgt de drie trappen.
De buitenlijn uit het gaas is ook op het rechtgezette blad getekend.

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

Voor GN8177 is de gevelcamera van het project behouden. Deze past de gevel
goed, maar projecteert de nieuwe eilandrand gemiddeld 404 px te laag.
Terugrekening met die camera leverde eerder Y circa −28 op. Een paar pixels
fout in het grondpunt kunnen al meters verschil geven. Voor een afzonderlijke
proef zijn de 17 gevelpunten, lichtmast, vermoedelijke telefooncel en 26
punten van de band samen gebruikt. De onderrand is bepaald van kolom 75 tot
3825 in stappen van 150 px, per kolom over 90 px breedte. Deze proef geeft
gemiddeld 1,8 px en maximaal 6,3 px afwijking in de beeldrij van de band
op 3972 × 2688 px. De gevel past dan minder goed en het klokhuisje valt
buiten beeld. De proef onderbouwt geen exacte afstand. De luchtfoto's zijn
leidend voor de plattegrond.

```toml
naam = "GN8177_plein"
positie_m = [-17.89134, -57.32881, 1.53967]
kijk_graden = [69.17364, 8.68612, 0.37007]
brandpunt_mm = 34.82615
beeld_px = [3972, 2688]
```

## Onderdelen

| Code | Onderdeel | Dossier | Status |
|---|---|---|---|
| E1.1 | Voorplein (jaren dertig) | [dossier](E1.1_voorplein.md) | ter beoordeling |
| E1.2 | Trottoir en banden langs de gevel | [dossier](E1.2_trottoir_langs_de_gevel.md) | ter beoordeling |
| E1.3 | Rijbanen en bestrating | [dossier](E1.3_rijbanen_en_bestrating.md) | ter beoordeling |

## Open vragen

- Hoe hoog was de rand van de kleine haltehoek en waar eindigde de punt achter de bus?
- Is er een latere bestratingstekening die de keien voor de trappen en de inpassing van de bordessen bevestigt?
