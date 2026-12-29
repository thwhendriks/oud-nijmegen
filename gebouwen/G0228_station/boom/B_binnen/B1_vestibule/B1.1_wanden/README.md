# B1.1 Wanden en wandpijlers

*G0228 Station › Binnen › Vestibule › Wanden* · issue: [9](https://github.com/thwhendriks/oud-nijmegen/issues/9) · [terug naar de vestibule](../README.md)

## Wat het is

De twee lange wanden van de vestibule: de perronwand en de pleinwand. Ze zijn geleed door kruisvormige
wandpijlers. Tussen de pijlers liggen nissen met deuren en ramen; boven de pijlers rust de gaanderij (B1.3).

## Tekeningen

| Blad | Schaal | Wat | Uitsnede (volle resolutie) |
|---|---|---|---|
| HUA 959-3210 | 1:50 (118 px/m) | perronwand: kruisvormige pijlers met getrapte hoeken, stam ca. 0,55 m breed, steekt ca. 0,76 m de hal in; nissen van ca. 2,3 m met dubbele deuren (draaicirkels getekend); drie deuren per zijbeuk; achter het plaatskaartenbureau raam-deur-raam met T-pijlers en ingezette ronde responds | x 2050-5850, y 1950-2950 |
| HUA 959-3210 | 1:50 | pleinwand: pijlers steken ca. 0,4 m in; per zijbeuk raam-deur-raam | x 1950-5000, y 3450-4100 |
| HUA 959-3211 | 1:50 | gewelfplan: stammen van de wandpijler naar de gaanderijrand, met dubbele kraagstukjes of zuiltjes aan het eind | x 3900-6100, y 1750-2100 |
| HUA 959-3211 | 1:50 | gaanderijplan, perron- en pleinzijde | x 2000-3700, y 1750-2650 en y 3250-4200 |
| HUA 959-3205 | 1:100 (59 px/m) | voorgevel: lichten per opening, dorpels, deurkroon en banden; de banden liggen op dezelfde lagen als binnen | x 3150-4350, y 3300-4000 |
| HUA 959-3206 | 1:100 (59 px/m) | perrongevel: drie lichten boven elke deur, het middelste hoger; raam-deur-raam achter het bureau; banden | x 3300-4600, y 3800-4200 |

Werkuitsneden (lokaal, niet in git): `t10_achter_links.jpg`, `t10_achter_rechts.jpg`, `t10_voor_links.jpg`,
`t11_gewelf_achter.jpg`.

## Foto's

| Foto | Jaar | Wat | Gebruik |
|---|---|---|---|
| F33161 | 1892 | pleinwand zuid van voren, de scherpste foto van deze wand: raam op x -7,1 en deur op x -10,2 | vormen: boogje per licht, vijf donkere boogblokken, afgeschuinde deurruiten, console, banden |
| F65730 | 1895 | perronwand: bogen onder de gaanderij met een diepe onderzijde | geleding, bogen, hoge banden |
| F65733 | 1892 | hoog venster van de noordelijke zijbeuk aan het plein, van het perron af | nis, blokken, profiel, vensterbank, roeden en hoge banden |
| F65731 | 1892 | perronwand naast de muurzuil: vier banden, tegels, console | hoogten aan het perron |
| GN11218 | 1935 | buitenkant: aan de zuidkant twee deuren en één raam | toestand in het peiljaar |
| HUA-beeldbank 152535 | 1945-1947 | uitgebrande hal: pijlers en bogen staan nog | bevestigt de vorm tot 1944 |
| F65729 | 1895 | naar het noorden: pleinzijde met nis, hoog raam en geschilderd wapen; bogen met verdiepte panelen; middendeur met kraagstenen | nissen, bogen, wanddikte in de dagkanten (W24, W25, W29, W30, W34) |

## Wat we weten

Hoogten in meters boven de vloer van de hal, x en y in modelmaten. Alle maten met bron en methode staan
in `interieur.toml` [wandpijlers] en [wandpijlers.verantwoording].

**Let op sinds #206.** De hoogten van vensters en deuren hieronder zijn gemeten met de vloer op 0,75 m (`gevelpeil_m`). Ze horen bij de gevel en
bleven staan toen de vloer naar 0,64 m ging. In het model liggen ze daardoor 0,11 m hoger boven de vloer dan in de tabel, tot de gevel zelf lager
wordt (beslispunt 0.1.9). Tegels, donkere banden, consoles, pijlers en bogen horen bij de hal en houden de maat uit de tabel. De banden liggen
daardoor tijdelijk 0,11 m lager ten opzichte van de vensters dan op de foto's.

| Gegeven | Waarde | Bron | Betrouwbaarheid |
|---|---|---|---|
| Wanddikte lange gevel | ca. 0,64 m | 959-3210 (ca. 75 px) | A |
| Wandvlak | y 0,72 aan het plein, y 14,91 aan het perron | 959-3210, F65729 | A |
| Stam van de pijler, plein | 0,42 m breed, 0,225 m vóór het wandvlak (blad 0,24, foto 0,22) | 959-3210, F65729 | A |
| Hoeken van de stam | schuine kant van 0,045 m, loopt tussen 0,70 en 0,44 m hoogte uit in een rechte hoek; voeg op 1,2 m | F65729 | B |
| Stam van de pijler, perron | 0,40-0,42 m breed, 0,34 m vóór het wandvlak | 959-3210 | A |
| Voetblok van de stam | één blok, 0,06 m rondom, tot 0,32 m hoog, afgeschuind tot 0,39 | F65729, 959-3210 | B |
| Nis, van de wand naar het glas | haakse sprong van 0,11 m (plein) en 0,135 m (perron), dan een schuine kant naar het glas op 0,25-0,26 m | 959-3210, F65729 | A |
| Hoek van de nis | schuine kant van 0,045 bij 0,05 m, ook om de boog; loopt ca. 0,2 m boven de tegellijst uit in een rechte hoek | 959-3210, F65729, F33161 | B |
| Nis op gaanderijhoogte | plein 0,27 m diep, perron 0,30 m | 959-3211 | A |
| Hoek van de hoge nis | 0,204 m naast het glas, smalle schuine kant van 0,013 m; blad 0,24 m | F65733, 959-3211 | B |
| Boog van de hoge nis, plein | geboorte 9,92, kruin 10,35, straal 1,38 m (hoogten zoals de foto ze geeft) | F65733 | B |
| Boog van de hoge nis, perron | zijbeuk ca. 10,17 tot 10,55; middenbeuk ca. 10,97 tot 11,35 (foto) | F65730 | C |
| Nis naast de klok (risaliet) | geboorte 10,91, kruin 11,41, straal 1,585 m (foto); banden op 7,02; 7,95; 8,85; 9,68 en 10,52, gelijk met de zijmuur | F65729 | A |
| Band boven die nis | onderkant 0,55 m boven de kruin van de nis, 0,21 m hoog | F33161 | B |
| Middenstijl van een hoog venster | 0,20 m van glas tot glas, gelijk aan de gevelkant. Anders gebouwd dan getekend: de bladen geven 0,15 tot 0,185 m. Onder de klok 0,235 m (B). Van plaat tot glas is het daar 0,06 m, tegen 0,11 m op 959-3211 en ca. 0,16 m op F33161: het glas van de gevel ligt er te ver naar binnen (A2.1) | F65733, F33161, 959-3205, 959-3211 | A, onder de klok B, diepte C |
| Boven de hoge vensters | lichte boog met vijf donkere blokken van 0,35 m, die de nis in lopen; dunne voeg 0,305 m om de boog | F65733, F65730, F65729 | B |
| Profiel om een hoog licht | sponning 0,01 bij 0,04 m, vlak 0,04 m, schuine kant naar het glas; voetje 0,14-0,21 m boven de dorpel | F65733, F65730 | B |
| Vensterbank van de hoge vensters | schuin, met twee rijen van tien donkere tegeltjes en een naad van 0,010 m; daaronder 0,14 m vlak pleister tot de voet van de stijl | F65733, 959-3211 | B |
| Roeden van de hoge vensters | zwaar op 7,14, 8,015, 8,89 en 9,60, met steeds een dunne ertussen (foto) | F65733 | B |
| Raam | stenen raamplaat met een schuine kant rond elk licht, voetje van 0,20 m boven de dorpel | F33161, F65729 | B |
| Deur plein | kozijn 0,065 m achter het wandvlak, vleugels nog 0,03 m dieper; ruiten 0,234 m breed, helder, zonder lood | 959-3210; F65729, F33161 | A |
| Opening tussen de pijlers | plein 1,49-1,68 m, perron 1,64-1,88 m | 959-3210 | A |
| Assen van de openingen | plein 7,135, 10,22 en 13,32; perron 0, 3,29, 7,10, 10,20 en 13,30 | 959-3210 | A |
| Achter het bureau | raam, deur, raam | 959-3210, 959-3206 | A |
| Lichten | ramen twee, deuren drie met het middelste hoger; elk met een eigen boogje | 959-3205, 959-3206, F33161 | A |
| Dorpel, tussendorpel, deurkroon plein | 1,00; glas tot 2,985, donkere regel 3,09-3,20; 3,17 | 959-3205, F65729, F33161 | B |
| Dorpel, tussendorpel, deurkroon perron | 1,10; 3,08-3,33; 3,31 | 959-3206 | B |
| Boog boven de lage openingen, op het wandvlak | plein geboorte 4,92 en kruin 5,21; perron 5,07 en 5,49; straal ca. 1,35 m | F65729, F33161 (plein), 959-3206 (perron) | B |
| Tegels en plint | 1,42 en 0,25; lijst en plint lopen de hoek om, de nis in | F65729, F33161 | B |
| Donkere banden plein, onder de gaanderij | 2,20-2,38; 3,03-3,20; 3,78-3,97; 4,50-4,68 | F65729, 959-3205 | A |
| Donkere banden perron, onder de gaanderij | 2,18-2,37; 3,15-3,35; 3,87-4,06; 4,60-4,79 | F65731, 959-3206 | A |
| Donkere banden boven de gaanderij | plein 6,96; 7,87; 8,775; 9,53 en boven de nis 10,76; perron 7,00; 7,93; 8,82; 9,60; 10,65 (onderkant); ze lopen de nis in tot de raamplaat | F65733, F65730, 959-3205, 959-3206 | B |
| Console plein | 0,31 m breed, dekplaat 4,46; daaronder een hol met cannelures, twee blokken, een voluut met hart op 3,92 en een geribde knop van 3,57 tot 3,16 | F65729, F33161 | B |
| Console perron | 0,5 m hoger opgehangen: voluut hart 4,43, dekplaat 4,66; knop 3,68-4,10 (overgenomen) | F65731 | B |
| Muurstuk bij de muurzuil, perron | pleister met drie banden, op 4,06-4,61 m een stenen blok | F65731 | B |
| Lijst onder het gewelfje | baksteen met gepleisterde vakjes van 0,07 m, 0,122 m hart op hart; perron 5,25-5,42 op het schot, 5,105-5,24 op de zijmuur; plein 5,18-5,31 en 4,955-5,10 m | F65731, F65733, F65730, F65729 | B |
| Voorboog plein | vlak segment op rechte benen, geboorte 5,05 en kruin 5,65, dagkant 0,295 m diep | F65729, F33161 | B |
| Voorboog perron | vlak segment op rechte benen, geboorte 5,15 en kruin 5,71 | F65731 | B |
| Boven de lage openingen | lichte boog met vijf donkere blokken | F33161, F65731 | B |
| Onderkant gaanderij | ca. 6,52 m | 959-3205 en F33161 | B |

De "0,55 m breed, 0,76 m diep" die hier eerst stond, is de stam mét plint, gemeten vanaf het deurvlak
in plaats van vanaf het wandvlak.

## Waarnemingen

| Nr | Wat | Foto en plek | Waarom |
|---|---|---|---|
| W24 | Onder de grote bogen, in de dagkant, liggen lange verdiepte rechthoekige panelen, minstens twee per boog. De rug van de boog is getand, de stenen zijn licht. | F65729, x 1260-1640, y 1000-1520 | ontbreekt in het model; de diepte van de dagkant toont de dikte van boog en wand |
| W25 | Boven de middendeur dragen twee uitgehakte kraagstenen met een hangend ornament de boog. | F65729, x 1090-1370, y 1640-1850 | beeldbepalend op ooghoogte |
| W29 | In een hoge rondboognis in de bovenzone, naast het hoge raam aan de noordkant, is het wapen van Nijmegen geschilderd: een dubbelkoppige adelaar met borstschild onder een keizerskroon, in loofwerk. | F65729, x 1680-1915, y 360-1120 | was niet bekend; heeft nog geen eigen dossier |
| W30 | Het hoge raam heeft twee lichten met een rondboog en kleine rechthoekige ruitjes. De lage ramen naast de middendeur hebben ruitvormig lood. De dagkanten zijn diep en gebandeerd. | F65729, hoog raam x 2180-2448, y 280-1100; lage ramen x 1450-1520, y 1600-2140 | twee glaspatronen; zie ook A2 |
| W34 | Links van het tochtportaal een grote rondboognis met een glad gepleisterd veld, met een donkere band op de hoogte van de kampfer. | F65729, x 1620-1980, y 1170-1700 | de nissen ontbreken in het model |

- Zie ook W12 in B1.12 over de banden in de wanden, en W28 over de bogen.

## Het model nu

- Code: `bouwlib/interieur_inrichting.py`: `nissen` (wandvlak, haakse sprong, neggen, glas), `raamwerk`
  (stenen raamplaat met schuine kanten of een profiel, voetjes en boogjes), `tegeldorpel` (vensterbank van een hoog venster), `pleindeur`, `wandpijlers`, `langewand` (tegels, banden,
  boogblokken) en `wandwerk`. Aangeroepen uit `bouwlib/interieur.py` (`wand`, `dozen`).
- Alles onder de gaanderij staat in `bouwlib/interieur_voorbogen.py`: `voorboog`, `gewelfje`, `schot`, `bloklijst`, `console`
  (perron), `voluutconsole` (plein) en `muurconsole`. De drie voorbogen van het middendeel (B1.3) gebruiken dezelfde vormen.
- Maten in `interieur.toml` [wandpijlers], met [wandpijlers.plein] en [wandpijlers.perron].
- 43.000 driehoeken voor de lange wanden en de voorwand van het risaliet samen (`wandwerk`, volledig model).
- Snede op 2,0 m boven de vloer: pijlers, stammen, dagkanten en openingen liggen binnen 0,05 m op 959-3210.
- Wijkt nog af, hoort bij een ander onderdeel: de kopwanden sluiten bij het plein 0,18 m naast de tekening aan (B1.2).

## Interpretatie

- De zuidelijke en de noordelijke helft van 959-3210 verschillen tot 0,05 m. Het model neemt het gemiddelde.
- **Diepte van de pleinwand.** Eerder stond hier dat F65729 de wand 0,1 tot 0,2 m dieper legt dan 959-3210. Dat klopt
  niet: de camera uit [camera] staat 0,4 graden te scheef. Met camera en wand samen opgelost geeft de foto y 0,70
  (spreiding 0,015) en het blad 0,725. Het model staat op 0,72. Wat ontbrak was vooral het reliëf: de haakse sprong in
  de nissen, de raamplaat en de schuine hoeken van de pijlers.
- F33161 geeft op de pleinwand hoogten die 4 tot 6 procent lager uitkomen dan F65729. De voorgevel
  (959-3205) bevestigt F65729, dus daar komen de hoogten vandaan. F33161 is gebruikt voor de vormen.
- **Uiterst zuidelijke opening aan het plein (x -13,3): een deur.** 959-3210 en 959-3203 tekenen een raam.
  959-3205 en GN11218 (1935) tonen een deur, en de Arnhemsche Courant van 29-3-1894 meldt de wijziging. Het
  model volgt het peiljaar. Dit hangt aan beslispunt 0.1.3.
- De hangknop aan het perron is op geen foto te zien en overgenomen van het plein (C).
- **Voorbogen en consoles aan het plein opnieuw gemeten (issue 117).** Beide wanden hebben hetzelfde type boog: een vlak segment op
  rechte benen, met vijf blokken en een rol op de hoek. Aan het plein zit er een ander type console onder dan aan het perron.
- **Perronwand opnieuw gemeten (issue 117).** De camera van F65731 stond eerst te hoog. Daardoor lagen de banden 0,08 tot
  0,10 m te hoog, de console 0,14 m, en leek de voorboog op die van het plein.
- **Hoge vensters (issue 205).** Alles om het venster is gemeten op F65733 (plein) en F65730 (perron). De vensters staan in de gevel vast, en
  die is ten opzichte van de hal 3 tot 4 procent hoger dan op de foto's. Daarom liggen boog, blokken en lichten vast tegen de kruin van het
  gevelraam, en komen roeden en voet rechtstreeks uit `gebouw.toml` (functie `gevelmaten`). Ze schuiven mee als de hoofdmaten veranderen. De banden horen bij de wand en volgen de foto. Tot de gevel is verlaagd staat het venster
  0,2 tot 0,35 m hoger dan op de foto, en houden de onderste twee blokken aan het plein 0,33 m afstand tot de vierde band, waar ze op de foto op
  staan.
- **Mee te nemen in de ronde met de hoofdmaten.** In `interieur.toml`, onder `[wandpijlers]` tenzij anders genoemd; hoogten boven de vloer:

  | Wat | Bij een lagere gevel |
  |---|---|
  | roeden, voet, nis, boogblokken, lichten en band boven de hoge vensters | schuiven vanzelf mee |
  | `raam_m`, `deur_m` en `koppen_m` (plein, risaliet en perron); `koppen_m` en `driehoek_m` in `klok` | met de hand verlagen: dit zijn vaste getallen |
  | `banden_m`, `hoge_banden_m` en `banden_m` in `[schilderingen.wang]` | blijven staan: gemeten op foto's, ze horen bij de hal |

- **Zakt de vloer eerder dan de gevel** (issue 206 vóór de ronde met de hoofdmaten), dan raakt de bovenste band aan het plein tijdelijk de nis: de band komt
  op 11,40 m boven het trottoir en de kruin van de nis ligt nog op 11,47 m. De code laat de band dan boven elke nis weg. Met de lagere gevel ligt de kruin op
  ca. 10,99 m en loopt de band weer door, zoals op F65733. Berekend, niet gebouwd.
- **Roeden en banden liggen op de foto bijna gelijk.** Op F65733 liggen de zware roeden op 7,14, 8,015, 8,89 en 9,60 m, en het hart van de banden op dezelfde
  wand (plein) op 7,05, 7,96, 8,865 en 9,63 m. De twee lopen dus niet precies gelijk: het verschil gaat van 9 cm onderaan naar -3 cm bovenaan. Aan het perron
  liggen de vier banden 3 tot 7 cm hoger dan aan het plein.
- **Wat de gekozen hoogten hier doen** (goot 12,65 m, beslispunt 0.1.9; vloer 0,64 m, issue 206). Berekend met de vier zware roeden op F65733, niet gebouwd:

  | Stand | Roeden ten opzichte van de foto |
  |---|---|
  | nu | 0,22 tot 0,31 m te hoog |
  | gevel lager, wanden van de hal blijven op hun plek | 0,10 tot 0,14 m te laag |
  | gevel lager, de hele hal zakt met de vloer 0,11 m mee | van 0,03 m te laag tot 0,01 m te hoog |

  Dat past dus alleen als banden, zuilen en gaanderij meezakken met de vloer. Het is een zwakke toets: is de hal 1% hoger dan nu in het model, dan verschuift de
  uitkomst 0,08 m.
- Op F65733 ligt onder het venster een donkere strook van 1,7 m op de vloer tegen de wand. Hij steekt over de vloerrand en stopt midden onder de nis:
  een losse plank uit de bouwtijd. Hij is niet gemodelleerd.
- De neggen lopen scheef naar het buitenglas, omdat de gebouwde gevel (A1.3) tot 0,3 m naast de plattegrond
  staat.

## Onderdelen

- Nog niet opgedeeld. Als het groot wordt: B1.1.1 perronwand, B1.1.2 pleinwand.

## Open vragen

- **De perronwand is in het model 0,12 m te dun.** 959-3210 tekent hem 0,54 m dik, van het wandvlak in de hal tot de muur aan het perron, met de lisenen
  er nog 0,12 m vóór (twee deuren, 354 px/m op de vergroting: 0,537 en 0,554 m; met de rek van het blad 0,53 m). In het model is dat 0,41 m, omdat de
  0,53 m bij de hoofdmaten (0.1.9) vanaf de lisenen is geteld. De gevel zelf klopt: het blad van een deur ligt 0,26 m achter de muur, getekend 0,25 m.
  Wat ontbreekt gaat dus van de nis in de hal af: het deurblad ligt daar 0,10 m achter het wandvlak in plaats van 0,23 m. De sprong van de
  nis is daarom 0,057 m in plaats van 0,135, zodat plaat en kozijn vóór de ruit staan (`nisdiepte`). Helemaal goed komt het pas als de hal 0,12 m ondieper
  wordt of de perrongevel opschuift. Dat raakt alle hoofdmaten en is hier niet gedaan.
- Het Algemeen Handelsblad van 8-8-1894 schrijft, direct na de loketten in de hal: "het beneden gedeelte
  der wanden is met geschilderde tegels bekleed", met een gekroonde W, het zinnebeeld van de stoomdienst en
  een oranjeappel. Het tegelwerk uit Makkum (zie 0.2.8) is te zien op F65731, F65730, F65729 en F33161.
  Op het volle vlak zitten vier herhalingen, onder het pleinraam twee. De maatvoering volgt de bestaande
  plint, lijsten en nissen van de wandpijlers. [HUA 172199](https://hetutrechtsarchief.nl/beeldmateriaal/detail/ff433b1f-5688-59fa-e053-8f04000a0542)
  uit 1941 toont links van de balie de rechte voegen, de geschilderde bladranden en de donkere ronde lijst.
  De precieze beschildering, kleuren en verdeling van de emblemen blijven onzeker. Zie
  [de verantwoording bij de tegel](../../../../texturen/makkum/README.md).

- Twee deuren of raam en deur aan de zuidkant van het plein: beslispunt 0.1.3.
- Voor de buitenkant (A2.1): de voorwand van het risaliet ligt binnen op 2,16 m van de gevel, op 959-3210 en 959-3211 op 2,21 m. De tabel met alle maten
  staat in [A2.1](../../../A_buitenkant/A2_middenrisaliet/A2.1_diepte_en_penanten.md). Binnenvlak, glas en gevel moeten samen verschuiven; alleen het binnenvlak
  verzetten brengt het glas voor het betimmerwerk van de vensters. (Hier stond 2,255 tot 2,29 m: dat is de trede bij het deurkozijn.)
- Voor de buitenkant (A1.3), gezien bij het nameten: `bovenlicht_top_m` 4,65 ligt lager dan de bovenlichten
  binnen; achter het bureau heeft de perrongevel deuren op x ±3,35 waar 959-3206 ramen tekent; de lage
  openingen staan 0,1 tot 0,3 m naast de plattegrond.
