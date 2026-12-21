# Light Through the Storm

- **Link:** https://theo-bod.github.io/light-through-the-storm/
- **Code:** https://github.com/theo-bod/light-through-the-storm, gelezen op commit `d66db69` (18-12-2026)
- **Gezien:** 21-12-2026, verwerkt door Claude Opus 5.5
- **Licentie:** code MIT (copyrightvermelding meenemen); de jeep, de geschilderde lucht en de
  laadbeelden CC BY-NC 4.0 (niet overnemen)
- **Techniek:** three.js 0.187 met de WebGPU-renderer, zonder terugval naar WebGL. Alleen desktop,
  niet op telefoons. Eén HTML-bestand van ongeveer 70 MB. Volgens de README 20 tot 43 beelden per
  seconde op een RTX 5080, afhankelijk van de resolutie.

## Wat het is

Een jeep op een modderig veldpad terwijl een onweer over een dal trekt. Het bouwt voort op Golden
Line, een treinrit door een landschap dat bijna helemaal in code is gemaakt. Beide zijn met Claude
Code gebouwd. Een aparte "criticus" legde daarbij schermbeelden van elke camera naast echte
referentiefoto's (zie `PROMPT.md` in die repository).

## Wat slim is

1. **Een weergave per lichtlaag.** Met F2 toon je losse lagen: kleur, diepte, normalen, schaduw in
   hoeken, weerkaatst licht, bloom, nevel en lucht. Toetsen zetten het live weerkaatste licht (U),
   het gebakken licht (G) en het wolkenvolume (O) aan en uit. Zo zie je meteen welke laag een fout
   veroorzaakt. (`src/render/pipeline.js`, `src/desk.js`)
2. **Een pixelbudget in plaats van een vaste pixelverhouding.** Niet de verhouding is begrensd, maar
   het totale aantal pixels (`PIXEL_BUDGET`). Op een groot scherm gaat de verhouding vanzelf omlaag.
   (`src/render/pipeline.js`, `pixelRatioFor`)
3. **Bloom alleen op echt licht, met een plafond per pixel.** De scène wordt in HDR getekend
   (halve floats). Bloom geldt alleen boven een drempel in lineair licht, en één fel pixel mag niet
   te veel bijdragen. Bij het uitrijden van een tunnel neemt de gloed toe, zoals een oog dat aan het
   donker gewend was (`setGlare`). (`src/render/pipeline.js`)
4. **Licht in losse delen gebakken, pas in de shader gemengd.**
   - In de salonwagen bakt `src/train/bake.js` bij het laden per hoekpunt vier getallen: schaduw in
     hoeken, hemellicht van de ramen aan de ene kant, lamplicht, en hemellicht van de andere kant.
     De shader mengt ze met de actuele kleur van de lucht en de stand van de lampen
     (`src/train/materials.js`, het stuk "the saloon"). Zo gaan de lampen in de schemering aan
     zonder opnieuw te bakken.
   - Langs het pad is het licht offline gebakken op 207.400 punten, voor twee zonnestanden (7° en
     16°), en opgeslagen als halve floats. De kijker mengt die twee naar de stand van de zon op dat
     moment. (`src/render/lane.js`)
5. **Herhaling deelt het werk.** De salon bakt elk punt één keer per positie binnen een vak van
   2,1 m, en spiegelt links naar rechts (`src/train/bake.js`, `sample`). Herhaalde onderdelen zijn
   instanties met per exemplaar vier eigen getallen, buiten `instanceColor` om
   (`src/structures/instances.js`).
6. **Eigen belichting per materiaal.** Ruwe grond krijgt bij een lage zon extra licht, alsof
   sprieten en steentjes de zon op hun flanken vangen. De strijkende glans op ruwe grond is gedempt,
   omdat die een bleek waas over alles legde. Dat zit in een eigen lichtmodel, alleen voor de zon,
   zodat de schaduwen blijven kloppen. (`src/render/groundlight.js`)
7. **Schaduwen in vier lagen (cascaded shadow maps)** met eigen grenzen en zachtere randen voor de
   verre lagen. Op een zwakke machine worden de verre lagen om en om bijgewerkt.
   (`src/render/lighting.js`)
8. **Live weerkaatst licht en schaduw in hoeken (SSGI)** als laag bovenop het gebakken licht, met een
   eigen filter dat op diepte let, zodat de lucht niet over de randen van voorwerpen lekt. Volgens de
   README kost het weinig: 34 tegen 36 beelden per seconde in 1080p. Alleen met WebGPU.
   (`src/render/pipeline.js`)
9. **Gereedschap om te controleren.** Scripts met Playwright openen de pagina op de echte videokaart
   en weigeren software-rendering, omdat de metingen dan niets zeggen. Ze maken schermbeelden vanaf
   vaste camera's, leggen ze per camera naast referentiefoto's, meten haperingen per shot, en
   mislukken bij een fout in de console. (`tools/gpu.mjs`, `tools/shot.mjs`, `tools/perf.mjs`,
   `tools/world-check.mjs`)
10. **Voor een grote wereld:** stukken wereld worden in Web Workers gebouwd en een beetje per beeld
    toegevoegd (`src/world/streamer.js`). Verre bomen zijn plaatjes, bij het laden vanuit acht
    richtingen gemaakt (`src/vegetation/impostor.js`).

## Wat wij ermee kunnen

Vergeleken met de three.js-kijker van het station zoals die op 21-12-2026 stond (branch
`claude/g0228-station-three-9f5f9f`, three.js r188 met WebGL, geen nabewerking).

| Punt | Voor het station | Werk | Kost aan prestaties |
|---|---|---|---|
| Weergave per lichtlaag (1) | Een knop of parameter voor alleen lightmap, alleen materiaal, alleen zon, alleen glans. Had het zoeken naar de vlekken in de hal veel korter gemaakt. | Weinig | Geen; alleen bij het zoeken |
| Pixelbudget (2) | De volle stand rendert nu met verhouding 2, hoe groot het venster ook is. | Weinig | Wint juist |
| Bloom met plafond (3) | Gloed rond de felle ramen, van binnen in de hal; hoort bij het gewend raken van het oog bij de deur. | Middel | Een paar volle-schermstappen; op telefoons misschien uit |
| Controlegereedschap (9) | Vaste standpunten automatisch vastleggen, naast de Blender-renders leggen, en beelden per seconde meten. Archieffoto's mogen alleen lokaal gebruikt worden, dus zulke vergelijkingsbladen ook niet in git. | Middel | Geen |
| Herhaling delen (5) | De twintig leeuwenkoppen en zestien voluten als instanties in volle detail, in plaats van vereenvoudigde kopieën. Dan geen eigen licht per hoekpunt per kopie meer, maar gedeelde schaduw plus een lichtfactor per exemplaar. | Middel tot veel | Minder geheugen |
| Eigen belichting per materiaal (6) | De bestrating van het plein, die eerst te veel glansde. | Klein tot middel | Verwaarloosbaar |
| Licht in losse delen (4) | Alleen als het station een dagverloop of gaslampen in de schemering krijgt. Bakken duurt dan ongeveer twee keer zo lang. | Veel | Meer textuurkanalen |
| Werkers, plaatjes op afstand (10) | Pas bij de hele binnenstad: verre gebouwen als plaatjes, wijken in stukken laden. | Veel | Wint op afstand |
| Live weerkaatst licht (8) | Hoogstens later als extra laag voor desktop, na een overstap op de WebGPU-renderer. | Veel | Klein op een snelle kaart, onbekend op telefoons |

## Wat we niet overnemen

- **Alleen WebGPU en alleen desktop.** De stationskijker moet ook op een telefoon werken.
- **Eén HTML-bestand van 70 MB.** Dan kan de browser niets in stukken laden of bewaren.
- **Veel losse, met de hand gekozen getallen in de shaders.** Het oogt filmisch, maar is moeilijk te
  onderhouden en ver van fysisch correct. Voor dit project komen licht en materiaal uit Blender.
- **De kunst** (jeep, geschilderde lucht, laadbeelden): CC BY-NC 4.0.

## Status

Nog niets overgenomen.
