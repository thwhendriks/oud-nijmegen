# Weerproef (#264, ronde 1)

Hangt zon, lucht en weer om de volledige kijker heen, zonder die te wijzigen. De proefserver voegt toe wat de shaders nodig hebben.

| Bestand | Wat het doet |
|---|---|
| `weer.js` | zon en maan volgens datum en plaats, de zes weertypes en hun overgangen; alleen rekenen, geen videokaart |
| `lucht.js` | de dampkring (webgpu-sky-atmosphere) en de wolken |
| `proef.js` | koppelt die twee aan de kijker, met de drie manieren voor weerkaatst licht en de meting om en om |
| `server.mjs`, `meet.mjs` | serveert de proef, en maakt beelden en metingen in een browser zonder venster |
| `toets.mjs` | toetst `weer.js`, met de zon tegen een eigen berekening volgens Meeus |
| `zonnestand.mjs`, `vergelijk.py` | zet het lichtprogramma op een andere zonnestand, en vergelijkt de kandidaten met de volledige berekening |

Nodig: een gebouwde `site/volledig` (`delen.mjs site`) en een map met `suncalc.js` (`index.js` uit het pakket) en
`webgpu-sky-atmosphere.module.min.js` (uit `dist/1.x`). De versies staan vast in `package.json`; installeer met `--ignore-scripts`.

```
node toets.mjs <lib>
node server.mjs <site/volledig> <lib>                    kijken op http://localhost:8264/?tijd=1937-06-21T19:15Z&soort=licht
RASTER=<map> node meet.mjs <site/volledig> <lib> <plan.json> <uit> [breed hoog schaal telefoon]
```
