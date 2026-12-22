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
| F65731 | 1892 | de schuine kant en het middenfront van dichtbij | kroon met kantelen en tandlijst, kolonnetten |
| F65729 | 1895 | het portaal schuin van binnen | kroon, glas, lambrisering (W20, W21), omtrek van de zuiltjes tegen het heldere glas |
| F65730 | 1895 | het plaatskaartenbureau, met hetzelfde timmerwerk scherper in beeld | vorm van de geschulpte koppen en de zuiltjes |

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
| Koppen van de lichten | schouder, boogje, schouder; boogje 0,09 m breed en 0,017 m hoog | F65731, F65730 | B |
| Zuiltjes | hals, buik (+0,016 m op 0,23-0,25 m), ring op 0,30 m, schacht, voet van 0,055 m | F65729 | B |
| Onderkant kroon | 2,91 m | F65729, F65731 | B |
| Kantelen | 0,151 m hart op hart, opening 0,056 m, ca. 0,02 m dik; twee tandjes per kanteel | F65731 | B |
| Dakplanken | 0,155 m | 959-3211 | B |

## Waarnemingen

| Nr | Wat | Foto en plek | Waarom |
|---|---|---|---|
| W20 | De bovenkant is gekanteeld, met een gesneden fries eronder. Glas in twee rijen, met gedraaide spijlen als roeden; daaronder dichte panelen; aan de voorkant deuren met groot glas. | F65729, x 1700-2448, y 1600-2550 | verwerkt (#118) |
| W21 | De tegellambrisering van de wand loopt door achter het portaal. | F65729, x 1700-1760, y 2080-2300, en door het glas | het portaal staat los voor de wand |

## Het model nu

- Code: `bouwlib/interieur_bureau.py` (`windvang`). Maten in `interieur.toml` [windvang], per maat verantwoord.
- Vaste vakken en dubbele deuren met dichte panelen, glas met een roede, een dorpel en bovenlichten. Kroon met tandlijst,
  fries en kantelen, en een plankendak.
- Voor het rechte glas zit een geschulpte plank. De kop van elk zuiltje begint plat in die plank en gaat
  vloeiend over in de ronde hals.
- Het glas is helder getrokken glas, bijna vlak (`getrokken_glas` in `bouwlib/interieur_materialen.py`). In Blender valt er
  daglicht in het portaal (`bouwlib/interieur.py`), anders blijft het achter de ruiten donker.
- 32.508 driehoeken (6.406 op `main`, 12.120 in de eerste versie). Ongeveer de helft zit in de zuiltjes.

## Interpretatie

- **Plaats:** op 959-3210 staat het portaal 0,14 m dichter bij de zuilen dan in het model. De afstand tot de buitendeuren
  klopt wel (2,54 m): de binnenkant van de voorwand ligt op het blad ook 0,14 m verder de hal in. F33161 en F65731 passen op
  de plek van het model (stijlen binnen 11 px, tegen 25 px op de plek van het blad). Het portaal is daarom blijven staan.
- **F65729 past zijwaarts niet:** de hoogten vallen samen, maar de lichten staan op de foto verder naar rechts dan in het
  model: 19 px bij de wand, 46 px bij de knik (0,17 tot 0,27 m) en ca. 60 px in het middenfront. Op de plek van het blad is
  het verschil groter (38 tot 67 px). De afwijking loopt op naar de rand van de foto. De oorzaak is niet gevonden; het kan de
  camera zijn. Het model volgt 959-3210 en F33161.
- **Deuren dicht:** op F33161 zijn de middendeuren dicht. In eerdere versies stonden ze open voor een ingangsbeeld.
- **Waarom het glas op de ene foto geschulpt lijkt en op de andere recht:** op F65731 valt het licht van voren en zie je de
  geschulpte rand van de plank. Op F65729 en F33161 is er tegenlicht en zie je alleen de rechte ruit erachter. Op F65729 is de
  bovenkant van het glas recht tot op 0,1 px.
- **Plank en zuiltje uit één stuk:** op F65731 loopt de lichte rand van het boogje zonder naad door in de hals van het zuiltje.
  Bij het hoekloket van het plaatskaartenbureau op dezelfde foto (x 2010-2180, y 1965-2145) is dat scherper te zien: ook daar
  geen naad tussen stijl en boogje. Of het hout echt één stuk is, of heel netjes aansluit, is op de foto niet te zien. De buik van het zuiltje is rond: hij vangt
  één klein glimlichtje (F65729, F65730).
- **Middenfront:** de vorm van de koppen is daar overgenomen van de schuine kant.
- **Geschat (C):** de randen van de dichte panelen (op F65729 vaag te zien), de dakhoogte achter de kroon, de dikte van
  de friesplank en de breedte van het schuine randje langs de contour.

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
- De lichten hebben geschulpte koppen; de ruit erachter is recht (zie Interpretatie).
