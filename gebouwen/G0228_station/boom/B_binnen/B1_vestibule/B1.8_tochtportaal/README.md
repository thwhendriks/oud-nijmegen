# B1.8 Tochtportaal (windvang)

*G0228 Station › Binnen › Vestibule › Tochtportaal* · issue: [#118](https://github.com/thwhendriks/oud-nijmegen/issues/118) ·
[terug naar de vestibule](../README.md)

## Wat het is

Het houten portaal met drie compartimenten achter de drie deuren aan het plein, tegen de tocht. Het
middelste steekt verder de hal in, met afgeschuinde hoeken. Elk compartiment heeft een dubbele klapdeur naar
de hal, met daarboven een kroon met kantelen.

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3210 | 1:50 (118 px/m) | deurtjes aan de halzijde op x 3565, 3965, 4365 (y 3835 en 3745); zijschotten op x 3765 en 4165 tot de buitendeuren op y 4135; middenlicht ca. 226 px recht, dan 90 px schuin terug | x 3050-4950, y 3450-4600 |
| HUA 959-3211 | 1:50 | het portaal van boven: een dak van planken evenwijdig aan de gevel, ca. 18 px per plank, met de kroon eromheen | x 3050-4950, y 3450-4600 |

Werkuitsneden (lokaal, niet in git): `t10_windvang.jpg`, `t11_portaal_boven.jpg`.

## Foto's

| Foto | Jaar | Wat | Gebruik |
|---|---|---|---|
| F33161 | 1892 | het portaal bijna recht van voren, met alle lichten; een deurblad aan de zuidkant staat op een kier | indeling, breedte van de lichten, hoogten |
| F65731 | 1892 | de schuine kant en het middenfront van dichtbij | kroon met kantelen en tandlijst, uitgesneden stijlen en boogjes |
| F65729 | 1895 | het portaal schuin van binnen | kroon, glas, lambrisering (W20, W21), omtrek van de stijlen tegen het heldere glas |
| F65730 | 1895 | het plaatskaartenbureau, met hetzelfde timmerwerk scherper in beeld | vorm van de boogjes en de uitgesneden stijlen |

**Gezocht naar een scherpere foto van het portaal (22 december 2026), niet gevonden.** Bekeken: HUA 152534 (kijkt naar de
kopwand), HUA 172173 (alleen het inlichtingenbureau, 1940), Wikimedia Commons (alleen interieurs van na de oorlog), Europeana
(alleen nummers die we al hadden) en de tekeningen 959-3208 en 3209. Niet doorzocht: de RAN-beeldbank, die een mensencheck
vraagt, en de losse pagina's van noviomagus.nl.

## Wat we weten

Hoogten in meters boven de vloer, gemeten op het vlak van het portaal. `interieur.toml` [windvang]:

| Gegeven | F65729 | F33161 | F65731 | Aangehouden | Betrouwbaarheid |
|---|---|---|---|---|---|
| Bovenkant kantelen | 3,443 | 3,31 | 3,54 | 3,443 | B |
| Bovenlichten | 2,33-2,84 | 2,26-2,74 | 2,38-2,90 | 2,33-2,85 | B |
| Glas onder de regel | 0,865-2,07 | 0,875-2,015 | 0,86-2,12 | 0,865-2,07 | B |
| Roede | 1,18 | 1,185 | 1,20 | 1,18 | B |

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Asafstand | 3,39 m | 959-3210 | A |
| Middenfront | 1,92 m | 959-3210 | A |
| Uitbouw middelste deel | 0,76 m | 959-3210 | A |
| Zijschot | 2,54 m | 959-3210 | A |
| Stijlen van het zijfront | 2,59 / 4,20 / 5,0 m uit de middenas | 959-3210, F33161 (2,62) | A |
| Lichten | twee per vak en per deurblad, drie in de schuine kant; 0,245 m breed, in de schuine kant 0,22 m | 959-3210, F33161, F65729 | B |
| Boogjes boven de lichten | als bij het plaatskaartenbureau: rechte schouders, boogje over 0,72 van het licht, 0,022 m hoog | F65731, F65730 | B |
| Stijlen tussen de lichten | uitgesneden als bij het plaatskaartenbureau: insnoering op 0,09-0,18 m onder het glas, inkeping op 0,27-0,28 m, blok op 0,30 m, schacht, voet van 0,055 m; ca. 0,02 m diep per kant | F65729, F65731 | B |
| Roede | 0,052 m hoog met een neus, als de tussenregel van het plaatskaartenbureau | F65729, F65731 | B |
| Panelen | opgelegd, met schuine randen, 0,18 tot 0,78 m; de stijlen ernaast zijn afgeschuind van 0,24 tot 0,69 m | F65729, F65731 | C |
| Hoekstijlen en deurstijlen | afschuining van 0,018 m, houdt op 2,85 m op | F65731 | B |
| Trede onder de tandjes | 0,025 m hoog, terugliggend | F65731 | C |
| Balkjes onder het plafond | haaks op de gevel, 0,366 m hart op hart, 0,10 m breed | F33161 | C |
| Onderkant kroon | 2,91 m | F65729, F65731 | B |
| Kantelen | 0,151 m hart op hart, opening 0,056 m, ca. 0,02 m dik; twee tandjes per kanteel | F65731 | B |
| Dakplanken | 0,155 m | 959-3211 | B |

## Waarnemingen

| Nr | Wat | Foto en plek | Waarom |
|---|---|---|---|
| W20 | De bovenkant is gekanteeld, met een gesneden fries eronder. Glas in twee rijen, met uitgesneden stijlen (eerst gelezen als gedraaide spijlen); daaronder dichte panelen; aan de voorkant deuren met groot glas. | F65729, x 1700-2448, y 1600-2550 | verwerkt (#118) |
| W21 | De tegellambrisering van de wand loopt door achter het portaal. | F65729, x 1700-1760, y 2080-2300, en door het glas | het portaal staat los voor de wand |

## Het model nu

- Code: `bouwlib/interieur_bureau.py` (`windvang`). Maten in `interieur.toml` [windvang], per maat verantwoord.
- Vaste vakken en dubbele deuren met dichte panelen, glas met een roede, een dorpel en bovenlichten. Kroon met tandlijst,
  fries en kantelen, en een plankendak.
- Stijlen, boogjes, roeden, panelen en hout zijn die van het plaatskaartenbureau: `boogkop`, `paneel`, `profiel` en `strook` uit `bouwlib/plaatskaartenbureau/kast.py`,
  met de hoogten van het portaal. De ruit achter een boogje is recht.
- Het plafond ligt op balkjes, door de bovenlichten te zien.
- Het glas is helder getrokken glas, bijna vlak (`getrokken_glas` in `bouwlib/interieur_materialen.py`). In Blender valt er
  daglicht in het portaal (`bouwlib/interieur.py`), anders blijft het achter de ruiten donker.
- 29.048 driehoeken (6.406 op `main`, 12.120 in de eerste versie). Het meeste zit in de uitgesneden stijlen.

## Interpretatie

- **Plaats:** op 959-3210 staat het portaal 0,14 m dichter bij de zuilen dan in het model. De afstand tot de buitendeuren
  klopt wel (2,54 m): de binnenkant van de voorwand ligt op het blad ook 0,14 m verder de hal in. F33161 en F65731 passen op
  de plek van het model (stijlen binnen 11 px, tegen 25 px op de plek van het blad). Het portaal is daarom blijven staan.
  Het ligt vast op y 0,18 (`zijschot_m`, vanaf de hallijn) en schuift niet mee met de voorgevel. De voorgevel van A2 springt 2,8 m
  uit in plaats van 3,0 m; het portaal is daardoor 2,34 m diep.
- **F65729 past zijwaarts niet helemaal:** de lichten staan op de foto verder naar rechts dan in het model: 8 tot 12 px in het
  zijfront en ca. 22 px in het middenfront, oftewel 6 tot 10 cm. Eerst leek dat 19 tot 60 px. Ruim de helft kwam door de camera
  uit [camera], die ongeveer 0,4 graden te scheef staat (gevonden bij B1.1, issue 9). De rest past bij een portaal dat iets
  dichter bij het plein staat, terwijl 959-3210 het juist verder de hal in tekent. Het portaal is blijven staan.
- **Deuren open (#308):** de zes vleugels aan de hal staan 90 graden open, het portaal in. Het zijn klapdeuren naar twee kanten (de bogen op 959-3210, A); kant en hoek
  zijn een aanname (C), en dat ze openstaan is een keuze van de eigenaar. Op F33161 zijn de middendeuren dicht en staat er één zijdeur op een kier.
  De lichte streep van die kier begint onder de lijst: de bovenlichten draaien niet mee en blijven dus staan. De twee klapdeuren in de zijschotten zijn dicht.
- **Zelfde timmerwerk als het plaatskaartenbureau:** de gebruiker zag dat de uitsnede van het bureau hier terugkomt. De meting past
  daarbij: op F65729 steekt de buik van de stijl 0,016 m uit, precies de afschuining van de stijlen van het bureau, en op F65731
  volgen inkeping, insnoering, blok en schacht elkaar op als bij het hoekloket (x 2010-2180, y 1965-2145). Eerst stonden hier
  gedraaide zuiltjes; dat was een verkeerde lezing van de kleine glimlichtjes op F65729. Die komen van de schuine kanten.
- **Wat nog meer van het bureau komt:** onder het glas is het zijschot van het bureau, met de deur, het dichtstbijzijnde voorbeeld:
  opgelegde panelen, stijlen met een afschuining die boven en onder ophoudt, en regels met een neus. In het portaal zijn die
  onderdelen op F65729 en F65731 terug te vinden, maar vager. Waar de foto te vaag is, komt de vorm van het bureau.
- **Wat niet van het bureau komt:** de stenen plint. Op F65731 loopt het hout tot op de vloer; op F65729 ook, als je de zijwaartse
  verschuiving verrekent. De deurkruk van het bureau is in het portaal niet te zien en dus niet overgenomen. Het bureau heeft een
  bolle kap met een kuif, het portaal een kroon met kantelen.
- **Eén uitgesneden en één rechte kant per licht op F65729:** je kijkt er schuin tegenaan. Rechts zie je de voorkant van de stijl,
  met de uitsnede; links de rechte achterkant.
- **Boogjes niet te zien op F65729 en F33161:** daar is tegenlicht en zie je alleen de rechte ruit erachter. Op F65731 valt het licht
  van voren.
- **Plafond:** op F33161 lopen boven in de bovenlichten lichte strepen haaks op de gevel, in zeven ruiten in hetzelfde ritme. Gelezen
  als de glanzende onderkant van balkjes onder de planken. De maat hangt af van de aangenomen plafondhoogte (2,92 m boven de vloer).
- **Middenfront:** de vorm van de boogjes is daar overgenomen van de schuine kant.
- **Geschat (C):** de randen van de dichte panelen (op F65729 vaag te zien), de dakhoogte achter de kroon, de dikte van
  de friesplank en de hoogte van de balkjes.

## Onderdelen

-

## Open vragen

- Stond het portaal er in 1935-1939 nog zo? Er is nog geen foto uit die jaren.
- Op F33161 zie je door de buitendeuren iets van het plein. Daar zat dus waarschijnlijk helder glas; het model heeft er
  glas-in-lood. Dat hoort bij de buitengevel.
- Op F33161 en F65729 lopen lichte strepen achter de bovenlichten. Is dat het plafond of een weerspiegeling?
- **De voorwand boven het portaal klopt niet, en geen issue dekt dat.** Op F33161 zitten er in elke travee drie lichten met een
  boogje, met boogblokken erboven en consoles ertussen. De bovenkant ligt op die foto op 4,7 m (zijlichten) en 5,0 m (middelste)
  boven de vloer. In het model liggen ze op 3,15 tot 3,9 m, dus het portaal verbergt ze nu bijna helemaal. De maten staan bij de
  buitengevel (`gebouw.toml`, `bovenlicht_dorpel_m` en `bovenlicht_top_m` van het risaliet).

Beantwoord:

- De kroon was in 1892 al gekanteeld (F65731 en F33161).
- De stijlen en boogjes zijn die van het plaatskaartenbureau; de ruit erachter is recht (zie Interpretatie).
