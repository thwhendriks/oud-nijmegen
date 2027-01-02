# Logboek: de three.js-kijker van het station (G0228)

Een tweede kijker naast de demopagina, om te vergelijken. Buitenkant en hal zijn één ruimte: je loopt
van het plein onder de luifel door de middelste deur de hal in, en ziet door de ruiten naar buiten en
naar binnen.

- Pagina: https://thwhendriks.github.io/oud-nijmegen/three/
- Eerste versie (model-viewer): https://thwhendriks.github.io/oud-nijmegen/
- Branch: `claude/g0228-station-three-9f5f9f` (issues #1 en #2)

## Ronde 1 — 2026-12-21, Claude Opus 5.5

### Wat er staat

| Map of bestand | Wat |
|---|---|
| `bouwlib/three_scene.py` | bouwt buitenkant en hal samen in één Blender-scène, met de bestaande modules |
| `bouwlib/three_uitvoer.py` | verdeelt in groepen, bakt licht en texturen, schrijft GLB en `scene.json` |
| `bouw.py` | alleen een optie `--three` erbij; de rest is ongewijzigd |
| `three/instellingen.toml` | hoe het model naar de browser gaat (lichtkaartdichtheid, tegelmaten, lichte stand) |
| `three/web/` | de pagina en de kijker (`kijker.js`) |
| `three/gereedschap/pak.mjs` | comprimeert GLB en texturen naar `three/site/` |
| `three/gereedschap/publiceer.sh` | zet `three/site/` in de submap `three/` van gh-pages, en niets anders |
| `three/vergelijking/` | schermbeelden van dezelfde standpunten in beide kijkers |

`gebouw.toml`, `interieur.toml` en de bouwmodules van buiten en binnen zijn niet aangeraakt. Alle maten
komen uit de bestaande generator.

### Techniek, en waarom

**Licht in twee delen.** De demopagina bakt licht en materiaal samen in één textuur per bouwdeel van
2048 px en tekent die onverlicht. Dat is goedkoop en ziet er van een afstand goed uit, maar van dichtbij
wordt alles wazig (een baksteen is dan een paar pixels) en de schaduw kan niet anders dan hij gebakken is.
Hier is het licht gesplitst:

- **De zon is live**: een `DirectionalLight` met schaduwkaart (4096 px, in de lichte stand 2048). Het vak
  van de schaduwkaart volgt de kijker: binnen 44 m (scherpe schaduwen van zuilen en roeden op de vloer),
  buiten 150 m. De schaduwkaart wordt alleen opnieuw getekend als je ver genoeg bent verplaatst.
- **Hemellicht en weerkaatst licht zijn gebakken** in Cycles: in een lichtkaart per groep (grote vlakken)
  of per hoekpunt (snijwerk, smeedwerk, roeden: duizenden kleine vlakken waarvoor een lichtkaart te grof is).
  In het gebakken licht zit ook het zonlicht dat via vloer en muren terugkaatst, maar niet het directe
  zonlicht: dat komt live. Daarvoor is de zonneschijf uit de Nishita-hemel vervangen door een gelijkwaardige
  zonnelamp (gemeten: 17,4 W/m², kleur (1,00 0,77 0,48)), zodat het directe deel apart te bakken is.
- **Ontruisen.** In de hal komt bijna al het licht via een of meer weerkaatsingen; de eerste bak gaf
  vlekken over gewelf en vloer. Drie maatregelen: elke texel even veel monsters (adaptief bemonsteren uit,
  dat stopte de donkere texels te vroeg), binnen 192 monsters, en daarna OpenImageDenoise (de denoiser van
  Blender, via de compositor van een lege scène) over de ruwe lichtkaart. Licht per hoekpunt wordt twee
  keer met de buren gemiddeld.
- **Glans** komt uit rondom-beelden, gerenderd in Cycles: op het plein alleen lucht en bestrating (voor
  gevels en ruiten, die anders zichzelf spiegelen), vlak boven de grond met alles erin (voor de plassen),
  en midden in de hal. Het gebakken hemellicht dempt de glans: in een hoek of onder een lijst spiegelt
  het minder.
- **Plassen**: de bak bewaart per texel de ruwheid van de bestrating (in alfa van de lichtkaart). Waar die
  laag is, is de steen donkerder, het oppervlak vlak en spiegelend. De plassen liggen dus waar het
  procedurele materiaal van de renders ze legt.
- **Belichting**: AgX-tonemapping zoals in Blender, buiten −0,5 stop zoals de renders. Binnen 4,8 stop
  hoger (`[web] bak_belichting_interieur_stops` uit `gebouw.toml`, zoals de gebakken hal van de
  demopagina); de belichting went in ongeveer een seconde als je door de deur loopt.

Waarom niet alles live (alleen three.js-lampen en omgevingslicht)? Dan ontbreekt het weerkaatste licht,
en dat is in de hal bijna al het licht: de gewelven en de loketten krijgen geen directe zon. Waarom niet
alles gebakken zoals de demopagina? Dan blijft het detail grof. De splitsing geeft zon en schaduw scherp en
zacht licht waar het hoort, met een gebakken deel dat zonder materiaal is en dus grof mag zijn.

**Materiaal als herhalende textuur.** Elk procedureel materiaal uit `materialen.py` en
`interieur_materialen.py` wordt in Blender op een vlak gebakken (kleur, ruwheid, reliëf) en naadloos
gemaakt. De maat van de tegel volgt het patroon uit de bron (baksteen 0,22 × 0,0625 m in halfsteens
verband, lei 0,26 × 0,16 m enz.), zodat de voegen kloppen met de demopagina. Het reliëf zit als normal map
in dezelfde textuur als de ruwheid. De tegelvloer van de hal heeft een eigen indeling met biezen en
herhaalt niet: die is in zijn geheel gebakken (4096 px). Dat geldt ook voor de leien van de pleinluifel:
die liggen in rijen op vaste hoogte boven de dakrand (cb6ec1e), en zijn op het dak zelf gebakken (2048 px).
Het glas-in-lood krijgt het loodpatroon uit de bouw (`Patroon` / matglas).

**Compressie en laden.** Geometrie met meshopt en gekwantiseerde posities, texturen als KTX2 met mipmaps
(op de videokaart blijven ze gecomprimeerd): ETC1S voor kleur, lichtkaarten en lucht (vier tot zes keer
kleiner), UASTC voor reliëf en ruwheid, waar ETC1S de kanalen door elkaar haalt. Volgorde: lucht en spiegelbeelden, dan het gebouw
met zijn licht (eerste beeld), dan de texturen, dan de hal met texturen. De pagina tekent alleen als er
iets beweegt.

**Lichte stand voor telefoons.** Automatisch op een aanraakscherm met een klein scherm of bij weinig
geheugen (`?licht` en `?vol` forceren). Halve texturen, schaduwkaart 2048, snijwerk en smeedwerk
vereenvoudigd, pixelverhouding hoogstens 1,5. Gaat de videokaart toch onderuit (`webglcontextlost`), dan
laadt de pagina opnieuw in de lichte stand en onthoudt dat.

**Bediening.** Eén vinger kijkt rond (het beeld volgt de vinger), tik op de vloer om erheen te lopen (tik
je op een muur, dan loop je tot ervoor), twee vingers knijpen om in te zoomen. Buiten het volledige scherm
draait een veeg alleen opzij: een verticale veeg scrolt de pagina (`touch-action: pan-y`). Op de computer:
slepen, scrollwiel, pijltjes of WASD. Standpunten vliegen; van buiten naar binnen loopt de beweging door de
middelste deur.

**Betrouwbaarheid.** Elke driehoek draagt de klasse (A, B, C, omgeving) als attribuut uit de bouw; de knop
kleurt buiten en binnen in dezelfde kleuren als de demopagina, als vlakke kleur los van de belichting.

**Weggelaten.** De wachtkamer en het buffet (niet te zien van buiten of uit de hal). Het beeldhouwwerk
van de hal (leeuwenkoppen, voluten) is vooraf vereenvoudigd, in de lichte stand ook snijwerk en smeedwerk.
three.js 0.188.0 staat als vaste versie in `gereedschap/package.json` en gaat mee naar de site
(`lib/three`); de pagina haalt niets van een andere server.

### Opnieuw bouwen

```
scripts/blender.sh --background --python gebouwen/G0228_station/bouw.py -- --three
cd gebouwen/G0228_station/three/gereedschap && npm ci && node pak.mjs
```

De bouw schrijft naar `three/uit/` (niet in git), het inpakken naar `three/site/` (niet in git). Voor
het inpakken zijn nodig: Node 20+ en `basisu` (Homebrew: `brew install basis_universal`). Om alleen enkele
groepen te proberen: `THREE_ALLEEN=buiten_baksteen_lm,binnen_gewelfkalk_lm` met `--uit <andere map>`
(zo'n proef schrijft een onvolledige `scene.json`; niet in `three/uit/` doen).
`--alleen-web` en `--alleen-modellen` bij `pak.mjs` slaan de trage texturen over.
Na een nieuwe bouw altijd alles inpakken: met `--alleen-modellen` staan de nieuwe UV's bij de oude lichtkaarten.
Sinds ronde 4 wordt het gebakken licht bewaard; zie daar wat er wanneer opnieuw bakt.

Lokaal bekijken: `python3 -m http.server -b 127.0.0.1 8765 -d gebouwen/G0228_station/three/site`.

Publiceren: `gebouwen/G0228_station/three/gereedschap/publiceer.sh`. Dat haalt gh-pages op, vervangt
alleen de map `three/`, weigert als er iets anders zou veranderen, en pusht zonder force (bij een
botsing: opnieuw ophalen en opnieuw proberen).

### Meetwaarden (21-12-2026, Mac mini M1, browserpaneel van de Claude-app)

Gemeten op dezelfde machine; de eerste versie op https://thwhendriks.github.io/oud-nijmegen/, de tweede
lokaal (127.0.0.1) met de bestanden die op gh-pages komen. Overdracht met gzip zoals GitHub Pages die geeft.

| | eerste versie (model-viewer) | tweede versie, volle stand | tweede versie, lichte stand |
|---|---|---|---|
| Download buiten | 12,1 MB (station_web.glb) | 2,8 MB model + texturen | 2,2 MB model + texturen |
| Download hal | 6,3 MB (interieur_web.glb, apart) | 11,7 MB model | 5,0 MB model |
| Texturen | in de GLB's | 16,1 MB (KTX2) | 4,6 MB (KTX2) |
| Lucht en spiegelbeelden | 0,7 + 0,2 MB | 1,0 MB | 1,0 MB |
| Totaal buiten en hal | ≈ 18,4 MB (+ 6,3 MB bij de hal) | ≈ 32 MB | ≈ 14 MB |
| Driehoeken in beeld | 197.000 buiten, 193.000 hal | 1,37 miljoen (hal altijd mee) | 0,49 miljoen |
| Tekenopdrachten | 69 buiten, 48 hal | 85–99 | 88–91 |
| Beelden per seconde (draaien) | 61 (vast op 60 Hz) | 36–41 (pixelverhouding 2) | niet zinvol gemeten (geen telefoon) |
| Geheugen | JS 32 MB | GPU ≈ 194 MB (geschat), JS ≈ 185 MB | GPU ≈ 59 MB, JS ≈ 70 MB |
| Eerste beeld | na laden van de hele GLB | na 0,6 s lokaal (lucht en gebouw met licht, nog zonder fijne textuur) | |

De laadtijd over het net staat hieronder bij *Gepubliceerd*. De eerste versie toont buiten of de hal;
de tweede laadt beide en tekent ze samen.

Bouwen: 75 minuten in Blender (piek 5,2 GB geheugen), inpakken 2 minuten. `three/uit/` is 110 MB,
`three/site/` 67 MB (beide standen samen; een bezoeker haalt één stand).

### Gepubliceerd

gh-pages, alleen de map `three/` (commits 7a5e391, 5179fb5, 46ba1c3; daarbuiten niets gewijzigd, geen
force push). Beide adressen gecontroleerd: de eerste versie laadt en toont het station zoals voorheen;
de tweede laadt zonder fouten in de console, in de volle stand (1211 × 908) en in de telefoonmaat
(375 × 812, lichte stand vanzelf). Koud geladen over het net in de volle stand: 32,6 MB in 3,5 s, eerste
beeld na 1,3 s (snelle vaste verbinding; op 4G reken op tien keer zo lang).

GitHub Pages gaf tijdens het testen twee keer een 503 op een textuur. De kijker probeert nu vier keer
opnieuw, en een textuur die toch niet komt is niet meer fataal (de gemiddelde kleur blijft staan).

Gevraagd in #1 of de publicatiestap van de demopagina `three/` laat staan; nog geen antwoord.
`hulp/publiceer.sh` vult een lege map; wordt gh-pages daarmee in zijn geheel vervangen, dan verdwijnt
`three/` en moet `three/gereedschap/publiceer.sh` opnieuw draaien.

### Wat beter is

- **Detail van dichtbij.** Baksteen, voegen, leien, natuursteen en hout hebben een eigen textuur met
  reliëf; de eerste versie heeft één textuur van 2048 px per bouwdeel. Zie `vergelijking/` (topgevel).
- **Licht.** De zon werpt echte schaduwen die meebewegen als je loopt (luifelstijlen op de trappen,
  de lantaarnpaal op het plein, zuilen en roeden op de tegelvloer). Het gebakken licht is zacht en
  ontruisd.
- **Eén ruimte.** Van het plein onder de luifel door de middelste deur de hal in; het oog went binnen.
  Door de ruiten zie je de hal van buiten en het plein van binnen.
- **Plassen** spiegelen met de kijkhoek mee in plaats van een vast gebakken spiegelbeeld.
- **Betrouwbaarheid** binnen en buiten in dezelfde kleuren, onafhankelijk van de belichting.
- De pleinluifel, stationsklok en ingang uit commit cb6ec1e (bestek 1034) zitten erin; de leien van
  de luifel zijn op het dak zelf gebakken, zodat de rijen gelijk lopen met de dakrand.

### Wat slechter is (eerlijk)

- **Zwaarder.** Volle stand ≈ 32 MB tegen ≈ 18 MB, en 1,4 miljoen driehoeken tegen 0,2 miljoen; op de
  M1 36–41 beelden per seconde in plaats van 60. Het snijwerk van de hal (641.000 driehoeken) is het
  grootste deel; het wordt ook getekend als je buiten staat.
- **Niet op een echte telefoon getest.** De lichte stand is alleen in de telefoonmaat van de browser
  bekeken. Of Safari op een iPhone hem houdt, moet Tim beoordelen (zie *Demo op de telefoon*: de eerste
  hal liep daar vast).
- **Plassen** zijn minder spectaculair dan in de eerste versie: die heeft een gebakken spiegelbeeld van
  het station (dat bij lopen niet klopt); hier spiegelt een rondom-beeld vanaf het plein, en de plassen
  ogen vooral als donkere, natte plekken.
- **Lichtlekken**: dunne lichte randen langs enkele gewelfribben en bogen in de hal (naden in de
  lichtkaart).
- **Slecht gepakte lichtkaarten**: enkele groepen buiten (natuursteen 2%, gietijzer 1%, kozijn 2% van
  hun kaart gebruikt) hebben daardoor grof hemellicht. Het zonlicht is live en scherp, dus het valt
  weinig op; volgende ronde: andere UV-pakking.
- **Noordkant en perronzijde** zijn donker en blauwig (alleen hemellicht); de eerste versie is daar
  lichter.
- **De stoffering op het plein** (tramhuisje, kiosk, lichtmast) staat op de plek uit de huidige
  `gebouw.toml`; in de gepubliceerde eerste versie staat die anders, waarschijnlijk een oudere bouw.
  Daardoor wijken de beelden van het plein ook in de opbouw af.
- Glas-in-lood buiten spiegelt alleen lucht en plein, niet het station zelf.


## Ronde 2 — 2026-12-21, Claude Opus 5.5

Aanleiding: Tim zag in de hal wolken en lichte lijntjes langs ribben en bogen. Een andere sessie las de
code mee en gaf vijf mogelijke oorzaken en twee voorstellen om de bouw te versnellen. Alles hieronder is
gemeten, niet aangenomen.

### Wat het was

- **Lichte lijntjes langs ribben en bogen**: live zonlicht. Met de zon uit verdwenen ze. three.js tekent
  standaard alleen de achterkant van een vlak in de schaduwkaart, en daken en gewelven zijn enkele vlakken:
  de zon viel door het dak en scheerde langs de zijkanten van de ribben. Nu `shadowSide = DoubleSide`;
  buiten geen schaduwacne gezien (topgevel, onder de luifel).
- **Wolken**: niet de kleurverhouding van de lichtkaart (de grove variatie daarvan is 2–6%), maar het licht
  zelf (28–64%). Vergeleken met een referentiebak van 1024 monsters (muren en gewelf) is de grove verdeling
  bij 192 monsters al echt licht: correlatie 0,999 tot 1,0 op schaal van een meter. Dat is zonlicht dat via de
  vloer terugkaatst. Op ongeveer 0,4 m bleef wel ongeveer 15% ruis over, en die haalt de denoiser niet weg.
  Nu: 512 monsters voor de lichtkaarten van de hal (licht per hoekpunt blijft op 192 en wordt met de buren
  gemiddeld), OIDN met een normaalkanaal (gebakken in objectruimte; geen albedo, want de kaart bevat licht),
  1,5 texel vervaging binnen. RTLightmap van OIDN is niet gebruikt: dat kan alleen met de losse
  `oidnDenoise`, en daarvoor moet iets geïnstalleerd worden.
- **ETC1S op de hal**: na contrastrekken blokjes van 4 × 4 op het gewelf (gemiddeld 3,7 tegen 2,8 stappen
  fout voor UASTC). De lichtkaarten van de hal gaan nu als UASTC.
- **Slecht gepakte lichtkaarten buiten**: lijsten en profielen hebben elk een marge van 3 texels; de eilanden
  krompen en de kaart bleef leeg. Nu wordt na het pakken de bedekking gemeten en wordt de kaart groter (met
  een kleinere marge) zolang minder dan een zesde gevuld is: natuursteen van 2% naar 23% (2048 px),
  gietijzer van 1% naar 30% (1024 px).

### Bouwtijd

Elke stap logt nu zijn tijd (`STAP …`). De bouw van ronde 2 (71 minuten):

| stap | tijd |
|---|---|
| scène, verdelen en UV's | 354 s (het herpakken kost hier tijd) |
| tegels | 564 s, 5 uit de cache |
| licht bakken | 3182 s (de hal op 512 monsters: 1828 s voor fase A binnen) |
| ontruisen | 70 s |
| lichtkaarten samenstellen | 105 s |
| rondom-beelden | 50 s |
| export en lichte versie | 10 s |

Tegelcache: `three/cache/tegels/` (niet in git). Sleutel: een hash van alle knopen van het materiaal (met
instellingen, invoerwaarden, kleurverlopen, groepen en verbindingen) en de bakinstellingen (maat, coord,
px, samples). `THREE_TEGELS_OPNIEUW=1` bakt alles opnieuw; `TEGEL_VERSIE` in `three_uitvoer.py` ophogen
maakt de hele cache oud. Een aparte scène om tegels in te bakken levert weinig op (klaarzetten per bakstap
≤ 1 s) en is niet gedaan.

Voor proeven: `THREE_INSTELLINGEN=<ander toml-bestand>` (bijvoorbeeld meer monsters) en
`THREE_DEBUG=<map>` (bewaart per groep de ruwe bakken als `.npz`).

### Gevolg voor de download

Volle stand ≈ 37 MB (was 32): de grotere lichtkaarten buiten en UASTC in de hal. Live gemeten: 37,1 MB in
3,6 s, eerste beeld na 1,3 s. Lichte stand ≈ 15 MB.

### De klok loopt

Op verzoek van Tim: de klok op de pleinluifel geeft de tijd in Nijmegen aan (`Europe/Amsterdam`, ook
voor bezoekers in een andere tijdzone). De minuutwijzer verspringt elke minuut in een derde seconde, met een
klein naveren, zoals een slaafklok op een station; de uurwijzer schuift mee. In de bron (`gebouw.toml`,
`klok_uren = 1`, `klok_minuten = 0`) staan de wijzers op één uur; dat blijft de stand in Blender en in de
renders.

Hoe: `uurwerk.py` blijft ongewijzigd. `three_uitvoer.wijzers_los` haalt de wijzers na het verdelen uit hun
groepen op hun diepte voor de wijzerplaat (uurwijzer 0,123 m, minuutwijzer 0,140 m, het koperen hart 1 mm
daarvoor; de maten uit `uurwerk.wijzers`) en maakt er vier objecten van, met het hart van de klok als
draaipunt (x 0,000 m, z 5,90 m, gevonden uit de witte schijf). `scene.json` geeft per wijzer rol,
draaipunt, as en de stand in het model. De kijker draait om dat draaipunt, niet om de oorsprong van het
object: bij het inpakken krijgt die een verschuiving en schaal van de kwantisering. Getest: 15:04 stond goed,
en bij 15:05 → 15:06 draaide de minuutwijzer precies 6° met de klok mee. Beeld: `vergelijking/tweede_klok.jpg`.

Bouwtijd met alle tegels uit de cache: 67 minuten (tegels 172 s, alleen nog de twee eigen texturen van de
tegelvloer en het luifeldak; licht bakken 3294 s).

## Ronde 3 — 2026-12-21, Claude Opus 5.5

Aanleiding: Tim vroeg de kijker opnieuw te publiceren met alles wat vandaag op `main` kwam (de topgevels
uit F5, de torenspitsen met leien uit F7, het Stationsplein uit E1), en onder de kijker dezelfde
fotografie als op de demopagina, maar opnieuw gerenderd uit het model van vandaag.

### main samengevoegd

`origin/main` (3d4de8b) samengevoegd zonder conflicten (merge c00c3b4). `three_scene.py` bouwt het station,
de omgeving en de torens via dezelfde functies als `bouw.py`; daar hoefde niets aan te veranderen.

Wel aan de export:

- **Torenspitsen.** Sinds F7 heeft elke toren een eigen leimateriaal (`lei_spits_traptoren`,
  `lei_spits_zuidtoren`, `lei_spits_noordtoren`) dat de leien rond de as van die toren legt. Op het bakvlak
  van de tegels (ver onder het model) kwamen er dan reusachtige leien uit. De drie torens bakken nu de tegel
  van het gewone `lei_spits`; het patroon rond de as zit in Blender, niet in een herhalende tegel.
- **Tegelmaat leien.** `materialen.leispits` legt nu rijen van 0,11 m en leien van 0,20 m. De tegels van
  `lei` en `lei_spits` zijn 2,0 × 1,98 m: 18 rijen, zodat de rijen over de naad doorlopen.
- **Kijker.** Materialen met dezelfde tegel laden hem één keer (de vier spitsen haalden hem eerst elk apart).

### Fotografie onder de kijker

Twee blokken, zoals op de demopagina: *De hal van binnen* en *Vanaf het Stationsplein*, elk een breed beeld
en een strook met teller, en een lichtbak die uit het beeld groeit (vegen of pijltjes, omlaag slepen sluit).
Bijschriften en alt-teksten komen van de demopagina. De code staat in `web/beelden.js` (overgenomen van
`voorbeeld/index.html` op main).

De beelden zijn opnieuw gerenderd met `three/gereedschap/beelden.sh` (schrijft PNG naar `three/uit/beelden/`,
niet in git); `pak.mjs` maakt er JPEG van (kwaliteit 82, langste zijde 1920 px) in `site/beelden/`.
De teller onder een strook noemt op een breed scherm het bereik dat in beeld staat (`1–2 / 10`); op de
demopagina wint het laatste beeld, zodat daar bij het begin `2 / 10` staat.

Gerenderd in de nacht van 21 op 22 december, 23:48–01:22 (`--kwaliteit eind`, 1920 px, 128 monsters):

| beelden | tijd |
|---|---|
| 13 foto's (`--fotos`) | 61 min (hal 2–5 min per foto, buiten 5–7 min) |
| hal vanaf vier archiefstandpunten en de doorsnede | 16 min |
| eindrender en drie vergelijkingen met archieffoto's | 16 min |
| betrouwbaarheidskaart | 1 min |

Een uitsnede van `interieur_vergelijking_F33161` naast die op de demopagina: even scherp, zelfde ruis.
De beelden zijn als JPEG samen 10 MB en worden pas geladen als ze in beeld komen.

### Bouwtijd

78 minuten (scène en UV's 359 s, tegels 180 s, licht bakken 3614 s, lichtkaarten 140 s, rondom-beelden
49 s, export 9 s). Inpakken 2 minuten. Modellen: hal 22,5 MB (gelijk), buiten 6,9 MB (was 6,2: het plein
en de spitsen).

### Getest (lokaal, browserpaneel van de Claude-app)

Plein, topgevel, hal en van boven; geen fouten in de console; alle 23 beelden laden; de lichtbak opent,
bladert met de pijltjes en sluit met Escape; in telefoonmaat (375 × 812) de lichte stand, geen
horizontale overloop.

### Gepubliceerd

gh-pages 8a4ae4b, alleen de map `three/` (152 bestanden; geen force push). Live gecontroleerd op
https://thwhendriks.github.io/oud-nijmegen/three/: het plein van vandaag met tramhuisje, bovenleiding,
nieuwe topgevel en spitsen; alle 23 beelden laden; geen fouten in de console. De demopagina in de wortel
is niet aangeraakt en laadt nog.

## Ronde 4 — 2026-12-22, Claude Code

Sneller bouwen, met hetzelfde beeld. Alleen `bouwlib/three_uitvoer.py` en `three/instellingen.toml` zijn
veranderd; aan het gebouw en de kijker niets.

### Wat er veranderde

- **UV's inpakken.** `pack_islands` met `AABB` (elk eiland als rechthoek) in plaats van `CONCAVE`. De eerste stap
  gaat van 359 naar 24–37 s. De kaarten raken ongeveer even vol. Alleen de kaart van
  `lei_spits_traptoren` werd groter: 64 naar 256 px.
- **Licht bewaren per zone.** `three/cache/licht/` (niet in git), voor de hal en de buitenkant apart, hoogstens
  twee versies per zone. De tegelvloer en het luifeldak (`uniek`) staan nu ook in de tegelcache.
- **Samen bakken.** Alle groepen van één zone en soort gaan in één bakopdracht (`bak_licht`).

### Wanneer bakt wat opnieuw

De sleutel is een hash van de vorm, de UV's, de materialen (met hun beelden), de hemel, de lampen en de
monsters van de zone. Bij de hal tellen ook de wachtkamer en het buffet mee (die gaan niet naar de kijker, maar
kaatsen wel licht terug) en alles van buiten binnen `hal_rand_m` (2 m) voor of achter de hal.

| getest | buitenkant | hal |
|---|---|---|
| niets gewijzigd | bewaard | bewaard |
| traptoren 1 m hoger | opnieuw | bewaard |
| goot van het rechterpaviljoen hoger | opnieuw | bewaard |
| luifelrand 20 cm hoger | opnieuw | opnieuw |
| zuilen van de hal 5 cm dikker | bewaard | opnieuw |
| wachtkamer 17 cm breder | bewaard | opnieuw |

De buitenkant let niet op de hal: licht dat van binnen door de ramen naar buiten kaatst, telt niet mee in de
sleutel. Hoeveel dat scheelt is niet gemeten.

- `THREE_ALLEEN_SLEUTELS=1`: stopt na een halve minuut en meldt per zone of het licht bewaard is.
- `THREE_LICHT_OPNIEUW=1`: bakt al het licht opnieuw.
- `LICHT_VERSIE` in `three_uitvoer.py` ophogen als `bak_licht` of het meten van de zon (`zon_als_lamp`) verandert.
- Blender geeft ook na een Python-fout exitcode 0. Met `--python-exit-code 1` vóór `--python` niet.

### Bouwtijd

| stap | ronde 3 | alles opnieuw | alles bewaard |
|---|---|---|---|
| scène, verdelen en UV's | 359 s | 31 s | 24 s |
| tegels | 180 s | 274 s | 0 s |
| licht bakken | 3614 s | 4129 s (hal 2538, buiten 1590) | 0 s |
| lichtkaarten samenstellen | 140 s | 166 s | 166 s |
| rondom-beelden | 49 s | 84 s | 84 s |
| export en lichte versie | 9 s | 10 s | 10 s |
| samen | 4350 s | 4694 s | 284 s |

De kolom *alles opnieuw* is gemeten terwijl twee andere sessies op dezelfde GPU renderden; ook stappen die niet
veranderden duurden 1,2 tot 1,7 keer zo lang. Hij komt uit twee runs: de eerste stopte na het bakken op een
fout (de kleurlaag voor het licht per hoekpunt ontbrak), de tweede ging verder met het bewaarde licht.
Uit deze tijden volgt voor alleen de buitenkant opnieuw ongeveer 31 minuten, voor alleen de hal 47.

**Samen bakken** scheelt vaste kosten: met 4 monsters 18 tegen 74 s (hal per hoekpunt), 38 tegen 105 s (hal,
lichtkaarten) en 133 tegen 310 s (buiten, lichtkaarten). Met meer monsters valt dat weg in de drukte op de GPU:
814 tegen 829 s en 497 tegen 514 s. Op een stille machine is het niet gemeten.

### Is het beeld gelijk?

- **Samen tegen los**, zelfde UV's en zelfde zaad: de lichtkaarten verschillen 0,02% (afronding), op twee
  groepen na (0,26% en 0,65%).
- **Tegen ronde 3**, licht per groep gewogen naar oppervlak: hal −0,01%, buiten −0,02% gemiddeld.
- **Licht per hoekpunt** krijgt andere ruis: 6 tot 12% per vak van 1 m bij de grotere groepen. Twee keer los
  bakken met een ander zaad verschilt evenveel, dus het is ruis en geen fout.
- **In de kijker**, acht standpunten oud tegen nieuw (1024 × 551): gemiddeld verschil 0,04–0,38 van 255 buiten en
  1,2–1,9 in de hal, zelfde helderheid. Geen fouten in de console.

- **Telefoonmaat** (375 × 812, browserpaneel): alle standpunten tekenen, 29 MB aan texturen op de videokaart, de
  grootste 1024 px. Niet op een echte telefoon getest.

### Gepubliceerd

gh-pages 71d8686, alleen de map `three/` (111 bestanden; geen force push). Live gecontroleerd op
https://thwhendriks.github.io/oud-nijmegen/three/, in desktop- en telefoonmaat: de bouw van 22-12 10:14, alle 23
beelden laden, geen mislukte verzoeken en geen fouten in de console.

## Ronde 5 — 2026-12-22, Claude Code

Vraag: na een merge op `main` vanzelf een nieuwe versie bouwen en online zetten, als alle controles slagen.

### De job

`gereedschap/job.py` draait op de Mac mini, elk kwartier gestart door launchd, in een eigen kloon
(`~/Developer/oud-nijmegen-render`). Hij bouwt alleen wat op `main` staat en luistert niet naar pull requests.
Er draait dus geen code op de Mac die de eigenaar niet zelf heeft samengevoegd; dat was de reden om geen
GitHub-runner te gebruiken.

| wat veranderde er sinds de versie online | wat doet de job |
|---|---|
| documentatie, `boom/`, `voorbeeld/`, `hulp/`, andere gebouwen | niets |
| alleen `three/web/` | pagina opnieuw, model en texturen zoals ze online staan |
| al het andere in de map van het gebouw | model bouwen; wat gelijk bleef komt uit de lichtcache (ronde 4) |

- **Wachten:** tot er 20 minuten niets is samengevoegd (zo gaan meer merges in één bouw) en tot er geen andere
  Blender op de achtergrond rekent.
- **Vooraf:** kan hij ondertekenen en pushen, is er schijfruimte? Ondertekenen lukt alleen als de SSH-sleutel
  geladen is; na een herstart van de Mac kan dat anders zijn.
- **Controleren:** staan alle bestanden er die `scene.json` noemt, blijft de lichte versie onder de grenzen in
  `instellingen.toml` (`[controle]`), en laadt de kijker in een browser zonder fouten, in de lichte en de volle
  stand (`gereedschap/proefrit.mjs`)?
- **Publiceren** met `publiceer.sh`, en daarna kijken of GitHub Pages de nieuwe versie geeft.
- **Uitkomst:** een vinkje of kruisje bij de commit op `main`, met zes beelden van voor en na als opmerking bij
  die commit. Bij een fout blijft de oude versie staan en probeert de job dezelfde commit niet nog eens.

Bediening: `job.py stand`, `pauze`, `verder`, `bouw`, `aan`, `uit`; zie de kop van het bestand.

### Getest

Met een nagemaakte GitHub (een kale repository) en een nagemaakte Blender die de uitvoer van ronde 4 neerzet; de
rest was echt: inpakken, controleren, proefrit en publiceren. Wachten na een merge en op een bezette Blender, een
kapotte bouw, een fout in de kijker, een te zware lichte versie en een ontbrekende textuur doen wat ze moeten doen:
de oude versie blijft staan. Alleen de pagina kostte een minuut. Stoppen tijdens het bouwen stopt ook Blender.

### Wat de job niet doet

- De foto's onder de kijker opnieuw maken (`beelden.sh`, ruim anderhalf uur): die blijven zoals ze zijn en lopen
  dus achter op het model.
- De eerste versie van de demopagina bijwerken.
- Testen op een echte telefoon. De grenzen in `[controle]` liggen een kwart boven de versie van ronde 4; het zijn
  geen gemeten grenzen van een iPhone.

## Ronde 6, perronzijde — 2026-12-23, Claude Code

Vraag: past de nieuwe perronzijde (#27 tot en met #36) in de kijker?

Zonder aanpassing niet. `three_scene.py` bouwde de volle perronzijde, met klinknagels, losse stenen en beeldhouwwerk.

| Lichte versie | `main` | met de perronzijde, vóór | met de perronzijde, na |
|---|---|---|---|
| driehoeken van de perronzijde (vol) | 0,03 miljoen | 4,03 miljoen | 0,22 miljoen |
| driehoeken, lichte versie | 0,59 miljoen | niet gemeten | 0,59 miljoen |
| lichtkaarten, texels | 7,8 miljoen | 17,3 miljoen * | 7,9 miljoen |

\* Al met de lichte bouw, nog zonder de maatregelen voor de lichtkaarten.

De getallen komen uit de scène vóór het bakken, voor `main` en voor deze branch op dezelfde manier berekend. Dat was voor het samenvoegen met
de haltepalen en de M.B.S. van deel E.

Daarna de samengevoegde stand van 23 december, zonder de nieuwe hal (#187), volledig uitgevoerd met weinig lichtmonsters en ingepakt:

| Lichte versie | grens | online (22-12) | vóór | na |
|---|---|---|---|---|
| texels | 52 miljoen | 41,9 | 70,1 | **39,3** |
| driehoeken | 0,65 miljoen | 0,50 | 0,66 (berekend) | **0,62** |
| download | 26 MB | 21,1 | 26,1 | **27,9** |

**De download zit nog boven de grens, dus de job weigert deze versie.** Dat zit vooral in `buiten_licht.glb`: 9,7 MB tegen 4,5 online, bij 0,30 miljoen
driehoeken. De tegels wegen nog 4,9 MB. In de lichte versie zijn smalle natuurstenen banden en de eindmuur van de hal ook zichtbaar rommelig ingeklapt.
Beide punten zijn voor de volgende ronde van de kijker. De kolom "vóór" is gemeten zonder deel E4 op `main`, de driehoeken zijn met E4 berekend.

- **Tegels.** `lichte_tegelmaten` meet per tegel de kleinste maat zonder zichtbaar verlies. Een effen kleur houdt op 64 px alles over, baksteen niet.
  103 van de 158 tegelbeelden zijn kleiner; samen 55,2 naar 20,1 miljoen texels.
- **Driehoeken.** `inklap_licht` houdt snijwerk en smeedwerk samen onder `doel_driehoeken_m`. Hier was de factor 0,91.
- **Onder de perronkappen** went het oog (`[[oog]]`). Anders was het daar bijna zwart.
- **Lichte perronzijde.** `lichte_perronzijde` in `three_scene.py` gebruikt de bouw van het webmodel (`Bouwer.web`): dezelfde maten, minder detail.
- **Lichtkaarten.** De perronzijde is ruim 280 m lang en vroeg per materiaal een kaart van 2048. Vlakken smaller dan 0,30 m krijgen hun licht
  nu per hoekpunt. De rest krijgt 2 px per meter binnen de gedeelde kaart. Zo houden de pleingevels hun scherpte. Bij lange stroken stopt het vergroten
  als de gevraagde dichtheid gehaald is.
- **Ballast en overpad** werden op een staand vlak gebakken. Hun patroon ligt plat, dus kwamen er strepen uit in plaats van stenen.
- **Schuine gevels.** `detail_uv` volgt buiten nu `materialen._gevelcoord`: op een schuin vlak loopt de steen langs het vlak zelf.

## Ronde 6, lichtlagen en detailniveaus — 2026-12-22 en 23, Claude Code

Vraag van Tim: zo echt mogelijk in de browser, met weer waar je tussen kunt wisselen, en met de technieken van
moderne games (Nanite, Lumen). Daarna: alle open pull requests samen in één proefversie, naast de bestaande.

### Wat er nieuw is

| onderdeel | hoe het werkt | wat het niet is |
|---|---|---|
| Weer (schuif zonnig-bewolkt) | hemellicht en weerkaatst zonlicht zijn apart gebakken; de kijker mengt ze volgens de daglichtformules van de IES | geen licht dat live wordt uitgerekend, zoals Lumen; de zon staat stil |
| Detailniveaus | grote gazen in blokjes van 128 driehoeken, dichtbij fijn en veraf grof (`niveaus.mjs`, `niveaus.js`) | geen Nanite zelf: de keuze valt op de processor, per blokje |
| Volle stand | vloer van de hal op 4096 px, zonlaag op volle maat, lucht als UASTC | telefoons houden hun eigen, lichtere maten |

### Problemen die de samenvoeging liet zien

- **Lege lichtkaarten.** De gootlijst van het middenperron is 336 m lang en de perronkappen hebben 17.000 strookjes
  ijzer; daardoor bleef er voor de rest geen plek op de kaart. Lange stroken worden nu per 40 m gelegd en smal
  ijzer krijgt het licht per hoekpunt.
- **Gaten in gewelf en deuren.** De browser tekent alleen de voorkant van een vlak. `bouwlib/three_kanten.py` kijkt
  vanuit 135 punten in de hal welke vlakken met hun rug naar je toe staan en draait of verdubbelt ze. Stralen door
  het gewelf: van 760 naar 0; door de deuren naast het portaal: van 6.266 naar 13 (van 420.000).
- **Donker onder de kap.** De golfplaten kap van 1894 laat veel minder licht door dan de oude vereenvoudigde kap.
  De kijker went er nu aan, zoals in de hal (`[belichting]` in `instellingen.toml`). De waarden zijn op het oog
  gekozen, niet gemeten.
- **Haperen bij het lopen.** De botsproef ging langs alle 229.000 driehoeken: 21 ms per stap in de hal. Met een
  raster van de muren minder dan 1 ms, met dezelfde uitkomst op 360 stralen.
- **Telefoon.** 66,7 miljoen texels, boven de grens van 52. Kleiner reliëf voor papier en kleine materialen: 44,7.
- **Hekken op de telefoon.** Van de wachtrijhekken bleven in de lichte versie alleen de voetjes over: het
  vereenvoudigen haalt eerst de dunste delen weg. Losse stukjes tot 40 driehoeken blijven nu heel.
- **Lucht door een kier.** Tussen gewelf en muur zag je op enkele plekken de hemel. Het leien dak heeft in de kijker
  nu een donkere binnenkant.

### De proefversie van 23 december

Online op `/proef/`, naast de bestaande kijker op `/three/`. Erin: pull requests 126 tot en met 139 en 142 tot en
met 153. Later binnengekomen en er dus niet in: 154 en hoger.

| | computer | telefoon |
|---|---|---|
| driehoeken in beeld, zwaarste standpunt | 887.000 | 379.000 |
| tijd per beeld op de Mac mini M1 | 10 tot 15 ms | 5 tot 8 ms |
| textuur | niet begrensd | 51,4 miljoen texels (grens 52) |

De bak duurde 3 uur en 11 minuten, waarvan 2 uur en 50 minuten voor het licht. De telefoonversie is getest in een
browser op telefoonmaat, niet op een echte telefoon.

### Nog open

- **Zwart grindpad bij bewolkt weer.** Het pad in het plantsoen lag met zijn rug naar boven, dus zonder hemellicht.
  In de bron hersteld (`plantsoenen.py`); zichtbaar na de volgende bak.
- **Rand van de wereld.** Vanaf "Van boven" steken in de hoek heesters en een hek over de rand van het plein uit.
  In de bron hersteld (zie "Het hele plein"); zichtbaar na de volgende bak.
- **De hal is donker**, vooral het hout van het plaatskaartenbureau. De helderheid is op het oog gekozen.

## 23 december 2026: echte bomen, struiken en gras

Tot nu toe stonden er in de kijker vereenvoudigde bomen; de modellen met losse bladeren en de grassprieten zaten
alleen in de renderscène van Blender. Ze zijn te groot om als gewone driehoeken te versturen. Daarom gaan ze apart mee.

- **Uitvoer.** `bouw.py -- --three-planten` (`bouwlib/three_planten.py`, ruim twee minuten) leest dezelfde planten als
  de renderscène. Een blad of spriet wordt 16 bytes: plaats, stand, maat, tint en hoeveel hemel en grond het ziet.
  `gereedschap/planten.mjs` pakt dat in tot 12,5 MB. Deze uitvoer staat los van het bakken: kopieer `planten.json`,
  `planten.raw` en `tex/planten_*` naar de uit-map van de bak vóór het inpakken.
- **Tekenen.** De videokaart maakt elk blad pas bij het tekenen (`web/planten.js`). Verder weg komen er minder en
  grotere bladeren, zodat de kroon even dicht blijft. Er is een grens aan het aantal driehoeken per beeld. Grassprieten
  staan tot 26 m om je heen (telefoon 9 m), daarachter neemt de grastextuur het over.
- **Het hele plein.** De grond van de kijker hield op bij Y -70,7. Het hele middenplantsoen (ongeveer 1.700 m² gazon)
  had dus geen grond, en bomen en heesters zweefden daar. De grond loopt nu door tot de rand van het model
  (`[plein]` in `instellingen.toml`). Achter de oude grens krijgt de lichtkaart een derde van de pixels per meter.
  Daarmee is ook "Rand van de wereld" hierboven bij Nog open opgelost.
- **Makers.** De plantmodellen zijn van vinish.dev, CC BY 4.0. De pagina noemt ze, met wat eraan veranderd is.

### Naast Blender gelegd

Zes standpunten, zelfde camera en zelfde licht in Blender en in de browser, 18 vakken gemeten. Het verschil per
kleurkanaal ging van gemiddeld 20,4 naar 4,7 op een schaal van 255; het grootste van 45 naar 11.

- **Kleurkromme.** De renders gebruiken AgX met "Medium High Contrast"; three.js kent alleen AgX zonder die look en
  tekent ook de basis lichter. De kijker gebruikt nu de kromme van Blender zelf, gemeten op een grijstrap. Dat geldt
  voor het hele beeld, niet alleen voor de planten. Binnen werd het er donkerder van; de hal kreeg er 0,7 en de
  perronkap 0,6 stop bij (op het oog).
- **Bladtextuur ondersteboven.** De iep had het blad van de taxus en andersom, en coniferen waren blokkerig.
- **Bladeren in hun eigen schaduw.** De plek voor de schaduwtoets schoof langs de normaal, bij een blad dat van de
  zon af staat dus de verkeerde kant op. Hij schuift nu naar de zon toe.
- **Te veel hemelglans** maakte blad en gras blauwgrijs. De glans volgt nu het materiaal in Blender.

Snelheid op de Mac mini M1 zonder ander werk op de videokaart: 9 tot 15 ms per beeld in de volle stand. De telefoonstand
is alleen op telefoonmaat in een browser bekeken, niet op een echte telefoon.

## 24 december 2026: stenen, keien en tegels steen voor steen

De textuur van de baksteen herhaalde zich om de 1,76 m, die van trottoir en keien om de 1,5 tot 1,8 m. Op een lange
gevel of over het plein zag je dezelfde donkere en lichte stenen in een vast ritme terugkomen. In Blender niet: daar
is elke steen anders. De kijker legt het metselwerk en de bestrating nu zelf, steen voor steen.

- **Hoe.** De videokaart rekent per plek uit in welke steen hij zit en kiest daar een willekeurige steen uit dezelfde
  textuur voor, met zijn eigen kleur, reliëf en ruwheid (`LEG_STENEN` in `web/kijker.js`). Er komt geen textuur bij.
- **Rechte tegel.** Daarvoor moeten de stenen in de textuur precies in het raster liggen. `three_uitvoer.losse_stenen`
  bakt ze zonder golvende rijen, scheve zijden en ongelijke lengtes. Die voegt de kijker toe, met dezelfde waarden uit
  `gebouw.toml` en ruis met dezelfde spreiding als die van Blender (0,11). De gemiddelde kleur per soort bleef gelijk
  (grootste verschil 0,1%).
- **Waar.** Baksteen, keien, trottoir en de zeven soorten van het hoofdperron, ook het keperverband
  (`[tegel.losse_stenen]` in `instellingen.toml`). Niet de banden (één rij van lange stukken) en de vloer van de hal
  (al als één geheel gebakken).
- **Ver weg** is een steen kleiner dan een pixel en zou los kiezen gaan flikkeren. Daar verschuift de textuur per plek
  van een paar meter een heel aantal stenen, met een zachte overgang.
- **Rij langs de tramrails.** De textuur lag een deel van een rij verschoven (glTF telt v vanaf de andere kant), dus de
  kantrij langs de rail was doormidden gesneden. Die rij bestaat nu uit hele stenen.

Gemeten op zes standpunten, met en zonder, om en om op de Mac mini M1 (er draaiden twee andere bouwen): hoogstens 1,7 ms
per beeld extra. Flikkeren bij langzaam bewegen: hoogstens 4% meer. Niet gemeten op een echte telefoon. `?stenen=uit` in
het adres zet het uit.

Getest met los gebakken texturen in de site van 23 december. De eerste volle bak moet het nog bevestigen.

## 24 december 2026: het nagekeken model van main, en een eigen bak voor de telefoon

De kijker bouwt nu op `main` (20e0d5c: de vier leveringen van de review-agent en de lampen van de perronhal) in plaats van op de open pull
requests. Verschil met `main` buiten de kijker: de kijkrichting van het grindpad, en twee regels in `materialen.py`
die de losse stenen nodig hebben.

### Perronzijde: voluit op de computer, licht op de telefoon

De volle perronzijde telt ruim vier miljoen driehoeken. Thread C had haar daarom in de kijker door het webmodel
vervangen (0,2 miljoen). Nu kiest `[perronzijde] voluit` in `instellingen.toml` per bestand van `bouwlib`:

| voluit | licht, zoals in het webmodel |
|---|---|
| gevel met fries, ramen en sierankers, kappen, kolommen, lampen, perron, sporen | consoles (1,28 miljoen voor elf stuks), hekken, tunnel, middenperron, keermuren |

Samen 3,3 miljoen driehoeken op de computer; de detailniveaus kiezen per beeld wat er getekend wordt.

Voor de telefoon is alles tot 0,65 miljoen ingeklapt. Uit de volle versie werd dat te weinig per onderdeel: kolommen
bogen, ramen raakten hun roeden kwijt en bij de tunneltrap stond een zwarte vlag. Een vaste foutmaat in
plaats van een percentage hielp niet: bij 30 mm afwijking blijft er al meer dan een miljoen over. Daarom krijgt de
telefoon een eigen bak (`THREE_TELEFOON=1`, naar `three/uit_telefoon`) met de lichte perronzijde. Die neemt het licht
van de hal over en heeft buiten een kwart van de monsters nodig, want zijn lichtkaarten gaan daarna naar de halve maat.

De verdeling binnen die grens is op beeld gekozen, uit zeven varianten van 0,62 miljoen driehoeken naast het volle model. Bij één
deel voor alles verdween het ruitwerk van de lichtband. Kreeg alleen het gietijzer meer, dan verdwenen de stijlen van de
ramen. Nu houden gietijzer (0,28), baksteen en natuursteen (0,42) en de houten leuningen (0,9) hun vorm; het
snijwerk in de hal levert in (0,2). De lichtband staat ook op de telefoon voluit, want in het webmodel heeft hij geen glas. Wat
de telefoon wel mist: de krullen in de hekken op het perron, en de scherpe kanten van de kolommen.

Het gebouw wordt in één keer gebouwd, met per bestand de keuze voluit of licht (`three_scene._bouwer`). Eerst ging de perronzijde er
achteraf uit en kwam de lichte ervoor in de plaats. Dat brak op de stappen die na de bouw nog lopen: die wijzen naar
nummers van vlakken en naar objecten die er dan niet meer zijn.

### De hal: gaanderijen, affiches en schilderingen

De kijker miste drie delen van de hal die wel op `main` staan: de gaanderijen boven de zuilen (`interieur_gaanderij`),
de aanplakborden met affiches en dienstregelingen (`interieur_borden`) en de schilderingen met het wapen
(`interieur_schilderingen`). `three_scene.py` bouwt ze nu mee.

Elk papier, opschrift en schilderij had een eigen beeld. Los gebakken worden dat 45 texturen met elk een eigen tekenopdracht. `three_beelden.bundel`
legt ze daarom op ware grootte naast elkaar op twee vellen: 36 stukken papier en opschriften op een vel
van 4096 px (725 px per meter) en negen schilderingen op een vel van 2048 px (244 px per meter). Die indeling dient ook
voor de lichtkaart. Een beeld dat op twee plekken hangt krijgt twee vakken, want het licht verschilt per plek.
De telefoon krijgt het papier op 2048 px, zodat de grote letters leesbaar blijven.

### Bewaard licht per onderdeel vergeleken

De telefoon neemt het licht van de hal over van de computer. Dat kan alleen als de vorm gelijk is, en de deuren
hebben op de telefoon buiten minder detail, dus ook een andere achterkant in de hal. Bij het bewaarde licht staat nu
per onderdeel een hash van de vorm. Wat afwijkt, wordt opnieuw gebakken; de rest komt uit de cache.

### Twee keer bouwen gaf niet hetzelfde model

Het bewaarde licht werd na een nieuwe bouw nooit herkend. Twee keer hetzelfde bouwen en punt voor punt vergelijken wees op één
plek: `beelden/klei.py` laste de beelden van de topgevel en het wapenbord in een willekeurige volgorde aan elkaar.
De vorm was gelijk, maar de volgorde van de punten niet. Bij licht per hoekpunt had dat de verkeerde punten kunnen
kleuren. De volgorde ligt nu vast.

`THREE_ZONE=binnen` bakt alleen de hal, met alles buiten er wel omheen. `gereedschap/voeg_zone.py` voegt het resultaat
samen met een eerdere volledige bak. Zo hoeft een wijziging in de hal het buitenlicht niet opnieuw te kosten.

### Proefrit met de buitenkant (24 december)

De buitenkant van de nieuwe bak is alvast ingepakt en bekeken, op computer- en telefoonmaat. Vier dingen verbeterd:

- **Textuurgeheugen van de telefoon:** 55 miljoen texels, boven de grens van 52. De gemeten tegelmaat zette de lijst
  opzij met materialen die op de telefoon klein mogen (`KLEUR_KLEIN`, `RELIEF_VOL` in `pak.mjs`). Nu geldt de kleinste
  van de twee: 43,7 miljoen, met ruimte voor de affiches en schilderingen van de hal.
- **Strepen op de stoep:** op de telefoon is een texel van de zonneschaduw 7 cm, en het vlakke plein wierp
  schaduw op zichzelf. De speling (`normalBias`) groeit nu mee met de texel. Op de computer verandert er niets.
- **Gras aan de rand:** 113 graspollen vonden geen grond om hun licht vandaan te halen, doordat de afstand tot smalle
  driehoeken te groot uitviel. `planten.js` rekent nu de echte afstand tot de rand uit.
- **Onder de perronkap:** 0,6 stop lichter. De gevel heeft nu zijn echte deuren, consoles en donkere steenbanden en was bijna zwart.
- **De hal:** 0,3 stop lichter, omdat de donkere gaanderijen en schilderingen het gemiddelde licht met een kwart lieten zakken.
- **Het perron op de telefoon:** krijgt weer zijn klinkers. In de lichte perronzijde was de vloer één egaal vlak. `perron` staat nu bij `voluit` van `[telefoon.perronzijde]`; dat scheelt 330 driehoeken. Om onder de 52 miljoen texels te blijven, gaan het reliëf van het keperverband en de kleur van de keien op de telefoon naar 256 beeldpunten.
- **Onder de perronkap:** `kap_stops` van 4,7 naar 5,5, zodat de gevel en de deuren goed te zien zijn. De kap zelf blijft donker: de gevel eronder is nu van donkere baksteen en kaatst minder licht omhoog.
- **Altijd de nieuwste versie:** Tim zag op `/proef/` nog het oude model onder de nieuwe tekst. De modelbestanden heetten hetzelfde, en een browser mag ze van GitHub Pages tien minuten bewaren. Nu krijgt elk bestand het versienummer van `pak.mjs` mee (`?v=`), haalt een bewaarde pagina zichzelf één keer opnieuw op als er een nieuwere online staat (`versie.txt`), en staat onder het beeld wanneer het geladen model is gebouwd.
- **Beelden op de pagina:** waren renders van 20 tot 22 december. Vervangen door beelden uit de kijker zelf, uit hetzelfde model.
- **Nieuw standpunt:** "Naar de tunnel", op het hoofdperron boven aan de helling.

### Klaargezet voor de volgende bak (24 december)

- **Alles in één opdracht:** `three/gereedschap/alles.sh <commit>` bakt computer, telefoon en planten, pakt in en controleert.
  De uitvoer komt in `three/cache/bak/<commit>/`; de vorige versie blijft staan. Het script publiceert niets.
- **Verder na een onderbreking:** het licht werd pas bewaard als een hele zone klaar was, na ruim twee uur. Nu komt elke bakgang
  meteen op schijf (`bouwlib/three_tussen.py`). Dezelfde opdracht nog eens geven is genoeg. Getest met een nagespeelde bak die na elke
  gang wordt afgebroken: het resultaat is gelijk aan een bak in één keer. In Blender zelf is het nog niet gedraaid.
- **Perrondeuren op de telefoon:** er bleven losse scherven over, doordat de deuren tot een vijfde inklapten. Ze blijven nu heel
  (`heel_tot_driehoeken`). Dat kost 15.000 driehoeken; de rest klapt ongeveer 4% verder in, zodat het totaal op 0,62 miljoen blijft (berekend, niet gebakken).
- **Nog open: kieren tussen steenbanden en metselwerk op de telefoon.** Zelfde oorzaak. Ook die banden heel laten kost een zesde van
  het ijzerwerk van de kap, en past maar net. Eerst na de bak bekijken.

### De bak van `be50f8a2` (24 december, Claude Opus 5.6)

Gebouwd met `alles.sh`, van 15:16 tot 19:25, alle stappen zonder fouten: computer 200 minuten, telefoon 33, planten 3, inpakken 7 en
controles 6. Nog niet gepubliceerd. De bouw is niet onderbroken, dus het verdergaan na een onderbreking is nog steeds niet in Blender zelf getest.

De telefoon blijft net binnen de grenzen: 51,9 van de 52 miljoen texels en 0,61 van de 0,65 miljoen driehoeken. De download is 35 MB
zonder de planten, en met de planten 48 MB.
Een nieuw materiaal of een nieuwe textuur past er dus niet meer bij zonder dat er iets anders kleiner wordt.

Bekeken op computer- en telefoonmaat, naast de versie op `/proef/` (uit `20e0d5c`). Goed zijn de open deuren aan het plein, de nissen in de
hal, de vloeren op 0,64 m, het dichte tramhuisje, de kapsalon, de zonneschermen, de borden aan het perron (op de computer, op de letters
na) en de perrondeuren op de telefoon.

**Fouten in deze bak** (op 25 december hersteld, op de zwarte streep na; zie "Het herstel" hieronder)

| Fout | Waar | Oorzaak | Herstel |
|---|---|---|---|
| Letters weg op de perronborden en op GEEN TOEGANG | telefoon | `buiten_roet_vc` klapt in tot een vijfde, en een letter bestaat uit losse vlakjes van een paar centimeter | getest: heel laten, en `roet` overslaan bij de eerste vereenvoudiging in `niveaus.mjs` (3 mm op de telefoon) |
| Letters missen stukken ("GLEN IOEGANG") | computer | de eerste vereenvoudiging in `niveaus.mjs` (`fijnste_fout_mm = 0.4`); in `uit/buiten.glb` zijn ze heel. Een kleinere afwijking helpt niet: bij 0,1 en 3 mm verdwijnen er net zo veel driehoeken, ongeveer 3.000 | getest: `roet` overslaan |
| Kieren langs de rondbogen in de hal | telefoon | `binnen_kalk_vc` kwam boven de 2.000 vlakken en klapt daardoor voor het eerst in | getest: heel laten |
| Zwevende driehoeken van 2 tot 3 m bij de kolommen | telefoon | ingeklapte regenpijpen in `buiten_zink_vc`; op het eilandperron zaten er in de vorige versie al een paar | getest: heel laten |
| Zuilen, gewelf en hout in de hal glimmen als metaal | beide | `spiegel_binnen.hdr` ziet de zon in de open deur: gemiddeld 0,047 tegen 0,009 in de vorige versie, met pieken tot 112 | getest: pieken aftoppen op 1 |
| Zwarte streep van 4 cm op de vloer in zes deuropeningen naar het plein | beide | het tegelstrookje in `interieur_inrichting.py` is door de nieuwe deuren smaller dan 5 cm. Het krijgt licht per hoekpunt, en die hoeken liggen in de dagkanten | niet getest: een lagere grens voor `tegel` in `lm_min_breedte_per_materiaal_m`. Dat vraagt een nieuwe bak van de hal (ongeveer 1 uur en 50 minuten), dus mee met de volgende bak |
| Vlak voor de zijdeuren wordt alles buiten bijna wit | beide | `binnenheid` in `kijker.js` begint 7,5 m voor die gevel en is er 3 m voor al helemaal binnen. Dat was al zo, maar valt op nu de deuren open staan | niet getest, kan zonder bak |
| De beelden onder de kijker tonen de vorige versie | pagina | `alles.sh` neemt ze over uit `three/uit/beelden` | opnieuw maken voor het publiceren |

"Getest" is hier: in een kopie buiten het project, met `roet`, `zink` en `kalk` uit de volle telefoonbak teruggezet. Dat komt op 0,637
miljoen driehoeken, binnen de grenzen, en de proefrit geeft geen fouten. Voor het echte herstel moet `doel_driehoeken_m` mee naar
ongeveer 0,64, anders klapt de rest verder in. Het licht hoeft er niet opnieuw voor gebakken te worden: de sleutel van het bewaarde
licht hangt niet af van `[licht_versie]`.

Blender meldt bij de export van 17 groepen "Mesh ... is not valid". Volgens de sessie die de kijker maakte gaf de vorige bak die melding ook, 16 keer:
de export controleert elk gaas en meldt het als hij iets heeft hersteld. Een zichtbaar gevolg is niet gevonden.

### Het herstel (25 december, Claude Opus 5.6)

Tim koos ervoor om de fouten hierboven eerst te herstellen. De nieuwe bouw is `992e972f`, op de branch `claude/g0228-kijker-herstel`.
Aan het gebouw is niets veranderd. Het model voor de computer, het licht en de planten komen uit de bak van `be50f8a2`. Alleen de
telefoonversie is opnieuw gemaakt, met het bewaarde licht (21 minuten), en daarna is alles opnieuw ingepakt.

| Fout | Waar | Oorzaak | Wat er veranderde |
|---|---|---|---|
| Letters weg op de borden, kieren langs de rondbogen, zwevende stukken regenpijp | telefoon | `roet`, `kalk` en `zink` klapten te ver in | die drie blijven heel (`heel_tot_driehoeken`); het fijnste niveau mag 1 mm afwijken in plaats van 3. Langs de bovenkant van de bogen blijft een haarlijn van 1 à 2 cm over, zie "Voor de volgende bak" |
| Letters missen stukken | computer | de eerste vereenvoudiging keek naar alle stukken tegelijk. Kleine losse stukjes verdwenen, en platte driehoeken verborgen de rand | `fijnsteNiveau` in `niveaus.mjs`: platte driehoeken eruit, dan elk los stuk apart |
| Tekst weg op de twee rechterdeuren aan het plein en op de achterkant van perronborden (nieuw gevonden) | beide | de letters liggen 2 mm voor hun bord (`WEBLAK`), en de plaatsen worden afgerond op stappen van 5,6 mm | `letters` in `pak.mjs` zet ze 8 mm naar voren |
| Zuilen, gewelf en hout in de hal glimmen als metaal | beide | het spiegelbeeld van de hal ziet de zon in de open deur | `kijker.js` topt de pieken af op 1 |
| Zwarte banden onder de waterlijsten in de hal (nieuw gevonden) | beide | het licht van smalle vlakken wordt op de hoekpunten gebakken. De lijsten zijn 3 tot 6 m lang en hebben alleen hoekpunten in de pijlers, waar het donker is | `zwarteHoeken` in `pak.mjs`: een hoekpunt zonder enig licht krijgt dat van hetzelfde materiaal in de buurt |
| Buiten bijna wit voor de zijdeuren | beide | de overgang van buiten naar binnen begon 7,5 m voor die gevel | `binnenheid` in `kijker.js` begint daar nu 1,5 m voor de drempel, en houdt rekening met de kant die je op kijkt. De hoofdingang is gelijk gebleven |
| Beelden onder de kijker van de vorige versie | pagina | overgenomen uit `three/uit/beelden` | twaalf nieuwe beelden, zie hieronder |

**Stukken die uit een plat vlak vielen**, geteld op de modellen van `be50f8a2` met de oude en de nieuwe vereenvoudiging:

| Model | Oud | Nieuw |
|---|---|---|
| computer, buiten (0,4 mm) | 6.884 | 0 |
| computer, hal (0,4 mm) | 43 | 0 |
| telefoon, buiten | 879 (3 mm) | 4 (1 mm) |
| telefoon, hal | 115 (3 mm) | 1 (1 mm) |

**Uitkomst.** Alle stappen van `alles.sh` zijn zonder fouten. De telefoon blijft binnen de grenzen: 0,64 van de 0,65 miljoen
driehoeken en 51,9 van de 52 miljoen texels. Een telefoon haalt 49 MB op, net als bij de vorige twee versies; `job.py` meldde steeds 13 MB
te weinig, omdat hij de planten niet meetelde. De snelheid is op beide maten gelijk aan die van de vorige bouw.
Naast de bouw van `be50f8a2` gelegd op 62 standpunten op computermaat (7 bewolkt) en 23 op telefoonmaat: de fouten uit de tabel zijn weg.
Buiten en op het perron is er, op de plek voor de zijdeuren na, vrijwel niets veranderd: gemiddeld hoogstens 2,4 van de 255 per beeld.
Op een echte telefoon is hij nog niet getest.

**De beelden onder de kijker** zijn op 1920 bij 1080 gemaakt met `three/cache/proeven/plant.mjs` en staan als PNG in `uit/beelden` van de bak.
Hal, loketten, voorwand, plein, topgevel, van boven, perron en tunnel zijn de vaste standpunten met die naam. De andere vier
(van, naar, in meters, en de beeldhoek): noordwand 7,5/3,2/-7,5 naar 12,39/4,24/-7,5 (67,4 graden), zuidwand -7,5/2,4/-7,5 naar
-12,49/2,75/-7,5 (67,4), gaanderij 0/3/-5 naar 0/5,35/-9,41 (61,9) en plantsoen -20/1,75/130 naar -8/6/0.

**Voor de volgende bak**

- **Licht op lange vlakken.** Onder de perronkap is het vooral zo donker doordat de planken van `buiten_kapdak_vc` van eindmuur tot eindmuur
  lopen, 112,56 m, met alleen hoekpunten aan de uiteinden. 814 m² heeft precies nul licht; met bijna nul erbij is het 1.472 m². Ook
  gietijzer (439 m²) en baksteen (224 m²) hebben zulke vlakken. Lange vlakken met licht per hoekpunt moeten dus voor het bakken
  in stukken, en een hoekpunt dat in een ander onderdeel steekt moet zijn licht van de buren krijgen. Dan kan `zwarteHoeken` weg.
- **De zwarte streep van 4 cm in zes deuropeningen** heeft dezelfde oorzaak en is nog niet hersteld: `binnen_tegel_vc` bestaat alleen uit
  die strookjes, dus er is geen verlicht hoekpunt van hetzelfde materiaal.
- **Fijnere plaatsen.** De export uit Blender rondt de plaatsen af op 16 bits. In `buiten_roet_vc`, 370 m lang, zijn dat stappen van 5,6 mm.
  Kleine letters vervormen daardoor: aan één kant van het bord AFGIFTE BAGAGE kruisen de poten van de A in BAGAGE. Dat zit al in
  `uit/buiten.glb`, dus bij het inpakken is het niet te herstellen. Oplossing: 20 bits bij de export, en `roet` ook in `pak.mjs`
  niet op 16 bits afronden. Dan kan `letters` in `pak.mjs` waarschijnlijk weg.
- **Smalle steenranden op de telefoon.** `binnen_steen_vc` wordt voor de telefoon nog wel ingeklapt, van 134.000 naar 26.000 driehoeken. Daardoor
  wijken de randjes langs de rondbogen tot 24 mm af en zie je een haarlijn langs de bovenkant. Zulke stukken (tot 60 driehoeken) heel laten
  kost ongeveer 20.000 driehoeken. Ook de wijzers van de klok op het tramhuisje zijn op de telefoon weg; dat was in `be50f8a2` ook zo.
- **De telefoon zit dicht tegen de grens** van 0,65 miljoen driehoeken: er is ruimte voor nog 12.000. De steenranden en het talud (#212)
  passen er alleen bij als er iets anders lichter wordt.

### Aandachtspunten voor de volgende proefversie

Doorgegeven door de review-agent en thread C op 24-12-2026, nog niet gebouwd of getest:

- **Talud bij het machinegebouw (#212), zodra het op `main` staat:** `[plein] grens_m` rechts van X 110 naar ca. 126. Op die rand de wand `talud.webwand(B, grens)` aanroepen, anders kijk je in de open kuil.
- **Hek op de rand van het talud:** nakijken of het als muur meetelt. In de opening bij de gebogen muur, tussen (94,9; -1,1) en (96,4; -3,4), een onzichtbare grens, zodat je niet naar een leeg erf loopt.
- **Gewicht op de telefoon:** hek en struiken van het talud in de lichte uitvoering (hek 1.672 in plaats van 7.748 driehoeken, 51 in plaats van 247 struiken).
- **Planten buiten de rand:** `three_planten.py` neemt alles uit de renderscène mee. Wat buiten `grens_m` ligt weglaten; van het talud zijn dat 90 van de 247 struiken. Is de rest te veel voor de telefoon, dan past C het aantal aan in `gebouw.toml`.
- **Pleindeuren (#211):** de vormen "daglicht" horen niet in de kijker en worden nu al overgeslagen. Nakijken welke deuren open en dicht staan. Nagekeken na de bak van 24 december: de twee deuren links van de hoofdingang staan open, met borden.
- **Licht:** onder de perronkap en in de tunnel is het te donker. Een deel van de oorzaak is gevonden, zie "Voor de volgende bak" hierboven.
- **Wapennis:** op `main` (e1694926) stopte `three_scene.bouw` op `schildering_wapen`: de achterwand was sinds 69cd324d (#117) 2 cm breder dan het beeld. Hersteld in het model in pull request 217; de grens van 1% in `three_beelden.bundel` blijft staan.
- **Perrondeuren op de telefoon:** opgelost in de instellingen (zie hierboven), nakijken na de bak. Nagekeken: ze zijn heel.
- **Lege kamers:** `[weglaten] binnen` laat de wachtkamer 3e klasse en het buffet weg omdat je ze van buiten niet zou zien. Dat klopt niet: ze liggen achter de ramen van het zuidelijke hoekgebouw. Hangt af van de oplossing die Tim kiest.

## 25 december 2026: proef met het volledige model, in delen geladen (#230, Claude Opus 5.6)

Tim vroeg om een versie die het volledige model toont, ook op de telefoon, met technieken van [bikenyc.netlify.app](https://bikenyc.netlify.app/):
een hele stad die vloeiend in de browser draait. Dat werd een tweede kijker naast de bestaande, in `web/volledig/`. Aan `kijker.js` is niets
veranderd. Aan het gebouw, het licht en de texturen ook niet: de proef gebruikt de herstelde bouw `992e972f`. Hij staat niet op de openbare demo.

### Hoe het werkt

**Het model in blokjes** (`gereedschap/delen.mjs`). De bestaande niveaus (`niveaus.mjs`) worden verdeeld in blokjes van hoogstens 128 driehoeken,
en die gaan in pagina's van 128 kB. Wat bij dezelfde vereenvoudiging hoort zit altijd in één pagina. Is een pagina er nog niet, dan blijft
het grovere niveau staan en zie je geen gat.

| | |
|---|---|
| Driehoeken, fijnste niveau | 3.355.545 |
| Blokjes over alle niveaus | 61.411 |
| Pagina's | 2.012, waarvan 62 altijd aanwezig (3,8 MB) |
| Vorm | 227 MB op de videokaart, 124 MB op te halen |
| Texturen | 438: 7 MB voor het eerste beeld, 59 MB voor alles |
| Beplanting | 35 MB, komt als het gebouw er staat |

Een hoekpunt kost 12 tot 20 bytes, in de gewone kijker 28 tot 36. De plaatsen zijn op hoogstens 2 mm afgerond (gewone kijker: tot 5,6 mm).
Onderdelen langer dan 60 m gaan daarvoor in stukken, op een manier die geen kieren geeft. `letters` en `zwarteHoeken` uit `pak.mjs` worden
ook hier toegepast.

**Een beeld** (`motor.js`, `shaders.js`; geen three.js):

1. De processor kiest de blokjes: wat in beeld is, en zo fijn dat de afwijking onder ongeveer 1 beeldpunt blijft. Hoe dichtbij iets is, volgt
   uit een doos om elke groep blokjes. De videokaart maakt van de keuze zelf de lijst met hoekpunten.
2. Drie schaduwkaarten blijven staan. Alleen als je ver genoeg loopt wordt er een vernieuwd, hoogstens één per beeld.
3. Het beeld wordt kleiner getekend dan het scherm (50 tot 100 procent per as), elke keer een fractie verschoven.
4. De laatste beelden worden samengevoegd tot één scherp beeld op ware grootte. Sta je stil, dan stapelt hij door tot het beeld af is. Daarna
   tekent hij niet meer: dat spaart de batterij.
5. Een regelaar maakt het beeld kleiner zodra beelden te laat komen, en weer groter als er ruimte is.

**Geheugen.** De telefoon heeft plek voor 1.000 pagina's (131 MB) en 110 MB aan texturen, geen enkele groter dan 2048. Is het vol, dan gaat
eerst weg wat het minst telt voor de ruimte die het inneemt. Lichtkaarten tellen vier keer zo zwaar als materialen: op een kleine maat loopt
het licht van het ene vlak door in het andere, en dan staan er witte randen onder de deuren. Wat aan de andere kant van de gevel staat mag 2,5
tot 3 keer zo grof, want dat zie je alleen door een deur of een raam. Zonder die regel ging in de hal meer dan de helft van het
textuurgeheugen naar materialen achter de muur.

**Niet dubbel ophalen.** De telefoon heeft plek voor de helft van de pagina's en wisselt dus veel. Eerst vroeg hij er meer aan dan hij kwijt kon:
een derde kwam binnen en ging meteen weer weg. Nu vraagt hij een pagina alleen aan als er iets staat wat duidelijk minder nodig is. Wat hij
weggooit blijft bovendien ingepakt in een voorraad van 40 MB in het gewone geheugen; terughalen kost dan geen internet.

| Rondje in telefoonstand | Eerst | Nu |
|---|---|---|
| Opgehaald, met het laden erbij | 344 MB | 231 MB |
| Over 50 Mbit/s: grootste afwijking, de helft van de tijd hoogstens | 3,0 beeldpunt | 1,4 |
| Over 50 Mbit/s: negen tiende van de tijd hoogstens | 28 beeldpunt | 9 |

**Noodstand.** Sluit de telefoon de pagina omdat het geheugen op is, dan begint de kijker de volgende keer met 800 pagina's, 60 MB aan
texturen, een kleinere voorraad en een iets kleiner beeld. Dat geldt een dag; in het paneel is het om te zetten (Geheugen: ruim of zuinig). Raakt de telefoon de
videokaart twee keer binnen een minuut kwijt, dan gebeurt hetzelfde.

**Een haperende verbinding.** Komt er 40 seconden niets binnen, dan vraagt de kijker het stuk opnieuw. Mislukt er iets, dan komt het later
alsnog. Alleen zonder de grove vorm (3,8 MB) begint hij niet, en dan staat er wat je kunt doen.

**Op de achtergrond.** Een iPhone laat werk vallen dat vanuit de achtergrond naar de videokaart gaat, zonder dat te melden. Alles wat daarheen
moet, wacht daarom tot de pagina weer in beeld is, en dan wordt het beeld helemaal opnieuw getekend.

**Dozen in plaats van bollen.** Eerst zat er om elke groep blokjes een bol, zoals dat meestal gaat. Om een lange gevel is een bol veel te ruim:
je staat er al gauw in, en dan moet alles op zijn fijnst. Met een doos zijn er 10 tot 20 procent minder pagina's nodig, en als het geheugen vol
is klopt de keuze beter. De grootste afwijking, in beeldpunten van een beeld van 1.688 hoog:

| | Met bollen | Met dozen |
|---|---|---|
| Telefoon (1.000 pagina's), de tien standpunten | 7,4 | 1,4 |
| Telefoon, ergste van 160 willekeurige plekken | 7,2 | 1,3 |
| Noodstand (800 pagina's), de tien standpunten | 79 | 4,7 |
| Noodstand, ergste van 160 willekeurige plekken | 89 | 4,5 |

### Van bikenyc

Dat project gebruikt ook geen game-engine, maar three.js met een eigen tekenmotor op WebGPU. Overgenomen als idee, zelf geschreven: blokjes van 128
driehoeken, kleiner tekenen en opbouwen over meerdere beelden, doorstapelen bij stilstand, bewaarde schaduwkaarten, een regelaar, een budget
per apparaat en programma's vooraf bouwen. Niet overgenomen: licht per beeldpunt achteraf berekenen (ons licht is al gebakken), tussenbeelden
verzinnen, en spiegelingen berekenen.

### Gemeten

Mac mini M1, Safari's motor, zelfde bouw, zelfde plekken. Tijd per beeld in milliseconden, processor en videokaart samen: 60 beelden achter
elkaar terwijl je loopt, zonder schaduwkaart erbij.

| Venster 1280 × 800 | Huidige kijker | Proef, 67% | Proef, 100% |
|---|---|---|---|
| Plein | 9,7 | 5,4 | 6,2 |
| De hal | 10,8 | 5,6 | 6,3 |
| Perron | 9,9 | 5,2 | 5,7 |
| Van boven | 10,7 | 5,8 | 6,9 |
| Onder de luifel | 9,2 | 5,7 | 6,6 |

| Venster 2400 × 1500 | Huidige kijker | Proef, 67% | Proef, 100% |
|---|---|---|---|
| Plein | 15,1 | 10,5 | 13,0 |
| De hal | 16,9 | 10,3 | 12,0 |
| Perron | 17,6 | 10,1 | 11,6 |
| Van boven | 20,2 | 12,3 | 15,9 |
| Onder de luifel | 15,9 | 11,2 | 13,7 |

Beide kijkers tekenen dan 1,0 tot 1,9 miljoen driehoeken. De eerste tabel is het gemiddelde van twee rondes om en om, de tweede is één ronde.
Alleen metingen zonder Blender op de videokaart tellen mee. Een verschil van een halve milliseconde zegt niets.

**Laden** over een nagebootste verbinding, met een lege cache:

| | Telefoonstand, 100 Mbit/s | Computer, 50 Mbit/s |
|---|---|---|
| Eerste beeld | 2,2 s | 3,8 s |
| Zo fijn als het op die plek hoort | 8,5 s | 16 s |

**Een vast rondje** van een halve minuut langs negen standpunten (in het paneel: "Rondje meten"), op dezelfde Mac:

| | Telefoonstand, 780 × 1688 | Computer, 1920 × 1080 |
|---|---|---|
| Beelden per seconde, gemiddeld | 60 | 60 |
| Beelden per seconde, traagste 5% | 54 | 54 |
| Videokaart per beeld | 6,8 ms | 8,4 ms |
| Scherpte | 97% | 99% |
| Geheugen voor vorm en texturen, op het eind | 241 MB | 523 MB |
| Voorraad ingepakte pagina's | 40 MB | geen |

Rekent er tegelijk iets anders op de videokaart, zoals Blender, dan zakt dat rondje naar 40 tot 53 beelden per seconde.

### Getoetst

- Uitpakken teruggerekend: 652 blokjes, geen fouten.
- Geen gaten of dubbele vlakken: 85.308 beelden nagespeeld vanaf willekeurige plekken, met willekeurig ontbrekende pagina's. Overal precies
  één laag.
- Naast de huidige kijker gelegd op de vaste standpunten, op de plekken van het herstel en bewolkt: gemiddeld 2 tot 4 van de 255 verschil per vakje.
- Op telefoonformaat: knijpen, tikken, draaien, snel heen en weer, een trage verbinding, en een server die geen delen van bestanden geeft.
- In beweging, op 67 procent scherpte: draaien met 45 graden per seconde en lopen met 2,5 tot 3 m/s. Geen sporen en geen kartels, wel iets
  zachter metselwerk dan bij stilstand. Snoeren dunner dan een beeldpunt, zoals van de lampen in de hal, lijken dan even gestippeld.
- In Safari's motor binnen een afgeschermd venster van een ander adres, zoals op claude.ai. De textuur-uitpakker heeft daar `'unsafe-eval'` nodig,
  net als in de gewone kijker.
- Vijftig keer willekeurig verspringen, ook over een haperende server: daarna staat alles er, geen pagina dubbel en geen plek kwijt.
- Storingen nagespeeld: verzoeken die niet antwoorden, halverwege stilvallen of een fout geven, laden terwijl de pagina op de achtergrond staat,
  en drie keer de videokaart kwijtraken. Alles komt daarna goed, of er staat een melding.
- `pak.mjs` geeft voor de bestaande kijker dezelfde bestanden als ervoor.
- **Niet op een echte telefoon.** Of het geheugen daar genoeg is, moet blijken. De noodstand is het vangnet.

### Wat niet loonde

- **Herhaalde onderdelen één keer opslaan.** Ongeveer 60 procent van de driehoeken is een herhaling, maar elk exemplaar heeft zijn eigen gebakken
  licht. Alleen de vorm delen scheelt 8 MB, zo'n 5 procent van het geheugen voor de vorm op de telefoon. Voor bomen, struiken en gras gebeurt het al.
- **Een andere verdeling over pagina's.** Veertien manieren doorgerekend, toen nog met bollen: de beste had 1.006 pagina's per standpunt nodig,
  de huidige 1.026.

### Nog open

- **Alleen met WebGPU:** Safari vanaf iOS 26 of macOS 26, en recente Chrome en Edge. Andere browsers krijgen een verwijzing naar de gewone kijker.
- **Op de telefoon past net niet overal alles.** In de hal, bij de loketten, onder de luifel en op het perron missen 80 tot 110 van de ongeveer
  1.100 pagina's die daar nodig zijn. De afwijking is dan hoogstens 1,6 beeldpunt, meestal 1. Dat zie je niet.
- **In de noodstand** is de vloer van de hal waziger en kan een stijl van de loketten te veel zon krijgen.
- **Een stijl in het plaatskaartenbureau is blokkerig grijs** (`binnen_eiken_bureau_vc`, rond X 0,2, Y 9,4, hoogte 3 m). Dat is in de gewone
  kijker ook zo, dus het zit in de bouw. Voor de volgende bak.
- **Het licht blijft vooraf berekend.** Onder de perronkap is het dus net zo donker als in de gewone kijker.

### Vaste plekken

Alleen de tien standpunten staan vast, in `volledig/lopen.js`, met dezelfde getallen als in `kijker.js`. Het meetrondje gebruikt die ook. Verander je
er een, doe het dan op beide plekken. De deur waar je doorheen loopt, het begin van de hal, de kap en de klok komen uit de data.

Nagerekend voor de nieuwe hoofdmaten (#195), waarbij de pleingevel een halve meter opschuift: alle standpunten blijven vrij. Het krapst wordt het in
De hal, van 1,3 naar 0,8 m tot de dichtstbijzijnde muur.

### Zelf maken

Na `pak.mjs`, met dezelfde `THREE_UIT` en `THREE_SITE`:

```
node gereedschap/delen.mjs alles     # alle data, naar delen/
node gereedschap/delen.mjs site      # de pagina met die data erbij, in site/volledig/
```

Hoe de tweede stap sinds 26 december online komt, staat bij #240. De eerste stap duurt ongeveer anderhalve minuut, vraagt 3 GB werkgeheugen en tijdelijk 460 MB schijf; er blijft 231 MB over. De tweede
kost op een Mac geen extra schijfruimte. Nagekeken: opnieuw gemaakt uit dezelfde bak is elk bestand byte voor byte gelijk.

De server moet delen van bestanden kunnen geven (HTTP Range); GitHub Pages kan dat. Achter het
adres kun je `#telefoon`, `#computer`, `#zuinig`, `#ruim`, `#kaal` of `#plek=De hal` zetten, met `&` ertussen.

## 25 december 2026: een film tijdens het laden, die overgaat in het model (#233, Claude Opus 5.6)

Mensen die het model voor het eerst zagen, vroegen waar ze naar keken: een mooi oud gebouw, maar welk? En het laden duurt steeds langer.
Tim vroeg daarom om een korte film voor tijdens het wachten: van het station van nu, langs de verbouwingen en het bombardement, terug naar
1939. De laatste foto gaat over in het geladen model, en vanaf daar loop je zelf rond. Het verhaal, de foto's en hoe je de film maakt staan
in [film/LEESMIJ.md](film/LEESMIJ.md).

### Waarmee

Claude Motion was niet beschikbaar. Tim vroeg om een bekende, betrouwbare dependency van GitHub die goed werkt met Claude. Stand van
25 december 2026:

| | Sterren | Licentie | Laatste wijziging | |
|---|---|---|---|---|
| **HyperFrames** (heygen-com) | 113.629 | Apache-2.0 | 25 december | een webpagina wordt een video; gemaakt voor AI-agents, met een plug-in voor Claude Code |
| Remotion | 81.446 | eigen, gratis tot en met 3 medewerkers | 25 december | hetzelfde idee, alleen met React |
| Anime.js | 76.479 | MIT | 16 december | beweging in de browser, geen video |
| Motion | 37.376 | MIT | 25 december | beweging in de browser, geen video |
| **GSAP** | 33.008 | eigen, gratis | 4 november | tijdlijnen; officiële skills voor agents |
| Motion Canvas | 21.643 | MIT | 2 juli | |
| Theatre.js | 13.439 | Apache-2.0 | augustus 2024 | stilgevallen |

Gekozen: HyperFrames voor de opname, GSAP voor de tijdlijn. Repositories die zich alleen op video met Claude richten hebben hooguit
rond de duizend sterren. HyperFrames bestaat pas sinds maart 2026; daarom staat de versie vast (0.10.71) en is de film zelf gewone HTML. Gebruiksmetingen en
automatisch bijwerken staan uit.

### Keuzes

- **Een gewone video, geen bewegende HTML.** Een video loopt buiten de code van de pagina om en hapert dus niet als het model wordt uitgepakt.
  Hij kost ook weinig en voorspelbaar geheugen. Liggend en staand, H.264, 3,9 en 3,4 MB, zonder geluid.
- **Het slot is wel live.** Het laatste beeld van de film staat in de pagina nog eens als losse lagen: papier, jaartal, foto, tekst. Die
  verdwijnen één voor één boven het model, dat er in de grijzen van de foto achter staat.
- **Eerst de film ophalen, dan het model.** Anders pakt het model op een trage verbinding alle ruimte en staat de film stil.
- **Shaders vooraf vertalen**, achter de film en buiten de hoofddraad. Eerst stond de film daar even op stil.
- **Tot de hal er is, is het achter de ramen donker.** De overgang wacht hoogstens 12 seconden op de hal.
- **Met een film is de pagina alleen de kijker**, over het hele scherm; de teksten eromheen staan uit (vraag van Tim). De makers van de foto's
  en van de bomen staan achter het knopje met de i.
- **De archieffoto's gaan niet per ongeluk online.** Zonder `THREE_FILM=1` komt er geen film in de site, en `publiceer.sh` weigert een
  site met een film erin zolang je die vlag niet ook daar meegeeft.

### De lichtmast en de camera van GN8177

In de overgang stond de lichtmast eerst dubbel: die van het model naast die van de foto. De mast staat goed. De camera waarmee de foto over
het model ligt stond zes meter te dichtbij, want in `gebouw.toml` is hij alleen op de gevel gepast. Aan een vlakke gevel zie je dat niet: dichterbij
met een kortere lens geeft bijna hetzelfde beeld. Op het plein zie je het wel. `film/camera.py` past hem op de gevel en het plein samen:

| | alleen de gevel | gevel en plein |
|---|---|---|
| Plaats (X; Y; hoogte, m) | −11,68; −48,16; 1,70 | −15,52; −54,05; 0,74 |
| Brandpunt | 28,7 mm | 32,9 mm |
| Afwijking gevel, gemiddeld op 3.972 beeldpunten | 14 | 18 |
| Lichtmast, top en voet | 235 en 255 beeldpunten ernaast | binnen 9 beeldpunten |

Ook de telefooncel, de trammast en de stoeprand vallen nu samen. De telefooncel past het best als hij 0,9 m dichter bij de gevel staat dan in het model; dat valt
binnen de 1 tot 2 m waarin de foto's op het plein verschillen, dus hij blijft staan.

**Voor de nieuwe hoofdmaten (#229).** Met de maten uit die pull request klopt het beter: de camera komt op normale hoogte (1,28 m), en mag de mast vrij
bewegen, dan komt hij binnen 7 cm van zijn plek uit de luchtfoto's uit. Dat steunt dus zowel die maten als de plek van de mast. Is het model in de
kijker met die maten gebouwd, draai dan `camera.py` en `maak.sh` opnieuw. Dezelfde manier van passen is ook iets voor `[[standpunt]] GN8177`
in `gebouw.toml`.

### Gemeten

Op de Mac mini M1, met de testsite achter een begrensde verbinding:

| | Telefoonformaat, lichte versie | Computer, volle versie |
|---|---|---|
| Beelden van de film die op tijd kwamen, terwijl alles laadt | 912 van 912 | 909 van 912 |
| Langste hapering | 0,1 s | 0,2 s |
| Model klaar | 36,5 s bij 9 Mbit/s | 8,7 s zonder grens |

Bij 4 Mbit/s begint de film meteen en staat hij niet stil.

### Getoetst

- Chromium op 390 × 844, 844 × 390, 820 × 1180, 960 × 900, 1211 × 908, 1280 × 760, 1440 × 900 en 2560 × 1080, en WebKit (de motor van
  Safari) op een telefoon- en een computerformaat.
- In een venster van 4 bij 3, zoals een liggende tablet, viel eerst de 1 van 1945, 1940 en 1939 buiten beeld. De cijfers staan nu dichter om
  de topgevel en passen in elk venster.
- De kleur van de rand en van de tekst onderin loopt gelijk met de film: 0 van 433 beelden verkeerd. Eerst waren dat er 17 en 21.
- De telefoon draaien: tijdens de film, midden in de overgang en erna.
- Overslaan, versneld doorgaan met een tik tijdens de overgang, de film nog eens bekijken, Escape, en minder beweging.
- Een film die niet laadt, een model dat niet laadt, een hal die laat komt, een browser zonder opslag.
- De controle van HyperFrames: geen fouten, en alle teksten hebben genoeg contrast.
- Zonder film naast `main` gelegd: op een computer hetzelfde beeld. Op een telefoon was de pagina 439 beeldpunten breed op een scherm van 390, nu
  past ze. De aanwijzing "Tik op de grond om te lopen" stond er achter de schuif van het weer.
- **Op een echte telefoon** bekeek Tim de besloten proefpagina op 25 december; die liep goed. Gemeten is daar niets. In de
  iPhone-simulator is niet getest: Xcode staat niet op de Mac.

### Online (25 december 2026)

Tim gaf akkoord ("zet maar live") toen de proefpagina op de telefoon goed liep. Daarna is `/proef/` bijgewerkt: commit `66080430`
op `gh-pages`. Alleen die map is veranderd.

- **Wat er staat:** de kijker van `main` (`659ba0d2`), het model van de herstelde bouw `992e972f` en de film. Dat is dezelfde combinatie als
  op de proefpagina. De proefkijker met het volledige model zit er niet bij.
- **Wat er niet meer staat:** met de film is de pagina alleen de kijker. De teksten, de beelden en de datum van de bouw onder de kijker zijn
  daar nu niet te zien.
- **Teruggaan:** de vorige versie, van 24 december, is commit `167c3ab1` op `gh-pages`.

Nagekeken op het openbare adres, vanaf de Mac:

| | Telefoonformaat, lichte versie | Computer, volle versie |
|---|---|---|
| Eerste bezoek | de hele film, model klaar na 6 s | de hele film, model klaar na 14 s |
| Fouten bij het laden | 0 | 0 |

Bij een tweede bezoek speelt alleen het slot; het model is er dan na 3 s (telefoonformaat). Achter de i staan de 23 foto's met
maker, bron en licentie; bij twee is de maker onbekend. De server geeft de video ook in delen, wat Safari nodig heeft. In WebKit loopt de film: 2 van 485 beelden gemist.

### Nog open

- De letter van de teksten is Jost. Kiest Tim de eigen letter van het project, dan kan die erin (zie LEESMIJ).


## 25 december 2026: de film rustiger, met de klok terug naar 13.28 uur (#236, Claude Opus 5.6)

Tim vond de eerste versie van de film een goed idee, maar te druk: hij loopt te snel, en er is te veel tegelijk om naar te kijken. Deze versie
houdt het idee en de foto's, en krijgt een nieuwe regie. Het verhaal en de regels staan in [film/LEESMIJ.md](film/LEESMIJ.md).

### Wat Tim zei, en wat er nu gebeurt

| Opmerking | Nu |
|---|---|
| Het loopt te snel | 54 in plaats van 30 seconden. Een zin van tien woorden blijft drie en een halve tel staan |
| Er is te veel tegelijk om naar te kijken | Eerst staat het beeld, dan komt de zin; nooit twee nieuwe dingen tegelijk |
| Begin met de tekst in het midden | De film begint met alleen een zin, midden in beeld. Ook daarna staat elke zin in het midden, niet meer linksonder |
| Het jaartal achter het station is mooi, maar gaat te snel | Gebleven. Zes jaren in plaats van achttien, en twee tellen per jaar in plaats van een halve |
| De wissel tussen de jaren | Geen harde wissel meer: het oudere beeld schuift van links over het vorige. De toren blijft op zijn plek |
| Laat de klok draaien naar het bombardement | De camera duikt in de torenklok van 1954. De wijzers draaien terug naar 13.28 uur en het jaartal telt mee naar 1944 |
| "800 mensen sterven" kan anders | "Bijna 800 mensen kwamen om het leven." Ook de andere zinnen over 1944 staan nu in de verleden tijd |
| Harde wissels bij het bombardement | De foto's glijden als één strook van rechts naar links. Alleen de middelste is licht |
| Meer spanning | "Zo kennen we het nu." "Maar hoe zag het er vroeger uit?" En aan het eind: "Tot nu toe zag je het alleen in zwart-wit." Dan gaat de foto open: "Nu loop je er voor het eerst zelf doorheen." |
| De kleuren van NS | Gebleven, ook bij de vraag |

### Keuzes

- **Elke beweging betekent één ding.** Van links naar rechts is terug in de tijd, van rechts naar links is vooruit, erin is naar het moment van
  13.28 uur, en omhoog is het station dat weer heel wordt. Zo weet je oog steeds waar het nieuwe beeld vandaan komt.
- **De klok is de torenklok op HUA 150563.** Dat is de enige foto waarop hij recht van voren hangt. Midden en straal zijn op de uitsnede gemeten, dus de
  getekende klok ligt precies op de echte. De wijzers draaien 3 uur en 28 minuten terug, in de goede verhouding tot elkaar. De klok hoort bij het station
  van na de oorlog; of er in 1944 een klok stil bleef staan, is niet bekend. Dat staat ook in BEPERKINGEN, punt 44.
- **60 beelden per seconde in plaats van 30.** Een beeld dat langzaam over het hele scherm schuift, hapert bij 30.
- **De randen lopen mee.** Op een heel breed scherm kleurt de pagina het deel naast de film. Dat krijgt nu dezelfde lijn als de schuif in de film, op
  dezelfde plek. De knop en de tekst onderin nemen de kleuren van de kant waar ze staan.
- **De knop "Naar het station" is een rand geworden** in plaats van een gevuld vlak. Die trok meer aandacht dan de film.
- **Drie kleine dingen in de pagina die onrust gaven.** De eerste zin versprong een paar beeldpunten zodra de code binnen was. Wie de telefoon draaide, zag
  even het gele beginbeeld. En de afspeelknop, voor een telefoon in de spaarstand, zou over de zin staan; hij staat er nu onder.
- **Wie de eerste versie al zag, krijgt deze één keer helemaal.** De pagina onthoudt nu welke versie je zag.
- **Weg uit de film:** de foto's van 2025, 2019, 2008, 2006, 2004, 1986, 1983, 1981, 1970, 1960, 1953 en 1950. Ze staan met hun knipmaten in de geschiedenis van git.

### Gemeten

Op de Mac mini M1. De eerste twee ritten gaan over een begrensde verbinding. WebKit draaide buiten beeld; een kale pagina met alleen de video haalt
in die opstelling 53 beelden per seconde, dus het laden kost er 1 of 2.

| | Uitkomst |
|---|---|
| Lengte | 54 s, 60 beelden per seconde |
| Grootte | liggend 6,6 MB, staand 5,8 MB (de eerste versie: 4,0 en 3,6 MB) |
| Telefoonformaat bij 4 Mbit/s | de film begint na 0,3 s en loopt tot het eind gelijk met de klok; het model is er dan nog niet |
| Telefoonformaat bij 9 Mbit/s | de film begint na 0,3 s; het model is er na 40 s |
| WebKit, telefoonformaat, terwijl alles laadt | 51 beelden per seconde, in de eerste twee seconden 41 en 45; langste hapering 0,1 s |
| WebKit, computer, terwijl alles laadt | 52 beelden per seconde; langste hapering 0,25 s, in de tweede seconde |

### Getoetst

- Chromium op 390 × 844, 820 × 1180, 844 × 340, 844 × 390, 960 × 900, 1024 × 768, 1440 × 900 en 2560 × 1080, en WebKit (de motor van
  Safari) op 390 × 844 en 1280 × 760. Van alle ritten zijn de beelden nagekeken: elke zin staat binnen beeld en vrij van de knoppen.
- **Op een lage, liggende telefoon viel de zin buiten beeld.** De kijker werd daar minstens 400 beeldpunten hoog, ook als het scherm lager is. Dat gold
  ook voor de eerste versie, die nu online staat. Nu vult hij precies het scherm.
- De wissel van de film naar de lagen in de pagina: de zin verschuift 0,2 (telefoon) en 0,4 beeldpunt (computer), en is niet te zien.
- De plek van de video voordat de code er is: in 16 vensters binnen 0,02 beeldpunt gelijk aan de plek erna.
- De telefoon draaien: tijdens de film, in beide richtingen, en midden in de overgang.
- Overslaan met de knop en met Escape, een tik tijdens de overgang, minder beweging, een tweede bezoek, en de film nog eens bekijken.
- Achter de i staan de 11 foto's die nu in de film zitten.
- Een film die niet laadt, een model dat niet laadt, en een browser die de film niet uit zichzelf start.
- De controle van HyperFrames: geen fouten. In de proef vond hij drie zinnen die te kort in beeld stonden; die staan nu een tel langer.

### Nog open

- Tim ziet deze versie eerst op de besloten proefpagina. De openbare pagina `proef/` houdt de eerste versie tot hij akkoord geeft.
- De hoofdmaten van #229 staan in `main`, maar het webmodel is nog van daarvoor. Bij een nieuw webmodel moeten `camera.py` en `maak.sh` opnieuw
  draaien, anders verspringt de gevel in de overgang.
- Twee kleine dingen in een venster dat bijna vierkant is of op een tablet rechtop. In de strook kan de rand naast de film een half beeld voor- of
  achterlopen. En op een tablet rechtop houdt een foto recht op aan de rand van het doek, met een baan kleur ernaast.

## 25 en 26 december 2026: texturen, licht en doorkijk in de proef met het volledige model (#232, Claude Opus 5.6)

Tim over de proef van #230: vloeiend, maar op veel plekken flikkeren texturen of hebben ze een rare kleur, je kijkt nog door het gebouw heen, en
het licht klopt vaak niet. Later op de dag: de baksteen binnen moet de kleuren van buiten krijgen, met hetzelfde materiaal, alle deuren
hetzelfde hout als de ingang en het loket, en de deuren aan het perron waren nog te licht.

### Oorzaken

| Wat je zag | Oorzaak | Opgelost door |
|---|---|---|
| Flikkeren van vlakken | De bouw rondde de vorm af op enkele millimeters (Draco). Vlakken die 1 tot 5 mm voor elkaar lagen vielen samen of door elkaar | De bouw voor deze kijker rondt niet af. Waar twee vlakken in het model zelf op dezelfde plek liggen, staat per stukje vast welk bovenop hoort (`voorrang.py`) |
| Flikkeren van glas in de hal | De hal heeft eigen glas in lood, 2 tot 31 cm voor dat van de gevel: twee keer hetzelfde patroon achter elkaar | `[volledig.weglaten] stoffen_binnen`: alleen de ruit van de gevel blijft |
| Flikkeren van ruiten aan het perron | Het spiegelbeeld van het perron zat vol korrels. Die verschoven met elke stap | De ruis gaat eruit met dezelfde denoiser als bij de lichtkaarten |
| Ruiten als melkglas | Dat spiegelbeeld was 512 punten rondom, en gemaakt vanaf één plek | 2.048 punten, en gespiegeld vanaf de plek van de ruit zelf: je ziet nu de glazen strook van de kap en het middenperron |
| Kleurvlekken in het donker | Licht was opgeslagen in 255 gewone stappen. Onder de kap bleven daar een paar van over | Opslag als logaritme, gelijke stappen in licht en donker |
| Strepen en vlekken licht | Lange vlakken kregen alleen licht op hun hoeken; kleine kaarten met te weinig stralen | Een eigen lichtprogramma op de videokaart, op de vorm die de browser krijgt |
| Een te donker dak boven het perron | Drie dingen. Het licht op een hoekpunt werd alleen vlak bij dat punt gemeten, waar vaak een spant zit. Het matglas tussen de hoge en de lage kap liet alleen licht recht door, terwijl het zelf oplicht. En het licht kaatste verder zonder glans | Zie "Het licht" hieronder. De onderkant van de hoge kap kreeg de helft van wat Blender geeft |
| Lichte strepen aan de binnenkant van het perrondak | De zon scheert langs de kap. De zachte rand van de schaduw was breder dan de ruimte onder het dak, en las de zon erboven | De rand blijft binnen die ruimte |
| Paarse baksteen onder kap en luifel | Daar valt alleen blauw hemellicht | Het licht gaat op elke plek een eind naar wit, zoals je oog went. Hoe licht het is blijft gelijk |
| Te oranje hout | Bij licht per hoekpunt telde de slijtage van de rand voor de hele plank | Slijtage alleen waar de textuur haar tekent |
| Witte strepen op deuren en stijlen | Spiegeling van de open hemel, ook waar je die niet kunt zien | Eigen rondom-beelden voor het perron en de tunnel, en zo licht als het daar werkelijk is |
| Een glad golfdak, vlakke stootvoegen, vlak hout, gestreept grind en gras | Elke stof wordt gebakken op een proefvlak, en dat lag 3.000 m van het gebouw. Zo ver weg telt Blender in stappen van 0,24 mm, te grof voor reliëf dat over 0,15 mm wordt gemeten. Alles wat overdwars loopt viel weg: de golven van het perrondak, stootvoegen, houtnerf | Het proefvlak ligt op 20 m, met de rest van het model verborgen (`BAKVLAK_M` in `three_uitvoer.py`) |
| Glanzend hout, goudkleurig in de zon | De kijker maakte de ruwheid van een stof 20 tot 60 procent te laag | De ruwheid uit de textuur telt zoals in Blender |
| Blokjes in gelakt hout, van dichtbij | De compressie maakt het bestand kleiner door blokjes van 4 x 4 punten te hergebruiken | Volle kwaliteit voor gladde stoffen |
| Een blauwe deur in de hal | De binnenkant van een buitendeur weerspiegelde de lucht boven het plein | Een eigen rondom-beeld voor de hal; welk beeld telt, hangt af van de kant waar je staat |
| Blauwig ijzerwerk | Een dof vlak weerspiegelde de blauwe lucht, terwijl het licht erop al naar wit ging | Hoe doffer het vlak, hoe meer zijn spiegeling meekleurt met het licht |
| Blokjes in de lucht | De lucht was een gewoon beeld met 255 stappen, en daarna gecomprimeerd | De lucht staat er als logaritme in, zonder compressie van de videokaart |
| Zwarte rails en dof ijzer | De kleur van metaal werd twee keer verzwakt, en vuil maakte ook de spiegeling zwakker: tot tien keer te weinig. De rails boven de tunnel weerspiegelden bovendien de tunnel, omdat ze lager liggen dan het perron | Vuil telt voor de kleur en niet voor de spiegeling, metaal houdt zijn hele kleur, en onder het spoor begint de tunnel lager |
| Het lage perrondak en het plafond van de tunnel te licht | De spiegeling werd verschoven naar de plek van het vlak. Voor een ruit klopt dat. Een dof vlak vangt licht uit een brede bundel, en die schoof in zijn geheel naar de felle lucht aan de horizon: tot acht keer te veel glans | Hoe doffer het vlak, hoe minder verschuiving. Licht van achter het eigen vlak telt niet mee |
| Lichte banen langs de voet van de tunnelwanden | De plint loopt een stuk door onder de vloer. Dat hoekpunt keek onder het model door de lucht in, en de kijker trok dat licht omhoog | Het lichtprogramma kent de aarde onder het model. Een plek onder een vloer of in een muur krijgt het licht van zijn buren |
| Vlekkerig licht op de tegelwanden van de tunnel en op het spoorbed | De perronzijde kreeg twee punten licht per meter, bedoeld voor de telefoonversie van de gewone kijker. 778 m² tegelwand paste op 64 bij 64 punten | 6,5 punten per meter. Alle lichtkaarten samen tellen nu 42,3 miljoen punten |
| Vlak licht op het houten plafond van het ingangsportaal | 116 van de 128 m² eikenhout stond op één punt van de lichtkaart. De omlijsting van een schildering heeft een eigen indeling, en die gold voor de hele groep | Zo'n indeling telt alleen als bijna elk vlak erop past (`_beeld_past`). **Dit raakt ook de gewone kijker** |
| Een tunnel die nergens op leek te reageren | Het rondom-beeld van de tunnel hing in de lichtschacht, een meter van het raam | Een beeld midden in de tunnel en een voor de helling. Onder het middenperron geldt het spiegelbeeld |
| Te felle zonvlekken onder de middenkap en in de hal | De schaduwkaart kent alleen open of dicht, geen glas | De zon wordt gedempt door het glas waar hij doorheen gaat: 41 procent langs de middenkap, 74 procent door het glas in lood |
| Lampen die niet branden | De gloed van melkglas hangt in Blender af van de kijkhoek, en die kwam niet mee | De lampbollen geven licht, met een eigen straal per bol in het lichtprogramma |
| Letters op de perronborden vallen op afstand uit elkaar | De streken zijn 12 mm dik. Bij het vereenvoudigen telde alleen hoe ver een punt verschoof, niet dat daarmee 71 procent van het zwart verdween | De letters worden niet vereenvoudigd (`heel` in `[volledig.detail]`) |
| Zwarte gaatjes en blokken bij bogen en ramen | Bij het vereenvoudigen klapte de hoek van een los blok natuursteen naar het donkere randje in de muur erachter. En met te veel ijzerwerk op afstand paste het geheel niet meer, en werd al het andere grof | Een hoek mag niet meer naar een ander vlak springen (`zonderNaden`), een stuk uit een blok telt als fout (`open`), en ijzerwerk mag eerder grover worden (`verlies`). Blokken natuursteen die meer dan twee keer zoveel afwijken als bedoeld: van 121 naar 10 |
| Randen die van dichtbij en ver weg niet op elkaar passen | Bij het vereenvoudigen schoof een hoek soms naar een punt ernaast, ook op de rand tussen twee groepen blokjes. Daar kwam dan een kier: in het ijzerwerk van de hal tot 500 m aan open rand per standpunt | De hoek houdt zijn plek en leent van dat punt alleen de normaal, het licht en de textuur (`erbij` in `niveaus.mjs`). **Dit raakt ook de gewone kijker** |
| Zonvlekken onder de perronkap op de telefoon, grove schaduwen | Een schaduwkaart onthoudt alleen het voorste vlak vanaf de zon. Toch gingen ook het ijzerwerk onder de kap en het interieur mee. De lijst liep over, en de kijker maakte alles grover tot het paste: het dak week tot 27 cm af en de zon scheen erdoorheen | Bij het inpakken kijkt `zonkant.mjs` vanaf de zon naar het hele model, op 2,5 cm. Wat de zon niet ziet of nergens een schaduw op werpt telt niet mee: 67 procent van de driehoeken |
| Op afstand te veel driehoeken | De niveaus werden per vak van 12 m gemaakt, en elk vakje hield een laatste blokje over dat altijd meetelt | Niveaus in rondes, met steeds grotere vakken en een oplopende grens (`RONDES` in `delen.mjs`). Bij een afwijking van 30 cm zijn er buiten nog 1,1 miljoen driehoeken, dat waren er 3,2 miljoen |
| Een grove koker om de stam van een boom | De grove stammen van de lichte bomen horen weg te gaan zodra de echte er staan. Dat ging op afstand tot een boom, en langs de straat bleven er staan | Ze gaan op materiaal weg. De steunpalen hebben daarvoor een eigen materiaal (`steunpaal`). **Dit raakt ook de gewone kijker:** met data van voor die wijziging ontbreken daar een paar steunpalen, tot de volgende bak |
| Strepen in de lucht als je van boven kijkt | De ruis tegen banden zat ook in de onderste rij van het luchtbeeld, en die loopt door tot recht naar beneden | Geen ruis in die rij (`hdr.mjs`) |
| Een ronde vlek om de zon | De bouw sneed een rondje uit de wolken om de zon vrij te houden | De wolken trekken open in hun eigen vorm (`render.wereld`). **Dit raakt ook de gewone kijker en de renders** |
| Scherven met een verkeerde kleur op de drempels van de hal en de randen van de luifelleien | Die stoffen hebben één eigen beeld voor het hele vlak, gelezen op de plaatsen van de lichtkaart. Smalle vlakken hadden daar geen plaats, en lazen een willekeurig stukje | Alle vlakken van zo'n stof staan op de lichtkaart (`verdeel` in `three_uitvoer.py`). **Dit raakt ook de gewone kijker** |
| Flikkerende drempels bij de bijgebouwen aan het perron, en een schutting bij de kolenbergplaats | Een vlak van het ene bouwdeel lag precies op dat van een ander: samen 12,3 m² | In het gebouw uit elkaar gehaald (`onder_de_vloer` in `ontdubbel.py`); er is nog 0,16 m² over |
| Een verkeerde helderheid met Betrouwbaarheid aan | De belichting bleef staan op de plek waar je de stand aanzette | Met die stand aan geldt één vaste belichting, als overdag op het plein |
| Door het hek de helling af lopen | De helling naar de gasfabriek is nieuw (#212). Een gietijzeren hek is te fijn om als muur mee te tellen | De helling en het erf zijn geen vloer, en op de bovenrand staat een onzichtbare wand, ook in de opening bij de gebogen muur (`randVan` in `delen_beeld.mjs`) |
| Een donkere veeg onder de kapitelen | De schacht van een zuil kreeg daar maar op twee ringen licht, en de schaduw van het kapiteel liep ertussen uit | Binnen krijgt een groot vlak om de 25 cm licht, buiten om de meter |
| Kale vlakken | Terrein, grindpad en plat dak hadden geen textuur | Een korrel met vage vlekken, om dezelfde kleur heen |
| Deuren aan het perron te licht | Het hout van het loket is vers gelakt; op HUA 154648 (1918-1923) zijn de deuren aan het perron bijna zwart, zonder weerschijn | Dezelfde nerf, maar aan de buitenkant een derde van het licht terug en bijna geen glans (`donker` en `dof` in `[kleuren.deur]`) |
| Dwars door het gebouw kijken | Lege kamers, en de wachtkamer 3e klasse en het buffet waren weggelaten | 29 eenvoudige kamers met vitrage, 19 bergruimtes achter dakramen; de wachtkamer en het buffet doen mee |
| Door dingen heen kijken | De browser tekent alleen de voorkant van een vlak. Borden, lijsten en kasten hebben er vaak maar één | Een vlak dat een bezoeker van achteren kan zien krijgt een achterkant |
| Een grijze waas over de perrondeuren, vanuit de hal | De ruit van de gevel liep vóór het hout en de stenen raamplaat langs. De perronwand is in het model 0,12 m dunner dan op 959-3210, en daar paste de nis van het blad niet in | De nis is aan die kant ondieper (`nisdiepte`, zie [LOGBOEK.md](../LOGBOEK.md)) |
| Door een muur of deur kijken als je er vlak voor staat | Een tik op de stoep aan de voet van een muur zette het oog op 4 mm van die muur, en dan valt de muur buiten het beeld | Het oog blijft 35 cm van muren, deuren, ruiten en zuilen, in een nauwe doorgang 20 cm (`RUIM` en `KRAP` in `lopen.js`) |
| Onder het station terechtkomen | Bij de tunneltrappen ontbrak een strook loopvloer: steen met licht per hoekpunt telde niet mee | Losse stukken steen tellen als vloer en als muur, en de bodem van de bouwkuil is geen vloer meer |
| Struiken langs de helling kaal, met zwarte grond eronder, en een boom die op 45 m opeens vlak lichtgroen wordt | Er pasten 6.000 blokken bladeren in een beeld en 2.200 in een schaduwkaart. Met de beplanting langs de helling zijn het er 21.463. Wat er niet bij paste viel zonder melding weg, de planten vlakbij het eerst | Zie "Beplanting" hieronder |
| Scherven en gaten als je op een andere plek aankomt | De kijker haalde onderweg op wat voorbijkwam, en pas bij aankomst wat je daar ziet | Zie "Laden en vliegen" hieronder |
| Een onscherp beeld dat onscherp blijft, op de computer | Na één zwaar beeld gold de lagere scherpte tot vijftien seconden lang | De bovengrens geldt alleen zolang het beeld even zwaar blijft |
| Een beeld dat niet tot rust komt | De belichting schommelde rond haar eigen drempel | Een ruimere grens om te beginnen dan om te stoppen |

### Het licht

Een eigen programma (`gereedschap/licht/`, Swift en Metal) rekent het licht uit op precies de driehoeken die de browser krijgt: 1.024 stralen per
plek en zes weerkaatsingen, hemellicht en weerkaatst zonlicht apart. Zo'n plek is een beeldpunt van een lichtkaart of een hoekpunt.

- **Lange randen** krijgen vooraf extra hoekpunten: buiten om de meter, in de hal om de 25 cm.
- **Een hoekpunt** staat voor een heel stuk van de vlakken eromheen, want de kijker vult het licht ertussen in. Daarom telt elke plek op die vlakken
  mee, met het gewicht dat het hoekpunt daar heeft. Alleen vlak bij het punt kijken ging fout waar een spant zit: dan werd de hele plaat ertussen te
  donker. Vergeleken met 84.000 losse plekken klopt het op de kap, ballast, ijzer en baksteen nu binnen 0,02 stop; dat was tot 0,6 stop te donker.
  Kalk en de wanden van de kamers zitten er nog 0,2 en 0,5 stop onder.
- **Matglas** licht zelf op. Een deel van de stralen begint daar opnieuw, alle kanten op, en telt de zon mee die op het glas schijnt.
- **Glans.** Elk vlak kaatst een deel terug als een spiegel, naar ruwheid en kijkhoek. Vooral de vloer van het perron brengt zo daglicht onder de
  kap. De rest kaatst verder met de kleur die er echt zit, met vuil en roet, en niet met de schone kleur van de tegel.
- **Lampen** krijgen een eigen straal per bol: ze zijn te klein om op toeval te raken. Drie onder de kap, twee in de hal.
- **Controle.** Een plek die feller is dan de zon op een wit vlak kan niet. Dat gebeurde bij driehoeken zonder oppervlak, en zo'n plek verlicht zijn
  hele omgeving. Dat is hersteld, en het programma meldt het nu.

Getoetst met Cycles, de renderer van Blender, op dezelfde driehoeken met dezelfde kleuren en ruwheid. Voor vier plekken is het hele beeld rondom
berekend en het gemiddelde vergeleken, in stops (één stop is twee keer zoveel licht):

| Plek | recht omhoog | schuin omhoog | schuin omlaag | recht omlaag |
|---|---|---|---|---|
| Perron, ooghoogte | −0,50 | −0,26 | −0,23 | −0,12 |
| Hal | −0,11 | −0,05 | −0,30 | 0,00 |
| Tunnel | −0,06 | −0,06 | −0,50 | +0,69 |
| Vlak onder de hoge kap | +0,73 | +0,30 | −0,17 | −0,20 |

Dat was met 64 stralen per plek; de grote getallen zitten op heel donkere vlakken, waar dan nog ruis in zit.

Daarna is het beeld van de kijker zelf vergeleken met Blender: hetzelfde standpunt, dezelfde vormen, kleuren en zon, zonder nabewerking. Per blokje van
24 bij 24 beeldpunten, in stops. Zo'n beeld laat zien wáár het misgaat; de gemiddelden rondom verborgen dat. Het verschil gemiddeld over het beeld, op vijftien
standpunten (gemeten op de maten van voor #195; het lichtprogramma is sindsdien niet veranderd):

| Plek | Stops | Plek | Stops |
|---|---|---|---|
| Plein | 0,31 | Tunnel, naar de trap | 0,68 |
| Hal | 0,34 | Helling naar de tunnel | 0,68 |
| Kap | 0,45 | Perrondeur | 0,72 |
| Loketten | 0,48 | Zuil op het perron | 0,89 |
| Hek op het perron | 0,52 | Middenperron | 0,90 |
| Tunnel, terug | 0,56 | Bagagetunnel | 2,31 |

De bagagetunnel is in Blender vrijwel zwart; daar trekt de kijker de schaduw met opzet omhoog.

De kijker meet hoe licht het beeld is en stelt daar de belichting op in, ook binnen één beeld: schaduw omhoog, fel licht omlaag. De vaste
stappen voor de hal en de kap uit de gewone kijker zijn hier niet meer nodig.

### Kamers, steen en deuren

Wat er aan het gebouw veranderde staat in [LOGBOEK.md](../LOGBOEK.md), onder #232: eenvoudige kamers achter de ramen, hetzelfde hout op alle deuren, en de
baksteen van de gevel in de hal. Voor de kijker betekent dat:

- De kamers gaan alleen mee in deze proef (`[volledig.kamers] aan`). De gewone kijker heeft er een nieuwe bak voor nodig.
- Een stof die op twee plekken zit deelt zijn tegel (`[tegel.zelfde]`): de ribben in de hal met de gevel, de deuren met het hout van het loket.
- Een deur heeft twee kanten. Aan de buitenkant kaatst het hout een derde van het licht terug (`donker`, in de kijker `tint`) en glanst het nauwelijks (`dof`); aan de
  kant van de hal is het precies het hout van het loket. De kijker kiest per vlak.

### Reliëf

Bijna elke stof miste het reliëf dat overdwars loopt. Hoe schuin het oppervlak in die richting staat, spreiding in graden:

| Stof | Was | Nu |
|---|---|---|
| Golfplaat van de perronkap | 0,0 | 35,3 |
| Pannen van het tramhuisje | 0,8 | 16,2 |
| Grind | 1,1 | 11,2 |
| Gras | 0,5 | 7,5 |
| Baksteen | 0,9 | 3,4 |
| Hout van loket en deuren | 0,2 | 1,4 |
| Natuursteen | 0,2 | 1,4 |

De renders uit Blender hadden dit niet: die gebruiken geen texturen. **De gewone kijker heeft het nog wel**, tot de volgende bak.

### Geheugen voor texturen

Van 55 structuurbeelden was de inhoud helemaal effen, maar ze stonden wel op volle grootte: samen tot 65 MB op de videokaart, en een telefoon heeft
er 110. Die zijn nu 8 x 8 punten. Precies gelijke beelden, zoals de nerf van alle soorten eiken, gaan nog maar één keer mee. De ruimte gaat naar
texturen waar wel iets op te zien is.

### Van achteren gezien

Een browser tekent alleen de voorkant van een vlak. Het lichtprogramma kijkt daarom vanaf 3.306 plekken waar een bezoeker kan staan alle kanten
op (866 miljoen kijklijnen) en telt per driehoek hoe vaak hij van achteren in beeld komt. Alleen die krijgen een achterkant: 340.077
driehoeken, 4,1 procent erbij. Alles aan twee kanten tekenen zou het dubbele kosten.

Daarna nog eens nageteld: vanaf het perron ziet 0,06 procent van de kijklijnen een achterkant, dat was 3,8 tot 5,0 procent. Vanaf het
plein is het 0,02 procent, in de hal 0,05 procent (was 1,0). Wat overblijft zijn randen van enkele millimeters, met het vlak
waar ze op zitten er direct achter. Meetpunten die in een muur, een zuil of een dicht gebouwtje staan tellen niet mee; dat zijn er negen, één voor één
bekeken.

### Niet tekenen wat je niet kunt zien

De kamers en achterkanten maken het model zwaarder. Daar staat tegenover:

- **Dekkers.** Door de vleugels en de hoekgebouwen kijk je niet meer heen. Midden in elk staat een denkbeeldig vlak; wat daar voor het oog helemaal
  achter ligt en voorbij de gevel, wordt overgeslagen (`dekkers` in `[volledig.detail]`). De kamer achter het raam waar je voor staat hoort daar
  niet bij: die viel eerst weg.
- **Muren met openingen.** De hal is een doos van zes vlakken met ramen en deuren erin (`[[volledig.detail.muren]]`). Waar de openingen zitten meet
  het inpakken zelf na, in het model (`gereedschap/openingen.mjs`). Verandert de gevel, dan gaat dat vanzelf mee. Van buiten blijft alleen over wat door
  een opening te zien is.
- **Minder werk per beeldpunt.** De spiegelbeelden staan in één reeks met een keuze per beeldpunt, de zonschaduw leest op vaste plekken, en de
  plaatselijke belichting is een rekenstap.

- **De zonkant.** Zie de tabel hierboven: wat de zon niet ziet gaat niet mee in de schaduwkaarten.

Op 27 standpunten vergeleken met alles tekenen: er valt nergens iets weg. Het grootste verschil van een blokje van 24 beeldpunten is 13 van de 255, en dat is
scherpte. In de hal scheelt het 26 procent van de driehoeken, op het plein 19 tot 39 procent, met een dichte muur voor je 64 procent.

### Beplanting

Er staan 1.619 planten in het model. De 583 heesters langs de helling zijn elk verdeeld in 32 blokken bladeren, samen goed voor 18.656 van de 21.463 blokken.

- **Van ver is een plant één stuk:** een zestiende van zijn bladeren, om de beurt uit elk blok, dus uit de hele kroon. Dat gebeurt pas als vier keer zo grote
  bladeren op die afstand nog niet opvallen.
- **De lijsten zijn zo lang als nodig.** Is er toch een grens (het aantal driehoeken per beeld), dan worden alle bladeren iets groter en minder in getal. Er valt
  geen plant meer weg.
- **Dichtbij gaat voor.** De lijst begint bij de bladeren die het grootst in beeld zijn.

Geteld op tien standpunten: eerst vielen er tot 6.022 blokken weg in beeld en tot 19.263 in de schaduw, nu nergens een. Een boom heeft nu van 22, 45 en 90 m
dezelfde kleur als met alle bladeren getekend. Op de computer kost het op de twee drukste plekken 3 ms per beeld meer, omdat de struiken er nu echt
staan; op telefoonformaat is het gelijk of sneller.

### Laden en vliegen

Nagespeeld op telefoonformaat, met een verbinding van 3 MB per seconde en 60 ms vertraging.

- **De plek van aankomst eerst.** Tijdens een vlucht telt al mee wat je aan het eind ziet. Wat alleen onderweg voorbijkomt telt minder zwaar.
- **Hoogstens een seconde vooruit.** De kijker meet hoe snel de verbinding is, en vraagt niet meer dan daar in een seconde doorheen past. Anders sluit wat je
  nu nodig hebt achter in de rij aan.
- **Vorm voor scherpte.** Scherpe texturen en beplanting wachten zolang er nog grote stukken van de vorm ontbreken.
- **Door de deuren.** Van het plein naar het perron vloog de camera dwars door de muren. Hij gaat nu door de deuren naast de loketten, en kijkt waar hij heen gaat.
- **Scherp aan de andere kant van de deur.** Wat achter de gevel staat krijgt grovere texturen en vormen, want je ziet er maar een stukje van. Dat gold ook met je neus voor een open deur.
  Nu loopt het af met de afstand: op 3 m van de gevel is het gelijk aan de kant waar je staat.
- **De laadbalk** stond na een derde van de tijd op 90 procent. Hij loopt nu mee met wat er is opgehaald.

Stukken van de vorm die nog ontbreken en groter zijn dan 25 beeldpunten, na een tik op een plek:

| | 4 s | 6 s | 8 s | 10 s |
|---|---|---|---|---|
| De hal, eerst | 73 | 59 | 24 | 2 |
| De hal, nu | 52 | 17 | 0 | 0 |
| Perron, eerst | 60 | 40 | 17 | 0 |
| Perron, nu | 28 | 0 | 0 | 0 |

### Lopen

Nagespeeld met de botsingen van het model zelf: vanaf een willekeurige plek een tik op wat je daar ziet, 7.249 keer.

| Hoe het afloopt | Was (#230) | Nu |
|---|---|---|
| Geen vloer onder je voeten, dus onder het station of ernaast | 160 | 0 |
| Op een andere hoogte dan waar de ring stond | 717 | 0 |
| Onderweg door een muur | 146 | 14 |
| Het oog dichter dan 11 cm bij een muur, deur of ruit | 294 | 1 |

- **Een tik rekent eerst de hele looplijn uit** (`baan()` in `lopen.js`): elke 20 cm hoe hoog de vloer is en of er een muur staat. Eerst keek hij alleen
  rechtuit vanaf de plek waar je stond. Ging de lijn over een trapgat, dan viel je erin en kwam je er niet meer uit.
- **De houten plateaus van de twee bagageliften** telden niet als vloer. Je zag ze liggen en zakte erdoorheen. Alleen steen telde mee, omdat je anders op
  banken en balies klimt; `overpad` telt nu ook.
- **Langs het loket** wipte de camera tot 1,2 m omhoog, over de balie, en weer terug: bij 250 van de 3.141 wandelingen in en om de hal. Over iets laags heen
  blijven je ogen nu op hun hoogte.
- **Vanuit de lucht** (Van boven) viel je na een tik recht naar beneden en gleed je daarna over de grond, door de huizen heen. Nu vlieg je recht naar de plek toe.
- Met de toetsen: van 9.000 keer stilstaan was het oog 306 keer te dicht bij een vlak, nu 16.
- Langs de rand van de helling liepen 6.000 wandelaars en zijn 3.801 tikken gedaan: niemand komt beneden uit.
- **Wie vlak voor de voordeur staat, staat buiten.** De hal telde door tot ruim drie meter voor de gevel. Daardoor werd de gevel 2,5 keer zo grof getekend
  terwijl je er met je neus bovenop stond, en vloog de camera vanaf daar door de muur in plaats van door de deur.

`node gereedschap/loopproef.mjs <map met delen>` loopt deze wandelingen in enkele seconden na, en stopt met een fout als iemand zonder vloer eindigt.

### Flikkeren gemeten

De oude meting liet de camera een millimeter trillen. Die zag geen verschil tussen flikkeren en gewoon bewegen. Nu loopt de camera een stukje, en
elk beeld wordt vergeleken met het vorige op de plek waar dat punt toen was. Wat dan nog verspringt is flikkeren. Percentage van het beeld dat met meer
dan 10 van de 255 verspringt:

| Plek | telefoon was | telefoon nu | stil | computer was | computer nu | stil |
|---|---|---|---|---|---|---|
| Perron, langs de gevel | 1,63 | 0,02 | 0,01 | 1,06 | 0,04 | 0,08 |
| Perron, schuin | 1,27 | 0,09 | 0,32 | 2,37 | 0,17 | 0,23 |
| Onder de kap | 0,65 | 0,20 | 0,42 | 2,15 | 0,74 | 0,77 |
| Plein | 0,03 | 0,01 | 0,46 | 0,12 | 0,04 | 0,34 |
| Plein, links | 1,03 | 0,18 | 0,27 | 0,91 | 0,16 | 0,18 |
| Torens | 0,13 | 0,06 | 0,28 | 0,24 | 0,08 | 0,71 |
| Hal | 1,56 | 2,41 | 3,29 | 1,30 | 1,55 | 1,83 |
| Tunnel | 1,06 | 0,08 | 0,07 | 0,44 | 0,05 | 0,09 |
| Bomen | 3,29 | 2,12 | 2,61 | 1,04 | 0,60 | 0,77 |

De kolom "stil" is de ondergrens van de meting: hetzelfde stukje lopen, maar met elk beeld helemaal uitgerekend. Zo'n beeld flikkert niet, en toch verspringt er iets, want
door de ramen van de hal en tussen de takken schuift buiten langs wat dichtbij staat. Op bijna elke plek zit de kijker nu op of onder die ondergrens. Het getal voor de
hal ligt hoger dan bij #230, maar ook daar onder de ondergrens: door de ruiten, die nu helder zijn, zie je meer van buiten langsschuiven. Een strook van één beeldlijn, beeld na beeld onder elkaar, laat
hetzelfde zien: gespikkelde strepen in de oude versie, gladde lijnen in de nieuwe.

Twee proeven hielpen niet genoeg en zijn er weer uit. Het lood in de ramen op zijn eigen diepte tekenen scheelde in de hal op een telefoon 2,41 tegen 2,29 procent, voor een extra
tekenronde. Fijn reliëf laten meetellen als ruwheid gaf 0,83 tegen 0,80 procent bij de loketten, en maakte de lak dof en grijs.

Meer vorige beelden op elkaar stapelen tijdens het lopen hielp niet: dan wordt het beeld waziger, en springt het niet minder.

### Scherpte tijdens het lopen, op de computer

Terwijl je beweegt tekent de kijker het beeld kleiner als dat nodig is voor 60 beelden per seconde. Sta je stil, dan is het beeld weer helemaal scherp. In het vaste rondje
is dat in een venster van 1920 bij 1080 gemiddeld 97 tot 99 procent van de volle maat, net als bij #230. In een groter venster, 2434 bij 1520, is het 80 procent; daar was
het 93, met minder in beeld (kamers, struiken, spiegelende ruiten). Van de 13 ms per beeld hangt daar maar een derde van de maat af, dus een klein beetje extra werk kost
veel scherpte.

Drie proeven in dat grote venster leverden niets op, elk twee keer gemeten: dichter naar de grens van 16,7 ms gaan (80 en 81 procent, tegen 81 en 79 nu), ook grovere vormen naar de kleinere maat
(71 en 79), en ook grotere bladeren (75 en 84). De verschillen zijn even groot als die tussen twee keer meten. Er is niets van overgenomen.

### Gemeten

**Een vast rondje** van een halve minuut langs negen standpunten, op dezelfde Mac, met de definitieve gegevens:

| | Telefoon, 780 × 1688: #230 | nu | Computer, 1920 × 1080: #230 | nu |
|---|---|---|---|---|
| Beelden per seconde, gemiddeld | 60 | 60 | 60 | 60 |
| Beelden per seconde, traagste 5% | 54 | 55 | 54 | 52 tot 54 |
| Videokaart per beeld | 6,8 ms | 7,1 ms | 8,4 ms | 9,9 ms |
| Scherpte | 97% | 99% | 99% | 97 tot 99% |
| Geheugen voor vorm en texturen, op het eind | 241 MB | 239 MB | 523 MB | 533 MB |

In een venster van 2434 bij 1520 is het ook 60 beelden per seconde (traagste 5%: 55), met 13,0 ms per beeld en 80 procent scherpte.

**Laden** over een nagebootste verbinding, met een lege cache:

| | Telefoon, 100 Mbit/s: #230 | nu | Computer, 50 Mbit/s: #230 | nu |
|---|---|---|---|---|
| Eerste beeld | 2,2 s | 2,8 s | 3,8 s | 5,2 s |
| Zo fijn als het op die plek hoort | 8,5 s | 9,3 s | 16 s | 19,7 s |

Het laden duurt dus langer. Er is meer op te halen:

| | #230 | nu |
|---|---|---|
| Blokjes, over alle niveaus | 61.411 | 149.357 |
| Pagina's van 128 kB | 2.012 | 3.482 |
| Vorm op te halen, het hele model | 124 MB | 214 MB |
| Texturen voor het eerste beeld | 7 MB | 10,5 MB |
| Texturen, de scherpe versies | 59 MB | 120 MB |

Een bezoeker haalt alleen op wat hij ziet. Op telefoonformaat is na het hele rondje 345 MB binnengekomen, waarvan 64 MB voor de tweede keer: het geheugen van een
telefoon houdt niet alles tegelijk vast.

### Getoetst

- **Controleronde.** 40 plekken in en om het station, elk tot het beeld stilstaat: geen meldingen van de videokaart, niets wat blijft laden, alle texturen in
  de maat die ze op die plek nodig hebben. Op telefoonformaat en op computerformaat, samen tachtig beelden.
- **Blender naast de kijker**, op vijftien standpunten, per blokje in stops (zie "Het licht").
- **Openingen in de muren van de hal**: 27 standpunten met en zonder het overslaan van wat erachter ligt. Er valt nergens iets weg.
- **Lopen.** Duizenden wandelingen nagespeeld met `loopproef.mjs` (zie "Lopen").
- **Kijklijnen.** Door geen raam van de vleugels en de hoekgebouwen kom je nog aan de andere kant van het gebouw uit. Vanaf het perron gaat door de
  glazen deuren van de hal nog 0,06 tot 0,75 procent van de kijklijnen naar het plein: dat is echt glas, met de hal ertussen.
- **Archieffoto's.** De beelden op de standpunten van HUA 154648 (perron) en RAN F65730 (hal) liggen naast de foto in de pull request.
- **De gewone bouw** loopt nog zonder fout, met detail 1 en met het interieur erbij. Met gewoon detail zijn het 5,5 miljoen driehoeken in ruim twee minuten.

### Wat onderweg misging

- **Een vergelijking die niet alles mat.** De eerste toets van het licht keek naar gemiddelden rondom vier plekken. Die klopten, terwijl de onderkant van het
  lage dak drie keer te licht was en de vloer iets te donker. Pas het verschil per beeldpunt liet dat zien.
- **Overhaast oordelen over het donkere dak.** Eerst wees alles naar het licht op de hoekpunten, daarna naar vuil dat dubbel zou tellen. Pas een
  berekening van Cycles op precies dezelfde vormen liet zien dat het matglas de oorzaak was. Dat is nu de vaste toets.
- **Een storing van de videokaart** tijdens een eerdere bouw. Blender ging gewoon door, maar de kleur van de halvloer kwam geheel zwart uit de bak en er stond
  geen fout in het log. De bouw kijkt nu of een gebakken kleur niet leeg is, en probeert het tot drie keer opnieuw. Het lichtprogramma herhaalt een
  opdracht die mislukt.
- **Een telefoon die kon vastlopen.** Paste de lijst met schaduwen niet, dan zocht de kijker steeds een slag grover. Van blokjes zonder grover niveau werd hij
  daar nooit kleiner van, en dan stopte het zoeken niet meer. Gevonden bij het nalezen, voor het online ging. Zo'n blokje valt nu weg als het kleiner is
  dan een beeldpunt, de lijst is altijd lang genoeg voor alle vaste blokjes samen, en na zestig keer proberen houdt het op.
- **Een heel materiaal naar voren halen.** Zo loste ik eerst het flikkeren op waar twee vlakken samenvallen. Elders lag er bewust iets een millimeter
  bovenop, en dat verdween erachter: de rode stenen in de bogen boven de perronramen, de voegen op de ronde hoekstenen, het profiel van de kroonlijst. Samen 72 m².
  De voorrang geldt nu per stukje vlak, alleen waar twee vlakken echt samenvallen (19 m²), en wat daar bovenop ligt gaat mee. Er verdwijnt nog 0,04 m².
- **Een grens die niets meldt.** De beplanting paste niet meer in de lijst van de kijker, en dat was alleen aan het beeld te zien. De kijker
  telt het nu (`bladWeg` in `stand()`), en de controleronde kijkt of dat nul is.
- **Een toets die het vertrek bekeek en niet de aankomst.** Mijn proef met het lopen keek waar een tik je naartoe stuurt. Of je daar ook aankomt, speelde hij
  niet na. Een onafhankelijke lezer deed dat wel: van de 130 tikken vanaf het standpunt Perron eindigden er 21 onder de vloer. De proef loopt nu elke
  wandeling helemaal uit.
- **Opnieuw vragen zonder einde.** Staat er een nieuwe versie online terwijl iemand de pagina open heeft, dan zijn de stukken van de vorm niet meer uit te
  pakken. De kijker vroeg ze dan meteen opnieuw, tot 146 MB in een minuut. Ook dat vond de lezer. Hij wacht nu steeds langer voor hij een kapot stuk weer
  vraagt, en ziet hij een andere versie, dan laadt hij de pagina opnieuw.
- **Vaste plekken in de code.** Waar de hal ophoudt stond als getal in de shader. Met de nieuwe hoofdmaten (#195) schoof de gevel een halve meter op, en schuin
  gezien zouden de deuren aan het plein te licht en glanzend zijn geworden. Een onafhankelijke lezer vond het voor er een beeld van was. Het inpakken meet
  die plek nu in het model (`deur_z` in `inhoud.json`).
- **Draai geen kijker terwijl Blender of het lichtprogramma op de videokaart rekent.** Dat gaf de storing.

### Nog open

- **De gewone kijker** (de openbare demo) verandert pas na een nieuwe bak. Wat hij dan vanzelf meekrijgt: alle stoffen met hun volle reliëf, hetzelfde
  hout op de deuren, de baksteen van de gevel in de hal, en een gewone lichtkaart voor het eikenhout (`_beeld_past`). Wat er nog aan moet gebeuren:
  de kamers staan er uit (`[kamers] aan`), het glas in lood van de hal staat er dubbel in, `kijker.js` vermenigvuldigt de ruwheid nog met 1,6 (in `patch`), en vlakken met alleen
  een voorkant hebben er geen achterkant.
- **Tikken vlak voor een muur** gaat in de gewone kijker nog net zo mis als hier eerst: `tik()` in `kijker.js` houdt alleen afstand van een muur op de weg
  ernaartoe, niet van een muur vlak achter de aangetikte plek. Gezien in de code, niet nagespeeld.
- **De vorm van de gewone kijker** wordt nog afgerond door Draco. Vlakken die 1 tot 5 mm voor elkaar liggen vallen daar samen.
- **De helling bij het machinegebouw in de gewone kijker.** Het webmodel zit daar met 0,64 van 0,65 miljoen driehoeken en 51,9 van 52 miljoen texels aan zijn
  grens. Voor de telefoon vraagt de helling een lichter hek en lichtere beplanting.
- **Alleen op deze Mac getoetst.** Hoe lang een telefoon het volhoudt, ook met een warme telefoon, kan alleen op een echte telefoon blijken.
- **De inrichting van de kamers** is een aanname. Een uitgewerkte kamer komt in de plaats van een regel in `[[kamers.kamer]]`.

### Zelf maken

```
gereedschap/volledig.sh <commit>     # bouw, achterkanten, licht en indeling; stopt hij onderweg, geef dan dezelfde opdracht nog eens
```

De uitvoer staat in `cache/volledig/<commit>/`, de data voor de pagina in de map `delen` daarin. Op de Mac mini M1 kost het bijna anderhalf uur, waarvan
het licht 46 minuten. Er is 3 GB schijf nodig. Het licht vraagt `swiftc` (Command Line Tools van Apple) en een videokaart met Metal die stralen
kan volgen. Publiceren doet de opdracht niet.

## 26 december 2026: het volledige model online, met de film ervoor (#240, Claude Opus 5.6)

Tim koos voorlopig voor GitHub Pages; een andere hosting komt later. Eerst speelt de film, en in die minuut laadt het hele model op de
achtergrond, zo volledig mogelijk. Het staat op `/proef-volledig/`. Het bekende adres `/proef/` stuurt een browser die het aankan
daarheen.

### Hoe het werkt

- **Losse bestanden.** De data van 400 MB is geknipt in ruim 860 bestanden van hoogstens 8,6 MB (`delen_site.mjs`). Safari bewaart niets boven 10 MB, en
  een webserver die geen stukken uit een bestand geeft kan het nu ook aan.
- **Eerst de plek waar je begint**, alle kanten op, dan de andere standpunten in de volgorde van de rij bovenaan, dan de rest (`vooruit.js`). Een computer zet
  alles meteen op de videokaart: 456 MB vorm en 342 MB textuur. Een telefoon heeft daar geen geheugen voor. Die haalt 290 MB naar de voorraad van de browser,
  op de schijf, en pakt er steeds uit wat hij nodig heeft.
- **De film gaat voor.** Chrome haalt van een video maar 10 tot 30 seconden vooruit binnen. Het model laadt door zolang er vier seconden film klaarligt; hoe trager
  de verbinding, hoe meer, tot twaalf seconden.
  Hoeveel er tegelijk gevraagd wordt, volgt de gemeten snelheid: 3 tot 24 bestanden.
- **Op mobiel internet of met databesparing** laadt Chrome op Android alleen wat je ziet. Safari vertelt een pagina niets over de verbinding, dus een iPhone
  haalt altijd alles op.
- **Niet klaar als de film stopt?** Dan wacht de laatste foto hoogstens vier seconden, als er geen gaten meer in beeld zijn. De rest komt daarna.
- **Valt het internet weg?** Dan staat er "Geen verbinding", en gaat het laden vanzelf verder zodra het kan. Pas als dat zeker vijf minuten niet lukt, komt er een
  knop om het opnieuw te proberen.
- **Uitwegen.** Zonder WebGPU ga je naar de gewone kijker. Loopt een telefoon vast, dan begint de pagina de volgende keer zuiniger. Loopt hij dan weer vast,
  dan krijgt hij een dag lang de gewone kijker. Zelf kiezen kan met `/proef/?gewoon`.

### De foto precies op het model

- **De camera van de film rekende met de oude hoogte.** `camera.py` las `gebouw.toml` zonder de omrekening naar de gebouwde maten (#195). De nok en het torentje
  kwamen daardoor een procent te laag uit. Nu leest hij dezelfde maten als `bouw.py`. De voorgevel ligt nog gemiddeld 0,45 procent van de fotobreedte
  naast GN8177; dat was 1,08 procent. De fotograaf staat op 1,28 m hoogte in plaats van 0,74 m.
- De film zelf hoefde niet over. De plek van de camera staat in `gegevens.js`, los van de video.
- De gewone kijker heeft nog het model van voor de nieuwe hoogte. Daar hoort de oude camera bij, en die staat er ook nog.

### Gemeten

**Op het echte adres**, vanaf de Mac mini, met een lege voorraad, twee ritten per formaat:

| | Telefoonformaat | Computer |
|---|---|---|
| Alles binnen na | 16 en 35 s | 17 en 22 s |
| Opgehaald | 288 MB | 370 MB |
| Verzoeken, en weigeringen van GitHub | 673, 0 | 887, 0 |
| Gemiste filmbeelden | 0 van 3.122 | 1 van 575, in de eerste tien seconden |
| Overgang begint na | 55 en 56 s | 56 s |

Dit was met de tweede versie van de film. Met de derde, die 83 seconden duurt, haalt een telefoonformaat 294 MB op en een computer 383 MB. GitHub weigerde weer niets, en de
overgang begint na 83 seconden.

Bij de rit van 35 seconden gaf GitHub 11 MB per seconde, bij de andere 27 tot 37. Bij een derde rit op telefoonformaat haperde GitHub op één bestand, en was na
een minuut nog niet alles binnen. Dat is daarna hersteld (zie "Wat onderweg misging").

**Over een nagebootste verbinding:**

| | Alles binnen na | De film |
|---|---|---|
| Telefoonformaat, 50 Mbit/s | 49,8 s | loopt nergens achter |
| Computer, 10 Mbit/s | niet binnen de film: 733 van de 3.482 delen kwamen erna | loopt nergens achter; geen gaten bij de overgang |

**Een tweede bezoek** komt uit de voorraad van de browser: het model staat er na 2,7 s (computer) en 3,4 s (telefoonformaat). In de motor van Safari werden
nog 2 bestanden opgehaald, samen 16 kB. Dat lukt alleen als het toestel genoeg vrije ruimte heeft: met een voorraad van 75 MB kwam bijna alles opnieuw.

**Rondlopen met alles geladen**, het vaste rondje van een halve minuut:

| | Telefoon, 402 × 874 (3×) | Computer, 1440 × 900 (2×) |
|---|---|---|
| Beelden per seconde, gemiddeld en traagste 5% | 60 en 60 | 60 en 56 |
| Scherpte | 99% | 88% |
| Driehoeken, hoogste | 1,09 miljoen | 2,90 miljoen |

**Geheugen** in de motor van Safari, op telefoonformaat: 0,6 tot 0,67 GB, met een piek van 0,72 GB op 50 Mbit/s en 0,95 GB op volle snelheid. De film maakt daarin
geen verschil.

### Getoetst

- De hele film met de overgang, liggend en staand, in de motoren van Chrome en Safari (WebKit op macOS 27.3).
- De telefoon draaien tijdens de film en midden in de overgang. Overslaan. De film nog eens bekijken via de i. Minder beweging. Een telefoon in de spaarstand,
  die een film niet uit zichzelf start.
- Op het echte adres: het bekende adres met telefoon en computer, `?gewoon`, een browser zonder WebGPU, een toestel dat eerder vastliep, en de twee oude pagina's.
- Een server die weigert boven 120 verzoeken per tien seconden: de kijker is dan even stil en gaat daarna verder. Er blijft niets weg: alles is binnen na 78 s
  (telefoonformaat) en 89 s (computer).
- Een server die hapert: een 503 op één databestand, op een script, op het stijlblad, en willekeurig op 5 procent van de bestanden. Alles komt binnen. Blijft een
  script weg, dan staat er "Het laden is mislukt" met een knop om het opnieuw te proberen.
- `loopproef.mjs`: dezelfde uitkomst als `main`.
- Een verbinding die helemaal wegvalt: 41 seconden lang in het begin, 38 seconden terwijl de rest laadt, en 96 seconden, tot na de film. Alles komt daarna binnen, zonder de
  pagina opnieuw te laden.
- Een server die 36 seconden wegblijft terwijl de film nog binnenkomt. Verbreekt hij de verbinding, dan staat na de laatste klaarliggende film het laatste beeld er, met "Geen
  verbinding", en gaat het laden daarna door. Zwijgt hij alleen, dan staat de film stil en speelt hij daarna vanzelf verder.
- Een storing en daarna weigeringen: 25 seconden weg en dan 3 seconden een 429 of een 503, 40 seconden weg midden in het laden en dan 15 seconden weigeren, en twee storingen
  achter elkaar. Ook 25 seconden weigeren vanaf het eerste bestand, en een verbinding die van elke 9 seconden er 3 wegvalt. Het model komt elke keer in beeld en het laden gaat door.
- De derde versie van de film op een trage verbinding, telefoonformaat, met een server die eerlijk verdeelt:

  | Verbinding | De film loopt achter, eerst | Nu | Het model is klaar om te bekijken na |
  |---|---|---|---|
  | 6 Mbit/s | niet | niet | 54 s |
  | 3 Mbit/s | 3 s | niet | 107 s |
  | 2 Mbit/s | 35 s | 1 s | 161 s |

### Wat onderweg misging

- **Het model stond te laag achter de foto.** De overgang gaf de kanteling en de verschuiving van de foto niet door aan de motor.
- **Wachten tot de hele film binnen was** kostte tot 12 seconden. Chrome haalt een video nooit helemaal vooruit binnen. Nu telt wat er klaarligt.
- **Doorvragen na een weigering.** De nagebootste server moest 510 keer weigeren. Nu houdt de kijker zich even stil: 59 tot 99 keer.
- **Een hapering van GitHub.** Bij één rit gaf GitHub op één bestand een 503. De kijker haalde het alsnog op, maar deed daarna het hele bezoek rustig aan. De tweede
  poging kreeg de 503 bovendien terug uit de voorraad van de browser. En was het een script geweest, dan was de pagina op "Laden" blijven staan. Nu wacht alleen
  dat ene bestand, en laadt de pagina zichzelf zo nodig één keer opnieuw. Een nagebootste 503 kost nog ruim een seconde.
- **Blauwe ramen bij grijs weer.** Glas bleef de blauwe lucht spiegelen als het bewolkt was, het duidelijkst in de topgevel. Steen, dak en hout deden dat al goed.
- **Vensters en rozet als melkglas.** De vensters van de hal lichtten in de overgang op, en Tim zag dat ook de rozet te licht was. Op GN8177, F65727 en F33007 is al dit
  glas van buiten ongeveer zo donker als de baksteen, en van binnen valt er licht door (F33161). Er waren vijf oorzaken, en het herstel zit in de functie `glas`; met het glas doorzichtig kwam er een zesde tevoorschijn:
  - Lood en ruitjes werden verkeerd bij elkaar opgeteld (uit de ronde van #232). Nu is alleen het lood dof. Van buiten geeft dat lichte lijnen op donkere ruitjes, zoals op GN11218.
  - De binnenruit van de rozet stond ingesteld als melkglas. Dat was een aanname, en de foto's spreken haar tegen.
  - In de rozet zitten twee ruiten achter elkaar, die van de gevel en die van de hal. In het echt is het er één, dus de kijker tekent alleen die van de gevel.
  - De rozet kreeg het loodpatroon van de vensters. Op F65727 en F33161 zit er gewoon glas tussen de spaken.
  - Bij grijs weer spiegelden alle ruiten nog de felle wolken van een zonnige dag. Nu hoogstens een geheel bewolkte hemel.
  - Ook de wijzerplaat staat er in het model twee keer: aan de gevel en, 7 cm erachter, aan de kant van de hal. Van buiten zag je door het glas een tweede ster, met witte strepen
    waar de zon op het ijzer glinstert; van binnen stond er een blauwe achter de zwarte. De kijker tekent nu alleen de plaat aan de kant waar je staat (`PLAAT` in `shaders.js`).

  | Grijstint ten opzichte van de baksteen ernaast (0 tot 255) | Foto GN8177 | Voor het herstel | Nu |
  |---|---|---|---|
  | Rozet | -6 | +67 | +5 |
  | Hoge vensters | +18 | +83 | +22 |

  Dezelfde binnenruiten zitten in de deuren van de wachtkamer derde klasse. Van het perron af waren die half wit; nu zie je de gordijnen erachter. Van binnen blijven ze licht,
  zoals op F33162: in het model staan de binnendeuren niet recht achter de buitendeuren (zie 0.1.9), dus door helder glas keek je tegen baksteen aan. In de gewone kijker was de rozet
  in de zon ook wit; dat is met één regel in `kijker.js` hersteld. De plaats van de rozet en van de wachtkamer staat als vast getal in `shaders.js`. Verschuift de gevel, dan
  moeten die mee: zie de regel bij `dekkers` in `instellingen.toml`.
- **Groenblauwe muren bij bewolkt weer.** In de wachtkamer derde klasse en naast de vensters van de hal werden witte muren groenblauw. Het licht is opgeslagen als één kleur,
  met het aandeel weerkaatst zonlicht erbij, en de kleur van dat zonlicht is een gemiddelde per onderdeel. Waar bijna al het licht van de zon komt, bleef na aftrek vooral de
  fout in dat gemiddelde over. Hoe meer zon, hoe meer het hemellicht nu de kleur krijgt die het gemiddeld heeft (`splits` in `shaders.js`). Nagerekend met een korte ronde van
  het lichtprogramma over 18 onderdelen: de kleur zit er gemiddeld nog 2 procent naast, eerst 6, en op de slechtste plekken (één op de twintig) 6 procent, eerst 24. De data blijft
  gelijk en bij zon verandert er niets zichtbaars: geen beeldpunt scheelt meer dan 12 van de 255.
- **Opgeven zonder internet.** Viel de verbinding in het begin langer dan zeven tellen weg, dan stond er "Het laden is mislukt", ook als het internet daarna terugkwam en de
  film nog liep. Onderweg met een telefoon gebeurt dat zo. Nu telt een poging niet mee als de verbinding wegviel: als een bestand halverwege afbreekt, of als er geen antwoord
  komt en er ook niets anders binnenkomt. De eerste versie van dat herstel telde ze nog wel mee voor de grens bij een weigering. De review-agent vond dat de eerste 429 of 503
  na een storing het laden dan alsnog afbrak.
- **De film stokte op een trage verbinding.** Om de vijf tellen begon er toch een nieuw bestand, ook als er bijna geen film meer klaarlag. Nu gebeurt dat pas als er vijf
  tellen niets liep.
- **Een grijs vlak achter het station.** Van boven kijk je over de rand van het model heen, en in het luchtbeeld van Blender is alles onder de horizon één grijs. De review-agent
  zag dat. Nu ligt daar land in de ochtendnevel, in de kleur van de lucht vlak boven de horizon (`VERTE` in `shaders.js`, `nevel` in `motor.js`). Het is geen weergave van
  wat er lag. Van boven is ook iets hoger gericht, zodat er lucht te zien is. De gewone kijker heeft het grijze vlak nog.
- **Een klein verschil dat ik eerst over het hoofd zag.** Op een klein beeld leek de foto goed te liggen. Pas op 1600 beeldpunten breed was te zien dat de nok een
  procent te laag zat.

### Nog open

- **Niet op een echte telefoon gemeten.** Dat kan alleen Tim.
- **100 GB verkeer per maand** is waar GitHub Pages voor bedoeld is: ongeveer 300 eerste bezoeken. Voor meer bezoekers is de andere hosting nodig.

### Online zetten

```
THREE_DELEN=<cache/volledig/<commit>/delen> THREE_SITE=<map> THREE_FILM=1 node gereedschap/delen.mjs site
THREE_BRON=<map>/volledig THREE_FILM=1 gereedschap/publiceer.sh "<bericht>" proef-volledig
gereedschap/publiceer.sh "<bericht>" proef alleen-doorsturen     # eenmalig, of als proef/ is vervangen zonder het stukje dat doorstuurt
```

De eerste keer uploaden van 400 MB duurde 43 seconden, en het opbouwen bij GitHub ruim twee minuten. Is de data gelijk gebleven, dan is opnieuw plaatsen in twaalf
seconden klaar. De site is samen ongeveer 820 MB; GitHub Pages staat 1 GB toe. Een nieuw model vervangt dus het oude, het kan er niet naast. Teruggaan: haal het
stukje tussen `doorsturen: begin` en `doorsturen: eind` uit `proef/index.html` op `gh-pages`.

De versie met de nevel en het laden bij een trage of weggevallen verbinding staat online sinds 26 december 2026, 13.40 uur: `gh-pages` 7c1ca528, gebouwd uit
`main` ea433e5d. Teruggaan: 2240ee9d.

## 26 december 2026: de film met alle jaren, een tijdlijn en de architect (#236, Claude Opus 5.6)

Tim bekeek de tweede versie samen met iemand anders. Het einde en de klok vonden ze goed. Tussen de jaren was hij te traag, en de beweging uit de
eerste versie misten ze. Deze derde versie neemt van allebei het beste over, en vertelt iets meer. Het verhaal, de regie en alle bronnen staan in
[film/LEESMIJ.md](film/LEESMIJ.md).

### Wat Tim zei, en wat er nu gebeurt

| Opmerking | Nu |
|---|---|
| Het schakelen tussen de jaren duurt te lang; de animaties van de eerste versie waren leuker | De foto's vallen weer op hun plek, en het grote jaartal achter het station rolt snel door |
| Rustig beginnen, dan sneller, dan vertragen naar 1954 | De eerste foto staat 1,4 tel, halverwege is dat 0,7, en naar 1954 loopt het op tot 1. Daarna gaat het iets vlotter door naar 1944 |
| Even stilstaan bij het gebouw van nu | 1954 staat drie tellen stil, en de tijdlijn zoomt in: "Het station van nu is van 1954." |
| Elk jaar voorbij laten komen, zonder grote sprongen | Het jaartal telt elk jaar mee. Van nu tot 1954 zijn er 23 foto's in plaats van 6. De grootste stap is elf jaar |
| Een tijdlijn onderin, niet te klein | Een spoorlijn met elk jaar erop, die meeloopt met het jaartal. 1894, 1944, 1954 en nu hebben een stip. Aan het eind past de hele lijn in beeld: het oude station van 1894 tot 1944, het station van nu vanaf 1954 |
| Eén logische vraag die de reis in gang zet, en een hint wat er wacht | "Zo kennen we het nu." "Maar zag het er altijd zo uit?" "In 1894 noemde een krant het station een paleis." |
| Elke periode een eigen stijl | Kleuren, cijfers en patroon horen bij de tijd van de foto, ook voor de jaren van 1900 tot 1935 |
| Vertel wie het heeft gemaakt, maar houd het klein | Na de ruïne staat het station van 1894 er weer. "De architect was Cornelis Peters." "Zijn leermeester ontwierp Amsterdam Centraal." Zes tellen samen |
| Daarna snel vooruit tot vlak voor het bombardement | Negen foto's van 1900 tot 1935 in zes tellen, en dan 1940 |
| Controleer of het klopt | Nagezocht in kranten uit 1892, 1894, 1940 en 1954. Zie hieronder |

### Nagezocht

- **Het paleis is een citaat.** Het Algemeen Handelsblad schreef op 8 augustus 1894 over "dit paleis". De belofte in de film is dus niet van ons.
- **Het station ging open op 8 juli 1894**, niet in 1892. In 1892 begon de bouw.
- **Peters is niet de architect van de Bijenkorf.** Hij tekende het postkantoor in Amsterdam dat nu Magna Plaza heet. Zijn leermeester Pierre Cuypers
  ontwierp Amsterdam Centraal, samen met Dolf van Gendt.
- **Het hoofdgebouw brandde uit in september 1944**, volgens twee kranten uit 1954. Jongere bronnen noemen oktober. De film zegt "later dat jaar".
- **De laatste foto (GN8177) is van het voorjaar van 1940.** Het archief dateert hem omstreeks 1930. De witte zuil op het plein is de verkeerszuil van
  Charles Estourgie voor het Spoorwegfeest, en die beschrijven de kranten van eind maart 1940. Tot nu toe was 1940 een afleiding.
- **"Alleen in zwart-wit" klopte niet.** Er zijn ingekleurde ansichtkaarten van het oude station. De zin is nu: "Tot nu toe kende je het alleen van oude
  foto's."
- **Eén foto had een verkeerd jaar.** Op Wikimedia Commons staat bij C2007 een opnamedatum in 2018, maar hij is geüpload in 2007.

### Keuzes

- **Elke beweging betekent één ding.** Vallen is een ander jaar, erin is naar 13.28 uur, naar links is 1944 en 1945, omhoog is het station dat er weer
  staat. De lijn onderin is de tijd.
- **Peters staat niet op de tijdlijn, en Amsterdam ook niet.** Amsterdam Centraal is vijf jaar ouder dan het station in Nijmegen. De lijn trekt daar even
  weg, zodat er geen verkeerd jaar onder staat.
- **De ruïne, het nieuwe station en de laatste foto liggen precies op elkaar.** Ze zijn van bijna dezelfde plek genomen. `voorgevel.py` rekent uit hoe.
- **Het jaartal blijft 1940 terwijl de foto het model wordt.** In de vorige versies sprong het daar nog naar 1939, want het verhaal telde terug. Nu loopt de
  tijd er vooruit, en dan leest die sprong als een fout. Dat het model 1935 tot 1939 toont, staat in het blad achter de i.
- **De stand van het laden staat nu bovenin.** Onderin is voor de tijdlijn. Staand staat hij boven het beeld, liggend in de hoeken ernaast.
- **Wie de film overslaat, begint meteen met het laden van het model.** Eerst wachtte de pagina tot de film binnen was, ook als er niemand meer keek.
- **Wie bij de laatste zin al rondkijkt, is die zin sneller kwijt.** Een tik telt nu vanaf het moment dat de zin verschijnt, en niet pas als het model
  helemaal in kleur staat. De zin blijft dan nog ruim twee tellen staan.
- **Het laatste beeld van de film is het vangnet.** In één van de ritten in WebKit stond er aan het eind een jaartal zonder station: het werkgeheugen van
  de Mac zat vol, en het uitpakken van de foto bleef hangen. Op een telefoon kan dat ook. Nu blijft in dat geval het laatste filmbeeld staan, dat er precies
  zo uitziet, en gaat dat over in het model.
- **Wie de tweede versie al zag, krijgt deze één keer helemaal.**

### Gemeten

| | Uitkomst |
|---|---|
| Lengte | 82,6 s, 60 beelden per seconde |
| Grootte | liggend 13,3 MB, staand 11,4 MB (de tweede versie: 6,6 en 5,8 MB) |
| Verbinding die hem bijhoudt | liggend vanaf 1,9 Mbit/s, staand vanaf 1,3 Mbit/s |
| Traag, gewone kijker (nagespeeld) | staand bij 4, 3 en 2 Mbit/s: de film begint na 0,2, 0,4 en 2,0 s en loopt door; liggend bij 3 Mbit/s na 0,3 s |
| Traag, volledig model in WebKit (nagespeeld, staand) | 6 Mbit/s: loopt door, model klaar na 53 s. 3 Mbit/s: één hapering van samen 1,6 s rond 70 s; aan het eind van de film is het model voor een derde binnen |
| Vloeiend in WebKit, op deze Mac | 83 tot 87 van de 100 beelden, en de tweede versie 87. De pagina met het volledige model laadt er intussen naast |

### Getoetst

- **De film:** beide formaten zijn per seconde op vellen bekeken. De controle van HyperFrames geeft geen fouten.
- **In de pagina:** Chromium in 15 vensters, van telefoon tot 2560 breed, op twaalf momenten. Elke zin, elk jaartal en de tijdlijn staan binnen beeld en vrij van de knoppen.
- **De overgang naar het model** op een telefoon (staand, liggend en heel laag), twee tablets, een computer en een heel breed scherm. Ook met tikken, Escape, draaien vóór en tijdens de overgang, minder beweging, en een tweede bezoek.
- **WebKit**, de motor van Safari, op telefoon- en computerformaat, met het volledige model en met de gewone kijker. De film loopt door tot in het model. WebKit laat 83 tot 87 van de 100 beelden zien; bij de tweede versie waren het er 87.
- **Trage verbinding, gewone kijker:** bij 3 en 4 Mbit/s begint de film binnen een halve tel en loopt hij door. Bij 2 Mbit/s begint hij twee tellen later en loopt hij ook door.
- **Trage verbinding, volledig model:** bij 6 Mbit/s loopt de film door. Bij 3 Mbit/s hapert hij één keer anderhalve tel, en is het model aan het eind nog niet binnen. De laatste foto blijft dan staan tot het zover is.
- **Als er iets misgaat:** ontbreekt de film, dan komt meteen het model. Ontbreekt het model, dan komt er een knop om het opnieuw te proberen. Speelt een telefoon in de spaarstand niets uit zichzelf af, dan komt er een startknop. Komt de laatste foto nooit klaar, dan gaat het laatste filmbeeld over in het model, ook als de telefoon op dat moment draait.
- **Niet getoetst:** een echte telefoon.

### Online

Tim keurde deze versie goed op 26 december 2026. Hij staat op twee plekken. Op beide is alleen de film veranderd.

| Map | `gh-pages` | Teruggaan |
|---|---|---|
| `proef-volledig/` | 1f4920b9, gebouwd met 0ae38af7 (één wijzerplaat in de rozet) erin | 7e7e50ee |
| `proef/`, voor browsers die het volledige model niet aankunnen | 2240ee9d, de map zoals hij online stond, met de nieuwe film erin | 1f4920b9 |

- **De gewone kijker heeft een eigen camera.** Het webmodel op `proef/` is van vóór #240. In `film/gegevens.js` staat daar de plek pos [-15.52, -54.05, 0.74],
  yaw -19.61, pitch 10.11, rol -0.27. Met de `film/camera.json` van nu liggen foto en model daar niet op elkaar, tot er een nieuw webmodel staat.
- **"Bijna 800" blijft staan.** Officieel zijn er 773 doden, en waarschijnlijk waren het er meer dan 800. Voorgesteld was "Ongeveer 800". Tim hield de zin
  zoals hij was.

### Nog open

- Van 2020 tot 2024 is geen foto met een open licentie gevonden waarop de toren goed te zien is, en van de jaren negentig maar één (1996). Het jaartal telt die
  jaren wel mee.

## 26 december 2026: motion blur, instelbaar van 0 tot 10 (#246, Claude Opus 5.6)

Tim vroeg om een subtiele motion blur, met een schuif van 0 tot 10. Hij zit in de kijker met het volledige model (`web/volledig/`), in het paneel "Meer". De
gewone kijker heeft hem niet.

### Hoe het werkt

- **De schuif is de sluitertijd van een camera.** Op 10 staat de sluiter 1/48 seconde open, zoals bij film. Op 3, waar hij begint, is dat 1/160 seconde. Het beeld
  waait dus bij 30 beelden per seconde even ver uit als bij 60 of 120.
- **Elk beeldpunt heeft zijn eigen weg.** Die volgt uit de diepte, en uit waar de camera in het vorige beeld stond. Loop je langs een muur, dan waait de muur uit en
  blijft het plein erachter scherp.
- **Wat ervoor langs schiet, waait ook uit over wat erachter staat.** Een klein rekenstapje (`DICHTST`) zoekt per vak van het scherm, 40 over de hoogte, het
  dichtste punt in dat vak en in de acht eromheen. Zo weet een punt op de gevel dat er een paal langskomt.
- **Hij komt pas in de laatste stap,** na het stapelen van de beelden. In het opgebouwde beeld zelf zit hij dus niet.
- **Sta je stil, dan is hij er niet,** en vlak na een sprong naar een andere plek ook niet. Op 0 wordt er niets extra gerekend.
- **Er is een grens.** Langs een veeg wordt hoogstens twaalf keer gelezen, en een veeg is hoogstens 5 procent van de hoogte van het beeld.

### Keuzes

- **Hij begint op 3.** Tim vroeg om iets subtiels. Bij een snelle draai, 89 graden per seconde, is de veeg op telefoonformaat dan 15 beeldpunten lang van de 1714 in de
  hoogte. Op 10 zijn het er 48.
- **Vraagt een toestel om minder beweging, dan begint hij op 0.**
- **De keuze wordt onthouden,** ook 0. `?blur=0` tot en met `?blur=10` achter `/proef-volledig/` gaat voor. Dat is handig om te vergelijken. Achter `/proef/` werkt
  het niet: met een andere instelling dan `?film=` stuurt die pagina niet door.
- **Alleen de beweging van de camera telt.** De wijzers van de klokken draaien te langzaam om een veeg te geven.

### Gemeten

Op een Mac mini M1. Eerst de laatste stap op de videokaart, los gemeten bij draaien, opzij gaan en lopen. Het zoekstapje komt er bij 1 tot en met 10 nog bij.

| Milliseconden per beeld | 0 | 3 | 10 | zoekstapje |
|---|---|---|---|---|
| Telefoonformaat | 0,4 tot 0,5 | 0,8 tot 1,8 | 1,3 | 0,1 |
| Computerformaat, 2434 × 1520 | 1,2 tot 2,4 | 2,4 tot 2,9 | 3,1 tot 3,5 | 0,2 tot 0,4 |

| Beelden per seconde | 0 | 3 | 10 |
|---|---|---|---|
| Telefoonformaat: zeven vluchten, draaien en lopen met de vinger | 60 | 60 | 60 |
| Computerformaat: dezelfde zeven vluchten | 59 en 60 | 58 | 59 |
| Computerformaat: draaien met de muis, vijf tot zeven ritten | 55 tot 60 | 53 tot 60 | 60 |
| Computerformaat: lopen, in dezelfde ritten | 58 tot 60 | 50 tot 60 | 60 |
| Computerformaat: van de film naar het model, drie keer | 59 tot 60 | 59 tot 60 | niet gemeten |

Op computerformaat vielen in vijf van de achttien ritten kort beelden weg: twee keer op 0, drie keer op 3 en nooit op 10. Er is dus geen aanwijzing dat het aan de motion
blur ligt, maar zo weinig ritten sluiten het ook niet uit. Op de Mac draaide intussen ander werk.

### Getoetst

- **Dezelfde beweging op 0, 3 en 10,** steeds vanaf precies dezelfde plek: draaien, opzij langs de lichtmast en de telefooncel, en vlak langs een muur. De randen zijn
  zacht, zonder kartels. Daarna een vlucht van het plein door de hal naar het perron en terug op stand 10, 49 beelden onderweg. Bij de langste vegen op 10 zie je op
  een stilgezet beeld, sterk vergroot, nog een fijn patroon. Dat verspringt elk beeld.
- **Stilstaand** is het beeld op elke stand gelijk aan de versie zonder motion blur. Op drie plekken is het verschil gemiddeld 0,1 tot 0,4 van de 255, ongeveer net
  zo groot als tussen twee keer dezelfde versie.
- **De schuif,** met de vinger en met de muis, op telefoon- en computerformaat. De stand is er na opnieuw laden nog, ook 0. Ook `?blur=10` en een toestel dat om
  minder beweging vraagt.
- **WebKit, de motor van Safari,** op telefoonformaat op 3 en 10: 59 tot 60 beelden per seconde, geen fouten.
- **De overgang van de film naar het model** op telefoon- en computerformaat.

### Wat onderweg misging

- **Korrel langs de randen.** De eerste versie begon per beeldpunt op een willekeurige plek langs de veeg. Nu ligt de stap vast op twee beeldpunten, en middelt het
  lezen zelf ertussen. Alleen als een veeg langer is dan 24 beeldpunten worden de stappen groter, en dan verspringt het begin elk beeld een beetje.
- **Te duur.** Op computerformaat kostte het 2 tot 3 milliseconden extra. Nu wordt half zo vaak gelezen, en rekent elke stap zijn snelheid uit tussen die van het punt zelf
  en die van het dichtste punt in de buurt, in plaats van met een hele matrix.
- **Drie gelijke beelden.** Bij het nalopen leken 0, 3 en 10 ineens hetzelfde. Het proefscript gaf de stand nog onder een oude naam door, dus alles stond op 3. De kijker
  zelf was goed.

### Online

Sinds 26 december 2026, 14.25 uur: `gh-pages` 5796ee3a, gebouwd uit 54e11b31 (in `main` met d73a977b). Alleen `proef-volledig/` is vervangen; het model en de film zijn
gelijk gebleven. Teruggaan: 7c1ca528.

### Nog open

- **Niet op een echte telefoon bekeken of gemeten.** Dat kan alleen Tim.

## 26 december 2026: natuurlijkere camerabewegingen (#249, Claude Opus 5.6)

Tim vroeg of de camerabewegingen nog iets natuurlijker konden. Dit gaat over de kijker met het volledige model (`web/volledig/`). De gewone kijker is niet
veranderd. Alles hieronder is nagespeeld met de botsingen van het echte model, 60 beelden per seconde.

### Wat er niet natuurlijk aan was

| Beweging | Eerst | Nu |
|---|---|---|
| Vliegen tussen twee standpunten: grootste verschil in snelheid tussen twee beelden | 59,8 m/s | 0,8 m/s |
| Zo hard draaide de blik daarbij hoogstens | 192 graden per seconde | 90 |
| De topsnelheid, gemiddeld over alle 90 vluchten | 38 m/s | 24 m/s |
| Duur van een vlucht, gemiddeld | 4,8 s | 7,0 s |
| Lopen met de toetsen | in één beeld op volle snelheid, en in één beeld stil | in een halve seconde op gang, en in een halve seconde uitgerold |
| Met de toetsen tegen muren, zuilen en in hoeken: grootste verschil in snelheid tussen twee beelden | 10,5 m/s | 0,9 m/s |
| Met de toetsen over het plein, 189 wandelingen van 2 seconden | 74 blijven steken achter een tramrail | 1 |
| Scrollen om in te zoomen: grootste stap in één beeld | 13,5 procent | 2,0 procent |

Bij de deuren was het verschil het grootst. De camera vloog langs een lijn met scherpe hoeken, en ging daar met volle snelheid de hoek om.

### Hoe het werkt

- **Een vlucht ligt vast voordat hij begint** (`Lijn` en `Rit` in `beweging.js`, nieuw). Eerst de lijn: door de deuren, met vloeiende bochten ertussen. Dan de
  snelheid: zacht op gang, op tijd remmen voor een bocht of een deur, en uitrollen. Dan de blik.
- **De blik gaat eerst naar de deur waar je heen gaat,** en na de laatste deur naar wat er te zien is. Zo draait hij nooit langs een muur vlak voor je neus.
- **Hij zoekt zelf een weg om alles heen** (`omweg` in `lopen.js`): zuilen, lichtmasten, de gebouwtjes op het plein. Daarna krijgt elke hoek zo'n ruime bocht als er past.
  Van een trap van de tunnel gaat hij eerst omhoog, en dan pas ergens heen.
- **Iets anders doen mag altijd,** ook halverwege. Druk je op een andere knop, veeg je of pak je een toets, dan loopt de beweging die er was over in de nieuwe.
- **Een veeg glijdt uit met de snelheid van de laatste tiende seconde,** niet met die van de laatste meting. Een trilling van je vinger bij het loslaten telt dus niet
  meer mee. Hield je je vinger stil, dan glijdt er niets.
- **Wat onder je vinger ligt, blijft eronder,** ook aan de rand van het beeld en tijdens het knijpen.
- **Met de toetsen loop je nooit harder dan dat je nog kunt uitrollen** (`uitrol`). Daardoor sta je vanzelf rustig stil voor een muur, en schuif je erlangs als je er
  schuin op afloopt.
- **Een kiertje in de vloer telt niet** (`grond`). De groef langs een tramrail is in de botsingen een gat, en daar bleef je achter steken.
- **Vraagt een toestel om minder beweging,** dan springt de camera naar een standpunt in plaats van te vliegen.

### Keuzes

- **Een vlucht duurt ruim twee seconden langer.** Een korte is na 2 seconden klaar, de langste na 10. Je kunt er altijd doorheen drukken.
- **Niet gedaan:** wiegen als je stilstaat, want dan blijft de videokaart werken en loopt een telefoon warm en leeg. Ook geen op en neer deinen bij het lopen, en geen
  bogen door de lucht.
- **De overgang van de film naar het model** duurt even lang als eerst: die moet gelijk lopen met de foto die verdwijnt.

### Gemeten

Op een Mac mini M1, motion blur op 3, alle data binnen: dezelfde zeven vluchten.

| | Beelden per seconde, eerst | Nu | Langste beeld nu |
|---|---|---|---|
| Telefoonformaat | 60 | 60 | 20 ms |
| Computerformaat | 58 | 59 | 38 ms |

Draaien met de vinger en lopen met een tik, op telefoonformaat: allebei 60. Op computerformaat met de muis 55 en 59, net als eerst (#246).

De hele vlucht wordt bij het vertrek uitgerekend. Op dezelfde Mac duurt dat in de helft van de gevallen 2 ms, en vanaf 9 van de 10 plekken minder dan 8 ms. Het
langst is 43 ms, in het hok achter de loketten. Met een nagebootste processor die vier keer zo traag is, duurt het tussen de standpunten 6 tot 28 ms. De beelden per
seconde zijn dan net zoveel als eerst.

### Getoetst

- **Alle 90 vluchten tussen de tien standpunten.** Geen enkele gaat door een muur of komt dichter dan 60 cm bij iets. Eerst kwamen er acht dichterbij dan 45 cm.
- **Bijna 6.000 vluchten vanaf willekeurige plekken** waar je kunt komen: 2 gaan door een muur. Eerst waren dat er ongeveer 1.400, bijna een kwart. Nog eens 32 begonnen in
  een kamer zonder deur, en die gaan rechtdoor.
- **1.390 vluchten vanaf de trappen van de tunnel:** 8 komen langs of door een vloer. Eerst waren dat er 1.131.
- **Grillige bezoekers:** 1.600 keer 25 seconden vegen, tikken, knijpen, scrollen, knoppen en toetsen door elkaar. Het grootste verschil in snelheid tussen twee beelden dat
  niet door een vinger of toets komt, is 5,6 m/s. Eerst kon dat 1.600 m/s zijn: dan was je in één beeld ergens anders.
- **De 4.000 wandelingen van `loopproef.mjs`** zijn nog even goed: 4 gaan door een muur, eerst 5.
- **In de echte kijker, met echte aanrakingen:** onderweg een andere knop, vegen, knijpen, tikken, een toets en scrollen, op telefoon- en computerformaat. Het loopt steeds
  over zonder schok, en daarna komt het beeld tot rust.
- **De motor van Safari** op telefoonformaat: zes vluchten, 60 beelden per seconde, geen fouten.
- **De overgang van de film naar het model:** geen dubbel beeld, en 60 beelden per seconde.

`node gereedschap/loopproef.mjs <map met delen>` kijkt nu ook de vluchten na, en stopt met een fout als er een door een muur gaat, een sprong maakt of verkeerd uitkomt.
Komt er later een muur of een paal bij die in de weg staat, dan zie je dat daar.

### Wat onderweg misging

- **Knikjes in elke bocht.** De straal van een bocht werd eerst afgerond op hele stapjes, en daarna wisselde hij op één punt abrupt van groeien naar krimpen. Beide keren
  was dat te zien als een schokje in precies één beeld. De straal verloopt nu zelf ook vloeiend.
- **Uitwijken naar de verkeerde kant.** Een paal kreeg eerst een los bochtje. Stonden er twee naast elkaar, dan koos de camera soms de kant van de andere. Nu zoekt hij de
  hele weg.
- **Het station schoof uit beeld** op weg naar de deur, omdat de blik de lijn volgde in plaats van de deur.
- **Trillen tegen een muur,** in een tussenversie: tot 67 keer heen en weer in drie seconden. Vaker wegduwen per beeld hielp niet. Vooraf uitrekenen waar je uitrolt wel.
- **Door de zijmuur van het portaal.** Wie daar stond telde als binnen, en vloog recht op de deur in de hal af. Nu gaat het naar voren, naar buiten.

### Online

Na de review gaat alleen `proef-volledig/` opnieuw online. De data van het model en de film blijven gelijk. Er komt één script bij, en twee veranderen.

### Nog open

- **Niet op een echte telefoon bekeken.** Dat kan alleen Tim.
- **In het overdekte deel van de tunnel** gaat de camera nog door het plafond omhoog. Onder die gang is geen weg naar een standpunt die niet eerst terug naar de trap gaat.
- **De kamers in de vleugels** hebben nog geen deur waar je door kunt. Zodra die er zijn, vindt de camera ze vanzelf.
- **Een enkele keer kom je klem te zitten** of sta je boven niets, vooral in de tunnel: bij hoogstens 2 op de 100 grillige bezoekers. Dat was eerst ook zo. De knoppen bovenaan
  halen je er weg.

## 27 december 2026: rennen, springen en bukken met het toetsenbord (#263, Claude Opus 5.6)

Tim vroeg om meer controle met het toetsenbord, naar voorbeeld van games, en in elk geval springen en rennen. Dit gaat over de kijker met het volledige
model (`web/volledig/`). De review-agent las het issue vooraf en gaf vijf aanpassingen, die erin verwerkt zijn.

| Toets | Wat |
|---|---|
| Shift vasthouden | rennen: 6,4 m/s, twee keer zo snel als lopen. Het beeld wordt iets wijder, van 50 naar 55 graden |
| Spatie | springen, 0,8 m hoog. Kort drukken geeft een lagere sprong, van ongeveer 0,4 m |
| C vasthouden | bukken: je ogen gaan van 1,62 naar 1,0 m, en je loopt half zo snel |
| R en F | omhoog en omlaag kijken |
| 1 tot en met 0 | naar de tien standpunten |
| H of ? | uitleg van de toetsen, ook met een knop op apparaten met een muis |

### Hoe het werkt

- **De sprong is precies uitgerekend** (`zweef` in `lopen.js`), niet per beeld opgeteld. Zo is hij bij 30, 60 en 120 beelden per seconde even hoog.
- **De zwaartekracht is 16 m/s², niet 9,8.** Met de echte waarde hang je te lang in de lucht. Laat je spatie los terwijl je stijgt, dan trekt de grond drie keer zo hard.
- **Optrekken aan een rand** (`pakRand`, `klimt`). Sta je stil tegen een rand, dan kom je er met een sprong alleen niet op: je hebt geen vaart. Kun je boven staan, met
  plek voor twee voeten, dan trek je je op. Dat kan tot 1,1 m boven je voeten in de lucht.
- **In de lucht telt ook een muur op ooghoogte.** Bij het lopen kijkt de kijker alleen op 0,55 m boven je voeten. In een sprong ging de camera zo door de muur boven een deur.
- **Net te vroeg of te laat telt nog:** 0,12 s voor het landen, en 0,1 s nadat je over een rand liep.
- **Bij het landen veer je door:** de vaart van de landing gaat over in de vering die er al was voor traptreden.
- **Letters gaan op hun plek op het toetsenbord,** het vraagteken op het teken zelf.
- **Geen bibliotheek erbij.** Rapier is 4,3 MB, tegen 0,28 MB voor alle code van deze kijker, en laat springen en optrekken aan jezelf over. three-mesh-bvh heeft
  three.js nodig, en rekentijd is hier geen probleem: 99% van de stappen duurt minder dan 0,2 ms. Allebei op papier vergeleken, niet ingebouwd.
- **Het gewone lopen is niet veranderd.** Zonder de nieuwe toetsen is elke stap tot op het laatste cijfer gelijk aan die van #249.

### Getoetst, met de botsingen van het echte model

`node gereedschap/springproef.mjs <map met delen> [aantal] [map met een andere lopen.js] [deel]`, nieuw. De delen kunnen tegelijk draaien, dan is het in een halve minuut klaar.

- **50.000 grillige ritten** met rennen, springen, bukken en draaien, bij 30, 60 en 120 beelden per seconde: niemand door een muur, niemand zonder vloer, niemand vast.
- **1.500 wandelingen met de oude toetsen,** naast de code van `main`: grootste verschil 0. `loopproef.mjs` geeft precies dezelfde uitkomst.
- **1.165 lage plekken naast een rand,** vanuit stilstand tegen die rand: 1.134 keer kom je er meteen op, 31 keer moet je eromheen lopen. Die staan in `BEPERKINGEN.md`.
- **De toetsen zelf:** Frans toetsenbord, Shift en Cmd die een letter laten hangen, spatie op een knop, en van springen, rennen en bukken over in een vlucht.

### Wat onderweg misging

- **Via een kozijn op een dak.** Door steeds op te trekken klom iemand op een gebouw en viel daar door het dak naar binnen. Klimmen kan nu tot 1,3 m; hoger ligt geen grond.
- **Een kroonlijst als vloer.** Wat vlak boven je voeten uitstak telde als vloer. In de lucht zoekt hij nu niet hoger dan een opstapje.
- **Onder een randsteen door.** De randsteen langs de tunneltrap heeft in de botsingen geen zijkant. Vloer die in de lucht ver boven je voeten ligt, telt nu als muur.
- **Rennend van een rand af** zakte je schuin langs de wand. Nu val je echt.

### Nog open

- **De beelden per seconde bij rennen zijn nog niet gemeten.** Dat moet met het venster op de voorgrond. De review-agent bekeek deze versie wel in de echte kijker
  (1280 x 800): lopen 3,2 m/s, rennen 6,4 m/s, sprong 0,80 m, bukken, de uitleg en een cijfer werken, zonder meldingen. De videokaart had 7 tot 12 ms per beeld nodig.
- **Plafonds** zitten niet in de botsingen.
- **Rondkijken met een vastgezette muis,** zoals in veel games, is niet gedaan. Dat verandert het slepen en tikken, en is een eigen keuze.

## 27 december 2026: weersysteem, ronde 1, verkennen en meten (#264, Claude Opus 5.6)

Een proef met zon, lucht, wolken en weer in het volledige model. **In de kijker is niets veranderd:** de proef staat in `gereedschap/weerproef/` en hangt zich om de
kijker heen. Nieuw in `web/volledig/` zijn alleen `weer.js` en `lucht.js`, die de kijker nog niet laadt.

### Uitkomst

| Vraag | Antwoord |
|---|---|
| Klopt de zon? | Ja. Acht tijdstippen tegen een eigen berekening volgens Meeus: verschil hoogstens 0,001 graad (eis 0,5) |
| Klopt het hemellicht? | Bij de zonnestand van nu 82, 88 en 100% (rood, groen, blauw) van dat van Blender, zonder bijstellen |
| Past het binnen de grenzen, stilstaand? | Rekentijd ja: 0,2 tot 0,4 ms per beeld erbij |
| Past het met een zon die 600 keer zo snel loopt? | Op de computer wel. Op telefoonformaat 0,8 tot 1,2 ms erbij: rond de grens van 1,0 |
| Haalt een manier voor weerkaatst licht de kwaliteitseis? | **Nee.** B met kleinere stappen zit er vlak boven: 1,08 stop, waar 1,0 mag |

### Weerkaatst licht

Zeven onderdelen van het model (baksteen, daken, perron, muren van de hal, onderkant van de kap; 675.000 zichtbare plekken) naast de volledige berekening. In de tabel het
verschil in stops, met het hemellicht erbij: "helft" is waar de helft van de plekken binnen blijft, "95%" waar 95% binnen blijft. Eis: 0,25 en 1,0.

| Manier | Ochtend (130°, 14°): helft, 95% | Avond (250°, 13°): helft, 95% |
|---|---|---|
| Lichtkaart van `main`, beweegt niet mee | 0,10 en 2,11 | 0,32 en 2,21 |
| A. schalen | 0,11 en 2,15 | 0,34 en 2,10 |
| B. raster van 4 m, met de tekening uit de lichtkaart | 0,08 en 1,35 | 0,13 en 1,67 |
| C. hele lichtkaarten per stand | 0,07 en 1,25 | 0,08 en 1,80 |
| Dezelfde stand, opnieuw berekend met andere ruis | 0,01 en 0,22 | 0,01 en 0,18 |
| B, met standen half zo ver uit elkaar | 0,06 en 1,08 | niet berekend |
| C, met standen half zo ver uit elkaar | 0,04 en 1,03 | niet berekend |

- **De meetlat zelf deugt:** twee berekeningen met andere ruis liggen 0,2 stop uit elkaar. De fout komt van de sprong tussen twee zonnestanden, die hier 59 graden was.
- **De fout zit op donkere plekken en waar een zonnevlek verspringt.** Van de plekken die lichter zijn dan 1/8 van de felste, de helft van het totaal, zit bij B 95% binnen 0,91
  en 0,43 stop, en met de kleinere stap binnen 0,57.
- **Binnen scheelt het het meest.** Voor de muren van de hal en de kap is A voor de helft van de plekken 1,0 tot 1,2 stop mis, B 0,4 tot 0,6.
- **Op het oog is het verschil groot:** bij avondzon laat A de kap blauwzwart, met strepen van het ochtendlicht. B is er nauwelijks van de volledige berekening te onderscheiden.
- **Kosten van B:** een raster van 113 x 12 x 66 vakken met zes richtingen, waarvan 6.743 vakken gevuld. Geschat 0,16 MB per stand om te downloaden. Een stand van deze zeven
  onderdelen kostte 4,5 tot 5 minuten; zonder de laatste, dure ronde naar schatting 3. Twintig standen zijn dan een uur en 3 MB. Die drie getallen zijn geschat.

**Voorstel:** B, met standen hoogstens 30 graden uit elkaar. En een eis die telt wat je ziet: de helft binnen 0,25 stop, de lichtere plekken voor 95% binnen 1 stop, en alles
voor 95% binnen 1,5 stop. Dit voorstel is gemaakt nadat de cijfers bekend waren, en B is met kleine stappen alleen op de ochtendstand getoetst. De oude eis blijft gelden tot
erover beslist is.

### Snelheid en geheugen

Mac mini M1, om en om gemeten met en zonder weer, alleen op momenten zonder Blender of lichtprogramma. Getallen met B erin.

| | Telefoonformaat (780 x 1688) | Computer (1920 x 1080) |
|---|---|---|
| Lucht rekenen, zon staat stil | 0,2 tot 0,3 ms | 0,3 tot 0,4 ms |
| Lucht en schaduw, zon loopt 600 keer zo snel | 0,8 tot 1,2 ms | 0,7 tot 1,0 ms |
| Totaal, van boven: zonder, stil, lopend | 7,4, 8,0 en 8,6 ms | 9,2, 9,6 en 9,9 ms |
| Beelden per seconde: zonder, stil, lopend | 55 tot 60, 57 tot 59, 52 tot 60 | 60, 60 en 60 |
| Traagste 5%: zonder, stil, lopend | 23 tot 46, 28 tot 32, 21 tot 43 | 49 tot 52, 49 tot 51, 44 tot 46 |
| Geheugen erbij, lucht en wolken | 8,0 MB (grens 10) | 15,6 MB (grens 25) |
| Geheugen van de kijker nu, met texturen | 322 MB | 935 MB |

- **De telefoonmeting is onrustig.** Ook zonder weer haperde de computer: op het plein was het beeld zonder weer zelfs trager dan met. Daarom staat de eigen rekentijd van de lucht en
  de schaduw apart. Of de traagste 5% de grens haalt, is op telefoonformaat dus niet vastgesteld. Op de computer haalt hij hem stilstaand, en met een lopende zon niet: 44 tot 46 tegen 49 tot 52.
- **B past nog niet in het geheugen van een telefoon.** In de proef staan ook de lege vakken erin: 4,3 MB voor het raster en 17,2 MB voor vier standen, bovenop de 8,0. In ronde 2
  moeten alleen de gevulde vakken mee, naar schatting 0,3 MB per stand, en moet het raster zelf zuiniger.
- **Schaduw kost het meest als de zon loopt.** De kijker koos per kaart opnieuw welke blokjes erin horen, bijna 10 ms op de processor. Die keuze blijft nu staan tot de zon 4 graden
  gedraaid is. Hoogstens een van de drie kaarten per zes beelden wordt ververst, vanaf 0,12 graad verschil bij een snelle zon en 0,02 bij een trage.

### Hoe het werkt

- **Lucht:** [webgpu-sky-atmosphere](https://github.com/JolifantoBambla/webgpu-sky-atmosphere) 1.2.0 (MIT). **Zon en maan:** [suncalc](https://github.com/mourner/suncalc) 2.1.4. Hun code staat niet in
  de repository.
- **Wolken:** stralen door een laag van 1,3 tot 2,6 km, over ongeveer negentig beelden verdeeld uitgerekend. Ze bewaren hoeveel zon en hemellicht ze vangen, niet de kleur. Daardoor
  kleuren ze meteen mee als de zon zakt.
- **Licht op de wereld:** de lucht wordt teruggelezen. Daaruit volgen het hemellicht en hoeveel zon er door de wolken komt.

### Nog open, voor ronde 2 en 3

- Plassen en spiegelingen houden de oude oranje lucht.
- In de wolken zit een fijn puntpatroon.
- De lampen zitten in het hemellicht en doven dus mee uit; ze krijgen een eigen laag.
- Mist vervaagt de gebouwen niet, en bij regen vallen nog geen druppels.
- Onder de horizon is geen land of stad, van boven zie je daar een leeg vlak.
- De vergelijking met een Blender-render van hetzelfde moment, en de proef op een echte telefoon, zijn nog niet gedaan.

## 27 december 2026: weerkaatst licht, avondstand en zuinige opslag (#264, Claude Opus 5.6)

Vervolg op ronde 1, gevraagd door de review-agent. In de kijker verandert nog niets.

### B haalt de aangepaste eis, 's avonds met weinig speling

De eis lag vast voordat de avondstand met kleine stappen werd berekend. Verschil met de volledige berekening in stops, zonnestanden ongeveer 30 graden uit elkaar:

| | De helft (0,25) | Lichte plekken, 95% (1,0) | Alles, 95% (1,5) | |
|---|---|---|---|---|
| B zuinig, ochtend | 0,06 | 0,54 | 1,07 | gehaald |
| B zuinig, avond | 0,10 | 0,35 | **1,47** | gehaald, net |
| C hele lichtkaarten, avond | 0,05 | 0,17 | 1,56 | niet gehaald |
| A schalen, avond | 0,34 | 1,26 | 2,10 | niet gehaald |
| `main` nu, avond | 0,32 | 1,31 | 2,21 | niet gehaald |

- **Met vier andere trekkingen van meetplekken blijft het 1,47 tot 1,48.** De uitkomst hangt dus niet aan de toevallige keuze van plekken.
- **Vakken van 3 m in plaats van 4 m helpen nauwelijks:** 1,46. De fout komt van de stap tussen twee standen. Rond een lage avondzon kunnen de standen dichter op elkaar.
- Op de muren van de hal zit 95% 's avonds binnen 1,87 stop; dat is het zwakste onderdeel.
- **Nog te toetsen:** een stand die nog nergens voor is gebruikt, midden op de dag.

### Lucht en raster samen: 9,3 MB op de telefoon (grens 10)

- **Het hele model telt 18.781 vakken**, bijna drie keer zoveel als de zeven onderdelen van ronde 1. Dat getal van 6.743 was voor de opslag dus te gunstig.
- **Alleen blokken waar het model komt staan op de videokaart:** 711 blokken van 4 x 2 x 4 vakken, met een rand van een vak zodat de videokaart zelf vloeiend mengt.
- **Vier bytes per vak:** kleur en helderheid in acht bits op een logaritmische schaal, in stappen van 0,055 stop. Dat kost geen nauwkeurigheid (1,07 tegen 1,11 zonder).

| | Ronde 1 | Nu |
|---|---|---|
| Raster op de videokaart | 21,5 MB | 1,3 MB |
| Met de lucht erbij, telefoonformaat | 29,5 MB | 9,3 MB |
| Met de lucht erbij, computer (grens 25) | 37,1 MB | 17,0 MB |

- **Gewoon werkgeheugen:** 4,6 MB met vijf standen, naar schatting 7,9 MB met twintig. Dat telt niet mee in de grens, maar op een telefoon is het hetzelfde geheugen.
- **Downloaden:** ingepakt 66 tot 82 kB per stand. Met alle onderdelen echt berekend wordt dat meer; onverpakt is het 218 kB, dus voor twintig standen hoogstens 4,4 MB.

### Snelheid: nog niet vastgesteld

- **Mengen kost 1,8 tot 8,8 ms op de processor**, elke 0,25 graad zon. Op echte snelheid is dat ongeveer eens per minuut. Bij een snelle zon is het te veel voor een beeld: verdelen
  over meerdere beelden, of op de videokaart.
- **Of B per beeld iets kost is niet te zeggen.** Op telefoonformaat werden alle vijf metingen door Blender verstoord. Op de computer was er een zonder Blender, maar ook die was onrustig: zonder weer
  tussen 35 en 60 beelden per seconde. In de rustige stukken verschilde B hoogstens 0,3 ms. Dit moet over op een stille computer.

## 27 december 2026: geluid, ronde 1, hoe klinkt elke plek (#266, Claude Opus 5.6)

Tim vroeg om geluid dat past bij de plek waar je bent, met echte galm en echo. Deze ronde rekent uit hoe het station klinkt en maakt daar twee bestanden van. Te horen is er nog
niets: `pagina.js` verandert pas in ronde 2.

### Hoe het werkt

- **Galm per plek, vooraf uitgerekend.** `gereedschap/geluid/galm.mjs` laat op 1322 plekken waar je kunt lopen geluidsstralen door het volledige model gaan, alle 3,8 miljoen driehoeken, op
  de videokaart. Per plek blijft bewaard hoe een klap in 6 seconden wegsterft, voor lage, midden- en hoge tonen, en uit welke richting de galm komt. Dat is `galm.bin`, 285 kB.
- **Wat beweegt, gaat live.** `klank.bin` (645 kB) is een licht model van alles wat geluid tegenhoudt, in blokjes van een halve meter. `web/volledig/ruimte.js` kijkt daarmee vijf keer per
  seconde of je een geluid rechtstreeks hoort, door een ruit of deur, of om een hoek, en wat de muren vlak om je heen terugkaatsen.
- **Stoffen.** `geluid.toml` zegt per bouwstof hoeveel geluid die opneemt en tegenhoudt, met bron en betrouwbaarheid. Hoeveel een stof strooit is overal geschat.
- **Weggelaten:** spanten, hekken, lampen, draden en takken. Die zijn veel kleiner dan de golf (68 cm bij 500 Hz).

### De stopregel uit het issue is ingegaan

Het plan was alles live rekenen, met deze stopregel: haalt dat de grenzen niet, dan wordt de ruimte vooraf per plek berekend. Live was de nagalm in de hal 16% te kort en in de wachtkamer 22%,
en een berekening duurde 49 ms in plaats van 15. Vooraf rekenen haalt de grenzen wel. Nadeel: komt er later een trein langs het perron te staan, dan verandert de galm daar niet door. De eerste
weerkaatsing en de weg van een geluid veranderen wel mee (`zetDozen` in `ruimte.js`).

### Klopt de methode?

- **Lege dozen** (`toets_doos.mjs`): tien dozen, van 21 x 3 x 4 m tot 29 x 14 x 15 m. Hoogstens 3,0% anders dan de formule van Eyring, en hoogstens 0,3% anders dan de exacte spiegelbronnen.
- **Een gemeten hal om mee te vergelijken is niet gevonden**, na zoeken in het Nederlands, Engels en Duits. De uitkomsten zijn dus een berekening, geen meting. Er is ook geen opname van dit
  station bekend.
- pyroomacoustics als extra controle is niet gebruikt: dat moet eerst geïnstalleerd worden, en dat is aan Tim.

### Klopt de kijker met het volledige model?

`toets_station.mjs galm`, 500 tot 2000 Hz. Elke plek is het gemiddelde van negen punten, zoals je ook een echte zaal op meer punten meet.

| Plek | Nagalm, kijker en volledig | De eerste 10 dB | Sterkte |
|---|---|---|---|
| Hal | 5,1 en 5,2 s (-1%) | -4% | +0,3 dB |
| Wachtkamer 3e klasse | 3,8 en 3,8 s (0%) | 0% | +0,2 dB |
| Tunnel | 1,7 en 1,6 s (+5%) | +7% | -0,3 dB |
| Onder de kap | 3,3 en 3,4 s (-3%) | +2% | -1,3 dB |
| Middenperron | 2,6 en 2,6 s (-2%) | -5% | -0,5 dB |
| *Grens* | *10%* | *15%* | *1,5 dB* |

- **Op 120 willekeurige plekken** (twee keer 60): de helft zit binnen 1,1 dB, 90% binnen 4,2 dB. Waar het echt nagalmt wijkt de nagalmtijd meestal enkele procenten af, hoogstens 20%.
- **Zwakste plekken:** vlak tegen een muur of in een hoek buiten. Daar mist de kijker de tweede kaats, een tik binnen 50 ms. De galm is er te zacht: een paar dB, en in een glazen hoek op het
  plein 13,5 dB.
- **Dicht of open** (`zicht`, 120.000 lijnen): 97% van de dichte lijnen is ook in de kijker dicht en 98% van de vrije lijnen vrij. Dwars door iets heen dat dicht hoort te zijn gaat 0,4 tot 0,8%.
- **Een geluid ergens anders** (`bron`): in zicht midden 0,4 tot 0,7 dB, 90% binnen 2,3 dB. Uit zicht midden 2,3 dB, 90% binnen 8,6 dB, en gemiddeld 2 dB te zacht. Vooral vlak achter een raam
  of deur is het binnen te zacht. Dat telt straks bij een tram voor een open deur.

### Gewicht en tijd

| | Gemeten | Grens |
|---|---|---|
| Downloaden | 0,93 MB | 1 MB |
| Geheugen (Node, op de Mac) | 8,5 MB | 15 MB |
| Eén keer rekenen met 16 geluiden | midden 0,9 ms, hoogste 1,9 ms | 15 ms |
| Alles vooraf uitrekenen (Mac mini M1) | 5,6 minuten | - |

### Wat niet werkte

| Geprobeerd | Uitkomst |
|---|---|
| Eén nagalmtijd per plek | te grof: onder de kap was het begin 92% te lang en op het middenperron 67% te kort. Nu gaat het hele verloop mee, in 13 stukken |
| Late galm gemiddeld over een hele ruimte | op het middenperron -62% in het begin. Nu gemeten in een bol van 1,5 tot 8 m om je oor |
| Mengen tussen plekken in decibel | gemiddeld 2,0 dB te zacht. Mengen in energie: 0,2 dB |
| Even ver uit elkaar onder lage daken als in de open lucht | middenperron -31% in het begin. Met 134 plekken extra klopt het |
| Alle ruiten en deuren even zwaar als muren in het rooster | te veel ruiten verdwenen in de muur ernaast. Ze tellen nu dubbel |

### Zo draai je het

`node galm.mjs <werkmap>` in `gereedschap/geluid/`, met `THREE_UIT` (de volledige bouw) en `THREE_DELEN` (de map waar `botsen.bin` staat en de twee bestanden komen). De werkmap houdt
tussenresultaten vast, nu 450 MB. Daarna `toets_doos.mjs` en `toets_station.mjs`; bovenin staat wat ze doen. Het vaste stappenplan `volledig.sh` krijgt er in ronde 2 een stap bij.

## 27 december 2026: geluid, ronde 2, te horen in de kijker (#266, Claude Opus 5.6)

Je hoort nu waar je bent. Op het plein ruisen de bomen, zingt een merel en klinkt zacht de stad. In de hal galmen je stappen bijna vijf seconden na, in de tunnel kort en dicht om je heen. Mensen,
treinen en auto's hoor je niet: het station is nog leeg. Er zit geen enkele opname in, elk geluid wordt gemaakt terwijl je luistert. Online staat het nog niet: dat beslist Tim na het luisteren.

### Hoe het werkt

- **`web/volledig/klank.js` maakt het geluid**, op de geluidsdraad van de browser (AudioWorklet). Een traag beeld geeft zo geen gekraak. Elk oor hoort een geluid iets eerder of later, en doffer aan de
  kant waar je hoofd ervoor zit. Daar komt de galm van de plek bij.
- **`ruimte.js` kijkt hoe elk geluid bij je komt**, in een werker: rechtstreeks, door een ruit of deur, of om een hoek. Hoogstens vijf keer per seconde. Sta je stil en beweegt er niets, dan rust hij.
- **`geluid.js` weet wat er klinkt**: welke bronnen er zijn, wanneer je voet de grond raakt, wanneer een klok verspringt. Hij bedient ook de knop.
- **`geluid.toml` zegt wat, waar en hoe hard**, met een bron erbij. Een nieuw geluid is een blok in dat bestand.
- **Iets dat beweegt, zoals later een tram**, is één regel: `const tram = geluid.bron({ klank, db, p })`, en daarna `tram.zet(p)`. Afstand, richting, galm, demping door een ruit en de toon die zakt bij
  het voorbijrijden komen er vanzelf bij. Alleen hoe een tram klinkt moet er dan nog in, in `KLANKEN` in `klank.js`.
- **Het volume past zich aan.** Een telefoon kan niet van een zucht wind tot een klap in je handen. Het volume volgt daarom wat aanhoudend klinkt: is dat 10 dB zachter, dan gaat het 5,5 dB omhoog. Wat er
  ver boven uitsteekt wordt getemperd, en je eigen stappen het meest.
- **Laden.** De 0,93 MB komt pas binnen als het model er is, en alleen als het geluid aan staat.
- **De knop** staat rechtsboven en onthoudt je keuze; M doet hetzelfde. Een browser laat pas geluid toe na een tik. Is er nog niet getikt, dan staat de knop op uit. Bij een ander tabblad, een
  telefoongesprek of een vergrendeld scherm stopt het geluid, en daarna komt het zacht terug. Wil de browser dat niet, dan bij de volgende tik.
- **iPhone:** het geluid speelt naast je eigen muziek, en zwijgt als het knopje aan de zijkant op stil staat.

### Twee manieren naast elkaar

Het issue vroeg om deze vergelijking. **A**: de ingebouwde onderdelen van de browser, met per geluid een vertraging, vier filters en een `PannerNode` met HRTF; alleen de galm komt uit een eigen
motor. **B**: alles in de eigen motor. Gemeten in Chrome en in de motor van Safari (WebKit op de Mac), met de galm erbij.

| | A, Chrome | B, Chrome | A, Safari | B, Safari |
|---|---|---|---|---|
| Rekentijd met 1 geluid, deel van een rekenkern | 3,0% | 2,8% | 3,6% | 3,6% |
| met 8 geluiden | 5,5% | 4,2% | 5,2% | 4,8% |
| met 24 geluiden | 11,1% | 7,3% | 9,1% | 7,8% |
| Gekraak bij een bron die met 12 m/s voorbijkomt | -41 dB | -78 dB | -43 dB | -78 dB |
| Grootste sprong binnen 50 ms | 1,6 dB | 1,0 dB | 1,2 dB | 1,0 dB |

Het is B geworden. Bij A verspringt de vertraging van een bewegend geluid een beetje, en dat hoor je als gekraak. Straks bij een tram telt dat. B klinkt ook in elke browser hetzelfde en is in Node na
te meten zonder browser.

### Een fout uit ronde 1: vitrage zonder ruit

In het klankmodel zitten een ruit en de vitrage erachter vaak samen in een blokje van een halve meter, met glas aan de ene kant en stof aan de andere. Van buiten telde het glas, van binnen alleen de
vitrage. In de wachtkamer kwam geluid van het plein daardoor maar 2 dB zachter binnen in plaats van 24. De toets `zicht` keek alleen of er iets in de weg zat, niet hoeveel het tegenhield. Nu tellen beide
kanten mee, en meet de toets het ook: door een ruit, deur of gordijn zit 90% van de lijnen binnen 2,7 dB van het volledige model (het was 6,5), en heen is gelijk aan terug.

In `toets_doos.mjs` stonden twee eisen, voor de nagalm en voor lekken, sinds ronde 1 achter een opmerking. Ze telden dus niet mee. Dat is hersteld, en de uitkomsten voldoen.

### Wat je waar hoort

Uit `toets_klank.mjs wat`: hoe luid iets bij je oor is op het moment dat het klinkt, in dB(A), bij een zuchtje wind. Van de vogels telt de luidste plek.

| Plek | Stad | Bomen | Merel | Mussen | Kauw | Duif | Stevenskerk | Eigen stap | Nagalm |
|---|---|---|---|---|---|---|---|---|---|
| Plein | 39 | 44 | 63 | 44 | 50 | 11 | 56 | 49 | 1,9 s, zwak |
| Onder de luifel | 40 | 41 | 53 | 49 | 56 | 15 | 57 | 49 | 1,0 s |
| Bij de open deuren | 36 | 37 | 48 | 42 | 51 | 31 | 53 | 62 | 4,9 s |
| Hal | 27 | 24 | 39 | 27 | 39 | 34 | 44 | 63 | 4,9 s |
| Wachtkamer | 19 | 26 | 39 | 28 | 40 | 29 | 34 | 63 | 3,8 s |
| Perron | 31 | 18 | 29 | 25 | 43 | 58 | 44 | 49 | 2,9 s |
| Tunnel | 31 | 1 | - | 22 | 37 | 50 | 45 | 54 | 1,7 s |

### Klopt het gemaakte geluid?

`toets_klank.mjs` meet het geluid zelf na, zonder browser.

| | Gemeten | Grens |
|---|---|---|
| Nagalm op vijf vaste plekken, middentonen | hoogstens 6% anders dan `ruimte.js` uitrekent | 10% |
| Nagalm, lage en hoge tonen | hoogstens 11% | 15%, eigen keuze |
| Sterkte van de galm, middentonen | binnen 0,3 dB | 1,5 dB |
| Toon die in de galm blijft hangen (0 is ruis, 1 een zuivere toon): laag, midden, hoog | 0,10, 0,11 en 0,02 | 0,25, 0,15 en 0,10, eigen keuze |
| Grootste sprong binnen 50 ms, wandeling van 286 m langs alle ruimtes | 2,5 dB | 3 dB |
| Gekraak, ten opzichte van het geluid zelf | -41 dB | -40 dB, eigen keuze |
| Elk geluid op 1 m tegen `geluid.toml` | binnen 0,5 dB | 1 dB |
| Stappen op tegel, steen en hout tegen een meting, per octaaf van 250 tot 2000 Hz | binnen 2 dB | 2,5 dB, eigen keuze |
| De octaven daarbuiten | binnen 4 dB | 5 dB, eigen keuze |
| Toon van een vogel die zweeg terwijl jij 16 m verder liep | meteen goed (1000 Hz) | 5 Hz, eigen keuze |
| Terugkomen na een harde stap of sprong | hoogstens 0,5 dB per 50 ms | 3 dB |
| Storen geluiden elkaar? Drie tegelijk, tegenover elk apart opgeteld | -135 dB verschil | -90 dB, eigen keuze |

Lage en hoge tonen kregen een ruimere grens dan het issue noemt. Dat is een eigen keuze: het midden, waar je oor het gevoeligst is, houdt de grens uit het issue.

**Rennen en springen.** Elke harde stap drukte eerst alles weg wat er verder klonk: onder de luifel tot 9 dB, driekwart van de tijd dat je rent. Nu gaan de harde randjes van je eigen stappen eraf
voordat ze bij de rest komen. De motor houdt nog hoogstens 1,9 dB in, onder de luifel, 1% van de tijd dat je rent.

### Storingen

`toets_knop.mjs` speelt 40 situaties na met een nagemaakte browser: uitzetten tijdens het ophalen, een ander tabblad, een telefoongesprek, een kapot bestand, een geluidsmotor die ermee stopt. Elke keer
kijkt hij of je hoort wat de knop zegt, en of er geen tik klinkt. Een onafhankelijke controle van de code vond eerst negen fouten. De versie van toen zakt voor 32 van de 46 controles, deze haalt alle 48.
Een fout in het geluid zet nooit meer het beeld stil.

### Een pauk in de tunnel

Voor het filmpje met alle plekken liep mijn proef in de tunnel op een vaste hoogte, en dus deels door de grond. Op het goede pad klonk elke stap daar als een pauk, en in de
wachtkamer ook. Dat kwam door drie dingen.

- **De galm hield een toon vast.** Het late deel van de galm is een netwerk van lijnen die steeds zachter rondgaan. Met twee keer acht korte lijnen (29 tot 68 ms) bleven sommige tonen hangen. Nu zijn het
  er twee keer zestien, van 36 tot 84 ms, en de helft wordt heel langzaam langer en korter. De toets `galm` meet voortaan hoe goed je uit de galm kunt voorspellen wat er even later klinkt:
  bij ruis kan dat niet, bij een toon wel. De oude galm zakt ervoor (laag, midden, hoog: 0,26, 0,22 en 0,24), de nieuwe haalt 0,10, 0,11 en 0,02.
- **De stappen hadden te veel laag en te weinig hoog.** Hun klank was geschat. Er bleek een meting te bestaan van 14 lopers op 11 vloeren, met leren zolen en harde hakken: S. Rawlings en J. Magee,
  *Acoustic Characterization of Footfall Noise*, University of Hartford, 2007, bijlage A1. Tegel, steen en hout volgen die nu per octaaf. De getallen staan in `[meting.voet]` in `geluid.toml`, en de toets
  `geluiden` kijkt ze na. Op hout was de toon rond 125 Hz ruim 11 dB te sterk. De sterkte per vloer klopte al en is niet veranderd. Metaal, grind en gras blijven geschat.
- **Tussen twee stappen was het volkomen stil.** Losse klappen in een galmende gang klinken als een trommel. In het echt hoor je ook je kleren. Die ritselen nu zacht mee, de hele stap door en halverwege het
  luidst (`[geluid.kleren]`). Hoe hard is geschat (C), want een meting van gewone wol of katoen is niet gevonden.

Rennen klonk daarna in de hal als hameren (83%). Wie rent landt vlakker dan wie loopt, en zet zich daarna zacht af. Dat zit er nu in, even luid als eerst.

Met de kleren erbij zijn er voor het eerst twee geluiden van jezelf. Die stoorden elkaar: de weerkaatsing tegen de muren om je heen werd per geluid bijgewerkt in plaats van één keer per stukje tijd. Nu
gaan ze samen langs die muren, en de toets `lopen` kijkt voortaan na of alles tegelijk precies de som is van elk geluid apart. Het verschil was -21 dB en is nu -135 dB.

De langere galm kost rekentijd: met 24 geluiden 7,3% van een rekenkern in Chrome (was 7,0) en 7,8% in Safari's motor (was 7,1). Hoe luid en hoe lang iets op elke plek klinkt, is gelijk gebleven.

### Een onafhankelijk oor

Ik kan zelf niet horen. Daarom beoordeelde de geluidsherkenner van macOS (SoundAnalysis) elk geluid: herkent hij een merel in mijn merel? Eerst geijkt met echte opnames die al op de Mac staan (kerkklok 90%,
eend 94%, krekels 96%). Hoogste zekerheid in 24 tot 30 seconden, elk geluid op zijn eigen plek met het geruis van de stad erbij:

| Geluid | Eerst | Nu |
|---|---|---|
| Merel | vogel 91%, maar ook rookmelder 64% | op het plein vogel 94%, in de hal 67% |
| Mussen | - | vogel 58% |
| Kauw | - | kraai 24 tot 32%: hij roept maar af en toe. Roept hij vaker, dan 86 tot 91% |
| Duif | duif 16% | duif 59%, maar ook uil 86% |
| Klok van de Stevenskerk | kerkklok 32% | kerkklok 75%, in de hal 91% |
| Stationsklok | bestek 56% | klik 51% |
| Bladeren | ruisende bladeren 17% (klonk als waterval) | wind 66%, ruisende bladeren 37% |
| Lopen op het plein | lopen 75% | lopen 89% |
| Onder de kap | lopen 47% | lopen 68% |
| In de hal | lopen 52% | lopen 49%, hamer 49% |
| In de wachtkamer | pauk 86%, lopen 63% | hamer 48%, lopen 45%, pauk 4% |
| In de tunnel | pauk 66%, trommel 66%, lopen 14% | hamer 41%, schuifelen 41%, lopen 31%, pauk 4% |
| Rennen op het plein | lopen 80%, rennen 50% | lopen 79%, rennen 50% |
| Rennen onder de kap | lopen 35%, rennen 3% | lopen 70%, rennen 50% |
| Rennen in de hal | hamer 34%, lopen 32%, rennen 25% | hamer 59%, lopen 50%, rennen 34% |
| Rennen in de tunnel | trommel 72%, pauk 54%, lopen 21% | hamer 38%, lopen 36%, trommel 8% |

Dat zegt of een geluid herkenbaar is, niet of het mooi is of hier past. Dat hoort Tim. Binnen is het zwakste punt: de pauk is weg, maar in de hal, de wachtkamer en de tunnel twijfelt de herkenner tussen
lopen en hameren. Harde hakken op een harde vloer lijken daar op, maar een echte opname om dat mee te vergelijken is er niet.

### Lege bijgebouwen

Het douanegebouw, het bestelgoederengebouw en het ketelhuis zijn in het model lege schillen. Je kunt erin, want je loopt door dichte deuren heen. `[inrichting]` in `geluid.toml` zet er voor het geluid
bedachte spullen in (C). Nagalm voor en na: douane 7,7 en 2,1 s, bestelgoederen 7,9 en 2,1 s, ketelhuis 4,4 en 2,8 s. De kamers in het hoofdgebouw hebben al wanden, een vloer en een plafond in het model en
klinken zoals ze er staan: leeg.

### Een nieuwe levering van het gebouw

`galm.bin` en `klank.bin` onthouden bij welke bouw ze horen. `volledig.sh` rekent ze opnieuw uit bij een nieuwe levering. `delen.mjs` stopt als ze bij een andere bouw horen of ontbreken, zodat een verbouwde
hal niet nog als de oude klinkt.

### Gewicht en tijd

| | Gemeten | Grens |
|---|---|---|
| Downloaden, pas na het model | 0,93 MB | 1 MB |
| Geheugen erbij, in Chrome, computer- en telefoonmaat | 12 tot 14 MB in vier metingen | 15 MB |
| Hoofddraad per beeld, Chrome en Safari's motor | 0,04 ms in allebei | 0,2 ms |
| Werker, per keer rekenen, hoogstens 5 keer per seconde | midden 2,2 en 1,9 ms, hoogste 10,3 en 8,1 ms | 15 ms |
| Geluidsdraad met 24 geluiden, Chrome en Safari's motor | 7,3 en 7,8% van een rekenkern | 10% |
| Twee minuten lopen | geen enkele hapering in Chrome, in Safari's motor loopt de klok gelijk | geen |
| Beelden per seconde, Chrome en Safari's motor | 60 met geluid, 60 zonder, 60 op `main` | gelijk aan `main` |

Gemeten op de Mac mini M1, 1280 x 800. Op een echte telefoon is niets gemeten: dat kan alleen Tim.

Eerst leek het beeld in Safari's motor met geluid terug te vallen naar 30. Dat kwam door Blender en een browser die tegelijk de videokaart gebruikten: zonder geluid gebeurde het ook. Sindsdien schrijft de
meting mee welk programma de videokaart gebruikt, en tellen alleen de stukken waarin de kijker hem voor zich alleen had.

### Wat niet werkte

| Geprobeerd | Uitkomst |
|---|---|
| Volume dat al het geluid volgt | een klap trok de hele hal zacht. Nu volgt het alleen de stad en de bladeren |
| Eigen stappen even hard als in het echt | binnen overstemden ze alles. Nu worden ze het meest getemperd |
| Stappen in een vaste maat | klonk als een metronoom. Nu wisselt de tijd per stap 2,5% |
| Galm met twee keer acht korte lijnen | er bleef een toon hangen. Nu zijn het er twee keer zestien |
| Stappen met niets ertussen | klonk in een lege gang als een trommel. Nu ritselen je kleren zacht mee |
| Uitzetten door de browser meteen stil te zetten | een tik, en soms bleef het daarna stil. Nu gaat het in een kwart seconde zacht weg |
| Stationsklok precies op de wijzerplaat | hij zat in zijn eigen plaat en was niet te horen. Nu hangt het geluid er net voor |
| Berichten gewoon doorsturen naar het geluid | na een onderbreking kwam alles tegelijk. Nu krijgt de motor dan eenmaal de hele stand |

### Zo draai je het

`volledig.sh` doet alles. Los: `node galm.mjs <werkmap>`, dan `toets_doos.mjs`, `toets_station.mjs` en `toets_klank.mjs` in `gereedschap/geluid/`; bovenin staat wat ze doen. `toets_klank.mjs opname <map>`
maakt van dertien plekken een geluidsbestand met overal dezelfde klap en stappen. `toets_knop.mjs` controleert de knop en de storingen.

## 27 december 2026: het geluid klaar voor online (#266, Claude Opus 5.6)

Tim luisterde naar het geluid en vond het goed. Aan de klank is niets veranderd. Dit stuk gaat over wat er nodig was om het online te kunnen zetten.

### Wie er al was, haalt alleen het geluid op

De kijker zet achter elk bestand van het model een versie, en een browser haalt een naam die hij al heeft nooit opnieuw op. Het geluid telde mee in die versie. Iedereen die al eens was geweest, had daardoor het
hele model opnieuw opgehaald: 295 MB met een telefoon, 385 MB met een computer. `delen_site.mjs` rekent de versie van het model nu uit zonder het geluid. Het geluid heeft zijn eigen versie: het merk in
`inhoud.geluid`, dat de kijker achter `klank.bin` en `galm.bin` zet. Verandert later alleen het geluid, dan komt ook alleen het geluid opnieuw binnen.

Nagemeten in Chrome, met eerst de versie die nu online staat en daarna op hetzelfde adres de nieuwe, vanaf dezelfde plek: van de 271 bestanden van het model kwam er niet één opnieuw binnen. Wel de lijst, de code en
het geluid, samen 1,8 MB. In de motor van Safari kon dat nu niet: die bewaart weinig als de schijf bijna vol is, en dat is hij op deze Mac. Daar kwam ook bij twee keer dezelfde versie bijna alles opnieuw.

De site neemt voortaan altijd het bestand zelf mee, ook als er in de map met delen een snelkoppeling staat. Zo'n snelkoppeling werkt lokaal wel, maar was online een ontbrekend bestand geweest.

### Een bezoeker nagespeeld

De site zoals hij online zou komen, op een server die zich gedraagt als GitHub Pages. De browser had geen voorgeschiedenis en geen toestemming vooraf voor geluid. Klikken, tikken en toetsen waren echt, dus niet
vanuit de code van de pagina. In Chrome en in de motor van Safari, op 1280 x 800 en 390 x 760: 84 controles, geen fout.

| Wat de bezoeker doet | Wat er gebeurt |
|---|---|
| De hele film uitkijken en niets aanraken | het model komt in beeld en het blijft stil; de knop staat op stil |
| Voor het eerst tikken | geluid na ongeveer 0,1 s |
| Tijdens de film op "Naar het station" drukken | onder de film klinkt niets, daarna komt het geluid zacht op zonder nog een tik |
| De luidspreker of M | uit na 0,4 s, en direct weer aan |
| Naar de hal | de nagalm gaat van 1,9 naar 4,9 s |
| Een tweede bezoek | het korte begin, en weer geluid na de eerste tik |
| Het geluid uitzetten en terugkomen | het blijft uit, en het geluid wordt niet opgehaald |

Niet getoetst: een echte telefoon.

### Online

Sinds 27 december 2026, 9.19 uur: `gh-pages` 6ac049bd, gebouwd uit e6bbb4e6 (in `main` met 8978af2b). Alleen `proef-volledig/` is vervangen; het model en de film zijn gelijk gebleven. Rennen, springen en bukken
(#263) kwamen tegelijk online. `weer.js` en `lucht.js` (#264) zijn weggelaten, want de kijker laadt ze nog niet. Teruggaan: 8122040e.

Daarna op de echte pagina nagekeken:

- De code, de lijst en het geluid op de pagina zijn gelijk aan wat is geplaatst.
- `/proef/` stuurt door naar `proef-volledig/`, en `/proef/?gewoon` blijft de gewone kijker.
- Dezelfde bezoeker als hierboven, in Chrome en in de motor van Safari, op computer- en telefoonmaat: 56 controles, geen fout.
- Een herhaling in de motor van Safari ging halverwege mis. Een ander programma had de hele videokaart nodig, en dan stopt Safari zelf het proces waar WebGPU in draait (`WebGPU::crashGPUProcess` in het rapport van
  macOS). De kijker laadde zichzelf opnieuw, zoals hij hoort te doen. Het geluid had er niets mee te maken.

### Nog open

Beide punten zijn later op de dag hersteld, zie "vier kleine fouten in de kijker hersteld". Sinds 16.08 uur staan ze online.

- **"Overslaan" doet in Safari op een Mac soms niets zolang het model nog laadt.** Dit zat al in de film. `toonStand()` in `film/speler.js` schrijft de tekst van de knop bij elke laadstap opnieuw, ook als die gelijk
  blijft. Gebeurt dat tussen het indrukken en het loslaten, dan geeft WebKit geen klik. Bij een verbinding van 100 Mbit/s gingen zo 3 van de 12 klikken verloren; nog een keer klikken helpt. In Chrome gebeurt het niet.
  Schrijf je de tekst alleen als hij verandert, en dan in het tekstdeel dat er al staat, dan komen ze alle 12 aan. Hoe het op een iPhone gaat, is niet getoetst.
- **In een smal venster op een computer loopt de regel met toetsen onder de geluidsknop door.** Op een telefoon staat daar een andere, kortere regel.

## 27 december 2026: meten op een echt toestel, met één knop (#264, Claude Opus 5.6)

De grenzen voor het weer (1,0 en 2,0 ms, 10 en 25 MB) zijn **voorlopig**: ze zijn vooraf gekozen en nooit op een telefoon gemeten. De eigenaar wil dat ze uit de praktijk komen.
Daarom is "Rondje meten" uitgebreid tot "Toestel meten". Met `#meten` achter het adres staat het meetscherm meteen open.

| Deel | Wat het doet |
|---|---|
| Rondje | het vaste rondje van een halve minuut, waarin de kijker zelf de scherpte kiest |
| Steeds meer werk | dezelfde vlucht met vaste scherpte en 1, 2, 3, 4, 6, 8, 11 en 15 ms extra werk voor de videokaart per beeld, tot het beeld drie keer achter elkaar inzakt |
| Warm | doorvliegen tot tien minuten na het begin, en dan allebei nog eens |

- **Inzakken** is 8% minder beelden per seconde, of een traagste 5% die een kwart lager ligt dan in de beste stap. Dat is een keuze, geen gemeten grens van wat iemand ziet.
- **Het extra werk wordt op het toestel zelf geijkt.** Zo werkt het ook in een browser die geen tijden van de videokaart geeft. De milliseconden zijn daardoor een schatting.
- **De uitslag** is tekst om te kopiëren, en is er na het eerste rondje al. Er wordt niets verstuurd.
- **Valt de pagina weg,** dan staat in de volgende uitslag waar en na hoeveel seconden. Zo blijkt uit de praktijk of het geheugen past.
- **Geluid kost ook rekentijd.** In de uitslag staat daarom of het tijdens de meting klonk: aan, uit, of welk deel van de tijd.
- **Haperde het ook zonder extra werk,** dan staat er "onrustig" bij.
- **Kosten als je niet meet:** één extra aanroep per beeld die niets doet, en een klein bestand erbij.

### Getoetst

- `node gereedschap/meetproef.mjs`, nieuw: vindt bij nagespeelde toestellen steeds de juiste grens, ook als de eerste stap verstoord is.
- In een browser op telefoonformaat, op de Mac mini, met de knoppen zelf: drie keer helemaal, met één minuut in plaats van tien voor het warm worden. De laatste keer met de eindversie.
  Ook stoppen, afbreken en opnieuw openen, en een scherm van 320 x 568.
- Op een stille computer: 60 beelden per seconde, traagste 5% ook 60, en 8 tot 11 ms ruimte. Draaide Blender van een andere sessie mee, dan was dat 2 tot 8 ms.
  **Dit zijn getallen van een Mac en ze zeggen niets over een telefoon.**

### Nog open

- Niet geprobeerd in Safari, niet op een echte telefoon, en niet met de volle tien minuten.

## 27 december 2026: vier kleine fouten in de kijker hersteld (#266, Claude Opus 5.6)

De review-agent vroeg om de fouten die bij het nakijken van de openbare pagina bleken in één keer te herstellen. De balk "Meer" kwam daar bij het herstellen nog bij. De klank, het model en de beelden van de film zijn
niet veranderd.

| Wat er misging | Waar het door kwam | Voor | Na |
|---|---|---|---|
| "Overslaan" bij de film deed in Safari op een Mac soms niets zolang het model laadde | de tekst van de knop werd bij elke laadstap vervangen | 3 van de 12 klikken kwijt | 0 van de 16 |
| De balk onderin met "Meer" ging daar soms niet open | de tekst in de balk werd twee keer per seconde vervangen | 12 van de 60 klikken kwijt | 0 van de 60 |
| M als allereerste toets zette het geluid in Chrome uit in plaats van aan | elke toets maakt het geluid wakker, en M zette het daarna meteen weer uit | uit | aan |
| In een smal venster liep de regel onder de knoppen onder de geluidsknop door | de regel mocht niet op twee regels staan | mis bij 480 beeldpunten en smaller, op een telefoon bij 320 | twee regels, vrij van de knop |

De tekst wordt nu op zijn plaats gewijzigd, met `schrijf()` uit `film/speler.js`. Ook de knop "Stoppen" van het meetscherm gebruikt die. Een kale proefpagina laat zien dat dat het verschil maakt: vervang je de tekst van een knop terwijl de muisknop
ingedrukt is, dan komen in WebKit 0 van de 12 klikken aan, ook als er dezelfde tekst terugkomt. Wijzig je hem op zijn plaats, dan 12 van de 12. In Chrome maakt het niet uit. Bij de vijf gemiste
klikken op "Meer" die ik nakeek, was de tekst inderdaad tussen het indrukken en het loslaten vervangen.

`gereedschap/geluid/toets_knop.mjs` speelt nu ook M en W als allereerste toets na, in een browser die het geluid meteen begint en in een die er even over doet. Op de code die online staat, geeft hij voor M twee fouten; op
de herstelde code geen.

### Getoetst, met het meetscherm van #264 erbij

De site zoals hij online zou komen: `main` met deze herstellingen. Het model en de film zijn gelijk aan wat er nu online staat; alleen `index.html`, `pagina.js`, `geluid.js`, `film/speler.js` en het nieuwe `meten.js` verschillen.

- **Een bezoeker nagespeeld**, net als vanochtend, in Chrome en in de motor van Safari, op 1280 x 800 en 390 x 760: 84 controles, geen fout. Nieuw erbij: M als eerste toets, en zestig keer klikken op "Meer".
- **In de motor van Safari moesten vijf ritten over.** Andere programma's gebruikten de videokaart, en dan stopt WebKit het proces waar WebGPU in draait. Bij vier ligt een rapport van macOS met
  `WebGPU::crashGPUProcess`; bij de vijfde meldde de pagina zelf dat hij de videokaart kwijt was. Vanochtend gebeurde dat ook met de versie die online staat. De kijker laadt zichzelf dan opnieuw; gebeurt het vlak achter elkaar, dan stapt hij over op de gewone kijker.
- **Het meetscherm met echt geluid**, in Chrome en in de motor van Safari, in de telefoonstand: met `#meten` staat het open, na het eerste rondje is de uitslag er, en daarin staat juist of het geluid aan of uit
  was. Kopiëren, stoppen (na 2 tot 3 seconden) en sluiten werken. Alleen het eerste deel is gedraaid, niet de hele meting van dertien minuten.
- **Geluid kost geen beelden**, gemeten met dat meetscherm in de motor van Safari, in de telefoonstand, met een videokaart die niemand anders gebruikte: 60 beelden per seconde met geluid, en twee keer 60 zonder. De
  traagste 5% was 49 met geluid, en 52 en 54 zonder. De vierde meting brak af: macOS sloot de pagina, omdat het geheugen van deze Mac op was (`JETSAM_REASON_MEMORY_IDLE_EXIT`).

Niet getoetst: een echte telefoon. De getallen hierboven komen van een Mac mini en zeggen niets over een telefoon.

## 27 december 2026: het levende weer in de volledige kijker, als proef (#264, Claude Opus 5.6)

Zon, lucht, wolken, schaduw, weerkaatst licht, spiegelbeelden, lampen en mist volgen nu één moment en één soort weer. **De schakelaar staat uit.** Hij zit in "meer": Levend weer
(proef). Pas als je hem aanzet, haalt de pagina de code en het licht op (ongeveer 2,3 MB). In het adres kan het ook: `#levend&tijd=1937-06-21T19:15Z&soort=licht&tempo=60`. De tijd is
wereldtijd, de soort een van de zes uit `weer.js`, en tempo is hoeveel keer zo snel de zon loopt; zonder tempo staat hij stil.

### Hoe het werkt

- **Weerkaatst licht** (`weerlicht.js`, `gereedschap/licht_raster.py`): een grof raster, 4 m buiten en 2 m in de hal, van 24 berekende zonnestanden. Voor elke zon mengt de kijker hoogstens
  drie standen, verdeeld over een paar beelden. De fijne tekening komt uit de lichtkaart die er al was.
- **Lampen** zijn apart berekend, met een zwarte hemel. Een eerste poging trok twee berekeningen van elkaar af; de ruis daarvan liet 's nachts het dak oplichten.
- **Spiegelbeelden:** in het rondom-beeld uit Blender krijgt elk punt met precies de kleur van de oude lucht de lucht van nu. Gebouwen en grond worden als geheel lichter of donkerder.
- **Mist** ligt over de gebouwen, niet over de hal als je daar staat. **Onder de horizon** ligt nu land dat meekleurt en donker wordt, zonder huizen of bomen.
- **Meten:** "Toestel meten" doet het rondje zonder weer, met weer, met een snelle zon en nog eens zonder, en zoekt met en zonder weer hoeveel werk erbij past. Dat duurt ongeveer 16 minuten.

### Hoe goed klopt het weerkaatste licht?

Verschil met de volledige berekening in stops, met het hemellicht erbij. Elke stand is getoetst zonder dat hij zelf meedeed, dus met grotere gaten dan in de kijker. Alleen t1 zit ook in de
kijker niet in het raster. De eis uit ronde 1 is 0,25, 1,0 en 1,5, en gold voor alle onderdelen samen. Hier staan buiten en hal apart.

| Zon (azimut, hoogte) | Buiten: helft, lichte plekken 95%, alles 95% | Hal: helft, lichte plekken 95%, alles 95% |
|---|---|---|
| t1: 150, 48 (middag) | 0,03, 0,43, 0,82 | 0,22, 0,88, 0,89 |
| h3: 180, 38 | 0,02, 0,35, 0,79 | 0,05, 0,56, 0,55 |
| k6: 145, 16,5 | 0,02, 0,31, 0,42 | **0,35, 1,88, 1,81** |
| l5: 180, 13 | 0,05, 0,28, 0,56 | **0,44, 1,36**, 1,34 |
| m1: 130, 14 | 0,02, 0,25, 0,41 | **0,39, 1,73, 1,64** |
| m2: 250, 13 | 0,04, 0,35, 1,07 | **0,34, 1,65, 1,64** |
| k8: 264, 8 | 0,04, 0,31, 0,82 | 0,23, **1,08**, 1,08 |

- **Buiten haalt de eis overal, de hal niet bij een lage zon.** Daar vallen vlekken zonlicht door de ramen, en die verschuiven meters tussen twee standen. Een raster van 1 m hielp nauwelijks.
  Het is wel steeds beter dan de lichtkaart van nu laten staan: die zit er in dezelfde toetsen 1,06 tot 3,25 naast (alles, 95%).
- **De zon loopt zonder sprong:** over vijf dagen is de grootste verandering 0,2% per halve seconde, en die krimpt mee met de tijdstap. Hij staat hoogstens 7,8 graden buiten de berekende
  standen, bij zonsopkomst op 21 juni.

### Wat kost het?

Een hele meting op telefoonformaat (780 x 1688), op een Mac mini M1 zonder ander werk op de videokaart, met één minuut warm worden in plaats van tien:

| | Beelden per seconde, traagste 5% | Scherpte | Past er nog bij |
|---|---|---|---|
| Zonder weer | 60, 60 | 100% | 11 ms |
| Met weer | 60, 60 | 100% | 6 ms |
| Met weer, zon 60 keer zo snel | 60, 60 | 100% | niet gemeten |
| Nog eens zonder weer | 60, 60 | 100% | |
| Warm, zonder en met weer | 55, 25 en 60, 60 | 75% en 100% | 8 en 6 ms |

- **Voorlopig:** dit is een Mac, geen telefoon. Het weer neemt een deel van de speelruimte. Of een telefoon die heeft, moet daar blijken.
- **Warm zonder weer haperde het**, terwijl het met weer goed ging. Dat komt dus niet door het weer; waardoor wel, is niet uitgezocht.
- **Geheugen:** 23,8 MB erbij (lucht 15,6, spiegelbeelden 6,3, weerkaatst licht 1,9), plus ongeveer 5 MB werkgeheugen. De grenzen uit ronde 1 waren 25 en voor een telefoon 10 MB. Een telefoon krijgt een
  kleinere koepel, maar dat totaal is niet gemeten.
- **Eén keer viel de videokaart weg** tijdens een meting, terwijl Blender en het lichtprogramma ernaast draaiden en het geheugen krap was. Twee hele metingen daarna gingen goed, en vijftien keer aan- en uitzetten
  ook: alle texturen worden vrijgegeven. De oorzaak is niet gevonden.

### Getoetst

- **Uit is gelijk aan `main`:** op plein, hal, onder de kap en van boven, met vaste scherpte. Het verschil is niet groter dan tussen twee keer dezelfde pagina openen.
- `toets.mjs`, `toets_licht.mjs` (nieuw) en `meetproef.mjs` (uitgebreid) gaan goed. De schakelaar is bediend op 390 x 844.

### Nog open

- Meten op een echte telefoon en in Safari, en daarna de gemeten grenzen in het issue.
- Het raster en de volledige berekening blind naast elkaar laten beoordelen.
- De hal bij een lage zon, en perron, tunnel en hal in de spiegelbeelden: die worden alleen als geheel lichter of donkerder.
- 's Nachts zijn er geen sterren. (De straatlantaarns verlichten het plein sinds de aanvulling hieronder.)
- Regen heeft nog geen druppels en maakt de straat niet nat (ronde 3), en er is nog geen bediening voor tijd en soort weer (ronde 4).

### Hersteld: te licht na een sprong in de tijd (#264, Claude Opus 5.6)

Na een sprong, bijvoorbeeld naar 1937-03-20T17:45Z, was het beeld seconden lang overbelicht. Gevonden door de review-agent. De eerste metingen van de lucht lazen de koepel voordat die met de
nieuwe zon was gerekend: 60 keer te donker. Daarna kroop de belichting met de trage volger terug. Nu telt een meting pas als de hele koepel klaar is, tellen metingen van vóór de sprong niet mee, en begint
de belichting zolang opnieuw. Bij aanzetten wisselt de kijker pas als het licht klopt.

| Belichting (stops) | Vlak na de sprong | Eindwaarde |
|---|---|---|
| Eerst | 6,4 | 3,2 na ruim 2 seconden, en langer als het toestel druk is |
| Nu | 2,9 na 0,1 s, 3,1 na 0,4 s | 3,2 |

Ook getoetst: van avond naar nacht, van nacht naar een zomermiddag, en uit en weer aan. Alleen in Chromium op de Mac.

### De lantaarns verlichten het plein (#264, Claude Opus 5.6)

's Nachts gloeiden de lampen, maar bleef de straat eronder donker. Dat had twee oorzaken:

- **Straat en stoep telden niet mee.** Het lampdeel van het raster kwam alleen uit monsters op muren, daken, perron en hal. Kasseien, trottoir, trottoirband en terrein zijn nu apart berekend (hemel met lampen, en
  alleen lampen; 512 stralen, samen 6 minuten) en gaan met `licht_raster.py grond` in het lampdeel. Alleen `weer_vast.bin` verandert; de 24 zonnestanden zijn gelijk gebleven.
- **De nacht was te licht.** De nachthemel gaf 0,74 lux op de grond, ongeveer drie keer volle maan, en de belichting stond tegen haar grens van 9 stops. Nu 0,22 lux, ongeveer volle maan, met een grens van 10,5.

**Hoe sterk waren de lampen?** De sterkte in het model is niet veranderd. Berekend geeft die onder de masten ongeveer 7 tot 12 lux, naar schatting lampen van rond de 150 watt.

- Provinciale Geldersche en Nijmeegsche Courant, 19 december 1932 (http://resolver.kb.nl/resolve?urn=MMRANM02:000029868:mpeg21:a0055): in de **hele stad** worden lampen van 100, 150, 200 en 300 watt bij vervanging 75, 100, 150 en
  200 watt; in de hoofdverkeerswegen blijft de sterkte. Het bericht gaat niet over het Stationsplein zelf. Voor het plein is dit dus een aanname: **betrouwbaarheid C**.
- Dezelfde krant, 19 april 1939 (http://resolver.kb.nl/resolve?urn=MMRANM02:000034259:mpeg21:a0067): de raad geeft geld voor betere verlichting van het **Stationsplein**. Een lampsterkte staat er niet bij. Wel een aanwijzing dat het
  plein in het peiljaar matig verlicht was.
- De omrekening van modelsterkte naar lux is geschat uit de zon op 19 graden hoogte, en die van lux naar watt met een gewone gloeilamp. Het is geen meting.

Getoetst: dag, schemer en de kijker zonder weer zijn gelijk gebleven (gemiddeld hoogstens 0,5 van 255 verschil). Laat in de schemering is het beeld lichter, door de ruimere belichting. Alleen in Chromium op de Mac.

**Hoort het weer bij het model?** `delen_site.mjs` nam `weer.json` mee zonder te kijken. Nu stopt hij als het raster niet op dit model getoetst is, of bij een andere zon is berekend. `licht_raster.py past` doet die toets:
liggen alle onderdelen waar het raster licht heeft, en staat er geen raster bij muren die weg zijn? Getoetst op een klein nagemaakt gebouw: een schuurtje erbij, een vleugel weg, een verdieping erop en een andere zon worden
geweigerd; een muur die 0,1 m verschuift en nieuwe ornamenten mogen. Bij een ornament op een kale muur missen de vlakken die omlaag of opzij wijzen weerkaatst zonlicht; dat meldt hij per onderdeel. Op het echte
model van 26 december 07:36 uur past het raster, zonder LET OP. Dat is ook het model waar het raster van gemaakt is; de eerste echte proef is het model met de nieuwe ornamenten.

Nog open: er is geen maan die licht en schaduw geeft, dus elke nacht is even licht. De lantaarns branden de hele nacht; in 1932 ging de avondverlichting in de binnenstad om 23 uur uit.

## 27 december 2026: kijker en model los van elkaar plaatsen, en de hele meting (#266, Claude Opus 5.6)

Het model staat online in `proef-volledig/data/`, de kijker in de rest van die map. `publiceer.sh` verving altijd alles tegelijk. Werken twee sessies eraan, de een aan het model en de ander aan de kijker, dan zette
de laatste de helft van de eerste terug. Nu kan het ook per helft:

| Achter `publiceer.sh "<bericht>" proef-volledig` | Wat er verandert |
|---|---|
| `alleen-code` | de kijker en de film; het model blijft zoals het op dat moment online staat |
| `alleen-model` | alleen `data/`; de kijker eromheen blijft staan |

Was iemand anders net eerder, dan haalt het script op wat er dan staat en doet het opnieuw. Het geluid staat ook in `data/`. Klinkt de site, dan weigert het script daarom een model zonder geluid, ook als je alles plaatst.

Getoetst op een nagemaakte website, dus zonder iets online te zetten: 22 controles, geen fout. Een ervan plaatst een ander model precies tussen het ophalen en het pushen; daarna staan het nieuwe model en de nieuwe
kijker er allebei.

### De hele meting van "Toestel meten"

Voor het eerst met de volle tien minuten, op de site zoals hij online zou komen, in Chrome in de telefoonstand en met het geluid aan. Hij loopt in 12,5 minuten uit. Het geluid is 375 keer gecontroleerd en was nooit stil,
de uitslag laat zich kopiëren, en er waren geen fouten.

| | Beelden per seconde | Traagste 5% | Scherpte | Op de videokaart |
|---|---|---|---|---|
| Rondje | 60 | 60 | 90% | 421 MB |
| Rondje, warm | 34 | 15 | 52% | 419 MB |

Dat geheugen is wat de kijker zelf op de videokaart heeft staan, en dat blijft gelijk. Hoeveel de browser als geheel gebruikt, is hier niet gemeten. Dat het beeld halverwege inzakte, kwam waarschijnlijk door een ander
programma dat de videokaart gebruikte: zonder iets te veranderen haalde hij kort daarna weer 60, ook met 15 ms extra werk. Dat is niet nagemeten. Dit zijn getallen van een Mac en ze zeggen niets over een telefoon.

### Opent WebKit op de Mac geen enkele pagina?

De hele meting in de motor van Safari lukte niet meteen: elke pagina bleef `about:blank`, zonder verzoek aan de server. WebKit vraagt vóór elk nieuw adres aan `akd`, de dienst van macOS voor het Apple-account, of die het
aanmelden wil overnemen. Die dienst gaf sinds 10.58 uur geen antwoord meer, kort nadat het geheugen van de Mac op was. Zoek de fout dan dus niet in de kijker.

Een eigen proefprogramma met `WKWebView` kan die vraag overslaan: zet `extensibleSSOEnabled` uit in de `WKPreferences`. Met dezelfde pagina op hetzelfde moment: zonder blijft hij leeg, met gaat hij meteen open.

## 27 december 2026: een proef in de motor van Safari zette de Mac vast (#266, Claude Opus 5.6)

Tussen 10.42 en 15.52 uur ruimde macOS het geheugen van de videokaart niet meer op. Elke bouw in Blender en elke bak liet daardoor alles achter wat hij op de videokaart had staan. Dat ging naar het wisselgeheugen, en
dat vulde de schijf. Alleen een herstart van de Mac hielp.

**Waar het door kwam.** Ik speelde een bezoeker na in WebKit, terwijl een andere sessie licht bakte op de videokaart. Krijgt WebKit de videokaart dan te lang niet, dan laat het zijn eigen videokaartproces crashen
(`WebGPU::crashGPUProcess`). Dat was die ochtend al vaker gebeurd en kwam steeds goed, dus probeerde mijn script het gewoon opnieuw. Om 10.42 uur bleef zo'n gecrasht proces in het afsluiten hangen, en ook `kill -9` hielp
niet. Waarom juist die keer, weet ik niet.

| | Voor de herstart | Erna |
|---|---|---|
| Gestopte programma's die nog op de videokaart stonden | 285 | 0 |
| Toegewezen geheugen van de videokaart | 47,8 GB | 1,0 GB |
| Wisselgeheugen in gebruik | 23 GB | 0 |
| Een proefprogramma dat 64 MB op de videokaart zet en netjes stopt | die 64 MB blijft staan | alles wordt opgeruimd |

De volle schijf bij het bakken van die middag kwam waarschijnlijk hierdoor, en de vastgelopen dienst `akd` (zie hierboven) ook. Bewezen is dat niet. Na de herstart antwoordt `akd` weer.

**Zo herken je het.** Er staat dan een `(com.apple.WebKit)` in deze lijst, van een proces dat al minuten in het afsluiten hangt:

```bash
ps -axo stat,etime,command | awk '$1 ~ /E/'
```

**Zo voorkom je het:**

- Test niet in WebKit zolang iemand anders de videokaart gebruikt.
- Crasht WebKit, probeer het dan niet nog eens, maar kijk eerst of er iets hangt.
- Hangt er iets, bouw en bak dan niet verder. Dat maakt het erger.

Mijn proefprogramma dwingt de eerste twee nu af: het begint niet als er zwaar werk op de videokaart draait, en na een crash weigert het tot iemand heeft gekeken.

## 27 december 2026: de herstelde kijker staat online (#266, Claude Opus 5.6)

Sinds 16.08 uur staat de kijker uit `02bb6eed` online, als `ca3b17e8` op `gh-pages`: de vier herstelde fouten en het meetscherm van #264. Terug naar de vorige stand kan met `6ac049bd`.

- **Alleen de kijker is geplaatst**, met `alleen-code`. Er veranderden twaalf bestanden. `data/`, met het model van 26 december en het geluid, is op de byte gelijk gebleven.
- **Het levende weer zit er niet in.** Dat staat wel in `main`, dus is de kijker gebouwd uit de stand van ervoor.
- **Vooraf geoefend** met het echte plaatsscript op een kopie van de echte website, waarbij een map op deze Mac voor GitHub speelde. De uitkomst was dezelfde als daarna op de echte site.

Daarna op de openbare pagina nagekeken:

- De pagina was binnen twee minuten opgebouwd. Alle 31 bestanden van de kijker zijn gelijk aan wat is geplaatst.
- Eén bezoek in Chrome op telefoonformaat, vanaf `/proef/`: de film gaat over in het model, na de eerste tik is er geluid, uit en weer aan werkt, en in de hal is de nagalm 4,9 s tegen 1,9 s op het plein. Geen
  fouten, en elk bestand kwam binnen.
- Met `#meten` achter het adres gaat het meetscherm vanzelf open, maar pas als de laatste foto van de film helemaal in het model is overgelopen. De review-agent zag het binnen 18 seconden nadat de film was
  overgeslagen, op telefoonformaat in Chromium. "Begin met meten" startte daar ook.

**Niet nagekeken:** de motor van Safari, omdat de videokaart in gebruik was, en een echte telefoon.

## Levend weer, ronde 3: regen (issue 264) — 2026-12-27, Claude Opus 5.6

Het weer kan nu regenen, en de straat reageert daarop. Zes soorten weer werken: helder, licht bewolkt, zwaar bewolkt, mist, regen en opklaring.

- **Water op straat** (`water` en `natheid` in `weer.js`): regen vult eerst een laagje op de stenen en dan de kuilen. Zon en wind drogen dat weer op, de stenen eerder dan de plassen. Een keuze op het oog (C).
- **Natte stenen** (`vast` in `shaders.js`): donkerder en gladder, op alles wat naar boven ligt en genoeg open lucht ziet. Hoeveel lucht een plek ziet stond al in de lichtkaart: de straat ziet meer dan 0,7, onder de luifel de helft, onder de perronkap hoogstens een derde. Zo blijft het daar droog.
- **Plassen**: de plekken uit het gebakken model. Ze groeien en drogen op, met kringen van druppels tot 14 m.
- **Vallende regen** (`regen.js`): vier gordijnen op 1,8 tot 22 m, vast in de ruimte, achter wat er staat en niet onder een dak. Daarvoor is er een dakkaart uit het model: `weer_dak.bin`, 13 kB.
- **Lantaarns in natte keien**: de acht dichtstbijzijnde van de twintig bollen, alleen in het donker. Er wordt niet gekeken of er een gebouw tussen staat.

Onderweg gevonden en hersteld, alles in het levende weer dat nog niet online staat:

| Fout | Oorzaak | Oplossing |
|---|---|---|
| Lamplicht was groen in een bewolkte nacht (zat al in PR 279; die nacht was alleen bij helder weer bekeken) | het reliëf komt uit de verhouding van twee waarden die dan zo klein zijn dat het afronden per kleur meetelt | een ondergrens van 3e-5 |
| Dunne draden vielen bij regen in stukjes uiteen (gezien door de review-agent) | bij regen gold het hele beeld als veranderlijk, en telden er maar 9 beelden mee in plaats van 400 | alleen de straat binnen 14 m, waar kringen in de plassen lopen, telt kort mee; de rest stapelt door. In beeld gecontroleerd |
| Stoepranden lichtten bij regen op als een witte lijn (gezien door de review-agent) | tegels en kasseien spiegelen het rondom-beeld van het plein, met het station erin; de stoeprand gebruikte het algemene buitenbeeld, met vooral lucht. Gemeten op dezelfde plek: 0,195 tegen 0,039. Een eerdere verklaring, een ontbrekend vlies water, bleek in beeld niet de oorzaak | `trottoirband` en `bandvoet` gebruiken nu ook het beeld van het plein (`motor.js`) |
| Grijze waas onder de perronkap bij regen en mist | nevel kreeg ook onder een dak het volle daglicht | onder een dak nog 0,12 daarvan |
| Oranje plassen onder een grijze lucht | muren in het spiegelbeeld hielden de avondzon van de bak | per richting het licht van nu tegen dat van toen |

**Gemeten** op een Mac mini M1 in Chromium zonder scherm, 1280 x 720, met het model van 27 december (16.47 uur) en een vrije videokaart: vijf rondes om en om, mediaan per beeld. Zonder levend weer 7,8 ms; zwaar bewolkt overdag 7,1 en 's avonds 7,4; regen overdag 7,7 en 's avonds 7,6. Regen kost dus 0,3 tot 0,6 ms. Zwaar bewolkt is goedkoper dan het gewone beeld, vermoedelijk doordat er dan geen zonneschaduw is. Geheugen voor het weer: 24,3 MB. Op een telefoon is het nog niet gemeten. Zonder levend weer is het plein gelijk aan main: 0,12 tot 0,17 van 255 verschil, tegen 0,12 tussen twee opnames van main.

## 27 december 2026: het volume volgt de wind, en de bomen ruisen op de vlagen in beeld (#266, Claude Opus 5.6)

De sessie van het levende weer (#264) vroeg of het windgeluid goed klinkt tot 8 m/s. Dat was niet zo. Online speelt het niet: daar waait het hoogstens 6 m/s.

**De fout.** Het volume volgt alles wat aanhoudend klinkt, zoals de stad en de bladeren (`mengen` in `klank.js`). Daarbij rekende het met een vaste wind. Bij harde wind werden de bladeren en de verte dus luider,
maar ging het volume niet omlaag. De grens in de motor moest het dan inhouden, en dat klinkt geknepen.

Hoe vaak de grens meer dan 1 dB inhoudt, en hoeveel hoogstens, stilstaand:

| Wind | Plein, eerst | Plein, nu | Perron, eerst | Perron, nu |
|---|---|---|---|---|
| 3 m/s | nooit | nooit | nooit | nooit |
| 6 m/s | 1%, 1,9 dB | nooit | nooit | nooit |
| 8 m/s | 19%, 6,1 dB | nooit | 9%, 4,0 dB | nooit |
| 12 m/s | 100%, 9,5 dB | nooit | 100%, 11,5 dB | nooit |
| 18 m/s | 100%, 17,9 dB | 1%, 1,7 dB | 100%, 20,2 dB | 0%, 0,9 dB |
| 25 m/s, het meeste dat het weer kan geven | 100%, 23,4 dB | 20%, 4,2 dB | 100%, 26,4 dB | 6%, 3,2 dB |

Bij 3 m/s klinkt alles precies als eerst. Bij 6 m/s, de stand "bewolkt" online, gaat het volume op het plein nu 5,6 dB omlaag: de bladeren blijven voorop, de vogels en je eigen stappen worden zachter. Een vlaag hoor je nog
helemaal: het volume volgt de gewone wind, niet elke vlaag.

**Wordt het niet te hard of te zacht?** Van 3 naar 8 m/s wordt het bij je oor op het perron 12 dB luider en op het plein 8,5 dB, waar bij weinig wind de vogels al meetellen. Drie veldmetingen geven 10, 22 en 34 dB; de bron
staat bij `[geluid.verte]` in `geluid.toml`.

**Dezelfde vlagen als in beeld.** In het levende weer buigen de bomen op vlagen die over het plein trekken. `geluid.wind(m/s, klok)` neemt nu de klok van die bomen aan, en rekent dan met dezelfde som. Zo ruist een boom als hij
buigt. Zonder klok, zoals online, komen de vlagen uit een tabel met toeval, net als eerst. De motor heeft een eigen klok en krijgt om de 5 seconden bericht om gelijk te blijven, geen bericht per beeld.

Getoetst met het nieuwe `toets_klank.mjs wind`, zonder browser:

- wat `klank.js` denkt dat harder waaien doet, klopt binnen 1,5 dB met het gemaakte geluid, van 1 tot 25 m/s
- tot en met 12 m/s hoeft de grens op het plein, onder de luifel, in de hal en op het perron nooit in te grijpen
- de som van de vlagen is gelijk aan die op de tak van het levende weer (`claude/g0228-wind`, `19e69e02`): 0 verschil. Zodra die in `main` zit, kijkt de toets dat elke keer na
- een minuut met een hapering van 0,4 s in het beeld: binnen 3 s lopen de klok van het beeld en die van het geluid weer gelijk, verder zijn ze hoogstens 0,02 s van elkaar. Het ruisen verspringt niet

Met opzet ingebouwde fouten, een andere vlaag en een volume dat de wind niet volgt, vindt de toets allebei. `toets_klank.mjs` galm, lopen, grens, geluiden en wat, en `toets_knop.mjs`, slagen ook.

**Niet nagekeken:** hoe het klinkt in een browser met het levende weer erbij. Dat kan pas als de tak van #264 in `main` zit en de videokaart vrij is. Regen heeft nog geen geluid; dat is de volgende stap.

## 27 december 2026: regen (#266, Claude Opus 5.6)

Het levende weer (#264) krijgt regen in beeld, met druppels en een natte straat. Nu heeft die regen ook geluid: `geluid.regen(mm per uur, stenen, plassen)`, zoals de pagina op `claude/g0228-wind` het al
aanroept. Online verandert er niets: daar regent het nog niet.

**Regen komt niet uit een punt, maar klinkt overal waar hij neerkomt.** `ruimte.js` kijkt daarom op 120 plekken om je heen, tot 23 m ver, of het er regent en of je die plek kunt horen. Verder weg kijkt het per
windrichting. Wat je hoort, zijn drie dingen:

- **de grond**, tot 150 m ver: vier bronnen, een per windstreek. In de hal komt de regen dus door de open deuren naar binnen, en van die kant
- **een dun dak boven je**, van onderen: de kap, het middenperron en de luifel. Of een dak dun is volgt uit het model: hoogstens 0,6 m dik, met niets dan lucht erboven. Samen rekent het met bijna 8.000 m²
- **losse druppels** dichtbij, elk op zijn eigen plek: tot 6 m op steen, op gras en in water, tot 11 m op een dun dak en van de rand van een afdak, en op je eigen hoofd en schouders als je buiten staat. Een rand druipt nog
  ongeveer een minuut na

Verder smakken je stappen op natte stenen en plonzen ze soms in een plas, alleen waar de lucht open is. Vogels roepen in de regen veel minder vaak, en het volume gaat mee met de regen, net als met de wind.

**Hoe luid.** Bij 4 mm per uur, wat het levende weer "regen" noemt, een minuut lang gemeten in het gemaakte geluid, in dB(A) bij je oor:

| Plek | Droog | Regen |
|---|---|---|
| Stationsplein | 51 | 56 |
| Hal, bij de open deuren | 45 | 51 |
| Hal, midden | 35 | 41 |
| Wachtkamer | 33 | 35 |
| Tunnel naar de perrons | 37 | 51 |
| Perron | 39 | 54 |

Bij tien keer zo veel regen wordt het 17 dB luider. Dat is gemeten aan daken, net als de klank van het getrommel op golfplaat; de bronnen staan in `geluid.toml`. **Een meting van regen op straat is niet gevonden**, dus het
niveau op het plein is een schatting tussen twee waarden, met betrouwbaarheid C.

**Wat niet werkte**, voor wie hier verder aan werkt. De geluidsherkenner van macOS luisterde steeds mee:

- Gladde ruis hoort hij als een waterval. Pas met korrels erin, een kort ruisje per dikke druppel, wordt het regen.
- Een druppel op een dak als toon klinkt als een trein. Een plaat trilt in honderden tonen tegelijk, dus ook daar is elke tik nu ruis.
- Een plons van alleen ruis klinkt als een rotje. Met losse luchtbelletjes die elk een toontje geven, hoort hij lopen door water.

Op het plein hoort hij nu regen, met 75% zekerheid. **Onder de kap en op het perron hoort hij eerder "water" of "zee".** Daar is de nagalm van al dat dak samen sterker dan de tikken vlak boven je, en vloeit het in elkaar over. Dat
volgt uit de berekening. Of het in het echt ook zo klonk, is niet na te gaan.

**Opnieuw in `galm.bin`.** De regen klinkt pas als `galm.bin` hem kent. Dat kan zonder videokaart en in een tel: `THREE_DELEN=<map> node galm.mjs geluiden`. Hoe het station galmt verandert daar niet van. De volgorde van plaatsen maakt niet uit:
oude code met een nieuwe `galm.bin` en nieuwe code met een oude hebben gewoon geen regen. Een volledige bouw doet het vanzelf goed.

Getoetst met het nieuwe `toets_klank.mjs regen`, zonder browser en zonder videokaart:

- op veertien plekken klopt het gemaakte geluid binnen 2,5 dB met de berekening, en word je alleen nat waar de lucht open is
- harder regenen maakt het zo veel luider als de bron zegt, en het volume rekent met hetzelfde
- stopt de bui, dan is het op het plein na 8 s stil, en na twee minuten zijn ook de bronnen weg
- de grens in de motor hoeft tot en met 20 mm per uur nergens vaker dan 2% van de tijd in te houden
- op een M1 kost de regen de motor ongeveer 2% van een rekenkern extra, en `ruimte.js` 0,2 ms per keer

Elf met opzet ingebouwde fouten vindt de toets allemaal, zoals een dak dat niets tegenhoudt of regen die uit de verkeerde windstreek komt. `toets_klank.mjs` hoofd, galm, lopen, grens, wind, geluiden en wat, en `toets_knop.mjs`,
slagen ook. Zonder regen klinkt alles op de bit gelijk aan eerst.

De weercode van `claude/g0228-wind` (`19e69e02`) heeft op die manier, zonder beeld, een bui van vijf minuten gemaakt. Dat gaf geen fouten, en ongeveer één bericht per seconde naar de motor.
`toets_knop.mjs` speelt nu ook na dat het al regent als je het geluid aanzet, dat je het in de regen uit en weer aan zet, en dat de motor in de regen opnieuw begint.

**Niet nagekeken:** hoe het klinkt in een browser met het levende weer erbij, en wat het op een telefoon kost. Dat kan pas als #264 in `main` zit en de videokaart vrij is.

## 27 december 2026: harde wind klinkt als wind, en bladeren als bladeren (#266, Claude Opus 5.6)

Bij harde wind leek het ruisen soms op een vliegtuig of een motor. In het levende weer (#264) waait het vaker hard dan in de kijker die nu online staat, dus daar viel het meer op.

- **Bladeren volgen een meting.** Eerst was de klank op het gehoor gekozen. Nu volgt hij de gemeten klank van een esp, binnen 1 dB in elk octaaf (`[meting.blad]` in `geluid.toml`). De esp is een populier, en die staat ook in het
  model. Van iep, linde, plataan en robinia is geen meting gevonden. Hoe snel de bladeren fladderen is gekozen, daar is ook geen meting van.
- **De wind rommelt en huilt.** Onder de stad zit een laag gerommel met twee holle tonen, rond 540 en 740 Hz, die in een vlaag iets omhoog gaan. Dat is een keuze: een meting van wind om een station is niet gevonden.
- De sterkte en de groei met de wind zijn gelijk gebleven.

De geluidsherkenner van macOS luisterde mee, met alle geluiden van het station erbij, op twaalf plekken en vijf keer met ander toeval dan bij het zoeken. Zijn zekerheid in procenten:

| Plek en wind | Wind | Ruisende bladeren | Motor of vliegtuig |
|---|---|---|---|
| Plein, 8 m/s | 41 → 48 | 30 → 42 | 8 → 6 |
| Plein, 12 m/s | 41 → 55 | 19 → 41 | 15 → 15 |
| Naast een boom, 8 m/s | 49 → 56 | 29 → 34 | 19 → 12 |
| Hal, 8 m/s | 44 → 58 | 33 → 50 | 5 → 6 |
| Perron, 8 m/s | 37 → 47 | 21 → 27 | 4 → 12 |
| Perron, 12 m/s | 41 → 53 | 24 → 31 | 4 → 12 |

**Op het perron hoort hij iets vaker een motor**, en vaker gezwiep. Bij weinig wind verandert er bijna niets. De herkenner is een hulpmiddel; het oor beslist.

**Wat niet werkte.** Los zoeken naar een mooi blad of een mooie wind: in de hele mix, met vier bomen en galm, klonk dat slechter dan wat er was. Een toon die gelijk met de wind omhoog loopt, wordt een optrekkende motor. Tikkende
bladeren, of zeven losse banden in plaats van drie, maakten het niet beter.

**Ook gedaan**

- `delen_site.mjs` weigert een site met levend weer als er in `galm.bin` geen regen zit. Dat gold voor de vorige ronde als iets om zelf aan te denken.
- Het geluid van het nieuwe model (gebouwd 27-12, 16.47 uur) is nagekeken: in hal, wachtkamer, tunnel en onder de kap verandert de nagalm hoogstens 0,3 s. De tunnel komt in het gemaakte geluid 10,4% boven de berekening uit. De
  grens in `toets_klank.mjs galm` is daarom van 10 naar 12% gegaan, en die in `regen` van 2,5 naar 3 dB.
- `toets_klank.mjs geluiden` bewaakt de klank van de bladeren, en `wind` ook windstil weer. Zeven met opzet ingebouwde fouten vinden ze allemaal. Alle andere geluidstoetsen slagen, op het nieuwe model.

**Niet nagekeken:** in een browser en op een telefoon.

## 27 december 2026: het volledige model met het nieuwe beeldhouwwerk online (#192, Claude Opus 5.6)

Tim vroeg het werk aan de ornamenten nu af te ronden en live te zetten. Het model is opnieuw gebakken uit 182c6e59, met de ornamenten van #251 tot en met #257. Alleen de laatste bouwstap, het inpakken in
delen, is daarna nog eens gedaan met c0d8dc82 (zie "Een zwarte streep in de hal"). Aan de kijker is niets veranderd: op de site is alleen `proef-volledig/data` vervangen (`publiceer.sh ... alleen-model`).
Het levende weer (#264) is niet meegegaan: daar beslist Tim nog over.

### Wat het beeldhouwwerk kost

| | Vorige model (c2dcf4f7) | Nu (c0d8dc82) |
|---|---|---|
| Driehoeken in het model | 6,66 miljoen | 13,41 miljoen |
| Vorm, in blokjes met alle niveaus | 214,0 MB | 389,5 MB |
| Licht en textuur | 130,5 MB | 131,3 MB |
| Eerste bezoek met een telefoon | 294 MB | 377 MB |
| Eerste bezoek met een computer | 383 MB | 386 MB |
| De hele site | 847 MB | 1.027 MB |
| De hele site zoals GitHub hem telt (ingepakt) | 750 MB | 930 MB |

Het zwaarst zijn wat vaak terugkomt: de 765 kopjes in het fries (1,66 miljoen driehoeken), de 32 kapitelen op de gaanderij (1,59 miljoen) en de 32 knoppen in het gewelf (0,77 miljoen). Elk exemplaar telt
helemaal mee, want elk heeft zijn eigen gebakken licht.

**De grens van GitHub Pages** is 1 GB. In de code van de plaatsing (actions/deploy-pages) staat hoe er geteld wordt: het ingepakte geheel mag hoogstens 1.073.741.824 bytes zijn. Dat getal staat na elke
plaatsing in het log van "pages build and deployment" ("Final size is ... bytes"). Er kan nu nog ongeveer 143 MB bij.

### Snelheid en geheugen

Gemeten op de Mac, in Chrome zonder venster, op telefoonformaat (402 x 874 punten, dpr 3) en computerformaat (2434 x 1520). Oud en nieuw model met dezelfde kijker.

| | Telefoon oud | Telefoon nieuw | Computer oud | Computer nieuw |
|---|---|---|---|---|
| Eerste beeld | 1,0 s | 0,9 s | 1,3 s | 1,1 s |
| Rondje langs alle standpunten | 60 beelden/s | 60 beelden/s | 60 beelden/s | 60 beelden/s |
| De traagste 5% daarvan | 60 beelden/s | 60 beelden/s | 57 beelden/s | 57 beelden/s |
| Scherpte (als het druk wordt tekent de kijker iets minder beeldpunten) | 99% | 99% | 87% | 84% |
| Videokaart per beeld | 6,9 ms | 7,1 ms | 13,5 ms | 13,4 ms |
| Geheugen voor de videokaart | 426 MB | 429 MB | 1.019 MB | 1.168 MB |
| Kiezen wat er getekend wordt (processor) | 1,7 ms | 1,8 ms | | |

De kijker houdt op een telefoon hoogstens 131 MB vorm vast, hoe zwaar het model ook is. Daarom kost dubbel zoveel detail bijna geen geheugen, maar wel meer om op te halen. In de motor van Safari op de Mac,
als telefoon geopend, gebruikt de pagina na het laden evenveel als eerst (556 MB) en tijdens het laden even wat meer (939 tegen 871 MB). Op een echte telefoon is het nieuwe model nog niet gemeten.

### Een zwarte streep in de hal

Bij het vergelijken van het oude en het nieuwe model bleek de natuurstenen lijst onder de gaanderij van de hal zwart te worden zodra je er een paar meter vandaan staat. Van dichtbij was hij goed.

- **Oorzaak.** De lijst loopt door de kapitelen en achter de sluitsteen langs. De hoekpunten die daar in het steen zitten kregen bij het bakken bijna geen licht. Normaal herkent de bakker zo'n punt, omdat
  de stralen op achterkanten stuiten, en dan krijgt het later het licht van zijn buren. Het nieuwe kapiteel bestaat uit losse bladeren, en daartussen zien de stralen ook voorkanten. Je ziet die punten zelf
  niet, maar de kijker tekent op afstand een eenvoudigere versie met minder hoekpunten. Daarin bleven juist de zwarte punten over, en dan kleurt de hele lijst mee. Het vereenvoudigen merkt dat nauwelijks: een
  lijst van 5,6 m bij 4 cm die van normaal licht naar zwart gaat, telt maar als 2 mm afwijking.
- **Herstel.** `verstopt` in `delen.mjs`. Het lichtprogramma telt al per driehoek of een bezoeker hem ooit ziet (`kanten.bin`, voor de achterkanten). Een hoekpunt aan een driehoek van 8 cm of langer die
  niemand ziet, krijgt nu het licht van wat ernaast wel te zien is, als dat lichter is. Dat zijn 90.794 hoekpunten in de hal. Geen enkel punt wordt er donkerder van. Buiten staat de regel uit: daar is deze fout
  niet te zien, en het donkere randje waar een dwarsligger in het grind ligt hoort daar juist.
- **Uitslag.** Van wat je van de lijst ziet was op afstand 24 tot 40% meer dan één stop te donker, nu 7 tot 12%. Ook in de browser is hij weg. In 24 standpunten,
  waarvan 21 in de hal, is het gewone beeld naast hetzelfde beeld op zijn fijnst gelegd: 0,39 promille van de beeldpunten wijkt nog zichtbaar af. Voor het herstel was dat 2,22, en in het vorige model 0,82.
- **Eerst geprobeerd:** alleen de helemaal zwarte punten vullen. Dat hielp te weinig (20 tot 33% bleef te donker), want veel verstopte punten krijgen nog een heel klein beetje licht. Het licht vijf keer zo zwaar
  laten tellen bij het vereenvoudigen hielp ook, maar kost ongeveer 10% meer driehoeken in beeld. Dat is niet gedaan.
- **Bewaren.** `delen.mjs` heeft nu altijd `kanten.json` en `kanten.bin` van het lichtprogramma nodig (`THREE_LICHT`). Ruim die na het bakken dus niet op.
- **Geleerd.** Een fout die alleen op afstand te zien is, valt niet op in een beeld van dichtbij. Vergelijk dus ook de versies met elkaar: `KEUZE.stilDrempel` op 0,12 in de kijker geeft alles op zijn fijnst.

Lopen, vliegen en springen gaan net zo goed als in het vorige model (`loopproef.mjs` en `springproef.mjs`).

Er vallen ook een paar extra strepen zon op de vloer bij de loketten. Die kloppen: nagerekend met een lijn van elke plek op de vloer naar de zon valt er in totaal 0,08 m2 zon bij, langs het slankere zuiltje
van de luifel.

### Gevonden, niet hersteld: een open spleet boven de gaanderij (#288)

Kijk je in een zijbeuk van de hal omhoog, dan zie je boven de gaanderij een zwarte strook met een randje lucht. Het plafond en de muur raken elkaar daar niet. Aan het perron is het 20 cm breed en 40 cm
hoog open, aan het plein 7 bij 14 cm, in alle twaalf vakken van de twee zijbeuken. In het middenschip is het dicht. Oorzaak: `onder_dak()` in `bouwlib/interieur.py` snijdt het binnenwerk af langs het
steile dakvlak, doorgetrokken tot aan de muur. Het echte dak heeft daar een holle voet en ligt 27 tot 49 cm boven het plafond, dus er hoeft niets weg. De spleet zat ook al in het vorige model en heeft
niets met de ornamenten te maken.

### Twee keer liep de schijf vol

De eerste twee pogingen om te bakken stopten omdat de schijf volliep: Blender vroeg 7,8 en 8,9 GB geheugen, en de Mac (16 GB) schreef dat weg naar de schijf. Er speelden twee dingen.

**Op de Mac zelf** was iets vastgelopen. De review-agent vond een proces van WebKit dat hing, waardoor macOS geen videogeheugen meer opruimde: elke Blender liet geheugen achter. Er stond 24 GB aan
wisselbestand, terwijl alle programma's samen er ongeveer 10 GB van gebruikten. Na een herstart was er 32 GB vrij en geen wisselbestand meer. Zakt de vrije ruimte zonder reden, kijk dan daar eerst naar.

**In de bouwstap** stond het model dubbel in het geheugen. Dat is hersteld in 182c6e59:

- De bouwer (`geo.Bouwer`) bewaart elk hoekpunt als los Python-object. Die lijsten bleven de hele bouwstap staan, terwijl niemand ze nog gebruikt als de gazen er zijn. `Bouwer.leeg()` laat ze nu los.
- De oorspronkelijke bouwdelen bleven staan naast de groepen waarin `verdeel` ze opdeelt. Hun gaas gaat nu weg zodra het verdeeld is.
- De kleur per plek werd voor een hele zone in één keer gebakken, met een kopie van alles in het geheugen. Dat gaat nu in porties van drie miljoen driehoeken (`porties`).

Aan het model verandert dit niets: met de oude en de nieuwe code zijn het 263 groepen en 13.410.017 driehoeken, en per groep evenveel driehoeken en vierkante meters. De kleur per hoekpunt verschilt in onderdelen die niet veranderden
gemiddeld 0,0006 (op een schaal van 0 tot 1), en 123 van de 134 kleurkaarten zijn precies gelijk.

Geheugen van Blender in de geslaagde ronde: hoogstens 12 GB. Er bleef steeds minstens 20,9 GB schijf vrij, en het wisselbestand groeide van 1,06 naar 1,66 GB. De hele ronde duurde 1 uur en 48
minuten, waarvan 69 voor het licht.

**Wordt het model nog zwaarder,** dan is de kleurstap de volgende om aan te pakken. Hij laadt voor elke portie het hele station, terwijl het vuil in de hoeken hoogstens 0,7 m ver kijkt
(`_vuil` in `materialen.py`). Nagerekend op het vorige model: bij een stapel van een miljoen driehoeken liggen er binnen die afstand meestal nog een half tot anderhalf miljoen, in plaats van alle 6,7 miljoen.
Alleen de lange stukken gietijzer langs het perron hebben er 3,2 miljoen om zich heen. Dat is niet gebouwd.

## 27 december 2026: het model compacter ingepakt, met meshoptimizer 1.3 (#230, Claude Opus 5.6)

Uit het doorlopen van three.js r188, die ook op meshoptimizer 1.3 overging. Wij gebruikten 0.25.

| Het model van 26 december, 3.482 pagina's | 0.25 | 1.3 |
|---|---|---|
| Op te halen vorm | 214,0 MB | 208,4 MB (2,6% minder) |
| Altijd nodig bij het openen | 7,1 MB | 6,9 MB |
| Alle pagina's uitpakken en nalopen (Node) | 1,80 s | 1,61 s |

- **Het model blijft hetzelfde.** Alle 3.482 pagina's komen na het uitpakken tot op de byte gelijk terug.
- **Ook het vereenvoudigen is gelijk gebleven:** 284 van de 285 groepen zijn tot op de byte gelijk. Alleen het gietijzer, 3 miljoen driehoeken, kreeg een blokje minder op de 42.068.
- **Het inpakken controleert zichzelf nu.** `delen.mjs` pakt elke stroom meteen weer uit en stopt bij een verschil. Dat is nodig: op stand 3 maakte de uitpakker van 0.25 fouten in 461 van de 4.104 stromen.
- **Oud en nieuw werken door elkaar, beide kanten op.** De uitpakker die online staat (`ca3b17e8`) leest alle 3.482 nieuwe pagina's goed, en de nieuwe leest alle oude. Nagerekend in Node, met en zonder SIMD. Kijker en
  model hoeven dus niet samen geplaatst te worden, en `alleen-code` kan gewoon.
- **Na het samenvoegen eerst `npm ci`** in `gereedschap/`. Zonder dat mist `delen_site.mjs` het bestand `meshopt_decoder.cjs` en stopt het.
- **De gewone kijker verandert niet.** Die houdt versie 0 van het formaat, want dat schrijft `EXT_meshopt_compression` voor.

**Ook met het model dat nu online staat**, met het nieuwe beeldhouwwerk (6.042 pagina's): van 389,5 naar 381,8 MB, 2,0% minder. Opnieuw ingepakt, met `delen.mjs site` neergezet en in de kijker bekeken op het plein, in de
hal en op het perron. Het verschil met het oude beeld is niet groter dan tussen twee opnamen van het oude. Dat geldt ook voor de nieuwe bestanden met de uitpakker die online staat. Niet nagekeken: Safari en een telefoon.

Het grote model is hiervoor niet opnieuw gebouwd of geplaatst. De winst komt mee met de eerstvolgende levering die het model opnieuw inpakt.

## 27 december 2026: de wind is uit het geluid (#266, Claude Opus 5.6)

De eigenaar luisterde naar de nieuwe wind uit #286. Het klonk niet als wind, maar als kleding of stof die achter je ritselt. Zijn besluit: de wind er voor nu uit, en het simpel houden.

- **Weg:** het rommelen en huilen van de wind, het ruisen van de bladeren, de vlagen, en het volume dat met de wind meeging. Ook de metingen, de toets en de groepen bomen in `galm.bin` die daarbij hoorden.
- **Gebleven:** de stad in de verte, de vogels, de klokken, je stappen, de galm en de regen.
- **`geluid.wind()` bestaat nog, maar doet niets.** Zo hoeven de pagina en het levende weer (#264) niet te veranderen.
- **Er is geen nieuw model nodig.** De bladeren in een oudere `galm.bin` slaat de kijker over. Dat is getoetst met de bestanden die nu online staan.

Op het plein klinkt nu aanhoudend 39 dB(A) in plaats van 49. Het volume gaat daar dus bijna 6 dB omhoog. Vogels en stappen blijven ongeveer even luid, omdat die dan sterker getemperd worden; de stad in de verte hoor je wat duidelijker.

**Wat dit leert.** De geluidsherkenner van macOS gaf deze wind op elke plek een hogere score dan de oude. Het oor hoorde stof. Een hogere score zegt dus niet dat iets echt klinkt. Moet de wind terug, begin dan met een kort fragment voor de
eigenaar. De code staat in `28be0f3f`.

Alle geluidstoetsen slagen. `toets_klank.mjs` weigert nu een toets die niet bestaat; eerst meldde hij dan dat alles goed was.

**Niet nagekeken:** in een browser en op een telefoon.

## 27 december 2026: de kijker zonder wind staat online (#266, Claude Opus 5.6)

Sinds 20.23 uur staat de kijker zonder wind en ruisende bomen online, als `51b9b721` op `gh-pages`. De eigenaar hoorde eerst een fragment en gaf daarna zijn ja. Terug naar de vorige stand kan met `c41c0320`.

- **Alleen de kijker is geplaatst**, met `alleen-code`. Het model van 27 december en de geluidsbestanden zijn op de byte gelijk gebleven.
- **Het levende weer zit er niet in.** De kijker komt uit `f188b832`: de code die al online stond (`02bb6eed`), met alleen `klank.js` en een regel in `geluid.js` anders.
- Het klinkt op de bit hetzelfde als `main` zonder regen: dertien opnames en een wandeling van het plein naar het perron, met de geluidsbestanden die online staan.
- Alle 28 openbare bestanden van de kijker, zonder de filmpjes, zijn daarna opgehaald en gelijk aan wat is geplaatst.

**Nagekeken in een browser**, die van de Claude-app, op telefoonformaat, twee bezoeken:

- `proef/` stuurt door, de film speelt en het model laadt. Er zijn geen foutmeldingen. Van de eerste 250 bestanden is er geen mislukt; meer onthoudt de browser er niet.
- Voor de eerste tik is het stil, daarna klinkt het. Gemeten aan de uitgang, 7,5 seconden per plek: op het plein gemiddeld -25,9 dBFS met een piek van -10,8, in de hal -33,7 met een piek van -17,5. Er wordt niets overstuurd.
- De geluidsknop zet het geluid uit en weer aan. Met de schuif helemaal op bewolkt klinkt het door.

**Niet nagekeken:** op een telefoon, en lopen met stappen in de browser. De beeldsnelheid is hier niet te beoordelen: de app remt dit venster af tot ongeveer een beeld per seconde, met en zonder geluid.

## 27 december 2026: levend weer, wolken en wind (#264, Claude Opus 5.6)

Eén wind (`wind` in `weer.js`) stuurt de wolken, hun schaduw, de regen, de bomen en het gras. De wolken drijven op ware snelheid, ook als de tijd stilstaat, en
veranderen langzaam van vorm. Vraagt iemand op zijn toestel om minder beweging, dan staat alles stil.

| Getal | Waarde | Herkomst |
|---|---|---|
| Windrichting | uit 225 graden | zuidwest, de meest voorkomende wind in Nederland; vuistregel (C) |
| Wind op wolkenhoogte | 2,2 keer zo hard, 25 graden met de klok mee | vuistregel (C) |
| Vormverandering van een wolk | 1 m/s stijgende lucht | aanname (C) |
| Weerkaatsing van een gevel in het spiegelbeeld | 0,3 | aanname (C) |

**Gevonden bij het bekijken, en hersteld:**

| Wat er te zien was | Oorzaak | Nu |
|---|---|---|
| Bovenleiding en windwijzer vielen in stukjes uiteen | een nieuwe wolkenkoepel, het drogen van de straat, de belichting en de schaduwkaart lieten het stapelen steeds opnieuw beginnen; en de lucht werd elk beeld bijgeknipt | leeft de lucht en sta je stil, dan loopt het stapelen door: de lucht telt 32 beelden mee, de rest 60 |
| Boomtoppen smeerden uit in een vlaag | bladeren telden even lang mee als muren | groen telt 12 beelden mee. Dat gaat op kleur, dus groen houtwerk ook |
| Een oranje vlek op de natte straat bij regen (zat ook al in ronde 3) | het spiegelbeeld bevat een zijgevel in de avondzon van de bak, en de kijker dacht dat die toen in de schaduw stond | hoe licht het punt toen was, zegt nu hoeveel zon erop viel (`LEVEND` in `lucht.js`) |
| Deurruiten op het perron spiegelden bij regen een zonnig perron (gezien door de review-agent) | het spiegelbeeld van het perron werd als geheel lichter of donkerder, met de avondzon er nog in | dezelfde som, nu bij het lezen van het beeld (`naarNu` in `shaders.js`). Warme, lichte plekken verliezen ook hun meeste kleur (0,8 op het oog, C) |
| Bij regen en mist een dikke waas onder de kap, een wit trapgat en melkachtige ruiten | alleen onder de perronkap zelf telde nevel minder mee; in de tunnel en in de hal achter de deuren gold de volle buitenlucht | binnen telt nevel overal voor 0,03 (was 0,12 onder de kap; op het oog, C) |

**Gemeten** op een Mac mini M1 in Chromium zonder scherm, vier rondes om en om, mediaan. Telefoonformaat is de telefooninstelling van de kijker op 402 x 874
(getekend op 788 x 1714), niet een echte telefoon.

| ms per beeld | zonder weer | licht bewolkt | zwaar bewolkt | regen |
|---|---|---|---|---|
| Telefoonformaat, in beweging | 7,4 | 7,4 | 7,5 | 7,6 |
| Telefoonformaat, stilstaand | tekent niet | 8,7, 30 keer per seconde | 8,6, 30 keer per seconde | 9,0, 30 keer per seconde |
| 1280 x 720, in beweging | 7,7 | 7,6 | 7,3 | 7,4 |

Stilstaand telt de meting hoger uit, vermoedelijk doordat de videokaart dan langzamer loopt. Het weer kost 16,6 MB op telefoonformaat en 24,3 MB op een computer.
Zonder weer stopt de kijker met tekenen als je stilstaat; met drijvende wolken niet. Dat kost op een telefoon batterij, en is nog niet op een echte telefoon gemeten.

De bomen ruisen niet mee: de wind is uit het geluid (#266).

## 27 december 2026: onze lucht naast die van three.js r188, en wolken met fijne randen (#264, Claude Opus 5.6)

Tim vroeg wat de nieuwe lucht van three.js r188 (`SkyMesh`) kan, en hoe die zich verhoudt tot de onze. Beide zijn getekend met dezelfde zon, kijkrichting en kleurkromme.

| | Onze lucht | three.js r188 |
|---|---|---|
| Kleur naast Blender, zes zonnestanden van 59° tot −4° | 0,13 tot 0,87 stop ernaast | 0,36 tot 1,96 stop, met de beste vaste instelling |
| Helderheid over de dag | hoogstens 0,3 stop ernaast | 1,8 stop te licht tot 2,5 stop te donker |
| Wolken | met volume, 44 stappen door de laag | een vlakke laag, 4 stappen |
| Na zonsondergang | loopt door tot in de nacht | valt uit vanaf 2,3° onder de horizon |
| Licht op het station en in de spiegelbeelden | ja | nee, het is alleen een beeld |
| Van dichtbij | was onscherp | scherp |
| Geheugen (computer) | 15,6 MB | een ruistextuur van 512 x 512 |
| Rekentijd per beeld, 780 x 1688 | 0,5 tot 0,7 ms, met fijne randen 0,6 ms | 0,7 tot 1,0 ms |
| Rekentijd per beeld, 1920 x 1080 | 0,8 tot 0,9 ms, met fijne randen 1,0 ms | 1,1 tot 1,5 ms |
| Rekentijd per beeld, 3840 x 2160 | 2,3 tot 3,0 ms, met fijne randen 2,8 tot 2,9 ms | 4,9 tot 5,7 ms |

De rekentijd in deze tabel is gemeten op een Mac mini M1, om en om, met 10 of 24 beelden achter elkaar in één meting, vóór de wind (#293). Bij ons is het tekenen en het bijwerken van de koepel samen, met een zon die
stilstaat. Het is alleen de lucht, zonder gebouw. Op een telefoon is dit niet gemeten. Het bijwerken van het licht op het station zit er niet in: dat doet three.js niet. Wat de fijne randen in de hele kijker kosten, met
drijvende wolken, staat hieronder.

Blender is hier ook een model, van dezelfde familie als het onze. De kleurmeting zegt dus vooral hoe goed beide dat model volgen.

**Onze lucht blijft.** De scherpte van three.js is wel overgenomen, op twee plekken:

- **Fijne randen** (`RAFEL` in `lucht.js`). Een punt van de koepel is op een computerscherm vier beeldpunten breed. De randen van de wolken worden nu per beeldpunt uitgerafeld, met de ruis waar ze al uit gemaakt waren. Er
  komt dus geen textuur bij. De ruis hangt in de lucht die met de wind meeschuift, dus de rafels drijven mee.
- **Stapelen dat meedrijft** (`STAPEL` in `shaders.js`). De kijker telt van de lucht 32 beelden mee, alsof die stilstaat. In die tijd schuift een wolk een paar beeldpunten op, en veegden de randen weer uit. Het verleden
  schuift nu met de wolken mee. Past dat niet bij wat er nu te zien is, dan zit er iets voor dat stilstaat, zoals een draad of de zon, en telt het verleden van de plek zelf.

**Gevonden bij het bekijken, en hersteld:**

| Wat er te zien was | Oorzaak | Nu |
|---|---|---|
| Een wit stipje midden in een donkere wolk | de rafels lieten altijd 0,4% licht door, en de zon is zo fel dat je haar dan door elke wolk heen ziet | een dichte wolk blijft dicht |
| Liggende streepjes laag aan de hemel, het sterkst op telefoonformaat | daar kijk je schuin langs de wolk, en wordt de ruis plat gedrukt | de rafels doven uit tussen 40 en 17 graden boven de horizon; daaronder is de lucht als voorheen |

**Gemeten**, voor en na op hetzelfde moment, met drijvende wolken:

| | Voor | Na |
|---|---|---|
| Heel beeld, 1280 x 720, gewone blik op het plein | 4,78 ms | 4,81 ms |
| Heel beeld, 1280 x 720, blik omhoog | 2,06 ms | 2,14 ms |
| Heel beeld, telefoonformaat, gewone blik | 5,57 ms | 5,62 ms |
| Heel beeld, telefoonformaat, blik omhoog | 2,70 ms | 2,82 ms |
| Draden die goed te zien zijn (contrast vanaf 25 van de 255), blik omhoog, valt weg | 0,00% | hoogstens 0,10% |

- De tijden zijn medianen op een Mac mini M1, met een langzaam draaiende camera, elk in twee rondes die hoogstens 0,02 ms verschillen. Telefoonformaat is de telefooninstelling van de kijker, niet een echte telefoon.
- Bij de draden telt mee dat het contrast van hun zachte rand wisselt met de wolk erachter. Op de plekken waar de meting iets zag wegvallen, was de draad in het beeld heel.
- Er zit geen sprong in terwijl de ene koepel in de andere overvloeit, bekeken over ongeveer 8 seconden, zes keer, bij licht bewolkt en bij opklaring.
- Kleur en helderheid blijven die van de koepel: over de hele lucht hoogstens 0,0004 stop verschil, in vakjes van 32 beeldpunten gemiddeld hoogstens 0,006. Het licht op het station en de spiegelbeelden gebruiken de koepel zonder rafels.
- **Het verschil zit vooral hoog in de lucht.** Bij de gewone blik over het plein, met de wolken laag boven de daken, zie je er weinig van.

### Wat er verder uit r188 is onderzocht

- **Scherpere beeldopbouw: niet overgenomen.** De weging van three.js (Lanczos) won in een simulatie 25% op het stilstaande beeld. In de echte kijker niet, gemeten tegen een beeld met vier keer zoveel punten: in beweging ligt
  het 1,0 tot 1,5 dB verder weg, op het plein, in de hal en op het perron. Stilstaand loopt het van 0,3 dB beter
  tot 2,2 dB slechter, en is het scherper dan het hoort te zijn.
- **Naden in het licht: niets aan gedaan.** Van 9,1 km naad waar het oppervlak doorloopt, verspringt de helft minder dan 0,09 stop. De ergste vijf procent, vanaf 2,5 stop, zit vooral op het dak, het terrein, het groen en
  de rand van het model. Van de vier ergste plekken liggen er twee op het perron, waar op een paar meter afstand niets te zien is. De andere twee zijn een ruimte waar je niet kunt komen en de rand van het model.
- **Weerkaatst licht live berekenen: nu niet.** Nagerekend met blokjes van 25 cm, zoals three.js dat nu kan. Op de muren van de hal zit het bij vier van de vijf zonnestanden verder van de volle berekening dan het raster dat
  we hebben. De glans van een lage zon op de bestrating ontbreekt erin, en dunne raamverdeling slibt dicht. Het wordt interessant als er iets in het gebouw beweegt, zoals deuren die open kunnen.

## 27 december 2026: weer bij minder beweging (#264, Claude Opus 5.6)

Vraagt een toestel om minder beweging, dan staan wolken en bomen stil en vallen er geen druppels.

- **Straat meteen nat of droog.** Bij het kiezen van een soort weer werd de straat langzaam nat, en zolang tekende de kijker door: 11 s na het kiezen nog 60 beelden per seconde. Nu ligt de straat er meteen zo bij, en tekent hij na 16 s niets meer.
- **Het paneel zegt het.** Kies je regen, dan staat er "beweging staat uit op je toestel" in plaats van de datum. Verschuif je de tijd, kies je iets anders of open je het paneel opnieuw, dan staat de datum er weer. Getoetst op 320 en 394 breed; de hoogte blijft gelijk.

## 27 december 2026: schemering zonder paars (#264, Claude Opus 5.6)

Na zonsondergang was de lucht fel paars, en bij regen of mist roze. Dat waren twee fouten.

- **Ozon.** De bibliotheek voor de dampkring rekent voor rood met 680 nm. Daar houdt ozon weinig licht tegen. Het rood van een scherm ligt rond 610 nm, en daar is ozon het sterkst. Zo bleef er rood over in een blauwe lucht. Alleen het ozongetal is aangepast (`OZON` in `weer.js`): rood van 0,00065 naar 0,0025 per km, groen van 0,00188 naar 0,00185.
- **Hoe getoetst.** `gereedschap/weerproef/spectrum.py` rekent met 48 golflengten. Rood gedeeld door groen, met de zon op 5 graden onder de horizon, recht boven je: 0,73 volgens het spectrum, 1,76 met het oude getal en 0,77 met het nieuwe. Dat is met alleen enkelvoudige verstrooiing. In de kijker zelf, met alles erbij, ging het van 1,23 naar 0,60. De lage zon was ook te rood; op 3 graden ging hij van 2,97 naar 2,25, tegen 2,11 volgens het spectrum. `toets.mjs` bewaakt de kleur van de zon.
- **Dicht wolkendek.** De onderkant werd rood beschenen door een zon op de horizon. In het echt is er bij een gesloten dek geen gat waar die zon doorheen kan. Nu dooft dat uit onder 10 graden, naar hoe dicht het dek is. Die 10 graden zijn een keuze op het oog (C).
- **Gebleven.** Overdag is het verschil klein. De oranje wolkenranden bij losse wolken zijn er nog, iets minder rood. Bij de opklaring is de gloed zwakker. Zonder `#levend` verandert er niets.

## 27 december 2026: geen avondzon onder een dicht wolkendek (#264, Claude Opus 5.6)

Bij regen en een grijze lucht scheen de zon vlak voor zonsondergang nog oranje op het hoekgebouw en op het perron. De review-agent zag het op het plein.

- **Demping.** `onderDek` in `weer.js` geeft hoeveel van een lage zon er onder de wolken komt. Tot 55% bewolkt alles, vanaf 90% bijna niets, en vanaf 10 graden hoogte telt de zon weer vol mee. Rechtstreekse zon dooft in het kwadraat, het licht in de wolken gewoon. Die getallen zijn keuzes op het oog (C).
- **Waar het geldt.** De demping zit op de zonkleur in `lucht.js`. Direct licht, het gebakken zonlicht, de spiegels en de grond gebruiken allemaal die kleur, dus ze doven samen uit. De wolkenschaduw bepaalt waar er zon valt, en dooft mee omdat er geen zon meer is.
- **Opklaring.** De vorige ronde dempte die een beetje mee. Nu heeft hij zijn volle avondgloed terug.
- **Rest.** Om 16.00 uur, bij een zon van ongeveer 6 graden, zijn de spitsen bij een grijze lucht nog licht warm.

## 27 december 2026: weer kiezen tijdens het laden (#264, Claude Opus 5.6)

Tim kreeg op zijn telefoon steeds "Het weer laden lukte niet. Probeer het nog eens". De review-agent speelde het na met een vertraagde start.

- **Oorzaak in de proef.** De weerknop is er eerder dan de lucht van het model. Wie dan een soort weer koos, startte het weer te vroeg, en dat gaf een fout. Even later ging het weer alsnog aan, maar de melding bleef staan en de keuze was weg. Of dit op Tims telefoon ook de oorzaak was, is niet vastgesteld.
- **Herstel.** Het weer wacht nu tot het model staat (`gestart` in `pagina.js`). Zolang staat er "Het weer laden", en de laatste keuze telt. Mislukt de start, dan houdt het wachten op. Een oude foutmelding verdwijnt zodra het weer er wel is.
- **Reden af te lezen.** Onder Meer staat bij Weer of het aan is, laadt, of waarom het niet lukte. Alleen met `#levend`.
- **Toetsen.** `toets_start.mjs` tikt in een echte browser op Regen terwijl het model nog laadt. Op de oude versie gaat dat mis, op deze goed. `toets_paneel.mjs` bedient het paneel met een nagemaakte pagina.

## 27 december 2026: het weer op een iPhone (#264, Claude Opus 5.6)

Tim las op zijn telefoon onder Meer af waarom het weer niet aanging: "Failed to evaluate override value".

- **Oorzaak.** De bibliotheek voor de dampkring (webgpu-sky-atmosphere 1.2.0) laat getallen pas bij het bouwen van een programma uitrekenen (`override` in WGSL). De Safari op Tims telefoon kan dat hier niet. Bij WebKit staan meer fouten met `override` gemeld, zoals 299364 en 302750; deze precieze melding vonden we daar niet. Chromium en WebKit op de Mac doen het wel, dus geen enkele proef liet het zien.
- **Herstel.** `vast.js` rekent die getallen zelf uit en zet ze als vaste waarden in de code, voordat de videokaart hem krijgt. De bibliotheek zelf is niet veranderd.
- **Toets.** `toets.mjs` controleert dat er in de vier programma's geen `override` meer staat en dat de waarden kloppen. In Chromium is het beeld gelijk gebleven (gemiddeld hoogstens 0,09 van 255 verschil).
- **Onzeker.** Of het weer nu aangaat op de telefoon, weten we pas als Tim het probeert. Er kan nog een volgende fout achter zitten. Die staat dan weer onder Meer.

## 27 december 2026: fijnere wolken, en de hal spiegelt het weer van nu (#264, Claude Opus 5.6)

Het weer werkt nu op Tims telefoon: de fout met `override` was de oorzaak. Tim zag daarna twee dingen: een gekke textuur in de wolken van dichtbij, en spiegelingen binnen die niet bij het weer en het tijdstip pasten.

- **Wolken.** Elk punt van de koepel begon op een willekeurige plek met rekenen. Dat gaf een weefpatroon, en laag aan de hemel zaagtandjes. Nu beginnen vier buren elk op een kwart stap, zijn er 88 stappen in plaats van 44, en leest het scherm de koepel met een vloeiende kromme (`zacht` in `lucht.js`). Ook laag aan de hemel krijgen de randen nu fijne rafels.
- **Hal.** Het spiegelbeeld van de hal was vast: ochtendzon door de ramen, ook 's nachts. Het rekent nu mee (`LEVEND_HAL`). Ramen krijgen de lucht van nu, lampbollen blijven branden, en muren en vloer krijgen hetzelfde licht als het model. Oude zonvlekken gaan weg.
- **Kosten op de Mac mini.** Een beeld vol lucht (1100 x 700): 2,2 naar 2,9 ms. Een hele koepel: 11 naar 19 ms, verdeeld over 1,5 tot 8 seconden. Geheugen: 4 MB erbij. Op een telefoon niet gemeten.
- **Grote sprong in de tijd.** De review-agent zag de spiegelvlek op de halvloer in één beeld omklappen. Het nieuwe spiegelbeeld van de hal vloeit nu in 0,4 seconde in. Op dezelfde plek was de sprong 40 en 69 van 255; nu staat hij niet meer bij de grootste drie. Wat overblijft komt direct na de tik en zat er al. Daarna bleek het nieuwe beeld er pas na tien seconden te staan: het rekende een vast stukje per beeld, en wie stilstaat krijgt maar tien beelden per seconde. Het tempo hangt nu aan de klok, en is na een sprong vijf keer zo hoog. Gemeten in Chromium: het eerste nieuwe beeld na 0,5 tot 0,7 seconde, het laatste na 2,1 tot 2,3.
- **Aannames.** Steen in de hal weerkaatst 0,4. De wand waar een blik op valt is een rechte doos, niet de echte vorm.
- **Nog niet.** De zonvlekken van dit moment staan niet in het spiegelbeeld van de hal. Het perron en de tunnel worden als geheel lichter of donkerder; in de ruiten daar staan nog de wolken van de bak.

## 28 december 2026: lage wolken bij opklaring (#264, Claude Opus 5.6)

Tim vond de wolken iets te langzaam. Ze dreven op ware snelheid, maar hingen allemaal op bijna 2 km. Eerst stond hier een versie met alle wolken twee keer zo snel als echt. Tim had een beter idee: geef een van de weertypes lagere wolken, dan zie je ze vanzelf sneller voorbijkomen. En laat ze zich onderweg ontwikkelen.

- **Hoogte per weertype.** `voet` in `SOORTEN` is de onderkant van de wolken in km. Bij opklaring 0,5, bij de rest zoals eerst 1,3. De wind blijft echt. Van de grond af gaan de lage wolken 2,4 keer zo snel als eerst.
- **Kleiner en levendiger.** Een lage wolk is ongeveer half zo groot (`wolkMaat` in `lucht.js`), en verandert zes keer zo snel van vorm. Schaduw, spiegelbeelden en de kleur van de zon volgen de hoogte.
- **Meer blauw.** Opklaring was vanaf het plein bijna dicht, en dan zie je niets bewegen. Daarom 38% wolken in plaats van 55%, en iets minder dik.
- **Scherfjes.** Van dichtbij kwamen er bij snelle wolken scherfjes in de rand. Het stapelen koos per punt tussen het meegeschoven en het stilstaande verleden. Dat vloeit nu over, en waar het niet past telt het korter mee (`STAPEL` in `shaders.js`).
- **Omslaan zonder klap.** De review-agent zag de lucht van opklaring naar regen in één beeld dichtklappen. Een nieuwe koepel vloeit nu altijd in, bij een weersomslag in 0,4 seconde. Alleen bij een sprong (`meteen`) staat hij er direct. Grootste verandering per opname, in vakken van 12 bij 20: naar regen van 37 naar 7, naar helder van 34 naar 7 (van 255, ongeveer 15 opnamen per seconde).
- **Aannames (C).** 500 m, 38%, de maat en de groei zijn keuzes op het oog.
- **Gemeten in Chromium.** Licht bewolkt is bij een stilstaande lucht gelijk aan eerst (0,003 en 0,02 van 255). Opklaring, 1100 x 700, lucht vol in beeld: 2,9 en nu 2,7 ms. De koepel wordt bij opklaring om de 3 in plaats van 6 seconden ververst. Op een telefoon niet gemeten.
- **Nog niet.** Het weer van nu in Nijmegen gebruikt nog altijd wolken op 1,3 km.

## 28 december 2026: levend weer is de standaard (#264, Claude Opus 5.6)

Tim besloot dat de versie met levend weer de standaardversie is. De andere versies worden niet meer bijgewerkt. Tot nu toe ging het weer alleen aan met `#levend` in het adres.

- **Vanzelf aan.** Het weer laadt terwijl de film nog speelt (`weerVanzelf` in `pagina.js`). De bezoeker wacht er hoogstens 4 seconden op; daarna komt het erbij als het er is. `#levend=uit` laat het uit, en onder Meer staat een schakelaar. Oude adressen met `#levend` werken nog.
- **De film klaart nu echt op.** De laatste foto is grijs. Het model staat daarachter klaar onder een grijze lucht, en die trekt open tot het weer van ervoor. Koos iemand Regen en kijkt die de film nog eens, dan regent het daarna weer (`weerVoorFilm`).
- **Vangnet.** Sloot een telefoon de pagina af omdat ze te veel geheugen vroeg, dan blijft het weer uit zolang hij in de zuinige stand staat: een dag. Eerst was dat maar één bezoek (gevonden in de review): liep hij daarna door het weer nog eens vast, dan kwam hij bij de gewone kijker uit en was hij het hele model kwijt. Ook wie zelf voor zuinig kiest, begint zonder. Met de knop Weer kan het alsnog aan. Onder Meer staat waarom het uit is.
- **Gemeten** in Chromium op de Mac mini, met alles lokaal: het weer is er na 1,8 seconde. Wie de film na een seconde overslaat, ziet na 2,8 seconden de overgang beginnen. Dat was bij de versie zonder weer 2,7. Het kost 2,3 MB extra om op te halen. Op een telefoon niet gemeten.
- **Toets.** `toets_start.mjs` controleert nu ook dat het weer vanzelf aangaat, uit blijft met `#levend=uit`, en uit blijft na een vastloper en de rest van die dag.
- **Nog niet.** Terwijl de camera na de film naar voren loopt, zijn de tramrails in de verte twee tellen een rij witte streepjes. Dat was al zo, maar onder de grijze lucht valt het meer op. (Met de nieuwe spiegelingen van #304 is het weg: nagespeeld op telefoonformaat, met de versie van ervoor ernaast.)

## 28 december 2026: spiegelingen in de vloeren (#304, stap 1, Claude Opus 5.6)

Tim zag dat de plassen op het stationsplein niet klopten, en dat er 's nachts in de hal een gekke textuur in de weerspiegeling zat. Beide kwamen van hetzelfde: het spiegelbeeld was op één vaste plek gemaakt, en klopt alleen daar.

- **Echt spiegelbeeld.** `spiegel.js` tekent het model nog eens, vanaf een oog dat even diep onder de vloer zit als jij erboven. In een plas staat het station nu waar het hoort, en in de halvloer de ramen en de lampen. Het beeld is half zo breed en half zo hoog als het scherm. Er is er één tegelijk: buiten voor de straat, binnen voor de hal. Bij de deur vloeit het ene in 0,2 seconde weg voordat het andere opkomt.
- **Ruwe steen.** Eén straal is alleen goed voor water. Natte steen middelt acht stralen, verdeeld zoals de ruwheid het vraagt (GGX). Zo wordt een verlicht raam in de natte straat een lange streep.
- **Lampen en klokken in het donker.** De bollen en de wijzerplaten gaven 's nachts nog wit daglicht. Dat viel niet op, tot ze in de straat spiegelden. Bollen geven nu gloeilicht. Een wijzerplaat is een paar keer zo licht als een verlicht raam (aanname, C).
- **Donkere veeg na het opdrogen.** Toen het licht werd berekend lagen er al plassen, en daar was de steen bijna zwart. Die kleur zat in de lichtkaart van de kasseien: midden in een plas was 1/26 van het licht over. `zonderPlas` in `shaders.js` deelt dat eruit met de plassenkaart, tot hoogstens het licht op de straat eromheen. Gemeten op zes plassen. De stenen rond een plas worden daardoor in de regen ook gewoon nat.
- **Geen licht onder de muren door.** Vlak voor een muur keek het wazige spiegelbeeld onder de muurvoet door naar buiten: witte randjes langs de plint. Het houdt nu op bij de muren van de hal. Waar die staan is gemeten in het model.
- **Geen flikkering als je loopt (na de review).** Een lamp is in het spiegelbeeld maar een paar beeldpunten groot. Schoof hij achter een zuil, dan sprong de vlek op de tegels per beeld aan en uit. Het spiegelbeeld onthoudt nu de vorige beelden en schuift die mee; een nieuw beeld telt voor 1/8. Stond er op die plek eerst iets anders, dan telt het oude beeld daar niet mee. Grootste sprong op en neer op de halvloer, bij 1 cm per beeld opzij (0 tot 255): heldere nacht van 91 naar 5 tot 8, overdag van 14 naar 3 tot 4. Zonder spiegelbeeld is dat 3.
- **Rustige rand.** Het spiegelbeeld is opzij een kwart breder dan het scherm (was 12%), en in die strook dooft een felle lamp langzaam uit. De grootste stap bij rechtsom draaien in de hal ging van 45 naar 21; zonder spiegelbeeld is dat 20.
- **Bekeken.** Plein en hal, elk bij negen standen: heldere ochtend, wolken, grijs, mist, regen, opklaring in de avond, schemer, heldere nacht en regen in de nacht. Lopen door de deur, heen en terug: het verschil per beeld is hoogstens 9% van het spiegelbeeld.
- **Kosten op de Mac mini, mediaan per beeld.** 1440 x 900: hal van 7,6 naar 8,5 ms, plein bij regen in de nacht van 8,1 naar 9,9 ms. Telefoonformaat (390 x 844, drie punten per beeldpunt): hal van 8,1 naar 10,7 ms, plein van 13,1 naar 16,9 ms. Het onthouden van vorige beelden kost geen meetbare tijd extra (hal rond 8 ms, plein rond 9,5 ms in de telefoonstand, voor en na). Geheugen voor het spiegelbeeld in de telefoonstand: 10 MB, dat was 6 MB. Op een echte telefoon niet gemeten.
- **Bij droog weer** wordt het spiegelbeeld van het plein niet getekend: droge steen is te ruw om iets te laten zien.
- **Nog niet.** Ruiten, ijzer en tegels gebruiken de vaste beelden nog (stap 2 en 3). Bomen staan in het spiegelbeeld, gras niet.

## 28 december 2026: spiegelingen in de ruiten (#304, stap 2, Claude Opus 5.6)

De ruiten aan het plein spiegelden een beeld uit Blender van een leeg plein: geen tramhuisje, geen bomen, geen lantaarns. In het ontwerp van issue 304 stond alleen een scherpere lucht. Dat had dit niet opgelost. Daarom tekent de kijker nu zelf wat er tegenover de ruiten staat.

- **Beeld van nu.** `rondkijk.js` tekent rondom, een kant per keer, met het echte model en het licht, het weer en de lampen van dit moment. Een ruit laat zien wat je oog aan de andere kant van het glas zou zien, even ver erachter. Daar wordt het beeld gemaakt, zonder alles wat achter het glas ligt. In de vleugelramen staan nu het tramhuisje met zijn schoorsteen, de masten en de bomen; op het perron de kap met zijn vakwerk. Bij regen en onder de luifel is de spiegeling donkerder, en valt het glas in lood meer op.
- **Glasvlakken.** Waar de ruiten liggen is gemeten in het model, op 1 cm. Vensters hebben soms twee ruiten, tot 2 cm uit elkaar. Daarom wordt alles vanaf 4 cm voor het glas weggesneden. Zijn er meer vlakken in beeld die dezelfde kant op kijken, dan telt het voorste: het portaal steekt 2,8 m uit en stond anders in de weg. De ruiten erachter zoeken met de afstand in het beeld op wat zij zien.
- **Witte ruiten in de hal (na de review).** Wie overdag van de loketten wegdraaide, zag de loketruiten spierwit worden, en een raam in de voorwand spiegelde lucht in plaats van de hal. Dat waren twee fouten. Het beeld kent alleen wat voor zijn eigen ruiten ligt, en ruiten die de andere kant op kijken lazen "onbekend" als iets vlakbij. Die gebruiken nu het beeld uit Blender. En de snede lag een centimeter verkeerd, waardoor de ruiten zelf in het beeld bleven staan en zichzelf van achteren zagen. Dat gold ook voor de ruiten van de vleugels aan het perron. Van ruiten die tegenover elkaar liggen telt nu de kant die het breedst in beeld is.
- **Plaats nagerekend.** Van elke lantaarn is uitgerekend waar hij in de ruit hoort. Waar hij te zien is, staat hij daar op 0 tot 2 beeldpunten vandaan. Loop je naar het portaal toe, dan blijft hij meestal binnen 3 en hoogstens 4 beeldpunten, ook als er een nieuw beeld invloeit. Loop je opzij (3 cm per beeld), dan loopt hij achter: meestal 3 tot 5, hoogstens 9 beeldpunten. Sta je weer stil, dan klopt hij.
- **Tramdraden.** Die zijn dunner dan een beeldpunt van het spiegelbeeld en werden losse streepjes. Sta je stil, dan worden acht beelden gemiddeld en zijn het dunne lijnen. Loop je, dan staan ze er niet in.
- **Wanneer.** Een nieuw beeld komt er na 1,5 m lopen, bij ander licht, of na 3 seconden, en alleen als er glas in beeld is. Het vloeit in 0,35 seconde in. Direct na een sprong geldt even het oude beeld uit Blender.
- **Bekeken.** Plein, portaal, vleugels en perron bij licht bewolkt, lage zon, regen en heldere nacht; ook mist, zware bewolking, hal, loketten, van boven en topgevel. Met `#levend=uit`, in de zuinige stand en in een klein venster werkt alles zoals eerst.
- **Kosten op de Mac mini, mediaan per beeld, overdag, voor en na.** Telefoonformaat (390 x 844, drie punten per beeldpunt): gevel 7,5 en 7,4 ms, hal 7,2 en 7,5, perron 7,0 en 7,2. In een beeld waarin een kant wordt getekend komt daar 1,7 tot 3,1 ms bij; dat is hoogstens een op de drie beelden, behalve vlak na een sprong. Op 1440 x 900 is dat 2,4 tot 4,2 ms. Geheugen: 6 MB erbij op een telefoon, 16 MB op een computer. Op een echte telefoon niet gemeten.
- **Nog niet.** Gras staat niet in het spiegelbeeld. Wat minder dan een paar meter voor de gevel hangt, zoals het begin van de luifel, ontbreekt soms in ruiten die verder naar achteren liggen dan het portaal. IJzer, rails en tegels gebruiken de vaste beelden nog (dat is stap 3, hieronder).

## 28 december 2026: spiegelingen op het perron en in de tunnel (#304, stap 3, Claude Opus 5.6)

IJzer, tegels en stenen achter het station spiegelden beelden uit Blender van één ochtend. Dat was alleen lichter of donkerder te maken: 's nachts en in de regen stond er nog een perron in de zon in. Voor het spoor en het middenperron was er geen beeld. De rails spiegelden de voorkant van het station, en het ijzer van het middenperron het eerste perron.

- **Een beeld van nu per ruimte.** `ruimten.js` tekent rondom vijf beelden met het model zelf, met de lucht, het licht en de lampen van dit moment: perron, tunnel, helling, spoor en middenperron. Elk beeld wordt in zes kanten getekend en daarna van glad naar ruw gezet, zoals de beelden uit Blender. Elke kant is 256 punten.
- **De plek loopt mee.** Langs de perrons en het spoor schuift het beeld met je mee, over lijnen waar geen kolom of trap in de weg staat (gemeten in `botsen.bin`). In de tunnel en op de helling ligt de plek vast.
- **Wanneer.** Waar je bent komt er een nieuw beeld na 3 m lopen, bij een tiende stop ander licht, of na 8 seconden als de wolken drijven. Het vloeit in 0,4 seconde in. Per 45 ms wordt één stuk gedaan, en nooit in een beeld waarin ook een kant voor de ruiten wordt getekend. Na een sprong of een andere tijd gaat het zo snel als het kan.
- **Nagerekend.** Vergeleken met een beeld dat pal naast het voorwerp is gemaakt. Gemiddeld verschil over het hele beeld (van 255), eerst en nu, bij helder weer:

| Plek | dag | avond | nacht |
|---|---|---|---|
| Spoor | 6,5 en 2,0 | 6,0 en 2,6 | 0,7 en 0,1 |
| Onder de kap | 5,3 en 3,4 | 6,1 en 3,7 | 0,6 en 0,3 |
| Middenperron | 5,6 en 5,2 | 5,3 en 3,7 | 0,2 en 0,1 |

- **Nacht.** Het beeld van overdag werd na een sprong naar de nacht te weinig verdonkerd, en het glas boven de tunnel lichtte grijs op. Een oud beeld gaat nu mee met het hemellicht tot het nieuwe er is. Op telefoonformaat klopt het perron 0,4 tot 0,6 seconde na een sprong, en zijn alle vijf er na 1,2 seconde.
- **Rust.** Stilstaan terwijl er drie of vier beelden worden vernieuwd geeft niet meer flikkering dan eerst, lopen ook niet.
- **Bekeken.** Perron, spoor, kap, middenperron (voor en achter), tunnel en helling bij licht bewolkt, avondzon, regen, mist, heldere nacht en regennacht; ook plein, hal, ruiten en van boven. Met het weer uit komen de beelden uit Blender terug, en met het weer aan weer die van nu.
- **Kosten op de Mac mini, mediaan per beeld, voor en na.** Telefoonformaat (390 x 844, drie punten per beeldpunt): perron lopen 6,4 en 6,4 ms, in een regennacht 7,0 en 7,0, middenperron 6,6 en 6,7, tunnel 6,0 en 6,0. Op 1440 x 900: perron lopen 8,1 en 8,3, regennacht 8,3 en 8,5, middenperron 7,4 en 7,4, tunnel 6,5 en 6,6. Overal 60 beelden per seconde. Geheugen: ongeveer 8 MB erbij, en het dubbele op een videokaart zonder het zuinige kleurformaat (`rg11b10ufloat`). Op een echte telefoon niet gemeten.
- **Nog niet.** Eén beeld per ruimte klopt niet precies voor wat er vlak naast staat. In een regennacht is de leuning op de helling ongeveer 7 van 255 lichter dan bij een beeld vanaf het oog; het vaste beeld zat daar toevallig dichterbij. Op het middenperron zit het verschil dat overblijft vooral in de ruiten van het gebouwtje.

## 28 december 2026: mist op en tussen de perrons (#264, Claude Opus 5.6)

Tim zag dat de mist zich vreemd gedroeg als je van het ene naar het andere perron kijkt, en miste mist onder de kappen. De kijker keek alleen naar het punt waar je blik eindigde. Lag dat onder een kap, dan viel bijna alle mist weg, ook de mist boven het open spoor ervoor. Het gebouwtje op het middenperron stond daardoor donker en scherp tussen kolommen en een dakrand die wit wegvielen.

- **Langs de hele kijklijn.** De mist wordt nu opgeteld van het oog tot het eindpunt. Hij is overal even dicht, maar vangt niet overal evenveel licht: boven het spoor veel, onder een kap weinig, in de tunnel bijna niets. Dat geldt ook voor de lucht die je onder een kap door ziet, en in spiegelbeelden.
- **Hoeveel licht, is gemeten.** Op 155 plekken achter het station is in het model de gemiddelde helderheid rondom gemeten, bij de lucht van een mistige dag. Tegen 1 op het plein is dat 0,04 bij de gevel, 0,08 onder de lage kap, 0,35 aan de perronrand, 0,9 midden boven het spoor en 0,24 onder het middenperron. Een vloeiende lijn door die punten wijkt gemiddeld 0,01 af en hoogstens 0,03. De tunnel zit op 0,004.
- **Een som in plaats van stapjes.** Die lijn is precies op te tellen, dus de kijker hoeft de kijklijn niet in stukjes af te lopen. De drie kappen gaan in één keer. Nagerekend tegen 6000 stapjes op 4500 willekeurige kijklijnen die bij het dak stoppen: gemiddeld 0,001 verschil, waar 1 de mist in de open lucht is. De grote uitschieters (tot 0,3) lopen dwars door de gebouwen naast de hoge kap; die lijnen zie je nooit. Is er zo weinig mist dat je er niets van ziet, zoals dichtbij op een heldere dag, dan slaat hij de som over.
- **Binnen.** In de hal en de vleugels hangt geen mist, ook niet als je er van buiten door een ruit in kijkt.
- **Opgeruimd.** De kijker hoeft niet meer te weten of het oog onder een dak staat. Die regeling is weg.
- **Hersteld op dezelfde dag, wit licht in de nissen.** Tim zag wit licht met een harde rand in de nissen en portalen van de twee kopgevels. De vakken waarin het licht onder de kap geldt waren daar te krap: ze stopten 10 tot 20 cm voor de gevel, en de portalen zijn nog 2,35 m diep. Hetzelfde stond in de portalen onder de lage kap. De gebouwen naast de hoge kap (x -92 tot 89,5) hebben nu een eigen vak, en dat van de lage kap loopt door tot in de portalen. De open doorgangen zijn in het model geen doorkijk naar buiten: er zit een gemetseld portaal achter. Het wit dat daar voor #310 stond klopte dus ook niet.
- **Hersteld op dezelfde dag, grijze waas.** Bij regen en zwaar bewolkt weer lag er onder de kappen een waas over alles wat dichtbij was, tot 9 m in de regen en tot 37 m onder een dicht wolkendek. De som werd bij weinig mist overgeslagen omdat er dan niets van te zien zou zijn. Buiten klopt dat, maar onder een kap is het zo donker dat een duizendste van het licht buiten al opvalt. De som telt nu altijd. Dat kost lopend onder de hoge kap op telefoonformaat 0,9 ms per beeld (10,4 wordt 11,3) en op 1440 x 900 0,4 ms (7,4 wordt 7,8). Een kortere som voor helder weer scheelde maar 0,2 ms en is er niet in gekomen.
- **Bekeken.** Van perron naar middenperron en terug, langs beide perrons, de ruiten van de wachtkamer en de hal, tunnel, helling en trapgat; bij mist (dag, schemering, nacht), regen (dag, nacht), zwaar bewolkt en helder weer. Bij helder weer en in een regennacht verandert er bijna niets (gemiddeld 0,3 en 0,1 van 255).
- **Kosten op de Mac mini, mediaan per beeld, voor en na.** Er draaide een Blender van een andere sessie op één processorkern. Telefoonformaat (390 x 844, drie punten per beeldpunt): perron lopen op een gewone dag 12,3 en 11,8 ms, in de mist 12,2 en 12,4, middenperron in de mist 10,4 en 10,7. Op 1440 x 900: 8,1 en 8,4, 8,4 en 8,8, 7,3 en 7,4. Overal 60 beelden per seconde. Op een echte telefoon niet gemeten.
- **Nog niet.** De mist hangt stil en is overal even dicht: geen flarden. Hoogte telt niet mee, dus vlak onder de lage kap is hij iets te licht. Lampen verlichten de mist 's nachts niet.

## 28 december 2026: geen kringen meer in de golfplaat (#311, Claude Opus 5.6)

In de hoge kap stonden kringen en vlekken in de golfplaat (moiré): het sterkst vlak na een sprong naar een andere plek, en ook als je rondkijkt. De review-agent zag ze bij #310.

- **Oorzaak.** Een golf is 91 mm breed. Verderop in de kap vallen er maar twee of drie beeldpunten op een golf, en de textuur wordt iets te scherp gelezen. Tientallen beelden samen geven het juiste gemiddelde, maar na een sprong en onder het lopen zijn er hoogstens tien.
- **Vervagen.** Tussen 4,5 en 2,4 beeldpunten per golf verdwijnen de golven. Sta je langer stil dan 40 beelden, dan komen ze in anderhalve seconde terug, tot 1,5 beeldpunt per golf. Loop je weer, dan zijn ze in 0,2 seconde weg.
- **Het licht blijft kloppen.** Een golf staat gemiddeld 35 graden schuin en vangt daardoor ander licht dan een vlakke plaat. Laat je dat weg, dan wordt het verre dak paars en 0,3 stop te donker. Elk beeldpunt neemt daarom steeds een van vier standen van een golf, en het stapelen van de beelden middelt ze.
- **Nagemeten.** Tegen dezelfde plek op drie keer zo veel beeldpunten, op vier plekken in het dak: helderheid 0,04 tot 0,19 stop te donker (was 0,13 tot 0,18), kleur 0,02 tot 0,08 stop ernaast (was 0,01 tot 0,10). De verre kap in de zon, van boven gezien, was te donker en klopt nu met het gemiddelde van de golven vlakbij.
- **Wat niet werkte.** Het licht uit een wazigere trap van het rondom-beeld halen: 0,4 stop te donker. Twee kanten per beeldpunt uitrekenen: goed, maar 0,9 ms duurder. De standen in een vaste volgorde afwisselen: die loopt gelijk op met de verschuiving van de beelden, en dan blijft er een weefpatroon staan.
- **Bekeken.** Hoge kap, lage kap, middenperron en van boven, bij licht bewolkt, opklaring, zon, avondzon, regen en nacht.
- **Kosten op de Mac mini, mediaan per beeld, voor en na,** lopend onder de hoge kap met het dak groot in beeld. Telefoonformaat (390 x 844, drie punten per beeldpunt): 10,3 en 10,5 ms. Op 1440 x 900: 7,4 en 7,5. Overal 60 beelden per seconde.
- **Nog niet.** In de eerste zes tot tien beelden na een sprong is er heel lichte korrel in het verre dak. In spiegelbeelden is het verre dak vlak, zonder het licht op de schuine kanten.

**De lichte streep in het dak was zonlicht dat door het dak lekte (na de review).** Op `main` stond in de hoge kap een lichte streep, die in deze tak verderop
verdween. Het is geen weerkaatsing: hij heeft een rechte rand, is laat in de middag goudkleurig, en de bovenranden van de bogen lichtten mee op. In de schaduwkaart
stond een te grove uitvoering van het dak: rechte stukken die onder de boog liggen. Het echte dak stak er bovenuit en ving zon.

- Het gebeurt in de telefoonstand: daar past minder in de schaduwlijst, en mocht het dak bij jou in de buurt 0,265 m afwijken. Op de computer is dat 0,097 m, en
  daar was de streep er niet. Tot 0,2 m lekte er niets, bij 0,265 en 0,4 m wel.
- Golfplaat (`kapdak`) wijkt in de schaduw nu nooit meer dan 0,1 m af (`STRAK` in `model.js`). Dat kost 0,2% meer schaduw in de buurt (1.631.439 naar 1.634.262
  hoeken).
- Geprobeerd en niet nodig: geen zon op een plaat als de zon erachter staat. Dan blijven de bogen oplichten.
- Bekeken in de telefoonstand: hoge kap (beide kanten), lage kap, middenperron, gevel en spoorkant om 9.00, 12.40 en 15.40 uur UTC, helder weer. De streep is ook
  weg in WebKit. De rekentijd is na deze stap niet opnieuw gemeten.
- Let op bij het testen: staat er een `#` in het adres, dan telt wat achter het `?` staat niet mee. `?film=uit&telefoon` werkt, `#kaal#telefoon` niet.

## 28 december 2026: alle randen van de mist nagelopen met een meting (#264, Claude Opus 5.6)

Tim zag in de mist een witte baan boven de hoge ruiten van de hoge kap, aan de kant van het spoor. Dat was de derde rand waar het vak van de mist te krap was. Daarom zijn nu alle randen in een keer
nagelopen, met `gereedschap/weerproef/toets_mist.mjs` in plaats van met foto's.

**Hoe de toets werkt.** Hij leest de vorm uit de site (2,3 miljoen driehoeken, 5 cm nauwkeurig) en zoekt uit waar je vanaf de perrons kunt komen. Van elk vlak dat je daar ziet, een punt per vakje van
een halve meter, loopt hij de kijklijn na. Ziet een plek langs die lijn minder dan 15% van de hemel, dan is het daar donker; boven 60% is het open lucht. Samen 78.687 vlakken en de lucht.

**Wat hij vond op main:**

| Plek | Wat je zag | Oplossing |
|---|---|---|
| boven de hoge ruiten van de hoge kap | witte baan (de melding) | vak tot z -29 in plaats van -28, en iets hoger |
| tunnel onder het middenperron, naar de zuidelijke helling | een verblindend wit vlak | tunnelvak tot x 58 in plaats van 12,3 |
| noordelijke helling van het middenperron | witte waas onderaan | tunnelvak tot x -54 in plaats van -41,3 |
| doorgangen bij x -95 en x 90 tot 95 | witte waas tussen de muren | vak van de gebouwen tot x -95,2 en 95,2 |
| gevel en torens boven de kap, gezien vanaf het middenperron | een rechte schuine lijn, met te weinig mist eronder | een kijklijn die boven de dakrand binnenkomt gaat over het dak heen (`KAPRAND`) |

- De doorgang bij x 90 tot 95 is van boven open, maar zo smal dat er maar 0,2 tot 0,5 van de hemel te zien is. Het donkere vak zit daar dichter bij dan het licht van buiten.
- **Bekende afwijking:** aan de uiteinden van de perrons (x -155 en x 155) is het vak langer of breder dan het dak. Daar hangt iets te weinig mist. De toets meldt die twee apart.
- De toets gaat af op de stand van main, en is goed op deze.
- Rekentijd in de telefoonstand op de Mac, twee rondes om en om op het perron in de mist: 6,6 en 9,1 ms was het, 6,8 en 6,7 ms is het. Latere rondes tellen niet: toen liep er een lichtberekening op de
  videokaart. Twee rondes zijn te weinig voor een harde uitspraak. Niet gemeten op een echte telefoon.
  Later overgedaan met vier rondes op een rustige videokaart ([PR 314](https://github.com/thwhendriks/oud-nijmegen/pull/314)), ms voor en na: perron helder 7,31 en 7,38, perron in de mist 7,00 en 7,11,
  middenperron helder 7,40 en 7,39. Zonder mist zou het 7,08, 6,98 en 7,11 zijn. De mist kost dus hoogstens 0,3 ms.
- Bekeken in Chrome en WebKit, beide zonder fouten: hoge kap, kopgevels, tunnel, hellingen, doorgangen, gevel boven de kap, hal en plein; onder de hoge kap ook met zwaar bewolkt en helder weer.
  De tunnel was ook bij regen wit, en is dat nu niet meer.
- `d.z < 0.0, d.z > 0.0` tussen haakjes leest WGSL als `d.z<...>`. Dan werkt geen enkele shader meer.

## 28 december 2026: sterren en een donkerdere nacht (#264, Claude Opus 5.6)

Tim vond de nacht te vlak: "specifiek realistische sterren aan de lucht en een wat donkerdere basislucht", met externe libraries waar dat logisch is. De nachtlucht was één egale blauwe kleur, zo licht
als bij volle maan.

**Wat er staat (`sterren.js`):**

- **3896 echte sterren**, tot helderheid 6: wat je met het blote oog kunt zien. Uit [d3-celestial](https://github.com/ofrohn/d3-celestial) 0.7.35 (BSD-3-Clause), dat ze uit XHIP haalt, een bewerking van de
  catalogus van Hipparcos. `gereedschap/sterren.mjs` maakt er `sterren_data.js` van (87 kB, met de licentie erin). Het pakket zelf is 51 MB en dus geen afhankelijkheid.
- **De Melkweg** uit hetzelfde pakket: vijf omtrekken, vervaagd tot een gloed van 256 bij 128 punten. De donkere stofband in de Zwaan zit er nog in.
- **Hoe de hemel gedraaid staat** en waar Mercurius, Venus, Mars, Jupiter en Saturnus staan, rekent [astronomy-engine](https://github.com/cosinekitty/astronomy) 2.1.19 (MIT) uit, voor de gekozen tijd. suncalc
  kent geen sterren en planeten. Het bestand (116 kB) en de sterren worden pas opgehaald als de zon onder is.
- Ze worden bij de lucht opgeteld. Daardoor komen in de schemering de felste het eerst, verdwijnen ze achter wolken en in mist, en zijn ze vlak boven de horizon zwakker en roder. De kleur volgt uit de
  gemeten B-V. Ze fonkelen, planeten niet, en niets fonkelt als het toestel om minder beweging vraagt.
- **De basislucht** is recht boven je nog ongeveer een derde van wat hij was; aan de horizon blijft hij gelijk (`NACHT` in `lucht.js`). Onder een gesloten wolkendek verandert er niets.
- **Het licht op de grond is niet veranderd.** Tim keurde dat op 27 december goed (PR 279). Alleen de lucht die je ziet is donkerder; het licht op het station, de mist en de spiegelbeelden rekenen
  met dezelfde nachtlucht als eerst. In een eerste versie werd ook het plein 15 tot 35% donkerder in beeld. De andere sessies wezen daarop.

**Wat er misging.** Het stapelen van beelden schuift het verleden van de lucht met de wolken mee. Een ster vlak naast donkere lucht paste daar altijd bij, en veegde dus uit tot een flauw streepje. Nu telt bij
een ster het verleden van zijn eigen plek, en zonder wolken schuift er niets mee.

**Getoetst** (`weerproef/toets.mjs`): zon en maan door dezelfde draaiing komen binnen 0,8 graad uit waar suncalc ze ziet (het verschil is straalbreking, en bij de maan ook dat je niet in het midden van de aarde
staat). De Poolster staat op 52 graden in het noorden. Op 6 februari 1937 was Venus avondster: 's avonds staat hij links boven het station.

**Keuzes op het oog (C):** hoe fel de sterren en de Melkweg zijn, en hoe donker de lucht is. **Niet gedaan:** de maan tekenen, en sterren in plassen en ruiten.

## 29 december 2026: spiegelingen bij open deuren (#264, #308, Claude Opus 5.6)

In [PR 317](https://github.com/thwhendriks/oud-nijmegen/pull/317) staan de deuren open. Die bouw is nagelopen op mist, regen en spiegelingen, overdag en 's nachts. De mist en de regen kloppen: in de hal en
de wachtkamer hangt niets, en `toets_mist.mjs` slaagt. De vaste vlakken waar ruiten in liggen (`VLAKKEN` in `rondkijk.js`) kloppen nog. Vier dingen in de spiegelingen klopten niet.

| Plek | Wat je zag | Oplossing |
|---|---|---|
| open deuren aan het plein | de ruiten waren blauw van een lege lucht, 's nachts donkerblauw | de ruit spiegelt nu de muur ernaast of de hal |
| open deuren aan het perron | witte vlekken en een grof wit blokje van een lamp | idem |
| bovenlichten van de wachtkamer, 's nachts | ze gloeiden fel beige in een donkere kamer | ze rekenen met het licht van het perron in plaats van met de lampen van de hal |
| balken in de portalen, overdag | blauwe strepen | ze spiegelen het plafond waar ze aan hangen, in plaats van de hoge ramen van de hal |

- **Waarom het bij deuren misging.** De ruiten spiegelen een beeld van wat er vóór de gevel ligt. Een open deur staat dwars op de gevel en kijkt langs de muur of naar binnen. Dat staat niet in dat beeld, en dan
  bleef er lege lucht over.
- **Zoeken in het beeld zelf** (`inBeeld` in `shaders.js`). Wat een open deur spiegelt staat bijna altijd ook zelf in beeld. De ruit volgt de straal door de diepte van nu en leest de kleur uit het vorige beeld.
  Daarvoor worden de ruiten in een eigen stap getekend, alleen als je binnen 40 m van de deuren bent (`DEUREN` in `rondkijk.js`).
- **Wat er misging.** In een eerste versie liep er tijdens het lopen een weefpatroon over de ruiten. Op foto's van een stilstaand beeld was dat niet te zien, want dan middelt de kijker het weg. Of een straal iets
  raakte hing af van waar de zoekstappen vielen. Nu zoekt hij eerst precies op waar de straal ergens achter verdwijnt, en beslist daarna of dat raak is.
- **Staat het niet in beeld,** dan telt waar de straal de gevel raakt (`achterDeur`): in een deuropening is het de hal of de wachtkamer, ernaast baksteen. De plaats van de openingen is gemeten in het model.
  De kleur van de muur en van de donkere kamer is een schatting (C).
- **De versie met dichte deuren** verandert niet, op de wachtkamer 's nachts en het hout binnen in de portalen na.
- **Rekentijd:** geen meetbaar verschil. Vier rondes om en om, telefoonstand op de Mac, bij gelijke scherpte (mediaan). Niet gemeten op een echte telefoon.

| ms per beeld, helder weer | voor | na |
|---|---|---|
| plein, recht voor de deuren | 7,09 | 6,95 |
| plein, vlak bij een open deur | 6,77 | 6,78 |
| perron, langs de deuren | 7,79 | 7,62 |
| middenperron, ver van de deuren | 7,55 | 7,50 |

  De verschillen vallen binnen de spreiding tussen de rondes (tot 0,6 ms).
- Bekeken in Chrome (dag, nacht, regen, mist) en in WebKit in de telefoonstand, zonder fouten.
- **Nog niet:** 's nachts valt er door de open deuren geen licht uit de hal op de stoep en het perron. Dat hoort in het gebakken licht. In de wachtkamer 3e klasse hangt nog geen lamp, dus die is 's nachts donker.

## 29-12-2026 · De ramshoorns van de middenboog (#256, Codex GPT-6)

- De [ornamentkaart](../ornamenten/ramshoorn.toml) bepaalt het standpunt. Open de volledige kijker met
  `?plek=Ramshoorns`. Het oog staat op (5,92, 9,12, 4,64) m in Blender-assen. De beeldhoek is 29 graden over
  de korte kant. Vanaf de eerste positie liep de lampkabel voor de linkerhoorn. Vijf posities vergeleken.
- De groep `binnen_snijwerk_ramshoorn_vc` houdt alle 244.542 driehoeken bij de export uit Blender.
  Voor het licht worden lange zijden verdeeld bij 6 cm. In de webbestanden blijft het fijnste niveau op
  251.372 driehoeken, het grofste telt er 88. Positiestappen van 0,0153 en 0,0305 mm. De gebruikelijke
  extra vereenvoudiging van 0,4 mm vervalt voor ornamenten. Binnen 3 m krijgen de fijne vlakken meer
  gewicht bij het laden en tekenen. De grens voor het geheugen van de telefoon blijft gelijk.
- Voor de lokale controle is de bestaande stationsbouw van de60a59f hergebruikt voor de ongewijzigde delen.
  In de hal is het oude bladkapiteel vervangen door de nieuwe export. Zichtbaarheid en voorrang zijn opnieuw
  berekend. Zes rondes indirect licht over de hele vorm, daarna alleen de drie groepen snijwerk met gemiddeld
  1.024 stralen per punt. Voor de ram zijn dat 186.366 punten. De omgeving, overige lichtgegevens en het
  weerraster zijn hergebruikt. De toets van het raster slaagt. De galm is opnieuw berekend met de aangepaste
  hal. De 23.538 mogelijke luisterplekken uit de oude en nieuwe vloer zijn identiek.
  Een volgende bouw uit de broncode loopt via [volledig.sh](gereedschap/volledig.sh) zoals beschreven in
  [het recept](../ornamenten/README.md).
- `toets_ornament.mjs` leest de ingepakte vorm met de modellezer van de kijker. Gecontroleerd in Chromium
  op 1440 × 940 en met een gesimuleerd telefoonscherm van 390 × 844 bij dubbele pixeldichtheid. Beide
  laden alle 45 pagina's van het fijnste niveau voor dit kapiteel. Op de telefoon blijven delen van de
  omgeving grover. De lokale stationsversie inclusief weer en geluid beslaat 573,3 MB op schijf.
- Alle 110 vluchten tussen de vaste standpunten slagen, evenals de springproef (50 ritten per instelling).
  Bij willekeurige wandelingen meldt de loopproef negen muurpassages en bij willekeurige vluchten drie
  onbereikbare routes en twee snelheidssprongen. Met dezelfde standpunten en de oude botsingsgegevens
  zijn die aantallen gelijk. Geen afwijking in de bereikte doelen.

## 29-12-2026 · Glas en spiegelingen tijdens het lopen (Codex GPT-6)

- De kijker leest bij het laden de vlakken van de heldere ruiten, ook van de zijgevels en de deuren.
  Hij kiest er hoogstens drie op grond van hun geschatte grootte in beeld en de diepte uit de lichtmeting.
  Ruiten in hetzelfde vlak delen een opname. Wat buiten die opnamen valt gebruikt het omgevingsbeeld.
  Bij dwars glas blijft ook het zoeken in de diepte van het scherm beschikbaar.
- De camera spiegelt in het vlak van de ruit. Tussen opnamen volgt de weerkaatste straal de beweging
  van het oog met de opgeslagen diepte. De oude opname vloeit over in de nieuwe. De glasvlakken en
  de kubussen van de ruimten delen één extra tekenbeurt per beeld. De vorige laag van een ruimte
  blijft tot het einde van de overgang bezet, ook bij het opstarten en bij een grote verplaatsing.
- De brekingsindex van 1,46 komt uit de materiaalbeschrijving. De twee grensvlakken tellen samen één
  keer mee bij als plaat gemodelleerde ruiten. Golving ligt vast op het glas. De sterkte is een schatting
  naar RAN F65730 en F65731. Het lood heeft het patroon van tegelbeeld en wordt gefilterd op pixelmaat.
  De kap en de achterliggende ruiten van de wachtkamer verstrooien licht. De rozet houdt blank glas.
- Getoetst met `node gereedschap/toets_glas.mjs` en in Chromium met WebGPU, ook met vast licht en
  met mobiel schermformaat op de Mac. In een eerste bewegingsproef van 66 beelden per plek schoof
  het oog 2,5 mm per beeld naar de ruit bij 1280 × 720, tekenschaal 0,8. Gemiddelde absolute tweede
  verschillen in het groene kanaal van een vaste uitsnede, na de aanloop, in stappen van 1/255.

  | Plek | Voor | Eerste proef |
  |---|---:|---:|
  | Loket | 1,397 | 1,270 |
  | Perron | 1,266 | 1,102 |
  | Glas-in-lood | 1,149 | 1,175 |

  Hierin tellen ook parallax, lichtveranderingen en het bewegen van de loodlijnen mee. Na deze meting
  is bij lage beeldsnelheid minstens één tussenbeeld voor de overgang toegevoegd en rekenkundig
  getoetst. De onderstaande eindproef bevat deze laatste aanpassing.

### Eindproef op model 44eaecbfaa

Twee geïsoleerde kopieën van de kijker verschilden alleen in motor, shaders, rondkijk, ruimten
en weerlaag. De modelgegevens waren voor beide gelijk. Een eerdere, door een modelwisseling
onderbroken proef telt hier niet mee. Chromium met WebGPU op de Mac, 1280 × 720, tekenmaat
1024 × 576, levend weer op 21 juni 1937 om 15.00 UTC en bewegingsonscherpte uit.
Geen gemelde fouten van WebGPU. Het hoofdbeeld en de meetuitsneden zijn apart gemeten.

| Route | Beelden na aanloop | Gemiddelde fps oud / nieuw | Frametime p95 oud / nieuw in ms |
|---|---:|---:|---:|
| Vleugel | 168 | 60 / 60 | 17,5 / 17,5 |
| Glas-in-lood | 168 | 60 / 60 | 17,5 / 17,6 |
| Deuren | 133 | 60 / 60 | 17,6 / 17,5 |
| Hal | 138 | 60 / 60 | 17,5 / 17,6 |
| Perron | 153 | 60 / 60 | 17,5 / 17,4 |

De langste van 760 frametijden was 19,5 ms met de oude en 18,7 ms met de nieuwe ruiten.
De browser begrenst deze proef op 60 beelden per seconde. Dit geeft geen maximum voor andere
schermmaten of apparaten. Er is geen echte telefoon gemeten.

Gemiddeld absoluut tweede verschil in groen, in stappen van 1/255, als in de eerste proef.
Tijdens het naderen schoof het oog 2,5 mm per beeld. Bij rust stond de camera stil en bleef de
kijker tekenen. Na de eerste tien verschillen zijn de gemiddelden berekend.

| Uitsnede | Naderen oud / nieuw | Stilstand oud / nieuw |
|---|---:|---:|
| Glas-in-lood | 1,256 / 1,188 | 0,694 / 0,573 |
| Perron | 1,286 / 1,018 | 0,471 / 0,206 |
| Loket met randen | 1,605 / 1,543 | 0,831 / 0,940 |

De schommelingen bij het loket verschillen per plek. De oorspronkelijke kleine uitsnede gaf
1,413 en 1,462 tijdens het naderen (66 beelden). De bredere meting met de glasranden en
minder hout gaf 1,605 en 1,543 (105 beelden). In rust (80 beelden) steeg het verschil bij dit
loket met 0,109 op een schaal van 255. De meting omvat ook de doorkijk en de automatische
belichting. Het is één rit per variant en geen afzonderlijke meting van uitsluitend de spiegeling.

## 29-12-2026 · Zuilvoeten en contactschaduw (Codex GPT-6)

De onderzochte zuil in de hal staat op de vloer. In de webgegevens liggen beide op
0,640625 m. De drie schaduwkaarten van de zon en het vooraf berekende omgevingslicht
(op hoekpunten en lichtkaarten) lieten bij deze aansluiting maar weinig contrast zien.

- De volledige WebGPU-kijker berekent daarom bij ieder getekend beeld hoeveel van de
  nabije omgeving is afgeschermd. `web/volledig/contact.js` gebruikt de bestaande
  dieptekaart. Op een vlak bepaalt de kleinste dieptesprong aan weerszijden de helling.
  Vier draaiende richtingen met elk vier stappen (telefoon drie) zoeken de hoogste
  beschutte hoek. De invloed valt snel af met de afstand in 3D, tot maximaal 38 cm
  en 96 beeldpunten. Dit zijn instellingen op het oog. Een verre muur achter een
  smalle poot hoort geen donkere rand te geven. Buiten beeld en achter het eerste
  zichtbare oppervlak ontbreekt de diepte voor deze aanvulling.
- `shaders.js` schat het aandeel omgevingslicht en doffe glans. Zo telt de schaduw
  minder mee bij direct zonlicht, lampen en spiegelingen. `motor.js` gebruikt het
  alfakanaal van het hoofdbeeld voor dat onderscheid en daarna voor de afscherming.
  De bestaande stapeling middelt die samen met de kleur. De betrouwbaarheidsweergave
  blijft vrij van de extra schaduw. Met `?contact=uit` of `&contact=uit` vervalt de
  extra tekenstap. De beeldformaten blijven bij die vergelijking gelijk.
- Hoofdbeeld en het tussenbeeld van de vloerspiegel gebruiken RGBA16F. Tegenover de
  compacte variant kost dat bij 1280 × 720 samen circa 4,7 MB extra. Geen tweede
  geometriepassage, aangepaste modellen of opnieuw gebakken kaarten nodig.

### Controle op de Mac

Geïsoleerd vergeleken op model `44eaecbfaa` met dezelfde glasversie en dezelfde camera
en belichting voor beide standen. Beelden van zuilvoet, perron, rij kolommen, loketten
en hal in de lokale vergelijking. Op een vlak en bij een grote dieptesprong was de
afscherming in de rekentoets nul. Ook glas- en ornamenttoets geslaagd.

Tijdens het lopen bij 1024 × 576 intern waren er vier korte metingen van 52 beelden
per plek, in de volgorde uit, aan, aan, uit. De eerste twaalf beelden zijn overgeslagen.
Hieronder het gemiddelde van de twee medianen per stand in milliseconden.

| Plek | Beeld uit | Beeld aan | GPU uit | GPU aan |
|---|---:|---:|---:|---:|
| Zuil in de hal | 16,60 | 16,65 | 7,39 | 8,12 |
| IJzer op het perron | 16,70 | 16,70 | 6,53 | 6,23 |

De korte GPU-metingen variëren. Bij de eindcontrole van de lokale kijker op 1280 × 720
was de mediane GPU-tijd met de laag bij zuil, ijzer en hal respectievelijk 0,55, 0,97 en
0,75 ms hoger. Geen WebGPU-fouten bij de vaste belichting, regen in de nacht, zwaar
bewolkt weer en de proef op telefoonformaat (390 × 844, tweemaal zoveel pixels per as,
op de Mac). Op een fysieke telefoon is de snelheid niet gemeten.

## 1 januari 2027 · Glasreflecties zelf instellen en meten (PRD van 1 januari, hoort bij #339, Claude Opus 5.6)

Tim wilde zelf kunnen kiezen hoeveel glasvlakken tegelijk spiegelen, en meten wat dat kost. Aanleiding: voor de etalage van het tramhuisje
verdween op 4 m een roze meetstaaf uit de ruit. Alles is gebouwd en getoetst op station-4 (model `14cb0022e9`, reflecties versie 7).

### Wat erbij kwam

- **Glasreflecties** onder Scherpte: Automatisch, of hoogstens 0 tot en met 4 vlakken. Zonder herladen, en elke sessie begint op Automatisch.
- **Toon meetwaarden**: een regel in beeld met actieve vlakken en de grens, echt vernieuwde opnamen, getekende beelden, P95, scherpte en de reden
  als de grens niet gehaald wordt.
- **Vergelijk hier**: vier ritten (A, B, B, A) op dezelfde tijdlijn, met vaste scherpte en stilstaand weer. Ongeldige ritten gaan over. De kaart
  trekt geen conclusie als het extra vlak niet meedeed, als het scherm de grens was of als de paren elkaar tegenspreken.
- **Verdeling van de vlakken**: zoals nu, of nieuw als proef. De standaard is niet veranderd.
- De code staat in `glasgrens.js`, `glasproef.js`, `glasmenu.js` en `glasverdeling.js`. In de gedeelde bestanden staan alleen haakjes.

### Waarom de staaf verdween

Het onderzoek van 31 december dacht aan verschuiving: het portaal ligt 60 cm voor de etalage en ze delen een opname. Dat bleek niet de oorzaak.
De shader wijst het lenen af, omdat de opgeslagen normaal van een ruit in een schuine gevel te grof is afgerond (2 x 8 bits, hier 0,31° ernaast).
Van de marge van 64 cm blijft 38 cm over. De etalage heeft dan geen vlakopname en toont het omgevingsbeeld: ook de boom achter je verdwijnt.
Een controle met de exacte normaal zag wel roze, en dat was de tegenstrijdigheid uit het onderzoek.

| Roze beeldpunten in de etalage | 1,5 m | 4 m | 8 m | 12 m | 16 m | 24 m | 32 m |
|---|---:|---:|---:|---:|---:|---:|---:|
| Zoals nu, 3 vlakken | 768 | **0** | 391 | 254 | 167 | 80 | 41 |
| Met een vierde vlak | 768 | **0** | 391 | 253 | 165 | 80 | 40 |
| Keuze van nu, lenen hersteld | 768 | 297 | 390 | 254 | 166 | 81 | 42 |
| Nieuwe verdeling, 3 vlakken | 768 | 595 | 328 | 192 | 122 | 46 | 23 |
| Zonder staaf | 0 | 0 | 0 | 0 | 0 | 0 | 0 |

Geteld in een vierkant van 32 × 32 in het eindbeeld, telefoonprofiel, 1280 × 720. Bij schuin lopen van 6 naar 2,2 m en terug bleef de staaf in
elke variant in beeld: wie aan komt lopen neemt de opname van de etalage mee. Het gat ontstaat als je ergens aankomt, na een sprong of een tik.
Van verder weg is de staaf in de nieuwe verdeling zwakker, want daar leent de etalage van het portaal. Hij blijft overal zichtbaar.

### De nieuwe verdeling

Van een vlak ervoor lenen gaat goed tot zo'n 20 beeldpunten verschuiving. Van een vlak erachter lenen laat de gevel zelf zien en is vanaf 16
beeldpunten slechter dan geen opname. De nieuwe verdeling rekent met die twee grenzen en herstelt het lenen in schuine gevels. Het glas bij het
tramhuisje zit met vier vlakken op 4 m nog 9% van het ideaal af (nu 34%), en opzij 7% (nu 59%). Met drie vlakken is dat 29 en 8%. Op perron en
perrongevel is hij gelijk. Op het plein (74 en 80%) en in de hal (34 en 36%) is hij in getallen iets slechter, en in de beelden niet te
onderscheiden. De tabel staat in `REFLECTIES.md`.

**Er is ook verlies.** Met drie vlakken krijgt de etalage haar spiegelbeeld terug, en raakt de smalle zijruit van het portaal het hare kwijt. Met
vier vlakken hebben ze het allebei. Van de negen ruiten bij het tramhuisje waarin een staaf te zien hoort te zijn, tonen er nu zes hem (66% van
dat glas), met drie en met vier vlakken. Met de nieuwe verdeling is dat 90% met drie en 98% met vier vlakken. Meer vlakken en beter verdelen
versterken elkaar dus: los van elkaar doet het vierde vlak hier niets.

Wat niet werkte, en waarom:

- De eerste versie verbood lenen van achteren helemaal. Dat was op perron en plein slechter dan versie 7.
- Twee eerdere versies van deze maat klopten niet. Waar je de ene ruit door de andere ziet, had in het ideaal maar één van de twee een eigen
  opname. Dat gaf onder meer "67% naar 15%". Het viel op doordat dezelfde vlakken op 1,5 m verschillende cijfers gaven.
- De eerste drempels waren te streng: ze kwamen uit de breedte van de staaf in plaats van uit beelden.
- Zichtbaar glas laten voorgaan op de ruiten naast het beeld. Op het plein houdt de planner in rust twee van de drie vlakken voor die ruiten vast.
  Dat is met opzet, voor snel draaien naar het tramhuisje (#339, stap 4). In een losse proef scheelde het op het plein weinig. Niet gebouwd.

### Automatisch is gelijk gebleven

- `toets_glasgrens.mjs` laat de planner van `main` en de nieuwe naast elkaar lopen: 5.838 nagerekende beelden, geen verschil. De toets ziet twaalf
  van twaalf kleine veranderingen die ik er expres in maakte.
- `glasproef.mjs gelijk` doet hetzelfde in de echte kijker, met een vaste klok: 321 beelden met 28 verschillende keuzes, elk getal dat naar de
  videokaart gaat is gelijk. Het eindbeeld is daar geen bewijs: dat wisselt
  ook als `main` tegen zichzelf loopt (toen zelfs meer dan nu, 78 tegen 11% van de beeldpunten), want de stapeling van beelden hangt af van de timing.

### Vergelijk hier in de echte kijker

Alles in het telefoonprofiel. Elke keer vier geldige ritten, niets bijgeladen, 60 beelden per seconde in beide standen, en alles terug zoals het was.

| Plek | Vlak 4 deed mee | Videokaart, mediaan met 3 en 4 | P95 met 3 en 4 |
|---|---:|---:|---:|
| Tramhuisje, 3 m, licht weer | 11% | 8,5 en 8,5 ms | 10,3 en 10,4 ms |
| Van de luifel door de deur de hal in, regen | 23% | 8,9 en 8,9 ms | 11,3 en 11,3 ms |
| Rijwielstalling, een rustige plek | 0% | 8,7 en 8,4 ms | 11,1 en 11,0 ms |
| Tramhuisje in Safari's motor, iPad-maat | 46% | 10,1 en 10,2 ms | 13,0 en 13,3 ms |

Op de rustige plek meldt de kaart dat het extra vlak niet meedeed, en wijst hij een kwartslag verder een kant met vier vlakken aan. De Mac was
tijdens deze proeven niet vrij.

Op een stille Mac (2 januari, 01.01 tot 01.05 uur, last onder 6) bleef alles op 60 beelden per seconde:

| Plek en profiel | Vlak 4 deed mee | Videokaart, mediaan met 3 en 4 | P95 met 3 en 4 |
|---|---:|---:|---:|
| Hal, telefoon, 1280 × 720 | 36% | 7,2 en 7,3 ms | 11,2 en 11,3 ms |
| Dezelfde rit meteen daarna | 38% | 7,2 en 7,2 ms | 11,2 en 11,0 ms |
| Hal, computer, 1920 × 1080 | 37% | 8,9 en 8,9 ms | 12,4 en 12,4 ms |
| Tramhuisje, 4 m, telefoon, nieuwe verdeling | 42% | 8,5 en 8,6 ms | 11,5 en 11,6 ms |

Het vierde vlak kost op de Mac dus niets meetbaars. Dat past bij de planner: die maakt per beeld hoogstens één opname, ook met vier vlakken.

### Fouten die de proeven vonden, en die hersteld zijn

- Wisselen van verdeling liet de oude opnamen staan. Dan leek er niets te veranderen.
- Stoppen na de vierde rit, of tijdens het zoeken naar een drukkere kant, gooide de uitslag weg.
- Tijdens de ritten werd er nog bijgeladen. Nu staat ook dat stil, zodat alle vier de ritten hetzelfde detail hebben.
- In Safari rondt de klok af op hele ms en komt een beeld soms 4 ms vroeger of later. De kaart zei "22% te laat" terwijl er niets gemist was. Het
  oordeel telt nu beelden die echt een beurt van het scherm missen.
- Een kijkhoek die een hele slag verspringt gaf bij het naspelen een wilde draai.
- De ruitenproef begon elke verdeling met de opnamen van de vorige. Daardoor leek de verdeling van nu beter dan hij is.

### Safari's motor op de Mac

`motor=webkit` draait een proef in de WebKit van macOS, zonder iets te installeren ([webkit.mjs](gereedschap/webkit.mjs)). Er is WebGPU, en de tijden
van de videokaart zijn er ook. Het venster moet met een randje in beeld staan, anders tekent WebKit niets. De proefmap voor de iPad
liep er zonder fouten: de shader wordt geaccepteerd, elke grens van 0 tot en met 4 wordt gehaald, en de roze staaf is met de nieuwe verdeling op
alle zeven afstanden te zien.

### Niet getoetst

- Safari op de M1-iPad zelf, en dus de snelheid en het geheugen daar. Dat moet Tim doen. De stappen staan in de pull request.
- Een warm toestel over langere tijd.
- Zes vlakken. Het menu biedt ze niet aan.
