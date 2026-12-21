# F5 Topgevel met rechte deklijst

*G0228 Station › Terugkerende elementen › Topgevel met rechte deklijst* · issue: nog aan te maken ·
[terug naar de terugkerende elementen](README.md)

## Wat het is

De puntgevels van het hoofdgebouw: een steil driehoekig front met rechte, schuine deklijsten van
natuursteen, bovenin een klein pinakeltorentje (een vierkant schachtje met kapje en makelaar), op de
bredere gevels pinakels op de schouders, en in het vlak een smal middenvenster (vaak een balkondeur met
ijzeren hek) tussen blinde rondboognissen. Op geen enkel blad is een topgevel getrapt.

De kleinere topgevels staan op een dakhuis: een stuk gevel dat met verticale zijkanten door de goot
heen omhoog loopt en daarboven de puntgevel draagt.

| Uitvoering | Dossier | Wat de tekening toont |
|---|---|---|
| Middenrisaliet aan het plein | [A2.2](../A_buitenkant/A2_middenrisaliet/A2.2_topgevel_plein/README.md) | grote topgevel met lantaarn, eigen dossier |
| Middenrisaliet aan het perron | [A2.3](../A_buitenkant/A2_middenrisaliet/A2.3_topgevel_perron.md) | grote topgevel, eenvoudiger |
| Vleugelrisalieten | [A5.2](../A_buitenkant/A5_linkervleugel/A5.2_vleugelrisaliet.md), [A6.2](../A_buitenkant/A6_rechtervleugel/A6.2_vleugelrisaliet.md) | dakhuis van ca. 3,2 m breed |
| Dakhuizen van de hoekgebouwen, voor en achter | [A7.1](../A_buitenkant/A7_zuidelijk_hoekgebouw/A7.1_dakhuis.md), [A8.1](../A_buitenkant/A8_noordelijk_hoekgebouw/A8.1_dakhuis.md) | dakhuis van ca. 3,6 m breed |
| Stenen dakkapellen op de zijschilden van de middenbouw | [A1.2](../A_buitenkant/A1_middenbouw/A1.2_zijschilden_dakkapellen.md) | klein puntfront, zelfde vormtaal |

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3205 | 1:100 (59 px/m) | topgevel middenrisaliet, scherp | x 3580-4580, y 2420-3320 |
| HUA 959-3205 | 1:100 | vleugelrisaliet links | x 2230-2420, y 3200-4020 |
| HUA 959-3205 | 1:100 | vleugelrisaliet rechts met postingang | x 5720-5930, y 3150-3990 |
| HUA 959-3205 | 1:100 | dakhuis zuidelijk hoekgebouw | x 840-1070, y 2740-3290 |
| HUA 959-3205 | 1:100 | dakhuis noordelijk hoekgebouw | x 6870-7090, y 2690-3250 |
| HUA 959-3206 | 1:100 (59 px/m) | topgevel middenrisaliet aan het perron | x 3610-4260, y 2690-3380 |
| HUA 959-3209 (doorsnede GH) | 1:50 (118 px/m) | stenen dakkapellen met puntfront op het zijschild | x 3000-4400, y 2600-3300 |

Werkuitsneden (lokaal, niet in git): `vg_topgevel_detail.jpg`, `vg_linkervleugel.jpg`,
`vg_rechtervleugel.jpg`, `vg_links_paviljoen.jpg`, `vg_rechts_paviljoen.jpg`, `pg_midden.jpg`,
`gh_dakkapellen.jpg`.

## Foto's

| Foto | Jaar | Wat je ziet | Gebruik |
|---|---|---|---|
| GN8177 | ca. 1930 | topgevel middenrisaliet met rechte deklijsten, pinakels en lantaarn; vleugelrisaliet rechts met rechte deklijsten en pinakel | bevestigt de rechte vorm in het peiljaar |
| GN8178 | ca. 1930 | vleugelrisaliet rechts, dichterbij | idem |
| F33189 | 1935 | linkerdeel van het gebouw schuin; de geveltjes lijken getrapt, maar het beeld is klein (1626 px breed) | zie WA12 |

## Wat we weten

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Vorm van de deklijst, alle topgevels | recht, niet getrapt | 3205, 3206, 3209, GN8177 | A |
| Vleugelrisaliet links: breedte | ca. 3,2 m | 3205 | B |
| Vleugelrisaliet links: verticale zijkanten tot | ca. 9,2 m | 3205 | B |
| Vleugelrisaliet links: nok van het front, top pinakel | ca. 11,3 m, ca. 13,8 m | 3205 | B |
| Vleugelrisaliet rechts: zijkanten, nok, top pinakel | ca. 9,3 m, ca. 11,5 m, ca. 14,1-14,3 m | 3205; logboek ronde 14 (14,3) | B |
| Dakhuis hoekgebouw: breedte | ca. 3,6 m | 3205 | B |
| Dakhuis hoekgebouw: zijkanten, nok, top lantaarn | ca. 16,6 m, ca. 19,2 m, ca. 21,3 m | 3205 | B |
| Middenrisaliet: zie A2.2 en A2.3 | | | |

## Waarnemingen

| Nr | Wat | Plek | Waarom | Peiljaar |
|---|---|---|---|---|
| WA1 | De topgevel van het middenrisaliet heeft rechte schuine deklijsten met pinakels erop en een smal lantaarntorentje bovenin | GN8177, x 1450-2250, y 300-1300; 3205 | het silhouet dat vanaf het plein het eerst opvalt | 1930 gelijk aan 1892 |
| WA12 | Op F33189 lijken het geveltje van de linkervleugel en de stenen dakkapellen op het zijschild van de middenbouw getrapt | F33189, x 600-1400, y 180-680 | spreekt GN8177 en de tekening tegen | vermoedelijk pinakels en ornament die op lage resolutie als treden lezen |

## Het model nu

- Code: `topgevel()` in `bouwlib/station.py` r. 31. **De standaard is `trappen=True`** (r. 31). Bij
  `B.detail >= 1 and trappen` (r. 45) worden langs beide schuine zijden treden van natuursteen gelegd
  (r. 46-53), zodat elke topgevel een trapgevel wordt.
- Aanroepen:
  - r. 240, `vleugel()`: de vleugelrisalieten, zonder `trappen` → getrapt;
  - r. 306, `paviljoen()` binnenfunctie `dakkapelgevel()`, gebruikt in r. 327 (voor) en r. 332
    (perron): de dakhuizen van de hoekgebouwen → getrapt;
  - r. 412-413, `perronzijde()`: de topgevel van het middenrisaliet aan het perron, met `trap_h=0.9`
    → getrapt;
  - r. 480-481, `volume()`: de bijgebouwen, met `trappen=v.get("trapgevels", False)`. Die mogen getrapt
    zijn (D1, D2); dat staat los van dit element.
- De topgevel van het middenrisaliet aan het plein wordt niet door `topgevel()` gemaakt, maar door
  `risalietgevel()` in `bouwlib/topgevel.py` r. 113, met rechte deklijsten (`afdek()`, r. 53 en 221-222).
  Die klopt.
- Gevolg in het vooraanzicht: de getrapte perrongevel steekt boven de deklijst van de pleingevel uit. Te
  zien als je `v_midden.png` naast `v_topgevel_alleen_voor.png` legt (alleen wat vóór y = 4 ligt) (lokaal,
  niet in git).
- Wijkt verder af:
  - de dakhuizen van de hoekgebouwen zijn één hoge getrapte driehoek vanaf de goot (12,0 tot 19,0 m). De
    tekening heeft verticale zijkanten tot ca. 16,6 m en pas daarboven de punt;
  - de vleugelrisalieten idem: punt vanaf 7,55 m tegen verticale zijkanten tot ca. 9,2 m;
  - één venster in het vlak in plaats van een balkondeur tussen blinde nissen.
- Sleutels in `gebouw.toml`: per vleugel `topgevel_breedte_m`, `topgevel_hoogte_m`, `topgevel_pinakel_m`; per
  hoekgebouw idem; middenrisaliet `achter` (perron).

## Interpretatie

- De treden kwamen in het model vermoedelijk uit een vroege lezing van foto's (zoals F33189), waarop
  pinakels en hogels als treden lezen. (C)

## Onderdelen

-

## Open vragen

- Waren er hogels (kruisbloemen) langs de deklijsten? Op 1:100 is daar niets van te zien.
- Is het middenvenster van de dakhuizen een balkondeur met hek of een venster met borstweringshek?
