# Blender Project Brief: Nijmegen 1935-1939

*Status: concept. Nog niet uitgevoerd. Zie BEPERKINGEN.md, punt 1.*

I'd like you to undertake an ambitious Blender project independently. Recreate the
historic centre of Nijmegen as it stood in the late 1930s, before the bombardment of
22 February 1944, the fighting of September 1944 and the post-war demolitions.
The result must be a faithful 3D environment that I can explore and that others can extend.

## This repository is the source of truth

Before you model anything, read `BEPERKINGEN.md`, `BESLISSINGEN.md` and `inventaris/`.
Work only on rows from the inventory. When you finish a step, update the row:
`status`, `lot_na_1939`, `betrouwbaarheid_ABC`. If you find an error or a gap,
record it in `BEPERKINGEN.md`. Do not silently work around it.

## Scope of this run

Area 1 only: Grote Markt, Korte Burchtstraat and St. Stevenskerkhof.
The other six areas are planned extensions. Do not model them now, but keep the
coordinate system and naming ready for them.

Start on the Grote Markt, looking east into the Korte Burchtstraat.
Tram line 1 ran through this area. Its route is in `inventaris/tramlijnen.csv`.
Model the track as part of the street (single track in the Stikke Hezelstraat and
Korte Burchtstraat), after you have verified it against the maps and photographs.

## This place no longer exists

Most of area 1 was destroyed in 1944. You cannot rely on Street View for it.

- Fix the date at 1935-1939. Do not mix periods.
- Model the surviving anchors first, from present-day references: the Waag, the Kerkboog,
  the Sint-Stevenskerk. Use them for scale and position.
- Establish the 1939 street plan before you model. Use the city maps of 1925 and 1938.
  Do not build on the present-day layout: the Burchtstraat was widened after the war.
- Use the record lists in `data/afgeleid/` to find reference photographs. Each row links
  to the archive. Photographs from 1900-1929 may be used only where the building was
  unchanged in 1939; state the evidence.
- Take terrain from present-day elevation data, and note where post-war works changed it.

## Be honest about uncertainty

For each building, record the sources (archive document numbers) and a confidence level:
A - documented from several photographs or drawings
B - partly documented, remainder inferred
C - inferred from maps and neighbouring buildings
Never present a guess as a fact. A plausible invented building is level C.
All colour is interpretation: the sources are black and white. Record your colour choices.

## What matters most

- Architecture that is true to Nijmegen, not a generic Dutch old town: a mix of
  late-medieval and Renaissance gables, 18th-century fronts and 19th-century shop fronts.
- Brick and natural stone in detail: weathering, soot, rain streaks, repairs in a
  different brick. Clay roof tiles and slate.
- Street life of the 1930s in the built detail: awnings, painted advertising, enamel
  signs, tram rails and overhead wires, cobblestones, street lamps. Verify each item
  against photographs.
- The changes in level. Streets fall steeply from the upper town to the Waal.
- The Sint-Stevenskerk tower as the landmark that orients every view.
- Soft Dutch light after rain, with damp cobblestones that catch reflections.
- Photographic realism and a convincing sense of depth.

## Build it so that others can continue

- Real-world scale in metres. Rijksdriehoek coordinates, with the origin recorded in the README.
- One collection per building, named with its inventory id (for example `G0045_Hoofdwacht`).
- Procedural or self-made materials. No archive photographs as textures, and no archive
  images in the repository.

## How to work

Treat this as an open-ended project. Compare your renders with the historical photographs
from the same viewpoint, look for discrepancies yourself, and improve. Resist the urge to
finish once it looks "close enough".
