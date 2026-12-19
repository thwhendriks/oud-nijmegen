# Gebouwen

Elk gebouw is een map met tekstbestanden. Het 3D-model wordt daaruit gebouwd.
Het Blender-bestand zelf staat niet in git.

```
gebouwen/G0228_station/
├── gebouw.toml    maten, bouwdelen, bronnen en betrouwbaarheid per deel
├── bouw.py        Blender-script dat het gebouw opbouwt uit gebouw.toml
├── bronnen.md     de referentiefoto's (documentnummers en links)
├── OPDRACHT.md    de opdracht voor wie het gebouw bouwt (mens of AI-agent)
├── LOGBOEK.md     wat er per ronde is gedaan, en wat niet lukte
├── referenties/   de foto's zelf, alleen op je eigen computer (niet in git)
└── voorbeeld/     renders (PNG), het model (GLB) en een pagina om het in de browser te bekijken
```

## Waarom tekst als bron

- Git kan tekst vergelijken en samenvoegen. Een `.blend`-bestand niet.
- Iedereen kan een maat aanpassen in de browser, met een bron erbij.
- Een AI-agent kan het lezen, aanpassen en opnieuw bouwen.
- Elke maat is terug te vinden: wie, wanneer, op basis van welke foto.

## Waarom TOML

Het Python in Blender leest TOML zonder iets te installeren (`tomllib`).
Het formaat is leesbaar en staat commentaar toe.

## Bouwen

    scripts/blender.sh --background --python gebouwen/G0228_station/bouw.py

Dit maakt de renders en het GLB-bestand in `voorbeeld/`.

## Met de hand gemodelleerde onderdelen

Een ornament dat je niet uit code wilt opbouwen, lever je aan als los GLB-bestand
in `onderdelen/` in de map van het gebouw. Het script plaatst het. Noem in
`gebouw.toml` de bron en de betrouwbaarheid, net als bij elk ander deel.

## Een nieuw gebouw beginnen

Maak eerst een issue met het label `gebouw`. Daarin staan het nummer uit de inventaris,
de map, de branch en de punten waaraan het werk moet voldoen.

Kopieer `_sjabloon/gebouw.toml` naar een nieuwe map met het nummer uit
`inventaris/gebouwen.csv`.
