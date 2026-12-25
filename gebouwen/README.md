# Gebouwen

Elk gebouw is een map met tekstbestanden. Het 3D-model wordt daaruit gebouwd.
Het Blender-bestand zelf staat niet in git. Hoe een gebouw ontstaat, van bron tot model,
staat in [WERKWIJZE.md](../WERKWIJZE.md).

Het station (G0228) is het eerste gebouw en het voorbeeld voor de rest:

```
gebouwen/G0228_station/
├── gebouw.toml           maten, bouwdelen, omgeving, licht en uitvoer, met bron en betrouwbaarheid per deel
├── interieur.toml        de hal en de andere ruimten binnen
├── aanzichten.toml       aanzichten op schaal, om naast de tekeningen te leggen
├── bouw.py               Blender-script dat het gebouw opbouwt uit gebouw.toml
├── bouwlib/              de code per onderdeel: station, torens, topgevels, interieur, omgeving, materialen, uitvoer
├── hulp/                 hulpscripts: meten op de tekening, camera bij een foto zoeken, webmodel verkleinen, publiceren
├── boom/                 de boom: een dossier per onderdeel, met tekeningen, foto's, maten en open vragen
├── VOLGORDE.md           de volgorde van het werk
├── bronnen.md            de referentiefoto's (documentnummers en links)
├── OPDRACHT.md           de opdracht voor de buitenkant
├── OPDRACHT_INTERIEUR.md de opdracht voor het interieur
├── LOGBOEK.md            wat er per ronde is gedaan, en wat niet lukte
├── LOGBOEK_INTERIEUR.md  hetzelfde voor het interieur
├── referenties/          de tekeningen en foto's zelf, alleen op je eigen computer (niet in git)
├── three/                de kijker voor de browser: pagina, instellingen, inpakken en publiceren, met een eigen logboek
└── voorbeeld/            renders (PNG), de modellen (GLB) en de demopagina
```

## Waarom tekst als bron

- Git kan tekst vergelijken en samenvoegen. Een `.blend`-bestand niet.
- Iedereen kan een maat aanpassen in de browser, met een bron erbij.
- Een AI-agent kan het lezen, aanpassen en opnieuw bouwen.
- Elke maat is terug te vinden: wie, wanneer, op basis van welke tekening of foto.

## Waarom TOML

Het Python in Blender leest TOML zonder iets te installeren (`tomllib`).
Het formaat is leesbaar en staat commentaar toe.

## Bouwen

    scripts/blender.sh --background --python gebouwen/G0228_station/bouw.py

Zonder opties maakt dit alles in `voorbeeld/`: de vergelijkingen, de betrouwbaarheidskaart, de
eindrender, de GLB en het webmodel. Het bakken van het licht voor het webmodel duurt lang (zie de
rekentijden in het logboek). Voor een snelle ronde:

    scripts/blender.sh --background --python gebouwen/G0228_station/bouw.py -- --render GN8177 --kwaliteit werk

Met `--render geen` bouw je alleen het model, in een paar seconden. De andere opties staan
bovenaan in `bouw.py`.

## De kijker voor de browser

De kijker in `three/` laat het plein, de hal en het perron als één ruimte zien. Hij gebruikt hetzelfde model, maar
wordt apart gebouwd:

1. `bouw.py -- --three` bakt kleur en licht (enkele uren), met `THREE_TELEFOON=1` voor de telefoonversie
   (ongeveer een half uur). `bouw.py -- --three-planten` maakt de bomen, struiken en het gras.
2. `node three/gereedschap/pak.mjs` pakt alles in tot een website in `three/site/`.
3. `three/gereedschap/publiceer.sh` zet die online. Doe dat alleen na akkoord van de beheerder.

Op de openbare pagina `proef/` speelt een film tijdens het laden. Die komt alleen mee als je stap 2 en 3 met `THREE_FILM=1` draait en
de film in `three/uit/film/` staat (hij staat niet in git, `three/film/maak.sh` maakt hem). Vergeet je dat, dan verdwijnt hij van de website.

Stap 1 en 2 gaan ook in één keer, met controles erbij: `three/gereedschap/alles.sh <commit>`. Stopt dat onderweg, dan gaat
dezelfde opdracht verder waar hij was. Het script publiceert niets.

Alle keuzes voor licht, detail en de grenzen voor telefoons staan in `three/instellingen.toml`; wat er per ronde is
gedaan staat in `three/LOGBOEK_THREE.md`.

## Toetsen

Leg het model eerst naast de tekening, dan naast de foto:

1. Bouw met `--render geen --blend /tmp/station.blend` en maak daarna de aanzichten op schaal:

       scripts/blender.sh --background /tmp/station.blend --python scripts/aanzichten.py -- gebouwen/G0228_station/aanzichten.toml UITMAP

   Leg elk aanzicht naast de uitsnede van het blad, op dezelfde schaal.
2. Render vanaf het standpunt van een referentiefoto (`--render NAAM`) en leg de render naast de foto.

Zet de vergelijkingen in de pull request met `scripts/review_beelden.py` (zie [AGENTS.md](../AGENTS.md)).
Archiefbeelden horen niet in deze map of in `voorbeeld/`.

## Met de hand gemodelleerde onderdelen

Een ornament dat je niet uit code wilt opbouwen, kun je aanleveren als los GLB-bestand
in `onderdelen/` in de map van het gebouw. Noem in `gebouw.toml` de bron en de
betrouwbaarheid, net als bij elk ander deel. Dit is nog niet gebruikt: het station heeft
geen map `onderdelen/`, en `bouw.py` plaatst zulke bestanden nog niet.

## Een nieuw gebouw beginnen

Maak eerst een issue met het label `gebouw`. Daarin staan het nummer uit de inventaris,
de map, de branch en de punten waaraan het werk moet voldoen.

Kopieer `_sjabloon/gebouw.toml` naar een nieuwe map met het nummer uit
`inventaris/gebouwen.csv`. Het sjabloon heeft alleen het gegevensbestand: het bouwscript, de
boom en de logboeken van het station zijn het voorbeeld. Zet de bronnen op orde en deel het
gebouw op in een boom voordat je gaat bouwen (zie [WERKWIJZE.md](../WERKWIJZE.md)).
