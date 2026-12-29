# Weerproef (#264)

**Sinds ronde 2 zit het weer in de kijker zelf** (`web/volledig/weerlaag.js`, `weerlicht.js` en `lucht.js`): paneel "meer", Levend weer, of `#levend` achter het adres.
`proef.js`, `server.mjs`, `meet.mjs` en `vergelijk.py` horen bij ronde 1. Ze plakken stukken in de shaders van toen en werken alleen met de stand van 27 december (8978af2b).
Nog in gebruik zijn `toets.mjs`, `toets_licht.mjs`, `toets_mist.mjs` en `zonnestand.mjs`.

## Het licht opnieuw berekenen

Nodig na een verbouwing die het licht verandert. Past het oude licht niet meer bij het model, dan stopt `delen_site.mjs`.

1. Per zonnestand: `node zonnestand.mjs <map met vorm.*> <werkmap> <azimut> <hoogte>`, dan het lichtprogramma (`lichtprog bak <werkmap> 256 4 "<onderdelen>"`), dan
   `python ../licht_raster.py monster <werkmap> <monsters>/<naam>.npz`. Dat duurt 5 tot 6 minuten per stand op een M1. De standen staan in `weer.json`. Een naam met een t is alleen om te toetsen.
2. De lampen: hetzelfde met `159 19 alleen-lampen`, en dan `licht_raster.py lampen <werkmap> <monsters>/lampen.npz`.
3. De lantaarns op straat: `zonnestand.mjs` met `159 19` en nog eens met `159 19 alleen-lampen`, het lichtprogramma met 512 stralen op `buiten_kassei_lm,buiten_trottoir_lm,buiten_terrein_lm,buiten_trottoirband_lm`, en dan
   `licht_raster.py grond <met hemel> <alleen lampen> <monsters>/extra/grond.npz`. Zonder dit bestand blijft de straat onder de lantaarns donker.
4. `licht_raster.py pak <monsters> <map met vorm.*> <map van delen>`: ongeveer 2,3 MB aan `weer*`-bestanden. `delen_site.mjs` neemt ze mee.
5. `licht_raster.py past <map met vorm.*> <map van delen>`: toetst of het raster bij het model past en zet dat model in `weer.json`. Zonder deze stap stopt `delen_site.mjs`. Doe hem ook na elke nieuwe bouw
   van het model, als je het oude raster houdt. Een site zonder levend weer: laat `weer.json` weg uit de map van delen.
   `pak` maakt ook `weer_dak.bin` (hoe hoog ligt het dak, per halve meter: daaronder valt geen regen) en zet de lampbollen in `weer.json`, voor hun glans in een natte straat.
6. `licht_raster.py toets <monsters> <map met vorm.*> t1 t2 ...` en `node toets_licht.mjs <delen>/weer.json <lib>`.

## Klopt de mist overal?

`node toets_mist.mjs <site/volledig>` (anderhalve minuut, zonder videokaart). Onder een kap is mist bijna donker en buiten wit. Waar het donker is staat in vakken in `web/volledig/shaders.js`
(`KAPRUIMTE`, `KAPRAND` en `TUNNELRUIMTE`). De toets berekent uit het model hoeveel hemel een plek ziet, en loopt alle vlakken na die je vanaf een beloopbare plek ziet. Hij zegt waar wit licht hangt
in het donker, en waar mist ontbreekt in de open lucht, met de plek en het standpunt erbij. Draai hem na elke bouw waarin een kap, muur, deur of helling verandert, en na elke wijziging aan de vakken.
Het model komt uit de site die je opgeeft, de vakken komen uit de werkmap waar het script staat: niet uit de `shaders.js` van die site.

## Ronde 1

Hangt zon, lucht en weer om de volledige kijker heen, zonder die te wijzigen. De proefserver voegt toe wat de shaders nodig hebben.

| Bestand | Wat het doet |
|---|---|
| `weer.js` | zon en maan volgens datum en plaats, de zes weertypes en hun overgangen; alleen rekenen, geen videokaart |
| `lucht.js` | de dampkring (webgpu-sky-atmosphere) en de wolken |
| `proef.js` | koppelt die twee aan de kijker, met de drie manieren voor weerkaatst licht en de meting om en om |
| `server.mjs`, `meet.mjs` | serveert de proef, en maakt beelden en metingen in een browser zonder venster |
| `toets.mjs` | toetst `weer.js`, met de zon tegen een eigen berekening volgens Meeus |
| `zonnestand.mjs`, `vergelijk.py` | zet het lichtprogramma op een andere zonnestand, en vergelijkt de kandidaten met de volledige berekening |

Nodig: een gebouwde `site/volledig` (`delen.mjs site`) en een map met `suncalc.js` (`index.js` uit het pakket),
`webgpu-sky-atmosphere.module.min.js` (uit `dist/1.x`) en `astronomy.browser.min.js` (voor de sterren). In een gebouwde site staan ze in `volledig/lib`. De versies staan vast in `package.json`; installeer met `--ignore-scripts`.

```
node toets.mjs <lib>
node server.mjs <site/volledig> <lib>                    kijken op http://localhost:8264/?tijd=1937-06-21T19:15Z&soort=licht
RASTER=<map> node meet.mjs <site/volledig> <lib> <plan.json> <uit> [breed hoog schaal telefoon]
```
