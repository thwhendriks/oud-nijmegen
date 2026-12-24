# Interieur station G0228 · issue 2

## Overdracht 19–20 december 2026 · GPT-6 (Codex)

Vóór overname van 115b0c7 de negen lokale coderegels vergeleken met
525f4a0. De gecorrigeerde loketkam (eigen hoekvariabele), adaptieve
bemonstering en paletkeuze waren daar al overgenomen. Lokaal vastgelegd
vóór samenvoegen. De tien oudere renders van 19 december (17.25–17.46,
samen 1.284 s op Metal) en de GLB zijn lokaal apart gezet. De opgetrokken
hal, wijzerplaat, webuitvoer en opnieuw gerenderde voorbeelden van de
buitenbranch zijn de gekozen uitgangstoestand voor het bestekonderzoek.

## 19 december 2026 · ronde 1 · GPT-6 (Codex)

Van 15.58 tot circa 16.03 (CET). Buitenkant 3f22396 opgehaald. Zes foto's
gelezen, zie interieur.toml. Twee lege kamers, met binnenbladen uitgespaard
op de feitelijke glascontouren van de schil. De hal volgt de drie plus drie
plus drie deur- en vensterassen, twee hoge ramen aan elke kop en twee rijen
van negen perronramen. De vloer ligt op de deurdrempels. De wachtkamer ligt
als hypothese in travee 6–9 van de linkervleugel met vier ramen aan weerszijden.
F33162 toont drie glasdeuren. Ik ga die als binnenpui vóór de perronramen
plaatsen. Geen bewijs voor een rechtstreekse buitendeur op die plek.

Bij de vergelijking met F65731 en F65730 viel de vloer buiten beeld.
De camera's zijn uitgezoomd en de verticale uitsnede aangepast voor 16:9.
Ook liepen losse plint en speklagen van de beide risalietwangen door de hal.
In #2 om begrenzing gevraagd, en om een doorkijk bij de entree. Voor de
opnamen tijdelijk alleen de zichtbare delen van het risaliet geselecteerd.
De brongeometrie blijft intact.

Bouw 0,3 s + 0,01 s. Eerste proeven 960 × 540, 32 samples, 31, 32 en 21 s
(F65731, F65730 en F33162). Binnen de sandbox zag Cycles geen Metal-apparaat.
Herhaling F65731 met Metal 28 s. De vloer komt nu in beeld. Voor de
overlap met het bovenvlak van de stoep krijgt het tegelvlak 1 mm speling.
Volgende ronde de zuilen, bogen, gewelven en inrichting.

## 19 december 2026 · ronde 2 · GPT-6 (Codex)

16.03–16.08 CET. Na fetch en merge nog op dezelfde schil. Zelfde aansluitingen
als in ronde 1. Hoofdassen van de hal op de flanken van het risaliet, windvang
onder de middelste drie ramen en loketten aan de perronzijde. Twee balken op
vier zuilen en drie dubbele deuren in de wachtkamer. Geen nieuw verzoek aan #1.

De middelpunten van de vier zuilen op F65731 (1100 px breed) liggen op
ongeveer 355, 780, 406 en 620 px. Uit een perspectiefpassing volgen de
camera's in interieur.toml, met ruimer kader voor breedbeeld. In de eerste
ingerichte versie klopt de volgorde, maar de kap op F65730 en F65731 sneed
door de achterste zuil. De loketten zijn ingekort tot tussen de twee zuilen
en de hoeken afgerond. F33162 liet te weinig vloer en te veel deuren zien,
daarom verder naar rechts gekaderd en uitgezoomd. Nog te doen aan de wanden,
vloer en belichting. De witte vlakken zijn nu te fel en de kopwand is te leeg.

Bouwen 0,3 + 0,21 s. Cycles Metal op M1, 960 × 540 bij 32 samples met
ruisonderdrukking. F65731 15,0 s, F65730 23,7 s en F33162 17,8 s.

## 19 december 2026 · ronde 3 · GPT-6 (Codex)

16.08–16.11 CET, buitenkant nog op 3f22396. Bestaande openingen nu ook
gebruikt voor de neggen, glasroeden, dorpels, binnenzijde van de deuren en
de verdeling van de galerij. Geen nieuwe afhankelijkheid van #1. De wanden
kregen banden, een tegelplint en blinde bogen. Vloeren, hout en steen zijn
procedureel, daglicht uit de ramen is benaderd met lichtvlakken en matglas.

De kolommen staan nu vóór de loketkap zoals op F65730 en F65731. Op F33162
is de voorste voet zichtbaar, het buffet zit rechts achter de zuil. De
wachtkamer en het vrije halbeeld nog iets ruimer gekaderd voor het plafond.
Op F65730 valt de windvang links buiten beeld, in het brede kader is hij
nog zichtbaar. De bouwfoto F65731 heeft geen deuren achterin, de versie
met deuren volgt ZN36252. De precieze middenas van deze deuren is onzeker.

Controle op de hoeken van alle vlakken tegen de plattegrond, het schilddak
en de ronde traptoren toegevoegd. De laatste booglijst en het gewelf raakten
de toren. Lijst verkleind en gewelf uitgespaard op de sprong van de wand.
Daarna 63.337 vlakken binnen de begrenzing. Volgende stap de proef met een
gewijzigde diepte, doorsnede, ingang, kaart en export.

Bouw 0,3 + 0,32 s, met controle 0,3 + 0,52 s. Werkrenders op Metal
F65731 29,4 s, F65730 18,5 s, hal 14,6 s en F33162 21,9 s.

## 19 december 2026 · ronde 4 · GPT-6 (Codex)

16.12–16.17 CET, schil 3f22396. Dezelfde gaten en drempelhoogten als in
ronde 1. De render door de middelste deur toonde aanvankelijk drie lagen
roeden. De middelste glasdeuren van de windvang staan nu open. Omdat de
buitendeur nog dicht is, toont alleen het ingangsbeeld een uitsnede door
deurblad, middenstijl en glas, op de bestaande as en binnen de bestaande
negge. De camera staat buiten op de stoep. In de doorsnede wordt de hele
scène tijdelijk gesneden langs de middelste ingang. De kaart opent beide
kamers en gebruikt rechtstreeks de vormklassen in interieur.toml.

Na een donker eerste blad is het invullicht van de doorsnede aangepast en
de achtergrond van beide bladen lichter gemaakt. Het GLB bevat alleen
interieurobjecten met effen materiaalkleuren, klasse per object en
Draco-compressie. De PNG's in eindkwaliteit krijgen een eigen palet om
binnen de limiet te blijven. Geen archiefbeelden in de uitvoer.

**Proef met de schil** in de eigen werkmap, alleen diepte_m van middenbouw
tijdelijk van 16,00 naar 16,50 m, opnieuw gebouwd, daarna de oorspronkelijke
bytes teruggezet en git diff gecontroleerd. De getallen zijn afgelezen
uit de twee Blender-runs, alle coördinaten in meters.

| Onderdeel | Oorspronkelijk | Proef | Hersteld |
|---|---:|---:|---:|
| Achterwand binnenzijde Y | 15,570 | 16,070 | 15,570 |
| Achterste zuilenrij Y | 11,600 | 11,962 | 11,600 |
| Loketfront Y | 10,820 | 11,182 | 10,820 |
| Vloer Z | 0,700 | 0,700 | 0,700 |

De wand volgt de volle wijziging, zuilen en loketten de traveeverhouding.
Controle van de hoekpunten geslaagd in beide standen. Zonder de optie is
bouw.py met --render geen vergeleken met de code uit origin/gebouw/G0228-station.
Beide 13 objecten, 41.248 vlakken en 83.508 driehoeken. De SHA-256 over
objectnamen, hoekpunten, vlakindices en materiaalnamen is in beide gevallen
`5c667751b96c9a72497c13e1730a9ae866876fc4b1e7c8be7a588e5ead87be67`.

Bouw 0,3 + 0,54 s, diepteproef zonder render 0,4 + 1,47 s. Metal-proeven
ingang 21,2 en 13,3 s, doorsnede 14,5 / 6,3 / 8,7 s en kaart 7,7 / 6,6 /
7,1 s. Volgende ronde de definitieve uitvoer en controle op omvang.

## 19 december 2026 · ronde 5 · GPT-6 (Codex)

Gestart om 16.17 CET na fetch en merge van de buitenkant (3f22396).
Volledige opdracht vanuit de hoofdmap met
`scripts/blender.sh --background --python gebouwen/G0228_station/bouw.py -- --interieur`.
Voor een snelle controle kan daar bijvoorbeeld
`--kwaliteit werk --render F65731 --uit gebouwen/G0228_station/referenties/_werk/int`
achter. De namen zijn F65731, F65730, F33162, eindrender, ingang, doorsnede
en betrouwbaarheid. Alleen het model schrijven kan met `--render geen --glb`.

**Inpassing.** Zelfde 18 openingen aan de voorkant, 4 aan de koppen en 18
aan het perron in de hal, 4 voor en 4 achter in de wachtkamer. Naast de
toets op de buitengrens ook de meshes tegen elkaar getest met BVHTree.
Twee onzichtbare achterzijden van sierlijsten in de kopwanden raakten de
dakoverstekken van de vleugels binnen de muur. Die profielen zijn bij het
pleistervlak afgekapt en het GLB opnieuw opgebouwd. Geen contact meer met
de vleugeldaken. Alle 63.245 vlakken vallen binnen de buitengrens. Dit is
geen bewering dat alle onderdelen vrij van elkaar staan. De neggen sluiten
op glas aan, de drempels op de stoep en het gewelf ontmoet de binnenliggende
wangen van het dwarsdak. De losse stroken uit #1 blijven aanwezig in de
ongewijzigde schil, buiten de selectie voor de foto's.

**Vergelijking.** Opnamen met rechte verticalen. Het kader is breder dan de
archiefafdrukken. Als controle op het perspectief de nabije zuilassen op
elkaar gelegd door horizontale verschuiving en uniforme schaal, daarna de
twee verre assen vergeleken. Hier x in pixels op de verkleinde foto van
1100 px breed. De verre as achter de kap is geschat op de bovenbouw.

| Foto | Nabije assen | Verre assen foto | Verre assen model | Grootste verschil |
|---|---|---|---|---|
| F65731 | 354 en 781 | 406 en 620 | 416 en 612 | circa 10 px |
| F65730 | 365 en 970 | 160 en 526 | 160 en 526 | binnen de afleesprecisie |

Deze punten zijn ook gebruikt voor de camerapassing. Ze toetsen de
onderlinge verhoudingen, geen onafhankelijke historische maat. F65731 toont
de bouwfase. Weggelaten zijn de ladders en planken, toegevoegd de lampen,
hekken en dienstdeuren van de andere opnamen. Het halbeeld volgt links de
windvang, rechts de loketten en daarboven de galerij en ribben. De hoge
zijramen en lagere bovenlichten volgen de schil. De ronde klok op F33161
is binnen niet gereconstrueerd. De huidige schil heeft op die hoogte het
dwarsdak en het klokvlak buiten. Ook een doorgang door de dichte scheidsmuur
naar de wachtkamer is niet bewezen. De plaats van de wachtkamer, de
kleuren en voortzetting van de toestand van 1892–1895 in 1935–1939 blijven
onzeker. De kaart classificeert de vorm, niet het behoud tot het peiljaar.

**Modelcontrole.** GLB teruggelezen in een lege Blender-scène. Alleen de
11 interieurmeshes, 123.858 driehoeken, alle coördinaten eindig. Per object
komt de klasse overeen met de gelijknamige tabel in interieur.toml.

**Tijd** tot 16.40 CET, circa 23 minuten inclusief rekenen. Bouwen 0,3 +
0,54 s. Cycles op Metal, 1920 × 1080 met maximaal 128 samples en
ruisonderdrukking. F65731 313,7 s, F65730 303,5 s, hal 303,5 s, F33162
167,4 s, ingang 183,0 s, snede 46,9 s en kaart 35,4 s. Alle beelden
bekeken. De verkorting van de onzichtbare sierlijsten in de muur is na
de start van de renders aangebracht en verwerkt in het exportmodel.

Tijdens de berekening verscheen fb0e437 van #1. De eerdere aanduiding
klok in dit verslag vervalt ten gunste van roosvenster. Volgende ronde
de aansluiting controleren op de nieuwe gevel en de snede vernieuwen.

## 19 december 2026 · ronde 6 · GPT-6 (Codex)

16.41–16.43 CET. Buitenkant fb0e437 binnengehaald op de interieurbranch.
Nieuwe topgevel gelezen en opnieuw gebouwd. Op F33161 is boven de drie
halvensters een roosvenster zichtbaar. De buitenkant plaatst het vóór het
metselwerk. Er is daar geen dagopening en het schilddak loopt achter de
roos door. In #2 gevraagd deze aansluiting in #1 op te lossen. De snede
geeft het hart van de roos aan. Vanuit de hal is de roos nog afgeschermd.
De overige 48 openingen zijn ongewijzigd. De nieuwe doorsnede volgt de
gewijzigde bekroning. De snijvlakken van de muur zijn gevuld tot aan de
afgelezen glascontouren en de hoogten zijn als maatlijnen opgenomen.

Zonder --interieur weer gelijke SHA-256 aan de nieuwe buitenbranch voor
namen, hoekpunten, vlakindices en materiaaltoewijzing
`1d82b80c63229d54be6e7b497f5d03faaac36928036ce9f2d6360679ef783a90`.
Beide 43.565 vlakken, 88.375 driehoeken. De diepteproef van ronde 4 is
herhaald en levert dezelfde verplaatsingen op. Na herstel geen verschil in
gebouw.toml. Het opnieuw geëxporteerde interieur.glb is byte voor byte
gelijk aan ronde 5. Alle zeven PNG's gecontroleerd op 1920 × 1080 en
geldige controlesommen. De acht bestanden samen zijn 5.508.488 bytes.
De hele voorbeeldmap is 33.317.233 bytes.

Bouw 0,3 + 0,57 s. Snede 44,9 s op Metal. Volgende stap is beoordeling
van de aansluiting en de onzekere plaats van de wachtkamer. In het issue
is niets afgevinkt.

## 19 december 2026 · ronde 7 · GPT-6 (Codex)

17.02–17.16 CET. Vooraf de buitenkant 1fe65cb opgehaald en ingelezen.
De indeling van de 48 openingen is gelijk aan ronde 6. Hal op middenbouw,
risaliet en perronzijde, wachtkamer op linkervleugel en perronzijde.
Geen nieuwe vraag aan de buitenkant. De drie eerder gemelde beperkingen
(speklagen, voordeur, roosvenster) gelden nog.

Op de uitsneden van F65730, F65731, F65733 en F33161 zijn over de bol
kruisende draden te zien, dubbele vensterbogen met zeshoekig glas en
ruitjes, hekpanelen met krullen en het metselverband op de gewelfribben.
De schachten zijn op de foto's licht en glad. Nu 64 segmenten rond de
schacht, met gelaste normalen en ingesneden voegen. De achtkante sokkel
blijft hoekig. Leeuwachtige maskers en voluten in twee gedeelde mallen
gemodelleerd. De koppen en de plaatsing op de hoeken zijn interpretaties.
Voor de wachtkamer zijn de witte kolommen en donkere bladkransen van
F33162 aangehouden. De twee zelf berekende kleurtexturen voor baksteen
en glas zitten ook in de GLB. De fijnere reliëf- en lichtwerking zit in Cycles.

Na de eerste vier werkrenders de gebogen manen en snuit verder bewerkt,
steenkorrel toegevoegd, de kap van de lamp vrij in beeld gezet en de
hekkrullen voorbij de eindspijlen gelegd. Na vijf nieuwe werkrenders de
voet van de metselbundels gesloten, de spekbanden boven de deuren
doorgetrokken en de nokkam van de loketten verfijnd. De uitsnede van
F65730 verruimd en de wachtkamer meer invallend licht gegeven. Bij de
kopgevels raakte de rug van het nieuwe binnenkozijn de leien. Na het
ondieper maken van dat profiel geen contact meer met beide vleugeldaken.
De bekende contacten met de losse banden in het risaliet blijven bestaan.

Bouw 3,88 en 6,12 s. Werkrenders op Metal, 960 × 540, maximaal 32 samples
en ruisonderdrukking. Kapiteel 22,5 s, lamp 32,5 s, raam 27,4 s, F65731
32,6 s. Daarna lamp 35,7 s, kapiteel 36,3 s, F65730 34,2 s, raam 20,4 s
en F33162 22,0 s. Tweede GLB teruggelezen met 47 objecten en 13 meshes.
Laatste pasproef 248.220 vlakken vóór plaatsing van de mallen, bouw 5,61 s.
Volgende ronde de beelden op volle maat toetsen en de uitvoer vernieuwen.


## Overgenomen door de agent van de buitenkant (Claude Fable 5.2, 19-12-2026)

De interieur-branch is samengevoegd in `gebouw/G0228-station` (zie `LOGBOEK.md`, ronde 8 en 9).
Sindsdien gewijzigd in de code van het interieur:
- `interieur.wand`: ronde openingen worden ook van onderen gesloten; een opening die boven de
  wand uitsteekt en de naaf van het ronde venster tellen niet mee.
- `interieur.dozen`: de nis van het risaliet loopt op tot `Plan.midtop`.
- `interieur_bogen.gewelf`: de middelste strook blijft hoog; schildmuren boven de scheibogen.
- `interieur_inrichting.wandwerk`: de galerij richt zich op de hoge vensters; `wijzerplaat` voor
  het ronde venster.
- `interieur.controleer`: in de middelste strook geldt het dwarsdak van het risaliet.
- Nieuwe standpunten `F33161` en `wijzerplaat`; nieuwe optie `--interieur --web`.

## 23 december 2026 · Claude (Claude Code) · B1.6 vloer (issue 14)

Het doorlopende dambord is vervangen door de indeling van HUA 959-3210. Alles zit in de shader
(`vloerplan` in `bouwlib/interieur_afwerking.py`), er is geen geometrie bij gekomen.

**Wat er ligt.** Een veld per beuk, langs elke zuilenrij een band met twee donkere biezen, een plaat om
elke zuilvoet, een dwarsband met smallere platen voor de loketten, stroken langs de wanden, grote platen
in de nissen en een eigen indeling in het portaal.

**Telfout in het dossier.** De zijvelden hebben 29 rijen, niet 30. Pas in de overlay viel dat op: aan het
plein ligt een rij grote platen en geen gewone. F33161 bevestigt het. Tot y 1,11 wisselen licht en
donker daar per plaat, in de strook ervoor niet.

**Verdeling van licht en donker.** Gemeten per plaat op de rechtgetrokken foto's. De lichte platen liggen
in het noordveld voor 97 procent op de plek die het dambord voorspelt, in het middenveld voor 80 tot 84
en in het zuidveld voor 83 procent. De biezen zijn donker en de platen ertussen licht. Het blad tekent
de biezen zonder dwarsvoeg; op F65730 zijn het stenen van 0,9 tot 1,0 m.

**Nagetoetst op HUA beeldbank 152534** (1913 of eerder). Die foto toont het zuidveld van dichtbij. De voegen vallen samen
met het model, 74 van de 75 platen kloppen, en ook daar heeft de baan twee donkere biezen. De camera van
deze opname is daarvoor opnieuw opgelost met 27 punten op drie dieptes (rest 2 px): de oude paste op het
bureau, maar lag bij de zuil rechts vooraan 35 px mis.

**Contrast.** Lichte platen zijn op F65730 1,34 keer (noordveld) en 1,22 keer (middenveld) zo helder als hun
buren. In het oude model was dat 1,74, nu 1,28 en 1,19. Oude zwart-witplaten geven blauw te licht weer, dus in het
echt kan het verschil groter zijn geweest.

**Randen gedicht.** Aan het perron stopte de vloer 5 cm voor het nieuwe wandvlak. In de deurnissen lag nog
het materiaal van de plint, nu de vloer.

**Aannames (C).** De kleur van de stroken langs het perron en de kopwanden, en het dambord in het portaal.

## 20 december 2026 · ronde 8 · GPT-6 (Codex) · bestek en meubilair

10.04–10.11 CET. Na fetch de eigen coderegels vastgelegd en de buitenbranch
115b0c7 samengevoegd. Geen conflict. Op het logboek na exact dezelfde
toestand als ronde 10 van de buitenkant. Het verslag van de overdracht
staat bovenaan. De nieuwe schil is nog niet vrijgegeven.

**Nagelezen op de scans van rijksbestek 1034 uit 1892.** De coördinaten in
interieur.toml zijn pixels vanaf de linkerbovenhoek van het volledige
blad. HUA 959-3210 geeft 29,66 × 14,24 m, 3203 ongeveer 29,47 × 14,29 m.
De afleesfout, scheefstand en papierkrimp maken de laatste decimalen
onzeker. De krantenmaat 30 × 15 m is afgerond. Het hoogteverschil tussen
vloer en balklaag op 3208 PR en 3209 GH is respectievelijk 5,83 en 6,11 m.
Dit zijn geen doorsneden door de vestibule. Voor de hoogte in de hal
daarom ook 3205, de krantenmaat van 15 m en de fotoproporties gebruikt.

| Onderdeel | Oud | Bestek en fototoets |
|---|---|---|
| Zuilen | 9,50 × 7,20 m op de gevelassen | 10,25 × 5,76 m, Ø 0,55 m, vier vrij en vier tegen de wand |
| Plaatsbureau | Acht loketten in één lijn | Vijf in het vlak en twee schuin in de bocht, blad 0,41 m diep |
| Tochtportaal | Rechthoekige kast | Drie portalen met zijschotten en een geknikt middenfront |
| Gaanderij | Lijst van 0,35 m | 0,81 m aan plein, 1,24 m aan perron, kolommen op de rand |
| Gewelf | Negen grote vakken | 3211 gespiegeld om x 3954, zes bij vier plus twee boven de toegang |
| Wachtkamer | Travee 6–9 van de vleugel | HUA 959-3203, zuidhoek, vier zuilen naast het buffet |

F65730 en ZN36252 tonen langere, doorlopende wachtrijhekken dan de
losse beugels op 3210. Daarom de bladmaat en loketverdeling van het
bestek aangehouden en de hekken naar de foto's verlengd. Na de proef
een schrijfblad bij de hoek en bredere stijlen bij de deuren toegevoegd.
HUA 152535 bevestigt de blindbogen en ribben. De stutten en de noodloketten
van 152540 zijn van na de oorlog en zijn weggelaten.

Voorlopig getest op de oude openingen van middenbouw en perronzijde.
De oude ondiepe nis mist in de proef van F33161 twee hoge lichten.
F65730 toont de teruglopende balie. Aan de zuidhoek nu drie ramen aan het
plein, drie aan de kop en drie aan het perron in de oude schil. Wijzigingen
voor de nieuwe schil gemeld in #1. Bouw 4,19 s, werkrenders F65730 14,2 s
en F33161 14,5 s op Metal. Volgende ronde de vakken, balustrade en materialen.

## 20 december 2026 · ronde 9 · GPT-6 (Codex) · gaanderij, gewelf en materialen

10.12–10.22 CET, na fetch en merge nog op buitenkant 115b0c7. Fase 1.
HUA 959-3211 links geeft de rand van de gaanderij en de tussenkolommen,
rechts de ribassen. Het plan om de as gespiegeld. Het model heeft 24
kruisgewelven en twee extra boven het tochtportaal. Twaalf lobben om
de sluitknop. De uiteinden van de ribben en hun ondersteuning moeten
na vrijgave van de schil nog op de definitieve muurdammen worden getoetst.

**Proefbeelden op de vorige schil.** F65733 laat in het gewelf kleine
knoppen en grotere rozetten zien, nu onderscheidbaar. De ribben zijn nog
regelmatiger van kleur dan op de opname. Aan de hand van F65731 het
kader verruimd om de zuilvoeten te zien. Op F33161 staat de wijzerplaat
links van de nabije zuil. Daarvoor naar de zuidzijde verplaatst. De foto
laat van binnen de achterkant van de Romeinse cijfers zien (IIII bij vier),
twaalf medaillons, een ster en driedelige bovenlichten met hoger midden.
De eerste versie had een rib voor de klok, de volgende de camera in het
plaatsbureau. Beide gecorrigeerd. De laatste twee werkrenders tonen de
klok vrij. Bij de koppen 42 cm wand aangehouden en bij de lange gevels
64 cm. Nu weer tien openingen aan de hoofdingang, inclusief de klok.
De oude drie deuren per zijvak blijven afwijken van 3210 en F33161.
De verplaatste wachtkamer sluit aan op het zuidelijke paviljoen en de
perronzijde. Geen nieuwe vraag aan de buitenkant.

**Materialen.** De krant en het plan leveren de materiaalsoorten en
de verdeling van de platen. De vierpas, vervangingen, slijtage en tinten
zijn invulling C. Variatie per tegel en per marmerplaat, een glazuurnet,
dofgelopen routes en glansverschil bij de loketten. Lichtere slijtplekken
in de vernis, contactvuil en gereedschapssporen in Morley-steen, vakgewijze
kalk en roet boven de lampen. Lichte kleurschommeling en golf in het glas.

Eerste bouw gestopt op de breedte van het oude dwarsdak. Ribben daarop
begrensd. Bouw daarna circa 6 s, laatste toets op 389.977 vlakken. Cycles
op Metal, werkkwaliteit. Achtereenvolgens 19,3 / 18,1 / 17,6 s voor
F65731, F33161 en kapiteel, 17,4 / 17,0 / 17,3 s voor F65733, F65731
en F33161. Daarna 17,9 / 12,6 / 17,5 s voor F33161, wijzerplaat en hal.
Nog twee proeven van F33161 en wijzerplaat 17,1 / 16,8 en 16,6 / 18,3 s.
Volgende stap is de overdracht naar de webuitvoer voorbereiden en de
vastlegging van de schil in #2 afwachten.

## 23 december 2026 · Claude (Claude Code) · B1.3 gaanderij (issue 12)

De gaanderij is opnieuw opgebouwd uit HUA 959-3211 en vijf foto's, in een eigen bestand
(`bouwlib/interieur_gaanderij.py`). Het loopvlak ligt nu op 6,25 m boven de vloer.

**Wat er staat.** Rand met tandlijst en blokken onder de zuiltjes, zuiltjes met kapiteel, geschouderde
bogen met een roos, het gesmede hek, de drie voorbogen aan het plein in de middenbeuk, de zuilenmuur
met zijn vier openingen, en de doorgangen op het loopvlak. De loopbruggen langs de zuilenrijen en de
gaanderij langs de kopwanden zijn weg: 959-3211 tekent daar een muur met openingen, geen vloer.

**Foto tegen blad.** F65733 is vanaf de gaanderij zelf genomen en toont een heel vak aan het perron van
voren. Daar klopt hij op een paar centimeter. Aan de rechterrand, bij het plein, komt alles 0,15 tot
0,2 m te dicht bij de gevel uit. Het blad, F65729 en F65731 zijn het daar onderling eens.

**Eigen fout hersteld (issue 13).** De laatste rij van het gewelf in de zijbeuken stond aan het plein op
y 1,45, juist naar die rand van F65733. Het blad en F65731 geven 1,62. De gemetselde pijler staat
nu op de rand van de gaanderij, zoals getekend.

**Doorgang aan het plein.** Op het blad dicht, op F65733 (1892) open, op F65729 (1895) aan de kant van
de middenbeuk dicht met het doek met de adelaar ervoor. Het model houdt hem open aan de zijbeuk.

**Achter de zuiltjes.** De rechterhelft van het blad is hoger gesneden dan de linker. Daar loopt achter elk
zuiltje een muurtje van 0,245 m naar een ondiepe muurpijler op de buitenwand. De muurpijler staat op F33161,
met de steenbanden eromheen. Het muurtje niet: de onderkant ervan is een aanname.

**Bij het bouwen.** Samenvallende vlakken geven in Cycles zwarte plekken. De rand loopt daarom om de
blokken heen, en de pijlers zijn gesplitst waar de lijst verspringt. In de webstand is de gaanderij
ongeveer 24.600 driehoeken (grens 25.000), met hek en kapiteel als afdruk.

**Gezien, maar niet van deze taak.** De hoge ramen aan het perron beginnen op F65733 op ongeveer 6,85 m
en eindigen op 10,2 m; het model heeft 7,86 en 10,53 m. Op dezelfde foto zitten er twee lichten met eigen
boog en blokken in. De bovenlichten onder de middengaanderij hebben op F33161 drie lichten met
glas-in-lood, in het model is daar een gesloten muur.

## 20 december 2026 · ronde 10 · GPT-6 (Codex) · webproef

10.23–10.29 CET, na fetch en merge op 115b0c7, fase 1. Voor de kijker
aparte profielen en een eigen attribuut voor metselverband en loodglas,
zodat de belichtingsatlas de textuurcoördinaten intact laat. De planken
van de wachtkamer horen nu bij de kamer en vallen buiten de webselectie.
Geen wijziging aan aansluitingen. Na een eerste deelproef (37 s) van
221.246 naar 142.872 driehoeken (54 s), daarna meer vorm teruggebracht
in o.a. lamp, loketten en zuilen. Proef op halve textuurresolutie met
drie monsters, 185.745 driehoeken en elf texturen. Bouw 4 s, bak 75 s.
GLB teruggelezen en vergeleken met F65730. Kapitelen blijven herkenbaar,
de lamp en de kap staan te ver links, de tegelplint is in de kijker erg
vaag. Inmiddels is 52db861 vrijgegeven in #2. Volgende ronde de hal
inpassen en het beeld opnieuw controleren op de nieuwe openingen.

## 20 december 2026 · ronde 11 · GPT-6 (Codex) · hal op de vastgelegde schil

10.29–10.38 CET. Na ‘Schil vast’ in #2 fetch en merge van 52db861.
Geen conflicten. De nieuwe achtergevel loopt door tot de top van het
dwarsdak. De uitsparing in de vloer voor de vroegere torenpositie en de
selectie die losse gevelbanden verborg zijn vervallen. Niets aan de
buitenbouw veranderd.

**Pasproef en tekening.** De volle schil geeft binnenwerks 29,76 bij
14,22 m, ten opzichte van 29,66 bij 14,24 m op 959-3210. De kroon van
het middelste gewelf ligt 15 m boven de vloer van +0,75. De vloer volgt
de drempels aan het plein. Naar het perron vangt een natuurstenen dorpel
het verschil van 5 cm op. Links en rechts zes openingen, in het portaal
tien plus twee zijvensters. Perron negen deuren, zes zijlichten en drie
hoge middenvensters in de uitstekende topgevel. Het binnenblad volgt het
glas, inclusief de ronding onder de klok. De wachtkamer in het zuidelijke
hoekgebouw is nu 9,63 bij 14,06 m, met drie openingen per buitenwand.

Eerste geometrische toets op kruisende driehoeken (BVH) liet de neggen
het buitenglas raken. Bij twee hoge ramen kruiste de perronkap ook het
binnenblad. Aansluiting van de buitenkant gemeld in #1 bij 959-3206 en
959-3221. Binnenblad 3 mm vrijgehouden van buitenglas, aan het perron
minstens 25 mm vóór de kap. Daarna nul contacten met de buitenbouw.
462.220 vlakken en 36 begrenzingen van de reliëfs binnen de schil.
Zuidelijke gevel in het geheugen op −15,80 in plaats van −15,30 m
gezet. De binnenwand ging van −14,88 naar −15,38 m. Na terugzetten weer
29,76 m lang. Zonder --interieur beide builds 46.612 buitenvlakken met
gelijke SHA-256 over hoekpunten, vlakken en materiaalnamen (52a9bcf5…).

**Vergelijkingen op werkkwaliteit.** De beeldverhouding is breder dan die
van het archief. De foto's geven de uitvoering, het bestek het ontwerp.

- F65731 langs de grote scheiboog. De eerste opname toonde veel te veel
  vloer en zijwand. Lager en dichter bij de zuilen gaan staan, brandpunt
  van 12,65 naar 15,9 mm. Windvang links, loket rechts en drie bogen
  passen nu binnen de twee buitenste steunen. De foto toont afbouw,
  met losse kabels en een ladder. Hier hangen de latere lampen van F65730.
- F65730 schuin op het bureau. Zuil eerst vrijwel voor het linker loket.
  Kader opgeschoven tot alle zeven loketten leesbaar zijn. Tweede rij
  blinde bogen en hek op de kopwand toegevoegd. De kap heeft meer glans
  dan op de opname, het hout is lichter en de achterwand blijft onzeker.
- F33161 richting plein. Vanuit het eerste punt viel de klok achter het
  kapiteel. Nu links ervan. De 3,35 m hoge tochtpui dekte de drie
  bovenlichten af. Kroon naar circa 2,78 m, de helft van de kapiteelhoogte
  op de foto. De bovenlichten zijn weer zichtbaar. In de rechthoekige
  sparingen van de schil zijn de kopjes minder hoog dan op de foto.
  De stuclagen en de lichtval zijn rustiger dan de zonvlekken op het origineel.
- F65733 hoog bij de gaanderij. Vanaf de andere kop nu tweelichten links,
  scheiboog en bundels rechts. Meer strijklicht en kraagstenen onder de
  ribben. De foto toont een nabije zuil rechts die in dit bredere kader
  buiten beeld valt. De roodbruine ribben zijn een kleurkeuze C.
- F33162 als controle van de verplaatsing. Vier kolommen en drie
  perrondeuren. Het buffet is een vereenvoudiging.

Bouw 7,37 / 7,39 / 7,53 s. Metal, drie proefreeksen van vijf, zeven en
acht beelden, respectievelijk 74,7 / 113,7 / 123,1 s. De tegelplint
verdween bij het vereenvoudigen in het webmodel. Met een eigen atlas
(30 s proef) blijft de vierpas leesbaar. Tot slot de aanzetten onder de
gaanderij aangevuld en de vloer in de opengewerkte wachtkamer behouden.
Volgende ronde eindbeelden en webmodel opnieuw opbouwen en toetsen.

## 23 december 2026 · Claude (Claude Code) · B1.12 twee tinten (issue 26)

De bogen, banden en zuilen hadden bijna dezelfde lichte kleur. Nu wisselen donker en licht elkaar af zoals op de foto's.

**Gemeten.** De toon per materiaal, gedeeld door die van de pleister ernaast in hetzelfde vlak. Mediaan, tenzij er een bereik staat.

| Onderdeel | F65730: foto | eerst | nu | F65729: foto | eerst | nu |
|---|---|---|---|---|---|---|
| Eindwand, banden op 2,0 tot 5,5 m | 0,37 | 0,62 | 0,42 | 0,54 | 0,62 | 0,44 |
| Eindwand, bogen op 5,5 tot 7,5 m | 0,44 | 0,67 | 0,46 | 0,66 | 0,67 | 0,45 |
| Voorste zuilenrij, grote boog | 0,31 tot 0,49 | 0,62 tot 0,93 | 0,47 tot 0,77 | 0,71 | 0,75 | 0,56 |
| Baksteen op de zuilenrij, met voegen | 0,25 tot 0,29 | 0,08 tot 0,10 | 0,15 tot 0,18 | 0,39 tot 0,42 | 0,09 | 0,15 |

- De voorste boog is op F65730 op vijf vaste plekken gemeten. Op F65729 valt het masker deels naast de boog, want de bogen
  liggen daar lager dan in het model. Die waarde is dus minder zeker.
- Platen uit die tijd zagen rood bijna niet. Het model is daarom omgerekend naar 65% blauw en 35% groen, zonder rood (aanname).
- Beide foto's hebben strooilicht: zwart ijzer meet er 0,14 en 0,26 van de pleister, in het model 0,04. Donkere delen zijn op
  de foto dus lichter dan ze waren, op F65729 het meest.
- **De twee foto's spreken elkaar tegen.** Op F65730 mag de voorste boog donkerder, op F65729 is de steen juist te donker. De
  tint ligt ertussenin en past het best bij de eindwand van F65730 (C).

**Eerst fout.** In het issue schreef ik dat de baksteen bijna zwart moest worden. Dat klopt niet: hij was in het model al
te donker (0,08 tot 0,10) en is nu lichter en bruiner (0,15 tot 0,18).

**Veranderd.** Ring en blokken van de grote bogen zijn één donkere steen (W44). De schachten en voeten van de zuilen kregen
een eigen, grijsgele kleur naar een krant uit 1894. De ringen in de gestreepte zuiltjes zijn licht. De voegen van de grote
bogen kregen een lichte kleur en liggen bijna gelijk met de steen.

**Nog open.**

- De voorste boog en de kapiteeltjes erboven zijn vanaf F65730 nog te licht. Waarschijnlijk speelt het licht mee: in de render
  valt er veel meer licht op de voorste wand dan op de eindwand, op de foto zijn ze even licht.
- De naad naast een blok is in het model een schaduwlijn, op de foto een lichte voeg.
- Het gewelf is op beide foto's donkerder dan in het model. Of dat aan de kleur ligt of aan het licht, is niet te zien: de
  renders gebruiken hulplicht op het gewelf.
- De bogen van de zuilenrijen liggen op F65729 en F65730 0,10 tot 0,15 m lager dan in het model, op F65731 niet. Dat hoort
  bij B1.5.

## 20 december 2026 · door de agent van de buitenkant (Claude Fable 5.2) · daglicht en doorzichtige ruiten in het webmodel

Op verzoek van Tim (issue 1, ronde 17 in `LOGBOEK.md`). Wat er aan de bestanden van het interieur is gedaan:
- `interieur.py`: leest `perronzijde.kappen` in plaats van het vervallen `kappen_y_m`. Met
  `[web].ramen_doorzichtig` in `gebouw.toml` blijven bij `--web` de hulplampen uit en wordt het glas
  lichtdoorlatend gemaakt (`uitvoer.maak_ramen_doorlatend`). Zonder `--web` is alles zoals het was.
- `interieur.py` en `interieur_uitvoer.py`: de hulp `tegenvlak` uit de niet-vastgelegde werkmap van
  vanochtend (11:25) is overgenomen, ongewijzigd. De tabel `[maatverantwoording]` uit die werkmap niet.
- `uitvoer.bak_interieur_web`: met echte ramen dezelfde kleurweergave als de renders (AgX, 4,3 stops),
  de ruiten als losse doorzichtige objecten, het uitzicht als rondom-beeld en de vereenvoudigde hal
  voor achter de ruiten van het buitenmodel.
- De standpunten van de hal op de demopagina liggen nu op (0; 4,6; 2,6) m, voor het loket.

De keuze voor mat en lichtgevend glas in de binnenwanden is daarmee in het webmodel vervangen door
doorzichtig glas-in-lood. De eindbeelden en vergelijkingen gebruiken nog het oude glas en de hulplampen.


## 23 december 2026 · Claude (Claude Code) · B1.2.1 schilderingen gebouwd (issue 11)

- **Acht schilderingen en een wapen.** Elk vak van de kopwanden heeft een eigen beeld, op een vlak achter in de nis. Het wapen zit in de
  zijmuur van het risaliet, naast de voorgevel aan de noordkant. Alles is eigen tekenwerk (`texturen/schilderingen/maak.py`), zonder stuk foto erin.
- **Bron per vak.** Noord 1, 2 en 3, zuid 3 en het wapen staan grotendeels op F65729 en F65730. Zuid 1 en 4 zijn half te zien, noord 4 alleen op
  HUA beeldbank 152535, en zuid 2 niet op een hoekje na. Wat ingevuld is staat per vak in het dossier. De kleuren zijn overal aangenomen (C).
- **Nieuw in de tekening:** 959-3211 heeft in beide zijmuren van het risaliet een ondiepe nis van 1,54 m breed en 0,145 m diep. Het model had daar
  een dichte wand die 0,34 m te ver naar achteren stond. Dat is hersteld. De zuidelijke nis is leeg: op F65731 (1892) was hij kaal.
- **Toets tekening:** de snede op +9,15 m over het blad gelegd. De nis begint en eindigt in beide muren op 1 tot 4 cm van de tekening.
- **Toets foto:** randen van het model over F65729 en F65730. Hek, torens, heuvels, draperieën en wapen liggen op hun plaats.
- **Toon:** per vak vergeleken met de pleister ernaast, met een correctie voor het strooilicht en voor een plaat die blauw als licht en rood als
  donker ziet. Die correctie is een schatting. Alle gemeten vlakken zitten binnen 0,1 (pleister = 1). Bij zuid 4 is dat minder zeker: de muur ernaast
  ligt in het model in de schaduw en op de foto niet.
- **Eerst fout, hersteld:** het wapen stond op het verkeerde muurvlak en was onzichtbaar; de adelaar was veel te donker (0,21 van het veld, op de
  foto ongeveer 0,6 tot 0,7); de muur en de doorgang van de gaanderij staken door de nieuwe nis.
- **Kleur van het wapen:** het huidige wapen is zwart op goud. Op F65729 is het veld even licht als de grond, en goud zou op zo'n plaat donker
  zijn. Daarom bruin op crème.
- **Driehoeken:** 81 voor de negen beelden (budget 500), 146 voor de twee zijmuren met nis. De beelden wegen samen 0,5 MB (budget 2 MB).
- **Extra bestanden** buiten de lijst van het issue: `interieur.py` (aanroep), `interieur.toml` (`[schilderingen]`) en `interieur_gaanderij.py`
  (de muur begint naast de nis).
- **Niet gedaan:** de webversie is niet opnieuw gebakken.

**Na de opmerking van de review-agent (vlakken op elkaar).** Twee zwarte vlakken hersteld en de rest van de hal en de
wachtkamer nagelopen op vlakken die precies samenvallen (van 10,6 naar 1,3 m²; wat overblijft zijn raakvlakken binnenin
hoeken en lijstjes, die je niet ziet).

- De stam boven de gaanderij (`gaanderijstam_m`) is weg: de penant uit `[gaanderij]` staat op dezelfde plaats en steekt
  0,12 m uit in plaats van 0,10 m. Beide kwamen van HUA 959-3211.
- Het blok naast de voorboog onder de gaanderij heeft geen zijvlak meer waar de zijmuur van het risaliet al staat.
- Vensterdorpels liggen 6 mm op de negge, de deurlijst aan het perron 4 mm, de voegen in de lambrisering van de wachtkamer
  2 mm, en de natuurstenen blokken in de perronbogen 4 mm vóór het pleister.
- `interieur_doorsnede` en `interieur_betrouwbaarheid` verbergen nu ook de losse leien, de bomen en het gras.

## 22 december 2026 · schildmuur boven de zijbeuk (#112) · Claude

In de three.js-kijker keek je bij *Voorwand* tussen de ribben door naar de lucht. De strook muur
tussen het lage en het hoge gewelf stond er wel, maar keek aan de noordkant (x = +5,12) de verkeerde
kant op. In `gewelf()` krijgt die kant nu de omgekeerde volgorde van hoekpunten.

- Gemeten vóór: x = −5,12 kijkt naar +x (goed), x = +5,12 ook naar +x (fout), elk 35,6 m². Er stond
  aan beide kanten ook een eindstuk van 2,4 m² naast het portaal; dat van −5,12 keek de verkeerde kant op.
  Na: beide stroken kijken in hun geheel (38,1 m²) naar de middenbeuk.
- Toets met stralen: vanaf 63 punten in de hal (206.108 stralen) raakte 1.739 keer een straal de achterkant
  van het gewelf, nu nog 5 keer. Die 5 komen uit de zijbeuk en raken een randje van 18 cm vlak boven de
  gaanderij aan het perron.
- Toets voor de kijker: alleen de lichtkaart van `gewelfkalk` opnieuw gebakken (`THREE_ALLEEN`). De
  strook links krijgt gemiddeld 0,51 en rechts 0,42, het hele gewelf 0,36: hij wordt dus niet zwart.
- De render F65730 is gelijk gebleven (PSNR 72,6 dB). Vorm, maten en aantal driehoeken zijn gelijk.

De kijker zelf is niet opnieuw gebouwd: het licht van de hal bakt bij elke wijziging opnieuw, dus dat
gebeurt na het samenvoegen.


## 23 december 2026 · Claude (Claude Code) · B1.4 gewelf (issue 13)

- **Rib in de lengte weg.** Het aanzicht van onderen ligt op het gewelfplan van 959-3211: een net van ruiten, met grote
  rozetten op de gordels en kleine knoppen waar de diagonalen kruisen.
- **Vorm omgekeerd.** In het oude model waren de kleine knoppen het hoogste punt en hingen de rozetten laag. Op F65733 is elke
  beuk één grote welving met de rozetten in de kruin. De ribben zijn nu op die foto gemeten, elk in zijn eigen vlak van het plan.
- **Middenbeuk lager.** De kap ligt op ongeveer 14,2 m boven de vloer in plaats van 15,0 m. Het oude gewelf stak door het dak;
  het nieuwe blijft er overal onder. Gemeten op F33161, F65729 en ZN36252.
- **Rib dunner.** Op het blad is de diagonale rib 18 px (0,155 m), niet 21 px (0,18 m).
- **Nieuw:** gordels van drie staven, verdeling in baksteen en natuursteen naar F65733, consoles onder de diagonalen, bundels op
  kapitelen tegen de kopwanden en een bundel in de hoek bij de ingang (F65729), rozetten en knoppen naar F65733.
- **Camera's:** F65733 is opgelost. De foto is genomen vanaf de gaanderij aan het plein, in de zuidelijke zijbeuk. F33161 is
  opnieuw opgelost met de wijzerplaat en de vensters van 959-3205; daarna spraken F33161 en F65729 elkaar niet meer tegen.
- **Tekening tegen foto:** 959-3211 laat de zijbeuken aan het plein eindigen op y 1,64, F65733 past bij 1,45. Het model volgt de foto.
- **Aanname (C):** het laagste stuk van de zijbeuken aan het plein is gelijk gehouden aan de perronkant.
- **Driehoeken:** 72.710 op detail 1 (was 76.766) en 104.474 op detail 2 (was 111.454).
- **Niet gedaan:** de kleine gewelven boven de gaanderij (W27) horen bij de gaanderij. De zuiltjes op de kopwanden staan nu deels
  naast de nieuwe bundels; dat hoort bij de kopwanden.

## 20–21 december 2026 · ronde 12 · GPT-6 (Codex) · overdracht

Op 52db861 gebouw en hal samen gedraaid. 462.354 vlakken en 36
reliëfbegrenzingen binnen, geen snijdende vlakken met de schil. Bouw
8,86 s, dertien eindbeelden 10.38–11.14 CET. In Blender de GLB opnieuw
ingelezen, 47 objecten met juiste klasse. Op de webproef bij F65730
bleken verkeerd gerichte vlakken de voorzijde van de loketkap en drie
wandstroken zwart te maken. Na toevoeging van een tijdelijk tegenvlak
klopten de richtingen en de proefrender (53 s). In de maatverantwoording
staan nu ook de schattingen los van de betrouwbaarheid van de hoofdvorm.

Op 21 december 09.30 CET bij de wissel naar de luifel de actuele
buitenbranch gecontroleerd. De buitenagent had de correctie van de
vlakrichtingen en de inpassing al overgenomen, het daglicht vernieuwd
en de selectie voor de website opnieuw gemaakt. De nieuwere
daglichtversie en fotoselectie uit 838219f behouden. De eerdere
varianten staan uitsluitend lokaal onder referenties/_werk/int.
De maatverantwoording alsnog toegevoegd.


## 23 december 2026 · Claude (Claude Code) · B1.2 kopwanden (issue 10)

- **Vier vakken in plaats van zes bogen.** Vijf lisenen op de zuilenrijen, ertussen vier vakken met een blinde boog, twee steenbanden,
  een lijst en een nis. De hoogten komen van F65729 (noord) en F65730 (zuid); beide wanden geven dezelfde maten op 1 tot 4 cm.
- **Twee vlakken.** 959-3210 tekent de muur beneden 0,42 à 0,44 m dik, 959-3211 boven 0,49 à 0,53 m. De bovenwand ligt dus gelijk met de lisenen.
- **Deuren.** De zuidwand heeft er geen meer: de twee van het oude model hadden geen bron. De noordwand heeft de twee van 959-3210 en
  een derde op y 8,95, die alleen op ZN36252 en HUA 152534 staat (uiterlijk 1913). Op F65729 (1895) hangen daar nog affiches.
- **Zuiltjes en consoles.** Onder elke bundel van het gewelf een gestreept zuiltje op een console met een rol en een plat voetstuk.
- **Geen gaanderij, hek of zuiltjes** meer langs de kopwanden (959-3211: alleen een lijst van 0,21 m).
- **Gewelf aangepast (issue 13).** De bundels zijn nu drie pijlers op het zuiltje, met een kapiteel als dat van de zuilen, en in de
  hoeken een bundel op een eigen console. Het gewelf rekende vanaf de schil in plaats van het wandvlak en stond 5 cm te ver naar buiten.
- **Eerst fout, hersteld:** het zuiltje stond 12 cm te ver opzij en de hoekbundel leek op y 13,50 te horen. Beide kwamen doordat
  een punt dat uit de wand steekt op een schuine foto verschuift. De randen zijn daarna op hun eigen diepte teruggerekend.
- **Tekening tegen foto:** 959-3211 tekent de zuiltjes 3 tot 7 cm dichter bij het plein; het model volgt de foto's en 959-3210.
- **Aannames:** hoekconsole aan het plein (C), deurbladen van de twee andere deuren (C), derde deur nog aanwezig in 1935-1939 (B).
- **Driehoeken:** webversie 7.922 voor beide wanden (budget 8.000), vol model 13.066. De bundels van het gewelf tellen daar niet in mee.
- **Voor andere taken:** opschriften en affiches (issue 25), schilderingen in de nissen (issue 11), donkerder steen en baksteen (issue 26).
  De muurpijlers in de hoeken onder de gaanderij horen bij de gaanderij (issue 12).

## 22 december 2026 · Claude (Claude Code) · B1.7.0 code van het plaatskaartenbureau opgesplitst (issue 16)

`loketten()` in `interieur_bureau.py` was één functie van 145 regels. Die is nu verdeeld over de map
`bouwlib/plaatskaartenbureau/`, met één bestand per onderdeel van de boom. De gedeelde maten en de vorm
van het front staan in `hoofdvorm.py`. Er is geen maat veranderd.

- **Geometrie:** alle 133 objecten van het interieur vlak voor vlak vergeleken met `main`. Alle vlakken
  zijn gelijk; `loketten` telt voor en na 27.115 vlakken. Ook de eenvoudiger webgeometrie is gelijk
  (22.432 vlakken, zelfde controlegetal).
- **Render F65730:** grootste kleurverschil 6 van 255, gemiddeld 0,004. Dat is ruis van Cycles.
- **Afwijking van het issue:** `mededelingen.py` zou leeg blijven, maar er stonden al zeven
  aankondigingsborden in het model. Leeg maken zou het beeld veranderen. De borden staan nu in dat bestand,
  zodat B1.7.8 ze kan aanpassen.


## 22 december 2026 · Claude (Claude Code) · B1.7.1 hoofdvorm getoetst (issue 15)

959-3210 is op volle resolutie nagemeten en van vier foto's is de camera opgelost.

- **Hoekstraal 1,13 → 1,02 m**, gemeten op de rechterhoek. Het hoekloket staat op 47 graden.
- **Zijschotten 0,34 m naar buiten**, naar de zuilas: ze staan tussen de zuil en de respond. Nieuw is het
  smalle dwarsschot naast de zuil waar de ronding tegen eindigt.
- **Hoogten:** bovenkant blad 1,08 → 1,11 m, bovenkant kroonlijst 3,08 → 2,88 m (`lijst_m` was de onderkant
  van de lijst, nu de bovenkant). Beide van C naar B.
- **Camera's:** F65729, F65730, F65731 en ZN36252 staan in `interieur.toml` met de verhouding van de foto.
  F65729 (publiek domein, RAN) is nieuw als bron.
- **Toets:** de plattegrond ligt op 959-3210. Blad en kroonlijst liggen op F65730, F65731 en ZN36252 op de
  foto; F65731 is voor de hoogten niet gebruikt en is dus een onafhankelijke controle.
- **Buiten deze taak gezien:** de kapitelen, bogen en gaanderij staan op de foto's ongeveer een kapiteelhoogte
  lager dan in het model (B1.2); de responds wijken 8 tot 13 cm af (B1.5). Zie het dossier.
- **Stuk muur** tussen respond en perronwand (0,60 m dik, 959-3210 en F65731): staat voorlopig in `kast.py`,
  tot B1.5 het maakt.

## 22 december 2026 · Claude (Claude Code) · B1.7.2 kap als band met vlak dek (issue 17)

De tonvorm over de hele diepte is vervangen door de band van 959-3211: planken op een cirkelboog, dubbele
ribben, een waaier op de hoeken, een glad hol deel boven de kroonlijst en binnenin een vlak plankendek met
lichtkappen.

- **Doorsnede:** straal 1,05 m, gepast op drie ribben van F65730 (restfout 3 mm). `kap_m` 0,98 → 0,89 m, van C
  naar B. De plankennaden die eruit volgen kloppen met 959-3211.
- **Hoek:** eerst op 3,66 m gezet, gelijk aan het glas. De ribben stonden toen op F65730 tot 12 cm verkeerd.
  Ribafstand op 959-3211 en waaier op de foto geven allebei 3,70 m.
- **Achterkant:** eerst tot de respond, zoals op 959-3211. Op F65731 loopt de kap erachter door; nu tot de
  perronwand.
- **Kuif:** staat nu op de plank langs de binnenrand in plaats van midden op de ton. Vorm en ritme volgen in
  B1.7.5.
- **Aannames:** vier lichtkappen (rechts gespiegeld), van glas, met een rand van 5 cm.
- 3.072 driehoeken in de kijker, was 7.522.

## 22 december 2026 · Claude (Claude Code) · B1.7.3 kast en betimmering (issue 18)

Het houtwerk is opnieuw opgebouwd: plattegrond uit 959-3210, hoogten en profielen uit F65730, F65731 en
ZN36252.

- **Front:** penanten met pilaster, stijlen met blokken en afschuiningen, getoogde bovenregels, een doorlopende
  tussenregel en een kroonlijst met tandblokjes. Onder het blad opgelegde panelen, een bagageplank en liggende
  panelen, op een plint van natuursteen.
- **Zijschotten:** vier posten, in elk vak glas boven panelen en een bovenlicht. De stijlen van het dwarsschot
  naast de zuil stonden ca. 8 cm verkeerd en liggen nu op de tekening.
- **Stijlen naast het loket:** eerst 0,106 m breed, omdat ik op het blad de binnenkant van de dikke kozijnlijn
  las. Twee foto's gaven een breder licht; opnieuw gemeten is de stijl 0,086 m.
- **Lessenaar:** plek en maten uit de vier poten op ZN36252. Het is een houten meubel met laden, geen blad op
  bronzen poten. De gespiegelde tweede had geen bron en is weg.
- **Eerst fout:** in de bocht kreeg elk vlakje zijn eigen slijtrand, waardoor een raster in het hout stond. Een
  strook geeft nu zelf op waar de rand zit (`Strook`, gelezen in `interieur_detail.bekleed`).
- **Kleur:** nieuw materiaal `eiken_bureau`, en de kap donkerder. Op F65730 is de kap 0,15 tot 0,31 keer zo licht
  als de zuil; de render gaf 0,46 tot 0,59 en geeft nu 0,23 tot 0,35.
- **Open vraag:** op drie foto's staat de pui ca. 8 cm dieper dan op 959-3210. Het model volgt de tekening. Zie
  het dossier.
- **Andere bestanden:** `loketopeningen.py` (glas en een voorlopige toog tussen de nieuwe stijlen; B1.7.4 maakt
  het loket), `interieur_detail.py`, `interieur_materialen.py` en `interieur.toml`.
- 14.611 driehoeken in de kijker, was 14.044 (budget 15.000).

## 23 december 2026 · Claude (Claude Code) · B1.2.1 bronnen over de schilderingen (issue 11)

- **Onderwerp:** gezichten in en op Nijmegen, volgens Het Nieuws van den Dag van 13-8-1897.
- **Datering:** uiterlijk 14 mei 1895, volgens Het Vaderland van 15-5-1895. Eerder stond er "tussen 1892 en 1895".
- **Rechtgezet:** het dossier zei dat de landelijke kranten in Delpher de schilderingen niet noemen. Dat klopt niet.
- **Op de foto's:** op F65729 leunt een geschilderde figuur op de balustrade van het rechtervak.
- **Nog open:** de schilder. De krantenbank van het Regionaal Archief vraagt om een mensencheck en is niet doorzocht.
- Alleen het dossier is gewijzigd, het model niet.

## 22 december 2026 · Claude (Claude Code) · B1.7.4 glaswerk en loketopeningen (issue 19)

Elk loket heeft nu een houten kozijn met een boog, een marmeren bakje op het blad en een half rond blad aan de
binnenkant, op de plek van de zeven tekens op 959-3210. Het glas is doorzichtig en vervormt.

- **Tekens op 959-3210:** het halfronde deel is een blad binnen, het rechthoekige deel het bakje voor het publiek.
- **Glas:** nieuw materiaal `glas_loket`, met golven in het materiaal. Het vorige glas was een donker vlak.
- **Geen kleine ruitjes:** wat op F65730 op ruitjes lijkt, is het glas-in-lood van de perronramen, gezien door het
  loketglas. In de lege kozijnen van F65731 zitten geen roeden.
- **Hoekloket dicht:** op beide foto's zit achter de rechter hoekopening een licht vlak. Links gespiegeld als
  aanname.
- **Eerst fout:** de golven waren te sterk en te kort, en door het glas waren open achterkanten van de kast te
  zien. De stijlen en de borstwering hebben nu een achterkant.
- **Andere bestanden:** `kast.py` (achterkanten, en hetzelfde glas in zijschot en dwarsschot) en `kap.py` (de
  donkere strook achter de plankennaden breder, omdat er licht door viel).
- 2.009 driehoeken in de kijker (budget 6.000).

## 22 december 2026 · Claude (Claude Code) · B1.7.5 kuif op de kap (issue 20)

De rij bronzen palmetten is vervangen door gesneden hout in drie vormen: een groot palmet op elke derde rib, twee
kleine ertussen en een gevouwen stuk op de hoeken.

- **Bron:** F65730 rechtgetrokken op het vlak van de plank. Zo waren ritme, breedte en hoogte direct te meten.
  F65731 geeft het silhouet van een groot en een klein stuk.
- **Materiaal:** hout. Op F65731 heeft de kuif de toon van de plank eronder en loopt hij er zonder naad in over.
- **Eerst fout:** de krullen waren losse, ronde slierten. Nu een vol achterblad met bladeren en kartels.
- **Zijkant:** loopt nu ook door, groot en klein om en om. De laatste drie stukken zijn een aanname.
- **Instanties:** drie gazen van hoogstens 2.900 driehoeken, 32 keer geplaatst. In de kijker lichte kopieën in het
  gaas van het bureau, samen 9.156 driehoeken (was 9.536), omdat instanties daar extra texturen kosten.
- **Andere bestanden:** `plaatskaartenbureau/__init__.py` en `interieur.py` (een haakje voor instanties) en de
  toelichting in `interieur.toml`.

## 23 december 2026 · Claude (Claude Code) · B1.10 aanplakborden en affiches (issue 25)

De kopwanden waren kaal. Nu hangen er dienstregelingen, berichten en affiches, en staan er twee vrijstaande borden.

**Zuidwand.** F65730 rechtgetrokken op het wandvlak. De 18 papieren hebben de plaats en het formaat van de foto; drie randen
vallen achter een zuil en zijn aangenomen.
Boven de tegels plakken ze op de pleister, lager hangen ze over de tegellijst.

**Vrijstaande borden.** Eerst de palen op hoogte en breedte geschat: dat gaf 0,3 m verschil in diepte. Daarna vastgelegd
op de voorkant van de voet op de vloer. De knop komt dan op alle drie de foto's op 2,42 tot 2,43 m uit. De lange voet
met schoren is alleen op HUA beeldbank 152534 te zien, waar het bord op zijn kant staat.

**Noordwand.** De rij affiches en de opschriften komen van ZN36252 en 152534 (1913 of eerder). Met de oude camera van die
foto kwam de rij 15 cm te laag uit. De nieuwe camera (zie B1.6) legt hem direct onder de tweede steenband.

**Getoetst** met de randen van het model over F65730, F65729 en 152534. Het bord en de papieren liggen binnen enkele
pixels. Bijgesteld na de eerste ronde: het zuidelijke bord 3,5 cm naar het perron, het papier van de
dienstregelingen donkerder, en een bericht dat over een dienstregeling viel.

**Aannames (C).** Alle teksten, tijden en tekeningen zijn bedacht. De vrijstaande borden staan waar ze in 1895 stonden;
in 1913 stond er een dwars in de hal. De papieren van F65729 op de noordwand zijn weggelaten, want daar kwam deur 3.

## 23 december 2026 · Claude (Claude Code) · B1.9 verlichting (issue 24)

- **Booglamp op de foto's.** De bol was 0,53 × 0,66 m en hing te hoog. Hij is nu rond, 0,405 m, met het hart op 5,29 m. F65729 en
  F65730 kijken er van twee kanten naar en geven dezelfde plek op 4 cm na.
- **Het hele mechanisme.** Beugel met schuine stang, blok, hijslijn naar de katrol tegen de boog (F65730), en het contragewicht
  naast de voet van de perronzuil. Ook de dwarsstang met isolatoren en de losse kabels zijn nieuw.
- **Tweede lamp is een petroleumlamp.** Op F65730 zijn het reservoir, de brander met pitknop en het lampenglas te zien. Hij hangt
  in de noordelijke boog bij het plein. In de andere drie zijbogen hangt een lege haak.
- **Gemiddelde voor de beugel.** Op F65729 zit de beugel 8 cm lager dan het gemiddelde en op F65731 8 cm hoger, net als de boog
  zelf. Het model neemt het midden, zoals bij de boog in issue 117.
- **Aannames (C):** alle haken 14 cm naast het hart van de boog, zoals de petroleumlamp; het verloop van de losse kabels;
  de toestand van 1895, terwijl de lampen later een sierlijke kooi kregen (152534, 1913 of eerder).
- **Driehoeken:** alle lampen samen 9.432 op detail 2 (was 35.088) en 8.396 op detail 1 (was 21.816).
- **Volgorde:** de lamp hangt aan de kruin van de middenboog. Die komt pas met issue 117 op de goede hoogte.
- **Niet gedaan, ander bestand:** de lamp als instantie, het hulplicht onder de oude bol (`interieur.py`) en de inklapfactor voor de telefoon.

## 22 december 2026 · Claude (Claude Code) · B1.7.6 legblad van marmer (issue 21)

Het blad was een hoekige band van 7,3 cm die binnen uit de pui stak. Nu is het 4,5 cm dik, met een bolle voorkant en een
ronde hoek bij de zuil.

- **Tekening:** de contour van het blad valt op 959-3210 op de getekende voorrand.
- **Foto's:** dikte en uiteinde op F65730 gemeten. F65729 toont de rechterbocht schuin van boven en bevestigt de bolle rand.
- **Platen:** zeven, met een naad op elke penant. Op geen foto is een naad te zien, dus dit is een aanname.
- **Marmer:** eigen materiaal `marmer_legblad`. Eerst te wit, waardoor de aders wegvielen; nu iets donkerder en grijzer.
- **Andere bestanden:** in `loketopeningen.py` gebruiken de betaalbakjes hetzelfde marmer. Ze waren geler dan het blad.
- **Web:** 404 driehoeken.

## 23 december 2026 · Claude (Claude Code) · B3 tot en met B11 bronnen (issue 76)

Alleen bronnen; er is niets gebouwd en geen maat gewijzigd.

- Gezocht naar foto's en beschrijvingen van de ruimten naast de hal. **Geen foto van binnen van vóór 1945.** Waar gezocht
  is, staat in `boom/0_algemeen/0.2.8_het_station_in_gebruik.md`.
- Nieuwe bron: de jaarverslagen van de Raad van Toezicht op de Spoorwegdiensten, 1891-1921, met de verbouwingen per
  station. Bijna 10.000 bladzijden doorzocht op Nijmegen; de gebruikte regels nagelezen, de belangrijkste op de scan.
- Het gebouw van 1935-1939 is binnen niet meer dat van 1892: kapsalon op de plek van de toiletten (1926), eikenhouten
  loketwand met gaas in het postkantoor (1915), behang in de wachtkamer 1e en 2e klasse, de damessalon en de kamers van de
  chef (1896), en in de hal een boekenkiosk (1917) en een tochtportaal (1919).
- De noordkant is een tweede bouwfase: pas afgebouwd na de sloop van het oude station, gereed in 1895.
- GN8177 en GN8178 zijn waarschijnlijk van eind maart 1940, niet van ca. 1930.
- HUA 163532 toont een kopwand van de hal, niet de rechtervleugel.
- Fouten van mezelf die ik onderweg terugdraaide: een verschil in dakkapellen op D2 dat er niet was, een deur bij het terras
  die ik aannam terwijl F33035 drie vensters toont, en een advertentie van 1939 die wel over Nijmegen ging.

## 22 december 2026 · Claude (Claude Code) · B1.7.7 wachtrijhekken (issue 22)

De stangen met messing knoppen zijn vervangen door de twee soorten smeedijzeren hekken van de foto's: zes vaste op de
penanten, met een krulleuning, en vijf losse op de loketassen, met een houten leuning.

- **Tekening:** de zes "stangen" en vijf "ovalen" op 959-3210 zijn de leuningen van die hekken. Hun contour valt op het
  blad, op één paar na dat bij de vouw 5 cm afwijkt.
- **Foto's:** camera van F65729 opnieuw bepaald, omdat de eerste alleen op verre punten was geijkt. Daarna de randen van
  het model over F65729 en F65730 gelegd: voeten, stijlen, onderregels en leuningen vallen samen.
- **Bijgestuurd door de foto:** de voetplaat is ca. 0,07 m vierkant. Het blad tekent hem schematisch als 0,125 x 0,085 m.
- **Eerst fout:** de vulling liep tot de onderregel door. Op F65730 houdt ze halverwege op.
- **Diepte:** net als de pui staan alle hekken op beide foto's 8 tot 10 cm dieper dan op het blad. Het model volgt het
  blad. Zie de open vraag bij B1.7.3.
- **Nieuwe maten:** `hek_hoogte_m`, `beugel_hoogte_m`, `beugel_breedte_m` en `beugel_hart_m` in `interieur.toml`.
- **Andere bestanden:** `plaatskaartenbureau/__init__.py` (de hekken als instanties plaatsen).
- 5.768 driehoeken in de kijker (budget 8.000).

## 23 december 2026 · Claude (Claude Code) · B2 wachtkamer 3e klasse (issue 75)

**Standpunt.** De camera van F33162 is opgelost uit 959-3203 met 81 vergelijkingen (zuilen, deuren, balken,
buffet, ronde wand). Grootste afwijking 5 px op 2787. De foto is dus zeker deze zaal: vier zuilen, drie
deuren, buffet en wenteltrap vallen op de getekende plek. Daarna zijn perronwand en noordwand
rechtgetrokken en afgelezen. Alle maten staan in `interieur.toml` [wachtkamer] en [buffet].

**Veranderd**
- De drie deuren staan in de perrongevel in plaats van in een pui 1,1 m ervoor.
- De toonbank staat vrij, 1,74 m voor de noordwand.
- Nieuw: deur naar de gang, opening met kader en boog, buffetkast, twee hoge vensters, de ronde wand van
  de wenteltrap, vier muurpijlers met kapiteel, bank, leiding langs de perronwand.
- Plafond op 5,87 m boven de vloer in plaats van 5,77: 25 balken met troggewelfjes en twee geklonken liggers.
- Zuilen opnieuw: voetstuk met band en rol, bolle voet met 32 ribben, vier bladen met kralen, ring met acht
  schelpen, kapiteel met bladen en acht lussen, sleutelstuk met krullen. Hun plaats verschuift 3 tot 10 cm.
- Lambrisering met schroten, lijst en tegelfries (klaver en lelie om de 0,1185 m).

**Waar foto en tekening verschillen** (de foto is gevolgd)

| Onderdeel | 959-3203 | F33162 |
|---|---|---|
| Toonbank | 5,3 tot 10,6 | 0,25 m dichter bij het plein |
| Kader van de opening | 3,64 m breed | 3,44 m |
| Schacht van de zuil | 0,45 m dik | 0,33 m |
| Zuilen, hart op hart | 3,20 en 6,23 m | 3,26 en 6,28 m |

**Fouten die ik onderweg maakte.** De zuilen stonden eerst op het midden tussen tekening en foto; dat gaf
5 px verschil op de foto. Het kader was 6 cm te breed omdat het naar voren steekt en daardoor groter lijkt.
De rol onder de voet lag 4 cm te laag; dat bleek pas door cirkels over de foto te projecteren.

**Aannames (C).** Kleuren. Vorm binnen de bladen. Pleinwand en zuidwand (niet op de foto): de lambrisering
loopt door tot onder de vensters. Toestand 1935-1939: de foto is van rond 1894, een latere is niet gevonden.

**Nog niet goed**
- De buffetkast staat 0,43 m achter de wand; op 959-3203 is de nis 1,74 m diep. `controleer()` laat niets toe
  voorbij x −47,6. Dit hoort bij B3 (issue 76).
- De ronde randen onder aan de voorste zuil zijn op de foto iets vlakker dan in het model, tot 10 px. De
  oorzaak is niet gevonden; de hoogten liggen op het midden tussen zijkant en voorkant.
- Door de deuren zie je op de foto de perronkap; in het model is het glas egaal licht.
- Het standpunt "F33162" en de lampen van deze zaal in `interieur.py` zijn nog voor de oude indeling. De
  lampen geven zwakke lichtstreepjes in de hoeken van de betimmering.
- De drie vensters in de zuidgevel liggen op 959-3203 tot 0,5 m dichter bij het plein dan in de buitenschil. Dat is
  de gevel zelf (A), hier niet gewijzigd.

**Omvang.** Webversie 29.738 driehoeken voor de hele zaal, waarvan 11.834 voor de bestaande vensters en de
wanden (grens 30.000).

## 22 december 2026 · Claude (Claude Code) · B1.7.8 mededelingen (issue 23)

De zeven gelijke borden met zwarte strepen zijn vervangen door de papieren van F65730: vijf borden aan de penanten, één
affiche van twee vellen voor loket 4 en negen papieren achter het glas.

- **Plek en maat:** gemeten op F65730, door elke hoek terug te rekenen naar het vlak van de pui of het glas. Er hangt
  geen bord aan de zesde penant en geen bij de hoekloketten; het model had die wel.
- **Teksten:** eigen werk in de spelling van vóór 1947, gemaakt met `texturen/mededelingen/maak.py`. Alleen de koppen
  "Bericht aan het publiek" en "KINDEREN" staan zo op de foto. Alle inhoud is een aanname.
- **Opmaak:** eerst hadden de borden een grote kop en weinig tekst. Op de foto hebben ze een kleine kop met daaronder
  bijna wit papier, en heeft alleen bord 5 een grote kop. Zo zijn ze nu ook gezet.
- **Diepte:** de borden hangen op de foto ca. 3 cm dieper dan in het model. Daar steekt ook de pilaster minder ver naar voren
  dan op 959-3210 (0,07 in plaats van 0,11 m). Het model volgt het blad. Zie de open vraag in het verslag bij issue 15.
- **Papieren achter het glas:** rechts afgesneden door de stijl ervoor, en dus breder dan ze op de foto lijken.
- **Andere bestanden:** de README van het bureau (status en bestandenlijst).
- 152 driehoeken in de kijker (was 1.092, budget 300) en 0,25 MB beeld (budget 1 MB). De kijker laadt die beelden niet:
  de papieren worden meegebakken. De tekst is daar niet leesbaar (bakproef), wel in de render.

## 23 december 2026 · Claude (Claude Code) · B1.11 inrichting (issue 119)

Uit 1935-1939 is geen foto van de hal gevonden. De meubels komen van foto's van 1913 of eerder; of ze er nog stonden is
onbekend. Elk meubel heeft daarom een schakelaar `staat` in `interieur.toml`.

- **Weegschaal en tafel:** nieuw, naast de achterste noordelijke zuil. Wat het issue een bank noemt, is het onderstel van de
  weegschaal met een tafel ernaast. De maten zijn uit F65730 teruggerekend. In de overlay liggen de randen binnen ongeveer
  4 fotopixels (1,3 cm). De lengte van de tafel (2,0 m) is een aanname: de foto houdt eerder op.
- **Automaat:** nieuw, tegen de voorste noordelijke zuil, van ZN36252. In september 1939 stond er een kaartjesautomaat in
  de hal; of die er zo uitzag is onbekend. Op F65730 en F65729 staat bij deze zuil niets, dus het model wijkt daar van
  die twee foto's af.
- **Lessenaar:** opnieuw gemeten op ZN36252 (0,53 x 0,50 m, ca. 50 graden gedraaid) en klaargezet, maar hij staat uit. Op
  F65730 is de helft van zijn plek te zien en die is leeg.
- **Banken langs de kopwanden weg:** daar is geen bron voor. F65730 en F65731 tonen de zuidwand op die plek vrij.
- **Verwarmingskasten: weerlegd.** De arcering op 959-3210 is de gemetselde vensterbank buiten het glas. Op F33161 lopen de
  tegels onder het raam door. De donkere kast daar staat naast het raam en is niet gebouwd.
- **ZN36252 en HUA 152534 zijn dezelfde opname**, eenmaal gespiegeld afgedrukt. De foto is dus van 1913 of eerder.
- **Eerst fout, weegschaal:** hij stond 0,28 m te ver van de camera. De overlay klopte, maar in de render verdween de schijf
  achter de zuil, terwijl hij er op de foto voor zit, en de plank stak door de zuilvoet. De voet van de rechterpoot op de
  vloer gaf de juiste afstand. Een overlay van lijnen laat zo'n dieptefout niet zien; een render wel.
- **Eerst fout, automaat:** hij kwam bijna 3 m te ver naar het zuiden en te laag uit. De camera van ZN36252 legt de vloer 18 tot
  47 px te hoog. De plek is daarna bepaald met de voet van de zuil en de noordwand als vaste punten. De camera zelf hoort
  bij #116 en is niet gewijzigd.
- Driehoeken: weegschaal 666, tafel 144, automaat 95 (lessenaar 265, staat uit).

## 22 december 2026 · Claude (Claude Code) · B1.7 kap en kuif bijgesteld na overlays (issue 15)

Op verzoek van de gebruiker zijn de randen van het hele bureau over F65730, F65731 en F65729 gelegd. Kast, loketten, hekken
en papieren vielen al goed. Bij de kap en de kuif bleek verbetering mogelijk.

- **Kapplanken:** 0,131 m breed in plaats van 0,155 m. Vijf naden op de waaier passen nu binnen 1,5 cm.
- **Kroonplank:** 7 cm dik, zoals 959-3211 hem tekent. Hij was 5 cm. De bovenkant ligt op 3,84 m in plaats van 3,86 m.
- **Kuif:** 2,5 cm naar achteren, op de achterste helft van de plank. In de overlay liggen de palmetten nu ca. 6 fotopixels
  (2 à 3 cm) naast de foto; dat was ca. 12.
- **Niet aangepast, want tegen de tekening in:** de zijkap staat op F65730 ca. 0,17 m verder naar buiten, de pilasters
  steken er 0,07 in plaats van 0,11 m uit, en de pui en de hekken staan 8 tot 10 cm dieper. Alle drie als open vraag.
- 3.132 driehoeken in de kap (was 3.072).
- **Eindtoets van het geheel:** de plattegrond ligt op 959-3210 (front, blad, loketten, schotten, hekken) en de randen
  liggen op F65730, met het bureau 8 cm naar achteren. De lessenaar staat alleen op ZN36252, niet op F65730 en F65729.

## 22 december 2026 · Claude (Claude Code) · B1.8 tochtportaal (issue 118)

- **Hoogte:** 3,44 m in plaats van 2,78 m. Gemeten op F65729, F33161 en F65731 en gemiddeld.
- **Indeling:** stijlen en vakken uit 959-3210. Naast elke dubbele deur een vast vak, met twee lichten per vak en per
  deurblad, en drie in de schuine kant. Glas met een roede, een regel met lijst, bovenlichten en dichte panelen.
- **Kroon:** tandlijst, fries en kantelen (F65731, F65729). In 1892 stond hij er al.
- **Dak:** planken evenwijdig aan de gevel (959-3211).
- **Middendeuren dicht**, zoals op F33161. Ze stonden open voor een ingangsbeeld. De messing grepen zijn weg: op geen foto te
  zien.
- **Eerst fout:** het portaal leek 0,14 m te moeten opschuiven naar de zuilen, want zo staat het op 959-3210. F33161 en F65731
  passen beter op de oude plek. Het is blijven staan.
- **Nog niet goed:** op F65729 staan de lichten 19 tot 60 px verder naar rechts dan in het model. De oorzaak is niet gevonden.
- **Glas:** het portaalglas is in Blender iets mat, op de foto's is het helder. Het heldere loketglas staat niet in de glaslijst
  van de kijker (`three/instellingen.toml`) en zou daar dicht worden. Dat valt buiten dit issue.
- **Gevonden, niet opgelost:** de bovenlichten in de voorwand zitten in het model ongeveer 1 m te laag (bovenkant 3,9 m tegen
  4,7 en 5,0 m op F33161). Het hogere portaal verbergt ze nu. Dat hoort bij de buitengevel; er is nog geen issue voor.
- 12.120 driehoeken (was 6.406). Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

## 22 december 2026 · Claude (Claude Code) · B1.8 tochtportaal, tweede ronde (issue 118)

De gebruiker wees op het bovenlicht van de schuine kant (F65731) en vroeg om nauwkeuriger details en realistischer glas.

- **Uitgesneden stijlen en boogjes:** dezelfde als bij het plaatskaartenbureau, met dezelfde bouwstenen en hetzelfde hout. De
  gebruiker zag die overeenkomst. De hoogten zijn in het portaal gemeten (F65729 en F65731).
- **Meer van het bureau:** ook de roede met een neus, de opgelegde panelen, de afschuining van de hoekstijlen en de trede onder de
  tandjes. Elk onderdeel is eerst in het portaal teruggezocht. De stenen plint en de deurkruk van het bureau zijn er niet gevonden.
- **Eerst fout:** in deze ronde stonden er eerst gedraaide zuiltjes onder een geschulpte plank. Het silhouet op F65729 klopte ook
  daarmee, maar de voorkant is vlak. In de vorige ronde ontbraken de boogjes helemaal.
- **Plafond:** balkjes haaks op de gevel, gemeten uit lichte strepen in de bovenlichten van F33161.
- **Eerst fout, in de kroon:** onderkant op 3,00 m (is 2,91), kantelen 8,5 cm dik (ca. 2 cm), opening 4 cm (5,6 cm) en 2,5
  tandje per kanteel (twee). Opnieuw afgelezen uit de schuine kant en het zijfront, recht uit de foto gevouwen.
- **Glas:** helder getrokken glas in plaats van mat glas. Bijna vlak, want op F65731 weerspiegelt een rechte lijn recht. In
  Blender valt nu daglicht in het portaal.
- **Buiten de bestanden van het issue:** `bouwlib/interieur_materialen.py` (het glas) en `bouwlib/interieur.py` (daglicht, en
  gladde rondingen voor het portaal). De lichtkappen van het plaatskaartenbureau gebruiken hetzelfde glas; die zijn nu ook helder.
- **Gezocht:** geen scherpere foto van het portaal gevonden. Het plaatskaartenbureau op F65730 heeft hetzelfde timmerwerk
  scherper in beeld. De zoektocht staat in het dossier.
- **Nog niet goed:** op F65729 staan de lichten 8 tot 22 px (6 tot 10 cm) verder naar rechts dan in het model. De 19 tot 60 px uit
  de vorige ronde kwam voor ruim de helft door de camera van die foto, die ongeveer 0,4 graden te scheef staat.
- 29.048 driehoeken (was 12.120). Het webmodel in `voorbeeld/` is niet opnieuw gebakken.
- Naad in de dubbele deuren (23 december): de bladen stonden 8 mm uit elkaar met niets erachter, zodat er licht
  door de deur viel. Er zit nu een aanslaglat achter de naad, in de middendeur en in beide zijdeuren.

## 22 december 2026 · Claude (Claude Code) · B1.7 foto's leidend (issue 15)

De gebruiker heeft beslist: waar de foto's en de tekening elkaar tegenspreken, volgt het plaatskaartenbureau de foto's.
Daarmee vervallen de open vragen over diepte, pilasters en zijkap.

- **Werkwijze:** de vier camera's en de maten van het bureau zijn samen opgelost, met de zuilen, voetstukken en hekken als
  vaste punten. Daarna zijn de randen van het model over F65730, F65731, F65729 en ZN36252 gelegd, zonder te schuiven.
- **Diepte:** pui, blad en hekken 0,10 m naar achteren (5,47 m diep in plaats van 5,57 m).
- **Pilasters:** 0,08 m breed en 0,085 m voor de pui uit. De borden liggen nu binnen 1,5 fotopixel.
- **Kap:** zijkap 0,13 m naar buiten (4,11 m uit de as), waaier op 3,65 m, middelpunt 0,95 m achter het front. Kroonplank
  0,10 m dik, met de kuif op de achterste helft.
- **Zijschot:** smallere post naast de zuil, bovenlichten met een rechte bovenkant op 2,61 m, ruiten opnieuw afgelezen.
- **Hoogten:** tussenregel, glas en kroonlijst 1,5 tot 2 cm hoger. Hoekloket op 45 graden.
- **Lessenaar weg:** alleen ZN36252 toont hem. Zie de correctie hieronder.
- **Eerst fout:** de lijst kwam 1 cm te hoog uit, en de respond bij de perronwand trok de camera van F65731 scheef. Die
  respond staat in het model niet op zijn plek en is uit de passing gehaald (hoort bij B1.5).
- **Resultaat:** pilasters 14,9 naar 1,2 px, stijlen 7,2 naar 1,7, borden 11,5 naar 1,5, zijkap 11,0 naar 5,0. De hele
  tabel staat in de README van het bureau.
- **Nog niet goed:** de kroonlijst langs het zijschot ligt op F65730 2 tot 3 cm hoger. Op F65731 wijkt de voorhoek van het
  blad 8 px af en één voetstuk 12 px (ca. 4 cm). De oorzaak is onbekend.
- 34.847 driehoeken in de kijker voor het hele bureau (was 35.400). Het webmodel in `voorbeeld/` is niet opnieuw gebakken.

## 22 december 2026 · Claude (Claude Code) · B1.5 zuilen, kapitelen en bogen (issue 117)

De kapitelen zaten 0,9 m te hoog. Zuilen, bogen, sluitstenen, gestreepte zuiltjes en bundels zijn opnieuw opgebouwd.

- **Hoogten:** gemeten op F65731, F65730 en F65729, elk punt op zijn eigen diepte, daarna het gemiddelde. De drie foto's
  verschillen onderling tot 0,14 m; F65731 leest naar boven toe tot 0,08 m te hoog.
- **Bogen:** langs hun straal uitgerold. De ring was eerst te smal en is daarna op 0,405 en 0,44 m gezet.
- **Snede op 959-3210:** zuilharten en schachten binnen 0,02 m. De muurzuilen stonden 0,08 tot 0,1 m verkeerd. De muur aan
  het perron eindigt op 0,78 m uit de wand, met een smalle nek naar de zuil; eerst liep hij op volle breedte door.
- **Muurzuilen:** de foto's zetten ze 0,09 tot 0,14 m dichter bij de wand dan de tekening. De tekening is gevolgd.
- **Kritische ronde langs alle foto's (op verzoek van de gebruiker):** de bundels zijn achtkante pijlers met lange vakken
  baksteen, geen ronde staven met korte banden. De gestreepte zuiltjes hebben alleen liggende voegen. Het kapiteeltje wordt
  pas bovenin breed. Aan de zijbeukkant van de muurzuilen staat geen zuiltje. De blinde boog op de zijmuur van het risaliet
  staat op een pijler, met tegels en twee banden op de muur. De voet is van dezelfde steen als de schacht.
- **Dieren op het kapiteel:** het issue en eerdere versies gingen uit van vier leeuwenkoppen op de hoeken. Op F65731 staan de
  dieren ook bij de schuin geziene zuil in profiel, met links van de console maar een kop. Nagerekend met de camera wijken
  twee dieren onder de bogen hooguit 6 px af (ca. 3 cm), vier op de hoeken 15 px (ca. 7 cm). Omgebouwd naar twee, met een
  slanke kelk en een blok onder de plaat. (De commit van deze stap noemt 2 en 40 px; dat was te stellig.)
- **Eerst fout, hersteld:** zwarte vlakken waar twee vlakken samenvielen (zijmuur, zuiltjes van de bovenarcade), kieren in de
  onderkant van de bogen en een open onderkant van de boogblokken.
- **Zonder normal map:** het issue vraagt een kapiteel met normal map. Daarvoor zijn bestanden nodig buiten deze taak. Eén
  lichte vorm als instantie haalt het doel ook: 116.000 driehoeken voor al het beeldhouwwerk, was 1.034.000.
- **Nog niet goed:** de kapitelen liggen op F65731 en F65730 tot 0,08 m naast de foto, omdat de hoogte het gemiddelde van
  drie foto's is. De panelen onder de bogen missen het verhoogde binnenveld. De voorkant van de dieren is een aanname.
- **Schuift mee, hoort elders:** de lampen hangen nu aan de lagere kruin (B1.9), de gaanderij ligt nog 1,1 m te hoog
  (B1.3), de ribben beginnen nog op de oude hoogte (B1.4).
- `three/instellingen.toml` en `driehoeken_per_afdruk` in `gebouw.toml` noemen nog `masker` en `voluut`; die heten nu
  `kapiteel`, `sluitsteen` en `kapiteeltje`. Niet gewijzigd, valt buiten deze taak. De kijker is niet opnieuw gebouwd.

## 22 december 2026 · Claude (Claude Code) · B1.7 ZN36252 is gespiegeld (issue 15)

- **Gevonden:** het archief toont ZN36252 in spiegelbeeld. Teruggespiegeld is de schildering achterin dezelfde als op de
  noordwand van F65729. Ook de twee deuren horen bij de noordwand (959-3210, F65729); de zuidwand heeft er geen.
- **Eerst fout:** de vorige commit noemt een leesbaar bordje "INGANG" als bewijs. Dat bordje is te onscherp om te lezen.
- **Gevolg:** de foto toont het linker hoekloket en de noordwand, niet het rechter hoekloket en de zuidwand. De camera in
  `interieur.toml` is omgezet. Het bureau is symmetrisch, dus de maten en de restfouten blijven gelijk.
- **Lessenaar:** stond links, niet rechts zoals eerder in het model. Op F65730 is de helft van die plek te zien, naast de zuil,
  en daar staat niets. Hij blijft dus weg.
- **Hoekloketten:** beide zijn op een foto dicht te zien, rechts op F65730 en links op ZN36252.
- De twee deuren in de zuidwand van het model komen van dezelfde vergissing. Dat hoort bij B1.2 en is daar gemeld.

## 22 december 2026 · Claude (Claude Code) · B1.1 lange wanden met nissen en wandpijlers (issue 9)

De twee lange wanden van de hal zijn opnieuw opgebouwd uit 959-3210: schuine dagkanten, openingen op hun plek,
pijlers met consoles, voorbogen onder de gaanderij, tegels en banden. Maten met bron per regel in `interieur.toml`
[wandpijlers.verantwoording].

- **Snede op 2,0 m** (z 2,75) over 959-3210, op de vier zuilassen gelegd: wandvlak, stammen, dagkanten, ramen en deuren
  binnen 0,05 m. Achter het bureau staat raam-deur-raam.
- **Correctie op het dossier:** de stam is 0,42 m breed en steekt 0,235 m (plein) en 0,34 m (perron) voor het wandvlak uit.
  De eerdere 0,55 x 0,76 m was de stam met plint, gemeten vanaf de deur.
- **Lichten:** 959-3206 tekent boven elke perrondeur drie lichten, niet twee. Elk licht heeft een eigen boogje en het
  middelste van drie is hoger (959-3205, 959-3206, F33161).
- **Bogen boven de perronopeningen:** eerst bijna een halve cirkel, nu een vlakke segmentboog (pijl 0,42 m op het wandvlak).
  Binnen zijn ze op geen foto te zien; 959-3206 geeft dezelfde straal als het raam op F33161.
- **Boogblokken:** eerst vier gebouwd, naar F65731. F33161 laat er vijf zien. Hersteld.
- **Banden:** binnen en buiten op dezelfde lagen. De vier onder de gaanderij komen van F65729 en F65731 en liggen binnen
  0,15 m op de gevels. De hoge banden komen van de gevels; F33161 en F65730 bevestigen de onderste.
- **F33161 en F65729 spreken elkaar tegen:** op de pleinwand geeft F33161 hoogten die 4 tot 6 procent lager liggen, oplopend
  met de hoogte. De voorgevel 959-3205 bevestigt F65729 (dorpel 0,99, deurkroon 3,16, banden). Hoogten dus van F65729 en
  de gevel, vormen van F33161. De oorzaak van het verschil is niet gevonden.
- **Camera voor F33161**, passend gemaakt op zuilen, muurzuil, raam en deur, voor wie de foto weer nodig heeft: positie
  (-6,454; 11,767; 2,171), richting -79,237 graden, lens 32,085 mm, verschuiving (0,0004; 0,2641), rol 0,247 graden, beeld
  2600 x 2820.
- **Zuidkant van het plein:** twee deuren en een raam, zoals 959-3205 en GN11218 (1935); de plattegronden tekenen
  raam-deur-raam. Beslispunt 0.1.3 staat nog open.
- **Eerst fout, hersteld:** de consoles stonden met de voorkant verkeerd om, wat je alleen in de kijker ziet; een zwarte kier
  langs het risaliet; een kier naast het kozijn waardoor je langs de boog naar buiten keek.
- **Aannames (C):** de knop van de console aan het perron, de diepte van de voorboog (0,30 m) en de stam boven de gaanderij.
- **Nog te zien, hoort elders:** de gaanderij ligt 1,1 m te hoog (B1.3), de steen is te licht (B1.12), de kopwanden staan
  bij het plein 0,18 m naast de tekening (B1.2) en de zuilen en bogen zijn te hoog (B1.5).
- **Later bijgesteld:** aan het plein had de korte muur bij de muurzuil ook aan de kant van de middenbeuk een stenen eind.
  F65729 laat daar een doorlopende muur zien (de zijmuur van het risaliet). Dat deel ligt nu 1,5 cm achter die muur, die bij
  B1.5 (issue 117) wordt gemaakt.
- 19.978 driehoeken voor beide wanden (budget 20.000). De kijker en het webmodel zijn niet opnieuw gebouwd.

## 23 december 2026 · Claude (Claude Code) · B1.1 diepte van de pleinwand en voet van de pijlers (issue 9)

De gebruiker vond de pleinwand op de render te vlak, miste details onder aan de pijlers en zag in de overlay dat de rode
lijnen bij de deur en de pijlers iets te ver naar links lagen. Dat klopte alle drie. Het model is opnieuw over F65729 gelegd.

- **Wandvlak:** van y 0,745 naar 0,72. Met camera en wand samen opgelost geeft F65729 0,70 (spreiding 0,015); de lijn op
  959-3210 loopt op 0,725.
- **Nissen:** de wand springt nu haaks terug naar een stenen raamplaat, 0,11 m aan het plein en 0,135 m aan het perron. Eerst
  liep er een flauwe schuine kant van de wand naar het glas, waardoor de nis geen schaduw had. De hoek zelf heeft een kleine
  schuine kant (0,045 bij 0,05 m), die boven de tegellijst uitloopt en om de boog heen gaat. 959-3210 tekent hem op beide wanden.
- **Pijlers:** één voetblok met een schuine bovenkant in plaats van twee treden, een schuine kant op de hoeken die boven het blok
  uitloopt, en een voeg op 1,2 m. De stam steekt 0,225 m uit (was 0,235).
- **Verder toegevoegd:** plint met kopje en tegellijst die de nis in lopen, een lichte rand om de tegels, een gladde steen onder
  de dorpel en voetjes aan de raamstijlen. De console is smaller (0,31 m) en de knop zit half in de pijler.
- **Deurruiten aan het plein:** helder en in de deur zelf. F65729 en F33161 tonen geen lood. Eerst zat er een glasvlak achter de deur en
  keek je er schuin langs, tegen de donkere achterkant van de gevel. De twee staande grepen zijn vervangen door één liggende
  kruk op de noordelijke vleugel, en de deurkroon ligt nu bijna gelijk met het kozijn (F65729);
  eerst stak hij buiten de nis.
- **Eerst fout, hersteld:** de camera van F65729 in [camera] staat ongeveer 0,4 graden te scheef. Daardoor leek de wand eerder
  0,1 tot 0,2 m dieper te liggen, en in deze ronde de pijler 2 tot 3 cm te ver naar voren. Ook heb ik de wand eerst de
  verkeerde kant op geschoven; de overlay liet dat zien.
- **Camera voor F65729**, voor wie hem weer nodig heeft: positie (-5,4818; 8,521; 2,371), richting -22,8584 graden, helling
  -0,0238, rol 0,5594, lens 32,2245 mm, verschuiving (0,0352; 0,2536). [camera] is niet gewijzigd (issue 116).
- **Resultaat:** pijlers, voetblokken, nissen, plint en deur vallen in de overlay binnen 1 tot 2 px samen. De deurruiten waren op
  de foto 2 tot 3 px breder. Dat leek overstraling, maar de randen, teruggerekend naar het deurvlak, geven smallere roeden
  (0,06 m) en vleugels die 3 cm achter het kozijn liggen. Zo zijn ze gebouwd. 959-3210 tekent de vleugels gelijk met het
  kozijn; dit wijkt dus 3 cm van de tekening af.
- **Kieren gedicht:** het kalf van de ramen en de lijst boven de perrondeuren hadden geen onderkant, zodat je er van onderaf
  langs keek naar het glas. Dat viel pas op in de render naast F33161.
- **Aannames (C):** aan het perron zijn het voetblok, de hoogten waar de schuine kanten uitlopen, de breedte van de console en de
  regel onder de bovenlichten overgenomen van het plein. Daar staat op elke foto iets voor.
- 19.968 driehoeken (was 19.978, budget 20.000). De kijker en het webmodel zijn niet opnieuw gebouwd.

## 23 december 2026 · Claude (Claude Code) · voorwand van het risaliet (issue 167)

De voorwand van het risaliet had van binnen geen eigen vorm: de lichten boven het tochtportaal ontbraken en klok en middenvenster waren twee losse gaten.

- **Boven het tochtportaal:** drie nissen met elk drie lichten, het middelste hoger. Ze steken boven het plaatskaartenbureau uit zoals op F33161.
- **Klok en middenvenster:** één nis van de voet van het venster tot boven de klok, met twee lichten, een lijst om de klok en aan elke kant een driehoekje
  glas (F33161, 959-3211). Vijf donkere blokken in de boog.
- **Vensters naast de klok:** eindigen nu binnen en buiten op dezelfde hoogte, 12,02 m boven het trottoir.
- **Zijwanden:** de lichten van de lage openingen zijn 0,01 tot 0,16 m hoger, zodat ze gelijk liggen met de gevel. De nisboog ging 0,08 m mee.
- **Bouwde niet:** met de gevel van #47 en de hal van #9 samen vroeg de wachtkamer een venstermaat die niet meer bestond, en liep de muur onder het
  dwarsdak door het nieuwe dak. Beide zijn hersteld.
- **Overgenomen (C):** deurkroon en banden van deze wand komen van de zijwanden; er staat op elke foto iets voor.
- De hoge vensters hebben rondom de hal de zware roeden van buiten, op dezelfde hoogten, en het glas begint boven een vlakke borstwering (F65727, F33161).
- De wijzerplaat is van binnen gelijk aan die van buiten: losse cirkels, en IIII tot en met VIII met de voet naar de rand (F33161).
- Maten in `[wandpijlers.risaliet]`, bronnen in `[wandpijlers.verantwoording]`. Zie ook `LOGBOEK.md`, #167.

## 24 december 2026 · Claude (Claude Code) · B2 en B1.5: het interieur past op de nieuwe gevels (opmerking bij pull request 187)

De review-agent bouwde de hal met de nieuwe gevels van A7, A9 en F1 erbij. Het interieur bouwde toen niet meer en de wachtkamer
verloor haar drie vensters aan het plein. Beide versies van de gevel moeten blijven werken.

- **Vensters van de wachtkamer:** het glas van de nieuwe gevel ligt op y 1,08, 6 cm voorbij het binnenvlak op 1,02. De wand vond
  daardoor geen openingen. Het binnenvlak ligt nu 0,58 m achter het voorste gevelvlak, op y 1,18, zoals 959-3203 het tekent
  (`pleinwand_m`). Eerst gold de muurdikte van de hal, 0,42 m.
- **Lambrisering:** plaats en dorpel van de vensters komen uit de gebouwde gevel en niet meer uit sleutels in `gebouw.toml`. Die
  sleutels bestaan bij de nieuwe gevels niet meer.
- **Geen stille fout meer:** vindt de wachtkamer minder vensters dan de gevel er heeft, dan stopt de bouw met een melding.
- **Zijmuur van het risaliet:** achter de muur ligt een hulpvlak dat met de buitengevel meeschoof, van x 5,18 naar 4,96. Het kwam
  daardoor vóór de muur (5,045) en vóór de nis van het wapen (4,98) te liggen: het wapen was weg en in de muur zat een naad. Het
  vlak staat nu vast op 5,18 (`wang_achter_m`).
- **Tochtportaal:** het stond gerekend vanaf de voorwand en schoof 0,20 m de hal in, omdat het risaliet nu 2,8 m uitsteekt in plaats
  van 3,0 m. Het staat nu vast op y 0,18, de plaats waar het op F33161, F65731 en F65729 past (B1.8). `zijschot_m` telt daarom
  vanaf de hallijn. Met de nieuwe voorgevel is het portaal 2,34 m diep; 959-3210 tekent 2,54 m, met het portaal 0,14 m verder de hal in.
- **Muur boven de zuilen:** de nieuwe zijwand van het risaliet ligt 0,22 m verder naar binnen. De muur stak daar bij het plein en
  bij het perron 3 cm door naar buiten, tussen z 13,2 en 14,0. Dat stuk ligt boven het gewelf van de zijbeuk en is binnen niet te
  zien; het stopt nu 5 cm binnen de buitenkant.
- **Getoetst** met de gevels van nu en met `proef/levering-4` (fbd9c98). Beide bouwen zonder fouten, met 3 en 3 vensters in de
  wachtkamer. Zuilen, loketten en schilderingen zijn in beide modellen vlak voor vlak gelijk; de andere verschillen zitten bij de
  vensters en de voorwand. Vanuit zeven punten in de hal zijn 280.000 stralen geschoten om kieren in wanden en gewelf te vinden. Er
  is er geen. Alleen naast de stijl van het middelste venster komt met de nieuwe gevel een randje van ca. 1 cm van de buitenstijl
  in beeld; A2.5 maakt dat venster opnieuw.

## 24 december 2026 · Claude (Claude Code) · B1.5 en B1.1 t/m B1.4: alles boven de zuilen op één hoogteschaal (issue 117)

De foto's van de hal waren het boven de zuilen niet eens over de hoogten, tot 0,11 m. Het model stond op het gemiddelde en paste
daardoor nergens precies.

- **Oorzaak:** de camera van F65731 stond te hoog, en de afdrukken uit 1892 (F65731, F65733) zijn in de hoogte 3 tot 4% verder uitgerekt
  dan die uit 1895 (F65729, F65730). Camera's en hoogten zijn samen opnieuw gepast. `[camera]` heeft nu per foto een `hoogteschaal`.
- **F65733 is de andere kant op genomen.** De foto kijkt vanaf de gaanderij aan het perron naar het plein, in de noordelijke zijbeuk, en
  niet vanaf het plein naar het perron. De doorgang op de foto is dus die van het perron. De muur op de gaanderij aan het plein is nu
  dicht, zoals 959-3211 en F65729 hem tonen.
- **Hoogten:** kruin van de zijbogen 6,175 m (was 6,30) en van de middenbogen 7,20 m (7,33), lijst 6,89 en 7,87 m (6,98 en 8,02).
  Gaanderijbogen, gewelf, bundels en banden zijn meegegaan. Het gewelf van de zijbeuken ligt ca. 0,4 m lager.
- **Voorbogen onder de gaanderij:** aan beide wanden een vlak segment op rechte benen, met vijf blokken en een rol op de hoek. De bogen
  aan het plein en onder de middelste gaanderij waren rond en te diep. Daaronder een baksteenlijst met gepleisterde vakjes.
- **Consoles aan het plein:** hol met cannelures, blokken, voluut en geribde knop, gemeten op twee consoles van F65729. Aan de zijmuur
  van het risaliet hangt een kortere console onder de buitenste boog.
- **Middelste gaanderij aan het plein:** rand 0,15 m terug, met een pijler in de hoek.
- **Dagkant van de scheibogen:** drie vakken per helft in de zijbogen en vijf in de middenbogen, met een dubbele rand. Het model had er
  zeven gelijke. Geteld in uitgerolde dagkanten van vijf bogen.
- **Blinde boog op de zijmuur van het risaliet:** dagkanten op y -1,11 en 1,16, met een groef achter de kraal.
- **Gestreepte zuiltjes:** elke band apart gemeten, met vijf of zes lagen baksteen per vak.
- **Laatste ronde, foto naast model op het wandvlak rechtgetrokken:** de lagen van de drie pijlers van een bundel liggen gelijk (ze zaten 5 tot
  10 cm te hoog); het zuiltje boven de sluitsteen heeft een hogere voet, drie lagen baksteen en een korter kapiteel; de console onder een
  hoekbundel is een blok van 0,3 m zonder dekplaat (was 0,5 m); onderaan een muurdam ligt alleen naast de opening een blok natuursteen; de
  rozetten van het gewelf hangen 8 cm minder diep en de kleine knoppen 12 cm.
- **Bundels en gordels, met de lijnen uit de code over F65733, F65731 en F65729:** de drie pijlers van een bundel waren regelmatige
  achtkanten met donkere kieren ertussen. Nu staan ze strak tegen elkaar, met smalle schuine kanten, en liggen de zijpijlers 0,14 m terug.
  De middelste pijler buigt met de gordel mee en gaat in een stenen blok over in drie staven met smalle groeven, de buitenste schuin op de hoek.
  De gordels zijn onderaan tot 0,1 m verschoven en de staande voegen lopen door in de pijlers. De knoppen onder de diagonalen hebben een
  achtkante kraag en een geribde bol, en zijn van onderen dicht.
- **Bogen van de gaanderijen:** de muur op de zuiltjes is 0,21 m dik en niet 0,27 m. Dat volgt uit de voor- en achterrand van drie bogen
  op F65730, F65733 en F33161. De ring heeft een schuine binnenrand, en de boog knijpt onder het hart iets in tot op de roos. In de
  zijbeuken ligt de boog 0,1 m lager, boven de ingang 0,15 m hoger. Die laatste hoogten waren in deze taak eerst te ver verlaagd: F33161
  heeft een eigen hoogteschaal en is nu met twee punten van F65729 omgerekend.
- **Hoek bij de ingang:** de bundel staat 0,14 m dichter bij de voorwand, de console hangt tegen het zichtbare wandvlak (hij zat in de muur)
  en de muraalboog boven de schildering ligt hoger. De steenlagen op de muur van het wapen liggen 0,1 m hoger, gelijk met die van de bundel,
  en lopen de hoek om in de nis. Alle hoekbundels hebben nu dezelfde gesneden console.
- **Meetfout hersteld:** een deel van de aflezingen van F65729, F65730 en F65731 was gedaan met camerastanden van vóór deze taak, tot
  13 px ernaast aan de rand van het beeld. De maten bij de ingang en van de bogen zijn opnieuw gemeten met de standen uit `[camera]`.
- **Hoge vensters aan het plein:** op F65733 liggen de vier zware roeden op 7,14, 8,02, 8,89 en 9,60 m, in het model op 7,36, 8,29, 9,20 en
  9,90 m. Dat is overal 0,97 keer de hoogte van de gevel. De vensters staan dus niet verkeerd: de hal is 3% te laag (zie "Open"). De
  banden op de pleinwand zijn op F65733 0,1 tot 0,3 m lager dan in het model. Dat is nog niet gewijzigd, net als de vorm van de
  raamnissen; het hoort bij de volgende taak over de pleinwand.
- **Niet gedaan:** de voorwand van het risaliet ligt op 959-3210 en F65729 0,1 m verder naar het plein. Het buitenvlak van de gevel ligt
  op de bladen ook zo veel verder. Dat moet samen met A2.1 (zie B1.1, open vragen).
- **Open:** de afdrukken uit 1895 zijn zelf in de hoogte ca. 2,2% gekrompen, en de roeden van F65733 geven 3%. Alle hoogten kloppen
  onderling, maar de hal is 2 tot 3% te laag. Oprekken raakt ook het plaatskaartenbureau en de vensters; dat gaat eerst als voorstel naar de eigenaar.
