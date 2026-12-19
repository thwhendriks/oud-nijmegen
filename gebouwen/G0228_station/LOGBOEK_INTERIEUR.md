# Interieur station G0228 · issue 2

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
