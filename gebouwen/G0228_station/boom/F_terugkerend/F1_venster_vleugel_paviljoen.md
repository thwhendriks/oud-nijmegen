# F1 Venster van vleugel en hoekgebouw

*G0228 Station › Terugkerende elementen › Venster van vleugel en hoekgebouw* · issue: nog aan te maken ·
[terug naar de terugkerende elementen](README.md)

## Wat het is

Het gewone venster van de vleugels, de hoekgebouwen en hun eindgevels: een rechthoekig kruiskozijn onder
een segmentboog (flauwe boog) van boogstenen, met een lekdorpel en daaronder een borstwering. In de plint
eronder zit een kelderlicht met een rooster. De tekening geeft het geen naam; het is het "venster" van
bestek 1034. Het komt ongeveer veertig keer voor.

Komt voor in: [A5.1](../A_buitenkant/A5_linkervleugel/A5.1_vensters.md),
[A6.1](../A_buitenkant/A6_rechtervleugel/A6.1_vensters.md),
[A7 Zuidelijk hoekgebouw](../A_buitenkant/A7_zuidelijk_hoekgebouw/README.md) (voorgevel en
[A7.5 eindgevel](../A_buitenkant/A7_zuidelijk_hoekgebouw/A7.5_eindgevel_zuid.md)),
[A8 Noordelijk hoekgebouw](../A_buitenkant/A8_noordelijk_hoekgebouw/README.md) (voorgevel en
[A8.4 eindgevel](../A_buitenkant/A8_noordelijk_hoekgebouw/A8.4_eindgevel_noord.md)).
Niet in de middenbouw: daar staan rondboogvensters met twee lichten (zie
[A1.3](../A_buitenkant/A1_middenbouw/A1.3_zijvakken_voorgevel.md)).

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3205 | 1:100 (59 px/m) | eerste venster van de linkervleugel, met plint, kelderlicht, boogfries en sieranker erboven | x 1420-1720, y 3520-4080 |
| HUA 959-3205 | 1:100 | vensters van het zuidelijke hoekgebouw, beneden en verdieping, met het maaswerkvenster ernaast | x 700-1000, y 3300-3800 |
| HUA 959-3205 | 1:100 | hele linker- en rechtervleugel | x 1400-3300 en x 5000-6900, y 2750-4050 |
| HUA 959-3207 | 1:100, gefotografeerd op 80-81 px/m | eindgevels: dezelfde vensters, en blinde nissen met dezelfde omlijsting | noord x 2000-3350, zuid x 4220-5570, y 2700-5900 |

Werkuitsneden (lokaal, niet in git): `vg_vleugelraam_strook_x1420_y3520_x2.png`,
`vg_vleugelraam_x1450_y3600_x3.png`, `vg_paviljoenraam_x700_y3300_x3.png`.

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| GN8177 | ca. 1930 | rechtervleugel: segmentbogen met lichte en donkere boogstenen; markiezen (zonneschermen) over het boogveld; donker boogveld | controle van vorm en peiljaar |
| GN8178 | ca. 1930 | idem, schuiner | idem |
| F33035 | 1930 | linkervleugel met zonneschermen | zonneschermen |

## Wat we weten

Gemeten op 3205 vanaf de grond in dezelfde uitsnede; afleesfout ongeveer 0,3 m.

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Vorm van de boog | segmentboog, pijl ca. 0,5-0,57 m | 3205 | B |
| Breedte dagopening vleugel | ca. 1,9 m (kozijn ca. 1,8 m) | 3205, x 1420-1720 | B |
| Onderkant kozijn vleugel | ca. 1,7 m boven het trottoir | 3205 | B |
| Bovenkant kozijn = geboorte vleugel | ca. 5,5 m | 3205 | B |
| Top binnenkant boog vleugel | ca. 6,05 m; buitenkant boogstenen ca. 6,35 m | 3205 | B |
| Plint (sokkel) | tot ca. 1,1 m; daarboven tot het kozijn een borstwering met banden | 3205 | B |
| Kozijn | één middenstijl en één kalf op ongeveer 40 procent van boven; boogveld boven het kozijn zonder roeden getekend | 3205 | A |
| Aanzetstenen | blokken die bij de geboorte uit de dagkant steken | 3205 | A |
| Kelderlicht | klein rondboogje met rooster, in de plint onder elk venster | 3205 | A |
| Hoekgebouw beneden | geboorte ca. 5,4 m, top ca. 5,8 m | 3205, x 700-1000 | B |
| Hoekgebouw verdieping | onderkant ca. 7,2 m, geboorte ca. 10,0 m, top ca. 10,3 m | 3205, x 700-1000 | B |
| Boogstenen om en om licht en donker | | GN8177 | B |

## Waarnemingen

| Nr | Wat | Plek | Waarom | Peiljaar |
|---|---|---|---|---|
| WA7 | Zonneschermen (markiezen) hangen over het boogveld van een deel van de vleugelvensters | GN8177, rechtervleugel; F33035, linkervleugel | ze bepalen het beeld van de vleugels vanaf het plein | 1930: bestaand |

## Het model nu

- Code: `bouwlib/station.py`: `vleugel()`, binnenfunctie `raam()` (r. 214-215); `paviljoen()`, binnenfunctie
  `ramen()` (r. 285-299). De opening zelf: `gevel()` en `_opening()` in `bouwlib/geo.py`. De boog komt uit
  `boogpunten()` (`geo.py` r. 135): dat is al een segmentboog.
- Sleutels in `gebouw.toml`: per vleugel `raam_breedte_m` 1,7, `raam_dorpel_m` 1,35, `raam_geboorte_m` 4,95,
  `raam_boog_m` 0,5; per hoekgebouw `raam_breedte_m` 1,6 en `raam2_dorpel_m` 6,95, `raam2_geboorte_m` 9,9.
  Pijl beneden 0,45, verdieping 0,35 (vast in de code).
- Klopt: segmentboog; hoogten van de hoekgebouwvensters binnen de afleesfout.
- Wijkt af:
  - vleugelvensters ongeveer 0,35-0,55 m te laag (onderkant 1,35 tegen ca. 1,7; geboorte 4,95 tegen
    ca. 5,5 m) en 0,1-0,2 m te smal;
  - het glas loopt door in de boog, in de vleugels met de middenstijl erin (gezien in het aanzicht). Op de
    tekening is het kozijn rechthoekig met een boogveld erboven;
  - in de vleugels twee kalven (op de geboorte en 1,2 m lager); de tekening heeft er één, op ongeveer 40
    procent van boven. De hoekgebouwen hebben in het model één kalf;
  - de boogstenen zijn losse blokken met open voegen; op de tekening een gesloten rollaag met aanzetstenen.
- Ontbreekt: borstwering onder de dorpel, kelderlichten.
- In een aanzicht van het model lijkt het venster daardoor een rondboogvenster (vergelijk
  `v_vleugelraam_strook_x2.png` (lokaal, niet in git) met de uitsnede van 3205).

## Interpretatie

- Het boogveld is op de tekening leeg. Het kan een bovenlicht zonder roeden zijn of een dicht veld; op
  GN8177 is het donker, wat op glas kan wijzen. (C)
- De kleur van de boogstenen (licht en donker om en om) komt van de foto; het materiaal is onbekend, zie 0.3. (C)

## Onderdelen

-

## Open vragen

- Glas of dicht boogveld boven het kozijn?
- Komt het verschil in hoogte (vleugel 0,4-0,6 m) door een fout in het model of door de scheefstand van
  het blad? Opnieuw meten op het stramien van de plattegrond.
- Welke vensters hadden in 1935-1939 zonneschermen?
