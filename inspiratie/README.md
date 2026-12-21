# Inspiratie

Voorbeelden van three.js- en andere 3D-projecten waar dit project van kan leren: hoe ze licht,
materiaal, laden, prestaties en bediening aanpakken. Het veld verandert snel. Deze map houdt bij
wat we zagen, wat we ervan kunnen leren en wat we echt hebben overgenomen.

Elk voorbeeld krijgt een eigen fiche in deze map. Het overzicht staat onderaan.

## Een voorbeeld delen

- **Vanaf je telefoon of zonder agent:** open op GitHub een issue met het sjabloon
  "Ik zag een mooi 3D-voorbeeld" en plak de link. Een agent maakt er later een fiche van.
- **In een sessie met een agent:** plak de link en vraag om het voorbeeld in de inspiratiemap
  te zetten.

Eén link en een zin over wat je opviel is genoeg.

## Werkwijze voor agents

Komt er een link binnen, in een issue met "Inspiratie:" in de titel of in een gesprek:

1. **Kijk of er al een fiche is.** Zie het overzicht hieronder. Is er een, vul die dan aan.
2. **Lees alleen.** Kloon een repository met `git clone --depth 1` in een tijdelijke map
   buiten deze repository. Installeer en draai er niets van. Is er alleen een website, lees dan
   de pagina en de bron in de browser.
3. **Schrijf een fiche** `inspiratie/<korte-naam>.md` volgens het sjabloon hieronder. Noem bij elk
   slim punt het bestand waar het staat, zodat een ander het kan nalezen.
4. **Beoordeel het vanuit dit project.** De kijker moet ook op een telefoon werken (WebGL, weinig
   geheugen). Het licht komt uit Blender. Het gebouw wordt niet mooier of rijker gemaakt dan de
   bronnen toelaten. Zeg per punt hoeveel werk het is en wat het kost aan beelden per seconde.
5. **Let op de licentie.** Neem geen code over zonder de licentie te vermelden. Modellen, texturen
   en beelden van een ander project neem je niet over.
6. **Zet een regel in het overzicht** en commit op je eigen branch. Komt de link uit een issue,
   noem dan het issue-nummer in de commit en reageer in het issue met een link naar de fiche.
   De gebruiker sluit het issue.

Wordt iets uit een voorbeeld echt toegepast, werk dan de status in de fiche en het overzicht bij,
met de branch of het logboek waar het staat.

## Sjabloon

```markdown
# <Naam van het voorbeeld>

- **Link:** <adres van de site>
- **Code:** <adres van de repository>, gelezen op commit <hash>
- **Gezien:** <datum>, verwerkt door <modelnaam>
- **Licentie:** <code> / <kunst, modellen, texturen>
- **Techniek:** <three.js-versie, WebGL of WebGPU, telefoon of alleen desktop, gemeten fps>

## Wat het is

<Twee of drie zinnen.>

## Wat slim is

<Per punt: wat het doet, in welk bestand, en waarom het werkt.>

## Wat wij ermee kunnen

<Per punt: voor welk gebouw of onderdeel, hoeveel werk, wat het kost aan prestaties.
Begin met wat het meeste oplevert voor het minste werk.>

## Wat we niet overnemen

<En waarom.>

## Status

<Nog niets overgenomen / Overgenomen in <branch of logboek> / Afgewezen, omdat ...>
```

## Overzicht

| Voorbeeld | Gezien | Wat het is | Belangrijkste les | Status |
|---|---|---|---|---|
| [Light Through the Storm](light-through-the-storm.md) | 21-12-2026 | Een rit door een landschap in een onweer; WebGPU, alleen desktop | Een knop per lichtlaag; licht in losse delen bakken en pas in de shader mengen | Nog niets overgenomen |
